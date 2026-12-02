---
title_en: "Case Study and Reproducibility: Exercise Solutions (Part 6)"
title: "實務案例與可再現性：練習解答（系列第六篇）"
author: "Signal Processing Team"
date: "2026-05-18"
layout: article
tags:
  - signal-processing
  - exercises
  - ecg
  - wavelet-denoising
  - qrs-detection
  - hrv
  - reproducibility
---

> **← [系列目錄](README.md) | [下一篇：Z 轉換與數位系統分析 解答 →](07_solutions.md)**

> **← [Series index](README.md) | [Next: Part 7 solutions →](07_solutions.md)**


本篇是[第六篇正文](../curriculum/02_advanced/06-end-to-end.md)三道練習的完整解答。每一道都附上可直接執行的程式碼
（`solutions/06_solutions_demo.py`），程式會印出本文件引用的每一個數字。

Runnable code: `python3.10 solutions/06_solutions_demo.py`

> This is the full worked solution to the three exercises in
> [article 06](../curriculum/02_advanced/06-end-to-end.md). Every number quoted below is printed by
> the companion script.
>
> The script first reproduces the article's base record exactly (12 beats,
> +1.83 dB after the band-pass, +0.73 dB / −0.58 dB for the universal threshold),
> so every comparison below is anchored to the article's own numbers.
>
> **Three of the exercise's claims did not survive measurement:**
>
> | Exercise claim | Measured |
> |---|---|
> | Ex. 2: "you should find 13 beats" | **12 of 13** — the detector loses one |
> | Ex. 2: "two points clearly outside the SDNN band" | **none** — SDNN inflates to 172 ms and swallows both |
> | Ex. 2: "the minimum inter-peak interval is still far above the refractory period" | **1.99×**, above but not far |
>
> Exercise 1's domination hypothesis, by contrast, **holds** — but only once
> $\lambda$ is re-tuned for each strategy.

---

## 練習 1：讓去噪收益有意義，並證明門檻是瓶頸

### 做法

用正文的管線與參數重跑一次（$f_s = 360$ Hz、$N = 3600$、db6、level 6、軟閾值），
得到錨點：SNR 由帶通後的 +1.83 dB 提升到 +2.55 dB（**+0.73 dB**），R 峰幅度由
0.8435 降到 0.7889 mV（**−0.58 dB**），$\hat\sigma = 0.0097$、$\lambda = 0.0393$。
然後比較四類門檻策略，並把「SNR 改善」對「R 峰損失」畫成散點與 Pareto 前緣。

### 量測結果 (a)：只對高頻層施加門檻

「level 4–6」在 pywt 的排序下有兩種讀法，因此兩種都量：

| 施加門檻的頻帶 | 係數數 | 名義頻帶 (Hz) | SNR (dB) | ΔSNR | R 峰 (mV) | ΔAmp | 每 dB 幅度損失換到的 SNR |
|---|---|---|---|---|---|---|---|
| `cD1` | 1805 | 90–180 | 1.84 | +0.01 | 0.8431 | −0.00 | 2.46 |
| `cD1`–`cD2` | 2713 | 45–180 | 2.09 | +0.27 | 0.8358 | −0.08 | 3.39 |
| **`cD1`–`cD3`** | 3172 | 22.5–180 | 2.39 | **+0.56** | 0.8183 | −0.26 | 2.15 |
| **`cD1`–`cD4`** | 3407 | 11.25–180 | 2.54 | +0.71 | 0.8032 | −0.43 | 1.67 |
| `cD1`–`cD5` | 3530 | 5.6–180 | 2.56 | +0.73 | 0.7953 | −0.51 | 1.44 |
| 全部 `cD1`–`cD6` | 3597 | 2.8–180 | 2.55 | +0.73 | 0.7889 | −0.58 | 1.25 |

`cD1`–`cD3` 完全落在 5–25 Hz 的 QRS 帶之上；`cD1`–`cD4` 則把 level 4（11.25–22.5 Hz）拉進來，
正是練習括號裡預期的「level 4 仍在 QRS 能量帶內」的情形。兩者的差別是 **+0.56 / −0.26** 對
**+0.71 / −0.43**：把 level 4 加進來多賺 0.15 dB，卻多付 0.17 dB 的幅度損失，淨效果為負。
**所以在這份記錄上，分界應該放在 level 4 與 level 3 之間。**

### 量測結果 (c)：$\lambda$ 的倍數掃描

| 設定 | $\lambda$ | SNR (dB) | ΔSNR | R 峰 (mV) | ΔAmp | 每 dB |
|---|---|---|---|---|---|---|
| 0.5× 通用門檻 | 0.0196 | 2.24 | +0.41 | 0.8156 | −0.29 | 1.40 |
| **1.0× 通用門檻** | 0.0393 | 2.55 | **+0.73** | 0.7889 | **−0.58** | 1.25 |
| 2.0× 通用門檻 | 0.0786 | 2.94 | +1.12 | 0.7414 | −1.12 | 1.00 |

### 量測結果 (b)：SURE

| 規則 | SURE 選出的 $\lambda$ | 相對通用門檻 | 相對 $\hat\sigma$ | ΔSNR | ΔAmp |
|---|---|---|---|---|---|
| SURE（硬） | 1.4969 | 38.11× | 154.2 $\sigma$ | **−1.60 dB** | **−24.08 dB** |
| SURE（軟） | 0.0037 | 0.09× | 0.4 $\sigma$ | +0.09 dB | −0.06 dB |

**SURE 在這份記錄上是失效的**：硬規則的風險極小值落在 154 $\sigma$，等於把整個細節子帶刪光，
SNR 反而比不處理低 1.60 dB、R 峰掉 24 dB。原因見下一節。

### 支配關係：在**相同的 R 峰損失**下比較

| 策略 | $\lambda$ | 相對通用門檻 | ΔSNR | ΔAmp | 支配通用門檻？ |
|---|---|---|---|---|---|
| 全部層 | 0.0393 | 1.00× | +0.73 | −0.58 | （基準） |
| **`cD1`–`cD3`** | 0.1006 | **2.56×** | **+0.99** | −0.58 | **是** |
| `cD1`–`cD4` | 0.0558 | 1.42× | +0.92 | −0.58 | 是 |

**練習的支配假設成立，但有個條件。** 在通用門檻那一點（+0.73 dB / −0.58 dB），
`cD1`–`cD3` 只給出 +0.56 dB / −0.26 dB——收益更小，損失也更小，所以**那個操作點並未被支配**。
但只要把 $\lambda$ 調到讓 R 峰損失回到 −0.58 dB（此時 $\lambda = 2.56 \times$ 通用門檻），
SNR 收益就從 +0.73 升到 **+0.99 dB**。**換句話說：策略不改變你在曲線上的位置，它改變曲線本身。**

### 為什麼：$\hat\sigma$ 在錯的頻帶上量

正文說「$\hat\sigma$ 由最細一階的細節係數估計，因為那一階幾乎不含訊號」。前半句是對的，
後半句的**後果正文沒有指出**。把濾波後真正通過的噪聲單獨送進小波變換：

| 頻帶 | 名義頻帶 (Hz) | 真實噪聲 rms | 真實訊號峰值 | 該帶的 MAD 估計 | 噪聲 / $\hat\sigma$ |
|---|---|---|---|---|---|
| `cD1` | 90–180 | **0.00759** | 0.3792 | 0.00968 | **1×** |
| `cD2` | 45–90 | 0.07483 | 0.7389 | 0.07421 | 8× |
| `cD3` | 22.5–45 | 0.22155 | 0.8397 | 0.10316 | 23× |
| `cD4` | 11.25–22.5 | **0.35880** | 1.7758 | 0.13333 | **37×** |
| `cD5` | 5.6–11.25 | 0.24672 | 1.5331 | 0.18556 | 25× |
| `cD6` | 2.8–5.6 | 0.15874 | 0.8144 | 0.15187 | 16× |

管線的第一關是 45 Hz 低通。**白色肌肉噪聲在 45 Hz 以上已被砍掉，所以 `cD1`（90–180 Hz）幾乎是空的**，
真實噪聲 rms 只有 0.00759；而噪聲真正所在的 `cD3`–`cD6` 帶著 0.15874–0.35880 的 rms，
比 `cD1` 大 **47 倍**、比所用的 $\hat\sigma$ 大 **37 倍**。

