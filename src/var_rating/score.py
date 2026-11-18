"""VAR pipeline: merge collector shards -> validate -> score -> tier -> export.

Credibility score uses SIGNAL fields only (never A1/A2/A3 anchors) so anchors stay
held out for validation.  Popularity index uses reach fields.  Tier = 2-D grid.
Weights live in WEIGHTS so the paper's pre-registration can freeze this file.
"""
import glob
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from var_rating.paths import DATA
from var_rating.paths import OUTPUT as OUT

ENUMS = {
    "organiser_type": {"federation", "government", "nonprofit", "university", "private", "opaque"},
    "entry_mode": {"selective", "open-free", "open-fee", None},
    "fee_model": {"free", "entry", "travel", "medal", None},
    "A1_federation": {"Y", "N", None},
    "A3_press_independent": {"Y", "P", "N", None},
    # Decision Q2: "mentioned in press" != "vetted by press". Investigative = independent analysis/exposé;
    # coverage = results/announcement reporting; PR = sponsored/reprinted organiser copy.
    "A3_kind": {"investigative", "coverage", "PR", None},
    "vn_participation": {"Y", "P", "N", "U"},
}

# Decision Q1: a ministry-subordinate institute co-organising (e.g. VNIES) is not a ministry whitelist.
# Suffix "-affiliated" keeps the fact but is excluded from "listed" in validation.
A2_AFFILIATED_SUFFIX = "-affiliated"

# Decision Q3: child-protection gate (F4 child-data-no-consent / F6 personal-bank-account -> cap B-).
# Declared in v1, INACTIVE until F4/F6 are collected for the VN-active set (see coding-manual-v1.md §4).
CHILD_GATE_ACTIVE = False
CHILD_GATE_FLAGS = {"child-data-no-consent", "personal-bank-account"}

# ---- credibility-risk weights (signal only; higher = more risk). Max 100. ----
WEIGHTS = {
    "organiser_type": {"federation": 0, "government": 0, "nonprofit": 0, "university": 0, "private": 10, "opaque": 20},
    "entry_mode": {"selective": 0, "open-free": 3, "open-fee": 10},
    "fee_model": {"free": 0, "entry": 5, "travel": 12, "medal": 20},
    "jury_published": {"Y": 0, "N": 8},
    "results_archive": {"Y": 0, "N": 8},
    "award_rate": [(None, 6), (15, 0), (30, 6), (50, 14), (101, 22)],  # (upper_bound_pct, risk); None = unpublished
    "flag_each": 4,
    "flag_cap": 12,
}
RISK_MAX = 100

# ---- popularity index 0-100 ----
POP = {
    "countries": [(1, 0), (5, 10), (15, 20), (40, 30), (1000, 40)],  # upper bound -> pts
    "entrants": [(1000, 0), (10000, 8), (100000, 16), (10**9, 25)],
    "years": [(3, 0), (10, 8), (25, 14), (200, 20)],
    "wiki": 10,
    "vn": {"Y": 5, "P": 2, "N": 0, "U": 0},
}


def bucket(value, table):
    if value is None:
        return table[0][1] if table[0][0] is None else 0
    for ub, pts in table:
        if ub is None:
            continue
        if value < ub:
            return pts
    return table[-1][1]


def risk_score(r):
    s = WEIGHTS["organiser_type"].get(r.get("organiser_type"), 10)
    s += WEIGHTS["entry_mode"].get(r.get("entry_mode"), 5)
    s += WEIGHTS["fee_model"].get(r.get("fee_model"), 5)
    s += WEIGHTS["jury_published"].get(r.get("jury_published"), 4)
    s += WEIGHTS["results_archive"].get(r.get("results_archive"), 4)
    s += bucket(r.get("award_rate_pct"), WEIGHTS["award_rate"])
    s += min(len(r.get("flags") or []) * WEIGHTS["flag_each"], WEIGHTS["flag_cap"])
    return min(s, RISK_MAX)


