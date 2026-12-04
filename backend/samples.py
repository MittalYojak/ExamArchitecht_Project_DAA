from datetime import date,timedelta
from random import Random
from .domain import Scenario

SIZES={'micro':(50,10,3),'small':(250,25,8),'department':(1000,60,15),'college':(5000,200,50),'university':(20000,600,150)}
def sample(size='micro',seed=42,profile='sparse'):
    n,k,h=SIZES[size];rng=Random(seed)
    codes=(['DAA','OS','CN','CD','SE','ECON','DBMS','JAVA','TOC','ML']+[f'E{i:03}' for i in range(10,k)])[:k]
    students=[dict(id=f'S{i+1:05}',programme=['CSE','IT'][i%2],semester=5 if i%3 else 3,accessible=i%31==0) for i in range(n)]
    subjects=[dict(id=e,name=e,department=['CSE','IT'][i%2],minutes=[90,120][i%2],difficulty=1+i%5) for i,e in enumerate(codes)]
    regs=[]
    for i,s in enumerate(students):
        group=(i%((k+4)//5))*5
        pool=codes[group:group+5]
        exams=list(dict.fromkeys([codes[i%k],*rng.sample(pool,min(3,len(pool)))]))
        if profile in ('dense','backlog') or i%9==0:
            exams=list(dict.fromkeys([*exams,*rng.sample(codes,min(4 if profile=='dense' else 1,k))]))
        for j,e in enumerate(exams):regs.append(dict(student=s['id'],subject=e,kind='backlog' if j==len(exams)-1 and (i%9==0 or profile=='backlog') else 'elective' if j==2 else 'regular'))
    slots=[dict(id=f'D{d+1}-{p}',day=str(date(2026,12,7)+timedelta(days=d)),start=start,end=end) for d in range(8) for p,start,end in [('AM','09:00','12:00'),('PM','13:00','16:00')]]
    rooms=[dict(id=f'R{i+1:03}',building=['North','South'][i%2],rows=4,cols=5,blocked=[20],accessible=[1,2]) for i in range(1 if profile=='tight' else h)]
    faculty=[dict(id=f'F{i+1:03}',department=['CSE','IT'][i%2],daily_limit=2) for i in range(2*h)]
    if profile=='impossible':
        subjects[0]['locked']=slots[0]['id'];subjects[1]['locked']=slots[0]['id']
        if not any(r['subject']==codes[1] and r['student']==students[0]['id'] for r in regs):regs.append(dict(student=students[0]['id'],subject=codes[1]))
    return Scenario(name=f'{size.title()} · {profile} · {seed}',students=students,subjects=subjects,registrations=regs,slots=slots,rooms=rooms,faculty=faculty)
