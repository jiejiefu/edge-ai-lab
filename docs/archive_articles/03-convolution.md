---
title_en: "Filtering and Convolution (Part 3)"
title: "濾波與卷積（系列第三篇）"
author: "Signal Processing Team"
date: "2026-04-23"
layout: article
tags:
  - signal-processing
  - convolution
  - filtering
  - group-delay
  - python
---

> **← [上一篇：頻域分析與 FFT](02-fft.md) | [系列目錄](../../README.md) | [下一篇：時頻分析與 STFT →](04-stft.md)**

> **← [Previous: Frequency-Domain Analysis and the FFT](02-fft.md) | [Series index](../../README.md) | [Next: Time-Frequency Analysis and the STFT →](04-stft.md)**

# Abstract 摘要

本篇探討時域與頻域的濾波理論，並以完整的推導與可驗證的量測說明兩者的等價關係。本文從離散卷積的定義出發，**推導卷積定理**（時域卷積等價於頻域逐點乘法），並說明**頻率響應 $H(e^{j\omega})$** 的定義與其「複數指數訊號的特徵值」這個關鍵意涵。針對相位議題，本文引入**群延遲** $\tau_g(\omega) = -\mathrm{d}\arg H/\mathrm{d}\omega$，並證明**線性相位的充要條件是 FIR 係數的對稱性**，此時 $\tau_g = (M-1)/2$ 為常數。實作部分使用 `scipy.signal.freqz` 量測頻率響應、`scipy.signal.group_delay` 量測群延遲，並以 4 階 Butterworth IIR 與 257 抽頭 FIR 窗函數法兩種設計做對照。本文亦探討一個常被忽略的效應：因果 IIR 濾波器從零初始狀態啟動時的**起始瞬態**，並以「預載狀態」對照實驗證明它只是初始條件的產物、而非濾波器的性質；最後以數值實驗驗證卷積定理、說明循環卷積的補零要求，並實測直接卷積 $\mathcal{O}(NM)$ 與 FFT 卷積 $\mathcal{O}(N\log N)$ 的實際 crossover 點。

This article treats filtering in the time and frequency domains and demonstrates their equivalence by derivation and by verifiable measurement. Starting from the definition of discrete convolution, it **derives the convolution theorem** (convolution in time equals pointwise multiplication in frequency) and explains what the **frequency response $H(e^{j\omega})$** means — it is the eigenvalue that LTI systems assign to complex exponentials. It introduces the **group delay** $\tau_g(\omega) = -\mathrm{d}\arg H/\mathrm{d}\omega$ and proves that **linear phase requires symmetric FIR coefficients**, giving the constant delay $\tau_g = (M-1)/2$. The implementation uses `scipy.signal.freqz` for the response and `scipy.signal.group_delay` for the delay, comparing a 4th-order Butterworth IIR against a 257-tap window-method FIR for the same specification. It also examines an easily missed effect: the **startup transient** of a causal IIR filter started from zero state, and proves by a warm-start control run that this is a property of the initial condition rather than of the filter. Finally the convolution theorem is verified numerically, the zero-padding requirement for circular convolution is explained, and the actual crossover point between direct convolution $\mathcal{O}(NM)$ and FFT convolution $\mathcal{O}(N\log N)$ is measured rather than assumed.

---

# Introduction 引言

信號濾波是訊號處理中最常見的操作之一。透過選擇性地增益或抑制特定頻率成分，濾波器可以去除雜訊、提取目標特徵或平滑波形。在時域中，濾波操作表現為輸入信號與濾波器脈衝響應的卷積；在頻域中，則對應為兩者頻譜的乘積。

這兩種觀點不是兩套並行的技巧，而是同一件事的兩面——這正是**卷積定理**的內容。第一篇已經說明 DFT 把時域與頻域接起來；本篇要補上的是：濾波在這兩個域中的表現形式，以及一個更實際的問題——**濾波器會把訊號延遲多少、相位扭曲多少**。相位問題在文獻中常被一句「IIR 沒有線性相位」帶過，但它在生物醫學訊號、音訊與通訊系統中往往是決定性的取捨，因此本文會把它量化：量出群延遲、驗證線性相位的條件，並說明代價（延遲）有多大。

Filtering is among the most common operations in signal processing. By selectively amplifying or attenuating specific frequency components, filters can remove noise, extract features of interest, or smooth waveforms. In the time domain, filtering is expressed as the convolution of the input signal with the filter's impulse response; in the frequency domain, it corresponds to a pointwise product of their spectra.

These are not two parallel techniques but two views of one operation — that is the content of the **convolution theorem**. Article 01 already connected the two domains through the DFT. What this article adds is how filtering appears in each domain, and one more practical question: **how much does a filter delay and distort a signal, really?** Phase is usually dismissed with a single sentence ("IIR filters do not have linear phase"), yet in biomedical, audio and communication systems it is often the decisive constraint. This article quantifies it: it measures the group delay, verifies the condition for linear phase, and measures what that condition costs in delay.

---

# Theory Background 理論背景

## 離散卷積 Discrete Convolution

對於兩個離散序列 $x[n]$ 與 $h[n]$，其卷積定義為：

$$
y[n] = (x * h)[n] = \sum_{k=-\infty}^{\infty} x[k]\, h[n - k]
$$

在實際計算中，我們使用有限長度的序列。假設 $x$ 長度為 $N$，$h$ 長度為 $M$，則輸出 $y$ 的長度為 $N + M - 1$。Python 中可使用 `numpy.convolve` 直接計算。這個「$N + M - 1$」的長度並非細節：它正是稍後循環卷積出錯的根源。

卷積有兩個等價的實作形式。**直接形式**就是上面的求和，每個輸出點需要 $M$ 次乘法，因此總運算量為 $\mathcal{O}(NM)$。**FFT 形式**則先把兩者變換到頻域相乘再變換回來，運算量為 $\mathcal{O}(N\log N)$。常見的誤解是把直接卷積的複雜度寫成 $\mathcal{O}(N^2)$——那是**直接計算 DFT**的複雜度，不是卷積的；卷積是 $NM$。這個區別有實際後果：短核（例如 5 抽頭的 IIR 分子）用直接法更快，而長核才值得動用 FFT（本文實測了這個 crossover 點）。

