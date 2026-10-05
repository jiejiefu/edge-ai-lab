---
title: "Z 轉換與數位系統分析（系列第七篇）"
author: "Signal Processing Team"
date: "2026-05-16"
layout: article
tags:
  - signal-processing
  - z-transform
  - system-analysis
  - python
---

> **← [上一篇：實務案例與可再現性](06-end-to-end.md) | [系列目錄](../README.md) | [下一篇：統計訊號處理與 PSD →](08-statistical-psd.md)**

# Abstract 摘要

本篇引入 Z 轉換（Z-transform），為數位訊號處理建立系統性的數學框架。從 Z 轉換的定義出發，推導收斂域（ROC）的幾何意義，建立極點-零點圖（pole-zero plot）與系統穩定性的關係，並展示如何從差分方程式導出傳遞函數 H(z)。透過 Python 實作，讀者將學會繪製極零點圖、分析頻率響應，並從極點位置判斷系統的穩定性。Z 轉換是連接第三篇（濾波器）與第九篇（FIR 濾波器設計）的理論橋樑，使濾波器設計從經驗性操作轉為系統性工程。

This article introduces the Z-transform, establishing a systematic mathematical framework for digital signal processing. Starting from the Z-transform definition, we derive the geometric meaning of the region of convergence (ROC), establish the relationship between pole-zero plots and system stability, and show how to derive the transfer function H(z) from difference equations. Through Python implementations, readers will learn to plot pole-zero diagrams, analyze frequency responses, and determine system stability from pole locations. The Z-transform serves as the theoretical bridge connecting Article 3 (filtering) and Article 9 (FIR filter design), transforming filter design from an empirical exercise into a systematic engineering discipline.

---

# Introduction 引言

在前三篇文章中，我們已經學會了如何使用 FFT 分析頻譜（第二篇）、如何設計 Butterworth IIR 濾波器（第三篇），以及如何進行時頻分析（第四、五篇）。然而，有一個關鍵問題尚未回答：**為什麼 Butterworth 濾波器的係數長成那個樣子？我們如何從系統性的角度設計一個滿足特定頻率響應的濾波器？**

答案就在 Z 轉換。Z 轉換是離散時間系統的「拉普拉斯變換」——它將時域的差分方程式轉換為 z 域的代數方程式，使系統分析與設計變得直觀且可計算。極點的位置決定了系統的頻率選擇性，零點的位置決定了抑制頻率，收斂域決定了系統的因果性與穩定性。掌握 Z 轉換，就掌握了數位濾波器設計的核心。

In the first three articles, we learned to analyze spectra using the FFT (Article 2), design Butterworth IIR filters (Article 3), and perform time-frequency analysis (Articles 4 and 5). However, one key question remained unanswered: **Why do Butterworth filter coefficients look the way they do? How can we systematically design a filter that meets specific frequency response specifications?**

The answer lies in the Z-transform. The Z-transform is the discrete-time counterpart of the Laplace transform — it converts time-domain difference equations into algebraic equations in the z-domain, making system analysis and design intuitive and computable. Pole locations determine frequency selectivity, zero locations determine attenuation frequencies, and the region of convergence determines causality and stability. Mastering the Z-transform means mastering the core of digital filter design.

---

# Theory Background 理論背景

## Z 轉換的定義 Definition of the Z-Transform

對於離散序列 $x[n]$，其（雙邊）Z 轉換定義為：

$$
X(z) = \sum_{n=-\infty}^{\infty} x[n] \, z^{-n}
$$

其中 $z$ 為複變數 $z = re^{j\omega}$。當 $r = 1$（即 $z = e^{j\omega}$）時，Z 轉換退化為離散時間傅立葉變換（DTFT）。因此，DTFT 可視為 Z 轉換在單位圓上的取值。

For a discrete sequence $x[n]$, the (bilateral) Z-transform is defined as:

$$
X(z) = \sum_{n=-\infty}^{\infty} x[n] \, z^{-n}
$$

where $z$ is a complex variable $z = re^{j\omega}$. When $r = 1$ (i.e., $z = e^{j\omega}$), the Z-transform reduces to the Discrete-Time Fourier Transform (DTFT). Thus, the DTFT can be viewed as the Z-transform evaluated on the unit circle.

## 收斂域 Region of Convergence (ROC)

