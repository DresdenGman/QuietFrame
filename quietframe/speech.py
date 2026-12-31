"""Optional spoken playback for guidance text.

Speech is off unless a caller selects it. ``edge-tts`` sends the sentence to
Microsoft's online speech service and does not send the camera frame.
``pyttsx3`` keeps synthesis on the machine and needs an operating-system voice
such as espeak. ``piper`` uses a local ONNX voice and plays WAV clips.

Every sink can be interrupted. ``PriorityAnnouncer`` puts one worker thread in
front of a sink so that an urgent prompt cuts off whatever is playing and
replaces anything still waiting, while ordinary sentences queue behind it and
only the newest waiting one is kept (stale guidance is worse than none).
"""

from __future__ import annotations

import base64
import json
import os
import shutil
import subprocess
import sys
import threading
from collections import deque
from pathlib import Path

from .guidance import SUPPRESSED_MESSAGES, Guidance, resolve_locale

# Default edge-tts voice for each guidance locale.
EDGE_VOICES = {"zh-CN": "zh-CN-XiaoxiaoNeural", "en": "en-US-AriaNeural"}


class SpeechDependencyError(RuntimeError):
    """Raised when optional speech code cannot run in this environment."""


def utterance_for(guidance: Guidance) -> str | None:
    """Return the sentence to speak, or None when the engine suppressed a repeat."""
    if guidance.suppressed or guidance.message in SUPPRESSED_MESSAGES:
        return None
    return guidance.message or None


def edge_tts_available() -> bool:
    try:
        import edge_tts  # noqa: F401
    except ImportError:
        return False
    return True


def pyttsx3_available() -> bool:
    try:
        import pyttsx3  # noqa: F401
    except ImportError:
        return False
    return True


class SilentSpeech:
    """Text-only stand-in used by the classic demo and by tests."""

    enabled = False

    def speak(self, text: str) -> None:
        return None

    def interrupt(self) -> None:
        return None


class _ClipSpeech:
    """Synthesise one temporary clip at a time for the announcer worker."""

    def __init__(self, voice, synthesizer, player, *, suffix: str, backend: str) -> None:
        self._suffix = suffix
        self.voice = voice
        self.enabled = True
        self._synthesizer = synthesizer
        self._player = player
        self._lock = threading.Lock()
        self._process: subprocess.Popen | None = None
        self._interrupted = False
        if player is None and _find_player(suffix) is None:
            # Warn once at start-up, before any prompt is due: without a
            # player the user would otherwise hear nothing and believe
            # speech is on. Clips are still saved by _save_clip.
            print(
                f"Warning: no audio player found for {suffix}, so {backend} speech will not be heard. "
                "Install ffmpeg (provides ffplay) or mpv; afplay is built into macOS "
                "and PowerShell is built into Windows. Spoken clips will be saved to "
                f"demo_output/last-guidance{suffix} instead.",
                file=sys.stderr,
            )

    def speak(self, text: str) -> None:
        import tempfile

        player = self._player or self._play
        with self._lock:
            self._interrupted = False
        with tempfile.NamedTemporaryFile(suffix=self._suffix, delete=False) as handle:
            path = handle.name
        try:
            self._synthesizer(text, self.voice, path)
            with self._lock:
                if self._interrupted:
                    return
            player(path)
        finally:
            Path(path).unlink(missing_ok=True)

    def interrupt(self) -> None:
        """Stop the clip that is playing, or skip the one being synthesised."""
        with self._lock:
            self._interrupted = True
            process = self._process
        if process is not None and process.poll() is None:
            process.terminate()

    def _play(self, path: str) -> None:
        command = _player_command(path)
        if command is None:
            _save_clip(path)
            return
        with self._lock:
            if self._interrupted:
                return
            self._process = subprocess.Popen(command)
        try:
            self._process.wait()
        finally:
            with self._lock:
                self._process = None


class EdgeSpeech(_ClipSpeech):
    def __init__(self, voice: str = EDGE_VOICES["zh-CN"], synthesizer=None, player=None) -> None:
        super().__init__(voice, synthesizer or _edge_synthesize, player, suffix=".mp3", backend="edge")


def _piper_voice():
    try:
        from piper_tts import PiperVoice
    except ImportError as error:
        raise SpeechDependencyError(
            "piper-tts is unavailable. Install the audio extra: pip install -e '.[audio]'"
        ) from error
    return PiperVoice


