#!/usr/bin/env python3
import os, itertools, html
from data import TYPES, GROUPS
ROOT=os.path.join(os.path.dirname(__file__),"site")
BASE="https://mbticity.com"
BY={t[0]:t for t in TYPES}
CODES=[t[0] for t in TYPES]
urls=[]

CSS="""
@import url("https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Newsreader:ital,opsz,wght@0,6..72,200..800;1,6..72,200..800&family=Space+Grotesk:wght@400;500;600;700&display=swap");
:root{--navy:#060e20;--lime:#cafd00;--cream:#f3ffca;--paper:#f7f5ef;--ink:#101a30;--mut:#5a637c}
*{box-sizing:border-box}
body{margin:0;font-family:Manrope,system-ui,-apple-system,Segoe UI,sans-serif;color:var(--ink);background:var(--paper);line-height:1.7;font-size:17px}
a{color:#3d5a00;text-decoration:none}a:hover{text-decoration:underline}
header{position:sticky;top:0;z-index:50;background:rgba(6,14,32,.88);backdrop-filter:blur(14px);border-bottom:1px solid rgba(255,255,255,.08)}
.nav{max-width:1180px;margin:auto;display:flex;gap:26px;align-items:center;padding:18px 24px;flex-wrap:wrap}
.logo{font-family:Newsreader,Georgia,serif;font-style:italic;font-weight:600;font-size:27px;color:#fff;letter-spacing:.01em}
.logo span{color:var(--lime)}
.nav a{color:#d7deef;font-weight:700;font-size:12.5px;letter-spacing:.14em;text-transform:uppercase}
.nav a:hover{color:var(--lime);text-decoration:none}
.nav .logo{margin-right:auto;text-transform:none;letter-spacing:0}
main{max-width:1180px;margin:auto;padding:56px 24px 96px}
main.narrow{max-width:860px}
/* ---- city hero (legacy Urban Soul look) ---- */
.pagehero{position:relative;color:#fff;text-align:center;padding:104px 24px 92px;background:linear-gradient(180deg,rgba(6,14,32,.30) 0%,rgba(6,14,32,.48) 58%,rgba(6,14,32,.94) 100%),url("/assets/city.jpg") center 38%/cover no-repeat var(--navy)}
.pagehero .inner{max-width:980px;margin:auto}
.eyebrow{display:inline-block;font-family:"Space Grotesk",monospace;font-size:12px;font-weight:600;letter-spacing:.32em;text-transform:uppercase;color:var(--cream);border:1px solid rgba(243,255,202,.45);border-radius:999px;padding:8px 20px 8px 24px;background:rgba(6,14,32,.35)}
.pagehero h1{font-family:Manrope,sans-serif;font-weight:800;font-size:clamp(42px,6.4vw,78px);line-height:1.04;letter-spacing:-.02em;margin:26px 0 20px;color:#fff}
.pagehero h1 em{font-family:Newsreader,Georgia,serif;font-style:italic;font-weight:600;color:var(--cream);letter-spacing:0}
.pagehero .sub{font-size:clamp(17px,2vw,20px);color:#e6ebf7;max-width:720px;margin:0 auto}
.pagehero .sub b{color:var(--lime)}
.herocta{margin-top:38px;display:flex;gap:16px;justify-content:center;flex-wrap:wrap}
.heronote{margin-top:20px;font-size:14px;color:rgba(230,235,247,.75)}
/* duo entry cards on hero */
.duo{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:22px;max-width:920px;margin:48px auto 0;text-align:left}
.duo .card{background:rgba(6,14,32,.58);backdrop-filter:blur(16px);border:1px solid rgba(255,255,255,.16);border-radius:24px;padding:34px 32px;color:#eef2fb;box-shadow:0 30px 80px rgba(0,0,0,.35)}
.duo h2{font-family:Newsreader,Georgia,serif;font-weight:600;font-size:32px;margin:8px 0 10px;color:#fff}
.duo p{color:#ccd6ec}.duo b{color:var(--lime)}
.duo .small,.duo .small a{color:#aebadd}
.kicker{font-family:"Space Grotesk",monospace;font-size:12px;font-weight:600;letter-spacing:.26em;text-transform:uppercase;color:var(--lime)}
/* buttons */
.btn{display:inline-block;background:var(--navy);color:#fff!important;padding:15px 32px;border-radius:999px;font-weight:800;font-size:15px;letter-spacing:.06em;text-transform:uppercase;border:1px solid var(--navy);cursor:pointer;transition:transform .15s,box-shadow .15s}
.btn:hover{background:#13244a;text-decoration:none;transform:translateY(-1px)}
.btn-city{display:inline-block;background:var(--lime);color:#1c2a00!important;padding:16px 36px;border-radius:999px;font-weight:800;font-size:15px;letter-spacing:.08em;text-transform:uppercase;border:1px solid var(--lime);cursor:pointer;box-shadow:0 20px 50px rgba(202,253,0,.28);transition:transform .15s,box-shadow .15s}
.btn-city:hover{background:#dcff4d;text-decoration:none;transform:translateY(-1px);box-shadow:0 26px 60px rgba(202,253,0,.36)}
.btn2{display:inline-block;background:transparent;border:1.5px solid var(--navy);color:var(--navy)!important;padding:14px 30px;border-radius:999px;font-weight:800;font-size:15px;letter-spacing:.06em;text-transform:uppercase;cursor:pointer}
.btn2:hover{background:var(--navy);color:#fff!important;text-decoration:none}
.btn-ghost{display:inline-block;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.4);color:#fff!important;padding:15px 32px;border-radius:999px;font-weight:800;font-size:15px;letter-spacing:.06em;text-transform:uppercase;backdrop-filter:blur(8px)}
.btn-ghost:hover{background:rgba(255,255,255,.18);text-decoration:none}
/* content */
h1{font-family:Newsreader,Georgia,serif;font-weight:600;font-size:clamp(34px,4.4vw,52px);line-height:1.14;color:#0a1428}
h2{font-family:Newsreader,Georgia,serif;font-weight:600;font-size:clamp(27px,3vw,36px);line-height:1.2;margin:56px 0 14px;color:#0a1428}
h3{font-family:Newsreader,Georgia,serif}
.lede{font-size:19px;color:#3c465f}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:20px;margin:28px 0}
.card{background:#fffdf8;border:1px solid #e6e0cd;border-radius:20px;padding:26px;box-shadow:0 6px 24px rgba(16,26,48,.05);transition:transform .15s,box-shadow .15s}
a.card:hover,.card:hover{transform:translateY(-2px);box-shadow:0 16px 40px rgba(16,26,48,.10)}
.card h3{margin:8px 0;font-size:23px;font-weight:600}
.card h3 a{color:#0a1428}.card h3 a:hover{color:#3d5a00;text-decoration:none}
.badge{display:inline-block;padding:3px 12px;border:1px solid;border-radius:999px;font-family:"Space Grotesk",monospace;font-size:11.5px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;background:transparent}
table{border-collapse:separate;border-spacing:0;width:100%;background:#fffdf8;font-size:14px;border:1px solid #e6e0cd;border-radius:16px;overflow:hidden}
th,td{border-bottom:1px solid #eee8d6;border-right:1px solid #eee8d6;padding:9px 6px;text-align:center}
th{background:var(--navy);color:#fff;font-family:"Space Grotesk",monospace;font-size:12px;letter-spacing:.08em}
td a{font-weight:700}
.chartwrap{overflow-x:auto;border-radius:16px}
select,input{padding:14px 18px;border-radius:999px;border:1.5px solid #c9c2ab;background:#fffdf8;font-size:16px;font-family:inherit;font-weight:600}
form.pick{display:flex;gap:12px;flex-wrap:wrap;align-items:center;margin:24px 0}
footer{background:var(--navy);color:#a3aac4;padding:64px 24px 48px;text-align:center;font-size:14.5px}
footer .flogo{font-family:Newsreader,Georgia,serif;font-style:italic;font-size:30px;color:#fff;margin-bottom:14px}
footer .flogo span{color:var(--lime)}
footer a{margin:0 10px;color:#c9d2e8}
.score{font-family:Newsreader,Georgia,serif;font-size:76px;font-weight:600;line-height:1}
.bar{height:12px;background:#e7e2d2;border-radius:999px;overflow:hidden}.bar i{display:block;height:100%;background:linear-gradient(90deg,#5c7a00,#9dc400)}
.q{font-family:Newsreader,Georgia,serif;font-size:clamp(24px,3vw,32px);font-weight:600;line-height:1.35;margin:28px 0 22px;color:#0a1428}
.scale{display:flex;gap:10px;flex-wrap:wrap}.scale button{flex:1;min-width:110px;padding:16px 8px;border-radius:16px;border:1.5px solid #d8d0b8;background:#fffdf8;cursor:pointer;font-weight:700;font-family:inherit;font-size:14.5px;transition:all .12s}
.scale button:hover{border-color:var(--navy);transform:translateY(-1px)}
.scale button.sel{border-color:var(--navy);background:#eef3d8}
.small{color:var(--mut);font-size:14.5px}
.quote{font-family:Newsreader,Georgia,serif;font-style:italic;font-size:23px;line-height:1.5;color:#26314d;border-left:3px solid var(--lime);padding-left:22px;margin:30px 0}
.feats{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:36px;margin:20px 0 8px}
.feats h3{font-size:21px;margin:0 0 8px;color:#0a1428}
.feats h3 span{color:#5c7a00}
.feats p{color:#46506a;margin:0}
@media(max-width:640px){.pagehero{padding:72px 18px 64px}main{padding:40px 18px 72px}.nav{gap:16px;padding:14px 18px}}
"""

