const $ = id => document.getElementById(id);
const T = {
  en: {headline:"Ask what is on your mind",intro:"Talk it through in English or Hindi.",next:"Continue",back:"Back",step1:"Whose birth details are these?",step2:"When and where?",passcode:"Access code",enter:"Enter",add:"Add family or friend",edit:"Edit details",clear:"Delete chat",remove:"Delete person",
    detailsTitle:"Birth details",name:"Name",date:"Date of birth",gender:"Gender",female:"Female",male:"Male",better:"For a better response, share your birth time and place too. Both are optional.",
    time:"Time of birth",place:"Place of birth",typePlace:"Type a city or town",nearest:"Not listed? Choose the nearest town. Place names: GeoNames.",noPlace:"Nothing found. Try the nearest town.",pick:"Choose your place from the list, or leave it empty.",check:"Test chat connection",checking:"Testing…",chatOk:"Gemini is working",chatBad:"Gemini is not working",save:"Start chatting",send:"Send",placeholder:"Ask anything",
    hello:"Namaste, {name}.",empty:"What is on your mind?",ideas:["Should I change my job?","How will things be at home?","How is my money looking?"],menu:"People",options:"Options",codes:"Access codes",codesHint:"Give each user their own code. What they save stays under that code. You see how much they use it here, not what they write.",label:"User's name",create:"Create code",shareOnce:"Send this link to the person. It signs them in by itself, so send it only to them. It will not be shown again.",copyLink:"Copy invite link",orCode:"Or they can type this code:",me:"Your details",other:"Add family member or friend",copied:"Copied",close:"Close",off:"Turn off",on:"Turn on",isoff:"Off",questions:"Questions",persons:"People",last:"Last sign-in",never:"Not used yet",askCode:"Delete this code and everything saved under it?",signout:"Sign out",thinking:"Thinking…",cancel:"Cancel",del:"Delete",askClear:"Delete this chat and the details remembered from it?",askRemove:"Delete this person and everything saved about them?",
    disclaimer:"Based on traditional systems. Not a proven predictor.",wrong:"That code is not right.",tries:"Too many tries. Wait 10 minutes.",details:"Check the birth details and try again.",server:"Something went wrong. Please try again.",chat:"Can't connect right now",kept:"Your message was not sent.",retry:"Try again",network:"Could not connect. Check your internet and try again.",other_lang:"हिन्दी",original:"Show original",translating:"Translating…",mic:"Speak",micStop:"Stop listening",micBlocked:"Allow the microphone for this site to speak.",micFail:"Could not hear that. Try again or type."},
  hi: {headline:"जो मन में है, पूछिए",intro:"हिन्दी या अंग्रेज़ी में खुलकर बात कीजिए।",next:"आगे बढ़ें",back:"पीछे",step1:"यह किसके लिए है?",step2:"कब और कहाँ?",passcode:"एक्सेस कोड",enter:"आगे बढ़ें",add:"परिवार या मित्र जोड़ें",edit:"विवरण बदलें",clear:"चैट हटाएँ",remove:"व्यक्ति हटाएँ",
    detailsTitle:"जन्म का विवरण",name:"नाम",date:"जन्म तिथि",gender:"लिंग",female:"महिला",male:"पुरुष",better:"बेहतर जवाब के लिए जन्म का समय और स्थान भी बताएँ। दोनों वैकल्पिक हैं।",
    time:"जन्म का समय",place:"जन्म स्थान",typePlace:"शहर या कस्बे का नाम लिखें",nearest:"नाम नहीं मिला? नज़दीकी कस्बा चुनें। स्थान: GeoNames।",noPlace:"कुछ नहीं मिला। नज़दीकी कस्बा आज़माएँ।",pick:"सूची से अपना स्थान चुनें, या खाली छोड़ें।",check:"चैट कनेक्शन जाँचें",checking:"जाँच रहे हैं…",chatOk:"Gemini काम कर रहा है",chatBad:"Gemini काम नहीं कर रहा",save:"बातचीत शुरू करें",send:"भेजें",placeholder:"कुछ भी पूछें",
    hello:"नमस्ते, {name}।",empty:"आपके मन में क्या है?",ideas:["क्या मुझे नौकरी बदलनी चाहिए?","घर में हालात कैसे रहेंगे?","पैसों का हाल कैसा रहेगा?"],menu:"लोग",options:"विकल्प",codes:"एक्सेस कोड",codesHint:"हर उपयोगकर्ता को अलग कोड दें। उनकी जानकारी उसी कोड में रहती है। यहाँ आप उपयोग की मात्रा देखते हैं, उनकी बातें नहीं।",label:"उपयोगकर्ता का नाम",create:"कोड बनाएँ",shareOnce:"यह लिंक उस व्यक्ति को भेजें। इससे वे सीधे अंदर आ जाएँगे, इसलिए केवल उन्हीं को भेजें। यह दोबारा नहीं दिखेगा।",copyLink:"निमंत्रण लिंक कॉपी करें",orCode:"या वे यह कोड लिख सकते हैं:",me:"आपका विवरण",other:"परिवार या मित्र जोड़ें",copied:"कॉपी हो गया",close:"बंद करें",off:"बंद करें",on:"चालू करें",isoff:"बंद",questions:"सवाल",persons:"लोग",last:"पिछला साइन-इन",never:"अभी इस्तेमाल नहीं हुआ",askCode:"यह कोड और इसमें सहेजी सारी जानकारी हटाएँ?",signout:"साइन आउट",thinking:"सोच रहे हैं…",cancel:"रद्द करें",del:"हटाएँ",askClear:"यह चैट और इससे याद रखी गई बातें हटाएँ?",askRemove:"इस व्यक्ति और उनकी सारी जानकारी को हटाएँ?",
    disclaimer:"पारंपरिक पद्धतियों पर आधारित। भविष्य बताने का प्रमाणित तरीका नहीं।",wrong:"कोड सही नहीं है।",tries:"बहुत बार कोशिश हुई। 10 मिनट रुकें।",details:"जन्म का विवरण जाँचकर फिर कोशिश करें।",server:"कुछ गड़बड़ हुई। फिर कोशिश करें।",chat:"अभी कनेक्ट नहीं हो पा रहा",kept:"आपका संदेश नहीं गया।",retry:"फिर कोशिश करें",network:"कनेक्ट नहीं हो पाया। इंटरनेट जाँचें।",other_lang:"English",original:"मूल देखें",translating:"अनुवाद हो रहा है…",mic:"बोलकर पूछें",micStop:"सुनना बंद करें",micBlocked:"बोलने के लिए इस साइट को माइक की अनुमति दें।",micFail:"सुनाई नहीं दिया। फिर बोलें या लिखें।"}
};
let lang = "en", current = "", people = [], busy = false;
try { lang = localStorage.getItem("lang") === "hi" ? "hi" : "en"; } catch {}
const t = k => T[lang][k];

