# QuietFrame v0.5-tof: forward ToF distance sensor (bridge, x = 0)

Adds a forward-facing time-of-flight window and a drop-in cradle at the **centre of the bridge** of the v0.4 housing, with a
generic GY-530 (VL53L0X) module. The v0.4 files are read only; the lower shell and the cover are regenerated as modified copies.
Everything is produced by `build_tof_mount.py` (geometry and checks) and `render_tof.py` (Blender scene and renders).

## Chosen part

| | Part | Board | Range / FoV | Price (1 pc, checked 2026-12-02) |
|---|---|---|---|---|
| **Primary** | Generic **GY-530 VL53L0X** module (4-pin, purple or blue PCB) | **13.3 x 10.5 mm** (listed identically by 10+ sellers), about 1.0 mm PCB + 1.0 mm sensor, Ø3 mounting hole | 30-2000 mm, 25° FoV, 400 kHz I²C, VDD 2.6-3.5 V | **US$1.44** at electropeak.com (in stock; 1.30 at 1000) ≈ ¥10; Taobao ¥2.5-5 typical; AliExpress ≈ US$1.1-2 |
| Option (corner only) | Pololu #3692 VL53L4CD carrier | 17.8 x 12.7 x 1.02 mm, vendor drawing | 1-1200 mm, 18° FoV | US$13.95, https://www.pololu.com/product/3692 |

Links checked 2026-12-02: https://electropeak.com/gy-530-vl53l0x-laser-range-finder (200, US$1.44) ·
https://www.amazon.com/GY-530-VL53L0X-Smallest-f-Flight-ranging/dp/B07TKVKVDJ (200, listed about US$4.70, not re-verified) ·
https://www.taobao.com/list/item/eDVCUXZRZGRnSldRZHZCYk5LU2hVdz09.htm (200, aggregator page) ·
https://alitools.io/en/showcase/gy-530-vl53l0x-world-smallest-time-o-f-flight-tof-laser-ranging-sensor-32859358630 (200).

**Dimension confidence: medium-low.** There is no manufacturer drawing. The 13.3 x 10.5 mm outline is consistent across sellers, but
the sensor position (about 9.3 mm from the pin edge, 3.3 mm above the lower edge as mounted, 2.65 mm off the board centre) and the
Ø3 hole (1.5 mm right of and 4.9 mm above the sensor) are estimated from listing photos (±1.5 mm), and at least two PCB styles are
sold under this name (4-pin purple or blue, 6-pin with a regulator). The model absorbs this with 0.4 mm extra pocket clearance per
side and ±1.2 mm (along the bar) by ±1.0 mm (vertical) of window slack. **Measure the board you receive before printing.** Every
value is a parameter in `BOARDS` and `CENTER` in `build_tof_mount.py`.

Electrical notes: the 4-pin versions usually have **no regulator**, so power VIN from the XIAO **3V3** pin (VL53L0X maximum 3.5 V,
never 5 V). Some have no I²C pull-ups: add 4.7 kΩ from SDA and SCL to 3V3 if the bus is flaky. 6-pin versions carry an LDO.

| Board pin | XIAO ESP32S3 (Sense) |
|---|---|
| VIN | 3V3 |
| GND | GND |
| SDA | D4 |
| SCL | D5 |
| XSHUT, GPIO1 (if present) | optional, any free GPIO |

Default I²C address 0x29. Solder wires directly to the pads (pre-tin, lay the wire flat); do not fit the header: the back lip leaves
only 0.24 mm to the original flex cable (see Results).

## Placement: centre (default) and corner (option)

`--placement center` (default) puts the sensor on the bridge at **x = 0, z = 3.7**, aimed straight ahead (front-wall yaw -0.1°). The
window is symmetric on the front face. `--placement corner` keeps the earlier right-hand corner placement (x = +70.6, wall yaw 15°).

What the bridge looks like at x = 0 (measured on the v0.4 meshes, mm):

| Item | Value |
|---|---|
| Front wall | flat, inner face y = -53.54, outer y = -54.70 (1.16 thick) |
| Interior height | floor top z = +0.15, cover underside z = +10.89 → **10.74** |
| Closed centre strip | only x = -4.5...+4.5 (9 mm wide); beyond it the nose-support channels open the back of the bar |
| Free depth in the channel zone | y = -53.54 ... -50.0 = **3.5 mm** |
| Original flex cable | thin strip across the bridge at y = -50.2, z = 1.8-2.7 (ids 465, 739, 761, 762) |

Why it fits without a bulge or tilt:

- **Landscape, standing, pins on the left.** 13.3 mm runs along the bar (x = -9.3...+4.0). The board is 10.5 mm tall in a 10.74 mm
  interior. Its left 5 mm lies in the left nose channel zone, where the 3.5 mm depth is enough for
  0.25 front gap + 2.0 stack + 0.2 clearance + 0.7 back lip = 3.15 mm (lip face at y = -50.39).
- **Vertical slack comes from two hidden reliefs.** A 0.15 mm slot in the floor and a 0.25 mm relief on the cover underside give a
  pocket 11.14 mm tall for the 10.5 mm board (about 0.6 mm total slack). Floor under the board stays 1.00 mm, roof over it 1.06 mm,
  and the front wall is untouched (1.16 mm). The outer skin is unchanged except for the window.
- **Rejected alternatives (numbers):**
  - Portrait: needs 13.3 mm of height in a 10.74 mm interior.
  - Board lying flat with a 90° view through a slot: the module has no side-looking optics, so it needs a 45° mirror (extra part,
    extra crosstalk and alignment risk) and a 13.3 x 10.5 mm footprint in the 3.5 mm-deep channel zone.
  - Tilting about a horizontal axis only increases the height needed.
  - An outward bulge of up to 3 mm is not needed: the stack fits the existing depth.
