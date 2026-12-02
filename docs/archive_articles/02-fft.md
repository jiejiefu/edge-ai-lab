---
title_en: "Frequency-Domain Analysis and the Fourier Transform (Part 2)"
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

> **← [上一篇：訊號處理入門](01-intro.md) | [系列目錄](../../README.md) | [下一篇：濾波與卷積 →](03-convolution.md)**

> **← [Previous: Introduction to Signal Processing](01-intro.md) | [Series index](../../README.md) | [Next: Filtering and Convolution →](03-convolution.md)**

# Abstract 摘要

本篇以頻域分析為核心，說明從連續傅立葉變換（CFT）到離散傅立葉變換（DFT）的理論脈絡，並**完整推導庫利-圖基（Cooley–Tukey）radix-2 遞迴式**，用運算計數與實測時間兩種方式說明 FFT 為何是 $\mathcal{O}(N\log N)$ 而非 $\mathcal{O}(N^2)$。本文隨後深入探討頻譜洩漏的成因——DFT 隱含的週期延拓——並給出旁瓣衰減率的理論解釋：連續的週期延拓以 $1/f^3$ 衰減（-18 dB/octave），不連續者以 $1/f$ 衰減（-6 dB/octave）。窗函數表格中的每一個數值（主瓣寬度、-3 dB 頻寬、旁瓣峰值、衰減率、扇貝損失、相干增益、等效噪聲帶寬）都由腳本量測印出，而非憑記憶填寫。最後，主題落在兩個最常被誤解的實務問題：零填充只做插值不改變解析度，而解析度的真正上限是 $\Delta f = f_s/N$。

This article develops frequency-domain analysis from the Continuous Fourier Transform to the Discrete Fourier Transform, and **derives the Cooley–Tukey radix-2 recursion in full**, showing in both operation counts and wall-clock measurements why the FFT costs $\mathcal{O}(N\log N)$ rather than $\mathcal{O}(N^2)$. It then explains spectral leakage through the mechanism that actually causes it — the DFT's implicit periodic extension — and derives the side-lobe roll-off from the continuity of that extension: a continuous extension decays as $1/f^3$ (about -18 dB/octave), a discontinuous one as $1/f$ (about -6 dB/octave). Every number in the window tables (main-lobe width, -3 dB bandwidth, peak side-lobe, roll-off, scalloping loss, coherent gain, equivalent noise bandwidth) is measured and printed by the script rather than recalled. The article closes on the two most commonly misunderstood practical questions: zero padding interpolates but never resolves, and the real resolution ceiling is $\Delta f = f_s/N$.

---

# Introduction 引言

第一篇建立了時域與頻域的互補視角，並用 DFT 展示了頻譜分析的基本概念。本篇要回答四個更具體的問題：FFT 究竟為何比直接計算快？洩漏（leakage）在數學上的來源是什麼？窗函數的各項指標之間如何取捨？以及零填充與解析度的關係為何常被誤解？

這些問題不只是考試題。工程實務中，「FFT 結果不對」最常見的三個原因分別是：用了不適合的窗函數、混淆了 $\Delta f$ 與主瓣寬度、以及相信零填充能提高解析度。本文的每一個結論都附上腳本量測到的數值，讀者可以自行重現並檢驗。

The first article established the complementary perspectives of the time and frequency domains and demonstrated basic spectrum analysis with the DFT. This article answers four sharper questions: why is the FFT actually faster than direct evaluation? What is the mathematical origin of leakage? How do the window metrics trade off against one another? And why is the relationship between zero padding and resolution so commonly misunderstood?

These are not exam questions. In practice the three most common reasons for "my FFT is wrong" are: the wrong window for the job, confusing $\Delta f$ with the main-lobe width, and believing that zero padding buys resolution. Every conclusion below is accompanied by a number the script measures, so the reader can reproduce and check it.

---

# Theory Background 理論背景

## 從連續到離散：CFT、DTFT、DFT  From Continuous to Discrete: CFT, DTFT, and DFT

傅立葉分析家族包含多個成員，各自對應不同的信號類型：

- **連續傅立葉變換（CFT）**：用於連續、非週期信號。

$$
X(f) = \int_{-\infty}^{\infty} x(t)\, e^{-j2\pi f t}\, dt
$$

- **離散時間傅立葉變換（DTFT）**：用於離散、非週期序列，頻譜為連續函數。

$$
X(e^{j\omega}) = \sum_{n=-\infty}^{\infty} x[n]\, e^{-j\omega n}
$$

- **離散傅立葉變換（DFT）**：用於離散、有限長度序列，頻譜在 $N$ 個離散頻率點上取樣。

$$
X[k] = \sum_{n=0}^{N-1} x[n]\, e^{-j2\pi kn/N}, \quad k = 0, 1, \dots, N-1
$$

DFT 是電腦上唯一可直接計算的版本——它同時對時域和頻域進行離散化與有限化。DTFT 可理解為 DFT 在 $N \to \infty$ 時的極限，而 CFT 則是 DTFT 在連續時間下的推廣。三者的頻率格點關係為 $\omega = 2\pi k/N$，對應的頻率間隔為

$$
\Delta f = \frac{f_s}{N} \quad (\text{等價地 } \Delta\omega = 2\pi/N)
$$

The Fourier transform family includes several members, each corresponding to a different signal type:

- **Continuous Fourier Transform (CFT)**: for continuous, aperiodic signals, $X(f) = \int_{-\infty}^{\infty} x(t) e^{-j2\pi ft} dt$.
- **Discrete-Time Fourier Transform (DTFT)**: for discrete, aperiodic sequences, producing a continuous spectrum, $X(e^{j\omega}) = \sum_{n=-\infty}^{\infty} x[n] e^{-j\omega n}$.
- **Discrete Fourier Transform (DFT)**: for discrete, finite-length sequences, sampled at $N$ discrete frequency points, $X[k] = \sum_{n=0}^{N-1} x[n] e^{-j2\pi kn/N}$, $k = 0, 1, \dots, N-1$.

The DFT is the only version directly computable on a digital computer — it discretises and truncates both the time and frequency domains. The DTFT is the limiting case of the DFT as $N \to \infty$, and the CFT is the continuous-time generalisation of the DTFT. The frequency grid spacing is $\omega = 2\pi k/N$, i.e. $\Delta f = f_s/N$ (equivalently $\Delta\omega = 2\pi/N$).

## 快速傅立葉變換：Cooley–Tukey 遞迴式的推導  The FFT: Deriving the Cooley–Tukey Recursion

FFT 不是新的變換，而是 DFT 的高效演算法。本節給出完整推導，並說明 $\mathcal{O}(N\log N)$ 的來源。

設 $N = 2M$，記 $W_N = e^{-j2\pi/N}$。把輸入依序號奇偶拆成兩條長度為 $M$ 的子序列 $x_e[m] = x[2m]$、$x_o[m] = x[2m+1]$，並代入 DFT 定義式：

