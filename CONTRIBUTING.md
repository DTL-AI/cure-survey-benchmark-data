# Contributing an administration to the CURE Survey Dataset

The dataset grows one **administration** at a time: a single course (or course
sequence), one term, one institution, instrumented with the CURE survey. Your
administration joins the comparison the moment it is merged and released, and the
public portal recomputes every chart and statistic from the merged CSVs
automatically — no hand-entered numbers anywhere.

## What a contribution is

Three files under `data/`, plus one mapping file:

1. `data/<source>.csv` — the administration in the shared long schema:
   `source, section, item, item_key, measure, value, n, note`
   (`templates/benchmark_filling_template.csv` carries every canonical row with wording and range hints.)
2. `data/<source>.yaml` — administration metadata
   (`templates/administration_metadata.yaml`; keys are validated).
3. `mapping/<source>_mapping.csv` — your survey wording mapped to canonical
   `item_key`s (`templates/mapping_template.csv`).

Start from `templates/benchmark_filling_template.csv`: every canonical
(section, item_key, measure) combination observed in the published sources (524 rows),
pre-filled with the question wording and a value-range hint. Fill `value` and `n`, or
delete rows you did not collect (derived statistics such as per-item t/d/p may be left
out); save the result as `data/<source>.csv` with `source` set to your slug.

`<source>` is a lowercase slug (`msu_fall26`, `tsu_spring27`, …) and must equal
the `source` column value in the CSV.

## Scope: what belongs in the shared schema

The shared schema carries the **standard CURE instrument blocks**: attitudes
(22 items), reasons for taking the course, course-element experience, learning
benefits/gains, overall assessment, STEM major intention, degree aspirations,
and the pre-course demographics sections. The canonical section and item_key
vocabulary lives in `dictionary/items.json`; the validator enforces it.

Institution-specific or newly developed instrument blocks (custom tool-confidence
scales, course-local items) are **not** part of the shared schema. Keep them in
your own repository with their own DOI and link them from your administration
metadata — mixing them into the shared vocabulary would break cross-institution
comparability, which is the dataset's entire purpose. If you believe a block
should become canonical, open an issue proposing it with the instrument text and
your IRB/exemption basis.

## Ethics gate (required before submitting)

- Your release of **aggregate** results must be covered by your IRB exemption or
  approval; record the basis in `irb_status` in the metadata file.
- **No individual-level data ever enters this repository.** Contribute aggregates
  only (means, SDs, counts, percents) with the respondent count `n` per row.
- Apply your own small-cell rule before submitting: cells with `n < 5` should be
  suppressed or generalized (the validator rejects nothing here by policy alone —
  the curator enforces it at review).
- No participant identifiers, free-text verbatim responses, or e-mail addresses
  in any column; the validator rejects identifier-like text automatically.

## How to contribute

1. Fork the repository and create a branch.
2. Add your three files under `data/` and your mapping under `mapping/`.
3. Run the validator locally: `python tools/validate_administration.py data/<source>.csv`
   (requires PyYAML). The same check runs on every pull request via GitHub Actions.
4. Open a pull request. The curator reviews schema conformance, mapping sanity,
   and the ethics attestation, then merges.
5. Add one entry for your administration to `dictionary/sources.json` (source slug, label,
   description, respondent count) so the portal can render its card and respondent total.
6. Merged administrations enter the next tagged release; the Zenodo GitHub
   integration mints a new version and the concept DOI always resolves to the
   latest. The portal page recomputes from the merged CSVs on deploy.

## Credit and license

Contributions are licensed **CC BY 4.0**; you retain copyright in your aggregate
tables. Merged contributors are listed in `README.md` with the affiliation and
ORCID iD they choose to provide. Multi-administration analyses that use three or
more contributed administrations will invite the contributing institutions to
co-authorship; the curator role and citation metadata are recorded in
`CITATION.cff`.

## Vocabulary notes

- `measure` names the semantics of `value` per section (e.g. `pre_mean`,
  `post_gain_mean`, `count_very_important`). The allowed set per section is in
  `tools/validate_administration.py` and mirrored in `dictionary/items.json`.
- Keep `item` as your survey wording verbatim; alignment lives in `item_key`,
  never in the prose.
- If your instrument numbers items differently from the canonical order, the
  mapping file records your numbering so reviewers can audit alignment.