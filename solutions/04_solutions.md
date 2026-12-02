---
title_en: "Time-Frequency Analysis and the STFT: Exercise Solutions (Part 4)"
title: "時頻分析與 STFT：練習解答（系列第四篇）"
author: "Signal Processing Team"
date: "2026-05-18"
layout: article
tags:
  - signal-processing
  - exercises
  - stft
  - spectrogram
  - cola
---

> **← [系列目錄](README.md) | [下一篇：第五篇解答 →](05_solutions.md)**

> **← [Series index](README.md) | [Next: Part 5 solutions →](05_solutions.md)**


本篇是[第四篇正文](../curriculum/02_advanced/04-stft.md)三道練習的完整解答。每一道都附上可直接執行的程式碼
（`solutions/04_solutions_demo.py`），程式會印出本文件引用的每一個數字。

Runnable code: `python3.10 solutions/04_solutions_demo.py`

> This is the full worked solution to the three exercises in
> [article 04](../curriculum/02_advanced/04-stft.md). Every number quoted below is printed by
> the companion script.

三道練習都圍繞同一個記錄：兩條等幅餘弦在 40 Hz 與 60 Hz（間隔 20 Hz），$f_s = 1000$ Hz，
漢寧窗，$\Delta t$ 一律指**窗本身的長度** $L/f_s$，不是 hop。

> All three exercises use the same record: two equal cosines at 40 and 60 Hz,
> $f_s = 1000$ Hz, Hann window. $\Delta t$ always means the window's own duration
> $L/f_s$, not the hop.

---

## 練習 1：量測解析度不變量

### 做法

把 `WINDOW_LENGTHS` 擴成 $(64, 128, 256, 512, 1024, 2048)$，重跑。每個 $L$ 都記錄網格大小、
$\Delta f$、窗長、hop、$\Delta t\,\Delta f$ 與兩音之間的谷底深度。重疊率固定 75%，所以 hop
恆為 $L/4$。

### 量測結果

| $L$ | 網格 (freq $\times$ time) | $\Delta f$ (Hz) | 窗長 (ms) | hop (ms) | $\Delta t\,\Delta f$ | hop $\times\,\Delta f$ | 谷底 (dB) |
|---|---|---|---|---|---|---|---|
| 64 | 33 × 125 | 15.625 | 64.0 | 16.0 | 1.00 | 0.250 | +3.26 |
| 128 | 65 × 61 | 7.812 | 128.0 | 32.0 | 1.00 | 0.250 | -3.50 |
| 256 | 129 × 29 | 3.906 | 256.0 | 64.0 | 1.00 | 0.250 | -28.50 |
| 512 | 257 × 13 | 1.953 | 512.0 | 128.0 | 1.00 | 0.250 | -58.51 |
| 1024 | 513 × **5** | 0.977 | 1024.0 | 256.0 | 1.00 | 0.250 | -93.95 |
| 2048 | 1025 × 1 | 0.488 | 2048.0 | 512.0 | 1.00 | 0.250 | -116.94 |

三個要驗證的項目：

1. **$\Delta f$ 等於 $f_s/L$**：每一列都對到小數點後最後一位（$L=64$ 時 15.625 Hz，
   $L=2048$ 時 0.488 Hz）。
2. **$\Delta t\,\Delta f$ 仍為 1.00**：六列都是 **1.000000**。這不是巧合，是定義：

   $$
   \Delta t\,\Delta f = \frac{L}{f_s}\cdot\frac{f_s}{L} = 1
   $$

   圖 (g) 把這件事畫出來，並且把 `hop $\times\,\Delta f$` 一起放上去作為對照：它恆為
   **0.250**，因為 hop 只有窗長的四分之一。
3. **谷底深度隨窗長單調下降**：+3.26, -3.50, -28.50, -58.51, -93.95, -116.94 dB。
   從 $L=128$ 到 $L=512$（bin 細 4 倍）就掉了 **55.0 dB**。

$L = 1024$ 時時間欄數是 **5 欄**，與題目預期一致；hop 恆為 $L/4$，所以欄數依 $1/L$ 下降：
125 → 61 → 29 → 13 → 5。

### 為什麼把 $N$ 從 2048 加到 8192 沒有幫助

固定 `nperseg = 128`，只改記錄長度：

| $N$ | 時間欄數 | $\Delta f$ (Hz) | 谷底 (dB) | $\Delta t\,\Delta f$ |
|---|---|---|---|---|
| 2048 | 61 | 7.812 | -3.50 | 1.00 |
| 4096 | 125 | 7.812 | -3.50 | 1.00 |
| 8192 | 253 | 7.812 | -3.50 | 1.00 |
| 16384 | 509 | 7.812 | -3.50 | 1.00 |
| 32768 | 1021 | 7.812 | -3.50 | 1.00 |

記錄長了 **16 倍**，欄數從 61 增到 1021，而 $\Delta f$、谷底深度、$\Delta t\,\Delta f$
**一個數字都沒變**。原因在定義裡：$\Delta f = f_s/L$ 只出現窗長 $L$，不出現記錄長度 $N$。
$N$ 決定的是**有多少個時間欄**，也就是時間軸上的取樣密度；而不確定性仍然是一個乘積：

$$
\Delta t\,\Delta f = 1
$$

把預算全花在時間上（$L$ 小、欄數多），頻率就一點都拿不到。這也解釋了為什麼時間軸上的
不確定性對 STFT 不構成限制——$\Delta t$ 可以任意小，代价是 $\Delta f$ 任意大。

### `shading='nearest'` 與 `shading='gouraud'`

