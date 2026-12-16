#!/usr/bin/env python3
"""Generate one dedicated SEO page per app for sherwoodfree.com.

Every page must clear ~700 static crawlable words. That threshold is the
measured lesson from 2026-11-30: a 900-word page and a 451-word page indexed on
first crawl; 125- and 138-word pages were labelled "Discovered - currently not
indexed" and never crawled at all.
"""
import pathlib, re, html, json
META = json.load(open(pathlib.Path(__file__).resolve().parent / "appmeta.json"))

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://sherwoodfree.com/"

HEAD = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{base}{slug}.html">
{banner}<meta property="og:type" content="website">
<meta property="og:url" content="{base}{slug}.html">
<meta property="og:title" content="{ogtitle}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{base}assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="assets/sherwood.css">
<style>
.sd{{max-width:880px;margin:auto;padding:52px 22px}}
.sd-hero{{display:flex;gap:22px;align-items:center;flex-wrap:wrap;margin-bottom:10px}}
.sd-hero>div{{flex:1 1 320px;min-width:0}}
.sd-hero img{{flex:0 0 auto;width:92px;height:92px;border-radius:21px;box-shadow:0 6px 22px rgba(0,0,0,.22)}}
.sd h1{{margin:0 0 6px;line-height:1.1;font-size:clamp(1.9rem,4.4vw,2.7rem)}}
.sd .kicker{{color:var(--ink-soft);margin:0}}
.sd p{{line-height:1.78;margin:0 0 14px}}
.sd .lede{{font-size:1.13rem;max-width:70ch}}
.sd h2{{margin:42px 0 10px}}
.sd h3{{margin:26px 0 6px;font-size:1.05rem}}
.sd-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px;margin:26px 0}}
.sd-card{{padding:22px;background:var(--paper);border:1px solid var(--line);border-radius:16px}}
.sd-card h3{{margin:0 0 6px}} .sd-card p{{margin:0}}
.sd-free{{border-left:4px solid var(--gold);padding:18px 22px;background:var(--paper);border-radius:0 14px 14px 0;margin:30px 0}}
.sd-cta{{display:inline-block;margin:10px 0 0;padding:13px 22px;border-radius:12px;background:var(--lincoln,#1f4532);color:#fff;font-weight:700;text-decoration:none}}
.sd dt{{font-weight:700;margin:20px 0 4px}} .sd dd{{margin:0 0 4px;line-height:1.75}}
.sd-more{{margin-top:38px;padding-top:22px;border-top:1px solid var(--line)}}
.sd-more a{{display:inline-block;margin:0 14px 8px 0}}
@media (max-width:640px){{.sd{{padding:34px 16px}}}}
</style>
<script type="application/ld+json">{jsonld}</script>
</head>
<body>
<header class="site-head"><div class="wrap"><a class="brand" href="index.html">Sherwood</a><nav class="nav"><a href="index.html#apps">Free apps</a><a href="vehicles.html">VIN check</a><a href="boats.html">Boat HIN</a></nav></div></header>
<main class="sd">
<div class="sd-hero">{icon}
  <div><h1>{h1}</h1><p class="kicker">{kicker}</p></div>
</div>
<p class="lede">{lede}</p>
{cta}
{body}
{more}
<p style="margin-top:30px;color:var(--ink-soft)">One of the free things on <a href="index.html">Sherwood</a> — free tools and free-to-try apps, with no accounts and no ads.</p>
</main>
</body></html>
"""

def jsonld(a):
    faq = ",".join(
        '{"@type":"Question","name":%s,"acceptedAnswer":{"@type":"Answer","text":%s}}'
        % (_j(q), _j(x)) for q, x in a["faq"])
    app = (
        '{"@type":"MobileApplication","@id":"%s%s.html#app","name":%s,'
        '"operatingSystem":"iOS 17.0 or later","applicationCategory":%s,'
        '"url":"https://apps.apple.com/app/id%s",'
        '"offers":{"@type":"Offer","price":"%s","priceCurrency":"USD"},"description":%s}'
        % (BASE, a["slug"], _j(a["appname"]), _j(a["category"]), a["appid"], a.get("price", "0"), _j(a["desc"])))
    return ('{"@context":"https://schema.org","@graph":[%s,{"@type":"FAQPage","@id":"%s%s.html#faq","mainEntity":[%s]}]}'
            % (app, BASE, a["slug"], faq))

def _j(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ") + '"'

def words(h):
    s = re.sub(r"(?is)<(script|style|noscript).*?</\1>", " ", h)
    t = re.sub(r"(?s)<[^>]+>", " ", s)
    return len([w for w in re.split(r"\s+", t) if w.strip()])

def build(a, siblings):
    store = "https://apps.apple.com/app/id%s" % a["appid"]
    cta = ('<a class="sd-cta" href="%s" target="_blank" rel="noopener">Get %s on the App Store</a>'
           % (store, a["short"])) if a.get("live", True) else \
          '<p><strong>Not out yet.</strong> It is with Apple for review. This page goes live with it.</p>'
    a.setdefault("icon", (META.get(a["short"]) or {}).get("icon"))
    icon = ('<img src="%s" alt="%s app icon" width="92" height="92">' % (a["icon"], a["short"])) if a.get("icon") else ""
    faqhtml = "<h2>Questions</h2>\n<dl>\n" + "\n".join(
        "<dt>%s</dt>\n<dd>%s</dd>" % (html.escape(q), x) for q, x in a["faq"]) + "\n</dl>"
    more = ('<div class="sd-more"><strong>More from Sherwood:</strong><br>' +
            "".join('<a href="%s.html">%s</a>' % (s, t) for s, t in siblings) + "</div>")
    page = HEAD.format(
        title=html.escape(a["title"]), desc=html.escape(a["desc"]), base=BASE, slug=a["slug"],
        ogtitle=html.escape(a["ogtitle"]), jsonld=jsonld(a), icon=icon,
        h1=html.escape(a["h1"]), kicker=html.escape(a["kicker"]), lede=a["lede"],
        banner=('<meta name="apple-itunes-app" content="app-id=%s">\n' % a["appid"]) if a.get("live", True) else "",
        cta=cta, body=a["body"] + "\n" + faqhtml, more=more)
    (ROOT / (a["slug"] + ".html")).write_text(page, encoding="utf-8")
    return words(page)
