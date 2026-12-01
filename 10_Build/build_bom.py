#!/usr/bin/env python3
"""Consolidate AERIS-10 upstream BOMs into one build BOM plus PCBWay upload packages.

Reads the upstream BOM/CPL/Gerber files under
"4_Schematics and Boards Layout/4_7_Production Files" (never modifies them) and writes:

  10_Build/BOM_consolidated.csv           one row per BOM line, all boards, with
                                          errata fixes, sourcing decision and price estimates
  10_Build/pcbway_upload/<board>/         corrected BOM (.xlsx), CPL copy, Gerber zip
  10_Build/bom_check_report.txt           qty vs refdes and CPL coverage checks

Run from anywhere:  python3 10_Build/build_bom.py
Requires: openpyxl
"""
import csv, re, shutil, zipfile
from pathlib import Path
import openpyxl

ROOT = Path(__file__).resolve().parents[1]
PROD = ROOT / "4_Schematics and Boards Layout" / "4_7_Production Files"
OUT = ROOT / "10_Build"
UP = OUT / "pcbway_upload"

# board key -> (gerber dir, bom file, gerber file prefix, variant scope, assemble qty first article)
BOARDS = {
    "main":    ("Gerber_Main_Board",    "BOM_Main_Board.xlsx",    "RADAR_Main_Board",          "10N+10E", 1),
    "synth":   ("Gerber_freq_synth",    "BOM_Freq_Synth.xlsx",    "Clocks_Freq_Synth_board",   "10N+10E", 1),
    "power":   ("Gerber_PowerBoard",    "BOM_Power_Board.xlsx",   "PowerBoard",                "10N+10E", 2),
    "antenna": ("Gerber_Patch_Antenna", "BOM_Patch_Antenna.xlsx", "Patch_Anetnna_16_8",        "10N",     0),
    "pa":      ("Gerber_PA",            "BOM_PA.xlsx",            "RF_PA",                     "10E only", 0),
}

# Parts we buy ourselves from authorized distributors and consign to PCBWay.
# Reason: high value, counterfeit risk via brokers, or upstream already consigned them.
CONSIGN = {
    "ADTR1107ACCZ", "ADAR1000ACCZN", "AD9484BCPZ-500", "AD9708AR", "XC7A50T-2FTG256I",
    "LTC5552IUDB#TRMPBF", "AD8352ACPZ-R7", "AD9523BCPZ", "ADF4382ABCCZ", "QPA2962",
    "M3SWA2-34DR+", "EP4RKU+", "MTX2-143+", "142-0731-211", "AT93C46A-10SQ-2.7",
    "CVHD-950-50.000", "ECOC-2522-100.000-3HC", "CJT-T-P-HH-ST-TH1",
}

# Unit price estimates, USD, qty 1-25, from distributor listings found 2026-11-30.
# These are planning numbers only. Re-quote before committing money.
PRICE = {
    "ADTR1107ACCZ":       (145.0, "DigiKey USD listing ~$137-148"),
    "ADAR1000ACCZN":      (191.0, "Octopart/DigiKey $191; other distributors far higher"),
    "ADF4382ABCCZ":       (270.0, "Richardson $215 (0 stock) / DigiKey $272-316"),
    "AD9484BCPZ-500":     (90.0,  "Octopart $73; DigiKey EU ~EUR86"),
    "XC7A50T-2FTG256I":   (90.0,  "DigiKey EU ~EUR78-85; Avnet $88"),
    "QPA2962":            (613.0, "Qorvo store $612.95 (1-24)"),
}
# Rough placeholders where no live price was pulled (flagged UNVERIFIED in the CSV).
PRICE_ROUGH = {
    "AD9523BCPZ": 75, "LTC5552IUDB#TRMPBF": 30, "AD8352ACPZ-R7": 15, "AD9708AR": 12,
    "M3SWA2-34DR+": 15, "EP4RKU+": 10, "MTX2-143+": 8, "142-0731-211": 7,
    "CVHD-950-50.000": 40, "ECOC-2522-100.000-3HC": 60, "CJT-T-P-HH-ST-TH1": 25,
    "STM32F746ZGT7": 18, "FT2232HQ": 6, "MT25QL01GBBB8E12-0AUT": 15, "DAC5578SRGET": 6,
    "ADS7830IPWR": 4, "INA241A3IDGKR": 3, "OPA4703EA/250": 6, "AT93C46A-10SQ-2.7": 1,
    "TPS562208DDCT": 1, "ADM7151ACPZ-04-R7": 6, "TPS7A8300RGRR": 5, "LM2662MX/NOPB": 2,
}

