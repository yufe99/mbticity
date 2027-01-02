#!/usr/bin/env python3
import os, itertools, html, json
from data import TYPES, GROUPS
import citypages
ROOT=os.path.join(os.path.dirname(__file__),"site")
BASE="https://mbticity.com"
BY={t[0]:t for t in TYPES}
CODES=[t[0] for t in TYPES]
urls=[]

CSS="""
@import url("https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Newsreader:ital,opsz,wght@0,6..72,200..800;1,6..72,200..800&family=Space+Grotesk:wght@400;500;600;700&display=swap");
:root{--navy:#060e20;--lime:#cafd00;--cream:#eaffae;--paper:#f7f5ef;--ink:#101a30;--mut:#5a637c}
*{box-sizing:border-box}
body{margin:0;font-family:Manrope,system-ui,-apple-system,Segoe UI,sans-serif;color:var(--ink);background:var(--paper);line-height:1.7;font-size:17px;overflow-x:hidden}
a{color:#3d5a00;text-decoration:none}a:hover{text-decoration:underline}
header{position:sticky;top:0;z-index:50;background:rgba(6,14,32,.88);backdrop-filter:blur(14px);border-bottom:1px solid rgba(255,255,255,.08)}
.nav{max-width:1180px;margin:auto;display:flex;gap:26px;align-items:center;padding:18px 24px;flex-wrap:wrap}
.logo{font-family:Newsreader,Georgia,serif;font-style:italic;font-weight:800;font-size:40px;line-height:1;color:#fff;letter-spacing:.01em}
.logo span{color:var(--lime)}
.nav a{color:#d7deef;font-weight:700;font-size:12.5px;letter-spacing:.14em;text-transform:uppercase}
.nav a:hover{color:var(--lime);text-decoration:none}
.nav .logo{margin-right:auto;text-transform:none;letter-spacing:0;font-size:40px;font-weight:800;color:#fff}
.nav .logo:hover{color:#fff}
main{max-width:1180px;margin:auto;padding:56px 24px 96px}
main.narrow{max-width:860px}
/* ---- city hero (legacy Urban Soul look) ----
   Legacy reference: skyline zoomed in so towers fill the frame (not the
   whole aerial shrunk to fit), under a deep-blue frosted-glass haze.
   ::before = enlarged, softened photo; ::after = translucent navy
   gradient + backdrop blur (the frosted layer); text floats above. */
.pagehero{position:relative;isolation:isolate;overflow:hidden;color:#fff;text-align:center;padding:104px 24px 92px;background:var(--navy)}
.pagehero::before{content:"";position:absolute;inset:-4%;z-index:-2;background:url("/assets/city.jpg") center 30%/cover no-repeat;transform:scale(1.58);transform-origin:50% 12%;filter:blur(1.2px) saturate(.8) brightness(.82) contrast(.97)}
.pagehero::after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,rgba(6,14,32,.66) 0%,rgba(6,14,32,.52) 34%,rgba(6,14,32,.62) 62%,rgba(6,14,32,.94) 100%);backdrop-filter:blur(2px) saturate(.88);-webkit-backdrop-filter:blur(2px) saturate(.88)}
.pagehero h1,.pagehero .sub{text-shadow:0 2px 24px rgba(6,14,32,.55)}
.pagehero .inner{position:relative;max-width:980px;margin:auto}
.eyebrow{display:inline-block;font-family:"Space Grotesk",monospace;font-size:12px;font-weight:600;letter-spacing:.32em;text-transform:uppercase;color:#efffb8;border:1px solid rgba(239,255,184,.55);border-radius:999px;padding:8px 20px 8px 24px;background:rgba(84,96,52,.38);backdrop-filter:blur(6px)}
.pagehero h1{font-family:Manrope,sans-serif;font-weight:800;font-size:clamp(44px,6.6vw,82px);line-height:.98;letter-spacing:-.035em;margin:26px 0 22px;color:#ffffff}
.pagehero h1 em{font-family:Newsreader,Georgia,serif;font-style:italic;font-weight:800;font-size:1.1em;color:#eaffae;letter-spacing:-.02em}
.pagehero .sub{font-size:clamp(17px,2vw,20px);color:#bcc8e2;max-width:720px;margin:0 auto}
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
footer .flogo{font-family:Newsreader,Georgia,serif;font-style:italic;font-weight:800;font-size:42px;line-height:1;color:#fff;margin-bottom:14px}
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
@media(max-width:640px){.pagehero{padding:72px 18px 64px}.pagehero::before{transform:scale(1.34)}main{padding:40px 18px 72px}.nav{gap:16px;padding:14px 18px}.nav .logo{font-size:34px}}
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
<meta property="og:image" content="https://mbticity.com/assets/city.jpg"><meta property="og:image:alt" content="MBTI City — find the US city that fits your personality type">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{html.escape(title)}"><meta name="twitter:description" content="{html.escape(desc)}"><meta name="twitter:image" content="https://mbticity.com/assets/city.jpg">
<script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"WebPage","name":title,"description":desc,"url":canon,"inLanguage":"en","isPartOf":{"@type":"WebSite","name":"MBTI City","url":"https://mbticity.com/"}})}</script>
<link rel="icon" href="/favicon.png"><link rel="preload" as="image" href="/assets/city.jpg"><link rel="stylesheet" href="/assets/style.css">{extra}
<script async src="https://www.googletagmanager.com/gtag/js?id=G-T558GYCV8H"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','G-T558GYCV8H');</script>
<script>if(location.hostname==="mbticity.com"||location.hostname==="www.mbticity.com"){{(function(c,l,a,r,i,t,y){{c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);}})(window,document,"clarity","script","zk6o22tvy5");}}</script>
</head><body>
<header><nav class="nav"><a class="logo" href="/">MBTI<span>City</span></a>
<a href="/mbti-test/">Free Test</a><a href="/mbti-types/">16 Types</a><a href="/compatibility/">Compatibility</a>
<a href="/mbti-characters/">Characters</a><a href="/quiz/">City Match</a><a href="/mbti-relocation-guide/">City Guides</a><a href="/pricing/">Pricing</a></nav></header>
{hero_html}<main>{body}</main>
<footer><div class="flogo">MBTI<span>City</span></div><p>MBTI City — free personality tools for self-discovery and fun. Not affiliated with the official MBTI® assessment; entertainment and self-exploration only, not for hiring or diagnosis.</p>
<p><a href="/mbti-test/">Test</a><a href="/mbti-types/">Types</a><a href="/compatibility/">Compatibility</a><a href="/mbti-compatibility-chart/">Chart</a><a href="/mbti-compatibility-test/">Match Test</a><a href="/mbti-characters/">Characters</a><a href="/quiz/">City Match</a><a href="/mbti-relocation-guide/">Relocation Guide</a><a href="/2027-mbti-predictions/">2027 Predictions</a><a href="/most-introverted-cities-usa/">Introvert Cities</a><a href="/best-cities-for-extroverts/">Extrovert Cities</a><a href="/pricing/">Pricing</a><a href="/blog/">Blog</a><a href="/methodology/">Methodology</a><a href="/terms/">Terms</a><a href="/privacy/">Privacy</a></p>
<p>Best cities by type: {''.join(f'<a href="/best-cities-for-{c.lower()}/">{c}</a>' for c in CODES)}</p>
<p>Best careers by type: {''.join(f'<a href="/best-careers-for-{c.lower()}/">{c}</a>' for c in CODES)}</p>
<p><a href="/mbti-meaning/">MBTI meaning</a><a href="/mbti-letters-meaning/">Letters meaning</a><a href="/mbti-chart/">MBTI chart</a><a href="/mbti-colors/">MBTI colors</a><a href="/mbti-wheel/">MBTI wheel</a><a href="/introvert-vs-extrovert-cities/">Introvert vs extrovert cities</a></p>
<p>From the blog: <a href="/blog/infj-santa-fe-trend/">INFJ Santa Fe</a><a href="/blog/entj-savannah-struggle/">ENTJ Savannah</a><a href="/blog/enfp-best-cities-to-live/">ENFP cities</a><a href="/blog/enfp-creative-jobs-live-music-cities/">ENFP creative jobs</a><a href="/blog/esfj-warm-communities-best-cities/">ESFJ communities</a><a href="/blog/entp-startup-debate-cities/">ENTP startup cities</a></p>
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
best_city_links=" · ".join(f'<a href="/best-cities-for-{c.lower()}/">Best cities for {c}</a>' for c in CODES)
home_hero=f"""
<section class="pagehero"><div class="inner">
<span class="eyebrow">URBAN DNA ANALYSIS</span>
<h1>Which US City<br><em>Fits You Best?</em></h1>
<p class="sub">Discover the US city that perfectly aligns with your personality. Our algorithm pairs your MBTI traits with the unique energy of 50 major metropolitan hubs.</p>
<div class="herocta">
<a class="btn-city" href="/quiz/">TAKE THE FREE 2-MINUTE TEST \u2192</a>
<a class="btn-ghost" href="/mbti-test/">FREE MBTI TEST \u00b7 60 QUESTIONS</a>
</div>
<p class="heronote">Free to take, no card needed. Your #3 city is free \u2014 see what the full report costs to unlock #1 and #2.</p>
</div></section>
"""
HOME_FAQ=[
("What is an MBTI city match?",
 "An MBTI city match pairs your personality preferences with the everyday culture of a city: how social it feels, how much novelty it offers, how decisions get made and how fast life moves. On MBTI City, 50 US cities are indexed across those four dimensions and ranked against your quiz answers, so the result is a shortlist of places whose rhythm suits you rather than fights you."),
("How accurate is the best city for your MBTI result?",
 "Treat it as a well-informed starting point, not a verdict. The ranking reflects how strongly you lean on each dimension, which is more useful than four letters alone, but it cannot know your budget, your job, your family ties or your tolerance for winter. Use the match to decide where to research and visit first, then let real-world constraints have the final vote."),
("Is the MBTI city match quiz free?",
 "Yes. The quiz is free, needs no account and no card, and your #3 matched city with its overview is shown free. The optional full report costs $9.99 one-time, with no subscription and no auto-renewal, and unlocks your #1 and #2 cities in full, neighborhood picks and the step-by-step relocation plan."),
("Do I need to know my type before taking the city quiz?",
 "No. The city quiz measures your preferences directly through its own questions. If you do not know your four letters, or you sit near the middle on a dimension, take the free 60-question MBTI test first: the dimension percentages it reports explain why two people with the same type can still receive different city rankings."),
("Can couples or friends use an MBTI city match together?",
 "Yes, and it is often more revealing than matching alone. Take the quiz separately, compare your top cities, and look for overlap: a shared city usually means your social batteries and preferred pace already agree. Where your lists diverge, the gap tells you exactly what a compromise city must provide, such as lively weekends with a quiet neighborhood to come home to."),
("Which city is best for introverts or extroverts?",
 "There is no single best city for your MBTI letter alone, because introversion is only one of four dimensions. An INTJ and an ISFJ are both introverts who need almost opposite places, just as an ENFP and an ESTJ are both extroverts with different fuel. Start with our most introverted cities and best cities for extroverts guides, then let the quiz weight your other three letters."),
]
home=f"""
<div class="feats">
<div><h3><span>\u2726</span> MBTI Powered</h3><p>Our MBTI city match uses Myers-Briggs-style preferences to analyze how you recharge, gather information, decide and organize your days. Whether you&rsquo;re an INTJ seeking intellectual hubs or an ENFP looking for creative energy, the ranking follows your wiring, not a generic popularity list.</p></div>
<div><h3><span>\u27a4</span> 50 US Cities</h3><p>From the fast-paced streets of New York City to the artistic sanctuary of Santa Fe, we&rsquo;ve indexed 50 major US metropolitan areas across 4 psychological dimensions, so every MBTI city match is grounded in how a place actually feels to live in.</p></div>
<div><h3><span>\u2756</span> Relocation Roadmap</h3><p>Don&rsquo;t just find a city; find a new life. The full report goes deeper: neighborhoods, job market and social scene for each matched city.</p></div>
</div>

