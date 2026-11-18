# VAR supplementary guide

English entry point to the artefacts behind the RIVF 2026 paper "VAR: Testing Agent Invariance in Third-Party AI Assessment for Smart Cities". The coding manual itself is in Vietnamese, with an English translation of sections 0 to 5 and 7; this guide explains the design in English, points to the generated supplements A to D, and gives the steps to reproduce or extend the study. Every number below is copied from `supplements/` or `output/` and can be regenerated with `src/var_rating/supplements.py`.

## 0. How to read this repository

| If you want to | Go to |
|---|---|
| understand what VAR measures and why it is built this way | Sec. 1 and 2 of this guide |
| see what the data supports and what it does not | Sec. 3 |
| rerun the pipeline and check the released numbers | Sec. 4, `README.md` |
| code a new competition, add a jurisdiction, run a fourth judging round | Sec. 5 |
| look up a field, a weight, a tier rule, a flag | Sec. 6, `data/schema-v1.json`, `manual/coding-manual-v1.2.md` |
| read the exact tables behind the paper | `supplements/supp-a-anchor-recovery.md`, `supp-b-calibration-rounds.md`, `supp-c-dataset-statistics.md` |
| look up one competition's codes, flags, anchors and tier | `supplements/supp-d-all-records.md`, one row per record |

## 1. The question VAR asks

Can an open instrument, applied by any agent or person, separate credible academic competitions from less credible ones using only signals that can be quoted from public pages, and can that separation be checked against institutional anchors that never enter the score?

The question comes from a practical situation. Fee-charging competitions that call themselves international or olympiad have multiplied in Vietnam and elsewhere. A Vietnamese ministry letter of September 2026 asks provincial education departments to review such competitions before schools take part, but names no instrument for the review. Existing rankings that parents can find are opinion lists: they are not reproducible, and most do not cover the competitions active in Vietnam. VAR is an attempt at a reproducible alternative. The design goal, stated in the manual before collection started, is that two independent runs on the same competition land within one tier step of each other and agree on at least 90% of field values.

VAR does not decide whether a competition is good, legal or worth entering. It records observable facts with a source, applies a frozen scoring rule, and reports how far independent coders agree.

## 2. How the instrument is built

### 2.1 Anchors are held out of the score

Each record carries three anchors collected from sources outside the organiser: A1, recognition by a federation or a national team pipeline; A2, listing by a ministry or education department; A3, coverage by independent press. None of them enters the risk score. They exist only to test it. An early version of the pipeline let anchor information leak into the score and reported an AUC of 1.0, which is why the separation is now a rule of the manual and enforced in `src/var_rating/score.py`. A fourth anchor, A4, is the number of editions with archived results; it enters the popularity index, not the risk score.

### 2.2 The score reads seven signal fields

The credibility risk score sums fixed weights over organiser type, entry mode, fee model, published jury, results archive, award rate and flags. Each field is an enumeration of at most four values or a small bucket table, never a 1 to 10 scale, because wide scales let a coder drift toward the middle. The weights are listed in Sec. 6.3 and frozen in the scorer; changing a weight creates a new manual version.

A field that cannot be quoted from a page is null, never guessed. Null costs a fixed, published penalty: entry mode 5, fee model 5, jury 4, archive 4, award rate 6. The penalty is a cost for the coder who cannot find the page and an incentive for the organiser who does not publish it.

### 2.3 Absence-codable and evidence-only fields

Round 1 of the invariance test failed partly because the instruction contradicted itself: one sentence said "otherwise N", another said "null when you cannot quote". Manual v1.1 split the fields into two kinds. Absence-codable fields, such as jury published and results archive, are never null; if the pages do not show the thing, the coder writes the "not shown" value. Evidence-only fields, such as award rate and countries participating, stay null without a quote. The judge instruction in `data/probe-judge-instruction.txt` is organised around this split.

### 2.4 One flag is derived, not judged

Flag F3, "intl-claim-unverifiable", is computed by the scorer from the competition name, the organiser type and the verified country count. Round 1 showed that judges disagreed on it, so v1.1 removed it from the judge's output and made it mechanical. The other five flags are coded from an observed behaviour with a URL; the manual lists the behaviour for each and, for readers in Vietnam, the regulation that motivated the flag. A flag is not a legal finding.

### 2.5 A two-dimensional tier

