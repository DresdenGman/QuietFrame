import pytest

from quietframe.guidance import DEFAULT_LOCALE, MESSAGES, MESSAGES_BY_LOCALE, GuidanceEngine, Observation


def test_red_light_is_an_urgent_prompt_but_never_a_command():
    result = GuidanceEngine().assess(Observation("traffic_light", 0.95, light_state="red"), now=0)
    assert result.level == "urgent"
    assert not result.actionable
    assert result.message == MESSAGES["traffic_red"]


def test_chinese_is_the_default_locale():
    engine = GuidanceEngine()
    assert DEFAULT_LOCALE == "zh-CN"
    assert engine.locale == "zh-CN"
    assert engine.assess(Observation("crosswalk", 0.9), now=0).message == "人行横道。"


def test_english_locale_speaks_english():
    result = GuidanceEngine(locale="en").assess(Observation("traffic_light", 0.95, light_state="red"), now=0)
    assert result.message == MESSAGES_BY_LOCALE["en"]["traffic_red"] == "Red light."


def test_obstacle_without_a_distance_does_not_become_a_near_field_warning():
    result = GuidanceEngine().assess(Observation("obstacle", 0.92, label="pedestrian"), now=0)
    assert result.actionable
    assert result.level == "navigation"
    assert "很近" not in result.message


def test_low_confidence_never_becomes_a_direction():
    result = GuidanceEngine().assess(Observation("obstacle", 0.40, distance_m=0.5), now=0)
    assert not result.actionable
    assert result.message == MESSAGES["low_confidence"]


def test_repeated_alert_is_suppressed():
    engine = GuidanceEngine(cooldown_seconds=3)
    event = Observation("obstacle", 0.9, distance_m=1.0)
    assert engine.assess(event, now=0).actionable
    assert not engine.assess(event, now=1).actionable


def test_green_light_never_authorizes_crossing_even_at_full_confidence():
    result = GuidanceEngine(locale="en").assess(Observation("traffic_light", 1.0, light_state="green"), now=0)
    assert result.level == "status"
    assert not result.actionable
    assert "unconfirmed" in result.message
    assert "cannot be confirmed" in result.detail
    assert "then cross" not in result.message


def test_informational_green_light_retains_repeat_suppression():
    engine = GuidanceEngine()
    event = Observation("traffic_light", .95, light_state="green")
    first = engine.assess(event, now=0)
    repeated = engine.assess(event, now=1)
    resumed = engine.assess(event, now=3)
    assert not first.actionable and not repeated.actionable and not resumed.actionable
    assert repeated.suppressed and repeated.message == MESSAGES["suppressed"]
    assert resumed.message == first.message


@pytest.mark.parametrize("distance", [-1, float("nan"), float("inf"), -float("inf")])
def test_invalid_distance_cannot_emit_actionable_obstacle_warning(distance):
    result = GuidanceEngine().assess(Observation("obstacle", .95, distance_m=distance), now=0)
    assert not result.actionable
    assert result.message == MESSAGES["invalid_distance"]


@pytest.mark.parametrize("confidence", [-.1, 1.1, float("nan"), float("inf")])
def test_invalid_confidence_is_not_actionable(confidence):
    assert not GuidanceEngine().assess(Observation("crosswalk", confidence), now=0).actionable


@pytest.mark.parametrize("kwargs", [
    {"min_confidence": float("nan")}, {"min_confidence": -.1},
    {"min_confidence": 1.1}, {"cooldown_seconds": -1},
    {"cooldown_seconds": float("inf")},
])
def test_invalid_engine_settings_are_rejected(kwargs):
    with pytest.raises(ValueError):
        GuidanceEngine(**kwargs)
