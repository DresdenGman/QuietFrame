"""Regression tests for input hardening, per-device isolation and the package fence."""

import ast
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from quietframe.config import Settings, load_settings
from quietframe.guidance import SUPPRESSED_MESSAGE, GuidanceEngine, Observation
from quietframe.ratelimit import SlidingWindowRateLimiter
from quietframe.service import create_app
from quietframe.speech import utterance_for

ROOT = Path(__file__).resolve().parents[1]
RED = {"kind": "traffic_light", "confidence": 0.96, "light_state": "red"}


@pytest.mark.parametrize("confidence", [True, False, "0.9", None, float("nan"), float("inf")])
def test_non_numeric_confidence_never_commands(confidence):
    guidance = GuidanceEngine().assess(Observation("traffic_light", confidence, light_state="red"), now=0)
    assert guidance.actionable is False
    assert guidance.level == "status"


def test_non_numeric_distance_is_invalid_not_a_crash():
    guidance = GuidanceEngine().assess(Observation("obstacle", 0.9, distance_m="1"), now=0)
    assert guidance.actionable is False


def test_suppressed_repeat_is_flagged_and_never_spoken():
    engine = GuidanceEngine(cooldown_seconds=3)
    first = engine.assess(Observation("crosswalk", 0.9), now=0)
    repeat = engine.assess(Observation("crosswalk", 0.9), now=1)
    assert first.suppressed is False
    assert repeat.suppressed is True
    assert repeat.message == SUPPRESSED_MESSAGE
    assert utterance_for(repeat) is None
    engine.reset()
    assert engine.assess(Observation("crosswalk", 0.9), now=1.5).suppressed is False


def test_devices_do_not_suppress_each_other():
    client = TestClient(create_app(Settings(mode="hardware", device_ingest_token="t" * 32)))
    first = {"X-Device-Token": "t" * 32, "X-Device-Id": "unit-a"}
    second = {"X-Device-Token": "t" * 32, "X-Device-Id": "unit-b"}
    assert client.post("/api/device/observations", json=RED, headers=first).json()["level"] == "urgent"
    assert client.post("/api/device/observations", json=RED, headers=second).json()["level"] == "urgent"
    assert client.post("/api/device/observations", json=RED, headers=first).json()["suppressed"] is True


def test_wrong_token_with_different_length_is_rejected():
    client = TestClient(create_app(Settings(mode="hardware", device_ingest_token="secret-token")))
    headers = {"X-Device-Token": "x", "X-Device-Id": "unit-a"}
    assert client.post("/api/device/observations", json=RED, headers=headers).status_code == 401


def test_websocket_reports_invalid_messages_and_stays_open():
    client = TestClient(create_app(Settings()))
    with client.websocket_connect("/ws/observations") as socket:
        socket.send_text("not json")
        assert socket.receive_json()["error"] == "invalid_json"
        socket.send_json({"kind": "traffic_light", "confidence": 2})
        assert socket.receive_json()["error"] == "invalid_observation"
        socket.send_json(RED)
        assert socket.receive_json()["level"] == "urgent"


def test_clearing_history_also_resets_dashboard_cooldown():
    client = TestClient(create_app(Settings()))
    assert client.post("/api/observations", json=RED).json()["suppressed"] is False
    assert client.post("/api/observations", json=RED).json()["suppressed"] is True
    assert client.delete("/api/events").status_code == 204
    assert client.get("/api/events").json() == []
    assert client.post("/api/observations", json=RED).json()["suppressed"] is False


def test_dashboard_is_served_with_a_strict_content_security_policy():
    response = TestClient(create_app(Settings())).get("/")
    assert "script-src 'self'" in response.headers["content-security-policy"]
    assert response.headers["x-content-type-options"] == "nosniff"


def test_health_reports_the_confidence_gate():
    health = TestClient(create_app(Settings())).get("/api/health").json()
    assert health["min_confidence"] == 0.70
    assert health["certified_navigation_aid"] is False


def test_hardware_mode_without_a_token_fails_at_startup(monkeypatch):
    monkeypatch.setenv("QUIETFRAME_MODE", "hardware")
    monkeypatch.setenv("DEVICE_INGEST_TOKEN", "")
    with pytest.raises(ValueError, match="DEVICE_INGEST_TOKEN"):
        load_settings()


@pytest.mark.parametrize("value", ["eighty", "0", "70000"])
def test_bad_port_gives_a_readable_error(monkeypatch, value):
    monkeypatch.setenv("QUIETFRAME_MODE", "demo")
    monkeypatch.setenv("QUIETFRAME_PORT", value)
    with pytest.raises(ValueError, match="QUIETFRAME_PORT"):
        load_settings()


def test_rate_limiter_forgets_idle_devices():
    limiter = SlidingWindowRateLimiter(limit=1, window_seconds=1)
    for index in range(1100):
        limiter.allow(f"unit-{index}", now=float(index))
    assert len(limiter._requests) < 1100


def test_navigation_package_never_imports_lifelog():
    """The fence described in the README: navigation code must not reach into Lifelog."""
    offenders = []
    for path in (ROOT / "quietframe").rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            names = []
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                names = [node.module]
            offenders += [f"{path.name}: {name}" for name in names if "lifelog" in name]
    assert offenders == []
