---
title: "時頻分析與 STFT（系列第四篇）"
author: "Signal Processing Team"
date: "2026-04-23"
layout: article
tags:
  - signal-processing
  - stft
  - spectrogram
  - python
---

> **← [上一篇：濾波與卷積](03-convolution.md) | [系列目錄](../README.md) | [下一篇：深入小波技術 →](05-wavelets.md)**

# Abstract 摘要

本篇介紹時頻分析的核心概念與短時傅立葉變換（STFT），以及如何繪製時頻圖（spectrogram）以觀察信號在時間與頻率上的局部特性。從加窗傅立葉變換的數學公式出發，推導 STFT 的定義與物理意義；討論時頻解析度的不確定性原理（Heisenberg–Gabor limit）；並以 Python 實作展示如何對頻率跳躍信號進行 STFT 分析與視覺化。

This article introduces the core concept of time-frequency analysis and the Short-Time Fourier Transform (STFT), and demonstrates how to plot spectrograms to observe the local time-frequency characteristics of a signal. Starting from the windowed Fourier transform, it derives the STFT definition and physical interpretation, discusses the time-frequency uncertainty principle (Heisenberg–Gabor limit), and presents a Python implementation of STFT analysis and visualization for a frequency-hopping signal.

---

# Introduction 引言

標準傅立葉變換揭示了信號的全局頻譜結構，卻丟失了頻率成分隨時間變化的信息。對於語音、音樂、雷達回波以及生物醫學信號等非平穩信號，僅僅知道「哪些頻率存在」是不夠的——我們還需要知道「這些頻率何時出現」。短時傅立葉變換（STFT）通過引入滑動窗口，在時間軸上局部化頻譜估計，從而獲得時間-頻率平面上的能量分佈圖，即時頻圖（spectrogram）。

The standard Fourier transform reveals the global spectral structure of a signal but discards information about how frequency content evolves over time. For non-stationary signals such as speech, music, radar echoes, and biomedical signals, knowing "which frequencies are present" is insufficient — we also need to know "when these frequencies occur." The Short-Time Fourier Transform (STFT) localizes spectral estimation along the time axis by introducing a sliding window, producing an energy distribution map in the time-frequency plane known as the spectrogram.

---

# Theory Background 理論背景

## STFT 的數學定義 Mathematical Definition of the STFT

給定連續時間信號 $x(t)$ 與窗函數 $w(t)$，STFT 定義為：

$$
X(t, f) = \int_{-\infty}^{\infty} x(\tau) \, w(\tau - t) \, e^{-j2\pi f (\tau - t)} \, d\tau
$$

其離散形式為：

$$
X[m, k] = \sum_{n=0}^{N-1} x[n] \, w[n - mR] \, e^{-j2\pi k n / N}
$$

其中 $m$ 為時間幀索引，$k$ 為頻率 bin 索引，$R$ 為幀移（hop size）。頻譜圖即為 $|X[m, k]|^2$，表示能量在時間-頻率平面上的分佈。

For a continuous signal $x(t)$ and window function $w(t)$, the STFT is defined as:

$$
X(t, f) = \int_{-\infty}^{\infty} x(\tau) \, w(\tau - t) \, e^{-j2\pi f (\tau - t)} \, d\tau
$$

Its discrete form is:

$$
X[m, k] = \sum_{n=0}^{N-1} x[n] \, w[n - mR] \, e^{-j2\pi k n / N}
$$

where $m$ is the time-frame index, $k$ is the frequency-bin index, and $R$ is the hop size. The spectrogram is $|X[m, k]|^2$, representing the energy distribution in the time-frequency plane.

## 時頻解析度的不確定性原理 Time-Frequency Uncertainty Principle

海森堡-加伯極限（Heisenberg–Gabor limit）指出，時間解析度 $\Delta t$ 與頻率解析度 $\Delta f$ 的乘積存在下限：

$$
\Delta t \cdot \Delta f \geq \frac{1}{4\pi}
$$

