"""Generate supplements A (anchor recovery), B (calibration rounds) and C (dataset statistics) from the released data.
Every number in the paper's tables II to V is recomputed here; bootstrap intervals use a fixed seed."""
import json
import random
import sys
from collections import Counter
from itertools import combinations

from var_rating import invariance
from var_rating.invariance import ENUM_FIELDS
from var_rating.paths import DATA, OUTPUT
from var_rating.paths import SUPPLEMENTS as SUPP
from var_rating.score import TIER_ORDER

# ponytail: a script, not a library; the module body is the job (python -m var_rating.supplements)
sys.stdout.reconfigure(encoding="utf-8")
recs = json.load(open(OUTPUT / "var-scored.json", encoding="utf-8"))
SUPP.mkdir(exist_ok=True)
B_REPS, SEED = 2000, 20260915


def auc(pos, neg):
    """P(risk(pos) < risk(neg)), ties 0.5; lower risk = more credible."""
    if not pos or not neg:
        return None
    return sum(1 if p < n else 0.5 if p == n else 0 for p in pos for n in neg) / (len(pos) * len(neg))


def boot_ci(pos, neg):
    rng = random.Random(SEED)
    vals = sorted(auc(rng.choices(pos, k=len(pos)), rng.choices(neg, k=len(neg))) for _ in range(B_REPS))
    return vals[int(0.025 * B_REPS)], vals[int(0.975 * B_REPS) - 1]


def dist(rows, key, order=None):
    c = Counter(r.get(key) for r in rows)
    keys = [k for k in order if k in c] if order else sorted(c, key=lambda k: (-c[k], str(k)))
    return " · ".join(f"{k if k is not None else 'null'} {c[k]}" for k in keys)


def md_table(header, rows):
    return "| " + " | ".join(header) + " |\n|" + "---|" * len(header) + "\n" + "\n".join("| " + " | ".join(str(x) for x in r) + " |" for r in rows) + "\n"


check = {}
# ---------------- Supplement A: anchor recovery ----------------
a1y = [r["risk"] for r in recs if r.get("A1_federation") == "Y"]
a1n = [r["risk"] for r in recs if r.get("A1_federation") == "N"]
nonfed = lambda: [r for r in recs if r.get("A1_federation") in ("Y", "N") and r.get("organiser_type") != "federation"]
a1y_nf = [r["risk"] for r in nonfed() if r["A1_federation"] == "Y"]
a1n_nf = [r["risk"] for r in nonfed() if r["A1_federation"] == "N"]
minus = lambda r: r["risk"] - {"private": 10, "opaque": 20}.get(r.get("organiser_type"), 0)
a1y_mo = [minus(r) for r in recs if r.get("A1_federation") == "Y"]
a1n_mo = [minus(r) for r in recs if r.get("A1_federation") == "N"]
priv = lambda r: 1 if r.get("organiser_type") in ("private", "opaque") else 0
fee = lambda r: {"free": 0, "entry": 1, "travel": 2, "medal": 3}.get(r.get("fee_model"), 1)
a1_rows = [r for r in recs if r.get("A1_federation") in ("Y", "N")]

a2 = [r for r in recs if isinstance(r.get("A2_ministry_whitelist"), list)]
listed = lambda r: [j for j in r["A2_ministry_whitelist"] if not j.endswith(("-affiliated", "-negative"))]
a2y = [r["risk"] for r in a2 if listed(r)]
a2n = [r["risk"] for r in a2 if not listed(r)]
juris = Counter(j for r in a2 if listed(r) for j in listed(r))

a3 = [r for r in recs if r.get("A3_press_independent") in ("Y", "P", "N")]
a3y = [r["risk"] for r in a3 if r["A3_press_independent"] == "Y"]
a3pn = [r["risk"] for r in a3 if r["A3_press_independent"] in ("P", "N")]
a3k = [r for r in a3 if r["A3_press_independent"] == "Y"]
kinds = Counter(r.get("A3_kind") for r in a3k)
inv = [r["risk"] for r in a3k if r.get("A3_kind") == "investigative"]
rest = [r["risk"] for r in a3k if r.get("A3_kind") and r["A3_kind"] != "investigative"]

