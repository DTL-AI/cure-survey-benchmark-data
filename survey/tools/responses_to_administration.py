#!/usr/bin/env python3
"""Turn collected survey responses into a publishable aggregate administration.

Reads the merged JSON exported from the survey app (admin view, or a folder of
individual response files) and writes a long-format administration CSV plus a
sibling YAML, in the exact shape tools/validate_administration.py accepts.

Only aggregates are written. Row-level responses (including the linking
sentence, a natural-language quasi-identifier) are never copied into the
output; keep the raw export outside the repository.

Usage:
  python3 survey/tools/responses_to_administration.py \
      --in survey_responses.json \
      --source morgan_spring2027_ce --term "Spring 2027" \
      --institution "Morgan State University" --discipline "civil engineering CURE" \
      --course-level "freshman introductory course" --contact you@morgan.edu \
      --outdir data

Then: python3 tools/validate_administration.py data/<source>.csv
"""
import argparse
import csv
import json
import os
import re
import sys
from collections import Counter, defaultdict

SPEC = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                    "docs", "survey", "spec", "core_items.json")

SECTIONS = ("attitudes", "course_elements", "learning_gains", "overall")


def norm_link(s):
    """Paper-rule normalization: alphanumeric-only, casefolded (the rung that
    reproduced the Fall-26 15-pair count)."""
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def answers_by_item(resp):
    """{'section': {item_key: value}} with stem_intent mapped to canonical keys."""
    out = defaultdict(dict)
    for name, val in resp["answers"].items():
        sec, _, key = name.partition("::")
        if sec == "stem_intent":
            out["stem_intent"][key] = val  # value is the verbatim option text
        else:
            out[sec][key] = int(val)
    return out