def page(path,title,desc,body,extra="",hero=None):
    urls.append(path)
    d=os.path.join(ROOT,path.strip("/"))
    os.makedirs(d,exist_ok=True)
    canon=BASE+(path if path!="/" else "/")
    if hero is None:
        hero_html=""
    elif isinstance(hero,tuple):
        hero_html=f'<section class="pagehero"><div class="inner"><span class="eyebrow">{hero[0]}</span><h1>{hero[1]}</h1><p class="sub">{hero[2]}</p></div></section>'
    else:
        hero_html=hero
    doc=f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
<meta property="og:type" content="website"><meta property="og:url" content="{canon}">
<meta name="twitter:card" content="summary">
<link rel="icon" href="/favicon.png"><link rel="stylesheet" href="/assets/style.css">{extra}
<script async src="https://www.googletagmanager.com/gtag/js?id=G-T558GYCV8H"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','G-T558GYCV8H');</script>
</head><body>
<header><nav class="nav"><a class="logo" href="/">MBTI<span>City</span></a>
<a href="/mbti-test/">Free Test</a><a href="/mbti-types/">16 Types</a><a href="/compatibility/">Compatibility</a>
<a href="/mbti-characters/">Characters</a><a href="/quiz">City Match</a><a href="/pricing">Pricing</a></nav></header>
{hero_html}<main>{body}</main>
<footer><div class="flogo">MBTI<span>City</span></div><p>MBTI City — free personality tools for self-discovery and fun. Not affiliated with the official MBTI® assessment; entertainment and self-exploration only, not for hiring or diagnosis.</p>
<p><a href="/mbti-test/">Test</a><a href="/mbti-types/">Types</a><a href="/compatibility/">Compatibility</a><a href="/mbti-characters/">Characters</a><a href="/quiz">City Match</a><a href="/pricing">Pricing</a><a href="/blog">Blog</a><a href="/methodology">Methodology</a><a href="/terms">Terms</a><a href="/privacy">Privacy</a></p>
<p>Contact: hello@mbticity.com</p></footer></body></html>"""
    open(os.path.join(d,"index.html"),"w").write(doc)

def compat_score(a,b):
    # deterministic, explainable-ish
    s=62
    if a[1]==b[1]: s+=10          # shared N/S worldview
    if a[2]!=b[2]: s+=6           # T/F balance
    if a[0]!=b[0]: s+=5           # E/I balance
    if a[3]==b[3]: s+=5           # lifestyle sync
    if a==b: s=78
    return max(52,min(96,s))

def verdict(s):
    return "Golden pair" if s>=88 else "Strong match" if s>=80 else "Good chemistry" if s>=72 else "Growth pair" if s>=64 else "Opposites attract — with effort"

# ---------- HOME ----------
type_cards="".join(f'<div class="card"><span class="badge" style="color:{t[3]};border-color:{t[3]}">{t[2]}</span><h3><a href="/mbti/{t[0].lower()}/">{t[0]} — {t[1]}</a></h3><p class="small">{t[4]}</p></div>' for t in TYPES)
home_hero=f"""
<section class="pagehero"><div class="inner">
<span class="eyebrow">Urban DNA Analysis</span>
<h1>Know Your Type.<br><em>Find Your City.</em></h1>
<p class="sub">Two tools, one personality: a free MBTI-style test with your identity card, and our city match that pairs your type with the US city where you would truly thrive.</p>
<div class="duo">
<div class="card"><span class="kicker">Free \u00b7 5 minutes</span><h2>Free MBTI Test</h2>
<p>60 questions. Your type, dimension percentages, identity card and a shareable poster \u2014 free, no sign-up.</p>
<p><a class="btn-ghost" href="/mbti-test/">Start the free test</a></p>
<p class="small">Know your type? <a href="/mbti-types/">Jump to your type</a> \u00b7 <a href="/compatibility/">Check compatibility</a></p></div>
<div class="card"><span class="kicker">City Match \u00b7 #3 city free</span><h2>MBTI City Match</h2>
<p>28 questions match you to 50 US cities. Your <b>#3 city is free</b>. Unlock your <b>#1 and #2 cities</b> in full \u2014 neighborhoods and a relocation plan \u2014 for $9.99 one-time.</p>
<p><a class="btn-city" href="/quiz">Find my city</a></p>
<p class="small"><a href="/pricing">See what the report includes</a></p></div>
</div></div></section>
"""
home=f"""
<div class="feats">
<div><h3><span>\u2726</span> MBTI Powered</h3><p>We use the Myers-Briggs framework to analyze your psychological preferences \u2014 whether you are an INTJ seeking intellectual hubs or an ENFP looking for creative energy.</p></div>
<div><h3><span>\u27a4</span> 50 US Cities</h3><p>From the fast-paced streets of New York City to the artistic sanctuary of Santa Fe, we have indexed 50 major US metropolitan areas across 4 psychological dimensions.</p></div>
<div><h3><span>\u2756</span> Relocation Roadmap</h3><p>Do not just find a city; find a new life. The full report goes deeper: neighborhoods, job market and social scene for each matched city.</p></div>
</div>
<h2>MBTI Compatibility</h2><p class="lede">Pick two types and see your match score, strengths and friction points \u2014 or browse the full <a href="/compatibility/">compatibility chart</a>.</p>
<form class="pick" onsubmit="location='/compatibility/'+document.getElementById('ca').value+'-'+document.getElementById('cb').value+'/';return false">
<select id="ca">{''.join(f'<option value="{c.lower()}">{c}</option>' for c in CODES)}</select>
<select id="cb">{''.join(f'<option value="{c.lower()}">{c}</option>' for c in CODES)}</select>
<button class="btn" type="submit">See match</button></form>
<h2>The 16 Personality Types</h2><div class="grid">{type_cards}</div>
<h2>Your Soul City</h2><p class="lede">Our original tool: match your type to the US city where you would truly thrive. Your #3 city and its overview are free. The paid report ($9.99 one-time) unlocks your #1 and #2 cities in full, neighborhood picks and the step-by-step relocation plan.</p>
<p><a class="btn-city" href="/quiz">Find my city</a></p>
<h2>Learn the language</h2><p><a href="/mbti-letters-meaning/">What the 4 letters mean</a> \u00b7 <a href="/mbti-meaning/">MBTI meaning</a> \u00b7 <a href="/mbti-chart/">MBTI chart</a> \u00b7 <a href="/mbti-colors/">MBTI colors</a> \u00b7 <a href="/mbti-wheel/">MBTI wheel</a> \u00b7 <a href="/mbti-characters/">MBTI characters</a></p>
"""
page("/","MBTI Test Free — 16 Types, Compatibility & Your Soul City | MBTI City",
 "Free 60-question MBTI-style personality test with identity card and shareable poster. Explore all 16 types, compatibility chart and your perfect US city match.",home,hero=home_hero)

# ---------- TEST ----------
QUESTIONS=[
("E","You feel energized after spending time with a lively group of people."),
("E","You usually start conversations with strangers easily."),
("E","You prefer talking through problems out loud rather than thinking silently."),
("E","At a party, you are often one of the last to leave."),
("E","You have a wide circle of friends and acquaintances."),
("E","You would rather spend a free Saturday out with people than home alone."),
("E","You think best while bouncing ideas off others."),
("E","Being the center of attention feels fun, not draining."),
("E","You often say things before fully thinking them through."),
("E","You recharge by being around people, even casually."),
("E","You enjoy group brainstorming more than solo work."),
("E","You are quick to share your feelings with others."),
("E","A quiet weekend with no plans sounds boring to you."),
("E","You make new friends easily wherever you go."),
("E","You prefer a busy, buzzing workplace to a quiet one."),
("N","You are more interested in future possibilities than present facts."),
("N","You often notice patterns and hidden meanings others miss."),
("N","You trust your gut instincts when making decisions."),
("N","You enjoy abstract theories and 'what if' questions."),
("N","You focus on the big picture more than the details."),
("N","You often daydream about how things could be different."),
("N","You prefer inventing a new way over following instructions."),
("N","Symbols, metaphors and stories speak to you strongly."),
("N","You get bored with routine, repetitive tasks."),
("N","You often think about the meaning behind events."),
("N","You would rather imagine a product than build it step by step."),
("N","You notice connections between unrelated ideas."),
("N","Practical details feel like a chore compared to ideas."),
("N","You often have sudden insights that feel obviously true."),
("N","You prefer possibilities and options over a fixed plan."),
("F","Harmony in your relationships matters more than being right."),
("F","You make decisions by considering how people will feel."),
("F","Criticism of your work feels personal, even when it is fair."),
("F","You naturally notice when someone is upset, even if they hide it."),
("F","You would bend a rule to help someone in need."),
("F","Being appreciated matters a lot to you."),
("F","You avoid conflict even when you disagree strongly."),
("F","Your values guide your choices more than pure logic."),
("F","You feel other people's emotions as if they were your own."),
("F","A kind word can change your whole day."),
("F","You prefer tactful honesty over blunt truth."),
("F","Helping someone grow gives you deep satisfaction."),
("F","You decide with your heart first, then justify with logic."),
("F","Cold, purely analytical people can feel hard to trust."),
("F","You often put others' needs before your own."),
("J","You like having a plan and sticking to it."),
("J","You finish tasks well before the deadline."),
("J","A messy desk makes it hard for you to think."),
("J","You prefer decisions made and settled over open options."),
("J","You keep lists, calendars or systems for your life."),
("J","Last-minute changes of plan stress you out."),
("J","You work steadily toward goals rather than in bursts."),
("J","You like clear rules and expectations."),
("J","You usually prepare for trips in advance, in detail."),
("J","Unfinished tasks nag at you until they are done."),
("J","You prefer a structured day to a spontaneous one."),
("J","You make decisions quickly once you have enough information."),
("J","You enjoy crossing things off a to-do list."),
("J","Surprises are fun only when they are planned."),
("J","You would rather be early than fashionably late."),
]
import json
qjson=json.dumps(QUESTIONS)
typedata=json.dumps({t[0]:{"nick":t[1],"group":t[2],"color":t[3],"tag":t[4],"quote":t[13]} for t in TYPES})
test_body=f"""
<p class="lede">Answer honestly \u2014 there are no wrong answers. Your result includes your type, dimension percentages, identity card and a downloadable share poster.</p>
<div id="quiz"><div class="bar"><i id="prog" style="width:0%"></i></div><p class="small" id="count"></p>
<div class="q" id="qtext"></div>
<div class="scale" id="scale"></div>
<p class="small">Strongly disagree ← → Strongly agree</p></div>
<div id="result" style="display:none"></div>
<script>
const Q={qjson}, TD={typedata}; let i=0; const ans=[];
const labels=["Strongly disagree","Disagree","Slightly disagree","Neutral","Slightly agree","Agree","Strongly agree"];
function render(){{
 if(i>=Q.length) return finish();
 document.getElementById('prog').style.width=(i/Q.length*100)+'%';
 document.getElementById('count').textContent='Question '+(i+1)+' of '+Q.length;
 document.getElementById('qtext').textContent=Q[i][1];
 const s=document.getElementById('scale'); s.innerHTML='';
 labels.forEach((l,v)=>{{const b=document.createElement('button');b.textContent=l;b.onclick=()=>{{ans.push(v-3);i++;render();}};s.appendChild(b);}});
}}
function finish(){{
 const sc={{E:0,N:0,F:0,J:0}};
 Q.forEach((q,idx)=>sc[q[0]]+=ans[idx]);
 const pct=v=>Math.round(50+v/45*50);
 const type=(sc.E>=0?'E':'I')+(sc.N>=0?'N':'S')+(sc.F>=0?'F':'T')+(sc.J>=0?'J':'P');
 const d=TD[type];
 document.getElementById('quiz').style.display='none';
 const r=document.getElementById('result'); r.style.display='block';
 const bars=[['Extraversion',pct(sc.E),'Introversion'],['Intuition',pct(sc.N),'Sensing'],['Feeling',pct(sc.F),'Thinking'],['Judging',pct(sc.J),'Perceiving']]
  .map(x=>`<p><b>${{x[0]}} ${{x[1]}}%</b> vs ${{x[2]}} ${{100-x[1]}}%</p><div class="bar"><i style="width:${{x[1]}}%"></i></div>`).join('');
 r.innerHTML=`<div class="card" style="text-align:center;border-top:8px solid ${{d.color}}">
  <span class="badge" style="color:${{d.color}};border-color:${{d.color}}">${{d.group}}</span>
  <div class="score" style="color:${{d.color}}">${{type}}</div><h2 style="margin:4px">${{d.nick}}</h2>
  <p>${{d.tag}}</p><p><i>“${{d.quote}}”</i></p></div>
  <h2>Your four dimensions</h2>${{bars}}
  <p style="margin:24px 0"><button class="btn" onclick="poster('${{type}}')">Download share poster</button>
  <a class="btn2" href="/mbti/${{type.toLowerCase()}}/">Read your full type guide</a>
  <a class="btn2" href="/compatibility/">Check compatibility</a>
  <a class="btn2" href="/quiz">Find your soul city</a></p>
  <canvas id="cv" width="1080" height="1350" style="display:none"></canvas>`;
}}
function poster(type){{
 const d=TD[type],c=document.getElementById('cv'),x=c.getContext('2d');
 x.fillStyle='#060e20';x.fillRect(0,0,1080,1350);x.fillStyle='#fff';x.textAlign='center';
 x.font='700 44px system-ui';x.fillText(d.group.toUpperCase(),540,220);
 x.font='800 260px system-ui';x.fillText(type,540,520);
 x.font='700 72px system-ui';x.fillText(d.nick,540,660);
 x.font='42px system-ui';
 wrap(x,d.tag,540,790,880,58); wrap(x,'“'+d.quote+'”',540,1030,880,58);
 x.font='700 40px system-ui';x.fillText('mbticity.com — take the free test',540,1260);
 const a=document.createElement('a');a.download=type+'-mbticity-poster.png';a.href=c.toDataURL('image/png');a.click();
}}
function wrap(x,text,cx,y,mw,lh){{const w=text.split(' ');let line='';for(const word of w){{if(x.measureText(line+word).width>mw){{x.fillText(line,cx,y);y+=lh;line='';}}line+=word+' ';}}x.fillText(line,cx,y);}}
render();
</script>
<h2>How this test works</h2><p>Sixty statements measure four preferences: Extraversion/Introversion, Intuition/Sensing, Feeling/Thinking and Judging/Perceiving. Scores near 50% mean you flex between both sides — read both type guides and trust the one that feels like home. This is a free self-discovery tool for entertainment, not the official MBTI® assessment.</p>
"""
page("/mbti-test/","MBTI Test Free — 60 Questions, Instant Result & Share Poster",
 "Take the free 60-question MBTI-style personality test. Get your type, identity card, dimension percentages and a downloadable share poster in 5 minutes.",test_body,
 hero=("Free Test \u00b7 60 Questions \u00b7 5 Minutes","Free MBTI <em>Personality Test</em>","Sixty questions, one honest mirror. No sign-up, no card \u2014 just your type, your identity card and a poster worth sharing."))

# ---------- TYPES HUB ----------
page("/mbti-types/","MBTI Types — All 16 Personality Types Explained",
 "Explore all 16 MBTI types: nicknames, strengths, love, friendship, careers and soul cities for INTJ, INFP, ENFP, ISTJ and every type in between.",
 f"<p class='lede'>Four letters, sixteen ways of being human. Find your type \u2014 or take the <a href='/mbti-test/'>free test</a> first.</p>"
 + "".join(f"<h2>{g}</h2><p>{GROUPS[g][1]}</p><div class='grid'>"+ "".join(f'<div class="card"><h3><a href="/mbti/{t[0].lower()}/">{t[0]} — {t[1]}</a></h3><p class="small">{t[4]}</p></div>' for t in TYPES if t[2]==g)+"</div>" for g in GROUPS),
 hero=("The 16 Types","Sixteen Ways of <em>Being Human</em>","Analysts, Diplomats, Sentinels and Explorers \u2014 nicknames, strengths, love, careers and soul cities for every type."))

# ---------- TYPE PAGES ----------
for t in TYPES:
    code,nick,group,color,tag,desc,strengths,growth,love,friend,careers,city,chars,quote=t
    best=sorted([c for c in CODES if c!=code],key=lambda c:-compat_score(code,c))[:4]
    body=f"""
