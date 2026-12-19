#!/usr/bin/env python3
# Regeneration commits made by .github/workflows/portal-update.yml are authored as DTL-Bot.
"""Regenerate docs/dataset/index.html (the public dataset portal) from every administration CSV in the repo.

Run:  python tools/build_portal.py
Inputs:  *.csv at repo root, data/*.csv submissions, dictionary/sources.json (registry of
         source labels/descriptions/respondent counts), templates/portal_template.html (the
         visual design, with AUTO markers around the computed regions).
Output:  docs/dataset/index.html

The portal page is a designed artifact: its look lives in templates/portal_template.html and is
only changed deliberately. The computed regions (stats cards, source cards, section inventory)
are refilled from the data on every run, and .github/workflows/portal-update.yml runs this on
every push that touches data or the registry. Chart panels are computed from the data on every
run, so a new administration appears in the charts automatically (uncollected measures render
as an em dash).
"""
import csv, html, json, os, collections, re, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
COLS = ["source", "section", "item", "item_key", "measure", "value", "n", "note"]
RAW = "https://github.com/DTL-AI/cures/raw/main/"
BLOB = "https://github.com/DTL-AI/cures/blob/main/"


def hyph(v):
    """registry/YAML range dashes render as hyphens in the portal (lint: no dashes in copy)"""
    return v.replace("\u2013", "-").replace("\u2014", "-") if isinstance(v, str) else v


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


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
    val_area = 52 * s
    plot_x0, plot_x1 = label_w, width - val_area
    scale = (plot_x1 - plot_x0) / float(maxv)
    rh = s * bar_h + (s - 1) * gap + 8
    height = top + rh * len(rows) + 16  # room below the last bar for tick labels
    out = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="'
           + html.escape(" vs ".join(n for n, _ in series)) + '">']
    step = 1 if maxv <= 10 else (20 if maxv <= 100 else 50)
    for k in range(0, int(maxv) + 1, step):
        x = plot_x0 + k * scale
        out.append(f'<line x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{height-8}" class="grid"/>')
        out.append(f'<text x="{x:.1f}" y="{height-8}" class="v" text-anchor="middle">{k}</text>')
    for k, (name, _op) in enumerate(series):
        out.append(f'<text x="{plot_x1 + 16 + k*52}" y="14" class="h">{html.escape(name)}</text>')
    for i, (label, vals) in enumerate(rows):
        y = top + i * rh
        disp = label if len(label) <= 52 else label[:49] + "…"
        out.append(f'<text x="{label_w-8}" y="{y+rh/2+3}" text-anchor="end" class="l">'
                   f'<title>{html.escape(label)}</title>{html.escape(disp)}</text>')
        for k, (_name, op) in enumerate(series):
            v = vals[k] if k < len(vals) else None
            if v is None:
                out.append(f'<text x="{plot_x1+16+k*52}" y="{y+rh/2+3}" class="v">n/c</text>')
                continue
            w = max(0.0, v * scale)
            out.append(f'<rect x="{plot_x0}" y="{y+4+k*(bar_h+gap):.1f}" width="{w:.1f}" '
                       f'height="{bar_h}" fill="var(--acc)" opacity="{op}" rx="2">'
                       f'<title>{html.escape(series[k][0])}: {v}</title></rect>')
            out.append(f'<text x="{plot_x1+16+k*52}" y="{y+rh/2+3}" class="v">{v:.2f}</text>')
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
    """One panel per comparison, computed across EVERY source (not a hardcoded pair).
    Missing measures render as an em dash, so uncollected blocks stay honest."""
    panels = []
    lab = {e["source"]: hyph(html.unescape(e["label"])) for e in reg}
    il = item_labels(by_src)
    order = [e["source"] for e in reg if e["source"] in by_src]

    def avg(d):
        return sum(d.values()) / len(d) if d else None

    def per_source_pair(section, m1, m2):
        rows = []
        for s in order:
            a = avg(mean_of(by_src, s, section, m1))
            b = avg(mean_of(by_src, s, section, m2))
            if a is not None or b is not None:
                rows.append((lab.get(s, s), [a, b]))
        return rows

    rows = per_source_pair("attitudes", "pre_mean", "post_mean")
    if rows:
        panels.append(("Attitudes: pre &rarr; post mean, by source (0-5)",
                       hbar_svg(rows, [("pre", .5), ("post", .95)])))
    rows = per_source_pair("course_elements", "pre_experience_mean", "post_mean")
    if rows:
        panels.append(("Course elements: pre-existing experience &rarr; post-course rating (0-5)",
                       hbar_svg(rows, [("pre-exp", .5), ("post", .95)])))
    rows = per_source_pair("stem_intent", "pre_percent", "post_percent")
    if rows:
        panels.append(("STEM intent: pre &rarr; post percent, by source",
                       hbar_svg(rows, [("pre", .5), ("post", .95)], maxv=100)))
    cg = mean_of(by_src, "benchmark", "learning_gains", "cure_mean")
    sg = mean_of(by_src, "benchmark", "learning_gains", "sure_mean")
    gkeys = list(cg) or list(sg)
    if gkeys:
        rows = [(il.get(("learning_gains", k), k), [cg.get(k), sg.get(k)]) for k in gkeys]
        panels.append(("Learning gains: CURE vs SURE cohort means (benchmark only)",
                       hbar_svg(rows, [("CURE", .95), ("SURE", .5)])))
    rows = []
    for s in order:
        v = avg(mean_of(by_src, s, "overall", "post_mean"))
        if v is not None:
            rows.append((lab.get(s, s), [v]))
    if len(rows) > 1:
        panels.append(("Overall post-course mean rating, by source (0-5)",
                       hbar_svg(rows, [("post", .95)])))
    return panels


