# Prompt: cart run 2 (follow-up checks, still no checkout)

Paste below the line into the same kind of browser session as run 1. The rules from `10_Build/DISTRIBUTOR_CART_AGENT_PROMPT.md` all still apply: no checkout, no payment, no passwords, authorized stock only, exact part numbers, screenshot each cart, stop with a report.

---

Continue the AERIS-10N P1 carts. All rules from the previous run apply: **never check out**, authorized sellers only, exact part numbers, and nothing added that isn't listed below.

**1. Changes to make in existing carts**
- **DigiKey:** add **AD9708ARZ × 2** and **AT93C46A-10SI-2.7 × 2**. Both are approved replacements.
- **DigiKey:** **remove** XC7A50T-2FTG256I (its backorder is July 2027).
- **Mouser:** change M3SWA2-34DR+ from 19 to **20**, and add **XC7A50T-2FTG256I × 1** as a backorder. Run 1 showed 146 on order, expected 2027-01-11. Record the date the cart shows.
- **Mini-Circuits:** add **MTX2-143+ × 20**. Don't add EP4RKU+.

**2. Look up, record, and add only where stated**

| Part | Where to check | Add to cart? |
|---|---|---|
| EP4RKU+ (qty 2) | Mouser, then DigiKey | Yes, if an authorized seller has it at qty < 20 |
| CVHD-950-50.000 (qty 3, exact, NOT 950X) | Mouser | Yes, if in stock at Mouser. Otherwise record it and don't add. |
| ECOC-2522-100.000-3HC, -3GC, -3FC (qty 1) | Mouser, DigiKey, ecsxtal.com | **No.** Record stock, MOQ, price and lead time for each variant. Note whether ECS offers samples. |
| XC7A50T-2FTG256**C** (qty 1) | DigiKey, Mouser, Avnet | **No.** Record stock, price and lead time. |
| XC7A75T-2FTG256I, XC7A100T-2FTG256I, XC7A100T-2FTG256C (qty 1) | DigiKey, Mouser, Avnet | **No.** Record stock, price and lead time. Confirm the exact package code is FTG256. |
| ADAR1000ACCZN (qty 5), ADTR1107ACCZ (qty 18) | Arrow, Avnet, analog.com (product page "Buy"/"Sample") | **No.** Record stock, price, MOQ and any sample or quote option. |

**3. Report:** the same table format as run 1, plus a separate table for the section 2 lookups. Then stop.
