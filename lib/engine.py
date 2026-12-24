"""Ten simplified methods. Chart maths is real; the yes/no rule each one applies
to "will there be a career change in 2027?" is an ARBITRARY PLACEHOLDER."""
import datetime as dt, swisseph as swe
swe.set_sid_mode(swe.SIDM_LAHIRI)
FLG = swe.FLG_MOSEPH
DASHA = [("Ketu",7),("Venus",20),("Sun",6),("Moon",10),("Mars",7),("Rahu",18),("Jupiter",16),("Saturn",19),("Mercury",17)]
def jd(t): return swe.julday(t.year,t.month,t.day,t.hour+t.minute/60)
def lon(j,body,sid=True): return swe.calc_ut(j,body,FLG|(swe.FLG_SIDEREAL if sid else 0))[0][0]
def reduce(n):
    while n>9: n=sum(map(int,str(n)))
    return n
def dasha_lord(birth,moon,when):
    span=360/27; i=int(moon/span); k=i%9
    t=-((moon%span)/span)*DASHA[k][1]
    age=(when-birth).days/365.25
    while t+DASHA[k][1]<=age: t+=DASHA[k][1]; k=(k+1)%9
    return DASHA[k][0]
def votes(birth):
    """birth: naive UTC datetime."""
    when=dt.datetime(2027,7,1); j=jd(birth); moon=lon(j,swe.MOON)
    digits=birth.strftime("%d%m%Y")
    saturn_house=(int(lon(jd(when),swe.SATURN)/30)-int(moon/30))%12+1
    bazi_stem=(int(j+0.5)+49)%10
    y=birth.year-(1 if (birth.month,birth.day)<(2,4) else 0)
    star=(11-reduce(y))%9 or 9
    tzolkin=(int(j+0.5)-584283+3)%13+1
    return {
      "vedic_moon": int(moon/30)%4 in (0,2),
      "vimshottari": dasha_lord(birth,moon,when) in ("Rahu","Saturn","Jupiter","Mars"),
      "saturn_transit": saturn_house in (1,4,8,10,12),
      "western_sun": int(lon(j,swe.SUN,False)/30)%3==0,
      "bazi_day": bazi_stem//2 in (0,1),
      "life_path": reduce(sum(map(int,digits))) in (1,5,8,9),
      "lo_shu": sum(d in "357" for d in digits)<=1,
      "tarot_year": reduce(birth.day+birth.month+reduce(2027)) in (1,4,5,9),
      "nine_star": star in (1,3,4,9),
      "tzolkin": tzolkin>=7,
    }
