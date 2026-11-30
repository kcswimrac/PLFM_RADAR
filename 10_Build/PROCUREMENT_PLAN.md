# AERIS-10N First-Article Build: BOM and Procurement Plan

Status: draft for first article, 2026-11-30. All prices are planning estimates (see "Pricing basis"). Get real quotes before committing money.

## 1. Scope decision

| Item | Decision | Reason |
|---|---|---|
| Variant | **AERIS-10N (Nexus)**: 8x16 patch array, 16x ADTR1107 internal PA | Upstream has not proven the RF chain on hardware yet. 10E adds about $10k of GaN PAs, a machined waveguide array and a 160 W thermal problem, and none of that tests anything new until the 10N chain works. |
| PA boards (10E) | **Do not order** | They're excluded from phase 1. The BOM is kept in the CSV for later. |
| Main board assembly qty | **1** (fab 5 bare) | About $3.9k of consigned silicon per board. Assemble a second only after the first passes gate G3. |
| Synth board assembly qty | **1** (fab 5 bare) | It's the first RF gate and can be bench-tested on its own. |
| Power board assembly qty | **2** | It's cheap. A spare means a dead regulator can't stall bring-up or take out the main board. |
| Patch antenna | **Fab only** (min qty) | The 16 SMAs are hand-soldered THT. No assembly order needed. |

## 2. Blocking BOM errata (fixed in `pcbway_upload/*/BOM_*_corrected.xlsx`)

The upstream BOM files are untouched. `build_bom.py` applies the fixes and lists them in `bom_check_report.txt`.

| # | Board | Problem | Action |
|---|---|---|---|
| E1 | Main | USB connectors X2 and X53 are listed as `10118192-0002LF`, which is a **micro**-USB part. The footprint is **mini**-USB-B `32005-201`, taken from the .brd: 5 pads at 0.8 mm pitch, 4 SMD shell tabs at y = ±4.45 mm, 2 NPTH posts Ø0.9 mm 4.4 mm apart. | Corrected BOM names Hirose `UX60SC-MB-5ST` or a PCBWay-proposed equivalent. **Not checked against the candidate's drawing** (vendor sites are blocked from this environment), so PCBWay DFA or you must confirm fit. Also seen in the .brd: shell tabs M1–M4 aren't connected to any net, and VBUS (pin 1) isn't connected on either port. Fine for bench work; note it for EMC and ESD. |
| E2 | PA (10E) | Shunt R10 has value "5mR" but MPN `WSL2816R1000FEH` is **100 mΩ**. | **Resolved: use 5 mΩ** (`WSL2816R0050FEA`, confirm the PN). At the firmware's 1.68 A Idq target, 100 mΩ × 50 (INA241A3) = 8.4 V, so the amplifier saturates and calibration can't work. 5 mΩ gives 0.42 V at target and 0.71 V at the 2.85 A max. The firmware formula already assumes 5 mΩ. |
| E3 | PA (10E) | 0R 0402 MPN `5113` is a Keystone test point. | Replaced with `RC0402JR-070RL`. |
| E4 | Antenna | SMA qty is 11, but the refdes list has 16 feed connectors. | Order 16. |
| E5 | Main | The 0.1 µF 0201 lines have qty/refdes mismatches and a duplicate C352. | Corrected BOM uses refdes counts (73 + 7). |
| E6 | Power | Two value/MPN mismatches: 23.4k vs 23.7k, and 32.2k vs 32.4k. | Accept the MPN. Under 1.3% shift on the TPS562208 output. |
| E7 | Synth | 100 MHz OCXO is `-3HC` in the BOM and `-3FC` in the Power Mgmt sheet. | Confirm the stability grade with the AD9523 phase-noise budget before ordering. |
| E8 | Docs | The Power Mgmt V6 sheet still lists FT601 on the main board. The BOM and the 50T build use FT2232H. | Documentation only. See risk R3. |

### Firmware and hardware findings from the E2 investigation (not BOM lines)

