#!/usr/bin/env python3
"""Rewrite intra-series .md links and image paths in the built HTML.

The markdown sources link to each other as .md, which is what you want when
reading the repository on GitHub. In the built output those targets do not exist:
articles/01-intro.md becomes build/articles/01-intro.html. So the source keeps
.md links and this pass fixes them in the generated HTML only.

A link is rewritten only when the target it names was actually built, so a
genuinely missing page still shows up as a broken link rather than being
silently repointed at nothing.

Images are referenced as assets/... in the markdown, because that path is right
when reading a document in articles/ or solutions/ inside the repository. The
build keeps a single shared copy at build/assets rather than one per output
directory, so pages one level deeper (build/articles/, build/solutions/) get
their <img src="assets/..."> rewritten to ../assets/.... A page at the build root
(README.html) already sees build/assets and is left alone.
"""
from __future__ import annotations

import os
import re
import sys

HREF = re.compile(r'(href=")([^"]+?)\.md((?:#[^"]*)?")')
IMG_SRC = re.compile(r'(<img\b[^>]*?\bsrc=")assets/')


def asset_prefix_for(html_path: str) -> str:
    """Return the relative prefix pointing at the nearest ancestor assets/ dir."""
    directory = os.path.dirname(os.path.abspath(html_path))
    for depth, prefix in ((0, "assets/"), (1, "../assets/"), (2, "../../assets/")):
        if os.path.isdir(os.path.join(directory, "assets")):
            return prefix
        directory = os.path.dirname(directory)
    return "assets/"


def rewrite(html_path: str, extra_roots: list[str],
            asset_prefix: str) -> tuple[int, list[str]]:
    """Rewrite .md hrefs and image srcs. Returns (rewritten count, unresolved)."""
    src = open(html_path, encoding="utf-8").read()
    unresolved: list[str] = []

    def repl(m: re.Match) -> str:
        prefix, target, suffix = m.group(1), m.group(2), m.group(3)
        # Leave absolute and external links alone.
        if target.startswith(("http://", "https://", "mailto:", "/")):
            return m.group(0)
        resolved = os.path.normpath(
            os.path.join(os.path.dirname(html_path), target))
        for root in extra_roots:
            if os.path.exists(resolved + ".html"):
                return f"{prefix}{target}.html{suffix}"
        unresolved.append(target)
        return m.group(0)

    out = HREF.sub(repl, src)
    out = IMG_SRC.sub(lambda m: m.group(1) + asset_prefix, out)
    if out != src:
        open(html_path, "w", encoding="utf-8").write(out)
    return len(HREF.findall(src)), unresolved


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print("usage: fix_links.py <build-dir> [<another-dir> ...]", file=sys.stderr)
        return 2

    build_dir = argv[1]
    roots = [os.path.join(build_dir, "curriculum", "02_advanced"),
             os.path.join(build_dir, "solutions")]

    total = 0
    problems: list[str] = []
    for directory in argv[1:]:
        for name in sorted(os.listdir(directory)):
            if not name.endswith(".html"):
                continue
            path = os.path.join(directory, name)
            n, unresolved = rewrite(path, roots, asset_prefix_for(path))
            total += n
            for u in unresolved:
                problems.append(f"{os.path.basename(directory)}/{name} -> {u}")

    print(f"rewrote {total} .md link(s) to .html")
    if problems:
        print(f"{len(problems)} link(s) point at a .md file that was never built:")
        for p in problems:
            print(f"  {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
