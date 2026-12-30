# Changelog

Project-level releases are described in `docs/RELEASE_*.md`. This file records
changes since the last release.

## Unreleased — Stop the bleeding (2026-12-12)

- YOLOX scores just below the 0.70 gate, from 0.6995, are now reported as
  uncertain. They used to be rounded up to 0.70 before the check and were spoken
  as a prompt.
- `quietframe.replay` prints guidance in the language set by `QUIETFRAME_LOCALE`.
  It used to answer in Chinese whatever the setting. A bad setting is reported in
  one line with exit code 2, as in `quietframe.live`.
- When several hazards are in view, one that has not been announced yet is now
  spoken even if an equally urgent one was announced just before and is still in
  view. The silent repeat used to win when its confidence was higher.
- Observations with an unknown field, such as `distance` instead of `distance_m`,
  or with a boolean for `confidence` or `distance_m` are now rejected with an
  error that names the field. Unknown fields used to be ignored.
- Spoken guidance defaults to Mandarin Chinese (`zh-CN`), 1–3 words per prompt;
  `QUIETFRAME_LOCALE=en` switches to English. Each event carries a longer `detail`.
- Traffic lights are prompts, never commands: red is an urgent, non-actionable
  prompt. Traffic-light priority moved from P0 to P3 in the v2 list.
- `SpeechSink.interrupt()` and a preemptive `PriorityAnnouncer`: urgent prompts
  cut off older speech; stale ordinary prompts are dropped.
- The synthetic eval is now described as a regression test; both evals fail on
  any dangerous-direction error, even with `--no-strict`.
- `facts.yml` plus `scripts/check_facts.py` (run in CI) pin quoted figures.
- Retention (9 of 64) is the north star; renders and marketing are paused; the
  Lifelog contracts and the carrier-board spec are frozen.
- Lifelog app: the "uncertain" badge follows the answer's status; privacy,
  backup and audio copy now matches the contracts.

## Unreleased — Package rename with a compatibility layer (2026-12-12)

- The import package is `quietframe`. A forwarding alias keeps older imports
  working until 2.0, and it resolves to the same module objects, so class
  identity and `isinstance` checks are unaffected.
- Environment variables are `QUIETFRAME_*`. The previous prefix is still read
  and warns once, so an existing `.env` cannot silently fall back to demo
  defaults.
- Evaluation labels written under the previous schema identifier still load.
- Documentation, CI workflows, the Lifelog contracts and the packaged fixtures
  use the new names.

## Unreleased — Documentation and build housekeeping (2026-12-12)

- `.gitattributes` drops LFS rules for seven file paths that no longer exist in
  the repository.
- README §6.2 states the current demo scope directly for tactile-paving
  navigation and object search.
- The Python distribution is named `quietframe` in `pyproject.toml`, the API
  metadata and the evaluation reports. The import package, the environment
  variables and the documented commands are unchanged.

## Unreleased — License change (2026-12-11)

- Project license changed from MIT to Apache License 2.0, adding an
  express patent grant and patent-retaliation clause. Releases before
  2026-12-11 remain available under MIT. Added NOTICE and TRADEMARK.md
  (name/logo use policy); third-party components keep their own licenses.

## Unreleased — README accuracy pass (December 2026)

- README, `docs/V2_PRIORITIES.md` and `docs/SAFETY_NOTE.md` no longer say the
  guidance rule layer has made no errors; they name the two selection defects
  fixed in the guidance selection entry below. The safety-rule table quotes the messages the engine actually
  outputs, and the "never records" line is limited to the navigation package.
- The 64 users and 85 responses are described as survey respondents, not as
  people from the three communities that received making instruction, with a
  note on how they relate to the ~60 people reached.
- Render alt texts start with "Render:".

## Unreleased — Guidance selection fixes (December 2026)

- Repeat suppression is recorded only for the guidance a frame actually
  outputs. Before, every observation in a frame started a cooldown, so an
  obstacle that lost to a red light could be reported as "Repeated message
  suppressed." in the next frame without ever having been output.
- An uncertainty status about a traffic light or obstacle now outranks
  navigation messages. Before, a crosswalk at 0.85 beat a red light at 0.65,
  and no uncertainty notice was given. Urgent actionable guidance still comes
  first. The order is documented in `quietframe/pipeline.py`.
- A red light or near obstacle that is still in view inside its cooldown
  window now keeps priority as a silent repeat. Before, a red light already
  announced in the previous frame lost to a crosswalk, so "Crosswalk detected.
  Keep your heading" could be output while the light was red. A traffic light
  with an invalid confidence score is also treated as an uncertain hazard.
- `GuidanceEngine.evaluate` and `GuidanceEngine.commit` split `assess` into a
  look and a record step; `assess` behaves as before.
- Exhaustive tests over pairs of observations, plus both cases above as
  regression tests. The synthetic lamp evaluation lock is unchanged.
- LICENSE names Dresden Goehner as copyright holder. `docs/FEEDBACK.md` no
  longer presents a quote about the earlier prototype as evidence about this
  repository's guidance engine.

## Unreleased — Tactile Math Atlas plate tags (December 2026)

