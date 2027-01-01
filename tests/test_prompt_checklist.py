"""scripts/prompt_checklist.py: Markdown checklist and locale key drift."""

import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "prompt_checklist.py"


def _load():
    spec = importlib.util.spec_from_file_location("prompt_checklist", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


FAKE_TABLES = {
    "zh-CN": {"zebra": "斑马线。", "red": "红灯。"},
    "en": {"zebra": "Zebra.", "red": "Red light."},
}


def test_matching_keys_print_sorted_markdown_checklist(capsys):
    module = _load()
    assert module.main(FAKE_TABLES) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == "| Key | zh-CN | en | Intelligible (yes/no) | Notes |"
    assert lines[1] == "|---|---|---|---|---|"
    assert lines[2] == "| red | 红灯。 | Red light. |  |  |"
    assert lines[3] == "| zebra | 斑马线。 | Zebra. |  |  |"
    assert len(lines) == 4


def test_locale_drift_fails_and_names_missing_keys_on_each_side(capsys):
    module = _load()
    tables = {
        "zh-CN": {"red": "红灯。", "only_zh": "只在中文。"},
        "en": {"red": "Red light.", "only_en": "Only English."},
    }
    assert module.main(tables) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    err = captured.err
    assert "only_zh" in err and "zh-CN but missing from en" in err
    assert "only_en" in err and "en but missing from zh-CN" in err
