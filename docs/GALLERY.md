# Continuous Facets / v0.4 gallery

Renders of the [published v0.4 geometry](../design/v0.4/README.md) and the [v0.5 ToF housings](../design/v0.5-tof/README.md), shaded as FDM prints: 0.20 mm layer lines, a top-skin raster and real filament materials ([how they are made](../design/print-renders/README.md)).

**These are renders, not photographs.** Neither v0.4 nor v0.5 has been fabricated. The grey filament matches the printed earlier prototype ([photographs](../assets/hardware-five-panel.png)); every other colourway is a visualisation of how the part would look printed. Scene props are generic staging, not project hardware requirements.

## 01 / Hero
![Three-quarter view, matte black PLA](../assets/renders/01_hero.jpg)

## 02 / Front
![Front view, grey PLA](../assets/renders/02_front.jpg)

## 03 / Side
![Side view, grey PLA](../assets/renders/03_side.jpg)

## 04 / Top
![Top view, grey PLA](../assets/renders/04_top.jpg)

## 05 / Rear
![Rear view, grey PLA](../assets/renders/05_rear.jpg)

## 06 / Camera detail
![Camera aperture and layer lines on the front corner](../assets/renders/06_detail.jpg)
The external optical part is a visualization; real optics alignment and mounting remain unverified.

## 07 / Open housing, parts side by side
![The open lower shell with the cover set down behind it](../assets/renders/07_open_housing.jpg)
The two printed housing parts side by side, with the printed nose supports in the shell and no camera parts fitted. This view is not a validated assembly sequence; it deliberately does not invent battery, PCB or cable dimensions.

## 08 / Everyday desk
![Digital desk context](../assets/scenes/08_everyday_desk.jpg)
Synthetic scene with a generic phone, notebook and mug on an oak desk. It does not document device use.

## 09 / Maker workbench
![Digital maker context](../assets/scenes/09_maker_workbench.jpg)
Synthetic scene: the part on a textured PEI build sheet, a filament spool and a printed test cube. It is not a photograph of the community instruction described elsewhere.

## Lifestyle scenes

Three staged scenes for where the glasses live day to day. Every prop is generic and modelled in the render script;
the light (window sun, slatted blinds, a bedside lamp) comes from simulated sources, not photographs. None of these
documents real use.

![The grey v0.4 glasses on an oak hallway console in low morning sun, beside a stoneware tray with two house keys, a plain transit card and a folded white cane](../assets/scenes/10_entryway_morning.jpg)
**Hallway, morning.** The folded white cane is there on purpose: QuietFrame is a research prototype that must not
replace a cane, a guide dog or mobility training.

![The grey v0.4 glasses on a desk striped by afternoon sun through slatted blinds, with a phone, a notebook and a mug](../assets/scenes/11_window_desk.jpg)
**Desk by the window, afternoon.**

![The matte black v0.4 glasses on a linen-covered bedside table at night in warm lamp light, beside a closed book and a glass of water](../assets/scenes/12_bedside_night.jpg)
**Bedside, night.**

## Promotional stills

Art-directed renders of the same published v0.4 geometry. Not photographs; none of these colourways has been printed on the v0.4 geometry.

![The v0.4 glasses in signal orange PLA on dark cleft slate, lit by a low raking light from behind](../assets/promo/art_slate.jpg)
**Raking light on slate**, signal orange PLA.

![Top view of the v0.4 glasses in sage green PLA on honed travertine, under dappled leaf shadows](../assets/promo/art_dappled.jpg)
**Leaf shade on travertine**, sage green PLA.

![All nine colourways of the v0.4 glasses arranged on three pale plaster steps](../assets/promo/art_palette.jpg)
**The nine colourways** on plaster steps.

## Filaments

![The v0.4 enclosure in nine filaments](../assets/renders/colours/contact_sheet.jpg)

Grey, matte black, white, signal orange and sage green PLA; navy PETG; silk silver PLA; translucent blue PETG; and a charcoal shell with an orange cover. Full-size images are in [`assets/renders/colours/`](../assets/renders/colours/). None of these colourways has been printed on the v0.4 geometry; the grey matches the earlier prototype's filament.

## Print-texture macros

![Layer lines on a curved temple wall](../assets/renders/macros/macro_layers.jpg)

![Top-skin raster and stair-stepping on the cover](../assets/renders/macros/macro_top_skin.jpg)

![Translucent PETG: layer interfaces visible through the wall](../assets/renders/macros/macro_clear_petg.jpg)

## v0.5 ToF housings

![v0.5, centre window](../assets/renders/v0.5/v05_center_front.jpg)

![v0.5, centre window close-up with the GY-530 board behind it](../assets/renders/v0.5/v05_center_window.jpg)

![v0.5, corner window, GY-530](../assets/renders/v0.5/v05_corner_gy530_front.jpg)

![v0.5, corner window, Pololu 3692](../assets/renders/v0.5/v05_corner_pololu_front.jpg)

The boards and sensors are the envelopes from [`build_tof_mount.py`](../design/v0.5-tof/build_tof_mount.py), not measured parts. The parts, pads and silkscreen drawn on each board are a generic, randomly placed layout on that outline, not the real GY-530 or Pololu board layout.

## 10 / Photography workbench study
![Photography workbench study](../design/v0.4/presentation/10_workbench_photography.png)
Perspective camera, revised lighting, material variation and more detailed generic tool props. Product geometry remains v0.4. This is CGI, not a photograph of a manufactured unit or a community workshop.

## 11 / Material and housing study
![Housing and camera detail](../design/v0.4/presentation/11_material_detail.png)
[Editable scene, render script and consistency record](../design/v0.4/presentation/README.md).

## Worn concept studies

These two are **generated design-study images**, not Blender renders of the v0.4 mesh and not photographs. They explore how a future one-piece enclosure could look when worn; the person shown is not a project participant. The current hardware remains the earlier prototype and the v0.4 enclosure study above.

![Concept render of the wraparound bar worn, front view](../assets/concept/worn-concept-front.jpg)

![Concept render of the wraparound bar worn, side view](../assets/concept/worn-concept-side.jpg)

## Image provenance

The concept drawing was made during design exploration. Every numbered image above was rendered from the actual v0.4 mesh, with consistent geometry across angles. In December 2026 images 01–09 were replaced by the as-printed renders; their [manifest](../assets/renders/print_renders_manifest.json) records the geometry hashes, filaments and cameras. The scenes, [original nine-image manifest](../design/v0.4/render_manifest.json) and [two-image photography manifest](../design/v0.4/presentation/photography_manifest.json) are included so that others can inspect or reproduce them. No identifiable community participants or fabricated endorsements appear in this gallery.

## Social preview

[`assets/social-preview.png`](../assets/social-preview.png) is a 1280×640 card for link previews. It uses the earlier smooth graphite hero render (replaced on this page in December 2026), with the project name and the README's tagline set beside it. The enclosure is that Blender image, not a photograph of a manufactured product. GitHub does not take the file from the repository tree; upload steps are in [Social preview](SOCIAL_PREVIEW.md).

An earlier light-design card is kept at [`assets/social-preview-legacy.png`](../assets/social-preview-legacy.png) for the record and shown in the README; it is not the current share image.
