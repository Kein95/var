"""Unit checks on the frozen scorer and the agreement statistics."""
import json
from pathlib import Path

from var_rating.invariance import fleiss_kappa
from var_rating.score import TIER, apply_gates, cred_band, pop_band, popularity, risk_score
from var_rating.validate_anchors import auc

OUT = Path(__file__).resolve().parents[1] / "output"


def test_auc_counts_ties_as_half():
    assert auc([1, 2], [3, 4]) == 1.0
    assert auc([3, 4], [1, 2]) == 0.0
    assert auc([1], [1]) == 0.5
    assert auc([], [1]) is None


def test_fleiss_kappa_perfect_and_undefined():
    assert fleiss_kappa([["a", "a"], ["b", "b"], ["a", "a"]]) == 1.0
    assert fleiss_kappa([["a", "a"], ["a", "a"]]) is None  # single category: P_e = 1


def test_fleiss_kappa_textbook_value():
    # 4 subjects, 3 raters; hand-computed: P_bar = 2/3, P_e = 0.5 -> kappa = 1/3
    rows = [["a", "a", "a"], ["b", "b", "b"], ["a", "a", "b"], ["a", "b", "b"]]
    assert fleiss_kappa(rows) == 0.333


def test_band_edges():
    assert [cred_band(x) for x in (20, 21, 45, 46)] == ["C-High", "C-Mid", "C-Mid", "C-Low"]
    assert [pop_band(x) for x in (29, 30, 54, 55)] == ["P-Low", "P-Mid", "P-Mid", "P-High"]


def test_gates_floor_and_cap():
    assert apply_gates({"tier_grid": "D", "A1_federation": "Y"}) == "A"
    assert apply_gates({"tier_grid": "S", "organiser_type": "private", "award_rate_pct": 60,
                        "results_archive": "N"}) == "C"


def test_figure1_worked_example():
    """Fig. 1 record (fmo): risk 71, popularity 5, tier D, recomputed from its stored fields."""
    fmo = next(r for r in json.loads((OUT / "var-scored.json").read_text(encoding="utf-8")) if r["id"] == "fmo")
    assert (risk_score(fmo), popularity(fmo)) == (71, 5)
    assert TIER[(cred_band(71), pop_band(5))] == "D" == fmo["tier"]
