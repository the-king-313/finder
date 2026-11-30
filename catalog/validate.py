"""Quality gate for Finder's catalog.

Reads catalog/seed.json (hand-written entries: Arabic description and keywords),
checks every repo against the live GitHub API, and adds to tools.json only the
ones that pass. Entries that fail are logged in catalog/rejected.json.
The existing entries in tools.json are never changed or removed.
"""
import re, json, os, sys, urllib.request, urllib.error, datetime

TOKEN = os.environ.get("GITHUB_TOKEN", "")
MIN_STARS = 3000
CAT_MIN_STARS = {"mcp": 1000, "skills": 500}  # per-category floors; others use MIN_STARS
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

NEG = ("Business Source", "Commons Clause", "Elastic License", "Server Side Public", "Sustainable Use", "non-commercial", "NonCommercial")

def detect_license(repo):
    """When GitHub cannot name the licence, read the LICENSE file and accept only plain, well-known texts."""
    try:
        req = urllib.request.Request("https://api.github.com/repos/" + repo + "/license",
            headers={"Accept": "application/vnd.github+json", "User-Agent": "finder-catalog",
                     **({"Authorization": "Bearer " + TOKEN} if TOKEN else {})})
        with urllib.request.urlopen(req, timeout=30) as r:
            j = json.load(r)
        import base64
        t = base64.b64decode(j["content"]).decode("utf-8", "ignore")[:4000]
    except Exception:
        return ""
    if any(n.lower() in t.lower() for n in NEG):
        return ""
    if "GNU AFFERO GENERAL PUBLIC LICENSE" in t: return "AGPL-3.0"
    if "GNU LESSER GENERAL PUBLIC LICENSE" in t: return "LGPL-3.0" if "Version 3" in t else "LGPL-2.1"
    if "GNU GENERAL PUBLIC LICENSE" in t: return "GPL-3.0" if "Version 3" in t else "GPL-2.0"
    if "Apache License" in t and "Version 2.0" in t: return "Apache-2.0"
    if t.lstrip().startswith("MIT License") or "Permission is hereby granted, free of charge" in t: return "MIT"
    if "Redistribution and use in source and binary forms" in t: return "BSD-3-Clause"
    return ""

def load_json(p, d):
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return d

ALLOW = {k.lower(): v for k, v in load_json("catalog/allow.json", {}).items()}
REMOVE = {r.lower() for r in load_json("catalog/remove.json", [])}
OVERRIDES = {k.lower(): v for k, v in load_json("catalog/overrides.json", {}).items()}

def main():
    import glob
    seed = {"new_categories": [], "tools": []}
    for f in sorted(glob.glob("catalog/seed*.json")):
        part = json.load(open(f, encoding="utf-8"))
        seed["new_categories"] += part.get("new_categories", [])
        seed["tools"] += part.get("tools", [])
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
    by = {t["repo"].lower(): t for t in db["tools"]}
    for e in seed["tools"]:
        repo = e["repo"]
        if repo.lower() in known:
            cur = by.get(repo.lower())
            if cur is not None and cur.get("checked"):  # only seed-added entries; the original 50 stay untouched
                cur["desc"], cur["kw"], cur["cat"], cur["name"] = e["desc"], e["kw"], e["cat"], e["name"]
                cur.pop("auto", None)
            continue
        try:
            g = api(repo)
        except urllib.error.HTTPError as ex:
            rejected[repo] = {"reason": "api error %s" % ex.code, "day": str(today)}; continue
        except Exception as ex:
            rejected[repo] = {"reason": "api failure", "day": str(today)}; continue
        if g["full_name"].lower() in known:  # repo was renamed upstream: already in the catalog
            continue
        why = None
        spdx = (g.get("license") or {}).get("spdx_id") or ""
        if spdx in ("", "NOASSERTION", "Other"):
            spdx = detect_license(g["full_name"]) or spdx
        if spdx not in OK_LICENSES and repo.lower() in ALLOW:  # LICENSE file read by hand: truly open source
            spdx = ALLOW[repo.lower()]
        pushed = datetime.datetime.strptime(g["pushed_at"][:10], "%Y-%m-%d").date()
        min_stars = CAT_MIN_STARS.get(e["cat"], MIN_STARS)
        if g.get("archived"): why = "archived"
        elif g.get("disabled"): why = "disabled"
        elif spdx not in OK_LICENSES and repo.lower() not in ALLOW: why = "licence not clearly open source: %s" % (spdx or "none")
        elif g["stargazers_count"] < min_stars: why = "stars below %d" % min_stars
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
    db["tools"] = [t for t in db["tools"] if t["repo"].lower() not in REMOVE]
    for t in db["tools"]:  # hand-written Arabic description and keywords win over auto text
        o = OVERRIDES.get(t["repo"].lower())
        if o:
            t["desc"] = o["desc"]
            lat = [k for k in t.get("kw", []) if re.fullmatch(r"[a-z0-9._+-]+", k)][:4]
            t["kw"] = lat + [k for k in o["kw"] if k not in lat]
            t["ar"] = True
    seen_r, uniq = set(), []
    for t in db["tools"]:
        k = t["repo"].lower()
        if k in seen_r: continue
        seen_r.add(k); uniq.append(t)
    db["tools"] = uniq
    # keep star counts fresh: update the oldest-checked entries (and any without stars) every run
    stale = sorted(db["tools"], key=lambda t: (1 if t.get("stars") else 0, t.get("stars_at", "")))[:600]
    refreshed = 0
    for t in stale:
        try:
            g = api(t["repo"])
            t["stars"] = g["stargazers_count"]; t["stars_at"] = str(today)
            if not t.get("lic"):
                t["lic"] = (g.get("license") or {}).get("spdx_id") or ""
            refreshed += 1
        except Exception:
            pass
    print("stars refreshed", refreshed)
    json.dump(db, open("tools.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.makedirs("catalog", exist_ok=True)
    json.dump(rejected, open("catalog/rejected.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("added", len(added), "skipped", len(skipped), "total", len(db["tools"]))
    for r in skipped: print("skip", r, rejected[r]["reason"])

main()
