"""Connect observations to GuidanceEngine and optional speech.

``select_guidance`` picks one message per frame in this order:

1. new urgent guidance (a red-light prompt, a near obstacle) that has not been
   suppressed as a repeat. A red light is urgent but never actionable: it is a
   prompt, not a crossing decision;
2. a suppressed repeat of urgent guidance: while a red light or near obstacle
   stays in view inside its cooldown window, it yields to a new urgent prompt
   but still outputs the silent repeat status rather than an uncertainty status
   or navigation message;
3. an uncertainty status about a hazard: a traffic light or obstacle below the
   confidence gate or with an invalid confidence score, a traffic light in an
   unknown state, or an obstacle with an invalid distance;
4. other actionable guidance (navigation messages such as a crosswalk or a far
   obstacle);
5. every other non-actionable status.

Ties within each step go to the higher-confidence observation. An uncertain
traffic light therefore is never dropped in favour of a navigation message.

Selection does not rewrite messages: low confidence, unknown signals, and green
lights stay whatever the engine already returns. Every observation is evaluated
without being recorded, and only the selected guidance starts a cooldown window,
so a message that was never output cannot be suppressed as a repeat later.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from time import monotonic

from .guidance import (
    DEFAULT_LOCALE,
    DETAILS_BY_LOCALE,
    MESSAGES_BY_LOCALE,
    Assessment,
    Guidance,
    GuidanceEngine,
    Observation,
)
from .speech import SilentSpeech, utterance_for


def no_observation(locale: str) -> Guidance:
    """The status for a frame with no usable observation, in the engine's locale."""
    return Guidance(
        "status",
        MESSAGES_BY_LOCALE[locale]["no_observation"],
        False,
        detail=DETAILS_BY_LOCALE[locale]["no_observation"],
    )


NO_OBSERVATION = no_observation(DEFAULT_LOCALE)

HAZARD_KINDS = frozenset({"traffic_light", "obstacle"})
UNCERTAINTY_KEYS = frozenset({"low_confidence", "invalid_confidence", "traffic_unknown", "invalid_distance"})
URGENT_KEYS = frozenset({"traffic_red", "near_obstacle"})


@dataclass(frozen=True)
class FrameResult:
    guidance: Guidance
    observation: Observation | None
    observations: list[Observation]


def observation_to_dict(observation: Observation) -> dict:
    return {
        "kind": observation.kind,
        "confidence": observation.confidence,
        "distance_m": observation.distance_m,
        "light_state": observation.light_state,
        "label": observation.label,
    }


def _sortable_confidence(value: object) -> float:
    """Confidence used for ordering only; invalid readings sort last.

    Mirrors ``GuidanceEngine.evaluate``: booleans, strings, ``None``, NaN
    and values outside 0-1 are invalid, so they order below every valid
    confidence instead of raising ``TypeError`` when compared with one.
    The guidance itself still comes from ``evaluate``, unchanged.
    """
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return -1.0
    try:
        confidence = float(value)
    except OverflowError:  # int too large for a float, e.g. 10**400
        return -1.0
    return confidence if isfinite(confidence) and 0 <= confidence <= 1 else -1.0


def select_guidance(
    engine: GuidanceEngine,
    observations: list[Observation],
    now: float | None = None,
) -> tuple[Guidance, Observation | None]:
    if not observations:
        return no_observation(engine.locale), None
    moment = monotonic() if now is None else now
    ranked = sorted(
        observations, key=lambda item: _sortable_confidence(item.confidence), reverse=True
    )
    assessed = [(item, engine.evaluate(item, now=moment)) for item in ranked]

    def sort_key(pair: tuple[Observation, Assessment]) -> tuple[int, float]:
        item, assessment = pair
        guidance = assessment.guidance
        if assessment.key in URGENT_KEYS:
            band = 0
        elif guidance.suppressed and assessment.repeat_of in URGENT_KEYS:
            band = 1  # yields to new urgent, still beats lower bands
        elif item.kind in HAZARD_KINDS and assessment.key in UNCERTAINTY_KEYS:
            band = 2
        elif guidance.actionable:
            band = 3
        else:
            band = 4
        return (band, -_sortable_confidence(item.confidence))

    chosen, assessment = min(assessed, key=sort_key)
    engine.commit(assessment, now=moment)
    return assessment.guidance, chosen


