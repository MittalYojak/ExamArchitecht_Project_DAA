"""Try repairs on affected exams, then their graph neighbours, then the entire session."""
from time import monotonic
from .domain import permitted
from .graph import build
from .scheduling import generate

def repair(s,old,previous,seconds,method,cancel,progress):
    start=monotonic();old_s,old_result=old
    slots={t.id:t for t in s.slots};old_slots={t.id:t for t in old_s.slots}
    available={e.id for e in s.subjects};changed=set(available-previous.keys())
    for e in s.subjects:
        t=previous.get(e.id)
        if t not in slots or not permitted(s,e,slots[t]) or slots[t]!=old_slots.get(t):changed.add(e.id)
    for field in ('rooms','faculty','subjects'):
        old_values={v.id:v for v in getattr(old_s,field)}
        modified={v.id for v in getattr(s,field) if old_values.get(v.id)!=v}
        modified.update(old_values.keys()-{v.id for v in getattr(s,field)})
        if field=='subjects':changed.update(modified)
        elif field=='rooms':changed.update(row['exam'] for row in old_result['seats'] if row['room'] in modified)
        else:
            duties={(d['room'],d['slot']) for d in old_result['duties'] if d['faculty'] in modified}
            changed.update(row['exam'] for row in old_result['seats'] if (row['room'],row['slot']) in duties)
    reg=lambda scenario:{(r.student,r.subject) for r in scenario.registrations}
    changed.update(e for _,e in reg(s)^reg(old_s))
    g=build(s);expanded=changed|{f for e in changed for f in g.get(e,{})}
    phases=[];best=None;history=[]
    for allowed in (changed,expanded,available):
        allowed=allowed&available
        if allowed not in phases:phases.append(allowed)
    for i,allowed in enumerate(phases):
        budget=(seconds-(monotonic()-start))/(len(phases)-i)
        if budget<=0 or cancel():break
        trial=s.model_copy(deep=True)
        for e in trial.subjects:
            if e.id not in allowed and not e.locked:e.locked=previous[e.id]
        r=generate(trial,budget,method,previous,cancel,progress)
        history.append(dict(free=len(allowed),status=r['status'],nodes=r['nodes']))
        if r['solution'] and (not best or r['metrics']['score']<best['metrics']['score']):best=r
        if r['solution'] and not r['metrics']['moved']:break
    if not history:return generate(s,0,method,previous,cancel,progress)
    winner=best or r
    if best and winner['status']=='OPTIMAL' and history[-1]['free']<len(available) and winner['metrics']['score']>0:winner['status']='FEASIBLE'
    winner['repair_phases']=history;winner['seconds']=round(monotonic()-start,5)
    return winner
