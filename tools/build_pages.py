#!/usr/bin/env python3
"""Build static HTML pages for curriculum .ipynb notebooks and solutions/ into docs/."""
from __future__ import annotations

import html
import json
import os
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
CURRICULUM_DIR = ROOT / "curriculum"
SOLUTIONS_DIR = ROOT / "solutions"

BASE_CSS = """
:root {
  --bg: #f8fafc; --panel: #ffffff; --border: #e2e8f0;
  --text: #0f172a; --muted: #475569; --accent: #0284c7;
  --accent-soft: #e0f2fe; --code-bg: #0f172a;
}
* { box-sizing: border-box; }
body {
  margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans TC", sans-serif;
  background: var(--bg); color: var(--text); line-height: 1.75; padding: 32px 20px;
}
.container { max-width: 980px; margin: 0 auto; }
.nav { margin-bottom: 20px; font-size: 0.92rem; display: flex; gap: 16px; flex-wrap: wrap; }
.nav a { color: var(--accent); text-decoration: none; font-weight: 500; }
.nav a:hover { text-decoration: underline; }
header { margin-bottom: 28px; border-bottom: 1px solid var(--border); padding-bottom: 16px; }
h1 { margin: 0 0 6px; font-size: 1.7rem; letter-spacing: -0.01em; }
h2 { margin-top: 32px; font-size: 1.3rem; color: var(--text); border-left: 4px solid var(--accent); padding-left: 10px; }
h3 { margin-top: 20px; font-size: 1.05rem; }
p, li { color: var(--text); }
.muted { color: var(--muted); }
.cell { margin-bottom: 20px; }
.cell-md { background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 18px 22px; box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04); }
.cell-code { background: var(--code-bg); border: 1px solid #1e293b; border-radius: 12px; overflow: hidden; box-shadow: 0 2px 6px rgba(15, 23, 42, 0.08); }
.cell-label { font-size: 0.75rem; color: #94a3b8; padding: 6px 14px; background: #1e293b; border-bottom: 1px solid #334155; font-family: ui-monospace, monospace; }
pre { margin: 0; padding: 14px; overflow-x: auto; font-size: 0.86rem; line-height: 1.55; }
code { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }
.cell-md code { background: #f1f5f9; color: #0f172a; padding: 2px 6px; border-radius: 4px; font-size: 0.88em; }
.cell-md table { width: 100%; border-collapse: collapse; margin: 14px 0; font-size: 0.9rem; }
.cell-md th, .cell-md td { border: 1px solid var(--border); padding: 8px 12px; text-align: left; }
.cell-md th { background: #f1f5f9; font-weight: 600; }
.cell-md blockquote { margin: 14px 0; padding: 10px 16px; border-left: 4px solid var(--accent); background: #f8fafc; color: var(--muted); border-radius: 0 8px 8px 0; }
.cell-md img { max-width: 100%; height: auto; border-radius: 8px; margin: 12px 0; border: 1px solid var(--border); }
.cell-md a { color: var(--accent); text-decoration: none; }
.cell-md a:hover { text-decoration: underline; }
.output { border-top: 1px solid #334155; padding: 14px; background: #ffffff; color: #0f172a; }
.output pre { color: #0f172a; padding: 6px 0; }
.output img { max-width: 100%; height: auto; border-radius: 8px; display: block; margin: 6px auto; }
.cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(270px, 1fr)); gap: 18px; margin-top: 16px; }
a.card {
  display: flex; flex-direction: column; text-decoration: none; color: inherit;
  background: var(--panel); border: 1px solid var(--border); border-radius: 12px; overflow: hidden;
  box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05); transition: border-color 0.15s ease, transform 0.15s ease, box-shadow 0.15s ease;
}
a.card:hover { border-color: var(--accent); transform: translateY(-2px); box-shadow: 0 6px 16px rgba(2, 132, 199, 0.12); }
.card-thumb { width: 100%; height: 150px; object-fit: contain; background: #ffffff; border-bottom: 1px solid var(--border); padding: 8px; }
.card-thumb-empty { width: 100%; height: 150px; background: linear-gradient(135deg, #e0f2fe, #f1f5f9); border-bottom: 1px solid var(--border); display: flex; align-items: center; justify-content: center; color: var(--accent); font-weight: 700; font-size: 0.9rem; }
.card-body { padding: 16px; }
.card h3 { margin: 0 0 6px; color: var(--accent); font-size: 1rem; }
.card p { margin: 0; font-size: 0.88rem; color: var(--muted); }
details { background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 14px 18px; margin-top: 18px; }
summary { cursor: pointer; font-weight: 600; color: var(--accent); }
details pre { background: var(--code-bg); border-radius: 8px; margin-top: 12px; }
"""

KATEX_HEAD = """
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"
  onload="renderMathInElement(document.body,{delimiters:[{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}]});"></script>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/highlightjs/cdn-release@11.10.0/build/styles/github-dark.min.css">
<script defer src="https://cdn.jsdelivr.net/gh/highlightjs/cdn-release@11.10.0/build/highlight.min.js"
  onload="hljs.highlightAll();"></script>
"""


