import json

import pytest

from quietframe.guidance import MESSAGES, MESSAGES_BY_LOCALE, Guidance, GuidanceEngine, Observation
from quietframe.live import iterate_source, main
from quietframe.pipeline import run_frames, select_guidance
from quietframe.speech import utterance_for


class ScriptedAdapter:
    def __init__(self, batches):
        self.batches = list(batches)

    def analyze(self, frame: bytes):
        return self.analyze_image(frame)

    def analyze_image(self, _frame):
        return self.batches.pop(0)


class CollectingSpeech:
    enabled = True

    def __init__(self):
        self.lines = []

    def speak(self, text: str) -> None:
        self.lines.append(text)


def test_selection_prefers_a_red_light_over_a_higher_confidence_obstacle():
    observations = [
        Observation("obstacle", 0.99, label="pedestrian"),
        Observation("traffic_light", 0.80, light_state="red"),
    ]
    guidance, chosen = select_guidance(GuidanceEngine(), observations, now=0)
    assert chosen.kind == "traffic_light"
    assert guidance.level == "urgent"
    assert not guidance.actionable  # a prompt, never a command
    assert guidance.message == MESSAGES["traffic_red"]


def test_low_confidence_with_a_tiny_distance_is_still_not_a_command():
    guidance, _chosen = select_guidance(
        GuidanceEngine(),
        [Observation("obstacle", 0.20, distance_m=0.2, label="unknown object")],
        now=0,
    )
    assert not guidance.actionable
    assert guidance.message == MESSAGES["low_confidence"]
    assert "很近" not in guidance.message


def test_an_empty_frame_is_non_actionable_status():
    guidance, chosen = select_guidance(GuidanceEngine(), [], now=0)
    assert chosen is None
    assert not guidance.actionable
    assert guidance.message == MESSAGES["no_observation"]


def test_an_empty_frame_follows_the_engine_locale():
    guidance, _chosen = select_guidance(GuidanceEngine(locale="en"), [], now=0)
    assert guidance.message == MESSAGES_BY_LOCALE["en"]["no_observation"]


def test_uncertainty_is_spoken_but_not_repeated_inside_the_cooldown():
    low = [Observation("crosswalk", 0.20)]
    speech = CollectingSpeech()
    rows = run_frames(
        ScriptedAdapter([low, low, low]),
        frames=[0, 1, 2],
        speech=speech,
        clock=[0, 1, 4],
    )
    assert [row["actionable"] for row in rows] == [False, False, False]
    assert [row["spoken"] for row in rows] == [True, False, True]
    assert speech.lines == [rows[0]["message"], rows[2]["message"]]
    assert speech.lines[0] == MESSAGES["low_confidence"]
    assert "turn left" not in speech.lines[0]


def test_alternating_uncertainty_uses_independent_cooldowns():
    weak = [Observation("traffic_light", 0.60, light_state="red")]
    unclear = [Observation("traffic_light", 0.90, light_state="unknown")]
    urgent = [Observation("traffic_light", 0.95, light_state="red")]
    batches = [weak, unclear, weak, urgent, unclear, weak, unclear, unclear]
    clock = [0, 0.5, 1, 1.25, 1.5, 3, 3.25, 3.5]
    speech = CollectingSpeech()
    rows = run_frames(
        ScriptedAdapter(batches), range(len(batches)), engine=GuidanceEngine(locale="en"), speech=speech, clock=clock
    )
    text_only = run_frames(ScriptedAdapter(batches), range(len(batches)), engine=GuidanceEngine(locale="en"), clock=clock)

    assert [row["spoken"] for row in rows] == [True, True, False, True, False, True, False, True]
    messages = MESSAGES_BY_LOCALE["en"]
    expected = ("low_confidence", "traffic_unknown", "traffic_red", "low_confidence", "traffic_unknown")
    assert speech.lines == [messages[key] for key in expected]
    assert [{key: value for key, value in row.items() if key != "spoken"} for row in rows] == [
        {key: value for key, value in row.items() if key != "spoken"} for row in text_only
    ]


