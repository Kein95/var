# Supplement B: Calibration rounds

Three rounds of the agent-invariance test (paper Section IV-B) on the same 20 competitions. Source files: `data/probe-set-20.json`, `data/probe-evidence/` (frozen packs), `data/probe-round1..3/` (instruction, raw judge output, summary); code: `src/var_rating/probe/score_llm.py`, `src/var_rating/invariance.py`.

## B.1 Probe set

Twenty competitions drawn with seed 20260915: ten from tiers S to A, nine from tiers C, C- and D, one included by design. Pipeline tier distribution: S 3 · A 7 · C 2 · C- 5 · D 3. Each evidence pack holds at most six pages, HTML stripped, 5,000 characters per page.

## B.2 Rounds

| Round | Manual | Judges | Parse or refusal failures |
|---|---|---|---|
| 1 | v1.0.1 | Claude Opus 5, Claude Sonnet 5 | Claude Opus 5 0, Claude Sonnet 5 0 |
| 2 | v1.1 | Claude Opus 5, Claude Sonnet 5 | Claude Opus 5 0, Claude Sonnet 5 0 |
| 3 | v1.2 | Gemini 3.7 Flash, Claude Sonnet 5, GLM-5.3-Flash | Gemini 3.7 Flash 0, Claude Sonnet 5 0, GLM-5.3-Flash 0 |

Judges receive the instruction text of the manual version with the pack, are told to use neither prior knowledge nor the web, and return JSON only. Gemini 3.7 Flash and GLM-5.3-Flash ran through `python -m var_rating.probe.score_llm` at temperature 0, one pack per call. The Claude judges ran as agents that read packs from files, five packs per context, with temperature not set; their transcripts show no web requests. In round 3 one Sonnet 5 context, before writing its five records, read four Sonnet 5 output files for other round-3 records, already in its output folder, to match the key format. Thresholds fixed before round 1: Fleiss kappa >= 0.7 per enumerated field (null is its own category) and tier agreement within one step >= 90% for every judge pair. Added in v1.2, after round 2: when every judge gives the same code on every record kappa is undefined and the field passes at 100% raw agreement.

## B.3 Per-field agreement (Fleiss kappa)

| Field | R1 v1.0.1 | R2 v1.1 | R3 v1.2 | R3 95% interval | R3 raw agreement |
|---|---|---|---|---|---|
| organiser_type | 0.574 | 0.704 | 0.795 | 0.58 to 0.95 | 80% |
| entry_mode | 0.772 | 0.772 | 0.795 | 0.57 to 0.95 | 80% |
| fee_model | 1.000 | 1.000 | 0.930 | 0.78 to 1.00 | 95% |
| jury_published | -0.102 | undefined (100% raw) | undefined (100% raw) | undefined in every draw | 100% |
| results_archive | 0.205 | 1.000 | 0.608 | -0.09 to 1.00 | 85% |

R3 intervals are a cluster bootstrap over the 20 records: 5000 draws, seed 20260915, percentile method; each draw resamples records with replacement and keeps every judge's code on each, and draws where kappa is undefined are skipped. Any-flag kappa in round 3: 0.88. Tier kappa in round 3: 0.83. The undefined jury_published kappa in rounds 2 and 3 reflects a single code: every judge coded N on all 20 records.

## B.4 Numeric fields (pairwise, within tolerance)

| Field | R1 | R2 | R3 |
|---|---|---|---|
| award_rate_pct (tol. 10) | 100% of 1 pairs, mean abs. diff 0.0, both null 17, one null 2 | 100% of 3 pairs, mean abs. diff 2.0, both null 17, one null 0 | 100% of 9 pairs, mean abs. diff 1.3, both null 51, one null 0 |
| countries_participating (tol. 5) | 100% of 8 pairs, mean abs. diff 0.0, both null 8, one null 4 | 100% of 8 pairs, mean abs. diff 0.0, both null 11, one null 1 | 100% of 24 pairs, mean abs. diff 0.0, both null 26, one null 10 |

## B.5 Tier agreement between judges

