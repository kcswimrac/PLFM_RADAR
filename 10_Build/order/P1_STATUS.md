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

---

# Cart run 2 (2026-12-01)

## Carts now

| Cart | Lines | Merchandise | Total with ship/tariff/tax | State |
|---|---|---|---|---|
| DigiKey | 10 | $6,715.29 | $7,706.38 | Updated. AD9708ARZ ×2 and EP4RKU+ ×2 ($74.68, in stock) added; XC7A50T removed. AD9523 backorder date now 2027-01-27. |
| Mini-Circuits | 1 | $64.80 | shipping not estimated | MTX2-143+ ×20 |
| Mouser | 1 | $799.90 | $814.69 | **Not updated: needs the operator signed in.** Pending: M3SWA2-34DR+ → 20; add XC7A50T-2FTG256I ×1 backorder; add CVHD-950-50.000 ×3 (139 in stock, $25.04, 549-CVHD950-50). |

## New findings

| Item | Finding | Decision |
|---|---|---|
| **ADAR1000ACCZN** | No stock at DigiKey, Mouser, Arrow or Avnet. analog.com: ACCZN tray ships in **46 business weeks**; ACCZN-R7 reel has a **Sample** button and ships in **17 business weeks**. Richardson: quote required. | **This is now the critical path** (≥ 17 weeks). See options below. |
| ADTR1107ACCZ | Arrow 0 stock, $179.78 @10, MOQ 3. analog.com 10 business weeks, $147.15 list @500. | Keep the DigiKey backorder (11 due 2026-12-29, 7 due 2027-02-22). That's ahead of any ADAR1000 date. |
| **XC7A50T-2FTG256C fallback** | **Not viable:** DigiKey MOQ 90; Mouser 27 due 2027-08-25. | Dropped. The only in-stock FTG256 part anywhere is **XC7A100T-2FTG256I at Mouser: 5 at $241.97**. |
| AT93C46A-10SI-2.7 | Obsolete; DigiKey refused the backorder. | **93LC46B-I/SN** (fixed x16, pins 6/7 NC). The .brd leaves IC1 pin 6 (ORG) and pin 7 unconnected, so the ORG-selectable 93AA46C that DigiKey suggested is **not** acceptable. Errata E12 revised. |
| ECOC-2522-100.000 | -3HC/-3GC: 21 wk, MOQ 15–30. **-3FC: 30 in stock at DigiKey ($126.86, XC2265-ND)**, 1 at Mouser ($122.96). | **Switch to -3FC** (±5 ppb, 0–50 °C; the upstream power sheet's choice). Fine for bench and indoor use. Errata E7 revised; revisit -3HC before outdoor use. |
| EP4RKU+ | DigiKey $74.68 (+647% vs my $10 guess), in stock | Accepted; it's one placement. |
| AD9708ARZ | $16.82 (+40% vs AD9708AR estimate) | Accepted. |

## ADAR1000 schedule

With the beamformer at 17–46 weeks, the FPGA's Mouser date (2027-01-11) and the ADTR1107 dates (Dec/Feb) are no longer critical. A main board can't be fully assembled before the ADAR1000 arrives. Ways to recover the schedule:

1. **ADI sample request for ADAR1000ACCZN-R7** (17 weeks). R7 is the same part on reel, so it has the same footprint and suits consignment as cut parts. Sample quantity limits aren't known. Ask for 5.
2. **RFQ to ADI and Richardson** for ACCZN or ACCZN-R7 ×5, asking for lead time and any allocation from existing stock.
3. **Two-pass main board assembly:** PCBWay assembles everything except the 4 ADAR1000s (and optionally the ADTR1107s) now. That lets G1, G2 and most of G3 (FPGA, ADC, DAC, USB, clocks) run on the real board while waiting. The beamformers go on later as a rework or second consigned pass (LGA-88, needs stencil and reflow or hot air). Costs a second setup, but lets bring-up start months sooner.
4. Not recommended without more data: harvesting chips from ADAR1000 evaluation boards. It's an authentic source but expensive per chip and needs LGA rework. Price and stock not checked.

## Decisions after run 2

- **ADAR1000:** ADI sample request (ACCZN-R7 ×5) **and** RFQs to ADI and Richardson, in parallel. Drafts are in `RFQ_ADAR1000.md`, for the operator to send. The first to ship wins.
- **Two-pass main board assembly.**
  - Pass 1 (now): everything except 4 × ADAR1000 + 16 × ADTR1107. `pcbway_upload/main/BOM_main_corrected.xlsx` marks them "DNP in pass 1"; 749 placements.
  - Pass 2: those 20 parts (`BOM_main_pass2_RF_frontend.xlsx`), as a second consigned pass or rework once the ADAR1000s arrive.
  - Firmware for pass-1 bring-up: build with `-DAERIS_BEAMFORMER_FITTED=0`.
  - The ADTR1107 backorder is still placed now, so the 16 parts are on hand when the ADAR1000s land.
- **FPGA:** XC7A50T-2FTG256I backorder at Mouser only (due 2027-01-11). No XC7A100T insurance. Revisit if Mouser's date moves past about March 2027.

## Mouser cart complete (2026-12-01)

| MPN | Qty | Mouser P/N | Unit | Ext. | State |
|---|---|---|---|---|---|
| M3SWA2-34DR+ | 20 | 139-M3SWA2-34DR+ | $37.89 | $757.80 | 20 ship now |
| XC7A50T-2FTG256I | 1 | 217-XC7A50T-2FTG256I | $124.72 | $124.72 | Backorder. On-order: 146 due 2027-01-11, then 101 on 2027-08-18, 115 on 2027-09-20; 52 wk factory. **Mouser confirms our date only after the order**, so if earlier backorders take the January lot, ours could fall to August. Check the confirmation email; if it isn't January, raise the XC7A100T question again. |
| CVHD-950-50.000 | 3 | 549-CVHD950-50 | $25.04 | $75.12 | 3 ship now (exact part) |

Mouser: merchandise $957.64 + $16.59 UPS Ground = $974.23 before tax.

## Remaining cart adds (run 3, DigiKey only)

- **93LC46B-I/SN × 2** replaces AT93C46A-10SI-2.7. That part is obsolete, which is the open item from run 2. Fixed x16; **not** 93AA46C or 93LC46C.
- **ECOC-2522-100.000-3FC × 1**, DigiKey P/N XC2265-ND (30 in stock, $126.86).

Prompt: `CART_RUN3_PROMPT.md`.
