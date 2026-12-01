# AERIS-10N Bring-Up Procedure (gates G1–G3)

Build this targets: branch `ccr-2c8dd5e6-d39kgy`, 12 V input with the U30 rework (`REWORK_U30_LO_LDO.md`), patch-array 10N, no PA boards.
The FPGA-level detail of G3 is in upstream `docs/bring-up.html` and `docs/board-day-worksheet.html`. This document covers the system level and the build-specific checks those pages don't have.

**Firmware and FPGA builds to use:**
- STM32: `AERIS_PA_BOARDS_FITTED=0` (default). For a **pass-1 main board** (no ADAR1000/ADTR1107 fitted), also `-DAERIS_BEAMFORMER_FITTED=0`. Steps G3.5–G3.7 then wait for pass 2. `AERIS_LO_PLAN=0` (upstream frequencies) for conducted work, `1` before anything radiates.
- FPGA: `scripts/50t/build_50t.tcl`, `radar_system_top_50t` with `RF_SWITCH_MODE=1` (default).
- Diagnostics: USART3, **115200 8N1**. Every step logs a `[SUBSYS]` line; keep the full log with each session.

Legend for expected values:
- **(c)** computed from the feedback divider in the `.brd`. Tolerance ±2% (0.768 V ±1% reference, 1% resistors).
- **(i)** inferred LDO reference (ADM7151 1.5 V, TPS7A8300 0.8 V), not checked against a datasheet. Treat ±3% as pass and look up the reference if it's off.

---

## G1: Power board alone

**Setup:**
- Rework U30 first.
- 12.0 V bench supply on X1, **current limit 0.5 A**.
- Make a 20-pin IDC breakout for SV1. Its even pins 12–20 are GND; the odd pins and pins 2–10 are the enables.
- **The SV1 enable lines have no pull resistors on this board.** Tie every enable to GND through the breakout before applying power, then raise them one at a time to **3.3 V from a separate supply**. Never drive an enable from VIN.

**G1.1 Before power:**
- VIN-to-GND resistance more than about 1 kΩ after the input caps charge.
- U30 pins 7/8 open to VIN (rework check).
- No solder bridges on the LM2662s or the TPS562208 SOT-23s.

**G1.2 Always-on rails (all enables low).** Record the 12 V input current.

| Rail | Source | Expected | | Rail | Source | Expected |
|---|---|---|---|---|---|---|
| +3V3 | U3 | 3.256 V (c) | | +5V0_3 | U26 | 5.084 V (c) |
| +3V4 | U11 | 3.441 V (c) | | +5V0_4 | U28 | 5.084 V (c) |
| +5V0_0 | U12 | 5.084 V (c) | | +5V0_5 | U33 | 5.084 V (c) |
| +5V0_1 | U9 | 5.084 V (c) | | +5V0_ADTR | U31 | 5.084 V (c) |
| +5V0_2 | U24 | 5.084 V (c) | | +3V3_AN | U5 (ADM7151) | 3.30 V (i) |
| +3V3_LO_1 | U27 (ADM7151) | 3.30 V (i) | | +3V3_LO_2 | U29 (ADM7151) | 3.30 V (i) |
| +3V3_XO | U34 (TPS7A83) | 3.28 V (i) | | **+5V0_LO** | U30, reworked | **0 V** (it follows +5V5_PA) |

The negative rails (LM2662: −3V4, −3V3_SW, −5V0_ADAR12/34, −5V5_PA) should read about minus their source rail under light load. Any whose source is switched will read 0 V here. Record them all.

**G1.3 Switched rails.** Raise one enable at a time to 3.3 V, measure, then return it low.

