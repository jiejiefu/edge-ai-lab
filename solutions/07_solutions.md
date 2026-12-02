---
title_en: "The Z-Transform and Digital System Analysis: Exercise Solutions (Part 7)"
title: "Z 轉換與數位系統分析：練習解答（系列第七篇）"
author: "Signal Processing Team"
date: "2026-05-18"
layout: article
tags:
  - signal-processing
  - exercises
  - z-transform
  - roc
  - chebyshev
  - group-delay
  - phase
---

> **← [系列目錄](README.md) | [下一篇：統計訊號處理與 PSD 解答 →](08_solutions.md)**

> **← [Series index](README.md) | [Next: Part 8 solutions →](08_solutions.md)**


本篇是[第七篇正文](../curriculum/02_advanced/07-z-transform.md)三道練習的完整解答。每一道都附上可直接執行的程式碼
（`solutions/07_solutions_demo.py`），程式會印出本文件引用的每一個數字。

Runnable code: `python3.10 solutions/07_solutions_demo.py`

> This is the full worked solution to the three exercises in
> [article 07](../curriculum/02_advanced/07-z-transform.md). Every number quoted below is printed by
> the companion script.
>
> **Three of the exercise's own answers did not survive measurement**, and they are
> corrected in place rather than quietly smoothed over:
>
> 1. Exercise 1 says the Chebyshev denominator is "much larger" than the Butterworth's.
>    Measured, the largest denominator coefficient is **4.9 %** larger — and the Chebyshev's
>    *stopband is 1.40 dB worse* at the same 20 Hz passband label. The real trade is a
>    **27.8 % narrower transition at a matched −3 dB point**.
> 2. Exercise 2 states the anti-causal answer as $h[n] = -(-0.5)^n u[-n-1]$. The pole is at
>    $z = +0.5$, so the sign pattern alternates with the opposite phase: the correct sequence
>    is $h[n] = -0.5^{-n} u[-n-1]$, i.e. $-2, -4, -8, \dots$ with **no** alternating signs.
> 3. Exercise 3 attributes the raw-phase crossings to "the phase being non-monotone". For
>    `firwin(65, 20, fs=1000)` the phase **is** exactly monotone — $\tau_g$ is constant at
>    32.0000 samples to four decimals. The 59 crossings are round-off in a stopband where
>    $|H|$ has already collapsed below −56 dB.

---

## 練習 1：由原型推導 Chebyshev I 係數

### 做法

從 $|H|^2 = 1/(1 + \varepsilon^2 C_N^2(\Omega/\Omega_c))$ 出發。要讓 $|H|$ 的最大值（紋波上限）為
$r_p = 0.1$ dB，通帶內 $|\varepsilon| \le 1$（DC 處 $C_N = 1$），所以

$$\varepsilon^2 = 10^{r_p/10} - 1,\qquad \varepsilon = \sqrt{10^{r_p/10}-1}$$

而不是 $10^{-r_p/20}$。接著令 $T_N(x) = \cos(N\arccos x)$，把 $\sinh$ 反函數代進去就得到極點：

$$s_k = -\Omega_p\,\sinh(\mu + j\theta_k),\qquad \mu = \frac{1}{N}\operatorname{asinh}\frac{1}{\varepsilon},\qquad \theta_k = \frac{2k+1}{2N}\pi$$

$\cosh$ 與 $\sinh$ 的分離就是「極點在通過橢圓上」的來源：實部與虛部除以半軸後滿足
$\left(\Re s/a\right)^2 + \left(\Im s/b\right)^2 = 1$。最後照正文的預畸變與雙線性轉換即可。

### 量測結果

$$\varepsilon = \sqrt{10^{0.1/10}-1} = 0.152620\qquad(\text{不是 } 10^{-0.1/20} = 0.988553)$$
$$\mu = \operatorname{asinh}(1/\varepsilon)/4 = 0.644680,\qquad \sinh\mu = 0.690274,\quad \cosh\mu = 1.215104$$

橢圓焦點 $\pm\sqrt{b^2 - a^2} = \pm 1.000000$，即在原點。

預畸變 $\Omega_p = 2f_s\tan(\pi W_n/2) = 125.8293$ rad/s（未預畸變的 $2\pi f_c = 125.6637$，
比值 1.001318）。

| $k$ | $\theta$ (deg) | $\Re s$ (rad/s) | $\Im s$ (rad/s) | $\left(\Re s/a\right)^2 + \left(\Im s/b\right)^2$ |
|---|---|---|---|---|
| −3 | −67.500 | −33.23862 | 141.25725 | 1.000000000 |
| −1 | −22.500 | −80.24513 | 58.51067 | 1.000000000 |
| 1 | 22.500 | −80.24513 | −58.51067 | 1.000000000 |
| 3 | 67.500 | −33.23862 | −141.25725 | 1.000000000 |

四個極點都滿足橢圓方程式到小數點後 9 位。

**與 `scipy.signal.cheby1(4, 0.1, 20, fs=1000)` 對照：**

| 量 | 最大差異 |
|---|---|
| 數位極點 | **6.897e-14** |
| 分母係數 $a$ | **8.882e-16** |
| 分子係數 $b$（對齊通帶峰值後） | **1.808e-16** |
| 0–500 Hz 的 $H$ | **7.730e-12** |

未對齊時分子差一個任意比例：通帶峰值 3.989e-09 vs 1.000000。

**(a) 極點在橢圓上，不等角分布：**

| 原型 | 類比極點 $\|s\|$ (rad/s) | 角度 (deg) |
|---|---|---|
| Butterworth | 125.6637 × 4（全相等） | −157.5, −112.5, 112.5, 157.5 |
| Chebyshev I | 99.3115, 99.3115, 145.1152, 145.1152（**1.461×**） | −143.902, −103.241, 103.241, 143.902 |

**(b) 分母係數 vs 同階 Butterworth：**

| | $a_1$ | $a_2$ | $a_3$ | $a_4$ | $\max\|a_k\|$ |
|---|---|---|---|---|---|
| Butterworth(4, 20 Hz) | −3.6717 | 5.068 | −3.116 | 0.7199 | 5.0680 |
| Chebyshev I(4, 0.1, 20 Hz) | −3.7584 | 5.3178 | −3.3565 | 0.7972 | **5.3178** |

最大係數只大 **4.9 %**——練習說「much larger」過度誇大。

**(c) 兩者都叫「0–20 Hz」的通帶裡發生了什麼：**

| 濾波器 | 0–20 Hz 最低 | 最高 | 起伏 | 極值點數 |
|---|---|---|---|---|
| Butterworth | −3.0103 dB | +0.0000 dB | 3.0103 dB | 0（0 min, 0 max） |
| Chebyshev I | −0.1000 dB | −0.0000 dB | 0.1000 dB | **3（1 min, 2 max）** |

