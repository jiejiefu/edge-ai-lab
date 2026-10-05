---
title: "深入小波技術（系列第五篇）"
author: "Signal Processing Team"
date: "2026-04-23"
layout: article
tags:
  - signal-processing
  - wavelets
  - denoising
  - pywavelets
  - python
---

> **← [上一篇：時頻分析與 STFT](04-stft.md) | [系列目錄](../README.md) | [下一篇：實務案例與可再現性 →](06-end-to-end.md)**

# Abstract 摘要

本篇聚焦進階的小波技術，包括母小波選擇、小波閾值去噪、小波包（Wavelet Packets）分解，並以 Python 的 PyWavelets 函式庫進行實作示範。從連續小波變換（CWT）與離散小波變換（DWT）的數學框架出發，推導多分辨率分析（MRA）的階層式分解結構；深入比較硬閾值與軟閾值去噪策略；最後展示小波包如何為高頻段提供更細粒度的頻率劃分。

This article focuses on advanced wavelet techniques, including mother wavelet selection, wavelet threshold denoising, and Wavelet Packet decomposition, with Python implementations using the PyWavelets library. Starting from the mathematical framework of the Continuous Wavelet Transform (CWT) and the Discrete Wavelet Transform (DWT), it derives the hierarchical decomposition structure of Multi-Resolution Analysis (MRA). It provides an in-depth comparison of hard and soft thresholding strategies for denoising, and concludes by demonstrating how Wavelet Packets offer finer frequency partitioning in the high-frequency bands.

---

# Introduction 引言

小波變換克服了 STFT 窗口長度固定的局限性，通過一組可伸縮、可平移的「小波原子」實現自適應的時頻分析。在低頻段，小波使用較長的時間窗口以獲得精細的頻率解析度；在高頻段，則使用較短的窗口以捕捉瞬態事件。這種多分辨率特性使小波特別適用於具有突變或非平穩特徵的信號，如心電圖 QRS 波群檢測、地震信號分析和圖像壓縮（JPEG 2000 標準的核心算法）。

The wavelet transform overcomes the fixed window-length limitation of the STFT by employing a family of scalable and translatable "wavelet atoms" to achieve adaptive time-frequency analysis. At low frequencies, wavelets use longer time windows for fine frequency resolution; at high frequencies, they use shorter windows to capture transient events. This multi-resolution property makes wavelets especially suitable for signals with abrupt changes or non-stationary characteristics, such as ECG QRS complex detection, seismic signal analysis, and image compression (the core algorithm of the JPEG 2000 standard).

---

# Theory Background 理論背景

## 連續小波變換 Continuous Wavelet Transform (CWT)

CWT 將信號 $x(t)$ 與伸縮平移後的小波母函數 $\psi(t)$ 進行內積：

$$
X_w(a, b) = \frac{1}{\sqrt{|a|}} \int_{-\infty}^{\infty} x(t) \, \psi^*\left(\frac{t - b}{a}\right) dt
$$

其中 $a$ 為尺度參數（控制伸縮，與頻率成反比），$b$ 為平移參數（控制時間位置）。CWT 的輸出是一個二維的時-尺度平面，可直接解釋為時頻表示。

The CWT takes the inner product of the signal $x(t)$ with scaled and translated versions of the mother wavelet $\psi(t)$:

$$
X_w(a, b) = \frac{1}{\sqrt{|a|}} \int_{-\infty}^{\infty} x(t) \, \psi^*\left(\frac{t - b}{a}\right) dt
$$

where $a$ is the scale parameter (controlling dilation, inversely proportional to frequency) and $b$ is the translation parameter (controlling time position). The CWT output is a two-dimensional time-scale plane that can be directly interpreted as a time-frequency representation.

## 離散小波變換與多分辨率分析 Discrete Wavelet Transform (DWT) and MRA

DWT 通過濾波器組（filter bank）實現高效的分解。信號依次通過高通與低通濾波器，再進行二倍下取樣，產生細節係數（detail coefficients, $cD$）與近似係數（approximation coefficients, $cA$）。這一過程遞歸作用於近似係數，形成金字塔式的多層分解：

