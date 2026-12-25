// mbticity-tools: serves new static pages; proxies old-app routes and
// patches the paywall logic/copy (old React app has no source here).
// Pricing logic (2026-12-25, Alexander): free = #3 matched city shown in
// full; paid $9.99 report unlocks #1 and #2 in full + neighborhoods + plan.
// The old app shows #1 free and blurs #2/#3, and the result URL slug is the
// personal #1 city, so the injected script reorders/masks the result list
// (free #3 first, #1/#2 blurred "Hidden Match"), masks title/meta city
// name while locked, and restores everything once unlocked (paid state is
// detected from the app revealing the #2 name). Checkout is untouched.
const PATCH = `<script>
(function(){
  var FREE_PAID = "Free: your #3 matched city and its overview, shown above. " +
    "Paid report ($9.99 one-time): your #1 and #2 cities in full, neighborhood picks, " +
    "and the step-by-step relocation plan.";
  var TEXT_NODES = [
    ["The top-ranked city and its overview are available free of charge.",
     "Your third-ranked (#3) city and its overview are available free of charge; your #1 and #2 cities stay locked until you purchase the Report."],
    ["unlocks the remaining ranked cities in full",
     "unlocks your #1 and #2 ranked cities in full"],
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
  function rankSections(){
    var wrap=null;
    document.querySelectorAll("div").forEach(function(d){
      if(!wrap && (d.className||"").indexOf("space-y-32")>-1 && d.children.length>=3) wrap=d;
    });
    if(!wrap) return null;
    var byRank={};
    Array.prototype.forEach.call(wrap.children,function(sec){
      var span=sec.querySelector("span");
      var r=span ? span.textContent.trim() : "";
      if(["1","2","3"].indexOf(r)>-1) byRank[r]=sec;
    });
    return (byRank["1"]&&byRank["2"]&&byRank["3"]) ? {wrap:wrap,byRank:byRank} : null;
  }
  function cityNameFromImg(sec){
    var img=sec.querySelector("img");
    var alt=img ? (img.getAttribute("alt")||"") : "";
    var i=alt.lastIndexOf(" - ");
    return i>-1 ? alt.slice(i+3).trim() : "";
  }
  function maskTitle(on){
    var KEY="mbtiTitleMasked";
    if(on){
      if(!document.documentElement.dataset[KEY]){
        document.documentElement.dataset[KEY]=document.title;
      }
      var generic="Your MBTI City Matches \\u2014 #3 Free, Unlock #1 and #2 | Urban Soul Match";
      if(document.title!==generic) document.title=generic;
      document.querySelectorAll("meta[name='description'],meta[property='og:title'],meta[property='og:description'],meta[name='twitter:title'],meta[name='twitter:description']").forEach(function(m){
        var c=m.getAttribute("content")||"";
        if(/best city|top match|#1 match/i.test(c)){
          var nc="See your #3 matched US city free. Unlock your #1 and #2 cities, neighborhood picks and the relocation plan in the full report ($9.99 one-time).";
          if(c!==nc) m.setAttribute("content",nc);
        }
      });
      var og=document.querySelector("meta[property='og:image']");
      if(og && og.getAttribute("content")) og.setAttribute("content","");
    } else if(document.documentElement.dataset[KEY]){
      if(document.title.indexOf("#3 Free")>-1) document.title=document.documentElement.dataset[KEY];
      delete document.documentElement.dataset[KEY];
    }
  }
  function patchResult(){
    if(location.pathname.indexOf("/result/")!==0 && location.pathname.indexOf("/city/")!==0) return;
    var found=rankSections();
    if(!found) return;
    var wrap=found.wrap, s1=found.byRank["1"], s2=found.byRank["2"], s3=found.byRank["3"];
    var h1=s1.querySelector("h3"), h2=s2.querySelector("h3"), h3=s3.querySelector("h3");
    var unlocked = h2 && h2.textContent.trim()!=="Hidden Match";
    if(unlocked){
      // paid: restore names, blur, order, title
      if(h1 && h1.textContent.trim()==="Hidden Match" && s1.dataset.cityName) setText(h1,s1.dataset.cityName);
      [s1,s3].forEach(function(sec){
        var body=sec.children[1];
        if(body && body.dataset.masked){ body.style.filter=""; body.style.opacity=""; body.style.pointerEvents=""; body.style.userSelect=""; body.style.transform=""; delete body.dataset.masked; }
      });
      var badge=s1.querySelector("[data-lock-badge]");
      if(badge) badge.remove();
      var order=[s1,s2,s3];
      if(wrap.children[0]!==s1) order.forEach(function(sec){ wrap.appendChild(sec); });
      maskTitle(false);
      return;
    }
    // locked: free #3 first and revealed; #1/#2 hidden + blurred
    if(h3 && h3.textContent.trim()==="Hidden Match"){
      var n3=s3.dataset.cityName || cityNameFromImg(s3);
      if(n3){ s3.dataset.cityName=n3; setText(h3,n3); }
    }
    var b3=s3.children[1];
    if(b3 && !b3.dataset.revealed){
      b3.style.filter="none"; b3.style.opacity="1"; b3.style.pointerEvents="auto";
      b3.style.userSelect="auto"; b3.style.transform="none"; b3.dataset.revealed="1";
    }
    s3.querySelectorAll("div,span").forEach(function(el){
      if(el.children.length===0 && el.textContent.trim()==="Premium Result") setText(el,"Free preview \\u2014 your #3 match");
    });
    if(h1 && h1.textContent.trim()!=="Hidden Match"){
      s1.dataset.cityName=h1.textContent.trim();
      setText(h1,"Hidden Match");
    }
    var img1=s1.querySelector("img");
    if(img1 && img1.getAttribute("alt")) img1.setAttribute("alt","");
    var b1=s1.children[1];
    if(b1 && !b1.dataset.masked){
      b1.style.filter="blur(60px) grayscale(1)"; b1.style.opacity="0.2";
      b1.style.pointerEvents="none"; b1.style.userSelect="none"; b1.style.transform="scale(0.95)";
      b1.dataset.masked="1";
    }
    if(!s1.querySelector("[data-lock-badge]")){
      var head=s1.children[0];
      if(head){
        var badge=document.createElement("div");
        badge.setAttribute("data-lock-badge","1");
        badge.textContent="\\uD83D\\uDD12 Premium Result \\u2014 unlock #1 and #2";
        badge.style.cssText="margin-left:auto;padding:12px 24px;border-radius:999px;background:rgba(202,253,0,0.1);border:1px solid rgba(202,253,0,0.2);color:#cafd00;font-size:10px;font-weight:700;letter-spacing:0.1em;text-transform:uppercase";
        head.appendChild(badge);
      }
    }
    if(wrap.children[0]!==s3){ [s3,s1,s2].forEach(function(sec){ wrap.appendChild(sec); }); }
    maskTitle(true);
  }
  function patch(){ patchCopy(); patchResult(); }
  patch();
  new MutationObserver(patch).observe(document.documentElement,{childList:true,subtree:true});
  setInterval(patch,1500);
})();
</script>`;

const PATCH_ROUTES = ["/result/", "/city/", "/pricing", "/quiz", "/blog", "/terms"];

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (PATCH_ROUTES.some((p) => url.pathname.startsWith(p))) {
      // Subrequest to same zone bypasses Workers and hits the old app origin.
      const origin = await fetch(request);
      const ct = origin.headers.get("content-type") || "";
      if (!ct.includes("text/html")) return origin;
      return new HTMLRewriter()
        .on("body", {
          element(el) {
            el.append(PATCH, { html: true });
          },
        })
        .transform(origin);
    }
    return env.ASSETS.fetch(request);
  },
};
