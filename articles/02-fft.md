---
title: "頻域分析與傅立葉變換（系列第二篇）"
author: "Signal Processing Team"
date: "2026-04-23"
layout: article
tags:
  - signal-processing
  - fft
  - frequency-domain
  - python
---

Abstract 摘要
本篇以頻域分析為核心，說明傅立葉變換、頻譜與窗函數的概念，並以 Python 實作與圖形展示頻域特性。This article focuses on frequency-domain analysis, explaining Fourier transforms, spectra, and windowing with Python demonstrations.

Introduction / 背景
在處理時間序列時，頻域提供觀察訊號結構的直觀視角。We start from the intuition that many signals揭示其頻率組成，並透過實作使概念具體化。

Theory Background 理論背景
- 連續與離散傅立葉變換（CFT vs DFT）及其關係。
- 頻譜、頻率分辨率與泄漏現象。
- 窗函數對頻譜的影響與選擇。

Materials & Methods 材料與方法
- 數據：同樣使用含混合頻成分的合成信號。
- 工具：NumPy、SciPy、Matplotlib、PyWavelets。
- 實作要點：計算 DFT/FFT、繪製頻譜、比較不同窗函數。

Results 結果
- Figure 1: Raw signal spectrum and windowed spectra under different windows (to be generated) – assets/fig02_fft_spectrum.png

Discussion 討論
- 频谱分析的解读、分辨率與泄漏的平衡，以及窗函數的取捨。We discuss interpretation, resolution, leakage, and window selection.

Conclusion 結論
- 掌握頻域分析基礎，為後續的時頻分析與小波方法鋪陳基礎。We establish a foundation for time-frequency analyses and wavelet methods.

Figures 圖表清單
- Figure 1: FFT spectrum with and without windowing – assets/fig02_fft_spectrum.png

References 參考文獻
- Oppenheim, A. V., Schafer, R. W., & Buck, J. R. Discrete-Time Signal Processing. Prentice Hall, 1999. (FFT basics)
- Smith, S. W. The Scientist and Engineer's Guide to Digital Signal Processing. dspguide.com. (FFT basics and practical examples)
- PyWavelets Documentation. https://pywavelets.readthedocs.io/ (Wavelets in Python)
- Pandoc User’s Guide. https://pandoc.org/MANUAL.html (Markdown to PDF/HTML workflows)
