"""Every number in the paper's results tables, checked against the released outputs.

The paper's values live in results/provenance/aggregates.json; PROVENANCE.md next to it maps each
one to its file and key.
"""
import json
from collections import Counter
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
PAPER = json.loads((REPO / "results" / "provenance" / "aggregates.json").read_text(encoding="utf-8"))


def load(rel):
    return json.loads((REPO / rel).read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def recs():
    return load("output/var-scored.json")


def test_table_II_dataset(recs):
    p = PAPER["table_II_dataset"]
    assert len(recs) == p["n"]
    assert Counter(r["tier"] for r in recs) == p["tiers"]


def test_table_III_anchor_auc():
    v, p = load("output/validation-summary.json"), PAPER["table_III_anchor_auc"]
    a1 = v["A1"]
    assert a1["n_Y"] + a1["n_N"] == p["A1"]["n"]
    assert a1["auc_risk"] == p["A1"]["auc"]
    assert a1["auc_1rule_private"] == p["A1"]["private_only_rule"]
    assert a1["auc_feemodel_only"] == p["A1"]["fee_only"]
    assert a1["auc_risk_minus_orgtype"] == p["A1"]["without_organiser_type"]
    assert round(a1["auc_risk_nonfederation_only"], 2) == p["A1"]["non_federation_subset"]
    assert (v["A2"]["n_checked"], v["A2"]["auc_risk"]) == (p["A2"]["n"], p["A2"]["auc"])
    assert (v["A3"]["n_checked"], v["A3"]["auc_risk"]) == (p["A3"]["n"], p["A3"]["auc"])
    assert v["A3_kind"]["auc_risk_investigative_vs_rest"] == p["A3"]["investigative_vs_rest"]


def test_table_IV_round3():
    inv, p = load("output/invariance-summary.json"), PAPER["table_IV_agreement"]["R3"]
    assert inv["raters"] == p["raters"]
    assert inv["kappa"] == p["kappa"]
    assert inv["pct_agree"] == p["raw_agreement_pct"]
    assert (inv["kappa_flags_any"], inv["tier_kappa"]) == (p["kappa_any_flag"], p["tier_kappa"])
    assert [x["within_1"] for x in inv["tier_pairwise_pct"].values()] == p["tier_within_1"]


@pytest.mark.parametrize("rnd", [1, 2, 3])
def test_table_IV_round_logs(rnd):
    """The per-round logs under data/ carry the R1 to R3 columns; R3 is the same run as output/."""
    d, p = load(f"data/probe-round{rnd}/invariance-summary-r{rnd}.json"), PAPER["table_IV_agreement"][f"R{rnd}"]
    assert d["kappa"] == p["kappa"]
    assert [x["within_1"] for x in d["tier_pairwise_pct"].values()] == p["tier_within_1"]


def test_table_V_vietnam(recs):
    p = PAPER["table_V_vietnam"]
    vn = [r for r in recs if r.get("vn_participation") == "Y"]
    assert len(vn) == p["n"]
    assert Counter(r["tier"] for r in vn) == p["tiers"]


def test_fig_1_record(recs):
    fmo = next(r for r in recs if r["id"] == "fmo")
    assert {k: fmo[k] for k in ("risk", "popularity", "tier")} == PAPER["fig_1_fmo"]
