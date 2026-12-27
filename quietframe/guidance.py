"""Deterministic observation-to-guidance rules.

The engine never treats weak vision as fact: anything below the confidence
gate, any invalid value and any unknown signal becomes a non-actionable status
message. Every sentence lives in ``MESSAGES_BY_LOCALE`` so tests, speech and
the dashboard can refer to it by key.

Spoken messages are short (one to three words where possible) so they can be
heard and understood while walking. The longer explanation that used to be
spoken lives in ``DETAILS_BY_LOCALE`` and is returned as ``Guidance.detail``
for a caller that wants to offer it on request.

Traffic lights are prompts only. A red light is reported with ``urgent``
priority so it outranks navigation messages, but it is never actionable: the
engine does not make crossing decisions in either direction.

The default locale is Simplified Chinese (``zh-CN``), the language most
participants used; ``en`` is the other supported locale.

Repeat suppression is recorded only for guidance that is actually output.
``assess`` evaluates one observation and records it in the same step, because
its callers output every result. ``evaluate`` only looks: it returns what
``assess`` would return without recording anything, and ``commit`` records
the one result a caller chose to output (see ``pipeline.select_guidance``).
"""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from time import monotonic

DEFAULT_MIN_CONFIDENCE = 0.70
DEFAULT_COOLDOWN_SECONDS = 3.0
NEAR_OBSTACLE_METERS = 1.5
DEFAULT_LOCALE = "zh-CN"
LOCALES = ("zh-CN", "en")

MESSAGES_BY_LOCALE: dict[str, dict[str, str]] = {
    "zh-CN": {
        "invalid_confidence": "读数无效。",
        "low_confidence": "不确定。",
        "invalid_distance": "距离不明。",
        "traffic_red": "红灯。",
        "traffic_green": "绿灯，未确认。",
        "traffic_unknown": "灯色不明。",
        "near_obstacle": "{name}，很近。",
        "far_obstacle": "前方有障碍。",
        "crosswalk": "人行横道。",
        "unsupported": "无法提示。",
        "suppressed": "重复已省略。",
        "no_observation": "未看清。",
        "camera_stopped": "摄像头已停止。",
    },
    "en": {
        "invalid_confidence": "Invalid reading.",
        "low_confidence": "Uncertain.",
        "invalid_distance": "Distance unclear.",
        "traffic_red": "Red light.",
        "traffic_green": "Green, unconfirmed.",
        "traffic_unknown": "Light unclear.",
        "near_obstacle": "{name} close.",
        "far_obstacle": "Obstacle ahead.",
        "crosswalk": "Crosswalk.",
        "unsupported": "No prompt.",
        "suppressed": "Repeat suppressed.",
        "no_observation": "Nothing clear.",
        "camera_stopped": "The camera stopped.",
    },
}

DETAILS_BY_LOCALE: dict[str, dict[str, str]] = {
    "zh-CN": {
        "invalid_confidence": "识别结果无效，已忽略。",
        "low_confidence": "前方情况不确定，请自行仔细确认。",
        "invalid_distance": "障碍物距离无效，请自行确认周围环境。",
        "traffic_red": "看到红灯。这只是提示，不是过马路的决定：请等待，并用你平时的出行辅助方式确认。",
        "traffic_green": "看到绿灯，但无法确认是否可以通行。请用你平时的出行辅助方式自行确认。",
        "traffic_unknown": "交通灯状态不确定，请等待确认。",
        "near_obstacle": "{name}就在前方很近处。请放慢脚步并绕开。",
        "far_obstacle": "前方检测到障碍物，请注意脚下的路。",
        "crosswalk": "检测到人行横道。请保持方向，并确认信号灯。",
        "unsupported": "收到了观测，但没有为它配置提示。",
        "suppressed": "相同的提示在冷却时间内已经说过，这次不再重复。",
        "no_observation": "这一帧没有可用的观测结果，请自行仔细确认周围环境。",
    },
    "en": {
        "invalid_confidence": "Detection result is invalid and was ignored.",
        "low_confidence": "The situation ahead is uncertain. Please check carefully.",
        "invalid_distance": "Obstacle distance is invalid. Please check your surroundings yourself.",
        "traffic_red": (
            "A red light was seen. This is a prompt, not a crossing decision: wait and confirm "
            "with your usual mobility aids."
        ),
        "traffic_green": (
            "Green light detected, but crossing cannot be confirmed. Use your usual mobility aids "
            "and confirm for yourself."
        ),
        "traffic_unknown": "Traffic light state is uncertain. Please wait to confirm.",
        "near_obstacle": "{name} close ahead. Slow down and steer around it.",
        "far_obstacle": "Obstacle detected ahead. Watch the path.",
        "crosswalk": "Crosswalk detected. Keep your heading and confirm the signal.",
        "unsupported": "Observation received, but no safety message is configured for it.",
        "suppressed": "The same guidance was given inside the cooldown window, so it is not repeated.",
        "no_observation": "No usable observation in this frame. Please check your surroundings carefully.",
    },
}

