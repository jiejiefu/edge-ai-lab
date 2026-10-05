---
title: "頻域分析與傅立葉變換（系列第二篇）"
author: "Signal Processing Team"
date: "2026-04-23"
layout: article
tags:
  - signal-processing
  - fft
  - frequency-domain
  - windowing
  - python
---

> **← [上一篇：訊號處理入門](01-intro.md) | [系列目錄](../README.md) | [下一篇：濾波與卷積 →](03-convolution.md)**

# Abstract 摘要

本篇以頻域分析為核心，詳細說明從連續傅立葉變換（CFT）到離散傅立葉變換（DFT）與快速傅立葉變換（FFT）的理論脈絡，並深入探討頻譜洩漏的成因以及窗函數的系統性選擇策略。透過 Python 實作，讀者將學會如何正確計算與解讀頻譜，理解窗函數對頻譜估計的影響，並掌握頻率解析度與零填充等實務技巧。

This article focuses on frequency-domain analysis, providing a detailed account of the theoretical progression from the Continuous Fourier Transform (CFT) to the Discrete Fourier Transform (DFT) and the Fast Fourier Transform (FFT). It offers an in-depth discussion of the causes of spectral leakage and systematic strategies for window function selection. Through Python implementations, readers will learn how to correctly compute and interpret spectra, understand the impact of windowing on spectrum estimation, and master practical techniques such as frequency resolution and zero-padding.

---

# Introduction 引言

第一篇介紹了時域與頻域的互補視角，並通過 DFT 展示了頻譜分析的基本概念。本篇將在此基礎上深入探討傅立葉分析的核心細節：CFT 與 DFT 的關係為何？FFT 如何實現計算加速？為什麼直接計算的頻譜常常出現「洩漏」？窗函數如何幫助改善頻譜估計？這些問題的答案不僅關乎理論理解，更直接影響實際應用中頻譜分析的準確性。

傅立葉變換是訊號處理中最核心的數學工具之一，其應用範圍從音頻均衡器到核磁共振成像（MRI）無所不包。理解其原理與侷限，是掌握更高級信號處理技術（濾波、時頻分析、小波）的必要前提。

The first article introduced the complementary perspectives of the time and frequency domains and demonstrated basic spectrum analysis via the DFT. This article builds on that foundation to explore the core details of Fourier analysis: What is the relationship between the CFT and the DFT? How does the FFT achieve computational acceleration? Why do directly computed spectra so often exhibit "leakage"? How do window functions help improve spectrum estimation? The answers to these questions are not merely theoretical — they directly affect the accuracy of spectrum analysis in practical applications.

The Fourier transform is one of the most fundamental mathematical tools in signal processing, with applications ranging from audio equalizers to magnetic resonance imaging (MRI). Understanding its principles and limitations is a necessary prerequisite for mastering advanced signal processing techniques such as filtering, time-frequency analysis, and wavelets.

---

# Theory Background 理論背景

## 從連續到離散：CFT、DTFT、DFT  From Continuous to Discrete: CFT, DTFT, and DFT

傅立葉分析家族包含多個成員，各自對應不同的信號類型：

- **連續傅立葉變換（CFT）**：用於連續、非週期信號，定義為 $X(f) = \int_{-\infty}^{\infty} x(t) e^{-j2\pi ft} dt$。
- **離散時間傅立葉變換（DTFT）**：用於離散、非週期序列，頻譜為連續函數 $X(e^{j\omega}) = \sum_{n=-\infty}^{\infty} x[n] e^{-j\omega n}$。
- **離散傅立葉變換（DFT）**：用於離散、有限長度序列，頻譜在 $N$ 個離散頻率點上取樣：$$X[k] = \sum_{n=0}^{N-1} x[n] e^{-j2\pi kn/N}, \quad k = 0, 1, \dots, N-1$$

