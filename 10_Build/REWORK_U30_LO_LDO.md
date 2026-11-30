# Rework: feed U30 (+5V0_LO LDO) from +5V5_PA for 12 V operation

**Board:** Power board (`PowerBoard.brd`). Do this on every power board before it's powered from 12 V.
**Why:** U30 (ADM7151ACPZ-04, 3 × 3 mm LFCSP) makes +5V0_LO for both ADF4382A synthesizers, about 540 mA per the upstream power sheet. As built, it's fed straight from VIN. At 12 V it would dissipate (12 − 5.06) × 0.54 ≈ **3.8 W** and go into thermal shutdown. Fed from +5V5_PA (U17 TPS562208, 5.52 V), it dissipates (5.52 − 5.06) × 0.54 ≈ **0.25 W**.

**Firmware dependency:** +5V5_PA is switched by the STM32 (`EN_P_5V5_PA`). Upstream firmware never turned it on (finding F6). Branch `ccr-2c8dd5e6-d39kgy` enables it before LO init and leaves it on through emergency stop. **A reworked board with upstream firmware will have no LO supply.**

## Steps

All coordinates are in mm, from the `.brd`, origin at the board's lower-left corner. Top layer (layer 1).

1. **Cut** the 0.3 mm VIN trace feeding U30 on its vertical run at **x = 49.10, y ≈ 82.7**. The run goes from (49.10, 81.14) to (49.10, 84.20). Make two cuts about 1 mm apart and remove the sliver. Confirm with a DMM that U30 pins 7/8 are open to VIN (terminal X1).
2. **Prepare the landing**: scrape the mask on the U30-side stub, between the cut and (49.10, 84.20).
3. **Local input cap**: solder a **10 µF X7R 0805, ≥ 10 V** from the stub to the nearest GND. Add 0.1 µF in parallel if convenient.
4. **Jumper**: 22–24 AWG wire from the stub to **X3 pin 1 (+5V5_PA)** at (87.65, 203.85), about 125 mm. Route it away from the buck inductors (U$1–U$21) and tack it down.
5. **Verify before connecting any other board**, with 12 V on X1, current-limited at 1 A:
   - with `EN_P_5V5_PA` low: +5V0_LO (X6/X36) = 0 V;
   - with `EN_P_5V5_PA` high (pull SV1 EN_+5V5_PA high or run branch firmware): +5V5_PA = 5.52 V ± 2%, and +5V0_LO = 5.06 V ± 2%;
   - then load +5V0_LO with about 9.4 Ω (0.54 A, ≥ 5 W resistor) for 5 minutes. Check that U30's case stays below about 70 °C and that +5V0_LO holds within ±2%.

## Margins to check

| Item | Value | Status |
|---|---|---|
| U30 headroom (VIN − VOUT) | 5.52 − 5.06 = 0.46 V | **Check the ADM7151 dropout at 0.6 A in its datasheet.** If it's marginal, change R49 from 23.7k to 22.6k (+5V0_LO ≈ 4.89 V, still inside the ADF4382's 4.75–5.25 V). Both figures assume the inferred 1.5 V reference. |
| U17 load | LO ≈ 0.54 A + LM2662/OPA4703 ≈ 0.1 A ≈ 0.65 A | Inside TPS562208's 2 A rating |
| LM2662 input | 5.52 V | Unchanged; don't raise +5V5_PA (LM2662 input limit is 5.5 V nominal) |
| Sequencing | LO rail now follows `EN_P_5V5_PA` | Handled in firmware (enabled before `ADF4382A_Manager_Init`, kept on in emergency stop) |

## If you'd rather not rework

Run the board from **7.0 V** instead. U30 then dissipates about 1.0 W and every buck output stays in regulation. That's acceptable for bench bring-up, but measure U30's case temperature.
