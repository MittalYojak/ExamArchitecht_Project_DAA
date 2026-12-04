import base64,json,time,zipfile
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal
from fastapi import FastAPI,Request,HTTPException,Depends,Response
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel,Field,ValidationError
from . import jobs
from .domain import Scenario,Id
from .samples import sample,SIZES
from .storage import db,init,login,actor,log,pack,ROOT,token_hash
from .graph import build,describe,coloring
from .exchange import workbook,import_table,report
from .audit import audit

@asynccontextmanager
async def lifespan(app):
    init(recover=True);yield
app=FastAPI(title='ExamArchitect',lifespan=lifespan)
def user(req:Request):
    u=actor(req.cookies.get('exam_session',''))
    if not u:raise HTTPException(401,'Sign in required.')
    return u
def admin(u=Depends(user)):
    if u['role']!='admin':raise HTTPException(403,'Administrator access required.')
    return u
@app.exception_handler(ValueError)
async def invalid(req,exc):return JSONResponse(status_code=422,content={'status':'INVALID_INPUT','detail':str(exc)[:1800]})
from fastapi.exceptions import RequestValidationError
@app.exception_handler(RequestValidationError)
async def invalid_request(req,exc):return JSONResponse(status_code=422,content={'status':'INVALID_INPUT','detail':str(exc)[:1800]})
class Credentials(BaseModel):
    login:str=Field(max_length=100)
    password:str=Field(max_length=256)
@app.post('/api/login')
def sign_in(c:Credentials,response:Response):
    token=login(c.login,c.password)
    if not token:raise HTTPException(401,'Invalid credentials.')
    response.set_cookie('exam_session',token,httponly=True,samesite='strict',max_age=28800)
    return actor(token)
@app.post('/api/logout')
def sign_out(req:Request,response:Response):
    with db(True) as d:d.run('DELETE FROM tokens WHERE hash=?',(token_hash(req.cookies.get('exam_session','')),))
    response.delete_cookie('exam_session');return {'ok':True}
@app.get('/api/me')
def me(u=Depends(user)):return u
@app.get('/api/samples/{size}')
def samples(size:Literal['micro','small','department','college','university'],seed:int=42,profile:Literal['sparse','dense','backlog','tight','impossible']='sparse',u=Depends(admin)):return sample(size,seed,profile)
@app.post('/api/conflicts')
def conflicts(s:Scenario,u=Depends(admin)):
    g=build(s);answer=describe(g);answer['adjacency']=g;answer['methods']={}
    for name in ['greedy','welsh_powell','dsatur']:
        start=time.perf_counter();colors=coloring(g,name)
        answer['methods'][name]=dict(colors=colors,count=max(colors.values())+1,ms=round((time.perf_counter()-start)*1000,3))
    return answer
@app.put('/api/drafts/{session}')
def save(session:Id,s:Scenario,u=Depends(admin)):
    with db(True) as d:
        d.run('INSERT INTO drafts VALUES(?,?,?) ON CONFLICT(id) DO UPDATE SET scenario=excluded.scenario,changed=excluded.changed',(session,s.model_dump_json(),time.time()))
        log(d,u['login'],'Saved draft',session)
    return {'saved':session}
@app.get('/api/drafts/{session}')
def draft(session:Id,u=Depends(admin)):
    with db() as d:r=d.run('SELECT scenario FROM drafts WHERE id=?',(session,)).fetchone()
    if not r:raise HTTPException(404,'No saved draft.')
    return json.loads(r['scenario'])
class ImportBody(BaseModel):
    scenario:Scenario
    kind:Literal['csv','xlsx']
    content:str=Field(max_length=8_000_000)
    table:str='registrations'
@app.post('/api/import')
def ingest(b:ImportBody,u=Depends(admin)):
    try:return import_table(b.scenario,b.kind,base64.b64decode(b.content,validate=True),b.table)
    except (zipfile.BadZipFile,KeyError,TypeError) as exc:raise ValueError('Invalid workbook structure.') from exc
