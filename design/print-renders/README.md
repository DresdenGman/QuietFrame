# As-printed renders

> **Paused (December 2026).** New renders and marketing assets are paused until the retention north star moves ([roadmap](../../docs/ROADMAP.md#north-star-retention)). Existing files stay as they are.

Photoreal Blender renders of every QuietFrame housing, shaded as FDM prints in nine filaments. They replace the
earlier studio renders (01–09), which showed the enclosure in a smooth graphite material that no printer produces.

**These are renders, not photographs.** Neither the v0.4 enclosure nor the v0.5 ToF housings has been fabricated.
The grey filament matches the printed earlier prototype ([photographs](../../assets/hardware-five-panel.png)), and
every colourway shows how the published part would look printed in that material. The STLs themselves are, as
[design/v0.4](../v0.4/README.md) says, not production-approved printing files.

## What is rendered

| Model | Geometry (imported unchanged) | Images |
|---|---|---|
| Continuous Facets v0.4 | `design/v0.4/housing_lower.stl`, `housing_upper.stl`; nose supports and camera parts from the v0.4 `.blend` | `assets/renders/01`–`07`, `assets/scenes/08`–`12`, `assets/renders/macros/`, `assets/renders/colours/`, `assets/promo/` |
| v0.5 ToF, centre window | `design/v0.5-tof/housing_lower_tof.stl`, `housing_upper_tof.stl`; GY-530 board and sensor envelopes | `assets/renders/v0.5/v05_center_*` |
| v0.5 ToF, corner window, GY-530 | `design/v0.5-tof/variant_gy530_corner/housing_lower_tof.stl`, v0.4 cover | `assets/renders/v0.5/v05_corner_gy530_front` |
| v0.5 ToF, corner window, Pololu 3692 | `design/v0.5-tof/variant_pololu_3692/housing_lower_tof.stl`, v0.4 cover | `assets/renders/v0.5/v05_corner_pololu_front` |

`assets/renders/print_renders_manifest.json` records, for every image, the geometry files and their hashes, the
filaments, the lens, f-stop and distance, the sample count, whether the cover is seated or set down, and whether
true displacement was used.

## How the print look is made

Everything is procedural and in real units (1 Blender unit = 1 mm), so the texture has the right scale in every view:

- **Layers:** a bead every **0.20 mm** of height, counted from each part's own first layer, with a flat crown and
  rounded flanks. Layers are horizontal because the v0.5 README prints the lower shell open side up and the cover
  flat; on sloped faces this produces the familiar stair-stepping.
- **Irregularity:** slightly uneven layer pitch, per-layer wobble, bead height that varies along each line, slow
  Z-banding, about 15 mm surface waviness, and a Z-seam on the outside of the right temple.
- **Top skin:** three perimeter loops that follow the edge of every upward face, then a 0.42 mm diagonal raster;
  the ironed top is glossier than the walls. The perimeters come from a distance-to-edge map of each part's upward
  faces, computed from the STL when the model loads. **Underside:** a fine textured-plate finish.
- **Close-ups:** the two print-texture macros (`macro_layers`, `macro_top_skin`) use true displacement with
  adaptive subdivision, so silhouettes and chamfers show the steps instead of a smooth outline. Only the smooth
  fundamental of each bead is displaced, along the vertex-averaged normal; the sharp valley between beads stays in
  the bump map, because a cusp sampled differently in neighbouring dicing patches leaves dark dashes along facet
  edges. Blender 5.3's Metal backend drops parts of adaptively subdivided meshes, so these two render on the CPU.
- **Level of detail:** where one layer or line is narrower than about two pixels, its relief fades to the average,
  as a lens and sensor would average it, instead of aliasing into a mottled pattern. What stays visible at that
  scale is what a camera records on a real print: irregularity across groups of a few layers (fine horizontal
  striation) and a slightly anisotropic sheen along the layers.
- **Filaments:** matte PLA (with subsurface scattering for white and orange), glossy PETG, silk PLA (metallic,
  anisotropic along the layers) and translucent PETG (transmission with blue volume absorption).
- **Photography:** 100 mm lens on a 36 mm sensor, real f-numbers (f/11–f/16 for the product shots, f/4–f/16 for
  scenes and promotional stills; the macros show the shallow depth of field that implies), a seamless paper sweep that turns with the camera, a key softbox, fill scrim, rim strip, top
  diffuser and a soft on-axis fill placed relative to the camera, AgX colour, 512 samples with OpenImageDenoise.
- **Assembly:** the CAD files hold the cover 0.16 mm above the rim; in the renders it is seated, as gravity would
  seat it. In `07` the two printed housing parts lie side by side, with the printed nose supports in the shell and no camera parts fitted.
- **Staged sets:** the desk (phone, cloth notebook, mug) and maker bench (textured PEI sheet, cardboard filament
  spool, a printed test cube) are generic props modelled in the script on an oiled-oak bench. They are staging,
  not project hardware. The lifestyle scenes (`assets/scenes/10`–`12`: hallway console, desk by a window, bedside
  table) and the promotional stills (`assets/promo/`) are built the same way. Their light comes from a sun or lamp
  with flat shadow masks (window bars, blind slats, a canopy of leaf shapes) that the camera never sees.
  Two per-shot settings change the look, not the geometry: `relief` scales the slow shell banding and waviness and
  layer-group striation (0.15 for the low, grazing bedside lamp, where full relief reads as wood grain), and `sss`
  scales PLA subsurface scattering (off for the back-lit slate still, where light glowed through the thin wall by
  the camera).

Only render-side fixes touch the source files: the v0.4 nose supports are stored as an unwelded triangle soup, so
their coincident vertices are welded (0.1 µm) to stop black speckles. No housing vertex is changed.

The v0.5 ToF board is a keep-out envelope (PCB plus component height in one slab). The renders keep its outline,
sensor position and total depth, and turn it into a populated module: a PCB of the true thickness, generic SMD
parts placed by a seeded random layout, header pads, a silkscreen frame, and the sensor's two aperture windows. It is
a plausible module, not a copy of a specific board layout.

## Reproduce

```bash
python design/v0.5-tof/build_tof_mount.py --out build/tof_refs/center
python design/v0.5-tof/build_tof_mount.py --placement corner --out build/tof_refs/corner_gy530
python design/v0.5-tof/build_tof_mount.py --placement corner --board pololu_3692 --out build/tof_refs/corner_pololu
blender --background --factory-startup --python design/print-renders/render_print.py -- --refs build/tof_refs
python design/print-renders/check_renders.py --export
python design/print-renders/contact_sheet.py
```

The build steps only regenerate the board and sensor envelopes (not committed); the housing STLs they write are
byte-identical to the committed ones. `--only NAME,...` renders a subset; `--preview` renders small and fast. `check_renders.py` exits non-zero unless every
check passes: geometry hashes, file size (≤ 1.5 MB), clipping and crushed shadows (< 0.3 % of pixels), isolated hot
pixels (none) and the measured layer pitch on the v0.5 bridge wall (0.20 mm ± 5 %).