function words() {
  document.documentElement.lang = lang;
  document.querySelectorAll("[data-t]").forEach(e => e.textContent = t(e.dataset.t));
  document.querySelectorAll(".lang").forEach(e => e.textContent = t("other_lang"));
  $("text").placeholder = t("placeholder");
  $("code").placeholder = t("passcode"); $("code").setAttribute("aria-label", t("passcode"));
  $("place").placeholder = t("typePlace");
  if (document.querySelector(".empty")) welcome();
  $("mic").setAttribute("aria-label", t(listening ? "micStop" : "mic"));
  $("send").setAttribute("aria-label", t("send")); $("menu").setAttribute("aria-label", t("menu")); $("tools").querySelector("summary").setAttribute("aria-label", t("options"));
  $("code-label").placeholder = t("label"); $("code-label").setAttribute("aria-label", t("label"));
  heading();
}
function heading() {
  const p = people.find(p => p.id === current);
  $("title").textContent = p ? p.name : t(people.length ? "other" : "me");
  $("new").hidden = !people.length;   // the first form is already on screen
}
async function api(body) {
  let res, data;
  try {
    res = await fetch("/api/index", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(body)});
    data = await res.json();
  } catch { throw new Error("network"); }
  if (data.error === "locked") { showGate(); throw new Error("locked"); }
  if (!res.ok) throw new Error(data.error === "passcode" ? "wrong" : T.en[data.error] ? data.error : "server");
  return data;
}
function fail(e, where = "error") { if (e.message !== "locked") $(where).textContent = t(e.message) || t("server"); }
function showGate() { $("app").hidden = true; $("gate").hidden = false; $("code").focus(); }

