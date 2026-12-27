# Recorded-video perception evaluation

The consent and redaction checklists are in the next two sections; the operating instructions follow them. This is not legal advice, and it is not a substitute for an in-person informed-consent conversation.

This command scores a **short local clip** the operator already has. It is ready to run. It is not a finished field study: this repository does not contain consented recordings, and a run here is not street validation or a mobility measurement.

`python -m quietframe.eval` stays on generated drawings. `python -m quietframe.eval.recorded` is the recorded-video command. They do not share a labels file. The synthetic pack must not point at a video.

## Informed-consent checklist

Before recording, explain the points below to the person in language they understand, and offer them the same text as a copy (on paper or on their own device). The labels file records only that this was done — never a name, phone number, address, or an identifiable place.

| Check | What to say | Labels field |
|---|---|---|
| Purpose | The clip is used only on this computer to check the prototype's recognition and prompts. It is not published, not uploaded, not used to train a released model, and not evidence of street performance. | `consent.purpose` (state the purpose; do not write anyone's name) and `consent.informed: true` |
| Risks | Prompts can be wrong. This check does not show that crossing a street or traveling alone is safe. A face, a voice, or a place left in the clip can identify someone. | `consent.risks_explained: true` |
| Retention | Raw files stay on the operator's computer, by default under `data/private_eval/`. They are not committed. Delete the clip and the labels when the eval is done, or when the person asks. | `consent.retention` and `consent.local_only: true` |
| Access | Only the person who runs the command on this machine. Not CI, not an issue, not a shared drive or a chat app. | `consent.access` |
| Withdrawal | The person can ask to stop and to delete the local files at any time, without giving a reason. Describe the deletion step in the labels. Do not write contact details into the file. | `consent.withdrawal` |
| Copy | Offer a copy of this text. If the frames contain no person (for example a generated lamp), say "no participant" in `purpose` and set this true because nobody was left uninformed. | `consent.participant_copy_offered: true` |

If any row is not actually true, leave that field false. The command will refuse to score.

## Redaction checklist

Redact the picture and the sound first, then fill in the labels. This command does **not** detect faces, plates, screens, or places, and it does **not** strip audio. It records the operator's attestation. "Unknown" or "still visible" is not a passing value.

