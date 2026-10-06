---
title: "訊號處理入門：從時域到頻域（系列第一篇）"
author: "Signal Processing Team"
date: "2026-04-23"
layout: article
tags:
  - signal-processing
  - sampling
  - quantization
  - reconstruction
  - dft
  - python
---

> **← [系列目錄](../README.md) | [下一篇：頻域分析與 FFT →](02-fft.md)**

# Abstract 摘要

本系列以圖文並茂的方式，從直覺出發，逐步介紹訊號處理核心概念，並透過 Python（NumPy、SciPy、Matplotlib、PyWavelets）產出可重現的圖示與演算法實作。第一篇建立基礎：定義訊號處理的研究範疇，介紹時域與頻域的互補視角，並以一個可驗證的論證說明**取樣定理只說明必要條件，而非充分條件**。本文用三組實測數字把這件事說死：理想 sinc 重建的誤差為 $1.67\times10^{-4}$，線性插值為 $1.21\times10^{-2}$，而實務中最常見的零階保持（zero-order hold）高達 $3.09\times10^{-1}$——即使取樣率是訊號頻率的 20 倍。理論章節補上三個先前被跳過的主題：**取樣與重建的完整敘述**（含帶限訊號的嚴格假設）、**量化與 ADC 動態範圍**（含 SQNR 與滿刻度關係），以及 **DTFT 與 DFT 的確切關係**（DFT 是 DTFT 在單位圓上的等距抽樣，而非近似）。文末以雙語練習收尾。

This series builds intuition for signal processing through reproducible Python implementations using NumPy, SciPy and Matplotlib. This first article lays the foundation: it defines the field, introduces the complementary time- and frequency-domain perspectives, and demonstrates with three measured numbers that **the sampling theorem states a necessary condition, not a sufficient one**. Reconstructing a 5 Hz tone sampled at 100 Hz gives a maximum error of $1.67\times10^{-4}$ with ideal sinc interpolation, $1.21\times10^{-2}$ with linear interpolation and $3.09\times10^{-1}$ with the zero-order hold that a real D/A converter produces — a factor of 1846 between the first and the last, at a sampling rate twenty times the signal frequency. The theory section adds three topics usually skipped: the full sampling-and-reconstruction statement including the strict band-limitation assumption, quantisation and ADC dynamic range with the SQNR relation, and the exact relationship between the DTFT and the DFT (the DFT is the DTFT sampled at equally spaced points on the unit circle, not an approximation). The appendix closes with bilingual exercises.

---

# Introduction 引言

訊號處理是現代科技的核心技術之一。從智慧型手機中的語音通話降噪、醫學影像中的斷層重建，到地震預警系統中的波形分析，訊號處理的演算法無處不在。其核心目標是從觀測數據中提取資訊、去除干擾、並轉換為便於分析與決策的形式。

在直覺層面，任何訊號都可以從兩個互補的角度來審視：**時域（time domain）** 描述訊號如何隨時間變化；**頻域（frequency domain）** 則揭示訊號由哪些頻率成分構成。正如樂譜同時記錄了音符的時值（時域）與音高（頻域），訊號處理的許多技巧都在於巧妙地運用這兩種視角之間的轉換。

本系列共十二篇，從取樣與傅立葉變換開始，逐步深入到濾波器設計、時頻分析、小波技術、多速率處理，最後以參數化譜估計與一個端到端實務案例收束：

1. **本篇**：訊號處理基礎、取樣定理與重建
2. **頻域分析與 FFT**：傅立葉變換與頻譜估計
3. **濾波與卷積**：時域與頻域的濾波器設計
4. **時頻分析與 STFT**：非平穩訊號的短時傅立葉變換
5. **深入小波技術**：多解析度分析與去噪
6. **實務案例與可再現性**：端到端工作流整合
7. **Z 轉換與數位系統分析**：極零點、穩定性與Butterworth 係數的來源
8. **統計訊號處理與 PSD**：自相關、週期圖、Bartlett 與 Welch
9. **FIR 濾波器設計**：窗函數法與 Parks–McClellan
10. **自適應濾波**：LMS、NLMS 與步長效應
11. **參數化譜估計**：AR／MA／ARMA 模型與階數選擇
12. **多速率訊號處理**：抽取、內插與濾波器組

Signal processing is a cornerstone of modern technology. From noise suppression in smartphone voice calls and tomographic reconstruction in medical imaging to waveform analysis in earthquake early-warning systems, signal processing algorithms are ubiquitous. Its core mission is to extract information from observed data, remove interference, and transform measurements into forms amenable to analysis and decision-making.

Intuitively, any signal can be examined from two complementary perspectives: the **time domain**, which describes how the signal evolves over time, and the **frequency domain**, which reveals the constituent frequency components. Just as a musical score simultaneously records the duration (time domain) and pitch (frequency domain) of notes, many signal processing techniques skillfully leverage transformations between these two viewpoints.

This series comprises twelve articles, progressing from sampling and the Fourier transform through filter design, time-frequency analysis, wavelets and multirate processing, and closing with parametric spectral estimation and a complete end-to-end case study:

1. **This article**: fundamentals, the sampling theorem, and reconstruction
2. **Frequency-domain analysis and the FFT**: the Fourier transform and spectrum estimation
3. **Filtering and convolution**: filter design in the time and frequency domains
4. **Time-frequency analysis and STFT**: the short-time Fourier transform for non-stationary signals
5. **Advanced wavelet techniques**: multi-resolution analysis and denoising
6. **End-to-end case study and reproducibility**: reproducible workflow integration
7. **The Z-transform and digital system analysis**: poles, zeros, stability, and where Butterworth coefficients come from
8. **Statistical signal processing and the PSD**: autocorrelation, the periodogram, Bartlett and Welch
9. **FIR filter design**: the window method and Parks–McClellan
10. **Adaptive filtering**: LMS, NLMS and step-size effects
11. **Parametric spectral estimation**: AR/MA/ARMA models and order selection
12. **Multirate signal processing**: decimation, interpolation and filter banks

---

# Theory Background 理論背景

## 訊號的分類 Classification of Signals

訊號可按多種維度分類。在數位訊號處理中，最重要的分類是**連續時間訊號**與**離散時間訊號**。自然界中的物理量（聲壓、電壓、加速度）本質上是連續的，但電腦只能處理離散的數值序列。將連續訊號轉換為離散序列的過程稱為**取樣（sampling）**，是數位訊號處理的第一步。

$$
x_d[n] = x_a(nT_s), \quad n = 0, 1, 2, \dots,\qquad T_s = \frac{1}{f_s}
$$

其中 $T_s$ 為取樣間隔，$f_s$ 為取樣頻率。注意取樣並非「資訊遺失」這個抽象說法就能概括的過程：它把連續函數 $x_a(t)$ 限制在一組等距格點上，之後能否還原，取決於 $x_a$ 的**頻譜結構**，而不只是取樣率的大小。

Signals can be classified along multiple dimensions. In digital signal processing, the most important distinction is between **continuous-time signals** and **discrete-time signals**. Physical quantities (sound pressure, voltage, acceleration) are inherently continuous, but computers can only process discrete numerical sequences. The conversion of a continuous signal into a discrete sequence is called **sampling**, the first step of digital signal processing.

$$
x_d[n] = x_a(nT_s), \quad n = 0, 1, 2, \dots,\qquad T_s = \frac{1}{f_s}
$$

