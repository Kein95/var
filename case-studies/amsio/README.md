# Case study: AMSIO International public footprint (amsio.org)

Collected 2026-09-20. Objective evidence review of a public-facing organisation from public
evidence. Every claim is tagged:

- **[V] VERIFIED** — captured directly (screenshot, extracted page text, or live HTTP check).
- **[I] INFERENCE** — a reasonable reading of verified facts, stated as such.
- **[U] UNCLEAR** — cannot be resolved from public evidence; recorded, not resolved.

No identity claims are made about any natural person.

Evidence: `screenshots/` — full-page captures and extracted page text from amsio.org and its
public pages (index in section 5).

## 0. Visual evidence (embedded)

Key captures, embedded so this file reads standalone on GitHub. Every image is an unedited
capture from 2026-09-20 except where a crop is labelled; full-resolution originals are in
`screenshots/`.

**Home, amsio.org — full page (6382 px stitched).** Hero claims "20+ countries", "27 Level
Divisions", Global Round San Francisco 2027.

![amsio.org home, full page](screenshots/org-home-full.png)

**The 27 vs 29 contradiction, one screen apart** — crop of the stats band from the capture above:
the hero says 27, the counters render 29, and the Four Pillars breakdown sums to 27
(section 1).

![stats band showing 29 Level Divisions](screenshots/org-home-stats-band.png)

**`/countries` map with Vietnam pin, and the dedicated `/countries/vietnam` page** (Dec 2026 /
Mar 2027 rounds).

![countries map](screenshots/org-countries-full.png)

![vietnam page](screenshots/org-vietnam-full.png)

**Facebook**: AMSIO Viet Nam — 10 followers, category "Just for fun" (section 2).

![facebook vietnam](screenshots/15-fb-vietnam.png)

**Expert Reviews panel present then gone the same day** — the home page named six reviewers at
03:08 UTC and no longer served the section by 09:57 UTC (section 7).

---

## 1. Website amsio.org — state on 2026-09-20

**Identity and claims.** The home hero presents AMSIO as an olympiad union "20+ countries",
"4 Subject Groups, 27 Level Divisions", Global Round San Francisco 2027 [V, 01-home-1/2/3.png].
The About page runs an "Our Journey" timeline starting 2018, and the footer lists offices in
Boston, London and Warsaw with "© 2018–2026" [V, 02-about-1/2/3.png]. The partner block names
ABC as "ACADEMIC SPONSORSHIP PARTNER" and Polaris Global Academy as
"ASSESSMENT UNIT" [V, 01-home-3.png].

**Internal inconsistency in its own numbers.** The home page states two different counts of level
divisions on the same page: the hero says "4 Subject Groups, 27 Level Divisions", while the stats
band directly below renders animated counters "20+ Countries · 4 Subject Groups · 500+ Partner
Schools · **29** Level Divisions · 50,000+ Participants · 4 Global Round Host Cities" [V,
`org-home-full.png`, `org-home-stats-band.png`]. The "One global standard" subtitle also says 27.
The Four Pillars breakdown on the same page sums to 27, not 29: Math 12 + Science 6 + English 6 +
fourth pillar 3 [V]. So 27 is what the page's own structure supports and
29 is the number its own counter displays; both figures appear simultaneously [U which one, if
either, reflects reality]. Minor related defect: the Press & Media page title repeats the brand —
"Press & Media — AMSIO International | AMSIO International" [V, `org-press-full.png`].

**Broken navigation.** Footer links `/terms` and `/privacy` both return ERROR 404 [V,
08-terms.png, 09-privacy.png]; the top-nav "Results" link returns 404 [V, 11-results.png];
`/registration` returns 404 [V, 10-registration.png].

**Recruitment funnel.** `/countries` renders a world map with ~11 country pins including Vietnam
[V, 03-countries.png] and the section "Your Country Not Listed? We're actively expanding. Become a
National Partner" [V, 03-countries-2.png].

