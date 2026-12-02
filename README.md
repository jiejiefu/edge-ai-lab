# 訊號處理系列教學 Signal Processing Series

本專案提供**雙軌制**的訊號處理學習資源，所有範例皆以 Python（NumPy、SciPy、Matplotlib）實作與視覺化：

1. **初學者互動主線（推薦入門）**：位於 [curriculum/01_beginner/](curriculum/01_beginner/README.md)，以 8 份循序漸進的 Jupyter Notebook（`.ipynb`）從生活直覺與動手改參數開始，零公式壓力入門。
2. **進階理論參考軌（論文風格）**：位於 [curriculum/02_advanced/](curriculum/02_advanced/)，共 12 篇雙語文章與 [solutions/](solutions/) 36 題完整解答，涵蓋嚴謹數學推導與數值驗證。

This repository provides a **dual-track** signal processing curriculum with reproducible Python implementations:

1. **Beginner Interactive Track (Recommended starting point)**: 8 progressive Jupyter Notebooks in [curriculum/01_beginner/](curriculum/01_beginner/README.md) focused on intuition and hands-on experimentation.
2. **Advanced Reference Track (Paper-style)**: 12 bilingual articles in [curriculum/02_advanced/](curriculum/02_advanced/) with 36 worked solutions in [solutions/](solutions/).

## 初學者學習路線 Beginner Track ([curriculum/01_beginner/](curriculum/01_beginner/README.md))

| 單元 | Notebook | 主題 Topic | 對應進階文章 |
|---|---|---|---|
| 00 | [00_hello_signal.ipynb](curriculum/01_beginner/00_hello_signal.ipynb) | 訊號是什麼？振幅、頻率、相位與疊加 | [01-intro.md](curriculum/02_advanced/01-intro.md) |
| 01 | [01_sampling_and_aliasing.ipynb](curriculum/01_beginner/01_sampling_and_aliasing.ipynb) | 取樣與混疊：為什麼車輪會倒轉？ | [01-intro.md](curriculum/02_advanced/01-intro.md) |
| 02 | [02_fft_intuition.ipynb](curriculum/01_beginner/02_fft_intuition.ipynb) | 頻域直覺：用 `rfft` 拆解混合波 | [02-fft.md](curriculum/02_advanced/02-fft.md) |
| 03 | [03_windowing_and_leakage.ipynb](curriculum/01_beginner/03_windowing_and_leakage.ipynb) | 頻譜洩漏、Hann 窗與解析度迷思 | [02-fft.md](curriculum/02_advanced/02-fft.md) |
| 04 | [04_filtering_basics.ipynb](curriculum/01_beginner/04_filtering_basics.ipynb) | 移動平均與 Butterworth 低通濾波器 | [03-convolution.md](curriculum/02_advanced/03-convolution.md) |
| 05 | [05_stft_spectrogram.ipynb](curriculum/01_beginner/05_stft_spectrogram.ipynb) | STFT 與頻譜圖：看見時間的變化 | [04-stft.md](curriculum/02_advanced/04-stft.md) |
| 06 | [06_wavelet_denoising.ipynb](curriculum/01_beginner/06_wavelet_denoising.ipynb) | 多尺度放大鏡：Haar 小波去噪 | [05-wavelets.md](curriculum/02_advanced/05-wavelets.md) |
| 07 | [07_ecg_capstone.ipynb](curriculum/01_beginner/07_ecg_capstone.ipynb) | 實戰小專題：ECG 去噪與心率偵測 | [06-end-to-end.md](curriculum/02_advanced/06-end-to-end.md) |

## 進階理論文章目錄 Advanced Reference Index

