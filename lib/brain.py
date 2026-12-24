"""Storage (Postgres when DATABASE_URL is set, otherwise SQLite), learning and anti-gaming."""
import os, json, math, uuid, sqlite3, hashlib, secrets, datetime as dt
AREAS=["career","relationship","money"]
TABLES=["person(id TEXT PRIMARY KEY,name TEXT,data TEXT,owner TEXT)",
 "locked(user_id TEXT,year INT,area TEXT,votes TEXT,told INT DEFAULT 0,PRIMARY KEY(user_id,year,area))",
 "report(user_id TEXT,year INT,area TEXT,outcome INT,status TEXT,weight REAL,ts TEXT,PRIMARY KEY(user_id,year,area))",
 "fact(seq {serial},user_id TEXT,body TEXT,UNIQUE(user_id,body))",
 "message(seq {serial},user_id TEXT,role TEXT,body TEXT)",
 "attempt(ip TEXT,at REAL)",
 "access(id TEXT PRIMARY KEY,label TEXT,hash TEXT UNIQUE,active INT,used TEXT)"]
class DB:
    def __init__(self,path=None,url=None):
        self.url=url; self.path=path; self.open()
        serial="BIGSERIAL PRIMARY KEY" if url else "INTEGER PRIMARY KEY AUTOINCREMENT"
        for t in TABLES: self.execute("CREATE TABLE IF NOT EXISTS "+t.format(serial=serial))
    def open(self):
        if self.url:
            import psycopg
            self.c=psycopg.connect(self.url,autocommit=True,prepare_threshold=None)
        else: self.c=sqlite3.connect(self.path,check_same_thread=False,isolation_level=None)
    def execute(self,sql,args=()):
        if not self.url: return self.c.execute(sql,args)
        if self.c.closed or self.c.broken: self.open()   # serverless instances sleep and drop connections
        return self.c.execute(sql.replace("?","%s"),args)
def connect(path="app.db"):
    url=os.environ.get("DATABASE_URL") or os.environ.get("POSTGRES_URL")
    return DB(path,url)

def lock(db,user,v):
    for y,ms in v.items():
        for i,a in enumerate(AREAS):
            db.execute("INSERT INTO locked(user_id,year,area,votes) VALUES(?,?,?,?) ON CONFLICT DO NOTHING",(user,y,a,json.dumps({m:x[i] for m,x in ms.items()})))
def locked_years(db,user,year):
    return db.execute("SELECT COUNT(*) FROM locked WHERE user_id=? AND year=?",(user,year)).fetchone()[0]==3
def add_report(db,user,year,area,outcome,birth_year,today=None):
    today=today or dt.date.today()
    if year>=today.year: return "ignored: year not finished"
    if year-birth_year<(16 if area!="relationship" else 14): return "ignored: too young for this"
    row=db.execute("SELECT told FROM locked WHERE user_id=? AND year=? AND area=?",(user,year,area)).fetchone()
    if not row: return "ignored: no locked verdict"
    old=db.execute("SELECT outcome,status FROM report WHERE user_id=? AND year=? AND area=?",(user,year,area)).fetchone()
    if old:
        if old[1]=="ok" and old[0]==outcome: return "already known"
        db.execute("UPDATE report SET status='conflict' WHERE user_id=? AND year=? AND area=?",(user,year,area))
        return "conflict: set aside"
    db.execute("INSERT INTO report VALUES(?,?,?,?,'ok',?,?)",(user,year,area,outcome,0.5 if row[0] else 1.0,dt.datetime.now(dt.timezone.utc).isoformat()))
    return "stored"
def rows(db,area=None):
    q="SELECT r.user_id,r.outcome,r.weight,l.votes,r.area FROM report r JOIN locked l ON l.user_id=r.user_id AND l.year=r.year AND l.area=r.area WHERE r.status='ok'"
    q,args=(q+" AND r.area=?",(area,)) if area else (q,())
    return [(u,o,w,json.loads(v),a) for u,o,w,v,a in db.execute(q+" ORDER BY r.ts",args).fetchall()]
def weights(db,user,methods):
    everyone=rows(db); users={r[0] for r in everyone}; mine=[r for r in everyone if r[0]==user]; out={}
    for m in methods:
        g=1.0
        if len(users)>=30:
            per={}
            for u,o,w,v,_ in everyone:
                if v[m]: per.setdefault(u,[]).append(v[m]==o)
            if per: g=math.exp(4*(sum(sum(x)/len(x) for x in per.values())/len(per)-0.5))
        out[m]=g*math.exp(max(-1.2,min(1.2,0.3*sum(w*v[m]*o for _,o,w,v,_ in mine))))
    return out
def override(db,area,votes):
    seen={}; base=[]
    for u,o,_,v,a in rows(db,area):
        base.append(o)
        if v==votes: seen.setdefault(u,o)
    got=list(seen.values())
    if len(got)<60: return 0
    for side in (1,-1):
        rate=sum(b==side for b in base)/len(base)
        if all(sum(x==side for x in batch)/30>max(0.6,rate+0.1) for batch in (got[:30],got[30:60])): return side
    return 0
