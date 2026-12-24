import json, os, sys, time, hmac, hashlib, threading, pathlib, datetime as dt
from http.server import BaseHTTPRequestHandler
from http.cookies import SimpleCookie
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/"lib"))
import brain, talk, places
ROOT=pathlib.Path(__file__).resolve().parent.parent
LOCK=threading.Lock(); _db=None
def db():
    global _db
    if _db is None:
        if os.environ.get("VERCEL") and not (os.environ.get("DATABASE_URL") or os.environ.get("POSTGRES_URL")): raise RuntimeError("DATABASE_URL is not set")
        _db=brain.connect(os.environ.get("APP_DB",str(ROOT/"app.db")))
    return _db
def passcode():
    p=os.environ.get("APP_PASSCODE","")
    if len(p)<6: raise RuntimeError("APP_PASSCODE is not set (6+ characters)")
    return p.encode()
def sign(owner): return hmac.new(passcode(),owner.encode(),hashlib.sha256).hexdigest()
def owner_of(cookie):
    c=SimpleCookie(cookie or "")
    if "g" not in c or "." not in c["g"].value: return None
    owner,mac=c["g"].value.split(".",1)
    if not hmac.compare_digest(mac.encode(),sign(owner).encode()): return None
    return owner if owner=="admin" or brain.code_active(db(),owner) else None
def clean(d):
    """Accept only well-formed birth details."""
    out={"date":dt.date.fromisoformat(d["date"]).isoformat(),"gender":"female" if d.get("gender")=="female" else "male","time":"","lat":"","lon":"","tz":"5.5"}
    if not 1900<=int(out["date"][:4])<=dt.date.today().year: raise ValueError("date")
    if d.get("time"): out["time"]=dt.time.fromisoformat(d["time"]).strftime("%H:%M")
    if d.get("zone") and d.get("lat") and d.get("lon"):   # a place picked from the list
        d={**d,"tz":places.offset(str(d["zone"]),out["date"],out["time"])}
        out["place"]=str(d.get("place",""))[:120]
    if d.get("lat") not in ("",None) and d.get("lon") not in ("",None):
        lat,lon,tz=float(d["lat"]),float(d["lon"]),float(d.get("tz") or 5.5)
        if not (-66<=lat<=66 and -180<=lon<=180 and -12<=tz<=14): raise ValueError("place")
        out.update(lat=str(lat),lon=str(lon),tz=str(tz))
    return out
def handle(d,cookie,ip,secure):
    """Returns (status, body, cookie)."""
    a=d.get("action"); flag="; Secure" if secure else ""
    if a=="login":
        db().execute("DELETE FROM attempt WHERE at<?",(time.time()-600,))
        if db().execute("SELECT COUNT(*) FROM attempt WHERE ip=?",(ip,)).fetchone()[0]>=10: return 429,{"error":"tries"},None
        code=str(d.get("code",""))[:100]
        o="admin" if hmac.compare_digest(code.encode(),passcode()) else brain.code_owner(db(),code)
        if not o:
            db().execute("INSERT INTO attempt VALUES(?,?)",(ip,time.time())); return 401,{"error":"passcode"},None
        return 200,{"ok":True},f"g={o}.{sign(o)}; HttpOnly; SameSite=Strict; Path=/; Max-Age=31536000"+flag
    if a=="logout": return 200,{"ok":True},"g=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0"+flag
    owner=owner_of(cookie)
    if not owner: return 401,{"error":"locked"},None
    if a=="people": return 200,{"people":brain.people(db(),owner),"admin":owner=="admin"},None
    if str(a).startswith("code"):   # managing access codes is for the admin passcode only
        if owner!="admin": return 403,{"error":"unknown"},None
        if a=="code_new":
            label=str(d.get("label","")).strip()[:60]
            if not label: return 400,{"error":"details"},None
            return 200,{"code":brain.new_code(db(),label),"codes":brain.codes(db())},None
        if a=="code_check": return 200,talk.check(),None
        cid=str(d.get("id",""))
        if a=="code_set": brain.set_code(db(),cid,d.get("active") is True)
        elif a=="code_delete": brain.delete_code(db(),cid)
        elif a!="codes": return 400,{"error":"unknown"},None
        return 200,{"codes":brain.codes(db())},None
    if a=="save":
        name=str(d.get("name","")).strip()[:60]
        if not name: return 400,{"error":"details"},None
        try: data=clean(d)
        except (ValueError,KeyError,TypeError,OSError): return 400,{"error":"details"},None
        return 200,{"user":brain.save_person(db(),name,data,owner)},None
    if a=="places": return 200,{"places":places.search(str(d.get("q",""))[:60])},None
    user=str(d.get("user",""))
    if not brain.owns(db(),owner,user): return 404,{"error":"missing"},None
    if a=="history": return 200,{"messages":brain.history(db(),user)},None
    if a=="delete":
        (brain.delete_person if d.get("what")=="person" else brain.delete_chat)(db(),user); return 200,{"ok":True},None
    if a=="translate":
        text=str(d.get("text","")).strip()[:4000]; to=d.get("to")
        if not text or to not in ("en","hi"): return 400,{"error":"empty"},None
        out=talk.translate(text,to)
        if out is None: return 503,{"error":"chat"},None
        return 200,{"text":out},None
    if a=="chat":
        text=str(d.get("text","")).strip()[:1000]
        if not text: return 400,{"error":"empty"},None
        reply=talk.reply(db(),user,text)
        if reply is None: return 503,{"error":"chat"},None
        return 200,{"reply":reply},None
    return 400,{"error":"unknown"},None
class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        cookie=None
        try:
            n=int(self.headers.get("Content-Length",0))
            if not 0<n<=10000 or "application/json" not in self.headers.get("Content-Type",""): raise ValueError("bad request")
            d=json.loads(self.rfile.read(n))
            ip=(self.headers.get("x-real-ip") or self.client_address[0])
            with LOCK: status,body,cookie=handle(d,self.headers.get("Cookie"),ip,self.headers.get("x-forwarded-proto")=="https")
        except Exception as e:
            print("error:",type(e).__name__,e); status,body=500,{"error":"server"}
        out=json.dumps(body,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type","application/json; charset=utf-8"); self.send_header("Cache-Control","no-store"); self.send_header("Content-Length",str(len(out)))
        if cookie: self.send_header("Set-Cookie",cookie)
        self.end_headers(); self.wfile.write(out)
