#!/usr/bin/env python3
"""Generate the machine-readable survey spec from the canonical published data.

Item text is taken verbatim from data/benchmark_2015_2018_all_students.csv
(the canonical CURE survey wording already curated in this repository), so the
online form can never drift from the dataset's item_keys or wording.

Usage: python3 survey/tools/build_spec.py > docs/survey/spec/core_items.json
"""
import csv
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CSV = os.path.join(REPO, "data", "benchmark_2015_2018_all_students.csv")

BLOCKS = {
    "attitudes": {
        "scale": "sd_sa",
        "pre": True, "post": True,
        "intro": "For each statement, indicate how much you agree or disagree "
                 "with it. There are no right or wrong answers.",
    },
    "course_elements": {
        "scale_pre": "ce_pre",
        "scale_post": "ce_post",
        "pre": True, "post": True,
        "intro_pre": "Indicate your experience with each type of activity BEFORE "
                     "this course, from 1 (no experience) to 5 (mastered).",
        "intro_post": "Indicate how much of each type of activity was in this "
                      "course, from none to extensive.",
    },
    "learning_gains": {
        "scale": "gains",
        "pre": False, "post": True,
        "intro": "Indicate the GAIN you experienced in this course for each "
                 "outcome, from 1 (no gain) to 5 (very large gain).",
    },
    "overall": {
        "scale": "sd_sa",
        "pre": False, "post": True,
        "intro": "Please rate this course overall.",
    },
}

SCALES = {
    "sd_sa": {
        "values": [1, 2, 3, 4, 5],
        "labels": {1: "Strongly disagree", 2: "Disagree", 3: "Neutral",
                   4: "Agree", 5: "Strongly agree"},
    },
    "ce_pre": {
        "values": [1, 2, 3, 4, 5],
        "labels": {1: "No experience", 2: "Little experience", 3: "Some experience",
                   4: "Much experience", 5: "Mastered"},
        "note": "Official CURE pre-course anchors (1 = no experience to 5 = mastered).",
    },
    "ce_post": {
        "values": [1, 2, 3, 4, 5],
        "labels": {1: "None", 2: "Little", 3: "Some", 4: "Much", 5: "Extensive"},
        "note": "Post-course experience framing (none to extensive); maps "
                "ordinally None=1..Extensive=5 (see morgan_fall2026_ce.yaml scale_note).",
    },
    "gains": {
        "values": [1, 2, 3, 4, 5],
        "labels": {1: "No gain", 2: "Very small gain", 3: "Moderate gain",
                   4: "Large gain", 5: "Very large gain"},
        "note": "Gain anchors per the instrument family: 1 = no/very small gain "
                "to 5 = very large gain. Intermediate labels are editable per "
                "administration via an extension spec.",
    },
}

# Verbatim option set from the published benchmark (Considering Science Major).
STEM_INTENT = {
    "question": "Considering Science Major (excludes those already science majors): "
                "what are the chances you will major in a science field?",
    "options": ["Definitely yes", "It is likely", "I'm not sure",
                "It is unlikely", "Definitely no"],
    "option_keys": ["definitely_yes", "likely", "not_sure", "unlikely", "definitely_no"],
    "stem_intent_also_pre": True,
    "note": "Benchmark wording, collected pre and post (benchmark CSV carries both counts). "
            "Courses commonly re-word this toward STEM; "
            "override `question` in the course extension spec so the text is "
            "identical on the pre and post forms.",
}

LINKING = {
    "pre": {
        "question": "Create a unique sentence that only you will know (for example, "
                    "about your favorite food and a pet's name). You will enter this "
                    "same sentence on the post-course survey so we can match your two "
                    "responses. Screenshot or save it; without it your responses can "
                    "only be reported as anonymous aggregates.",
        "type": "text",
    },
    "post": {
        "question": "Enter the unique sentence you created on the pre-course survey "
                    "(exactly as you wrote it). If you did not complete the "
                    "pre-course survey, enter the word NONE.",
        "type": "text",
    },
}


def main():
    items = {}          # section -> {item_key: verbatim text}, in first-seen order
    for row in csv.DictReader(open(CSV)):
        sec = row["section"]
        if sec not in BLOCKS:
            continue
        key, text = row["item_key"], row["item"]
        if not key:
            continue
        items.setdefault(sec, {})
        if key not in items[sec]:
            items[sec][key] = text

    spec = {
        "spec_version": 1,
        "instrument": "CURE survey (Lopatto/Jaworski, Grinnell College), CC BY-NC-SA 4.0; "
                      "the instrument is not owned by this repository",
        "scales": SCALES,
        "linking": LINKING,
        "stem_intent": STEM_INTENT,
        "sections": {},
    }
    for block, meta in BLOCKS.items():
        spec["sections"][block] = {
            "title": block.replace("_", " ").title(),
            "items": [{"item_key": k, "text": t} for k, t in sorted(items[block].items())],
            **{m: v for m, v in meta.items()},
        }
    counts = {b: len(spec["sections"][b]["items"]) for b in BLOCKS}
    assert counts == {"attitudes": 22, "course_elements": 25,
                      "learning_gains": 21, "overall": 4}, counts
    json.dump(spec, sys.stdout, indent=1, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main()