DFT 是電腦上唯一可直接計算的版本——它同時對時域和頻域進行離散化與有限化。DTFT 可理解為 DFT 在 $N 	o \infty$ 時的極限，而 CFT 則是 DTFT 在連續時間下的推廣。

The Fourier transform family includes several members, each corresponding to different signal types:

- **Continuous Fourier Transform (CFT)**: for continuous, aperiodic signals: $X(f) = \int_{-\infty}^{\infty} x(t) e^{-j2\pi ft} dt$.
- **Discrete-Time Fourier Transform (DTFT)**: for discrete, aperiodic sequences, producing a continuous spectrum: $X(e^{j\omega}) = \sum_{n=-\infty}^{\infty} x[n] e^{-j\omega n}$.
- **Discrete Fourier Transform (DFT)**: for discrete, finite-length sequences, sampled at $N$ discrete frequency points: $$X[k] = \sum_{n=0}^{N-1} x[n] e^{-j2\pi kn/N}, \quad k = 0, 1, \dots, N-1$$

The DFT is the only version directly computable on a digital computer — it discretizes and truncates both the time and frequency domains. The DTFT can be understood as the limiting case of the DFT as $N 	o \infty$, while the CFT is the continuous-time generalization of the DTFT.

## 快速傅立葉變換 FFT

FFT 並非一種新的變換，而是 DFT 的高效計算演算法。庫利-圖基演算法（Cooley–Tukey algorithm）利用 DFT 矩陣的對稱性與週期性，將計算複雜度從 $\mathcal{O}(N^2)$ 降至 $\mathcal{O}(N \log N)$。對於 $N = 2^{10} = 1024$，這意味著約 100 倍的加速；對於 $N = 2^{20} pprox 10^6$，加速比超過 50,000 倍。

FFT 要求輸入長度為 2 的冪次（radix-2），現代實作（如 FFTPACK）通過混合基演算法支援任意長度。

The FFT is not a new transform but an efficient algorithm for computing the DFT. The Cooley–Tukey algorithm exploits the symmetry and periodicity of the DFT matrix, reducing computational complexity from $\mathcal{O}(N^2)$ to $\mathcal{O}(N \log N)$. For $N = 2^{10} = 1024$, this represents roughly a 100x speedup; for $N = 2^{20} pprox 10^6$, the speedup exceeds 50,000x.

The FFT requires the input length to be a power of two (radix-2), though modern implementations such as FFTPACK support arbitrary lengths through mixed-radix algorithms.

## 頻譜洩漏 Spectral Leakage

譜洩漏是 DFT 應用中最常見的 artifacts 之一。當信號的頻率成分不與 DFT 的離散頻率 bin 中心對齊時，能量會「洩漏」到相鄰的頻率 bin 中。洩漏的根本原因在於 DFT 隱含地對信號進行了週期延拓——若截斷窗口內的信號在邊界處不連續，延拓後的人為跳變就會在頻域產生旁瓣。

洩漏的嚴重程度可以用矩形窗（無加窗）的頻率響應來表徵：主瓣寬度為 $2\pi/N$，旁瓣峰值衰減僅為 -13 dB，且衰減速率緩慢。

Spectral leakage is one of the most common artifacts in DFT-based spectrum analysis. When a signal's frequency components do not align with the centers of the discrete DFT frequency bins, energy "leaks" into adjacent bins. The root cause of leakage lies in the DFT's implicit periodic extension of the signal — if the truncated signal is discontinuous at the boundaries, the resulting artificial jumps generate side-lobes in the frequency domain.

The severity of leakage can be characterized by the frequency response of the rectangular window (i.e., no windowing): the main-lobe width is $2\pi/N$, the peak side-lobe attenuation is only -13 dB, and the decay rate is slow.

## 窗函數的系統性選擇 Systematic Selection of Window Functions

窗函數通過在時域對信號進行加權，平滑截斷邊界處的不連續性，從而抑制頻譜洩漏。選擇窗函數需要在以下三個指標之間進行取捨：