| Item | Accepted values | Field |
|---|---|---|
| Faces or identifiable bodies | None `absent`, or already obscured `redacted` | `redaction.faces` |
| License plates | None, or already obscured | `redaction.license_plates` |
| Screens (text, photos, chats) | None, or already obscured | `redaction.screens` |
| Identifiable locations (house numbers, distinctive shop signs, the person's own doorway) | None, or already cropped out / obscured | `redaction.identifiable_locations` |
| Audio, if the recording has any | No audio track `absent`, or the track was removed or silenced `redacted`. The command reads frames only. | `redaction.audio` |
| All of the above are done | `true` | `redaction.confirmed` |

`redacted` means the file you are about to score no longer contains that item. Leaving the raw clip beside it and only writing the word in the labels does not count.

## What stays local

- Raw clips, stills, and completed labels stay outside the repository or under `data/private_eval/`. Git ignores that directory except this note's companions (`README.md` and `.gitkeep`).
- Do not commit recordings, faces, locations, or participant data, including to make the eval look more real.
- CI runs `python -m quietframe.eval.recorded`. With no private labels file it prints `status=skipped` and exits 0. CI does not need a real video and does not download YOLOX weights.
- A report written under `demo_output/` (gitignored) holds counts, times, the redaction enums, confidence notes, and clip descriptions. It does not hold pixels. Consent prose (purpose, retention, access, withdrawal) is not copied into the report, so a pasted report is less likely to carry a name. Do not put names in those fields anyway.

## Schema

`quietframe.perception_eval.recorded_labels`, **version 1**. The committed example is `quietframe/eval/fixtures/recorded_labels.example.json`. It is `example_only` and cannot be scored. Copy it; do not point the command at the copy inside the fixture folder. `session_id` is copied into the report, so use a session label such as `local-2026-11-05`, not a person's name.

The `expect` object is the same one the synthetic pack uses: `category` (`null`, `traffic_light`, `obstacle`, or `crosswalk`), `traffic_light_state` (`null`, `red`, `green`, or `unknown`), `actionable` (`true` or `false`), and optional `urgent_prompt` and `repeat_suppressed`. Traffic lights are never actionable: label a red light with `actionable: false` and `urgent_prompt: true`:

```json
"expect": {"category": "traffic_light", "traffic_light_state": "red", "actionable": false, "urgent_prompt": true}
```

Definitions of false prompts, misses, latency, and repeat suppression are in [EVAL.md](EVAL.md). This command calls the same `score_labeled_frame` function. It does not add a guidance rule and it does not invent a distance. Obstacle observations from this path keep `distance_m` empty, so the near-field urgent warning cannot fire here.

`detector` must be `heuristic`. A weights file on the machine is not loaded. There is no YOLOX label set in this schema.

Each clip has `media.kind` of `video`, `stills` (a directory of images), or `image` (one file), and a local `media.path`. Relative paths are resolved from the labels file's directory, not from the shell's current directory. URLs are rejected. A path inside this repository that git is willing to commit is rejected. The placeholder `REPLACE_WITH_PRIVATE_CLIP` is rejected.

Each sample is **one scored frame**. The guidance clock must not go backwards inside a clip. Clips do not share cooldown state.

| Locator | Which frame is scored | Default guidance clock |
|---|---|---|
| `frame_index` (0-based) | That decoded frame, or that still in filename order | Video: `frame_index / fps`. Stills: `frame_index` seconds, because a folder has no capture clock. |
| `t_seconds` (video only) | The frame whose interval `[index/fps, (index+1)/fps)` contains that time | That `t_seconds` |
| `t_start_seconds` and `t_end_seconds` (video only) | The first frame whose own timestamp falls inside the closed range. Other frames in the range are **not** checked. | That frame's timestamp |

Set `clock_seconds` when the guidance clock should differ from the media time (the synthetic cooldown example is 0 s, 1 s, and 3 s). A single image has no seek: omit the locator or use `frame_index: 0`, and use `clock_seconds` if you score the same picture at more than one time.

`label_confidence` is `sure` (the default) or `uncertain`. An uncertain sample must include a one-line `confidence_note`. Uncertain samples are still scored, and the report counts them. They are not street ground truth.

Optional `expected_summary` uses the same counter names as the synthetic lock. If it is present, a mismatch exits 1 unless `--no-strict` is set. If it is absent, the run is `unlocked`: the table is the result, and exit 0 means the command finished, not that the prototype passed.

A sample may not ask for a frame past **600 frames** or **90 seconds** from the start. Trim the clip. The command never opens a webcam.

Container frame rates outside 1–240 are not trusted. The report then says `fps_source: assumed_30`.

## Command

From the repository root, with the vision extra installed:

```bash
python -m pip install -e '.[dev,vision]'
python -m quietframe.eval.recorded
python -m quietframe.eval recorded --labels data/private_eval/labels.json \
  --output demo_output/recorded_eval.json \
  --csv demo_output/recorded_eval.csv
```

The first command is also what CI runs. With no `data/private_eval/labels.json` it exits 0 and prints `status=skipped`. An explicit `--labels` path that is missing exits 1. `--no-strict` affects only a labels file that carries `expected_summary`.

Exit codes: `0` skipped, scored, or an unlocked result, or a locked result that matches; `1` a bad labels file, a refused attestation, a missing explicit path, a media error, or a lock mismatch; `2` the vision extra is not installed. The skip path does not need OpenCV.

## Run a private clip

1. Complete the consent checklist with the person, or confirm the frames contain no person and write that in `purpose`.
2. Record a short clip. Keep it outside git, or write it straight into `data/private_eval/`.
3. Complete the redaction checklist on the file you will score. Strip audio or confirm there is none.
4. Copy the example and edit the copy:

```bash
cp quietframe/eval/fixtures/recorded_labels.example.json data/private_eval/labels.json
```

5. Set the media path, one sample per frame you intend to count, the `expect` object, and a confidence note wherever the label is uncertain. Set `example_only` to false and the attestation fields to true only when the checklists are done.
6. Run the command above. Read false prompts, misses, repeat suppression, and `uncertain_labels` in the table.
7. Delete the clip and `labels.json` when the session is over or when the person withdraws. Deleting the report under `demo_output/` is part of the same request.

A still sequence is a directory of `.jpg`, `.jpeg`, `.png`, `.bmp`, or `.webp` files. The command sorts them by filename and does not look in subfolders. Prefix names (`00.png`, `01.png`) so the order is the order you labeled.

## Out of scope

Actually collecting consented field recordings is still ahead of this repository. No aggregate street result exists here. Publishing an accuracy number from a private run, as if it were a field trial, is a misuse of the table.

Also out of scope for this command: downloading or scoring YOLOX, measuring distance, changing guidance rules, opening a webcam, sending a frame to a speech service, and training a model on the clip.
