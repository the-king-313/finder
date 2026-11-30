"""Automatic intake for Finder: adds popular, clearly open-source tools found on GitHub.

Same gate as validate.py (3000+ stars, active, not archived, clear open-source licence),
plus: not a fork or template, has a description, not an awesome-list / tutorial / course,
and nothing offensive in the security category. Entries get "auto": true, an English
description from GitHub, and keywords from the repo topics plus an Arabic word list.
"""
import json, os, re, time, datetime, urllib.request, urllib.parse, urllib.error

TOKEN = os.environ.get("GITHUB_TOKEN", "")
MAX_NEW = int(os.environ.get("MAX_NEW", "150") or 150)
MIN_STARS = 3000
MAX_IDLE_DAYS = 548
OK = {"MIT","Apache-2.0","GPL-2.0","GPL-3.0","AGPL-3.0","LGPL-2.1","LGPL-3.0","BSD-2-Clause","BSD-3-Clause",
      "MPL-2.0","ISC","Unlicense","0BSD","Zlib","BSL-1.0","CC0-1.0","GPL-2.0-only","GPL-3.0-only","AGPL-3.0-only"}

TOPICS = {
 "docs": ["pdf","ocr","markdown","note-taking","notes","ebook","documentation","wiki","latex","document-management","knowledge-base"],
 "design": ["design","image-processing","svg","3d","cad","photo-editor","graphics","drawing","gis","3d-printing","diagram","font"],
 "motion": ["video","audio","music","ffmpeg","screen-recorder","podcast","video-editor","media-server","music-player","video-player","subtitles"],
 "web": ["cms","static-site-generator","frontend","css","ecommerce","blog","forum","web-framework","website-builder","analytics","ui-components","react","vue"],
 "apps": ["self-hosted","selfhosted","productivity","password-manager","file-sharing","erp","crm","emulator","home-automation","chat","email-client","accounting","backup","game-engine","vpn","rss-reader"],
 "dev": ["developer-tools","database","cli","terminal","devops","docker","kubernetes","code-editor","programming-language","api","testing","monitoring","git","low-code","orm","ci-cd"],
 "ai": ["machine-learning","llm","deep-learning","chatbot","ai-agents","computer-vision","nlp","speech-recognition","text-to-speech","stable-diffusion","data-science","rag"],
 "sec": ["encryption","privacy","vulnerability-scanner","firewall","antivirus","authentication","security-tools","secrets-management","ssl","waf","intrusion-detection"],
 "mcp": ["mcp-server","model-context-protocol"],
 "skills": ["agent-skills","claude-skills"],
}
CAT_MIN = {"mcp": 1000, "skills": 500}  # per-category star floors; others use MIN_STARS
CAT_ANCHOR = {"mcp": "mcp in:name", "skills": "skill in:name"}  # keep results on-topic
CAT_QUOTA = {"mcp": 100, "skills": 120}  # first fill for the new sections

BAD_TOPICS = {"awesome","awesome-list","tutorial","tutorials","course","courses","learning","interview","roadmap","books","book","cheatsheet","cheatsheets","resources","dotfiles","leetcode","education","list","guide","handbook","hacking","pentest","pentesting","exploit","exploits","malware","red-team","redteam","offensive-security","hacking-tools","bugbounty","bug-bounty","ctf","payload","payloads","crack","cracker","keylogger","botnet","ddos","phishing","free-books","interview-questions","coding-interview","system-design","101","challenges","scraper-bot","leak","leaks","cheat","cheats","wordlist","wordlists"}
BAD_NAME = re.compile(r"(-zh|zh-|-cn|cn-|_zh|trpl|translation|translated|-book|book-|awesome|interview|roadmap|tutorial|cheat|course|handbook|free-programming|dotfiles|^learn|leetcode|books?|for-beginners)$", re.I)
BAD_DESC = re.compile(r"(curated list|a list of|collection of (resources|links)|tutorial|interview|cheat ?sheet|roadmap|jailbreak|exploit|crack|curriculum)", re.I)