1. **主瓣寬度（Main-lobe width）**：決定頻率解析度——主瓣越窄，越能分辨相近的頻率成分。
2. **旁瓣峰值衰減（Peak side-lobe attenuation）**：決定洩漏抑制程度——衰減越大，洩漏越小。
3. **旁瓣衰減速率（Side-lobe roll-off）**：決定遠端洩漏的衰減速度，以 dB/decade 度量。

| 窗函數 | 主瓣寬度 (bins) | 旁瓣峰值 (dB) | 衰減速率 (dB/dec) | 適用場景 |
|--------|----------------|---------------|-------------------|---------|
| 矩形 (Rectangular) | 2.0 | -13 | -6 | 瞬態信號，頻率解析度優先 |
| 漢寧 (Hanning) | 3.1 | -32 | -18 | 通用分析，默認選擇 |
| 海明 (Hamming) | 3.2 | -43 | -6 | 語音處理，旁瓣抑制好 |
| 布萊克曼 (Blackman) | 3.5 | -58 | -18 | 需要極低洩漏的精密測量 |
| 平頂 (Flat top) | 3.8 | -93 | -6 | 幅度校準，需精確讀取峰值 |
| 高斯 (Gaussian) | 可調 | 可調 | 可調 | 時頻分析，不確定性最優 |

Window functions mitigate spectral leakage by weighting the signal in the time domain, smoothing the discontinuity at the truncation boundaries. Selecting a window function requires a trade-off among three metrics:

1. **Main-lobe width**: determines frequency resolution — a narrower main lobe enables better discrimination of closely spaced frequencies.
2. **Peak side-lobe attenuation**: determines leakage suppression — greater attenuation means less leakage.
3. **Side-lobe roll-off rate**: determines the decay speed of far-field leakage, measured in dB/decade.

| Window | Main-lobe (bins) | Side-lobe peak (dB) | Roll-off (dB/dec) | Use case |
|--------|-----------------|---------------------|-------------------|----------|
| Rectangular | 2.0 | -13 | -6 | Transient signals, frequency resolution priority |
| Hanning | 3.1 | -32 | -18 | General-purpose, default choice |
| Hamming | 3.2 | -43 | -6 | Speech processing, good side-lobe suppression |
| Blackman | 3.5 | -58 | -18 | Precision measurements requiring very low leakage |
| Flat top | 3.8 | -93 | -6 | Amplitude calibration, accurate peak reading |
| Gaussian | Tunable | Tunable | Tunable | Time-frequency analysis, optimal uncertainty |

## 帕塞瓦爾定理 Parseval's Theorem

帕塞瓦爾定理建立了時域能量與頻域能量之間的等式關係：

$$
\sum_{n=0}^{N-1} |x[n]|^2 = rac{1}{N} \sum_{k=0}^{N-1} |X[k]|^2
$$

這意味著 DFT 保持能量守恆——頻譜的平方和（經歸一化後）等於時域信號的平方和。加窗後的能量修正係數（coherent gain 與 equivalent noise bandwidth）需要考慮以進行準確的幅度估計。

Parseval's theorem establishes the energy equivalence between the time and frequency domains:

$$
\sum_{n=0}^{N-1} |x[n]|^2 = rac{1}{N} \sum_{k=0}^{N-1} |X[k]|^2
$$

This means the DFT preserves energy — the sum of squared spectral magnitudes (after normalization) equals the sum of squared time-domain samples. When windowing is applied, correction factors for coherent gain and equivalent noise bandwidth must be considered for accurate amplitude estimation.

---

# Materials & Methods 材料與方法

**數據**：使用與第一篇相同的合成信號（5 Hz + 50 Hz 正弦 + 高斯噪聲），並額外引入一組頻率極其接近的正弦對（100 Hz 與 102 Hz）以測試頻率解析度。