$$
X[k] = \sum_{n=0}^{N-1} x[n] W_N^{nk}
     = \sum_{m=0}^{M-1} x[2m] W_N^{2mk} + \sum_{m=0}^{M-1} x[2m+1] W_N^{(2m+1)k}
$$

利用 $W_N^{2mk} = e^{-j2\pi 2mk/N} = e^{-j2\pi mk/M}$，兩項各自就是 $M$ 點的 DFT：

$$
X[k] = \underbrace{\sum_{m=0}^{M-1} x[2m] e^{-j2\pi mk/M}}_{X_e[k \bmod M]}
     + W_N^{k}\underbrace{\sum_{m=0}^{M-1} x[2m+1] e^{-j2\pi mk/M}}_{X_o[k \bmod M]}
     = X_e[k \bmod M] + e^{-j2\pi k/N} X_o[k \bmod M]
$$

**這就是全部的技巧**：一個 $N$ 點 DFT 被拆成兩個 $M$ 點 DFT，再加上一組純旋轉因子 $e^{-j2\pi k/N}$（稱為 twiddle factor）。若 $X_e$ 與 $X_o$ 已知，產生全部 $N$ 個 $X[k]$ 只需 $N/2$ 個「蝶形（butterfly）」運算，每個蝶形含一次複數乘法與一次複數加減。

令 $T(N)$ 為所需的乘法-加法次數，則遞迴式為

$$
T(N) = 2\,T(N/2) + \frac{N}{2}, \qquad T(1) = 0
$$

逐層展開（記 $N = 2^p$）可得

$$
T(N) = 2^p T(1) + \sum_{i=1}^{p} 2^{i-1}\cdot 2 = \frac{N}{2}\log_2 N
$$

驗算：$T(2)=1$、$T(4)=4$、$T(8)=12$，皆與 $(N/2)\log_2N$ 相符。與直接求和的 $N^2$ 相比，加速比為

$$
\frac{N^2}{(N/2)\log_2 N} = \frac{2N}{\log_2 N}
$$

這個計數是**機器無關**的，因此它是「FFT 為何是 $\mathcal{O}(N\log N)$」最可靠的陳述。腳本同時印出四個 $N$ 的計數與兩個 $N$ 的實測時間：實測加速比高於計數比，因為腳本中的直接求和其實是經過 BLAS 最佳化的矩陣乘法。

當 $N$ 不是 2 的冪時，可用**混合基（mixed-radix）**演算法：把 $N$ 分解為基數 $r_1 r_2 \cdots r_s$，每一級的遞迴式變成 $T(N) = r\,T(N/r) + O(N)$，複雜度仍為 $\mathcal{O}(N\sum_j \log r_j) = \mathcal{O}(N\log N)$。現代函式庫（如 FFTW、FFTPACK）即採此法。

The FFT is not a new transform but an efficient algorithm for computing the DFT. This section derives it in full.

Let $N = 2M$ and write $W_N = e^{-j2\pi/N}$. Split the input into even- and odd-indexed subsequences $x_e[m] = x[2m]$ and $x_o[m] = x[2m+1]$, each of length $M$:

$$
X[k] = \sum_{n=0}^{N-1} x[n] W_N^{nk}
     = \sum_{m=0}^{M-1} x[2m] W_N^{2mk} + \sum_{m=0}^{M-1} x[2m+1] W_N^{(2m+1)k}
     = X_e[k \bmod M] + e^{-j2\pi k/N}\, X_o[k \bmod M]
$$

because $W_N^{2mk} = e^{-j2\pi mk/M}$. **That is the entire trick**: one $N$-point DFT becomes two $M$-point DFTs plus a set of pure rotation factors $e^{-j2\pi k/N}$ (the *twiddle factors*). Once $X_e$ and $X_o$ are known, producing all $N$ values of $X[k]$ costs $N/2$ butterflies, each one complex multiply and one complex add:

$$
T(N) = 2\,T(N/2) + \frac{N}{2}, \qquad T(1) = 0
\quad\Longrightarrow\quad T(N) = \frac{N}{2}\log_2 N
$$

Check: $T(2)=1$, $T(4)=4$, $T(8)=12$, all matching $(N/2)\log_2N$. Against the direct sum's $N^2$, the saving factor is $2N/\log_2 N$. These counts are machine independent, which makes them the reliable statement of the $\mathcal{O}(N\log N)$ claim; the script prints both the counts and measured wall-clock times, the latter showing a *larger* speed-up only because its "direct DFT" is a BLAS matrix product.

For general $N$, **mixed-radix** algorithms factor $N = r_1 r_2 \cdots r_s$ and recurse as $T(N) = r\,T(N/r) + O(N)$, still giving $\mathcal{O}(N\log N)$. Modern libraries (FFTW, FFTPACK) take this route.

## 頻譜洩漏的機制  The Mechanism of Spectral Leakage

洩漏最常見的解釋是「訊號沒有對齊 bin 中心」，這是現象而非原因。真正的成因是：**DFT 隱含地把 $x[0..N-1]$ 當成長度 $N$ 的週期訊號，並週期性延拓**。

若 $x[0] \neq x[N-1]$（真實訊號在截斷邊界幾乎必然如此），延拓後的波形在 $n = N-1 \rightarrow 0$ 處出現一個**跳變（jump）**。時間域的不連續，其傅立葉轉換以 $1/f$ 的速度衰減——這就是「白噪聲」的定義式，也是矩形窗旁瓣只衰減約 -6 dB/octave 的根源。

一般化的規則來自週期延拓在邊界處的**連續性階數**：

| 週期延拓的性質 | 頻譜漸近行為 | 衰減率 |
|-------------|-------------|--------|
| 存在跳變（$w[0] \neq w[N-1]$） | $1/f$ | -6 dB/octave |
| 值連續但一階導數跳變 | $1/f^2$ | -12 dB/octave |
| 一階導連續但二階導跳變（值與斜率皆歸零） | $1/f^3$ | -18 dB/octave |

這解釋了為什麼測量到的衰減率分成兩群：矩形窗、海明窗、平頂窗的**週期延拓不連續**（值不等於窗函數在連續時間下的端點值），量測值分別為 -5.77、-5.77、-5.76 dB/octave，接近理論的 -6；而漢寧窗與布萊克曼窗的週期延拓連續且斜率趨零，量測值為 -18.12 與 -16.83 dB/octave，接近理論的 -18。Bartlett 窗的斜率不連續，量測值 -11.16 dB/octave 對應理論的 -12。

窗函數因此不是「抑制」洩漏，而是**讓延拓曲線在邊界處連續**，用更寬的主瓣換取更快的旁瓣衰減——這是無法迴避的取捨。

The common explanation "the tone is not on a bin centre" describes the symptom, not the cause. The real mechanism: **the DFT implicitly treats $x[0..N-1]$ as one period of a periodic signal and extends it periodically.**