ci1, ci2, ci3 = boot_ci(a1y, a1n), boot_ci(a2y, a2n), boot_ci(a3y, a3pn)
check["A"] = {"A1_auc": round(auc(a1y, a1n), 3), "A1_ci": [round(x, 2) for x in ci1], "A1_nonfed": round(auc(a1y_nf, a1n_nf), 3),
              "A1_minus_orgtype": round(auc(a1y_mo, a1n_mo), 3),
              "A1_private_rule": round(auc([priv(r) for r in a1_rows if r["A1_federation"] == "Y"], [priv(r) for r in a1_rows if r["A1_federation"] == "N"]), 3),
              "A1_fee_only": round(auc([fee(r) for r in a1_rows if r["A1_federation"] == "Y"], [fee(r) for r in a1_rows if r["A1_federation"] == "N"]), 3),
              "mean_risk_Y": round(sum(a1y) / len(a1y), 1), "mean_risk_N": round(sum(a1n) / len(a1n), 1),
              "A2_auc": round(auc(a2y, a2n), 3), "A2_ci": [round(x, 2) for x in ci2], "A2_n": (len(a2), len(a2y), len(a2n)), "A2_jurisdictions": (len(juris), juris.most_common(1)),
              "A3_auc": round(auc(a3y, a3pn), 3), "A3_ci": [round(x, 2) for x in ci3], "A3_n": (len(a3), len(a3y), len(a3pn)), "A3_kinds": dict(kinds),
              "A3_inv_vs_rest": round(auc(inv, rest), 3)}

supp_a = f"""# Supplement A: Anchor recovery

Anchors A1 to A3 are collected from sources outside the organiser and never enter the risk score (paper Section II). This supplement reports, for each anchor, the area under the ROC curve (AUC) of the frozen risk score, where a lower score means more credible, with a bootstrap 95% interval ({B_REPS} resamples of the positive and negative sets with replacement, seed {SEED}, percentile method). Ties count 0.5. Source: `output/var-scored.json`; code: `src/var_rating/supplements.py`, `src/var_rating/validate_anchors.py`.

## A.1 Summary

{md_table(["Anchor", "Positive", "Negative", "n", "AUC", "95% CI"], [
    ["A1 federation recognition", f"Y ({len(a1y)})", f"N ({len(a1n)})", len(a1y) + len(a1n), f"{auc(a1y, a1n):.3f}", f"{ci1[0]:.2f} to {ci1[1]:.2f}"],
    ["A2 ministry or department listing", f"listed ({len(a2y)})", f"checked, not listed ({len(a2n)})", len(a2), f"{auc(a2y, a2n):.3f}", f"{ci2[0]:.2f} to {ci2[1]:.2f}"],
    ["A3 independent press", f"Y ({len(a3y)})", f"P or N ({len(a3pn)})", len(a3), f"{auc(a3y, a3pn):.3f}", f"{ci3[0]:.2f} to {ci3[1]:.2f}"],
])}
Records with the anchor unchecked (null) are excluded from that anchor's comparison. A2 entries ending in `-affiliated` (a subordinate institute co-organises) or `-negative` are not counted as listings; {sum(1 for r in a2 if not listed(r) and r['A2_ministry_whitelist'])} records have only such entries.

## A.2 A1 comparison rules

{md_table(["Score", "AUC vs A1", "Purpose"], [
    ["full risk score", f"{auc(a1y, a1n):.3f}", "reference"],
    ["one rule: organiser private or opaque", f"{check['A']['A1_private_rule']:.3f}", "is a single field enough?"],
    ["fee model only (free < entry < travel < medal)", f"{check['A']['A1_fee_only']:.3f}", "is the fee enough?"],
    ["risk score without the organiser-type term", f"{auc(a1y_mo, a1n_mo):.3f}", "circularity: organiser_type = federation nearly implies A1 = Y"],
    [f"full risk score, non-federation organisers only (n = {len(a1y_nf) + len(a1n_nf)}, Y {len(a1y_nf)}, N {len(a1n_nf)})", f"{auc(a1y_nf, a1n_nf):.3f}", "same check on the subset where organiser_type carries no A1 information"],
])}
Mean risk is {sum(a1y) / len(a1y):.1f} among A1 = Y and {sum(a1n) / len(a1n):.1f} among A1 = N. Credibility band by A1: Y = {dist([r for r in recs if r.get('A1_federation') == 'Y'], 'cred_band', ['C-High', 'C-Mid', 'C-Low'])}; N = {dist([r for r in recs if r.get('A1_federation') == 'N'], 'cred_band', ['C-High', 'C-Mid', 'C-Low'])}.

## A.3 A2 jurisdictions

{len(juris)} jurisdiction codes among the {len(a2y)} listed records: {", ".join(f"{k} {v}" for k, v in juris.most_common())}. Tier of listed records: {dist([r for r in a2 if listed(r)], 'tier', TIER_ORDER)}. Tier of checked, unlisted records: {dist([r for r in a2 if not listed(r)], 'tier', TIER_ORDER)}.

## A.4 A3 press kind

Of the {len(a3y)} A3 = Y records, press items are tagged {", ".join(f"{k if k else 'untagged'} {v}" for k, v in kinds.most_common())}. AUC of the risk score for investigative versus the other tagged kinds is {auc(inv, rest):.3f} (n = {len(inv)} vs {len(rest)}): investigative coverage concentrates on competitions the score already places low, so A3 as a whole is a weak anchor for credibility and is reported as such in the paper.
"""
(SUPP / "supp-a-anchor-recovery.md").write_text(supp_a, encoding="utf-8", newline="\n")

