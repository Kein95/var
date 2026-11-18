# Case study: AMSIO International (amsio.org)

Public-site evidence collected on 2026-09-20, following the [VAR coding manual v1.2](../../manual/coding-manual-v1.2.md). This case illustrates evidence availability and temporal drift (D3). It is not a formal rating of the organiser.

**[V]** Verified observation · **[U]** Unresolved from available evidence.

## 1. Evidence relevant to VAR

| Field | Observation | Evidence |
|---|---|---|
| S1 Organiser identity | [U] The captured pages do not establish the legal entity responsible for the competition. | [About footer](screenshots/02-about-3.png) |
| S2 Entry mode | [V] `/registration` displayed a 404 error. [U] Entry conditions remain unresolved. | [Registration](screenshots/10-registration.png) |
| S5 Jury disclosure | [V] Six named reviewers appeared on the homepage. [U] Their membership in an examination or jury committee was not established. | [Homepage text](screenshots/22-org-home-text-0308Z.txt) |
| S6 Results archive | [V] The navigation link to `/results` displayed a 404 error. [U] No multi-year results archive was verified. | [Results](screenshots/11-results.png) |
| P1 Countries participating | [V] The organiser claims “20+ countries”. [U] Actual participation in the latest edition remains unverified. | [Homepage](screenshots/01-home-1.png) |
| P3 Verified operating years | [V] The About timeline begins in 2018. [U] The number of years with archived results was not established. | [Timeline](screenshots/02-about-1.png) |
| P5 Vietnam participation | [V] A dedicated Vietnam page announces rounds in December 2026 and March 2027. | [Vietnam schedule](screenshots/04-country-vietnam.png) |

Missing evidence is not treated as proof of misconduct. No additional flags are inferred solely from inaccessible pages.

### Selected captures

**P1 · Countries participating**

![AMSIO homepage claiming students from 20+ countries](screenshots/01-home-1.png)

**P3 · Organiser’s timeline**

![The About page’s “Our Journey” timeline beginning in 2018](screenshots/02-about-1.png)

**P5 · Vietnam schedule**

![AMSIO Vietnam announcing a state qualifier in December 2026 and national finals in March 2027](screenshots/04-country-vietnam.png)

## 2. Evidence drift (D3)

Two observations of the same homepage on 2026-09-20:

| Time (UTC) | Observation |
|---|---|
| 03:02–03:08 | [V] The [“Expert Reviews & Assessments” section](screenshots/01-home-full.png) displayed six named reviewers with affiliations and endorsement quotes. |
| 09:57–10:05 | [V] The section was no longer present in the homepage HTML on re-fetch. |

[U] The reason for removal is unknown. These observations establish a change in publicly available evidence, not necessarily a change in the coded S5 value.

This illustrates why VAR uses frozen, timestamped evidence packs rather than relying on repeated live retrieval.

## 3. Reproducibility

Captures are available in [`screenshots/`](screenshots/). Full-page screenshots were assembled using headless Chromium at a 1440 × 1080 viewport and [`stitch.py`](screenshots/stitch.py).

Reviewer identities, affiliations, photographs and endorsement quotes are redacted in the public mirror.
