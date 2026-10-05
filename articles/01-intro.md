---
title: "訊號處理入門：從時域到頻域（系列第一篇）"
author: "Signal Processing Team"
date: "2026-04-23"
layout: article
tags:
  - signal-processing
  - sampling
  - DFT
  - python
  - visualization
---

> **← [系列目錄](../README.md) | [下一篇：頻域分析與 FFT →](02-fft.md)**

# Abstract 摘要

本系列以圖文並茂的方式，從直覺出發，逐步介紹訊號處理核心概念，並透過 Python（NumPy、SciPy、Matplotlib、PyWavelets）產出可重現的圖示與演算法實作。第一篇建立基礎：定義訊號處理的研究範疇，介紹時域與頻域的互補視角，討論取樣定理與混疊的工程意義，並以一個完整的 Python 範例展示從類比信號到數位頻譜的基本流程。

This series uses rich visualizations to build intuition for signal processing fundamentals, with reproducible Python implementations using NumPy, SciPy, Matplotlib, and PyWavelets. This first article establishes the foundation: it defines the scope of signal processing, introduces the complementary perspectives of the time domain and frequency domain, discusses the engineering significance of the sampling theorem and aliasing, and presents a complete Python example demonstrating the pipeline from analog signals to digital spectra.

---

# Introduction 引言

訊號處理是現代科技的核心技術之一。從智慧型手機中的語音通話降噪、醫學影像中的斷層重建，到地震預警系統中的波形分析，訊號處理的演算法無處不在。其核心目標是從觀測數據中提取資訊、去除干擾、並轉換為便於分析與決策的形式。

在直覺層面，任何訊號都可以從兩個互補的角度來審視：**時域（time domain）** 描述訊號如何隨時間變化；**頻域（frequency domain）** 則揭示訊號由哪些頻率成分構成。正如樂譜同時記錄了音符的時值（時域）與音高（頻域），訊號處理的許多技巧都在於巧妙地運用這兩種視角之間的轉換。

本系列共六篇，從基礎的傅立葉變換開始，逐步深入到卷積濾波、時頻分析、小波技術，最後以一個完整的端到端實務案例作結：

1. **本篇**：訊號處理基礎與取樣定理
2. **頻域分析與 FFT**：傅立葉變換與頻譜估計
3. **濾波與卷積**：時域與頻域的濾波器設計
4. **時頻分析與 STFT**：非平穩信號的短時傅立葉變換
5. **深入小波技術**：多分辨率分析與去噪
6. **實務案例與可再現性**：端到端工作流整合

Signal processing is a cornerstone of modern technology. From noise suppression in smartphone voice calls and tomographic reconstruction in medical imaging to waveform analysis in earthquake early-warning systems, signal processing algorithms are ubiquitous. Its core mission is to extract information from observed data, remove interference, and transform measurements into forms amenable to analysis and decision-making.

Intuitively, any signal can be examined from two complementary perspectives: the **time domain**, which describes how the signal evolves over time, and the **frequency domain**, which reveals the constituent frequency components. Just as a musical score simultaneously records the duration (time domain) and pitch (frequency domain) of notes, many signal processing techniques skillfully leverage transformations between these two viewpoints.

This series comprises six articles, progressing from the foundational Fourier transform through convolution filtering, time-frequency analysis, and wavelet techniques, concluding with a complete end-to-end case study:

1. **This article**: Signal processing fundamentals and the sampling theorem
2. **Frequency-domain analysis and FFT**: Fourier transform and spectrum estimation
3. **Filtering and convolution**: Filter design in time and frequency domains
4. **Time-frequency analysis and STFT**: Short-Time Fourier Transform for non-stationary signals
5. **Advanced wavelet techniques**: Multi-resolution analysis and denoising
6. **End-to-end case study**: Reproducible workflow integration

---

# Theory Background 理論背景

## 訊號的分類 Classification of Signals