# ---------------- Supplement B: calibration rounds ----------------
rounds = [("1", "v1.0.1", "probe-round1/invariance-summary-r1.json"), ("2", "v1.1", "probe-round2/invariance-summary-r2.json"), ("3", "v1.2", "probe-round3/invariance-summary-r3.json")]
R = {n: json.load(open(DATA / f, encoding="utf-8")) for n, _, f in rounds}
NAMES = {"claude-opus-5": "Claude Opus 5", "claude-sonnet-5": "Claude Sonnet 5", "ag-gemini-3.7-flash-high": "Gemini 3.7 Flash", "glm-5.3-flash": "GLM-5.3-Flash"}
truth = json.load(open(DATA / "probe-set-20-truth.json", encoding="utf-8"))
byid = {r["id"]: r for r in recs}
probe_ids = sorted(truth)
R3_RATERS = R["3"]["raters"]
codes3 = {m: json.load(open(DATA / "probe-round3" / f"probe-{m}.json", encoding="utf-8")) for m in R3_RATERS}
K_REPS = 5000


def kappa_ci(f):
    """Round-3 cluster bootstrap: each draw resamples the 20 records with replacement, keeping every judge's code on each."""
    rows = [[str(codes3[m].get(i, {}).get(f)) for m in R3_RATERS] for i in probe_ids]
    assert invariance.fleiss_kappa(rows) == R["3"]["kappa"][f], f  # same codes as the released round-3 summary
    rng = random.Random(SEED)
    vals = sorted(k for k in (invariance.fleiss_kappa(rng.choices(rows, k=len(rows))) for _ in range(K_REPS)) if k is not None)
    return f"{vals[int(0.025 * len(vals))]:.2f} to {vals[int(0.975 * len(vals)) - 1]:.2f}" if vals else "undefined in every draw"


# tier agreement with the A1 floor removed (cap-C gate kept), to show how much of the published agreement the floor carries
t_nofloor = {m: {i: invariance.tier_for(i, codes3[m].get(i, {}), floor=False)[0] for i in probe_ids} for m in R3_RATERS}
nofloor = [(a, b, 100 * sum(t_nofloor[a][i] == t_nofloor[b][i] for i in probe_ids) / len(probe_ids),
            100 * sum(abs(TIER_ORDER.index(t_nofloor[a][i]) - TIER_ORDER.index(t_nofloor[b][i])) <= 1 for i in probe_ids) / len(probe_ids))
           for a, b in combinations(R3_RATERS, 2)]
