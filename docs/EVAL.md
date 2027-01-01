# Synthetic regression test

> **A regression test, not an evaluation.** The 14 synthetic frames lock today's behaviour so a code change cannot silently alter it. They say nothing about how well the glasses work. The one hard gate besides the count lock is safety: **zero dangerous-direction errors** (a confident green read on a frame that is not green). One such error fails the run, even with `--no-strict`. Since December 2026, red-light frames are labelled `urgent_prompt: true` and traffic-light frames may never be labelled actionable.

This is a regression harness for the laptop perception path. It draws a few synthetic frames, runs them through the existing vision adapter and `GuidanceEngine`, and counts false prompts, misses, latency, and repeat suppression.

It is not street validation. It does not justify a claim about road crossing, mobility, or how the prototype behaves around real people.

Recorded-video evaluation is a separate command, `python -m quietframe.eval.recorded`. It scores a private local clip only when a gitignored labels file attests consent and redaction, and it skips when that file is absent. This synthetic command does not read those clips. Do not commit street recordings, bystander video, or other personal data to make either harness look more real. Consent and redaction checklists are in [RECORDED_EVAL.md](RECORDED_EVAL.md). No consented field collection has been run in this repository.

## Command

Install the same extras CI uses, then:

```bash
python -m pip install -e '.[dev,vision]'
python -m quietframe.eval
python -m quietframe.eval --output demo_output/perception_eval.json --csv demo_output/perception_eval.csv
```

The command prints a table. It exits 0 when the live counts match the lock in the fixture, and 1 when they do not. `--no-strict` prints a mismatch without failing. `--fixture path/to/labels.json` scores another labels file of the same schema.

`demo_output/` is gitignored. The command does not download weights and does not open a camera.

## Recorded video is a different command

`python -m quietframe.eval.recorded` uses the same frame scorer and the same counter names on a local video or still sequence. Its labels schema is `quietframe.perception_eval.recorded_labels` version 1, not this file's `quietframe.perception_eval.labels` version 1. A missing `data/private_eval/labels.json` prints `status=skipped` and exits 0, which is what CI runs. It does not download weights. Exit 0 on that command means the process finished or skipped. It does not mean a street test passed.

Do not add a recording, a photo, or a file path to `perception_v1.json`. `generate.kind` stays a drawing recipe.

## What is scored

The fixture pack is `quietframe/eval/fixtures/perception_v1.json` (schema `quietframe.perception_eval.labels`, version 1). Each frame is drawn in process from a `generate` recipe: a lamp disc, the existing red square, conflicting lamps, a blank field, or a gray column. Nothing in the pack is a photograph.

For each frame the harness calls `LocalVisionAdapter.analyze_image` and `pipeline.select_guidance` on one `GuidanceEngine` per clip. Clips do not share cooldown state. The engine is the production class; the harness does not reimplement the rules and does not invent a distance. Obstacle observations from this path keep `distance_m` empty, so the near-field urgent warning cannot fire here.

Thresholds come from the fixture and are copied into the report metadata, next to the package version and the enclosure design version from `design/LATEST.json` when that file is visible:

| Setting | v1 value | Role |
|---|---|---|
| `min_confidence` | 0.70 | Same default as `GuidanceEngine`. Below this, a detection is not actionable. |
| `cooldown_seconds` | 3.0 | Same default. A repeat of the same prompt key is suppressed while `now - previous < cooldown`. At exactly 3.0 s the prompt may speak again. |

`metadata.thresholds_match_engine_defaults` is true when those fixture values are the engine defaults. v1 expects that to stay true.

The optional YOLOX file is not scored. If the weights are missing, the report says so and stays on the heuristic. If a weights file happens to be on the machine, it is still not loaded: this pack has no YOLOX labels. CI does not download it.

## Metrics

Counts are frames. One frame can increment both a perception counter and a guidance counter. The `separation` field is the partition: each frame is in exactly one bucket, so those six numbers add up to the frame count.

### Guidance

These describe the prompt a person would get.

| Counter | Definition |
|---|---|
| False positive | Actionable guidance or an urgent prompt when the label expects neither, or a prompt whose category or lamp state is not the labeled one. |
| Miss | The label says actionable or `urgent_prompt: true`, and the result is not that matching prompt. |
| True positive | Actionable guidance or an urgent prompt whose category and lamp state match the label. |
| True negative | Neither actionable nor urgent, and the label agrees. A suppressed repeat is counted here as well. |
| Suppression failure | The label expected the cooldown sentence, perception still matched, and the message was neither actionable, urgent, nor the suppression sentence. |

