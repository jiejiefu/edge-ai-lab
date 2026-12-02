---
title_en: "Adaptive Filtering: LMS and RLS Algorithms: Exercise Solutions (Part 10)"
title: "自適應濾波：LMS 與 RLS 演算法：練習解答（系列第十篇）"
author: "Signal Processing Team"
date: "2026-05-18"
layout: article
tags:
  - signal-processing
  - exercises
  - adaptive-filtering
  - lms
  - rls
  - numerical-stability
  - misadjustment
---

> **← [系列目錄](README.md) | [下一篇：參數化譜估計 解答 →](11_solutions.md)**

> **← [Series index](README.md) | [Next: Part 11 solutions →](11_solutions.md)**


本篇是[第十篇正文](../curriculum/02_advanced/10-adaptive-filtering.md)三道練習的完整解答。每一道都附上可直接執行的
程式碼（`solutions/10_solutions_demo.py`），程式會印出本文件引用的每一個數字。

Runnable code: `python3.10 solutions/10_solutions_demo.py`

> This is the full worked solution to the three exercises in
> [article 10](../curriculum/02_advanced/10-adaptive-filtering.md). Every number quoted below is printed
> by the companion script.
>
> **Exercise 1's predictions hold. Exercises 2 and 3 each contain one claim that does
> not survive measurement:**
>
> | Exercise claim | Measured |
> |---|---|
> | Ex. 1: LMS settling grows with $\kappa$, RLS barely moves; `MU_BOUND = 2/lambda_max` falls | **confirmed** — LMS 512 → 967 samples over $\kappa$ 1.11 → 74.72, RLS 109 → 70, `MU_BOUND` 1.9285 → 0.0899 |
> | Ex. 2: `asym = trace(abs(P - P.T)) / trace(abs(P))` detects $\mathbf{P}$ losing symmetry | **the statistic is identically zero for every $\mathbf{P}$** — `trace()` takes the diagonal of a skew-symmetric matrix. The Frobenius version works and reads 4.422e-17 |
> | Ex. 2: raising $\lambda$ makes $\mathbf{P}$ overflow 64-bit range | **$\mathbf{P}$ shrinks, it does not overflow**: final $\max\lvert P\rvert$ falls 1.501e-02 → 7.566e-04, a factor 20. The real fixed-point failure is the opposite one, underflow |
> | Ex. 3: raising `SIGMA_V` from 0.01 to 0.1 offsets the two dB curves by $20\log_{10}(100)=20$ dB | **the offset is −0.040 to +0.342 dB, and $20\log_{10}(100)=40$ not 20.** A misadjustment is a ratio, so the predicted offset is **0 dB** |

---

## 練習 1：把 $\kappa$ 掃描一遍

### 做法

`A_POLE` 依序取 0.0, 0.3, 0.5, 0.7, 0.8, 0.9。**所有案例由同一組創新序列驅動**（腳本把 `np.random.randn`
的兩個陣列只抽一次並重複使用），所以只有遞推式改變，比較是受控的實驗。LMS 的 $\mu=0.01$、NLMS 的
$\mu=0.5$、RLS 的 $\lambda=0.99$ **全部固定**，唯一的自變數就是 $\kappa$。

收斂樣本用權重誤差 $\|\mathbf{w}_n-\mathbf{w}^*\|_2 < 10^{-2}$ 的首個 $n$。

### 量測結果

| `A_POLE` | $\kappa$ | $2/\lambda_{\max}$ | $2/(M\sigma_x^2)$ | LMS | NLMS | RLS | LMS/RLS | $M\kappa$ |
|---|---|---|---|---|---|---|---|---|
| 0.0 | **1.111** | 1.9285 | 0.4096 | **512** | 32 | 109 | 4.7 | 5.6 |
| 0.3 | 2.887 | 1.1384 | 0.3750 | **524** | 36 | 69 | 7.6 | 14.4 |
| 0.5 | 6.253 | 0.6829 | 0.3104 | **668** | 66 | 57 | 11.7 | 31.3 |
| 0.7 | 15.963 | 0.3387 | 0.2126 | **810** | 112 | 57 | 14.2 | 79.8 |
| 0.8 | 29.666 | 0.2035 | 0.1509 | **923** | 123 | 65 | 14.2 | 148.3 |
| 0.9 | **74.719** | 0.0899 | 0.0799 | **967** | 156 | 70 | 13.8 | 373.6 |

**練習的預測成立，但形式是「近似線性 + 大的截距」，而不是純粹的 $\propto\kappa$。**
最小平方式擬合給出

$$
\text{settling} = 5.9\,\kappa + 606.6
$$

（$\kappa$ 由 1.11 到 74.72），而教科書的 $M\kappa$ 只給出 5.6 到 373.6——它在 $\kappa$ 小時太小、
在 $\kappa$ 大時太大。中間那 606.6 個樣本正是**由 $\mu$ 決定的指數尾巴**，與 $\kappa$ 無關。

**RLS 幾乎不動**：57 到 109 個樣本，在 $\kappa$ 跨越 67 倍的整個掃描裡。**這就是「RLS 把 $\mathbf{R}$ 正規化掉」
的實證**——RLS 的收斂因子是 $\mathbf{R}$ 的特徵向量的同一個函數，所以 $\kappa$ 不出現在裡面。
代價是它在 $\kappa$ 最小時**反而最慢**（109 對 LMS 的 512，只快 4.7 倍）；到了 $\kappa=74.7$ 這個比值是 13.8。
NLMS 落在兩者之間（32 → 156），因為它把輸入功率正規化掉但沒有把 $\mathbf{R}$ 的形狀正規化掉。

### 量測結果：同一個 $\mu$，愈少的預算

| `A_POLE` | $\kappa$ | $2/\lambda_{\max}$ | 預算用量 $\mu/(2/\lambda_{\max})$ | 收斂樣本 | 地板高出噪聲地板 |
|---|---|---|---|---|---|
| 0.0 | 1.11 | 1.9285 | **0.5 %** | 512 | +0.55 dB |
| 0.3 | 2.89 | 1.1384 | 0.9 % | 524 | +0.55 dB |
| 0.5 | 6.25 | 0.6829 | 1.5 % | 668 | +0.57 dB |
| 0.7 | 15.96 | 0.3387 | 3.0 % | 810 | +0.62 dB |
| 0.8 | 29.67 | 0.2035 | 4.9 % | 923 | +0.70 dB |
| 0.9 | 74.72 | 0.0899 | **11.1 %** | 967 | +0.99 dB |

**同一個 $\mu=0.01$，在白噪聲輸入上只用掉 0.5 % 的穩定性預算，在最差的有色輸入上用掉 11.1 %——
相差 21 倍。** 這就是練習第二個預測的實測版本：不是「$\mu$ 變得不夠用」，而是「同一個 $\mu$ 的**含義**改變了」。

把極限外推，$2/\lambda_{\max}$ 跌破 $\mu=0.01$ 的極點是 **`A_POLE = 0.99`**（此時 $\lambda_{\max}=330.4$、
極限 0.0061）。超過這個極點，正文的步長在名義上就不穩定了，只剩 NLMS 與 RLS 可用。

### 為什麼 LMS 會隨 $\kappa$ 變慢

在 $\mathbf{R}$ 的特徵向量座標下，LMS 的更新是 $\mathbf{w}\mathrel{+}=\mu e\mathbf{x}$，第 $i$ 個方向的有效
步長是 $\mu\lambda_i$，所以收斂時間是