def md_to_html(text: str) -> str:
    """Lightweight Markdown-to-HTML converter for notebook and solution cells."""
    lines = text.splitlines()
    out: list[str] = []
    in_code = False
    code_buf: list[str] = []
    in_list = False

    def inline(s: str) -> str:
        s = html.escape(s)
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
        s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2" style="color:#38bdf8">\1</a>', s)
        return s

    for line in lines:
        if line.strip().startswith("```"):
            if in_list:
                out.append("</ul>")
                in_list = False
            if in_code:
                out.append(f"<pre><code>{html.escape(chr(10).join(code_buf))}</code></pre>")
                code_buf = []
                in_code = False
            else:
                in_code = True
            continue
        if in_code:
            code_buf.append(line)
            continue

        stripped = line.strip()
        if not stripped:
            if in_list:
                out.append("</ul>")
                in_list = False
            continue
        if stripped.startswith("### "):
            out.append(f"<h3>{inline(stripped[4:])}</h3>")
        elif stripped.startswith("## "):
            out.append(f"<h2>{inline(stripped[3:])}</h2>")
        elif stripped.startswith("# "):
            out.append(f"<h1>{inline(stripped[2:])}</h1>")
        elif stripped.startswith("- ") or stripped.startswith("* "):
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append(f"<li>{inline(stripped[2:])}</li>")
        else:
            if in_list:
                out.append("</ul>")
                in_list = False
            out.append(f"<p>{inline(stripped)}</p>")

    if in_list:
        out.append("</ul>")
    if in_code and code_buf:
        out.append(f"<pre><code>{html.escape(chr(10).join(code_buf))}</code></pre>")
    return "\n".join(out)


def page_wrap(title: str, nav_html: str, body_html: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(title)}</title>
  <style>{BASE_CSS}</style>
  {KATEX_HEAD}
</head>
<body>
  <div class="container">
    <nav class="nav">{nav_html}</nav>
    {body_html}
  </div>