def test_repeat_suppression_is_printed_and_not_spoken():
    red = [Observation("traffic_light", 0.95, light_state="red")]
    speech = CollectingSpeech()
    rows = run_frames(ScriptedAdapter([red, red]), frames=[0, 1], speech=speech, clock=[0, 1])
    assert rows[0]["level"] == "urgent"
    assert rows[0]["actionable"] is False
    assert rows[0]["spoken"] is True
    assert rows[1]["actionable"] is False
    assert rows[1]["suppressed"] is True
    assert rows[1]["spoken"] is False
    assert speech.lines == [rows[0]["message"]]


def test_suppressed_text_is_not_an_utterance():
    for table in MESSAGES_BY_LOCALE.values():
        assert utterance_for(Guidance("status", table["suppressed"], False)) is None


def test_text_only_runner_does_not_mark_rows_as_spoken():
    red = [Observation("traffic_light", 0.95, light_state="red")]
    rows = run_frames(ScriptedAdapter([red]), frames=[0], clock=[0])
    assert rows[0]["spoken"] is False
    assert rows[0]["level"] == "urgent"


def test_missing_media_path_is_reported_before_opening_a_camera(tmp_path):
    missing = tmp_path / "missing.mp4"
    with pytest.raises(FileNotFoundError, match="missing.mp4"):
        list(iterate_source(str(missing)))


def test_camera_open_failure_names_the_synthetic_fallback(monkeypatch):
    class FakeCapture:
        def isOpened(self):
            return False

        def release(self):
            return None

    class FakeCv:
        def VideoCapture(self, source):
            assert source == 0
            return FakeCapture()

    monkeypatch.setattr("quietframe.live._require_cv2", lambda: FakeCv())
    with pytest.raises(RuntimeError, match="synthetic"):
        list(iterate_source("0"))


def test_stride_limits_how_many_camera_frames_are_yielded(monkeypatch):
    frames = [object() for _ in range(5)]

    class FakeCapture:
        def isOpened(self):
            return True

        def read(self):
            if not frames:
                return False, None
            return True, frames.pop(0)

        def release(self):
            self.released = True

    capture = FakeCapture()

    class FakeCv:
        def VideoCapture(self, _source):
            return capture

    monkeypatch.setattr("quietframe.live._require_cv2", lambda: FakeCv())
    produced = list(iterate_source("0", stride=2, max_frames=2))
    assert len(produced) == 2
    assert capture.released


def test_still_image_source_uses_imread(tmp_path, monkeypatch):
    image = tmp_path / "lamp.jpg"
    image.write_bytes(b"placeholder")
    sentinel = object()

    class FakeCv:
        def imread(self, name):
            assert name == str(image)
            return sentinel

    monkeypatch.setattr("quietframe.live._require_cv2", lambda: FakeCv())
    assert list(iterate_source(str(image))) == [sentinel]


def test_cli_requires_a_source():
    with pytest.raises(SystemExit):
        main([])


@pytest.mark.parametrize(
    ("argv", "expected"),
    [
        (["--synthetic", "--max-frames", "-1"], "--max-frames must be 0 or greater"),
        (["--synthetic", "--stride", "0"], "--stride must be at least 1"),
        (["--source", "0", "--max-frames", "-5"], "--max-frames must be 0 or greater"),
        (["--source", "0", "--stride", "0"], "--stride must be at least 1"),
    ],
)
def test_cli_rejects_invalid_frame_limits_before_opening_a_source(argv, expected, capsys):
    with pytest.raises(SystemExit) as excinfo:
        main(argv)
    assert excinfo.value.code == 2
    assert expected in capsys.readouterr().err


@pytest.mark.parametrize("source", ["0", "clip.mp4"])
def test_iterate_source_rejects_negative_max_frames(source, tmp_path):
    target = str(tmp_path / "clip.mp4") if source.endswith(".mp4") else source
    if source.endswith(".mp4"):
        (tmp_path / "clip.mp4").write_bytes(b"placeholder")
    with pytest.raises(ValueError, match="max_frames"):
        list(iterate_source(target, max_frames=-1))


def test_synthetic_cli_honors_max_frames(capsys):
    from tests.conftest import require_opencv

    require_opencv()
    assert main(["--synthetic", "--detector", "heuristic", "--tts", "none", "--max-frames", "2"]) == 0
    rows = [json.loads(line) for line in capsys.readouterr().out.splitlines() if line.startswith("{")]
    assert len(rows) == 2, "max_frames should cap the built-in synthetic frames too"


