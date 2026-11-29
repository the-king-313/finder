"""Daily discovery of new open-source tools for Finder.

Finds candidate repos on GitHub and writes them to candidates.json as "pending".
It never touches tools.json: a person reviews each candidate before it appears on the site.
"""
import json, os, urllib.request, urllib.parse
from datetime import datetime, timedelta, timezone

TOKEN = os.environ["GH_TOKEN"]
MAX_NEW = 5          # new candidates per day
MIN_STARS = 3000     # quality floor
ACTIVE_DAYS = 365    # must have been pushed within a year

# Clear open-source licenses only (GitHub SPDX ids). NOASSERTION/custom licenses are skipped.
OK_LICENSES = {
    "MIT", "MIT-0", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "0BSD", "Zlib",
    "Unlicense", "MPL-2.0", "GPL-2.0", "GPL-3.0", "LGPL-2.1", "LGPL-3.0", "AGPL-3.0",
    "EPL-2.0", "BSL-1.0",
}

TOPICS = {
    "motion": ["video-editor", "video-editing", "audio-editor", "screen-recorder", "animation", "motion-graphics"],
    "web": ["static-site-generator", "cms", "css-framework", "frontend-framework"],
    "apps": ["game-engine", "cross-platform", "desktop-app"],
    "design": ["design-tool", "image-editor", "vector-graphics"],
    "dev": ["database", "code-editor", "devops", "api-client"],
    "ai": ["llm", "speech-recognition", "workflow-automation", "text-to-speech", "image-generation"],
    "sec": ["vulnerability-scanner", "security-tools"],
}

SKIP_WORDS = ("awesome", "tutorial", "interview", "roadmap", "cheatsheet", "cheat-sheet",
              "course", "learn", "book", "list of", "curated", "boilerplate", "template", "dotfiles")


def api(path, params=None):
    url = "https://api.github.com" + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={
        "Authorization": "Bearer " + TOKEN,
        "Accept": "application/vnd.github+json",
        "User-Agent": "finder-discovery"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


tools = load("tools.json", {"tools": []})["tools"]
db = load("candidates.json", {"candidates": []})
known = {t["repo"].lower() for t in tools} | {c["repo"].lower() for c in db["candidates"]}

since = (datetime.now(timezone.utc) - timedelta(days=ACTIVE_DAYS)).strftime("%Y-%m-%d")
found = {}
for cat, topics in TOPICS.items():
    for topic in topics:
        q = f"topic:{topic} stars:>{MIN_STARS} archived:false fork:false is:public pushed:>{since}"
        try:
            res = api("/search/repositories", {"q": q, "sort": "stars", "order": "desc", "per_page": 15})
        except Exception as e:
            print("skip", topic, e)
            continue
        for it in res.get("items", []):
            repo = it["full_name"]
            if repo.lower() in known or repo in found:
                continue
            lic = (it.get("license") or {}).get("spdx_id")
            if lic not in OK_LICENSES:
                continue
            text = (repo + " " + (it.get("description") or "") + " " + " ".join(it.get("topics") or [])).lower()
            if any(w in text for w in SKIP_WORDS):
                continue
            if it.get("is_template") or it.get("disabled") or not it.get("description"):
                continue
            found[repo] = {
                "repo": repo,
                "name": it["name"],
                "stars": it["stargazers_count"],
                "license": lic,
                "desc_en": it["description"],
                "topics": (it.get("topics") or [])[:8],
                "cat": cat,
                "found": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
                "status": "pending",
            }

new = sorted(found.values(), key=lambda c: -c["stars"])[:MAX_NEW]
db["candidates"].extend(new)
with open("candidates.json", "w", encoding="utf-8") as f:
    json.dump(db, f, ensure_ascii=False, indent=1)
print("new candidates:", [c["repo"] for c in new])