Butterworth 那個 3.01 dB 不是紋波，而是它自己的 −3 dB 點就落在通帶邊緣所造成的單調衰減；
Chebyshev 的 0.1 dB 才是真紋波。Chebyshev 的極值點數 3 = $N-1$：最小值在 14.15 Hz（−0.1 dB），
最大值在 7.66 與 18.48 Hz（−1.92e-10、−5.68e-11 dB，正好是紋波上限）。偶數階的 DC 落在最小值上：
$|H(0)| = 0.988553$，即 −0.100000 dB。

**(d) −3 dB 點，以及兩種約定不可混用：**

| 濾波器 | −3 dB 點 | 與規格的差 |
|---|---|---|
| Butterworth(4, 20 Hz) | 19.9882 Hz | −0.0118 Hz |
| Chebyshev I(4, 0.1 dB, 20 Hz) | **24.2387 Hz** | +4.2387 Hz |

通帶峰值是 −0.000000 dB，所以「絕對 −3 dB」與「低於峰值 3 dB」在此重合。同一個「20 Hz」標籤下
Chebyshev 的 −3 dB 點比 Butterworth 高 **21.3 %**，因為 20 Hz 是**紋波界**。
Chebyshev 其餘衰減點：−6 dB 在 26.3608 Hz、−40 dB 在 61.1459 Hz、−60 dB 在 104.1828 Hz。

**誠實版本的「用紋波換停帶」：對齊到同一個 −3 dB 點比較。**

| 濾波器 | −40 dB 點 | −60 dB 點 | 過渡寬度 −3→−40 | 過渡寬度 −3→−60 |
|---|---|---|---|---|
| Butterworth(4, 24.239 Hz) | 75.357 Hz | 129.008 Hz | 51.118 Hz | 104.769 Hz |
| Chebyshev I(4, 0.1, 20 Hz) | 61.146 Hz | 104.183 Hz | **36.907 Hz（窄 27.8 %）** | **79.944 Hz（窄 23.7 %）** |

這才是 Chebyshev 的真正優勢：不是同一階、同一通帶標籤下某頻率多幾 dB 衰減，而是同一個 −3 dB 點下
過渡帶更窄。反過來，若固定同一個 20 Hz 通帶標籤比較停帶，100 Hz 處 $|H|$ 是 Chebyshev −58.45 dB
對 Butterworth −57.04 dB——Chebyshev 反而**差 1.40 dB**。

![練習 1：兩個面板。(a) Butterworth 的類比極點（藍圓，全部在 $\lvert s\rvert = 125.6637$ 上等角分布）與 Chebyshev I 極點（綠方，分布在 $\lvert s\rvert$ 為 99–145 的橢圓上，焦點在原點），橢圓以 $a = 86.9$、$b = 152.9$ rad/s 繪出；(b) 對數頻率軸上兩條響應，標出兩者 −3 dB 點 19.9882 Hz 與 24.2387 Hz，以及 0.1 dB 紋波上限與 1 個通帶極小值。](assets/solutions/sol07_chebyshev.png)

*Exercise 1 — two panels. (a) The Butterworth's analogue poles (blue circles, all at $\lvert s\rvert = 125.6637$ with equal angular spacing) against the Chebyshev I poles (green squares, spread over an ellipse of $\lvert s\rvert$ from 99 to 145 with its focus at the origin), drawn with the ellipse $a = 86.9$, $b = 152.9$ rad/s. (b) The two responses on a log frequency axis, marking the −3 dB points at 19.9882 and 24.2387 Hz, the 0.1 dB ripple ceiling and its single in-band minimum.*

### 為什麼是這個橢圓

把 $T_N(\Omega/\Omega_c)$ 用 $\cosh$ 恆等式寫出來時，極點的形式必然是 $-e^{\pm\mu}$ 乘上等角的相位，
而 $\cosh(\mu + j\theta) = \cosh\mu\cos\theta + j\sinh\mu\sin\theta$ 把「實部乘 $\cosh\mu$、虛部乘 $\sinh\mu$」
綁在一起，所以極點軌跡是一條半軸比為 $\cosh\mu : \sinh\mu$ 的橢圓。$\mu$ 越大橢圓越扁——紋波越大，
極點越靠近虛軸，這就是「紋波換過渡帶」的幾何來源。

### 陷阱

- $\varepsilon \neq 10^{-r_p/20}$。後者（0.988553）其實是紋波上限 $|H|$ 本身，$\varepsilon$ 要先開根號。
- 「分母係數大得多」不是紋波的代價。$N = 4$ 時只有 4.9 %；真正改變的是過渡帶形狀。
- 用 `cheby1(N, rp, Wn)` 時 $W_n$ 是**紋波界**，不是 −3 dB 點。要跟 Butterworth 比衰減，
  必須先把 Butterworth 的 $W_n$ 移到 Chebyshev 的 −3 dB 點。

### Method

Start from $|H|^2 = 1/(1 + \varepsilon^2 C_N^2(\Omega/\Omega_c))$. To make the maximum of $|H|$ — the ripple ceiling — equal $r_p = 0.1$ dB, we need $|\varepsilon| \le 1$ in the passband ($C_N = 1$ at DC), so

$$\varepsilon^2 = 10^{r_p/10} - 1,\qquad \varepsilon = \sqrt{10^{r_p/10}-1}$$

and not $10^{-r_p/20}$, which is the common slip. Then let $T_N(x) = \cos(N\arccos x)$ and
substitute the inverse `sinh` into it; that is what produces the poles:

$$s_k = -\Omega_p\,\sinh(\mu + j\theta_k),\qquad \mu = \frac{1}{N}\operatorname{asinh}\frac{1}{\varepsilon},\qquad \theta_k = \frac{2k+1}{2N}\pi$$

The separation of `cosh` from `sinh` is the origin of "the poles lie on an ellipse": divide
the real and imaginary parts by the semi-axes and they satisfy
$\left(\Re s/a\right)^2 + \left(\Im s/b\right)^2 = 1$. Finally apply the article's pre-warp and
the bilinear transform, unchanged.

### Measured results

$$\varepsilon = \sqrt{10^{0.1/10}-1} = 0.152620\qquad(\text{not } 10^{-0.1/20} = 0.988553)$$
$$\mu = \operatorname{asinh}(1/\varepsilon)/4 = 0.644680,\qquad \sinh\mu = 0.690274,\quad \cosh\mu = 1.215104$$

The ellipse focus is $\pm\sqrt{b^2 - a^2} = \pm 1.000000$, i.e. at the origin.

The pre-warp gives $\Omega_p = 2f_s\tan(\pi W_n/2) = 125.8293$ rad/s (against the unwarped
$2\pi f_c = 125.6637$, a ratio of 1.001318).

