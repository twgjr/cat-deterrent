#!/usr/bin/env python3
"""Symbol library access for the vendored KiCad 10 symbol files.

KiCad 10 ships one file per symbol.  Several library symbols are 'derived'
((extends "PARENT")); those carry no graphics or pins of their own, so they are
flattened here before being embedded into a schematic, exactly as eeschema
does when it caches the symbols.
"""

from __future__ import annotations

import copy
import os
import re

from ksexpr import child, children, is_node, parse, q, unq

HERE = os.path.dirname(os.path.abspath(__file__))
LIB_ROOT = os.path.join(HERE, "lib_symbols")


def _file_symbol(lib: str, name: str):
    path = os.path.join(LIB_ROOT, lib, name + ".kicad_sym")
    if not os.path.exists(path):
        raise FileNotFoundError(
            "symbol %s:%s missing - run hardware/tools/fetch_symbols.py" % (lib, name)
        )
    with open(path, "r", encoding="utf-8") as fh:
        tree = parse(fh.read())
    for item in tree[1:]:
        if is_node(item, "symbol") and unq(item[1]) == name:
            return copy.deepcopy(item)
    raise KeyError("symbol %s not found in %s" % (name, path))


def load_symbol(lib_id: str):
    """Return a flattened symbol node named 'lib:name'."""
    lib, name = lib_id.split(":", 1)
    node = _file_symbol(lib, name)
    ext = child(node, "extends")
    if ext is not None:
        parent_name = unq(ext[1])
        parent = load_symbol("%s:%s" % (lib, parent_name))
        merged = copy.deepcopy(parent)
        for item in merged:
            if is_node(item, "symbol"):
                unit_name = unq(item[1])
                if unit_name.startswith(parent_name + "_"):
                    item[1] = q(name + unit_name[len(parent_name):])
        child_props = {p[1]: p for p in children(node, "property")}
        seen = set()
        for idx, item in enumerate(merged):
            if is_node(item, "property") and item[1] in child_props:
                merged[idx] = copy.deepcopy(child_props[item[1]])
                seen.add(item[1])
        merged += [copy.deepcopy(p) for key, p in child_props.items() if key not in seen]
        merged = [item for item in merged if not is_node(item, "extends")]
        node = merged
    node[1] = q(lib_id)
    return node


def symbol_pins(node):
    """{unit: {pin_number: (sx, sy, angle, length)}}"""
    result = {}
    for unit_node in children(node, "symbol"):
        match = re.search(r"_(\d+)_(\d+)$", unq(unit_node[1]))
        if not match:
            continue
        unit = int(match.group(1))
        for pin in children(unit_node, "pin"):
            at = child(pin, "at")
            number = child(pin, "number")
            if at is None or number is None:
                continue
            length = child(pin, "length")
            result.setdefault(unit, {})[unq(number[1])] = (
                float(at[1]),
                float(at[2]),
                float(at[3]) if len(at) > 3 else 0.0,
                float(length[1]) if length is not None else 0.0,
            )
    return result


def symbol_properties(node):
    return {unq(p[1]): unq(p[2]) for p in children(node, "property") if len(p) > 2}


def load_embedded_symbol(path: str, name: str):
    """Pull an embedded (already cached) symbol out of an existing schematic."""
    with open(path, "r", encoding="utf-8") as fh:
        tree = parse(fh.read())
    libs = child(tree, "lib_symbols")
    if libs is None:
        raise KeyError("no lib_symbols in %s" % path)
    for item in children(libs, "symbol"):
        sym_name = unq(item[1])
        if sym_name == name or sym_name.endswith(":" + name):
            return copy.deepcopy(item)
    raise KeyError("symbol %s not embedded in %s" % (name, path))
