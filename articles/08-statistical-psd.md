---
title: "統計訊號處理與 PSD 估計（系列第八篇）"
author: "Signal Processing Team"
date: "2026-05-16"
layout: article
tags:
  - signal-processing
  - statistical
  - psd
  - welch
  - python
---

> **← [上一篇：Z 轉換與數位系統分析](07-z-transform.md) | [系列目錄](../README.md) | [下一篇：FIR 濾波器設計 →](09-fir-design.md)**

# Abstract 摘要

本篇進入統計訊號處理領域，介紹隨機信號的分析方法。從自相關函數的定義出發，推導功率譜密度（PSD）的理論基礎，並比較三種經典的 PSD 估計方法：週期圖法（Periodogram）、Bartlett 方法與 Welch 方法。透過 Python 實作，讀者將學會如何從有限長度的噪聲信號中估計其頻譜特性，理解偏差-方差取捨（bias-variance tradeoff）在譜估計中的體現，並掌握不同方法的適用場景。

This article enters the domain of statistical signal processing, introducing methods for analyzing random signals. Starting from the definition of the autocorrelation function, we derive the theoretical foundation of the power spectral density (PSD) and compare three classical PSD estimation methods: the Periodogram, Bartlett's method, and Welch's method. Through Python implementations, readers will learn to estimate spectral characteristics from finite-length noisy signals, understand the bias-variance tradeoff in spectral estimation, and master the applicable scenarios of each method.

---

# Introduction 引言

在前七篇文章中，我們處理的主要是確定性信號（deterministic signals）——正弦波、脈衝、已知的合成信號。然而，現實世界中的信號大多是隨機的：語音、腦電波、股票價格、雷達雜波。對於隨機信號，我們無法使用傅立葉變換直接分析（因為傅立葉變換要求信號能量有限），而必須借助統計方法。

功率譜密度（PSD）是隨機信號分析的核心工具——它描述信號功率在不同頻率上的分佈。與確定性信號的頻譜不同，PSD 是一個統計量，需要通過估計獲得。本篇將展示不同的 PSD 估計方法如何在「解析度」與「方差」之間做出取捨。

In the first seven articles, we primarily dealt with deterministic signals — sinusoids, impulses, known synthetic signals. However, real-world signals are mostly random: speech, EEG, stock prices, radar clutter. For random signals, we cannot directly apply the Fourier transform (which requires finite signal energy) and must instead rely on statistical methods.

The power spectral density (PSD) is the core tool for random signal analysis — it describes how signal power is distributed across frequencies. Unlike the spectrum of deterministic signals, the PSD is a statistical quantity that must be estimated. This article demonstrates how different PSD estimation methods trade off between "resolution" and "variance."

---

# Theory Background 理論背景

## 自相關函數 Autocorrelation Function

對於寬平穩（wide-sense stationary）隨機過程 $x[n]$，其自相關函數定義為：

$$
r_{xx}[k] = E\{x[n] \, x^*[n-k]\}
$$

其中 $E\{\cdot\}$ 表示期望值。自相關函數衡量信號在不同時間延遲下的相似性：$r_{xx}[0]$ 等於信號的平均功率，$r_{xx}[k]$ 隨 $|k|$ 增大而衰減的速度反映了信號的「記憶性」。

For a wide-sense stationary random process $x[n]$, the autocorrelation function is defined as:

$$
r_{xx}[k] = E\{x[n] \, x^*[n-k]\}
$$

where $E\{\cdot\}$ denotes the expectation. The autocorrelation function measures the similarity of the signal at different time lags: $r_{xx}[0]$ equals the average signal power, and the decay rate of $r_{xx}[k]$ with increasing $|k|$ reflects the signal's "memory."

## Wiener-Khinchin 定理 Wiener-Khinchin Theorem

Wiener-Khinchin 定理建立了自相關函數與功率譜密度之間的傅立葉變換關係：