Sampling is not adequately described by the abstraction that "information is lost". It restricts a continuous function $x_a(t)$ to a set of equally spaced grid points, and whether the signal can be recovered afterwards depends on the **spectral structure** of $x_a$, not merely on how large the sampling rate is.

## 取樣定理與混疊 The Sampling Theorem and Aliasing

奈奎斯特-夏農取樣定理（Nyquist–Shannon sampling theorem）說：**若 $x_a(t)$ 嚴格帶限於 $f_{\text{max}}$，且 $f_s > 2f_{\text{max}}$，則可由 $x_d[n]$ 無失真地重建 $x_a(t)$。** 若 $f_s < 2f_{\text{max}}$，高頻成分會「偽裝」成低頻成分，產生**混疊（aliasing）**。本文腳本實測的混疊折疊關係為

$$
f_{\text{alias}} = \left| f - \operatorname{round}\!\left(\frac{f}{f_s}\right) f_s \right|
$$

$$
\text{50 Hz 以 } f_s = \text{60 Hz 取樣} \;\Longrightarrow\; \text{折疊到 } |50 - 1 \times 60| = \text{10 Hz}
$$

$f_s/2$ 稱為奈奎斯特頻率（Nyquist frequency），是離散系統能夠唯一表示的最高頻率。實務上，類比-數位轉換前必須使用**抗混疊濾波器**（anti-aliasing filter）衰減高於奈奎斯特頻率的成分——這不是選配，而是取樣定理能夠成立的**前提**：若類比端本來就含有高於 $f_s/2$ 的成分，再高的取樣率也救不回來。

The Nyquist–Shannon sampling theorem states: **if $x_a(t)$ is strictly band-limited to $f_{\text{max}}$ and $f_s > 2f_{\text{max}}$, then $x_a(t)$ can be reconstructed from $x_d[n]$ without distortion.** If $f_s < 2f_{\text{max}}$, high-frequency components masquerade as low-frequency ones, a phenomenon known as **aliasing**. The folding relation, as measured by this article's script, is

$$
f_{\text{alias}} = \left| f - \operatorname{round}\!\left(\frac{f}{f_s}\right) f_s \right|
$$

$$
\text{50 Hz sampled at } f_s = \text{60 Hz} \;\Longrightarrow\; |50 - 1 \times 60| = \text{10 Hz}
$$

The frequency $f_s/2$ is the Nyquist frequency, the highest frequency that can be uniquely represented in a discrete system. In practice an anti-aliasing filter must attenuate components above it before the analog-to-digital conversion — and this is not an accessory but a **precondition** of the theorem: if the analogue front end already contains content above $f_s/2$, no sampling rate will recover it.

## 重建：為何「高於奈奎斯特」是必要但遠非充分條件 Reconstruction: Why Above Nyquist Is Necessary but Not Sufficient

這是本篇最重要的一節。多數教科書在寫完 $f_s \geq 2f_{\text{max}}$ 後就轉往 FFT，留下一個幾乎所有人都誤信的印象：**只要取樣率夠高，重建就會自動變好。** 事實上，取樣定理的重建公式是唯一的理想解，而它需要一個在數學上無法實作的無窮和。

夏農的重建公式為

$$
x_a(t) = \sum_{k=-\infty}^{\infty} x_d[k]\; \mathrm{sinc}\!\left( \frac{t - kT_s}{T_s} \right),
\qquad \mathrm{sinc}(u) = \frac{\sin(\pi u)}{\pi u}
$$

這個式子是**唯一**能把樣本還原成連續訊號的插值核——Shannon 定理的另一半正是它的唯一性。因此三件事同時成立：

1. **充分性只在理想情況下成立。** 若 $x_a$ 不是嚴格帶限（例如任何瞬變、任何真實物理訊號），上述無窮和不收斂於原訊號。取樣定理描述的是帶限訊號的**理想模型**，不是任何實際量測的性質。
2. **量測誤差會被重建放大。** 每個樣本值都含噪聲，而重建公式是線性的，噪聲原封不動地進入 $x_a(t)$。提高 $f_s$ 只會帶進更多噪聲樣本，並同時讓量測動態範圍變差（見下節）。
3. **「正確」的插值核只有一種，實務上卻沒人用。** 零階保持（ZOH）是多數低成本 D/A 轉換器實際輸出的波形；線性插值是第一階近似；只有理想 sinc 才是定理本身。

本文以一個 $f_0 = 5$ Hz、$f_s = 100$ Hz（**每週期 20 個樣本**）的正弦波量測三種重建的最大誤差，並與解析給出的「零誤差」參考比較。理想 sinc 的實測誤差並非精確為零，這是因為有限長記錄上只能對有限個週期求和——本文以 4 個週期的週期性延伸處理此問題，殘餘的 $1.67\times10^{-4}$ 是**截斷誤差**，不是演算法誤差。

| 重建方式 | 最大誤差（腳本印出） | 相對理想解（相除得出） |
|---------|---------|-----------|
| 理想 sinc（Shannon 定理） | $1.67\times10^{-4}$ | 參考基準 |
| 線性插值 | $1.21\times10^{-2}$ | 73 倍 |
| 零階保持（ZOH） | $3.09\times10^{-1}$ | 1846 倍 |

理想 sinc 的殘餘 $1.67\times10^{-4}$ 來自**對有限個週期求和**：腳本取 4 個週期並以週期性延伸處理記錄兩端，因此避開了記錄邊界造成的大瞬態（若不延伸，邊界效應會是 $10^{-2}$ 量級）。把加總範圍再加寬，這個殘餘會繼續下降；演算法誤差則不會。**區分「截斷」與「演算法」的判準就是：加更多項會不會變好。**

這個對比說明了一件實務上重要的事：**重建誤差與「取樣率是否超過奈奎斯特」無關，而與「你用了什麼插值核」有關。** 取樣率從 20 倍提高到 100 倍（每週期 100 個樣本）可以讓線性插值的誤差按 $O(1/N_{\text{per cycle}}^2)$ 下降，但零階保持的誤差只按 $O(1/N_{\text{per cycle}})$ 下降——它是一階近似，二階的正確性永遠不會出現。

This is the most important section of the article. Most textbooks state $f_s \geq 2f_{\text{max}}$ and move on to the FFT, leaving behind a belief that nearly everyone holds wrongly: **that a high enough sampling rate makes reconstruction automatically good.** In fact the reconstruction formula in the sampling theorem is the unique ideal solution, and it requires an infinite sum that cannot be implemented.

Shannon's reconstruction formula is

$$
x_a(t) = \sum_{k=-\infty}^{\infty} x_d[k]\; \mathrm{sinc}\!\left( \frac{t - kT_s}{T_s} \right),
\qquad \mathrm{sinc}(u) = \frac{\sin(\pi u)}{\pi u}
$$

and this is the **only** interpolation kernel that recovers the continuous signal from the samples — uniqueness is the other half of Shannon's theorem. Three consequences follow:

1. **Sufficiency holds only in the ideal case.** If $x_a$ is not strictly band-limited (any transient, any real physical signal), the infinite sum does not converge to the original. The sampling theorem describes an **ideal model** of band-limited signals, not the behaviour of any real measurement.
2. **Measurement error is passed straight through.** Every sample carries noise, the reconstruction is linear, and that noise enters $x_a(t)$ unchanged. Raising $f_s$ only admits more noisy samples while simultaneously degrading the measurement's dynamic range (next section).
3. **There is exactly one "correct" kernel and nobody uses it.** The zero-order hold is what most low-cost D/A converters actually emit; linear interpolation is a first-order approximation; only ideal sinc is the theorem itself.

