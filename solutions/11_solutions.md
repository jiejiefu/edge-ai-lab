---
title_en: "Parametric Spectral Estimation: AR, MA, and ARMA Models: Exercise Solutions (Part 11)"
title: "參數化譜估計：練習解答（系列第十一篇）"
author: "Signal Processing Team"
date: "2026-05-18"
layout: article
tags:
  - signal-processing
  - exercises
  - spectral-estimation
  - ar-model
  - order-selection
  - numerical-breakdown
---

> **← [系列目錄](README.md) | [下一篇：多速率訊號處理 解答 →](12_solutions.md)**

> **← [Series index](README.md) | [Next: Part 12 solutions →](12_solutions.md)**


本篇是[第十一篇正文](../curriculum/02_advanced/11-parametric-spectral.md)三道練習的完整解答。每一道都附上可直接
執行的程式碼（`solutions/11_solutions_demo.py`），程式會印出本文件引用的每一個數字。`FS`、
`N_SHORT`、`F1`、`F2`、`F_MID`、`NOISE_SHORT` 與 `burg()` / `yule_walker()` 全部照抄正文，
因此數字與正文表格可直接對照。

Runnable code: `python3.10 solutions/11_solutions_demo.py`

> This is the full worked solution to the three exercises in
> [article 11](../curriculum/02_advanced/11-parametric-spectral.md). Every number quoted below is
> printed by the companion script.
>
> **兩處練習的預測沒有通過量測，並在下面直接更正：**
>
> | Exercise claim | Measured |
> |---|---|
> | Ex. 1: the SNR threshold "agrees exactly with the $2f_s/N$ Rayleigh criterion" | **wrong** — AR(20) resolves **8.50 Hz = 0.272 Rayleigh**, i.e. **3.68x finer** than the criterion |
> | Ex. 3: at $p=60$ "$\lvert k_m\rvert$ approaches 1 and the guard refuses" | **wrong** — $\max\lvert k_m\rvert$ **saturates at 0.888282**; nothing is refused except $p \ge N$ |
> | Ex. 3: the constant record gives a rank-1 Toeplitz matrix and $\lvert k_1\rvert = 1$ | **true for the unbiased ACF, false for the biased one the article actually uses** ($\lvert k_1\rvert = 0.984375$) |
> | Ex. 3: relaxing the guard to 1.0000001 "starts emitting a nearly singular model" | **wrong** — both estimators are still refused, by a *different* mechanism ($0/0$ and a zero denominator) |
>
> Ex. 2's prediction (BIC's minimiser moves with $N$, AIC's does not) is **confirmed exactly**.

---

## 練習 1：掃描 SNR，找出 AR 解析度的臨界點

### 做法

照練習指定的六個噪聲水準跑 Burg AR(20)，用**正文自己的谷底深度定義**（相對較低峰值、量在 105 Hz）
量測解析度，然後以 0.002 為步長細掃 $\sigma$ 找臨界點。噪聲向量**只抽一次**再縮放，
所以掃描分離的是 SNR 而不是換了一次亂數。

練習還斷言這個門檻「與第二篇的雷利判準給出的 $2f_s/N$ 完全一致」。這是一個關於**頻率**的
斷言，所以必須用頻率來檢驗：固定正文自己的 SNR（$\sigma = 0.15$），掃描兩個純音的**間隔**，
找出 AR 能分辨的最小間隔。

### 量測結果

| $\sigma$ | SNR (dB) | 峰 1 (Hz) | 峰 2 (Hz) | 分離 (Hz) | 谷底深度 |
|---|---|---|---|---|---|
| 0.50 | 6.02 | 104.396 | 105.617 | 1.221 | **+0.86 dB** |
| 0.30 | 10.46 | 104.396 | 107.082 | 2.686 | **+1.17 dB** |
| 0.20 | 13.98 | 97.070 | 108.913 | 11.844 | −4.68 dB |
| **0.15** | **16.48** | **97.558** | **109.646** | **12.088** | **−14.89 dB** |
| 0.10 | 20.00 | 98.413 | 110.501 | 12.088 | −29.51 dB |
| 0.05 | 26.02 | 99.267 | 111.355 | 12.088 | −46.17 dB |

$\sigma = 0.15$ 那一列重現了正文表格的 **−14.89 dB**，所以這條量測線與正文同一條。

臨界點：

| 量 | 值 |
|---|---|
| 谷底穿越 0 dB 的 $\sigma$ | **0.2306** |
| 對應 SNR | **12.74 dB** |
| 峰間隔「分裂」的 $\sigma$ | 0.2390（由 11.111 Hz 跳到 3.785 Hz） |
| 兩個門檻的差距 | **0.31 dB** |

**臨界點是「開關」而不是「漸變」**：$\sigma \ge 0.235$ 時兩個峰相距 3.785 Hz（等於一個 blob），
$\sigma \le 0.230$ 時立刻變成 11.111 Hz。一個 0.005 的噪聲變化就決定一切，這正是練習說的
「迅速加深」。

### 於是 $2f_s/N$ 那一條錯在哪裡

固定 $\sigma = 0.15$、$N = 64$，掃描兩純音的間隔（此時改用「兩峰之間的最低點相對較低峰」
這個在合併時仍有定義的量測）：

| $p$ | 臨界間隔 (Hz) | 佔 $f_s/N$ = 15.6250 Hz | 佔 $2f_s/N$ = 31.2500 Hz | $N/p$ |
|---|---|---|---|---|
| 12 | 15.25 | 0.976 bin | 0.488 | 5.3 |
| 16 | 9.50 | 0.608 | 0.304 | 4.0 |
| **20** | **8.50** | **0.544** | **0.272** | **3.2** |
| 24 | 7.00 | 0.448 | 0.224 | 2.7 |
| 28 | 7.00 | 0.448 | 0.224 | 2.3 |
| 32 | 6.75 | 0.432 | 0.216 | 2.0 |

AR(20) 在同一筆記錄上分得開 **8.50 Hz** 的一對純音，而雷利判準給的是 **31.25 Hz**。
**兩者相差 3.68 倍，方向是 AR 更好。** 所以「與 $2f_s/N$ 完全一致」不成立。

