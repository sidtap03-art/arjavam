"""The full chart in words, for Gemini to read. Dated periods come only from real positions and need a birth time."""
import datetime as dt, swisseph as swe
from lunar_python import Solar
from engine import jd, DASHA

SIGNS="Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split()
STARS=("Ashwini Bharani Krittika Rohini Mrigashira Ardra Punarvasu Pushya Ashlesha Magha Purva-Phalguni Uttara-Phalguni Hasta Chitra Swati "
       "Vishakha Anuradha Jyeshtha Mula Purva-Ashadha Uttara-Ashadha Shravana Dhanishta Shatabhisha Purva-Bhadrapada Uttara-Bhadrapada Revati").split()
BODIES=dict(Sun=swe.SUN,Moon=swe.MOON,Mars=swe.MARS,Mercury=swe.MERCURY,Jupiter=swe.JUPITER,Venus=swe.VENUS,Saturn=swe.SATURN,Rahu=swe.MEAN_NODE)
EXALT=dict(Sun=0,Moon=1,Mars=9,Mercury=5,Jupiter=3,Venus=11,Saturn=6)
OWN=dict(Sun=(4,),Moon=(3,),Mars=(0,7),Mercury=(2,5),Jupiter=(8,11),Venus=(1,6),Saturn=(9,10))
FLAGS=swe.FLG_MOSEPH|swe.FLG_SIDEREAL|swe.FLG_SPEED

def positions(j):
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    out={n:swe.calc_ut(j,b,FLAGS)[0] for n,b in BODIES.items()}
    pos={n:(v[0],v[3]<0 and n!="Rahu") for n,v in out.items()}
    pos["Ketu"]=((pos["Rahu"][0]+180)%360,False)
    return pos
def month(d): return d.strftime("%b %Y")
def periods(moon,birth):
    """Vimshottari main and sub periods from birth."""
    span=360/27; i=int(moon/span); k=i%9
    start=birth-dt.timedelta(days=(moon%span)/span*DASHA[k][1]*365.25)
    for m in range(9):
        maha,years=DASHA[(k+m)%9]; s=start
        for a in range(9):
            sub,share=DASHA[(k+m+a)%9]; e=s+dt.timedelta(days=years*share/120*365.25)
            yield s,e,maha,sub
            s=e
        start+=dt.timedelta(days=years*365.25)
