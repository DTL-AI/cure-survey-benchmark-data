#!/usr/bin/env python3
"""Map a Google Forms or Microsoft Forms export CSV onto the survey schema.

Google Forms response export: first column "Timestamp", then one column per
question whose header is the question text (may contain newlines/brackets).
Microsoft Forms workbook export: "Start of response"/"End of response" columns
plus one column per question with the question title as the header.

Header texts are matched to canonical item_keys by similarity against the
generated spec (survey/tools/build_spec.py output), so wording drift between
a duplicated template and the canonical instrument is absorbed; columns that
match nothing are reported for review instead of being silently dropped.

Output: one schema-1 response JSON per CSV row (the shape
survey/tools/responses_to_administration.py consumes with --in <folder>).

Usage:
  python survey/tools/forms_csv_to_responses.py --csv export.csv --form pre \
      --course morgan_spring2027 --term "Spring 2027" --outdir responses_dir
"""
import argparse
import csv
import difflib
import io
import json
import os
import re
import sys


def norm(s):
    return re.sub(r"\s+", " ", (s or "").strip().lower())


def load_spec(path):
    with open(path, encoding="utf-8-sig") as fh:
        return json.load(fh)


def question_index(spec, form):
    """All (section, item_key, question_text) for one form mode."""
    out = []
    sections = spec["sections"]
    want = ["attitudes", "course_elements"]
    if form == "post":
        want += ["learning_gains", "overall"]
    for sec in want:
        block = sections.get(sec) or {}
        items = block.get("items") or block.get("questions") or []
        for it in items:
            text = it.get("question") or it.get("text") or it.get("title") or ""
            key = it.get("item_key") or it.get("key")
            out.append((sec, key, text))
    stem = spec.get("stem_intent") or {}
    if stem:
        out.append(("stem_intent", "choice", stem.get("question", "")))
    link = spec.get("linking") or {}
    if isinstance(link, dict):
        sub = link.get(form)
        if isinstance(sub, dict):
            link_text = sub.get("question") or sub.get("text") or sub.get("prompt") or ""
        else:
            link_text = link.get("question") or link.get("text") or link.get("prompt") or ""
    return out, link_text


def match_header(header, index, link_text, threshold=0.62):
    h = norm(header)
    if not h:
        return None
    if link_text and norm(link_text) and difflib.SequenceMatcher(
            None, h, norm(link_text)).ratio() >= threshold:
        return ("__link__", None)
    best, best_score = None, 0.0
    for sec, key, text in index:
        score = difflib.SequenceMatcher(None, h, norm(text)).ratio()
        if score > best_score:
            best, best_score = (sec, key), score
    return best if best_score >= threshold else None


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--csv", action="append", required=True,
                    help="Forms export CSV (repeatable)")
    ap.add_argument("--form", choices=["pre", "post"], required=True)
    ap.add_argument("--course", default="unknown")
    ap.add_argument("--term", default="unknown")
    ap.add_argument("--spec", default="docs/survey/spec/core_items.json")
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--min-ratio", type=float, default=0.62)
    a = ap.parse_args()

    spec = load_spec(a.spec)
    index, link_text = question_index(spec, a.form)
    os.makedirs(a.outdir, exist_ok=True)

    written, unmatched, mapped_log = 0, [], []
    for path in a.csv:
        with open(path, encoding="utf-8-sig", newline="") as fh:
            reader = csv.reader(fh)
            header = next(reader, None)
            if not header:
                continue
            col_map = {}
            for i, col in enumerate(header):
                m = match_header(col, index, link_text, a.min_ratio)
                if m:
                    col_map[i] = m
                    mapped_log.append((col.strip()[:60], m))
                else:
                    low = norm(col)
                    if low in ("timestamp", "start of response", "end of response",
                               "score", "completion percentage", "your email address"):
                        continue  # platform metadata, not instrument data
                    unmatched.append(col.strip())
            for row in reader:
                if not any(cell.strip() for cell in row):
                    continue
                answers = {}
                link_sentence = ""
                submitted = ""
                for i, cell in enumerate(row):
                    if i >= len(header):
                        break
                    m = col_map.get(i)
                    if m is None:
                        continue
                    if m == ("__link__", None):
                        link_sentence = cell.strip()
                        continue
                    sec, key = m
                    answers[f"{sec}::{key}"] = cell.strip()
                for i, col in enumerate(header):
                    if norm(col) in ("timestamp", "end of response"):
                        submitted = row[i].strip()
                doc = {"schema": 1, "form": a.form, "course": a.course,
                       "term": a.term, "started": submitted, "submitted": submitted,
                       "link_sentence": link_sentence, "answers": answers}
                written += 1
                with open(os.path.join(a.outdir, f"{a.form}_{written:05d}.json"),
                          "w", encoding="utf-8") as out:
                    json.dump(doc, out)

    print(f"mapped columns: {len(mapped_log)} | responses written: {written} -> {a.outdir}")
    if unmatched:
        uniq = sorted(set(unmatched))
        print(f"UNMATCHED columns needing review ({len(uniq)}):")
        for u in uniq[:20]:
            print("  -", u[:100])
        if len(uniq) > 20:
            print(f"  ... and {len(uniq) - 20} more")
    return 0 if written else 1


if __name__ == "__main__":
    sys.exit(main())