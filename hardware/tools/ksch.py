#!/usr/bin/env python3
"""KiCad 10 schematic writer (symbol placement, wiring, output).

Pin position maths mirrors KiCad's TRANSFORM matrices:

    rot   0 : (sx, sy) -> ( X + sx, Y - sy )
    rot  90 : (sx, sy) -> ( X - sy, Y - sx )
    rot 180 : (sx, sy) -> ( X - sx, Y + sy )
    rot 270 : (sx, sy) -> ( X + sy, Y + sx )
"""

from __future__ import annotations

import math
import uuid

from ksexpr import child, dump, num, q, unq
from ksym import load_symbol, load_embedded_symbol, symbol_pins, symbol_properties

_NS = uuid.UUID("c1a7d0f4-7f5e-4b62-9d84-2d1a0f6b3c11")
_ROT = {0: (1, 0, 0, -1), 90: (0, -1, -1, 0), 180: (-1, 0, 0, 1), 270: (0, 1, 1, 0)}


def det_uuid(key: str) -> str:
    return str(uuid.uuid5(_NS, key))


def transform(rot: int, sx: float, sy: float):
    x1, y1, x2, y2 = _ROT[rot % 360]
    return (x1 * sx + y1 * sy, x2 * sx + y2 * sy)


class Placed:
    """A placed symbol; pin() returns the exact connection coordinate."""

    def __init__(self, sheet, lib_id, ref, value, footprint, at, rot, unit, pins):
        self.sheet = sheet
        self.lib_id = lib_id
        self.ref = ref
        self.value = value
        self.footprint = footprint
        self.at = at
        self.rot = rot % 360
        self.unit = unit
        self.pins = pins

    def table(self):
        """Pins for this unit, including the symbol's common (unit 0) pins."""
        merged = dict(self.pins.get(0, {}))
        merged.update(self.pins.get(self.unit, {}))
        return merged

    def pin(self, number: str):
        table = self.table()
        if number not in table:
            raise KeyError("%s: no pin %s (available %s)"
                           % (self.ref, number, sorted(table)))
        sx, sy = table[number][0], table[number][1]
        dx, dy = transform(self.rot, sx, sy)
        return (round(self.at[0] + dx, 4), round(self.at[1] + dy, 4))

    def pin_dir(self, number: str):
        """Unit vector pointing away from the symbol body at this pin."""
        angle = self.table()[number][2]
        vx = math.cos(math.radians(angle))
        vy = math.sin(math.radians(angle))
        dx, dy = transform(self.rot, -vx, -vy)
        return (int(round(dx)), int(round(dy)))

    def pins_of(self):
        return sorted(self.table())



