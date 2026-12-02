---
title_en: "Introduction to Signal Processing: From Time Domain to Frequency Domain: Exercise Solutions (Part 1)"
title: "訊號處理入門：練習解答（系列第一篇）"
author: "Signal Processing Team"
date: "2026-05-18"
layout: article
tags:
  - signal-processing
  - exercises
  - reconstruction
  - quantisation
  - roc
---

> **← [系列目錄](README.md) | [下一篇：第二篇解答 →](02_solutions.md)**

> **← [Series index](README.md) | [Next: Part 2 solutions →](02_solutions.md)**


本篇是[第一篇正文](../curriculum/02_advanced/01-intro.md)三道練習的完整解答。每一道都附上可直接執行的程式碼
（`solutions/01_solutions_demo.py`），程式會印出本文件引用的每一個數字。

Runnable code: `python3.10 solutions/01_solutions_demo.py`

> This is the full worked solution to the three exercises in
> [article 01](../curriculum/02_advanced/01-intro.md). Every number quoted below is printed by
> the companion script.

---

## 練習 1：重建誤差與取樣率的縮放關係

### 做法

把取樣率從 100 Hz 掃到 800 Hz（每週期 20 到 160 個樣本），對每個取樣率計算三種重建核的
最大誤差，再把誤差畫成對數對數圖。關鍵在於**座標軸用對數**，因為誤差與取樣率的關係是冪律。

### 量測結果

| 每週期樣本數 | 線性插值 | 零階保持 | 理想 sinc |
|---|---|---|---|
| 20 | 1.216e-02 | 3.089e-01 | 1.672e-04 |
| 40 | 3.073e-03 | 1.561e-01 | 4.165e-05 |
| 80 | 7.704e-04 | 7.844e-02 | 9.923e-06 |
| 160 | 1.927e-04 | 3.917e-02 | 2.476e-06 |

| 每週期樣本數 | 線性插值 (dB) | 零階保持 (dB) |
|---|---|---|
| 20 | 38.30 | 10.20 |
| 40 | 50.25 | 16.13 |
| 80 | 62.27 | 22.11 |
| 160 | 74.30 | 28.14 |

擬合斜率：

| 重建法 | 每加倍一次 $f_s$ 的誤差改善 | 理論值 |
|---|---|---|
| 線性插值 | **12.002 dB** | $20\log_{10}2^2 = 12.04$ dB |
| 零階保持 | **5.979 dB** | $20\log_{10}2^1 = 6.02$ dB |
| **比值** | **2.007** | **2.000** |

### 為什麼是 2:1

線性插值是用分段直線逼近，因此其誤差是**二階**的：一個 $C^2$ 函數用線段內插，誤差項帶 Taylor
展開的 $f''$。零階保持是分段常數，誤差是一階的，只帶 $f'$。對週期為 $T$ 的正弦波：

$$
e_{\text{lin}} \sim \frac{1}{8}\left(\frac{2\pi f_0}{f_s}\right)^2 \propto f_s^{-2},
\qquad
e_{\text{zoh}} \sim \frac{1}{\pi}\frac{2\pi f_0}{f_s} \propto f_s^{-1}
$$

兩者相除就給出斜率比 2。實測 2.007 對理論 2.000，誤差來自高階項在 20 samples/cycle 時還沒
完全退場。

這個比值是「把線性插值歸類為二階近似、零階保持歸類為一階近似」的**實測**證據，不是背公式。

### 陷阱

**零階保持的誤差只會慢慢降，而且永遠不會變成零。** 在 160 samples/cycle 時：

| 重建法 | 最大誤差 |
|---|---|
| 理想 sinc | 2.476e-06 |
| 線性插值 | 1.927e-04 |
| 零階保持 | 3.917e-02 |

零階保持比理想解差 **15,821 倍**。即使誤差已從 0.309 降到 0.039（8 倍），它離理想解仍然很遠。
這就是為什麼取樣定理講的是「理想重建」，而實際的 D/A 轉換器不是。

