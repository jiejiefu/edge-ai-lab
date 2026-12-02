---
title_en: "Frequency-Domain Analysis and the Fourier Transform: Exercise Solutions (Part 2)"
title: "頻域分析與傅立葉變換：練習解答（系列第二篇）"
author: "Signal Processing Team"
date: "2026-05-18"
layout: article
tags:
  - signal-processing
  - exercises
  - windowing
  - zero-padding
  - enbw
---

> **← [系列目錄](README.md) | [下一篇：第三篇解答 →](03_solutions.md)**

> **← [Series index](README.md) | [Next: Part 3 solutions →](03_solutions.md)**


本篇是[第二篇正文](../curriculum/02_advanced/02-fft.md)三道練習的完整解答。每一道都附上可直接執行的程式碼
（`solutions/02_solutions_demo.py`），程式會印出本文件引用的每一個數字。

Runnable code: `python3.10 solutions/02_solutions_demo.py`

> This is the full worked solution to the three exercises in
> [article 02](../curriculum/02_advanced/02-fft.md). Every number quoted below is printed by
> the companion script.

---

## 練習 1：量測 Kaiser 窗函數家族

### 做法

把 `window_metrics()` 擴充成接受任何 `get_window()` 的規格——函式裡本來就是把 `name` 直接
交給 `get_window`，所以把字串換成 `('kaiser', beta)` 元組就完成了「擴充成可接受 `beta`
參數」，下面所有程式碼不需要知道它量的是哪一族。窗本身的轉換在 32768 點上計算
（2048 點窗的 16 倍零填充），這樣第一個零點與旁瓣包絡不必對齊到 bin 格點。

### 量測結果

| 窗 | $w[0]$ | 主瓣寬度 (bins) | $-3$ dB 寬度 | 旁瓣峰值 | 衰減率 (dB/oct) | ENBW (bins) |
|---|---|---|---|---|---|---|
| $\beta = 0$ | 1.000000 | 2.000 | 0.885 | -13.26 | -5.77 | 1.000 |
| $\beta = 2$ | 0.438676 | 2.375 | 0.993 | -18.43 | -6.45 | 1.047 |
| $\beta = 6$ | 0.014873 | 4.375 | 1.401 | -43.81 | -10.99 | 1.467 |
| $\beta = 12$ | 0.000053 | 7.875 | 1.903 | -89.98 | -18.01 | 2.009 |

題目預期「衰減率由約 -5.8 改善到約 -18 dB/octave，主瓣寬度由 2.00 bins 增寬到約 7.9
bins」。實測 **-5.77 → -18.01 dB/octave** 與 **2.00 → 7.88 bins**，兩個預測都命中。

$\beta = 0$ 必須等同矩形窗，這是驗證過的而不是假設的：$w[0]$ 同為 1.000000、衰減率同為
-5.77 dB/octave、旁瓣同為 -13.26 dB。主瓣寬度在 $\beta \in [0,12]$ 上幾乎是線性的：

$$
W_{\text{main}} \approx 2.00 + 0.5045\,\beta \quad \text{bins}, \qquad R^2 = 0.9851
$$

從 $\beta = 6$ 拉到 $\beta = 12$ 要付 **3.50 bins** 的解析度，換來衰減率改善 **7.02 dB/octave**，
而且旁瓣壓到 **-90.0 dB**。

### 為什麼端點值決定衰減率

窗的「頻譜」其實是 $w[n]$ 在一個週期上的**週期延拓**的 DTFT。若 $w[0] \neq w[L-1]$，延拓在接縫
處有一個跳變，而**函數的跳變在頻譜上的衰減只有 6 dB/octave**——這是整個機制的核心。若
$w[0] = w[L-1]$ 則延拓連續；若連斜率也歸零（$w[1] = w[L-2]$），則衰減率爬到 **18 dB/octave**
的上限。把六個窗一起看，這個敘述是可以被否證的：

| 窗 | $w[0]$ | $\lvert w[0]\rvert$ | 旁瓣峰值 (dB) | 衰減率 (dB/oct) |
|---|---|---|---|---|
| boxcar | 1.000000 | 1.0e+00 | -13.26 | -5.77 |
| hamming | 0.080000 | 8.0e-02 | -42.68 | **-5.77** |
| hann | 0.000000 | 0.0e+00 | -31.48 | -18.12 |
| blackman | -0.000000 | 1.4e-17 | -58.12 | -16.83 |
| kaiser, 2 | 0.438676 | 4.4e-01 | -18.43 | -6.45 |
| kaiser, 6 | 0.014873 | 1.5e-02 | -43.81 | -10.99 |
| kaiser, 12 | 0.000053 | 5.3e-05 | -89.98 | -18.01 |