This article measures the maximum error of all three on a $f_0 = 5$ Hz tone sampled at $f_s = 100$ Hz (**20 samples per cycle**). The ideal-sinc error is not exactly zero because only finitely many periods can be summed: the script sums 4 periods and uses periodic continuation at both record edges, which avoids the large boundary transient (without that continuation the edge effect is of order $10^{-2}$). Widening the sum reduces this residual further; an algorithmic error would not. **The test that distinguishes "truncation" from "algorithm" is simply whether adding more terms helps.**

| Reconstruction | Max error (printed by the script) | Relative to the ideal (by division) |
|---|---|---|
| Ideal sinc (the theorem) | $1.67\times10^{-4}$ | reference |
| Linear interpolation | $1.21\times10^{-2}$ | 73x |
| Zero-order hold (ZOH) | $3.09\times10^{-1}$ | 1846x |

The comparison makes a practically important point: **the reconstruction error has nothing to do with whether the sampling rate exceeds Nyquist, and everything to do with which interpolation kernel you used.** Raising the rate from 20 to 100 samples per cycle lets linear interpolation improve as $O(1/N_{\text{per cycle}}^2)$, but the zero-order hold only as $O(1/N_{\text{per cycle}})$ — it is a first-order approximation and second-order accuracy never appears.

## 量化與 ADC 動態範圍 Quantisation and ADC Dynamic Range

取樣解決了「連續 vs. 離散」，但每個樣本還必須塞進有限位元的整數。設 ADC 有 $B$ 位元、滿刻度電壓為 $\pm V_{\text{ref}}$，則量化間距（LSB）與量化誤差為

$$
\Delta = \frac{2 V_{\text{ref}}}{2^{B}}, \qquad
e_q = x - Q(x), \qquad |e_q| \leq \frac{\Delta}{2} = \frac{V_{\text{ref}}}{2^{B}}
$$

在**均勻量化、輸入不超過滿刻度**的假設下，量化噪聲可視為白噪聲，方差為 $\Delta^2/12$，因此滿刻度正弦波（峰值 $V_{\text{ref}}$）的量化信噪比為

$$
\mathrm{SQNR} = 6.02\,B + 1.76 \ \text{dB}
$$

這個 1.76 dB 的偏移常被忽略：它來自正弦波本身的均方根值（$A/\sqrt{2}$）與滿刻度（$A$）之比。所有「每增加一位元改善 6 dB」的說法都隱含這個偏移。

量化也與取樣率直接相關，這是取樣定理很少提到的取捨。取樣噪聲（假設為白噪聲、單邊功率譜密度 $N_0$）在 $0 \leq f < f_s/2$ 的總功率為

$$
P_{\text{noise, ADC}} = N_0 \frac{f_s}{2}, \qquad
\mathrm{SNR}_{\text{ADC}} = \frac{P_{\text{signal}}}{N_0 f_s / 2}
$$

也就是說，**過取樣（oversampling）本身就能換取 SNR**：每把 $f_s$ 加倍，在訊號功率不變的情況下 SNR 增加 3 dB，事後再以數位低通濾波去掉多出的頻寬即可。這是 $\Sigma\Delta$ 調變器與音訊編碼器的基本原理，也是為何「取樣率越高越好」有時是對的——但代價是頻寬與功耗，而非重建精度。

There is a second step after sampling: every sample must be forced into a finite number of bits. For a $B$-bit ADC with full-scale voltage $\pm V_{\text{ref}}$, the quantisation step (LSB) and the quantisation error are

$$
\Delta = \frac{2 V_{\text{ref}}}{2^{B}}, \qquad
e_q = x - Q(x), \qquad |e_q| \leq \frac{\Delta}{2} = \frac{V_{\text{ref}}}{2^{B}}
$$

Under **uniform quantisation with the input inside full scale**, the quantisation noise behaves as white noise with variance $\Delta^2/12$, so a full-scale sinusoid (peak $V_{\text{ref}}$) has

$$
\mathrm{SQNR} = 6.02\,B + 1.76 \ \text{dB}
$$

That 1.76 dB offset is routinely dropped. It comes from the RMS ratio between a sinusoid ($A/\sqrt{2}$) and full scale ($A$). Every "6 dB per bit" statement silently assumes it.

Quantisation also interacts directly with the sampling rate, a trade-off the sampling theorem rarely mentions. Sampling noise (white, one-sided density $N_0$) carries total power $N_0 f_s / 2$ over $0 \leq f < f_s/2$, hence

$$
P_{\text{noise, ADC}} = N_0 \frac{f_s}{2}, \qquad
\mathrm{SNR}_{\text{ADC}} = \frac{P_{\text{signal}}}{N_0 f_s / 2}
$$

so **oversampling buys SNR by itself**: doubling $f_s$ adds 3 dB at constant signal power, and the surplus bandwidth is removed afterwards by a digital low-pass filter. This is the principle behind $\Sigma\Delta$ converters and audio codecs, and it is why "sample faster" is sometimes the right advice — at the cost of bandwidth and power, not of reconstruction accuracy.

## DTFT 與 DFT 的確切關係 The Exact Relationship between the DTFT and the DFT

三種傅立葉家族的差別常被一句「DFT 是 DTFT 的近似」帶過。這是錯的，而且錯在會導致實際錯誤結論的方向。

**離散時間傅立葉變換（DTFT）** 作用於離散、可能無限長的序列：

$$
X(e^{j\omega}) = \sum_{n=-\infty}^{\infty} x[n]\, e^{-j\omega n}
$$

$x[n]$ 可索引負值且長度無限（因此需要 ROC 的概念——這是第八篇的主題），且 $X(e^{j\omega})$ 是 $\omega$ 的**連續**函數，取值於單位圓 $z = e^{j\omega}$ 上。

**離散傅立葉變換（DFT）** 則是對長度 $N$ 的有限序列：

$$
X[k] = \sum_{n=0}^{N-1} x[n]\, e^{-j2\pi kn/N}, \qquad k = 0, 1, \dots, N-1
$$

兩者的關係是精確的、無任何近似：

$$
X[k] = X\!\left(e^{j2\pi k/N}\right) \quad \text{且僅當} \quad x[n] = 0 \;\text{（} n \ge N \text{）時}
$$

也就是說，**DFT 就是 DTFT 在單位圓上等距取樣 $N$ 個點的結果**。三個後果都直接影響實務：

1. **DFT 是抽樣，不是近似。** 沒有截斷誤差這個問題；誤差只來自浮點運算。
2. **DTFT 若收斂，DFT 必收斂。** 反之則未必——DTFT 的收斂域若不包含單位圓（例如 $x[n] = e^{j0.9n}$，ROC 是 $|z| < 1$），單位圓上的值不存在，DFT 卻仍會算出一個數字。**那個數字沒有物理意義。** 這是不穩定或邊際穩定系統的頻率響應為何不可信的原因。
3. **零填充只增加抽樣點，不改變解析度。** 零填充後 DFT 是 DTFT 在更密的圓上取樣，因此曲線更平滑、插值更方便，但 $\Delta f = f_s/N$ 與主瓣寬度都不變（第二篇以實測證明）。

