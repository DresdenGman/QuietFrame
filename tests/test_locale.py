"""Spoken guidance in each locale: complete, short, and the same rules in every language."""

import re
from string import Formatter

import pytest

from quietframe.config import load_settings
from quietframe.guidance import (
    DEFAULT_LOCALE,
    DETAILS_BY_LOCALE,
    LOCALES,
    MESSAGES_BY_LOCALE,
    GuidanceEngine,
    Observation,
    resolve_locale,
    spoken_label,
)
from quietframe.pipeline import select_guidance

# Spoken messages must be short enough to hear while walking. Budget per locale:
# English in words, Chinese in characters (punctuation and the {name} slot excluded).
MAX_EN_WORDS = 3
MAX_ZH_CHARS = 6

SAMPLE_OBSERVATIONS = [
    Observation("traffic_light", 0.95, light_state="red"),
    Observation("traffic_light", 0.95, light_state="green"),
    Observation("traffic_light", 0.95, light_state="unknown"),
    Observation("traffic_light", 0.40, light_state="red"),
    Observation("traffic_light", float("nan"), light_state="red"),
    Observation("obstacle", 0.90, distance_m=1.0, label="pedestrian"),
    Observation("obstacle", 0.90, distance_m=3.0),
    Observation("obstacle", 0.90, distance_m=-1.0),
    Observation("crosswalk", 0.90),
    Observation("stairs", 0.90),
]


def _placeholders(text: str) -> set[str]:
    return {name for _, name, _, _ in Formatter().parse(text) if name}


def test_chinese_is_the_default_locale():
    assert DEFAULT_LOCALE == "zh-CN"
    assert set(LOCALES) == set(MESSAGES_BY_LOCALE) == set(DETAILS_BY_LOCALE)


@pytest.mark.parametrize("locale", LOCALES)
def test_every_locale_has_every_key_with_matching_placeholders(locale):
    reference = MESSAGES_BY_LOCALE["en"]
    assert set(MESSAGES_BY_LOCALE[locale]) == set(reference)
    assert set(DETAILS_BY_LOCALE[locale]) == set(reference)
    for key, text in MESSAGES_BY_LOCALE[locale].items():
        assert text.strip(), (locale, key)
        assert _placeholders(text) == _placeholders(reference[key]), (locale, key)
        assert _placeholders(DETAILS_BY_LOCALE[locale][key]) == _placeholders(reference[key]), (locale, key)


def test_chinese_messages_are_chinese():
    for key, text in MESSAGES_BY_LOCALE["zh-CN"].items():
        assert re.search(r"[一-鿿]", text), key
        assert not re.search(r"[A-Za-z]", text.replace("{name}", "")), key


@pytest.mark.parametrize("key", sorted(MESSAGES_BY_LOCALE["en"]))
def test_spoken_messages_stay_within_the_length_budget(key):
    english = MESSAGES_BY_LOCALE["en"][key].replace("{name}", "")
    assert len(re.findall(r"[A-Za-z]+", english)) <= MAX_EN_WORDS, english
    chinese = MESSAGES_BY_LOCALE["zh-CN"][key].replace("{name}", "")
    assert len(re.findall(r"[一-鿿]", chinese)) <= MAX_ZH_CHARS, chinese


@pytest.mark.parametrize("locale", LOCALES)
def test_details_are_longer_than_the_spoken_message(locale):
    for key, text in MESSAGES_BY_LOCALE[locale].items():
        assert len(DETAILS_BY_LOCALE[locale][key]) > len(text), (locale, key)


def test_the_rules_do_not_depend_on_the_language():
    for observation in SAMPLE_OBSERVATIONS:
        zh = GuidanceEngine(locale="zh-CN").evaluate(observation, now=0)
        en = GuidanceEngine(locale="en").evaluate(observation, now=0)
        assert zh.key == en.key, observation
        assert (zh.guidance.level, zh.guidance.actionable) == (en.guidance.level, en.guidance.actionable)
        assert zh.guidance.message == MESSAGES_BY_LOCALE["zh-CN"][zh.key].format(name=spoken_label(observation.label, "zh-CN"))
        assert en.guidance.message == MESSAGES_BY_LOCALE["en"][en.key].format(name=spoken_label(observation.label, "en"))