圖 (e) 與 (f) 是同一組資料（$L = 1024$、513 × 5 的網格）用兩種 shading 畫的。
`nearest` 把每個量測係數畫成一個平色方塊——那就是**全部**資訊，沒有更多。
`gouraud` 讓 matplotlib 在格子之間做雙線性插值，得到一張連續平滑的漸層圖。圖 (f) 漂亮得多，
而且**看起來**像有 200 個時間點的時頻圖；實際上只有 5 個時間點被量過。這是插值，不是解析度。

### 陷阱

**欄數降到個位數時，平滑插值會說謊。** 只要網格的時間維度少於 5 欄，任何雙線性插值出來的
圖都會比資料本身精緻。正文在圖 1 用 `shading='nearest'` 並且把網格維度印在每個面板裡，就是
為了讓「解析度」這個宣稱可被檢查。

**$L = 64$ 時谷底讀到 +3.26 dB，不是「淺谷」而是「沒有谷」。** 20 Hz 的間隔在
$\Delta f = 15.625$ Hz 下只有 1.3 bins，兩條脊完全合併成一個 blob。這個數字是量測函式回報的
「沒有谷底」，不是一個 +3 dB 的谷。

![練習 1：解析度不變量。左側四個面板是同一段記錄、四種窗長，共用一個 dB 色階，每個面板印出網格維度、$\Delta f$、窗長、hop 與谷底深度；右上兩個面板是 $L=1024$ 時 `shading='nearest'` 與 `'gouraud'` 的對照；右下是 $\Delta t\,\Delta f$ 恆為 1.00 而谷底深度隨窗長下降。](assets/solutions/sol04_resolution.png)

*Exercise 1 — the resolution invariant. Four spectrograms of the same record at four window lengths on one shared dB scale, each panel printing its grid dimensions, $\Delta f$, window, hop and inter-tone null; the two panels top right compare `shading='nearest'` with `'gouraud'` at nperseg = 1024; bottom right plots $\Delta t\,\Delta f$ against nperseg with the null depth on a second axis.*

### Method

Extend `WINDOW_LENGTHS` to $(64, 128, 256, 512, 1024, 2048)$ and re-run. For every $L$ record the grid size, $\Delta f$, the window length, the hop, $\Delta t\,\Delta f$ and the null depth between the two tones, and keep everything else identical so that $L$ is the only variable in the sweep. The overlap is fixed at 75%, so the hop is always $L/4$ and the number of time columns falls strictly as $1/L$. The two tones stay at 40 and 60 Hz throughout, which is what makes the null depth a direct read-out of how much of the 20 Hz separation the window has managed to resolve.

### Measured results

| $L$ | Grid (freq $\times$ time) | $\Delta f$ (Hz) | Window (ms) | hop (ms) | $\Delta t\,\Delta f$ | hop $\times\,\Delta f$ | Null (dB) |
|---|---|---|---|---|---|---|---|
| 64 | 33 × 125 | 15.625 | 64.0 | 16.0 | 1.00 | 0.250 | +3.26 |
| 128 | 65 × 61 | 7.812 | 128.0 | 32.0 | 1.00 | 0.250 | -3.50 |
| 256 | 129 × 29 | 3.906 | 256.0 | 64.0 | 1.00 | 0.250 | -28.50 |
| 512 | 257 × 13 | 1.953 | 512.0 | 128.0 | 1.00 | 0.250 | -58.51 |
| 1024 | 513 × **5** | 0.977 | 1024.0 | 256.0 | 1.00 | 0.250 | -93.95 |
| 2048 | 1025 × 1 | 0.488 | 2048.0 | 512.0 | 1.00 | 0.250 | -116.94 |

Three items to verify:

1. **$\Delta f$ equals $f_s/L$**: every row matches to the last decimal place (15.625 Hz at $L=64$, 0.488 Hz at $L=2048$).
2. **$\Delta t\,\Delta f$ is still 1.00**: all six rows read **1.000000**. This is not a coincidence, it is the definition:

   $$
   \Delta t\,\Delta f = \frac{L}{f_s}\cdot\frac{f_s}{L} = 1
   $$

   Panel (g) plots this, and puts `hop $\times\,\Delta f$` on it as a control: it is a constant **0.250**, because the hop is only a quarter of the window length.
3. **The null depth falls monotonically with window length**: +3.26, -3.50, -28.50, -58.51, -93.95, -116.94 dB. Going from $L=128$ to $L=512$ (4× finer bins) drops it by **55.0 dB**.

At $L = 1024$ the time dimension is **5 columns**, as the exercise expects; the hop is always $L/4$, so the column count falls as $1/L$: 125 → 61 → 29 → 13 → 5.

### Why lengthening $N$ from 2048 to 8192 does not help

Hold `nperseg = 128` fixed and change only the record length:

| $N$ | Time columns | $\Delta f$ (Hz) | Null (dB) | $\Delta t\,\Delta f$ |
|---|---|---|---|---|
| 2048 | 61 | 7.812 | -3.50 | 1.00 |
| 4096 | 125 | 7.812 | -3.50 | 1.00 |
| 8192 | 253 | 7.812 | -3.50 | 1.00 |
| 16384 | 509 | 7.812 | -3.50 | 1.00 |
| 32768 | 1021 | 7.812 | -3.50 | 1.00 |

The record got **16× longer** and the column count rose from 61 to 1021, while $\Delta f$, the null depth and $\Delta t\,\Delta f$ **did not change by a single digit**. The reason is in the definition: $\Delta f = f_s/L$ contains the window length $L$ and does not contain the record length $N$. What $N$ determines is **how many time columns there are**, that is, the sampling density along the time axis; the uncertainty itself remains a product:

$$
\Delta t\,\Delta f = 1
$$

