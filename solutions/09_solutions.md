---
title_en: "FIR Filter Design Methods: Exercise Solutions (Part 9)"
title: "FIR 濾波器設計方法：練習解答（系列第九篇）"
author: "Signal Processing Team"
date: "2026-05-18"
layout: article
tags:
  - signal-processing
  - exercises
  - fir-filter
  - windows
  - kaiser
  - parks-mcclellan
  - linear-phase
---

> **← [系列目錄](README.md) | [下一篇：自適應濾波 解答 →](10_solutions.md)**

> **← [Series index](README.md) | [Next: Part 10 solutions →](10_solutions.md)**


本篇是[第九篇正文](../curriculum/02_advanced/09-fir-design.md)三道練習的完整解答。每一道都附上可直接執行的程式碼
（`solutions/09_solutions_demo.py`），程式會印出本文件引用的每一個數字。

Runnable code: `python3.10 solutions/09_solutions_demo.py`

> This is the full worked solution to the three exercises in
> [article 09](../curriculum/02_advanced/09-fir-design.md). Every number quoted below is printed by
> the companion script.
>
> **The exercises' predictions hold in exercises 1 and 3, with one number to
> correct. Exercise 2's central prediction does not happen at all:**
>
> | Exercise claim | Measured |
> |---|---|
> | Ex. 1: every window curve plateaus near its far floor; PM has no plateau | **confirmed** — Hamming cannot reach −70 dB inside 641 taps, Hann cannot reach −80 dB, Rectangular cannot reach −40 dB; PM reaches all five |
> | Ex. 2: "find the $\beta$ at which the two stopband columns become equal" | **there is no such $\beta$** — the smallest measured gap is 18.94 dB at $\beta=3$, and it only widens to 112.48 dB at $\beta=12$ |
> | Ex. 3: the 500 Hz value jumps from −77.97 dB to "of order −60 dB" | **−39.89 dB**, not −60: one coefficient of 0.01 moves it by 38 dB |

---

## 練習 1：達到同一阻帶衰減所需的抽頭數，以及平台在哪裡

### 做法

沿用正文的 `_atten()` 迴圈，判準維持「在規格指定的 110 Hz 邊緣上的最差衰減」，量測網格 16384 點，
抽頭數從 41 到 641 每 20 掃一次。四種窗與 Parks-McClellan 各掃一次，五個目標衰減值
（−40 / −50 / −60 / −70 / −80 dB）都從同一條曲線上讀出。

### 量測結果：地板與最深邊緣值

| 方法 | $M$=165 的遠端地板 | 掃描中最深的邊緣值 | 平台值 |
|---|---|---|---|
| 矩形 | −45.50 dB | **−37.21 dB** | −37.21 dB |
| 漢寧 | −116.51 dB | **−76.65 dB** | −76.65 dB |
| 海明 | −67.46 dB | **−60.31 dB** | −60.31 dB |
| 布萊克曼 | −125.43 dB | **−86.57 dB** | −86.57 dB |
| **PM 等漣波** | −60.09 dB | **−166.52 dB** | 無平台 |

### 量測結果：達到目標所需的抽頭數

| 方法 | −40 dB | −50 dB | −60 dB | −70 dB | −80 dB |
|---|---|---|---|---|---|
| 矩形 | > 641 | > 641 | > 641 | > 641 | > 641 |
| 漢寧 | **161** | **241** | **341** | **541** | > 641 |
| 海明 | **161** | **181** | **621** | > 641 | > 641 |
| 布萊克曼 | **221** | **241** | **261** | **281** | **521** |
| **PM 等漣波** | **101** | **141** | **181** | **201** | **241** |

**練習的預測完全成立，而且可以逐欄讀出：**

- **矩形**：地板 −45.50 dB，連 −40 dB 都到不了（最深 −37.21 dB）。
- **海明**：地板 −67.46 dB，所以 −70 與 −80 永遠到不了；而且 −50 → −60 這一步要從 181 跳到 621 抽頭，
  **多花 440 個抽頭只換到 10 dB**——這就是「階梯式下降」的實測樣本。
- **漢寧**：地板 −116.51 dB 深得驚人，但過渡帶太寬，−80 dB 仍然到不了。
- **布萊克曼**：五個目標全部達到，但 −70 → −80 要從 281 跳到 521。
- **PM**：五個目標全部達到，而且抽頭數隨目標**平滑**下降：101 / 141 / 181 / 201 / 241。

抽頭數倍率（布萊克曼 ÷ PM）：−40 dB 時 2.19、−50 dB 時 1.71、−60 dB 時 1.44、−70 dB 時 1.40、
−80 dB 時 2.16。正文在 −60 dB 報的 1.44 倍完全重現。

### 為什麼平台存在

窗函數法把理想響應乘上窗 $w[n]$，所以