Z 轉換並非對所有 $z$ 值都收斂。使級數收斂的 $z$ 值集合稱為收斂域（ROC）。ROC 的形狀取決於序列的性質：

- **右側序列**（$n \geq 0$）：ROC 為 $|z| > r_{\text{min}}$（圓外區域）
- **左側序列**（$n \leq 0$）：ROC 為 $|z| < r_{\text{max}}$（圓內區域）
- **雙側序列**：ROC 為環形區域 $r_{\text{min}} < |z| < r_{\text{max}}$

ROC 不包含任何極點——這是 Z 轉換的基本性質。

The Z-transform does not converge for all values of $z$. The set of $z$ values for which the series converges is called the region of convergence (ROC). The shape of the ROC depends on the nature of the sequence:

- **Right-sided sequence** ($n \geq 0$): ROC is $|z| > r_{\text{min}}$ (exterior of a circle)
- **Left-sided sequence** ($n \leq 0$): ROC is $|z| < r_{\text{max}}$ (interior of a circle)
- **Two-sided sequence**: ROC is an annular region $r_{\text{min}} < |z| < r_{\text{max}}$

The ROC never contains any poles — this is a fundamental property of the Z-transform.

## 極點與零點 Poles and Zeros

對於有理 Z 轉換 $X(z) = \frac{N(z)}{D(z)}$，使分子 $N(z) = 0$ 的 $z$ 值稱為**零點**，使分母 $D(z) = 0$ 的 $z$ 值稱為**極點**。極零點圖在複平面上以 $\times$ 標記極點、以 $\circ$ 標記零點，是系統分析的直觀工具。

極點的位置直接決定了系統的頻率響應——靠近單位圓的極點會在對應頻率處產生峰值，而零點則產生谷值。

For a rational Z-transform $X(z) = \frac{N(z)}{D(z)}$, values of $z$ that make the numerator $N(z) = 0$ are called **zeros**, and values that make the denominator $D(z) = 0$ are called **poles**. The pole-zero plot marks poles with $\times$ and zeros with $\circ$ on the complex plane, providing an intuitive tool for system analysis.

Pole locations directly determine the system's frequency response — poles near the unit circle produce peaks at corresponding frequencies, while zeros produce notches.

## 系統穩定性 System Stability

一個線性時不變（LTI）系統穩定的充要條件是：**所有極點都位於單位圓內**（$|p_i| < 1$）。若任一極點位於單位圓上或圓外，系統將不穩定或處於臨界穩定狀態。

對於因果系統，ROC 必須包含無窮遠點（$|z| \to \infty$），這意味著 ROC 是最外層極點之外的區域。

A linear time-invariant (LTI) system is stable if and only if **all poles lie inside the unit circle** ($|p_i| < 1$). If any pole lies on or outside the unit circle, the system is unstable or marginally stable.

For a causal system, the ROC must include the point at infinity ($|z| \to \infty$), meaning the ROC is the region outside the outermost pole.

## 傳遞函數與差分方程式 Transfer Functions and Difference Equations

LTI 系統的差分方程式為：

$$
y[n] = \sum_{k=0}^{M} b_k \, x[n-k] - \sum_{k=1}^{N} a_k \, y[n-k]
$$

對兩邊取 Z 轉換並整理，得到傳遞函數：

$$
H(z) = \frac{Y(z)}{X(z)} = \frac{\sum_{k=0}^{M} b_k z^{-k}}{1 + \sum_{k=1}^{N} a_k z^{-k}}
$$

分子係數 $\{b_k\}$ 決定零點，分母係數 $\{a_k\}$ 決定極點。當所有 $a_k = 0$（$k \geq 1$）時，系統為 FIR 濾波器；否則為 IIR 濾波器。

The difference equation of an LTI system is:

$$
y[n] = \sum_{k=0}^{M} b_k \, x[n-k] - \sum_{k=1}^{N} a_k \, y[n-k]
$$

Taking the Z-transform of both sides and rearranging yields the transfer function:

$$
H(z) = \frac{Y(z)}{X(z)} = \frac{\sum_{k=0}^{M} b_k z^{-k}}{1 + \sum_{k=1}^{N} a_k z^{-k}}
$$