<h2>What Is an MBTI City Match — and Why Does Place Fit Matter?</h2>
<p class="lede">Most &ldquo;best places to live&rdquo; lists rank the same handful of cities for everyone, as if a quiet systems thinker and a festival-chasing social spark wanted the same Tuesday. An MBTI city match starts from the opposite assumption: a city is not good or bad in the abstract, it is good or bad <em>for someone</em>. The best city for your MBTI type is the place where ordinary life stops taxing the resources you run on — attention, social energy, novelty, order — and starts returning them.</p>
<p>Think about the friction you already know. If you are a strong introvert in a city built around constant networking, every workday ends with a social overdraft, and your weekends become recovery instead of living. If you are a strong extrovert in a sleepy town, the problem is not peace, it is understimulation: too few people, too little happening, too slow a feedback loop for your ideas. Neither city is broken. The match is. That is the gap an MBTI city match is designed to close: it compares your preferences with the lived culture of 50 US cities and ranks the places where your default settings feel normal instead of eccentric.</p>
<p>This is a lens for self-discovery, not a scientific verdict or the official MBTI&reg; assessment, and it should never outrank rent, work, family or health. Used honestly, though, it explains something people feel but struggle to name: why one city makes you more yourself within a month, while another, equally &ldquo;nice&rdquo; on paper, quietly drains you for years. If you already know your type, start with the <a href="/mbti-types/">16 type guides</a> and the city shortlists below. If you do not, the free <a href="/mbti-test/">60-question test</a> takes about five minutes, and the <a href="/quiz/">city quiz</a> itself needs no type at all.</p>

<h2>How the Best City for Your MBTI Type Is Calculated</h2>
<p>Every city in our index carries scores from 0 to 10 on the same four dimensions that define the 16 types: extroversion, intuition, thinking and judging. Your quiz answers place you on those dimensions too — not just which side you fall on, but how strongly. That strength matters. A mild introvert can thrive in a moderately social city with a quiet home base, while a strong introvert needs the whole environment to lower the social tax. The MBTI city match ranking therefore compares profiles, not labels, which is why two INFJs with different dimension strengths can receive different top cities. Our <a href="/methodology/">methodology page</a> explains the approach in more detail.</p>
<h3>Extroversion vs introversion: your social battery</h3>
<p>This dimension asks where energy comes from. Extroverted cities offer density, drop-in social life, busy third places and a calendar that fills itself; introverted cities protect deep focus with bookish caf&eacute;s, trail access, smaller scenes and neighborhoods where nobody performs friendliness at the grocery store. Browse the extremes in our guides to the <a href="/most-introverted-cities-usa/">most introverted cities in the USA</a> and the <a href="/best-cities-for-extroverts/">best cities for extroverts</a>, or read <a href="/introvert-vs-extrovert-cities/">introvert vs extrovert cities</a> if you are choosing with a partner wired the opposite way.</p>
<h3>Intuition vs sensing: novelty or solid ground?</h3>
<p>Intuitive types want possibility: startups, universities, arts scenes, strange conversations and a future being invented nearby. Sensing types want a city that works beautifully in the present tense — good food, reliable services, nature you can touch, traditions worth joining and pleasures that do not require a theory. An MBTI city match that ignores this axis sends dreamers to practical towns that bore them and pragmatists to idea capitals that exhaust them.</p>
<h3>Thinking vs feeling: how the city decides</h3>
<p>Some cities run on competence and candor, where direct feedback is respect and ambition is the local language. Others run on warmth and belonging, where community, hospitality and being known by name carry the day. Thinkers often relax where logic wins arguments; feelers often bloom where harmony is protected. Neither culture is kinder in every way — each simply rewards a different kind of person.</p>
<h3>Judging vs perceiving: pace, plans and open doors</h3>
<p>Judging-leaning cities feel orderly: predictable transit, planned seasons, services that run on time and a shared respect for the calendar. Perceiving-leaning cities keep options open: late nights, spontaneous plans, scenes that reinvent themselves and permission to decide at the last minute. The best city for your MBTI type gets this tempo right, because pace is the one trait you feel every single day, in traffic, at work and in how friendships actually form.</p>

<h2>The Best City for Your MBTI Depends on Your Temperament</h2>
<p>The 16 types cluster into four temperaments, and each temperament asks a city for something different. Use these sketches to sense-check your result, then open your type&rsquo;s shortlist — every guide ranks its top five cities from the same 50-city index behind the quiz.</p>
<h3>Analysts (INTJ, INTP, ENTJ, ENTP): competence density</h3>
<p>Analysts move for the system: libraries, employers, research corridors and conversations that go somewhere. INTJs lean toward places like Denver or Chicago&rsquo;s quieter neighborhoods, INTPs toward quirky, affordable Portland or Pittsburgh, ENTJs toward high-velocity New York, Chicago or Dallas, and ENTPs toward cities that never sit still, such as Los Angeles, Miami or Austin. An MBTI city match for an Analyst that offers only nightlife and networking will feel like a subscription they never use.</p>
<h3>Diplomats (INFJ, INFP, ENFJ, ENFP): meaning and connection</h3>
<p>Diplomats need a city with a soul and a way to contribute. INFJs gravitate to Santa Fe, Asheville or Portland; INFPs to gentle, artsy Asheville, Tucson or New Orleans&rsquo; quieter corners; ENFJs to warm, connected Nashville, Charlotte or San Diego; ENFPs to sunny, social, creative Los Angeles, Austin or Miami. For Diplomats, the right MBTI city match is measured in belonging and purpose as much as opportunity.</p>
<h3>Sentinels (ISTJ, ISFJ, ESTJ, ESFJ): order, roots and community</h3>
<p>Sentinels build lives that last, and they want a city that rewards that: affordable housing, strong neighborhoods, schools and institutions that work. ISTJs fit orderly Columbus, Kansas City or Raleigh; ISFJs friendly, rooted Minneapolis, Pittsburgh or Richmond; ESTJs structured, opportunity-rich Dallas, Charlotte or Indianapolis; ESFJs sociable, family-friendly Nashville, Atlanta or Phoenix suburbs.</p>
<h3>Explorers (ISTP, ISFP, ESTP, ESFP): freedom you can touch</h3>
<p>Explorers judge a city by what you can do there this weekend. ISTPs want garages, trails and room to tinker — Denver, Boise or Salt Lake City. ISFPs want beauty and a laid-back pace — San Diego, Santa Fe or Honolulu. ESTPs want speed and opportunity — Miami, Las Vegas or Houston. ESFPs want warmth and an audience — Miami, Los Angeles or New Orleans.</p>
<p><strong>Best cities by type:</strong> {best_city_links}. Planning the actual move? Our <a href="/mbti-relocation-guide/">MBTI relocation guide</a> covers timing, budgets and the first 90 days, and our <a href="/2027-mbti-predictions/">2027 MBTI predictions</a> look at what the new year holds for each type.</p>

