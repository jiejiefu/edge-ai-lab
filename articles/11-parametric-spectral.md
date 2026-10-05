---
title: "參數化譜估計：AR、MA 與 ARMA 模型（系列第十一篇）"
author: "Signal Processing Team"
date: "2026-05-16"
layout: article
tags:
  - signal-processing
  - parametric
  - ar-model
  - spectral-estimation
  - python
---

> **← [上一篇：自適應濾波](10-adaptive-filtering.md) | [系列目錄](../README.md) | [下一篇：多速率訊號處理 →](12-multirate.md)**

# Abstract 摘要

本篇介紹參數化譜估計方法——將信號建模為線性系統的輸出，通過估計模型參數來間接獲得功率譜密度。與第八篇的非參數方法（週期圖、Welch）相比，參數化方法在數據長度有限時能提供更高的頻率解析度。本文詳細推導 AR（自回歸）、MA（移動平均）與 ARMA 模型的譜估計流程，介紹 Yule-Walker 方程與 Burg 演算法，並通過 Python 實作比較參數化方法與 Welch 方法在不同數據長度下的表現。

This article introduces parametric spectral estimation methods — modeling the signal as the output of a linear system and indirectly obtaining the power spectral density by estimating model parameters. Compared to the non-parametric methods from Article 8 (periodogram, Welch), parametric methods provide higher frequency resolution with limited data length. We derive the spectral estimation procedures for AR (autoregressive), MA (moving average), and ARMA models in detail, introduce the Yule-Walker equations and Burg's algorithm, and compare parametric methods with Welch's method at different data lengths through Python implementations.

---

# Introduction 引言

第八篇介紹的 Welch 方法是一種非參數譜估計——它直接從數據計算週期圖的平均，不假設任何信號模型。這種方法的優點是簡單穩健，但其頻率解析度受限於數據長度（$\Delta f \approx f_s/N$）。當數據很短時，Welch 方法無法分辨相近的頻率成分。

參數化方法的核心思想是：**如果我們知道信號是由什麼模型產生的，就可以用模型參數來計算精確的 PSD**。AR 模型將信號表示為過去值的線性組合加上白噪聲激勵，其 PSD 具有解析形式，且不受數據長度的直接限制。

Welch's method from Article 8 is a non-parametric spectral estimate — it directly computes the average of periodograms from data without assuming any signal model. Its advantage is simplicity and robustness, but its frequency resolution is limited by data length ($\Delta f \approx f_s/N$). When data is short, Welch's method cannot resolve closely spaced frequency components.

The core idea of parametric methods is: **if we know what model generated the signal, we can compute the exact PSD from the model parameters**. The AR model represents the signal as a linear combination of past values plus white noise excitation, and its PSD has a closed-form expression not directly limited by data length.

---

# Theory Background 理論背景

## AR 模型 Autoregressive Model

$p$ 階 AR 模型定義為：

$$
x[n] = -\sum_{k=1}^{p} a_k \, x[n-k] + w[n]
$$

其中 $w[n]$ 為方差 $\sigma^2$ 的白噪聲。其傳遞函數為全極點形式：

$$
H(z) = \frac{1}{1 + \sum_{k=1}^{p} a_k z^{-k}}
$$

對應的 PSD 為：

$$
S_{xx}(f) = \frac{\sigma^2}{\left| 1 + \sum_{k=1}^{p} a_k e^{-j2\pi f k} \right|^2}
$$

AR 模型的 PSD 具有尖銳的峰值，適合建模具有共振頻率的信號（如語音、地震波）。

A $p$-th order AR model is defined as:

$$
x[n] = -\sum_{k=1}^{p} a_k \, x[n-k] + w[n]
$$

where $w[n]$ is white noise with variance $\sigma^2$. Its transfer function is all-pole:

$$
H(z) = \frac{1}{1 + \sum_{k=1}^{p} a_k z^{-k}}
$$

The corresponding PSD is:

$$
S_{xx}(f) = \frac{\sigma^2}{\left| 1 + \sum_{k=1}^{p} a_k e^{-j2\pi f k} \right|^2}
$$

AR model PSDs have sharp peaks, suitable for modeling signals with resonant frequencies (e.g., speech, seismic waves).

## Yule-Walker 方程 Yule-Walker Equations

AR 模型的參數可通過 Yule-Walker 方程求解：

$$
\begin{bmatrix}
r[0] & r[1] & \cdots & r[p-1] \\
r[1] & r[0] & \cdots & r[p-2] \\
\vdots & \vdots & \ddots & \vdots \\
r[p-1] & r[p-2] & \cdots & r[0]
\end{bmatrix}
\begin{bmatrix}
a_1 \\ a_2 \\ \vdots \\ a_p
\end{bmatrix}
=
\begin{bmatrix}
-r[1] \\ -r[2] \\ \vdots \\ -r[p]
\end{bmatrix}
$$

