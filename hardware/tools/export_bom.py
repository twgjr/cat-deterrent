#!/usr/bin/env python3
"""Extract a grouped bill of materials from the generated schematics.

    python3 hardware/tools/export_bom.py

Writes docs/bom.md.  KiCad's own BOM export (Tools > Generate BOM) produces the
ordering file; this markdown version is only here so the repository documents
itself.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ksexpr import child, children, parse, unq  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.normpath(os.path.join(HERE, "..", "main-board"))
DOCS = os.path.normpath(os.path.join(HERE, "..", "..", "docs"))
SHEETS = [
    ("Microcontroller", "microntroller.kicad_sch"),
    ("USB-C PD", "usbc.kicad_sch"),
    ("5V / 3V3 supply", "5v-supply.kicad_sch"),
    ("Pan + pumps", "pan.kicad_sch"),
    ("PIR interface", "pir.kicad_sch"),
    ("Camera FPC", "camera.kicad_sch"),
    ("WiFi", "wifi.kicad_sch"),
]


def collect():
    rows = []
    for title, filename in SHEETS:
        with open(os.path.join(BOARD, filename), "r", encoding="utf-8") as fh:
            tree = parse(fh.read())
        for sym in children(tree, "symbol"):
            props = {unq(p[1]): unq(p[2]) for p in children(sym, "property") if len(p) > 2}
            ref = props.get("Reference", "?")
            if ref.startswith("#PWR"):
                continue
            rows.append(dict(sheet=title, ref=ref, value=props.get("Value", ""),
                             footprint=props.get("Footprint", ""),
                             mpn=props.get("MPN", ""), dk=props.get("DigiKey", "")))
    return rows


def sort_key(ref):
    head = "".join(ch for ch in ref if ch.isalpha())
    tail = "".join(ch for ch in ref if ch.isdigit())
    return (head, int(tail) if tail else 0)


def main():
    rows = collect()
    grouped = {}
    for row in rows:
        key = (row["value"], row["footprint"], row["mpn"], row["dk"])
        grouped.setdefault(key, []).append(row)

    lines = ["# Bill of materials", "",
             "Generated from the schematics by `hardware/tools/export_bom.py`.",
             "Passive values are 0805 (1206 where marked); see "
             "[bom-gaps.md](bom-gaps.md) for the parts that are not in the "
             "Digi-Key wish list.", "",
             "| Qty | References | Value | Package | MPN | Digi-Key |",
             "| --- | --- | --- | --- | --- | --- |"]
    for key in sorted(grouped, key=lambda k: (k[1], k[0])):
        unique = {r["ref"] for r in grouped[key]}
        refs = ", ".join(sorted(unique, key=sort_key))
        value, footprint, mpn, dk = key
        lines.append("| %d | %s | %s | %s | %s | %s |"
                     % (len(unique), refs, value, footprint.split(":")[-1],
                        mpn or "-", dk or "-"))
    lines += ["", "## Per-sheet detail", ""]
    for title, _ in SHEETS:
        lines.append("### %s" % title)
        lines.append("")
        lines.append("| Ref | Value | Footprint |")
        lines.append("| --- | --- | --- |")
        for row in sorted((r for r in rows if r["sheet"] == title),
                          key=lambda r: sort_key(r["ref"])):
            lines.append("| %s | %s | %s |"
                         % (row["ref"], row["value"], row["footprint"].split(":")[-1]))
        lines.append("")
    os.makedirs(DOCS, exist_ok=True)
    out = os.path.join(DOCS, "bom.md")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("wrote %s (%d parts, %d BOM lines)" % (out, len(rows), len(grouped)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
