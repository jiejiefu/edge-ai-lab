#!/usr/bin/env bash
set -euo pipefail

# Build the six-series in HTML and PDF using Pandoc (if available)
ROOT_DIR=$(cd "$(dirname "$0")/.." && pwd)
OUTPUT_HTML="$ROOT_DIR/build/html"
OUTPUT_PDF="$ROOT_DIR/build/pdf"
mkdir -p "$OUTPUT_HTML" "$OUTPUT_PDF"

MD_FILES=(
  "$ROOT_DIR/articles/01-intro.md"
  "$ROOT_DIR/articles/02-fft.md"
  "$ROOT_DIR/articles/03-convolution.md"
  "$ROOT_DIR/articles/04-stft.md"
  "$ROOT_DIR/articles/05-wavelets.md"
  "$ROOT_DIR/articles/06-end-to-end.md"
)
BASE_NAMES=(01-intro 02-fft 03-convolution 04-stft 05-wavelets 06-end-to-end)

echo "Starting series build (HTML & PDF) in: $ROOT_DIR"

for idx in "${!MD_FILES[@]}"; do
  md_file="${MD_FILES[$idx]}"
  base_name="${BASE_NAMES[$idx]}"
  html_out="$OUTPUT_HTML/$base_name.html"
  pdf_out="$OUTPUT_PDF/$base_name.pdf"
  echo "- Rendering $md_file -> $html_out | $pdf_out"
  if command -v pandoc >/dev/null 2>&1; then
    pandoc "$md_file" -s -o "$html_out" --mathjax
    pandoc "$md_file" -s --pdf-engine=xelatex -o "$pdf_out"
  else
    echo "  [WARN] pandoc not found. Skipping HTML/PDF generation for $md_file."
  fi
done

echo "Series build completed. Outputs (if Pandoc present):"
echo "- HTML: $OUTPUT_HTML/*.html"
echo "- PDF:  $OUTPUT_PDF/*.pdf"