<p class="lede">{desc}</p>
<p class="quote">\u201c{quote}\u201d</p>
<p><a class="btn" href="/mbti-test/">Take the free test</a> <a class="btn2" href="/quiz">Find your soul city</a></p>
<h2>{code} strengths</h2><ul>{''.join(f'<li>{s}</li>' for s in strengths)}</ul>
<h2>{code} growth edge</h2><p>{growth}</p>
<h2>{code} in love</h2><p>{love}</p>
<h2>{code} friendship</h2><p>{friend}</p>
<h2>{code} careers</h2><ul>{''.join(f'<li>{c}</li>' for c in careers)}</ul>
<h2>{code} soul city vibe</h2><p>{city} Take the <a href="/quiz">city match quiz</a> to see your #3 city free and unlock your #1 and #2 matches.</p>
<h2>{code} character archetypes</h2><p>{', '.join(chars)}. See the full <a href="/mbti-characters/{code.lower()}/">{code} characters</a> page.</p>
<h2>Best {code} compatibility matches</h2><div class="grid">
{''.join(f'<div class="card"><h3><a href="/compatibility/{code.lower()}-{c.lower()}/">{code} + {c}</a></h3><p class="score" style="color:{color}">{compat_score(code,c)}%</p><p class="small">{verdict(compat_score(code,c))}</p></div>' for c in best)}
</div><p><a href="/compatibility/">See the full compatibility chart →</a> · <a href="/mbti-types/">All 16 types</a></p>
"""
    page(f"/mbti/{code.lower()}/",f"{code} Personality Type — {nick}: Traits, Love, Careers & Compatibility",
     f"{code} ({nick}): {tag} Strengths, love life, friendship, careers, soul city and best compatibility matches.",body,
     hero=(group,f"{code} \u2014 <em>{nick}</em>",tag))

# ---------- COMPATIBILITY ----------
rows=""
for a in CODES:
    cells="".join(f'<td><a href="/compatibility/{a.lower()}-{b.lower()}/">{compat_score(a,b)}</a></td>' for b in CODES)
    rows+=f"<tr><th>{a}</th>{cells}</tr>"
chart=f"<div class='chartwrap'><table><tr><th></th>{''.join(f'<th>{c}</th>' for c in CODES)}</tr>{rows}</table></div>"
page("/compatibility/","MBTI Compatibility Chart — All 16×16 Match Scores",
 "The complete MBTI compatibility chart: match scores for every pair of the 16 types, with love, friendship and work guides for all 136 combinations.",
 f"""<p class="lede">Every pair, one score. Click any cell for the full love, friendship and work breakdown \u2014 or pick two types:</p>
