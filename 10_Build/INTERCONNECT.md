# AERIS-10N Interconnect and Cable List

Every connector below was traced pad by pad from the `.brd`/`.sch` files (2026-11-30). "Synth" is the frequency synthesizer board; "Main" is the main board.

## 1. LO and clock cables (synth → main)

| # | From (synth) | Signal (source) | To (main) | Destination | Cable | Matching |
|---|---|---|---|---|---|---|
| C1 | J10 | TX LO, ADF4382A U1 RFOUT1 → balun U2 → 3 dB pad U4 | J23 | LTC5552 U5 (TX mixer) LO | SMA m-m, ≥ 12 GHz, low-loss | none |
| C2 | J11 | RX LO, ADF4382A U6 RFOUT1 → U7 → U8 | J22 | LTC5552 U13 (RX mixer) LO | SMA m-m, ≥ 12 GHz | none |
| C3 | J3 (twinax) | AD9523 OUT4 LVDS, 400 MHz (ADC clock) | J21 (twinax) | AD9484 CLK± | **Samtec C28S** twinax assembly, CJT both ends | **C3 = C4 length** (ADC clock vs FPGA capture clock skew; 400 MHz, 2.5 ns period) |
| C4 | J4 (twinax) | AD9523 OUT5 LVDS, 400 MHz (FPGA ADC clock, phase-aligned to OUT4) | J19 (twinax) | XC7A50T MRCC_14 | Samtec C28S | = C3 |
| C5 | J7 | AD9523 OUT6, 100 MHz LVCMOS | J1 | FPGA system clock (MRCC_15) | SMA m-m | none |
| C6 | J5 | AD9523 OUT10, 120 MHz LVCMOS | J20 | AD9708 DAC CLOCK | SMA m-m | **C6 = C7 length** (DAC data/clock alignment) |
| C7 | J6 | AD9523 OUT11, 120 MHz (aligned to OUT10) | J18 | FPGA DAC clock (MRCC_15) | SMA m-m | = C6 |

**Synth ports not cabled:**
- **J1** (TX LO, U1 RFOUT2) and **J12** (RX LO, U6 RFOUT2) are monitor ports for the spectrum analyzer, through ≥ 20 dB attenuation. Otherwise put a 50 Ω termination on them.
- **J8** (OUT7, 20 MHz test), **J13** (AD9523 ~PLL_OUT), **J2/J9** (ADF4382A MUXOUT): test points only. Leave them open.

Samtec's CJT jack mates with the C28S series. The exact C28S part number (length and end options) wasn't verified here; configure it on Samtec's site against the CJT-T-P-HH-ST-TH1 datasheet.

## 2. Array cables (main → 8×16 patch antenna), AERIS-10N

The FPGA's 10N build holds the RF switches at VCTRL = 0 (`RF_SWITCH_MODE=1`, the default in `radar_system_top_50t.v`), selecting **RFOUT1, the odd jacks J25–J55**. Mini-Circuits SPDTs conventionally connect low → RF1. **That was inferred from sibling parts, not read from the M3SWA2-34DR+ datasheet,** so confirm it on first power-up (step 3).

Firmware element index k = 4 × device + channel (`setCustomBeamPattern16`). Element k must therefore sit at physical position k. Antenna jacks are listed left → right, 14.35 mm pitch, **not in refdes order**:

