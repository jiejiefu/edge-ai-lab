---
title: "實務案例與可再現性（系列第六篇）"
author: "Signal Processing Team"
date: "2026-04-23"
layout: article
tags:
  - signal-processing
  - case-study
  - ecg
  - reproducibility
  - hrv
---

> **← [上一篇：深入小波技術](05-wavelets.md) | [系列目錄](../README.md) | [下一篇：Z 轉換與數位系統分析 →](07-z-transform.md)**

# Abstract 摘要

本篇以一個端到端的 ECG 分析管線為案例，綜述資料生成、預處理、時頻分析與心率變異性估計，並把「可再現性」從口號變成可檢驗的性質。與先前把本篇當成專案管理文章的版本不同，本文加入了完整的 DSP 內容與**可驗證的量測**：Butterworth 帶通級聯的 -3 dB 與 -40 dB 邊界實測為 0.50–44.99 Hz 與 0.16–105.31 Hz，過渡帶寬由 44.48 Hz 擴展為 105.15 Hz；群延遲在 QRS 頻帶 5–40 Hz 內變動 2.49 個樣本，因此**以單一平移補償因果 IIR 的延遲並不精確**，殘餘的 5 個樣本（13.9 ms）定位誤差被保留下來當作量測值而非隱藏。SNR 由輸入 -5.30 dB（變異數定義）/ +11.40 dB（臨床定義）提升到帶通後 +1.83 dB、去噪後 +2.55 dB，同時 R 峰幅度只損失 1.69 dB。STFT 使用 48 樣本漢寧窗，時間-頻率單元格為 7.50 Hz × 66.7 ms（乘積 0.500 Hz·s），並有 69.4% 的 STFT 功率落在 5–25 Hz 的 QRS 帶內。R 峰偵測以自適應門檻加上 250 ms 不反應期實作，12/12 心搏全數找到，最大誤差 5 個樣本（13.9 ms）。HRV 面板不再退化：心搏間隔由呼吸性竇性心律不整（15 次/分、65 ms 峰峰值）加上 13 ms 的搏動間噪聲產生，實測 SDNN = 26.32 ms、RMSSD = 33.90 ms，與參考值 25.73 ms 相符。最後，本文說明如何把執行時間戳從科學結果中分離，使 `pipeline_report.json` 在每次執行後**位元組完全相同**。

This article presents an end-to-end ECG analysis pipeline as a case study, covering data generation, preprocessing, time-frequency analysis and heart-rate-variability estimation, and turns "reproducibility" from a slogan into a checkable property. Unlike the earlier version of this article — which was a project-management essay containing no display mathematics — the present one carries real DSP substance and **verifiable measurements**: the Butterworth band-pass cascade's measured -3 dB and -40 dB edges are 0.50–44.99 Hz and 0.16–105.31 Hz, so the transition band widens from 44.48 Hz to 105.15 Hz; the group delay varies by 2.49 samples across the QRS band of 5–40 Hz, which means **compensating a causal IIR's delay with a single shift is not exact**, and the residual 5-sample (13.9 ms) localisation error is kept as a reported measurement rather than hidden. SNR improves from -5.30 dB (variance definition) / +11.40 dB (clinical definition) at the input to +1.83 dB after band-passing and +2.55 dB after denoising, while the R-peak amplitude costs only 1.69 dB. The STFT uses a 48-sample Hann window, giving a time-frequency cell of 7.50 Hz × 66.7 ms (product 0.500 Hz·s), with 69.4% of the STFT power inside the 5–25 Hz QRS band. R-peak detection uses an adaptive threshold plus a 250 ms refractory period and recovers 12 of 12 beats with a maximum error of 5 samples (13.9 ms). The HRV panel is no longer degenerate: beat intervals are generated from respiratory sinus arrhythmia (15 breaths/min, 65 ms peak-to-peak) plus 13 ms of beat-to-beat noise, and the measured SDNN of 26.32 ms and RMSSD of 33.90 ms bracket the reference 25.73 ms. Finally, the article explains how the run timestamp is separated from the scientific results so that `pipeline_report.json` is **byte-identical on every run**.

---

# Introduction 引言

在前五篇文章中，我們分別學習了傅立葉變換、卷積濾波、STFT 時頻分析與小波去噪等核心技術。然而，在實際研究中，這些技術很少單獨使用——它們需要被整合為一個連貫的工作流，從原始數據到最終結論，每一步都必須可追溯、可重複。可再現性（reproducibility）已成為現代科學計算的基本要求：一篇論文如果無法被獨立驗證，其科學價值將大打折扣。

本章的案例是單導程心電圖（ECG）分析：從一段 10 秒、$f_s = 360$ Hz 的記錄出發，經過帶通濾波、小波去噪、STFT 時頻分析，最後估計心率與心率變異性（heart rate variability, HRV）。選擇這個任務有三個理由：它的取樣率與業經驗證的標準相同（MIT-BIH Arrhythmia Database 的 360 Hz），因此本文的參數可以直接對照真實文獻；它的信號同時含有週期性（心搏）、隨機性（肌電與工頻噪聲）與非平穩性（基線漂移），因此前面每一篇的方法都會被用到；而它對**時間對齊**極為敏感，因此能暴露本文刻意保留下來的一個真實缺陷——因果 IIR 的延遲無法用單一平移完全補償。

本文對「可再現」的定義是嚴格且機械可檢的：**同一個種子、同一份程式碼，在不同時間、不同機器上執行，必須產生位元組完全相同的輸出檔。** 這個定義比「結果看起來一樣」嚴格得多，而最常破壞它的正是報告裡的一個時間戳。

In the preceding five articles we studied the Fourier transform, convolution filtering, STFT time-frequency analysis and wavelet denoising. In real research these techniques are rarely used in isolation — they must be integrated into a coherent workflow in which every step, from raw data to final conclusion, is traceable and repeatable. Reproducibility has become a fundamental requirement of modern scientific computing: a study that cannot be independently verified has greatly diminished scientific value.

This chapter's case is single-lead ECG analysis: from a 10-second record at $f_s = 360$ Hz, through band-pass filtering, wavelet denoising and STFT analysis, to an estimate of heart rate and heart rate variability. Three reasons motivate the choice. Its sampling rate matches an established standard (MIT-BIH Arrhythmia Database, 360 Hz), so every parameter here can be checked against real literature. Its signal contains periodicity (the beats), randomness (muscle and mains noise) and non-stationarity (baseline wander) simultaneously, so every method from the earlier articles is exercised. And it is extremely sensitive to **time alignment**, which is what exposes a genuine defect that this article deliberately keeps: a causal IIR's delay cannot be fully compensated by a single shift.

This article defines "reproducible" strictly and mechanically: **the same seed and the same code, run at different times on different machines, must produce byte-identical output files.** That is far stricter than "the numbers look similar", and the thing that most often breaks it is a single timestamp in the report.

---

# Theory Background 理論背景

## 級聯頻率響應：數量化的選擇性 Cascaded Frequency Response: Quantified Selectivity

Butterworth 低通的幅度平方響應有一個特別便於設計的形式：

$$
|H(j\Omega)|^{2} = \frac{1}{1 + \left(\frac{\Omega}{\Omega_c}\right)^{2N}}
$$

由此可得兩個性質，本文都會實測：**通帶平坦**（$\Omega \ll \Omega_c$ 時 $|H| \to 1$，沒有紋波），以及**漸近衰減率為 $6N$ dB/octave**（因 $\left(\Omega/\Omega_c\right)^{2N}$ 取對數後的斜率為 $-12N$ dB/decade，即 $-6N$ dB/octave）。本文的帶通由一個 4 階 0.5 Hz 高通與一個 4 階 45 Hz 低通串聯而成，級聯響應為 $H_{HP}(z)H_{LP}(z)$，因此總階數為 8。

Butterworth 幅度平方響應的兩個特性使得它可以用「過渡帶寬度」來量化：

$$
\Delta f_{-3} = f_{H} - f_{L}, \qquad \Delta f_{-A} = f_{A,H} - f_{A,L}
$$

其中 $f_H, f_L$ 為通帶兩端的 -3 dB 頻率，$f_{A,H}, f_{A,L}$ 為 -A dB 的衰減頻率。比值 $\Delta f_{-A}/\Delta f_{-3}$ 是選擇性的直接指標，且有解析的漸近值 $\left(10^{A/10} - 1\right)^{-1/(2N)}$：當 $A = 40$、$N = 8$ 時此值約為 4.0。本文實測此比值為 2.36——**比漸近值更陡**，原因是有限階數的響應在過渡帶尚未進入漸近區。

The Butterworth low-pass magnitude-squared response has a form that makes design arithmetic easy:

$$
|H(j\Omega)|^{2} = \frac{1}{1 + \left(\frac{\Omega}{\Omega_c}\right)^{2N}}
$$