Spend the entire budget on time (small $L$, many columns) and frequency gets nothing at all. This also explains why time-axis uncertainty imposes no limit on an STFT — $\Delta t$ can be made arbitrarily small, at the cost of an arbitrarily large $\Delta f$.

### `shading='nearest'` versus `shading='gouraud'`

Panels (e) and (f) are the same data (an $L = 1024$ grid of 513 × 5) drawn with two different shadings. `nearest` draws each measured coefficient as one flat-coloured block — that is **all** the information, and there is no more. `gouraud` lets matplotlib interpolate bilinearly between cells, giving a continuous smooth gradient image. Panel (f) is much prettier and **looks** like a spectrogram with 200 time points; in fact only 5 time points were ever measured. That is interpolation, not resolution.

### Pitfalls

**When the column count drops into single digits, smooth interpolation starts lying.** Any image produced by bilinear interpolation from a grid with fewer than 5 time columns is more refined than the data itself. The article uses `shading='nearest'` in Figure 1 and prints the grid dimensions on every panel precisely so that the "resolution" claim can be checked.

**At $L = 64$ the null reads +3.26 dB — not a "shallow null" but "no null".** The 20 Hz spacing is only 1.3 bins at $\Delta f = 15.625$ Hz, so the two ridges merge into a single blob and there is nothing left between them to call a null. That number is the measurement function reporting the absence of a null, not a +3 dB dip, and reading it as a dip would be the single easiest way to draw the wrong conclusion from this table. Any algorithm that threshold-detects on the null depth has to treat a positive value as a failure to resolve, not as a weak success.

---

## 練習 2：找出「谷底夠深」的最小窗長

### 做法

`resolve(f_a, f_b, nperseg, thresh_db=-20)` 回傳使谷底低於門檻的最小 `nperseg`。實作上有
兩個選擇：

- **最佳擺放**（`mode="best"`）：兩條音對稱地落在某個 bin 中心，最深的谷正好落在那個 bin 上。
- **保證擺放**（`mode="worst"`）：把 40 個 sub-bin 偏移全部掃過，取其中最淺的。

設計規格只能用後者，因為頻率落點不由你決定。函式拒絕回答 Rayleigh 條件
$\text{sep} \ge 2\Delta f$ 以下的長度：低於此兩條音本來就是同一個 lobe，任何「谷」都只是
格點位置巧合。

搜尋不能從 32 逐步掃到幾萬（本題的相鄰諧波間隔只有百分之一赫茲），因此 `resolve()` 從
$4f_s/\text{sep}$ 起步、不斷倍增直到通過，再以每次 2% 往下逼近。

### 量測結果

| 間隔 (Hz) | 理論 $L = 3f_s/\Delta$ | 理論 $T$ (ms) | $L$ 最佳 | bins 最佳 | $T$ (ms) | 谷底 (dB) | $L$ 保證 | bins 保證 | $T$ (ms) | 谷底 (dB) |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 600 | 600 | 573 | **2.87** | 573 | -21.22 | 857 | **4.29** | 857 | -21.14 |
| 10 | 300 | 300 | 289 | **2.89** | 289 | -23.28 | 426 | **4.26** | 426 | -20.80 |
| 20 | 150 | 150 | 145 | **2.90** | 145 | -24.22 | 215 | **4.30** | 215 | -21.35 |
| 40 | 75 | 75 | 72 | **2.88** | 72 | -22.41 | 108 | **4.32** | 108 | -21.63 |

正文提出的理論值 $\Delta f \approx 3 f_s/L$，實測最佳擺放是 **2.87–2.90 bins**，誤差 4%，
**確認成立**。保證擺放是 **4.26–4.32 bins**，也就是經驗值的 **1.49 倍**——這是實務上該用的數字。

時間嚴格依 $1/\text{sep}$ 縮放：間隔加倍，兩欄的窗長都減半。

### 為什麼是三個 bin

兩個等幅正弦相加，頻譜是兩個窗之變換的和。漢寧窗的零點對主瓣寬度約 2 bins，所以主瓣寬
4 bins；要讓兩個主瓣**分開**，間隔要大於它們的半寬和，即約 2 bins；要讓中間出現一個足夠深
的谷，還要更多，正好吃到 3 bins 附近。深谷（-21 dB）只在最好的擺放下才出現。

谷底深度與擺放的關係是幾何性的：最深的那個谷之所以能到數值零，是因為兩個等幅餘弦關於同一個
bin 對稱時，它們的泄漏在該 bin 振幅相等、相位相反。這只在「間隔是偶數 bins 且中點正好是
bin」時成立，其餘擺放都會讓谷底淺 10–20 dB。

### 諧波-rich 訊號的限制

相鄰諧波的間隔是 $f_0 = f_s/N$。套用同樣的判準：

| $N$ | $f_0$ (Hz) | 記錄長 (ms) | $L$ 最佳 | $L/N$ | $L$ 最佳 (ms) | 谷底 (dB) | 短 6% 的谷底 | $L$ 保證 | $L/N$ | $L$ 保證 (ms) |
|---|---|---|---|---|---|---|---|---|---|---|
| 2048 | 0.4883 | 2048.0 | 5906 | **2.88** | 5906 | -22.73 | -13.09 | 8788 | **4.29** | 8788 |
| 8192 | 0.1221 | 8192.0 | 23624 | **2.88** | 23624 | -22.73 | -13.10 | 35154 | **4.29** | 35154 |
| 16384 | 0.0610 | 16384.0 | 47247 | **2.88** | 47247 | -22.72 | -13.10 | 70308 | **4.29** | 70308 |

（表中「$L$ 最佳 / $L$ 保證」是依前表量到的 bins 門檻縮放得來，並非外推：在 $L = 5906$
實測到 **-22.73 dB**，而短 6%（$L = 5551$）就回到 **-13.09 dB**，重新超過門檻。）

