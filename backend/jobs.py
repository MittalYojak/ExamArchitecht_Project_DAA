from concurrent.futures import ThreadPoolExecutor
from threading import Event,Lock
from uuid import uuid4
import time,json,traceback
from .domain import Scenario
from .scheduling import generate
from .audit import audit
from .repair import repair
from .storage import db,pack,log

pool=ThreadPoolExecutor(max_workers=1,thread_name_prefix='exam-search')
flags={};lock=Lock()
def start(s,config,who,session,parent):
    key=uuid4().hex;flag=Event();previous=None;old=None
    with db(True) as d:
        if parent:
            row=d.run('SELECT session_id,stage,result,scenario FROM runs WHERE id=?',(parent,)).fetchone()
            if not row or row['session_id']!=session or row['stage']!='Published':raise ValueError('Repair requires the current published parent.')
            old=(Scenario.model_validate_json(row['scenario']),json.loads(row['result'])['solution']);previous=old[1]['slots']
        for f in s.faculty:
            record=d.run('SELECT slots FROM availability WHERE session_id=? AND faculty=?',(session,f.id)).fetchone()
            if record:
                f.unavailable=sorted(set(f.unavailable)|set(json.loads(record['slots'])))
        s=Scenario.model_validate(s.model_dump())
        d.run('INSERT INTO runs(id,session_id,parent,created,stage,scenario,config) VALUES(?,?,?,?,?,?,?)',(key,session,parent,time.time(),'Queued',s.model_dump_json(),pack(config)))
        log(d,who,'Generate',key)
    with lock:flags[key]=flag
    pool.submit(work,key,s,config,previous,flag,old)
    return key
def work(key,s,config,previous,flag,old):
    def progress(nodes):
        with db(True) as d:d.run('UPDATE runs SET nodes=? WHERE id=?',(nodes,key))
    try:
        with db(True) as d:d.run("UPDATE runs SET stage='Running' WHERE id=?",(key,))
        r=(repair(s,old,previous,config['seconds'],config['method'],flag.is_set,progress) if old else
           generate(s,config['seconds'],config['method'],previous,flag.is_set,progress))
        stage='Generated' if r['solution'] else r['status']
        with db(True) as d:
            d.run('UPDATE runs SET stage=?,result=?,nodes=? WHERE id=?',(stage,pack(r),r['nodes'],key))
            if r['solution']:
                sol=r['solution']
                for e,t in sol['slots'].items():d.run('INSERT INTO assignments VALUES(?,?,?)',(key,e,t))
                for x in sol['seats']:d.run('INSERT INTO seats VALUES(?,?,?,?,?,?)',(key,x['exam'],x['student'],x['slot'],x['room'],x['seat']))
                for x in sol['duties']:d.run('INSERT INTO duties VALUES(?,?,?,?)',(key,x['slot'],x['room'],x['faculty']))
            log(d,'scheduler',stage,key,r['status'])
    except Exception:
        traceback.print_exc()
        with db(True) as d:d.run("UPDATE runs SET stage='Error' WHERE id=?",(key,))
    finally:
        with lock:flags.pop(key,None)
def stop(key):
    with lock:
        flag=flags.get(key)
        if flag:flag.set()
    return bool(flag)
def transition(key,action,who):
    mapping={'validate':('Generated','Validated'),'approve':('Validated','Approved'),'publish':('Approved','Published')}
    if action not in mapping:raise ValueError('Unknown action.')
    before,after=mapping[action]
    with db(True) as d:
        row=d.run('SELECT * FROM runs WHERE id=?',(key,)).fetchone()
        if not row or row['stage']!=before:raise ValueError(f'{action} requires {before}.')
        s=Scenario.model_validate_json(row['scenario']);sol=json.loads(row['result'])['solution']
        for f in s.faculty:
            record=d.run('SELECT slots FROM availability WHERE session_id=? AND faculty=?',(row['session_id'],f.id)).fetchone()
            if record:f.unavailable=sorted(set(f.unavailable)|({t.id for t in s.slots}&set(json.loads(record['slots']))))
        errors=audit(s,sol)
        if errors:raise ValueError(errors[0])
        if action=='publish':
            active=d.run("SELECT id FROM runs WHERE session_id=? AND stage='Published'",(row['session_id'],)).fetchone()
            if (active['id'] if active else None)!=row['parent']:raise ValueError('Published parent changed. Generate a revision from the current version.')
            if active:
                d.run("UPDATE runs SET stage='Archived' WHERE id=?",(active['id'],))
                log(d,who,'Archived',active['id'],key)
        d.run('UPDATE runs SET stage=? WHERE id=?',(after,key));log(d,who,after,key)
    return after
