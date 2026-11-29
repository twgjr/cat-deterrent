#!/usr/bin/env python3
"""Vendor the KiCad 10 symbol definitions this project uses.

Run once (or when a new part is added):

    python3 hardware/tools/fetch_symbols.py

Symbols are written to hardware/tools/lib_symbols/<Library>/<Symbol>.kicad_sym
so that gen_schematics.py can embed them into the schematic files without
network access.  KiCad 10 ships one file per symbol
(<Library>.kicad_symdir/<Symbol>.kicad_sym); this script fetches those.
"""

from __future__ import annotations

import os
import sys
import urllib.request

RAW = "https://gitlab.com/kicad/libraries/kicad-symbols/-/raw/master/{lib}.kicad_symdir/{sym}.kicad_sym"

# (library, symbol) -- keep sorted, keep in sync with gen_schematics.py
SYMBOLS = [
    ("Amplifier_Operational", "LM2904"),      # parent of LM358
    ("Amplifier_Operational", "LM358"),
    ("Connector", "USB_C_Receptacle_USB2.0_16P"),
    ("Connector_Generic", "Conn_01x02"),
    ("Connector_Generic", "Conn_01x03"),
    ("Connector_Generic", "Conn_01x10"),
    ("Connector_Generic", "Conn_01x30"),
    ("Connector_Generic", "Conn_02x03_Odd_Even"),
    ("Device", "C"),
    ("Device", "C_Polarized"),
    ("Device", "Crystal"),
    ("Device", "D"),
    ("Device", "LED"),
    ("Device", "Polyfuse_Small"),
    ("Transistor_FET", "IRF540N"),            # template for the local IRLR540N (DPAK)
    ("Transistor_FET", "Q_NMOS_GSD"),         # parent of BSS138
    ("Device", "R"),
    ("Diode", "SB120"),                       # parent of SS34
    ("Diode", "SS34"),
    ("Power_Protection", "USBLC6-2P6"),       # parent of USBLC6-2SC6
    ("Power_Protection", "USBLC6-2SC6"),
    ("RF_Module", "ESP32-C6-MINI-1"),
    ("Regulator_Linear", "AP1117-15"),        # parent of LD1117S33TR_SOT223
    ("Regulator_Linear", "LD1117S33TR_SOT223"),
    ("Switch", "SW_Push"),
    ("Transistor_FET", "AO3401A"),
    ("Transistor_FET", "BSS138"),
    ("Transistor_FET", "BUZ11"),              # parent of IRF540N
    ("Transistor_FET", "TP0610T"),            # parent of AO3401A
    ("power", "+3V3"),
    ("power", "+5V"),
    ("power", "GND"),
    ("power", "PWR_FLAG"),
    ("power", "VBUS"),
]

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, "lib_symbols")


def main() -> int:
    failures = []
    for lib, sym in SYMBOLS:
        out_dir = os.path.join(DEST, lib)
        out_file = os.path.join(out_dir, sym + ".kicad_sym")
        if os.path.exists(out_file) and "--force" not in sys.argv:
            print("cached  %s:%s" % (lib, sym))
            continue
        url = RAW.format(lib=lib, sym=sym)
        try:
            with urllib.request.urlopen(url, timeout=60) as resp:
                data = resp.read()
        except Exception as exc:  # pragma: no cover - network
            print("FAILED  %s:%s (%s)" % (lib, sym, exc))
            failures.append((lib, sym))
            continue
        os.makedirs(out_dir, exist_ok=True)
        with open(out_file, "wb") as fh:
            fh.write(data)
        print("fetched %s:%s (%d bytes)" % (lib, sym, len(data)))
    if failures:
        print("\n%d symbol(s) could not be fetched: %s" % (len(failures), failures))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
