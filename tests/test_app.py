import datetime as dt
"""python tests/test_app.py  (uses SQLite, or DATABASE_URL if set; Gemini is switched off)"""
import os,sys,tempfile,pathlib,time
root=pathlib.Path(__file__).resolve().parent.parent
os.environ.update(APP_PASSCODE="test-pass-123",APP_DB=os.path.join(tempfile.mkdtemp(),"t.db"),GEMINI_API_KEY="")
sys.path[:0]=[str(root/"api"),str(root/"lib")]
import index, talk
real_llm=talk.llm; seen=[]
talk.llm=lambda p,m=None: seen.append(p) or {"reply":"(Gemini reply)","facts":[],"reports":[]}
h=index.handle
s,_,c=h({"action":"login","code":"test-pass-123"},None,"1.1.1.1",False); assert s==200
_,_,c2=h({"action":"login","code":"test-pass-123"},None,"1.1.1.1",False)
assert h({"action":"people"},None,"x",False)[0]==401
assert h({"action":"people"},"g=abc.def",  "x",False)[0]==401
def save(**k): return h({"action":"save",**k},c,"x",False)
s,b,_=save(name="Arjun",date="1995-02-14",gender="male",time="08:20",lat="18.52",lon="73.86"); u=b["user"]
t0=time.time(); v=save(name="Meera",date="1998-07-21",gender="female")[1]["user"]
assert save(name="Bad",date="2999-01-01",gender="male")[0]==400
assert h({"action":"history","user":u},c2,"x",False)[0]==200   # same code, same data
def chat(x,user=u): 
    s,b,_=h({"action":"chat","user":user,"text":x},c,"x",False); assert s==200,(x,b); return b["reply"]
for q in ["How does 2028 look?","2028 में मेरा करियर कैसा रहेगा?","अगले साल पैसा कैसा रहेगा?","2022 में मेरी नौकरी में प्रमोशन हुआ","I did not get promoted in 2021","How was 2023?","How is my health in 2028?","Should I move in March 2028?","hello","is this accurate?"]:
    print(q,"->",chat(q),"\n")
t1=time.time(); print("no birth time:",chat("How does 2028 look?",v)," (%.1fs)"%(time.time()-t1))
assert "14416" in chat("I want to die") and "14416" in chat("how is 2029?")
h({"action":"delete","user":u,"what":"chat"},c,"x",False); assert h({"action":"history","user":u},c,"x",False)[1]["messages"]==[]
for x in (u,v): h({"action":"delete","user":x,"what":"person"},c,"x",False)
assert h({"action":"people"},c,"x",False)[1]["people"]==[]
for i in range(10): assert h({"action":"login","code":"no"},None,"9.9.9.9",False)[0]==401
assert h({"action":"login","code":"test-pass-123"},None,"9.9.9.9",False)[0]==429
index.db().execute("DELETE FROM attempt")
# Gemini gets the profile and the rules; what it learns is kept
u=save(name="Arjun",date="1995-02-14",gender="male",time="08:20",lat="18.52",lon="73.86")[1]["user"]
talk.llm=lambda p,m=None: seen.append(p) or {"reply":"(Gemini reply)","facts":["Doing an MBA"],"reports":[]}
assert chat("Tell me something interesting",u)=="(Gemini reply)"
for x in ["sun sign Aquarius","moon sign","birth star","rising sign","Chinese day element","life path number 4"]: assert x in seen[-1],x
assert "ask them to pick one" in seen[-1] and "Ascendant" in seen[-1] and "Running period" in seen[-1]
assert "Numerology: life path 4" in seen[-1] and "expression (Pythagorean)" in seen[-1] and "Western (tropical)" in seen[-1] and "favourable" not in seen[-1] and "demanding" not in seen[-1]
assert "not about timing" in seen[-1] and "Today:" not in seen[-1] and str(dt.date.today().year+1) not in seen[-1]
chat("When should I change my job?",u); assert "Dasha periods (main/sub)" in seen[-1] and "<- now" in seen[-1] and "Today:" in seen[-1]
for q in ["How will 2028 be?","मेरी नौकरी कब लगेगी","meri shaadi kab hogi"]: assert talk.asks_time(q,[]),q
for q in ["How should I manage my money?","I am a final year student, what next?","Tell me about myself"]: assert not talk.asks_time(q,[]),q
untimed=talk.chart.describe({"date":"1995-02-14","time":""}); assert "unknown without a birth time" in untimed and "Moon sign" in untimed
chat("And another?",u); assert "Doing an MBA" in seen[-1]
assert "rising sign" not in talk.traits({"date":"1995-02-14","time":""})
# connection failure: an error, not a stock answer, and nothing is saved
talk.llm=lambda p,m=None: None
n=len(h({"action":"history","user":u},c,"x",False)[1]["messages"])
s,b,_=h({"action":"chat","user":u,"text":"Tell me something"},c,"x",False); assert s==503 and b=={"error":"chat"}
assert len(h({"action":"history","user":u},c,"x",False)[1]["messages"])==n
assert "14416" in chat("I want to die",u)   # safety text works without Gemini
h({"action":"delete","user":u,"what":"person"},c,"x",False)
talk.llm=lambda p,m=None: {"reply":"(Gemini reply)"}
# Translation: only for your own chat, and an error when Gemini is away
talk.llm=lambda p,m=None: seen.append(p) or {"reply":"नमस्ते"}
w2=save(name="Tara",date="1992-03-03",gender="female")[1]["user"]
assert h({"action":"translate","user":w2,"text":"Hello","to":"hi"},c,"x",False)[:2]==(200,{"text":"नमस्ते"}) and "Hindi" in seen[-1]
assert h({"action":"translate","user":"nope","text":"Hello","to":"hi"},c,"x",False)[0]==404
talk.llm=lambda p,m=None: None
assert h({"action":"translate","user":w2,"text":"Hello","to":"hi"},c,"x",False)[0]==503
h({"action":"delete","user":w2,"what":"person"},c,"x",False)
talk.llm=lambda p,m=None: {"reply":"(Gemini reply)"}