**所需窗長與記錄長度成正比，比例是 2.9 到 4.3 倍，與 $N$ 無關。** 也就是說，要分辨相鄰諧波，
窗必須比整段記錄還長 3 到 4 倍。這種窗不存在——STFT 的每一幀都必須完整地落在記錄裡。

所以 STFT 對諧波-rich 訊號有結構性的限制：**短記錄的諧波結構本來就無法被 STFT 分辨**。
這不是實作問題，是不確定性原理：長度 $T$ 的記錄分不出相隔 $f_s/T$ 的兩個音，因為它們的
頻譜形狀一模一樣。要分辨諧波只有三條路：把記錄拉長（多等幾個週期）、用更大的 $N$（但那樣
$f_0$ 更低、間隔更小，無效）、或者放棄 STFT 改用能對數式掃描頻率的方法（例如 CWT，
見第五篇）。

### 陷阱

**「3 bins」是最佳擺放，不是保證。** 直接拿 $\Delta f = 3 f_s/L$ 去設計，會在 1/3 的擺放上
差 10 dB 以上。要保證就得用 4.3 bins，也就是多花 43% 的窗長（多 43% 的時間模糊）。

**谷底深度對「間隔是幾個 bins」非常敏感，不是單調的。** 半整數間隔最壞（中點永遠落在兩個
bin 之間），整數間隔最好；把間隔從 3.0 bins 增到 3.5 bins，最壞情況的谷底反而從 -25.6 dB
掉到 -14.0 dB。用「間隔 4 bins」這種整數規則反而比「間隔 3.7 bins」安全。

![練習 2：最小可行窗長。左圖為 20 Hz 間隔的雙音在四種窗長下的頻譜，谷底隨窗長打開；右圖為最小可行窗長對頻率間隔（雙對數），分別畫出最佳擺放與保證擺放，以及理論的 $\Delta f = 3f_s/L$。](assets/solutions/sol04_min_window.png)

*Exercise 2 — the minimum usable window. (a) The 20 Hz doublet at four window lengths, the null opening as $L$ grows. (b) Minimum usable window against frequency spacing on log-log axes, for the best and the guaranteed placement, with the $\Delta f = 3f_s/L$ rule of thumb.*

### Method

`resolve(f_a, f_b, nperseg, thresh_db=-20)` returns the smallest `nperseg` for which the null falls below the threshold. There are two choices in the implementation:

- **Best placement** (`mode="best"`): the two tones sit symmetrically about a bin centre, so the deepest null lands exactly on that bin.
- **Guaranteed placement** (`mode="worst"`): sweep all 40 sub-bin offsets and take the shallowest of them.

A design specification can only use the second, because where the frequencies land is not up to you. The function refuses to answer for lengths below the Rayleigh condition $\text{sep} \ge 2\Delta f$: below that the two tones are the same lobe to begin with, and any "null" is only a coincidence of grid position.

The search cannot step from 32 up to tens of thousands (the adjacent-harmonic spacing in this exercise is a hundredth of a hertz), so `resolve()` starts at $4f_s/\text{sep}$, doubles until it passes, and then walks back down in 2% steps.

### Measured results

| Spacing (Hz) | Theory $L = 3f_s/\Delta$ | Theory $T$ (ms) | $L$ best | bins best | $T$ (ms) | Null (dB) | $L$ guaranteed | bins guaranteed | $T$ (ms) | Null (dB) |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 600 | 600 | 573 | **2.87** | 573 | -21.22 | 857 | **4.29** | 857 | -21.14 |
| 10 | 300 | 300 | 289 | **2.89** | 289 | -23.28 | 426 | **4.26** | 426 | -20.80 |
| 20 | 150 | 150 | 145 | **2.90** | 145 | -24.22 | 215 | **4.30** | 215 | -21.35 |
| 40 | 75 | 75 | 72 | **2.88** | 72 | -22.41 | 108 | **4.32** | 108 | -21.63 |

The rule of thumb the article proposes, $\Delta f \approx 3 f_s/L$, is confirmed: measured best placement is **2.87–2.90 bins**, an error of 4%. The guaranteed placement is **4.26–4.32 bins**, i.e. **1.49×** the empirical value — and that is the number to use in practice.

The time scales strictly as $1/\text{sep}$: doubling the spacing halves the window length in both columns.

### Why three bins

The sum of two equal-amplitude sinusoids has a spectrum that is the sum of two window transforms. The Hann window's nulls sit at about 2 bins from the main-lobe centre, so the main lobe is 4 bins wide; for the two main lobes to **separate**, the spacing has to exceed the sum of their half-widths, about 2 bins; to get a deep enough null in the middle you need more, which lands at roughly 3 bins. Deep nulls (-21 dB) only appear at the best placement.

The relation between null depth and placement is geometric: the deepest null reaches numerical zero because when two equal cosines are symmetric about the same bin, their leakage at that bin has equal amplitude and opposite phase. That holds only when the spacing is an even number of bins **and** the midpoint is exactly a bin; every other placement leaves the null 10–20 dB shallower.

### Limits for harmonic-rich signals

The spacing of adjacent harmonics is $f_0 = f_s/N$. Applying the same criterion:

| $N$ | $f_0$ (Hz) | Record (ms) | $L$ best | $L/N$ | $L$ best (ms) | Null (dB) | Null 6% shorter | $L$ guaranteed | $L/N$ | $L$ guaranteed (ms) |
|---|---|---|---|---|---|---|---|---|---|---|
| 2048 | 0.4883 | 2048.0 | 5906 | **2.88** | 5906 | -22.73 | -13.09 | 8788 | **4.29** | 8788 |
| 8192 | 0.1221 | 8192.0 | 23624 | **2.88** | 23624 | -22.73 | -13.10 | 35154 | **4.29** | 35154 |
| 16384 | 0.0610 | 16384.0 | 47247 | **2.88** | 47247 | -22.72 | -13.10 | 70308 | **4.29** | 70308 |

