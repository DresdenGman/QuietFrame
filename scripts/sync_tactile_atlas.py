"""Copy the Tactile Math Atlas tag manifest and tour scripts into QuietFrame.

    python scripts/sync_tactile_atlas.py --atlas ../Tactile-Math-Atlas

QuietFrame speaks only text from this bundled copy, never text read from a tag.
The copy is byte-for-byte: tags/manifest.json and audio/scripts/<id>.txt from
an Atlas checkout. Every script is checked against the SHA-256 the manifest
records before anything is written.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

DEFAULT_OUT = Path(__file__).resolve().parents[1] / "quietframe" / "data" / "tactile_atlas"
NOTICE = """# Tactile Math Atlas tour scripts

`manifest.json` and `scripts/*.txt` are copied unchanged from the Tactile Math
Atlas repository (https://github.com/DresdenGman/Tactile-Math-Atlas), files
`tags/manifest.json` and `audio/scripts/<id>.txt`, by
`scripts/sync_tactile_atlas.py`.

Those files are licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
by Dresden Goehner. They are not changed here.

The plates and these tours have not been tried with a blind or low-vision
student, and no NFC tag has been written or read with this code.
"""


class SyncError(RuntimeError):
    pass


def sync(atlas: Path, out: Path = DEFAULT_OUT) -> list[str]:
    manifest_path = atlas / "tags" / "manifest.json"
    if not manifest_path.is_file():
        raise SyncError(f"No tags/manifest.json under {atlas}. Run 'tactile-math tags' there first.")
    raw = manifest_path.read_bytes()
    manifest = json.loads(raw)
    if manifest.get("schema_version") != 1 or manifest.get("external_type") != "dresdengman.github.io:tma1":
        raise SyncError("The Atlas manifest is not Atlas tag v1.")
    scripts = {}
    for plate in manifest["plates"]:
        script = atlas / plate["script"]
        data = script.read_bytes()
        if hashlib.sha256(data).hexdigest() != plate["script_sha256"]:
            raise SyncError(f"{plate['script']} does not match the manifest. Run 'tactile-math tags' in the Atlas.")
        scripts[plate["id"]] = data
    if out.exists():
        shutil.rmtree(out)
    (out / "scripts").mkdir(parents=True)
    (out / "manifest.json").write_bytes(raw)
    for plate_id, data in scripts.items():
        (out / "scripts" / f"{plate_id}.txt").write_bytes(data)
    (out / "NOTICE.md").write_text(NOTICE, encoding="utf-8")
    return sorted(scripts)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--atlas", required=True, type=Path, help="path to a Tactile Math Atlas checkout")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args(argv)
    try:
        ids = sync(args.atlas, args.out)
    except (SyncError, OSError, ValueError, KeyError) as error:
        print(f"sync failed: {error}", file=sys.stderr)
        return 1
    print(f"copied {len(ids)} tour scripts to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
