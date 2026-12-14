"""Unit tests for QuietFrame issue #32.

Covers, in three sections:
  1. The 0.70 confidence gate -- just below, exactly at, and just above.
  2. Distance-bearing vs. vision-only observations -- a near-field warning
     fires only for an obstacle that actually carries a distance reading.
  3. Device-gateway ingestion -- well-formed and malformed reports posted
     to POST /api/device/observations.

Tests only: no pipeline behaviour is changed by this file.

Intended repo path: tests/test_confidence_gate_device_gateway.py
"""

import pytest
from fastapi.testclient import TestClient

from quietframe.config import Settings
from quietframe.guidance import MESSAGES, GuidanceEngine, Observation
from quietframe.service import create_app

# ---------------------------------------------------------------------------
# 1. The 0.70 confidence gate
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("confidence", [0.69, 0.699, 0.6999])
def test_just_below_the_gate_is_withheld_not_spoken(confidence):
    # A near obstacle just under 0.70 must stay an uncertainty notice:
    # not actionable, no direction, no near-field warning.
    result = GuidanceEngine().assess(
        Observation("obstacle", confidence, distance_m=0.5, label="行人"), now=0
    )
    assert not result.actionable
    assert result.level == "status"
    assert result.message == MESSAGES["low_confidence"]
    assert "很近" not in result.message


def test_exactly_at_the_gate_is_actionable():
    # 0.70 is the threshold itself: confidence < min_confidence is False,
    # so the observation passes the gate.
    result = GuidanceEngine().assess(
        Observation("obstacle", 0.70, distance_m=0.5, label="行人"), now=0
    )
    assert result.actionable
    assert result.level == "urgent"
    assert result.message == MESSAGES["near_obstacle"].format(name="行人")


@pytest.mark.parametrize("confidence", [0.701, 0.71, 0.99])
def test_just_above_the_gate_is_actionable(confidence):
    result = GuidanceEngine().assess(
        Observation("obstacle", confidence, distance_m=0.5, label="行人"), now=0
    )
    assert result.actionable
    assert result.level == "urgent"


def test_red_light_just_below_the_gate_gives_no_direction():
    result = GuidanceEngine().assess(
        Observation("traffic_light", 0.699, light_state="red"), now=0
    )
    assert not result.actionable
    assert result.message == MESSAGES["low_confidence"]
    assert result.message != MESSAGES["traffic_red"]


def test_red_light_exactly_at_the_gate_is_an_urgent_prompt():
    result = GuidanceEngine().assess(
        Observation("traffic_light", 0.70, light_state="red"), now=0
    )
    assert not result.actionable  # a red light is a prompt, never a command
    assert result.level == "urgent"
    assert result.message == MESSAGES["traffic_red"]


def test_green_light_at_the_gate_still_never_authorizes_crossing():
    # Passing the gate does not turn a green light into permission to cross.
    result = GuidanceEngine().assess(
        Observation("traffic_light", 0.70, light_state="green"), now=0
    )
    assert not result.actionable
    assert result.level == "status"
    assert result.message == MESSAGES["traffic_green"]


@pytest.mark.parametrize(
    "min_confidence, confidence, actionable",
    [(0.5, 0.5, True), (0.5, 0.49, False), (0.9, 0.9, True), (0.9, 0.89, False)],
)
def test_gate_boundary_follows_the_configured_threshold(
    min_confidence, confidence, actionable
):
    engine = GuidanceEngine(min_confidence=min_confidence)
    result = engine.assess(Observation("crosswalk", confidence), now=0)
    assert result.actionable is actionable


def test_gate_is_checked_before_distance_validation():
    # A low-confidence observation with an invalid distance is reported as
    # uncertain, not as a distance error: the gate runs first.
    result = GuidanceEngine().assess(
        Observation("obstacle", 0.69, distance_m=-1), now=0
    )
    assert not result.actionable
    assert result.message == MESSAGES["low_confidence"]
    assert "distance is invalid" not in result.message


# ---------------------------------------------------------------------------
# 2. Distance-bearing vs. vision-only observations
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("distance_m", [0.0, 0.5, 1.0, 1.5])
def test_distance_bearing_obstacle_within_1_5m_is_a_near_warning(distance_m):
    result = GuidanceEngine().assess(
        Observation("obstacle", 0.92, distance_m=distance_m, label="路障"), now=0
    )
    assert result.actionable
    assert result.level == "urgent"
    assert result.message == MESSAGES["near_obstacle"].format(name="路障")


@pytest.mark.parametrize("distance_m", [1.51, 2.0, 10.0])
def test_distance_bearing_obstacle_beyond_1_5m_is_far_not_near(distance_m):
    result = GuidanceEngine().assess(
        Observation("obstacle", 0.92, distance_m=distance_m, label="路障"), now=0
    )
    assert result.actionable
    assert result.level == "navigation"
    assert "很近" not in result.message


def test_vision_only_obstacle_at_the_gate_is_far_not_near():
    # No distance reading, even at exactly 0.70: a general navigation note,
    # never a near-field warning.
    result = GuidanceEngine().assess(
        Observation("obstacle", 0.70, label="行人"), now=0
    )
    assert result.actionable
    assert result.level == "navigation"
    assert "很近" not in result.message


def test_distance_does_not_turn_a_crosswalk_into_a_near_warning():
    # Distance warnings are obstacle-only: a crosswalk carrying a distance
    # reading still gets the crosswalk message.
    result = GuidanceEngine().assess(
        Observation("crosswalk", 0.9, distance_m=0.5), now=0
    )
    assert result.actionable
    assert result.level == "navigation"
    assert result.message == MESSAGES["crosswalk"]
    assert "很近" not in result.message