| # | 檔案 File | 主題 Topic | 圖表 Figures |
|---|-----------|-----------|--------------|
| 01 | [01-intro.md](curriculum/02_advanced/01-intro.md) | 訊號處理入門 Intro to Signal Processing | fig01_sampling_aliasing, fig01_reconstruction, fig01_windowing |
| 02 | [02-fft.md](curriculum/02_advanced/02-fft.md) | 頻域分析與傅立葉變換 FFT & Frequency Domain | fig02_window_comparison, fig02_zero_padding, fig02_resolution |
| 03 | [03-convolution.md](curriculum/02_advanced/03-convolution.md) | 濾波與卷積 Filtering & Convolution | fig03_convolution |
| 04 | [04-stft.md](curriculum/02_advanced/04-stft.md) | 時頻分析與 STFT Time-Frequency Analysis | fig04_spectrogram, fig04_window_compare |
| 05 | [05-wavelets.md](curriculum/02_advanced/05-wavelets.md) | 深入小波技術 Advanced Wavelets | fig05_denoising, fig05_wp |
| 06 | [06-end-to-end.md](curriculum/02_advanced/06-end-to-end.md) | 實務案例與可再現性 End-to-End Case Study | fig06_pipeline |
| 07 | [07-z-transform.md](curriculum/02_advanced/07-z-transform.md) | Z 轉換與數位系統分析 Z-Transform & Digital Systems | fig07_polezero, fig07_freqz, fig07_impulse |
| 08 | [08-statistical-psd.md](curriculum/02_advanced/08-statistical-psd.md) | 統計訊號處理與 PSD Statistical Signal & PSD | fig08_psd_comparison, fig08_colored_noise, fig08_sinewave_psd |
| 09 | [09-fir-design.md](curriculum/02_advanced/09-fir-design.md) | FIR 濾波器設計 FIR Filter Design | fig09_window_method, fig09_pm_vs_window, fig09_impulse |
| 10 | [10-adaptive-filtering.md](curriculum/02_advanced/10-adaptive-filtering.md) | 自適應濾波 Adaptive Filtering | fig10_convergence, fig10_coefficients, fig10_stepsize |
| 11 | [11-parametric-spectral.md](curriculum/02_advanced/11-parametric-spectral.md) | 參數化譜估計 Parametric Spectral Estimation | fig11_short_data, fig11_ar_process, fig11_order_selection |
| 12 | [12-multirate.md](curriculum/02_advanced/12-multirate.md) | 多速率訊號處理 Multirate Signal Processing | fig12_decimation, fig12_rate_conversion, fig12_filterbank |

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
├── Makefile                    # Standard task runner (verify-notebooks, figures, build, clean)
├── pyproject.toml              # Modern Python project metadata & dependency groups
├── requirements.txt            # Pip-compatible dependency floors
├── README.md                   # Project overview & dual-track roadmap
├── CLAUDE.md                   # AI collaboration context & conventions
├── curriculum/                 # Learning tracks
│   ├── 01_beginner/            # Beginner interactive track (8 Jupyter notebooks + README)
│   └── 02_advanced/            # Advanced reference track (12 bilingual paper-style articles)
├── solutions/                  # 12 worked solution documents + verification scripts
├── scripts/
│   ├── theme.py                # Shared visual theme + DSP helpers
│   ├── 01_intro_demo.py … 12_multirate_demo.py
│   └── experiments/            # Private local experiments (gitignored)
├── assets/                     # 30 article PNGs + 37 solution PNGs
├── docs/                       # Project docs, release notes & article template
│   ├── IMPROVEMENT_PLAN.md
│   ├── RELEASE_NOTES.md
│   └── templates/
└── tools/                      # build_series.sh, verify_notebooks.py, pandoc filters & CSS
```

## 快速開始 Quick Start

```bash
# 1. 驗證所有初學者 Notebook（自動使用 .venv）
make verify-notebooks

# 2. 生成進階文章圖表 / 練習解答圖表
make figures
make solutions

# 3. 構建進階文章雙語 HTML（需 pandoc）；PDF 另外需要 xelatex + CJK 字型
make build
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