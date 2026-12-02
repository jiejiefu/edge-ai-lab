#!/usr/bin/env python3
"""Convert figure captions from trailing-filename lists to Markdown images.

Before, a figure reference was a list item whose text ended in a bare path:

    - **Figure 1**: 四種窗函數… – assets/fig02_window_comparison.png
    - **Figure 1**: Four windows… – assets/fig02_window_comparison.png

Pandoc rendered that as literal prose containing the word "assets/...", so the
built HTML contained zero <img> tags and the figures were invisible.

After, each pair becomes a real image followed by its bilingual caption:

    ![四種窗函數在同一 dB 刻度下的比較。四種窗都能找到兩個成分…](assets/fig02_window_comparison.png)

    *Figure 1 — (a) 含噪記錄…(b) 去除雜訊後放大 50 Hz 附近…*

    *Figure 1 — (a) On the noisy record…(b) Noise-free zoom…*

The image alt text carries the Chinese caption, so the figure is described in
the accessibility tree, and both language versions remain visible as text.
"""
from __future__ import annotations

import glob
import re
import sys

# One line: "- **Figure N**: <text> – <path>"
LINE = re.compile(
    r"^- \*\*Figure (?P<num>\d+)\*\*: (?P<text>.+?)\s*[–-]\s*"
    r"(?P<path>assets/[\w/]+\.png)\s*$"
)


def strip_math(text: str) -> str:
    """Remove $…$ and $$…$$ spans, plus emphasis and code markers."""
    text = re.sub(r"\$\$.*?\$\$", " ", text, flags=re.S)
    text = re.sub(r"\$[^$]*\$", " ", text)
    text = re.sub(r"\\[a-zA-Z]+", " ", text)     # stray LaTeX commands
    text = re.sub(r"[*`]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def convert(path: str) -> tuple[int, int]:
    """Rewrite one article. Returns (figures converted, lines changed)."""
    src = open(path, encoding="utf-8").read()
    lines = src.split("\n")
    out: list[str] = []
    i = 0
    figures = 0

    while i < len(lines):
        m = LINE.match(lines[i])
        if not m:
            out.append(lines[i])
            i += 1
            continue

        num, path_img = m.group("num"), m.group("path")
        zh = m.group("text")

        # The English line is the immediately following one, if it points at
        # the same figure. When it is absent we emit only the Chinese caption.
        en = None
        if i + 1 < len(lines):
            m2 = LINE.match(lines[i + 1])
            if (m2 and m2.group("num") == num
                    and m2.group("path") == path_img):
                en = m2.group("text")
                i += 1

        # Alt text: a short plain-language label for the accessibility tree.
        #
        # LaTeX has to go first. Splitting the caption on the Chinese full stop
        # can land in the middle of a formula, and an HTML attribute is not the
        # place for markup regardless. The full caption remains visible in the
        # two italic paragraphs that follow the image, so nothing is lost.
        alt = strip_math(zh)
        alt = re.split(r"[。；;]", alt)[0]
        alt = alt.strip().rstrip("：:，,、-—")
        if len(alt) > 60:
            alt = alt[:58].rstrip() + "…"

        out.append(f"![{alt}]({path_img})")
        out.append("")
        out.append(f"*Figure {num} — {zh}*")
        if en:
            out.append("")
            out.append(f"*Figure {num} — {en}*")
        out.append("")
        figures += 1
        i += 1

    new = "\n".join(out)
    # Collapse any run of >2 blank lines the rewrite may have produced.
    new = re.sub(r"\n{3,}", "\n\n", new)
    if new != src:
        open(path, "w", encoding="utf-8").write(new)
    return figures, 0


def main() -> int:
    articles = sorted(glob.glob("curriculum/02_advanced/*.md"))
    if not articles:
        print("no articles found", file=sys.stderr)
        return 1

    total = 0
    for path in articles:
        n, _ = convert(path)
        if n:
            print(f"  {path}: {n} figure(s)")
            total += n
    print(f"converted {total} figures across {len(articles)} articles")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
