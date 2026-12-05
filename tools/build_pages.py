#!/usr/bin/env python3
"""由 curriculum/curriculum.yaml 產生 GitHub Pages 網站到 build/site/。

產生的檔案不提交；推到 main 後由 .github/workflows/pages.yml 建置並部署。
任何站內連結指向不存在的頁面時，建置會失敗。
"""
from __future__ import annotations

import base64
import html
import io
import json
import posixpath
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import quote, unquote

import yaml
from markdown_it import MarkdownIt
from mdit_py_plugins.dollarmath import dollarmath_plugin
from PIL import Image
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import TextLexer, get_lexer_by_name
from pygments.util import ClassNotFound

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "build/site"
REPO = "jiejiefu/edge-ai-lab"
GITHUB = f"https://github.com/{REPO}"
COLAB = f"https://colab.research.google.com/github/{REPO}/blob/main/"
KATEX = "https://cdn.jsdelivr.net/npm/katex@0.16.11/dist"
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")

manifest = yaml.safe_load((ROOT / "curriculum/curriculum.yaml").read_text(encoding="utf-8"))
TRACKS = manifest["tracks"]
PAGES: dict[str, str] = {}  # repo 路徑 -> 網站路徑
THUMBS: dict[str, str] = {}  # repo 路徑 -> 縮圖的網站路徑
errors: list[str] = []


def stem_of(unit: dict) -> str:
    return Path(unit["path"]).stem


def register_pages() -> None:
    seen: set[str] = set()
    for track in TRACKS:
        for unit in track["units"]:
            if "path" in unit:
                if stem_of(unit) in seen:
                    sys.exit(f"duplicate notebook name: {stem_of(unit)}")
                seen.add(stem_of(unit))
                PAGES[unit["path"]] = f"curriculum/{stem_of(unit)}.html"
    for folder, out in (("docs/math_notes", "math_notes"), ("solutions", "solutions")):
        for path in sorted((ROOT / folder).glob("[0-9]*.md")):
            PAGES[f"{folder}/{path.name}"] = f"{out}/{path.stem}.html"
        PAGES[folder] = f"{out}/index.html"
    PAGES["solutions/README.md"] = "solutions/index.html"
    PAGES["GLOSSARY.md"] = "glossary.html"
    PAGES["ROADMAP.md"] = "curriculum/index.html"
    PAGES["curriculum"] = "curriculum/index.html"
    for path in (ROOT / "docs/interactive").glob("*.html"):
        PAGES[f"docs/interactive/{path.name}"] = f"interactive/{path.name}"
    PAGES["docs/interactive"] = "interactive/index.html"


def relative(target: str, page: str) -> str:
    return posixpath.relpath(target, posixpath.dirname(page) or ".")


def rewrite_link(href: str, source: str, page: str) -> str:
    """把 repo 內的相對連結換成網站內的相對連結（或 GitHub 連結）。"""
    if re.match(r"^[a-z][a-z0-9+.-]*:", href, re.I) or href.startswith("#"):
        return href
    path, mark, anchor = href.partition("#")
    repo_path = posixpath.normpath(posixpath.join(posixpath.dirname(source), unquote(path)))
    if repo_path in PAGES:
        return relative(PAGES[repo_path], page) + mark + anchor
    target = ROOT / repo_path
    if repo_path.startswith("..") or not target.exists():
        errors.append(f"{source}: broken link {href}")
        return href
    if target.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".svg"}:
        copy = SITE / "files" / repo_path
        copy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(target, copy)
        return relative(f"files/{repo_path}", page)
    kind = "tree" if target.is_dir() else "blob"
    return f"{GITHUB}/{kind}/main/{quote(repo_path)}" + mark + anchor


def pygmentize(code: str, language: str) -> str:
    try:
        lexer = get_lexer_by_name(language or "text")
    except ClassNotFound:
        lexer = TextLexer()
    return highlight(code, lexer, HtmlFormatter(nowrap=True))


def code_block(code: str, language: str) -> str:
    return f'<div class="code"><button class="copy" type="button">複製</button><pre class="hl"><code>{pygmentize(code, language)}</code></pre></div>\n'


def math_span(content: str, options: dict) -> str:
    kind = "display" if options.get("display_mode") else "inline"
    return f'<span class="tex {kind}">{html.escape(content)}</span>'