$$
S_{xx}(f) = \sum_{k=-\infty}^{\infty} r_{xx}[k] \, e^{-j2\pi f k}
$$

這意味著 PSD 是自相關函數的傅立葉變換。對於白噪聲，$r_{xx}[k] = \sigma^2 \delta[k]$，其 PSD 為常數（所有頻率功率相等）；對於有色噪聲，PSD 呈現頻率依賴性。

The Wiener-Khinchin theorem establishes the Fourier transform relationship between the autocorrelation function and the power spectral density:

$$
S_{xx}(f) = \sum_{k=-\infty}^{\infty} r_{xx}[k] \, e^{-j2\pi f k}
$$

This means the PSD is the Fourier transform of the autocorrelation function. For white noise, $r_{xx}[k] = \sigma^2 \delta[k]$, and its PSD is constant (equal power at all frequencies); for colored noise, the PSD exhibits frequency dependence.

## 週期圖法 Periodogram Method

給定長度為 $N$ 的觀測序列 $x[0], \dots, x[N-1]$，週期圖定義為：

$$
\hat{S}_{xx}(f) = \frac{1}{N} \left| \sum_{n=0}^{N-1} x[n] \, e^{-j2\pi f n} \right|^2 = \frac{1}{N} |X(f)|^2
$$

週期圖是 PSD 的漸近無偏估計（當 $N \to \infty$ 時偏差趨於零），但其方差**不收斂**——即使增加數據長度，週期圖的波動也不會減小。這使得單一週期圖的估計結果不可靠。

Given an observed sequence of length $N$, $x[0], \dots, x[N-1]$, the periodogram is defined as:

$$
\hat{S}_{xx}(f) = \frac{1}{N} \left| \sum_{n=0}^{N-1} x[n] \, e^{-j2\pi f n} \right|^2 = \frac{1}{N} |X(f)|^2
$$

The periodogram is an asymptotically unbiased estimator of the PSD (bias approaches zero as $N \to \infty$), but its variance **does not converge** — even with more data, the periodogram's fluctuations do not diminish. This makes a single periodogram estimate unreliable.

## Bartlett 方法 Bartlett's Method

Bartlett 方法將數據分為 $K$ 個不重疊的段，對每段計算週期圖後取平均：

$$
\hat{S}_{xx}^{\text{Bartlett}}(f) = \frac{1}{K} \sum_{i=1}^{K} \hat{S}_{xx}^{(i)}(f)
$$

方差降低為單一週期圖的 $1/K$，但頻率解析度也降低為 $1/K$（因為每段長度縮短為 $N/K$）。

Bartlett's method divides the data into $K$ non-overlapping segments, computes the periodogram for each segment, and averages:

$$
\hat{S}_{xx}^{\text{Bartlett}}(f) = \frac{1}{K} \sum_{i=1}^{K} \hat{S}_{xx}^{(i)}(f)
$$

The variance is reduced to $1/K$ of a single periodogram, but frequency resolution is also reduced to $1/K$ (since each segment length is shortened to $N/K$).

## Welch 方法 Welch's Method

Welch 方法在 Bartlett 的基礎上引入了兩個改進：
1. **重疊分段**：相鄰段之間重疊 50%（或更多），增加段數 $K$。
2. **加窗處理**：每段數據乘以窗函數（如 Hann 窗），減少段邊界的不連續性。

Welch 方法是目前最常用的 PSD 估計方法，在 SciPy 中通過 `scipy.signal.welch` 實現。

Welch's method introduces two improvements over Bartlett's:
1. **Overlapping segments**: adjacent segments overlap by 50% (or more), increasing the number of segments $K$.
2. **Windowing**: each segment is multiplied by a window function (e.g., Hann window) to reduce discontinuities at segment boundaries.

Welch's method is the most widely used PSD estimation method today, implemented in SciPy via `scipy.signal.welch`.

---

# Materials & Methods 材料與方法

