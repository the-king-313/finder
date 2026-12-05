"""Build static category pages (c/*.html) from tools.json and add them to sitemap.xml.
Same look as catalog.html. Safe to run repeatedly. Run after build_static.py."""
import datetime, html, json, os, re

BASE = "https://the-king-313.github.io/finder/"
MAX = 250
db = json.load(open("tools.json", encoding="utf-8"))
tools, cats = db["tools"], {c["id"]: c["label"] for c in db["categories"]}
esc = lambda s: html.escape(str(s), quote=True)
today = datetime.date.today().isoformat()
st = lambda t: -t.get("stars", 0)
txt = lambda t: " ".join(t.get("kw", [])) + " " + t["desc"] + " " + t["name"]

def match(p, pool=tools):
    r = re.compile(p, re.I)
    return sorted([t for t in pool if r.search(txt(t))], key=st)

PAID = r"\b(photoshop|premiere|illustrator|after effects|davinci|figma|autocad|notion|canva|lightroom|sketchup|trello|slack|zoom|dropbox|firebase|heroku|vercel|postman|1password|lastpass|adobe|microsoft office|excel|word|powerpoint|google drive|google docs|chatgpt|midjourney|copilot|jira|airtable|zapier|netlify|auth0|mailchimp)\b|فوتوشوب|بريمير|اليستريتور|كانفا|اوتوكاد|نوشن"
by_cat = lambda c: sorted([t for t in tools if t["cat"] == c], key=st)

# slug, title, h1, description, intro, tools
PAGES = [
 ("free-alternatives", "بدائل مجانية ومفتوحة المصدر لبرامج مدفوعة (Photoshop وFigma وNotion وغيرها)", "بدائل مجانية لبرامج مدفوعة",
  "أدوات مفتوحة المصدر ومجانية بتحل محل برامج بتتدفع: فوتوشوب، فيجما، نوشن، أوفيس وغيرها، مرتبة بنجوم GitHub.",
  "أدوات الوصف بتاعها بيذكر برنامج مدفوع معروف كبديل أو شبيه. راجع الترخيص قبل الاستخدام التجاري.", [t for t in match(PAID) if re.search(r"بديل|بدل|alternative|replacement|instead of", t["desc"] + " " + " ".join(t.get("kw", [])), re.I)]),
 ("video-audio-motion", "أدوات مجانية مفتوحة المصدر للمونتاج والفيديو والصوت والموشن", "فيديو وصوت وموشن",
  "أدوات مجانية ومفتوحة المصدر لتحرير الفيديو والصوت والموشن جرافيك والأنيميشن، بوصف عربي ومرتبة بنجوم GitHub.",
  "مونتاج، تحويل صيغ، تسجيل شاشة، أنيميشن بالكود وغيرها.", by_cat("motion")),
 ("design-images", "أدوات تصميم وصور مجانية مفتوحة المصدر (بدائل فوتوشوب وفيجما)", "تصميم وصور",
  "أدوات تصميم وتعديل صور ورسم ونماذج 3D مجانية ومفتوحة المصدر، بوصف عربي ومرتبة بنجوم GitHub.",
  "تعديل صور، تصميم واجهات، رسم، وأدوات تصميم أخرى.", by_cat("design")),
 ("security", "أدوات أمان المواقع والفحص الأمني مفتوحة المصدر ومجانية", "أمان المواقع",
  "أدوات فحص أمني وأمان مواقع وتطبيقات مجانية ومفتوحة المصدر، بوصف عربي ومرتبة بنجوم GitHub.",
  "استخدم أدوات الفحص على مواقعك أنت أو بإذن صاحبها فقط.", by_cat("sec")),
 ("ai-automation", "أدوات ذكاء اصطناعي وأتمتة مجانية ومفتوحة المصدر", "ذكاء اصطناعي وأتمتة",
  "أدوات ذكاء اصطناعي ونماذج وأتمتة مجانية ومفتوحة المصدر، بوصف عربي ومرتبة بنجوم GitHub.",
  "نماذج، تطبيقات، وأدوات أتمتة تشتغل على جهازك أو سيرفرك.", by_cat("ai")),
 ("docs-pdf-notes", "أدوات PDF ومستندات وملاحظات مجانية مفتوحة المصدر", "مستندات وPDF وملاحظات",
  "أدوات تعديل PDF وتحويل مستندات وكتابة ملاحظات مجانية ومفتوحة المصدر، بوصف عربي ومرتبة بنجوم GitHub.",
  "PDF، OCR، ملاحظات، وتحويل بين الصيغ.", by_cat("docs")),
 ("websites", "أدوات إنشاء المواقع مجانية ومفتوحة المصدر (CMS وقوالب)", "مواقع",
  "أدوات إنشاء مواقع ومتاجر ومدونات مجانية ومفتوحة المصدر، بوصف عربي ومرتبة بنجوم GitHub.",
  "أنظمة محتوى، قوالب، وأدوات بناء مواقع.", by_cat("web")),
 ("apps-games", "تطبيقات وألعاب مجانية ومفتوحة المصدر", "تطبيقات وألعاب",
  "تطبيقات وألعاب مجانية ومفتوحة المصدر للكمبيوتر والموبايل، بوصف عربي ومرتبة بنجوم GitHub.",
  "تطبيقات يومية وألعاب بدون اشتراك.", by_cat("apps")),
 ("programming", "أدوات برمجة وقواعد بيانات مجانية ومفتوحة المصدر", "برمجة وقواعد بيانات",
  "أدوات وأطر عمل وقواعد بيانات للمبرمجين، مجانية ومفتوحة المصدر، بوصف عربي ومرتبة بنجوم GitHub.",
  "أطر عمل، قواعد بيانات، وأدوات تطوير.", by_cat("dev")),
]
slugs = [p[0] for p in PAGES]
CSS = open("catalog.html", encoding="utf-8").read().split("<style>")[1].split("</style>")[0]
CSP = re.search(r'<meta http-equiv="Content-Security-Policy"[^>]*>', open("catalog.html", encoding="utf-8").read()).group(0)
os.makedirs("c", exist_ok=True)