**Hamming 是最乾淨的反例**：它的旁瓣壓到 **-42.7 dB**，比 Hann 的 -31.5 dB 還深十倍，但衰減率
只有 **-5.77 dB/octave**，和矩形窗一模一樣。原因只有一個：$w[0] = 0.08 \neq 0$。也就是說
「旁瓣峰值」和「遠端衰減率」是兩個不同的量，前者由 $\beta$ 直接控制，後者由端點值控制。

把衰減率對端點值做擬合，兩者的關係是線性的：

$$
\text{roll-off} \approx -4.85 + 3.01\,\log_{10}\lvert w[0]\rvert \quad \text{dB/octave},
\qquad R^2 = 0.935
$$

（用 $|w[0]| > 10^{-12}$ 的五個窗擬合。）也就是每讓端點值小一個數量級，就賺到約 3 dB/octave 的
衰減率，而截距 $-4.85$ 對應的是 $\lvert w[0]\rvert \to 0$ 時的 -18 dB/octave 上限。

Kaiser 窗本身：

$$
w[n] = \frac{I_0\!\left(\pi\beta\sqrt{1 - \left(\tfrac{2n}{L}-1\right)^2}\right)}{I_0(\pi\beta)},
\qquad I_0(z)=\frac{1}{\pi}\int_0^\pi e^{z\cos\theta}\,d\theta
$$

端點處 $\sqrt{\cdot} \to 0$，所以 $w[0] = 1/I_0(\pi\beta)$。$\beta$ 越大 $I_0(\pi\beta)$ 越大，
端點就越接近 0——這就是題目說的「仔細觀察 $w[0]$ 如何趨近 0」的解析式依據。

### 陷阱

**旁瓣峰值和衰減率不是同一件事。** Hamming 的旁瓣比 Hann 深，遠端衰減卻更差。如果只查表看
「旁瓣峰值」這一欄，會誤以為 Hamming 是比 Hann 好的選擇；但只要訊號裡有一個很強的成分，
旁邊有第二個**很近**的成分要分辨，Hann 會把對方的殘餘壓到 31 dB，Hamming 只壓到 13 dB。
反過來若要看的是「背景裡還有多少餘震」，Hamming 的衰減率會輸掉 12 dB/octave。

**$\beta = 12$ 的主瓣已經有 7.9 bins 寬。** 這相當於把等效矩形濾波器的解析度變差近 4 倍。
若目標只是分辨相隔 3 bins 的兩個成分，$\beta = 6$（4.38 bins、旁瓣 -43.8 dB）就夠了，
$\beta = 12$ 是浪費。

![練習 1：Kaiser 窗的四個 beta。左圖為四條窗本身的頻譜（對數頻率軸），主瓣隨 beta 變寬、旁瓣地板隨 beta 下降；右圖為主瓣寬度（藍，左軸）與衰減率（紅，右軸）隨 beta 的變化，並在旁標出各點的端點值 w[0]。](assets/solutions/sol02_kaiser.png)

*Exercise 1 — the Kaiser family. (a) The transforms of the four windows on a log frequency axis: the main lobe widens and the side-lobe floor drops as $\beta$ grows. (b) Main-lobe width (blue, left axis) and roll-off (red, right axis) against $\beta$, with the endpoint value $w[0]$ printed beside each point.*

### Method

Generalise `window_metrics()` so that it accepts any `get_window()` specification — the function already passes `name` straight through to `get_window`, so replacing the string with a `('kaiser', beta)` tuple is all that "extend it to take a `beta` argument" requires, and none of the code below needs to know which family it is measuring. The transform of the window itself is computed on 32768 points (16× zero-padding of a 2048-point window), so that the first null and the side-lobe envelope do not have to be aligned to the bin grid.

### Measured results

| Window | $w[0]$ | Main-lobe width (bins) | $-3$ dB width | Side-lobe peak | Roll-off (dB/oct) | ENBW (bins) |
|---|---|---|---|---|---|---|
| $\beta = 0$ | 1.000000 | 2.000 | 0.885 | -13.26 | -5.77 | 1.000 |
| $\beta = 2$ | 0.438676 | 2.375 | 0.993 | -18.43 | -6.45 | 1.047 |
| $\beta = 6$ | 0.014873 | 4.375 | 1.401 | -43.81 | -10.99 | 1.467 |
| $\beta = 12$ | 0.000053 | 7.875 | 1.903 | -89.98 | -18.01 | 2.009 |

The exercise expects the roll-off to improve from roughly -5.8 to roughly -18 dB/octave, and the main-lobe width to widen from 2.00 bins to roughly 7.9 bins. Measured: **-5.77 → -18.01 dB/octave** and **2.00 → 7.88 bins** — both predictions are hit.

$\beta = 0$ has to equal the rectangular window, and that was verified rather than assumed: the same $w[0] = 1.000000$, the same roll-off of -5.77 dB/octave, the same side lobe at -13.26 dB. The main-lobe width is very nearly linear over $\beta \in [0,12]$:

$$
W_{\text{main}} \approx 2.00 + 0.5045\,\beta \quad \text{bins}, \qquad R^2 = 0.9851
$$

Going from $\beta = 6$ to $\beta = 12$ costs **3.50 bins** of resolution and buys **7.02 dB/octave** of roll-off, while pushing the side lobe down to **-90.0 dB**.

### Why the endpoint value sets the roll-off

The window's "spectrum" is really the DTFT of the **periodic extension** of $w[n]$ over one period. If $w[0] \neq w[L-1]$, the extension has a jump at the seam, and **a jump in the function decays at only 6 dB/octave in the spectrum** — that is the core of the whole mechanism. If $w[0] = w[L-1]$ the extension is continuous; if the slope vanishes as well ($w[1] = w[L-2]$), the roll-off climbs to the **18 dB/octave** ceiling. Seen across six windows at once, the statement is falsifiable:

| Window | $w[0]$ | $\lvert w[0]\rvert$ | Side-lobe peak (dB) | Roll-off (dB/oct) |
|---|---|---|---|---|
| boxcar | 1.000000 | 1.0e+00 | -13.26 | -5.77 |
| hamming | 0.080000 | 8.0e-02 | -42.68 | **-5.77** |
| hann | 0.000000 | 0.0e+00 | -31.48 | -18.12 |
| blackman | -0.000000 | 1.4e-17 | -58.12 | -16.83 |
| kaiser, 2 | 0.438676 | 4.4e-01 | -18.43 | -6.45 |
| kaiser, 6 | 0.014873 | 1.5e-02 | -43.81 | -10.99 |
| kaiser, 12 | 0.000053 | 5.3e-05 | -89.98 | -18.01 |

**Hamming is the cleanest counter-example**: its side lobe reaches **-42.7 dB**, ten times deeper than Hann's -31.5 dB, yet its roll-off is only **-5.77 dB/octave**, identical to the rectangular window. There is only one reason: $w[0] = 0.08 \neq 0$. In other words, "side-lobe peak" and "far-out roll-off" are two different quantities: the first is controlled directly by $\beta$, the second by the endpoint value.

Fitting roll-off against endpoint value gives a linear relation:

$$
\text{roll-off} \approx -4.85 + 3.01\,\log_{10}\lvert w[0]\rvert \quad \text{dB/octave},
\qquad R^2 = 0.935
$$

(fitted on the five windows with $|w[0]| > 10^{-12}$.) That is, every decade you shave off the endpoint value buys about 3 dB/octave of roll-off, and the intercept $-4.85$ corresponds to the -18 dB/octave ceiling as $\lvert w[0]\rvert \to 0$.

The Kaiser window itself is

$$
w[n] = \frac{I_0\!\left(\pi\beta\sqrt{1 - \left(\tfrac{2n}{L}-1\right)^2}\right)}{I_0(\pi\beta)},
\qquad I_0(z)=\frac{1}{\pi}\int_0^\pi e^{z\cos\theta}\,d\theta
$$

At the endpoints $\sqrt{\cdot} \to 0$, so $w[0] = 1/I_0(\pi\beta)$. The larger $\beta$ is, the larger $I_0(\pi\beta)$ becomes and the closer the endpoint comes to 0 — which is the analytic basis for the exercise's instruction to "watch carefully how $w[0]$ approaches 0".

### Pitfalls

**The side-lobe peak and the roll-off are not the same thing.** Hamming has deeper side lobes than Hann but worse far-out roll-off. If you only look up the "side-lobe peak" column in a table, you will conclude that Hamming is the better choice than Hann; but as soon as the signal contains a strong component with a second, **very close** component to resolve, Hann pushes the other's residue down by 31 dB while Hamming manages only 13 dB. Conversely, if what you want to know is "how much ringing is left in the background", Hamming loses by 12 dB/octave.

**The main lobe at $\beta = 12$ is already 7.9 bins wide.** That amounts to degrading the resolution of the equivalent rectangular filter by nearly a factor of 4, which is the price paid in resolution for the side-lobe floor bought in attenuation. If the goal is merely to resolve two components 3 bins apart, $\beta = 6$ (4.38 bins, side lobe -43.8 dB) is enough, and $\beta = 12$ is waste: the extra 3.50 bins of main-lobe width buy nothing that the specification asked for, while they cost time-domain smearing on every frame the window is applied to. Choosing $\beta$ is choosing which of the two failure modes you can live with.

---

## 練習 2：用零填充騙過自己

### 做法

取兩條間隔 0.3 Hz 的等幅餘弦。在 $N = 2048$、$f_s = 1000$ Hz 時，格點間隔
$\Delta f = f_s/N = 0.488281$ Hz，兩條相隔 $0.3/0.488281 = 0.61$ bins——比主瓣（2 bins）
還窄。接著做兩件**不同**的事：(a) 把同一段 2048 筆資料零填充到 8192、65536；
(b) 真的取更長的記錄。

