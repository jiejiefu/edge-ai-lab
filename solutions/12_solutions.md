---
title_en: "Multirate Signal Processing and Filter Banks: Exercise Solutions (Part 12)"
title: "多速率訊號處理與濾波器組：練習解答（系列第十二篇）"
author: "Signal Processing Team"
date: "2026-05-18"
layout: article
tags:
  - signal-processing
  - exercises
  - multirate
  - aliasing
  - polyphase
  - filter-banks
  - perfect-reconstruction
---

> **← [系列目錄](README.md)**

> **← [Series index](README.md)**


本篇是[第十二篇正文](../curriculum/02_advanced/12-multirate.md)三道練習的完整解答。每一道都附上可直接
執行的程式碼（`solutions/12_solutions_demo.py`），程式會印出本文件引用的每一個數字。
`COMPONENTS`、`alias_fold()` 與 `pr_filter_bank()` 全部照抄正文（`pr_filter_bank` 是複製
過來而非跨目錄 import），因此數字與正文表格可直接對照。

Runnable code: `python3.10 solutions/12_solutions_demo.py`

> This is the full worked solution to the three exercises in
> [article 12](../curriculum/02_advanced/12-multirate.md). Every number quoted below is printed by
> the companion script.
>
> **Two of the exercise's predictions did not survive measurement; both are corrected below.**
>
> | Exercise claim | Measured |
> |---|---|
> | Ex. 1: the phases give any 50 Hz amplitude between $1.3$ and $1.7$ | **both ends wrong** — the reachable set over the 450 Hz phase alone is **[1.1039, 1.5039]**, and **1.7 is impossible**: the triangle inequality caps the sum at $1.0+0.3+0.2 = 1.5$ |
> | Ex. 2: rebuild the old cutoff as `firwin(101, 1/(2*max(UP, DOWN)))` | **the recipe is incomplete** — that gives −68.18 dB at 150 Hz, not the quoted −63.43 dB. Keeping the Kaiser(5) window and the $\times$ UP scaling reproduces all three quoted numbers to 0.01 dB |
>
> Everything else is confirmed: the fold table, the "56 of 64 combinations are wrong"
> count, the case-(b) delay of 58, the wavelet sweep, and the $\mathrm{PAD\_MULT}=0$ result.

---

## 練習 1：掃描降取樣倍數 $M$，驗證相量預測的正負號

### 做法

照練習指定跑 $M = 2,3,4,5,6$，用 `alias_fold()` 印出每個成分的摺疊頻率與相位符號，
再量測直接降取樣之後 50 Hz 的振幅。關鍵是**怎麼比**：512 點的記錄只含 25.6 個共同週期，
單一 DFT bin 會帶進相鄰純音的洩漏，所以原始讀數一律偏低約 1%。把同一筆記錄讀到的
「**單獨的 50 Hz 成分**」當作共同因子除掉，洩漏就被消掉了，剩下的才是相量預測本身。

### 量測結果：摺疊位置與相位符號

| $M$ | $f_s'$ (Hz) | 50 Hz | 150 Hz | 300 Hz | 450 Hz |
|---|---|---|---|---|---|
| 2 | 500.0000 | 50.00 (+) | 150.00 (+) | **200.00 (−)** | **50.00 (−)** |
| 3 | 333.3333 | 50.00 (+) | 150.00 (+) | **33.33 (−)** | **116.67 (+)** |
| 4 | 250.0000 | 50.00 (+) | **100.00 (−)** | 50.00 (+) | 50.00 (−) |
| 5 | 200.0000 | 50.00 (+) | **50.00 (−)** | 100.00 (−) | 50.00 (+) |
| 6 | 166.6667 | 50.00 (+) | **16.67 (−)** | 33.33 (−) | 50.00 (−) |

與練習的表格逐格相符，包括它特別標出的兩格：$M = 2$ 時 300 Hz 摺到 **200 Hz 而非
100 Hz**（餘數是 $300 - 500$，為負），$M = 3$ 時**沒有任何**成分落到 50 Hz 上。

### 量測結果：50 Hz 振幅

| $M$ | 誰落在 50 Hz | 解析相量和 | 實測 | 單獨的 50 Hz | 除掉洩漏後 |
|---|---|---|---|---|---|
| 2 | 50 Hz $+$1.0 與 450 Hz $-$0.2 | **+0.8000** | 0.796875 | 0.996094 | **0.800000** |
| 3 | 只有 50 Hz $+$1.0 | **+1.0000** | 0.994196 | 0.994152 | **1.000044** |
| 4 | 50 Hz $+$1.0、300 Hz $+$0.3、450 Hz $-$0.2 | **+1.1000** | 1.095754 | 0.996098 | **1.100047** |
| 5 | 50 Hz $+$1.0、150 Hz $-$0.5、450 Hz $+$0.2 | **+0.7000** | 0.693204 | 0.990291 | **+0.700000** |
| 6 | 50 Hz $+$1.0 與 450 Hz $-$0.2 | **+0.8000** | 0.790771 | 0.988372 | **0.800074** |

除掉共同洩漏因子之後，預測與量測的差是 $4.6\times10^{-7}$ 到 $4.7\times10^{-5}$，
$M = 5$ 那格甚至是 $6.7\times10^{-16}$（剛好等於浮點極限）。**相量預測被驗證到小數第五位。**

而且傷害**不對稱**：$M = 2$ 與 $M = 6$ 讓 50 Hz 只剩 80%、$M = 5$ 只剩 70%，
$M = 4$ 卻讓它**多出 10%**。練習只說 $M = 4$ 是 $+0.82$ dB 的誤差，但實際上五個 $M$ 裡
有四個是**虧損**，只有一個是增益。

### 相位參數化：預測的 $[1.3, 1.7]$ 兩端都錯

$M = 4$，只掃 450 Hz 成分的相位（其他三個保持 0），50 Hz 振幅的可達範圍：

$$
\boxed{[\,1.1039,\ 1.5039\,]}
$$

練習說「從 $1.5 - 0.2 = 1.3$ 到 $1.5 + 0.2 = 1.7$」。兩端都不對：

- **1.7 不可能。** 50 Hz 上疊了三個相量，振幅 1.0、0.3、0.2。三角不等式給出上界
  $1.0 + 0.3 + 0.2 = 1.5$。**1.7 是把 0.2 加了兩次。**