<h2>What an MBTI City Match Cannot Decide for You</h2>
<p>Honesty matters here, because a personality ranking is only one input into a real move. The best city for your MBTI type on paper can still be wrong if the rent eats your savings, your industry has no foothold there, the climate punishes you eight months a year, or everyone you love lives three time zones away. Price the whole life, not the rent: housing, a car or transit, taxes, healthcare and flights home. A city that forces you into work fighting your wiring — people-heavy work for a strong introvert, solitary processing for a strong extrovert — is more expensive than its housing market suggests.</p>
<p>Neighborhoods matter as much as city names, too. Almost every large metro contains both a loud core and a quiet edge, a planned suburb and a spontaneous arts district. That is why the full report goes below the city level into neighborhood picks, and why we recommend visiting your top match on ordinary weekdays, not just a festival weekend, before signing anything. Treat your MBTI city match as the shortlist that tells you where to look first — then let budgets, jobs and a real visit argue with it.</p>

<h2>MBTI Compatibility</h2><p class="lede">Pick two types and see your match score, strengths and friction points \u2014 or browse the full <a href="/compatibility/">compatibility chart</a>. Comparing types first also helps couples see whether one MBTI city match can serve you both.</p>
<form class="pick" onsubmit="location='/compatibility/'+document.getElementById('ca').value+'-'+document.getElementById('cb').value+'/';return false">
<select id="ca">{''.join(f'<option value="{c.lower()}">{c}</option>' for c in CODES)}</select>
<select id="cb">{''.join(f'<option value="{c.lower()}">{c}</option>' for c in CODES)}</select>
<button class="btn" type="submit">See match</button></form>
<h2>The 16 Personality Types</h2><p>Open your type guide for traits, love, careers and city vibe, then compare it with your MBTI city match result: where the guide and the ranking agree, you have probably found your shortlist.</p><div class="grid">{type_cards}</div>

<h2>Your Soul City: Free #3, Unlock #1 and #2</h2><p class="lede">Our original MBTI city match tool ranks all 50 cities against your answers. Your #3 city and its overview are free, with no account and no card. The paid report ($9.99 one-time, no subscription) unlocks your #1 and #2 cities in full, neighborhood picks and the step-by-step relocation plan — see <a href="/pricing/">pricing</a> for exactly what is free vs paid.</p>
<p>Why show #3 free instead of hiding everything? Because a match you cannot inspect is just a promise. Your free result lets you judge whether the reasoning feels like you before paying anything, and many people find that the #3 city alone sparks the right research. If it resonates, the report answers the natural next question — what beat it, and by how much — with the two strongest matches for your profile, where to live in each, and how to sequence the move. That is the honest shape of this MBTI city match: free to explore, paid only for depth.</p>
<p><a class="btn-city" href="/quiz/">Find my city</a></p>

<h2>How to Use Your MBTI City Match Result</h2>
<p>Start by reading your free #3 city like a hypothesis, not a horoscope. Which answers drove it — your social battery, your appetite for novelty, your preferred pace? If the city surprises you, that surprise is information: it often points at a preference you have been overriding where you live now. Next, compare it with your type&rsquo;s shortlist above and with the <a href="/mbti-relocation-guide/">relocation guide</a>, then cost out two or three finalists properly. Visit on weekdays, ride the transit, work from a caf&eacute; in the neighborhood you could actually afford, and notice whether your energy rises or leaks.</p>
<p>Timing helps as well. A new year is when people re-audit where they live, so our <a href="/2027-mbti-predictions/">2027 MBTI predictions</a> pair each type&rsquo;s outlook with the kind of move that suits it, and the <a href="/best-careers-for-intj/">best careers by type</a> guides help you check whether your work travels. However you sequence it, keep the order straight: personality suggests, research verifies, and your budget and your people decide. The best city for your MBTI type is the one that still looks right after all three have spoken.</p>

<h2>MBTI City Match FAQ</h2>
{citypages.faq_html(HOME_FAQ)}