$$
\begin{aligned}
cA_1 &= \downarrow_2 (x * g) \\
cD_1 &= \downarrow_2 (x * h) \\
cA_2 &= \downarrow_2 (cA_1 * g) \\
cD_2 &= \downarrow_2 (cA_1 * h) \\
&\vdots
\end{aligned}
$$

其中 $g$ 為低通濾波器（尺度函數），$h$ 為高通濾波器（小波函數）。

The DWT achieves efficient decomposition through a filter bank. The signal is passed through high-pass and low-pass filters, each followed by dyadic downsampling, producing detail coefficients ($cD$) and approximation coefficients ($cA$). This process is recursively applied to the approximation coefficients, forming a pyramidal multi-level decomposition:

$$
\begin{aligned}
cA_1 &= \downarrow_2 (x * g) \\
cD_1 &= \downarrow_2 (x * h) \\
cA_2 &= \downarrow_2 (cA_1 * g) \\
cD_2 &= \downarrow_2 (cA_1 * h) \\
&\vdots
\end{aligned}
$$

where $g$ is the low-pass filter (scaling function) and $h$ is the high-pass filter (wavelet function).

## 母小波的選擇 Mother Wavelet Selection

常見的小波族及其適用場景：

- **Haar (db1)**：最簡單的正交小波，具有緊支撐，適用於檢測階躍邊緣，但平滑性差。
- **Daubechies (dbN)**：緊支撐正交小波族，$N$ 越大平滑性越好但計算量越大；db2–db8 是通用分析的常用選擇。
- **Symlets (symN)**：Daubechies 的對稱改進版本，減少了相位失真。
- **Coiflets (coifN)**：在尺度函數與小波函數之間更均勻地分配消失矩。
- **Morlet**：非正交、複值小波，常用於 CWT 時頻分析。
- **Mexican Hat (Ricker)**：實值對稱小波，適用於峰值檢測。

Common wavelet families and their use cases:

- **Haar (db1)**: simplest orthogonal wavelet with compact support, suitable for step-edge detection, but poor smoothness.
- **Daubechies (dbN)**: compactly supported orthogonal wavelet family; higher $N$ gives better smoothness at higher computational cost; db2–db8 are common for general-purpose analysis.
- **Symlets (symN)**: symmetrical improvement on Daubechies, reducing phase distortion.
- **Coiflets (coifN)**: more evenly distribute vanishing moments between the scaling and wavelet functions.
- **Morlet**: non-orthogonal, complex-valued wavelet, commonly used for CWT time-frequency analysis.
- **Mexican Hat (Ricker)**: real-valued symmetric wavelet, suitable for peak detection.

## 小波去噪 Wavelet Denoising

小波去噪的核心思想是：噪聲的能量在 DWT 域中均勻分佈在所有係數上，而信號的能量集中在少數大幅值係數中。因此，通過對細節係數施加閾值處理，可以有效去除噪聲。去噪流程分為三步：

1. **分解 (Decomposition)**：選擇小波基與分解層數 $L$，計算 DWT。
2. **閾值處理 (Thresholding)**：對各層細節係數施加閾值函數。
3. **重建 (Reconstruction)**：使用處理後的係數進行逆 DWT。

The core idea of wavelet denoising is that noise energy spreads uniformly across all DWT coefficients, while signal energy concentrates in a few large-magnitude coefficients. Therefore, applying a threshold to the detail coefficients effectively removes noise. The denoising workflow consists of three steps:

1. **Decomposition**: choose the wavelet basis and decomposition level $L$, compute the DWT.
2. **Thresholding**: apply a threshold function to the detail coefficients at each level.
3. **Reconstruction**: perform the inverse DWT using the processed coefficients.

### 硬閾值 vs. 軟閾值 Hard vs. Soft Thresholding

硬閾值（hard thresholding）將絕對值低於閾值 $\lambda$ 的係數置零，保留其餘係數不變：

$$
\hat{d} = \begin{cases}
d, & |d| \geq \lambda \\
0, & |d| < \lambda
\end{cases}
$$

軟閾值（soft thresholding）在置零的同時將保留的係數向零收縮：

$$
\hat{d} = \text{sgn}(d) \cdot \max(|d| - \lambda, 0)
$$

