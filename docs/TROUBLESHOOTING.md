# Troubleshooting (One Pager)

> Look here first — 80% of problems can be located within 5 minutes. If you cannot fix it → open an issue in the repository, with the symptom + the steps you already tried.

| Symptom | Likely cause | Steps |
|---|---|---|
| No response at all on power-up | Battery empty / polarity reversed / poor contact | 1. Measure the battery voltage with a multimeter 2. Check the polarity 3. Re-seat the connectors |
| No camera image | Ribbon cable loose or reversed / module damaged / device not recognized by the software | 1. Power off and re-seat the ribbon cable (mind the orientation) 2. Try another USB port / cable 3. Check the software log for device enumeration |
| Edge speech (`--tts edge`) produces no sound | No supported audio player on PATH | Supported players, in preference order: `ffplay` (from ffmpeg), `mpv`, `mpg123`, `afplay` (macOS), then a built-in PowerShell fallback on Windows (`PresentationCore` `MediaPlayer`). macOS ships `afplay` and Windows ships `powershell`, so stock Mac and Windows machines work with nothing installed (installing `ffmpeg` or `mpv` is still preferred when available). Linux: install ffmpeg, mpv or mpg123. If no player is found, QuietFrame warns once at start-up and saves clips to `demo_output/last-guidance.mp3` instead of playing them |
| Image but no announcements | Audio output not connected / volume at zero / confidence threshold too high | 1. Check the speaker wiring 2. Confirm the volume 3. Check that the threshold is the default 0.70 |
| Announcements will not stop / frequent false alarms | Threshold too low / 3-second message suppression not in effect / drastic changes in ambient light | 1. Restore the default threshold 0.70 2. Confirm the software version includes message suppression 3. Retest in stable lighting |
| **Still gives directional instructions at low confidence** | **Software version too old; does not include the Safety Note behavior** | **Stop using it immediately, and upgrade to a version that includes the Low-Confidence Behavior Code before using it again** |
| Presses on the bridge of the nose / uncomfortable | Nose pads not adjusted / size mismatch | 1. Adjust the nose-pad angle 2. Check whether the upper cover is pressing |
| Upper and lower shells will not close | Print shrinkage / burrs not removed / fitted backwards | 1. Remove the burrs 2. Check the printed dimensions 3. Do not force it |
| Battery life clearly too short | Battery aging / background processes draining power | 1. Fully charge it, then time it in real use 2. Close unneeded processes |

**After you fix it**: add a note to the follow-up record — "what failed, and how it was fixed". That is maintainability evidence, and it can be used in application materials.