assert all(ex == w1 for _, _, ex, w1 in nofloor)  # the B.5 sentence says within one step equals exact
n_a1_probe = sum(byid[i].get("A1_federation") == "Y" for i in probe_ids)
_nf = [f"{ex:.0f}% ({NAMES[a]} and {NAMES[b]})" for a, b, ex, _ in nofloor]
nofloor_txt = ", ".join(_nf[:-1]) + " and " + _nf[-1]


def kap(d, f):
    v = d["kappa"].get(f)
    if v is None:
        return f"undefined ({d['pct_agree'][f]:.0f}% raw)" if d.get("pct_agree") else "undefined"
    return f"{v:.3f}"


field_rows = [[f] + [kap(R[n], f) for n, _, _ in rounds] + [kappa_ci(f), f"{R['3']['pct_agree'][f]:.0f}%"] for f in ENUM_FIELDS]
num_rows = []
for f, tol in (("award_rate_pct", 10), ("countries_participating", 5)):
    num_rows.append([f"{f} (tol. {tol})"] + [f"{R[n]['numeric'][f]['pct_within_tol']:.0f}% of {R[n]['numeric'][f]['n_pairs_numeric']} pairs, mean abs. diff {R[n]['numeric'][f]['mean_abs_diff']}, both null {R[n]['numeric'][f]['pairs_both_null']}, one null {R[n]['numeric'][f]['pairs_one_null']}" for n, _, _ in rounds])
pair_rows = [[f"round {n} ({v})", NAMES[p.split(' vs ')[0]] + " and " + NAMES[p.split(' vs ')[1]], f"{x['exact']:.0f}%", f"{x['within_1']:.0f}%"] for n, v, _ in rounds for p, x in R[n]["tier_pairwise_pct"].items()]
pipe_rows = [[f"round {n} ({v})", NAMES[m], f"{x['exact']:.0f}%", f"{x['within_1']:.0f}%"] for n, v, _ in rounds for m, x in R[n]["tier_vs_pipeline_pct"].items()]
r3 = R["3"]
rec_rows = []
for i in probe_ids:
    t = r3["per_record_tiers"][i]
    js = [t[m] for m in r3["raters"]]
    spread = max(TIER_ORDER.index(x) for x in js) - min(TIER_ORDER.index(x) for x in js)
    rec_rows.append([i, byid[i]["tier"], byid[i]["organiser_type"]] + js + ["yes" if spread > 1 else ""])
check["B"] = {"n_disagree_gt1": sum(1 for r in rec_rows if r[-1]), "probe_tiers": Counter(byid[i]["tier"] for i in probe_ids)}

# exploratory pool released in probe-round2/: Gemini under a v1.2 draft plus the round-2 Claude codes under v1.1
mixed = json.load(open(DATA / "probe-round2" / "invariance-summary-r2-3rater-mixed.json", encoding="utf-8"))
assert set(mixed["raters"]) == {"ag-gemini-3.7-flash-high", *R["2"]["raters"]}  # same two Claude judges as round 2
mixed_kappa = "; ".join(f"{f} {kap(mixed, f)}" for f in ENUM_FIELDS)
mixed_pairs = "; ".join(NAMES[p.split(" vs ")[0]] + " and " + NAMES[p.split(" vs ")[1]] + f" {x['within_1']:.0f}%" for p, x in mixed["tier_pairwise_pct"].items())

