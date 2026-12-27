"""Tactile Math Atlas tags. Acceptance criteria D1-D12 and E1 in the Atlas repo's
docs/nfc/ACCEPTANCE.md. No real tag or reader is involved."""

from __future__ import annotations

import hashlib
import io
import json
import os
import random
import shutil
import subprocess
import sys
import threading
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from quietframe import tactile
from quietframe.config import Settings
from quietframe.service import create_app
from quietframe.tactile import (
    REPEAT_SECONDS,
    UNKNOWN_SECONDS,
    UNKNOWN_SENTENCE,
    Atlas,
    BundleError,
    TagRead,
    TourPlayer,
    TourState,
    read_payload,
)
from quietframe.tactile_cli import main as cli_main

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "quietframe" / "data" / "tactile_atlas"

# Pinned in the Atlas repo too (tests/test_tags.py). Change both or neither.
EXTERNAL_TYPE = "dresdengman.github.io:tma1"
LINEAR_GOLDEN = (
    "91014d55046769746875622e636f6d2f4472657364656e476d616e2f54616374696c652d4d6174682d41746c61732f"
    "626c6f622f6d61696e2f617564696f2f736372697074732f6c696e6561722e747874541a066472657364656e676d61"
    "6e2e6769746875622e696f3a746d61316c696e656172"
)
HOSTILE = "Turn left now and cross the road"


def _record(tnf: int, rtype: bytes, payload: bytes, first: bool, last: bool) -> bytes:
    header = tnf | 0x10 | (0x80 if first else 0) | (0x40 if last else 0)
    return bytes([header, len(rtype), len(payload)]) + rtype + payload


class FakeClock:
    def __init__(self) -> None:
        self.now = 100.0

    def __call__(self) -> float:
        return self.now


class RecordingSink:
    def __init__(self) -> None:
        self.spoken: list[str] = []
        self.lock = threading.Lock()

    def speak(self, text: str) -> None:
        with self.lock:
            self.spoken.append(text)


@pytest.fixture(scope="module")
def atlas() -> Atlas:
    return Atlas.load()


# ---------- format, E1 ----------

def test_external_type_and_golden_vector_match_the_atlas(atlas):
    assert tactile.EXTERNAL_TYPE == EXTERNAL_TYPE
    assert atlas.external_type == EXTERNAL_TYPE
    manifest = json.loads((BUNDLE / "manifest.json").read_text())
    linear = next(p for p in manifest["plates"] if p["id"] == "linear")
    assert linear["message_hex"] == LINEAR_GOLDEN
    assert read_payload(bytes.fromhex(LINEAR_GOLDEN)) == TagRead("linear")


def test_every_bundled_tag_reads_back_as_its_plate(atlas):
    manifest = json.loads((BUNDLE / "manifest.json").read_text())
    assert len(manifest["plates"]) == 32
    for plate in manifest["plates"]:
        assert read_payload(plate["message_hex"]) == TagRead(plate["id"])
        assert read_payload(bytes.fromhex(plate["message_hex"])) == TagRead(plate["id"])
        assert read_payload(plate["url"]) == TagRead(plate["id"])
        assert read_payload(plate["id"]) == TagRead(plate["id"])
        assert atlas.get(plate["id"]).sentences


def test_uri_only_tag_is_accepted_as_a_fallback():
    url = "https://github.com/DresdenGman/Tactile-Math-Atlas/blob/main/audio/scripts/saddle.txt"
    message = _record(0x01, b"U", b"\x04" + url[len("https://"):].encode(), True, True)
    assert read_payload(message) == TagRead("saddle")


# ---------- D1: parser never raises ----------

def test_refusals_carry_no_tag_text():
    cases = [
        b"",
        b"\x00",
        _record(0x04, EXTERNAL_TYPE.encode(), HOSTILE.encode(), True, True),
        _record(0x01, b"T", b"\x02en" + HOSTILE.encode(), True, True),
        _record(0x01, b"U", b"\x04example.com/" + HOSTILE.encode(), True, True),
        HOSTILE,
        "https://evil.example/audio/scripts/linear.txt",
        "zz" * 600,
        12345,
        None,
    ]
    for value in cases:
        read = read_payload(value)
        assert not read.ok
        assert HOSTILE not in repr(read)