| $k$ | $\theta$ (deg) | $\Re s$ (rad/s) | $\Im s$ (rad/s) | $\left(\Re s/a\right)^2 + \left(\Im s/b\right)^2$ |
|---|---|---|---|---|
| −3 | −67.500 | −33.23862 | 141.25725 | 1.000000000 |
| −1 | −22.500 | −80.24513 | 58.51067 | 1.000000000 |
| 1 | 22.500 | −80.24513 | −58.51067 | 1.000000000 |
| 3 | 67.500 | −33.23862 | −141.25725 | 1.000000000 |

All four poles satisfy the ellipse equation to nine decimal places.

**Against `scipy.signal.cheby1(4, 0.1, 20, fs=1000)`:**

| Quantity | Largest difference |
|---|---|
| digital poles | **6.897e-14** |
| denominator coefficients $a$ | **8.882e-16** |
| numerator coefficients $b$ (after aligning the passband peak) | **1.808e-16** |
| $H$ over 0–500 Hz | **7.730e-12** |

Before alignment the numerator differs by an arbitrary scale: the passband peak reads 3.989e-09
against 1.000000.

**(a) The poles lie on an ellipse and are not equally spaced in angle:**

| Prototype | analogue poles $\|s\|$ (rad/s) | angles (deg) |
|---|---|---|
| Butterworth | 125.6637 × 4 (all equal) | −157.5, −112.5, 112.5, 157.5 |
| Chebyshev I | 99.3115, 99.3115, 145.1152, 145.1152 (**1.461×**) | −143.902, −103.241, 103.241, 143.902 |

**(b) Denominator coefficients against the same-order Butterworth:**

| | $a_1$ | $a_2$ | $a_3$ | $a_4$ | $\max\|a_k\|$ |
|---|---|---|---|---|---|
| Butterworth(4, 20 Hz) | −3.6717 | 5.068 | −3.116 | 0.7199 | 5.0680 |
| Chebyshev I(4, 0.1, 20 Hz) | −3.7584 | 5.3178 | −3.3565 | 0.7972 | **5.3178** |

The largest coefficient is only **4.9 %** bigger — the exercise's "much larger" overstates it.

**(c) What happens inside the passband both of them call "0–20 Hz":**

| Filter | 0–20 Hz minimum | maximum | variation | number of extrema |
|---|---|---|---|---|
| Butterworth | −3.0103 dB | +0.0000 dB | 3.0103 dB | 0 (0 min, 0 max) |
| Chebyshev I | −0.1000 dB | −0.0000 dB | 0.1000 dB | **3 (1 min, 2 max)** |

Butterworth's 3.01 dB is not ripple: it is the monotonic roll-off that its own −3 dB point
landing at the passband edge produces, since the response never turns back up. Chebyshev's
0.1 dB is the real ripple. Chebyshev's extremum count 3 = $N-1$: the minimum is at 14.15 Hz
(−0.1 dB), the maxima at 7.66 and 18.48 Hz (−1.92e-10, −5.68e-11 dB, exactly the ripple
ceiling). For an even order the DC lands on a minimum: $|H(0)| = 0.988553$, i.e. −0.100000 dB.

**(d) The −3 dB point, and why the two conventions must not be mixed:**

| Filter | −3 dB point | difference from the spec |
|---|---|---|
| Butterworth(4, 20 Hz) | 19.9882 Hz | −0.0118 Hz |
| Chebyshev I(4, 0.1 dB, 20 Hz) | **24.2387 Hz** | +4.2387 Hz |

The passband peak is −0.000000 dB, so "absolute −3 dB" and "3 dB below the peak" happen to
coincide here. Under the same "20 Hz" label, Chebyshev's −3 dB point sits **21.3 %** higher than
Butterworth's, because 20 Hz is the **ripple bound** rather than the half-power point. Chebyshev's
other attenuation points: −6 dB at 26.3608 Hz, −40 dB at 61.1459 Hz, −60 dB at 104.1828 Hz.

**The honest version of "spend ripple to buy stopband": compare at a matched −3 dB point.**

| Filter | −40 dB point | −60 dB point | transition −3→−40 | transition −3→−60 |
|---|---|---|---|---|
| Butterworth(4, 24.239 Hz) | 75.357 Hz | 129.008 Hz | 51.118 Hz | 104.769 Hz |
| Chebyshev I(4, 0.1, 20 Hz) | 61.146 Hz | 104.183 Hz | **36.907 Hz (27.8 % narrower)** | **79.944 Hz (23.7 % narrower)** |

That is Chebyshev's genuine advantage: at the same −3 dB point the transition band is narrower,
not a few dB more attenuation at some frequency at the same order and the same passband label.
In reverse, if the same 20 Hz passband label is fixed and the stopband is compared instead, at
100 Hz $|H|$ is Chebyshev −58.45 dB against Butterworth −57.04 dB — Chebyshev is **1.40 dB
worse**.

### Why this ellipse

When $T_N(\Omega/\Omega_c)$ is written out with the `cosh` identity, the poles necessarily take
the form $-e^{\pm\mu}$ times equally spaced phases, and
$\cosh(\mu + j\theta) = \cosh\mu\cos\theta + j\sinh\mu\sin\theta$ binds "real part times
$\cosh\mu$, imaginary part times $\sinh\mu$" together, so the pole locus is an ellipse with
semi-axis ratio $\cosh\mu : \sinh\mu$. The larger $\mu$ is, the flatter the ellipse — more ripple,
poles closer to the imaginary axis. This is the geometric source of "ripple in exchange for
transition width".

### Pitfalls

- $\varepsilon \neq 10^{-r_p/20}$. The latter (0.988553) is the ripple ceiling $|H|$ itself, so
  $\varepsilon$ has to be square-rooted first; $10^{-r_p/20}$ has already absorbed the squaring,
  which is why it comes out so close to 1.
- "The denominator coefficients are much larger" is not the price of ripple. At $N = 4$ it is
  only 4.9 %; what actually changes is the shape of the transition band.
- In `cheby1(N, rp, Wn)` the $W_n$ is the **ripple bound**, not the −3 dB point. To compare
  attenuation against Butterworth you must move Butterworth's $W_n$ to Chebyshev's −3 dB point
  first, or you are comparing two different passband definitions.

---

## 練習 2：ROC 決定系統

### 做法

取 $H(z) = 1/(1 - 0.5z^{-1})$，唯一極點在 $z = +0.5 > 0$。兩條路徑分開算：

1. **留數法**：$H(z) = N(z)/D(z)$，$N(z) = z$、$D(z) = z - 0.5$，留數 $r = N(p)/D'(p) = p/1$，所以
   $h[n] = r\,p^{\,n-1}u[n-1] + \delta[n]$。指數是 $n-1$ 而不是 $n$——這正是練習提醒的地方。
2. **$z^{-1}$ 負次方的長除法**：把 $1/(1 - 0.5z^{-1})$ 展開成 $z$ 的冪級數，得到內部 ROC 所需的反因果解。