For two discrete sequences $x[n]$ and $h[n]$, their convolution is defined as:

$$
y[n] = (x * h)[n] = \sum_{k=-\infty}^{\infty} x[k]\, h[n - k]
$$

In practice we work with finite-length sequences: if $x$ has length $N$ and $h$ has length $M$, the output has length $N + M - 1$, computable directly with `numpy.convolve`. That $N + M - 1$ is not a detail — it is exactly where circular convolution goes wrong below.

Convolution has two equivalent implementations. The **direct form** is the summation above, costing $\mathcal{O}(NM)$. The **FFT form** transforms both operands, multiplies pointwise, and transforms back, costing $\mathcal{O}(N\log N)$. A common mistake is to quote the direct convolution as $\mathcal{O}(N^2)$ — that is the cost of computing the **DFT directly**, not of convolving. The distinction matters: a short kernel (the 5-tap numerator of an IIR filter) is faster directly, and only long kernels justify the FFT route. This article measures that crossover point.

## 卷積定理的推導 Deriving the Convolution Theorem

設 $X(e^{j\omega})$ 與 $H(e^{j\omega})$ 分別為 $x$ 與 $h$ 的 DTFT。把卷積定義代入 $y$ 的 DTFT，並交換求和順序（絕對收斂時合法）：

$$
\begin{aligned}
Y(e^{j\omega}) &= \sum_{n=-\infty}^{\infty} y[n]\, e^{-j\omega n} \\
&= \sum_{n=-\infty}^{\infty} \sum_{k=-\infty}^{\infty} x[k]\, h[n-k]\, e^{-j\omega n}
\end{aligned}
$$

令 $m = n - k$（即 $n = m + k$），則

$$
\begin{aligned}
Y(e^{j\omega}) &= \sum_{k}\sum_{m} x[k]\, h[m]\, e^{-j\omega(m+k)} \\
&= \sum_{k} x[k] e^{-j\omega k} \sum_{m} h[m] e^{-j\omega m} \\
&= X(e^{j\omega})\; H(e^{j\omega})
\end{aligned}
$$

最後一步僅僅是把乘積分配律用在兩個獨立的求和上。**卷積定理沒有任何額外的假設，只是一次變數替換。** 對 DTFT 成立的版本不需要任何窗或正交性條件；對有限長度 DFT 則需補零到 $N + M - 1$，否則兩端會發生循環混疊。

Substituting the convolution definition into the DTFT of $y$ and interchanging the sums (legal under absolute convergence):

$$
\begin{aligned}
Y(e^{j\omega}) &= \sum_{n} \sum_{k} x[k]\, h[n-k]\, e^{-j\omega n} \\
&\xrightarrow{\,m = n-k\,} \sum_{k} x[k] e^{-j\omega k} \sum_{m} h[m] e^{-j\omega m} \\
&= X(e^{j\omega})\; H(e^{j\omega})
\end{aligned}
$$

The last step is nothing but the distributive law applied to two independent sums. **The convolution theorem assumes nothing; it is a change of variables.** The DTFT version needs no windows or orthogonality conditions; the finite-length DFT version needs zero padding to $N + M - 1$, otherwise the two ends alias circularly.

## 頻率響應 $H(e^{j\omega})$ 的意義 What $H(e^{j\omega})$ Actually Means

對有限長度的脈衝響應，頻率響應就是它的 DTFT：

$$
H(e^{j\omega}) = \sum_{m=0}^{M-1} h[m]\, e^{-j\omega m}
$$

它的意義可以由一個簡單的代入得到。取輸入為複數指數 $x[n] = e^{j\omega_0 n}$：

$$
y[n] = \sum_k e^{j\omega_0 k} h[n-k] = \sum_m h[m] e^{j\omega_0(n-m)} = e^{j\omega_0 n}\, H(e^{j\omega_0})
$$

也就是說，**複數指數通過 LTI 系統後，頻率不變、振幅與相位被乘上 $H(e^{j\omega_0})$**。由於任意訊號都能展開成複數指數的疊加（傅立葉級數/變換），線性時不變系統對每個頻率的處理互相獨立——這正是「時域卷積等於頻域逐點乘法」的物理意義，也是 LTI 系統可對角化的原因。

$H$ 的極座標形式把兩個效應分開：

$$
H(e^{j\omega}) = |H(e^{j\omega})|\, e^{j\phi(\omega)}
$$

- $|H|$ 決定**增益**，即該頻率被放大或衰減多少。
- $\phi(\omega)$ 決定**相位**，即該頻率被延遲多少——這是下一節的主題。

For finite-length $h$ the frequency response is its DTFT:

$$
H(e^{j\omega}) = \sum_{m=0}^{M-1} h[m]\, e^{-j\omega m}
$$

Its meaning follows from one substitution. Feeding in $x[n] = e^{j\omega_0 n}$:

$$
y[n] = \sum_k e^{j\omega_0 k} h[n-k] = \sum_m h[m] e^{j\omega_0(n-m)} = e^{j\omega_0 n}\, H(e^{j\omega_0})
$$

A complex exponential passes through an LTI system with its frequency unchanged and its amplitude and phase multiplied by $H(e^{j\omega_0})$. Because any signal expands as a superposition of complex exponentials, an LTI system treats each frequency independently — which is precisely the physical content of "convolution in time equals multiplication in frequency", and the reason LTI systems are diagonalised by the DFT.

Writing $H = |H| e^{j\phi}$ separates the two effects: $|H|$ is the **gain** applied to each frequency, and $\phi(\omega)$ is the **phase**, i.e. how much each frequency is delayed — the subject of the next section.

## 群延遲與線性相位 Group Delay and Linear Phase

一個窄頻訊號 $x(t) = A\cos(\omega_0 t + \theta)$ 通過濾波器後變成 $A|H(\omega_0)|\cos(\omega_0 t + \theta + \phi(\omega_0))$，幅度被縮放、相位被旋轉。若 $\phi(\omega)$ 對頻率是線性的，這個旋轉就等價於一個**時間延遲**：由 $\phi(\omega_0) = -\tau\omega_0$ 得 $\tau = -\phi(\omega_0)/\omega_0$。更一般的窄頻延遲由**群延遲**給出：