訊號可按多種維度分類。在數位訊號處理中，最重要的分類是**連續時間訊號**與**離散時間訊號**。自然界中的物理量（聲壓、電壓、加速度）本質上是連續的，但電腦只能處理離散的數值序列。將連續訊號轉換為離散序列的過程稱為**取樣（sampling）**，是數位訊號處理的第一步。

$$
x_d[n] = x_a(nT_s), \quad n = 0, 1, 2, \dots
$$

其中 $T_s$ 為取樣間隔，$f_s = 1/T_s$ 為取樣頻率。

Signals can be classified along multiple dimensions. In digital signal processing, the most important distinction is between **continuous-time signals** and **discrete-time signals**. Physical quantities (sound pressure, voltage, acceleration) are inherently continuous, but computers can only process discrete numerical sequences. The conversion of a continuous signal into a discrete sequence is called **sampling**, the first step of digital signal processing.

$$
x_d[n] = x_a(nT_s), \quad n = 0, 1, 2, \dots
$$

where $T_s$ is the sampling interval and $f_s = 1/T_s$ is the sampling frequency.

## 取樣定理與混疊 The Sampling Theorem and Aliasing

奈奎斯特-夏農取樣定理（Nyquist–Shannon sampling theorem）是數位訊號處理的基石：若連續訊號的最高頻率分量為 $f_{	ext{max}}$，則取樣頻率 $f_s$ 必須滿足 $f_s \geq 2f_{	ext{max}}$，才能從離散樣本中無失真地重建原始訊號。若違反此條件，高頻成分會「偽裝」成低頻成分，產生所謂的**混疊（aliasing）**現象。

$$
f_s \geq 2 f_{	ext{max}}
$$

$f_s/2$ 稱為奈奎斯特頻率（Nyquist frequency），是離散系統能夠唯一表示的最高頻率。實務上，類比-數位轉換前通常會使用抗混疊濾波器（anti-aliasing filter）來衰減高於奈奎斯特頻率的成分。

The Nyquist–Shannon sampling theorem is the bedrock of digital signal processing: if the highest frequency component of a continuous signal is $f_{	ext{max}}$, the sampling frequency $f_s$ must satisfy $f_s \geq 2f_{	ext{max}}$ to allow lossless reconstruction of the original signal from its discrete samples. Violating this condition causes high-frequency components to masquerade as low-frequency ones, a phenomenon known as **aliasing**.

$$
f_s \geq 2 f_{	ext{max}}
$$

The frequency $f_s/2$ is called the Nyquist frequency, the highest frequency that can be uniquely represented in a discrete system. In practice, an anti-aliasing filter is applied before analog-to-digital conversion to attenuate components above the Nyquist frequency.

## 從時域到頻域 From Time Domain to Frequency Domain

傅立葉變換提供了從時域到頻域的橋樑。對於連續時間訊號 $x(t)$，其傅立葉變換定義為：

$$
X(f) = \int_{-\infty}^{\infty} x(t) \, e^{-j2\pi f t} \, dt
$$

在電腦上，我們使用其離散版本——**離散傅立葉變換（DFT）**：

$$
X[k] = \sum_{n=0}^{N-1} x[n] \, e^{-j2\pi k n / N}, \quad k = 0, 1, \dots, N-1
$$

DFT 將長度為 $N$ 的離散序列 $x[n]$ 映射到 $N$ 個離散頻率點 $X[k]$，每個 $|X[k]|^2$ 反映了該頻率成分的能量。快速傅立葉變換（FFT）是 DFT 的高效演算法，將計算複雜度從 $\mathcal{O}(N^2)$ 降低到 $\mathcal{O}(N \log N)$。

The Fourier transform provides the bridge from the time domain to the frequency domain. For a continuous-time signal $x(t)$, the Fourier transform is defined as:

$$
X(f) = \int_{-\infty}^{\infty} x(t) \, e^{-j2\pi f t} \, dt
$$

