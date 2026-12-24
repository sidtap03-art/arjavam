"""Zi Wei verdicts in pure Python (iztro-py), so no Node is needed on the server."""
import datetime as dt
from iztro_py import astro
def verdict(date,hour,gender,year):
    if hour==12:   # late-evening birth counts as the next day
        d=dt.date(*map(int,date.split("-")))+dt.timedelta(1); date,hour=f"{d.year}-{d.month}-{d.day}",0
    a=astro.by_solar(date,hour,"男" if gender=="male" else "女",True,"zh-CN")
    lu,quan,ke,ji=a.horoscope(f"{year}-7-1").yearly.mutagen
    names=[p.name for p in a.palaces]; out=[]
    for n in ("careerPalace","spousePalace","wealthPalace"):
        i=names.index(n); stars={s.name for p in (a.palaces[i],a.palaces[(i+6)%12]) for s in p.major_stars+p.minor_stars}
        out.append(-1 if ji in stars else 1 if (lu in stars or quan in stars) else 0)
    return out
