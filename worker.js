import { handleSiteEventsRequest, recordServerEvent, sha256Base64Url, mergeCsp } from "./lib/shipsite-events.js";
// mbticity-tools: serves new static pages; proxies old-app routes and
// patches the paywall logic/copy (old React app has no source here).
// Pricing logic (2026-12-25, Alexander): free = #3 matched city shown in
// full; paid $9.99 report unlocks #1 and #2 in full + neighborhoods + plan.
// The old app shows #1 free and blurs #2/#3, and the result URL slug is the
// personal #1 city, so the injected script reorders/masks the result list
// (free #3 first, #1/#2 blurred "Hidden Match"), masks title/meta city
// name while locked, and restores everything once unlocked (paid state is
// detected from the app revealing the #2 name). Checkout is untouched.
// Root fix (2026-12-29): /result/* is no longer proxied to the old app at
// all. This worker computes the ranking server-side (CITIES below never
// ships to the browser) and renders the result page itself: free visitors
// only ever receive type + #3 city (URL slug, DOM, meta, share text), and
// #1/#2 names render only after the legacy /api/report token verifies as
// paid. Checkout goes through POST /result/checkout so the browser never
// sends (or sees) the #1 city id. The old JS bundle's city score table is
// scrubbed in flight (see bundle route) so the ranking cannot be derived
// from frontend data. PATCH below now only patches copy/logo/quiz/pricing
// on the remaining proxied routes, and forces a full navigation from the
// quiz's client-side /result/... route so the server redirect can swap
// the slug to the free #3 city.
const PATCH = `<script>
(function(){
  // Quiz finishes with a client-side route to /result/<type>/<#1-city-id>.
  // Force a full navigation so the worker can 302 to the free #3 slug and
  // serve the server-rendered result (the #1 slug never stays in the bar).
  if(!window.__mbtiResultNavGuard){
    window.__mbtiResultNavGuard=true;
    ["pushState","replaceState"].forEach(function(k){
      var orig=history[k].bind(history);
      history[k]=function(state,title,url){
        if(url && String(url).indexOf("/result/")>-1){ location.assign(String(url)); return; }
        return orig(state,title,url);
      };
    });
  }
  var FREE_PAID = "Free: your #3 matched city and its overview, shown above. " +
    "Paid report ($9.99 one-time): your #1 and #2 cities in full, neighborhood picks, " +
    "and the step-by-step relocation plan.";
  var TEXT_NODES = [
    ["The top-ranked city and its overview are available free of charge.",
     "Your third-ranked (#3) city and its overview are available free of charge; your #1 and #2 cities stay locked until you purchase the Report."],
    ["unlocks the remaining ranked cities in full",
     "unlocks your #1 and #2 ranked cities in full"],
    ["We do not send marketing email. We send only transactional messages",
     "We send marketing email only if you explicitly opt in via our email form (city-match tips); you can unsubscribe anytime by replying. We also send transactional messages"],
    ["your top three matched US cities in full",
     "your #1 and #2 matched US cities in full (your #3 city is free)"]
  ];
  function setText(el, txt){ if(el && el.textContent !== txt) el.textContent = txt; }
  function patchCopy(){
    document.querySelectorAll("h1,h2,h3,h4,h5,p,span,div,li").forEach(function(el){
      if(el.children.length && ["P","H3","LI"].indexOf(el.tagName)===-1) return;
      var t=(el.textContent||"").trim();
      if(t==="Unlock matches #2 and #3"){
        setText(el,"Your #3 match is free \\u2014 unlock your #1 and #2 cities");
      } else if(t.indexOf("above. Unlock your other two matched cities")>-1){
        setText(el,FREE_PAID);
      } else if(t==="Unlock Your Relocation Report" || t==="Unlock YourRelocation Report"){
        setText(el,"Your #3 city is free. Unlock #1 and #2.");
      } else if(t.indexOf("Your top three matched cities in full")===0){
        setText(el,"Your #3 city is free above. Unlock your #1 and #2 cities in full, plus neighborhood picks and the relocation plan.");
      } else if(t==="Three Cities"){
        setText(el,"Your Top Cities");
      } else if(t==="Every matched city in full, not just the free preview"){
        setText(el,"Your #1 and #2 cities in full \\u2014 your #3 is the free preview");
      } else if(t==="Your #1 city is free \\u2014 unlock the full report"){
        setText(el,"Your #3 city is free \\u2014 unlock your #1 and #2 cities");
      } else if(t.indexOf("then unlock your other two matched cities")>-1){
        setText(el,"Take the 2-minute quiz to see your #3 matched city free, then unlock your #1 and #2 cities in full, plus the relocation plan, for $9.99 one-time.");
      } else if(t.indexOf("Your #1 matched city is free. The")===0){
        setText(el,"Your #3 matched city is free. The Urban Soul Match Relocation Report unlocks your #1 and #2 matches in full and the relocation plan \\u2014 a single payment, no subscription.");
      } else if(t==="Your #2 and #3 matched cities, in full \\u2014 no blur, no teaser"){
        setText(el,"Your #1 and #2 matched cities, in full \\u2014 no blur, no teaser (your #3 city is free)");
      } else if(t==="You will see your #1 city free. Checkout opens from your results page."){
        setText(el,"You will see your #3 city free. Checkout opens from your results page to unlock #1 and #2.");
      } else if(t==="Your #1 matched city is free. The Report unlocks your #2 and #3 cities in full, plus the relocation plan."){
        setText(el,"Your #3 matched city is free. The Report unlocks your #1 and #2 cities in full, plus the relocation plan.");
      } else if(t==="Free to take, no card needed. Your #1 city is free."){
        setText(el,"Free to take, no card needed. Your #3 city is free \\u2014 unlock #1 and #2 in the report.");
      } else if(t.indexOf("Free to take, no card needed. Your #1 city is free")===0){
        setText(el,"Free to take, no card needed. Your #3 city is free \\u2014 see what the full report costs to unlock #1 and #2.");
      }
    });
    // partial text-node replacements (terms / schema copy)
    var walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
    var node;
    while(node=walker.nextNode()){
      var v=node.nodeValue;
      TEXT_NODES.forEach(function(pair){ if(v.indexOf(pair[0])>-1) v=v.split(pair[0]).join(pair[1]); });
      if(v!==node.nodeValue) node.nodeValue=v;
    }
    // meta copy that still promises a free #1
    document.querySelectorAll("meta[name='description'],meta[property='og:description'],meta[name='twitter:description']").forEach(function(m){
      var c=m.getAttribute("content")||"";
      if(c.indexOf("#1")>-1 && /free/i.test(c)){
        var nc = location.pathname.indexOf("/quiz")===0
          ? "Answer 28 quick questions and see your #3 matched US city free. Unlock your #1 and #2 cities in the full report. No account, no card."
          : "One-time $9.99 (USD). Your #3 matched city is free; unlock your #1 and #2 cities in full plus the relocation plan. Taxes are calculated at checkout.";
        if(c!==nc) m.setAttribute("content",nc);
      }
    });
  }
  // One brand, one home: old-app logo ("UrbanSoul") becomes the MBTI City
  // logo, and any link to "/" does a full navigation to the new homepage.
  function patchLogo(){
    document.querySelectorAll("a,div,span").forEach(function(el){
      var t=(el.textContent||"").trim();
      if((t==="UrbanSoul" || t==="Urban Soul") && el.children.length===0){
        el.innerHTML='MBTI<span style="color:#cafd00">City</span>';
        el.style.fontFamily="Newsreader,Georgia,serif";
        el.style.fontStyle="italic";
        el.style.fontWeight="800";
        el.style.fontSize="38px";
        el.style.lineHeight="1";
        el.style.color="#fff";
        el.style.cursor="pointer";
        if(el.tagName!=="A"){
          el.onclick=function(){ location.assign("/"); };
        }
      }
    });
  }
  document.addEventListener("click",function(e){
    var a=e.target && e.target.closest ? e.target.closest("a") : null;
    if(!a) return;
    var href=a.getAttribute("href")||"";
    if(href==="/" || href==="https://mbticity.com/" || href==="https://mbticity.com"){
      e.preventDefault();
      e.stopPropagation();
      location.assign("/");
    }
  },true);
  // ---- quiz micro-feedback + pricing comparison ----
  function toast(msg){
    var el=document.getElementById("mbti-toast");
    if(!el){
      el=document.createElement("div"); el.id="mbti-toast";
      el.setAttribute("aria-live","polite");
      el.style.cssText="position:fixed;left:50%;bottom:28px;transform:translateX(-50%);z-index:9999;background:rgba(6,14,32,.92);color:#eaffae;border:1px solid rgba(202,253,0,.45);padding:12px 22px;border-radius:999px;font:600 14px Manrope,system-ui,sans-serif;opacity:0;transition:opacity .25s;pointer-events:none;max-width:90vw;text-align:center";
      document.body.appendChild(el);
    }
    el.textContent=msg; el.style.opacity="1";
    clearTimeout(el._t); el._t=setTimeout(function(){ el.style.opacity="0"; },1800);
  }
  if(!window.__mbtiQuizFeedback){
    window.__mbtiQuizFeedback=true;
    var LABELS=["Strongly Agree","Agree","Neutral","Disagree","Strongly Disagree"];
    var CHEERS=["Got it \u2014 keep going.","Noted. Your pattern is forming.","Good, honest answers make better matches.","Locked in."];
    var cheerIx=0;
    document.addEventListener("click",function(e){
      if(location.pathname.indexOf("/quiz")!==0) return;
      var b=e.target && e.target.closest ? e.target.closest("button") : null;
      if(!b) return;
      var t=(b.textContent||"").trim();
      var hit=LABELS.some(function(l){ return t.indexOf(l)===0; });
      if(!hit) return;
      var pct=0;
      document.querySelectorAll("span").forEach(function(sp){
        var m=(sp.textContent||"").match(/(\d+)% Complete/);
        if(m) pct=parseInt(m[1],10);
      });
      var msg;
      if(pct>=85) msg="Almost there \u2014 your cities are nearly ranked.";
      else if(pct>=60) msg="Over halfway \u2014 the match is sharpening.";
      else if(pct>=35) msg="A third done \u2014 keep answering honestly.";
      else if(pct>=10) msg="Good start \u2014 first instinct is usually right.";
      else msg=CHEERS[cheerIx++ % CHEERS.length];
      toast(msg);
    },true);
  }
  function panelStyle(){ return "max-width:860px;margin:48px auto;padding:32px;border-radius:24px;background:rgba(255,255,255,.05);border:1px solid rgba(202,253,0,.25);color:#eef2fb;font-family:Manrope,system-ui,sans-serif;line-height:1.6"; }
  function insertPanel(el){
    var footer=document.querySelector("footer");
    if(footer && footer.parentNode){ footer.parentNode.insertBefore(el,footer); }
    else { (document.getElementById("root")||document.body).appendChild(el); }
  }
  function patchPricingCompare(){
    if(location.pathname.indexOf("/pricing")!==0) return;
    if(document.getElementById("mbti-compare")) return;
    var rows=[
      ["City match quiz (28 questions)","Free","Included"],
      ["Your #3 matched city + overview","Free","Included"],
      ["Your #1 and #2 cities in full","Locked","Unlocked"],
      ["Neighborhood picks per city","\u2014","Included"],
      ["Step-by-step relocation plan","\u2014","Included"],
      ["Subscription / auto-renewal","None","None \u2014 one-time"],
      ["Price","$0","$9.99 one-time"]
    ];
    var trs=rows.map(function(r){
      return "<tr><td style='padding:10px 14px;border-bottom:1px solid rgba(255,255,255,.12);text-align:left'>"+r[0]+"</td>"+
        "<td style='padding:10px 14px;border-bottom:1px solid rgba(255,255,255,.12);text-align:center'>"+r[1]+"</td>"+
        "<td style='padding:10px 14px;border-bottom:1px solid rgba(255,255,255,.12);text-align:center;color:#cafd00;font-weight:700'>"+r[2]+"</td></tr>";
    }).join("");
    var el=document.createElement("section");
    el.id="mbti-compare"; el.style.cssText=panelStyle();
    el.innerHTML="<h2 style='margin:0 0 6px;font-size:28px'>Free vs Full Report</h2>"+
      "<p style='color:#bcc8e2;margin:0 0 18px'>Your #3 city is always free. The report unlocks #1 and #2 \u2014 one payment, no subscription. Taxes calculated at checkout.</p>"+
      "<table style='width:100%;border-collapse:collapse;font-size:15px'><tr>"+
      "<th style='padding:10px 14px;text-align:left;border-bottom:2px solid rgba(202,253,0,.4)'>What you get</th>"+
      "<th style='padding:10px 14px;border-bottom:2px solid rgba(202,253,0,.4)'>Free</th>"+
      "<th style='padding:10px 14px;border-bottom:2px solid rgba(202,253,0,.4);color:#cafd00'>Report $9.99</th></tr>"+trs+"</table>"+
      "<p style='margin:18px 0 0'><a href='/quiz/' style='display:inline-block;background:#cafd00;color:#1c2a00;font-weight:800;padding:14px 28px;border-radius:999px;text-decoration:none'>Take the free quiz</a></p>";
    insertPanel(el);
  }
  function patch(){ patchCopy(); patchLogo(); patchPricingCompare(); }
  patch();
  new MutationObserver(patch).observe(document.documentElement,{childList:true,subtree:true});
  setInterval(patch,1500);
})();
</script>`;