# Errata: (board, mpn_upstream or None, match on value) -> correction
def apply_errata(board, row):
    mpn, val, refs = row["mpn_upstream"], row["value"], row["refdes_list"]
    notes, fixed = [], mpn
    n = len(set(refs))
    if n != row["qty_upstream"]:
        notes.append(f"QTY: upstream says {row['qty_upstream']}, refdes list has {n} unique; using {n}")
    if len(refs) != n:
        notes.append("Duplicate refdes in upstream line (" + ",".join(sorted({r for r in refs if refs.count(r) > 1})) + ")")
    if board == "main" and mpn == "10118192-0002LF":
        fixed = "UX60SC-MB-5ST (Hirose) or PCBWay-proposed equivalent; must fit 32005-201 land pattern"
        notes.append("E1: upstream 10118192-0002LF is MICRO-USB; footprint is MINI-USB-B 32005-201 "
                     "(5 pads 0.8 mm pitch, 4 SMD shell tabs at y=+/-4.45 mm, 2 NPTH posts 0.9 mm at 4.4 mm spacing). "
                     "Candidate not yet checked against its drawing: PCBWay DFA or operator must confirm fit before placement")
    if board == "pa" and mpn == "WSL2816R1000FEH":
        fixed = "WSL2816R0050FEA (5 mOhm; confirm PN at distributor)"
        notes.append("E2 RESOLVED: use 5 mOhm. Upstream MPN is 100 mOhm; at the 1.68 A Idq target that is "
                     "8.4 V at the INA241A3 (G=50) output, i.e. saturated. 5 mOhm gives 0.42 V at target, 0.71 V at 2.85 A max")
    if board == "main" and mpn == "AD9708AR":
        fixed = "AD9708ARZ"
        notes.append("E11: AD9708AR is obsolete (DigiKey, 2026-12-01). AD9708ARZ is the RoHS (Z) version, "
                     "same die and SOIC-28 footprint")
    if board == "main" and mpn == "AT93C46A-10SQ-2.7":
        fixed = "93LC46B-I/SN"
        notes.append("E12: AT93C46A-10SQ/-10SI are obsolete (DigiKey 2026-12-01). 93LC46B-I/SN is a fixed-x16 "
                     "1 Kbit Microwire EEPROM, SOIC-8, pins 6/7 NC. The .brd leaves IC1 pins 6 (ORG) and 7 unconnected, "
                     "so an ORG-selectable part (93AA46C, 93LC46C) must NOT be used")
    if board == "pa" and mpn == "5113":
        fixed = "RC0402JR-070RL"
        notes.append("Upstream MPN 5113 is a Keystone test point, not a 0402 0R resistor")
    if board == "power" and mpn == "RK73H2ATTD2372F":
        notes.append("E6: value 23.4k, MPN 23.7k. R49 sets U30 ADM7151 (+5V0_LO, ADF4382 V5): 5.01 V -> 5.06 V, "
                     "inside 4.75-5.25 V. Accept MPN")
    if board == "power" and mpn == "CRCW080532K4FKEAHP":
        notes.append("E6: value 32.2k, MPN 32.4k. Six TPS562208 3.3 V rails: 3.241 V -> 3.256 V. Accept MPN")
    if board == "main" and "C352" in refs and refs.count("C352") > 1:
        refs[:] = [r for r in dict.fromkeys(refs)] + ["C353"]
        notes.append("E5: duplicate C352 replaced by C353 (0.1 uF, +5V0_0 AD8352 decoupling; on the .brd, missing from upstream BOM)")
    if board == "main" and mpn == "CM03X5R475M06AH055":
        notes.append("E9: .brd value says 47 uF on 0201 pads (C17/C55/C176 +3V3_FPGA, C285 +1V8_FPGA). 47 uF does not exist in 0201; "
                     "4.7 uF is correct. Note X5R 6.3 V 0201 retains roughly 1-2 uF at 3.3 V bias")
    if board == "main" and mpn in ("MLASU063SCG101JFNA01", "GRM0335C1H111GA01D", "MLG0603PR11JTD25",
                                   "GJM0335C1E330JB01D", "LQP03TNR16H02D", "CE0603M-51NH", "RC0201FR-075R1L"):
        notes.append("E10: nearest-standard value for a simulated filter/termination value; checked by simulation, "
                     "DAC LPF -3 dB 60.0 -> 58.0 MHz (chirp 10-30 MHz unaffected), IF BPF in-band loss change <=0.6 dB. Accept")
    if board == "antenna" and mpn == "142-0731-211":
        notes.append("Upstream qty 11 but 16 feed connectors (J1-J17); order 16")
    if board == "synth" and mpn == "ECOC-2522-100.000-3HC":
        fixed = "ECOC-2522-100.000-3FC"
        notes.append("E7 REVISED 2026-12-01: -3HC not stocked anywhere (21 wk, MOQ up to 30). Use -3FC "
                     "(+/-5 ppb, 0..+50 C; the upstream power sheet's choice), in stock at DigiKey/Mouser. "
                     "Revisit -3HC before any outdoor (<0 C) deployment. Previous note: keep -3HC (+/-30 ppb, -40..+75 C). Power sheet's -3FC is +/-5 ppb but only 0..+50 C; "
                     "reference error is common to both LOs, ADC and DAC, so wide temperature range matters more")
    return fixed, notes