- **1.3 不是下界。** 若只有 450 Hz 的相位在動，其貢獻是 $0.2 e^{j\theta}$，
  所以總振幅是 $\lvert 1.3 + 0.2 e^{j\theta}\rvert$，其下界是 $\lvert 1.3 - 0.2\rvert = 1.1$，
  不是 1.3。1.3 只是中間某一個值。
- 而且用 $\sin$ 輸入時的基準本來就不是 1.5：450 Hz 摺疊過來的餘數是負的，相位已經是
  $\pi$，所以原點是 **1.1**（$1.0 + 0.3 - 0.2$）。把三個相位全部掃過（$13^3$ 網格），
  可達集合是 **[0.5067, 1.5083]**，對應解析界
  $\max(2\times 1.0 - 1.5,\ 0) = 0.5$ 到 $1.5$。**同一組振幅、三倍擺幅，全部由相位決定。**

### 為什麼是相量和

降取樣 $M$ 讓記錄變成 $x[m] = \sin(2\pi f m/f_s')$。把 $f/f_s'$ 寫成 $q + r$，$q$ 整數、
$\lvert r\rvert \le 1/2$：

$$
\sin\!\left(2\pi\left(q + r\right)m\right) = \sin(2\pi q m)\cos(2\pi r m)
= \operatorname{sign}(r)\,\sin(2\pi\lvert r\rvert m)
$$

$q$ 是整數所以 $\sin(2\pi q m) = 0$ 那一項消失，剩下的正弦帶上 $\operatorname{sign}(r)$。
**摺疊後的頻率是 $\lvert r\rvert$，振幅的正負號由餘數的符號決定。** 這就是為什麼
$M$ 一變，正負號就跳：$M = 4$ 時 450 Hz 的餘數是 $-50$，$M = 5$ 時變成 $+50$。

### 陷阱

- **「$f_2$ 混疊到 $f_1$」這句話不完整。** $M = 5$ 時 150 Hz 與 450 Hz 與 50 Hz 全部
  疊在 50 Hz 上，但三者貢獻 $+1.0$、$-0.5$、$+0.2$，總和 **0.7**。若相位排列不利，
  同樣的振幅可以給出 $\max(2\times1.0 - 1.7, 0) = 0.3$。**振幅的清單不等於答案。**
- **原始讀數全部偏低約 1%**，那是洩漏不是濾波器行為（$M = 3$ 的「乾淨」情形也是
  0.9942）。不把它除掉就會把預測誤差誤判成 $O(1\times10^{-2})$ 的物理效應。
- **餘數接近 0 時符號會翻。** 例如 $M = 3$ 時 450 Hz 摺到 116.67 Hz，餘數 +116.67；
  若 $f$ 剛好等於 $q f_s'$ 附近的整數倍，餘數在 $+0$ 與 $-0$ 之間跳動，而 $\operatorname{sign}(0) = 0$
  會給出「振幅消失」——這是摺疊頻率與 $f_s/2$ 共線時的退化情形，實務上要小心。

![練習 1：三個面板。(a) 摺疊頻率與相位符號的對照表（$M$ 為列、成分為欄，紅框標出落在 50 Hz 的格子）；(b) 相量預測與實測在 $M$ 上的比較，洩漏校正後重合到小數第五位；(c) 只掃 450 Hz 相位時 50 Hz 振幅的可達區間，以及三角不等式上界 1.5 與解析下界 0.5。](assets/solutions/sol12_alias_signs.png)

*Exercise 1 — three panels. (a) The folded frequency and phase sign for every component at every $M$, with the cells that land on 50 Hz boxed in red. (b) The phasor prediction against the measurement across $M$, agreeing to five decimals once the leakage is divided out. (c) The reachable 50 Hz amplitude as the 450 Hz phase alone is swept, with the triangle-inequality bound 1.5 and the analytic lower bound 0.5.*

### Method

Run $M = 2,3,4,5,6$ as the exercise specifies, use `alias_fold()` to print each component's folded
frequency and phase sign, then measure the 50 Hz amplitude after direct downsampling. The
critical question is **how to compare**: a 512-point record holds only 25.6 common periods, and a
single DFT bin then picks up leakage from the neighbouring tone, so the raw reading is always
about 1 % low. Dividing by the "**isolated 50 Hz component**" measured on the same record
removes that leakage, and what is left is the phasor prediction itself.

### Measured results: folded positions and phase signs

| $M$ | $f_s'$ (Hz) | 50 Hz | 150 Hz | 300 Hz | 450 Hz |
|---|---|---|---|---|---|
| 2 | 500.0000 | 50.00 (+) | 150.00 (+) | **200.00 (−)** | **50.00 (−)** |
| 3 | 333.3333 | 50.00 (+) | 150.00 (+) | **33.33 (−)** | **116.67 (+)** |
| 4 | 250.0000 | 50.00 (+) | **100.00 (−)** | 50.00 (+) | 50.00 (−) |
| 5 | 200.0000 | 50.00 (+) | **50.00 (−)** | 100.00 (−) | 50.00 (+) |
| 6 | 166.6667 | 50.00 (+) | **16.67 (−)** | 33.33 (−) | 50.00 (−) |

This agrees cell for cell with the exercise's table, including the two cells it singles out: at
$M = 2$ the 300 Hz component folds to **200 Hz and not 100 Hz** (the remainder is $300 - 500$,
which is negative), and at $M = 3$ **no** component at all lands on 50 Hz.

### Measured results: the 50 Hz amplitude

| $M$ | what lands on 50 Hz | analytic phasor sum | measured | isolated 50 Hz | after removing leakage |
|---|---|---|---|---|---|
| 2 | 50 Hz $+$1.0 and 450 Hz $-$0.2 | **+0.8000** | 0.796875 | 0.996094 | **0.800000** |
| 3 | only 50 Hz $+$1.0 | **+1.0000** | 0.994196 | 0.994152 | **1.000044** |
| 4 | 50 Hz $+$1.0, 300 Hz $+$0.3, 450 Hz $-$0.2 | **+1.1000** | 1.095754 | 0.996098 | **1.100047** |
| 5 | 50 Hz $+$1.0, 150 Hz $-$0.5, 450 Hz $+$0.2 | **+0.7000** | 0.693204 | 0.990291 | **+0.700000** |
| 6 | 50 Hz $+$1.0 and 450 Hz $-$0.2 | **+0.8000** | 0.790771 | 0.988372 | **0.800074** |

Once the common leakage factor is divided out, prediction and measurement differ by
$4.6\times10^{-7}$ to $4.7\times10^{-5}$, and the $M = 5$ cell is $6.7\times10^{-16}$ — exactly
the floating-point limit. **The phasor prediction is verified to the fifth decimal.**

And the damage is **asymmetric**: $M = 2$ and $M = 6$ leave only 80 % of the 50 Hz component,
$M = 5$ leaves 70 %, while $M = 4$ gives it **10 % extra**. The exercise mentions only the
$+0.82$ dB error at $M = 4$, but in fact four of the five $M$ are **losses** and only one is a
gain.

### Phase parameterisation: both ends of the predicted $[1.3, 1.7]$ are wrong

$M = 4$, sweeping only the phase of the 450 Hz component (the other three stay at 0): the
reachable range of the 50 Hz amplitude is

$$
\boxed{[\,1.1039,\ 1.5039\,]}
$$

The exercise says "from $1.5 - 0.2 = 1.3$ to $1.5 + 0.2 = 1.7$". Both ends are wrong:

- **1.7 is impossible.** Three phasors land on 50 Hz, with amplitudes 1.0, 0.3 and 0.2. The
  triangle inequality caps the sum at $1.0 + 0.3 + 0.2 = 1.5$. **1.7 counts the 0.2 twice.**
- **1.3 is not a lower bound.** If only the 450 Hz phase moves, its contribution is
  $0.2 e^{j\theta}$, so the total amplitude is $\lvert 1.3 + 0.2 e^{j\theta}\rvert$ and its lower
  bound is $\lvert 1.3 - 0.2\rvert = 1.1$, not 1.3. The 1.3 is just some value in between.
- And the origin for a `sin` input was never 1.5 to begin with: the 450 Hz component folds in with
  a negative remainder, so its phase is already $\pi$ and the origin is **1.1**
  ($1.0 + 0.3 - 0.2$). Sweeping all three phases (a $13^3$ grid) gives a reachable set of
  **[0.5067, 1.5083]**, matching the analytic bounds $\max(2\times 1.0 - 1.5,\ 0) = 0.5$ to 1.5.
  **Same amplitudes, three times the swing, all of it decided by the phases.**

### Why it is a phasor sum

Downsampling by $M$ turns the record into $x[m] = \sin(2\pi f m/f_s')$. Writing $f/f_s'$ as
$q + r$ with $q$ an integer and $\lvert r\rvert \le 1/2$,

$$
\sin\!\left(2\pi\left(q + r\right)m\right) = \sin(2\pi q m)\cos(2\pi r m)
= \operatorname{sign}(r)\,\sin(2\pi\lvert r\rvert m)
$$

$q$ is an integer, so the $\sin(2\pi q m) = 0$ term drops out and the sine that remains carries
$\operatorname{sign}(r)$. **After folding the frequency is $\lvert r\rvert$ and the sign of the
amplitude is decided by the sign of the remainder.** That is why the sign jumps as $M$ changes:
at $M = 4$ the remainder of 450 Hz is $-50$, at $M = 5$ it becomes $+50$.

### Pitfalls

- **"$\,f_2$ aliases into $f_1$" is an incomplete statement.** At $M = 5$ the 150 Hz, 450 Hz and
  50 Hz components all pile onto 50 Hz, but they contribute $+1.0$, $-0.5$ and $+0.2$ for a total
  of **0.7**. With an unfavourable phase arrangement the same amplitudes can give
  $\max(2\times1.0 - 1.7, 0) = 0.3$. **A list of amplitudes is not an answer.**
- **Every raw reading is about 1 % low**, which is leakage and not filter behaviour (the "clean"
  case at $M = 3$ is 0.9942 too). Not dividing it out would mistake the prediction error for a
  physical effect of order $O(1\times10^{-2})$.
- **The sign flips when the remainder approaches 0.** For example at $M = 3$ the 450 Hz component
  folds to 116.67 Hz with remainder +116.67; if $f$ is exactly an integer multiple near
  $q f_s'$, the remainder flips between $+0$ and $-0$, and $\operatorname{sign}(0) = 0$ reports an
  "amplitude that vanished" — the degenerate case of a folded frequency coinciding with $f_s/2$,
  which needs care in practice.

---

## 練習 2：掃描 $(L, M)$，並把舊公式的代價量出來

### 量測結果：64 組的完整掃描

| 量 | 值 |
|---|---|
| 兩式**相同**的組數 | **8 組，全部是 $L = 1$**（$(1,1)$ 到 $(1,8)$） |
| 舊式偏低的組數 | **56 組** |
| 新／舊的比值範圍 | **2.000 到 8.000** |
| 比值的確切形式 | **新／舊 $= L$ 恆成立**（56 組全部驗證到機器精度） |

練習的三個數字（只在 $L = 1$ 相等、其餘 56 組偏低、比值 2.000–8.000）**全部成立**。
而且比值不是散落的：這是代數，不是巧合。

$$
\frac{\min\!\left(f_s/2,\ (L/M)f_s/2\right)}{\min\!\left(f_s/2L,\ f_s/2M\right)}
= \frac{f_s\min(1,\,L/M)}{f_s/\max(L,M)} = \min(1,L/M)\cdot\max(L,M) = L
$$

$L \le M$ 時 $\min(1,L/M) = L/M$ 而 $\max(L,M) = M$，乘積 $= L$；$L > M$ 時兩項分別是
$1$ 與 $L$，乘積也 $= L$。所以 $L = 1$ 是**唯一**可能相等的值，而且這與搜索範圍
$\{1..8\}$ 無關。

最具殺傷力的一組：

| $L$ | $M$ | 正確截止 | 舊式截止 |
|---|---|---|---|
| **4** | **1** | **500.00 Hz** | **125.00 Hz** |
| 4 | 5 | 400.00 Hz | 100.00 Hz |
| 8 | 1 | 500.00 Hz | 62.50 Hz |
| 1 | 5 | 100.00 Hz | 100.00 Hz |
| 1 | 8 | 62.50 Hz | 62.50 Hz |

$L = 4, M = 1$（純內插，輸出取樣率不變，可用頻帶 $0 \to 500$ Hz）：舊式給
$\min(125, 500) = 125$ Hz，**保留 25% 的可用頻帶，砍掉其餘 75%**。

### 把錯誤做成一個量測

按練習要求重新設計截止在舊公式給的 100 Hz 的複合濾波器。**練習給的配方不完整**：
`firwin(101, 1/(2*max(UP, DOWN)))` 沒有窗函數也沒有 $\times$ UP 的縮放，DC 增益是 1.0000
而不是 4.0000，在 150 Hz 給出 **−68.18 dB** 而不是引用的 −63.43 dB——差的那 12.04 dB
完全來自 DC 增益，與截止無關。把 Kaiser(5) 窗與 $\times$ UP 都保留（也就是
`firwin(101, 1/10, window=("kaiser", 5.0)) * 4`），三個數字全部重現：

| 成分 | 正確截止的核，在 $f_s$ = 1000 Hz | 舊截止的核 | 練習引用 |
|---|---|---|---|
| 150 Hz | −57.00 dB | **−63.43 dB** | −63.43 ✓ |
| 300 Hz | −66.45 dB | **−73.03 dB** | −73.03 ✓ |
| 450 Hz | −70.20 dB | **−76.47 dB** | −76.47 ✓ |

**練習的算術是對的，配方漏了兩樣東西。** 這也說明為什麼正文堅持要先把濾波器
「證明」出來：如果按字面配方重建，得到的是一條形狀合理但增益差 12 dB 的曲線，
而圖照樣漂亮。

### 真正的代價：受害的是 300 Hz，不是 450 Hz

把 $|H|$ 放在它真正執行的速率 $L f_s = 4000$ Hz 上求值，並且用端到端增益 $\lvert H\rvert / 4$
（零戳已經除掉一個 $L$）：

| 成分 | 正確截止 | 舊截止 | 差 | 判定 |
|---|---|---|---|---|
| 50 Hz | +0.01 dB | −0.01 dB | −0.02 | 兩者都保留 |
| 150 Hz | −0.00 dB | −0.27 dB | −0.27 | 兩者都保留 |
| **300 Hz** | **−0.01 dB** | **−57.75 dB** | **−57.74** | **舊截止殺掉本來該保留的** |
| 450 Hz | −30.57 dB | −67.95 dB | −37.37 | 兩者都拒絕（正確行為） |

練習的論點成立，但**受害者是 300 Hz 而不是 150 Hz**。300 Hz 稳稳落在 400 Hz 的可用頻帶
內，正確截止以 −0.01 dB 放它過去，舊截止把它壓到 **−57.75 dB**。450 Hz 本來就該被
去掉，所以「截止偏低」在它身上**沒有任何代價**。

一句話：**截止偏低不危險，該丟的照樣丟得掉；危險的是本來該留的留不住。**
這也是為什麼「低 4 倍」比「數值不巧」嚴重得多——它的損失全落在信號上。

### 陷阱

- **兩個截止都在 $f_s$ 上求值是錯的。** 正文的第二個真實錯誤就在這裡：$h$ 的係數是依
  輸入取樣率設計的，但 `upfirdn` 在 $L f_s = 4000$ Hz 下套用它。練習引用的
  −57.00 / −66.45 / −70.20 dB 正是「在錯誤的速率上求值」的結果，所以它們描述的是
  一個**不存在的系統**。正確的端到端數字是 +0.01 / −0.00 / −0.01 / **−30.57** dB。
- **比較截止時必須固定其他一切。** 少了窗函數與 $\times$ UP，比較的就不是截止而是
  DC 增益，差 12.04 dB。**做 A/B 比較時，改的東西必須只有一個。**
- **舊式的錯在原則上，不在數值上。** $f_s / (2\max(L,M))$ 裡**完全沒有 $L/M$**，
  而輸出取樣率完全由 $L/M$ 決定。所以一個正確的截止不可能與 $L/M$ 無關；這比
  「$L=4,M=5$ 差 4 倍」這種個案強得多。
- **50 Hz 在兩種截止下都是 +0.01 與 −0.01 dB。** 低截止並不會讓**任何**帶內成分
  變好；如果哪天你發現低截止讓某個成分通過了，那不是截止的功勞，是**響應振盪**
  （本圖 (b) 面板在 500 Hz 以上那些規則的起伏就是）。

![練習 2：三個面板。(a) 64 組 $(L, M)$ 的新／舊比值散點圖，顏色即比值且等於 $L$，$L = 1$ 的八組標為兩式相等；(b) 正確截止與舊截止的端到端增益 $|H|/L$，300 Hz 的落差 −57.7 dB 與 450 Hz 兩者皆拒絕；(c) 逐成分的柱狀比較。](assets/solutions/sol12_cutoff_sweep.png)

*Exercise 2 — three panels. (a) The new/old ratio over all 64 $(L, M)$ combinations, coloured by the ratio, which equals $L$; the eight $L = 1$ cases marked as the ones where the formulas agree. (b) End-to-end gain $|H|/L$ of the correct and old cutoffs: the 300 Hz component falls 57.7 dB while the 450 Hz one is rejected either way. (c) The same comparison component by component.*

### Measured results: the full sweep over the 64 combinations

| Quantity | Value |
|---|---|
| number of combinations where the two formulas **agree** | **8, all of them $L = 1$** ($(1,1)$ to $(1,8)$) |
| number of combinations where the old one is too low | **56** |
| range of the new/old ratio | **2.000 to 8.000** |
| exact form of the ratio | **new/old $= L$ identically** (all 56 verified to machine precision) |

All three of the exercise's numbers (equal only at $L = 1$, 56 too low otherwise, ratio
2.000–8.000) **hold**. And the ratio is not scattered across the grid: that is algebra, not
coincidence, and the algebra below shows why.

$$
\frac{\min\!\left(f_s/2,\ (L/M)f_s/2\right)}{\min\!\left(f_s/2L,\ f_s/2M\right)}
= \frac{f_s\min(1,\,L/M)}{f_s/\max(L,M)} = \min(1,L/M)\cdot\max(L,M) = L
$$

For $L \le M$, $\min(1,L/M) = L/M$ and $\max(L,M) = M$, whose product is $= L$; for $L > M$ the
two factors are $1$ and $L$, again giving $= L$. So $L = 1$ is the **only** value at which equality
is possible, and that is independent of the search range $\{1..8\}$.

The most damaging case:

| $L$ | $M$ | correct cutoff | old cutoff |
|---|---|---|---|
| **4** | **1** | **500.00 Hz** | **125.00 Hz** |
| 4 | 5 | 400.00 Hz | 100.00 Hz |
| 8 | 1 | 500.00 Hz | 62.50 Hz |
| 1 | 5 | 100.00 Hz | 100.00 Hz |
| 1 | 8 | 62.50 Hz | 62.50 Hz |

Take $L = 4, M = 1$ (pure interpolation, unchanged output rate, usable band $0 \to 500$ Hz): the
old formula gives $\min(125, 500) = 125$ Hz, **keeping 25 % of the usable band and discarding the
other 75 %.**

### Turning the error into a measurement

As the exercise requires, redesign the composite filter with its cutoff at the 100 Hz the old
formula gives. **The recipe the exercise supplies is incomplete**:
`firwin(101, 1/(2*max(UP, DOWN)))` has neither a window nor the $\times$ UP scaling, so its DC
gain is 1.0000 rather than 4.0000 and it delivers **−68.18 dB** at 150 Hz rather than the quoted
−63.43 dB — the missing 12.04 dB comes entirely from the DC gain and has nothing to do with the
cutoff. Keeping the Kaiser(5) window and the $\times$ UP (that is,
`firwin(101, 1/10, window=("kaiser", 5.0)) * 4`) reproduces all three numbers:

| Component | kernel with the correct cutoff, at $f_s$ = 1000 Hz | kernel with the old cutoff | exercise quotes |
|---|---|---|---|
| 150 Hz | −57.00 dB | **−63.43 dB** | −63.43 ✓ |
| 300 Hz | −66.45 dB | **−73.03 dB** | −73.03 ✓ |
| 450 Hz | −70.20 dB | **−76.47 dB** | −76.47 ✓ |

**The exercise's arithmetic is right; the recipe is missing two things.** That is also why the
article insists on "proving" the filter first: rebuild it from the literal recipe and you get a
curve with a perfectly plausible shape and a gain 12 dB wrong, and the figure of it looks just as
convincing as the correct one.

### The real cost: the victim is 300 Hz, not 450 Hz

Evaluate $|H|$ at the rate it actually runs at, $L f_s = 4000$ Hz, and use the end-to-end gain
$\lvert H\rvert / 4$ (the zero-stuffing has already removed one factor of $L$):

| Component | correct cutoff | old cutoff | difference | verdict |
|---|---|---|---|---|
| 50 Hz | +0.01 dB | −0.01 dB | −0.02 | both keep it |
| 150 Hz | −0.00 dB | −0.27 dB | −0.27 | both keep it |
| **300 Hz** | **−0.01 dB** | **−57.75 dB** | **−57.74** | **the old cutoff kills what should be kept** |
| 450 Hz | −30.57 dB | −67.95 dB | −37.37 | both reject it (correct behaviour) |

The exercise's argument holds, but **the victim is 300 Hz rather than 150 Hz**. The 300 Hz
component sits comfortably inside the 400 Hz usable band, the correct cutoff passes it at
−0.01 dB, and the old cutoff crushes it to **−57.75 dB**. The 450 Hz component had to be removed
anyway, so a cutoff that is too low costs **nothing at all** on it.

In one sentence: **a cutoff that is too low is not dangerous — what should be discarded is still
discarded; what is dangerous is failing to keep what should be kept.** That is also why "four
times too low" is far more serious than "an unlucky number": its whole loss falls on the signal
band, and nothing of it falls on the band that was supposed to be removed.

### Pitfalls

- **Evaluating both cutoffs at $f_s$ is wrong.** The article's second real error is right here:
  $h$ is designed for the input sampling rate, but `upfirdn` applies it at $L f_s = 4000$ Hz.
  The −57.00 / −66.45 / −70.20 dB the exercise quotes are precisely the result of "evaluating at
  the wrong rate", so they describe a system that does not exist. The correct end-to-end numbers
  are +0.01 / −0.00 / −0.01 / **−30.57** dB.
- **When comparing cutoffs, hold everything else fixed.** Without the window and the $\times$ UP
  you are not comparing cutoffs but DC gains, which differ by 12.04 dB. **In an A/B comparison
  the only thing that may change is the thing under test.**
- **The old formula is wrong in principle, not in value.** There is **no $L/M$ at all** inside
  $f_s / (2\max(L,M))$, yet the output rate is entirely determined by $L/M$. So a correct cutoff
  cannot possibly be independent of $L/M$; that is a much stronger statement than the single case
  "$L=4,M=5$ differs by a factor 4".
- **50 Hz is +0.01 and −0.01 dB under both cutoffs.** A low cutoff does not make **any** in-band
  component better; if you ever find that a low cutoff let something through, that is not the
  cutoff's doing but **response ripple** (the regular undulations above 500 Hz in panel (b) of
  the figure are exactly that).