### 量測結果 (a)：零填充

| 填充至 | 格點 $\Delta f$ (Hz) | 填充倍數 | 主瓣寬度 (Hz) | 谷底 (dB) | 峰數 |
|---|---|---|---|---|---|
| 2048 | 0.488281 | 1x | 0.9766 | -0.253 | 1 |
| 8192 | 0.122070 | 4x | 0.9766 | -0.391 | 1 |
| 65536 | 0.015259 | 32x | 0.9766 | -0.436 | 1 |

格點密了 **32 倍**，主瓣寬度一字不動地停在 **0.9766 Hz = 2f_s/N**，谷底從來沒有低於
-0.25 dB，而且**永遠只有一個峰**。題目的預測成立。

### 量測結果 (b)：真的加長記錄

| $N$ | $\Delta f$ (Hz) | 間隔 (bins) | 主瓣寬度 (Hz) | 谷底 (dB) | 峰數 | $T$ (s) |
|---|---|---|---|---|---|---|
| 2048 | 0.488281 | 0.61 | 0.9766 | -0.25 | 1 | 2.048 |
| 8192 | 0.122070 | 2.46 | 0.2441 | -11.80 | 2 | 8.192 |
| 16384 | 0.061035 | 4.92 | 0.1221 | **-29.28** | 2 | 16.384 |
| 32768 | 0.030518 | 9.83 | 0.0610 | -29.66 | 2 | 32.768 |
| 65536 | 0.015259 | 19.66 | 0.0305 | -30.96 | 2 | 65.536 |

題目要求「把 $N$ 增加到 65536，觀察兩峰終於分離，並計算所需的觀測時間」：**$T = 65536/1000
= 65.536$ 秒**，谷底 -31.0 dB。但實測顯示**更早就分離了**：$N = 16384$（16.4 s）就已經有
-29.3 dB 的谷底與兩個峰。這是題目裡可以修正的一個數字。

### 為什麼填充無效

零填充是把**同一段記錄**的 DTFT 在更密的頻率格點上求值：

$$
X_{\text{pad}}(f) = \sum_{n=0}^{N-1} x[n]e^{-j2\pi fn/f_s}
$$

被截斷的是**頻率格點**，不是時間視窗，所以 $N$ 一個樣本都沒多。矩形窗的 DTFT 是
Dirichlet 核

$$
\tilde{w}(k) = e^{-j\pi k(L-1)/L}\,\frac{\sin(\pi k L)}{\sin(\pi k / L)}
$$

其零點位於 $k = 1, 2, \ldots$，也就是**以 bin 為單位**。因此主瓣寬度恆為 2 bins = $2f_s/N$，
與填充倍數無關。要讓零點之間多出更多 bin，唯一的方法是讓記錄本身更長。

### 谷底要多深才夠用

上表給的是「最佳擺放」的谷底。真實訊號的頻率落點不由你決定，所以要把 sub-bin 偏移全部掃
一遍（$N = 8192$，21 個位置）：

| 間隔 (bins) | 最壞情況 (dB) | 最佳情況 (dB) | 0.3 Hz 所需 $T$ (s) |
|---|---|---|---|
| 1.0 | -0.21 | -62.09 | 3.333 |
| 1.5 | -0.93 | -7.45 | 5.000 |
| 2.0 | -8.13 | -300.00 | 6.667 |
| 2.5 | -10.36 | -13.60 | 8.333 |
| 3.0 | -25.59 | -62.09 | 10.000 |
| 3.5 | -13.96 | -17.94 | 11.667 |
| 4.0 | -21.89 | -300.00 | 13.333 |
| 5.0 | -34.60 | -62.09 | 16.667 |
| 6.0 | -29.14 | -300.00 | 20.000 |
| 8.0 | -34.12 | -300.00 | 26.667 |

兩個可記的規律：

- **偶數 bin 間隔時最佳情況是數值零。** 這不是巧合：兩條餘弦關於某個 bin 對稱時，它們在該
  bin 的泄漏振幅與相位正好相消。設計規格不能建立在這種巧合上。
- **半整數間隔是最壞擺放**，因為中點永遠落在兩個 bin 之間。3.0 bins 的最壞情況是 -25.59 dB，
  3.5 bins 卻掉回 -13.96 dB——所以最壞情況**不是間隔的單調函數**。

實務規則是 **4 bins**：$\Delta f \le \text{sep}/4$，也就是 $T \ge 4/\text{sep} = 13.3$ s 對
0.3 Hz 的一對。Rayleigh 判準（2 bins）只給出「可能分離」的下界 $N \ge 6667$（6.667 s），
要 -20 dB 的谷底需要約 4 倍，即 $N \approx 26668$（26.7 s）。

### 陷阱

**零填充到 32 倍看起來像「解析度變好了」。** 曲線變平滑了，主瓣頂點的讀值也準了（可以補上
scalloping loss），但主瓣的**寬度一字未變**。這是圖 (a) 唯一想說的事：平滑 ≠ 分辨。