INTL_WORDS = ("international", "world", "global", "asia", "quốc tế", "olympiad", "olympic")


def add_derived_flags(r):
    """Mechanical flag (v1.1): self-styled international/olympiad brand with no verifiable
    multi-country results. Derived here, never judged, so every coder gets it identically."""
    name = (r.get("name") or "").lower()
    flags = list(r.get("flags") or [])
    if (any(w in name for w in INTL_WORDS) and r.get("organiser_type") in ("private", "opaque")
            and (r.get("countries_participating") or 0) <= 3 and "intl-claim-unverifiable" not in flags):
        flags.append("intl-claim-unverifiable")
    r["flags"] = flags
    return r


def popularity(r):
    p = bucket(r.get("countries_participating"), POP["countries"])
    p += bucket(r.get("entrants_annual"), POP["entrants"])
    p += bucket(r.get("A4_years_verified"), POP["years"])
    p += POP["wiki"] if r.get("wiki_article") == "Y" else 0
    p += POP["vn"].get(r.get("vn_participation"), 0)
    return min(p, 100)


def cred_band(risk):
    return "C-High" if risk <= 20 else ("C-Mid" if risk <= 45 else "C-Low")


def pop_band(p):
    return "P-High" if p >= 55 else ("P-Mid" if p >= 30 else "P-Low")


# 2-D grid -> tier label. Credibility dominates; popularity refines.
TIER = {
    ("C-High", "P-High"): "S", ("C-High", "P-Mid"): "A", ("C-High", "P-Low"): "A-",
    ("C-Mid", "P-High"): "B+", ("C-Mid", "P-Mid"): "B", ("C-Mid", "P-Low"): "B-",
    ("C-Low", "P-High"): "C", ("C-Low", "P-Mid"): "C-", ("C-Low", "P-Low"): "D",
}


TIER_ORDER = ["S", "A", "A-", "B+", "B", "B-", "C", "C-", "D"]


def apply_gates(r):
    """Hard gates from the metrics research (§4): anchors may FLOOR/CAP the final tier
    (applied output) but never enter the risk score (kept signal-only for validation).
    - A1 federation-recognised -> floor A (regional federations with few countries stay A).
    - private/opaque + award_rate > 50 + no results archive -> cap C.
    """
    t = r["tier_grid"]
    i = TIER_ORDER.index(t)
    if r.get("A1_federation") == "Y":
        i = min(i, TIER_ORDER.index("A"))
    if (r.get("organiser_type") in ("private", "opaque")
            and (r.get("award_rate_pct") or 0) > 50
            and r.get("results_archive") == "N"):
        i = max(i, TIER_ORDER.index("C"))
    if CHILD_GATE_ACTIVE and CHILD_GATE_FLAGS & set(r.get("flags") or []):
        i = max(i, TIER_ORDER.index("B-"))
    return TIER_ORDER[i]


# Cross-shard duplicates: canonical id <- [duplicate ids]. Duplicate's non-null fields fill
# the canonical's nulls; vn_participation upgrades to Y when any copy says Y; sources union.
MERGE_MAP = {
    "isef": ["regeneron-isef"],
    "wro": ["wro-world-robot-olympiad"],
    "john-locke-essay-competition": ["john-locke-institute-essay-competition"],
    "sasmo": ["sasmo-singapore-math-olympiad", "sasmo-vn"],
    "smc-smgf": ["singa-legacy"],
    "hkiso": ["hkiso-vn"],
    "hippo-english-olympiad": ["hippo-vn"],
    "timo": ["timo-vn"],
    "hkimo": ["hkimo-vn"],
    "seamo": ["seamo-vn"],
    "fmo": ["fmo-vn"],
    "ikmc": ["ikmc-vn"],
    "asmo-goa": ["asmo-vn"],
    "hsg-quoc-gia": ["vmo-vietnam"],
    "iol-linguistics": ["iol-vn"],
    "bebras-international": ["bebras-vn"],
    "toefl-junior-primary-challenge-vn": ["toefl-primary-challenge-vn"],
}
# Collector errors caught in review: private operators are never federation-recognised.
FIXES = {
    "dr-ct": {"A1_federation": "N"},
    "bebras-international": {"A1_federation": "N"},
}


