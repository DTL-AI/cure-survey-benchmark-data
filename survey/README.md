# Online survey instruments (pre / post CURE)

## The easy way to copy a form: the /copy link

Separate from generating a form with the builder (see below), an instructor
who is given the form can simply duplicate it: the file-id-namespace `/copy`
link produces Google's copy prompt in any signed-in session once the form file
is shared to anyone-viewer. The duplicate lands in the clicking account's
Drive, unconnected to the owner's and with zero responses — the two prompts
are identical apart from the form name:

- Pre `/copy`: https://docs.google.com/forms/d/1X-poEnvTFYNQOXPkDMXQtq4e2LjwxR_tQS7VoFgueZY/copy
- Post `/copy`: https://docs.google.com/forms/d/1nR4k_opGgQU8gyyRISXy6Rz_E2sP_3HRyWdvyiNw5zM/copy

![Copy prompt, pre form](../docs/survey/guides/copy-prompt-pre.png)
![Copy prompt, post form](../docs/survey/guides/copy-prompt-post.png)

If the prompt never appears for a visitor (sharing closed, or tenant policy),
that instructor uses the builder instead — the guaranteed route. The `/copy`
link is a convenience whose behaviour varies with sharing state and tenant
policy; the builder never fails silently.

Static web app that collects the pre- and post-course CURE survey in a browser
and converts the responses into a publishable aggregate administration for this
repository. No server, no accounts, no third-party survey vendor: the form is
plain HTML, responses live in the browser's local storage, optionally in a
private Google Sheet the instructor owns (Apps Script collector), or in files
the respondent downloads, and only aggregates ever enter the repo.

The instrument itself belongs to Lopatto/Jaworski (Grinnell College), CC
BY-NC-SA 4.0. This app renders it; it does not relicense it.

**Instructor quickstart (collect into your own Google Sheet, ~5 minutes):**
create a private Sheet, paste `survey/tools/collector_appsscript.gs` into
Extensions → Apps Script, Deploy → New deployment → Web app (execute as ME,
access ANYONE), then add the resulting `/exec` URL to your course link as
`&collect=<URL>` — every submission then appends one row to your Sheet, which
is your raw store and exports to Excel natively (File → Download → .xlsx);
end of term, download the Sheet as CSV and run
`responses_to_administration.py --gsheet` so only aggregates enter this repo.
Full steps and the privacy notes live in `docs/survey/GOOGLE-SHEET-SETUP.md`.

