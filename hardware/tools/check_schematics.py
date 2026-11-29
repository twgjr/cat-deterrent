#!/usr/bin/env python3
"""Structural / connectivity checks for the generated schematics.

    python3 hardware/tools/check_schematics.py [--offline]

Checks performed:
  * every sheet parses
  * every placed lib_id is embedded in that sheet's lib_symbols
  * every component has a non-empty footprint (power symbols excepted)
  * every footprint exists in the KiCad 10 footprint libraries and carries a
    3D model (needs network unless --offline)
  * no two different nets are shorted through wiring/labels
  * every pin is either wired or explicitly marked no-connect
  * reference designators are unique across the design
  * passive footprints are at least 0805 (0603/0402/0201 rejected)
"""

from __future__ import annotations

import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ksexpr import child, children, parse, unq  # noqa: E402
from ksch import transform  # noqa: E402
from ksym import symbol_pins  # noqa: E402

BOARD = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                      "..", "main-board"))
SHEETS = ["microntroller.kicad_sch", "usbc.kicad_sch", "5v-supply.kicad_sch",
          "pan.kicad_sch", "pir.kicad_sch", "camera.kicad_sch", "wifi.kicad_sch"]
SMALL_PACKAGES = ("0201", "0402", "0603", "01005")
RAW = "https://gitlab.com/kicad/libraries/kicad-footprints/-/raw/master/"
GLOBAL_NETS = {
    "USB_DP", "USB_DM", "I2C1_SCL", "I2C1_SDA", "PD_ALERT", "PD_VBUS_EN",
    "PIR1_REL", "PIR2_REL", "PIR3_REL", "PIR4_REL", "PIR5_REL", "PIR_MOTION",
    "PAN_PWM", "PUMP1_PWM", "PUMP2_PWM", "MOTOR_ISENSE", "MOTOR_ISENSE_P",
    "MOTOR_FAULT", "DCMI_D0", "DCMI_D1", "DCMI_D2", "DCMI_D3", "DCMI_D4",
    "DCMI_D5", "DCMI_D6", "DCMI_D7", "DCMI_PIXCLK", "DCMI_HSYNC",
    "DCMI_VSYNC", "CAM_RESET", "CAM_PWDN", "I2C2_SCL", "I2C2_SDA",
    "WIFI_TX", "WIFI_RX", "WIFI_EN", "WIFI_BOOT",
}
NETLIST = {}


class UnionFind:
    def __init__(self):
        self.parent = {}

    def find(self, key):
        self.parent.setdefault(key, key)
        while self.parent[key] != key:
            self.parent[key] = self.parent[self.parent[key]]
            key = self.parent[key]
        return key

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[rb] = ra


def pt(x, y):
    return (round(float(x), 2), round(float(y), 2))


def footprint_model(footprint, cache):
    if footprint in cache:
        return cache[footprint]
    lib, name = footprint.split(":", 1)
    url = RAW + lib + ".pretty/" + name + ".kicad_mod"
    try:
        with urllib.request.urlopen(url, timeout=30) as resp:
            text = resp.read().decode("utf-8", "replace")
        cache[footprint] = (True if "3dshapes" in text else "no 3D model")
    except Exception as exc:  # pragma: no cover - network
        cache[footprint] = ("ERROR: %s" % exc)
    return cache[footprint]

