"""Merge per-record judge outputs (data/probe-parts/<judge>/<id>.json, written by agent judges)
into data/probe-<judge>.json — the shape var_rating.invariance reads."""
import json
import re

from var_rating.paths import DATA

for jdir in (DATA / "probe-parts").iterdir():
    if not jdir.is_dir():
        continue
    merged = {}
    for f in sorted(jdir.glob("*.json")):
        txt = open(f, encoding="utf-8-sig").read()
        m = re.search(r"\{.*\}", txt, re.S)  # tolerate stray fences
        try:
            merged[f.stem] = json.loads(m.group(0)) if m else {"_raw_error": "no json"}
        except Exception as e:
            merged[f.stem] = {"_raw_error": str(e)[:120]}
        merged[f.stem].setdefault("_raw_error", None)
    json.dump(merged, open(DATA / f"probe-{jdir.name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(jdir.name, len(merged), "errors", sum(1 for v in merged.values() if v["_raw_error"]))
