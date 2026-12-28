import errno
import json
import subprocess
import sys
from pathlib import Path

import pytest

from quietframe.replay import main, replay_events

DEMO_EVENTS = Path(__file__).resolve().parents[1] / "demo" / "events.jsonl"


def test_replay_returns_a_result_for_each_demo_event():
    results = replay_events(DEMO_EVENTS)
    assert len(results) == 4
    assert results[0]["level"] == "urgent"
    assert results[-1]["actionable"] is False


def test_replay_rejects_invalid_jsonl(tmp_path):
    events = tmp_path / "broken.jsonl"
    events.write_text("not json\n", encoding="utf-8")
    with pytest.raises(ValueError, match="line 1"):
        replay_events(events)


def test_safety_regression_replay_separates_information_from_actions():
    path = Path(__file__).resolve().parents[1] / "demo" / "safety-regression.jsonl"
    results = replay_events(path)
    # Only the near obstacle is actionable. The high-confidence red light is an
    # urgent prompt, never a command.
    assert [row["actionable"] for row in results] == [False, False, False, False, False, True, False]
    assert all(row["level"] == "status" for row in results[:5])
    assert results[-1]["level"] == "urgent"


def test_replay_cli_valid_input_output_unchanged(capsys):
    code = main([str(DEMO_EVENTS)])
    captured = capsys.readouterr()
    assert code == 0
    assert captured.err == ""
    assert captured.out == json.dumps(replay_events(DEMO_EVENTS), ensure_ascii=False, indent=2) + "\n"


@pytest.mark.parametrize("locale,message", [("en", "Red light."), ("zh-CN", "红灯。")])
def test_replay_cli_speaks_the_configured_locale(monkeypatch, capsys, locale, message):
    monkeypatch.setenv("QUIETFRAME_LOCALE", locale)
    assert main([str(DEMO_EVENTS)]) == 0
    assert json.loads(capsys.readouterr().out)[0]["message"] == message


def test_replay_cli_unknown_locale_prints_single_stderr_line(monkeypatch, capsys):
    monkeypatch.setenv("QUIETFRAME_LOCALE", "fr")
    code = main([str(DEMO_EVENTS)])
    captured = capsys.readouterr()
    assert code == 2
    assert captured.out == ""
    assert captured.err == "QUIETFRAME_LOCALE must be 'zh-CN' or 'en'\n"


def test_replay_cli_missing_file_prints_single_stderr_line(tmp_path, capsys):
    missing = tmp_path / "missing.jsonl"
    code = main([str(missing)])
    captured = capsys.readouterr()
    assert code == 1
    assert captured.out == ""
    lines = captured.err.strip().splitlines()
    assert len(lines) == 1
    assert "missing.jsonl" in lines[0]
    assert "Traceback" not in captured.err


def test_replay_cli_unreadable_file_prints_single_stderr_line(tmp_path, monkeypatch, capsys):
    events = tmp_path / "locked.jsonl"
    events.write_text("{}\n", encoding="utf-8")

    def deny_read(self, *args, **kwargs):
        raise PermissionError(errno.EACCES, "Permission denied", str(self))

    monkeypatch.setattr(Path, "read_text", deny_read)
    code = main([str(events)])
    captured = capsys.readouterr()
    assert code == 1
    assert captured.out == ""
    lines = captured.err.strip().splitlines()
    assert len(lines) == 1
    assert "locked.jsonl" in lines[0]
    assert "Traceback" not in captured.err


def test_replay_cli_non_utf8_file_prints_single_stderr_line(tmp_path, capsys):
    events = tmp_path / "binary.jsonl"
    events.write_bytes(b"\xff\xfe\x00\x01")
    code = main([str(events)])
    captured = capsys.readouterr()
    assert code == 1
    assert captured.out == ""
    lines = captured.err.strip().splitlines()
    assert len(lines) == 1
    assert "binary.jsonl" in lines[0]
    assert "Traceback" not in captured.err


def test_replay_cli_invalid_event_line_prints_single_stderr_line(tmp_path, capsys):
    valid_line = DEMO_EVENTS.read_text(encoding="utf-8").splitlines()[0]
    events = tmp_path / "bad_field.jsonl"
    events.write_text(valid_line + "\n" + json.dumps({"unknown_field": 1}) + "\n", encoding="utf-8")

    with pytest.raises(ValueError, match="line 2"):
        replay_events(events)

    code = main([str(events)])
    captured = capsys.readouterr()
    assert code == 1
    assert captured.out == ""
    lines = captured.err.strip().splitlines()
    assert len(lines) == 1
    assert "line 2" in lines[0]
    assert "Traceback" not in captured.err


def test_replay_module_invocation_exits_one_without_traceback(tmp_path):
    missing = tmp_path / "missing.jsonl"
    proc = subprocess.run(
        [sys.executable, "-m", "quietframe.replay", str(missing)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 1
    assert proc.stdout == ""
    lines = proc.stderr.strip().splitlines()
    assert len(lines) == 1
    assert "missing.jsonl" in lines[0]
    assert "Traceback" not in proc.stderr


def test_replay_cli_wrongly_typed_field_prints_single_stderr_line(tmp_path, capsys):
    events = tmp_path / "wrong_type.jsonl"
    events.write_text(
        '{"kind":"obstacle","confidence":0.9,"distance_m":1,"label":5}\n',
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="line 1"):
        replay_events(events)

    code = main([str(events)])
    captured = capsys.readouterr()
    assert code == 1
    assert captured.out == ""
    lines = captured.err.strip().splitlines()
    assert len(lines) == 1
    assert "line 1" in lines[0]
    assert "Traceback" not in captured.err