$$\lambda = \hat\sigma\sqrt{2\ln N} = 0.0097 \times 4.0469 = 0.0393$$

這個 0.0393 是從**最安靜的頻帶**算出來，卻被施加到**最吵的頻帶**上。它的效果當然不好：
`cD4` 裡 1.7758 這個大峰值表示 QRS 的能量就在那裡，而閾值 0.0393 遠低於該帶噪聲 rms 的十分之一。
把「只門檻化高頻層」當成補救之所以有效，是因為它**順帶排除了那些被錯誤校準的低頻層**，
而不是因為高頻層本身就是噪聲——高頻層其實是整份記錄裡最乾淨的部分。

**SURE 為什麼一起失效**：SURE 的風險模型用的就是這個 $\hat\sigma$：

$$
\mathrm{SURE}_{\text{hard}}(\lambda) = N - 2\,\#\{k:|c_k|\le\lambda\} + \sum_{|c_k|>\lambda}\min(|c_k|,\lambda)^2
$$

模型假設係數是標準差為 $\sigma$ 的 i.i.d. 高斯變數。$\sigma$ 被低估 37 倍時，
「刪除」的期望損失被嚴重低估，風險估計一路下降到把所有係數都刪掉為止。

### 陷阱

- **「只門檻高頻層」聽起來像免費午餐，實際上不是。** 它在通用 $\lambda$ 處只給 +0.56 dB，
  是三種策略中最差的 SNR 收益之一。它比較好只是因為它比較保守。
- **2.0× 通用門檻給出最大的 SNR 收益（+1.12 dB），也是最差的 R 峰損失（−1.12 dB）。**
  「每 dB 幅度損失換到的 SNR」從 1.40 單調降到 1.00——**門檻乘數不是免費的旋鈕**。
- **報告一個「SNR 改善」數字而不附帶形態損失，是在選擇性地呈現。** 本題的三種設定
  （+0.41/−0.29、+0.73/−0.58、+1.12/−1.12）全部「改善了 SNR」，但對一個要量 R 波振幅的應用來說，
  只有第一個是可接受的。
- **`cD1` 幾乎為空是管線的產物，不是訊號的性質。** 如果先做小波去噪再做低通，`cD1` 就會是滿的，
  $\hat\sigma$ 也就會合理。這意味著**「$\hat\sigma$ 該從哪個頻帶估」不是一個普遍問題，
  而是一個依賴前級濾波器的事實**。把這個參數寫死在論文裡而不說明它是在什麼前後級之間量的，
  是這類管線最常見的可重現性缺陷。

![練習 1：(a) 三種門檻策略的「SNR 改善 vs R 峰損失」曲線，紅星為通用門檻，紅菱形為相同 R 峰損失下只門檻化高頻層可達到的點（支配）；(b) 各細節帶的真實噪聲 rms 與所用的 $\hat\sigma$，顯示 $\hat\sigma$ 取自 45 Hz 低通已清空的頻帶。](assets/solutions/sol06_threshold_pareto.png)

*Exercise 1 — (a) SNR gain against R-peak loss for three threshold strategies; the red star is the universal threshold and the red diamonds are the points the high-bands-only strategies reach at the same R-peak loss, which dominates it. (b) The true noise rms in every detail band against the $\hat\sigma$ actually used for $\lambda$: $\hat\sigma$ is measured in the band the 45 Hz low-pass has already emptied.*

### Method

Re-run the article's pipeline and parameters once ($f_s = 360$ Hz, $N = 3600$, db6, level 6, soft threshold), which gives the anchor: SNR improves from +1.83 dB after band-pass filtering to +2.55 dB (**+0.73 dB**), and the R-peak amplitude falls from 0.8435 to 0.7889 mV (**−0.58 dB**), with $\hat\sigma = 0.0097$ and $\lambda = 0.0393$. Then compare four families of thresholding strategy, and plot "SNR improvement" against "R-peak loss" as a scatter with its Pareto front.

### Measured results (a): thresholding only the high bands

"Levels 4–6" has two possible readings under pywt's ordering, so both are measured:

| Bands thresholded | Coefficient count | Nominal band (Hz) | SNR (dB) | ΔSNR | R peak (mV) | ΔAmp | SNR gained per dB of amplitude lost |
|---|---|---|---|---|---|---|---|
| `cD1` | 1805 | 90–180 | 1.84 | +0.01 | 0.8431 | −0.00 | 2.46 |
| `cD1`–`cD2` | 2713 | 45–180 | 2.09 | +0.27 | 0.8358 | −0.08 | 3.39 |
| **`cD1`–`cD3`** | 3172 | 22.5–180 | 2.39 | **+0.56** | 0.8183 | −0.26 | 2.15 |
| **`cD1`–`cD4`** | 3407 | 11.25–180 | 2.54 | +0.71 | 0.8032 | −0.43 | 1.67 |
| `cD1`–`cD5` | 3530 | 5.6–180 | 2.56 | +0.73 | 0.7953 | −0.51 | 1.44 |
| All of `cD1`–`cD6` | 3597 | 2.8–180 | 2.55 | +0.73 | 0.7889 | −0.58 | 1.25 |

`cD1`–`cD3` lies entirely above the 5–25 Hz QRS band, while `cD1`–`cD4` pulls level 4 (11.25–22.5 Hz) back in — precisely the "level 4 is still inside the QRS energy band" case the exercise mentions in passing. The two differ by **+0.56 / −0.26** against **+0.71 / −0.43**: adding level 4 earns 0.15 dB more but costs 0.17 dB more amplitude, for a net loss. **So on this record the boundary belongs between level 4 and level 3.**

### Measured results (c): sweeping a multiple of $\lambda$

| Setting | $\lambda$ | SNR (dB) | ΔSNR | R peak (mV) | ΔAmp | Per dB |
|---|---|---|---|---|---|---|
| 0.5× the universal threshold | 0.0196 | 2.24 | +0.41 | 0.8156 | −0.29 | 1.40 |
| **1.0× the universal threshold** | 0.0393 | 2.55 | **+0.73** | 0.7889 | **−0.58** | 1.25 |
| 2.0× the universal threshold | 0.0786 | 2.94 | +1.12 | 0.7414 | −1.12 | 1.00 |

### Measured results (b): SURE

| Rule | $\lambda$ chosen by SURE | Relative to the universal threshold | Relative to $\hat\sigma$ | ΔSNR | ΔAmp |
|---|---|---|---|---|---|
| SURE (hard) | 1.4969 | 38.11× | 154.2 $\sigma$ | **−1.60 dB** | **−24.08 dB** |
| SURE (soft) | 0.0037 | 0.09× | 0.4 $\sigma$ | +0.09 dB | −0.06 dB |

**SURE fails on this record**: the hard rule's risk minimum sits at 154 $\sigma$, which amounts to deleting the entire detail subband, and the SNR comes out 1.60 dB *worse* than doing nothing while the R peak drops by 24 dB. Note that the soft rule fails in the opposite direction — it picks a $\lambda$ of 0.4 $\sigma$ and does almost nothing, gaining only +0.09 dB. Both are symptoms of the same cause rather than two separate bugs, and the next section gives it.

### Domination: comparing at the **same** R-peak loss

| Strategy | $\lambda$ | Relative to the universal threshold | ΔSNR | ΔAmp | Dominates the universal threshold? |
|---|---|---|---|---|---|
| All bands | 0.0393 | 1.00× | +0.73 | −0.58 | (baseline) |
| **`cD1`–`cD3`** | 0.1006 | **2.56×** | **+0.99** | −0.58 | **yes** |
| `cD1`–`cD4` | 0.0558 | 1.42× | +0.92 | −0.58 | yes |

**The exercise's domination hypothesis holds, with one condition.** At the universal threshold's own operating point (+0.73 dB / −0.58 dB), `cD1`–`cD3` gives only +0.56 dB / −0.26 dB — a smaller gain and a smaller loss, so **that operating point is not dominated**. But once $\lambda$ is retuned so that the R-peak loss returns to −0.58 dB (which happens at $\lambda = 2.56 \times$ the universal threshold), the SNR gain rises from +0.73 to **+0.99 dB**. **In other words: the strategy does not change your position on the curve, it changes the curve.**