**Vietnam page (new since 2026-09-12).** `/countries/vietnam` now exists: "AMSIO Vietnam",
contact info@amsio.org, Round 1 State Qualifier December 2026 "held at partner schools across
Vietnam", Round 2 National Finals March 2027, Mathematics 12 divisions, Science 6 divisions
[V, 04-country-vietnam.png]. On the earlier dossier date (2026-09-12) Vietnam was absent from the
site [U — prior local dossier, not re-verified today].

**Other pages.** Press & Media lists only info@amsio.org as contact [V, 05-press.png]. The news
grid hero uses a stock image containing visible Chinese text "27世纪庆典，即1-20,2016" [V,
06-news.png]. The Global Round page announces "Host Cities 2027–2030" [V, 07-grand-finals.png].

**Portal.** `/cms/login` redirects to a public portal sign-in ("Sign In to Your Portal",
Student/School/Partner tabs) stating credentials are "secured by Supabase Auth" and repeating
"20+ COUNTRIES • 500+ SCHOOLS • 50K+ STUDENTS" [V, 16-cms-login.png]. The 500+/50K+ figures are
not supported anywhere else on the site [U].

## 2. Facebook presence

- **AMSIO International** (`facebook.com/AMSIOInternational`): 6.1K followers • 1 following; intro
  "…uniting students from **12+ countries**…"; category "Page · Education"; address 361 Newbury
  Street, 5th Floor #5192, Boston MA; website amsio.org; latest post 6h before capture: "AMSIO –
  CONNECTING NATIONAL PARTNERS WORLDWIDE…" [V, 14-fb-amsio-international-2.png].
- **AMSIO Viet Nam** (page id 61589054078584): 10 followers • 3 following; category "Page ·
  Education · **Just for fun**"; "Not yet rated (0 reviews)"; intro in Vietnamese: "Kỳ thi Olympic
  Toán, Khoa học và Ngôn ngữ của Liên minh Toàn cầu (AMSIO)."; latest post 1d before capture, in
  Vietnamese [V, 15-fb-vietnam.png]. [I] A 10-follower page categorised "Just for fun" is an
  atypical profile for an official national chapter; whether it is operated by AMSIO International
  is not determinable from the page itself [U].

## 3. Cross-source contradiction chain

Three mutually inconsistent counts of member countries, all public on the same day [V]:

| Source | Claim |
|---|---|
| amsio.org hero + portal login | "20+ countries" (+ "500+ schools", "50K+ students") |
| Facebook AMSIO International intro | "12+ countries" |
| Live `/countries` map | ~11 pins |

Founding timeline [V where noted]: footer "© 2018–2026" and About timeline starting 2018
[02-about-*.png]; prior local dossier records domain creation 2026-05-20 [U — not re-verified
today]. [I] The 2018 start predates every verifiable artefact found (domain, social pages); no
public evidence supports it.

A second contradiction is internal to the site itself: 27 vs 29 level divisions on the same home
page (section 1).

Single contact channel [V]: the website's press page and the Vietnam country page both resolve to
the same generic `info@amsio.org`.

## 4. Changes vs the 2026-09-12 local dossier

- NEW: `/countries/vietnam` exists with Dec 2026 / Mar 2027 rounds; Vietnam appears on the map [V].
- UNCHANGED: `/terms`, `/privacy`, `/results`, `/registration` still 404 [V].
- CHANGED BEHAVIOUR: `/cms/login` now redirects to a public portal sign-in rather than exposing a
  distinct CMS login page [V].
- NEW: Global Round page announces "Host Cities 2027–2030" [V].

## 5. Screenshot index (`screenshots/`; key images embedded in section 0)

