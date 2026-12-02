---
title_en: "Multirate Signal Processing and Filter Banks (Part 12)"
title: "多速率訊號處理與濾波器組（系列第十二篇）"
author: "Signal Processing Team"
date: "2026-05-16"
layout: article
tags:
  - signal-processing
  - multirate
  - filter-banks
  - polyphase
  - python
---

> **← [上一篇：參數化譜估計](11-parametric-spectral.md) | [系列目錄](../../README.md)**

> **← [Previous: Parametric Spectral Estimation](11-parametric-spectral.md) | [Series index](../../README.md)**

# Abstract 摘要

本篇作為系列的技術終章，介紹多速率訊號處理——在不同取樣率之間轉換的理論與方法。與前十一篇一致，本篇的主線是**把每一個「多速率處理能保持訊號完整性」的主張換成可量測的數字**，而舊版有五個缺陷直接推翻這些主張：**(1)** 複合抗混疊濾波器的截止頻率寫成 $\min(f_s/2L,\ f_s/2M)$，正確值是 $\min(f_s/2,\ (L/M)f_s/2)$——在 $L=4, M=5$ 時前者給 100 Hz、後者給 **400 Hz**，整整差 4 倍，而且前者**完全不含 $L/M$**，掃描 $L,M \in \{1..8\}$ 可證它**只在 $L=1$ 時正確**，其餘 56 組全偏低 2–8 倍；**(2)** 舊版把 1000 → 800 Hz 的轉換當作抗混疊的示範，但訊號裡沒有任何高於新 Nyquist 400 Hz 的成分，**連混疊都不可能發生**，本文因此加入 450 Hz 成分；**(3)** `resample_poly` 的複合濾波器是依文件設計重建、再**用重現函式輸出來證明**它就是函式庫所用的核（410 個樣本的最大差異為 **0.000e+00**），而不是憑空假設後畫一張圖；**(4)** SciPy 的簽名是 `upfirdn(h, x, ...)`——**濾波器在前**，舊版參數寫反了，只因為所有呼叫都是 `up=down=1` 而卷積可交換才沒有出事，這是一顆只在加入 `up`/`down` 時才爆的雷；**(5)** 舊版宣稱「完美重構」並印出 MSE 0.178（訊號功率的 26.7%），本文量測到的重建 MSE 是 1.597837e-32，相當於訊號功率的 **1.05e-16 個 ulp**——小於一次浮點捨入，因此重構在雙精度下是精確的，而**不附帶 ulp 脈絡的 MSE 數字本身沒有意義**。此外本文量測四個容易被宣稱而未被驗證的事實：**零戳把每條譜線的振幅除以 $L$**（記錄功率 0.687774 → 0.343887，振幅 0.9967 → 0.4693），因此內插核差一個 $L$ 倍就是差 $L$ 倍振幅（實測 **+6.02 dB**）；**濾波器 $h$ 必須在它實際執行的 $Lf_s$ 上求值**，在輸入取樣率上求值會把通帶與阻帶**各算錯 12.04 dB**；因此**「零戳 + 濾波」的端到端增益是 $|H|/L$ 而非 $|H|$**，本文以 450 Hz 成分交叉驗證：$|H|/4$ 預測 -30.57 dB，長記錄實測 -30.56 dB；最後，被濾波器衰減的 450 Hz 成分**最終落在 350 Hz 而非 450 Hz**，因為它高於輸出記錄的 Nyquist——報告一個輸出根本無法包含的頻率是無意義的；以及混疊的破壞是**相量和**而非標量和，實測振幅 1.095754 對解析值 1.1000，而誤差的**正負號取決於相位**。

This article, the technical finale of the series, introduces multirate signal processing — the theory and methods for converting between sampling rates. As in the preceding eleven articles the through-line is **turning every claim that "multirate processing preserves the signal" into a measurable number**, and the previous version had five defects that overturned those claims: **(1)** the composite anti-alias cutoff was written $\min(f_s/2L,\ f_s/2M)$ when the correct value is $\min(f_s/2,\ (L/M)f_s/2)$ — for $L=4, M=5$ the former gives 100 Hz and the latter **400 Hz**, a factor of 4, and the former **contains no $L/M$ at all**; sweeping $L, M \in \{1..8\}$ shows it is **correct only when $L=1$** and 2–8x too low in the other 56 cases; **(2)** the old version used a 1000 → 800 Hz conversion as its anti-aliasing demonstration while the signal had nothing above the new Nyquist of 400 Hz, so **aliasing was not even possible** — a 450 Hz component is added here; **(3)** `resample_poly`'s composite filter is rebuilt from its documented design and then **proved to be the kernel the library uses by reproducing its output** (maximum difference **0.000e+00** over 410 samples), instead of being assumed and then drawn; **(4)** SciPy's signature is `upfirdn(h, x, ...)` — **filter first** — and the old code passed the arguments the other way round, which only went unnoticed because every call used `up=down=1` and convolution commutes; that is a landmine that detonates the moment an `up` or `down` appears; **(5)** the old version claimed "perfect reconstruction" and printed an MSE of 0.178 (26.7% of signal power); the measured reconstruction MSE here is 1.597837e-32, or **1.05e-16 ulps** of signal power — below one floating-point rounding, so the reconstruction is exact in double precision, and **an MSE quoted without that ulp context is meaningless**. Four further claims are measured rather than asserted: **zero-stuffing divides every spectral line's amplitude by $L$** (record power 0.687774 → 0.343887, amplitude 0.9967 → 0.4693), so an interpolation kernel wrong by a factor $L$ is wrong in amplitude by that same factor (**+6.02 dB** measured); **the filter $h$ must be evaluated at the rate it actually runs at, $Lf_s$**, and evaluating it at the input rate miscomputes both the passband and the stopband by **12.04 dB** — so the end-to-end gain of *zero-stuff then filter* is $|H|/L$, not $|H|$, which is cross-checked here on the 450 Hz component: $|H|/4$ predicts -30.57 dB and a long record measures -30.56 dB; the attenuated 450 Hz component **finally lands at 350 Hz, not 450 Hz**, because it lies above the output record's Nyquist, and quoting a frequency the output cannot contain is meaningless; and the damage from aliasing is a **phasor sum**, not a scalar one — the measured amplitude is 1.095754 against the analytic 1.1000, and the **sign of the error depends on the phases**.

---

# Introduction 引言

在前十一篇文章中，我們始終假設信號的取樣率是固定的。但在實際系統中，經常需要在不同取樣率之間轉換：音頻從 48 kHz 轉換為 44.1 kHz、通信系統中的符號率轉換、小波分析中的多層降取樣。直接丟棄或重複樣本會引入混疊或成像偽影——多速率訊號處理提供了在取樣率轉換過程中保持信號完整性的系統性方法。

多速率處理的核心操作只有兩個：**降取樣**（降低取樣率）和**內插**（提高取樣率）。但為了避免混疊和成像，這兩個操作必須與濾波器配合使用。進一步，多相分解揭示了這些操作的高效實現方式，而濾波器組則將多速率處理提升為一個完整的信號分析框架。

本篇的寫作動機與前幾篇完全一致：多速率處理是本系列中**最容易出現「看起來對」的錯誤**的一章。理由是這個領域的錯誤往往不產生可見的症狀——一個截止頻率錯 4 倍的濾波器仍然畫出一條漂亮的濾波器響應；一個參數寫反的 `upfirdn` 在 `up=down=1` 時仍然回傳正確結果；一個誤差高達 26.7% 的「完美重構」在畫圖時與原訊號**疊在一起看幾乎看不出差別**。因此本文對每一個主張都附上一個量測：

1. **截止頻率**。複合抗混疊濾波器的截止頻率是 $\min(f_s/2,\ (L/M)f_s/2)$。這不是記誦題，本文把它推導出來（見理論背景），並且證明舊公式 $\min(f_s/2L,\ f_s/2M)$ **只在 $L = 1$ 時正確**。
2. **濾波器必須先通過驗證才允許被畫出來**。`resample_poly` 不匯出它的核，因此本文依文件重建，並且用「手動 `upfirdn` 的輸出必須逐點等於 `resample_poly` 的輸出」來證明重建正確——最大差異 0.000e+00。若不做這一步，圖 (c) 就只是一條**看起來合理**的曲線。
3. **混疊的破壞是相量和**。這是本文新增的一個推導：$f$ 摺疊到新取樣率的 $|f - \mathrm{round}(f/f_{\text{new}})f_{\text{new}}|$ 時，**相位會翻轉**，取決於餘數的正負號。舊版只寫「300 Hz 會混疊到 50 Hz」，但沒有說明混疊後的振幅到底是多少——而這個答案取決於相位，不是只取決於振幅。
4. **MSE 必須附帶浮點脈絡**。1.597837e-32 這個數字本身沒有意義（把一行無關程式碼重排就會變成 1.401023e-32），有意義的是它等於訊號功率的 1.05e-16 個 ulp。
5. **成像與混疊不是同一件事**。內插產生的是**鏡像**（images），降取樣產生的是**混疊**（aliasing），兩者的數學形式不同，處理方式也不同。
6. **要報告輸出真正擁有的頻率**。被濾波器衰減掉的成分並沒有消失，它落在別處：450 Hz 在 800 Hz 記錄裡不存在，它摺疊到 350 Hz。在輸出上量「450 Hz 成分」會得到一個真實但無意義的數字。
7. **$\lvert H\rvert$ 必須連同它執行的取樣率一起報告**。複合濾波器在 $Lf_s$ 上執行，因此「零戳 + 濾波」的端到端增益是 $\lvert H\rvert/L$。只報 $\lvert H\rvert$ 會把通帶與阻帶各算錯 $20\log_{10}L$ dB。

In the first eleven articles we always assumed a fixed sampling rate. In real systems conversion is often needed: audio from 48 kHz to 44.1 kHz, symbol rate conversion in communications, multi-level downsampling in wavelet analysis. Simply dropping or repeating samples introduces aliasing or imaging artifacts — multirate signal processing provides systematic methods for preserving signal integrity during conversion.

The core operations are just two: **decimation** (reducing the rate) and **interpolation** (increasing it). Both must be combined with a filter to avoid aliasing and imaging. Polyphase decomposition then reveals efficient implementations, and filter banks lift multirate processing into a complete signal-analysis framework.

The motivation for writing this article matches the rest of the series: multirate processing is the chapter **most prone to errors that "look right"**. The reason is that such errors often produce no visible symptom — an anti-alias filter whose cutoff is 4x too low still draws a perfectly respectable filter response; an `upfirdn` call with its arguments reversed still returns the right answer while `up=down=1`; a "perfect reconstruction" with 26.7% error is **nearly indistinguishable** from the original when the two traces are overlaid. So every claim here carries a measurement:

1. **The cutoff** is $\min(f_s/2,\ (L/M)f_s/2)$, derived rather than quoted, and the old formula $\min(f_s/2L,\ f_s/2M)$ is shown to be **correct only when $L=1$**.
2. **A filter must earn its place in a figure.** `resample_poly` does not export its kernel, so it is rebuilt from the documentation and then **proved correct by requiring that a hand-rolled `upfirdn` reproduce the library's output sample for sample** — maximum difference 0.000e+00. Skip that step and panel (c) is just a curve that *looks* plausible.
3. **Alias damage is a phasor sum.** A new derivation: when $f$ folds onto $|f - \mathrm{round}(f/f_{\text{new}})f_{\text{new}}|$, the **phase flips**, depending on the sign of the residue. The old version said "300 Hz aliases onto 50 Hz" without ever saying what amplitude results — and that answer depends on phase, not just magnitude.
4. **An MSE needs floating-point context.** 1.597837e-32 is not a meaningful number on its own (reordering one unrelated line changes it to 1.401023e-32); what is meaningful is that it equals 1.05e-16 ulps of the signal power.
5. **Imaging and aliasing are not the same phenomenon.** Interpolation produces **images**, decimation produces **aliasing**; the mathematics differs and so does the treatment.
6. **Report the frequency the output actually owns.** An attenuated component does not vanish, it moves: 450 Hz does not exist in an 800 Hz record and folds onto 350 Hz. Measuring a "450 Hz component" of the output returns a real but meaningless number.
7. **$|H|$ must be quoted together with the rate it is evaluated at.** The composite filter runs at $Lf_s$, so the end-to-end gain of *zero-stuff then filter* is $|H|/L$; quoting $|H|$ alone miscomputes both the passband and the stopband by $20\log_{10}L$ dB.

