#!/usr/bin/env python3
"""Generate the P1 (long-lead, consigned silicon) order for the AERIS-10N first article.

Input : 10_Build/BOM_consolidated.csv (from build_bom.py)
Output: 10_Build/order/P1_ORDER.csv            master list, one row per MPN
        10_Build/order/P1_digikey_upload.csv   DigiKey BOM Manager / cart upload
        10_Build/order/P1_mouser_upload.csv    Mouser BOM tool upload
        10_Build/order/P1_ORDER.md             summary for review before buying

Quantities = per-board BOM qty (10N scope: main 1, synth 1, antenna 1) + spares.
Prices are planning estimates (qty 1-25 USD) from listings checked 2026-11-30.
Re-check stock and price in the distributor cart before submitting.
"""
import csv
from pathlib import Path

OUT = Path(__file__).resolve().parent
ORD = OUT / "order"

# MPN: (manufacturer, description, spares, preferred source, alt source, est unit USD, price basis, flags)
CAT = {
    "ADTR1107ACCZ":        ("Analog Devices", "6-18 GHz front end (LNA/PA/TR switch)", 2, "DigiKey", "Richardson RFPD", 206.05, "DigiKey cart 2026-12-01", "BACKORDER: 11 due 2026-12-29, 7 due 2027-02-22"),
    "ADAR1000ACCZN":       ("Analog Devices", "8-16 GHz 4-ch beamformer", 1, "RFQ: Richardson RFPD / ADI direct / Arrow / Avnet", "-", 191.0, "no listing at DigiKey or Mouser 2026-12-01; Richardson 0 stock, quote required", "BLOCKER: no source yet"),
    "ADF4382ABCCZ":        ("Analog Devices", "Microwave synthesizer w/ VCO (LO)", 1, "DigiKey", "Richardson RFPD", 329.30, "DigiKey cart 2026-12-01 (364 stock)", "A suffix confirmed"),
    "AD9484BCPZ-500":      ("Analog Devices", "8-bit 500 MSPS ADC", 1, "DigiKey", "ADI direct", 110.95, "DigiKey cart 2026-12-01 (65 stock)", ""),
    "XC7A50T-2FTG256I":    ("AMD", "Artix-7 50T FPGA, FTG256", 0, "DigiKey", "Mouser ($124.72, 146 due 2027-01-11)", 100.33, "DigiKey cart 2026-12-01", "BLOCKER: DigiKey backorder due 2027-07-23 (52 wk); see FPGA options in order/P1_STATUS.md"),
    "AD9523BCPZ":          ("Analog Devices", "14-output clock generator, VCO 3.6-4.0 GHz", 2, "DigiKey", "ADI direct", 29.15, "DigiKey cart 2026-12-01", "BACKORDER due 2027-01-25; DigiKey shows Active; not the -1"),
    "LTC5552IUDB#TRMPBF":  ("Analog Devices", "3-20 GHz double-balanced mixer", 1, "DigiKey", "Mouser", 67.00, "DigiKey cart 2026-12-01 (1,648 stock)", ""),
    "AD8352ACPZ-R7":       ("Analog Devices", "Differential ADC driver", 1, "DigiKey", "Mouser", 13.11, "DigiKey cart 2026-12-01", "1 now, 2 due 2026-12-02"),
    "AD9708ARZ":           ("Analog Devices", "8-bit 125 MSPS TxDAC (SOIC-28), RoHS version of obsolete AD9708AR", 1, "DigiKey", "Mouser", 16.82, "DigiKey 2026-12-01 (45 stock)", "replaces obsolete AD9708AR (E11)"),
    "M3SWA2-34DR+":        ("Mini-Circuits", "SPDT RF switch DC-30 GHz (Mouser)", 3, "Mouser", "Mini-Circuits direct / DigiKey", 37.89, "Mouser cart 2026-12-01 (2,601 stock); 20 pcs cheaper than 19", "qty 20 = price break"),
    "EP4RKU+":             ("Mini-Circuits", "Power splitter/combiner", 1, "Mouser or DigiKey (check)", "Mini-Circuits direct MOQ 20 @ $54.95", 54.95, "Mini-Circuits 2026-12-01", "avoid MOQ 20 ($1,099); find small-qty distributor stock"),
    "MTX2-143+":           ("Mini-Circuits", "RF transformer/balun (LO outputs)", 16, "Mini-Circuits direct", "DigiKey", 3.24, "Mini-Circuits 2026-12-01 (8,370 stock)", "MOQ 20 ($64.80 total)"),
    "142-0731-211":        ("Cinch Connectivity (Johnson)", "SMA jack, vertical PCB (SMD centre pin, 4 TH ground legs), 50 ohm", 6, "DigiKey", "Mouser", 16.39, "DigiKey cart 2026-12-01 (201 stock)", "matches .brd footprint 1420731211"),
    "CJT-T-P-HH-ST-TH1":   ("Samtec", "Twinax jack 100 ohm, TH", 1, "DigiKey", "Samtec direct", 27.68, "DigiKey cart 2026-12-01", "mates with Samtec C28S cable (P3)"),
    "CVHD-950-50.000":     ("Crystek", "50 MHz VCXO, 3.3 V CMOS", 1, "Mouser (check) else DigiKey backorder", "DigiKey 744-1770-ND, 0 stock, date past due", 24.48, "DigiKey 2026-12-01", "OPEN: no firm stock"),
    "ECOC-2522-100.000-3HC": ("ECS Inc", "100 MHz OCXO, 3.3 V CMOS, +/-30 ppb, -40..+75 C", 0, "ECS sample / Mouser / -3GC or -3FC variant (check)", "DigiKey: MOQ 30 @ $127.31, 21 wk", 127.31, "DigiKey 2026-12-01", "OPEN: avoid MOQ 30 ($3,819)"),
    "AT93C46A-10SI-2.7":   ("Microchip (Atmel)", "1 Kbit Microwire EEPROM, SOIC-8 (FT2232H config)", 1, "DigiKey", "Mouser", 1.0, "price not captured", "replaces unlisted -10SQ variant (E12)"),
}

