#!/usr/bin/env python3
"""Reproduce the published participant-feedback summary from the raw export.

Standard library only. The survey ran in two languages; the published export
has one English column block. Column 2 records the language a respondent
answered in ("English" or "Chinese"). Answers given in Chinese were mapped to
the identical English option of the bilingual form, and open-ended answers
were translated into English (see README.md in this folder). This script
normalises the answer labels, prints the counts used in docs/FEEDBACK.md and
writes summary.json next to this file.

Usage:
    python3 analyze_feedback.py [path-to-csv]

Data notes that affect the denominators (also documented in FEEDBACK.md):
- "Used the glasses" = the use-count answer is anything other than
  "never used". Seven responses hold a current-use value ("still using")
  in the use-count field; they describe real use elsewhere in the form,
  so they are counted as users.
- One response reports a use count but then marks current use as
  "never actually used". It stays in the n=64 user group and is flagged
  in the current-use table.
"""

import csv
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

FIELDS = [
    "involvement", "times_used", "independence", "situations", "helpfulness",
    "problems", "current_use", "most_helpful", "biggest_limitation",
    "improve_first", "session", "quote_consent", "completion",
]

HELP_SCORE = {
    "1 - Not helpful": 1,
    "2 - Slightly helpful": 2,
    "3 - Somewhat helpful": 3,
    "4 - Very helpful": 4,
    "5 - Extremely helpful": 5,
}

INVOLVEMENT = {
    "I joined a hands-on assembly or building session": "Hands-on assembly / building session",
    "I tried wearing or using the glasses myself": "Tried wearing or using the glasses",
    "I only attended a presentation or saw a demonstration": "Presentation or demo only",
    "I received or kept a pair of the glasses": "Received or kept a pair",
    "I learned about it or tried building from the online guide": "Learned from / built via the online guide",
    "I helped organize, teach, or maintain the activity": "Helped organize, teach, or maintain",
    "Other": "Other",
}

PROBLEMS = {
    "Prompts were inaccurate or missed important information": "Prompts inaccurate or missed information",
    "Battery did not last long enough": "Battery did not last long enough",
    "Device stopped working or the connection was unstable": "Device stopped or connection unstable",
    "Audio or instructions were unclear": "Audio or instructions unclear",
    "Uncomfortable fit or wrong size": "Uncomfortable fit or wrong size",
    "Too complicated to operate": "Too complicated to operate",
    "Privacy concerns": "Privacy concerns",
    "I did not experience problems": "No problems experienced",
    "Not applicable": "Not applicable",
}

IMPROVE = {
    "More accurate prompts": "More accurate prompts",
    "Longer battery life": "Longer battery life",
    "Clearer audio and instructions": "Clearer audio and instructions",
    "More durable and stable device": "More durable and stable device",
    "Simpler operation": "Simpler operation",
    "More comfortable fit": "More comfortable fit",
    "Better teaching and follow-up support": "Better teaching and follow-up support",
    "Other": "Other",
}

CURRENT_USE = {
    "I still use them": "Still using",
    "I use them less than before": "Use less than before",
    "I have stopped using them": "Stopped using",
    "I never actually used them": "Never actually used",
}

INDEPENDENCE = {
    "I could complete the main steps independently": "Independent",
    "I needed a little help": "Needed a little help",
    "I needed a lot of help": "Needed a lot of help",
    "I basically could not operate them independently": "Basically could not operate independently",
    "I did not try operating them": "Did not try operating",
}

COMPLETION = {
    "I completed it myself": "Completed it myself",
    "A family member or volunteer entered my answers for me": "Family member or volunteer entered the answers",
    "An activity organizer recorded my answers": "Activity organizer recorded the answers",
    "Another way": "Another way",
}

SITUATIONS = {
    "Assembling or testing at an activity session": "Assembling or testing at an activity session",
    "Reading signs, text, or information about my surroundings": "Reading signs, text, or information about surroundings",
    "Finding objects or people indoors": "Finding objects or people indoors",
    "Moving around a familiar indoor space": "Moving around a familiar indoor space",
    "Testing at home": "Testing at home",
    "A short trial outdoors": "A short trial outdoors",
    "I did not actually use them": "Did not actually use them",
    "Another situation": "Another situation",
}

