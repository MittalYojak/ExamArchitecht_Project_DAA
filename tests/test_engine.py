import itertools,random,unittest
from copy import deepcopy
from collections import Counter
from datetime import date
from backend.graph import build,coloring,describe
from backend.samples import sample
from backend.scheduling import generate
from backend.audit import audit
from backend.repair import repair
from backend.domain import Scenario

def tiny(seed=0):
    rng=random.Random(seed)
    students=[dict(id=f'S{i}',programme='CSE',semester=3+i%2) for i in range(4)]
    subjects=[dict(id=e,name=e,department='CSE',minutes=60) for e in 'ABC']
    regs=[dict(student='S'+str(i),subject=e) for i,e in enumerate('ABC')]
    regs.extend(dict(student='S3',subject=e,kind='backlog') for e in rng.sample(list('ABC'),rng.randrange(1,4)))
    slots=[dict(id='T'+str(i),day='2026-12-0'+str(1+i//2),start=['09:00','11:00'][i%2],end=['10:00','12:00'][i%2]) for i in range(3)]
    for spec in subjects:
        spec['allowed']=rng.sample(['T0','T1','T2'],rng.randint(1,3))
    return Scenario(name='Oracle case',students=students,subjects=subjects,registrations=regs,slots=slots,
        rooms=[dict(id='R',building='A',rows=2,cols=4,accessible=[1,2])],
        faculty=[dict(id='F',department='CSE',daily_limit=3)],policy={'weights':{'same_day':100}})
def check_oracle(seed):
    s=tiny(seed)
    # Enumerate all 27 calendars. Sufficient seats, full availability, single mixed room.
    vals=[]
    for times in itertools.product(s.slots,repeat=3):
        mapping=dict(zip('ABC',times))
        if any(mapping[e.id].id not in e.allowed for e in s.subjects):continue
        cost=0;ok=True
        for u in s.students:
            ts=[mapping[r.subject] for r in s.registrations if r.student==u.id]
            if len({t.id for t in ts})<len(ts):ok=False;break
            cost+=sum(a.day==b.day for a,b in itertools.combinations(ts,2))
        if ok:vals.append(cost)
    r=generate(s,2)
    if not vals:assert r['status']=='INFEASIBLE',r
    else:
        assert r['status']=='OPTIMAL' and r['metrics']['same_day_pairs']==min(vals),r
        assert not audit(s,r['solution'])
class OracleCases(unittest.TestCase):pass
for seed in range(72):
    setattr(OracleCases,f'test_calendar_{seed:03}',lambda self,n=seed:check_oracle(n))

class GraphCases(unittest.TestCase):pass
def graph_case(seed,method):
    rng=random.Random(seed);n=seed%11+1;g={f'E{i}':Counter() for i in range(n)}
    for a,b in itertools.combinations(g,2):
        if rng.random()<(seed%7)/6:g[a][b]=g[b][a]=rng.randint(1,30)
    c=coloring(g,method);d=describe(g)
    assert set(c)==set(g) and all(c[e]!=c[f] for e in g for f in g[e])
    assert len(d['clique'])<=len(set(c.values()))
    assert sorted(x for group in d['components'] for x in group)==sorted(g)
    assert c==coloring(g,method)
for method in ('greedy','welsh_powell','dsatur'):
    for seed in range(84):
        setattr(GraphCases,f'test_{method}_{seed:03}',lambda self,n=seed,m=method:graph_case(n,m))

class OperationalCases(unittest.TestCase):
    def setUp(self):
        self.s=sample();self.r=generate(self.s,1,'greedy');self.sol=self.r['solution']
    def test_graph_intersections(self):
        g=build(self.s)
        sets={e.id:{r.student for r in self.s.registrations if r.subject==e.id} for e in self.s.subjects}
        for a,b in itertools.combinations(sets,2):self.assertEqual(g[a][b],len(sets[a]&sets[b]))
    def test_duplicate_registration(self):
        d=self.s.model_dump();d['registrations'].append(d['registrations'][0])
        with self.assertRaises(ValueError):Scenario.model_validate(d)
    def test_orphan_registration(self):
        d=self.s.model_dump();d['registrations'][0]['subject']='Missing'
        with self.assertRaises(ValueError):Scenario.model_validate(d)
    def test_missing_assignment(self):
        del self.sol['slots'][next(iter(self.sol['slots']))];self.assertTrue(audit(self.s,self.sol))
    def test_missing_seat(self):
        self.sol['seats'].pop();self.assertTrue(audit(self.s,self.sol))
    def test_duplicate_seat(self):
        self.sol['seats'].append(self.sol['seats'][0]);self.assertTrue(audit(self.s,self.sol))
    def test_accessibility(self):
        for room in self.s.rooms:room.accessible=[]
        self.assertTrue(any('H10' in x for x in audit(self.s,self.sol)))
    def test_closed_room(self):
        for room in self.s.rooms:room.closed=[s.id for s in self.s.slots]
        self.assertTrue(any('H09' in x for x in audit(self.s,self.sol)))
    def test_missing_invigilator(self):
        self.sol['duties'].pop();self.assertTrue(audit(self.s,self.sol))
    def test_double_duty(self):
        self.sol['duties'].append(self.sol['duties'][0]);self.assertTrue(audit(self.s,self.sol))
    def test_locked(self):
        self.s.subjects[0].locked='absent';self.assertTrue(audit(self.s,self.sol))
    def test_exam_duration(self):
        self.s.subjects[0].minutes=480;self.assertTrue(audit(self.s,self.sol))
    def test_blocked_seat(self):
        row=self.sol['seats'][0];next(r for r in self.s.rooms if r.id==row['room']).blocked.append(row['seat'])
        self.assertTrue(audit(self.s,self.sol))
    def test_cancel(self):
        r=generate(self.s,10,cancel=lambda:True);self.assertTrue(r['cancelled'])
    def test_timeout(self):
        r=generate(self.s,0);self.assertEqual(r['status'],'TIMEOUT_NO_SOLUTION')
    def test_holiday_repair(self):
        updated=self.s.model_copy(deep=True)
        day=next(t.day for t in updated.slots if t.id==next(iter(self.sol['slots'].values())))
        updated.policy.holidays=[day]
        r=repair(updated,(self.s,self.sol),self.sol['slots'],1,'hybrid',lambda:False,lambda n:None)
        self.assertTrue(r['solution']);self.assertFalse(audit(updated,r['solution']));self.assertTrue(r['metrics']['moved'])
    def test_overlap_different_ids(self):
        s=tiny();s.slots[1].day=s.slots[0].day;s.slots[1].start=s.slots[0].start;s.slots[1].end=s.slots[0].end
        for e,t in zip(s.subjects,['T0','T1','T2']):e.allowed=[t]
        if not any(r.student=='S0' and r.subject=='B' for r in s.registrations):
            from backend.domain import Registration
            s.registrations.append(Registration(student='S0',subject='B'))
        self.assertEqual(generate(s)['status'],'INFEASIBLE')
    def test_staff_shortage(self):
        for f in self.s.faculty:f.unavailable=[s.id for s in self.s.slots]
        self.assertEqual(generate(self.s)['status'],'INFEASIBLE')
    def test_zero_rooms_available(self):
        for r in self.s.rooms:r.closed=[s.id for s in self.s.slots]
        self.assertEqual(generate(self.s)['status'],'INFEASIBLE')
    def test_split_room(self):
        self.assertTrue(any(len({r['room'] for r in self.sol['seats'] if r['exam']==e})>1 for e in self.sol['slots']))
    def test_nonmixed(self):
        self.s.policy.mixed=False;r=generate(self.s,1);self.assertIsNotNone(r['solution']);self.assertFalse(audit(self.s,r['solution']))