---

## 練習 3：親手破壞濾波器組，把三個原始缺陷的代價量出來

### 做法

`pr_filter_bank()` 直接從正文複製過來，並且保留正文那兩個真參數 `synth` 與 `pad_mult`，
所以三種破壞方式可以在同一份碼上切換。四個實驗的延遲**全部由脈衝量測**得到，不假設。

### 量測結果

訊號功率 0.687774，訊號功率的一個 ulp 是 1.527164e−16：

| 情況 | 量測延遲 | MSE | ulp 數 | rms 誤差 (dB) | MSE／功率 |
|---|---|---|---|---|---|
| **(a) 完整實作** | **64** | **1.597837e−32** | **1.05e−16** | **−316.34** | 2.323e−32 |
| (b) 拿掉合成濾波 | **58** | **1.470155** | **9.63e+15** | +3.30 | 2.138 |
| (c) 拿掉延遲補償 | 64 | **1.154602** | **7.56e+15** | +2.25 | 1.679 |
| (d) 兩者都拿掉 | 58 | **1.284288** | **8.41e+15** | +2.71 | 1.867 |

練習的 (a) 與 (b) 兩個數字**完全重現**（延遲 64 / 58、MSE 1.597837e−32 / 1.470155、
9.63e+15 ulp）。(c) 與 (d) 的迴歸值是本解答新增的。

