# CURE Survey Dataset
Portal: https://dtl-ai.github.io/cure-survey-benchmark-data/ &middot; Data: https://github.com/DTL-AI/cure-survey-benchmark-data
DOI: https://doi.org/10.5281/zenodo.25313231 (concept DOI; always resolves to the latest version). This version v1.0.0: https://doi.org/10.5281/zenodo.25313232. Author: <a href="https://www.yuhanjiang.com/">Yuhan Jiang</a> (Morgan State University), website https://www.yuhanjiang.com/

Assembled 2026-12-16. Machine-readable comparison dataset for Course-Based Undergraduate Research
Experience (CURE) survey analysis: the national CURE benchmark (Lopatto & Jaworski, Grinnell College),
the closest civil-engineering comparator (Yan et al. 2026, Tennessee State University), and an institutional
Fall 2014 CURE report (Loyola University Maryland) together with the national 'All Students' column of that
same report (a pre-2015 national snapshot).

"CURE" here = **Course-Based Undergraduate Research Experience** — not the ML benchmarks that share the
acronym (CURE-Bench therapeutics, CURE VLM reasoning, CURE coder-RL).

## Contents and sources

1. `benchmark_2015-2018_all_students.csv` (380 rows) — national benchmark.
   Source: Lopatto, D., & Jaworski, L. (2018). *CURE Benchmarks 2015–2018.* Grinnell College SURE surveys.
   https://sure.sites.grinnell.edu/wp-content/uploads/2020/05/CURE-Benchmark-Statistics-2015-2018.pdf
   N = 18,062 matched pre/post CURE surveys, Jan 1 2015 – May 13 2018. The source site states readers
   are free to use the statistics for comparison with their own data; raw microdata is not public
   (centralized collection ended after AY 2017–18; contact David Lopatto, lopatto@grinnell.edu).
2. `yan2026_tsu_civil_engineering_tables.csv` (294 rows) — civil-engineering comparator.
   Source: Yan, J., Yang, L., Xiong, K., Liu, S., & Li, L. (2026). "Exploring the Impact of
   Course-Based Research Experiences on Student Engagement in STEM at HBCUs." *Journal of Civil
   Engineering Education* (ASCE) 152(4): 04026015. DOI 10.1061/JCEECD.EIENG-2407.
   Tennessee State University, five civil/architectural engineering courses (ENGR 1021, CVEN 3140
   fall 2023; CVEN 3100, CVEN 3130, ARCE 4150 spring 2024); pre-course N=159, post-course N=81;
   independent-samples t-tests on UNMATCHED cohorts. Raw data: available from the corresponding author
   (Jing Yan, jyan@tnstate.edu) upon reasonable request. The publisher's PDF is © ASCE and is NOT
   redistributed here — cite via DOI.
3. Survey instruments (pre-course, post-course, annotated, instructor form) are public under
   CC BY-NC-SA 4.0 (© 2005–18 Grinnell College) at https://sure.sites.grinnell.edu/cure-survey/ and are
   not bundled here; fetch from the source if needed.

3. `loyola_md_bl322_fall2014.csv` (149 rows) - institutional table, Loyola University Maryland BL 322.
   Source: Lopatto, D., & Jaworski, L. Fall 2014 CURE report (QubeShub collection 16350), 'Your Students'
   columns. N = 22 pre / 21 post, unmatched; biology CURE, lower-division course.
4. `cure_national_2014_15.csv` (119 rows) - national snapshot of the same report ('All Students' columns),
   collection window Jun 1 2014 - Jan 6 2015; N = 5,057 pre / 4,962 post (per-item N varies, so row-level
   n is blank), unmatched. Provides a pre-2015
   national comparator against the 2015-2018 benchmark.
5. `morgan_fall2026_ce.csv` (94 rows) - institutional administration, Morgan State University CEGR 106
   (civil engineering service-learning CURE), Fall 2026; N = 38 pre / 32 post, unmatched cohorts with 15
   linkable matched pairs; course elements administered post-only. Collected by the course instructor
   under IRB exemption #26/05-0149; aggregates published, individual-level responses withheld (the
   pre/post linking key is a natural-language quasi-identifier at this class size, and consent promised
   aggregate reporting). Contact the curator for access.
## Column dictionary (shared schema)
5. `mcc_protein_cure.csv` (98 rows) - multi-institution biology CURE pool, Malate dehydrogenase CUREs
   Community (Eddy et al. 2023, PLOS ONE 18(3):e0282170); source data LDbase DOI
   10.33009/ldbase.1667941609.e3ab (ODC-By), 1,136 students across 19 institutions; treatment (CURE)
   rows only (N = 675). Attitudes and overall-evaluation blocks are excluded because the source
   instrument collected some of those items on 7-point scales; course elements, learning gains and
   reasons share the standard scales and are directly comparable.
6. `allegheny_fsbio201.csv` (68 rows) - institutional post-course means, Allegheny College FSBio 201
   (Thu et al. 2021, Integrative and Comparative Biology 61(3):944-956, CC BY), Supplement 2;
   N = 210, Spring 2014-Spring 2017; course elements (gain scale), learning gains, attitudes about science.
7. `allegheny_national_2014_2017.csv` (68 rows) - the same supplement's 'All Students' national column
   (N = 41,659, includes the Allegheny cohort), a second national window (Spring 2014-Spring 2017)
   alongside the 2015-2018 benchmark.

