# DSP Intuition｜用直覺學訊號處理（Python 互動式教材）

本專案提供**從直覺入門到工程實戰**的數位訊號處理（DSP）學習資源，所有範例皆以 Python（NumPy、SciPy、Matplotlib）實作與視覺化，**所有 Notebook 皆已預先執行並保留圖表輸出，在 GitHub 上免安裝即可直接瀏覽圖文結果**：

1. **初學者互動主線（推薦入門）**：位於 [curriculum/01_beginner/](curriculum/01_beginner/README.md)，8 份 Jupyter Notebook（`00`～`07`），從生活直覺與動手改參數開始。
2. **進階實戰與工程專題**：位於 [curriculum/02_advanced/](curriculum/02_advanced/README.md)，8 份 Jupyter Notebook（`08`～`15`），延續同樣的白話直覺與實例，深入 DAC 重建、相位延遲、Z 轉換、Welch PSD、FIR 設計、LMS 自適應濾波、AR 譜估計與多速率處理。
3. **原始論文版參考封存**：原 12 篇雙語論文風格文章與 [solutions/](solutions/) 36 題實測解答保留於 [docs/archive_articles/](docs/archive_articles/)，供查閱嚴謹數學推導與數值驗證表。

This repository provides a **progressive interactive** signal processing curriculum in Jupyter Notebooks (`00`–`15`), plus archived paper-style references:

1. **Beginner Track (`00`–`07`)**: [curriculum/01_beginner/](curriculum/01_beginner/README.md) — intuition-first interactive notebooks.
2. **Advanced Track (`08`–`15`)**: [curriculum/02_advanced/](curriculum/02_advanced/README.md) — practical engineering topics in the same approachable style.
3. **Archived Paper Series**: [docs/archive_articles/](docs/archive_articles/) & [solutions/](solutions/) — original 12 bilingual deep-dive articles and 36 worked exercises.

## 初學者學習路線 Beginner Track ([curriculum/01_beginner/](curriculum/01_beginner/README.md))

| 單元 | Notebook | 主題 Topic | 原始論文參考 |
|---|---|---|---|
| 00 | [00_hello_signal.ipynb](curriculum/01_beginner/00_hello_signal.ipynb) | 訊號是什麼？振幅、頻率、相位與疊加 | [01-intro.md](docs/archive_articles/01-intro.md) |
| 01 | [01_sampling_and_aliasing.ipynb](curriculum/01_beginner/01_sampling_and_aliasing.ipynb) | 取樣與混疊：為什麼車輪會倒轉？ | [01-intro.md](docs/archive_articles/01-intro.md) |
| 02 | [02_fft_intuition.ipynb](curriculum/01_beginner/02_fft_intuition.ipynb) | 頻域直覺：用 `rfft` 拆解混合波 | [02-fft.md](docs/archive_articles/02-fft.md) |
| 03 | [03_windowing_and_leakage.ipynb](curriculum/01_beginner/03_windowing_and_leakage.ipynb) | 頻譜洩漏、Hann 窗與解析度迷思 | [02-fft.md](docs/archive_articles/02-fft.md) |
| 04 | [04_filtering_basics.ipynb](curriculum/01_beginner/04_filtering_basics.ipynb) | 移動平均與 Butterworth 低通濾波器 | [03-convolution.md](docs/archive_articles/03-convolution.md) |
| 05 | [05_stft_spectrogram.ipynb](curriculum/01_beginner/05_stft_spectrogram.ipynb) | STFT 與頻譜圖：看見時間的變化 | [04-stft.md](docs/archive_articles/04-stft.md) |
| 06 | [06_wavelet_denoising.ipynb](curriculum/01_beginner/06_wavelet_denoising.ipynb) | 多尺度放大鏡：Haar 小波去噪 | [05-wavelets.md](docs/archive_articles/05-wavelets.md) |
| 07 | [07_ecg_capstone.ipynb](curriculum/01_beginner/07_ecg_capstone.ipynb) | 實戰小專題：ECG 去噪與心率偵測 | [06-end-to-end.md](docs/archive_articles/06-end-to-end.md) |

## 進階工程專題 Advanced Track ([curriculum/02_advanced/](curriculum/02_advanced/README.md))

| 單元 | Notebook | 主題 Topic | 原始論文參考 |
|---|---|---|---|
| 08 | [08_reconstruction_and_quantization.ipynb](curriculum/02_advanced/08_reconstruction_and_quantization.ipynb) | DAC 重建（ZOH vs 線性 vs Sinc）與量化極限 | [01-intro.md](docs/archive_articles/01-intro.md) |
| 09 | [09_phase_delay_and_circular_conv.ipynb](curriculum/02_advanced/09_phase_delay_and_circular_conv.ipynb) | 相位延遲／群延遲與 FFT 循環卷積補零陷阱 | [03-convolution.md](docs/archive_articles/03-convolution.md) |
| 10 | [10_z_transform_and_stability.ipynb](curriculum/02_advanced/10_z_transform_and_stability.ipynb) | Z 轉換與極零點：為什麼系統會發散爆炸？ | [07-z-transform.md](docs/archive_articles/07-z-transform.md) |
| 11 | [11_psd_and_welch.ipynb](curriculum/02_advanced/11_psd_and_welch.ipynb) | 功率譜密度（PSD）：Welch 法實戰 | [08-statistical-psd.md](docs/archive_articles/08-statistical-psd.md) |
| 12 | [12_fir_filter_design.ipynb](curriculum/02_advanced/12_fir_filter_design.ipynb) | FIR 濾波器設計：窗函數法 vs Parks–McClellan | [09-fir-design.md](docs/archive_articles/09-fir-design.md) |
| 13 | [13_adaptive_filtering_lms.ipynb](curriculum/02_advanced/13_adaptive_filtering_lms.ipynb) | 自適應濾波（LMS / NLMS）：主動抗噪耳機原理 | [10-adaptive-filtering.md](docs/archive_articles/10-adaptive-filtering.md) |
| 14 | [14_parametric_spectral_ar.ipynb](curriculum/02_advanced/14_parametric_spectral_ar.ipynb) | 短資料的救星：AR 參數化譜估計 | [11-parametric-spectral.md](docs/archive_articles/11-parametric-spectral.md) |
| 15 | [15_multirate_dsp.ipynb](curriculum/02_advanced/15_multirate_dsp.ipynb) | 多速率處理：降取樣、升取樣與分數倍變速 | [12-multirate.md](docs/archive_articles/12-multirate.md) |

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
dsp-intuition/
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