$$
\tau_g(\omega) = -\frac{\mathrm{d}\phi(\omega)}{\mathrm{d}\omega} \quad [\text{samples}]
$$

若 $\tau_g$ 與頻率無關，訊號的所有頻率成分被延遲同樣的時間，波形形狀得以保留——這就是**線性相位**，也是 ECG、EEG、音樂與通訊波形處理的硬性要求。反之，若 $\tau_g$ 隨頻率變化，各頻率成分的延遲不同，脈衝就會被**展寬或變形**，即使 $|H|$ 完全平坦。

**線性相位的充要條件**：長度為 $M$ 的因果 FIR 濾波器具有線性相位，若且唯若其係數對稱或反對稱：

$$
h[n] = h[M-1-n] \quad (\text{對稱, Type I/II}) \qquad\text{或}\qquad h[n] = -h[M-1-n] \quad (\text{反對稱})
$$

此時相位為 $\phi(\omega) = -\omega(M-1)/2 + \beta$（$\beta$ 為常數），群延遲恆為

$$
\tau_g(\omega) = \frac{M-1}{2}
$$

這解釋了兩個常見的工程事實：

1. **FIR 的延遲是設計參數，不是副作用**：$M$ 抽頭的 FIR 必然延遲 $(M-1)/2$ 個取樣，無法減少（除非縮短 $M$，而那會犧牲陡峭度）。
2. **因果且穩定的 IIR 濾波器不可能有精確線性相位**：線性相位要求所有極點恰在單位圓上，那會使系統不穩定。因此 IIR 只能「近似」線性相位（例如 all-pass 補償），代價是額外的階數與延遲。

若相位失真完全不可接受但又必須即時處理，標準做法是**零相位濾波**：把訊號正著濾一次、反著濾一次（`scipy.signal.filtfilt`），等效響應為 $|H|^2$ 且延遲為零；代價是需要整段訊號（無法串流）且等效階數加倍。

A narrowband signal $A\cos(\omega_0 t + \theta)$ emerges as $A|H(\omega_0)|\cos(\omega_0 t + \theta + \phi(\omega_0))$. If $\phi$ is linear in frequency, that rotation is equivalent to a pure delay, with $\tau = -\phi(\omega_0)/\omega_0$ for a single tone; the general narrowband delay is the **group delay**:

$$
\tau_g(\omega) = -\frac{\mathrm{d}\phi(\omega)}{\mathrm{d}\omega} \quad [\text{samples}]
$$

If $\tau_g$ does not depend on frequency, every component is delayed equally and the waveform shape survives — **linear phase**, a hard requirement for ECG, EEG, music and communications. If $\tau_g$ varies, the pulse is stretched or distorted even when $|H|$ is perfectly flat.

**The condition for linear phase**: a causal FIR filter of length $M$ has linear phase if and only if its coefficients are symmetric or antisymmetric,

$$
h[n] = h[M-1-n] \quad (\text{symmetric}) \qquad\text{or}\qquad h[n] = -h[M-1-n] \quad (\text{antisymmetric})
$$

in which case $\phi(\omega) = -\omega(M-1)/2 + \beta$ and

$$
\tau_g(\omega) = \frac{M-1}{2}
$$

Two engineering consequences follow. First, **the delay of an FIR is a design parameter, not a side effect**: an $M$-tap FIR must delay by $(M-1)/2$ samples, and it cannot be shortened except by shortening $M$, which costs selectivity. Second, **a causal, stable IIR filter cannot have exact linear phase**: linear phase would require all poles exactly on the unit circle, which is unstable; IIR designs can only approximate it, at the price of extra order and delay.

When phase distortion is unacceptable and offline processing is allowed, the standard remedy is **zero-phase filtering**: run the filter forwards and backwards (`scipy.signal.filtfilt`), giving an effective response of $|H|^2$ with zero delay, at the cost of needing the whole record and doubling the effective order.

## 濾波器類型 Filter Types

根據通帶特性，濾波器可分為以下基本類型：

- **低通濾波器 (Low-Pass)**：保留低於截止頻率的成分，衰減高頻成分。
- **高通濾波器 (High-Pass)**：保留高於截止頻率的成分，衰減低頻成分。
- **帶通濾波器 (Band-Pass)**：保留某一頻率範圍內的成分。
- **陷波濾波器 (Notch)**：衰減某一特定窄頻成分（如 50/60 Hz 工頻干擾）。

根據實現方式，又可分為 IIR（無限脈衝響應）與 FIR（有限脈衝響應）兩大類。IIR 濾波器（如 Butterworth、Chebyshev）可用較低階數達到陡峭的衰減曲線，但群延遲隨頻率劇烈變化、無法保證線性相位；FIR 濾波器則能以對稱係數保證線性相位，但需要較高的階數——而階數直接決定了 $(M-1)/2$ 的延遲代價。

Based on passband characteristics, filters fall into these basic categories:

- **Low-Pass**: retains components below the cutoff, attenuates high frequencies.
- **High-Pass**: retains components above the cutoff, attenuates low frequencies.
- **Band-Pass**: retains components within a given range.
- **Notch**: attenuates a narrow component such as 50/60 Hz mains interference.

By implementation, filters are IIR (infinite impulse response) or FIR (finite impulse response). IIR filters (Butterworth, Chebyshev) reach steep roll-off at low order, but their group delay varies strongly with frequency and cannot be linear; FIR filters guarantee linear phase through symmetric coefficients, but need far more taps — and the tap count is exactly what sets the $(M-1)/2$ delay penalty.

## 窗效應與穩健性 Window Effects and Robustness

理想低通的脈衝響應是 $\sin(\omega_c n)/(\pi n)$，無限長且不絕對收斂，因此不可能實現；必須截斷。截斷在時域造成不連續，在頻域造成**吉布斯現象（Gibbs phenomenon）**——截止頻率附近的振盪，其過衝量不隨長度增加而減少，只會變得更窄。

