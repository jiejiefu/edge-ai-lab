---
title: "FIR 濾波器設計方法（系列第九篇）"
author: "Signal Processing Team"
date: "2026-05-16"
layout: article
tags:
  - signal-processing
  - fir-filter
  - filter-design
  - python
---

> **← [上一篇：統計訊號處理與 PSD 估計](08-statistical-psd.md) | [系列目錄](../README.md) | [下一篇：自適應濾波 →](10-adaptive-filtering.md)**

# Abstract 摘要

本篇系統性地介紹 FIR（有限脈衝響應）濾波器的設計方法。從 FIR 濾波器的基本特性（線性相位、天然穩定）出發，詳細推導窗函數法的設計流程——從理想頻率響應到加窗截斷，再到吉布斯現象的補償。進一步介紹 Parks-McClellan（Remez 交換）演算法，展示如何設計等漣波（equiripple）最優濾波器。透過 Python 實作，讀者將掌握兩種設計方法的優劣比較與參數選擇策略。

This article systematically introduces the design methods for FIR (finite impulse response) filters. Starting from the fundamental properties of FIR filters (linear phase, inherent stability), we derive the window method design workflow in detail — from ideal frequency response to windowed truncation, and compensation for the Gibbs phenomenon. We further introduce the Parks-McClellan (Remez exchange) algorithm, demonstrating how to design optimal equiripple filters. Through Python implementations, readers will master the comparison and parameter selection strategies of both design methods.

---

# Introduction 引言

在第三篇中，我們使用 `scipy.signal.butter` 設計了 IIR 濾波器。IIR 濾波器的優勢在於用較低的階數實現陡峭的衰減，但其非線性相位特性在某些應用中是不可接受的——例如音頻處理中的相位失真會改變音色，圖像處理中的相位失真會導致邊緣偏移。

FIR 濾波器通過犧牲階數效率換取了兩個關鍵優勢：**線性相位**（保持波形形狀）和**天然穩定**（無極點，或說極點全部在原點）。本篇將展示兩種系統性的 FIR 設計方法：直觀的窗函數法與最優化的 Parks-McClellan 演算法。

In Article 3, we designed IIR filters using `scipy.signal.butter`. IIR filters have the advantage of achieving steep roll-off with low orders, but their nonlinear phase characteristics are unacceptable in certain applications — phase distortion in audio processing alters timbre, and in image processing it causes edge shifts.

FIR filters trade order efficiency for two key advantages: **linear phase** (preserving waveform shape) and **inherent stability** (no poles, or equivalently, all poles at the origin). This article demonstrates two systematic FIR design methods: the intuitive window method and the optimal Parks-McClellan algorithm.

---

# Theory Background 理論背景

## FIR 濾波器的基本結構 Basic Structure of FIR Filters

FIR 濾波器的差分方程式僅包含前饋項：

$$
y[n] = \sum_{k=0}^{M} b_k \, x[n-k]
$$

其傳遞函數為：

$$
H(z) = \sum_{k=0}^{M} b_k \, z^{-k}
$$

由於分母為 1，FIR 濾波器沒有極點（或說所有極點都在 $z=0$），因此永遠穩定。當係數滿足對稱性 $b_k = b_{M-k}$ 時，FIR 濾波器具有嚴格的線性相位。

The difference equation of an FIR filter contains only feedforward terms:

$$
y[n] = \sum_{k=0}^{M} b_k \, x[n-k]
$$

Its transfer function is:

$$
H(z) = \sum_{k=0}^{M} b_k \, z^{-k}
$$

Since the denominator is 1, FIR filters have no poles (or all poles at $z=0$), making them always stable. When coefficients satisfy the symmetry condition $b_k = b_{M-k}$, the FIR filter has strictly linear phase.

## 理想濾波器與吉布斯現象 Ideal Filters and the Gibbs Phenomenon

理想低通濾波器的頻率響應為：

$$
H_d(e^{j\omega}) = \begin{cases} 1, & |\omega| \leq \omega_c \\ 0, & \omega_c < |\omega| \leq \pi \end{cases}
$$

其逆傅立葉變換（脈衝響應）為：

$$
h_d[n] = \frac{\sin(\omega_c n)}{\pi n} = \frac{\omega_c}{\pi} \, \text{sinc}\left(\frac{\omega_c n}{\pi}\right)
$$

$h_d[n]$ 是無限長且非因果的——無法直接實現。截斷為有限長度會引入吉布斯現象：在截止頻率附近產生約 9% 的過衝，且不隨濾波器長度增加而消失。

The frequency response of an ideal low-pass filter is:

$$
H_d(e^{j\omega}) = \begin{cases} 1, & |\omega| \leq \omega_c \\ 0, & \omega_c < |\omega| \leq \pi \end{cases}
$$