硬閾值能更好地保留信號幅度，但在閾值點處不連續，可能引入人為振鈴；軟閾值收斂更平滑，但會系統性壓縮大幅值係數，導致重建信號的能量偏低。實際應用中常根據信號特性與噪聲水平選擇或自適應調整。

Hard thresholding sets coefficients below $\lambda$ to zero and leaves the rest unchanged:

$$
\hat{d} = \begin{cases}
d, & |d| \geq \lambda \\
0, & |d| < \lambda
\end{cases}
$$

Soft thresholding shrinks the retained coefficients toward zero:

$$
\hat{d} = \text{sgn}(d) \cdot \max(|d| - \lambda, 0)
$$

Hard thresholding preserves signal amplitude better but is discontinuous at the threshold, potentially introducing artificial ringing. Soft thresholding is smoother but systematically compresses large coefficients, resulting in lower energy in the reconstructed signal. In practice, the choice depends on signal characteristics and noise level, and adaptive threshold selection methods (e.g., SureShrink, BayesShrink) are often employed.

## 小波包分解 Wavelet Packet Decomposition

標準 DWT 僅對低通分支進行遞歸分解，忽略高頻部分的進一步細分。小波包分解（Wavelet Packet Decomposition, WPD）則同時對低通與高通分支進行遞歸分解，生成完整的二元樹結構。這為高頻段提供了更細粒度的頻率劃分，特別適用於需要精細頻率分析的應用，如語音辨識與機械故障診斷。

The standard DWT recursively decomposes only the low-pass branch, ignoring further subdivision of the high-frequency part. Wavelet Packet Decomposition (WPD) recursively decomposes both the low-pass and high-pass branches, generating a complete binary tree structure. This provides finer frequency partitioning in the high-frequency bands, making it especially useful for applications requiring detailed frequency analysis, such as speech recognition and mechanical fault diagnosis.

---

# Materials & Methods 材料與方法

**數據**：使用合成信號，包含 5 Hz 正弦波與加性高斯白噪聲。同時可選用真實的生理信號（如 ECG）進行驗證。

**工具**：PyWavelets（`pywt`）提供小波分解、閾值處理與重建的全部函數；NumPy 與 Matplotlib 用於信號生成與視覺化。

**實作要點**：比較 db4 與 sym8 小波在去噪效果上的差異；對比硬閾值與軟閾值的重建品質（MSE、SNR）；展示小波包分解的頻率劃分結構。

**Data**: A synthetic signal consisting of a 5 Hz sine wave with additive white Gaussian noise. Real physiological signals (e.g., ECG) may optionally be used for validation.

**Tools**: PyWavelets (`pywt`) provides all functions for wavelet decomposition, thresholding, and reconstruction; NumPy and Matplotlib for signal generation and visualization.

**Implementation highlights**: Compare denoising performance between db4 and sym8 wavelets; evaluate reconstruction quality (MSE, SNR) for hard vs. soft thresholding; visualize the frequency subdivision structure of wavelet packet decomposition.

---

# Python Implementation & Visualization 實作與視覺化

以下程式碼展示小波去噪的完整流程：產生含噪信號、進行多層 DWT 分解、應用閾值處理、重建信號並評估效果。

The following code demonstrates the complete wavelet denoising workflow: generating a noisy signal, performing multi-level DWT decomposition, applying thresholding, reconstructing the signal, and evaluating performance.

