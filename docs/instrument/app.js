/* CURE online instrument v0 — client-side only; no data leaves the browser
   except what the respondent exports and submits through a pull request. */
(function () {
  "use strict";
  var LS = "cures_instr_v0";
  var state = { slug: "community_unnamed", link: "", ans: {} };
  try { Object.assign(state, JSON.parse(localStorage.getItem(LS) || "{}")); } catch (e) {}
  var inst = null, mode = "pre";
  var $ = function (s) { return document.querySelector(s); };
  function save() { localStorage.setItem(LS, JSON.stringify(state)); }
  function wordingOf(key) {
    for (var i = 0; i < inst.sections.length; i++)
      for (var j = 0; j < inst.sections[i].items.length; j++)
        if (inst.sections[i].items[j].item_key === key) return inst.sections[i].items[j].wording;
    return key;
  }
  function totalFor(m) {
    var n = 0;
    inst.sections.forEach(function (s) { s.items.forEach(function (it) { if (it.measures[m]) n++; }); });
    return n;
  }
  function answeredFor(m) {
    var n = 0;
    Object.keys(state.ans).forEach(function (k) { if (k.split("|")[2].indexOf(mode) === 0) n++; });
    return n;
  }
  function progress() {
    var t = totalFor(mode), a = answeredFor(mode);
    $("#progress").textContent = a + " of " + t + " answered (" + mode + ")";
    $("#export").disabled = a === 0;
  }
  function render() {
    var host = $("#form"); host.innerHTML = "";
    inst.sections.forEach(function (sec) {
      if (!sec.items.some(function (it) { return it.measures[mode]; })) return;
      var fs = document.createElement("fieldset");
      var lg = document.createElement("legend"); lg.textContent = sec.name; fs.appendChild(lg);
      sec.items.forEach(function (it) {
        var m = it.measures[mode]; if (!m) return;
        var row = document.createElement("div"); row.className = "item";
        var q = document.createElement("span"); q.className = "wording"; q.textContent = it.wording;
        row.appendChild(q);
        var g = document.createElement("span"); g.className = "scale";
        for (var v = 1; v <= 5; v++) {
          var id = sec.name + "|" + it.item_key + "|" + m + "|" + v;
          var inp = document.createElement("input");
          inp.type = "radio"; inp.name = sec.name + "|" + it.item_key + "|" + m;
          inp.value = v; inp.id = id;
          if (state.ans[sec.name + "|" + it.item_key + "|" + m] === v) inp.checked = true;
          inp.addEventListener("change", function (sec_, key, m_) {
            return function () { state.ans[sec_ + "|" + key + "|" + m_] = this.value; save(); progress(); };
          }(sec.name, it.item_key, m));
          var lab = document.createElement("label"); lab.htmlFor = id; lab.textContent = v;
          g.appendChild(inp); g.appendChild(lab);
        }
        row.appendChild(g); fs.appendChild(row);
      });
      host.appendChild(fs);
    });
    $("#slug").value = state.slug; $("#link").value = state.link;
    progress();
  }
  function csvCell(v) { return /[",\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v; }
  function buildCsv() {
    var rows = [["source", "section", "item", "item_key", "measure", "value", "n", "note"]];
    Object.keys(state.ans).sort().forEach(function (k) {
      var p = k.split("|");
      var note = state.link ? "paired-link:" + state.link : "";
      rows.push([state.slug || "community_unnamed", p[0], csvCell(wordingOf(p[1])), p[1], p[2], state.ans[k], 1, note]);
    });
    return rows.map(function (r) { return r.map(csvCell).join(","); }).join("\n") + "\n";
  }
  function download() {
    var blob = new Blob([buildCsv()], { type: "text/csv" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = (state.slug || "community_unnamed") + "_individual_responses.csv";
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 500);
  }
  function setMode(m) {
    mode = m;
    document.querySelectorAll("#modes button").forEach(function (b) {
      b.classList.toggle("on", b.dataset.m === m);
    });
    render();
  }
  function init() {
    document.querySelectorAll("#modes button").forEach(function (b) {
      b.addEventListener("click", function () { setMode(b.dataset.m); });
    });
    $("#slug").addEventListener("change", function () { state.slug = this.value.trim().replace(/[^a-z0-9_]/g, "_") || "community_unnamed"; save(); });
    $("#link").addEventListener("change", function () { state.link = this.value.trim(); save(); });
    $("#export").addEventListener("click", download);
    $("#clear").addEventListener("click", function () { state.ans = {}; save(); render(); });
    window.__exportCsv = buildCsv; window.__state = state;
  }
  inst = window.__INSTRUMENT__ || null;
  if (inst) { render(); init(); }
})();