![練習 1：誤差隨每週期樣本數的縮放。左圖為對數對數圖，兩條參考線分別是 $f_s^{-1}$ 與 $f_s^{-2}$；右圖把同一組資料畫成 dB，標出斜率比 2.00。](assets/solutions/sol01_reconstruction_error.png)

*Exercise 1 — reconstruction error against samples per cycle. (a) Log-log plot of the three kernels' maximum error, with $f_s^{-1}$ and $f_s^{-2}$ reference lines. (b) The same data in dB, with the fitted 2.00 slope ratio.*

### Method

Sweep the sampling rate from 100 Hz to 800 Hz, that is 20 to 160 samples per period, and at every rate compute the maximum error of each of the three reconstruction kernels against the exactly band-limited signal; then plot the three error curves on log-log axes. The axis choice is the whole point of the exercise: error against sampling rate is a power law, so a linear plot would show three curves whose slopes carry no directly readable information, whereas the same data on log-log axes becomes three straight lines whose slopes *are* the exponents. Sweeping the samples-per-cycle count rather than $f_s$ itself also holds the tone frequency fixed, so the only thing varying in the figure is the kernel.

### Measured results

| Samples per period | Linear interpolation | Zero-order hold | Ideal sinc |
|---|---|---|---|
| 20 | 1.216e-02 | 3.089e-01 | 1.672e-04 |
| 40 | 3.073e-03 | 1.561e-01 | 4.165e-05 |
| 80 | 7.704e-04 | 7.844e-02 | 9.923e-06 |
| 160 | 1.927e-04 | 3.917e-02 | 2.476e-06 |

| Samples per period | Linear interpolation (dB) | Zero-order hold (dB) |
|---|---|---|
| 20 | 38.30 | 10.20 |
| 40 | 50.25 | 16.13 |
| 80 | 62.27 | 22.11 |
| 160 | 74.30 | 28.14 |

Fitted slopes:

| Reconstruction | Error improvement per doubling of $f_s$ | Theory |
|---|---|---|
| Linear interpolation | **12.002 dB** | $20\log_{10}2^2 = 12.04$ dB |
| Zero-order hold | **5.979 dB** | $20\log_{10}2^1 = 6.02$ dB |
| **Ratio** | **2.007** | **2.000** |

### Why the ratio is 2:1

Linear interpolation approximates with piecewise straight lines, so its error is **second order**: interpolating a $C^2$ function with line segments leaves an error term carrying the $f''$ of the Taylor expansion. The zero-order hold is piecewise constant, its error is first order, and it carries only $f'$. For a sinusoid of period $T$:

$$
e_{\text{lin}} \sim \frac{1}{8}\left(\frac{2\pi f_0}{f_s}\right)^2 \propto f_s^{-2},
\qquad
e_{\text{zoh}} \sim \frac{1}{\pi}\frac{2\pi f_0}{f_s} \propto f_s^{-1}
$$

Dividing the two gives the slope ratio of 2. The measured 2.007 against the theoretical 2.000 differs because the higher-order terms have not yet fully retired at 20 samples/cycle.

This ratio is **measured** evidence for the claim that linear interpolation is a second-order approximation while the zero-order hold is first order — not a formula recited from a book.

### Pitfalls

**The zero-order hold's error falls only slowly, and never reaches zero.** At 160 samples/cycle:

| Reconstruction | Maximum error |
|---|---|
| Ideal sinc | 2.476e-06 |
| Linear interpolation | 1.927e-04 |
| Zero-order hold | 3.917e-02 |