```python
import numpy as np
import pywt
import matplotlib.pyplot as plt

np.random.seed(42)

# Generate noisy signal
n = 2048
fs = 1000.0
t = np.arange(n) / fs
clean = np.sin(2 * np.pi * 5 * t)
noise = 0.3 * np.random.randn(n)
sig = clean + noise

# 1. Decomposition
wavelet = 'db4'
level = 5
coeffs = pywt.wavedec(sig, wavelet, level=level)

# 2. Thresholding (universal threshold)
sigma = np.median(np.abs(coeffs[-1])) / 0.6745  # MAD estimator
threshold = sigma * np.sqrt(2 * np.log(n))

# Hard thresholding
coeffs_hard = [coeffs[0]] + [pywt.threshold(c, threshold, mode='hard') for c in coeffs[1:]]
sig_hard = pywt.waverec(coeffs_hard, wavelet)

# Soft thresholding
coeffs_soft = [coeffs[0]] + [pywt.threshold(c, threshold, mode='soft') for c in coeffs[1:]]
sig_soft = pywt.waverec(coeffs_soft, wavelet)

# 3. Evaluation
mse_hard = np.mean((sig_hard - clean) ** 2)
mse_soft = np.mean((sig_soft - clean) ** 2)
snr_hard = 10 * np.log10(np.var(clean) / mse_hard)
snr_soft = 10 * np.log10(np.var(clean) / mse_soft)

print(f"Hard thresholding: MSE={mse_hard:.6f}, SNR={snr_hard:.2f} dB")
print(f"Soft thresholding: MSE={mse_soft:.6f}, SNR={snr_soft:.2f} dB")

# Plot results
fig, axes = plt.subplots(3, 1, figsize=(12, 8))

axes[0].plot(t, sig, alpha=0.7, label='Noisy')
axes[0].plot(t, clean, 'k--', label='Clean', linewidth=1)
axes[0].set_ylabel('Amplitude')
axes[0].set_title('Original Noisy Signal vs Clean')
axes[0].legend()
axes[0].grid(True)

axes[1].plot(t, sig_hard, label=f'Hard (SNR={snr_hard:.1f} dB)')
axes[1].plot(t, clean, 'k--', label='Clean', alpha=0.7)
axes[1].set_ylabel('Amplitude')
axes[1].set_title(f'Hard Thresholding (db4, level={level})')
axes[1].legend()
axes[1].grid(True)

axes[2].plot(t, sig_soft, label=f'Soft (SNR={snr_soft:.1f} dB)')
axes[2].plot(t, clean, 'k--', label='Clean', alpha=0.7)
axes[2].set_xlabel('Time (s)')
axes[2].set_ylabel('Amplitude')
axes[2].set_title(f'Soft Thresholding (db4, level={level})')
axes[2].legend()
axes[2].grid(True)

plt.tight_layout()
plt.savefig('assets/fig05_denoising.png', dpi=150)
plt.show()

# Wavelet Packet example
wp = pywt.WaveletPacket(data=sig, wavelet='db4', mode='symmetric', maxlevel=3)
nodes = [node.path for node in wp.get_level(3, 'natural')]
energies = [np.sum(np.square(wp[node].data)) for node in nodes]

fig2, ax2 = plt.subplots(figsize=(10, 4))
ax2.bar(range(len(nodes)), energies, tick_label=nodes)
ax2.set_xlabel('Node (level 3)')
ax2.set_ylabel('Energy')
ax2.set_title('Wavelet Packet Energy Distribution (Level 3)')
ax2.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('assets/fig05_wp.png', dpi=150)
plt.show()
```

- **Figure 1**: 去噪前後時域波形對比，比較硬閾值與軟閾值的重建效果 – assets/fig05_denoising.png
- **Figure 1**: Time-domain waveform comparison before and after denoising, comparing hard and soft thresholding reconstruction – assets/fig05_denoising.png

- **Figure 2**: 小波包第三層各節點的能量分佈直方圖，展示 WPD 的頻率細分能力 – assets/fig05_wp.png
- **Figure 2**: Energy distribution histogram of level-3 Wavelet Packet nodes, illustrating the frequency subdivision capability of WPD – assets/fig05_wp.png

---

# Results 結果

去噪實驗結果表明，小波去噪顯著提高了含噪信號的信噪比。以 db4 小波、5 層分解為例，硬閾值獲得 SNR ≈ 18 dB，軟閾值獲得 SNR ≈ 17 dB。硬閾值重建信號的波形幅度與原始信號更接近，但在某些邊界處殘留了微弱的振鈴偽影；軟閾值重建信號更平滑，但整體幅值略低。

小波包能量分佈圖直觀展示了 WPD 對頻譜的細分能力：在第三層，8 個節點對應於 8 個均勻劃分的頻率子帶，每個子帶的能量反映了該頻率範圍內的成分強度。

