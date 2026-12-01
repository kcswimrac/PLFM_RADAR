# Prompt: Claude browser session to build the PCBWay cart (AERIS-10N first article)

Paste everything below the line into a Claude session that can drive a browser (Claude in Chrome, or the desktop app's built-in browser). Before you start:

1. Clone or pull this repo on that computer, branch `ccr-2c8dd5e6-d39kgy`. If the zips are missing, run `python3 10_Build/build_bom.py` (needs `openpyxl`).
2. Log in to pcbway.com yourself. The agent must never see your password.
3. Have the repo path ready. Browser agents often can't operate the OS file-picker. The prompt has the agent stop and ask you to pick each file.

---

You are building a quote cart on pcbway.com for a 10.5 GHz phased-array radar first article (AERIS-10N). You're the operator's hands in the browser. **You do not make engineering or purchasing decisions.**

## Hard rules

- **Never pay, check out, submit an order, or enter payment or shipping-payment details.** Your job ends with items in the cart (or quote requests submitted, where the site requires that) and a report.
- Never type or ask for passwords. If you aren't logged in, stop and ask the operator to log in.
- **Don't accept any PCBWay change** to stackup, drill size, impedance, material, finish or parts, and don't approve any substitution. If the site or a CAM/engineering question proposes one, record it word for word and leave it for the operator.
- Don't tick options that add cost and weren't asked for (expedite, extra test, special packaging), except the ones listed below.
- If a field isn't covered here and has no obviously neutral default, **stop and ask**. Don't guess.
- When you need to upload a file and can't operate the file picker, tell the operator the exact file path, wait for them to select it, then check that the file name shows on the page.
- Take a screenshot of every completed configuration before you click "Add to cart" or "Submit quote".

## Files (relative to the repo root)

| Board | Gerber zip | BOM | Centroid |
|---|---|---|---|
| Main | `10_Build/pcbway_upload/main/Gerber_main.zip` | `10_Build/pcbway_upload/main/BOM_main_corrected.xlsx` | `10_Build/pcbway_upload/main/CPL_main.xlsx` |
| Synth | `10_Build/pcbway_upload/synth/Gerber_synth.zip` | `.../synth/BOM_synth_corrected.xlsx` | `.../synth/CPL_synth.xlsx` |
| Power | `10_Build/pcbway_upload/power/Gerber_power.zip` | `.../power/BOM_power_corrected.xlsx` | `.../power/CPL_power.xlsx` |
| Antenna | `10_Build/pcbway_upload/antenna/Gerber_antenna.zip` | (no assembly) | (no assembly) |

Supporting documents to attach wherever the form allows "remarks/attachments":
- `4_Schematics and Boards Layout/4_4_Board Stack-up/Stack_Hybrid.png`
- `4_Schematics and Boards Layout/4_7_Production Files/PCBWay_Impedance_Note_RO4350B_h0p102mm.pdf`

**Don't** order the PA board (`pa/`). It's out of scope.

## Item 1: Power board (start here; it's the simplest)

PCB (standard PCB quote page):
- Size 263.6 × 300.3 mm, 2 layers, FR-4 TG150 or higher, finished thickness 1.6 mm (closest option to about 1.8 mm with 4 oz; accept what the form ties to 4 oz)
- **Outer copper 4 oz**
- Min hole 0.15 mm, min track/spacing: let the Gerber analysis fill it in; record the value
- Solder mask green, silkscreen white, surface finish **ENIG**
- Quantity **5**

Assembly (PCBA):
- Turnkey, quantity **2**, single-sided SMT unless the Gerber analysis shows bottom parts (record which). Through-hole parts: yes (headers, AK300 terminal).
- Upload BOM and CPL. Where the BOM "Supply" column says "PCBWay source", PCBWay sources the part.
- Remarks: "Please confirm all MPNs before purchase. Do not substitute without written approval."

## Item 2: Frequency synthesizer board

This board is a **hybrid Rogers stackup**. If the standard quote page can't express it, use PCBWay's Advanced PCB / Rogers / custom quote path, or "Request quote" with attachments. Record which path you used.

PCB:
- Size 101.0 × 102.0 mm, **6 layers**, hybrid: RO4350B 0.11 mm / RO4450F 0.6 mm / FR-4 0.11 mm / RO4450F 0.6 mm / RO4350B 0.11 mm, 1 oz all layers. Attach Stack_Hybrid.png and point to the "SYNTHESIZER BOARD" column.
- **Impedance control: yes.** 50 Ω single-ended and 100 Ω differential on outer RO4350B layers. Attach the impedance note PDF. Request coupons and the as-built report.
- Min hole 0.15 mm, ENIG, quantity **5**

Assembly:
- Quantity **1**, turnkey with **consigned parts**. Lines with "Customer supplied (consigned)" in the BOM Supply column are shipped by us: AD9523BCPZ, ADF4382ABCCZ ×2, CVHD-950-50.000 ×2, ECOC-2522-100.000-3HC, MTX2-143+ ×4, 142-0731-211 SMA ×11, CJT-T-P-HH-ST-TH1 ×2.
- Remarks: "Consigned parts ship in moisture barrier bags; please bake per MSL before reflow. Please X-ray LGA/QFN joints of AD9523 and ADF4382A."

## Item 3: Main board

PCB (advanced/Rogers/custom path; same handling as item 2):
- Size 261.5 × 300.4 mm, **10 layers**, hybrid (Stack_Hybrid.png, "MAIN BOARD" column): RO4350B 0.11 / RO4450F 0.2 / FR-4 0.2 / High-Tg FR-4 0.2 / FR-4 0.2 / High-Tg FR-4 0.15 / FR-4 0.2 / RO4450F 0.2 / RO4350B 0.11, 1 oz all layers, about 1.9 mm finished
- **Impedance control: yes**, same targets, attach the PDF. Coupons plus report.
- Min hole **0.15 mm** through-hole (1,604 holes), about 1.92 mm finished, so about 12.8:1 aspect ratio. **If PCBWay says this isn't possible or proposes larger holes, record their exact wording and do not accept.** This is an engineering decision.
- **Request a second, alternate quote** for the same board with **thinner inner FR-4**: keep both outer RO4350B 0.11 mm and both RO4450F 0.2 mm layers exactly as specified. Reduce only the five inner FR-4/High-Tg FR-4 layers so the finished thickness is **1.55 mm ±10%** (0.15 mm holes then about 10.3:1). Inner layers carry only planes and slow control signals, so there's no impedance requirement on them. Record both prices and lead times. Put only the original in the cart, and list the alternate in the report.
- BGA present (XC7A50T, 1.0 mm pitch). Request via-in-pad handling only if PCBWay asks, and record it.
- Maskless RF areas per Gerber mask layers. Surface finish ENIG. Quantity **5**.

Assembly:
- Quantity **1**, turnkey with **consigned parts**. **This is assembly pass 1 of 2:** the BOM marks ADAR1000ACCZN ×4 and ADTR1107ACCZ ×16 as "DNP in pass 1". Those must **not** be placed, and their pads must stay clean and unsoldered (they go on in a later pass, `BOM_main_pass2_RF_frontend.xlsx`). Add this sentence in remarks.
- Consigned in pass 1: AD9484BCPZ-500, AD9708ARZ, XC7A50T-2FTG256I, LTC5552 ×2, AD8352 ×2, M3SWA2-34DR+ ×17, EP4RKU+, 142-0731-211 ×37, CJT-T-P-HH-ST-TH1 ×2, 93LC46B-I/SN.
- Also ask PCBWay, and record the answer: **what does a second consigned pass on this same assembled board cost and require** (20 LGA parts, mini-stencil or dispensing, reflow or hot air, X-ray)? Don't create that order.
- **USB connectors X2, X53:** add in remarks: "X2/X53: footprint is mini-USB-B, Cypress 32005-201 land pattern (5 pads 0.8 mm pitch, 4 shell tabs, 2 x 0.9 mm NPTH posts at 4.4 mm). BOM candidate is Hirose UX60SC-MB-5ST. Please confirm it fits this land pattern against its drawing, or propose an equivalent with drawing. Do NOT use 10118192-0002LF (micro-USB)." Don't approve a substitute yourself. Record PCBWay's answer for the operator.
- Remarks also: "Bake consigned parts per MSL. X-ray BGA U42 and all ADTR1107/ADAR1000 LGA joints. Do not substitute any part without written approval."
- Request DNP handling as in the BOM (lines marked DNP are not placed).

## Item 4: Patch antenna (PCB only, no assembly)

- Size 245.8 × 155.8 mm, **4 layers**, hybrid: RO4350B **0.508 mm** / RO4450F 1.2 mm / RO4350B 0.11 mm, 1 oz ("ANTENNA" column of Stack_Hybrid.png)
- Impedance control yes (50 Ω feeds), attach PDF
- ENIG, quantity: **the minimum the site allows** (target 2–5). Record the price at the minimum and at 5.

## Deliverable: report back in this format

| Item | Quote path (standard / advanced / custom request) | PCB qty | PCB price | Assembly qty | Assembly price (est.) | Build time | In cart? (Y/N) | Quote / order number | Open questions from PCBWay (verbatim) |
|---|---|---|---|---|---|---|---|---|---|

Then list:
1. Every field where you used a site default and what value it was
2. Every warning, CAM note or "engineering question" PCBWay showed
3. Screenshots taken, by file name
4. Anything you skipped and why

Stop after the report. Don't check out.
