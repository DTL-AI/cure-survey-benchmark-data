#!/usr/bin/env python3
"""Regenerate docs/index.html (the public portal) from every administration CSV in the repo.

Run:  python tools/build_portal.py
Inputs:  *.csv at repo root, data/*.csv submissions, dictionary/sources.json (registry of
         source labels/descriptions/respondent counts), templates/portal_template.html (the
         visual design, with AUTO markers around the computed regions).
Output:  docs/index.html

The portal page is a designed artifact: its look lives in templates/portal_template.html and is
only changed deliberately. The computed regions (stats cards, source cards, section inventory)
are refilled from the data on every run, and .github/workflows/portal-update.yml runs this on
every push that touches data or the registry. Charts inside the template are static by design;
extend them in the template when a new administration needs a new panel.
"""
import csv, html, json, os, collections, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
COLS = ["source", "section", "item", "item_key", "measure", "value", "n", "note"]


def load_registry():
    with open(os.path.join(ROOT, "dictionary", "sources.json"), encoding="utf-8") as fh:
        return json.load(fh)


def load_all():
    paths = sorted([os.path.join(ROOT, f) for f in os.listdir(ROOT) if f.endswith(".csv")]
                   + [os.path.join(ROOT, "data", f) for f in
                      (os.listdir(os.path.join(ROOT, "data"))
                       if os.path.isdir(os.path.join(ROOT, "data")) else []) if f.endswith(".csv")])
    rows = []
    for p in paths:
        with open(p, encoding="utf-8-sig", newline="") as fh:
            for r in csv.DictReader(fh):
                rows.append({k: (r.get(k) or "").strip() for k in COLS})
    return rows


def fill(template, by_src, src_order, reg):
    # --- stats ---
    present = collections.defaultdict(set)
    for s in src_order:
        for r in by_src[s]:
            present[(r["section"], r["item_key"])].add(s)
    shared_items = sum(1 for ss in present.values() if len(ss) >= 2)
    shared_sections = len({k[0] for k, ss in present.items() if len(ss) >= 2})
    total_rows = sum(len(v) for v in by_src.values())
    total_n = sum(int(e.get("n_respondents", 0)) for e in reg if e["source"] in by_src)
    stats = ['<div class="stats">']
    for big, lab in [(f"{total_rows:,}", "rows in the shared schema"),
                     (str(shared_items), "instrument items shared across sources"),
                     (str(shared_sections), "shared survey sections"),
                     (f"{total_n:,}", "student respondents across administrations")]:
        stats.append(f'<div class="stat"><b>{big}</b><span>{lab}</span></div>')
    stats.append("</div>")
    template = swap(template, "stats", "\n".join(stats))
    # --- source cards ---
    cards = ['<div class="grid2">']
    for e in reg:
        s = e["source"]
        if s not in by_src:
            continue
        rs = by_src[s]
        secs = len({r["section"] for r in rs})
        # registry text is plain UTF-8; unescape defensively if a submission
        # stored HTML entities (they would otherwise render literally)
        label = html.unescape(e["label"])
        desc = html.unescape(e["description"])
        cards.append(f'<div class="card"><span class="tag">SOURCE: {s.upper()}</span>'
                     f'<h3>{label}</h3>\n<p class="sub">{desc} &middot;\n'
                     f'{len(rs)} rows across {secs} sections.</p></div>')
    cards.append("</div>")
    template = swap(template, "sourcecards", "\n".join(cards))
    # --- inventory ---
    inv = ['<table><tr><th>section</th>' + "".join(f"<th>{s} items</th>" for s in src_order)
           + f"<th>measures ({' &rarr; '.join(src_order)})</th></tr>"]
    for sec in sorted({r["section"] for r in sum(by_src.values(), [])}):
        cells = []
        msets = []
        for s in src_order:
            rs = [r for r in by_src[s] if r["section"] == sec]
            cells.append(f"<td>{len({r['item_key'] for r in rs})}</td>" if rs else "<td>&mdash;</td>")
            ms = sorted({r["measure"] for r in rs})
            msets.append(", ".join(ms) if ms else "")
        inv.append(f"<tr><td><code>{sec}</code></td>" + "".join(cells)
                   + f"<td class='mono'>{' &rarr; '.join(m for m in msets if m)}</td></tr>")
    inv.append("</table>")
    inv.append('<p class="sub" style="margin-top:14px">Source-only sections:</p>')
    inv.append('<table><tr><th>section</th><th>source</th><th>items</th><th>rows</th></tr>')
    for s in src_order:
        shared_secs = {k[0] for k, ss in present.items() if len(ss) >= 2}
        for sec in sorted({r["section"] for r in by_src[s]} - shared_secs):
            rs = [r for r in by_src[s] if r["section"] == sec]
            inv.append(f"<tr><td><code>{sec}</code></td><td>{s}</td>"
                       f"<td>{len({r['item_key'] for r in rs})}</td><td>{len(rs)}</td></tr>")
    inv.append("</table>")
    template = swap(template, "inventory", "\n".join(inv))
    return template


def swap(template, name, body):
    open_m = f"<!-- AUTO:{name} -->"
    close_m = f"<!-- /AUTO:{name} -->"
    i = template.find(open_m)
    j = template.find(close_m)
    assert i != -1 and j != -1 and i < j, f"markers for {name} missing"
    return template[:i + len(open_m)] + "\n" + body + "\n" + template[j:]


def main():
    reg = load_registry()
    rows = load_all()
    by_src = collections.defaultdict(list)
    for r in rows:
        by_src[r["source"]].append(r)
    src_order = [e["source"] for e in reg if e["source"] in by_src] + \
                [s for s in sorted(by_src) if s not in [e["source"] for e in reg]]
    with open(os.path.join(ROOT, "templates", "portal_template.html"), encoding="utf-8") as fh:
        template = fh.read()
    out = fill(template, by_src, src_order, reg)
    dst = os.path.join(ROOT, "docs", "index.html")
    with open(dst, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(out)
    print(f"wrote {dst}: {len(out)} bytes, sources={src_order}")


if __name__ == "__main__":
    main()