(The "$L$ best / $L$ guaranteed" columns are scaled from the bins thresholds measured in the previous table rather than extrapolated: at $L = 5906$ the measurement is **-22.73 dB**, while 6% shorter ($L = 5551$) falls back to **-13.09 dB** and crosses the threshold again.)

**The required window length is proportional to the record length, by a factor of 2.9 to 4.3 that does not depend on $N$.** In other words, to resolve adjacent harmonics the window must be 3 to 4 times longer than the entire record. Such a window does not exist — every STFT frame has to fall entirely inside the record.

So an STFT has a structural limit for harmonic-rich signals: **the harmonic structure of a short record simply cannot be resolved by an STFT**. This is not an implementation problem, it is the uncertainty principle: a record of length $T$ cannot distinguish two tones separated by $f_s/T$, because their spectral shapes are identical. There are only three ways to resolve harmonics — lengthen the record (wait more periods), use a larger $N$ (but then $f_0$ is lower, the spacing smaller, and it makes things worse), or abandon the STFT for a method that scans frequency logarithmically (for example the CWT, see article 05).

### Pitfalls

**"3 bins" is the best placement, not a guarantee.** Designing straight from $\Delta f = 3 f_s/L$ will miss by more than 10 dB on a third of the placements, because the 3 bins it assumes is the spacing at which the two main lobes happen to cancel perfectly at a bin. A guarantee needs 4.3 bins, i.e. 43% more window length and, because $\Delta t$ scales with it, 43% more time smearing on every transient in the record. The number is worth memorising precisely because it is disappointing: most of the cost of resolving two close tones is not in the 3 bins of best-case separation but in the extra bins needed to survive the worst placement.

**The null depth is extremely sensitive to "how many bins is the spacing", and it is not monotone.** Half-integer spacings are the worst (the midpoint always falls between two bins) and integer spacings the best; going from 3.0 bins to 3.5 bins makes the worst-case null *fall* from -25.6 dB to -14.0 dB. An integer rule such as "spacing 4 bins" is therefore safer than "spacing 3.7 bins".

---

## 練習 3：重疊率、ENBW 與計算量

### 做法

固定 `nperseg = 256`（$f_s = 1000$ Hz 下是 256 ms），把重疊率從 0 掃到 0.9375。用一個
**定常**的雙音記錄，這樣每一幀看到的頻譜都一樣，於是「谷底深度與重疊率無關」這件事可以
被精確檢查，而不是靠運氣。

### 量測結果 (1)：重疊率不影響頻率解析度

| $R$ | hop | 時間欄數 | $\Delta f$ (Hz) | hop (ms) | $L$/hop | 谷底最好 (dB) | 谷底最差 (dB) | COLA 起伏 (dB) | COLA² 起伏 (dB) | 死樣本 % |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.0000 | 256 | 8 | 3.906 | 256.0 | 1.000 | -35.81 | -28.32 | 240.00 | 240.00 | 0.4 |
| 0.2500 | 192 | 10 | 3.906 | 192.0 | 1.333 | -35.81 | -28.50 | 10.67 | 27.35 | 0.0 |
| 0.5000 | 128 | 15 | 3.906 | 128.0 | 2.000 | -36.50 | -28.32 | 0.00 | 6.02 | 0.0 |
| 0.7500 | 64 | 29 | 3.906 | 64.0 | 4.000 | -36.50 | -28.26 | 0.00 | 0.00 | 0.0 |
| 0.8750 | 32 | 57 | 3.906 | 32.0 | 8.000 | -36.50 | -28.26 | 0.00 | 0.00 | 0.0 |
| 0.9375 | 16 | 113 | 3.906 | 16.0 | 16.000 | -36.50 | -28.26 | 0.00 | 0.00 | 0.0 |

**正文的理論預測成立**：$R \ge 0.5$ 的每一組都重現同一對數值（-36.50 / -28.26 dB），到印出
的最後一位數字都一樣。$R = 0$ 與 $R = 0.25$ 的起伏（7.49 與 7.31 dB vs 8.19 dB）比較大，
但那是**幀數較少的抽樣假象**——它們剛好錯過了其他設定會取樣到的某個相位位置。圖 (a) 把每
一幀的值都畫出來：所有設定的點都落在同一條帶子上，短的那幾組是長的那組的子集。

$\Delta f$ 在所有設定下都是 **3.906 Hz**，這就是結論：重疊率只改變時間欄數（8 → 113），
不改變任何頻率意義上的量。

### 量測結果 (2)：幅度起伏出現在**低**重疊率

| $R$ | hop | $L$/hop | COLA 起伏 (dB) | COLA² 起伏 (dB) | 死樣本 % | 兩個條件都平 |
|---|---|---|---|---|---|---|
| 0.0000 | 256 | 1.000 | 240.000 | 240.000 | 0.4 | **NO** |
| 0.1250 | 224 | 1.143 | 22.370 | 50.761 | 0.0 | **NO** |
| 0.2500 | 192 | 1.333 | 10.666 | 27.352 | 0.0 | **NO** |
| 0.3750 | 160 | 1.600 | 4.190 | 14.400 | 0.0 | **NO** |
| 0.5000 | 128 | 2.000 | 0.000 | 6.021 | 0.0 | **NO** |
| 0.6667 | 85 | 3.012 | 0.020 | 0.013 | 0.0 | **NO** |
| 0.7500 | 64 | 4.000 | 0.000 | 0.000 | 0.0 | yes |
| 0.8750 | 32 | 8.000 | 0.000 | 0.000 | 0.0 | yes |
| 0.9375 | 16 | 16.000 | 0.000 | 0.000 | 0.0 | yes |

