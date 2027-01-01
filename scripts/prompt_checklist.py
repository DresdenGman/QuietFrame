#!/usr/bin/env python3
"""Print a Markdown intelligibility checklist for the guidance message tables.

Usage:
    python scripts/prompt_checklist.py

Every key in ``MESSAGES_BY_LOCALE`` becomes one row, sorted by key, with the
zh-CN and en prompts and empty columns for a reviewer to mark intelligibility
and leave notes. If the two locales do not have the same keys, the script
prints the missing keys on each side and exits nonzero.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from quietframe import guidance


def missing_keys(tables: dict[str, dict[str, str]]) -> tuple[list[str], list[str]]:
    zh_keys = set(tables["zh-CN"])
    en_keys = set(tables["en"])
    return sorted(zh_keys - en_keys), sorted(en_keys - zh_keys)


def _escape_cell(text: str) -> str:
    return text.replace("\\", "\\\\").replace("|", "\\|").replace("\n", " ")


def render_checklist(tables: dict[str, dict[str, str]]) -> str:
    missing_from_en, missing_from_zh = missing_keys(tables)
    if missing_from_en or missing_from_zh:
        raise ValueError(
            "zh-CN and en message keys differ:\n"
            f"  in zh-CN but missing from en: {', '.join(missing_from_en) or '(none)'}\n"
            f"  in en but missing from zh-CN: {', '.join(missing_from_zh) or '(none)'}"
        )
    rows = [
        "| Key | zh-CN | en | Intelligible (yes/no) | Notes |",
        "|---|---|---|---|---|",
    ]
    for key in sorted(tables["zh-CN"]):
        zh_text = _escape_cell(tables["zh-CN"][key])
        en_text = _escape_cell(tables["en"][key])
        rows.append(f"| {_escape_cell(key)} | {zh_text} | {en_text} |  |  |")
    return "\n".join(rows)


def main(tables: dict[str, dict[str, str]] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if tables is None:
        tables = guidance.MESSAGES_BY_LOCALE
    try:
        print(render_checklist(tables))
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