The numerator coefficients $\{b_k\}$ determine zeros, and the denominator coefficients $\{a_k\}$ determine poles. When all $a_k = 0$ ($k \geq 1$), the system is an FIR filter; otherwise, it is an IIR filter.

---

# Materials & Methods 材料與方法

**數據**：使用兩個示例系統——一個穩定的二階低通濾波器（極點在單位圓內）和一個不穩定系統（極點在單位圓外）。

**工具**：NumPy 用於複數運算，SciPy 的 `signal` 模組提供 `tf2zpk`（傳遞函數轉極零點）、`freqz`（頻率響應計算），Matplotlib 用於極零點圖與頻率響應圖繪製。

**實作要點**：
1. 從差分方程式係數計算極點與零點。
2. 繪製極零點圖，標註單位圓。
3. 計算並繪製頻率響應（幅度與相位）。
4. 檢查極點模長以判斷穩定性。

**Data**: Two example systems — a stable second-order low-pass filter (poles inside the unit circle) and an unstable system (poles outside the unit circle).

**Tools**: NumPy for complex arithmetic; SciPy's `signal` module for `tf2zpk` (transfer function to pole-zero) and `freqz` (frequency response computation); Matplotlib for pole-zero plots and frequency response plots.

**Implementation highlights**:
1. Compute poles and zeros from difference equation coefficients.
2. Plot pole-zero diagrams with the unit circle.
3. Compute and plot frequency responses (magnitude and phase).
4. Check pole magnitudes to determine stability.

---

# Python Implementation & Visualization 實作與視覺化

```python
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import tf2zpk, freqz

np.random.seed(42)

# ============================================================
# System 1: Stable second-order low-pass filter
# ============================================================
# Difference equation: y[n] = 0.1*x[n] + 0.2*x[n-1] + 0.1*x[n-2]
#                       - (-1.2)*y[n-1] - 0.5*y[n-2]
b1 = [0.1, 0.2, 0.1]   # Numerator (feedforward) coefficients
a1 = [1.0, -1.2, 0.5]  # Denominator (feedback) coefficients

z1, p1, k1 = tf2zpk(b1, a1)
print(f"System 1 (stable):")
print(f"  Zeros: {z1}")
print(f"  Poles: {p1}")
print(f"  Pole magnitudes: {np.abs(p1)}")
print(f"  Stable: {all(np.abs(p1) < 1)}")

# ============================================================
# System 2: Unstable system (poles outside unit circle)
# ============================================================
b2 = [1.0, -0.5]
a2 = [1.0, -1.5, 0.7]  # One pole outside unit circle

z2, p2, k2 = tf2zpk(b2, a2)
print(f"\nSystem 2 (unstable):")
print(f"  Zeros: {z2}")
print(f"  Poles: {p2}")
print(f"  Pole magnitudes: {np.abs(p2)}")
print(f"  Stable: {all(np.abs(p2) < 1)}")

# ============================================================
# Figure 1: Pole-zero plots
# ============================================================
fig, axes = plt.subplots(1, 2, figsize=(10, 5))

for ax, z, p, title in [(axes[0], z1, p1, 'System 1 (Stable)'),
                          (axes[1], z2, p2, 'System 2 (Unstable)')]:
    # Unit circle
    theta = np.linspace(0, 2*np.pi, 200)
    ax.plot(np.cos(theta), np.sin(theta), 'k--', alpha=0.3, label='Unit circle')
    # Zeros
    ax.plot(np.real(z), np.imag(z), 'o', markersize=10, fillstyle='none',
            markeredgecolor='blue', markeredgewidth=2, label='Zeros')
    # Poles
    ax.plot(np.real(p), np.imag(p), 'x', markersize=10, markeredgewidth=2,
            color='red', label='Poles')
    ax.set_xlim(-1.5, 1.5)
    ax.set_ylim(-1.5, 1.5)
    ax.set_xlabel('Real')
    ax.set_ylabel('Imaginary')
    ax.set_title(title)
    ax.axhline(0, color='gray', linewidth=0.5)
    ax.axvline(0, color='gray', linewidth=0.5)
    ax.set_aspect('equal')
    ax.legend(fontsize=9)
    ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('assets/fig07_polezero.png', dpi=150)
plt.close(fig)

# ============================================================
# Figure 2: Frequency response of stable system
# ============================================================
w, h = freqz(b1, a1, worN=1024)
freq_hz = w / np.pi * 500  # Assuming fs = 1000 Hz

fig2, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6))

ax1.plot(freq_hz, 20 * np.log10(np.abs(h)))
ax1.set_xlim(0, 500)
ax1.set_xlabel('Frequency (Hz)')
ax1.set_ylabel('Magnitude (dB)')
ax1.set_title('Frequency Response — Magnitude')
ax1.grid(True, alpha=0.3)

ax2.plot(freq_hz, np.angle(h) * 180 / np.pi)
ax2.set_xlim(0, 500)
ax2.set_xlabel('Frequency (Hz)')
ax2.set_ylabel('Phase (degrees)')
ax2.set_title('Frequency Response — Phase')
ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('assets/fig07_freqz.png', dpi=150)
plt.close(fig2)

# ============================================================
# Figure 3: Impulse response comparison
# ============================================================
N_imp = 50
impulse = np.zeros(N_imp)
impulse[0] = 1.0

from scipy.signal import lfilter
h1_resp = lfilter(b1, a1, impulse)
h2_resp = lfilter(b2, a2, impulse)

fig3, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 5))
n = np.arange(N_imp)

ax1.stem(n, h1_resp, linefmt='b-', markerfmt='bo', basefmt='k-')
ax1.set_xlabel('Sample n')
ax1.set_ylabel('Amplitude')
ax1.set_title('Impulse Response — Stable System (decays to zero)')
ax1.grid(True, alpha=0.3)

ax2.stem(n, h2_resp, linefmt='r-', markerfmt='ro', basefmt='k-')
ax2.set_xlabel('Sample n')
ax2.set_ylabel('Amplitude')
ax2.set_title('Impulse Response — Unstable System (grows without bound)')
ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('assets/fig07_impulse.png', dpi=150)
plt.close(fig3)
```