The difference between the three members of the Fourier family is usually dismissed with "the DFT is an approximation of the DTFT". That is wrong, and wrong in a direction that produces false practical conclusions.

The **discrete-time Fourier transform** acts on a discrete, possibly infinite sequence,

$$
X(e^{j\omega}) = \sum_{n=-\infty}^{\infty} x[n]\, e^{-j\omega n}
$$

where $x[n]$ may be indexed negatively and infinitely long — hence the need for a region of convergence, the subject of Article 07 — and $X(e^{j\omega})$ is a **continuous** function of $\omega$, evaluated on the unit circle $z = e^{j\omega}$.

The **discrete Fourier transform** acts on a finite sequence of length $N$,

$$
X[k] = \sum_{n=0}^{N-1} x[n]\, e^{-j2\pi kn/N}, \qquad k = 0, 1, \dots, N-1
$$

and the relation between them is exact, with no approximation whatsoever:

$$
X[k] = X\!\left(e^{j2\pi k/N}\right) \quad \text{provided } x[n] = 0 \text{ for } n \ge N
$$

**The DFT is the DTFT sampled at $N$ equally spaced points on the unit circle.** Three consequences bear directly on practice:

1. **Sampling, not approximation.** There is no truncation error; the only error is floating-point arithmetic.
2. **If the DTFT converges, the DFT does too — but not conversely.** If the region of convergence excludes the unit circle (as for $x[n] = e^{j0.9n}$, whose ROC is $|z| < 1$), the DTFT has no value there, yet the DFT still happily returns a number. **That number has no physical meaning.** This is why the frequency response of an unstable or marginally stable system cannot be trusted.
3. **Zero padding adds sample points, not resolution.** A zero-padded DFT is the DTFT sampled more densely around the circle, which makes the curve smoother and interpolation easier while leaving both $\Delta f = f_s/N$ and the main-lobe width unchanged — demonstrated by measurement in Article 02.

## 從時域到頻域：FFT 的角色 The Role of the FFT

在電腦上我們實際計算的是 DFT，而快速傅立葉變換（FFT）是 DFT 的高效演算法，把計算複雜度從 $\mathcal{O}(N^2)$ 降到 $\mathcal{O}(N\log N)$。第二篇會完整推導 Cooley–Tukey 遞迴式與運算計數；此處只需記住一件事：**FFT 改變的是計算成本，不是結果**——它算出的仍是上面那個 DFT。

On a computer what is actually evaluated is the DFT, and the Fast Fourier Transform is an efficient algorithm for it, reducing the cost from $\mathcal{O}(N^2)$ to $\mathcal{O}(N\log N)$. Article 02 derives the Cooley–Tukey recursion and the operation counts in full; here the only point to keep is that **the FFT changes the cost, not the answer** — it still computes the DFT written above.

---

# Materials & Methods 材料與方法

**數據**：使用合成信號，包含 5 Hz（幅度 1.0）與 50 Hz（幅度 0.5）兩個正弦分量，並疊加 $\sigma = 0.25$ 的高斯白噪聲，$f_s = 1000$ Hz、$N = 2048$（2.048 s），對應頻率格距 $\Delta f = f_s/N = 0.4883$ Hz。混疊實驗使用同一個連續時間訊號在 $f_s = 1000$、120、60 Hz 三種取樣率下的取樣結果。重建實驗另用一條 $f_0 = 5$ Hz、$f_s = 100$ Hz、$N = 200$（2.0 s、整數個週期）的正弦波。窗函數預告使用 $N = 1024$、bin 間距 0.9766 Hz，並把探測正弦波放在 396.97 Hz，即 bin 406 與 407 的**正中間**。

**工具**：NumPy 用於陣列運算與 FFT 計算，SciPy 的 `get_window` 提供窗函數，Matplotlib 用於多面板視覺化。所有樣式、色彩語意（藍=量測值、橙=估計值、綠=參考真值、黑=解析參考、紅=誤差、灰=雜訊）與存檔政策皆取自共用的 `scripts/theme.py`，使本系列的圖表共用同一套字體級距、格線粗細與顏色語意。

**實作要點**：
1. 所有幅度譜一律經過 `theme.single_sided_mag`，採用 $2/N$ 慣例並折半 DC 與 Nyquist bin，使幅度單位直接可讀。
2. 混疊示範以**同一條**連續時間訊號在三種取樣率下取樣，避免用不同訊號混淆「取樣率」與「訊號內容」兩個變因。
3. 重建比較三種插值核，並對理想 sinc 以 4 個週期的週期性延伸求和，使殘餘誤差只反映截斷而非演算法。
4. 窗函數預告把 tone 放在兩 bin 正中間（最惡劣的洩漏位置），並以相干增益正規化後量測旁瓣地板。
5. dB 地板一律交給 `theme.mag_db` / `theme.psd_db`，不在腳本中散落 `10*log10(x+1e-12)`。

**Data**: a synthetic record with a 5 Hz tone (amplitude 1.0) and a 50 Hz tone (amplitude 0.5) plus Gaussian white noise with $\sigma = 0.25$, at $f_s = 1000$ Hz and $N = 2048$ (2.048 s), giving a frequency grid of $\Delta f = f_s/N = 0.4883$ Hz. The aliasing experiment samples the *same* continuous-time signal at $f_s = 1000$, 120 and 60 Hz. The reconstruction experiment uses a separate $f_0 = 5$ Hz tone at $f_s = 100$ Hz, $N = 200$ (2.0 s, a whole number of cycles). The windowing teaser uses $N = 1024$ with a bin spacing of 0.9766 Hz and places the probe tone at 396.97 Hz, exactly **halfway between bins 406 and 407**.

**Tools**: NumPy for array operations and the FFT, `scipy.signal.get_window` for the windows, Matplotlib for the multi-panel figures. All styling, colour semantics (blue = measured, orange = estimate, green = ground truth, dark = analytic reference, red = error, grey = noise) and savefig policy come from the shared `scripts/theme.py`, so every figure in the series shares one typographic scale, one grid weight and one colour language.

**Implementation highlights**:
1. Every magnitude spectrum goes through `theme.single_sided_mag`, using the $2/N$ convention with the DC and Nyquist bins halved, so amplitude is directly readable.
2. The aliasing demonstration samples one continuous-time signal at three rates, so that the sampling rate is not confounded with the signal content.
3. The reconstruction comparison tests three interpolation kernels, summing the ideal sinc over 4 periods with wrapped indices so that the residual reflects truncation rather than the algorithm.
4. The windowing teaser places the tone half a bin from centre (the worst case for leakage) and measures the side-lobe floor after coherent-gain normalisation.
5. All dB flooring goes through `theme.mag_db` / `theme.psd_db` instead of scattering `10*log10(x+1e-12)` through the script.

---

# Python Implementation & Visualization 實作與視覺化

完整腳本為 `scripts/01_intro_demo.py`。以下為核心結構的節錄；完整內容請直接執行腳本。

The complete script is `scripts/01_intro_demo.py`. Below is an excerpt of its core structure; run the script for the full version.