$$
n_i\propto\frac{1}{\mu\lambda_i}\quad\Longrightarrow\quad n_{\text{slow}}\approx\frac{M}{\mu\lambda_{\min}}
$$

$\lambda_{\min}$ 隨 $\kappa=\lambda_{\max}/\lambda_{\min}$ 增長而變小，於是最慢方向主導一切。RLS 則是
$\mathbf{w}\mathrel{+}=\mathbf{k}e$ 且 $\mathbf{k}=\mathbf{P}\mathbf{x}/(\lambda+\mathbf{x}^{\!T}\mathbf{P}\mathbf{x})$，
每個方向的收斂因子都相同（$\mathbf{R}$ 被遞推地「除掉」了），所以 $\kappa$ 不出現。

### 陷阱

- **$\kappa=1$ 時 RLS 並不是最快的。** 白輸入那一列 RLS 要 109 個樣本，LMS 要 512，比例只有 4.7；
  $\kappa=74.7$ 時這個比例是 13.8。「RLS 比 LMS 快」是一個**病態度**的陳述，不是演算法品質的陳述。
- **$M\kappa$ 這條規則在兩端都不準。** 它低估小 $\kappa$、高估大 $\kappa$。真正的式子還有一個與 $\kappa$
  無關的指數尾巴（擬合截距 606.6），而那個尾巴正是由 $\mu$ 決定的。
- **$\mu$ 的「可用範圍」是相對於 $2/\lambda_{\max}$ 而言的。** 同一個 $\mu$ 在不同 $\kappa$ 下買到的
  動態範圍差 21 倍，這比「$2/\lambda_{\max}$ 變小了」更可用來描述實際風險。

![練習 1：三個面板。(a) 收斂樣本數對 $\kappa$ 的雙對數圖，LMS 隨之增長、RLS 幾乎不動，疊上最小平方式擬合與 $M\kappa$ 參考線；(b) $\kappa$ 與 $2/\lambda_{\max}$ 對 AR(1) 極點的雙軸柱狀圖；(c) 固定 $\mu$ 時的失調量與預算用量都隨 $\kappa$ 上升。](assets/solutions/sol10_kappa.png)

*Exercise 1 — three panels. (a) Settling sample against $\kappa$ on log-log axes: LMS grows with it, RLS does not, with the least-squares fit and the $M\kappa$ estimate. (b) $\kappa$ and $2/\lambda_{\max}$ against the AR(1) pole, twin axes. (c) At a fixed $\mu$ both the misadjustment and the share of the stability budget used grow with $\kappa$.*

### Method

`A_POLE` takes the values 0.0, 0.3, 0.5, 0.7, 0.8, 0.9 in turn. **Every case is driven by the
same innovation sequence** (the script draws the two `np.random.randn` arrays once and reuses
them), so only the recursion changes and the comparison is a controlled experiment. LMS's
$\mu=0.01$, NLMS's $\mu=0.5$ and RLS's $\lambda=0.99$ are **all fixed**, and $\kappa$ is the only
independent variable.

The settling count is the first $n$ at which the weight error satisfies
$\|\mathbf{w}_n-\mathbf{w}^*\|_2 < 10^{-2}$.

### Measured results

| `A_POLE` | $\kappa$ | $2/\lambda_{\max}$ | $2/(M\sigma_x^2)$ | LMS | NLMS | RLS | LMS/RLS | $M\kappa$ |
|---|---|---|---|---|---|---|---|---|
| 0.0 | **1.111** | 1.9285 | 0.4096 | **512** | 32 | 109 | 4.7 | 5.6 |
| 0.3 | 2.887 | 1.1384 | 0.3750 | **524** | 36 | 69 | 7.6 | 14.4 |
| 0.5 | 6.253 | 0.6829 | 0.3104 | **668** | 66 | 57 | 11.7 | 31.3 |
| 0.7 | 15.963 | 0.3387 | 0.2126 | **810** | 112 | 57 | 14.2 | 79.8 |
| 0.8 | 29.666 | 0.2035 | 0.1509 | **923** | 123 | 65 | 14.2 | 148.3 |
| 0.9 | **74.719** | 0.0899 | 0.0799 | **967** | 156 | 70 | 13.8 | 373.6 |

**The exercise's prediction holds, but in the form "approximately linear plus a large
intercept" rather than a pure $\propto\kappa$.** The least-squares fit gives

$$
\text{settling} = 5.9\,\kappa + 606.6
$$

over $\kappa$ from 1.11 to 74.72, whereas the textbook $M\kappa$ spans only 5.6 to 373.6 — too
small at small $\kappa$ and too large at large $\kappa$. Those 606.6 samples in between are the
**$\mu$-dependent exponential tail**, and have nothing to do with $\kappa$.