def source_table(by_src, reg, yamls, src_files):
    rows = ['<div class="scroll"><table><tr><th>source</th><th>administration</th><th>type / discipline</th><th>term</th>'
            '<th>N</th><th>rows</th><th>sections</th></tr>']
    for e in reg:
        s = e["source"]
        if s not in by_src:
            continue
        meta = yamls.get(s, {})
        rel = src_files.get(s, "")
        slug = f'<a href="{BLOB}{rel}"><code>{s}</code></a>' if rel else f"<code>{s}</code>"
        rows.append(f"<tr><td>{slug}</td><td>{hyph(html.unescape(e['label']))}</td>"
                    f"<td>{hyph(html.escape(meta.get('institution_type', '')))} &middot; {hyph(html.escape(meta.get('discipline', '')))}</td>"
                    f"<td>{hyph(html.escape(meta.get('term', '')))}</td>"
                    f"<td>{meta.get('n_pre', '')}&nbsp;/&nbsp;{meta.get('n_post', '')}</td>"
                    f"<td>{len(by_src[s])}</td><td>{len({r['section'] for r in by_src[s]})}</td></tr>")
    rows.append("</table></div>")
    return "".join(rows)


SECNAMES = {"attitudes": "Attitudes toward science",
            "course_elements": "Course elements",
            "learning_gains": "Learning gains",
            "stem_intent": "STEM intent (percent)",
            "reasons": "Reasons for enrolling",
            "overall": "Course overall",
            "degree_aspirations": "Degree aspirations"}
MEAS_NAME = {"post_mean": "post", "pre_mean": "pre",
             "post_gain_mean": "post",  # legacy name = post-course rating (course elements)
             "cure_mean": "post",       # benchmark learning-gains CURE-cohort mean: the same
                                        # post-course gain rating under its cohort name;
                                        # sure_mean is the comparison cohort, never a time point
             "pre_percent": "pre",      # percent-scale sections (STEM intent, degree
             "post_percent": "post"}    # aspirations): same two time points, 0-100 axis