**只有 (a) 在 ulp 尺度上是零。** 而且 (b)(c)(d) 的 MSE 都**大於訊號功率 0.687774**：
殘差不只是「可見」，重建已經發散。

### (b) 為什麼延遲變成 58

完整的 bank 裡，$\hat{x}[n] = (y_0 \uparrow 2) * g_0 + (y_1 \uparrow 2) * g_1$，
分析濾波器與合成濾波器各自的群延遲互相抵消，所以整組的內在延遲為 0，量到的 64 **全部**
來自前導補零。拿掉合成濾波之後只剩分析濾波器，它們的群延遲不再被抵消，於是脈衝峰位移了
**6 個樣本**（$64 - 58 = 6$，即 8 taps 濾波器的一半再減去濾波器對稱性）。

這正是「用脈衝量測而不是假設」的理由：**如果你假設延遲永遠等於補零長度，情形 (b) 就會
被對齊到錯的位置，殘差會更大而不是更小。**

### (c) 為什麼一個 64 樣本的位移會這麼貴

`XHAT[:N]` 得到的**不是**乾淨的 64 樣本位移：前 64 個輸出是濾波器對補零的前振鈴，
最大幅值只有 **6.072e−18**，也就是什麼都沒有。所以誤差分成兩塊：

| 區塊 | MSE |
|---|---|
| 前 64 個樣本（拿「什麼都沒有」去比訊號） | **0.687774** |
| 其餘 448 個（拿訊號去比延遲 64 的自己） | **1.221291** |