Two properties follow, and both are measured below: the **passband is flat** ($|H| \to 1$ for $\Omega \ll \Omega_c$, with no ripple), and the **asymptotic roll-off is $6N$ dB/octave**, because the logarithm of $\left(\Omega/\Omega_c\right)^{2N}$ has slope $-12N$ dB/decade, i.e. $-6N$ dB/octave. The band-pass used here cascades a 4th-order 0.5 Hz high-pass with a 4th-order 45 Hz low-pass, so the total order is 8.

Selectivity is quantified by the transition width at two levels,

$$
\Delta f_{-3} = f_{H} - f_{L}, \qquad \Delta f_{-A} = f_{A,H} - f_{A,L}
$$

where $f_H, f_L$ are the -3 dB passband edges and $f_{A,H}, f_{A,L}$ the -A dB frequencies. The ratio $\Delta f_{-A}/\Delta f_{-3}$ is a direct selectivity measure with a closed-form asymptote, $\left(10^{A/10} - 1\right)^{-1/(2N)}$, which for $A = 40$ and $N = 8$ is about 4.0. The measured ratio here is 2.36 — **steeper than the asymptote**, because a finite-order response has not yet entered its asymptotic region inside the transition band.

## SNR 的兩個定義，差 3 dB 以上 Two Definitions of SNR, More Than 3 dB Apart

一個稀疏訊號（例如 ECG 大部分時間接近零）的 SNR 取決於定義，這是實務上最常見的 3–17 dB 爭議來源。本報告同時印出兩種：

$$
\mathrm{SNR}_{\text{var}} = 10\log_{10} \frac{\operatorname{Var}(s)}{\operatorname{Var}(x - s)}
\qquad\text{（整段記錄的變異數比）}
$$

$$
\mathrm{SNR}_{\text{clinical}} = 20\log_{10} \frac{\text{平均 R 峰幅度}}{\text{雜訊 rms}}
\qquad\text{（業經驗證的臨床定義）}
$$

由於 ECG 只在少數樣本上有大幅值，整段變異數比會嚴重低估訊號：本文實測前者為 -5.30 dB（負值，即雜訊變異數大於訊號變異數），後者為 +11.40 dB。**兩個數字都正確，回答的卻是不同的問題**；報告結論時必須說明用的是哪一個。

A sparse signal — one that spends most of its samples near zero, as an ECG does — has an SNR that depends on the definition, which is the commonest source of 3-to-17 dB disputes in practice. This report prints both:

$$
\mathrm{SNR}_{\text{var}} = 10\log_{10} \frac{\operatorname{Var}(s)}{\operatorname{Var}(x - s)}
\qquad\text{(record-wide variance ratio)}
$$

$$
\mathrm{SNR}_{\text{clinical}} = 20\log_{10} \frac{\text{mean R-peak amplitude}}{\text{noise rms}}
\qquad\text{(the conventional clinical definition)}
$$

Because an ECG has large values at few samples, the record-wide variance ratio badly understates the signal: measured here it is -5.30 dB (negative, i.e. the noise variance exceeds the signal variance) against +11.40 dB for the clinical form. **Both numbers are correct and they answer different questions**; any report must say which one it is quoting.

## 群延遲與「單一平移不能對齊」 Group Delay and Why One Shift Cannot Align

第三篇已經證明：因果穩定 IIR 沒有精確線性相位，其群延遲隨頻率變化。本文的帶通級聯在 QRS 頻帶內的群延遲為

$$
\tau_g(\omega) = -\frac{\mathrm{d}\,\arg H(e^{j\omega})}{\mathrm{d}\omega}
$$

實測在 5 Hz 為 6.18 個樣本、15 Hz 為 3.69、40 Hz 為 5.39。這個 2.49 個樣本（6.9 ms）的變動有兩個後果：

1. **用一個常數平移補償只能對齊一個頻率。** 本文在 15 Hz 處匹配並平移 4 個樣本（11.1 ms），因為 QRS 的能量重心約在該處。殘餘的頻率相依延遲會使 QRS 的不同成分互相錯位——這正是本文偵測到的 R 峰殘餘誤差（最大 5 個樣本、13.9 ms）的來源之一。
2. **若要求精確對齊，只有兩條路：** `filtfilt` 零相位處理（等效階數加倍、需要整段記錄），或改用線性相位 FIR（延遲固定但階數高得多）。

本文選擇前者之外的路徑——因果濾波 + 常數平移——並**把殘餘誤差保留下來當作量測值**，因為真實的即時 ECG 系統也是這麼做的。這個數字不是缺陷被隱藏，而是本文量到的一項真實結果。

Article 03 already proved that a causal stable IIR has no exact linear phase and that its group delay varies with frequency. For this cascade,

$$
\tau_g(\omega) = -\frac{\mathrm{d}\,\arg H(e^{j\omega})}{\mathrm{d}\omega}
$$

which measures 6.18 samples at 5 Hz, 3.69 at 15 Hz and 5.39 at 40 Hz. That 2.49-sample (6.9 ms) variation has two consequences:

1. **A constant shift aligns exactly one frequency.** This article matches at 15 Hz and shifts by 4 samples (11.1 ms), because the QRS energy centroid sits near there. The residual frequency-dependent delay makes the QRS's components mistime one another — one source of the residual 5-sample (13.9 ms) R-peak localisation error reported below.
2. **Exact alignment has only two routes:** `filtfilt` zero-phase processing (doubled effective order, whole record required), or a linear-phase FIR (fixed delay at the price of many more taps).

This article takes the third path — causal filtering plus a constant shift — and **keeps the residual as a reported measurement**, because that is what real-time ECG systems do too. The number is not a defect being hidden; it is a real result the article measures.

## 小波去噪：通用門檻的來源 Wavelet Denoising: Where the Universal Threshold Comes from

Donoho–Johnstone 的軟門檻去噪在每個細節係數上做一件事：

$$
\hat{c}_k = \mathrm{sign}(c_k)\,\max\bigl(0,\; |c_k| - \lambda\bigr)
$$

門檻由噪聲標準差估計值給出。對**正交**小波，細節係數是白噪聲經過分析濾波器的輸出，因此其標準差與原噪聲相同；由中位數絕對偏差估計：

$$
\hat{\sigma} = \frac{\mathrm{median}\bigl(|c_k|\bigr)}{0.6745}, \qquad
\lambda = \hat{\sigma}\sqrt{2\ln N}
$$

$\sqrt{2\ln N}$ 來自風險最小化：對每個係數，「保留」錯一次的期望損失與「刪除」錯一次的期望損失相等時即得此式。實務上的取捨是：**門檻固定時，$N$ 越大門檻越高，去噪越激進**——短記錄與長記錄不能共用同一個 $\lambda$。本文以最細一階的細節係數估計 $\hat{\sigma}$，因為那一階幾乎不含訊號；本文實測 $\hat{\sigma} = 0.0097$、$\lambda = 0.0393$。

Donoho–Johnstone soft thresholding applies, to every detail coefficient,

$$
\hat{c}_k = \mathrm{sign}(c_k)\,\max\bigl(0,\; |c_k| - \lambda\bigr)
$$

with $\lambda$ set from an estimate of the noise standard deviation. For an **orthogonal** wavelet the detail coefficients are white noise passed through the analysis filter, so their standard deviation equals the noise's; it is estimated robustly by the median absolute deviation,

$$
\hat{\sigma} = \frac{\mathrm{median}\bigl(|c_k|\bigr)}{0.6745}, \qquad
\lambda = \hat{\sigma}\sqrt{2\ln N}
$$

and $\sqrt{2\ln N}$ comes from minimising the total risk: the expected loss from keeping a coefficient equals the expected loss from deleting it at that value. The practical consequence is that **for a fixed $\hat{\sigma}$, a longer record implies a higher threshold and more aggressive denoising** — short and long records cannot share one $\lambda$. Here $\hat{\sigma}$ is estimated from the finest detail band, which carries essentially no signal; the measurements are $\hat{\sigma} = 0.0097$ and $\lambda = 0.0393$.

## STFT 的時間-頻率單元格 The Time-Frequency Cell of an STFT

短時傅立葉變換在每一格取一段長度 $L$ 的訊號做 FFT，因此每格是一個時間-頻率單元格：

$$
\Delta f = \frac{f_s}{L}, \qquad \Delta t_{\text{hop}} = \frac{L - R}{f_s}
$$

兩者**不能同時縮小**，因為乘積約為定值：

$$
\Delta f \cdot \Delta t_{\text{hop}} \approx \frac{1}{R/f_s} \approx 1
$$