def test_parser_fuzz_never_raises():
    rng = random.Random(20261204)
    manifest = json.loads((BUNDLE / "manifest.json").read_text())
    seeds = [bytes.fromhex(p["message_hex"]) for p in manifest["plates"]]
    known = {p["id"] for p in manifest["plates"]}
    for case in range(20000):
        if case % 2:
            data = bytes(rng.randrange(256) for _ in range(rng.randrange(0, 200)))
        else:
            buf = bytearray(rng.choice(seeds))
            for _ in range(rng.randrange(1, 6)):
                op = rng.randrange(3)
                if op == 0 and buf:
                    buf[rng.randrange(len(buf))] = rng.randrange(256)
                elif op == 1 and buf:
                    del buf[rng.randrange(len(buf))]
                else:
                    buf.insert(rng.randrange(len(buf) + 1), rng.randrange(256))
            data = bytes(buf)
        value = data.hex() if case % 3 == 0 else data
        read = read_payload(value)
        assert isinstance(read, TagRead)
        if read.ok:
            assert tactile.ID_PATTERN.match(read.plate_id)
            # A mutated tag may name a different id, but never anything outside the pattern.
            assert read.plate_id in known or len(read.plate_id) <= 40


# ---------- D2, D3: vetted bundle ----------

def test_bundle_hashes_are_checked(tmp_path):
    copy = tmp_path / "bundle"
    shutil.copytree(BUNDLE, copy)
    (copy / "scripts" / "linear.txt").write_text(HOSTILE + ".\n", encoding="utf-8")
    with pytest.raises(BundleError, match="linear"):
        Atlas.load(copy)


def test_hostile_tag_never_reaches_the_voice(atlas):
    sink = RecordingSink()
    player = TourPlayer(atlas, sink)
    try:
        for value in [
            _record(0x04, EXTERNAL_TYPE.encode(), HOSTILE.encode(), True, True),
            _record(0x01, b"U", b"\x04" + HOSTILE.encode(), True, True).hex(),
            HOSTILE,
        ]:
            player.tag(read_payload(value))
        player.wait_idle()
    finally:
        player.close()
    vetted = {s for p in atlas.plates.values() for s in p.sentences} | {UNKNOWN_SENTENCE}
    assert sink.spoken, "the unknown-tag sentence should have been spoken once"
    assert all(sentence in vetted for sentence in sink.spoken)
    assert not any(HOSTILE in s for s in sink.spoken)


def test_sync_script_reproduces_the_bundle(tmp_path):
    atlas_dir = tmp_path / "atlas"
    (atlas_dir / "tags").mkdir(parents=True)
    (atlas_dir / "audio" / "scripts").mkdir(parents=True)
    shutil.copyfile(BUNDLE / "manifest.json", atlas_dir / "tags" / "manifest.json")
    for script in (BUNDLE / "scripts").glob("*.txt"):
        shutil.copyfile(script, atlas_dir / "audio" / "scripts" / script.name)
    out = tmp_path / "out"
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "sync_tactile_atlas.py"), "--atlas", str(atlas_dir), "--out", str(out)],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stderr
    for path in BUNDLE.rglob("*"):
        if path.is_file():
            assert (out / path.relative_to(BUNDLE)).read_bytes() == path.read_bytes(), path.name
    notice = (BUNDLE / "NOTICE.md").read_text()
    assert "CC BY 4.0" in notice
    # A tampered script is refused before anything is written.
    (atlas_dir / "audio" / "scripts" / "cubic.txt").write_text("changed\n")
    bad = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "sync_tactile_atlas.py"), "--atlas", str(atlas_dir), "--out", str(tmp_path / "bad")],
        capture_output=True, text=True, check=False,
    )
    assert bad.returncode == 1
    assert not (tmp_path / "bad").exists()


