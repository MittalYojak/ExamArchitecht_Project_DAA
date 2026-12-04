import base64,io,json,os,tempfile,time,unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from backend.main import app
from backend.storage import create_user
from backend.samples import sample
from backend.exchange import import_table,workbook
class Workflow(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        env=patch.dict(os.environ,EXAM_STATE=tmp.name);env.start();self.addCleanup(env.stop)
        self.c=TestClient(app);self.c.__enter__();self.addCleanup(self.c.__exit__,None,None,None)
        self.pw={r:create_user(r,r,i) for r,i in [('admin','admin'),('student','S00001'),('faculty','F001')]}
        self.s=sample().model_dump(mode='json')
    def sign(self,role):
        self.assertEqual(self.c.post('/api/login',json=dict(login=role,password=self.pw[role])).status_code,200)
    def generate(self,parent=None):
        v=self.c.post('/api/runs',json=dict(scenario=self.s,method='greedy',parent=parent))
        self.assertEqual(v.status_code,202,v.text);key=v.json()['id']
        for _ in range(300):
            r=self.c.get('/api/runs/'+key).json()
            if r['stage'] not in ('Queued','Running'):break
            time.sleep(.01)
        self.assertEqual(r['stage'],'Generated',r);return key
    def test_publication_portals_and_reports(self):
        self.sign('admin');key=self.generate();p='/api/runs/'+key+'/'
        self.assertEqual(self.c.post(p+'publish').status_code,422)
        for a in ['validate','approve','publish']:self.assertEqual(self.c.post(p+a).status_code,200)
        for fmt,magic in [('csv',b'\xef\xbb\xbf'),('xlsx',b'PK'),('pdf',b'%PDF')]:
            self.assertTrue(self.c.get(f'/api/reports/{key}/attendance/{fmt}').content.startswith(magic))
        self.sign('student');rows=self.c.get('/api/personal/winter-2026').json()
        self.assertEqual(len(rows),sum(r['student']=='S00001' for r in self.s['registrations']))
        for route in ['/api/runs','/api/history',p[:-1],f'/api/reports/{key}/attendance/pdf']:
            self.assertEqual(self.c.get(route).status_code,403)
        self.sign('faculty');self.assertEqual(self.c.put('/api/availability/winter-2026/F002',json={'slots':[]}).status_code,403)
        self.assertTrue(self.c.get('/api/personal/winter-2026').json())
        self.sign('admin');second=self.generate(key)
        for a in ['validate','approve','publish']:self.assertEqual(self.c.post('/api/runs/'+second+'/'+a).status_code,200)
        self.assertEqual(self.c.get(p[:-1]).json()['stage'],'Archived')
    def test_published_snapshot_and_stale_generation(self):
        self.sign('admin');a=self.generate();b=self.generate()
        for key in [a,b]:
            for step in ['validate','approve']:self.assertEqual(self.c.post(f'/api/runs/{key}/{step}').status_code,200)
        self.assertEqual(self.c.post(f'/api/runs/{a}/publish').status_code,200)
        self.assertEqual(self.c.post(f'/api/runs/{b}/publish').status_code,422)
    def test_excel_and_csv(self):
        self.sign('admin');s=sample();self.assertEqual(import_table(s,'xlsx',workbook(s),'subjects'),s)
        bad=base64.b64encode(b'student,subject\nMISSING,CN').decode()
        r=self.c.post('/api/import',json=dict(scenario=self.s,kind='csv',table='registrations',content=bad));self.assertEqual(r.status_code,422)
        self.assertEqual(r.json()['status'],'INVALID_INPUT')
    def test_leave_before_publication(self):
        self.sign('admin');self.c.put('/api/drafts/winter-2026',json=self.s);key=self.generate()
        d=self.c.get('/api/runs/'+key).json()['result']['solution']['duties'][0]
        r=self.c.put('/api/availability/winter-2026/'+d['faculty'],json={'slots':[d['slot']]});self.assertEqual(r.status_code,200)
        self.assertEqual(self.c.post('/api/runs/'+key+'/validate').status_code,422)
    def test_authentication(self):
        self.assertEqual(self.c.get('/api/runs').status_code,401)
        self.assertEqual(self.c.post('/api/login',json={'login':'admin','password':'incorrect'}).status_code,401)
        self.sign('admin');self.c.post('/api/logout');self.assertEqual(self.c.get('/api/me').status_code,401)