On a computer, we use its discrete counterpart — the **Discrete Fourier Transform (DFT)**:

$$
X[k] = \sum_{n=0}^{N-1} x[n] \, e^{-j2\pi k n / N}, \quad k = 0, 1, \dots, N-1
$$

The DFT maps a discrete sequence $x[n]$ of length $N$ to $N$ discrete frequency bins $X[k]$, where each $|X[k]|^2$ reflects the energy at that frequency component. The Fast Fourier Transform (FFT) is an efficient algorithm for computing the DFT, reducing the complexity from $\mathcal{O}(N^2)$ to $\mathcal{O}(N \log N)$.

---

# Materials & Methods 材料與方法

**數據**：使用合成信號，包含 5 Hz 與 50 Hz 兩個正弦分量，並疊加高斯白噪聲。該信號模擬了現實中常見的「低頻信號 + 高頻干擾 + 隨機噪聲」場景。

**工具**：NumPy 用於陣列運算與 FFT 計算，SciPy 的 `signal` 模組提供窗函數與濾波器函數，Matplotlib 用於多面板視覺化。

**實作要點**：
1. 生成合成信號並以時域波形展示。
2. 使用 FFT 計算頻譜，識別主要頻率分量。
3. 比較取樣頻率充足與不足兩種情況，觀察混疊效應。
4. 為後續文章鋪墊：展示同一信號的多種分析方法。

**Data**: A synthetic signal composed of two sinusoidal components at 5 Hz and 50 Hz, contaminated by additive white Gaussian noise. This signal simulates a common real-world scenario of "low-frequency signal + high-frequency interference + random noise."

**Tools**: NumPy for array operations and FFT computation; SciPy's `signal` module for window and filter functions; Matplotlib for multi-panel visualization.

**Implementation highlights**:
1. Generate the synthetic signal and visualize it in the time domain.
2. Compute the spectrum via FFT and identify the dominant frequency components.
3. Compare scenarios with adequate and insufficient sampling rates to observe aliasing.
4. Lay the groundwork for subsequent articles by demonstrating multiple analysis approaches on the same signal.

---

# Python Implementation & Visualization 實作與視覺化

以下程式碼展示了從合成信號生成到頻譜分析的完整流程，並繪製多面板圖來對比時域與頻域的視角。

The following code demonstrates the complete workflow from synthetic signal generation to spectrum analysis, using a multi-panel figure to contrast the time-domain and frequency-domain perspectives.

