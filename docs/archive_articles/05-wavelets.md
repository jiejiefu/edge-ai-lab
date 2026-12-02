---
title_en: "Advanced Wavelet Techniques (Part 5)"
title: "深入小波技術（系列第五篇）"
author: "Signal Processing Team"
date: "2026-04-23"
layout: article
tags:
  - signal-processing
  - wavelets
  - denoising
  - wavelet-packets
  - pywavelets
  - python
---

> **← [上一篇：時頻分析與 STFT](04-stft.md) | [系列目錄](../../README.md) | [下一篇：實務案例與可再現性 →](06-end-to-end.md)**

> **← [Previous: Time-Frequency Analysis and the STFT](04-stft.md) | [Series index](../../README.md) | [Next: Case Study and Reproducibility →](06-end-to-end.md)**

# Abstract 摘要

本篇聚焦進階的小波技術：母小波選擇、小波閾值去噪與小波包（Wavelet Packets）分解，並以 PyWavelets 實作。從連續小波變換（CWT）與離散小波變換（DWT）的數學框架出發，說明多分辨率分析（MRA）的濾波器組結構，並補充探討**正交性與 paraunitary 條件**——這是 DWT 能夠無失真完美重建的根本原因，也是基函數選擇的依據。去噪部分特別處理一個容易被忽略的陷阱：噪聲標準差的 MAD 估計必須取自**細節帶**（`coeffs[1]`，即 cD1）而非最粗略的近似帶（`coeffs[-1]`，即 cA5），後者恰恰是訊號所在之處。本文以一個瞬態豐富的測試訊號（慢速基線 + 階躍 + 低頻凸波 + 80／180／340 Hz 阻尼爆發）進行實驗，五個細節帶皆有係數通過通用閾值 $\lambda = \sigma\sqrt{2\ln N}$，並證明硬閾值與軟閾值的輸出**確實不同**（$\max|\hat{d}_{hard} - \hat{d}_{soft}| = 0.557$）。SNR 指標則重新定義，將殘餘噪聲與閾值偏差分開報告。最後以實測的頻帶划分與三組雙音分離實驗，量化小波包相對於 DWT 的優勢——並證明這個優勢是**局部的**：在兩個頻率本來就分屬不同 DWT 頻帶時，改善是精確的 1.0 倍。

This article covers advanced wavelet techniques — mother wavelet selection, threshold denoising and Wavelet Packet decomposition — implemented with PyWavelets. From the mathematical framework of the CWT and the DWT it derives the MRA filter-bank structure and adds a discussion of **orthogonality and the paraunitary condition**, which is why the DWT reconstructs perfectly and what actually constrains the choice of basis function. The denoising section confronts a trap that is easy to miss: the MAD estimate of the noise standard deviation must be taken from a **detail** band (`coeffs[1]`, i.e. cD1) and not from the coarsest approximation (`coeffs[-1]`, i.e. cA5), which is precisely where the signal lives. Using a transient-rich test signal — a slow baseline, a step, a low-frequency bump and 80/180/340 Hz damped bursts — coefficients survive the universal threshold $\lambda = \sigma\sqrt{2\ln N}$ in all five detail bands, and hard and soft thresholding are shown to produce genuinely **different** outputs ($\max|\hat{d}_{hard} - \hat{d}_{soft}| = 0.557$). The SNR metric is redefined to report residual noise and threshold bias separately. Wavelet packets are then quantified against the plain DWT with a measured band tiling and three two-tone separation experiments, showing that the advantage is **local**: when the two frequencies already fall into different DWT bands the improvement is exactly 1.0x.

---

# Introduction 引言

第四篇的 STFT 有一個根本限制：窗長一旦選定，整個時頻平面上的解析度就被鎖死在單一 $\Delta t\Delta f \approx 1$ 的取捨曲線上。小波變換透過一組可伸縮、可平移的「小波原子」打破這個限制：在低頻段使用較長的時間支撐以獲得精細的頻率解析度，在高頻段使用較短的支撐以捕捉瞬態。這種**隨尺度改變解析度**的特性，使小波特別適用於具有突變或非平穩特徵的訊號，例如心電圖 QRS 波群檢測、地震訊號分析、語音的音節邊界偵測，以及影像壓縮（JPEG 2000 標準的核心演算法）。

本篇有兩個重點。第一，去噪章節會指出一個在實作中極為常見、卻會讓整個實驗**失去意義**的錯誤：若閾值高於所有細節係數，硬閾值與軟閾值會把整個細節子帶刪光，兩者的重建結果將**位元完全相同**，而程式仍然「正常執行」、SNR 仍然印出看似合理的數字。第二，SNR 這個指標本身需要被定義清楚：常用的 $\text{NSNR} = 10\log_{10}(\text{var}(s)/\text{MSE})$ 把「殘餘噪聲」與「閾值造成的系統性偏差」混在一起，會讓「軟閾值比較差」這類結論無法歸因。本文因為知道注入的噪聲向量，可將誤差投影上去，把兩者分開報告。

The STFT of Article 04 has a fundamental limitation: once the segment length is fixed, the resolution of the entire time-frequency plane is locked to a single point on the $\Delta t \Delta f \approx 1$ trade-off curve. The wavelet transform breaks this by using a family of scalable, translatable "wavelet atoms": longer temporal support at low frequencies for fine frequency resolution, shorter support at high frequencies for transients. This **scale-dependent resolution** makes wavelets especially suitable for signals with abrupt changes — ECG QRS detection, seismic waveform analysis, speech syllable-boundary detection, and image compression (the core algorithm of the JPEG 2000 standard).

This article has two emphases. First, the denoising section exposes an implementation error that is extremely common and that can render the whole experiment **meaningless**: if the threshold exceeds every detail coefficient, hard and soft thresholding delete the entire detail subband, the two reconstructions come out **bit-identical**, and the script still "runs fine" with a plausible-looking SNR. Second, the SNR metric itself needs a careful definition: the usual $\text{NSNR} = 10\log_{10}(\text{var}(s)/\text{MSE})$ mixes residual noise with systematic threshold bias, so a conclusion like "soft thresholding is worse" cannot be attributed. Because the injected noise vector is known here, the error is projected onto it and the two contributions are reported separately.

---

# Theory Background 理論背景

## 連續小波變換 Continuous Wavelet Transform (CWT)

CWT 將訊號 $x(t)$ 與伸縮平移後的小波母函數 $\psi(t)$ 進行內積：

$$
X_w(a, b) = \frac{1}{\sqrt{|a|}} \int_{-\infty}^{\infty} x(t) \, \psi^*\left(\frac{t - b}{a}\right) dt
$$

其中 $a$ 為尺度參數（控制伸縮，與中心頻率成反比），$b$ 為平移參數（控制時間位置）。CWT 的輸出是一個二維的時–尺度平面，可直接解釋為時頻表示——這正是 STFT 無法做到的「隨頻率改變解析度」。

The CWT takes the inner product of the signal $x(t)$ with scaled and translated versions of the mother wavelet $\psi(t)$:

$$
X_w(a, b) = \frac{1}{\sqrt{|a|}} \int_{-\infty}^{\infty} x(t) \, \psi^*\left(\frac{t - b}{a}\right) dt
$$

where $a$ is the scale parameter (controlling dilation, inversely proportional to the centre frequency) and $b$ is the translation parameter (controlling time position). The CWT output is a two-dimensional time-scale plane that can be read directly as a time-frequency representation — this is precisely the scale-dependent resolution the STFT cannot provide.

## 離散小波變換與多分辨率分析 The DWT and Multi-Resolution Analysis

DWT 透過濾波器組實現高效分解。訊號依次通過低通與高通濾波器，再進行二倍下取樣，產生細節係數（detail coefficients, $cD$）與近似係數（approximation coefficients, $cA$）。這一過程遞歸作用於近似係數，形成金字塔式的多層分解：

$$
\begin{aligned}
cA_1 &= \downarrow_2 (x * g) \\
cD_1 &= \downarrow_2 (x * h) \\
cA_2 &= \downarrow_2 (cA_1 * g) \\
cD_2 &= \downarrow_2 (cA_1 * h) \\
cA_3 &= \downarrow_2 (cA_2 * g) \\
cD_3 &= \downarrow_2 (cA_2 * h) \\
&\vdots
\end{aligned}
$$

其中 $g$ 為低通分析濾波器（尺度函數），$h$ 為高通分析濾波器（小波函數）。尺度 $j$ 對應的名義頻寬為 $[f_s/2^{j+1},\; f_s/2^j)$，也就是說**每多分解一層，時間支撐加倍、頻率解析度加倍**——這與 STFT 固定的 $\Delta t\Delta f$ 形成直接對比。

The DWT achieves efficient decomposition through a filter bank. The signal is passed through high-pass and low-pass filters, each followed by dyadic downsampling, producing detail coefficients ($cD$) and approximation coefficients ($cA$). The process is applied recursively to the approximation coefficients, forming a pyramidal multi-level decomposition:

$$
\begin{aligned}
cA_1 &= \downarrow_2 (x * g) \\
cD_1 &= \downarrow_2 (x * h) \\
cA_2 &= \downarrow_2 (cA_1 * g) \\
cD_2 &= \downarrow_2 (cA_1 * h) \\
cA_3 &= \downarrow_2 (cA_2 * g) \\
cD_3 &= \downarrow_2 (cA_2 * h) \\
&\vdots
\end{aligned}
$$