If $x[0] \neq x[N-1]$ — which is essentially always true for a real record — the extended waveform has a **jump** at $n = N-1 \to 0$. A discontinuity in time transforms into a $1/f$ tail in frequency, which is precisely the defining series of white noise and the reason the rectangular window's side lobes decay at only about -6 dB/octave.

The general rule follows from the order of continuity of the periodic extension at the boundary:

| Periodic-extension property | Spectral asymptotics | Roll-off |
|-----------------------------|----------------------|----------|
| Jump present ($w[0] \neq w[N-1]$) | $1/f$ | -6 dB/octave |
| Value continuous but first derivative jumps | $1/f^2$ | -12 dB/octave |
| First derivative continuous but second jumps (value and slope both vanish) | $1/f^3$ | -18 dB/octave |

This is exactly what the measurements show: the rectangular, Hamming and flat-top windows have periodic extensions that are *discontinuous*, and their measured roll-offs are -5.77, -5.77 and -5.76 dB/octave against a theoretical -6; the Hann and Blackman extensions are continuous with vanishing slope, and their measured roll-offs are -18.12 and -16.83 dB/octave against a theoretical -18. Bartlett's slope is discontinuous, and its -11.16 dB/octave matches the theoretical -12.

A window therefore does not "suppress" leakage — it makes the extended curve continuous at the boundary, trading a wider main lobe for a faster side-lobe decay. The trade-off is unavoidable.

## 主瓣寬度與旁瓣峰值  Main-Lobe Width and Peak Side-Lobe

加窗後，每個頻率成分的能量被 $W(\omega) = \sum_n w[n] e^{-j\omega n}$ 這個「窗的頻譜」抹開。$W$ 的形狀決定兩件事：

1. **主瓣（main lobe）**：$|W|$ 在 $\omega = 0$ 附近的中央峰，其**零點到零點寬度（null-to-null width）**就是加窗後的頻率解析度。**注意**：矩形窗的主瓣零點間寬度是 $4\pi/N$ 弧度，等於 **2 個 bin**；常被寫成 $2\pi/N$ 的那個數是「半寬」（中央峰到第一個零點的距離），兩者相差一倍。本文的表格一律採用零點到零點寬度，並以 bins 表示。
2. **旁瓣（side lobes）**：主瓣兩側的波峰決定遠端洩漏的地板深度，以相對主瓣峰值的 dB  表示。

The windowed spectrum of every frequency component is smeared by $W(\omega) = \sum_n w[n] e^{-j\omega n}$. Two features of $|W|$ matter:

1. **Main lobe**: the central peak around $\omega = 0$; its **null-to-null width** is the frequency resolution after windowing. For the rectangular window the null-to-null width is $4\pi/N$ radians, i.e. **2 bins**. The number $2\pi/N$ that circulates in textbooks is the *half*-width (centre to first null) and is smaller by a factor of two. All tables below use the null-to-null width, in bins.
2. **Side lobes**: the ripples flanking the main lobe set the far-field leakage floor, quoted in dB relative to the main-lobe peak.

## 相干增益、等效噪聲帶寬與扇貝損失  Coherent Gain, ENBW, and Scalloping Loss

加窗不是免費的。任何窗都改變了頻譜的幅度刻度與噪聲地板，因此幅度估計必須扣除三個量：

- **相干增益（coherent gain, CG）**：單一正弦波乘上窗後，峰值被縮放的倍數。

$$
CG = \frac{1}{N}\sum_{n=0}^{N-1} w[n]
$$

  漢寧窗的 CG = 0.5，代表讀到的峰值只有真實幅度的一半，**必須除以 CG 才能還原**。

- **等效噪聲帶寬（equivalent noise bandwidth, ENBW）**：窗在噪聲通過時所占的「等效矩形頻寬」，單位為 bins。

$$
\mathrm{ENBW} = N\cdot\frac{\sum_{n} w[n]^2}{\Big(\sum_{n} w[n]\Big)^2} = N\cdot\frac{\overline{w^2}}{\overline{w}^2}
$$

  漢寧窗的 ENBW = 1.5 bins，意味著每個 bin 中的白噪聲功率比矩形窗高 50%；這是「洩漏較小」與「噪聲較大」的同一枚硬幣。

- **扇貝損失（scalloping loss）**：真實頻率落在兩個 bin 之間時，DFT 只能讀到主瓣上的某一點而非峰頂，幅度因而被低估。最壞情況（正弦波恰好在兩 bin 中間）即為扇貝損失：矩形窗為 -3.90 dB，漢寧窗 -1.42 dB，平頂窗僅 -0.01 dB。主瓣越寬，同樣的插值誤差被摊在越寬的波瓣上，因此扇貝損失越小——這正是平頂窗存在的理由。

Windowing is never free. Every window rescales the spectrum and moves the noise floor, so amplitude estimation must account for three quantities:

- **Coherent gain** $CG = \overline{w}$: the factor by which a single sinusoid's peak is scaled. The Hann window's CG = 0.5, so the peak reads half the true amplitude and **must be divided by CG**.
- **Equivalent noise bandwidth** $\mathrm{ENBW} = N\,\overline{w^2}/\overline{w}^2$ bins: the equivalent rectangular bandwidth that noise sees. The Hann window's ENBW = 1.5 bins means 50% more white-noise power per bin than the rectangular window — smaller leakage and more noise are the same coin.
- **Scalloping loss**: when the true frequency falls between two bins, the DFT can only read a point on the lobe rather than its peak, under-reading the amplitude. The worst case (tone exactly between bins) is the scalloping loss: -3.90 dB for rectangular, -1.42 dB for Hann, -0.01 dB for flat-top. A wider main lobe spreads the same interpolation error more thinly, which is precisely why the flat-top window exists.

## 帕塞瓦爾定理 Parseval's Theorem

帕塞瓦爾定理建立了時域能量與頻域能量的等式關係：

$$
\sum_{n=0}^{N-1} |x[n]|^2 = \frac{1}{N}\sum_{k=0}^{N-1} |X[k]|^2
$$

這意味著 DFT 保持能量守恆——頻譜的平方和（經 $1/N$ 歸一化後）等於時域信號的平方和。注意必須使用**完整的雙邊**頻譜；若只計算 `numpy.fft.rfft` 的半邊，比值會變成 2 而非 1（本文腳本即以此作為正確性的自我檢查）。加窗後的能量修正係數（coherent gain 與 equivalent noise bandwidth）需要考慮以進行準確的幅度估計。

Parseval's theorem establishes the energy equivalence between the two domains:

$$
\sum_{n=0}^{N-1} |x[n]|^2 = \frac{1}{N}\sum_{k=0}^{N-1} |X[k]|^2
$$

The DFT preserves energy: the sum of squared spectral magnitudes, normalised by $1/N$, equals the sum of squared time-domain samples. The **full two-sided** spectrum is required — computing only `numpy.fft.rfft` drops half the energy and the ratio comes out as 2 instead of 1, which the script uses as a self-check. When windowing is applied, the coherent gain and equivalent noise bandwidth corrections must be applied for accurate amplitude estimates.