**RLS barely moves**: 57 to 109 samples across a sweep in which $\kappa$ changes 67-fold. **That
is the empirical content of "RLS normalises $\mathbf{R}$ away"** — RLS's convergence factor is the
same function of $\mathbf{R}$'s eigenvectors, so $\kappa$ does not appear in it. The price is that
RLS is **slowest when $\kappa$ is smallest** (109 against LMS's 512, only 4.7 times faster); at
$\kappa=74.7$ that ratio is 13.8. NLMS falls between the two (32 → 156), because it normalises
the input power away but not the shape of $\mathbf{R}$.

### Measured results: the same $\mu$, a smaller budget

| `A_POLE` | $\kappa$ | $2/\lambda_{\max}$ | budget used $\mu/(2/\lambda_{\max})$ | settling samples | floor above the noise floor |
|---|---|---|---|---|---|
| 0.0 | 1.11 | 1.9285 | **0.5 %** | 512 | +0.55 dB |
| 0.3 | 2.89 | 1.1384 | 0.9 % | 524 | +0.55 dB |
| 0.5 | 6.25 | 0.6829 | 1.5 % | 668 | +0.57 dB |
| 0.7 | 15.96 | 0.3387 | 3.0 % | 810 | +0.62 dB |
| 0.8 | 29.67 | 0.2035 | 4.9 % | 923 | +0.70 dB |
| 0.9 | 74.72 | 0.0899 | **11.1 %** | 967 | +0.99 dB |

**The same $\mu=0.01$ spends only 0.5 % of the stability budget on white-noise input and 11.1 % on
the worst coloured input — a factor of 21.** That is the measured form of the exercise's second
prediction: it is not that "$\mu$ stops being enough" but that "the **meaning** of the same $\mu$
changes".

Extrapolating the limit, $2/\lambda_{\max}$ drops below $\mu=0.01$ at **`A_POLE = 0.99`** (where
$\lambda_{\max}=330.4$ and the limit is 0.0061). Past that pole the article's step size is
nominally unstable and only NLMS and RLS remain usable.

### Why LMS slows down as $\kappa$ grows

In the eigenvector coordinates of $\mathbf{R}$, the LMS update is $\mathbf{w}\mathrel{+}=\mu
e\mathbf{x}$, so the effective step in direction $i$ is $\mu\lambda_i$ and the convergence time
is

$$
n_i\propto\frac{1}{\mu\lambda_i}\quad\Longrightarrow\quad n_{\text{slow}}\approx\frac{M}{\mu\lambda_{\min}}
$$

$\lambda_{\min}$ shrinks as $\kappa=\lambda_{\max}/\lambda_{\min}$ grows, so the slowest direction
dominates everything. RLS, by contrast, is $\mathbf{w}\mathrel{+}=\mathbf{k}e$ with
$\mathbf{k}=\mathbf{P}\mathbf{x}/(\lambda+\mathbf{x}^{\!T}\mathbf{P}\mathbf{x})$, and every
direction shares the same convergence factor ($\mathbf{R}$ is recursively "divided out"), so
$\kappa$ does not appear.

### Pitfalls

- **RLS is not fastest at $\kappa=1$.** On the white-input row RLS needs 109 samples against
  LMS's 512, a ratio of only 4.7; at $\kappa=74.7$ that ratio is 13.8. "RLS is faster than LMS"
  is a statement about **ill-conditioning**, not about the quality of the algorithm.
- **The $M\kappa$ rule is wrong at both ends.** It underestimates small $\kappa$ and overestimates
  large $\kappa$. The real expression carries an exponential tail independent of $\kappa$ (fit
  intercept 606.6), and that tail is exactly what $\mu$ sets.
- **The usable range of $\mu$ is relative to $2/\lambda_{\max}$.** The same $\mu$ buys dynamic
  range differing by a factor of 21 across $\kappa$, and that describes the real risk far better
  than saying "$2/\lambda_{\max}$ got smaller".

---

## 練習 2：RLS 的數值對稱性誤差與 Joseph 形式

> **本題指定的診斷量恆為零。** 練習要求印出
> `asym = np.trace(np.abs(P - P.T)) / np.trace(np.abs(P))`。但 `trace()` 取的是**對角線**，
> 而 $\mathbf{P}-\mathbf{P}^T$ 是反對稱矩陣，其對角線恆為 0。所以這個量**對任何 $\mathbf{P}$ 都是
> 0.000e+00**，對任何 $\lambda$ 、任何更新形式都一樣。它不是一個很小的數，是一個結構性的零。
> 可用的量是 Frobenius 版本 $\lVert\mathbf{P}-\mathbf{P}^T\rVert_F/\lVert\mathbf{P}\rVert_F$，
> 而那正是正文敘述裡已經寫的 $\lVert\mathbf{P}-\mathbf{P}^T\rVert/\lVert\mathbf{P}\rVert$。

### 量測結果 (i)：$\mathbf{P}$ 的非對稱性

| 步數 | 練習指定（trace） | Frobenius，標準更新 | Frobenius，Joseph 形式 |
|---|---|---|---|
| 1 | 0.000000e+00 | 2.221418e-17 | 0.000000e+00 |
| 50 | 0.000000e+00 | 1.970135e-16 | 0.000000e+00 |
| 100 | 0.000000e+00 | 1.222865e-16 | 0.000000e+00 |
| 500 | 0.000000e+00 | 3.355200e-17 | 0.000000e+00 |
| 1000 | 0.000000e+00 | 6.266193e-17 | 0.000000e+00 |
| 1996 | 0.000000e+00 | **4.422491e-17** | **0.000000e+00** |

**Joseph 形式從未離開 0.000000e+00。** 這不是「比較小」，這是**精確對稱**：$\mathbf{P}$ 起始精確對稱，
而被減去的兩項 $\mathbf{P}$ 與 $\mathbf{k}\mathbf{k}^T$ 都在浮點下**逐位元對稱**（`np.outer(k, k)`
的第 $(i,j)$ 與 $(j,i)$ 元素是同一個乘積），所以它們的差也逐位元對稱。

標準更新的 Frobenius 非對稱性從 2.221e-17（步 1）到 4.422e-17（步 1996），是 2.0 倍，而最後仍然只有
**0.2 個機器 epsilon**。在單精度下 $\epsilon=1.2\times10^{-7}$，同一個執行的相對非對稱性會是幾十個
epsilon——**那正是練習指定的統計量會派上用場的區間，而它會回報什麼都沒有**。

### 量測結果 (ii)：Joseph 形式

| $\lambda$ | 平均 $\lVert\mathbf{w}-\mathbf{w}^*\rVert$ 標準 | 平均 Joseph | 比值 | 收斂樣本（標準） | 收斂樣本（Joseph） | 非對稱（標準） | 非對稱（Joseph） |
|---|---|---|---|---|---|---|---|
| 0.990 | 1.593493e-03 | 1.104226e-02 | 6.9296 | 57 | 54 | 4.422e-17 | **0.000e+00** |
| 0.999 | 6.064073e-04 | 7.168823e-04 | 1.1822 | 76 | 54 | 8.320e-17 | **0.000e+00** |

**用「平均穩態權重誤差」比較才有意義**：權重一直在真值附近抖動，所以單一樣本的
$\lVert\mathbf{w}-\mathbf{w}^*\rVert$ 是抖動主導的，不是更新形式主導的。兩個 $\lambda$ 下比值分別是
6.9296 與 1.1822，都在估計量的抖動範圍內，而收斂樣本（57 vs 54、76 vs 54）幾乎一致。

> **一個必須附帶的警告。** $\lambda=0.99$ 時兩個形式的最終權重相差**權重誤差的 5.8 倍**。兩個更新在代數上
> 完全相同，所以這不是條件數造成的，而是 **LMS 在有色輸入上是混沌的**：$\mathbf{P}$ 裡一個 $10^{-16}$ 的
> 差異在 2000 步內被放大到 $O(1)$。這其實是選 RLS 更強的理由，而且它**在任何只畫誤差包絡的圖裡都是
> 看不見的**。穩健的比較指標是收斂樣本，而它們一致。

### 量測結果 (iii)：$\lambda\to 1$ 時 $\mathbf{P}$ 會溢出嗎

| $\lambda$ | 記憶 $1/(1-\lambda)$ | 全程 $\max\lvert P\rvert$ | 最終 $\max\lvert P\rvert$ | $\mathrm{cond}(\mathbf{P})$ | 最壞相消比 | 收斂樣本 |
|---|---|---|---|---|---|---|
| 0.99000 | 100 | 1.004e+00 | **1.501e-02** | 12.44 | 0.4575 | 57 |
| 0.99900 | 1000 | 9.953e-01 | 1.746e-03 | 15.88 | 0.4491 | 76 |
| 0.99990 | 10000 | 9.944e-01 | 8.337e-04 | 15.95 | 0.4483 | 76 |
| 0.99999 | 100000 | 9.943e-01 | 7.634e-04 | 15.93 | 0.4482 | 76 |
| 0.999999 | 1000000 | 9.943e-01 | **7.566e-04** | 15.93 | 0.4482 | 76 |

> **練習預測的溢出不會發生；$\mathbf{P}$ 反而縮小。** 全程最大元素從 1.004e+00 掉到 9.943e-01，
> 而最終值從 **1.501e-02 掉到 7.566e-04**，相差 20 倍。

原因是遞推式裡的 $\lambda^{-n}$ 因子被減去的那一項精確抵銷：

$$
\mathbf{P}_N=\mathbf{R}_N^{-1},\qquad
\mathbf{R}_N=\sum_{n=0}^{N}\lambda^{N-n}\mathbf{x}[n]\mathbf{x}^T[n]
$$

對固定長度的記錄，記憶越長 $\mathbf{R}_N$ **越大**，所以 $\mathbf{P}_N$ **越小**。$\mathbf{R}_N$ 的極限是
$\sigma_x^2/(1-\lambda)$，因此 $\mathbf{P}$ 的量級是 $(1-\lambda)/\sigma_x^2$——$\lambda\to1$ 時趨近零。

算術上這個失效模式被禁止了兩次：**雙精度能表示的、最大嚴格小於 1 的 $\lambda$ 是
$0.9999999999999999=1-2^{-53}$**，所以 $1-\lambda$ 最小只有 $1.11\times10^{-16}$；單精度對應的極限是
$0.99999994=1-2^{-24}$，即 $1-\lambda\ge 5.96\times10^{-8}$。因此 $(1-\lambda)/\sigma_x^2$ 的下界是
$5.96\times10^{-8}/1.8817=3.17\times10^{-8}$（雙精度那一端是 $5.90\times10^{-17}$）。兩端都遠離雙精度的
$1.8\times10^{308}$，也遠離 32 位的 $3.4\times10^{38}$ 與最小正規數 $1.2\times10^{-38}$。

**真正的定點危險是相反那個：下溢。** Q15 的 LSB 是 $3.052\times10^{-5}$，而漸近量級
$(1-\lambda)/\sigma_x^2$ 在 $\lambda > 0.999943$ 時跌破它。本掃描在 $\lambda\le0.999999$ 時
最終值仍在 7.566e-04 以上（還沒有下溢），但那是因為記錄只有 2000 點、遠比記憶短；在一段長得多的記錄上，
$\mathbf{P}$ 會一路降到 Q15 的 LSB 以下而濾波器停止更新。

**$\lambda$ 趨近 1 真正付出的代價是記憶，不是穩定性。** $\lambda=0.999999$ 的等效記憶是 1000000 個樣本，
對照 2000 點的記錄，等於什麼都沒忘記——估計量退化為整段記錄上的無權重最小二乘，完全無法跟蹤。
**這是模型限制，不是數值限制。**

### 為什麼 Joseph 形式保護的是「相消」

每一步標準更新都從 $\mathbf{P}$ 裡減去 $\lVert\mathbf{k}\mathbf{x}^T\mathbf{P}\rVert/\lVert\mathbf{P}\rVert$ 的
**0.45 倍**（量測值 0.4482–0.4575，幾乎與 $\lambda$ 無關），再除以 $\lambda<1$ 補回略多於一半。
也就是說每一步都在做一次接近完全相消的減法，最壞情況下每步要犧牲略多於一個十進位數的有效位元。
Joseph 形式減去的是 $\mathbf{k}\mathbf{k}^T/(\lambda+\mathbf{x}^T\mathbf{P}\mathbf{x})$，它本身逐位元對稱，
所以這個相消不會順帶把對稱性弄壞。

### 陷阱

- **一個恆為零的診斷量比沒有診斷量更危險。** 它讓人以為已經在監控 $\mathbf{P}$ 的對稱性。
  正確的量是 $\lVert\mathbf{P}-\mathbf{P}^T\rVert_F/\lVert\mathbf{P}\rVert_F$（或逐元素最大值的比）。
- **比較 Joseph 形式要看收斂樣本或平均誤差，不要看單一軌跡。** LMS 在有色輸入上是混沌的，
  代數上等價的兩種更新在 2000 步後會給出 $O(1)$ 不同的權重。
- **「$\lambda\to1$ 會溢出」這個直覺來自遞推式裡的 $\lambda^{-n}$，而那正是最容易被消掉的一項。**
  要評估 $\lambda$ 的數值風險，正確的量是 $\mathbf{P}$ 的**量級**（下溢方向）與**相消比**（有效位元方向）。

![練習 2：三個面板。(a) $\mathbf{P}$ 的 Frobenius 非對稱性對步數，標準更新在幾個 epsilon 上漂移、Joseph 形式恆為零，練習指定的 trace 版本也恆為零；(b) 兩種 $\mathbf{P}$ 更新的權重誤差軌跡，顯示 LMS 的混沌性；(c) $\max\lvert P\rvert$ 對 $\lambda$ 與步數，五條曲線隨 $\lambda$ 上升而下降，遠離 32 位上限。](assets/solutions/sol10_rls_stability.png)

*Exercise 2 — three panels. (a) Frobenius asymmetry of $\mathbf{P}$ against step: the standard update drifts by a few epsilons, the Joseph form never leaves zero, and the prescribed `trace()` version is identically zero. (b) Weight-error traces of the two $\mathbf{P}$ updates, showing the chaos of LMS. (c) $\max\lvert P\rvert$ against $\lambda$ and step: every curve falls as $\lambda$ rises, nowhere near the 32-bit ceiling.*

> **The diagnostic this exercise prescribes is identically zero.** The exercise asks for
> `asym = np.trace(np.abs(P - P.T)) / np.trace(np.abs(P))` to be printed. But `trace()` takes
> the **diagonal**, and $\mathbf{P}-\mathbf{P}^T$ is skew-symmetric, so its diagonal is always 0.
> This quantity is therefore **0.000e+00 for every $\mathbf{P}$**, for any $\lambda$ and for any
> update form. It is not a very small number, it is a structural zero. The usable quantity is the
> Frobenius version $\lVert\mathbf{P}-\mathbf{P}^T\rVert_F/\lVert\mathbf{P}\rVert_F$, which is
> exactly the $\lVert\mathbf{P}-\mathbf{P}^T\rVert/\lVert\mathbf{P}\rVert$ the article's text
> already writes down.

### Measured results (i): the asymmetry of $\mathbf{P}$

| Step | prescribed (`trace`) | Frobenius, standard update | Frobenius, Joseph form |
|---|---|---|---|
| 1 | 0.000000e+00 | 2.221418e-17 | 0.000000e+00 |
| 50 | 0.000000e+00 | 1.970135e-16 | 0.000000e+00 |
| 100 | 0.000000e+00 | 1.222865e-16 | 0.000000e+00 |
| 500 | 0.000000e+00 | 3.355200e-17 | 0.000000e+00 |
| 1000 | 0.000000e+00 | 6.266193e-17 | 0.000000e+00 |
| 1996 | 0.000000e+00 | **4.422491e-17** | **0.000000e+00** |

**The Joseph form never leaves 0.000000e+00.** That is not "smaller", that is **exactly
symmetric**: $\mathbf{P}$ starts exactly symmetric, and both subtracted terms — $\mathbf{P}$ and
$\mathbf{k}\mathbf{k}^T$ — are **bitwise** symmetric in floating point (the $(i,j)$ and $(j,i)$
elements of `np.outer(k, k)` are the same product), so their difference is bitwise symmetric too.

The standard update's Frobenius asymmetry runs from 2.221e-17 (step 1) to 4.422e-17 (step 1996),
a factor of 2.0, and even at the end it is only **0.2 machine epsilon**. In single precision
$\epsilon=1.2\times10^{-7}$, and the same run would show a relative asymmetry of tens of epsilons —
**which is precisely the range where the statistic this exercise prescribes would be useful, and
it reports nothing at all.**

### Measured results (ii): the Joseph form

| $\lambda$ | mean $\lVert\mathbf{w}-\mathbf{w}^*\rVert$, standard | mean Joseph | ratio | settling samples (standard) | settling samples (Joseph) | asymmetry (standard) | asymmetry (Joseph) |
|---|---|---|---|---|---|---|---|
| 0.990 | 1.593493e-03 | 1.104226e-02 | 6.9296 | 57 | 54 | 4.422e-17 | **0.000e+00** |
| 0.999 | 6.064073e-04 | 7.168823e-04 | 1.1822 | 76 | 54 | 8.320e-17 | **0.000e+00** |

**Comparing "mean steady-state weight error" is the only meaningful thing to do here**: the
weights jitter around the truth throughout, so a single sample's $\lVert\mathbf{w}-\mathbf{w}^*\rVert$
is dominated by that jitter rather than by the update form. The ratios for the two $\lambda$ are
6.9296 and 1.1822, both inside the estimator's jitter, while the settling counts (57 vs 54,
76 vs 54) are nearly identical.

