# 10_Build: first-article build package (AERIS-10N)

| File | Purpose |
|---|---|
| `PROCUREMENT_PLAN.md` | Scope, BOM errata, consigned-parts list, phased buys with gates, fab specs, risks |
| `BRINGUP_PROCEDURE.md` | G1-G3 bench procedure for this build with expected rail, clock and LO values |
| `REWORK_U30_LO_LDO.md` | Power board rework for 12 V input (U30 fed from +5V5_PA) |
| `INTERCONNECT.md` | Traced cable list: synth→main LO/clock cables, array cabling order, switch-state check, USB rate |
| `DISTRIBUTOR_CART_AGENT_PROMPT.md` | Prompt for a browser-driving Claude session to fill the DigiKey/Mouser/Mini-Circuits P1 carts (no checkout) |
| `PCBWAY_BROWSER_AGENT_PROMPT.md` | Prompt for a browser-driving Claude session to build the PCBWay quote cart (no checkout) |
| `BOM_consolidated.csv` | All boards, one row per BOM line, corrected MPNs, sourcing, price estimates, flags |
| `bom_check_report.txt` | Qty/refdes and BOM-vs-CPL checks, errata list |
| `pcbway_upload/<board>/` | Corrected BOM, CPL and Gerber zip per board, ready to upload |
| `order/` | P1 order: `P1_STATUS.md` (cart run results, blockers), `CART_RUN2_PROMPT.md` (follow-up checks),  `P1_ORDER.md` (review), `P1_ORDER.csv` (master), DigiKey and Mouser upload CSVs; regenerate with `p1_order.py` |
| `build_bom.py` | Regenerates everything above from the upstream production files |

Upstream files under `4_Schematics and Boards Layout/` are not modified.
