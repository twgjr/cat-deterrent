#!/usr/bin/env python3
"""Generate the cat-deterrent main board schematics.

    python3 hardware/tools/gen_schematics.py

Writes the seven hierarchical sheets listed in design.SHEETS.  The top level
sheet (main-board.kicad_sch) and the PCB file are never touched.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import design  # noqa: E402


def builders():
    from sheet_io import build_camera, build_pan, build_pir, build_wifi
    from sheet_power import build_power, build_usbc
    return [
        design.build_mcu,
        build_usbc,
        build_power,
        build_pan,
        build_pir,
        build_camera,
        build_wifi,
    ]


def main():
    only = sys.argv[1:] or None
    for builder in builders():
        key = builder.__name__.replace("build_", "")
        if only and key not in only:
            continue
        sheet = builder()
        print("wrote %s (%d items, %d refs)"
              % (sheet.write(), len(sheet.items), len(sheet.refs)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
