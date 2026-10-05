# 訊號處理系列文章 Signal Processing Series

以論文風格呈現的訊號處理系列文章，雙語（中文為主、英文為輔），附可重現的 Python 腳本與生成的圖表。

A paper-style signal processing series, bilingual (Chinese primary, English secondary), with reproducible Python scripts and generated figures.

## 文章目錄 Article Index

| # | 檔案 File | 主題 Topic | 圖表 Figures |
|---|-----------|-----------|--------------|
| 01 | [01-intro.md](articles/01-intro.md) | 訊號處理入門 Intro to Signal Processing | fig01_intro_overview, fig01_windowing |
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

## 目錄結構 Directory Structure

```
signal-processing/
├── articles/          # 12 articles: 01-intro.md → 12-multirate.md
├── assets/            # 30 generated PNG figures
├── scripts/           # 12 figure generation scripts (Python)
├── templates/         # markdown-article-template.md
├── tools/             # build_series.sh (Pandoc HTML/PDF build)
├── requirements.txt   # Python dependencies
├── README.md          # This file
└── CLAUDE.md          # Project context & status tracker
```

## 快速開始 Quick Start

```bash
# 安裝依賴 Install dependencies
pip install -r requirements.txt

# 生成所有圖表 Generate all figures (python3.10 recommended)
for f in scripts/*_demo.py; do python3.10 "$f"; done

# 或單獨執行 Run individual scripts
python3.10 scripts/01_intro_demo.py
python3.10 scripts/12_multirate_demo.py

# 構建 HTML/PDF（需 pandoc + xelatex）Build HTML/PDF
bash tools/build_series.sh
```

## 技術棧 Tech Stack

- **Python 3.10+** with NumPy, SciPy, Matplotlib, PyWavelets
- **Pandoc** (optional, for HTML/PDF export)
- **XeLaTeX** (optional, for PDF with CJK support)
