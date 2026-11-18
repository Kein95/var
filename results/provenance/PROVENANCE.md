# Provenance: paper numbers to released files

Every number in the results tables of the RIVF 2026 camera-ready, with the file and JSON key it is read from. The paper's values are also stored in [`aggregates.json`](aggregates.json); `tests/test_paper_numbers.py` checks each against the outputs, and `tests/test_reproduction.py` checks that the outputs themselves are rebuilt byte for byte from `data/`.

## Table II and §V, dataset

| Paper value | File | Key or rule |
|---|---|---|
| n = 193 | `output/var-scored.json` | number of records |
| Tiers S 20, A 69, A- 3, B+ 13, B 19, B- 23, C 6, C- 16, D 24 | `output/var-scored.json` | count of `tier` |
| Field distributions, completeness, flags | `supplements/supp-c-dataset-statistics.md` | §C.1 to C.3 |
| Tier-A records lifted by A1 floor: 29 of 69 | `output/var-scored.json` | count `tier == "A"`, `tier_grid != "A"`, `A1_federation == "Y"` |

## Table III, anchor recovery (AUC of the risk score)

| Paper value | File | Key |
|---|---|---|
| A1 n = 104 | `output/validation-summary.json` | `A1.n_Y + A1.n_N` |
| A1 AUC 0.946 | `output/validation-summary.json` | `A1.auc_risk` |
| private-only rule 0.794 | `output/validation-summary.json` | `A1.auc_1rule_private` |
| fee-only 0.845 | `output/validation-summary.json` | `A1.auc_feemodel_only` |
| risk without organiser_type 0.929 | `output/validation-summary.json` | `A1.auc_risk_minus_orgtype` |
| non-federation subset 0.92 | `output/validation-summary.json` | `A1.auc_risk_nonfederation_only` (0.921) |
| A2 n = 103, AUC 0.918 | `output/validation-summary.json` | `A2.n_checked`, `A2.auc_risk` |
| A3 n = 96, AUC 0.727 | `output/validation-summary.json` | `A3.n_checked`, `A3.auc_risk` |
| investigative vs rest 0.366 | `output/validation-summary.json` | `A3_kind.auc_risk_investigative_vs_rest` |
| Bootstrap 95% intervals | `supplements/supp-a-anchor-recovery.md` | §A.1 (2000 resamples, seed 20260915) |
| A2 jurisdiction codes: 10 among the 23 listed records | `output/validation-summary.json` | `A2.jurisdictions`; the paper counts 10 codes. The file has 11 keys: `VN-MOET-affiliated` (1) is excluded because the `-affiliated` suffix marks a subordinate institute co-organising, which `validate_anchors.py` does not count as a listing (see `supplements/supp-a-anchor-recovery.md` §A.3) |

## Table IV, agreement across rounds

| Paper value | File | Key |
|---|---|---|
| R3 κ: organiser_type 0.795, entry_mode 0.795, fee_model 0.93, jury_published undefined, results_archive 0.608 | `output/invariance-summary.json` | `kappa` |
| R3 raw agreement 80, 80, 95, 100, 85% | `output/invariance-summary.json` | `pct_agree` |
| any flag κ 0.88, tier κ 0.83 | `output/invariance-summary.json` | `kappa_flags_any`, `tier_kappa` |
| tier ±1 step: 85, 85, 90% | `output/invariance-summary.json` | `tier_pairwise_pct.*.within_1` |
| R1 and R2 κ, tier ±1 step 70% and 85% | `data/probe-round1/invariance-summary-r1.json`, `data/probe-round2/invariance-summary-r2.json` | `kappa`, `tier_pairwise_pct` (R2 also `pct_agree`) |
| R1 raw agreement in brackets | `data/probe-round1/probe-claude-opus-5.json`, `data/probe-round1/probe-claude-sonnet-5.json` | share of the 20 records on which both judges give the same code, null counted as a code; the R1 summary has no `pct_agree` key |
| R3 95% intervals | `supplements/supp-b-calibration-rounds.md` | §B.3 (cluster bootstrap, 5000 draws, seed 20260915) |
| Raw agreement definition | `src/var_rating/invariance.py` | `pct_agree`: share of records with one unique code across all judges, null counted as a code; not mean pairwise agreement |
| Sonnet R1 → R2: jury and archive codes each change on 11/20 | `data/probe-round1/probe-claude-sonnet-5.json`, `data/probe-round2/probe-claude-sonnet-5.json` | compare `jury_published` and `results_archive` by record id |
| Sonnet R2 → R3: jury/archive unchanged; organiser changes on 5/20 | `data/probe-round2/probe-claude-sonnet-5.json`, `data/probe-round3/probe-claude-sonnet-5.json` | compare the same ids and fields; these are descriptive changes, not a controlled manual effect |
| Numeric rows (award rate, countries) | `supplements/supp-b-calibration-rounds.md` | §B.4 |

`data/probe-round3/invariance-summary-r3.json` is the same run as `output/invariance-summary.json`; the test checks that.

## Table V and RQ3, Vietnamese participation

| Paper value | File | Key or rule |
|---|---|---|
| 53 of 193 | `output/var-scored.json` | `vn_participation == "Y"` |
| Tiers S 14, A 8, B+ 7, B 4, B- 5, C 3, C- 3, D 9 | `output/var-scored.json` | count of `tier` within that subset |
| Organiser distribution | `supplements/supp-c-dataset-statistics.md` | §C.5 |
| Vietnamese S/A records with A1 = Y: 19 of 22 | `output/var-scored.json` | filter `vn_participation == "Y"` and `tier in ["S", "A"]`; count `A1_federation == "Y"` |
| Vietnamese records lifted into A by the floor: 4 | `output/var-scored.json` | filter `vn_participation == "Y"`, `tier == "A"`, `tier_grid != "A"`, `A1_federation == "Y"` |

## Figures

| Figure | Source | Check |
|---|---|---|
| Fig. 1, record `fmo`: risk 71, popularity 5, tier D | `output/var-scored.json` | asserted in `src/var_rating/figures.py` and `tests/test_scoring_rules.py` |
| Fig. 2, risk vs popularity | `output/var-scored.json` | `src/var_rating/figures.py` (`fig3-scatter-en.pdf`) |

## Evidence granularity

| Paper statement | Release |
|---|---|
| Sec. V, "every record lists its source URLs" | True: all 193 records carry a record-level `sources` list. Quotes exist for flags (`flags_evidence`) and press-kind tags (`A3_kind_quote`), not for each coded field. See `data/README.md`. |