@app.post('/api/workbook')
def template(s:Scenario,u=Depends(admin)):return Response(workbook(s),media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
class Generation(BaseModel):
    scenario:Scenario
    session:Id='winter-2026'
    method:Literal['hybrid','greedy','welsh_powell','dsatur']='hybrid'
    seconds:float=Field(default=2,gt=0,le=30)
    parent:str|None=None
@app.post('/api/runs',status_code=202)
def start(b:Generation,u=Depends(admin)):
    key=jobs.start(b.scenario,b.model_dump(include={'method','seconds'}),u['login'],b.session,b.parent)
    return {'id':key}
@app.get('/api/runs')
def runs(u=Depends(admin)):
    with db() as d:return [dict(r) for r in d.run('SELECT id,session_id,parent,created,stage,nodes FROM runs ORDER BY created DESC LIMIT 100')]
def read(key):
    with db() as d:r=d.run('SELECT * FROM runs WHERE id=?',(key,)).fetchone()
    if not r:raise HTTPException(404,'Version not found.')
    row=dict(r)
    for k in ('scenario','config','result'):row[k]=json.loads(row[k]) if row[k] else None
    return row
@app.get('/api/runs/{key}')
def run(key:str,u=Depends(admin)):return read(key)
@app.post('/api/runs/{key}/{action}')
def act(key:str,action:Literal['cancel','validate','approve','publish'],u=Depends(admin)):
    if action=='cancel':return {'accepted':jobs.stop(key)}
    return {'stage':jobs.transition(key,action,u['login'])}
@app.get('/api/history')
def history(u=Depends(admin)):
    with db() as d:return [dict(r) for r in d.run('SELECT * FROM audit_log ORDER BY created DESC LIMIT 200')]
@app.get('/api/benchmarks')
def bench(u=Depends(admin)):
    p=ROOT/'experiments/results.json'
    return json.loads(p.read_text()) if p.exists() else []
class Availability(BaseModel):
    slots:list[Id]
@app.put('/api/availability/{session}/{faculty}')
def availability(session:Id,faculty:Id,b:Availability,u=Depends(user)):
    if u['role']!='admin' and (u['role']!='faculty' or u['identity']!=faculty):raise HTTPException(403,'Own faculty availability only.')
    with db(True) as d:
        row=d.run('SELECT scenario FROM drafts WHERE id=?',(session,)).fetchone()
        if not row:raise ValueError('Save the session draft before changing availability.')
        s=Scenario.model_validate_json(row['scenario'])
        if faculty not in {f.id for f in s.faculty} or set(b.slots)-{t.id for t in s.slots}:raise ValueError('Unknown faculty or slot.')
        d.run('INSERT INTO availability VALUES(?,?,?) ON CONFLICT(session_id,faculty) DO UPDATE SET slots=excluded.slots',(session,faculty,pack(b.slots)))
        log(d,u['login'],'Updated availability',faculty)
    return {'saved':True}
def personal(session,u):
    with db() as d:
        row=d.run("SELECT id,scenario FROM runs WHERE session_id=? AND stage='Published'",(session,)).fetchone()
        if not row:return []
        s=Scenario.model_validate_json(row['scenario']);slots={t.id:t for t in s.slots}
        if u['role']=='student':
            rows=d.run('SELECT exam,slot,room,seat FROM seats WHERE run=? AND student=?',(row['id'],u['identity']))
        elif u['role']=='faculty':
            rows=d.run('SELECT slot,room FROM duties WHERE run=? AND faculty=?',(row['id'],u['identity']))
        else:raise HTTPException(403,'Use the administrative reports.')
        return sorted([dict(**dict(r),date=str(slots[r['slot']].day),start=str(slots[r['slot']].start)[:5]) for r in rows],key=lambda x:(x['date'],x['start']))
@app.get('/api/personal/{session}')
def portal(session:Id,u=Depends(user)):return personal(session,u)
def attachment(data,mime,name):return Response(data,media_type=mime,headers={'Content-Disposition':f'attachment; filename="{name}"'})
@app.get('/api/personal/{session}/report/{fmt}')
def personal_report(session:Id,fmt:str,u=Depends(user)):
    rows=personal(session,u);cols=['date','start','slot','room']+(['exam','seat'] if u['role']=='student' else [])
    return attachment(*report(rows,fmt,'Personal schedule',cols),'personal.'+fmt)
@app.get('/api/reports/{key}/{kind}/{fmt}')
def export(key:str,kind:Literal['timetable','attendance','duties'],fmt:Literal['csv','xlsx','pdf'],u=Depends(admin)):
    v=read(key);sol=(v['result'] or {}).get('solution')
    if not sol:raise ValueError('No valid timetable for this run.')
    ts={t['id']:t for t in v['scenario']['slots']}
    if kind=='timetable':
        rows=[{'exam':e,'slot':t} for e,t in sol['slots'].items()];cols=['date','start','exam','slot']
    elif kind=='attendance':rows=sol['seats'];cols=['date','slot','room','seat','student','exam']
    else:rows=sol['duties'];cols=['date','slot','room','faculty']
    rows=sorted([dict(r,date=ts[r['slot']]['day'],start=ts[r['slot']]['start']) for r in rows],key=lambda r:(r['date'],r['start'],r.get('room',''),r.get('seat',0)))
    return attachment(*report(rows,fmt,kind.title()+' | '+v['stage'],cols),kind+'.'+fmt)
app.mount('/',StaticFiles(directory=ROOT/'web',html=True),name='web')