> **One warning that has to come with it.** At $\lambda=0.99$ the two forms end **5.8 times the
> weight error** apart. The two updates are algebraically identical, so this is not a conditioning
> effect: it is that **LMS on coloured input is chaotic**, and a $10^{-16}$ difference inside
> $\mathbf{P}$ is amplified to $O(1)$ within 2000 steps. That is in fact an argument for choosing
> RLS, and it is **invisible in any figure that only plots an error envelope**. The robust
> comparative metric is the settling count, and those agree.

### Measured results (iii): does $\mathbf{P}$ overflow as $\lambda\to 1$

| $\lambda$ | memory $1/(1-\lambda)$ | overall $\max\lvert P\rvert$ | final $\max\lvert P\rvert$ | $\mathrm{cond}(\mathbf{P})$ | worst cancellation ratio | settling samples |
|---|---|---|---|---|---|---|
| 0.99000 | 100 | 1.004e+00 | **1.501e-02** | 12.44 | 0.4575 | 57 |
| 0.99900 | 1000 | 9.953e-01 | 1.746e-03 | 15.88 | 0.4491 | 76 |
| 0.99990 | 10000 | 9.944e-01 | 8.337e-04 | 15.95 | 0.4483 | 76 |
| 0.99999 | 100000 | 9.943e-01 | 7.634e-04 | 15.93 | 0.4482 | 76 |
| 0.999999 | 1000000 | 9.943e-01 | **7.566e-04** | 15.93 | 0.4482 | 76 |

