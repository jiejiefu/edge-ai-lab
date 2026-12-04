#!/usr/bin/env bash
# Build every article in the series to HTML and PDF with Pandoc.
#
# The article list is discovered from articles/*.md rather than hardcoded, so a
# new article is picked up automatically. The previous version enumerated
# articles 01-06 by name and silently skipped 07-12.
#
# Both the articles and the exercise solutions are built. They go to separate
# output directories, because their link depths differ: a solution page links up
# into ../articles/ and sideways into ../solutions/, while an article page links
# down into ../solutions/. Sharing one directory would break one of the two.
#
# The HTML output is self-contained: one shared copy of assets/ is placed at
# build/assets and fix_links.py rewrites each page's <img src="assets/..."> to
# ../assets/..., so both output directories resolve the same tree without a
# second 24 MB copy. tools/series.css replaces pandoc's 36em default column,
# which is too narrow for these figures to stay legible.
set -euo pipefail

ROOT_DIR=$(cd "$(dirname "$0")/.." && pwd)
ARTICLES_DIR="$ROOT_DIR/docs/archive_articles"
OUTPUT_HTML="$ROOT_DIR/build/docs/archive_articles"
OUTPUT_SOLUTIONS="$ROOT_DIR/build/solutions"
OUTPUT_PDF="$ROOT_DIR/build/pdf"
CSS_FILE="$ROOT_DIR/tools/series.css"
LUA_FILTER="$ROOT_DIR/tools/lang_filter.lua"
LANG_HEAD="$ROOT_DIR/tools/lang_head.html"