Both CSVs share one long/tidy schema — `source, section, item, item_key, measure, value, n, note` —
one row per measurement, so measure names are data instead of positional codes. Side-by-side comparison is
then a filter/join: match on `section` + `item_key`, pivot on `measure`, split on `source`.

- `source`: `benchmark` (national, all disciplines) | `yan_2026_tsu` (civil/architectural engineering).
- `section`: instrument block — shared: `attitudes` (22), `course_elements` (25), `learning_gains` (21),
  `overall` (4), `stem_intent` (5), `reasons` (10); source-only: benchmark `demographics_*`,
  `declared_major_*`, `postgrad_plans_*`; Yan `degree_aspirations`.
- `item`: the source's own wording for that item — wording differences stay visible per row.
- `item_key`: canonical key for the six shared instrument blocks (wording variants across the two
  administrations map here); empty for source-only blocks.
- `measure` (benchmark): `pre_mean`/`post_mean` (attitudes; SDs not published by source);
  `pre_experience_mean/_sd`, `post_gain_mean/_sd` (course_elements — pre is experience, post is gain);
  `cure_mean/_sd`, `sure_mean/_sd` (learning_gains — CURE-vs-SURE cohorts, NOT two time points);
  `post_mean`/`post_sd` (overall); `count_not_important`/`count_moderate`/`count_very_important` + `n`
  (reasons, 1–3 scale); `pre_count`/`post_count`, `pre_percent`/`post_percent` (stem_intent);
  `count`/`percent` (demographics-type blocks).
- `measure` (Yan): `post_mean`/`post_sd` (T1–T4, post-course only in the source);
  `pre_percent`/`post_percent` (T5/T6); `pre_mean`/`pre_sd`/`post_mean`/`post_sd`/`t`/`p`/`d`
  (attitudes, unmatched-cohort tests, n pre=159 / post=81). Paper Tables 8–9 are valence-grouped views
  of the attitudes block and are not re-listed.
- `n`: per-row N where the source publishes it; `note`: per-row caveats.

## Verification

- Compiled 2026-12-16 and cross-verified cell-by-cell between two independent extractions of the source
  PDFs (linear text layer and pdfminer layout-coordinate rebuild): all overlapping blocks agree on every
  numeric cell — Yan 92/92; benchmark attitudes 22/22, course elements 25/25, learning gains 21/21,
  overall 4/4, reasons 10/10, post-grad plans 8/8, STEM intent 5/5. Only column-order and label-wording
  differences exist between the two extractions.
- The cross-check caught two transcription errors, fixed in this release: (1) learning-gains item
  "Understanding how scientists work on real problems" CURE SD is 1.00 (not 1.01); (2) declared-major
  counts are post-course under n=17,778 while pre n=17,813 (83.5% Yes pre vs 87.4% post).

## Caveats for use

- Benchmark population is biology/chemistry-dominated intro courses; a required civil-engineering course
  differs — use Yan et al. (2026) as the closest civil-engineering comparator and the benchmark as general-STEM context.
- Yan's pre/post tests are unmatched cohort comparisons; a design with unique-sentence linking yields true
  matched pairs (a methodological advantage over the comparator).
- Benchmark `learning_gains` measures are `cure_*` vs `sure_*` cohorts, not two time points.
- Report within-course comparisons descriptively or with matched tests, mirroring how the source paper
  treats its post-only tables.

## Contributing

The dataset is designed to grow: any CURE-survey administration that uses the standard
instrument can be contributed as an additional `source`. One administration per pull
request.

1. Read [CONTRIBUTING.md](CONTRIBUTING.md): shared schema, canonical `item_key`
   vocabulary ([dictionary/items.json](dictionary/items.json)), ethics gate (aggregates
   only; IRB basis recorded; small cells suppressed), pull-request workflow.
2. Start from [templates/benchmark_filling_template.csv](templates/benchmark_filling_template.csv)
   (every canonical section/item_key/measure row with question wording and range hints);
   fill `value`/`n` or delete rows you did not collect; save as `data/<source>.csv` with
   `source` set to your slug; add `data/<source>.yaml` and `mapping/<source>_mapping.csv`
   from [templates/](templates/).
3. Add one entry for your administration to [dictionary/sources.json](dictionary/sources.json)
   so the portal renders its card and respondent total.
4. Validate locally: `python tools/validate_administration.py data/<source>.csv`; the same
   check runs on every pull request via GitHub Actions.
5. Open a pull request (or the "New administration" issue template first). Merged
   administrations enter the next tagged release; the Zenodo GitHub integration mints a
   new version; the portal page is regenerated by CI on every data push.

Keep `measure` names consistent with the column dictionary above so administrations
remain comparable by filter/join. Institution-specific instrument blocks are out of scope
for the shared schema - keep them in your own repository/DOI (see CONTRIBUTING.md).

## Reuse

Derived aggregate numbers carry no copyright of their own; this pack is released under
CC-BY 4.0 (see LICENSE); attribution to the sources above is requested. Recommended citation: Jiang, Y. (2026), CURE Survey Dataset, https://doi.org/10.5281/zenodo.25313231. The Grinnell survey instruments remain CC BY-NC-SA 4.0. The ASCE paper is not redistributed.
