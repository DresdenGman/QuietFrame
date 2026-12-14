#!/usr/bin/env python3
"""Check code, data and documents against facts.yml, the single source of truth.

    python scripts/check_facts.py            # exit 1 and list every disagreement

Checks:
  1. Code constants (navigation engine, Lifelog app and website gates, Python versions).
  2. Survey numbers against data/feedback/summary.json.
  3. The itemised BOM total and the headline statements in README.md.
  4. The north-star retention baseline in docs/ROADMAP.md.
  5. Known stale figures anywhere in current Markdown, HTML, YAML and CFF files.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEXT_SUFFIXES = {".md", ".html", ".yml", ".yaml", ".cff"}


def load_facts(path: Path = ROOT / "facts.yml") -> dict:
    try:
        import yaml
    except ImportError:
        sys.exit("PyYAML is needed: python -m pip install -e '.[dev]'")
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _read(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def _require(problems: list[str], ok: bool, message: str) -> None:
    if not ok:
        problems.append(message)


def _ts_constant(relative: str, name: str) -> float | None:
    match = re.search(rf"\b{name}\s*=\s*([0-9.]+)", _read(relative))
    return float(match.group(1)) if match else None


def check_code(facts: dict, problems: list[str]) -> None:
    sys.path.insert(0, str(ROOT))
    from quietframe import guidance

    software = facts["software"]
    _require(problems, guidance.DEFAULT_MIN_CONFIDENCE == software["confidence_gate"],
             f"quietframe/guidance.py DEFAULT_MIN_CONFIDENCE is {guidance.DEFAULT_MIN_CONFIDENCE}, "
             f"facts.yml says {software['confidence_gate']}")
    _require(problems, guidance.DEFAULT_COOLDOWN_SECONDS == software["cooldown_seconds"],
             f"quietframe/guidance.py DEFAULT_COOLDOWN_SECONDS is {guidance.DEFAULT_COOLDOWN_SECONDS}, "
             f"facts.yml says {software['cooldown_seconds']}")
    _require(problems, guidance.NEAR_OBSTACLE_METERS == software["near_obstacle_m"],
             f"quietframe/guidance.py NEAR_OBSTACLE_METERS is {guidance.NEAR_OBSTACLE_METERS}, "
             f"facts.yml says {software['near_obstacle_m']}")
    _require(problems, guidance.DEFAULT_LOCALE == software["default_locale"],
             f"quietframe/guidance.py DEFAULT_LOCALE is {guidance.DEFAULT_LOCALE}, "
             f"facts.yml says {software['default_locale']}")

    lifelog = facts["lifelog"]
    for relative, name in (
        ("lifelog/app/src/components/store.tsx", "ANSWER_MIN"),
        ("lifelog/web/src/lib/search.ts", "ANSWER_GATE"),
    ):
        value = _ts_constant(relative, name)
        _require(problems, value == lifelog["answer_min"],
                 f"{relative} {name} is {value}, facts.yml lifelog.answer_min says {lifelog['answer_min']}")
    value = _ts_constant("lifelog/app/src/components/store.tsx", "RETENTION_DEFAULT")
    _require(problems, value == lifelog["retention_default_days"],
             f"lifelog/app/src/components/store.tsx RETENTION_DEFAULT is {value}, "
             f"facts.yml says {lifelog['retention_default_days']}")

    versions = software["python_ci"]
    workflow = _read(".github/workflows/test.yml")
    match = re.search(r"python-version:\s*\[([^\]]*)\]", workflow)
    found = re.findall(r'"([0-9.]+)"', match.group(1)) if match else []
    _require(problems, found == versions,
             f".github/workflows/test.yml matrix is {found}, facts.yml python_ci says {versions}")
    pyproject = _read("pyproject.toml")
    _require(problems, f'requires-python = ">={software["python_min"]}"' in pyproject,
             f"pyproject.toml requires-python does not say >={software['python_min']}")
    classifiers = re.findall(r'"Programming Language :: Python :: (3\.[0-9]+)"', pyproject)
    _require(problems, classifiers == versions,
             f"pyproject.toml classifiers list {classifiers}, facts.yml python_ci says {versions}")


def check_survey(facts: dict, problems: list[str]) -> None:
    survey = facts["survey"]
    data = json.loads(_read(survey["summary_file"]))
    pairs = [
        ("responses_total", data.get("responses_total"), survey["responses"]),
        ("used_glasses_n", data.get("used_glasses_n"), survey["used_glasses"]),
        ("helpfulness mean", data.get("helpfulness_users", {}).get("mean"), survey["helpfulness_mean"]),
    ]
    use = data.get("current_use_users", {})
    pairs += [
        ("still using", use.get("Still using"), survey["current_use"]["still_using"]),
        ("using less", use.get("Use less than before"), survey["current_use"]["using_less"]),
        ("stopped", use.get("Stopped using"), survey["current_use"]["stopped"]),
    ]
    for name, actual, expected in pairs:
        _require(problems, actual == expected,
                 f"{survey['summary_file']} {name} is {actual}, facts.yml says {expected}")
    counts = data.get("problems_users_multi_select", {})
    users = survey["used_glasses"]
    for label, percent in survey["problem_percent_of_users"].items():
        count = counts.get(label)
        actual = None if count is None else round(100 * count / users)
        _require(problems, actual == percent,
                 f"{survey['summary_file']} '{label}' is {actual}% of users, facts.yml says {percent}%")

    star = facts["north_star"]
    _require(problems, star["baseline_numerator"] == survey["current_use"]["still_using"]
             and star["baseline_denominator"] == survey["used_glasses"],
             "facts.yml north_star baseline does not match survey.current_use.still_using / survey.used_glasses")
    _require(problems, round(100 * star["baseline_numerator"] / star["baseline_denominator"]) == star["baseline_percent"],
             "facts.yml north_star baseline_percent does not match its numerator and denominator")


def check_statements(facts: dict, problems: list[str]) -> None:
    cost = facts["cost"]
    bom = _read(cost["bom_file"])
    _require(problems, f"${cost['bom_total_usd']}" in bom,
             f"{cost['bom_file']} does not state the total ${cost['bom_total_usd']}")
    readme = _read("README.md")
    survey = facts["survey"]
    deployment = facts["deployment"]
    required = {
        "the itemised BOM total": f"US${cost['bom_total_usd']}",
        "the US headline": f"under US${cost['us_headline_usd']}",
        "the China headline": f"under US${cost['china_headline_usd']}",
        "units donated": f"{deployment['units_donated']} finished units",
        "survey responses": f"{survey['responses']} responses",
        "continued use": f"{survey['current_use']['still_using']} of {survey['used_glasses']}",
        "helpfulness": f"{survey['helpfulness_mean']:.2f} / 5",
    }
    for what, text in required.items():
        _require(problems, text in readme, f"README.md does not state {what} as '{text}'")

    star = facts["north_star"]
    roadmap = _read("docs/ROADMAP.md")
    baseline = f"{star['baseline_numerator']} of {star['baseline_denominator']}"
    _require(problems, "North star" in roadmap and baseline in roadmap and f"{star['baseline_percent']}%" in roadmap,
             f"docs/ROADMAP.md does not state the north-star baseline as '{baseline}' ({star['baseline_percent']}%)")


def _current_text_files(exempt: list[str]):
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        relative = path.relative_to(ROOT).as_posix()
        if relative.startswith(".git/") or any(relative.startswith(prefix) or f"/{prefix}" in f"/{relative}"
                                                for prefix in exempt):
            continue
        yield relative, path


def check_stale(facts: dict, problems: list[str]) -> None:
    rules = [(re.compile(rule["pattern"]), rule["reason"]) for rule in facts.get("stale", [])]
    for relative, path in _current_text_files(facts.get("stale_exempt", [])):
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for number, line in enumerate(text.splitlines(), start=1):
            for pattern, reason in rules:
                match = pattern.search(line)
                if match:
                    problems.append(f"{relative}:{number}: stale '{match.group(0)}'. {reason}")


def run(facts: dict | None = None) -> list[str]:
    facts = facts or load_facts()
    if facts.get("schema_version") != 1:
        return ["facts.yml schema_version must be 1"]
    problems: list[str] = []
    for check in (check_code, check_survey, check_statements, check_stale):
        check(facts, problems)
    return problems


def main() -> int:
    problems = run()
    if problems:
        print(f"facts.yml check: {len(problems)} disagreement(s)", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        return 1
    print("facts.yml check: code, data and documents agree")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
