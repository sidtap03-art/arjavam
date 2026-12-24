"""Eight methods for any birth. Rules are simplified encodings."""
import datetime as dt, functools, swisseph as swe
import ziwei as zw
from lunar_python import Solar
from engine import jd, reduce, DASHA
swe.set_sid_mode(swe.SIDM_LAHIRI)
AREAS=["career","relationship","money"]
_ziwei=functools.lru_cache(maxsize=512)(zw.verdict)

def verdicts(local,LAT,LON,tz,GENDER,years):
    """{year: {method: [career, relationship, money]}} with -1/0/+1"""
    utc=local-dt.timedelta(hours=tz)
    SIGN="Ari Tau Gem Can Leo Vir Lib Sco Sag Cap Aqu Pis".split()
    B=dict(Sun=swe.SUN,Moon=swe.MOON,Mars=swe.MARS,Mercury=swe.MERCURY,Jupiter=swe.JUPITER,Venus=swe.VENUS,Saturn=swe.SATURN,Rahu=swe.MEAN_NODE)
    F=swe.FLG_MOSEPH|swe.FLG_SPEED; J=jd(utc)
    def pos(j,sid=True):
        d={n:swe.calc_ut(j,b,F|(swe.FLG_SIDEREAL if sid else 0))[0] for n,b in B.items()}
        out={n:v[0] for n,v in d.items()}; retro=[n for n,v in d.items() if v[3]<0 and n!="Rahu"]
        out["Ketu"]=(out["Rahu"]+180)%360; return out,retro
    P,R=pos(J); asc=swe.houses_ex(J,LAT,LON,b'W',swe.FLG_SIDEREAL)[1][0]; L=int(asc/30)

    W,_=pos(J,False); h=swe.houses_ex(J,LAT,LON,b'P')[1]; W["Asc"],W["MC"]=h[0],h[1]
    sg=lambda x:(x>0)-(x<0); S={n:int(x/30) for n,x in P.items()}
    LORD="Mars Venus Mercury Moon Sun Mercury Venus Mars Jupiter Saturn Saturn Jupiter".split()
    house=lambda s:(s-L)%12+1
    owns=lambda p:[house(s) for s in range(12) if LORD[s]==p]
    mid=lambda y:dt.datetime(y,7,1)
    def periods(moon,birth):
        i=int(moon/(360/27)); k=i%9; start=birth-dt.timedelta(days=(moon%(360/27))/(360/27)*DASHA[k][1]*365.25)
        for m in range(9):
            maha,yrs=DASHA[(k+m)%9]; s=start
            for a in range(9):
                an,ay=DASHA[(k+m+a)%9]; e=s+dt.timedelta(days=yrs*ay/120*365.25); yield s,e,maha,an; s=e
            start+=dt.timedelta(days=yrs*365.25)
    def at(moon,when): return next((m,a) for s,e,m,a in periods(moon,utc) if s<=when<e)

    def parashari(y):
        q,_=pos(jd(mid(y))); out=[]
        for good in ({10,1},{7,2},{2,11}):
            score=0
            for p in at(P["Moon"],mid(y)):
                h={house(S[p])}|set(owns(p)); score+=bool(h&good)-bool(h&{8,12})
            for n,asp in (("Jupiter",(0,4,6,8)),("Saturn",(0,2,6,9))):
                hit={(house(int(q[n]/30))-1+a)%12+1 for a in asp}
                if hit&good: score+=1 if n=="Jupiter" else -1
            out.append(sg(score))
        return out

    def kp(y):
        swe.set_sid_mode(swe.SIDM_KRISHNAMURTI)
        q,_=pos(J); cusps=swe.houses_ex(J,LAT,LON,b'P',swe.FLG_SIDEREAL)[0]
        swe.set_sid_mode(swe.SIDM_LAHIRI)
        def inhouse(x): return next(h+1 for h in range(12) if (x-cusps[h])%360<(cusps[(h+1)%12]-cusps[h])%360)
        def own(p): return {h+1 for h in range(12) if LORD[int(cusps[h]/30)]==p}
        def signifies(p):
            star=DASHA[int(q[p]/(360/27))%9][0]; return {inhouse(q[star]),inhouse(q[p])}|own(star)|own(p)
        hs=[signifies(p) for p in at(q["Moon"],mid(y))]
        return [sg(sum(len(h&g)-len(h&b) for h in hs)) for g,b in (({2,6,10,11},{5,9,12}),({2,7,11},{1,6,10}),({2,6,11},{5,8,12}))]

    AV={ # Parashara bindu tables: houses counted from Sun,Moon,Mars,Mercury,Jupiter,Venus,Saturn,Lagna
    "Sun":["1 2 4 7 8 9 10 11","3 6 10 11","1 2 4 7 8 9 10 11","3 5 6 9 10 11 12","5 6 9 11","6 7 12","1 2 4 7 8 9 10 11","3 4 6 10 11 12"],
    "Moon":["3 6 7 8 10 11","1 3 6 7 10 11","2 3 5 6 9 10 11","1 3 4 5 7 8 10 11","1 4 7 8 10 11 12","3 4 5 7 9 10 11","3 5 6 11","3 6 10 11"],
    "Mars":["3 5 6 10 11","3 6 11","1 2 4 7 8 10 11","3 5 6 11","6 10 11 12","6 8 11 12","1 4 7 8 9 10 11","1 3 6 10 11"],
    "Mercury":["5 6 9 11 12","2 4 6 8 10 11","1 2 4 7 8 9 10 11","1 3 5 6 9 10 11 12","6 8 11 12","1 2 3 4 5 8 9 11","1 2 4 7 8 9 10 11","1 2 4 6 8 10 11"],
    "Jupiter":["1 2 3 4 7 8 9 10 11","2 5 7 9 11","1 2 4 7 8 10 11","1 2 4 5 6 9 10 11","1 2 3 4 7 8 10 11","2 5 6 9 10 11","3 5 6 12","1 2 4 5 6 7 9 10 11"],
    "Venus":["8 11 12","1 2 3 4 5 8 9 11 12","3 5 6 9 11 12","3 5 6 9 11","5 8 9 10 11","1 2 3 4 5 8 9 10 11","3 4 5 8 9 10 11","1 2 3 4 5 8 9 11"],
    "Saturn":["1 2 4 7 8 10 11","3 6 11","3 5 6 10 11 12","6 8 9 10 11 12","5 6 11 12","6 11 12","3 5 6 11","1 3 4 6 10 11"]}
    refs=[S[p] for p in "Sun Moon Mars Mercury Jupiter Venus Saturn".split()]+[L]
    BAV={p:[sum(str((s-r)%12+1) in t.split() for r,t in zip(refs,AV[p])) for s in range(12)] for p in AV}
    totals={p:sum(v) for p,v in BAV.items()}
    assert list(totals.values())==[48,49,39,54,56,52,39],totals
    def ashtaka(y):
        q,_=pos(jd(mid(y))); b=BAV["Jupiter"][int(q["Jupiter"]/30)]+BAV["Saturn"][int(q["Saturn"]/30)]
        return [1 if b>=9 else -1 if b<=6 else 0]*3   # no area split in this rule

    def western(y):
        sc=[0,0,0]; targets=[[W["Sun"],W["MC"]],[W["Venus"],(W["Asc"]+180)%360],[W["Venus"],W["Jupiter"]]]
        for m in range(1,13):
            q,_=pos(jd(dt.datetime(y,m,15)),False)
            for i,ts in enumerate(targets):
                for t in ts:
                    for n in ("Jupiter","Saturn"):
                        d=abs((q[n]-t+180)%360-180)
                        if min(abs(d-60),abs(d-120))<5 or (n=="Jupiter" and d<5): sc[i]+=1
                        if min(abs(d-90),abs(d-180))<5 or (n=="Saturn" and d<5): sc[i]-=1
        return [sg(x) if abs(x)>1 else 0 for x in sc]


    ec=Solar.fromYmdHms(local.year,local.month,local.day,local.hour,local.minute,0).getLunar().getEightChar()
    STEMS="甲乙丙丁戊己庚辛壬癸"; BR="子丑寅卯辰巳午未申酉戌亥"
    master=STEMS.index(ec.getDayGan())//2; daybr=BR.index(ec.getDayZhi())
    def bazi(y):
        god=((y-4)%10//2-master)%5; yb=(y-4)%12
        wealth_or_officer=2 if GENDER=="male" else 3
        rel=1 if god==wealth_or_officer else -1 if god==0 else 0
        if (yb-daybr)%12==6 or (yb+daybr)%12==7: rel-=1   # clash or harm with day branch
        return [1 if god in (3,4) else -1 if god==1 else 0, sg(rel), 1 if god in (2,1) else -1 if god==0 else 0]
    def ziwei(y):
        return _ziwei(f"{local.year}-{local.month}-{local.day}",(local.hour+1)//2,GENDER,y)
    def pick(x,good,bad): return 1 if x in good else -1 if x in bad else 0
    def numerology(y):
        n=reduce(sum(map(int,f"{local.day}{local.month}{y}"))); return [pick(n,(1,8),(7,9)),pick(n,(2,6),(1,7)),pick(n,(8,),(4,7,9))]
    def tarot(y):
        c=local.day+local.month+y
        while c>21: c=sum(map(int,str(c)))
        return [pick(c,(1,4,7,10,19,21),(9,12,16)),pick(c,(3,6,19),(9,15,16)),pick(c,(3,10,19,21),(16,15,12))]
    METHODS=[parashari,kp,ashtaka,western,bazi,ziwei,numerology,tarot]

    return {y:{f.__name__:list(f(y)) for f in METHODS} for y in years}
