# Architecture

The default deliverable is a small FastAPI prototype that turns structured
observations into conservative guidance and keeps a privacy-safe, in-memory
event history for the active process only. An optional local path can create
those observations from a laptop webcam, a video file, or a still image. No
ESP32 is required for that path, and it does not certify the prototype as a
navigation aid.

```text
Demo scenarios / replay JSONL / protected device gateway
                         |
Laptop webcam, video, or still image
                         |
                         v
              Local vision adapter (optional)
                         |
                         v
                  FastAPI service or CLI
                         |
                         v
         validation -> GuidanceEngine -> response/event log
                         |
                         v
      dashboard, REST, WebSocket, CLI text, optional speech
```

## Components

- `quietframe.guidance`: deterministic rules for traffic-light, obstacle, and
  crosswalk observations. Low confidence produces no action. The camera path
  does not change these rules.
- `quietframe.service`: REST, WebSocket, static dashboard, the optional frame
  endpoint, and the protected device-ingest endpoint.
- `quietframe.vision`: `LocalVisionAdapter`. The default detector is an OpenCV
  color heuristic for saturated round lamps. Optional OpenCV Zoo YOLOX weights
  map a short COCO allowlist onto the same observation types. Obstacle
  observations from this adapter omit distance, so a bounding box cannot
  become a near-field urgent warning.
- `quietframe.pipeline`: chooses one engine result when a frame contains
  several observations, preferring a new urgent result (a red-light prompt,
  which is never actionable, or a near obstacle), then a silent repeat of an
  urgent result still in view, then an uncertainty status about a traffic light
  or obstacle, then navigation messages, then other status messages (higher
  confidence wins within each tier). Only the chosen result starts a
  repeat-suppression cooldown. It applies optional speech de-duplication
  without rewriting the engine's text.
- `quietframe.speech`: silent by default. `edge-tts` and `pyttsx3` are explicit
  opt-ins.
- `quietframe.live`: command-line runner for `--synthetic`, a webcam index, a
  video file, or a still image.
- `quietframe.eval`: scores generated, labeled frames through that adapter and
  `GuidanceEngine`. See [EVAL.md](EVAL.md). `quietframe.eval.recorded` scores a
  private local clip with the same counters when consent and redaction are
  attested, and skips when no labels file is present. See [RECORDED_EVAL.md](RECORDED_EVAL.md).
  Neither command adds a second set of guidance rules or measures street video.
- `quietframe.replay`: reads versioned JSONL demo observations for repeatable
  demonstrations.
- `quietframe.telemetry`: process-local metadata history. It stores no raw
  audio, video, location, or device identifiers.
- `quietframe.ratelimit`: in-memory per-device protection for the hardware
  gateway. Device IDs are used only for rate limiting and are not logged.
- `quietframe.tactile` and `quietframe.tactile_cli`: speak a Tactile Math Atlas
  plate's bundled tour when its NFC tag is read (USB reader or HTTP). Separate
  from guidance: no guidance module imports it, and tags never enter the
  guidance event log. See [TACTILE_MATH_ATLAS.md](TACTILE_MATH_ATLAS.md).
- `quietframe.adapters`: the `ObservationSource`, `VisionAdapter`, and
  `SpeechSink` protocols those implementations satisfy.

## Runtime modes

The package requires Python 3.10 or newer (`requires-python` in `pyproject.toml`). CI tests 3.10, 3.11, 3.12 and 3.13.

`QUIETFRAME_MODE=demo` is the default and needs no camera, ESP32, model file,
or cloud key. The vision and audio extras are optional installs on top of
that mode.

`QUIETFRAME_MODE=hardware` enables the authenticated observation gateway. It
does not by itself connect any hardware or certify guidance for real-world
mobility use. See [the hardware gateway](HARDWARE_GATEWAY.md).

`QUIETFRAME_VISION` selects `heuristic` (default), `yolox`, or `auto`.
`QUIETFRAME_TTS` selects `none` (default), `edge`, or `pyttsx3`.

## Trust and safety boundary

The service accepts observations, not a promise that the scene was understood.
The local adapter is still only a producer of observations: low confidence,
unknown signal colors, conflicting lamps, and green lights stay non-actionable
under the existing rules. A future ESP32 integration should use the same
observation contract and should be tested with recorded, consented data before
anyone relies on it. The prototype remains an assistive research tool rather
than an autonomous navigation system.

Frames posted to `/api/vision/frame` are decoded in memory and are not written
into the event log. See [data boundaries](DATA_BOUNDARIES.md) for the speech
services that leave the machine when explicitly enabled.