NEVER_USED = {"I have never actually used them", "I never actually used them"}
QUOTE_YES = {"Yes, anonymous quotation is OK"}


def load(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.reader(fh))
    header, body = rows[0], rows[1:]
    assert len(header) == 2 + len(FIELDS), f"expected {2 + len(FIELDS)} columns, got {len(header)}"
    records = []
    for row in body:
        if not any(c.strip() for c in row):
            continue
        record = {name: row[2 + i].strip() for i, name in enumerate(FIELDS)}
        record["language"] = row[1].strip()
        record["timestamp"] = row[0].strip()
        try:
            record["parsed_ts"] = datetime.strptime(
                record["timestamp"].rsplit(" ", 1)[0], "%Y/%m/%d %I:%M:%S %p")
        except ValueError:
            record["parsed_ts"] = None
        records.append(record)
    return records


def split_multi(value):
    return [p.strip() for p in re.split(r";", value) if p.strip()]


def main():
    default = Path(__file__).with_name("participant-feedback-survey-responses-2026.csv")
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else default
    data = load(path)
    users = [d for d in data if d["times_used"] not in NEVER_USED]

    scores = [HELP_SCORE[d["helpfulness"]] for d in users if d["helpfulness"] in HELP_SCORE]
    problem_counts = Counter()
    for d in users:
        for p in split_multi(d["problems"]):
            label = PROBLEMS.get(p, p)
            if label != "Not applicable":  # a non-answer, not a problem
                problem_counts[label] += 1
    situation_counts = Counter()
    for d in data:
        for p in split_multi(d["situations"]):
            situation_counts[SITUATIONS.get(p, p)] += 1

    summary = {
        "responses_total": len(data),
        "languages": dict(Counter(d["language"] for d in data)),
        "first_response": min(data, key=lambda d: d["parsed_ts"] or d["timestamp"])["timestamp"],
        "last_response": max(data, key=lambda d: d["parsed_ts"] or d["timestamp"])["timestamp"],
        "involvement": dict(Counter(INVOLVEMENT.get(d["involvement"], d["involvement"]) for d in data).most_common()),
        "used_glasses_n": len(users),
        "never_used_n": len(data) - len(users),
        "helpfulness_users": {
            "n": len(scores),
            "distribution_1_to_5": dict(sorted(Counter(scores).items())),
            "mean": round(sum(scores) / len(scores), 2),
            "rated_4_or_5": sum(1 for s in scores if s >= 4),
            "rated_3_or_more": sum(1 for s in scores if s >= 3),
            "rated_2_or_less": sum(1 for s in scores if s <= 2),
        },
        "problems_users_multi_select": dict(problem_counts.most_common()),
        "current_use_users": dict(Counter(CURRENT_USE.get(d["current_use"], d["current_use"]) for d in users)),
        "independence_users": dict(Counter(INDEPENDENCE.get(d["independence"], d["independence"]) for d in users)),
        "improve_first_all": dict(Counter(IMPROVE.get(d["improve_first"], d["improve_first"]) for d in data if d["improve_first"]).most_common()),
        "quote_consent_yes": sum(1 for d in data if d["quote_consent"] in QUOTE_YES),
        "completion": dict(Counter(COMPLETION.get(d["completion"], d["completion"]) for d in data if d["completion"])),
        "situations_all_multi_select": dict(situation_counts.most_common()),
        "sessions_named": sum(1 for d in data if d["session"]),
        "sessions_distinct_labels": len({d["session"] for d in data if d["session"]}),
    }
    # Consistency checks: the published tables must account for every response.
    assert sum(summary["involvement"].values()) == summary["responses_total"]
    assert sum(summary["current_use_users"].values()) == summary["used_glasses_n"]
    assert sum(summary["improve_first_all"].values()) == summary["responses_total"]
    assert sum(summary["helpfulness_users"]["distribution_1_to_5"].values()) == summary["helpfulness_users"]["n"]
    assert all(v <= summary["used_glasses_n"] for v in summary["problems_users_multi_select"].values())
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    out = Path(__file__).with_name("summary.json")
    out.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nwrote {out}", file=sys.stderr)


if __name__ == "__main__":
    main()
