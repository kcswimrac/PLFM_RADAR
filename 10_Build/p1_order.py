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
    "ADTR1107ACCZ":        ("Analog Devices", "6-18 GHz front end (LNA/PA/TR switch)", 2, "DigiKey", "Richardson RFPD", 145.0, "DigiKey USD ~$137-148", ""),
    "ADAR1000ACCZN":       ("Analog Devices", "8-16 GHz 4-ch beamformer", 1, "DigiKey", "Richardson RFPD / ADI direct", 191.0, "DigiKey/Octopart $191; others $430-600", "STOCK-RISK"),
    "ADF4382ABCCZ":        ("Analog Devices", "Microwave synthesizer w/ VCO (LO)", 1, "DigiKey", "Richardson RFPD", 272.0, "DigiKey $272 @10, $316 @1", "LONG-LEAD 10 wk; confirm A suffix (not ADF4382BCCZ)"),
    "AD9484BCPZ-500":      ("Analog Devices", "8-bit 500 MSPS ADC", 1, "DigiKey", "ADI direct", 90.0, "Octopart $73; DigiKey EU ~EUR86", "STOCK-RISK (0 stock at several); LONG-LEAD 10 wk"),
    "XC7A50T-2FTG256I":    ("AMD", "Artix-7 50T FPGA, FTG256", 0, "DigiKey", "Avnet", 90.0, "DigiKey EU ~EUR78-85; Avnet $88", "LONG-LEAD (40 wk factory if stock runs out)"),
    "AD9523BCPZ":          ("Analog Devices", "14-output clock generator, VCO 3.6-4.0 GHz", 2, "DigiKey", "ADI direct", 25.0, "DigiKey USD $25.43 @1", "NRND (Octopart); firmware needs AD9523 not AD9523-1 (VCO 3.6 GHz)"),
    "LTC5552IUDB#TRMPBF":  ("Analog Devices", "3-20 GHz double-balanced mixer", 1, "DigiKey", "Mouser", 50.0, "DigiKey EUR ~44 (TRMPBF); US TRPBF $52.83", "cut tape from mini-reel OK"),
    "AD8352ACPZ-R7":       ("Analog Devices", "Differential ADC driver", 1, "DigiKey", "Mouser", 10.4, "Findchips DigiKey $7.48-10.39", ""),
    "AD9708AR":            ("Analog Devices", "8-bit 125 MSPS TxDAC (SOIC-28)", 1, "DigiKey", "Mouser", 12.0, "UNVERIFIED", "verify active/stock"),
    "M3SWA2-34DR+":        ("Mini-Circuits", "SPDT RF switch DC-34 GHz", 2, "Mouser", "Mini-Circuits direct / DigiKey", 35.0, "Mouser $34.97 @1 (699 stock); DigiKey $43 (11 wk)", ""),
    "EP4RKU+":             ("Mini-Circuits", "Power splitter/combiner", 1, "Mini-Circuits direct", "DigiKey", 10.0, "UNVERIFIED", ""),
    "MTX2-143+":           ("Mini-Circuits", "RF transformer/balun (LO outputs)", 1, "Mini-Circuits direct", "DigiKey", 8.0, "UNVERIFIED", ""),
    "142-0731-211":        ("Cinch Connectivity (Johnson)", "SMA jack, PCB edge/TH, 50 ohm", 6, "DigiKey", "Mouser", 7.0, "UNVERIFIED", ""),
    "CJT-T-P-HH-ST-TH1":   ("Samtec", "Twinax jack 100 ohm, TH", 1, "DigiKey", "Samtec direct", 25.0, "UNVERIFIED", "mates with Samtec C28S cable (P3)"),
    "CVHD-950-50.000":     ("Crystek", "50 MHz VCXO, 3.3 V CMOS", 1, "DigiKey", "Mouser (note: CVHD-950X is a different part)", 22.0, "DigiKey ~EUR20.58 @1 (315 stock)", ""),
    "ECOC-2522-100.000-3HC": ("ECS Inc", "100 MHz OCXO, 3.3 V CMOS, +/-30 ppb, -40..+75 C", 0, "DigiKey", "Mouser / ECS direct", 60.0, "UNVERIFIED", "orderability of 100 MHz -3HC not confirmed; -3GC (+/-10 ppb, -20..+70 C) acceptable fallback"),
    "AT93C46A-10SQ-2.7":   ("Microchip (Atmel)", "1 Kbit Microwire EEPROM (FT2232H config)", 1, "DigiKey", "Mouser", 1.0, "UNVERIFIED", "may be obsolete; FT2232H needs 93C46-class x16 Microwire EEPROM"),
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