**數據**：生成三種噪聲信號——白噪聲（平坦 PSD）、AR(1) 有色噪聲（低頻增強）、以及含正弦成分的噪聲信號。

**工具**：NumPy 用於信號生成，SciPy 的 `signal.welch`、`signal.periodogram` 用於 PSD 估計，Matplotlib 用於視覺化。

**實作要點**：
1. 對比週期圖、Bartlett、Welch 三種方法的估計結果。
2. 展示數據長度 $N$ 對估計質量的影響。
3. 驗證白噪聲的 PSD 為平坦譜。

**Data**: Three noise signals — white noise (flat PSD), AR(1) colored noise (low-frequency enhancement), and a noisy signal with sinusoidal components.

**Tools**: NumPy for signal generation; SciPy's `signal.welch` and `signal.periodogram` for PSD estimation; Matplotlib for visualization.

**Implementation highlights**:
1. Compare periodogram, Bartlett, and Welch estimation results.
2. Demonstrate the effect of data length $N$ on estimation quality.
3. Verify that white noise produces a flat PSD.

---

# Python Implementation & Visualization 實作與視覺化

```python
import numpy as np
from scipy.signal import welch, periodogram
import matplotlib.pyplot as plt

np.random.seed(42)

# ============================================================
# Signal generation
# ============================================================
fs = 1000.0
N = 4096
t = np.arange(N) / fs

# White noise
white = np.random.randn(N)

# AR(1) colored noise: x[n] = 0.9*x[n-1] + w[n]
ar_coeff = 0.9
colored = np.zeros(N)
colored[0] = np.random.randn()
for n in range(1, N):
    colored[n] = ar_coeff * colored[n-1] + np.random.randn()

# Noisy signal with sinusoids
sig = np.sin(2 * np.pi * 50 * t) + 0.5 * np.sin(2 * np.pi * 120 * t) + 0.3 * np.random.randn(N)

# ============================================================
# Figure 1: PSD comparison — three methods on white noise
# ============================================================
fig, axes = plt.subplots(3, 1, figsize=(10, 9))

# Periodogram (high variance)
f_p, P_p = periodogram(white, fs=fs)
axes[0].plot(f_p, 10 * np.log10(P_p + 1e-12), alpha=0.7)
axes[0].set_ylabel('PSD (dB/Hz)')
axes[0].set_title('Periodogram (high variance, no averaging)')
axes[0].grid(True, alpha=0.3)

# Welch with short segments (low variance, low resolution)
f_w1, P_w1 = welch(white, fs=fs, nperseg=128)
axes[1].plot(f_w1, 10 * np.log10(P_w1 + 1e-12), alpha=0.7)
axes[1].set_ylabel('PSD (dB/Hz)')
axes[1].set_title('Welch (nperseg=128, low variance, low resolution)')
axes[1].grid(True, alpha=0.3)

# Welch with long segments (higher resolution)
f_w2, P_w2 = welch(white, fs=fs, nperseg=1024)
axes[2].plot(f_w2, 10 * np.log10(P_w2 + 1e-12), alpha=0.7)
axes[2].set_xlabel('Frequency (Hz)')
axes[2].set_ylabel('PSD (dB/Hz)')
axes[2].set_title('Welch (nperseg=1024, moderate variance, higher resolution)')
axes[2].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('assets/fig08_psd_comparison.png', dpi=150)
plt.close(fig)

# ============================================================
# Figure 2: Colored noise PSD
# ============================================================
fig2, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6))

f_c, P_c = welch(colored, fs=fs, nperseg=512)
ax1.plot(f_c, 10 * np.log10(P_c + 1e-12))
ax1.set_xlim(0, 500)
ax1.set_ylabel('PSD (dB/Hz)')
ax1.set_title('AR(1) Colored Noise PSD (a=0.9, low-frequency emphasis)')
ax1.grid(True, alpha=0.3)

# Autocorrelation
max_lag = 100
acf = np.correlate(colored, colored, mode='full')[N-1:N-1+max_lag]
acf = acf / acf[0]  # Normalize
ax2.stem(np.arange(max_lag), acf, linefmt='b-', markerfmt='bo', basefmt='k-')
ax2.set_xlabel('Lag')
ax2.set_ylabel('Autocorrelation')
ax2.set_title('Autocorrelation of AR(1) Process (exponential decay)')
ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('assets/fig08_colored_noise.png', dpi=150)
plt.close(fig2)

# ============================================================
# Figure 3: Sinusoids in noise
# ============================================================
f_s, P_s = welch(sig, fs=fs, nperseg=512)
fig3, ax3 = plt.subplots(figsize=(10, 4))
ax3.plot(f_s, 10 * np.log10(P_s + 1e-12))
ax3.set_xlim(0, 200)
ax3.set_xlabel('Frequency (Hz)')
ax3.set_ylabel('PSD (dB/Hz)')
ax3.set_title('Welch PSD: 50 Hz + 120 Hz Sinusoids in Noise')
ax3.axvline(50, color='r', linestyle='--', alpha=0.5, label='50 Hz')
ax3.axvline(120, color='g', linestyle='--', alpha=0.5, label='120 Hz')
ax3.legend()
ax3.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('assets/fig08_sinewave_psd.png', dpi=150)
plt.close(fig3)
```