而後一塊剛好是教科書公式：

$$
\text{MSE} = 2P - 2r(\tau),\qquad P = 0.6878,\quad r(64) = +0.078108
\;\Rightarrow\; 1.2193
$$

實測 1.221291。**純位移的誤差下限是 0 dB**——誤差和訊號一樣大，因為兩個波形在那個落後量
上幾乎不相關。沒有部分得分。

### 小波掃描：驗證的是結構，不是那組濾波器

| 小波 | taps | 量測延遲 | $=$ PAD_MULT × taps | MSE | ulps |
|---|---|---|---|---|---|
| db1 | 2 | 16 | 8 × 2 | 1.8390e−32 | 1.20e−16 |
| **db4** | 8 | **64** | 8 × 8 | **1.5978e−32** | **1.05e−16** |
| db6 | 12 | 96 | 8 × 12 | 1.9179e−32 | 1.26e−16 |
| sym4 | 8 | 64 | 8 × 8 | 9.2665e−26 | 6.07e−10 |
| coif3 | 18 | 144 | 8 × 18 | 2.5745e−32 | 1.69e−16 |

五個全部遠低於一個 ulp（最差的 sym4 是 6.07e−10），量測延遲**恰好等於**
`PAD_MULT × taps`（16、64、96、144），再次印證內在延遲為 0。**這證明了本文驗證的是濾波器組的
結構，而不是恰好這組濾波器。**