### 為什麼 AR 能比雷利判準好

雷利判準講的是**加窗傅立葉變換**的性質：長度 $N$ 的記錄加窗之後，主瓣零點到零點寬 2 個 bin，
所以兩個成分的間隔要超過 $2f_s/N$ 才分得開。那是一個**常數**——它由 $N$ 與窗形決定，
與你有什麼演算法無關。

AR 譜不是加窗傅立葉變換。它是

$$
S_{xx}(f) = \frac{\sigma^2}{\left|1 + \sum_{k=1}^{p} a_k e^{-j2\pi f k/f_s}\right|^2}
$$

一條連續曲線，形狀由 $p$ 個極點決定，而極點是**從資料估出來的**。兩個極點要分得開，
條件是它們的角度間隔大於極點位置的估計方差；這個方差隨 $N/p$ 下降，與窗長沒有直接關係。
上表正是這個機制的量測：$p$ 從 12 升到 32，臨界間隔從 15.25 Hz 掉到 6.75 Hz，
**每個參數的樣本數從 5.3 掉到 2.0**——解析度在改善，但改善在 $p \approx 32$ 附近飽和，
因為此時每個參數只剩 2.0 個樣本，方差開始吃掉偏差的收益。

**與雷利判準真正一致的是「隨記錄長度縮放」而不是常數**；常數上 AR 遠優於 $2f_s/N$。
練習的最後半句（「解析度上限仍然由記錄長度決定」）對 $N$ 的方向是對的，但把
$2f_s/N$ 這個**特定常數**說成是上限就不對了。

### 陷阱

- **峰位置在 $\sigma \le 0.24$ 之後就不再等於真值。** $\sigma = 0.15$ 時量到 97.558 /
  109.646 Hz，真值是 100 / 110 Hz。**分辨得開不等於估得準**：分辨度是形狀的問題，
  頻率精度是相位的問題，兩者的誤差來源不同。
- **噪聲越小，Burg 的峰反而越往外偏**（0.20 時 97.070 / 108.913，0.05 時
  99.267 / 111.355 Hz）。這是 Burg 只有一致性而沒有無偏性的直接後果：$N$ 固定時，
  噪聲越小，自相關估計的方差越小，但偏差項不變，因此偏差佔比上升。
- **臨界點附近的數字不穩。** 0.2306 是在 0.002 的格點上線性內插得來的；換一個
  噪聲實現就會移動。不要把它當成一個有意義的常數去引用，要引用的是「12.7 dB 附近」
  這個量級。

![練習 1：三個面板。(a) AR(20) 的谷底深度對噪聲水準（對數軸），0 dB 線與臨界點 $\sigma = 0.2306$ 標出，六個練習指定的噪聲值以綠圈標記；(b) 三個 SNR 下的譜形，谷底隨 SNR 加深；(c) 臨界間隔對階數 $p$ 的掃描，與 $f_s/N$、$2f_s/N$ 兩條參考線並排。](assets/solutions/sol11_snr_threshold.png)

*Exercise 1 — three panels. (a) AR(20) valley depth against noise level on a log axis, with the 0 dB line and the threshold $\sigma = 0.2306$ marked and the six requested noise levels circled. (b) The spectral shape at three SNRs, the valley deepening as the SNR rises. (c) Critical separation against model order, beside the $f_s/N$ and $2f_s/N$ reference lines.*

### Method

Run a Burg AR(20) at the six noise levels the exercise specifies, measure the resolution with
**the article's own valley-depth definition** (relative to the lower peak, evaluated at 105 Hz),
and then sweep $\sigma$ in steps of 0.002 to find the threshold. The noise vector is **drawn
once and then scaled**, so the sweep separates SNR from changing the random draw.

The exercise also asserts that this threshold "agrees exactly with the $2f_s/N$ Rayleigh criterion
of article 02". That is a claim about **frequency**, so it has to be tested in frequency: fix the
article's own SNR ($\sigma = 0.15$) and sweep the **separation** of two pure tones to find the
smallest one AR can resolve.

### Measured results

| $\sigma$ | SNR (dB) | peak 1 (Hz) | peak 2 (Hz) | separation (Hz) | valley depth |
|---|---|---|---|---|---|
| 0.50 | 6.02 | 104.396 | 105.617 | 1.221 | **+0.86 dB** |
| 0.30 | 10.46 | 104.396 | 107.082 | 2.686 | **+1.17 dB** |
| 0.20 | 13.98 | 97.070 | 108.913 | 11.844 | −4.68 dB |
| **0.15** | **16.48** | **97.558** | **109.646** | **12.088** | **−14.89 dB** |
| 0.10 | 20.00 | 98.413 | 110.501 | 12.088 | −29.51 dB |
| 0.05 | 26.02 | 99.267 | 111.355 | 12.088 | −46.17 dB |

The $\sigma = 0.15$ row reproduces the article's table value of **−14.89 dB**, so this measurement
line is the article's own.

The threshold:

| Quantity | Value |
|---|---|
| $\sigma$ at which the valley crosses 0 dB | **0.2306** |
| corresponding SNR | **12.74 dB** |
| $\sigma$ at which the peak separation "splits" | 0.2390 (from 11.111 Hz to 3.785 Hz) |
| gap between the two thresholds | **0.31 dB** |

**The threshold is a switch rather than a gradual transition**: for $\sigma \ge 0.235$ the two
peaks sit 3.785 Hz apart (one blob), and for $\sigma \le 0.230$ they jump straight to 11.111 Hz.
A change of 0.005 in the noise decides everything, which is exactly the "rapid deepening" the
exercise describes.

### So where the $2f_s/N$ line goes wrong