The risk score gives a credibility band; a separate popularity index, built from reach fields, gives a popularity band. The tier is read from the three by three grid in Sec. 6.3, credibility first. Two gates then adjust the tier: A1 = Y floors the tier at A, and a private or opaque organiser with an award rate above 50% and no results archive is capped at C. A third gate for child-protection flags is declared in the code but inactive until enough records carry those flags; the scorer keeps `CHILD_GATE_ACTIVE = False` and the dataset currently has 2 records with F4 and 1 with F6.

### 2.6 The invariance test separates collection from judging

Collection uses agents with web access and produces the 193 records. Judging uses a frozen evidence pack per competition, at most six pages with HTML stripped and 5,000 characters per page, so that every judge reads the same input, with JSON output only and no web requests. API judges run at temperature 0, one record per call; agent judges read five records per context (Supplement B.2). The agreement figures in the paper are for the judging step. The gap between a judge's tier and the pipeline's tier measures the collection effect and is reported separately in Supplement B.6.

Two thresholds were fixed before round 1: Fleiss kappa of at least 0.7 per enumerated field, and tier agreement within one step of at least 90% for every pair of judges.

## 3. What the data shows and what it does not

### 3.1 Anchor recovery

The frozen score, which never saw the anchors, recovers them with AUC 0.946 against A1 (n = 104, 95% CI 0.90 to 0.98), 0.918 against A2 (n = 103, CI 0.86 to 0.97) and 0.727 against A3 (n = 96, CI 0.62 to 0.83). Two checks address the obvious objection that organiser type alone explains A1: dropping the organiser term leaves AUC at 0.929, and restricting to the 80 non-federation organisers leaves it at 0.921. A single rule, "organiser is private or opaque", reaches 0.794, and the fee model alone reaches 0.845, so the composite score carries information beyond either.

A3 is weak and is reported as weak. Of 39 competitions with independent press, 32 items are routine coverage and 5 are investigative; the investigative items sit on competitions the score already places low, so press presence as such does not track credibility.

### 3.2 Agreement between judges

Over three rounds, per-field kappa rose from 0.574 to 0.795 for organiser type and from 0.205 to 0.608 for results archive; fee model stayed above 0.9; entry mode stayed near 0.77 until v1.2 and then reached 0.795. In round 3, three of five fields pass the 0.7 threshold, jury published passes by 100% agreement, and results archive does not. Tier agreement within one step is 85%, 85% and 90% for the three judge pairs, against a 90% target. The instrument therefore does not yet meet its own invariance criterion, and the paper says so.

The four records where judges spread by more than one step are listed in Supplement B.7. Each traces to one reading that the instruction did not exclude: an organising committee read as a federation, an organiser's own application process read as selective entry, a country count taken from a marketing page, and a finalist testimonial read as a results archive. The four corresponding sentences are proposed for manual v1.3 and have not been tested.

Two further limits of the agreement evidence. First, all three rounds used language-model judges; the human rater named in the protocol has not been run. Second, all 20 probe competitions have jury published = N in every judge's output, so kappa for that field is undefined and its agreement on positive cases is untested.

### 3.3 The dataset

The 193 records are mathematics-heavy (98), mostly secondary level or both levels, and organised from the United States (42), Vietnam (18), Singapore (16) and India (16), with 35 records whose organiser country could not be established. Completeness is uneven: award rate is known for 15% of records and fee in USD for 26%, while founded year and verified editions reach 82%. Sixty-two popularity values are organiser-claimed rather than verified. A2 was checked for 53% of records, so the A2 comparison rests on 103 competitions. These figures bound what the AUC values mean; they are not a census of competitions.

For Vietnam, 53 competitions have confirmed participation in the latest edition. Sixteen are listed by the ministry or a provincial department. The 18 with a private or opaque organiser all sit in tiers B to D, and 9 of them in D. Named flags among the 53: no-refund-terms 9, intl-claim-unverifiable 8, fee-via-school 7.

### 3.4 What a next study would change

A fourth round with v1.3 would show whether the four sentences close the gap; a human rater would show whether agreement holds beyond language models; probe competitions with a published jury would make the jury field testable. Collecting the five secondary signals listed as S8 to S12 in the manual, and measuring their added AUC against A1 before assigning weights, is the planned extension.

## 4. Reproduce

Python 3.10 or newer, standard library; `openpyxl` only for the optional xlsx export. After `uv sync --dev` (or `pip install -e .`), from the repository root:

```
python -m var_rating.score
python -m var_rating.validate_anchors
python -m var_rating.invariance
python -m var_rating.supplements
```