### `PAD_MULT = 0`

| 量 | 值 |
|---|---|
| 脈衝量測的延遲 | **0**（最直接的證明） |
| 輸出長度 | **519** |
| 舊位移 64 處 | **切不出完整視窗**（$64 + 512 = 576 > 519$） |
| 最佳對齊（遍歷全部 8 個位移） | 位移 0，**MSE 0.000380**（對訊號功率 **−65.16 dB**） |
| 只去掉兩端各 8 個樣本後的內部 MSE | **1.599031e−32**（**−632.67 dB**，仍然精確） |

**全部誤差都在 16 個邊緣樣本裡（記錄的 3.1%）**，內部 496 個樣本一點都沒錯。
所以前導補零有兩個同時成立的理由：把記錄邊界排除在濾波器之外，以及讓
「延遲 = 補零長度」這個量測乾淨成立。沒有補零時延遲量測更誠實了，但固定位移的比較
變成不可能——**這是真實的代價，不是技術細節**。

### 陷阱

- **報告 MSE 一定要附浮點脈絡。** 1.597837e−32 這個數字本身沒有意義（把一行無關程式碼
  的引數順序對調就會變成 1.401023e−32）。有意義的是 **1.05e−16 個 ulp**，小於一次浮點
  捨入，所以重構在雙精度下是精確的。反過來，1.470155 這個數字**同樣**不能單獨引用：
  沒有人知道它是「訊號功率的 2.1 倍」。**ulps 是可比較的量，MSE 不是。**
- **(b) 的殘差大於訊號功率**，所以別用「誤差百分比」描述它——百分比的分母（訊號功率）
  小於分子。一個更好的描述是「誤差功率是訊號功率的 2.138 倍」。
- **四種情況裡最差的不是 (b)。** (b) 的 ulp 數最大（9.63e+15），但 (c) 的 MSE 最小
  （1.154602），因為一個純位移的誤差有上限 $2P$，而錯誤的合成濾波沒有上限。
  **用 ulps 排序和用 MSE 排序會給出不同的名次**——這不是矛盾，是因為一個量的是
  相對浮點精度，另一個量的是絕對能量。
- **修好一個缺陷不等於修好系統。** (d) 同時壞兩處，MSE 1.284288 **比只壞一處的 (b)
  還小**。兩個缺陷可以互相抵銷，所以逐個驗證、逐個定價，比只看最後的數字可靠。

![練習 3：三個面板。(a) 四種情況的重建誤差（以訊號功率的 ulp 為單位，對數軸），一個 ulp 與「誤差等於訊號功率」兩條參考線；(b) 四條波形疊在同一時間窗上，(a) 與原訊號重合、(c) 是時間位移、(b) 是另一個訊號；(c) 五個小波的分析濾波器與整組傳遞函數 $|T|$，灰色是另外四組低通。](assets/solutions/sol12_bank_breakdown.png)