| # | Where | Finding | Impact | Fix |
|---|---|---|---|---|
| F1 | `main.cpp` Idq and temp calc | All three ADS7830s run with the internal reference (`PDIRON_ADON`, REF pin has only a 0.1 µF cap in the .brd), so full scale is **2.5 V**. Firmware scales by **3.3/255**. | Every Idq and temperature reading is **32% high**. Idq calibration settles at about 1.27 A real instead of 1.68 A (safe direction). TMP37 temps read high, so fans come on early (safe direction). | **Fixed**: `pa_bias.h` helpers used at every site. Also fixed **F1b**: the GUI status path stored raw ADC codes as temperatures. |
| F2 | `main.cpp` Idq calibration loop | The loop only steps the DAC down (Vg less negative, so more current) and continues while `abs(Idq − 1.68) > 0.2`. If one 4-count step overshoots past 1.88 A, it keeps raising current until DAC = 38. | **10E safety hazard**: possible full-current runaway on a GaN PA with no RF drive. Not a risk on 10N. | **Fixed** (`pa_cal_step()` in `pa_bias.h`): coarse/fine steps, back-off on overshoot, abort at 2.5 A, non-converged channels returned to pinch-off. Host-tested against gentle, steep, weak and shorted PA models. Still needs hardware validation on one PA board before running all 16. |
| F3 | `main.cpp:196` `#define PowerAmplifier 1` | It's unconditional, so on 10N (no PA boards) the calibration runs against open INA241 inputs and drives the Vg DACs to their limit. | Harmless on 10N but pollutes bring-up logs. | **Fixed**: `AERIS_PA_BOARDS_FITTED` build flag, default 0 (10N). Build 10E with `-DAERIS_PA_BOARDS_FITTED=1`. |
| F4 | ADS7830 COM pin (pad 11) on U10, U88, U89 | COM has only a 0.1 µF cap to GND, no DC path. In single-ended mode the inputs are measured against COM. | Possible offset or drift on all 24 channels. | Bench check at G3: measure COM DC voltage. If it isn't about 0 V, bodge it to GND (on U10 and U88 it's next to pad 12, which is GND). |
| F5 | README | README says U88 = 0x48, U89 = 0x4A and U10 = thermistors. The copper says U10 = PA ADC at 0x48, U88 = PA ADC at 0x4A, U89 = temperature at 0x49. | Firmware addresses **match the hardware**; only the docs are wrong. | Docs fix only |

## 3. Sourcing strategy

- **PCBWay turnkey:** all passives, regulators, logic, STM32, FT2232H, flash, DAC5578, ADS7830, INA241, headers.
- **Consigned:** we buy these from authorized distributors only (DigiKey, Mouser, Richardson, Qorvo store) and ship them to PCBWay. They're the high-value RF and mixed-signal parts, where broker or counterfeit risk is unacceptable and where upstream already consigned. The full list is the `supply` column of `BOM_consolidated.csv`.
- **Spares:** buy +2 ADTR1107, +1 ADAR1000, +1 LTC5552 and +1 ADF4382A for rework. LGA rework at 10 GHz is realistic. Losing a week to a single part is not.

### Consigned parts, first article