| File | Content |
|---|---|
| `01-home-1/2/3.png` | Home, three viewport segments |
| `02-about-1/2/3.png` | About, timeline start/middle/footer |
| `03-countries.png`, `03-countries-2.png` | Countries map with Vietnam pin; "Become a National Partner" section |
| `04-country-vietnam.png` | `/countries/vietnam` — AMSIO Vietnam, Dec 2026 / Mar 2027 rounds |
| `05-press.png` | Press & Media, single info@amsio.org contact |
| `06-news.png` | News grid; hero stock image with Chinese text and 2016 date |
| `07-grand-finals.png` | Global Round; Host Cities 2027–2030 |
| `08-terms.png`, `09-privacy.png` | Footer-linked legal pages returning 404 |
| `10-registration.png`, `11-results.png` | 404 pages (results link is in the top nav) |
| `14-fb-amsio-international.png`, `-2.png` | Login wall; page after modal close: 6.1K followers, Boston address |
| `15-fb-vietnam.png` | AMSIO Viet Nam: 10 followers, "Just for fun" category |
| `16-cms-login.png` | `/cms/login` → public portal sign-in, Supabase Auth note, 20+/500+/50K+ claims |
| `org-home-full.png` … `org-press-full.png` | amsio.org stitched full-page captures (1440 px wide): home 6382, countries 2145, vietnam 1766, about 6063, news 5292, grand-finals 2833, press 5700 |
| `org-home-stats-band.png` | Crop of the home stats band: counters render 29 Level Divisions under a 27 hero (section 1) |
| `22-org-home-text-0308Z.txt` | amsio.org home extracted text, 03:08 UTC, last capture with the Expert Reviews section (section 7) |
| `stitch.py` | Frame assembler used for every `-full.png` above (section 6) |
| `v6` to `v16-home-full.png`, `02-` to `07-*-full.png` | Intermediate stitched captures from the same day's sessions, superseded by the `org-` captures above; held locally with `tmp/` (per-frame files, QC strips) and not mirrored |

## 6. Reproduce

Live URLs to re-check: `amsio.org`. Screenshot method
for all stitched captures: headless Chromium, 1440×1080 viewport,
scroll-and-shoot at 1080 px steps, frames assembled with `screenshots/stitch.py`; per-frame
stylesheets disable smooth scrolling and scrollbars, and for the animated AMSIO pages also force
`opacity:1; transform:none` on elements styled with inline opacity so nothing is caught mid-fade.

Screenshots and page-text captures were taken with a headless browser on 2026-09-20; the live page
changes without notice, so re-capture to reproduce.

## 7. Expert Reviews section removed within hours of capture (2026-09-20, UTC)

| Time | Event | Evidence |
|---|---|---|
| 03:02 to 03:08 | amsio.org home renders "Expert Reviews & Assessments", six named reviewers each with an affiliation and endorsement quote (identities redacted in this mirror) | `22-org-home-text-0308Z.txt` (03:08), `01-home-full.png` (03:02, reviewer band pixelated) [V] |
| 09:57 to 10:05 | Live amsio.org: strings "Expert Reviews", "Assessments" and "Voices of Students" absent from the home HTML, while all six reviewer photo URLs under `/images/experts/` still return HTTP 200 | live re-fetch 09:57–10:05 [V] |

Between the 03:08 capture and the 09:57 re-fetch the panel disappears from the live home page on
the same day. [U] Whether the removal responds to any external review cannot be determined from
public evidence; no causal claim is made. [I] The underlying data is not gone — the six reviewer
photos still return HTTP 200 — so the section was hidden rather than purged, consistent with a
quick front-end edit rather than a content decision recorded anywhere public.

For the record, the 03:08 home capture names six reviewers with role lines and endorsement quotes;
the roles given are a head of school, a mathematics PhD, a science educator, a retired English
department chair, a computer-science educator and a head of curriculum [V]. Reviewer names,
affiliations, endorsement quotes and photos are redacted from the mirrored evidence: the text
capture `22-org-home-text-0308Z.txt` is masked to `[reviewer name redacted]` /
`[affiliation redacted]` / `[endorsement quote redacted]`, and the reviewer band in
`01-home-full.png` is pixelated. Whether any of these people agreed to the quotes attributed to
them is [U]; the `jury_published` signal is demonstrable without their identities. Polaris Global
Academy is also the "ASSESSMENT UNIT" partner in the home partner block (section 1).

VAR reading: `jury_published` for this organiser moves from "named panel, credentials not
independently verifiable" to "absent" between two captures on the same day. This is the evidence
drift that a frozen, timestamped evidence pack exists to control; a rating re-run on the live page
later the same day would code a different record from the same organiser.