# Spoken names for the labels the vision adapter and the demo use. A label not
# listed here is spoken as given.
LABELS_BY_LOCALE: dict[str, dict[str, str]] = {
    "zh-CN": {
        "obstacle": "障碍物",
        "pedestrian": "行人",
        "bicycle": "自行车",
        "car": "汽车",
        "motorcycle": "摩托车",
        "bus": "公交车",
        "train": "火车",
        "truck": "卡车",
        "dog": "狗",
        "stop sign": "停车标志",
        "roadblock": "路障",
        "unknown object": "不明物体",
        "person": "行人",
        "pole": "柱子",
        "pillar": "柱子",
        "post": "柱子",
        "bollard": "路桩",
        "cone": "锥桶",
        "traffic cone": "锥桶",
        "bench": "长椅",
        "chair": "椅子",
        "table": "桌子",
        "door": "门",
        "stairs": "台阶",
        "step": "台阶",
        "curb": "路沿",
        "wall": "墙",
        "tree": "树",
        "trash can": "垃圾桶",
        "fire hydrant": "消防栓",
        "scooter": "滑板车",
    },
    "en": {},
}

# ``MESSAGES`` is the default locale's table, kept for callers that refer to a
# sentence by key without choosing a locale.
MESSAGES = MESSAGES_BY_LOCALE[DEFAULT_LOCALE]
SUPPRESSED_MESSAGE = MESSAGES["suppressed"]
SUPPRESSED_MESSAGES = frozenset(table["suppressed"] for table in MESSAGES_BY_LOCALE.values())
DEFAULT_OBSTACLE_NAME = "obstacle"


def resolve_locale(locale: str | None) -> str:
    """Return a supported locale. ``zh``/``zh-cn`` and ``en-*`` are accepted spellings."""
    cleaned = (locale or DEFAULT_LOCALE).strip()
    lowered = cleaned.lower().replace("_", "-")
    if lowered in {"zh", "zh-cn", "zh-hans", "zh-hans-cn"}:
        return "zh-CN"
    if lowered == "en" or lowered.startswith("en-"):
        return "en"
    raise ValueError(f"locale must be one of: {', '.join(LOCALES)}")


def messages_for(locale: str | None = None) -> dict[str, str]:
    return MESSAGES_BY_LOCALE[resolve_locale(locale)]


def details_for(locale: str | None = None) -> dict[str, str]:
    return DETAILS_BY_LOCALE[resolve_locale(locale)]


def spoken_label(label: str | None, locale: str | None = None) -> str:
    """Name an obstacle in the given locale; English names start with a capital."""
    loc = resolve_locale(locale)
    name = (label or DEFAULT_OBSTACLE_NAME).strip() or DEFAULT_OBSTACLE_NAME
    name = LABELS_BY_LOCALE[loc].get(name.lower(), name)
    if loc == "en":
        return name[:1].upper() + name[1:]
    # A label with no Chinese name is spoken as the generic word, so a
    # Chinese prompt never switches language mid-sentence.
    if not any("\u4e00" <= ch <= "\u9fff" for ch in name):
        return LABELS_BY_LOCALE[loc][DEFAULT_OBSTACLE_NAME]
    return name


@dataclass(frozen=True)
class Observation:
    kind: str
    confidence: float
    distance_m: float | None = None
    light_state: str | None = None
    label: str | None = None


@dataclass(frozen=True)
class Guidance:
    level: str
    message: str
    actionable: bool
    # True only when the engine withheld a repeat inside the cooldown window.
    # Callers check this flag instead of comparing message text.
    suppressed: bool = False
    # The longer explanation behind ``message``, for a caller that offers it on
    # request. It is never spoken automatically.
    detail: str = ""


