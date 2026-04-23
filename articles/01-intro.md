---
title: "訊號處理入門：頻域與時頻分析（系列第一篇）"
author: "Signal Processing Team"
date: "2026-04-23"
keywords:
  - signal processing
  - wavelets
  - DWT
  - Python
  - visualization
layout: article
---

Abstract 摘要
本系列以圖文並茂的方式，從直覺出發，逐步介紹訊號處理核心概念，並透過 Python（NumPy、SciPy、Matplotlib、PyWavelets）產出可重現的圖示與演算法實作。This series uses visuals to explain signal processing fundamentals with Python.

Introduction / 背景
本篇以“取樣（Sampling）”、“頻域（Frequency domain）”與“時頻分析（Time–frequency analysis）”為起點，說明如何以圖示化方式理解訊號與系統。We begin with intuitive descriptions of sampling, the frequency domain, and time-frequency analysis.

Theory Background 理論背景
- 取樣與量化（Sampling and Quantization）— 將連續信號轉換為離散序列的過程與誤差。
- 傅立葉分析與頻域（Fourier Analysis and Frequency Domain）— 以頻譜解釋訊號組成。
- 小波與多解析度分析（Wavelets and Multiresolution Analysis）— 介紹基本概念與多尺度表示。

Materials & Methods 材料與方法
- 數據與模擬：生成含低頻與高頻成分的合成信號，並加入高斯雜訊。
- 工具：NumPy、SciPy、Matplotlib、PyWavelets。
- 實作要點：產生信號、對訊號進行離散小波分解（Discrete Wavelet Transform, DWT）、視覺化原始信號與分解係數。
- 示意圖：第一幅示意圖將用於 Figure 1。

Results 結果
- Figure 1 顯示原始信號與多層細節係數，說明不同尺度對頻率成分的表示能力。Figure 1: Wavelet decomposition (db4, level=5) – assets/fig01_wavelet_demo.png（若產出圖片命名不同，請對應調整路徑）

Discussion 討論
- 小波分析在非穩定或非平穩訊號上的優勢，以及本示例的限制（波形、層數與母小波的選取影響結果）。

Conclusion 結論
- 本篇提供了圖文並茂、可重現的入門框架，為後續章節鋪路，並建立研究性寫作的模板。

Figures 圖表清單
- Figure 1: Wavelet decomposition demonstration – assets/fig01_wavelet_demo.png

References 參考文獻
- Downey, A. B. Think DSP: Digital Signal Processing in Python. 2016. [English Think DSP]
- Mallat, S. A Wavelet Tour of Signal Processing. Academic Press, 1999. [English Wavelet Tour]
- Daubechies, I. Ten Lectures on Wavelets. SIAM, 1992. [English Ten Lectures on Wavelets]
- PyWavelets Documentation. https://pywavelets.readthedocs.io/ [PyWavelets]
- SciPy Cookbook – Signal Processing. https://scipy-cookbook.readthedocs.io/ [SciPy Cookbook]
- Smith, S. W. The Scientist and Engineer's Guide to Digital Signal Processing. dspguide.com, 1999. [DSP Guide]
- Pandoc User’s Guide. https://pandoc.org/MANUAL.html [Pandoc]
- CommonMark Spec. https://spec.commonmark.org/ [CommonMark]

理論推導與實作細節

- Nyquist 取樣定理：若信號包含最高頻率 f_max，取樣頻率 f_s 需滿足 f_s >= 2 f_max。
- 公式示例：X[k] = sum_{n=0}^{N-1} x[n] e^{-j 2π kn / N}，描述離散傅立葉變換的基本公式。
- 小波分析要點：a_j 與 d_j 的產生機制，及多解析度表示的直觀解釋。
- Python 實作示意：
```python
import numpy as np
import pywt
N = 2048; fs = 1000.0
t = np.arange(N) / fs
sig = np.sin(2*np.pi*5*t) + 0.5*np.sin(2*np.pi*50*t) + 0.25*np.random.randn(N)
coeffs = pywt.wavedec(sig, 'db4', level=5)
print([len(c) for c in coeffs])
```
- 圖表說明：下方的 Figure 1 將展示原始信號與多層小波分解的能量分佈，說明不同尺度對頻率分量的表示能力。

Appendix 附錄
- 程式碼片段與數據的說明與連結。