</body>
</html>
"""


def build_notebooks() -> None:
    out_dir = DOCS / "curriculum"
    out_dir.mkdir(parents=True, exist_ok=True)
    nav_root = '<a href="../index.html">← 回首頁</a> <a href="index.html">課程總覽</a> <a href="../interactive/index.html">互動實驗室</a> <a href="../solutions/index.html">練習解答</a>'

    groups = [("01_dsp_basics", "基礎篇 (Beginner)"), ("02_dsp_advanced", "進階篇 (Advanced)")]
    index_sections: list[str] = []

    for folder, label in groups:
        nb_files = sorted((CURRICULUM_DIR / folder).glob("*.ipynb"))
        cards: list[str] = []
        for nb_path in nb_files:
            nb = json.loads(nb_path.read_text(encoding="utf-8"))
            cells_html: list[str] = []
            first_thumb: str | None = None
            for idx, cell in enumerate(nb.get("cells", []), 1):
                ctype = cell.get("cell_type")
                src = "".join(cell.get("source", []))
                if ctype == "markdown":
                    cells_html.append(f'<div class="cell cell-md">{md_to_html(src)}</div>')
                elif ctype == "code":
                    outs_html: list[str] = []
                    for out in cell.get("outputs", []):
                        otype = out.get("output_type")
                        if otype == "stream":
                            txt = "".join(out.get("text", []))
                            outs_html.append(f'<pre><code>{html.escape(txt)}</code></pre>')
                        elif otype in ("execute_result", "display_data"):
                            data = out.get("data", {})
                            if "image/png" in data:
                                img_b64 = "".join(data["image/png"]).replace("\n", "")
                                if first_thumb is None:
                                    first_thumb = img_b64
                                outs_html.append(f'<img src="data:image/png;base64,{img_b64}" alt="Output plot" />')
                            elif "text/plain" in data:
                                txt = "".join(data["text/plain"])
                                outs_html.append(f'<pre><code>{html.escape(txt)}</code></pre>')
                    out_block = f'<div class="output">{"".join(outs_html)}</div>' if outs_html else ""
                    cells_html.append(
                        f'<div class="cell cell-code"><div class="cell-label">In [{idx}]</div>'
                        f'<pre><code class="language-python">{html.escape(src)}</code></pre>{out_block}</div>'
                    )

            out_name = f"{nb_path.stem}.html"
            (out_dir / out_name).write_text(
                page_wrap(f"{nb_path.stem} — Edge AI Lab", nav_root, "\n".join(cells_html)),
                encoding="utf-8",
            )
            thumb_html = (
                f'<img class="card-thumb" src="data:image/png;base64,{first_thumb}" alt="{html.escape(nb_path.stem)}" />'
                if first_thumb
                else f'<div class="card-thumb-empty">{html.escape(nb_path.stem)}</div>'
            )
            cards.append(
                f'<a class="card" href="{out_name}">{thumb_html}'
                f'<div class="card-body"><h3>{html.escape(nb_path.stem)}</h3>'
                f'<p>{len(nb.get("cells", []))} 個單元格（含程式碼與輸出圖表）</p></div></a>'
            )
        index_sections.append(f"<h2>{label}</h2><div class='cards'>{''.join(cards)}</div>")

    index_body = (
        "<header><h1>完整課程 Notebooks</h1>"
        "<p class='muted'>收錄基礎篇與進階篇共 16 份 Jupyter Notebook 完整內容、程式碼與輸出圖表。</p></header>"
        + "".join(index_sections)
    )
    (out_dir / "index.html").write_text(
        page_wrap("課程總覽 — Edge AI Lab", '<a href="../index.html">← 回首頁</a> <a href="../interactive/index.html">互動實驗室</a> <a href="../solutions/index.html">練習解答</a>', index_body),
        encoding="utf-8",
    )


def rewrite_solution_links(md_text: str) -> str:
    """Rewrite repo-relative links in solutions/*.md to work inside docs/solutions/."""
    md_text = re.sub(
        r"\(\.\./curriculum/(?:01_dsp_basics|02_dsp_advanced)/([^)]+)\.ipynb\)",
        r"(../curriculum/\1.html)",
        md_text,
    )
    md_text = md_text.replace("(../docs/math_notes/", "(../math_notes/")
    md_text = re.sub(r"\(\.\./math_notes/([^)]+)\.md\)", r"(../math_notes/\1.html)", md_text)
    return md_text


def build_solutions() -> None:
    out_dir = DOCS / "solutions"
    out_dir.mkdir(parents=True, exist_ok=True)
    assets_src = ROOT / "assets" / "solutions"
    assets_dst = DOCS / "assets" / "solutions"
    if assets_src.exists():
        assets_dst.mkdir(parents=True, exist_ok=True)
        for png in assets_src.glob("*.png"):
            shutil.copy2(png, assets_dst / png.name)

    nav_root = '<a href="../index.html">← 回首頁</a> <a href="index.html">解答總覽</a> <a href="../curriculum/index.html">課程 Notebooks</a> <a href="../interactive/index.html">互動實驗室</a>'

    md_files = sorted(SOLUTIONS_DIR.glob("*_solutions.md"))
    cards: list[str] = []

    for md_path in md_files:
        prefix = md_path.stem.split("_")[0]
        py_path = SOLUTIONS_DIR / f"{prefix}_solutions_demo.py"
        raw_md = rewrite_solution_links(md_path.read_text(encoding="utf-8"))
        md_json = json.dumps(raw_md)
        py_block = ""
        if py_path.exists():
            py_src = html.escape(py_path.read_text(encoding="utf-8"))
            py_block = (
                f'<details><summary>展開完整 Python 示範腳本 ({py_path.name})</summary>'
                f'<pre><code class="language-python">{py_src}</code></pre></details>'
            )

        out_name = f"{md_path.stem}.html"
        body = (
            '<div class="cell cell-md" id="md-content"></div>'
            f'{py_block}'
            '<script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>'
            '<script>'
            f'document.getElementById("md-content").innerHTML = marked.parse({md_json});'
            '</script>'
        )
        (out_dir / out_name).write_text(
            page_wrap(f"單元 {prefix} 解答 — Edge AI Lab", nav_root, body),
            encoding="utf-8",
        )
        cards.append(
            f'<a class="card" href="{out_name}">'
            f'<div class="card-body"><h3>單元 {prefix} 練習解答</h3>'
            f'<p>含理論解析與 {py_path.name if py_path.exists() else "示範程式"}</p></div></a>'
        )

    index_body = (
        "<header><h1>練習解答與示範程式 (Solutions)</h1>"
        "<p class='muted'>對應各單元練習題的詳細推導說明與完整 Python 驗證腳本。</p></header>"
        f"<div class='cards'>{''.join(cards)}</div>"
    )
    (out_dir / "index.html").write_text(
        page_wrap("練習解答 — Edge AI Lab", '<a href="../index.html">← 回首頁</a> <a href="../curriculum/index.html">課程 Notebooks</a> <a href="../interactive/index.html">互動實驗室</a>', index_body),
        encoding="utf-8",
    )


def build_math_notes() -> None:
    notes_dir = DOCS / "math_notes"
    if not notes_dir.exists():
        return
    nav_root = '<a href="../index.html">← 回首頁</a> <a href="../curriculum/index.html">課程 Notebooks</a> <a href="../solutions/index.html">練習解答</a> <a href="../interactive/index.html">互動實驗室</a>'
    for md_path in sorted(notes_dir.glob("*.md")):
        raw_md = md_path.read_text(encoding="utf-8")
        md_json = json.dumps(raw_md)
        body = (
            '<div class="cell cell-md" id="md-content"></div>'
            '<script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>'
            '<script>'
            f'document.getElementById("md-content").innerHTML = marked.parse({md_json});'
            '</script>'
        )
        (notes_dir / f"{md_path.stem}.html").write_text(
            page_wrap(f"{md_path.stem} — 原理筆記", nav_root, body),
            encoding="utf-8",
        )


if __name__ == "__main__":
    build_notebooks()
    build_solutions()
    build_math_notes()
    print("Built docs/curriculum/, docs/solutions/, and docs/math_notes/ successfully.")