**谷底的深度會被「離 bin 中心多遠」綁住。** 上表最佳情況的 -300.00 dB 不是無限深，而是
$10^{-13}$ 的數值地板。實際上如果兩條正弦不在 bin 中心，即使相隔 19.66 bins，谷底也只到
-31 dB 左右——因為殘留的是泄漏，不是解析度不足。

![練習 2：零填充與加長記錄。左圖為同一段 2048 筆資料在 1x、4x、32x 零填充下的頻譜，主瓣寬度恆為 0.9766 Hz；右圖為谷底深度對記錄長度，紅色橫線為三種填充量（往右延伸但高度不變），綠色折線為真正加長記錄。](assets/solutions/sol02_zero_padding.png)

*Exercise 2 — zero padding versus a longer record. (a) The spectrum of the same 2048-sample record at 1x, 4x and 32x padding: the main lobe stays 0.9766 Hz wide throughout. (b) Depth of the inter-tone null against record length; the red bars are the three padding factors, which reach further right without getting any deeper, while the green line is genuinely longer records.*

### Method

Take two equal cosines 0.3 Hz apart. At $N = 2048$ and $f_s = 1000$ Hz the grid spacing is $\Delta f = f_s/N = 0.488281$ Hz, so the two sit $0.3/0.488281 = 0.61$ bins apart — narrower than the main lobe (2 bins). Then do two **different** things: (a) zero-pad the same 2048-sample record out to 8192 and 65536; (b) actually take a longer record.

### Measured results (a): zero padding

| Padded to | Grid $\Delta f$ (Hz) | Padding factor | Main-lobe width (Hz) | Null (dB) | Peaks |
|---|---|---|---|---|---|
| 2048 | 0.488281 | 1x | 0.9766 | -0.253 | 1 |
| 8192 | 0.122070 | 4x | 0.9766 | -0.391 | 1 |
| 65536 | 0.015259 | 32x | 0.9766 | -0.436 | 1 |

The grid got **32× denser** while the main-lobe width did not move by a single digit — it stays at **0.9766 Hz = 2f_s/N** — the null never fell below -0.25 dB, and there is **always exactly one peak**. The exercise's prediction holds.

### Measured results (b): genuinely longer records

| $N$ | $\Delta f$ (Hz) | Spacing (bins) | Main-lobe width (Hz) | Null (dB) | Peaks | $T$ (s) |
|---|---|---|---|---|---|---|
| 2048 | 0.488281 | 0.61 | 0.9766 | -0.25 | 1 | 2.048 |
| 8192 | 0.122070 | 2.46 | 0.2441 | -11.80 | 2 | 8.192 |
| 16384 | 0.061035 | 4.92 | 0.1221 | **-29.28** | 2 | 16.384 |
| 32768 | 0.030518 | 9.83 | 0.0610 | -29.66 | 2 | 32.768 |
| 65536 | 0.015259 | 19.66 | 0.0305 | -30.96 | 2 | 65.536 |

The exercise asks you to "increase $N$ to 65536, watch the two peaks finally separate, and compute the observation time required": **$T = 65536/1000 = 65.536$ s**, with a null of -31.0 dB. The measurement shows they **separate earlier**: $N = 16384$ (16.4 s) already gives a -29.3 dB null and two peaks. That is one number in the exercise that can be corrected.

### Why padding fails

Zero padding evaluates the DTFT of the **same record** on a denser frequency grid:

$$
X_{\text{pad}}(f) = \sum_{n=0}^{N-1} x[n]e^{-j2\pi fn/f_s}
$$

What is being subdivided is the **frequency grid**, not the time window, so not one extra sample is gained. The DTFT of the rectangular window is the Dirichlet kernel

$$
\tilde{w}(k) = e^{-j\pi k(L-1)/L}\,\frac{\sin(\pi k L)}{\sin(\pi k / L)}
$$

whose nulls sit at $k = 1, 2, \ldots$, that is, **measured in bins**. The main-lobe width is therefore always 2 bins = $2f_s/N$, independent of the padding factor. The only way to fit more bins between nulls is to make the record itself longer.

### How deep a null has to be

The table above gives the null for the "best placement". Where a real signal's frequencies land is not up to you, so the whole sub-bin offset has to be swept ($N = 8192$, 21 positions):

| Spacing (bins) | Worst case (dB) | Best case (dB) | $T$ (s) needed for 0.3 Hz |
|---|---|---|---|
| 1.0 | -0.21 | -62.09 | 3.333 |
| 1.5 | -0.93 | -7.45 | 5.000 |
| 2.0 | -8.13 | -300.00 | 6.667 |
| 2.5 | -10.36 | -13.60 | 8.333 |
| 3.0 | -25.59 | -62.09 | 10.000 |
| 3.5 | -13.96 | -17.94 | 11.667 |
| 4.0 | -21.89 | -300.00 | 13.333 |
| 5.0 | -34.60 | -62.09 | 16.667 |
| 6.0 | -29.14 | -300.00 | 20.000 |
| 8.0 | -34.12 | -300.00 | 26.667 |