MD = MarkdownIt("commonmark", {"html": True}).enable(["table", "strikethrough"])
MD.use(dollarmath_plugin, allow_space=False, allow_digits=True, double_inline=True,
       renderer=math_span)
MD.add_render_rule("fence", lambda self, t, i, o, e: code_block(t[i].content, t[i].info.strip().split(" ")[0]))


def plain(label: str) -> str:
    """目錄與搜尋用的純文字標題。"""
    for name, symbol in (("alpha", "α"), ("beta", "β"), ("mu", "μ"), ("sigma", "σ"), ("Delta", "Δ"), ("omega", "ω")):
        label = re.sub(rf"\\{name}(?![a-zA-Z])", symbol, label)
    return re.sub(r"[`*$\\]", "", label)


def save_thumbnail(data: bytes, name: str) -> str:
    """縮成小圖（透明底補白），回傳網站路徑。"""
    image = Image.open(io.BytesIO(data)).convert("RGBA")
    image.thumbnail((360, 240))
    canvas = Image.new("RGBA", image.size, "white")
    canvas.alpha_composite(image)
    out = SITE / "thumb" / f"{name}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(out, optimize=True)
    return f"thumb/{name}.png"


def notebook_image(path: Path) -> bytes | None:
    """筆記裡第一張程式輸出圖。"""
    for cell in json.loads(path.read_text(encoding="utf-8"))["cells"]:
        for out in cell.get("outputs", []):
            for mime in ("image/png", "image/jpeg"):
                if mime in out.get("data", {}):
                    return base64.b64decode(text_of(out["data"][mime]))
    return None


def build_thumbnails() -> None:
    for track in TRACKS:
        for unit in track["units"]:
            if "path" in unit:
                data = notebook_image(ROOT / unit["path"])
                if data:
                    THUMBS[unit["path"]] = save_thumbnail(data, stem_of(unit))


def thumb(source: str | None, label: str, page: str) -> str:
    """有圖就用圖；沒有圖的單元用代號色塊，版面才會對齊。"""
    if source in THUMBS:
        return f'<img class="thumb" src="{relative(THUMBS[source], page)}" alt="" loading="lazy">'
    letters = re.sub(r"\d+", "", label) or label
    return f'<span class="thumb empty" aria-hidden="true">{html.escape(letters)}</span>'


def render_markdown(text: str, source: str, page: str, headings: list) -> str:
    tokens = MD.parse(text)
    for index, token in enumerate(tokens):
        if token.type == "heading_open":
            label = tokens[index + 1].content
            slug = re.sub(r"[^\w一-鿿]+", "-", label.lower()).strip("-") or "section"
            used = {item[1] for item in headings}
            unique, n = slug, 2
            while unique in used:
                unique, n = f"{slug}-{n}", n + 1
            token.attrSet("id", unique)
            headings.append((int(token.tag[1]), unique, plain(label)))
        for child in token.children or []:
            for name in ("href", "src"):
                if child.attrGet(name):
                    child.attrSet(name, rewrite_link(child.attrGet(name), source, page))
    body = MD.renderer.render(tokens, MD.options, {})
    return body.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")


def page_html(page: str, title: str, body: str, current: str = "", side: str = "", toc: str = "") -> None:
    up = relative(".", page)
    base = "" if up == "." else up + "/"
    links = [("curriculum/index.html", "課程", "curriculum"), ("interactive/index.html", "互動實驗室", "interactive"),
             ("solutions/index.html", "練習解答", "solutions"), ("math_notes/index.html", "數學筆記", "math"),
             ("glossary.html", "名詞表", "glossary")]
    nav = "".join(f'<a href="{base}{url}"{" aria-current=\"page\"" if key == current else ""}>{label}</a>'
                  for url, label, key in links)
    layout = "layout" + (" with-side" if side else "") + (" with-toc" if toc else "")
    menu = '<button id="menu" type="button" aria-label="本章目錄">☰</button>' if side else ""
    document = f"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}｜Edge AI Lab</title>