| Part | Board | Qty (+spare) | Est. unit USD | Est. ext USD | Notes |
|---|---|---|---|---|---|
| ADTR1107ACCZ | Main | 16 (+2) | 145 | 2,610 | Largest line. Check stock at DigiKey before anything else. |
| ADAR1000ACCZN | Main | 4 (+1) | 191 | 955 | Distributor pricing ranges from $191 to $600. Buy at $191 if stock exists. |
| AD9484BCPZ-500 | Main | 1 | 90 | 90 | Several distributors show 0 stock. Long-lead risk. |
| XC7A50T-2FTG256I | Main | 1 | 90 | 90 | NZ listing shows a 40-week factory lead time. Buy now. |
| LTC5552 | Main | 2 (+1) | ~30 | 90 | Unverified price |
| AD8352, AD9708, AT93C46A | Main | 2/1/1 | — | ~45 | Unverified |
| M3SWA2-34DR+ | Main | 17 | ~15 | 255 | Mini-Circuits direct. Unverified. |
| EP4RKU+ | Main | 1 | ~10 | 10 | Mini-Circuits |
| 142-0731-211 SMA | Main/Synth/Ant | 37 + 11 + 16 (+6) | ~7 | 490 | |
| CJT-T-P-HH-ST-TH1 twinax | Main/Synth | 4 | ~25 | 100 | Also need **2 mating twinax cable assemblies**, which aren't in any BOM. |
| ADF4382ABCCZ | Synth | 2 (+1) | 270 | 810 | 10-week DigiKey lead time. Check the suffix (ABCCZ, not BCCZ). |
| AD9523BCPZ | Synth | 1 | ~75 | 75 | Unverified |
| CVHD-950-50, ECOC-2522-100 | Synth | 2/1 | ~40/60 | 140 | See E7 |
| MTX2-143+ | Synth | 4 | ~8 | 32 | |
| **Total consigned** | | | | **≈ $5.8k** | |

## 4. Phased procurement

Each phase has a gate. Don't release money for the next phase until the gate passes.

| Phase | Buy | Est. USD | Gate to pass |
|---|---|---|---|
| **P0 Digital** (order now) | Trenz TE0713 (XC7A200T-2FBG484C) + TE0701 carrier + FTDI UMFT601X-B; Digilent JTAG-HS3; ST-Link V3 | 700–1,100 (unverified) | **G0:** checked-in TE0713 bitstreams load; heartbeat and FT601 stream captured on host; real-data co-sim vectors replayed |
| **P1 Long-lead silicon** (order now, in parallel) | Everything in section 3 | ≈ 5,800 | Parts received, lot and date codes logged, stored dry (MSL) |
| **P2 Boards** (after quotes reviewed) | PCBWay: main (fab 5, assemble 1), synth (fab 5, assemble 1), power (fab 5, assemble 2), antenna (fab min) | 3,000–7,000 (quote-driven, high uncertainty) | **G1:** power board rails within ±3% at no load and rated load; sequencing verified on a scope |
| **P3 Integration** | RF cables (about 30 SMA–SMA, phase-matched set of 16 for the array), twinax cables, attenuators, loads, 12 V supply | 800–1,500 | **G2:** synth: AD9523 locked, both ADF4382A locked, LO measured on SA. **G3:** main: bring-up worksheet complete, TX off, ADAR1000 readback on all 4 |
| **P4 Mechanical / sensors** (defer until G3) | UM982 GPS, GY-85 IMU, BMP180, stepper + driver, slip ring, fans, 8 thermistors, enclosure | 500–1,200 | **G4:** conducted TX into dummy loads, then radiated test under the licensing plan (R1) |

**First-article total, excluding test equipment: about $11k–17k.** The PCB fab line drives most of the spread. Hybrid Rogers 10-layer at 26 × 30 cm is the cost driver, and only a real quote narrows it.

## 5. Board fab specs (input for PCBWay quotes)

Taken from the Gerbers, `4_4_Board Stack-up/Stack_Hybrid.png` and `PCBWay_Impedance_Note_RO4350B_h0p102mm.pdf`.