加窗是標準解法：把理想響應乘上窗函數（矩形、Hamming、Hanning、Blackman 等），使截斷邊界連續，代價是過渡帶變寬。選擇窗函數本質上是在**過渡帶寬度（頻率選擇性）**與**旁瓣衰減（時域振盪）**之間取捨。本文採用的 `firwin` 即窗函數法：`scipy.signal.firwin` 預設以 Hamming 窗加權，因此其截止頻率定義為 **-6 dB 點**，與 Butterworth 的 **-3 dB 點**定義不同——比較兩者時必須注意，否則會誤以為 FIR 的通帶較窄。窗函數法與 Parks–McClellan 等最佳化設計的完整比較見第九篇。

The ideal low-pass impulse response $\sin(\omega_c n)/(\pi n)$ is infinite in length and not absolutely summable, so it cannot be realised; it must be truncated. Truncation introduces a time-domain discontinuity and therefore the **Gibbs phenomenon** in the frequency domain — ringing near the cutoff whose overshoot does not shrink with length, it only gets narrower.

Windowing is the standard remedy: multiplying by a window makes the truncated ends continuous, at the cost of a wider transition band. Selecting a window is a trade-off between **transition-band width (frequency selectivity)** and **side-lobe decay (time-domain ringing)**. The `firwin` used here *is* the window method — it applies a Hamming window by default, so its cutoff is defined at the **-6 dB point**, unlike the Butterworth's **-3 dB point**. Comparing the two without noticing this makes the FIR look as though it has a narrower passband. A full comparison of the window method and optimal designs such as Parks–McClellan appears in Article 09.

---

# Materials & Methods 材料與方法

**數據**：取與第一、二篇相同的記錄（5 Hz 幅度 1.0 的正弦 + $\sigma = 0.5$ 的高斯白噪聲，$f_s = 1000$ Hz），取前 $N = 1024$ 個樣本（1.024 s）。截止頻率定為 20 Hz，目標是保留 5 Hz 成分並移除其餘全部能量。

**工具**：NumPy 與 `numpy.fft` 用於卷積與頻譜；SciPy 的 `butter`（IIR 設計）、`firwin`（FIR 窗函數法設計）、`lfilter`（時域遞迴/捲積）、`freqz`（頻率響應）、`group_delay`（群延遲）、`fftconvolve`（FFT 卷積）。樣式與色彩語意取自共用的 `scripts/theme.py`。

**實作要點**：
1. 以**同一份規格**設計兩種濾波器（4 階 Butterworth IIR 與 257 抽頭窗函數法 FIR），並用 `freqz` 量測 $|H|$。
2. 用 `group_delay` 在 1–400 Hz 的八個頻點量測群延遲，證明 FIR 的延遲恆為 $(M-1)/2 = 128$ 而 IIR 的延遲變動 229 倍。
3. 以**互相關**獨立量測濾波器的延遲（用濾波後的**雜訊**而非整段記錄作為參考，因為純量測的相關函數會以週期為週期重複），與 `group_delay` 的結果對照。
4. 設計一個「預載初始狀態」的對照實驗，證明 IIR 起始瞬態只是初始條件的產物，並量測其建立時間。
5. 以數值實驗驗證卷積定理（時域直接卷積 vs 頻域乘法），並示範補零不足時循環卷積的誤差。
6. 實測直接卷積與 FFT 卷積的耗時，找出 $\mathcal{O}(NM)$ 與 $\mathcal{O}(N\log N)$ 的實際 crossover 點。
7. 濾波前後頻譜一律使用 `theme.single_sided_mag` 的單一等級慣例，避免兩種刻度並列。

**Data**: the same record as Articles 01 and 02 (a 5 Hz tone of amplitude 1.0 plus Gaussian white noise with $\sigma = 0.5$ at $f_s = 1000$ Hz), truncated to its first $N = 1024$ samples (1.024 s). The cutoff is 20 Hz; the goal is to keep the 5 Hz component and remove everything else.

**Tools**: NumPy and `numpy.fft` for convolution and spectra; SciPy's `butter` (IIR design), `firwin` (window-method FIR design), `lfilter` (time-domain recursion / convolution), `freqz` (frequency response), `group_delay` (group delay) and `fftconvolve` (FFT convolution). Styling and colour semantics come from the shared `scripts/theme.py`.

**Implementation highlights**:
1. Design two filters against **one specification** (4th-order Butterworth IIR and a 257-tap window-method FIR) and measure $|H|$ with `freqz`.
2. Measure the group delay at eight frequencies from 1 to 400 Hz with `group_delay`, showing the FIR pinned at $(M-1)/2 = 128$ samples while the IIR varies by a factor of 229.
3. Measure the delay independently by cross-correlation — using the filtered **noise** rather than the whole record as the reference, because the correlation of a pure tone repeats every period and would make a 128-sample delay indistinguishable from a -72-sample one.
4. Run a control experiment with a **pre-loaded initial state** to show the IIR startup transient is a property of the initial condition, and measure how long it lasts.
5. Verify the convolution theorem numerically and exhibit the error incurred when the padding is too short.
6. Time direct against FFT convolution to find the real crossover point between $\mathcal{O}(NM)$ and $\mathcal{O}(N\log N)$.
7. Use one spectral convention (`theme.single_sided_mag`) before and after filtering, never two side by side.

---

# Python Implementation & Visualization 實作與視覺化

完整腳本為 `scripts/03_convolution_demo.py`。以下為核心結構的節錄；完整內容請直接執行腳本。

The complete script is `scripts/03_convolution_demo.py`. Below is an excerpt of its core structure; run the script for the full version.