## 頻率解析度的真正上限  The Real Resolution Limit

解析度常被寫成 $\Delta f = f_s/N$，這個式子描述的是**頻率格點的間隔**，而不是「能不能分辨」。真正的判準是**主瓣寬度**：兩個等幅正弦波在主瓣零點恰好相接時仍可勉強分辨，這就是雷利判準（Rayleigh criterion）。對不加窗的記錄，主瓣零點到零點寬度為 2 個 bin，因此雷利判準約為 $\Delta f \approx 2 f_s/N$；加窗後主瓣更寬，判準隨之變差。

圖 3 以三組間隔量實證這一點：間隔 1.5 個 bin（0.7324 Hz）時兩峰合併為一、谷值僅 -1.18 dB；間隔 2.5 個 bin（1.2207 Hz）時谷值 -11.96 dB 勉強可分；間隔 12 個 bin（5.8594 Hz）時谷值達 -51.03 dB、兩峰乾淨分離。

Resolution is often quoted as $\Delta f = f_s/N$, but that describes the **frequency grid spacing**, not the ability to tell two tones apart. The operative quantity is the **main-lobe width**: two equal-amplitude tones remain marginally distinguishable when their main lobes just touch, which is the Rayleigh criterion. For an unwindowed record the null-to-null main lobe spans 2 bins, so the Rayleigh criterion is about $2f_s/N$; windowing widens the main lobe and makes the criterion worse.

Figure 3 demonstrates this with three separations: at 1.5 bins (0.7324 Hz) the two peaks merge into one with a -1.18 dB valley; at 2.5 bins (1.2207 Hz) the valley is -11.96 dB and the pair is marginal; at 12 bins (5.8594 Hz) the valley reaches -51.03 dB and the pair is cleanly separated.

## 窗函數的系統性選擇與實測參數  Systematic Window Selection, with Measured Parameters

窗函數的選擇是在以下四個指標之間取捨：主瓣寬度（解析度）、旁瓣峰值（近端洩漏）、旁瓣衰減率（遠端洩漏）、以及幅度與噪聲的修正量。下表中每個數值都由 `scripts/02_fft_demo.py` 從窗係數實測印出，主瓣與 -3 dB 頻寬以 bins 表示，衰減率為**每八度（dB/octave）**——這是窗函數文獻的慣例，若改用 dB/decade 須再乘 $\log_2 10 \approx 3.322$。

| 窗函數 | 主瓣寬度 (bins) | -3 dB 頻寬 (bins) | 旁瓣峰值 (dB) | 衰減率 (dB/oct) | 扇貝損失 (dB) | 相干增益 | ENBW (bins) |
|--------|----------------|------------------|---------------|------------------|---------------|---------|--------------|
| 矩形 (Rectangular) | 2.00 | 0.885 | -13.26 | -5.77 | -3.90 | 1.0000 | 1.000 |
| 漢寧 (Hann) | 4.00 | 1.439 | -31.48 | -18.12 | -1.42 | 0.5000 | 1.500 |
| 海明 (Hamming) | 4.00 | 1.301 | -42.68 | -5.77 | -1.75 | 0.5400 | 1.363 |
| 布萊克曼 (Blackman) | 6.00 | 1.643 | -58.12 | -16.83 | -1.10 | 0.4200 | 1.727 |
| 平頂 (Flat top) | 10.00 | 3.723 | -93.02 | -5.76 | -0.01 | 0.2156 | 3.770 |
| 巴特利特 (Bartlett) | 4.00 | 1.275 | -26.53 | -11.16 | -1.82 | 0.5000 | 1.333 |

| Window | Main lobe (bins) | -3 dB (bins) | Side-lobe peak (dB) | Roll-off (dB/oct) | Scalloping (dB) | Coherent gain | ENBW (bins) |
|--------|------------------|---------------|---------------------|-------------------|-----------------|---------------|---------------|
| Rectangular | 2.00 | 0.885 | -13.26 | -5.77 | -3.90 | 1.0000 | 1.000 |
| Hann | 4.00 | 1.439 | -31.48 | -18.12 | -1.42 | 0.5000 | 1.500 |
| Hamming | 4.00 | 1.301 | -42.68 | -5.77 | -1.75 | 0.5400 | 1.363 |
| Blackman | 6.00 | 1.643 | -58.12 | -16.83 | -1.10 | 0.4200 | 1.727 |
| Flat top | 10.00 | 3.723 | -93.02 | -5.76 | -0.01 | 0.2156 | 3.770 |
| Bartlett | 4.00 | 1.275 | -26.53 | -11.16 | -1.82 | 0.5000 | 1.333 |

Table conventions: *main lobe* is the null-to-null width; *roll-off* is the fitted envelope slope in dB **per octave**, the window convention (multiply by $\log_2 10 \approx 3.322$ for dB/decade); *scalloping* is the worst-case amplitude loss over all bin offsets with coherent gain divided out.

Window selection trades off four metrics: main-lobe width (resolution), peak side-lobe (near-field leakage), roll-off rate (far-field leakage), and the amplitude/noise corrections. Every number in the tables is measured from the coefficients by `scripts/02_fft_demo.py` and printed, rather than recalled from a table.

---

# Materials & Methods 材料與方法

**數據**：使用與第一篇相同的合成信號（5 Hz 幅度 1.0、50 Hz 幅度 0.5 的正弦，加上 $\sigma = 0.25$ 的高斯白噪聲，$f_s = 1000$ Hz、$N = 2048$）。另使用一組位於兩個 bin 正中間的單位幅度探測正弦波（50.0488 Hz，bin 102/103 之間）量測扇貝損失與零填充行為，以及三組間隔分別為 1.5、2.5、12 個 bin 的等幅正弦對（皆以 100 Hz 為起點）量測解析度極限。

**工具**：NumPy 的 `numpy.fft` 與 `scipy.signal.get_window`，Matplotlib；所有樣式、色彩語意與存檔政策皆取自共用的 `scripts/theme.py`，因此本系列的圖表共用同一套字體級距、格線粗細與顏色語意（藍=量測值、橙=估計值、綠=參考真值、黑=解析參考、紅=誤差、灰=雜訊）。

**實作要點**：
1. 先以**運算計數**（直接 $N^2$ 對 $(N/2)\log_2N$）與**實測時間**雙向驗證 FFT 的複雜度，並確認兩條路徑的結果一致（最大差異 $<10^{-10}$）。
2. 從窗係數直接量測主瓣寬度、-3 dB 頻寬、旁瓣峰值、衰減率、扇貝損失、相干增益與 ENBW，印出完整表格。
3. 窗函數比較圖使用**共用 dB 刻度**並標出雜訊地板，另以無雜訊記錄做局部放大，使旁瓣深度可被直接讀取。
4. 零填充圖以同一筆記錄的 2048 點與 8192 點頻譜並列，量測並標記主瓣零點到零點寬度，證明解析度未變。
5. 以帕塞瓦爾定理驗證能量守恆，並將時域與頻域的能量分布同圖繪出。
6. 解析度圖以 1.5 / 2.5 / 12 個 bin 三種間隔並列，涵蓋「無法分辨」「勉強可分」「乾淨分離」三種狀態。