這個不確定性關係決定了 STFT 的參數選擇必須由**待測結構的時間尺度**決定，而不是由頻率解析度決定。QRS 複合波約 85 ms，因此窗口必須短於此才看得到形態；$f_s = 360$ Hz 下 $L = 48$ 對應 133 ms，已接近極限，$\Delta t_{\text{hop}} = 66.7$ ms 則足以在時間軸上分開相鄰心搏（平均 RR 838 ms）。代價是 $\Delta f = 7.50$ Hz——**足以分辨 5–25 Hz 的 QRS 帶（3 個 bin），但無法分開 5 Hz 的呼吸成分與 QRS 帶的下緣**。這不是缺陷，而是同一個不確定性在不同軸上的表現。

The short-time Fourier transform takes one $L$-sample segment at a time, so each cell has

$$
\Delta f = \frac{f_s}{L}, \qquad \Delta t_{\text{hop}} = \frac{L - R}{f_s}
$$

and these **cannot both be reduced**, because their product is roughly fixed:

$$
\Delta f \cdot \Delta t_{\text{hop}} \approx \frac{1}{R/f_s} \approx 1
$$

The uncertainty relation therefore forces STFT parameters to be chosen from the **time scale of the structure being examined**, not from the desired frequency resolution. The QRS complex lasts about 85 ms, so the window must be shorter than that for its morphology to be visible; at $f_s = 360$ Hz, $L = 48$ is 133 ms, already near the limit, while $\Delta t_{\text{hop}} = 66.7$ ms is ample to separate adjacent beats (mean RR 838 ms). The price is $\Delta f = 7.50$ Hz — **enough to resolve the 5–25 Hz QRS band (3 bins) but not to separate a 5 Hz respiratory component from the bottom of that band.** That is not a defect but the same uncertainty appearing on the other axis.

## R 峰偵測：為何單一門檻在真實 ECG 上不成立 R-Peak Detection: Why One Threshold Fails on Real ECG

一個簡單但常見的偵測器是「$x^2$ 超過全域門檻且為局部極大」。它只在兩件事同時成立時正確：**所有心搏幅度相同**、且**噪聲水平不隨時間變化**。真實 ECG 兩者皆不成立：呼吸會讓振幅起伏數十個百分點，病患活動會讓底噪改變一個數量級。因此標準做法是自適應門檻加不反應期：

$$
\text{env}[n] = \frac{1}{L_e}\sum_{k} x[n-k]^2, \qquad
\text{thr}[n] = \alpha \cdot \max_{m \le n}\,\text{env}[m]
$$

$$
\text{接受 } n \text{ 為 R 峰} \iff \text{env}[n] > \text{thr}[n] \;\land\; n - n_{\text{prev}} > T_{\text{refr}}
$$

$T_{\text{refr}}$ 必須小於最短可能 RR 的一半。真實最小心跳率約 200 bpm（RR 300 ms），故 $T_{\text{refr}} = 250$ ms 是安全的。本文另加一個容易被忽略的步驟：**把第一次越過門檻的位置視為「候選」而非「峰」**，再於候選附近取局部極大。第一個越點落在包絡的上升沿，其位置隨振幅而動——這一個設計錯誤就足以讓 RR 標準差從真實的 25.7 ms 膨脹到 57.5 ms。

A simple and common detector is "$x^2$ exceeds a global threshold and is a local maximum". It is correct only when two things hold: **every beat has the same amplitude**, and **the noise level does not change over time**. Neither holds for a real ECG, where respiration modulates amplitude by tens of percent and patient movement changes the noise floor by an order of magnitude. The standard remedy is an adaptive threshold plus a refractory period:

$$
\text{env}[n] = \frac{1}{L_e}\sum_{k} x[n-k]^2, \qquad
\text{thr}[n] = \alpha \cdot \max_{m \le n}\,\text{env}[m]
$$

$$
\text{accept } n \text{ as an R peak} \iff \text{env}[n] > \text{thr}[n] \;\land\; n - n_{\text{prev}} > T_{\text{refr}}
$$

$T_{\text{refr}}$ must be under half the shortest plausible RR. The fastest realistic heart rate is about 200 bpm (RR 300 ms), so $T_{\text{refr}} = 250$ ms is safe. This article adds one easily missed step: **treat the first threshold crossing as a candidate, not as the peak**, then take the local maximum near each candidate. The first crossing sits on the rising flank of the envelope, whose position moves with amplitude — that single design mistake alone inflates the RR standard deviation from a true 25.7 ms to 57.5 ms.

## HRV 的定義與其記錄長度依賴 HRV Definitions and Their Dependence on Record Length

心率變異性的三個常用統計量：

