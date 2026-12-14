# QuietFrame carrier board — design specification

Status: **first-pass design spec, rev A (draft).** This document is the design.
The schematic is given as exact connection tables in section 5, and the board
placement as `carrier-outline.svg`. KiCad files have **not** been drawn yet —
no usable KiCad or `kicad-cli` was available on the machine where this spec was
written, and nothing was installed to work around that. The KiCad schematic and
PCB are to be drawn from this spec, net for net, once the verification list in
section 10 has been worked through. **Do not order boards from this revision.**

> **Spec freeze (December 2026).** No new board features or sections until the
> existing spec is drawn in KiCad and verified. Corrections are allowed. See the
> [roadmap](../../docs/ROADMAP.md#paused-and-frozen-december-2026).

All module facts (part numbers, prices, wiring) are taken from
`docs/ELECTRONICS.md`, `docs/BOM_BILINGUAL.md`, `docs/BOM_PRICING.md` and
`design/v0.5-tof/README.md`. Anything not in those documents is marked
**PROPOSED** or **ESTIMATE** where it appears.

---

## 1. What this board is

A single small printed circuit board — a **carrier / interconnect board** —
that sits in one temple arm of the glasses and replaces the hand-soldered
point-to-point wiring of the current reference build with fixed connectors and
copper traces.

It carries, unchanged, the three modules the project already uses:

| Module | Part | Source |
|---|---|---|
| Main board (MCU, camera, microphone, LiPo charger) | Seeed Studio XIAO ESP32S3 Sense, SKU 113991115, 21 x 17.8 mm | `docs/BOM_PRICING.md` |
| Audio amplifier breakout | Adafruit MAX98357A I2S amplifier, PID 3006 | `docs/BOM_PRICING.md` |
| Battery | Adafruit LiPo 3.7 V 400 mAh, PID 3898, JST-PH plug fitted | `docs/BOM_PRICING.md` |

and provides the carrier-side connection point for the optional distance
sensor of the `v0.5-tof` revision:

| Module | Part | Source |
|---|---|---|
| Distance sensor (optional, `v0.5-tof` only) | Generic GY-530 (VL53L0X), 13.3 x 10.5 mm, I2C 400 kHz, address `0x29`, supply 2.6-3.5 V | `design/v0.5-tof/README.md` |
| Speaker | SparkFun Thin Speaker, 8 ohm, 0.5 W, COM-15350 | `docs/BOM_PRICING.md` |

What the carrier adds that loose wiring cannot do reliably:

1. A proper **JST-PH battery connector**, so the battery plugs in instead of
   being soldered, and can be swapped without an iron.
2. A **2-pin speaker connector**, so the speaker can be unplugged for shell
   work (the speaker output is a differential pair — see the warning in 5.4).
3. A **header option for the GY-530 VL53L0X**, with the **4.7 kohm I2C pull-up
   resistors fitted on the carrier**, so the bus no longer depends on whether
   the particular sensor module happens to carry its own pull-ups
   (`design/v0.5-tof/README.md` notes the 4-pin modules usually do not).
4. A **physical power switch** footprint in the battery lead, so the unit can
   be switched off without unplugging the battery.
5. **Test points** for 3V3, GND and battery voltage, so a build can be checked
   with a multimeter before the shell is closed.

## 2. What this board is not

- **Not a main board.** It holds no microcontroller, no camera, no radio and
  no sensor of its own. The XIAO ESP32S3 Sense stays the main board, exactly
  as in `docs/ELECTRONICS.md`; the camera flex cable and the microphone stay
  internal to the XIAO Sense stack and never touch this carrier.
- **Not a charger.** Battery charging stays with the XIAO's onboard LiPo
  charging circuit, as documented in `docs/ELECTRONICS.md`. The carrier only
  routes the battery to the XIAO's battery pads.
- **Not a redesign of the electronics.** Every module, voltage and signal of
  the documented reference build is kept. The only new electrical decisions
  are the I2S pin assignment (section 6, PROPOSED) and the small parts in
  section 7.
- **Not a change to the documented product.** The project documentation
  continues to describe a build from off-the-shelf modules; this carrier is
  an optional assembly aid for builders, in the same spirit as the printed
  shell: it holds the modules, it is not one of them.
- **Not verified hardware.** Nothing in this revision has been built,
  fitted in the v0.4 shell, or powered. See section 10.

## 3. Design inputs (from the repository documents)

| Fact | Value used here | Source |
|---|---|---|
| XIAO size | 21 x 17.8 mm | `docs/BOM_PRICING.md` |
| XIAO battery connection | Battery input pads on the XIAO; onboard charging; battery connected last, polarity checked first | `docs/ELECTRONICS.md` |
| I2S wiring | XIAO to MAX98357A, "I2S digital audio and power; exact I2S GPIO assignment is defined in firmware and is not documented" | `docs/ELECTRONICS.md` |
| ToF I2C | SDA -> XIAO D4, SCL -> XIAO D5, VIN -> XIAO 3V3, GND -> XIAO GND; 400 kHz; address `0x29`; never 5 V (max 3.5 V) | `docs/ELECTRONICS.md`, `design/v0.5-tof/README.md` |
| ToF pull-ups | Add 4.7 kohm from SDA and SCL to 3V3 if the bus is unstable; 4-pin GY-530 usually has none | `docs/ELECTRONICS.md` |
| ToF XSHUT / GPIO1 | Optional, "any free GPIO" | `docs/ELECTRONICS.md` |
| ToF placement | Sensor sits in the bridge cradle; wire run from the sensor to the XIAO corner is about 70 mm; twisted wires recommended at 400 kHz | `design/v0.5-tof/README.md` |
| Speaker | 8 ohm, 0.5 W, driven from the MAX98357A output leads | `docs/ELECTRONICS.md` |
| Reference prices (2026-11-05) | XIAO $13.99; battery $6.95; amp $5.95; speaker $1.50; JST-PH lead set $2.70; build total $32.29 | `docs/BOM_PRICING.md` |

## 4. Block view

```
                        +------------------ CARRIER ------------------+
                        |                                             |
  Battery (PID 3898)    |   J1 JST-PH      SW1 slide    XIAO B+ pad   |
  3.7 V 400 mAh --------+--> (+) ----+----[ switch ]---+---> (solder   |
                        |            |                   |    joint)   |
                        |            +---- TP1 VBAT_RAW  |             |
                        |   J1 (-) ----------------------+---> XIAO B- |
                        |                                |    pad, GND |
                        |                                             |
                        |   XIAO 3V3 pin --+-- TP2                    |
                        |                  +--> U2 (MAX98357A) VIN    |
                        |                  +--> J3 pin 1 (ToF VIN)    |
                        |                  +--> R1, R2 pull-up tops   |
                        |                                             |
                        |   XIAO D4 --+--> J3 SDA      R1 4.7k to 3V3 |
                        |   XIAO D5 --+--> J3 SCL      R2 4.7k to 3V3 |
                        |   XIAO D0 ------> J3 XSHUT   (PROPOSED)     |
                        |   XIAO D1 ------> J3 GPIO1   (PROPOSED)     |
                        |                                             |
                        |   XIAO D8 ------> U2 BCLK    (PROPOSED)     |
                        |   XIAO D9 ------> U2 LRCLK   (PROPOSED)     |
                        |   XIAO D10 -----> U2 DIN     (PROPOSED)     |
                        |                                             |
                        |   U2 SPK+ ------> J2 pin 1                  |
                        |   U2 SPK- ------> J2 pin 2 --> Speaker      |
                        |                                             |
                        |   GND plane: XIAO GND, U2 GND, J1 (-),      |
                        |   J3 GND, XIAO B-, TP3                      |
                        +---------------------------------------------+
```

The XIAO overhangs the carrier edge with its USB-C end (section 8), so the
USB-C connector stays reachable for charging and firmware with the carrier
fitted.

## 5. Schematic (textual — this is the schematic for rev A)

### 5.1 Parts placed on the carrier

| Ref | Part | Footprint / mounting |
|---|---|---|
| U1 | Seeed Studio XIAO ESP32S3 Sense (SKU 113991115), module, not soldered by the fab | Castellated-edge footprint, 14 edge pads (7 per long side) plus 2 battery pads on the underside; soldered by hand, or socketed on two 7-pin 2.54 mm headers (section 9) |
| U2 | Adafruit MAX98357A I2S amplifier breakout (PID 3006), module | 7-pin single row, 2.54 mm pitch; soldered header pins or direct-solder pads (verify pitch and size, section 10) |
| J1 | Battery connector, JST-PH 2-pin | JST B2B-PH-K-S (top entry) footprint |
| J2 | Speaker connector, JST-PH 2-pin | JST B2B-PH-K-S (top entry) footprint, offset keying from J1 by placement and silkscreen |
| J3 | ToF sensor header, 1 x 6, 2.54 mm pitch | Through-hole header footprint; positions 5 and 6 (XSHUT, GPIO1) may be left unpopulated for the 4-pin GY-530 |
| SW1 | Slide switch, SPST (or SPDT with one throw unused) | SMD slide switch footprint, e.g. C&K JS102011SAQN class (verify footprint, section 10) |
| R1, R2 | 4.7 kohm resistors, I2C pull-ups | 0603 chip |
| JMP1 | Solder jumper, 2 pads, amplifier SD select | Default: bridged to 3V3 |
| JMP2 | Solder jumper, 3 pads, amplifier GAIN select | Default: centre pad open (GAIN floating) |
| TP1..TP4 | Test points | 1.0 mm plated pads, labelled on silkscreen |

### 5.2 U1 — XIAO ESP32S3 Sense connections

Edge-pad numbering below follows the XIAO silkscreen labels (D0..D10, 5V,
3V3, GND). The D-number to GPIO-number mapping is from Seeed's published
pinout for this board and is listed in section 6 for firmware use; the
carrier itself is drawn and labelled with the silkscreen D-numbers only.

| XIAO pad | Net on carrier | Connects to |
|---|---|---|
| B+ (underside pad) | VBAT | SW1 output; TP4 |
| B- (underside pad) | GND | Ground plane; J1 pin 2 |
| GND (edge pad) | GND | Ground plane |
| 3V3 | +3V3 | U2 VIN; J3 pin 1; R1 top; R2 top; TP2; JMP1 |
| 5V | (USB_5V) | Test pad TP5 only — not used by the carrier; present when USB is plugged in |
| D0 | TOF_XSHUT | J3 pin 5 — PROPOSED, optional |
| D1 | TOF_INT | J3 pin 6 — PROPOSED, optional |
| D2 | — | Not connected on the carrier (left free) |
| D3 | — | Not connected on the carrier (left free) |
| D4 | I2C_SDA | J3 pin 3; R1 bottom |
| D5 | I2C_SCL | J3 pin 4; R2 bottom |
| D6 | — | Not connected (keep free for the serial console) |
| D7 | — | Not connected (keep free for the serial console) |
| D8 | I2S_BCLK | U2 BCLK — PROPOSED |
| D9 | I2S_LRCLK | U2 LRCLK — PROPOSED |
| D10 | I2S_DIN | U2 DIN — PROPOSED |

The camera flex connector and the microphone are on the XIAO Sense
daughterboard and connect to nothing on this carrier.

### 5.3 U2 — MAX98357A breakout connections

Pin names are the breakout's silkscreen names (Adafruit PID 3006).

| U2 pin | Net on carrier | Connects to | Notes |
|---|---|---|---|
| VIN | +3V3 | XIAO 3V3 pad; TP2 | The breakout accepts 2.5-5.5 V; it is powered from 3V3 so the amplifier works on battery alone. Running it from 5 V is not possible on battery, because the XIAO 5V pad is only live when USB is connected. Output power at 3.3 V into 8 ohm is below the speaker's 0.5 W rating; adequate for spoken prompts, and it cannot overdrive the speaker. |
| GND | GND | Ground plane | |
| DIN | I2S_DIN | XIAO D10 | PROPOSED assignment, section 6 |
| BCLK | I2S_BCLK | XIAO D8 | PROPOSED assignment, section 6 |
| LRCLK | I2S_LRCLK | XIAO D9 | PROPOSED assignment, section 6 |
| SD | AMP_SD | JMP1: bridge to +3V3 (default, amplifier on) or to GND (shutdown) | Mode/shutdown pin of the MAX98357A |
| GAIN | AMP_GAIN | JMP2: leave floating (default), or bridge to GND or VIN to fix the gain per the MAX98357A datasheet table | Do not tie to a GPIO; it is a strap pin, sampled at start-up |
| Speaker + (output pad) | SPK+ | J2 pin 1 | Differential output, see 5.4 |
| Speaker - (output pad) | SPK- | J2 pin 2 | Differential output, see 5.4 |

### 5.4 Speaker connector J2 — warning

The MAX98357A is a bridge-tied-load (class D) output. **Neither speaker lead
is ground, and neither may be connected to ground or to any other net.** J2
carries exactly the two differential leads and nothing else. Silkscreen both
pins ("SPK+" / "SPK-") and mark the connector "speaker only — not ground".

### 5.5 J1 — battery connector

| J1 pin | Net | Connects to |
|---|---|---|
| 1 (+) | VBAT_RAW | SW1 input; TP1 |
| 2 (-) | GND | Ground plane; XIAO B- pad |

Polarity: pin 1 is battery positive for the JST-PH plug fitted to Adafruit
PID 3898. **Verify against the physical battery before layout** (section 10):
a reversed JST footprint is the single most damaging error this board can
contain, and `docs/ELECTRONICS.md` already warns that a reversed battery can
damage the main board.

### 5.6 J3 — ToF sensor header

The GY-530 stays where `design/v0.5-tof/README.md` puts it — in the bridge
cradle — and reaches this header over the documented ~70 mm wire run. The
header is the carrier-side end of that run. Fit a header on the carrier and
solder the run wires to it, or solder the wires directly into the J3 holes;
do not fit a header on the sensor module itself (per the v0.5-tof notes).

| J3 pin | Net | Connects to | Notes |
|---|---|---|---|
| 1 | +3V3 | XIAO 3V3 | Sensor VIN. 2.6-3.5 V only — there is no 5 V anywhere near this header by design |
| 2 | GND | Ground plane | Sensor GND |
| 3 | I2C_SDA | XIAO D4; R1 | Sensor SDA |
| 4 | I2C_SCL | XIAO D5; R2 | Sensor SCL |
| 5 | TOF_XSHUT | XIAO D0 | Optional; only on 6-pin GY-530 variants. PROPOSED pin |
| 6 | TOF_INT | XIAO D1 | Optional GPIO1 interrupt line; only on 6-pin variants. PROPOSED pin |

### 5.7 Switch, pull-ups, jumpers, test points

| Ref | Between | Purpose |
|---|---|---|
| SW1 | VBAT_RAW -> VBAT | Physical on/off for battery power. Note: with SW1 off, the XIAO still runs and charges nothing when USB is plugged in — USB powers the XIAO directly, and the battery is disconnected, so it will not charge. Silkscreen this next to the switch. |
| R1 | +3V3 -> I2C_SDA | 4.7 kohm pull-up, fitted on the carrier (see 5.8) |
| R2 | +3V3 -> I2C_SCL | 4.7 kohm pull-up, fitted on the carrier |
| JMP1 | AMP_SD -> +3V3 / GND | Default bridge to +3V3 (amplifier enabled) |
| JMP2 | AMP_GAIN -> float / GND / VIN | Default open (floating) |
| TP1 | VBAT_RAW | Battery voltage at the connector, either side of nothing — measures the pack itself |
| TP2 | +3V3 | Regulated rail from the XIAO |
| TP3 | GND | Meter reference |
| TP4 | VBAT | Battery voltage after the switch, i.e. what the XIAO battery pads see |
| TP5 | USB_5V | Optional pad; shows USB presence. May be omitted at layout if space is tight |

### 5.8 Pull-up note

R1 and R2 are fitted on the carrier as standard. If a 6-pin GY-530 variant
with its own pull-ups is used, the two sets end up in parallel (about
2.35 kohm equivalent if both are 4.7 kohm), which is still a sane value for a
400 kHz bus on a ~70 mm run. If a build shows an unstable bus, the documented
remedies still apply: twisted pairs for SDA/SCL over the run and 400 kHz or
lower (`design/v0.5-tof/README.md`).

## 6. Pin assignments — documented vs PROPOSED

The repository documents exactly one signal assignment for the XIAO:
**I2C on D4 (SDA) and D5 (SCL)**, from `docs/ELECTRONICS.md` and
`design/v0.5-tof/README.md`. The I2S assignment is explicitly *not*
documented ("defined in firmware and is not documented here"). The
assignment below is therefore a **proposal**, chosen from the free edge pins
on Seeed's published XIAO ESP32S3 Sense pinout, and it takes effect only
when the firmware is written or changed to match. Nothing may be ordered
until each row has been checked against the physical board (section 10).

D-number to GPIO mapping (from Seeed's published pinout for the XIAO
ESP32S3; the Sense variant routes its camera and microphone on internal
pins of the daughterboard, leaving the edge pins below free for the user):

| XIAO label | GPIO | Carrier use | Status |
|---|---|---|---|
| D0 | GPIO1 | TOF_XSHUT (J3 pin 5) | PROPOSED (optional line) |
| D1 | GPIO2 | TOF_INT (J3 pin 6) | PROPOSED (optional line) |
| D2 | GPIO3 | — (left free) | Not used. GPIO3 is a strapping pin on the ESP32-S3; keeping it off the carrier avoids any boot-mode interaction |
| D3 | GPIO4 | — (left free) | Spare |
| D4 | GPIO5 | I2C_SDA | **Documented** |
| D5 | GPIO6 | I2C_SCL | **Documented** |
| D6 | GPIO43 | — (left free) | UART TX of the USB serial console; kept free for debugging |
| D7 | GPIO44 | — (left free) | UART RX of the USB serial console; kept free for debugging |
| D8 | GPIO7 | I2S_BCLK | PROPOSED |
| D9 | GPIO8 | I2S_LRCLK | PROPOSED |
| D10 | GPIO9 | I2S_DIN | PROPOSED |

Why D8/D9/D10 for I2S: they are three adjacent, ordinary GPIOs on the same
edge of the board as D4/D5, so the I2C and I2S runs leave the XIAO in one
direction and do not cross the board; none of them is a strapping pin
(ESP32-S3 strapping pins are GPIO0, GPIO3, GPIO45, GPIO46); none of them is
used by the Sense camera or microphone, which do not occupy edge pins; and
the ESP32-S3 can route its I2S peripheral to arbitrary GPIOs through the
GPIO matrix, so no peripheral-specific pin is required. The MAX98357A needs
exactly three lines (BCLK, LRCLK, DIN) and produces its own output stage
clocking, so no MCLK line is routed.

If the existing firmware already uses a different I2S assignment, the
firmware wins: change this table and the U1/U2 connections in 5.2/5.3 to
match it before layout. The carrier follows the firmware, not the other way
round.

## 7. Carrier parts list (additions only)

The modules themselves are already priced in `docs/BOM_PRICING.md`. The
carrier adds only the parts below. Prices are **ESTIMATES** for small
quantities (1-5 boards) unless a source is named; they are not supplier
quotes.

| Ref | Part | Choice | Est. price |
|---|---|---|---|
| PCB | Carrier board, 60 x 22 mm, 2-layer, 1.0 mm | JLCPCB / PCBWay standard prototype service | ESTIMATE $1-2 per board in a 5-piece run (plus shipping) |
| J1 | Battery connector | JST B2B-PH-K-S, 2-pin, top entry, through hole | ESTIMATE $0.30 |
| J2 | Speaker connector | JST B2B-PH-K-S, 2-pin, top entry, through hole | ESTIMATE $0.30 |
| J3 | ToF header | Generic 1 x 6 pin header, 2.54 mm pitch, through hole | ESTIMATE $0.10 |
| SW1 | Slide switch | C&K JS102011SAQN (SPDT SMD slide switch) or equivalent 3-pad SMD slide switch | ESTIMATE $0.60 |
| R1, R2 | Pull-up resistors | 4.7 kohm, 0603, 5% (any standard part, e.g. RC0603JR-074K7L class) | ESTIMATE $0.02 for both |
| JMP1, JMP2 | Solder jumpers | Bare pad pairs/triples on the PCB, bridged with solder | $0 |
| TP1-TP5 | Test points | 1.0 mm plated pads on the PCB | $0 |

Estimated added parts cost: **about $2.50-3.50 per unit** on top of the
$32.29 reference build of `docs/BOM_PRICING.md`, plus the maker's share of
PCB shipping. This estimate has not been checked against a live cart.

Notes on the connector choices:

- **JST-PH for both J1 and J2** keeps to one connector family and matches
  the plug already fitted to the battery (PID 3898) and to the JST-PH lead
  sets the BOM already buys (PID 1131 + 3814, $2.70). Because J1 and J2 are
  the same connector, they are placed at opposite ends of the board and
  labelled in silkscreen; plugging the speaker into the battery connector
  (or the reverse) must be made physically awkward, not just discouraged.
- **Top entry** is chosen over side entry because the temple arm is
  height-limited above the board, not length-limited along it; verify the
  mated height (section 10) before committing.

## 8. Mechanical outline and placement

Target outline: **60.0 x 22.0 mm**, corners rounded r2.0, thickness 1.0 mm.
See `carrier-outline.svg` for the placement sketch (same scale and
coordinates as the table below).

Rationale: the XIAO is 21 mm long and 17.8 mm wide; the MAX98357A breakout
is about 19 x 18 mm (ESTIMATE from the vendor's listing — verify, section
10). Side by side along the 60 mm axis they take about 44 mm including the
gap between them, leaving one end for the battery connector and switch and
the board edges for the ToF header, speaker connector and test points. The
22 mm width is the XIAO width plus about 2 mm of carrier margin on each
side.

This is a **plausibility outline, not a fitted one.** The v0.4 shell's fit
for the existing modules is itself unverified — `docs/BOM_PRICING.md` names
board placement and battery thickness as the two open fit questions, and
`design/v0.5-tof/README.md` records that the XIAO stack has not been placed
in the v0.4 shell model and its envelope is wider than the shell bar. The
carrier will very likely need the shell's electronics bay widened, or the
carrier outline narrowed and the modules stacked, before it fits a wearable
unit. Deciding that is enclosure work and is out of scope for this spec;
what this spec guarantees is only that the carrier is no larger than the
two modules it carries plus their connectors.

Placement (origin at the board's lower-left corner, x along the 60 mm
axis, y along the 22 mm axis; all values mm, all ESTIMATES for layout
start):

| Item | x range | y range | Notes |
|---|---|---|---|
| U1 XIAO footprint | 2.0 - 23.0 | 2.1 - 19.9 | USB-C end overhangs the x = 0 board edge by about 3 mm so the port clears the carrier; edge pads face the carrier, battery pads face down onto carrier pads |
| U2 MAX98357A footprint | 27.0 - 46.0 | 2.0 - 20.0 | Header row along its y = 2.0 edge; speaker output pads toward the +x end |
| J1 battery connector | 50.0 - 58.0 | 12.0 - 20.0 | Mates with the battery plug; battery itself sits outside the carrier, in the arm, as in the current build |
| SW1 slide switch | 50.0 - 57.0 | 3.0 - 8.0 | Actuator reachable through a slot in the shell (shell change not in scope) |
| J2 speaker connector | 27.0 - 35.0 | 19.0 - 22.0 (edge) | Top edge, next to U2; opposite end of the board from J1 |
| J3 ToF header | 4.0 - 19.0 | 0.0 - 2.5 (edge) | Bottom edge, under U1; wires leave toward the bridge |
| R1, R2 | 21.0 - 26.0 | 0.5 - 4.0 | Next to J3, between the XIAO and the header |
| TP1, TP4 | 47.0 - 50.0 | 9.0 - 13.0 | Battery test points, between U2 and J1/SW1 |
| TP2, TP3, TP5 | 24.0 - 27.0 | 17.0 - 21.0 | Rail test points in the gap between U1 and U2 |

Keep-outs:

- Under U1: no components and no vias in the battery-pad area; the two
  carrier pads for B+/B- must land exactly on the XIAO's underside pads
  (positions to be measured, section 10).
- The XIAO antenna area (the end of the XIAO opposite its USB-C port, per
  Seeed's documentation) must hang over the carrier edge or sit over a
  copper-free window in both layers. **No ground pour under the antenna.**
  Which physical end carries the antenna, and its exact keep-out rectangle,
  are on the verification list.
- Around J1: keep the mating plug's latch swing clear; no tall parts within
  5 mm in front of the connector opening.

## 9. PCB fabrication assumptions

| Parameter | Value |
|---|---|
| Layers | 2 (top signals, bottom ground pour with signal jumpers where needed) |
| Thickness | 1.0 mm (choose 1.2 mm if 1.0 mm flexes too much in the arm; decide at first fit) |
| Material | FR-4, standard Tg |
| Copper | 1 oz both sides |
| Finish | HASL or ENIG — ENIG preferred under the XIAO battery pads and test points for flat, solderable pads |
| Solder mask | Any standard colour; silkscreen must carry: net names at J1/J2/J3, "SPK- is not ground", the SW1 USB-charging note, board name and revision |
| Minimum features | Nothing finer than 0.20 mm trace / 0.20 mm space and 0.35 mm finished holes is needed; well inside JLCPCB/PCBWay standard rules |
| Panel / quantity | Single boards, 5 pieces prototype run |
| Assembly | Hand assembly only. No SMD placement service is assumed; R1/R2 are 0603 for hand soldering |

Routing notes for whoever draws the PCB:

- Battery traces (VBAT_RAW, VBAT) at 0.5 mm minimum width; they carry the
  full device current plus charge current.
- Ground: one pour, both layers, stitched with vias around the XIAO and
  the amplifier; keep the pour out of the antenna keep-out.
- I2S traces: short, direct, on one layer, away from the I2C run to J3.
- I2C traces to J3: route SDA and SCL as a pair, with a ground trace or
  pour alongside; the off-board run is ~70 mm of wire (twisted pair per the
  v0.5-tof notes).

## 10. Verification list — check ALL of these before ordering boards

Nothing in this section is optional. Each item names what to check and
against what.

**XIAO pinout and pads (against the physical XIAO ESP32S3 Sense board and
Seeed's official pinout diagram):**

1. Edge pad order and labels on both long sides (D0..D10, 5V, 3V3, GND),
   counted from the USB-C end, against the footprint in 5.2. A mirrored
   footprint is the classic carrier-board failure.
2. The D-number to GPIO mapping in section 6 (in particular D4 = GPIO5,
   D5 = GPIO6, D8 = GPIO7, D9 = GPIO8, D10 = GPIO9).
3. Position, size and polarity of the underside battery pads (B+, B-)
   relative to the edge pads — the carrier pads in section 8 are placed
   from these measurements, which do not yet exist.
4. Which end of the board carries the antenna, and Seeed's recommended
   antenna keep-out dimensions.
5. Whether the XIAO will be soldered down (castellations) or socketed; if
   socketed, the added height and whether the shell still closes.

**Firmware:**

6. The I2S pins the current firmware actually uses for the MAX98357A, if
   any assignment exists. If it differs from D8/D9/D10, update section 6
   and the connections in 5.2/5.3 — the carrier follows the firmware.
7. That the firmware enables the internal I2C pull-ups or not; the carrier
   pull-ups are fitted either way, but the bus value changes (see 5.8).

**MAX98357A breakout (against the physical Adafruit PID 3006 board and its
datasheet):**

8. Breakout outline (the ~19 x 18 mm in section 8 is an estimate) and its
   pin order, pitch and pin names, including which pads are the speaker
   outputs.
9. SD and GAIN pin behaviour and the gain table, from the MAX98357A
   datasheet — JMP1/JMP2 defaults assume SD high = on and GAIN floating =
   default gain.
10. That powering the breakout from 3.3 V gives enough volume with the
    COM-15350 speaker for spoken prompts in a quiet room (bench test with
    the current hand-wired build before layout).

**Battery and connectors:**

11. JST-PH polarity of the PID 3898 battery plug against J1 pin 1 = +.
    Check with a multimeter on the real battery; do not trust the wire
    colours alone.
12. Mated height of the JST-PH connectors (top entry) against the shell's
    inside height, and the plug latch clearance at J1.
13. SW1 footprint against the chosen switch's datasheet drawing, and its
    current rating against the XIAO's charge plus operating current
    (measure the hand-wired build; the switch must be rated above it).

**ToF header:**

14. GY-530 variant actually in hand: 4-pin or 6-pin, pad order
    (VIN/GND/SDA/SCL as listed in `design/v0.5-tof/README.md`), and whether
    it carries its own pull-ups — this decides whether R1/R2 stay fitted,
    and whether J3 pins 5/6 are wired at all.
15. That a header on the carrier plus a ~70 mm wire run still meets the
    sensor placement in `design/v0.5-tof/README.md` (the sensor end keeps
    soldered wires, no header, per that document).

**Enclosure:**

16. Whether the 60 x 22 mm carrier, the two modules on it, and the battery
    fit the v0.4 shell at all — currently an open question for the modules
    alone (see section 8). Print the shell and dry-fit the modules before
    the carrier outline is frozen.

## 11. Assembly notes (for the future build guide)

1. Solder in this order: R1/R2 and the solder jumpers first, then J3, J1,
   J2, SW1, then U2's header, then U1 last (it covers the most board).
2. Bridge JMP1 to 3V3 and leave JMP2 open unless the build notes for the
   specific unit say otherwise.
3. Before fitting U1, power nothing. After U1 is fitted, connect USB only
   (no battery) and check TP2 for 3.3 V.
4. Measure the battery at TP1 (expect roughly 3.5-4.2 V for a charged
   pack), check its polarity a second time, then plug it into J1 **last**,
   with SW1 off — the same battery-last rule as `docs/ELECTRONICS.md`.
5. Switch on at SW1; check TP4 equals TP1 and TP2 is 3.3 V.
6. Run the power-on self-checks from the assembly card (boot prompt heard
   through the speaker, obstacle announcement, low-confidence behaviour)
   before closing the shell.
7. Fit the speaker plug to J2 only — if a plug can be forced into the
   wrong connector, stop and fix the labelling before handing the unit to
   anyone.

## 12. Files in this directory

| File | What it is |
|---|---|
| `DESIGN.md` | This specification, including the textual schematic (section 5) |
| `carrier-outline.svg` | Board outline and placement sketch, drawn to the coordinates in section 8 |

Still to be created, from this spec, after section 10 is worked through:
the KiCad project (`.kicad_sch`, `.kicad_pcb`), the exported Gerber set, and
a one-page build note derived from section 11.