def check_sheet(path, errors, warnings, refs, footprint_cache, offline):
    name = os.path.basename(path)
    with open(path, "r", encoding="utf-8") as fh:
        tree = parse(fh.read())
    libs = {unq(node[1]): node for node in children(child(tree, "lib_symbols"), "symbol")}

    uf = UnionFind()
    names = {}
    wires = []
    attach = set()

    def add_name(point, net):
        names.setdefault(point, set()).add(net)
        attach.add(point)

    pins_by_symbol = []
    for sym in children(tree, "symbol"):
        lib_id = unq(child(sym, "lib_id")[1])
        at = child(sym, "at")
        rot = int(round(float(at[3]))) if len(at) > 3 else 0
        unit = int(child(sym, "unit")[1]) if child(sym, "unit") else 1
        if lib_id not in libs:
            errors.append("%s: lib_id %s not embedded" % (name, lib_id))
            continue
        pins = symbol_pins(libs[lib_id])
        merged = dict(pins.get(0, {}))
        merged.update(pins.get(unit, {}))
        sx_at = float(at[1])
        sy_at = float(at[2])
        props = {unq(p[1]): unq(p[2]) for p in children(sym, "property") if len(p) > 2}
        ref = props.get("Reference", "?")
        value = props.get("Value", "")
        footprint = props.get("Footprint", "")
        refs.setdefault(ref, []).append((name, unit))
        is_power = lib_id.startswith("power:")
        if not is_power:
            if not footprint:
                errors.append("%s: %s has no footprint" % (name, ref))
            elif not offline:
                result = footprint_model(footprint, footprint_cache)
                if result is not True:
                    errors.append("%s: %s footprint %s -> %s"
                                  % (name, ref, footprint, result))
            if any(bad in footprint for bad in SMALL_PACKAGES):
                errors.append("%s: %s uses sub-0805 footprint %s" % (name, ref, footprint))
        positions = []
        for number, (sx, sy, _, _) in merged.items():
            dx, dy = transform(rot, sx, sy)
            point = pt(sx_at + dx, sy_at + dy)
            positions.append((number, point))
            attach.add(point)
            uf.find(point)
        pins_by_symbol.append((ref, is_power, value, positions))

    for wire in children(tree, "wire"):
        pts = [pt(p[1], p[2]) for p in children(child(wire, "pts"), "xy")]
        for p in pts:
            attach.add(p)
            uf.find(p)
        wires.append(pts)

    for label in children(tree, "label") + children(tree, "global_label"):
        at = child(label, "at")
        add_name(pt(at[1], at[2]), unq(label[1]))

    for ref, is_power, value, positions in pins_by_symbol:
        if is_power and value and value != "PWR_FLAG":
            for _, point in positions:
                add_name(point, value)

    for pts in wires:
        for index in range(len(pts) - 1):
            a, b = pts[index], pts[index + 1]
            if abs(a[0] - b[0]) > 0.01 and abs(a[1] - b[1]) > 0.01:
                warnings.append("%s: diagonal wire %s -> %s" % (name, a, b))
                uf.union(a, b)
                continue
            between = sorted(
                (p for p in attach
                 if min(a[0], b[0]) - 0.01 <= p[0] <= max(a[0], b[0]) + 0.01
                 and min(a[1], b[1]) - 0.01 <= p[1] <= max(a[1], b[1]) + 0.01),
                key=lambda p: (p[0] - a[0]) + (p[1] - a[1]))
            chain = [a] + [p for p in between if p not in (a, b)] + [b]
            for left, right in zip(chain, chain[1:]):
                uf.union(left, right)

    nets = {}
    for point, net_names in names.items():
        root = uf.find(point)
        nets.setdefault(root, set()).update(net_names)
    for root, net_names in nets.items():
        if len(net_names) > 1:
            errors.append("%s: short between %s" % (name, sorted(net_names)))

    nc_points = {pt(child(nc, "at")[1], child(nc, "at")[2])
                 for nc in children(tree, "no_connect")}
    owners = {}
    for ref, is_power, value, positions in pins_by_symbol:
        for number, point in positions:
            owners.setdefault(point, []).append("%s.%s" % (ref, number))
    for point, who in owners.items():
        if len(who) > 1:
            warnings.append("%s: pins sharing a coordinate %s -> %s"
                            % (name, point, who))
    for ref, is_power, value, positions in pins_by_symbol:
        if is_power:
            continue
        connected = set()
        for number, point in positions:
            if point in nc_points or uf.find(point) in nets:
                connected.add(number)
        missing = [n for n, p in positions if n not in connected]
        if missing:
            warnings.append("%s: %s unconnected pins %s" % (name, ref, missing))
        for number, point in positions:
            root = uf.find(point)
            if root in nets:
                for net in nets[root]:
                    NETLIST.setdefault(net, set()).add((name, ref, number))
    return nets

def main():
    offline = "--offline" in sys.argv
    errors, warnings, refs = [], [], {}
    footprint_cache = {}
    all_nets = {}
    for sheet in SHEETS:
        path = os.path.join(BOARD, sheet)
        if not os.path.exists(path):
            errors.append("%s missing" % sheet)
            continue
        nets = check_sheet(path, errors, warnings, refs, footprint_cache, offline)
        for net_names in nets.values():
            for net in net_names:
                all_nets.setdefault(net, set()).add(sheet)

    for ref, used in sorted(refs.items()):
        if ref.startswith("#PWR"):
            continue
        where = {entry[0] for entry in used}
        units = [entry[1] for entry in used]
        if len(where) > 1:
            errors.append("reference %s appears on several sheets: %s"
                          % (ref, sorted(where)))
        elif len(set(units)) != len(units):
            errors.append("reference %s reuses unit(s) %s on %s"
                          % (ref, units, sorted(where)[0]))

    for net in sorted(GLOBAL_NETS):
        where = all_nets.get(net, set())
        if len(where) < 2:
            warnings.append("global net %s only on %s" % (net, sorted(where) or "no sheet"))

    for net, nodes in sorted(NETLIST.items()):
        if len(nodes) < 2:
            warnings.append("net %s connects only %s" % (net, sorted(nodes)))

    print("footprints checked: %d" % len(footprint_cache))
    if "--netlist" in sys.argv:
        for net in sorted(NETLIST):
            refs = ", ".join("%s.%s" % (ref, pin) for _, ref, pin in sorted(NETLIST[net]))
            print("%-16s %s" % (net, refs))
    for line in errors:
        print("ERROR  " + line)
    for line in warnings[:80]:
        print("WARN   " + line)
    if len(warnings) > 80:
        print("... %d more warnings" % (len(warnings) - 80))
    print("\n%d error(s), %d warning(s)" % (len(errors), len(warnings)))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())