class Sheet:
    def __init__(self, path, sheet_uuid, project, inst_path, paper="A4", title=""):
        self.path = path
        self.uuid = sheet_uuid
        self.project = project
        self.inst_path = inst_path
        self.paper = paper
        self.title = title
        self.libs = {}
        self.items = []
        self.count = 0
        self.refs = []

    # -- symbols -----------------------------------------------------------
    def _register(self, lib_id, node):
        if lib_id not in self.libs:
            self.libs[lib_id] = node

    def add(self, lib_id, ref, value, footprint, at, rot=0, unit=1, mpn="", dk="",
            datasheet="", description="", fields=None, hide_value=False):
        node = load_symbol(lib_id)
        return self._place(node, lib_id, ref, value, footprint, at, rot, unit, mpn,
                           dk, datasheet, description, fields, hide_value)

    def add_embedded(self, lib_id, source_sch, at, ref, value, footprint, rot=0, unit=1,
                     mpn="", dk="", datasheet="", description="", fields=None,
                     hide_value=False):
        node = load_embedded_symbol(source_sch, lib_id.split(":", 1)[1])
        self._register(lib_id, node)
        pl = Placed(self, lib_id, ref, value, footprint, at, rot, unit, symbol_pins(node))
        self.items.append(self._render_symbol(pl, symbol_properties(node), mpn, dk,
                                              datasheet, description, fields or {},
                                              hide_value))
        self.refs.append(ref)
        return pl

    def _place(self, node, lib_id, ref, value, footprint, at, rot, unit, mpn, dk,
               datasheet, description, fields, hide_value):
        self._register(lib_id, node)
        pl = Placed(self, lib_id, ref, value, footprint, at, rot, unit, symbol_pins(node))
        self.items.append(self._render_symbol(pl, symbol_properties(node), mpn, dk,
                                              datasheet, description, fields or {},
                                              hide_value))
        self.refs.append(ref)
        return pl

    def _render_symbol(self, pl, props, mpn, dk, datasheet, description, fields,
                       hide_value):
        x, y = pl.at
        out = ["\t(symbol", "\t\t(lib_id %s)" % q(pl.lib_id),
               "\t\t(at %s %s %s)" % (num(x), num(y), num(pl.rot)),
               "\t\t(unit %d)" % pl.unit, "\t\t(body_style 1)",
               "\t\t(exclude_from_sim no)", "\t\t(in_bom yes)", "\t\t(on_board yes)",
               "\t\t(in_pos_files yes)", "\t\t(dnp no)", "\t\t(fields_autoplaced yes)",
               "\t\t(uuid %s)" % q(det_uuid("%s/uuid/%s" % (self.uuid, pl.ref)))]
        hidden_ref = unq(props.get("Reference", "")).startswith("#PWR")
        out.append(self._prop("Reference", pl.ref, (x + 2.54, y - 1.27), hidden_ref))
        out.append(self._prop("Value", pl.value, (x + 2.54, y + 1.27), hide_value))
        out.append(self._prop("Footprint", pl.footprint, (x, y), True))
        out.append(self._prop("Datasheet", datasheet or props.get("Datasheet", ""), (x, y), True))
        out.append(self._prop("Description", description or props.get("Description", ""),
                              (x, y), True))
        if mpn:
            out.append(self._prop("MPN", mpn, (x, y), True))
        if dk:
            out.append(self._prop("DigiKey", dk, (x, y), True))
        for name in sorted(fields):
            out.append(self._prop(name, fields[name], (x, y), True))
        for number in pl.pins_of():
            out.append("\t\t(pin %s" % q(number))
            out.append("\t\t\t(uuid %s)" % q(det_uuid("%s/pin/%s/%s"
                                                      % (self.uuid, pl.ref, number))))
            out.append("\t\t)")
        out += ["\t\t(instances", "\t\t\t(project %s" % q(self.project),
                "\t\t\t\t(path %s" % q(self.inst_path),
                "\t\t\t\t\t(reference %s)" % q(pl.ref),
                "\t\t\t\t\t(unit %d)" % pl.unit, "\t\t\t\t)", "\t\t\t)", "\t\t)", "\t)"]
        return "\n".join(out)

    @staticmethod
    def _prop(name, value, at, hidden):
        lines = ["\t\t(property %s %s" % (q(name), q(value)),
                 "\t\t\t(at %s %s 0)" % (num(at[0]), num(at[1])),
                 "\t\t\t(show_name no)", "\t\t\t(do_not_autoplace no)"]
        if hidden:
            lines.append("\t\t\t(hide yes)")
        lines += ["\t\t\t(effects", "\t\t\t\t(font", "\t\t\t\t\t(size 1.27 1.27)",
                  "\t\t\t\t)", "\t\t\t\t(justify left)", "\t\t\t)", "\t\t)"]
        return "\n".join(lines)

    # -- wiring ------------------------------------------------------------
    def wire(self, *points):
        pts = " ".join("(xy %s %s)" % (num(p[0]), num(p[1])) for p in points)
        self.items.append(
            "\t(wire\n\t\t(pts\n\t\t\t%s\n\t\t)\n\t\t(stroke\n\t\t\t(width 0)\n"
            "\t\t\t(type default)\n\t\t)\n\t\t(uuid %s)\n\t)" % (pts, q(self._uuid("wire")))
        )

    def junction(self, at):
        self.items.append(
            "\t(junction\n\t\t(at %s %s)\n\t\t(diameter 0)\n\t\t(color 0 0 0 0)\n"
            "\t\t(uuid %s)\n\t)" % (num(at[0]), num(at[1]), q(self._uuid("junction")))
        )

    def no_connect(self, at):
        self.items.append("\t(no_connect\n\t\t(at %s %s)\n\t\t(uuid %s)\n\t)"
                          % (num(at[0]), num(at[1]), q(self._uuid("nc"))))

    def label(self, net, at, rot=0, justify="left bottom"):
        self.items.append(
            "\t(label %s\n\t\t(at %s %s %s)\n\t\t(fields_autoplaced yes)\n"
            "\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n"
            "\t\t\t(justify %s)\n\t\t)\n\t\t(uuid %s)\n\t)"
            % (q(net), num(at[0]), num(at[1]), num(rot), justify, q(self._uuid("label")))
        )

    def global_label(self, net, at, rot=0, shape="bidirectional"):
        justify = "left" if rot in (0, 90) else "right"
        ix = at[0] + (2.54 if rot == 0 else -2.54 if rot == 180 else 0)
        iy = at[1] + (2.54 if rot == 270 else -2.54 if rot == 90 else 0)
        self.items.append(
            "\t(global_label %s\n\t\t(shape %s)\n\t\t(at %s %s %s)\n"
            "\t\t(fields_autoplaced yes)\n\t\t(effects\n\t\t\t(font\n"
            "\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n\t\t\t(justify %s)\n\t\t)\n"
            "\t\t(uuid %s)\n\t\t(property \"Intersheetrefs\" \"${INTERSHEET_REFS}\"\n"
            "\t\t\t(at %s %s 0)\n\t\t\t(show_name no)\n\t\t\t(do_not_autoplace no)\n"
            "\t\t\t(hide yes)\n\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n"
            "\t\t\t\t)\n\t\t\t\t(justify %s)\n\t\t\t)\n\t\t)\n\t)"
            % (q(net), shape, num(at[0]), num(at[1]), num(rot), justify,
               q(self._uuid("glabel")), num(ix), num(iy), justify)
        )

    def text(self, body, at, size=1.27, rot=0):
        self.items.append(
            "\t(text %s\n\t\t(at %s %s %s)\n\t\t(effects\n\t\t\t(font\n"
            "\t\t\t\t(size %s %s)\n\t\t\t)\n\t\t\t(justify left bottom)\n\t\t)\n"
            "\t\t(uuid %s)\n\t)"
            % (q(body), num(at[0]), num(at[1]), num(rot), num(size), num(size),
               q(self._uuid("text")))
        )

    # -- power -------------------------------------------------------------
    def power(self, kind, at, rot=0):
        lib_id = "power:" + kind
        node = load_symbol(lib_id)
        self._register(lib_id, node)
        self.count += 1
        ref = "#PWR%04d" % (1000 + self.count)
        pl = Placed(self, lib_id, ref, kind, "", at, rot, 1, symbol_pins(node))
        self.items.append(self._render_symbol(pl, symbol_properties(node), "", "", "",
                                              "", {}, False))
        return pl

    # -- connection helpers -----------------------------------------------
    def stub(self, pl, pin, net, length=5.08, kind="label", shape="bidirectional"):
        """Wire from a pin outwards, terminated by a label / power symbol."""
        x0, y0 = pl.pin(pin)
        dx, dy = pl.pin_dir(pin)
        end = (round(x0 + dx * length, 4), round(y0 + dy * length, 4))
        self.wire((x0, y0), end)
        self._terminate(net, end, (dx, dy), kind, shape)
        return end

    def _terminate(self, net, at, direction, kind, shape="bidirectional"):
        dx, dy = direction
        if kind == "power":
            self.power(net, at, self._power_rot(net, dx, dy))
            return
        if kind == "global":
            rot = 0 if dx > 0 else 180 if dx < 0 else 90 if dy < 0 else 270
            self.global_label(net, at, rot, shape)
            return
        if dx > 0:
            rot, justify = 0, "left bottom"
        elif dx < 0:
            rot, justify = 0, "right bottom"
        elif dy < 0:
            rot, justify = 90, "left bottom"
        else:
            rot, justify = 90, "right bottom"
        self.label(net, at, rot, justify)

    @staticmethod
    def _power_rot(net, dx, dy):
        if net != "GND":                     # arrow points along +Y at rot 0
            if dy < 0:
                return 0
            if dy > 0:
                return 180
            return 90 if dx < 0 else 270
        if dy > 0:                           # GND graphic hangs below at rot 0
            return 0
        if dy < 0:
            return 180
        return 270 if dx < 0 else 90

    def link(self, pl_a, pin_a, pl_b, pin_b, net=None):
        """Wire two pins together with a straight run or a single corner."""
        a = pl_a.pin(pin_a)
        b = pl_b.pin(pin_b)
        if abs(a[0] - b[0]) < 1e-6 or abs(a[1] - b[1]) < 1e-6:
            self.wire(a, b)
            if net:
                self.label(net, ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0))
            return
        corner = (b[0], a[1])
        self.wire(a, corner, b)
        if net:
            self.label(net, corner)

    def series(self, parts, net_start, net_end):
        """Wire two-terminal parts in series between two labelled ends."""
        self.stub(parts[0], "1", net_start)
        for left, right in zip(parts, parts[1:]):
            self.link(left, "2", right, "1")
        self.stub(parts[-1], "2", net_end)

    def _uuid(self, kind):
        self.count += 1
        return det_uuid("%s/%s/%d" % (self.uuid, kind, self.count))

    # -- output ------------------------------------------------------------
    def write(self):
        lines = ["(kicad_sch", "\t(version 20260306)", '\t(generator "eeschema")',
                 '\t(generator_version "10.0")', "\t(uuid %s)" % q(self.uuid),
                 "\t(paper %s)" % q(self.paper)]
        if self.title:
            lines += ["\t(title_block", "\t\t(title %s)" % q(self.title),
                      "\t\t(rev %s)" % q("A"),
                      "\t\t(comment 1 %s)" % q("cat-deterrent main board"), "\t)"]
        lines.append("\t(lib_symbols")
        for lib_id in sorted(self.libs):
            lines.append(dump(self.libs[lib_id], 2))
        lines.append("\t)")
        lines += self.items
        lines += ["\t(embedded_fonts no)", ")"]
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
        return self.path