# Stale pages from a renamed or deleted document are removed, but the directory
# itself is left in place: a previous version did `rm -rf` up front, which meant
# one bad pandoc invocation left the reader with an empty build directory and no
# working pages at all. Removing *.html only is enough to catch renames.
mkdir -p "$OUTPUT_HTML" "$OUTPUT_SOLUTIONS" "$OUTPUT_PDF"
rm -f "$OUTPUT_HTML"/*.html "$OUTPUT_SOLUTIONS"/*.html

# Both articles/ and solutions/ reference assets/..., but they are built one
# directory below build/, so a single shared copy at build/assets is enough once
# fix_links.py has prefixed their <img> tags with ../. Older builds left a full
# copy inside each output directory; remove those so the size actually drops.
rm -rf "$ROOT_DIR/build/assets" "$OUTPUT_HTML/assets" "$OUTPUT_SOLUTIONS/assets"
cp -R "$ROOT_DIR/assets" "$ROOT_DIR/build/assets"
for out in "$OUTPUT_HTML" "$OUTPUT_SOLUTIONS"; do
  cp "$CSS_FILE" "$out/series.css"
done
# The series index lives at build/README.html, one level above the article and
# solution pages, so it needs its own copy of the stylesheet.
cp "$CSS_FILE" "$ROOT_DIR/build/series.css"

# Sorted, so the build order matches the series order. A while-read loop rather
# than `mapfile`, which is a bash 4 builtin and unavailable on macOS's bash 3.2.
MD_FILES=()
while IFS= read -r line; do
  MD_FILES+=("$line")
done < <(find "$ARTICLES_DIR" -maxdepth 1 -name '*.md' | sort)

SOL_MD_FILES=()
while IFS= read -r line; do
  SOL_MD_FILES+=("$line")
done < <(find "$ROOT_DIR/solutions" -maxdepth 1 -name '*.md' | sort)

if [ ${#MD_FILES[@]} -eq 0 ]; then
  echo "No articles found in $ARTICLES_DIR" >&2
  exit 1
fi

if ! command -v pandoc >/dev/null 2>&1; then
  echo "[WARN] pandoc not found. Install pandoc to build HTML/PDF."
  echo "       Articles to build: ${#MD_FILES[@]}"
  exit 0
fi

# A CJK font is required for the Chinese body text; without these XeLaTeX falls
# back to a font with no Han glyphs and the PDF comes out as boxes.
PDF_OPTS=(
  --pdf-engine=xelatex
  --pdf-engine-opt="-mainfont='Noto Serif CJK TC'"
  --pdf-engine-opt="-CJKmainfont='Noto Serif CJK TC'"
  --pdf-engine-opt="-V geometry:margin=2.2cm"
)

# XeLaTeX is a separate install from pandoc. Detect it up front so a missing
# engine is reported once, rather than as twelve identical failures.
have_xelatex=1
command -v xelatex >/dev/null 2>&1 || have_xelatex=0
if [ "$have_xelatex" -eq 0 ]; then
  echo "[WARN] xelatex not found. Building HTML only."
  echo "       Install MacTeX (https://tug.org/mactex/) for PDF output."
  echo
fi

echo "Building ${#MD_FILES[@]} article(s) into: $ROOT_DIR/build"

built_html=0
built_sol=0
built_pdf=0
for md_file in "${MD_FILES[@]}"; do
  base_name=$(basename "${md_file%.md}")
  html_out="$OUTPUT_HTML/$base_name.html"
  pdf_out="$OUTPUT_PDF/$base_name.pdf"

  printf '  %-22s' "$base_name"

  # --css swaps in the series stylesheet (48em column, figures at column width).
  # --mathjax renders the $$…$$ display math in the browser.
  #
  # markdown-implicit_figures matters: by default pandoc promotes the alt text
  # of an image that sits alone in a paragraph into a <figcaption>, which would
  # print the caption twice (once as figcaption, once as the bilingual text that
  # follows). Turning the extension off leaves a plain <p><img></p> and lets the
  # article's own caption lines serve as the caption.
  #
  # There is deliberately no --number-lines here: pandoc removed it in 3.x. The
  # line numbers come from a CSS counter over the per-line <span> elements that
  # the HTML writer already emits for syntax-highlighted blocks.
  pandoc "$md_file" -s --mathjax \
    -f markdown-implicit_figures \
    --lua-filter="$LUA_FILTER" \
    --include-in-header="$LANG_HEAD" \
    --css=series.css \
    --resource-path="$OUTPUT_HTML:$ROOT_DIR:$ARTICLES_DIR" \
    -o "$html_out"
  printf ' html'
  built_html=$((built_html + 1))

  # The figures are referenced as assets/... from within curriculum/02_dsp_advanced/, so the
  # resource path has to include the repository root as well.
  if [ "$have_xelatex" -eq 0 ]; then
    printf ' [no xelatex]'
  elif pandoc "$md_file" -s "${PDF_OPTS[@]}" \
         --resource-path="$ROOT_DIR:$ARTICLES_DIR" \
         -o "$pdf_out"; then
    printf ' pdf'
    built_pdf=$((built_pdf + 1))
  else
    printf ' [PDF FAILED]'
  fi
  printf '\n'
done

# --------------------------------------------------------------------------
# Series index
#
# Every article's nav bar links to ../README.md, so the index has to be built as
# well or that link is the one dead link on every page. It lands at the top of
# build/ so the relative path resolves from both build/articles/ and
# build/solutions/ unchanged.
# --------------------------------------------------------------------------
if [ -f "$ROOT_DIR/README.md" ]; then
  printf '  %-22s' "README (index)"
  pandoc "$ROOT_DIR/README.md" -s --mathjax \
    -f markdown-implicit_figures \
    --lua-filter="$LUA_FILTER" \
    --include-in-header="$LANG_HEAD" \
    --metadata title_zh="訊號處理系列文章" \
    --metadata title_en="Signal Processing Series" \
    --metadata pagetitle="訊號處理系列文章" \
    --css=series.css \
    --resource-path="$ROOT_DIR/build:$ROOT_DIR:$ARTICLES_DIR" \
    -o "$ROOT_DIR/build/README.html"
  printf ' html\n'
  built_html=$((built_html + 1))
fi

# --------------------------------------------------------------------------
# Exercise solutions
# --------------------------------------------------------------------------
if [ ${#SOL_MD_FILES[@]} -gt 0 ]; then
  echo
  echo "Building ${#SOL_MD_FILES[@]} solution document(s)"
  built_sol=0
  for md_file in "${SOL_MD_FILES[@]}"; do
    base_name=$(basename "${md_file%.md}")
    printf '  %-22s' "$base_name"
    # resource-path needs solutions/ as well, since a solution page links both
    # sideways to its neighbours and up into ../articles/.
    pandoc "$md_file" -s --mathjax \
      -f markdown-implicit_figures \
      --lua-filter="$LUA_FILTER" \
      --include-in-header="$LANG_HEAD" \
      --css=series.css \
      --resource-path="$OUTPUT_SOLUTIONS:$ROOT_DIR:$ROOT_DIR/solutions:$ARTICLES_DIR" \
      -o "$OUTPUT_SOLUTIONS/$base_name.html"
    printf ' html'
    built_sol=$((built_sol + 1))
    if [ "$have_xelatex" -eq 0 ]; then
      printf ' [no xelatex]'
    elif pandoc "$md_file" -s "${PDF_OPTS[@]}" \
           --resource-path="$ROOT_DIR:$ROOT_DIR/solutions:$ARTICLES_DIR" \
           -o "$OUTPUT_PDF/$base_name.pdf" 2>/dev/null; then
      printf ' pdf'
      built_pdf=$((built_pdf + 1))
    else
      printf ' [PDF FAILED]'
    fi
    printf '\n'
  done
fi

# The markdown sources link to each other with .md extensions, which is right for
# reading the repository but wrong in the output, where the built page is .html.
# This pass fixes them in the generated HTML only.
echo
VENV_PYTHON="/Users/jiejiefu/Documents/Visual_Studio_Code/.venv/bin/python"
if [ -n "${PYTHON_BIN:-}" ]; then
  PY_CMD="$PYTHON_BIN"
elif [ -x "$VENV_PYTHON" ]; then
  PY_CMD="$VENV_PYTHON"
else
  PY_CMD="python3"
fi
"$PY_CMD" "$ROOT_DIR/tools/fix_links.py" "$OUTPUT_HTML" "$OUTPUT_SOLUTIONS" "$ROOT_DIR/build"

echo
echo "Done. $built_html article/index HTML, $built_sol solution HTML, $built_pdf PDF"
echo "- Articles:  $OUTPUT_HTML/*.html"
echo "- Solutions: $OUTPUT_SOLUTIONS/*.html"
echo "- PDF:       $OUTPUT_PDF/*.pdf"