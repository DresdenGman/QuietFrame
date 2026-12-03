# Electronics and wiring

## Overview

QuietFrame uses no custom PCB; the hardware is assembled from off-the-shelf modules.

**Scope note:** This page documents the current reference build (parts selected and priced on 2026-11-05). The exact part numbers used in the earliest deployed units were not recorded, so this document is the reference configuration rather than a retroactive record of those units. Physical fit of these parts inside the v0.4 enclosure has not yet been verified.

- Full bill of materials: [BOM_BILINGUAL.md](BOM_BILINGUAL.md)
- Priced reference configuration: [BOM_PRICING.md](BOM_PRICING.md)
- Enclosure files: [`design/`](../design/)
- Assembly guide: [ASSEMBLY_CARD.md](ASSEMBLY_CARD.md)

## Modules

| Role | Part | Key specifications |
|---|---|---|
| Main board & camera | Seeed Studio XIAO ESP32S3 Sense (SKU 113991115) | ESP32-S3 MCU, OV2640 camera on Sense daughterboard, onboard microphone, Wi-Fi/BLE, onboard LiPo charger (21 x 17.8 mm) |
| Battery | Adafruit LiPo 3.7 V 400 mAh (PID 3898) | Single-cell 3.7 V LiPo |
| Audio amplifier | Adafruit MAX98357A I2S amplifier breakout (PID 3006) | I2S digital audio input |
| Speaker | SparkFun Thin Speaker (COM-15350) | 8 ohm, 0.5 W |
| Cables & leads | Adafruit JST-PH lead sets (PID 1131, PID 3814) | Inter-module wiring |
| Distance sensor (optional `v0.5-tof` only) | Generic GY-530 (VL53L0X) | I2C at 400 kHz, default address `0x29`, 2.6-3.5 V supply; corner alternative: Pololu #3692 (VL53L4CD) |

## Power

- The Adafruit 3.7 V 400 mAh LiPo battery (PID 3898) connects to the battery input of the Seeed Studio XIAO ESP32S3 Sense.
- Battery charging is handled by the main board's onboard LiPo charging circuit.
- Everyday endurance reported by the creator is about 3 hours 15 minutes per charge (anecdotal, not a protocol measurement).
- On the optional `v0.5-tof` revision, power the GY-530 module from the XIAO `3V3` pin only (2.6-3.5 V supply range; never 5 V).

## Wiring

Module-level connections for the base reference build:

| From | To | Connection / notes |
|---|---|---|
| OV2640 camera (Sense daughterboard) | XIAO ESP32S3 Sense | Camera flex cable to Sense daughterboard |
| XIAO ESP32S3 Sense | MAX98357A I2S amplifier (PID 3006) | I2S digital audio and power; exact I2S GPIO assignment is defined in firmware and is not documented here |
| MAX98357A I2S amplifier (PID 3006) | SparkFun thin speaker, 8 ohm, 0.5 W (COM-15350) | Speaker output leads |
| Adafruit LiPo 3.7 V 400 mAh (PID 3898) | XIAO ESP32S3 Sense battery input | Battery power and onboard charging; connect last after verifying polarity |

## ToF variant wiring

The `v0.5-tof` prototype revision adds a forward time-of-flight distance sensor at the centre of the bridge (deployed units do not have this sensor). Full enclosure geometry and routing notes are in [`design/v0.5-tof/README.md`](../design/v0.5-tof/README.md).

- **Primary module:** generic GY-530 (VL53L0X), I2C at 400 kHz, default address `0x29`, supply range 2.6-3.5 V.
- **Corner-placement alternative:** Pololu #3692 carrier with a VL53L4CD.

| GY-530 (VL53L0X) pin | XIAO ESP32S3 Sense | Notes |
|---|---|---|
| `VIN` | `3V3` | 2.6-3.5 V supply; never connect to `5V` |
| `GND` | `GND` | Common ground |
| `SDA` | `D4` | I2C data (400 kHz, default address `0x29`) |
| `SCL` | `D5` | I2C clock (400 kHz) |
| `XSHUT`, `GPIO1` (if present) | Any free GPIO | Optional |

- The 4-pin GY-530 version usually has no voltage regulator and may omit I2C pull-up resistors. If the I2C bus is unstable, add 4.7 kohm pull-up resistors from `SDA` and `SCL` to `3V3`. (6-pin versions include an LDO regulator.)
- Solder wires directly to the module pads; do not fit a pin header.

## Assembly wiring order

Follow the sequence in [ASSEMBLY_CARD.md](ASSEMBLY_CARD.md):

1. Mount the camera module and main board in the lower housing first.
2. Place the battery in position **without** connecting it; check battery voltage and polarity markings with a multimeter.
3. Connect wiring in order:
   1. Camera flex cable
   2. Audio output (amplifier and speaker)
   3. Battery **last**
4. Verify each connection is seated, run power-on checks before wearing, and route cables cleanly before closing the upper cover so no wire is pinched.

## Safety notes

- **Battery polarity:** Always check polarity before connecting the LiPo battery, and connect the battery last. A reversed battery can damage the board.
- **Sensor voltage limit:** Do not power a 4-pin GY-530 (VL53L0X) from 5 V; its maximum supply voltage is 3.5 V. Use the XIAO `3V3` pin.
- **Workshop safety:** Take care with soldering irons and utility knives during assembly; minors should work with adult supervision.
- **Prototype status:** This hardware is a research prototype, not a medical device. It must not replace a white cane, guide dog, orientation-and-mobility training, personal judgment, or traffic rules.
