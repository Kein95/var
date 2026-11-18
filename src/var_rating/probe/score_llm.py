"""Score the 20 probe records with one LLM judge via the local 9router gateway (OpenAI-compatible).

Invariance protocol (coding-manual-v1 §0/§1): one record per fresh context, identical evidence pack,
identical instruction, JSON-only output, null when not quotable. Never sees existing tiers.

  set NINE_ROUTER_KEY=...   (gateway key; never printed; see .env.example)
  python -m var_rating.probe.score_llm ag/gemini-3.7-flash-high
  python -m var_rating.probe.score_llm kr/gpt-5.6-sol
  python -m var_rating.probe.score_llm kr/claude-opus-5

Writes data/probe-<model-slug>.json  {id: {fields..., "_raw_error": str|None}}
"""
import json
import os
import re
import sys
import urllib.request

from var_rating.paths import DATA

BASE = os.environ.get("NINE_ROUTER_BASE", "http://localhost:20128/v1")
KEY = os.environ.get("NINE_ROUTER_KEY") or os.environ.get("OPENAI_API_KEY", "")
EVID = DATA / "probe-evidence"
FIELDS = ["organiser_type", "entry_mode", "fee_model", "award_rate_pct", "jury_published", "results_archive",
          "countries_participating", "wiki_article", "flags"]

INSTRUCTION = open(DATA / "probe-judge-instruction.txt", encoding="utf-8").read()  # shared with human/agent judges


def call(model, messages):
    payload = {"model": model, "messages": messages, "temperature": 0, "max_tokens": 4000}
    if model.startswith("glm"):
        payload["thinking"] = {"type": "disabled"}  # z.ai: reasoning otherwise eats the token budget, content comes back empty
    body = json.dumps(payload).encode()
    req = urllib.request.Request(f"{BASE}/chat/completions", data=body, method="POST",
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {KEY}",
                                          "User-Agent": "Mozilla/5.0"})  # tunnel front returns 403 for Python-urllib UA
    with urllib.request.urlopen(req, timeout=180) as resp:
        raw = resp.read().decode("utf-8")
        if not resp.headers.get("Content-Type", "").startswith("text/event-stream"):
            return json.loads(raw)["choices"][0]["message"]["content"]
    # some gateway models stream regardless of `stream`; stitch the deltas back together
    parts = []
    for line in raw.splitlines():
        if line.startswith("data: ") and line[6:].strip() != "[DONE]":
            for ch in json.loads(line[6:]).get("choices", []):
                parts.append(ch.get("delta", {}).get("content") or "")
    return "".join(parts)


def parse_json(text):
    m = re.search(r"\{.*\}", text, re.S)
    return json.loads(m.group(0)) if m else None


def score_one(model, pack):
    pages = "\n\n".join(f"### PAGE {i+1}: {p['url']}\n{p['text'] or '[unreachable: ' + str(p['error']) + ']'}"
                        for i, p in enumerate(pack["pages"]))
    user = f"Competition: {pack['name']} ({pack['website']})\n\n{pages}\n\nReturn the JSON now."
    raw = call(model, [{"role": "system", "content": INSTRUCTION}, {"role": "user", "content": user}])
    out = parse_json(raw) or {}
    out["_raw_error"] = None if out else (raw[:300] or "empty content")
    return out


if __name__ == "__main__":
    model = sys.argv[1]
    if not KEY:
        sys.exit("set NINE_ROUTER_KEY (or OPENAI_API_KEY) for the gateway")
    slug = re.sub(r"[^a-z0-9.]+", "-", model.lower())
    out_path = DATA / f"probe-{slug}.json"
    results = json.load(open(out_path, encoding="utf-8")) if out_path.exists() else {}
    for f in sorted(EVID.glob("*.json")):
        pack = json.load(open(f, encoding="utf-8"))
        if pack["id"] in results and not results[pack["id"]].get("_raw_error"):
            continue  # resumable
        try:
            results[pack["id"]] = score_one(model, pack)
        except Exception as e:
            results[pack["id"]] = {"_raw_error": str(e)[:300]}
        json.dump(results, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        r = results[pack["id"]]
        print(f"{pack['id']:28} {'ERR ' + r['_raw_error'][:60] if r.get('_raw_error') else 'ok ' + str({k: r.get(k) for k in FIELDS[:6]})}")
