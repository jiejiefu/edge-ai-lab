---
title: "練習解答"
title_en: "Exercise Solutions"
author: "Signal Processing Team"
date: "2026-05-18"
layout: article
tags:
  - signal-processing
  - exercises
---

每篇正文的三道練習都附完整解答：中文與英文並列，每一題都有可執行的程式碼、量測結果表格、
以及解釋**機制**（而不只是數字）的段落。

A full worked solution for every exercise in the series. Each article has three
exercises; each solution file gives the method, the measured numbers, the
mechanism behind them, and the traps, in Chinese and English.

## 執行方式 Running

```bash
# 單篇 Single file
python3.10 solutions/01_solutions_demo.py

# 全部 All
for f in solutions/[01]*.py; do python3.10 "$f"; done
```

每支腳本會印出解答文件裡引用的**每一個數字**，並產生 `assets/solutions/solNN_*.png`。

Each script prints every number its markdown quotes, and writes its figures to
`assets/solutions/`.

## 解答索引 Solution Index

| # | 解答 Solutions | 對應正文 Article |
|---|--------------|----------------|
| 01 | [01_solutions.md](01_solutions.md) | [訊號處理入門 Intro to Signal Processing](../curriculum/02_advanced/01-intro.md) |
| 02 | [02_solutions.md](02_solutions.md) | [頻域分析與傅立葉變換 FFT & Frequency Domain](../curriculum/02_advanced/02-fft.md) |
| 03 | [03_solutions.md](03_solutions.md) | [濾波與卷積 Filtering & Convolution](../curriculum/02_advanced/03-convolution.md) |
| 04 | [04_solutions.md](04_solutions.md) | [時頻分析與 STFT Time-Frequency Analysis](../curriculum/02_advanced/04-stft.md) |
| 05 | [05_solutions.md](05_solutions.md) | [深入小波技術 Advanced Wavelets](../curriculum/02_advanced/05-wavelets.md) |
| 06 | [06_solutions.md](06_solutions.md) | [實務案例與可再現性 End-to-End Case Study](../curriculum/02_advanced/06-end-to-end.md) |
| 07 | [07_solutions.md](07_solutions.md) | [Z 轉換與數位系統分析 Z-Transform & Digital Systems](../curriculum/02_advanced/07-z-transform.md) |
| 08 | [08_solutions.md](08_solutions.md) | [統計訊號處理與 PSD Statistical Signal & PSD](../curriculum/02_advanced/08-statistical-psd.md) |
| 09 | [09_solutions.md](09_solutions.md) | [FIR 濾波器設計 FIR Filter Design](../curriculum/02_advanced/09-fir-design.md) |
| 10 | [10_solutions.md](10_solutions.md) | [自適應濾波 Adaptive Filtering](../curriculum/02_advanced/10-adaptive-filtering.md) |
| 11 | [11_solutions.md](11_solutions.md) | [參數化譜估計 Parametric Spectral Estimation](../curriculum/02_advanced/11-parametric-spectral.md) |
| 12 | [12_solutions.md](12_solutions.md) | [多速率訊號處理 Multirate Signal Processing](../curriculum/02_advanced/12-multirate.md) |

## 這份解答改變了什麼

Writing the solutions turned out to be an audit in its own right. Eleven of the
36 exercises contained a stated prediction that measurement contradicts. In every
case the solution reports the measured value and says so explicitly rather than
quietly reproducing the article's number. The list is in the repository's
`IMPROVEMENT_PLAN.md`.

The most instructive cases:

| Article | The exercise said | Measurement |
|---------|-------------------|-------------|
| 01 ex. 3 | $e^{j0.9n}u[n]$ has an ROC "containing" the unit circle | $\lvert z\rvert < 1$ **excludes** it, so that sequence has no DTFT either |
| 04 ex. 3 | amplitude ripple appears at *high* overlap | for a Hann window it appears at *low* overlap; the safe set is not monotone in the overlap ratio |
| 10 ex. 2 | $\mathrm{trace}(\lvert P - P^{\mathsf{T}}\rvert)$ measures symmetry loss | it is identically zero, because `trace` takes the diagonal of a skew-symmetric matrix |
| 11 ex. 1 | AR resolves "exactly" per the Rayleigh criterion | it resolves 3.7x finer; what Rayleigh predicts is the $1/N$ scaling, not the constant |
| 12 ex. 1 | any 50 Hz amplitude between 1.3 and 1.7 | 1.7 is impossible; the triangle inequality caps the sum at 1.5 |

## 慣例 Conventions

The solutions follow the same conventions as the articles: Chinese first, then
English; LaTeX in `$$…$$` on its own lines; bilingual figure captions; and every
number traceable to a printed measurement rather than recalled from memory.