Holding $\sigma = 0.15$ and $N = 64$, sweep the separation of the two tones (using "the minimum
between the two peaks relative to the lower peak", a measurement that still exists when they merge):

| $p$ | critical separation (Hz) | fraction of $f_s/N$ = 15.6250 Hz | fraction of $2f_s/N$ = 31.2500 Hz | $N/p$ |
|---|---|---|---|---|
| 12 | 15.25 | 0.976 bin | 0.488 | 5.3 |
| 16 | 9.50 | 0.608 | 0.304 | 4.0 |
| **20** | **8.50** | **0.544** | **0.272** | **3.2** |
| 24 | 7.00 | 0.448 | 0.224 | 2.7 |
| 28 | 7.00 | 0.448 | 0.224 | 2.3 |
| 32 | 6.75 | 0.432 | 0.216 | 2.0 |

AR(20) separates a pair of tones **8.50 Hz** apart on this very record, while the Rayleigh
criterion gives **31.25 Hz**. **The two differ by a factor of 3.68, with AR the better.** So
"agrees exactly with $2f_s/N$" does not hold.

### Why AR can beat the Rayleigh criterion

The Rayleigh criterion is a statement about the **windowed Fourier transform**: after a length-$N$
record is windowed, the main lobe is two bins wide from null to null, so two components have to be
separated by more than $2f_s/N$ to be distinguished. That is a **constant** — it is set by $N$ and
by the window shape alone, and it has nothing to do with which estimator you hand the record to.

The AR spectrum is not a windowed Fourier transform. It is

$$
S_{xx}(f) = \frac{\sigma^2}{\left|1 + \sum_{k=1}^{p} a_k e^{-j2\pi f k/f_s}\right|^2}
$$

— a continuous curve whose shape is set by $p$ poles, and those poles are **estimated from the
data**. For two poles to be distinguishable, the angular separation between them has to exceed
the estimation variance of the pole locations; that variance falls with $N/p$ and has no direct
connection to the window length. The table above is precisely a measurement of that mechanism: as
$p$ rises from 12 to 32 the critical separation falls from 15.25 Hz to 6.75 Hz, while the
**samples per parameter fall from 5.3 to 2.0** — the resolution improves, but the improvement
saturates around $p \approx 32$, because by then only 2.0 samples per parameter are left and the
variance starts eating the gain from lower bias.

**What really does agree with the Rayleigh criterion is the scaling with record length, not the
constant**; on the constant AR is far better than $2f_s/N$. The exercise's last clause ("the
resolution limit is still set by the record length") is right about the direction of $N$, but
wrong to call that particular **constant**, $2f_s/N$, the limit.

### Pitfalls

- **After $\sigma \le 0.24$ the peak positions no longer equal the truth.** At $\sigma = 0.15$ the
  measurement is 97.558 / 109.646 Hz against a truth of 100 / 110 Hz. **Being able to resolve
  two tones is not the same as estimating them accurately**: resolution is a question about shape,
  frequency accuracy is a question about phase, and their error sources differ.
- **The smaller the noise, the further Burg's peaks drift outward** (97.070 / 108.913 Hz at 0.20,
  99.267 / 111.355 Hz at 0.05). This is a direct consequence of Burg having consistency but no
  unbiasedness: at fixed $N$, less noise means a smaller variance in the autocorrelation estimate,
  but the bias term is unchanged, so the bias becomes a larger fraction of the total.
- **The numbers near the threshold are unstable.** 0.2306 comes from linear interpolation on a
  0.002 grid, and a different noise realisation would move it. Do not quote it as a meaningful
  constant; what to quote is the order of magnitude, "around 12.7 dB".

---

## 練習 2：用兩種準則處理同一個問題

### 做法

在 $p = 1..32$ 上算 $\mathrm{AIC}(p) = N\ln\sigma_p^2 + 2p$ 與
$\mathrm{BIC}(p) = N\ln\sigma_p^2 + p\ln N$，然後**只把 $N$ 換成 1000**、$\sigma_p^2$ 保持
$N = 64$ 時量到的值不動，重算一次。同一組 $\sigma_p^2$ 讓兩條曲線可以逐點相減。
另外印出每一步的**逐階增益**

$$
g_p = \ln\frac{\sigma_{p-1}^2}{\sigma_p^2}
$$

因為準則的增量是 $\mathrm{d}(\mathrm{AIC}) = 2 - N g_p$、$\mathrm{d}(\mathrm{BIC}) = \ln N - N g_p$，
把 $g_p$ 與兩個門檻畫在一起才知道轉折點在哪。

### 量測結果

| 假設的 $N$ | AIC 選 | BIC 選 | 該處的 held-out 誤差 | 罰款 |
|---|---|---|---|---|
| 64（真實） | **30** | **4** | 0.043145 | +3.58 dB |
| 1000（虛構） | **30** | **30** | 0.042908 | +3.53 dB |
| held-out 最小值 | 23 | — | **0.028579** | +0.00 dB |

**練習的預測完全成立：AIC 的最小值位置一步都沒動（$30 \to 30$），BIC 從 4 跳到 30。**

逐階門檻：

| 準則 | $N$ = 64 | $N$ = 1000 |
|---|---|---|
| AIC：$2/N$ | 0.03125 | 0.00200 |
| BIC：$\ln N/N$ | 0.06498 | 0.00691 |
| BIC 門檻 ÷ 同 $N$ 的 AIC 門檻 | 2.08x | 3.45x |

實測 $g_{30} = +0.07454$、$g_{31} = -0.02303$。

### 為什麼 AIC 一步都沒動

「AIC 的懲罰不含 $N$，所以它不動」是**對的方向但錯的機制**。AIC 的最小值位置是
$\mathrm{d}(\mathrm{AIC}) < 0$ 的最後一個 $p$，也就是 $g_p > 2/N$ 的最後一個 $p$。
$2/N$ 從 0.03125 掉到 0.00200 當然應該讓最小值往右移——**除非**門檻剛好落在增益譜的
一個大斷崖裡。實測正是如此：

$$
g_{30} = +0.07454 \;>\; 0.03125 > 0.00200 \;>\; g_{31} = -0.02303
$$

兩個 AIC 門檻都夾在 $g_{30}$ 與 $g_{31}$ 之間，所以兩條 AIC 曲線在同一個 $p$ 轉折。
換句話說：**AIC 沒有不動，是因為這筆記錄的增益譜恰好一步跨過兩個門檻。**
換一筆記錄它就會動——而且因為 AIC 的門檻不隨 $N$ 下降，它在**長**記錄上會系統性地過擬合：
$2/N$ 越小，能被接受的增益越少，但**更多**的參數仍被接受。