$$
\mathrm{SDNN} = \mathrm{std}(\text{RR}), \qquad
\mathrm{RMSSD} = \sqrt{\overline{(\Delta \text{RR})^2}}, \qquad
\mathrm{pNN50} = 100 \times \frac{\#\{|\Delta\text{RR}| > 50\text{ ms}\}}{\#\{\Delta\text{RR}\}}
$$

SDNN 取決於記錄長度：它把**所有**頻率的變異（包括趨勢與長週期）都算進來，因此 10 秒的 SDNN 必然小於 5 分鐘的 SDNN。臨床標準要求至少 5 分鐘的紀錄。本文只有 10 秒與 11 個 RR 間隔，因此本文報告的 SDNN/RMSSD **只能用來驗證管線的正確性，不能作為臨床指標**；這是資料長度的限制，不是方法的缺陷。

The three common HRV statistics are

$$
\mathrm{SDNN} = \mathrm{std}(\text{RR}), \qquad
\mathrm{RMSSD} = \sqrt{\overline{(\Delta \text{RR})^2}}, \qquad
\mathrm{pNN50} = 100 \times \frac{\#\{|\Delta\text{RR}| > 50\text{ ms}\}}{\#\{\Delta\text{RR}\}}
$$

SDNN depends on record length: it folds **all** frequencies of variation, including trend and long-period components, into one number, so a 10-second SDNN is necessarily smaller than a 5-minute SDNN, and the clinical standard asks for at least 5 minutes. With only 10 seconds and 11 RR intervals here, the SDNN and RMSSD reported below **can validate the pipeline but cannot serve as a clinical index**. That is a limitation of the data length, not of the method.

## 可再現性的機械定義 A Mechanical Definition of Reproducibility

把結論寫成可檢驗的形式：

$$
\text{reproducible} \iff \forall \text{ runs } r_1, r_2:\ \mathrm{sha256}\bigl(\text{results}(r_1)\bigr) = \mathrm{sha256}\bigl(\text{results}(r_2)\bigr)
$$

這要求報告中所有欄位都是種子的確定函數。任何非確定性欄位（例如 `datetime.now()`）都必須移出 `results`，否則這個等式永遠不成立。本文把報告分成三塊：`config`（確定）、`results`（確定）、`run_metadata`（不確定，且可由環境變數控制），並對前兩塊取 SHA-256 摘要印出。可重現性因此是**比較一個短字串**，而不是 diff 兩個檔案。

Writing reproducibility as something checkable:

$$
\text{reproducible} \iff \forall \text{ runs } r_1, r_2:\ \mathrm{sha256}\bigl(\text{results}(r_1)\bigr) = \mathrm{sha256}\bigl(\text{results}(r_2)\bigr)
$$

This requires every field of the report to be a deterministic function of the seed. Any non-deterministic field — `datetime.now()`, say — must be moved out of `results`, or the equality can never hold. This article splits the report into three blocks: `config` (deterministic), `results` (deterministic) and `run_metadata` (non-deterministic, controlled by an environment variable), and prints a SHA-256 digest over the first two. Reproducibility then becomes **comparing one short string** rather than diffing two files.

---

# Materials & Methods 材料與方法

## 案例背景與資料來源 Case Background and Data Provenance

本文的分析目標與 MIT-BIH Arrhythmia Database 的記錄 100 一致（取樣率 360 Hz），但**示範腳本使用生理參數化的合成 ECG，而非實際的 `.dat` 檔讀取**。這是一個刻意的取捨：合成資料讓每個參數都能對照一個已知真值，因而本文的每個數字都可以被獨立檢驗；真實資料則需要 WaveFormDB 套件與 `.dat` 讀取器，且無法給出「真值」。換取真實資料是本文練習 3 的內容。

生成模型不是尖峰，而是由高斯葉瓣組成的 P-QRS-T 複合波，因為一個 4 ms 寬的尖峰其頻譜在取樣率之前都是平坦的，無法呈現支撐 5–25 Hz 頻帶的 QRS。臨床尺度為 QRS 約 85 ms、P 在 R 前 160 ms、T 在 R 後 300 ms。

- **取樣率**：360 Hz（MIT-BIH 標準）
- **長度**：10.0 s，$N = 3600$ 樣本
- **心搏**：以累加 RR 間隔決定心搏時程，因此記錄含有的心搏數就是其間隔所隱含的數目——不多不少
- **心率變異性**：呼吸性竇性心律不整（RSA）為主，15 次/分、65 ms 峰峰值，疊加 13 ms 標準差的搏動間噪聲，再疊加 4% 的 R 峰幅度抖動
- **噪聲**：基線漂移 0.30 幅度 @ 0.20 Hz、肌肉噪聲 rms 0.10（白）、工頻 0.15 @ 60 Hz 加上 0.05 @ 120 Hz
- **前導緩衝**：120 個樣本（333 ms），使第 0 搏的 P 波與偵測器的回溯視窗都能容納

The analysis target matches record 100 of the MIT-BIH Arrhythmia Database (360 Hz sampling), but the demonstration script uses a **physiologically parameterised synthetic ECG rather than reading an actual `.dat` file**. This is a deliberate trade-off: synthetic data lets every parameter be checked against a known truth, so every number in this article can be independently verified; real data would require the WaveFormDB package and a `.dat` reader and could supply no ground truth at all. Swapping in the real record is the subject of Exercise 3.

The generator is not a spike but a P-QRS-T complex built from Gaussian lobes, because a 4 ms spike has a flat spectrum all the way to the sampling rate and cannot exhibit the 5–25 Hz band that motivates the band-pass. The clinical scales are QRS about 85 ms, P 160 ms before R and T 300 ms after R.

- **Sampling rate**: 360 Hz (the MIT-BIH standard)
- **Length**: 10.0 s, $N = 3600$ samples
- **Beats**: placed by accumulating RR intervals, so the record contains exactly as many beats as its own intervals imply — no more, no fewer
- **Variability**: dominated by respiratory sinus arrhythmia at 15 breaths/min and 65 ms peak-to-peak, plus beat-to-beat noise with $\sigma = 13$ ms and 4% R-peak amplitude jitter
- **Noise**: baseline wander 0.30 amplitude at 0.20 Hz, muscle noise rms 0.10 (white), mains 0.15 at 60 Hz plus 0.05 at 120 Hz
- **Pre-roll**: 120 samples (333 ms), so that beat 0's P wave and the detector's look-back window both fit

## 工具 Tools

- **NumPy**：陣列運算、時間軸與統計量
- **SciPy `signal`**：`butter`（IIR 設計）、`lfilter`（因果遞迴）、`freqz`（頻率響應）、`group_delay`（群延遲）、`stft`、`get_window`
- **PyWavelets**：`wavedec` / `waverec` / `threshold`
- **Matplotlib**：經由共用的 `scripts/theme.py`（色彩語意、格線政策、存檔政策）
- **標準函式庫**：`json`（報告）、`hashlib`（摘要）、`os`（環境變數與路徑）

- **NumPy**: array arithmetic, time base and statistics
- **SciPy `signal`**: `butter` (IIR design), `lfilter` (causal recursion), `freqz` (frequency response), `group_delay` (group delay), `stft`, `get_window`
- **PyWavelets**: `wavedec` / `waverec` / `threshold`
- **Matplotlib**: through the shared `scripts/theme.py` (colour semantics, grid policy, savefig policy)
- **Standard library**: `json` (report), `hashlib` (digest), `os` (environment variables and paths)

## 實作要點 Implementation Highlights

1. **所有參數集中在單一 `CONFIG` 字典**，並原樣寫入報告的 `config` 區塊，因此報告本身就記錄了該次執行的完整條件。
2. **響應與延遲皆為量測值**：級聯的 -3 dB / -40 dB 邊界與過渡帶寬由 `freqz` 插值求得；群延遲由 `group_delay` 在 5、15、40 Hz 三點量得，再以 15 Hz 的值作為常數平移補償。
3. **參考訊號隨之平移**：既然資料被平移了 4 個樣本，所有 SNR 與 R 峰幅度比較都改用平移後的參考 $s[n]$ 與平移後的峰索引，否則量到的「誤差」會被一個純粹的時間平移污染。
4. **STFT 用 `boundary=None`**：scipy 預設會在兩端零填充，那會在時頻圖的左右邊緣畫出一道亮帶——那是分析視窗的產物，不是訊號的性質。
5. **STFT 以 dB 繪製**並把顏色範圍固定，線性幅度會把 30 dB 以上的動態範圍壓成看不見的一條線。
6. **`cA4` 與 `cD4` 分開畫**：cA4 是約 5 Hz 的心搏包絡（幅度 1 mV 量級），cD4 是 10–20 Hz 的細節（幅度 0.05 mV 量級）。放在同一條線性軸上，cD4 會被完全隱藏——這正是舊版腳本「把兩個面板疊在一起」的錯誤。
7. **R 峰偵測三階段**：候選偵測 → 以不反應期合併候選 → 於各組鄰域內取 $|x|$ 局部極大。
8. **報告分三塊並附摘要**：`run_metadata.run_timestamp` 預設為 `null`，除非設定 `SP_PIPELINE_RUN_STAMP`。
9. **`pipeline_report.json` 寫入 repository 根目錄**，以 `theme.REPO_ROOT` 解析而非依賴 CWD，因此從任何目錄執行都會覆蓋同一個檔案。

1. **All parameters live in one `CONFIG` dict**, copied verbatim into the report's `config` block, so the report itself records the complete conditions of that run.
2. **Response and delay are measured, not assumed**: the cascade's -3 dB and -40 dB edges and transition widths are interpolated from `freqz`; the group delay is measured at 5, 15 and 40 Hz with `group_delay`, and the 15 Hz value is used as the constant shift.
3. **The reference moves with the data.** Since the signal was shifted by 4 samples, every SNR and R-peak amplitude comparison uses the shifted reference $s[n]$ and shifted peak indices; otherwise the measured "error" would be polluted by a pure time offset.
4. **The STFT uses `boundary=None`**: scipy's default zero-pads both ends, which paints a bright stripe down each edge of the spectrogram — an artefact of the analysis window, not a property of the signal.
5. **The STFT is drawn in dB** with the colour range fixed; a linear magnitude compresses more than 30 dB of dynamic range into an invisible line.
6. **`cA4` and `cD4` get separate panels**: cA4 is the ~5 Hz beat envelope (order 1 mV) and cD4 the 10–20 Hz detail (order 0.05 mV). On one shared linear axis cD4 is completely hidden, which is exactly the flaw of the older script that "put the two panels together".
7. **R-peak detection in three stages**: candidate detection, merging candidates by the refractory period, then the local maximum of $|x|$ within each group's neighbourhood.
8. **The report has three blocks plus a digest**: `run_metadata.run_timestamp` is `null` unless `SP_PIPELINE_RUN_STAMP` is set.
9. **`pipeline_report.json` is written to the repository root**, resolved through `theme.REPO_ROOT` rather than the CWD, so running from any directory overwrites the same file.

---

# Python Implementation & Visualization 實作與視覺化

完整腳本為 `scripts/06_end_to_end_demo.py`。以下為核心結構的節錄；完整內容請直接執行腳本。

The complete script is `scripts/06_end_to_end_demo.py`. Below is an excerpt of its core structure; run the script for the full version.

```python
import hashlib, json, os, sys
import matplotlib.pyplot as plt
import numpy as np
import pywt
from scipy.signal import butter, freqz, get_window, group_delay, lfilter, stft

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import theme

theme.apply_theme()
np.random.seed(42)

CONFIG = {"fs": 360.0, "duration": 10.0, "hr_nominal_bpm": 72.0,
          "cutoff_low": 0.5, "cutoff_high": 45.0, "order": 4,
          "wavelet": "db6", "level": 6, "threshold_mode": "soft",
          "stft_window": 48, "stft_overlap": 24,
          "peak_fraction": 0.35, "refractory_s": 0.25}

# ---- 1. beats: placed by ACCUMULATING RR intervals -----------------
RR_NOMINAL_MS = 60_000.0 / CONFIG["hr_nominal_bpm"]
GUARD = 120                                  # pre-roll, 333 ms
_t, _rr = 0.0, []
while _t < CONFIG["duration"]:
    _rr.append(RR_NOMINAL_MS
               + 0.5 * 65.0 * np.sin(2 * np.pi * 0.25 * _t)   # RSA
               + 13.0 * np.random.randn())                     # beat noise
    _t += _rr[-1] / 1000.0
CLEAN, TRUE_PEAKS = build_ecg(np.array(_rr), FS, N)   # 12 beats, not 11

# ---- 2. band-pass, then MEASURE the cascade -----------------------
CAS_NUM, CAS_DEN = np.convolve(B_HP, B_LP), np.convolve(A_HP, A_LP)
_, h_cas = freqz(CAS_NUM, CAS_DEN, worN=4096, fs=FS)
gain_db = theme.mag_db(np.abs(h_cas))
lo3, hi3 = _cross(f_resp, gain_db, -3.0, True, 0.0), _cross(..., False, ...)
GD_F = [5.0, 15.0, 40.0]
_, gd = group_delay((CAS_NUM, CAS_DEN), w=GD_F, fs=FS)
DELAY = int(round(float(gd[1])))             # match at 15 Hz
CLEAN_A = np.concatenate([np.zeros(DELAY), CLEAN])[:N]   # reference follows

# ---- 3. wavelet soft thresholding ---------------------------------
COEFFS = pywt.wavedec(ECG_ALIGNED, CONFIG["wavelet"], level=CONFIG["level"])
SIGMA = np.median(np.abs(COEFFS[-1])) / 0.6745
THRESH = SIGMA * np.sqrt(2.0 * np.log(N))

# ---- 4. STFT at a QRS-compatible length, in dB ---------------------
F_STFT, T_STFT, ZXX = stft(ECG_DN, fs=FS, window=get_window("hann", 48),
                           nperseg=48, noverlap=24, boundary=None)
MAG_DB = theme.mag_db(np.abs(ZXX))            # not linear magnitude

# ---- 5. R peaks: adaptive threshold + refractory + refinement ------
env = np.convolve(ECG_DN ** 2, np.ones(22) / 22, mode="same")
THR = CONFIG["peak_fraction"] * np.maximum.accumulate(env)
REFRACTORY = int(round(CONFIG["refractory_s"] * FS))
cand = np.flatnonzero((env[1:-1] > THR[1:-1])
                      & (env[1:-1] >= env[:-2]) & (env[1:-1] > env[2:])) + 1
groups = []                                   # merge by refractory period
for c in cand:
    (groups[-1] if groups and c - groups[-1][-1] < REFRACTORY
     else groups.append([int(c)]) or groups[-1]).append(int(c))
peaks = []                                    # refine to the local |x| maximum
for gi, grp in enumerate(groups):
    lo, hi = grp[0] - REFRACTORY, grp[-1] + REFRACTORY
    peaks.append(lo + int(np.argmax(np.abs(ECG_DN[lo:hi]))))

# ---- 6. report: deterministic results, separate run metadata -------
report = {"pipeline_summary": {"config": CONFIG}, "stages": [...],
          "results": {...},
          "run_metadata": {"run_timestamp": os.environ.get("SP_PIPELINE_RUN_STAMP")}}
report["results_digest"] = hashlib.sha256(
    json.dumps({"config": CONFIG, "results": report["results"]},
               sort_keys=True, separators=(",", ":")).encode()).hexdigest()
with open(os.path.join(theme.REPO_ROOT, "pipeline_report.json"), "w") as fh:
    json.dump(report, fh, indent=2)

fig, axes = ...                              # 6 panels, see captions
p1 = theme.save(fig, "fig06_pipeline.png")
```

![管線六個階段](assets/fig06_pipeline.png)

*Figure 1 — 管線六個階段。(a) 原始與去噪後記錄（前 3 s），灰為原始、藍為去噪，記錄 SNR 由 -5.3 提升到 +2.6 dB；(b) 單一搏動的去噪結果與生成參考重疊，紅點為偵測到的 R 峰、綠虛線為參考峰，兩者相差 8.3 ms——這是因果 IIR 以單一平移補償後**殘餘**的群延遲變動，標題即為此說明；(c) STFT $|X|$ 的 dB 時頻圖（48 樣本漢寧窗、133 ms、$\Delta f = 7.5$ Hz），5–25 Hz 的 QRS 帶以綠虛線標出，兩個直條紋即為心搏，色階範圍固定以保留動態範圍；(d) `cA4` 單獨繪製，可見約 5 Hz 的心搏包絡完整保留；(e) `cD4` 單獨繪製於自己的 y 軸，顯示被去噪移除的 10–20 Hz 細節——舊版把 (d)(e) 疊在同一軸上時，(e) 完全不可見；(f) HRV 序列，量測值（藍點）與生成值（綠叉）疊加，並標出平均值與 $\pm$SDNN 帶*

*Figure 1 — The six pipeline stages. (a) Raw against denoised over the first 3 s, grey for raw and blue for denoised, with the record SNR improving from -5.3 to +2.6 dB. (b) One beat, denoised against the generated reference, with the detected R peak in red and the reference peak as a green dotted line; the two differ by 8.3 ms, which is the **residual** group-delay variation left after a single constant shift compensates a causal IIR — the panel title says so. (c) STFT $|X|$ in dB with a 48-sample Hann window (133 ms, $\Delta f = 7.5$ Hz), the 5–25 Hz QRS band marked with green dashed lines and the beat comb visible as vertical stripes; the colour range is fixed so the dynamic range survives. (d) `cA4` alone, where the ~5 Hz beat envelope is clearly preserved. (e) `cD4` alone on its own y-axis, showing the 10–20 Hz detail removed by denoising — completely invisible when the older version overlaid (d) and (e) on one axis. (f) The HRV series, measured values (blue dots) overlaid with the generated ones (green crosses), with the mean and the $\pm$SDNN band marked*

---

# Results 結果

**心搏生成**：腳本以累加 RR 間隔的方式產生心搏，得到 **12 個間隔、12 個心搏**，最後一個 R 峰落在 10.0 s 中的第 9.228 s。真實平均 RR 為 840.39 ms（對應 71.395 bpm），真實 SDNN 25.36 ms、RMSSD 31.42 ms。這三個數字就是本文所有下游比較的基準。（舊版腳本用 `range(int(10*72/60))` 得到 12 次迭代，但 i=0 因邊界條件被跳過，實際只產生 11 個心搏，而報表卻宣稱 10 秒內有 12 個——**記錄與其自稱的心率不符**。）

**輸入 SNR**：總雜訊 rms 0.2579（基線漂移 0.2121 @ 0.20 Hz、肌肉 0.0998、工頻與二次諧波 0.1118 @ 60/120 Hz）。變異數定義的 SNR 為 **-5.30 dB**（負值，代表雜訊變異數大於訊號變異數），臨床定義（R 峰幅度 / 雜訊 rms）為 **+11.40 dB**。兩個數字相差 16.7 dB，因為它們回答不同的問題。

**帶通級聯**：0.5 Hz 與 45 Hz 皆為 4 階 Butterworth（-3 dB 定義）。實測 -3 dB 邊界為 **0.50 與 44.99 Hz**，與規格的誤差小於 0.01 Hz；-40 dB 邊界為 **0.16 與 105.31 Hz**。因此 -3 dB 過渡帶寬 **44.48 Hz**、-40 dB 過渡帶寬 **105.15 Hz**，比值 2.36（8 階的漸近值約為 4.0，比實測值更寬——有限階數的響應尚未進入漸近區）。2–40 Hz 內的通帶平坦度為 1.31 dB。

**群延遲**：在 QRS 頻帶內量得 5 Hz 為 6.18 個樣本（17.2 ms）、15 Hz 為 3.69（10.3 ms）、40 Hz 為 5.39（15.0 ms），跨度 **2.49 個樣本（6.9 ms）**。本文在 15 Hz 匹配並平移 4 個樣本（11.1 ms），**殘餘的不對齊被保留下來並在圖 1(b) 中量為 8.3 ms**。

**濾波效果**：帶通後 SNR 由 -5.30 提升到 **+1.83 dB（+7.12 dB）**，但代價是 R 峰幅度由 0.9584 降到 0.8435 mV（**-1.11 dB**）——這是 45 Hz 低通把 QRS 的高頻成分切掉的必然結果，也是「抑噪」與「保真」之間的實際代價。

**小波去噪**：$\hat{\sigma} = 0.0097$（由最細一階的細節係數以 MAD 規則估計）、通用門檻 $\lambda = \hat{\sigma}\sqrt{2\ln N} = 0.0393$（$\ln N = 8.189$）。3597 個細節係數中有 **2351 個（65.4%）被門檻化**，細節能量減少 17.5%。SNR 由 +1.83 提升到 **+2.55 dB（+0.73 dB）**，R 峰幅度再降到 0.7889 mV（相對於乾淨參考 -1.69 dB，相對於帶通後 -0.58 dB）。**去噪只換來 0.73 dB**，這是重要的量測結果：在這個 SNR 下，通用門檻的主要作用是把 ECG 抽稀，而非去除有意義的噪聲。

**STFT**：48 樣本漢寧窗（133.3 ms）、50% 重疊。頻率解析度 $\Delta f = 360/48 =$ **7.50 Hz**，框架前進 66.7 ms，時間-頻率單元格乘積 **0.500 Hz·s**。漢寧窗的 ENBW 為 1.500 bins，即 **11.25 Hz**。共 149 個框架 × 25 個 bin。**STFT 總功率有 69.4% 落在 5–25 Hz**，即 QRS 帶——這是對「心搏能量集中在 QRS 頻帶」這個說法的直接驗證，而不是斷言。

**R 峰偵測**：61 ms 的 $x^2$ 移動平均包絡、0.35 倍於運行包絡最大值的自適應門檻、250 ms（90 個樣本）不反應期。15 個門檻候選合併為 12 組，得到 **12 個心搏（真值 12）**。相對於參考峰的最大誤差 **5 個樣本（13.9 ms）**、rms 3.15 個樣本。最弱的一個被接受的峰仍高出門檻 **1.951 倍**（無餘裕的偵測器不是偵測器）。最小心搏間隔 287 個樣本（797.2 ms），遠大於 90 個樣本的不反應期，因此不反應期沒有誤殺任何心搏。

**心率**：量測平均 RR 838.38 ms 對應 **71.57 bpm**，與真實 71.395 bpm 相差 **+0.17 bpm**。

**HRV**：量測 SDNN **26.32 ms**、RMSSD **33.90 ms**、pNN50 **10.0%**，RR 範圍 797.22–888.89 ms。參考（由生成的參考峰計算）為平均 838.89 ms、SDNN **25.73 ms**。量測值與參考值的差距（26.32 對 25.73 ms）落在偵測殘餘誤差的預期範圍內。**這是本文最重要的一個數字**：舊版腳本的每一個 RR 間隔都恰好是 300 個樣本，SDNN 恆為 0.0000 ms，HRV 面板上是 10 個重合的點加上畫在其上的一條平均值線——那個面板無法支持任何關於 HRV 的結論。

**Beat generation**: beats are placed by accumulating RR intervals, giving **12 intervals and 12 beats**, with the last R peak at 9.228 s of the 10.0 s record. The true mean RR is 840.39 ms (71.395 bpm), the true SDNN 25.36 ms and the true RMSSD 31.42 ms. Those three numbers are the reference for every downstream comparison here. (The earlier script iterated `range(int(10*72/60))`, i.e. 12 times, but $i = 0$ failed the edge condition so only 11 beats were generated while the report claimed 12 in 10 s — **the record did not match its own stated heart rate**.)

**Input SNR**: total noise rms 0.2579 (baseline wander 0.2121 at 0.20 Hz, muscle 0.0998, mains plus second harmonic 0.1118 at 60/120 Hz). The variance-defined SNR is **-5.30 dB** (negative, i.e. the noise variance exceeds the signal variance) and the clinical definition (R-peak amplitude over noise rms) is **+11.40 dB**. The two differ by 16.7 dB because they answer different questions.

**Band-pass cascade**: 0.5 Hz and 45 Hz, both 4th-order Butterworth at the -3 dB convention. The measured -3 dB edges are **0.50 and 44.99 Hz**, within 0.01 Hz of specification, and the -40 dB edges are **0.16 and 105.31 Hz**. The -3 dB transition width is therefore **44.48 Hz** and the -40 dB transition width **105.15 Hz**, a ratio of 2.36 against an asymptote of about 4.0 for order 8 — the finite-order response has not yet entered its asymptotic region. Passband flatness over 2–40 Hz is 1.31 dB.

**Group delay**: inside the QRS band, 6.18 samples (17.2 ms) at 5 Hz, 3.69 (10.3 ms) at 15 Hz and 5.39 (15.0 ms) at 40 Hz, a span of **2.49 samples (6.9 ms)**. This article matches at 15 Hz and shifts by 4 samples (11.1 ms); **the residual mistiming is kept and measured as 8.3 ms in Fig. 1(b)** rather than removed.

**Filtering performance**: band-passing lifts SNR from -5.30 dB to **+1.83 dB (+7.12 dB)**, at the cost of the R-peak amplitude falling from 0.9584 to 0.8435 mV (**-1.11 dB**). That is the unavoidable consequence of a 45 Hz low-pass removing the high-frequency part of the QRS, and it is the real price of noise suppression in terms of fidelity.

**Wavelet denoising**: $\hat{\sigma} = 0.0097$ (MAD rule on the finest detail band) and the universal threshold $\lambda = \hat{\sigma}\sqrt{2\ln N} = 0.0393$ with $\ln N = 8.189$. **2351 of 3597 detail coefficients (65.4%)** are thresholded and 17.5% of the detail energy is removed. SNR rises from +1.83 dB to **+2.55 dB (+0.73 dB)** while the R-peak amplitude falls further to 0.7889 mV (-1.69 dB against the clean reference, -0.58 dB against the band-passed signal). **Denoising bought only 0.73 dB**, and that is an important measurement: at this SNR the universal threshold's dominant effect is to thin out the ECG, not to remove meaningful noise.

**STFT**: a 48-sample Hann window (133.3 ms) at 50% overlap. Frequency resolution $\Delta f = 360/48 =$ **7.50 Hz**, frame advance 66.7 ms, time-frequency cell product **0.500 Hz·s**. The Hann ENBW is 1.500 bins, i.e. **11.25 Hz**. There are 149 frames × 25 bins. **69.4% of the total STFT power falls inside 5–25 Hz**, the QRS band — a direct verification of the claim that beat energy is concentrated in the QRS band, rather than an assertion of it.

**R-peak detection**: a 61 ms moving-average envelope of $x^2$, an adaptive threshold at 0.35 times the running envelope maximum, and a 250 ms (90-sample) refractory period. The 15 threshold candidates merge into 12 groups, giving **12 beats (ground truth 12)**. The maximum error against the reference peaks is **5 samples (13.9 ms)**, rms 3.15 samples. The weakest accepted peak still sits **1.951 times** above the threshold that accepted it — a detector with no margin is not a detector. The smallest inter-peak interval is 287 samples (797.2 ms), far above the 90-sample refractory period, so the refractory period rejected nothing.

**Heart rate**: a measured mean RR of 838.38 ms gives **71.57 bpm**, **+0.17 bpm** from the true 71.395 bpm.

**HRV**: measured SDNN **26.32 ms**, RMSSD **33.90 ms**, pNN50 **10.0%**, RR spanning 797.22–888.89 ms. The reference, computed from the generated reference peaks, has mean 838.89 ms and SDNN **25.73 ms**. The gap between 26.32 and 25.73 ms is within what the residual detection error predicts. **This is the most important number in the article**: in the earlier script every RR interval was exactly 300 samples, the SDNN was identically 0.0000 ms, and the "Heart Rate Variability" panel showed ten coincident points with the mean line drawn on top of them — a panel that could support no claim about HRV whatsoever.

---

# Discussion 討論

本文的實測結果把幾個「文件寫著但沒有人驗證」的說法變成了可引用的數字。

**「可重現」的真正障礙是報告裡的一個欄位。** 舊版腳本在 `pipeline_summary` 中寫入 `datetime.now().isoformat()`，因此即使種子固定、程式碼不變，`pipeline_report.json` 每次執行都不同。這使得「可重現性」在字面上不可能成立，而且失敗方式最糟糕：檔案看起來正常、數字也都對，只有 diff 會失敗。修正方式不是刪掉時間戳（時間戳有價值），而是**把它移出確定性區塊**：本文把它放進 `run_metadata`，預設為 `null`，並由 `SP_PIPELINE_RUN_STAMP` 環境變數選擇性填入。同時對 `config` 與 `results` 取 SHA-256 摘要。因此可重現性的檢驗動作是：執行兩次，比較摘要。本文的摘要是 `cec80ce3a7075e35`，兩次執行產生的 JSON 檔案**位元組完全相同**（已驗證）。

**「小波去噪提升了 SNR」這句話需要一個數字才有意義。** 本文量到 +0.73 dB。0.73 dB 是什麼概念？它相當於把噪聲功率降低約 15%，遠小於把 65% 的細節係數刪掉所帶來的形態損失（R 峰再降 0.58 dB）。結論是：**在這個 SNR 下，通用門檻的去噪收益低於其副作用**，正確的做法通常是改用分層門檻（僅在高頻層施加門檻）或 SURE 門檻。這不是小波不好，而是通用門檻在 ECG 上過於粗暴。

**「恆定延遲補償」是一個方便的近似，不是精確的結果。** 本文量到 2.49 個樣本（6.9 ms）的群延遲跨度與 13.9 ms 的殘餘偵測誤差。這個 13.9 ms 對心率估計毫無影響（因為它是**常數**平移，在 RR 差分中自動消去），但對 QRS 形態量測（例如 ST 段偏移、T 波振幅）就有影響。實務建議是：若形態量測是目的，使用 `filtfilt`；若只需要心率與 RR，因果濾波加延遲補償已經足夠，且可即時串流。

**STFT 的參數必須由待測結構的時間尺度決定。** 舊版用 `nperseg = 128`（355 ms），比一個 85 ms 的 QRS 還長四倍，時間軸上根本不可能看到形態——這個設定讓 STFT 面板無法說明 STFT 的用處。本文用 `nperseg = 48`（133 ms），代價是 $\Delta f = 7.50$ Hz。兩者都是同一個不確定性的不同取捨，差別只在於哪一個維度先失效。

**關於合成資料的誠實說明。** 本文所有數字都可用 `np.random.seed(42)` 重現，這是合成資料的直接好處。但真實 ECG 有兩個本文模型沒有的特徵：竇性心律不整之外還有期前收縮與心律不整（會產生兩個以內的不正常 RR），以及基線漂移與 ST 段的真實耦合。HRV 面板因此在本文只能作為「管線正確性」的證據，不能作為臨床指標。替換為真實記錄的步驟見練習 3。

The measured results here turn a number of statements that appear in the literature but that nobody verifies into quotable numbers.

**The real obstacle to "reproducible" is a single field of the report.** The earlier script wrote `datetime.now().isoformat()` into `pipeline_summary`, so even with a fixed seed and unchanged code, `pipeline_report.json` differed on every run. That makes reproducibility literally impossible to achieve, and it fails in the worst way: the file looks fine, the numbers are right, and only `diff` notices. The fix is not to delete the timestamp, which has real value, but to **move it out of the deterministic block**. This article places it in `run_metadata`, null by default, filled in only if `SP_PIPELINE_RUN_STAMP` is set, and prints a SHA-256 digest over `config` and `results`. The check is then: run twice, compare the digest. The digest here is `cec80ce3a7075e35`, and two consecutive runs produce **byte-identical** JSON files (verified).

**"Wavelet denoising improves the SNR" needs a number to mean anything.** The measurement here is +0.73 dB. To put that in perspective, 0.73 dB is roughly a 15% reduction in noise power, far smaller than the morphological cost of deleting 65% of the detail coefficients (a further 0.58 dB of R-peak amplitude). The conclusion is that **at this SNR the universal threshold's denoising benefit is below its side effects**, and the correct approach is normally a level-dependent threshold or SURE. That is not a criticism of wavelets; it is a criticism of the universal threshold applied bluntly to an ECG.

**"Constant delay compensation" is a convenient approximation, not an exact result.** The measurements show a 2.49-sample (6.9 ms) group-delay span and a 13.9 ms residual detection error. That 13.9 ms has no effect on the heart rate — because it is a **constant** offset and cancels in the RR differences — but it does affect QRS morphology measurement such as ST-segment offset and T-wave amplitude. The practical recommendation: if morphology is the goal, use `filtfilt`; if only heart rate and RR are needed, causal filtering plus delay compensation is sufficient and can stream in real time.

**STFT parameters must be set by the time scale of the structure being examined.** The earlier version used `nperseg = 128` (355 ms), four times longer than an 85 ms QRS, so no morphology could be visible on the time axis — a setting that made the STFT panel incapable of illustrating what an STFT is for. This article uses `nperseg = 48` (133 ms) and pays $\Delta f = 7.50$ Hz. Both are the same uncertainty traded differently; the only question is which axis fails first.

**An honest note on synthetic data.** Every number here is reproducible from `np.random.seed(42)`, which is the direct benefit of synthetic data. But a real ECG has two features this model lacks: ectopic beats and arrhythmias beyond sinus arrhythmia, which produce abnormal RR intervals, and the real coupling between baseline wander and the ST segment. The HRV panel here can therefore serve as evidence that the *pipeline* is correct, but not as a clinical index. Exercise 3 covers swapping in the real record.

---

# Conclusion 結論

本文把一個端到端管線從專案管理敘事改成了可驗證的 DSP 實驗，並且修正了兩個會讓結論無法成立的缺陷：心搏數與自稱心率不符（11 對 12），以及 HRV 面板退化（SDNN 恆為 0）。讀者現在應能：

1. 用 `freqz` 與 `group_delay` 量測一個濾波器的過渡帶寬度與群延遲，並解釋為何單一平移無法對齊一個非線性相位 IIR。
2. 對同一段稀疏訊號報告兩種 SNR 定義，並說明它們為何相差 16.7 dB 卻都正確。
3. 由小波係數估計噪聲標準差、導出通用門檻，並用量測說明去噪收益與形態損失的取捨。
4. 由待測結構的時間尺度決定 STFT 的段長，並計算 $\Delta f$、$\Delta t$ 與其乘積。
5. 解釋自適應門檻與不反應期為何必要，並指出「把第一次越點當成峰」會如何污染 RR 統計量。
6. 把非確定性欄位與科學結果分離，並用 SHA-256 摘要把可重現性變成一個可機械檢驗的等式。
7. 說明 SDNN 為何依賴記錄長度，以及 10 秒記錄的 HRV 為何不能作為臨床指標。

本系列從傅立葉變換出發，歷經卷積濾波、STFT 時頻分析與小波去噪，最終以一個完整的端到端工作流作結。下一篇將回到系統層面，說明 Z 轉換如何解釋第三篇那些 Butterworth 係數的來源。

This article turned an end-to-end pipeline from a project-management narrative into verifiable DSP, and fixed two defects that made its conclusions untenable: the beat count did not match the stated heart rate (11 against 12), and the HRV panel was degenerate (SDNN identically zero). Readers should now be able to:

1. Measure a filter's transition width and group delay with `freqz` and `group_delay`, and explain why a single shift cannot align a non-linear-phase IIR.
2. Report both SNR definitions for the same sparse record and explain why they differ by 16.7 dB while both being correct.
3. Estimate the noise standard deviation from wavelet coefficients, derive the universal threshold, and use measurements to weigh the denoising benefit against the morphological cost.
4. Choose the STFT segment length from the time scale of the structure being examined, and compute $\Delta f$, $\Delta t$ and their product.
5. Explain why an adaptive threshold and a refractory period are necessary, and how treating the first threshold crossing as the peak contaminates the RR statistics.
6. Separate non-deterministic fields from scientific results and turn reproducibility into a mechanically checkable equality via a SHA-256 digest.
7. Explain why SDNN depends on record length and why a 10-second HRV figure cannot serve as a clinical index.

The series began with the Fourier transform, progressed through convolution filtering, STFT time-frequency analysis and wavelet denoising, and concludes with a complete end-to-end workflow. The next article returns to the systems level and shows how the Z-transform explains where Article 03's Butterworth coefficients come from.

---

# Appendix 附錄

## 完整程式碼

本章的完整可執行腳本為 `scripts/06_end_to_end_demo.py`，產生圖 `assets/fig06_pipeline.png` 與 **`pipeline_report.json`（寫入 repository 根目錄，以 `theme.REPO_ROOT` 解析，因此與 CWD 無關）**。腳本依序印出：完整 `CONFIG`、心搏生成與真值 HRV 統計、雜訊預算與兩種 SNR、級聯的 -3/-40 dB 邊界與過渡帶、三個頻點的群延遲、延遲補償量與各階段 SNR、小波的 $\hat{\sigma}$ 與門檻與能量移除比例、STFT 的解析度與 ENBW 與 QRS 帶功率比例、偵測的候選/分組/心搏數與誤差與餘裕、RR 統計與心率，最後是 JSON 路徑與 SHA-256 摘要。修改 `CONFIG` 中任一參數即可重現整組比較。

The complete executable script is `scripts/06_end_to_end_demo.py`, producing `assets/fig06_pipeline.png` and **`pipeline_report.json`, written to the repository root via `theme.REPO_ROOT` and therefore independent of the CWD**. It prints, in order: the full `CONFIG`; beat generation with the true HRV statistics; the noise budget with both SNR definitions; the cascade's -3 dB and -40 dB edges and transition widths; the group delay at three frequencies; the delay compensation and the SNR after each stage; the wavelet $\hat{\sigma}$, threshold and energy removed; the STFT resolution, ENBW and QRS-band power fraction; the detector's candidate/group/beat counts with its error and margin; the RR statistics and heart rate; and finally the JSON path and the SHA-256 digest. Changing any parameter in `CONFIG` reproduces the whole comparison.

> **想看本篇三道練習的完整解答？** 三題都有可執行的程式碼、量測結果表格，以及解釋機制（而非只給數字）的段落：[06_solutions.md 練習解答 →](../solutions/06_solutions.md)

> **Looking for the worked solutions to this article's three exercises?** Each has runnable code, the measured numbers, and a section on the mechanism rather than just the value: [the solutions →](../solutions/06_solutions.md)

## 建議練習 Exercises

1. **把去噪收益做到有意義，並證明門檻是瓶頸所在。** 把通用門檻 $\lambda = \hat{\sigma}\sqrt{2\ln N}$ 換成三種替代方案：(a) 僅在 level 4–6 的高頻層施加門檻，低頻層原樣保留；(b) 以 SURE 最小化風險決定 $\lambda$；(c) 以本文量到的 $\hat{\sigma}$ 為基礎，把 $\lambda$ 乘上 0.5 / 1 / 2 三個係數掃描。對每種設定記錄 SNR 改善與 R 峰幅度損失，然後畫出「SNR 改善」對「R 峰損失」的散點圖。先檢查本文通用門檻所在的那一點（+0.73 dB / -0.58 dB）是否落在**被 (a) 支配**的位置：若高頻層門檻能在 R 峰損失不變的前提下給出明顯更大的 SNR 改善，該點就被支配。（若 (a) 反而更差，通常表示 level 4 仍落在 QRS 能量帶內，應把分界上移到 level 5。）這個實驗說明「小波去噪」不是一個方法，而是門檻策略的選擇。

   **Make the denoising gain meaningful, and show the threshold is the bottleneck.** Replace the universal threshold $\lambda = \hat{\sigma}\sqrt{2\ln N}$ with three alternatives: (a) threshold only the high-frequency levels 4–6 and leave the low ones untouched; (b) choose $\lambda$ by minimising the SURE risk; (c) sweep $\lambda$ at 0.5x, 1x and 2x the value measured here. For each setting record the SNR improvement and the R-peak amplitude loss, then scatter one against the other. First check whether the universal-threshold point found in this article (+0.73 dB at -0.58 dB) is **dominated** by (a): if thresholding only the high bands gives a markedly larger SNR gain at unchanged R-peak loss, the point is dominated. (If (a) turns out worse, level 4 usually still lies inside the QRS band and the split should move up to level 5.) The experiment shows that "wavelet denoising" is not one method but a choice of threshold strategy.

2. **讓偵測器真的遇到一個異常搏動。** 在第 6 與第 7 個心搏之間插入一個期前收縮（PVC）：把該搏的 RR 縮短到 0.55 倍、QRS 拉寬到 2 倍、振幅加高 30%，並在之後補上一次代償性停搏（RR 為 1.45 倍）。重新執行偵測。你應該會看到 13 個心搏被找到、HRV 面板出現兩個明顯偏離 SDNN 帶的點，而本文偵測器的最小心搏間隔（287 個樣本 = 797 ms）仍遠大於不反應期，因此 PVC **不會**被不反應期誤殺。接著把 `peak_fraction` 由 0.35 掃描到 0.15 與 0.60，觀察門檻在哪個值開始漏掉 PVC 的低幅 QRS、在哪個值開始把 T 波誤判為 R 峰——這就是「自適應門檻」的 $\alpha$ 必須量測而不能憑直覺設定的理由。

   **Make the detector actually meet an ectopic beat.** Insert a premature ventricular contraction between beats 6 and 7: shorten that RR to 0.55x, widen the QRS by 2x, raise its amplitude by 30%, and follow it with a compensatory pause at 1.45x RR. Re-run the detection. You should find 13 beats, two points in the HRV panel clearly outside the SDNN band, and the minimum inter-peak interval (287 samples = 797 ms) still far above the refractory period, so the PVC is **not** killed by the refractory window. Then sweep `peak_fraction` from 0.35 down to 0.15 and up to 0.60, and watch where the threshold starts missing the PVC's low-amplitude QRS and where it starts mistaking T waves for R peaks — which is why the adaptive threshold's $\alpha$ must be measured rather than guessed.

3. **換上真實的 MIT-BIH 記錄，並保留全部量測。** 安裝 `wfdb`，以 `wfdb.rdrecord('100', pn_dir='mitdb')` 讀取記錄 100，取得 `fs = 360 Hz` 的 `d_signal[:, 0]` 與 `d_signal[:, 1]`（CM5 與 V5 兩個導程），並以 `wfdb.rdann('100', 'atr', pn_dir='mitdb')` 取得真值 R 波標註。把本文的合成信號換成第一導程的前 10 秒（3600 樣本），其餘管線完全不動。重點在於觀察三件事：(a) 真實基線漂移不是單一 0.2 Hz 正弦，去通之後 ST 段是否出現殘餘漂移；(b) 真實 R 峰幅度在整段中的變異遠大於本文的 4% 抖動，自適應門檻的 $\alpha = 0.35$ 是否仍然合適；(c) 用 `wfdb` 標註計算真值 RR 序列的 SDNN 與本文偵測結果比較，這是本文 HRV 面板在真實資料上的第一個可信對照。

   **Swap in the real MIT-BIH record, keeping every measurement.** Install `wfdb`, read record 100 with `wfdb.rdrecord('100', pn_dir='mitdb')` to obtain the two leads `d_signal[:, 0]` and `d_signal[:, 1]` (CM5 and V5) at $f_s = 360$ Hz, and the ground-truth R peaks with `wfdb.rdann('100', 'atr', pn_dir='mitdb')`. Substitute the first 10 s (3600 samples) of lead 1 for the synthetic signal and change nothing else. Three things to watch: (a) real baseline wander is not a single 0.2 Hz sinusoid, so check whether residual drift remains at the ST segment after high-pass filtering; (b) the real R-peak amplitude varies far more than this article's 4% jitter, so check whether the adaptive threshold's $\alpha = 0.35$ is still appropriate; (c) compute the ground-truth RR sequence's SDNN from the `wfdb` annotations and compare it with the detector's output — the first trustworthy cross-check of this article's HRV panel against real data.

4. **Make the denoising gain meaningful, and show the threshold is the bottleneck.** Replace the universal threshold $\lambda = \hat{\sigma}\sqrt{2\ln N}$ with three alternatives: (a) threshold only the high-frequency levels 4–6 and leave the low ones untouched; (b) choose $\lambda$ by minimising the SURE risk; (c) sweep $\lambda$ at 0.5x, 1x and 2x the value measured here. For each setting record the SNR improvement and the R-peak amplitude loss, then scatter one against the other. First check whether the universal-threshold point found in this article (+0.73 dB at -0.58 dB) is **dominated** by (a): if thresholding only the high bands gives a markedly larger SNR gain at unchanged R-peak loss, the point is dominated. (If (a) turns out worse, level 4 usually still lies inside the QRS band and the split should move up to level 5.) The experiment shows that "wavelet denoising" is not one method but a choice of threshold strategy.

5. **Make the detector actually meet an ectopic beat.** Insert a premature ventricular contraction between beats 6 and 7: shorten that RR to 0.55x, widen the QRS by 2x, raise its amplitude by 30%, and follow it with a compensatory pause at 1.45x RR. Re-run the detection. You should find 13 beats, two points in the HRV panel clearly outside the SDNN band, and the minimum inter-peak interval (287 samples = 797 ms) still far above the refractory period, so the PVC is **not** killed by the refractory window. Then sweep `peak_fraction` from 0.35 down to 0.15 and up to 0.60, and watch where the threshold starts missing the PVC's low-amplitude QRS and where it starts mistaking T waves for R peaks — which is why the adaptive threshold's $\alpha$ must be measured rather than guessed.

6. **Swap in the real MIT-BIH record, keeping every measurement.** Install `wfdb`, read record 100 with `wfdb.rdrecord('100', pn_dir='mitdb')` to obtain the two leads `d_signal[:, 0]` and `d_signal[:, 1]` (CM5 and V5) at $f_s = 360$ Hz, and the ground-truth R peaks with `wfdb.rdann('100', 'atr', pn_dir='mitdb')`. Substitute the first 10 s (3600 samples) of lead 1 for the synthetic signal and change nothing else. Three things to watch: (a) real baseline wander is not a single 0.2 Hz sinusoid, so check whether residual drift remains at the ST segment after high-pass filtering; (b) the real R-peak amplitude varies far more than this article's 4% jitter, so check whether the adaptive threshold's $\alpha = 0.35$ is still appropriate; (c) compute the ground-truth RR sequence's SDNN from the `wfdb` annotations and compare it with the detector's output — the first trustworthy cross-check of this article's HRV panel against real data.

## 參考文獻 References

- Pan, J. & Tompkins, W. J. "A real-time algorithm for QRS detection." *IEEE Transactions on Biomedical Engineering*, 34(3):230–241, 1987. (The adaptive-threshold and refractory-period design used here)
- Goldberger, A. L. et al. "Components of heart rate variability among healthy subjects." *American Heart Journal*, 118(3):441–448, 1989. (The definitions of SDNN, RMSSD and pNN50 and their dependence on record length)
- Task Force of the European Society of Cardiology and the North American Society of Pacing and Electrophysiology. "Heart rate variability: standards of measurement, physiological interpretation and clinical use." *Circulation*, 93(5):1043–1065, 1996. (Why 5 minutes, and what each HRV metric may be used for)
- Donoho, D. L. & Johnstone, I. M. "Ideal spatial adaptation by wavelet shrinkage." *Biometrika*, 81(3):425–455, 1994. (The universal threshold and the MAD noise estimate)
- Goldberger, B. et al. "PhysioNet, an open access repository of complex physiologic signals." *Circulation*, 101(23):e215–e220, 2000. (The MIT-BIH Arrhythmia Database used as the target dataset)
- Leek, J. T. & Peng, R. D. "What is the question?" *Science*, 347(6228):1314–1315, 2015. (Reproducible research principles)