The zero-order hold is **15,821×** worse than the ideal solution. Even though its error has fallen from 0.309 to 0.039 across the sweep (a factor of 8), it is still three orders of magnitude away from the ideal and the trend says it will stay there: every further halving of the error costs another doubling of the sampling rate. This is why the sampling theorem is phrased in terms of "ideal reconstruction" — infinite-order interpolation of an infinitely long band-limited signal — and why a real D/A converter never delivers it. What the table above quantifies is the gap a real converter lives with at any finite rate, and it is a gap that sampling harder only closes very slowly.

---

## 練習 2：量化與過取樣的取捨

### 做法

用一個均勻量化器：`q = 2 V_{fs} / 2^b`，量化誤差在 $[-q/2, q/2]$ 上均勻分布，因此噪聲功率
就是 $q^2/12$。這個式子裡**沒有 $f_s$** —— 這是整道練習的關鍵。

### 驗證理論 SQNR

12 位元、$\pm 5$ V 滿刻度：

- 步進 $q = 2 \times 5 / 4096 = 2.441406\times10^{-3}$ V
- 預測量化噪聲功率 $q^2/12 = 4.967054\times10^{-7}$ V²
- 理想 $\mathrm{SQNR} = 6.02 \times 12 + 1.76 = \mathbf{74.00}$ dB

實測（固定 $f_s = 1$ kHz）讀到 50.67 dB，**比理想值低了 23 dB**。這不是 bug：理想公式假設正弦波
剛好填滿滿刻度，而本題訊號的 $\sigma = 0.25$ V 只佔滿刻度的 5%，所以訊號功率低了 26 dB。
理想公式要乘上 $20\log_{10}(V_{fs}/(\sigma\sqrt{2}))$ 才適用。

### 過取樣掃描

保持 12 位元，把取樣率從 1 kHz 加倍到 64 kHz：

| OSR | $f_s$ (Hz) | 噪聲 rms (V) | SQNR (dB) | 帶內 SQNR (dB) |
|---|---|---|---|---|
| 1 | 1000 | 6.9868e-04 | 47.96 | 67.96 |
| 2 | 2000 | 7.0463e-04 | 48.09 | 71.10 |
| 4 | 4000 | 7.0469e-04 | 48.09 | 74.11 |
| 8 | 8000 | 7.0446e-04 | 48.09 | 77.12 |
| 16 | 16000 | 7.0453e-04 | 48.07 | 80.12 |
| 32 | 32000 | 7.0454e-04 | 48.02 | 83.08 |
| 64 | 64000 | 7.0456e-04 | 47.97 | 86.03 |

**看第一個數字欄以外的每一欄都幾乎不動** —— 噪聲 rms 穩定在 7.0e-4 V，總 SQNR 也在 48 dB 上下
晃動（那點晃動來自有限長度記錄的統計誤差，不是趨勢）。

**帶內 SQNR 每加倍一次上升 3.01 dB**，與理論完全一致：量化噪聲是白噪聲，總功率固定為 $q^2/12$，
而只有 $2 B / f_s$ 那一段落在訊號頻寬 $B$ 內。$64$ 倍過取樣共 **18.07 dB**，跨 6 個八度
（$3 \times \log_2 64 = 18.0$）。

### 位元數掃描（對照組）

固定 $f_s = 1$ kHz：

| 位元 | $q$ (V) | 噪聲 rms (V) | 帶內 SQNR (dB) | $6.02b + 1.76$ |
|---|---|---|---|---|
| 8 | 3.9062e-02 | 1.1411e-02 | 46.28 | 49.92 |
| 10 | 9.7656e-03 | 3.0975e-03 | 57.61 | 61.96 |
| 12 | 2.4414e-03 | 6.8867e-04 | 70.67 | 74.00 |
| 14 | 6.1035e-04 | 1.7452e-04 | 82.59 | 86.04 |
| 16 | 1.5259e-04 | 4.3981e-05 | 94.56 | 98.08 |

量測斜率 **6.04 dB/bit**（理論 6.02）。每 2 位元上升 12 dB，符合預期。

### 為什麼兩者不等價

