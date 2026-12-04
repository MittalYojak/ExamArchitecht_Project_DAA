"""Validate output against primary records separately from generator logic."""
from collections import defaultdict,Counter
from itertools import combinations
from .domain import overlaps,closed,permitted,minute

def audit(s,result):
    errors=[]
    exams={e.id:e for e in s.subjects};slots={t.id:t for t in s.slots};rooms={r.id:r for r in s.rooms}
    faculty={f.id:f for f in s.faculty};students={u.id:u for u in s.students}
    assign=result['slots'];expected={(r.student,r.subject) for r in s.registrations}
    if set(assign)!=set(exams):errors.append('H02: exam coverage mismatch.')
    agenda=defaultdict(list)
    for e,t in assign.items():
        if e not in exams or t not in slots:errors.append('H02: unknown exam or slot.');continue
        if not permitted(s,exams[e],slots[t]):errors.append(f'H06/H07/H08/H11: {e} outside permitted interval or lock.')
    for u,e in expected:
        if assign.get(e) in slots:agenda[u].append(e)
    for u,items in agenda.items():
        for a,b in combinations(items,2):
            if overlaps(slots[assign[a]],slots[assign[b]],exams[a].minutes,exams[b].minutes):errors.append(f'H01: {u} overlaps on {a} and {b}.')
    seen=Counter();used=set();occupants=defaultdict(set);bookings=defaultdict(set)
    for row in result['seats']:
        u,e,t,r,n=(row.get(k) for k in ('student','exam','slot','room','seat'))
        if (u,e) not in expected or assign.get(e)!=t or t not in slots or r not in rooms:
            errors.append('H13: invalid seat registration or allocation.');continue
        room=rooms[r];seen[u,e]+=1
        if type(n)!=int or not 1<=n<=room.rows*room.cols or n in room.blocked or (t,r,n) in used:errors.append(f'H03/H13: invalid seat {r}/{n}.')
        if students[u].accessible and n not in room.accessible:errors.append(f'H10: {u} needs accessible seating.')
        if closed(slots[t],room.closed,slots):errors.append(f'H09: {r} unavailable in {t}.')
        used.add((t,r,n));occupants[t,r].add(e);bookings[r].add(t)
    if set(seen)!=expected or any(v!=1 for v in seen.values()):errors.append('H13: missing or repeated seat assignment.')
    for r,ts in bookings.items():
        if any(overlaps(slots[t],slots[v]) for t,v in combinations(ts,2)):errors.append(f'H04: overlapping bookings in {r}.')
    if not s.policy.mixed and any(len(es)>1 for es in occupants.values()):errors.append('H04: room sharing disabled.')
    duties=Counter();load=defaultdict(list)
    for duty in result['duties']:
        f,t,r=(duty.get(k) for k in ('faculty','slot','room'))
        if f not in faculty or (t,r) not in occupants:errors.append('H12: invalid duty.');continue
        duties[t,r]+=1;load[f].append(t)
        if closed(slots[t],faculty[f].unavailable,slots):errors.append(f'H09: {f} on leave.')
    for f,ts in load.items():
        if any(overlaps(slots[t],slots[v]) for t,v in combinations(ts,2)):errors.append(f'H05: {f} double booked.')
        if max(Counter(slots[t].day for t in ts).values())>faculty[f].daily_limit:errors.append(f'H09: {f} exceeds daily limit.')
    if any(duties[k]<s.policy.staff_per_room for k in occupants):errors.append('H12: unstaffed room.')
    return errors

def metrics(s,result,previous=None):
    ts={t.id:t for t in s.slots};rooms={r.id:r for r in s.rooms};ex={e.id:e for e in s.subjects}
    agenda=defaultdict(list);booked=set()
    for row in result['seats']:
        t=ts[row['slot']];room=rooms[row['room']]
        agenda[row['student']].append((t.day,t.start,row['exam'],room.building))
        booked.add((t.id,room.id))
    raw=Counter();pairs=0;transitions=0
    for events in agenda.values():
        events.sort()
        for a,b in combinations(events,2):
            gap=(b[0]-a[0]).days;pairs+=1
            raw['same_day']+=gap==0;raw['consecutive']+=gap==1
        peak=max(Counter(x[0] for x in events).values())
        raw['load']+=(peak-1)/max(1,len(events)-1)
        for a,b in zip(events,events[1:]):
            transitions+=1
            raw['preparation']+=ex[b[2]].difficulty>=4 and (b[0]-a[0]).days<2
            raw['travel']+=a[0]==b[0] and a[3]!=b[3]
    days=[ts[t].day for t in result['slots'].values()];period=(max(days)-min(days)).days
    span=(max(t.day for t in s.slots)-min(t.day for t in s.slots)).days
    occupied=len(result['seats']);capacity=sum(rooms[r].rows*rooms[r].cols-len(rooms[r].blocked) for _,r in booked)
    load=Counter(d['faculty'] for d in result['duties']);total=sum(load.values())
    moved=[e for e,t in result['slots'].items() if previous and e in previous and previous[e]!=t]
    norm=dict(same_day=raw['same_day']/max(1,pairs),consecutive=raw['consecutive']/max(1,pairs),
        preparation=raw['preparation']/max(1,transitions),travel=raw['travel']/max(1,transitions),
        load=raw['load']/max(1,len(agenda)),period=period/max(1,span),space=1-occupied/max(1,capacity),
        faculty=sum(abs(load[f.id]-total/len(s.faculty)) for f in s.faculty)/(2*max(1,total)),stability=len(moved)/max(1,len(previous or {})))
    weights=s.policy.weights
    return dict(score=sum(norm[k]*w for k,w in weights.items())/sum(weights.values()),penalties=norm,same_day_pairs=raw['same_day'],occupied=occupied,capacity=capacity,moved=moved)