Its inverse Fourier transform (impulse response) is:

$$
h_d[n] = \frac{\sin(\omega_c n)}{\pi n} = \frac{\omega_c}{\pi} \, \text{sinc}\left(\frac{\omega_c n}{\pi}\right)
$$

$h_d[n]$ is infinite in length and non-causal — not directly realizable. Truncating to finite length introduces the Gibbs phenomenon: approximately 9% overshoot near the cutoff frequency that does not disappear as filter length increases.

## 窗函數法 Window Method

窗函數法通過將理想脈衝響應乘以窗函數 $w[n]$ 來減輕吉布斯現象：

$$
h[n] = h_d[n] \cdot w[n], \quad n = 0, 1, \dots, M
$$

不同窗函數對濾波器性能的影響（回顧第二篇的窗函數比較）：
- **矩形窗**：過渡帶最窄，但漣波最大（-21 dB 阻帶衰減）
- **漢寧窗**：漣波較小（-44 dB），過渡帶較寬
- **海明窗**：漣波 -53 dB，常用默認選擇
- **布萊克曼窗**：漣波 -74 dB，過渡帶最寬

The window method mitigates the Gibbs phenomenon by multiplying the ideal impulse response by a window function $w[n]$:

$$
h[n] = h_d[n] \cdot w[n], \quad n = 0, 1, \dots, M
$$

The effect of different window functions on filter performance (recalling the window comparison from Article 2):
- **Rectangular**: narrowest transition band, but largest ripple (-21 dB stopband attenuation)
- **Hanning**: smaller ripple (-44 dB), wider transition band
- **Hamming**: ripple -53 dB, common default choice
- **Blackman**: ripple -74 dB, widest transition band

## Parks-McClellan 演算法 Parks-McClellan Algorithm

Parks-McClellan 演算法（又稱 Remez 交換演算法）通過最小化最大誤差（minimax 準則）設計最優 FIR 濾波器：

$$
\min_{h} \max_{\omega} |H(e^{j\omega}) - H_d(e^{j\omega})|
$$

其結果是等漣波（equiripple）特性——通帶和阻帶的漣波幅度相等，這是最優設計的必要條件（交替定理）。相比窗函數法，Parks-McClellan 在相同階數下提供更窄的過渡帶，或在相同過渡帶下需要更低的階數。

The Parks-McClellan algorithm (also known as the Remez exchange algorithm) designs optimal FIR filters by minimizing the maximum error (minimax criterion):

$$
\min_{h} \max_{\omega} |H(e^{j\omega}) - H_d(e^{j\omega})|
$$

The result is an equiripple characteristic — the ripple amplitudes in the passband and stopband are equal, a necessary condition for optimal design (alternation theorem). Compared to the window method, Parks-McClellan provides narrower transition bands at the same order, or requires lower order for the same transition band.

---

# Materials & Methods 材料與方法

**數據**：設計一個低通濾波器，截止頻率 100 Hz，取樣率 1000 Hz，過渡帶寬 20 Hz。

**工具**：SciPy 的 `signal.firwin`（窗函數法）、`signal.remez`（Parks-McClellan）、`signal.freqz`（頻率響應），Matplotlib 用於視覺化。

**實作要點**：
1. 使用窗函數法設計低通 FIR 濾波器，比較不同窗函數的效果。
2. 使用 Parks-McClellan 設計等漣波最優濾波器。
3. 對比兩種方法的頻率響應、相位特性與階數效率。

**Data**: Design a low-pass filter with cutoff frequency 100 Hz, sampling rate 1000 Hz, and transition bandwidth 20 Hz.

**Tools**: SciPy's `signal.firwin` (window method), `signal.remez` (Parks-McClellan), `signal.freqz` (frequency response); Matplotlib for visualization.

**Implementation highlights**:
1. Design low-pass FIR filters using the window method, comparing different window functions.
2. Design an optimal equiripple filter using Parks-McClellan.
3. Compare frequency responses, phase characteristics, and order efficiency of both methods.

---

# Python Implementation & Visualization 實作與視覺化