<h2>Learn the language</h2><p><a href="/quiz/">MBTI city match quiz</a> \u00b7 <a href="/mbti-letters-meaning/">What the 4 letters mean</a> \u00b7 <a href="/mbti-meaning/">MBTI meaning</a> \u00b7 <a href="/mbti-chart/">MBTI chart</a> \u00b7 <a href="/mbti-colors/">MBTI colors</a> \u00b7 <a href="/mbti-wheel/">MBTI wheel</a> \u00b7 <a href="/mbti-characters/">MBTI characters</a> \u00b7 <a href="/mbti-compatibility-chart/">Compatibility chart</a> \u00b7 <a href="/mbti-compatibility-test/">Compatibility test</a> \u00b7 <a href="/best-careers-for-intj/">Best careers by type</a> \u00b7 <a href="/best-cities-for-intj/">Best cities by type</a> \u00b7 <a href="/most-introverted-cities-usa/">Most introverted cities</a> \u00b7 <a href="/best-cities-for-extroverts/">Best cities for extroverts</a> \u00b7 <a href="/mbti-relocation-guide/">Relocation guide</a> \u00b7 <a href="/2027-mbti-predictions/">2027 MBTI predictions</a></p>
"""
page("/","MBTI Test Free — 16 Types, Compatibility & Your Soul City | MBTI City",
 "Free 60-question MBTI-style personality test with identity card and shareable poster. Explore all 16 types, compatibility chart and your perfect US city match.",home,extra=citypages.faq_schema(HOME_FAQ),hero=home_hero)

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
 const fb=i===0?'Answer honestly \u2014 first instinct is usually right.':i===15?'Quarter done \u2014 your pattern is emerging.':i===30?'Halfway \u2014 keep going, no wrong answers.':i===45?'Three quarters \u2014 almost there.':i===59?'Last one \u2014 your result is next.':'';
 document.getElementById('count').textContent='Question '+(i+1)+' of '+Q.length+(fb?' \u00b7 '+fb:'');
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
  <a class="btn2" href="${{'/mbti/'+type.toLowerCase()+'/'}}">Read your full type guide</a>
  <a class="btn2" href="/compatibility/">Check compatibility</a>
  <a class="btn2" href="/quiz/">Find your soul city</a></p>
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
<p><a class="btn" href="/mbti-test/">Take the free test</a> <a class="btn2" href="/quiz/">Find your soul city</a></p>
<h2>{code} strengths</h2><ul>{''.join(f'<li>{s}</li>' for s in strengths)}</ul>
<h2>{code} growth edge</h2><p>{growth}</p>
<h2>{code} in love</h2><p>{love}</p>
<h2>{code} friendship</h2><p>{friend}</p>
<h2>{code} careers</h2><ul>{''.join(f'<li>{c}</li>' for c in careers)}</ul>
<h2>{code} soul city vibe</h2><p>{city} See the <a href="/best-cities-for-{code.lower()}/">best cities for {code}</a>, or take the <a href="/quiz/">city match quiz</a> to see your #3 city free and unlock your #1 and #2 matches.</p>
<h2>{code} character archetypes</h2><p>{', '.join(chars)}. See the full <a href="/mbti-characters/{code.lower()}/">{code} characters</a> page.</p>
<h2>Best {code} compatibility matches</h2><div class="grid">
{''.join(f'<div class="card"><h3><a href="/compatibility/{code.lower()}-{c.lower()}/">{code} + {c}</a></h3><p class="score" style="color:{color}">{compat_score(code,c)}%</p><p class="small">{verdict(compat_score(code,c))}</p></div>' for c in best)}
</div><p><a href="/compatibility/">See the full compatibility chart →</a> · <a href="/mbti-types/">All 16 types</a></p>
"""
    page(f"/mbti/{code.lower()}/",f"{code} Personality Type — Traits & Compatibility",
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
ENTP_CHAR_BODY = """
<p class="lede"><b>ENTP characters</b> are fiction&rsquo;s quick-witted debaters: they talk their way into trouble, invent a better exit, and make arguing look like a sport. To see whether you share that wiring, <a href="/mbti-test/"><b>take the free MBTI test and compare your own personality type</b></a> &mdash; 60 questions, an instant result and no sign-up.</p>
<div class="card" style="border-top:6px solid #8a5cf6">
<p class="small" style="margin-top:0">Tool &middot; Free MBTI test</p>
<h3 style="margin-top:4px">Compare yourself with the ENTPs on this page</h3>
<p>Answer 60 honest statements, get your four-letter type and dimension percentages, then come back and see which ENTP habits you recognize in yourself.</p>
<p><a class="btn" href="/mbti-test/">Take the free MBTI test</a> <a class="btn2" href="/mbti/entp/">ENTP type guide</a></p>
</div>

<h2>Worked example: from answers to a checked ENTP result</h2>
<p>Here is one realistic run through the test. The input is a set of selected options; the checked output is the type and percentages the page actually shows. You can change any option and recompute with the same rules.</p>
<div class="chartwrap"><table>
<tr><th>Sample statement</th><th>Selected option</th><th>Points</th></tr>
<tr><td style="text-align:left">&ldquo;You think best while bouncing ideas off others.&rdquo; (E)</td><td>Agree</td><td>+2</td></tr>
<tr><td style="text-align:left">&ldquo;You prefer inventing a new way over following instructions.&rdquo; (N)</td><td>Strongly agree</td><td>+3</td></tr>
<tr><td style="text-align:left">&ldquo;You make decisions by considering how people will feel.&rdquo; (F)</td><td>Disagree</td><td>-2</td></tr>
<tr><td style="text-align:left">&ldquo;You like having a plan and sticking to it.&rdquo; (J)</td><td>Slightly disagree</td><td>-1</td></tr>
</table></div>
<p>Those four answers are only a sample. Across all 60 questions, each preference pair has 15 statements scored from -3 (strongly disagree) to +3 (strongly agree). The full tallies behind this result were:</p>
<div class="chartwrap"><table>
<tr><th>Scale</th><th>How the 15 answers were distributed</th><th>Sum</th><th>Shown</th><th>Letter</th></tr>
<tr><td>E / I</td><td style="text-align:left">1 strongly agree, 7 agree, 1 slightly agree, 4 neutral, 1 slightly disagree, 1 disagree</td><td>+15</td><td>Extraversion 67% / Introversion 33%</td><td>E</td></tr>
<tr><td>N / S</td><td style="text-align:left">4 strongly agree, 5 agree, 2 slightly agree, 2 neutral, 1 slightly disagree, 1 disagree</td><td>+21</td><td>Intuition 73% / Sensing 27%</td><td>N</td></tr>
<tr><td>F / T</td><td style="text-align:left">1 agree, 1 slightly agree, 4 neutral, 3 slightly disagree, 6 disagree</td><td>-12</td><td>Feeling 37% / Thinking 63%</td><td>T</td></tr>
<tr><td>J / P</td><td style="text-align:left">1 agree, 1 slightly agree, 2 neutral, 3 slightly disagree, 6 disagree, 2 strongly disagree</td><td>-18</td><td>Judging 30% / Perceiving 70%</td><td>P</td></tr>
</table></div>
<p><b>Checked output:</b> <b>ENTP &mdash; The Sparkling Debater</b>, with Extraversion 67%, Intuition 73%, Thinking 63% and Perceiving 70%.</p>
<h3>Why the selections produce that result</h3>
<p>The test adds the 15 answers on each scale. A positive sum goes to E, N, F or J; a sum of zero also goes to that side because the rule is &ldquo;zero or above.&rdquo; The percentage is <b>50 + (sum / 45) &times; 50</b>, rounded: 15/45 becomes +16.7 points (67%), 21/45 becomes +23.3 (73%), -12/45 becomes -13.3 (37% Feeling, so Thinking 63%) and -18/45 becomes -20 (30% Judging, so Perceiving 70%). Those four letters make ENTP.</p>
<h3>Likely mistakes to fix</h3>
<ul>
<li><b>Answering as a character instead of as yourself.</b> The statements ask about your real habits; picking what &ldquo;a clever ENTP would say&rdquo; gives you a costume, not a type.</li>
<li><b>Treating neutral as no signal.</b> Neutral adds 0, but 15 neutral answers still produce a type: all sums at zero give <b>ENFJ at 50%</b> because the test counts zero as E, N, F and J. Read the percentages, not just the letters.</li>
<li><b>Reading the bar backwards.</b> &ldquo;Feeling 37%&rdquo; means Thinking is 63%; it does not mean you are 37% Thinking.</li>
<li><b>Expecting one answer to decide everything.</b> One step changes a scale sum by 1 point, about 1.1 percentage points; a maximum answer changes it by 3.3 points. Close scores mean you flex between both sides, so read both type guides.</li>
<li><b>Forcing the label.</b> If your result is INTJ or INTP, that is still useful information: the ENTP characters below may show your growth edge rather than your default setting.</li>
</ul>

<p class="small"><b>ENTP archetypes:</b> The trickster mentor &middot; The court jester with a plan &middot; The startup founder in every movie.</p>

<h2>Famous ENTP Characters: Examples from Anime and Film</h2>
<p>The <b>entp anime characters</b> people argue about most are usually improvisers with a rule-breaking streak. Gojo Satoru (<i>Jujutsu Kaisen</i>) plays the bored strongest teacher who teases his students and treats combat like a puzzle; Karma Akabane (<i>Assassination Classroom</i>) is a gleeful strategist who tests every authority figure; Edward Elric (<i>Fullmetal Alchemist</i>) argues his way through alchemy, bureaucracy and grief; Hisoka (<i>Hunter x Hunter</i>) is a chaotic duelist who changes plans mid-fight; Kuroo Tetsurou (<i>Haikyuu!!</i>) baits opponents with talk before beating them with a clever read; Joseph Joestar (<i>JoJo&rsquo;s Bizarre Adventure</i>) wins by bluffing, tricking and announcing his next line. In live-action film and television, <b>fictional ENTP characters</b> include Tony Stark (Marvel), Loki, Deadpool, Saul Goodman (<i>Better Call Saul</i>), Rick Sanchez (<i>Rick and Morty</i>) and Sokka (<i>Avatar: The Last Airbender</i>). Whether you search for <b>fictional ENTP characters</b> or <b>ENTP fictional characters</b>, the list is the same: they treat rules as suggestions, enjoy sparring, and talk while they think. These are fan typings, not official labels &mdash; characters are written by teams, so expect debate.</p>

<h2>How to Spot an ENTP Character (Beyond Being Smart)</h2>
<p>Intelligence is not the tell. INTJs, INTPs, ISTPs and ENTJs are all written as smart, and only one of them is an ENTP. Watch for four behaviours instead. First, under pressure the ENTP <b>opens options</b>: when a plan fails, they propose three alternatives before anyone finishes panicking &mdash; think Gojo Satoru switching tactics mid-fight or Sokka turning a failed plan into a new joke-and-strategy. Second, they <b>test logic out loud</b>: they take the opposite side of an argument to see whether it holds, then drop it without embarrassment. Third, they use <b>charm and audience-reading</b>: they adjust the joke, the provocation or the story to the room, which is why they can seem warm and slippery at once. Fourth, they <b>neglect follow-through</b>: the brilliant plan is announced, half-built, and replaced by a newer idea. A quick scene test: challenge the character. An ENTJ defends a decision, an INTP retreats to think, and an ENTP changes the frame and asks &ldquo;what if we did the opposite?&rdquo;</p>
<p>Spot an ENTP by their quote energy: <i>&ldquo;I am not arguing. I am stress-testing your opinion.&rdquo;</i></p>

<h2>ENTP vs ENTJ and INTP Characters: What&rsquo;s the Difference?</h2>
<p>All three types think in systems, but their first move differs. An <b>ENTP</b> leads with extraverted intuition (Ne): ideas are generated outward, debated, and kept open; thinking (Ti) checks them; feeling (Fe) works the room. That is why ENTPs can seem like performers who have not decided yet. An <b>ENTJ</b> leads with extraverted thinking (Te): they close options, set a direction and expect execution. Tywin Lannister (<i>Game of Thrones</i>), Miranda Priestly (<i>The Devil Wears Prada</i>), Frank Underwood (<i>House of Cards</i>) and Harvey Specter (<i>Suits</i>) are commonly typed ENTJ &mdash; they command rather than brainstorm. An <b>INTP</b> leads with introverted thinking (Ti): the analysis happens privately, with less need for an audience. L (<i>Death Note</i>), Shikamaru Nara (<i>Naruto</i>), Bruce Banner (Marvel) and Abed Nadir (<i>Community</i>) are frequent INTP examples. The shorthand: the ENTJ decides, the INTP keeps thinking, the ENTP says the idea out loud and sees who salutes.</p>

<h2>Common Growth Arcs for ENTP Characters</h2>
<p>Writers rarely let an ENTP stay a talking head for a whole story. The most common arcs are: <b>trickster to mentor</b>, where the character stops winning arguments and starts building people &mdash; Tony Stark&rsquo;s shift from showman inventor to teacher, or Gojo&rsquo;s decision to raise strong students; <b>learning to finish</b>, where the idea machine accepts boring follow-through, as Edward Elric does when he keeps paying for his mistakes; <b>charm to care</b>, where manipulation turns into genuine loyalty, a line Loki and Saul Goodman walk in very different directions; and the <b>cautionary arc</b>, where the ENTP never grows and the cleverness curdles, which is the risk in Rick Sanchez&rsquo;s story. Sokka&rsquo;s arc from comic relief to strategist is a gentler version of the same lesson. The real-life parallel is the ENTP growth edge on our <a href="/mbti/entp/">ENTP guide</a>: commitment is not a cage, and following one idea past the exciting part is the skill that turns potential into a finished result.</p>

<h2>FAQ: Is This Character an ENTP?</h2>
<p>Use three questions, not a vibe check. <b>1.</b> Does the character generate options under pressure, or defend one answer? <b>2.</b> Do they perform their thinking for an audience &mdash; joking, provoking, narrating their own cleverness? <b>3.</b> Do they forget details and follow-through until someone else catches it? Quick verdicts: <b>Loki</b> is ENTP-leaning (improviser, charmer, identity-shifter), <b>Gojo Satoru</b> is ENTP-leaning (playful, teasing, teaching), and <b>Sokka</b> is ENTP-leaning (ideas, jokes, leadership). <b>Hermione Granger</b> is not: she is prepared, rule-respecting and detail-first (ISTJ or ESTJ-leaning). <b>Batman</b> is not: the long plan and solitary control read INTJ. One scene proves nothing; look for the pattern across the story. For the full set of archetypes, see <a href="/mbti-characters/">all MBTI characters</a>.</p>

<p><a class="btn" href="/mbti-test/">Which type are you?</a> <a class="btn2" href="/mbti/entp/">ENTP full guide</a> <a class="btn2" href="/mbti-characters/">All characters</a></p>
"""
page("/mbti-characters/","MBTI Characters — Fictional Archetypes for All 16 Types",
 "MBTI characters by type: the archetypes, anime and story roles each of the 16 personality types plays, from INTJ masterminds to ESFP stars.",
 "<p class='lede'>Every story needs all sixteen. Find the archetypes your type plays in anime, film and fiction.</p><div class='grid'>"
 + "".join(f'<div class="card"><span class="badge" style="color:{t[3]};border-color:{t[3]}">{t[2]}</span><h3><a href="/mbti-characters/{t[0].lower()}/">{t[0]} characters</a></h3><p class="small">{", ".join(t[12])}</p></div>' for t in TYPES)+"</div>",
 hero=("Characters","Every Story Needs <em>All Sixteen</em>","The archetypes each type plays in anime, film and fiction \u2014 from mastermind strategists to born show-stoppers."))
for t in TYPES:
    if t[0]=="ENTP":
        page(f"/mbti-characters/{t[0].lower()}/",f"{t[0]} Characters — Anime & Fiction Archetypes",
         f"{t[0]} characters and archetypes: {', '.join(t[12])}. Why {t[0]}s play these roles and how to spot one.",
         ENTP_CHAR_BODY,
         hero=(t[2]+" · Characters",f"{t[0]} <em>Characters</em>",", ".join(t[12])+" — the roles storytellers hand to "+t[0]+"s."))
        continue
    page(f"/mbti-characters/{t[0].lower()}/",f"{t[0]} Characters — Anime & Fiction Archetypes",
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

# ---------- NEW LOW-KD PAGES (2026-12-26) ----------
# /mbti-compatibility-chart/ hub (mbti compatibility chart 2900/mo KD13)
best_pairs=sorted([(compat_score(a,b),a,b) for a in CODES for b in CODES if a<b],reverse=True)[:8]
page("/mbti-compatibility-chart/","MBTI Compatibility Chart — All 16×16 Match Scores & Best Pairs",
 "The full MBTI compatibility chart: every pair of the 16 types scored in one 16x16 matrix, plus the best matches, golden pairs and how to read your score.",
 f"""<p class="lede">One chart, all 256 combinations. Find your row, find their column, click the score for the full love, friendship and work breakdown.</p>
<form class="pick" onsubmit="location='/compatibility/'+document.getElementById('ca').value+'-'+document.getElementById('cb').value+'/';return false">
<select id="ca">{''.join(f'<option value="{c.lower()}">{c}</option>' for c in CODES)}</select>
<select id="cb">{''.join(f'<option value="{c.lower()}">{c}</option>' for c in CODES)}</select>
<button class="btn" type="submit">See our match</button>
<a class="btn2" href="/mbti-test/">Don't know your type? Free test</a></form>
{chart}
<h2>How to read this compatibility chart</h2>
<p>Scores run from the low 50s to the mid 90s and weigh four things: shared worldview (N/S — do you take in information the same way?), thinking–feeling balance (does one bring logic while the other brings heart?), energy balance (E/I — how you recharge), and lifestyle sync (J/P — how you organize daily life). <b>88+</b> is a golden pair, <b>80–87</b> a strong match, <b>72–79</b> good chemistry, <b>64–71</b> a growth pair, and below that an opposites-attract pairing that works when both people translate for each other.</p>
<p>A lower score is not a breakup verdict. It marks where two types must explain themselves instead of assuming. Plenty of long, happy couples sit in the 60s — they just communicate on purpose. And a 90+ pair can still fail if neither person does the work. Use the chart to find your friction points early, then read your pair page for exactly where they show up.</p>
<h2>Best MBTI compatibility matches on the chart</h2><div class="grid">
{''.join(f'<div class="card"><h3><a href="/compatibility/{a.lower()}-{b.lower()}/">{a} + {b}</a></h3><p class="score">{s}%</p><p class="small">{verdict(s)} — {BY[a][1]} meets {BY[b][1]}</p></div>' for s,a,b in best_pairs)}
</div>
<h2>Compatibility by family</h2>
<p><b>Analysts (NT)</b> — INTJ, INTP, ENTJ, ENTP — pair most easily with Diplomats who share their intuition but soften the delivery. <b>Diplomats (NF)</b> — INFJ, INFP, ENFJ, ENFP — click with anyone who takes feelings and meaning seriously. <b>Sentinels (SJ)</b> — ISTJ, ISFJ, ESTJ, ESFJ — build the steadiest long-term matches with each other and with Explorers who respect their structure. <b>Explorers (SP)</b> — ISTP, ISFP, ESTP, ESFP — thrive with partners who join the adventure instead of scheduling it away.</p>
<p><a class="btn" href="/mbti-compatibility-test/">Try the compatibility test</a> <a class="btn2" href="/compatibility/">Compatibility hub</a> <a class="btn2" href="/mbti-types/">All 16 types</a></p>
<p class="small">More tools: <a href="/mbti-chart/">MBTI chart</a> · <a href="/mbti-wheel/">MBTI wheel</a> · <a href="/mbti-colors/">MBTI colors</a> · <a href="/mbti-characters/">MBTI characters</a> · <a href="/quiz/">City match</a></p>""",
 hero=("Compatibility Chart \u00b7 16\u00d716","MBTI Compatibility <em>Chart</em>","Every pair of the 16 types, scored in one matrix. Click any cell for love, friendship and work \u2014 free, no sign-up."))

# /mbti-compatibility-test/ landing (mbti compatibility test 140/mo KD14)
page("/mbti-compatibility-test/","MBTI Compatibility Test — Check Your Match Score Free",
 "Free MBTI compatibility test and calculator: pick two types, get your match score instantly, then read the full love, friendship and work breakdown.",
 f"""<p class="lede">Pick your type and theirs. Your match score appears instantly \u2014 then open the full breakdown for love, friendship and work.</p>
<div class="card" style="text-align:center">
<form class="pick" style="justify-content:center" onsubmit="return calcMatch()">
<select id="ta">{''.join(f'<option value="{c}">{c} — {BY[c][1]}</option>' for c in CODES)}</select>
<span style="font-size:24px;font-weight:800">+</span>
<select id="tb">{''.join(f'<option value="{c}">{c} — {BY[c][1]}</option>' for c in CODES)}</select>
<button class="btn" type="submit">Calculate match</button></form>
<div id="mres"></div></div>
<script>
function compatScore(a,b){{let s=62;if(a[1]===b[1])s+=10;if(a[2]!==b[2])s+=6;if(a[0]!==b[0])s+=5;if(a[3]===b[3])s+=5;if(a===b)s=78;return Math.max(52,Math.min(96,s));}}
function verdict(s){{return s>=88?'Golden pair':s>=80?'Strong match':s>=72?'Good chemistry':s>=64?'Growth pair':'Opposites attract — with effort';}}
function calcMatch(){{const a=document.getElementById('ta').value,b=document.getElementById('tb').value,s=compatScore(a,b);
document.getElementById('mres').innerHTML='<div class="score">'+s+'%</div><p><b>'+a+' + '+b+' — '+verdict(s)+'</b></p><div class="bar"><i style="width:'+s+'%"></i></div><p style="margin-top:20px"><a class="btn" href="/compatibility/'+a.toLowerCase()+'-'+b.toLowerCase()+'/">Read the full '+a+' + '+b+' breakdown</a></p>';return false;}}
</script>
<h2>How this compatibility calculator works</h2>
<p>The score weighs the four preference pairs: shared worldview (N/S), thinking–feeling balance (T/F), energy balance (E/I) and lifestyle sync (J/P). Pairs who see the world the same way start ahead; pairs who decide differently balance each other; matched energy and lifestyle keep daily friction low. It is the same scoring behind our <a href="/mbti-compatibility-chart/">full 16×16 compatibility chart</a>, so your result here matches every pair page on the site.</p>
<h2>Don't know one of the types?</h2>
<p>Take the <a href="/mbti-test/">free 60-question MBTI test</a> first \u2014 five minutes, instant result, shareable identity card. Send the link to your partner or friend, compare letters, then come back and run the calculator. Guessing types from vibes is fun; testing is better.</p>
<h2>What a good score does and doesn't mean</h2>
<p>A high score means low translation cost: you probably want similar weekends, similar conversations and similar futures. A lower score means more translation, not less love \u2014 it tells you exactly which preference pair will need explicit communication. Read your pair page's friction section before you judge the number.</p>
<p><a class="btn-city" href="/mbti-test/">Take the free test</a> <a class="btn2" href="/mbti-compatibility-chart/">Full chart</a> <a class="btn2" href="/quiz/">Find your soul city</a></p>
<p class="small">More: <a href="/compatibility/">Compatibility hub</a> · <a href="/mbti-types/">16 types</a> · <a href="/mbti-letters-meaning/">Letters meaning</a> · <a href="/pricing/">Pricing</a></p>""",
 hero=("Compatibility Test \u00b7 Free Calculator","MBTI Compatibility <em>Test</em>","Two types in, one match score out \u2014 instantly, free. Then read exactly where you click and where you clash."))

# ---------- CAREERS PAGES (intj careers 1900/mo KD29 cluster) ----------
CAREER_EXTRA={
"Analysts":["Product manager","University researcher","Technical writer"],
"Diplomats":["Life coach","Content creator","Human resources partner"],
"Sentinels":["Quality assurance lead","Banking / finance specialist","School administrator"],
"Explorers":["Real estate agent","Fitness coach","Field technician"],
}
CAREER_DETAIL={
"INTJ":("autonomy, deep-focus time and a hard problem worth solving; micromanagement and performative meetings drain you fast",
 ["Cold-call sales","Repetitive data entry","Customer-service scripts","Open-plan chaos with no quiet room"],
 "Sell the system, not yourself: INTJs advance by showing the plan works, then letting results negotiate."),
"INTP":("flexible hours, interesting problems and permission to explore; rigid process for its own sake is your kryptonite",
 ["Strictly scripted roles","High-volume phone support","Rigid hierarchy with no debate","Purely repetitive assembly work"],
 "Ship the 80% version: INTP careers stall on unfinished brilliance, not on ability."),
"ENTJ":("a team to lead, targets to hit and room to restructure what is broken; being a cog in someone else's slow machine frustrates you",
 ["Solo repetitive work","Roles with no decision authority","Slow consensus-only cultures","Detail-only bookkeeping"],
 "Invest in listening tours before reorganizing: ENTJs who win loyalty early move twice as fast later."),
"ENTP":("variety, debate and new problems weekly; once a role becomes routine maintenance, your energy leaves before you do",
 ["Repetitive processing jobs","Strict rule-bound bureaucracy","Long solitary detail work","Roles with no audience or feedback"],
 "Pair with a finisher: ENTPs create the most value when someone else owns the last 10%."),
"INFJ":("meaningful work, one-on-one depth and a mission you believe in; cynical, purely transactional environments wear you down",
 ["High-pressure cold sales","Soulless call-center quotas","Cutthroat commission-only roles","Chaotic workplaces with no purpose"],
 "Protect recovery time like a meeting: INFJs burn out from caring, not from workload."),
"INFP":("creative freedom, values alignment and gentle pacing; work that violates your ethics will quietly break your motivation",
 ["Aggressive sales targets","Rigid corporate ladder politics","High-conflict negotiation roles","Soulless repetitive processing"],
 "Monetize the craft early: INFPs thrive when the art pays before perfectionism talks them out of it."),
"ENFJ":("people to develop, a team to rally and visible impact; isolated solo work with no human feedback starves you",
 ["Solitary data processing","Purely technical back-room roles","Cynical, low-trust cultures","Work with no one to mentor"],
 "Say no on purpose: ENFJ careers grow when helping everyone stops crowding out your own goals."),
"ENFP":("new people, new ideas and freedom to improvise; a fixed desk, fixed script and fixed routine is a slow leak",
 ["Repetitive admin processing","Strict compliance-only roles","Isolated night-shift work","Rigid, no-questions hierarchies"],
 "Build tiny systems around your spark: ENFPs who automate the boring parts keep the fun parts."),
"ISTJ":("clear expectations, proven methods and work that visibly matters; constant pivoting and vague goals frustrate you",
 ["Chaotic startup roles with no process","Improvisational sales","Roles judged on hype over accuracy","Constantly shifting priorities"],
 "Document your reliability: ISTJs get promoted when decision-makers can see the record, not just feel it."),
"ISFJ":("a stable team, people to care for and appreciation for detail; harsh, impersonal, high-turnover environments drain you",
 ["Aggressive commission sales","High-conflict collections work","Impersonal mass-processing roles","Cutthroat competitive floors"],
 "Ask before you are empty: ISFJs advance when they claim credit and boundaries early."),
"ESTJ":("clear authority, measurable results and a team that executes; indecision and endless consensus meetings test your patience",
 ["Vague, unstructured creative roles","Solo work with no team","Cultures that punish directness","Roles with no measurable output"],
 "Add a feelings check to the checklist: ESTJs who read the room keep the team they built."),
"ESFJ":("a warm team, community impact and appreciation; cold, isolated or thankless work quickly dims your energy",
 ["Solitary technical back-room work","Harsh commission-only sales","Impersonal data processing","High-conflict adversarial roles"],
 "Guard your calendar: ESFJ careers flourish when hosting everyone stops meaning neglecting yourself."),
"ISTP":("hands-on problems, autonomy and tools that work; endless meetings about work instead of work itself will bore you out",
 ["Scripted customer-service roles","Meeting-heavy middle management","Repetitive paperwork processing","Micromanaged assembly lines"],
 "Write it down once: ISTPs multiply their value when the fix becomes a guide others can reuse."),
"ISFP":("beauty, freedom and work you can feel; rigid, ugly, purely metric-driven environments quietly crush your motivation",
 ["High-pressure sales floors","Rigid bureaucratic processing","Harsh, critical management cultures","Repetitive cubicle data work"],
 "Price the craft like a professional: ISFPs grow when kindness stops discounting their work."),
"ESTP":("action, people and fast feedback; slow, solitary, theory-only work feels like being benched",
 ["Long solitary research roles","Repetitive back-office processing","Slow bureaucratic approval chains","Work with no visible scoreboard"],
 "Pause for the second move: ESTPs who check consequences once keep the wins they grab."),
"ESFP":("people, variety and applause; isolated, repetitive, no-audience work drains your famous energy fast",
 ["Solitary data entry","Rigid back-room processing","Night-shift isolation work","Heavily scripted, no-improv roles"],
 "Automate the boring 20%: ESFP careers last when systems catch what enthusiasm drops."),
}
for t in TYPES:
    code,nick,group,color,tag,desc,strengths,growth,love,friend,careers,city,chars,quote=t
    env,avoid,tip=CAREER_DETAIL[code]
    top=careers+CAREER_EXTRA[group]
    why={
     "Analysts":"rewards systems thinking and independent judgment",
     "Diplomats":"rewards empathy, meaning and people insight",
     "Sentinels":"rewards reliability, order and follow-through",
     "Explorers":"rewards action, adaptability and real-world skill",
    }[group]
    body=f"""
<p class="lede">The best careers for {code} ({nick}) are roles that use {', '.join(strengths[:2]).lower()} every day \u2014 and keep you far from work that fights your wiring. Here is the ranked list, why each fits, and the jobs {code}s should avoid.</p>
<p><a class="btn" href="/mbti-test/">Not sure you're {code}? Free test</a> <a class="btn2" href="/mbti/{code.lower()}/">{code} full guide</a></p>
<h2>Best careers for {code}: top {len(top)}</h2>
<div class="grid">{''.join(f'<div class="card"><span class="badge" style="color:{color};border-color:{color}">#{i+1}</span><h3>{c}</h3><p class="small">Fits {code} because it {why}, and lets {strengths[i%len(strengths)].lower()} show up in the work itself \u2014 not just in meetings about the work.</p></div>' for i,c in enumerate(top))}</div>
<h2>Why these careers fit {code}</h2>
<p>{desc} At work that means you do your best in environments with {env}. Roles on the list above share that shape: they pay for {strengths[0].lower()} and {strengths[1].lower()}, and they rarely punish you for how you naturally operate.</p>
<p>Your growth edge matters for career choice too: {growth} Pick roles where that edge is a stretch you can practice, not a daily requirement that exhausts you.</p>
<h2>Careers {code} should avoid</h2>
<ul>{''.join(f'<li><b>{a}</b> \u2014 fights your need for {env.split(";")[0]}.</li>' for a in avoid)}</ul>
<p>Plenty of {code}s survive these jobs; few thrive in them for long. If you are in one now, the exit is usually toward the same industry in a role with more of what the top list offers.</p>
<h2>{code} career tip</h2><p class="quote">{tip}</p>
<h2>Where should a {code} live for work?</h2><p>{city} See the <a href="/best-cities-for-{code.lower()}/">best cities for {code}</a>. Your #3 matched city is free in the <a href="/quiz/">city match quiz</a>; the $9.99 report unlocks your #1 and #2 cities with neighborhood picks and a relocation plan \u2014 see <a href="/pricing/">pricing</a>.</p>
<p><a class="btn-city" href="/quiz/">Find my soul city</a> <a class="btn2" href="/mbti-compatibility-chart/">Compatibility chart</a></p>
<h2>Best careers for other types</h2>
<p class="small">{' · '.join(f'<a href="/best-careers-for-{c.lower()}/">{c} careers</a>' for c in CODES if c!=code)}</p>
<p class="small">More {code}: <a href="/mbti/{code.lower()}/">type guide</a> · <a href="/mbti-characters/{code.lower()}/">characters</a> · <a href="/compatibility/">compatibility</a> · <a href="/mbti-types/">all 16 types</a></p>"""
    page(f"/best-careers-for-{code.lower()}/",f"Best Careers for {code} — Top Jobs & Careers to Avoid",
     f"Best careers for {code} ({nick}): top {len(top)} jobs that fit your strengths, why they work, careers {code} should avoid, and where to live for them.",body,
     hero=(group+" \u00b7 Careers",f"Best Careers for <em>{code}</em>",f"{nick}: top jobs that pay for {strengths[0].lower()} \u2014 and the careers to avoid."))


# ---------- 2027 MBTI PREDICTIONS (2027-01-01, rewritten 2027-01-01) ----------
# Body is a hand-written literal (four temperament storylines, one concrete
# scene + pitfall + tiny move per type) -- do not regenerate from a per-type
# template dict; the uniform skeleton was the AI-template problem.
PRED_FAQ = [
 ("Are these 2027 MBTI predictions accurate?",
  "No — and they are not meant to be. This page is entertainment and self-reflection, written from each type's well-known strengths and growth edges. Treat your paragraph as a useful prompt for the year, not a forecast. Your choices, circumstances and effort will matter far more than your four letters."),
 ("What is the best New Year's resolution for my MBTI type?",
  "The one designed for how you actually operate. Analysts usually need shipping deadlines and feedback, Diplomats need meaning plus a calendar, Sentinels need their own needs scheduled alongside their duties, and Explorers need intensity paired with maintenance. Each type section above gives one concrete move to start with."),
 ("Which MBTI type will have the best 2027?",
  "There is no winning type. Every type gets a version of the same year: an opportunity shaped like its strengths and a friction shaped like its blind spot. The types who tend to enjoy the year most are the ones who design their environment — work, people and place — instead of relying on January motivation."),
 ("I don't know my MBTI type. Where do I start?",
  "Take the free 60-question MBTI test on this site. It takes about five minutes, needs no sign-up, and gives you your type with dimension percentages. Then come back and read your 2027 paragraph with fresh eyes."),
 ("How does my city fit into my 2027 plans?",
  "Environment quietly shapes habits: social density, rent, climate and pace either feed your type or tax it daily. Our city match quiz ranks 50 US cities against your personality — your #3 matched city is free to see, and the $9.99 one-time report unlocks your #1 and #2 cities in full with neighborhood picks and a relocation plan."),
]
pred_body = '''
<p class="lede">You know the note. It lives in your phone, rewritten every December with slightly better handwriting: get fit, save real money, stop checking work at midnight, finally text people back like a functioning adult. By mid-February it is not a plan anymore. It is evidence. And somewhere around the third abandoned version, a quieter question shows up: <i>is it just my type? Am I built to keep doing this?</i></p>
<p>Short answer: no. Most resolutions fail not from lack of character but because they were designed for a stranger — someone who wakes up motivated, loves routine, never gets bored or overthinks, and apparently has no group chat. The goal was fine. The design ignored the operator. That is the idea these 2027 mbti predictions are built on.</p>
<p>So treat what follows as a mirror, not a horoscope. A prediction here is not fate, and your type is a preference, not an excuse. An ENFP can finish things. An ISTJ can change plans. An INFJ can say no without writing a three-paragraph apology first. It just costs each of you something different — and a goal that refuses to budget for that cost will keep billing you in shame. Read your type for the scene that feels uncomfortably familiar. That recognition is the useful part. Entertainment and self-reflection only; your choices will outvote your four letters every time.</p>
<p><a class="btn-city" href="/quiz/">Find my city for 2027 — #3 free</a> <a class="btn2" href="/mbti-test/">Not sure of your type? Free test</a></p>

<h2>Analysts in 2027: the year thinking has to leave the building</h2>
<p>INTJ, INTP, ENTJ, ENTP — nobody doubts the thinking. The friction is everything after it: the witness, the invoice, the meeting where a less elegant idea wins because its owner showed up with it. Your storyline is not "become less analytical." It is "let reality edit you earlier, while editing is cheap."</p>
<h3>INTJ — the meeting where your plan is invisible</h3>
<p>Picture March. Your manager asks for a status update and you feel that familiar irritation: the strategy is obvious, the sequence is already solved in your head, why is everyone acting like this is new information? Because, to them, it is. The pitfall is not arrogance, exactly — it is treating communication as a tax on work instead of part of the work, then quietly resenting people for not reading a document you never sent. This week, send the ugly one-pager. Not the deck. One page, Friday, with the decision you need at the top. If a quieter, competence-dense place would lower your daily friction, start with the <a href="/best-cities-for-intj/">best cities for INTJ</a>.</p>
<h3>INTP — forty-seven tabs and a domain renewal</h3>
<p>Your 2027 money leak probably will not look reckless. It will look educational: another course, another tool, another domain for the project that is <i>almost</i> ready to exist. Research feels like progress because, for you, it genuinely is the fun part — which is exactly how it becomes the hiding place. You do not need a five-year plan; you would not believe it anyway. Set a timer for 25 minutes and publish the half-finished note, demo, or explanation somewhere a stranger could find it. Then stop. Cheap rent and unstructured time protect your best thinking, so compare the <a href="/best-cities-for-intp/">best cities for INTP</a> before paying prestige prices for a smaller life.</p>
<h3>ENTJ — "you're managing me again"</h3>
<p>At work, 2027 rewards your drive. At home, someone you love may say the sentence that lands harder than any performance review: <i>I don't need a plan, I need you to listen.</i> The trap is efficiency as a love language — delegating a task, then redoing it at midnight because it was not done your way, and calling that standards. Try one small, almost insultingly simple move: in your next hard conversation, ask "do you want ideas or company?" and honor the answer for ten full minutes. You still belong where decisions move fast; see the <a href="/best-cities-for-entj/">best cities for ENTJ</a> for places that will push back at your speed.</p>
<h3>ENTP — a new city every Sunday night</h3>
<p>Lease renewal arrives and suddenly you are researching three cities, a podcast, and a business you could start by Thursday. None of these ideas are bad. That is the problem — bad ideas are easy to drop. Yours are good enough to keep stealing the finishing energy from the last one. Before you sign, buy, or announce anything, put the idea in a parking-lot note with a date 90 days out; if it still excites you then, it has earned a slot. Meanwhile, finish one boring invoice. Novelty-rich places feed you, but choose one with people who notice who ships: the <a href="/best-cities-for-entp/">best cities for ENTP</a>.</p>

<h2>Diplomats in 2027: meaning, but with a door that closes</h2>
<p>INFJ, INFP, ENFJ, ENFP — people will keep bringing you their worst days because you are good with worst days. The question is whether caring gets a schedule, a price, and an off switch, or quietly eats the year and calls exhaustion proof of love.</p>
<h3>INFJ — the 11 p.m. crisis text</h3>
<p>It is late, you are finally horizontal, and the phone lights up with someone else's emergency — again. You will help; that part is not really in question. The pitfall comes three months later, when the resentment you never mentioned hardens into a door-slam that shocks everyone, including you. You are allowed to be kind on a delay. Save one sentence in your notes — "I care about this and I'm wiped tonight; can we talk tomorrow at six?" — and use it verbatim. Gentle places with nature at the edge of town suit your recovery; explore the <a href="/best-cities-for-infj/">best cities for INFJ</a>.</p>
<h3>INFP — apologizing for the price tag</h3>
<p>Someone wants to buy the thing you made, and before they can even object, you have already discounted it, explained its flaws, and offered to redo it for free. Sound familiar? The work was never the weak part. The weak part is a story that says wanting money contaminates wanting meaning — so you stay broke and call it integrity. This month, raise one price or post one finished piece without the self-deprecating caption. Just one. An audience sized for encouragement beats a launch sized for judgment, and a gentle arts city beats a famous scene that eats your rent: start with the <a href="/best-cities-for-infp/">best cities for INFP</a>.</p>
<h3>ENFJ — unpaid therapist of the entire office</h3>
<p>By spring, you may notice you know everyone's workload, breakup status, and childhood wound — and nobody has asked how you are sleeping. Your warmth is real leadership, which is why organizations keep spending it for free. The pitfall is saying yes to the committee, the onboarding buddy role, and the morale rescue, then wondering why your own goals feel like leftovers. Give your generosity office hours: one 30-minute slot a week where people can bring you things, and protect one evening that belongs to no one's crisis. Warm, gathering-dense places feed you; compare the <a href="/best-cities-for-enfj/">best cities for ENFJ</a> and pick one where you get to be a guest sometimes.</p>
<h3>ENFP — the class pack that expires in April</h3>
<p>January you bought the twenty-class pack, the planner, and possibly a plant. February you discovered a completely different hobby. This is not flakiness; novelty is genuinely how your brain refuels, and any plan that treats it as a defect will lose. So stop designing for a monk. Anchor two fixed sessions a week with the same friend — same time, same place, boring on purpose — and give Saturday permission to be the wild card. One anchor, orbiting sparks. People-dense creative cities still suit you; the <a href="/best-cities-for-enfp/">best cities for ENFP</a> show where your volume is simply the local volume.</p>

<h2>Sentinels in 2027: reliable, and quietly keeping score</h2>
<p>ISTJ, ISFJ, ESTJ, ESFJ — you remember, organize, show up, and fix it before anyone notices it was broken. Your storyline is tenderer than it looks: what happens when the dependable one asks what dependability has been costing?</p>
<h3>ISTJ — the spreadsheet says stay, the apartment says leave</h3>
<p>You have run the moving numbers four times. Staying is cheaper, the lease logic is sound, and yet you walk through your front door every evening and feel your shoulders rise. The pitfall is loyalty to an old plan — treating a decision that made sense in 2024 as a contract you would be flaky to renegotiate. Data is your friend, so collect the missing kind: book one tour of one place you might actually like, this month, no commitment. Orderly, affordable cities where institutions work will feel like a deep breath; see the <a href="/best-cities-for-istj/">best cities for ISTJ</a>.</p>
<h3>ISFJ — you remembered everyone's birthday</h3>
<p>You sent the card, covered the shift, remembered how they take their coffee. And when your own hard week arrived, you hinted — softly, twice — and then decided nobody cared. They may care; they just cannot read the hint, because you have trained everyone that you need nothing. The fix is embarrassingly direct: send one specific ask this week. "Could you drive me Thursday?" beats hoping. Rooted, community-woven places where appreciation is spoken aloud will meet you halfway; start with the <a href="/best-cities-for-isfj/">best cities for ISFJ</a>.</p>
<h3>ESTJ — the room goes quiet when you correct it</h3>
<p>The project is behind, you can see exactly why, and your fix is correct — so why did the meeting get colder instead of faster? Because being right in public can feel, to everyone else, like being graded. 2027 does not ask you to soften your standards; it asks you to sequence them. In Monday's meeting, ask two genuine questions before delivering your verdict. Two. You will be stunned what people tell you when they are not bracing. Business-hub cities with visible ladders suit your drive; compare the <a href="/best-cities-for-estj/">best cities for ESTJ</a>.</p>
<h3>ESFJ — hosting everyone, funding it alone</h3>
<p>Your table is where people heal, celebrate, and feel remembered. It is also, if we are honest, a line item — groceries, gifts, the group trip you quietly fronted money for. The pitfall is measuring love by overgiving, then feeling hurt that nobody stopped you. Try the sentence that will feel rude and is not: "Potluck this time — bring a dish you love." Watch how happily people show up when you finally let them contribute. Warm neighborhood cities with real civic life suit you; explore the <a href="/best-cities-for-esfj/">best cities for ESFJ</a>.</p>

<h2>Explorers in 2027: momentum needs a floor, not a cage</h2>
<p>ISTP, ISFP, ESTP, ESFP — you learn by touching the thing, not reading the manual about it. Nobody here will sell you a color-coded planner. Your edge is a floor under the fun, so wins you grab stay grabbed.</p>
<h3>ISTP — brilliant with engines, allergic to invoices</h3>
<p>Give you a broken bike, a stubborn codebase, a trail that needs reading, and you are calm in a way other people envy. Give you three unpaid invoices and a form with twelve fields, and suddenly you are reorganizing the garage. The pitfall is not laziness; admin simply offers your brain no feedback, so it gets exiled until it becomes expensive. Fifteen minutes, Friday, music on, paperwork only — then you are free and nobody can guilt you. Outdoorsy, competence-respecting cities fit your wiring; the <a href="/best-cities-for-istp/">best cities for ISTP</a> rank where that life is easiest to assemble.</p>
<h3>ISFP — the client wants it beige</h3>
<p>A commission comes in, the money is real, and the brief slowly sands off everything that made the work yours. You go quiet. Then you miss a reply, then another, and the silence becomes the problem instead of the beige. Your taste is not a mood; it is the product. Protect twenty minutes of making before the phone gets loud, and keep one honest reply ready: "I can do a softer version, and here's the part I won't compromise." Gentle, artistic cities with nature close by suit you; start with the <a href="/best-cities-for-isfp/">best cities for ISFP</a>.</p>
<h3>ESTP — the deal that expires in an hour</h3>
<p>Car, watch, crypto, business opportunity — the details rotate, the adrenaline is the same, and honestly, your instincts are often right. Often. The pitfall is the one time speed outruns information and the loss wipes out three good calls. You do not need to become cautious; you need one rule that survives excitement: screenshot the deal, wait 24 hours, and if it still looks smart tomorrow, move. Keep a Sunday scoreboard — money, fitness, wins — somewhere you will actually see it. Action-economy cities suit you; compare the <a href="/best-cities-for-estp/">best cities for ESTP</a> before chasing the loudest option.</p>
<h3>ESFP — yes in the group chat, rent due Friday</h3>
<p>Concert tickets, a birthday trip, dinner Thursday — your yes is generous and your presence genuinely makes rooms better. Then Friday arrives with rent, and the math does that thing math does. The pitfall is not joy; it is joy with no floor under it. Automate one transfer on payday — even $25 — before the group chat wakes up, and keep one recurring stage all year: a team, a class, a venue that expects you. Sunny, social cities feed your gift, provided rent leaves room to breathe; see the <a href="/best-cities-for-esfp/">best cities for ESFP</a>.</p>

<h2>Same goal, four designs: save $3,000 by December</h2>
<p>The goal does not change. The design does — because the person executing it is not interchangeable.</p>
<div class="chartwrap"><table>
<tr><th>Temperament</th><th>The version that sticks</th><th>First week</th><th>Warning sign</th></tr>
<tr><td style="text-align:left"><b>Analysts</b></td><td style="text-align:left">Automate the transfer, then make it a system to optimize: one dashboard, one monthly review, no daily willpower required.</td><td style="text-align:left">Set the auto-transfer and cancel one subscription you have been meaning to audit.</td><td style="text-align:left">You are researching savings accounts for the third week instead of funding one.</td></tr>
<tr><td style="text-align:left"><b>Diplomats</b></td><td style="text-align:left">Name what the money is <i>for</i> — the trip, the cushion, the freedom to say no — and save with a person, not just an app.</td><td style="text-align:left">Tell one friend the number and the reason; schedule a monthly check-in over coffee.</td><td style="text-align:left">You keep lending the savings out because saying no feels unkind.</td></tr>
<tr><td style="text-align:left"><b>Sentinels</b></td><td style="text-align:left">Payday transfer, same day, every time — and put your own goal on the calendar with the same respect as everyone else's needs.</td><td style="text-align:left">Move the transfer to payday morning, before bills and requests arrive.</td><td style="text-align:left">The fund keeps getting raided for family emergencies that are not emergencies.</td></tr>
<tr><td style="text-align:left"><b>Explorers</b></td><td style="text-align:left">Make it a game with a scoreboard: sell-stuff sprints, no-spend weekends with a prize, visible progress you can touch.</td><td style="text-align:left">List five things to sell this weekend and put the first $50 in before Monday.</td><td style="text-align:left">A "deal" appears and the 24-hour rule suddenly feels optional.</td></tr>
</table></div>
<p>Same logic, fitness goal: Analysts track, Diplomats train with someone, Sentinels schedule it like an appointment, Explorers chase a sport instead of a treadmill.</p>

<h2>Three myths that quietly wreck the year</h2>
<p><b>"Disciplined people just do it."</b> Mostly, they have environments that do it with them — a gym on the commute, a friend expecting them, rent low enough to breathe. You have been comparing your willpower to their setup.</p>
<p><b>"I blew January, so the year is blown."</b> January is the worst-designed month of the year: dark, expensive, socially overloaded. Missing it is data, not a verdict. Restart on a random Tuesday in March; nobody is checking, and Tuesdays work fine.</p>
<p><b>"That's just my type."</b> Your type explains where the friction lives. It does not sign the permission slip. The ENFP who finishes, the ISTJ who moves, the ESFJ who potlucks — none of them became someone else. They redesigned one small thing and let it compound.</p>

<h2>The month-end review: three questions, ten minutes</h2>
<p>On the last Sunday of each month, answer three questions in writing. <b>One:</b> what actually happened, not what was supposed to? <b>Two:</b> where did my type's favorite pitfall show up, and what did it cost? <b>Three:</b> what is the smallest redesign — not more effort, a redesign — that makes next month easier? Effort is what you have been spending. Design is what you have been missing.</p>

<h2>Make 2027 a place, not just a plan</h2>
<p>Notice how many scenes were really about surroundings: rent eating the savings, a city where nobody gathers, a commute eating the morning. Environment outvotes motivation daily — the idea behind MBTI City's original tool: the <a href="/quiz/">city match quiz</a> ranks 50 US cities against your personality profile. Your <b>#3 matched city and its overview are free</b> — no account, no card. If you want the full picture, the <a href="/pricing/">$9.99 one-time report</a> unlocks your #1 and #2 cities in full, with neighborhood picks and a step-by-step relocation plan. No subscription, and the free result is genuinely useful on its own. If a move is even vaguely on your 2027 horizon, our <a href="/mbti-relocation-guide/">MBTI relocation guide</a> walks through testing a city before you commit to it.</p>
<p>If your 2027 scene quietly involves a different city, run the two checks that have nothing to do with type: <a href="https://citycost.app/relocation-cost-calculator">what the move itself would cost</a>, deposits and lease overlap included, and — for the fun version — <a href="https://realzodiactest.com/luckiest-zodiac-signs-2027/">whether 2027 is even your sign's lucky year</a>. Type, budget, timing: get two of the three pointing the same way and you have a plan.</p>
<p>Not sure which type you are? Start with the <a href="/mbti-test/">free 60-question MBTI test</a>, then come back and read your scene. Already know? Send this page to the person whose pitfall you recognized faster than your own — that conversation is usually the best part.</p>
<p><a class="btn-city" href="/quiz/">Take the free city quiz</a> <a class="btn2" href="/mbti-types/">All 16 types</a> <a class="btn2" href="/pricing/">Pricing</a></p>
'''
pred_body += f"<h2>FAQ</h2>{citypages.faq_html(PRED_FAQ)}"
pred_body += """
<p class="small">More for the new year: <a href="/mbti-test/">free MBTI test</a> · <a href="/mbti-relocation-guide/">relocation guide</a> · <a href="/most-introverted-cities-usa/">most introverted cities</a> · <a href="/best-cities-for-extroverts/">best cities for extroverts</a> · <a href="/compatibility/">compatibility chart</a></p>
"""
page("/2027-mbti-predictions/",
 "2027 MBTI Predictions: What the New Year Holds for All 16 Types",
 "2027 MBTI predictions for all 16 types: each type's theme for the new year, one concrete move, New Year's resolutions that fit your type, and the kind of city that helps.",
 pred_body, extra=citypages.faq_schema(PRED_FAQ),
 hero=("2027 · All 16 Types","2027 MBTI <em>Predictions</em>",
       "What the new year holds for every type — one theme, one concrete move, and the kind of city that helps. Entertainment and self-discovery, not fortune-telling."))


citypages.register(page, BY, CODES)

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
    sm+=f"<url><loc>{BASE}{u}</loc><lastmod>2027-01-01</lastmod></url>\n"
sm+="</urlset>\n"
open(os.path.join(ROOT,"sitemap.xml"),"w").write(sm)

llms = """# MBTI City

> Free MBTI-style personality tools: a 60-question test, all 16 type guides, a 16x16 compatibility chart, character archetypes, best-careers guides, and best-cities guides ranking 50 US cities for each type. The city match quiz shows your #3 matched city free; the $9.99 one-time report unlocks #1 and #2. Entertainment and self-discovery only; not the official MBTI assessment and not for hiring or diagnosis.

## Core tools
- [Free MBTI test](https://mbticity.com/mbti-test/): 60 questions, instant type, identity card and share poster.
- [City match quiz](https://mbticity.com/quiz/): match your personality to 50 US cities; #3 city free.
- [16 personality types](https://mbticity.com/mbti-types/): guides for every type.
- [Compatibility chart](https://mbticity.com/compatibility/): all 16x16 match scores.
- [Pricing](https://mbticity.com/pricing/): free vs the $9.99 one-time report.
- [Methodology](https://mbticity.com/methodology/): how city matching works.

## Best cities by type
""" + "\n".join(f"- [Best cities for {c}](https://mbticity.com/best-cities-for-{c.lower()}/)" for c in CODES) + """

## Guides
- [MBTI relocation guide](https://mbticity.com/mbti-relocation-guide/)
- [Most introverted cities in the USA](https://mbticity.com/most-introverted-cities-usa/)
- [Best cities for extroverts](https://mbticity.com/best-cities-for-extroverts/)
- [Introvert vs extrovert cities](https://mbticity.com/introvert-vs-extrovert-cities/)
- [Sitemap](https://mbticity.com/sitemap.xml)

Contact: hello@mbticity.com
"""
open(os.path.join(ROOT,"llms.txt"),"w").write(llms)
print("pages",len(urls),"sitemap",len(allurls))
