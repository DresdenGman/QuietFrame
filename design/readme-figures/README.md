# README figures

`build.py` draws the cover and the six animated figures in `assets/svg/`.
They share one editorial system: a Swiss grid, paper `#F3F2EE`, ink `#0E0E0E`
and one accent, signal orange `#FF4F00` (the v0.4 "signal orange" filament).

Fonts are subset to the characters each file uses and embedded, so every
figure renders the same everywhere: **Inter Tight** (800, 400) and
**JetBrains Mono** (400), both under the SIL Open Font License 1.1, which
permits embedding. Motion stops under `prefers-reduced-motion`, and every
figure has a meaningful still frame.

Rebuild:

```bash
npm pack @fontsource/inter-tight@5.3.1 @fontsource/jetbrains-mono@5.3.1
mkdir -p fonts && for f in fontsource-*.tgz; do mkdir -p "fonts/${f%.tgz}" && tar xzf "$f" -C "fonts/${f%.tgz}" --strip-components=1; done
python -m pip install fonttools brotli pillow
QF_FONTS=fonts python design/readme-figures/build.py
```

Figures quote the guidance engine's English prompts. The glasses speak
Mandarin by default; `QUIETFRAME_LOCALE=en` switches to English.

Those quotes live in one shared file, [`design/scenes.json`](../scenes.json):
`build.py` and the demo animation (`design/demo-gifs/scenes.html`, embedded
by `render.mjs`) read it, and `tests/test_figure_scenes.py` runs every entry
through `GuidanceEngine` in CI. After a wording change the test fails and
names the figure files to regenerate; update `expected_message` in
`design/scenes.json`, rebuild the figures with the commands above, and
re-render `assets/demo.gif` with the commands at the top of
`design/demo-gifs/render.mjs`. Regenerating with no wording change produces
byte-identical SVGs.
