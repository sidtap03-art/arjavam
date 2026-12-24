"""Turns a message into a reply. Built-in replies only where they fully answer; everything else goes to Gemini."""
import os, re, json, time, datetime as dt, urllib.request, urllib.error
import swisseph as swe
import brain, core

def verdicts(d,years):
    day=dt.date.fromisoformat(d["date"])
    times=[dt.time.fromisoformat(d["time"])] if d.get("time") else [dt.time(h,30) for h in range(0,24,2)]
    places=[(float(d["lat"]),float(d["lon"]),float(d["tz"]))] if d.get("lat") and d.get("lon") else [(28.61,77.21,5.5),(19.08,72.88,5.5),(22.57,88.36,5.5),(13.08,80.27,5.5)]
    if not d.get("time"): places=places[:2]
    runs=[core.verdicts(dt.datetime.combine(day,t),*pl,d["gender"],years) for t in times for pl in places]
    return {y:{m:[v if all(r[y][m][i]==v for r in runs) else 0 for i,v in enumerate(x)] for m,x in runs[0][y].items()} for y in years}
def ensure(db,user,d,year):
    if not brain.locked_years(db,user,year): brain.lock(db,user,verdicts(d,[year]))

# The newest model is often busy on free keys, so lighter ones stand behind it.
MODELS=("gemini-flash-latest","gemini-flash-lite-latest","gemini-3.1-flash-lite")
LAST={"model":"","error":""}
def llm(prompt):
    key=os.environ.get("GEMINI_API_KEY","").strip()
    if not key: LAST.update(model="",error="GEMINI_API_KEY is not set"); return None
    body=json.dumps({"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"responseMimeType":"application/json","maxOutputTokens":4000}}).encode()
    started=time.time(); errors=[]
    for model in dict.fromkeys([os.environ.get("GEMINI_MODEL","").strip() or MODELS[0],*MODELS]):
        if time.time()-started>40: break
        url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            req=urllib.request.Request(url,body,{"Content-Type":"application/json","x-goog-api-key":key})
            parts=json.load(urllib.request.urlopen(req,timeout=20))["candidates"][0]["content"]["parts"]
            text="".join(p.get("text","") for p in parts if not p.get("thought")).strip()
            out=json.loads(re.sub(r"^```(?:json)?|```$","",text).strip())
            if isinstance(out,dict) and out.get("reply"):
                LAST.update(model=model,error=""); return out
            errors.append(f"{model}: empty reply")
        except urllib.error.HTTPError as e:
            try: why=json.load(e)["error"]["message"]
            except Exception: why=e.reason
            errors.append(f"{model}: {e.code} {why}"[:200].replace(key,"***"))
            if e.code in (401,403) or "API key" in str(why): break   # a bad key fails on every model
        except Exception as e: errors.append(f"{model}: {type(e).__name__}")
        print("Gemini failed:",errors[-1])
    LAST.update(model="",error=" | ".join(errors)[:500]); return None
def check():
    out=llm('Return JSON {"reply":"ok"}')
    return {"ok":bool(out),"model":LAST["model"],"error":LAST["error"]}
def traits(date):
    """Sun sign and life path number, so a question about the person has something to stand on."""
    y,m,d=map(int,date.split("-"))
    lon=swe.calc_ut(swe.julday(y,m,d,6.5),swe.SUN,swe.FLG_MOSEPH)[0][0]
    n=sum(map(int,f"{y}{m}{d}"))
    while n>9 and n not in (11,22): n=sum(map(int,str(n)))
    return f"Sun sign {'Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces'.split()[int(lon//30)]}, life path {n}"

AREA={"career":r"\b(job|career|work|exams?|stud(y|ies)|business|promot\w*|naukri)\b|नौकरी|करियर|कैरियर|काम|पढ़ाई|परीक्षा|व्यापार|प्रमोशन",
      "relationship":r"\b(relationships?|marriage|married|love|partner|breakup|shaadi|rishta|pyaar)\b|शादी|रिश्त|प्यार|विवाह|ब्रेकअप",
      "money":r"\b(money|salary|financ\w*|wealth|savings?|income|paisa)\b|पैसा|पैसे|धन|आर्थिक|वेतन|कमाई"}
GOOD=r"\b(great|good|promoted|promotion|passed|got married|gained)\b|अच्छा|अच्छी|प्रमोशन|सफल|पास हुआ|पास हुई|फायदा|फ़ायदा"
BAD=r"\b(bad|hard|lost|failed|breakup|loss|tough)\b|खराब|ख़राब|बुरा|बुरी|नुकसान|चली गई|छूट गई|फेल|ब्रेकअप|मुश्किल"
ASK=r"\?|\b(how|what about|kaisa|kaisi)\b|कैसा|कैसी|कैसे"
HOW=r"how (does this|do you) work|how (reliable|accurate)|is (this|it) (accurate|reliable|real)|can i trust|कितना (सही|सटीक)|भरोसा कर|कैसे काम करता"
RISK=r"suicid|kill myself|end my life|want to die|self.?harm|आत्महत्या|मरना चाहत|जीना नहीं|जान दे|marna chaht"
OTHER=r"\b(health|illness|disease|child|children|baby|travel|visa|property|house|court|legal|lottery|stock)\b|सेहत|स्वास्थ्य|बीमारी|संतान|बच्च|यात्रा|वीज़ा|मकान|कोर्ट|लॉटरी|शेयर"
FINE=r"\b(why|when|which|month|january|february|march|april|may|june|july|august|september|october|november|december|should|can|will i|if)\b|क्यों|कब|महीन|जनवरी|फरवरी|मार्च|अप्रैल|जून|जुलाई|अगस्त|सितंबर|अक्टूबर|नवंबर|दिसंबर|चाहिए|अगर"
MONTH=r"\b(month|january|february|march|april|june|july|august|september|october|november|december)\b|महीन|जनवरी|फरवरी|मार्च|अप्रैल|जून|जुलाई|अगस्त|सितंबर|अक्टूबर|नवंबर|दिसंबर"
def is_hindi(t): return bool(re.search(r"[\u0900-\u097F]|\b(kaisa|kaisi|rahega|rahegi|mera|meri|saal)\b",t,re.I))
def understand(text):
    now=dt.date.today().year
    t=text.translate(str.maketrans("०१२३४५६७८९","0123456789")).lower()
    years=[int(y) for y in re.findall(r"(?<!\d)(19\d\d|20\d\d)(?!\d)",t)]
    if re.search(r"next year|अगले साल|अगला साल|agle saal",t): years.append(now+1)
    if re.search(r"this year|इस साल|is saal",t): years.append(now)
    areas=[a for a,w in AREA.items() if re.search(w,t)]
    good,bad=bool(re.search(GOOD,t)),bool(re.search(BAD,t))
    negated=bool(re.search(r"\bnot\b|n't|\bnever\b|नहीं|\bnahi",t))
    asking=bool(re.search(ASK,t)); short=len(t.split())<=12
    report=None
    if short and not asking and len(years)==1 and years[0]<now and len(areas)==1 and good!=bad and not (negated and bad):
        report={"year":years[0],"area":areas[0],"outcome":-1 if (bad or negated) else 1}
    other=bool(re.search(OTHER,t))
    simple=short and len(years)<=1 and bool(years or areas) and asking and not (good or bad or negated or other or re.search(FINE,t))
    return {"year":years[0] if years else None,"areas":areas,"report":report,"simple":simple,"other":other,"asking":asking}

# Built-in replies: whole sentences, so they read naturally in both languages.
S={"en":{
 "career":{2:"Work is well supported, and it is a good time to take on more or go for a bigger role.",1:"Work leans in your favour; steady effort should move things forward.",-1:"Work may feel slower or heavier, so plan carefully before any big move.",0:"Work looks steady, without big swings."},
 "relationship":{2:"Relationships are warm and supported, a good period for commitment and closeness.",1:"Relationships lean positive if you give them time.",-1:"Relationships need patience and clear, honest conversations.",0:"Relationships stay on an even keel."},
 "money":{2:"Money looks strong, with room to build up your savings.",1:"Money leans positive; gains are likely to come gradually.",-1:"Money calls for restraint, so keep a cushion and avoid rushed spending.",0:"Money looks stable."}},
"hi":{
 "career":{2:"करियर को अच्छा साथ मिल रहा है; ज़्यादा ज़िम्मेदारी या बड़े पद की कोशिश के लिए अच्छा समय है।",1:"करियर आपके पक्ष में झुकता दिख रहा है; लगातार मेहनत से बात आगे बढ़ेगी।",-1:"करियर की रफ़्तार धीमी या भारी लग सकती है, इसलिए बड़ा कदम सोच-समझकर उठाएँ।",0:"करियर में बड़े उतार-चढ़ाव नहीं दिखते।"},
 "relationship":{2:"रिश्तों में अपनापन और साथ बना रहेगा; प्रतिबद्धता के लिए अच्छा समय है।",1:"समय देंगे तो रिश्ते अच्छे रहने के आसार हैं।",-1:"रिश्तों में धैर्य और खुलकर बातचीत की ज़रूरत होगी।",0:"रिश्ते संतुलित रहेंगे।"},
 "money":{2:"आर्थिक स्थिति मज़बूत दिखती है और बचत बढ़ाने का मौका है।",1:"पैसों के मामले में धीरे-धीरे लाभ होने के आसार हैं।",-1:"खर्च में संयम रखें, कुछ बचत अलग रखें और जल्दबाज़ी से बचें।",0:"पैसों की स्थिति स्थिर दिखती है।"}}}
def template(view,year,areas,lang):
    key=lambda s,k: 0 if not s else -1 if s<0 else 2 if k=="clear" else 1
    body=" ".join(S[lang][a][key(*view[a])] for a in brain.AREAS if not areas or a in areas)
    now=dt.date.today().year
    if year<now:   # a past year is read back as a question, not stated as fact
        return (f"This is how {year} reads: {body} Is that how it went?" if lang=="en" else f"{year} का संकेत यह है: {body} क्या ऐसा ही हुआ था?")
    return f"{year}: {body}"
TEXT={"thanks":{"en":"Thank you, I've noted that and will keep it in mind.","hi":"धन्यवाद, मैंने इसे नोट कर लिया है और आगे ध्यान रखूँगा।"},
 "conflict":{"en":"You've told me two different things about that year. Which one is right?","hi":"आपने उस साल के बारे में दो अलग बातें बताई हैं। सही कौन सी है?"},
 "how":{"en":"This blends several traditional astrology, numerology and tarot methods. It is not a proven way to predict events, so please don't base big decisions on it alone.","hi":"यह ज्योतिष, अंक ज्योतिष और टैरो की कई पारंपरिक पद्धतियों को मिलाकर बताता है। यह भविष्य बताने का प्रमाणित तरीका नहीं है, इसलिए केवल इसके आधार पर बड़े फ़ैसले न लें।"},
 "risk":{"en":"I'm really sorry you're feeling this way. You matter, and no chart or year decides that. Please call Tele-MANAS on 14416 (free, India) or emergency services on 112 now, or ask someone you trust to stay with you. Are you safe right now?","hi":"मुझे बहुत दुख है कि आप ऐसा महसूस कर रहे हैं। आपका जीवन मायने रखता है, और कोई कुंडली या साल इसे तय नहीं करता। कृपया अभी Tele-MANAS 14416 (निःशुल्क) या 112 पर कॉल करें, या किसी भरोसेमंद व्यक्ति को अपने पास बुलाएँ। क्या आप अभी सुरक्षित हैं?"},
 "scope":{"en":"I can only give an outlook for work, relationships and money.","hi":"मैं केवल करियर, रिश्ते और पैसे का अनुमान बता सकता हूँ।"},
 "open":{"en":"I can't chat freely just now. Please try again in a minute. Meanwhile I can still tell you about your work, relationships or money.","hi":"मैं अभी खुलकर बात नहीं कर पा रहा हूँ। एक मिनट बाद फिर कोशिश करें। तब तक मैं करियर, रिश्ते या पैसे का हाल बता सकता हूँ।"}}

def record(db,user,d,r):
    y=int(r["year"])
    if not int(d["date"][:4])<=y<dt.date.today().year: return "ignored"
    ensure(db,user,d,y); return brain.add_report(db,user,y,r["area"],int(r["outcome"]),int(d["date"][:4]))
def reply(db,user,text):
    lang="hi" if is_hindi(text) else "en"; name,d=brain.person(db,user); hist=brain.history(db,user,6)
    brain.say(db,user,"person",text)
    def done(x): brain.say(db,user,"guide",x); return x
    if re.search(RISK,text,re.I) or any("14416" in m for r,m in hist if r=="guide"): return done(TEXT["risk"][lang])
    if re.search(HOW,text,re.I): return done(TEXT["how"][lang])
    u=understand(text)
    if u["report"]:
        res=record(db,user,d,u["report"])
        if res!="ignored": return done(TEXT["conflict" if res.startswith("conflict") else "thanks"][lang])
    earlier=[y for y in (understand(m)["year"] for r,m in hist if r=="person") if y]
    year=u["year"] or (earlier[-1] if earlier else dt.date.today().year+1)
    year=max(int(d["date"][:4]),min(year,dt.date.today().year+30))
    ensure(db,user,d,year)
    view={a:brain.decide(db,user,year,a) for a in brain.AREAS}; brain.mark_told(db,user,year)
    known=brain.facts(db,user)
    # Built-in reply only when nothing about this person would change the wording.
    if u["simple"] and not known: return done(template(view,year,u["areas"],lang))
    outlook={a:"steady" if not s else f"{'favourable' if s>0 else 'demanding'} ({k})" for a,(s,k) in view.items()}
    # With no year named, "should I ...?" needs the year after as well.
    if not u["year"] and not earlier:
        ensure(db,user,d,year+1)
        later={a:brain.decide(db,user,year+1,a) for a in brain.AREAS}; brain.mark_told(db,user,year+1)
        outlook={year:outlook,year+1:{a:"steady" if not s else f"{'favourable' if s>0 else 'demanding'} ({k})" for a,(s,k) in later.items()}}
    else: outlook={year:outlook}
    out=llm("You are a warm, plain-spoken guide the person can talk to about anything. Return JSON {\"reply\":string,\"facts\":[string],\"reports\":[{\"year\":int,\"area\":\"career|relationship|money\",\"outcome\":1|-1}]}.\n"
      "facts = lasting details stated in the new message about their life. reports = things they say really happened to them in a past year.\n"
      f"reply: answer the actual question, under 90 words, in {'Hindi (Devanagari)' if lang=='hi' else 'the language they wrote in'}. "
      f"Outlook by year (fixed; never change or soften it to please them): {outlook}. Use it only when it bears on the question. Never say 'mixed', never mention methods or votes. "
      "Talk naturally about any topic. But you only have outlooks for whole years and for work, relationships and money: never predict months, health or anything else, and say so plainly if asked for that. "
      "Plain sentences only: no tables, lists, headings or markdown. If the reply has two or more sentences, make the first a short direct answer. "
      "No medical, legal, investment or fearful claims. No offers of follow-ups. At most one short question, only if the answer depends on it. "
      "If they express thoughts of self-harm, give no outlook; urge them to call Tele-MANAS 14416 or 112.\n"
      "If they ask about themselves or their nature, answer warmly with what these traditionally suggest, plus their saved details; speak of tendencies, not facts, and do not name the system. "
      f"Person: {name}. Born {d['date'][:4]}. {traits(d['date'])}. Saved details: {known}. If a new statement contradicts one, ask which is current.\n"
      f"Recent chat: {hist}\nNew message: {text!r}")
    if out:
        for f in out.get("facts",[])[:5]: brain.add_fact(db,user,str(f))
        for r in out.get("reports",[])[:3]:
            if r.get("area") in brain.AREAS and r.get("outcome") in (1,-1): record(db,user,d,r)
        return done(str(out["reply"]))
    for f in re.findall(r"\b(?:I am|I'm|I work|I study)\b[^.?!]*",text,re.I): brain.add_fact(db,user,f.strip())
    if u["other"]: return done(TEXT["scope"][lang])
    if u["asking"] and (u["year"] or u["areas"]):
        whole={"en":"I read whole years, not months. ","hi":"मैं महीनों का नहीं, पूरे साल का हाल बता सकता हूँ। "}[lang] if re.search(MONTH,text,re.I) else ""
        return done(whole+template(view,year,u["areas"],lang))
    if re.fullmatch(r"\W*(hi|hello|hey|namaste|नमस्ते|हैलो)\W*",text,re.I): return done({"en":"Namaste. What is on your mind?","hi":"नमस्ते। आपके मन में क्या है?"}[lang])
    return done(TEXT["open"][lang])