<script>try{{var t=localStorage.getItem("theme");if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<link rel="stylesheet" href="{base}static/style.css">
<link rel="stylesheet" href="{KATEX}/katex.min.css">
<script defer src="{KATEX}/katex.min.js"></script>
<script defer src="{base}static/site.js"></script>
</head>
<body data-base="{base}">
<header class="top">{menu}<a class="brand" href="{base}index.html">Edge AI Lab</a>
<nav>{nav}</nav>
<button id="theme" type="button" aria-label="切換深色模式">◐</button></header>
<div class="{layout}">
{f'<aside class="side">{side}</aside>' if side else ''}
<main>{body}</main>
{f'<aside class="toc"><p>本頁目錄</p>{toc}</aside>' if toc else ''}
</div>
<footer>內容來源：<a href="{GITHUB}">GitHub {REPO}</a></footer>
</body>
</html>
"""
    out = SITE / page
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(document, encoding="utf-8")


def toc_html(headings: list) -> str:
    return "".join(f'<a class="l{level}" href="#{quote(slug)}">{html.escape(label)}</a>'
                   for level, slug, label in headings if level in (2, 3))


def text_of(value) -> str:
    return value if isinstance(value, str) else "".join(value)


def render_outputs(outputs: list, page: str) -> str:
    parts = []
    for number, out in enumerate(outputs):
        kind = out.get("output_type")
        data = out.get("data", {})
        if kind == "stream" and out.get("name") != "stderr":
            parts.append(f"<pre>{html.escape(ANSI.sub('', text_of(out.get('text', ''))))}</pre>")
        elif kind == "error":
            parts.append(f"<pre class=\"error\">{html.escape(out.get('ename', '') + ': ' + out.get('evalue', ''))}</pre>")
        elif "image/png" in data or "image/jpeg" in data:
            mime = "image/png" if "image/png" in data else "image/jpeg"
            name = f"{Path(page).stem}-{render_outputs.count}.{mime[6:]}"
            render_outputs.count += 1
            target = SITE / "curriculum/img" / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(base64.b64decode(text_of(data[mime])))
            parts.append(f'<img src="img/{name}" alt="程式輸出圖" loading="lazy">')
        elif "image/svg+xml" in data:
            parts.append(text_of(data["image/svg+xml"]))
        elif "text/html" in data:
            parts.append(f'<div class="rich">{text_of(data["text/html"])}</div>')
        elif "text/plain" in data:
            parts.append(f"<pre>{html.escape(text_of(data['text/plain']))}</pre>")
    return f'<div class="output"><span class="tag">輸出</span>{"".join(parts)}</div>' if parts else ""


render_outputs.count = 0


def build_notebook(track: dict, unit: dict, previous: dict | None, following: dict | None) -> list:
    source = unit["path"]
    page = PAGES[source]
    notebook = json.loads((ROOT / source).read_text(encoding="utf-8"))
    if any(re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", text_of(c.get("source", ""))) for c in notebook["cells"]):
        errors.append(f"{source}: control character in a cell (broken LaTeX escape?)")
    headings: list = []
    cells = []
    for cell in notebook["cells"]:
        text = text_of(cell.get("source", ""))
        if cell["cell_type"] == "markdown":
            # Colab 徽章改由頁首按鈕提供
            text = re.sub(r"^\[!\[Open In Colab\].*$", "", text, flags=re.M)
            cells.append(f'<section class="prose">{render_markdown(text, source, page, headings)}</section>')
        elif cell["cell_type"] == "code" and text.strip():
            cells.append(f'<section class="cell">{code_block(text, "python")}{render_outputs(cell.get("outputs", []), page)}</section>')
    actions = (f'<div class="actions"><span class="badge">{unit["id"]}</span>'
               f'<a class="button primary" href="{COLAB}{source}">在 Colab 開啟</a>'
               f'<a class="button" href="{GITHUB}/blob/main/{source}">GitHub 原始檔</a></div>')
    pager = '<nav class="pager">'
    for other, label, side in ((previous, "← 上一單元", "prev"), (following, "下一單元 →", "next")):
        if other:
            pager += (f'<a class="{side}" href="{stem_of(other)}.html">{thumb(other["path"], other["id"], page)}'
                      f'<span><small>{label}</small>{other["id"]}　{html.escape(other["title"])}</span></a>')
    pager += "</nav>"
    items = []
    for other in track["units"]:
        text = f'{thumb(other.get("path"), other["id"], page)}<span><b>{other["id"]}</b> {html.escape(other["title"])}</span>'
        if "path" not in other:
            items.append(f'<span class="item planned">{text}</span>')
        else:
            mark = ' aria-current="page"' if other is unit else ""
            items.append(f'<a class="item" href="{stem_of(other)}.html"{mark}>{text}</a>')
    side = f'<p><a href="index.html#ch-{track["key"]}">{html.escape(track["title"])}</a></p>' + "".join(items)
    page_html(page, f'{unit["id"]} {unit["title"]}', actions + "".join(cells) + pager, "curriculum", side, toc_html(headings))
    return headings


def build_curriculum() -> list:
    ready = [(t, u) for t in TRACKS for u in t["units"] if "path" in u]
    search = []
    for index, (track, unit) in enumerate(ready):
        previous = ready[index - 1][1] if index else None
        following = ready[index + 1][1] if index + 1 < len(ready) else None
        headings = build_notebook(track, unit, previous, following)
        search.append({"id": unit["id"], "title": unit["title"], "url": PAGES[unit["path"]],
                       "thumb": THUMBS.get(unit["path"], ""),
                       "text": " ".join(label for _, _, label in headings)})
    body = ('<h1>全部章節</h1><p class="muted">灰色單元仍在規劃中。</p>'
            '<input id="filter" type="search" placeholder="篩選單元：輸入編號或關鍵字" aria-label="篩選單元">')
    for track in TRACKS:
        done = sum("path" in u for u in track["units"])
        body += (f'<section class="chapter" id="ch-{track["key"]}"><h2>{html.escape(track["title"])} '
                 f'<span class="count">{done}/{len(track["units"])}</span></h2><p class="muted">{html.escape(track["note"])}</p><div class="units">')
        for unit in track["units"]:
            inner = (f'{thumb(unit.get("path"), unit["id"], "curriculum/index.html")}'
                     f'<span><b>{unit["id"]}</b>{html.escape(unit["title"])}</span>')
            if "path" in unit:
                body += f'<a class="unit" href="{stem_of(unit)}.html">{inner}</a>'
            else:
                body += f'<div class="unit planned">{inner}</div>'
        body += "</div></section>"
    page_html("curriculum/index.html", "全部章節", body, "curriculum")
    return search


def build_documents(folder: str, out: str, current: str, title: str, intro: str) -> int:
    entries = []
    for path in sorted((ROOT / folder).glob("[0-9]*.md")):
        source = f"{folder}/{path.name}"
        page = PAGES[source]
        text = re.sub(r"\A---\n.*?\n---\n", "", path.read_text(encoding="utf-8"), flags=re.S)
        headings: list = []
        body = render_markdown(text, source, page, headings)
        first = re.search(r"^# (.+)$", text, re.M)
        name = first.group(1) if first else path.stem
        front = re.search(r"\A---\n(.*?)\n---\n", path.read_text(encoding="utf-8"), re.S)
        if front and not first:
            name = (yaml.safe_load(front.group(1)) or {}).get("title", name)
            body = f"<h1>{html.escape(name)}</h1>" + body
        script = ROOT / folder / f"{path.stem}_demo.py"
        if script.is_file():
            body += f"<details><summary>完整示範腳本 {script.name}</summary>{code_block(script.read_text(encoding='utf-8'), 'python')}</details>"
        page_html(page, name, f'<article class="prose">{body}</article>', current, toc=toc_html(headings))
        for found in re.findall(r'<img[^>]*?src="([^"]+)"', body):
            image = SITE / posixpath.normpath(posixpath.join(out, unquote(found)))
            if image.suffix.lower() in {".png", ".jpg", ".jpeg"} and image.is_file():
                THUMBS[source] = save_thumbnail(image.read_bytes(), f"{out}-{path.stem}")
                break
        entries.append(f'<a class="unit" href="{path.stem}.html">{thumb(source, path.name[:2], f"{out}/index.html")}'
                       f'<span><b>{path.name[:2]}</b>{html.escape(name)}</span></a>')
    page_html(f"{out}/index.html", title,
              f'<h1>{title}</h1><p class="muted">{intro}</p><div class="units">{"".join(entries)}</div>', current)
    return len(entries)


def build_home(solutions: int, notes: int) -> None:
    total = sum(len(t["units"]) for t in TRACKS)
    done = sum("path" in u for t in TRACKS for u in t["units"])

    def card(track: dict) -> str:
        have = sum("path" in u for u in track["units"])
        percent = round(100 * have / len(track["units"]))
        return (f'<a class="card" href="curriculum/index.html#ch-{track["key"]}"><h3>{html.escape(track["title"])}</h3>'
                f'<p>{html.escape(track["note"])}</p><div class="bar"><i style="width:{percent}%"></i></div>'
                f'<small>{have} / {len(track["units"])} 單元可閱讀</small></a>')

    main = [t for t in TRACKS if t["key"].isdigit()]
    elective = [t for t in TRACKS if not t["key"].isdigit()]
    first = next(u for t in TRACKS for u in t["units"] if "path" in u)
    body = f"""<section class="hero">
<h1>從零開始，走到 Edge AI 部署</h1>
<p>繁體中文的動手教材：每一頁都有說明、程式與實際輸出，不安裝也能讀，想改參數就開 Colab。</p>
<div class="actions"><a class="button primary" href="{PAGES[first['path']]}">從 {first['id']} 開始</a>
<a class="button" href="curriculum/index.html">看全部章節</a></div>
<p class="stats"><span><b>{done}</b> 可閱讀單元</span><span><b>{total}</b> 單元總數</span><span><b>{solutions}</b> 篇練習解答</span><span><b>{notes}</b> 篇數學筆記</span></p>
<div class="search"><input id="search" type="search" placeholder="搜尋單元，例如：量化、FFT、batch" aria-label="搜尋單元"><div id="results"></div></div>
</section>
<h2>主線（照順序讀）</h2><div class="cards">{"".join(map(card, main))}</div>
<h2>選修</h2><div class="cards">{"".join(map(card, elective))}</div>
<h2>動手玩</h2><div class="cards">
<a class="card" href="interactive/sampling_aliasing.html"><h3>取樣與混疊</h3><p>調整頻率與取樣率，看波形也聽聲音。</p></a>
<a class="card" href="interactive/windowing_leakage.html"><h3>窗函數與頻譜洩漏</h3><p>切換不同的窗，比較頻譜。</p></a>
<a class="card" href="interactive/filter_pole_zero.html"><h3>極點、零點與濾波器</h3><p>移動極零點，看響應與穩定度。</p></a>
</div>"""
    page_html("index.html", "首頁", body)


def build_glossary() -> None:
    headings: list = []
    body = render_markdown((ROOT / "GLOSSARY.md").read_text(encoding="utf-8"), "GLOSSARY.md", "glossary.html", headings)
    body = '<input id="filter" type="search" placeholder="查名詞" aria-label="查名詞">' + body
    page_html("glossary.html", "名詞表", f'<article class="prose">{body}</article>', "glossary")


def check_site() -> None:
    """每個站內連結都要指向存在的檔案。"""
    for page in SITE.rglob("*.html"):
        for href in re.findall(r'<(?:a|img|link|script)\b[^>]*?\s(?:href|src)="([^"]+)"', page.read_text(encoding="utf-8")):
            if re.match(r"^[a-z][a-z0-9+.-]*:", href, re.I) or href.startswith("#"):
                continue
            target = page.parent / unquote(html.unescape(href).split("#")[0])
            if not target.exists():
                errors.append(f"{page.relative_to(SITE)}: missing {href}")


def main() -> None:
    shutil.rmtree(SITE, ignore_errors=True)
    SITE.mkdir(parents=True)
    register_pages()
    shutil.copytree(ROOT / "tools/site", SITE / "static")
    with (SITE / "static/style.css").open("a", encoding="utf-8") as style:
        style.write("\n" + HtmlFormatter(style="github-dark").get_style_defs(".hl"))
    shutil.copytree(ROOT / "docs/interactive", SITE / "interactive")
    build_thumbnails()
    search = build_curriculum()
    (SITE / "static/search.json").write_text(json.dumps(search, ensure_ascii=False), encoding="utf-8")
    solutions = build_documents("solutions", "solutions", "solutions", "練習解答", "訊號處理系列的練習題解與示範程式。")
    notes = build_documents("docs/math_notes", "math_notes", "math", "數學筆記", "想看推導時再讀的訊號處理筆記。")
    build_glossary()
    build_home(solutions, notes)
    (SITE / ".nojekyll").touch()
    check_site()
    if errors:
        sys.exit("\n".join(sorted(set(errors))))
    print(f"OK: {len(search)} notebooks, {solutions} solutions, {notes} notes -> {SITE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