Expected: the scorer prints `records: 193 | validation issues: 2` and the tier counts S 20, A 69, A- 3, B+ 13, B 19, B- 23, C 6, C- 16, D 24, and rewrites `output/var-scored.json` byte for byte. To check, run `pytest`: it rebuilds every output and supplement in a temporary directory and compares SHA-256 with the released files. The validation step reproduces Supplement A.1, the invariance step Supplement B.3 to B.6 for round 3, and the supplements step all four supplement files.

Rerunning a judge is not reproducible across model versions. The released judge outputs in `data/probe-round3/` and `data/probe-*.json` are the ones reported.

## 5. Extend

### 5.1 Code a new competition

1. Build an evidence pack with `src/var_rating/probe/build_packs.py`, or open at most six pages by hand in the manual's order: rules, fees, awards, results, committee, legal entity.
2. Fill the record following `data/probe-judge-instruction.txt` and `manual/coding-manual-v1.2.md` Sec. 1 and 2: value, URL and a quote of at most 25 words for every non-null field. Do not read the organiser's "about" or testimonial pages before coding.
3. Add the record to a new `data/shard-7.json` with a unique kebab-case `id`, then rerun the scorer. Do not assign a tier by hand; the scorer does.

### 5.2 Add a jurisdiction to A2

`A2_ministry_whitelist` is a list of codes of the form `CC-BODY`, for example `VN-MOET` or `HK-EDB`. Append `-affiliated` when a subordinate institute co-organises rather than the ministry listing the competition, and `-negative` when the ministry has explicitly declined; neither counts as a listing in validation. Leave the list empty when checked and nothing found, and null when not checked.

### 5.3 Run a fourth judging round

1. Copy `data/probe-judge-instruction.txt`, apply the v1.3 sentences from manual Sec. 7, and record the change in the manual changelog.
2. Run `python -m var_rating.probe.score_llm <model>` once per judge; the runner reads the gateway key from the environment and prints nothing secret.
3. Run `python -m var_rating.invariance` and keep the thresholds of Sec. 2.6. A round that misses a threshold is still a result and is reported as one.

### 5.4 Change a weight

Edit `WEIGHTS`, `POP` or `TIER` in `src/var_rating/score.py`, bump the manual version, log the reason in manual Sec. 7, and rerun Sec. 4. Anchor AUCs computed under the new weights are comparable to Supplement A only if the record set is unchanged.

## 6. Reference

### 6.1 Files

| Path | Content |
|---|---|
| `manual/coding-manual-v1.2.md` | Manual, Vietnamese, authoritative: principles I1 to I9, coding procedure, field table with real PASS and FAIL examples, flags F1 to F6, gates, invariance protocol, changelog |
| `manual/coding-manual-v1.2-en.md` | English translation of manual sections 0 to 5 and 7 |
| `data/schema-v1.json` | Record schema, one object per competition |
| `data/shard-1.json` to `shard-6.json` | Collected records as delivered by the collectors |
| `data/patch-*.json` | Field patches from follow-up collection, applied by the scorer after merging |
| `data/probe-set-20.json`, `probe-set-20-truth.json` | The 20 probe competitions and their pipeline tiers |
| `data/probe-evidence/<id>.json` | Frozen evidence pack per probe competition |
| `data/probe-round1/`, `probe-round2/`, `probe-round3/` | Per round: instruction text, raw judge outputs, `invariance-summary-r<n>.json` |
| `data/probe-judge-instruction.txt`, `data/probe-*.json` | Round 3 instruction and judge outputs, the current state |
| `output/var-scored.json` | 193 scored records |
| `output/validation-summary.json` | Anchor recovery as produced by `src/var_rating/validate_anchors.py` |
| `output/invariance-summary.json` | Round 3 agreement as produced by `src/var_rating/invariance.py` |
| `output/excluded-out-of-scope.txt` | Record ids dropped by the scope rule |
| `output/validation-errors.txt` | Issues found while merging; currently two cross-shard duplicate ids, resolved by keeping the first copy |
| `src/var_rating/` | Scorer, anchor validation, invariance test, pack builder, judge runner, part merger, supplement and figure generators |
| `tests/` | Byte-for-byte rebuild, paper numbers (`results/PROVENANCE.md`), scorer unit checks |
| `supplements/` | Generated tables A to D |

### 6.2 Record fields

