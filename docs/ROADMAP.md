# Roadmap

## North star: retention

The one number this project steers by is **retention: how many people who received a unit are still using it**. In the 2026 participant survey, **9 of 64** users (**14%**) said they still use the glasses (source: [data/feedback/summary.json](../data/feedback/summary.json); the definition and the figure are pinned in [facts.yml](../facts.yml) and checked in CI by `scripts/check_facts.py`).

- **Definition.** Still using = the respondent reported current use in the survey. It is self-reported, not device telemetry, and the denominator is survey users (64), not units shipped.
- **How work is judged.** A change is worth doing when it plausibly raises retention for the situations people actually use the glasses in (indoor finding and reading first). New renders, marketing assets and new specifications do not move this number and are paused (see below).
- **Next measurement.** Re-ask the same question with the same wording after the v2 changes ship, and publish the result next to 9 of 64, whether it rises or falls.

## Paused and frozen (December 2026)

- **Renders and marketing assets are paused.** No new Blender renders, demo GIFs, videos or submission packages until retention moves. Existing assets stay as they are, even where they show older guidance wording (for example `assets/demo.gif` still shows the pre-December English sentences).
- **Specification freeze.** The Lifelog contracts ([CONTRACTS.md](../lifelog/docs/CONTRACTS.md)) and the carrier-board design ([DESIGN.md](../hardware/carrier-board/DESIGN.md)) do not expand until the implementation catches up with what they already describe. Corrections are fine; new endpoints, tables or board features are not.

## Available

- Hardware-free FastAPI demo service.
- Guidance rules for traffic lights, nearby obstacles, crosswalks, low confidence and repeated-message suppression.
- Optional laptop webcam, video, and still-image input through an OpenCV lamp heuristic, plus an optional downloaded YOLOX file for a short object allowlist. This path does not measure distance.
- Optional spoken playback of guidance text (`edge-tts` or `pyttsx3`) and a browser-speech checkbox on the demo page.
- Environment-based configuration and credential separation.
- Authenticated device-observation endpoint for controlled development networks.
- Editable v0.4 enclosure, source-assembly reference and Blender renders.
- Participant feedback report with raw data and a reproducible analysis: 85 bilingual survey responses, published in full including unfavourable results ([FEEDBACK.md](FEEDBACK.md)).
- Synthetic regression test (`python -m quietframe.eval`; a regression test, not an evaluation) on generated lamp and object-absence frames. It fails on any dangerous-direction error. It reports false prompts, misses, per-frame wall time, and repeat suppression, with perception errors separated from guidance-rule outcomes. It does not measure street performance. See [EVAL.md](EVAL.md).
- A local recorded-video command (`python -m quietframe.eval.recorded`) that scores a short private clip through the same counters when the operator's labels attest consent and redaction. It skips when no private labels file is present, so CI does not need a recording. It does not ship footage and it does not claim street performance. See [RECORDED_EVAL.md](RECORDED_EVAL.md).

## Integration work

- Consented field collection for recorded-video evaluation of latency, false positives, missed detections and message frequency. The local command above is the scoring tool. It is not that collection, and the synthetic harness is not this measurement either.
- ESP32 capture, wearable audio, and IMU integration behind the same observation contracts.

## Validation work

- Scenario replay with recorded model versions, thresholds, devices and test dates.
- Evaluation of message uncertainty and user interpretation in controlled settings.
- Perception-accuracy evaluation on recorded video — false prompts and missed objects counted separately. This is the top problem (48% of users) and the top improvement priority (29 of 85 respondents) in the 2026 participant survey, and it gates any stronger field claim. The synthetic fixture eval does not lift this gate. The local recorded-video command does not lift it either: no consented field set has been collected or reported here.
- A first measurement on labeled real frames now exists: [EVALUATION.md](EVALUATION.md) scores the camera path on 215 Bosch benchmark frames (coverage 4 of 61 single-state red/green frames; one red frame read as green). Those are distant vehicle-mounted lights, not consented near-field footage, so the recorded-video item above remains open.
- Battery-endurance measurement under continuous use, after survey respondents reported the battery not lasting long enough (36% of users; one report of under one hour).
- Audio-clarity checks in noisy rooms, after 28% of users reported unclear audio or instructions.
- Calibration of model units and measurement of physical components.
- Verification of fastening, assembly paths, manufacturing tolerances and physical fit.

The current release does not establish safe road crossing, physical assembly readiness or measured mobility outcomes.

The winter iteration priorities derived from these measurements — in order, each with its evidence, proposed change and acceptance test — are in [V2_PRIORITIES.md](V2_PRIORITIES.md).