def moves(planet,today,months=36):
    """When a slow planet changes sign over the coming months."""
    at=lambda d: int(positions(jd(d))[planet][0]//30)
    d=dt.datetime.combine(today,dt.time(12)); last=at(d); out=[]
    for _ in range(months*30//5):
        d+=dt.timedelta(days=5); now=at(d)
        if now!=last: out.append(f"{SIGNS[now]} from {month(d)}"); last=now
    return out

def small(n):
    while n>9 and n not in (11,22,33): n=sum(map(int,str(n)))
    return n
def numbers(name,day,today):
    """Both common numerology systems; name numbers need the name in English letters."""
    out=[f"life path {small(sum(map(int,day.strftime('%Y%m%d'))))}",f"birth day number {small(day.day)}",
         f"personal year now {small(sum(map(int,f'{day.day}{day.month}{today.year}')))}"]
    letters=[c for c in name.lower() if "a"<=c<="z"]
    if letters:
        py=lambda cs: small(sum((ord(c)-97)%9+1 for c in cs))
        chaldean=dict(zip("abcdefghijklmnopqrstuvwxyz",[1,2,3,4,5,8,3,5,1,1,2,3,4,5,7,8,1,2,3,4,6,6,6,5,1,7]))
        vowels=[c for c in letters if c in "aeiou"]; rest=[c for c in letters if c not in "aeiou"]
        out+=[f"expression (Pythagorean) {py(letters)}",f"soul urge {py(vowels) if vowels else '-'}",f"personality {py(rest) if rest else '-'}",
              f"name number (Chaldean) {small(sum(chaldean[c] for c in letters))}"]
    return "Numerology: "+", ".join(out)

def describe(person,today=None,dated=True,name="",since=None):
    """dated=False leaves out every date, for questions that are not about timing."""
    today=today or dt.date.today()
    day=dt.date.fromisoformat(person["date"]); timed=bool(person.get("time"))
    tz=float(person.get("tz") or 5.5)
    local=dt.datetime.combine(day,dt.time.fromisoformat(person["time"]) if timed else dt.time(12))
    utc=local-dt.timedelta(hours=tz); natal=positions(jd(utc))
    moon_sign=int(natal["Moon"][0]//30); lagna=None
    if timed and person.get("lat"):
        lagna=int(swe.houses_ex(jd(utc),float(person["lat"]),float(person["lon"]),b"W",swe.FLG_SIDEREAL)[1][0]//30)
    base=moon_sign if lagna is None else lagna
    house=lambda sign:(sign-base)%12+1
    lines=[f"Birth chart (Vedic, Lahiri). Houses are counted from the {'ascendant' if lagna is not None else 'Moon sign, as birth time or place is unknown'}."
           +(f" Ascendant {SIGNS[lagna]}." if lagna is not None else "")]
    for name,(lon,retro) in natal.items():
        s=int(lon//30); state=""
        if EXALT.get(name)==s: state=", exalted"
        elif name in EXALT and (EXALT[name]+6)%12==s: state=", debilitated"
        elif s in OWN.get(name,()): state=", own sign"
        unsure="" if timed or name!="Moon" else " (approximate)"
        lines.append(f"{name}: {SIGNS[s]} {lon%30:.0f} deg, house {house(s)}, {STARS[int(lon//(360/27))]}{state}{', retrograde' if retro else ''}{unsure}")
    if timed and dated:
        now=dt.datetime.combine(today,dt.time(12))
        first=min(now-dt.timedelta(days=730),dt.datetime(since or today.year,1,1))   # reach back to a past year they ask about
        near=[p for p in periods(natal["Moon"][0],utc) if p[1]>max(first,utc) and p[0]<now+dt.timedelta(days=1500)]
        lines.append("Dasha periods (main/sub), the recent past and the coming years:")
        lines+=[f"  {month(s)} to {month(e)}: {m}/{a}{'  <- now' if s<=now<e else ''}" for s,e,m,a in near]
    elif timed:
        now=dt.datetime.combine(today,dt.time(12))
        lines+=[f"Running period (main/sub): {m}/{a}" for s,e,m,a in periods(natal["Moon"][0],utc) if s<=now<e]
    else: lines.append("Dasha periods: unknown without a birth time.")
    sky=positions(jd(dt.datetime.combine(today,dt.time(12))))
    lines.append("Slow planets now:")
    for n in ("Saturn","Jupiter","Rahu"):
        s=int(sky[n][0]//30); later=moves(n,today) if dated else []
        lines.append(f"  {n} in {SIGNS[s]} (house {house(s)}, {(s-moon_sign)%12+1} from Moon)"+(f"; then {', '.join(later)}" if later else ""))
    ec=Solar.fromYmdHms(local.year,local.month,local.day,local.hour,local.minute,0).getLunar().getEightChar()
    pillars=[ec.getYear(),ec.getMonth(),ec.getDay()]+([ec.getTime()] if timed else [])
    lines.append(f"BaZi pillars (year, month, day{', hour' if timed else ''}): {' '.join(pillars)}")
    lines.append("Western (tropical) positions: "+", ".join(
        f"{n} {SIGNS[int(swe.calc_ut(jd(utc),b,swe.FLG_MOSEPH)[0][0]//30)]}" for n,b in BODIES.items() if n!="Rahu" and (timed or n!="Moon")))
    lines.append(numbers(name,day,today))
    return "\n".join(lines)
