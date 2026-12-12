from pathlib import Path

import pytest

from quietframe.adapters import SpeechSink
from quietframe.speech import (
    EdgeSpeech,
    Pyttsx3Speech,
    SilentSpeech,
    SpeechDependencyError,
    resolve_speech,
)


def test_silent_speech_is_the_default_and_matches_the_contract():
    speech = resolve_speech("none")
    assert isinstance(speech, SilentSpeech)
    assert isinstance(speech, SpeechSink)
    assert speech.enabled is False
    speech.speak("Red light. Please stop and wait.")


def test_unknown_tts_is_rejected():
    with pytest.raises(ValueError):
        resolve_speech("cloud")


def test_missing_edge_tts_explains_the_optional_extra(monkeypatch):
    monkeypatch.setattr("quietframe.speech.edge_tts_available", lambda: False)
    with pytest.raises(SpeechDependencyError, match=r"\[audio\]"):
        resolve_speech("edge")


def test_edge_resolver_can_build_a_sink_when_the_package_exists(monkeypatch):
    monkeypatch.setattr("quietframe.speech.edge_tts_available", lambda: True)
    speech = resolve_speech("edge")
    assert isinstance(speech, EdgeSpeech)
    assert speech.enabled is True


def test_edge_speech_plays_injected_audio_without_a_network_call():
    seen = {}

    def synthesize(text, voice, path):
        seen["text"] = text
        seen["voice"] = voice
        Path(path).write_bytes(b"ID3fake")

    played = []
    speech = EdgeSpeech(voice="en-US-AriaNeural", synthesizer=synthesize, player=played.append)
    speech.speak("Red light. Please stop and wait.")
    assert seen["text"] == "Red light. Please stop and wait."
    assert played[0].endswith(".mp3")


def test_pyttsx3_uses_the_injected_engine():
    class FakeEngine:
        def __init__(self):
            self.said = []
            self.waited = False

        def say(self, text):
            self.said.append(text)

        def runAndWait(self):
            self.waited = True

    engine = FakeEngine()
    Pyttsx3Speech(factory=lambda: engine).speak("Please check carefully.")
    assert engine.said == ["Please check carefully."]
    assert engine.waited


def test_missing_pyttsx3_explains_the_optional_extra(monkeypatch):
    monkeypatch.setattr("quietframe.speech.pyttsx3_available", lambda: False)
    with pytest.raises(SpeechDependencyError, match=r"\[audio\]"):
        resolve_speech("pyttsx3")