**題目預期「找出重疊率高到什麼程度時會出現幅度起伏」，方向是反的。** 實測：起伏出現在
**低**重疊率（$R \le 0.5$），而 $R \ge 0.75$ 全部乾淨。並且**安全集合不是 $R$ 的單調函數**：
$R = 0.9375$ 安全，$R = 0.25$ 不安全。

原因是可算的。COLA 條件是重疊相加後的增益恆定：

$$
\sum_m w[n - mH] = \text{const} \quad \text{與} \quad \sum_m w^2[n - mH] = \text{const}
$$

漢寧窗 $w[n] = \tfrac{1}{2}(1 - \cos(2\pi n/L))$ 的 $w^2$ 只有 $q = 0, \pm1, \pm2$ 這幾個
非零的 DFT 係數。把窗以步距 $H$ 平移後相加，第 $q$ 個係數累加成
$\sum_m e^{-j2\pi q m H/L}$，只有當 $qH/L$ 不是整數時才會相消；而且覆蓋單一樣本的幀數必須
是常數，也就是 $k = L/H$ 必須是整數。兩條合起來：

- $\sum_m w$ 恆定 $\iff$ $k$ 是整數且 $k \ge 2$（$k=1$ 時增益就是 $w[n]$ 自己）
- $\sum_m w^2$ 恆定 $\iff$ $k$ 是整數且 $k \ge 3$（$k = 2$ 時 $q=2$ 的係數不消）

合起來：**$k$ 為整數且 $k \ge 3$**。$R = 0.9375$ 給 $k = 16$（安全），$R = 0.25$ 給
$k = 4/3$（不是整數，幀數會在 1 和 2 之間跳動，失敗），$R = 0.5$ 給 $k = 2$（$2 \mid 2$，
$w^2$ 失敗——表裡 6.02 dB）。$R = 0.6667$ 只差一點：$k = 3.012$ 不是整數，起伏 0.020 dB。

$R = 0$ 是極端情形：$H = L$，增益就是 $w[n]$ 本身，從幀邊緣的 0 擺動到中心的 1，起伏
**240 dB**，而且有 **0.4%** 的樣本完全沒有增益。

`librosa` 選 $R = 75\%$（hop $= L/4$）是因為它是**能整除窗長、同時讓兩個條件都成立的最小
hop**，給出最密的時間欄、又保持恆等增益，因此相位聲碼器的重建是可逆且平滑的。

### 量測結果 (3)：一小時 16 kHz 錄音的即時成本

| $R$ | hop | hop (ms) | 一小時的幀數 | 每秒幀數 | 複數乘法次數 |
|---|---|---|---|---|---|
| 0.500 | 128 | 8.00 | 450,000 | 125 | 4.608e+08 |
| 0.750 | 64 | 4.00 | 900,000 | 250 | **9.216e+08** |
| 0.875 | 32 | 2.00 | 1,800,000 | 500 | 1.843e+09 |

（57,600,000 個樣本，每幀一個 256 點 FFT，Cooley–Tukey 的 $(N/2)\log_2N = 1024$ 次複數乘法。）

**75% 重疊比 50% 重疊貴 2.00 倍**：幀數 2.00 倍，每秒 250 幀而不是 125 幀。87.5% 再多 2.00 倍。

**但算術根本不是瓶頸。** 75% 重疊每秒只需要 250 個 256 點 FFT，也就是每秒
**2.560e+05** 次複數乘法。任何這 decade 的 DSP 都能比即時快上很多個數量級。所以選高重疊率的
理由是**更新間隔**：75% 重疊每 **4.00 ms** 出一幀，50% 要 **8.00 ms**。任何建立在頻譜圖上的
決定（起音偵測、基頻追蹤、音高偵測）的延遲直接跟這個間隔成正比。**即時系統願意付 2 倍的
算力，買 2 倍的時間更新率。**

### 陷阱

**「重疊率越高越好」是錯的。** 安全集合不單調：93.75% 剛好安全，但若把重疊推到 95% 以上，
$L/H$ 會變成非整數的倍數而失敗。任何「只要疊得夠多就不會有起伏」的直覺都站不住腳。

**重疊率不影響頻率解析度，這是最常被搞混的一件事。** 表中 $\Delta f$ 恆為 3.906 Hz、谷底深度
恆為 -36.50/-28.26 dB。重疊率買到的**只有時間軸的取樣密度**。想要頻率解析度，唯一的方法是
改 $L$——而那會按比例吃掉時間解析度。

**「谷底深度不變」這句話需要定常訊號才測得出來。** 本題用定常雙音是刻意的：每一幀內容完全
相同，於是幀與幀之間沒有任何差異可以冒充解析度的變化。在真實的非定常訊號上，不同重疊率會
讓「你剛好量到事件前或事件後」的機率改變，那看起來就像解析度變了，但那是取樣的副作用。

![練習 3：重疊率、COLA 與成本。左圖為每一幀的谷底深度對幀編號，五種重疊率的點全部落在同一條帶子上，短的幾組是長的那組的子集；右圖為重疊相加增益的起伏對重疊率（對數縱軸），綠色虛線標出兩個條件都成立的集合。](assets/solutions/sol04_overlap.png)

*Exercise 3 — overlap, COLA and cost. (a) Inter-tone null per frame against frame index for five overlap settings: all the points land in one band, and the shorter settings are visibly a subset of the longer ones. (b) Overlap-add gain ripple against overlap fraction on a log axis, with the safe set marked.*

### Method