def decide(db,user,year,area):
    votes=json.loads(db.execute("SELECT votes FROM locked WHERE user_id=? AND year=? AND area=?",(user,year,area)).fetchone()[0])
    if not any(votes.values()): return 0,"quiet"
    side=override(db,area,votes)
    if side: return side,"clear"
    w=weights(db,user,votes)
    s=sum(w[m]*v for m,v in votes.items()); total=sum(w[m] for m,v in votes.items() if v)
    if abs(s)<1e-9:
        s=next((votes[m] for m in ("parashari","kp","western","bazi","ziwei","ashtaka","numerology","tarot") if votes.get(m)),1)
        return (1 if s>0 else -1),"slight"
    share=abs(s)/total
    return (1 if s>0 else -1),("clear" if share>=0.5 else "lean" if share>=0.2 else "slight")
def mark_told(db,user,year): db.execute("UPDATE locked SET told=1 WHERE user_id=? AND year=?",(user,year))

def save_person(db,name,data,owner):
    pid=str(uuid.uuid5(uuid.NAMESPACE_OID,owner+name.strip().lower()+data["date"]))
    old=db.execute("SELECT data FROM person WHERE id=?",(pid,)).fetchone()
    if old:
        data={**json.loads(old[0]),**{k:v for k,v in data.items() if v not in ("",None)}}
        db.execute("DELETE FROM locked WHERE user_id=? AND NOT EXISTS(SELECT 1 FROM report r WHERE r.user_id=locked.user_id AND r.year=locked.year AND r.area=locked.area)",(pid,))
    db.execute("INSERT INTO person VALUES(?,?,?,?) ON CONFLICT(id) DO UPDATE SET name=excluded.name,data=excluded.data",(pid,name.strip(),json.dumps(data),owner))
    return pid
def person(db,pid):
    name,data=db.execute("SELECT name,data FROM person WHERE id=?",(pid,)).fetchone(); return name,json.loads(data)
def people(db,owner): return [{"id":i,"name":n} for i,n in db.execute("SELECT id,name FROM person WHERE owner=? ORDER BY name",(owner,)).fetchall()]
def owns(db,owner,pid): return bool(db.execute("SELECT 1 FROM person WHERE id=? AND owner=?",(pid,owner)).fetchone())
def say(db,pid,role,text): db.execute("INSERT INTO message(user_id,role,body) VALUES(?,?,?)",(pid,role,text))
def history(db,pid,n=100): return [list(r) for r in db.execute("SELECT role,body FROM message WHERE user_id=? ORDER BY seq DESC LIMIT ?",(pid,n)).fetchall()][::-1]
def add_fact(db,pid,text): db.execute("INSERT INTO fact(user_id,body) VALUES(?,?) ON CONFLICT DO NOTHING",(pid,text[:200]))
def facts(db,pid): return [r[0] for r in db.execute("SELECT body FROM fact WHERE user_id=? ORDER BY seq DESC LIMIT 30",(pid,)).fetchall()][::-1]
def delete_chat(db,pid):
    db.execute("DELETE FROM message WHERE user_id=?",(pid,)); db.execute("DELETE FROM fact WHERE user_id=?",(pid,))
def delete_person(db,pid):
    delete_chat(db,pid)
    for q in ("DELETE FROM locked WHERE user_id=?","DELETE FROM report WHERE user_id=?","DELETE FROM person WHERE id=?"): db.execute(q,(pid,))

# Access codes: each one is its own private space. Only a hash of the code is stored.
ALPHABET="abcdefghjkmnpqrstuvwxyz23456789"
def _hash(code): return hashlib.sha256("".join(c for c in code.lower() if c.isalnum()).encode()).hexdigest()
def new_code(db,label):
    raw="".join(secrets.choice(ALPHABET) for _ in range(12)); code="-".join(raw[i:i+4] for i in (0,4,8))
    db.execute("INSERT INTO access VALUES(?,?,?,1,'')",(uuid.uuid4().hex,label,_hash(code)))
    return code
def code_owner(db,code):
    row=db.execute("SELECT id FROM access WHERE hash=? AND active=1",(_hash(code),)).fetchone()
    if not row: return None
    db.execute("UPDATE access SET used=? WHERE id=?",(dt.date.today().isoformat(),row[0])); return row[0]
def code_active(db,owner): return bool(db.execute("SELECT 1 FROM access WHERE id=? AND active=1",(owner,)).fetchone())
def codes(db):
    q=("SELECT a.id,a.label,a.active,a.used,(SELECT COUNT(*) FROM person p WHERE p.owner=a.id),"
       "(SELECT COUNT(*) FROM message m JOIN person p ON p.id=m.user_id WHERE p.owner=a.id AND m.role='person') FROM access a ORDER BY a.label")
    return [dict(zip(("id","label","active","used","people","questions"),r)) for r in db.execute(q).fetchall()]
def set_code(db,cid,active): db.execute("UPDATE access SET active=? WHERE id=?",(1 if active else 0,cid))
def delete_code(db,cid):
    for p in people(db,cid): delete_person(db,p["id"])
    db.execute("DELETE FROM access WHERE id=?",(cid,))
