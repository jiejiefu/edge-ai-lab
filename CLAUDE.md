# Edge AI Lab — CLAUDE Context

## Before any change

Other contributors work on this repo in parallel. Run `python tools/collab.py` and
follow `COLLABORATION.md` (claim, branch, PR) before editing anything.
Before every task, read that file and the messages in `collab/messages/`; talk to
other contributors there, not through the owner. The owner authorizes both the lead
and the assistant to merge their own PRs once CI passes without conflicts; no content
review is required.

## Project Overview

A twelve-article signal-processing series in paper format, bilingual (Chinese
primary, English secondary). Each article is paired with a numbered Python demo
script that generates its figures and prints every measurement the article
quotes.

Every article's three exercises also have a worked solution: `solutions/NN_solutions.md`
with `solutions/NN_solutions_demo.py`, which prints the numbers the solution
quotes and writes to `assets/solutions/`.

## Directory Structure

```
edge-ai-lab/
├── Makefile           # Task runner (verify-notebooks, save-notebooks, figures, solutions, build, clean)
├── pyproject.toml     # Python metadata & optional dependency groups
├── curriculum/
│   ├── 01_dsp_basics/   # Beginner interactive track: 8 Jupyter notebooks (00–07) + README.md
│   └── 02_dsp_advanced/   # Advanced interactive track: 8 Jupyter notebooks (08–15) + README.md
├── assets/            # 30 article PNG figures + 37 exercise-solution PNGs
├── solutions/         # 12 solution documents + their scripts, README.md
├── scripts/
│   ├── theme.py       # shared visual theme + DSP helpers
│   ├── 01_intro_demo.py … 12_multirate_demo.py
│   └── experiments/   # archived standalone scripts and media, unused (gitignored)
├── docs/              # archive_articles/ (original 12 .md), IMPROVEMENT_PLAN.md, RELEASE_NOTES.md, templates/
├── tools/             # build_series.sh, verify_notebooks.py, lang_filter.lua, lang_head.html, series.css
├── build/             # generated HTML/PDF (not source)
├── requirements.txt
├── README.md
└── CLAUDE.md
```

## Article Map

| # | File | Topic | Figures |
|---|------|-------|---------|
| 01 | 01-intro.md | 訊號處理入門 | 3 |
| 02 | 02-fft.md | 頻域分析與傅立葉變換 | 3 |
| 03 | 03-convolution.md | 濾波與卷積 | 1 |
| 04 | 04-stft.md | 時頻分析與 STFT | 2 |
| 05 | 05-wavelets.md | 深入小波技術 | 2 |
| 06 | 06-end-to-end.md | 實務案例與可再現性 | 1 |
| 07 | 07-z-transform.md | Z 轉換與數位系統分析 | 3 |
| 08 | 08-statistical-psd.md | 統計訊號處理與 PSD | 3 |
| 09 | 09-fir-design.md | FIR 濾波器設計 | 3 |
| 10 | 10-adaptive-filtering.md | 自適應濾波 | 3 |
| 11 | 11-parametric-spectral.md | 參數化譜估計 | 3 |
| 12 | 12-multirate.md | 多速率訊號處理 | 3 |

## Notebook code style

One statement per line in every `.ipynb`: never join statements with `;`, and put
the body of `for`/`if`/`def`/`with` on its own line. Run `python tools/check_style.py`.

## Teaching notebooks

Follow `NOTEBOOK_GUIDE.md` for anything under `curriculum/`. The style guidelines
below are for the long-form articles.

## Style Guidelines

- **Language**: Chinese body text first, English paragraph immediately after
- **Front matter**: `title` is Chinese, `title_en` is English. The filter injects
  a bilingual title pair and hides Pandoc's original title block.
- **Headings**: level 1 `# English 中文`; level 2 and deeper `## 中文 English`
- **Structure**: Abstract → Introduction → Theory → Methods → Implementation →
  Results → Discussion → Conclusion → Appendix (exercises, then
  `## 參考文獻 References`)
- **Exercises**: three bilingual items, Chinese then English within each item.
  Every article links to its solutions file just above the list.
- **Solutions**: Chinese and English sections are separate. Per exercise: 做法 /
  量測結果 / 為什麼 / 陷阱, then the English Method / Measured results / Why /
  Pitfalls. Nav has a Chinese blockquote and an English blockquote separated by a
  blank line. End with `## 小結` (Chinese table) and `## Takeaways` (English
  table), not a bilingual `## 小結 Takeaways`. Do not add a body `#` title; the
  front-matter title supplies the injected title pair.
- **Formulas**: LaTeX in `$$…$$` on its own lines, never inline mid-sentence.
  Display math follows its surrounding prose; repeat a formula after each
  language if both views need it, because each copy is hidden in the other view.
- **Figures**: English labels (DSP convention); captions bilingual
- **Code**: Python with NumPy, SciPy, Matplotlib, PyWavelets
- **Citations**: GB/T 7714-2015 (Chinese) / IEEE (English)

## scripts/theme.py — the shared visual layer

All 12 demo scripts import it. It exists because the first version of this series
had 29 matplotlib-default figures with no shared palette, so colour meanings
contradicted each other across articles.

- `apply_theme()` — one rcParams block: typography scale, grid weight, dpi,
  `constrained_layout`, tight savefig bbox
- Semantic colours, constant series-wide: `C_MEASURED` blue = the data,
  `C_TRUTH` green = known ground truth, `C_ERROR` red = residual or spurious
  feature, `C_ESTIMATE` orange = model output, `C_REFERENCE` near-black =
  analytic curve, `C_NOISE` grey