| SV1 pin | Enable | Rail | Expected |
|---|---|---|---|
| 1 | EN_+1V0_FPGA | +1V0_FPGA (U1) | 1.005 V (c) |
| 3 | EN_+1V8_FPGA | +1V8_FPGA (U2) | 1.820 V (c) |
| 5 | EN_+3V3_FPGA | +3V3_FPGA (U4) | 3.256 V (c) |
| 9 | EN_+3V3_ADAR12 | +3V3_ADAR_12 (U6) | 3.256 V (c) |
| 11 | EN_+3V3_ADAR34 | +3V3_ADAR_34 (U7) | 3.256 V (c) |
| 17 | EN_+3V3_VDD_SW | +3V3_VDD_SW (U8) | 3.256 V (c) |
| 15 | EN_+3V3_SW | +3V3_SW (U10) | 3.256 V (c) |
| 7 | EN_+5V0_ADAR | +5V0_ADAR (U13) | 5.084 V (c) |
| 19 / 2 / 4 | EN_+5V0_PA1/2/3 | +5V0_PA_1/2/3 (U14–16) | 5.084 V (c) |
| 6 | **EN_+5V5_PA** | +5V5_PA (U17) **and +5V0_LO (U30)** | 5.522 V (c) / 5.06 V (i) |
| 10 | EN_+3V3_CLOCK | +3V3_CLOCK (U23) | 3.30 V (i) |
| 8 | EN_+1V8_CLOCK | +1V8_CLOCK (U25) | 1.80 V (i) |
| 13 | EN_+3V3_ADTR | +3V3_ADTR (U32, TPS7A83) | 3.28 V (i) |

**G1.4 Load tests:**
- U30: with EN_+5V5_PA high, load +5V0_LO with 9.4 Ω (0.54 A, ≥ 5 W) for 5 minutes. It must hold 5.06 V ±2%, with U30's case below about 70 °C.
- Spot-load two 3.3 V bucks and one 5 V buck at 1 A each, and check droop is under 2%.
- With a thermal camera, confirm no regulator is above 60 °C with all rails enabled and unloaded.

**G1 pass:** every rail inside tolerance, U30 load test passed, no hot spots, input current recorded. **Stop on:** any rail more than 5% off, current limit hit, a part above 80 °C, or any rail present while its enable is low.

---

## G2: Clocks and LOs (power + synth + main, no RF drive)

**Setup:**
- Connect power board → main and synth with the upstream harnesses.
- Cables C1–C7 per `INTERCONNECT.md` §1.
- **All 32 main array jacks (J24–J55) terminated** with 2 W 50 Ω loads.
- Synth J1 (TX LO monitor) and J12 (RX LO monitor) go to the spectrum analyzer through ≥ 20 dB.
- FPGA **unprogrammed**, so there's no DAC chirp and no TX.
- 12 V supply limit 3 A, raised after the OCXO settles.
- STM32 flashed with the branch firmware. ST-Link connected, USART3 logging.

**G2.1 Boot to the OCXO warm-up.** Expect `OCXO warmup starting -- waiting 180 s`. The 100 MHz OCXO draws about 1.2 A at 3.3 V during warm-up (power sheet), so the 12 V input current will step up and then settle. Record both values.

**G2.2 AD9523.** Expect the clock rails to come up (1.8 V, then 3.3 V), reset released, and the AD9523 lock status reported. Measure:

| Synth port | Signal | Expected |
|---|---|---|
| J7 | OUT6, FPGA system clock | 100.000 MHz LVCMOS |
| J5 / J6 | OUT10 / OUT11, DAC / FPGA-DAC | 120.000 MHz LVCMOS, phase-aligned |
| J8 | OUT7, test | 20.000 MHz |
| J3 / J4 | OUT4 / OUT5, ADC / FPGA-ADC | 400 MHz LVDS (differential probe, or confirm at G3 via the FPGA) |

The firmware sets PLL2's VCO to 3.6 GHz (N = 36, 100 MHz PFD). If any output frequency is wrong, check the log's PLL2 N/R report before suspecting hardware.

**G2.3 +5V5_PA and the LO rail.** Expect `Enabling +5V5_PA (gate-bias rail; +5V0_LO feed after U30 rework)` before LO init. +5V0_LO must read 5.06 V at X6/X36 before `ADF4382A LO INIT` starts.