BIC 就沒有這個巧合：它的門檻是 AIC 的 2.08x（$N = 64$）與 3.45x（$N = 1000$），
$\ln 1000/1000 = 0.00691$ 低到連 $g_{26} = -0.00207$、$g_{28} = -0.00682$ 這種弱步驟都還划算，
於是準則一路跑到 $p = 30$。

### 陷阱

- **兩個準則都錯，而且方向相反、幅度幾乎一樣。** BIC 在真實 $N$ 下選 $p = 4$，
  held-out 誤差是最佳值的 **1.51 倍**；AIC 選 $p = 30$，是 **1.50 倍**。
  說「AIC 比 BIC 好」或反過來，在這筆記錄上都沒有證據。
- **只有 held-out 最小值是量測，其餘兩個是罰款。** $p = 23$ 的 0.028579 是唯一一個
  由**獨立產生的第二筆記錄**算出來的數字。這正是正文說的：所有準則只看樣本內資料。
- **這個「虛構 $N = 1000$」的實驗本身還藏了一個未說明的假設**：它把 $\sigma_p^2$ 當成
  不變。若真的換成一筆 1000 樣本的記錄，$\sigma_p^2$ 會因為多出來的樣本而下降，
  準則的形狀會完全不同。所以這個實驗量到的是**「準則對 $N$ 的敏感度」**，不是
  **「長記錄上會選到什麼」**。練習只要求前者，這裡把兩者分開說清楚。
- 樣本內誤差從 $p=1$ 的 0.340342 單調降到 $p=32$ 的 0.010609——再次確認它永遠無法
  選擇階數。

![練習 2：三個面板。(a) 四條準則曲線（各自歸一化到最小值），AIC 兩條重疊在 $p = 30$、BIC 的最小值從 4 移到 30；(b) 逐階增益 $g_p$ 與四條門檻線，$g_{30} = +0.0745$、$g_{31} = -0.0230$ 夾住兩條 AIC 門檻；(c) 樣本內與 held-out 誤差，三個被標記的階數各差多少。](assets/solutions/sol11_penalty.png)

*Exercise 2 — three panels. (a) Four criteria normalised to their own minima: the two AIC curves coincide at $p = 30$ while BIC's minimum moves from 4 to 30. (b) The per-step gain $g_p$ against the four thresholds, with $g_{30} = +0.0745$ and $g_{31} = -0.0230$ bracketing both AIC thresholds. (c) In-sample and held-out error with the three selected orders marked.*

### Method

Compute $\mathrm{AIC}(p) = N\ln\sigma_p^2 + 2p$ and $\mathrm{BIC}(p) = N\ln\sigma_p^2 + p\ln N$
over $p = 1..32$, then **change only $N$ to 1000** and keep the $\sigma_p^2$ values measured at
$N = 64$ fixed, and recompute. Holding the same $\sigma_p^2$ lets the two curves be subtracted
point by point. Also print the **per-step gain** at each step,

$$
g_p = \ln\frac{\sigma_{p-1}^2}{\sigma_p^2}
$$

because the increment of the criteria is $\mathrm{d}(\mathrm{AIC}) = 2 - N g_p$ and
$\mathrm{d}(\mathrm{BIC}) = \ln N - N g_p$, and only plotting $g_p$ against both thresholds shows
where the turning point is.

### Measured results

| Assumed $N$ | AIC picks | BIC picks | held-out error there | penalty |
|---|---|---|---|---|
| 64 (true) | **30** | **4** | 0.043145 | +3.58 dB |
| 1000 (fictional) | **30** | **30** | 0.042908 | +3.53 dB |
| held-out minimum | 23 | — | **0.028579** | +0.00 dB |

**The exercise's prediction holds completely: AIC's minimiser does not move at all ($30 \to 30$),
while BIC jumps from 4 to 30.**

The per-step thresholds:

| Criterion | $N$ = 64 | $N$ = 1000 |
|---|---|---|
| AIC: $2/N$ | 0.03125 | 0.00200 |
| BIC: $\ln N/N$ | 0.06498 | 0.00691 |
| BIC threshold ÷ AIC threshold at the same $N$ | 2.08x | 3.45x |

Measured $g_{30} = +0.07454$ and $g_{31} = -0.02303$.

### Why AIC does not move at all

"AIC's penalty contains no $N$, so it does not move" is **the right direction but the wrong
mechanism**. AIC's minimiser is the last $p$ at which $\mathrm{d}(\mathrm{AIC}) < 0$, that is the
last $p$ with $g_p > 2/N$. $2/N$ falling from 0.03125 to 0.00200 ought to push the minimiser to
the right — **unless** the threshold happens to land inside a large cliff in the gain spectrum.
Measured, that is exactly the case:

$$
g_{30} = +0.07454 \;>\; 0.03125 > 0.00200 \;>\; g_{31} = -0.02303
$$

Both AIC thresholds sit between $g_{30}$ and $g_{31}$, so both AIC curves turn at the same $p$. In
other words: **AIC does not stay put because this record's gain spectrum happens to step across
both thresholds at once.** On another record it would move — and because AIC's threshold does not
fall with $N$, it overfits systematically on **long** records: the smaller $2/N$ is, the fewer
gains qualify, while **more** parameters are still accepted.

BIC has no such coincidence: its threshold is 2.08x AIC's at $N = 64$ and 3.45x at $N = 1000$, and
$\ln 1000/1000 = 0.00691$ is so low that even weak steps like $g_{26} = -0.00207$ and
$g_{28} = -0.00682$ remain worthwhile, so the criterion runs all the way to $p = 30$.

### Pitfalls

- **Both criteria are wrong, in opposite directions and by almost the same amount.** BIC picks
  $p = 4$ at the true $N$, with a held-out error **1.51 times** the best; AIC picks $p = 30$, at
  **1.50 times**. On this record there is no evidence for saying "AIC is better than BIC" or the
  other way round.
