from __future__ import annotations

import os
import warnings
from dataclasses import dataclass

from .guidance import DEFAULT_LOCALE, resolve_locale

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - dependency is declared, but keep imports safe.
    load_dotenv = None

_PREFIX = "QUIETFRAME_"
_LEGACY_PREFIX = "AIGLASSES_"


@dataclass(frozen=True)
class Settings:
    mode: str = "demo"
    host: str = "127.0.0.1"
    port: int = 8081
    dashscope_api_key: str | None = None
    device_ingest_token: str | None = None
    device_max_requests_per_minute: int = 120
    tts: str = "none"
    vision_detector: str = "heuristic"
    vision_weights: str | None = None
    locale: str = DEFAULT_LOCALE

    @property
    def cloud_voice_enabled(self) -> bool:
        return bool(self.dashscope_api_key)


def _raw(name: str) -> str | None:
    """Read an environment value, accepting the previous prefix.

    The earlier prefix still works so existing ``.env`` files and shell exports
    do not silently fall back to defaults; it warns once per read and goes away
    in 2.0.
    """
    value = os.getenv(name)
    # An empty or whitespace-only value counts as unset, so it neither overrides
    # the legacy name nor hides a default.
    if value is not None and value.strip():
        return value
    if not name.startswith(_PREFIX):
        return None
    legacy_name = _LEGACY_PREFIX + name[len(_PREFIX):]
    legacy = os.getenv(legacy_name)
    if legacy is not None and not legacy.strip():
        legacy = None
    if legacy is not None:
        warnings.warn(
            f"{legacy_name} is deprecated and will be removed in 2.0; use {name}.",
            DeprecationWarning,
            stacklevel=3,
        )
    return legacy


def _choice(name: str, value: str, allowed: set[str]) -> str:
    if value not in allowed:
        choices = ", ".join(sorted(allowed))
        raise ValueError(f"{name} must be one of: {choices}")
    return value


def _int(name: str, default: int, *, minimum: int, maximum: int) -> int:
    raw = (_raw(name) or "").strip()
    if not raw:
        return default
    try:
        value = int(raw)
    except ValueError:
        raise ValueError(f"{name} must be a whole number, got {raw!r}") from None
    if not minimum <= value <= maximum:
        raise ValueError(f"{name} must be between {minimum} and {maximum}, got {value}")
    return value


def load_settings() -> Settings:
    if load_dotenv:
        load_dotenv()
    mode = (_raw("QUIETFRAME_MODE") or "demo").strip().lower() or "demo"
    if mode not in {"demo", "hardware"}:
        raise ValueError("QUIETFRAME_MODE must be 'demo' or 'hardware'")
    token = (_raw("DEVICE_INGEST_TOKEN") or "").strip() or None
    if mode == "hardware" and not token:
        raise ValueError(
            "QUIETFRAME_MODE=hardware needs DEVICE_INGEST_TOKEN. Set a long random value in .env, "
            "for example: python -c \"import secrets; print(secrets.token_urlsafe(32))\""
        )
    tts = (_raw("QUIETFRAME_TTS") or "none").strip().lower()
    if tts in {"", "off", "text"}:
        tts = "none"
    vision = (_raw("QUIETFRAME_VISION") or "heuristic").strip().lower() or "heuristic"
    try:
        locale = resolve_locale(_raw("QUIETFRAME_LOCALE") or DEFAULT_LOCALE)
    except ValueError:
        raise ValueError("QUIETFRAME_LOCALE must be 'zh-CN' or 'en'") from None
    return Settings(
        mode=mode,
        host=(_raw("QUIETFRAME_HOST") or "127.0.0.1").strip() or "127.0.0.1",
        port=_int("QUIETFRAME_PORT", 8081, minimum=1, maximum=65535),
        dashscope_api_key=_raw("DASHSCOPE_API_KEY") or None,
        device_ingest_token=token,
        device_max_requests_per_minute=_int(
            "DEVICE_MAX_REQUESTS_PER_MINUTE", 120, minimum=1, maximum=100_000,
        ),
        tts=_choice("QUIETFRAME_TTS", tts, {"none", "edge", "pyttsx3", "piper"}),
        vision_detector=_choice("QUIETFRAME_VISION", vision, {"heuristic", "yolox", "auto"}),
        vision_weights=_raw("QUIETFRAME_WEIGHTS") or None,
        locale=locale,
    )
