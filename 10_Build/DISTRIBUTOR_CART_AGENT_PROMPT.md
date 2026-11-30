# Prompt: Claude browser session to build the P1 distributor carts (AERIS-10N)

Paste everything below the line into a Claude session that can drive a browser (Claude in Chrome, or the desktop app's built-in browser). Before you start:

1. Pull branch `ccr-2c8dd5e6-d39kgy`. If you changed the BOM, rerun `python3 10_Build/build_bom.py && python3 10_Build/p1_order.py`.
2. Log in to digikey.com, mouser.com and minicircuits.com yourself. The agent must never see your password.
3. Browser agents often can't operate the OS file-picker, so be ready to pick the upload CSV when asked.

---

You're building purchase carts for the AERIS-10N radar's long-lead silicon. You're the operator's hands in the browser. **You do not buy anything and you do not choose substitutes.**

## Hard rules

- **Never check out, place an order, request a quote that commits money, or enter payment or shipping-payment details.** Your job ends with populated carts and a report.
- Never type or ask for passwords. If you aren't logged in, stop and ask the operator.
- **Exact part numbers only.** If the site offers an alternate, a "similar product", or a different suffix, don't add it. Record it in the report.
- **Authorized stock only.** On DigiKey, skip any listing sold through **DigiKey Marketplace** or a third-party seller. On Mouser, skip non-Mouser sellers. Record that the line was skipped.
- Packaging: prefer **Cut Tape** or **Tray/Tube** at the ordered quantity. Don't select DigiKey **Digi-Reel** (it adds a reeling fee) unless it's the only option; if so, record it and ask.
- When you need to upload a file and can't operate the picker, tell the operator the exact path, wait, then confirm the file name shows on the page.
- Screenshot each cart when it's complete.

## Files (repo root)

| Cart | Upload file | Review sheet |
|---|---|---|
| DigiKey | `10_Build/order/P1_digikey_upload.csv` | `10_Build/order/P1_ORDER.md` |
| Mouser | `10_Build/order/P1_mouser_upload.csv` | same |
| Mini-Circuits direct | (manual) EP4RKU+ × 2, MTX2-143+ × 5 | same |

Columns: Manufacturer Part Number, Manufacturer, Quantity, Customer Reference. Use the site's own BOM/list upload or "add to cart from file" feature. If none works, add each line by searching the exact MPN.

## Part-number traps (check every one)

| Correct | Do NOT accept | Why |
|---|---|---|
| ADF4382A**BCCZ** | ADF4382BCCZ (no "A") | Different device; the driver and footprint are for ADF4382A |
| AD9523**BCPZ** | AD9523-1BCPZ | Firmware runs the VCO at 3.6 GHz, which the -1 can't do |
| CVHD-950-50.000 | CVHD-950**X**-50.000 | Different part per distributor listing |
| LTC5552IUDB#TRMPBF | — | **LTC5552IUDB#TRPBF cut tape is acceptable** (same part, different reel size). Note which one you used. |
| ADTR1107ACCZ | ADTR1107ACCZ-R7 | -R7 is fine **only** as cut tape at the same price. Prefer the plain part. |
| ADAR1000ACCZN | ADAR1000ACCZN-R7 | Same rule as above |
| XC7A50T-**2**FTG256**I** | -1 speed grade, C temp grade, FT256 (non-G) | Timing closure and the BOM are for -2, I, FTG256 |

## Per-line checks (record all of them)

For every line in each cart:
1. MPN matches exactly, or is an acceptable variant from the table above.
2. Manufacturer matches.
3. **In-stock quantity ≥ ordered quantity.** If not: record stock, lead time, and whether partial stock exists. Still add it to the cart (backorder) only if the site shows a firm lead time; otherwise leave it out and flag it.
4. Unit price at the ordered quantity. **Flag any line more than 25% above `Est_unit_USD`** in `P1_ORDER.csv`.
5. Packaging type.
6. Date code or lifecycle/NRND warnings, if the page shows them. AD9523BCPZ is expected to show NRND; record it, don't skip it.
7. The distributor's own part number (for example the DigiKey `...-ND` number).

For the five stock-risk lines (**XC7A50T-2FTG256I, AD9484BCPZ-500, ADAR1000ACCZN, ADF4382ABCCZ, AD9523BCPZ**): if DigiKey can't fill them, check Mouser and Richardson RFPD (richardsonrfpd.com) for stock and price. **Only record what you find**; don't add them to a second cart.

## Mini-Circuits direct

On minicircuits.com add **EP4RKU+ × 2** and **MTX2-143+ × 5** to the cart. Record price, stock and any minimum order quantity. Don't check out.

## Deliverable

| Cart | MPN | Qty | Distributor P/N | Stock | Unit price | Ext. | vs. estimate | Packaging | Notes (variant, NRND, lead time, skipped-why) |
|---|---|---|---|---|---|---|---|---|---|

Then:
1. Cart subtotals per distributor, plus estimated shipping and tax if shown.
2. Every line skipped or flagged, and why.
3. For stock-risk lines that DigiKey can't fill: what Mouser and Richardson show.
4. Screenshots taken, by file name.

Stop after the report. Don't check out.