- `quietframe-tactile` and `/api/tactile/*` speak a [Tactile Math Atlas](https://github.com/DresdenGman/Tactile-Math-Atlas)
  plate's tour when its NFC tag ("Atlas tag v1") is read by a USB reader on the
  host (optional `nfc` extra, nfcpy) or posted by another reader. Only the
  bundled, hash-checked tours are spoken; tag text and tag UIDs are never
  spoken, stored, or returned. A `/tactile` page picks and stops plates.
- The glasses have no NFC radio and their guidance rules are unchanged.
  Not tried with a real tag, reader, or student. See
  [docs/TACTILE_MATH_ATLAS.md](docs/TACTILE_MATH_ATLAS.md).
- The bundled tours are re-synced to 32 plates: the Atlas added a coverage
  plate (what a calibrated 90 percent forecast interval promised and delivered in PJM in the 2013-14 winter). Copied
  unchanged by `scripts/sync_tactile_atlas.py`; no code changes.

## Unreleased — English-only repository and a hardening pass (December 2026)

### As-printed renders
- New photoreal Blender renders of every housing shaded as FDM prints: 0.20 mm
  layer lines, top-skin raster, Z-seam and real filament materials (PLA, PETG,
  silk, translucent PETG). They replace the smooth graphite studio renders
  `assets/renders/01`–`07` and `assets/scenes/08`–`09` (now JPEG, about 2–3 MB
  smaller each) and add nine colourways, three texture macros and the v0.5 ToF
  housings. Renders, not photographs: v0.4 and v0.5 have not been fabricated.
  Script, acceptance checks and reproduction steps:
  [design/print-renders](design/print-renders/README.md).

### Language
- The repository is now English-only. The one exception is a one-page Chinese
  guide, [docs/README.zh-CN.md](docs/README.zh-CN.md).
- Guidance messages, the demo dashboard, CLI output and spoken guidance are
  English (default edge-tts voice: `en-US-AriaNeural`).
- The Lifelog website and app drop the zh-CN locale and the language toggle.
- The participant survey export is published as one English column block. The
  49 Chinese-language responses were mapped to the identical English options
  (multiple choice) or translated (open-ended answers); every published count
  reproduces exactly. See [data/feedback/README.md](data/feedback/README.md).
- Internal and community documents were translated; `docs/one-pagers/users-bilingual.md`
  is now `docs/one-pagers/users.md`, and the residents'-committee outreach
  drafts are `docs/internal/COMMUNITY_OFFICE_OUTREACH_*.md`.

### Guidance engine and service
- `Guidance` carries an explicit `suppressed` flag; speech and the dashboard no
  longer compare message text to detect a suppressed repeat.
- Booleans, strings and NaN as confidence or distance are rejected as invalid
  (a `True` confidence previously counted as 1.0 and could issue a command).
- Each hardware device has its own repeat-suppression history, so one unit can
  no longer silence another's red-light warning.
- Device tokens are compared in constant time.
- The WebSocket reports invalid JSON or observations and stays open instead of
  closing with a server error.
- Camera-frame inference runs off the event loop.
- `DELETE /api/events` clears the in-memory history and the dashboard cooldown.
- `/api/health` reports the version, confidence gate and cooldown.
- The dashboard is served with a strict Content-Security-Policy; all responses
  carry `X-Content-Type-Options: nosniff`.
- `QUIETFRAME_MODE=hardware` without `DEVICE_INGEST_TOKEN` now fails at start-up
  with instructions; malformed port and rate-limit values give readable errors.
- The rate limiter forgets idle devices so memory stays bounded.
- New regression tests (`tests/test_hardening.py`), including a test that the
  navigation package never imports Lifelog.

### Demo dashboard
- Shows each observation's confidence against the 0.70 gate, marks suppressed
  repeats, lists per-frame observations on the camera path, and restores the
  event history on load.
- Keyboard shortcuts 1–4, a skip link, visible focus, a light theme,
  reduced-motion support, an honest offline state with automatic retry, and
  camera release when the tab is hidden.
- Fixed a style collision that laid out "status"-level results in one row.
- New screen recording: `assets/demo-recording.gif`.

### Lifelog website
- Every page used to inline ~300 KB of featured-day frames and transcripts; the
  evidence sheet now fetches `/evidence/en.json` on first open. The static
  export shrank from about 636 MB to about 46 MB.
- Navigation highlights the current page (trailing-slash mismatch fixed).
- The timeline no longer swallows browser shortcuts (Cmd/Ctrl+P, Alt+Arrow) or
  keys typed in dialogs.
- Saved theme and large-text preferences apply before first paint.
- Dark-theme calendar cells have readable text; the waveform follows the theme.
- Per-page titles, an absolute Open Graph image URL, a generic 404 page, an
  empty state on days without speakers, lazy-loaded images and thumbnail-sized
  film-strip frames.
- Cookies are scoped to the site path; the summary's expiry date is computed
  instead of string-replaced; lint ignores the build output; CI runs unit tests.

### Lifelog app
- Version shown from `package.json`; fonts bundled instead of loaded from Google
  Fonts; a restrictive Tauri CSP; keyboard-operable film strip; accessible
  dialogs with focus management; system theme follows the OS live; values read
  from local storage are validated; dead evidence-modal code removed.

### Documentation and tooling
- README: corrected the battery (36%, not 38%) and audio (28%, not 30%)
  figures to match the survey data; fixed broken links.
- Python 3.13 added to CI and classifiers; `ruff` lint runs in CI; console
  scripts `quietframe-replay` and `quietframe-live`.