| k | ADAR1000 / ch | ADTR1107 | Main jack (RFOUT1) | Antenna jack (position k) |
|---|---|---|---|---|
| 0 | ADAR1 / 1 | ADTR1107_3 | J25 | J17 |
| 1 | ADAR1 / 2 | ADTR1107_1 | J27 | J1 |
| 2 | ADAR1 / 3 | ADTR1107_2 | J29 | J2 |
| 3 | ADAR1 / 4 | ADTR1107_4 | J31 | J3 |
| 4 | ADAR2 / 1 | ADTR1107_7 | J33 | J5 |
| 5 | ADAR2 / 2 | ADTR1107_5 | J35 | J6 |
| 6 | ADAR2 / 3 | ADTR1107_6 | J37 | J7 |
| 7 | ADAR2 / 4 | ADTR1107_8 | J39 | J8 |
| 8 | ADAR3 / 1 | ADTR1107_10 | J41 | J10 |
| 9 | ADAR3 / 2 | ADTR1107_12 | J43 | J12 |
| 10 | ADAR3 / 3 | ADTR1107_11 | J45 | J14 |
| 11 | ADAR3 / 4 | ADTR1107_9 | J47 | J9 |
| 12 | ADAR4 / 1 | ADTR1107_14 | J49 | J11 |
| 13 | ADAR4 / 2 | ADTR1107_16 | J51 | J13 |
| 14 | ADAR4 / 3 | ADTR1107_15 | J53 | J15 |
| 15 | ADAR4 / 4 | ADTR1107_13 | J55 | J4 |

Even jacks J24–J54 are RFOUT2, the 10E PA-board path.

**Cables:**
- 16 × SMA m-m, ≥ 12 GHz, all the same type and length from one lot.
- Phase sensitivity at 10.45 GHz in PTFE cable (vf ≈ 0.7): about **18° per mm** of length mismatch. ADAR1000 phase resolution is 2.8°.
- Either buy a phase-matched set (±5°), or buy one lot, measure each cable's relative phase, and correct per channel. Upstream firmware has **no per-channel phase-offset table yet** (see F9), so a matched set is the simpler first step.

**Orientation:** whether k = 0 is the left or right end only flips the sign of the steering angle. Pick one, mark the antenna, and keep it fixed.

## 3. First power-up check of the switch state (before any antenna)

1. 16 × **SMA 50 Ω terminations, ≥ 2 W**, on **all 32** main jacks J24–J55. These double as the dummy loads for the conducted-TX gate (G4).
2. With TX enabled at minimum ADAR1000 gain, move a 30 dB attenuator + spectrum analyzer between J25 (RFOUT1) and J24 (RFOUT2) for channel 0. **TX power should appear on J25 only.** If it appears on J24, the truth table is the other way round: build with `RF_SWITCH_MODE=2` (holds VCTRL high) or cable the even jacks instead.
3. Repeat on one channel per ADAR1000 (k = 0, 4, 8, 12).

## 4. Purchase list (interconnect)

| Item | Qty | Notes |
|---|---|---|
| SMA m-m cable, ≥ 12 GHz, phase-matched set | 16 (+2 spare) | Array, section 2 |
| SMA m-m cable, ≥ 12 GHz | 2 | LO, C1/C2 |
| SMA m-m cable, ≤ 1 GHz OK | 3 | Clocks C5–C7 (C6 = C7 length) |
| Samtec C28S twinax assembly, CJT ends | 2 (+1 spare) | C3/C4, equal length |
| SMA 50 Ω termination, ≥ 2 W, DC–12 GHz | 34 | 32 main jacks at bring-up + 2 synth spare LO ports |
| SMA fixed attenuator 30 dB, ≥ 2 W | 2 | TX measurement |
| SMA attenuator 20 dB | 2 | LO monitor ports |
| SMA torque wrench 8 in·lb (0.9 N·m) | 1 | |

## 5. USB data rate (FT2232H), risk R3

The FT2232H packet is 11 bytes per cell (range I/Q + Doppler I/Q + CFAR flag). Frame = 64 range × 32 Doppler = 2,048 cells = 22.5 kB.

Frame period from `plfm_chirp_controller.v`: 16 × (30 + 137 µs) + 175.4 µs guard + 16 × (0.5 + 174.5 µs) ≈ **5.65 ms**, which gives about 177 frames/s and **about 4.0 MB/s**.

The 50T wrapper clocks USB from the FT2232H's 60 MHz CLKOUT, which means synchronous 245 FIFO mode (about 25–40 MB/s). **Margin is roughly 6–10×.** Requirement: program the AT93C46 EEPROM for 245 FIFO on channel A, and have the host open the device in sync-FIFO mode.
