// mbticity-tools: serves new static pages; proxies old-app routes and
// patches the paywall logic/copy (old React app has no source here).
// Pricing logic (2026-12-25, Alexander): free = #3 matched city shown in
// full; paid $9.99 report unlocks #1 and #2 in full + neighborhoods + plan.
// The old app shows #1 free and blurs #2/#3, and the result URL slug is the
// personal #1 city, so the injected script reorders/masks the result list
// (free #3 first, #1/#2 blurred "Hidden Match"), masks title/meta city
// name while locked, and restores everything once unlocked (paid state is
// detected from the app revealing the #2 name). Checkout is untouched.
// Share guard (2026-12-29): the old app's X share text names the paid #1
// city and its share buttons copy the result URL (slug = #1 city id), so a
// free user could self-expose the paid answer by sharing. The injected
// script intercepts those buttons and shares only type + free #3 city
// (slug swapped to the #3 id); paid users may share their #1.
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
  // One brand, one home: old-app logo ("UrbanSoul") becomes the big bold
  // MBTI City logo, and any link to "/" does a full navigation to the new
  // homepage instead of the SPA's old home screen.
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
  // ---- 2026-12-29 additions: quiz micro-feedback, pricing comparison,
  // result share-card PNG + report preview + email capture ----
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
    var CHEERS=["Got it \\u2014 keep going.","Noted. Your pattern is forming.","Good, honest answers make better matches.","Locked in."];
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
        var m=(sp.textContent||"").match(/(\\d+)% Complete/);
        if(m) pct=parseInt(m[1],10);
      });
      var msg;
      if(pct>=85) msg="Almost there \\u2014 your cities are nearly ranked.";
      else if(pct>=60) msg="Over halfway \\u2014 the match is sharpening.";
      else if(pct>=35) msg="A third done \\u2014 keep answering honestly.";
      else if(pct>=10) msg="Good start \\u2014 first instinct is usually right.";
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
      ["Neighborhood picks per city","\\u2014","Included"],
      ["Step-by-step relocation plan","\\u2014","Included"],
      ["Subscription / auto-renewal","None","None \\u2014 one-time"],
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
      "<p style='color:#bcc8e2;margin:0 0 18px'>Your #3 city is always free. The report unlocks #1 and #2 \\u2014 one payment, no subscription. Taxes calculated at checkout.</p>"+
      "<table style='width:100%;border-collapse:collapse;font-size:15px'><tr>"+
      "<th style='padding:10px 14px;text-align:left;border-bottom:2px solid rgba(202,253,0,.4)'>What you get</th>"+
      "<th style='padding:10px 14px;border-bottom:2px solid rgba(202,253,0,.4)'>Free</th>"+
      "<th style='padding:10px 14px;border-bottom:2px solid rgba(202,253,0,.4);color:#cafd00'>Report $9.99</th></tr>"+trs+"</table>"+
      "<p style='margin:18px 0 0'><a href='/quiz' style='display:inline-block;background:#cafd00;color:#1c2a00;font-weight:800;padding:14px 28px;border-radius:999px;text-decoration:none'>Take the free quiz</a></p>";
    insertPanel(el);
  }
  function freeCityName(){
    var found=rankSections();
    if(found){
      var h=found.byRank["3"].querySelector("h3");
      if(h && h.textContent.trim()!=="Hidden Match") return h.textContent.trim();
    }
    return "";
  }
  // ---- share guard: never let a locked (free) result share the paid #1
  // city name or the #1 slug. Paid = app revealed the #2 name (same signal
  // as patchResult); anything ambiguous fails closed to #3 / /quiz.
  var CITY_IDS = {"New York City":"nyc","San Francisco":"san-francisco","Austin":"austin","Seattle":"seattle","Portland":"portland","Los Angeles":"los-angeles","Chicago":"chicago","Boston":"boston","Denver":"denver","Miami":"miami","Nashville":"nashville","Washington":"washington-dc","New Orleans":"new-orleans","Charlotte":"charlotte","Salt Lake City":"salt-lake-city","Atlanta":"atlanta","San Diego":"san-diego","Minneapolis":"minneapolis","Las Vegas":"las-vegas","Santa Fe":"santa-fe","Boulder":"boulder","Savannah":"savannah","Raleigh":"raleigh","Honolulu":"honolulu","Pittsburgh":"pittsburgh","Asheville":"asheville","Philadelphia":"philadelphia","Detroit":"detroit","Dallas":"dallas","Phoenix":"phoenix","St. Louis":"st-louis","San Antonio":"san-antonio","Columbus":"columbus","Indianapolis":"indianapolis","Madison":"madison","Omaha":"omaha","Boise":"boise","Burlington":"burlington","Charleston":"charleston","Richmond":"richmond","Providence":"providence","Anchorage":"anchorage","Tucson":"tucson","Ann Arbor":"ann-arbor","Reno":"reno","Bend":"bend","Oklahoma City":"oklahoma-city","Memphis":"memphis","Palo Alto":"palo-alto","Santa Barbara":"santa-barbara"};
  function shareInfo(){
    patchResult(); // mask/reveal state must be current before reading names
    var parts=location.pathname.split("/");
    var type=(parts[2]||"").toUpperCase();
    if(!/^[A-Z]{4}$/.test(type)) type="";
    var found=rankSections(), unlocked=false, name1="", name3=freeCityName();
    if(found){
      var h1=found.byRank["1"].querySelector("h3");
      var h2=found.byRank["2"].querySelector("h3");
      unlocked=!!(h2 && h2.textContent.trim() && h2.textContent.trim()!=="Hidden Match");
      if(unlocked && h1 && h1.textContent.trim()!=="Hidden Match") name1=h1.textContent.trim();
    }
    var url, text;
    if(unlocked && name1){
      url=location.origin+location.pathname; // strip ?paid/token query
      text="I just found my best-fit US city!"+(type?(" My MBTI is "+type):"")+
        " and my top match is "+name1+". Find yours at "+url;
    } else {
      var id3=name3?CITY_IDS[name3]:null;
      url=(type&&id3)?("https://mbticity.com/result/"+type.toLowerCase()+"/"+id3)
                      :"https://mbticity.com/quiz";
      text="I just took the MBTI City Match quiz!"+(type?(" My MBTI is "+type+"."):"")+
        (name3?(" My free #3 matched city is "+name3+" \\u2014 my #1 and #2 cities are still locked."):"")+
        " Find your city match at "+url;
    }
    return {url:url,text:text};
  }
  if(!window.__mbtiShareGuard){
    window.__mbtiShareGuard=true;
    // Capture phase: runs before the old app's React click handlers.
    document.addEventListener("click",function(e){
      if(location.pathname.indexOf("/result/")!==0) return;
      var b=e.target && e.target.closest ? e.target.closest("button") : null;
      if(!b) return;
      var title=b.getAttribute("title")||"";
      var label=(b.textContent||"").trim();
      var kind=null;
      if(title==="Share on X (Twitter)") kind="x";
      else if(title==="Share on Facebook") kind="fb";
      else if(title==="Share on TikTok") kind="tiktok";
      else if(label==="Copy Link"||label==="Copied!") kind="copy";
      if(!kind) return;
      e.preventDefault(); e.stopPropagation(); e.stopImmediatePropagation();
      var s=shareInfo();
      if(kind==="x"){
        window.open("https://twitter.com/intent/tweet?text="+encodeURIComponent(s.text),"_blank");
      } else if(kind==="fb"){
        window.open("https://www.facebook.com/sharer/sharer.php?u="+encodeURIComponent(s.url),"_blank");
      } else if(navigator.clipboard && navigator.clipboard.writeText){
        navigator.clipboard.writeText(s.url);
        if(kind==="tiktok") alert("Link copied! Open TikTok and share your city match.");
        else toast("Link copied!");
      }
    },true);
  }
  function patchShareLinks(){
    // Defense in depth: rewrite any share anchors (the app uses buttons,
    // but a future build might not) to the same guarded text/url.
    if(location.pathname.indexOf("/result/")!==0) return;
    var anchors=document.querySelectorAll("a[href*='intent/tweet'],a[href*='facebook.com/sharer']");
    if(!anchors.length) return;
    var s=shareInfo();
    anchors.forEach(function(a){
      var href=a.getAttribute("href")||"";
      var next=href.indexOf("intent/tweet")>-1
        ? "https://twitter.com/intent/tweet?text="+encodeURIComponent(s.text)
        : "https://www.facebook.com/sharer/sharer.php?u="+encodeURIComponent(s.url);
      if(href!==next) a.setAttribute("href",next);
    });
  }
  function downloadShareCard(){
    var type=(location.pathname.split("/")[2]||"").toUpperCase();
    var city=freeCityName();
    var c=document.createElement("canvas"); c.width=1080; c.height=1350;
    var x=c.getContext("2d");
    x.fillStyle="#060e20"; x.fillRect(0,0,1080,1350);
    x.strokeStyle="rgba(202,253,0,.5)"; x.lineWidth=4; x.strokeRect(48,48,984,1254);
    x.textAlign="center"; x.fillStyle="#cafd00";
    x.font="700 40px system-ui,sans-serif";
    x.fillText("MY MBTI CITY MATCH",540,240);
    x.fillStyle="#ffffff"; x.font="800 240px system-ui,sans-serif";
    x.fillText(type||"MBTI",540,520);
    x.font="600 54px system-ui,sans-serif"; x.fillStyle="#eaffae";
    x.fillText(city?("#3 match (free): "+city):"My #3 city is free to reveal",540,680);
    x.font="500 44px system-ui,sans-serif"; x.fillStyle="#bcc8e2";
    x.fillText("#1 and #2 are locked in my report\\u2026",540,800);
    x.fillText("Which US city fits you?",540,900);
    x.font="700 46px system-ui,sans-serif"; x.fillStyle="#cafd00";
    x.fillText("mbticity.com/quiz",540,1150);
    var a=document.createElement("a");
    a.download="mbticity-"+(type||"match").toLowerCase()+"-share.png";
    a.href=c.toDataURL("image/png"); a.click();
    toast("Share card downloaded \\u2014 post it anywhere.");
  }
  function patchResultPanel(){
    if(location.pathname.indexOf("/result/")!==0) return;
    if(document.getElementById("mbti-result-panel")) return;
    if(!rankSections()) return; // wait until result sections render
    var type=(location.pathname.split("/")[2]||"").toUpperCase();
    var city=freeCityName();
    var el=document.createElement("section");
    el.id="mbti-result-panel"; el.style.cssText=panelStyle();
    var row=function(label,val,free){
      return "<tr><td style='padding:10px 14px;border-bottom:1px solid rgba(255,255,255,.12)'>"+label+"</td>"+
        "<td style='padding:10px 14px;border-bottom:1px solid rgba(255,255,255,.12);text-align:right;color:"+(free?"#cafd00":"#8b94ad")+";font-weight:700'>"+val+"</td></tr>";
    };
    el.innerHTML="<h2 style='margin:0 0 6px;font-size:28px'>Your report preview</h2>"+
      "<p style='color:#bcc8e2;margin:0 0 18px'>Here is exactly what is free and what the $9.99 one-time report unlocks \\u2014 no subscription.</p>"+
      "<table style='width:100%;border-collapse:collapse;font-size:15px'>"+
      row("#3 matched city"+(city?(" \\u2014 "+city):"")+" + overview","Free \\u2713",true)+
      row("#1 matched city in full","\\uD83D\\uDD12 In report",false)+
      row("#2 matched city in full","\\uD83D\\uDD12 In report",false)+
      row("Neighborhood picks per city","\\uD83D\\uDD12 In report",false)+
      row("Step-by-step relocation plan","\\uD83D\\uDD12 In report",false)+
      "</table>"+
      "<p style='margin:22px 0 8px'><button id='mbti-share-png' style='background:#cafd00;color:#1c2a00;font-weight:800;padding:14px 28px;border:0;border-radius:999px;cursor:pointer;font-size:15px'>Download share card (PNG)</button></p>"+
      "<h3 style='margin:28px 0 6px;font-size:20px'>Get city-match tips by email</h3>"+
      "<p style='color:#bcc8e2;margin:0 0 12px;font-size:14px'>One short email when we publish a new city guide or relocation checklist. No spam, no selling your address.</p>"+
      "<form id='mbti-email-form'><p style='margin:0 0 10px'><input type='email' name='email' required placeholder='you@example.com' autocomplete='email' style='padding:13px 18px;border-radius:999px;border:1px solid rgba(255,255,255,.3);background:rgba(255,255,255,.06);color:#fff;min-width:260px;font-size:15px'> "+
      "<button type='submit' style='background:transparent;color:#cafd00;font-weight:800;padding:13px 24px;border:1.5px solid #cafd00;border-radius:999px;cursor:pointer;font-size:15px'>Email me</button></p>"+
      "<label style='display:block;font-size:13px;color:#bcc8e2;max-width:640px'><input type='checkbox' name='optin' required> Yes, email me city-match tips. I agree to the <a href='/privacy' style='color:#cafd00'>Privacy Policy</a>. We store your email address only to send these emails, and you can unsubscribe anytime by replying to any email.</label>"+
      "<p id='mbti-email-msg' aria-live='polite' style='font-size:14px;color:#eaffae'></p></form>";
    insertPanel(el);
    document.getElementById("mbti-share-png").addEventListener("click",downloadShareCard);
    document.getElementById("mbti-email-form").addEventListener("submit",function(e){
      e.preventDefault();
      var f=e.target, msg=document.getElementById("mbti-email-msg");
      msg.textContent="Saving\\u2026";
      fetch("/api/email-capture",{method:"POST",headers:{"Content-Type":"application/json"},
        body:JSON.stringify({email:f.email.value,optIn:f.optin.checked,source:"result",type:type})})
        .then(function(r){ return r.json(); })
        .then(function(d){ msg.textContent=d.ok?"Saved \\u2014 check your inbox soon.":"Could not save: "+(d.error||"try again"); })
        .catch(function(){ msg.textContent="Could not save right now. Please try again."; });
    });
  }
  function patch(){ patchCopy(); patchResult(); patchLogo(); patchPricingCompare(); patchResultPanel(); patchShareLinks(); }
  patch();
  new MutationObserver(patch).observe(document.documentElement,{childList:true,subtree:true});
  setInterval(patch,1500);
})();
</script>`;

const PATCH_ROUTES = ["/result/", "/city/", "/pricing", "/quiz", "/blog", "/terms", "/methodology", "/privacy"];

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
<p>Take the <a href="/quiz">city match quiz</a> free and see your <strong>#3 matched US city and its overview at no charge</strong> — no account, no card.</p></header>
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
<p><a href="/quiz">Start the free quiz</a> · <a href="/methodology">How the matching works</a> · <a href="/terms">Terms</a> · <a href="/privacy">Privacy</a></p>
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
<li>Optionally unlock your #1 and #2 cities in full, neighborhood picks and the relocation plan in the <a href="/pricing">$9.99 one-time report</a>.</li></ol>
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
<li><a href="/quiz">City match quiz — see your #3 city free</a></li>
<li><a href="/methodology">Our matching methodology</a></li></ul></section></main>`,
  },
  "/methodology": {
    title: "Methodology — How MBTI City Matching Works | MBTI City",
    desc: "How Urban Soul Match scores 50 US cities across four psychological dimensions and matches them to your personality answers.",
    body: `<header><nav aria-label="Breadcrumb"><a href="/">Home</a> &gt; <span>Methodology</span></nav>
<h1>How Our City Matching Works</h1>
<p>Urban Soul Match indexes 50 major US metropolitan areas across four psychological dimensions — pace and stimulation, social openness, structure and order, and openness to new experience — building on publicly available city data.</p></header>
<main><section><h2>From answers to matches</h2>
<p>Your 28 quiz answers place you on the same four dimensions. We then rank cities by how closely their profile fits yours, so your top matches are places whose daily rhythm, social scene and work culture suit your personality rather than fight it. Your #3 city is shown free; the <a href="/pricing">$9.99 report</a> unlocks #1 and #2 in full with neighborhood picks and a relocation plan.</p>
<p>MBTI is used here as a descriptive lens for preferences, not a clinical diagnosis. Treat your matches as a shortlist to research and visit, not a verdict. Start with the <a href="/quiz">free quiz</a>.</p>
</section></main>`,
  },
  "/terms": {
    title: "Terms of Service | MBTI City",
    desc: "Terms of service for MBTI City / Urban Soul Match: free #3 city preview and the $9.99 one-time relocation report.",
    body: `<header><nav aria-label="Breadcrumb"><a href="/">Home</a> &gt; <span>Terms of Service</span></nav>
<h1>Terms of Service</h1>
<p>MBTI City (Urban Soul Match) provides a personality-based city matching quiz and relocation report for entertainment and self-reflection. It is not professional relocation, legal, financial or psychological advice.</p></header>
<main><section><h2>The service</h2>
<p>The quiz and your #3 matched city preview are free. The full report is a <strong>$9.99 one-time purchase</strong> (USD, taxes calculated at checkout) that unlocks your #1 and #2 cities in full, neighborhood picks and the relocation plan. There is no subscription and no auto-renewal. See <a href="/pricing">pricing</a> and our <a href="/privacy">privacy policy</a>.</p>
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
<p>Questions about your data: see the contact details in the full policy, and our <a href="/terms">terms of service</a>.</p>
</section></main>`,
  },
};

