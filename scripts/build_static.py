"""Build static HTML for crawlers from tools.json.

Writes catalog.html (every tool, plain HTML, no JavaScript), injects a short static
block into index.html inside #cat (the page script replaces it on load, so the UI
is unchanged), and adds catalog.html to sitemap.xml. Safe to run repeatedly.
"""
import datetime, html, json, re

BASE = "https://the-king-313.github.io/finder/"
TOP_PER_CAT = 10
S, E = "<!--STATIC-CAT-->", "<!--/STATIC-CAT-->"
LINK_S, LINK_E = "<!--STATIC-LINK-->", "<!--/STATIC-LINK-->"

db = json.load(open("tools.json", encoding="utf-8"))
tools, cats = db["tools"], db["categories"]
esc = lambda s: html.escape(str(s), quote=True)
today = datetime.date.today().isoformat()


def fmt(n):
    if not n:
        return ""
    n = int(n)
    if n >= 10000:
        return "\u2b50 %dk" % int(n / 1000 + 0.5)
    if n >= 1000:
        return "\u2b50 %.1fk" % (int(n / 100 + 0.5) / 10)
    return "\u2b50 %d" % n


def item(t, kw=False):
    st = t.get("stars")
    star = ' <span class="st">%s</span>' % fmt(st) if st else ""
    h = '<li><a dir="ltr" href="https://github.com/%s" rel="noopener nofollow">%s</a>%s %s' % (
        esc(t["repo"]), esc(t["name"]), star, esc(t["desc"]))
    if kw and t.get("kw"):
        h += ' <small dir="auto">(%s)</small>' % esc(" ، ".join(t["kw"]))
    return h + "</li>"


by = {c["id"]: sorted([t for t in tools if t["cat"] == c["id"]], key=lambda t: -t.get("stars", 0)) for c in cats}

# 1) full catalog page
parts = []
for c in cats:
    l = by[c["id"]]
    parts.append('<h2 id="%s">%s (%d)</h2>\n<ul>\n%s\n</ul>' % (esc(c["id"]), esc(c["label"]), len(l), "\n".join(item(t, True) for t in l)))
page = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="no-referrer">
<meta name="robots" content="index, follow">
<title>كل الأدوات المفتوحة المصدر والمجانية (%d أداة) | Finder</title>
<link rel="canonical" href="%scatalog.html">
<meta name="description" content="قائمة كاملة بـ %d أداة مفتوحة المصدر ومجانية مقسمة حسب القسم، بوصف بالعربي وكلمات مفتاحية بالعربي والإنجليزي.">
<style>body{font-family:system-ui,-apple-system,"Segoe UI",Tahoma,sans-serif;margin:0 auto;padding:16px;max-width:820px;line-height:1.7;background:#0f1115;color:#e8e8ea}a{color:#d9b25f}h1{font-size:1.5rem}h2{font-size:1.2rem;margin-top:2rem;border-bottom:1px solid #333}ul{padding-inline-start:1.2rem}li{margin:.35rem 0;overflow-wrap:anywhere;word-break:break-word}small{color:#9a9aa3}.st{font-size:12px;color:#E9B949;margin-inline-start:6px;font-weight:700;white-space:nowrap}</style>
</head>
<body>
<p><a href="./">← Finder: دوّر على أنسب أداة</a></p>
<h1>كل الأدوات المفتوحة المصدر والمجانية (%d)</h1>
<p>قائمة Finder كاملة. كل أداة برابط الريبو بتاعها على GitHub.</p>
%s
</body>
</html>
""" % (len(tools), BASE, len(tools), len(tools), "\n".join(parts))
open("catalog.html", "w", encoding="utf-8").write(page)

# 2) static block in index.html
blk = []
for c in cats:
    l = by[c["id"]][:TOP_PER_CAT]
    blk.append('<section><h3>%s</h3><ul>%s</ul></section>' % (esc(c["label"]), "".join(item(t) for t in l)))
block = S + "".join(blk) + E
link = LINK_S + '<p style="text-align:center;margin:18px 0"><a href="catalog.html" style="color:var(--gold)">قائمة كل الأدوات (%d) في صفحة واحدة</a></p>' % len(tools) + LINK_E
src = open("index.html", encoding="utf-8").read()
if S in src:
    src = re.sub(re.escape(S) + ".*?" + re.escape(E), lambda m: block, src, flags=re.S)
else:
    assert '<div id="cat"></div>' in src
    src = src.replace('<div id="cat"></div>', '<div id="cat">' + block + "</div>", 1)
if LINK_S in src:
    src = re.sub(re.escape(LINK_S) + ".*?" + re.escape(LINK_E), lambda m: link, src, flags=re.S)
else:
    src = src.replace("</div>\n\n<h2>ضيف أداة</h2>", "</div>\n" + link + "\n\n<h2>ضيف أداة</h2>", 1)
    assert LINK_S in src
open("index.html", "w", encoding="utf-8").write(src)

# 3) sitemap
sm = open("sitemap.xml", encoding="utf-8").read()
entry = "  <url>\n    <loc>%scatalog.html</loc>\n    <lastmod>%s</lastmod>\n  </url>\n" % (BASE, today)
if "catalog.html" in sm:
    sm = re.sub(r"  <url>\s*<loc>[^<]*catalog\.html</loc>.*?</url>\n", lambda m: entry, sm, flags=re.S)
else:
    sm = sm.replace("</urlset>", entry + "</urlset>")
open("sitemap.xml", "w", encoding="utf-8").write(sm)
print("tools", len(tools), "catalog.html bytes", len(page.encode()), "index bytes", len(src.encode()))
