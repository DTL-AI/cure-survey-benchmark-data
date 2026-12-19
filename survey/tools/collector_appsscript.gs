/**
 * CURESuite survey collector - Google Apps Script (no server, your account).
 *
 * Setup (5 minutes, once per course term):
 *  1. Create a new Google Sheet (private folder; this holds raw individual
 *     responses - keep it private, only aggregates go in the repo).
 *  2. Extensions > Apps Script, paste this whole file, save.
 *  3. Deploy > New deployment > Web app. Execute as: ME. Who has access:
 *     ANYONE (required so students' browsers can POST; the URL is the secret -
 *     never post it publicly, only inside the survey spec file).
 *  4. Copy the Web app URL ending in /exec into your course spec as
 *     "collect_url": "https://script.google.com/macros/s/XXXX/exec"
 *     (docs/survey/spec/<course>.json), commit, and the form starts sending.
 *
 * Every submission appends one row: received_at, form, course, term,
 * link_sentence, response_json (full response - the converter reads this
 * column with survey/tools/responses_to_administration.py --gsheet).
 */
const SHEET_NAME = 'responses';

function doPost(e) {
  const lock = LockService.getScriptLock();
  try {
    lock.waitLock(20000);
    const book = SpreadsheetApp.getActiveSpreadsheet();
    let sh = book.getSheetByName(SHEET_NAME);
    if (!sh) sh = book.insertSheet(SHEET_NAME);
    if (sh.getLastRow() === 0) {
      sh.appendRow(['received_at', 'form', 'course', 'term',
                    'link_sentence', 'response_json']);
      sh.getRange(1, 1, 1, 6).setFontWeight('bold');
    }
    const r = JSON.parse(e.postData.contents);
    sh.appendRow([
      new Date(),
      r.form || '', r.course || '', r.term || '',
      // guard against CSV/sheet formula injection of leading = + - @
      String(r.link_sentence || '').replace(/^[=+\-@]/, "'$&"),
      JSON.stringify(r),
    ]);
    return ContentService.createTextOutput(
        JSON.stringify({ ok: true })).setMimeType(ContentService.MimeType.JSON);
  } catch (err) {
    return ContentService.createTextOutput(
        JSON.stringify({ ok: false, error: String(err) }))
        .setMimeType(ContentService.MimeType.JSON);
  } finally {
    lock.releaseLock();
  }
}