兩者買到的是同一個 dB，帳單卻完全不同：

| 手段 | 得到的 dB | 付出的代價 |
|---|---|---|
| 過取樣 $64\times$ | 18.07 dB | 取樣率 ×64 |
| 增加 4 位元 | 48.28 dB | 位元速率 ×16 |
| 增加 8 位元 | 48.28 dB 的 SQNR 差距（8→16） | 位元速率 ×256 |

過取樣浪費的是**頻寬與儲存空間**，因為多算的那些樣本裡沒有你要的資訊，只是把白噪聲攤薄。
增加位元浪費的是**位元速率**，而且對訊號本身一點改變都沒有。

實務上的取捨：光碟（44.1 kHz、16 bit）用過取樣到 88.2 kHz，換取較簡單的濾波器；高解析音訊
反而降頻取樣配合更多位元。兩者都是同一個公式的應用。

![練習 2：過取樣與位元數。左圖為 12 位元下 SQNR 隨取樣率上升，每加倍一次 3 dB；右圖為固定取樣率下 SQNR 隨位元數上升，每位元 6 dB。](assets/solutions/sol01_quantisation.png)

*Exercise 2 — oversampling and bit depth. (a) A fixed 12-bit converter gains 3 dB per doubling of $f_s$. (b) At a fixed $f_s$, SQNR gains 6 dB per bit. Same dB, different bill.*

### Method

Use a uniform quantiser: `q = 2 V_{fs} / 2^b`. The quantisation error is uniform on $[-q/2, q/2]$, so the noise power is $q^2/12$. Note what is **absent** from that expression — $f_s$ — because that absence is the key to the whole exercise.

### Verifying the theoretical SQNR

At 12 bits and a ± 5 V full scale:

- Step size $q = 2 \times 5 / 4096 = 2.441406\times10^{-3}$ V
- Predicted quantisation noise power $q^2/12 = 4.967054\times10^{-7}$ V²
- Ideal $\mathrm{SQNR} = 6.02 \times 12 + 1.76 = \mathbf{74.00}$ dB

Measured (at a fixed $f_s = 1$ kHz) reads 50.67 dB, **23 dB below the ideal**. This is not a bug, and it is not a defect of the quantiser either: the ideal formula assumes a sinusoid that exactly fills the full scale, whereas this test signal has $\sigma = 0.25$ V, only 5% of full scale, so its signal power is 26 dB lower than the formula assumes. The ideal expression applies to a measured spectrum only after it has been multiplied by $20\log_{10}(V_{fs}/(\sigma\sqrt{2}))$, the factor that converts a full-scale peak amplitude into the RMS amplitude the formula is written in terms of. Read together the two numbers bracket the theory from above and below, which is the most useful way to check it: the ideal SQNR is an upper bound that only becomes attainable once the peak-to-RMS correction is applied.

### Oversampling sweep

Hold 12 bits fixed and double the sampling rate from 1 kHz to 64 kHz:

| OSR | $f_s$ (Hz) | Noise rms (V) | SQNR (dB) | In-band SQNR (dB) |
|---|---|---|---|---|
| 1 | 1000 | 6.9868e-04 | 47.96 | 67.96 |
| 2 | 2000 | 7.0463e-04 | 48.09 | 71.10 |
| 4 | 4000 | 7.0469e-04 | 48.09 | 74.11 |
| 8 | 8000 | 7.0446e-04 | 48.09 | 77.12 |
| 16 | 16000 | 7.0453e-04 | 48.07 | 80.12 |
| 32 | 32000 | 7.0454e-04 | 48.02 | 83.08 |
| 64 | 64000 | 7.0456e-04 | 47.97 | 86.03 |

**Look at every column except the first: hardly anything moves.** The noise rms sits steady at 7.0e-4 V, and the overall SQNR only wobbles around 48 dB (that wobble is the statistical error of a finite-length record, not a trend).

