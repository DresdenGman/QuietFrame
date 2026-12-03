# Assembly Card

> For first-time makers with no prior experience. Estimated assembly time: 60–90 minutes (not counting 3D printing).
> Check the parts against the bill of materials as you go, and tick off each step (✓) before moving on.

## Step 0 — Safety first (read this first, 1 minute)

- Connect the battery **last**. Reversed polarity will fry the board.
- Mind burns and cuts from the soldering iron and the craft knife; minors should work with an adult present.
- This is a research prototype, not a medical device. Having assembled it does not make it safe to travel with independently.

## Step 1 — Check the parts (10 minutes)

- Lay out all the parts from sections A and B of the BOM and tick each one off.
- Tools to have at hand: screwdriver, tweezers, multimeter.
- ⚠ Common mistake: skipping the parts check and finding a part missing halfway through.

## Step 2 — Prepare the enclosure (10 minutes)

- Take the lower housing `housing_lower` and the upper cover `housing_upper`, and remove supports and burrs.
- ✓ Checkpoints: clips intact, camera opening unobstructed, inner surfaces smooth.
- ⚠ Common mistake: burrs left behind keep the case from closing, and forcing it snaps the clips.

## Step 3 — Mount the camera module (10 minutes)

- Align the camera module with the front camera opening and fix it in place from the inside.
- ✓ Checkpoints: lens centered, unobstructed, ribbon cable facing the main board side.
- ⚠ Common mistake: a tilted lens — every detection after that is off-axis.

## Step 4 — Install the main board and battery (15 minutes)

- Fix the main board first, then place the battery (**do not connect it yet**).
- ✓ Checkpoints: confirm the battery voltage with the multimeter; confirm the polarity markings.
- ⚠ Common mistake: wiring before fixing — short-circuit risk.

## Step 5 — Wiring (15 minutes)

- Connect the cables one at a time, following the wiring diagram: camera ribbon cable → audio output → battery **last**.
- ✓ Checkpoint: after each connection, give it a gentle tug to confirm it is seated.
- ⚠ Common mistakes: ribbon cable inserted backwards, or not pushed fully in.

## Step 6 — Power-on self-test (10 minutes, before wearing)

1. Power on, and listen for the startup prompt / look for the indicator light.
2. Wave a hand in front of the lens and confirm that an obstacle is announced.
3. Cover the lens to simulate low confidence, and confirm the device only says it is not sure and **gives no directional instruction** (see the Low-Confidence Behavior Code).

- ✓ Checkpoint: all three self-tests pass before you continue; if any one fails, see the one-page troubleshooting sheet.

## Step 7 — Close the case and tidy the cables (5 minutes)

- Arrange the cables neatly, fit the upper cover, and confirm no cable is pinched.
- ✓ Checkpoints: seams even, no odd sounds when pressed.

## Step 8 — Fitting (5 minutes)

- Adjust the nose pads and the tightness so the frame does not press on the bridge of the nose and does not block peripheral vision.
- ✓ Checkpoint: no obvious discomfort after wearing it continuously for 10 minutes.

## Step 9 — Functional walkthrough (10 minutes)

Trigger each of the following in turn and record the result: red-light prompt / green-light observation (not actionable — never a go-ahead to cross) / traffic light unknown / near obstacle / low-confidence "not sure" / invalid distance.
All behavior should match the Low-Confidence Behavior Code. If anything does not, stop using the device and report it.