再用 `lfilter` 對照因果版本，並檢查兩個候選是否滿足差分方程式 $h[n] - 0.5h[n-1] = \delta[n]$。

### 量測結果

**路徑 1（因果）：**

| $n$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| `lfilter` | 1 | 0.5 | 0.25 | 0.125 | 0.0625 | 0.03125 | 0.015625 |
| 留數 | 1 | 0.5 | 0.25 | 0.125 | 0.0625 | 0.03125 | 0.015625 |

40 個樣本上最大差異 **0.000e+00**。留數 $r = 0.500000$；若把 $p^{\,n-1}$ 誤寫成 $p^n$，
$h[1]$ 會變成 0.250000 而非 0.500000——整條序列平移一個樣本。

**路徑 2（反因果）：**

| $n$ | −1 | −2 | −3 | −4 | −5 | −6 |
|---|---|---|---|---|---|---|
| 正確：$-0.5^{-n}$ | −2 | −4 | −8 | −16 | −32 | −64 |
| 練習答案：$-(-0.5)^n$ | 2 | −4 | 8 | −16 | 32 | −64 |

差分方程式檢查 $h[n] - 0.5h[n-1] = \delta[n]$：

| $n$ | 練習答案 | 正確 |
|---|---|---|
| −1 | +1.0000 | −1.0000 |
| −2 | −2.0000 | −2.0000 |
| −3 | +4.0000 | −4.0000 |
| −4 | −8.0000 | −8.0000 |

**穩定性、因果性與 DTFT：**

| ROC | 包含單位圓？ | DTFT | $\|h\|$ 的行為 |
|---|---|---|---|
| $\|z\| > 0.5$（因果） | 是 | 存在 | $n \to +\infty$ 時衰減 |
| $\|z\| < 0.5$（反因果） | 否 | **不存在** | $n \to -\infty$ 時**增長**：2, 4, 8, 16, 32 |

反因果版本不是 BIBO 穩定，$\sum_n \|h[n]\|^2$ 發散。

**加上 $z = -1$ 的零點：$H_2(z) = (1 + z^{-1})/(1 - 0.5z^{-1})$**

| 量 | 值 |
|---|---|
| $\|H_2\|$ at 0 Hz（共振） | 4.000000（+12.0 dB） |
| $\|H_2\|$ at 180 Hz | 1.860028 |
| $\|H_2\|$ at Nyquist | 5.236e-06 = **−105.6 dB** |
| $\tau_g$ of $H_2$ over 20–480 Hz | 0.1673 … 1.4541 samples |
| $\tau_g$ of $H_1$ over 20–480 Hz | −0.3327 … 0.9541 samples |

最小相位要求**因果**、**穩定**、且每個零點嚴格在 $\lvert z\rvert < 1$ 內。$H_1$ 沒有有限零點，
所以它是最小相位：它的反系統 $1 - 0.5z^{-1}$ 是兩點 FIR，恆穩定。$H_2$ 的零點**在單位圓上**，
所以不是最小相位：反系統在 $z = -1$ 有極點，$\lvert z\rvert = 1.000000$ 恰好臨界穩定——
衝激響應 $(-1)^n u[n]$ 有界但不衰減，任何噪声都會讓反系統發散。反因果版本本來就不是因果系統，
「是否最小相位」這個詞對它不適用。

![練習 2：三個面板。(a) 同一張極零點圖（單位圓、$z = +0.5$ 的極點）上疊出兩個 ROC：綠色 $|z| > 0.5$ 與紅色 $|z| < 0.5$，並註明 ROC 不得包含極點；(b) 對數對稱縱軸上 $|h[n]|$，三條序列並排：因果解 $0.5^n u[n]$、正確的反因果解 $-0.5^{-n}u[-n-1]$ 與練習答案 $-(-0.5)^n u[-n-1]$（正負號交替，因此絕對值在負 $n$ 上跳動）；(c) 對數頻率軸上 $|H_2|$（綠）與 $|H_1|$（藍虛線），標出 DC 共振 4.000、Nyquist 零點 −105.6 dB 與各自的最小相位結論。](assets/solutions/sol07_roc.png)

*Exercise 2 — three panels. (a) One pole-zero plot (unit circle, pole at $z = +0.5$) with both ROCs drawn over it: green $|z| > 0.5$ and red $|z| < 0.5$, annotated that an ROC may not contain a pole. (b) $|h[n]|$ on a symmetric log axis with the three candidates side by side: the causal solution $0.5^n u[n]$, the correct anti-causal solution $-0.5^{-n}u[-n-1]$, and the exercise's $-(-0.5)^n u[-n-1]$ whose alternating signs make its magnitude jump about as $n$ goes negative. (c) $|H_2|$ (green) against $|H_1|$ (blue dashed) on a log frequency axis, marking the DC resonance at 4.000, the Nyquist null at −105.6 dB and the two minimum-phase verdicts.*

### 為什麼極零點圖相同、工程性質卻完全不同

極零點圖是 $H(z)$ 這個**有理函數**的資訊，收斂域是**數列**的資訊。同一個有理函數配上不同的 ROC，
就是不同的數列：$|z| > 0.5$ 給出因果、絕對可和、有 DTFT；$|z| < 0.5$ 給出反因果、發散、沒有 DTFT。
兩者的 DTFT 連「存在與否」都不同，因此相位在數學上根本無從比較。反過來說，任何只依賴極零點圖
的判斷（最小相位、有沒有共振、零點在不在單位圓上）都必須先問 ROC 是哪一條。

### 陷阱

- 留數的指數是 $n-1$，而且要加上 $N(z)/D(z)$ 的直接項 $\delta[n]$，否則 $h[0]$ 會錯。
- 練習答案的 $-(-0.5)^n$ 把極點搬到了 $z = -0.5$。核對方法很便宜：代進差分方程式看
  $h[-1] - 0.5h[-2]$ 是否等於 1。
- 「單位圓上的零點」是邊界情況：反系統臨界穩定但不衰減，不是穩定。

### Method

Take $H(z) = 1/(1 - 0.5z^{-1})$, whose only pole sits at $z = +0.5 > 0$. Compute the two routes
separately:

1. **Residue method**: $H(z) = N(z)/D(z)$ with $N(z) = z$, $D(z) = z - 0.5$, residue
   $r = N(p)/D'(p) = p/1$, so $h[n] = r\,p^{\,n-1}u[n-1] + \delta[n]$. The exponent is $n-1$ and
   not $n$ — exactly what the exercise warns about.
2. **Long division in negative powers of $z^{-1}$**: expand $1/(1 - 0.5z^{-1})$ into a power
   series in $z$, which gives the anti-causal solution needed for the interior ROC.

Then check the causal version against `lfilter`, and verify that both candidates satisfy the
difference equation $h[n] - 0.5h[n-1] = \delta[n]$.

### Measured results

**Route 1 (causal):**

