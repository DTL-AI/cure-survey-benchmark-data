#!/usr/bin/env python3
"""Regenerate docs/dataset/index.html (the public dataset portal) from every administration CSV in the repo.

Run:  python tools/build_portal.py
Inputs:  *.csv at repo root, data/*.csv submissions, dictionary/sources.json (registry of
         source labels/descriptions/respondent counts), templates/portal_template.html (the
         visual design, with AUTO markers around the computed regions).
Output:  docs/dataset/index.html

The portal page is a designed artifact: its look lives in templates/portal_template.html and is
only changed deliberately. The computed regions (stats cards, source cards, section inventory)
are refilled from the data on every run, and .github/workflows/portal-update.yml runs this on
every push that touches data or the registry. Charts inside the template are static by design;
extend them in the template when a new administration needs a new panel.
"""
import csv, html, json, os, collections, re, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
COLS = ["source", "section", "item", "item_key", "measure", "value", "n", "note"]


def load_registry():
    with open(os.path.join(ROOT, "dictionary", "sources.json"), encoding="utf-8") as fh:
        return json.load(fh)


def load_yamls():
    """simple key: value metadata YAMLs (no third-party parser): data/<source>.yaml"""
    out = {}
    d = os.path.join(ROOT, "data")
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not f.endswith(".yaml"):
            continue
        meta = {}
        for line in open(os.path.join(d, f), encoding="utf-8"):
            line = line.split("#", 1)[0].strip()
            m = re.match(r"^([a-z_]+):\s*(.*)$", line)
            if m:
                meta[m.group(1)] = m.group(2).strip().strip('"')
        out[meta.get("source", f[:-5])] = meta
    return out


def load_all():
    paths = sorted([os.path.join(ROOT, f) for f in os.listdir(ROOT) if f.endswith(".csv")]
                   + [os.path.join(ROOT, "data", f) for f in
                      (os.listdir(os.path.join(ROOT, "data"))
                       if os.path.isdir(os.path.join(ROOT, "data")) else []) if f.endswith(".csv")])
    rows = []
    src_files = {}
    for p in paths:
        with open(p, encoding="utf-8-sig", newline="") as fh:
            for r in csv.DictReader(fh):
                rows.append({k: (r.get(k) or "").strip() for k in COLS})
                src_files.setdefault((r.get("source") or "").strip(),
                                     os.path.relpath(p, ROOT).replace(os.sep, "/"))
    return rows, src_files


def hbar_svg(rows, series, maxv=5, width=800, label_w=320, top=26, bar_h=5, gap=3):
    """Flat horizontal grouped-bar chart; rows = [(label, [v per series])].
    Labels carry a <title> tooltip with the full item wording; value columns sit right of the plot."""
    s = len(series)
    val_area = 44 * s
    plot_x0, plot_x1 = label_w, width - val_area
    scale = (plot_x1 - plot_x0) / float(maxv)
    rh = s * bar_h + (s - 1) * gap + 8
    height = top + rh * len(rows) + 8
    out = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="'
           + html.escape(" vs ".join(n for n, _ in series)) + '">']
    for k in range(int(maxv) + 1):
        x = plot_x0 + k * scale
        out.append(f'<line x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{height-8}" class="grid"/>')
        out.append(f'<text x="{x:.1f}" y="{height-8}" class="v" text-anchor="middle">{k}</text>')
    for k, (name, _op) in enumerate(series):
        out.append(f'<text x="{plot_x1 + 16 + k*44}" y="14" class="h">{html.escape(name)}</text>')
    for i, (label, vals) in enumerate(rows):
        y = top + i * rh
        disp = label if len(label) <= 52 else label[:49] + "…"
        out.append(f'<text x="{label_w-8}" y="{y+rh/2+3}" text-anchor="end" class="l">'
                   f'<title>{html.escape(label)}</title>{html.escape(disp)}</text>')
        for k, (_name, op) in enumerate(series):
            v = vals[k] if k < len(vals) else 0
            w = max(0.0, v * scale)
            out.append(f'<rect x="{plot_x0}" y="{y+4+k*(bar_h+gap):.1f}" width="{w:.1f}" '
                       f'height="{bar_h}" fill="var(--acc)" opacity="{op}" rx="2">'
                       f'<title>{html.escape(series[k][0])}: {v}</title></rect>')
            out.append(f'<text x="{plot_x1+16+k*44}" y="{y+rh/2+3}" class="v">{v:.2f}</text>')
    out.append("</svg>")
    return "".join(out)


def item_labels(by_src):
    """(section, item_key) -> first published item wording (benchmark order preferred)"""
    out = {}
    for src in ("benchmark", "yan_2026_tsu"):
        for r in by_src.get(src, []):
            out.setdefault((r["section"], r["item_key"]), r["item"])
    return out