*Exercise 3 — three panels. (a) The reconstruction error of the four cases in ulps of the signal power, logarithmic, with the one-ulp line and the "error equals the signal power" line marked. (b) Four waveforms on one time window: (a) coincides with the original, (c) is a pure time shift, (b) is a different signal. (c) The analysis filters of five wavelets and the bank's transfer function $|T|$, the other four low-passes in grey.*

### Method

`pr_filter_bank()` is copied over verbatim from the article and keeps the article's two real
parameters `synth` and `pad_mult`, so the three ways of breaking it can be switched on the same
code. The delays of all four experiments are obtained **entirely from impulse measurements** —
none is assumed.

### Measured results

The signal power is 0.687774, and one ulp of the signal power is 1.527164e−16:

| Case | measured delay | MSE | number of ulps | rms error (dB) | MSE/power |
|---|---|---|---|---|---|
| **(a) complete implementation** | **64** | **1.597837e−32** | **1.05e−16** | **−316.34** | 2.323e−32 |
| (b) synthesis filter removed | **58** | **1.470155** | **9.63e+15** | +3.30 | 2.138 |
| (c) delay compensation removed | 64 | **1.154602** | **7.56e+15** | +2.25 | 1.679 |
| (d) both removed | 58 | **1.284288** | **8.41e+15** | +2.71 | 1.867 |

The exercise's two numbers for (a) and (b) **reproduce exactly** (delay 64 / 58, MSE
1.597837e−32 / 1.470155, 9.63e+15 ulps). The regression values for (c) and (d) are new in this
solution.

**Only (a) is zero at ulp scale.** And the MSE of (b), (c) and (d) all **exceed the signal power
of 0.687774**: the residual is not merely "visible", the reconstruction has diverged.

### (b) Why the delay becomes 58