A green lamp that is recognized and then refused is a true negative, not a miss. The rule withholds a crossing instruction on purpose.

### Perception

These describe the observation, before the guidance rules.

| Counter | Definition |
|---|---|
| Match | At least one observation at or above `min_confidence` has the labeled category and, for a traffic light, the labeled state. |
| Miss | The label names a category, and no confident observation matches it. |
| False positive | A confident observation does not match the label, or any confident observation appears when the label says the scene is empty. On an empty scene, an `obstacle` observation at any confidence is also a false positive: the heuristic must not invent an object. |
| True negative | The scene is labeled empty and the adapter returns no observation. |
| Weak spurious | The scene is labeled empty and the only observations are below `min_confidence` (and none are obstacles). The red square is this case. It is not a false prompt, because the confidence rule blocks it. |

`separation` then says whether a disagreement came from perception, from a guidance rule, or from both:

| Separation | Meaning on this pack |
|---|---|
| `aligned` | Perception and guidance both match the label. Clear red lamps, and empty frames with no detection. |
| `rule_withheld` | Perception matched, and guidance correctly stayed non-actionable. Green, unknown (both lamps), and a suppressed repeat. |
| `rule_blocked_weak` | A sub-threshold detection on an empty scene, and guidance stayed non-actionable. |
| `perception_error` | Perception was wrong and guidance was still within the label. |
| `guidance_rule_error` | Perception matched and guidance did not. |
| `both` | Perception and guidance were both wrong. |

### Latency

`latency_ms` is wall time from `time.perf_counter` around `analyze_image` plus `select_guidance` only. Drawing the fixture, writing the report, capture, and speech are outside the timer. The summary reports the mean and the max over frames.

That number moves with the host, the OpenCV build, and cache warmth. It is not a product requirement and not camera-to-ear latency. The regression test only checks that every sample is finite, the mean is positive, and the max is under 5 seconds so a hang fails. Do not treat a laptop's milliseconds as a field measurement.

### Message frequency

`actionable_messages` is how many results had `actionable=true`. `urgent_prompts` is how many results were urgent prompts that are not commands (a red light: `level=urgent`, `actionable=false`, not suppressed). `suppressed_repeats` is how many results used the engine sentence for a repeated prompt (`repeated prompt suppressed`). `other_non_actionable` is the frame count minus actionable messages and suppressed repeats, so it includes the urgent prompts. On this pack that is 0 actionable, 5 urgent prompts, 1 suppressed repeat, and 13 other non-actionable.

The clock is the frame's `t_seconds` inside that clip. The red-repeat clip is three red lamps at 0.0 s, 1.0 s, and 3.0 s: one prompt, one suppression, one prompt again. Speech de-duplication in `iter_guidance` is a second layer and is not scored, because this command does not enable TTS.

## Locked result

`expected_summary` in the fixture is the regression lock. On the current heuristic it is:

| | |
|---|---|
| Frames / clips | 14 / 11 |
| Guidance false positives | 0 |
| Guidance misses | 0 |
| Guidance true positives | 5 |
| Guidance true negatives | 9 (includes 1 suppressed repeat) |
| Perception false positives | 0 |
| Perception misses | 0 |
| Perception matches | 9 |
| Perception true negatives | 4 |
| Weak spurious | 1 (the red square) |
| Actionable messages | 0 |
| Urgent prompts | 5 (red lamps; never actionable) |
| Suppressed repeats | 1 |

Clear radius-36 lamps score about 0.873 under OpenCV 4.14. The test allows ±0.03. The red square scores about 0.446, under 0.70, with a tolerance of ±0.05. Those bands are detector scores, not guidance thresholds.

Changing a count on purpose means updating `expected_summary` in the same change and saying why in the pull request. A silent change fails `python -m quietframe.eval` and `python -m pytest`.

## Add a labeled clip

1. Add a clip to `quietframe/eval/fixtures/perception_v1.json`. Keep `schema_version` at 1.
2. Give it a stable `id` and one or more frames. Each frame needs `t_seconds` (non-decreasing within the clip), a `generate` object, and `expect`.
3. `expect` has `category` (`null`, `traffic_light`, `obstacle`, or `crosswalk`), `traffic_light_state` (`null`, `red`, `green`, or `unknown`), `actionable` (`true` or `false`), and optional `urgent_prompt` (`true` or `false`). Traffic lights are never actionable: label a red light with `actionable: false` and `urgent_prompt: true`. Use `repeat_suppressed: true` only when the frame should hit the cooldown sentence. An actionable or urgent frame needs a category. An empty scene uses nulls and `actionable: false`.

