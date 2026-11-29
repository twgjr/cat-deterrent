#!/usr/bin/env python3
"""S-expression helpers for the KiCad 10 writer used by this project.

Tokens are kept as raw text (quoted strings keep their quotes) so that
re-emitting a parsed tree preserves numbers, escapes and keywords verbatim.
"""

from __future__ import annotations

import re

_TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()]+')


def parse(text: str):
    """Parse one s-expression into nested lists of raw tokens."""
    stack = [[]]
    for match in _TOKEN.finditer(text):
        tok = match.group(0)
        if tok == "(":
            stack.append([])
        elif tok == ")":
            if len(stack) < 2:
                raise ValueError("unbalanced ')'")
            node = stack.pop()
            stack[-1].append(node)
        else:
            stack[-1].append(tok)
    if len(stack) != 1 or len(stack[0]) != 1:
        raise ValueError("unbalanced s-expression")
    return stack[0][0]


def dump(node, indent: int = 0) -> str:
    """Render a parsed node with tab indentation (KiCad style)."""
    if isinstance(node, str):
        return node
    pad = "\t" * indent
    head = pad + "(" + dump(node[0], 0)
    blocks = []
    for item in node[1:]:
        if isinstance(item, str):
            head += " " + item
        else:
            blocks.append(dump(item, indent + 1))
    if not blocks:
        return head + ")"
    return head + "\n" + "\n".join(blocks) + "\n" + pad + ")"


def q(text: str) -> str:
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def unq(text: str) -> str:
    if text.startswith('"') and text.endswith('"'):
        return text[1:-1].replace('\\"', '"').replace("\\\\", "\\")
    return text


def num(value) -> str:
    if isinstance(value, int) or float(value).is_integer():
        return str(int(value))
    return ("%.4f" % value).rstrip("0").rstrip(".")


def is_node(node, name: str) -> bool:
    return isinstance(node, list) and bool(node) and node[0] == name


def child(node, name):
    for item in node[1:]:
        if is_node(item, name):
            return item
    return None


def children(node, name):
    return [item for item in node[1:] if is_node(item, name)]