- **Only the held-out minimum is a measurement; the other two are penalties.** The 0.028579 at
  $p = 23$ is the only number here computed from an **independently generated second record**.
  That is exactly what the article says: every criterion looks only at in-sample data.
- **This "fictional $N = 1000$" experiment hides an unstated assumption**: it treats $\sigma_p^2$
  as invariant. With a genuine 1000-sample record, $\sigma_p^2$ would fall because of the extra
  samples and the shape of the criteria would be completely different. So what this experiment
  measures is **"the sensitivity of the criteria to $N$"**, not **"what would be chosen on a long
  record"**. The exercise asks only for the former, and the two are separated here on purpose.
- The in-sample error falls monotonically from 0.340342 at $p=1$ to 0.010609 at $p=32$ — once
  again confirming that it can never select an order.

---

## 練習 3：親手製造一次 Levinson 崩潰並驗證守衛

### 做法

三個實驗分開做：(a) 在 $N = 64$ 上求 $p = 32..64$；(b) 換成常數記錄，並且**兩種自相關
估計式都跑**；(c) 把守衛門檻從 $|k| \ge 1.0$ 放寬到 1.0000001。(b) 之所以要兩種估計式，
是因為練習的論證只在其中一種下成立——而正文用的恰恰是另一種。

### (a) 高階不會讓 Burg 崩潰

| $p$ | Burg | $\max\lvert k_m\rvert$ | 出現在 $m$ | Yule-Walker | $\max\lvert k_m\rvert$ |
|---|---|---|---|---|---|
| 32 | accepted | 0.888281828 | 2 | accepted | 0.852152959 |
| 48 | accepted | 0.888281828 | 2 | accepted | 0.852152959 |
| 56 | accepted | 0.888281828 | 2 | accepted | 0.852152959 |
| **60** | **accepted** | **0.888281828** | 2 | accepted | 0.852152959 |
| 62 | accepted | 0.888281828 | 2 | accepted | 0.852152959 |
| 63 | accepted | 0.888281828 | 2 | accepted | 0.852152959 |
| 64 | **REFUSED** | — | — | **REFUSED** | — |

$\lvert k_m\rvert$ 在 $m = 2$ 就達到天花板 **0.888282**，之後 $p$ 再大也不動。
所以練習的預期「$\lvert k_m\rvert$ 如何逼近 1」在這筆記錄上**沒有發生**；
唯一被拒絕的是 $p = 64 = N$，而那是 $p \ge N$ 的守衛，不是 $\lvert k\rvert$ 的守衛。

原因是 Burg 的 $k_m$ 由算術–幾何平均不等式夾住：

$$
k_m = \frac{2\sum f[n]b[n-m]}{\sum\left(f[n]^2 + b[n-m]^2\right)},
\qquad
\lvert k_m\rvert \le 1
$$

等號只在 $f[n] = \pm b[n-m]$ **逐點成立**時取到。帶噪聲的記錄永遠安排不出這種情形。

### (b) 常數記錄：秩 1 的論證只對無偏自相關成立

$x[n] \equiv 1$，$N = 64$：

| 自相關估計式 | $r[0..3]$ | $k_1$ | 前導 6x6 Toeplitz 塊最小特徵值 | 結果 |
|---|---|---|---|---|
| **偏差** $\frac{1}{N}\sum$（正文的 `yule_walker`） | 1, 0.984375, 0.96875, 0.953125 | **−0.984375** | **0.008373** | **accepted**（$a_1 = -0.990826$，最大極點半徑 0.976376453） |
| 無偏 $\frac{1}{N-k}\sum$（練習的論證） | 1, 1, 1, 1 | **−1.000000** | −4.99e−16 | **REFUSED at m = 1** |

Burg 則在 $m = 1$ 就以 $k_1 = +1$ **精確**被拒絕。

練習說「此時 $r[0] = c^2$ 但 $r[k] = c^2$ 對所有 $k$ 成立，Toeplitz 矩陣秩為 1」。
這句對**無偏**估計式成立（$r[k] = c^2$ 精確），對**偏差**估計式不成立：

$$
r_{\text{biased}}[k] = \frac{1}{N}\sum_{n=0}^{N-1-k} x[n]x[n+k] = c^2\frac{N-k}{N}
$$

所以 $r[1] = 0.984375\,c^2$，矩陣不是奇異的，$\lvert k_1\rvert = 0.984375$ 遠離 1，
估計被接受並給出一個最大極點半徑 0.976376 的穩定模型。**而那個模型是對的**——常數訊號的
AR 模型本來就該有極點在 $z = 1$，0.976376 是有限記錄的估計。

這不是把偏差估計式當成「粗劣版」。正文自己說過原因：除以 $N$ 而不是 $N-k$ 讓 Toeplitz
矩陣保持半正定，那正是讓 Levinson 遞迴數值安全的東西。**偏差估計式不是無偏估計式的馬虎版本，
它是穩定化後的版本。** 練習的論證用無偏估計式（正確地）得到秩 1 與 $|k_1| = 1$，
但那正是正文**不用**的那一個。

### (c) 放寬門檻不會輸出奇異模型——但別處有一個真的漏洞

| 守衛 | Yule-Walker（無偏 ACF） | Burg |
|---|---|---|
| $\lvert k\rvert \ge 1.0$ | 拒絕，$k_1 = -1$ | 拒絕於 $m = 1$ |
| $\lvert k\rvert \ge 1.0000001$ | 仍拒絕，最後一個 $k$ 是 **nan** | 仍拒絕於 $m = 1$ |

放寬之後估計**沒有**被輸出。Yule-Walker 在第 2 步撞上 $E_1 = E_0(1-k_1^2) = 0$，
於是 $0/0 = \text{nan}$，被 `isfinite` 守衛擋下；Burg 的兩個誤差陣列在 $k = 1$ 之後
**精確變成零**，分母為零，擋下。兩條路都拒絕。

**真正的漏洞不需要放寬守衛。** 掃描 $x[n] = 1 + \delta\,\xi[n]$：