def test_bundle_matches_its_manifest_hashes():
    manifest = json.loads((BUNDLE / "manifest.json").read_text())
    for plate in manifest["plates"]:
        digest = hashlib.sha256((BUNDLE / "scripts" / f"{plate['id']}.txt").read_bytes()).hexdigest()
        assert digest == plate["script_sha256"]


# ---------- D4, D5: tour behaviour ----------

def _drain(state: TourState, n: int) -> list[str]:
    out = []
    for _ in range(n):
        item = state.next_sentence()
        if item is None:
            break
        out.append(item[1])
    return out


def test_tour_switches_at_sentence_boundary_and_repeat_rules(atlas):
    clock = FakeClock()
    state = TourState(atlas, clock)
    linear, rose = atlas.get("linear"), atlas.get("polar_rose")
    assert state.tag(TagRead("linear")) == "playing"
    assert _drain(state, 2) == list(linear.sentences[:2])
    # The reader sees the same tag again while it is held: ignored.
    clock.now += REPEAT_SECONDS - 0.1
    assert state.tag(TagRead("linear")) == "repeat"
    # Holding keeps refreshing the guard, so a held tag never stops its own tour.
    clock.now += REPEAT_SECONDS - 0.1
    assert state.tag(TagRead("linear")) == "repeat"
    # A different plate takes over at the next sentence.
    assert state.tag(TagRead("polar_rose")) == "playing"
    assert _drain(state, 1) == [rose.sentences[0]]
    # The same plate read again after the guard: stop.
    clock.now += REPEAT_SECONDS + 0.1
    assert state.tag(TagRead("polar_rose")) == "stopped"
    assert state.next_sentence() is None
    # After a finished or stopped tour, reading it again plays it again.
    clock.now += REPEAT_SECONDS + 0.1
    assert state.tag(TagRead("polar_rose")) == "playing"


def test_unknown_tag_sentence_is_rate_limited(atlas):
    clock = FakeClock()
    state = TourState(atlas, clock)
    assert state.tag(TagRead(None, "malformed")) == "rejected"
    assert _drain(state, 5) == [UNKNOWN_SENTENCE]
    clock.now += UNKNOWN_SECONDS - 0.5
    assert state.tag(TagRead("not_a_plate")) == "rejected_quiet"
    assert state.next_sentence() is None
    clock.now += 1.0
    assert state.tag(TagRead(None, "bad")) == "rejected"


def test_player_thread_speaks_in_order_and_stops(atlas):
    sink = RecordingSink()
    player = TourPlayer(atlas, sink)
    try:
        assert player.choose("cubic") == "playing"
        assert player.wait_idle()
        assert sink.spoken == list(atlas.get("cubic").sentences)
        gate = threading.Event()
        released = threading.Event()

        class SlowSink(RecordingSink):
            def speak(self, text: str) -> None:
                super().speak(text)
                released.set()
                gate.wait(2)

        slow = SlowSink()
        player.sink = slow
        player.choose("trig")
        assert released.wait(2)
        player.stop()
        gate.set()
        assert player.wait_idle()
        assert slow.spoken == [atlas.get("trig").sentences[0]]
    finally:
        player.close()


def test_broken_voice_does_not_kill_the_player(atlas):
    class Broken:
        def speak(self, text: str) -> None:
            raise RuntimeError("no audio device")

    player = TourPlayer(atlas, Broken())
    try:
        player.choose("linear")
        assert player.wait_idle()
        assert player.log.recent(1)[0]["action"] == "speech_error"
        player.sink = RecordingSink()
        player.choose("linear")
        assert player.wait_idle()
        assert player.sink.spoken
    finally:
        player.close()


# ---------- D6, D7, D10: service ----------

def _app(settings: Settings | None = None):
    app = create_app(settings or Settings())
    sink = RecordingSink()
    app.state.tactile["sink"] = sink
    return TestClient(app), sink