```python
import numpy as np
from scipy.fft import fft, fftfreq
from scipy.signal import get_window
import matplotlib.pyplot as plt

np.random.seed(42)

# ============================================================
# Parameters
# ============================================================
fs = 1000.0          # Sampling frequency (Hz) - well above Nyquist
T = 1.0 / fs
N = 2048
t = np.arange(N) * T
freqs_fft = fftfreq(N, T)[:N//2]  # Positive frequencies only

# ============================================================
# Generate synthetic signal
# ============================================================
f1, f2 = 5.0, 50.0
clean = np.sin(2 * np.pi * f1 * t) + 0.5 * np.sin(2 * np.pi * f2 * t)
noise = 0.25 * np.random.randn(N)
sig = clean + noise

print(f"Signal length: {N} samples at fs={fs} Hz")
print(f"Frequency components: {f1} Hz, {f2} Hz")
print(f"Nyquist frequency: {fs/2} Hz")

# ============================================================
# FFT spectrum
# ============================================================
X = fft(sig)
mag = 2.0 / N * np.abs(X[:N//2])

# ============================================================
# Aliasing demonstration (undersampled version)
# ============================================================
fs_low = 60.0       # Below Nyquist for 50 Hz component!
T_low = 1.0 / fs_low
N_low = int(N * fs_low / fs)
t_low = np.arange(N_low) * T_low
sig_low = np.sin(2 * np.pi * f1 * t_low) + 0.5 * np.sin(2 * np.pi * f2 * t_low)

X_low = fft(sig_low)
freqs_low = fftfreq(N_low, T_low)[:N_low//2]
mag_low = 2.0 / N_low * np.abs(X_low[:N_low//2])

# ============================================================
# Multi-panel visualization
# ============================================================
fig, axes = plt.subplots(2, 2, figsize=(12, 7))

# Panel A: Time-domain signal
axes[0, 0].plot(t[:500], sig[:500], label='Noisy signal')
axes[0, 0].plot(t[:500], clean[:500], 'k--', alpha=0.7, label='Clean components')
axes[0, 0].set_xlabel('Time (s)')
axes[0, 0].set_ylabel('Amplitude')
axes[0, 0].set_title('(a) Time Domain')
axes[0, 0].legend(fontsize=8)
axes[0, 0].grid(True, alpha=0.3)

# Panel B: Full spectrum
axes[0, 1].plot(freqs_fft, mag)
axes[0, 1].set_xlim(0, 100)
axes[0, 1].set_xlabel('Frequency (Hz)')
axes[0, 1].set_ylabel('Magnitude')
axes[0, 1].set_title('(b) Frequency Spectrum (fs = 1000 Hz)')
axes[0, 1].grid(True, alpha=0.3)

# Panel C: Zoomed spectrum around peaks
axes[1, 0].plot(freqs_fft, mag)
axes[1, 0].set_xlim(0, 60)
axes[1, 0].set_xlabel('Frequency (Hz)')
axes[1, 0].set_ylabel('Magnitude')
axes[1, 0].set_title('(c) Zoomed Spectrum (0-60 Hz)')
axes[1, 0].grid(True, alpha=0.3)
# Annotate peaks
for peak_freq in [f1, f2]:
    idx = np.argmin(np.abs(freqs_fft - peak_freq))
    axes[1, 0].axvline(peak_freq, color='r', linestyle='--', alpha=0.5)
    axes[1, 0].annotate(f'{peak_freq:.0f} Hz',
                        xy=(peak_freq, mag[idx]),
                        xytext=(peak_freq + 5, mag[idx] * 0.8),
                        arrowprops=dict(arrowstyle='->', color='r'))

# Panel D: Aliasing demonstration
axes[1, 1].plot(freqs_low, mag_low)
axes[1, 1].set_xlim(0, fs_low / 2)
axes[1, 1].set_xlabel('Frequency (Hz)')
axes[1, 1].set_ylabel('Magnitude')
axes[1, 1].set_title(f'(d) Aliasing (fs = {fs_low:.0f} Hz < 2 x 50 Hz)')
axes[1, 1].grid(True, alpha=0.3)
# Mark where 50 Hz gets aliased to
alias_freq = abs(50 - round(50 / fs_low) * fs_low)
axes[1, 1].axvline(alias_freq, color='orange', linestyle=':', linewidth=2,
                   label=f'Aliased 50 Hz -> {alias_freq:.0f} Hz')
axes[1, 1].legend(fontsize=8)

plt.tight_layout()
plt.savefig('assets/fig01_intro_overview.png', dpi=150)
plt.show()

# ============================================================
# Window comparison (brief teaser — full analysis in Article 2)
# ============================================================
fig2, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))

for ax, wname in zip([ax1, ax2], ['boxcar', 'hann']):
    w = get_window(wname, N)
    Xw = fft(sig * w)
    mag_w = 2.0 / N * np.abs(Xw[:N//2])
    ax.plot(freqs_fft, mag_w)
    ax.set_xlim(0, 100)
    ax.set_xlabel('Frequency (Hz)')
    ax.set_ylabel('Magnitude')
    ax.set_title(f'Window: {wname.capitalize()}')
    ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('assets/fig01_windowing.png', dpi=150)
plt.show()
```