AR = {
 "pdf":"pdf بي دي اف ملف","ocr":"استخراج نص سكانر صور","markdown":"ماركداون كتابة نص","note-taking":"ملاحظات تدوين","notes":"ملاحظات","ebook":"كتب الكترونية قراءة","documentation":"توثيق دليل","wiki":"ويكي معرفة","latex":"ابحاث تنسيق","document-management":"مستندات ارشيف",
 "design":"تصميم","image-processing":"صور تعديل معالجة","svg":"فيكتور ايقونات","3d":"ثلاثي الابعاد مجسمات","cad":"هندسة تصميم","photo-editor":"صور تعديل","graphics":"رسومات جرافيك","drawing":"رسم","gis":"خرائط","3d-printing":"طباعة ثلاثية الابعاد","diagram":"مخطط رسم","font":"خطوط خط",
 "video":"فيديو","audio":"صوت","music":"موسيقى اغاني","ffmpeg":"تحويل فيديو صوت","screen-recorder":"تسجيل شاشة","podcast":"بودكاست","video-editor":"مونتاج فيديو","media-server":"سيرفر ميديا افلام","music-player":"مشغل موسيقى","video-player":"مشغل فيديو","subtitles":"ترجمة سب تايتل",
 "cms":"موقع ادارة محتوى","static-site-generator":"موقع ثابت مدونة","frontend":"واجهة موقع","css":"تصميم موقع ستايل","ecommerce":"متجر الكتروني بيع","blog":"مدونة","forum":"منتدى مجتمع","web-framework":"موقع باك اند سيرفر","website-builder":"بناء موقع","analytics":"احصائيات زوار","ui-components":"واجهة مكونات","react":"ريأكت واجهة","vue":"فيو واجهة",
 "self-hosted":"استضافة ذاتية سيرفر","selfhosted":"استضافة ذاتية سيرفر","productivity":"انتاجية تنظيم","password-manager":"كلمات سر مدير","file-sharing":"مشاركة ملفات","erp":"شركة ادارة مخزون محاسبة","crm":"عملاء مبيعات","emulator":"محاكي العاب","home-automation":"بيت ذكي","chat":"شات مراسلة","email-client":"ايميل بريد","accounting":"محاسبة فواتير","backup":"نسخ احتياطي","game-engine":"العاب صناعة","vpn":"شبكة خاصة","rss-reader":"اخبار قراءة",
 "developer-tools":"ادوات مبرمجين برمجة","database":"قاعدة بيانات","cli":"سطر اوامر تيرمنال","terminal":"تيرمنال","devops":"نشر سيرفرات","docker":"دوكر حاويات","kubernetes":"كوبرنتس حاويات","code-editor":"محرر اكواد","programming-language":"لغة برمجة","api":"واجهة برمجة","testing":"اختبار","monitoring":"مراقبة","git":"جيت اكواد","low-code":"بدون كود","orm":"قاعدة بيانات","ci-cd":"نشر اتمتة",
 "machine-learning":"تعلم الة ذكاء اصطناعي","llm":"ذكاء اصطناعي نموذج لغوي شات","deep-learning":"تعلم عميق ذكاء اصطناعي","chatbot":"شات بوت","ai-agents":"وكيل ذكاء اصطناعي","computer-vision":"رؤية صور فيديو","nlp":"لغة نصوص ذكاء","speech-recognition":"تفريغ صوت نص","text-to-speech":"نص لصوت قراءة","stable-diffusion":"توليد صور","data-science":"تحليل بيانات","rag":"شات مع ملفات",
 "mcp-server":"ام سي بي سيرفر وكيل","model-context-protocol":"ام سي بي بروتوكول وكيل","agent-skills":"مهارات وكيل","claude-skills":"مهارات كلود",
 "encryption":"تشفير حماية","privacy":"خصوصية","vulnerability-scanner":"فحص ثغرات","firewall":"جدار حماية","antivirus":"فيروسات حماية","authentication":"تسجيل دخول مصادقة","security-tools":"امان حماية","secrets-management":"كلمات سر مفاتيح","ssl":"شهادة https","waf":"حماية موقع","intrusion-detection":"كشف اختراق",
}
GEN = {"docs":"مستندات ملفات","design":"تصميم صور","motion":"فيديو صوت","web":"مواقع ويب","apps":"تطبيق برنامج","dev":"برمجة مبرمجين","ai":"ذكاء اصطناعي","sec":"امان حماية","mcp":"ام سي بي سيرفر","skills":"مهارات وكيل"}
STOP = set("with from that this your have into more than their about which using used when also open source free fast simple powerful modern tool tools based built make makes easy easily like just what where".split())

