"""Follow-up unit tests for QuietFrame issue #43.

Covers the coverage gaps noted during the review of #42:
  1. Cooldown and repeat suppression.
  2. Invalid confidence values at the engine level.
  3. Unknown traffic-light state through the engine and device gateway.
  4. Device gateway error paths (demo mode 403, rate limit 429).
  5. Invalid obstacle distance.
  6. Far-obstacle message and label handling.
  7. Exact safety-critical wording.

Tests only: no production behaviour is changed by this file.
"""

import pytest
from fastapi.testclient import TestClient

from quietframe.config import Settings
from quietframe.guidance import (
    DETAILS_BY_LOCALE,
    MESSAGES,
    MESSAGES_BY_LOCALE,
    SUPPRESSED_MESSAGE,
    GuidanceEngine,
    Observation,
    spoken_label,
)
from quietframe.service import create_app

TOKEN = "test-token"
DEVICE_ID = "test-unit"
HEADERS = {"X-Device-Token": TOKEN, "X-Device-Id": DEVICE_ID}

# ---------------------------------------------------------------------------
# 1. Cooldown and repeat suppression
# ---------------------------------------------------------------------------


def test_repeat_inside_the_cooldown_is_suppressed():
    engine = GuidanceEngine(cooldown_seconds=3)
    event = Observation("crosswalk", 0.9)
    first = engine.assess(event, now=0)
    repeat = engine.assess(event, now=1)
    assert first.suppressed is False
    assert first.message == MESSAGES["crosswalk"]
    assert repeat.suppressed is True
    assert repeat.message == SUPPRESSED_MESSAGE
    assert repeat.actionable is False
    assert repeat.level == "status"


def test_cooldown_ends_at_exactly_three_seconds():
    engine = GuidanceEngine()
    event = Observation("crosswalk", 0.9)
    first = engine.assess(event, now=0)
    still_suppressed = engine.assess(event, now=2.999)
    resumed = engine.assess(event, now=3.0)
    assert first.suppressed is False
    assert still_suppressed.suppressed is True
    assert resumed.suppressed is False
    assert resumed.message == first.message
    assert resumed.actionable is True


def test_suppression_is_tracked_per_key():
    engine = GuidanceEngine(cooldown_seconds=3)
    engine.assess(Observation("crosswalk", 0.9), now=0)
    other = engine.assess(Observation("obstacle", 0.9, distance_m=3.0), now=1)
    same = engine.assess(Observation("crosswalk", 0.9), now=1)
    assert other.suppressed is False
    assert other.message == MESSAGES["far_obstacle"]
    assert same.suppressed is True
    assert same.message == SUPPRESSED_MESSAGE


def test_reset_clears_suppression_state():
    engine = GuidanceEngine(cooldown_seconds=3)
    event = Observation("crosswalk", 0.9)
    engine.assess(event, now=0)
    assert engine.assess(event, now=1).suppressed is True
    engine.reset()
    fresh = engine.assess(event, now=1)
    assert fresh.suppressed is False
    assert fresh.message == MESSAGES["crosswalk"]


# ---------------------------------------------------------------------------
# 2. Invalid confidence values at the engine level
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "confidence",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
        True,
        False,
        "0.9",
        None,
        -0.01,
        1.01,
    ],
)
def test_invalid_confidence_routes_to_invalid_confidence_status(confidence):
    result = GuidanceEngine().assess(Observation("crosswalk", confidence), now=0)
    assert result.level == "status"
    assert result.actionable is False
    assert result.message == MESSAGES["invalid_confidence"]


# ---------------------------------------------------------------------------
# 3. Unknown traffic-light state
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("light_state", ["unknown", None])
def test_unknown_light_state_routes_to_traffic_unknown(light_state):
    result = GuidanceEngine().assess(
        Observation("traffic_light", 0.95, light_state=light_state), now=0
    )
    assert result.level == "status"
    assert result.actionable is False
    assert result.message == MESSAGES["traffic_unknown"]


@pytest.mark.parametrize(
    "payload",
    [
        {"kind": "traffic_light", "confidence": 0.95, "light_state": "unknown"},
        {"kind": "traffic_light", "confidence": 0.95},
    ],
)
def test_device_gateway_routes_unknown_light_state_to_traffic_unknown(payload):
    response = TestClient(
        create_app(Settings(mode="hardware", device_ingest_token=TOKEN))
    ).post("/api/device/observations", json=payload, headers=HEADERS)
    assert response.status_code == 200
    body = response.json()
    assert body["level"] == "status"
    assert body["actionable"] is False
    assert body["message"] == MESSAGES["traffic_unknown"]