### Why: $\hat\sigma$ is measured in the wrong band

The article says "$\hat\sigma$ is estimated from the finest level's detail coefficients, because that level contains almost no signal". The first half is right; the **consequence of the second half is not pointed out**. That second claim is only true *after* the 45 Hz low-pass has emptied that band, and it is the ordering of the two stages that makes it true — so feed the noise that actually survives the filter into the wavelet transform on its own, band by band:

| Band | Nominal band (Hz) | True noise rms | True signal peak | MAD estimate for the band | Noise / $\hat\sigma$ |
|---|---|---|---|---|---|
| `cD1` | 90–180 | **0.00759** | 0.3792 | 0.00968 | **1×** |
| `cD2` | 45–90 | 0.07483 | 0.7389 | 0.07421 | 8× |
| `cD3` | 22.5–45 | 0.22155 | 0.8397 | 0.10316 | 23× |
| `cD4` | 11.25–22.5 | **0.35880** | 1.7758 | 0.13333 | **37×** |
| `cD5` | 5.6–11.25 | 0.24672 | 1.5331 | 0.18556 | 25× |
| `cD6` | 2.8–5.6 | 0.15874 | 0.8144 | 0.15187 | 16× |

The first stage of the pipeline is a 45 Hz low-pass. **White muscle noise has already been cut above 45 Hz, so `cD1` (90–180 Hz) is nearly empty** — its true noise rms is only 0.00759 — whereas the bands where the noise really lives, `cD3`–`cD6`, carry rms values of 0.15874–0.35880, that is **47×** the rms of `cD1` and **37×** the $\hat\sigma$ that was used. The consequence is that the estimator is being asked a question about the quietest band and its answer is then trusted on the loudest ones.

$$
\lambda = \hat\sigma\sqrt{2\ln N} = 0.0097 \times 4.0469 = 0.0393
$$

That 0.0393 is computed from the **quietest band** and then applied to the **loudest** bands. Its performance is poor for exactly that reason: the large peak of 1.7758 inside `cD4` says the QRS energy lives there, while the threshold 0.0393 is less than a tenth of that band's noise rms. Thresholding only the high bands works as a remedy because it **incidentally excludes the badly calibrated low bands**, not because the high bands are noise — in fact the high bands are the cleanest part of the whole record.

**Why SURE fails at the same time**: SURE's risk model uses that same $\hat\sigma$,

$$
\mathrm{SURE}_{\text{hard}}(\lambda) = N - 2\,\#\{k:|c_k|\le\lambda\} + \sum_{|c_k|>\lambda}\min(|c_k|,\lambda)^2
$$

The model assumes the coefficients are i.i.d. Gaussian variables of standard deviation $\sigma$. With $\sigma$ underestimated by a factor of 37, the expected cost of "deleting" is severely underestimated — the risk model prices every discarded coefficient at its signal-noise ratio, which the model believes to be near zero everywhere — so the risk estimate falls monotonically all the way until it has deleted every coefficient it can reach.

### Pitfalls

- **"Just threshold the high bands" sounds like a free lunch and is not one.** At the universal $\lambda$ it gives only +0.56 dB, one of the worst SNR gains of the three strategies. It scores better only because it is more conservative.
- **2.0× the universal threshold gives the largest SNR gain (+1.12 dB) and also the worst R-peak loss (−1.12 dB).** The "SNR gained per dB of amplitude lost" falls monotonically from 1.40 to 1.00 — **the threshold multiplier is not a free knob.**
- **Reporting an "SNR improvement" without the morphology loss is selective presentation.** All three settings here (+0.41/−0.29, +0.73/−0.58, +1.12/−1.12) "improve the SNR", but for an application that has to measure R-wave amplitude only the first is acceptable.
- **`cD1` being nearly empty is an artefact of the pipeline, not a property of the signal.** Denoise with wavelets *before* the low-pass and `cD1` would be full, and $\hat\sigma$ would then be sensible. That means **"which band should $\hat\sigma$ come from" is not a universal question but a fact that depends on the upstream filter**. Hard-coding that parameter into a paper without saying what it was measured between is the most common reproducibility defect in this kind of pipeline.

---

## 練習 2：讓偵測器真的遇到一個異常搏動

### 做法

在第 6 個 RR 間隔之後插入一對間隔：$0.55\times$ 與 $1.45\times$，並把該搏的 QRS 拉寬 2 倍、
幅度提高 30 %。其餘參數完全不動。

> **先處理一個算術問題。** 正文的心搏是「累加 RR 間隔」決定的，而插入一對間隔不是「多加一段」，
> 是把第 6 個間隔**拆成兩段**：839.9 ms → 0.55 × 839.9 + 1.45 × 886.3 = 1747.1 ms，
> RR 總量因此增加 0.84 秒，插入點之後的每個心搏都被推後這麼多。於是最後一個 R 峰落在
> **11.304 s**，需要 11.754 秒的記錄——**放不進 10.0 秒的記錄裡**。因此本題把記錄從 10.0 秒
> 延長到 12.0 秒（4320 樣本），其餘一切不變。（正文原本的 12 個間隔本身就佔 10.08 秒。）

插入後的間隔序列（ms）：

| 間隔 4 | 5 | **6（PVC）** | **7（代償停搏）** | 8 | 9 |
|---|---|---|---|---|---|
| 803.6 | 839.9 | **487.5** | **1285.2** | 847.5 | 796.9 |

### 量測結果：偵測

$\alpha = $ `peak_fraction` $= 0.35$：

| 量 | 值 |
|---|---|
| 門檻候選 → 分組 → 峰 | 16 → 12 → **12** |
| 真值心搏 | **13** |
| 匹配（10 樣本內） | **12 / 13**（漏掉第 11 搏） |
| 匹配者的最大誤差 | 5 樣本（13.9 ms），rms 3.55 樣本 |
| 最小心搏間隔 | **179 樣本 = 497.2 ms** |
| 不反應期 | 90 樣本（250 ms）→ 比值 **1.99×** |
| 平均 RR / SDNN / RMSSD / pNN50 | 918.94 / 292.49 / 461.34 ms / 50 % |
| 心率 | 65.29 bpm |

**不反應期沒有誤殺 PVC**（497.2 ms 對 250 ms，比值 1.99×），這一點與練習的預期一致。
但「13 個心搏被找到」不成立——**只找到 12 個**。

### 為什麼漏掉一個：膨脹最大值沒有遺忘因子

| 搏 | t (s) | 包絡 env | 運行最大值 | 門檻 $\alpha\cdot$最大值 | env / 門檻 | 找到 |
|---|---|---|---|---|---|---|
| 1 | 0.011 | 0.10781 | 0.10781 | 0.03773 | 2.857 | 是 |
| 2 | 0.850 | 0.17412 | 0.17412 | 0.06094 | 2.857 | 是 |
| 3 | 1.714 | 0.22292 | 0.22878 | 0.08007 | 2.784 | 是 |
| 4 | 2.569 | 0.18348 | 0.26530 | 0.09285 | 1.976 | 是 |
| 5 | 3.397 | 0.20432 | 0.26530 | 0.09285 | 2.200 | 是 |
| 6 | 4.203 | 0.17623 | 0.26530 | 0.09285 | 1.898 | 是 |
| **7（PVC）** | 5.042 | **0.57949** | 0.57949 | 0.20282 | 2.857 | 是 |
| 8 | 5.531 | 0.15843 | 0.58627 | 0.20520 | **0.772** | 是 |
| 9 | 6.814 | 0.17400 | 0.58627 | 0.20520 | **0.848** | 是 |
| 10 | 7.661 | 0.20724 | 0.58627 | 0.20520 | 1.010 | 是 |
| **11** | 8.458 | 0.14728 | 0.58627 | 0.20520 | **0.718** | **否** |
| 12 | 9.278 | 0.17559 | 0.58627 | 0.20520 | 0.856 | 是 |
| 13 | 10.125 | 0.16193 | 0.58627 | 0.20520 | 0.789 | 是 |

PVC（幅度 ×1.3、QRS 寬度 ×2）的包絡把 `np.maximum.accumulate` 的運行最大值推到 **0.58627**，
是一個中位數心搏的 **3.3 倍**。此後**所有**心搏都拿這個值當基準，而門檻固定在 0.20520：