where $g$ is the low-pass analysis filter (scaling function) and $h$ is the high-pass analysis filter (wavelet function). Scale $j$ corresponds to a nominal bandwidth of $[f_s/2^{j+1},\; f_s/2^j)$: **each extra level doubles the temporal support and doubles the frequency resolution**, in direct contrast to the STFT's fixed $\Delta t \Delta f$.

## 正交性、Paraunitary 條件與基函數選擇 Orthogonality, Paraunitary Filters and Choosing a Basis

DWT 能夠**完美重建**（分析後再逆變換恆等於原訊號）不是巧合，而是來自一個明確的條件。

若低通濾波器 $g[n]$ 與高通濾波器 $h[n]$ 滿足

$$
\sum_n |g[n]|^2 = \sum_n |h[n]|^2 = 1
$$

且交叉相關為零：

$$
\sum_n g[n] \, h[n + 2k] = 0, \quad \forall k
$$

則 $\{\;g, h\;\}$ 構成一組**正交小波基**。這兩條條件合稱 **paraunitary（單元）條件**，其矩陣形式為：若 $G(z) = \sum_k G_k z^{-k}$ 為多相分解矩陣，則

$$
G(z)\, G^T(z^{-1}) = I
$$

也就是說分析濾波器組的傳遞函數在**所有頻率上**都保持正交。這解釋了兩個重要現象：

1. **完美重建**：paraunitary 條件使得合成濾波器可以用分析濾波器的時反轉構成，逆變換後誤差在浮點精度內為零。
2. **噪聲子帶去相關**：正交變換會把白噪聲變換成**彼此獨立**的子帶噪聲。這是小波閾值去噪能如此有效的根本原因——信號在每個子帶的稀疏性得以被獨立利用。相對地，若使用非正交小波（如 Morlet、CWT），子帶之間存在相關，閾值法便無法如此乾淨地分離。

代價是**緊支撐與正交性不可兼得**：非平凡的緊支撐正交小波無法同時對稱。因此基函數的選擇本質上是在下列幾個性質間取捨：

| 性質 | 高 | 低 | 影響 |
|------|----|----|------|
| 消失矩（vanishing moments）數 | 平滑度高，低頻近似誤差小 | 邊緣有振鈴 | 分類、特徵擷取 |
| 支撐長度 | 時間定位精準 | — | 瞬態偵測 |
| 對稱性 | 相位失真小 | — | 濾波器設計 |
| 頻率選擇性（主瓣/旁瓣比） | 分辨相鄰頻率 | — | 譜分析 |
| 正交性 | 可完美重建、子帶去相關 | — | 去噪、多解析度 |

選擇原則：**要去噪、要 MRA，就必須選正交小波**（Haar、Daubechies、Symlets、Coiflets）。要在頻域做精確的時頻定位（如 CWT 時頻圖、雷達），可接受非正交小波（Morlet、Mexican Hat），但此時沒有完美重建，也談不上子帶獨立去噪。

The DWT's **perfect reconstruction** is not a coincidence; it follows from an explicit condition. If the low-pass $g[n]$ and high-pass $h[n]$ satisfy

$$
\sum_n |g[n]|^2 = \sum_n |h[n]|^2 = 1
$$

with zero cross-correlation,

$$
\sum_n g[n] \, h[n + 2k] = 0, \quad \forall k
$$

then $\{g, h\}$ forms an **orthogonal wavelet basis**. These are the **paraunitary** conditions, whose matrix form is: with $G(z) = \sum_k G_k z^{-k}$ the polyphase matrix,

$$
G(z)\, G^T(z^{-1}) = I
$$

i.e. the analysis filter bank remains orthogonal at **every** frequency. Two consequences matter here:

1. **Perfect reconstruction**: the paraunitary condition lets the synthesis filters be built from time-reversed analysis filters, so the inverse transform recovers the input to within floating-point error.
2. **Subband decorrelation of noise**: an orthogonal transform maps white noise into **independent** subband noise. This is the fundamental reason wavelet threshold denoising is so effective — sparsity of the signal can be exploited independently in each subband. With a non-orthogonal wavelet (Morlet, CWT) the subbands are correlated and thresholding cannot separate them so cleanly.

The price is that **compact support and orthogonality cannot both be non-trivially satisfied**: no non-trivial compactly supported orthogonal wavelet is also symmetric. Basis choice is therefore a trade-off among vanishing moments (smoothness), support length (time localisation), symmetry (phase distortion), frequency selectivity, and orthogonality.

| Property | High | Low | Effect |
|----------|------|-----|--------|
| Vanishing moments | Smooth approximation, small low-frequency error | Ringing at edges | Classification, feature extraction |
| Support length | Precise time localisation | — | Transient detection |
| Symmetry | Low phase distortion | — | Filter design |
| Frequency selectivity (main-lobe/side-lobe ratio) | Separates close frequencies | — | Spectral analysis |
| Orthogonality | Perfect reconstruction, decorrelated subbands | — | Denoising, multiresolution |

The rule is: for denoising and MRA you must use an orthogonal wavelet (Haar, Daubechies, Symlets, Coiflets); for precise time-frequency localisation in the frequency domain (CWT maps, radar) a non-orthogonal wavelet (Morlet, Mexican Hat) is acceptable, but then there is no perfect reconstruction and no independent-subband denoising.

## 母小波的選擇 Mother Wavelet Selection

常見的小波族及其適用場景：

- **Haar (db1)**：最簡單的正交小波（$N=1$），具有緊支撐，適用於檢測階躍邊緣，但平滑性差。
- **Daubechies (dbN)**：緊支撐正交小波族，$N$ 個消失矩。db2–db8 是通用分析的常用選擇。
- **Symlets (symN)**：Daubechies 的對稱改進版本，在近似對稱的同時維持緊支撐與正交性。
- **Coiflets (coifN)**：在尺度函數與小波函數之間更均勻地分配消失矩（小波 $2N$ 個、尺度函數 $2N-1$ 個），因此對平滑函數的近似誤差更小。
- **Morlet**：非正交、複值小波，零均值與否有不同變體，幾乎無旁瓣，適用於 CWT 時頻分析。
- **Mexican Hat (Ricker)**：實值對稱小波（$\psi(t) = (1 - t^2)e^{-t^2/2}$），適用於峰值檢測。

常見的小波族及其適用場景：

- **Haar (db1)**: simplest orthogonal wavelet ($N=1$) with compact support, suitable for step-edge detection but poor smoothness.
- **Daubechies (dbN)**: compactly supported orthogonal family with $N$ vanishing moments; db2–db8 are common general-purpose choices.
- **Symlets (symN)**: near-symmetric refinement of Daubechies, keeping compact support and orthogonality.
- **Coiflets (coifN)**: distribute vanishing moments more evenly between scaling and wavelet functions (2N and 2N-1), giving lower approximation error on smooth signals.
- **Morlet**: non-orthogonal, complex wavelet with almost no side lobes; used for CWT time-frequency analysis.
- **Mexican Hat (Ricker)**: real, symmetric wavelet suitable for peak detection.

## 小波去噪與噪聲估計 Wavelet Denoising and Noise Estimation

小波去噪的核心思想是：噪聲的的能量在 DWT 域中均勻分佈在所有係數上，而信號的能量集中在少數大幅值係數中。因此，通過對細節係數施加閾值處理，可以有效去除噪聲。去噪流程分為三步：

1. **分解 (Decomposition)**：選擇小波基與分解層數 $L$，計算 DWT。
2. **閾值處理 (Thresholding)**：對各層細節係數施加閾值函數。
3. **重建 (Reconstruction)**：使用處理後的係數進行逆 DWT。近似係數 $cA_L$ **不做閾值處理**——它承載的是訊號的低頻趨勢。

The core idea of wavelet denoising is that noise energy spreads uniformly across all DWT coefficients, while signal energy concentrates in a few large-magnitude coefficients. The workflow consists of three steps:

1. **Decomposition**: choose the wavelet basis and decomposition level $L$, compute the DWT.
2. **Thresholding**: apply a threshold function to the detail coefficients at each level.
3. **Reconstruction**: inverse DWT using the processed coefficients. The approximation coefficients $cA_L$ are **never thresholded** — they carry the signal's low-frequency trend.

### 通用閾值與 MAD 噪聲估計 The Universal Threshold and MAD Noise Estimation

通用閾值（Donoho–Johnstone）為

$$
\lambda = \sigma \sqrt{2 \ln N}
$$

其理論基礎是：高斯白噪聲在長度 $N$ 的區塊中的最大絕對值，以高機率不超過 $\sigma\sqrt{2\ln N}$。$\sigma$ 的標準估計法是**中位數絕對偏差**（median absolute deviation, MAD）：

$$
\hat{\sigma} = \frac{\operatorname{median}(|d|)}{0.6745}
$$

其中常數 0.6745 是半正態分布的 $\Phi^{-1}(0.75)$：若 $d \sim N(0,\sigma^2)$，則 $\operatorname{median}(|d|) = 0.6745\,\sigma$。

**這個估計式成立的前提是被估計的係數集合由噪聲主導。** `pywt.wavedec` 回傳的係數順序是

$$
[\,cA_L,\; cD_1,\; cD_2,\; \dots,\; cD_L\,]
$$

因此：

- `coeffs[1]` 是 **cD1**，最細的**細節**帶，通常由噪聲主導 → **教科書上正確的估計來源**。
- `coeffs[-1]` 是 **$cA_L$**，最粗的**近似**帶——它恰恰是**訊號**所在之處。用它估計 $\sigma$ 等於把訊號當成噪聲量，估計值被訊號污染。

實測對照（本文腳本印出，同一筆含噪訊號）：