Two rules worth recording:

- **At even bin spacings the best case is numerical zero.** This is not a coincidence: when the two cosines are symmetric about a bin, their leakage amplitudes and phases at that bin cancel exactly. A design specification cannot be built on such a coincidence.
- **Half-integer spacings are the worst placement**, because the midpoint always falls between two bins. The worst case at 3.0 bins is -25.59 dB, while 3.5 bins falls back to -13.96 dB — so the worst case is **not a monotone function of the spacing**.

The practical rule is **4 bins**: $\Delta f \le \text{sep}/4$, that is $T \ge 4/\text{sep} = 13.3$ s for a 0.3 Hz pair. The Rayleigh criterion (2 bins) only gives the lower bound for "possibly separable", $N \ge 6667$ (6.667 s); a -20 dB null needs about four times that, $N \approx 26668$ (26.7 s).

### Pitfalls

**Zero-padding by 32× looks like "the resolution got better".** The curve is smoother and the reading at the top of the main lobe is more accurate (it lets you fill in the scalloping loss), but the main lobe's **width has not changed by a single digit**. That is the only thing panel (a) is there to say: smoother ≠ resolved.

**The depth of the null is tied to how far you are from a bin centre.** The -300.00 dB in the best-case column above is not infinitely deep but a numerical floor at $10^{-13}$. In practice, if the two sinusoids are not on bin centres, then even at 19.66 bins apart the null only reaches about -31 dB — because what is left over is leakage, not insufficient resolution.

---

## 練習 3：驗證 ENBW 的物理意義

### 做法

產生**單位功率譜密度**的白雜訊（$\sigma = 1$，標準常態），用各窗加權後做 DFT，讀每個 bin 的
平均功率，再除以矩形窗的同一個量。這裡有一個決定量測是否成立的操作細節。

### 量測結果

| 窗 | ENBW (bins) | 每 bin 功率 | 比矩形窗 | 原始 bin 功率 | 原始比值 |
|---|---|---|---|---|---|
| boxcar | 1.0000 | 0.000061 | 1.0000 | 65397.9 | 1.0000 |
| hann | 1.5000 | 0.000091 | **1.5003** | 24528.9 | 0.3751 |
| hamming | 1.3628 | 0.000083 | 1.3628 | 25989.0 | 0.3974 |
| blackman | 1.7268 | 0.000105 | **1.7294** | 19950.9 | 0.3051 |

題目預測漢寧窗 1.5、布萊克曼窗 1.727。實測 **1.5003** 與 **1.7294**，命中。

### 為什麼要先除以 coherent gain

這是本題唯一真正的機制，而且它決定了量測會不會成功。設 $x[n]$ 為方差 $\sigma^2$ 的白雜訊、
$X[k] = \sum_n w[n]x[n]e^{-j2\pi kn/N}$，則

$$
\mathbb{E}\lvert X[k]\rvert^2 = \sigma^2 \sum_n w[n]^2
$$

所以**原始** bin 功率正比於 $\sum w^2$，它對矩形窗的比值是 Hann 的 $\frac{3}{8} = 0.375$、
Blackman 的 $0.3046$——跟 ENBW 一點關係都沒有（上表最後兩欄正是這兩個數）。

頻譜估計器實際使用的是**校準過**的頻譜：先除以 coherent gain $w$ 的平均值，讓落在 bin
中心的單位振幅正弦讀出 1.0。於是

$$
\mathbb{E}\left[\left(\frac{2\lvert X[k]\rvert}{\sum_n w[n]}\right)^2\right]
= \frac{4\sigma^2}{N}\cdot\underbrace{\frac{N\sum_n w[n]^2}{\left(\sum_n w[n]\right)^2}}_{\text{ENBW}}
$$

對矩形窗相除，ENBW 的因子就消掉了，得到

$$
\frac{P_{\text{bin}}(w)}{P_{\text{bin}}(\text{boxcar})} = \frac{N\sum w^2}{\left(\sum w\right)^2} = \mathrm{ENBW}(w)
$$

這就是「ENBW = 等效矩形濾波器帶寬」的**可量測**意義：窗把同一份白噪聲能量攤到 ENBW 那麼多
個等效 bin 上，每個 bin 就比理想的 1-bin 矩形濾波器多得到那麼多份噪聲。

### 殘差是估計誤差還是系統偏差

$N = 65536$ 時 Hann 的比值是 1.5003，比精確值 1.5000 高了 0.02%。把記錄拉長：