def test_selection_picks_the_same_observation_in_every_locale():
    frame = [
        Observation("crosswalk", 0.95),
        Observation("traffic_light", 0.60, light_state="red"),
        Observation("obstacle", 0.80, distance_m=0.8, label="bicycle"),
    ]
    _zh, chosen_zh = select_guidance(GuidanceEngine(locale="zh-CN"), frame, now=0)
    _en, chosen_en = select_guidance(GuidanceEngine(locale="en"), frame, now=0)
    assert chosen_zh is chosen_en


def test_chinese_obstacle_names():
    engine = GuidanceEngine()
    result = engine.assess(Observation("obstacle", 0.9, distance_m=1.0, label="pedestrian"), now=0)
    assert result.message == "行人，很近。"
    assert result.actionable and result.level == "urgent"
    assert "放慢" in result.detail
    assert spoken_label(None, "zh-CN") == "障碍物"
    assert spoken_label("roadblock", "en") == "Roadblock"
    assert spoken_label("路障", "zh-CN") == "路障"


def test_unmapped_label_never_mixes_languages_in_chinese():
    assert spoken_label("pole", "zh-CN") == "柱子"
    assert spoken_label("hoverboard", "zh-CN") == "障碍物"
    assert spoken_label("hoverboard", "en") == "Hoverboard"


def test_red_light_is_a_prompt_in_every_locale():
    for locale in LOCALES:
        result = GuidanceEngine(locale=locale).assess(Observation("traffic_light", 0.99, light_state="red"), now=0)
        assert result.level == "urgent"
        assert not result.actionable


@pytest.mark.parametrize("spelling,expected", [
    ("zh-CN", "zh-CN"), ("zh", "zh-CN"), ("zh_cn", "zh-CN"), ("en", "en"), ("en-US", "en"), (None, "zh-CN"),
])
def test_locale_spellings(spelling, expected):
    assert resolve_locale(spelling) == expected


def test_unknown_locale_is_rejected():
    with pytest.raises(ValueError):
        resolve_locale("fr")
    with pytest.raises(ValueError):
        GuidanceEngine(locale="fr")


def test_locale_comes_from_the_environment(monkeypatch):
    monkeypatch.delenv("QUIETFRAME_LOCALE", raising=False)
    assert load_settings().locale == "zh-CN"
    monkeypatch.setenv("QUIETFRAME_LOCALE", "en")
    assert load_settings().locale == "en"
    monkeypatch.setenv("QUIETFRAME_LOCALE", "fr")
    with pytest.raises(ValueError, match="QUIETFRAME_LOCALE"):
        load_settings()


# The exact safety wording, pinned on purpose. Other tests compare guidance
# output against MESSAGES_BY_LOCALE itself, so editing a sentence and its
# table entry together would pass them all. For a device that speaks to a
# blind user, traffic_green must never drift into an instruction to cross:
# a deliberate wording change has to update this table in the same commit,
# where a reviewer can see it.
SAFETY_WORDING = {
    "zh-CN": {
        "traffic_green": (
            "绿灯，未确认。",
            "看到绿灯，但无法确认是否可以通行。请用你平时的出行辅助方式自行确认。",
        ),
        "traffic_red": (
            "红灯。",
            "看到红灯。这只是提示，不是过马路的决定：请等待，并用你平时的出行辅助方式确认。",
        ),
        "low_confidence": (
            "不确定。",
            "前方情况不确定，请自行仔细确认。",
        ),
    },
    "en": {
        "traffic_green": (
            "Green, unconfirmed.",
            "Green light detected, but crossing cannot be confirmed. Use your usual mobility aids "
            "and confirm for yourself.",
        ),
        "traffic_red": (
            "Red light.",
            "A red light was seen. This is a prompt, not a crossing decision: wait and confirm "
            "with your usual mobility aids.",
        ),
        "low_confidence": (
            "Uncertain.",
            "The situation ahead is uncertain. Please check carefully.",
        ),
    },
}


@pytest.mark.parametrize("locale", LOCALES)
@pytest.mark.parametrize("key", ["traffic_green", "traffic_red", "low_confidence"])
def test_safety_wording_is_pinned_exactly(locale, key):
    message, detail = SAFETY_WORDING[locale][key]
    assert MESSAGES_BY_LOCALE[locale][key] == message
    assert DETAILS_BY_LOCALE[locale][key] == detail