def main():
    ORD.mkdir(exist_ok=True)
    rows = [r for r in csv.DictReader(open(OUT / "BOM_consolidated.csv"))
            if r["supply"].startswith("CONSIGN") and r["scope"] != "10E only"]
    agg = {}
    for r in rows:
        a = agg.setdefault(r["mpn_to_order"], {"qty": 0, "refs": []})
        a["qty"] += int(r["qty_per_board"])
        a["refs"].append(f"{r['board']}:{r['refdes']}")
    missing = [m for m in agg if m not in CAT]
    assert not missing, f"no catalog entry for {missing}"

    master, total = [], 0.0
    for mpn, a in sorted(agg.items(), key=lambda kv: -CAT[kv[0]][5] * kv[1]["qty"]):
        mfr, desc, spare, src, alt, unit, basis, flags = CAT[mpn]
        q = a["qty"] + spare
        ext = round(unit * q, 2); total += ext
        master.append({"MPN": mpn, "Manufacturer": mfr, "Description": desc,
                       "Qty_build": a["qty"], "Spares": spare, "Qty_order": q,
                       "Source": src, "Alt_source": alt, "Est_unit_USD": unit,
                       "Est_ext_USD": ext, "Price_basis": basis, "Flags": flags,
                       "Used_on": " | ".join(a["refs"])})
    with open(ORD / "P1_ORDER.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(master[0])); w.writeheader(); w.writerows(master)
    for dist, fname in (("DigiKey", "P1_digikey_upload.csv"), ("Mouser", "P1_mouser_upload.csv")):
        with open(ORD / fname, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["Manufacturer Part Number", "Manufacturer", "Quantity", "Customer Reference"])
            for m in master:
                if m["Source"] == dist:
                    w.writerow([m["MPN"], m["Manufacturer"], m["Qty_order"], "AERIS-10N P1"])
    # summary
    lines = ["# P1 order: consigned silicon, AERIS-10N first article", "",
             "Generated by `p1_order.py` from `BOM_consolidated.csv`. Planning prices only; **re-check stock and price in each cart before submitting.**", "",
             "| MPN | Qty (build+spare) | Source | Est. ext USD | Flags |", "|---|---|---|---|---|"]
    for m in master:
        lines.append(f"| {m['MPN']} | {m['Qty_order']} ({m['Qty_build']}+{m['Spares']}) | {m['Source']} | {m['Est_ext_USD']:,.0f} | {m['Flags']} |")
    by = {}
    for m in master: by[m["Source"]] = by.get(m["Source"], 0) + m["Est_ext_USD"]
    lines += ["", f"**Estimated total: ${total:,.0f}** (" + ", ".join(f"{k} ${v:,.0f}" for k, v in sorted(by.items(), key=lambda kv: -kv[1])) + ")", "",
              "## Buy in this order", "",
              "1. **Long-lead / stock-risk first** (today): XC7A50T-2FTG256I, AD9484BCPZ-500, ADAR1000ACCZN, ADF4382ABCCZ, AD9523BCPZ (NRND).",
              "2. ADTR1107ACCZ ×18. Largest spend; confirm a single date code for all 18 if DigiKey shows it.",
              "3. Everything else, in the same DigiKey cart (`P1_digikey_upload.csv`), the Mouser cart (`P1_mouser_upload.csv`), and one Mini-Circuits direct order (EP4RKU+, MTX2-143+).", "",
              "## Receiving and consignment rules", "",
              "- Authorized distributors only. No brokers for anything above $5.",
              "- Keep MSL parts sealed (moisture barrier bag with HIC and desiccant). Log lot/date code per MPN in `P1_ORDER.csv` on arrival.",
              "- Ship to PCBWay per board kit, labeled with the board name and the BOM refdes list (`Used_on` column). Keep the spares here.",
              "- `ECOC-2522-100.000-3HC` and `AT93C46A-10SQ-2.7` orderability is unverified. If either is unavailable, see Flags for the acceptable substitute, and update `build_bom.py`.", ""]
    (ORD / "P1_ORDER.md").write_text("\n".join(lines))
    print(f"{len(master)} MPNs, est total ${total:,.0f}; by source: { {k: round(v) for k, v in by.items()} }")

if __name__ == "__main__":
    main()
