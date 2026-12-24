"""README figures and the demo animation quote the engine verbatim.

``design/scenes.json`` is the single source for those quotes: build.py and
scenes.html read it, and this test runs every entry through GuidanceEngine.
When a wording change makes a quote stale, the failure names the figure
files to regenerate instead of letting a retired prompt stay on the front
page. No new dependency: only the engine and the JSON file.
"""

import json
import pathlib

import pytest

from quietframe.guidance import GuidanceEngine, Observation

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCENES = json.loads((ROOT / "design" / "scenes.json").read_text(encoding="utf-8"))["scenes"]


@pytest.mark.parametrize("scene", SCENES, ids=[scene["id"] for scene in SCENES])
def test_figure_scene_matches_engine(scene):
    guidance = GuidanceEngine(locale=scene["locale"]).assess(Observation(**scene["observation"]))
    regenerate = ", ".join(scene["used_in"])
    assert guidance.message == scene["expected_message"], (
        f"scene {scene['id']!r}: engine now says {guidance.message!r}, "
        f"but the figures quote {scene['expected_message']!r}. "
        f"Update design/scenes.json and regenerate: {regenerate}"
    )
    assert guidance.actionable == scene["expected_actionable"], (
        f"scene {scene['id']!r}: engine actionable={guidance.actionable}, "
        f"but the figures show actionable={scene['expected_actionable']}. "
        f"Update design/scenes.json and regenerate: {regenerate}"
    )


def test_figure_scenes_cover_every_quoted_figure():
    # Changing traffic_red must name all four files that quote it.
    red = next(scene for scene in SCENES if scene["id"] == "red-light")
    assert red["used_in"] == [
        "confidence-gate.svg",
        "pipeline.svg",
        "speech-preemption.svg",
        "demo.gif",
    ]
    for scene in SCENES:
        assert scene["used_in"], f"scene {scene['id']!r} names no figure to regenerate"
        for name in scene["used_in"]:
            path = ROOT / "assets" / ("demo.gif" if name == "demo.gif" else f"svg/{name}")
            assert path.exists(), f"scene {scene['id']!r} quotes missing figure {name}"
