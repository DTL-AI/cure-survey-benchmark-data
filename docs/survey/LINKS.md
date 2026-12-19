# Live responder links

Terminology: in this documentation the **user** is the *instructor* — the
instructor adopting the instrument (they duplicate the form into their own
account, own the raw responses, and export at term end). Students are
*respondents*: they only ever see a responder link (or QR) and answer.

The two Google Forms responder links for the current administration. These are
the respondent-facing URLs; post them where the students are (LMS announcement
or assignment, syllabus, slides via the QR codes below). The links stay valid
for as long as the forms exist; recreating a form mints new ids, and this page
must be updated in the same commit.

| Form | Responder link | Duplicate link (`/copy`, file-id namespace) | QR |
|---|---|---|---|
| Pre  | https://docs.google.com/forms/d/e/1FAIpQLSf_2wYaFHH1RtZEoXpElUGFXA0epYqb7QnlLT4udm-3TSekqQ/viewform | https://docs.google.com/forms/d/1X-poEnvTFYNQOXPkDMXQtq4e2LjwxR_tQS7VoFgueZY/copy | ![pre QR](qr/qr-pre.png) |
| Post | https://docs.google.com/forms/d/e/1FAIpQLSej0lLJSsiuXFbTYNeXMh_DGZ5EasbDvT0k7qg6bWnTEJkhew/viewform | https://docs.google.com/forms/d/1nR4k_opGgQU8gyyRISXy6Rz_E2sP_3HRyWdvyiNw5zM/copy | ![post QR](qr/qr-post.png) |

**How instructors duplicate the forms:** the `/copy` links above (file-id
namespace, NOT the published `/e/` namespace — those return Drive's "file does
not exist") produced the "Make a copy" prompt on 2026-12-18 in a signed-in
session. The mechanism still depends on the file's sharing state (general
access "Anyone with the link" as Viewer) and on account/tenant policy, so it
is a convenience, not a guarantee. **The guaranteed duplication path is the
builder:** an instructor runs `survey/tools/build_form_appsscript.gs` in their
own Apps Script project and Google rebuilds the form from the published spec
in their account (proven in the owner account on 2026-12-18: both pre and post
forms were created this way, five minutes each). `FORM-TEMPLATE-ROUTE.md`
documents the MS Forms manual build as the third route. If a `/copy` link fails
for a visitor, they use the builder, not a retry. Responder view needs no
sharing step at all: a published form accepts anonymous responses through
`/viewform` by design.

Individual responses land in the form owner's response sheet (the owner's Google
account); only aggregates enter this repository, by PR, gated by
`tools/validate_administration.py`. See `GOOGLE-SHEET-SETUP.md` for the Sheet
collector alternative and `FORM-TEMPLATE-ROUTE.md` for the pipeline.

## Quickstart: running your own administration (instructor)

1. **Instructor:** run the builder in your own Apps Script project
   (script.google.com -> new project -> paste
   `survey/tools/build_form_appsscript.gs` -> run `buildForm` with the mode
   line set to "pre", then "post"). You get both forms in your Drive, built
   from the published spec, zero responses, unconnected to anyone else's copy.
2. **Instructor:** publish each form (Published options -> Accepting responses
   -> Save) and copy ITS responder link — that URL is what your students see.
3. **Instructor:** distribute the responder link (LMS announcement/assignment,
   syllabus, slide QR). Do not edit wording inside your form; the description's
   "Spec version" line is the vintage check.
4. **Term end:** export your response sheet to CSV and map it with
   `survey/tools/forms_csv_to_responses.py` (commands in
   `FORM-TEMPLATE-ROUTE.md`), or send the CSV to the lab and they will run the
   chain and return the validated aggregate plus a PR-ready file.
5. **Aggregate only enters the repository by PR**, gated by
   `tools/validate_administration.py`; raw responses never enter git.

## Duplicating the forms for your own use (the instructor-user adopts the instrument)

"User" throughout the duplication steps = the adopting instructor, not a student:
an instructor duplicates the template into their own account, owns the raw
responses, and contributes aggregates back.

Google Forms route (guaranteed): the builder above. It pulls the question
wording, order, choice order and required flags straight from
`docs/survey/spec/core_items.json`, so every instructor's copy matches the
canonical instrument bit-for-bit. If the canonical instrument changes, the spec
changes and everyone re-runs the builder — no hand-editing anywhere.

Microsoft Forms route: no public creation API; build the question list by hand
from `docs/survey/spec/core_items.json` (one-liner in
`FORM-TEMPLATE-ROUTE.md`), or use Duplicate/Collaborate where your tenant
exposes them. Export -> converter handles the headers either way.

The static web app at `https://dtl-ai.github.io/cures/survey/` collects the
same instrument without Google Forms (see `GOOGLE-SHEET-SETUP.md`); adopters
may use either route and still contribute to the dataset.