```python
import numpy as np
from numpy.fft import irfft, rfft
from scipy.signal import (butter, fftconvolve, firwin, freqz,
                          group_delay, lfilter)
import theme                      # shared style, colours and savefig policy

theme.apply_theme()
np.random.seed(42)

FS, N, CUTOFF, ORDER, FIR_TAPS = 1000.0, 1024, 20.0, 4, 257
T = np.arange(N) / FS
CLEAN = np.sin(2 * np.pi * 5.0 * T)
SIG = CLEAN + 0.5 * np.random.randn(N)

# ---- two designs, one specification ------------------------------
B, A = butter(ORDER, CUTOFF / (FS / 2), btype="low")     # IIR
H = firwin(FIR_TAPS, CUTOFF, fs=FS)                       # FIR (Hamming)

# ---- frequency response: freqz() -------------------------------
w, h_iir = freqz(B, A, worN=4096, fs=FS)
_, h_fir = freqz(H, [1.0], worN=4096, fs=FS)

# ---- group delay: flat for a linear-phase FIR, not for the IIR --
w_gd = np.array([1., 5., 10., 20., 50., 100., 200., 400.])
_, gd_iir = group_delay((B, A), w=w_gd, fs=FS)           # 20.8 -> 0.09
_, gd_fir = group_delay((H, [1.0]), w=w_gd, fs=FS)       # 128.0 everywhere

# ---- the startup transient is an initial-condition artefact -----
PRE = 2048
clean_pre = np.sin(2 * np.pi * 5.0 * np.arange(-PRE, 0) / FS)
_, z0 = lfilter(B, A, clean_pre, zi=np.zeros(max(len(A), len(B)) - 1))
y_warm, _ = lfilter(B, A, SIG, zi=z0)    # warm start: no transient
diff = np.abs(lfilter(B, A, SIG) - y_warm)
settle = int(np.max(np.where(diff > 0.05 * np.max(np.abs(y_warm[200:])))[0])) + 1

# ---- convolution theorem: padding to N + M - 1, not to N -------
req = N + max(len(A), len(B)) - 1
nfft = 1 << int(np.ceil(np.log2(req)))
y_lin = np.convolve(SIG, B)[:N]
y_fd = irfft(rfft(SIG, nfft) * rfft(B, nfft), n=nfft)[:N]
y_fd_iir = irfft(rfft(SIG, nfft) * rfft(B, nfft) / rfft(A, nfft), n=nfft)[:N]

fig = plt.figure(figsize=(15.0, 8.2))
gs = fig.add_gridspec(2, 3)
ax_a = fig.add_subplot(gs[0, 0])   # input
ax_b = fig.add_subplot(gs[0, 1])   # IIR startup transient
ax_c = fig.add_subplot(gs[0, 2])   # spectra before/after
ax_d = fig.add_subplot(gs[1, 0:2]) # freqz magnitude
ax_e = fig.add_subplot(gs[1, 2])   # group_delay
...
p = theme.save(fig, "fig03_convolution.png")
print(f"Saved: {p}")
```

![(a) 輸入記錄：5 Hz 目標成分被寬頻雜訊淹沒](assets/fig03_convolution.png)

*Figure 1 — (a) 輸入記錄：5 Hz 目標成分被寬頻雜訊淹沒；(b) IIR 起始瞬態——零初始狀態下輸出需要 23 ms 才進入穩態，與「預載狀態」的輸出疊加比較，證明這只是初始條件的產物；(c) 濾波前後頻譜（同一 `single_sided_mag` 慣例），綠色虛線為頻域乘法的等效結果，與 `lfilter` 完全重合；(d) 兩種設計的頻率響應（`freqz`），在 200 Hz 處分別達 -85.0 dB 與 -76.8 dB；(e) 群延遲（`group_delay`），FIR 恆為 128 samples 的水平線即線性相位，IIR 則從 20.8 掉到 0.09 samples*

*Figure 1 — (a) The input record: a 5 Hz target buried in broadband noise. (b) The IIR startup transient — from a zero initial state the output needs 23 ms to reach steady state; overlaid with a warm-start run, which shows the transient is purely an initial-condition artefact. (c) Spectra before and after filtering in one `single_sided_mag` convention; the green dashed curve is the frequency-domain equivalent and coincides with `lfilter`. (d) Frequency responses of both designs (`freqz`), reaching -85.0 dB and -76.8 dB at 200 Hz. (e) Group delay (`group_delay`): the FIR's flat 128-sample line *is* linear phase, while the IIR falls from 20.8 to 0.09 samples*

---

# Results 結果

**頻率響應與截止頻率定義**：兩種設計在 5 Hz 皆接近 0 dB（IIR -0.000 dB、FIR -0.032 dB），因此都能保住目標成分。在截止頻率 20 Hz 處，IIR 為 -3.027 dB、FIR 為 -6.095 dB——差異並非優劣，而是**截止頻率定義不同**：Butterworth 以 -3 dB 點為 $f_c$，`firwin` 的窗函數法以 -6 dB 點為 $f_c$。在 200 Hz 處，IIR 達 -84.990 dB，FIR 為 -76.794 dB；Butterworth 的漸近衰減率為 $6\times$ 階數 = 24 dB/octave，窗函數法則必須先跨過過渡帶才會達到自己的漸近線，257 抽頭正是換來這 -76.8 dB 的代價。

**群延遲與線性相位**：FIR 的群延遲在 1–400 Hz 的全部八個頻點上都是 128.000 samples，浮動量僅 $2.0\times10^{-10}$ samples，恰好等於 $(M-1)/2 = (257-1)/2$——這是線性相位的定義式，也是對稱係數的直接後果。IIR 的群延遲則從 1 Hz 的 20.789 samples 變化到 400 Hz 的 0.091 samples，跨度 29.395 samples、變動 229 倍；其最大值出現在截止頻率附近（20 Hz 處 29.486 samples），因為過渡帶的相位斜率最陡。線性相位的代價因此非常具體：**FIR 的延遲是 IIR 的 6 倍（128 ms 對 21 ms）**，而且無法在不犧牲選擇性的前提下縮短。

**獨立量測的延遲**：以互相關量測濾波後**雜訊**與原始雜訊的對齊，得到 IIR 23 samples、FIR 128 samples。FIR 的量測值與 `group_delay` 的 128.000 完全一致；IIR 的 23 samples 落在其 1 Hz 的 20.8 與 20 Hz 的 29.5 之間，正是寬頻訊號應有的加權結果。這裡有一個方法學上的陷阱值得記錄：若改用整段記錄（含 5 Hz 純量測）作為互相關參考，結果會是 IIR 22 samples、FIR **-72** samples——因為 5 Hz 的相關函數以 200 samples（其週期）為週期重複，128 samples 的延遲與 -72 samples 的延遲在相關圖上完全無法區分。

**IIR 起始瞬態**：以零初始狀態啟動時，輸出與「預載穩態」輸出的差異在 5% 準則下直到第 23 個樣本（23.0 ms）才不再超出容許範圍。用同一個濾波器、但把狀態先用一段 2048 樣本的乾淨正弦前導記錄充飽，瞬態**完全消失**——這證明起始瞬態是由初始條件（而非濾波器本身）決定的，其衰減速度由最外側極點的模決定：Butterworth 的最外側極點半徑為 0.9531，瞬態以 $0.953^n$ 衰減，時間常數 20.8 ms。

