# 訊號處理系列文章 Signal Processing Series

以論文風格呈現的訊號處理系列文章，雙語（中文為主、英文為輔），附可重現的 Python 腳本與生成的圖表。

A paper-style signal processing series, bilingual (Chinese primary, English secondary), with reproducible Python scripts and generated figures.

## 文章目錄 Article Index

| # | 檔案 File | 主題 Topic | 圖表 Figures |
|---|-----------|-----------|--------------|
| 01 | [01-intro.md](articles/01-intro.md) | 訊號處理入門 Intro to Signal Processing | fig01_sampling_aliasing, fig01_reconstruction, fig01_windowing |
| 02 | [02-fft.md](articles/02-fft.md) | 頻域分析與傅立葉變換 FFT & Frequency Domain | fig02_window_comparison, fig02_zero_padding, fig02_resolution |
| 03 | [03-convolution.md](articles/03-convolution.md) | 濾波與卷積 Filtering & Convolution | fig03_convolution |
| 04 | [04-stft.md](articles/04-stft.md) | 時頻分析與 STFT Time-Frequency Analysis | fig04_spectrogram, fig04_window_compare |
| 05 | [05-wavelets.md](articles/05-wavelets.md) | 深入小波技術 Advanced Wavelets | fig05_denoising, fig05_wp |
| 06 | [06-end-to-end.md](articles/06-end-to-end.md) | 實務案例與可再現性 End-to-End Case Study | fig06_pipeline |
| 07 | [07-z-transform.md](articles/07-z-transform.md) | Z 轉換與數位系統分析 Z-Transform & Digital Systems | fig07_polezero, fig07_freqz, fig07_impulse |
| 08 | [08-statistical-psd.md](articles/08-statistical-psd.md) | 統計訊號處理與 PSD Statistical Signal & PSD | fig08_psd_comparison, fig08_colored_noise, fig08_sinewave_psd |
| 09 | [09-fir-design.md](articles/09-fir-design.md) | FIR 濾波器設計 FIR Filter Design | fig09_window_method, fig09_pm_vs_window, fig09_impulse |
| 10 | [10-adaptive-filtering.md](articles/10-adaptive-filtering.md) | 自適應濾波 Adaptive Filtering | fig10_convergence, fig10_coefficients, fig10_stepsize |
| 11 | [11-parametric-spectral.md](articles/11-parametric-spectral.md) | 參數化譜估計 Parametric Spectral Estimation | fig11_short_data, fig11_ar_process, fig11_order_selection |
| 12 | [12-multirate.md](articles/12-multirate.md) | 多速率訊號處理 Multirate Signal Processing | fig12_decimation, fig12_rate_conversion, fig12_filterbank |

## 雙語 HTML 與語言切換 Bilingual HTML and Language Toggle

每篇文章只有一份雙語 Markdown 原始碼；HTML 由同一份來源產生，右上角的
`EN` / `中文` 按鈕可即時切換語言，不需要另開英文版頁面。預設顯示中文；
`?lang=en` 可直接開啟英文，選擇會記在 `localStorage` 的 `dsp-lang`，列印時
只輸出當前語言。

There is one bilingual Markdown source per article. The HTML is generated from
that source, and the top-right `EN` / `中文` button switches languages in place;
there is no separate English page. Chinese is the default, `?lang=en` opens
English directly, the choice is stored in `localStorage` under `dsp-lang`, and
printing shows only the current language.

Authoring rules:

- Front matter: `title` is Chinese, `title_en` is English; the filter injects a
  bilingual title pair and hides Pandoc's original title block.
- Level-1 headings use `# English 中文`; level-2 and deeper use
  `## 中文 English`.
- Body paragraphs are Chinese first, English immediately after. Tables, lists,
  blockquotes and figure captions follow the same order.
- Display math follows its surrounding prose. If both views need the formula,
  repeat it after each language; each copy is hidden in the other view.
- References are shared and remain visible in both views.

The HTML build uses `tools/lang_filter.lua` for classification and
`tools/lang_head.html` for pre-paint language initialisation; the stylesheet is
`tools/series.css`. PDF output is still bilingual in one file, because the
filter is applied to HTML only.

## 練習解答 Exercise Solutions

每篇的三道練習都有完整解答，附可執行的程式碼與 37 張量測圖：

Every article's three exercises have full worked solutions, with runnable code
and 37 measured figures. See [solutions/README.md](solutions/README.md).

```bash
for f in solutions/[01]*.py; do python3.10 "$f"; done
```

## 目錄結構 Directory Structure

```
signal-processing/
├── articles/          # 12 articles: 01-intro.md → 12-multirate.md
├── assets/            # 30 article PNG figures
│   └── solutions/     # 37 exercise-solution figures
├── solutions/         # 12 solution documents (NN_solutions.md) + their scripts
├── scripts/
│   ├── theme.py       # shared visual theme + DSP helpers (imported by all demos)
│   ├── 01_intro_demo.py … 12_multirate_demo.py
│   └── experiments/   # archived standalone scripts and media, not part of the series
├── templates/         # markdown-article-template.md
├── tools/             # build_series.sh, lang_filter.lua, lang_head.html, series.css
├── build/             # generated HTML/PDF (not source)
├── requirements.txt   # Python dependencies
├── README.md          # This file
└── CLAUDE.md          # Project context & status tracker
```

## 快速開始 Quick Start

```bash
# 安裝依賴 Install dependencies
pip install -r requirements.txt

# 生成所有圖表 Generate all figures
# The glob is anchored to the numbered scripts so archived experiments are skipped.
for f in scripts/[01]*.py; do python3.10 "$f"; done

# 或單獨執行 Run individual scripts
python3.10 scripts/01_intro_demo.py
python3.10 scripts/12_multirate_demo.py

# 構建雙語 HTML（需 pandoc）；PDF 另外需要 xelatex + CJK 字型
# Builds the 12 articles, the 12 solution documents and the series index.
# HTML gets the language toggle; PDF stays bilingual in one file.
bash tools/build_series.sh
```

Every script prints the measurements that the corresponding article quotes, so
article text can be checked against regenerated output. Each script also writes
to `assets/` resolved from its own location, so it works from any directory.

## 視覺樣式 Visual Style

All figures share one theme, defined in `scripts/theme.py`:

- One typography scale, grid weight and savefig policy
- Semantic colours that mean the same thing in every article — green is always a
  known ground truth, red is always an error or a spurious feature, blue is
  always the measured data
- A single perceptual colormap for all 2-D magnitude data, so colour carries the
  same intuition from one figure to the next
- `single_sided_mag()`, the one amplitude-spectrum convention used by every
  script, which makes magnitudes comparable across articles

Figure labels are in English throughout, following DSP convention; article text
and captions are bilingual.

## 技術棧 Tech Stack

- **Python 3.10+** with NumPy, SciPy, Matplotlib, PyWavelets
- **Pandoc** (optional, for HTML export)
- **XeLaTeX** with a CJK font (optional, for PDF export)