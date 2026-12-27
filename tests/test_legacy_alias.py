"""The deprecated ``aiglasses`` name and ``AIGLASSES_*`` prefix still work."""

from __future__ import annotations

import subprocess
import sys

import pytest


def test_alias_package_exposes_the_same_module_objects() -> None:
    import aiglasses
    import quietframe

    assert aiglasses.vision is quietframe.vision
    assert aiglasses.config is quietframe.config


def test_alias_submodule_import_keeps_class_identity() -> None:
    import aiglasses.vision as legacy
    import quietframe.vision as current

    assert legacy is current
    assert legacy.LocalVisionAdapter is current.LocalVisionAdapter


def test_legacy_env_prefix_is_still_read(monkeypatch: pytest.MonkeyPatch) -> None:
    from quietframe.config import load_settings

    monkeypatch.delenv("QUIETFRAME_PORT", raising=False)
    monkeypatch.delenv("QUIETFRAME_TTS", raising=False)
    monkeypatch.setenv("AIGLASSES_PORT", "9999")
    monkeypatch.setenv("AIGLASSES_TTS", "edge")

    with pytest.warns(DeprecationWarning):
        settings = load_settings()

    assert settings.port == 9999
    assert settings.tts == "edge"


def test_new_env_prefix_wins_over_legacy(monkeypatch: pytest.MonkeyPatch) -> None:
    from quietframe.config import load_settings

    monkeypatch.setenv("AIGLASSES_PORT", "9999")
    monkeypatch.setenv("QUIETFRAME_PORT", "8181")

    assert load_settings().port == 8181


@pytest.mark.parametrize("empty", ["", "   "])
def test_empty_new_env_prefix_falls_back_to_legacy(monkeypatch: pytest.MonkeyPatch, empty: str) -> None:
    from quietframe.config import load_settings

    monkeypatch.setenv("QUIETFRAME_PORT", empty)
    monkeypatch.setenv("QUIETFRAME_TTS", empty)
    monkeypatch.setenv("AIGLASSES_PORT", "9999")
    monkeypatch.setenv("AIGLASSES_TTS", "edge")

    with pytest.warns(DeprecationWarning):
        settings = load_settings()

    assert settings.port == 9999
    assert settings.tts == "edge"


def test_both_prefixes_empty_gives_the_default(monkeypatch: pytest.MonkeyPatch) -> None:
    import warnings

    from quietframe.config import load_settings

    monkeypatch.setenv("QUIETFRAME_TTS", "   ")
    monkeypatch.setenv("AIGLASSES_TTS", "")

    with warnings.catch_warnings():
        warnings.simplefilter("error", DeprecationWarning)
        settings = load_settings()

    assert settings.tts == "none"


def test_legacy_hardware_mode_still_refuses_without_a_token(monkeypatch: pytest.MonkeyPatch) -> None:
    from quietframe.config import load_settings

    monkeypatch.delenv("QUIETFRAME_MODE", raising=False)
    monkeypatch.delenv("DEVICE_INGEST_TOKEN", raising=False)
    monkeypatch.setenv("AIGLASSES_MODE", "hardware")

    with pytest.warns(DeprecationWarning), pytest.raises(ValueError, match="DEVICE_INGEST_TOKEN"):
        load_settings()


@pytest.mark.parametrize(
    "module",
    ["aiglasses.eval", "aiglasses.live", "aiglasses.replay", "aiglasses.tactile_cli"],
)
def test_legacy_module_entry_points_still_run(module: str) -> None:
    result = subprocess.run(
        [sys.executable, "-m", module, "--help"],
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    assert "usage" in (result.stdout + result.stderr).lower()