| Board | Size (mm) | Layers | Stackup | Finished thick (approx) | Min drill | Special |
|---|---|---|---|---|---|---|
| Main | 261.5 × 300.4 | 10 | RO4350B 0.11 / RO4450F 0.2 / FR4 + High-Tg FR4 core stack / RO4450F 0.2 / RO4350B 0.11; 1 oz all layers | about 1.9 | 0.15 mm (1,604 holes) | Controlled impedance 50 Ω SE + 100 Ω diff on outer RO4350B layers per impedance note; maskless RF areas; 1.0 mm BGA (FTG256); LGA RF parts |
| Synth | 101.0 × 102.0 | 6 | RO4350B 0.11 / RO4450F 0.6 / FR4 0.11 / RO4450F 0.6 / RO4350B 0.11; 1 oz | about 1.75 | 0.15 mm | Controlled impedance as above |
| Power | 263.6 × 300.3 | 2 | FR4 1.5 mm, **0.14 mm copper (4 oz)** both sides | about 1.8 | 0.15 mm | Heavy copper |
| Antenna | 245.8 × 155.8 | 4 | RO4350B **0.508** / RO4450F 1.2 / RO4350B 0.11; 1 oz | about 1.96 | 0.6 mm | Patch side maskless (confirm in Gerbers) |
| PA (10E) | 35.3 × 60.3 | 4 | RO4350B 0.11 / RO4450F 1.2 / RO4350B 0.11 | about 1.56 | 0.15 mm | Not ordered in phase 1 |

**Expect a CAM query on the 0.15 mm through-holes in a 1.9 mm board.** That's an aspect ratio of about 12.7:1, beyond what most standard processes allow. Don't let PCBWay enlarge vias without checking the BGA fan-out and RF via fences. Escalate that one to engineering.

Surface finish: **ENIG** (flat for 0201s, LGA and BGA; acceptable RF loss at 10 GHz for these line lengths). Immersion silver has lower loss but tarnishes during a slow bring-up.

## 6. Test equipment

| Need | Minimum | Notes |
|---|---|---|
| Spectrum analyzer | ≥ 12 GHz | You can't verify the LO or TX without it. A used HP/Agilent 8563E or 8593E class unit works. |
| Bench PSU | 2–3 ch, programmable current limit, logging | First power-up is current-limited, per the bring-up plan |
| Oscilloscope | ≥ 200 MHz, 4 ch | Sequencing, SPI and clock checks |
| RF accessories | 30–40 dB attenuators rated ≥ 2 W, 16 × 50 Ω loads, SMA torque wrench, phase-matched cables | Used for all conducted TX tests |
| VNA (optional, phase 4) | ≥ 12 GHz | Antenna S11 and element matching. Can be rented. |
| Rework | Hot air, preheater, stereo microscope, thermal camera | LGA and 0201 rework |

## 7. Risks

| ID | Risk | Mitigation |
|---|---|---|
| R1 | **Regulatory and RF safety.** EIRP is kW-class. In the US, the 3 cm amateur band ends at 10.5 GHz, so a chirp centered at 10.5 GHz crosses the band edge. | Conducted tests only until there's a written plan: licensed operator, LO retuned so the full chirp sits inside 10.0–10.5 GHz, keep-out distance, hardware TX interlock. |
| R2 | Upstream RF chain unproven on hardware (their own bring-up page). | Phased gates, spares, and readback-first bring-up |
| R3 | FT2232H (USB 2.0, ≤ about 40 MB/s) on the production board vs FT601 on dev. Doppler + CFAR streaming may not fit. | Measure the required data rate on P0 (FT601) and compare before relying on the full stream mode on the main board |
| R4 | Long-lead parts: XC7A50T (40-week factory LT), AD9484 (0 stock at several distributors), ADF4382A (10 weeks), QPA2962 (140 weeks at Avnet) | Order P1 immediately. Don't wait for PCB quotes. |
| R5 | Consigned-part handling at PCBWay (MSL, LGA moisture) | Ship in sealed MBB with HIC; ask PCBWay to bake per MSL; request X-ray of BGA and LGA joints |
| R6 | Missing items not in any BOM: twinax cable assemblies, RF interconnect cables, enclosure, sensors | Covered in P3 and P4 budgets |

## Pricing basis

- Live listings checked 2026-11-30 (distributor pages and aggregators, mixed regions): ADTR1107, ADAR1000, ADF4382A, AD9484, XC7A50T, QPA2962.
- Everything marked "unverified" is an engineering guess.
- Re-run pricing with `BOM_consolidated.csv` in a DigiKey or Mouser BOM tool before placing P1.