def mean_of(by_src, src, section, measure):
    out = collections.OrderedDict()
    for r in by_src.get(src, []):
        if r["section"] == section and r["measure"] == measure and r["value"]:
            out.setdefault(r["item_key"], []).append(float(r["value"]))
    return collections.OrderedDict((k, sum(v) / len(v)) for k, v in out.items())


def chart_panels(by_src, reg):
    panels = []
    lab = {e["source"]: html.unescape(e["label"]) for e in reg}
    il = item_labels(by_src)
    # P1 attitudes pre/post, benchmark vs Yan
    a_b, a_y = mean_of(by_src, "benchmark", "attitudes", "pre_mean"), mean_of(by_src, "yan_2026_tsu", "attitudes", "pre_mean")
    a_bp, a_yp = mean_of(by_src, "benchmark", "attitudes", "post_mean"), mean_of(by_src, "yan_2026_tsu", "attitudes", "post_mean")
    keys = list(a_b) or list(a_bp)
    rows = [(il.get(("attitudes", k), k), [v if v is not None else 0 for v in
            (a_b.get(k), a_bp.get(k), a_y.get(k, 0), a_yp.get(k, 0))]) for k in keys]
    panels.append(("Attitudes: pre &rarr; post mean (0&ndash;5)",
                   hbar_svg(rows, [("B-pre", .5), ("B-post", .95), ("Y-pre", .5), ("Y-post", .95)])))
    # P2 stem intent percent pre/post per source
    srows = []
    for src in by_src:
        pre, post = mean_of(by_src, src, "stem_intent", "pre_percent"), mean_of(by_src, src, "stem_intent", "post_percent")
        if pre or post:
            srows.append((lab.get(src, src), [sum(pre.values()) / len(pre) if pre else 0,
                                              sum(post.values()) / len(post) if post else 0]))
    if srows:
        panels.append(("STEM intent: pre &rarr; post percent, by source", hbar_svg(srows, [("pre", .5), ("post", .95)], maxv=100)))
    # P3 learning gains CURE vs SURE cohort means (benchmark)
    cg, sg = mean_of(by_src, "benchmark", "learning_gains", "cure_mean"), mean_of(by_src, "benchmark", "learning_gains", "sure_mean")
    gkeys = list(cg) or list(sg)
    if gkeys:
        rows = [(il.get(("learning_gains", k), k), [cg.get(k, 0), sg.get(k, 0)]) for k in gkeys]
        panels.append(("Learning gains: CURE vs SURE cohort means (benchmark)", hbar_svg(rows, [("CURE", .95), ("SURE", .5)])))
    # P4 overall post means, benchmark vs Yan
    ob, oy = mean_of(by_src, "benchmark", "overall", "post_mean"), mean_of(by_src, "yan_2026_tsu", "overall", "post_mean")
    okeys = list(ob) or list(oy)
    if okeys:
        rows = [(il.get(("overall", k), k), [ob.get(k, 0), oy.get(k, 0)]) for k in okeys]
        panels.append(("Overall post-course means, benchmark vs Yan", hbar_svg(rows, [("benchmark", .95), ("yan", .5)])))
    return panels


def source_table(by_src, reg, yamls):
    rows = ['<table><tr><th>source</th><th>administration</th><th>type / discipline</th><th>term</th>'
            '<th>N</th><th>rows</th><th>sections</th></tr>']
    for e in reg:
        s = e["source"]
        if s not in by_src:
            continue
        meta = yamls.get(s, {})
        rows.append(f"<tr><td><code>{s}</code></td><td>{html.unescape(e['label'])}</td>"
                    f"<td>{html.escape(meta.get('institution_type', ''))} &middot; {html.escape(meta.get('discipline', ''))}</td>"
                    f"<td>{html.escape(meta.get('term', ''))}</td>"
                    f"<td>{meta.get('n_pre', '')}&nbsp;/&nbsp;{meta.get('n_post', '')}</td>"
                    f"<td>{len(by_src[s])}</td><td>{len({r['section'] for r in by_src[s]})}</td></tr>")
    rows.append("</table>")
    return "".join(rows)