| $\delta$ | Burg $\max\lvert k_m\rvert$ | Burg 最大極點半徑 | 判定 | Yule-Walker 最大極點半徑 |
|---|---|---|---|---|
| 1e−03 | 0.99999911221662485 | 0.99999999074963997 | 圓內 | 0.976400446 |
| 1e−05 | 0.99999999989445731 | 0.99999999999946898 | 圓內 | 0.976375908 |
| 1e−06 | 0.99999999999893263 | 0.99999999999999689 | 圓內 | 0.976376473 |
| **1e−08** | 0.99999999999999978 | **1.00000000000000444** | **圓外** | 0.976376453 |
| 1e−09 | 0.99999999999999978 | 0.99999999999999933 | 圓內 | 0.976376453 |
| **1e−10** | 0.99999999999999978 | **1.00000000000000089** | **圓外** | 0.976376453 |
| **1e−11** | 0.99999999999999978 | **1.00000000000000022** | **圓外** | 0.976376453 |

11 個水準中有 **3 個**在 $\lvert k\rvert \ge 1.0$ 的**嚴格**守衛下被接受，卻給出極點半徑
**越過單位圓**的模型，最嚴重越過 $4.44\times10^{-15}$。而且注意是哪幾個：$10^{-9}$ 落在
圓內，$10^{-10}$ 與 $10^{-11}$ 落在圓外。**越過與否由捨入決定，不由資料決定。**

### 為什麼 $\lvert k\rvert < 1$ 不夠

守衛檢查的是**反射係數**，不穩定性住在**極點半徑**裡。兩者之間有一個幾何關係：
反射係數描述的是格型（lattice）實現，而極點是 $A(z)$ 的根。AM-GM 給出
$\lvert k_m\rvert \le 1$，這在**實數運算**裡保證極點在圓內；在浮點運算裡
$\lvert k_m\rvert$ 可以是 $1 - 10^{-16}$，通過守衛，而對應的極點算出來是
$1 + 4\times10^{-15}$。**兩者之差正好一個 ulp 寬。**

所以 Burg 的「穩定性由建構保證」在實數算術裡成立，在浮點運算裡靠運氣。
而 Yule-Walker 在同一批記錄上的最大極點半徑從未超過 **0.982687**——它需要偏差自相關，
而偏差自相關正是把奇異性推離單位圓的那個修正。

**實務結論**：$\lvert k_m\rvert < 1$ 是必要條件，不是充分條件。真正要檢查的是極點半徑。
如果一定要一個廉價的代理量，$\max_m \lvert k_m\rvert$ 距離 1 的餘量必須遠大於
$10^{-16}$ 才值得信任。

### 陷阱

- **$p = 60$ 不會崩潰這件事本身是重要的**，因為它是「守衛從來沒有被真正測試過」的證據：
  在這筆記錄上，$\lvert k\rvert$ 守衛從頭到尾沒有機會觸發，唯一拒絕輸出的是 $p \ge N$。
  要測試一個守衛，你得找它真正會響的地方——本題給的兩個地方都不響。
- **Burg 的 $\lvert k_m\rvert$ 上限與 $p$ 無關**（$p = 32$ 到 $63$ 都是 0.888282）。
  所以「高階讓 $\lvert k_m\rvert$ 逼近 1」這個直覺在 Burg 上根本不成立。
- **兩個守衛（$\lvert k\rvert$ 與 $p \ge N$）的責任不同。** $p = 64$ 的拒絕與數值奇異無關，
  純粹是「$p$ 超過了可用的落後數」。把兩者混為一談會以為高階一定會被擋。
- **一個 nan 也不是診斷資訊。** 放寬門檻之後得到的 `nan` 只說明遞迴在 $E = 0$ 處做了
  除法；它不說明原來的模型是不是可用。把它印出來當成「模型」的讀者會得到一個假的
  結論。

![練習 3：三個面板。(a) Burg 與 Yule-Walker 的 $\lvert k_m\rvert$ 對遞迴階段，守衛線在 1.0 而實測天花板是 0.888282；(b) 常數記錄在偏差與無偏自相關下的 $r[k]$，無偏版對所有 $k$ 都是 $c^2$；(c) 近乎常數記錄下 Burg 與 Yule-Walker 的最大極點半徑，紅點表示越過單位圓而守衛仍然接受。](assets/solutions/sol11_breakdown.png)

*Exercise 3 — three panels. (a) Burg's and Yule-Walker's $\lvert k_m\rvert$ against recursion stage, with the guard line at 1.0 and the measured ceiling at 0.888282. (b) The constant record's $r[k]$ under the biased and unbiased estimators; the unbiased one is $c^2$ at every lag. (c) The outermost pole radius on nearly constant records, red marking the cases that cross the unit circle while the guard accepts them.*

### Method

Three experiments, kept separate: (a) solve $p = 32..64$ at $N = 64$; (b) switch to a constant
record and run **both** autocorrelation estimators; (c) relax the guard threshold from
$|k| \ge 1.0$ to 1.0000001. Experiment (b) needs both estimators because the exercise's argument
holds for only one of them — and the article uses precisely the other one, which is what makes the
difference between "REFUSED" and "accepted" there.

### (a) High orders do not break Burg

| $p$ | Burg | $\max\lvert k_m\rvert$ | at $m$ | Yule-Walker | $\max\lvert k_m\rvert$ |
|---|---|---|---|---|---|
| 32 | accepted | 0.888281828 | 2 | accepted | 0.852152959 |
| 48 | accepted | 0.888281828 | 2 | accepted | 0.852152959 |
| 56 | accepted | 0.888281828 | 2 | accepted | 0.852152959 |
| **60** | **accepted** | **0.888281828** | 2 | accepted | 0.852152959 |
| 62 | accepted | 0.888281828 | 2 | accepted | 0.852152959 |
| 63 | accepted | 0.888281828 | 2 | accepted | 0.852152959 |
| 64 | **REFUSED** | — | — | **REFUSED** | — |

$\lvert k_m\rvert$ reaches its ceiling of **0.888282** already at $m = 2$ and does not move again
as $p$ grows. So the exercise's expectation that "$\lvert k_m\rvert$ approaches 1" simply does not
happen on this record; the only thing refused is $p = 64 = N$, and that is the $p \ge N$ guard,
not the $\lvert k\rvert$ guard.