$$
\hat S(f)\propto\left|W\bigl(f-f_0\bigr)\right|^2
$$

而 $|W|$ 的旁瓣包絡是**與 $f$ 無關的絕對量**：它由窗的多項式係數決定（本程式在 $M=165$ 量到 −13.26 /
−31.48 / −42.64 / −58.12 dB）。增加 $M$ 只做一件事——把主瓣變窄，讓 110 Hz 這個固定頻率**離開斜坡**，
落到旁瓣地板上。地板一旦成為瓶頸，加抽頭就完全無效。

平台值可以直接從掃描讀出：最後四個抽頭數 581 / 601 / 621 / 641 的衰減值

| 窗 | 581 | 601 | 621 | 641 |
|---|---|---|---|---|
| 矩形 | −35.84 | −35.84 | −37.21 | −37.19 |
| 漢寧 | −72.64 | −72.64 | −74.60 | −76.65 |
| **海明** | **−59.39** | **−59.38** | **−60.31** | **−60.29** |
| 布萊克曼 | −83.01 | −83.01 | −84.97 | −86.57 |

海明最後三個點的變化只有 0.90 dB，這就是「平台」的定義：**曲線斜率歸零，而它的水平就是地板。**

### 陷阱

- **平台不是「很難達到」，是「不可能達到」。** 海明在 −70 dB 那一欄不是數字大，而是「> 641」——
  掃描到 641 抽頭仍只到 −60.31 dB。把掃描範圍加大也不會改變結論。
- **PM 的 −166.52 dB 是量測網格的極限，不是濾波器的性質。** 它顯示 PM 曲線在這個範圍裡完全沒有平台：
  抽頭數每增加一點都還有回報。這與窗函數法形成對比，也是等漣波解的定義所保證的。
- **同一個「阻帶衰減」規格，窗函數法有兩種可能失敗**：到不了（地板太高），或要花太多抽頭
  （階梯）。只看最後一欄的數字會把這兩種混淆。

![練習 1：兩個面板。(a) 五種方法的阻帶衰減對抽頭數，四條窗函數曲線各自在自己的遠端地板附近變平，而 minimax 曲線沒有平台；(b) 達到各目標所需的抽頭數，地板以下的目標標為「never」。](assets/solutions/sol09_tap_counts.png)

*Exercise 1 — two panels. (a) Stopband attenuation at 110 Hz against tap count: every window curve flattens at its own far floor, the minimax curve does not. (b) Taps required against target, with "never" below a floor.*

### Method

Keep the article's `_atten()` loop and its criterion — "the worst-case attenuation at the
110 Hz edge the spec names" — with a 16384-point measurement grid and a sweep of the tap count
from 41 to 641 in steps of 20. Four windows plus Parks-McClellan are each swept once, and all
five target values (−40 / −50 / −60 / −70 / −80 dB) are read off the same curve, so the five
columns are comparable by construction and cost no extra sweeps.

### Measured results: the floor and the deepest edge value

| Method | far floor at $M$=165 | deepest edge value in the sweep | plateau value |
|---|---|---|---|
| rectangular | −45.50 dB | **−37.21 dB** | −37.21 dB |
| Hann | −116.51 dB | **−76.65 dB** | −76.65 dB |
| Hamming | −67.46 dB | **−60.31 dB** | −60.31 dB |
| Blackman | −125.43 dB | **−86.57 dB** | −86.57 dB |
| **PM equiripple** | −60.09 dB | **−166.52 dB** | no plateau |

### Measured results: taps needed to reach each target

| Method | −40 dB | −50 dB | −60 dB | −70 dB | −80 dB |
|---|---|---|---|---|---|
| rectangular | > 641 | > 641 | > 641 | > 641 | > 641 |
| Hann | **161** | **241** | **341** | **541** | > 641 |
| Hamming | **161** | **181** | **621** | > 641 | > 641 |
| Blackman | **221** | **241** | **261** | **281** | **521** |
| **PM equiripple** | **101** | **141** | **181** | **201** | **241** |

**The exercise's prediction holds completely, and it can be read off column by column:**

- **Rectangular**: floor −45.50 dB, so even −40 dB is out of reach (deepest −37.21 dB).
- **Hamming**: floor −67.46 dB, so −70 and −80 are unreachable forever; and the step from
  −50 → −60 dB costs 181 → 621 taps, i.e. **440 extra taps buy 10 dB** — this is the measured
  face of "descending in steps".
- **Hann**: floor −116.51 dB is astonishingly deep, but the transition band is too wide and
  −80 dB is still out of reach.
- **Blackman**: all five targets are reached, but −70 → −80 jumps from 281 to 521.
- **PM**: all five targets are reached, and the tap count falls **smoothly** with the target:
  101 / 141 / 181 / 201 / 241.