<form class="pick" onsubmit="location='/compatibility/'+document.getElementById('ca').value+'-'+document.getElementById('cb').value+'/';return false">
<select id="ca">{''.join(f'<option value="{c.lower()}">{c}</option>' for c in CODES)}</select>
<select id="cb">{''.join(f'<option value="{c.lower()}">{c}</option>' for c in CODES)}</select>
<button class="btn" type="submit">See match</button></form>
<p class="small">Don't know your type? <a href="/mbti-test/">Take the free test</a> first.</p>{chart}
<h2>How to read the chart</h2><p>Scores weigh shared worldview (N/S), thinking\u2013feeling balance, energy balance (E/I) and lifestyle sync (J/P). A lower score is not a verdict \u2014 it marks where two types must translate for each other. The best pairs communicate; the chart just shows where the work is.</p>""",
 hero=("Compatibility","Every Pair, <em>One Score</em>","The full 16\u00d716 MBTI compatibility chart \u2014 love, friendship and work guides for all 136 combinations."))

for a,b in itertools.combinations_with_replacement(CODES,2):
    for x,y in [(a,b)] if a==b else [(a,b),(b,a)]:
        s=compat_score(x,y); A,B=BY[x],BY[y]
        shared = "You see the world through the same lens ("+("intuition" if x[1]=="N" else "sensing")+") — conversations click fast and you rarely have to explain your starting point." if x[1]==y[1] else "One of you leads with possibilities, the other with facts — you cover each other's blind spots when you respect the difference."
        balance = "Your thinking–feeling balance is complementary: one brings logic, the other brings heart, and decisions get both." if x[2]!=y[2] else "You decide the same way, which feels effortless — just watch that neither of you plays the missing role when it matters."
        energy = "Energy-wise you balance: one recharges with people, the other in quiet, so social life needs a rhythm you both agree on." if x[0]!=y[0] else "Your social batteries match, making plans and downtime easy to sync."
        life = "Your lifestyles sync — similar needs for structure and spontaneity keep daily friction low." if x[3]==y[3] else "One plans, one improvises. This is your classic friction point — and also where you teach each other the most."
        body=f"""
