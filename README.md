# CURESuite

**CURESuite** — the open ecosystem for Course-based Undergraduate Research Experiences: community-contributed benchmark survey data, CURE course designs, and instructional materials — openly licensed, citable by DOI, built in the open.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25313231.svg)](https://doi.org/10.5281/zenodo.25313231)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-lightgrey.svg)](LICENSE.md)
[![Validate submissions](https://github.com/DTL-AI/cures/actions/workflows/validate-submissions.yml/badge.svg)](https://github.com/DTL-AI/cures/actions/workflows/validate-submissions.yml)

Ecosystem home: <https://dtl-ai.github.io/cures/> ·
Dataset portal: <https://dtl-ai.github.io/cures/dataset/> ·
Concept DOI (always latest): <https://doi.org/10.5281/zenodo.25313231> ·
Latest release v1.0.0: <https://doi.org/10.5281/zenodo.25313232> ·
Author: <a href="https://www.yuhanjiang.com/">Yuhan Jiang</a> — Digital Intelligence Engineering Lab (DTL-AI), Morgan State University

A community-contributed comparison dataset for Course-Based Undergraduate Research
Experience (CURE) evaluation. Eight administrations and national snapshots of the
standard CURE survey instrument (Lopatto/Jaworski CURE surveys) — from the U.S. national
benchmark down to a single civil-engineering CURE at an HBCU — stored in **one tidy
schema**, so any two administrations are comparable by a filter and a join. The
[dataset portal](https://dtl-ai.github.io/cures/dataset/) regenerates from this
repository on every data push.

> **"CURE" here = Course-Based Undergraduate Research Experience** — not the ML
> benchmarks that share the acronym (CURE-Bench therapeutics, CURE VLM reasoning,
> CURE coder-RL).

## The ecosystem

CURESuite connects four layers, each citable and openly licensed:

1. **Survey instrument** — the standard CURE survey questionnaire (Grinnell College CURE surveys, © 2005–18 Grinnell College, CC BY-NC-SA 4.0): <https://sure.sites.grinnell.edu/cure-survey/> (linked, not redistributed).
2. **Survey dataset** (this repository) — eight administrations on one tidy schema: <https://doi.org/10.5281/zenodo.25313231>.
3. **Course design & instructional materials** — e.g., an introduction-to-civil-engineering CURE at an HBCU: <https://doi.org/10.5281/zenodo.25314714>.
4. **Contributions** — any administration using the standard instrument joins the benchmark by pull request; CI validates every file and regenerates the portal on each data push.

Front door: <https://dtl-ai.github.io/cures/> · Dataset portal: <https://dtl-ai.github.io/cures/dataset/>

## Quick start

```python
import pandas as pd
url = "https://raw.githubusercontent.com/DTL-AI/cures/main/data/"
bench = pd.read_csv(url + "benchmark_2015_2018_all_students.csv")
morgan  = pd.read_csv(url + "morgan_fall2026_ce.csv")

# course-elements post-course gains: HBCU civil-engineering CURE vs national benchmark
cmp = (bench[bench.section == "course_elements"].set_index("item_key")["value"].rename("national").to_frame()
       .join(morgan[morgan.section == "course_elements"].set_index("item_key")["value"].rename("this CURE")))
cmp.dropna().mean()   # 3.59 national  vs  3.55 Morgan civil engineering CURE
```

Every file is one CSV with columns `source, section, item, item_key, measure, value, n, note`
— one row per published number. The shared canonical items are joinable across files on
`section` + `item_key`.

## Contents

Eight administrations under [`data/`](data/); provenance and per-file notes below.

| File | Rows | N | What it is |
|---|---|---|---|
| [`benchmark_2015_2018_all_students.csv`](data/benchmark_2015_2018_all_students.csv) | 380 | 18,062 | National benchmark, all disciplines, Jan 2015–May 2018 (matched pre/post) |
| [`yan_2026_tsu_civil_engineering.csv`](data/yan_2026_tsu_civil_engineering.csv) | 294 | 159/81 | Civil/architectural engineering CUREs at an HBCU (Tennessee State), pre/post unmatched |
| [`loyola_md_bl322_fall2014.csv`](data/loyola_md_bl322_fall2014.csv) | 149 | 22/21 | Institutional biology CURE, Loyola University Maryland, Fall 2014 |
| [`cure_national_2014_15.csv`](data/cure_national_2014_15.csv) | 119 | 5,057/4,962 | National "All Students" snapshot, Jun 2014–Jan 2015 |
| [`mcc_protein_cure.csv`](data/mcc_protein_cure.csv) | 98 | 675 | Multi-institution biology CURE pool (19 institutions), Malate dehydrogenase CUREs |
| [`allegheny_fsbio201.csv`](data/allegheny_fsbio201.csv) | 68 | 210 | Institutional biology CURE, Allegheny College, post-course means, 2014–2017 |
| [`allegheny_national_2014_2017.csv`](data/allegheny_national_2014_2017.csv) | 68 | 41,659 | National snapshot, Spring 2014–Spring 2017 (second national window) |
| [`morgan_fall2026_ce.csv`](data/morgan_fall2026_ce.csv) | 94 | 38/32 | Civil engineering CURE, Morgan State University (HBCU), Fall 2026, 15 linkable matched pairs |

Each CSV has a sibling `.yaml` with the full provenance record (source, instrument,
collection window, IRB basis, scale notes, access conditions).

### Provenance

1. **National benchmark 2015–2018** — Lopatto, D., & Jaworski, L. (2018).
   *CURE Benchmarks 2015–2018.* Grinnell College CURE surveys
   ([PDF](https://sure.sites.grinnell.edu/wp-content/uploads/2020/05/CURE-Benchmark-Statistics-2015-2018.pdf)).
   The source site states readers are free to use the statistics for comparison with
   their own data; raw microdata is not public (centralized collection ended after
   AY 2017–18; contact David Lopatto, lopatto@grinnell.edu).
2. **Civil-engineering comparator** — Yan, J., Yang, L., Xiong, K., Liu, S., & Li, L.
   (2026). "Exploring the Impact of Course-Based Research Experiences on Student
   Engagement in STEM at HBCUs." *Journal of Civil Engineering Education* (ASCE)
   152(4): 04026015, [DOI 10.1061/JCEECD.EIENG-2407](https://doi.org/10.1061/JCEECD.EIENG-2407).
   Five civil/architectural engineering courses at Tennessee State University
   (ENGR 1021, CVEN 3140 fall 2023; CVEN 3100, CVEN 3130, ARCE 4150 spring 2024);
   independent-samples t-tests on unmatched cohorts. Raw data: corresponding author
   (Jing Yan, jyan@tnstate.edu) upon reasonable request. The publisher's PDF is © ASCE
   and is **not** redistributed here — cite via DOI.
3. **Loyola MD BL 322 + national 2014–15 snapshot** — Lopatto, D., & Jaworski, L.
   *Fall 2014 CURE report* (QubeShub collection 16350): the "Your Students" column
   (Loyola, biology CURE) and the "All Students" column (national, collection window
   Jun 1 2014 – Jan 6 2015; per-item N 4,807–5,057, so row-level `n` is blank).
4. **MCC protein CURE pool** — Eddy, S. L., et al. (2023). *PLOS ONE* 18(3):e0282170;
   source data LDbase [DOI 10.33009/ldbase.1667941609.e3ab](https://doi.org/10.33009/ldbase.1667941609.e3ab)
   (ODC-By), 1,136 students across 19 institutions; treatment (CURE) rows only (N = 675).
   Attitudes and overall-evaluation blocks are excluded because the source instrument
   collected some of those items on 7-point scales; course elements, learning gains and
   reasons share the standard scales and are directly comparable.
5. **Allegheny FSBio 201 + national 2014–2017 snapshot** — Thu, A., et al. (2021).
   *Integrative and Comparative Biology* 61(3):944–956 (CC BY), Supplement 2: the
   institution column (N = 210) and the "All Students" national column (N = 41,659,
   which includes the Allegheny cohort), Spring 2014–Spring 2017.
6. **Morgan State University civil engineering CURE** — institutional administration
   (freshman introductory course), Fall 2026; N = 38 pre / 32 post, unmatched cohorts
   with 15 linkable matched pairs; course elements administered post-only. Collected by
   the course instructor under IRB exemption #26/05-0149; aggregates published,
   individual-level responses withheld (the pre/post linking key is a natural-language
   quasi-identifier at this class size, and consent promised aggregate reporting).
   Contact the curator for access.

Survey instruments (pre-course, post-course, annotated, instructor form) are public
under CC BY-NC-SA 4.0 (© 2005–18 Grinnell College) at
<https://sure.sites.grinnell.edu/cure-survey/> and are not bundled here.

The instruments belong to a family developed by Lopatto and colleagues at Grinnell
College: the **Research on Learning and Education (ROLE) Survey** (general science
courses), the **Survey of Undergraduate Research Experiences (SURE)** (undergraduate
research students), the **Classroom Undergraduate Research Experience (CURE) survey**
(CURE courses), and the **Research on the Integrated Science Curriculum (RISC)**
longitudinal survey. This dataset is built on the CURE survey; `sure_*` measures and
"CURE-vs-SURE" labels in the benchmark files name the SURE cohort as published in the
source — they are distinct instruments, not naming drift, and are kept verbatim.

## Column dictionary (shared schema)

One row per measurement, so measure names are data instead of positional codes.
Side-by-side comparison is a filter/join: match on `section` + `item_key`, pivot on
`measure`, split on `source`.

- `source`: the administration slug (one of the eight files above; see
  [`dictionary/sources.json`](dictionary/sources.json)).
- `section`: instrument block — shared: `attitudes` (22), `course_elements` (25),
  `learning_gains` (21), `overall` (4), `stem_intent` (5), `reasons` (10);
  source-only: benchmark `demographics_*`, `declared_major_*`, `postgrad_plans_*`;
  Yan `degree_aspirations`.
- `item`: the source's own wording for that item — wording differences stay visible per row.
- `item_key`: canonical key for the shared instrument blocks (wording variants across
  administrations map here; canonical vocabulary in
  [`dictionary/items.json`](dictionary/items.json)); empty for source-only blocks.
- `measure`: the real name of the number in `value`. Common ones:
  `pre_mean`/`post_mean` (attitudes); `pre_experience_mean`/`post_gain_mean` (course
  elements — pre is experience, post is gain); `cure_mean`/`sure_mean` (benchmark
  learning gains — CURE cohort vs the Survey of Undergraduate Research Experiences
  (SURE) comparison cohort, **not** two time points);
  `post_mean`/`post_sd` (overall, Yan tables); `pre_percent`/`post_percent`,
  `pre_count`/`post_count` (stem intent); `count_*` (reasons, 1–3 scale);
  `t`/`p`/`d` (Yan unmatched-cohort tests). Each file's YAML lists its full measure set.
- `n`: per-row N where the source publishes it (blank otherwise — see the file YAML).
- `note`: per-row caveats (scale, construct, test type).

## Verification

- Compiled 2026-12-16/17 and cross-verified cell-by-cell between two independent
  extractions of the source PDFs (linear text layer and pdfminer layout-coordinate
  rebuild): all overlapping blocks agree on every numeric cell — Yan 92/92; benchmark
  attitudes 22/22, course elements 25/25, learning gains 21/21, overall 4/4, reasons
  10/10, post-grad plans 8/8, STEM intent 5/5.
- The Fall-2014 report values were spot-checked 16/16 against the published PDF; the
  Morgan Fall-2026 aggregates were verified against the tables of the associated
  i3CE 2027 paper (course elements 3.55, overall 4.03, learning gains 3.85, matched
  attitudes 3.05→3.48, paired t(14) = 2.01).
- The cross-check caught two transcription errors, fixed before release:
  (1) learning-gains item "Understanding how scientists work on real problems" CURE SD
  is 1.00 (not 1.01); (2) declared-major counts are post-course under n = 17,778 while
  pre n = 17,813 (83.5% Yes pre vs 87.4% post).
- Every file passes [`tools/validate_administration.py`](tools/validate_administration.py)
  on every push (GitHub Actions).

## Caveats for use

- Benchmark populations are biology/chemistry-dominated intro courses; a required
  civil-engineering course differs — use Yan et al. (2026) and Morgan (2026) as the
  closest civil-engineering comparators and the benchmark as general-STEM context.
- Yan's and Morgan's pre/post tests are unmatched-cohort comparisons (Morgan also
  reports a 15-pair matched analysis); benchmark `learning_gains` measures are
  `cure_*` vs `sure_*` cohorts, not two time points.
- Where a source publishes only post-course means, report within-course comparisons
  descriptively or with matched tests.

## Contributing

The dataset is designed to grow: any CURE-survey administration that uses the standard
instrument can be contributed as an additional `source`. One administration per pull
request.

1. Read [CONTRIBUTING.md](CONTRIBUTING.md): shared schema, canonical `item_key`
   vocabulary, ethics gate (aggregates only; IRB basis recorded; small cells
   suppressed), pull-request workflow.
2. Start from [`templates/benchmark_filling_template.csv`](templates/benchmark_filling_template.csv);
   fill `value`/`n` or delete rows you did not collect; save as `data/<source>.csv`
   with `source` set to your slug; add `data/<source>.yaml` (provenance) and
   `mapping/<source>_mapping.csv` from [templates/](templates/).
3. Add one entry for your administration to
   [`dictionary/sources.json`](dictionary/sources.json) so the portal renders its card.
4. Validate locally: `python tools/validate_administration.py data/<source>.csv`.
5. Open a pull request. Merged administrations enter the next tagged release; the
   Zenodo GitHub integration mints a new version; the dataset portal is regenerated by
   CI on every data push.

Institution-specific instrument blocks are out of scope for the shared schema — keep
them in your own repository/DOI (see CONTRIBUTING.md).

## Versions

| Version | Date | Contents | DOI |
|---|---|---|---|
| v1.0.0 | 2026-12-16 | Initial release: national benchmark + Yan comparator, shared schema | [10.5281/zenodo.25313232](https://doi.org/10.5281/zenodo.25313232) |
| main (unreleased) | 2026-12-18 | +6 administrations (Loyola, national 2014–15, MCC, Allegheny ×2, Morgan CE CURE); all files unified under `data/`; portal split into ecosystem home + dataset portal | next release (v1.1.0) |

This repository was created as `cure-survey-benchmark-data`; GitHub redirects the old
name to [`DTL-AI/cures`](https://github.com/DTL-AI/cures).

## Reuse & citation

Derived aggregate numbers carry no copyright of their own; the dataset is released
under CC-BY 4.0 (see [LICENSE](LICENSE.md)), with attribution to the sources above
requested. Course designs and instructional materials are CC BY-NC-SA 4.0; the Grinnell
survey instruments remain CC BY-NC-SA 4.0 (© Grinnell College); the ASCE paper is ©
ASCE and not redistributed.

Recommended citation: Jiang, Y. (2026). *CURE Survey Dataset* (v1.0.0) [Dataset].
Zenodo. <https://doi.org/10.5281/zenodo.25313231>. (The Zenodo record keeps the
descriptive title; CURESuite is the community brand.)

Part of [CURESuite](https://dtl-ai.github.io/cures/), Digital Intelligence Engineering
Lab (DTL-AI), Morgan State University.
