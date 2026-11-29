"""Quality gate for Finder's catalog.

Reads catalog/seed.json (hand-written entries: Arabic description and keywords),
checks every repo against the live GitHub API, and adds to tools.json only the
ones that pass. Entries that fail are logged in catalog/rejected.json.
The existing entries in tools.json are never changed or removed.
"""
import json, os, sys, urllib.request, urllib.error, datetime

TOKEN = os.environ.get("GITHUB_TOKEN", "")
MIN_STARS = 1000
MAX_IDLE_DAYS = 548  # about 18 months
OK_LICENSES = {"MIT","Apache-2.0","GPL-2.0","GPL-3.0","AGPL-3.0","LGPL-2.1","LGPL-3.0",
  "BSD-2-Clause","BSD-3-Clause","MPL-2.0","ISC","Unlicense","0BSD","Zlib","BSL-1.0","CC0-1.0",
  "GPL-2.0-only","GPL-3.0-only","AGPL-3.0-only","LGPL-2.1-only","GPL-2.0-or-later","GPL-3.0-or-later","MPL-2.0"}

def api(repo):
    req = urllib.request.Request("https://api.github.com/repos/" + repo,
        headers={"Accept": "application/vnd.github+json", "User-Agent": "finder-catalog",
                 **({"Authorization": "Bearer " + TOKEN} if TOKEN else {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def main():
    seed = json.load(open("catalog/seed.json", encoding="utf-8"))
    db = json.load(open("tools.json", encoding="utf-8"))
    have_cat = {c["id"] for c in db["categories"]}
    for c in seed.get("new_categories", []):
        if c["id"] not in have_cat:
            db["categories"].append(c); have_cat.add(c["id"])
    known = {t["repo"].lower() for t in db["tools"]}
    try:
        rejected = json.load(open("catalog/rejected.json", encoding="utf-8"))
    except Exception:
        rejected = {}
    today = datetime.date.today()
    added, skipped = [], []
    for e in seed["tools"]:
        repo = e["repo"]
        if repo.lower() in known:
            continue
        if repo in rejected and rejected[repo].get("day") == str(today):
            continue
        try:
            g = api(repo)
        except urllib.error.HTTPError as ex:
            rejected[repo] = {"reason": "api error %s" % ex.code, "day": str(today)}; continue
        except Exception as ex:
            rejected[repo] = {"reason": "api failure", "day": str(today)}; continue
        why = None
        spdx = (g.get("license") or {}).get("spdx_id") or ""
        pushed = datetime.datetime.strptime(g["pushed_at"][:10], "%Y-%m-%d").date()
        if g.get("archived"): why = "archived"
        elif g.get("disabled"): why = "disabled"
        elif spdx not in OK_LICENSES: why = "licence not clearly open source: %s" % (spdx or "none")
        elif g["stargazers_count"] < MIN_STARS: why = "stars below %d" % MIN_STARS
        elif (today - pushed).days > MAX_IDLE_DAYS: why = "no activity for 18 months"
        elif e["cat"] not in have_cat: why = "unknown category"
        elif not e.get("kw") or len(e["kw"]) < 4 or not e.get("desc"): why = "missing keywords or description"
        if why:
            rejected[repo] = {"reason": why, "day": str(today)}; skipped.append(repo); continue
        rejected.pop(repo, None)
        item = dict(e)
        item["repo"] = g["full_name"]
        item["stars"] = g["stargazers_count"]
        item["lic"] = spdx
        item["checked"] = str(today)
        db["tools"].append(item); known.add(repo.lower()); added.append(repo)
    json.dump(db, open("tools.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.makedirs("catalog", exist_ok=True)
    json.dump(rejected, open("catalog/rejected.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("added", len(added), "skipped", len(skipped), "total", len(db["tools"]))
    for r in skipped: print("skip", r, rejected[r]["reason"])

main()