- **Figure 1**: (a) 時域波形，展示乾淨信號與含噪信號的對比；(b) 全頻譜（0-500 Hz），可清楚辨識 5 Hz 與 50 Hz 峰值；(c) 局部放大頻譜（0-60 Hz）；(d) 取樣不足（60 Hz）導致的混疊現象 - assets/fig01_intro_overview.png
- **Figure 1**: (a) Time-domain waveform comparing clean and noisy signals; (b) Full spectrum (0-500 Hz) clearly showing the 5 Hz and 50 Hz peaks; (c) Zoomed spectrum (0-60 Hz); (d) Aliasing caused by insufficient sampling (60 Hz) - assets/fig01_intro_overview.png

- **Figure 2**: 矩形窗（boxcar）與漢寧窗（hann）的頻譜對比，展示窗函數對洩漏的初步影響 — 詳細分析見第二篇 - assets/fig01_windowing.png
- **Figure 2**: Spectrum comparison of Rectangular (boxcar) and Hanning windows, showing the preliminary effect of windowing on leakage — detailed analysis in Article 2 - assets/fig01_windowing.png

---

# Results 結果

圖 1(a) 的時域波形清楚地顯示了乾淨正弦分量與疊加噪聲後的對比——噪聲使原本平滑的波形變得毛躁，但主要振盪結構仍然可見。圖 1(b) 的頻譜在 5 Hz 和 50 Hz 處呈現兩個明確的峰值，對應於合成信號的兩個頻率分量，其幅度比（2:1）與設置一致。

圖 1(d) 展示了混疊的實際後果：當取樣頻率降至 60 Hz（低於 50 Hz 分量所需的 100 Hz）時，50 Hz 的峰值「偽裝」出現在 10 Hz 處（$50 - 1 	imes 60 = -10$，取絕對值後折回 10 Hz），與 5 Hz 的真實信號無法區分。這生動地說明了為什麼抗混疊濾波器在實際系統中至關重要。

圖 2 以矩形窗與漢寧窗對比，初步展示窗函數對頻譜洩漏的影響：矩形窗（boxcar）旁瓣能量較高，在 50 Hz 附近可見明顯洩漏；漢寧窗（Hanning）顯著抑制了旁瓣。完整的四窗函數比較與系統性選擇策略見第二篇。

The time-domain waveform in Fig. 1(a) clearly contrasts the clean sinusoidal components with the noisy signal - the noise roughens the waveform while the underlying oscillatory structure remains visible. The spectrum in Fig. 1(b) shows two distinct peaks at 5 Hz and 50 Hz, corresponding to the two synthesized frequency components with the prescribed 2:1 amplitude ratio.

Fig. 1(d) demonstrates the practical consequence of aliasing: when the sampling rate is reduced to 60 Hz (below the 100 Hz required for the 50 Hz component), the 50 Hz peak is "masqueraded" at 10 Hz ($50 - 1 \times 60 = -10$, folded back to 10 Hz in absolute value), becoming indistinguishable from the real 5 Hz signal. This vividly illustrates why anti-aliasing filters are essential in real-world systems.

Fig. 2 compares the rectangular and Hanning windows, providing a preliminary demonstration of windowing's effect on spectral leakage: the rectangular window exhibits higher side-lobe energy with visible leakage around 50 Hz; the Hanning window significantly suppresses side-lobes. The full four-window comparison and systematic selection strategy are covered in Article 2.

---

# Discussion 討論

本篇文章建立了後續五篇文章共同依賴的核心概念。取樣定理決定了信號處理系統的上限頻率，是所有數位處理的前提；時域與頻域的雙重視角則貫穿了整個系列。

值得注意的是，本文中展示的「加窗」操作在後續文章中將反覆出現：第二篇深入討論窗函數對頻譜估計的影響，提供四種窗函數的系統性比較與選擇策略；第三篇使用窗函數設計 FIR 濾波器；第四篇的 STFT 則將加窗從一次操作推廣為在時間軸上滑動的連續過程。取樣定理與混疊的討論也為後續小波變換（自適應多分辨率分析）提供了對比參照。