<div class="card" style="text-align:center"><div class="score" style="color:{A[3]}">{s}%</div><p><b>{verdict(s)}</b></p>
<div class="bar"><i style="width:{s}%"></i></div></div>
<h2>Why {x} and {y} click</h2><p>{shared}</p><p>{balance}</p>
<h2>Where {x} + {y} friction shows up</h2><p>{energy}</p><p>{life}</p>
<h2>{x} + {y} in love</h2><p>{A[8]}</p><p>{B[8]}</p>
<h2>{x} + {y} as friends</h2><p>{A[9]}</p><p>{B[9]}</p>
<h2>{x} + {y} at work</h2><p>{x} strengths: {', '.join(A[6][:2]).lower()}. {y} strengths: {', '.join(B[6][:2]).lower()}. Together you cover strategy and execution when roles are explicit.</p>
<p><a class="btn" href="/mbti-test/">Take the free test</a> <a class="btn2" href="/compatibility/">Full chart</a>
<a class="btn2" href="/mbti/{x.lower()}/">{x} guide</a> <a class="btn2" href="/mbti/{y.lower()}/">{y} guide</a></p>
"""
        page(f"/compatibility/{x.lower()}-{y.lower()}/",f"{x} and {y} Compatibility — {s}% Match: Love, Friendship & Work",
         f"{x} ({A[1]}) + {y} ({B[1]}) compatibility score {s}%: {verdict(s).lower()}. Strengths, friction points, love, friendship and work dynamics.",body,
         hero=("Compatibility",f"{x} + <em>{y}</em>",f"<b>{A[1]}</b> meets <b>{B[1]}</b> \u2014 a {s}% match. {verdict(s)}."))

# ---------- CHARACTERS ----------
page("/mbti-characters/","MBTI Characters — Fictional Archetypes for All 16 Types",
 "MBTI characters by type: the archetypes, anime and story roles each of the 16 personality types plays, from INTJ masterminds to ESFP stars.",
 "<p class='lede'>Every story needs all sixteen. Find the archetypes your type plays in anime, film and fiction.</p><div class='grid'>"
 + "".join(f'<div class="card"><span class="badge" style="color:{t[3]};border-color:{t[3]}">{t[2]}</span><h3><a href="/mbti-characters/{t[0].lower()}/">{t[0]} characters</a></h3><p class="small">{", ".join(t[12])}</p></div>' for t in TYPES)+"</div>",
 hero=("Characters","Every Story Needs <em>All Sixteen</em>","The archetypes each type plays in anime, film and fiction \u2014 from mastermind strategists to born show-stoppers."))
for t in TYPES:
    page(f"/mbti-characters/{t[0].lower()}/",f"{t[0]} Characters — {t[1]} Archetypes in Anime & Fiction",
     f"{t[0]} characters and archetypes: {', '.join(t[12])}. Why {t[0]}s play these roles and how to spot one.",
     f"""<p class="lede"><b>{t[1]}</b> \u2014 {t[4]}</p>