def read_bom(board):
    gdir, bom, _, scope, _ = BOARDS[board]
    ws = openpyxl.load_workbook(PROD / gdir / bom, data_only=True).active
    rows = list(ws.iter_rows(values_only=True))
    out = []
    for r in rows[1:]:
        if r[0] is None:
            continue
        refs = [x.strip() for x in str(r[4] or "").split(",") if x.strip()]
        mpn = str(r[6]).strip() if r[6] else ""
        remarks = " ".join(str(c) for c in r[7:] if c) if len(r) > 7 else ""
        dnp = ("Do Not Put" in mpn) or ("DNP" in remarks) or ("Not a component" in mpn)
        out.append(dict(board=board, scope=scope, qty_upstream=int(r[0]), value=str(r[1] or "").strip(),
                        device=str(r[2] or ""), package=str(r[3] or ""), refdes_list=refs,
                        mpn_upstream=mpn, dnp=dnp, remarks=remarks))
    return out

# Two-pass main board assembly (order/P1_STATUS.md): pass 1 leaves the RF
# front end unplaced; pass 2 places it when the ADAR1000s arrive.
PASS2_MAIN = {"ADAR1000ACCZN", "ADTR1107ACCZ"}

def classify(mpn):
    base = mpn.split(" ")[0]
    if base in CONSIGN:
        return "CONSIGN (we buy, ship to PCBWay)"
    return "PCBWay turnkey"