**The in-band SQNR rises by 3.01 dB per doubling**, exactly as theory requires: quantisation noise is white, its total power is fixed at $q^2/12$, and only the $2 B / f_s$ slice of it falls inside the signal bandwidth $B$. The 64× oversampling total is **18.07 dB** across 6 octaves ($3 \times \log_2 64 = 18.0$).

### Bit-depth sweep (control)

At a fixed $f_s = 1$ kHz:

| Bits | $q$ (V) | Noise rms (V) | In-band SQNR (dB) | $6.02b + 1.76$ |
|---|---|---|---|---|
| 8 | 3.9062e-02 | 1.1411e-02 | 46.28 | 49.92 |
| 10 | 9.7656e-03 | 3.0975e-03 | 57.61 | 61.96 |
| 12 | 2.4414e-03 | 6.8867e-04 | 70.67 | 74.00 |
| 14 | 6.1035e-04 | 1.7452e-04 | 82.59 | 86.04 |
| 16 | 1.5259e-04 | 4.3981e-05 | 94.56 | 98.08 |

Measured slope **6.04 dB/bit** (theory 6.02). Every 2 bits buys 12 dB, as expected.

### Why the two are not equivalent

Both buy the same dB, but the bill is completely different:

| Means | dB gained | What it costs |
|---|---|---|
| Oversampling $64\times$ | 18.07 dB | Sampling rate ×64 |
| 4 more bits | 48.28 dB | Bit rate ×16 |
| 8 more bits | 48.28 dB of SQNR (8→16) | Bit rate ×256 |

Oversampling wastes **bandwidth and storage**, because the extra samples carry none of the information you want — they only spread the white noise thinner. Adding bits wastes **bit rate**, and leaves the signal itself completely unchanged.

The practical trade-off: the CD (44.1 kHz, 16 bit) oversamples to 88.2 kHz to buy a simpler filter, while high-resolution audio instead lowers the sampling rate and adds bits. Both are applications of the same formula.

---

## 練習 3：DFT 沒有物理意義的案例

> **本題的原始敘述有一處錯誤，已更正。** 原題說 $x[n] = e^{j0.9n}u[n]$ 的 ROC $|z| < 1$
> 「包含單位圓」，但 $|z| < 1$ **不包含** $|z| = 1$。正文第 2 點講的是對的，這裡改過來了。

### 分界線在哪裡

DTFT 是 $X(e^{j\omega}) = \sum_n x[n] e^{-j\omega n}$，它絕對收斂的條件是 $\sum |x[n]| < \infty$。
對 $x[n] = A r^n e^{j\omega_0 n} u[n]$：

- $r < 1$：$|x[n]|$ 衰減，級數收斂，DTFT 存在
- $r = 1$：$|x[n]| = 1$ 恆定，$\sum_n e^{-j(\omega - \omega_0)n}$ 對任何 $\omega$ 都不收斂，**單位圓上沒有 DTFT**

關鍵是：**分界線是 $|x[n]|$ 是否趨於零，跟 $\omega_0$ 落在哪裡完全無關。**

### 收斂性判準

| 序列 | $\sum_{n=0}^{4095} |x[n]|^2$ | 判定 |
|---|---|---|
| $0.9^n e^{j0.9n}$ | 5.3 | $|x[n]|$ 衰減 → DTFT 存在 |
| $e^{j0.9n}$ | 4096.0 | $|x[n]| = 1$ → 級數不收斂 |
| $e^{j1.5n}$ | 4096.0 | $|x[n]| = 1$ → 級數不收斂 |

衰減序列在 $\omega = \omega_0$ 的解析值是 $\sum_n 0.9^n = 1/(1-0.9) = \mathbf{10.00}$。

### DFT 實際算出了什麼

對任何 $N$，DFT 算的是截斷和

$$
\frac{1}{N}\sum_{n=0}^{N-1} A e^{-j(\omega - \omega_0) n} = \frac{A}{N} D_N(\omega - \omega_0)
$$