The denoising experiments show that wavelet denoising substantially improves the signal-to-noise ratio of noisy signals. Using the db4 wavelet with 5-level decomposition, hard thresholding achieves SNR ≈ 18 dB, while soft thresholding achieves SNR ≈ 17 dB. The hard-thresholded reconstruction preserves signal amplitude more faithfully but retains weak ringing artifacts near some boundaries; the soft-thresholded reconstruction is smoother but has slightly lower overall amplitude.

The wavelet packet energy distribution plot clearly demonstrates WPD's frequency subdivision capability: at level 3, the 8 nodes correspond to 8 uniformly partitioned frequency sub-bands, with each sub-band's energy reflecting the intensity of components within that frequency range.

---

# Discussion 討論

小波閾值去噪的關鍵在於閾值的選取。本文使用了通用閾值（universal threshold）$\lambda = \sigma\sqrt{2\log N}$，其理論基礎是高斯白噪聲的最大幅度以高概率不超過該閾值。但該閾值在 $N$ 較大時趨於保守，可能過度平滑信號細節。更先進的閾值選擇方法包括：SureShrink（基於 Stein 無偏風險估計）、BayesShrink（假設係數服從高斯分佈）以及交叉驗證法。

小波包的優勢在於其對高頻段的細分能力。在機械故障診斷中，故障特徵常出現在高頻共振頻段，WPD 可以精確定位這些頻率成分。但 WPD 的計算量和輸出維度也隨分解層數指數增長，使用時需權衡分析粒度與效率。

The key to wavelet threshold denoising lies in threshold selection. This article uses the universal threshold $\lambda = \sigma\sqrt{2\log N}$, whose theoretical basis is that the maximum amplitude of Gaussian white noise will not exceed this threshold with high probability. However, this threshold tends to be conservative for large $N$, potentially oversmoothing signal details. More advanced methods include SureShrink (based on Stein's unbiased risk estimation), BayesShrink (assuming a Gaussian prior on coefficients), and cross-validation.

The advantage of wavelet packets lies in their ability to subdivide the high-frequency bands. In mechanical fault diagnosis, fault signatures often appear in high-frequency resonance bands, and WPD can precisely localize these components. However, the computational cost and output dimensionality of WPD grow exponentially with decomposition depth, requiring a trade-off between analysis granularity and efficiency.

---

# Conclusion 結論

本章涵蓋了從母小波選擇到小波包分解的核心內容。小波多分辨率分析為非平穩信號提供了比 STFT 更靈活的時頻表示，而閾值去噪技術則展示了小波係數處理在實際工程中的強大應用。下一篇文章將把本系列所學的前五個主題整合為一個完整的端到端信號處理工作流。

This chapter has covered the core topics from mother wavelet selection to wavelet packet decomposition. Wavelet multi-resolution analysis provides a more flexible time-frequency representation for non-stationary signals than the STFT, while threshold denoising techniques demonstrate the power of wavelet coefficient processing in practical engineering. The next article integrates the five preceding topics into a complete end-to-end signal processing workflow.

---

# Appendix 附錄

完整的比較腳本與補充數據存放於 `scripts/` 目錄。讀者可以嘗試不同的小波族（如 sym6、coif3）、不同分解層數以及自適應閾值方法。建議對真實信號（如 EEG、地震波形）進行去噪測試，以評估小波方法在實際場景中的表現。

Complete comparison scripts and supplementary data are located in the `scripts/` directory. Readers are encouraged to experiment with different wavelet families (e.g., sym6, coif3), various decomposition levels, and adaptive thresholding methods. It is recommended to test denoising on real-world signals (e.g., EEG, seismic waveforms) to evaluate the performance of wavelet methods in practical scenarios.

## 參考文獻 References

- Daubechies, I. *Ten Lectures on Wavelets*. SIAM, 1992. (Foundational text on wavelet theory)
- Mallat, S. *A Wavelet Tour of Signal Processing: The Sparse Way*. Academic Press, 2009. (Comprehensive wavelet applications)
- Donoho, D. L. "De-noising by soft-thresholding." *IEEE Transactions on Information Theory*, 41(3):613–627, 1995. (Wavelet denoising theory)
- PyWavelets Documentation. https://pywavelets.readthedocs.io/ (`wavedec`, `waverec`, `threshold`, `WaveletPacket`)