def main():
    UP.mkdir(parents=True, exist_ok=True)
    rows, report = [], []
    for board, (gdir, _, prefix, scope, asm_qty) in BOARDS.items():
        bom = read_bom(board)
        # CPL coverage
        cpl_ws = openpyxl.load_workbook(PROD / gdir / "CPL.xlsx", data_only=True).active
        cpl = {str(r[0]).strip() for r in list(cpl_ws.iter_rows(values_only=True))[1:] if r[0]}
        bom_refs = {x for b in bom if not b["dnp"] for x in b["refdes_list"]}
        missing = sorted(bom_refs - cpl)
        report.append(f"[{board}] BOM placed refdes={len(bom_refs)}  CPL entries={len(cpl)}  "
                      f"in BOM not in CPL={len(missing)} {missing[:20]}")
        wb = openpyxl.Workbook(); ws = wb.active; ws.title = "BOM"
        ws.append(["Item #", "Designator", "Qty", "Manufacturer Part Number", "Value/Description",
                   "Package", "Type", "Supply", "Notes"])
        item = 0
        p2 = None
        if board == "main":
            wb2 = openpyxl.Workbook(); p2 = wb2.active; p2.title = "BOM_pass2"
            p2.append(["Item #", "Designator", "Qty", "Manufacturer Part Number", "Value/Description",
                       "Package", "Type", "Supply", "Notes"])
        for b in bom:
            fixed, notes = apply_errata(board, b)
            qty = len(dict.fromkeys(b["refdes_list"]))
            base = fixed.split(" ")[0]
            supply = "DNP" if b["dnp"] else classify(b["mpn_upstream"])
            if base in PRICE:
                unit, src = PRICE[base]
            elif base in PRICE_ROUGH:
                unit, src = PRICE_ROUGH[base], "UNVERIFIED rough estimate"
            else:
                unit, src = None, ""
            ext = round(unit * qty, 2) if unit is not None else ""
            for n in notes:
                report.append(f"[{board}] {b['value'] or b['device']} {b['mpn_upstream']}: {n}")
            rows.append(dict(board=board, scope=scope, qty_per_board=qty,
                             refdes=",".join(dict.fromkeys(b["refdes_list"])), value=b["value"],
                             device=b["device"], package=b["package"], mpn_upstream=b["mpn_upstream"],
                             mpn_to_order=fixed, supply=supply, unit_usd_est=unit if unit is not None else "",
                             ext_usd_per_board=ext, price_source=src, flags=" | ".join(notes)))
            if not b["dnp"]:
                item += 1
                tht = any(k in b["package"].upper() for k in ["1420731211", "22-23", "AK300", "CJTT", "2X0", "MA10"])
                row = [item, ",".join(dict.fromkeys(b["refdes_list"])), qty, fixed, b["value"] or b["device"],
                       b["package"], "THT" if tht else "SMD",
                       "Customer supplied (consigned)" if supply.startswith("CONSIGN") else "PCBWay source",
                       " | ".join(notes)]
                if p2 is not None and base in PASS2_MAIN:
                    p2.append(row[:])
                    row[7] = "DNP in pass 1 (placed in pass 2)"
                    row[8] = ("PASS 2: do not place now; pads must stay clean and unsoldered. " + row[8]).strip()
                ws.append(row)
        bd = UP / board; bd.mkdir(exist_ok=True)
        wb.save(bd / f"BOM_{board}_corrected.xlsx")
        if p2 is not None:
            wb2.save(bd / "BOM_main_pass2_RF_frontend.xlsx")
        shutil.copy(PROD / gdir / "CPL.xlsx", bd / f"CPL_{board}.xlsx")
        with zipfile.ZipFile(bd / f"Gerber_{board}.zip", "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted((PROD / gdir).iterdir()):
                if f.is_file() and f.suffix.lower() not in (".xlsx", ".csv") and "BOM" not in f.name:
                    z.write(f, f.name)
    with open(OUT / "BOM_consolidated.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    (OUT / "bom_check_report.txt").write_text("\n".join(report) + "\n")
    # summary
    tot = {}
    for r in rows:
        if r["ext_usd_per_board"] != "" and r["supply"].startswith("CONSIGN"):
            tot[r["board"]] = tot.get(r["board"], 0) + r["ext_usd_per_board"]
    print("Consigned parts, est USD per board:", {k: round(v) for k, v in tot.items()})
    print("\n".join(report))

if __name__ == "__main__":
    main()
