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
- Share guard (2026-12-29): old-app X/Facebook/TikTok/copy-link share buttons
  are intercepted by worker.js PATCH — locked (free) results share only the
  type + free #3 city (slug swapped to the #3 city id, never the paid #1
  name/slug); paid results (app revealed #2) may share the #1 city.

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
