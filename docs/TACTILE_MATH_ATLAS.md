# Tactile Math Atlas plates: speaking a plate's tour from its NFC tag

[Tactile Math Atlas](https://github.com/DresdenGman/Tactile-Math-Atlas) is a set of 3D-printable math plates for blind and low-vision students. Each plate can carry an NFC sticker. When a reader connected to QuietFrame reads that sticker, QuietFrame speaks the plate's tour, with the same voice setting as the rest of the prototype (`QUIETFRAME_TTS`).

**Status.** Not tried with a real tag, a real reader, or a blind or low-vision student. The code is tested with simulated tags and a simulated reader only. Nobody has measured read distance.

**The glasses have no NFC radio.** The XIAO ESP32S3 Sense board in the [reference build](ELECTRONICS.md) has no NFC hardware, and NFC reads at a few centimetres, which a head-worn reader would not reach on a desk. Tags come from a USB reader on the computer running QuietFrame, or from another reader that posts to the service.

**For a desk, not for walking.** Tours are long and the voice is shared with navigation guidance. Do not run a tour while relying on guidance. The guidance rules (`guidance.py`, `pipeline.py`, `vision.py`) are not changed by this feature, and tags never enter the guidance event history.

## What is on a tag

The format is "Atlas tag v1", defined in the Atlas repository (`src/tactile_math/tags.py`, `docs/DESIGN.md`). One NDEF message, two records:

1. A URI record: the GitHub page of the plate's tour text. A phone with no app opens it.
2. An external-type record, type `dresdengman.github.io:tma1`, whose payload is the plate id, for example `linear`.

QuietFrame reads record 2. If only the URI record is there and it is a plate tour address, QuietFrame uses the id from the address.

## What QuietFrame says, and what it never says

QuietFrame speaks only the tours bundled in `quietframe/data/tactile_atlas/`: the Atlas `tags/manifest.json` and `audio/scripts/<id>.txt`, copied unchanged. Each script's SHA-256 is checked against the manifest when the bundle loads; a mismatch stops the feature with an error.

Text read from a tag is used only to look up a known plate id. It is never spoken, logged, or returned by the API. A tag that is not a known plate makes QuietFrame say one fixed sentence, "This tag is not a known math plate.", at most once every 5 seconds.

A tag's UID (serial number) is never read. The tag history keeps the time, the plate id, and the action (`playing`, `repeat`, `stopped`, `rejected`, and so on), in memory only, at most 50 entries.

## How tours behave

- A known plate starts its tour, one sentence at a time.
- A reader sees a held tag many times. The same plate read again within 2 seconds is ignored, and holding a tag keeps it ignored.
- Read the same plate again after that, while its tour is playing, to stop it.
- Read a different plate to switch. The switch happens at the end of the current sentence, because the speech outputs cannot be interrupted mid-sentence.

## Four ways to read a tag

### 1. A phone with no app

Nothing to install. The tag's first record opens the plate's tour text on GitHub, which the phone's screen reader can read. This does not involve QuietFrame.

### 2. The Atlas tag page

`site/tag.html` in the Atlas repository reads and writes tags with Web NFC, which only Chrome on Android offers, and only on an https page or localhost. It plays the Atlas narration and tone files. This does not involve QuietFrame either.

### 3. A USB reader on the QuietFrame computer

```bash
python -m pip install -e '.[nfc]'        # nfcpy
QUIETFRAME_TTS=pyttsx3 quietframe-tactile --reader usb
```

`--reader` takes any device string nfcpy accepts (`usb`, `usb:072f:2200`, …); see the nfcpy documentation for the readers it supports and the operating-system setup they need. Every sentence is also printed. Ctrl-C stops; `--stop-after SECONDS` stops on its own. The command exits with 0 on success, 1 for an unknown plate, 2 for invalid settings or a missing dependency, and 3 if no reader is found.

The CLI reads `QUIETFRAME_TTS` from the environment or `.env`, just like the service. Speech is off by default. With `edge`, the CLI sends the tour sentences to Microsoft's speech service and requests an English voice regardless of the guidance language. `--list` skips speech setup and configuration checks.

Without a reader:

```bash
quietframe-tactile --list
quietframe-tactile --plate polar_rose
quietframe-tactile --payload 91014d55...   # NDEF hex, a tour URL, or a plate id
```

### 4. Over HTTP

The service (`python main.py`) adds:

| Method and path | Body | Result |
|---|---|---|
| `GET /api/tactile/plates` | — | The bundled plates |
| `POST /api/tactile/tag` | `{"payload": "<NDEF hex, tour URL, or id>"}` or `{"plate": "<id>"}`, at most 2 KB | `playing`, `repeat`, `stopped`, `rejected`, or `rejected_quiet`, and the plate now playing |
| `POST /api/tactile/stop` | — | Stops the tour |
| `GET /api/tactile/events` | — | Recent tag history |

The page at `/tactile`, linked from the dashboard footer, uses these to pick a plate, stop it, and show the history.

In demo mode the service listens on 127.0.0.1 and these endpoints need no token. In hardware mode, `tag` and `stop` need the same `X-Device-Token` and `X-Device-Id` headers as the [device gateway](HARDWARE_GATEWAY.md), with their own per-device rate limit (`DEVICE_MAX_REQUESTS_PER_MINUTE`). The same network limits apply: a controlled development network, and TLS before anything else.

A phone page cannot use Web NFC on plain http from another machine, because Web NFC needs a secure page. To post from a phone, serve QuietFrame over https on the development network (for example uvicorn's `--ssl-keyfile` and `--ssl-certfile` with a locally trusted certificate) and keep the device token out of the page's source.

## Proposal, not built: a handheld reader

A handheld reader could be a second XIAO ESP32S3 with a PN532 NFC module on its I2C bus, posting `{"payload": "<hex>"}` to `/api/tactile/tag` with the device token. Datasheet values: the PN532's I2C address is 0x24, so it would not clash with the VL53L0X distance sensor at 0x29 if both shared one bus. This is not built: there is no firmware for it in this repository, and no part of the glasses' wiring changes.

## Keeping the bundle in step

When the Atlas tours change, regenerate the Atlas manifest there (`tactile-math tags`), then here:

```bash
python scripts/sync_tactile_atlas.py --atlas ../Tactile-Math-Atlas
```

The script refuses a checkout whose scripts do not match its manifest. `tests/test_tactile.py` pins the tag type and the `linear` test vector, the same values as the Atlas repository's `tests/test_tags.py`.

The tour scripts are © Dresden Goehner, CC BY 4.0; see `quietframe/data/tactile_atlas/NOTICE.md`.

## Not done

- No tag has been written or read with this code. No USB reader model has been tried.
- No read distance has been measured.
- No blind or low-vision student, and no screen-reader user, has tried a tour.
- The handheld reader above is not built.