The tap-count ratios (Blackman ÷ PM) are 2.19 at −40 dB, 1.71 at −50 dB, 1.44 at −60 dB, 1.40 at
−70 dB and 2.16 at −80 dB. The 1.44 factor the article quotes at −60 dB reproduces exactly.

### Why the plateau exists

The window method multiplies the ideal response by a window $w[n]$, so

$$
\hat S(f)\propto\left|W\bigl(f-f_0\bigr)\right|^2
$$

and the side-lobe envelope of $|W|$ is an **absolute quantity independent of $f$**: it is fixed
by the polynomial coefficients of the window alone (this script measures −13.26 / −31.48 /
−42.64 / −58.12 dB at $M=165$), which is why it never improves as the design goes on. Increasing $M$ does exactly one thing — it narrows the main lobe, which
lets the fixed frequency of 110 Hz **leave the slope** and land on the side-lobe floor. Once the
floor is the bottleneck, more taps do nothing at all.

The plateau value can be read straight off the sweep: the attenuation values at the last four tap
counts, 581 / 601 / 621 / 641, are

| Window | 581 | 601 | 621 | 641 |
|---|---|---|---|---|
| rectangular | −35.84 | −35.84 | −37.21 | −37.19 |
| Hann | −72.64 | −72.64 | −74.60 | −76.65 |
| **Hamming** | **−59.39** | **−59.38** | **−60.31** | **−60.29** |
| Blackman | −83.01 | −83.01 | −84.97 | −86.57 |

Hamming's last three points move by 0.90 dB in total, and that is what a plateau means: **the
slope of the curve goes to zero, and its level is the floor.**

### Pitfalls

- **A plateau is not "hard to reach", it is "impossible to reach".** The "> 641" in Hamming's
  −70 dB column is not a large number, it means that the sweep still only reaches −60.31 dB at
  641 taps. Widening the sweep does not change the conclusion.
- **PM's −166.52 dB is the limit of the measurement grid, not a property of the filter.** It
  shows that the PM curve has no plateau at all in this range: every extra tap still pays. That
  contrasts with the window method and is exactly what the equiripple solution guarantees.
- **A single "stopband attenuation" spec can fail in two ways for the window method**: it cannot
  be reached (the floor is too high), or it costs far too many taps (the steps). Reading only the
  last column's numbers conflates the two.

---

## 練習 2：掃描 Kaiser 窗，把兩個阻帶欄位分開

### 做法

對 $\beta = 0,1,2,\dots,12$ 各設計一個 $M=165$ 的 Kaiser 低通（`get_window(('kaiser', beta), M)`），
量測「阻帶衰減 @110 Hz」與「遠端地板 @300–500 Hz」，兩者皆在 65536 點網格（0.0153 Hz/點）上量測。

### 量測結果

| $\beta$ | ENBW (bins) | 漣波 p-p | $A_{\text{stop}}$ @110 Hz | 遠端地板 | 差距 |
|---|---|---|---|---|---|
| 0 | 1.000 | 0.6541 dB | −25.725 dB | −45.50 dB | −19.77 dB |
| 1 | 1.005 | 0.5094 dB | −27.889 dB | −47.57 dB | −19.68 dB |
| 2 | 1.047 | 0.2731 dB | −33.350 dB | −52.76 dB | −19.41 dB |
| **3** | 1.137 | 0.1394 dB | −40.570 dB | −59.51 dB | **−18.94 dB** |
| 4 | 1.247 | 0.0771 dB | −45.741 dB | −67.00 dB | −21.26 dB |
| **5** | 1.359 | **0.0302 dB** | **−54.642 dB** | −74.91 dB | −20.26 dB |
| 6 | 1.467 | 0.0874 dB | −40.595 dB | −83.09 dB | −42.49 dB |
| 8 | 1.666 | 0.2507 dB | −30.929 dB | −100.06 dB | −69.13 dB |
| 10 | 1.845 | 0.4239 dB | −26.435 dB | −117.74 dB | −91.31 dB |
| 12 | 2.009 | 0.5906 dB | −23.636 dB | −136.11 dB | −112.48 dB |

**兩個欄位以完全不同的速率下降。** 遠端地板從 −45.50 單調掉到 −136.11 dB，即 **−7.55 dB / $\beta$**。
邊緣值則**先降後升**：它在 $\beta = 5$ 達到最小值 **−54.642 dB**（同時漣波也最小，0.0302 dB），
之後一路回升到 $\beta=12$ 的 −23.636 dB。

> **本題的預測無法成立：不存在「使兩者相等」的 $\beta$。**
> 最小差距是 $\beta=3$ 的 **18.94 dB**，而且從那裡開始差距只會**變大**：
> $\beta=0$ 時 −19.77 dB，$\beta=12$ 時 −112.48 dB。兩欄永遠不會相交。
>
> 以量測到的 −7.55 dB/$\beta$ 外推，地板必須停在 −24 dB 附近才追得上邊緣值，而量測本身的雙精度地板
> 在 $\beta < 20$ 就已經越過那個深度，所以**在這個長度下穿越是不可能的**。