function fill(d, text) {   // the first short sentence of a longer reply leads it
  const m = d.classList.contains("guide") && !text.includes("14416") && text.match(/^(.{8,90}?[.!।])\s+(.+)$/s);
  if (!m) { d.textContent = text; return; }
  const lead = document.createElement("strong"); lead.textContent = m[1];
  d.replaceChildren(lead, m[2]);
}
function bubble(text, who) {
  document.querySelector(".empty")?.remove();
  const d = document.createElement("div");
  d.className = "msg " + who; fill(d, text);
  if (who === "guide") translator(d, text);
  $("log").append(d); $("log").scrollTop = $("log").scrollHeight;
  return d;
}
// Every reply can be read in the other language. The translation is fetched once, then switching is instant.
function translator(d, original) {
  const to = /[\u0900-\u097F]/.test(original) ? "en" : "hi", id = current;
  const b = document.createElement("button"); let other = "", shown = false;
  const show = translated => {
    shown = translated; fill(d, translated ? other : original); d.append(b);
    if (translated) b.dataset.t = "original"; else delete b.dataset.t;
    b.textContent = translated ? t("original") : to === "hi" ? "हिन्दी में पढ़ें" : "Read in English";
  };
  b.type = "button"; b.className = "link translate";
  b.onclick = async () => {
    if (shown) return show(false);
    if (!other) {
      b.disabled = true; b.textContent = t("translating"); $("error").textContent = "";
      try { other = (await api({action:"translate", user:id, text:original, to})).text; }
      catch (e) { show(false); fail(e); }
      b.disabled = false;
      if (!other) return;
    }
    show(true);
  };
  show(false);
}
function welcome() {
  const p = people.find(p => p.id === current), box = document.createElement("div"), hi = document.createElement("h1"), sub = document.createElement("p");
  document.querySelector(".empty")?.remove();
  box.className = "empty"; hi.textContent = t("hello").replace("{name}", p ? p.name : ""); sub.textContent = t("empty");
  box.append(hi, sub, ...t("ideas").map(q => {
    const b = document.createElement("button"); b.type = "button"; b.textContent = q;
    b.onclick = () => { $("text").value = q; $("composer").requestSubmit(); };
    return b;
  }));
  $("log").append(box);
}
const OFFLINE = '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M14 36h21a8 8 0 0 0 3-15.400M33 16.500A12 12 0 0 0 14 18a9 9 0 0 0-5 15M8 8l32 32"/></svg>';
function offline(mine, text) {   // the connection failed: say so, and offer to send the same message again
  mine.classList.add("unsent");
  const box = document.createElement("div"), title = document.createElement("strong"), note = document.createElement("span"), again = document.createElement("button");
  box.className = "offline"; box.setAttribute("role", "alert"); box.innerHTML = OFFLINE;
  title.textContent = t("chat"); note.textContent = t("kept");
  again.type = "button"; again.className = "ghost"; again.textContent = t("retry");
  again.onclick = () => { $("text").value = text; $("composer").requestSubmit(); };
  box.append(title, note, again); $("log").append(box); $("log").scrollTop = $("log").scrollHeight;
}
function view(form) {   // form: setup steps instead of the year and chat
  $("setup").hidden = !form; $("stage").hidden = form;
  $("tools").hidden = !current; $("tools").open = false;
  $("error").textContent = "";
}
function step(n) { $("step1").hidden = n !== 1; $("step2").hidden = n !== 2; $("details").dataset.step = n; }
function list() {
  $("people").replaceChildren(...people.map(p => {
    const li = document.createElement("li"), b = document.createElement("button");
    b.textContent = p.name; b.setAttribute("aria-current", p.id === current);
    b.onclick = () => open(p.id); li.append(b); return li;
  }));
  heading();
}
async function open(id) {
  stopListening(); current = id; $("app").classList.remove("open"); list();
  if (!id) { $("details").reset(); clearPlace(); step(1); view(true); $("name").focus(); return; }
  view(false); $("log").replaceChildren(); 
  try {
    const {messages} = await api({action:"history", user:id});
    if (current !== id) return;   // another person was picked while loading
    messages.forEach(m => bubble(m[1], m[0]));
    if (!messages.length) welcome();
  } catch (e) { fail(e); }
}
async function start() {
  try {
    const mine = await api({action:"people"}); people = mine.people; $("access").hidden = !mine.admin;
    $("gate").hidden = true; $("app").hidden = false;
    await open(people.some(p => p.id === current) ? current : people[0]?.id || "");
  } catch (e) { if (e.message !== "locked") { showGate(); fail(e, "gate-error"); } }
}