| Field | Values | Role |
|---|---|---|
| `organiser_type` | federation, government, nonprofit, university, private, opaque | signal S1 |
| `entry_mode` | selective, open-free, open-fee, null | signal S2 |
| `fee_model` | free, entry, travel, medal, null | signal S3 |
| `award_rate_pct` | number or null | signal S4 |
| `jury_published` | Y, N | signal S5 |
| `results_archive` | Y, N | signal S6 |
| `flags` | list of F1 to F6 plus free-text collector notes | signal S7 |
| `countries_participating`, `entrants_annual`, `A4_years_verified`, `wiki_article`, `vn_participation` | numbers, Y or N, Y P N U | popularity P1 to P5 |
| `A1_federation` | Y, N, null | anchor |
| `A2_ministry_whitelist` | list of jurisdiction codes, empty, or null | anchor |
| `A3_press_independent`, `A3_kind` | Y P N null; investigative, coverage, PR, null | anchor |
| `sources`, `accessed`, `confidence`, `notes` | URLs, date, H M L, text | provenance |

Scope: academic-subject contests only. Science fairs, robotics, essay and debate contests and one television quiz show are excluded; the ids are in `output/excluded-out-of-scope.txt`.

### 6.3 Score, bands, tier

Risk weights, higher means more risk, maximum 100:

| Field | Weights |
|---|---|
| organiser type | federation 0, government 0, nonprofit 0, university 0, private 10, opaque 20 |
| entry mode | selective 0, open-free 3, open-fee 10, null 5 |
| fee model | free 0, entry 5, travel 12, medal 20, null 5 |
| jury published | Y 0, N 8, null 4 |
| results archive | Y 0, N 8, null 4 |
| award rate | below 15% 0, 15 to below 30% 6, 30 to below 50% 14, 50% and above 22, unpublished 6 |
| flags | 4 each, capped at 12 |

Popularity points, maximum 100: countries 0 gives 0, 1 to 4 gives 10, 5 to 14 gives 20, 15 to 39 gives 30, 40 and above gives 40; entrants below 1,000 gives 0, below 10,000 gives 8, below 100,000 gives 16, above gives 25; verified editions below 3 gives 0, below 10 gives 8, below 25 gives 14, 25 and above gives 20; Wikipedia article 10; Vietnamese participation Y 5, P 2.

Bands: risk 0 to 20 is C-High, 21 to 45 is C-Mid, above 45 is C-Low; popularity 55 and above is P-High, 30 to 54 is P-Mid, below 30 is P-Low.

| | P-High | P-Mid | P-Low |
|---|---|---|---|
| C-High | S | A | A- |
| C-Mid | B+ | B | B- |
| C-Low | C | C- | D |

Gates, applied after the grid: A1 = Y floors at A; private or opaque with award rate above 50% and archive N caps at C; child-protection gate declared, inactive.

### 6.4 Flags

| Flag | Observed behaviour |
|---|---|
| F1 `fee-via-school` | fees invoiced to, collected by or paid through the school or teacher |
| F2 `award-as-kpi` | award counts published per school, district or province as a ranking, or schools invited to report awards as performance |
| F3 `intl-claim-unverifiable` | derived: name claims international or olympiad status, organiser private or opaque, at most 3 verified countries |
| F4 `child-data-no-consent` | registration collects data of children under 16 without a parental consent step or a data policy |
| F5 `no-refund-terms` | no refund or cancellation term for a failed online sitting, or fee non-refundable in all cases |
| F6 `personal-bank-account` | fees paid to a personal account rather than a legal entity |

Counts in the dataset: F3 20, F5 9, F1 7, F4 2, F2 2, F6 1. The `flags` list also carries 13 free-text collector notes on 12 records; they are not manual flags and do not enter the score.

## 7. Open questions

1. `medal` as a fee model has no record yet; keep it or merge into `travel`.
2. Report round 3 as the final agreement table, or run round 4 with v1.3 first.
3. Award rate when honourable mentions are computed over non-medalists: use the published band total as the denominator, or recompute.
4. Signals S8 to S12: collect for the 20 probe and 53 Vietnam-active records first and measure the added AUC against A1, or collect for all 193.

## 8. Corrections

A correction follows the same rule as collection: one URL and one quote per changed field, no reputation argument. The pipeline accepts corrections as `data/patch-<topic>.json` files mapping a record id to the changed fields; the scorer applies them after merging and before scoring, so the released record set can be corrected without editing the shards.
