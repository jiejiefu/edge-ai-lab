---
title_en: "Advanced Wavelet Techniques: Exercise Solutions (Part 5)"
title: "深入小波技術：練習解答（系列第五篇）"
author: "Signal Processing Team"
date: "2026-05-18"
layout: article
tags:
  - signal-processing
  - exercises
  - wavelets
  - thresholding
  - wavelet-packets
  - best-tree
  - pywt
---

> **← [系列目錄](README.md) | [下一篇：實務案例與可再現性 解答 →](06_solutions.md)**

> **← [Series index](README.md) | [Next: Part 6 solutions →](06_solutions.md)**


本篇是[第五篇正文](../curriculum/02_advanced/05-wavelets.md)三道練習的完整解答。每一道都附上可直接執行的程式碼
（`solutions/05_solutions_demo.py`），程式會印出本文件引用的每一個數字。

Runnable code: `python3.10 solutions/05_solutions_demo.py`

> This is the full worked solution to the three exercises in
> [article 05](../curriculum/02_advanced/05-wavelets.md). Every number quoted below is printed by
> the companion script.
>
> **Three of the exercise's own claims did not survive measurement**, and they are
> corrected in place rather than quietly smoothed over:
>
> | Exercise claim | Measured |
> |---|---|
> | Ex. 1: "$\lambda$ (1.1343 and 1.2099) exceeds $\max|cD1| = 0.6149$" | **correct** |
> | Ex. 2: the MSE-minimising $\lambda/\sigma$ "should be clearly below 1" | **wrong** — it is 3.131 (hard) and 1.707 (soft) |
> | Ex. 3: `pywt.WaveletPacket.get_level(3, 'greedy')` | **raises `ValueError`** — PyWavelets accepts only `'natural'` and `'freq'` |

---

## 練習 1：重現那個「什麼都沒發生」的實驗

### 做法

把測試訊號換回單一穩態正弦 `clean = np.sin(2 * np.pi * 5 * t)`（$n = 2048$、$\sigma_n = 0.30$、
db4、level 5、`mode='symmetric'`），其餘參數不動，兩種 $\sigma$ 估計式都跑一次，然後把噪聲標準差
從 0.30 逐步降到 0.05。關鍵是分開追蹤**三個量**：$\max|cD1|$（絕對量）、$\lambda$（隨 $\sigma$ 縮放）
與存活係數數。

### 量測結果

單一 5 Hz 正弦，$\sqrt{2\ln n} = 3.9050$：

| $\sigma$ 估計來源 | $\hat\sigma$ | $\lambda$ | $\max|cD1|$ | 存活 | $\max|\hat d_{hard} - \hat d_{soft}|$ |
|---|---|---|---|---|---|
| `coeffs[-1]`（cA5） | 0.2905 | **1.1343** | 0.6149 | 0 / 2010 | **0.0000000000** |
| `coeffs[1]`（cD1） | 0.3098 | **1.2099** | 0.6149 | 0 / 2010 | **0.0000000000** |

**兩個 $\lambda$ 都大於 $\max|cD1| = 0.6149$，因此兩者都精確為 0.0。** 正文的預測完全正確。

但有一個正文沒提到的細節：乾淨的 5 Hz 正弦在 cD1 裡**並非完全為零**。

| 量 | 值 | 來源 |
|---|---|---|
| 乾淨正弦的 $\max|cD1|$ | **0.5038**（索引 3） | 記錄起點在 `symmetric` 模式下的邊界假影 |
| 乾淨正弦的 $\operatorname{median}|cD1|$ | 0.0771 | 同上 |

噪聲掃描（每列都用同一個種子 42 重抽噪聲）：

| $\sigma_n$ | $\lambda$ | $\max|cD1|$ | 存活 | $\max|\hat d_{hard} - \hat d_{soft}|$ | NSNR | NSNR（不處理） | $\lambda/\sigma$ |
|---|---|---|---|---|---|---|---|
| 0.30 | 1.2099 | 0.6149 | 0 / 2010 | **0.000e+00** | 22.18 | 7.44 | 4.033 |
| 0.25 | 0.9980 | 0.5248 | 0 / 2010 | **0.000e+00** | 23.52 | 9.02 | 3.992 |
| 0.20 | 0.8378 | 0.4347 | 0 / 2010 | **0.000e+00** | 25.05 | 10.96 | 4.189 |
| 0.16 | 0.6848 | 0.4471 | 0 / 2010 | **0.000e+00** | 26.42 | 12.90 | 4.280 |
| 0.14 | 0.5935 | 0.4542 | 0 / 2010 | **0.000e+00** | 27.15 | 14.06 | 4.239 |
| 0.12 | 0.5172 | 0.4613 | 0 / 2010 | **0.000e+00** | 27.91 | 15.40 | 4.310 |
| 0.11 | 0.4504 | 0.4649 | **1 / 2010** | 1.079e-01 | 29.01 | 16.15 | 4.094 |
| 0.10 | 0.4250 | 0.4684 | **1 / 2010** | 1.018e-01 | 29.46 | 16.98 | 4.250 |
| 0.08 | 0.3641 | 0.4755 | **1 / 2010** | 8.721e-02 | 30.35 | 18.92 | 4.552 |
| 0.06 | 0.3254 | 0.4826 | **1 / 2010** | 7.793e-02 | 31.21 | 21.42 | 5.423 |
| 0.05 | 0.3427 | 0.4861 | **1 / 2010** | 8.207e-02 | 31.61 | 23.00 | **6.853** |

**臨界點被夾在 $\sigma_n = 0.12$（仍然全空）與 $\sigma_n = 0.11$（出現 1 個存活）之間。**

### 為什麼：門檻是相對量，訊號地板是絕對量

練習預期的直覺是「噪聲太大所以細節帶被淹沒，噪聲變小後訊號就會浮出來」。真實機制不是這樣。

$$\lambda = \hat\sigma\sqrt{2\ln N}$$

$\lambda$ **隨 $\sigma_n$ 線性縮小**，因為乘數 $\sqrt{2\ln n} = 3.9050$ 是常數。而純 5 Hz 正弦在 cD1 裡
殘留的那個係數（索引 3，$\max|cD1| = 0.5038$）來自 `symmetric` 模式把記錄起點鏡射：斜率的鏡像是轉角，
轉角在細節帶裡是一個固定的絕對量，**與噪聲無關**。因此臨界條件是一個絕對值比較

$$
\sigma_{\text{eff}} \sqrt{2\ln N} < 0.5038
\quad\Longrightarrow\quad
\sigma_{\text{eff}} < 0.1290
$$

實測的跨越點 $\sigma_n \in (0.11,\;0.12)$ 與此一致。若訊號本身真的在細節帶有內容（例如正文的瞬態-rich
訊號），那個內容的幅度是 $O(1)$ 而噪聲地板也是 $O(\sigma)$，比較結果會隨 $\sigma$ 單調改變；本題的
「訊號」只有 0.5038，而且只有**一個**係數，所以跨越發生得非常晚。

第二個機制更值得注意：**$\lambda/\sigma$ 不是常數**（0.30 時 4.033，0.05 時 6.853）。因為 cD1 裡的
median $|cD1|$ 有兩個來源——噪聲（$0.6745\sigma$）與正弦的邊界洩漏（實測 0.0771）。當
$0.6745 \times 0.05 = 0.0337$ 落後於 0.0771 時，MAD 估計式讀到的主要是**訊號而非噪聲**，
$\hat\sigma$ 被灌大，$\lambda$ 反而上升。也就是說：

> **估計式恰恰在實驗「開始有作用」的那個點失效。** 這不是巧合，而是同一個量的兩面：$\hat\sigma$ 被
> 灌大正是因為細節帶開始帶訊號。

### 陷阱

- **「0 個存活」與「1 個存活」之間沒有平滑過渡。** 存活數是 0 或 1，沒有中間值；$0.11$ 與 $0.12$ 之間
  只隔 0.01 的噪聲標準差。這個臨界點之所以存在，是因為 $\lambda$ 與一個固定地板做絕對比較。