- **Figure 1**: 三種 PSD 估計方法對比：週期圖（高方差）、Welch 短段（低方差低解析度）、Welch 長段（中等方差高解析度） – assets/fig08_psd_comparison.png
- **Figure 1**: Three PSD estimation methods compared: periodogram (high variance), Welch short segments (low variance, low resolution), Welch long segments (moderate variance, higher resolution) – assets/fig08_psd_comparison.png

- **Figure 2**: AR(1) 有色噪聲的 PSD（低頻增強）與自相關函數（指數衰減） – assets/fig08_colored_noise.png
- **Figure 2**: PSD of AR(1) colored noise (low-frequency emphasis) and its autocorrelation function (exponential decay) – assets/fig08_colored_noise.png

- **Figure 3**: 噪聲中 50 Hz 與 120 Hz 正弦信號的 Welch PSD 估計 – assets/fig08_sinewave_psd.png
- **Figure 3**: Welch PSD estimate of 50 Hz and 120 Hz sinusoids in noise – assets/fig08_sinewave_psd.png

---

# Results 結果

圖 1 直觀展示了偏差-方差取捨。週期圖的 PSD 估計波動劇烈（方差大），無法可靠地判斷信號是否為白噪聲。Welch 方法通過分段平均顯著降低了方差——段越短（nperseg=128），曲線越平滑但解析度越低；段越長（nperseg=1024），解析度提高但方差增大。

圖 2 驗證了 AR(1) 過程的理論特性：PSD 在低頻段功率較高（因為 $a=0.9$ 接近 1，系統具有強記憶性），自相關函數呈指數衰減 $r[k] = a^{|k|}$。

圖 3 展示了 Welch 方法在信號檢測中的應用：即使在噪聲背景下，50 Hz 和 120 Hz 的正弦峰值仍清晰可辨。

Fig. 1 intuitively demonstrates the bias-variance tradeoff. The periodogram's PSD estimate fluctuates wildly (high variance), making it unreliable for determining whether the signal is white noise. Welch's method significantly reduces variance through segment averaging — shorter segments (nperseg=128) produce smoother curves but lower resolution; longer segments (nperseg=1024) improve resolution at the cost of increased variance.

Fig. 2 confirms the theoretical properties of the AR(1) process: the PSD has higher power at low frequencies (since $a=0.9$ is close to 1, the system has strong memory), and the autocorrelation function decays exponentially as $r[k] = a^{|k|}$.

Fig. 3 demonstrates Welch's method in signal detection: even in a noisy background, the 50 Hz and 120 Hz sinusoidal peaks are clearly distinguishable.

---

# Discussion 討論