<h2>The {t[0]} archetypes</h2><ul>{''.join(f'<li><b>{c}</b></li>' for c in t[12])}</ul>
<p>Storytellers reach for {t[0]} when a character must embody: {', '.join(t[6][:3]).lower()}. Their growth arc usually mirrors the real {t[0]} edge — {t[7]}</p>
<p>Spot a {t[0]} by their quote energy: <i>“{t[13]}”</i></p>
<p><a class="btn" href="/mbti-test/">Which type are you?</a> <a class="btn2" href="/mbti/{t[0].lower()}/">{t[0]} full guide</a> <a class="btn2" href="/mbti-characters/">All characters</a></p>""",
     hero=(t[2]+" \u00b7 Characters",f"{t[0]} <em>Characters</em>",", ".join(t[12])+" \u2014 the roles storytellers hand to "+t[0]+"s."))

# ---------- INFO PAGES ----------
page("/mbti-letters-meaning/","MBTI Letters Meaning — What E, I, N, S, T, F, J, P Stand For",
 "MBTI letters meaning explained simply: Extraversion/Introversion, Intuition/Sensing, Feeling/Thinking, Judging/Perceiving — with examples for all 16 types.",
 """<p class="lede">Four letters, four preferences. Here is what each one actually means.</p>
<h2>E vs I — where you get energy</h2><p><b>E (Extraversion)</b>: recharges around people, thinks out loud. <b>I (Introversion)</b>: recharges in quiet, thinks before speaking. Neither is shyness or confidence — it is about energy.</p>
<h2>N vs S — how you take in information</h2><p><b>N (Intuition)</b>: patterns, possibilities, the big picture. <b>S (Sensing)</b>: facts, details, the present moment. N asks 'what could be', S asks 'what is'.</p>
<h2>T vs F — how you decide</h2><p><b>T (Thinking)</b>: logic, consistency, cause and effect. <b>F (Feeling)</b>: values, harmony, impact on people. Both can be smart and kind — they prioritize differently.</p>
<h2>J vs P — how you organize life</h2><p><b>J (Judging)</b>: plans, structure, decisions settled. <b>P (Perceiving)</b>: options open, spontaneous, adaptable. J finishes, P explores.</p>
<p><a class="btn" href="/mbti-test/">Find your four letters \u2014 free test</a> <a class="btn2" href="/mbti-types/">All 16 types</a></p>""",
 hero=("Letters Meaning","What the Four Letters <em>Really Mean</em>","E or I, N or S, T or F, J or P \u2014 the four preferences behind every type, in plain language."))
page("/mbti-meaning/","MBTI Meaning — What MBTI Is and How the 16 Types Work",
 "MBTI meaning explained: the Myers-Briggs framework, four preference pairs, 16 personality types, and how to use your type for self-discovery.",
 """<p class="lede">MBTI (Myers-Briggs Type Indicator) sorts personality preferences into four pairs — Extraversion/Introversion, Intuition/Sensing, Feeling/Thinking, Judging/Perceiving — creating 16 types like INTJ or ENFP.</p>
