# Supplement C: Dataset statistics

n = 193 competitions after schema validation, duplicate merging and 34 out-of-scope exclusions (`output/excluded-out-of-scope.txt`). Source: `output/var-scored.json`; schema: `data/schema-v1.json`; raw shards and patches: `data/shard-*.json`, `data/patch-*.json`; scorer: `src/var_rating/score.py`, which reproduces `var-scored.json` byte for byte.

## C.1 Field distributions

| Dimension | Distribution |
|---|---|
| Organiser type | nonprofit 81 · private 57 · federation 24 · government 18 · university 9 · opaque 4 |
| Entry mode | open-fee 95 · selective 72 · open-free 18 · null 8 |
| Fee model | entry 80 · free 73 · null 21 · travel 19 |
| Jury published | null 91 · N 63 · Y 39 |
| Results archive | Y 101 · null 49 · N 43 |
| Subject | math 98 · science-multi 24 · informatics 15 · multi-academic 14 · english 13 · physics 10 · other 5 · biology 4 · chemistry 3 · languages 3 · astronomy 2 · earth-science 2 |
| Level | secondary 100 · both 82 · primary 9 · university 2 |
| Organiser country (top 10) | US 42 · None 35 · VN 18 · SG 16 · IN 16 · HK 10 · GB 8 · RU 4 · TW 4 · CA 3 |
| Credibility band | C-High 78 · C-Mid 69 · C-Low 46 |
| Popularity band | P-High 42 · P-Mid 83 · P-Low 68 |
| Tier | S 20 · A 69 · A- 3 · B+ 13 · B 19 · B- 23 · C 6 · C- 16 · D 24 |

Null counts on jury and archive reflect the collection stage, when these fields were evidence-only; manual v1.1 made them absence-codable for judges.

## C.2 Completeness

| Field | Non-null share |
|---|---|
| countries_participating | 46% |
| entrants_annual | 35% |
| A4_years_verified | 82% |
| founded_year | 82% |
| award_rate_pct | 15% |
| jury_published | 53% |
| results_archive | 75% |
| fee_usd | 26% |
| A2_ministry_whitelist | 53% |
| A3_press_independent | 50% |
| A1_federation | 54% |

Popularity values marked as organiser-claimed rather than verified: 62.

## C.3 Flags

| Named flag | Records |
|---|---|
| intl-claim-unverifiable | 20 |
| no-refund-terms | 9 |
| fee-via-school | 7 |
| child-data-no-consent | 2 |
| award-as-kpi | 2 |
| personal-bank-account | 1 |

Records with at least one named flag: 4 of 92 in tiers S to A-, 12 of 55 in tiers B+ to B-, 19 of 46 in tiers C to D; the derived flag F3 (intl-claim-unverifiable) accounts for 17 of the bottom 19. The `flags` list also carries 13 free-text collector notes on 12 records (defunct contests, lapsed domains, brand reuse); they are not flags of the manual and do not enter the score.

## C.4 Tier by organiser type

| Tier | federation | government | nonprofit | opaque | private | university |
|---|---|---|---|---|---|---|
| S | 13 | 0 | 6 | 0 | 0 | 1 |
| A | 11 | 15 | 43 | 0 | 0 | 0 |
| A- | 0 | 0 | 3 | 0 | 0 | 0 |
| B+ | 0 | 0 | 13 | 0 | 0 | 0 |
| B | 0 | 1 | 9 | 0 | 7 | 2 |
| B- | 0 | 2 | 7 | 0 | 8 | 6 |
| C | 0 | 0 | 0 | 1 | 5 | 0 |
| C- | 0 | 0 | 0 | 0 | 16 | 0 |
| D | 0 | 0 | 0 | 3 | 21 | 0 |

## C.5 Vietnamese participation

53 competitions have confirmed Vietnamese participation in the latest edition (`vn_participation = Y`).

| Dimension | Distribution |
|---|---|
| Tier | S 14 · A 8 · B+ 7 · B 4 · B- 5 · C 3 · C- 3 · D 9 |
| Organiser type | private 17 · federation 14 · nonprofit 14 · government 6 · opaque 1 · university 1 |
| Organiser country | VN 18 · null 16 · HK 4 · IN 4 · SG 3 · FR 1 · IE 1 · IR 1 · LT 1 · MY 1 · SK 1 · TW 1 · US 1 |
| Subject | math 19 · english 8 · informatics 5 · multi-academic 5 · science-multi 4 · languages 3 · physics 3 · other 2 · astronomy 1 · biology 1 · chemistry 1 · earth-science 1 |
| Fee model | entry 18 · free 18 · null 14 · travel 3 |
| Tier of the 18 private or opaque organisers | B 1 · B- 2 · C 3 · C- 3 · D 9 |
| Named flags | no-refund-terms 9 · intl-claim-unverifiable 8 · fee-via-school 7 · child-data-no-consent 2 · award-as-kpi 2 · personal-bank-account 1 |
| Listed by VN-MOET or a Vietnamese department (A2) | 16 |

## C.6 Networks

| Network | n | Mean risk | Tiers | VN active |
|---|---|---|---|---|
| SIMCC | 11 | 49.6 | B 2 · B- 2 · C 1 · C- 4 · D 2 | 2 |
| OCEC | 6 | 51.8 | B- 1 · C- 3 · D 2 | 3 |
| Global Olympiads Academy (GOA) | 5 | 69.0 | C 1 · C- 1 · D 3 | 1 |
| Kangaroo | 4 | 48.5 | B+ 1 · C 1 · C- 1 · D 1 | 3 |
| SOF | 4 | 29.0 | B+ 4 | 4 |
| UKMT | 4 | 32.2 | A 2 · B- 2 | 0 |
| MAA | 3 | 12.7 | A 3 | 0 |
| Silverzone | 3 | 25.0 | B 3 | 0 |
| VioEdu/Violympic (FPT) | 3 | 49.0 | B 1 · B- 1 · D 1 | 3 |
| Bildung & Begabung | 2 | 17.0 | A 2 | 0 |
| CMS | 2 | 15.5 | A 2 | 0 |
| CREST | 2 | 63.0 | C- 2 | 0 |
| Chinese Mathematical Society | 2 | 17.5 | A 2 | 0 |
| Chiu Chang | 2 | 29.5 | B+ 1 · B- 1 | 1 |
| HBCSE | 2 | 15.0 | A 2 | 0 |
| Society for Science | 2 | 12.0 | A 2 | 0 |
| Trạng Nguyên (trangnguyen.edu.vn) | 2 | 42.5 | B- 1 · D 1 | 2 |
| AMT | 1 | 25.0 | B+ 1 | 0 |
| DemiDec | 1 | 46.0 | C 1 | 0 |
| EQuest/iSMART | 1 | 29.0 | B 1 | 1 |
| ETS/IIG | 1 | 47.0 | D 1 | 1 |
| Edmicro | 1 | 29.0 | B+ 1 | 1 |
| Humming Bird | 1 | 51.0 | C- 1 | 0 |
| Kangaroo (Association Kangourou Sans Frontieres) | 1 | 29.0 | B+ 1 | 0 |
| SMS | 1 | 25.0 | A 1 | 0 |
| Unified Council | 1 | 41.0 | B- 1 | 0 |

