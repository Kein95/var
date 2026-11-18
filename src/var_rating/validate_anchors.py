"""Held-out anchor validation for VAR scores. Anchors A1-A3 never enter the score.
Writes output/validation-summary.json and prints a table. AUC by rank (no sklearn dependency)."""
import json
import sys
from collections import Counter, defaultdict

from var_rating.paths import OUTPUT
from var_rating.score import TIER_ORDER


def auc(pos, neg):
    """P(score(pos) < score(neg)) for a risk score where lower = more credible; ties = 0.5."""
    if not pos or not neg:
        return None
    w = sum(1 if p < n else 0.5 if p == n else 0 for p in pos for n in neg)
    return round(w / (len(pos) * len(neg)), 3)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    recs = json.load(open(OUTPUT / "var-scored.json", encoding="utf-8"))
    out = {"n": len(recs)}
    # ---- A1 (federation) as held-out label; Y vs N only (None excluded) ----
    a1y = [r for r in recs if r.get("A1_federation") == "Y"]
    a1n = [r for r in recs if r.get("A1_federation") == "N"]
    out["A1"] = {
        "n_Y": len(a1y), "n_N": len(a1n),
        "auc_risk": auc([r["risk"] for r in a1y], [r["risk"] for r in a1n]),
        "auc_1rule_private": auc([1 if r.get("organiser_type") in ("private", "opaque") else 0 for r in a1y],
                                 [1 if r.get("organiser_type") in ("private", "opaque") else 0 for r in a1n]),
        "auc_feemodel_only": auc([{"free": 0, "entry": 1, "travel": 2, "medal": 3}.get(r.get("fee_model"), 1) for r in a1y],
                                 [{"free": 0, "entry": 1, "travel": 2, "medal": 3}.get(r.get("fee_model"), 1) for r in a1n]),
        # circularity check: organiser_type=federation nearly implies A1=Y, so also score without organiser_type
        "auc_risk_minus_orgtype": auc([r["risk"] - {"private": 10, "opaque": 20}.get(r.get("organiser_type"), 0) for r in a1y],
                                      [r["risk"] - {"private": 10, "opaque": 20}.get(r.get("organiser_type"), 0) for r in a1n]),
        "auc_risk_nonfederation_only": auc([r["risk"] for r in a1y if r.get("organiser_type") != "federation"],
                                           [r["risk"] for r in a1n if r.get("organiser_type") != "federation"]),
        "n_Y_nonfederation": sum(1 for r in a1y if r.get("organiser_type") != "federation"),
        "mean_risk_Y": round(sum(r["risk"] for r in a1y) / len(a1y), 1),
        "mean_risk_N": round(sum(r["risk"] for r in a1n) / len(a1n), 1),
        "cred_band_Y": dict(Counter(r["cred_band"] for r in a1y)),
        "cred_band_N": dict(Counter(r["cred_band"] for r in a1n)),
    }
    # ---- A2 (ministry whitelist) ----
    a2 = [r for r in recs if isinstance(r.get("A2_ministry_whitelist"), list)]
    # "-affiliated" (subordinate institute co-organising) and "-negative" are not whitelist listings
    def a2_listed(r): return [j for j in r["A2_ministry_whitelist"] if not j.endswith(("-affiliated", "-negative"))]
    a2y = [r for r in a2 if a2_listed(r)]
    a2n = [r for r in a2 if not a2_listed(r)]
    out["A2"] = {"n_checked": len(a2), "n_listed": len(a2y), "n_empty": len(a2n),
                 "n_affiliated_only": sum(1 for r in a2n if r["A2_ministry_whitelist"]),
                 "auc_risk": auc([r["risk"] for r in a2y], [r["risk"] for r in a2n]),
                 "tier_listed": dict(Counter(r["tier"] for r in a2y)),
                 "tier_empty": dict(Counter(r["tier"] for r in a2n)),
                 "jurisdictions": dict(Counter(j for r in a2y for j in r["A2_ministry_whitelist"]))}
    # ---- A3 (independent press) ----
    a3 = [r for r in recs if r.get("A3_press_independent") in ("Y", "P", "N")]
    a3y = [r for r in a3 if r["A3_press_independent"] == "Y"]
    a3pn = [r for r in a3 if r["A3_press_independent"] in ("P", "N")]
    out["A3"] = {"n_checked": len(a3), "n_Y": len(a3y), "n_PN": len(a3pn),
                 "auc_risk": auc([r["risk"] for r in a3y], [r["risk"] for r in a3pn]),
                 "tier_Y": dict(Counter(r["tier"] for r in a3y)), "tier_PN": dict(Counter(r["tier"] for r in a3pn))}
    # A3_kind: investigative coverage is the credibility-relevant subset of A3=Y
    a3k = [r for r in a3y if r.get("A3_kind")]
    if a3k:
        inv = [r for r in a3k if r["A3_kind"] == "investigative"]
        rest = [r for r in a3k if r["A3_kind"] != "investigative"]
        out["A3_kind"] = {"n_tagged": len(a3k), "kinds": dict(Counter(r["A3_kind"] for r in a3k)),
                          "auc_risk_investigative_vs_rest": auc([r["risk"] for r in inv], [r["risk"] for r in rest]),
                          "tier_investigative": dict(Counter(r["tier"] for r in inv))}
    # ---- unknown-penalty sensitivity: risk with null penalties zeroed ----
    def risk_no_unknown(r):
        s = r["risk"]
        if r.get("award_rate_pct") is None: s -= 6
        if r.get("jury_published") is None: s -= 4
        if r.get("results_archive") is None: s -= 4
        if r.get("entry_mode") is None: s -= 5
        if r.get("fee_model") is None: s -= 5
        return max(s, 0)
    out["sensitivity_no_unknown_penalty"] = {
        "auc_A1": auc([risk_no_unknown(r) for r in a1y], [risk_no_unknown(r) for r in a1n]),
        "rank_spearman_vs_full": None}
    # ---- tier x organiser_type, tier x network ----
    out["tier_by_org"] = {t: dict(Counter(r.get("organiser_type") for r in recs if r["tier"] == t)) for t in TIER_ORDER}
    nets = defaultdict(list)
    for r in recs:
        if r.get("network"): nets[r["network"]].append(r)
    out["networks"] = {k: {"n": len(v), "mean_risk": round(sum(x["risk"] for x in v) / len(v), 1),
                           "tiers": dict(Counter(x["tier"] for x in v)), "vn_active": sum(1 for x in v if x.get("vn_participation") == "Y")}
                       for k, v in sorted(nets.items(), key=lambda x: -len(x[1]))}
    # ---- VN ----
    vn = [r for r in recs if r.get("vn_participation") == "Y"]
    out["VN"] = {"n": len(vn), "tiers": dict(Counter(r["tier"] for r in vn)),
                 "by_org": dict(Counter(r.get("organiser_type") for r in vn)),
                 "by_subject": dict(Counter(r.get("subject") for r in vn)),
                 "org_country": dict(Counter(r.get("organiser_country") for r in vn)),
                 "fee_model": dict(Counter(r.get("fee_model") for r in vn)),
                 "A2_VN_MOET": [r["id"] for r in vn if isinstance(r.get("A2_ministry_whitelist"), list) and any("VN" in j for j in r["A2_ministry_whitelist"])]}
    # ---- data completeness ----
    fields = ["countries_participating", "entrants_annual", "A4_years_verified", "founded_year", "award_rate_pct",
              "jury_published", "results_archive", "fee_usd", "A2_ministry_whitelist", "A3_press_independent", "A1_federation"]
    out["completeness_pct"] = {f: round(100 * sum(1 for r in recs if r.get(f) is not None) / len(recs)) for f in fields}
    out["claimed_pop_values"] = sum(1 for r in recs if r.get("claimed") is True)
    with open(OUTPUT / "validation-summary.json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    for k in ["A1", "A2", "A3", "sensitivity_no_unknown_penalty", "VN", "completeness_pct", "claimed_pop_values"]:
        print(k, json.dumps(out[k], ensure_ascii=False))
    print("tier_by_org", json.dumps(out["tier_by_org"]))
    print("networks", json.dumps(out["networks"], ensure_ascii=False))


if __name__ == "__main__":
    main()