<p>It is best used as a mirror, not a label: a language for why you recharge, decide and organize the way you do, and why other people do it differently. Our free test gives you a type, dimension percentages and a shareable identity card.</p>
<p><a class="btn" href="/mbti-test/">Take the free test</a> <a class="btn2" href="/mbti-letters-meaning/">Letters meaning</a> <a class="btn2" href="/mbti-types/">16 types</a></p>
<p class="small">MBTI\u00ae is a trademark of its owners; this site is an independent self-discovery tool for entertainment, not the official assessment.</p>""",
 hero=("MBTI Meaning","A Mirror, <em>Not a Label</em>","What MBTI is, how the 16 types work, and how to use your type for self-discovery."))
grid16="<div class='grid'>"+"".join(f'<div class="card" style="border-top:6px solid {t[3]}"><h3><a href="/mbti/{t[0].lower()}/">{t[0]}</a></h3><p class="small">{t[1]}<br>{t[2]}</p></div>' for t in TYPES)+"</div>"
page("/mbti-chart/","MBTI Chart — All 16 Types at a Glance",
 "The MBTI chart: all 16 personality types grouped by Analysts, Diplomats, Sentinels and Explorers, with nicknames and links to full guides.",
 f"<p class='lede'>All sixteen types, four families. Click any type for its full guide.</p>{grid16}<p><a class='btn' href='/mbti-test/'>Take the free test</a> <a class='btn2' href='/compatibility/'>Compatibility chart</a></p>",
 hero=("MBTI Chart","All Sixteen, <em>At a Glance</em>","Analysts, Diplomats, Sentinels and Explorers \u2014 the complete chart with nicknames and full guides."))
page("/mbti-colors/","MBTI Colors — What Color Is Each Personality Type?",
 "MBTI colors for all 16 types: Analysts violet, Diplomats green, Sentinels blue, Explorers amber — plus each type's signature shade.",
 "<p class='lede'>Each family has a color language: Analysts violet for strategy, Diplomats green for growth and empathy, Sentinels blue for trust and order, Explorers amber for energy and action.</p><div class='grid'>"
 +"".join(f'<div class="card" style="background:{t[3]};color:#fff"><h3><a href="/mbti/{t[0].lower()}/" style="color:#fff">{t[0]} — {t[1]}</a></h3><p>{t[3]} · {t[2]}</p></div>' for t in TYPES)
 +"</div><p><a class='btn' href='/mbti-test/'>Find your type and color</a></p>",
 hero=("MBTI Colors","What Color Is <em>Your Type?</em>","Violet Analysts, green Diplomats, blue Sentinels, amber Explorers \u2014 plus each type\u2019s signature shade."))
page("/mbti-wheel/","MBTI Wheel — The 16 Types in a Circle",
 "The MBTI wheel explained: how the 16 types arrange by temperament and preference, and how to read opposite and neighboring types.",
 f"""<p class="lede">The wheel arranges the 16 types so neighbors share three letters and opposites share none — your opposite type is your growth mirror (INTJ ↔ ESFP, INFP ↔ ESTJ, and so on).</p>
{grid16}
<p>Read the wheel by families: Analysts (NT) think in systems, Diplomats (NF) in meaning, Sentinels (SJ) in duty, Explorers (SP) in action.</p>
<p><a class="btn" href="/mbti-test/">Take the free test</a> <a class="btn2" href="/compatibility/">Compatibility chart</a></p>""",
 hero=("MBTI Wheel","Sixteen Types, <em>One Circle</em>","Neighbors share three letters; opposites share none \u2014 your opposite is your growth mirror."))

# assets + sitemap
os.makedirs(os.path.join(ROOT,"assets"),exist_ok=True)
open(os.path.join(ROOT,"assets","style.css"),"w").write(CSS)
import shutil; shutil.copy(os.path.join(os.path.dirname(__file__),"city.jpg"),os.path.join(ROOT,"assets","city.jpg"))
old=["/pricing","/blog","/methodology","/terms","/privacy","/quiz",
"/blog/infj-santa-fe-trend","/blog/entj-savannah-struggle","/blog/enfp-best-cities-to-live",
"/blog/enfp-creative-jobs-live-music-cities","/blog/esfj-warm-communities-best-cities","/blog/entp-startup-debate-cities"]
allurls=sorted(set(urls)) + [u+"/" if not u.endswith("/") else u for u in old]
sm='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
for u in allurls:
    sm+=f"<url><loc>{BASE}{u}</loc><lastmod>2026-12-25</lastmod></url>\n"
sm+="</urlset>\n"
open(os.path.join(ROOT,"sitemap.xml"),"w").write(sm)
print("pages",len(urls),"sitemap",len(allurls))
