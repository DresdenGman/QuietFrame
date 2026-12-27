"""quietframe-tactile: speak a Tactile Math Atlas plate's tour from its NFC tag.

    quietframe-tactile --list
    quietframe-tactile --plate linear
    quietframe-tactile --payload 91014d55...          # NDEF hex, tour URL, or plate id
    quietframe-tactile --reader usb --stop-after 600  # needs: pip install -e '.[nfc]'

Speech follows QUIETFRAME_TTS (none, edge, or pyttsx3) from the environment or
.env, and always uses an English voice; every sentence is also printed. A USB
reader is read with nfcpy. The tag's UID is never read.

For a desk, not for walking. Not tried with a real tag, reader, or student.
"""

from __future__ import annotations

import argparse
import math
import sys
from time import monotonic

from .config import load_settings
from .speech import SpeechDependencyError, resolve_speech
from .tactile import Atlas, BundleError, TourPlayer, read_payload

EXIT_OK, EXIT_REJECTED, EXIT_DEPENDENCY, EXIT_READER = 0, 1, 2, 3


class PrintingSink:
    """Prints each sentence, then hands it to the chosen voice."""

    def __init__(self, inner, out=sys.stdout) -> None:
        self.inner = inner
        self.out = out

    def speak(self, text: str) -> None:
        print(text, file=self.out, flush=True)
        self.inner.speak(text)

    def interrupt(self) -> None:
        interrupt = getattr(self.inner, "interrupt", None)
        if interrupt is not None:
            interrupt()


def _positive_seconds(raw: str) -> float:
    try:
        value = float(raw)
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"invalid --stop-after value: {raw!r}") from error
    if not math.isfinite(value) or value <= 0:
        raise argparse.ArgumentTypeError("--stop-after must be a positive finite number of seconds")
    return value


def _nfc_module():
    try:
        import nfc  # noqa: PLC0415 - optional dependency
    except ImportError:
        return None
    return nfc


def run_reader(player: TourPlayer, device: str, stop_after: float, nfc_module=None, err=sys.stderr) -> int:
    nfc = nfc_module or _nfc_module()
    if nfc is None:
        print(
            "The USB reader needs nfcpy. Install the nfc extra: pip install -e '.[nfc]'",
            file=err,
        )
        return EXIT_DEPENDENCY
    deadline = monotonic() + stop_after if stop_after > 0 else None

    def done() -> bool:
        return deadline is not None and monotonic() >= deadline

    def on_connect(tag) -> bool:
        # Only the NDEF message is read. tag.identifier (the UID) is never touched.
        ndef = getattr(tag, "ndef", None)
        octets = getattr(ndef, "octets", None) if ndef is not None else None
        player.tag(read_payload(bytes(octets) if octets else b""))
        return True  # wait until the tag is taken away

    try:
        frontend = nfc.ContactlessFrontend(device)
    except OSError as error:
        print(f"No NFC reader at {device!r}: {error}", file=err)
        return EXIT_READER
    if not frontend:
        print(f"No NFC reader at {device!r}.", file=err)
        return EXIT_READER
    try:
        while not done():
            frontend.connect(rdwr={"on-connect": on_connect, "beep-on-connect": False}, terminate=done)
    except KeyboardInterrupt:
        pass
    finally:
        frontend.close()
    return EXIT_OK


def main(argv: list[str] | None = None, out=sys.stdout, err=sys.stderr, sink=None, nfc_module=None) -> int:
    parser = argparse.ArgumentParser(prog="quietframe-tactile", description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--list", action="store_true", help="list the bundled plates")
    group.add_argument("--plate", help="speak one plate's tour")
    group.add_argument("--payload", help="NDEF message as hex, a tour URL, or a plate id")
    group.add_argument("--reader", help="read tags from an nfcpy device, for example 'usb'")
    parser.add_argument(
        "--stop-after",
        type=_positive_seconds,
        default=None,
        help="with --reader: stop after this many seconds",
    )
    args = parser.parse_args(argv)
    if args.stop_after is not None and not args.reader:
        parser.error("--stop-after is only valid with --reader")

    try:
        atlas = Atlas.load()
    except BundleError as error:
        print(f"Tactile bundle problem: {error}", file=err)
        return EXIT_DEPENDENCY

    if args.list:
        for item in atlas.summary():
            print(f"{item['id']:16} {item['title']}", file=out)
        return EXIT_OK

    if sink is None:
        try:
            settings = load_settings()
            # The bundled tours are English, so ask for the English voice
            # whatever the guidance locale setting is.
            sink = resolve_speech(settings.tts, locale="en")
        except (SpeechDependencyError, ValueError) as error:
            print(str(error), file=err)
            return EXIT_DEPENDENCY
    player = TourPlayer(atlas, PrintingSink(sink, out))
    try:
        if args.reader:
            return run_reader(player, args.reader, args.stop_after or 0.0, nfc_module=nfc_module, err=err)
        if args.plate:
            result = player.choose(args.plate)
            if result != "playing":
                print(f"Unknown plate {args.plate!r}. Try --list.", file=err)
                return EXIT_REJECTED
        else:
            result = player.tag(read_payload(args.payload))
        player.wait_idle(timeout=600)
        return EXIT_OK if result == "playing" else EXIT_REJECTED
    finally:
        player.close()


if __name__ == "__main__":
    raise SystemExit(main())
