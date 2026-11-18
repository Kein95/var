# Supplement A: Anchor recovery

Anchors A1 to A3 are collected from sources outside the organiser and never enter the risk score (paper Section II). This supplement reports, for each anchor, the area under the ROC curve (AUC) of the frozen risk score, where a lower score means more credible, with a bootstrap 95% interval (2000 resamples of the positive and negative sets with replacement, seed 20260915, percentile method). Ties count 0.5. Source: `output/var-scored.json`; code: `src/var_rating/supplements.py`, `src/var_rating/validate_anchors.py`.

## A.1 Summary

| Anchor | Positive | Negative | n | AUC | 95% CI |
|---|---|---|---|---|---|
| A1 federation recognition | Y (70) | N (34) | 104 | 0.946 | 0.90 to 0.98 |
| A2 ministry or department listing | listed (23) | checked, not listed (80) | 103 | 0.918 | 0.86 to 0.97 |
| A3 independent press | Y (39) | P or N (57) | 96 | 0.727 | 0.62 to 0.83 |

Records with the anchor unchecked (null) are excluded from that anchor's comparison. A2 entries ending in `-affiliated` (a subordinate institute co-organises) or `-negative` are not counted as listings; 2 records have only such entries.

## A.2 A1 comparison rules

| Score | AUC vs A1 | Purpose |
|---|---|---|
| full risk score | 0.946 | reference |
| one rule: organiser private or opaque | 0.794 | is a single field enough? |
| fee model only (free < entry < travel < medal) | 0.845 | is the fee enough? |
| risk score without the organiser-type term | 0.929 | circularity: organiser_type = federation nearly implies A1 = Y |
| full risk score, non-federation organisers only (n = 80, Y 46, N 34) | 0.921 | same check on the subset where organiser_type carries no A1 information |

Mean risk is 12.6 among A1 = Y and 40.1 among A1 = N. Credibility band by A1: Y = C-High 56 · C-Mid 14; N = C-High 3 · C-Mid 15 · C-Low 16.

## A.3 A2 jurisdictions

10 jurisdiction codes among the 23 listed records: VN-MOET 14, VN-SoGD-HaNoi 3, CN-MOE-approved 1, HK-EDB 1, BR-MEC 1, PL-MEN 1, DE-BMBF 1, FR-MEN 1, ID-MOE 1, VN-SoGD-HCM 1. Tier of listed records: S 8 · A 11 · B 2 · B- 2. Tier of checked, unlisted records: S 6 · A 3 · B+ 7 · B 9 · B- 9 · C 6 · C- 16 · D 24.

## A.4 A3 press kind

Of the 39 A3 = Y records, press items are tagged coverage 32, investigative 5, untagged 2. AUC of the risk score for investigative versus the other tagged kinds is 0.366 (n = 5 vs 32): investigative coverage concentrates on competitions the score already places low, so A3 as a whole is a weak anchor for credibility and is reported as such in the paper.