### 為什麼兩欄會發散

$\beta$ 同時買了兩樣東西，方向相反：

1. **旁瓣地板**：Kaiser 窗的旁瓣層級隨 $\beta$ 下降，所以遠端地板以 −7.55 dB/$\beta$ 變深。
2. **過渡帶寬度**：窗的主瓣寬度正比於 $\beta$，所以過渡帶變寬，110 Hz 這個**固定**頻率更早落到斜坡上，
   邊緣值因此變淺。

在 $\beta\le 5$ 時第 2 項還贏（第 1 項帶來的地板改善大於過渡帶造成的損失），$\beta\ge 5$ 之後第 2 項反超。
交叉點 $\beta\approx 5$ **存在，但它在兩個欄位各自單調的區間之間，不是兩欄相等**。

真正存在的是兩個不同的設計點：**$\beta=5$ 讓邊緣值最深（同時漣波最小），$\beta=12$ 讓地板最深**。
它們不是同一個濾波器——這正是練習想找的「最受動態範圍限制的工作點」的正確版本。

### 陷阱

- **漣波與邊緣衰減的最小值不與地板的最小值重合。** $\beta=5$ 給出最小漣波 0.0302 dB 與最深邊緣 −54.642 dB；
  $\beta=12$ 給出最深地板 −136.11 dB，但漣波已回升到 0.5906 dB。把「最深的 $\beta$」當成一個數字會誤導。
- **ENBW 是這個取捨的隱藏變數。** 它從 1.000 單調升到 2.009，也就是每 bin 額外帶 0 → 3.03 dB 的噪聲。
  規格只寫「阻帶衰減」時，$\beta$ 的選擇其實是在替你選 ENBW。
- **「使兩者相等」這種形式的預測在物理上可疑。** 兩個數量在同一個濾波器上的差距是過渡帶的寬度；
  讓它們相等等於要求過渡帶寬度為零，也就是無限長的濾波器。

![練習 2：兩個面板。(a) 四種窗的兩個阻帶數量——遠端地板與 110 Hz 邊緣值——對 $\beta$；地板單調下降，邊緣值在 $\beta=5$ 觸底後回升。(b) 兩欄的差距 $\lvert\text{far floor}-\text{A}_{\text{stop}}\rvert$ 對 $\beta$，說明練習預測的相交點從未出現。](assets/solutions/sol09_kaiser.png)

*Exercise 2 — two panels. (a) The two stopband quantities against Kaiser $\beta$: the floor falls monotonically while the edge value turns back up after $\beta = 5$. (b) The gap the exercise's crossing would need, which never closes.*

### Method

Design one $M=165$ Kaiser low-pass for each $\beta = 0,1,2,\dots,12$
(`get_window(('kaiser', beta), M)`), measure "stopband attenuation @110 Hz" and "far floor
@300–500 Hz", both on a 65536-point grid (0.0153 Hz per point).

### Measured results

| $\beta$ | ENBW (bins) | ripple p-p | $A_{\text{stop}}$ @110 Hz | far floor | gap |
|---|---|---|---|---|---|
| 0 | 1.000 | 0.6541 dB | −25.725 dB | −45.50 dB | −19.77 dB |
| 1 | 1.005 | 0.5094 dB | −27.889 dB | −47.57 dB | −19.68 dB |
| 2 | 1.047 | 0.2731 dB | −33.350 dB | −52.76 dB | −19.41 dB |
| **3** | 1.137 | 0.1394 dB | −40.570 dB | −59.51 dB | **−18.94 dB** |
| 4 | 1.247 | 0.0771 dB | −45.741 dB | −67.00 dB | −21.26 dB |
| **5** | 1.359 | **0.0302 dB** | **−54.642 dB** | −74.91 dB | −20.26 dB |
| 6 | 1.467 | 0.0874 dB | −40.595 dB | −83.09 dB | −42.49 dB |
| 8 | 1.666 | 0.2507 dB | −30.929 dB | −100.06 dB | −69.13 dB |
| 10 | 1.845 | 0.4239 dB | −26.435 dB | −117.74 dB | −91.31 dB |
| 12 | 2.009 | 0.5906 dB | −23.636 dB | −136.11 dB | −112.48 dB |

**The two columns fall at completely different rates, and only one of them is monotone.** The far
floor falls monotonically from −45.50 to −136.11 dB, i.e. **−7.55 dB per $\beta$**, without a
single reversal over the whole sweep. The edge value, on the other hand, **falls
and then rises**: it reaches its minimum of **−54.642 dB** at $\beta = 5$ (where the ripple is
also smallest, 0.0302 dB) and then climbs all the way back to −23.636 dB at $\beta=12$.