$$
0.35 \times 0.58627 = 0.20520
$$

PVC 之後的 6 個搏裡，**5 個在參考峰位置的包絡低於門檻**（0.772、0.848、1.010、0.718、0.856、0.789）。
其中 4 個僥倖被偵測到（因為門檻候選是包絡的局部極大，而包絡的極大點不在參考峰上，
加上噪聲的瞬時越界），**第 11 搏徹底消失**。

這是自適應門檻設計裡最著名的一個弱點：Pan–Tompkins 原文用「膨脹最大值（expanding maximum）」
是為了讓門檻跟著噪聲基線走，但它的代價是**一次性的最大值永遠不會退場**。標準的修正是加一個遺忘因子：

$$
\text{thr}[n] = \alpha \cdot \max_{m \le n}\ \text{env}[m]
\quad\longrightarrow\quad
\text{thr}[n] = \alpha \cdot \max\!\big(\tfrac{1}{\kappa}\,\text{thr}[n-1],\ \text{env}[n]\big)
$$

標準修正是加一個遺忘因子（$\kappa$ 每拍衰減一次門檻）。**本解答刻意不修改管線**：
上面那張表要量的是「膨脹最大值這個設計本身」的後果，改了管線就量不到它。

### 量測結果：`peak_fraction` 掃描

| $\alpha$ | 候選 | 分組 | 峰 | 匹配 | 漏掉 | 多餘 | 最小間隔 | 最小餘裕 |
|---|---|---|---|---|---|---|---|---|
| 0.05 | 47 | 14 | 14 | 12 | **1** | **2** | 103 | 1.04 |
| 0.10 | 27 | 14 | 14 | 13 | 0 | **1** | 109 | 1.07 |
| **0.15** | 21 | 13 | 13 | **13** | 0 | 0 | 179 | 1.80 |
| **0.20** | 21 | 13 | 13 | **13** | 0 | 0 | 179 | 1.35 |
| **0.25** | 20 | 13 | 13 | **13** | 0 | 0 | 179 | 1.08 |
| 0.30 | 16 | 12 | 12 | 12 | **1** | 0 | 179 | 1.04 |
| **0.35（正文值）** | 16 | 12 | 12 | 12 | **1** | 0 | 179 | **0.89** |
| 0.40 | 10 | 7 | 7 | 7 | **6** | 0 | 289 | 1.82 |
| 0.45 | 10 | 7 | 7 | 7 | **6** | 0 | 289 | 1.62 |
| 0.50 | 10 | 7 | 7 | 7 | **6** | 0 | 289 | 1.46 |
| 0.55 | 10 | 7 | 7 | 7 | **6** | 0 | 289 | 1.32 |
| 0.60 | 10 | 7 | 7 | 7 | **6** | 0 | 289 | 1.21 |

安全區間是 **$\alpha \in [0.15,\ 0.25]$**，寬度只有 0.10。
正文的 $\alpha = 0.35$ **已經在安全區間之外**：它漏掉 1 個搏，而且最小餘裕降到 **0.89**——
也就是說它接受的最弱那個峰，在數學上並沒有超過門檻，是被分組與局部極大搜尋撿回來的。
正文說「無餘裕的偵測器不是偵測器」，這句話在這份記錄上已經生效。

**T 波誤判的門檻比練習預期的低得多**：要到 $\alpha \le 0.10$ 才開始出現多餘峰（最多 2 個）。
T 波的幅度約為 R 峰的 20 %，而包絡是 $x^2$，所以 T 波的包絡只有 R 峰的 4 %；
即使 $\alpha = 0.05$，門檻 $0.05 \times 0.58627 = 0.029$ 也仍高於 $0.04 \times$ R 包絡的量級時，
T 波勉強越線。**平方包絡讓 T 波比直覺上更難被誤判**——這是 Pan–Tompkins 選 $x^2$ 而非 $|x|$
的一個副作用優點。

### HRV 面板：兩個偏離點在 SDNN 帶**裡面**

| 序列 | 平均 RR | SDNN | RMSSD | 落在 平均 ± SDNN 之外 |
|---|---|---|---|---|
| 真值 | 842.82 ms | **171.69 ms** | 293.98 ms | 第 7（488.9 ms）、第 8（1283.3 ms） |
| 偵測 | 918.94 ms | 292.49 ms | 461.34 ms | 第 7（497.2）、第 8（1283.3）、第 10（1619.4 ms） |

**練習預期「HRV 面板出現兩個明顯偏離 SDNN 帶的點」，實測是零個。** 原因是算術性的：
SDNN 是**從同一條序列算出來的標準差**，十二個間隔裡出現兩個極端值，會把 SDNN 撐到 172 ms，
於是這兩個極端值落在 ±1 SD 之內。

$$
\frac{488.9 - 842.8}{171.69} = -2.06\,\sigma, \qquad
\frac{1283.3 - 842.8}{171.69} = +2.56\,\sigma
$$

其中 −2.06 $\sigma$ 落在帶內、+2.56 $\sigma$ 落在帶外邊緣——但用「$\pm 1$ SD」當判準時，
只有一個勉強越界。要在圖上**看見** PVC，需要的是 $\pm 2$ SD 或對 RR 差分做二次檢定，
而不是 $\pm 1$ SD。**用同一條序列的標準差當作該序列的離群判準，是循環論證。**

偵測序列多出的第三個偏離點（1619.4 ms）不是偵測誤差，而是**漏掉一個搏的直接後果**：
兩個 RR 合併成一個。

### 陷阱

- **插入心搏必然改變記錄長度。** 「其餘參數不變」在這裡做不到：10.0 秒 72 bpm 的記錄裝不下
  13 個帶代償停搏的心搏。這不是模型的問題，是題目的算術問題。
- **一個被漏掉的心搏比一個被誤判的心搏更危險。** 誤判會產生一個假的短 RR（可由不反應期與
  一致性檢查抓到），漏掉則產生一個假的長 RR，看起來「像」真實的竇性停搏。
- **安全區間只有 0.10 寬，而正文選的值在區間外。** 這說明 $\alpha$ 不是一個可以「設定一次」的常數，
  它是**記錄性質的函數**：R 峰幅度變異越大、異常搏動越突出，安全區間就越窄。
- **0.05 與 0.10 的多餘峰數量看起來像偵測器壞掉，其實是門檻低於 T 波。** 兩者的差別可以從
  「峰的位置落在 R 波前 160 ms 還是後 300 ms」分辨，而不是從峰數分辨。

![練習 2：(a) 第 6、7（PVC）、8 搏的波形與偵測結果；(b) 真值與量測的 RR 序列疊上真值 SDNN 帶，顯示兩個 PVC 間隔都落在帶內；(c) $\alpha$ 掃描下的找到心搏數、多餘峰與最小心搏間隔，不反應期線從未被觸及。](assets/solutions/sol06_pvc.png)

*Exercise 2 — (a) Beats 6, 7 (the PVC) and 8 with the detections overlaid. (b) Ground-truth and measured RR series with the ground-truth $\pm$SDNN band, showing both PVC intervals falling inside it. (c) Beats found, false peaks and minimum inter-peak interval against $\alpha$: the refractory line is never reached.*

### Method

Insert a pair of intervals after the 6th RR interval, $0.55\times$ and $1.45\times$, and stretch that beat's QRS by a factor of 2 while raising its amplitude by 30 %. Change nothing else.