def compare_island(reg, by_src, src_order):
    """JSON island for the client-side 'compare any two' tool. The join key is
    section + item_key, the same contract the quickstart documents, so any two
    sources can be diffed item by item in the browser."""
    lab = {e["source"]: hyph(html.unescape(e["label"])) for e in reg}
    items, secs = {}, []
    for s in src_order:
        for r in by_src.get(s, []):
            m = MEAS_NAME.get(r["measure"])
            v = fnum(r["value"])
            if not m or v is None or not r["item_key"]:
                continue  # rows without item_key cannot cross-source join
            sec = r["section"]
            it = items.setdefault((sec, r["item_key"]), {"label": hyph(r["item"]),
                                                         "sec": sec, "v": {}})
            if sec not in secs:
                secs.append(sec)
            n = fnum(r["n"])
            it["v"].setdefault(s, {})[m] = [round(v, 2)] + ([int(n)] if n else [])
    island = {"sources": [{"slug": s, "label": lab.get(s, s)} for s in src_order
                          if s in by_src],
              "sections": [{"name": x, "title": SECNAMES.get(x, x)} for x in secs],
              "items": [{"sec": it["sec"], "label": it["label"], "v": it["v"]}
                        for it in items.values()]}
    blob = json.dumps(island, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return ('<script id="cures-compare" type="application/json">' + blob + "</script>")


TL = {  # collection spans curated from each source YAML `term`; None start = single-term dot
    "allegheny_national_2014_2017": (2014.2, 2017.3, "nat", "First-year seminar, Allegheny College"),
    "allegheny_fsbio201": (2014.2, 2017.3, "inst", "First-year seminar subset"),
    "cure_national_2014_15": (2014.41, 2015.02, "nat", "Grinnell CURE surveys"),
    "loyola_md_bl322_fall2014": (None, 2014.65, "inst", "Institutional report"),
    "benchmark": (2015.0, 2018.4, "nat", "Grinnell administration window"),
    "mcc_protein_cure": (None, 2022.85, "unq", "Collection dates not stated, deposited Nov 2022"),
    "yan_2026_tsu": (2023.6, 2024.3, "inst", "Five courses, Yan et al. 2026"),
    "morgan_fall2026_ce": (None, 2026.72, "inst", "Jiang administration"),
}
TL_Y0, TL_Y1 = 2013.8, 2027.4


def timeline_rows(reg, src_order):
    """Static rows for the administrations timeline; the axis and grid live in
    the template, only the rows depend on the registry."""
    lab = {e["source"]: hyph(html.unescape(e["label"])) for e in reg}
    nmap = {e["source"]: e.get("n_respondents") for e in reg}

    def pos(y):
        return round((y - TL_Y0) / (TL_Y1 - TL_Y0) * 100, 2)
    out = []
    for src in sorted(src_order, key=lambda s: TL.get(s, (9999,))[0] or TL.get(s, (0, 9999))[1]):
        span = TL.get(src)
        if not span:
            print("timeline: no span curated for", src, "skipping")
            continue
        a, b, kind, sub = span
        label = html.escape(lab.get(src, src))
        n = nmap.get(src)
        num = f"{n:,}" if n else ""
        if a is None:
            glyph = "?" if kind == "unq" else ""
            mark = f'<div class="tl-dot {kind}" style="left:{pos(b)}%">{glyph}</div>'
        else:
            mark = f'<div class="tl-bar {kind}" style="left:{pos(a)}%;width:{round(pos(b)-pos(a),2)}%"></div>'
        out.append(f'<div class="tl-row"><div class="tl-lbl">{label}<small>{sub}</small></div>'
                   f'<div class="tl-track" title="{num} respondents">{mark}</div>'
                   f'<div class="tl-n">{num}</div></div>')
    return "\n".join(out)


def fill(template, by_src, src_order, reg, yamls, src_files):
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
    for big, lab in [(str(len(src_order)), "administrations &amp; national snapshots"),
                     (f"{total_rows:,}", "rows in the shared schema"),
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
        label = hyph(html.unescape(e["label"]))
        # registry descriptions use " · " between clauses; the portal lint flags
        # middle-dot meta strings, so render them as plain sentences
        desc = hyph(html.unescape(e["description"])).replace(" \u00b7 ", ". ")
        rel = src_files.get(s, "")
        links = ""
        if rel:
            try:
                size = f" ({os.path.getsize(os.path.join(ROOT, rel)) / 1024:.1f} KB)"
            except OSError:
                size = ""
            links = (f'<p style="margin:12px 0 0;font-size:13px">Download: '
                     f'<a href="{RAW}{rel}">csv{size}</a>, '
                     f'<a href="{BLOB}{rel[:-4]}.yaml">provenance YAML</a>, '
                     f'<a href="{BLOB}{rel}">view on GitHub</a></p>')
        cards.append(f'<div class="card"><h3>{label}</h3>\n<p class="sub">{desc} &middot;\n'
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
        return "n/c"
    bcols = [("attitudes", "attitudes pre", ["pre_mean"]),
             ("attitudes", "attitudes post", ["post_mean"]),
             ("course_elements", "elements pre-exp", ["pre_experience_mean"]),
             ("course_elements", "elements post", ["post_mean"]),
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
    bm.append('<p class="sub" style="margin-top:12px">Mean of per-item means of the published '
              'aggregate values (all 1-5 scales). &ldquo;pre&rdquo;/&ldquo;pre-exp&rdquo; columns are '
              'experience/attitude ratings, &ldquo;post-gain&rdquo; and &ldquo;learning gains&rdquo; are '
              'gain ratings; learning gains = <code>cure_mean</code> for the benchmark '
              '(CURE-cohort mean) and <code>post_mean</code> for single-cohort sources. '
              'Blank = block not collected (see source table above).</p>')
    template = swap(template, "blockmeans", "\n".join(bm))
    # --- inventory ---
    inv = ['<div class="scroll"><table><tr><th>section</th>' + "".join(f"<th>{s} items</th>" for s in src_order)
           + "<th>measures</th></tr>"]
    for sec in sorted({r["section"] for r in sum(by_src.values(), [])}):
        cells = []
        msets = []
        for s in src_order:
            rs = [r for r in by_src[s] if r["section"] == sec]
            cells.append(f"<td>{len({r['item_key'] for r in rs})}</td>" if rs else "<td>n/c</td>")
            ms = sorted({r["measure"] for r in rs})
            msets.append(", ".join(ms) if ms else "")
        # measures: union across sources (per-source nuance lives in the README dictionary;
        # per-source item coverage is visible in the count columns)
        allm = sorted({m.strip() for mset in msets for m in mset.split(",") if m.strip()})
        mstr = ", ".join(allm) if allm else "n/c"
        inv.append(f"<tr><td><code>{sec}</code></td>" + "".join(cells)
                   + f"<td class='mono'>{mstr}</td></tr>")
    inv.append("</table></div>")
    inv.append('<p class="sub" style="margin-top:16px">Source-only sections:</p>')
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
    template = swap(template, "sourcetable", source_table(by_src, reg, yamls, src_files))
    # --- chart panels (computed, so new administrations appear automatically) ---
    cards = []
    for title, svg in chart_panels(by_src, reg):
        cards.append(f'<div class="card"><h3>{title}</h3>{svg}</div>')
    template = swap(template, "charts", "\n".join(cards))
    # --- compare any two: JSON island consumed by the page script ---
    template = swap(template, "compare", compare_island(reg, by_src, src_order))
    # --- administrations timeline rows ---
    template = swap(template, "timeline", timeline_rows(reg, src_order))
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