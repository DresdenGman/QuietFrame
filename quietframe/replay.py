from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from .config import load_settings
from .guidance import GuidanceEngine, Observation


def replay_events(path: Path, engine: GuidanceEngine | None = None) -> list[dict]:
    """Replay newline-delimited observations without any camera or hardware."""
    engine = engine or GuidanceEngine(cooldown_seconds=0)
    outputs: list[dict] = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            observation = Observation(**json.loads(line))
            decision = engine.assess(observation)
        except (
            TypeError,
            AttributeError,
            ValueError,
            RecursionError,
            json.JSONDecodeError,
        ) as error:
            raise ValueError(f"Invalid event on line {number}") from error
        outputs.append({"line": number, **asdict(decision)})
    return outputs


def _single_line(text: str) -> str:
    return " ".join(text.splitlines()).strip()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Replay QuietFrame observations from JSONL.")
    parser.add_argument("events", type=Path, help="Path to a JSONL observation file")
    args = parser.parse_args(argv)
    try:
        settings = load_settings()
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2
    try:
        results = replay_events(args.events, GuidanceEngine(cooldown_seconds=0, locale=settings.locale))
    except FileNotFoundError:
        print(f"Could not read {args.events}: file not found", file=sys.stderr)
        return 1
    except IsADirectoryError:
        print(f"Could not read {args.events}: path is a directory", file=sys.stderr)
        return 1
    except OSError as error:
        reason = _single_line(error.strerror or str(error))
        print(f"Could not read {args.events}: {reason}", file=sys.stderr)
        return 1
    except UnicodeDecodeError as error:
        print(f"Could not read {args.events}: not valid UTF-8 ({_single_line(error.reason)})", file=sys.stderr)
        return 1
    except ValueError as error:
        print(f"{args.events}: {_single_line(str(error))}", file=sys.stderr)
        return 1
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