> **This exercise's prediction cannot hold: no $\beta$ makes the two columns equal.** The
> smallest gap is **18.94 dB** at $\beta=3$, and from there the gap only **widens**: −19.77 dB at
> $\beta=0$, −112.48 dB at $\beta=12$. The two columns never cross.
>
> Extrapolating the measured −7.55 dB/$\beta$, the floor would have to stop near −24 dB to catch
> up with the edge value, and the double-precision floor of the measurement itself passes that
> depth already for $\beta < 20$, so **a crossing is impossible at this length**.

### Why the two columns diverge

$\beta$ buys two things at once, in opposite directions:

1. **The side-lobe floor**: the Kaiser window's side-lobe level falls as $\beta$ rises, so the
   far floor deepens by −7.55 dB per $\beta$, monotonically and without limit inside this sweep.
2. **The transition-band width**: the main-lobe width of the window is proportional to $\beta$, so
   the transition band widens, the **fixed** frequency of 110 Hz lands on the slope earlier, and
   the edge value becomes shallower — until the widening has eaten all of it.

For $\beta\le 5$ item 2 still loses (the floor improvement of item 1 outweighs the transition-band
loss); for $\beta\ge 5$ item 2 overtakes it. The crossing point $\beta\approx 5$ **does** exist,
but it sits between the region where each column is separately monotone — it is not the two
columns being equal.

What does exist are two distinct design points rather than one compromise: **$\beta=5$ makes the
edge value deepest (with the smallest ripple), $\beta=12$ makes the floor deepest**, and no
setting between them does both. They are not the same filter, and that
is the correct version of the "operating point limited by the dynamic range" the exercise is
looking for.

### Pitfalls

- **The minimum of ripple-and-edge-attenuation does not coincide with the minimum of the floor.**
  $\beta=5$ gives the smallest ripple 0.0302 dB and the deepest edge −54.642 dB; $\beta=12$ gives
  the deepest floor −136.11 dB, but its ripple has already climbed back to 0.5906 dB. Treating
  "the deepest $\beta$" as one number misleads.
- **ENBW is the hidden variable in this trade-off.** It rises monotonically from 1.000 to 2.009,
  i.e. 0 → 3.03 dB of extra noise per bin. When the spec says only "stopband attenuation",
  choosing $\beta$ is really choosing ENBW on your behalf.
- **A prediction of the form "the $\beta$ that makes them equal" is physically suspicious.** The
  difference between the two quantities on one filter is the width of its transition band, so
  making them equal demands a zero-width transition band — that is, an infinitely long filter.

---

## 練習 3：親手破壞並修復對稱性

### 做法

取正文 `windowed_lowpass()` 產生的四種真實窗函數低通（漢寧窗，$f_c=100$ Hz），量測它們在 DC 與
500 Hz 的響應（用 `freqz(h, worN=[0, 500], fs=1000)` 精確求值，不會被 dB 地板截斷），然後：

(i) 只把最後一個係數加上 0.01（`h[-1] += 0.01`），這是破壞配對 $h[n]=\beta\,h[M-1-n]$ 的最小改動；
(ii) 把 Type IV 強制對稱，變成 Type II；(iii) 把長度從 33 改成 34。

### 量測結果：四種類型的基準

| 類型 | $M$ | $\tau_g$ | $\max\lvert h[n]-h[M-1-n]\rvert$ | $\lvert H\rvert$ @ DC | $\lvert H\rvert$ @ 500 Hz |
|---|---|---|---|---|---|
| I | 33 | 16.0 | 4.16e-17 | +13.95 dB | −77.97 dB |
| II | 34 | 16.5 | 5.55e-17 | +14.10 dB | **−329.86 dB** |
| III | 33 | 16.0 | 1.83e+00 | **−306.69 dB** | **−316.11 dB** |
| IV | 34 | 16.5 | 1.79e+00 | **−308.39 dB** | −69.89 dB |

### 量測結果 (i)：$h[-1] \mathrel{+}= 0.01$ 之後

| 類型 | DC 前 | DC 後 | Nyquist 前 | Nyquist 後 | 殘差 $\max\lvert h-h[::-1]\rvert$ |
|---|---|---|---|---|---|
| I | +13.95 | **+13.97** | **−77.97** | **−39.89** | 0.0100 |
| II | +14.10 | **+14.12** | **−329.86** | **−40.00** | 0.0100 |
| III | **−306.69** | **−40.00** | **−316.11** | **−40.00** | 1.8315 |
| IV | **−308.39** | **−40.00** | −69.89 | **−40.28** | 1.7861 |

**四個強制零點全部同時被抬起**，而且被抬到幾乎同一個水平（−39.89 到 −40.28 dB）。
這個共同水平是可以預測的：$h[-1]$ 增加了 0.01，而該係數在 $H(\pi)$ 與 $H(0)$ 裡的貢獻是
$0.01\cdot(-1)^{M-1}$ 與 $0.01$，所以

