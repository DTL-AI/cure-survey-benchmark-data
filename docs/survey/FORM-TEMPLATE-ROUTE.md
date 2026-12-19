# Form-template route (Google Forms / Microsoft Forms)

The lowest-friction distribution path: build the instrument once as a form
template, share the template, and every adopting instructor duplicates it into
their own tenant. Raw responses then live in the adopter's own platform storage
(Google Forms response sheet, or an MS Forms/OneDrive workbook) — nobody else
ever sees individual rows, and the repo still receives only aggregates.

## Why this route works with the pipeline

- The form's wording, order, choice order and required flags should come from
  the generated spec (`docs/survey/spec/core_items.json`), not from hand
  typing, so a duplicated template matches the canonical instrument and the
  `survey-spec-drift.yml` gate.
- Exports come back as CSV (Google: Forms -> responses -> spreadsheet;
  MS: Forms -> "Open in Excel" -> download as CSV). One row per response,
  question texts as column headers.
- `survey/tools/forms_csv_to_responses.py` maps those headers onto canonical
  `item_key`s by similarity (both Google-style and MS-style headers), writes
  one schema-1 response JSON per row, and reports unmatched columns instead of
  dropping them silently.
- From there the existing chain is unchanged:
  `responses_to_administration.py --in <folder>` -> `validate_administration.py`
  -> PR into `data/`.

## Google Forms

1. Build the template: paste `survey/tools/build_form_appsscript.gs` into
   script.google.com, run `buildForm` with `buildForm.mode = "pre"`, then
   `"post"`. It creates both forms from the published spec URL and logs the
   edit URLs.
2. Share duplication: the file-id-namespace `/copy` links (see `LINKS.md`)
   produced the "Make a copy" prompt on 2026-12-18 in a signed-in session, but
   the mechanism depends on the file's sharing state and on account/tenant
   policy, and the `/e/`-namespace variants return Drive's "file does not
   exist". Adoption therefore has a guaranteed route: the adopter runs step 1
   in their OWN Apps Script project — same spec URL, same questions, same
   order, their own copy. Workspace admins can additionally submit to the
   organization's template gallery if desired.
3. Adopters run the builder in their own account, publish it, and collect.
   Their form starts with zero responses and is not connected to
   yours — that is the point.
4. End of term the adopter downloads the response CSV and runs the converter
   (above), or sends you the CSV and you run it.

Caveats: a duplicated form is a snapshot — if the canonical instrument changes,
adopters re-run the builder (the spec's `spec_version` and the form description
make the vintage visible). `/copy` links are a convenience whose behaviour
varies with sharing state and tenant policy; the builder never fails silently.

## Microsoft Forms

No public creation API, so the template is built by hand once per tenant:
use the same question list (pull it from the spec with
`python -c "import json;s=json.load(open('docs/survey/spec/core_items.json'));
[print(i['text']) for b in s['sections'].values() for i in b['items']]"`),
scale questions as 5-point rating, stem intent as a choice in benchmark order,
linking sentence as a required text question, anonymous responses. Tenant UIs
differ: some expose "Duplicate"/"Collaborate" on a shared form, some do not —
check yours; where duplication is unavailable, share a master copy as an editor
with an expiration date and ask adopters to click "Make a copy".
Export -> converter handles the headers ("Start of response"/"End of response"
plus question titles).

## After you run the builder (checklist)

1. Each run creates a NEW form ("CURE course survey (pre|post)"); delete
   superseded forms from Drive so old responder links stop working.
2. A new form is a DRAFT: open its Edit URL and publish it (Published options
   -> Accepting responses -> Save). Unpublished, the viewform link 404s for
   anonymous respondents.
3. "Copy responder link" from that dialog is the student-facing link.
4. Never edit wording inside a form; duplicate the template instead. The form
   description carries the spec version so vintage is visible.
5. The Next button only advances once the current page's required questions are
   answered — expected Forms behaviour; the asterisks mark required items.

## Privacy posture (unchanged)

- Individual rows live only in the adopter's own tenant storage.
- The linking sentence is a quasi-identifier: keep response storage private,
  retain per your IRB conditions.
- Only aggregates enter this repo, by PR, gated by `validate_administration.py`.