In the complete bank, $\hat{x}[n] = (y_0 \uparrow 2) * g_0 + (y_1 \uparrow 2) * g_1$, and the
group delays of the analysis and synthesis filters cancel each other, so the intrinsic delay of
the whole bank is 0 and the measured 64 comes **entirely** from the leading zero-stuffing. With
the synthesis filter removed only the analysis filters are left, their group delays are no longer
cancelled, and the impulse peak moves by **6 samples** ($64 - 58 = 6$, i.e. half of an 8-tap
filter less the filter's own symmetry).

That is exactly why the delay is measured with an impulse rather than assumed: **if you assume the
delay is always the padding length, case (b) gets aligned at the wrong position and the residual
gets larger instead of smaller.**

### (c) Why a 64-sample shift is so expensive

`XHAT[:N]` does **not** give a clean 64-sample shift: the first 64 outputs are the filter's
pre-ringing on the zeros, with a largest amplitude of only **6.072e−18**, i.e. nothing at all. So
the error splits into two parts:

| Block | MSE |
|---|---|
| the first 64 samples (comparing "nothing at all" with the signal) | **0.687774** |
| the remaining 448 (comparing the signal with itself delayed by 64) | **1.221291** |

and the second block is exactly the textbook formula:

$$
\text{MSE} = 2P - 2r(\tau),\qquad P = 0.6878,\quad r(64) = +0.078108
\;\Rightarrow\; 1.2193
$$

Measured: 1.221291. **The error floor of a pure shift is 0 dB** — the error is as large as the
signal, because the two waveforms are almost uncorrelated at that lag. There is no partial credit.

### The wavelet sweep: what it verifies is the structure, not that particular filter set

| Wavelet | taps | measured delay | $=$ PAD_MULT × taps | MSE | ulps |
|---|---|---|---|---|---|
| db1 | 2 | 16 | 8 × 2 | 1.8390e−32 | 1.20e−16 |
| **db4** | 8 | **64** | 8 × 8 | **1.5978e−32** | **1.05e−16** |
| db6 | 12 | 96 | 8 × 12 | 1.9179e−32 | 1.26e−16 |
| sym4 | 8 | 64 | 8 × 8 | 9.2665e−26 | 6.07e−10 |
| coif3 | 18 | 144 | 8 × 18 | 2.5745e−32 | 1.69e−16 |

All five are far below one ulp (the worst, sym4, is 6.07e−10), and the measured delay is
**exactly** `PAD_MULT × taps` (16, 64, 96, 144), reconfirming that the intrinsic delay is 0.
**This proves that what this article verifies is the structure of the filter bank and not that
particular filter set.**

### `PAD_MULT = 0`

| Quantity | Value |
|---|---|
| delay from the impulse measurement | **0** (the most direct proof) |
| output length | **519** |
| at the old shift of 64 | **no complete window can be cut** ($64 + 512 = 576 > 519$) |
| best alignment (over all 8 shifts) | shift 0, **MSE 0.000380** (against signal power **−65.16 dB**) |
| interior MSE after dropping 8 samples at each end | **1.599031e−32** (**−632.67 dB**, still exact) |

**All of the error is in the 16 edge samples (3.1 % of the record)**, and none of the interior 496
samples is wrong. So the leading zero-stuffing has two reasons that hold simultaneously: it keeps
the record boundaries outside the filter, and it makes the measurement "delay = padding length"
come out clean. Without padding the delay measurement is more honest, but a fixed-shift
comparison becomes impossible — **that is a real cost, not a technicality**.

### Pitfalls

- **Always report an MSE with its floating-point context.** The number 1.597837e−32 means nothing
  by itself (swap the argument order of one line of unrelated code and it becomes 1.401023e−32).
  What is meaningful is **1.05e−16 ulps**, below a single floating-point rounding, which says the
  reconstruction is exact in double precision. In the other direction, 1.470155 must not be quoted
  alone either: nobody knows it is "2.1 times the signal power". **Ulps are comparable; MSEs are
  not.**
- **(b)'s residual exceeds the signal power**, so do not describe it as a "percentage error" — the
  denominator (signal power) is smaller than the numerator. A better description is "the error
  power is 2.138 times the signal power".
- **The worst of the four cases is not (b).** (b) has the largest ulp count (9.63e+15), but (c)
  has the smallest MSE (1.154602), because a pure shift has an upper bound of $2P$ while a wrong
  synthesis filter has none. **Ranking by ulps and ranking by MSE give different orderings** —
  that is not a contradiction, because one measures relative floating-point accuracy and the other
  absolute energy.
- **Fixing one defect does not fix the system.** (d) breaks two places at once, and its MSE
  1.284288 is **smaller than (b)'s, which breaks only one**. Two defects can partly cancel, so
  verifying and pricing them one at a time is more reliable than looking only at the final
  number.

---

## 小結

| 量 | 關係／預測 | 實測 |
|---|---|---|
| $M = 5$ 時 50 Hz 的相量和 | 練習表格 | **+0.7000**（實測 0.693204，校正後 0.700000） |
| $M = 3$ 時 50 Hz | 「乾淨回到 1.0」 | 解析 **+1.0000**，實測 0.994196，校正後 **1.000044** |
| 相量預測的驗證精度 | — | 誤差 **4.6e−07 … 4.7e−05**（$M = 5$ 為 6.7e−16） |
| 50 Hz 振幅的傷害 | 未量測 | 保留 **80%**（$M$=2,6）、**70%**（$M$=5）、**多 10%**（$M$=4） |
| 相位可達範圍（只掃 450 Hz） | 練習稱 [1.3, 1.7] | **[1.1039, 1.5039]**；1.7 **超出三角不等式上界 1.5** |
| 三個相位全掃 | — | **[0.5067, 1.5083]**，對應解析界 [0.5, 1.5] |
| 兩式相等的組數 | 8 組，全是 $L=1$ | **8 組，全是 $L = 1$** ✓ |
| 新／舊比值 | 2.000–8.000 | **2.000–8.000**，且**恆等於 $L$** |
| 舊截止的受害者 | 練習稱 150 與 300 Hz | 50/150 只差 **−0.02 / −0.27 dB**，**300 Hz 差 −57.74 dB** |
| 舊截止配方的引號值 | −63.43 / −73.03 / −76.47 | 補上 Kaiser(5) 與 $\times$UP 後**全部重現到 0.01 dB** |
| 情形 (a) 的 ulps | 1.05e−16 | **1.05e−16**（MSE 1.597837e−32）✓ |
| 情形 (b) 的 ulps | 9.63e+15 | **9.63e+15**（MSE 1.470155）✓ |
| 情形 (b) 的延遲 | 58 | **58**（$=64 - 6$，合成濾波器群延遲不再被抵消）✓ |
| 情形 (c) 的 MSE | 未量測 | **1.154602**，其中前 64 樣本貢獻 0.687774 |
| 情形 (d) 的 MSE | 未量測 | **1.284288**，**比只壞一處的 (b) 還小** |
| 純位移的誤差 | $2P - 2r(\tau)$ | 解析 1.2193，實測 **1.221291** |
| 五個小波的 ulps | 都在 ulp 級 | **1.05e−16 … 6.07e−10** |
| `PAD_MULT = 0` 的最佳對齊 | 0.000380 | **0.000380**（−65.16 dB），但內部（496/512 樣本）**1.599031e−32** |

## Takeaways

| Quantity | Relation / prediction | Measured |
|---|---|---|
| Phasor sum at 50 Hz for $M = 5$ | exercise table | **+0.7000** (measured 0.693204, corrected 0.700000) |
| 50 Hz at $M = 3$ | "cleanly back to 1.0" | analytic **+1.0000**, measured 0.994196, corrected **1.000044** |
| Accuracy of the phasor prediction | — | error **4.6e−07 … 4.7e−05** ($M = 5$ gives 6.7e−16) |
| Damage to the 50 Hz amplitude | not measured | **80 %** retained ($M$=2,6), **70 %** ($M$=5), **10 % more** ($M$=4) |
| Reachable phase range (450 Hz sweep only) | exercise says [1.3, 1.7] | **[1.1039, 1.5039]**; 1.7 **exceeds the triangle-inequality bound 1.5** |
| All three phases swept | — | **[0.5067, 1.5083]**, against the analytic bounds [0.5, 1.5] |
| Number of cases where the two expressions agree | 8, all $L=1$ | **8, all $L = 1$** ✓ |
| New / old ratio | 2.000–8.000 | **2.000–8.000**, and **always equal to $L$** |
| Victims of the old cutoff | exercise says 150 and 300 Hz | 50/150 differ by only **−0.02 / −0.27 dB**, **300 Hz differs by −57.74 dB** |
| Quoted values of the old cutoff recipe | −63.43 / −73.03 / −76.47 | with Kaiser(5) and $\times$UP added, **all three reproduce to 0.01 dB** |
| Case (a) in ulps | 1.05e−16 | **1.05e−16** (MSE 1.597837e−32) ✓ |
| Case (b) in ulps | 9.63e+15 | **9.63e+15** (MSE 1.470155) ✓ |
| Delay of case (b) | 58 | **58** ($=64 - 6$; the synthetic filter's group delay is no longer cancelled) ✓ |
| MSE of case (c) | not measured | **1.154602**, of which the first 64 samples contribute 0.687774 |
| MSE of case (d) | not measured | **1.284288**, **smaller than (b), where only one thing is broken** |
| Error of pure displacement | $2P - 2r(\tau)$ | analytic 1.2193, measured **1.221291** |
| Five wavelets in ulps | all at the ulp level | **1.05e−16 … 6.07e−10** |
| Best alignment with `PAD_MULT = 0` | 0.000380 | **0.000380** (−65.16 dB), but the interior (496/512 samples) is **1.599031e−32** |

## Two problems to report

1. **Both ends of Exercise 1's $[1.3,\ 1.7]$ are wrong.** The upper end 1.7 exceeds the triangle-inequality
   bound $1.0 + 0.3 + 0.2 = 1.5$ (0.2 was added twice); the lower end 1.3 is not a bound — measured, the
   reachable range when only the 450 Hz phase is swept is **[1.1039, 1.5039]**, and sweeping all three
   phases gives [0.5, 1.5]. The correct lower bound is $\lvert 1.3 - 0.2\rvert = 1.1$.
2. **Exercise 2's recipe is incomplete.** `firwin(101, 1/(2*max(UP, DOWN)))` is missing
   `window=("kaiser", 5.0)` and `* UP`, so it gives −68.18 dB at 150 Hz instead of the quoted −63.43 dB
   (a 12.04 dB difference in DC gain). With both added, all three quoted values reproduce to 0.01 dB.

## Next

- Back to [article 12](../curriculum/02_advanced/12-multirate.md) (the final article in the series)
- Back to the [series index](README.md)