@dataclass(frozen=True)
class Assessment:
    """The result of ``GuidanceEngine.evaluate``. Nothing has been recorded yet.

    ``key`` names the ``MESSAGES`` entry behind the guidance. ``cooldown_key``
    is set only when outputting this guidance should start a cooldown window;
    it is ``None`` for plain status messages and for suppressed repeats.
    ``repeat_of`` names the message a suppressed repeat stands in for, so a
    caller can still tell that an urgent hazard is in view.
    """

    guidance: Guidance
    key: str
    cooldown_key: str | None = None
    repeat_of: str | None = None


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


class GuidanceEngine:
    """Conservative rules for the prototype. It never treats weak vision as fact."""

    def __init__(
        self,
        min_confidence: float = DEFAULT_MIN_CONFIDENCE,
        cooldown_seconds: float = DEFAULT_COOLDOWN_SECONDS,
        locale: str | None = None,
    ) -> None:
        if not isfinite(min_confidence) or not 0 <= min_confidence <= 1:
            raise ValueError("min_confidence must be finite and between 0 and 1")
        if not isfinite(cooldown_seconds) or cooldown_seconds < 0:
            raise ValueError("cooldown_seconds must be finite and non-negative")
        self.min_confidence = min_confidence
        self.cooldown_seconds = cooldown_seconds
        self.locale = resolve_locale(locale)
        self.messages = MESSAGES_BY_LOCALE[self.locale]
        self.details = DETAILS_BY_LOCALE[self.locale]
        self._last_spoken: dict[str, float] = {}

    def assess(self, observation: Observation, now: float | None = None) -> Guidance:
        """Evaluate one observation and record it as output."""
        now = monotonic() if now is None else now
        assessment = self.evaluate(observation, now=now)
        self.commit(assessment, now=now)
        return assessment.guidance

    def evaluate(self, observation: Observation, now: float | None = None) -> Assessment:
        """Return what ``assess`` would return, without recording anything."""
        now = monotonic() if now is None else now
        confidence = observation.confidence
        # NaN, strings and booleans are rejected here rather than raising later.
        if not _is_number(confidence) or not 0 <= confidence <= 1:
            return self._status("invalid_confidence")
        if confidence < self.min_confidence:
            return self._status("low_confidence")

        if observation.kind == "obstacle" and observation.distance_m is not None:
            distance = observation.distance_m
            if not _is_number(distance) or not isfinite(distance) or distance < 0:
                return self._status("invalid_distance")

        if observation.kind == "traffic_light":
            # Traffic lights are prompts only. Red keeps urgent priority so a
            # frame never drops it for a navigation message, but no light is
            # ever actionable: the engine does not decide when to cross.
            if observation.light_state == "red":
                return self._emit("traffic_red", "urgent", now, actionable=False)
            if observation.light_state == "green":
                return self._emit("traffic_green", "status", now, actionable=False)
            return self._status("traffic_unknown")

        if observation.kind == "obstacle":
            if observation.distance_m is not None and observation.distance_m <= NEAR_OBSTACLE_METERS:
                name = spoken_label(observation.label, self.locale)
                return self._emit("near_obstacle", "urgent", now, name=name)
            return self._emit("far_obstacle", "navigation", now)

        if observation.kind == "crosswalk":
            return self._emit("crosswalk", "navigation", now)
        return self._status("unsupported")

    def reset(self) -> None:
        """Forget repeat-suppression history (for example when a session restarts)."""
        self._last_spoken.clear()

    def commit(self, assessment: Assessment, now: float | None = None) -> None:
        """Record that ``assessment`` was output, starting its cooldown window."""
        if assessment.cooldown_key is None:
            return
        self._last_spoken[assessment.cooldown_key] = monotonic() if now is None else now

    def _emit(
        self, key: str, level: str, now: float, actionable: bool = True, name: str | None = None,
    ) -> Assessment:
        previous = self._last_spoken.get(key)
        if previous is not None and now - previous < self.cooldown_seconds:
            return Assessment(
                Guidance(
                    "status", self.messages["suppressed"], False, suppressed=True,
                    detail=self.details["suppressed"],
                ),
                "suppressed",
                repeat_of=key,
            )
        message = self.messages[key]
        detail = self.details[key]
        if name is not None:
            message = message.format(name=name)
            detail = detail.format(name=name)
        return Assessment(Guidance(level, message, actionable, detail=detail), key, cooldown_key=key)

    def _status(self, key: str) -> Assessment:
        return Assessment(Guidance("status", self.messages[key], False, detail=self.details[key]), key)
