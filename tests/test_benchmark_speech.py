"""scripts/benchmark_speech.py: percentile maths and offline runs. No network, no audio."""

import importlib.util
from pathlib import Path

import pytest

from quietframe.speech import SpeechDependencyError

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "benchmark_speech.py"


@pytest.fixture
def bench():
    spec = importlib.util.spec_from_file_location("benchmark_speech", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_percentile_known_inputs(bench):
    assert bench.percentile([3.0, 1.0, 2.0, 4.0], 50) == 2.5
    assert bench.percentile([float(n) for n in range(1, 101)], 95) == pytest.approx(95.05)
    assert bench.percentile([10.0, 20.0], 0) == 10.0
    assert bench.percentile([10.0, 20.0], 100) == 20.0
    assert bench.percentile([7.0], 95) == 7.0
    with pytest.raises(ValueError):
        bench.percentile([], 50)


def test_fake_run_prints_one_row_per_backend(bench, capsys):
    assert bench.main(["--fake", "--repeat", "1"]) == 0
    lines = capsys.readouterr().out.splitlines()
    rows = {line.split()[0]: line.split()[1:] for line in lines[2:]}
    assert list(rows) == list(bench.BACKENDS)
    assert rows["none"] == ["11", "0.0", "0.0"]
    lengths = [len(text) for text in bench.prompts()]
    expected = bench.percentile([n * bench.FAKE_MS_PER_CHARACTER for n in lengths], 50)
    for name in ("edge", "pyttsx3", "piper"):
        assert rows[name][1] == f"{expected:.1f}"


def test_missing_backends_are_skipped_with_install_hint(bench, monkeypatch, capsys):
    def no_piper():
        raise SpeechDependencyError("piper-tts is unavailable. Install the audio extra: pip install -e '.[audio]'")

    monkeypatch.setattr(bench, "edge_tts_available", lambda: False)
    monkeypatch.setattr(bench, "pyttsx3_available", lambda: False)
    monkeypatch.setattr(bench, "_piper_voice", no_piper)
    assert bench.main(["--repeat", "1"]) == 0
    out = capsys.readouterr().out
    for name in ("edge", "pyttsx3", "piper"):
        line = next(line for line in out.splitlines() if line.startswith(name))
        assert "skipped" in line and "pip install -e '.[audio]'" in line