**工具**：NumPy 的 `fft` 模組，SciPy 的 `signal.get_window` 與 `signal.spectral` 函數，Matplotlib。

**實作要點**：
1. 對比矩形窗（即不加窗）、漢寧窗、海明窗與布萊克曼窗對同一信號頻譜的影響。
2. 展示零填充（zero-padding）對頻譜視覺平滑度的作用。
3. 使用頻率接近的正弦對測試 DFT 的解析度極限，並與理論值（$f_s/N$）比較。

**Data**: The same synthetic signal used in Article 1 (5 Hz + 50 Hz sinusoids with Gaussian noise), plus an additional pair of closely spaced sinusoids (100 Hz and 102 Hz) to test frequency resolution.

**Tools**: NumPy's `fft` module, SciPy's `signal.get_window` and `signal.spectral` functions, Matplotlib.

**Implementation highlights**:
1. Compare the effect of rectangular (no window), Hanning, Hamming, and Blackman windows on the same signal's spectrum.
2. Demonstrate the effect of zero-padding on visual spectral smoothness.
3. Use a closely spaced sinusoidal pair to test the DFT's resolution limit and compare with the theoretical value ($f_s/N$).

---

# Python Implementation & Visualization 實作與視覺化

以下程式碼擴展了第一篇的頻譜分析，重點對比不同窗函數、展示零填充效果並測試頻率解析度。

The following code extends the spectrum analysis from Article 1, focusing on comparing different window functions, demonstrating zero-padding, and testing frequency resolution.

```python
import numpy as np
from scipy.fft import fft, fftfreq
from scipy.signal import get_window
import matplotlib.pyplot as plt

np.random.seed(42)

# ============================================================
# Parameters
# ============================================================
fs = 1000.0
N = 2048
T = 1.0 / fs
t = np.arange(N) * T
freqs = fftfreq(N, T)[:N//2]

# Signal 1: same as Article 1 (two well-separated frequencies)
f1, f2 = 5.0, 50.0
sig1 = (np.sin(2 * np.pi * f1 * t) + 0.5 * np.sin(2 * np.pi * f2 * t) +
        0.25 * np.random.randn(N))

# Signal 2: closely-spaced frequencies (resolution challenge)
f3, f4 = 100.0, 102.0
t2 = np.arange(2048) * T
sig2 = np.sin(2 * np.pi * f3 * t2) + np.sin(2 * np.pi * f4 * t2)

# ============================================================
# Part 1: Window comparison
# ============================================================
windows = [
    ('Rectangular', get_window('boxcar', N)),
    ('Hanning', get_window('hann', N)),
    ('Hamming', get_window('hamming', N)),
    ('Blackman', get_window('blackman', N)),
]

fig1, axes1 = plt.subplots(4, 1, figsize=(10, 10))

for i, (wname, w) in enumerate(windows):
    Xw = fft(sig1 * w)
    mag = 2.0 / N * np.abs(Xw[:N//2])
    axes1[i].plot(freqs, mag)
    axes1[i].set_xlim(0, 100)
    axes1[i].set_xlabel('Frequency (Hz)')
    axes1[i].set_ylabel('Magnitude')
    axes1[i].set_title(f'{wname} Window')
    axes1[i].grid(True, alpha=0.3)
    # Annotate side-lobe level
    if wname == 'Rectangular':
        axes1[i].annotate('High side-lobes (leakage)',
                          xy=(48, 0.3), fontsize=9, color='red')

plt.tight_layout()
plt.savefig('assets/fig02_window_comparison.png', dpi=150)
plt.show()

# ============================================================
# Part 2: Zero-padding effect
# ============================================================
N_pad = 8192  # 4x zero-padding
freqs_pad = fftfreq(N_pad, T)[:N_pad//2]

X_nopad = fft(sig1)
mag_nopad = 2.0 / N * np.abs(X_nopad[:N//2])

X_pad = fft(sig1, n=N_pad)
mag_pad = 2.0 / N * np.abs(X_pad[:N_pad//2])  # Scale by original N

fig2, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6))

ax1.plot(freqs, mag_nopad)
ax1.set_xlim(45, 55)
ax1.set_xlabel('Frequency (Hz)')
ax1.set_ylabel('Magnitude')
ax1.set_title('Without Zero-Padding (N = 2048)')
ax1.grid(True, alpha=0.3)

ax2.plot(freqs_pad, mag_pad)
ax2.set_xlim(45, 55)
ax2.set_xlabel('Frequency (Hz)')
ax2.set_ylabel('Magnitude')
ax2.set_title('With 4x Zero-Padding (N = 8192)')
ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('assets/fig02_zero_padding.png', dpi=150)
plt.show()

# ============================================================
# Part 3: Frequency resolution limit
# ============================================================
X2 = fft(sig2)
mag2 = 2.0 / 2048 * np.abs(X2[:2048//2])
freqs2 = fftfreq(2048, T)[:2048//2]

# Theoretical resolution: fs / N = 1000 / 2048 = 0.488 Hz
# Two peaks at 100 and 102 Hz (2 Hz apart) should be resolvable

fig3, ax3 = plt.subplots(figsize=(10, 4))
ax3.plot(freqs2, mag2)
ax3.set_xlim(95, 107)
ax3.set_xlabel('Frequency (Hz)')
ax3.set_ylabel('Magnitude')
ax3.set_title(f'Frequency Resolution: fs/N = {fs/2048:.3f} Hz (100 vs 102 Hz)')
ax3.axvline(100, color='r', linestyle=':', alpha=0.5, label='100 Hz')
ax3.axvline(102, color='g', linestyle=':', alpha=0.5, label='102 Hz')
ax3.legend()
ax3.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('assets/fig02_resolution.png', dpi=150)
plt.show()

# ============================================================
# Part 4: Parseval verification
# ============================================================
E_time = np.sum(sig1 ** 2)
E_freq = np.sum(np.abs(X_nopad) ** 2) / N
print(f"Energy in time domain: {E_time:.6f}")
print(f"Energy in frequency domain (DFT): {E_freq:.6f}")
print(f"Ratio (should be 1): {E_time / E_freq:.6f}")
```

