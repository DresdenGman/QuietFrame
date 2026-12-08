#!/usr/bin/env python3
"""Acceptance checks for the as-printed renders (see design/print-renders/README.md).

    python design/print-renders/check_renders.py            # check the committed JPEGs
    python design/print-renders/check_renders.py --export   # first convert fresh PNG renders to JPEG

Needs Pillow and NumPy. Exits non-zero if any check fails.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "assets/renders/print_renders_manifest.json"
MAX_BYTES = 1_500_000
JPEG_QUALITY = 92


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def export(manifest: dict) -> dict:
    """PNG renders -> JPEG (quality 92, no chroma subsampling); manifest keys follow the new names."""
    images = {}
    for key, meta in manifest["images"].items():
        src = ROOT / key
        dst = src.with_suffix(".jpg")
        if src.suffix == ".png" and src.exists():
            im = Image.open(src).convert("RGB")
            im.save(dst, quality=JPEG_QUALITY, subsampling=0, optimize=True, progressive=True)
            src.unlink()
        images[str(dst.relative_to(ROOT))] = meta
    manifest["images"] = images
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def luminance(a: np.ndarray) -> np.ndarray:
    return a[..., 0] * 0.2126 + a[..., 1] * 0.7152 + a[..., 2] * 0.0722


def fireflies(lum: np.ndarray) -> int:
    """Pixels more than 60 levels brighter than every one of their 8 neighbours."""
    c = lum[1:-1, 1:-1]
    neigh = np.stack([lum[1 + dy:lum.shape[0] - 1 + dy, 1 + dx:lum.shape[1] - 1 + dx]
                      for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx])
    return int(((c - neigh.max(axis=0)) > 60).sum())


def layer_pitch_px(lum: np.ndarray, box: tuple[int, int, int, int]) -> float:
    """Dominant vertical period (pixels) in a wall region, from the mean column spectrum."""
    x0, y0, x1, y1 = box
    reg = lum[y0:y1, x0:x1]
    reg = reg - reg.mean(axis=0, keepdims=True)
    spec = np.abs(np.fft.rfft(reg * np.hanning(reg.shape[0])[:, None], axis=0)).mean(axis=1)
    freqs = np.fft.rfftfreq(reg.shape[0])
    band = (freqs > 1 / 40) & (freqs < 1 / 4)
    k = np.argmax(np.where(band, spec, 0))
    # parabolic refinement of the peak
    if 0 < k < len(spec) - 1:
        a, b, c = spec[k - 1], spec[k], spec[k + 1]
        k = k + 0.5 * (a - c) / (a - 2 * b + c)
    return 1 / (k / reg.shape[0])


def main() -> int:
    manifest = json.loads(MANIFEST.read_text())
    if "--export" in sys.argv:
        manifest = export(manifest)
    results, failed = [], False

    def check(name, ok, detail):
        nonlocal failed
        failed |= not ok
        results.append(f"{'PASS' if ok else 'FAIL'}  {name:<44} {detail}")

    # G1: every render names geometry files whose bytes are unchanged since rendering
    for key, meta in manifest["images"].items():
        for part, g in meta["geometry"].items():
            ok = sha(ROOT / g["file"])[:16] == g["sha256_16"]
            if not ok:
                check(f"G1 geometry {key} {part}", ok, g["file"])
    check("G1 geometry hashes", not failed, f"{len(manifest['images'])} images, STL bytes match the manifest")

    for key, meta in sorted(manifest["images"].items()):
        p = ROOT / key
        a = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
        lum = luminance(a)
        name = Path(key).stem
        size = p.stat().st_size
        check(f"H2 size {name}", size <= MAX_BYTES, f"{size / 1e6:.2f} MB")
        clip = float((a.max(axis=2) >= 254).mean())
        check(f"R3 clipping {name}", clip < 0.003, f"{clip * 100:.3f}% pixels at 254-255")
        crushed = float((lum <= 2).mean())
        check(f"R3 crushed shadows {name}", crushed < 0.003, f"{crushed * 100:.3f}% pixels at 0-2")
        ff = fireflies(lum)
        check(f"R2 fireflies {name}", ff == 0, f"{ff} isolated hot pixels")

    # R1: layer pitch on the flat, vertical bridge wall of v0.5 (x = 0), 40 mm field, 6 deg elevation
    key = "assets/renders/v0.5/v05_center_window.jpg"
    if key in manifest["images"]:
        meta = manifest["images"][key]
        w = meta["resolution"][0]
        px_per_mm = w / 40.0
        expected = 0.20 * px_per_mm * np.cos(np.radians(6))
        lum = luminance(np.asarray(Image.open(ROOT / key).convert("RGB")).astype(np.float32))
        h = lum.shape[0]
        box = (int(w * 0.05), int(h * 0.40), int(w * 0.40), int(h * 0.65))  # lower wall, left of the window
        measured = layer_pitch_px(lum, box)
        err = abs(measured / expected - 1)
        check("R1 layer pitch (v0.5 bridge wall)", err <= 0.05,
              f"measured {measured:.2f} px, expected {expected:.2f} px for 0.20 mm ({err * 100:.1f}% off)")
    print("\n".join(results))
    print("\nRESULT:", "FAIL" if failed else "ALL CHECKS PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