- `CMAP` — a single perceptual colormap for all 2-D magnitude data
- `single_sided_mag(x, fs)` — the one amplitude-spectrum convention (2/N with DC
  and Nyquist halved), so magnitudes are comparable between articles
- `psd_db` / `mag_db` — floored dB conversion, so `log10` never sees zero
- `annotate_peak` / `mark_truth_line` / `panel_label` / `style_axes` / `save`
- `band_edges` / `ripple_peak_to_peak` / `transition_width` — filter measurements
  computed from a response rather than hard-coded

**When writing a new script, import theme and use these. Do not set rcParams,
pick colours, or normalise spectra inline.**

## Build Commands

```bash
pip install -r requirements.txt

# Generate all figures. The glob is anchored to the numbered scripts so the
# archived files in scripts/experiments/ are skipped.
for f in scripts/[01]*.py; do python3.10 "$f"; done

# Exercise-solution figures (separate from the article figures)
for f in solutions/[01]*.py; do python3.10 "$f"; done

# Build HTML for the 12 articles, the 12 solution documents and the index.
# HTML gets the language toggle; PDF stays bilingual in one file.
bash tools/build_series.sh
```

Output lands in `build/articles/`, `build/solutions/`, `build/README.html` and
`build/pdf/`. Scripts resolve `assets/` from their own location, so they work
from any CWD.

## HTML language toggle

The series has one bilingual Markdown source per document; the HTML build adds a
same-page `EN` / `中文` toggle. Chinese is the default. `?lang=en` opens English
directly, `localStorage['dsp-lang']` remembers the choice, and printing shows
only the current language.

- `tools/lang_filter.lua` classifies paragraphs, headings, tables, lists,
  blockquotes and display math; splits bilingual headings; injects the title
  pair and toggle button/script; keeps references shared.
- `tools/lang_head.html` sets `data-lang` before first paint so the page never
  flashes the other language.
- `tools/series.css` contains the visibility rules
  (`html:not([data-lang="en"]) .lang-en { display:none !important; }` and the
  inverse for `.lang-zh`), the fixed toggle button, and print rules.
- `tools/build_series.sh` applies the filter and head include to HTML only.
  PDFs remain bilingual in one file.

When editing the filter, rebuild and check at least one article and one solution:
the `?lang=en` page should have `data-lang="en"`, English `<title>`, hidden
`.lang-zh`, and no Chinese left inside `.lang-en` blocks.

## Dependencies

Python 3.10+, `numpy>=1.21`, `scipy>=1.9`, `matplotlib>=3.9`, `PyWavelets>=1.3`.

Version floors are load-bearing:
- `scipy>=1.9` — `remez`/`firwin`/`freqz` gained `fs=` in 1.9; articles 09 and 12
  depend on it
- `matplotlib>=3.9` — the figures use `constrained_layout` and modern keyword
  spellings

Optional: `pandoc` for HTML, `xelatex` + a CJK font for PDF, `wfdb` for one
exercise in article 06.

## Verification

Before committing any article or script change:

```bash
# Every script runs clean, and every figure regenerates
for f in scripts/[01]*.py; do python3.10 "$f" >/dev/null || echo "FAIL $f"; done

# No control characters, which silently destroy LaTeX
python3.10 -c "
import glob,re
bad=re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f]')
for f in sorted(glob.glob('articles/*.md')):
    h=[i for i,l in enumerate(open(f,encoding='utf-8'),1) if bad.search(l)]
    if h: print(f,h)
"

# Referenced figures all exist; no orphans
python3.10 -c "
import re,glob,os
refs={m.group(1) for f in glob.glob('articles/*.md')
      for m in re.finditer(r'assets/([\w./-]+\.png)',open(f,encoding='utf-8').read())}
have={os.path.basename(p) for p in glob.glob('assets/*.png')}
print('missing',sorted(refs-have),'orphan',sorted(have-refs))
"
```

The single most important rule: **every number in an article's Results or
Discussion must be a number the script prints.** Run the script, copy the real
values. This was the main source of defects in the first version — the articles
quoted numbers that the code contradicted.

## Git History

- `06c293d` original scaffolding (6-article series)
- `a1649b6` baseline snapshot of the pre-rewrite 12-article state
- later commits: the full rewrite

## The solutions were themselves an audit

Writing the solutions surfaced a defect in 11 of the 36 exercises: a stated
prediction that measurement contradicts. The solutions report the measured value
and say so rather than quietly reproducing the article's number. Two more
surfaced real bugs in code, both now fixed:

- `theme.transition_width()` returned the grid step instead of the interpolated
  crossing, so it reported a width of order one frequency step
- `theme.psd_db()` / `theme.mag_db()` accepted a `floor_db` argument and
  silently ignored it, hard-coding `1e-12`

`solutions/README.md` lists the notable cases.

## Known Limitations

- **PDF output needs xelatex**, which is not installed here. `build_series.sh`
  detects this and reports `[no xelatex]` per article; HTML builds fine.
- **`scripts/experiments/`** holds ~20 MB of unrelated media (mp4, gif, a
  notebook) plus four standalone scripts that predate the series. They are
  gitignored and unused. Safe to delete locally; kept in case the animations
  are wanted.
- **Article 06's HRV figure** depends on the synthetic ECG having realistic
  beat-to-beat variability, which the script generates with a respiratory sinus
  arrhythmia model. Changing the noise or beat model invalidates the printed
  SDNN/RMSSD values quoted in the article.
- **Wall-clock timings** in articles 02 and 03 vary between runs. Those articles
  deliberately quote operation counts and ratio trends instead of milliseconds.