| $N$ | bins | Hann 比值 | Hann ENBW | Blackman 比值 | Blackman ENBW |
|---|---|---|---|---|---|
| 4096 | 2048 | 1.5538 | 1.5000 | 1.7870 | 1.7268 |
| 16384 | 8192 | 1.5025 | 1.5000 | 1.7245 | 1.7268 |
| 65536 | 32768 | 1.5003 | 1.5000 | 1.7294 | 1.7268 |
| 262144 | 131072 | 1.5011 | 1.5000 | 1.7282 | 1.7268 |

差距隨記錄長度收斂。$K$ 個獨立指數變數的平均，相對起伏是 $1/\sqrt{K}$：$N = 4096$ 時
$K = 2048$ 給 $1/\sqrt{K} = 0.0221$，正好是 1.5538 對 1.5000 的 3.6% 差距的量級；
$N = 262144$ 時 $1/\sqrt{K} = 0.0028$，差距也只剩 0.07%。**這是估計誤差，不是偏差**。

### 陷阱

**忘記除以 coherent gain 就會得到 0.375 與 0.305。** 這兩個數字看起來也很合理（它們確實是窗
的能量比），但和 ENBW 無關。如果有人拿「加窗後每 bin 功率變小」去證明 ENBW > 1，方向就
反了：加了窗之後**同一個 bin 的噪聲功率變大**，因為窗把更多能量擠進了少數幾個 bin。

**ENBW 是噪聲指標，不是解析度指標。** ENBW 大表示同一個 bin 裡混進更多噪聲；解析度是由主瓣
寬度決定的。Hann 的 ENBW 是 1.5 而主瓣寬度是 4 bins，兩者沒有固定比例。真正把這兩件事綁在
一起的是 $\beta$ 這個旋鈕：Kaiser 的 ENBW 從 1.000 只長到 2.009（很慢），主瓣寬度卻從 2.00
bins 長到 7.88 bins（很快）。分清楚「浪費了多少噪聲預算」與「損失了多少解析度」。

![練習 3：ENBW 的可量測意義。左圖為四個窗的每 bin 噪聲功率比（藍）與由係數算出的 ENBW（綠），兩者逐格吻合；右圖為同一比值在四種噪聲記錄長度下的收斂情形，虛線為精確的 ENBW。](assets/solutions/sol02_enbw.png)

*Exercise 3 — what ENBW physically means. (a) Measured per-bin noise power ratio (blue) beside the ENBW computed from the coefficients (green); they agree bar for bar. (b) The same ratio at four noise-record lengths against the fixed ENBW reference, showing that the residual gap is estimator noise.*

### Method

Generate white noise with **unit power spectral density** ($\sigma = 1$, standard normal), weight it with each window, take the DFT, read the mean power in each bin, and then divide by the same quantity for the rectangular window. One operational detail decides whether this measurement works at all.

### Measured results

| Window | ENBW (bins) | Power per bin | Ratio to boxcar | Raw bin power | Raw ratio |
|---|---|---|---|---|---|
| boxcar | 1.0000 | 0.000061 | 1.0000 | 65397.9 | 1.0000 |
| hann | 1.5000 | 0.000091 | **1.5003** | 24528.9 | 0.3751 |
| hamming | 1.3628 | 0.000083 | 1.3628 | 25989.0 | 0.3974 |
| blackman | 1.7268 | 0.000105 | **1.7294** | 19950.9 | 0.3051 |

The exercise predicts 1.5 for Hann and 1.727 for Blackman. Measured: **1.5003** and **1.7294** — both hit.

### Why the coherent gain has to be divided out first

This is the only real mechanism in the exercise, and it decides whether the measurement succeeds at all. Let $x[n]$ be white noise of variance $\sigma^2$ and $X[k] = \sum_n w[n]x[n]e^{-j2\pi kn/N}$; then

$$
\mathbb{E}\lvert X[k]\rvert^2 = \sigma^2 \sum_n w[n]^2
$$

So the **raw** bin power is proportional to $\sum w^2$, whose ratio to the rectangular window is $\frac{3}{8} = 0.375$ for Hann and $0.3046$ for Blackman — nothing to do with ENBW (the last two columns of the table above are exactly those two numbers).

What a spectrum estimator actually uses is a **calibrated** spectrum: divide by the mean of the coherent gain $w$ first, so that a unit-amplitude sinusoid landing on a bin centre reads 1.0. Then

$$
\mathbb{E}\left[\left(\frac{2\lvert X[k]\rvert}{\sum_n w[n]}\right)^2\right]
= \frac{4\sigma^2}{N}\cdot\underbrace{\frac{N\sum_n w[n]^2}{\left(\sum_n w[n]\right)^2}}_{\text{ENBW}}
$$

Dividing by the rectangular window cancels the ENBW factor and leaves

$$
\frac{P_{\text{bin}}(w)}{P_{\text{bin}}(\text{boxcar})} = \frac{N\sum w^2}{\left(\sum w\right)^2} = \mathrm{ENBW}(w)
$$

