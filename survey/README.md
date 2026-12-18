# Online survey instruments (pre / post CURE)

Static web app that collects the pre- and post-course CURE survey in a browser
and converts the responses into a publishable aggregate administration for this
repository. No server, no accounts, no third-party survey vendor: the form is
plain HTML, responses live only in the browser's local storage or in files the
respondent downloads, and only aggregates ever enter the repo.

The instrument itself belongs to Lopatto/Jaworski (Grinnell College), CC
BY-NC-SA 4.0. This app renders it; it does not relicense it.

## How it fits the pipeline

    spec (generated)  ->  survey app (pre / post)  ->  merged JSON  ->  administration CSV + YAML
    build_spec.py         survey/app/index.html        admin export     responses_to_administration.py
                                                                          |
                                                                          v
                                                            validate_administration.py -> PR

Item wording and item_keys in the app come from the published benchmark data
via `tools/build_spec.py`, so collected data joins the existing dataset with no
manual key mapping.

## Quick start

```bash
# 1. regenerate the spec from the canonical published wording (run after dict changes)
python3 survey/tools/build_spec.py > survey/spec/core_items.json

# 2. serve the survey folder (any static host works, incl. GitHub Pages)
python3 -m http.server 8000 --directory survey

# 3. share the course link
http://HOST:8000/app/?form=pre&course=example_course&term=Spring-2027&ext=example_course.json
http://HOST:8000/app/?form=post&course=example_course&term=Spring-2027&ext=example_course.json
```

Classroom administration (recommended, mirrors Yan et al.'s in-person advice
and avoids attrition): open the link once per device with `&kiosk=1` appended,
students pass the device through, each submission is recorded locally and the
screen returns to a blank thank-you. When the session ends, open

    .../app/?course=...&term=...&admin=1

to see the collected count and download the merged responses JSON. Keep that
file off GitHub; it contains the linking sentences.

Without kiosk mode (bring-your-own-device), respondents download their own
response file and send it to the instructor, who merges the JSON arrays by hand
or points the converter at the folder.

## From responses to a publishable administration

```bash
python3 survey/tools/responses_to_administration.py \
    --in survey_responses.json --source morgan_spring2027_ce \
    --term "Spring 2027" --institution "Morgan State University" \
    --discipline "civil engineering CURE" --course-level "freshman introductory course" \
    --contact you@morgan.edu --outdir data
python3 tools/validate_administration.py data/morgan_spring2027_ce.csv
```

Then register the source in `dictionary/sources.json` (append one entry), run
`python3 tools/build_portal.py`, and open a PR. The converter writes only
aggregates: item means, counts and percents, plus matched-pair *counts* in the
YAML. It never copies linking sentences or row-level answers into the repo.

## Course extensions

Copy `survey/spec/example_course.json`, set the course name, consent text and
the STEM-intent question (identical on pre and post forms), and add any
course-specific blocks. Bring an existing Google Form over with:

```bash
python3 survey/tools/forms_to_spec.py post_form_export.csv --out survey/spec/my_course.json
```

It maps columns onto canonical item_keys by similarity; anything unmatched is
emitted under `custom_items` with `needs_review: true` for you to assign scales
to. Custom scale labels live in the extension's own `scales` object.

## Rules

- **Never commit raw responses.** The unique-sentence linking key is a
  natural-language quasi-identifier at course sizes, and consent promised
  aggregate-only reporting (institutional exemption, 45 CFR 46.104(d) Category
  2). Row-level exports stay on the instructor's device.
- Matching pairs uses punctuation-insensitive normalization (the rule that
  reproduces the Fall-26 pair counts); the converter reports collision groups.
- Scales are emitted numerically by the app, so no word-label remapping is
  needed, but keep block anchors identical to the published administration you
  intend to compare against (see `data/morgan_fall2026_ce.yaml` scale_note).
- Custom course items are collected for course-level reporting only: the
  converter emits the standard CURE blocks, never the custom ones, into the
  publishable CSV (extend it explicitly if a custom block should be published).
- The app adds nothing to the network: zero analytics, zero external requests
  beyond the two spec files.

## Files

| path | role |
| --- | --- |
| `app/index.html` | the form app (pre, post, admin views) |
| `spec/core_items.json` | canonical blocks, generated, do not hand-edit |
| `spec/example_course.json` | extension template |
| `tools/build_spec.py` | benchmark CSV to spec generator |
| `tools/responses_to_administration.py` | responses to aggregate CSV + YAML |
| `tools/forms_to_spec.py` | Google Forms header to extension spec |
