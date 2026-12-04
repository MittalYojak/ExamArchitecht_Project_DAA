"""Single-process local deployment. SQLite by default; PostgreSQL through DATABASE_URL."""
import hashlib,hmac,os,secrets,sqlite3,time,json
from contextlib import contextmanager
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def folder():
    p=Path(os.environ.get('EXAM_STATE',ROOT/'state'));p.mkdir(parents=True,exist_ok=True);return p
class Database:
    def __init__(self):
        url=os.environ.get('DATABASE_URL')
        self.pg=bool(url)
        if url:
            import psycopg
            from psycopg.rows import dict_row
            self.conn=psycopg.connect(url,row_factory=dict_row)
        else:
            self.conn=sqlite3.connect(folder()/'exam.sqlite3',timeout=15)
            self.conn.row_factory=sqlite3.Row
            self.conn.execute('PRAGMA foreign_keys=ON')
    def run(self,sql,params=()):
        return self.conn.execute(sql.replace('?','%s') if self.pg else sql,params)
@contextmanager
def db(write=False):
    d=Database()
    try:
        if write and not d.pg:d.run('BEGIN IMMEDIATE')
        if write and d.pg:d.run('SELECT pg_advisory_xact_lock(834216)')
        yield d;d.conn.commit()
    except BaseException:d.conn.rollback();raise
    finally:d.conn.close()
def init(recover=False):
    schema=(ROOT/'backend/schema.sql').read_text()
    with db(True) as d:
        for statement in schema.split(';'):
            if statement.strip():d.run(statement)
        if recover:d.run("UPDATE runs SET stage='Interrupted' WHERE stage IN ('Queued','Running')")
def pwd(password,salt):return hashlib.scrypt(password.encode(),salt=bytes.fromhex(salt),n=2**14,r=8,p=1).hex()
def create_user(name,role,identity):
    password=secrets.token_urlsafe(15);salt=secrets.token_hex(16)
    with db(True) as d:
        if d.run('SELECT login FROM users WHERE login=?',(name,)).fetchone():return None
        d.run('INSERT INTO users VALUES(?,?,?,?,?)',(name,role,identity,salt,pwd(password,salt)))
    return password
def login(name,password):
    with db(True) as d:
        row=d.run('SELECT * FROM users WHERE login=?',(name,)).fetchone()
        digest=pwd(password,row['salt'] if row else '00'*16)
        if not row or not hmac.compare_digest(row['digest'],digest):return None
        token=secrets.token_urlsafe(32)
        d.run('DELETE FROM tokens WHERE expires<?',(time.time(),))
        d.run('INSERT INTO tokens VALUES(?,?,?)',(token_hash(token),name,time.time()+28800))
        return token
def token_hash(token):return hashlib.sha256(token.encode()).hexdigest()
def actor(token):
    with db() as d:
        row=d.run('SELECT u.login,u.role,u.identity FROM users u JOIN tokens t ON u.login=t.login WHERE t.hash=? AND t.expires>?',(token_hash(token),time.time())).fetchone()
        return dict(row) if row else None
def log(d,who,event,target,detail=''):
    d.run('INSERT INTO audit_log VALUES(?,?,?,?,?,?)',(secrets.token_hex(12),time.time(),who,event,target,detail))
def pack(obj):return json.dumps(obj,ensure_ascii=False,separators=(',',':'))
