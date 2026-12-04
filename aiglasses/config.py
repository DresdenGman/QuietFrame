from __future__ import annotations

import os
from dataclasses import dataclass

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - dependency is declared, but keep imports safe.
    load_dotenv = None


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

    @property
    def cloud_voice_enabled(self) -> bool:
        return bool(self.dashscope_api_key)


def _choice(name: str, value: str, allowed: set[str]) -> str:
    if value not in allowed:
        choices = ", ".join(sorted(allowed))
        raise ValueError(f"{name} must be one of: {choices}")
    return value


def _int(name: str, default: int, *, minimum: int, maximum: int) -> int:
    raw = (os.getenv(name) or "").strip()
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
    mode = os.getenv("AIGLASSES_MODE", "demo").strip().lower() or "demo"
    if mode not in {"demo", "hardware"}:
        raise ValueError("AIGLASSES_MODE must be 'demo' or 'hardware'")
    token = (os.getenv("DEVICE_INGEST_TOKEN") or "").strip() or None
    if mode == "hardware" and not token:
        raise ValueError(
            "AIGLASSES_MODE=hardware needs DEVICE_INGEST_TOKEN. Set a long random value in .env, "
            "for example: python -c \"import secrets; print(secrets.token_urlsafe(32))\""
        )
    tts = os.getenv("AIGLASSES_TTS", "none").strip().lower()
    if tts in {"", "off", "text"}:
        tts = "none"
    vision = os.getenv("AIGLASSES_VISION", "heuristic").strip().lower() or "heuristic"
    return Settings(
        mode=mode,
        host=os.getenv("AIGLASSES_HOST", "127.0.0.1").strip() or "127.0.0.1",
        port=_int("AIGLASSES_PORT", 8081, minimum=1, maximum=65535),
        dashscope_api_key=os.getenv("DASHSCOPE_API_KEY") or None,
        device_ingest_token=token,
        device_max_requests_per_minute=_int(
            "DEVICE_MAX_REQUESTS_PER_MINUTE", 120, minimum=1, maximum=100_000,
        ),
        tts=_choice("AIGLASSES_TTS", tts, {"none", "edge", "pyttsx3"}),
        vision_detector=_choice("AIGLASSES_VISION", vision, {"heuristic", "yolox", "auto"}),
        vision_weights=os.getenv("AIGLASSES_WEIGHTS") or None,
    )