---

# Theory Background 理論背景

## 降取樣 Decimation

降取樣（decimation by $M$）就是每 $M$ 個樣本取一個：

$$
y[m] = x[mM], \qquad f_s' = \frac{f_s}{M}, \qquad f_{\text{Nyq}}' = \frac{f_s}{2M}
$$

在頻域，降取樣的效應是**頻譜以 $f_s/M$ 為週期折疊**並乘上 $1/M$：

$$
Y(f) = \frac{1}{M}\sum_{k=-\infty}^{\infty} X\!\left(f - \frac{k f_s}{M}\right)
$$

這個式子直接說明了兩件事。第一，輸出只能容納 $|f| < f_s/(2M)$ 的頻率，其餘的必須被濾掉，否則它們會**混疊**到基帶內。第二，**混疊後的振幅是相量和，不是標量和**。這是本文新增的重點。

考慮一個零相位的正弦 $\sin(2\pi f n/f_s)$ 降取樣後：

$$
\sin\!\left(2\pi \frac{f}{f_s} M n\right) = \sin\!\left(2\pi \left(q + \frac{f - q f_s'}{f_s'}\right) n\right) = \operatorname{sign}(r)\,\sin\!\left(2\pi \frac{|r|}{f_s'} n\right)
$$

其中 $q = \mathrm{round}(f/f_s')$、$r = f - q f_s'$。也就是說：**摺疊後的頻率是 $|r|$，而振幅的正負號由 $r$ 的符號決定**。餘數為正則相位為 0，餘數為負則相位翻轉為 $\pi$。因此「混疊到 50 Hz 的 450 Hz 成分振幅是 0.2」這句話**本身就不是一個完整的陳述**——它的相位可能是 $+0.2$ 也可能是 $-0.2$，而這決定了它與既有成分相加還是相消。

Decimation by $M$ keeps every $M$-th sample, and in the frequency domain it **folds the spectrum with period $f_s/M$** and scales by $1/M$: $Y(f) = \frac1M\sum_k X(f - kf_s/M)$. Two consequences follow. First, the output can only hold $|f| < f_s/(2M)$; everything else must be filtered or it **aliases** into the baseband. Second, **the aliased amplitude is a phasor sum, not a scalar sum** — this is the new derivation in this article.

For a zero-phase sine, writing $f/f_s = q + r/f_s'$ with $q$ integral gives $\sin(2\pi q n + 2\pi r n/f_s') = \operatorname{sign}(r)\sin(2\pi |r| n/f_s')$. The folded frequency is $|r|$ and the amplitude carries the **sign of the residue**: phase 0 if $r>0$, flipped by $\pi$ if $r<0$. So "the 450 Hz component aliases onto 50 Hz with amplitude 0.2" is not by itself a complete statement — it may contribute $+0.2$ or $-0.2$, and that decides whether it adds to or cancels against what is already there.

## 抗混疊濾波器 Anti-Alias Filtering

濾波器的截止頻率必須落在新 Nyquist 上。**實務上不能剛好等於**，因為真實濾波器有轉移帶；`scipy.signal.decimate` 把它放在恰好等於的位置，因此本文量測到 150 Hz 只被**衰減 55.41 dB 而非移除**——這正是「衰減不等於消除」的實證。

The cutoff must sit at the new Nyquist. **In practice it cannot sit exactly there**, because a real filter has a transition band; `scipy.signal.decimate` places it exactly at the new Nyquist, which is why the 150 Hz component is measured as **attenuated by 55.41 dB rather than removed** — direct evidence that attenuation is not erasure.

## 內插 Interpolation

內插（interpolation by $L$）先零戳再濾波：

$$
y_{\text{us}}[n] = \begin{cases} x[n/L], & n \equiv 0 \!\!\!\pmod L \\ 0, & \text{otherwise} \end{cases}
$$

零戳在頻域做的事是**把每一條譜線複製到 $k f_s \pm f$**（稱為鏡像，images），所以緊接著必須用一個截止在 $f_s/2$ 的抗成像濾波器。有兩個容易忽略的效應值得量測。第一，**零戳把記錄功率除以 $L$**（每 $L$ 個樣本只有一個非零）。第二——這是本文修正的一個錯誤——**零戳也把每條譜線的振幅除以 $L$**。記錄功率除以 $L$ 與振幅除以 $L$ 是同一件事的兩種說法（因為功率是振幅平方），但初学者很容易把它記成「功率被除掉、振幅不變」，而這個誤解會直接導致內插核增益錯一個 $L$ 倍：

$$
Y_u(e^{j\omega}) = \frac{1}{L}\,X(e^{jL\omega})
$$

這個 $1/L$ 就是內插核的增益必須被乘上 $L$ 的原因（`resample_poly` 正是這麼做的）。若核的通帶增益是 1 而記錄已經掉了 $L$ 倍，輸出振幅就會是原來的 $1/L$。本文以量測證實：原始 50 Hz 振幅 0.9967，零戳 2 倍後配單位增益核為 **0.4693**（= 0.9967/2），同一個核乘上 $L = 2$ 則為 **0.9386**，恰好回到原始值——差異正好 **+6.02 dB** $= 20\log_{10}2$。

Zero-stuffing replicates every spectral line to $k f_s \pm f$ — the **images** — which is why an anti-imaging filter with cutoff at $f_s/2$ must follow. Two easily missed effects deserve measurement. First, **zero-stuffing divides the record power by $L$** (only one sample in $L$ is nonzero). Second — a mistake corrected in this article — **it also divides every spectral line's amplitude by $L$**. Dividing power by $L$ and dividing amplitude by $L$ are two statements of the same fact (power is amplitude squared), but it is very easy to memorise the first as "the power drops, the amplitude does not", and that misunderstanding propagates straight into a kernel gain that is wrong by a factor $L$:

$$
Y_u(e^{j\omega}) = \frac{1}{L}\,X(e^{jL\omega})
$$

That $1/L$ is exactly why the interpolation kernel must be scaled by $L$, which is what `resample_poly` does. With a unit-gain kernel the output amplitude is $1/L$ of the original. Measured here: the original 50 Hz amplitude is 0.9967, zero-stuffing by 2 with a unit-gain kernel gives **0.4693** (= 0.9967/2), and the same kernel scaled by $L = 2$ gives **0.9386**, back to the original — a difference of exactly **+6.02 dB** $= 20\log_{10}2$.

## 有理數取樣率轉換 Rational Sample Rate Conversion

有理數轉換是先內插 $L$ 倍、再降取樣 $M$ 倍，得到 $f_s' = (L/M)f_s$。因為兩級都共用**同一個**濾波器 $h$（這是多相分解的結果，也是效率的來源），它的截止頻率必須同時滿足兩個約束：

1. **濾波器自身的截止**。$h$ 依輸入取樣率 $f_s$ 設計，但由 `upfirdn` 在 $L f_s$ 的速率下套用，所以它自己的截止頻率上限是 $\dfrac{1}{\max(L,M)}\cdot\dfrac{L f_s}{2}$。
2. **輸出的可用空間**。輸出只到 $(L/M)f_s/2$，超過就會混疊回去。

因此複合截止頻率是兩者的**較小值**：

$$
f_c = \min\!\left(\frac{f_s}{2},\ \frac{L}{M}\frac{f_s}{2}\right)
$$

SciPy 的 `resample_poly` 用的是 $\max(L,M)$（不是 $\min(L,M)$），在 $L \le M$ 時兩者相同、在 $L > M$ 時較保守。本文用 $L=4, M=5$ 實作，兩個約束都給 400 Hz，取小仍為 **400 Hz**。

**評估這個濾波器時，必須在 $L f_s$ 上而不是在 $f_s$ 上。** 這是本文在實作中發現的第二個真實錯誤。$h$ 的係數是依輸入取樣率設計的，但 `upfirdn` 在 $L f_s = 4000$ Hz 下套用它，因此：

- 它的**通帶**在 $0 \to 400$ Hz，三個帶內成分都以 $\lvert H\rvert \approx +12.04$ dB 通過；
- 但「零戳 + 濾波」的**端到端增益是 $\lvert H\rvert/L$**，因為零戳已經除掉了一個 $L$。

在 $f_s = 1000$ 上求值會把這件事整個算錯：它會把 150 Hz 報成 -57.00 dB、450 Hz 報成 -70.20 dB，而正確的端到端數字是 -0.00 dB 與 **-30.57 dB**。本文用 450 Hz 成分做交叉驗證：$\lvert H\rvert/L$ 預測 -30.57 dB，而 $N = 65536$ 的長記錄實測 **-30.56 dB**，兩者相差 0.01 dB；而 $N = 512$ 的短記錄給出 -28.59 dB，**低估了 1.96 dB 的衰減量**——這說明單一短記錄不足以支撐一個衰減量的結論。

**舊公式為什麼錯在原則上**（而不只是數值不巧）：$\min(f_s/2L,\ f_s/2M) = f_s/(2\max(L,M))$，其中**完全沒有 $L/M$**。但轉換後的取樣率完全由 $L/M$ 決定，所以一個正確的截止頻率不可能與 $L/M$ 無關。掃描 $L, M \in \{1..8\}$ 的 64 組可以證明：**兩式只在 $L = 1$ 時相等（8 組），其餘 56 組舊式全部偏低，比值 $\text{新}/\text{舊}$ 落在 2.000 到 8.000 之間**。最具殺傷力的一組是 $L=4, M=1$（純內插，輸出取樣率不變、可用頻帶是 $0 \to 500$ Hz）：舊公式給 $\min(125,\ 500) = 125$ Hz，正確公式給 $\min(500,\ 1000) = 500$ Hz——**舊公式會保留可用頻帶的四分之一而砍掉其餘四分之三**。本系列的練習 2 要求讀者用數值掃描驗證這個敘述。

Rational conversion interpolates by $L$ then decimates by $M$, giving $f_s' = (L/M)f_s$. Because both stages share **one** filter $h$ (which is exactly what polyphase decomposition buys), its cutoff must satisfy two constraints at once: the filter's own cutoff, which is designed at $f_s$ but applied at $Lf_s$, hence bounded by $\frac{1}{\max(L,M)}\cdot\frac{Lf_s}{2}$; and the room available in the output, $(L/M)f_s/2$. The composite cutoff is the smaller:

$$
f_c = \min\!\left(\frac{f_s}{2},\ \frac{L}{M}\frac{f_s}{2}\right)
$$

**When evaluating this filter, evaluate it at $Lf_s$, not at $f_s$** — the second genuine error found while implementing this article. The coefficients are designed for the input rate but `upfirdn` applies them at $Lf_s = 4000$ Hz, so the passband runs 0 to 400 Hz and the three in-band components pass at $|H| \approx +12.04$ dB, while the **end-to-end gain of *zero-stuff then filter* is $|H|/L$** because zero-stuffing already removed a factor $L$. Evaluating at $f_s = 1000$ gets all of it wrong: it reports 150 Hz at -57.00 dB and 450 Hz at -70.20 dB, whereas the correct end-to-end figures are -0.00 dB and **-30.57 dB**. The 450 Hz component cross-checks this: $|H|/L$ predicts -30.57 dB and a long $N = 65536$ record measures **-30.56 dB**, a 0.01 dB agreement, while the short $N = 512$ record gives -28.59 dB and **under-reports the suppression by 1.96 dB** — a single short record cannot support a suppression claim.

**Why the old formula is wrong in principle, not merely unlucky**: $\min(f_s/2L,\ f_s/2M) = f_s/(2\max(L,M))$ contains **no $L/M$ at all**, yet the output rate is determined entirely by $L/M$ — a correct cutoff cannot be independent of it. Sweeping all 64 combinations with $L, M \in \{1..8\}$ shows: **the two agree only when $L = 1$ (8 cases); the old formula is low in the other 56, with new/old between 2.000 and 8.000**. The most damaging case is $L=4, M=1$ (pure interpolation, output rate unchanged, usable band $0 \to 500$ Hz): the old formula gives $\min(125,\ 500) = 125$ Hz against a correct 500 Hz, so it **keeps a quarter of the usable band and discards the other three quarters**.

## 多相分解 Polyphase Decomposition

把 $h[n]$ 依 $n \bmod L$ 分成 $L$ 組：

$$
H(z) = \sum_{l=0}^{L-1} z^{-l} H_l(z^L), \qquad H_l(z) = \sum_k h[kL + l] z^{-k}
$$

代入內插（零戳 $L$ 倍）的式子，$z^{-l}$ 這一項恰好對應「只保留 $n \equiv l \pmod L$ 的樣本」——也就是零戳操作的選擇性。因此

$$
Y(z) = \sum_{l=0}^{L-1} H_l(z)\,X(z)
$$

也就是說：**先濾波再零戳，可以換成先零戳再對每個相位分別用一個 $L$ 分支的短濾波器**。這就是多相分解。

效率的來源是乘法次數。直接做法要先產生 $L N$ 個零戳樣本、每個都與長度 $2\cdot10\max(L,M)+1$ 的核做卷積；但輸出只有 $\approx (L/M)N$ 個非零值，而多相分解讓每個輸出只用到 $L$ 個分支中的一個，每個分支的長度只有核長的 $1/L$。以 $L=4, M=5$ 為例，核長 101、輸出 410 個樣本：**直接做法需要 $2048 \times 101 \approx 2.07\times10^5$ 次乘法，多相做法只需要 $410 \times 26 \approx 1.07\times10^4$ 次，約 19.4 倍**。這個倍數是**從算式數出來的，不是量測出來的**——它是操作次數的計數，不是一個經驗結果。

Splitting $h[n]$ by $n \bmod L$ gives $H(z) = \sum_l z^{-l}H_l(z^L)$, and because $z^{-l}$ implements exactly the "keep only $n \equiv l \pmod L$" selection that zero-stuffing performs,

$$
Y(z) = \sum_{l=0}^{L-1} H_l(z)X(z)
$$

— **filter-then-zero-stuff is interchangeable with zero-stuff-then-filter each phase by a short $L$-branch filter**. That is the polyphase decomposition.

The efficiency claim is a count of operations, not an empirical result, and it is worth saying so. The direct route produces $LN$ zero-stuffed samples and convolves each with a kernel of length $2\cdot10\max(L,M)+1$, while only $\approx (L/M)N$ outputs are nonzero; the polyphase route evaluates only one of the $L$ branches per output, each of length $1/L$ of the kernel. For $L=4, M=5$: kernel length 101, 410 outputs, so the direct route needs $2048 \times 101 \approx 2.07\times10^5$ multiplications against $410 \times 26 \approx 1.07\times10^4$, about **19.4x fewer**.

## 濾波器組與完全重構 Filter Banks and Perfect Reconstruction

濾波器組是多速率處理的另一個極端：降取樣不是任意比例，而是固定的 2，而且**同時**產生兩個子帶（低通與高通各取一半）。分析端：

$$
y_0[m] = (x * h_0)[2m], \qquad y_1[m] = (x * h_1)[2m]
$$

合成端把兩個子帶各自零戳 2 倍、用 $g_0, g_1$ 濾波後相加：

$$
\hat{x}[n] = (y_0 \uparrow 2) * g_0[n] + (y_1 \uparrow 2) * g_1[n]
$$

**完全重構（perfect reconstruction, PR）條件**要求 $\hat{x}[n] = c\,x[n-d]$，即只允許一個純增益與一個純延遲。在正交小波（本文用 PyWavelets 的 `db4`）下，分析濾波器滿足 $|H_0|^2 + |H_1|^2 = 2$，這是本篇用來檢查濾波器組的判準。

有一個實作上最容易漏掉的步驟：**兩個子帶在相加之前是錯位的**。高通濾波器的群延遲與低通不同，若不先對齊再相加，得到的就是一篇錯的訊號。因此本文**用脈衝量測延遲**（$|h_{\text{bank}}|$ 的峰值位置），而不是假設它等於濾波器長度的一半。

Filter banks are the opposite extreme: decimation is fixed at 2 and produces **two** subbands at once. PR requires $\hat{x}[n] = c\,x[n-d]$ — a pure gain and a pure delay and nothing else. For an orthonormal wavelet such as `db4`, the analysis filters satisfy $|H_0|^2+|H_1|^2 = 2$, which is the check used here.

The step most often missed in practice is that **the two subbands are misaligned before they are summed**: the high-pass group delay differs from the low-pass, so summing without alignment produces a wrong signal. The delay is therefore **measured from an impulse** (the peak of $|h_{\text{bank}}|$) rather than assumed to be half the filter length.

---

# Materials & Methods 材料與方法

**數據**：單一確定性訊號，四個已知真值的正弦分量，$f_s = 1000$ Hz、$N = 512$：

| 成分 | 振幅 | 位置 |
|------|------|------|
| 50 Hz | 1.0 | 低於新 Nyquist |
| 150 Hz | 0.5 | 低於新 Nyquist |
| 300 Hz | 0.3 | 低於新 Nyquist |
| **450 Hz** | **0.2** | **高於 800 Hz 取樣率的 Nyquist（400 Hz）** |

450 Hz 成分是本版新增的。**沒有它，1000 → 800 Hz 的轉換圖就毫無意義**：新 Nyquist 是 400 Hz，若訊號裡沒有高於 400 Hz 的成分，混疊根本不可能發生，整張圖只能證明「什麼都沒發生」。記錄功率實測 0.687774。

**工具**：SciPy 的 `decimate`（含其內建的抗混疊 FIR）、`firwin`、`freqz`、`resample_poly`、`upfirdn`；PyWavelets 的 `Wavelet('db4').filter_bank`（分析與合成濾波器）；樣式取自共用的 `scripts/theme.py`。

**實作要點**：
1. **複合濾波器必須先被證明**。`resample_poly` 不匯出它的核，所以本文依文件重建 $h = \mathrm{firwin}(2\cdot10\max(L,M)+1,\ 1/\max(L,M))\times L$，再用「手動 `upfirdn` 的輸出必須逐點等於 `resample_poly`」來驗證：**410 個樣本的最大差異 0.000e+00**。這一步同時把兩個容易被忽略的細節釘死——前導補零使保留的輸出樣本落在核的**中心**（本文：前補 5 個零、丟棄前 11 個原始輸出）。
2. **`upfirdn` 的引數順序是 `(h, x)`**。舊版寫成 `upfirdn(x, h)`。所有舊呼叫都是 `up=down=1`，此時卷積可交換所以結果相同——但這顆雷只在有人寫入 `up=2` 的那天爆炸。本文全部改成正確順序，並且全部只以 `up=down=1` 呼叫（多相分支的效率只做算式計數）。
3. **混疊振幅用相量推導計算，並與量測對照**。腳本逐一分量印出摺疊頻率與相位符號，並把解析和 1.1000 與實測 1.095754 並列。
4. **降取樣與內插的圖共享同一條頻率軸**（0–500 Hz），而內插面板另開 0–2 $f_s$ 的軸——因為鏡像本來就存在於舊 Nyquist 之外，共用軸會讓整個現象落在視窗外。舊版的內插面板正是設成 `xlim(0, 1000)`，即恰好等於**舊** Nyquist，因此**一個鏡像都沒顯示**。
5. **重建誤差以 ulp 表示**。腳本同時印出 MSE、MSE/訊號功率、以及以雙精度解析度 $\epsilon = 2.220\times10^{-16}$ 為單位的 ulp 數，避免報出一個會隨無關程式碼重排而變動的數字。
6. **圖的座標軸單位必須與資料一致**。本版在修正時發現舊版把面板 (c) 的資料以 kHz 給出卻把 `xlim` 寫成 Hz，整條曲線因此落在軸範圍之外而**完全不見**——但圖例仍然照畫，所以圖「看起來」正常。兩處現在都統一為 Hz。
7. **複合濾波器在 $L f_s$ 上求值，且端到端增益是 $\lvert H\rvert/L$**。這是本版在實作中發現的第二個真實錯誤：舊版以輸入取樣率求值，於是 450 Hz 被報成 -70.20 dB（正確的端到端值是 -30.57 dB）、150 Hz 被報成 -57.00 dB（正確值是 -0.00 dB）。腳本同時印出 $\lvert H\rvert$ 與 $\lvert H\rvert/L$，並且用 $N = 65536$ 的長記錄交叉驗證 450 Hz 的衰減量（預測 -30.57 dB 對實測 -30.56 dB），同時指出 $N = 512$ 的短記錄低估了 1.96 dB。
8. **報告輸出真正擁有的頻率**。450 Hz 高於輸出記錄的 Nyquist，因此**輸出裡沒有 450 Hz 成分**；它的能量落在 $800 - 450 = 350$ Hz。腳本的分量表因此多一欄「lands at」，圖 (b) 也把殘留畫在 350 Hz 而不是在 450 Hz。

**Data**: a single deterministic signal of four known tones at $f_s = 1000$ Hz, $N = 512$:

| Component | Amplitude | Position |
|-----------|-----------|----------|
| 50 Hz | 1.0 | Below the new Nyquist |
| 150 Hz | 0.5 | Below the new Nyquist |
| 300 Hz | 0.3 | Below the new Nyquist |
| **450 Hz** | **0.2** | **Above the 400 Hz Nyquist of the 800 Hz rate** |

The 450 Hz component is new: without it the 1000 → 800 Hz conversion figure cannot demonstrate anything, because aliasing would be impossible and the whole plot could only show that nothing happened. Measured record power 0.687774.

**Tools**: SciPy's `decimate` (including its built-in anti-alias FIR), `firwin`, `freqz`, `resample_poly` and `upfirdn`; PyWavelets' `Wavelet('db4').filter_bank` for the analysis and synthesis filters; styling from the shared `scripts/theme.py`.

**Implementation highlights**:
1. **The composite filter is proved before it is drawn.** `resample_poly` does not export its kernel, so $h = \mathrm{firwin}(2\cdot10\max(L,M)+1,\ 1/\max(L,M))\times L$ is rebuilt from the documentation and then required to reproduce `resample_poly` sample for sample: **maximum difference 0.000e+00 over 410 samples**. This step also pins down two easily missed details — leading zero-padding that centres the retained output samples on the kernel (here 5 zeros prepended, the first 11 raw outputs discarded).
2. **The `upfirdn` signature is `(h, x)`.** The old code wrote `upfirdn(x, h)`. Every old call used `up=down=1`, where convolution commutes and the result is identical — but that landmine only detonates the day someone writes `up=2`. All calls here use the correct order, and all use `up=down=1` (the polyphase branch savings are counted algebraically, not benchmarked).
3. **Aliased amplitudes are computed from the phasor derivation and checked against measurement.** The script prints the folded frequency and phase sign per component and puts the analytic sum 1.1000 beside the measured 1.095754.
4. **The decimation panels share one frequency axis** (0–500 Hz) while the interpolation panel opens a 0–$2f_s$ axis, because the images live beyond the old Nyquist and a shared axis pushes the whole phenomenon off-screen. The old interpolation panel was set to `xlim(0, 1000)` — exactly the **old** Nyquist — and therefore displayed **not a single image**.
5. **Reconstruction error is reported in ulps.** The script prints the MSE, the MSE over signal power, and the count in units of the double-precision resolution $\epsilon = 2.220\times10^{-16}$, so no number is quoted that an unrelated reordering could change.
6. **Axis units must match the data.** While fixing panel (c) it emerged that the old code plotted the data in kHz while writing `xlim` in Hz, so the entire curve fell outside the axis range and was **invisible** — while the legend still drew, so the figure "looked" fine. Both are now in Hz.
7. **The composite filter is evaluated at $Lf_s$, and the end-to-end gain is $|H|/L$.** This is the second genuine error found here: evaluating at the input rate reported 450 Hz at -70.20 dB (correct end-to-end value -30.57 dB) and 150 Hz at -57.00 dB (correct -0.00 dB). The script prints both $|H|$ and $|H|/L$, and cross-checks the 450 Hz suppression on an $N = 65536$ record (predicted -30.57 dB, measured -30.56 dB), noting that the short $N = 512$ record under-reports it by 1.96 dB.
8. **Report the frequency the output actually owns.** 450 Hz is above the output record's Nyquist, so **the output contains no 450 Hz component at all**; its energy lands at $800 - 450 = 350$ Hz. The component table therefore carries a "lands at" column, and panel (b) draws the residual at 350 Hz rather than at 450 Hz.

---

# Python Implementation & Visualization 實作與視覺化

```python
# ---- the composite anti-alias filter, rebuilt AND proved ----------------
# scipy never exports it, so rebuild from the documented design, then require
# that a hand-rolled upfirdn reproduce resample_poly sample for sample.
MAX_RATE = max(UP, DOWN)                                  # 5
HALF_LEN = 10 * MAX_RATE                                  # 50
H_RP = firwin(2 * HALF_LEN + 1, 1.0 / MAX_RATE,
              window=("kaiser", 5.0)) * UP                # 101 taps, DC gain 4
w_rp, H_rp = freqz(H_RP, worN=16384, fs=FS * UP)          # h runs at L*fs

# Two details invisible in the output alone, and both needed:
N_PRE_PAD    = DOWN - HALF_LEN % DOWN                     # 5 zeros prepended
N_PRE_REMOVE = (HALF_LEN + N_PRE_PAD) // DOWN             # 11 raw outputs dropped
N_OUT = (N * UP) // DOWN + bool((N * UP) % DOWN)          # 410
_ref  = resample_poly(SIG, UP, DOWN, window=("kaiser", 5.0))
_mine = upfirdn(np.concatenate([np.zeros(N_PRE_PAD), H_RP]), SIG,
                up=UP, down=DOWN)[N_PRE_REMOVE:N_PRE_REMOVE + N_OUT]
_kern_match = float(np.max(np.abs(_ref - _mine)))         # 0.000e+00  <- the proof

# ---- aliasing is a PHASOR sum, so track the phase, not just the magnitude --
# sin(2*pi*(f/fs_out)*m) = sign(r) * sin(2*pi*|r|*m/fs_out) with
# r = f - round(f/fs_out)*fs_out.
def alias_fold(f, fs_out):
    residue = f - round(f / fs_out) * fs_out
    return abs(residue), float(np.sign(residue))          # (folded Hz, +/-1)

# 50 Hz (A=1.0) -> phase 0, +1.0 ;  300 Hz (A=0.3) -> phase 0, +0.3
# 450 Hz (A=0.2) -> phase pi, -0.2          analytic sum +1.1000
#                                               measured  1.095754

# ---- |H| must be evaluated at the rate h actually runs at -----------------
# h is designed for fs but upfirdn applies it at L*fs. On top of that,
# zero-stuffing has already divided every line by L, so the end-to-end gain of
# "zero-stuff then filter" is |H|/L, NOT |H|.
for f, _ in COMPONENTS:
    m = freq_response_at(H_RP, FS * UP, f)          # 4000 Hz, not 1000 Hz
    print(f"  {f:5.0f} Hz |H| = {m:8.5f} ({20*np.log10(m):+7.2f} dB)"
          f"  -> end-to-end |H|/{UP} = {m/UP:.5f} ({20*np.log10(m/UP):+7.2f} dB)")
#       50 Hz |H| =  4.00424 (+12.05 dB)  -> |H|/4 = 1.00106 ( +0.01 dB)
#      300 Hz |H| =  3.99722 (+12.04 dB)  -> |H|/4 = 0.99930 ( -0.01 dB)
#      450 Hz |H| =  0.11841 (-18.53 dB)  -> |H|/4 = 0.02960 (-30.57 dB)
# The last line is the one that matters: |H|/4 predicts -30.57 dB and a long
# record measures -30.56 dB. N = 512 gives -28.59 dB, under-reporting by 1.96 dB.

# ---- a component above the new Nyquist has no peak where it used to be ----
# 450 Hz cannot exist in an 800 Hz record; after decimation it lands on 350 Hz.
for f, a in COMPONENTS:
    folded = abs(f - round(f / FS_NEW) * FS_NEW)
    a2 = tone_amplitude(SIG_CONV, FS_NEW, folded)   # NOT at f
    #  50 Hz -> 0.996964 | 150 Hz -> 0.499116 | 300 Hz -> 0.296575
    # 450 Hz -> folds to 350 Hz -> 0.007432  (-28.59 dB, and -30.56 dB on a long record)

# ---- a decimated spectrum is periodic, so fold it to fill the shared axis --
def periodic_mag(f_view, f_src, mag_src, period):
    """One-sided magnitude of a rate-fs/period signal, drawn on 0..fs/2."""
    f_two = np.concatenate((-f_src[:0:-1], f_src))
    a_two = np.concatenate((mag_src[:0:-1], mag_src))
    wrapped = np.mod(f_view + period / 2, period) - period / 2
    return np.interp(wrapped, f_two, a_two)

# Stop just short of 500 Hz: it is an exact multiple of the 250 Hz replica
# period, so it lands back on DC and would draw as a false spike at the edge.
F_FOLD = np.arange(0.0, 500.0 + 1e-9, 0.25)

# ---- a two-channel perfect-reconstruction bank (db4) ----------------------
WAVELET = "db4"
Lo_D, Hi_D, Lo_R, Hi_R = [np.asarray(h)
                          for h in pywt.Wavelet(WAVELET).filter_bank]
PAD_MULT = 8

def pr_filter_bank(x, wavelet=WAVELET):
    """Analysis: filter, then keep every other sample from index L-1 -- the
    decimation phase that matches the synthesis. Synthesis: zero-stuff by 2,
    filter with the SYNTHESIS pair, add."""
    pad = PAD_MULT * Lo_D.size
    xp = np.concatenate([np.zeros(pad), x, np.zeros(pad)])
    v0 = upfirdn(Lo_D, xp)                    # note: (h, x), not (x, h)
    v1 = upfirdn(Hi_D, xp)
    y0 = v0[(Lo_D.size - 1)::2]
    y1 = v1[(Hi_D.size - 1)::2]
    u0 = np.zeros(2 * y0.size); u0[::2] = y0
    u1 = np.zeros(2 * y1.size); u1[::2] = y1
    return upfirdn(Lo_R, u0) + upfirdn(Hi_R, u1), y0, y1, pad

# Delay compensation MEASURED from an impulse, not assumed: the two subbands
# are otherwise misaligned by the high-pass group delay before being summed.
probe = np.zeros(4 * N); probe[2 * N] = 1.0
h_bank, _, _, _ = pr_filter_bank(probe)
DELAY = int(np.argmax(np.abs(h_bank))) - 2 * N
XHAT, Y0, Y1, _ = pr_filter_bank(SIG)
XHAT_ALIGNED = XHAT[DELAY:DELAY + N]
MSE_PR = float(np.mean((XHAT_ALIGNED - SIG) ** 2))

# A bare MSE is misleading here: its last digits move if an unrelated line is
# reordered. In ulps the claim is stable.
_ulps = MSE_PR / (np.finfo(float).eps * np.mean(SIG ** 2))   # 1.05e-16
```

![降取樣與內插](assets/fig12_decimation.png)

*Figure 1 — 降取樣與內插。(a) 原訊號（0–500 Hz 與 (b)(c) 共用同一軸），以及 $f_s/2M = 125$ Hz 的新 Nyquist 虛線；(b) **直接降取樣 4 倍：300 Hz 與 450 Hz 同時摺疊到 50 Hz，而這是相量和——300 Hz 同相貢獻 +0.3、450 Hz 反相貢獻 -0.2，解析和 1.1000 對實測 1.095754，50 Hz 因此讀到 +0.82 dB 而非想要的 -0.03 dB**（若相位相反，同樣的振幅會給出 1.50 倍），整個圖樣以 250 Hz 為週期重複；(c) 先濾波再降取樣：混疊消失，50 Hz 保留在 0.995353，150 Hz 衰減 **-55.41 dB** 後以 0.003021 殘留在 100 Hz；(d) 內插 2 倍且不濾波——鏡像位於 $f_s \pm f$，因此必須把軸開到 0–$2f_s$ 才看得見*

*Figure 1 — Decimation and interpolation. (a) The original, sharing one 0–500 Hz axis with (b) and (c), with the new Nyquist $f_s/2M = 125$ Hz marked. (b) **Naive decimation by 4: 300 Hz and 450 Hz both fold onto 50 Hz, and this is a phasor sum — 300 Hz contributes +0.3 in phase and 450 Hz contributes -0.2 antiphase, so the analytic sum is 1.1000 against a measured 1.095754, and 50 Hz reads +0.82 dB instead of the intended -0.03 dB** (adverse phases would give 1.50x from the same magnitudes); the whole pattern repeats with a 250 Hz period. (c) Filter first: the aliases are gone, 50 Hz survives at 0.995353, and 150 Hz is attenuated **-55.41 dB** yet still leaves 0.003021 at 100 Hz. (d) Interpolation by 2 with no filter — the images sit at $f_s \pm f$, so the axis has to open to 0–$2f_s$ before any of them is visible*

![1000 → 800 Hz 的有理數轉換](assets/fig12_rate_conversion.png)

*Figure 2 — 1000 → 800 Hz 的有理數轉換。(a) 轉換前四個成分，500 Hz 以上不存在任何東西；(b) 轉換後：**450 Hz 高於新 Nyquist 400 Hz，因此它在這張圖上沒有峰**——它的能量在降取樣後落到 $800 - 450 = 350$ Hz，實測殘留 0.007432 以 ▼ 標在 350 Hz，400–500 Hz 的空白帶被淡紅標示並註明「800 Hz 記錄裡沒有任何東西能活在 400 Hz 以上」；(c) 複合抗混疊濾波器（101 taps，**由 0.000e+00 的逐點重現證明就是 `resample_poly` 所用的核**），通帶位於 +12.04 dB（因為核被乘上 up = 4），正確截止 400 Hz 與錯誤的 100 Hz 並列*

*Figure 2 — Rational conversion 1000 → 800 Hz. (a) The four components before conversion, with nothing above 500 Hz. (b) After: **450 Hz lies above the new Nyquist of 400 Hz and therefore has no peak in this panel** — after decimation its energy lands at $800 - 450 = 350$ Hz, where the measured residual 0.007432 is marked with a ▼, and the empty 400–500 Hz band is shaded and annotated "nothing can live above 400 Hz in an 800 Hz record". (c) The composite anti-alias filter (101 taps, **proved to be the kernel `resample_poly` uses by a sample-for-sample reproduction with 0.000e+00 difference**), its passband sitting at +12.04 dB because the kernel is scaled by up = 4, with the correct 400 Hz cutoff and the wrong 100 Hz one side by side*

![db4 兩通道完全重構濾波器組](assets/fig12_filterbank.png)

*Figure 3 — `db4` 兩通道完全重構濾波器組。(a) 四個濾波器與整組傳遞函數 $|T| = \tfrac12(G_0H_0 + G_1H_1)$，後者在整個頻帶恆為 1.000000；(b) 原訊號與重建訊號疊加，延遲由脈衝量測為 64 個樣本（全部來自前導補零，濾波器本身的內在延遲為 0），MSE = 1.60e-32；(c) 殘差與兩個子帶（都在 $f_s/2$）*

*Figure 3 — The two-channel perfect-reconstruction bank (`db4`). (a) The four filters and the bank's transfer function $|T| = \tfrac12(G_0H_0 + G_1H_1)$, constant at 1.000000 across the band. (b) Original and reconstruction overlaid, with the delay **measured** from an impulse at 64 samples (all of it leading zero-padding; the bank's own intrinsic delay is 0) and MSE = 1.60e-32. (c) The residual and the two subbands, both at $f_s/2$*

---

# Results 結果

**抗混疊濾波器**：`decimate(q=4, ftype='fir')` 使用 **81 taps 的 Kaiser(5) 窗**，截止在恰好等於新 Nyquist 的 125 Hz。逐點量測 $|H|$：50 Hz 得 0.999960（**-0.00 dB**，通帶幾乎無失真）、150 Hz 得 0.001696（**-55.41 dB**）、300 Hz 得 0.000191（**-74.36 dB**）、450 Hz 得 0.000122（**-78.25 dB**）。**通帶也不是完全免費的**：50 Hz 損失 0.00 dB 的通帶下垂。150 Hz 被**衰減 -55.41 dB 而非移除**，它以 0.003021 的振幅殘留在 100 Hz——這是「衰減不等於消除」的實證。

**這個 0.003021 要怎麼讀**：直接用 $-55.41$ dB 乘上原始振幅 0.5 只會得到 $8.48\times10^{-4}$，比實測小 3.56 倍。差額來自**有限長度記錄的頻譜洩漏**，不是濾波器行為。四個成分的共同週期是 $1/50$ s（$f_s = 1000$ Hz 下 20 個樣本），而 $N = 512$ 只含 25.6 個週期，於是單一 DFT bin 的讀數同時帶進了鄰近 50 Hz 分量（振幅 1.0，比殘留大 300 倍）的洩漏。掃描記錄長度可以把兩者分開：

| $N$ | 週期數 | 50 Hz（Hann） | 100 Hz（單一 bin） | 100 Hz（Hann） |
|---|---|---|---|---|
| 512 | 25.6 | 0.902385 | **0.003021** | 0.001081 |
| 520 | 26.0 | 0.999913 | 0.005649 | 0.001128 |
| 5200 | 260.0 | 0.999909 | 0.000994 | 0.001118 |
| 52000 | 2600.0 | 0.999909 | 0.001091 | 0.001118 |

一旦記錄在整數個週期上收尾且讀值加上窗函數，各種長度都收斂到 $\approx 1.1\times10^{-3}$，與濾波器預測的 $8.48\times10^{-4}$ 同量級。**結論不變但更精確**：抗混疊濾波器確實把 150 Hz 衰減了約 55 dB 而非消除它；圖 1(c) 的 0.003021 則是這個衰減再加上 512 點記錄的洩漏。

**混疊是相量和，逐相位驗證**：降取樣 4 倍後，300 Hz 與 450 Hz **都**摺疊到 50 Hz，150 Hz 摺疊到 100 Hz。摺疊後的相位由餘數符號決定（$r = f - \mathrm{round}(f/250)\cdot 250$）：

| 成分 | 振幅 | 摺疊後頻率 | 餘數 $r$ | 相位 | 貢獻 |
|------|------|-----------|---------|------|------|
| 50 Hz | 1.0 | 50 Hz | +50 | 0 | **+1.0** |
| 300 Hz | 0.3 | 50 Hz | +50 | 0 | **+0.3** |
| 450 Hz | 0.2 | 50 Hz | -50 | $\pi$ | **-0.2** |
| | | | | 解析和 | **+1.1000** |

實測 50 Hz 振幅 **1.095754**，與解析值差 4.2e-03（記錄洩漏），而單獨的 50 Hz 成分實測為 0.996689。因此直接降取樣讓 50 Hz 產生 **+0.82 dB、+0.099 絕對振幅**的誤差——**而且誤差的正負號取決於相位**：同樣的振幅若相位排列不利會給出 1.5，即 **1.50 倍**。正確降取樣後 50 Hz 保留在 **0.995353**，兩個混疊都消失。

**有理數轉換的振幅帳**：`resample_poly(up=4, down=5)` 給出 512 → **410** 個樣本（依精確時長會是 409.6，因此向上取整）。逐成分實測（注意「lands at」一欄）：

| 成分 | 原始 | 轉換後落在 | 轉換後振幅 | 變化 |
|------|------|-----------|-----------|------|
| 50 Hz | 0.9967 | 50 Hz | 0.996964 | **0.00 dB** |
| 150 Hz | 0.4996 | 150 Hz | 0.499116 | **-0.01 dB** |
| 300 Hz | 0.2970 | 300 Hz | 0.296575 | **-0.01 dB** |
| **450 Hz** | 0.1998 | **350 Hz** | **0.007432** | **-28.59 dB** |

三個帶內成分的振幅變化都在 0.01 dB 內，因此 **`resample_poly` 不引入 $\sqrt{L}$ 增益**。這個因子只在手寫零戳加未正規化核時出現，而本文把它量了出來：記錄功率從 0.687774 降到 0.343887（**恰好除以 $L = 2$**），50 Hz 振幅從 0.9967 降到 **0.4693**（**也恰好除以 $L = 2$**，因為 $Y_u(e^{j\omega}) = X(e^{jL\omega})/L$）；把同一個核乘上 $L = 2$ 則得 **0.9386**，回到原始值，差異正好 **+6.02 dB** $= 20\log_{10}2$。**內插核差一個 $L$ 倍就是差 $L$ 倍振幅，而且完全靜默——除非你把重建後的振幅量出來。**

**450 Hz 落在 350 Hz，不在 450 Hz**。450 Hz 高於輸出記錄的 Nyquist，因此輸出**根本沒有** 450 Hz 成分；降取樣後它落在 $800 - 450 = 350$ Hz。（在 800 Hz 記錄上量「450 Hz」會得到同一個數字，因為 $450 \equiv -350 \pmod{800}$ 是同一個實正弦的共軛搭檔——但引用一個輸出根本無法包含的頻率是無意義的。）

**複合濾波器已被證明，且必須在它執行的取樣率上求值**：`resample_poly` 的核是 **101 taps**（$= 2\cdot10\max(L,M)+1$）、Kaiser(5)、截止為輸入取樣率的 $1/\max(L,M) = 1/5$、**DC 增益 4.000000**（即乘上 $L$）。手動 `upfirdn` 重現其輸出的最大差異為 **0.000e+00（全部 410 個樣本）**。相對對齊的兩個細節也被釘死：**前導補 5 個零、丟棄前 11 個原始輸出**。兩個截止約束在此都給 400 Hz：$h$ 在 $L f_s = 4000$ Hz 下套用故自身上限為 $(1/5)(4000/2) = 400$ Hz，輸出空間為 $(L/M)f_s/2 = 400$ Hz，取小為 **400 Hz**（舊公式的 100 Hz 低了 4 倍）。

關鍵在於 **$h$ 是在 $L f_s = 4000$ Hz 下執行的**，因此 $|H|$ 必須在 4000 Hz 上求值，而且「零戳 + 濾波」的端到端增益是 $|H|/L$：

| 成分 | $|H|$（在 4000 Hz 上求值） | 端到端 $|H|/4$ |
|------|---------------------------|---------------|
| 50 Hz | 4.00424 (**+12.05 dB**) | 1.00106 (**+0.01 dB**) |
| 150 Hz | 3.99982 (**+12.04 dB**) | 0.99995 (**-0.00 dB**) |
| 300 Hz | 3.99722 (**+12.04 dB**) | 0.99930 (**-0.01 dB**) |
| 450 Hz | 0.11841 (**-18.53 dB**) | 0.02960 (**-30.57 dB**) |

兩者相差恰好 12.04 dB，而這個因子**不是選用的**：零戳 4 倍把記錄功率除以 4（實測 0.687774 → 0.171943），把每條譜線的振幅也除以 4。**只報 $|H|$ 會把通帶高估、阻帶低估各 12.04 dB。** 核的通帶增益 +12.04 dB 存在的目的正是抵消這個因子，這就是 `resample_poly` 保持振幅而不乘上 $\sqrt{L}$ 的原因。

**450 Hz 的衰減量經過獨立交叉驗證**：$|H|/L$ 預測 **-30.57 dB**，而 $N = 65536$ 的長記錄實測 **0.005932，即 -30.56 dB**——相差 0.01 dB。$N = 512$ 的四成分記錄則給出 -28.59 dB，**低估了 1.96 dB**，因為相鄰成分洩漏進了 350 Hz 的量測。**單一短記錄不足以支撐一個衰減量的結論**，這是本篇第四個方法論教訓。

**完全重構**：`db4` 的分析與合成濾波器各 8 taps，$|H_0|^2 + |H_1|^2$ 在**整個頻帶**都是 2.000000000000（不只是在 DC——這是正交對保證的）。用脈衝量測的重建延遲為 **64 個樣本，其中 64 來自前導補零、濾波器本身的內在延遲為 0**——這與 PR 條件一致（純增益、純延遲），而且是**量測**出來的，因為兩個子帶在相加前會被高通群延遲錯開。脈衝增益 1.000000000000000，$|T(e^{j\omega})|$ 在整個頻帶為 1.000000000000000。重建 MSE **1.597837e-32**，佔訊號功率 2.323e-32，相當於 **1.05e-16 個 ulp**（雙精度解析度為 2.220e-16）——**小於一次浮點捨入，即重構在雙精度下是精確的**。舊版印出的 0.178 是訊號功率的 26.7%。

**Anti-alias filter**: `decimate(q=4, ftype='fir')` uses an **81-tap Kaiser(5)** window with the cutoff placed exactly at the new Nyquist of 125 Hz. Measured point by point: $|H| = 0.999960$ at 50 Hz (**-0.00 dB**, essentially no passband distortion), 0.001696 at 150 Hz (**-55.41 dB**), 0.000191 at 300 Hz (**-74.36 dB**), 0.000122 at 450 Hz (**-78.25 dB**). **The passband is not free either**: 50 Hz loses 0.00 dB of droop. The 150 Hz component is **attenuated by -55.41 dB, not removed** — it leaves 0.003021 of amplitude at 100 Hz, which is direct evidence that attenuation is not erasure.

**How to read that 0.003021**: multiplying the original amplitude 0.5 by -55.41 dB gives $8.48\times10^{-4}$, a factor of 3.56 below the measurement. The difference is **leakage from the finite record**, not filter behaviour. The four tones share a period of $1/50$ s (20 samples at $f_s = 1000$ Hz) and $N = 512$ holds only 25.6 of those, so a single DFT bin also picks up the neighbouring 50 Hz tone, whose amplitude of 1.0 is 300 times larger than the residue. Sweeping the record length separates the two:

| $N$ | periods | 50 Hz (Hann) | 100 Hz (single bin) | 100 Hz (Hann) |
|---|---|---|---|---|
| 512 | 25.6 | 0.902385 | **0.003021** | 0.001081 |
| 520 | 26.0 | 0.999913 | 0.005649 | 0.001128 |
| 5200 | 260.0 | 0.999909 | 0.000994 | 0.001118 |
| 52000 | 2600.0 | 0.999909 | 0.001091 | 0.001118 |

Once the record closes on a whole period and the read is windowed, every length converges to $\approx 1.1\times10^{-3}$, the same order as the filter's predicted $8.48\times10^{-4}$. **The conclusion is unchanged but sharper**: the anti-alias filter does attenuate 150 Hz by about 55 dB rather than removing it, and the 0.003021 in Fig. 1(c) is that attenuation plus the leakage of a 512-point record.

**Aliasing is a phasor sum, verified phase by phase.** After decimation by 4 both 300 Hz and 450 Hz fold onto 50 Hz, and 150 Hz folds onto 100 Hz. The phase after folding is fixed by the sign of the residue $r = f - \mathrm{round}(f/250)\cdot 250$:

| Component | Amplitude | Folded frequency | Residue $r$ | Phase | Contribution |
|-----------|-----------|------------------|-------------|-------|--------------|
| 50 Hz | 1.0 | 50 Hz | +50 | 0 | **+1.0** |
| 300 Hz | 0.3 | 50 Hz | +50 | 0 | **+0.3** |
| 450 Hz | 0.2 | 50 Hz | -50 | $\pi$ | **-0.2** |
| | | | | Analytic sum | **+1.1000** |

50 Hz contributes **+1.0**, 300 Hz **+0.3** (both with $r = +50$, phase 0), and 450 Hz **-0.2** ($r = -50$, phase $\pi$). The measured 50 Hz amplitude is **1.095754**, within 4.2e-03 of the analytic value (record leakage), against 0.996689 for the tone alone. Naive decimation therefore puts a **+0.82 dB, +0.099 absolute error** on the 50 Hz component — and **the sign of that error depends on the phases**: the same magnitudes under adverse phases would give 1.5, a factor of **1.50x**. With proper decimation 50 Hz survives at **0.995353** and both aliases are gone.

**The amplitude bookkeeping of rational conversion**: `resample_poly(up=4, down=5)` returns 512 → **410** samples (the exact duration would give 409.6, so the length is ceiled). Measured per component, noting the "lands at" column: 50 Hz 0.9967 → 0.996964 (**0.00 dB**), 150 Hz 0.4996 → 0.499116 (**-0.01 dB**), 300 Hz 0.2970 → 0.296575 (**-0.01 dB**), and **450 Hz 0.1998 → 0.007432 (-28.59 dB) landing at 350 Hz**. All three in-band components hold their amplitude to within 0.01 dB, so **`resample_poly` introduces no $\sqrt{L}$ gain**. That factor appears only if you zero-stuff and filter by hand, and here it is measured: record power falls from 0.687774 to 0.343887 (**exactly a factor $1/L = 1/2$**) and the 50 Hz amplitude falls from 0.9967 to **0.4693** (**also exactly $1/L$**, because $Y_u(e^{j\omega}) = X(e^{jL\omega})/L$); the same kernel scaled by $L = 2$ gives **0.9386**, back to the original, a difference of exactly **+6.02 dB** $= 20\log_{10}2$. **A kernel wrong by a factor $L$ is an amplitude error of that same factor, and it is completely silent unless the reconstructed amplitudes are measured.**

| Component | Original | Lands at | Converted amplitude | Change |
|-----------|----------|----------|---------------------|--------|
| 50 Hz | 0.9967 | 50 Hz | 0.996964 | **0.00 dB** |
| 150 Hz | 0.4996 | 150 Hz | 0.499116 | **-0.01 dB** |
| 300 Hz | 0.2970 | 300 Hz | 0.296575 | **-0.01 dB** |
| **450 Hz** | 0.1998 | **350 Hz** | **0.007432** | **-28.59 dB** |

**450 Hz lands at 350 Hz, not at 450 Hz.** 450 Hz is above the output record's Nyquist, so the output contains **no** 450 Hz component at all; after decimation it sits at $800 - 450 = 350$ Hz. (Measuring a "450 Hz component" of an 800 Hz record returns the same number, since $450 \equiv -350 \pmod{800}$ are conjugate partners of the same real sinusoid — but quoting a frequency the output cannot contain is meaningless.)

**The composite filter is proved, and it must be evaluated at the rate it runs at**: the kernel is **101 taps** ($= 2\cdot10\max(L,M)+1$), Kaiser(5), cutoff $1/\max(L,M) = 1/5$ of the input rate, with **DC gain 4.000000** (scaled by $L$). A hand-rolled `upfirdn` reproduces `resample_poly` with a maximum difference of **0.000e+00 over all 410 samples**, and the two alignment details are pinned down as well: **5 zeros prepended, the first 11 raw outputs discarded**. Both cutoff constraints give 400 Hz here: $h$ runs at $Lf_s = 4000$ Hz so its own bound is $(1/5)(4000/2) = 400$ Hz, and the output room is $(L/M)f_s/2 = 400$ Hz, so the smaller is **400 Hz** against the old formula's 100 Hz.

Crucially, **$h$ runs at $Lf_s = 4000$ Hz**, so $|H|$ must be evaluated there, and the end-to-end gain of *zero-stuff then filter* is $|H|/L$:

| component | $|H|$ (evaluated at 4000 Hz) | end-to-end $|H|/4$ |
|-----------|----------------------------|-------------------|
| 50 Hz | 4.00424 (**+12.05 dB**) | 1.00106 (**+0.01 dB**) |
| 150 Hz | 3.99982 (**+12.04 dB**) | 0.99995 (**-0.00 dB**) |
| 300 Hz | 3.99722 (**+12.04 dB**) | 0.99930 (**-0.01 dB**) |
| 450 Hz | 0.11841 (**-18.53 dB**) | 0.02960 (**-30.57 dB**) |

The two differ by exactly 12.04 dB, and that factor is **not optional**: zero-stuffing by 4 divides the record power by 4 (measured 0.687774 → 0.171943) and divides every spectral line's amplitude by 4. **Quoting $|H|$ alone overstates the passband and understates the stopband by 12.04 dB each.** The kernel's +12.04 dB passband gain exists precisely to cancel that factor, which is why `resample_poly` preserves amplitude instead of multiplying it by $\sqrt{L}$.

**The 450 Hz suppression is cross-checked independently**: $|H|/L$ predicts **-30.57 dB** and a long $N = 65536$ record measures **0.005932, i.e. -30.56 dB** — a 0.01 dB agreement. The four-tone $N = 512$ record gives -28.59 dB and **under-reports the suppression by 1.96 dB**, because neighbouring tones leak into the 350 Hz measurement. **A single short record cannot support a suppression claim**, which is this article's fourth methodological lesson.

**Perfect reconstruction**: `db4` gives 8-tap analysis and synthesis filters with $|H_0|^2+|H_1|^2 = 2.000000000000$ **across the whole band**, not merely at DC — which is what an orthonormal pair guarantees. The reconstruction delay **measured** from an impulse is **64 samples, all 64 of it leading zero-padding and 0 of it the bank's own intrinsic delay** — consistent with PR (a pure gain and a pure delay), and measured rather than assumed precisely because the two subbands are misaligned by the high-pass group delay before being summed. Impulse gain 1.000000000000000 and $|T(e^{j\omega})| = 1.000000000000000$ across the band. The reconstruction MSE is **1.597837e-32**, 2.323e-32 of signal power, or **1.05e-16 ulps** against a double-precision resolution of 2.220e-16 — **below a single rounding error, so the reconstruction is exact in double precision**. The old version printed 0.178, which was 26.7% of the signal power.

---

# Discussion 討論

**截止頻率這件事值得單獨一節，因為它是本系列第四次栽在同一類錯誤上：常數因子錯了，而且圖照樣漂亮。** 本系列先後栽過 PSD 的 $2\pi$、Yule-Walker 的真值產生器、以及 26.7% 的「完美重構」。這次的教訓是：**一個濾波器響應圖無法證明截止頻率是對的**，因為錯 4 倍的截止只會讓轉移帶出現在錯誤的位置，而曲線仍然是那個形狀。唯一的防線是**推導 + 對照兩個獨立來源**——本文推導出 $\min(f_s/2, (L/M)f_s/2)$，並且把它與 SciPy 實際使用的核（逐點重現驗證過的）放在一起比較。

**「只在 $L=1$ 時正確」比「數值不巧」是更強的指控。** 舊公式 $f_s/(2\max(L,M))$ 裡沒有 $L/M$，所以它對同一個 $f_s$ 的不同轉換比率會給出相同的截止——這在物理上不可能，因為輸出取樣率就是 $(L/M)f_s$。反過來說，正確公式裡 $(L/M)f_s/2$ 這一項是**輸出空間的約束**，與 $h$ 本身的設計無關：它是「不要讓輸出摺回自己」的條件。把這兩個約束分開寫出來，是理解整件事最快的方法。

**`upfirdn(h, x)` 是一顆只在有人寫對引數時才爆的雷。** 舊版的參數寫反了，卻因為所有呼叫都是 `up=down=1` 而卷積可交換，所以**測試全部通過、數字全部正確**。這類錯誤比明顯的錯誤更危險，因為它讓錯誤的寫法留在程式碼裡，等著下一次有人需要真正的多相重取樣時才炸開——而那正是多速率處理最核心的用途。同理，**座標軸單位不一致**（kHz 的資料配 Hz 的 `xlim`）會讓整條曲線落在視窗外，而圖例照常畫出來，所以自動化的圖形檢查要檢的是**曲線是否在軸範圍內有資料**，不只是檔案是否生成。

**MSE 1.6e-32 這個數字本身沒有資訊量，有資訊量的是它的 ulp 次數。** 把一行無關程式碼重排，MSE 就從 1.597837e-32 變成 1.401023e-32——兩個都是「零」，但它們的差別純粹是浮點相加的順序。因此正確的寫法是**同時報出 ulp 數**（1.05e-16，小於雙精度解析度 2.220e-16），這是一個不隨無關改動而變動的陳述。反過來，舊版的 0.178 是**有意義**的錯誤數字，因為它是相對量：訊號功率的 26.7%。

**衰減與消除的差別在這裡是 55 dB，而不是無限大。** `decimate` 把截止放在恰好等於新 Nyquist 的位置，於是 150 Hz 只被衰減 -55.41 dB，並以 0.003021 殘留在 100 Hz。真實設計必須留轉移帶，通常把截止放在新 Nyquist 的 0.8 倍左右，因此**實際的衰減量還要更差一些**。本文之所以仍用 `decimate` 的預設值，是因為它讓「衰減不等於消除」這個觀念可以被量測，而不是被宣告。

**相量和這個發現的適用範圍比本文的訊號更廣。** 本文用三個成分摺疊到同一個頻率，是為了讓相位效應無法被忽略。在只有兩個成分互不重疊的常見情況下，相量和的效應較小，但**混疊誤差的正負號仍然取決於相位**——這表示「混疊後的振幅」不是一個可以從原振幅推導出來的量，任何只寫「$f_2$ 會混疊到 $f_1$」而不提相位的教材敘述，都省略了一個必要條件。

**$|H|$ 必須連同它執行的取樣率一起報告，因為零戳已經先拿走了一個 $L$。** 這是本篇在實作中發現的第二個真實錯誤，也是最容易犯的一個：濾波器的係數是依輸入取樣率設計的，人們自然會在輸入取樣率上求它的響應——但 `upfirdn` 是在 $Lf_s$ 下套用它，而在那個域裡「零戳 + 濾波」的端到端增益是 $|H|/L$。本文以 450 Hz 成分作為判準：$|H|/4$ 預測 -30.57 dB，長記錄實測 -30.56 dB，而 $|H|$ 本身只給 -18.53 dB。**那 12.04 dB 的差異恰恰就是零戳的效果**，所以它不是一個可以在報告時省略的約定。更一般地，**任何「濾波器增益」的陳述都必須說明它是單獨的 $|H|$ 還是包含了前置操作的端到端增益**，否則兩者相差 $20\log_{10}L$ dB，而 $L=4$ 時就是 12 dB——足以讓一個正確的結論變成錯誤的。

**要報告輸出真正擁有的頻率，因為被衰減的成分並沒有消失，它搬家了。** 450 Hz 在 800 Hz 記錄裡不可能存在；降取樣之後它的能量落在 350 Hz。若在輸出上量「450 Hz 成分」，會得到一個真實的數字（因為 $450 \equiv -350 \pmod{800}$ 是同一個實正弦的共軛搭檔），但那個數字**描述的是一個輸出不包含的頻率**。這正是圖 (b) 曾經畫出一個 450 Hz 峰的原因——那個峰不是量測，而是憑空捏造。**教學上更嚴格的規則是：任何落在新 Nyquist 以上的成分，都必須同時報出它摺疊到哪裡。**

The cutoff deserves its own section because it is the fourth time this series has tripped on the same class of error: **a wrong constant factor, with the figure still looking fine.** This series has previously produced a wrong $2\pi$ in a PSD normalisation, a buggy ground-truth generator, and a "perfect reconstruction" carrying 26.7% error. The lesson here is that **a filter-response plot cannot certify a cutoff**: a cutoff wrong by 4x only moves the transition band, and the curve keeps exactly the same shape. The only defence is derivation plus an independent cross-check — here the derived $\min(f_s/2, (L/M)f_s/2)$ is compared against SciPy's actual kernel, which was itself verified by sample-for-sample reproduction.

**"Correct only when $L=1$" is a stronger accusation than "unlucky numbers".** The old formula $f_s/(2\max(L,M))$ contains no $L/M$, so it assigns the same cutoff to every conversion ratio at a given $f_s$ — physically impossible, since the output rate *is* $(L/M)f_s$. Conversely the $(L/M)f_s/2$ term in the correct formula comes from a constraint entirely independent of $h$'s design: it is the "do not let the output fold back onto itself" condition. Writing those two constraints apart is the fastest route to understanding the whole thing.

**`upfirdn(h, x)` is a landmine that only detonates when someone writes the arguments correctly.** The old code had them reversed and every call used `up=down=1`, where convolution commutes — so **every test passed and every number was right**. Such errors are more dangerous than obvious ones because they leave the wrong call in the code until the day someone needs genuine polyphase resampling, which is the central use of multirate processing in the first place. The same applies to mismatched axis units: data in kHz against an `xlim` in Hz puts the entire curve outside the axes while the legend still draws, so an automated figure check must verify that **the curves carry data inside the axis range**, not merely that a file was produced.

**An MSE of 1.6e-32 carries no information; the ulp count does.** Reorder one unrelated line and it becomes 1.401023e-32 — both are "zero", and the only difference is the order of floating-point additions. The correct report therefore quotes the **ulp count** (1.05e-16, against a double resolution of 2.220e-16), which is stable under unrelated edits. The old 0.178, by contrast, was a *meaningful* error number, because it was relative: 26.7% of the signal power.

**Attenuation versus erasure differs by 55 dB here, not by infinity.** `decimate` places the cutoff exactly at the new Nyquist, so 150 Hz is only attenuated by -55.41 dB and leaves 0.003021 at 100 Hz. A real design must allow a transition band and typically places the cutoff near 0.8 of the new Nyquist, so the practical attenuation is **worse** than this. The default is kept precisely because it makes "attenuation is not erasure" something that can be measured rather than asserted.

**The phasor-sum finding generalises beyond this signal.** Three components were folded onto one frequency here because that makes the phase effect impossible to miss. With two non-overlapping components the phasor effect is smaller, but **the sign of the aliasing error still depends on phase** — which means "the aliased amplitude" is not a quantity derivable from the original magnitudes. Any textbook sentence that says "$f_2$ aliases onto $f_1$" without mentioning phase is omitting a necessary condition.

**$|H|$ must be quoted together with the rate it is evaluated at, because zero-stuffing already removed a factor $L$.** This is the second genuine error found here and the easiest to make: the coefficients are designed for the input rate, so one naturally evaluates the response there — but `upfirdn` applies them at $Lf_s$, and in that domain the end-to-end gain of *zero-stuff then filter* is $|H|/L$. The 450 Hz component is the arbiter: $|H|/4$ predicts -30.57 dB and a long record measures -30.56 dB, while $|H|$ alone gives only -18.53 dB. **That 12.04 dB gap is precisely the effect of zero-stuffing**, so it is not a convention one may drop from a report. More generally, **any statement about "filter gain" must say whether it means $|H|$ alone or the end-to-end gain including the preceding operation**, because the two differ by $20\log_{10}L$ dB — 12 dB at $L=4$, enough to turn a correct conclusion into a wrong one.

**Report the frequency the output actually owns, because an attenuated component does not vanish — it moves.** 450 Hz cannot exist in an 800 Hz record; after decimation its energy sits at 350 Hz. Measuring a "450 Hz component" of the output returns a real number (since $450 \equiv -350 \pmod{800}$ are conjugate partners of the same real sinusoid), but that number **describes a frequency the output does not contain**. This is exactly how panel (b) came to draw a 450 Hz peak: that peak was not a measurement but a fabrication. **The stricter rule for teaching is that any component above the new Nyquist must be reported together with the frequency it folds onto.**

---

# Conclusion 結論

本文把多速率處理從「公式與操作」變成一組可驗證的量測，並且示範了三個只有量測才會浮現的結論。讀者現在應能：

1. **推導**降取樣與內插的頻域效果（$Y(f) = \frac1M\sum_k X(f - kf_s/M)$ 與鏡像 $k f_s \pm f$），並**推導混疊後的相量關係** $r = f - \mathrm{round}(f/f_{\text{new}})f_{\text{new}}$，說明相位在 $r < 0$ 時翻轉，因此混疊誤差是相量和且正負號由相位決定。
2. **推導複合抗混疊截止頻率** $\min(f_s/2, (L/M)f_s/2)$，說明它來自兩個獨立約束（濾波器在 $Lf_s$ 下套用所給出的自身上限、以及輸出可用空間），並證明舊公式只在 $L = 1$ 時正確。
3. **說明「衰減不等於消除」**：截止恰好落在新 Nyquist 時 150 Hz 只被衰減 -55.41 dB 而仍殘留 0.003021，而真實設計的轉移帶只會更差。
4. **解釋多相分解的效率來源**並以操作次數計數（$L=4, M=5$ 時約 19.4 倍），同時說明這是算式計數而非量測結果。
5. **重建 `resample_poly` 的複合濾波器並證明它**（逐點重現，最大差異 0.000e+00），解釋前導補零與輸出截斷這兩個不可從輸出看出、卻決定對齊的細節，並說明**端到端增益是 $|H|/L$ 而非 $|H|$**（在 $Lf_s$ 上求值）。
6. **量測零戳的振幅帳**（記錄功率**與每條譜線振幅**都除以 $L$）與**內插核的 $L$ 倍振幅誤差**（+6.02 dB），說明為何 `resample_poly` 不引入 $\sqrt{L}$ 增益。
7. **實作兩通道完全重構濾波器組**，以脈衝量測（而非假設）延遲補償，並且**以 ulp 而非裸 MSE 表達重構精度**。
8. **辨認三類只在特定情況下才出現的錯誤**：引數順序在 `up=down=1` 時被卷積可交換性掩蓋；座標軸單位不一致會讓曲線落在視窗外卻仍產生檔案；以及把零戳誤記成「只掉功率不掉振幅」。

This article turns multirate processing from a set of formulas and operations into a set of verifiable measurements, and three conclusions appear only once things are measured. Readers should now be able to:

1. **Derive** the frequency-domain effect of decimation and interpolation ($Y(f) = \frac1M\sum_k X(f - kf_s/M)$ and the images at $k f_s \pm f$), and **derive the phasor relation** $r = f - \mathrm{round}(f/f_{\text{new}})f_{\text{new}}$, explaining that the phase flips when $r < 0$ so the aliasing error is a phasor sum whose sign is set by phase.
2. **Derive the composite anti-alias cutoff** $\min(f_s/2, (L/M)f_s/2)$ from two independent constraints — the filter's own bound when applied at $Lf_s$, and the room available in the output — and show the old formula is correct only when $L = 1$.
3. **Explain that attenuation is not erasure**: with the cutoff exactly at the new Nyquist, 150 Hz is only attenuated by -55.41 dB and still leaves 0.003021, and a real transition band only makes it worse.
4. **Explain where polyphase efficiency comes from** and count it in operations (about 19.4x for $L=4, M=5$), while stating plainly that this is an algebraic count rather than a measurement.
5. **Rebuild `resample_poly`'s composite filter and prove it** by sample-for-sample reproduction (maximum difference 0.000e+00), explain the leading zero-padding and output trimming that govern alignment yet are invisible in the output, and show that **the end-to-end gain is $|H|/L$, not $|H|$** (evaluated at $Lf_s$).
6. **Measure zero-stuffing's amplitude bookkeeping** (both the record power **and every spectral line's amplitude** are divided by $L$) and the **$L$-fold interpolation-kernel amplitude error** (+6.02 dB), explaining why `resample_poly` introduces no $\sqrt{L}$ gain.
7. **Implement a two-channel perfect-reconstruction bank**, measure the delay compensation from an impulse rather than assuming it, and **express reconstruction accuracy in ulps rather than as a bare MSE**.
8. **Recognise three error classes that appear only in specific circumstances**: argument order hidden by commutativity whenever `up=down=1`; mismatched axis units that place a curve outside the axes while still producing a file; and remembering zero-stuffing as "the power drops but the amplitude does not".

---

# Appendix 附錄

## 完整程式碼 Full Code

本章所有程式碼整合在 `scripts/12_multirate_demo.py`，產生三張圖：`assets/fig12_decimation.png`、`assets/fig12_rate_conversion.png`、`assets/fig12_filterbank.png`。腳本內 `freq_response_at()` 與 `tone_amplitude()` 是**所有振幅量測的唯一實作**（因此「每個數字都用同一把尺量」），`alias_fold()` 是相量摺疊的唯一出處，`periodic_mag()` 負責把降取樣後的週期性譜畫滿共用的頻率軸，`pr_filter_bank()` 是濾波器組的唯一實作。腳本依序印出：截止頻率兩個公式的對照、抗混疊濾波器的逐點響應、直接與正確降取樣的摺疊與相量分析、有理數轉換的振幅表、零戳與內插核的功率帳、複合濾波器的設計與 **0.000e+00 的逐點驗證**、以及濾波器組的延遲、增益、MSE 與 ulp 數。改動 `COMPONENTS` 加入更高頻的成分可直接看到抗混疊濾波器開始作用；把 `UP` 改成 1 則可驗證練習 2 所述的「舊公式只在 $L=1$ 時正確」。

All code from this article is consolidated in `scripts/12_multirate_demo.py`, which produces three figures: `assets/fig12_decimation.png`, `assets/fig12_rate_conversion.png` and `assets/fig12_filterbank.png`. `freq_response_at()` and `tone_amplitude()` are the **only implementations of amplitude measurement** (so every number is measured with the same ruler), `alias_fold()` is the single source of the phasor fold, `periodic_mag()` draws a decimated spectrum across the shared frequency axis, and `pr_filter_bank()` is the only filter-bank implementation. The script prints, in order: the two cutoff formulas side by side, the point-by-point anti-alias filter response, the fold and phasor analysis for naive and proper decimation, the amplitude table for rational conversion, the power bookkeeping of zero-stuffing and the interpolation kernel, the composite filter design with its **0.000e+00 point-by-point verification**, and finally the bank's delay, gain, MSE and ulp count. Adding a higher-frequency entry to `COMPONENTS` makes the anti-alias filter visibly do work; setting `UP` to 1 verifies the claim in Exercise 2 that the old formula is correct only when $L=1$.

> **想看本篇三道練習的完整解答？** 三題都有可執行的程式碼、量測結果表格，以及解釋機制（而非只給數字）的段落：[12_solutions.md 練習解答 →](../../solutions/12_solutions.md)

> **Looking for the worked solutions to this article's three exercises?** Each has runnable code, the measured numbers, and a section on the mechanism rather than just the value: [the solutions →](../../solutions/12_solutions.md)

## 建議練習 Suggested Exercises

1. **掃描降取樣倍數 $M$，驗證相量預測的正負號。** 令 $M$ 依序取 2、3、4、5、6，每次量測直接降取樣後 50 Hz 的振幅，並與腳本用 `alias_fold()` 算出的解析值比較。餘數 $r = f - \mathrm{round}(f/f_s')f_s'$ 的符號會隨 $M$ 跳動，而實測值緊緊跟上：

   | $M$ | $f_s'$ | 50 Hz | 150 Hz | 300 Hz | 450 Hz |
   |-----|--------|-------|--------|--------|--------|
   | 2 | 500.00 | 50.00 (+) | 150.00 (+) | **200.00 (-)** | **50.00 (-)** |
   | 3 | 333.33 | 50.00 (+) | 150.00 (+) | **33.33 (-)** | **116.67 (+)** |
   | 4 | 250.00 | 50.00 (+) | **100.00 (-)** | 50.00 (+) | 50.00 (-) |
   | 5 | 200.00 | 50.00 (+) | **50.00 (-)** | 100.00 (-) | 50.00 (+) |
   | 6 | 166.67 | 50.00 (+) | **16.67 (-)** | 33.33 (-) | 50.00 (-) |

   括號內是相位符號。這張表把「混疊誤差取決於相位」從一句話變成一個可以預測的量，而且直接證明**只寫「$f_2$ 混疊到 $f_1$」而不提相位的敘述是不完整的**。注意 $M=2$ 時 300 Hz 摺疊到的是 200 Hz 而**不是** 100 Hz（餘數是 $-200$，即 $300 - 500$），而 $M=3$ 時**沒有任何**成分落到 50 Hz 上，所以 50 Hz 振幅會乾淨地回到 1.0。順著做下去，把 `COMPONENTS` 的相位也參數化（用 $\cos(2\pi f t + \phi)$ 取代 $\sin(2\pi f t)$），觀察同一組振幅可以給出從 $1.5 - 0.2 = 1.3$ 到 $1.5 + 0.2 = 1.7$ 之間的任何 50 Hz 振幅——這就是為什麼混疊不能用「原振幅相加」來估計。

   **Sweep the decimation factor $M$ and verify the sign of the phasor prediction.** Set $M$ to 2, 3, 4, 5, 6 in turn, measure the 50 Hz amplitude after naive decimation each time, and compare against the analytic value from `alias_fold()`. The sign of the residue $r = f - \mathrm{round}(f/f_s')f_s'$ flips as $M$ changes, and the measurement follows it:

      | $M$ | $f_s'$ | 50 Hz | 150 Hz | 300 Hz | 450 Hz |
      |-----|--------|-------|--------|--------|--------|
      | 2 | 500.00 | 50.00 (+) | 150.00 (+) | **200.00 (-)** | **50.00 (-)** |
      | 3 | 333.33 | 50.00 (+) | 150.00 (+) | **33.33 (-)** | **116.67 (+)** |
      | 4 | 250.00 | 50.00 (+) | **100.00 (-)** | 50.00 (+) | 50.00 (-) |
      | 5 | 200.00 | 50.00 (+) | **50.00 (-)** | 100.00 (-) | 50.00 (+) |
      | 6 | 166.67 | 50.00 (+) | **16.67 (-)** | 33.33 (-) | 50.00 (-) |

      The brackets give the phase sign. This turns "the aliasing error depends on phase" into a predictable quantity and shows directly that **a statement like "$f_2$ aliases onto $f_1$" is incomplete without the phase**. Note that at $M=2$ the 300 Hz tone folds onto **200 Hz, not 100 Hz** (the residue is $-200$, i.e. $300-500$), and that at $M=3$ **no** component lands on 50 Hz at all, so the 50 Hz amplitude returns cleanly to 1.0. Continuing, parameterise the phases too (replace $\sin(2\pi ft)$ by $\cos(2\pi ft + \phi)$) and watch the 50 Hz amplitude take any value between $1.5 - 0.2 = 1.3$ and $1.5 + 0.2 = 1.7$ from the same magnitudes — which is exactly why aliasing cannot be estimated by adding original magnitudes.

2. **掃描 $(L, M)$ 找出兩個截止公式一致的所有情形，並把舊公式的代價量出來。** 對 $L, M \in \{1..8\}$ 的全部 64 組計算 $\min(f_s/2, (L/M)f_s/2)$ 與 $\min(f_s/2L,\ f_s/2M)$。你會發現兩者**只在 $L = 1$ 時相等（8 組）**，也就是只有純降取樣的情形；**其餘 56 組全部偏低**，比值「新/舊」落在 **2.000 到 8.000** 之間。這把「舊公式錯在原則上」從一個論證變成一個可以列印出來的表格。接著取 $L = 4, M = 1$（純內插，輸出取樣率不變、可用頻帶 $0 \to 500$ Hz）這組最具殺傷力的例子：舊公式給 $\min(125,\ 500) = 125$ Hz，正確公式給 500 Hz——**舊公式保留可用頻帶的四分之一而砍掉其餘四分之三**。最後把這個錯誤真正做成一個量測：把複合濾波器重新設計成截止在舊公式給的 100 Hz（`firwin(101, 1/(2*max(UP, DOWN)))`），觀察 $|H|$ 在 150 Hz 從 -57.00 dB 變成 -63.43 dB、在 300 Hz 從 -66.45 dB 變成 -73.03 dB，而在 450 Hz 從 -70.20 dB 變成 -76.47 dB。**重點是：舊截止並不會讓 450 Hz 更容易通過——真正被殺死的是本來該保留的 150 Hz 與 300 Hz。** 這是「截止偏低」的真正危害所在，也是為什麼「低 4 倍」比「數值不巧」嚴重得多。

   **Sweep $(L, M)$ to find every case where the two cutoff formulas agree, then price the old one.** Compute $\min(f_s/2, (L/M)f_s/2)$ and $\min(f_s/2L,\ f_s/2M)$ for all 64 combinations with $L, M \in \{1..8\}$. They are **equal only when $L = 1$ (8 cases)**, i.e. only for pure decimation; **the other 56 are all too low**, with new/old between **2.000 and 8.000**. That converts "the old formula is wrong in principle" from an argument into a table you can print. Then take the most damaging case, $L = 4, M = 1$ (pure interpolation, output rate unchanged, usable band $0 \to 500$ Hz): the old formula gives $\min(125,\ 500) = 125$ Hz against a correct 500 Hz, so it **keeps a quarter of the usable band and discards the other three quarters**. Finally turn that mistake into a measurement: redesign the composite filter with the old 100 Hz cutoff (`firwin(101, 1/(2*max(UP, DOWN)))`) and watch $|H|$ at 150 Hz go from -57.00 dB to -63.43 dB, at 300 Hz from -66.45 dB to -73.03 dB, and at 450 Hz from -70.20 dB to -76.47 dB. **The point is that a cutoff this low does not let 450 Hz through more easily — what it kills is the 150 Hz and 300 Hz that were supposed to be kept.** That is the real harm of a low cutoff, and why "4x too low" is far more serious than an unlucky number.

3. **親手破壞濾波器組，把三個原始缺陷的代價量出來。** 依序做實驗並記錄每次的 MSE 與 ulp 數：(a) 完整實作 → 延遲 64、MSE **1.597837e-32（1.05e-16 ulp）**；(b) 拿掉合成濾波（把 `upfirdn(Lo_R, u0)` 換成 `u0`）→ 延遲變成 **58**、MSE **1.470155**，即 **9.63e+15 ulp**——注意它比訊號功率 0.687774 還**大**，所以殘差不只是「可見」，而是重建已經發散。(c) 拿掉延遲補償（把 `XHAT_ALIGNED` 換成 `XHAT[:N]`）；(d) 兩者都拿掉。只有 (a) 的數字在 ulp 尺度上是零。接著把 `WAVELET` 換成 `db1`、`db6`、`sym4`、`coif3`：

   | 小波 | taps | 量測延遲 | MSE | ulps |
   |------|------|---------|-----|------|
   | db1 | 2 | 16 | 1.8390e-32 | 1.20e-16 |
   | **db4** | 8 | 64 | 1.5978e-32 | 1.05e-16 |
   | db6 | 12 | 96 | 1.9179e-32 | 1.26e-16 |
   | sym4 | 8 | 64 | 9.2665e-26 | 6.07e-10 |
   | coif3 | 18 | 144 | 2.5745e-32 | 1.69e-16 |

   全部維持在 ulp 級（`sym4` 略差但仍在 1e-9 ulp 內），因為 PR 條件對任何正交小波都成立——**這證明了本文驗證的是「濾波器組的結構」而不是「恰好這組濾波器」**，而且量測延遲恰好等於 `PAD_MULT × taps`（16、64、96、144），再次印證內在延遲為 0。最後改 `PAD_MULT` 為 0：此時脈衝量測出的延遲**真的是 0**（這是最直接的證明），但輸出長度掉到 519，已經無法在位移 64 處切出完整的 512 點視窗；遍歷所有位移找最佳對齊仍得到 MSE **0.0004**，而訊號功率為 0.687774。這說明**前導補零不只是為了避免邊界效應，也是為了讓「延遲 = 補零長度」這個量測乾淨成立**。

   **Break the filter bank on purpose and price each of the three original defects.** Run the experiments and record the MSE and ulp count each time: (a) the full implementation → delay 64, MSE **1.597837e-32 (1.05e-16 ulps)**; (b) remove the synthesis filtering (`upfirdn(Lo_R, u0)` → `u0`) → the delay becomes **58** and the MSE **1.470155**, or **9.63e+15 ulps** — note it is *larger* than the signal power 0.687774, so the reconstruction has not merely become visible, it has diverged; (c) remove the delay compensation (`XHAT_ALIGNED` → `XHAT[:N]`); (d) both. Only (a) is zero at the ulp scale. Then set `WAVELET` to `db1`, `db6`, `sym4`, `coif3`:

      | wavelet | taps | measured delay | MSE | ulps |
      |---------|------|----------------|-----|------|
      | db1 | 2 | 16 | 1.8390e-32 | 1.20e-16 |
      | **db4** | 8 | 64 | 1.5978e-32 | 1.05e-16 |
      | db6 | 12 | 96 | 1.9179e-32 | 1.26e-16 |
      | sym4 | 8 | 64 | 9.2665e-26 | 6.07e-10 |
      | coif3 | 18 | 144 | 2.5745e-32 | 1.69e-16 |

      All stay at the ulp level (`sym4` is slightly worse but still within 1e-9 ulps), because the PR condition holds for any orthonormal wavelet — **which shows that what was validated here is the structure of the bank, not this particular filter pair** — and the measured delay is exactly `PAD_MULT × taps` (16, 64, 96, 144), reconfirming a zero intrinsic delay. Finally set `PAD_MULT` to 0: the impulse-measured delay then **really is 0** (the most direct possible demonstration), but the output shrinks to 519 samples and a full 512-point window no longer fits at shift 64; searching all shifts for the best alignment still gives an MSE of **0.0004** against a signal power of **0.687774**. That shows **the leading zero-padding is not only there to avoid edge effects but also to make the measurement "delay = padding length" come out cleanly**.

## 參考文獻 References

- Crochiere, R. E. & Rabiner, L. R. *Multirate Digital Signal Processing*. Prentice Hall, 1983. (The standard reference: polyphase decomposition, commutator structures and the efficiency analysis)
- Vetterli, M. & Kovacevic, J. *Wavelets and Subband Coding*. Prentice Hall, 1995. (Two-channel filter banks, the perfect-reconstruction condition and paraunitary matrices)
- Mallat, A. *A Wavelet Tour of Signal Processing: The Sparse Way*. Academic Press, 2008. (Chapter 1 on multiresolution and filter banks, with orthonormality made explicit)
- Strang, G. & Ng, T. *Introduction to Wavelets and Wavelet Transforms: A Primer*. Birkhäuser, 2003.
- Mitra, S. K. *Digital Signal Processing: A Computer-Based Approach*. McGraw-Hill, 2011. (Chapter 10: multirate systems, and why the composite cutoff must satisfy both constraints)
- Proakis, J. G. & Salehi, M. *Digital Communications*, 5th ed. McGraw-Hill, 2008. (Rational resampling and its role in symbol-rate conversion)
- SciPy Signal Documentation. https://docs.scipy.org/doc/scipy/reference/signal.html (`decimate`, `resample_poly`, `upfirdn`, `firwin`, `freqz`)
- PyWavelets Documentation. https://pywavelets.readthedocs.io/ (`Wavelet.filter_bank`, analysis and synthesis pairs)