The reason is that Burg's $k_m$ is bracketed by the arithmetic–geometric mean inequality:

$$
k_m = \frac{2\sum f[n]b[n-m]}{\sum\left(f[n]^2 + b[n-m]^2\right)},
\qquad
\lvert k_m\rvert \le 1
$$

with equality only when $f[n] = \pm b[n-m]$ holds **pointwise**. A noisy record can never be
arranged that way.

### (b) The constant record: the rank-1 argument holds only for the unbiased ACF

$x[n] \equiv 1$, $N = 64$:

| ACF estimator | $r[0..3]$ | $k_1$ | smallest eigenvalue of the leading 6x6 Toeplitz block | result |
|---|---|---|---|---|
| **biased** $\frac{1}{N}\sum$ (the article's `yule_walker`) | 1, 0.984375, 0.96875, 0.953125 | **−0.984375** | **0.008373** | **accepted** ($a_1 = -0.990826$, largest pole radius 0.976376453) |
| unbiased $\frac{1}{N-k}\sum$ (the exercise's argument) | 1, 1, 1, 1 | **−1.000000** | −4.99e−16 | **REFUSED at m = 1** |

Burg, meanwhile, is refused **exactly** at $m = 1$ with $k_1 = +1$.

The exercise says "here $r[0] = c^2$ but $r[k] = c^2$ holds for all $k$, so the Toeplitz matrix
has rank 1". That is true for the **unbiased** estimator ($r[k] = c^2$ exactly) and false for the
**biased** one:

$$
r_{\text{biased}}[k] = \frac{1}{N}\sum_{n=0}^{N-1-k} x[n]x[n+k] = c^2\frac{N-k}{N}
$$

so $r[1] = 0.984375\,c^2$, the matrix is not singular, $\lvert k_1\rvert = 0.984375$ is far from 1,
the estimate is accepted and yields a stable model with largest pole radius 0.976376. **And that
model is right** — the AR model of a constant signal ought to have a pole at $z = 1$, and 0.976376
is the finite-record estimate of it.

This is not treating the biased estimator as a sloppy version of the unbiased one. The article
itself gives the reason: dividing by $N$ rather than by $N-k$ is what keeps the Toeplitz matrix
positive semidefinite, and that is exactly what makes the Levinson recursion numerically safe.
**The biased estimator is not a careless version of the unbiased one; it is the stabilised
version.** The exercise's argument correctly obtains rank 1 and $|k_1| = 1$ from the unbiased
estimator — which is precisely the one the article does **not** use.

### (c) Relaxing the threshold does not emit a singular model — but there is a real hole elsewhere

| Guard | Yule-Walker (unbiased ACF) | Burg |
|---|---|---|
| $\lvert k\rvert \ge 1.0$ | refused, $k_1 = -1$ | refused at $m = 1$ |
| $\lvert k\rvert \ge 1.0000001$ | still refused, last $k$ is **nan** | still refused at $m = 1$ |

After relaxing it, the estimate is **not** emitted. Yule-Walker hits $E_1 = E_0(1-k_1^2) = 0$ on
the second step, so $0/0 = \text{nan}$ and the `isfinite` guard stops it; Burg's two error arrays
become **exactly** zero after $k = 1$, the denominator is zero, and it stops there. Both routes
refuse.

**The real hole does not need a relaxed guard at all.** Sweeping $x[n] = 1 + \delta\,\xi[n]$:

| $\delta$ | Burg $\max\lvert k_m\rvert$ | Burg largest pole radius | verdict | Yule-Walker largest pole radius |
|---|---|---|---|---|
| 1e−03 | 0.99999911221662485 | 0.99999999074963997 | inside | 0.976400446 |
| 1e−05 | 0.99999999989445731 | 0.99999999999946898 | inside | 0.976375908 |
| 1e−06 | 0.99999999999893263 | 0.99999999999999689 | inside | 0.976376473 |
| **1e−08** | 0.99999999999999978 | **1.00000000000000444** | **outside** | 0.976376453 |
| 1e−09 | 0.99999999999999978 | 0.99999999999999933 | inside | 0.976376453 |
| **1e−10** | 0.99999999999999978 | **1.00000000000000089** | **outside** | 0.976376453 |
| **1e−11** | 0.99999999999999978 | **1.00000000000000022** | **outside** | 0.976376453 |

**3 of the 11 levels** are accepted under the **strict** $\lvert k\rvert \ge 1.0$ guard and still
return a model whose poles **cross the unit circle**, the worst excursion being
$4.44\times10^{-15}$. And note which ones: $10^{-9}$ lands inside, while $10^{-10}$ and $10^{-11}$
land outside. **Whether it crosses is decided by rounding, not by the data.**

### Why $\lvert k\rvert < 1$ is not enough

What the guard inspects is the **reflection coefficient**, whereas instability lives in the **pole
radius**. There is a geometric relation between the two: the reflection coefficient describes the
lattice realisation, while the poles are the roots of $A(z)$. AM-GM gives $\lvert k_m\rvert \le 1$,
which guarantees poles inside the circle **in real arithmetic**; in floating-point arithmetic
$\lvert k_m\rvert$ can be $1 - 10^{-16}$, pass the guard, and the corresponding pole comes out as
$1 + 4\times10^{-15}$. **The two differ by exactly one ulp.**

So Burg's "stability is guaranteed by construction" holds in real arithmetic and rests on luck in
floating point, where the guard can be passed by a value that is one rounding away from unity. Yule-Walker, on the same batch of records, never exceeded a largest pole radius of
**0.982687** — it needs the biased autocorrelation, and the biased autocorrelation is exactly the
correction that pushes singularity away from the unit circle.

**Practical conclusion**: $\lvert k_m\rvert < 1$ is a necessary condition, not a sufficient one.
What actually has to be checked is the pole radius. If a cheap proxy is insisted upon, the margin
of $\max_m \lvert k_m\rvert$ from 1 must be far larger than $10^{-16}$ to be worth trusting.

### Pitfalls

- **The fact that $p = 60$ does not break is itself important**, because it is evidence that "the
  guard has never actually been tested": on this record the $\lvert k\rvert$ guard never got the
  chance to fire, and the only refusal came from $p \ge N$. To test a guard you have to find where
  it really rings — and neither place the exercise offers rings.
- **Burg's $\lvert k_m\rvert$ ceiling is independent of $p$** (0.888282 from $p = 32$ to 63). So
  the intuition that "high order drives $\lvert k_m\rvert$ towards 1" simply does not hold for Burg.
- **The two guards ($\lvert k\rvert$ and $p \ge N$) have different jobs.** The refusal at $p = 64$
  has nothing to do with numerical singularity and is purely "there are not enough lags to work
  with". Conflating them suggests that high orders are always blocked.
- **A nan is not diagnostic information either.** The `nan` obtained after relaxing the threshold
  only says that the recursion divided by $E = 0$; it does not say whether the original model was
  usable. Anyone who prints it and reads it as "the model" reaches a false conclusion.

---

## 小結

| 量 | 關係／預測 | 實測 |
|---|---|---|
| AR(20) 的 SNR 臨界點 | 谷底穿越 0 dB | $\sigma = 0.2306$，**SNR = 12.74 dB** |
| 峰間隔分裂的位置 | 與上一門檻一致 | $\sigma = 0.2390$，相差 **0.31 dB** |
| AR 解析度 vs $2f_s/N$ | 練習稱「完全一致」 | **0.272 倍**（8.50 Hz vs 31.25 Hz），**差 3.68 倍** |
| 臨界間隔隨 $p$ | 隨 $p$ 改善後飽和 | 15.25 ($p$=12) → **8.50** ($p$=20) → 6.75 ($p$=32) Hz |
| AIC 最小值隨假設 $N$ | 幾乎不動 | **完全不動**：30 → 30 |
| BIC 最小值隨假設 $N$ | 隨 $N$ 移動 | **4 → 30** |
| 原因 | 逐階門檻比較 | $g_{30} = +0.07454$、$g_{31} = -0.02303$ 夾住兩個 AIC 門檻 |
| 兩個準則的代價 | 未量測 | BIC $p$=4：**1.51x**；AIC $p$=30：**1.50x** |
| held-out 最小值 | 唯一的量測 | $p = 23$，0.028579 |
| Burg $\max\lvert k_m\rvert$（$p \le 63$） | 練習稱逼近 1 | **飽和在 0.888282**，與 $p$ 無關 |
| 常數記錄的 $|k_1|$ | 練習稱 $= 1$（秩 1） | 無偏 ACF：**−1.0**，拒絕；**偏差 ACF：−0.984375，接受** |
| 放寬守衛到 1.0000001 | 練習稱會輸出奇異模型 | **仍拒絕**（$0/0$ → nan；分母精確為 0） |
| 守衛放寬前後真正的漏洞 | — | 嚴格守衛下 Burg 仍回傳**極點半徑 1.00000000000000444** 的模型 |

## Takeaways

| Quantity | Relation / prediction | Measured |
|---|---|---|
| SNR threshold of AR(20) | valley crosses 0 dB | $\sigma = 0.2306$, **SNR = 12.74 dB** |
| Where the peak-spacing split happens | consistent with the previous threshold | $\sigma = 0.2390$, **0.31 dB** apart |
| AR resolution vs $2f_s/N$ | exercise says "exactly the same" | **0.272 times** (8.50 Hz vs 31.25 Hz), **3.68 times finer** |
| Critical spacing vs $p$ | improves with $p$, then saturates | 15.25 ($p$=12) → **8.50** ($p$=20) → 6.75 ($p$=32) Hz |
| AIC minimum vs assumed $N$ | barely moves | **completely still**: 30 → 30 |
| BIC minimum vs assumed $N$ | moves with $N$ | **4 → 30** |
| Reason | stage-by-stage threshold comparison | $g_{30} = +0.07454$, $g_{31} = -0.02303$ bracket the two AIC thresholds |
| Cost of the two criteria | not measured | BIC $p$=4: **1.51x**; AIC $p$=30: **1.50x** |
| Held-out minimum | the only measurement | $p = 23$, 0.028579 |
| Burg $\max\lvert k_m\rvert$ ($p \le 63$) | exercise says it approaches 1 | **saturates at 0.888282**, independent of $p$ |
| $\lvert k_1\rvert$ of a constant record | exercise says $= 1$ (rank 1) | unbiased ACF: **−1.0**, rejected; **biased ACF: −0.984375, accepted** |
| Relaxing the guard to 1.0000001 | exercise says it emits a singular model | **still rejected** ($0/0$ → nan; the denominator is exactly 0) |
| The real hole, before and after relaxing the guard | — | under the strict guard Burg still returns models with **pole radius 1.00000000000000444** |

## Three problems to report

1. **Exercise 1's "exactly the Rayleigh criterion of $2f_s/N$" does not hold.** Measured, AR(20) resolves
   **8.50 Hz** (0.544 bins, 0.272 Rayleigh criteria), **3.68 times finer** than $2f_s/N = 31.25$ Hz.
   What agrees with the Rayleigh criterion is the scaling with $N$, not a constant.
2. **Exercise 3(a)'s "$|k_m|$ approaches 1 and the guard rejects" does not happen on this record.**
   $\max\lvert k_m\rvert = 0.888282$ and is independent of $p$ (the same for $p = 32..63$); the only
   rejection comes from $p \ge N = 64$.
3. **Exercise 3(b)'s rank-1 argument does not hold for the biased autocorrelation the article actually
   uses** — only for the unbiased estimator; Exercise 3(c)'s "relaxing the threshold emits a singular model"
   does not happen either. The real hole is elsewhere: **under the strict guard Burg already returns models
   whose pole radius crosses the unit circle** (3 of 11 orders), by one ulp.

## Next

- Back to [article 11](../curriculum/02_advanced/11-parametric-spectral.md)
- Continue to [article 12 solutions](12_solutions.md)
