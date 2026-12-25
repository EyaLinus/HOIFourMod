"""Kleiner Parser für Paradox-Script. Liefert einen Baum mit Zeilennummern."""
from __future__ import annotations

import re
from typing import Iterator, NamedTuple, Union


class Node(NamedTuple):
    """`key op value`. Nackte Werte in Listen ({ GER FRA }) haben key == ""."""
    key: str
    op: str
    value: Union[str, list]  # str oder list[Node]
    line: int

    @property
    def is_block(self) -> bool:
        return isinstance(self.value, list)


TOKEN_RE = re.compile(
    r'(?P<nl>\n)|(?P<skip>[^\S\n]+|#[^\n]*|\ufeff)'
    r'|(?P<str>"(?:\\.|[^"\\])*")|(?P<brace>[{}])'
    r'|(?P<op>[<>=!?]=|[<>=])|(?P<word>[^\s{}=<>!?#"]+|.)')


def tokenize(text: str) -> Iterator[tuple[str, str, int]]:
    line = 1
    for m in TOKEN_RE.finditer(text):
        kind = m.lastgroup
        if kind == "nl":
            line += 1
        elif kind != "skip":
            yield kind, m.group(), line
            if kind == "str":
                line += m.group().count("\n")


def unquote(value: str) -> str:
    return value[1:-1] if len(value) > 1 and value[0] == value[-1] == '"' else value


def parse(text: str) -> list[Node]:
    """Parst tolerant: Klammerfehler meldet check_braces, hier bricht nichts ab."""
    tokens = list(tokenize(text))
    root: list[Node] = []
    stack = [root]
    i, n = 0, len(tokens)
    while i < n:
        kind, tok, line = tokens[i]
        i += 1
        if kind == "brace":
            if tok == "}":
                if len(stack) > 1:
                    stack.pop()
            else:  # Block ohne Schlüssel
                block: list[Node] = []
                stack[-1].append(Node("", "", block, line))
                stack.append(block)
            continue
        if kind == "op":
            continue
        if i < n and tokens[i][0] == "op":
            op = tokens[i][1]
            i += 1
            if i >= n or tokens[i][1] == "}":
                stack[-1].append(Node(unquote(tok), op, "", line))
                continue
            vkind, vtok, _ = tokens[i]
            i += 1
            # Farbangaben: color = rgb { 1 2 3 }
            if vtok.lower() in ("rgb", "hsv") and i < n and tokens[i][1] == "{":
                vkind, vtok, _ = tokens[i]
                i += 1
            if vkind == "brace":
                block = []
                stack[-1].append(Node(unquote(tok), op, block, line))
                stack.append(block)
            else:
                stack[-1].append(Node(unquote(tok), op, unquote(vtok), line))
        elif i < n and tokens[i][1] == "{" and kind == "word" and tokens[i][2] == line:
            # `key { ... }` ohne Gleichheitszeichen kommt auch in vanilla vor
            i += 1
            block = []
            stack[-1].append(Node(tok, "", block, line))
            stack.append(block)
        else:
            stack[-1].append(Node("", "", unquote(tok), line))
    return root
