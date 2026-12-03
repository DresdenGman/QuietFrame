# Low-Confidence Behavior Code

**QuietFrame — Safety Note v0.1**
Date: 2026-09-25 | Status: Draft — revisions welcome after community feedback

## The one-line principle

**When the glasses are unsure, they must admit "I don't know" — never invent instructions.**

## The five rules

### Rule 1: Low confidence = report uncertainty only, no action instructions

- When the confidence of any observation is below **0.70** (the default), the device outputs only an uncertainty notice, explicitly marked **non-actionable**.
- Prohibited: outputting directional instructions such as "turn left / turn right / go forward".

### Rule 2: Traffic-light state unknown = no hint that it is OK to go

- Red light → "Red light, please wait", plus a reminder to watch for surrounding vehicles.
- Green light → report the observation only, marked non-actionable; state clearly that the device cannot judge whether it is safe to cross, and give no crossing permission. Repeated information is likewise suppressed.
- Unknown → say only "traffic light state unknown"; never hint that crossing is possible.

### Rule 3: Distance / obstacle uncertain = caution only, no avoidance commands

- Distance ≤ **1.5 metres** (default threshold) with sufficient confidence → a near-obstacle warning.
- Distance unknown or confidence insufficient → say only "please be aware of your surroundings", with no specific avoidance maneuver.
- Negative or non-finite distance → a non-actionable invalid-distance notice; replay inputs observe the same boundary.

### Rule 4: Do not bombard the user

- The same category of message repeated within **3 seconds** → automatically suppressed, to avoid information overload leading to misjudgment.

### Rule 5: The device is always an "aid", never the "decision-maker"

- It does not replace a white cane, a guide dog, orientation-and-mobility training, or personal judgment.
- It makes no crossing decisions; obeying traffic rules always takes priority over device prompts.

## What the device never does

- It does not promise safety, and it does not guarantee independent travel.
- It does not record or save video, audio, or location information. The demo keeps only the metadata of the most recent 100 guidance events in memory (time, type, confidence), and clears it on restart.
- It does not update its guidance rules in unverified scenarios; a rule change must first pass a reproducible JSONL replay test.

## How this relates to the project's main line

This is "making uncertainty visible" applied directly to blindness-assistance hardware:
GERT makes the uncertainty of grid models visible, EPSILON makes backtest assumptions visible,
and the AI Glasses make the device's own "I don't know" visible.

## Honesty statement

Reproducible rule replay: `python -m aiglasses.replay demo/safety-regression.jsonl`.
These are hand-constructed structured observations that verify rule behavior; they do not measure camera recognition, traffic safety, or user outcomes.

This device is a research prototype.
The rules above describe behavior the software currently implements (see the repository's `aiglasses/` and `docs/ARCHITECTURE.md`),
not a safety promise for future hardware versions. Before any use in a real travel setting, it must be tested in a controlled environment.