- **If the real board is 0.7 mm taller than listed (11.2 mm) it does not fit** without enlarging the reliefs, which would take the
  floor and roof below 1.0 mm. That is the main risk of the centre placement.

Wire route to the camera/XIAO corner (`check_wire_route.py`): from the left end of the board (x = -9.3) the wires run behind the
front wall at y about -48...-46, z about 6-6.5, to x = -60, then drop to y about -53, z about 3.5 at the camera corner. The free
radius to the nearest housing surface or compact part is ≥ 1.9 mm at every station from x = -9 to -76 (4.1-4.9 mm along the bar),
so a 4-wire AWG30 bundle passes. The run is about 70 mm, against about 135 mm from the corner position.

## Results (`tof_report.json`, centre build; corner builds in `variant_*`)

| Check | Result |
|---|---|
| Window | 8.2 x 5.8 mm rounded slot (r 1.0) centred at x = 0, z = 3.7 (z 0.8-6.6). 25° FoV at 1.41 mm from sensor top to outer face, 0.3 mm margin, ±1.2 / ±1.0 mm position slack. Window ray and FoV-cone ray test (lower shell + cover) are clear. Nothing exists in front of the front wall (original parts start at y = -53.1), so nose pads and face are not in the cone. |
| Wall | Front wall 1.16 mm at the window. Floor under the board 1.00 mm, roof over it 1.06 mm. Cradle lip 0.7 mm is an internal part, not shell. The original chamfers leave 0.95 mm (5th percentile) around the mount. |
| Clearances | Board to shell and cradle 0.15 mm minimum (front gap 0.25 to the cradle front face). Board to cover underside: board top z 10.9, relieved roof at 11.14. Board points inside the new shell: 0. |
| Original parts | No surface point of any compact original part is inside the mount. Nearest is the flex cable id 465, 0.24 mm from the back lip. The large sheet-like frame surfaces (ids 1, 7, 16, 21, 39, 98, 99, 100, 141, 182, 232, 322) lie 0.4-1.2 mm inside the v0.4 inner wall and are legacy skins, not solid parts; they are ignored as in earlier rounds. |
| Keep-outs | 55.9 mm to the XIAO envelope and 76.4 mm to the LiPo envelope; zero overlap with either. |
| Output meshes | `housing_lower_tof.stl` is watertight, +61 mm³ (about 0.08 g PETG, net of the floor slot). `housing_upper_tof.stl` has the roof relief. The cradle lies entirely behind the outer skin (100%). |

Corner build (for comparison): wall yaw 15.0°, window 8.2 x 5.8 mm, board min distance 0.28 mm, nearest original part 0.43 mm,
battery gap 16.9 mm, all checks clear. Pololu corner build: window 6.6 x 4.6 mm, nearest original part 0.57 mm.

## Unit assumption

**1 source unit = 1 mm.** Evidence: shell volume 36,490 su³ matches the 36.49 cm³ in the BOM; hinge-to-hinge width is about 145 mm; the
camera bore is Ø10 around a roughly 9 x 9 camera part; the board-like part behind the camera (id 76, 18.5 x 21.2) matches a XIAO.
This is still unverified physically.

## Files

| File | What it is |
|---|---|
| `build_tof_mount.py` | Parametric build and checks (trimesh + manifold3d). `--board`, `--placement`, `--out`, `--reference` |
| `render_tof.py` | Blender 5.3 scene and renders |
| `check_wire_route.py` | Free cross-section along the bar for the I²C wires |
| `housing_lower_tof.stl` | **Print this** (lower shell with window, cradle and floor slot) |
| `housing_upper_tof.stl` | **Print this** (cover with the hidden roof relief) |
| `QuietFrame_v0.5_tof.blend` | Editable Blender scene |
| `renders/` | `01_front_full`, `02_front_tof_window_closeup`, `03_cover_lifted_cradle`, `04_section_sensor_pocket`, `05_section_wide_with_battery` |
| [`assets/renders/v0.5/`](../../assets/renders/v0.5/) | As-printed renders of all three placements in grey PLA, from [design/print-renders](../print-renders/README.md) (renders, not photographs; v0.5 has not been fabricated) |
| `tof_report.json` | All check results |
| `variant_gy530_corner/`, `variant_pololu_3692/` | Lower shell (`housing_lower_tof.stl`) and report for the corner placements |

Board/keep-out envelopes (`ref_*.stl`) and section meshes are written by the build script but not committed.

Regenerate: `python design/v0.5-tof/build_tof_mount.py --reference reference_assembly.npz` (the reference file is optional and is
dumped from the original assembly), then `blender --background --factory-startup --python design/v0.5-tof/render_tof.py`.

## Print notes

- PETG, 0.4 mm nozzle, **3 perimeters**. Print the lower shell open side up; the cradle walls are vertical and need no supports.
- Drop the board in from above, sensor toward the window, **before** closing the cover. The back lip and side rails hold it; a drop
  of hot glue or a Kapton tab stops it rattling. The left 4 mm of the lip is open for the wires.
- Print a short test piece first (bridge section only) and check that the real board slides in with the cover closed.
- Optional IR cover window: `cover_recess=True`. ST requires crosstalk calibration behind any cover glass.

## Open risks

- Board dimensions and sensor position are unverified (see the confidence note). Vertical slack is only about 0.6 mm.
- Units and the fit are unverified until a physical print.
- The XIAO ESP32S3 Sense stack has not been placed; the bounding box of original part 76 pokes through the v0.4 shell.
- The 70 mm I²C run should use twisted wires and 400 kHz or lower.
- Never tested on a real board. Remove the protective liner on the sensor before use.