也就是 **Dirichlet 核**。它的峰值在格點剛好命中 $\omega_0$ 時等於 $A/N$，其餘地方按
$1/\big(N \sin((\omega-\omega_0)/2)\big)$ 衰減。所以一個讀到 0.98 的 bin 並沒有告訴你訊號的
任何事，它只告訴你格點離 $\omega_0$ 有多近。

最大 bin 的實測值（除以振幅 $A$，**不**除以 $N$）：

| 序列 | $N$=16 | $N$=64 | $N$=256 | $N$=1024 | $N$=4096 | $N$=16384 |
|---|---|---|---|---|---|---|
| $0.9^n e^{j0.9n}$ | 7.20 | 9.87 | 9.97 | 10.00 | 10.00 | 10.00 |
| $e^{j0.9n}$ | 13.86 | 61.09 | 212.37 | 857.29 | 3548.04 | 15661.18 |
| $e^{j1.5n}$ | 15.16 | 56.12 | 250.42 | 700.51 | 3942.04 | 12547.74 |

衰減序列收斂到 10.00（解析值）。兩個邊際序列**沿著 $N$ 成長且不收斂**，因為它們算的是
$(A/N)\cdot|D_N|$，而格點是否命中 $\omega_0$ 是 $N$ 與 $\omega_0$ 的機緣巧合。

### 同一個序列，三個答案

$x[n] = e^{j1.5n}$，只換記錄長度：

| $N$ | 格點間隔 | 離 1.5 最近的格點 | 最大 bin |
|---|---|---|---|
| 16 | 0.3927 | 1.5708 | 0.9476 |
| 32 | 0.1963 | 1.5708 | 0.7996 |
| 128 | 0.0491 | 1.5217 | 0.7080 |
| 512 | 0.0123 | 1.4972 | 0.9145 |

**訊號一個字都沒改，改的是格點。** 這就是「數字看起來合理但沒有物理意義」的完整機制。

![練習 3：DFT 對不存在的 DTFT 仍會印出數字。左圖為最大 bin 隨 $N$ 的變化，衰減序列收斂到解析值 10，兩個邊際序列沿 $N$ 成長；右圖為三個不同 $N$ 下的 Dirichlet 核，三條曲線都在 1.5 附近有峰。](assets/solutions/sol01_roc.png)

*Exercise 3 — the DFT prints numbers whether or not the DTFT exists. (a) The decaying sequence settles on the analytic value; the two marginal ones grow like $N$. (b) Three record lengths of the same signal give three different answers, each peaking where the grid lands nearest $\omega_0$.*

> **One statement in the original exercise was wrong, and is corrected here.** It says that the ROC
> $|z| < 1$ of $x[n] = e^{j0.9n}u[n]$ "contains the unit circle", but $|z| < 1$ does **not** contain
> $|z| = 1$. Point 2 in the article body has it right; this is fixed here.

### Where the boundary lies

The DTFT is $X(e^{j\omega}) = \sum_n x[n] e^{-j\omega n}$, and it converges absolutely exactly when $\sum |x[n]| < \infty$. For $x[n] = A r^n e^{j\omega_0 n} u[n]$:

- $r < 1$: $|x[n]|$ decays, the series converges, the DTFT exists
- $r = 1$: $|x[n]| = 1$ identically, and $\sum_n e^{-j(\omega - \omega_0)n}$ fails to converge for any $\omega$ — **there is no DTFT on the unit circle**

The point is: **the dividing line is whether $|x[n]|$ tends to zero, and that has nothing to do with where $\omega_0$ sits.**

### Convergence criteria