Tier is computed by applying the frozen scorer, gates included, to each judge's codes with the pipeline's popularity and A1 anchor held fixed, so the comparison is on the published tier. The A1 floor applies to 7 of the 20 records; without it, round-3 exact agreement is 80% (Gemini 3.7 Flash and Claude Sonnet 5), 85% (Gemini 3.7 Flash and GLM-5.3-Flash) and 85% (Claude Sonnet 5 and GLM-5.3-Flash), within one step the same.

| Round | Judge pair | Exact | Within 1 step |
|---|---|---|---|
| round 1 (v1.0.1) | Claude Opus 5 and Claude Sonnet 5 | 70% | 70% |
| round 2 (v1.1) | Claude Opus 5 and Claude Sonnet 5 | 85% | 85% |
| round 3 (v1.2) | Gemini 3.7 Flash and Claude Sonnet 5 | 85% | 85% |
| round 3 (v1.2) | Gemini 3.7 Flash and GLM-5.3-Flash | 85% | 85% |
| round 3 (v1.2) | Claude Sonnet 5 and GLM-5.3-Flash | 90% | 90% |

## B.6 Tier agreement with the pipeline

This measures the gap between collection with web access and judging on a frozen pack, not judge disagreement.

| Round | Judge | Exact | Within 1 step |
|---|---|---|---|
| round 1 (v1.0.1) | Claude Opus 5 | 80% | 90% |
| round 1 (v1.0.1) | Claude Sonnet 5 | 55% | 65% |
| round 2 (v1.1) | Claude Opus 5 | 70% | 80% |
| round 2 (v1.1) | Claude Sonnet 5 | 75% | 85% |
| round 3 (v1.2) | Gemini 3.7 Flash | 65% | 75% |
| round 3 (v1.2) | Claude Sonnet 5 | 65% | 75% |
| round 3 (v1.2) | GLM-5.3-Flash | 75% | 85% |

## B.7 Round 3 per-record tiers

| id | pipeline | organiser_type | Gemini 3.7 Flash | Claude Sonnet 5 | GLM-5.3-Flash | spread > 1 step |
|---|---|---|---|---|---|---|
| aimo | C- | private | B | B | B |  |
| apho-physics | S | federation | S | S | S |  |
| asmo-goa | C | private | C | B+ | C | yes |
| egmo | S | federation | A | A | A |  |
| genius-olympiad | A | nonprofit | C- | B | B | yes |
| hkiso | D | private | D | D | D |  |
| icho | S | federation | A | A | A |  |
| indian-talent-olympiad | D | private | D | D | D |  |
| international-brain-bee | A | nonprofit | A | A | A |  |
| itmc | D | private | B- | B- | B- |  |
| kmo-korea | A | nonprofit | A | A | A |  |
| math-league | C- | private | C- | C- | C- |  |
| olimpiada-de-mayo | A | nonprofit | A | A | A |  |
| regeneron-sts | A | nonprofit | B | B | A | yes |
| sasmo | C | private | C | C | C |  |
| simoc | C- | private | B | C- | C- | yes |
| steam-ahead | C- | private | C- | C- | C- |  |
| timo | C- | private | C- | C- | C- |  |
| tournament-of-towns | A | nonprofit | A | A | A |  |
| usamo-aime-maa | A | nonprofit | A | A | A |  |

The 4 records with a spread above one step are the four disagreements discussed in the paper (Finding 4); each traces to one misreading and one sentence proposed for manual v1.3, untested pending a fourth round.

## B.8 Exploratory run not counted as a round

`data/probe-round2/` also holds `probe-ag-gemini-3.7-flash-high-v1.2draft.json`, Gemini 3.7 Flash coding the same 20 packs under the instruction text labelled a v1.2 draft, and `invariance-summary-r2-3rater-mixed.json`, which pools those codes with the round-2 Claude Opus 5 and Claude Sonnet 5 codes made under v1.1. The judges in this pool read different manual texts, so it does not meet the test's condition of one manual for every judge, and the paper does not report it as a round. Fleiss kappa: organiser_type 0.800; entry_mode 0.848; fee_model 1.000; jury_published undefined (100% raw); results_archive 0.856. Tier pairs within one step: Gemini 3.7 Flash and Claude Opus 5 95%; Gemini 3.7 Flash and Claude Sonnet 5 80%; Claude Opus 5 and Claude Sonnet 5 85%. It is released for completeness; round 3 is the reported test of v1.2.
