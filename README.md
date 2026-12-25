# MBTI City — mbticity.com

Free MBTI-style tools: 60-question test with identity card + share poster,
16 type guides, 16x16 compatibility chart (136 pairs), characters matrix,
plus the original Soul City match. Live: https://mbticity.com

- Free: test, types, compatibility, characters, city match #3 (unlock #1 and #2 in the report).
- Full city report $9.99 one-time (existing Waffo checkout on legacy worker).
- Entertainment / self-discovery only; not the official MBTI assessment.

## Build & deploy
```bash
python3 build.py     # regenerates site/ (298 pages + sitemap)
python3 deploy.py    # wrangler deploy worker mbticity-tools (static assets)
```
Architecture: legacy Worker `mbti-city-match` still serves /api/checkout; mbticity-tools proxies /quiz, /pricing, /result, /terms, /blog to it and patches paywall copy (free #3, paid unlocks #1/#2).
/blog, /api/checkout. New Worker `mbticity-tools` serves /, /mbti-test/,
/mbti-types/, /mbti/*, /compatibility*, /mbti-characters*, info pages and
/sitemap.xml via zone routes. Never hand-edit site/ HTML; edit data.py /
build.py and re-run.

Contact: hello@mbticity.com
