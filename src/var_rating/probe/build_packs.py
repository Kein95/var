"""Build one frozen evidence pack per probe record so every judge model reads identical input.

Pack = up to 6 pages (website + URLs the collectors cited in sources_signal/sources_anchor),
HTML stripped, 5k chars each. Written to data/probe-evidence/<id>.json.
"""
import json
import re
import sys
import urllib.request

from var_rating.paths import DATA, OUTPUT

PROBE = json.load(open(DATA / "probe-set-20.json", encoding="utf-8"))
SCORED = {r["id"]: r for r in json.load(open(OUTPUT / "var-scored.json", encoding="utf-8"))}
OUT = DATA / "probe-evidence"
MAX_PAGES, MAX_CHARS = 6, 5000
UA = {"User-Agent": "Mozilla/5.0 (VAR evidence collector; academic use)"}


def strip_html(html):
    html = re.sub(r"(?is)<(script|style|nav|footer|noscript).*?</\1>", " ", html)
    text = re.sub(r"(?s)<[^>]+>", " ", html)
    return re.sub(r"\s+", " ", text).strip()


def fetch(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as resp:
            return strip_html(resp.read(400_000).decode("utf-8", "ignore"))[:MAX_CHARS], None
    except Exception as e:  # ponytail: record the failure, judges must treat missing pages as null
        return "", str(e)[:120]


def candidate_urls(r):
    urls = [r.get("website")]
    for k in ("sources_signal", "sources_anchor", "sources"):
        v = r.get(k)
        if isinstance(v, list):
            urls += [u for u in v if isinstance(u, str)]
        elif isinstance(v, str):
            urls += re.findall(r"https?://\S+", v)
    seen, out = set(), []
    for u in urls:
        if u and u.startswith("http") and u not in seen:
            seen.add(u)
            out.append(u.rstrip(").,;"))
    return out[:MAX_PAGES]


if __name__ == "__main__":
    only = set(sys.argv[1:])
    OUT.mkdir(exist_ok=True)
    for p in PROBE:
        if only and p["id"] not in only:
            continue
        r = SCORED[p["id"]]
        pages = []
        for u in candidate_urls(r):
            text, err = fetch(u)
            pages.append({"url": u, "text": text, "error": err})
        json.dump({"id": p["id"], "name": p["name"], "website": p["website"], "pages": pages},
                  open(OUT / f"{p['id']}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        ok = sum(1 for x in pages if x["text"])
        print(f"{p['id']:28} pages={len(pages)} ok={ok}")