> **One arithmetic problem comes first.** The article's beats are placed by "accumulating RR intervals", and inserting a
> pair of intervals does not "add a segment", it *splits* the 6th interval into two: 839.9 ms → 0.55 × 839.9 + 1.45 ×
> 886.3 = 1747.1 ms, so the RR total grows by 0.84 s and every beat after the insertion point is pushed back by that
> much. The last R peak therefore lands at **11.304 s** and needs 11.754 s of record — **which does not fit in a
> 10.0 s record**. This solution accordingly lengthens the record from 10.0 s to 12.0 s (4320 samples) and changes
> nothing else. (The article's own 12 intervals already occupy 10.08 s.)

The interval sequence after insertion (ms):

| Interval 4 | 5 | **6 (PVC)** | **7 (compensatory pause)** | 8 | 9 |
|---|---|---|---|---|---|
| 803.6 | 839.9 | **487.5** | **1285.2** | 847.5 | 796.9 |

### Measured results: detection

With $\alpha = $ `peak_fraction` $= 0.35$:

| Quantity | Value |
|---|---|
| Threshold candidates → grouped → peaks | 16 → 12 → **12** |
| Ground-truth beats | **13** |
| Matched (within 10 samples) | **12 / 13** (beat 11 missed) |
| Worst error among the matches | 5 samples (13.9 ms), rms 3.55 samples |
| Minimum inter-beat interval | **179 samples = 497.2 ms** |
| Refractory period | 90 samples (250 ms) → ratio **1.99×** |
| Mean RR / SDNN / RMSSD / pNN50 | 918.94 / 292.49 / 461.34 ms / 50 % |
| Heart rate | 65.29 bpm |

**The refractory period does not kill the PVC** (497.2 ms against 250 ms, a ratio of 1.99×), which agrees with the exercise's expectation — though "far above the refractory period" is generous, since the margin is under 2×. But "13 beats are found" does not hold: **only 12 are found**, and the one that disappears is not the PVC itself but an ordinary beat several cycles later. That distinction matters, because the reader of the exercise would expect the failure, if any, to be at the ectopic beat.

### Why one is missed: the expanding maximum has no forgetting factor

| Beat | t (s) | Envelope env | Running maximum | Threshold $\alpha\cdot$maximum | env / threshold | Found |
|---|---|---|---|---|---|---|
| 1 | 0.011 | 0.10781 | 0.10781 | 0.03773 | 2.857 | yes |
| 2 | 0.850 | 0.17412 | 0.17412 | 0.06094 | 2.857 | yes |
| 3 | 1.714 | 0.22292 | 0.22878 | 0.08007 | 2.784 | yes |
| 4 | 2.569 | 0.18348 | 0.26530 | 0.09285 | 1.976 | yes |
| 5 | 3.397 | 0.20432 | 0.26530 | 0.09285 | 2.200 | yes |
| 6 | 4.203 | 0.17623 | 0.26530 | 0.09285 | 1.898 | yes |
| **7 (PVC)** | 5.042 | **0.57949** | 0.57949 | 0.20282 | 2.857 | yes |
| 8 | 5.531 | 0.15843 | 0.58627 | 0.20520 | **0.772** | yes |
| 9 | 6.814 | 0.17400 | 0.58627 | 0.20520 | **0.848** | yes |
| 10 | 7.661 | 0.20724 | 0.58627 | 0.20520 | 1.010 | yes |
| **11** | 8.458 | 0.14728 | 0.58627 | 0.20520 | **0.718** | **no** |
| 12 | 9.278 | 0.17559 | 0.58627 | 0.20520 | 0.856 | yes |
| 13 | 10.125 | 0.16193 | 0.58627 | 0.20520 | 0.789 | yes |

The envelope of the PVC (amplitude ×1.3, QRS width ×2) pushes the running maximum of `np.maximum.accumulate` up to **0.58627**, which is **3.3×** a median beat. From then on **every** beat is referenced against that value, while the threshold stays pinned at 0.20520 — the running maximum has no memory limit and no decay, so the one abnormal beat permanently redefines the reference level for the rest of the record:

$$
0.35 \times 0.58627 = 0.20520
$$

Of the six beats after the PVC, **five have an envelope below the threshold at their reference peak position** (0.772, 0.848, 1.010, 0.718, 0.856, 0.789). Four of them happen to be detected anyway — because the threshold candidates are local maxima of the envelope and the envelope's maxima do not sit at the reference peaks, plus instantaneous excursions caused by noise — but **beat 11 disappears completely**.

This is the most famous weakness of adaptive thresholding: the Pan–Tompkins original uses an "expanding maximum" so that the threshold can follow the noise baseline upwards, and that is exactly why it cannot follow it back down again. The price is that **a one-off maximum never retires**, so a single unusually large beat permanently raises the bar for every beat that follows it. The standard correction adds a forgetting factor:

$$
\text{thr}[n] = \alpha \cdot \max_{m \le n}\ \text{env}[m]
\quad\longrightarrow\quad
\text{thr}[n] = \alpha \cdot \max\!\big(\tfrac{1}{\kappa}\,\text{thr}[n-1],\ \text{env}[n]\big)
$$

The standard correction is to add a forgetting factor ($\kappa$ decays the threshold once per beat). **This solution deliberately does not modify the pipeline**: the table above exists to measure the consequences of the expanding-maximum design itself, and changing the pipeline would remove exactly what is being measured.

### Measured results: the `peak_fraction` sweep

| $\alpha$ | Candidates | Grouped | Peaks | Matched | Missed | False | Min interval | Min margin |
|---|---|---|---|---|---|---|---|---|
| 0.05 | 47 | 14 | 14 | 12 | **1** | **2** | 103 | 1.04 |
| 0.10 | 27 | 14 | 14 | 13 | 0 | **1** | 109 | 1.07 |
| **0.15** | 21 | 13 | 13 | **13** | 0 | 0 | 179 | 1.80 |
| **0.20** | 21 | 13 | 13 | **13** | 0 | 0 | 179 | 1.35 |
| **0.25** | 20 | 13 | 13 | **13** | 0 | 0 | 179 | 1.08 |
| 0.30 | 16 | 12 | 12 | 12 | **1** | 0 | 179 | 1.04 |
| **0.35 (the article's value)** | 16 | 12 | 12 | 12 | **1** | 0 | 179 | **0.89** |
| 0.40 | 10 | 7 | 7 | 7 | **6** | 0 | 289 | 1.82 |
| 0.45 | 10 | 7 | 7 | 7 | **6** | 0 | 289 | 1.62 |
| 0.50 | 10 | 7 | 7 | 7 | **6** | 0 | 289 | 1.46 |
| 0.55 | 10 | 7 | 7 | 7 | **6** | 0 | 289 | 1.32 |
| 0.60 | 10 | 7 | 7 | 7 | **6** | 0 | 289 | 1.21 |

The safe interval is **$\alpha \in [0.15,\ 0.25]$**, only 0.10 wide. The article's $\alpha = 0.35$ **already lies outside the safe interval**: it misses one beat and the minimum margin falls to **0.89** — that is, the weakest peak it accepts does not mathematically exceed the threshold and was only picked up by the grouping and the local-maximum search. The article's remark that "a detector with no margin is not a detector" is already in force on this record.

**The threshold at which T waves become false positives is far lower than the exercise expects**: false peaks only start to appear at $\alpha \le 0.10$ (at most 2 of them). A T wave has about 20 % of the R-peak amplitude, and the envelope is $x^2$, so the T-wave envelope is only 4 % of the R peak's; even at $\alpha = 0.05$, where the threshold is $0.05 \times 0.58627 = 0.029$, it is still high relative to the $0.04 \times$ R envelope, and the T wave only just crosses the line. **The squared envelope makes T waves harder to mistake than intuition suggests** — a side benefit of Pan–Tompkins choosing $x^2$ rather than $|x|$.

### HRV panel: both outliers are **inside** the SDNN band

| Series | Mean RR | SDNN | RMSSD | Falling outside mean ± SDNN |
|---|---|---|---|---|
| Ground truth | 842.82 ms | **171.69 ms** | 293.98 ms | Beat 7 (488.9 ms), beat 8 (1283.3 ms) |
| Detected | 918.94 ms | 292.49 ms | 461.34 ms | Beat 7 (497.2), beat 8 (1283.3), beat 10 (1619.4 ms) |

**The exercise expects "two points clearly outside the SDNN band on the HRV panel", and the measured count is zero.** The reason is arithmetic rather than statistical: SDNN is the **standard deviation computed from that very series**, and two extreme values among twelve intervals push SDNN out to 172 ms, so those two extremes automatically end up inside $\pm 1$ SD. The panel is therefore incapable of showing what it is meant to show, no matter how abnormal the beats were.

$$
\frac{488.9 - 842.8}{171.69} = -2.06\,\sigma, \qquad
\frac{1283.3 - 842.8}{171.69} = +2.56\,\sigma
$$

Here the −2.06 $\sigma$ point falls inside the band and the +2.56 $\sigma$ point falls just outside its edge — but with "$\pm 1$ SD" as the criterion only one of them barely escapes. To **see** the PVC on the plot you need $\pm 2$ SD, or a second test on the RR differences, not $\pm 1$ SD. **Using the standard deviation of a series as that series' own outlier criterion is circular reasoning.**

The third outlier in the detected series (1619.4 ms) is not a detection error; it is the direct consequence of **missing a beat**: two RR intervals merge into one.

### Pitfalls

- **Inserting beats necessarily changes the record length.** "Everything else unchanged" cannot be honoured here: a 10.0 s record at 72 bpm cannot hold 13 beats including a PVC and a compensatory pause. This is not a flaw in the model, it is an arithmetic problem in the question.
- **A missed beat is more dangerous than a false one.** A false positive produces a spuriously short RR, which the refractory period and consistency checks can catch; a missed beat produces a spuriously long RR, which *looks like* a genuine sinus pause.
- **The safe interval is only 0.10 wide, and the article's value lies outside it.** That says $\alpha$ is not a constant you can "set once"; it is a **function of the record's character**: the wider the R-peak amplitude variation and the more prominent the ectopic beat, the narrower the safe interval.
- **The false peaks at 0.05 and 0.10 look like a broken detector but are really a threshold below the T wave.** The two can be told apart by *where* the peaks fall — 160 ms before the R wave or 300 ms after it — not by how many there are.

---

## 練習 3：換上真實的 MIT-BIH 記錄

> ### ⚠ 這條程式路徑在本環境中**未經測試**
>
> `wfdb` **沒有安裝**，本解答也**不安裝**任何套件。因此下列兩行程式碼
> `wfdb.rdrecord('100', pn_dir='mitdb')` 與 `wfdb.rdann('100', 'atr', pn_dir='mitdb')`
> **在這裡沒有執行過一次**。本解答改用一份合成替代記錄，刻意攜帶練習要求檢查的三個性質，
> 然後把正文的管線**完全不改**地跑一遍。

### 做法

替代記錄與正文的合成記錄有三個差異：

| 性質 | 記錄 06 的模型 | 本解答的替代記錄 |
|---|---|---|
| 基線漂移 | 單一 0.20 Hz 正弦，幅度 0.30 | 0.05 / 0.11 / 0.23 Hz 三個分量 + 緩慢隨機遊走 + **4.0 s 處 80 ms 的 0.30 mV 階躍** |
| R 峰幅度 | 4 % 抖動（比值約 1.08） | 呼吸性調變 ±35 % + 5 % 慢漂移 |
| R 峰幅度變異係數 | 4 % | **21.1 %**（0.718–1.362 mV，比值 1.90） |

### (a) 真實基線漂移去通之後 ST 段是否仍有殘餘

ST 段取 R+60 ms 至 R+200 ms，並把帶通後的訊號再以 1.5 Hz 低通，把「漂移」與「寬頻噪聲」分開：

| 噪聲模型 | ST 段 rms (mV) | ST 段峰峰值 (mV) | TP 段 rms (mV) |
|---|---|---|---|
| 單一 0.20 Hz 正弦（正文模型） | 0.01797 | 0.09122 | 0.01425 |
| 4 分量 + 遊走 + 階躍 | **0.02606** | **0.15467** | 0.02476 |

ST 段峰峰值從 0.09122 升到 0.15467 mV（**1.7 倍**）。機制很直接：**0.20 Hz 正弦是平穩的、
純週期的擾動，這道隔離低通幾乎原樣通過**；而 80 ms 的基線跳變是一個**非平穩事件**，
低通的沖激響應長達數秒，因此留下整個階躍的殘餘。

必須先講清楚這個 1.5 Hz 低通的**角色**：它不是去漂移的，而是**隔離**漂移的。
程式把它印出來免得被誤讀成「高通把漂移濾掉了」：

| 頻率 | 0.05 Hz | 0.11 Hz | 0.20 Hz | 0.23 Hz | 0.5 Hz |
|---|---|---|---|---|---|
| $\|H\|$ | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.9999 |

所以上表的 ST rms **就是殘餘漂移本身**，不是漂移通過高通後的指數衰減。
（若截止真是 0.5 Hz，$N = 8$ 的高階項會給出 $(0.20/0.5)^8 = 1.0\times10^{-3}$ 量級的衰減；
實際截止 1.5 Hz 給的是 $(0.20/1.5)^8 = 9.989\times10^{-8}$——兩者都不是這個設定下發生的情形。）
對一個 80 ms 內完成的階躍，濾波器還沒有時間「適應」，殘餘就是整個 0.30 mV 的量級。
**「RMS 漂移」與「峰值漂移」是兩個不同的量，而臨床文獻報的是後者。**

### (b) 幅度變異 21 % 下 $\alpha = 0.35$ 是否仍然合適

| $\alpha$ | 峰 | 真值 | 匹配 | SDNN 量測 | SDNN 真值 | RMSSD 量測 | RMSSD 真值 | HR (bpm) |
|---|---|---|---|---|---|---|---|---|
| 0.05 | 14 | 12 | 12 | 209.46 | 28.96 | 164.06 | 32.81 | 85.56 |
| 0.08 | 14 | 12 | 12 | 196.07 | 28.96 | 209.41 | 32.81 | 85.56 |
| 0.10 | 13 | 12 | 12 | 158.74 | 28.96 | 129.23 | 32.81 | 78.98 |
| 0.12 | 13 | 12 | 12 | 158.74 | 28.96 | 129.23 | 32.81 | 78.98 |
| **0.15** | **12** | 12 | **12** | **28.36** | 28.96 | 33.10 | 32.81 | 72.39 |
| **0.20** | **12** | 12 | **12** | **28.36** | 28.96 | 33.10 | 32.81 | 72.39 |
| 0.25 | 11 | 12 | 11 | 280.21 | 28.96 | 416.96 | 32.81 | 65.81 |
| 0.30 | 10 | 12 | 10 | 564.58 | 28.96 | 851.38 | 32.81 | 59.23 |
| **0.35（正文值）** | **10** | 12 | 10 | 564.58 | 28.96 | 851.38 | 32.81 | 59.23 |
| 0.40 | 10 | 12 | 10 | 564.58 | 28.96 | 851.38 | 32.81 | 59.23 |
| 0.50 | 7 | 12 | 7 | 867.09 | 28.96 | 1501.64 | 32.81 | 43.49 |

**$\alpha = 0.35$ 在 21.1 % 變異係數的記錄上只找到 10 / 12 個心搏，漏掉第 8、9 搏。**
可用的 $\alpha$ 只有 0.15 與 0.20。在這兩個值上：

| 指標 | 量測 | 真值 | 差 |
|---|---|---|---|
| SDNN | 28.36 ms | 28.96 ms | **−0.59 ms** |
| RMSSD | 33.10 ms | 32.81 ms | **+0.29 ms** |
| 心率 | 72.39 bpm | 72.37 bpm | +0.02 bpm |
| pNN50 | 10 % | — | — |

這是本文 HRV 面板的第一個可信對照，而且**只有在 $\alpha$ 重新調過之後才成立**。
把它直接搬到真實資料上會得到 564.58 ms 的 SDNN——比真值大 19 倍，而這個數字看起來仍然
「像一個 SDNN」，不會引起任何懷疑。

### 換上真實記錄後會有什麼不同（未經測試）

以下是**推論**，不是量測。每一條都對應本解答用替代記錄量到的同一個現象。

1. **讀取層**：`wfdb.rdrecord` 回傳 650000 樣本 × 2 導程、11-bit 解析度、基準 1024 ADU/mV，
   以及 `fs = 360`。要取決於 `sig_name`、`units`、`baseline`、`adc_gain` 這幾個欄位，
   **不能假設單位就是 mV**。物理幅度的正規化是新增的一步，本文沒有對應程式碼。
2. **去噪層**：真實記錄的肌電噪聲是**有色**的（集中在 20–100 Hz 的肌電頻譜），
   這正是本文第五篇的討論指出的「白噪聲是小波去噪的最佳情況」的反面。
   本文的 $\hat\sigma$ 已經因為 45 Hz 低通而低估 37 倍；真實資料上這個低估會更大還是更小，
   取決於肌電譜形，**必須重測**。
3. **偵測層**：真實 ECG 的 R 波不是一個高斯葉瓣，而是包含 Q、S、ST 段與 T 波起始的複合體，
   基線也隨呼吸移動。`HALF = 8` 個樣本（22 ms）的參考峰搜尋窗在真實資料上**太窄**。
   標準做法是用一個與 QRS 寬度相關的窗（例如 $\pm 0.10$ s），這是必須改的一處。
4. **HRV 層**：真實資料有 PVC 與其他心律不整。用本文這個偵測器跑 10 秒的記錄 100，
   大概率會得到一條被異常搏動污染的 RR 序列，而 $\pm 1$ SD 帶（正如練習 2 所示）
   **不會**把這些異常標出來。
5. **可再現性層**：`wfdb.rdrecord` 對同一個 `pn_dir` 回傳同一組位元組，這一點可以信；
   但 `pn_dir='mitdb'` 需要一個本地資料庫副本，`wfdb.wfdbdl('100', 'mitdb')` 會下載它。
   下載下來的檔案內容是固定的，但**檔案的存在與否不屬於本文的 `config` 區塊**，
   所以本文定義的可再現性等式在使用真實資料時需要擴充。

### 陷阱

- **「真實 R 峰幅度變異遠大於 4 %」這句話的實際後果不是偵測率下降一點點，而是 $\alpha$ 必須重調，
  而重調後的一切數字都不能和原本的比較。** 本文正文的 HRV 對照（26.32 對 25.73 ms）
  只在「$\alpha$ 對這個記錄是對的」的前提下成立。
- **單純的噪聲 rms 會低估真實基線問題。** 0.01797 對 0.02606 mV 看起來只差 1.4 倍，
  但峰值漂移差 1.7 倍，而且真正的問題（階躍）完全不會表現在 rms 上。
- **替代記錄不是真實記錄。** 它的基線模型、肌電譜、QRS 形態都仍然是高斯葉瓣組成的，
  而真實資料不是。所以本節量到的**數字**（21.1 %、1.7 倍、10/12）不能引用為
  「MIT-BIH 記錄 100 的性質」；能引用的是**機制**。

![練習 3：(a) 替代記錄的基線成分，單一 0.20 Hz 正弦、四個分量加隨機遊走、以及 4.0 s 處的 80 ms 階躍；(b) 12 個真實 R 峰幅度與兩個 $\alpha$ 值各自漏掉的搏；(c) $\alpha$ 掃描下的量測 SDNN 與真值 SDNN（對數軸），只有 $\alpha \in [0.15, 0.20]$ 落在真值上。](assets/solutions/sol06_realish.png)

*Exercise 3 — (a) The baseline components of the stand-in record: a single 0.20 Hz sine, four tones plus a slow random walk, and an 80 ms step at 4.0 s. (b) The twelve true R amplitudes with the beats each of two $\alpha$ values loses. (c) Measured SDNN against the ground truth as $\alpha$ is swept (log scale): only $\alpha \in [0.15, 0.20]$ lands on the truth.*

> ### ⚠ This code path is **untested** in this environment
>
> `wfdb` is **not installed**, and this solution **does not install** anything. The two lines of code
> `wfdb.rdrecord('100', pn_dir='mitdb')` and `wfdb.rdann('100', 'atr', pn_dir='mitdb')` have therefore
> **never been executed here even once**. This solution instead uses a synthetic stand-in record that
> deliberately carries the three properties the exercise asks you to check, and then runs the article's
> pipeline over it **completely unchanged**.

### Method

The stand-in record differs from the article's synthetic record in three ways:

| Property | Record 06's model | This solution's stand-in record |
|---|---|---|
| Baseline wander | A single 0.20 Hz sine, amplitude 0.30 | Three components at 0.05 / 0.11 / 0.23 Hz + a slow random walk + **an 80 ms, 0.30 mV step at 4.0 s** |
| R-peak amplitude | 4 % jitter (a ratio of about 1.08) | Respiratory modulation ±35 % plus 5 % of slow drift |
| R-peak amplitude coefficient of variation | 4 % | **21.1 %** (0.718–1.362 mV, a ratio of 1.90) |

### (a) Does a residual remain in the ST segment after real baseline wander is high-passed out?

Take the ST segment from R+60 ms to R+200 ms, and low-pass the band-passed signal once more at 1.5 Hz in order to separate "wander" from "broadband noise":

| Noise model | ST-segment rms (mV) | ST-segment peak-to-peak (mV) | TP-segment rms (mV) |
|---|---|---|---|
| Single 0.20 Hz sine (the article's model) | 0.01797 | 0.09122 | 0.01425 |
| 4 components + random walk + step | **0.02606** | **0.15467** | 0.02476 |

The ST-segment peak-to-peak figure rises from 0.09122 to 0.15467 mV (**1.7×**). The mechanism is direct: **a 0.20 Hz sine is a stationary, purely periodic disturbance, and this isolating low-pass passes it almost untouched**, whereas an 80 ms baseline step is a **non-stationary event** whose low-pass impulse response lasts for seconds, so the whole step is left behind as residual.

The **role** of that 1.5 Hz low-pass has to be stated first: it does not remove the wander, it **isolates** the wander from the broadband noise that the band-pass left behind, and the script prints its response so that it cannot be misread as "the high-pass removed the drift":

| Frequency | 0.05 Hz | 0.11 Hz | 0.20 Hz | 0.23 Hz | 0.5 Hz |
|---|---|---|---|---|---|
| $\|H\|$ | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.9999 |

So the ST rms above **is the residual wander itself**, not an exponential decay of the wander after passing the high-pass. (If the cutoff really were 0.5 Hz, the $N = 8$ higher-order term would give a decay of order $(0.20/0.5)^8 = 1.0\times10^{-3}$; the actual 1.5 Hz cutoff gives $(0.20/1.5)^8 = 9.989\times10^{-8}$ — neither is what happens with this setting.) For a step that completes inside 80 ms, the filter has had no time to "adapt", and the residual is the full 0.30 mV. **"RMS wander" and "peak wander" are two different quantities, and the clinical literature reports the latter.**

### (b) Is $\alpha = 0.35$ still appropriate at 21 % amplitude variation?

| $\alpha$ | Peaks | Ground truth | Matched | SDNN measured | SDNN truth | RMSSD measured | RMSSD truth | HR (bpm) |
|---|---|---|---|---|---|---|---|---|
| 0.05 | 14 | 12 | 12 | 209.46 | 28.96 | 164.06 | 32.81 | 85.56 |
| 0.08 | 14 | 12 | 12 | 196.07 | 28.96 | 209.41 | 32.81 | 85.56 |
| 0.10 | 13 | 12 | 12 | 158.74 | 28.96 | 129.23 | 32.81 | 78.98 |
| 0.12 | 13 | 12 | 12 | 158.74 | 28.96 | 129.23 | 32.81 | 78.98 |
| **0.15** | **12** | 12 | **12** | **28.36** | 28.96 | 33.10 | 32.81 | 72.39 |
| **0.20** | **12** | 12 | **12** | **28.36** | 28.96 | 33.10 | 32.81 | 72.39 |
| 0.25 | 11 | 12 | 11 | 280.21 | 28.96 | 416.96 | 32.81 | 65.81 |
| 0.30 | 10 | 12 | 10 | 564.58 | 28.96 | 851.38 | 32.81 | 59.23 |
| **0.35 (the article's value)** | **10** | 12 | 10 | 564.58 | 28.96 | 851.38 | 32.81 | 59.23 |
| 0.40 | 10 | 12 | 10 | 564.58 | 28.96 | 851.38 | 32.81 | 59.23 |
| 0.50 | 7 | 12 | 7 | 867.09 | 28.96 | 1501.64 | 32.81 | 43.49 |

**At $\alpha = 0.35$, on a record with a 21.1 % coefficient of variation, only 10 of 12 beats are found**, and beats 8 and 9 are the ones lost. The only usable values of $\alpha$ are 0.15 and 0.20, and the fact that two adjacent values work while their neighbours do not tells you how narrow the usable window is: this is not a parameter you can set once for a whole class of records. At those two values:

| Metric | Measured | Truth | Difference |
|---|---|---|---|
| SDNN | 28.36 ms | 28.96 ms | **−0.59 ms** |
| RMSSD | 33.10 ms | 32.81 ms | **+0.29 ms** |
| Heart rate | 72.39 bpm | 72.37 bpm | +0.02 bpm |
| pNN50 | 10 % | — | — |

This is the first credible cross-check of the HRV panel in this article, and it **only holds once $\alpha$ has been retuned**. Carried over unchanged to real data it produces an SDNN of 564.58 ms — 19 times the truth — and that number still *looks* like an SDNN, so nothing about it would raise suspicion.

### What would change on a real record (untested)

The following is **inference**, not measurement. Each item corresponds to the same phenomenon that was measured here on the stand-in record.

1. **The reading layer**: `wfdb.rdrecord` returns 650000 samples × 2 leads, 11-bit resolution, a baseline of 1024 ADU/mV and `fs = 360`. Depending on `sig_name`, `units`, `baseline` and `adc_gain`, **the units must not be assumed to be mV**. Normalising to physical amplitude is an extra step for which the article has no corresponding code.
2. **The denoising layer**: the muscle noise on a real record is **coloured** (concentrated in the 20–100 Hz EMG spectrum), which is precisely the opposite of the "white noise is the best case for wavelet denoising" discussed in article 05. The article's $\hat\sigma$ is already underestimated 37-fold because of the 45 Hz low-pass; on real data whether that underestimation grows or shrinks depends on the shape of the EMG spectrum and **must be re-measured**.
3. **The detection layer**: a real ECG R wave is not a Gaussian lobe but a complex comprising Q, S, the ST segment and the onset of T, and the baseline moves with respiration. The `HALF = 8`-sample (22 ms) reference-peak search window is **too narrow** for real data. The standard practice is a window tied to the QRS width (for example $\pm 0.10$ s), and that is a change that has to be made.
4. **The HRV layer**: real data contains PVCs and other arrhythmias. Running this detector over 10 seconds of record 100 will most likely produce an RR series contaminated by ectopic beats, and the $\pm 1$ SD band (as Exercise 2 showed) will **not** flag them.
5. **The reproducibility layer**: `wfdb.rdrecord` does return the same bytes for the same `pn_dir`, and that can be relied on; but `pn_dir='mitdb'` requires a local copy of the database, which `wfdb.wfdbdl('100', 'mitdb')` will download. The contents of the downloaded file are fixed, but **the existence of the file is not part of this article's `config` block**, so the reproducibility equality defined here needs extending when real data is used.

### Pitfalls

- **The real consequence of "real R-peak amplitude varies far more than 4 %" is not a slightly lower detection rate; it is that $\alpha$ has to be retuned, and after retuning none of the numbers are comparable with the originals.** The article's HRV comparison (26.32 against 25.73 ms) holds only under the premise that "$\alpha$ is right for this record".
- **A plain noise rms understates the real baseline problem.** 0.01797 against 0.02606 mV looks like a factor of only 1.4, but the peak wander differs by 1.7×, and the actual problem (the step) does not appear in an rms at all.
- **The stand-in record is not the real record.** Its baseline model, EMG spectrum and QRS morphology are still built out of Gaussian lobes, and real data is not. So the **numbers** measured in this section (21.1 %, 1.7×, 10/12) must not be cited as "properties of MIT-BIH record 100"; what can be cited is the **mechanism**.

---

## 小結

| 量 | 關係 | 實測 |
|---|---|---|
| 正文錨點 | 通用門檻的 SNR / 幅度代價 | **+0.73 dB / −0.58 dB** |
| 只門檻 `cD1`–`cD3`（$\lambda$ 相同） | SNR / 幅度代價 | +0.56 dB / −0.26 dB（未支配） |
| 只門檻 `cD1`–`cD3`（幅度損失相同） | 所需 $\lambda$ / SNR | 2.56× / **+0.99 dB（支配）** |
| SURE（硬） | 風險極小值 | $\lambda = 154.2\,\sigma$ → **−1.60 dB / −24.08 dB** |
| $\hat\sigma$ 的低估倍數 | cD4 噪聲 / cD1 噪聲 | **37×**（$\hat\sigma$）/ **47×** |
| PVC 後被膨脹最大值壓低的搏 | env / 門檻 < 1 | 6 個中有 **5 個** |
| $\alpha$ 安全區間（PVC 記錄） | 13/13 且無多餘峰 | **0.15 … 0.25** |
| 正文 $\alpha = 0.35$ 在 PVC 記錄 | 找到心搏 | **12 / 13** |
| 最小心搏間隔 vs 不反應期 | 比值 | **1.99×** |
| 真值 RR 的 SDNN（含兩個極端間隔） | 偏離點數 | **0 個落在 ±1 SD 內** |
| 替代記錄的 R 峰變異係數 | 對比正文的 4 % | **21.1 %** |
| ST 段殘餘漂移峰峰值 | 階躍 vs 正弦 | **1.7×** |
| $\alpha = 0.35$ 在 21.1 % 變異記錄 | 找到心搏 | **10 / 12** |
| $\alpha = 0.20$ 的 HRV 交叉檢查 | SDNN / RMSSD / HR 誤差 | **−0.59 ms / +0.29 ms / +0.02 bpm** |

## Takeaways

| Quantity | Relation | Measured |
|---|---|---|
| Article anchor | SNR / amplitude cost of the universal threshold | **+0.73 dB / −0.58 dB** |
| Threshold `cD1`–`cD3` only (same $\lambda$) | SNR / amplitude cost | +0.56 dB / −0.26 dB (not dominated) |
| Threshold `cD1`–`cD3` only (same amplitude loss) | required $\lambda$ / SNR | 2.56× / **+0.99 dB (dominates)** |
| SURE (hard) | risk minimiser | $\lambda = 154.2\,\sigma$ → **−1.60 dB / −24.08 dB** |
| Factor by which $\hat\sigma$ underestimates | cD4 noise / cD1 noise | **37×** ($\hat\sigma$) / **47×** |
| Beats suppressed by the dilated-maximum threshold after PVC | env / threshold < 1 | **5 out of 6** |
| Safe $\alpha$ interval (PVC record) | 13/13 with no spurious peaks | **0.15 … 0.25** |
| The article's $\alpha = 0.35$ on the PVC record | beats found | **12 / 13** |
| Minimum beat interval vs refractory period | ratio | **1.99×** |
| SDNN of the true RR (including the two extreme intervals) | number of outliers | **0 fall within ±1 SD** |
| R-peak coefficient of variation of the substitute record | against the article's 4 % | **21.1 %** |
| ST-segment residual drift, peak-to-peak | step vs sine | **1.7×** |
| $\alpha = 0.35$ on the 21.1 %-variability record | beats found | **10 / 12** |
| HRV cross-check at $\alpha = 0.20$ | SDNN / RMSSD / HR error | **−0.59 ms / +0.29 ms / +0.02 bpm** |

## Three problems to report

1. **Exercise 2's "13 beats were found" does not hold**: at $\alpha = 0.35$ only 12 are found, and the
   11th beat is swallowed by the dilated-maximum threshold. Also, "minimum beat interval 287 samples =
   797 ms" is the value **before the PVC was inserted**; after insertion it becomes
   179 samples = 497.2 ms.
2. **Exercise 2's "the HRV panel shows two points clearly outside the ±1 SD band" does not hold**: the two
   extreme intervals stretch SDNN to 172 ms, so both fall **inside** ±1 SD. Using the standard deviation
   of a series as that same series' outlier criterion is circular.
3. **An arithmetic problem in Exercise 2**: a 10.0 s, 72 bpm record cannot hold 13 beats including a PVC
   and the compensatory pause (11.754 s is required). This solution extends the record to 12.0 s and says
   so.

One further observation, unrelated to the exercises but relevant to Exercise 1: the article's $\hat\sigma$ is
taken from `coeffs[-1]`, and pywt's `wavedec` returns `[cA_L, cD_L, …, cD_1]`, so `coeffs[-1]` really is the
finest `cD1` — **article 06's usage is correct**. (Article 05 labels `coeffs[1]` as `cD1` and
`coeffs[-1]` as `cA_L`; both labels are reversed.)

## Next

- Back to [article 06](../curriculum/02_advanced/06-end-to-end.md)
- Continue to [article 07 solutions](07_solutions.md)