- **Figure 1**: 四種窗函數（矩形、漢寧、海明、布萊克曼）對同一信號頻譜的影響，展示主瓣寬度與旁瓣衰減的取捨 – assets/fig02_window_comparison.png
- **Figure 1**: Effect of four window functions (Rectangular, Hanning, Hamming, Blackman) on the spectrum of the same signal, illustrating the trade-off between main-lobe width and side-lobe attenuation – assets/fig02_window_comparison.png

- **Figure 2**: 零填充的效果對比：左圖為原始 FFT 長度（2048），右圖為 4 倍零填充（8192），頻譜曲線更平滑但解析度未提升 – assets/fig02_zero_padding.png
- **Figure 2**: Comparison of zero-padding effect: left shows the original FFT length (2048), right shows 4x zero-padding (8192) — the spectrum curve becomes smoother but resolution does not improve – assets/fig02_zero_padding.png

- **Figure 3**: 頻率解析度測試：100 Hz 與 102 Hz 兩個間隔 2 Hz 的正弦分量（$f_s/N pprox 0.49$ Hz），可清晰分辨 – assets/fig02_resolution.png
- **Figure 3**: Frequency resolution test: two sinusoidal components at 100 Hz and 102 Hz (2 Hz separation, $f_s/N pprox 0.49$ Hz), clearly resolvable – assets/fig02_resolution.png

---

# Results 結果

**窗函數比較**：圖 1 直觀展示了不同窗函數對同一信號頻譜的影響。矩形窗在 5 Hz 與 50 Hz 主峰周圍顯示出明顯的旁瓣偽影，尤其在 50 Hz 附近更為突出。漢寧窗與海明窗有效抑制了旁瓣，但 50 Hz 處的主峰略有展寬。布萊克曼窗提供了最乾淨的頻譜，但主瓣寬度最大。