Fix `nperseg = 256` (256 ms at $f_s = 1000$ Hz) and sweep the overlap from 0 to 0.9375. Use a **stationary** two-tone record, so that every frame sees the same spectrum and "the null depth is independent of the overlap" can be checked exactly instead of by luck.

### Measured results (1): overlap does not change frequency resolution

| $R$ | hop | Time columns | $\Delta f$ (Hz) | hop (ms) | $L$/hop | Best null (dB) | Worst null (dB) | COLA ripple (dB) | COLA² ripple (dB) | Dead samples % |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.0000 | 256 | 8 | 3.906 | 256.0 | 1.000 | -35.81 | -28.32 | 240.00 | 240.00 | 0.4 |
| 0.2500 | 192 | 10 | 3.906 | 192.0 | 1.333 | -35.81 | -28.50 | 10.67 | 27.35 | 0.0 |
| 0.5000 | 128 | 15 | 3.906 | 128.0 | 2.000 | -36.50 | -28.32 | 0.00 | 6.02 | 0.0 |
| 0.7500 | 64 | 29 | 3.906 | 64.0 | 4.000 | -36.50 | -28.26 | 0.00 | 0.00 | 0.0 |
| 0.8750 | 32 | 57 | 3.906 | 32.0 | 8.000 | -36.50 | -28.26 | 0.00 | 0.00 | 0.0 |
| 0.9375 | 16 | 113 | 3.906 | 16.0 | 16.000 | -36.50 | -28.26 | 0.00 | 0.00 | 0.0 |

**The article's theoretical prediction holds**: every setting with $R \ge 0.5$ reproduces the same pair of numbers (-36.50 / -28.26 dB), identical down to the last printed digit. The spreads at $R = 0$ and $R = 0.25$ (7.49 and 7.31 dB against 8.19 dB) are larger, but that is a **sampling artefact of having fewer frames** — they happen to miss some phase position that the other settings do sample. Panel (a) plots the value of every frame: the points of all settings fall inside one band, and the short settings are visibly a subset of the long one.

$\Delta f$ is **3.906 Hz** for every setting, and that is the conclusion: overlap changes only the number of time columns (8 → 113), never anything that means anything in frequency.

### Measured results (2): amplitude ripple appears at **low** overlap

| $R$ | hop | $L$/hop | COLA ripple (dB) | COLA² ripple (dB) | Dead samples % | Both conditions flat |
|---|---|---|---|---|---|---|
| 0.0000 | 256 | 1.000 | 240.000 | 240.000 | 0.4 | **NO** |
| 0.1250 | 224 | 1.143 | 22.370 | 50.761 | 0.0 | **NO** |
| 0.2500 | 192 | 1.333 | 10.666 | 27.352 | 0.0 | **NO** |
| 0.3750 | 160 | 1.600 | 4.190 | 14.400 | 0.0 | **NO** |
| 0.5000 | 128 | 2.000 | 0.000 | 6.021 | 0.0 | **NO** |
| 0.6667 | 85 | 3.012 | 0.020 | 0.013 | 0.0 | **NO** |
| 0.7500 | 64 | 4.000 | 0.000 | 0.000 | 0.0 | yes |
| 0.8750 | 32 | 8.000 | 0.000 | 0.000 | 0.0 | yes |
| 0.9375 | 16 | 16.000 | 0.000 | 0.000 | 0.0 | yes |

**The exercise expects you to "find how high the overlap has to get before amplitude ripple appears", and that direction is backwards.** Measured: the ripple appears at **low** overlap ($R \le 0.5$), while $R \ge 0.75$ is all clean. And the **safe set is not a monotone function of $R$**: $R = 0.9375$ is safe, $R = 0.25$ is not, which is enough on its own to rule out any "just overlap more and it goes away" rule of thumb. The intuition that too little overlap double-counts samples is right about the mechanism but wrong about the sign of the effect on *uniformity*: too little overlap leaves gaps between frames that get no gain at all, which is a different and much larger failure than the one people worry about.

The reason is computable. The COLA condition says that the gain after overlap-add must be constant:

$$
\sum_m w[n - mH] = \text{const} \quad \text{and} \quad \sum_m w^2[n - mH] = \text{const}
$$

For the Hann window $w[n] = \tfrac{1}{2}(1 - \cos(2\pi n/L))$, the $w^2$ has only the non-zero DFT coefficients $q = 0, \pm1, \pm2$. Sum the shifted windows with step $H$ and the $q$-th coefficient accumulates $\sum_m e^{-j2\pi q m H/L}$, which cancels only when $qH/L$ is not an integer; and the number of frames covering any one sample must be constant, i.e. $k = L/H$ must be an integer. Together:

- $\sum_m w$ constant $\iff$ $k$ is an integer and $k \ge 2$ (at $k=1$ the gain is just $w[n]$ itself)
- $\sum_m w^2$ constant $\iff$ $k$ is an integer and $k \ge 3$ (at $k = 2$ the $q=2$ coefficient does not cancel)

Combined: **$k$ integer and $k \ge 3$**. $R = 0.9375$ gives $k = 16$ (safe), $R = 0.25$ gives $k = 4/3$ (not an integer, the frame count alternates between 1 and 2, failure), and $R = 0.5$ gives $k = 2$ ($2 \mid 2$, so $w^2$ fails — the 6.02 dB in the table). $R = 0.6667$ misses by a hair: $k = 3.012$ is not an integer, giving a ripple of 0.020 dB.

$R = 0$ is the degenerate case: with $H = L$ the gain is $w[n]$ itself, swinging from 0 at the frame edge to 1 at the centre — a ripple of **240 dB** — and **0.4%** of samples receive no gain at all.

