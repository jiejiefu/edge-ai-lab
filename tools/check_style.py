#!/usr/bin/env python3
"""Fail when a notebook code cell puts more than one statement on a line."""
import ast, sys
from pathlib import Path
import nbformat

ROOT = Path(__file__).resolve().parent.parent


def crowded_lines(source):
    # Blank out IPython magics so the rest of the cell still parses.
    code = "\n".join("" if s.lstrip().startswith(("%", "!")) else s for s in source.splitlines())
    seen, bad = set(), set()
    for node in ast.walk(ast.parse(code)):
        if isinstance(node, (ast.stmt, ast.excepthandler)):
            # `elif` shares its line with the nested If node only once, so it is safe.
            if node.lineno in seen:
                bad.add(node.lineno)
            seen.add(node.lineno)
    return sorted(bad)


def main():
    failures = []
    for path in sorted(ROOT.glob("curriculum/*/*.ipynb")):
        for index, cell in enumerate(nbformat.read(path, as_version=4).cells):
            if cell.cell_type != "code":
                continue
            lines = cell.source.splitlines()
            for number in crowded_lines(cell.source):
                where = f"{path.relative_to(ROOT)} cell {index} line {number}"
                failures.append(f"{where}: {lines[number - 1].strip()}")
    if failures:
        sys.exit("\n".join(failures))
    print("OK: one statement per line")


if __name__ == "__main__":
    main()