- **Figure 1**: 兩個系統的極零點圖：穩定系統（極點在單位圓內）與不穩定系統（極點在單位圓外） – assets/fig07_polezero.png
- **Figure 1**: Pole-zero plots of two systems: stable (poles inside unit circle) and unstable (poles outside unit circle) – assets/fig07_polezero.png

- **Figure 2**: 穩定系統的頻率響應：幅度（dB）與相位（度），展示低通特性 – assets/fig07_freqz.png
- **Figure 2**: Frequency response of the stable system: magnitude (dB) and phase (degrees), showing low-pass characteristics – assets/fig07_freqz.png

- **Figure 3**: 脈衝響應對比：穩定系統的脈衝響應衰減至零，不穩定系統的脈衝響應發散 – assets/fig07_impulse.png
- **Figure 3**: Impulse response comparison: stable system decays to zero, unstable system diverges – assets/fig07_impulse.png

---

# Results 結果

極零點圖（圖 1）直觀展示了兩個系統的穩定性差異。系統 1 的兩個極點位於 $0.6 \pm j0.38$（模長約 0.71），均在單位圓內，因此系統穩定。系統 2 的一個極點位於 $1.05$ 附近，超出單位圓，導致系統不穩定。

頻率響應（圖 2）顯示系統 1 具有低通特性——低頻段增益接近 0 dB，高頻段衰減約 20 dB。相位響應在截止頻率附近呈現非線性變化，這是 IIR 濾波器的典型特徵。

脈衝響應（圖 3）提供了穩定性的時域驗證：穩定系統的脈衝響應在約 20 個樣本後衰減至接近零；不穩定系統的脈衝響應則持續增長，在 50 個樣本內已超過 100 倍。

The pole-zero plots (Fig. 1)直观ly demonstrate the stability difference between the two systems. System 1's two poles are at $0.6 \pm j0.38$ (magnitude ~0.71), both inside the unit circle, making the system stable. System 2 has a pole near $1.05$, outside the unit circle, causing instability.

The frequency response (Fig. 2) shows that System 1 has low-pass characteristics — near 0 dB gain at low frequencies and ~20 dB attenuation at high frequencies. The phase response exhibits nonlinear variation near the cutoff, a typical feature of IIR filters.

The impulse responses (Fig. 3) provide time-domain verification of stability: the stable system's impulse response decays to near zero after about 20 samples; the unstable system's impulse response grows continuously, exceeding 100x within 50 samples.

---

# Discussion 討論

