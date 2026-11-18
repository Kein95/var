"""Agent-invariance test: do different judge models, given identical evidence, produce the same codes and tier?

Reads every data/probe-<model>.json (from var_rating.probe.score_llm), computes
  - Fleiss kappa per enum field (null counted as its own category),
  - numeric agreement for award_rate_pct / countries_participating (pairwise |diff|, % within tolerance),
  - tier per rater via the frozen scoring functions, gates included (popularity + A1 anchor taken from the
    pipeline record, so the test compares the published tier), pairwise tier agreement exact / within 1 step,
  - agreement of each rater with the pipeline tier (probe-set-20-truth.json).
Writes output/invariance-summary.json. Thresholds from coding-manual-v1 §5: kappa >= 0.7, tier +-1 >= 90 %.
"""
import json
import sys
from collections import Counter
from itertools import combinations

from var_rating.paths import DATA, OUTPUT

# scoring functions are frozen in var_rating.score (I8); the test reuses them, never copies them
from var_rating.score import (
    TIER,
    TIER_ORDER,
    add_derived_flags,
    apply_gates,
    cred_band,
    pop_band,
    popularity,
    risk_score,
)

ENUM_FIELDS = ["organiser_type", "entry_mode", "fee_model", "jury_published", "results_archive"]
NUM_FIELDS = {"award_rate_pct": 10, "countries_participating": 5}  # tolerance
TRUTH = json.load(open(DATA / "probe-set-20-truth.json", encoding="utf-8"))
SCORED = {r["id"]: r for r in json.load(open(OUTPUT / "var-scored.json", encoding="utf-8"))}


def fleiss_kappa(rows):
    """rows: list of lists of category labels (one inner list per subject, one label per rater)."""
    rows = [r for r in rows if len(r) >= 2]
    if not rows:
        return None
    n = min(len(r) for r in rows)
    rows = [r[:n] for r in rows]
    cats = sorted({c for r in rows for c in r}, key=str)
    N = len(rows)
    P_i = []
    p_j = Counter()
    for r in rows:
        c = Counter(r)
        p_j.update(c)
        P_i.append((sum(v * v for v in c.values()) - n) / (n * (n - 1)))
    P_bar = sum(P_i) / N
    P_e = sum((p_j[c] / (N * n)) ** 2 for c in cats)
    return None if P_e == 1 else round((P_bar - P_e) / (1 - P_e), 3)


def tier_for(rid, coded, floor=True):
    base = dict(SCORED[rid])
    base.update({k: coded.get(k) for k in ENUM_FIELDS + list(NUM_FIELDS) + ["flags"] if k in coded})
    base["flags"] = [f for f in (base.get("flags") or []) if f != "intl-claim-unverifiable"]
    add_derived_flags(base)  # v1.1: derived mechanically from name + countries, not judged
    risk = risk_score(base)
    tg = TIER[(cred_band(risk), pop_band(popularity(SCORED[rid])))]
    base["tier_grid"] = tg
    if not floor:  # drop only the A1 floor, to report how much agreement it carries; the cap-C gate still applies
        base["A1_federation"] = None
    return apply_gates(base), risk


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    raters = {}
    for f in sorted(DATA.glob("probe-*.json")):
        if f.stem.startswith("probe-set-"):
            continue
        raters[f.stem[len("probe-"):]] = json.load(open(f, encoding="utf-8"))
    ids = sorted(TRUTH)
    names = sorted(raters)
    out = {"raters": names, "n_records": len(ids), "n_errors": {m: sum(1 for i in ids if raters[m].get(i, {}).get("_raw_error")) for m in names}}

    out["kappa"] = {fld: fleiss_kappa([[str(raters[m].get(i, {}).get(fld)) for m in names] for i in ids]) for fld in ENUM_FIELDS}
    # kappa is undefined when every rater gives the same code on every record (P_e = 1); report raw agreement too
    out["pct_agree"] = {fld: round(100 * sum(len({str(raters[m].get(i, {}).get(fld)) for m in names}) == 1 for i in ids) / len(ids), 1) for fld in ENUM_FIELDS}
    out["kappa_flags_any"] = fleiss_kappa([[str(bool(raters[m].get(i, {}).get("flags"))) for m in names] for i in ids])

    out["numeric"] = {}
    for fld, tol in NUM_FIELDS.items():
        diffs, both_null, one_null = [], 0, 0
        for i in ids:
            for a, b in combinations(names, 2):
                va, vb = raters[a].get(i, {}).get(fld), raters[b].get(i, {}).get(fld)
                if va is None and vb is None:
                    both_null += 1
                elif va is None or vb is None:
                    one_null += 1
                else:
                    diffs.append(abs(float(va) - float(vb)))
        out["numeric"][fld] = {"n_pairs_numeric": len(diffs), "pct_within_tol": round(100 * sum(d <= tol for d in diffs) / len(diffs), 1) if diffs else None,
                               "mean_abs_diff": round(sum(diffs) / len(diffs), 1) if diffs else None, "pairs_both_null": both_null, "pairs_one_null": one_null}

    tiers = {m: {i: tier_for(i, raters[m].get(i, {})) for i in ids} for m in names}
    out["tier_kappa"] = fleiss_kappa([[tiers[m][i][0] for m in names] for i in ids])
    pair = {}
    for a, b in combinations(names, 2):
        d = [abs(TIER_ORDER.index(tiers[a][i][0]) - TIER_ORDER.index(tiers[b][i][0])) for i in ids]
        pair[f"{a} vs {b}"] = {"exact": round(100 * sum(x == 0 for x in d) / len(d), 1), "within_1": round(100 * sum(x <= 1 for x in d) / len(d), 1)}
    out["tier_pairwise_pct"] = pair
    out["tier_vs_pipeline_pct"] = {}
    for m in names:
        d = [abs(TIER_ORDER.index(tiers[m][i][0]) - TIER_ORDER.index(TRUTH[i]["tier"])) for i in ids]
        out["tier_vs_pipeline_pct"][m] = {"exact": round(100 * sum(x == 0 for x in d) / len(d), 1), "within_1": round(100 * sum(x <= 1 for x in d) / len(d), 1)}
    out["per_record_tiers"] = {i: {"pipeline": TRUTH[i]["tier"], **{m: tiers[m][i][0] for m in names}} for i in ids}
    out["pass"] = {"kappa_ge_0.7": {k: (v >= 0.7 if v is not None else out["pct_agree"][k] == 100.0) for k, v in out["kappa"].items()},
                   "tier_within1_ge_90": all(v["within_1"] >= 90 for v in pair.values()) if pair else None}

    with open(OUTPUT / "invariance-summary.json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    for k in ("raters", "n_errors", "kappa", "pct_agree", "kappa_flags_any", "numeric", "tier_kappa", "tier_pairwise_pct", "tier_vs_pipeline_pct", "pass"):
        print(k, json.dumps(out[k], ensure_ascii=False))


if __name__ == "__main__":
    main()