- **那 1 個存活係數不是訊號，是邊界假影。** 它位於 cD1 索引 3，也就是記錄的第 4 個樣本，來自
  `symmetric` 延伸把起點的斜率變成轉角。若把 `mode` 改成 `periodization` 或把記錄首尾補零，這個係數
  就會消失，臨界點也會跟著移動。**用單一穩態正弦做去噪實驗時，這個假影是唯一能讓實驗「看起來有作用」的
  東西**——這正是為什麼正文的訊號必須是瞬態豐富的。
- **1 個存活遠比正文的 18 個弱。** $\max|\hat d_{hard} - \hat d_{soft}|$ 只有 $1.079\times10^{-1}$，而正文是 0.557。
- **降低噪聲改善了 NSNR，但沒有改善實驗。** NSNR 從 22.18 dB 升到 31.61 dB（不處理的話只有 7.44 → 23.00），
  可是硬／軟兩者仍然只在 1 個係數上不同。**「指標變好」與「對照變有意義」是兩件事。**

![練習 1：三個面板。(a) 三個噪聲水準下的 $|cD1|$ 軌跡與各自的通用閾值線，只有正弦自身的邊界洩漏會越線；(b) 存活係數數與 $\max|\hat d_{hard} - \hat d_{soft}|$ 對 $\sigma_n$ 的掃描，陰影標出 0.11–0.12 的臨界帶；(c) $\lambda$、$\max|cD1|$ 與正弦自身的 cD1 地板，顯示跨越是絕對量比較。](assets/solutions/sol05_empty_experiment.png)

*Exercise 1 — three panels. (a) The $|cD1|$ trace at three noise levels with each universal threshold drawn in: only the tone's own boundary leakage ever clears the line. (b) Survivor count and $\max|\hat d_{hard} - \hat d_{soft}|$ against $\sigma_n$, with the 0.11–0.12 edge shaded. (c) $\lambda$, $\max|cD1|$ and the tone's own cD1 floor, showing that the crossing is an absolute comparison.*

### Method

Put the test signal back to a single stationary sine, `clean = np.sin(2 * np.pi * 5 * t)` ($n = 2048$, $\sigma_n = 0.30$, db4, level 5, `mode='symmetric'`), and change nothing else. Run both $\sigma$ estimators once, then walk the noise standard deviation down from 0.30 to 0.05 in steps. The point of the experiment is to track **three quantities separately**: $\max|cD1|$ (an absolute quantity), $\lambda$ (which scales with $\sigma$) and the survivor count. Only by keeping them apart can you see which of them actually moves when the experiment appears to "start working".

### Measured results

A single 5 Hz sine, with $\sqrt{2\ln n} = 3.9050$:

| $\sigma$ estimate source | $\hat\sigma$ | $\lambda$ | $\max|cD1|$ | Survivors | $\max|\hat d_{hard} - \hat d_{soft}|$ |
|---|---|---|---|---|---|
| `coeffs[-1]` (cA5) | 0.2905 | **1.1343** | 0.6149 | 0 / 2010 | **0.0000000000** |
| `coeffs[1]` (cD1) | 0.3098 | **1.2099** | 0.6149 | 0 / 2010 | **0.0000000000** |

**Both $\lambda$ values exceed $\max|cD1| = 0.6149$, so both give exactly 0.0.** The article's prediction is completely correct: the threshold is set so far above the detail band that nothing survives, and the hard and soft estimates then agree to all ten printed digits. That is the point of the exercise — not that thresholding "does nothing" in general, but that when the threshold sits above every coefficient there is no bias–variance trade-off left to make, because both ends of it have collapsed onto the identity.

There is one detail the article does not mention, however: the clean 5 Hz sine is **not exactly zero** inside cD1, and that residue is what the threshold is actually being compared against.

| Quantity | Value | Source |
|---|---|---|
| $\max|cD1|$ of the clean sine | **0.5038** (index 3) | Boundary artefact at the start of the record under `symmetric` mode |
| $\operatorname{median}|cD1|$ of the clean sine | 0.0771 | Same |

The noise sweep (every row redraws the noise from the same seed 42):

| $\sigma_n$ | $\lambda$ | $\max|cD1|$ | Survivors | $\max|\hat d_{hard} - \hat d_{soft}|$ | NSNR | NSNR (no processing) | $\lambda/\sigma$ |
|---|---|---|---|---|---|---|---|
| 0.30 | 1.2099 | 0.6149 | 0 / 2010 | **0.000e+00** | 22.18 | 7.44 | 4.033 |
| 0.25 | 0.9980 | 0.5248 | 0 / 2010 | **0.000e+00** | 23.52 | 9.02 | 3.992 |
| 0.20 | 0.8378 | 0.4347 | 0 / 2010 | **0.000e+00** | 25.05 | 10.96 | 4.189 |
| 0.16 | 0.6848 | 0.4471 | 0 / 2010 | **0.000e+00** | 26.42 | 12.90 | 4.280 |
| 0.14 | 0.5935 | 0.4542 | 0 / 2010 | **0.000e+00** | 27.15 | 14.06 | 4.239 |
| 0.12 | 0.5172 | 0.4613 | 0 / 2010 | **0.000e+00** | 27.91 | 15.40 | 4.310 |
| 0.11 | 0.4504 | 0.4649 | **1 / 2010** | 1.079e-01 | 29.01 | 16.15 | 4.094 |
| 0.10 | 0.4250 | 0.4684 | **1 / 2010** | 1.018e-01 | 29.46 | 16.98 | 4.250 |
| 0.08 | 0.3641 | 0.4755 | **1 / 2010** | 8.721e-02 | 30.35 | 18.92 | 4.552 |
| 0.06 | 0.3254 | 0.4826 | **1 / 2010** | 7.793e-02 | 31.21 | 21.42 | 5.423 |
| 0.05 | 0.3427 | 0.4861 | **1 / 2010** | 8.207e-02 | 31.61 | 23.00 | **6.853** |

**The crossing point is bracketed between $\sigma_n = 0.12$ (still completely empty) and $\sigma_n = 0.11$ (one survivor appears).**

### Why: the threshold is relative, the signal floor is absolute

The intuition the exercise leads you to is "the noise is so large that the detail band is swamped, and once the noise shrinks the signal floats up". The real mechanism is nothing like that.

$$
\lambda = \hat\sigma\sqrt{2\ln N}
$$

$\lambda$ **shrinks linearly with $\sigma_n$**, because the multiplier $\sqrt{2\ln n} = 3.9050$ is a constant. Meanwhile the single coefficient the pure 5 Hz sine leaves behind in cD1 (index 3, $\max|cD1| = 0.5038$) comes from `symmetric` mode mirroring the start of the record: the mirror of a slope is a corner, and a corner in a detail band is a fixed **absolute** quantity that has nothing to do with the noise. So the crossing condition is an absolute comparison:

$$
\sigma_{\text{eff}} \sqrt{2\ln N} < 0.5038
\quad\Longrightarrow\quad
\sigma_{\text{eff}} < 0.1290
$$