| 估計來源 | $\hat{\sigma}$ | $\lambda$ |
|----------|---------------|-----------|
| `coeffs[1]`（cD1，細節帶，噪聲主導） | **0.1669** | **0.6808** |
| `coeffs[-1]`（cA5，近似帶，含 5 Hz 基線） | 0.1501 | 0.6122 |

The universal threshold (Donoho–Johnstone) is

$$
\lambda = \sigma \sqrt{2 \ln N}
$$

whose theoretical basis is that the largest absolute value of Gaussian white noise over a block of length $N$ does not exceed $\sigma\sqrt{2\ln N}$ with high probability. The standard estimator of $\sigma$ is the **median absolute deviation** (MAD):

$$
\hat{\sigma} = \frac{\operatorname{median}(|d|)}{0.6745}
$$

where 0.6745 is $\Phi^{-1}(0.75)$ for the half-normal distribution.

**This estimator is only valid when the coefficient set being measured is noise-dominated.** `pywt.wavedec` returns coefficients in the order

$$
[\,cA_L,\; cD_1,\; cD_2,\; \dots,\; cD_L\,]
$$

so `coeffs[1]` is **cD1**, the finest *detail* band, normally noise-dominated — the textbook choice — while `coeffs[-1]` is **$cA_L$**, the coarsest *approximation* band, which is exactly where the *signal* lives. Estimating $\sigma$ from it measures signal, not noise.

| Estimation source | $\hat{\sigma}$ | $\lambda$ |
|-------------------|----------------|-----------|
| `coeffs[1]` (cD1, detail band, noise-dominated) | **0.1669** | **0.6808** |
| `coeffs[-1]` (cA5, approximation band, contains the 5 Hz baseline) | 0.1501 | 0.6122 |

**估計來源還不夠：訊號本身必須在細節帶有能量。** 這一點比估計式索引更關鍵，值得用一個失敗案例說明。若訊號是單一穩態正弦（例如 5 Hz），在 5 層分解下它的能量**全部落在 $cA_5$**，五個細節帶都純粹是噪聲。此時任何通用閾值都會（正確地！）刪掉全部細節係數，硬閾值與軟閾值的輸出**完全相同**。本文腳本明確執行這個失敗案例並印出結果：

The estimator alone is not enough: **the signal itself must carry energy in the detail bands.** This matters more than the index and is worth demonstrating with a failure case. For a single stationary sinusoid (5 Hz) decomposed to level 5, all of its energy lands in $cA_5$ and every detail band is pure noise. Any universal threshold then correctly deletes every detail coefficient, and hard and soft thresholding produce identical output. This article's script runs that failure case explicitly:

```
max|cD1| = 0.6149 for that record
  sigma from coeffs[-1] (cA5)     lambda = 1.1343  survivors = 0/2010  max|hard - soft| = 0.0000000000
  sigma from coeffs[1] (cD1)      lambda = 1.2099  survivors = 0/2010  max|hard - soft| = 0.0000000000
```

兩種估計方式都得到 0 個存活係數，`max|hard - soft|` 精確為 0。因此本文的測試訊號改為**瞬態豐富**的組成：慢速基線（$cA_5$）、階躍與低頻凸波（$cD_4$、$cD_5$）、以及 80／180／340 Hz 的定位阻尼爆發（$cD_3$、$cD_2$、$cD_1$）——這也是小波去噪真正被使用的訊號類別。

Both estimators yield zero survivors and `max|hard - soft|` is exactly 0. The test signal used in this article is therefore **transient-rich**: a slow baseline ($cA_5$), a step and a low-frequency bump ($cD_4$, $cD_5$), and localised damped bursts at 80 / 180 / 340 Hz ($cD_3$, $cD_2$, $cD_1$) — the class of signal wavelet denoising is actually used on.

### 硬閾值 vs. 軟閾值 Hard vs. Soft Thresholding

硬閾值（hard thresholding）將絕對值低於閾值 $\lambda$ 的係數置零，保留其餘係數**不變**：

$$
\hat{d} = \begin{cases}
d, & |d| \geq \lambda \\
0, & |d| < \lambda
\end{cases}
$$

軟閾值（soft thresholding）在置零的同時將保留的係數**向零收縮 $\lambda$**：

$$
\hat{d} = \text{sgn}(d) \cdot \max(|d| - \lambda, 0)
$$

**兩者的差異完全集中在 $|d| \geq \lambda$ 的係數上。** 這是理解本文實驗設計的關鍵：如果閾值高於所有係數，兩種規則都退化成「刪光整個子帶」，輸出必然相同。因此「有多少係數存活」不是細節，而是這組對比是否有意義的前提。

兩者的統計行為差異如下：

- **硬閾值**是**非連續**的：在 $|d| = \lambda$ 處跳變為 0，會在重建訊號中引入階梯狀不連續，聽感或視覺上表現為人工振鈴（ringing）。好處是保留的係數**幅度不受任何縮放**，系統性偏差最小。
- **軟閾值**是**連續**且**單調**的：重建訊號更平滑，但每個存活係數都被扣掉 $\lambda$，造成**系統性低估**。若存活係數數目為 $K$，總共扣掉的能量約為 $K\lambda^2$，這是**偏差（bias）而非噪聲**。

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

**The two rules differ *only* on the coefficients with $|d| \geq \lambda$.** This is the key to reading the experiment below: if the threshold exceeds every coefficient, both rules degenerate into "delete the whole subband" and their outputs must be identical. How many coefficients survive is therefore not a detail — it is the precondition for the comparison to mean anything.

- **Hard** thresholding is **discontinuous**: it jumps to zero at $|d| = \lambda$, introducing step-like artefacts that show up as ringing in the reconstruction. In exchange, retained coefficients keep their exact amplitude and the systematic bias is minimal.
- **Soft** thresholding is **continuous and monotone**: the reconstruction is smoother, but every survivor is short by $\lambda$. With $K$ survivors the total energy removed is about $K\lambda^2$, which is **bias, not noise**.

## SNR 指標的定義 Defining the SNR Metric

去噪文獻常用的信噪比（Donoho–Johnstone 慣例）為

$$
\text{NSNR} = 10 \log_{10} \frac{\text{var}(s)}{\text{MSE}}, \quad \text{MSE} = \frac{1}{N}\sum_n (x[n] - s[n])^2
$$

但此處的 MSE 同時包含兩種性質完全不同的誤差：

1. **殘餘噪聲** $\epsilon[n]$：閾值沒刪乾淨的隨機成分。
2. **閾值偏差** $b[n]$：硬／軟閾值對存活係數的縮放造成的確定性失真。

由於本實驗知道注入的噪聲向量 $\eta[n]$（$\sigma = 0.15$），可以將誤差 $\hat{e} = x - s$ 投影到噪聲方向上，得到最小平方意義下的分解：

$$
\hat{e} = \alpha\,\eta + b, \quad \alpha = \frac{\langle \hat{e}, \eta \rangle}{\langle \eta, \eta \rangle}
$$

於是可以分別報告「殘餘噪聲功率」$\overline{(\alpha\eta)^2}$ 與「閾值偏差功率」$\overline{b^2}$，並給出只針對殘餘噪聲的 SNR $= 10\log_{10}(\text{var}(s)/\overline{(\alpha\eta)^2})$。這樣「哪一種閾值比較好」才有正確的歸因。

The standard denoising metric (Donoho–Johnstone convention) is

$$
\text{NSNR} = 10 \log_{10} \frac{\text{var}(s)}{\text{MSE}}, \quad \text{MSE} = \frac{1}{N}\sum_n (x[n] - s[n])^2
$$

but this MSE mixes two error sources of completely different character: the **residual noise** $\epsilon[n]$ that the threshold failed to remove, and the **threshold bias** $b[n]$, a deterministic distortion caused by the shrinkage of the surviving coefficients. Because the injected noise vector $\eta[n]$ ($\sigma = 0.15$) is known here, the error $\hat e = x - s$ is projected onto it to give a least-squares decomposition

$$
\hat{e} = \alpha\,\eta + b, \quad \alpha = \frac{\langle \hat{e}, \eta \rangle}{\langle \eta, \eta \rangle}
$$

so residual-noise power $\overline{(\alpha\eta)^2}$ and threshold-bias power $\overline{b^2}$ can be reported separately, together with an SNR computed against the surviving noise alone. That is what makes the hard-versus-soft comparison attributable.

## 小波包分解 Wavelet Packet Decomposition

標準 DWT 僅對低通分支（近似分支）進行遞歸分解，因此高頻分支在第一層之後就被放棄不再細分。小波包分解（Wavelet Packet Decomposition, WPD）則同時對低通與高通分支進行遞歸分解，生成完整的二元樹：第 $j$ 層有 $2^j$ 個節點，能量總和與 DWT 相同（由 Parseval 定理），**但頻帶切割點的位置完全不同**。

以 db4、$f_s = 1000$ Hz、3 層為例，本文章節腳本以單位正弦掃頻實測每個節點的「主導頻帶」（而非假設理想二進切割）：

| 節點 | 實測主導頻帶 (Hz) | 歸屬的 DWT 係數 |
|------|-------------------|-----------------|
| `aaa` | 4.0 – 59.5 | cA3 |
| `aad` | 67.5 – 123.0 | cD3 |
| `add` | 131.0 – 186.5 | cD2 |
| `ada` | 194.5 – 242.1 | cD2 |
| `dda` | 250.0 – 305.5 | cD1 |
| `ddd` | 313.5 – 369.0 | cD1 |
| `dad` | 377.0 – 432.5 | cD1 |
| `daa` | 440.5 – 496.0 | cD1 |