def mean(xs):
    return round(sum(xs) / len(xs), 2) if xs else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="src", default=None,
                    help="merged JSON array, or a directory of response JSON files")
    ap.add_argument("--gsheet", dest="gsheet", default=None,
                    help="CSV export of the Apps Script collector sheet (the sheet's "
                         "'File > Download > CSV' or exported URL); rows with a "
                         "response_json column are parsed")
    ap.add_argument("--source", required=True, help="administration stem (snake_case)")
    ap.add_argument("--term", required=True)
    ap.add_argument("--institution", required=True)
    ap.add_argument("--discipline", required=True,
                    help="e.g. \"civil engineering CURE\" (validator requires it)")
    ap.add_argument("--course-level", dest="level", required=True,
                    help="e.g. \"freshman introductory course\" (validator requires it)")
    ap.add_argument("--contact", default=None)
    ap.add_argument("--instrument", default="standard CURE survey blocks via the CURESuite online instrument")
    ap.add_argument("--outdir", default="data")
    a = ap.parse_args()

    spec = json.load(open(SPEC))
    texts = {s: {i["item_key"]: i["text"] for i in spec["sections"][s]["items"]}
             for s in SECTIONS}
    stem_opts = {o: k for o, k in zip(spec["stem_intent"]["options"],
                                      spec["stem_intent"]["option_keys"])}
    opt_keys = set(spec["stem_intent"]["option_keys"])

    if bool(a.src) == bool(a.gsheet):
        sys.exit("give exactly one of --in or --gsheet")
    if a.gsheet:
        import csv as _csv
        responses = []
        with open(a.gsheet, newline="", encoding="utf-8-sig") as fh:
            rd = _csv.DictReader(fh)
            jcol = next((c for c in rd.fieldnames or []
                         if c.strip().lower() == "response_json"), None)
            if not jcol:
                sys.exit("gsheet CSV has no 'response_json' column")
            for row in rd:
                try:
                    responses.append(json.loads(row[jcol]))
                except (json.JSONDecodeError, TypeError):
                    pass  # header rows pasted by hand, test junk
    else:
        raw = a.src
        if os.path.isdir(raw):
            responses = [json.load(open(os.path.join(raw, f)))
                         for f in sorted(os.listdir(raw)) if f.endswith(".json")]
        else:
            responses = json.load(open(raw))
            if isinstance(responses, dict):
                responses = [responses]

    parsed = [(r["form"], answers_by_item(r), (r.get("link_sentence") or "").strip())
              for r in responses if r.get("schema") == 1]
    parsed = [p for p in parsed if p[0] in ("pre", "post")]
    if not parsed:
        sys.exit("no schema-1 responses found")

    def items_of(form, section):
        vals = defaultdict(list)
        for f, ans, _ in parsed:
            if f != form:
                continue
            for k, v in ans.get(section, {}).items():
                vals[k].append(v)
        return vals

    rows = []
    n_pre = sum(1 for f, _, _ in parsed if f == "pre")
    n_post = sum(1 for f, _, _ in parsed if f == "post")

    def add(section, key, measure, value, n, note=""):
        if value is None:
            return
        text = texts.get(section, {}).get(key, "")
        rows.append([a.source, section, text, key, measure, f"{value}", f"{n}", note])

    note = "Derived from individual-level de-identified responses collected with the CURESuite online instrument."

    # attitudes: pre_mean, post_mean
    for form, measure in (("pre", "pre_mean"), ("post", "post_mean")):
        vals = items_of(form, "attitudes")
        for key in texts["attitudes"]:
            col = vals.get(key, [])
            add("attitudes", key, measure, mean(col), len(col), note)

    # course elements: asked once, after the course; published as post_mean
    # (none..extensive) — the historical post_gain_mean name implied a gain
    # that the instrument never collected. pre_experience_mean is emitted
    # additionally when the pre form collected the course-elements experience
    # block.
    ce_pre, ce_post = items_of("pre", "course_elements"), items_of("post", "course_elements")
    has_pre_ce = any(ce_pre.values())
    for key in texts["course_elements"]:
        p, q = ce_pre.get(key, []), ce_post.get(key, [])
        if has_pre_ce and p:
            add("course_elements", key, "pre_experience_mean", mean(p), len(p), note)
        add("course_elements", key, "post_mean", mean(q), len(q), note)

    for form, measure in (("pre", "pre_mean"), ("post", "post_mean")):
        vals = items_of(form, "learning_gains")
        for key in texts["learning_gains"]:
            col = vals.get(key, [])
            add("learning_gains", key, measure, mean(col), len(col), note)

    vals = items_of("post", "overall")
    for key in texts["overall"]:
        col = vals.get(key, [])
        add("overall", key, "post_mean", mean(col), len(col), note)

    # stem intent: counts + percents (benchmark shape), per form. Denominator =
    # respondents who answered that form (the course's own wording defines who).
    stem_counts = {"pre": Counter(), "post": Counter()}
    for f, ans, _ in parsed:
        if f not in stem_counts:
            continue
        for _, v in ans.get("stem_intent", {}).items():
            key = stem_opts.get(v)
            if key:
                stem_counts[f][key] += 1
    for form in ("pre", "post"):
        stem_n = sum(stem_counts[form].values())
        if not stem_n:
            continue
        for key in spec["stem_intent"]["option_keys"]:
            c = stem_counts[form].get(key, 0)
            rows.append([a.source, "stem_intent", key, key, f"{form}_count",
                         str(c), str(stem_n), note])
            rows.append([a.source, "stem_intent", key, key, f"{form}_percent",
                         f"{round(100.0 * c / stem_n, 1)}", str(stem_n), note])

    if not rows:
        sys.exit("no answer data found in responses (empty export?)")

    os.makedirs(a.outdir, exist_ok=True)
    csv_path = os.path.join(a.outdir, f"{a.source}.csv")
    with open(csv_path, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["source", "section", "item", "item_key", "measure", "value", "n", "note"])
        w.writerows(rows)

    # matched pairs (aggregate count only; never the sentences themselves)
    pre_keys = Counter(norm_link(l) for f, _, l in parsed if f == "pre" and l.upper() != "NONE")
    post_keys = Counter(norm_link(l) for f, _, l in parsed if f == "post" and l.upper() != "NONE")
    pairs = sum(min(pre_keys[k], post_keys[k]) for k in pre_keys if k in post_keys)
    collisions = sum(1 for k, c in pre_keys.items() if c > 1)

    yaml_path = os.path.join(a.outdir, f"{a.source}.yaml")
    with open(yaml_path, "w") as fh:
        fh.write(f'''# Administration metadata for {a.source}.csv
source: {a.source}
institution_type: "{a.institution}"
''')
        if a.discipline:
            fh.write(f'discipline: "{a.discipline}"\n')
        if a.level:
            fh.write(f'course_level: "{a.level}"\n')
        fh.write(f'''term: "{a.term}"
instrument_version: "{a.instrument}"
irb_status: "exempt, 45 CFR 46.104(d) Category 2 (educational research); consent at administration (aggregated reporting only)"
n_pre: {n_pre}
n_post: {n_post}
license: "CC-BY-4.0"
''')
        if a.contact:
            fh.write(f'contact: "{a.contact}"\n')
        fh.write(f'''provenance: "{a.term} administration collected with the CURESuite online survey app; aggregates computed from individual-level de-identified responses (raw row-level export retained offline, not published)"
matched_pairs_note: >-
  {pairs} pre-post matched pairs recoverable from the respondent-written
  unique-sentence key under punctuation-insensitive matching
  ({collisions} pre-side key collision groups); row-level files are NOT
  published: the linking sentence is a natural-language quasi-identifier at
  course sizes, and consent promised aggregate reporting.
''')
    print(f"wrote {csv_path} ({len(rows)} rows) and {yaml_path}")
    print(f"n_pre={n_pre} n_post={n_post} matched_pairs={pairs}")
    print("next: python3 tools/validate_administration.py "
          f"{csv_path}\nthen register {a.source} in dictionary/sources.json and rebuild the portal.")


if __name__ == "__main__":
    main()