> **The overflow the exercise predicts does not happen; $\mathbf{P}$ shrinks instead.** The
> largest element over the whole run falls from 1.004e+00 to 9.943e-01, and the final value falls
> from **1.501e-02 to 7.566e-04**, a factor of 20.
>
> The reason is that the $\lambda^{-n}$ factor in the recursion is cancelled exactly by the term
> being subtracted:
>
> $$
> \mathbf{P}_N=\mathbf{R}_N^{-1},\qquad
> \mathbf{R}_N=\sum_{n=0}^{N}\lambda^{N-n}\mathbf{x}[n]\mathbf{x}^T[n]
> $$
>
> For a fixed-length record, a longer memory makes $\mathbf{R}_N$ **larger**, so $\mathbf{P}_N$ is
> **smaller**. The limit of $\mathbf{R}_N$ is $\sigma_x^2/(1-\lambda)$, so the scale of
> $\mathbf{P}$ is $(1-\lambda)/\sigma_x^2$ — which tends to zero as $\lambda\to1$.

Arithmetically this failure mode is excluded twice over: the largest double-precision $\lambda$
strictly below 1 is $0.9999999999999999=1-2^{-53}$, so $1-\lambda$ bottoms out at
$1.11\times10^{-16}$; the single-precision equivalent is $0.99999994=1-2^{-24}$, i.e.
$1-\lambda\ge 5.96\times10^{-8}$. So the lower bound on $(1-\lambda)/\sigma_x^2$ is
$5.96\times10^{-8}/1.8817=3.17\times10^{-8}$ (and $5.90\times10^{-17}$ at the double-precision
end). Both ends are far from double precision's $1.8\times10^{308}$, and far from the 32-bit
$3.4\times10^{38}$ and smallest normal $1.2\times10^{-38}$.

**The real fixed-point danger is the opposite one: underflow.** The Q15 LSB is
$3.052\times10^{-5}$, and the asymptotic scale $(1-\lambda)/\sigma_x^2$ drops below it once
$\lambda > 0.999943$. In this sweep the final value stays above 7.566e-04 up to $\lambda\le0.999999$
(it has not underflowed yet), but only because the record is 2000 points long and therefore far
shorter than the memory; on a much longer record $\mathbf{P}$ would keep falling below the Q15 LSB
and the filter would stop updating.