**濾波效果**：以最小平方擬合移除 5 Hz 分量後，輸入殘差 rms 為 0.49404；IIR 輸出降至 0.09947（**雜訊抑制 +13.92 dB**），擬合出的 5 Hz 幅度為 1.00661，相對於輸入擬合值的增益誤差僅 -0.041 dB。FIR 輸出的殘差 rms 為 0.08613（**+15.17 dB**），擬合幅度 1.00031、增益誤差 -0.095 dB。也就是說在這個規格下 FIR 的抑噪略優於 IIR，但代價是 6 倍的延遲與 50 倍的係數數量（257 對 5）。

**卷積定理**：線性卷積需要 1028 個樣本，因此頻域路徑補零至 2048。時域的 `np.convolve` 與頻域的乘法反變換結果最大差異僅 $1.08\times10^{-19}$，即浮點誤差量級——定理成立。對遞迴濾波器，頻域等效做法是乘上 $B/A$，與 `lfilter` 的最大差異為 $2.36\times10^{-12}$。若**只補零到 1024**，得到的其實是循環卷積：輸出**前 4 個樣本**的誤差達 $1.76\times10^{-4}$，相當於峰值的 52.7%——被折回的尾巴恰好污染記錄的開頭。

**卷積的實際耗時**（毫秒數依機器而異，這裡只引用腳本印出的比值趨勢）：直接卷積是 $\mathcal{O}(NM)$ 而非 $\mathcal{O}(N^2)$，這點在量測中很明顯。65 抽頭的短核時，FFT 路徑反而較慢（$N = 65536$ 時 direct/FFT 比值約 0.6–0.7）；換成 513 抽頭的長核，FFT 路徑就明顯領先（同一筆 $N = 65536$ 下比值約 3–5 倍）。crossover 點確實存在於短核與長核之間，位置由 $\mathcal{O}(NM)$ 與 $\mathcal{O}(N\log N)$ 的比較決定，而不是像常見說法那樣「FFT 卷積永遠比較快」。

**Frequency response and cutoff conventions**: both designs sit at essentially 0 dB at 5 Hz (IIR -0.000 dB, FIR -0.032 dB), so each preserves the target. At the 20 Hz cutoff the IIR reads -3.027 dB and the FIR -6.095 dB — a difference of definition, not of quality: Butterworth places $f_c$ at -3 dB while `firwin`'s window method places it at -6 dB. At 200 Hz the IIR reaches -84.990 dB and the FIR -76.794 dB. The Butterworth asymptote is $6\times$ order = 24 dB/octave; the window method only reaches its own asymptote after the transition band, and 257 taps is what buys the -76.8 dB.

**Group delay and linear phase**: the FIR's group delay is 128.000 samples at all eight frequencies from 1 to 400 Hz, with a spread of $2.0\times10^{-10}$ samples, exactly $(M-1)/2 = (257-1)/2$ — the defining identity of linear phase and a direct consequence of symmetric coefficients. The IIR's group delay runs from 20.789 samples at 1 Hz to 0.091 samples at 400 Hz: a spread of 29.395 samples, a factor of 229, peaking near the cutoff (29.486 samples at 20 Hz) where the phase slope of the transition band is steepest. The price of linear phase is therefore concrete: **the FIR delays six times as long as the IIR (128 ms against 21 ms)**, and cannot be shortened without giving up selectivity.

**An independent delay measurement**: cross-correlating the filtered **noise** against the original noise gives 23 samples for the IIR and 128 for the FIR. The FIR's measured value matches `group_delay`'s 128.000 exactly; the IIR's 23 samples falls between its 20.8 (1 Hz) and 29.5 (20 Hz) values, which is what a broadband probe should yield. One methodological trap is worth recording: using the full record (including the pure 5 Hz tone) as the correlation reference returns 22 samples for the IIR and **-72** samples for the FIR, because a 5 Hz correlation repeats every 200 samples, making a 128-sample delay indistinguishable from a -72-sample one.

**The IIR startup transient**: started from a zero initial state, the output stays more than 5% away from the warm-started output until sample 23 (23.0 ms). Running the *same* filter with its state pre-loaded by a 2048-sample clean tone pre-record removes the transient entirely, proving it is determined by the initial condition rather than by the filter; its decay rate is set by the outermost pole modulus (0.953 here, which reaches 5% in about 20 ms).

**Filtering performance**: after removing the 5 Hz component by least squares, the input residual RMS is 0.49404; the IIR output drops to 0.09947 (**+13.92 dB** noise reduction) with a fitted 5 Hz amplitude of 1.00661, a gain error of only -0.041 dB against the input's fit. The FIR output reaches 0.08613 (**+15.17 dB**) with a fitted amplitude of 1.00031 and a -0.095 dB gain error. For this specification the FIR suppresses slightly more noise, at the price of six times the delay and 64 times as many coefficients.

**The convolution theorem**: the linear convolution needs 1028 samples, so the frequency-domain path pads to 2048. Direct `np.convolve` and frequency-domain multiplication then agree to $1.08\times10^{-19}$, i.e. floating-point noise — the theorem holds. For the recursive filter the frequency-domain equivalent multiplies by $B/A$ and agrees with `lfilter` to $2.36\times10^{-12}$. Padding to **only** 1024 computes a circular convolution instead, whose error reaches $1.76\times10^{-4}$ over the **first 4 samples** of the output — 52.7% of the peak — because the wrapped tail lands exactly on the head of the record.

