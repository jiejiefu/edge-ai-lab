---
title_en: "Filtering and Convolution: Exercise Solutions (Part 3)"
title: "濾波與卷積：練習解答（系列第三篇）"
author: "Signal Processing Team"
date: "2026-05-18"
layout: article
tags:
  - signal-processing
  - exercises
  - linear-phase
  - group-delay
  - convolution
---

> **← [系列目錄](README.md) | [下一篇：第四篇解答 →](04_solutions.md)**

> **← [Series index](README.md) | [Next: Part 4 solutions →](04_solutions.md)**


本篇是[第三篇正文](../curriculum/02_advanced/03-convolution.md)三道練習的完整解答。每一道都附上可直接執行的
程式碼（`solutions/03_solutions_demo.py`），程式會印出本文件引用的每一個數字。

Runnable code: `python3.10 solutions/03_solutions_demo.py`

> This is the full worked solution to the three exercises in
> [article 03](../curriculum/02_advanced/03-convolution.md). Every number quoted below is
> printed by the companion script.

---

## 練習 1：驗證線性相位的充要條件

### 做法

取正文用的 257 抽頭窗函數法低通（截止 20 Hz、$f_s = 1000$ Hz），$M = 257$，峰位抽頭
$\max\lvert h\rvert = 0.039911$ 在 $n = 128$。題目要求的 $+0.01$ 因此是**峰位抽頭的
25.1%**，不是一個小擾動。端點 $h[0] = h[M-1] = -7.307\times10^{-5}$，對稱到 $0$。

每個群延遲都量兩次：一次在正文用的八個頻率上（1–400 Hz），一次在密集取樣的通帶 1–20 Hz 上。
分開量是必要的，原因見「陷阱」。

### 量測結果

| 濾波器 | 8 點 1–400 Hz 平均 / 起伏 | 密集 1–20 Hz 通帶 峰對峰 | 密集 1–400 Hz 峰對峰 |
|---|---|---|---|
| 對稱 $h$（正文用的） | 128.0000 / **2.044e-10** | 7.674e-13 | 1.526e-05 |
| 破壞對稱 $h[M-1] \mathrel{+}= 0.01$ | 190.7334 / 1.324e+02 | **4.114** | 3.667e+02 |
| 恢復對稱（兩端各 $+$0.01） | 128.0000 / 5.429e-12 | 7.248e-13 | 1.144e-07 |

正文印的是 $2.0\times10^{-10}$ samples 的起伏，本程式在同一組八個頻率上量到 **2.044e-10**，
兩份文件一致。

破壞對稱之後，通帶群延遲不再是常數：**峰對峰 4.114 samples**（rms 1.021），也就是在 128
samples 的額定延遲上有 **3.2% 的漲落**。這是真正的、物理上的損害。

### 「滾動係數」的實測結果

題目說「把係數整體平移（roll）數個樣本，觀察平坦性如何恢復」。實測之後，**這一步不會恢復
平坦性**，而且原因值得說清楚：

| 操作 | 平均延遲 (samples) | 通帶峰對峰 |
|---|---|---|
| `np.roll(h_broken, +1)` | 129.141 | 4.0287 |
| `np.roll(h_broken, +4)` | 132.139 | 3.9686 |
| `np.roll(h_broken, +8)` | 136.145 | 4.1238 |
| `np.roll(h_broken, +16)` | 144.167 | 4.3748 |
| `np.roll(h_symmetric, +1)` | 128.998 | 0.0594 |
| `np.roll(h_symmetric, +8)` | 136.002 | 0.0590 |
| 純延遲 1 sample（前面補 0） | 128.999 | **0.0298** |
| 純延遲 8 samples（前面補 0） | 135.998 | **0.0429** |

三件事：

1. 循環滾動破壞了對稱的濾波器之後，**對稱的濾波器也會被循環滾動破壞**：單滾 1 個樣本
   就注入 **0.059 samples** 的漲落。因為繞回索引 0 的那些抽頭，把峰值的鏡像伙伴挪走了，
   係數不再關於 $(M-1)/2$ 對稱。
2. 真正能「整條平移而不加漲落」的是**純因果延遲**（前面補零）：+1 sample 給出
   **128.999 samples**、峰對峰 **0.0298**。
3. 恢復對稱最乾淨的方式是**移動數值而不是位置**：兩端抽頭各加 0.01 之後，$\sum h$ 從
   1.000000 變成 **1.020000**（DC 增益 +0.1720 dB），但群延遲回到精確的 **128.000 samples**、
   起伏 **5.429e-12**。