This is the **measurable** meaning of "ENBW = equivalent rectangular filter bandwidth": the window spreads the same white-noise energy over ENBW equivalent bins, so each bin receives that many times as much noise as an ideal 1-bin rectangular filter would. Read as a design statement, it says that widening the window costs you noise budget and buys you main-lobe shape, and the exchange rate between the two is exactly ENBW bins for one.

### Is the residual estimator error or systematic bias?

At $N = 65536$ Hann's ratio is 1.5003, 0.02% above the exact 1.5000. Lengthening the record:

| $N$ | bins | Hann ratio | Hann ENBW | Blackman ratio | Blackman ENBW |
|---|---|---|---|---|---|
| 4096 | 2048 | 1.5538 | 1.5000 | 1.7870 | 1.7268 |
| 16384 | 8192 | 1.5025 | 1.5000 | 1.7245 | 1.7268 |
| 65536 | 32768 | 1.5003 | 1.5000 | 1.7294 | 1.7268 |
| 262144 | 131072 | 1.5011 | 1.5000 | 1.7282 | 1.7268 |

The gap converges as the record grows. The mean of $K$ independent exponential variables has a relative fluctuation of $1/\sqrt{K}$: at $N = 4096$, $K = 2048$ gives $1/\sqrt{K} = 0.0221$, which is the scale of the 3.6% gap between 1.5538 and 1.5000; at $N = 262144$, $1/\sqrt{K} = 0.0028$ and the gap is down to 0.07%. **This is estimator error, not bias.**

### Pitfalls

**Forgetting to divide out the coherent gain gives you 0.375 and 0.305.** Those numbers look just as reasonable (they really are the window's energy ratios), but they have nothing to do with ENBW. Anyone who argues for ENBW > 1 from "the per-bin power gets smaller after windowing" has the sign backwards: after windowing, the noise power **in the same bin gets larger**, because the window squeezes more energy into fewer bins.

**ENBW is a noise figure, not a resolution figure.** A large ENBW means more noise is mixed into the same bin; resolution is decided by the main-lobe width. Hann's ENBW is 1.5 while its main lobe is 4 bins wide, and there is no fixed ratio between the two. What genuinely ties the two together is the $\beta$ knob: the Kaiser ENBW grows only slowly, from 1.000 to 2.009, while the main-lobe width grows fast, from 2.00 bins to 7.88 bins. Keep separate track of "how much noise budget was wasted" and "how much resolution was lost".

---

## 小結

| 量 | 關係 | 實測 |
|---|---|---|
| Kaiser 主瓣寬度 | $\approx 2.00 + 0.5045\,\beta$ bins | $R^2 = 0.9851$ |
| Kaiser 衰減率 | $\beta=0$：-5.77；$\beta=12$：-18.01 dB/oct | 預期 -5.8 → -18 ✓ |
| 衰減率的成因 | 端點跳變 → 6 dB/oct；連續且斜率歸零 → 18 dB/oct | Hamming：旁瓣 -42.7 dB，衰減率仍 -5.77 |
| 零填充 | 格點 $\Delta f$ 變密，主瓣 $2f_s/N$ **不變** | 32x 填充後谷底仍 -0.44 dB，1 個峰 |
| 加長記錄 | 間隔 $\ge 4$ bins 才有保證的 -20 dB 谷底 | 0.3 Hz 需 $T \ge 13.3$ s |
| 每 bin 功率比 | $=$ ENBW（需先除 coherent gain） | Hann 1.5003、Blackman 1.7294 |
| 不除 coherent gain | 給出 $\sum w^2$ 之比，與 ENBW 無關 | 0.3751、0.3051 |

## Takeaways

| Quantity | Relation | Measured |
|---|---|---|
| Kaiser main-lobe width | $\approx 2.00 + 0.5045\,\beta$ bins | $R^2 = 0.9851$ |
| Kaiser decay rate | $\beta=0$: -5.77; $\beta=12$: -18.01 dB/oct | expected -5.8 → -18 ✓ |
| Cause of the decay rate | endpoint discontinuity → 6 dB/oct; continuous with zero slope → 18 dB/oct | Hamming: sidelobes -42.7 dB, decay rate still -5.77 |
| Zero padding | grid $\Delta f$ gets denser, main lobe $2f_s/N$ **unchanged** | after 32x padding the null is still -0.44 dB, 1 peak |
| Longer record | separation $\ge 4$ bins needed for a guaranteed -20 dB null | 0.3 Hz needs $T \ge 13.3$ s |
| Power ratio per bin | $=$ ENBW (coherent gain must be divided out first) | Hann 1.5003, Blackman 1.7294 |
| Not dividing out coherent gain | gives a ratio of $\sum w^2$, unrelated to ENBW | 0.3751, 0.3051 |

## Next

- Back to [article 02](../curriculum/02_advanced/02-fft.md)
- Continue to [article 03 solutions](03_solutions.md)
