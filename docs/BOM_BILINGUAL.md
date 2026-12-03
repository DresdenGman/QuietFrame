# Bill of Materials

> Status: Draft v0.1, 2026-09-25; reference-configuration pricing added 2026-11-05 (see [BOM_PRICING.md](BOM_PRICING.md)).
> Prices are the author's historical measurements or estimates, **not** supplier quotes; the cost of the v0.4 enclosure alone has not been separately accounted.
> Excludes phone/computer, cloud services, tools, and labor.

## Known total cost (honest scope)

| Version | Hardware cost | Scope |
|---|---|---|
| Early China prototype | < US$20 per unit | Measured by the author at the time; a specific historical context |
| Current US estimate | < US$35 per unit | Item-by-item pricing of the 2026-11-05 reference configuration: $32.29 (parts only, excluding shipping and tax; conditions in BOM_PRICING.md). Part numbers for the early deployed batches were never recorded |

## Parts list

### A. Core electronics

| # | Component | Spec notes | Qty | Ref. price | Status |
|---|---|---|---|---|---|
| A1 | Camera module | In the reference configuration, selected together with A2 (integrated board) | 1 | $13.99 (combined with A2) | Reference configuration set (priced 2026-11-05) |
| A2 | Main board (MCU) | Seeed XIAO ESP32S3 Sense (ESP32-S3 + OV2640 + microphone + LiPo charging, 21×17.8mm) | 1 | (incl. A1) $13.99 | Reference configuration set; fit with the enclosure not yet test-fitted |
| A3 | Battery | Adafruit LiPo 3.7V 400mAh (PID 3898) | 1 | $6.95 | Reference configuration set; thickness fit not yet test-fitted |
| A4 | Speaker / audio out | MAX98357A I2S amplifier ($5.95) + thin speaker ($1.50); bone-conduction alternative transducer $8.95 (would push the total over $35) | 1 set | $7.45 | Reference configuration set |
| A5 | Cables / flex | JST-PH cable set (Adafruit PID 1131 + 3814) | as needed | $2.70 | Reference configuration set |

### B. Structural parts

| # | Component | Spec notes | Qty | Ref. price | Status |
|---|---|---|---|---|---|
| B1 | Lower shell | v0.4 `housing_lower.stl`, 3D printed | 1 | $0.50 combined with B2 (self-print material, 30g basis) | Digital model published; not yet verified on a physical print |
| B2 | Upper cover | v0.4 `housing_upper.stl`, 3D printed | 1 | (incl. in B1) | Digital model published; not yet verified on a physical print |
| B3 | Nose support | Uses the original assembly geometry; comfort needs testing | 1 | $0.70 apportioned together with B4 | Awaiting physical testing |
| B4 | Fasteners / clips | Chosen to match the actual printed parts | as needed | (incl. in B3) | To be decided |

### C. Required items not counted in the "hardware cost"

| Item | Notes |
|---|---|
| Phone / computer | Runs the demo software, inference, or debugging; cost not counted |
| 3D printing (own printer or a print service) | Allowance for failed prints should be counted in the real cost |
| Basic tools | Screwdriver, tweezers, multimeter, etc. |

## To do (turning this list into a verifiable BOM)

- [x] Pin down the exact models for A1–A4 and record supplier and date — done for the reference configuration (2026-11-05, see BOM_PRICING.md); the part numbers of the early batches already handed out were never recorded and cannot be traced back
- [x] Enclosure print cost — priced from measured STL volume plus a 30g allowance (self-print material $0.50; a print service runs about $10–25, counted separately)
- [x] Replace the "to be verified" entries in this table with dated actual prices — done for the reference configuration; fit testing still awaits physical parts