def test_distance_does_not_turn_a_red_light_into_a_near_warning():
    result = GuidanceEngine().assess(
        Observation("traffic_light", 0.95, distance_m=0.5, light_state="red"), now=0
    )
    assert not result.actionable
    assert result.level == "urgent"
    assert result.message == MESSAGES["traffic_red"]
    assert "很近" not in result.message


# ---------------------------------------------------------------------------
# 3. Device-gateway ingestion (POST /api/device/observations)
# ---------------------------------------------------------------------------

TOKEN = "test-token"
DEVICE_ID = "test-unit"
HEADERS = {"X-Device-Token": TOKEN, "X-Device-Id": DEVICE_ID}


def device_client() -> TestClient:
    # A fresh app per test: the shared GuidanceEngine suppresses repeats of
    # the same prompt inside its 3 s cooldown, so tests must not share one.
    return TestClient(
        create_app(Settings(mode="hardware", device_ingest_token=TOKEN))
    )


def test_well_formed_near_obstacle_report_is_accepted():
    response = device_client().post(
        "/api/device/observations",
        json={"kind": "obstacle", "confidence": 0.9, "distance_m": 0.8, "label": "路障"},
        headers=HEADERS,
    )
    assert response.status_code == 200
    body = response.json()
    assert body["level"] == "urgent"
    assert body["actionable"] is True
    assert body["message"] == MESSAGES["near_obstacle"].format(name="路障")
    assert body["event"]["kind"] == "obstacle"
    assert body["event"]["confidence"] == 0.9
    assert body["event"]["actionable"] is True


def test_well_formed_crosswalk_report_is_accepted():
    response = device_client().post(
        "/api/device/observations",
        json={"kind": "crosswalk", "confidence": 0.85},
        headers=HEADERS,
    )
    assert response.status_code == 200
    assert response.json()["level"] == "navigation"
    assert response.json()["actionable"] is True


def test_well_formed_low_confidence_report_is_accepted_but_not_actionable():
    # The gateway ingests the report (200) and the gate still withholds it.
    response = device_client().post(
        "/api/device/observations",
        json={"kind": "traffic_light", "confidence": 0.69, "light_state": "red"},
        headers=HEADERS,
    )
    assert response.status_code == 200
    body = response.json()
    assert body["actionable"] is False
    assert body["level"] == "status"
    assert body["message"] == MESSAGES["low_confidence"]


def test_well_formed_report_at_the_gate_is_actionable():
    response = device_client().post(
        "/api/device/observations",
        json={"kind": "obstacle", "confidence": 0.70, "distance_m": 1.0},
        headers=HEADERS,
    )
    assert response.status_code == 200
    assert response.json()["actionable"] is True
    assert response.json()["level"] == "urgent"


def test_well_formed_vision_only_report_is_far_not_near():
    response = device_client().post(
        "/api/device/observations",
        json={"kind": "obstacle", "confidence": 0.92, "label": "行人"},
        headers=HEADERS,
    )
    assert response.status_code == 200
    body = response.json()
    assert body["actionable"] is True
    assert body["level"] == "navigation"
    assert "很近" not in body["message"]


def test_well_formed_green_light_report_is_not_actionable():
    response = device_client().post(
        "/api/device/observations",
        json={"kind": "traffic_light", "confidence": 0.95, "light_state": "green"},
        headers=HEADERS,
    )
    assert response.status_code == 200
    body = response.json()
    assert body["actionable"] is False
    assert body["message"] == MESSAGES["traffic_green"]


def test_label_at_the_80_character_limit_is_accepted():
    response = device_client().post(
        "/api/device/observations",
        json={"kind": "obstacle", "confidence": 0.9, "distance_m": 1.0, "label": "x" * 80},
        headers=HEADERS,
    )
    assert response.status_code == 200


@pytest.mark.parametrize(
    "payload",
    [
        {"kind": "traffic_light", "light_state": "red"},  # missing confidence
        {"confidence": 0.96, "light_state": "red"},  # missing kind
        {"kind": "person", "confidence": 0.9},  # unknown kind
        {"kind": "traffic_light", "confidence": 1.2, "light_state": "red"},  # > 1
        {"kind": "traffic_light", "confidence": -0.1, "light_state": "red"},  # < 0
        {"kind": "obstacle", "confidence": 0.9, "distance_m": -0.5},  # negative distance
        {"kind": "traffic_light", "confidence": 0.9, "light_state": "yellow"},  # bad state
        {"kind": "obstacle", "confidence": 0.9, "label": "x" * 81},  # label too long
    ],
)
def test_malformed_device_report_is_rejected_with_422(payload):
    # Body validation runs before the auth checks, so no headers are needed.
    response = device_client().post("/api/device/observations", json=payload)
    assert response.status_code == 422


def test_non_json_device_report_is_rejected_with_422():
    response = device_client().post(
        "/api/device/observations",
        content="not-json",
        headers={**HEADERS, "Content-Type": "application/json"},
    )
    assert response.status_code == 422


def test_device_report_with_wrong_token_is_rejected_with_401():
    response = device_client().post(
        "/api/device/observations",
        json={"kind": "traffic_light", "confidence": 0.96, "light_state": "red"},
        headers={"X-Device-Token": "wrong-token", "X-Device-Id": DEVICE_ID},
    )
    assert response.status_code == 401


def test_device_report_without_a_device_id_is_rejected_with_400():
    response = device_client().post(
        "/api/device/observations",
        json={"kind": "traffic_light", "confidence": 0.96, "light_state": "red"},
        headers={"X-Device-Token": TOKEN},
    )
    assert response.status_code == 400
