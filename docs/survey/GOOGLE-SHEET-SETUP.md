# Google Sheet as the raw-response store (simplest setup)

No server, no third-party survey vendor, no code to write. One Google Sheet in
your own account holds every individual response; the repo only ever receives
aggregates.

## Setup (once per course term, ~5 minutes)

1. Google Sheets: create a blank spreadsheet, e.g. `CURE responses Spring 2027`.
   Keep it private (do not share the link).
2. Extensions -> Apps Script, delete the placeholder, paste the whole contents of
   `survey/tools/collector_appsscript.gs`, save.
3. Deploy -> New deployment -> Web app.
   - Execute as: **ME**
   - Who has access: **ANYONE** (required so students' browsers can POST;
     the URL is the only secret - keep it out of public files)
   - Authorize when prompted.
4. Copy the Web app URL ending in `/exec`. Give students the survey link with
   the URL as a parameter, so it never enters the public repo:

       https://dtl-ai.github.io/cures/survey/?course=<course>&term=<term>&collect=<EXEC_URL>

   (or put `"collect_url": "<EXEC_URL>"` in a course spec you keep private).

From then on every submitted response appends one row to the sheet's `responses`
tab: `received_at, form, course, term, link_sentence, response_json`.
Leading `= + - @` in the linking sentence are neutralized against formula
injection; submissions are serialized under a script lock.

## Getting data out

- **Excel at any time:** in the Sheet, File -> Download -> Microsoft Excel
  (.xlsx), or Share -> download as .xlsx. The sheet *is* your raw store;
  Excel is just another view of it.
- **Into this repo (end of term):** download the sheet as CSV, then

      python survey/tools/responses_to_administration.py --gsheet export.csv \
          --source <stem> --term "<term>" --institution "<name>" \
          --discipline "<discipline>" --course-level "<level>" --outdir data

  then `python tools/validate_administration.py data/<stem>.csv`, then a pull
  request. Only the aggregate ever enters the repository.

## Notes

- Raw rows contain the linking sentence (a quasi-identifier): keep the sheet
  private and retain it per your IRB conditions.
- The web app collector and the static form are the same instrument; nothing
  about the questions changes when this store is in use.
- If the /exec URL ever leaks, Deploy -> Manage deployments -> edit the access,
  or create a new deployment (new URL) and stop distributing the old one.