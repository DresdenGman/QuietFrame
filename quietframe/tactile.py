"""Speak a Tactile Math Atlas plate's tour when its NFC tag is read.

The tag format is "Atlas tag v1", owned by the Tactile Math Atlas repository:
an NDEF message whose external-type record ``dresdengman.github.io:tma1``
carries the plate id. A tag's URI record (the tour's GitHub address) is
accepted as a fallback.

Safety and privacy boundaries:

- Only vetted text is spoken: the tour scripts bundled in
  ``quietframe/data/tactile_atlas``, checked against their SHA-256 when loaded.
  Text read from a tag is used only to look up a known plate id. It is never
  spoken, logged, or echoed back.
- A tag's UID is never read, accepted, or stored.
- This module does not touch the navigation guidance rules. Tours are for a
  desk, not for walking.

The glasses have no NFC radio. Tags reach this module from a USB reader on
the host computer, or over HTTP from another reader. None of this has been
tried with a real tag, reader, or a blind or low-vision student.
"""

from __future__ import annotations

import hashlib
import json
import re
import threading
from collections import deque
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from time import monotonic

EXTERNAL_TYPE = "dresdengman.github.io:tma1"
ID_PATTERN = re.compile(r"^[a-z0-9_]{1,40}$")
TOUR_URL = re.compile(
    r"^https://github\.com/DresdenGman/Tactile-Math-Atlas/blob/main/audio/scripts/([a-z0-9_]{1,40})\.txt$"
)
HEX_PATTERN = re.compile(r"^(?:[0-9a-fA-F]{2})+$")
MAX_MESSAGE_BYTES = 512
MAX_TEXT_CHARS = 1100
UNKNOWN_SENTENCE = "This tag is not a known math plate."
REPEAT_SECONDS = 2.0
UNKNOWN_SECONDS = 5.0
BUNDLE_DIR = Path(__file__).resolve().parent / "data" / "tactile_atlas"

_TNF_WELL_KNOWN = 0x01
_TNF_EXTERNAL = 0x04
_MB, _ME, _CF, _SR, _IL = 0x80, 0x40, 0x20, 0x10, 0x08
_URI_PREFIXES = {0x00: "", 0x01: "http://www.", 0x02: "https://www.", 0x03: "http://", 0x04: "https://"}


class BundleError(RuntimeError):
    """The bundled Atlas copy is missing or does not match its manifest."""


@dataclass(frozen=True)
class TagRead:
    """A plate id, or a reason the input was refused. Never carries tag text."""

    plate_id: str | None
    reason: str | None = None

    @property
    def ok(self) -> bool:
        return self.plate_id is not None


@dataclass(frozen=True)
class Plate:
    id: str
    title: str
    kind: str
    sentences: tuple[str, ...]


def _refuse(reason: str) -> TagRead:
    return TagRead(None, reason)


def _records(data: bytes):
    """Yield (tnf, type, payload). Raises ValueError on anything malformed."""
    i = 0
    first = True
    count = 0
    while i < len(data):
        count += 1
        if count > 8:
            raise ValueError("too many records")
        header = data[i]
        if header & _CF:
            raise ValueError("chunked record")
        if bool(header & _MB) != first:
            raise ValueError("bad message-begin flag")
        first = False
        i += 1
        if i >= len(data):
            raise ValueError("truncated")
        type_len = data[i]
        i += 1
        if header & _SR:
            if i >= len(data):
                raise ValueError("truncated")
            payload_len = data[i]
            i += 1
        else:
            if i + 4 > len(data):
                raise ValueError("truncated")
            payload_len = int.from_bytes(data[i:i + 4], "big")
            i += 4
        id_len = 0
        if header & _IL:
            if i >= len(data):
                raise ValueError("truncated")
            id_len = data[i]
            i += 1
        end = i + type_len + id_len + payload_len
        if end > len(data):
            raise ValueError("record past end")
        rtype = data[i:i + type_len]
        payload = data[i + type_len + id_len:end]
        i = end
        yield header & 0x07, rtype, payload
        if header & _ME:
            if i != len(data):
                raise ValueError("bytes after message end")
            return
    raise ValueError("no message-end record")