| $n$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| `lfilter` | 1 | 0.5 | 0.25 | 0.125 | 0.0625 | 0.03125 | 0.015625 |
| residue | 1 | 0.5 | 0.25 | 0.125 | 0.0625 | 0.03125 | 0.015625 |

Largest difference over 40 samples: **0.000e+00**. The residue is $r = 0.500000$; writing
$p^{\,n-1}$ as $p^n$ by mistake turns $h[1]$ into 0.250000 instead of 0.500000 — the whole
sequence shifts by one sample.

**Route 2 (anti-causal):**

| $n$ | −1 | −2 | −3 | −4 | −5 | −6 |
|---|---|---|---|---|---|---|
| correct: $-0.5^{-n}$ | −2 | −4 | −8 | −16 | −32 | −64 |
| exercise's answer: $-(-0.5)^n$ | 2 | −4 | 8 | −16 | 32 | −64 |

Difference-equation check of $h[n] - 0.5h[n-1] = \delta[n]$:

| $n$ | exercise's answer | correct |
|---|---|---|
| −1 | +1.0000 | −1.0000 |
| −2 | −2.0000 | −2.0000 |
| −3 | +4.0000 | −4.0000 |
| −4 | −8.0000 | −8.0000 |

**Stability, causality and the DTFT:**

| ROC | contains the unit circle? | DTFT | behaviour of $\|h\|$ |
|---|---|---|---|
| $\|z\| > 0.5$ (causal) | yes | exists | decays as $n \to +\infty$ |
| $\|z\| < 0.5$ (anti-causal) | no | **does not exist** | **grows** as $n \to -\infty$: 2, 4, 8, 16, 32 |

The anti-causal version is not BIBO stable: $\sum_n \|h[n]\|^2$ diverges.

**Adding the zero at $z = -1$: $H_2(z) = (1 + z^{-1})/(1 - 0.5z^{-1})$**

| Quantity | Value |
|---|---|
| $\|H_2\|$ at 0 Hz (resonance) | 4.000000 (+12.0 dB) |
| $\|H_2\|$ at 180 Hz | 1.860028 |
| $\|H_2\|$ at Nyquist | 5.236e-06 = **−105.6 dB** |
| $\tau_g$ of $H_2$ over 20–480 Hz | 0.1673 … 1.4541 samples |
| $\tau_g$ of $H_1$ over 20–480 Hz | −0.3327 … 0.9541 samples |

Minimum phase requires **causality**, **stability**, and every zero strictly inside
$\lvert z\rvert < 1$. $H_1$ has no finite zeros, so it is minimum phase: its inverse system
$1 - 0.5z^{-1}$ is a two-tap FIR and is unconditionally stable. $H_2$'s zero is **on the unit
circle**, so it is not minimum phase: the inverse system has a pole at $z = -1$ with
$\lvert z\rvert = 1.000000$, exactly marginally stable — the impulse response $(-1)^n u[n]$
is bounded but does not decay, so any noise makes the inverse diverge. The anti-causal version
was never causal to begin with, so the phrase "minimum phase" does not apply to it.

### Why the pole-zero plot is identical while the engineering properties are not

The pole-zero plot is information about $H(z)$ as a **rational function**; the region of
convergence is information about the **sequence**. The same rational function with a different
ROC is a different sequence: $|z| > 0.5$ gives a causal, absolutely summable sequence with a
DTFT; $|z| < 0.5$ gives an anti-causal, divergent one without. The two even differ in *whether*
a DTFT exists, so their phases cannot be compared mathematically in the first place. In the
other direction, any judgement that depends only on the pole-zero plot (minimum phase, whether
there is a resonance, whether a zero is on the unit circle) has to ask which ROC is in force
first.

### Pitfalls

- The residue carries the exponent $n-1$, and the direct term $\delta[n]$ contributed by
  $N(z)/D(z)$ has to be added on top of it, or $h[0]$ comes out wrong; each of the two mistakes
  on its own is enough to give a sequence that looks entirely plausible.
- The exercise's $-(-0.5)^n$ moves the pole to $z = -0.5$. Checking is cheap: substitute into
  the difference equation and see whether $h[-1] - 0.5h[-2]$ equals 1.
- "A zero on the unit circle" is the boundary case: the inverse system is marginally stable but
  does not decay, which is not stability.

---

## 練習 3：推翻相位穿越次數的「預測式」

### 做法

對 $N = 1, 2, 3, 4, 6, 8$ 各算一次 `freqz(..., worN=8192, fs=1000)`，數相鄰取樣點之間
**原始**相位跳變超過 180° 的次數（不做 `unwrap`）。猜測式是 $\lfloor (N-1)/2 \rfloor$。
然後把同一組過濾器加上幅度門檻（例如 $|H| > -40$ dB）再數一次，看跳變究竟發生在哪裡，
並用 $\tau_g(\omega)$ 檢查那些頻率。最後對 `firwin(65, 20, fs=1000)` 重複同一個實驗。

### 量測結果

| 濾波器 | 猜測 | 原始跳變 | $> -20$ dB | $> -40$ dB | $> -60$ dB | 淨掃描 (deg) |
|---|---|---|---|---|---|---|
| butter N=1 | 0 | 0 | 0 | 0 | 0 | −90.0 |
| butter N=2 | 0 | 0 | 0 | 0 | 0 | −180.0 |
| butter N=3 | 1 | 1 | 1 | 1 | 1 | −270.0 |
| butter N=4 | 1 | 1 | 1 | 1 | 1 | −360.0 |
| butter N=6 | 2 | **4** | 1 | 1 | 1 | −720.0 |
| butter N=8 | 3 | **22** | 1 | 2 | 2 | −900.0 |

練習量到的序列 **0、0、1、1、4、22** 完全重現；猜測 $\lfloor (N-1)/2 \rfloor = 0, 0, 1, 1, 2, 3$
在 $N \le 4$ 成立，從 $N = 6$ 起失效。

**跳變究竟在哪裡：**

- $N = 6$：4 次跳變在 14.83、499.15、499.27、499.33 Hz。
- $N = 8$：22 次跳變中 **20 次在 400 Hz 以上**（該區 $|H|$ 最大只有 −240.0 dB），
  只有 2 次在 100 Hz 以下：11.66 與 34.06 Hz。

所以大部分跳變**不在截止頻率附近**，而是發生在 $|H|$ 已經塌成捨去誤差的頻段，此時
`np.angle` 對一個極小的複數取角度，得到的就是數值雜訊。

**該處的 $\tau_g$ 確實極端：**

| 量 | 值 |
|---|---|
| `butter(8, 20 Hz)` 的 $\tau_g$，11–200 Hz | 0.47 … **74.21** samples，峰值在 19.30 Hz |
| 同上，400–499 Hz（響應已 −240 dB） | −1774.8 … 0.2 samples |
| 兩個低頻跳變處的 $\tau_g$ | **47.3** 與 **16.4** samples（300 Hz 只有 0.2） |

