# Online instrument (v0) — collect pre/post CURE data in the browser

The survey instruments behind the [CURE Survey Dataset](../) exist as Word/PDF
materials. This v0 converts the shared rating core of the instrument into an
online form so any administration can collect individual pre/post responses
without leaving the repository stack.

## What v0 collects

Only the rating core every administration shares (1-5 scales):

- `attitudes` (22 items): pre and post
- `course_elements` (25 items): pre-experience and post
- `learning_gains` (21 items): post
- `overall` (4 items): post

Categorical sections (`stem_intent`, `declared_major_*`, `postgrad_plans_*`,
`reasons`, `demographics_*_pre`) are v1: they need per-item choice lists that
the tidy CSVs do not carry yet.

## How a response becomes data

1. Respondent answers at `docs/instrument/` (served at `/cures/instrument/`).
   Answers live in the browser only (localStorage); nothing is transmitted.
2. "Export responses CSV" downloads one CSV in the shared schema:
   `source, section, item, item_key, measure, value, n, note`.
3. An instructor aggregates: `python tools/aggregate_responses.py file.csv --out out/agg`
   (means per item_key/measure, n = respondent count).
4. Validate: `python tools/validate_administration.py out/agg/<source>.csv`
   (schema, registered source, de-identification gate).
5. Contribute by pull request; the dataset portal picks the administration up
   through the existing AUTO pipeline.

The optional "paired-link code" field lets one cohort link its own pre and post
responses; the code travels in the `note` column as `paired-link:<code>` and
never carries names or e-mails (the validator's gate rejects those anyway).

## Build

`python tools/build_instrument.py` regenerates `docs/instrument/instrument.json`
from `dictionary/items.json` (sections, item keys, measures) and the benchmark
CSV (item wording). Run it after any dictionary change; never edit the JSON
by hand.

## Status

Prototype on branch `feature/online-instrument`; merged to `main` only after
the end-to-end check (form → export → aggregate → validate) passes.