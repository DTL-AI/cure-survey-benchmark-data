#!/usr/bin/env python3
"""Validate a community CURE-survey administration submission against the shared schema.

Usage: python tools/validate_administration.py data/<source>.csv [data/<source>.yaml ...]

Checks (all must pass; exit code 0 = valid):
  1. Column set is exactly: source, section, item, item_key, measure, value, n, note
  2. source matches ^[a-z][a-z0-9_]*$ and equals the CSV filename stem OR a source
     registered in dictionary/sources.json (seed files predate the registry rule)
  3. section is a canonical section in dictionary/items.json
  4. item_key is listed for that section in dictionary/items.json
  5. measure is an allowed measure for that section
  6. value: numeric (percent measures may carry a trailing %); *_mean measures
     must lie in [1, 5]; count measures >= 0
  7. n: blank (reported by the source only at cohort level — reported as a note)
     or a positive integer; malformed values fail
  8. no e-mail addresses or @-handles in any text column (de-identification gate)
  9. metadata YAML exists beside the CSV and carries the required keys
Institution-specific instrument blocks are NOT part of the shared schema; they belong in
the contributor's own repository/DOI (see CONTRIBUTING.md).
"""
import csv, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DICT = os.path.join(HERE, "..", "dictionary", "items.json")
SOURCES = os.path.join(HERE, "..", "dictionary", "sources.json")


def load_registry():
    """Source slugs registered in dictionary/sources.json (seed files use registry
    names that differ from their filename stems)."""
    try:
        with open(SOURCES, encoding="utf-8") as fh:
            return {s["source"] for s in json.load(fh)}
    except (OSError, KeyError, ValueError):
        return set()

COLS = ["source", "section", "item", "item_key", "measure", "value", "n", "note"]
SOURCE_RE = re.compile(r"^[a-z][a-z0-9_]*$")
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
HANDLE_RE = re.compile(r"@(?:twitter|x|linkedin|github)\.[a-z]+|@[A-Za-z0-9_]{4,}")

ALLOWED_MEASURES = {
    "attitudes": {"pre_mean", "pre_sd", "post_mean", "post_sd", "t", "d", "p"},
    "reasons": {"pre_mean", "pre_sd", "post_mean", "post_sd", "count_very_important", "count_moderate", "count_not_important"},
    "course_elements": {"pre_experience_mean", "pre_experience_sd", "post_gain_mean", "post_gain_sd", "post_mean", "post_sd"},
    "learning_gains": {"pre_mean", "post_mean", "post_sd", "cure_mean", "cure_sd", "sure_mean", "sure_sd"},
    "overall": {"pre_mean", "post_mean", "post_sd"},
    "stem_intent": {"pre_count", "pre_percent", "post_count", "post_percent"},
    "degree_aspirations": {"pre_count", "pre_percent", "post_count", "post_percent"},
    "declared_major_pre": {"count", "percent"},
    "declared_major_post": {"count", "percent"},
    "postgrad_plans_pre": {"count", "percent"},
    "postgrad_plans_post": {"count", "percent"},
    "demographics_gender_pre": {"count", "percent"},
    "demographics_ethnicity_pre": {"count", "percent"},
    "demographics_class_standing_pre": {"count", "percent"},
}


def fail(msgs, msg):
    msgs.append(msg)
    return len(msgs)


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    csv_path = argv[1]
    msgs = []
    registry = load_registry()
    with open(DICT, encoding="utf-8") as fh:
        dictionary = json.load(fh)
    sections = dictionary["sections"]
    stem = os.path.splitext(os.path.basename(csv_path))[0]
    with open(csv_path, encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        cols = reader.fieldnames or []
        if list(cols) != COLS:
            fail(msgs, f"column set is {cols}, expected {COLS}")
            print("\n".join(msgs))
            return 1
        rows = list(reader)
    if not rows:
        fail(msgs, "no data rows")
    seen_source = set()
    blank_n = 0
    for i, r in enumerate(rows, start=2):
        src = (r.get("source") or "").strip()
        if not SOURCE_RE.match(src):
            fail(msgs, f"line {i}: bad source '{src}'")
        if src != stem and src not in registry:
            fail(msgs, f"line {i}: source '{src}' is neither the filename stem "
                       f"'{stem}' nor registered in dictionary/sources.json")
        seen_source.add(src)
        sec = (r.get("section") or "").strip()
        if sec not in sections:
            fail(msgs, f"line {i}: section '{sec}' not canonical (see dictionary/items.json)")
            continue
        key = (r.get("item_key") or "").strip()
        if key not in sections[sec]["item_keys"]:
            fail(msgs, f"line {i}: item_key '{key}' not in dictionary for section '{sec}'")
        meas = (r.get("measure") or "").strip()
        allowed = ALLOWED_MEASURES.get(sec)
        if allowed and meas not in allowed:
            fail(msgs, f"line {i}: measure '{meas}' not allowed for section '{sec}' ({sorted(allowed)})")
        val = (r.get("value") or "").strip()
        pct = val.endswith("%") and "percent" in meas
        if pct:
            val = val[:-1]
        try:
            v = float(val)
        except ValueError:
            fail(msgs, f"line {i}: value '{val}' not numeric")
            v = None
        if v is not None:
            if meas.endswith("_mean") and not (1.0 <= v <= 5.0):
                fail(msgs, f"line {i}: mean value {v} outside [1,5]")
            if meas in ("count", "percent") and v < 0:
                fail(msgs, f"line {i}: count/percent value {v} negative")
        n = (r.get("n") or "").strip()
        if n == "":
            blank_n += 1
        elif not re.fullmatch(r"\d+", n) or int(n) <= 0:
            fail(msgs, f"line {i}: n '{n}' not a positive integer")
        for col in ("item", "note"):
            txt = r.get(col) or ""
            if EMAIL_RE.search(txt) or HANDLE_RE.search(txt):
                fail(msgs, f"line {i}: identifier-like text in '{col}' (de-identification gate)")
    # metadata YAML beside the CSV
    meta_path = os.path.join(os.path.dirname(csv_path), stem + ".yaml")
    if not os.path.exists(meta_path):
        fail(msgs, f"missing metadata file {meta_path}")
    else:
        import yaml  # PyYAML
        with open(meta_path, encoding="utf-8") as fh:
            meta = yaml.safe_load(fh) or {}
        required = ["source", "institution_type", "discipline", "course_level", "term",
                    "instrument_version", "irb_status", "n_pre", "n_post", "license"]
        for k in required:
            if k not in meta:
                fail(msgs, f"metadata missing required key '{k}'")
        if meta.get("source") not in tuple([stem]) + tuple(registry):
            fail(msgs, "metadata source must equal the CSV stem or a registered source")
        if meta.get("license") != "CC-BY-4.0":
            fail(msgs, "metadata license must be CC-BY-4.0")
    if msgs:
        print(f"FAIL ({len(msgs)} problem(s)):")
        for m in msgs:
            print("  -", m)
        return 1
    print(f"OK: {csv_path} valid ({len(rows)} rows, source='{next(iter(seen_source))}')")
    if blank_n:
        print(f"NOTE: {blank_n} row(s) with blank n (source reports n only at cohort level; "
              f"see dictionary/sources.json)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))