class PiperSpeech(_ClipSpeech):
    """Local Piper voice, loaded once on the speech worker's first prompt."""

    def __init__(self, voice: str | None = None, synthesizer=None, player=None) -> None:
        self._model = None
        model_path = voice or os.environ.get("QUIETFRAME_PIPER_MODEL")
        super().__init__(model_path, synthesizer or self._synthesize, player, suffix=".wav", backend="piper")

    def validate_voice(self) -> None:
        """Check local resources before starting live guidance, without loading ONNX."""
        voice = self.voice
        if not voice or not Path(voice).is_file():
            raise SpeechDependencyError("Set --voice or QUIETFRAME_PIPER_MODEL to a local Piper .onnx file.")
        try:
            config = json.loads(Path(f"{voice}.json").read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            raise SpeechDependencyError("Piper needs a readable .onnx.json file alongside its voice.") from error
        # Some front ends (e.g. pinyin) fetch additional resources on first use.
        if not isinstance(config, dict) or config.get("phoneme_type", "espeak") != "espeak":
            raise SpeechDependencyError("For offline speech choose a Piper voice with phoneme_type espeak.")

    def _synthesize(self, text: str, voice: str | None, path: str) -> None:
        import wave

        if self._model is None:
            self.validate_voice()
            self._model = _piper_voice().load(voice)
        with wave.open(path, "wb") as output:
            self._model.synthesize_wav(text, output)


class Pyttsx3Speech:
    def __init__(self, factory=None) -> None:
        self.enabled = True
        self._factory = factory or _pyttsx3_engine
        self._engine = None

    def interrupt(self) -> None:
        """Ask the running pyttsx3 engine to stop. Best effort: some drivers ignore it."""
        engine = self._engine
        if engine is not None:
            try:
                engine.stop()
            except Exception:  # noqa: BLE001 - a voice that cannot stop must not crash the caller
                pass

    def speak(self, text: str) -> None:
        try:
            engine = self._factory()
            self._engine = engine
            engine.say(text)
            engine.runAndWait()
        except SpeechDependencyError:
            raise
        except Exception as error:
            raise SpeechDependencyError(
                "pyttsx3 could not speak. On Linux, install an espeak voice and retry."
            ) from error


class PriorityAnnouncer:
    """One worker thread in front of a ``SpeechSink``, with urgent preemption.

    - ``announce(text, urgent=True)`` interrupts the sentence that is playing,
      drops anything waiting, and is spoken next.
    - ``announce(text)`` waits behind urgent sentences. Only the newest waiting
      ordinary sentence is kept; older ones are dropped as stale. An ordinary
      sentence never interrupts anything.
    """

    def __init__(self, sink) -> None:
        self.sink = sink
        self.enabled = getattr(sink, "enabled", True)
        self._cond = threading.Condition()
        self._urgent: deque[str] = deque()
        self._normal: str | None = None
        self._speaking: str | None = None
        self._speaking_urgent = False
        self._closed = False
        self.dropped = 0
        self.interrupted = 0
        self._thread = threading.Thread(target=self._run, name="speech-announcer", daemon=True)
        self._thread.start()

    def speak(self, text: str) -> None:
        self.announce(text)

    def announce(self, text: str, urgent: bool = False) -> None:
        cut = False
        with self._cond:
            if self._closed:
                return
            if urgent:
                self.dropped += len(self._urgent) + (1 if self._normal is not None else 0)
                self._urgent.clear()
                self._normal = None
                self._urgent.append(text)
                if self._speaking is not None:
                    cut = True
                    self.interrupted += 1
            else:
                if self._normal is not None:
                    self.dropped += 1
                self._normal = text
            self._cond.notify_all()
        if cut:
            interrupt = getattr(self.sink, "interrupt", None)
            if interrupt is not None:
                interrupt()

    def interrupt(self) -> None:
        """Stop what is playing and drop everything waiting."""
        with self._cond:
            self._urgent.clear()
            self._normal = None
            speaking = self._speaking is not None
            self._cond.notify_all()
        if speaking:
            interrupt = getattr(self.sink, "interrupt", None)
            if interrupt is not None:
                interrupt()

    def wait_idle(self, timeout: float = 5.0) -> bool:
        with self._cond:
            return self._cond.wait_for(
                lambda: self._closed or (not self._urgent and self._normal is None and self._speaking is None),
                timeout=timeout,
            )

    def close(self, timeout: float = 2.0) -> None:
        with self._cond:
            self._closed = True
            self._cond.notify_all()
        self.interrupt()
        self._thread.join(timeout=timeout)

    def _run(self) -> None:
        while True:
            with self._cond:
                self._cond.wait_for(lambda: self._closed or self._urgent or self._normal is not None)
                if self._closed:
                    return
                if self._urgent:
                    text, urgent = self._urgent.popleft(), True
                else:
                    text, urgent = self._normal, False
                    self._normal = None
                self._speaking, self._speaking_urgent = text, urgent
            try:
                self.sink.speak(text)
            except Exception as error:  # noqa: BLE001 - a broken voice must not kill the thread
                print(f"Speech failed: {error}", file=sys.stderr)
            finally:
                with self._cond:
                    self._speaking = None
                    self._speaking_urgent = False
                    self._cond.notify_all()


def resolve_speech(name: str, voice: str | None = None, locale: str | None = None):
    cleaned = (name or "none").strip().lower()
    if cleaned in {"", "off", "text"}:
        cleaned = "none"
    if cleaned == "none":
        return SilentSpeech()
    if cleaned == "edge":
        if not edge_tts_available():
            raise SpeechDependencyError(
                "edge-tts is not installed. Install the audio extra: pip install -e '.[audio]'. "
                "This sends the guidance sentence, not the image, to Microsoft's speech service."
            )
        return EdgeSpeech(voice=voice or EDGE_VOICES[resolve_locale(locale)])
    if cleaned == "piper":
        _piper_voice()  # Fail at selection time if the optional package is absent.
        return PiperSpeech(voice=voice)
    if cleaned == "pyttsx3":
        if not pyttsx3_available():
            raise SpeechDependencyError(
                "pyttsx3 is not installed. Install the audio extra: pip install -e '.[audio]'"
            )
        return Pyttsx3Speech()
    raise ValueError("tts must be 'none', 'edge', 'pyttsx3', or 'piper'")


def _edge_synthesize(text: str, voice: str, path: str) -> None:
    try:
        import asyncio

        import edge_tts
    except ImportError as error:
        raise SpeechDependencyError(
            "edge-tts is not installed. Install the audio extra: pip install -e '.[audio]'"
        ) from error

    async def _save() -> None:
        await edge_tts.Communicate(text, voice).save(path)

    asyncio.run(_save())


# In preference order. afplay ships with macOS, so a stock Mac can play
# clips without Homebrew; on Windows, PowerShell's PresentationCore MediaPlayer
# is used as a last resort when none of the players below are on PATH.
_PLAYERS = (
    ("ffplay", ["-nodisp", "-autoexit", "-loglevel", "quiet"]),
    ("mpv", ["--no-video", "--really-quiet"]),
    ("mpg123", ["-q"]),
    ("afplay", []),
)

# Static script invoked via ``powershell -Command`` on stock Windows.
# The clip path is passed as a separate Base64-encoded UTF-8 argument so
# spaces, quotes, and PowerShell metacharacters are never interpolated.
_WINDOWS_PLAY_SCRIPT = (
    "& { param([string]$b) "
    "$path = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($b)); "
    "if (-not (Test-Path -LiteralPath $path)) { exit 1 }; "
    "Add-Type -AssemblyName PresentationCore; "
    "$p = New-Object System.Windows.Media.MediaPlayer; "
    "$p.Open([Uri]::new([IO.Path]::GetFullPath($path))); "
    "$deadline = [DateTime]::UtcNow.AddSeconds(5); "
    "while (-not $p.NaturalDuration.HasTimeSpan -and [DateTime]::UtcNow -lt $deadline) { "
    "Start-Sleep -Milliseconds 25 }; "
    "if ($p.NaturalDuration.HasTimeSpan) { "
    "$dur = $p.NaturalDuration.TimeSpan; "
    "$p.Play(); "
    "$end = [DateTime]::UtcNow.Add($dur).AddSeconds(2); "
    "while ($p.Position -lt $dur -and [DateTime]::UtcNow -lt $end) { Start-Sleep -Milliseconds 50 } }; "
    "$p.Close() }"
)


def _windows_powershell() -> str | None:
    if sys.platform != "win32":
        return None
    return shutil.which("powershell")


def _find_player(suffix: str = ".mp3") -> tuple[str, list[str]] | None:
    for program, args in _PLAYERS:
        if program == "mpg123" and suffix == ".wav":
            continue
        if shutil.which(program):
            return program, args
    if _windows_powershell():
        return "powershell", ["-NoProfile", "-NonInteractive", "-STA", "-Command", _WINDOWS_PLAY_SCRIPT]
    return None


def _player_command(path: str) -> list[str] | None:
    found = _find_player(Path(path).suffix)
    if found is None:
        return None
    program, args = found
    if program == "powershell":
        encoded = base64.b64encode(path.encode("utf-8")).decode("ascii")
        return [program, *args, f"'{encoded}'"]
    return [program, *args, path]


def _save_clip(path: str) -> None:
    destination = Path("demo_output")
    destination.mkdir(exist_ok=True)
    target = destination / f"last-guidance{Path(path).suffix}"
    shutil.copyfile(path, target)
    print(f"No audio player found. Saved the spoken clip to {target}", file=sys.stderr)


def _pyttsx3_engine():
    try:
        import pyttsx3
    except ImportError as error:
        raise SpeechDependencyError(
            "pyttsx3 is not installed. Install the audio extra: pip install -e '.[audio]'"
        ) from error
    return pyttsx3.init()