# ---------------------------------------------------------------------------
# 4. Device gateway error paths
# ---------------------------------------------------------------------------


def test_device_gateway_rejects_demo_mode_requests_with_403():
    response = TestClient(create_app(Settings(mode="demo"))).post(
        "/api/device/observations",
        json={"kind": "crosswalk", "confidence": 0.9},
        headers=HEADERS,
    )
    assert response.status_code == 403


def test_device_gateway_rate_limits_requests_with_429():
    client = TestClient(
        create_app(
            Settings(
                mode="hardware",
                device_ingest_token=TOKEN,
                device_max_requests_per_minute=1,
            )
        )
    )
    payload = {"kind": "crosswalk", "confidence": 0.9}
    first = client.post("/api/device/observations", json=payload, headers=HEADERS)
    second = client.post("/api/device/observations", json=payload, headers=HEADERS)
    assert first.status_code == 200
    assert second.status_code == 429


# ---------------------------------------------------------------------------
# 5. Invalid obstacle distance
# ---------------------------------------------------------------------------


def test_at_gate_confidence_with_negative_distance_is_invalid_distance():
    result = GuidanceEngine().assess(
        Observation("obstacle", 0.70, distance_m=-1), now=0
    )
    assert not result.actionable
    assert result.message == MESSAGES["invalid_distance"]


@pytest.mark.parametrize("distance_m", [float("nan"), float("inf"), float("-inf")])
def test_non_finite_distance_is_invalid(distance_m):
    result = GuidanceEngine().assess(
        Observation("obstacle", 0.95, distance_m=distance_m), now=0
    )
    assert not result.actionable
    assert result.message == MESSAGES["invalid_distance"]


# ---------------------------------------------------------------------------
# 6. Far-obstacle message and label handling
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("distance_m", [1.51, 3.0, 10.0, None])
def test_far_obstacle_uses_the_exact_far_message(distance_m):
    result = GuidanceEngine().assess(
        Observation("obstacle", 0.9, distance_m=distance_m, label="pole"), now=0
    )
    assert result.actionable is True
    assert result.level == "navigation"
    assert result.message == MESSAGES["far_obstacle"]


def test_english_label_is_capitalized_in_guidance():
    assert spoken_label("pedestrian", "en") == "Pedestrian"
    result = GuidanceEngine(locale="en").assess(
        Observation("obstacle", 0.9, distance_m=1.0, label="bicycle"), now=0
    )
    assert result.message == MESSAGES_BY_LOCALE["en"]["near_obstacle"].format(name="Bicycle")


@pytest.mark.parametrize("label", [None, "", "   "])
def test_missing_or_empty_label_falls_back_to_obstacle(label):
    assert spoken_label(label, "en") == "Obstacle"
    result = GuidanceEngine(locale="en").assess(
        Observation("obstacle", 0.9, distance_m=1.0, label=label), now=0
    )
    assert result.message == MESSAGES_BY_LOCALE["en"]["near_obstacle"].format(name="Obstacle")


# ---------------------------------------------------------------------------
# 7. Exact safety-critical wording
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "locale, key, expected",
    [
        ("zh-CN", "low_confidence", "不确定。"),
        ("zh-CN", "traffic_red", "红灯。"),
        ("zh-CN", "traffic_green", "绿灯，未确认。"),
        ("en", "low_confidence", "Uncertain."),
        ("en", "traffic_red", "Red light."),
        ("en", "traffic_green", "Green, unconfirmed."),
    ],
)
def test_safety_message_wording_is_pinned(locale, key, expected):
    assert MESSAGES_BY_LOCALE[locale][key] == expected


def test_traffic_green_message_does_not_authorize_crossing():
    result = GuidanceEngine(locale="en").assess(
        Observation("traffic_light", 0.95, light_state="green"), now=0
    )
    assert result.actionable is False
    assert result.message == MESSAGES_BY_LOCALE["en"]["traffic_green"]
    assert "cross" not in result.message.lower()
    assert "cannot be confirmed" in DETAILS_BY_LOCALE["en"]["traffic_green"]