def test_synthetic_cli_prints_one_red_prompt_and_no_commands(capsys):
    from tests.conftest import require_opencv

    require_opencv()
    assert main(["--synthetic", "--detector", "heuristic", "--tts", "none"]) == 0
    captured = capsys.readouterr()
    assert "not a certified navigation aid" in captured.err.lower()
    rows = [json.loads(line) for line in captured.out.splitlines() if line.startswith("{")]
    assert rows[0]["level"] == "urgent"
    assert rows[0]["message"] == MESSAGES["traffic_red"]
    assert all(row["actionable"] is False for row in rows)
    assert all(row["level"] != "urgent" for row in rows[1:])
    assert all(row["spoken"] is False for row in rows)
    assert all(item["distance_m"] is None for row in rows for item in row["observations"])


@pytest.mark.parametrize("bad_confidence", ["0.9", None, True, float("nan"), 10**400])
def test_a_non_numeric_confidence_does_not_crash_the_frame(bad_confidence):
    urgent = Observation("obstacle", 0.95, distance_m=0.5, label="car")
    invalid = Observation("traffic_light", bad_confidence, light_state="red")
    guidance, chosen = select_guidance(GuidanceEngine(), [invalid, urgent], now=0)
    assert chosen is urgent
    assert guidance.level == "urgent"
    assert guidance.actionable


def test_an_all_invalid_frame_returns_the_invalid_reading_status():
    observations = [
        Observation("traffic_light", "0.9", light_state="red"),
        Observation("obstacle", None, distance_m=0.5),
        Observation("obstacle", True, distance_m=0.5),
        Observation("crosswalk", float("nan")),
        Observation("obstacle", 10**400, distance_m=0.5),
    ]
    guidance, _chosen = select_guidance(GuidanceEngine(), observations, now=0)
    assert not guidance.actionable
    assert guidance.message == MESSAGES["invalid_confidence"]


def _fake_capture_cv(frames):
    remaining = list(frames)

    class FakeCapture:
        def isOpened(self):
            return True

        def read(self):
            if not remaining:
                return False, None
            return True, remaining.pop(0)

        def release(self):
            return None

    class FakeCv:
        def VideoCapture(self, _source):
            return FakeCapture()

    return FakeCv()


@pytest.mark.parametrize("frames", [[], [object()]])
def test_dead_camera_is_an_error_not_a_normal_finish(monkeypatch, frames):
    monkeypatch.setattr("quietframe.live._require_cv2", lambda: _fake_capture_cv(frames))
    with pytest.raises(RuntimeError, match="Camera 0 stopped"):
        list(iterate_source("0", stride=1))


def test_video_that_ends_normally_is_not_an_error(tmp_path, monkeypatch):
    video = tmp_path / "clip.mp4"
    video.write_bytes(b"placeholder")
    frame = object()
    monkeypatch.setattr("quietframe.live._require_cv2", lambda: _fake_capture_cv([frame]))
    assert list(iterate_source(str(video), stride=1)) == [frame]


def test_video_with_no_readable_frames_is_an_error(tmp_path, monkeypatch):
    video = tmp_path / "clip.mp4"
    video.write_bytes(b"placeholder")
    monkeypatch.setattr("quietframe.live._require_cv2", lambda: _fake_capture_cv([]))
    with pytest.raises(RuntimeError, match="No readable frames"):
        list(iterate_source(str(video), stride=1))


@pytest.mark.parametrize(
    ("locale", "sentence"),
    [("zh-CN", "摄像头已停止。"), ("en", "The camera stopped.")],
)
def test_dead_camera_speaks_camera_stopped(monkeypatch, capsys, locale, sentence):
    sink = CollectingSpeech()
    monkeypatch.setattr("quietframe.live._require_cv2", lambda: _fake_capture_cv([]))
    monkeypatch.setattr("quietframe.live.resolve_speech", lambda *a, **k: sink)
    monkeypatch.setattr(
        "quietframe.vision.LocalVisionAdapter", lambda *a, **k: ScriptedAdapter([])
    )
    assert main(["--source", "0", "--locale", locale, "--stride", "1"]) == 1
    assert sink.lines == [sentence]
    assert "Camera 0 stopped" in capsys.readouterr().err
