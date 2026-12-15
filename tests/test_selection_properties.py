"""Exhaustive checks of select_guidance over a grid of observations.

The grid covers every observation kind the engine knows, every light state,
near, far and missing distances, and confidences on both sides of the gate.
Every pair of observations in one frame is checked, so these act as
property tests without an extra dependency.
"""

from itertools import product

import pytest

from quietframe.guidance import (
    MESSAGES,
    SUPPRESSED_MESSAGE,
    GuidanceEngine,
    Observation,
    spoken_label,
)
from quietframe.pipeline import run_frames, select_guidance

CONFIDENCES = [0.0, 0.3, 0.65, 0.6999, 0.70, 0.85, 1.0]
TEMPLATES = [
    {"kind": "traffic_light", "light_state": "red"},
    {"kind": "traffic_light", "light_state": "green"},
    {"kind": "traffic_light", "light_state": "yellow"},
    {"kind": "traffic_light", "light_state": None},
    {"kind": "obstacle", "distance_m": 1.0, "label": "pole"},
    {"kind": "obstacle", "distance_m": 3.0, "label": "pole"},
    {"kind": "obstacle", "distance_m": None},
    {"kind": "crosswalk"},
    {"kind": "stairs"},
]
OBSERVATIONS = [Observation(confidence=c, **t) for t, c in product(TEMPLATES, CONFIDENCES)]
PAIRS = list(product(OBSERVATIONS, repeat=2))
GATES = [0.5, 0.70, 0.9]

UNCERTAIN_LIGHT_MESSAGES = {MESSAGES["low_confidence"], MESSAGES["traffic_unknown"]}
HAZARD_UNCERTAINTY_MESSAGES = UNCERTAIN_LIGHT_MESSAGES | {MESSAGES["invalid_distance"]}


def is_uncertain_light(observation: Observation, gate: float) -> bool:
    if observation.kind != "traffic_light":
        return False
    return observation.confidence < gate or observation.light_state not in {"red", "green"}


@pytest.mark.parametrize("gate", GATES)
def test_nothing_below_the_gate_is_ever_actionable(gate):
    for observation in OBSERVATIONS:
        if observation.confidence < gate:
            assert not GuidanceEngine(min_confidence=gate).assess(observation, now=0).actionable
    for frame in PAIRS:
        guidance, chosen = select_guidance(GuidanceEngine(min_confidence=gate), list(frame), now=0)
        if guidance.actionable:
            assert chosen.confidence >= gate
        if all(item.confidence < gate for item in frame):
            assert not guidance.actionable


@pytest.mark.parametrize("gate", GATES)
def test_an_uncertain_traffic_light_is_never_dropped_for_a_navigation_message(gate):
    checked = 0
    for frame in PAIRS:
        if not any(is_uncertain_light(item, gate) for item in frame):
            continue
        guidance, _chosen = select_guidance(GuidanceEngine(min_confidence=gate), list(frame), now=0)
        if guidance.level == "urgent":
            continue  # urgent hazards (a near obstacle, a red-light prompt) still come first
        checked += 1
        assert guidance.level != "navigation"
        assert guidance.message in HAZARD_UNCERTAINTY_MESSAGES
    assert checked > 0


def test_urgent_actionable_guidance_still_outranks_an_uncertain_light():
    frame = [
        Observation("traffic_light", 0.65, light_state="red"),
        Observation("obstacle", 0.80, distance_m=1.0, label="pole"),
    ]
    guidance, chosen = select_guidance(GuidanceEngine(), frame, now=0)
    assert guidance.actionable and guidance.level == "urgent"
    assert chosen.kind == "obstacle"


def test_cooldown_applies_only_to_messages_that_were_output():
    for frame, follow_up in product(PAIRS, OBSERVATIONS):
        engine = GuidanceEngine()
        first, chosen = select_guidance(engine, list(frame), now=0)
        second, _ = select_guidance(engine, [follow_up], now=1)

        # A fresh engine says which cooldown each message would start.
        output_key = GuidanceEngine().evaluate(chosen, now=0).cooldown_key
        follow_key = GuidanceEngine().evaluate(follow_up, now=0).cooldown_key
        expected = not first.suppressed and output_key is not None and output_key == follow_key
        assert second.suppressed == expected, (frame, follow_up, first)
        if second.suppressed:
            assert second.message == SUPPRESSED_MESSAGE


