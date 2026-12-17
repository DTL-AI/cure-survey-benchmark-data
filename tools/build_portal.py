#!/usr/bin/env python3
"""Regenerate docs/index.html (the public portal) from every administration CSV in the repo.

Run:  python tools/build_portal.py
Inputs:  *.csv at repo root, data/*.csv submissions, dictionary/sources.json (registry of
         source labels/descriptions/respondent counts), dictionary/items.json (canonical vocabulary).
Output:  docs/index.html  (deterministic; no timestamps, so unchanged data => unchanged page)

The portal must never be hand-edited: edit the data, run this, commit. The GitHub workflow
.github/workflows/portal-update.yml runs it on every push that touches data or the registry.
"""
import csv, json, os, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))

COLS = ["source", "section", "item", "item_key", "measure", "value", "n", "note"]


def load_registry():
    with open(os.path.join(ROOT, "dictionary", "sources.json"), encoding="utf-8") as fh:
        return json.load(fh)


def load_all():
    rows = []
    paths = sorted([os.path.join(ROOT, f) for f in os.listdir(ROOT) if f.endswith(".csv")]
                   + [os.path.join(ROOT, "data", f) for f in (os.listdir(os.path.join(ROOT, "data"))
                      if os.path.isdir(os.path.join(ROOT, "data")) else []) if f.endswith(".csv")])
    for p in paths:
        with open(p, encoding="utf-8-sig", newline="") as fh:
            for r in csv.DictReader(fh):
                rows.append({k: (r.get(k) or "").strip() for k in COLS})
    return rows


