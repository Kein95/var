# VAR Coding Manual v1.2, English translation of sections 0 to 5 and 7

Translated from `coding-manual-v1.2.md` (Vietnamese, dated 2026-09-15, updated 2026-09-16). The Vietnamese file is the authoritative instrument; its Sec. 6, internal narrative notes, is not translated. Where this translation and the Vietnamese text differ, the Vietnamese text applies. Weights, bands and the tier grid are in `SUPPLEMENT.md` Sec. 6.3 and are frozen in `src/var_rating/score.py`.

Scope: K-12 academic-subject competitions (mathematics, science, informatics, AI, languages, multi-subject academic). Excluded: science fairs, robotics, essay and debate, business and arts.

## 0. Goal and invariance principles

Goal: any agent (Claude, GPT, Gemini, a local model) or any person, reading the same set of URLs for the same record, lands on the same tier within one step and on the same value for at least 90% of fields.

Principles, checked against the 194 collected records:

| # | Principle | Reason |
|---|---|---|
| I1 | A field is a binary checklist item or an enum of at most 4 values; no 1 to 10 scales | Wide scales pull agents to the middle and drift lenient |
| I2 | Every field has at least one PASS and one FAIL example taken from a real record (Sec. 2) | "Be strict" does not calibrate; examples do |
| I3 | Do not read the organiser's "about us", introduction or testimonial pages before coding; read only rules, fees, awards, results and committee pages | Organiser self-promotion primes the agent towards leniency |
| I4 | Every non-null value carries a URL and a quote of at most 25 words (`quote`) | Forces grounding and allows audit; if the agent cannot quote, the value is null |
| I5 | Unknown is null; do not guess. Null carries a fixed, published penalty (award +6, jury +4, archive +4, entry +5, fee +5) | A wrong value is worse than a missing one; the null penalty is the organiser's incentive to publish |
| I6 | Fresh context per record (one record per call, no batching within one context) | Batching accumulates leniency |
| I7 | The score uses SIGNALS only; ANCHORS A1 to A4 stay outside the score and serve validation | Avoids label leakage (lesson from v0: a spurious AUC of 1.0) |
| I8 | Weights are frozen in `src/var_rating/score.py`; changing a weight means a new version | Pre-registration |
| I9 | Held-out probe: every 50 records, re-code 5 known FAIL records; if the agent passes them, re-calibrate | Detects decay |

## 1. Coding one record (agent or person)

```
Input : {id, name, website, aliases}            <- no description, no previous score
Step 1: open at most 6 pages in this order: rules/regulations -> fees/registration ->
        awards/medal criteria -> results/archive -> committee/jury -> contact/legal entity.
        Record the URL of every page.
Step 2: fill SIGNALS S1 to S7 (Sec. 2); each field = value + url + quote.
Step 3: fill POPULARITY P1 to P5.
Step 4: fill ANCHORS A1 to A4 from sources OUTSIDE the organiser.
Step 5: flags F1 to F6 (Sec. 3); each flag = one observable event + URL.
Step 6: confidence H/M/L; notes of at most 300 characters, facts only.
Output: JSON per data/schema-v1.json plus quote_{field} fields.
Banned: the words "predatory", "scam", "reputable" in the output. Do not assign a tier; the script does.
```

## 2. Field table: definition, source, decision rule, real examples

Examples are record ids in `output/var-scored.json`. PASS is the safer value and FAIL the riskier one; neither means right or wrong.

### Signals (enter the score)

