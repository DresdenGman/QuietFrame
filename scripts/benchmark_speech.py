#!/usr/bin/env python3
"""Time each speech backend from a prompt being ready to audio starting.

Every installed backend (``none``, ``edge``, ``pyttsx3``, ``piper``) speaks the
fixed zh-CN guidance sentences, and the script prints the median and p95 in
milliseconds per backend. The timer starts just before ``speak`` and stops when
audio would start:

- ``edge`` and ``piper``: when the finished clip is handed to the player. The
  clip is not played, so player start-up is not included.
- ``pyttsx3``: at the engine's ``started-utterance`` event. This backend speaks
  aloud.
- ``none``: when ``speak`` returns.

``edge`` sends each sentence to Microsoft's online speech service. ``piper``
needs ``QUIETFRAME_PIPER_MODEL`` set to a local voice. The first ``piper``
prompt includes loading the voice, as it does in live guidance.

A backend that is not installed is reported as ``skipped`` with its install
hint and does not change the exit code. ``--fake`` swaps every synthesizer for
a fake one on a fake clock, so the run is offline and its output fixed; those
numbers are not measurements.

Usage:
    python scripts/benchmark_speech.py
    python scripts/benchmark_speech.py --fake
"""

from __future__ import annotations

import argparse
import math
import sys
import time

from quietframe.guidance import MESSAGES_BY_LOCALE, spoken_label
from quietframe.speech import (
    EdgeSpeech,
    PiperSpeech,
    Pyttsx3Speech,
    SilentSpeech,
    SpeechDependencyError,
    _piper_voice,
    edge_tts_available,
    pyttsx3_available,
)

BACKENDS = ("none", "edge", "pyttsx3", "piper")
INSTALL_HINT = "Install the audio extra: pip install -e '.[audio]'"
FAKE_MS_PER_CHARACTER = 10


def prompts() -> list[str]:
    """Every zh-CN guidance sentence a user can hear, in table order."""
    table = MESSAGES_BY_LOCALE["zh-CN"]
    name = spoken_label("person", "zh-CN")
    return [text.format(name=name) for key, text in table.items() if key != "suppressed"]


def percentile(values: list[float], pct: float) -> float:
    """Linear interpolation between closest ranks (numpy's default method)."""
    if not values:
        raise ValueError("percentile needs at least one value")
    ordered = sorted(values)
    rank = (len(ordered) - 1) * pct / 100
    low, high = math.floor(rank), math.ceil(rank)
    return ordered[low] + (ordered[high] - ordered[low]) * (rank - low)


class FakeClock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now

    def advance(self, text: str) -> None:
        self.now += len(text) * FAKE_MS_PER_CHARACTER / 1000


class _FakeEngine:
    def __init__(self, clock: FakeClock, on_audio) -> None:
        self._clock, self._on_audio, self._text = clock, on_audio, ""

    def say(self, text: str) -> None:
        self._text = text

    def runAndWait(self) -> None:
        self._clock.advance(self._text)
        self._on_audio()

    def stop(self) -> None:
        return None


def build_sink(name: str, on_audio, fake_clock: FakeClock | None = None):
    """Return a speech sink that calls ``on_audio`` when audio would start.

    Raises ``SpeechDependencyError`` when the backend cannot run here.
    """
    player = lambda _path: on_audio()  # noqa: E731
    if name == "none":
        return SilentSpeech()
    if fake_clock is not None:
        synthesizer = lambda text, _voice, _path: fake_clock.advance(text)  # noqa: E731
        if name == "edge":
            return EdgeSpeech(synthesizer=synthesizer, player=player)
        if name == "piper":
            return PiperSpeech(voice="fake.onnx", synthesizer=synthesizer, player=player)
        engine = _FakeEngine(fake_clock, on_audio)
        return Pyttsx3Speech(factory=lambda: engine)
    if name == "edge":
        if not edge_tts_available():
            raise SpeechDependencyError(f"edge-tts is not installed. {INSTALL_HINT}")
        return EdgeSpeech(player=player)
    if name == "piper":
        _piper_voice()
        sink = PiperSpeech(player=player)
        sink.validate_voice()
        return sink
    if not pyttsx3_available():
        raise SpeechDependencyError(f"pyttsx3 is not installed. {INSTALL_HINT}")
    import pyttsx3

    try:
        engine = pyttsx3.init()
    except Exception as error:  # noqa: BLE001 - a missing OS voice is a skip, not a crash
        raise SpeechDependencyError("pyttsx3 could not start. On Linux, install an espeak voice.") from error
    engine.connect("started-utterance", lambda _name: on_audio())
    return Pyttsx3Speech(factory=lambda: engine)


def measure(name: str, texts: list[str], repeat: int, clock, fake_clock: FakeClock | None = None) -> list[float]:
    """Milliseconds from ``speak`` to audio start, one sample per spoken prompt."""
    started: list[float] = []
    sink = build_sink(name, lambda: started.append(clock()), fake_clock)
    samples = []
    for _ in range(repeat):
        for text in texts:
            started.clear()
            begin = clock()
            sink.speak(text)
            end = started[0] if started else clock()
            samples.append((end - begin) * 1000)
    return samples


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fake", action="store_true", help="offline fake synthesizers on a fake clock")
    parser.add_argument("--repeat", type=int, default=3, help="passes over the prompt set (default 3)")
    args = parser.parse_args(argv)
    if args.repeat < 1:
        parser.error("--repeat must be at least 1")

    fake_clock = FakeClock() if args.fake else None
    clock = fake_clock or time.perf_counter
    texts = prompts()
    if args.fake:
        print("Fake synthesizers: these numbers are not measurements.")
    print(f"{'backend':<8} {'samples':>7} {'median_ms':>10} {'p95_ms':>8}")
    failed = False
    for name in BACKENDS:
        try:
            samples = measure(name, texts, args.repeat, clock, fake_clock)
        except SpeechDependencyError as error:
            print(f"{name:<8} skipped  {error}")
            continue
        except Exception as error:  # noqa: BLE001 - report it and still time the other backends
            print(f"{name:<8} failed   {type(error).__name__}: {error}")
            failed = True
            continue
        print(f"{name:<8} {len(samples):>7} {percentile(samples, 50):>10.1f} {percentile(samples, 95):>8.1f}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
