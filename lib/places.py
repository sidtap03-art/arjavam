"""Place search over GeoNames data (CC BY 4.0): every Indian place with 500+ people, and cities of 15,000+ elsewhere."""
import gzip, pathlib, functools, unicodedata, datetime as dt
from zoneinfo import ZoneInfo
def plain(s):   # drop accents from Latin letters; Devanagari is left alone
    return "".join(c for c in unicodedata.normalize("NFKD",s) if not "\u0300"<=c<="\u036f")
@functools.lru_cache(maxsize=1)
def table():
    out=[]
    for line in gzip.decompress((pathlib.Path(__file__).parent/"places.tsv.gz").read_bytes()).decode().split("\n"):
        name,region,country,lat,lon,zone,alts=line.split("\t")
        keys=[plain(k).lower() for k in [name,*alts.split("|")] if k]
        label=", ".join(x for x in (plain(name),region,country) if x)
        out.append((keys,{"label":label,"lat":lat,"lon":lon,"zone":zone},country=="India"))
    return out
def search(q,limit=8):
    q=plain(q.split(",")[0].strip()).lower()
    if len(q)<2: return []
    hits=[]
    for i,(keys,place,india) in enumerate(table()):   # the table is sorted by population
        if keys[0]==q: rank=0
        elif q in keys: rank=1
        elif keys[0].startswith(q): rank=2
        elif any(k.startswith(q) for k in keys): rank=3
        else: continue
        hits.append((rank,not india,i,place))
    return [h[3] for h in sorted(hits,key=lambda h:h[:3])[:limit]]
def offset(zone,date,time):
    """Hours ahead of UTC at that place on that day (handles summer time)."""
    when=dt.datetime.combine(dt.date.fromisoformat(date),dt.time.fromisoformat(time or "12:00"),ZoneInfo(zone))
    return round(when.utcoffset().total_seconds()/3600,4)
