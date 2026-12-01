# Page generator

`build_app_pages.py` renders a dedicated app page from a content dict. Every page
must clear ~700 static crawlable words.

That threshold is measured, not a convention. On 2026-11-30 Search Console showed
0 clicks and 0 impressions in 3 months. The 900-word homepage and the 451-word
about page were indexed; `vehicles.html` (125 words) and `boats.html` (138) were
labelled "Discovered - currently not indexed" and had never been crawled. Content
volume was the only discriminator.

Icons are read from `appmeta.json`, pulled from the iTunes lookup API — never
typed by hand. Two hand-written icon URLs in an earlier pass 404'd.

Recount any page with `build_app_pages.words(html)`.