PSD 估計的核心難題在於：**我們只有一段有限長度的數據，卻要估計一個統計量**。週期圖法是漸近無偏的，但方差不收斂——這意味著即使有無限數據，單一週期圖也不會穩定。Welch 方法通過分段平均以解析度換取方差降低，是實務中最穩健的選擇。

在實際應用中，`scipy.signal.welch` 的 `nperseg` 參數是關鍵調控變數：對於需要高解析度的場景（如檢測相近頻率成分），增大 `nperseg`；對於需要低方差的場景（如噪聲特性分析），減小 `nperseg`。50% 重疊是默認設置，在大多數情況下提供了良好的平衡。

第十一篇將介紹參數化譜估計方法（AR、MA、ARMA 模型），這些方法在數據長度有限時可提供比 Welch 方法更高的解析度。

The core challenge of PSD estimation is: **we have only one finite-length data record but need to estimate a statistical quantity**. The periodogram is asymptotically unbiased but its variance does not converge — meaning even with infinite data, a single periodogram will not stabilize. Welch's method trades resolution for reduced variance through segment averaging, making it the most robust choice in practice.

In applications, the `nperseg` parameter of `scipy.signal.welch` is the key control variable: increase `nperseg` for high-resolution scenarios (e.g., detecting closely spaced frequencies); decrease `nperseg` for low-variance scenarios (e.g., noise characterization). The default 50% overlap provides a good balance in most cases.

Article 11 will introduce parametric spectral estimation methods (AR, MA, ARMA models), which can provide higher resolution than Welch's method when data length is limited.

---

# Conclusion 結論

本文介紹了統計訊號處理的核心工具：自相關函數、Wiener-Khinchin 定理，以及三種經典 PSD 估計方法。讀者現在應能：

1. 理解隨機信號與確定性信號在分析方法上的根本差異。
2. 使用自相關函數分析信號的統計特性。
3. 選擇合適的 PSD 估計方法並調整參數以平衡解析度與方差。
4. 從 PSD 估計中檢測噪聲背景下的正弦信號。

下一篇將回到濾波器設計主題，系統性地介紹 FIR 濾波器的設計方法——窗函數法與 Parks-McClellan 演算法。

This article introduced the core tools of statistical signal processing: the autocorrelation function, the Wiener-Khinchin theorem, and three classical PSD estimation methods. Readers should now be able to:

1. Understand the fundamental difference in analysis methods between random and deterministic signals.
2. Use the autocorrelation function to analyze signal statistical properties.
3. Select appropriate PSD estimation methods and tune parameters to balance resolution and variance.
4. Detect sinusoidal signals in noise backgrounds from PSD estimates.

The next article returns to filter design, systematically introducing FIR filter design methods — the window method and the Parks-McClellan algorithm.

---

# Appendix 附錄

## 建議練習

1. 比較不同重疊比例（0%、25%、50%、75%）對 Welch PSD 估計方差的影響。
2. 生成 AR(2) 過程 $x[n] = 1.5x[n-1] - 0.7x[n-2] + w[n]$，繪製其 PSD 並分析峰值頻率。
3. 使用 `scipy.signal.csd` 計算兩個信號的互功率譜，觀察相干性。

## 參考文獻 References

- Stoica, P. & Moses, R. L. *Spectral Analysis of Signals*. Prentice Hall, 2005. (Comprehensive treatment of spectral estimation)
- Welch, P. D. "The use of fast Fourier transform for the estimation of power spectra: A method based on time averaging over short, modified periodograms." *IEEE Transactions on Audio and Electroacoustics*, 15(2):70–73, 1967. (Original Welch method paper)
- Proakis, J. G. & Manolakis, D. K. *Digital Signal Processing: Principles, Algorithms, and Applications*. Pearson, 2006. (Chapter 12: power spectrum estimation)
- SciPy Signal Documentation. https://docs.scipy.org/doc/scipy/reference/signal.html (`welch`, `periodogram`, `csd`)