$("login").onsubmit = async ev => {
  ev.preventDefault(); $("gate-error").textContent = "";
  try { await api({action:"login", code:$("code").value}); $("code").value = ""; await start(); }
  catch (e) { fail(e, "gate-error"); }
};
$("details").onsubmit = async ev => {
  ev.preventDefault(); $("error").textContent = "";
  if (!$("step1").hidden) {   // first step: check, then move on
    if (!$("name").value.trim() || !$("date").value) { $("error").textContent = t("details"); return; }
    step(2); return;
  }
  if ($("place").value.trim() && !picked) { $("error").textContent = t("pick"); return; }
  const body = {action:"save", name:$("name").value, date:$("date").value, gender:$("details").elements.gender.value, time:$("time").value,
    ...(picked ? {lat:picked.lat, lon:picked.lon, zone:picked.zone, place:picked.label} : {})};
  const button = ev.submitter; button.disabled = true;
  try { current = (await api(body)).user; await start(); }
  catch (e) { fail(e); }
  button.disabled = false;
};
$("composer").onsubmit = async ev => {
  ev.preventDefault();
  const text = $("text").value.trim(), id = current;
  if (!text || !id || busy) return;
  stopListening();
  document.querySelector(".offline")?.remove();
  document.querySelector(".msg.unsent")?.remove();
  busy = true; $("send").disabled = true; $("error").textContent = "";
  const mine = bubble(text, "person"), wait = bubble(t("thinking"), "guide wait");
  $("text").value = ""; grow();
  try {
    const {reply} = await api({action:"chat", user:id, text});
    wait.classList.remove("wait"); fill(wait, reply); translator(wait, reply); $("log").scrollTop = $("log").scrollHeight;
  } catch (e) {
    wait.remove();
    if (["chat", "network", "server"].includes(e.message) && id === current) offline(mine, text);
    else { mine.remove(); $("text").value = text; grow(); fail(e); }
  }
  busy = false; $("send").disabled = false;
};
function grow() { const x = $("text"); x.style.height = "auto"; x.style.height = x.scrollHeight + 2 + "px"; }
$("text").oninput = grow;
$("text").onkeydown = e => { if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); $("composer").requestSubmit(); } };
// Speech is turned into text by the browser itself, so it uses no Gemini tokens. The words land in the box to be checked before sending.
const Speech = window.SpeechRecognition || window.webkitSpeechRecognition;
var listening = null;
$("mic").hidden = !Speech;
function stopListening() {
  if (!listening) return;
  const r = listening; listening = null; r.onresult = r.onerror = r.onend = null; r.abort(); heard();
}
function heard() { $("mic").setAttribute("aria-pressed", !!listening); $("mic").setAttribute("aria-label", t(listening ? "micStop" : "mic")); }
$("mic").onclick = () => {
  if (listening) { listening.stop(); return; }
  const r = new Speech(), before = $("text").value.trim();
  r.lang = lang === "hi" ? "hi-IN" : "en-IN"; r.interimResults = true; r.continuous = false;
  r.onresult = e => {
    const said = [...e.results].map(x => x[0].transcript).join("");
    $("text").value = (before ? before + " " : "") + said; grow();
  };
  r.onerror = e => { if (e.error !== "aborted") $("error").textContent = t(["not-allowed", "service-not-allowed"].includes(e.error) ? "micBlocked" : "micFail"); };
  r.onend = () => { listening = null; heard(); };
  $("error").textContent = ""; listening = r;
  try { r.start(); } catch { listening = null; $("error").textContent = t("micFail"); }
  heard();
};
let picked = null, timer = 0;
function clearPlace() { picked = null; clearTimeout(timer); $("places").hidden = true; $("places").replaceChildren(); }
$("place").oninput = () => {
  clearPlace(); $("error").textContent = "";
  const q = $("place").value.trim();
  if (q.length < 2) return;
  timer = setTimeout(async () => {
    let found;
    try { found = (await api({action:"places", q})).places; } catch (e) { fail(e); return; }
    if ($("place").value.trim() !== q) return;   // they kept typing
    $("places").replaceChildren(...(found.length ? found.map(p => {
      const li = document.createElement("li"), b = document.createElement("button");
      b.type = "button"; b.textContent = p.label;
      b.onclick = () => { clearPlace(); picked = p; $("place").value = p.label; };
      li.append(b); return li;
    }) : [Object.assign(document.createElement("li"), {textContent: t("noPlace"), className: "hint"})]));
    $("places").hidden = false;
  }, 250);
};
$("place").onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); $("places").querySelector("button")?.click(); } };
$("new").onclick = () => open("");
$("edit").onclick = () => {   // the same name and birth date update this person
  $("details").reset(); $("name").value = people.find(p => p.id === current).name; clearPlace(); step(1); view(true);
};
$("back").onclick = () => step(1);
document.addEventListener("click", e => { if (!e.target.closest("#tools summary")) $("tools").open = false; });
$("menu").onclick = () => $("app").classList.toggle("open");
document.querySelector("main").addEventListener("click", e => { if (!e.target.closest("#menu")) $("app").classList.remove("open"); });
function ask(question) {
  return new Promise(done => {
    $("confirm-text").textContent = question; $("confirm").returnValue = "no";
    $("confirm").onclose = () => done($("confirm").returnValue === "yes"); $("confirm").showModal();
  });
}
async function erase(what) {
  const id = current;
  if (!await ask(t(what === "chat" ? "askClear" : "askRemove"))) return;
  try { await api({action:"delete", user:id, what}); if (what === "person") current = ""; await start(); }
  catch (e) { fail(e); }
}
$("clear").onclick = () => erase("chat");
$("remove").onclick = () => erase("person");
document.querySelectorAll(".lang").forEach(b => b.onclick = () => {
  lang = lang === "en" ? "hi" : "en"; try { localStorage.setItem("lang", lang); } catch {} words();
});
function listCodes(codes) {
  $("code-list").replaceChildren(...codes.map(c => {
    const li = document.createElement("li"), name = document.createElement("b"), info = document.createElement("span");
    name.textContent = c.label + (c.active ? "" : ` (${t("isoff")})`);
    info.textContent = c.used ? `${t("questions")}: ${c.questions}, ${t("persons")}: ${c.people}. ${t("last")}: ${c.used}` : t("never");
    const button = (label, run, cls = "link") => { const b = document.createElement("button"); b.type = "button"; b.className = cls; b.textContent = t(label); b.onclick = run; return b; };
    li.append(name, info,
      button(c.active ? "off" : "on", () => codeCall({action:"code_set", id:c.id, active:!c.active})),
      button("del", async () => { if (await ask(t("askCode"))) codeCall({action:"code_delete", id:c.id}); }, "link danger"));
    return li;
  }));
}
async function codeCall(body) {
  $("code-error").textContent = "";
  try { const d = await api(body); listCodes(d.codes); return d; }
  catch (e) { fail(e, "code-error"); }
}
$("access").onclick = () => { $("app").classList.remove("open"); $("code-new").hidden = true; $("check-result").textContent = ""; $("code-list").replaceChildren(); $("codes").showModal(); codeCall({action:"codes"}); };
$("code-form").onsubmit = async ev => {
  ev.preventDefault();
  const d = await codeCall({action:"code_new", label:$("code-label").value});
  if (d) { $("code-value").textContent = d.code; $("code-new").hidden = false; $("code-label").value = ""; $("link-copy").textContent = t("copyLink"); }
};
// The code travels after "#", which browsers never send to the server.
const invite = () => `${location.origin}/#code=${$("code-value").textContent}`;
$("link-copy").onclick = async () => {
  try { await navigator.clipboard.writeText(invite()); $("link-copy").textContent = t("copied"); }
  catch { prompt(t("copyLink"), invite()); }
};
$("check").onclick = async () => {
  $("check-result").textContent = t("checking");
  try {
    const r = await api({action:"code_check"});
    $("check-result").textContent = [r.ok ? t("chatOk") : t("chatBad"), ...(r.lines.length ? r.lines : [r.error])].join("\n");
  } catch (e) { $("check-result").textContent = ""; fail(e, "code-error"); }
};
$("signout").onclick = async () => { try { await api({action:"logout"}); location.reload(); } catch (e) { fail(e); } };
async function enter() {
  const code = new URLSearchParams(location.hash.slice(1)).get("code");
  if (code) {   // opened from an invite link
    history.replaceState(null, "", location.pathname);
    try { await api({action:"login", code}); } catch (e) { showGate(); fail(e, "gate-error"); return; }
  }
  start();
}
window.onhashchange = enter;
words(); enter();