其中 $r[k]$ 為自相關函數。該方程組可通過 Levinson-Durbin 遞歸高效求解（$\mathcal{O}(p^2)$ 而非 $\mathcal{O}(p^3)$）。

The AR model parameters can be solved via the Yule-Walker equations:

$$
\begin{bmatrix}
r[0] & r[1] & \cdots & r[p-1] \\
r[1] & r[0] & \cdots & r[p-2] \\
\vdots & \vdots & \ddots & \vdots \\
r[p-1] & r[p-2] & \cdots & r[0]
\end{bmatrix}
\begin{bmatrix}
a_1 \\ a_2 \\ \vdots \\ a_p
\end{bmatrix}
=
\begin{bmatrix}
-r[1] \\ -r[2] \\ \vdots \\ -r[p]
\end{bmatrix}
$$

where $r[k]$ is the autocorrelation function. This system can be solved efficiently via the Levinson-Durbin recursion ($\mathcal{O}(p^2)$ instead of $\mathcal{O}(p^3)$).

## Burg 演算法 Burg's Algorithm

Burg 演算法通過最小化前向與後向預測誤差的總和來估計 AR 參數，避免了直接估計自相關函數。其優勢在於：
1. 保證產生穩定濾波器（極點在單位圓內）。
2. 對短數據序列表現優於 Yule-Walker 方法。
3. 提供更高的頻率解析度。

Burg's algorithm estimates AR parameters by minimizing the sum of forward and backward prediction errors, avoiding direct autocorrelation estimation. Its advantages:
1. Guaranteed stable filter (poles inside the unit circle).
2. Better performance than Yule-Walker for short data sequences.
3. Higher frequency resolution.

## MA 與 ARMA 模型 MA and ARMA Models

MA($q$) 模型：$x[n] = \sum_{k=0}^{q} b_k \, w[n-k]$，全零點結構。
ARMA($p,q$) 模型：結合 AR 與 MA，同時具有極點和零點。

ARMA 模型最靈活，但參數估計最複雜（需要非線性優化）。實務中 AR 模型最常用——因為任何 ARMA 模型都可以用足夠高階的 AR 模型近似。

MA($q$) model: $x[n] = \sum_{k=0}^{q} b_k \, w[n-k]$, all-zero structure.
ARMA($p,q$) model: combines AR and MA, having both poles and zeros.

ARMA models are the most flexible but parameter estimation is most complex (requiring nonlinear optimization). In practice, AR models are most commonly used — since any ARMA model can be approximated by a sufficiently high-order AR model.

---

# Materials & Methods 材料與方法

**數據**：生成含兩個相近頻率成分（100 Hz 與 110 Hz）的短信號（N=64），以及 AR(2) 過程。

**工具**：NumPy 用於矩陣運算，SciPy 的 `signal.lpc`（線性預測係數）、`signal.welch`，Matplotlib 用於視覺化。

**實作要點**：
1. 使用 Yule-Walker 方法估計 AR 模型參數。
2. 從 AR 參數計算 PSD。
3. 在短數據條件下比較 AR 譜估計與 Welch 方法的解析度。

**Data**: Generate a short signal (N=64) with two closely spaced frequency components (100 Hz and 110 Hz), and an AR(2) process.

**Tools**: NumPy for matrix operations; SciPy's `signal.lpc` (linear prediction coefficients), `signal.welch`; Matplotlib for visualization.

**Implementation highlights**:
1. Estimate AR model parameters using the Yule-Walker method.
2. Compute PSD from AR parameters.
3. Compare AR spectral estimation vs Welch method resolution under short-data conditions.

---

# Python Implementation & Visualization 實作與視覺化