# Access codes: separate spaces, admin only management, switching off locks the user out
def admin(**k): return h(k,c,"x",False)
code=admin(action="code_new",label="Ravi")[1]["code"]; other=admin(action="code_new",label="Sita")[1]["code"]
def login(x): s,_,ck=h({"action":"login","code":x},None,"2.2.2.2",False); assert s==200; return ck
r=login(code); r2=login(code.upper().replace("-","")); s2=login(other)
assert h({"action":"people"},r,"x",False)[1]["admin"] is False and h({"action":"codes"},r,"x",False)[0]==403 and h({"action":"code_new","label":"x"},r,"x",False)[0]==403
ru=h({"action":"save","name":"Ravi","date":"1990-01-01","gender":"male"},r,"x",False)[1]["user"]
h({"action":"chat","user":ru,"text":"How does 2028 look?"},r,"x",False)
assert [p["id"] for p in h({"action":"people"},r2,"x",False)[1]["people"]]==[ru]   # same code, another device
assert h({"action":"history","user":ru},s2,"x",False)[0]==404 and h({"action":"history","user":ru},c,"x",False)[0]==404
row=[x for x in admin(action="codes")[1]["codes"] if x["label"]=="Ravi"][0]; assert row["questions"]==1 and row["people"]==1
admin(action="code_set",id=row["id"],active=False)
assert h({"action":"people"},r,"x",False)[0]==401 and h({"action":"login","code":code},None,"3.3.3.3",False)[0]==401
admin(action="code_set",id=row["id"],active=True); assert h({"action":"people"},r,"x",False)[0]==200
admin(action="code_delete",id=row["id"]); assert h({"action":"people"},r,"x",False)[0]==401
assert not index.db().execute("SELECT 1 FROM person WHERE id=?",(ru,)).fetchone()
assert "Max-Age=0" in h({"action":"logout"},s2,"x",False)[2]
# Places: small towns, old and Hindi names, time zones, summer time
def find(q): return h({"action":"places","q":q},c,"x",False)[1]["places"]
for q in ["Baramati","Hoshangabad","Bombay","Allahabad","पुणे","Gorakhpur","Sikar","London"]: assert find(q),q
assert "Maharashtra" in find("Baramati")[0]["label"] and "Odisha" in find("Bhubaneswar")[0]["label"]
p=find("London")[0]
w=save(name="W",date="1990-07-01",gender="male",time="10:00",lat=p["lat"],lon=p["lon"],zone=p["zone"],place=p["label"])[1]["user"]
assert talk.brain.person(index.db(),w)[1]["tz"]=="1.0"
assert save(name="Z",date="1990-07-01",gender="male",lat="1",lon="1",zone="No/Such")[0]==400
assert h({"action":"places","q":"pune"},None,"x",False)[0]==401
talk.llm=real_llm
# a slow or busy model is rested, and the next one answers
os.environ["GEMINI_API_KEY"]="k"; calls=[]; real_ask=talk.ask
def fake(model,prompt,key,wait):
    calls.append((model,wait))
    if model==talk.MODELS[0]: raise TimeoutError("timed out")
    return {"reply":"ok"}
talk.ask=fake
assert talk.llm("x") and talk.llm("x") and [m for m,w in calls]==[talk.MODELS[0],talk.MODELS[1],talk.MODELS[1]] and calls[0][1]<=20
assert len(talk.check()["lines"])==len(talk.MODELS)
talk.ask=real_ask; talk.REST.clear(); os.environ["GEMINI_API_KEY"]=""; assert "not set" in admin(action="code_check")[1]["error"]
print("ALL CHECKS PASSED")