**FIR 對照 `firwin(65, 20, fs=1000)`（相對次數 $M-1 = 64$）：**

| 量 | 值 |
|---|---|
| 原始跳變 | **59**（練習的數字） |
| 限制在 $|H| > -40$ dB | **1** |
| 猜測 $\lfloor 64/2 \rfloor$ | 32 |
| $\tau_g$，5–500 Hz | **32.0000 到 32.0000 samples，常數，等於 $(M-1)/2 = 32.0$** |
| $\|H\|$ 在 50 / 200 Hz / Nyquist | −56.4 / −83.7 / −63.4 dB |

解纏後的相位因此是精確線性的——練習說「同樣是相位非單調造成的」對這個濾波器是**錯的**。
這 59 次是停帶的捨去誤差。

**為什麼第三篇的群延遲不可能是「$-d\phi/d\omega$ 的平均值」**

| 頻率 | 5 Hz | 20 Hz | 45 Hz |
|---|---|---|---|
| $\tau_g$ (samples) | 21.35 | 29.49 | 4.57 |

三者最大／最小比 **6.46x**。在整個 5–45 Hz 帶上 $\tau_g$ 從 4.58 到 31.17 samples，
平均 17.65——這個平均**哪一個都不接近**（最接近的 21.35 也差 3.69）。
相位是群延遲的**積分** $\phi(\omega) = -\int_0^\omega \tau_g(u)\,du$，不是它的平均；
單一常數無法重建一個函數：用 17.65 samples 代替 $\tau_g(f)$ 會讓 5 Hz 誤差 **3.69 samples**、
45 Hz 誤差 **13.09 samples**（在 1000 Hz 下 13.1 ms）。

第六篇 ECG 的帶通在 5–40 Hz 上 $\tau_g$ 跨越 2.49 samples，殘餘的 **5 個樣本（13.9 ms）**
R 峰誤差正是這個非線性的直接後果：一個固定平移只能對齊一個頻率，QRS 內其餘每個頻率都被
$\tau_g(f) - \tau_g(f_0)$ 留了下来。

為了讓結論不建立在對 SciPy 的信任上，本解答另外實作了自己的 `group_delay_zpk`（用零極點的
留數形式，直接寫 $\tau_g = -\operatorname{Im}\{jz[\sum_k (z - z_k)^{-1} - \sum_m (z - p_m)^{-1}]\}$），
並與 `scipy.signal.group_delay` 對拍：

| 頻率 | 5 Hz | 20 Hz | 45 Hz |
|---|---|---|---|
| SciPy | 21.346940 | 29.485540 | 4.565388 |
| 本解答 | 21.346940 | 29.485540 | 4.565388 |

最大差異 **6.790e-11 samples**。用 SciPy 自己的版本時會印出近奇點警告（直接型分母小於 $10\epsilon$），
這也是自己算一份的理由之一。

![練習 3：三個面板。(a) 原始相位跳變次數（紅，題目的計數）與限制在 $|H| > -40$ dB 的次數（綠）對 Butterworth 階數，並畫出猜測 $\lfloor (N-1)/2\rfloor$（藍虛線）；(b) 11–200 Hz 上 `butter(8, 20 Hz)` 的原始相位（淺藍）與解纏相位（橘），疊上 $\tau_g$（綠，右軸），標出 22 次跳變中在 200 Hz 以下的 2 個；(c) `firwin(65, 20 Hz)` 的原始相位在整個 0–500 Hz 上劇烈跳動 59 次，而解纏相位精確線性、$\tau_g$ 恆為 32.0000 = $(M-1)/2$。](assets/solutions/sol07_phase.png)