supp_b = f"""# Supplement B: Calibration rounds

Three rounds of the agent-invariance test (paper Section IV-B) on the same 20 competitions. Source files: `data/probe-set-20.json`, `data/probe-evidence/` (frozen packs), `data/probe-round1..3/` (instruction, raw judge output, summary); code: `src/var_rating/probe/score_llm.py`, `src/var_rating/invariance.py`.

## B.1 Probe set

Twenty competitions drawn with seed 20260915: ten from tiers S to A, nine from tiers C, C- and D, one included by design. Pipeline tier distribution: {dist([byid[i] for i in probe_ids], 'tier', TIER_ORDER)}. Each evidence pack holds at most six pages, HTML stripped, 5,000 characters per page.

## B.2 Rounds

{md_table(["Round", "Manual", "Judges", "Parse or refusal failures"], [[n, v, ", ".join(NAMES[m] for m in R[n]["raters"]), ", ".join(f"{NAMES[m]} {e}" for m, e in R[n]["n_errors"].items())] for n, v, _ in rounds])}
Judges receive the instruction text of the manual version with the pack, are told to use neither prior knowledge nor the web, and return JSON only. Gemini 3.7 Flash and GLM-5.3-Flash ran through `python -m var_rating.probe.score_llm` at temperature 0, one pack per call. The Claude judges ran as agents that read packs from files, five packs per context, with temperature not set; their transcripts show no web requests. In round 3 one Sonnet 5 context, before writing its five records, read four Sonnet 5 output files for other round-3 records, already in its output folder, to match the key format. Thresholds fixed before round 1: Fleiss kappa >= 0.7 per enumerated field (null is its own category) and tier agreement within one step >= 90% for every judge pair. Added in v1.2, after round 2: when every judge gives the same code on every record kappa is undefined and the field passes at 100% raw agreement.

## B.3 Per-field agreement (Fleiss kappa)

{md_table(["Field", "R1 v1.0.1", "R2 v1.1", "R3 v1.2", "R3 95% interval", "R3 raw agreement"], field_rows)}
R3 intervals are a cluster bootstrap over the 20 records: {K_REPS} draws, seed {SEED}, percentile method; each draw resamples records with replacement and keeps every judge's code on each, and draws where kappa is undefined are skipped. Any-flag kappa in round 3: {r3['kappa_flags_any']}. Tier kappa in round 3: {r3['tier_kappa']}. The undefined jury_published kappa in rounds 2 and 3 reflects a single code: every judge coded N on all 20 records.

## B.4 Numeric fields (pairwise, within tolerance)

{md_table(["Field", "R1", "R2", "R3"], num_rows)}
## B.5 Tier agreement between judges

Tier is computed by applying the frozen scorer, gates included, to each judge's codes with the pipeline's popularity and A1 anchor held fixed, so the comparison is on the published tier. The A1 floor applies to {n_a1_probe} of the 20 records; without it, round-3 exact agreement is {nofloor_txt}, within one step the same.

{md_table(["Round", "Judge pair", "Exact", "Within 1 step"], pair_rows)}
## B.6 Tier agreement with the pipeline

This measures the gap between collection with web access and judging on a frozen pack, not judge disagreement.

{md_table(["Round", "Judge", "Exact", "Within 1 step"], pipe_rows)}
## B.7 Round 3 per-record tiers

{md_table(["id", "pipeline", "organiser_type"] + [NAMES[m] for m in r3["raters"]] + ["spread > 1 step"], rec_rows)}
The {check['B']['n_disagree_gt1']} records with a spread above one step are the four disagreements discussed in the paper (Finding 4); each traces to one misreading and one sentence proposed for manual v1.3, untested pending a fourth round.

## B.8 Exploratory run not counted as a round

`data/probe-round2/` also holds `probe-ag-gemini-3.7-flash-high-v1.2draft.json`, Gemini 3.7 Flash coding the same 20 packs under the instruction text labelled a v1.2 draft, and `invariance-summary-r2-3rater-mixed.json`, which pools those codes with the round-2 Claude Opus 5 and Claude Sonnet 5 codes made under v1.1. The judges in this pool read different manual texts, so it does not meet the test's condition of one manual for every judge, and the paper does not report it as a round. Fleiss kappa: {mixed_kappa}. Tier pairs within one step: {mixed_pairs}. It is released for completeness; round 3 is the reported test of v1.2.
"""
(SUPP / "supp-b-calibration-rounds.md").write_text(supp_b, encoding="utf-8", newline="\n")

