#!/usr/bin/env python3
"""Count source lines excluding blanks and comment-only lines."""

import ast
import io
from pathlib import Path
import sys
import tokenize

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "oracle"))
from original import SELECTED, UPSTREAM


def count_spp(path):
    text = path.read_text()
    import re
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return sum(bool(row.split("//", 1)[0].strip()) for row in text.splitlines())


def count_python(path):
    text = path.read_text()
    lines = {
        index for index, row in enumerate(text.splitlines(), 1)
        if row.strip()
    }
    # A comment token after code does not make that line a comment-only line.
    for tok in tokenize.generate_tokens(io.StringIO(text).readline):
        if tok.type == tokenize.COMMENT and not tok.line[:tok.start[1]].strip():
            lines.discard(tok.start[0])
    return text, lines


def main():
    upstream_selected = {}
    upstream_whole = {}
    spp_total = 0
    print("Unit\tS++\tOriginal definitions")
    for unit, files in SELECTED.items():
        spp = sum(count_spp(ROOT / directory / f"{unit}.spp") for directory in ("parts", "spp"))
        selected = 0
        for name, definitions in files.items():
            text, lines = count_python(UPSTREAM / name)
            top = ast.parse(text).body
            functions = [(node.name, node) for node in top if isinstance(node, ast.FunctionDef)]
            functions.extend((f"{cls.name}.{method.name}", method)
                             for cls in top if isinstance(cls, ast.ClassDef)
                             for method in cls.body if isinstance(method, ast.FunctionDef))
            spans = {name: (node.lineno, node.end_lineno) for name, node in functions if name in definitions}
            if set(spans) != set(definitions):
                raise ValueError(f"{name}: missing definitions {set(definitions) - set(spans)}")
            selected_lines = set().union(*(set(range(start, end + 1)) for start, end in spans.values())) & lines
            selected += len(selected_lines)
            upstream_selected.setdefault(name, set()).update(selected_lines)
            upstream_whole[name] = len(lines)
        spp_total += spp
        print(f"{unit}\t{spp}\t{selected}")
    print("\nOriginal file\tSelected definitions\tWhole file")
    for name, count in upstream_whole.items():
        print(f"{name}\t{len(upstream_selected[name])}\t{count}")
    selected_total = sum(map(len, upstream_selected.values()))
    print(f"\nS++ {spp_total}, original selected {selected_total}, original whole {sum(upstream_whole.values())}")


if __name__ == "__main__":
    main()