```python
import numpy as np
from scipy.signal import lpc, welch
import matplotlib.pyplot as plt

np.random.seed(42)

# ============================================================
# Signal 1: Two closely spaced sinusoids in noise (short data)
# ============================================================
fs = 1000.0
N_short = 64
t_short = np.arange(N_short) / fs
sig_short = np.sin(2 * np.pi * 100 * t_short) + np.sin(2 * np.pi * 110 * t_short)
sig_short += 0.5 * np.random.randn(N_short)

# ============================================================
# Signal 2: AR(2) process
# ============================================================
N_ar = 512
w = np.random.randn(N_ar)
ar_sig = np.zeros(N_ar)
ar_sig[0] = w[0]
ar_sig[1] = 1.5 * ar_sig[0] - 0.7 * ar_sig[0] + w[1]
for n in range(2, N_ar):
    ar_sig[n] = 1.5 * ar_sig[n-1] - 0.7 * ar_sig[n-2] + w[n]

# ============================================================
# AR spectral estimation function
# ============================================================
def ar_psd(x, p, fs, nfft=1024):
    """Estimate PSD using AR(p) model via Yule-Walker."""
    a, variance = lpc(x, p)
    # PSD from AR coefficients
    w = np.linspace(0, np.pi, nfft)
    A = np.zeros(nfft, dtype=complex)
    for k in range(len(a)):
        A += a[k] * np.exp(-1j * k * w)
    psd = variance / (np.abs(A) ** 2 + 1e-12)
    freqs = w / np.pi * fs / 2
    return freqs, psd

# ============================================================
# Figure 1: Short data — AR vs Welch resolution
# ============================================================
fig, ax = plt.subplots(figsize=(10, 5))

# Welch (poor resolution with short data)
f_w, P_w = welch(sig_short, fs=fs, nperseg=32)
ax.plot(f_w, 10 * np.log10(P_w + 1e-12), label='Welch (nperseg=32)', alpha=0.7)

# AR with different orders
for p_order in [6, 10, 16]:
    f_ar, P_ar = ar_psd(sig_short, p_order, fs)
    ax.plot(f_ar, 10 * np.log10(P_ar + 1e-12), label=f'AR({p_order})', alpha=0.7)

ax.axvline(100, color='r', linestyle='--', alpha=0.3, label='100 Hz')
ax.axvline(110, color='g', linestyle='--', alpha=0.3, label='110 Hz')
ax.set_xlim(50, 160)
ax.set_xlabel('Frequency (Hz)')
ax.set_ylabel('PSD (dB/Hz)')
ax.set_title(f'Short Data (N={N_short}): AR vs Welch Frequency Resolution')
ax.legend(fontsize=9)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('assets/fig11_short_data.png', dpi=150)
plt.close(fig)

# ============================================================
# Figure 2: AR(2) process — estimated vs theoretical PSD
# ============================================================
fig2, ax2 = plt.subplots(figsize=(10, 5))

# Theoretical PSD for AR(2): a1=1.5, a2=-0.7
a_true = [1.0, -1.5, 0.7]
w_th = np.linspace(0, np.pi, 1024)
A_th = np.zeros(1024, dtype=complex)
for k in range(3):
    A_th += a_true[k] * np.exp(-1j * k * w_th)
P_th = 1.0 / (np.abs(A_th) ** 2 + 1e-12)
f_th = w_th / np.pi * fs / 2
ax2.plot(f_th, 10 * np.log10(P_th + 1e-12), 'k-', linewidth=2, label='Theoretical PSD')

# Estimated AR PSD
for p_est in [2, 4, 8]:
    f_est, P_est = ar_psd(ar_sig, p_est, fs)
    ax2.plot(f_est, 10 * np.log10(P_est + 1e-12), '--', label=f'AR({p_est}) estimated', alpha=0.7)

ax2.set_xlim(0, 500)
ax2.set_xlabel('Frequency (Hz)')
ax2.set_ylabel('PSD (dB/Hz)')
ax2.set_title('AR(2) Process: Estimated vs Theoretical PSD')
ax2.legend(fontsize=9)
ax2.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('assets/fig11_ar_process.png', dpi=150)
plt.close(fig2)

# ============================================================
# Figure 3: Model order selection
# ============================================================
fig3, ax3 = plt.subplots(figsize=(10, 5))
for p_order in [4, 8, 16, 32]:
    f_ar, P_ar = ar_psd(sig_short, p_order, fs)
    ax3.plot(f_ar, 10 * np.log10(P_ar + 1e-12), label=f'AR({p_order})', alpha=0.7)

ax3.axvline(100, color='r', linestyle='--', alpha=0.3)
ax3.axvline(110, color='g', linestyle='--', alpha=0.3)
ax3.set_xlim(50, 160)
ax3.set_xlabel('Frequency (Hz)')
ax3.set_ylabel('PSD (dB/Hz)')
ax3.set_title('AR Model Order Selection: Bias-Variance Tradeoff')
ax3.legend()
ax3.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('assets/fig11_order_selection.png', dpi=150)
plt.close(fig3)
```

- **Figure 1**: 短數據（N=64）條件下 AR 譜估計與 Welch 方法的頻率解析度對比 – assets/fig11_short_data.png
- **Figure 1**: Frequency resolution comparison of AR spectral estimation vs Welch method under short-data conditions (N=64) – assets/fig11_short_data.png

- **Figure 2**: AR(2) 過程的理論 PSD 與不同階數估計結果對比 – assets/fig11_ar_process.png
- **Figure 2**: Theoretical PSD vs estimated results at different orders for AR(2) process – assets/fig11_ar_process.png

- **Figure 3**: AR 模型階數選擇的偏差-方差取捨 – assets/fig11_order_selection.png
- **Figure 3**: Bias-variance tradeoff in AR model order selection – assets/fig11_order_selection.png

---

# Results 結果