# Scope (user decision 2026-09-15): academic-subject contests only. Drop science fairs, robotics,
# essay/debate/speaking, business/arts/MUN. Keep geography/economics olympiads under "other".
EXCLUDE_SUBJECTS = {"science-fair", "robotics-stem", "essay-debate"}
KEEP_OTHER = {"igeo-geography", "ieo-economics", "veo-vietnam-economics-olympiad", "national-economics-challenge", "hkico-vn"}
# Decision Q5: multi-subject academic contests stay; TV game shows are not contests.
EXCLUDE_IDS = {"duong-len-dinh-olympia"}


def in_scope(r):
    if r["id"] in EXCLUDE_IDS or r.get("subject") in EXCLUDE_SUBJECTS:
        return False
    if r.get("subject") == "other" and r["id"] not in KEEP_OTHER:
        return False
    return True


def merge_duplicates(recs):
    by_id = {r["id"]: r for r in recs}
    drop = set()
    for canon, dups in MERGE_MAP.items():
        if canon not in by_id:
            continue
        c = by_id[canon]
        for d in dups:
            if d not in by_id:
                continue
            x = by_id[d]
            for k, v in x.items():
                if k.startswith("_"):
                    continue
                if c.get(k) in (None, [], "") and v not in (None, [], ""):
                    c[k] = v
            if x.get("vn_participation") == "Y":
                c["vn_participation"] = "Y"
            c["sources"] = sorted(set((c.get("sources") or []) + (x.get("sources") or [])))
            c["aliases"] = sorted(set((c.get("aliases") or []) + (x.get("aliases") or []) + [x["name"]]))
            c["notes"] = ((c.get("notes") or "") + " | merged " + d + ": " + (x.get("notes") or ""))[:600]
            drop.add(d)
    for rid, patch in FIXES.items():
        if rid in by_id:
            by_id[rid].update(patch)
    return [r for r in recs if r["id"] not in drop]


def validate(r, shard):
    errs = []
    for k, allowed in ENUMS.items():
        if r.get(k) not in allowed:
            errs.append(f"{k}={r.get(k)!r}")
    if not r.get("sources"):
        errs.append("no sources")
    if not r.get("id"):
        errs.append("no id")
    return [f"[{shard}:{r.get('id')}] {e}" for e in errs]


XLSX_COLS = ["id", "name", "subject", "level", "organiser_name", "organiser_type", "organiser_country", "network",
             "founded_year", "entry_mode", "fee_model", "fee_usd", "award_rate_pct", "jury_published", "results_archive",
             "countries_participating", "entrants_annual", "A4_years_verified", "wiki_article", "vn_participation",
             "A1_federation", "A2_ministry_whitelist", "A3_press_independent", "A3_kind", "risk", "cred_band", "popularity",
             "pop_band", "tier_grid", "tier", "confidence", "website", "_shard"]