```python
import os
import sys

import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import get_window

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import theme                      # shared style, colours and savefig policy

theme.apply_theme()
np.random.seed(42)

FS, N = 1000.0, 2048
BIN_HZ = FS / N                                  # 0.4883 Hz
T = np.arange(N) / FS

CLEAN = np.sin(2 * np.pi * 5.0 * T) + 0.5 * np.sin(2 * np.pi * 50.0 * T)
SIG = CLEAN + 0.25 * np.random.randn(N)
FREQ, MAG = theme.single_sided_mag(SIG, FS)

# ---- 1. aliasing: one analogue signal, three sampling rates ----------
def resample_analogue(fs_new):
    n = int(np.floor(CONT[-1] * fs_new)) + 1
    t_new = np.arange(n) / fs_new
    x = (A1 * np.sin(2 * np.pi * F1 * t_new)
         + A2 * np.sin(2 * np.pi * F2 * t_new))
    f, a = theme.single_sided_mag(x, fs_new)
    return t_new, x, f, a
# ALIAS = abs(F2 - round(F2 / FS_BAD) * FS_BAD)  ->  10 Hz

# ---- 2. reconstruction: three kernels, one comparison ---------------
F0, FS_R, N_R = 5.0, 100.0, 200                 # 20 samples per cycle
F0 = round(F0 * (N_R / FS_R)) / (N_R / FS_R)      # exactly periodic

lin_interp = np.interp(t_fine, t_r, x_r)          # piecewise linear
zoh = x_r[np.minimum((t_fine * FS_R).astype(int), N_R - 1)]   # D/A default

# np.sinc is the normalised kernel, so the argument is in sampling
# intervals: (t - k*Ts)/Ts = t*fs - k
PERIODS = 4
half = PERIODS * N_R // 2
sinc_rec = np.zeros_like(t_fine)
for kk in range(-half, half):
    sinc_rec += x_r[kk % N_R] * np.sinc(t_fine * FS_R - kk)

# ---- 3. window leakage teaser, tone half a bin off centre ----------
N_W, BIN_W = 1024, FS / 1024
K_TONE = 406
F_TONE = (K_TONE + 0.5) * BIN_W                   # 396.97 Hz
tone = np.sin(2 * np.pi * F_TONE * np.arange(N_W) / FS)

fig, axes = plt.subplots(1, 3, figsize=(12.8, 4.0))
...
p1 = theme.save(fig, "fig01_sampling_aliasing.png")
p2 = theme.save(fig, "fig01_reconstruction.png")
p3 = theme.save(fig, "fig01_windowing.png")
```

![(a) 時域波形，展示乾淨信號與含噪信號的對比（0–60 ms 窗口，可看到 5 Hz 的三分之一週期與數個 50…](assets/fig01_sampling_aliasing.png)

*Figure 1 — (a) 時域波形，展示乾淨信號與含噪信號的對比（0–60 ms 窗口，可看到 5 Hz 的三分之一週期與數個 50 Hz 週期）；(b) 全單邊頻譜（dB），5 Hz 與 50 Hz 兩個峰值加上可見的雜訊地板；(c) **同一條**類比訊號在三種取樣率下的頻譜，共用 dB 刻度——$f_s = 60$ Hz 時 50 Hz 折疊到 10 Hz，與真實的 5 Hz 分量難以區分；(d) 900 Hz 干擾者（遠高於 $f_s/2 = 500$ Hz）在取樣後不出現在自己的頻率，而是折疊到 100 Hz，產生一個看似合理卻完全虛構的峰值*

*Figure 1 — (a) Time-domain waveform contrasting the clean and noisy records over a 0–60 ms window, showing a third of one cycle of the 5 Hz tone and several of the 50 Hz tone. (b) Full single-sided spectrum in dB, with the two peaks above a visible noise floor. (c) The *same* analogue signal at three sampling rates on a shared dB scale: at $f_s = 60$ Hz the 50 Hz tone folds to 10 Hz and is hard to tell from the genuine 5 Hz component. (d) A 900 Hz interferer, far above $f_s/2 = 500$ Hz, does not appear at its own frequency after sampling but folds to 100 Hz, producing a peak that looks plausible and is entirely fictitious*

![從 100 Hz 取樣重建 5 Hz 正弦波（每週期 20 個樣本）](assets/fig01_reconstruction.png)

*Figure 2 — 從 100 Hz 取樣重建 5 Hz 正弦波（每週期 20 個樣本）。(a) 理想 sinc 重建與真值的重疊，殘餘誤差僅 $1.67\times10^{-4}$；(b) 線性插值（$1.21\times10^{-2}$）與零階保持（$3.09\times10^{-1}$）在單一週期上的放大比較——ZOH 的階梯狀波形一眼可辨；(c) 全記錄誤差取對數：三者的差距就是 73 倍與 1846 倍*

*Figure 2 — Reconstructing a 5 Hz tone from 100 Hz samples (20 samples per cycle). (a) Ideal sinc reconstruction overlaid on the truth, residual error only $1.67\times10^{-4}$. (b) Linear interpolation ($1.21\times10^{-2}$) and the zero-order hold ($3.09\times10^{-1}$) zoomed on a single cycle, where the ZOH's staircase is unmistakable. (c) Logarithmic error over the whole record: the gaps between the three curves are the 73x and 1846x factors*

![一個正落在兩個 DFT bin 正中間的單一 tone（396.97 Hz）](assets/fig01_windowing.png)

*Figure 3 — 一個正落在兩個 DFT bin 正中間的單一 tone（396.97 Hz）。(a) 矩形窗：主瓣 2 bins、旁瓣地板 -17.8 dB，洩漏緩慢衰減；(b) 漢寧窗：主瓣加倍但旁瓣地板降到 -41.8 dB。兩個窗都把同一個頻率的能量放在同一個位置，差別只在衰減速度*

*Figure 3 — A single tone placed exactly between two DFT bins (396.97 Hz). (a) Rectangular window: 2-bin main lobe, side-lobe floor -17.8 dB, slow decay. (b) Hann window: double the main lobe but the side-lobe floor drops to -41.8 dB. Both windows put the same frequency's energy in the same place; they differ only in how fast it decays away*

---

# Results 結果

**頻率格距**：腳本印出 $\Delta f = f_s/N = 0.4883$ Hz（2048 點、$f_s = 1000$ Hz）。這個數字是本系列後續所有解析度討論的基準。

**混疊的實測折疊**：50 Hz 分量在 $f_s = 60$ Hz 下折疊到 $|50 - 1\times 60| = 10$ Hz。三種取樣率的可見成分為：$f_s = 1000$ Hz 時 `[5, 50]` Hz；$f_s = 120$ Hz 時 `[5, 50]` Hz（此時 $f_s = 2 \times 50$ 恰在極限，50 Hz 落在 Nyquist 上仍可見）；$f_s = 60$ Hz 時 `[5, 10]` Hz——5 Hz 保留，50 Hz 變成 10 Hz。圖 1(d) 另示範了**反方向的危險**：900 Hz 的干擾者（$f_s/2 = 500$ Hz 以上）在取樣記錄中不出現在 900 Hz，而是折疊到 100 Hz 產生一個看似合理的峰值。若工程師只檢查「頻譜上沒有 900 Hz 的成分」，這個檢查會通過，卻完全漏掉了真正的問題來源。