**Data**: the same synthetic record as Article 1 (a 5 Hz tone of amplitude 1.0, a 50 Hz tone of amplitude 0.5, plus Gaussian white noise with $\sigma = 0.25$, at $f_s = 1000$ Hz, $N = 2048$). A unit-amplitude probe tone placed exactly between two bins (50.0488 Hz, between bins 102 and 103) measures scalloping loss and the zero-padding behaviour; three equal-amplitude tone pairs starting at 100 Hz, separated by 1.5, 2.5 and 12 bins, measure the resolution limit.

**Tools**: NumPy (`numpy.fft`) and `scipy.signal.get_window`, plus Matplotlib. All styling, colour semantics and savefig policy come from the shared `scripts/theme.py`, so every figure in the series shares one typographic scale, one grid weight and one colour language (blue = measured, orange = estimate, green = ground truth, dark = analytic reference, red = error, grey = noise).

**Implementation highlights**:
1. Verify the FFT's complexity from **both** operation counts ($N^2$ versus $(N/2)\log_2N$) and wall-clock timing, and confirm the two routes agree numerically (max difference $<10^{-10}$).
2. Measure main-lobe width, -3 dB bandwidth, peak side-lobe, roll-off, scalloping loss, coherent gain and ENBW directly from the window coefficients and print the full table.
3. Draw the window comparison on a **shared dB scale** with the noise floor marked, and add a noise-free zoom so side-lobe depths can actually be read.
4. Put the 2048-point and 8192-point spectra of the *same* record side by side, measure and mark the null-to-null main-lobe width on both, and show that resolution does not change.
5. Verify energy conservation with Parseval and draw the time-domain and frequency-domain energy distributions together.
6. Show three separations (1.5 / 2.5 / 12 bins) covering unresolved, marginal and cleanly resolved.

---

# Python Implementation & Visualization 實作與視覺化

完整腳本為 `scripts/02_fft_demo.py`。以下為其核心結構的節錄；完整內容請直接執行腳本。

The complete script is `scripts/02_fft_demo.py`. Below is an excerpt of its core structure; run the script for the full version.

```python
import os
import sys
import time

import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import get_window

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import theme                      # shared style, colours and savefig policy

theme.apply_theme()
np.random.seed(42)

FS, N = 1000.0, 2048
BIN_HZ = FS / N                                  # the DFT grid spacing
T = np.arange(N) / FS

CLEAN = np.sin(2 * np.pi * 5.0 * T) + 0.5 * np.sin(2 * np.pi * 50.0 * T)
SIG = CLEAN + 0.25 * np.random.randn(N)

# ---- 1. FFT vs the direct O(N^2) sum -------------------------------
def naive_dft(x):                               # the textbook definition
    n = x.size
    k = np.arange(n)
    return np.exp(-2j * np.pi * np.outer(k, k) / n) @ x

# operation counts are machine independent; wall-clock is not
#   direct N^2  vs  Cooley-Tukey radix-2  (N/2) log2 N

# ---- 2. window figures of merit, measured from the coefficients ---
def window_metrics(name, n=N):
    w = get_window(name, n)
    mag = np.abs(np.fft.rfft(w, 32768))          # finely evaluated window DFT
    mag /= mag.max()
    db = theme.mag_db(mag)
    peak = int(np.argmax(mag))
    # -3 dB bandwidth, first null, peak side lobe, roll-off, CG, ENBW
    ...
    return dict(coherent_gain=float(w.mean()),
                enbw=float(n * np.sum(w**2) / np.sum(w)**2),
                main_lobe_bins=2.0 * null_bins,
                sidelobe_db=peak_sl,
                rolloff_db_oct=slope,
                ...)

# ---- 3. zero padding: same record, denser grid --------------------
N_PAD = 4 * N
PAD_TONE = np.concatenate([TONE, np.zeros(N_PAD - N)])
f_pad, a_pad = theme.single_sided_mag(PAD_TONE, FS)
a_pad *= N_PAD / N            # undo the length-dependent normalisation
# null-to-null width is identical: 0.9766 Hz on both grids

# ---- 4. resolution: 1.5, 2.5 and 12 bins apart --------------------
for sep_bins in (1.5, 2.5, 12.0):
    sep_hz = sep_bins * BIN_HZ
    ...

# ---- 5. Parseval --------------------------------------------------
X = np.fft.fft(SIG)           # full two-sided spectrum, or the ratio is 2
E_TIME = np.sum(SIG ** 2)
E_FREQ = np.sum(np.abs(X) ** 2) / N

fig = plt.figure(figsize=(14.2, 5.4))
gs = fig.add_gridspec(2, 3)
ax = fig.add_subplot(gs[:, 0])
...
p = theme.save(fig, "fig02_window_comparison.png")
print(f"Saved: {p}")
```

![四種窗函數在同一 dB 刻度下的比較](assets/fig02_window_comparison.png)

*Figure 1 — 四種窗函數在**同一 dB 刻度**下的比較。(a) 含噪記錄，300 Hz 以上的中位數雜訊地板為 -40.4 dB 並以虛線標出，四種窗都能找到兩個成分，但深窗的旁瓣低於地板；(b) 去除雜訊後放大 50 Hz 附近，主瓣寬度與旁瓣深度的取捨一目了然；(c) 相干增益與 ENBW 兩個修正量*

*Figure 1 — Four windows on **one shared dB scale**. (a) On the noisy record the median noise floor above 300 Hz is -40.4 dB, marked with a dashed line: all four windows find both tones, but the deep windows' side lobes fall below the floor. (b) Noise-free zoom on 50 Hz, where the main-lobe-width versus side-lobe-depth trade-off is directly readable. (c) The two correction constants, coherent gain and ENBW*

![零填充的效果](assets/fig02_zero_padding.png)

*Figure 2 — 零填充的效果。(a) $N = 2048$ 的 DFT，最大 bin 只讀到 0.638（-3.90 dB），因為格點落在主瓣兩側而非峰頂；(b) 同一筆記錄零填充至 $N = 8192$，主瓣形狀完整浮現、真值峰 1.000 可讀，但兩圖標記的主瓣寬度同為 0.977 Hz；(c)(d) 帕塞瓦爾定理：時域與頻域的能量分布總和皆為 1.0000*

*Figure 2 — The effect of zero padding. (a) The $N = 2048$ DFT's largest bin reads only 0.638 (-3.90 dB) because the grid lands on the flanks of the lobe rather than its peak. (b) The *same* record zero-padded to $N = 8192$: the lobe's shape emerges and its true peak 1.000 becomes readable, yet the main-lobe width marked on both panels is the same 0.977 Hz. (c)(d) Parseval: the time-domain and frequency-domain energy distributions each sum to 1.0000*