def fnum(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def dumbbell(title, pairs, w=800, rowh=30, pad=150):
    """pairs: [(label, pre, post)] horizontal pre->post lines with end dots."""
    h = pad + rowh * len(pairs)
    x0, x1 = pad, w - 90
    def X(v):
        return x0 + (v - 1.0) / 4.0 * (x1 - x0)
    out = [f"<svg viewBox=\"0 0 {w} {h}\" role=\"img\" aria-label=\"{esc(title)}\">"]
    out.append(f"<text x=\"{x0}\" y=\"{pad - 26}\" class=\"t\">1</text><text x=\"{x1}\" y=\"{pad - 26}\" class=\"t\" text-anchor=\"end\">5</text>")
    for i, (lab, pre, post) in enumerate(pairs):
        y = pad + i * rowh + rowh / 2
        out.append(f"<text x=\"{pad - 8}\" y=\"{y + 4}\" class=\"lab\" text-anchor=\"end\">{esc(lab)}</text>")
        if pre is not None and post is not None:
            out.append(f"<line x1=\"{X(pre):.1f}\" y1=\"{y}\" x2=\"{X(post):.1f}\" y2=\"{y}\" class=\"grid\"/>")
            out.append(f"<circle cx=\"{X(pre):.1f}\" cy=\"{y}\" r=\"4\" fill=\"var(--mut)\"/>")
            out.append(f"<circle cx=\"{X(post):.1f}\" cy=\"{y}\" r=\"4\" fill=\"var(--acc)\"/>")
            out.append(f"<text x=\"{X(post) + 10:.1f}\" y=\"{y + 4}\" class=\"v\">{pre:.2f} &rarr; {post:.2f}</text>")
    out.append("</svg>")
    return "\n".join(out)


def grouped(title, groups, w=760, h=240, pad=70):
    """groups: [(label, [(series_name, value), ...])] vertical bars."""
    maxv = max(v for _, vals in groups for _, v in vals if v is not None) or 1
    bw = min(46, (w - 2 * pad) / max(1, len(groups)) * 0.6 / max(1, len(groups[0][1])))
    out = [f"<svg viewBox=\"0 0 {w} {h}\" role=\"img\" aria-label=\"{esc(title)}\">"]
    for gi, (lab, vals) in enumerate(groups):
        cx = pad + (gi + 0.5) * (w - 2 * pad) / len(groups)
        for si, (_, v) in enumerate(vals):
            if v is None:
                continue
            bh = v / maxv * (h - 90)
            x = cx - len(vals) * bw / 2 + si * bw
            out.append(f"<rect x=\"{x:.1f}\" y=\"{h - 40 - bh:.1f}\" width=\"{bw - 4:.1f}\" height=\"{bh:.1f}\" fill=\"var(--acc)\" opacity=\"{0.55 + 0.45 * (si / max(1, len(vals) - 1)):.2f}\" rx=\"2\"/>")
            out.append(f"<text x=\"{x + bw / 2 - 2:.1f}\" y=\"{h - 46 - bh:.1f}\" class=\"v\" text-anchor=\"middle\">{v:g}</text>")
        out.append(f"<text x=\"{cx:.1f}\" y=\"{h - 22}\" class=\"lab\" text-anchor=\"middle\">{esc(lab)}</text>")
    out.append("</svg>")
    return "\n".join(out)


CSS = """
:root{--bg:#0e1116;--card:#161b22;--line:#2d333b;--txt:#e6edf3;--mut:#8b949e;--acc:#ff6a1f;--acc2:#58a6ff}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--txt);font:15px/1.55 -apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif}
.wrap{max-width:1040px;margin:0 auto;padding:0 20px}.bar{display:flex;gap:10px;align-items:center;padding:14px 0;flex-wrap:wrap}
.logo{font-weight:700;font-size:17px}.chip{border:1px solid var(--line);border-radius:999px;padding:3px 12px;font-size:12.5px;color:var(--mut);text-decoration:none}
.chip.acc{color:var(--acc);border-color:var(--acc)}.btn{background:var(--acc);color:#111;border-radius:8px;padding:8px 14px;font-weight:600;text-decoration:none}
.btn.ghost{background:transparent;color:var(--txt);border:1px solid var(--line)}
.hero{padding:34px 0 10px}.eyebrow{color:var(--acc);font-weight:700;letter-spacing:.06em;text-transform:uppercase;font-size:12px}
h1{font-size:30px;margin:8px 0 6px}.sub{color:var(--mut);max-width:70ch}
.grid4{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:22px 0}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:14px 0}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px}
.card h3{margin:0 0 8px;font-size:15px}.big{font-size:26px;font-weight:700;color:var(--acc)}
h2{font-size:20px;margin:34px 0 10px;border-top:1px solid var(--line);padding-top:26px}
table{border-collapse:collapse;width:100%;font-size:13.5px}th,td{border:1px solid var(--line);padding:6px 9px;text-align:left}
th{background:#1c2128}code{background:#1c2128;border:1px solid var(--line);border-radius:5px;padding:1px 5px;font-size:12.5px}
svg{width:100%;height:auto}.lab{fill:var(--txt);font-size:11.5px}.v{fill:var(--mut);font-size:11px}.t{fill:var(--mut);font-size:12px}
.grid{stroke:var(--line);stroke-width:1}
footer{color:var(--mut);font-size:12.5px;padding:30px 0 40px}
a{color:var(--acc2)}
"""

STATIC_HEAD = """<header><div class="wrap bar">
<span class="logo">CURE Survey Dataset</span>
<span class="chip acc">CC-BY 4.0</span><span class="chip">{version}</span>
<a class="chip acc" href="https://doi.org/10.5281/zenodo.25313231">DOI 10.5281/zenodo.25313231</a>
<span style="flex:1"></span><a class="btn ghost" href="https://github.com/DTL-AI/cure-survey-benchmark-data">View on GitHub</a>
</div></header>
<div class="wrap">
<section class="hero">
<div class="eyebrow">Open, community-contributed dataset</div>
<h1>CURE Survey Dataset</h1>
<p class="sub">A growing, openly contributed comparison dataset built on the standard CURE survey
instrument. Every administration shares one schema, so results stay comparable by filter and join
&mdash; and the collection expands with each contribution.</p>
<p><a class="btn" href="https://github.com/DTL-AI/cure-survey-benchmark-data/blob/main/CONTRIBUTING.md">Contribute an administration</a>
&nbsp; <a class="btn ghost" href="#schema">Browse the data</a></p>
"""


def main():
    reg = load_registry()
    rows = load_all()
    by_src = collections.defaultdict(list)
    for r in rows:
        by_src[r["source"]].append(r)
    src_order = [s["source"] for s in reg if s["source"] in by_src] + [s for s in sorted(by_src) if s not in [x["source"] for x in reg]]
    total_rows = len(rows)
    keys = collections.defaultdict(set)
    for s in src_order:
        for r in by_src[s]:
            keys[r["section"]].add(r["item_key"])
    shared_items = sum(1 for sec, ks in keys.items() if len([s for s in src_order if any(r["section"] == sec for r in by_src[s])]) >= 2 and len(ks) >= 0)
    # shared items = (section,item_key) present in >=2 sources
    present = collections.defaultdict(set)
    for s in src_order:
        for r in by_src[s]:
            present[(r["section"], r["item_key"])].add(s)
    shared_items = sum(1 for k, ss in present.items() if len(ss) >= 2)
    shared_sections = len({sec for sec, ss in ((k[0], present[k]) for k in present) if len(ss) >= 2})
    total_n = sum(int(reg_meta.get("n_respondents", 0)) for reg_meta in reg if reg_meta["source"] in by_src)
    # stats cards
    cards = [f'<div class="card"><div class="big">{total_rows:,}</div>rows in the shared schema</div>',
             f'<div class="card"><div class="big">{shared_items}</div>instrument items shared across sources</div>',
             f'<div class="card"><div class="big">{shared_sections}</div>shared survey sections</div>',
             f'<div class="card"><div class="big">{total_n:,}</div>student respondents across administrations</div>']
    # source cards
    src_cards = []
    for s in reg:
        if s["source"] not in by_src:
            continue
        rs = by_src[s["source"]]
        secs = len({r["section"] for r in rs})
        src_cards.append(f'<div class="card"><h3>{esc(s["label"])}</h3><p class="sub">{esc(s["description"])}</p>'
                         f'<p><code>source: {esc(s["source"])}</code> &middot; {len(rs)} rows &middot; {secs} sections &middot; N = {int(s.get("n_respondents", 0)):,}</p></div>')
    # inventory table
    inv = ['<table><tr><th>section</th>' + "".join(f"<th>{esc(s)} items</th>" for s in src_order) + "<th>measures</th></tr>"]
    all_secs = sorted({r["section"] for r in rows})
    for sec in all_secs:
        counts = []
        msets = []
        for s in src_order:
            rs = [r for r in by_src[s] if r["section"] == sec]
            counts.append(len({r["item_key"] for r in rs}) if rs else "&mdash;")
            ms = sorted({r["measure"] for r in rs})
            msets.append(", ".join(ms) if ms else "")
        inv.append(f"<tr><td>{esc(sec)}</td>" + "".join(f"<td>{c}</td>" for c in counts)
                   + f"<td><code>{esc(' &rarr; '.join(m for m in msets if m))}</code></td></tr>")
    inv.append("</table>")
    only = ['<table><tr><th>section</th><th>source</th><th>items</th><th>rows</th></tr>']
    for s in src_order:
        secs_here = {r["section"] for r in by_src[s]}
        shared_here = {sec for sec in secs_here if any(sec != r["section"] and r["section"] == sec for r in rows) and sum(1 for t in src_order if any(x["section"] == sec for x in by_src[t])) >= 2}
        for sec in sorted(secs_here - shared_here):
            rs = [r for r in by_src[s] if r["section"] == sec]
            only.append(f"<tr><td>{esc(sec)}</td><td>{esc(s)}</td><td>{len({r['item_key'] for r in rs})}</td><td>{len(rs)}</td></tr>")
    only.append("</table>")
    # charts
    att = []
    for s in src_order:
        pass
    pre = collections.defaultdict(dict); post = collections.defaultdict(dict)
    for r in by_src.get(src_order[0], []):
        if r["section"] == "attitudes" and r["measure"] == "pre_mean":
            pre[r["item_key"]] = fnum(r["value"])
        if r["section"] == "attitudes" and r["measure"] == "post_mean":
            post[r["item_key"]] = fnum(r["value"])
    pairs = [(k, pre.get(k), post.get(k)) for k in sorted(pre, key=lambda k: -(post.get(k, 0) - pre.get(k, 0)))]
    chart_att = dumbbell("Attitudes: pre to post mean (0-5)", pairs)
    # stem intent grouped
    si_groups = []
    cats = sorted({r["item_key"] for r in by_src[src_order[0]] if r["section"] == "stem_intent"})
    for cat in cats:
        vals = []
        for s in src_order:
            v = [fnum(r["value"]) for r in by_src[s] if r["section"] == "stem_intent" and r["item_key"] == cat and r["measure"] in ("pre_percent", "post_percent")]
            vals.append((s, sum(x for x in v if x is not None) / len(v) if v else None))
        si_groups.append((cat, vals))
    chart_si = grouped("STEM intent percent", si_groups)
    # learning gains
    lg_groups = []
    for meas in ("cure_mean", "sure_mean"):
        vals = []
        for s in src_order:
            v = [fnum(r["value"]) for r in by_src[s] if r["section"] == "learning_gains" and r["measure"] == meas]
            vals.append((s, sum(x for x in v if x is not None) / len(v) if v else None))
        lg_groups.append((meas, vals))
    chart_lg = grouped("CURE vs SURE cohort mean gains", lg_groups)
    # overall post
    ov_groups = []
    for s in src_order:
        v = [fnum(r["value"]) for r in by_src[s] if r["section"] == "overall" and r["measure"] == "post_mean"]
        ov_groups.append((s, [(s, sum(x for x in v if x is not None) / len(v) if v else None)]))
    chart_ov = grouped("Overall post-course mean", ov_groups)
    version = os.environ.get("PORTAL_VERSION", "v1.0.0")
    html = ("<html><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<title>CURE Survey Dataset &mdash; portal</title><style>" + CSS + "</style></head><body>"
            + STATIC_HEAD.format(version=version)
            + f'<div class="grid4">{"".join(cards)}</div>'
            + "<h2>What&rsquo;s inside</h2><div class=\"grid2\">" + "".join(src_cards) + "</div>"
            + "<h2 id=\"schema\">Schema</h2><p class=\"sub\">One row per measurement. Comparison is a filter/join: match on "
              "<code>section</code> + <code>item_key</code>, pivot on <code>measure</code>, split on <code>source</code>.</p>"
            + "<table><tr><th>column</th><th>meaning</th></tr>"
              "<tr><td><code>source</code></td><td>administration slug</td></tr>"
              "<tr><td><code>section</code></td><td>instrument block</td></tr>"
              "<tr><td><code>item</code></td><td>the source's own wording</td></tr>"
              "<tr><td><code>item_key</code></td><td>canonical key aligning items across administrations</td></tr>"
              "<tr><td><code>measure</code></td><td>real measure name (pre_mean, post_gain_mean, cure_mean, &hellip;)</td></tr>"
              "<tr><td><code>value</code></td><td>the published number</td></tr>"
              "<tr><td><code>n</code></td><td>per-row N where the source publishes one</td></tr>"
              "<tr><td><code>note</code></td><td>per-row caveat</td></tr></table>"
            + "<h2>Section inventory</h2>" + "".join(inv)
            + "<p class=\"sub\">Source-only sections:</p>" + "".join(only)
            + "<h2>Visualizations</h2>" + chart_att + chart_si + chart_lg + chart_ov
            + "<h2>Cite</h2><p class=\"sub\">Jiang, Y. (2026). CURE Survey Dataset [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25313231 "
              "(concept DOI; cite the version DOI of record). Every number on this page is computed from the CSVs in this repository.</p>"
            + "<h2>Contribute</h2><p class=\"sub\">See <a href=\"https://github.com/DTL-AI/cure-survey-benchmark-data/blob/main/CONTRIBUTING.md\">CONTRIBUTING.md</a>: "
              "one administration per pull request, aggregates only, validated by CI. Merged administrations appear here automatically on the next deploy.</p>"
            + "<h2>Versions</h2><ul class=\"sub\">"
            + "<li><b>v1.0.0</b> &mdash; 2026-12-17 &mdash; first release: national benchmark 2015&ndash;2018 + Yan TSU civil-engineering comparator.</li>"
            + "</ul>"
            + "<footer>Generated by tools/build_portal.py &mdash; do not edit this file by hand. License CC BY 4.0.</footer>"
            + "</div></body></html>")
    out = os.path.join(ROOT, "docs", "index.html")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(html)
    print(f"wrote {out}: {total_rows} rows, {shared_items} shared items, {shared_sections} shared sections, N={total_n:,}")


if __name__ == "__main__":
    main()