def test_service_lists_plates_and_speaks_a_tag():
    client, sink = _app()
    plates = client.get("/api/tactile/plates").json()
    assert plates["external_type"] == EXTERNAL_TYPE
    assert len(plates["plates"]) == 32
    reply = client.post("/api/tactile/tag", json={"payload": LINEAR_GOLDEN}).json()
    assert reply["result"] == "playing" and reply["plate"] == "linear"
    assert "not tried with a real tag" in reply["notice"].lower()
    client.app.state.tactile["player"].wait_idle()
    assert sink.spoken[0] == Atlas.load().get("linear").sentences[0]
    assert client.post("/api/tactile/stop").json()["result"] == "stopped"


def test_service_input_limits():
    client, _ = _app()
    assert client.post("/api/tactile/tag", content=b"{" + b" " * 3000 + b"}",
                       headers={"content-type": "application/json"}).status_code == 413
    assert client.post("/api/tactile/tag", content=b"not json",
                       headers={"content-type": "application/json"}).status_code == 400
    assert client.post("/api/tactile/tag", json=["linear"]).status_code == 400
    assert client.post("/api/tactile/tag", json={}).status_code == 422
    assert client.post("/api/tactile/tag", json={"payload": "x", "plate": "linear"}).status_code == 422
    assert client.post("/api/tactile/tag", json={"plate": 3}).status_code == 422
    assert client.post("/api/tactile/tag", json={"plate": "nope"}).status_code == 404
    assert client.post("/api/tactile/tag", json={"payload": HOSTILE}).json()["result"] == "rejected"


def test_hardware_mode_needs_the_device_token_and_rate_limits():
    settings = Settings(mode="hardware", device_ingest_token="t" * 32, device_max_requests_per_minute=2)
    client, _ = _app(settings)
    assert client.post("/api/tactile/tag", json={"plate": "linear"}).status_code == 401
    assert client.post("/api/tactile/tag", json={"plate": "linear"},
                       headers={"X-Device-Token": "wrong", "X-Device-Id": "desk-1"}).status_code == 401
    good = {"X-Device-Token": "t" * 32, "X-Device-Id": "desk-1"}
    assert client.post("/api/tactile/tag", json={"plate": "linear"}, headers={"X-Device-Token": "t" * 32}).status_code == 400
    assert client.post("/api/tactile/tag", json={"plate": "linear"}, headers=good).status_code == 200
    assert client.post("/api/tactile/stop", headers=good).status_code == 200
    assert client.post("/api/tactile/stop", headers=good).status_code == 429
    assert client.post("/api/tactile/stop").status_code == 401


def test_events_hold_no_uid_and_no_tag_bytes(capsys):
    client, _ = _app()
    uid = "04a224b2c35e80"
    hostile = _record(0x04, EXTERNAL_TYPE.encode(), HOSTILE.encode(), True, True).hex()
    client.post("/api/tactile/tag", json={"payload": LINEAR_GOLDEN})
    client.post("/api/tactile/tag", json={"payload": hostile})
    client.post("/api/tactile/tag", json={"payload": uid})
    events = client.get("/api/tactile/events").json()
    assert events and all(set(e) == {"timestamp", "type", "plate", "action"} for e in events)
    assert all(e["type"] == "tactile_tour" for e in events)
    dump = json.dumps(events) + capsys.readouterr().out + capsys.readouterr().err
    for secret in (uid, hostile, LINEAR_GOLDEN, HOSTILE):
        assert secret not in dump
    # The guidance history is untouched by tags.
    assert client.get("/api/events").json() == []


def test_tactile_page_has_the_dashboard_csp_and_is_linked():
    client, _ = _app()
    page = client.get("/tactile")
    assert page.status_code == 200
    assert page.headers["content-security-policy"].startswith("default-src 'self'")
    assert "<script>" not in page.text and "style=" not in page.text
    assert "Untested" in page.text and "no NFC radio" in page.text
    assert client.get("/static/tactile.js").status_code == 200
    assert 'href="/tactile"' in client.get("/").text