這意味著我們無法同時獲得任意精細的時間解析度與頻率解析度。窗長 $L$ 是控制這一取捨的核心參數：長窗口提供良好的頻率解析度但犧牲時間定位能力；短窗口則相反。高斯窗口因其在該不確定性意義上的最優性，常被用作分析窗口。

The Heisenberg–Gabor limit states that the product of time resolution $\Delta t$ and frequency resolution $\Delta f$ has a lower bound:

$$
\Delta t \cdot \Delta f \geq \frac{1}{4\pi}
$$

This means we cannot simultaneously achieve arbitrarily fine time resolution and frequency resolution. The window length $L$ is the key parameter controlling this trade-off: a long window provides good frequency resolution at the expense of time localization, and vice versa. The Gaussian window, being optimal in the sense of this uncertainty bound, is frequently used as an analysis window.

## 窗口函數的選擇 Window Function Selection

常見的窗口函數包括：

- **矩形窗 (Rectangular)**：主瓣最窄，頻率解析度最佳，但旁瓣衰減差，洩漏嚴重。
- **漢寧窗 (Hanning)**：主瓣稍寬，但旁瓣衰減良好，是通用分析的首選。
- **海明窗 (Hamming)**：與漢寧窗類似，但在靠近窗口邊界處略有不同，常用於語音處理。
- **高斯窗 (Gaussian)**：在時頻不確定性意義上最優，適用於需要平衡解析度的場景。
- **布萊克曼窗 (Blackman)**：旁瓣衰減極佳（-74 dB），但主瓣顯著變寬。

Common window functions include:

- **Rectangular**: narrowest main lobe, best frequency resolution, but poor side-lobe attenuation and severe leakage.
- **Hanning**: slightly wider main lobe with good side-lobe attenuation; the default choice for general-purpose analysis.
- **Hamming**: similar to Hanning but slightly different near window boundaries; commonly used in speech processing.
- **Gaussian**: optimal in the time-frequency uncertainty sense, suitable for balanced resolution requirements.
- **Blackman**: excellent side-lobe attenuation (‑74 dB) at the cost of a substantially wider main lobe.

## 頻譜洩漏與加窗效應 Spectral Leakage and Windowing Effects

當信號頻率不與 DFT 的離散頻率 bin 對齊時，能量會洩漏到相鄰頻率 bin 中，稱為頻譜洩漏（spectral leakage）。加窗通過平滑截斷邊界來減輕洩漏，但代價是主瓣展寬，降低了分辨相近頻率成分的能力。零填充（zero-padding）雖然能提高頻譜的視覺平滑度，但並不能提高真實的頻率解析度。

When a signal frequency does not align with the discrete DFT frequency bins, energy leaks into adjacent bins — a phenomenon known as spectral leakage. Windowing mitigates leakage by smoothing the truncation boundaries, at the cost of a widened main lobe that reduces the ability to resolve closely spaced frequency components. Zero-padding improves the visual smoothness of the spectrum but does not increase true frequency resolution.

---

# Materials & Methods 材料與方法

**數據**：使用模擬信號，包含在時間點 $t=0.5\,\text{s}$ 處從 40 Hz 跳變至 120 Hz 的頻率跳躍信號，用以測試 STFT 的時頻定位能力。

**工具**：SciPy 的 `signal.stft` 函數用於 STFT 計算，Matplotlib 用於時頻圖繪製。

**實作要點**：比較不同窗長（128、256、512 點）對時頻解析度的影響；觀測窗長變化時時間與頻率解析度之間的取捨。

**Data**: A simulated frequency-hopping signal that jumps from 40 Hz to 120 Hz at $t=0.5\,\text{s}$, designed to test the STFT's time-frequency localization capability.

**Tools**: SciPy's `signal.stft` function for STFT computation; Matplotlib for spectrogram visualization.

**Implementation highlights**: Compare the effect of different window lengths (128, 256, 512 samples) on time-frequency resolution; observe the trade-off between time and frequency resolution as window length varies.

---

# Python Implementation & Visualization 實作與視覺化

以下程式碼展示 STFT 的完整流程：生成頻率跳躍信號，使用漢寧窗計算 STFT，並繪製時頻圖。