def plate_id_from_ndef(data: bytes) -> TagRead:
    """Find the plate id in an NDEF message. Never raises."""
    if not isinstance(data, (bytes, bytearray)) or not data:
        return _refuse("empty")
    if len(data) > MAX_MESSAGE_BYTES:
        return _refuse("too_long")
    url_id = None
    try:
        for tnf, rtype, payload in _records(bytes(data)):
            if tnf == _TNF_EXTERNAL and rtype.lower() == EXTERNAL_TYPE.encode("ascii"):
                try:
                    candidate = payload.decode("ascii")
                except UnicodeDecodeError:
                    return _refuse("bad_id")
                return TagRead(candidate) if ID_PATTERN.match(candidate) else _refuse("bad_id")
            if tnf == _TNF_WELL_KNOWN and rtype == b"U" and payload and url_id is None:
                prefix = _URI_PREFIXES.get(payload[0])
                if prefix is None:
                    continue
                try:
                    match = TOUR_URL.match(prefix + payload[1:].decode("utf-8"))
                except UnicodeDecodeError:
                    continue
                if match:
                    url_id = match.group(1)
    except ValueError:
        return _refuse("malformed")
    return TagRead(url_id) if url_id else _refuse("not_atlas")


def read_payload(value) -> TagRead:
    """Accept NDEF bytes, NDEF hex, a tour URL, or a bare plate id. Never raises."""
    if isinstance(value, (bytes, bytearray)):
        return plate_id_from_ndef(bytes(value))
    if not isinstance(value, str):
        return _refuse("unsupported")
    text = value.strip()
    if not text or len(text) > MAX_TEXT_CHARS:
        return _refuse("empty" if not text else "too_long")
    match = TOUR_URL.match(text)
    if match:
        return TagRead(match.group(1))
    if ID_PATTERN.match(text) and not HEX_PATTERN.match(text):
        return TagRead(text)
    if HEX_PATTERN.match(text):
        read = plate_id_from_ndef(bytes.fromhex(text))
        if not read.ok and ID_PATTERN.match(text):
            return TagRead(text)
        return read
    return _refuse("unsupported")