| Sequence | $\sum_{n=0}^{4095} |x[n]|^2$ | Verdict |
|---|---|---|
| $0.9^n e^{j0.9n}$ | 5.3 | $|x[n]|$ decays → DTFT exists |
| $e^{j0.9n}$ | 4096.0 | $|x[n]| = 1$ → series does not converge |
| $e^{j1.5n}$ | 4096.0 | $|x[n]| = 1$ → series does not converge |

The decaying sequence evaluates at $\omega = \omega_0$ to $\sum_n 0.9^n = 1/(1-0.9) = \mathbf{10.00}$.

### What the DFT actually computes

For any $N$, the DFT computes the truncated sum

$$
\frac{1}{N}\sum_{n=0}^{N-1} A e^{-j(\omega - \omega_0) n} = \frac{A}{N} D_N(\omega - \omega_0)
$$

which is the **Dirichlet kernel**. Its peak equals $A/N$ when a grid point lands exactly on $\omega_0$, and elsewhere it decays as $1/\big(N \sin((\omega-\omega_0)/2)\big)$. So a bin that reads 0.98 tells you nothing about the signal — it only tells you how close a grid point came to $\omega_0$.

Measured largest-bin values (divided by the amplitude $A$, **not** by $N$):

| Sequence | $N$=16 | $N$=64 | $N$=256 | $N$=1024 | $N$=4096 | $N$=16384 |
|---|---|---|---|---|---|---|
| $0.9^n e^{j0.9n}$ | 7.20 | 9.87 | 9.97 | 10.00 | 10.00 | 10.00 |
| $e^{j0.9n}$ | 13.86 | 61.09 | 212.37 | 857.29 | 3548.04 | 15661.18 |
| $e^{j1.5n}$ | 15.16 | 56.12 | 250.42 | 700.51 | 3942.04 | 12547.74 |

The decaying sequence converges to 10.00, the analytic value. The two marginal sequences **grow with $N$ and do not converge**, because what they compute is $(A/N)\cdot|D_N|$, and whether a grid point hits $\omega_0$ is a coincidence of $N$ and $\omega_0$.

### One signal, three answers

$x[n] = e^{j1.5n}$, with nothing changed but the record length:

| $N$ | Grid spacing | Grid point nearest 1.5 | Largest bin |
|---|---|---|---|
| 16 | 0.3927 | 1.5708 | 0.9476 |
| 32 | 0.1963 | 1.5708 | 0.7996 |
| 128 | 0.0491 | 1.5217 | 0.7080 |
| 512 | 0.0123 | 1.4972 | 0.9145 |

**Not one sample of the signal changed; the grid did.** That is the complete mechanism behind "the numbers look plausible but carry no physical meaning".

---

## 小結

| 量 | 關係 | 實測 |
|---|---|---|
| 線性插值誤差 | $\propto f_s^{-2}$ | 12.002 dB / 加倍 |
| 零階保持誤差 | $\propto f_s^{-1}$ | 5.979 dB / 加倍 |
| 兩者斜率比 | 2.000 | **2.007** |
| 過取樣 SQNR | +3 dB / 加倍 | **3.01 dB** |
| 位元數 SQNR | +6.02 dB / bit | **6.04 dB** |
| DTFT 存在條件 | $\lvert x[n]\rvert \to 0$ | 衰減序列收斂到 10.00 |

## Takeaways

| Quantity | Relation | Measured |
|---|---|---|
| Linear-interpolation error | $\propto f_s^{-2}$ | 12.002 dB / doubling |
| Zero-order-hold error | $\propto f_s^{-1}$ | 5.979 dB / doubling |
| Ratio of the two slopes | 2.000 | **2.007** |
| Oversampling SQNR | +3 dB / doubling | **3.01 dB** |
| Word-length SQNR | +6.02 dB / bit | **6.04 dB** |
| DTFT existence condition | $\lvert x[n]\rvert \to 0$ | decaying sequence converges to 10.00 |

## Next

- Back to [article 01](../curriculum/02_advanced/01-intro.md)
- Continue to [article 02 solutions](02_solutions.md)
