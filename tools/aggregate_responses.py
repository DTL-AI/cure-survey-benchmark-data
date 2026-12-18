#!/usr/bin/env python3
"""Aggregate individual respondent CSVs (exported by docs/instrument/) into the
shared-schema administration CSV the portal ingests.

Usage: python tools/aggregate_responses.py <individual.csv> [more.csv ...] [--out DIR]

For each source slug: group individual rows by (section, item_key, measure);
*_mean measures become the mean of individual values (rounded to 4 decimals),
n = respondent count. Output: <out>/<slug>.csv, schema-exact, ready for
tools/validate_administration.py and a contribution pull request.
"""
import csv, os, sys
from collections import defaultdict
from operator import itemgetter

COLS = ["source", "section", "item", "item_key", "measure", "value", "n", "note"]


def main(argv):
    out = "out/agg"
    args = [a for a in argv if a != "--out"]
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]
        args = [a for a in args if a != out]
    if not args:
        print(__doc__)
        return 2
    groups = defaultdict(list)
    rows_by_src = defaultdict(list)
    for path in args:
        with open(path, encoding="utf-8-sig") as fh:
            for r in csv.DictReader(fh):
                groups[(r["source"], r["section"], r["item_key"], r["measure"])].append(
                    (r["item"], r["value"], r["note"]))
    os.makedirs(out, exist_ok=True)
    written = []
    for (src, section, key, measure), rows in sorted(groups.items()):
        vals = [float(v) for _it, v, _n in rows if v not in ("", None)]
        if not vals:
            continue
        mean = sum(vals) / len(vals)
        item = rows[0][0]
        notes = sorted({n for _it, _v, n in rows if n})
        note = "aggregated from %d individual responses (tools/aggregate_responses.py); %s" % (
            len(vals), notes[0] if notes else "no paired-link codes")
        rows_by_src[src].append([src, section, item, key, measure, round(mean, 4), len(vals), note])
    for src, arows in sorted(rows_by_src.items()):
        dest = os.path.join(out, src + ".csv")
        with open(dest, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(COLS)
            w.writerows(sorted(arows, key=itemgetter(1, 3, 4)))
        written.append(dest)
        # metadata YAML skeleton beside the CSV (validator requires these keys);
        # the contributor fills irb_status / term / institution_type in the PR.
        import yaml
        ydest = os.path.join(out, src + ".yaml")
        meta = {"source": src, "institution_type": "community contribution (individual responses, aggregated)",
                "discipline": "multi", "course_level": "undergraduate",
                "term": "community collection window", "instrument_version": "shared CURE instrument v0",
                "irb_status": "CONTRIBUTOR MUST STATE IRB BASIS", "n_pre": 0, "n_post": 0,
                "license": "CC-BY-4.0",
                "note": "aggregated from individual browser responses; regenerate with tools/aggregate_responses.py"}
        with open(ydest, "w", encoding="utf-8") as fh:
            yaml.safe_dump(meta, fh, sort_keys=False)
        written.append(ydest)
    print("wrote %d administration CSV(s): %s" % (len(written), ", ".join(written)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))