The following code demonstrates the complete STFT workflow: generating a frequency-hopping signal, computing the STFT with a Hanning window, and plotting the spectrogram.

```python
import numpy as np
from scipy.signal import stft, get_window
import matplotlib.pyplot as plt

# Parameters
fs = 1000.0          # Sampling frequency (Hz)
N = 1024
T = 1.0 / fs
t = np.arange(N) * T

# Generate frequency-hopping signal
hop1 = np.sin(2 * np.pi * 40 * t[:N//2])
hop2 = np.sin(2 * np.pi * 120 * t[N//2:])
sig = np.concatenate([hop1, hop2])

# STFT with three different window lengths for comparison
window_lengths = [128, 256, 512]
fig, axes = plt.subplots(3, 1, figsize=(10, 8))

for i, nperseg in enumerate(window_lengths):
    f, t_stft, Zxx = stft(
        sig, fs=fs,
        window=get_window('hann', nperseg),
        nperseg=nperseg,
        noverlap=nperseg // 2
    )
    # Only plot up to Nyquist / 2 for clarity
    freq_limit = 200  # Hz
    f_idx = np.where(f <= freq_limit)[0]
    
    pcm = axes[i].pcolormesh(
        t_stft, f[f_idx], np.abs(Zxx[f_idx, :]),
        shading='gouraud', cmap='viridis'
    )
    axes[i].set_ylabel('Frequency [Hz]')
    axes[i].set_title(f'Window Length = {nperseg} samples')
    axes[i].grid(True, alpha=0.3)
    fig.colorbar(pcm, ax=axes[i], label='Magnitude')

axes[-1].set_xlabel('Time [sec]')
plt.tight_layout()
plt.savefig('assets/fig04_spectrogram.png', dpi=150)
plt.show()

# Compare Hanning vs Rectangular window
fig2, axes2 = plt.subplots(2, 1, figsize=(10, 5))

for idx, (win_name, win_func) in enumerate([('Hanning', 'hann'), ('Rectangular', 'boxcar')]):
    f, t_stft, Zxx = stft(
        sig, fs=fs,
        window=get_window(win_func, 256),
        nperseg=256,
        noverlap=128
    )
    f_idx = np.where(f <= 200)[0]
    pcm = axes2[idx].pcolormesh(
        t_stft, f[f_idx], np.abs(Zxx[f_idx, :]),
        shading='gouraud', cmap='inferno'
    )
    axes2[idx].set_ylabel('Frequency [Hz]')
    axes2[idx].set_title(f'{win_name} Window')
    fig2.colorbar(pcm, ax=axes2[idx], label='Magnitude')

axes2[-1].set_xlabel('Time [sec]')
plt.tight_layout()
plt.savefig('assets/fig04_window_compare.png', dpi=150)
plt.show()
```

- **Figure 1**: 不同窗長下的 STFT 時頻圖對比，展示時間解析度與頻率解析度的取捨 – assets/fig04_spectrogram.png
- **Figure 1**: STFT spectrograms with different window lengths, illustrating the trade-off between time resolution and frequency resolution – assets/fig04_spectrogram.png

- **Figure 2**: 漢寧窗與矩形窗的時頻圖對比，顯示窗口選擇對頻譜洩漏的影響 – assets/fig04_window_compare.png
- **Figure 2**: Spectrograms comparing Hanning and Rectangular windows, showing the impact of window choice on spectral leakage – assets/fig04_window_compare.png

---

# Results 結果

STFT 時頻圖清晰地展示了頻率在 $t=0.5\,\text{s}$ 處從 40 Hz 跳變至 120 Hz 的過程。窗長為 128 點時，時間解析度最佳，跳變邊界幾乎垂直，但頻率條帶較寬，無法精確區分兩個頻率附近的細節；窗長為 512 點時，頻率條帶明顯變窄，頻率解析度提升，但跳變邊界變得模糊，時間定位能力下降。256 點窗口在使用場景中提供了較為平衡的取捨。