**What $\lambda\to 1$ really costs is memory, not stability.** An equivalent memory of 1000000
samples at $\lambda=0.999999`, against a 2000-point record, amounts to forgetting nothing at all —
the estimator degenerates into an unweighted least-squares fit over the whole record and cannot
track anything. **That is a limitation of the model, not of the arithmetic.**

### Why the Joseph form protects cancellation

At every step the standard update subtracts **0.45 times**
$\lVert\mathbf{k}\mathbf{x}^T\mathbf{P}\rVert/\lVert\mathbf{P}\rVert$ from $\mathbf{P}$ (measured
0.4482–0.4575, almost independent of $\lambda$) and then divides by $\lambda<1$ to put back
slightly more than half. In other words every step performs a subtraction close to a complete
cancellation, which in the worst case costs slightly more than one decimal digit of significant
bits per step. The Joseph form subtracts $\mathbf{k}\mathbf{k}^T/(\lambda+\mathbf{x}^T\mathbf{P}
\mathbf{x})$, which is itself bitwise symmetric, so this cancellation does not also spoil the
symmetry.

### Pitfalls

- **A diagnostic that is identically zero is more dangerous than no diagnostic at all.** It gives
  the impression that the symmetry of $\mathbf{P}$ is being monitored. The correct quantity is
  $\lVert\mathbf{P}-\mathbf{P}^T\rVert_F/\lVert\mathbf{P}\rVert_F$ (or the ratio of the largest
  elementwise difference).
- **To compare the Joseph form, look at settling samples or mean error — not at a single
  trajectory.** LMS on coloured input is chaotic, and two algebraically equivalent updates give
  $O(1)$-different weights after 2000 steps.
- **The intuition that "$\lambda\to1$ overflows" comes from the $\lambda^{-n}$ in the recursion,
  and that is exactly the term most easily cancelled away.** To assess the numerical risk of
  $\lambda$ the right quantities are the **scale** of $\mathbf{P}$ (underflow) and the
  **cancellation ratio** (significant bits).

---

## 練習 3：失調量對 $\mu$ 的線性關係，以及它與地板的無關性

### 做法

**第一個必須先解決的問題是量測本身。** 時間常數 100 樣本的 EWMA 在 400 個樣本上取中位數，只有約
$400/100=4$ 個有效自由度，它自己的相對不確定度約 $1/\sqrt{2\times4}=35\%$——**和要量的失調量同一量級**。
所以下面每個點都平均 **40 條獨立記錄的量測噪聲**（輸入與真實系統完全不變），記錄長度也從正文的
2000 增加到 8000，讓最慢的 $\mu=0.002$（收斂 4114 樣本）之後仍留有乾淨的 3886 樣本尾部。

### 量測結果：單筆記錄看不到這個效應

| $\mu$ | 單筆記錄 $\mathcal{M}$ | 理論 $\mathcal{M}$ | 40 條集合的 1 s.d. |
|---|---|---|---|
| 0.002 | +0.0021 | 0.00964 | 0.0453 |
| 0.005 | +0.0482 | 0.02432 | 0.0447 |
| 0.010 | +0.0525 | 0.04937 | 0.0398 |
| 0.020 | +0.1651 | 0.10180 | 0.0580 |
| 0.030 | +0.2521 | 0.15760 | 0.0486 |
| 0.050 | +1.3100 | 0.28067 | 1.0507 |

最後一欄是 40 條集合平均**實際上**的散布。把它與理論那一欄比較：在 $\mu=0.002$ 時單筆記錄的讀值
（0.0021）比理論（0.00964）還小，而同一個量的集合標準差是 0.0453。**單筆記錄在整個可用區間裡
都無法解析這個效應。** 正文那種只靠單筆記錄報出來的 dB 曲線裡，有多少是演算法、有多少是估計量，
這個表回答了問題。

### 量測結果：$\sigma_v = 0.01$（地板 $10^{-4}$，−40.0 dB）

| $\mu$ | 實測 $\mathcal{M}$ | 40 條的 s.d. | 理論 $\mathcal{M}$ | 比值 | 實測 dB |
|---|---|---|---|---|---|
| 0.002 | 0.01319 | 0.05391 | 0.00964 | 1.37 | 0.057 |
| 0.005 | 0.02824 | 0.04459 | 0.02432 | 1.16 | 0.121 |
| 0.010 | 0.05819 | 0.03970 | 0.04937 | 1.18 | 0.246 |
| 0.020 | 0.12238 | 0.04554 | 0.10180 | 1.20 | 0.501 |
| 0.030 | 0.22756 | 0.05451 | 0.15760 | 1.44 | 0.890 |
| 0.050 | 2.03769 | 1.23100 | 0.28067 | 7.26 | 4.825 |

### 量測結果：$\sigma_v = 0.1$（地板 $10^{-2}$，−20.0 dB）

| $\mu$ | 實測 $\mathcal{M}$ | 40 條的 s.d. | 理論 $\mathcal{M}$ | 比值 | 實測 dB |
|---|---|---|---|---|---|
| 0.002 | 0.00387 | 0.03786 | 0.00964 | 0.40 | 0.017 |
| 0.005 | 0.02443 | 0.05340 | 0.02432 | 1.00 | 0.105 |
| 0.010 | 0.05146 | 0.05175 | 0.04937 | 1.04 | 0.218 |
| 0.020 | 0.12547 | 0.05736 | 0.10180 | 1.23 | 0.513 |
| 0.030 | 0.22238 | 0.06385 | 0.15760 | 1.41 | 0.872 |
| 0.050 | 2.28624 | 1.07470 | 0.28067 | 8.15 | 5.167 |

### 量測結果：兩條 dB 曲線的偏移

| $\mu$ | $\sigma_v$=0.01 | $\sigma_v$=0.1 | 偏移 | 預測 |
|---|---|---|---|---|
| 0.002 | +0.057 dB | +0.017 dB | **−0.040 dB** | 0.000 |
| 0.005 | +0.121 dB | +0.105 dB | −0.016 dB | 0.000 |
| 0.010 | +0.246 dB | +0.218 dB | −0.028 dB | 0.000 |
| 0.020 | +0.501 dB | +0.513 dB | +0.012 dB | 0.000 |
| 0.030 | +0.890 dB | +0.872 dB | −0.018 dB | 0.000 |
| 0.050 | +4.825 dB | +5.167 dB | +0.342 dB | 0.000 |

**實測偏移落在 −0.040 到 +0.342 dB 之間，也就是零。** 絕對誤差功率差了兩個數量級，而「高出地板的 dB」
曲線幾乎疊在一起。

> **練習的預測在兩個層次上都不成立。** 第一，$20\log_{10}(100)=40$，不是 20。第二，也是更根本的：
> 既然它自己給出的理由是「因為失調量是相對量」，那麼正確的預測就是 **0 dB 偏移**——一個無尺度的量不會
> 因為地板變了兩個數量級而改變。練習的結論（失調量與地板無關、只與 $\mu$ 有關）**是對的**，
> 但它被一個與自己理由矛盾的數字包裝了。

### 為什麼失調量與 $\mu$ 成線性

在 $\mathbf{R}$ 的特徵向量座標下，LMS 的第 $i$ 個方向的權重抖動功率是
$\mu^2\sigma^2/(2-\mu\lambda_i)$，把 $M$ 個方向加起來

$$
\mathcal{M}\approx\frac{\mu}{2}\sum_{i=1}^{M}\frac{\sigma^2}{2-\mu\lambda_i}
\ \approx\ \frac{\mu}{2}\,\frac{M\sigma^2}{2-\mu\lambda_{\max}}
\ =\ \frac{\mu\,\mathrm{tr}(\mathbf{R})}{2-\mu\lambda_{\max}}
$$

**係數裡只出現 $\mathrm{tr}(\mathbf{R})=M\sigma_x^2$ 與 $\mu$，沒有 $\sigma_v^2$**——因為失調量是
「超出噪聲地板的**比例**」，而噪聲地板同時出現在分子與分母：

$$
\frac{\sigma_v^2+\text{抖動}}{\sigma_v^2}=1+\frac{\text{抖動}}{\sigma_v^2}
$$

$\sigma_v$ 從分母與分子的 $\sigma_v^2$ 裡同時消失。**「與地板無關」不是一個經驗發現，而是一個單位
敘述**，這正是練習想證明的東西，只是它用了一個錯的數字去表述。

可用區間內（$\mu\in[0.005,\,0.030]$，排除 $\mu=0.002$ 因為它的實測值小於自己的集合散布）的最小平方式
擬合給出

$$
\mathcal{M}=7.950\,\mu-0.0233
$$

斜率 7.950 對照領先階小 $\mu$ 極限 $\mu\,\mathrm{tr}(\mathbf{R})/2 = 4.792$。實測／理論比值從
0.40 升到 8.15，中間穿過 1——這正是 $\mu$ 的**領先階展開**應有的行為：領先階項是 $\mu\to0$ 的極限，
而 $\mu$ 變大時高階項不可忽略。

### 陷阱

- **單筆記錄的「穩態地板」在 $\mu\le0.03$ 時量不出失調量。** 上面的集合標準差是 0.04–0.06，而要量的
  效應本身是 0.00387–0.22756。**任何用單筆記錄報告的失調量數字都應該附上它的不確定度**，否則讀者無從判斷
  那是演算法還是估計量。
- **$\mu=0.05$ 的比值 7.26–8.15 不是誤差。** 那已經在可用區間之外（+4.825 dB 高出地板），此時領先階
  展開不適用。把 $\mu=0.05$ 放進線性擬合會把斜率從 7.95 拉到 **43.227**。
- **偏移為零這件事有實際後果。** 兩個噪聲地板相差 100 倍卻給出同一個失調量，意味著把規格從
  $\sigma_v=0.01$ 換到 $\sigma_v=0.1$ **不需要重新調 $\mu$**；真正會變的是量測雜訊地板
  （−40 dB 對 −20 dB），而那要用絕對值報告，不能用相對值。

![練習 3：三個面板。(a) 兩個相差 100 倍的噪聲地板下，「高出地板的 dB」對 $\mu$ 的曲線幾乎疊在一起，疊上 $\mu\,\mathrm{tr}(R)/(2-\mu\lambda_{\max})$ 理論；(b) 單筆記錄的讀數與 40 條集合平均的對比；(c) 兩條 dB 曲線的配對散點，落在 0 dB 偏移線上而不是練習預測的 20 dB 線上。](assets/solutions/sol10_misadjustment.png)

*Exercise 3 — three panels. (a) The dB-above-floor curve against $\mu$ at two noise floors 100 dB apart, essentially on top of each other, with the $\mu\mathrm{tr}(R)/(2-\mu\lambda_{\max})$ theory. (b) One record against the 40-record ensemble average. (c) Paired scatter of the two dB curves, lying on the 0 dB line rather than the 20 dB line the exercise predicts.*

### Method

**The first problem to solve is the measurement itself.** Taking the median of an EWMA with a
100-sample time constant over 400 samples leaves only about $400/100=4$ effective degrees of
freedom, so its own relative uncertainty is about $1/\sqrt{2\times4}=35\%$ — **the same order as
the misadjustment being measured**. So every point below averages the measurement noise of
**40 independent records** (with the input and the true system completely unchanged), and the
record length is raised from the article's 2000 to 8000 so that even the slowest $\mu=0.002$
(4114 samples to converge) still leaves a clean tail of 3886 samples.

### Measured results: a single record cannot see this effect

| $\mu$ | single record $\mathcal{M}$ | theory $\mathcal{M}$ | 1 s.d. of the 40-record ensemble |
|---|---|---|---|
| 0.002 | +0.0021 | 0.00964 | 0.0453 |
| 0.005 | +0.0482 | 0.02432 | 0.0447 |
| 0.010 | +0.0525 | 0.04937 | 0.0398 |
| 0.020 | +0.1651 | 0.10180 | 0.0580 |
| 0.030 | +0.2521 | 0.15760 | 0.0486 |
| 0.050 | +1.3100 | 0.28067 | 1.0507 |

The last column is the spread that 40 records actually show **in practice**. Compare it with the
theory column: at $\mu=0.002$ the single-record reading (0.0021) is smaller than the theory
(0.00964), while the ensemble standard deviation of the same quantity is 0.0453. **A single
record cannot resolve this effect anywhere in the usable range.** That table answers the question
of how much of the dB curve the article reports from a single record is the algorithm and how
much is the estimator.

### Measured results: $\sigma_v = 0.01$ (floor $10^{-4}$, −40.0 dB)

| $\mu$ | measured $\mathcal{M}$ | s.d. over 40 | theory $\mathcal{M}$ | ratio | measured dB |
|---|---|---|---|---|---|
| 0.002 | 0.01319 | 0.05391 | 0.00964 | 1.37 | 0.057 |
| 0.005 | 0.02824 | 0.04459 | 0.02432 | 1.16 | 0.121 |
| 0.010 | 0.05819 | 0.03970 | 0.04937 | 1.18 | 0.246 |
| 0.020 | 0.12238 | 0.04554 | 0.10180 | 1.20 | 0.501 |
| 0.030 | 0.22756 | 0.05451 | 0.15760 | 1.44 | 0.890 |
| 0.050 | 2.03769 | 1.23100 | 0.28067 | 7.26 | 4.825 |

### Measured results: $\sigma_v = 0.1$ (floor $10^{-2}$, −20.0 dB)

| $\mu$ | measured $\mathcal{M}$ | s.d. over 40 | theory $\mathcal{M}$ | ratio | measured dB |
|---|---|---|---|---|---|
| 0.002 | 0.00387 | 0.03786 | 0.00964 | 0.40 | 0.017 |
| 0.005 | 0.02443 | 0.05340 | 0.02432 | 1.00 | 0.105 |
| 0.010 | 0.05146 | 0.05175 | 0.04937 | 1.04 | 0.218 |
| 0.020 | 0.12547 | 0.05736 | 0.10180 | 1.23 | 0.513 |
| 0.030 | 0.22238 | 0.06385 | 0.15760 | 1.41 | 0.872 |
| 0.050 | 2.28624 | 1.07470 | 0.28067 | 8.15 | 5.167 |

### Measured results: the offset between the two dB curves

| $\mu$ | $\sigma_v$=0.01 | $\sigma_v$=0.1 | offset | predicted |
|---|---|---|---|---|
| 0.002 | +0.057 dB | +0.017 dB | **−0.040 dB** | 0.000 |
| 0.005 | +0.121 dB | +0.105 dB | −0.016 dB | 0.000 |
| 0.010 | +0.246 dB | +0.218 dB | −0.028 dB | 0.000 |
| 0.020 | +0.501 dB | +0.513 dB | +0.012 dB | 0.000 |
| 0.030 | +0.890 dB | +0.872 dB | −0.018 dB | 0.000 |
| 0.050 | +4.825 dB | +5.167 dB | +0.342 dB | 0.000 |

**The measured offset falls between −0.040 and +0.342 dB, that is, at zero.** The absolute error
power differs by two orders of magnitude, and the "dB above the floor" curves very nearly lie on
top of each other.

> **The exercise's prediction fails on two levels.** First, $20\log_{10}(100)=40$, not 20. Second,
> and more fundamentally: since its own stated reason is "because the misadjustment is a relative
> quantity", the correct prediction is a **0 dB offset** — a dimensionless quantity cannot change
> because the floor moved by two orders of magnitude. The exercise's *conclusion* (the
> misadjustment is independent of the floor and depends only on $\mu$) is **right**, but it was
> wrapped in a number that contradicts its own reasoning.

### Why the misadjustment is linear in $\mu$

In the eigenvector coordinates of $\mathbf{R}$, the LMS weight jitter power in direction $i$ is
$\mu^2\sigma^2/(2-\mu\lambda_i)$, and summing over the $M$ directions gives

$$
\mathcal{M}\approx\frac{\mu}{2}\sum_{i=1}^{M}\frac{\sigma^2}{2-\mu\lambda_i}
\ \approx\ \frac{\mu}{2}\,\frac{M\sigma^2}{2-\mu\lambda_{\max}}
\ =\ \frac{\mu\,\mathrm{tr}(\mathbf{R})}{2-\mu\lambda_{\max}}
$$

**Only $\mathrm{tr}(\mathbf{R})=M\sigma_x^2$ and $\mu$ appear in the coefficient; there is no
$\sigma_v^2$** — because the misadjustment is the *fraction* by which you exceed the noise floor,
and the noise floor appears in both numerator and denominator:

$$
\frac{\sigma_v^2+\text{jitter}}{\sigma_v^2}=1+\frac{\text{jitter}}{\sigma_v^2}
$$

$\sigma_v$ cancels out of the $\sigma_v^2$ in both the numerator and the denominator. **"Independent
of the floor" is not an empirical finding but a dimensional statement**, which is exactly what the
exercise set out to prove; it just expressed it with the wrong number.

Over the usable range ($\mu\in[0.005,\,0.030]$, excluding $\mu=0.002$ because its measured value
is smaller than its own ensemble spread) the least-squares fit gives

$$
\mathcal{M}=7.950\,\mu-0.0233
$$

The slope 7.950 compares with the leading-order small-$\mu$ limit
$\mu\,\mathrm{tr}(\mathbf{R})/2 = 4.792$. The measured/theory ratio rises from 0.40 to 8.15 and
passes through 1 in between, which is exactly what the **leading-order expansion** in $\mu$ should
do: the leading term is the $\mu\to0$ limit, and at larger $\mu$ the higher-order terms stop being
negligible.

### Pitfalls

- **A single record's "steady-state floor" cannot measure the misadjustment for $\mu\le0.03$.** The
  ensemble standard deviations above are 0.04–0.06, while the effect being measured is
  0.00387–0.22756. **Any misadjustment number reported from a single record should carry its
  uncertainty**, or a reader cannot tell the algorithm from the estimator.
- **The 7.26–8.15 ratio at $\mu=0.05$ is not an error.** It is already outside the usable range
  (+4.825 dB above the floor), where the leading-order expansion does not apply. Putting
  $\mu=0.05$ into the linear fit drags the slope from 7.95 to **43.227**.
- **The zero offset has a practical consequence.** Two noise floors 100 times apart give the same
  misadjustment, which means moving a spec from $\sigma_v=0.01$ to $\sigma_v=0.1$ requires **no
  re-tuning of $\mu$**. What does change is the measurement noise floor (−40 dB against −20 dB),
  and that has to be reported as an absolute value rather than a relative one.

---

## 小結

| 量 | 關係 | 實測 |
|---|---|---|
| LMS 收斂樣本 vs $\kappa$ | $5.9\kappa+606.6$ | 512 → **967**（$\kappa$ 1.11 → 74.72） |
| RLS 收斂樣本 vs $\kappa$ | 與 $\kappa$ 無關 | 109 → **70** |
| NLMS 收斂樣本 vs $\kappa$ | 居中 | 32 → **156** |
| LMS/RLS 速度比 | 隨 $\kappa$ 增長 | 4.7 → **13.8** |
| $2/\lambda_{\max}$ vs $\kappa$ | 下降 | 1.9285 → **0.0899** |
| 同一 $\mu$ 的預算用量 | 21 倍 | 0.5 % → **11.1 %** |
| 練習指定的非對稱量 | `trace` 對反對稱矩陣 | **恆為 0**（1996 步全部） |
| Frobenius 非對稱性（標準 / Joseph） | — | 4.422e-17 / **0.000e+00** |
| Joseph 形式的對稱性 | 逐位元對稱 | **精確為 0** |
| $\lambda\to1$ 時 $\mathbf{P}$ | **縮小，不溢出** | 1.501e-02 → **7.566e-04**（20 倍） |
| 32 位溢出的預測 | — | **不發生**（Q15 下溢在 $\lambda>0.999943$） |
| 每步相消比 | $\lVert\mathbf{k}\mathbf{x}^T\mathbf{P}\rVert/\lVert\mathbf{P}\rVert$ | **0.4482–0.4575** |
| 單筆記錄量出的失調量 | 解析度不足 | 讀值與理論之差 **小於**集合 s.d.（0.040–0.058） |
| 40 條集合的失調量比值 | $\mu\in[0.005,0.03]$ | 1.00–1.44（$\mu=0.05$ 為 7.26–8.15） |
| 噪聲地板 100 倍變化的 dB 偏移 | 相對量，應為 **0 dB** | **−0.040 … +0.342 dB** |

## Takeaways

| Quantity | Relation | Measured |
|---|---|---|
| LMS convergence samples vs $\kappa$ | $5.9\kappa+606.6$ | 512 → **967** ($\kappa$ 1.11 → 74.72) |
| RLS convergence samples vs $\kappa$ | independent of $\kappa$ | 109 → **70** |
| NLMS convergence samples vs $\kappa$ | in between | 32 → **156** |
| LMS/RLS speed ratio | grows with $\kappa$ | 4.7 → **13.8** |
| $2/\lambda_{\max}$ vs $\kappa$ | falls | 1.9285 → **0.0899** |
| Budget used at the same $\mu$ | 21× | 0.5 % → **11.1 %** |
| The asymmetry measure named in the exercise | `trace` against an antisymmetric matrix | **always 0** (all 1996 steps) |
| Frobenius asymmetry (standard / Joseph) | — | 4.422e-17 / **0.000e+00** |
| Symmetry of the Joseph form | bit-for-bit symmetric | **exactly 0** |
| $\mathbf{P}$ as $\lambda\to1$ | **shrinks, does not overflow** | 1.501e-02 → **7.566e-04** (20×) |
| Prediction of 32-bit overflow | — | **does not happen** (Q15 underflows at $\lambda>0.999943$) |
| Cancellation ratio per step | $\lVert\mathbf{k}\mathbf{x}^T\mathbf{P}\rVert/\lVert\mathbf{P}\rVert$ | **0.4482–0.4575** |
| Misdjustment measured from a single record | insufficient resolution | reading differs from theory by **less** than the ensemble s.d. (0.040–0.058) |
| Misdjustment ratio over 40 records | $\mu\in[0.005,0.03]$ | 1.00–1.44 ($\mu=0.05$ gives 7.26–8.15) |
| dB shift from a 100× change in the noise floor | relative quantity, should be **0 dB** | **−0.040 … +0.342 dB** |

## Four problems to report

1. **The diagnostic quantity specified in Exercise 2 is identically zero.**
   `trace(abs(P - P.T)) / trace(abs(P))` takes the diagonal of the antisymmetric matrix
   $abs(\mathbf{P}-\mathbf{P}^T)$, and the diagonal of an antisymmetric matrix is identically 0. Measured,
   it reads 0.000000e+00 across 1996 steps, two update forms, and two values of $\lambda$. The Frobenius
   version works, and the article's prose already gets this right.
2. **Exercise 2's "$\mathbf{P}$ overflows 64 bits" does not happen.** $\mathbf{P}=\mathbf{R}_N^{-1}$ while
   $\mathbf{R}_N=\sum\lambda^{N-n}\mathbf{x}\mathbf{x}^T$, so at fixed length a longer memory means a larger
   $\mathbf{R}_N$ and a smaller $\mathbf{P}$: measured, the final $\max\lvert P\rvert$ falls from 1.501e-02 to
   7.566e-04. The largest double strictly below 1 is 0.9999999999999999 ($1-\lambda\ge1.11\times10^{-16}$)
   and single precision gives 0.99999994 ($1-\lambda\ge5.96\times10^{-8}$), so both ends stay far from 1.8e+308
   and 3.4e+38. The real fixed-point danger is **underflow**: the Q15 LSB is 3.052e-05, and
   $(1-\lambda)/\sigma_x^2$ falls below it when $\lambda>0.999943$.
3. **Exercise 3's offset number has two errors.** $20\log_{10}(100)=40$, not 20; and since the stated reason is
   "because misdjustment is a relative quantity", the correct prediction is **0 dB**. Measured −0.040 to
   +0.342 dB. The exercise's **conclusion** (independent of the floor, dependent only on $\mu$) holds.
4. **Exercise 1's prediction holds, but the $M\kappa$ rule is inaccurate at both ends.** Measured, the fit is
   $5.9\kappa+606.6$, where 606.6 is an exponential tail independent of $\kappa$ and determined by $\mu$;
   $M\kappa$ gives 5.6 at $\kappa=1.11$ and 373.6 at $\kappa=74.7$, against measured values of 512 and 967.

## Next

- Back to [article 10](../curriculum/02_advanced/10-adaptive-filtering.md)
- Continue to [article 11 solutions](11_solutions.md)
