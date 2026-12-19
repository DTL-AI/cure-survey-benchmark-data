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

| Form | Responder link | Duplicate link (instructors) | QR |
|---|---|---|---|
| Pre  | https://docs.google.com/forms/d/e/1FAIpQLSf_2wYaFHH1RtZEoXpElUGFXA0epYqb7QnlLT4udm-3TSekqQ/viewform | https://docs.google.com/forms/d/e/1FAIpQLSf_2wYaFHH1RtZEoXpElUGFXA0epYqb7QnlLT4udm-3TSekqQ/copy | ![pre QR](qr/qr-pre.png) |
| Post | https://docs.google.com/forms/d/e/1FAIpQLSej0lLJSsiuXFbTYNeXMh_DGZ5EasbDvT0k7qg6bWnTEJkhew/viewform | https://docs.google.com/forms/d/e/1FAIpQLSej0lLJSsiuXFbTYNeXMh_DGZ5EasbDvT0k7qg6bWnTEJkhew/copy | ![post QR](qr/qr-post.png) |

**One-time owner step for the duplicate links to work:** share each form file
with Drive general access "Anyone with the link" as **Viewer** (Drive -> the
form file -> Share -> general access). Viewer access is enough for a visitor to
make a copy; the duplicate lands in the visitor's own Drive, unconnected to
your form and with zero responses. Without that sharing setting the /copy link
prompts for access instead.

**Caveat on the /copy links:** `/copy` is a community-known trick, not a
documented stable Google surface. Depending on the visitor's account, tenant
policy and the sharing state above, it can show a sign-in loop, an access
request, or a not-found page. It is kept here as a convenience, not a
guarantee. **The guaranteed adoption path is the builder:** an instructor runs
`survey/tools/build_form_appsscript.gs` in their own Apps Script project and
Google rebuilds the form from the published spec in their account (proven in
the owner account on 2026-12-18: both pre and post forms were created this
way). The MS Forms manual build in `FORM-TEMPLATE-ROUTE.md` is the third
route. If `/copy` fails for a visitor, they use the builder, not a retry.

**Deriving these links:** the responder URL (`…/d/e/<FORM_ID>/viewform`) yields
the `/copy` duplicate link by swapping the last segment to `/copy` (route
verified: anonymous visitors get the Google sign-in gate, then the copy
prompt). The **editor** URL is NOT derivable from the responder link:
`…/edit` paths return Drive's "file does not exist" for anonymous visitors in
both namespaces, and the editor entry point owners should use is Drive
(drive.google.com -> the form file -> open) or the Edit URL the Apps Script
logger prints after each run (its `<fid>` comes from `form.getId()`, a
different id space than the published `/e/` id).

Individual responses land in the form owner's response sheet (the owner's Google
account); only aggregates enter this repository, by PR, gated by
`tools/validate_administration.py`. See `GOOGLE-SHEET-SETUP.md` for the Sheet
collector alternative and `FORM-TEMPLATE-ROUTE.md` for the pipeline.

## Quickstart: running your own administration (instructor)

1. **Owner, once:** share each form file with general access "Anyone with the
   link" as Viewer (Drive -> file -> Share). Without this the /copy links show
   a request-access prompt.
2. **Instructor:** open the /copy link for the form you need (pre and/or post)
   while signed into the account that should own the course data; click "Make a
   copy". The copy lands in your Drive, unconnected to the owner's. **If no copy
   prompt appears** (the trick can be blocked by account or tenant), skip the
   link: run the builder in your own Apps Script project instead — same
   questions, same order, guaranteed (see the caveat above and
   `survey/tools/build_form_appsscript.gs`).
3. **Instructor:** publish the copy (Published options -> Accepting responses ->
   Save) and copy ITS responder link — that URL is what your students see.
4. **Instructor:** distribute the responder link (LMS announcement/assignment,
   syllabus, slide QR). Do not edit wording inside the copy; the description's
   "Spec version" line is the vintage check.
5. **Term end:** export your copy's response sheet to CSV and map it with
   `survey/tools/forms_csv_to_responses.py` (commands in
   `FORM-TEMPLATE-ROUTE.md`), or send the CSV to the lab and they will run the
   chain and return the validated aggregate plus a PR-ready file.
6. **Aggregate only enters the repository by PR**, gated by
   `tools/validate_administration.py`; raw responses never enter git.

## Duplicating the forms for your own use (the instructor-user adopts the instrument)

"User" throughout the duplication steps = the adopting instructor, not a student:
an instructor duplicates the template into their own account, owns the raw
responses, and contributes aggregates back.

Google Forms:

1. Get the template link: open the form's EDIT url
   (https://docs.google.com/forms/d/<id>/edit) and replace `/edit` with
   `/copy` (instant "Make a copy" prompt) or `/template/preview` (shows a
   "Use template" button). Workspace admins can also submit to the
   organization's template gallery.
2. Open the link in the Google account that should own your copy; you get a
   fresh form in your Drive with zero responses, unconnected to the owner's.
3. Publish it (Published options -> Accepting responses -> Save) and copy the
   responder link from that dialog; that is your student-facing URL.
4. Do not edit the wording inside your copy — it must match the published spec
   (check the form description's "Spec version" line). If the canonical
   instrument changes, re-duplicate rather than hand-editing.
5. Term end: export your response sheet to CSV and map it with
   `survey/tools/forms_csv_to_responses.py` (see `FORM-TEMPLATE-ROUTE.md`).

Microsoft Forms: no public creation API; build the question list by hand from
`docs/survey/spec/core_items.json` (one-liner in `FORM-TEMPLATE-ROUTE.md`), or
use Duplicate/Collaborate where your tenant exposes them. Export -> converter
handles the headers either way.

The static web app at `https://dtl-ai.github.io/cures/survey/` collects the
same instrument without Google Forms (see `GOOGLE-SHEET-SETUP.md`); adopters
may use either route and still contribute to the dataset.