窗函數的比較表明，矩形窗雖然頻率洩漏明顯（旁瓣能量高），但其主瓣最窄，適用於對頻率解析度要求極高且信號為純正弦的場景；漢寧窗則以略寬的主瓣換取大幅改善的洩漏抑制，在大多數應用中更為穩健。

The STFT spectrogram clearly reveals the frequency jump from 40 Hz to 120 Hz at $t=0.5\,\text{s}$. With a 128-sample window, time resolution is best — the transition boundary is nearly vertical — but the frequency bands are broad, preventing precise discrimination of nearby spectral details. With a 512-sample window, the frequency bands narrow considerably, improving frequency resolution, but the transition becomes blurred, degrading time localization. The 256-sample window offers a balanced trade-off for most use cases.

The window comparison shows that the rectangular window, despite exhibiting significant spectral leakage (high side-lobe energy), has the narrowest main lobe and is suitable when frequency resolution is paramount and the signal is purely sinusoidal. The Hanning window trades a slightly wider main lobe for greatly improved leakage suppression and is more robust in most applications.

---

# Discussion 討論

STFT 的局限性源於其固定的窗口長度——一旦選定窗長，整個時頻平面上的解析度即被鎖定。這一根本限制促成了小波分析（wavelet analysis）的發展，後者通過自適應的時頻「原子」在不同頻段採用不同的時間解析度。然而，STFT 的直觀性、計算效率和成熟的理論基礎使其仍是許多領域的首選工具。在實際應用中，建議先以不同窗長進行探索性分析，再根據具體需求選擇最優參數。

The limitation of the STFT stems from its fixed window length — once chosen, the resolution is locked across the entire time-frequency plane. This fundamental constraint motivated the development of wavelet analysis, which uses adaptive time-frequency atoms to achieve different time resolutions in different frequency bands. Nevertheless, the STFT's intuitiveness, computational efficiency, and well-established theoretical foundation make it the tool of choice in many domains. In practice, it is advisable to perform exploratory analysis with multiple window lengths before selecting the optimal parameters for a specific application.

---

# Conclusion 結論

STFT 直觀且易於實作，是解析時變信號的重要工具。通過本章的學習，讀者應能理解 STFT 的數學定義、時頻解析度的取捨原理以及窗口選擇的實務考量。下一篇文章將介紹小波變換，為非平穩信號提供更靈活的多分辨率分析框架。

The STFT is intuitive and straightforward to implement, making it an essential tool for analyzing time-varying signals. Through this chapter, readers should understand the STFT's mathematical definition, the principle of the time-frequency resolution trade-off, and practical considerations for window selection. The next article introduces the wavelet transform, offering a more flexible multi-resolution analysis framework for non-stationary signals.

---

# Appendix 附錄

本範例中使用的完整腳本存放於 `scripts/` 目錄。讀者可自行嘗試不同的窗口類型、窗長與重疊比例，觀察 STFT 結果的變化。對於需要更高時頻解析度的應用，建議參考第五篇的小波分析或 Choi-Williams 等二次型時頻分佈。

The complete scripts used in this example are located in the `scripts/` directory. Readers are encouraged to experiment with different window types, lengths, and overlap ratios to observe the corresponding changes in the STFT output. For applications requiring higher time-frequency resolution, refer to Article 5 on wavelet analysis or to quadratic time-frequency distributions such as the Choi-Williams distribution.

## 參考文獻 References

- Allen, J. B. & Rabiner, L. R. "A unified approach to short-time Fourier analysis and synthesis." *Proceedings of the IEEE*, 65(11):1558–1564, 1977. (Foundational STFT paper)
- Cohen, L. *Time-Frequency Analysis: Theory and Applications*. Prentice Hall, 1995. (Comprehensive treatment of time-frequency distributions)
- Oppenheim, A. V., Schafer, R. W., & Buck, J. R. *Discrete-Time Signal Processing*. Prentice Hall, 1999. (Chapter 10: short-time Fourier analysis)
- SciPy Signal Documentation. https://docs.scipy.org/doc/scipy/reference/signal.html (`stft`, `spectrogram`)
