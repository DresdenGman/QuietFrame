"""Deterministic observation-to-guidance rules.

The engine never treats weak vision as fact: anything below the confidence
gate, any invalid value and any unknown signal becomes a non-actionable status
message. Every sentence lives in
``MESSAGES`` so tests, speech and the dashboard can refer to it by key.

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

MESSAGES = {
    "invalid_confidence": "Detection result is invalid and was ignored.",
    "low_confidence": "The situation ahead is uncertain. Please check carefully.",
    "invalid_distance": "Obstacle distance is invalid. Please check your surroundings yourself.",
    "traffic_red": "Red light. Please stop and wait.",
    "traffic_green": "Green light detected, but crossing cannot be confirmed. Use your usual mobility aids and confirm for yourself.",
    "traffic_unknown": "Traffic light state is uncertain. Please wait to confirm.",
    "near_obstacle": "{name} close ahead. Slow down and steer around it.",
    "far_obstacle": "Obstacle detected ahead. Watch the path.",
    "crosswalk": "Crosswalk detected. Keep your heading and confirm the signal.",
    "unsupported": "Observation received, but no safety message is configured for it.",
    "suppressed": "Repeated message suppressed.",
}
SUPPRESSED_MESSAGE = MESSAGES["suppressed"]
DEFAULT_OBSTACLE_NAME = "obstacle"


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
    ) -> None:
        if not isfinite(min_confidence) or not 0 <= min_confidence <= 1:
            raise ValueError("min_confidence must be finite and between 0 and 1")
        if not isfinite(cooldown_seconds) or cooldown_seconds < 0:
            raise ValueError("cooldown_seconds must be finite and non-negative")
        self.min_confidence = min_confidence
        self.cooldown_seconds = cooldown_seconds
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
            return _status("invalid_confidence")
        if confidence < self.min_confidence:
            return _status("low_confidence")

        if observation.kind == "obstacle" and observation.distance_m is not None:
            distance = observation.distance_m
            if not _is_number(distance) or not isfinite(distance) or distance < 0:
                return _status("invalid_distance")

        if observation.kind == "traffic_light":
            if observation.light_state == "red":
                return self._emit("traffic_red", "urgent", MESSAGES["traffic_red"], now)
            if observation.light_state == "green":
                return self._emit(
                    "traffic_green", "status", MESSAGES["traffic_green"], now, actionable=False,
                )
            return _status("traffic_unknown")

        if observation.kind == "obstacle":
            if observation.distance_m is not None and observation.distance_m <= NEAR_OBSTACLE_METERS:
                name = (observation.label or DEFAULT_OBSTACLE_NAME).strip() or DEFAULT_OBSTACLE_NAME
                message = MESSAGES["near_obstacle"].format(name=name[:1].upper() + name[1:])
                return self._emit("near_obstacle", "urgent", message, now)
            return self._emit("far_obstacle", "navigation", MESSAGES["far_obstacle"], now)

        if observation.kind == "crosswalk":
            return self._emit("crosswalk", "navigation", MESSAGES["crosswalk"], now)
        return _status("unsupported")

    def reset(self) -> None:
        """Forget repeat-suppression history (for example when a session restarts)."""
        self._last_spoken.clear()

    def commit(self, assessment: Assessment, now: float | None = None) -> None:
        """Record that ``assessment`` was output, starting its cooldown window."""
        if assessment.cooldown_key is None:
            return
        self._last_spoken[assessment.cooldown_key] = monotonic() if now is None else now

    def _emit(self, key: str, level: str, message: str, now: float, actionable: bool = True) -> Assessment:
        previous = self._last_spoken.get(key)
        if previous is not None and now - previous < self.cooldown_seconds:
            return Assessment(
                Guidance("status", SUPPRESSED_MESSAGE, False, suppressed=True), "suppressed", repeat_of=key,
            )
        return Assessment(Guidance(level, message, actionable), key, cooldown_key=key)


def _status(key: str) -> Assessment:
    return Assessment(Guidance("status", MESSAGES[key], False), key)