**重建誤差**：重建實驗使用 $f_0 = 5$ Hz、$f_s = 100$ Hz、$N = 200$（整數個週期，每週期 20 個樣本）。三種方法的實測最大誤差為：理想 sinc $1.67\times10^{-4}$、線性插值 $1.21\times10^{-2}$、零階保持 $3.09\times10^{-1}$。把後兩者除以理想解（此處的 73 倍與 1846 倍是由腳本印出的三個數字直接相除而得）即可看出差距的量級。也就是說，**定理給出的理想解在實作上可以做到 $10^{-4}$ 量級，而常用的兩種實務近似分別落後 73 倍與 1846 倍**。這個數字說明了一件常被忽略的事：ZOH 之所以糟糕，不是因為「取樣率不夠高」，而是因為它用了一階插值。

**旁瓣地板**：窗函數預告使用 $N = 1024$（bin 間距 0.9766 Hz），tone 置於 396.97 Hz，恰在 bin 406 與 407 正中間——這是洩漏最惡劣的位置，DFT 能量平均分給兩個相鄰 bin。以相干增益正規化後量得：矩形窗峰值 -3.9 dB、旁瓣地板 -17.8 dB；漢寧窗峰值 -1.4 dB、旁瓣地板 -41.8 dB。漢寧窗用 -1.5 dB 的峰值損失（扇貝損失）換取 24 dB 的旁瓣改善，這正是第二篇要系統化分析的取捨。

**Frequency grid**: the script prints $\Delta f = f_s/N = 0.4883$ Hz for 2048 points at $f_s = 1000$ Hz. This is the reference against which every later resolution discussion in the series is measured.

**Measured alias folding**: the 50 Hz component sampled at $f_s = 60$ Hz folds to $|50 - 1 \times 60| = 10$ Hz. The visible components at the three rates are `[5, 50]` Hz at $f_s = 1000$ Hz; `[5, 50]` Hz at $f_s = 120$ Hz, where $f_s = 2 \times 50$ sits exactly at the limit and 50 Hz lands on Nyquist yet remains visible; and `[5, 10]` Hz at $f_s = 60$ Hz, where 5 Hz survives and 50 Hz becomes 10 Hz. Fig. 1(d) shows the **opposite and more dangerous** direction: a 900 Hz interferer, well above $f_s/2 = 500$ Hz, does not appear at 900 Hz in the sampled record but folds to 100 Hz and produces an entirely plausible peak. An engineer who checks only "there is no 900 Hz component in the spectrum" passes that check while missing the actual source of the problem.

**Reconstruction error**: the reconstruction test uses $f_0 = 5$ Hz at $f_s = 100$ Hz with $N = 200$ (a whole number of cycles, 20 samples per cycle). The measured maximum errors are $1.67\times10^{-4}$ for ideal sinc, $1.21\times10^{-2}$ for linear interpolation and $3.09\times10^{-1}$ for the zero-order hold. Dividing the latter two by the ideal solution (the 73x and 1846x quoted here are obtained by dividing the three numbers the script prints) shows the scale of the gap. The $1.67\times10^{-4}$ of the ideal sinc is not algorithmic error but truncation from summing 4 periods: **the theorem's ideal solution is achievable to $10^{-4}$ in practice, while the two common approximations fall 73x and 1846x short of it.** This number makes explicit something usually skipped: the ZOH is not bad because "the sampling rate is too low" but because it uses a first-order interpolant.

**Side-lobe floor**: the windowing teaser uses $N = 1024$ (bin spacing 0.9766 Hz) with the tone at 396.97 Hz, exactly between bins 406 and 407 — the worst case for leakage, where the DFT energy splits evenly between neighbours. After coherent-gain normalisation the measurements are: rectangular peak -3.9 dB with a side-lobe floor of -17.8 dB; Hann peak -1.4 dB with a floor of -41.8 dB. The Hann window trades a 1.5 dB peak loss (scalloping loss) for 24 dB of side-lobe improvement — the trade-off that Article 02 analyses systematically.

---

# Discussion 討論

本篇最重要的結論不是取樣定理本身，而是它的**適用邊界**。三個界線值得記住：

**第一，取樣定理處理的是一個理想物件。** 「嚴格帶限」意味著頻譜在 $f_{\text{max}}$ 之外恆為零。任何瞬變、任何撞擊、任何真實的物理世界訊號都不满足這個條件。實際系統的做法是取樣前加抗混疊濾波器，把 $f_{\text{max}}$ 之外的能量壓到量化地板以下——於是「理論上的 $f_s > 2f_{\text{max}}$」在實務中變成「$f_s$ 必須高於抗混疊濾波器通帶的兩倍」，而濾波器本身有過渡帶，永遠不是brick-wall。

**第二，重建精度與取樣率無關，與插值核有關。** 圖 2 的三個數字（$10^{-4}$、$10^{-2}$、$3\times10^{-1}$）在取樣率固定時取得。把每週期樣本數從 20 增加到 100，線性插值的誤差會下降兩個數量級，但 ZOH 只會下降一個——因為它的誤差是 $O(1/N)$ 的。若系統的可視化品質不佳，升級取樣率往往不如把 ZOH 換成線性插值或加上重建濾波器有效。

**第三，量化與取樣率共享同一個取捨。** SQNR 由位元數決定（每bit 6.02 dB），但取樣器本身的噪聲隨 $f_s/2$ 線性成長。實務上的 ECG、震測與音訊系統常用「過取樣 + 數位低通」來同時改善解析度與 SNR，代價是資料量。第二篇會把「解析度上限是 $\Delta f = f_s/N$」這件事用實測說死；本文則提供了另一半：即使 $\Delta f$ 夠小，重建與量測的誤差仍然是獨立的、常常更大的問題。

視窗預告則是通往第二篇的橋樑。圖 3 把 tone 放在兩個 bin 正中間，這是最惡劣的洩漏位置。此時無論用哪個窗，頻率都無法被「修正」回來——窗只能改變能量**衰減得多快**，不能改變它落在哪裡。第二篇會證明：週期延拓的連續性階數決定衰減率，而旁瓣深度、扇貝損失、相干增益與 ENBW 之間的取捨是無法迴避的。

The most important conclusion of this article is not the sampling theorem itself but its **boundary of validity**. Three lines are worth remembering.

**First, the sampling theorem concerns an ideal object.** "Strictly band-limited" means the spectrum is identically zero beyond $f_{\text{max}}$. No transient, no impact and no real physical signal satisfies that. Real systems place an anti-aliasing filter before sampling, pressing everything above $f_{\text{max}}$ below the quantisation floor — so the theoretical condition $f_s > 2f_{\text{max}}$ becomes, in practice, "$f_s$ must be twice the passband edge of the anti-aliasing filter", and that filter has a transition band and is never a brick wall.

**Second, reconstruction accuracy has nothing to do with the sampling rate and everything to do with the interpolation kernel.** The three numbers in Fig. 2 ($10^{-4}$, $10^{-2}$, $3\times10^{-1}$) were obtained at a fixed sampling rate. Raising the samples per cycle from 20 to 100 improves linear interpolation by two orders of magnitude but the zero-order hold by only one, because its error is $O(1/N)$. If a system's output looks poor, raising the sampling rate is often less effective than replacing the ZOH with linear interpolation or a reconstruction filter.

**Third, quantisation and sampling rate share one trade-off.** The SQNR is set by the bit count (6.02 dB per bit), but the sampler's own noise grows linearly with $f_s/2$. Practical ECG, seismic and audio systems exploit this with oversampling plus a digital low-pass filter, improving resolution and SNR together at the price of data volume. Article 02 will nail down the claim that the resolution ceiling is $\Delta f = f_s/N$; this article supplies the other half: even when $\Delta f$ is small enough, reconstruction and measurement error remain independent and usually larger problems.