### 為什麼是對齊而不是數值

因果 FIR 為線性相位的充要條件是係數關於 $(M-1)/2$ 鏡像對稱（反對稱給 II 型）：

$$
H(e^{j\omega}) = e^{-j\omega (M-1)/2}\,A(\omega), \qquad A(\omega) \in \mathbb{R}
$$

其中 $A$ 是實數偶函數。相位 $\angle H = -\omega (M-1)/2 + \arg A$，而 $\arg A$ 只取
$0$ 或 $\pi$（常數），所以

$$
\tau_g(\omega) = -\frac{d}{d\omega}\angle H = \frac{M-1}{2} \quad \text{對所有 } \omega
$$

這裡 $A$ 是實數這件事**只由係數的排列決定**，與係數的大小無關。所以：

- 打亂排列（`np.roll`）→ $A$ 變複數 → 相位不再是 $\omega$ 的線性函數 → 線性相位消失。
- 整體平移（乘上 $e^{-j\omega r}$）→ $A$ 完全不變 → 群延遲整條加上 $r$，平坦性不變。

題目結論「線性相位取決於係數的**對齊**而非其數值」是對的，但示範的操作要換成「兩端各加
0.01」或「前面補零」；`np.roll` 是反例。

### 陷阱

**在阻帶裡量群延遲會得到垃圾數字。** 破壞對稱之後，1–400 Hz 的峰對峰是 366.7 samples，
聽起來很嚇人——但兩個極值分別落在 20.6 Hz（$|H| = -25.2$ dB）與 26.1 Hz（$|H| = -40.4$ dB），
都在陷波裡。一個幅度只有 -40 dB 的量，它的相位基本上是數值雜訊，微分之後自然是幾百個
samples。**群延遲只在 $|H|$ 接近最大值的頻率上才有意義**。真正該報的數字是通帶的
4.114 samples。

**$\sum h$ 變了不代表濾波器變了。** 恢復對稱的那一版 DC 增益是 1.02 而非 1.00，但群延遲
一個樣本都沒變。若只看「響應變了」會誤以為線性相位被破壞。

![練習 1：破壞與恢復線性相位。左圖為 1–20 Hz 通帶的群延遲，對稱濾波器與重新對稱化的濾波器都平在 128.000 samples，壞掉的那條有 4.11 samples 的漲落；右圖為壞掉濾波器的幅頻響應，兩個極值所在的頻率以圓點標出，落在 20–26 Hz 的陷波裡。](assets/solutions/sol03_linear_phase.png)

*Exercise 1 — breaking and restoring linear phase. (a) Group delay across the 1–20 Hz passband: both the symmetric filter and the re-symmetrised one sit flat at 128.000 samples, while the broken one ripples by 4.11 samples. (b) The broken filter's magnitude response, with the two frequencies that produced the extreme group delays marked — they fall inside the notch.*

### Method

Take the article's own 257-tap window-method low-pass (cutoff 20 Hz, $f_s = 1000$ Hz), so $M = 257$ and the peak tap $\max\lvert h\rvert = 0.039911$ sits at $n = 128$. The $+0.01$ the exercise asks for is therefore **25.1% of the peak tap**, not a small perturbation. The endpoints are $h[0] = h[M-1] = -7.307\times10^{-5}$, symmetric to 0.

Measure every group delay twice: once at the eight frequencies the article uses (1–400 Hz), and once over a densely sampled 1–20 Hz passband. Measuring the two separately is necessary, for the reason given under "Pitfalls".

### Measured results