const PATCH_ROUTES = ["/city/", "/pricing", "/quiz", "/blog", "/terms", "/methodology", "/privacy"];

// Prerendered meta + no-JS text fallback per old-app route (2026-12-28).
// The old SPA shell ships identical homepage title/description and homepage
// SEO text inside #root for every route; React overwrites both at runtime.
// Crawlers/no-JS therefore saw the homepage on /pricing, /quiz, etc. We swap
// title/description/og/twitter and the #root fallback for route-specific
// copy. React's createRoot discards #root children on load, so JS users and
// checkout are unaffected. Copy mirrors the paywall rules above: #3 city
// free, #1/#2 unlocked by the $9.99 one-time report.
const PRERENDER = {
  "/pricing": {
    title: "Pricing — #3 City Free, Unlock #1 and #2 for $9.99 | MBTI City",
    desc: "Your #3 matched city is free. The Urban Soul Match report ($9.99 one-time, no subscription) unlocks your #1 and #2 cities in full, neighborhood picks and the relocation plan.",
    body: `<header><nav aria-label="Breadcrumb"><a href="/">Home</a> &gt; <span>Pricing</span></nav>
<h1>MBTI City Match Pricing</h1>
<p>Take the <a href="/quiz/">city match quiz</a> free and see your <strong>#3 matched US city and its overview at no charge</strong> — no account, no card.</p></header>
<main><section><h2>Relocation Report — $9.99 one-time</h2>
<p>One payment, no subscription. The report unlocks your <strong>#1 and #2 matched cities in full</strong> (your #3 city is the free preview), plus neighborhood picks for each city and a step-by-step relocation plan. Taxes are calculated at checkout.</p>
<ul><li>Your #1 and #2 cities in full — no blur, no teaser</li>
<li>Neighborhood picks matched to your personality</li>
<li>Step-by-step relocation plan</li>
<li>Checkout opens from your results page after the free quiz</li></ul>
<h2>Free vs Full Report</h2>
<table><tr><th>What you get</th><th>Free</th><th>Report $9.99</th></tr>
<tr><td>City match quiz (28 questions)</td><td>Free</td><td>Included</td></tr>
<tr><td>Your #3 matched city + overview</td><td>Free</td><td>Included</td></tr>
<tr><td>Your #1 and #2 cities in full</td><td>Locked</td><td>Unlocked</td></tr>
<tr><td>Neighborhood picks per city</td><td>—</td><td>Included</td></tr>
<tr><td>Step-by-step relocation plan</td><td>—</td><td>Included</td></tr>
<tr><td>Subscription / auto-renewal</td><td>None</td><td>None — one-time</td></tr>
<tr><td>Price</td><td>$0</td><td>$9.99 one-time</td></tr></table>
<p><a href="/quiz/">Start the free quiz</a> · <a href="/methodology/">How the matching works</a> · <a href="/terms/">Terms</a> · <a href="/privacy/">Privacy</a></p>
</section></main>`,
  },
  "/quiz": {
    title: "MBTI City Match Quiz — See Your #3 City Free | MBTI City",
    desc: "Answer 28 quick questions and see your #3 matched US city free. Unlock your #1 and #2 cities in the full report. No account, no card.",
    body: `<header><nav aria-label="Breadcrumb"><a href="/">Home</a> &gt; <span>City Match Quiz</span></nav>
<h1>Which US City Fits Your Personality?</h1>
<p>Answer 28 quick questions about how you live, work and recharge. We match your answers against 50 US cities across four psychological dimensions and show your <strong>#3 matched city free</strong>, with its overview. No account and no card needed.</p></header>
<main><section><h2>How it works</h2>
<ol><li>Answer the 28 questions honestly — there are no right answers.</li>
<li>See your #3 matched city and why it fits you, free.</li>
<li>Optionally unlock your #1 and #2 cities in full, neighborhood picks and the relocation plan in the <a href="/pricing/">$9.99 one-time report</a>.</li></ol>
<p>Not sure of your type yet? Take the free <a href="/mbti-test/">60-question MBTI-style test</a> first, or browse <a href="/mbti-types/">all 16 types</a> and the <a href="/mbti-compatibility-chart/">compatibility chart</a>.</p>
</section></main>`,
  },
  "/blog": {
    title: "Blog — MBTI, Personality & Relocation Guides | MBTI City",
    desc: "Guides on MBTI types, personality and choosing a US city to live in, from the MBTI City team.",
    body: `<header><nav aria-label="Breadcrumb"><a href="/">Home</a> &gt; <span>Blog</span></nav>
<h1>MBTI City Blog</h1>
<p>Guides on personality types, compatibility and choosing a city that fits how you actually live.</p></header>
<main><section><h2>Start here</h2><ul>
<li><a href="/mbti-types/">All 16 MBTI types explained</a></li>
<li><a href="/mbti-compatibility-chart/">MBTI compatibility chart</a></li>
<li><a href="/mbti-characters/">MBTI characters</a></li>
<li><a href="/quiz/">City match quiz — see your #3 city free</a></li>
<li><a href="/methodology/">Our matching methodology</a></li></ul></section></main>`,
  },
  "/methodology": {
    title: "Methodology — How MBTI City Matching Works | MBTI City",
    desc: "How Urban Soul Match scores 50 US cities across four psychological dimensions and matches them to your personality answers.",
    body: `<header><nav aria-label="Breadcrumb"><a href="/">Home</a> &gt; <span>Methodology</span></nav>
<h1>How Our City Matching Works</h1>
<p>Urban Soul Match indexes 50 major US metropolitan areas across four psychological dimensions — pace and stimulation, social openness, structure and order, and openness to new experience — building on publicly available city data.</p></header>
<main><section><h2>From answers to matches</h2>
<p>Your 28 quiz answers place you on the same four dimensions. We then rank cities by how closely their profile fits yours, so your top matches are places whose daily rhythm, social scene and work culture suit your personality rather than fight it. Your #3 city is shown free; the <a href="/pricing/">$9.99 report</a> unlocks #1 and #2 in full with neighborhood picks and a relocation plan.</p>
<p>MBTI is used here as a descriptive lens for preferences, not a clinical diagnosis. Treat your matches as a shortlist to research and visit, not a verdict. Start with the <a href="/quiz/">free quiz</a>.</p>
</section></main>`,
  },
  "/terms": {
    title: "Terms of Service | MBTI City",
    desc: "Terms of service for MBTI City / Urban Soul Match: free #3 city preview and the $9.99 one-time relocation report.",
    body: `<header><nav aria-label="Breadcrumb"><a href="/">Home</a> &gt; <span>Terms of Service</span></nav>
<h1>Terms of Service</h1>
<p>MBTI City (Urban Soul Match) provides a personality-based city matching quiz and relocation report for entertainment and self-reflection. It is not professional relocation, legal, financial or psychological advice.</p></header>
<main><section><h2>The service</h2>
<p>The quiz and your #3 matched city preview are free. The full report is a <strong>$9.99 one-time purchase</strong> (USD, taxes calculated at checkout) that unlocks your #1 and #2 cities in full, neighborhood picks and the relocation plan. There is no subscription and no auto-renewal. See <a href="/pricing/">pricing</a> and our <a href="/privacy/">privacy policy</a>.</p>
<p>MBTI® is a registered trademark of its respective owner. Urban Soul Match is an independent product, not affiliated with or endorsed by that owner.</p>
</section></main>`,
  },
  "/privacy": {
    title: "Privacy Policy | MBTI City",
    desc: "Privacy policy for MBTI City / Urban Soul Match: what quiz and payment data we collect and how it is used.",
    body: `<header><nav aria-label="Breadcrumb"><a href="/">Home</a> &gt; <span>Privacy Policy</span></nav>
<h1>Privacy Policy</h1>
<p>This page summarises how MBTI City (Urban Soul Match) handles your data. The full policy text loads with the app; key points are below.</p></header>
<main><section><h2>What we collect</h2>
<p>Your quiz answers are used to compute your city matches. If you buy the $9.99 report, payment is processed by our payment provider; we do not store your card details. We use analytics (Google Analytics and Microsoft Clarity) to understand aggregate usage. We do not sell personal data. If you explicitly opt in via our email form, we store your email address to send city-match tips; you can unsubscribe anytime by replying to any email.</p>
<p>Questions about your data: see the contact details in the full policy, and our <a href="/terms/">terms of service</a>.</p>
</section></main>`,
  },
};

