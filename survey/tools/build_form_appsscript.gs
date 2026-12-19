/**
 * Builds the CURE pre/post survey as a Google Form from the published spec.
 *
 * Run this once per form mode (pre / post) in the Google account that should
 * own the template, then share the template (see
 * docs/survey/FORM-TEMPLATE-ROUTE.md): recipients duplicate it into their own
 * tenant and never touch yours.
 *
 * Setup: Google Sheet or Drive -> Extensions / script.google.com -> new project
 * -> paste this file -> run buildForm with MODE set to "pre", then "post".
 * Authorize when prompted (FormApp + UrlFetchApp scopes).
 *
 * Operational checklist after each run:
 *  1. Each run creates a NEW form titled "CURE course survey (pre|post)";
 *     old runs are NOT updated in place, so delete superseded forms from
 *     Drive so their responder links stop working.
 *  2. A freshly created form is a DRAFT: open its Edit URL and publish it
 *     (Published options -> Accepting responses -> Save). Until published,
 *     the viewform link returns "Page Not Found" to anonymous respondents.
 *  3. Copy the responder link from the Published options dialog ("Copy
 *     responder link"); that is the link students open - no login needed.
 *  4. Never edit wording inside a form; duplicate the template instead, so
 *     every copy matches the published spec (check the description's
 *     "Spec version" line when in doubt).
 *  5. The first respondent page opens directly on the first section; section
 *     breaks appear BETWEEN sections only (an earlier builder version left an
 *     empty leading page - fixed; re-paste this file if your copy predates it).
 *  6. The mode is the last line of this file (buildForm.mode = "pre"); flip
 *     it to "post" and run again for the second form. The Execution log pane
 *     (menu: View > Execution log) shows started/completed plus the logger's
 *     Edit/View URLs after each run.
 *
 * The question wording, order, choice order and required flags all come from
 * https://dtl-ai.github.io/cures/survey/spec/core_items.json , so a duplicated
 * template always matches the canonical instrument.
 */

var SPEC_URL = "https://dtl-ai.github.io/cures/survey/spec/core_items.json";

function buildForm() {
  var res = UrlFetchApp.fetch(SPEC_URL, { muteException: false });
  var spec = JSON.parse(res.getContentText());
  var mode = buildForm.mode || "pre";

  var form = FormApp.create("CURE course survey (" + mode + ")");
  form.setDescription(
    "CURE pre/post instrument (Lopatto/Jaworski, Grinnell College, CC BY-NC-SA 4.0). " +
    "Mode: " + mode + ". Spec version " + spec.spec_version + ". " +
    "Duplicate this form for your own course; do not edit the wording.");
  form.setCollectEmail(false);
  form.setLimitOneResponsePerUser(false);

  var sections = spec.sections;
  var order = ["attitudes", "course_elements"];
  if (mode === "post") order = order.concat(["learning_gains", "overall"]);

  order.forEach(function (name, idx) {
    var block = sections[name] || {};
    // A page break before the FIRST section would create an empty leading
    // page; only separate sections from each other.
    if (idx > 0 && block.title) form.addPageBreakItem().setTitle(block.title);
    (block.items || []).forEach(function (it) {
      form.addScaleItem().setTitle(it.text).setRequired(true);
    });
  });

  if (spec.stem_intent && spec.stem_intent.question) {
    form.addPageBreakItem().setTitle("STEM intent");
    form.addMultipleChoiceItem()
        .setTitle(spec.stem_intent.question)
        .setChoiceValues(spec.stem_intent.options)
        .setRequired(true);
  }

  var link = spec.linking && spec.linking[mode];
  if (link && link.question) {
    form.addPageBreakItem().setTitle("Linking sentence");
    form.addTextItem().setTitle(link.question).setRequired(true);
  }

  // FormApp Form objects in current Apps Script do not expose
  // getEditResponseUrl(); build the URLs from the form id instead.
  var fid = form.getId();
  Logger.log("Edit:  https://docs.google.com/forms/d/" + fid + "/edit");
  Logger.log("View:  https://docs.google.com/forms/d/" + fid + "/viewform");
  Logger.log("Duplication: adopters may use the file-id-namespace /copy link, " +
               "or run this builder in their own project (guaranteed).");
  return form.getId();
}

buildForm.mode = "pre";  // flip to "post" and run again for the second form