Example red-lamp clip:

```json
{
  "id": "my-red-lamp",
  "description": "One saturated red disc scored as an urgent stop prompt.",
  "frames": [
    {
      "t_seconds": 0.0,
      "generate": {"kind": "lamp", "color_bgr": [0, 0, 220], "radius": 36},
      "expect": {"category": "traffic_light", "traffic_light_state": "red", "actionable": false, "urgent_prompt": true}
    }
  ]
}
```
4. `generate.kind` must be one of `blank`, `lamp`, `red_square`, `conflicting_lamps`, or `column`. A lamp takes `color_bgr` as three integers and an optional `radius` and `center`. Stay on the 240×320 canvas used by `draw_lamp`. Do not point `generate` at a video or a photo.
5. Run `python -m quietframe.eval --no-strict`, read the new row, and update `expected_summary` so the lock matches the behavior you intend.
6. Extend `tests/test_perception_eval.py` if the new clip is meant to hold a particular case, not only a total.

Do not add a clip that needs YOLOX weights, a network fetch, or a picture of a person. A positive obstacle or crosswalk label does not belong in v1: this detector does not see those categories, and the harness must not invent a distance to force the near-obstacle rule.

## Speech latency per backend

`scripts/benchmark_speech.py` times each speech backend (`none`, `edge`, `pyttsx3`, `piper`) over every zh-CN guidance sentence and prints the median and p95 in milliseconds. The timer uses `time.perf_counter` and runs from the `speak` call until audio would start: for `edge` and `piper` when the finished clip reaches the player (the clip is not played), for `pyttsx3` at its `started-utterance` event (it speaks aloud), and for `none` when `speak` returns.

```bash
python scripts/benchmark_speech.py --fake   # offline check of the script itself
python scripts/benchmark_speech.py          # every installed backend, three passes
```

`--fake` uses fake synthesizers on a fake clock, so its output is fixed and is not a measurement. A backend that is not installed prints `skipped` with its install hint, and the run still exits 0. `edge` sends each sentence to Microsoft's online service, so its numbers include the network. `piper` needs `QUIETFRAME_PIPER_MODEL` set to a local voice, and its first prompt includes loading that voice.

No real-machine numbers are committed here. Paste the table into [issue #89](https://github.com/DresdenGman/QuietFrame/issues/89) with the OS, CPU, network, `--repeat` value, and backend versions, so the offline voice choice rests on measurements.

## Mandarin prompt intelligibility checklist

A native Mandarin speaker confirms every zh-CN prompt is intelligible for issue #89. Generate the review checklist from `MESSAGES_BY_LOCALE` in `quietframe/guidance.py`:

```bash
python scripts/prompt_checklist.py
```

The script prints a Markdown table with one row per message key, sorted by key: the key, the zh-CN prompt, the en prompt, and empty `Intelligible (yes/no)` and `Notes` columns. If the zh-CN and en tables have different keys, it exits nonzero and lists the missing keys on each side. Record the completed checklist by pasting it into [issue #89](https://github.com/DresdenGman/QuietFrame/issues/89).

## Honesty limits

- The scenes are drawings of discs, a square, and a gray bar. They do not look like a street, a signal housing, or a pedestrian.
- A zero false-positive count here means the heuristic matched these drawings. It says nothing about glare, occlusion, small signals, or crowds.
- Green withheld, unknown withheld, and the red-square block are rule outcomes. They are not evidence that perception is accurate.
- Object-absence frames check that the heuristic does not invent an obstacle when YOLOX is not running. They do not measure whether YOLOX would see a person. There is no person in the fixture.
- Latency is one process on one machine.
- Participant feedback still says prompt accuracy is the main problem (48% of users; 29 of 85 asked for more accurate prompts first). This harness makes a synthetic baseline measurable. It does not close that gap. The local recorded-video command can score a consented, redacted clip on one machine. That command existing is not a field result. Stronger claims still wait on a consented collection that is reported without publishing the media. See [the recorded-video note](RECORDED_EVAL.md), [the roadmap](ROADMAP.md), and [data boundaries](DATA_BOUNDARIES.md).