| Filter | 8-point 1–400 Hz mean / spread | Dense 1–20 Hz passband peak-to-peak | Dense 1–400 Hz peak-to-peak |
|---|---|---|---|
| Symmetric $h$ (the article's) | 128.0000 / **2.044e-10** | 7.674e-13 | 1.526e-05 |
| Symmetry broken, $h[M-1] \mathrel{+}= 0.01$ | 190.7334 / 1.324e+02 | **4.114** | 3.667e+02 |
| Symmetry restored ($+$0.01 at each end) | 128.0000 / 5.429e-12 | 7.248e-13 | 1.144e-07 |

The article prints a spread of $2.0\times10^{-10}$ samples; this script measures **2.044e-10** on the same eight frequencies, so the two documents agree.

Once the symmetry is broken, the passband group delay is no longer constant: **4.114 samples peak-to-peak** (rms 1.021), which is a **3.2% ripple** on the nominal delay of 128 samples. That is a real, physical impairment.

### What "rolling the coefficients" actually measures

The exercise says to "shift the whole coefficient set (roll) by a few samples and watch flatness return". Measured, **that step does not restore flatness**, and the reason is worth spelling out:

| Operation | Mean delay (samples) | Passband peak-to-peak |
|---|---|---|
| `np.roll(h_broken, +1)` | 129.141 | 4.0287 |
| `np.roll(h_broken, +4)` | 132.139 | 3.9686 |
| `np.roll(h_broken, +8)` | 136.145 | 4.1238 |
| `np.roll(h_broken, +16)` | 144.167 | 4.3748 |
| `np.roll(h_symmetric, +1)` | 128.998 | 0.0594 |
| `np.roll(h_symmetric, +8)` | 136.002 | 0.0590 |
| Pure delay of 1 sample (prepend 0) | 128.999 | **0.0298** |
| Pure delay of 8 samples (prepend 0) | 135.998 | **0.0429** |

Three things follow:

1. Once a symmetric filter has been broken by a circular roll, **rolling the symmetric filter also breaks it**: a single 1-sample roll injects **0.059 samples** of ripple. The taps that wrap around index 0 displace the mirror partner of the peak, so the coefficients are no longer symmetric about $(M-1)/2$.
2. What really translates the whole curve without adding ripple is a **pure causal delay** (zeros prepended): +1 sample gives **128.999 samples** and **0.0298** peak-to-peak.
3. The cleanest way to restore the symmetry is to **move the values rather than the positions**: after adding 0.01 to the end taps, $\sum h$ goes from 1.000000 to **1.020000** (DC gain +0.1720 dB), but the group delay returns to exactly **128.000 samples** with a spread of **5.429e-12**.

### Why it is alignment, not values

The necessary and sufficient condition for a causal FIR to have linear phase is that the coefficients be mirror-symmetric about $(M-1)/2$ (antisymmetry gives type II):

$$
H(e^{j\omega}) = e^{-j\omega (M-1)/2}\,A(\omega), \qquad A(\omega) \in \mathbb{R}
$$

where $A$ is a real even function. The phase is $\angle H = -\omega (M-1)/2 + \arg A$, and $\arg A$ takes only the values $0$ or $\pi$ (constants), so

$$
\tau_g(\omega) = -\frac{d}{d\omega}\angle H = \frac{M-1}{2} \quad \text{for all } \omega
$$

That $A$ is real is decided **solely by the arrangement of the coefficients**, independent of their magnitudes. Hence:

- Permuting the arrangement (`np.roll`) makes $A$ complex, the phase stops being linear in $\omega$, and linear phase disappears.
- Translating the whole set (multiplying by $e^{-j\omega r}$) leaves $A$ untouched, so the group-delay curve simply shifts by $r$ and its flatness is unchanged.

The exercise's conclusion — that linear phase depends on the **alignment** of the coefficients rather than their values — is right, but the operation used to demonstrate it has to be changed to "add 0.01 at each end" or "prepend zeros"; `np.roll` is a counter-example.

### Pitfalls

**Measuring group delay in the stopband yields garbage numbers.** After breaking the symmetry, the 1–400 Hz peak-to-peak figure is 366.7 samples, which sounds alarming — but the two extremes fall at 20.6 Hz ($|H| = -25.2$ dB) and 26.1 Hz ($|H| = -40.4$ dB), both inside the notch. For a quantity whose magnitude is only -40 dB, the phase is essentially numerical noise, and differentiating it naturally yields hundreds of samples. **Group delay is only meaningful at frequencies where $|H|$ is close to its maximum.** The number that should be reported is the passband one, 4.114 samples.

**A change in $\sum h$ does not mean the filter changed.** The symmetry-restored version has a DC gain of 1.02 rather than 1.00, yet not one sample of group delay changed. Judging by "the response changed" alone would suggest that linear phase had been destroyed, when in fact the passband delay is flat to 5.429e-12 samples — a figure far below anything the measurement could resolve physically, and one that belongs to floating-point arithmetic rather than to the filter. The lesson generalises: when a delay measurement jumps, check the sign and symmetry of the coefficients before concluding that anything was lost.

---

## 練習 2：找出 IIR 與 FIR 的取捨平衡點

### 做法

固定截止 20 Hz，把抽頭數從 65 拉到 2049，每次量四個東西：題目要求的 200 Hz 衰減、
`freqz` 的整條阻帶、$-6 \to -50$ dB 的轉移帶寬度，以及 `group_delay` 的延遲。

### 量測結果

| 抽頭 | 延遲 (samples) | $\lvert H\rvert$ @200 Hz | 阻帶峰值 | 阻帶平均 | $-6..-50$ 寬度 (Hz) | 寬度 $\times$ 延遲 |
|---|---|---|---|---|---|---|
| 65 | 32.0 | -83.79 | -30.52 | -65.92 | 24.461 | 782.8 |
| 129 | 64.0 | -68.01 | -53.65 | -70.21 | 12.985 | 831.0 |
| 257 | 128.0 | -76.74 | -60.22 | -82.90 | 6.323 | 809.4 |
| 513 | 256.0 | -78.74 | -62.39 | -84.38 | 3.167 | 810.8 |
| 1025 | 512.0 | -120.45 | -65.81 | -87.70 | 1.594 | 816.3 |
| 2049 | 1024.0 | -106.83 | -77.63 | -113.54 | 0.796 | 815.0 |

**延遲就是 $(M-1)/2$，一個樣本都不打折**：擬合斜率 **0.500000 samples per tap**。
題目說「延遲線性增長」，這一條是精確成立而非近似。

**衰減以對數方式改善，但只在阻帶平均值上讀得出來**：阻帶平均每個八度（延遲加倍）改善
**8.34 dB**，阻帶峰值改善 **7.83 dB**。而轉移帶寬度以

$$
W_{-6\to-50} \propto \text{delay}^{-0.994}, \qquad R^2 = 0.9998
$$

收斂，也就是「寬度 $\times$ 延遲」恆為 **811 Hz$\cdot$samples**。

### 為什麼對數改善會停下來

窗函數法是把一個理想低通乘上窗再截斷。截斷長度 $M$ 只影響**轉移帶的寬度**；一旦頻率越過
轉移帶，響應就坐在**窗本身的旁瓣地板**上。所以：

- 邊緣（transition edge）隨 $1/M$ 收斂，永遠在改善。
- 地板不會。Hamming 窗的旁瓣大約 -43 dB，這就是窗函數法能達到的漸近線；表中的阻帶峰值在
  1025 抽頭時是 -65.81 dB，但那已經是**過渡到阻帶之後**才有的值，不會隨 $M$ 繼續掉。

題目說「衰減隨抽頭數以對數方式改善」——對阻帶平均值成立，對阻帶峰值在幾百抽頭以後就飽和了。

### 陷阱

**在單一頻率量衰減是壞估計器。** 題目指定量 200 Hz 處的衰減，實測是
**-83.8, -68.0, -76.7, -78.7, -120.5, -106.8 dB**——**不單調**：129 抽頭（-68.01）比 65
抽頭（-83.79）**更差**。原因是 200 Hz 落在阻帶漲落的哪一點，取決於該長度下 200 Hz 與各個
零點的相對位置。一個 bin 只是漲落的一次幸運或不幸運抽樣，不是規格。要報規格就用阻帶峰值或
阻帶平均。

**線性相位的延遲和 IIR 的延遲不是同一種東西。** 同樣的 20 Hz 截止，4 階 Butterworth 的阻帶
平均是 **-105.00 dB**、20 Hz 處群延遲只有 **29.49 samples**——但它的延遲**不是常數**：
1 Hz 處 **20.8 samples**，400 Hz 處 **0.09 samples**，跨了兩百倍。FIR 用「一個常數延遲」
換「響應形狀的完全控制」，IIR 用「響應形狀」換「非線性相位」。這不是好壞，是同一個
$\Delta t\,\Delta f$ 預算的兩種花法。

![練習 2：衰減與延遲的取捨。左圖為對數對數圖，阻帶平均與阻帶峰值隨延遲的改善，以及不單調的單頻探測；右圖為四條不同長度的響應與 IIR 對照，轉移帶邊緣隨抽頭數收斂但地板不動。](assets/solutions/sol03_fir_tradeoff.png)

*Exercise 2 — the attenuation/delay trade-off. (a) Log-log: mean and peak stopband level against delay, plus the non-monotone single-frequency probe. (b) Four lengths beside the order-4 Butterworth: the transition edge tightens with taps while the floor does not move.*

### Method

Hold the cutoff at 20 Hz and sweep the tap count from 65 to 2049, measuring four quantities at every length: the 200 Hz attenuation the exercise asks for, the whole stopband from `freqz`, the $-6 \to -50$ dB transition-band width, and the delay from `group_delay`.

### Measured results

| Taps | Delay (samples) | $\lvert H\rvert$ @200 Hz | Stopband peak | Stopband mean | $-6..-50$ width (Hz) | Width $\times$ delay |
|---|---|---|---|---|---|---|
| 65 | 32.0 | -83.79 | -30.52 | -65.92 | 24.461 | 782.8 |
| 129 | 64.0 | -68.01 | -53.65 | -70.21 | 12.985 | 831.0 |
| 257 | 128.0 | -76.74 | -60.22 | -82.90 | 6.323 | 809.4 |
| 513 | 256.0 | -78.74 | -62.39 | -84.38 | 3.167 | 810.8 |
| 1025 | 512.0 | -120.45 | -65.81 | -87.70 | 1.594 | 816.3 |
| 2049 | 1024.0 | -106.83 | -77.63 | -113.54 | 0.796 | 815.0 |

**The delay is exactly $(M-1)/2$, with no discount whatsoever**: the fitted slope is **0.500000 samples per tap**. The exercise says "the delay grows linearly", and here that is exactly true rather than approximate.

**The attenuation improves logarithmically, but only on the stopband mean is it readable**: the stopband mean improves by **8.34 dB** per octave (delay doubled), the stopband peak by **7.83 dB**. The transition-band width converges as

$$
W_{-6\to-50} \propto \text{delay}^{-0.994}, \qquad R^2 = 0.9998
$$

which is to say that "width $\times$ delay" is a constant **811 Hz$\cdot$samples**.

### Why the logarithmic improvement stops

The window method multiplies an ideal low-pass by a window and truncates. The truncation length $M$ affects only the **width of the transition band**; once the frequency is past that band, the response sits on the **side-lobe floor of the window itself**, which no amount of truncation can push lower. So:

- The edge (transition edge) converges as $1/M$ and improves forever.
- The floor does not. A Hamming window's side lobes are about -43 dB, which is the asymptote the window method can reach; the stopband peak of -65.81 dB in the table at 1025 taps is already a value attained **after the transition into the stopband**, and it will not keep falling with $M$.

The exercise's statement that "attenuation improves logarithmically with tap count" holds for the stopband mean, but the stopband peak saturates after a few hundred taps.

### Pitfalls

**Measuring attenuation at a single frequency is a bad estimator.** The exercise specifies measuring the attenuation at 200 Hz, and the measurement reads **-83.8, -68.0, -76.7, -78.7, -120.5, -106.8 dB** — **not monotone**: 129 taps (-68.01) is **worse** than 65 taps (-83.79). The reason is that where 200 Hz lands on the stopband ripple at a given length depends on the relative position of 200 Hz against the individual zeros at that length. A single bin is one lucky or unlucky sample of the ripple, not a specification. To report a specification, use the stopband peak or the stopband mean.

**The delay of a linear-phase filter and the delay of an IIR are not the same kind of thing.** At the same 20 Hz cutoff, a 4th-order Butterworth has a stopband mean of **-105.00 dB** and a group delay of only **29.49 samples** at 20 Hz — but that delay is **not constant**: **20.8 samples** at 1 Hz and **0.09 samples** at 400 Hz, a factor of two hundred. The FIR trades "one constant delay" for "complete control of the response shape"; the IIR trades "response shape" for "non-linear phase". Neither is better, and both spend the same $\Delta t\,\Delta f$ budget in different ways.

---

## 練習 3：親手製造循環卷積的錯誤

### 做法

先照題目所說，用**正文自己的濾波器**——4 階 Butterworth 的分子，5 個抽頭——把補零長度從
$N + M - 1$ 改成 $N$，比較前 20 個樣本。

### 量測結果 (a)：正文自己的 5 抽頭分子

分子 $b = [1.32937\times10^{-5},\ 5.31749\times10^{-5},\ 7.97624\times10^{-5},\
5.31749\times10^{-5},\ 1.32937\times10^{-5}]$。

$N = 1024$ 時線性卷積需要 $1024 + 5 - 1 = 1028$ 個樣本；填充到 1024 就把尾巴折回來了。

- 誤差只落在樣本 $[0, 3]$，正是前 $M-1 = 4$ 個。
- 最大誤差 **1.565573e-04**。
- 樣本 4 到 1023 與線性卷積一致到 **1.1e-19**（機器精度）。

前 6 個樣本（程式以 `precision=6` 印出）：

| $n$ | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| 線性 | 4.178559e-07 | 3.703942e-06 | 1.750726e-05 | 4.832384e-05 | 8.388408e-05 | 1.061333e-04 |
| 循環 | 1.569752e-04 | 1.291771e-04 | 7.854538e-05 | 6.138144e-05 | 8.388408e-05 | 1.061333e-04 |

### 量測結果 (b)：257 抽頭的 FIR，看得見的尾巴

| $N$ | $M$ | $N+M-1$ | 折回次數 $(N{+}M{-}1)/N$ | 誤差落在 | 個數 | 佔記錄 | 最大誤差 | 佔峰值 | $M-1$ 之後的最大誤差 |
|---|---|---|---|---|---|---|---|---|---|
| 2048 | 257 | 2304 | 1.12 | [0, 255] | 256 | 12% | 1.0854 | 99.3% | 6.66e-16 |
| 1024 | 257 | 1280 | 1.25 | [0, 255] | 256 | 25% | 1.0858 | 99.4% | 4.44e-16 |
| **512** | 257 | 768 | 1.50 | **[0, 255]** | 256 | **50%** | 1.0666 | 97.6% | 4.44e-16 |
| 256 | 257 | 512 | 2.00 | [0, 254] | 255 | 100% | 1.0289 | 94.2% | n/a |
| 128 | 257 | 384 | 3.00 | [0, 126] | 127 | 99% | 0.6208 | 557.8% | n/a |
| 64 | 257 | 320 | 5.00 | [0, 62] | 63 | 98% | 0.0142 | 682.4% | n/a |

題目第一段的預測完全成立：**只要 $N \ge M - 1 = 256$，誤差就精確地坐在前 $M-1$ 個樣本，
其餘部分與線性卷積一致到 6.7e-16**。

題目第二段說「把 $N$ 減半（例如用 512 筆資料配 257 抽頭的核），觀察錯誤如何擴散到整段記錄
——因為此時尾巴繞回不止一圈」。**實測這一句不成立**：$N = 512$ 時 $N + M - 1 = 768 = 1.5N$，
256 個樣本的尾巴**剛好折回一次**，誤差仍然只佔樣本 0 到 255——是**一半**的記錄，而不是
$1/4$、也不是整段。錯誤要擴散到**每一個**樣本，需要 $N < M - 1$，也就是尾巴比記錄還長：
$N = 128$ 時折回 **3.0 次**，128 個樣本裡有 127 個是錯的。

| 正確的分界 | 條件 | 誤差的落點 |
|---|---|---|
| 尾巴比記錄短 | $N \ge M-1$ | 前 $M-1$ 個樣本，其餘精確 |
| 尾巴不短於記錄 | $N < M-1$ | 全部樣本都錯 |

### 為什麼

$N$ 筆資料與 $M$ 抽頭核的**線性**卷積長 $N + M - 1$。把 FFT 補零到 $N$ 做的是**循環**
卷積，也就是同一個和折疊到 $N$ 個點上：

$$
y_{\text{circ}}[n] = \sum_{m} y_{\text{lin}}[n + mN]
$$

所以索引 $N$ 到 $N + M - 2$ 的那些樣本——也就是尾巴，剛好 $M - 1$ 個——被折回記錄的頭部。
只要 $N > M - 1$，這些折回的樣本索引都小於 $N$，於是

$$
\text{誤差} = y_{\text{lin}}[n] - y_{\text{lin}}[n + N] \quad \text{只在 } 0 \le n \le M-2
$$

而在 $M - 1 \le n < N$ 這個區間裡 $n + N \ge N + M - 1$，即超出線性卷積長度，該項為零，
所以誤差為零。當 $N \le M - 1$ 時折回量超過一圈，$y_{\text{lin}}[n+N] + y_{\text{lin}}[n+2N]$
兩項都非零，於是每個樣本都帶著誤差。

讓兩種算法完全一致的補零長度是 $N + M - 1 = 1280$；若 FFT 長度必須是 2 的冪，則是 2048。

### 陷阱

**這個 bug 在長記錄上幾乎看不見。** $N = 2048$、$M = 257$ 時，誤差只佔記錄的 12%，而且集中在
最前面的 256 個樣本——如果那 256 個樣本正好落在你忽略的暖機區間，輸出看起來會完全正常。
正文的 Butterworth 分子更極端：只有 4 個樣本錯，永遠不會被發現。**濾波器的啟動暫態就住在
那裡**，這是它最危險的地方。

**「折回次數 $(N+M-1)/N$」不等於「折回幾圈」。** $N = 512$ 時這個比值是 1.50，看起來像
「折了 1.5 圈」，但實際上只有 256 個樣本被折回，也就是**半圈**（相對 $M-1 = 256$ 而言是
整整一圈）。判斷標準應該是 $N$ 與 $M-1$ 的大小關係，不是那個比值。

![練習 3：循環卷積把尾巴折回頭部。左圖為正文自己 5 抽頭分子的前 20 個樣本，線性與循環只在樣本 0 到 3 不同；右圖為誤差佔記錄的比例對記錄長度，虛線是理論的 $(M-1)/N$，分界在 $N = M-1 = 256$。](assets/solutions/sol03_circular.png)

*Exercise 3 — padding to $N$ folds the $M-1$ tail samples back onto the head. (a) The first 20 samples for the article's own 5-tap numerator: the two answers differ only in samples 0 to 3. (b) Share of wrong output samples against record length, with the theoretical $(M-1)/N$ and the break at $N = M-1 = 256$.*

### Method

First do exactly what the exercise says, using the **article's own filter** — the 4th-order Butterworth numerator, 5 taps — change the zero-padding length from $N + M - 1$ to $N$, and compare the first 20 samples.

### Measured results (a): the article's own 5-tap numerator

The numerator is $b = [1.32937\times10^{-5},\ 5.31749\times10^{-5},\ 7.97624\times10^{-5},\ 5.31749\times10^{-5},\ 1.32937\times10^{-5}]$.

At $N = 1024$ the linear convolution needs $1024 + 5 - 1 = 1028$ samples; padding to 1024 folds the tail back in.

- The error lands only on samples $[0, 3]$, which are the first $M-1 = 4$.
- Maximum error **1.565573e-04**.
- Samples 4 through 1023 agree with the linear convolution to **1.1e-19** (machine precision).

The first 6 samples (printed by the script with `precision=6`):

| $n$ | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Linear | 4.178559e-07 | 3.703942e-06 | 1.750726e-05 | 4.832384e-05 | 8.388408e-05 | 1.061333e-04 |
| Circular | 1.569752e-04 | 1.291771e-04 | 7.854538e-05 | 6.138144e-05 | 8.388408e-05 | 1.061333e-04 |

### Measured results (b): a 257-tap FIR with a visible tail

| $N$ | $M$ | $N+M-1$ | Wrap count $(N{+}M{-}1)/N$ | Error lands on | Count | Share of record | Max error | Share of peak | Max error after $M-1$ |
|---|---|---|---|---|---|---|---|---|---|
| 2048 | 257 | 2304 | 1.12 | [0, 255] | 256 | 12% | 1.0854 | 99.3% | 6.66e-16 |
| 1024 | 257 | 1280 | 1.25 | [0, 255] | 256 | 25% | 1.0858 | 99.4% | 4.44e-16 |
| **512** | 257 | 768 | 1.50 | **[0, 255]** | 256 | **50%** | 1.0666 | 97.6% | 4.44e-16 |
| 256 | 257 | 512 | 2.00 | [0, 254] | 255 | 100% | 1.0289 | 94.2% | n/a |
| 128 | 257 | 384 | 3.00 | [0, 126] | 127 | 99% | 0.6208 | 557.8% | n/a |
| 64 | 257 | 320 | 5.00 | [0, 62] | 63 | 98% | 0.0142 | 682.4% | n/a |

The first paragraph of the exercise is fully borne out: **as soon as $N \ge M - 1 = 256$, the error sits precisely on the first $M-1$ samples and the rest agrees with the linear convolution to 6.7e-16**.

The second paragraph says to "halve $N$ (for example 512 samples against the 257-tap kernel) and watch the error spread across the whole record, because the tail now wraps around more than once". Measured, that sentence **does not hold**: at $N = 512$, $N + M - 1 = 768 = 1.5N$, so the 256-sample tail wraps back **exactly once**, and the error still occupies only samples 0 to 255 — **half** the record, neither a quarter of it nor all of it. For the error to spread to **every** sample you need $N < M - 1$, that is, a tail longer than the record: at $N = 128$ it wraps **3.0 times**, and 127 of the 128 samples are wrong.

| The real boundary | Condition | Where the error lands |
|---|---|---|
| Tail shorter than the record | $N \ge M-1$ | The first $M-1$ samples; the rest exact |
| Tail no shorter than the record | $N < M-1$ | Every sample is wrong |

### Why

The **linear** convolution of $N$ samples with an $M$-tap kernel is $N + M - 1$ long. Zero-padding the FFT to $N$ instead computes the **circular** convolution, which is the same sum folded onto $N$ points:

$$
y_{\text{circ}}[n] = \sum_{m} y_{\text{lin}}[n + mN]
$$

So the samples at indices $N$ through $N + M - 2$ — the tail, exactly $M - 1$ of them — are folded back onto the head of the record. As long as $N > M - 1$, those folded-back indices are all less than $N$, and therefore

$$
\text{error} = y_{\text{lin}}[n] - y_{\text{lin}}[n + N] \quad \text{only for } 0 \le n \le M-2
$$

while over the interval $M - 1 \le n < N$ we have $n + N \ge N + M - 1$, beyond the length of the linear convolution, so that term is zero and the error is zero. When $N \le M - 1$ the wrap exceeds one turn, both $y_{\text{lin}}[n+N]$ and $y_{\text{lin}}[n+2N]$ are non-zero, and every sample carries an error.

The padding length that makes the two algorithms agree exactly is $N + M - 1 = 1280$; if the FFT length has to be a power of two, it is 2048.

### Pitfalls

**This bug is nearly invisible on long records.** At $N = 2048$ and $M = 257$, the error occupies 12% of the record and is concentrated in the first 256 samples — and if those 256 samples happen to fall in the warm-up region you were going to discard anyway, the output looks perfectly normal. The article's Butterworth numerator is more extreme still: only 4 samples are wrong, and it will never be found. **The filter's startup transient lives exactly there**, which is what makes it dangerous.

**"Wrap count $(N+M-1)/N$" is not "how many turns it wrapped".** At $N = 512$ that ratio is 1.50, which looks like "it wrapped 1.5 turns", but in fact only 256 samples are folded back, i.e. **half a turn** (a full turn relative to $M-1 = 256$). The criterion should be the relative size of $N$ and $M-1$, not that ratio.

---

## 小結

| 量 | 關係 | 實測 |
|---|---|---|
| 對稱 FIR 的群延遲起伏（8 點 1–400 Hz） | 數值精度 | 2.044e-10 samples（正文 2.0e-10） |
| 破壞對稱後的通帶漲落 | — | **4.114 samples**（rms 1.021） |
| 破壞對稱後 1–400 Hz 的起伏 | 全在陷波裡，無意義 | 366.7 samples（20.6 Hz @ -25 dB、26.1 Hz @ -40 dB） |
| 循環滾動對稱濾波器 | 破壞對稱 | 單滾 1 樣本注入 0.059 samples |
| 純因果延遲 | 平移整條曲線 | +1 樣本 → 128.999，峰對峰 0.0298 |
| FIR 延遲 | $= (M-1)/2$ | 0.500000 samples/tap |
| 轉移帶寬度 | $\propto \text{delay}^{-0.994}$ | $R^2 = 0.9998$，寬度$\times$延遲 $= 811$ |
| 阻帶平均改善 | 每八度延遲 | +8.34 dB/oct |
| 單頻探測 @200 Hz | **不單調** | -83.8 → -68.0 → -76.7 → -78.7 → -120.5 → -106.8 dB |
| 循環卷積誤差落點 | $N \ge M-1$ 時為前 $M-1$ 個樣本 | 512/257 時仍為 [0, 255] |
| 誤差擴散到全部樣本 | 需 $N < M-1$ | $N = 128$ 時 127/128 全錯 |

## Takeaways

| Quantity | Relation | Measured |
|---|---|---|
| Group-delay ripple of a symmetric FIR (8 taps, 1–400 Hz) | numerical precision | 2.044e-10 samples (article: 2.0e-10) |
| Passband ripple after symmetry is broken | — | **4.114 samples** (rms 1.021) |
| Ripple over 1–400 Hz after symmetry is broken | all of it inside the notch, meaningless | 366.7 samples (20.6 Hz @ -25 dB, 26.1 Hz @ -40 dB) |
| Circularly shifted symmetric filter | breaks symmetry | a single shift injects 0.059 samples |
| Pure causal delay | translates the whole curve | +1 sample → 128.999, peak-to-peak 0.0298 |
| FIR delay | $= (M-1)/2$ | 0.500000 samples/tap |
| Transition width | $\propto \text{delay}^{-0.994}$ | $R^2 = 0.9998$, width $\times$ delay $= 811$ |
| Mean stopband improvement | per octave of delay | +8.34 dB/oct |
| Single-tone probe @200 Hz | **not monotonic** | -83.8 → -68.0 → -76.7 → -78.7 → -120.5 → -106.8 dB |
| Where circular-convolution error lands | the first $M-1$ samples when $N \ge M-1$ | still [0, 255] at 512/257 |
| Error spreads to every sample | requires $N < M-1$ | at $N = 128$, 127/128 all wrong |

## Next

- Back to [article 03](../curriculum/02_advanced/03-convolution.md)
- Continue to [article 04 solutions](04_solutions.md)