![頻率解析度極限](assets/fig02_resolution.png)

*Figure 3 — 頻率解析度極限。兩個等幅正弦波間隔 1.5 個 bin（0.7324 Hz）時合併為單峰、谷值僅 -1.18 dB；間隔 2.5 個 bin（1.2207 Hz）時谷值 -11.96 dB 勉強可分；間隔 12 個 bin（5.8594 Hz）時谷值 -51.03 dB 乾淨分離*

*Figure 3 — The resolution limit. Two equal tones 1.5 bins (0.7324 Hz) apart merge into a single peak with a -1.18 dB valley; 2.5 bins (1.2207 Hz) apart gives a -11.96 dB valley and is only marginally resolved; 12 bins (5.8594 Hz) apart gives a -51.03 dB valley and a clean split*

---

# Results 結果

**FFT 複雜度**：機器無關的運算計數顯示，直接求和需要 $N^2$ 次複數乘法，而 radix-2 的 Cooley–Tukey 只需 $(N/2)\log_2N$ 次。$N = 1024$ 時為 1,048,576 對 5,120（省下 204.8 倍），$N = 4096$ 時省 682.7 倍，$N = 16384$ 時省 2,340.6 倍，$N = 2^{20}$ 時省 104,857.6 倍。實測時間同向增長（毫秒數依機器而異，此處只引用量級）：$N = 1024$ 時的加速比已達數千倍，$N = 4096$ 時達數萬倍。需要注意腳本中的「直接 DFT」其實是經過 BLAS 最佳化的矩陣乘法，因此實測加速比會**大於**運算計數比——可依賴的論據是上表的計數。兩條路徑的結果最大差異為 $7.8\times10^{-12}$（$N=1024$）與 $7.3\times10^{-11}$（$N=4096$），確認 FFT 只是把同一個變換算得更快，而非近似。

**窗函數參數**：表格中的六個數值全部實測而得。矩形窗主瓣 2.00 bins、旁瓣 -13.26 dB、衰減 -5.77 dB/octave，符合其週期延拓不連續的理論值 -6；漢寧窗主瓣加倍為 4.00 bins、旁瓣 -31.48 dB、衰減 -18.12 dB/octave，貼近理論的 -18；布萊克曼以 6.00 bins 的主瓣換來 -58.12 dB 的旁瓣；平頂窗主瓣 10.00 bins、扇貝損失僅 -0.01 dB，幅度讀取最準，代價是解析度最差。相干增益依序為 1.0000、0.5000、0.5400、0.4200、0.2156，ENBW 依序為 1.000、1.500、1.363、1.727、3.770 bins。

**雜訊地板與旁瓣**：含噪記錄在 300 Hz 以上的中位數雜訊地板為 -40.4 dB。這個數字說明了圖 1(a) 的真實限制：在這個記錄上，布萊克曼窗 -58 dB 的旁瓣與平頂窗 -93 dB 的旁瓣**都低於雜訊地板**，因此在真實頻譜圖上看不到它們的優勢；它們的價值只在於地板更低或動態範圍更大的資料中才會顯現。圖 1(b) 移除雜訊後，矩形窗 -13 dB 與布萊克曼 -58 dB 的旁瓣差距（約 45 dB）才第一次被清楚呈現。

**扇貝損失**：位於 50.0488 Hz（bin 102 與 103 正中間）的單位幅度正弦波，DFT 最大 bin 只讀到 0.6381，即 -3.902 dB，與腳本同時印出的理論值 -3.922 dB 僅差 0.02 dB。

**零填充**：$N = 2048$ 到 $N = 8192$ 後，格距由 0.488281 Hz 縮至 0.122070 Hz，每個主瓣的樣本數由 2 個增為 8 個。同一筆記錄的主瓣零點到零點寬度在 32768 點的細網格上量得 0.9766 Hz，與由矩形窗自身變換推得的 $2 \times \Delta f = 0.9766$ Hz **完全一致（差 0.0 mHz）**。零填充後真值峰讀為 1.0000（0.00 dB），扇貝損失被消除；但把填充後的曲線插值回原本 2048 個格點，與未填充的 DFT 最大差異僅 $3.6\times10^{-17}$，證明兩者是同一個函數的不同取樣。

**帕塞瓦爾定理**：$\sum_n |x[n]|^2 = 1407.9285$，$(1/N)\sum_k |X[k]|^2 = 1407.9285$，比值為 1.0000000000。兩域的正規化能量分布各自求和為 1.0000000000，0–500 Hz 以外的能量佔 49.95%，恰為正頻半軸的鏡像。

**頻率解析度**：$\Delta f = 0.4883$ Hz、不加窗時主瓣為 2 bins。間隔 1.5 bins（0.7324 Hz）時只有 1 個高於半高的峰、谷值 -1.18 dB，兩個成分完全合併；間隔 2.5 bins（1.2207 Hz）時有 2 個峰、谷值 -11.96 dB，勉強可分；間隔 12 bins（5.8594 Hz）時谷值達 -51.03 dB，乾淨分離。這正是雷利判準的實證：只有當間隔超過主瓣寬度，兩個成分才會真正分開。

**FFT complexity**: the machine-independent operation counts show the direct sum needs $N^2$ complex multiplications while radix-2 Cooley-Tukey needs $(N/2)\log_2N$: 1,048,576 versus 5,120 at $N = 1024$ (a 204.8x saving), 682.7x at 4096, 2,340.6x at 16,384 and 104,857.6x at $N = 2^{20}$. Measured wall-clock grows the same way (the milliseconds depend on the machine, so only the order of magnitude is quoted): the speed-up is already in the thousands at $N = 1024$ and in the tens of thousands at $N = 4096$. Note that the script's "direct DFT" is a BLAS matrix product, so its measured speed-up is *larger* than the operation-count ratio — the counts above are the claim to rely on. The two routes agree numerically to $7.8\times10^{-12}$ and $7.3\times10^{-11}$, confirming the FFT computes the same transform faster rather than approximating it.

**Window parameters**: all six numbers are measured. The rectangular window has a 2.00-bin main lobe, a -13.26 dB side lobe and a -5.77 dB/octave roll-off, matching the -6 predicted by its discontinuous periodic extension; the Hann window doubles the main lobe to 4.00 bins and reaches -31.48 dB at -18.12 dB/octave, close to the theoretical -18; Blackman trades a 6.00-bin main lobe for a -58.12 dB side lobe; flat-top spends a 10.00-bin main lobe to reach a -0.01 dB scalloping loss, the most accurate amplitude reading at the worst resolution. Coherent gains are 1.0000, 0.5000, 0.5400, 0.4200 and 0.2156; ENBW values are 1.000, 1.500, 1.363, 1.727 and 3.770 bins.