*Exercise 3 — three panels. (a) The raw-phase crossing count (red, the exercise's count) and the same count restricted to $|H| > -40$ dB (green) against Butterworth order, with the guess $\lfloor (N-1)/2\rfloor$ overlaid (blue dashed). (b) The raw phase of `butter(8, 20 Hz)` (light blue) against its unwrapped phase (orange) over 11–200 Hz, with $\tau_g$ on the right axis (green), marking the 2 of the 22 crossings that sit below 200 Hz. (c) The raw phase of `firwin(65, 20 Hz)` jumping 59 times across 0–500 Hz while its unwrapped phase is exactly linear and $\tau_g$ is pinned at 32.0000 = $(M-1)/2$.*

### 為什麼「穿越次數」不是濾波器的性質

原始相位的 ±180° 邊界是 `np.angle` 回傳值的**表示方式**決定的：它被限制在 $(-\pi, \pi]$，
而 `angle` 對一個模長接近零的複數會回傳由最後幾個位元決定的角度。於是「跳變次數」是
**取樣格點、雜訊與程式語言實作的函數**，不是濾波器的函數——$N = 8$ 有 22 次、$N = 6$ 有 4 次，
這種階數之間的不規則跳動本身就證明了這點。真正可預測的量是 $\tau_g$：它是解析函數，
由極零點唯一決定，而且**積分**之後才是相位。

### 陷阱

- 「相位非單調」在這裡是誤判。線性相位 FIR 的 $\tau_g$ 是常數，相位嚴格單調，跳變全是雜訊。
- 只數跳變而不看該處的 $|H|$，等於把雜訊當成物理。門檻化到 $|H| > -40$ dB 之後，
  22 變 2、59 變 1，才看得到真正跟截止邊界有關的那一個。
- 用「相位平均值」代替 $\tau_g(\omega)$ 做群延遲補償，等於拿一個常數去擬合一個跨度 6.46x 的函數；
  在 ECG 上這就是 13.9 ms。

### Method

For $N = 1, 2, 3, 4, 6, 8$ compute `freqz(..., worN=8192, fs=1000)` once each and count how often
the **raw** phase jumps by more than 180° between adjacent samples (no `unwrap` applied). The
guess being tested is $\lfloor (N-1)/2 \rfloor$. Then apply a magnitude threshold to the same
set of filters (say $|H| > -40$ dB) and count again, to see where the jumps actually occur, and
inspect $\tau_g(\omega)$ at those frequencies. Finally repeat the whole experiment for
`firwin(65, 20, fs=1000)`, where the answer is already known analytically.

### Measured results

| Filter | guess | raw jumps | $> -20$ dB | $> -40$ dB | $> -60$ dB | net sweep (deg) |
|---|---|---|---|---|---|---|
| butter N=1 | 0 | 0 | 0 | 0 | 0 | −90.0 |
| butter N=2 | 0 | 0 | 0 | 0 | 0 | −180.0 |
| butter N=3 | 1 | 1 | 1 | 1 | 1 | −270.0 |
| butter N=4 | 1 | 1 | 1 | 1 | 1 | −360.0 |
| butter N=6 | 2 | **4** | 1 | 1 | 1 | −720.0 |
| butter N=8 | 3 | **22** | 1 | 2 | 2 | −900.0 |

The exercise's measured sequence **0, 0, 1, 1, 4, 22** reproduces exactly; the guess
$\lfloor (N-1)/2 \rfloor = 0, 0, 1, 1, 2, 3$ holds up to $N \le 4$ and fails from $N = 6$ on.

**Where the jumps actually are:**

- $N = 6$: the 4 jumps are at 14.83, 499.15, 499.27, 499.33 Hz.
- $N = 8$: **20 of the 22 jumps are above 400 Hz** (where $|H|$ reaches at most −240.0 dB);
  only 2 are below 100 Hz: 11.66 and 34.06 Hz.

So most jumps are **not near the cutoff**; they occur in the band where $|H|$ has already
collapsed into rounding error, and there `np.angle` takes the angle of a very small complex
number — which is numerical noise.

**$\tau_g$ at those frequencies is indeed extreme:**

| Quantity | Value |
|---|---|
| $\tau_g$ of `butter(8, 20 Hz)`, 11–200 Hz | 0.47 … **74.21** samples, peaking at 19.30 Hz |
| same, 400–499 Hz (response already −240 dB) | −1774.8 … 0.2 samples |
| $\tau_g$ at the two low-frequency jumps | **47.3** and **16.4** samples (only 0.2 at 300 Hz) |

**FIR control `firwin(65, 20, fs=1000)` (relative order $M-1 = 64$):**

| Quantity | Value |
|---|---|
| raw jumps | **59** (the exercise's number) |
| restricted to $|H| > -40$ dB | **1** |
| guess $\lfloor 64/2 \rfloor$ | 32 |
| $\tau_g$, 5–500 Hz | **32.0000 to 32.0000 samples, constant, equal to $(M-1)/2 = 32.0$** |
| $\|H\|$ at 50 / 200 Hz / Nyquist | −56.4 / −83.7 / −63.4 dB |

The unwrapped phase is therefore exactly linear — the exercise's "also caused by the phase being
non-monotone" is **wrong** for this filter. Those 59 crossings are stopband round-off.

**Why article 3's group delay cannot possibly be "the average of $-d\phi/d\omega$"**

| Frequency | 5 Hz | 20 Hz | 45 Hz |
|---|---|---|---|
| $\tau_g$ (samples) | 21.35 | 29.49 | 4.57 |

The largest/smallest ratio of the three is **6.46x**. Over the whole 5–45 Hz band $\tau_g$ runs
from 4.58 to 31.17 samples with a mean of 17.65 — and that mean is **close to none of them**
(the nearest, 21.35, is still 3.69 away). Phase is the **integral** of group delay,
$\phi(\omega) = -\int_0^\omega \tau_g(u)\,du$, not its average, so a single constant cannot
reconstruct a function and none of the three measured values approximates any other one.
Substituting 17.65 samples for $\tau_g(f)$ leaves a **3.69 sample** error at 5 Hz and a
**13.09 sample** error at 45 Hz, which is 13.1 ms at 1000 Hz.

Article 06's bandpass spans 2.49 samples of $\tau_g$ over 5–40 Hz, and the residual
**5 samples (13.9 ms)** of R-peak error is the direct consequence of that non-linearity: a fixed
shift can align one frequency only, and every other frequency inside the QRS is left with
$\tau_g(f) - \tau_g(f_0)$.

So that the conclusion does not rest on trusting SciPy, this solution also implements its own
`group_delay_zpk` (the residue form in terms of zeros and poles, writing
$\tau_g = -\operatorname{Im}\{jz[\sum_k (z - z_k)^{-1} - \sum_m (z - p_m)^{-1}]\}$ directly) and
cross-checks it against `scipy.signal.group_delay`:

| Frequency | 5 Hz | 20 Hz | 45 Hz |
|---|---|---|---|
| SciPy | 21.346940 | 29.485540 | 4.565388 |
| this solution | 21.346940 | 29.485540 | 4.565388 |

Largest difference **6.790e-11 samples**. SciPy's own version prints a near-singularity warning
(the direct-form denominator falls below $10\epsilon$), which is one more reason to compute it
here.

### Why the crossing count is not a property of the filter

The ±180° boundary of the raw phase is decided by how `np.angle` **represents** its return value:
it is confined to $(-\pi, \pi]$, and for a complex number with near-zero modulus `angle` returns
an angle determined by the last few bits. So the "number of jumps" is a function of the **sampling
grid, the noise and the language implementation** — not of the filter. The irregular jump between
orders proves it by itself: $N = 8$ has 22, $N = 6$ has 4. The genuinely predictable quantity is
$\tau_g$: it is an analytic function, uniquely determined by the zeros and poles, and it is the
phase only **after** being integrated.

### Pitfalls

- "The phase is non-monotone" is a misdiagnosis here. A linear-phase FIR has constant $\tau_g$
  and a strictly monotone phase, so every jump is noise.
- Counting jumps without looking at $|H|$ there treats noise as physics. Once the count is
  thresholded to $|H| > -40$ dB, 22 becomes 2 and 59 becomes 1, and only the one genuinely
  tied to the cutoff edge survives.
- Compensating group delay with a "phase average" instead of $\tau_g(\omega)$ means fitting a
  constant to a function spanning 6.46x; on the ECG that is 13.9 ms.

---

## 小結

| 量 | 關係 | 實測 |
|---|---|---|
| Chebyshev 的 $\varepsilon$ | $\sqrt{10^{r_p/10}-1}$ | **0.152620**（不是 0.988553） |
| 橢圓半軸 / 焦點 | $\sinh\mu : \cosh\mu$ | 0.690274 : 1.215104 → 焦點 $\pm 1.000000$ |
| 手推極點 vs `cheby1(4, 0.1, 20, fs=1000)` | 數位極點 / $a$ / $H$ | 6.897e-14 / 8.882e-16 / **7.730e-12** |
| 橢圓方程式殘差 | 四個極點 | **1.000000000** |
| Butterworth vs Chebyshev 的 $\lvert s\rvert$ | 分布 | 全等 125.6637 vs 99.3115–145.1152（**1.461×**） |
| 分母最大係數 | Chebyshev vs Butterworth | 5.3178 vs 5.0680（**4.9 %**，非「much larger」） |
| 通帶內起伏 | Butterworth / Chebyshev | 3.0103 dB（0 極值）/ 0.1000 dB（**3 極值**） |
| −3 dB 點 | Chebyshev 的 $f_c$ 是紋波界 | 19.9882 Hz vs **24.2387 Hz**（高 21.3 %） |
| 過渡寬度 −3→−40 dB（對齊 −3 dB 點） | Chebyshev vs Butterworth | 36.907 vs 51.118 Hz（**窄 27.8 %**） |
| 過渡寬度 −3→−60 dB（對齊 −3 dB 點） | 同上 | 79.944 vs 104.769 Hz（**窄 23.7 %**） |
| 同一 20 Hz 標籤下 100 Hz 的 $\|H\|$ | Chebyshev vs Butterworth | −58.45 vs −57.04 dB（**差 1.40 dB**） |
| 因果解 vs `lfilter` | 留數法 $h[n] = r\,p^{n-1}$ | 40 樣本上最大差 **0.000e+00** |
| 反因果解 | $-0.5^{-n}u[-n-1]$ | −2, −4, −8, −16, −32（**無交替正負**） |
| 練習的 $-(-0.5)^n$ | 差分方程式 $n = -1$ | +1.0000 vs 正確 −1.0000 |
| 內部 ROC 的 DTFT / 穩定性 | 單位圓是否被包含 | **不存在 / 不穩定**（$\|h\|$ 增長到 32） |
| $H_2$ 的 Nyquist | 零點在單位圓上 | 5.236e-06 = **−105.6 dB**，反系統臨界穩定 |
| 原始跳變計數 | 猜測 $\lfloor (N-1)/2\rfloor$ | 0, 0, 1, 1, 4, 22 → **0, 0, 1, 1, 2, 3** |
| $N = 8$ 的 22 次跳變位置 | 400 Hz 以上 | **20 次**（該區 $\|H\| \le$ −240.0 dB） |
| `butter(8)` 的 $\tau_g$ | 11–200 Hz | 0.47 … **74.21**（峰值 19.30 Hz） |
| `firwin(65)` 的 $\tau_g$ | 5–500 Hz | **32.0000 常數** = $(M-1)/2$ |
| `firwin(65)` 的跳變 | 原始 / 門檻化 | **59 / 1**（猜測 32） |
| 第三篇的 $\tau_g(5, 20, 45$ Hz$)$ | 最大／最小 | 21.35, 29.49, 4.57 → **6.46x** |
| 用平均值 17.65 代替 $\tau_g(f)$ | 定位誤差 | 5 Hz 差 **3.69**、45 Hz 差 **13.09** samples |

## Takeaways

| Quantity | Relation | Measured |
|---|---|---|
| Chebyshev $\varepsilon$ | $\sqrt{10^{r_p/10}-1}$ | **0.152620** (not 0.988553) |
| Ellipse semi-axes / foci | $\sinh\mu : \cosh\mu$ | 0.690274 : 1.215104 → foci $\pm 1.000000$ |
| Hand-derived poles vs `cheby1(4, 0.1, 20, fs=1000)` | digital poles / $a$ / $H$ | 6.897e-14 / 8.882e-16 / **7.730e-12** |
| Ellipse-equation residual | the four poles | **1.000000000** |
| $\lvert s\rvert$ of Butterworth vs Chebyshev | distribution | identical 125.6637 vs 99.3115–145.1152 (**1.461×**) |
| Largest denominator coefficient | Chebyshev vs Butterworth | 5.3178 vs 5.0680 (**4.9 %**, not "much larger") |
| Passband ripple | Butterworth / Chebyshev | 3.0103 dB (0 extrema) / 0.1000 dB (**3 extrema**) |
| −3 dB point | Chebyshev's $f_c$ is the ripple bound | 19.9882 Hz vs **24.2387 Hz** (21.3 % higher) |
| Transition width −3→−40 dB (aligned at −3 dB) | Chebyshev vs Butterworth | 36.907 vs 51.118 Hz (**27.8 % narrower**) |
| Transition width −3→−60 dB (aligned at −3 dB) | same | 79.944 vs 104.769 Hz (**23.7 % narrower**) |
| $\lvert H\rvert$ at 100 Hz under the same 20 Hz label | Chebyshev vs Butterworth | −58.45 vs −57.04 dB (**1.40 dB apart**) |
| Causal solution vs `lfilter` | residue method $h[n] = r\,p^{n-1}$ | max difference over 40 samples **0.000e+00** |
| Anti-causal solution | $-0.5^{-n}u[-n-1]$ | −2, −4, −8, −16, −32 (**no alternating sign**) |
| The exercise's $-(-0.5)^n$ | difference equation at $n = -1$ | +1.0000 vs the correct −1.0000 |
| DTFT / stability of the interior ROC | whether the unit circle is enclosed | **nonexistent / unstable** ($\lVert h\rVert$ grows to 32) |
| $H_2$ at Nyquist | zeros on the unit circle | 5.236e-06 = **−105.6 dB**, the inverse system is marginally stable |
| Raw transition count | guess $\lfloor (N-1)/2\rfloor$ | 0, 0, 1, 1, 4, 22 → **0, 0, 1, 1, 2, 3** |
| Where the 22 transitions sit for $N = 8$ | above 400 Hz | **20 of them** (that region has $\lvert H\rvert \le$ −240.0 dB) |
| $\tau_g$ of `butter(8)` | 11–200 Hz | 0.47 … **74.21** (peak at 19.30 Hz) |
| $\tau_g$ of `firwin(65)` | 5–500 Hz | **32.0000 constant** = $(M-1)/2$ |
| Transitions of `firwin(65)` | raw / thresholded | **59 / 1** (guess was 32) |
| $\tau_g(5, 20, 45$ Hz$)$ from article 03 | max / min | 21.35, 29.49, 4.57 → **6.46x** |
| Substituting the mean 17.65 for $\tau_g(f)$ | localisation error | 3.69 off at 5 Hz, 13.09 off at 45 Hz (samples) |

## Three problems to report

1. **Exercise 1's "the denominator coefficients are much larger" does not hold**: the largest coefficient is
   only 4.9 % larger (5.3178 vs 5.0680). And under the same 20 Hz passband label, Chebyshev is actually
   **1.40 dB worse** in the stopband at 100 Hz. What the ripple buys is a **transition band 27.8 % narrower
   once the −3 dB points are aligned**, not a few more dB at some single frequency.
2. **Exercise 2's anti-causal answer $h[n] = -(-0.5)^n u[-n-1]$ has the wrong sign.** The pole is at
   $z = +0.5$, so the correct answer is $-0.5^{-n}u[-n-1] = -2, -4, -8, \dots$; the exercise's answer
   moves the pole to $z = -0.5$. Substituting into $h[n] - 0.5h[n-1] = \delta[n]$ shows it
   ($n = -1$ gives +1 rather than −1).
3. **Exercise 3's mechanistic explanation does not hold for FIR filters**: the $\tau_g$ of
   `firwin(65, 20, fs=1000)` is constantly 32.0000 samples, with $\phi$ exactly linear and the phase
   monotonic. Those 59 transitions are stopband truncation error at $\lvert H\rvert \le -56.4$ dB, not a
   non-monotonic phase. The raw transition count is **a function of the sample grid and of how `angle`
   is implemented**, not a property of the filter.

## Next

- Back to [article 07](../curriculum/02_advanced/07-z-transform.md)
- Continue to [article 08 solutions](08_solutions.md)