| Field | Decision rule | Preferred source | PASS (id) | FAIL (id) | Null when |
|---|---|---|---|---|---|
| S1 `organiser_type` | The legal entity named on the rules or the receipt. `federation` = national or international subject society, or an olympiad union (IMO, IPhO, WRO, VMS); `government` = ministry, department or public school; `nonprofit` = traceable nonprofit registration; `university`; `private` = company; `opaque` = no legal entity found, brand name only | footer, terms, business registries (ACRA, Companies House, dangkykinhdoanh.gov.vn) | `imo` federation; `hsg-quoc-gia` government | `hkimo` private (Olympiad Champion Education Centre Ltd); `wmtc` opaque (no legal entity) | Never null; use `opaque` |
| S2 `entry_mode` | `selective` = entrants must pass a national or school selection run by a third party; `open-free` = anyone may register, no fee; `open-fee` = anyone may register, fee charged | registration page | `ipho` selective; `bebras-international` open-free | `sasmo` open-fee | No registration page found |
| S3 `fee_model` | `free`; `entry` = fee for the first round; `travel` = the final requires buying the organiser's travel or hotel package; `medal` = medals or certificates can be bought, or a fee is charged to receive an award | fees page, tour package, award-collection form | `imo` free; `ikmc` entry | `simoc` travel; no `medal` example in the data yet; if met, quote the sentence that sells the medal | No fees page |
| S4 `award_rate_pct` | Total share of first-round entrants receiving any award (gold, silver, bronze, honourable mention or merit) as the published rules state it. Count only published quotas; do not derive from medal counts and entrant counts when the rules do not state a quota | awards or medal-criteria page | `imo` about 50 (half receive a medal by IMO regulation); PASS here because it follows a selective round | `hkimo` 60 and above (G/S/B/M each about 15 to 20%) | No quota published |
| S5 `jury_published` | Y = real names with affiliations on the problem or judging committee, at least 3 people, on a dedicated page | committee or jury page | `ioi` Y (ISC list) | `timo` N | N when not found after two pages |
| S6 `results_archive` | Y = results from at least two earlier years downloadable in public (award lists or scores) | results page | `imo` Y (imo-official) | `fmo` N | N when not found |
| S7 `flags[]` | See Sec. 3 | | | | `[]` |

Proposed v1.3 fields (proposed 2026-09-16, not in the score; to be collected for the probe set and the Vietnam-active records first, then measured for added AUC before any weight is assigned, per I8):

| Field | Decision rule | Source | Null when |
|---|---|---|---|
| S8 `own_website` | Y = the competition or organiser has its own domain, not a subpage of an agent, a Facebook page or a Google Form | website | Never null (N) |
| S9 `contact_full` | Count 0 to 3: a specific office address (street number), a phone number, an email on the organiser's own domain (not gmail). Each item needs a quote | footer, contact, terms | Never null (0) |
| S10 `score_reported` | Y = entrants receive a numeric score, not only an award or a percentile; stated in rules or FAQ | rules, FAQ, results page | N when not found |
| S11 `appeal_allowed` | Y = a published appeal or re-marking procedure (deadline, fee, how to file) | rules, FAQ | N when not found |
| S12 `script_review` | Y = entrants may see their own marked script, not only a general answer key | rules, FAQ | N when not found |
| S13 `contact_shared` | Cross-record check of S9: the same address, phone number or email domain as at least one other competition whose `organiser` is declared under a different name; record the list of matching ids. A match raises the flag `shared-contact-network` (+4, within the cap of 12) and queues the record for deeper checking (Sec. 3, step 2): business registration, representative, domain history, shared payment account. No conclusion of fraud is written; behaviour and URL only | cross-check script run after S9 is collected (`data/contact-dedup.json`) | `[]` |

Reason: S8 and S9 measure traceability of the responsible party (the 2025 Advertising Law requires advertisements for education services to name the organisation and its address); S10 to S12 measure procedural fairness (decisions explainable, an appeal channel). Expectation: federation olympiads have S10 to S12 almost by default (the IMO publishes per-problem scores and coordination), commercial competitions usually report awards only.

### Popularity (enter the popularity index, not the risk score)

| Field | Rule | Note |
|---|---|---|
| P1 `countries_participating` | Number of countries in the most recent edition, from the results page or ceremony photographs; if only the organiser's claim is available, record it with `claimed:true` | Domestic competition = 1 |
| P2 `entrants_annual` | Entrants in the most recent edition; never the cumulative "since 2010" figure | Multi-round competitions: take round 1 |
| P3 `A4_years_verified` | Number of years with countable archived results; 0 = not yet counted (script fallback = 2026 minus founded year) | |
| P4 `wiki_article` | Y if a Wikipedia article exists in any language and was not created by the organiser (check the edit history) | |
| P5 `vn_participation` | Y = an agent or a sitting in Vietnam in the most recent edition; P = sporadic; N; U | |