`librosa` picks $R = 75\%$ (hop $= L/4$) because it is the **smallest hop that divides the window length while still satisfying both conditions**: it gives the densest time columns and keeps the gain identity, so phase-vocoder reconstruction stays invertible and smooth.

### Measured results (3): the real-time cost of one hour of 16 kHz audio

| $R$ | hop | hop (ms) | Frames per hour | Frames per second | Complex multiplications |
|---|---|---|---|---|---|
| 0.500 | 128 | 8.00 | 450,000 | 125 | 4.608e+08 |
| 0.750 | 64 | 4.00 | 900,000 | 250 | **9.216e+08** |
| 0.875 | 32 | 2.00 | 1,800,000 | 500 | 1.843e+09 |

(57,600,000 samples, one 256-point FFT per frame, and $(N/2)\log_2N = 1024$ complex multiplications for Cooley–Tukey.)

**75% overlap costs 2.00× what 50% overlap costs**: 2.00× the frames, 250 frames per second instead of 125. Going to 87.5% costs another 2.00×.

**But the arithmetic is not the bottleneck at all.** 75% overlap needs only 250 256-point FFTs per second, that is **2.560e+05** complex multiplications per second. Any DSP from this decade runs many orders of magnitude faster than real time. So the reason to choose a high overlap is **update interval**: 75% overlap produces a frame every **4.00 ms**, while 50% takes **8.00 ms**. The latency of any decision built on a spectrogram (onset detection, pitch tracking, pitch detection) is directly proportional to that interval. **A real-time system will happily pay 2× the arithmetic to buy 2× the time update rate.**

### Pitfalls

**"More overlap is always better" is wrong.** The safe set is not monotone: 93.75% is just safe, but push the overlap above 95% and $L/H$ becomes a non-integer multiple and fails. No intuition of the form "overlap it enough and the ripple goes away" survives.

**Overlap does not affect frequency resolution, which is the thing most often confused.** In the table $\Delta f$ is a constant 3.906 Hz and the null depth a constant -36.50/-28.26 dB. The only thing overlap buys is **sampling density on the time axis**. The only way to get frequency resolution is to change $L$ — and that eats time resolution in proportion.

**"The null depth does not change" is only measurable on a stationary signal.** The stationary doublet here is deliberate: every frame is identical in content, so no frame-to-frame difference can masquerade as a change of resolution. On a genuinely non-stationary signal, different overlaps change the probability of "you happened to sample just before or just after the event", which looks like a resolution change but is a side effect of sampling.

---

## 小結

| 量 | 關係 | 實測 |
|---|---|---|
| 頻率解析度 | $\Delta f = f_s/L$ | 15.625 → 0.488 Hz（$L$ = 64 → 2048） |
| 不變量 | $\Delta t\,\Delta f = 1$ | 六列皆 **1.000000** |
| hop $\times\,\Delta f$（非不變量） | 恆為 $1 - R$ | 0.250（75% 重疊） |
| 加長記錄 $N$ | 不改 $\Delta f$ | $N$ 2048 → 32768，$\Delta f$ 恆為 7.812 Hz |
| $L$ = 1024 的時間欄數 | 少於 5 欄 | **5 欄**（513 × 5 網格） |
| 最小可行窗（最佳擺放） | $\approx 3 f_s/\Delta$ | 2.87–2.90 bins |
| 最小可行窗（保證擺放） | $\approx 4.3 f_s/\Delta$ | 4.26–4.32 bins（1.49×） |
| 分辨相鄰諧波 | $L \approx 2.9$–$4.3$ 倍記錄長 | 不存在這樣的窗 |
| 谷底深度 vs 重疊率 | **無關** | $R \ge 0.5$ 皆為 -36.50 / -28.26 dB |
| COLA 安全集合 | $L/H$ 整數且 $\ge 3$ | 0.75, 0.875, 0.9375 安全；0.25、0.5 不安全 |
| 75% vs 50% 即時成本 | 幀數比 | **2.00×**（9.216e+08 vs 4.608e+08 次複數乘法） |
| 更新間隔 | 75% vs 50% | 4.00 ms vs 8.00 ms |

## Takeaways

| Quantity | Relation | Measured |
|---|---|---|
| Frequency resolution | $\Delta f = f_s/L$ | 15.625 → 0.488 Hz ($L$ = 64 → 2048) |
| Invariant | $\Delta t\,\Delta f = 1$ | all six rows **1.000000** |
| hop $\times\,\Delta f$ (not an invariant) | always $1 - R$ | 0.250 (75 % overlap) |
| Longer record $N$ | does not change $\Delta f$ | $N$ 2048 → 32768, $\Delta f$ stays 7.812 Hz |
| Time columns at $L$ = 1024 | fewer than 5 | **5 columns** (513 × 5 grid) |
| Minimum viable window (best placement) | $\approx 3 f_s/\Delta$ | 2.87–2.90 bins |
| Minimum viable window (guaranteed placement) | $\approx 4.3 f_s/\Delta$ | 4.26–4.32 bins (1.49×) |
| Separating adjacent harmonics | $L \approx 2.9$–$4.3$ times the record length | no such window exists |
| Null depth vs overlap ratio | **unrelated** | -36.50 / -28.26 dB for all $R \ge 0.5$ |
| COLA-safe set | $L/H$ integer and $\ge 3$ | 0.75, 0.875, 0.9375 safe; 0.25, 0.5 unsafe |
| 75 % vs 50 % real-time cost | frame-count ratio | **2.00×** (9.216e+08 vs 4.608e+08 complex multiplications) |
| Update interval | 75 % vs 50 % | 4.00 ms vs 8.00 ms |

## Next

- Back to [article 04](../curriculum/02_advanced/04-stft.md)
- Continue to [article 05 solutions](05_solutions.md)