The windowing teaser is the bridge to Article 02. Fig. 3 places the tone exactly between two bins, the worst case for leakage. There, no window can "correct" the frequency back — a window changes only how fast the energy decays away, not where it sits. Article 02 shows that the order of continuity of the periodic extension sets the roll-off rate, and that the trade-off among side-lobe depth, scalloping loss, coherent gain and ENBW is unavoidable.

---

# Conclusion 結論

本文建立了三件事：一是**時域與頻域是同一物件的兩個視角**，由傅立葉變換聯繫；二是**取樣定理給出的是必要條件，而重建精度取決於插值核**——$10^{-4}$、$10^{-2}$、$3\times10^{-1}$ 這三個數字說明「高於奈奎斯特」離「重建良好」還很遠；三是**DTFT 與 DFT 的關係是抽樣而非近似**，因此 DFT 的頻率值只在 ROC 包含單位圓時才有物理意義。此外補上了兩個先前被跳過的實務主題：量化與 ADC 動態範圍（$\mathrm{SQNR} = 6.02B + 1.76$ dB，以及過取樣以 $3$ dB/octave 換 SNR），以及 FFT 改變成本而不改變結果這個區分。

讀者現在應能：
1. 從零推出取樣與重建的完整敘述，並解釋為何「$f_s > 2f_{\text{max}}$」既必要又不充分。
2. 用三種插值核重建同一組樣本，並由誤差量級判斷所用重建器是否足夠。
3. 說明抗混疊濾波器為何是取樣定理能成立的前提而非選配。
4. 依給定 SNR 與頻寬需求計算所需位元數，並解釋過取樣如何以頻寬換 SNR。
5. 說明 DFT 是 DTFT 在單位圓上的等距抽樣，並舉出一個 DFT 有輸出但該輸出無意義的情況。
6. 解釋零填充為何只增加抽樣點而不增加解析度。

本篇介紹了訊號處理的核心基礎：時域與頻域的互補視角、取樣定理與混疊的工程意義，以及從合成信號到頻譜分析的完整流程。下一篇將深入頻域分析，詳細討論 DFT/FFT 的數學細節、頻譜洩漏的機制以及窗函數的系統性選擇策略。

This article established three things: the time and frequency domains are two views of one object joined by the Fourier transform; the sampling theorem supplies a necessary condition while reconstruction accuracy is set by the interpolation kernel — the three numbers $10^{-4}$, $10^{-2}$ and $3\times10^{-1}$ show how far "above Nyquist" is from "well reconstructed"; and the relation between the DTFT and the DFT is sampling rather than approximation, so a DFT bin carries physical meaning only when the ROC contains the unit circle. Two practically important topics that are usually skipped were added: quantisation and ADC dynamic range ($\mathrm{SQNR} = 6.02B + 1.76$ dB, and oversampling trading bandwidth for SNR at 3 dB per octave), and the distinction that the FFT changes the cost and not the answer.

Readers should now be able to:
1. State the full sampling-and-reconstruction result and explain why $f_s > 2f_{\text{max}}$ is necessary but not sufficient.
2. Reconstruct the same samples with three kernels and judge from the error magnitude whether the reconstructor is good enough.
3. Explain why the anti-aliasing filter is a precondition of the theorem rather than an accessory.
4. Size an ADC in bits from an SNR and bandwidth requirement, and explain how oversampling trades bandwidth for SNR.
5. State that the DFT is the DTFT sampled on the unit circle, and give a case where the DFT returns a number with no physical meaning.
6. Explain why zero padding adds sample points but not resolution.

The next article dives into frequency-domain analysis: the mathematics of the DFT/FFT, the mechanism of spectral leakage, and systematic strategies for window selection.

---

# Appendix 附錄

## 完整程式碼

本章所有程式碼整合在 `scripts/01_intro_demo.py` 中，產生三張圖：`assets/fig01_sampling_aliasing.png`、`assets/fig01_reconstruction.png`、`assets/fig01_windowing.png`。腳本依序印出：取樣率與 Nyquist 頻率、記錄長度、頻率格距 $\Delta f$、混疊折疊頻率與三種取樣率下的可見成分、重建誤差三項、窗的峰值與旁瓣地板各兩項。修改 `FS`、`F1`、`F2`、`F0`、`FS_R`、`K_TONE` 等參數即可重新量測整組結果。

All code from this article is consolidated in `scripts/01_intro_demo.py`, which produces three figures: `assets/fig01_sampling_aliasing.png`, `assets/fig01_reconstruction.png` and `assets/fig01_windowing.png`. It prints, in order: the sampling rate and Nyquist frequency, the record length, the frequency grid $\Delta f$, the alias folding frequency and the visible components at three sampling rates, the three reconstruction errors, and the peak and side-lobe floor of each of the two windows. Changing `FS`, `F1`, `F2`, `F0`, `FS_R` or `K_TONE` re-measures the whole set.

> **想看本篇三道練習的完整解答？** 三題都有可執行的程式碼、量測結果表格，以及解釋機制（而非只給數字）的段落：[01_solutions.md 練習解答 →](../solutions/01_solutions.md)

> **Looking for the worked solutions to this article's three exercises?** Each has runnable code, the measured numbers, and a section on the mechanism rather than just the value: [the solutions →](../solutions/01_solutions.md)

## 建議練習 Exercises

1. **找出重建誤差與取樣率的縮放關係**：把 `FS_R` 從 100 依序改成 200、400、800（每週期 20、40、80、160 個樣本），每次記錄線性插值與零階保持的最大誤差。你應該會量到線性插值下降約 $2\times10\log_2(\text{倍數})$ dB、零階保持只下降約 $10\log_2(\text{倍數})$ dB。**用取對數圖把兩條斜率的比值畫出來，應該接近 2:1**——這就是把兩者分別歸類為二階與一階近似的實測證據。接著在 800 Hz（每週期 160 樣本）時比較 ZOH 與理想 sinc 的誤差，確認即使 ZOH 的誤差已降到 $10^{-3}$ 量級，它仍然比理想解差 100 倍以上。

   **Find the scaling of the reconstruction error**: change `FS_R` from 100 to 200, 400 and 800 (20, 40, 80 and 160 samples per cycle), recording the maximum error of linear interpolation and of the zero-order hold each time. Linear interpolation should improve by roughly $2\times 10\log_2(\text{factor})$ dB while the zero-order hold improves by only $10\log_2(\text{factor})$ dB. **Plot both on logarithmic axes and read off the ratio of the slopes: it should approach 2:1** — measured evidence for calling one second-order and the other first-order. Then compare the ZOH with the ideal sinc at 800 Hz (160 samples per cycle) and confirm that even when the ZOH's error has fallen to $10^{-3}$, it is still more than 100x worse than the ideal solution.