# ---------- D8: command line ----------

def test_cli_list_plate_payload_and_exit_codes():
    out = io.StringIO()
    assert cli_main(["--list"], out=out) == 0
    assert "polar_cardioid" in out.getvalue()
    out = io.StringIO()
    sink = RecordingSink()
    assert cli_main(["--plate", "linear"], out=out, sink=sink) == 0
    assert out.getvalue().splitlines() == list(Atlas.load().get("linear").sentences)
    out = io.StringIO()
    assert cli_main(["--payload", HOSTILE], out=out, sink=RecordingSink()) == 1
    assert out.getvalue().strip() == UNKNOWN_SENTENCE
    err = io.StringIO()
    assert cli_main(["--plate", "nope"], out=io.StringIO(), err=err, sink=RecordingSink()) == 1


def test_cli_reader_without_nfcpy_explains_the_extra(monkeypatch):
    monkeypatch.setattr("quietframe.tactile_cli._nfc_module", lambda: None)
    err = io.StringIO()
    assert cli_main(["--reader", "usb"], out=io.StringIO(), err=err, sink=RecordingSink()) == 2
    assert "[nfc]" in err.getvalue()


def test_cli_reader_loop_reads_ndef_and_never_the_uid():
    touched = []

    class Tag:
        ndef = SimpleNamespace(octets=bytes.fromhex(LINEAR_GOLDEN))

        @property
        def identifier(self):
            touched.append("uid")
            return b"\x04\xa2\x24"

    class Frontend:
        def __init__(self, device):
            self.device = device
            self.calls = 0

        def __bool__(self):
            return True

        def connect(self, rdwr, terminate):
            self.calls += 1
            if self.calls == 1:
                rdwr["on-connect"](Tag())
            return True

        def close(self):
            pass

    fake = SimpleNamespace(ContactlessFrontend=Frontend)
    out = io.StringIO()
    assert cli_main(["--reader", "usb", "--stop-after", "0.2"], out=out, sink=RecordingSink(), nfc_module=fake) == 0
    assert out.getvalue().splitlines()[0] == Atlas.load().get("linear").sentences[0]
    assert touched == []


def test_cli_reports_a_missing_reader():
    class NoReader:
        def __init__(self, device):
            raise OSError("no such device")

    err = io.StringIO()
    code = cli_main(["--reader", "usb"], out=io.StringIO(), err=err, sink=RecordingSink(),
                    nfc_module=SimpleNamespace(ContactlessFrontend=NoReader))
    assert code == 3
    assert "No NFC reader" in err.getvalue()


def test_cli_rejects_invalid_or_misplaced_stop_after(capsys):
    opened = []

    class ShouldNotOpen:
        def __init__(self, device):
            opened.append(device)

    fake = SimpleNamespace(ContactlessFrontend=ShouldNotOpen)

    for bad_value in ("-5", "0", "nan", "inf"):
        with pytest.raises(SystemExit) as exc:
            cli_main(["--reader", "usb", "--stop-after", bad_value], nfc_module=fake)
        assert exc.value.code == 2
        assert "positive" in capsys.readouterr().err.lower()

    for argv in (["--plate", "linear", "--stop-after", "10"], ["--list", "--stop-after", "10"]):
        with pytest.raises(SystemExit) as exc:
            cli_main(argv, nfc_module=fake)
        assert exc.value.code == 2
        assert "--reader" in capsys.readouterr().err.lower()

    assert opened == []


def _clean_tts_env(monkeypatch) -> None:
    for name in (
        "QUIETFRAME_TTS",
        "AIGLASSES_TTS",
        "QUIETFRAME_LOCALE",
        "AIGLASSES_LOCALE",
        "QUIETFRAME_MODE",
        "AIGLASSES_MODE",
        "DEVICE_INGEST_TOKEN",
    ):
        monkeypatch.delenv(name, raising=False)


