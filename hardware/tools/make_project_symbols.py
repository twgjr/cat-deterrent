#!/usr/bin/env python3
"""Create the project-local symbols that the KiCad libraries do not provide.

Currently only IRLR540N (the DPAK version of the IRL540N that is in the
Digi-Key cart) - it is derived from the library's IRF540N (same TO-220/DPAK
pinout, G-D-S) with corrected parameters.

Run after fetch_symbols.py:

    python3 hardware/tools/make_project_symbols.py
"""

from __future__ import annotations

import os

from ksexpr import child, children, dump, is_node, q, unq
from ksym import LIB_ROOT, load_symbol

PROJECT_LIB = "cat_deterrent"
HERE = os.path.dirname(os.path.abspath(__file__))


def make_irlr540n():
    node = load_symbol("Transistor_FET:IRF540N")
    node[1] = q("IRLR540N")
    for item in node:
        if is_node(item, "symbol"):
            name = unq(item[1])
            if name.startswith("IRF540N_"):
                item[1] = q("IRLR540N" + name[len("IRF540N"):])
    replacements = {
        "Value": "IRLR540N",
        "Footprint": "Package_TO_SOT_SMD:TO-252-2",
        "Datasheet": "https://www.infineon.com/dgdl/irlr540npbf.pdf",
        "Description": ("100V Vds, 36A Id, logic level N-Channel MOSFET, DPAK (TO-252) - "
                        "surface-mount equivalent of the IRL540NPBF in the Digi-Key cart"),
        "ki_fp_filters": "TO?252*",
    }
    for item in node:
        if is_node(item, "property") and unq(item[1]) in replacements:
            item[2] = q(replacements[unq(item[1])])
    out_dir = os.path.join(LIB_ROOT, PROJECT_LIB)
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "IRLR540N.kicad_sym")
    body = dump(node, 1)
    text = "".join([
        "(kicad_symbol_lib\n",
        "\t(version 20251024)\n",
        '\t(generator "cat-deterrent tools")\n',
        '\t(generator_version "10.0")\n',
        body + "\n",
        ")\n",
    ])
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    print("wrote", path)

    # also publish a single-file library inside the project so eeschema can
    # resolve cat_deterrent:* when the user edits the schematic
    project_lib = os.path.normpath(os.path.join(HERE, "..", "main-board", "lib"))
    os.makedirs(project_lib, exist_ok=True)
    merged = os.path.join(project_lib, PROJECT_LIB + ".kicad_sym")
    with open(merged, "w", encoding="utf-8") as fh:
        fh.write(text)
    print("wrote", merged)


if __name__ == "__main__":
    make_irlr540n()