function applyPrerender(htmlText, pathname) {
  const key = pathname.length > 1 ? pathname.replace(/\/+$/, "") : pathname;
  let page = PRERENDER[key];
  if (!page && pathname.startsWith("/result/")) {
    // Personal result page: generic copy only — never name the #1 city here.
    page = {
      title: "Your MBTI City Matches — #3 Free, Unlock #1 and #2 | MBTI City",
      desc: "See your #3 matched US city free. Unlock your #1 and #2 cities, neighborhood picks and the relocation plan in the full report ($9.99 one-time).",
      body: `<header><h1>Your MBTI City Matches</h1>
<p>Your #3 matched city and its overview are free. The full report ($9.99 one-time) unlocks your #1 and #2 cities in full, neighborhood picks and the step-by-step relocation plan. <a href="/pricing">See pricing</a> or retake the <a href="/quiz">free quiz</a>.</p></header>`,
    };
  }
  if (!page) return htmlText;
  const escAttr = (s) => s.replace(/"/g, "&quot;");
  htmlText = htmlText
    .replace(/<title>[^<]*<\/title>/, `<title>${page.title}</title>`)
    .replace(/(<meta name="description" content=")[^"]*(")/, `$1${escAttr(page.desc)}$2`)
    .replace(/(<meta property="og:title" content=")[^"]*(")/, `$1${escAttr(page.title)}$2`)
    .replace(/(<meta property="og:description" content=")[^"]*(")/, `$1${escAttr(page.desc)}$2`)
    .replace(/(<meta name="twitter:title" content=")[^"]*(")/, `$1${escAttr(page.title)}$2`)
    .replace(/(<meta name="twitter:description" content=")[^"]*(")/, `$1${escAttr(page.desc)}$2`)
    .replace(/(<meta name="twitter:url" content=")[^"]*(")/, `$1https://mbticity.com${key}$2`);
  const root = `<div id="root">${page.body}<footer><nav><a href="/quiz">City Match Quiz</a> · <a href="/pricing">Pricing</a> · <a href="/blog">Blog</a> · <a href="/methodology">Methodology</a> · <a href="/terms">Terms</a> · <a href="/privacy">Privacy</a></nav><p>&copy; 2026 Urban Soul Match. MBTI® is a registered trademark of its respective owner; this is an independent product, not affiliated with or endorsed by that owner.</p></footer></div>`;
  // Swap only the known homepage fallback block; if the shell changes shape,
  // leave the origin HTML untouched rather than risk breaking the app.
  if (/<div id="root">[\s\S]*?<\/footer>\s*<\/div>/.test(htmlText)) {
    htmlText = htmlText.replace(/<div id="root">[\s\S]*?<\/footer>\s*<\/div>/, root);
  }
  return htmlText;
}


export default {
  async fetch(request, env) {
    const url = new URL(request.url);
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
      htmlText = applyPrerender(htmlText, url.pathname);
      const headers = new Headers(origin.headers);
      headers.delete("content-length"); headers.delete("content-encoding"); headers.delete("etag");
      const page = new Response(htmlText, { status: origin.status, headers });
      const selfUrl = "https://mbticity.com" + url.pathname;
      return new HTMLRewriter()
        .on('link[rel="canonical"]', {
          element(el) { el.setAttribute("href", selfUrl); },
        })
        .on('meta[property="og:url"]', {
          element(el) { el.setAttribute("content", selfUrl); },
        })
        .on("body", {
          element(el) {
            el.append(PATCH, { html: true });
          },
        })
        .transform(page);
    }
    return env.ASSETS.fetch(request);
  },
};