function applyPrerender(htmlText, pathname) {
  const key = pathname.length > 1 ? pathname.replace(/\/+$/, "") : pathname;
  let page = PRERENDER[key];
  if (!page) return htmlText;
  const escAttr = (s) => s.replace(/"/g, "&quot;");
  htmlText = htmlText
    .replace(/<title>[^<]*<\/title>/, `<title>${page.title}</title>`)
    .replace(/(<meta name="description" content=")[^"]*(")/, `$1${escAttr(page.desc)}$2`)
    .replace(/(<meta property="og:title" content=")[^"]*(")/, `$1${escAttr(page.title)}$2`)
    .replace(/(<meta property="og:description" content=")[^"]*(")/, `$1${escAttr(page.desc)}$2`)
    .replace(/(<meta name="twitter:title" content=")[^"]*(")/, `$1${escAttr(page.title)}$2`)
    .replace(/(<meta name="twitter:description" content=")[^"]*(")/, `$1${escAttr(page.desc)}$2`)
    .replace(/(<meta name="twitter:url" content=")[^"]*(")/, `$1https://mbticity.com${key === "/" ? key : key + "/"}$2`);
  const root = `<div id="root">${page.body}<footer><nav><a href="/quiz/">City Match Quiz</a> · <a href="/pricing/">Pricing</a> · <a href="/blog/">Blog</a> · <a href="/methodology/">Methodology</a> · <a href="/terms/">Terms</a> · <a href="/privacy/">Privacy</a></nav><p>&copy; 2026 Urban Soul Match. MBTI® is a registered trademark of its respective owner; this is an independent product, not affiliated with or endorsed by that owner.</p></footer></div>`;
  // Swap only the known homepage fallback block; if the shell changes shape,
  // leave the origin HTML untouched rather than risk breaking the app.
  if (/<div id="root">[\s\S]*?<\/footer>\s*<\/div>/.test(htmlText)) {
    htmlText = htmlText.replace(/<div id="root">[\s\S]*?<\/footer>\s*<\/div>/, root);
  }
  return htmlText;
}


// ---- Server-rendered result page (root fix, 2026-12-29) ----
// Ranking mirrors the old app exactly: user profile = 8/2 per type letter,
// cities ranked by Euclidean distance to their E/N/T/J scores (stable sort
// keeps index order on ties). CITIES lives only in this worker; the free
// page ships type + #3 city only. #1/#2 render only after token verify.
// [id,name,state,E,N,T,J,budget,climate,vibe,car,desc,image]
const CITIES = [["nyc","New York City","NY",10,8,8,8,"high","four-seasons","fast",0,"The center of the world. A concrete jungle for ambitious souls who thrive on diversity, 24/7 energy, and the pursuit of greatness.","https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?q=80&w=1000"],["san-francisco","San Francisco","CA",7,10,9,5,"high","mild","innovation",0,"Where technology meets counter-culture. Perfect for visionary thinkers and disruptors who love fog, hills, and world-changing ideas.","https://images.unsplash.com/photo-1501594907352-04cda38ebc29?q=80&w=1000"],["austin","Austin","TX",9,8,6,4,"medium","hot","creative",1,"Keep Austin Weird. A sunny sanctuary for live music lovers, techies, and free spirits who value creativity over corporate suits.","https://images.unsplash.com/photo-1531206715517-5c0ba140b2b8?q=80&w=1000"],["seattle","Seattle","WA",4,9,8,7,"high","rainy","academic",0,"A moody paradise for introverted intellectuals. Coffee, rain, and cutting-edge tech create the perfect backdrop for deep thinkers.","https://images.unsplash.com/photo-1502175353174-a7a70e73b362?q=80&w=1000"],["portland","Portland","OR",3,9,3,3,"medium","rainy","chill",0,"The capital of indie culture. If you value sustainability, niche hobbies, and a slow, intentional life, you’ve found your home.","https://images.unsplash.com/photo-1502264522210-c2adbbff0d23?q=80&w=1000"],["los-angeles","Los Angeles","CA",9,7,4,4,"high","sunny","creative",1,"The city of dreams and stardust. Ideal for those who want to live aesthetically, chase fame, and enjoy endless sunshine.","https://images.unsplash.com/photo-1534190760961-74e8c1c5c3da?q=80&w=1000"],["chicago","Chicago","IL",8,6,8,8,"medium","cold","fast",0,"Big city hustle with Midwest heart. Famous for its architecture, deep-dish pizza, and a gritty, hardworking spirit.","https://images.unsplash.com/photo-1494522855154-9297ac14b55f?q=80&w=1000"],["boston","Boston","MA",5,9,10,9,"high","cold","academic",0,"The brain of America. A historic hub for students and scholars who value intelligence, tradition, and crisp autumn leaves.","https://images.unsplash.com/photo-1501973906020-643588aabe90?q=80&w=1000"],["denver","Denver","CO",7,6,6,6,"medium","four-seasons","outdoorsy",1,"The Mile High City. Perfect for active souls who want a balanced life between a booming downtown and the Rocky Mountains.","https://images.unsplash.com/photo-1546146830-2cee95104270?q=80&w=1000"],["miami","Miami","FL",10,4,4,3,"high","hot","party",1,"Neon lights and ocean breeze. A high-energy playground for extroverts who love nightlife, luxury, and vibrant international cultures.","https://images.unsplash.com/photo-1514214246283-d427a95c5d2f?q=80&w=1000"],["nashville","Nashville","TN",9,6,4,5,"medium","mild","creative",1,"Music City. A warm, southern hub for songwriters and socialites who believe every night should end with a live song.","https://images.unsplash.com/photo-1541535650810-10d26f5c2abb?q=80&w=1000"],["washington-dc","Washington","D.C.",7,8,9,10,"high","four-seasons","fast",0,"The seat of power. For the J-types who love structure, history, and being where the big decisions happen.","https://images.unsplash.com/photo-1501466044931-62695aada8e9?q=80&w=1000"],["new-orleans","New Orleans","LA",8,9,3,2,"low","hot","chill",0,"A city with a soul. If you value magic, history, and a 'laissez-faire' attitude toward life, the Big Easy is calling.","https://images.unsplash.com/photo-1571893544028-06b07af6dade?q=80&w=1000"],["charlotte","Charlotte","NC",6,5,8,9,"medium","mild","business",1,"The banking capital of the South. Clean, orderly, and professional—ideal for those building a steady career and a stable life.","https://images.unsplash.com/photo-1523292562811-8fa7962a78c8?q=80&w=1000"],["salt-lake-city","Salt Lake City","UT",5,5,6,8,"medium","cold","outdoorsy",1,"Orderly, clean, and surrounded by nature. A peaceful retreat for those who love winter sports and family-oriented communities.","https://images.unsplash.com/photo-1524099331177-beaf0a040bb2?q=80&w=1000"],["atlanta","Atlanta","GA",8,7,7,6,"medium","hot","fast",1,"The Hollywood of the South. A booming hub of Black culture, business, and lush green forests hidden within a city.","https://images.unsplash.com/photo-1575917649705-5b59afe1ad0a?q=80&w=1000"],["san-diego","San Diego","CA",8,5,5,4,"high","sunny","chill",1,"The finest weather in America. For those who want the California lifestyle without the intense stress of LA or SF.","https://images.unsplash.com/photo-1513366208860-8855c816382b?q=80&w=1000"],["minneapolis","Minneapolis","MN",5,7,6,7,"medium","cold","chill",0,"Midwest nice with a high IQ. A city of lakes, progressive values, and people who aren't afraid of a little snow.","https://images.unsplash.com/photo-1549474843-ed830030f927?q=80&w=1000"],["las-vegas","Las Vegas","NV",10,4,6,3,"medium","hot","party",1,"The ultimate playground. Perfect for thrill-seekers and those who believe life is a game meant to be played loudly.","https://images.unsplash.com/photo-1581351123004-757df051db8e?q=80&w=1000"],["santa-fe","Santa Fe","NM",3,10,4,5,"medium","mild","artistic",1,"High desert magic. An artistic sanctuary for quiet souls, artists, and those captivated by earth tones and starry nights.","https://images.unsplash.com/photo-1599408162172-7752e060e94b?q=80&w=1000"],["boulder","Boulder","CO",6,9,7,5,"high","four-seasons","outdoorsy",1,"Where the mountains meet the mind. A highly educated, fitness-obsessed community for those who love hiking as much as philosophy.","https://images.unsplash.com/photo-1596463059283-da257325bee8?q=80&w=1000"],["savannah","Savannah","GA",6,8,3,4,"low","hot","chill",0,"Hauntingly beautiful. Moss-draped oaks and gothic charm for those who appreciate slow walks and southern mysteries.","https://images.unsplash.com/photo-1543333995-a78aea2eee50?q=80&w=1000"],["raleigh","Raleigh","NC",5,8,9,8,"medium","mild","academic",1,"The Research Triangle. A booming, smart city for families and tech professionals looking for a clean, forest-filled suburbia.","https://images.unsplash.com/photo-1555597673-b21d5c935865?q=80&w=1000"],["honolulu","Honolulu","HI",7,4,4,3,"high","hot","chill",1,"The Aloha spirit. For those who want to live where the world vacations—slow, tropical, and deeply connected to nature.","https://images.unsplash.com/photo-1507876466758-bc54f384809c?q=80&w=1000"],["pittsburgh","Pittsburgh","PA",5,6,7,6,"low","four-seasons","business",1,"The Steel City reborn. A gritty, authentic, and affordable hub for tech and healthcare workers who love sports and hills.","https://images.unsplash.com/photo-1518176258769-f243054a250e?q=80&w=1000"],["asheville","Asheville","NC",4,9,3,4,"medium","mild","artistic",1,"A hippie haven in the Blue Ridge Mountains. Craft beer, drum circles, and mountain vibes for the soulful traveler.","https://images.unsplash.com/photo-1571080648416-3fda23702c51?q=80&w=1000"],["philadelphia","Philadelphia","PA",7,7,7,6,"medium","four-seasons","fast",0,"The City of Brotherly Love. Brutally honest, deeply historic, and perfect for those who want an East Coast lifestyle without NYC prices.","https://images.unsplash.com/photo-1569930729587-f382276807f2?q=80&w=1000"],["detroit","Detroit","MI",6,7,6,4,"low","cold","creative",1,"Motor City grit. A playground for pioneers and artists looking to rebuild a legendary city from the ground up.","https://images.unsplash.com/photo-1526470608268-f674ce90ebd4?q=80&w=1000"],["dallas","Dallas","TX",8,5,9,9,"medium","hot","business",1,"Big D. Where business is king, the hair is big, and everything is oversized. Ideal for traditionalists and high-achievers.","https://images.unsplash.com/photo-1549030103-913469c66e9b?q=80&w=1000"],["phoenix","Phoenix","AZ",7,4,6,7,"medium","hot","business",1,"Desert expansion. Sprawling, sunny, and business-friendly—a haven for those who never want to see another snowflake.","https://images.unsplash.com/photo-1545153997-4b9a71c302ed?q=80&w=1000"],["st-louis","St. Louis","MO",6,5,5,7,"low","four-seasons","chill",1,"The Gateway to the West. A historic, affordable city with world-class parks and a quiet, steady pace of life.","https://images.unsplash.com/photo-1544961371-518530439006?q=80&w=1000"],["san-antonio","San Antonio","TX",7,4,4,8,"low","hot","chill",1,"Deeply historic and family-friendly. Famous for the River Walk and a strong sense of community and heritage.","https://images.unsplash.com/photo-1531219432768-9f540ce91ef3?q=80&w=1000"],["columbus","Columbus","OH",6,6,6,8,"low","cold","academic",1,"One of the fastest-growing cities in the Midwest. A smart, balanced city with a massive university influence.","https://images.unsplash.com/photo-1549923746-c502d488b3ea?q=80&w=1000"],["indianapolis","Indianapolis","IN",6,4,7,9,"low","cold","business",1,"The Crossroads of America. Clean, organized, and sports-obsessed. Great for those who value stability and order.","https://images.unsplash.com/photo-1559064500-48370985377f?q=80&w=1000"],["madison","Madison","WI",6,8,7,7,"medium","cold","academic",0,"A liberal lake-town. Consistently ranked as one of the best places to live, perfect for smart, active, and community-minded souls.","https://images.unsplash.com/photo-1505051508008-923feaf90180?q=80&w=1000"],["omaha","Omaha","NE",5,4,7,9,"low","cold","chill",1,"Hidden wealth and quiet lives. A safe, high-quality-of-life city for those who don't need a coastline to be happy.","https://images.unsplash.com/photo-1590059532675-9e67f468b47e?q=80&w=1000"],["boise","Boise","ID",5,5,6,8,"medium","four-seasons","outdoorsy",1,"The Pacific Northwest's best-kept secret. Safe, clean, and minutes away from world-class mountain biking and fishing.","https://images.unsplash.com/photo-1542840410-3092f99611a3?q=80&w=1000"],["burlington","Burlington","VT",3,10,4,4,"medium","cold","outdoorsy",1,"Small town, big ideals. A haven for progressive thinkers who want to live by the lake and work near the woods.","https://images.unsplash.com/photo-1573059224875-f1404306b3e2?q=80&w=1000"],["charleston","Charleston","SC",7,4,4,8,"medium","hot","chill",1,"Polished southern charm. Cobblestone streets, world-class dining, and a deep respect for tradition and manners.","https://images.unsplash.com/photo-1570162589428-5282065cd7f5?q=80&w=1000"],["richmond","Richmond","VA",6,8,5,5,"low","four-seasons","creative",1,"Historic but hip. A city of murals, river rapids, and a flourishing arts scene for the modern creative.","https://images.unsplash.com/photo-1523248424253-7066d7e0896b?q=80&w=1000"],["providence","Providence","RI",6,9,5,5,"medium","cold","artistic",0,"The Creative Capital. With Brown University and RISD, it’s a smart, quirky city with great food and European vibes.","https://images.unsplash.com/photo-1544161513-0179fe746fd5?q=80&w=1000"],["anchorage","Anchorage","AK",3,5,8,6,"medium","cold","outdoorsy",1,"The Last Frontier. For the rugged individualist who wants to live among moose and mountains, far from the lower 48’s stress.","https://images.unsplash.com/photo-1544413678-443b822c3932?q=80&w=1000"],["tucson","Tucson","AZ",4,8,6,3,"low","hot","chill",1,"Desert soul. More laid-back and artistic than Phoenix, it’s a paradise for hikers, astronomers, and winter-avoiders.","https://images.unsplash.com/photo-1558284113-525a48013fb1?q=80&w=1000"],["ann-arbor","Ann Arbor","MI",6,9,9,8,"medium","cold","academic",0,"A quintessential college town. Smart, vibrant, and packed with bookstores—ideal for the lifelong learner.","https://images.unsplash.com/photo-1568511648135-7494b9420ca8?q=80&w=1000"],["reno","Reno","NV",7,5,7,4,"low","four-seasons","outdoorsy",1,"The Biggest Little City. Like a mini-Vegas but next to Lake Tahoe. Great for those who love gambling and skiing in the same day.","https://images.unsplash.com/photo-1563229285-116d217006ad?q=80&w=1000"],["bend","Bend","OR",5,7,5,4,"medium","four-seasons","outdoorsy",1,"The craft beer and mountain bike capital. For the P-types who just want to be outside and drink a great IPA.","https://images.unsplash.com/photo-1542332213-31f87348057f?q=80&w=1000"],["oklahoma-city","Oklahoma City","OK",6,3,7,9,"low","hot","business",1,"Modern cowboy culture. A fast-growing city that is incredibly affordable and remarkably friendly.","https://images.unsplash.com/photo-1564504104926-219cd53f3f1b?q=80&w=1000"],["memphis","Memphis","TN",8,6,4,4,"low","hot","creative",1,"Home of the Blues. Gritty, soulful, and historic—perfect for those who want authentic culture without the Nashville price tag.","https://images.unsplash.com/photo-1531218150427-d74b53a14244?q=80&w=1000"],["palo-alto","Palo Alto","CA",5,10,10,9,"high","mild","innovation",1,"The heart of Silicon Valley. For the world's most serious thinkers and builders who want to live where the future is being coded.","https://images.unsplash.com/photo-1544161513-0179fe746fd5?q=80&w=1000"],["santa-barbara","Santa Barbara","CA",6,6,5,5,"high","mild","chill",1,"The American Riviera. A stunning coastal escape for those who value beauty, slow living, and the perfect Mediterranean climate.","https://images.unsplash.com/photo-1515859005217-8a1f08870f59?q=80&w=1000"]];
const TYPES = ["ENTJ","ENTP","ENFJ","ENFP","ESTJ","ESTP","ESFJ","ESFP",
               "INTJ","INTP","INFJ","INFP","ISTJ","ISTP","ISFJ","ISFP"];
function rankTop3(type) {
  const m = [type[0]==="E"?8:2, type[1]==="N"?8:2, type[2]==="T"?8:2, type[3]==="J"?8:2];
  return CITIES.map((c) => {
    const d = Math.sqrt((c[3]-m[0])**2 + (c[4]-m[1])**2 + (c[5]-m[2])**2 + (c[6]-m[3])**2);
    return { c, d, pct: Math.max(0, Math.min(100, Math.round(100 - d*5))) };
  }).sort((a,b) => a.d - b.d).slice(0,3);
}
const esc = (s) => String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;")
  .replace(/>/g,"&gt;").replace(/"/g,"&quot;");

function citySection(entry, rank, type, paid) {
  const c = entry.c;
  const bars = [["Social Energy (E/I)",c[3]],["Mental Focus (N/S)",c[4]],
                ["Logic Drive (T/F)",c[5]],["Life Structure (J/P)",c[6]]]
    .map(([label,v]) => `<div class="bar-row"><div class="bar-head"><span>${label}</span><b>${v*10}%</b></div><div class="bar"><i style="width:${v*10}%"></i></div></div>`).join("");
  const tags = [["Budget",c[7]],["Climate",c[8]],["Vibe",c[9]],
                ["Transit", c[10] ? "Car Needed" : "Walkable"]]
    .map(([label,v]) => `<div class="tag"><span>${label}</span><b>${esc(v)}</b></div>`).join("");
  const paidExtra = paid ? `
    <div class="paid-grid">
      <section><h5>Recommended Neighborhoods</h5>
        ${[["The Creative Quarter","High density of galleries, indie cafes, and late-night bookstores."],
           ["Innovation Heights","Modern lofts near tech hubs and co-working sanctuaries."],
           ["The Historic Loop","Quiet, tree-lined streets with deep roots and classic architecture."],
           ["Greenway District","Immediate access to parks, trails, and wellness centers."],
           ["The Social Hub","The heart of the city's nightlife and international dining scene."]]
          .map(([n,d]) => `<div class="mini"><b>${n}</b><p>${d}</p></div>`).join("")}
      </section>
      <section><h5>5-Step Transition Plan</h5>
        ${[["01","Cultural Immersion","Spend 72 hours in the Creative Quarter to feel the local pulse."],
           ["02","Logistics Audit","Price three neighborhoods against your real monthly budget."],
           ["03","Work Anchor","Line up the job, clients or remote setup before you sign a lease."],
           ["04","Social Seed","Join two recurring groups in your first month — consistency beats intensity."],
           ["05","90-Day Review","Re-score the city against your profile after one season of living there."]]
          .map(([n,t,d]) => `<div class="mini"><b>${n} · ${t}</b><p>${d}</p></div>`).join("")}
      </section>
    </div>` : "";
  return `<section class="rank">
    <div class="rank-head"><span class="rank-num${rank===1?" top":""}">${rank}</span>
      <div><span class="kicker">Match Rank</span><h3>${esc(c[1])}, ${esc(c[2])}</h3></div>
      ${rank===3 && !paid ? `<span class="pill">Free preview — your #3 match</span>` : ""}
    </div>
    <div class="grid">
      <div class="photo"><img src="${esc(c[12])}" alt="Best city for ${type} - ${esc(c[1])}" referrerpolicy="no-referrer">
        <div class="match"><span>Match</span><b>${entry.pct}%</b></div></div>
      <div>
        <h4 class="kicker">The Urban DNA</h4>
        <p class="desc">&ldquo;${esc(c[11])}&rdquo;</p>
        <div class="tags">${tags}</div>
      </div>
    </div>
    <div class="align"><h4 class="kicker">Personality Alignment Profile</h4>${bars}
      <div class="why"><h5>Why it works</h5><p>Your ${type} profile craves ${esc(c[9])} environments.
      ${esc(c[1])} provides the perfect balance of ${c[3]>5?"social stimulation":"peaceful sanctuary"} and
      ${c[4]>5?"intellectual growth":"practical stability"} you need to thrive.</p></div>
    </div>${paidExtra}
  </section>`;
}
function lockedSection(rank) {
  return `<section class="rank locked">
    <div class="rank-head"><span class="rank-num">${rank}</span>
      <div><span class="kicker">Match Rank</span><h3>Hidden Match</h3></div>
      <span class="pill">🔒 Premium Result — unlock #1 and #2</span>
    </div>
    <div class="locked-body"><p>Your #${rank} matched city is in the full report — name, overview,
    neighborhood picks and the relocation plan, unlocked for $9.99 one-time.</p></div>
  </section>`;
}

function renderResult(type, top3, paid, notice) {
  const free3 = top3[2].c;
  const shareCity = paid ? top3[0].c[1] : free3[1];
  const shareUrl = `https://mbticity.com/result/${type.toLowerCase()}/${free3[0]}`;
  const shareText = paid
    ? `I just found my best-fit US city! My MBTI is ${type} and my top match is ${shareCity}. Find yours at ${shareUrl}`
    : `I just took the MBTI City Match quiz! My MBTI is ${type}. My free #3 matched city is ${shareCity} — my #1 and #2 cities are still locked. Find your city match at ${shareUrl}`;
  const sections = paid
    ? citySection(top3[0],1,type,true) + citySection(top3[1],2,type,true) + citySection(top3[2],3,type,true)
    : citySection(top3[2],3,type,false) + lockedSection(1) + lockedSection(2);
  const cta = paid ? `<section class="panel"><h2>Your full report is unlocked</h2>
      <p>All three cities, neighborhood picks and the transition plan are above. Bookmark this page —
      reopening it on this device restores your report automatically.</p></section>`
    : `<section class="panel" id="unlock">
      <h2>Your #3 city is free. Unlock #1 and #2.</h2>
      <p>Free: your #3 matched city and its overview, shown above. Paid report ($9.99 one-time):
      your #1 and #2 cities in full, neighborhood picks, and the step-by-step relocation plan.
      One payment, no subscription. Taxes are calculated at checkout.</p>
      <table class="cmp">
        <tr><td>#3 matched city — ${esc(free3[1])} + overview</td><td class="free">Free ✓</td></tr>
        <tr><td>#1 matched city in full</td><td>🔒 In report</td></tr>
        <tr><td>#2 matched city in full</td><td>🔒 In report</td></tr>
        <tr><td>Neighborhood picks per city</td><td>🔒 In report</td></tr>
        <tr><td>Step-by-step relocation plan</td><td>🔒 In report</td></tr>
      </table>
      <p><button id="checkout-btn" class="btn">Unlock my #1 and #2 cities — $9.99</button></p>
      <p id="checkout-msg" aria-live="polite"></p>
      <p class="small">Secure checkout by Waffo Pancake. Already paid? Open the report link from
      after checkout on this device, or email <a href="mailto:support@mbticity.com">support@mbticity.com</a>
      with your Waffo order ID and we'll sort it out.</p>
    </section>`;
  return `<!DOCTYPE html><html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Your MBTI City Matches — #3 Free, Unlock #1 and #2 | MBTI City</title>
<meta name="description" content="See your #3 matched US city free. Unlock your #1 and #2 cities, neighborhood picks and the relocation plan in the full report ($9.99 one-time).">
<meta name="robots" content="noindex, follow">
<link rel="canonical" href="${shareUrl}">
<meta property="og:title" content="Your MBTI City Matches — #3 Free, Unlock #1 and #2 | MBTI City">
<meta property="og:description" content="See your #3 matched US city free. Unlock your #1 and #2 cities in the full report.">
<meta property="og:url" content="${shareUrl}">
<link rel="icon" href="/favicon.ico">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-T558GYCV8H"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag('js',new Date());gtag('config','G-T558GYCV8H');</script>
<script>if(location.hostname==="mbticity.com"||location.hostname==="www.mbticity.com"){(function(c,l,a,r,i,t,y){c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);})(window,document,"clarity","script","zk6o22tvy5");}</script>
<style>
body{margin:0;background:#060e20;color:#eef2fb;font-family:Manrope,system-ui,-apple-system,sans-serif;line-height:1.6}
a{color:#cafd00} header{display:flex;justify-content:space-between;align-items:center;padding:20px 6vw}
.logo{font-family:Newsreader,Georgia,serif;font-style:italic;font-weight:800;font-size:38px;color:#fff;text-decoration:none}
.logo span{color:#cafd00} nav a{color:#bcc8e2;text-decoration:none;margin-left:22px;font-size:14px}
main{max-width:1024px;margin:0 auto;padding:24px 24px 80px}
.hero{text-align:center;margin:40px 0 70px}.badge{display:inline-block;padding:6px 16px;border-radius:999px;background:rgba(202,253,0,.1);border:1px solid rgba(202,253,0,.2);color:#cafd00;font-size:11px;font-weight:700;letter-spacing:.2em;text-transform:uppercase}
h1{font-family:Newsreader,Georgia,serif;font-style:italic;font-size:clamp(44px,8vw,72px);line-height:1.05;margin:22px 0}
h1 b{font-family:Manrope,system-ui,sans-serif;font-style:normal;color:#cafd00}
.notice{max-width:760px;margin:0 auto 40px;padding:16px 22px;border-radius:16px;background:rgba(255,190,0,.1);border:1px solid rgba(255,190,0,.4);color:#ffe1a8}
.rank{margin:0 0 110px}.rank-head{display:flex;align-items:baseline;gap:24px;border-bottom:1px solid rgba(255,255,255,.08);padding-bottom:28px;margin-bottom:44px;flex-wrap:wrap}
.rank-num{font-family:Newsreader,Georgia,serif;font-style:italic;font-weight:900;font-size:clamp(80px,14vw,150px);line-height:.9;color:rgba(255,255,255,.08)}
.rank-num.top{color:#cafd00}.kicker{color:#cafd00;font-family:ui-monospace,monospace;font-size:11px;text-transform:uppercase;letter-spacing:.4em}
.rank h3{font-size:clamp(32px,6vw,56px);font-weight:900;text-transform:uppercase;letter-spacing:-.02em;margin:6px 0 0}
.pill{margin-left:auto;padding:10px 20px;border-radius:999px;background:rgba(202,253,0,.1);border:1px solid rgba(202,253,0,.2);color:#cafd00;font-size:10px;font-weight:700;letter-spacing:.1em;text-transform:uppercase}
.grid{display:grid;grid-template-columns:1.4fr 1fr;gap:48px}@media(max-width:820px){.grid{grid-template-columns:1fr}}
.photo{position:relative;border-radius:36px;overflow:hidden;aspect-ratio:16/10}.photo img{width:100%;height:100%;object-fit:cover;display:block}
.match{position:absolute;top:24px;right:24px;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.25);border-radius:16px;padding:12px 18px;text-align:center}
.match span{display:block;font-size:10px;letter-spacing:.15em;text-transform:uppercase;color:rgba(255,255,255,.7)}
.match b{font-size:26px;color:#cafd00}.desc{font-family:Newsreader,Georgia,serif;font-style:italic;font-size:clamp(24px,3.4vw,36px);line-height:1.15}
.tags{display:grid;grid-template-columns:1fr 1fr;gap:14px}.tag{padding:22px;border-radius:24px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.06)}
.tag span{display:block;font-size:10px;letter-spacing:.15em;text-transform:uppercase;color:rgba(255,255,255,.4);margin-bottom:6px}
.tag b{font-size:18px;text-transform:capitalize}
.align{margin-top:52px;padding:40px;border-radius:40px;background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.06)}
.bar-row{margin:18px 0}.bar-head{display:flex;justify-content:space-between;font-family:ui-monospace,monospace;font-size:12px;text-transform:uppercase;letter-spacing:.1em}
.bar-head span{color:rgba(255,255,255,.6)}.bar-head b{color:#cafd00}
.bar{height:8px;border-radius:999px;background:rgba(255,255,255,.06);overflow:hidden;margin-top:8px}
.bar i{display:block;height:100%;background:linear-gradient(90deg,rgba(202,253,0,.25),#cafd00)}
.why{margin-top:32px;padding:28px;border-radius:24px;background:#060e20;border:1px solid rgba(255,255,255,.06)}
.locked-body{padding:44px;border-radius:36px;background:rgba(255,255,255,.03);border:1px dashed rgba(202,253,0,.3);color:#bcc8e2;font-size:18px}
.paid-grid{display:grid;grid-template-columns:1fr 1fr;gap:40px;margin-top:48px}@media(max-width:820px){.paid-grid{grid-template-columns:1fr}}
.mini{padding:16px 20px;border-radius:18px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.06);margin:12px 0}
.mini b{color:#cafd00}.mini p{margin:4px 0 0;color:#9fb0cf;font-size:14px}
.panel{max-width:860px;margin:56px auto;padding:36px;border-radius:28px;background:rgba(255,255,255,.05);border:1px solid rgba(202,253,0,.25)}
.panel h2{margin-top:0;font-size:30px}.cmp{width:100%;border-collapse:collapse;margin:20px 0}
.cmp td{padding:11px 14px;border-bottom:1px solid rgba(255,255,255,.12)}.cmp td:last-child{text-align:right;color:#8b94ad;font-weight:700}
.cmp td.free{color:#cafd00}.btn{background:#cafd00;color:#1c2a00;font-weight:800;padding:16px 32px;border:0;border-radius:999px;cursor:pointer;font-size:16px}
.btn:disabled{opacity:.6}.btn-ghost{background:transparent;color:#cafd00;border:1.5px solid #cafd00}
.small{font-size:13px;color:#9fb0cf}.share-row{display:flex;gap:12px;flex-wrap:wrap;margin-top:16px}
input[type=email]{padding:13px 18px;border-radius:999px;border:1px solid rgba(255,255,255,.3);background:rgba(255,255,255,.06);color:#fff;min-width:260px;font-size:15px}
footer{text-align:center;color:#8b94ad;font-size:13px;padding:40px 24px}footer a{color:#bcc8e2;margin:0 10px}
</style></head><body>
<header><a class="logo" href="/">MBTI<span>City</span></a>
<nav><a href="/quiz/">Quiz</a><a href="/mbti-types/">Types</a><a href="/pricing/">Pricing</a></nav></header>
<main>
<div class="hero"><span class="badge">Analysis Complete: ${type} Profile</span>
<h1>Your Top<br><b>Matches</b></h1>
<p>${paid ? "Your full report is unlocked — all three cities in full."
          : `Your #3 matched city is free below. Unlock your #1 and #2 cities in the full report.`}</p></div>
${notice ? `<div class="notice">${esc(notice)}</div>` : ""}
<div id="restore-note"></div>
${sections}
${cta}
<section class="panel"><h2>Before you pack a bag</h2>
<p>${esc(shareCity)} fits your wiring — now check it fits your wallet. <a href="https://citycost.app/relocation-cost-calculator">Price the actual move on CityCost</a> (deposits, lease overlap, what your salary needs to be there), and for a second opinion from a completely different angle, <a href="https://realzodiactest.com/zodiac-city-match/">see which city your zodiac sign picks</a>. When type and sign agree, pay attention.</p></section>
<section class="panel"><h2>Share your match</h2>
<p>${paid ? `Your top match is ${esc(shareCity)}.` : `Your free #3 matched city is ${esc(shareCity)} — your #1 and #2 cities stay locked.`}</p>
<div class="share-row">
<button class="btn" id="share-x">Share on X</button>
<button class="btn btn-ghost" id="share-fb">Share on Facebook</button>
<button class="btn btn-ghost" id="share-copy">Copy Link</button>
<button class="btn btn-ghost" id="share-png">Download share card (PNG)</button>
</div><p id="share-msg" aria-live="polite"></p>
<h3 style="margin-top:34px">Get city-match tips by email</h3>
<p class="small">One short email when we publish a new city guide or relocation checklist. No spam, no selling your address.</p>
<form id="email-form"><p><input type="email" name="email" required placeholder="you@example.com" autocomplete="email">
<button class="btn btn-ghost" type="submit">Email me</button></p>
<label class="small"><input type="checkbox" name="optin" required> Yes, email me city-match tips. I agree to the
<a href="/privacy/">Privacy Policy</a>. We store your email address only to send these emails, and you can unsubscribe anytime by replying to any email.</label>
<p id="email-msg" aria-live="polite"></p></form>
</section>
</main>
<footer><a href="/quiz/">City Match Quiz</a>·<a href="/pricing/">Pricing</a>·<a href="/blog/">Blog</a>·<a href="/methodology/">Methodology</a>·<a href="/terms/">Terms</a>·<a href="/privacy/">Privacy</a>
<p>&copy; 2026 Urban Soul Match. MBTI&reg; is a registered trademark of its respective owner; this is an independent product, not affiliated with or endorsed by that owner.</p></footer>
<script>
(function(){
  var TYPE=${JSON.stringify(type)}, PAID=${paid ? "true" : "false"};
  var SHARE_URL=${JSON.stringify(shareUrl)}, SHARE_TEXT=${JSON.stringify(shareText)};
  var SHARE_CITY=${JSON.stringify(shareCity)};
  var params=new URLSearchParams(location.search);
  if(PAID && params.get("token")){
    try{ localStorage.setItem("mbti_report_token_"+TYPE, params.get("token")); }catch(e){}
    if(window.gtag) gtag("event","purchase",{value:9.99,currency:"USD",items:[{item_name:"Urban Soul Match Relocation Report - "+TYPE}]});
  }
  if(!PAID){
    var tok=null; try{ tok=localStorage.getItem("mbti_report_token_"+TYPE); }catch(e){}
    if(tok && params.get("paid")!=="1"){
      location.replace(location.pathname+"?paid=1&token="+encodeURIComponent(tok));
      return;
    }
    // Pre-fix buyers only have the old unlocked_<TYPE>_<city> flag and no
    // token to verify server-side; point them at support instead of
    // trusting a forgeable flag.
    try{
      for(var i=0;i<localStorage.length;i++){
        var k=localStorage.key(i);
        if(k && k.indexOf("unlocked_"+TYPE+"_")===0 && localStorage.getItem(k)==="true"){
          document.getElementById("restore-note").innerHTML=
            "<div class='notice'>You unlocked this report on this device before our result-page upgrade. "+
            "To restore it, open the report link from after checkout, or email "+
            "<a href='mailto:support@mbticity.com'>support@mbticity.com</a> with your Waffo order ID.</div>";
          break;
        }
      }
    }catch(e){}
  }
  var btn=document.getElementById("checkout-btn");
  if(btn) btn.addEventListener("click",function(){
    btn.disabled=true;
    var msg=document.getElementById("checkout-msg"); msg.textContent="Opening secure checkout…";
    if(window.gtag) gtag("event","begin_checkout",{value:9.99,currency:"USD",items:[{item_name:"Urban Soul Match Relocation Report - "+TYPE}]});
    fetch("/result/checkout",{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({mbti:TYPE})})
      .then(function(r){ return r.json().then(function(d){ return {ok:r.ok,d:d}; }); })
      .then(function(x){
        if(x.ok && x.d && x.d.checkoutUrl){ location.href=x.d.checkoutUrl; return; }
        throw new Error((x.d&&x.d.error&&x.d.error.message)||"Checkout is temporarily unavailable. Please try again in a moment.");
      })
      .catch(function(e){ btn.disabled=false; msg.textContent=e.message; });
  });
  function toast(t){ document.getElementById("share-msg").textContent=t; }
  document.getElementById("share-x").addEventListener("click",function(){
    window.open("https://twitter.com/intent/tweet?text="+encodeURIComponent(SHARE_TEXT),"_blank"); });
  document.getElementById("share-fb").addEventListener("click",function(){
    window.open("https://www.facebook.com/sharer/sharer.php?u="+encodeURIComponent(SHARE_URL),"_blank"); });
  document.getElementById("share-copy").addEventListener("click",function(){
    if(navigator.clipboard) navigator.clipboard.writeText(SHARE_URL).then(function(){ toast("Link copied!"); }); });
  document.getElementById("share-png").addEventListener("click",function(){
    var c=document.createElement("canvas"); c.width=1080; c.height=1350;
    var x=c.getContext("2d");
    x.fillStyle="#060e20"; x.fillRect(0,0,1080,1350);
    x.strokeStyle="rgba(202,253,0,.5)"; x.lineWidth=4; x.strokeRect(48,48,984,1254);
    x.textAlign="center"; x.fillStyle="#cafd00"; x.font="700 40px system-ui,sans-serif";
    x.fillText("MY MBTI CITY MATCH",540,240);
    x.fillStyle="#ffffff"; x.font="800 240px system-ui,sans-serif"; x.fillText(TYPE,540,520);
    x.font="600 54px system-ui,sans-serif"; x.fillStyle="#eaffae";
    x.fillText(PAID?("#1 match: "+SHARE_CITY):("#3 match (free): "+SHARE_CITY),540,680);
    x.font="500 44px system-ui,sans-serif"; x.fillStyle="#bcc8e2";
    x.fillText(PAID?"All three cities unlocked.":"#1 and #2 are locked in my report…",540,800);
    x.fillText("Which US city fits you?",540,900);
    x.font="700 46px system-ui,sans-serif"; x.fillStyle="#cafd00"; x.fillText("mbticity.com/quiz",540,1150);
    var a=document.createElement("a");
    a.download="mbticity-"+TYPE.toLowerCase()+"-share.png"; a.href=c.toDataURL("image/png"); a.click();
    toast("Share card downloaded — post it anywhere.");
  });
  document.getElementById("email-form").addEventListener("submit",function(e){
    e.preventDefault();
    var f=e.target, msg=document.getElementById("email-msg"); msg.textContent="Saving…";
    fetch("/api/email-capture",{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({email:f.email.value,optIn:f.optin.checked,source:"result",type:TYPE})})
      .then(function(r){ return r.json(); })
      .then(function(d){ msg.textContent=d.ok?"Saved — check your inbox soon.":"Could not save: "+(d.error||"try again"); })
      .catch(function(){ msg.textContent="Could not save right now. Please try again."; });
  });
})();
</script>
</body></html>`;
}

async function handleResult(request, url) {
  const parts = url.pathname.split("/").filter(Boolean); // ["result", type?, city?]
  const type = (parts[1] || "").toUpperCase();
  if (!TYPES.includes(type)) return Response.redirect("https://mbticity.com/quiz/", 302);
  const top3 = rankTop3(type);
  const freeSlug = top3[2].c[0];
  const paidParam = url.searchParams.get("paid") === "1";
  const token = url.searchParams.get("token");
  let paid = false, notice = "";
  if (paidParam && token) {
    try {
      // Same-zone subrequest bypasses Workers and hits the legacy app.
      const verify = await fetch("https://mbticity.com/api/report?token=" + encodeURIComponent(token),
        { headers: { accept: "application/json" } });
      const data = await verify.json().catch(() => null);
      paid = !!(verify.ok && data && data.status === "paid");
    } catch { paid = false; }
    if (!paid) notice = "We couldn't verify that payment link yet. If you just paid, wait a minute and refresh — " +
      "if it still isn't unlocked, email support@mbticity.com with your Waffo order ID.";
  } else if (paidParam) {
    notice = "That payment link is missing its verification token. Open the full report link from after checkout, " +
      "or email support@mbticity.com with your Waffo order ID.";
  }
  // Address bar must only ever carry the free #3 slug (token preserved).
  if (parts[2] !== freeSlug) {
    const qs = paidParam ? "?paid=1" + (token ? "&token=" + encodeURIComponent(token) : "") : "";
    return Response.redirect(`https://mbticity.com/result/${type.toLowerCase()}/${freeSlug}${qs}`, 302);
  }
  return new Response(renderResult(type, top3, paid, notice), {
    headers: { "content-type": "text/html; charset=utf-8", "cache-control": "private, no-store" },
  });
}

async function handleCheckout(request, env) {
  const json = (obj, status) => new Response(JSON.stringify(obj),
    { status, headers: { "content-type": "application/json", "cache-control": "no-store" } });
  if (request.method !== "POST") return json({ error: { message: "method not allowed" } }, 405);
  let data;
  try { data = await request.json(); } catch { return json({ error: { message: "invalid json" } }, 400); }
  const type = String(data.mbti || "").toUpperCase();
  if (!TYPES.includes(type)) return json({ error: { message: "invalid type" } }, 400);
  const top1 = rankTop3(type)[0].c;
  // Forward to the legacy checkout with the #1 city resolved server-side;
  // the browser only ever sends the type. Price is set by the legacy
  // worker ($9.99 one-time) and is not touched here.
  const origin = await fetch("https://mbticity.com/api/checkout", {
    method: "POST",
    headers: { "Content-Type": "application/json", accept: "application/json" },
    body: JSON.stringify({ mbti: type, cityId: top1[0], cityName: top1[1] }),
  });
  const body = await origin.text();
  if (origin.ok) {
    try {
      const parsed = JSON.parse(body);
      if (parsed && parsed.checkoutUrl) {
        const opaque = parsed.id || parsed.checkoutId || parsed.checkout_id || parsed.checkoutUrl;
        const orderId = await sha256Base64Url(opaque);
        const props = {
          plan_id: parsed.plan_id || parsed.plan || "report",
          offer_id: parsed.offer_id || "report",
          provider: parsed.provider || "waffo",
          order_id: orderId,
        };
        await recordServerEvent(env, { name: "checkout_started", path: "/result", props, request });
      }
    } catch {}
  }
  return new Response(body, { status: origin.status,
    headers: { "content-type": origin.headers.get("content-type") || "application/json",
               "cache-control": "no-store" } });
}

async function handleBundle(request, url) {
  // Scrub the 50-city score table from the old app bundle so the ranking
  // cannot be derived from frontend data. The quiz only needs the type
  // (result is computed server-side); /city/* detail pages keep the
  // original bundle for their alignment bars.
  const origin = await fetch(request);
  const referer = request.headers.get("referer") || "";
  if (!origin.ok || referer.includes("/city/")) return origin;
  let js = await origin.text();
  js = js.replace(/mbti_scores:\{E:[\d.]+,N:[\d.]+,T:[\d.]+,J:[\d.]+\}/g,
                  "mbti_scores:{E:5,N:5,T:5,J:5}");
  const headers = new Headers(origin.headers);
  headers.delete("content-length"); headers.delete("content-encoding"); headers.delete("etag");
  headers.set("cache-control", "private, max-age=0, must-revalidate");
  headers.set("vary", "Referer");
  return new Response(js, { status: origin.status, headers });
}


function applyCsp(response) {
  const ct = response.headers.get("content-type") || "";
  if (!ct.includes("text/html")) return response;
  const headers = new Headers(response.headers);
  headers.set("Content-Security-Policy", mergeCsp(headers.get("Content-Security-Policy")));
  return new Response(response.body, { status: response.status, statusText: response.statusText, headers });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/api/_site/events") return handleSiteEventsRequest(request, env);
    if (url.pathname === "/api/email-capture") {
      const json = (obj, status) => new Response(JSON.stringify(obj),
        { status, headers: { "content-type": "application/json" } });
      if (request.method !== "POST") return json({ ok: false, error: "method not allowed" }, 405);
      let data;
      try { data = await request.json(); } catch { return json({ ok: false, error: "invalid json" }, 400); }
      const email = String(data.email || "").trim().toLowerCase();
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email) || email.length > 254)
        return json({ ok: false, error: "invalid email" }, 400);
      if (data.optIn !== true) return json({ ok: false, error: "opt-in required" }, 400);
      const source = String(data.source || "site").slice(0, 64);
      const type = /^[A-Za-z]{4}$/.test(String(data.type || "")) ? String(data.type).toUpperCase() : null;
      await env.EMAILS.put("email:" + email, JSON.stringify({
        email, optIn: true, source, type, ts: new Date().toISOString(),
      }));
      return json({ ok: true }, 200);
    }
    if (url.pathname === "/result/checkout") return handleCheckout(request, env);
    if (url.pathname.startsWith("/result/") || url.pathname === "/result") return applyCsp(await handleResult(request, url));
    if (/^\/assets\/index-[^/]+\.js$/.test(url.pathname)) return handleBundle(request, url);
    if (PATCH_ROUTES.some((p) => url.pathname.startsWith(p))) {
      // Subrequest to same zone bypasses Workers and hits the old app origin.
      const origin = await fetch(request);
      const ct = origin.headers.get("content-type") || "";
      if (!ct.includes("text/html")) return origin;
      // Old app ships an unguarded Clarity loader (same ID); swap it for a
      // hostname-guarded one so it only runs on apex/www.
      const CLARITY = `<script>if(location.hostname==="mbticity.com"||location.hostname==="www.mbticity.com"){(function(c,l,a,r,i,t,y){c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);})(window,document,"clarity","script","zk6o22tvy5");}</script>`;
      let htmlText = await origin.text();
      htmlText = htmlText.replace(/<script[^>]*>\s*\(function\(c,l,a,r,i,t,y\)[\s\S]*?zk6o22tvy5"\);\s*<\/script>/, CLARITY);
      // Semrush 2026-12-30: drop any structured data carrying an invalid
      // aggregateRating.ratingCount (no real reviews exist, so no rating
      // schema may ship) and the legacy shell comment that contains a
      // literal title tag and confuses crawlers.
      htmlText = htmlText.replace(/<!--[\s\S]*?-->/g, (m) => m.includes("<title>") ? "" : m);
      htmlText = htmlText.replace(/<script type="application\/ld\+json">[\s\S]*?<\/script>/g,
        (m) => (m.includes("aggregateRating") || m.includes("ratingCount")) ? "" : m);
      htmlText = applyPrerender(htmlText, url.pathname);
      const headers = new Headers(origin.headers);
      headers.delete("content-length"); headers.delete("content-encoding"); headers.delete("etag");
      const page = new Response(htmlText, { status: origin.status, headers });
      // Canonical/og:url always point at the trailing-slash final URL
      // (the sitemap form), even when the legacy app was reached via the
      // no-slash variant — both serve 200, so without this the two forms
      // self-canonicalise as duplicates (GSC redirect/duplicate noise).
      const canonPath = url.pathname.endsWith("/") ? url.pathname : url.pathname + "/";
      const selfUrl = "https://mbticity.com" + canonPath;
      return applyCsp(new HTMLRewriter()
        .on('link[rel="canonical"]', {
          element(el) { el.setAttribute("href", selfUrl); },
        })
        .on('meta[property="og:url"]', {
          element(el) { el.setAttribute("content", selfUrl); },
        })
        .on("a[href]", {
          // Legacy-app content (blog articles, footer) links to no-slash
          // forms: /mbti/enfp 307-redirects to /mbti/enfp/ and the old
          // routes duplicate their slash form. Rewrite internal page
          // links to the trailing-slash final URL so crawlers are never
          // fed a redirecting/duplicate URL.
          element(el) {
            const href = el.getAttribute("href") || "";
            if (/^\/(quiz|pricing|blog|methodology|terms|privacy)$/.test(href) ||
                /^\/(mbti|blog)\/[a-z0-9-]+$/.test(href)) {
              el.setAttribute("href", href + "/");
            }
          },
        })
        .on("body", {
          element(el) {
            el.append(PATCH, { html: true });
          },
        })
        .transform(page));
    }
    const asset = await env.ASSETS.fetch(request);
    if (asset.status !== 404 || !url.pathname.startsWith("/assets/")) return applyCsp(asset);
    return fetch(request); // legacy bundle/css under /assets/*
  },
};
