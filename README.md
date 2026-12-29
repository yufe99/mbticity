# MBTI City — mbticity.com

Free MBTI-style tools: 60-question test with identity card + share poster,
16 type guides, 16x16 compatibility chart (136 pairs), characters matrix,
plus the original Soul City match. Live: https://mbticity.com

- Free: test, types, compatibility, characters, city match #3 (unlock #1 and #2 in the report).
- Full city report $9.99 one-time (existing Waffo checkout on legacy worker).
- Entertainment / self-discovery only; not the official MBTI assessment.
- City guides (2026-12-29): 16 /best-cities-for-[type]/ + introvert/extrovert
  hubs + /mbti-relocation-guide/, ranked from the quiz's 50-city E/N/T/J index
  (citypages.py). Zone routes required for new prefixes or soft-200.
- Email capture: POST /api/email-capture (opt-in required) -> KV mbticity-emails
  (binding EMAILS). Result page share-card PNG + report preview, pricing
  free-vs-paid table and quiz micro-feedback are injected by worker.js PATCH.
- Paywall root fix (2026-12-29): /result/* is server-rendered by worker.js,
  not proxied to the old app. Ranking (type letters 8/2 vs 50-city E/N/T/J
  scores, Euclidean) is computed in the worker; free pages contain only
  type + #3 city in slug/DOM/meta/share, any other slug 302s to the #3
  slug. #1/#2 render only after legacy /api/report token verifies paid
  (token then stored in localStorage for return visits; pre-fix buyers
  with only the old unlocked_* flag get a support-restore note).
  Checkout: browser POSTs {mbti} to /result/checkout, worker resolves the
  #1 city server-side and forwards to legacy /api/checkout ($9.99 set
  there). Old bundle city scores are scrubbed in flight via the
  /assets/index-*.js route (except /city/* referer). Quiz client-side
  navigation to /result/... is forced to a full load by PATCH so the
  slug swap happens. Note: /best-cities-for-[type]/ guides still publish
  type-level fit-score top-5 (different formula) as SEO content.

## Build & deploy
```bash
python3 build.py     # regenerates site/ (336 pages + sitemap; city guides in citypages.py)
python3 deploy.py    # wrangler deploy worker mbticity-tools (static assets)
```
Architecture: legacy Worker `mbti-city-match` still serves /api/checkout; mbticity-tools proxies /quiz, /pricing, /result, /terms, /blog to it and patches paywall copy (free #3, paid unlocks #1/#2).
/blog, /api/checkout. New Worker `mbticity-tools` serves /, /mbti-test/,
/mbti-types/, /mbti/*, /compatibility*, /mbti-characters*, info pages and
/sitemap.xml via zone routes. Never hand-edit site/ HTML; edit data.py /
build.py and re-run.

Contact: hello@mbticity.com