**Form-template route (for sharing the instrument with other instructors):**
build the pre/post forms once as Google Forms templates (`survey/tools/
build_form_appsscript.gs` generates both from the published spec); adopting
instructors either use the file-id-namespace `/copy` links (work when the
file's sharing is open; account- and tenant-dependent) or run the same builder
in their own Apps Script project (guaranteed), or rebuild the same question
list by hand in MS Forms;
adopters duplicate into their own tenant, export the response CSV, and map it
with `survey/tools/forms_csv_to_responses.py` — see
`docs/survey/FORM-TEMPLATE-ROUTE.md`.

## What you will see on the Google side (image guide)

In the order you will meet them: the editor first, then the two warnings that
clicking Run triggers, one after the other. Both warnings are expected, and both
concern **your own** unverified personal project — no third party is involved:

1. **The Apps Script editor itself.** Paste the repo file's contents into
   `Code.gs` here (Files sidebar left; Run/Debug and the function picker in the
   toolbar; Execution log button top right). The editor copy does NOT update
   from GitHub by itself — after any repo change, select all in the editor,
   paste the raw file
   (raw.githubusercontent.com/DTL-AI/cures/main/survey/tools/build_form_appsscript.gs),
   save:

   ![Apps Script editor layout](../docs/survey/guides/apps-script-editor-layout.png)

2. **Unverified-app warning — first warning, appears when you click Run.** The
   developer shown is your own address. If you initiated the flow, continue via
   the "Go to Untitled project (unsafe)" link — that project is yours:

   ![Google unverified-app warning screen](../docs/survey/guides/google-oauth-unverified-warning.png)

3. **OAuth consent with scopes — second warning.** Select all: the forms scope
   lets the builder create your pre/post forms, and the external-service scope
   covers the script's fetch of the published spec JSON:

   ![Google OAuth consent scopes screen](../docs/survey/guides/google-oauth-consent-scopes.png)

4. **The editor while running.** The mode lives on the last line of the file
   (`buildForm.mode = "pre";` — flip to `"post"` and run again); the Execution
   log pane shows started/completed plus the logger's Edit/View URLs:

   ![Apps Script mode switch and execution log](../docs/survey/guides/apps-script-mode-switch-execution-log.png)

After you allow, the script runs and the Apps Script logger prints an Edit and a
Share URL per form mode. Full setup and the privacy notes:
`docs/survey/GOOGLE-SHEET-SETUP.md`. The live responder links for the current
administration, their QR codes, and the adopter duplication instructions:
`docs/survey/LINKS.md`.

## How it fits the pipeline

    spec (generated)  ->  survey app (pre / post)  ->  merged JSON  ->  administration CSV + YAML
    build_spec.py         docs/survey/index.html      admin export     responses_to_administration.py
                                                                          |
                                                                          v
                                                            validate_administration.py -> PR

Item wording and item_keys in the app come from the published benchmark data
via `tools/build_spec.py`, so collected data joins the existing dataset with no
manual key mapping.

## Quick start

```bash
# 1. regenerate the spec from the canonical published wording (run after dict changes)
python3 survey/tools/build_spec.py > docs/survey/spec/core_items.json
```

Hosted (default): `https://dtl-ai.github.io/cures/survey/` (GitHub Pages, pushed
with main). **One link per course** — students pick Pre or Post on the landing
page, so one QR code on the slide covers the whole semester:

```
https://dtl-ai.github.io/cures/survey/?course=example_course&term=Spring-2027&ext=example_course.json
```

The explicit mode links still work (useful for separate pre/post QR codes):

```
https://dtl-ai.github.io/cures/survey/?form=pre&course=example_course&term=Spring-2027&ext=example_course.json
https://dtl-ai.github.io/cures/survey/?form=post&course=example_course&term=Spring-2027&ext=example_course.json
```

For local testing serve the folder instead of using file://:

```bash
python3 -m http.server 8000 --directory docs/survey   # http://localhost:8000/?form=pre&course=demo
```

Classroom administration (recommended, mirrors Yan et al.'s in-person advice
and avoids attrition): open the link once per device with `&kiosk=1` appended,
students pass the device through, each submission is recorded locally and the
screen returns to a blank thank-you. When the session ends, open the same
course link with `&admin=1` to see the collected count and download the merged
responses JSON. Keep that file off GitHub; it contains the linking sentences.

## Bring-your-own-device collection (phones and laptops)

Students answering on their own devices need their responses to reach you.
Set up the zero-backend collector once per course term (~5 minutes, lives in
your own Google account — no third-party survey vendor):

1. Create a private Google Sheet; Extensions > Apps Script; paste
   `survey/tools/collector_appsscript.gs`; save.
2. Deploy > New deployment > Web app; Execute as **ME**; access **ANYONE**
   (the URL is the secret — never post it publicly).
3. Put the `/exec` URL into the course spec as `"collect_url": "..."` and push.

With a collect_url active the form POSTs each submission straight to your
sheet after submit — students just close the tab — and the consent screen
gains a sentence disclosing the Google transit (keep that promise in your
exemption memo). Collect at term end: download the sheet as CSV and run the
converter on it:

```bash
python3 survey/tools/responses_to_administration.py \
    --gsheet responses.csv --source morgan_spring2027_ce \
    --term "Spring 2027" --institution "Morgan State University" \
    --discipline "civil engineering CURE" --course-level "sophomore" \
    --contact you@morgan.edu --outdir data
```

Without a collect_url, the no-network fallback stays: respondents download
their own response file and send it to the instructor, who points `--in` at
the folder of files.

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

Copy `docs/survey/spec/example_course.json`, set the course name, consent text and
the STEM-intent question (identical on pre and post forms), and add any
course-specific blocks. Bring an existing Google Form over with:

```bash
python3 survey/tools/forms_to_spec.py post_form_export.csv --out docs/survey/spec/my_course.json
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
- The app makes zero external requests beyond the two spec files **unless** a
  course sets `collect_url`, in which case submissions also POST once to that
  collector (disclosed on the consent screen). No analytics either way.

## Files

| path | role |
| --- | --- |
| `docs/survey/index.html` | the form app (pre, post, admin views), served by Pages |
| `docs/survey/spec/core_items.json` | canonical blocks, generated, do not hand-edit |
| `docs/survey/spec/example_course.json` | extension template |
| `survey/tools/build_spec.py` | benchmark CSV to spec generator |
| `survey/tools/responses_to_administration.py` | responses to aggregate CSV + YAML |
| `survey/tools/collector_appsscript.gs` | BYOD collector: paste into your Google Sheet |
| `survey/tools/forms_to_spec.py` | Google Forms header to extension spec |