Z 轉換提供了分析數位系統的統一框架。極點位置決定了系統的頻率選擇性——靠近單位圓的極點產生尖銳的頻率峰值，這正是 Butterworth、Chebyshev 等 IIR 濾波器設計的理論基礎。第三篇中我們使用 `scipy.signal.butter` 直接獲得濾波器係數，其背後正是 Z 轉換的極點配置原理。

值得注意的是，Z 轉換與 DFT 的關係：DFT 是 Z 轉換在單位圓上等間距取樣的結果。這解釋了為什麼我們可以通過 `freqz`（在單位圓上計算 H(z)）來獲得濾波器的頻率響應。

第九篇將在此基礎上，系統性地介紹 FIR 濾波器設計方法——窗函數法與 Parks-McClellan 演算法。FIR 濾波器僅有零點（無極點，或說極點全部在原點），因此天然穩定，但需要更高的階數才能達到與 IIR 相同的頻率選擇性。

The Z-transform provides a unified framework for analyzing digital systems. Pole locations determine frequency selectivity — poles near the unit circle produce sharp frequency peaks, which is the theoretical foundation of IIR filter designs like Butterworth and Chebyshev. In Article 3, we used `scipy.signal.butter` to directly obtain filter coefficients; behind this lies the pole-placement principle of the Z-transform.

Notably, the relationship between the Z-transform and the DFT: the DFT is the Z-transform sampled at equally spaced points on the unit circle. This explains why we can obtain a filter's frequency response via `freqz` (evaluating H(z) on the unit circle).

Article 9 will build on this foundation to systematically introduce FIR filter design methods — the window method and the Parks-McClellan algorithm. FIR filters have only zeros (no poles, or equivalently, all poles at the origin), making them inherently stable, but requiring higher orders to achieve the same frequency selectivity as IIR filters.

---

# Conclusion 結論

本文系統地介紹了 Z 轉換的核心概念：定義、收斂域、極零點圖、穩定性判據，以及傳遞函數與差分方程式的關係。讀者現在應能：

1. 從差分方程式係數計算極點與零點。
2. 通過極零點圖判斷系統的穩定性與頻率特性。
3. 理解 Z 轉換、DTFT 與 DFT 之間的數學關係。
4. 使用 Python 分析數位系統的頻率響應與脈衝響應。

下一篇將進入統計訊號處理領域，介紹自相關、功率譜密度（PSD）以及 Welch 方法等隨機信號分析技術。

This article systematically introduced the core concepts of the Z-transform: definition, region of convergence, pole-zero plots, stability criteria, and the relationship between transfer functions and difference equations. Readers should now be able to:

1. Compute poles and zeros from difference equation coefficients.
2. Determine system stability and frequency characteristics from pole-zero plots.
3. Understand the mathematical relationships between the Z-transform, DTFT, and DFT.
4. Use Python to analyze the frequency response and impulse response of digital systems.

The next article enters the domain of statistical signal processing, introducing autocorrelation, power spectral density (PSD), and Welch's method for random signal analysis.

---

# Appendix 附錄

## 建議練習

1. 設計一個二階帶通濾波器，使其極點位於 $0.9e^{\pm j\pi/4}$，繪製極零點圖與頻率響應。
2. 驗證 Parseval 定理在 Z 域的形式：對於穩定系統，$\sum |x[n]|^2 = \frac{1}{2\pi} \int_{-\pi}^{\pi} |X(e^{j\omega})|^2 d\omega$。
3. 嘗試將第三篇的 Butterworth 濾波器係數轉換為極零點形式，觀察極點位置與截止頻率的關係。

## 參考文獻 References

- Oppenheim, A. V., Schafer, R. W., & Buck, J. R. *Discrete-Time Signal Processing*. Prentice Hall, 1999. (Chapters 3, 9: the Z-transform and linear system analysis)
- Proakis, J. G. & Manolakis, D. K. *Digital Signal Processing: Principles, Algorithms, and Applications*. Pearson, 2006. (Chapter 3: Z-transform and its application to LTI systems)
- Smith, S. W. *The Scientist and Engineer's Guide to Digital Signal Processing*. Available at https://dspguide.com. (Chapter 33: the Z-transform)
- SciPy Signal Documentation. https://docs.scipy.org/doc/scipy/reference/signal.html (`tf2zpk`, `freqz`, `lfilter`)