def export_xlsx(recs):
    from openpyxl import Workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "VAR"
    ws.append(XLSX_COLS)
    for r in sorted(recs, key=lambda x: (TIER_ORDER.index(x["tier"]), x["risk"], -x["popularity"])):
        ws.append([", ".join(v) if isinstance(v, list) else v for v in (r.get(c) for c in XLSX_COLS)])
    ws2 = wb.create_sheet("VN")
    ws2.append(XLSX_COLS)
    for r in sorted((x for x in recs if x.get("vn_participation") == "Y"),
                    key=lambda x: (TIER_ORDER.index(x["tier"]), x["risk"])):
        ws2.append([", ".join(v) if isinstance(v, list) else v for v in (r.get(c) for c in XLSX_COLS)])
    wb.save(OUT / "var-scored.xlsx")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(exist_ok=True)
    recs, errs, seen = [], [], {}
    for f in sorted(glob.glob(str(DATA / "shard-*.json"))):
        try:
            shard = json.load(open(f, encoding="utf-8-sig"))
        except Exception as e:  # ponytail: report, don't crash the whole merge
            errs.append(f"[{Path(f).name}] unreadable: {e}")
            continue
        for r in shard:
            errs += validate(r, Path(f).name)
            key = (r.get("id") or r.get("name", "")).lower()
            if key in seen:
                errs.append(f"[{Path(f).name}] duplicate id {key} (also in {seen[key]})")
                continue
            seen[key] = Path(f).name
            r["_shard"] = Path(f).name
            recs.append(r)

    recs = merge_duplicates(recs)
    excluded = [r["id"] for r in recs if not in_scope(r)]
    recs = [r for r in recs if in_scope(r)]
    (OUT / "excluded-out-of-scope.txt").write_text("\n".join(excluded), encoding="utf-8", newline="\n")
    for r in recs:
        if r.get("subject") == "multi":
            r["subject"] = "multi-academic"
    # optional patch files (patch-*.json: {id: {field: value}}) from follow-up collectors
    for f in sorted(glob.glob(str(DATA / "patch-*.json"))):
        patches = json.load(open(f, encoding="utf-8-sig"))
        by_id = {r["id"]: r for r in recs}
        for rid, p in patches.items():
            if rid in by_id:
                by_id[rid].update({k: v for k, v in p.items() if v is not None})
    for r in recs:
        # years fallback: verified editions unknown -> age since first edition
        if not r.get("A4_years_verified") and r.get("founded_year"):  # 0 = collector "not counted"
            r["A4_years_verified"] = 2026 - r["founded_year"]
        # A3 re-tag found only sponsored/reprinted copy -> by definition "P", not "Y"
        if r.get("A3_kind") == "PR" and r.get("A3_press_independent") == "Y":
            r["A3_press_independent"] = "P"
        add_derived_flags(r)
        r["risk"] = risk_score(r)
        r["popularity"] = popularity(r)
        r["cred_band"] = cred_band(r["risk"])
        r["pop_band"] = pop_band(r["popularity"])
        r["tier_grid"] = TIER[(r["cred_band"], r["pop_band"])]
        r["tier"] = apply_gates(r)

    # newline="\n": outputs are byte-identical on every OS, so the SHA-256 in the README holds
    with open(OUT / "var-scored.json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump(recs, fh, ensure_ascii=False, indent=1)
    (OUT / "validation-errors.txt").write_text("\n".join(errs), encoding="utf-8", newline="\n")

    try:
        export_xlsx(recs)
    except ImportError:  # openpyxl is optional; the JSON output above is the released artefact
        print("openpyxl not installed, xlsx export skipped")
    print("records:", len(recs), "| validation issues:", len(errs))
    print("tiers:", dict(sorted(Counter(r["tier"] for r in recs).items())))
    # held-out anchor check: A1 federation vs risk band (anchors never in score)
    tab = defaultdict(Counter)
    for r in recs:
        tab[r.get("A1_federation")][r["cred_band"]] += 1
    print("A1 x cred_band:", {k: dict(v) for k, v in tab.items()})
    nets = defaultdict(list)
    for r in recs:
        if r.get("network"):
            nets[r["network"]].append(r["risk"])
    print("networks:", {k: (len(v), round(sum(v) / len(v), 1)) for k, v in sorted(nets.items(), key=lambda x: -len(x[1]))[:12]})
    vn = [r for r in recs if r.get("vn_participation") == "Y"]
    print("VN-active:", len(vn), dict(sorted(Counter(r["tier"] for r in vn).items())))


if __name__ == "__main__":
    main()