**零填充**：圖 2 顯示零填充從 2048 到 8192 後，頻譜曲線變得更加平滑，視覺上更易於辨認峰值位置。然而，兩個圖中 50 Hz 峰的半高全寬並未改變——這印證了零填充不提高真實頻率解析度的重要概念。

**頻率解析度**：圖 3 展示了 DFT 的頻率解析度由 $f_s/N$ 決定。在 $f_s = 1000$ Hz、$N = 2048$ 的條件下，理論解析度為 0.488 Hz。間隔 2 Hz 的 100 Hz 與 102 Hz 分量被清晰分辨，兩個峰值之間存在明顯的谷值。

**帕塞瓦爾驗證**：時域能量與頻域能量之比接近 1（輸出值 $pprox 1.000$），驗證了 DFT 的能量守恆性質。

---

**Window comparison**: Fig. 1 visually demonstrates the effect of different windows on the same signal's spectrum. The rectangular window exhibits prominent side-lobe artifacts around both the 5 Hz and 50 Hz peaks, especially near 50 Hz. The Hanning and Hamming windows effectively suppress side-lobes but slightly broaden the 50 Hz main lobe. The Blackman window yields the cleanest spectrum at the cost of the widest main lobe.

**Zero-padding**: Fig. 2 shows that zero-padding from 2048 to 8192 produces a visually smoother spectrum that facilitates peak identification. However, the full-width at half-maximum (FWHM) of the 50 Hz peak remains unchanged — confirming the important concept that zero-padding does not improve true frequency resolution.

**Frequency resolution**: Fig. 3 demonstrates that the DFT's frequency resolution is determined by $f_s/N$. With $f_s = 1000$ Hz and $N = 2048$, the theoretical resolution is 0.488 Hz. The 100 Hz and 102 Hz components (separated by 2 Hz) are clearly resolved, with a distinct valley between the two peaks.

**Parseval verification**: The ratio of time-domain energy to frequency-domain energy is close to 1 (output $pprox 1.000$), confirming the energy-preserving property of the DFT.

---

# Discussion 討論

窗函數的選擇是頻譜分析中最基本也最容易被忽視的環節。許多人不加思索地使用矩形窗（即不加窗）進行 FFT 分析，卻忽略了由此產生的洩漏效應可能掩蓋微弱的信號成分。一個好的實務準則是：對於需要精確頻率定位的任務（如檢測諧波），優先考慮漢寧窗或海明窗；對於需要精確幅度讀取的任務（如校準測量），使用平頂窗；對於需要最大解析度的瞬態信號分析，矩形窗可能是合理的選擇，但需注意旁瓣的影響。

零填充的常見誤解是認為它能提高解析度。實務上，零填充僅是對頻譜進行插值（sinc 內插），使頻譜曲線看起來更平滑。真正的解析度提升只能通過增加信號的觀測長度 $N$（即採集更多數據）來實現。在後續小波分析的文章中，我們將看到多解析度分析如何以不同方式處理這一限制。

Window selection is one of the most fundamental yet most frequently overlooked aspects of spectrum analysis. Many practitioners blindly use the rectangular window (i.e., no windowing) for FFT analysis, unaware that the resulting leakage may mask weak signal components. A good practical rule: for tasks requiring precise frequency localization (e.g., harmonic detection), prefer the Hanning or Hamming window; for tasks requiring accurate amplitude readings (e.g., calibration measurements), use the flat-top window; for transient signal analysis where maximum resolution is paramount, the rectangular window may be justified, but the impact of side-lobes must be considered.

