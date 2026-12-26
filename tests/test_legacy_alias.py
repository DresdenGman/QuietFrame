"""The deprecated ``aiglasses`` name and ``AIGLASSES_*`` prefix still work."""

from __future__ import annotations

import subprocess
import sys
import warnings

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


@pytest.mark.parametrize("blank", ["", " \t "])
def test_blank_new_env_prefix_falls_back_to_legacy(monkeypatch: pytest.MonkeyPatch, blank: str) -> None:
    from quietframe import config

    monkeypatch.setattr(config, "load_dotenv", None)
    monkeypatch.setenv("QUIETFRAME_TTS", blank)
    monkeypatch.setenv("AIGLASSES_TTS", "edge")
    monkeypatch.setenv("QUIETFRAME_PORT", blank)
    monkeypatch.setenv("AIGLASSES_PORT", "9999")
    monkeypatch.setenv("QUIETFRAME_LOCALE", blank)
    monkeypatch.setenv("AIGLASSES_LOCALE", "en")

    with pytest.warns(DeprecationWarning) as recorded:
        settings = config.load_settings()

    assert settings.tts == "edge"
    assert settings.port == 9999
    assert settings.locale == "en"
    for name in ("TTS", "PORT", "LOCALE"):
        assert any(f"AIGLASSES_{name} is deprecated" in str(w.message) for w in recorded)


@pytest.mark.parametrize("blank", ["", " \t "])
def test_blank_env_prefixes_use_defaults_without_warning(monkeypatch: pytest.MonkeyPatch, blank: str) -> None:
    from quietframe import config

    monkeypatch.setattr(config, "load_dotenv", None)
    for name in ("TTS", "PORT", "LOCALE", "WEIGHTS"):
        monkeypatch.setenv(f"QUIETFRAME_{name}", blank)
        monkeypatch.setenv(f"AIGLASSES_{name}", blank)
    monkeypatch.setenv("DASHSCOPE_API_KEY", blank)

    with warnings.catch_warnings(record=True) as recorded:
        warnings.simplefilter("always", DeprecationWarning)
        settings = config.load_settings()

    assert settings.tts == "none"
    assert settings.port == 8081
    assert settings.locale == config.DEFAULT_LOCALE
    assert settings.vision_weights is None
    assert settings.dashscope_api_key is None
    assert not settings.cloud_voice_enabled
    assert not any("AIGLASSES_" + name in str(w.message) for name in ("TTS", "PORT", "LOCALE", "WEIGHTS") for w in recorded)


def test_explicit_new_tts_setting_wins_without_legacy_warning(monkeypatch: pytest.MonkeyPatch) -> None:
    from quietframe import config

    monkeypatch.setattr(config, "load_dotenv", None)
    monkeypatch.setenv("QUIETFRAME_TTS", "none")
    monkeypatch.setenv("AIGLASSES_TTS", "edge")

    with warnings.catch_warnings(record=True) as recorded:
        warnings.simplefilter("always", DeprecationWarning)
        settings = config.load_settings()

    assert settings.tts == "none"
    assert not any("AIGLASSES_TTS" in str(w.message) for w in recorded)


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
