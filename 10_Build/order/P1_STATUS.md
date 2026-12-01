# P1 order status: cart run 1 (2026-12-01)

Source: browser-agent cart session (screenshots `digikey_cart_*.jpg`, `mouser_cart.jpg`, `minicircuits_*_moq20.jpg`, kept by the operator). Nothing has been ordered.

## Carts as built

- **DigiKey:** 9 of 14 lines, $6,632.62 merchandise. With $8.49 shipping, $346.99 estimated tariff and $628.16 sales tax, the total is **$7,616.26**.
- **Mouser:** M3SWA2-34DR+ × 19, $799.90 merchandise, **$814.69** with $14.79 shipping. Change it to **× 20**: the price break makes 20 cost $757.80.
- **Mini-Circuits:** empty, because both parts have a 20-piece minimum.

## Blockers: schedule-critical

| Part | Situation | Consequence | Options |
|---|---|---|---|
| **ADAR1000ACCZN** × 5 | No DigiKey listing. Mouser: "not currently available". Richardson: 0 stock, quote required. | **No beamformer, no main board.** | 1. RFQ to Richardson RFPD with lead time. 2. ADI direct (analog.com buy/sample). 3. Arrow and Avnet check. Authorized channels only. |
| **XC7A50T-2FTG256I** | DigiKey backorder due **2027-07-23** (52 wk). Mouser 0 stock, 146 due 2027-01-11 at $124.72. | Main board assembly slips about 7 months. | **A.** Backorder at Mouser (Jan 2027, if their date holds). **B.** XC7A50T-**2FTG256C**: commercial 0–85 °C, same die and package, no design change; fine for a bench prototype. **C.** XC7A75T/100T-2FTG256I: same FTG256 package, footprint-compatible within Artix-7 per AMD's package guide (verify against UG475 and the FTG256 pinout file). More resources; needs only a Vivado part change and re-run timing. Not checked: availability of B and C. |
| **ADTR1107ACCZ** × 18 | DigiKey backorder: 11 due 2026-12-29, 7 due 2027-02-22. $206.05 (+42%). | 16 are needed. The first 11 can't populate a full board. | Accept the backorder, or ask DigiKey for a single shipment. Check Richardson stock in the same RFQ as the ADAR1000. |
| **AD9523BCPZ** × 3 | Backorder due 2027-01-25. DigiKey shows Active (no NRND). | Synth board waits until late Jan. | Accept. |

## Decisions (2026-12-01)

- **FPGA:** backorder XC7A50T-2FTG256I × 1 at **Mouser** (due 2027-01-11). If that date slips, the fallback is **XC7A50T-2FTG256C** (commercial grade, same die, package and bitstream target family, no design change) for the bench prototype. Remove the line from the DigiKey cart.
- **ADAR1000:** run-2 lookups first (Arrow, Avnet, analog.com). No RFQ is sent until those results are in.

## Resolved by the run

| Line | Decision | Why |
|---|---|---|
| AD9708AR, obsolete | **AD9708ARZ** ($16.82, 45 stock) | "Z" is the RoHS version of the same die and SOIC-28 package. BOM errata E11; the PCBWay consigned BOM is updated. |
| AT93C46A-10SQ-2.7, unlisted | **AT93C46A-10SI-2.7** | Same 1 Kbit Microwire EEPROM in SOIC-8. Errata E12. Confirm the x16 ORG strapping at G3.2 when programming the FT2232H. |
| 142-0731-211 description mismatch | **Correct part.** | The `.brd` footprint is an SMD centre pad plus 4 × 2.54 mm TH ground legs, i.e. a vertical PCB jack. My earlier "PCB edge/TH" wording was wrong. Price $16.39 (+134%) is real. |
| MTX2-143+ MOQ 20 | **Buy 20** ($64.80) | Cheaper per unit than the estimate. |
| EP4RKU+ MOQ 20 @ $54.95 | **Don't buy 20** ($1,099 for one placement). | Look for small-quantity distributor stock. |
| M3SWA2-34DR+ | **20 instead of 19** | Price break. |
| AD8352 partial stock | Accept (2 due 2026-12-02). | |

## Still open

| Part | Problem | Next |
|---|---|---|
| ECOC-2522-100.000-3HC | DigiKey MOQ 30 at $127.31 = $3,819, 21 wk | Check Mouser stock, the -3GC/-3FC 100 MHz variants, and ECS direct (sample, or small quantity). Don't accept MOQ 30. |
| CVHD-950-50.000 | DigiKey 0 stock, date past due | Check Mouser for the **exact** -950-50.000. Otherwise backorder at DigiKey; it's $24.48 and cancellable. |
| EP4RKU+ | MOQ only at Mini-Circuits | Check Mouser and DigiKey for 1–5 pieces. |

## Budget

- Estimated P1 merchandise is now about **$8.8k** (was $6.4k), before about 10% tax and tariff.
- Drivers: the ADTR1107 price (+$1.1k), the SMA price (+$0.65k), and the OCXO if the MOQ can't be avoided.
- ADAR1000 is still at the $191 planning price; the real number comes from the RFQ.
