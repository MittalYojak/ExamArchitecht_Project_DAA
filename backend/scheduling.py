"""Bounded calendar search with reversible domains and resource-aware incumbents."""
from collections import Counter,defaultdict
from time import monotonic
from .domain import overlaps,permitted,closed
from .graph import build
from .resources import allocate,ResourceFailure
from .audit import audit,metrics

class SearchLimit(Exception):pass

def generate(s,seconds=2,method='hybrid',previous=None,cancel=lambda:False,progress=lambda x:None):
    if method not in ('hybrid','greedy','welsh_powell','dsatur'):raise ValueError('Unknown method')
    start=monotonic();end=start+seconds;g=build(s)
    exams={e.id:e for e in s.subjects};slots={t.id:t for t in s.slots}
    count=Counter(r.subject for r in s.registrations);students={u.id:u for u in s.students}
    need=Counter(r.subject for r in s.registrations if students[r.student].accessible)
    room_cap={};accessible={};staff={}
    for t,v in slots.items():
        rooms=[r for r in s.rooms if not closed(v,r.closed,slots)]
        room_cap[t]=sum(r.cols*r.rows-len(r.blocked) for r in rooms)
        accessible[t]=sum(len(r.accessible) for r in rooms)
        staff[t]=sum(not closed(v,f.unavailable,slots) for f in s.faculty)
    domains={e:{t for t,v in slots.items() if permitted(s,exams[e],v) and count[e]<=room_cap[t] and need[e]<=accessible[t] and staff[t]>=s.policy.staff_per_room} for e in exams}
    best=None;quality=None;alternatives=[];nodes=0;pruned=0;uncertain=False;limited=False;reasons=Counter()
    assign={};used=Counter();access_used=Counter()
    pairs=Counter(r.student for r in s.registrations)
    denominator=max(1,sum(k*(k-1)//2 for k in pairs.values()))
    weights=s.policy.weights;total=sum(weights.values())
    def check():
        if monotonic()>=end or cancel():raise SearchLimit()
    def reject(message):reasons[message]+=1
    def result(status):
        return dict(status=status,timeout=limited and not cancel(),cancelled=cancel(),solution=best,metrics=quality,
                    alternatives=alternatives,trace=[dict(reason=k,count=v) for k,v in reasons.most_common(16)],
                    nodes=nodes,prunes=pruned,seconds=round(monotonic()-start,5),method=method)
    for e,domain in domains.items():
        if not domain:
            reject(f'{e}: no slot satisfies calendar, lock, duration, seat capacity, accessibility and minimum staffing.')
            return result('INFEASIBLE')
    def penalty(e,t):
        return sum(w for f,w in g[e].items() if f in assign and slots[assign[f]].day==slots[t].day)
    def clashes(e,t,f,u):return overlaps(slots[t],slots[u],exams[e].minutes,exams[f].minutes)
    order={e:i for i,e in enumerate(exams)}
    def visit(same_day,moves):
        nonlocal best,quality,nodes,pruned,uncertain
        check();nodes+=1
        if nodes%100==0:progress(nodes)
        bound=(weights.get('same_day',0)*same_day/denominator+weights.get('stability',0)*moves/max(1,len(previous or {})))/total
        if quality is not None and bound>=quality['score']:
            pruned+=1;return
        if len(assign)==len(exams):
            try:solution=allocate(s,assign,check)
            except ResourceFailure as first:
                reject(str(first))
                try:solution=allocate(s,assign,check,reverse=True)
                except ResourceFailure as second:
                    reject(str(second));uncertain=True;return
            errors=audit(s,solution)
            if errors:raise RuntimeError('Independent validation failed: '+errors[0])
            m=metrics(s,solution,previous)
            if quality is None or m['score']<quality['score']:
                best=solution;quality=m
                alternatives.insert(0,dict(slots=dict(assign),score=m['score'],moved=m['moved']))
                del alternatives[5:]
            return
        remaining=exams.keys()-assign.keys()
        def priority(e):
            sat=len({assign[f] for f in g[e] if f in assign})
            if method=='greedy':return (order[e],)
            if method=='welsh_powell':return (-len(g[e]),e)
            if method=='dsatur':return (-sat,-len(g[e]),e)
            return (len(domains[e]),-sat,-len(g[e]),-count[e],e)
        e=min(remaining,key=priority)
        def preference(t):
            if method!='hybrid':return (slots[t].day,slots[t].start,t)
            lost=sum(clashes(e,t,f,u) for f in g[e] if f in remaining for u in domains[f])
            return (int(bool(previous and previous.get(e) and previous[e]!=t)),penalty(e,t),lost,used[t],slots[t].day,slots[t].start,t)
        for t in sorted(domains[e],key=preference):
            if used[t]+count[e]>room_cap[t] or access_used[t]+need[e]>accessible[t]:
                reject(f'{e}/{t}: slot seat demand exceeds available capacity.');continue
            delta=penalty(e,t);delta_moves=int(bool(previous and e in previous and previous[e]!=t))
            assign[e]=t;used[t]+=count[e];access_used[t]+=need[e];trail={};viable=True
            for f in g[e].keys()&remaining:
                removed={u for u in domains[f] if clashes(e,t,f,u)}
                if removed:
                    domains[f]-=removed;trail[f]=removed
                    if not domains[f]:
                        reject(f'{e} at {t} leaves {f} without a slot ({g[e][f]} shared students).')
                        viable=False;break
            if viable:visit(same_day+delta,moves+delta_moves)
            for f,removed in trail.items():domains[f]|=removed
            del assign[e];used[t]-=count[e];access_used[t]-=need[e]
            if method!='hybrid' or (quality and quality['score']==0):break
    try:visit(0,0)
    except (SearchLimit,RecursionError):limited=True
    if best is not None:
        # Nonzero resource-dependent scores lack an exhaustive resource search certificate.
        calendar_only=not any(weights.get(k,0) for k in ('faculty','space','travel'))
        proven=quality['score']==0 or (calendar_only and method=='hybrid' and not uncertain and not limited)
        return result('OPTIMAL' if proven else 'FEASIBLE')
    if cancel():return result('CANCELLED')
    if limited:return result('TIMEOUT_NO_SOLUTION')
    if uncertain or method!='hybrid':return result('SEARCH_INCONCLUSIVE')
    return result('INFEASIBLE')