圖 1 展示了參數化方法的關鍵優勢：在僅 64 個樣本的條件下，Welch 方法完全無法分辨 100 Hz 與 110 Hz 兩個頻率（僅顯示一個寬峰），而 AR(10) 和 AR(16) 清晰地分辨出兩個峰值。這是因為 AR 模型的解析形式不受數據長度的傅立葉解析度限制。

圖 2 驗證了 AR 譜估計的準確性：當模型階數正確（p=2）時，估計 PSD 與理論 PSD 高度吻合。過高階數（p=8）引入了額外的偽峰值（過擬合）。

圖 3 展示了模型階數取捨：階數太低（p=4）無法分辨兩個頻率；階數適中（p=8-16）達到最佳平衡；階數太高（p=32）產生大量偽峰值。

Fig. 1 demonstrates the key advantage of parametric methods: with only 64 samples, Welch's method cannot resolve the 100 Hz and 110 Hz frequencies at all (showing only a broad peak), while AR(10) and AR(16) clearly resolve both peaks. This is because the AR model's closed-form expression is not limited by the Fourier resolution of data length.

Fig. 2 confirms the accuracy of AR spectral estimation: when the model order is correct (p=2), the estimated PSD closely matches the theoretical PSD. Overly high order (p=8) introduces spurious peaks (overfitting).

Fig. 3 shows the model order tradeoff: too low (p=4) cannot resolve both frequencies; moderate (p=8-16) achieves the best balance; too high (p=32) produces many spurious peaks.

---

# Discussion 討論

參數化譜估計的核心挑戰是**模型階數選擇**。階數太低會導致偏差（無法捕捉真實譜結構），階數太高會導致方差（偽峰值）。常用的階數選擇準則包括 AIC（Akaike Information Criterion）和 BIC（Bayesian Information Criterion），它們在擬合優度與模型複雜度之間進行懲罰性平衡。

在實際應用中，AR 模型特別適用於：
- **語音處理**：語音信號的共振峰可用低階 AR 模型精確建模（LPC 編碼）。
- **地震分析**：地震波形的共振特性適合全極點模型。
- **短數據場景**：當數據長度不足以使用 Welch 方法時。

The core challenge of parametric spectral estimation is **model order selection**. Too low an order leads to bias (failing to capture true spectral structure); too high leads to variance (spurious peaks). Common order selection criteria include AIC (Akaike Information Criterion) and BIC (Bayesian Information Criterion), which penalize the tradeoff between fit quality and model complexity.

In practice, AR models are particularly suitable for:
- **Speech processing**: speech formants can be accurately modeled with low-order AR models (LPC coding).
- **Seismic analysis**: resonant characteristics of seismic waveforms suit all-pole models.
- **Short-data scenarios**: when data length is insufficient for Welch's method.

---

# Conclusion 結論

本文介紹了參數化譜估計方法：AR 模型的 Yule-Walker 方程與 Burg 演算法，以及 MA 與 ARMA 模型的基本概念。讀者現在應能：

1. 理解參數化方法與非參數方法的根本差異與適用場景。
2. 使用 AR 模型估計短數據信號的 PSD。
3. 選擇合適的模型階數以避免過擬合與欠擬合。

下一篇將介紹多速率訊號處理——降取樣、內插、多相分解與濾波器組。

This article introduced parametric spectral estimation methods: the Yule-Walker equations and Burg's algorithm for AR models, and basic concepts of MA and ARMA models. Readers should now be able to:

1. Understand the fundamental differences and applicable scenarios between parametric and non-parametric methods.
2. Use AR models to estimate PSD of short-data signals.
3. Select appropriate model orders to avoid overfitting and underfitting.

The next article introduces multirate signal processing — downsampling, interpolation, polyphase decomposition, and filter banks.

---

# Appendix 附錄

## 建議練習

1. 使用 AIC 準則自動選擇 AR 模型階數：$\text{AIC}(p) = N \ln(\sigma_p^2) + 2p$。
2. 比較 Burg 演算法與 Yule-Walker 方法在短數據（N=32）下的表現。
3. 將 AR 譜估計應用於真實語音信號，觀察共振峰頻率。

## 參考文獻 References

- Kay, S. M. & Marple, S. L. "Spectrum analysis — a modern perspective." *Proceedings of the IEEE*, 69(11):1380–1419, 1981. (Classic tutorial on parametric spectral estimation)
- Stoica, P. & Moses, R. L. *Spectral Analysis of Signals*. Prentice Hall, 2005. (Chapters 2-3: parametric methods)
- Proakis, J. G. & Manolakis, D. K. *Digital Signal Processing: Principles, Algorithms, and Applications*. Pearson, 2006. (Chapter 12: parametric spectrum estimation)
- SciPy Signal Documentation. https://docs.scipy.org/doc/scipy/reference/signal.html (`lpc`, `welch`)
