import base64
import re
import shutil
import subprocess
import sys
import threading
from pathlib import Path

import pytest

from quietframe.adapters import SpeechSink
from quietframe.guidance import GuidanceEngine, Observation
from quietframe.pipeline import run_frames
from quietframe.speech import (
    EDGE_VOICES,
    EdgeSpeech,
    PriorityAnnouncer,
    Pyttsx3Speech,
    SilentSpeech,
    SpeechDependencyError,
    _player_command,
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
    assert speech.voice == EDGE_VOICES["zh-CN"]  # Chinese is the default guidance locale
    assert resolve_speech("edge", locale="en").voice == EDGE_VOICES["en"]
    assert resolve_speech("edge", voice="custom", locale="en").voice == "custom"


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


def test_piper_settings_and_dependency(monkeypatch):
    from quietframe.config import load_settings
    from quietframe.live import build_parser

    monkeypatch.setenv("QUIETFRAME_TTS", " Piper ")
    assert load_settings().tts == "piper"
    args = build_parser().parse_args(["--synthetic", "--tts", "piper", "--voice", "local.onnx"])
    assert (args.tts, args.voice) == ("piper", "local.onnx")
    monkeypatch.setenv("QUIETFRAME_TTS", "other")
    with pytest.raises(ValueError, match="QUIETFRAME_TTS"):
        load_settings()
    monkeypatch.setitem(sys.modules, "piper_tts", None)
    with pytest.raises(SpeechDependencyError, match=r"\[audio\]"):
        resolve_speech("piper")


def test_piper_live_rejects_missing_voice_before_starting_the_worker(monkeypatch, capsys):
    from types import SimpleNamespace

    from quietframe.live import main

    monkeypatch.setitem(sys.modules, "piper_tts", SimpleNamespace(PiperVoice=object))
    monkeypatch.delenv("QUIETFRAME_PIPER_MODEL", raising=False)
    assert main(["--synthetic", "--tts", "piper"]) == 2
    assert "QUIETFRAME_PIPER_MODEL" in capsys.readouterr().err


def test_piper_reuses_local_voice_and_writes_pcm(monkeypatch, tmp_path):
    import wave
    from types import SimpleNamespace

    from quietframe.speech import PiperSpeech

    loads, played = [], []

    class FakeVoice:
        @staticmethod
        def load(path):
            loads.append(path)
            return FakeVoice()

        def synthesize_wav(self, text, output):
            output.setparams((1, 2, 16000, 0, "NONE", "NONE"))
            output.writeframes(b"\x01\x00")

    def play(path):
        with wave.open(path, "rb") as clip:
            played.append(clip.readframes(1))

    monkeypatch.setitem(sys.modules, "piper_tts", SimpleNamespace(PiperVoice=FakeVoice))
    monkeypatch.delenv("QUIETFRAME_PIPER_MODEL", raising=False)
    sink = resolve_speech("piper")
    assert isinstance(sink, PiperSpeech) and isinstance(sink, SpeechSink)
    with pytest.raises(SpeechDependencyError, match="--voice"):
        sink.speak("红灯。")
    model = tmp_path / "voice.onnx"
    model.touch()
    monkeypatch.setenv("QUIETFRAME_PIPER_MODEL", str(model))
    assert resolve_speech("piper", voice="custom").voice == "custom"
    sink = PiperSpeech(player=play)
    with pytest.raises(SpeechDependencyError, match="onnx.json"):
        sink.speak("红灯。")
    model.with_suffix(".onnx.json").write_text('{"phoneme_type": "pinyin"}', encoding="utf-8")
    with pytest.raises(SpeechDependencyError, match="espeak"):
        sink.speak("红灯。")
    assert not loads
    model.with_suffix(".onnx.json").write_text('{"phoneme_type": "espeak"}', encoding="utf-8")
    sink.speak("红灯。")
    sink.speak("前方有障碍。")
    assert loads == [str(model)]
    assert played == [b"\x01\x00"] * 2


def test_piper_interrupted_synthesis_skips_only_that_clip():
    from quietframe.speech import PiperSpeech

    clips, played = [], []

    def synthesize(text, voice, path):
        clips.append(Path(path))
        assert path.endswith(".wav")
        Path(path).write_bytes(text.encode())
        if len(clips) == 1:
            sink.interrupt()

    sink = PiperSpeech(synthesizer=synthesize, player=lambda path: played.append(Path(path).read_bytes()))
    sink.speak("人行横道。")
    sink.speak("红灯。")
    assert played == ["红灯。".encode()]
    assert not any(clip.exists() for clip in clips)


def test_piper_interrupt_terminates_the_playing_process(monkeypatch):
    from quietframe.speech import PiperSpeech

    events = []

    class Process:
        def __init__(self, command):
            assert command[0] == "ffplay"
            assert command[-1].endswith(".wav")

        def wait(self):
            events.append("playing")
            sink.interrupt()

        def poll(self):
            return None

        def terminate(self):
            events.append("terminated")

    monkeypatch.setattr("quietframe.speech.shutil.which", lambda name: name if name == "ffplay" else None)
    monkeypatch.setattr("quietframe.speech.subprocess.Popen", Process)
    sink = PiperSpeech(synthesizer=lambda text, voice, path: Path(path).write_bytes(b"RIFF"))
    sink.speak("人行横道。")
    sink.interrupt()
    assert events == ["playing", "terminated"]


def test_piper_fallback_does_not_send_wav_to_mpg123(monkeypatch, tmp_path, capsys):
    from quietframe.speech import PiperSpeech

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("quietframe.speech.shutil.which", lambda name: name if name == "mpg123" else None)
    assert _player_command("clip.mp3")[0] == "mpg123"
    assert _player_command("clip.wav") is None
    sink = PiperSpeech(synthesizer=lambda text, voice, path: Path(path).write_bytes(b"RIFF"))
    assert "last-guidance.wav" in capsys.readouterr().err
    sink.speak("红灯。")
    assert (tmp_path / "demo_output" / "last-guidance.wav").read_bytes() == b"RIFF"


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


# ---------------------------------------------------------------------------
# Interruption and urgent preemption


class BlockingSink:
    """Records sentences; each one plays until interrupt() or release()."""

    enabled = True

    def __init__(self):
        self.started = []
        self.finished = []
        self.interrupts = 0
        self._stop = threading.Event()
        self.playing = threading.Event()

    def speak(self, text):
        self._stop.clear()
        self.started.append(text)
        self.playing.set()
        cut = self._stop.wait(timeout=5)
        self.playing.clear()
        self.finished.append((text, "cut" if cut else "done"))

    def interrupt(self):
        self.interrupts += 1
        self._stop.set()

    def release(self):
        self._stop.set()


def test_every_sink_can_be_interrupted():
    for sink in (SilentSpeech(), EdgeSpeech(synthesizer=lambda *a: None, player=lambda p: None),
                 Pyttsx3Speech(factory=lambda: None)):
        assert isinstance(sink, SpeechSink)
        sink.interrupt()  # safe when nothing is playing


def test_pyttsx3_interrupt_stops_the_running_engine():
    class FakeEngine:
        stopped = False

        def say(self, text):
            pass

        def runAndWait(self):
            pass

        def stop(self):
            self.stopped = True

    engine = FakeEngine()
    speech = Pyttsx3Speech(factory=lambda: engine)
    speech.speak("x")
    speech.interrupt()
    assert engine.stopped


def test_edge_interrupt_during_synthesis_skips_playback():
    played = []
    speech = EdgeSpeech(player=played.append)

    def synthesize(text, voice, path):
        Path(path).write_bytes(b"ID3fake")
        speech.interrupt()  # an urgent prompt arrived while this clip was being made

    speech._synthesizer = synthesize
    speech.speak("前方有障碍。")
    assert played == []


def test_urgent_prompt_cuts_off_a_navigation_sentence():
    sink = BlockingSink()
    announcer = PriorityAnnouncer(sink)
    try:
        announcer.announce("人行横道。")
        assert sink.playing.wait(2)
        announcer.announce("红灯。", urgent=True)
        assert announcer.wait_idle(timeout=0.2) is False  # the urgent sentence is now playing
        sink.release()
        assert announcer.wait_idle(timeout=2)
    finally:
        announcer.close()
    assert sink.started == ["人行横道。", "红灯。"]
    assert sink.finished[0] == ("人行横道。", "cut")
    assert sink.interrupts >= 1
    assert announcer.interrupted == 1


def test_urgent_prompt_drops_stale_waiting_sentences():
    sink = BlockingSink()
    announcer = PriorityAnnouncer(sink)
    try:
        announcer.announce("first")
        assert sink.playing.wait(2)
        announcer.announce("stale")             # waits behind "first"
        announcer.announce("red", urgent=True)  # cuts "first" and drops "stale"
        for _ in range(2):
            assert sink.playing.wait(2)
            sink.release()
            sink.playing.clear()
        assert announcer.wait_idle(timeout=2)
    finally:
        announcer.close()
    assert "stale" not in sink.started
    assert sink.started == ["first", "red"]


def test_ordinary_sentences_never_interrupt_and_only_the_newest_waits():
    sink = BlockingSink()
    announcer = PriorityAnnouncer(sink)
    try:
        announcer.announce("one")
        assert sink.playing.wait(2)
        announcer.announce("two")
        announcer.announce("three")  # replaces "two" while "one" is still playing
        assert sink.interrupts == 0
        for _ in range(2):
            assert sink.playing.wait(2)
            sink.release()
            sink.playing.clear()
        assert announcer.wait_idle(timeout=2)
    finally:
        announcer.close()
    assert sink.started == ["one", "three"]
    assert announcer.dropped == 1


def test_a_failing_voice_does_not_stop_the_announcer():
    class Broken:
        enabled = True

        def __init__(self):
            self.calls = 0

        def speak(self, text):
            self.calls += 1
            if self.calls == 1:
                raise RuntimeError("no audio device")

    sink = Broken()
    announcer = PriorityAnnouncer(sink)
    try:
        announcer.announce("a")
        assert announcer.wait_idle(timeout=2)
        announcer.announce("b")
        assert announcer.wait_idle(timeout=2)
    finally:
        announcer.close()
    assert sink.calls == 2


def test_pipeline_marks_urgent_guidance_when_announcing():
    class Recorder:
        enabled = True

        def __init__(self):
            self.calls = []

        def speak(self, text):
            raise AssertionError("announce should be used")

        def announce(self, text, urgent=False):
            self.calls.append((text, urgent))

    class Adapter:
        batches = [
            [Observation("crosswalk", 0.9)],
            [Observation("traffic_light", 0.95, light_state="red")],
        ]

        def analyze_image(self, _frame):
            return self.batches.pop(0)

    speech = Recorder()
    run_frames(Adapter(), frames=[0, 1], speech=speech, clock=[0, 1], engine=GuidanceEngine())
    assert speech.calls == [("人行横道。", False), ("红灯。", True)]


def test_player_command_falls_back_to_afplay_on_a_stock_mac(monkeypatch):
    monkeypatch.setattr(
        "quietframe.speech.shutil.which",
        lambda program: "/usr/bin/afplay" if program == "afplay" else None,
    )
    assert _player_command("clip.mp3") == ["afplay", "clip.mp3"]


def test_player_command_still_prefers_ffplay_over_afplay(monkeypatch):
    monkeypatch.setattr("quietframe.speech.shutil.which", lambda program: f"/usr/bin/{program}")
    assert _player_command("clip.mp3")[0] == "ffplay"


def test_edge_speech_warns_once_at_startup_when_no_player_exists(monkeypatch, capsys):
    monkeypatch.setattr("quietframe.speech.shutil.which", lambda program: None)
    EdgeSpeech()
    err = capsys.readouterr().err
    assert "no audio player found" in err
    assert "Install ffmpeg" in err


def test_edge_speech_with_a_player_does_not_warn_at_startup(monkeypatch, capsys):
    monkeypatch.setattr(
        "quietframe.speech.shutil.which",
        lambda program: "/usr/bin/afplay" if program == "afplay" else None,
    )
    EdgeSpeech()
    assert capsys.readouterr().err == ""


def test_player_command_falls_back_to_powershell_on_stock_windows(monkeypatch, capsys):
    monkeypatch.setattr("quietframe.speech.sys.platform", "win32")
    monkeypatch.setattr(
        "quietframe.speech.shutil.which",
        lambda program: r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
        if program == "powershell"
        else None,
    )
    command = _player_command("clip.mp3")
    assert command is not None
    assert command[0] == "powershell"
    assert "-Command" in command
    EdgeSpeech()
    assert capsys.readouterr().err == ""


@pytest.mark.parametrize("preferred", ["ffplay", "mpv", "mpg123"])
def test_player_command_prefers_dedicated_players_over_powershell_on_windows(monkeypatch, preferred):
    monkeypatch.setattr("quietframe.speech.sys.platform", "win32")
    monkeypatch.setattr(
        "quietframe.speech.shutil.which",
        lambda program: f"C:/bin/{program}.exe" if program in {preferred, "powershell"} else None,
    )
    command = _player_command("clip.mp3")
    assert command is not None
    assert command[0] == preferred


@pytest.mark.parametrize("platform", ["darwin", "linux"])
def test_player_command_never_uses_powershell_on_macos_or_linux(monkeypatch, platform):
    monkeypatch.setattr("quietframe.speech.sys.platform", platform)
    monkeypatch.setattr(
        "quietframe.speech.shutil.which",
        lambda program: "/usr/bin/powershell" if program == "powershell" else None,
    )
    assert _player_command("clip.mp3") is None


def test_windows_player_command_does_not_interpolate_clip_path(monkeypatch):
    monkeypatch.setattr("quietframe.speech.sys.platform", "win32")
    monkeypatch.setattr(
        "quietframe.speech.shutil.which",
        lambda program: r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
        if program == "powershell"
        else None,
    )
    plain = _player_command("clip.mp3")
    hostile = r'''C:\dir with spaces\it's "a" $(exit 99); echo PWNED `n clip.mp3'''
    quoted = _player_command(hostile)
    assert plain is not None and quoted is not None
    # The script itself is static and does not vary with or contain the clip path.
    assert quoted[:-1] == plain[:-1]
    assert all(hostile not in part and "PWNED" not in part for part in quoted)
    # The path argument is strictly a single-quoted Base64 payload that round-trips verbatim.
    arg = quoted[-1]
    assert re.fullmatch(r"'[A-Za-z0-9+/=]+'", arg)
    assert base64.b64decode(arg.strip("'")).decode("utf-8") == hostile


@pytest.mark.skipif(
    sys.platform != "win32" or shutil.which("powershell") is None,
    reason="requires Windows PowerShell",
)
def test_windows_player_command_rejects_injection_in_real_powershell(monkeypatch):
    ps_path = shutil.which("powershell")
    monkeypatch.setattr(
        "quietframe.speech.shutil.which",
        lambda program: ps_path if program == "powershell" else None,
    )
    hostile = r"""C:\nonexistent dir\it's '; Write-Output INJECTED; $(exit 42) "clip".mp3"""
    command = _player_command(hostile)
    assert command is not None and command[0] == "powershell"
    result = subprocess.run(command, capture_output=True, text=True, timeout=15, check=False)
    assert result.returncode == 1
    assert "INJECTED" not in result.stdout
    assert "INJECTED" not in result.stderr