The measured crossing at $\sigma_n \in (0.11,\;0.12)$ agrees with this. Had the signal genuinely carried content in the detail band (as the article's transient-rich signal does), that content would be $O(1)$ in amplitude while the noise floor is $O(\sigma)$, so the comparison would move monotonically with $\sigma$; in this exercise the "signal" is 0.5038 and consists of a **single** coefficient, which is why the crossing happens so late.

A second mechanism is more remarkable: **$\lambda/\sigma$ is not a constant** (4.033 at $\sigma_n = 0.30$, 6.853 at 0.05). The reason is that the median $|cD1|$ inside cD1 has two contributors — the noise ($0.6745\sigma$) and the boundary leakage of the sine (measured at 0.0771). Once $0.6745 \times 0.05 = 0.0337$ falls behind 0.0771, the MAD estimator is reading mostly **signal rather than noise**, $\hat\sigma$ is inflated, and $\lambda$ goes *up*. In other words:

> **The estimator fails at precisely the point where the experiment "starts doing something".** This is not a coincidence: it is two faces of the same fact, namely that $\hat\sigma$ is inflated *because* the detail band has started carrying signal.

### Pitfalls

- **There is no smooth transition between "0 survivors" and "1 survivor".** The survivor count is either 0 or 1, with nothing in between; only 0.01 of noise standard deviation separates $\sigma_n = 0.11$ from $\sigma_n = 0.12$. That this edge exists at all follows from $\lambda$ being compared in absolute terms against a fixed floor.
- **That one surviving coefficient is not signal, it is a boundary artefact.** It sits at cD1 index 3, i.e. the 4th sample of the record, and comes from the `symmetric` extension turning the slope at the start into a corner. Switch `mode` to `periodization`, or pad the record with zeros at both ends, and the coefficient disappears and the crossing point moves with it. **When you denoise a single stationary sine, that artefact is the only thing that can make the experiment "look like it is doing something"** — which is exactly why the article's signal has to be transient-rich.
- **One survivor is far weaker than the article's 18.** $\max|\hat d_{hard} - \hat d_{soft}|$ is only $1.079\times10^{-1}$, against 0.557 in the article.
- **Lowering the noise improved the NSNR but not the experiment.** NSNR rises from 22.18 dB to 31.61 dB (7.44 → 23.00 dB without any processing), yet hard and soft still differ on exactly one coefficient. **"The metric improved" and "the comparison became meaningful" are two different things.**

---

## 練習 2：掃描閾值，分開報告偏差與噪聲

### 做法

固定 db4、level 5 與正文的瞬態-rich 測試訊號，$\hat\sigma = 0.1669$、$\sqrt{2\ln N} = 4.0787$、
通用閾值 $\lambda = 0.6808$、輸入 SNR 13.98 dB（不處理的 MSE 為 0.02236）。先照練習指定的
$0.2\sigma \to 2.5\sigma$（20 點）掃描，再**把範圍擴到 $6\sigma$** 才能找到真正的極小值。

> **本題的預測有誤。** 練習說「MSE 最小值對應的 $\lambda/\sigma$ 應該**明顯小於 1**」。實測不是。

### 量測結果（照練習指定的掃描，硬閾值）

| $\lambda/\sigma$ | $\lambda$ | 存活 | MSE | NSNR (dB) | 殘餘噪聲功率 | 閾值偏差功率 | 偏差佔 MSE |
|---|---|---|---|---|---|---|---|
| 0.200 | 0.0334 | 3295 | 0.022310 | 13.99 | 0.022250 | 0.000060 | 0.3 % |
| 0.321 | 0.0536 | 2882 | 0.022135 | 14.02 | 0.021885 | 0.000249 | 1.1 % |
| 0.442 | 0.0738 | 2500 | 0.021795 | 14.09 | 0.021180 | 0.000616 | 2.8 % |
| 0.563 | 0.0940 | 2131 | 0.021211 | 14.21 | 0.020019 | 0.001192 | 5.6 % |
| 0.684 | 0.1142 | 1817 | 0.020376 | 14.38 | 0.018479 | 0.001897 | 9.3 % |
| 0.805 | 0.1344 | 1523 | 0.019325 | 14.61 | 0.016566 | 0.002759 | 14.3 % |
| 0.926 | 0.1546 | 1260 | 0.017993 | 14.92 | 0.014345 | 0.003648 | 20.3 % |
| 1.047 | 0.1748 | 1032 | 0.016508 | 15.30 | 0.012048 | 0.004459 | 27.0 % |
| 1.168 | 0.1950 | 850 | 0.015105 | 15.68 | 0.010004 | 0.005101 | 33.8 % |
| 1.289 | 0.2152 | 673 | 0.013335 | 16.22 | 0.007759 | 0.005576 | 41.8 % |
| 1.411 | 0.2354 | 514 | 0.011555 | 16.84 | 0.005723 | 0.005832 | 50.5 % |
| 1.532 | 0.2556 | 395 | 0.009845 | 17.54 | 0.004110 | 0.005735 | 58.3 % |
| 1.653 | 0.2758 | 286 | 0.008038 | 18.42 | 0.002683 | 0.005355 | 66.6 % |
| 1.774 | 0.2961 | 224 | 0.007009 | 19.02 | 0.001966 | 0.005043 | 72.0 % |
| 1.895 | 0.3163 | 171 | 0.005940 | 19.73 | 0.001348 | 0.004592 | 77.3 % |
| 2.016 | 0.3365 | 126 | 0.004988 | 20.49 | 0.000879 | 0.004110 | 82.4 % |
| 2.137 | 0.3567 | 95 | 0.004366 | 21.07 | 0.000603 | 0.003764 | 86.2 % |
| 2.258 | 0.3769 | 72 | 0.003825 | 21.65 | 0.000408 | 0.003417 | 89.3 % |
| 2.379 | 0.3971 | 53 | 0.003131 | 22.51 | 0.000242 | 0.002889 | 92.3 % |
| **2.500** | 0.4173 | 46 | **0.002838** | 22.94 | 0.000185 | 0.002652 | 93.5 % |

**指定範圍內的 MSE 是單調遞減的**，所以「最小值」落在右端點 $\lambda/\sigma = 2.500$。
通用閾值 $\sqrt{2\ln N} = 4.079$ 在指定範圍**之外**，因此這條掃描在定義上不可能找到最小值。

### 擴大範圍後的真正極小值

| 規則 | $\lambda/\sigma$ | $\lambda$ | 存活 | MSE | NSNR (dB) | 殘餘噪聲 | 閾值偏差 | 幅度保留 |
|---|---|---|---|---|---|---|---|---|
| **hard** | **3.131** | 0.5226 | 24 | **0.002219** | 24.01 | 0.000061 | 0.002158 | 99.88 % |
| **soft** | **1.707** | 0.2850 | 262 | 0.002442 | 23.59 | 0.000205 | 0.002237 | 99.65 % |

| 規則 | $\lambda/\sigma$ 極小值 | 通用閾值超出量 | 換來的 NSNR |
|---|---|---|---|
| hard | 3.131 | 0.95 $\sigma$ | **+0.37 dB** |
| soft | 1.707 | 2.37 $\sigma$ | **+2.37 dB** |

**兩個極小值都大於 1，不是小於 1。** 練習的預測方向錯了，但結論方向對了：通用閾值確實過於保守，
只是保守的量是 $O(1)$ 倍 $\sigma$（0.95 $\sigma$ 與 2.37 $\sigma$），不是數量級的差距。

### 為什麼極小值不會低於 $1\sigma$

極小化 MSE 等價於極小化「殘餘噪聲 + 偏差」。殘餘噪聲功率隨 $\lambda$ 單調遞減；偏差功率隨存活係數數
$K$ 增長，而 $K$ 隨 $\lambda$ 單調遞減。兩者交叉處就是 $\lambda_{\text{opt}}$。在這個訊號上，
存活係數的**訊號／噪聲比**大到即使 $\lambda = 1\sigma$ 仍有很多真實係數存活（262 個），此時偏差
仍不足以抵消殘餘噪聲，硬閾值要一路漲到 $3.13\sigma$ 才開始轉折。

換句話說，「$\lambda_{\text{opt}} < \sigma$」只在**係數非常稀疏**的訊號上成立（此時 $1\sigma$ 就能把大
部分係數砍掉）。瞬態-rich 的 ECG 類訊號並不稀疏——18 個存活 vs 3994 個總數看似極稀疏，但那 18 個
攜帶了 10–46 % 的逐帶能量。

### 硬／軟的偏差功率排序會翻轉

| $\lambda/\sigma$ | 規則 | 存活 | MSE | NSNR | 殘餘噪聲 | 閾值偏差 | 偏差佔比 | 幅度保留 |
|---|---|---|---|---|---|---|---|---|
| 4.079（通用） | hard | 18 | 0.002418 | 23.64 | 0.000045 | **0.002373** | 98.1 % | 99.83 % |
| 4.079（通用） | soft | 18 | 0.004218 | 21.22 | 0.000035 | **0.004183** | 99.2 % | 99.40 % |
| 3.131（hard 極小） | hard | 24 | 0.002219 | 24.01 | 0.000061 | **0.002158** | 97.3 % | 99.88 % |
| 3.131（hard 極小） | soft | 24 | 0.003357 | 22.21 | 0.000039 | **0.003318** | 98.8 % | 99.47 % |
| 1.707（soft 極小） | hard | 262 | 0.007617 | 18.65 | 0.002393 | **0.005224** | 68.6 % | 100.50 % |
| 1.707（soft 極小） | soft | 262 | 0.002442 | 23.59 | 0.000205 | **0.002237** | 91.6 % | 99.65 % |

軟／硬的比值穿越 1.0 的位置：

| 量 | 穿越點（$\lambda/\sigma$） | 說明 |
|---|---|---|
| 閾值偏差功率 | **0.609** 與 **2.450** | 兩個穿越點，區間內軟閾值偏差**較小** |
| MSE | **2.498** | 高於 2.450 那一側硬閾值較好 |
| 殘餘噪聲功率 | **從不穿越** | 軟閾值在所有 $\lambda$ 都留下更少的噪聲 |

**排序確實翻轉了**：在通用閾值處軟／硬偏差比為 1.763（硬較低），在硬閾值的極小值處為 1.537，
在軟閾值的極小值處降到 **0.428**（軟較低）。

### 為什麼會翻轉，以及這為什麼改變實務選擇

偏差功率排序由「存活係數數 $K$」與「每個係數被縮多少 $\lambda$」之積決定。硬閾值的偏差只有被**刪掉**
的係數帶來的失真；軟閾值的偏差則是 $K\lambda^2$ 的量級。當 $\lambda$ 很小（$\ll 1\sigma$）時 $K$ 極大
（262 個），軟閾值把每個係數都往零拉，等於額外刪掉一大塊能量，於是它的 MSE 反而低於硬閾值——這就是
Donoho 偏差–方差論證的核心：$\lambda$ 較小時軟閾值較好，$\lambda$ 較大時硬閾值較好。

實務影響是實在的：

- **需要幅度忠實度時**（ECG R 波振幅、振動故障幅值、任何要拿係數值回推物理量的應用），
  通用閾值（4.079 $\sigma$）下硬閾值的幅度保留是 99.83 %，軟閾值是 99.40 %。此時偏差就是誤差，
  硬閾值勝出。
- **只要平滑輸出時**（顯示、分類前的去雜訊），$\lambda$ 落到軟閾值的極小值附近（1.707 $\sigma$）
  仍可拿到 23.59 dB，且偏差較低。此時軟閾值勝出。
- **結論不是「硬比較好」或「軟比較好」，而是「$\lambda$ 與規則必須一起選」。** 同一個 $\lambda$
  下的兩種規則不是兩種方法，而是同一條偏差–方差曲線上的兩點。

### 陷阱

- **單一 NSNR 會誤導，而且這次誤導的方向與正文相反。** 只看 NSNR，硬閾值在所有 $\lambda$ 都比較好
  （其曲線全程在軟閾值下方）。但殘餘噪聲功率顯示軟閾值**永遠**更好——也就是說「軟閾值去噪能力較差」
  這個結論完全來自偏差。誤差分解讓這個結論可以被拆開。
- **投影法有它的天花板。** 「偏差」是誤差在噪聲向量正交方向上的分量，因此在 $\lambda$ 很小的時候，
  硬閾值刪掉的三千多個係數裡所含的**噪聲**也會落進這個桶裡。換句話說，小 $\lambda$ 下的「偏差功率」
  不純粹是收縮失真。這個翻轉是真的，但**部分**是單一噪聲向量投影的量測假象。要消除這個疑慮，
  應改用隨機重複注入噪聲、平均 $\overline{b^2}$ 的方法。
- **$\lambda/\sigma = 1.707$ 下硬閾值的幅度保留是 100.50 %，比原始訊號還大。** 這是因為硬閾值只刪不改，
  刪掉的噪聲能量被保留的係數部分抵銷，$\operatorname{std}$ 略微上升。**「幅度保留 > 100 %」不是 bug，
  但它說明這個指標在小 $\lambda$ 下不穩健。**

![練習 2：兩個面板。(a) 硬／軟閾值的 MSE 對 $\lambda/\sigma$，標出兩個極小值（3.131 與 1.707）與通用閾值 4.079；(b) 軟／硬偏差功率比與 MSE 比對 $\lambda/\sigma$，顯示偏差功率排序在 0.61 與 2.45 兩處翻轉，而殘餘噪聲比從不穿越 1.0。](assets/solutions/sol05_threshold_sweep.png)

*Exercise 2 — two panels. (a) MSE against $\lambda/\sigma$ for both rules, with the two minima (3.131 and 1.707) and the universal threshold at 4.079 marked. (b) The soft/hard bias-power ratio and MSE ratio against $\lambda/\sigma$: the bias ordering flips at 0.61 and 2.45, while the residual-noise ratio never crosses 1.0.*

### Method

Hold db4, level 5 and the article's transient-rich test signal fixed, so $\hat\sigma = 0.1669$, $\sqrt{2\ln N} = 4.0787$, the universal threshold $\lambda = 0.6808$ and the input SNR is 13.98 dB (with an unprocessed MSE of 0.02236). First run the sweep the exercise specifies, $0.2\sigma \to 2.5\sigma$ in 20 points, then **widen the range out to $6\sigma$**, which is what it takes to find the true minimum.

> **The prediction in this exercise is wrong.** It states that the $\lambda/\sigma$ minimising MSE "should be **clearly below 1**". Measured, that is not the case.

### Measured results (the sweep specified by the exercise, hard threshold)

| $\lambda/\sigma$ | $\lambda$ | Survivors | MSE | NSNR (dB) | Residual noise power | Threshold bias power | Bias share of MSE |
|---|---|---|---|---|---|---|---|
| 0.200 | 0.0334 | 3295 | 0.022310 | 13.99 | 0.022250 | 0.000060 | 0.3 % |
| 0.321 | 0.0536 | 2882 | 0.022135 | 14.02 | 0.021885 | 0.000249 | 1.1 % |
| 0.442 | 0.0738 | 2500 | 0.021795 | 14.09 | 0.021180 | 0.000616 | 2.8 % |
| 0.563 | 0.0940 | 2131 | 0.021211 | 14.21 | 0.020019 | 0.001192 | 5.6 % |
| 0.684 | 0.1142 | 1817 | 0.020376 | 14.38 | 0.018479 | 0.001897 | 9.3 % |
| 0.805 | 0.1344 | 1523 | 0.019325 | 14.61 | 0.016566 | 0.002759 | 14.3 % |
| 0.926 | 0.1546 | 1260 | 0.017993 | 14.92 | 0.014345 | 0.003648 | 20.3 % |
| 1.047 | 0.1748 | 1032 | 0.016508 | 15.30 | 0.012048 | 0.004459 | 27.0 % |
| 1.168 | 0.1950 | 850 | 0.015105 | 15.68 | 0.010004 | 0.005101 | 33.8 % |
| 1.289 | 0.2152 | 673 | 0.013335 | 16.22 | 0.007759 | 0.005576 | 41.8 % |
| 1.411 | 0.2354 | 514 | 0.011555 | 16.84 | 0.005723 | 0.005832 | 50.5 % |
| 1.532 | 0.2556 | 395 | 0.009845 | 17.54 | 0.004110 | 0.005735 | 58.3 % |
| 1.653 | 0.2758 | 286 | 0.008038 | 18.42 | 0.002683 | 0.005355 | 66.6 % |
| 1.774 | 0.2961 | 224 | 0.007009 | 19.02 | 0.001966 | 0.005043 | 72.0 % |
| 1.895 | 0.3163 | 171 | 0.005940 | 19.73 | 0.001348 | 0.004592 | 77.3 % |
| 2.016 | 0.3365 | 126 | 0.004988 | 20.49 | 0.000879 | 0.004110 | 82.4 % |
| 2.137 | 0.3567 | 95 | 0.004366 | 21.07 | 0.000603 | 0.003764 | 86.2 % |
| 2.258 | 0.3769 | 72 | 0.003825 | 21.65 | 0.000408 | 0.003417 | 89.3 % |
| 2.379 | 0.3971 | 53 | 0.003131 | 22.51 | 0.000242 | 0.002889 | 92.3 % |
| **2.500** | 0.4173 | 46 | **0.002838** | 22.94 | 0.000185 | 0.002652 | 93.5 % |

**The MSE decreases monotonically across the specified range**, so the "minimum" lands on the right-hand endpoint, $\lambda/\sigma = 2.500$. The universal threshold $\sqrt{2\ln N} = 4.079$ lies **outside** the specified range, which means this sweep cannot find a minimum even in principle: it never samples the region where the MSE turns over. Reporting the endpoint as "the optimum" would be a mistake of exactly the kind this exercise set out to expose, and it is worth noticing how easy it is to make.

### The true minimum after widening the range

| Rule | $\lambda/\sigma$ | $\lambda$ | Survivors | MSE | NSNR (dB) | Residual noise | Threshold bias | Amplitude retained |
|---|---|---|---|---|---|---|---|---|
| **hard** | **3.131** | 0.5226 | 24 | **0.002219** | 24.01 | 0.000061 | 0.002158 | 99.88 % |
| **soft** | **1.707** | 0.2850 | 262 | 0.002442 | 23.59 | 0.000205 | 0.002237 | 99.65 % |

| Rule | Minimum $\lambda/\sigma$ | Overshoot past the universal threshold | NSNR it buys |
|---|---|---|---|
| hard | 3.131 | 0.95 $\sigma$ | **+0.37 dB** |
| soft | 1.707 | 2.37 $\sigma$ | **+2.37 dB** |

**Both minima are greater than 1, not less.** The direction of the exercise's prediction is wrong, but the direction of its conclusion is right: the universal threshold really is too conservative — but the amount of conservatism is $O(1)$ multiples of $\sigma$ (0.95 $\sigma$ and 2.37 $\sigma$), not an order of magnitude. That distinction matters in practice, because an $O(1)$ overshoot is recoverable by rescaling $\lambda$, whereas an order-of-magnitude overshoot would mean the estimator itself was wrong.

### Why the minimum cannot sit below $1\sigma$

Minimising the MSE is equivalent to minimising "residual noise + bias". The residual noise power falls monotonically with $\lambda$, while the bias power grows with the survivor count $K$, and $K$ falls monotonically with $\lambda$. The crossing of the two is $\lambda_{\text{opt}}$. On this signal the **signal-to-noise ratio of the surviving coefficients** is high enough that even at $\lambda = 1\sigma$ plenty of genuine coefficients survive (262 of them), so the bias is still not enough to offset the residual noise, and the hard threshold has to climb all the way to $3.13\sigma$ before it turns over.

Put another way, "$\lambda_{\text{opt}} < \sigma$" only holds for signals whose coefficients are **very sparse** (where $1\sigma$ already removes most of them). Transient-rich ECG-like signals are not sparse — 18 survivors out of 3994 looks extremely sparse, but those 18 carry 10–46 % of the per-band energy, which is exactly why deleting them at $1\sigma$ is not free. Sparsity in *count* and sparsity in *energy* are two different properties, and the MSE minimiser responds to the second one.

### The hard/soft bias-power ordering flips

| $\lambda/\sigma$ | Rule | Survivors | MSE | NSNR | Residual noise | Threshold bias | Bias share | Amplitude retained |
|---|---|---|---|---|---|---|---|---|
| 4.079 (universal) | hard | 18 | 0.002418 | 23.64 | 0.000045 | **0.002373** | 98.1 % | 99.83 % |
| 4.079 (universal) | soft | 18 | 0.004218 | 21.22 | 0.000035 | **0.004183** | 99.2 % | 99.40 % |
| 3.131 (hard minimum) | hard | 24 | 0.002219 | 24.01 | 0.000061 | **0.002158** | 97.3 % | 99.88 % |
| 3.131 (hard minimum) | soft | 24 | 0.003357 | 22.21 | 0.000039 | **0.003318** | 98.8 % | 99.47 % |
| 1.707 (soft minimum) | hard | 262 | 0.007617 | 18.65 | 0.002393 | **0.005224** | 68.6 % | 100.50 % |
| 1.707 (soft minimum) | soft | 262 | 0.002442 | 23.59 | 0.000205 | **0.002237** | 91.6 % | 99.65 % |

Where the soft/hard ratio crosses 1.0:

| Quantity | Crossing point ($\lambda/\sigma$) | Reading |
|---|---|---|
| Threshold bias power | **0.609** and **2.450** | Two crossings; inside the interval soft has the **lower** bias |
| MSE | **2.498** | On the far side of 2.450 the hard threshold is better |
| Residual noise power | **never crosses** | The soft threshold leaves less noise at every $\lambda$ |

**The ordering really does flip**: at the universal threshold the soft/hard bias ratio is 1.763 (hard is lower), at the hard threshold's own minimum it is 1.537, and at the soft threshold's minimum it drops to **0.428** (soft is lower). Since two crossings exist rather than one, the comparison has to be redone at whichever $\lambda$ you are actually going to use, and there is no single ordering that holds everywhere on the curve.

### Why it flips, and why that changes the practical choice

The bias-power ordering is decided by the product of the survivor count $K$ and how hard each coefficient is shrunk (by $\lambda$). Hard thresholding biases only through the distortion of the coefficients it **deletes**; soft thresholding biases by an amount of order $K\lambda^2$. When $\lambda$ is small ($\ll 1\sigma$), $K$ is very large (262 here), and soft thresholding drags every coefficient towards zero, which amounts to deleting a further large chunk of energy — so its MSE ends up *lower* than the hard threshold's. That is the core of Donoho's bias–variance argument: soft is better at small $\lambda$, hard is better at large $\lambda$.

The practical consequences are real:

- **When amplitude fidelity is required** (ECG R-wave amplitude, vibration fault amplitude, any application that feeds coefficient values back into a physical quantity), the amplitude retained at the universal threshold (4.079 $\sigma$) is 99.83 % for hard and 99.40 % for soft. There the bias *is* the error, and the hard threshold wins.
- **When only a smooth output matters** (display, denoising before classification), letting $\lambda$ fall near the soft threshold's minimum (1.707 $\sigma$) still reaches 23.59 dB with lower bias. There the soft threshold wins.
- **The conclusion is neither "hard is better" nor "soft is better" but "$\lambda$ and the rule must be chosen together".** The two rules at one fixed $\lambda$ are not two methods; they are two points on the same bias–variance curve.

### Pitfalls

- **A single NSNR misleads, and here it misleads in the direction opposite to the article's.** Judging by NSNR alone, the hard threshold is better at every $\lambda$ (its curve lies entirely below the soft one). But the residual noise power shows the soft threshold is **always** better — which means the conclusion "soft thresholding denoises worse" comes entirely from the bias. The error decomposition lets that conclusion be taken apart.
- **The projection method has a ceiling.** "Bias" is the component of the error orthogonal to the noise vector, so at small $\lambda$ some of the **noise** contained in the three thousand-odd coefficients that hard thresholding deletes also lands in that bucket. In other words, the "bias power" at small $\lambda$ is not purely shrinkage distortion. The flip is real, but it is **partly** an artefact of projecting onto a single noise vector; to remove that doubt you should re-inject noise repeatedly at random and average $\overline{b^2}$ instead.
- **At $\lambda/\sigma = 1.707$ the hard threshold retains 100.50 % of the amplitude, more than the original signal.** That is because hard thresholding only deletes and never modifies, so the removed noise energy partly cancels against the retained coefficients and the $\operatorname{std}$ rises slightly. **"Amplitude retained > 100 %" is not a bug**, but it does show that this metric is not robust at small $\lambda$.

---

## 練習 3：最佳樹選擇與基函數比較

### 做法

對五個阻尼爆發（90 / 150 / 210 / 270 / 350 Hz）計算三種 level-3 划分：plain DWT、完整小波包、
以及最佳樹。

> **本題的 API 指示有誤。** `pywt.WaveletPacket.get_level(3, 'greedy')` 會丟出
> `ValueError: Invalid order: greedy`。PyWavelets 1.8 的 `get_level` 只接受 `order='natural'` 與
> `order='freq'`；**最佳基（best-basis）選擇並不在函式庫裡**。因此本解答改用 `walk()` 把整棵樹取出來，
> 自行實作標準的貪婪擴張：不斷把能量最大的葉節點一分為二，直到葉節點數等於 $2^J$。

### 量測結果 (a)：三種划分

總能量在所有划分下相同（Parseval）：**187.9971**。

| 節點 | 完整小波包 (%) | 最佳樹 (%) | 狀態 |
|---|---|---|---|
| `aaa` | 0.48 | 0.48 | 兩者都保留 |
| `aad` | 21.16 | 21.16 | 兩者都保留 |
| `ada` | 21.61 | — | **被最佳樹丟棄** |
| `adaa` | — | 8.65 | **最佳樹新增** |
| `adad` | — | 12.97 | **最佳樹新增** |
| `add` | 19.14 | 19.14 | 兩者都保留 |
| `da` | — | 3.89 | **最佳樹新增（較粗節點）** |
| `daa` | **0.01** | — | **被最佳樹丟棄** |
| `dad` | **3.88** | — | **被最佳樹丟棄** |
| `dda` | 17.34 | 17.34 | 兩者都保留 |
| `ddd` | 16.37 | 16.37 | 兩者都保留 |

對照的 plain DWT：

| 係數 | 能量 (%) |
|---|---|
| `cA3` | 0.48 |
| `cD3` | 21.16 |
| `cD2` | 40.75 |
| `cD1` | 37.61 |

最佳樹的「交易」只有一筆，非常清楚：

$$
\underbrace{\texttt{daa}\;(0.01) + \texttt{dad}\;(3.88)}_{\text{兩個最低能量節點，共 3.89 \%}}
\;\longrightarrow\;
\underbrace{\texttt{da}\;(3.89)}_{\text{合併為一個較粗節點，騰出兩個名額}}
$$

$$
\texttt{ada}\;(21.61) \;\longrightarrow\; \texttt{adaa}\;(8.65) + \texttt{adad}\;(12.97)
$$

**丟棄兩個低能量節點（合計 3.89 %），換成一個高能量節點（21.61 %）的兩半。** 這就是最佳樹的全部
機制：名額是固定的，所以要花在能量最大的地方。正文圖 2(a) 裡 `add` / `ada` / `dda` / `ddd` 這幾個大
節點不需要任何改動——它們本來就已經被獨立切開了。

### 量測結果 (b)：六個小波的「最佳可達洩漏」

案例 A（90 / 150 Hz，對照）與案例 C（140 / 230 Hz）：

| 小波 | A 最佳頻帶 | A DWT 洩漏 | A 小波包洩漏 | A 改善 | C 最佳頻帶 | C DWT 洩漏 | C 小波包洩漏 | C 改善 |
|---|---|---|---|---|---|---|---|---|
| `db2` | `cD3` | 33.29 % | 33.29 % | **1.00×** | `cD2` | 101.64 % | 1.380 % | **73.6×** |
| `db3` | `cD3` | 26.14 % | 26.14 % | **1.00×** | `cD2` | 96.04 % | 0.247 % | **389×** |
| `db4` | `cD3` | 21.31 % | 21.31 % | **1.00×** | `cD2` | 93.19 % | 0.022 % | **4163×** |
| `sym2` | `cD3` | 33.29 % | 33.29 % | **1.00×** | `cD2` | 101.64 % | 1.380 % | **73.6×** |
| `sym4` | `cD3` | 21.31 % | 21.31 % | **1.00×** | `cD2` | 93.19 % | 0.089 % | **1047×** |
| `coif3` | `cD3` | 13.93 % | 13.93 % | **1.00×** | `cD2` | 90.35 % | **0.008 %** | **11418×** |

**練習的三項預測全部成立**，而且順序完全符合：`db2` / `sym2`（消失矩 2）洩漏 1.38 %，`db4` 以上
（消失矩 4）降到 0.022–0.089 %，`coif3`（小波消失矩 6）最小，0.008 %。案例 A 的改善倍數在六個小波
下**全部精確為 1.000×**，案例 C 則跨 **73.6× 到 11418×**。

| 小波 | 小波消失矩 | A 洩漏 | C 洩漏 | C 改善 | 對照 A |
|---|---|---|---|---|---|
| `db2` / `sym2` | 2 | 33.29 % | 1.380 % | 73.6× | 1.00× |
| `db3` | 3 | 26.14 % | 0.247 % | 389× | 1.00× |
| `db4` / `sym4` | 4 | 21.31 % | 0.022 / 0.089 % | 4163× / 1047× | 1.00× |
| `coif3` | 6 | **13.93 %** | **0.008 %** | **11418×** | 1.00× |

### 為什麼消失矩數決定洩漏

消失矩的定義是 $\int t^k \psi(t)\,\mathrm{d}t = 0$（$k = 0, 1, \dots, N-1$）。它的直接後果是**分析
濾波器 $h[n]$ 的長度 $2N$ 且 $N$ 個消失矩**，因此它的頻率響應 $|H(e^{j\omega})|$ 在 $\omega = 0$ 附近
的前 $N-1$ 階導數為零，也就是

$$
|H(e^{j\omega})| \approx 1 - c\,\left(\frac{\omega}{2\pi}\right)^{2N}, \qquad \omega \to 0
$$

**衰減的起始階數就是 $2N$。** $N$ 越大，過渡帶越陡、阻帶衰減越快，因此遠離截止頻率之後的響應越小，
洩漏也越小。這正好解釋了兩件事：

1. **為什麼 `db2` 與 `sym2` 的數字完全相同。** 兩者在消失矩（2）與濾波器長度（4）上相同，因此同一個
   頻帶的響應形狀相同，選出的節點也相同。Symlet 的改進在**相位**（更對稱）而不在幅度。
2. **為什麼 `db4` 與 `sym4` 的 A 欄位相同但 C 欄位不同。** A 的兩個頻率（90 / 150 Hz）落在同一個
   `cD3` 內，比較的是該濾波器在帶內的**平坦度**，`db4` 與 `sym4` 在此一致（21.31 %）。C 的兩個頻率
   分處 `add` / `ada` 的切割點兩側，比較的是該**節點在切割點對側的抑制**，這才會分出 0.022 % 與
   0.089 %。

### 陷阱：Haar（`db1`）為什麼不在清單裡

把 `db1` 加進去會得到一個假結論：

| 小波 | C 最佳頻帶 | C DWT 洩漏 | C 小波包洩漏 | 改善 |
|---|---|---|---|---|
| `db1` | `cD3` | 0.16 % | 0.16 % | **1.00×** |

`db1` 讓案例 C 看起來「完全沒有改善」，這與「小波包永遠更好」的直覺相反。原因是**50 % 保留門檻對
`db1` 完全失效**：Haar 在 case C 的四個 DWT 頻帶裡，保留目標頻率最多的只有 49 %（`cD2`）與 32 %
（`cD3`），沒有任何一個達到門檻。程式因此退回「在所有頻帶中取最小比值」的後備搜尋，而後備搜尋挑中了
`cD3`——一個只保留 32 % 目標、卻恰好把 230 Hz 壓到 0.16 % 的頻帶。**那不是分離，那是把兩個頻率都刪掉。**

這是本練習最實用的一課：**任何「最佳可達洩漏」的指標都必須附帶一個「目標頻率保留了多少」的門檻，
否則它獎勵的是把目標也刪掉。** 練習的清單剛好避開了 `db1`，但這個陷阱在真實研究中非常常見。

### 為什麼文獻建議「不同頻段用不同小波」，以及代價

小波束（wavelets of wavelets / wavelet packets of wavelets）的做法是：對每個小波候選各算一次最佳樹，
再從 $M$ 個候選中挑選總代價最低者。理由是上表直接給出的——**在 60–130 Hz 這個帶，`db2` 與 `coif3`
的選擇性幾乎一樣（`cD3` 兩者都選），但洩漏從 33.29 % 降到 13.93 %；在 190–245 Hz 這個帶，
兩者的差距則是兩個數量級。** 也就是說小波的「好壞」是**相對某個頻段**而言的，沒有一個小波在所有
頻段都最好。

計算代價是三層的：

1. **時間**：每個候選小波都要重跑一次完整分解。$M$ 個候選就是 $M$ 倍。
2. **記憶體**：要同時保存 $M$ 棵樹的葉節點能量。若深度到 $J$，單棵樹 $2^J$ 個葉節點。
3. **過度適配**：最佳樹的**名額**（$2^J$）與**代價函數**（能量或熵）都是用輸入資料決定的。在參數
   估計的場景裡，這等於把資料用到兩次，估計會偏樂觀。標準的緩解做法是巢狀交叉驗證：外層決定小波，
   內層決定樹，並且**外層的評分必須在內層沒見過的資料上算**。

另外，最佳樹的輸出維度隨深度指數增長（$2^J$ 個葉節點），而深度 $J$ 又被記錄長度與噪聲水平限制——
這是本文正文討論過的取捨。

![練習 3：兩個面板。(a) 完整 level-3 小波包與貪婪最佳樹的能量佔比並排比較，節點標記 `=`／`+`／`-` 表示保留、新增、丟棄，並標出兩個總能量相同；(b) 六個小波在案例 A（灰，對照）與案例 C（藍）下的最佳可達洩漏，對數軸。](assets/solutions/sol05_best_tree.png)

*Exercise 3 — two panels. (a) Energy shares of the full level-3 packets against the greedy best tree, with each node marked `=`, `+` or `-` for kept, added or dropped, and the identical total energy stated. (b) Best-achievable leakage for six wavelets in case A (grey, the control) and case C (blue), on a log axis.*

### Method

For five damped bursts (90 / 150 / 210 / 270 / 350 Hz) compute three level-3 partitions: the plain DWT, the full wavelet packet, and the best tree.

> **The API instruction in this exercise is wrong.** `pywt.WaveletPacket.get_level(3, 'greedy')` raises
> `ValueError: Invalid order: greedy`. In PyWavelets 1.8, `get_level` accepts only `order='natural'` and
> `order='freq'`; **best-basis selection is not in the library**. This solution therefore uses `walk()` to
> extract the whole tree and implements the standard greedy expansion itself: repeatedly split the
> highest-energy leaf in two until the number of leaves equals $2^J$.

### Measured results (a): the three partitions

The total energy is the same under every partition (Parseval): **187.9971**.

| Node | Full packet (%) | Best tree (%) | Status |
|---|---|---|---|
| `aaa` | 0.48 | 0.48 | Kept by both |
| `aad` | 21.16 | 21.16 | Kept by both |
| `ada` | 21.61 | — | **Dropped by the best tree** |
| `adaa` | — | 8.65 | **Added by the best tree** |
| `adad` | — | 12.97 | **Added by the best tree** |
| `add` | 19.14 | 19.14 | Kept by both |
| `da` | — | 3.89 | **Added by the best tree (a coarser node)** |
| `daa` | **0.01** | — | **Dropped by the best tree** |
| `dad` | **3.88** | — | **Dropped by the best tree** |
| `dda` | 17.34 | 17.34 | Kept by both |
| `ddd` | 16.37 | 16.37 | Kept by both |

The plain DWT, for comparison:

| Coefficients | Energy (%) |
|---|---|
| `cA3` | 0.48 |
| `cD3` | 21.16 |
| `cD2` | 40.75 |
| `cD1` | 37.61 |

The best tree makes only **one** trade, and it is very clear:

$$
\underbrace{\texttt{daa}\;(0.01) + \texttt{dad}\;(3.88)}_{\text{the two lowest-energy nodes, 3.89 \% in total}}
\;\longrightarrow\;
\underbrace{\texttt{da}\;(3.89)}_{\text{merged into one coarser node, freeing two slots}}
$$

$$
\texttt{ada}\;(21.61) \;\longrightarrow\; \texttt{adaa}\;(8.65) + \texttt{adad}\;(12.97)
$$

**Two low-energy nodes are discarded (3.89 % in total) to pay for the two halves of one high-energy node (21.61 %).** That is the whole mechanism of the best tree: the number of slots is fixed, so the energy has to be spent where the energy is, and one big node that has not been separated is worth more than two small ones that have. The large nodes `add` / `ada` / `dda` / `ddd` in panel 2(a) of the article need no change at all — they were already separated.

### Measured results (b): best-achievable leakage for six wavelets

Case A (90 / 150 Hz, the control) and case C (140 / 230 Hz):

| Wavelet | A best band | A DWT leakage | A packet leakage | A improvement | C best band | C DWT leakage | C packet leakage | C improvement |
|---|---|---|---|---|---|---|---|---|
| `db2` | `cD3` | 33.29 % | 33.29 % | **1.00×** | `cD2` | 101.64 % | 1.380 % | **73.6×** |
| `db3` | `cD3` | 26.14 % | 26.14 % | **1.00×** | `cD2` | 96.04 % | 0.247 % | **389×** |
| `db4` | `cD3` | 21.31 % | 21.31 % | **1.00×** | `cD2` | 93.19 % | 0.022 % | **4163×** |
| `sym2` | `cD3` | 33.29 % | 33.29 % | **1.00×** | `cD2` | 101.64 % | 1.380 % | **73.6×** |
| `sym4` | `cD3` | 21.31 % | 21.31 % | **1.00×** | `cD2` | 93.19 % | 0.089 % | **1047×** |
| `coif3` | `cD3` | 13.93 % | 13.93 % | **1.00×** | `cD2` | 90.35 % | **0.008 %** | **11418×** |

**All three of the exercise's predictions hold**, and in exactly the stated order: `db2` / `sym2` (vanishing moment 2) leak 1.38 %, `db4` and above (vanishing moment 4) drop to 0.022–0.089 %, and `coif3` (wavelet vanishing moment 6) is smallest at 0.008 %. The improvement factor in case A is **exactly 1.000× for all six wavelets**, while case C spans **73.6× to 11418×**.

| Wavelet | Wavelet vanishing moment | A leakage | C leakage | C improvement | Control A |
|---|---|---|---|---|---|
| `db2` / `sym2` | 2 | 33.29 % | 1.380 % | 73.6× | 1.00× |
| `db3` | 3 | 26.14 % | 0.247 % | 389× | 1.00× |
| `db4` / `sym4` | 4 | 21.31 % | 0.022 / 0.089 % | 4163× / 1047× | 1.00× |
| `coif3` | 6 | **13.93 %** | **0.008 %** | **11418×** | 1.00× |

### Why the number of vanishing moments sets the leakage

Vanishing moments are defined by $\int t^k \psi(t)\,\mathrm{d}t = 0$ ($k = 0, 1, \dots, N-1$). The direct consequence is that the **analysis filter $h[n]$ has length $2N$ and $N$ vanishing moments**, so its frequency response $|H(e^{j\omega})|$ has its first $N-1$ derivatives equal to zero near $\omega = 0$, which pins down the shape of the low-frequency end of the response exactly:

$$
|H(e^{j\omega})| \approx 1 - c\,\left(\frac{\omega}{2\pi}\right)^{2N}, \qquad \omega \to 0
$$

**The order at which the decay starts is $2N$.** The larger $N$ is, the steeper the transition band and the faster the stopband decay, so the response further away from the cutoff is smaller and the leakage is smaller. It also fixes the shape of what is left: because the decay starts at order $2N$, what survives in the stopband is suppressed by roughly $(\omega/2\pi)^{2N}$, which is why halving the vanishing moment costs far more than doubling it gains. That explains two things:

1. **Why `db2` and `sym2` give exactly the same numbers.** They share the vanishing moment (2) and the filter length (4), so the response shape inside the same band is identical and the same node is selected. The Symlet's improvement is in the **phase** (greater symmetry), not in the magnitude.
2. **Why `db4` and `sym4` agree in the A column but differ in the C column.** The two frequencies of case A (90 / 150 Hz) fall inside the same `cD3`, so what is being compared is the **flatness** of that filter in-band, where `db4` and `sym4` agree (21.31 %). The two frequencies of case C straddle the cut between `add` and `ada`, so what is being compared is the **node's rejection on the far side of that cut** — and only that separates 0.022 % from 0.089 %.

### Pitfalls: why Haar (`db1`) is not in the list

Adding `db1` produces a false conclusion:

| Wavelet | C best band | C DWT leakage | C packet leakage | Improvement |
|---|---|---|---|---|
| `db1` | `cD3` | 0.16 % | 0.16 % | **1.00×** |

`db1` makes case C look as though there is "no improvement at all", which contradicts the intuition that wavelet packets are always better. The reason is that the **50 % retention threshold fails completely for `db1`**: in the four DWT bands of case C, the one that retains most of the target frequency holds only 49 % (`cD2`) and 32 % (`cD3`), so nothing reaches the threshold. The program therefore falls back on a "take the minimum ratio across all bands" search, and that fallback picks `cD3` — a band that retains only 32 % of the target yet happens to push 230 Hz down to 0.16 %. **That is not separation, that is deleting both frequencies.**

That is the most useful lesson in this exercise: **any metric of "best-achievable leakage" must carry a retention criterion for the target frequency, otherwise it rewards deleting the target too.** The exercise's list happens to avoid `db1`, but this trap is extremely common in real research.

### Why the literature recommends a different wavelet per band, and what it costs

The wavelet-packets-of-wavelets approach computes the best tree once per candidate wavelet and then picks the candidate with the lowest total cost out of $M$ of them. The reason is given directly by the table above: **in the 60–130 Hz band, `db2` and `coif3` are almost equally selective (both pick `cD3`) yet their leakage differs, from 33.29 % down to 13.93 %; in the 190–245 Hz band the difference between the two is two orders of magnitude.** In other words, whether a wavelet is "good" is **relative to a band**, and no wavelet is best in every band.

The computational cost has three layers:

1. **Time**: every candidate wavelet requires a complete decomposition to be re-run. $M$ candidates means $M$ times the work.
2. **Memory**: the leaf energies of all $M$ trees have to be held at once. At depth $J$, a single tree has $2^J$ leaves.
3. **Overfitting**: the best tree's **slot count** ($2^J$) and its **cost function** (energy or entropy) are both chosen from the input data. In a parameter-estimation setting that amounts to using the data twice, and the estimate becomes optimistically biased. The standard mitigation is nested cross-validation: the outer loop picks the wavelet, the inner loop picks the tree, and **the outer loop's score must be computed on data the inner loop never saw**.

On top of that, the output dimension of the best tree grows exponentially with depth ($2^J$ leaves), and the depth $J$ is itself bounded by the record length and the noise level — the trade-off discussed in the article body. In practice this is what stops the greedy expansion early: every extra level halves the coefficients available per node and doubles the number of nodes that have to be scored, so the cost of the search grows faster than the quality it buys.

---

## 小結

| 量 | 關係 | 實測 |
|---|---|---|
| 單一正弦的硬／軟差異 | $\lambda > \max\|cD1\|$ 時精確為 0 | $\lambda = 1.1343$ / 1.2099 vs 0.6149 → **0.0000000000** |
| 「開始有存活」的臨界點 | $\lambda(\sigma)$ 與固定地板 0.5038 相比 | 夾在 **0.11 與 0.12** 之間 |
| $\lambda/\sigma$（$n=2048$） | $\sqrt{2\ln n}$ | 4.033（$\sigma=0.30$）→ **6.853**（$\sigma=0.05$），並非常數 |
| MSE 最小的 $\lambda/\sigma$（hard） | — | **3.131**（非「小於 1」） |
| MSE 最小的 $\lambda/\sigma$（soft） | — | **1.707**（非「小於 1」） |
| 通用閾值的超出量 | $\sqrt{2\ln N} - \lambda_{\text{opt}}/\sigma$ | 0.95 $\sigma$（hard）／2.37 $\sigma$（soft） |
| 偏差功率排序翻轉點 | 軟／硬比穿越 1.0 | **0.609 與 2.450** |
| 殘餘噪聲排序 | 軟／硬比穿越 1.0 | **從不穿越**（軟永遠較小） |
| 最佳樹丟棄的節點 | 能量最低者 | `daa` 0.01 % + `dad` 3.88 % → `da` 3.89 % |
| 最佳樹新增的節點 | 能量最高者的兩半 | `ada` 21.61 % → `adaa` 8.65 % + `adad` 12.97 % |
| 案例 C 洩漏 vs 消失矩 | 響應衰減起始階數 $2N$ | 1.380 %（$N{=}2$）→ 0.022 %（$N{=}4$）→ **0.008 %**（$N{=}6$） |
| 案例 A 改善倍數 | 對照檢查 | **1.000× 對全部六個小波** |

## Takeaways

| Quantity | Relation | Measured |
|---|---|---|
| Hard vs soft on a single sine | exactly 0 when $\lambda > \max\|cD1\|$ | $\lambda = 1.1343$ / 1.2099 vs 0.6149 → **0.0000000000** |
| Threshold at which something starts to survive | $\lambda(\sigma)$ against the fixed floor 0.5038 | falls **between 0.11 and 0.12** |
| $\lambda/\sigma$ ($n=2048$) | $\sqrt{2\ln n}$ | 4.033 ($\sigma=0.30$) → **6.853** ($\sigma=0.05$), not a constant |
| $\lambda/\sigma$ minimising MSE (hard) | — | **3.131** (not "much less than 1") |
| $\lambda/\sigma$ minimising MSE (soft) | — | **1.707** (not "much less than 1") |
| Overshoot of the universal threshold | $\sqrt{2\ln N} - \lambda_{\text{opt}}/\sigma$ | 0.95 $\sigma$ (hard) / 2.37 $\sigma$ (soft) |
| Where the bias-power ranking flips | soft/hard ratio crosses 1.0 | **0.609 and 2.450** |
| Residual-noise ranking | soft/hard ratio crosses 1.0 | **never crosses** (soft is always lower) |
| Node dropped by the best tree | lowest energy | `daa` 0.01 % + `dad` 3.88 % → `da` 3.89 % |
| Nodes added by the best tree | the two halves of the highest energy | `ada` 21.61 % → `adaa` 8.65 % + `adad` 12.97 % |
| Case C leakage vs vanishing moments | response decay starts at order $2N$ | 1.380 % ($N{=}2$) → 0.022 % ($N{=}4$) → **0.008 %** ($N{=}6$) |
| Case A improvement factor | control check | **1.000× for all six wavelets** |

## Two errors to report

1. **Exercise 2's prediction that "the MSE-minimising $\lambda/\sigma$ should be well below 1" does not hold.** Measured 3.131 (hard) and 1.707
   (soft). The universal threshold is indeed conservative, but only by 0.95–2.37 $\sigma$.
2. **Exercise 3's API call `pywt.WaveletPacket.get_level(3, 'greedy')` cannot be executed.** PyWavelets 1.8's
   `get_level` only accepts `'natural'` and `'freq'`; best-basis selection must be implemented by hand.

## Next

- Back to [article 05](../curriculum/02_advanced/05-wavelets.md)
- Continue to [article 06 solutions](06_solutions.md)