$$
\bigl|\Delta H\bigr|=\left|\sum_n \Delta h[n]\right|=\left|\sum_n \Delta h[n](-1)^n\right|=0.01
$$

而在 500 Hz 附近 $\lvert H\rvert$ 本來就在 $10^{-4}$ 量級，所以新的響應是 $0.01$ 加上殘餘值，
即 $\approx$ −40 dB。**注意 DC 那一欄**：Type I 與 II 的 DC 本來就不是零，所以它幾乎沒動（13.95 → 13.97 dB、
  14.10 → 14.12 dB）。

> **練習預測的「約 −60 dB 量級」不成立。** 實測 **−39.89 dB**，比預測淺 20 dB。原因就是上面這條：
> 破壞配對之後響應被 $h[-1]$ 的增量直接設定，而這個增量是 0.01，不是被窗的地板設定的。

### 量測結果 (ii)：把 Type IV 改成偶數長度對稱

| 設計 | 類型 | $\lvert H\rvert$ @ DC | $\lvert H\rvert$ @ 500 Hz |
|---|---|---|---|
| Type IV（$M=34$，反對稱） | IV | **−308.39 dB** | −69.89 dB |
| 強制對稱後 | II | **+16.97 dB** | **−332.54 dB** |

DC 的強制零點消失（−308.39 → **+16.97 dB**），而 Type II 欠的 Nyquist 零點**同時出現**
（−69.89 → **−332.54 dB**）。練習只提到前者；後者是同一次修改的另一面，值得一起報告。

### 量測結果 (iii)：長度 33 → 34 的半樣本延遲

| $M$ | 類型 | 奇偶 | 理論 $(M-1)/2$ | `group_delay` @200 Hz |
|---|---|---|---|---|
| 33 | I | 奇 | 16.0 | **16.0000** |
| 34 | II | 偶 | 16.5 | **16.5000** |
| 35 | I | 奇 | 17.0 | **17.0000** |

### 為什麼強制零點會移動

零點不是窗或長度的性質，而是**配對求和是否消去**的性質。$H(\pi)=\sum_n h[n](-1)^n$ 中 $n$ 的伴侶是
$M-1-n$，而

$$
H(0)=\sum_n h[n]\ \Rightarrow\ \text{反對稱時每對相消};\qquad
(-1)^{M-1-n}=(-1)^{M-1}(-1)^n\ \Rightarrow\ \text{偶長對稱或奇長反對稱時每對相消}
$$

`h[-1] += 0.01` 只破壞**一個**配對（$n=0$ 與 $n=M-1$ 那一對變成 $h[0]+0.01$ 對 $h[M-1]$），
但這一對原本貢獻的量級就是其他所有對的總和，所以它的失衡立刻決定了總和。(ii) 則是把
$\beta=-1$ 換成 $\beta=+1$，於是 $H(0)$ 的相消消失、$H(\pi)$ 的相消出現。

### 陷阱

- **偶數長度的 Type II／Type IV 不是「比較差」，而是換了零點位置。** 從 IV 轉 II 並沒有讓濾波器變壞，
  它把強制零點從 DC 搬到 Nyquist。規格要哪一個角落有增益，才是決定因素。
- **半樣本延遲不是「小一點的延遲」，是不同類型的延遲。** 16.0 → 16.5 這半個樣本無法用整數延遲線補償，
  也無法靠重採樣補償而不改變取樣率。圖 3(c) 把三條完全平坦的線疊在一起，正說明它是**常數**但不是整數。
- **一次改動 0.01 就足以讓 −77.97 dB 的「零」變成 −39.89 dB 的普通值。** 任何被引用為「零」的響應值，
  在報告時都應該說明它是結構性的（低於 −200 dB 的捨入量級）還是量測到的。這兩者的工程意義完全不同。

![練習 3：三個面板。(a) Type I 的幅度響應，以及把最後一個係數加上 0.01 之後的同一條曲線，500 Hz 的 −77.97 dB 谷被抬到 −39.89 dB；(b) 四種類型在 DC 與 Nyquist 的角落值，實心是修改前、淡色是修改後，四個強制零點同時被抬起；(c) 33 / 34 / 35 抽頭的群延遲三條平坦線，16.0 / 16.5 / 17.0。](assets/solutions/sol09_symmetry.png)

*Exercise 3 — three panels. (a) The Type I magnitude response before and after `h[-1] += 0.01`: the 500 Hz null at −77.97 dB is lifted to −39.89 dB. (b) Corner values of all four types, before and after the change: four forced zeros are lifted at once. (c) Group delay for 33, 34 and 35 taps — three flat lines at 16.0, 16.5 and 17.0.*

### Method

Take the four real windowed low-passes produced by the article's `windowed_lowpass()` (Hann
window, $f_c=100$ Hz) and measure their response at DC and at 500 Hz (evaluated exactly with
`freqz(h, worN=[0, 500], fs=1000)`, so the dB floor cannot clip them), then:

(i) add 0.01 to the last coefficient only (`h[-1] += 0.01`), the smallest change that breaks the
pairing $h[n]=\beta\,h[M-1-n]$; (ii) force the Type IV to be symmetric, turning it into Type II;
(iii) change the length from 33 to 34.

### Measured results: the baseline of the four types

| Type | $M$ | $\tau_g$ | $\max\lvert h[n]-h[M-1-n]\rvert$ | $\lvert H\rvert$ @ DC | $\lvert H\rvert$ @ 500 Hz |
|---|---|---|---|---|---|
| I | 33 | 16.0 | 4.16e-17 | +13.95 dB | −77.97 dB |
| II | 34 | 16.5 | 5.55e-17 | +14.10 dB | **−329.86 dB** |
| III | 33 | 16.0 | 1.83e+00 | **−306.69 dB** | **−316.11 dB** |
| IV | 34 | 16.5 | 1.79e+00 | **−308.39 dB** | −69.89 dB |

### Measured results (i): after $h[-1] \mathrel{+}= 0.01$

| Type | DC before | DC after | Nyquist before | Nyquist after | residual $\max\lvert h-h[::-1]\rvert$ |
|---|---|---|---|---|---|
| I | +13.95 | **+13.97** | **−77.97** | **−39.89** | 0.0100 |
| II | +14.10 | **+14.12** | **−329.86** | **−40.00** | 0.0100 |
| III | **−306.69** | **−40.00** | **−316.11** | **−40.00** | 1.8315 |
| IV | **−308.39** | **−40.00** | −69.89 | **−40.28** | 1.7861 |

**All four forced zeros are lifted at once**, and to nearly the same level (−39.89 to
−40.28 dB). That common level is predictable: $h[-1]$ grew by 0.01, and that coefficient
contributes $0.01\cdot(-1)^{M-1}$ to $H(\pi)$ and $0.01$ to $H(0)$, so

$$
\bigl|\Delta H\bigr|=\left|\sum_n \Delta h[n]\right|=\left|\sum_n \Delta h[n](-1)^n\right|=0.01
$$

and near 500 Hz $\lvert H\rvert$ was already of order $10^{-4}$, so the new response is 0.01 plus
the residual, i.e. $\approx$ −40 dB. **Watch the DC column**: the DC of Types I and II was never
zero to begin with, so it barely moves (13.95 → 13.97 dB, 14.10 → 14.12 dB).

> **The exercise's predicted "of order −60 dB" does not hold.** Measured: **−39.89 dB**, 20 dB
> shallower than predicted. The reason is exactly the line above: once the pairing is broken the
> response is set by the increment of $h[-1]$, and that increment is 0.01 — not by the floor of
> the window.

### Measured results (ii): turning Type IV into an even-length symmetric filter

| Design | Type | $\lvert H\rvert$ @ DC | $\lvert H\rvert$ @ 500 Hz |
|---|---|---|---|
| Type IV ($M=34$, antisymmetric) | IV | **−308.39 dB** | −69.89 dB |
| after forcing symmetry | II | **+16.97 dB** | **−332.54 dB** |

The forced zero at DC disappears (−308.39 → **+16.97 dB**) while the Nyquist zero that Type II
owes **appears at the same time** (−69.89 → **−332.54 dB**). The exercise mentions only the
former; the latter is the other face of the same modification and is worth reporting alongside it.

### Measured results (iii): the half-sample delay of length 33 → 34

| $M$ | Type | parity | theory $(M-1)/2$ | `group_delay` @200 Hz |
|---|---|---|---|---|
| 33 | I | odd | 16.0 | **16.0000** |
| 34 | II | even | 16.5 | **16.5000** |
| 35 | I | odd | 17.0 | **17.0000** |

### Why the forced zeros move

A zero is not a property of the window or of the length; it is a property of **whether the paired
sums cancel**. In $H(\pi)=\sum_n h[n](-1)^n$ the partner of $n$ is $M-1-n$, and

$$
H(0)=\sum_n h[n]\ \Rightarrow\ \text{each pair cancels when antisymmetric};\qquad
(-1)^{M-1-n}=(-1)^{M-1}(-1)^n\ \Rightarrow\ \text{each pair cancels for even-length symmetric or odd-length antisymmetric}
$$

`h[-1] += 0.01` breaks **one** pairing only (the pair $n=0$ and $n=M-1$ becomes $h[0]+0.01$
against $h[M-1]$), but the magnitude that pair contributed was itself the sum of all the others,
so its imbalance immediately sets the total. Step (ii) instead swaps $\beta=-1$ for $\beta=+1$,
so the cancellation of $H(0)$ disappears and the cancellation of $H(\pi)$ appears.

### Pitfalls

