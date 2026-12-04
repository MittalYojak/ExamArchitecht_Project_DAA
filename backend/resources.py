"""Split-room packing, accessible seating, and timetable-wide duty matching."""
from collections import defaultdict,Counter
from .domain import overlaps,closed

class ResourceFailure(Exception):
    def __init__(self,message,proven=False):
        super().__init__(message);self.proven=proven

def allocate(s,assignment,check,reverse=False):
    slots={x.id:x for x in s.slots};rooms={x.id:x for x in s.rooms}
    students={x.id:x for x in s.students}
    batches=defaultdict(list)
    for r in s.registrations:
        if r.subject in assignment:
            batches[assignment[r.subject],r.subject].append(r.student)
    booked=defaultdict(set);seats=[];duties=[]
    for sid in sorted(set(assignment.values()),key=lambda t:(slots[t].day,slots[t].start,t)):
        check()
        exams={e:sorted(ids) for (t,e),ids in batches.items() if t==sid}
        available=[r for r in s.rooms if not closed(slots[sid],r.closed,slots) and
                   not any(overlaps(slots[t],slots[sid]) for t in booked[r.id])]
        free={r.id:set(range(1,r.rows*r.cols+1))-set(r.blocked) for r in available}
        if sum(map(len,free.values()))<sum(map(len,exams.values())):
            raise ResourceFailure(f'{sid}: available seats below registration demand.')
        if sum(len(r.accessible) for r in available)<sum(students[i].accessible for ids in exams.values() for i in ids):
            raise ResourceFailure(f'{sid}: accessible-seat shortage.')
        owners=defaultdict(set);occupied=defaultdict(dict)
        # Allocate groups needing accessible seats first, then other candidates.
        groups=[(e,[i for i in ids if students[i].accessible==accessible],accessible)
                for accessible in (True,False) for e,ids in sorted(exams.items(),key=lambda x:(-len(x[1]),x[0]))]
        groups=[g for g in groups if g[1]]
        attempts=0
        def pack(group_index):
            nonlocal attempts
            check();attempts+=1
            if attempts>250:return False
            if group_index==len(groups):return True
            e,ids,needs=groups[group_index]
            def fill(offset,excluded):
                if offset==len(ids):return pack(group_index+1)
                options=[]
                for room in available:
                    rid=room.id
                    if rid in excluded or (owners[rid] and e not in owners[rid] and not s.policy.mixed):continue
                    choices=free[rid]&set(room.accessible) if needs else free[rid]
                    if choices:
                        spare=len(choices)-(len(ids)-offset)
                        rank=(bool(not owners[rid]),spare<0,abs(spare)) if s.policy.packing=='best' else (False,False,0)
                        options.append((rank,rid,choices))
                options.sort(key=lambda o:(o[0],o[1]),reverse=reverse)
                for _,rid,choices in options:
                    check()
                    room=rooms[rid];original=set(owners[rid]);owners[rid].add(e)
                    picked=[]
                    for i in ids[offset:offset+len(choices)]:
                        def adjacent(n):
                            col=(n-1)%room.cols
                            neighbours=[n-room.cols,n+room.cols]
                            if col:neighbours.append(n-1)
                            if col+1<room.cols:neighbours.append(n+1)
                            return sum(occupied[rid].get(a)==e for a in neighbours)
                        n=min(choices,key=lambda n:(adjacent(n),not needs and n in room.accessible,n))
                        choices=choices-{n};free[rid].remove(n);occupied[rid][n]=e
                        picked.append((i,n));seats.append(dict(student=i,exam=e,slot=sid,room=rid,seat=n))
                    if fill(offset+len(picked),excluded|{rid}):return True
                    for i,n in reversed(picked):seats.pop();free[rid].add(n);del occupied[rid][n]
                    owners[rid]=original
                    if attempts>250:return False
                return False
            return fill(0,set())
        if not pack(0):raise ResourceFailure(f'{sid}: bounded packing found no compatible layout.')
        for rid in sorted(owners):
            if owners[rid]:
                booked[rid].add(sid)
                duties.extend(dict(slot=sid,room=rid) for _ in range(s.policy.staff_per_room))
    available_staff={t:[f for f in s.faculty if not closed(slots[t],f.unavailable,slots)] for t in set(assignment.values())}
    duties.sort(key=lambda x:(len(available_staff[x['slot']]),x['slot'],x['room']))
    loads=Counter();days=Counter();occupied=defaultdict(list)
    def match(i):
        check()
        if i==len(duties):return True
        duty=duties[i];t=duty['slot'];day=slots[t].day
        for f in sorted(available_staff[t],key=lambda f:(loads[f.id],f.id)):
            if days[f.id,day]>=f.daily_limit or any(overlaps(slots[t],slots[u]) for u in occupied[f.id]):continue
            duty['faculty']=f.id;loads[f.id]+=1;days[f.id,day]+=1;occupied[f.id].append(t)
            if match(i+1):return True
            loads[f.id]-=1;days[f.id,day]-=1;occupied[f.id].pop();del duty['faculty']
        return False
    if not match(0):raise ResourceFailure('No faculty matching meets availability, overlap and daily workload limits for this room plan.')
    return dict(slots=dict(assignment),seats=seats,duties=duties)