def test_evaluate_records_nothing_and_commit_records_the_output():
    engine = GuidanceEngine()
    red = Observation("traffic_light", 0.95, light_state="red")
    for _ in range(3):
        assert not engine.evaluate(red, now=0).guidance.suppressed
    engine.commit(engine.evaluate(red, now=0), now=0)
    assert engine.evaluate(red, now=1).guidance.suppressed
    assert not engine.evaluate(red, now=3).guidance.suppressed


# Regression: an observation that lost arbitration used to start a cooldown,
# so its first real output in the next frame was suppressed.
def test_regression_unspoken_obstacle_is_not_suppressed_in_the_next_frame():
    engine = GuidanceEngine()
    red = Observation("traffic_light", 0.95, light_state="red")
    pole = Observation("obstacle", 0.80, distance_m=1.0, label="pole")

    first, chosen = select_guidance(engine, [red, pole], now=0)
    assert chosen is red
    assert first.message == MESSAGES["traffic_red"]

    second, chosen = select_guidance(engine, [pole], now=1)
    assert chosen is pole
    assert not second.suppressed
    assert second.actionable
    assert second.message == MESSAGES["near_obstacle"].format(name=spoken_label("pole"))


def test_regression_unspoken_obstacle_through_run_frames():
    red = Observation("traffic_light", 0.95, light_state="red")
    pole = Observation("obstacle", 0.80, distance_m=1.0, label="pole")

    class Adapter:
        batches = [[red, pole], [pole]]

        def analyze_image(self, _frame):
            return self.batches.pop(0)

    rows = run_frames(Adapter(), frames=[0, 1], clock=[0, 1])
    assert [row["message"] for row in rows] == [
        MESSAGES["traffic_red"],
        MESSAGES["near_obstacle"].format(name=spoken_label("pole")),
    ]
    assert [row["suppressed"] for row in rows] == [False, False]


# Regression: a crosswalk used to outrank an uncertain red light, so the user
# heard "keep your heading" and no uncertainty notice.
def test_regression_uncertain_red_light_outranks_a_crosswalk():
    frame = [
        Observation("traffic_light", 0.65, light_state="red"),
        Observation("crosswalk", 0.85),
    ]
    guidance, chosen = select_guidance(GuidanceEngine(), frame, now=0)
    assert chosen.kind == "traffic_light"
    assert not guidance.actionable
    assert guidance.message == MESSAGES["low_confidence"]
    assert "Keep your heading" not in guidance.message


def test_red_light_repeat_is_not_replaced_by_navigation():
    """A red light still in view inside its cooldown must not let a crosswalk message through."""
    engine = GuidanceEngine()
    red = Observation(kind="traffic_light", confidence=0.95, light_state="red")
    crosswalk = Observation(kind="crosswalk", confidence=0.85)
    first, _ = select_guidance(engine, [red], now=0.0)
    assert first.level == "urgent"
    second, chosen = select_guidance(engine, [red, crosswalk], now=1.0)
    assert chosen is red
    assert second.suppressed
    assert not second.actionable


def test_near_obstacle_repeat_is_not_replaced_by_navigation():
    engine = GuidanceEngine()
    pole = Observation(kind="obstacle", confidence=0.9, distance_m=1.0, label="pole")
    crosswalk = Observation(kind="crosswalk", confidence=0.95)
    select_guidance(engine, [pole], now=0.0)
    guidance, chosen = select_guidance(engine, [pole, crosswalk], now=1.0)
    assert chosen is pole
    assert guidance.suppressed


def test_invalid_confidence_traffic_light_outranks_navigation():
    engine = GuidanceEngine()
    light = Observation(kind="traffic_light", confidence=float("nan"), light_state="red")
    crosswalk = Observation(kind="crosswalk", confidence=0.85)
    guidance, chosen = select_guidance(engine, [light, crosswalk], now=0.0)
    assert chosen is light
    assert not guidance.actionable