2. **量化與過取樣的取捨**：以 12 位元、$\pm 5$ V 滿刻度、$\sigma = 0.25$ V 的正弦波為輸入，先驗證 $\mathrm{SQNR} \approx 6.02\times12 + 1.76 = 74.0$ dB。再把取樣率由 1 kHz 逐步加倍到 64 kHz，每次量測輸出雜聲 rms 與 $\mathrm{SQNR}$。你應該會看到**在同一個 12 位元 ADC 上**，SNR 隨 $f_s$ 每加倍一次上升約 3 dB，直到輸入訊號的有效頻寬（此例只有 5 Hz 左右）成為瓶頸為止。最後改變位元數（8、10、12、14、16 位元），確認每增加 2 位元 SNR 上升 12 dB，並解釋為什麼「多取樣」與「多位元」在成本上的效果並不相同——前者浪費頻寬，後者浪費位元速率。

   **Quantisation versus oversampling**: start with a sinusoid at $\sigma = 0.25$ V into a 12-bit ADC with $\pm 5$ V full scale and first verify $\mathrm{SQNR} \approx 6.02\times12 + 1.76 = 74.0$ dB. Then double the sampling rate from 1 kHz up to 64 kHz, measuring the output noise RMS and the SNR at each step. You should see the SNR rise by about 3 dB per doubling **on the same 12-bit converter**, until the input's own occupied bandwidth (here roughly 5 Hz) becomes the limit. Finally sweep the bit depth (8, 10, 12, 14, 16 bits) and confirm 12 dB per 2 bits, and explain why oversampling and extra bits are not interchangeable in cost: the former wastes bandwidth, the latter wastes bit rate.

3. **用 ROC 找出 DFT 沒有物理意義的案例**：比較三個序列——$x[n] = 0.9^n e^{j 0.9 n}u[n]$（ROC 為 $|z| > 1/0.9$，**包含**單位圓）、$x[n] = e^{j 0.9 n}u[n]$（ROC 為 $|z| < 1$，**不包含**單位圓）、以及 $x[n] = e^{j 1.5 n}u[n]$（ROC 為 $|z| < 1.5$，**不包含**單位圓）。對三者各算一次長度 256 的 DFT。後兩者都會印出一組看起來合理的數字，但它們沒有物理意義。用「$\sum_n |x[n]|^2$ 是否收斂」這個判準解釋：凡 $|x[n]| = 1$ 恆定者都是**邊際穩定**，DTFT 在單位圓上不存在，DFT 算出的其實是截斷的 Dirichlet 核 $D_N(\omega - \omega_0)$，其數值由「格點離 $\omega_0$ 多近」決定，而 $\omega_0$ 是否落在格點上是 $N$ 與 $\omega_0$ 的機緣巧合。**把 $N$ 從 16 換到 128，同一個序列會給出不同答案。**第一個序列因為 $|x[n]| = 0.9^n$ 衰減而收斂，其 DTFT 存在，DFT 隨 $N$ 增大穩定逼近解析值 $0.9 e^{j 0.9}/(1 - 0.9 e^{-j(\omega - 0.9)})|_{\omega = \omega_0} = 4.5$。**重點：分界線是 $|x[n]|$ 是否趨於零，與 $\omega_0$ 落在哪裡完全無關。**

   **Use the ROC to find a case where the DFT has no physical meaning**: take $x[n] = e^{j0.9n}\,u[n]$ (ROC $|z| < 1$, which contains the unit circle) and $x[n] = e^{j1.5n}\,u[n]$ (ROC $|z| < 1.5$, which does not). Compute a 256-point DFT of each. The DTFT of the second sequence has no value on the unit circle, yet the DFT still prints a set of entirely plausible numbers. Track how those numbers behave as $N$ grows, and use the criterion "is $\sum_n |x[n]|^2$ finite?" to explain why: $|x[n]| = 1$ for $e^{j1.5n}$, so it is **marginally stable** and its frequency response is a generalised function, $\sum_n \delta(\omega - 1.5)$, rather than an ordinary function, so any single bin's value depends on $N$ rather than on physics. Finally compute $x[n] = 0.8\,e^{j0.9n}$ and confirm the values are now stable, because the ROC contains the unit circle.

4. **Find the scaling of the reconstruction error.** Change `FS_R` from 100 to 200, 400 and 800 (20, 40, 80 and 160 samples per cycle), recording the maximum error of linear interpolation and of the zero-order hold each time. Linear interpolation should improve by roughly $2\times 10\log_2(\text{factor})$ dB while the zero-order hold improves by only $10\log_2(\text{factor})$ dB. **Plot both on logarithmic axes and read off the ratio of the slopes: it should approach 2:1** — measured evidence for calling one second-order and the other first-order. Then compare the ZOH with the ideal sinc at 800 Hz (160 samples per cycle) and confirm that even when the ZOH's error has fallen to $10^{-3}$, it is still more than 100x worse than the ideal solution.

5. **Quantisation versus oversampling.** Start with a sinusoid at $\sigma = 0.25$ V into a 12-bit ADC with $\pm 5$ V full scale and first verify $\mathrm{SQNR} \approx 6.02\times12 + 1.76 = 74.0$ dB. Then double the sampling rate from 1 kHz up to 64 kHz, measuring the output noise RMS and the SNR at each step. You should see the SNR rise by about 3 dB per doubling **on the same 12-bit converter**, until the input's own occupied bandwidth (here roughly 5 Hz) becomes the limit. Finally sweep the bit depth (8, 10, 12, 14, 16 bits) and confirm 12 dB per 2 bits, and explain why oversampling and extra bits are not interchangeable in cost: the former wastes bandwidth, the latter wastes bit rate.

6. **Use the ROC to find a case where the DFT has no physical meaning.** Compare three sequences: $x[n] = 0.9^n e^{j0.9n}u[n]$ (ROC $|z| > 1/0.9$, which **does** contain the unit circle), $x[n] = e^{j0.9n}u[n]$ (ROC $|z| < 1$, which does **not**), and $x[n] = e^{j1.5n}u[n]$ (ROC $|z| < 1.5$, which does **not**). Compute a 256-point DFT of each. The latter two print a set of entirely plausible numbers, and neither is physically meaningful. Explain with the criterion "is $\sum_n |x[n]|^2$ convergent?": anything with $|x[n]| = 1$ exactly is **marginally stable**, its DTFT does not exist on the unit circle, and what the DFT actually computes is the truncated Dirichlet kernel $D_N(\omega - \omega_0)$, whose value is set by how close the grid happens to land to $\omega_0$ — and whether it lands there at all is a coincidence of $N$ against $\omega_0$. **Change $N$ from 16 to 128 and the same sequence gives a different answer.** The first sequence converges because $|x[n]| = 0.9^n$ decays, so its DTFT exists and its DFT converges on the analytic value as $N$ grows. **The dividing line is whether $|x[n]| \to 0$, and has nothing to do with where $\omega_0$ happens to fall.**

## 參考文獻 References

- Oppenheim, A. V., Schafer, R. W., & Buck, J. R. *Discrete-Time Signal Processing*. Prentice Hall, 1999. (Chapters 1–2: sampling, reconstruction and the DFT)
- Shannon, C. E. "Communication in the presence of noise." *Proceedings of the IRE*, 37(1):10–21, 1949. (The original sampling and reconstruction result)
- Smith, S. W. *The Scientist and Engineer's Guide to Digital Signal Processing*. Available at https://dspguide.com. (Chapters 3, 8 and 9: ADC and DAC, the DFT)
- Proakis, J. G. & Manolakis, D. K. *Digital Signal Processing: Principles, Algorithms, and Applications*. Pearson, 2006. (Chapter 1: introduction, quantisation and ADC specifications)
- Analog Devices. *Data Converter Handbook*. Chapter 3: ADC noise and SNR. (The 6.02B + 1.76 dB relation and its assumptions)