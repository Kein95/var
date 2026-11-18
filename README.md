# VAR: Testing Agent Invariance in Third-Party AI Assessment for Smart Cities

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](pyproject.toml)
[![Data: CC BY 4.0](https://img.shields.io/badge/Data-CC%20BY%204.0-lightgrey.svg)](LICENSE-DATA)

Reference implementation for **"VAR: Testing Agent Invariance in Third-Party AI Assessment for Smart Cities"**, accepted at the 20th International Conference on Computing and Communication Technologies (RIVF 2026).

![VAR pipeline](assets/pipeline.svg)

*Illustration only: the collector reads published pages, a frozen scorer turns the records into a risk score, held-out anchors A1 to A3 test that score (A1 only sets a tier floor), and frozen evidence packs test whether independent judges agree. For the actual procedure, read the paper (§III Construction Pipeline, §IV Validation).*

## Highlights

- A frozen, published scorer that rates 193 K-12 academic competitions on credibility risk and popularity, read into a nine-tier grid.
- Held-out validation: anchors from outside the organiser (federation, ministry, press) never enter the score; the score recovers federation recognition at AUC 0.946 and ministry listing at 0.918.
- An agent-invariance calibration: judges from different vendors code the same frozen evidence packs. Numerical thresholds were fixed before round 1; the undefined-κ unanimity exception was added after round 2.
- Three rounds reused the same 20 competitions. In round 3, three of five fields meet the κ point-estimate threshold, jury coding is unanimously N with undefined κ, and `results_archive` fails at κ = 0.608. Two of three tier pairs also fail; the complete invariance test does not pass.
- Byte-for-byte reproduction: every released output and supplement is rebuilt from `data/` and checked by SHA-256 in the tests.
- Standard library only for the pipeline; `matplotlib` for figures.

## Contents

- [Installation](#installation)
- [Data](#data)
- [Quickstart](#quickstart)
- [Reproducing Paper Results](#reproducing-paper-results)
- [Method](#method)
- [Scoring and Protocol Details](#scoring-and-protocol-details)
- [Ethics and Intended Use](#ethics-and-intended-use)
- [Repository Layout](#repository-layout)
- [Citation](#citation)
- [License](#license)

<details>
<summary><h2>Installation</h2></summary>

Python 3.10+ is required. No GPU, no network access and no API key are needed to reproduce the paper.

<details>
<summary><b>Option A: uv</b></summary>

```bash
uv sync --dev
```

</details>

<details>
<summary><b>Option B: pip</b></summary>

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[figures,xlsx]" pytest
```

On Windows, activate the environment with:

```powershell
.venv\Scripts\activate
```

</details>

</details>

<details>
<summary><h2>Data</h2></summary>

All inputs are in the repository under CC BY 4.0; nothing is downloaded for offline reproduction. The manual requests a URL and quotation for each non-null signal, but the released records retain record-level source lists rather than complete per-signal quotations. Flags and press-kind tags additionally store per-value URLs and quotes. The validator checks enums, identifiers and non-empty source lists; it does not verify quotation fidelity or semantic correctness. See [`data/README.md`](data/README.md) for each file.

| # | Data | Content | Size |
| - | --- | --- | --- |
| 1 | `data/shard-*.json`, `data/patch-*.json` | Collected records and follow-up patches; the scorer's input | 247 shard rows → 193 records (2 repeated ids skipped, 18 ids merged into 17, 34 out of scope) |
| 2 | `data/schema-v1.json` | Record schema | 1 |
| 3 | `data/probe-set-20.json`, `probe-set-20-truth.json` | Calibration competitions (seed 20260915) and their pipeline tiers | 20 |
| 4 | `data/probe-evidence/` | Frozen evidence packs, at most six pages each | 20 |
| 5 | `data/probe-round1/` to `probe-round3/` | Per round: judge instruction, raw judge outputs, agreement summary | 3 rounds |
| 6 | `manual/coding-manual-v1.2.md` | Coding manual M (Vietnamese, authoritative); `-en.md` translates sections 0 to 5 and 7 | v1.2 |

</details>

<details>
<summary><h2>Quickstart</h2></summary>

Score the 193 records and rebuild the released summaries:

```bash
python -m var_rating.score             # data/shard-*, patch-* -> output/var-scored.json
python -m var_rating.validate_anchors  # -> output/validation-summary.json  (Table III)
python -m var_rating.invariance        # -> output/invariance-summary.json  (Table IV, round 3)
python -m var_rating.supplements       # -> supplements/supp-a ... supp-d
python -m var_rating.figures           # -> figures/fig1..fig4 (-en variants are the paper's)
```

With uv, prefix each command with `uv run`. The scorer prints `records: 193 | validation issues: 2` and the tier counts S 20, A 69, A- 3, B+ 13, B 19, B- 23, C 6, C- 16, D 24; `git status` stays clean afterwards.

Check the whole reproduction in a temporary directory:

```bash
pytest
```

Re-run a judge (optional; not needed to reproduce the paper):

```bash
cp .env.example .env                              # NINE_ROUTER_BASE / NINE_ROUTER_KEY
python -m var_rating.probe.build_packs            # refetch live pages; the frozen packs are included
python -m var_rating.probe.score_llm <model>      # one judge via an OpenAI-compatible gateway
python -m var_rating.probe.merge_parts            # merge per-record agent-judge outputs
```

> Note: re-running a judge is not deterministic across model versions; the released judge
> outputs are the ones reported. The runner reads the key from the environment and prints nothing secret.

</details>

<details>
<summary><h2>Reproducing Paper Results</h2></summary>

Every value below is checked by [`tests/test_paper_numbers.py`](tests/test_paper_numbers.py) against [`results/provenance/aggregates.json`](results/provenance/aggregates.json); [`PROVENANCE.md`](results/provenance/PROVENANCE.md) maps each to its file and key.

| # | Paper element | Command | Released file | Headline |
| - | --- | --- | --- | --- |
| 1 | Table II, dataset | `var_rating.score` | `output/var-scored.json`, `supplements/supp-c-*.md` | n = 193 |
| 2 | Table III, anchor recovery | `var_rating.validate_anchors` | `output/validation-summary.json`, `supplements/supp-a-*.md` | A1 AUC **0.946**, A2 **0.918**, A3 0.727 |
| 3 | Table IV, agreement R1 to R3 | `var_rating.invariance` | `output/invariance-summary.json`, `data/probe-round*/`, `supplements/supp-b-*.md` | R3 κ 0.795 / 0.795 / 0.93 / undefined / **0.608** |
| 4 | Table V, Vietnamese participation | `var_rating.supplements` | `supplements/supp-c-*.md` | 53 of 193 |
| 5 | Fig. 1, record `fmo` | `var_rating.figures` | `fig1-example-en.pdf` | risk 71, popularity 5, tier D |
| 6 | Fig. 2, risk vs popularity | `var_rating.figures` | `fig3-scatter-en.pdf` | 193 points |
| 7 | Supplements A to D | `var_rating.supplements` | `supplements/` | bootstrap intervals, seed 20260915 |

SHA-256 of the released files (LF line endings on every OS, enforced by `.gitattributes`; the same list is in [`tests/test_reproduction.py`](tests/test_reproduction.py)):

```text
9d6f90f2395ec7d655b5cfbcde40ff801b6ce51fedf10538b9e8fb3e233fbe36  output/var-scored.json
df1db25c5eb7909271a1959a077c20a7cc03ebb2127adfd79bd8cf9f69fc0da4  output/validation-summary.json
0b65fe1a511d3bf8b32bbf08496fa3e435e7b555631be98c4f7ac0b07526a725  output/invariance-summary.json
659a964283e290464db8aecbadb530471931b61c24af3b93ae47cacc7f2d06c6  output/excluded-out-of-scope.txt
9f218922a33cf9f81d75f461cc9af44c3b3b3c8e023112d329c3ab2de8af70a2  output/validation-errors.txt
ffbadf5b83b4e2d6b93de316b7faed7324c5eca9c690b4d0d0113e5df86f9429  supplements/supp-a-anchor-recovery.md
83e68c19dd923f2993cafd5ec1d0612d5b819ffe9dc8ed21039cdb234bb64455  supplements/supp-b-calibration-rounds.md
2439997dbd9902786240777521bd2c8fb868d1cc3ff9683561916b40b5e352e7  supplements/supp-c-dataset-statistics.md
2f26a286167b06ef9836e9d9456f5647719549111302fa7f29ccb6d16c28310b  supplements/supp-d-all-records.md
```

Figure PDFs are not hashed: matplotlib embeds a timestamp and fonts differ by OS. The figure script asserts its plotted counts against Tables II and V before drawing.

</details>

<details>
<summary><h2>Method</h2></summary>

VAR builds and tests a credibility rating with the following pipeline:

1. Seed a list of competitions and collect one record each with agents that read at most six pages (paper Sec. III).
2. Check enumerated values, identifiers and source lists, skip repeated ids, merge cross-shard duplicates, apply patches and the scope rule (247 shard rows → 245 → 227 → 193). These checks are not a human audit of the collected codes.
3. Score each record with the frozen scorer: a credibility risk score from seven signal fields and a popularity index from reach fields, read into a 3 × 3 band grid and two gates (paper Sec. II, Table I).
4. Validate the score against anchors A1 to A3 collected from outside the organiser, which never enter the score (paper Sec. IV-A, Table III).
5. Test agent invariance: judges from different vendors code frozen evidence packs under the manual; agreement is Fleiss κ per field (paper Sec. IV-B, Table IV).

The risk score sums fixed weights:

$$
\text{risk} = \min\Big(100,\; w_\text{org} + w_\text{entry} + w_\text{fee} + w_\text{jury} + w_\text{archive} + w_\text{award} + \min(4\,n_\text{flags},\, 12)\Big)
$$

with the weights of `WEIGHTS` in [`src/var_rating/score.py`](src/var_rating/score.py). Credibility bands: C-High ≤ 20 < C-Mid ≤ 45 < C-Low.

</details>

<details>
<summary><h2>Scoring and Protocol Details</h2></summary>

### Weights (frozen at manual v1.2)

| Field | Values → risk points |
| --- | --- |
| organiser_type | federation, government, nonprofit, university 0 · private 10 · opaque 20 |
| entry_mode | selective 0 · open-free 3 · open-fee 10 |
| fee_model | free 0 · entry 5 · travel 12 · medal 20 |
| jury_published / results_archive | Y 0 · N 8 (each) |
| award_rate_pct | < 15% 0 · < 30% 6 · < 50% 14 · ≥ 50% 22 · unpublished 6 |
| flags | 4 each, capped at 12 |

Unknown values cost a fixed penalty (organiser 10, entry 5, fee 5, jury 4, archive 4). Changing a weight is a new manual version (principle I8).

### Tier grid and gates

| | P-High (≥ 55) | P-Mid (≥ 30) | P-Low |
| --- | --- | --- | --- |
| **C-High** | S | A | A- |
| **C-Mid** | B+ | B | B- |
| **C-Low** | C | C- | D |

Gates after the grid: A1 federation recognition floors the tier at A; a private or opaque organiser with award rate above 50% and no results archive is capped at C.

### Invariance protocol

| Setting | Value |
| --- | --- |
| Probe set | 20 competitions, seed 20260915 |
| Evidence pack | ≤ 6 pages, HTML stripped, 5,000 characters per page, frozen |
| Judges | R1, R2: Claude Opus 5 and Sonnet 5; R3: Gemini 3.7 Flash, Claude Sonnet 5, GLM-5.3-Flash |
| Output | JSON only, null when not quotable, no web access |
| Thresholds (fixed before R1) | Fleiss κ ≥ 0.7 per field; tier within one step ≥ 90% per judge pair |
| Added with v1.2, after R2 | 100% raw agreement when κ is undefined (every judge gives the same code) |
| Intervals | cluster bootstrap over records, 5,000 draws, seed 20260915 |

Design notes and how to extend the study: [`SUPPLEMENT.md`](SUPPLEMENT.md).

</details>

<details>
<summary><h2>Ethics and Intended Use</h2></summary>

- Records describe public sources as read on the `accessed` date, not the organiser today. Source lists are stored at record level; complete per-signal quotation coverage and semantic accuracy have not been audited. The collector's model and prompt are not pinned, and the collection run was not repeated. Freezing the scorer does not make LLM coding deterministic.
- A tier is a reading of published signals against a frozen rule. It is not a legal finding, not a statement about the quality of a competition's problems, and not advice to enter or avoid one. Flags name observed behaviour; they do not assert a violation.
- The instrument rates competitions and organisers as legal entities. It is not built or validated for ranking individual people.
- Corrections follow the collection rule (`SUPPLEMENT.md` §8): one URL and one quote per changed field, as `data/patch-<topic>.json` through an issue or pull request.
- `case-studies/amsio/` is a worked example of property D3 (not cited in the paper): the evidence changed within one day, the procedure did not.

</details>

## Repository Layout

```text
var/
├── .github/workflows/ci.yml            # CI: ruff + pytest on Python 3.10 / 3.11 / 3.12
├── .gitattributes                      # LF everywhere, so released files hash the same on every OS
├── .gitignore                          # Excludes caches, .env, figures/, local case-study captures
├── .env.example                        # Template for NINE_ROUTER_BASE / NINE_ROUTER_KEY (judge re-runs only)
├── assets/
│   └── pipeline.svg                    # Illustrative pipeline figure for this README (not a paper figure)
├── case-studies/amsio/                 # D3 worked example: site and page captures (public-site evidence only)
├── data/
│   ├── README.md                       # What each input file is and which module reads it
│   ├── shard-1..6.json                 # Collected records, one object per competition
│   ├── patch-*.json                    # {id: {field: value}} follow-up patches, applied after merging
│   ├── schema-v1.json                  # Record schema
│   ├── probe-set-20.json               # 20 calibration competitions
│   ├── probe-set-20-truth.json         # Their pipeline tiers
│   ├── probe-evidence/                 # Frozen evidence pack per calibration competition
│   ├── probe-round1..3/                # Per round: instruction, raw judge outputs, summary
│   ├── probe-judge-instruction.txt     # Round-3 judge instruction (manual v1.2)
│   └── probe-<judge>.json              # Round-3 judge outputs
├── manual/
│   ├── coding-manual-v1.2.md           # Coding manual M, Vietnamese, authoritative
│   └── coding-manual-v1.2-en.md        # English translation of sections 0 to 5 and 7
├── output/                             # Released files, rebuilt byte for byte by the pipeline
│   ├── var-scored.json                 # 193 scored records: sources, anchors, signals, flags, risk, tier
│   ├── validation-summary.json         # Anchor recovery (Table III)
│   ├── invariance-summary.json         # Round-3 agreement (Table IV)
│   ├── excluded-out-of-scope.txt       # Ids dropped by the scope rule
│   └── validation-errors.txt           # Two cross-shard duplicate ids, first copy kept
├── results/
│   └── provenance/
│       ├── PROVENANCE.md               # Paper number -> file and key
│       └── aggregates.json             # Paper values, checked by tests/test_paper_numbers.py
├── src/var_rating/                     # All entrypoints are `python -m var_rating.<name>`
│   ├── paths.py                        # Repo paths; VAR_ROOT overrides the root (used by the tests)
│   ├── score.py                        # Merge shards -> validate -> score -> tier; WEIGHTS, POP, TIER frozen
│   ├── validate_anchors.py             # Held-out anchor AUCs -> output/validation-summary.json
│   ├── invariance.py                   # Fleiss kappa, tier agreement -> output/invariance-summary.json
│   ├── supplements.py                  # Supplements A to D, bootstrap intervals (seed 20260915)
│   ├── figures.py                      # Paper figures; asserts counts against Tables II and V
│   └── probe/
│       ├── build_packs.py              # Fetch and strip <= 6 pages per probe competition
│       ├── score_llm.py                # One LLM judge via an OpenAI-compatible gateway, resumable
│       └── merge_parts.py              # Merge per-record agent-judge outputs into probe-<judge>.json
├── supplements/                        # Generated supplements A (anchors), B (rounds), C (dataset), D (records)
├── tests/                              # Offline; no network or API key needed
│   ├── test_reproduction.py            # Rebuild all outputs in a temp dir, compare SHA-256; figure smoke
│   ├── test_paper_numbers.py           # Tables II to V and Fig. 1 against aggregates.json
│   └── test_scoring_rules.py           # AUC ties, Fleiss kappa, band edges, gates, Fig. 1 recomputed
├── CITATION.cff                        # Citation metadata
├── SUPPLEMENT.md                       # Design guide: what the data supports, how to extend
├── pyproject.toml                      # Package metadata, extras (figures, xlsx), ruff + pytest config
├── uv.lock                             # Locked dependency versions for `uv sync`
└── README.md
```

## Citation

If you find this work useful, please cite:

```bibtex
@inproceedings{kienho2026var,
  title     = {{VAR}: Testing Agent Invariance in Third-Party {AI} Assessment for Smart Cities},
  author    = {Kien Ho Trung and Phuong Anh Doan and Tran Xuan Huy and Dam Kim Ngan and Phan Ha Minh},
  booktitle = {RIVF 2026 - The 20th International Conference on Computing and Communication Technologies},
  year      = {2026},
}
```

## License

Code under `src/` and `tests/` is released under the MIT license. Data, outputs, supplements, the coding manual, the case study and documentation are released under CC BY 4.0. See [`LICENSE`](LICENSE) for the code and [`LICENSE-DATA`](LICENSE-DATA) for the data and text.