def gh(url):
    req = urllib.request.Request(url, headers={"Accept":"application/vnd.github+json","User-Agent":"finder-catalog",
        **({"Authorization":"Bearer "+TOKEN} if TOKEN else {})})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)

def pretty(n):
    return n if any(c.isupper() for c in n) else re.sub(r"[-_.]+"," ",n).title().replace(" ","") if len(n)<4 else re.sub(r"[-_]+"," ",n).title() if "-" in n or "_" in n else n

def latin_ok(d):
    letters = [c for c in d if c.isalpha()]
    return bool(letters) and sum(1 for c in letters if ord(c) < 128) / len(letters) >= 0.9

def main():
    db = json.load(open("tools.json", encoding="utf-8"))
    known = {t["repo"].lower() for t in db["tools"]}
    names = {t["name"].lower() for t in db["tools"]}
    today = datetime.date.today()
    # prune earlier automatic entries that fail the stricter filters
    GENW = set(" ".join(GEN.values()).split())
    for t in db["tools"]:
        if t.get("auto") and not t.get("ar"):
            t["kw"] = [k for k in t["kw"] if k not in GENW]
    db["tools"] = [t for t in db["tools"] if not (t.get("auto") and not t.get("ar") and (not latin_ok(t["desc"]) or BAD_NAME.search(t["name"]) or BAD_DESC.search(t["desc"])))]
    try:
        db["tools"] = [t for t in db["tools"] if t["repo"].lower() not in {r.lower() for r in json.load(open("catalog/remove.json", encoding="utf-8"))}]
        REMOVED = {r.lower() for r in json.load(open("catalog/remove.json", encoding="utf-8"))}
    except Exception:
        REMOVED = set()
    known = {t["repo"].lower() for t in db["tools"]} | REMOVED
    names = {t["name"].lower() for t in db["tools"]}
    added = []
    quota_default = -(-MAX_NEW // len(TOPICS))
    for cat, topics in TOPICS.items():
        quota = CAT_QUOTA.get(cat, quota_default)
        n_cat = 0
        for tp in topics:
            if n_cat >= quota: break
            for page in (1, 2):
                q = urllib.parse.quote("topic:%s stars:>=%d archived:false fork:false %s" % (tp, CAT_MIN.get(cat, MIN_STARS), CAT_ANCHOR.get(cat, "")))
                try:
                    res = gh("https://api.github.com/search/repositories?q=%s&sort=stars&order=desc&per_page=100&page=%d" % (q, page))
                except Exception:
                    time.sleep(8); break
                time.sleep(2.2)
                for g in res.get("items", []):
                    if n_cat >= quota: break
                    repo = g["full_name"]
                    if repo.lower() in known: continue
                    spdx = (g.get("license") or {}).get("spdx_id") or ""
                    top = set(g.get("topics") or [])
                    desc = (g.get("description") or "").strip()
                    if spdx not in OK or g.get("archived") or g.get("fork") or g.get("is_template") or g.get("disabled"): continue
                    if not desc or len(desc) < 15 or not latin_ok(desc) or top & BAD_TOPICS or BAD_NAME.search(g["name"]) or BAD_DESC.search(desc): continue
                    pushed = datetime.datetime.strptime(g["pushed_at"][:10], "%Y-%m-%d").date()
                    if (today - pushed).days > MAX_IDLE_DAYS: continue
                    if not re.search(r"[A-Za-z]", g["name"]): continue
                    if g["name"].lower() in names: continue
                    desc = re.sub(r"\s+", " ", re.sub(r":[a-z_0-9+-]+:", "", desc)).strip()[:160]
                    kw = [g["name"].lower()] + sorted(top)[:8]
                    for t in [tp] + sorted(top):
                        if t in AR: kw += AR[t].split()
                    kw += [w for w in re.findall(r"[a-z]{4,}", desc.lower()) if w not in STOP][:8]
                    seen, out = set(), []
                    for k in kw:
                        if k not in seen: seen.add(k); out.append(k)
                    db["tools"].append({"name": g["name"], "repo": repo, "cat": cat, "desc": desc, "kw": out,
                        "stars": g["stargazers_count"], "lic": spdx, "checked": str(today), "auto": True})
                    known.add(repo.lower()); names.add(g["name"].lower()); added.append(repo); n_cat += 1
                if len(res.get("items", [])) < 100: break
    json.dump(db, open("tools.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("auto added", len(added), "total", len(db["tools"]))

main()