def li(t):
    return '<li><a dir="ltr" href="https://github.com/%s" rel="noopener nofollow">%s</a> %s <small>⭐ %s</small></li>' % (
        esc(t["repo"]), esc(t["name"]), esc(t["desc"]), "{:,}".format(t.get("stars", 0)))

for slug, title, h1, desc, intro, lst in PAGES:
    shown = lst[:MAX]
    url = "%sc/%s.html" % (BASE, slug)
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": h1, "url": url, "inLanguage": "ar",
          "isPartOf": {"@type": "WebSite", "name": "Finder", "url": BASE},
          "mainEntity": {"@type": "ItemList", "numberOfItems": len(shown), "itemListElement": [
              {"@type": "ListItem", "position": i + 1, "name": t["name"], "url": "https://github.com/" + t["repo"]}
              for i, t in enumerate(shown)]}}
    nav = " · ".join('<a href="%s.html">%s</a>' % (s, esc(p[2])) for s, p in zip(slugs, PAGES) if s != slug)
    more = ""
    if len(lst) > len(shown):
        more = '<p>ده أعلى %d من %d أداة. الباقي في <a href="../catalog.html">القائمة الكاملة</a>.</p>' % (len(shown), len(lst))
    page = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
%s
<meta name="referrer" content="no-referrer">
<meta name="robots" content="index, follow">
<title>%s | Finder</title>
<link rel="canonical" href="%s">
<meta name="description" content="%s">
<meta property="og:type" content="website">
<meta property="og:locale" content="ar_AR">
<meta property="og:title" content="%s | Finder">
<meta property="og:description" content="%s">
<meta property="og:url" content="%s">
<meta property="og:image" content="%sog-image.png">
<meta name="twitter:card" content="summary_large_image">
<style>%s</style>
<script type="application/ld+json">%s</script>
</head>
<body>
<p><a href="../">← Finder: اكتب احتياجك وهنقولك أنسب أداة</a> · <a href="../catalog.html">كل الأدوات (%d)</a></p>
<h1>%s (%d أداة)</h1>
<p>%s</p>
<ul>
%s
</ul>
%s
<h2>أقسام تانية</h2>
<p>%s</p>
</body>
</html>
""" % (CSP, esc(title), url, esc(desc), esc(title), esc(desc), url, BASE, CSS,
       json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"), len(tools), esc(h1), len(lst), esc(intro),
       "\n".join(li(t) for t in shown), more, nav)
    open("c/%s.html" % slug, "w", encoding="utf-8").write(page)
    print(slug, len(lst), len(page.encode()))

sm = open("sitemap.xml", encoding="utf-8").read()
sm = re.sub(r"  <url>\s*<loc>[^<]*/finder/c/[^<]*</loc>.*?</url>\n", "", sm, flags=re.S)
sm = re.sub(r"(<loc>%s</loc>\s*<lastmod>)[^<]*" % re.escape(BASE), lambda m: m.group(1) + today, sm)
sm = sm.replace("</urlset>", "".join("  <url>\n    <loc>%sc/%s.html</loc>\n    <lastmod>%s</lastmod>\n  </url>\n" % (BASE, s, today) for s in slugs) + "</urlset>")
open("sitemap.xml", "w", encoding="utf-8").write(sm)

# ---- JSON-LD + category links on home and catalog (idempotent) ----
LDS, LDE = "<!--LD-->", "<!--/LD-->"
def inject(path, ld, extra_body=None, body_marker=None):
    s = open(path, encoding="utf-8").read()
    blk = LDS + '<script type="application/ld+json">%s</script>' % json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + LDE
    if LDS in s:
        s = re.sub(re.escape(LDS) + ".*?" + re.escape(LDE), lambda m: blk, s, flags=re.S)
    else:
        s = s.replace("</head>", blk + "\n</head>", 1)
    if extra_body:
        BS, BE = "<!--CATLINKS-->", "<!--/CATLINKS-->"
        nb = BS + extra_body + BE
        if BS in s:
            s = re.sub(re.escape(BS) + ".*?" + re.escape(BE), lambda m: nb, s, flags=re.S)
        else:
            assert body_marker in s
            s = s.replace(body_marker, body_marker + "\n" + nb, 1)
    open(path, "w", encoding="utf-8").write(s)

inject("index.html", {"@context": "https://schema.org", "@type": "WebSite", "name": "Finder", "url": BASE, "inLanguage": "ar",
       "description": "اكتب احتياجك وFinder يقولك أنسب أداة مفتوحة المصدر ومجانية."})
top = sorted(tools, key=st)[:200]
inject("catalog.html", {"@context": "https://schema.org", "@type": "CollectionPage", "name": "كل الأدوات المفتوحة المصدر والمجانية", "url": BASE + "catalog.html", "inLanguage": "ar",
       "isPartOf": {"@type": "WebSite", "name": "Finder", "url": BASE},
       "mainEntity": {"@type": "ItemList", "numberOfItems": len(top), "itemListElement": [
           {"@type": "ListItem", "position": i + 1, "name": t["name"], "url": "https://github.com/" + t["repo"]} for i, t in enumerate(top)]}},
       extra_body='<p>أقسام: ' + " · ".join('<a href="c/%s.html">%s</a>' % (p[0], esc(p[2])) for p in PAGES) + "</p>",
       body_marker="<p>قائمة Finder كاملة. كل أداة برابط الريبو بتاعها على GitHub.</p>")