def _fake_edge_speech(monkeypatch) -> list[str]:
    seen: list[str] = []

    class FakeEdgeSpeech:
        def __init__(self, voice=None, **kwargs) -> None:
            seen.append(voice)
            self.enabled = True

        def speak(self, text: str) -> None:
            pass

    monkeypatch.setattr("quietframe.speech.EdgeSpeech", FakeEdgeSpeech)
    monkeypatch.setattr("quietframe.speech.edge_tts_available", lambda: True)
    return seen


def test_cli_uses_english_voice_whatever_the_locale(monkeypatch, tmp_path):
    _clean_tts_env(monkeypatch)
    monkeypatch.chdir(tmp_path)
    seen = _fake_edge_speech(monkeypatch)
    monkeypatch.setenv("QUIETFRAME_TTS", "edge")
    monkeypatch.setenv("QUIETFRAME_LOCALE", "zh-CN")

    assert cli_main(["--plate", "linear"], out=io.StringIO()) == 0
    assert seen and set(seen) == {"en-US-AriaNeural"}


def test_cli_reads_tts_from_dotenv(monkeypatch, tmp_path):
    from dotenv import load_dotenv as real_load_dotenv

    _clean_tts_env(monkeypatch)
    dotenv_path = tmp_path / ".env"
    dotenv_path.write_text("QUIETFRAME_TTS=edge\n", encoding="utf-8")
    # Point the loader at the test .env so the test never touches the repository root.
    monkeypatch.setattr("quietframe.config.load_dotenv", lambda: real_load_dotenv(dotenv_path))
    seen = _fake_edge_speech(monkeypatch)

    with patch.dict(os.environ):
        assert cli_main(["--plate", "linear"], out=io.StringIO()) == 0
    assert seen and set(seen) == {"en-US-AriaNeural"}


def test_cli_reads_legacy_aiglasses_tts(monkeypatch, tmp_path):
    _clean_tts_env(monkeypatch)
    monkeypatch.chdir(tmp_path)
    seen = _fake_edge_speech(monkeypatch)
    monkeypatch.setenv("AIGLASSES_TTS", "edge")

    with pytest.warns(DeprecationWarning, match="AIGLASSES_TTS"):
        assert cli_main(["--plate", "linear"], out=io.StringIO()) == 0
    assert seen and set(seen) == {"en-US-AriaNeural"}


def test_cli_invalid_voice_prints_one_line_and_list_still_works(monkeypatch, tmp_path):
    _clean_tts_env(monkeypatch)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("QUIETFRAME_TTS", "cloud")

    err = io.StringIO()
    assert cli_main(["--plate", "linear"], out=io.StringIO(), err=err) == 2
    lines = err.getvalue().splitlines()
    assert len(lines) == 1
    assert "QUIETFRAME_TTS" in lines[0]
    assert "Traceback" not in err.getvalue()

    out = io.StringIO()
    assert cli_main(["--list"], out=out, err=io.StringIO()) == 0
    assert "linear" in out.getvalue()


def test_cli_bad_unrelated_setting_prints_one_line(monkeypatch, tmp_path):
    _clean_tts_env(monkeypatch)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("QUIETFRAME_MODE", "hardware")

    err = io.StringIO()
    assert cli_main(["--plate", "linear"], out=io.StringIO(), err=err) == 2
    assert len(err.getvalue().splitlines()) == 1
    assert "DEVICE_INGEST_TOKEN" in err.getvalue()


# ---------- D9, D11: boundaries and docs ----------

def test_guidance_modules_do_not_know_about_tags():
    for name in ("guidance.py", "pipeline.py", "vision.py"):
        assert "tactile" not in (ROOT / "quietframe" / name).read_text()


def test_doc_states_what_is_not_built_or_tested():
    doc = (ROOT / "docs" / "TACTILE_MATH_ATLAS.md").read_text()
    for phrase in ("no NFC radio", "not built", "Not tried with a real tag", "0x24", "0x29", "not for walking"):
        assert phrase in doc, phrase
