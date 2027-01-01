"""Read stored settings or the frozen contract defaults."""
import json
import os
import sqlite3
from collections.abc import Mapping
from typing import Any


def defaults() -> dict[str, Any]:
    return {
        "timezone": os.getenv("LIFELOG_TIMEZONE", "America/Los_Angeles"),
        "locale": "en", "summary_language": "en", "llm_provider": "extractive",
        "ollama_url": "http://127.0.0.1:11434", "ollama_model": "qwen3:4b",
        "summary_time_local": "22:30", "default_frame_interval_s": 30,
        "retention_days": 14, "local_first": True, "audio_enabled": False,
        "audio_consent_ack_ms": None, "keep_raw_audio": False, "face_blur": True,
        "location_enabled": False, "cloud_vision_enabled": False,
        "backup": {"enabled": False, "target_type": None, "remote": None,
                   "path": "quietframe-lifelog", "schedule": "nightly",
                   "include_raw_audio": False},
        "config_version": 1,
    }


def get_setting(conn: sqlite3.Connection, key: str) -> Any:
    fallback = defaults()[key]
    row = conn.execute("SELECT value_json FROM settings WHERE key=?", (key,)).fetchone()
    return json.loads(row["value_json"]) if row is not None else fallback


def read_settings(conn: sqlite3.Connection) -> Mapping[str, Any]:
    result = defaults()
    for row in conn.execute("SELECT key, value_json FROM settings"):
        if row["key"] in result:
            result[row["key"]] = json.loads(row["value_json"])
    return result