**Noise floor versus side lobes**: the median noise floor of the noisy record above 300 Hz is -40.4 dB. This number explains the practical limit visible in Fig. 1(a): on this record Blackman's -58 dB side lobes and flat-top's -93 dB side lobes both sit **below** the noise floor, so their advantage is invisible in the real spectrum — it only shows up on data with a lower floor or a larger dynamic range. Fig. 1(b), with the noise removed, is where the ~45 dB gap between the rectangular window's -13 dB and Blackman's -58 dB side lobes finally becomes visible.

**Scalloping loss**: a unit-amplitude tone at 50.0488 Hz (exactly between bins 102 and 103) is read as 0.6381 by the DFT's largest bin, i.e. -3.902 dB, within 0.02 dB of the theoretical -3.922 dB printed alongside it.

**Zero padding**: padding from $N = 2048$ to $N = 8192$ shrinks the grid spacing from 0.488281 Hz to 0.122070 Hz and raises the sample count per main lobe from 2 to 8. The null-to-null main-lobe width of that same record, measured on a 32768-point evaluation, is 0.9766 Hz — **identical** (0.0 mHz apart) to the 0.9766 Hz obtained from the rectangular window's own transform as $2\Delta f$. After padding, the true lobe peak reads 1.0000 (0.00 dB), so the scalloping loss is removed; yet interpolating the padded curve back onto the original 2048 grid differs from the unpadded DFT by at most $3.6\times10^{-17}$, proving the two are the same function sampled differently.

**Parseval**: $\sum_n|x[n]|^2 = 1407.9285$ and $(1/N)\sum_k|X[k]|^2 = 1407.9285$, ratio 1.0000000000. Both normalised energy distributions sum to 1.0000000000, and 49.95% of the energy lies outside 0–500 Hz, exactly the mirror of the positive half.

**Frequency resolution**: with $\Delta f = 0.4883$ Hz and an unwindowed 2-bin main lobe, a separation of 1.5 bins (0.7324 Hz) yields a single peak above half maximum with a -1.18 dB valley — the two tones have merged; 2.5 bins (1.2207 Hz) yields two peaks with a -11.96 dB valley, marginally resolved; 12 bins (5.8594 Hz) yields a -51.03 dB valley, cleanly split. This is the Rayleigh criterion demonstrated directly: two components only separate once their separation exceeds the main-lobe width.

---

# Discussion 討論

窗函數的選擇是頻譜分析中最基本也最容易被忽視的環節。許多人不加思索地使用矩形窗（即不加窗），卻忽略了由此產生的洩漏可能掩蓋微弱的信號成分——圖 1(a) 的 -40.4 dB 地板說明，只要微弱成分低於此，矩形窗 -13 dB 的旁瓣就足以把它完全蓋住。一個好的實務準則是：對於需要精確頻率定位的任務（如檢測諧波），優先考慮漢寧窗或海明窗；對於需要精確幅度讀取的任務（如校準測量），使用平頂窗並以 $\Delta f$ 的代價換取 0.01 dB 的扇貝損失；對於需要最大解析度的瞬態信號分析，矩形窗可能是合理的選擇，但必須同時評估其旁瓣深度。

值得注意的是，**旁瓣衰減率無法獨自最佳化**。海明窗的旁瓣峰值 -42.68 dB 優於漢寧窗的 -31.48 dB，但衰減率同樣是 -5.77 dB/octave，遠端洩漏反而更差。若同時關心近端與遠端洩漏，漢寧窗（-31.48 dB 起步、-18.12 dB/octave 衰減）比海明窗更合適；這是只看單一指標做選擇時最容易犯的錯。

零填充的常見誤解是認為它能提高解析度。圖 2 用同一筆記錄的兩個網格並置，把這件事說死：主瓣寬度 0.9766 Hz 在兩圖完全相同，填充後只是讓曲線更平滑、讓真值峰可讀。在後續小波分析的文章中，我們會看到多解析度分析如何以不同方式處理這一限制。

最後要強調一點實務建議：本文所有量測都在 $\Delta f = 0.488$ Hz 的格點上進行，這個解析度來自 $N = 2048$。若要分辨更近的頻率成分，唯一的辦法是**增加觀測長度**——把記錄拉長到 $N = 16384$ 會把 $\Delta f$ 降到 0.0610 Hz，代價是相同的頻寬下需要更長的觀測時間。任何宣稱「不用增加資料就能提高解析度」的方法，都只是零填充的變體。

Window selection is the most fundamental yet most frequently overlooked step in spectrum analysis. Many practitioners apply no window at all, unaware that the resulting leakage can bury weak components — the -40.4 dB floor in Fig. 1(a) shows that anything below it is masked by the rectangular window's -13 dB side lobes. A sound rule of thumb: for precise frequency localisation (harmonic detection) prefer Hann or Hamming; for accurate amplitude readings (calibration) use flat-top and pay 0.01 dB of scalloping at the price of resolution; for transient analysis where maximum resolution rules, the rectangular window can be justified provided its side-lobe depth is accounted for.

Note that **roll-off cannot be optimised independently**. The Hamming window's -42.68 dB peak side lobe beats the Hann window's -31.48 dB, yet both roll off at -5.77 dB/octave, so far-field leakage is worse. When near-field and far-field leakage both matter, Hann (-31.48 dB starting point, -18.12 dB/octave decay) is the better choice — optimising a single metric is the classic mistake here.

The common misconception that zero padding improves resolution is settled by Fig. 2, which places two grids of the *same* record side by side: the main-lobe width is 0.9766 Hz in both, and padding only makes the curve smoother and its true peak readable.

Finally, a practical note: every measurement here sits on a grid with $\Delta f = 0.488$ Hz set by $N = 2048$. To separate closer components the only remedy is to **lengthen the observation** — $N = 16384$ would bring $\Delta f$ to 0.0610 Hz at the cost of a proportionally longer capture. Any method that claims to improve resolution without more data is a variant of zero padding.

---

# Conclusion 結論

本文從 CFT/DTFT/DFT 的關係出發，完整推導了 Cooley–Tukey radix-2 遞迴式，說明 $\mathcal{O}(N\log N)$ 的複雜度來自「一次 DFT 拆成兩個半長 DFT 加旋轉因子」的遞迴結構，並以機器無關的運算計數與實測時間雙向驗證。本文也把頻譜洩漏還原到它的真正來源——DFT 隱含的週期延拓——並由延拓的連續性階數推導出 -6 / -12 / -18 dB/octave 三種衰減率，實測值與理論值一一對應。讀者現在應能：

1. 從零推導 radix-2 FFT 的遞迴式，並解釋其複雜度為何是 $\mathcal{O}(N\log N)$。
2. 說明週期延拓的連續性階數如何決定旁瓣衰減率。
3. 區分「主瓣寬度（零點到零點，$4\pi/N$ 弧度 = 2 bins）」與「半寬（$2\pi/N$ 弧度 = 1 bin）」，並用主瓣寬度判斷解析度而非用 $\Delta f$。
4. 正確解讀窗函數表格，並知道每個欄位是如何量測出來的。
5. 說明為何零填充只做插值，以及提升解析度的唯一途徑是增加 $N$。
6. 用相干增益與 ENBW 校正加窗後的幅度估計。

