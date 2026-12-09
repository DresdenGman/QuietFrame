#!/usr/bin/env python3
"""Build assets/renders/colours/contact_sheet.jpg (3 x 3 colourways, labelled) from the colour renders.

    python design/print-renders/contact_sheet.py

Needs Pillow. Labels come from print_renders_manifest.json.
"""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
COLOURS = ROOT / "assets/renders/colours"
ORDER = ["grey", "black", "white", "orange", "sage", "navy_petg", "silk_silver", "clear_petg", "two_tone"]
CROP = (0.08, 0.14, 0.92, 0.86)  # product occupies the middle of every colour render
TILE_W, GAP, LABEL_H, MARGIN = 760, 12, 46, 24
FONTS = ["/System/Library/Fonts/HelveticaNeue.ttc", "/System/Library/Fonts/Helvetica.ttc",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]


def font(size: int):
    for f in FONTS:
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            continue
    return ImageFont.load_default()


def label(cw: dict) -> str:
    return cw["lower"] if cw["lower"] == cw["cover"] else f"{cw['lower']} + {cw['cover']} cover"


def main() -> None:
    images = json.loads((ROOT / "assets/renders/print_renders_manifest.json").read_text())["images"]
    tiles = []
    for name in ORDER:
        key = f"assets/renders/colours/colour_{name}.jpg"
        im = Image.open(ROOT / key).convert("RGB")
        w, h = im.size
        im = im.crop((int(w * CROP[0]), int(h * CROP[1]), int(w * CROP[2]), int(h * CROP[3])))
        im = im.resize((TILE_W, round(TILE_W * im.height / im.width)), Image.LANCZOS)
        tiles.append((im, label(images[key]["colourway"])))
    th = tiles[0][0].height
    cols, rows = 3, 3
    W = MARGIN * 2 + cols * TILE_W + (cols - 1) * GAP
    H = MARGIN * 2 + rows * (th + LABEL_H) + (rows - 1) * GAP + 40
    sheet = Image.new("RGB", (W, H), (238, 237, 234))
    d = ImageDraw.Draw(sheet)
    f, small = font(24), font(20)
    for i, (im, text) in enumerate(tiles):
        x = MARGIN + (i % cols) * (TILE_W + GAP)
        y = MARGIN + (i // cols) * (th + LABEL_H + GAP)
        sheet.paste(im, (x, y))
        d.text((x + 4, y + th + 10), text, fill=(40, 40, 40), font=f)
    d.text((MARGIN, H - MARGIN - 24),
           "Blender renders of the published v0.4 geometry with an FDM print finish. Not photographs; "
           "none of these colourways has been printed.", fill=(90, 90, 90), font=small)
    out = COLOURS / "contact_sheet.jpg"
    sheet.save(out, quality=90, subsampling=0, optimize=True, progressive=True)
    print(out.relative_to(ROOT), sheet.size, f"{out.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