### Anchors (held out; used only for validation, and A1 as a tier floor)

| Field | Rule | Source must be OUTSIDE the organiser's site |
|---|---|---|
| A1 `A1_federation` | Y if (a) the competition belongs to an international or regional olympiad union, or (b) a national subject society uses it to select its team. A private company is never Y (bug fixed in v1: dr-ct, bebras) | union site, subject-society site, team-selection decisions |
| A2 `A2_ministry_whitelist` | Jurisdiction codes for which an official letter, decision or page of a ministry or department names the competition: `VN-MOET`, `VN-SoGD-<province>`, `CN-MOE-2025`, `HK-EDB`, `SG-MOE`, `IN-CBSE`. Suffix `-affiliated` = a subordinate unit (institute, centre) co-organises, or only a secondary source says "approved by the ministry"; not counted as listed. Suffix `-negative` = a warning or non-recognition document | ministry and department portals, luatvietnam, moe.gov.cn |
| A3 `A3_press_independent` | Y = independent press coverage of the competition; P = PR or reprints only; N = none found | Tuoi Tre, VnExpress, ST, SCMP and similar; check for "sponsored" or "PR" labels |
| A3 `A3_kind` | Only when A3 = Y. `investigative` = an article that investigates, analyses or questions fees, oversight or the "international" claim (for example giaoduc.net.vn, 2025-10-28); `coverage` = results or events reported in the newsroom's own words; `PR` = sponsored content or a press release. State-owned papers are classified by article type, not ownership. Reason: being mentioned is not being verified (A3 AUC 0.72 because the press also reports tier-D competitions) | same sources as A3 |
| A4 | = P3 | |

## 3. Flags: legal and child-protection view

A flag is an observable event plus a URL; each flag adds 4 to risk, capped at 12. No legal conclusion is written, only the behaviour. The Vietnamese legal references name the flags; they are not used to score legality.