def fill(template, by_src, src_order, reg, yamls, src_files):
    RAW = "https://github.com/DTL-AI/cures/raw/main/"
    BLOB = "https://github.com/DTL-AI/cures/blob/main/"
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
        rel = src_files.get(s, "")
        links = ""
        if rel:
            links = (f'<p style="margin:10px 0 0;font-size:13px">Download: '
                     f'<a href="{RAW}{rel}">CSV</a> &middot; '
                     f'<a href="{BLOB}{rel[:-4]}.yaml">provenance YAML</a> &middot; '
                     f'<a href="{BLOB}{rel}">view on GitHub</a></p>')
        cards.append(f'<div class="card"><span class="tag">SOURCE: {s.upper()}</span>'
                     f'<h3>{label}</h3>\n<p class="sub">{desc} &middot;\n'
                     f'{len(rs)} rows across {secs} sections.</p>{links}</div>')
    cards.append("</div>")
    template = swap(template, "sourcecards", "\n".join(cards))
    # --- block means at a glance ---
    def blkmean(s, section, measures):
        for m in measures:
            cells = {}
            for r in by_src[s]:
                if r["section"] == section and r["measure"] == m and r["value"]:
                    try:
                        cells[r["item_key"] or r["item"]] = float(r["value"])
                    except ValueError:
                        pass
            if cells:
                return f"{sum(cells.values()) / len(cells):.2f}"
        return "&mdash;"
    bcols = [("attitudes", "attitudes pre", ["pre_mean"]),
             ("attitudes", "attitudes post", ["post_mean"]),
             ("course_elements", "elements pre-exp", ["pre_experience_mean"]),
             ("course_elements", "elements post-gain", ["post_gain_mean"]),
             ("learning_gains", "learning gains", ["cure_mean", "post_mean"]),
             ("overall", "overall post", ["post_mean"])]
    bm = ['<table><tr><th>source</th>' + "".join(f"<th>{lab}</th>" for _, lab, _ in bcols) + "</tr>"]
    for e in reg:
        s = e["source"]
        if s not in by_src:
            continue
        bm.append(f'<tr><td><code>{s}</code></td>'
                  + "".join(f"<td>{blkmean(s, sec, ms)}</td>" for sec, _, ms in bcols) + "</tr>")
    bm.append("</table>")
    bm.append('<p class="sub" style="margin-top:10px">Mean of per-item means of the published '
              'aggregate values (all 1&ndash;5 scales). &ldquo;pre&rdquo;/&ldquo;pre-exp&rdquo; columns are '
              'experience/attitude ratings, &ldquo;post-gain&rdquo; and &ldquo;learning gains&rdquo; are '
              'gain ratings; learning gains = <code>cure_mean</code> for the benchmark '
              '(CURE-cohort mean) and <code>post_mean</code> for single-cohort sources. '
              'Blank = block not collected (see source table above).</p>')
    template = swap(template, "blockmeans", "\n".join(bm))
    # --- inventory ---
    inv = ['<div class="scroll"><table><tr><th>section</th>' + "".join(f"<th>{s} items</th>" for s in src_order)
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
    inv.append("</table></div>")
    inv.append('<p class="sub" style="margin-top:14px">Source-only sections:</p>')
    inv.append('<div class="scroll"><table><tr><th>section</th><th>source</th><th>items</th><th>rows</th></tr>')
    for s in src_order:
        shared_secs = {k[0] for k, ss in present.items() if len(ss) >= 2}
        for sec in sorted({r["section"] for r in by_src[s]} - shared_secs):
            rs = [r for r in by_src[s] if r["section"] == sec]
            inv.append(f"<tr><td><code>{sec}</code></td><td>{s}</td>"
                       f"<td>{len({r['item_key'] for r in rs})}</td><td>{len(rs)}</td></tr>")
    inv.append("</table></div>")
    template = swap(template, "inventory", "\n".join(inv))
    # --- source comparison table ---
    template = swap(template, "sourcetable", source_table(by_src, reg, yamls))
    # --- chart panels (computed, so new administrations appear automatically) ---
    cards = []
    for title, svg in chart_panels(by_src, reg):
        cards.append(f'<div class="card"><h3>{title}</h3>{svg}</div>')
    template = swap(template, "charts", "\n".join(cards))
    # --- footer build stamp ---
    stamp = (f"Portal regenerated {datetime.date.today().isoformat()} from "
             f"{sum(len(v) for v in by_src.values()):,} rows across {len(by_src)} sources "
             f"by tools/build_portal.py (static SVG charts, no external libraries).")
    template = swap(template, "updated", f"<p>{stamp}</p>")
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
    yamls = load_yamls()
    rows, src_files = load_all()
    by_src = collections.defaultdict(list)
    for r in rows:
        by_src[r["source"]].append(r)
    src_order = [e["source"] for e in reg if e["source"] in by_src] + \
                [s for s in sorted(by_src) if s not in [e["source"] for e in reg]]
    with open(os.path.join(ROOT, "templates", "portal_template.html"), encoding="utf-8") as fh:
        template = fh.read()
    out = fill(template, by_src, src_order, reg, yamls, src_files)
    dst = os.path.join(ROOT, "docs", "dataset", "index.html")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(out)
    print(f"wrote {dst}: {len(out)} bytes, sources={src_order}")


if __name__ == "__main__":
    main()