**G2.4 ADF4382A lock and LO frequencies:**

| Port | Plan 0 | Plan 1 | Check |
|---|---|---|---|
| Synth J1 (TX LO, U1 RFOUT2) | 10.500 GHz | 10.400 GHz | Lock GPIO (TX_LKDET) high; frequency within SA accuracy (OCXO ±30 ppb ≈ ±0.3 kHz) |
| Synth J12 (RX LO, U6 RFOUT2) | 10.380 GHz | 10.280 GHz | RX_LKDET high; **TX − RX = 120.000 MHz** |

Record the output level and the phase noise at 10 kHz and 100 kHz offset. Plan 0 runs the TX VCO at its 21.0 GHz maximum. If TX lock is intermittent or fails when warm, retest with plan 1 before suspecting hardware.

**G2 pass:** all clocks present at the right frequency, both LOs locked across three power cycles and after 30 minutes warm, offset exactly 120 MHz. **Stop on:** lock GPIO and SPI lock status disagreeing, lock lost when warm, or any clock missing (the upstream abort rules apply).

---

## G3: Main board digital, beamformer and conducted RF

**G3.1 FPGA:** program it over JTAG (Vivado Hardware Manager). Confirm DONE high and the heartbeat. Use the upstream worksheet for the ILA steps: raw ADC → DDC → matched filter → USB.

**G3.2 FT2232H EEPROM:** before the first host capture, use FTDI FT_PROG to set **Port A to 245 FIFO** and write the AT93C46. The host must open the port in synchronous FIFO mode. At about 4 MB/s needed vs 25–40 MB/s available, any framing loss points to configuration, not bandwidth.

**G3.3 Rail quality** (finding E9): measure ripple on +3V3_FPGA and +1V8_FPGA at the FPGA's 0201 bulk caps with a short ground spring. The bulk caps are only 4.7 µF X5R 0201 (about 1–2 µF effective). If ripple is more than 30 mV p-p, add bulk at the X16/X10 headers.

**G3.4 ADS7830 COM pins** (finding F4): measure DC on pad 11 of U10, U88 and U89 with respect to GND. It should be about 0 V. If it's above 20 mV, bridge pad 11 to pad 12 (GND) on U10/U88, or wire it to pad 9 on U89. Re-read the temperature channels before and after.

**G3.5 Beamformer:** the log must show ADTR1107 power sequencing OK and the ADAR1000 scratchpad/readback passing on **all four** devices, with plausible temperatures. Stop on any readback failure (upstream rule).

**G3.6 RF switch port check** (`INTERCONNECT.md` §3). Before any antenna is connected, with TX at **minimum ADAR1000 gain**, check channel k = 0, 4, 8 and 12. TX power should appear on the **odd** jack (RFOUT1: J25, J33, J41, J49) and not on the even one. If it's on the even jack, rebuild the FPGA with `RF_SWITCH_MODE=2`.

**G3.7 Conducted TX, all 16 channels into loads** (gate G4 in the procurement plan):
- One channel at a time through 30 dB at the SA.
- Record output power, the frequency span of the chirp sidebands, and LO leakage.
- Expected sidebands: 10.47–10.49 and 10.51–10.53 GHz (plan 0), or 10.37–10.39 and 10.41–10.43 GHz (plan 1).
- **Target:** channel-to-channel power within ±1.5 dB. That's a target, not upstream data. Investigate outliers before beam tests.

**G3 pass:** FPGA data path verified per the upstream worksheet, all four beamformers read back, switch port confirmed, all 16 channels transmitting into loads with recorded power. **Only then** do radiated work under the licensing plan (risk R1). The first radiated task is array phase calibration: corner reflector on boresight at ≥ 5 m, TX and RX phase per element read from the FPGA range stream. Method is in the `9_Firmware/tools/beam_cal.py` docstring. Then `python3 beam_cal.py measured.csv` and rebuild the STM32 firmware.