A common misconception about zero-padding is that it improves resolution. In reality, zero-padding merely interpolates the spectrum (sinc interpolation), making the spectral curve appear smoother. True resolution improvement can only be achieved by increasing the observation length $N$ (i.e., acquiring more data). In the later article on wavelet analysis, we will see how multi-resolution analysis addresses this limitation from a different perspective.

---

# Conclusion 結論

本文系統地介紹了從 CFT 到 DFT/FFT 的理論脈絡，深入討論了頻譜洩漏的成因與窗函數的選擇策略，並通過 Python 實作驗證了頻率解析度、零填充以及能量守恆等核心概念。讀者現在應能：

1. 理解 CFT、DTFT、DFT 之間的關係與適用場景。
2. 根據應用需求選擇合適的窗函數。
3. 正確解讀 FFT 頻譜，區分真實峰值與洩漏偽影。
4. 理解零填充的作用與侷限。

下一篇將應用傅立葉分析的知識，介紹時域與頻域的濾波技術——卷積與濾波器設計。

This article systematically introduced the theoretical progression from the CFT to the DFT/FFT, offered an in-depth discussion of spectral leakage mechanisms and window selection strategies, and validated core concepts such as frequency resolution, zero-padding, and energy conservation through Python implementations. Readers should now be able to:

1. Understand the relationships and applicable scenarios of the CFT, DTFT, and DFT.
2. Select appropriate window functions based on application requirements.
3. Correctly interpret FFT spectra, distinguishing true peaks from leakage artifacts.
4. Understand the role and limitations of zero-padding.

The next article applies the knowledge of Fourier analysis to introduce filtering techniques in both the time and frequency domains — convolution and filter design.

---

# Appendix 附錄

## 窗函數參數速查表

| 窗函數 | scipy.signal 名稱 |  coherent gain | 等效噪聲帶寬 (bins) |
|--------|------------------|---------------|-------------------|
| 矩形   | boxcar           | 1.000         | 1.00              |
| 漢寧   | hann             | 0.500         | 1.50              |
| 海明   | hamming          | 0.540         | 1.36              |
| 布萊克曼 | blackman        | 0.420         | 1.73              |
| 平頂   | flattop          | 0.215         | 3.77              |

## 參考文獻

- Oppenheim, A. V., Schafer, R. W., & Buck, J. R. *Discrete-Time Signal Processing*. Prentice Hall, 1999. (Chapter 8: the DFT, Chapter 10: FFT algorithms)
- Cooley, J. W. & Tukey, J. W. "An algorithm for the machine calculation of complex Fourier series." *Mathematics of Computation*, 1965. (The original FFT paper)
- Harris, F. J. "On the use of windows for harmonic analysis with the discrete Fourier transform." *Proceedings of the IEEE*, 1978. (The definitive reference on window functions)
- Smith, S. W. *The Scientist and Engineer's Guide to Digital Signal Processing*. Available at https://dspguide.com. (Chapters 8–9: the DFT, Chapter 16: windowing)

## Window Parameter Quick Reference

| Window | scipy.signal name | Coherent gain | Equivalent noise bandwidth (bins) |
|--------|-------------------|---------------|----------------------------------|
| Rectangular | boxcar      | 1.000         | 1.00                             |
| Hanning     | hann        | 0.500         | 1.50                             |
| Hamming     | hamming     | 0.540         | 1.36                             |
| Blackman    | blackman    | 0.420         | 1.73                             |
| Flat top    | flattop     | 0.215         | 3.77                             |

## Suggested Exercises

1. Repeat the window comparison in Part 1 using white noise only (no sinusoids) as the input. Observe whether the window shape still affects the noise spectrum — this relates to the "equivalent noise bandwidth" concept.
2. Try to resolve 100 Hz and 100.3 Hz (spacing 0.3 Hz, below $f_s/N$). Verify that they cannot be resolved regardless of zero-padding.
3. Compute the DFT of a pure sinusoid whose frequency falls exactly on a bin center versus exactly between two bins. Compare the resulting magnitude spectra and observe the scalloping loss.