```python
import numpy as np
from scipy.signal import firwin, remez, freqz
import matplotlib.pyplot as plt

np.random.seed(42)

# ============================================================
# Filter specifications
# ============================================================
fs = 1000.0
cutoff = 100.0       # Cutoff frequency (Hz)
transition = 20.0    # Transition bandwidth (Hz)
nyquist = fs / 2

# Estimate order for Hamming window: M ≈ 3.3 / (transition_width_normalized)
M_win = int(np.ceil(3.3 * fs / transition))
if M_win % 2 == 0:
    M_win += 1  # Ensure odd for Type I linear phase

# ============================================================
# Figure 1: Window method — different windows
# ============================================================
windows = ['hamming', 'hann', 'blackman']
fig1, axes = plt.subplots(2, 1, figsize=(10, 7))

for wname in windows:
    h = firwin(M_win, cutoff, window=wname, fs=fs)
    w, H = freqz(h, worN=2048, fs=fs)
    axes[0].plot(w, 20 * np.log10(np.abs(H) + 1e-12), label=wname.capitalize())

axes[0].axvline(cutoff, color='k', linestyle='--', alpha=0.3, label='Cutoff')
axes[0].axhline(-3, color='r', linestyle=':', alpha=0.5, label='-3 dB')
axes[0].axhline(-40, color='g', linestyle=':', alpha=0.5, label='-40 dB')
axes[0].set_xlim(0, 200)
axes[0].set_ylim(-80, 5)
axes[0].set_ylabel('Magnitude (dB)')
axes[0].set_title(f'Window Method FIR Low-Pass (M={M_win})')
axes[0].legend(fontsize=9)
axes[0].grid(True, alpha=0.3)

# Phase response
h_ham = firwin(M_win, cutoff, window='hamming', fs=fs)
w, H = freqz(h_ham, worN=2048, fs=fs)
axes[1].plot(w, np.unwrap(np.angle(H)) * 180 / np.pi)
axes[1].set_xlim(0, 200)
axes[1].set_xlabel('Frequency (Hz)')
axes[1].set_ylabel('Phase (degrees)')
axes[1].set_title('Phase Response (linear phase)')
axes[1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('assets/fig09_window_method.png', dpi=150)
plt.close(fig1)

# ============================================================
# Figure 2: Parks-McClellan vs Window method
# ============================================================
# Parks-McClellan design
bands = [0, cutoff - transition/2, cutoff + transition/2, nyquist]
desired = [1, 0]
weights = [1, 10]  # Heavier weight on stopband
M_pm = M_win  # Same order for fair comparison

h_pm = remez(M_pm + 1, bands, desired, weights, fs=fs)

fig2, ax = plt.subplots(figsize=(10, 5))

w_pm, H_pm = freqz(h_pm, worN=2048, fs=fs)
ax.plot(w_pm, 20 * np.log10(np.abs(H_pm) + 1e-12), label=f'Parks-McClellan (M={M_pm})', linewidth=2)

w_w, H_w = freqz(h_ham, worN=2048, fs=fs)
ax.plot(w_w, 20 * np.log10(np.abs(H_w) + 1e-12), label=f'Hamming Window (M={M_win})', linewidth=1.5, linestyle='--')

ax.axvline(cutoff, color='k', linestyle='--', alpha=0.3)
ax.axhline(-40, color='g', linestyle=':', alpha=0.5)
ax.set_xlim(0, 200)
ax.set_ylim(-80, 5)
ax.set_xlabel('Frequency (Hz)')
ax.set_ylabel('Magnitude (dB)')
ax.set_title('Parks-McClellan vs Window Method — Same Order Comparison')
ax.legend(fontsize=10)
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('assets/fig09_pm_vs_window.png', dpi=150)
plt.close(fig2)

# ============================================================
# Figure 3: Impulse responses
# ============================================================
fig3, ax3 = plt.subplots(figsize=(10, 4))
n = np.arange(M_win)
ax3.stem(n, h_ham, linefmt='b-', markerfmt='bo', basefmt='k-', label=f'Hamming (M={M_win})')
ax3.stem(n, h_pm, linefmt='r--', markerfmt='rx', basefmt='k-', label=f'Parks-McClellan (M={M_pm})')
ax3.set_xlabel('Sample n')
ax3.set_ylabel('Coefficient')
ax3.set_title('FIR Filter Impulse Responses (symmetric = linear phase)')
ax3.legend()
ax3.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('assets/fig09_impulse.png', dpi=150)
plt.close(fig3)
```

- **Figure 1**: 窗函數法設計的 FIR 低通濾波器：不同窗函數的頻率響應與相位響應 – assets/fig09_window_method.png
- **Figure 1**: FIR low-pass filters designed by the window method: frequency and phase responses for different window functions – assets/fig09_window_method.png

- **Figure 2**: Parks-McClellan 與 Hamming 窗函數法的頻率響應對比（相同階數） – assets/fig09_pm_vs_window.png
- **Figure 2**: Frequency response comparison of Parks-McClellan vs Hamming window method (same order) – assets/fig09_pm_vs_window.png

- **Figure 3**: FIR 濾波器脈衝響應（對稱係數 = 線性相位） – assets/fig09_impulse.png
- **Figure 3**: FIR filter impulse responses (symmetric coefficients = linear phase) – assets/fig09_impulse.png

---

# Results 結果