對照之下，plain DWT 在同一層只有四個係數：`cA3`（4.0–59.5 Hz）、`cD3`（67.5–123.0 Hz）、`cD2`（131.0–242.1 Hz）、`cD1`（250.0–496.0 Hz）。也就是說 DWT 把 `add` 併進 `cD2`、把 `ddd`／`dad`／`daa` 併進 `cD1`——**131–186 Hz 的內容沒有專屬的 DWT 係數可放**，只能寄身於 `cD2` 的裙邊，而該處 `cD2` 的選擇性很差。這正是 WPD 在高頻段更靈活的原因：它提供了近似等 Q 值的劃分。

The standard DWT recursively decomposes only the low-pass (approximation) branch, abandoning the high-frequency branch after the first level. Wavelet Packet Decomposition (WPD) recurses on both branches, generating the full binary tree: level $j$ has $2^j$ nodes whose energies sum to the same total as the DWT (by Parseval's identity), **but the cut points fall in completely different places**.

For db4 at $f_s = 1000$ Hz and level 3, this article's script measures the *dominance band* of every node by sweeping unit sinusoids (rather than assuming ideal dyadic cuts):

| Node | Measured dominance band (Hz) | Folds into DWT coefficient |
|------|-------------------------------|------------------------------|
| `aaa` | 4.0 – 59.5 | cA3 |
| `aad` | 67.5 – 123.0 | cD3 |
| `add` | 131.0 – 186.5 | cD2 |
| `ada` | 194.5 – 242.1 | cD2 |
| `dda` | 250.0 – 305.5 | cD1 |
| `ddd` | 313.5 – 369.0 | cD1 |
| `dad` | 377.0 – 432.5 | cD1 |
| `daa` | 440.5 – 496.0 | cD1 |

The plain DWT has only four coefficients at this level: `cA3` (4.0–59.5 Hz), `cD3` (67.5–123.0 Hz), `cD2` (131.0–242.1 Hz) and `cD1` (250.0–496.0 Hz). So the DWT must fold `add` into `cD2` and `ddd`/`dad`/`daa` into `cD1`: **content at 131–186 Hz has no DWT coefficient of its own** and must live in the skirt of `cD2`, where selectivity is poor. That is exactly why WPD is more flexible in the upper bands — it provides an approximately constant-Q partition.

---

# Materials & Methods 材料與方法

**數據**：使用合成的**瞬態豐富**測試訊號，長度 $N = 4096$（$f_s = 1000$ Hz，4.096 秒），組成如下（每個成分刻意對應不同的尺度）：

| 成分 | 參數 | 主要落在 |
|------|------|---------|
| 慢速基線 | $0.80 \sin(2\pi \cdot 5 t)$ | cA5（不閾值化） |
| 階躍 | $t \ge 1.60$ s 時 $+0.90$ | cD4, cD5 |
| 低頻凸波 | 高斯，$t_0 = 2.20$ s，$\sigma = 60$ ms | cD4 |
| 80 Hz 阻尼爆發 | 高斯包絡，$t_0 = 0.80$ s，$\sigma = 25$ ms | cD3 |
| 180 Hz 阻尼爆發 | 高斯包絡，$t_0 = 1.20$ s，$\sigma = 15$ ms | cD2 |
| 340 Hz 阻尼爆發 | 高斯包絡，$t_0 = 1.90$ s，$\sigma = 8$ ms | cD1 |

疊加標準差 $\sigma_n = 0.15$ 的白高斯噪聲（輸入 SNR = 13.98 dB，噪聲變異數 = 0.02236）。

**工具**：PyWavelets（`pywt`）提供分解、閾值處理、重建與小波包；NumPy 用於訊號生成與誤差分解；Matplotlib 繪圖，視覺樣式沿用 `scripts/theme.py`。

**實作要點**：
1. $\sigma$ 由 `coeffs[1]`（cD1）估計，並同時印出 `coeffs[-1]`（cA5）的估計值作為對照。
2. 逐層印出存活係數數量與其佔該層的比例，並明確驗證總數**不為零**。
3. 誤差分解為「殘餘噪聲」與「閾值偏差」兩項分別報告。
4. 小波包的頻帶邊界以**單位正弦掃頻實測**得到，而非引用理想二進值。
5. 以一個雙音分離實驗量化 WPD 相對 DWT 的優勢。

**Data**: a synthetic **transient-rich** test signal of $N = 4096$ samples at $f_s = 1000$ Hz (4.096 s), composed so that each feature lights up a different scale:

| Feature | Parameters | Lands mainly in |
|---------|-----------|-----------------|
| Slow baseline | $0.80 \sin(2\pi \cdot 5t)$ | cA5 (never thresholded) |
| Step | $+0.90$ for $t \ge 1.60$ s | cD4, cD5 |
| Low-frequency bump | Gaussian, $t_0 = 2.20$ s, $\sigma = 60$ ms | cD4 |
| 80 Hz damped burst | Gaussian envelope, $t_0 = 0.80$ s, $\sigma = 25$ ms | cD3 |
| 180 Hz damped burst | Gaussian envelope, $t_0 = 1.20$ s, $\sigma = 15$ ms | cD2 |
| 340 Hz damped burst | Gaussian envelope, $t_0 = 1.90$ s, $\sigma = 8$ ms | cD1 |

White Gaussian noise with $\sigma_n = 0.15$ is added, giving an input SNR of 13.98 dB and a noise variance of 0.02236.

**Tools**: PyWavelets (`pywt`) for decomposition, thresholding, reconstruction and packets; NumPy for signal generation and the error decomposition; Matplotlib for the figures with the shared `scripts/theme.py` style.

**Implementation highlights**:
1. $\sigma$ is estimated from `coeffs[1]` (cD1), with the `coeffs[-1]` (cA5) estimate printed alongside for contrast.
2. Survivors are counted per band and reported as a fraction of that band, with the total explicitly verified to be non-zero.
3. The error is split into residual noise and threshold bias and reported separately.
4. Wavelet-packet band edges are **measured** with a unit-sinusoid sweep, not taken from ideal dyadic values.
5. A two-tone separation experiment quantifies the advantage of WPD over the DWT.

---

# Python Implementation & Visualization 實作與視覺化

以下程式碼展示小波去噪的完整流程。完整可執行版本見 `scripts/05_wavelets_demo.py`。

The following code shows the complete wavelet denoising workflow. The runnable version is in `scripts/05_wavelets_demo.py`.

```python
import numpy as np
import pywt
import matplotlib.pyplot as plt

np.random.seed(42)

n, fs = 4096, 1000.0
t = np.arange(n) / fs
WAVELET, LEVEL, MODE = "db4", 5, "symmetric"

# ---------------------------------------------------------------
# Transient-rich signal: every feature targets a different scale
# ---------------------------------------------------------------
clean = 0.80 * np.sin(2 * np.pi * 5.0 * t)                  # cA5
clean += 0.90 * (t >= 1.60)                                  # cD4, cD5
clean += 0.90 * np.exp(-((t - 2.20) / 0.060) ** 2)           # cD4
clean += 0.90 * np.exp(-((t - 0.80) / 0.025) ** 2) * np.cos(2 * np.pi * 80.0 * (t - 0.80))
clean += 1.00 * np.exp(-((t - 1.20) / 0.015) ** 2) * np.cos(2 * np.pi * 180.0 * (t - 1.20))
clean += 1.10 * np.exp(-((t - 1.90) / 0.008) ** 2) * np.cos(2 * np.pi * 340.0 * (t - 1.90))
noise = 0.15 * np.random.randn(n)
sig = clean + noise

coeffs = pywt.wavedec(sig, WAVELET, level=LEVEL, mode=MODE)

# ---------------------------------------------------------------
# MAD noise estimate: coeffs[1] is cD1, a DETAIL band dominated by
# noise. coeffs[-1] is cA5, the APPROXIMATION band where the signal
# lives -- measuring sigma there measures signal, not noise.
# ---------------------------------------------------------------
def mad_sigma(detail):
    return float(np.median(np.abs(detail)) / 0.6745)

sigma = mad_sigma(coeffs[1])
lam = sigma * np.sqrt(2 * np.log(n))

# The approximation cA is never thresholded.
hard = pywt.waverec([coeffs[0]] + [pywt.threshold(c, lam, mode="hard")
                                   for c in coeffs[1:]], WAVELET, mode=MODE)[:n]
soft = pywt.waverec([coeffs[0]] + [pywt.threshold(c, lam, mode="soft")
                                   for c in coeffs[1:]], WAVELET, mode=MODE)[:n]

# ---------------------------------------------------------------
# Attribute the error: residual noise vs. deterministic bias
# ---------------------------------------------------------------
def evaluate(x):
    err = x - clean
    mse = float(np.mean(err ** 2))
    alpha = float(np.dot(err, noise) / np.dot(noise, noise))  # projection
    noise_left, bias = alpha * noise, err - alpha * noise
    return {
        "mse": mse,
        "nsnr": 10 * np.log10(np.var(clean) / mse),
        "p_noise": float(np.mean(noise_left ** 2)),
        "p_bias": float(np.mean(bias ** 2)),
        "snr_noise": 10 * np.log10(np.var(clean) / np.mean(noise_left ** 2)),
    }

print(f"lambda = {lam:.4f}")
print(f"max|hard - soft| = {np.max(np.abs(hard - soft)):.4f}")
for name, res in (("hard", evaluate(hard)), ("soft", evaluate(soft))):
    print(f"{name}: MSE={res['mse']:.6f}  NSNR={res['nsnr']:.2f} dB  "
          f"residual-noise SNR={res['snr_noise']:.2f} dB  "
          f"bias power={res['p_bias']:.6f}")

plt.plot(t, hard, label="hard")
plt.plot(t, soft, label="soft")
plt.plot(t, clean, "k--", label="clean")
plt.legend()
plt.savefig("assets/fig05_denoising.png", dpi=200, bbox_inches="tight")
```

![六面板去噪分析——(a) 輸入訊號與真值](assets/fig05_denoising.png)

*Figure 1 — 六面板去噪分析——(a) 輸入訊號與真值；(b) 硬／軟閾值重建；(c) 殘差誤差 dB 圖與 $\max|\hat{d}_{hard} - \hat{d}_{soft}|$ 軌跡；(d) cD4 帶的係數層視圖（含 $\pm\lambda$ 參考線），硬閾值保留存活係數、軟閾值將其收縮；(e) 340 Hz 爆發的近距離對比；(f) 逐帶存活係數統計*

*Figure 1 — Six-panel denoising analysis — (a) input and ground truth; (b) hard and soft reconstructions; (c) residual error in dB together with the $|\hat{d}_{hard} - \hat{d}_{soft}|$ trace; (d) the coefficient-level view of band cD4 with the $\pm\lambda$ reference lines, where hard keeps survivors and soft shrinks them; (e) close-up on the 340 Hz burst; (f) per-band survivor counts*

![(a) 第三層小波包各節點的能量百分比（實測頻帶），疊加 DWT 的四個粗頻帶以顯示哪些節點被合併](assets/fig05_wp.png)

*Figure 2 — (a) 第三層小波包各節點的能量百分比（實測頻帶），疊加 DWT 的四個粗頻帶以顯示哪些節點被合併；(b) 三組雙音案例的「最佳可達隔離度」——每一組都枚舉全部頻帶／節點後取最優，案例 C 中 WPD 改善 4162 倍（72.4 dB），對照案例 A 則完全沒有改善（1.0 倍）*

*Figure 2 — (a) Energy percentages of the level-3 wavelet packets over their measured bands, with the DWT's four coarse bands overlaid to show which nodes get merged; (b) best-achievable isolation for three two-tone cases — every band and node is searched before choosing, so neither method is cherry-picked: WPD improves case C by 4162× (72.4 dB) and gains nothing at all in the control case A (1.0×)*

---

# Results 結果

## 去噪：硬閾值與軟閾值確實不同 Denoising: Hard and Soft Really Do Differ

### 存活係數 Survivors

通用閾值 $\lambda = \sigma\sqrt{2\ln N} = 0.1669 \times \sqrt{2 \ln 4096} = \mathbf{0.6808}$。逐帶存活統計（全部由腳本印出）：

| 頻帶 | 係數數 | $\max|c|$ | 存活數 | 存活比例 | 存活能量佔該帶 |
|------|--------|-----------|--------|----------|----------------|
| cD1 | 134 | 0.819 | 1 | 0.75 % | 18.43 % |
| cD2 | 262 | 1.210 | 1 | 0.38 % | 18.35 % |
| cD3 | 518 | 2.119 | 5 | 0.97 % | 45.85 % |
| cD4 | 1029 | 1.400 | 6 | 0.58 % | 24.99 % |
| cD5 | 2051 | 1.618 | 5 | 0.24 % | 10.18 % |
| **合計** | **3994** | — | **18** | **0.45 %** | — |

**五個頻帶全部有係數存活**，總計 18 個。這個比例看起來很小，但**這是通用閾值的設計本意**：它刻意被設在「噪聲係數最大值之上」，一個健康的去噪器**本來就應該**刪掉大多數細節係數。關鍵不是比例高，而是它**不為零**——非零的存活集合是硬／軟閾值能產生差異的唯一前提。

### 量化指標 Quantified Metrics

| 指標 | 硬閾值 | 軟閾值 |
|------|--------|--------|
| MSE | **0.002418** | **0.004218** |
| MSE / 注入噪聲變異數 | 0.108× | 0.189× |
| NSNR（Donoho–Johnstone） | **23.64 dB** | **21.22 dB** |
| 殘餘噪聲功率 | 0.000045 | 0.000035 |
| 只針對殘餘噪聲的 SNR | **40.95 dB** | **42.04 dB** |
| 閾值偏差功率 | 0.002373（佔 MSE 的 **98.1 %**） | 0.004183（佔 MSE 的 **99.2 %**） |
| 幅度保留 $\text{std}(\hat{s})/\text{std}(s)$ | **99.83 %** | **99.40 %** |

兩者的差異可以直接驗證：

$$
\max|\hat{d}_{\text{hard}} - \hat{d}_{\text{soft}}| = \mathbf{0.5568} \quad (\text{rms} = 0.0451)
$$

$$
\text{NSNR}_{\text{hard}} - \text{NSNR}_{\text{soft}} = \mathbf{2.42\ \text{dB}}
$$

### 如何解讀這些數字 How to Read These Numbers

**（1）兩種方法都把噪聲壓得很低。** 相對於輸入 SNR 13.98 dB，兩者的「殘餘噪聲 SNR」分別達到 40.95 dB 與 42.04 dB——也就是說殘餘噪聲功率只有注入噪聲的 0.20 % 與 0.16 %。這個幅度近乎理想，值得誠實說明原因：**白噪聲是小波去噪的最佳情況**。正交變換會把白噪聲變成彼此獨立的子帶噪聲，閾值因此可以逐帶最優地作用；若噪聲是粉紅噪聲或有色噪聲，子帶間的相關性會讓這個結果大幅惡化。

**（2）MSE 的 98–99 % 是偏差，不是殘餘噪聲。** 這個分解是本篇最重要的方法學修正。在舊的單一 NSNR 指標下，我們只能說「軟閾值比較差（21.22 vs. 23.64 dB）」；誤差分解告訴我們**為什麼**：兩者的殘餘噪聲功率其實軟閾值還略低（0.000035 vs. 0.000045），差距完全來自閾值偏差（0.004183 vs. 0.002373）。也就是說軟閾值把每個存活係數扣掉 $\lambda$，這個確定性失真遠大於它省下的那一點點殘餘噪聲。

**（3）幅度保留率符合預期。** 硬閾值保留 99.83 %、軟閾值保留 99.40 %。由於只有 18 個係數被縮放，這個差距很小；若存活係數更多或 $\lambda$ 更大，軟閾值的幅度低估會更明顯，這也是 Donoho 建議在峰值敏感的應用（如 ECG R 波振幅量測）優先使用硬閾值的原因。

**（4）輸出 MSE 為輸入噪聲變異數的 0.108×（硬）/ 0.189×（軟）。** 這個數字比早期草稿中「MSE 比噪聲變異數低 30 倍」已經現實得多——後者其實是「刪掉 100 % 細節帶」所產生的假象（見理論背景的失敗案例）。不過仍應注意：如第 (1) 點所述，這是白噪聲的樂觀情況。

The universal threshold is $\lambda = 0.1669 \times \sqrt{2\ln 4096} = \mathbf{0.6808}$. Per-band survivors (all printed by the script):

| Band | Coefficients | $\max|c|$ | Survivors | Survivor fraction | Survivor energy in band |
|------|--------------|-----------|-----------|-------------------|-------------------------|
| cD1 | 134 | 0.819 | 1 | 0.75 % | 18.43 % |
| cD2 | 262 | 1.210 | 1 | 0.38 % | 18.35 % |
| cD3 | 518 | 2.119 | 5 | 0.97 % | 45.85 % |
| cD4 | 1029 | 1.400 | 6 | 0.58 % | 24.99 % |
| cD5 | 2051 | 1.618 | 5 | 0.24 % | 10.18 % |
| **Total** | **3994** | — | **18** | **0.45 %** | — |

**All five detail bands contribute**, 18 survivors in total. The fraction looks small, but **that is the design intent of the universal threshold**: it is deliberately set above the largest expected noise coefficient, so a healthy denoiser *should* delete most of the detail band. What matters is that it is not zero — a non-zero survivor set is the only precondition for hard and soft thresholding to differ.

The two reconstructions are measurably different:

$$
\max|\hat{d}_{\text{hard}} - \hat{d}_{\text{soft}}| = \mathbf{0.5568} \quad (\text{rms} = 0.0451), \qquad \text{NSNR}_{\text{hard}} - \text{NSNR}_{\text{soft}} = \mathbf{2.42\ \text{dB}}
$$

| Metric | Hard threshold | Soft threshold |
|--------|----------------|----------------|
| MSE | **0.002418** | **0.004218** |
| MSE / injected noise variance | 0.108× | 0.189× |
| NSNR (Donoho–Johnstone) | **23.64 dB** | **21.22 dB** |
| Residual noise power | 0.000045 | 0.000035 |
| SNR of residual noise alone | **40.95 dB** | **42.04 dB** |
| Threshold-bias power | 0.002373 (**98.1 %** of MSE) | 0.004183 (**99.2 %** of MSE) |
| Amplitude retention $\text{std}(\hat{s})/\text{std}(s)$ | **99.83 %** | **99.40 %** |

**How to read these numbers.** (1) *Both methods suppress noise almost completely.* Against an input SNR of 13.98 dB, the residual-noise SNRs reach 40.95 dB and 42.04 dB, i.e. the surviving noise power is only 0.20 % and 0.16 % of the injected noise. This near-ideal figure deserves an honest caveat: **white noise is the best case for wavelet denoising**, because the orthogonal transform maps it into independent subbands that the threshold can act on optimally; with pink or coloured noise the interband correlation degrades this substantially. (2) *98–99 % of the MSE is bias, not residual noise.* This decomposition is the key methodological correction in this article. Under the old single-NSNR metric one could only say "soft is worse (21.22 vs. 23.64 dB)"; the decomposition shows *why* — soft actually leaves slightly **less** residual noise (0.000035 vs. 0.000045) and loses purely to threshold bias (0.004183 vs. 0.002373). (3) *Amplitude retention matches theory*: 99.83 % for hard, 99.40 % for soft. With only 18 shrunk coefficients the gap is small; with more survivors or a larger $\lambda$ the systematic underestimation of soft thresholding becomes obvious, which is why Donoho recommends hard thresholding for peak-sensitive applications such as ECG R-wave amplitude measurement. (4) *The output MSE is 0.108× (hard) / 0.189× (soft) the injected noise variance* — already far more realistic than the "30× below the noise variance" of an earlier draft, which was an artefact of deleting 100 % of the detail bands.

## 小波包：能量分佈與分離能力 Wavelet Packets: Energy Distribution and Separation

### 能量分佈（百分比正規化）Energy Distribution, Normalised to Percentages

在第三層、同一個總能量的兩種划分下：

| 划分 | 各頻帶佔總能量百分比 |
|------|---------------------|
| DWT（4 個係數） | cA3 **0.48 %**，cD3 **21.16 %**，cD2 **40.75 %**，cD1 **37.61 %** |
| 小波包（8 個節點） | `aaa` 0.48 %，`aad` 21.16 %，`add` **19.14 %**，`ada` 21.61 %，`dda` **17.34 %**，`ddd` **16.37 %**，`dad` 3.88 %，`daa` 0.01 % |

總能量兩者皆為 187.9971（Parseval 定理），**唯一的差別是切割點在哪裡**。舊版圖 2 中「aaa = 87 %、其餘七個節點各 1.66–2.01 %」的形態並非數值錯誤，而是訊號選擇的問題：一個以 5 Hz 基線為主的訊號，其能量天然集中在最低頻帶，那張圖沒有傳達任何關於 WPD 的資訊。本文改用五個分別落在不同頻帶的阻尼爆發（90／150／210／270／350 Hz），能量分佈才呈現有意義的形態。

At level 3, under two partitions of the same total energy:

| Partition | Energy share of each band |
|-----------|---------------------------|
| DWT (4 coefficients) | cA3 **0.48 %**, cD3 **21.16 %**, cD2 **40.75 %**, cD1 **37.61 %** |
| Wavelet packets (8 nodes) | `aaa` 0.48 %, `aad` 21.16 %, `add` **19.14 %**, `ada` 21.61 %, `dda` **17.34 %**, `ddd` **16.37 %**, `dad` 3.88 %, `daa` 0.01 % |

Both partitions have total energy 187.9971 (Parseval), and **the only difference is where the cut points fall**. The "aaa = 87 %, the other seven nodes 1.66–2.01 % each" shape in the old Figure 2 was not a numerical error but a signal-choice problem: a signal dominated by a 5 Hz baseline naturally concentrates its energy in the lowest band, and that figure conveyed nothing about the WPD. This article uses five damped bursts in different bands (90 / 150 / 210 / 270 / 350 Hz), which gives the energy distribution a meaningful shape.

### 分離實驗：最佳可達隔離度 Separation Experiment: Best-Achievable Isolation

兩個同時存在的等幅正弦（參考幅度皆為 0.0610），問的問題是：**若只想保留目標頻率，兩種方法各自能做到多好？**

為了讓比較公平，實驗採用以下協定——對每一種方法，枚舉**所有**係數（DWT 的四個頻帶、小波包的八個節點），只保留其中「能保留目標頻率至少 50 % 幅度」的那些，再從中選出 unwanted 頻率洩漏最小者。自動搜尋所有頻帶，意味著任何一方都無法挑選有利自己的頻帶。

| 案例 | 目標 / unwanted | 最佳 DWT 頻帶 | DWT 洩漏 | 最佳小波包節點 | 小波包洩漏 | 改善 |
|------|------------------|---------------|---------|----------------|-----------|------|
| **A**（對照） | 90 / 150 Hz | `cD3`（保持 0.0530） | **21.31 %** | `aad`（保持 0.0530） | **21.31 %** | **1.0×** |
| **B** | 150 / 200 Hz | `cD2`（保持 0.0475） | **103.60 %** | `add`（保持 0.0474） | **19.97 %** | **5.2×**（14.3 dB） |
| **C** | 140 / 230 Hz | `cD2`（保持 0.0416） | **93.19 %** | `add`（保持 0.0416） | **0.02 %** | **4162×**（72.4 dB） |

這三個案例說明了最重要的一件事：**小波包的優勢是局部的、幾何的，不是全域的。**

- **案例 A（90 / 150 Hz）完全沒有優勢（1.0×）**：兩個頻率分別落在 `cD3`（主導頻帶 67.5–123.0 Hz）與 `cD2`（131.0–242.1 Hz）兩個**不同**的 DWT 係數裡，DWT 本身就能分開它們，小波包自然無從改進。這個**對照組**是必要的：如果只報告案例 C，任何人都可以合理懷疑結論是從頻率池裡挑出來的。
- **案例 B（150 / 200 Hz）有溫和的優勢（5.2×）**：兩個頻率都在 `cD2` 內，且靠近 `add` / `ada` 的分界。`add` 節點（131.0–186.5 Hz）能保留 150 Hz（0.0474），把 200 Hz 的洩漏壓到 19.97 %；DWT 的 `cD2` 則無法（103.60 %）。
- **案例 C（140 / 230 Hz）有大幅優勢（4162×）**：兩個頻率同樣都在 `cD2` 內，但跨越了小波包 `add`（131.0–186.5）與 `ada`（194.5–242.1）之間那道**只有小波包才有的切割點**。DWT 沒有任何係數能把 140 Hz 與 230 Hz 分開（洩漏 93.19 %），而 `add` 節點在 230 Hz 處的響應小到 0.02 %。

> 誠實註記：0.02 % 的洩漏反映的是 db4 在 230 Hz 處響應極小，並非普適結論。換用不同的小波會移動切割點與選擇性，改善倍數也會跟著改變。**可以確定的是機制，而非倍數**：當兩個目標頻率同處一個 DWT 頻帶、卻分屬兩個小波包節點時，WPD 有結構性的分離能力而 DWT 沒有；反之則沒有差異。案例 A 的存在正是為了讓這個對照成立。

Two simultaneous equal-amplitude tones (reference amplitude 0.0610 each). The question is: if we want only the target frequency, how well can each method do?

The comparison protocol has to be fair or it proves nothing. For each method **every** coefficient is enumerated (the DWT's four bands, the packets' eight nodes); only those that preserve at least 50 % of the target amplitude are kept, and among those the one with the smallest unwanted-tone leakage is selected. Because all bands are searched automatically, neither side can cherry-pick.

| Case | Target / unwanted | Best DWT band | DWT leakage | Best packet node | Packet leakage | Improvement |
|------|-------------------|---------------|-------------|------------------|----------------|-------------|
| **A** (control) | 90 / 150 Hz | `cD3` (retains 0.0530) | **21.31 %** | `aad` (retains 0.0530) | **21.31 %** | **1.0×** |
| **B** | 150 / 200 Hz | `cD2` (retains 0.0475) | **103.60 %** | `add` (retains 0.0474) | **19.97 %** | **5.2×** (14.3 dB) |
| **C** | 140 / 230 Hz | `cD2` (retains 0.0416) | **93.19 %** | `add` (retains 0.0416) | **0.02 %** | **4162×** (72.4 dB) |

These three cases show the key point: **the advantage of wavelet packets is local and geometric, not global.**

- **Case A (90 / 150 Hz) shows no advantage at all (1.0×)**: the two frequencies fall into two *different* DWT coefficients (`cD3`, dominance band 67.5–123.0 Hz, and `cD2`, 131.0–242.1 Hz), so the DWT can already separate them and the packets have nothing to add. This control is essential — without it, anyone could reasonably suspect Case C had been cherry-picked from a pool of frequencies.
- **Case B (150 / 200 Hz) shows a modest advantage (5.2×)**: both frequencies sit inside `cD2`, close to the `add`/`ada` boundary. The `add` node (131.0–186.5 Hz) retains 150 Hz (0.0474) while pushing 200 Hz leakage down to 19.97 %; the DWT's `cD2` cannot (103.60 %).
- **Case C (140 / 230 Hz) shows a large advantage (4162×)**: both frequencies again sit inside `cD2`, but they straddle the cut between `add` (131.0–186.5) and `ada` (194.5–242.1) — **a cut only the packets have**. No DWT coefficient can separate 140 Hz from 230 Hz (93.19 % leakage), while the `add` node's response at 230 Hz is down to 0.02 %.

> Honest caveat: the 0.02 % leakage reflects how small db4's response is at 230 Hz; it is not a universal result. A different wavelet moves the cut points and the selectivity, and the improvement factor with it. **What is certain is the mechanism, not the factor**: when two frequencies share one DWT band but fall into two packet nodes, WPD has a structural separation capability the DWT lacks; when they do not, there is no difference. Case A exists precisely to make that contrast checkable.

---

# Discussion 討論

**閾值選擇永遠是偏差與方差之間的取捨。** 本文使用通用閾值 $\lambda = \sigma\sqrt{2\ln N}$，其理論保證是高機率下不會保留任何純噪聲係數，代價是它**必然**產生偏差：所有 $|d| < \lambda$ 的真實訊號成分也會被一併刪除。$\lambda$ 隨 $N$ 對數增長，因此長記錄上它相對更保守。更先進的選擇方法包括 SureShrink（以 Stein 無偏風險估計在候選閾值集中挑選）、BayesShrink（在高斯先驗下給出解析式閾值 $\sigma^2/\sigma_s$）與交叉驗證法。實務上，建議先用通用閾值取得基準線，再以 SureShrink 掃描並比較實際 MSE——而不是只看公式。

**為什麼必須用噪聲主導的頻帶估計 $\sigma$。** MAD 估計式的有效性完全建立在「被估計的係數服從 $N(0, \sigma^2)$」這個前提上。cA5 裝著訊號，其 MAD 中位數會被訊號拉高（若訊號在 cA5 中稀疏）或拉低（若訊號均勻分佈於 cA5），兩種情況都會系統性地偏誤 $\hat{\sigma}$，進而偏誤 $\lambda$。本文實測顯示 cA5 估計為 0.1501 而 cD1 估計為 0.1669，前者低估約 10 %。常見的另一個錯誤是用 `coeffs[0]`——那同樣是 $cA_L$，不是細節帶。若要更穩健，可對**多個細節帶**取 MAD 的中位數，或使用只在細節帶估計的實作。

**誤差分解應成為去噪實驗的標準做法。** 只要知道注入的噪聲（模擬實驗中總是知道），就應該把誤差投影上去分別報告殘餘噪聲與偏差。否則「硬 vs. 軟」的結論會系統性偏向硬閾值：硬閾值保留幅度所以偏差小，軟閾值收縮所以偏差大，但在**偏差不計分的指標**下這個差異會被當成「軟去噪能力較差」。正確的表述是：兩者的**去噪能力**（殘餘噪聲）軟閾值甚至略好，差異全部來自**幅度失真**。對 ECG R 波振幅、振動故障幅值這類需要絕對量測的應用，應優先選硬閾值；對需要平滑輸出（如影像顯示）的應用，軟閾值較合適。

**小波包的優勢是局部的，不是全域的。** 圖 2(b) 的三個案例把這件事量化了：案例 C 中兩個頻率同處 `cD2` 卻跨越了小波包獨有的切割點，WPD 改善 4162 倍；案例 A 中兩個頻率本來就分屬不同 DWT 頻帶，WPD 的改善是精確的 1.0 倍。這說明「WPD 優於 DWT」不是一句普遍成立的定理，而是一個幾何條件：**當目標訊號的各成分落在同一個 DWT 頻帶內時，小波包的細分才有意義。** 因此實務上常採用**最佳樹（best-tree）**策略：從完整的 $2^J$ 葉節點中依某一代價函數（例如各帶能量）挑選 $J$ 個節點作為最終子帶，而非盲目使用所有葉節點。本文只示範固定深度的完整划分作為對照。代價是輸出維度隨深度指數增長（$2^J$），且**最佳樹選擇會用到輸入資料**，在參數估計情境下有過度適配的風險。

**db4 的選擇是刻意的。** db4 有 4 個消失矩，足以讓平滑訊號的近似誤差快速收斂；其緊支撐（長度 8）讓時間定位保持良好；它是正交小波，因此保證完美重建與子帶去相關。缺點是濾波器過渡帶較陡但並非 brick-wall，因此案例 C 中 `add` 節點在 230 Hz 處仍有可測但不大的響應（0.02 %）。換成 `db2` 會使過渡帶相對更陡、高頻段的小波包劃分更乾淨，但平滑訊號的近似誤差會增加——這是文獻建議針對不同頻段選用不同小波的原因，也是第六篇將探討的主題之一。

**通往下一篇。** 本文展示了小波的多分辨率優勢與閾值去噪的實踐。下一篇將把本系列前五篇（取樣與混疊、頻譜估計、濾波與卷積、STFT、小波）整合為一條端到端的可再現工作流。

**Threshold selection is always a bias-variance trade-off.** The universal threshold $\lambda = \sigma\sqrt{2\ln N}$ guarantees, with high probability, that no pure-noise coefficient is retained; the price is that it **necessarily** introduces bias, because true signal components with $|d| < \lambda$ are deleted too. $\lambda$ grows logarithmically with $N$, so it is relatively more conservative on long records. More advanced choices include SureShrink (Stein's unbiased risk estimate over a candidate set), BayesShrink (the closed-form $\sigma^2/\sigma_s$ under a Gaussian prior), and cross-validation. In practice, start from the universal threshold as a baseline, then sweep SureShrink and compare actual MSE — do not judge by the formula alone.

**Why $\sigma$ must be estimated from a noise-dominated band.** The MAD estimator is valid only if the coefficients being measured follow $N(0,\sigma^2)$. cA5 contains signal, so its median absolute deviation is pulled up (if the signal is sparse in cA5) or down (if it is spread across cA5), and either way $\hat{\sigma}$ is systematically biased, which biases $\lambda$. The measurement here gives 0.1501 from cA5 versus 0.1669 from cD1 — about a 10 % underestimate. Another common mistake is to use `coeffs[0]`, which is also $cA_L$, not a detail band. For more robustness, take the median of MAD estimates across **several detail bands**, or use an implementation that estimates only from detail bands.

**Error decomposition should be standard practice in denoising experiments.** Whenever the injected noise is known (as it always is in a simulation), project the error onto it and report residual noise and bias separately. Otherwise the hard-versus-soft conclusion is systematically biased toward hard: hard retains amplitude and therefore has low bias, soft shrinks and therefore has high bias, but under a metric that **does not score bias** that difference is read as "soft denoises worse." The correct statement is that soft's **denoising ability** (residual noise) is actually slightly better, and the entire difference is **amplitude distortion**. For applications that need absolute measurements — ECG R-wave amplitude, vibration fault amplitude — prefer hard thresholding; for applications that need a smooth output (e.g. image display), soft is more suitable.

**The advantage of wavelet packets is local, not global.** The three cases in Figure 2(b) quantify this: in Case C the two frequencies share `cD2` but straddle a cut that only the packets have, and WPD improves by 4162×; in Case A the two frequencies already fall into different DWT bands, and WPD's improvement is exactly 1.0×. "WPD beats DWT" is therefore not a universal theorem but a geometric condition: **packet splitting matters when the target components share one DWT band.** This is why practice often uses a **best-tree** strategy: choose $J$ nodes from the full $2^J$ leaves according to a cost function (e.g. band energy) instead of blindly using every leaf. This article demonstrates only a fixed-depth full partition as a control. The price is that the output dimension grows exponentially with depth ($2^J$), and **best-tree selection uses the input data**, which risks overfitting in parameter-estimation settings.

**The choice of db4 is deliberate.** db4 has four vanishing moments, enough for the approximation error on smooth signals to converge quickly; its compact support (length 8) keeps time localisation good; and it is orthogonal, guaranteeing perfect reconstruction and subband decorrelation. The drawback is that its transition band, while steep, is not brick-wall, so in Case C the `add` node still has a measurable but small response at 230 Hz (0.02 %). Replacing it with `db2` would make the transition band relatively steeper and the high-frequency packet partition cleaner, but would increase the approximation error on smooth signals — which is why the literature recommends different wavelets for different bands, and one of the topics Article 6 will take up.

**Toward the next article.** This article showed the multiresolution advantage of wavelets and the practice of threshold denoising. The next article integrates the first five parts of the series (sampling and aliasing, spectral estimation, filtering and convolution, STFT, wavelets) into one end-to-end reproducible workflow.

---

# Conclusion 結論

本篇涵蓋從母小波選擇到小波包分解的核心內容，並修正了兩個會讓實驗失去意義的問題：

1. **正交性與 paraunitary 條件**是 DWT 能夠完美重建、且能把白噪聲變成獨立子帶的根源，也是基函數選擇的根本依據：要去噪就必須選正交小波。
2. **噪聲估計必須取自細節帶**：`coeffs[1]`（cD1），而非 `coeffs[-1]`（cA5）。後者裝的是訊號。
3. **訊號本身必須在細節带有能量**：單一穩態正弦會讓所有細節係數被刪光，使硬／軟閾值**位元相同**（實測 $\max|\hat{d}_{hard} - \hat{d}_{soft}| = 0.0$）。本文的瞬態豐富測試訊號讓五個細節帶共 18 個係數（0.45 %）存活，並得到 $\max|\hat{d}_{hard} - \hat{d}_{soft}| = 0.557$、NSNR 差距 2.42 dB 的真實對比。
4. **SNR 必須拆解**：MSE 的 98–99 % 是閾值偏差而非殘餘噪聲；只報單一 NSNR 會把「幅度失真」誤判為「去噪能力」。
5. **小波包的優勢是局部的**：當兩個目標頻率同處一個 DWT 頻帶卻分屬兩個小波包節點時，隔離能力可提升數千倍（案例 C：93.19 % → 0.02 %，4162 倍 / 72.4 dB）；但若兩個頻率本就落在不同的 DWT 頻帶，對照案例 A 完全沒有改善（1.0 倍）。

本篇涵蓋了從母小波選擇到小波包分解的核心內容，並修正了兩個會讓實驗失去意義的問題：

This article covered the core topics from mother wavelet selection to wavelet packet decomposition, and corrected two errors that would have made the experiments meaningless:

1. **Orthogonality and the paraunitary condition** are why the DWT reconstructs perfectly and maps white noise into independent subbands, and they are the real criterion for choosing a basis: denoising requires an orthogonal wavelet.
2. **The noise estimate must come from a detail band** — `coeffs[1]` (cD1), not `coeffs[-1]` (cA5), which holds the signal.
3. **The signal itself must carry detail-band energy.** A single stationary tone makes every detail coefficient disappear and makes hard and soft thresholding *bit-identical* (measured $\max|\hat{d}_{hard} - \hat{d}_{soft}| = 0.0$). The transient-rich test signal here keeps 18 coefficients (0.45 %) alive across all five detail bands and yields a genuine contrast: $\max|\hat{d}_{hard} - \hat{d}_{soft}| = 0.557$ and a 2.42 dB NSNR gap.
4. **SNR must be decomposed.** 98–99 % of the MSE is threshold bias, not residual noise; reporting a single NSNR mislabels amplitude distortion as denoising ability.
5. **Wavelet packets help locally.** When two target frequencies share one DWT band but fall into two packet nodes, isolation improves by thousands (case C: 93.19 % → 0.02 %, 4162× / 72.4 dB). When they already fall into different DWT bands, the control case A improves by 1.0× — nothing at all.

下一篇文章將把本系列前五個主題整合為一條完整的端到端訊號處理工作流。

The next article integrates the five preceding topics into a complete end-to-end signal processing workflow.

---

# Appendix 附錄

## 完整程式碼 Full Code

本章的所有圖表由 **`scripts/05_wavelets_demo.py`** 產生。從儲存庫根目錄執行：

All figures in this article are produced by **`scripts/05_wavelets_demo.py`**. Run it from the repository root:

```bash
python3.10 scripts/05_wavelets_demo.py
```

The script prints every number quoted above: both $\hat{\sigma}$ estimates, the per-band survivor counts and percentages, the full hard/soft metric table including the bias/noise decomposition, the explicit failure case with `max|hard - soft| = 0.0`, the measured level-3 packet and DWT bands, the normalised energy percentages, and all three separation cases with the band each method selected. It writes `assets/fig05_denoising.png` and `assets/fig05_wp.png`.

> **想看本篇三道練習的完整解答？** 三題都有可執行的程式碼、量測結果表格，以及解釋機制（而非只給數字）的段落：[05_solutions.md 練習解答 →](../../solutions/05_solutions.md)

> **Looking for the worked solutions to this article's three exercises?** Each has runnable code, the measured numbers, and a section on the mechanism rather than just the value: [the solutions →](../../solutions/05_solutions.md)

## 建議練習 Suggested Exercises

1. **親手重現那個「什麼都沒發生」的實驗 Reproducing the empty experiment.** 先跑一次舊版寫法（用 `coeffs[-1]` 估 $\sigma$），並把測試訊號換回單一穩態正弦：`clean = np.sin(2 * np.pi * 5 * t)`，其餘參數不變。印出 `np.max(np.abs(hard - soft))`。確認結果**精確為 0.0**，並解釋為何：(1) 兩個估計式給出的 $\lambda$（1.1343 與 1.2099）都超過 $\max|cD1| = 0.6149$；(2) 這個「刪光細節帶」的行為其實**是正確的**，因為該訊號的細節帶本來就沒有訊號；(3) 因此這個實驗的缺陷不在程式，而在**訊號設計與問題不相容**。接著逐步把噪聲標準差從 0.30 降到 0.05，觀察存活係數數量與 NSNR 如何變化，找出「細節帶開始有訊號」的臨界點。

   **Reproducing the empty experiment.** First run the old version (which estimates $\sigma$ from `coeffs[-1]`), and switch the test signal back to a single stationary sinusoid: `clean = np.sin(2 * np.pi * 5 * t)`, leaving every other parameter unchanged. Print `np.max(np.abs(hard - soft))`. Confirm that the result is **exactly 0.0**, and explain why: (1) the $\lambda$ produced by both estimators (1.1343 and 1.2099) exceeds $\max|cD1| = 0.6149$; (2) this "delete the entire detail band" behaviour is in fact **correct**, because the signal genuinely carries no signal in its detail bands; (3) therefore the flaw in this experiment is not in the code but in the fact that **the signal design is incompatible with the question**. Then step the noise standard deviation down from 0.30 to 0.05, watch how the survivor count and the NSNR change, and locate the critical point at which "the detail band starts to carry signal".

2. **掃描閾值，並分開報告偏差與噪聲 Threshold Sweep with a Split Error Budget.** 固定 `WAVELET='db4'`、`LEVEL=5` 與本文的測試訊號，把 $\lambda$ 從 $0.2\sigma$ 掃到 $2.5\sigma$（20 個點），對每個 $\lambda$ 記錄：(1) 存活係數數；(2) MSE 與 NSNR；(3) 用本文的投影法分解出的殘餘噪聲功率與偏差功率。畫出 $\lambda/\sigma$ 對 (2)(3) 的雙縱軸曲線，並找出 **MSE 最小值**對應的 $\lambda/\sigma$——它應該**明顯小於 1**，這說明通用閾值（$\lambda/\sigma = \sqrt{2\ln N} = 4.08$）對這個訊號過於保守。最後分別用「最小 MSE 的 $\lambda$」跑一次硬／軟閾值，比較兩者的偏差功率排序是否翻轉，並解釋為何這會改變實務上的選擇。

   **Threshold Sweep with a Split Error Budget.** Fix `WAVELET='db4'`, `LEVEL=5` and this article's test signal, sweep $\lambda$ from $0.2\sigma$ to $2.5\sigma$ (20 points), and for each $\lambda$ record: (1) the survivor count; (2) the MSE and the NSNR; (3) the residual-noise power and the bias power as decomposed by this article's projection method. Plot $\lambda/\sigma$ against (2) and (3) on a dual-axis curve, and find the $\lambda/\sigma$ at which the **MSE is minimal** — it should be **clearly below 1**, which shows that the universal threshold ($\lambda/\sigma = \sqrt{2\ln N} = 4.08$) is too conservative for this signal. Finally run hard and soft thresholding once each with "the $\lambda$ that minimises the MSE", compare whether the ordering of the two bias powers flips, and explain why that would change the practical choice.

3. **最佳樹選擇與基函數比較 Best-Tree Selection and Wavelet Comparison.** （a）對本文的五個阻尼爆發訊號（90／150／210／270／350 Hz），分別計算 level 3 的 DWT 劃分與完整小波包劃分，再用 `pywt.WaveletPacket.get_level(3, 'greedy')` 取得最佳樹劃分。比較三者的頻帶邊界與能量佔比，指出最佳樹把哪些低能量節點丟棄、換成了哪些高能量的細分節點。（b）把 `WAVELET` 依序換成 `db2`、`db3`、`db4`、`sym2`、`sym4`、`coif3`，對每一個重跑案例 C（目標 140 Hz、不 wanted 230 Hz），記錄「最佳可達洩漏」百分比。預期：`db1`／`db2`／`sym2` 這類消失矩少的小波洩漏較大，`db4` 以上較小，而 `coif3` 最小。再把案例 A 一起跑過，確認**對照案例在所有小波下都維持約 1.0 倍的無改善**——這是判斷實驗是否有效的重要檢查。說明為什麼文獻會建議針對不同頻段使用不同的小波，並討論這種「小波束（wavelet packets of wavelets）」做法在計算成本上的代價。

   **Best-Tree Selection and Wavelet Comparison.** (a) For this article's five damped bursts (90 / 150 / 210 / 270 / 350 Hz), compute the level-3 DWT partition and the full wavelet-packet partition separately, then obtain the best-tree partition with `pywt.WaveletPacket.get_level(3, 'greedy')`. Compare the band edges and the energy shares of the three, and point out which low-energy nodes the best tree discards and which high-energy subdivided nodes it puts in their place. (b) Change `WAVELET` successively to `db2`, `db3`, `db4`, `sym2`, `sym4` and `coif3`, and for each one rerun Case C (target 140 Hz, unwanted 230 Hz), recording the "best-achievable leakage" percentage. Expected: wavelets with few vanishing moments such as `db1` / `db2` / `sym2` leak more, `db4` and above leak less, and `coif3` leaks the least. Then rerun Case A as well and confirm that **the control case stays at roughly 1.0×, i.e. no improvement, under every wavelet** — that is an important check on whether the experiment is valid. Explain why the literature recommends a different wavelet for each frequency band, and discuss what this "wavelet packets of wavelets" approach costs in computational terms.

## 參考文獻 References

- Daubechies, I. *Ten Lectures on Wavelets*. SIAM, 1992. (Foundational text; the paraunitary/orthogonal filter-bank theory)
- Mallat, S. *A Wavelet Tour of Signal Processing: The Sparse Way*. Academic Press, 2009. (Comprehensive wavelet applications; subband decorrelation)
- Donoho, D. L. & Johnstone, I. M. "Ideal spatial adaptation by wavelet shrinkage." *Biometrika*, 81(3):425–455, 1994. (The universal threshold $\sigma\sqrt{2\ln N}$)
- Donoho, D. L. "De-noising by soft-thresholding." *IEEE Transactions on Information Theory*, 41(3):613–627, 1995. (Soft thresholding; bias–variance argument)
- Donoho, D. L. & Langford, J. "Denoising by soft thresholding." *IEEE Transactions on Signal Processing*, 48(8):2004–2014, 2000. (SureShrink: minimax and Stein's unbiased risk estimate)
- Coifman, R. R. & Wickerhauser, M. V. "The wavelet packet transform." *IEEE Transactions on Information Theory*, 38(2):363–377, 1992. (WPD and best-basis selection)
- Strang, G. & Nguyen, T. Q. *Wavelets and Filter Banks*. SIAM, 1996. (Filter-bank derivations, paraunitary systems)
- PyWavelets Documentation. https://pywavelets.readthedocs.io/ (`wavedec`, `waverec`, `threshold`, `WaveletPacket`)
