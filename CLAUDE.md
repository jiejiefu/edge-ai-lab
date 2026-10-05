# Signal Processing Series — CLAUDE Context

## Project Overview
A twelve-article series on signal processing, written in a paper-style format with bilingual (Chinese primary, English secondary) presentation. Articles cover fundamentals from intro through advanced multirate processing.

## Directory Structure
```
signal-processing/
├── articles/          # 12 articles: 01-intro.md → 12-multirate.md
├── assets/            # 30 generated figures (PNG)
├── scripts/           # 12 figure generation scripts (Python)
├── templates/         # markdown-article-template.md
├── tools/             # build_series.sh (Pandoc HTML/PDF build)
├── README.md          # Project overview and execution guide
├── requirements.txt   # Python dependencies
└── CLAUDE.md          # This file
```

## Article Map
| # | File | Topic | Status |
|---|------|-------|--------|
| 01 | articles/01-intro.md | 訊號處理入門 (Intro to Signal Processing) | ✅ Publishable |
| 02 | articles/02-fft.md | 頻域分析與傅立葉變換 (FFT & Frequency Domain) | ✅ Publishable |
| 03 | articles/03-convolution.md | 濾波與卷積 (Filtering & Convolution) | ✅ Publishable |
| 04 | articles/04-stft.md | 時頻分析與 STFT (Time-Frequency Analysis) | ✅ Publishable |
| 05 | articles/05-wavelets.md | 深入小波技術 (Advanced Wavelets) | ✅ Publishable |
| 06 | articles/06-end-to-end.md | 實務案例與可再現性 (End-to-End Case Study) | ✅ Publishable |
| 07 | articles/07-z-transform.md | Z 轉換與數位系統分析 (Z-Transform & Digital Systems) | ✅ Publishable |
| 08 | articles/08-statistical-psd.md | 統計訊號處理與 PSD (Statistical Signal & PSD) | ✅ Publishable |
| 09 | articles/09-fir-design.md | FIR 濾波器設計 (FIR Filter Design) | ✅ Publishable |
| 10 | articles/10-adaptive-filtering.md | 自適應濾波 (Adaptive Filtering) | ✅ Publishable |
| 11 | articles/11-parametric-spectral.md | 參數化譜估計 (Parametric Spectral Estimation) | ✅ Publishable |
| 12 | articles/12-multirate.md | 多速率訊號處理 (Multirate Signal Processing) | ✅ Publishable |

## Style Guidelines
- **Language**: Chinese primary body text, English secondary (preceding paragraph or paired)
- **Structure**: Abstract → Introduction → Theory → Methods → Implementation → Results → Discussion → Conclusion → Figures → References → Appendix
- **Formulas**: LaTeX inline `$$...$$` or display math
- **Code**: Python with NumPy, SciPy, Matplotlib, PyWavelets
- **Figures**: Stored in `assets/`, referenced with relative paths `assets/figXX_*.png`
- **Citation style**: GB/T 7714-2015 (Chinese) / IEEE (English)

## Dependencies
- Python 3.10+ with: numpy, scipy, matplotlib, PyWavelets
- Pandoc (optional, for HTML/PDF build via `tools/build_series.sh`)

## Build Commands
```bash
# Install dependencies
pip install -r requirements.txt

# Generate all figures (python3.10 recommended)
for f in scripts/*_demo.py; do python3.10 "$f"; done

# Build HTML/PDF (requires pandoc + xelatex)
bash tools/build_series.sh
```

## Known Issues (as of 2026-05-16, series complete)
- **All resolved**: 12/12 articles written, 12/12 scripts created, all 30 figures generated successfully
- **Legacy figure**: `fig01_wavelet_demo.png` from old `generate_demo.py` still in assets/ (can be removed)
- **API compatibility notes**: `scipy.signal.lpc` not available in scipy 1.14.1 — script 11 uses custom Yule-Walker implementation; `remez` uses `weight=` keyword; `resample_poly` has no `fs` parameter