def analyze_frame(
    frame: bytes,
    engine: GuidanceEngine,
    *,
    detector: str = "heuristic",
    weights: str | None = None,
    now: float | None = None,
) -> FrameResult:
    from .vision import build_adapter

    observations = list(build_adapter(detector, weights).analyze(frame))
    guidance, chosen = select_guidance(engine, observations, now=now)
    return FrameResult(guidance, chosen, observations)


class FrameObservationSource:
    """Yield every observation from a sequence of decoded frames."""

    def __init__(self, frames, adapter) -> None:
        self.frames = frames
        self.adapter = adapter

    def observations(self):
        for frame in self.frames:
            yield from self.adapter.analyze_image(frame)


def iter_guidance(
    adapter,
    frames,
    *,
    engine: GuidanceEngine | None = None,
    speech=None,
    clock: list[float] | None = None,
    time_source=None,
    min_confidence: float = 0.70,
    cooldown_seconds: float = 3.0,
):
    """Assess each frame as it arrives and optionally speak the sentence.

    ``clock`` is a per-frame timestamp in the same units as the engine cooldown.
    The command-line tool passes wall-clock time. Tests pass an explicit clock.
    The same uncertainty sentence is not spoken again inside the cooldown;
    the engine's own repeat suppression is left unchanged.

    A ``speech`` object with an ``announce(text, urgent=...)`` method (see
    ``speech.PriorityAnnouncer``) is given the priority of each sentence, so an
    urgent prompt can cut off a navigation sentence that is still playing.
    """
    engine = engine or GuidanceEngine(min_confidence=min_confidence, cooldown_seconds=cooldown_seconds)
    speech = speech if speech is not None else SilentSpeech()
    uncertainty_sentences = {MESSAGES_BY_LOCALE[engine.locale][key] for key in UNCERTAINTY_KEYS}
    uncertainty_spoken_at: dict[str, float] = {}
    last_text: str | None = None
    last_at: float | None = None
    for index, frame in enumerate(frames):
        if clock is not None:
            now = float(clock[index])
        elif time_source is not None:
            now = float(time_source())
        else:
            now = float(index)
        observations = list(adapter.analyze_image(frame))
        guidance, _chosen = select_guidance(engine, observations, now=now)
        text = utterance_for(guidance)
        spoken = False
        if text is not None and getattr(speech, "enabled", True):
            is_uncertainty = text in uncertainty_sentences
            if is_uncertainty:
                previous = uncertainty_spoken_at.get(text)
            else:
                previous = last_at if last_text == text else None
            repeat = previous is not None and (now - previous) < engine.cooldown_seconds
            if not repeat:
                announce = getattr(speech, "announce", None)
                if announce is not None:
                    announce(text, urgent=guidance.level == "urgent")
                else:
                    speech.speak(text)
                spoken = True
                last_text = text
                last_at = now
                if is_uncertainty:
                    uncertainty_spoken_at[text] = now
        yield {
            "frame": index,
            "observations": [observation_to_dict(item) for item in observations],
            "level": guidance.level,
            "message": guidance.message,
            "actionable": guidance.actionable,
            "suppressed": guidance.suppressed,
            "spoken": spoken,
        }


def run_frames(
    adapter,
    frames,
    *,
    engine: GuidanceEngine | None = None,
    speech=None,
    clock: list[float] | None = None,
    time_source=None,
    min_confidence: float = 0.70,
    cooldown_seconds: float = 3.0,
) -> list[dict]:
    return list(iter_guidance(
        adapter,
        frames,
        engine=engine,
        speech=speech,
        clock=clock,
        time_source=time_source,
        min_confidence=min_confidence,
        cooldown_seconds=cooldown_seconds,
    ))