def split_sentences(script: str) -> tuple[str, ...]:
    out = []
    for line in script.splitlines():
        line = line.strip()
        if not line:
            continue
        out.extend(part.strip() for part in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", line) if part.strip())
    return tuple(out)


class Atlas:
    """The bundled, hash-checked tours. Only these sentences are ever spoken."""

    def __init__(self, plates: dict[str, Plate], external_type: str) -> None:
        self.plates = plates
        self.external_type = external_type

    @classmethod
    def load(cls, directory: Path = BUNDLE_DIR) -> Atlas:
        manifest_path = directory / "manifest.json"
        if not manifest_path.is_file():
            raise BundleError(f"No Tactile Math Atlas bundle at {directory}")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("schema_version") != 1 or manifest.get("external_type") != EXTERNAL_TYPE:
            raise BundleError("The bundled manifest is not Atlas tag v1")
        plates = {}
        for entry in manifest["plates"]:
            pid = entry["id"]
            if not ID_PATTERN.match(pid):
                raise BundleError(f"Bad plate id in the bundle: {pid!r}")
            raw = (directory / "scripts" / f"{pid}.txt").read_bytes()
            if hashlib.sha256(raw).hexdigest() != entry["script_sha256"]:
                raise BundleError(f"The bundled tour for {pid} does not match the manifest")
            plates[pid] = Plate(pid, entry["title"], entry["kind"], split_sentences(raw.decode("utf-8")))
        return cls(plates, manifest["external_type"])

    def get(self, plate_id: str | None) -> Plate | None:
        return self.plates.get(plate_id) if plate_id else None

    def summary(self) -> list[dict]:
        return [
            {"id": p.id, "title": p.title, "kind": p.kind, "sentences": len(p.sentences)}
            for p in self.plates.values()
        ]


@dataclass(frozen=True)
class TactileEvent:
    timestamp: str
    type: str
    plate: str | None
    action: str


class TactileLog:
    """Bounded, in-memory. Plate id and action only: no UID, no tag bytes, no tag text."""

    def __init__(self, max_events: int = 50) -> None:
        self._events: deque[TactileEvent] = deque(maxlen=max_events)
        self._lock = threading.Lock()

    def record(self, plate: str | None, action: str) -> TactileEvent:
        event = TactileEvent(datetime.now(timezone.utc).isoformat(), "tactile_tour", plate, action)
        with self._lock:
            self._events.append(event)
        return event

    def recent(self, limit: int = 20) -> list[dict]:
        with self._lock:
            items = list(self._events)[-max(limit, 0):] if limit > 0 else []
        return [event.__dict__.copy() for event in reversed(items)]


class TourState:
    """Which sentence to speak next. Pure state; the player thread drives it.

    - A known plate starts its tour, replacing any other at the next sentence.
    - The same plate read again within REPEAT_SECONDS is ignored (a reader sees
      a held tag many times). Read again later while its tour plays: stop.
    - An unknown tag speaks UNKNOWN_SENTENCE, at most once per UNKNOWN_SECONDS.
    """

    def __init__(self, atlas: Atlas, clock=monotonic) -> None:
        self.atlas = atlas
        self.clock = clock
        self.current: Plate | None = None
        self.queue: deque[str] = deque()
        self.generation = 0
        self._last_id: str | None = None
        self._last_at = float("-inf")
        self._last_unknown = float("-inf")

    def tag(self, read: TagRead) -> str:
        now = self.clock()
        plate = self.atlas.get(read.plate_id) if read.ok else None
        if plate is None:
            if now - self._last_unknown < UNKNOWN_SECONDS:
                return "rejected_quiet"
            self._last_unknown = now
            self._replace(None, [UNKNOWN_SENTENCE])
            return "rejected"
        repeat = plate.id == self._last_id and now - self._last_at < REPEAT_SECONDS
        self._last_id, self._last_at = plate.id, now
        if repeat:
            return "repeat"
        if self.current is not None and self.current.id == plate.id:
            self.stop()
            return "stopped"
        self._replace(plate, list(plate.sentences))
        return "playing"

    def choose(self, plate_id: str) -> str:
        plate = self.atlas.get(plate_id)
        if plate is None:
            return "unknown"
        self._replace(plate, list(plate.sentences))
        return "playing"

    def stop(self) -> None:
        self._replace(None, [])

    def _replace(self, plate: Plate | None, sentences: list[str]) -> None:
        self.current = plate
        self.queue = deque(sentences)
        self.generation += 1

    def next_sentence(self) -> tuple[int, str] | None:
        if not self.queue:
            self.current = None
            return None
        return self.generation, self.queue.popleft()

    def snapshot(self) -> dict:
        return {
            "plate": self.current.id if self.current else None,
            "title": self.current.title if self.current else None,
            "remaining": len(self.queue),
        }


class TourPlayer:
    """Speaks a TourState through a SpeechSink on one worker thread.

    A new tag takes effect at the next sentence boundary; the sentence being
    spoken is not cut off. (SpeechSink now has ``interrupt``; desk tours do not
    use it yet, because nothing in a tour is urgent.)
    """

    def __init__(self, atlas: Atlas, sink, clock=monotonic, log: TactileLog | None = None) -> None:
        self.state = TourState(atlas, clock)
        self.sink = sink
        self.log = log or TactileLog()
        self._cond = threading.Condition()
        self._closed = False
        self._thread = threading.Thread(target=self._run, name="tactile-tour", daemon=True)
        self._thread.start()

    def tag(self, read: TagRead) -> str:
        with self._cond:
            result = self.state.tag(read)
            plate = read.plate_id if read.ok and self.state.atlas.get(read.plate_id) else None
            self.log.record(plate, result)
            self._cond.notify()
            return result

    def choose(self, plate_id: str) -> str:
        with self._cond:
            result = self.state.choose(plate_id)
            if result == "playing":
                self.log.record(plate_id, "chosen")
            self._cond.notify()
            return result

    def stop(self) -> None:
        with self._cond:
            playing = self.state.current
            self.state.stop()
            self.log.record(playing.id if playing else None, "stopped")
            self._cond.notify()

    def snapshot(self) -> dict:
        with self._cond:
            return self.state.snapshot()

    def wait_idle(self, timeout: float = 5.0) -> bool:
        end = monotonic() + timeout
        with self._cond:
            while (self.state.queue or self._speaking) and not self._closed:
                left = end - monotonic()
                if left <= 0:
                    return False
                self._cond.wait(left)
        return True

    def close(self) -> None:
        with self._cond:
            self._closed = True
            self._cond.notify_all()
        self._thread.join(timeout=2)

    _speaking = False

    def _run(self) -> None:
        while True:
            with self._cond:
                while not self.state.queue and not self._closed:
                    self._speaking = False
                    self._cond.notify_all()
                    self._cond.wait()
                if self._closed:
                    return
                item = self.state.next_sentence()
                self._speaking = item is not None
            if item is None:
                continue
            _, sentence = item
            try:
                self.sink.speak(sentence)
            except Exception:  # noqa: BLE001 - a broken voice must not kill the thread
                with self._cond:
                    self.state.stop()
                    self.log.record(None, "speech_error")
            with self._cond:
                self._speaking = False
                if not self.state.queue:
                    self.state.current = None
                self._cond.notify_all()