# ---------------- Supplement C: dataset statistics ----------------
vn = [r for r in recs if r.get("vn_participation") == "Y"]
NAMED = ["no-refund-terms", "intl-claim-unverifiable", "fee-via-school", "award-as-kpi", "child-data-no-consent", "personal-bank-account"]  # F1 to F6 of the manual
named = lambda r: [f for f in (r.get("flags") or []) if f in NAMED]
notes = [(r["id"], f) for r in recs for f in (r.get("flags") or []) if f not in NAMED]  # free-text collector notes kept in the same list
flags = Counter(f for r in recs for f in named(r))
vn_flags = Counter(f for r in vn for f in named(r))
top = [r for r in recs if r["tier"] in ("S", "A", "A-")]
mid = [r for r in recs if r["tier"] in ("B+", "B", "B-")]
low = [r for r in recs if r["tier"] in ("C", "C-", "D")]
withflag = lambda rows: sum(1 for r in rows if named(r))
f3low = sum(1 for r in low if "intl-claim-unverifiable" in named(r))
fields = ["countries_participating", "entrants_annual", "A4_years_verified", "founded_year", "award_rate_pct", "jury_published", "results_archive", "fee_usd", "A2_ministry_whitelist", "A3_press_independent", "A1_federation"]
vn_priv = [r for r in vn if r.get("organiser_type") in ("private", "opaque")]
n_excluded = len((OUTPUT / "excluded-out-of-scope.txt").read_text(encoding="utf-8").split())
check["C"] = {"org": dist(recs, "organiser_type"), "entry": dist(recs, "entry_mode"), "fee": dist(recs, "fee_model"), "jury": dist(recs, "jury_published"),
              "archive": dist(recs, "results_archive"), "subject": dist(recs, "subject"), "tier": dist(recs, "tier", TIER_ORDER),
              "flags_by_band": (withflag(top), len(top), withflag(mid), len(mid), withflag(low), len(low), f3low),
              "vn_n": len(vn), "vn_tier": dist(vn, "tier", TIER_ORDER), "vn_org": dist(vn, "organiser_type"), "vn_priv_tier": dist(vn_priv, "tier", TIER_ORDER), "vn_flags": vn_flags.most_common()}