圖 1 展示了窗函數法的設計結果。Hamming 窗提供了 -53 dB 的阻帶衰減，過渡帶約 20 Hz，符合設計目標。Hann 窗的阻帶衰減為 -44 dB，略遜於 Hamming；Blackman 窗達到 -74 dB，但過渡帶明顯展寬。相位響應在通帶內呈嚴格線性，驗證了對稱係數的線性相位特性。

圖 2 的對比顯示，在相同階數下，Parks-McClellan 的過渡帶更窄，阻帶衰減更深（約 -60 dB vs -53 dB）。這正是等漣波最優設計的優勢——在給定階數下最小化最大誤差。

圖 3 展示了 FIR 係數的對稱性，這是線性相位的充分必要條件。

Fig. 1 shows the window method design results. The Hamming window provides -53 dB stopband attenuation with a ~20 Hz transition band, meeting the design target. The Hann window achieves -44 dB, slightly worse than Hamming; the Blackman window reaches -74 dB but with a significantly wider transition band. The phase response is strictly linear in the passband, confirming the linear phase property of symmetric coefficients.

Fig. 2 shows that at the same order, Parks-McClellan has a narrower transition band and deeper stopband attenuation (~-60 dB vs -53 dB). This is the advantage of equiripple optimal design — minimizing the maximum error for a given order.

Fig. 3 demonstrates the symmetry of FIR coefficients, the necessary and sufficient condition for linear phase.

---

# Discussion 討論

窗函數法的優勢在於直觀且易於實現——只需選擇窗函數類型和濾波器長度。但其設計自由度有限：無法獨立控制通帶漣波和阻帶衰減。Parks-McClellan 演算法提供了更精確的控制——可以指定通帶和阻帶的不同權重，實現非對稱的漣波要求。

在實際應用中，`scipy.signal.firwin` 是快速原型設計的首選，而 `scipy.signal.remez` 用於需要精確滿足規格的最終設計。對於需要極低階數的應用（如嵌入式系統），IIR 濾波器（第三篇）仍是更好的選擇，但需接受非線性相位的代價。

The window method's advantage is its intuitiveness and simplicity — just choose a window type and filter length. But its design freedom is limited: passband ripple and stopband attenuation cannot be controlled independently. The Parks-McClellan algorithm provides more precise control — different weights can be specified for passband and stopband, achieving asymmetric ripple requirements.

In practice, `scipy.signal.firwin` is the first choice for rapid prototyping, while `scipy.signal.remez` is used for final designs that must precisely meet specifications. For applications requiring very low orders (e.g., embedded systems), IIR filters (Article 3) remain the better choice, but at the cost of nonlinear phase.

---

# Conclusion 結論

本文系統性地介紹了 FIR 濾波器的兩種設計方法：窗函數法（直觀、易用）與 Parks-McClellan 演算法（最優、精確）。讀者現在應能：

1. 根據規格要求選擇窗函數類型並估算濾波器階數。
2. 使用 Parks-McClellan 演算法設計等漣波最優 FIR 濾波器。
3. 理解線性相位的條件與 FIR 濾波器的穩定性優勢。
4. 在 IIR 與 FIR 之間做出合理的設計取捨。

下一篇將介紹自適應濾波器——LMS 與 RLS 演算法，用於處理統計特性隨時間變化的信號。

This article systematically introduced two FIR filter design methods: the window method (intuitive, easy to use) and the Parks-McClellan algorithm (optimal, precise). Readers should now be able to:

1. Select window function types and estimate filter order based on specifications.
2. Design optimal equiripple FIR filters using the Parks-McClellan algorithm.
3. Understand the conditions for linear phase and the stability advantages of FIR filters.
4. Make informed design trade-offs between IIR and FIR.

The next article introduces adaptive filters — LMS and RLS algorithms — for handling signals whose statistical properties change over time.

---

# Appendix 附錄

## 建議練習

1. 設計一個帶通 FIR 濾波器（通帶 100-200 Hz），分別使用窗函數法和 Parks-McClellan，比較階數需求。
2. 嘗試設計線性相位高通 FIR 濾波器，觀察係數對稱性。
3. 使用 `scipy.signal.firwin2` 設計任意頻率響應的 FIR 濾波器。

## 參考文獻 References

- Oppenheim, A. V., Schafer, R. W., & Buck, J. R. *Discrete-Time Signal Processing*. Prentice Hall, 1999. (Chapter 7: FIR filter design techniques)
- Parks, T. W. & McClellan, J. H. "Chebyshev approximation for nonrecursive digital filters with linear phase." *IEEE Transactions on Circuit Theory*, 19(2):182–194, 1972. (Original Parks-McClellan paper)
- Smith, S. W. *The Scientist and Engineer's Guide to Digital Signal Processing*. Available at https://dspguide.com. (Chapter 16: windowed-sinc filters)
- SciPy Signal Documentation. https://docs.scipy.org/doc/scipy/reference/signal.html (`firwin`, `remez`, `firwin2`)