- **Even-length Type II / Type IV is not "worse", it moves where the zero is.** Going from IV to
  II does not damage the filter; it moves the forced zero from DC to Nyquist. Which corner should
  have the gain is what decides the choice.
- **A half-sample delay is not "a slightly smaller delay", it is the delay of a different type.**
  That half sample at 16.0 → 16.5 cannot be compensated with an integer delay line, and it cannot
  be compensated by resampling without changing the sampling rate. Panel (c) of the figure stacks
  three perfectly flat lines precisely to show that it is a **constant** but not an integer.
- **A single change of 0.01 is enough to turn a −77.97 dB "zero" into an ordinary −39.89 dB.**
  Any response value quoted as a "zero" should state whether it is structural (below −200 dB,
  i.e. rounding) or measured. The two have completely different engineering meaning.

---

## 小結

| 量 | 關係 | 實測 |
|---|---|---|
| 海明窗達 −70 dB | 地板 −67.46 dB | **不可能**（> 641 抽頭） |
| 漢寧窗達 −80 dB | 地板 −116.51 dB | **不可能**（最深 −76.65 dB） |
| 矩形窗達 −40 dB | 地板 −45.50 dB | **不可能**（最深 −37.21 dB） |
| 海明 −50 → −60 dB | 階梯 | 181 → **621** 抽頭 |
| 布萊克曼 ÷ PM 抽頭數（−60 dB） | 階數效率 | **1.44×** |
| PM 的平台 | 等漣波，無地板 | **無**（最深 −166.52 dB） |
| Kaiser 遠端地板 | 隨 $\beta$ 單調 | −45.50 → **−136.11** dB（−7.55 dB/$\beta$） |
| Kaiser 邊緣值 | 先降後升 | 最小 **−54.642 dB @ $\beta=5$** |
| 「兩欄相等」的 $\beta$ | — | **不存在**（最小差距 **18.94 dB** @ $\beta=3$） |
| $h[-1] \mathrel{+}=0.01$ 後的 500 Hz 值 | 由增量決定 | **−39.89 dB**（非 −60） |
| Type IV → 對稱 | DC 零點消失、Nyquist 零點出現 | **−308.39 → +16.97 dB** / −69.89 → **−332.54 dB** |
| 33 → 34 抽頭的 $\tau_g$ | $(M-1)/2$ | 16.0000 → **16.5000** |

## Takeaways

| Quantity | Relation | Measured |
|---|---|---|
| Hamming reaching −70 dB | floor −67.46 dB | **impossible** (> 641 taps) |
| Hann reaching −80 dB | floor −116.51 dB | **impossible** (deepest −76.65 dB) |
| Rectangular reaching −40 dB | floor −45.50 dB | **impossible** (deepest −37.21 dB) |
| Hamming −50 → −60 dB | step | 181 → **621** taps |
| Blackman ÷ PM tap count (−60 dB) | order efficiency | **1.44×** |
| PM's plateau | equiripple, no floor | **none** (deepest −166.52 dB) |
| Kaiser far-out floor | monotone in $\beta$ | −45.50 → **−136.11** dB (−7.55 dB/$\beta$) |
| Kaiser edge value | falls then rises | minimum **−54.642 dB @ $\beta=5$** |
| The $\beta$ at which "the two columns are equal" | — | **does not exist** (smallest gap **18.94 dB** @ $\beta=3$) |
| 500 Hz value after $h[-1] \mathrel{+}=0.01$ | set by the increment | **−39.89 dB** (not −60) |
| Type IV → symmetric | DC zero disappears, Nyquist zero appears | **−308.39 → +16.97 dB** / −69.89 → **−332.54 dB** |
| $\tau_g$ from 33 → 34 taps | $(M-1)/2$ | 16.0000 → **16.5000** |

## Two problems to report

1. **Exercise 2's "the $\beta$ that makes the two stopband columns equal" does not exist.** The smallest gap is
   18.94 dB at $\beta=3$, and the gap grows monotonically to 112.48 dB as $\beta$ increases. The far-out
   floor falls at −7.55 dB/$\beta$ while the transition width rises faster, so the two never intersect. The
   two operating points that do exist are $\beta=5$ (deepest edge −54.642 dB, smallest ripple 0.0302 dB) and
   $\beta=12$ (deepest floor −136.11 dB, ripple 0.5906 dB), and they are different filters.
2. **Exercise 3's "on the order of −60 dB" does not hold.** Measured **−39.89 dB**. Once symmetry is broken
   the response is set directly by the increment of the modified coefficient
   $\lvert\Delta h\rvert = 0.01$ (at both DC and Nyquist), not by the window's sidelobe floor, so it lands at
   −40 dB rather than −60 dB.

## Next

- Back to [article 09](../curriculum/02_advanced/09-fir-design.md)
- Continue to [article 10 solutions](10_solutions.md)