supp_c = f"""# Supplement C: Dataset statistics

n = {len(recs)} competitions after schema validation, duplicate merging and {n_excluded} out-of-scope exclusions (`output/excluded-out-of-scope.txt`). Source: `output/var-scored.json`; schema: `data/schema-v1.json`; raw shards and patches: `data/shard-*.json`, `data/patch-*.json`; scorer: `src/var_rating/score.py`, which reproduces `var-scored.json` byte for byte.

## C.1 Field distributions

{md_table(["Dimension", "Distribution"], [
    ["Organiser type", dist(recs, "organiser_type")], ["Entry mode", dist(recs, "entry_mode")], ["Fee model", dist(recs, "fee_model")],
    ["Jury published", dist(recs, "jury_published")], ["Results archive", dist(recs, "results_archive")], ["Subject", dist(recs, "subject")],
    ["Level", dist(recs, "level")], ["Organiser country (top 10)", " · ".join(f"{k} {v}" for k, v in Counter(r.get("organiser_country") for r in recs).most_common(10))],
    ["Credibility band", dist(recs, "cred_band", ["C-High", "C-Mid", "C-Low"])], ["Popularity band", dist(recs, "pop_band", ["P-High", "P-Mid", "P-Low"])],
    ["Tier", dist(recs, "tier", TIER_ORDER)],
])}
Null counts on jury and archive reflect the collection stage, when these fields were evidence-only; manual v1.1 made them absence-codable for judges.

## C.2 Completeness

{md_table(["Field", "Non-null share"], [[f, f"{100 * sum(1 for r in recs if r.get(f) is not None) / len(recs):.0f}%"] for f in fields])}
Popularity values marked as organiser-claimed rather than verified: {sum(1 for r in recs if r.get('claimed') is True)}.

## C.3 Flags

{md_table(["Named flag", "Records"], [[k, v] for k, v in flags.most_common()])}
Records with at least one named flag: {withflag(top)} of {len(top)} in tiers S to A-, {withflag(mid)} of {len(mid)} in tiers B+ to B-, {withflag(low)} of {len(low)} in tiers C to D; the derived flag F3 (intl-claim-unverifiable) accounts for {f3low} of the bottom {withflag(low)}. The `flags` list also carries {len(notes)} free-text collector notes on {len({i for i, _ in notes})} records (defunct contests, lapsed domains, brand reuse); they are not flags of the manual and do not enter the score.

## C.4 Tier by organiser type

{md_table(["Tier"] + sorted({r.get("organiser_type") for r in recs}, key=str), [[t] + [sum(1 for r in recs if r["tier"] == t and r.get("organiser_type") == o) for o in sorted({r.get("organiser_type") for r in recs}, key=str)] for t in TIER_ORDER])}
## C.5 Vietnamese participation

{len(vn)} competitions have confirmed Vietnamese participation in the latest edition (`vn_participation = Y`).

{md_table(["Dimension", "Distribution"], [
    ["Tier", dist(vn, "tier", TIER_ORDER)], ["Organiser type", dist(vn, "organiser_type")], ["Organiser country", dist(vn, "organiser_country")],
    ["Subject", dist(vn, "subject")], ["Fee model", dist(vn, "fee_model")],
    [f"Tier of the {len(vn_priv)} private or opaque organisers", dist(vn_priv, "tier", TIER_ORDER)],
    ["Named flags", " · ".join(f"{k} {v}" for k, v in vn_flags.most_common())],
    ["Listed by VN-MOET or a Vietnamese department (A2)", str(sum(1 for r in vn if isinstance(r.get('A2_ministry_whitelist'), list) and any(j.startswith('VN') and not j.endswith(('-affiliated', '-negative')) for j in r['A2_ministry_whitelist'])))],
])}
## C.6 Networks

{md_table(["Network", "n", "Mean risk", "Tiers", "VN active"], [[k, len(v), f"{sum(x['risk'] for x in v) / len(v):.1f}", dist(v, "tier", TIER_ORDER), sum(1 for x in v if x.get("vn_participation") == "Y")] for k, v in sorted(((k, [r for r in recs if r.get("network") == k]) for k in {r.get("network") for r in recs if r.get("network")}), key=lambda kv: (-len(kv[1]), kv[0]))])}
"""
(SUPP / "supp-c-dataset-statistics.md").write_text(supp_c, encoding="utf-8", newline="\n")

# ---------------- Supplement D: every record ----------------
cell = lambda v: "null" if v is None else str(v)
a2cell = lambda r: "null" if r.get("A2_ministry_whitelist") is None else (", ".join(r["A2_ministry_whitelist"]) or "N")
rank = {t: i for i, t in enumerate(TIER_ORDER)}
rows_d = [[r["id"], r["name"], cell(r.get("organiser_type")), cell(r.get("entry_mode")), cell(r.get("fee_model")), cell(r.get("award_rate_pct")),
           cell(r.get("jury_published")), cell(r.get("results_archive")), ", ".join(named(r)) or "none", r["risk"], r["popularity"], r["tier_grid"], r["tier"],
           cell(r.get("A1_federation")), a2cell(r), cell(r.get("A3_press_independent")), cell(r.get("vn_participation"))]
          for r in sorted(recs, key=lambda r: (rank[r["tier"]], r["risk"], r["id"]))]
supp_d = f"""# Supplement D: All {len(recs)} records

One row per competition, sorted by tier then risk; the same values as `output/var-scored.json`, without the per-value URLs and quotes, which are in the JSON under `sources`, `sources_anchor` and `flags_evidence`. Flags lists the manual's named flags F1 to F6 only. A2 shows the jurisdiction codes of the ministry or department pages that list the competition, N when checked and unlisted, null when unchecked. Grid is the tier read from the risk and popularity bands before the two gates of manual section 4; Tier is the released tier after them.

{md_table(["id", "name", "organiser", "entry", "fee", "award %", "jury", "archive", "flags", "risk", "pop", "grid", "tier", "A1", "A2", "A3", "VN"], rows_d)}"""
(SUPP / "supp-d-all-records.md").write_text(supp_d, encoding="utf-8", newline="\n")
print(json.dumps(check, ensure_ascii=False, indent=1, default=str))