**Measured cost of convolution** (the milliseconds depend on the machine, so only the ratio trend from the script's output is quoted): direct convolution is $\mathcal{O}(NM)$, not $\mathcal{O}(N^2)$, and the measurement shows it. With a 65-tap kernel the FFT path is actually *slower* (at $N = 65536$ the direct/FFT ratio is about 0.6-0.7). With a 513-tap kernel the FFT path wins clearly (the same $N = 65536$ gives a ratio of roughly 3-5x). A crossover genuinely exists between short and long kernels, set by comparing $\mathcal{O}(NM)$ with $\mathcal{O}(N\log N)$ — not by the widespread claim that FFT convolution is always faster.

---

# Discussion 討論

濾波器設計的選擇取決於多個因素：目標頻率範圍、允許的相位延遲、計算資源約束，以及即時處理需求。本文把這兩種設計放在同一份規格下比較，得到一個具體的取捨：**IIR 以 5 個係數（4 階）換來 21 ms 的延遲，卻無法保證線性相位；FIR 以 257 個係數與 128 ms 的延遲換來完美的相位線性。** 若應用場景是音訊均衡或通訊解調，21 ms 的延遲與可接受的相位失真都不成問題，IIR 顯然是正確選擇；若場景是 ECG 的 QRS 波群形態量測或音樂取樣重建，128 ms 的延遲（雖然在離線系統中可完全補償）配上完美的相位，則是唯一可接受的方案。

**線性相位的延遲無法迴避，但可以被補償。** $(M-1)/2$ 的延遲是 FIR 的固有性質，但在離線分析中並不構成問題：只要把輸出往回平移同樣的樣本數，或直接用 `filtfilt` 做零相位處理即可。本文實測 `filtfilt` 的代價是等效階數加倍、且需要整段記錄，因此無法串流。

**「FFT 卷積永遠比較快」是錯誤的建議。** 本文的量測顯示，65 抽頭的核使用直接卷積反而更快。這也是為什麼工業實作中 `lfilter`（遞迴）與 `scipy.signal.fftconvolve` 是並存而非替代的關係：前者複雜度是 $\mathcal{O}(NM)$ 卻只需一次遍歷，後者在核很長時才勝出。

**循環卷積的陷阱值得記錄。** 許多初学者在用 FFT 實作卷積時只補零到 $N$，得到看似合理卻在前 $M-1$ 個樣本明顯錯誤的結果。本文實測該誤差為峰值的 52.7%——這種錯誤在圖上很容易被忽略，因為錯誤只發生在記錄開頭。

**窗函數法的截止頻率定義是實務上最常見的誤讀來源。** 本文並列的兩個設計在 20 Hz 處相差 3 dB，並非 FIR 品質較差，而是 `firwin` 以 -6 dB 點定義 $f_c$。若在規格書上寫「截止頻率 20 Hz」而不指定衰減量，IIR 與 FIR 的設計將得到不同的通帶。

Filter design choices depend on the target band, the tolerable phase delay, compute budget and real-time constraints. Putting both designs against one specification makes the trade-off concrete: **the IIR buys 21 ms of delay with eight coefficients but cannot guarantee linear phase; the FIR buys perfect phase linearity with 257 coefficients and 128 ms of delay.** For audio equalisation or communications demodulation, 21 ms and some phase distortion are both acceptable, so the IIR is the right answer; for QRS morphology measurement or sample-accurate music reconstruction, 128 ms — trivially compensated offline — together with perfect phase is the only acceptable answer.

**The delay of linear phase cannot be avoided, but it can be compensated.** The $(M-1)/2$ delay is intrinsic to an FIR, yet in offline analysis it is not a limitation: shift the output back by the same number of samples, or use `filtfilt` for genuinely zero-phase filtering. The measured cost of `filtfilt` is a doubled effective order and the need for the whole record, so it cannot stream.

**"FFT convolution is always faster" is bad advice.** The measurement here shows that a 65-tap kernel is actually faster directly. This is why `lfilter` and `scipy.signal.fftconvolve` coexist in production code rather than replacing each other: the former costs $\mathcal{O}(NM)$ in a single pass, the latter only wins for long kernels.

**The circular-convolution trap deserves recording.** Beginners who zero-pad to $N$ rather than $N + M - 1$ get a plausible-looking result that is badly wrong over the first $M-1$ samples. The measured error here is 52.7% of the peak, and it is easy to miss visually because it hides at the head of the record.

**The cutoff-frequency convention of the window method is the most common practical misreading.** The two designs in this article differ by 3 dB at 20 Hz not because the FIR is worse but because `firwin` defines $f_c$ at -6 dB. Writing "cutoff 20 Hz" in a specification without stating the attenuation point causes IIR and FIR designs to end up with different passbands.

---

# Conclusion 結論

透過推導與實作，讀者能理解卷積在時域與頻域中的等價性，並把「相位」從一句話的定性描述變成可量測的數量。卷積定理說明兩者是同一件事；$H(e^{j\omega})$ 說明 LTI 系統為每個頻率提供的增益與相移；群延遲 $\tau_g = -\mathrm{d}\phi/\mathrm{d}\omega$ 則把相移翻譯成時間。線性相位的充要條件——FIR 係數對稱——連帶給出 $\tau_g = (M-1)/2$ 這個不可迴避的延遲。讀者現在應能：

1. 從 DTFT 定義推導卷積定理，並說明 DFT 版本為何需要補零到 $N + M - 1$。
2. 解釋 $H(e^{j\omega})$ 為何是複數指數訊號的特徵值，以及 $|H|$ 與 $\arg H$ 各自的物理意義。
3. 用 `freqz` 與 `group_delay` 量測濾波器，並由 $\tau_g$ 是否為常數判斷線性相位。
4. 說明 FIR 係數對稱性與 $\tau_g = (M-1)/2$ 的關係，以及因果穩定 IIR 為何無法有精確線性相位。
5. 區分 Butterworth 的 -3 dB 截止頻率定義與窗函數法的 -6 dB 定義。
6. 說明直接卷積為何是 $\mathcal{O}(NM)$ 而非 $\mathcal{O}(N^2)$，並判斷何時該用 FFT 路徑。
7. 說明 `filtfilt` 的零相位代價，以及 IIR 起始瞬態為何只是初始條件的產物。

The derivation and implementation together turn "phase" from a one-line qualitative remark into a measurable quantity. The convolution theorem says the two domains are one operation; $H(e^{j\omega})$ says LTI systems provide a gain and a phase shift per frequency; the group delay $\tau_g = -\mathrm{d}\phi/\mathrm{d}\omega$ translates that phase shift into time. The condition for linear phase — symmetric FIR coefficients — brings with it the unavoidable $\tau_g = (M-1)/2$. Readers should now be able to:

1. Derive the convolution theorem from the DTFT definition and explain why the DFT version needs padding to $N + M - 1$.
2. Explain why $H(e^{j\omega})$ is the eigenvalue of an LTI system acting on complex exponentials, and what $|H|$ and $\arg H$ each mean physically.
3. Measure a filter with `freqz` and `group_delay`, and decide linear phase from whether $\tau_g$ is constant.
4. State the link between FIR coefficient symmetry and $\tau_g = (M-1)/2$, and why a causal stable IIR cannot have exact linear phase.
5. Distinguish the Butterworth -3 dB cutoff convention from the window method's -6 dB convention.
6. Explain why direct convolution is $\mathcal{O}(NM)$ rather than $\mathcal{O}(N^2)$, and when the FFT route is the right choice.
7. Describe the cost of `filtfilt`'s zero-phase property, and why the IIR startup transient is only an initial-condition artefact.

下一篇將引入時頻分析，處理非平穩訊號——也就是本文這種「整段記錄視為靜態」的分析方式開始不足的情況。

The next article introduces time-frequency analysis, for signals where the assumption of stationarity made here — treating one whole record as static — begins to fail.

---

# Appendix 附錄

## 完整程式碼 Full Code

本章的完整可執行腳本為 `scripts/03_convolution_demo.py`，產生圖 `assets/fig03_convolution.png`。腳本依序印出：兩種濾波器的設計結果與 $|H|$ 量測、八個頻點的群延遲、互相關量測的延遲、起始瞬態的建立時間、卷積定理的數值誤差，以及直接與 FFT 卷積的耗時對照。修改 `CUTOFF`、`ORDER`、`FIR_TAPS` 三個參數即可重現整組比較。

The complete executable script for this chapter is `scripts/03_convolution_demo.py`, which produces `assets/fig03_convolution.png`. It prints, in order: the two filter designs with their measured $|H|$, the group delay at eight frequencies, the independently measured delay, the settling time of the IIR transient, the numerical error of the convolution theorem, and the direct-versus-FFT convolution timings. Changing `CUTOFF`, `ORDER` and `FIR_TAPS` reproduces the whole comparison.

> **想看本篇三道練習的完整解答？** 三題都有可執行的程式碼、量測結果表格，以及解釋機制（而非只給數字）的段落：[03_solutions.md 練習解答 →](../../solutions/03_solutions.md)

> **Looking for the worked solutions to this article's three exercises?** Each has runnable code, the measured numbers, and a section on the mechanism rather than just the value: [the solutions →](../../solutions/03_solutions.md)

## 建議練習 Suggested Exercises

1. **驗證線性相位的充要條件**：取一個 FIR 濾波器，把最後一個係數加上 $0.01$ 破壞對稱性，用 `group_delay` 量測其 1–400 Hz 的群延遲。你應該會看到原本平坦的 128 samples 曲線變成帶有漲落，量值可用腳本的印出值比較。接著把係數整體平移（roll）數個樣本，觀察平坦性如何恢復——這說明線性相位取決於係數的**對齊**而非其數值。

   **Verify the condition for linear phase**: take an FIR filter and add $0.01$ to its last coefficient to break symmetry, then measure the group delay from 1 to 400 Hz with `group_delay`. The previously flat 128-sample curve acquires ripple; compare the magnitude against the script's printed spread of $2.0\times10^{-10}$. Then roll the coefficients by a few samples and watch flatness return — linear phase depends on coefficient *alignment*, not on coefficient values.

2. **找出 IIR 與 FIR 的取捨平衡點**：固定截止頻率 20 Hz，不斷增加 FIR 抽頭數（65、129、257、513、1025），每次都用 `freqz` 量測 200 Hz 處的衰減與 `group_delay` 量測延遲，畫出「衰減量」對「延遲」的曲線。你應該會看到衰減隨抽頭數以對數方式改善，而延遲則線性增長——這說明「階數」在 FIR 中是一個必須付費的資源。

   **Locate the IIR/FIR trade-off frontier**: hold the cutoff at 20 Hz and increase the FIR length (65, 129, 257, 513, 1025 taps), measuring the attenuation at 200 Hz with `freqz` and the delay with `group_delay` each time. Plot attenuation against delay: stopband rejection improves logarithmically with length while delay grows linearly, showing that *order* is a resource an FIR must pay for.

3. **親手製造循環卷積的錯誤**：把腳本中的補零長度從 $N + M - 1$ 改成 $N$，比較兩者輸出的前 20 個樣本，並在圖上標出誤差的分布。你會看到誤差恰好集中在前 $M-1$ 個樣本（即尾巴被折回的部分），而其餘部分完全相同。接著把 $N$ 減半（例如用 512 筆資料配 257 抽頭的核），觀察錯誤如何擴散到整段記錄——因為此時尾巴繞回不止一圈。

   **Break circular convolution on purpose**: change the zero-padding length from $N + M - 1$ to $N$ and compare the first 20 output samples, marking where the error lives. It sits exactly in the first $M-1$ samples — the part of the tail that wrapped — while the rest is identical. Then halve the record (512 samples with a 257-tap kernel) and watch the error spread across the whole record, because the tail now wraps more than once.

## 參考文獻 References

- Oppenheim, A. V., Schafer, R. W., & Buck, J. R. *Discrete-Time Signal Processing*. Prentice Hall, 1999. (Chapter 2: discrete-time systems; Chapter 5: the convolution theorem; Chapter 7: linear phase filters)
- Rabiner, L. R. & Gold, B. *Theory and Application of Digital Signal Processing*. Prentice Hall, 1975. (Chapter 6: frequency-domain analysis of FIR filters and linear phase)
- Proakis, J. G. & Manolakis, D. G. *Digital Signal Processing: Principles, Algorithms, and Applications*. Pearson, 2006. (Chapters 5 and 10: filter design, FIR window method, frequency-domain implementation)
- Smith, S. W. *The Scientist and Engineer's Guide to Digital Signal Processing*. Available at https://dspguide.com. (Chapters 6, 9 and 14: convolution, frequency response, group delay)
- SciPy Signal Documentation. https://docs.scipy.org/doc/scipy/reference/signal.html (`butter`, `firwin`, `lfilter`, `filtfilt`, `freqz`, `group_delay`, `fftconvolve`)