下一篇將應用傅立葉分析的知識，介紹時域與頻域的濾波技術——卷積定理與濾波器設計。

This article traced the progression from CFT/DTFT/DFT, derived the Cooley–Tukey radix-2 recursion from scratch, and showed that its $\mathcal{O}(N\log N)$ cost follows from the "one DFT becomes two half-length DFTs plus twiddles" recursion — verified both by machine-independent operation counts and by wall-clock measurement. It also reduced spectral leakage to its true cause, the DFT's implicit periodic extension, and derived the -6 / -12 / -18 dB/octave roll-off rates from the order of continuity of that extension, with every measured value matching its prediction. Readers should now be able to:

1. Derive the radix-2 FFT recursion from scratch and explain why its cost is $\mathcal{O}(N\log N)$.
2. State how the order of continuity of the periodic extension sets the side-lobe roll-off.
3. Distinguish the main-lobe width (null-to-null, $4\pi/N$ rad = 2 bins) from the half-width ($2\pi/N$ rad = 1 bin), and judge resolution from the main lobe rather than from $\Delta f$.
4. Read the window tables correctly, and know how each column is measured.
5. Explain why zero padding only interpolates, and that the only route to finer resolution is a longer $N$.
6. Correct windowed amplitude estimates with coherent gain and ENBW.

The next article applies this Fourier machinery to filtering in both domains — the convolution theorem and filter design.

---

# Appendix 附錄

## 完整程式碼 Full Code

本章所有程式碼整合在 `scripts/02_fft_demo.py` 中，共產生三張圖：`assets/fig02_window_comparison.png`、`assets/fig02_zero_padding.png`、`assets/fig02_resolution.png`。腳本內的 `window_metrics()` 與 `scalloping()` 兩個函式是所有表格數值的來源，修改 `N` 或窗的定義即可重新量測整張表。

All code from this article is consolidated in `scripts/02_fft_demo.py`, which produces three figures: `assets/fig02_window_comparison.png`, `assets/fig02_zero_padding.png` and `assets/fig02_resolution.png`. The `window_metrics()` and `scalloping()` functions are the source of every table value; changing `N` or the window definitions re-measures the whole table.

> **想看本篇三道練習的完整解答？** 三題都有可執行的程式碼、量測結果表格，以及解釋機制（而非只給數字）的段落：[02_solutions.md 練習解答 →](../../solutions/02_solutions.md)

> **Looking for the worked solutions to this article's three exercises?** Each has runnable code, the measured numbers, and a section on the mechanism rather than just the value: [the solutions →](../../solutions/02_solutions.md)

## 建議練習 Suggested Exercises

1. **量測一個可調的窗函數家族**：先把 `window_metrics()` 擴充成可接受 `beta` 參數（`get_window(('kaiser', beta), N)`），再量測 Kaiser 窗在 $\beta = 0,\ 2,\ 6,\ 12$ 時的主瓣寬度、旁瓣峰值與衰減率。預期結果是衰減率隨 $\beta$ 由約 -5.8 dB/octave 改善到約 -18 dB/octave，而主瓣寬度由 2.00 bins 增寬到約 7.9 bins——這正是「主瓣寬度換旁瓣衰減」的連續版本。仔細觀察 $\beta$ 增大時窗的端點值 $w[0]$ 如何趨近 0：端點值越小，週期延拓越接近連續且斜率歸零，衰減率就越接近 -18 dB/octave 的理論值。最後令 $\beta = 0$（等同矩形窗），確認衰減率退回約 -6 dB/octave。

   **Measure a tunable window family**: extend `window_metrics` to take a `beta` argument (`get_window(('kaiser', beta), N)`), then measure the Kaiser window for $\beta = 0,\ 2,\ 6,\ 12$ and record the main-lobe width, peak side lobe and roll-off. The expected progression is a roll-off improving from about -5.8 dB/octave to about -18 dB/octave while the main lobe widens from 2.00 bins to about 7.9 bins — the continuous version of "buy side-lobe depth with main-lobe width". Watch the endpoint value $w[0]$ approach 0 as $\beta$ grows: the smaller it is, the closer the periodic extension is to being continuous with vanishing slope, and the closer the roll-off gets to the theoretical -18 dB/octave. Finally set $\beta = 0$ (the rectangular window) and confirm the roll-off falls back to about -6 dB/octave.

2. **用零填充騙過自己**：取兩條間隔 0.3 Hz 的正弦波（低於 $\Delta f$），分別計算 $N = 2048$ 與 $N = 8192$ 的頻譜。確認無論填充多少倍都無法產生兩個峰——因為記錄本身根本沒有那樣的解析度。然後把 $N$ 增加到 65536，觀察兩峰終於分離，並計算所需的觀測時間。

   **Fool yourself with zero padding**: take two tones 0.3 Hz apart (below $\Delta f$) and compute their spectra at $N = 2048$ and $N = 8192$. No amount of padding produces two peaks, because the record itself lacks the resolution. Then raise $N$ to 65,536 and watch the pair finally separate — and compute how much observation time that required.

3. **驗證 ENBW 的物理意義**：產生單位功率密度的白噪聲，分別用矩形窗與漢寧窗處理後計算每個 bin 的平均功率。你應該量到漢寧窗的每 bin 功率約為矩形窗的 1.5 倍。再改用布萊克曼窗，驗證其比值接近 1.727。這就是「ENBW = 等效矩形濾波器帶寬」的實測意義。

   **Verify what ENBW physically means**: generate white noise of unit power spectral density, pass it through the rectangular and Hann windows, and measure the average power per bin. The Hann window should read about 1.5x the rectangular window's per-bin power. Repeat with Blackman and confirm the ratio is near 1.727. That is the measurable meaning of "ENBW = equivalent rectangular filter bandwidth".

## 參考文獻 References

- Oppenheim, A. V., Schafer, R. W., & Buck, J. R. *Discrete-Time Signal Processing*. Prentice Hall, 1999. (Chapter 8: the DFT; Chapter 10: FFT algorithms; Chapter 11: DFT implementation)
- Cooley, J. W. & Tukey, J. W. "An algorithm for the machine calculation of complex Fourier series." *Mathematics of Computation*, 23(90): 297–301, 1965. (The original FFT paper)
- Harris, F. J. "On the use of windows for harmonic analysis with the discrete Fourier transform." *Proceedings of the IEEE*, 66(1): 51–83, 1978. (The definitive reference on window functions)
- Rabiner, L. R. & Gold, B. *Theory and Application of Digital Signal Processing*. Prentice Hall, 1975. (Chapter 6: the convolution theorem and its use in filtering)
- Smith, S. W. *The Scientist and Engineer's Guide to Digital Signal Processing*. Available at https://dspguide.com. (Chapters 8–9: the DFT; Chapter 16: windowing)