This article establishes the core concepts on which all five subsequent articles depend. The sampling theorem defines the upper frequency limit of any signal processing system and is a prerequisite for all digital processing. The dual time-domain and frequency-domain perspective runs throughout the entire series.

Notably, the "windowing" operation demonstrated here will reappear in later articles: Article 2 discusses windowing's impact on spectrum estimation in depth, providing a systematic comparison of four window functions and selection strategies; Article 3 uses window functions to design FIR filters; Article 4's STFT generalizes windowing from a one-time operation to a continuously sliding process. The discussion of sampling and aliasing also provides a reference point for the wavelet transform's adaptive multi-resolution analysis in Article 5.

---

# Conclusion 結論

本文介紹了訊號處理的核心基礎：時域與頻域的互補視角、取樣定理與混疊的工程意義，以及通過 Python 實作從合成信號到頻譜分析的完整流程。讀者現在應能理解：

1. 訊號可以從時域和頻域兩個角度觀察，兩者通過傅立葉變換聯繫。
2. 取樣頻率必須至少為信號最高頻率的兩倍，否則會發生混疊。
3. FFT 是分析信號頻率成分的基本工具。

下一篇將深入頻域分析，詳細討論 DFT/FFT 的數學細節、頻譜洩漏的機制以及窗函數的系統性選擇策略。

This article introduced the core foundations of signal processing: the complementary perspectives of the time and frequency domains, the engineering significance of the sampling theorem and aliasing, and a complete Python workflow from synthetic signal generation to spectrum analysis. Readers should now understand:

1. Signals can be examined from both time-domain and frequency-domain perspectives, linked by the Fourier transform.
2. The sampling frequency must be at least twice the highest signal frequency to avoid aliasing.
3. The FFT is a fundamental tool for analyzing the frequency composition of a signal.

The next article delves into frequency-domain analysis, discussing the mathematical details of the DFT/FFT, the mechanism of spectral leakage, and systematic strategies for window function selection.

---

# Appendix 附錄

## 完整程式碼

本章的所有程式碼整合在 `scripts/01_intro_demo.py` 中。讀者可修改 `fs`、`f1`、`f2` 等參數觀察不同設定對頻譜的影響。

## 建議練習

1. 將 `fs` 設為 30 Hz，觀察 5 Hz 與 50 Hz 分量會如何混疊，並嘗試解釋每個「偽峰值」的來源。
2. 嘗試使用 `scipy.signal.resample` 對信號進行降取樣，比較降取樣前後頻譜的差異。
3. 將高斯白噪聲改為粉紅噪聲，觀察不同噪聲色彩對頻譜的影響。

## 參考文獻

- Oppenheim, A. V., Schafer, R. W., & Buck, J. R. *Discrete-Time Signal Processing*. Prentice Hall, 1999. (Chapters 1-2: sampling and DFT fundamentals)
- Smith, S. W. *The Scientist and Engineer's Guide to Digital Signal Processing*. Available at https://dspguide.com. (Chapters 3, 8: ADC and the DFT)
- Proakis, J. G. & Manolakis, D. K. *Digital Signal Processing: Principles, Algorithms, and Applications*. Pearson, 2006. (Chapter 1: introduction to digital signal processing)

## Complete Code

All code from this article is consolidated in `scripts/01_intro_demo.py`. Readers can modify parameters such as `fs`, `f1`, and `f2` to observe the resulting changes in the spectrum.

## Suggested Exercises

1. Set `fs` to 30 Hz and observe how the 5 Hz and 50 Hz components alias. Attempt to explain the origin of each "false peak."
2. Use `scipy.signal.resample` to downsample the signal and compare the spectra before and after downsampling.
3. Replace the white Gaussian noise with pink noise and observe how different noise colors affect the spectrum.