| Flag | Observed behaviour | Vietnamese legal reference (so a reviewer sees the currency) |
|---|---|---|
| F1 `fee-via-school` | Fees collected through teachers or the school, or the school "mobilises" participation | Official Letter 5922/BGDDT-GDPT (2026-09-03): contests run with businesses must "not raise funds and not pressure pupils and parents to take part" |
| F2 `award-as-kpi` | The organiser publishes rankings or award counts by school, district or province, or invites schools to use results as performance achievements. A generic "achieved good results" is not enough; award counts must be tied to a unit | Letter 5922: "do not use the number of awards as a basis for performance evaluation" |
| F3 `intl-claim-unverifiable` | Calls itself "international olympiad" or "international" but has at most 3 real countries or no multi-country results | Amended Advertising Law 75/2025/QH15 and Decree 342/2025 (misleading advertising content) |
| F4 `child-data-no-consent` | The registration form collects data of pupils under 16 (photo, date of birth, school) with no parental or guardian consent step and no data-protection policy | Law on Children 2016 (Art. 1: under 16; right to privacy); Decree 13/2023/ND-CP (children's personal data, parental consent) |
| F5 `no-refund-terms` | No refund or cancellation term when an online sitting fails, or the fee is non-refundable in all cases | Law on Protection of Consumer Rights 2023 (unfair terms) |
| F6 `personal-bank-account` | Fees paid into a personal account rather than a legal entity's | evidence of the legal entity (S1) |

A flag is not a finding of a violation; the paper reports flag frequency by tier only.

## 4. Hard gates

- Floor A: A1 = Y (union or team-selection competition).
- Cap C: S1 in {private, opaque} and S4 above 50 and S6 = N.
- Cap B- (child-protection gate), declared in v1 with `CHILD_GATE_ACTIVE = False` in the script: F4 or F6 present means no tier above B-. Reason: child protection is a threshold, not a weight. To be enabled (v1.1) once F4 and F6 have been collected for all Vietnam-active records (in progress, `data/patch-flags-vn.json`) and at least 5 records carry F4; if fewer, keep it inactive and report the real count.

Scope rule applied with the gates: a television game show (Duong len dinh Olympia) is not a competition and is excluded (`EXCLUDE_IDS`); `multi` is renamed `multi-academic` and kept.

## 5. Invariance protocol (run before submission)

Plan, fixed before round 1:

1. Draw a probe set of 20 records: 10 from tiers S/A and 10 from tiers C/D of the current run, tier hidden.
2. Code with 3 different agents (Sonnet, Opus, one non-Anthropic model) plus 1 person, one context per record, input limited to {id, name, website}.
3. Measure Fleiss kappa per enumerated field, ICC for award_rate, and tier agreement within one step. Thresholds: kappa >= 0.7 per field; tier within one step >= 90%.
4. A field with kappa < 0.7: revise the descriptor, add PASS/FAIL examples, re-code, and log the change in Sec. 7.
5. Report the kappa table in the paper; if a threshold is missed, report it as is (a negative result is still a result).

As run (2026-09-15): fixed probe set `data/probe-set-20.json` (seed 20260915; 10 S/A + 9 C/C-/D + one competition included by design); frozen evidence packs `data/probe-evidence/<id>.json` (at most 6 pages, HTML stripped, 5,000 characters per page) so every judge reads the same input; `src/var_rating/probe/score_llm.py <model>` calls an OpenAI-compatible gateway (key from env `NINE_ROUTER_KEY`), one record per request, temperature 0, JSON only; `src/var_rating/invariance.py` writes the summary (Fleiss kappa per enumerated field, share within tolerance for award rate and countries, pairwise tier exact and within one step, tier against the pipeline). Judges planned at this point: `kr/claude-opus-5`, `ag/gemini-3.8-flash-high`, `kr/gpt-5.6-sol`.

Translator's note, not in the Vietnamese text: as run, the protocol departs from the plan above in four ways. Judges read frozen packs instead of the website; no human coder took part; the numeric fields are reported as a share of pairs within tolerance, not as ICC; the Claude judges ran as agents, five packs per context with temperature not set, while the API judges ran at temperature 0, one pack per call (Supplement B.2). The round tables mark the numeric fields as passing, but no threshold was fixed for them; the paper reports them descriptively. The design note below says judges have no web access: the agent judges had web tools available, were told not to use them, and made no web requests. The v1.2 entry in section 7 abbreviates the organiser tie-break; the judge instruction (`data/probe-judge-instruction.txt`) also maps Institute to federation and Trust to nonprofit. The file `decisions-v1-open-questions.md` named in section 7 is a working note not included in this repository; the v1.0.1 entry lists the decisions it records.

Calibration rounds 1 and 2 (2026-09-15, Opus and Sonnet as agent judges on the same packs):

| Field | kappa r1 (v1.0.1) | kappa r2 (v1.1) | Note on r2 |
|---|---|---|---|
| organiser_type | 0.574 | 0.704 | 3 remaining disagreements, federation/opaque/private, where an owner is named without a legal form (aimo, regeneron-sts, genius-olympiad) -> v1.2 tie-break |
| entry_mode | 0.772 | 0.772 | |
| fee_model | 1.0 | 1.0 | |
| jury_published | -0.102 | undefined, 100% agreement (20/20 = N) | v1.1 excludes board, advisory and welcome pages from jury |
| results_archive | 0.205 | 1.0 | v1.1: a Wikipedia table counts; aggregate or login-only pages do not |
| award_rate (+-10) | | 100% (3 numeric pairs) | icho 67 vs 73: honourable mentions counted over non-medallists; the denominator needs fixing |
| countries (+-5) | | 100% (8 pairs) | |
| tier within one step, pairwise | 70% | 85% | below 90%; all 3 disagreements come from organiser_type |

Round 3 (2026-09-16, v1.2, three judges: `ag/gemini-3.7-flash-high` and `glm-5.3-flash` through the API, `claude-sonnet-5` through a subagent; Opus dropped on 2026-09-15):

| Field | kappa r3 | % agreement | pass |
|---|---|---|---|
| organiser_type | 0.795 | 80 | yes |
| entry_mode | 0.795 | 80 | yes |
| fee_model | 0.93 | 95 | yes |
| jury_published | undefined | 100 (20/20 N) | yes, by the v1.2 rule |
| results_archive | 0.608 | 85 | no |
| award_rate +-10 | | 100 (9 pairs) | yes |
| countries +-5 | | 100 (24 pairs) | yes |
| tier within one step, pairwise | | Gemini-Sonnet 85, Gemini-GLM 85, Sonnet-GLM 90 | no (needs >= 90 for every pair) |

The 4 records with a round-3 tier disagreement and the descriptor gap behind each (for v1.3): asmo-goa (Sonnet read the edition's organising committee as Committee -> federation; the tie-break should exclude an organising committee and keep only a standing governing body), genius-olympiad ("highly selective application" -> selective vs null; selective should mean a qualifying round run by a third party or a country, not the organiser's own application), simoc (Gemini took "30 countries" from an about page -> countries = 30 -> F3 dropped -> B; numbers from the organiser's about or marketing pages should be excluded even when specific), regeneron-sts (GLM coded archive Y from finalist testimonials; the archive should require a table or list of names with awards for >= 2 years, testimonials excluded).

Cause of the round-1 miss: conflicting instructions ("else N" vs "null when not quotable") and descriptors without exclusion examples. v1.1 splits fields into (A) absence-codable, never null, and (B) evidence-only, null when not quotable; F3 becomes a flag derived mechanically from the name and countries.

Design note: judges have no web access, on purpose. Collection (an agent with web access, which may vary) is separated from coding (judges on the same evidence); the paper reports kappa for the coding step, and differences due to collection are measured separately through completeness.

## 7. Changelog

Sec. 6 of the Vietnamese file holds internal notes for the submission narrative and is not translated.

- v1 (2026-09-15): created from 194 records; A1 corrected for private organisers (dr-ct, bebras); A4 = 0 treated as not counted; F1 to F6 added under Official Letter 5922, Decree 13/2023 and the 2025 Advertising Law.
- v1.0.1 (2026-09-15, decisions Q1 to Q7 in `decisions-v1-open-questions.md`): `-affiliated` for A2 (A2 AUC 0.882 -> 0.915); `A3_kind`; child gate declared inactive; Olympia excluded (193 records); `multi-academic`; one record kept in the probe set by design; judges through the gateway (Claude/Gemini/GPT); F2 descriptor tightened (award counts must be tied to a unit).
- v1.1 (2026-09-15, after round-1 kappa): `data/probe-judge-instruction.txt` splits (A) absence-codable from (B) evidence-only; owner is not host; federation includes a standing board or statutes; jury excludes board, advisory and welcome pages; archive includes a Wikipedia table and excludes aggregate or login-only pages; award_rate = total of band quotas; countries only from results or reports; F3 derived mechanically (`add_derived_flags`), judges do not output F3. Round 1 kept in `data/probe-round1/`.
- v1.2 (2026-09-15, after round-2 kappa): `organiser_type` tie-break when an owning body is named but its legal form is not: Society/Union/Association/Federation/Board/Committee/Council -> federation, Foundation -> nonprofit, a company suffix or a name as company/centre/training/academy/education or a named individual owner -> private, otherwise opaque. The test also reports `pct_agree` (kappa is undefined under complete agreement -> pass at 100%).
- v1.2 results (2026-09-16): round 3 with three judges, Opus not among them: four of five fields pass (three with kappa >= 0.7, jury_published by 100% agreement), `results_archive` 0.608, tier within one step 85 to 90%. Judge script: user-agent header added (the tunnel blocked Python-urllib), SSE stream collected, thinking disabled for GLM (`thinking.type=disabled`), empty content treated as an error so the record is re-coded on resume. Judge change: Opus replaced by GLM-5.3-Flash (z.ai).
- v1.3 (proposed, not applied): 4 descriptor fixes from round 3 (organising committee is not federation; selective = a third-party qualifying round; countries not from the organiser's about page; archive excludes testimonials) + 5 auxiliary criteria S8 to S12 (own website, full contact details, score report, re-marking, script review).
