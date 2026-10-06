---
title: "Z 轉換與數位系統分析（系列第七篇）"
author: "Signal Processing Team"
date: "2026-05-16"
layout: article
tags:
  - signal-processing
  - z-transform
  - system-analysis
  - stability
  - state-space
  - python
---

> **← [上一篇：實務案例與可再現性](06-end-to-end.md) | [系列目錄](../README.md) | [下一篇：統計訊號處理與 PSD →](08-statistical-psd.md)**

# Abstract 摘要

本篇引入 Z 轉換（Z-transform），為數位訊號處理建立系統性的數學框架，並**解釋第三篇那些 Butterworth 係數究竟從哪裡來**。從 Z 轉換的定義出發，說明收斂域（ROC）的幾何意義，建立極點-零點圖與系統穩定性的關係，並展示如何從差分方程式導出傳遞函數 $H(z)$。本文的核心教學內容有三項都以數值驗證而非斷言呈現：**反 Z 轉換以兩條互相獨立的路徑計算**——$z^{-1}$ 的冪級數長除法與部分分式的留數法——兩者與 `lfilter` 的差異分別為 $8.3\times10^{-17}$ 與 $1.4\times10^{-16}$；**極點就是狀態空間矩陣的特徵值**，直接形式 II 的 $2\times2$ 矩陣之特徵值與 $H(z)$ 的極點差為 $0.0$；以及 **`butter()` 的係數是類比原型、頻率預畸變與雙線性轉換三者的產物**，手算所得的極點與 `scipy` 相差 $1.66\times10^{-13}$、分子係數相差 $1.36\times10^{-20}$、分母係數相差 $1.78\times10^{-15}$，這也解釋了為何這些係數沒有簡單的閉式表達式。本文同時修正了先前版本的一個事實錯誤：所謂「不穩定系統」的舊係數 $[1, -1.5, 0.7]$ 的極點其實是 $0.75\pm j0.3708$、模長 0.8367 < 1，是**穩定**的；新的係數 $[1, -2.2, 1.32]$ 給出極點 $1.1\pm j0.3317$、模長 **1.1489 > 1**，其脈衝響應在 50 個樣本內增長 1402 倍，並以半對數軸與解析包絡 $2|r||p|^n$ 一併呈現。相位圖一律使用 `np.unwrap`，並以 4 階 Butterworth 在 19.78 Hz 處 357.4° 的假性跳變作為反例。

This article introduces the Z-transform as the systematic framework for digital signal processing, and **explains where Article 03's Butterworth coefficients actually come from**. Starting from the definition, it covers the geometry of the region of convergence (ROC), the relationship between pole-zero plots and stability, and how a difference equation becomes a transfer function $H(z)$. Three items of core content are presented as numerical verifications rather than assertions: **the inverse Z-transform is computed by two independent routes** — power-series long division in $z^{-1}$ and the residues of the partial-fraction expansion — which agree with `lfilter` to $8.3\times10^{-17}$ and $1.4\times10^{-16}$ respectively; **the poles are exactly the eigenvalues of the state-space matrix**, the eigenvalues of the direct-form-II $2\times2$ matrix differing from the poles of $H(z)$ by $0.0$; and **`butter()`'s coefficients are the product of an analogue prototype, a frequency pre-warp and the bilinear transform**, with hand-derived poles matching `scipy` to $1.66\times10^{-13}$, numerator coefficients to $1.36\times10^{-20}$ and denominator coefficients to $1.78\times10^{-15}$ — which is also why those coefficients have no simple closed form. This article also corrects a factual error in the previous version: the old "unstable" coefficients $[1, -1.5, 0.7]$ have poles at $0.75 \pm j0.3708$ with modulus 0.8367 < 1, i.e. they are **stable**. The new coefficients $[1, -2.2, 1.32]$ give poles at $1.1 \pm j0.3317$ with modulus **1.1489 > 1**; the impulse response grows 1402x within 50 samples, shown on a logarithmic axis together with the analytic envelope $2|r||p|^n$. The phase plots all use `np.unwrap`, with the spurious 357.4-degree jump of the 4th-order Butterworth at 19.78 Hz as the counter-example.

---

# Introduction 引言

在前六篇文章中，我們已經學會了如何使用 FFT 分析頻譜（第二篇）、如何設計 Butterworth IIR 濾波器（第三篇）、如何進行時頻分析（第四、五篇），以及如何組織一個端到端管線（第六篇）。然而，有一個關鍵問題尚未回答：**為什麼 Butterworth 濾波器的係數長成那個樣子？我們如何從系統性的角度設計一個滿足特定頻率響應的濾波器？**

答案就在 Z 轉換。Z 轉換是離散時間系統的「拉普拉斯變換」——它將時域的差分方程式轉換為 $z$ 域的代數方程式，使系統分析與設計變得直觀且可計算。極點的位置決定了系統的頻率選擇性，零點的位置決定了抑制頻率，收斂域決定了系統的因果性與穩定性。掌握 Z 轉換，就掌握了數位濾波器設計的核心。

本文與先前版本最大的不同，是它**不再把穩定性當成一條可以背下來的規則**。先前版本的「不穩定系統」範例用了係數 $[1, -1.5, 0.7]$，而該系統的極點其實是 $0.75 \pm j0.3708$、模長 0.8367 —— 小於 1，因此它是**穩定**的。於是同一篇論文裡出現了三處互相矛盾的敘述：程式註解說「One pole outside unit circle」，程式自己印出 `Stable: True`，而圖表標題寫著「Impulse Response — Unstable System」，圖上畫的卻是一條衰減到 $1.4\times10^{-4}$ 的曲線。這種錯誤的危險在於：它讓讀者以為「穩定性是主觀判定」，而實際上穩定性是極點模長的一個精確算術條件。本文因此把印出 $|p|$ 並交叉驗證 Jury 判據寫成腳本的一部分。

In the preceding six articles we learned to analyse spectra with the FFT (Article 02), design Butterworth IIR filters (Article 03), perform time-frequency analysis (Articles 04 and 05), and organise an end-to-end pipeline (Article 06). One key question remains unanswered: **why do Butterworth filter coefficients look the way they do? How can a filter meeting a given frequency response be designed systematically?**

The answer lies in the Z-transform, the discrete-time counterpart of the Laplace transform: it turns time-domain difference equations into algebraic equations in the z-domain, making system analysis and design intuitive and computable. Pole locations determine frequency selectivity, zero locations determine attenuation frequencies, and the region of convergence determines causality and stability. Mastering the Z-transform means mastering the core of digital filter design.

The largest difference between this version and the previous one is that **stability is no longer treated as a rule to be memorised**. The previous version's "unstable" example used the coefficients $[1, -1.5, 0.7]$, whose poles are in fact $0.75 \pm j0.3708$ with modulus 0.8367 — less than 1, so the system is **stable**. The result was three mutually contradictory statements in one article: a code comment saying "One pole outside unit circle", the script's own output saying `Stable: True`, and a figure titled "Impulse Response — Unstable System" showing a response decaying to $1.4\times10^{-4}$. That class of error is dangerous because it suggests stability is a matter of opinion, when in fact it is an exact arithmetic condition on the pole moduli. This article therefore makes printing $|p|$ and cross-checking it against the Jury criterion part of the script itself.

---

# Theory Background 理論背景

## Z 轉換的定義 Definition of the Z-Transform

對於離散序列 $x[n]$，其（雙邊）Z 轉換定義為：

$$
X(z) = \sum_{n=-\infty}^{\infty} x[n]\, z^{-n}, \qquad z = r e^{j\omega}
$$

當 $r = 1$（即 $z = e^{j\omega}$）時，Z 轉換退化為離散時間傅立葉變換（DTFT）：

$$
X\left(e^{j\omega}\right) = \sum_{n=-\infty}^{\infty} x[n]\, e^{-j\omega n}
$$

因此，**DTFT 就是 Z 轉換在單位圓上的取值**——這一句話的實意義在下一節就會顯現。

For a discrete sequence $x[n]$ the (bilateral) Z-transform is

$$
X(z) = \sum_{n=-\infty}^{\infty} x[n]\, z^{-n}, \qquad z = r e^{j\omega}
$$

and when $r = 1$, i.e. $z = e^{j\omega}$, it reduces to the DTFT:

$$
X\left(e^{j\omega}\right) = \sum_{n=-\infty}^{\infty} x[n]\, e^{-j\omega n}
$$

**The DTFT is therefore the Z-transform evaluated on the unit circle** — a sentence whose practical consequence appears immediately below.

## 收斂域 Region of Convergence (ROC)

Z 轉換並非對所有 $z$ 值都收斂。使級數收斂的 $z$ 值集合稱為收斂域（ROC）。ROC 的形狀取決於序列的性質：

- **右側序列**（$n \geq 0$）：ROC 為 $|z| > r_{\max}$（圓外區域）
- **左側序列**（$n \leq 0$）：ROC 為 $|z| < r_{\min}$（圓內區域）
- **雙側序列**：ROC 為環形區域 $r_{\max} < |z| < r_{\min}$

ROC 不包含任何極點。三個直接可用的推論：

1. **ROC 與 DTFT 的存在性是同一件事。** DTFT 存在 ⟺ ROC 包含單位圓。若 ROC 是 $|z| < 1$，單位圓不在其中，DTFT 在該頻率不存在——此時 `freqz` 仍會印出一個數字，但**那個數字沒有物理意義**。第一篇已用 $x[n] = e^{j0.9n}$ 與 $e^{j1.5n}$ 的對比說明這件事。
2. **因果性由 ROC 是否包含無窮遠點決定**，也就是 ROC 是否在最外層極點之外。
3. **同一個有理式 $X(z) = N(z)/D(z)$ 對應不同的 ROC 就是不同的系統。** 例如 $1/(1 - 0.5z^{-1})$ 配上 ROC $|z| > 0.5$ 是因果穩定的脈衝響應 $0.5^n u[n]$；配上 ROC $|z| < 0.5$ 則是**左側**序列 $-(-0.5)^n u[-n-1]$，其脈衝響應同樣收斂但因果性相反。極零點圖不會告訴你 ROC 落在哪一側——這是初學者最常忽略的一點。

The Z-transform does not converge for all $z$. The set of values for which the series converges is the region of convergence, whose shape depends on the sequence: exterior $|z| > r_{\max}$ for right-sided sequences, interior $|z| < r_{\min}$ for left-sided ones, and an annulus between the two for two-sided sequences. The ROC never contains a pole. Three consequences are immediately usable:

1. **The ROC and the existence of the DTFT are the same question.** The DTFT exists if and only if the ROC contains the unit circle. If the ROC is $|z| < 1$, the unit circle is outside it and the DTFT does not exist at that frequency — yet `freqz` will still print a number, and **that number has no physical meaning**. Article 01 demonstrated this with $x[n] = e^{j0.9n}$ versus $e^{j1.5n}$.
2. **Causality is decided by whether the ROC contains the point at infinity**, i.e. whether it lies outside the outermost pole.
3. **The same rational form $X(z) = N(z)/D(z)$ with a different ROC is a different system.** $1/(1 - 0.5z^{-1})$ with ROC $|z| > 0.5$ is the causal stable sequence $0.5^n u[n]$; with ROC $|z| < 0.5$ it is the **left-sided** sequence $-(-0.5)^n u[-n-1]$, equally convergent but with reversed causality. A pole-zero plot never tells you which side the ROC is on — the most commonly missed point in the subject.

## 極點、零點與重數 Poles, Zeros and Multiplicity

對於有理 Z 轉換 $X(z) = N(z)/D(z)$，使分子為零的 $z$ 值稱為**零點**，使分母為零的 $z$ 值稱為**極點**。三個容易被忽略的細節：

1. **重數有物理意義，且在圖上不可見。** 兩個重合的零點與一個零點畫在同一個位置，但它們的頻率響應完全不同：$(1 + e^{-j\omega})$ 的幅度是 $2|\cos(\omega/2)|$（在 Nyquist 處為零），而 $(1 + e^{-j\omega})^2$ 是 $4\cos^2(\omega/2)$，零陷更深、旁瓣更寬。本文系統 1 的分子 $[0.1, 0.2, 0.1]$ 恰為 $0.1(z+1)^2$，即 $z = -1$ 處的**二重零點**，落在單位圓上——因此 $H(e^{j\omega})$ 在 Nyquist 處有一個二重的零陷。本文在極零點圖上以同心雙圈標出並註明重數。
2. **極點靠近單位圓會產生尖銳峰值**，這正是所有 IIR 設計的共同原理。
3. **重複極點使系統響應多出 $n^k p^n$ 因子**，衰減比單純的 $p^n$ 慢。本文系統 2 若取 $[1, -2.2, 1.21]$，其極點是 $z = 1.1$ 的**重根**，脈衝響應含 $n\cdot1.1^n$，增長比單純 $|p|^n$ 更快；本文選用 $[1, -2.2, 1.32]$ 得到共軛複極點，是為了讓極零點圖與留數分析都維持在一般情形。

For $X(z) = N(z)/D(z)$, values making $N$ and $D$ zero are the **zeros** and the **poles**. Three details are easily missed:

1. **Multiplicity has physical meaning and is invisible in the plot.** Two coincident zeros and one zero occupy the same location yet behave completely differently: $(1+e^{-j\omega})$ has magnitude $2|\cos(\omega/2)|$, vanishing once at Nyquist, while $(1+e^{-j\omega})^2$ gives $4\cos^2(\omega/2)$, a deeper null with different skirts. This article's System 1 numerator $[0.1, 0.2, 0.1]$ factors as $0.1(z+1)^2$: a **double zero at $z=-1$** lying exactly on the unit circle, so $H(e^{j\omega})$ has a double null at Nyquist. The figure marks it with concentric circles and an explicit multiplicity label.
2. **Poles near the unit circle produce sharp peaks**, which is the shared principle behind every IIR design.
3. **A repeated pole adds an $n^k p^n$ factor**, so the response decays more slowly than a plain $p^n$. Coefficients $[1, -2.2, 1.21]$ would give a double pole at $z = 1.1$ and an impulse response containing $n\cdot1.1^n$; $[1, -2.2, 1.32]$ was chosen instead to give a conjugate pair and keep both the pole-zero plot and the residue analysis in the generic case.

## 系統穩定性 System Stability

一個 LTI 系統穩定的充要條件是：**所有極點都位於單位圓內**（$|p_i| < 1$）。理由是脈衝響應 $h[n] = \sum_k r_k p_k^n u[n]$，若 $|p_k| < 1$ 則每個指數項收斂，$\sum_n |h[n]|^2 < \infty$，即 BIBO 穩定；若任一 $|p_k| \geq 1$，該項發散。

這個條件可以不求根就檢查。對首一化的二階多項式 $z^2 + a_1 z + a_2$，**Jury 判據**給出三個必要充分的條件：

$$
|a_2| < 1, \qquad |a_1| < 1 + a_2, \qquad |a_1 - a_2| < 1 - a_2
$$

本文腳本同時印出極點模長與 Jury 判據的結論，兩者必須一致；不一致就代表係數或判據寫錯了。

對於因果系統，ROC 必須包含無窮遠點，因此 ROC 是最外層極點之外的區域；把「穩定」與「因果」合起來說，就是：**因果且穩定 ⟺ ROC 在最外層極點之外且包含單位圓 ⟺ 所有極點模長 < 1**。

An LTI system is stable if and only if **all poles lie inside the unit circle**. The reason is the impulse response $h[n] = \sum_k r_k p_k^n u[n]$: if every $|p_k| < 1$ each exponential converges, $\sum_n |h[n]|^2 < \infty$ and the system is BIBO stable; if any $|p_k| \geq 1$ that term diverges.

The condition can be checked without solving the roots. For the monic second-order polynomial $z^2 + a_1 z + a_2$, the **Jury criterion** gives three necessary and sufficient conditions:

$$
|a_2| < 1, \qquad |a_1| < 1 + a_2, \qquad |a_1 - a_2| < 1 - a_2
$$

The script prints both the pole moduli and the Jury verdict; the two must agree, and a disagreement means either the coefficients or the criterion has been written down wrongly.

For a causal system the ROC must contain infinity, so it is the region outside the outermost pole. Combining the two conditions: **causal and stable ⟺ the ROC lies outside the outermost pole and contains the unit circle ⟺ every pole has modulus below 1**.

## 傳遞函數與差分方程式 Transfer Functions and Difference Equations

LTI 系統的差分方程式為：

$$
y[n] = \sum_{k=0}^{M} b_k\, x[n-k] - \sum_{k=1}^{N} a_k\, y[n-k]
$$

對兩邊取 Z 轉換並利用時移性質 $\mathcal{Z}\{x[n-k]\} = z^{-k}X(z)$，得到傳遞函數：

$$
H(z) = \frac{Y(z)}{X(z)} = \frac{\sum_{k=0}^{M} b_k z^{-k}}{1 + \sum_{k=1}^{N} a_k z^{-k}}
$$

分子係數 $\{b_k\}$ 決定零點，分母係數 $\{a_k\}$ 決定極點。所有 $a_k = 0$（$k \geq 1$）時系統為 FIR 濾波器（極點全部在原點，恆穩定）；否則為 IIR 濾波器。

The difference equation of an LTI system is

$$
y[n] = \sum_{k=0}^{M} b_k\, x[n-k] - \sum_{k=1}^{N} a_k\, y[n-k]
$$

and Z-transforming both sides with the shift property $\mathcal{Z}\{x[n-k]\} = z^{-k}X(z)$ gives the transfer function

$$
H(z) = \frac{Y(z)}{X(z)} = \frac{\sum_{k=0}^{M} b_k z^{-k}}{1 + \sum_{k=1}^{N} a_k z^{-k}}
$$

The numerator coefficients determine the zeros and the denominator coefficients the poles. With all $a_k = 0$ for $k \geq 1$ the system is FIR (all poles at the origin, hence unconditionally stable); otherwise it is IIR.

## 反 Z 轉換：兩條獨立路徑 The Inverse Z-Transform: Two Independent Routes

給定有理式 $H(z) = B(z)/A(z)$ 與初始狀態，因果系統的脈衝響應有兩種算法。本文**同時實作兩種並互相比對**，因為單一路徑的錯誤很容易被忽略。

**路徑一：長除法（$z^{-1}$ 的冪級數展開）。** 把 $B(z)/A(z)$ 當作 $z^{-1}$ 的形式冪級數做除法，商就是 $h[n]$。把它寫成遞迴式就是

$$
h[n] = b_n - \sum_{k=1}^{\min(n, N)} a_k\, h[n-k]
$$

這與 `lfilter` 的直接形式 I 遞迴**逐字相同**——因此這條路徑的驗證意義在於確認冪級數展開與時域遞迴是同一件事。

**路徑二：部分分式的留數法。** 把分子分母都寫成 $z$ 的**降冪**多項式且**次數相同**（不足者補零），設

$$
H(z) = \frac{N(z)}{\prod_k (z - p_k)} = b_0 + \sum_k \frac{r_k}{z - p_k},
\qquad r_k = \frac{N(p_k)}{D'(p_k)} = \frac{N(p_k)}{\prod_{j \neq k}(p_k - p_j)}
$$

乘以 $z$：

$$
zH(z) = b_0 z + \sum_k r_k \frac{z}{z - p_k}
$$

由 $\mathcal{Z}^{-1}\!\left\{\dfrac{z}{z-p}\right\} = p^n u[n]$，比對 $zH(z) = h[0]z + h[1] + h[2]z^{-1} + \cdots$ 得

$$
h[0] = b_0, \qquad h[n] = \sum_k r_k\, p_k^{\,n-1}, \quad n \geq 1
$$

**指數是 $n-1$ 而非 $n$。** 這個差一階的錯誤會讓整條序列平移一個樣本：本文系統 1 的 $h[1]$ 會被算成 0.43400 而非 0.32000。指數寫對之後，兩條路徑與 `lfilter` 的差異分別為 $8.3\times10^{-17}$ 與 $1.4\times10^{-16}$（系統 1）與 $7.1\times10^{-15}$ 與 $1.8\times10^{-15}$（系統 2）。

共軛極點對給出一個特別有用的形式：

$$
h[n] = 2|r|\, |p|^{n-1} \cos\bigl((n-1)\theta + \arg r\bigr), \quad p = |p| e^{j\theta}
$$

因此 $|h[n]| \leq 2|r| |p|^{n-1}$：$\left|h[n]\right| / |p|^{n-1}$ 這個**比值**是有界的，且當 $|p| \neq 1$ 時會振盪。本文正是用這個比值來確認「包絡每個樣本恰好以 $|p|$ 縮放」——這比直接看 $\left|h[n]\right|$ 嚴格得多，因為後者受餘弦零点干擾。

Given a rational form $H(z) = B(z)/A(z)$ and the initial conditions, the causal impulse response has two algorithms, and this article **implements both and cross-checks them**, because an error in a single route is easy to miss.

**Route one, long division.** Divide $B(z)/A(z)$ as a formal power series in $z^{-1}$; the quotient *is* $h[n]$. Written as a recursion this is

$$
h[n] = b_n - \sum_{k=1}^{\min(n, N)} a_k\, h[n-k]
$$

which is *character for character* the direct-form I recursion of `lfilter` — so this route's value as a check is confirming that the power-series expansion and the time-domain recursion are one and the same thing.

**Route two, partial fractions and residues.** Write numerator and denominator as **descending** polynomials of **equal degree** (padding with zeros), then

$$
H(z) = \frac{N(z)}{\prod_k (z - p_k)} = b_0 + \sum_k \frac{r_k}{z - p_k},
\qquad r_k = \frac{N(p_k)}{D'(p_k)} = \frac{N(p_k)}{\prod_{j \neq k}(p_k - p_j)}
$$

Multiplying by $z$,

$$
zH(z) = b_0 z + \sum_k r_k \frac{z}{z - p_k}
$$

and since $\mathcal{Z}^{-1}\!\left\{\dfrac{z}{z-p}\right\} = p^n u[n]$, matching against $zH(z) = h[0]z + h[1] + h[2]z^{-1} + \cdots$ gives

$$
h[0] = b_0, \qquad h[n] = \sum_k r_k\, p_k^{\,n-1}, \quad n \geq 1
$$

**The exponent is $n-1$, not $n$.** That off-by-one shifts the entire sequence by one sample: System 1's $h[1]$ comes out as 0.43400 instead of 0.32000. With the exponent correct, the two routes agree with `lfilter` to $8.3\times10^{-17}$ and $1.4\times10^{-16}$ for System 1 and $7.1\times10^{-15}$ and $1.8\times10^{-15}$ for System 2.

A conjugate pole pair gives a particularly useful closed form,

$$
h[n] = 2|r|\, |p|^{n-1} \cos\bigl((n-1)\theta + \arg r\bigr), \quad p = |p| e^{j\theta}
$$

so $|h[n]| \leq 2|r| |p|^{n-1}$: the **ratio** $|h[n]| / |p|^{n-1}$ is bounded, and it oscillates whenever $|p| \neq 1$. This article uses exactly that ratio to confirm that the envelope scales by precisely $|p|$ per sample — a far stricter test than looking at $|h[n]|$ directly, which is corrupted by the cosine zeros.

## 狀態空間：極點就是特徵值 State Space: The Poles Are the Eigenvalues

直接形式 II 把遞迴寫成

$$
w[n] = x[n] - \sum_{k=1}^{N} a_k w[n-k], \qquad y[n] = \sum_{k=0}^{N} b_k w[n-k]
$$

取狀態 $\mathbf{s}[n] = [w[n-1], w[n-2], \dots, w[n-N]]^T$，把 $w[n]$ 代入 $y[n]$ 後得 $\mathbf{s}[n+1] = A\mathbf{s}[n] + B x[n]$、$y[n] = C^T \mathbf{s}[n] + D x[n]$，其中（$N$ 階）

$$
A = \begin{bmatrix} -a_1 & -a_2 & \cdots & -a_N \\ 1 & 0 & \cdots & 0 \\ 0 & 1 & \cdots & 0 \\ \vdots & & \ddots & \vdots \end{bmatrix},
\quad B = \begin{bmatrix} 1 \\ 0 \\ \vdots \\ 0 \end{bmatrix},
\quad C = \begin{bmatrix} b_1 - a_1 b_0 \\ b_2 - a_2 b_0 \\ \vdots \\ b_N - a_N b_0 \end{bmatrix},
\quad D = b_0
$$

於是 $\det(\lambda I - A) = \lambda^N + a_1\lambda^{N-1} + \cdots + a_N$，**$A$ 的特徵值就是 $H(z)$ 的極點**。這不是巧合：$A\mathbf{s}[n] = \lambda \mathbf{s}[n]$ 描述的就是「系統以 $\lambda$ 為速率衰減或增長的內在模式」，而極點正是這些模式的速率。第三篇量到的 Butterworth 起始瞬態以 $0.953^n$ 衰減，其 outermost pole modulus 0.9531 就是這個量。

數值驗證：$A$ 的特徵值與 `tf2zpk` 的極點差為 **0.0**，且以 $\mathbf{s}[0] = \mathbf{0}$ 模擬狀態空間的輸出與 `lfilter` 差 **$5.6\times10^{-17}$**（系統 1）與 **$1.8\times10^{-15}$**（系統 2）。這同時確認了 $C$ 的取法：若用另一種「可控標準型」的 $A$（把 $1$ 放在副對角線上），特徵值相同但 $C$ 不再配對，模擬結果會差 0.27 與 14.2——**特徵值對了不足以證明狀態空間寫對了。**

Direct form II writes the recursion as

$$
w[n] = x[n] - \sum_{k=1}^{N} a_k w[n-k], \qquad y[n] = \sum_{k=0}^{N} b_k w[n-k]
$$

Taking the state $\mathbf{s}[n] = [w[n-1], w[n-2], \dots, w[n-N]]^T$ and substituting $w[n]$ into $y[n]$ gives $\mathbf{s}[n+1] = A\mathbf{s}[n] + Bx[n]$ and $y[n] = C^T\mathbf{s}[n] + Dx[n]$, where for order $N$

$$
A = \begin{bmatrix} -a_1 & -a_2 & \cdots & -a_N \\ 1 & 0 & \cdots & 0 \\ 0 & 1 & \cdots & 0 \\ \vdots & & \ddots & \vdots \end{bmatrix},
\quad B = \begin{bmatrix} 1 \\ 0 \\ \vdots \\ 0 \end{bmatrix},
\quad C = \begin{bmatrix} b_1 - a_1 b_0 \\ b_2 - a_2 b_0 \\ \vdots \\ b_N - a_N b_0 \end{bmatrix},
\quad D = b_0
$$

so $\det(\lambda I - A) = \lambda^N + a_1\lambda^{N-1} + \cdots + a_N$ and **the eigenvalues of $A$ are exactly the poles of $H(z)$**. This is not a coincidence: $A\mathbf{s}[n] = \lambda\mathbf{s}[n]$ describes the system's intrinsic modes growing or decaying at rate $\lambda$, and the poles are precisely those rates. The Butterworth startup transient measured in Article 03 decayed as $0.953^n$, and the outermost pole modulus there was 0.9531 — the same quantity.

Numerically: the eigenvalues of $A$ differ from `tf2zpk`'s poles by **0.0**, and simulating the state space from $\mathbf{s}[0] = \mathbf{0}$ agrees with `lfilter` to **$5.6\times10^{-17}$** (System 1) and **$1.8\times10^{-15}$** (System 2). This simultaneously confirms the choice of $C$: with a different companion matrix (ones on the subdiagonal, the "controllable canonical" variant) the eigenvalues agree but $C$ no longer pairs with it, and the simulated output differs by 0.27 and 14.2. **Matching eigenvalues is not sufficient to prove the state space is written correctly.**

## 從 `butter()` 到雙線性轉換 From `butter()` to the Bilinear Transform

這是本篇回答引言問題的段落。`scipy.signal.butter(N, Wn, btype='low')` 的輸出是**三個步驟的產物**，而 $b_k$、$a_k$ 之所以沒有簡單的閉式表達式，是因為其中一步是超越函數。

**步驟一：類比 Butterworth 原型。** 歸一化原型（$|s| = 1$）的極點等角分布於

$$
s_k = e^{\,j\pi(2k + N + 1)/(2N)}, \qquad k = 0, 1, \dots, N-1
$$

即對 $N = 4$：112.5°、157.5°、202.5°、247.5°。這個「等角分布」正是 Butterworth 響應幅度平方平坦的原因——它在單位圓上把 $|H|$ 的平方拉成一個多項式的倒數。

**步驟二：頻率預畸變（pre-warp）。** 雙線性映射把整個 $s$ 軸擠進單位圓，模擬頻率 $\omega$ 對應到類比頻率

$$
\Omega = 2 f_s \tan\!\left(\frac{\omega}{2}\right) = 2 f_s \tan\!\left(\frac{\pi f}{f_s}\right)
$$

因此原型要縮放到

$$
\Omega_c = 2 f_s \tan\!\left(\frac{\pi f_c}{f_s}\right) = 2 f_s \tan\!\left(\frac{\pi W_n}{2}\right)
$$

才能讓它的 -3 dB 點在映射後落回 $f_c$。注意括號內是 $\pi W_n/2$，其中 $W_n = f_c / (f_s/2)$ 是以 Nyquist 正規化的截止頻率——這裡很容易差一個 2 倍，本文實測 $\Omega_c = 125.8293$ rad/s 對未預畸變的 $2\pi f_c = 125.6637$ rad/s（比值 1.0013），確認了公式。

**步驟三：雙線性（Tustin）轉換。**

$$
s = 2 f_s \frac{z - 1}{z + 1}
\quad\Longleftrightarrow\quad
z = \frac{2 f_s + s}{2 f_s - s}
$$

把類比極點代入即得數位極點。原型沒有有限的零點，因此相對次數為 $N$，這 $N$ 個零點全部落在 **$z = -1$**——那是 $s = \infty$ 的像。**這是所有雙線性轉換全極點設計的簽名特徵**，也是本文驗證 `butter()` 輸出的最直接證據。

**為什麼係數沒有閉式？** 因為 $\Omega_c$ 裡含 $\tan$，而 $\tan$ 不可代數化。極點位置是 $\tan$ 的有理函數，所以極點雖然有閉式（本文推導出來了），但展開成 $z^{-1}$ 的多項式係數就必須處理 $\tan$，得到的不是任何簡潔的封閉形式。**「Butterworth 係數很醜」不是 scipy 的問題，而是預畸變的本質。**

驗證結果：手算的數位極點與 `tf2zpk(butter(4, 0.04))` 的最大差為 $1.66\times10^{-13}$，分子係數差 $1.36\times10^{-20}$，分母係數差 $1.78\times10^{-15}$。$|H(0)| = 0.000000$ dB（單位直流增益），-3 dB 點實測在 19.9882 Hz（規格 20 Hz，誤差 -0.0118 Hz），-6 dB 點在 22.9164 Hz，200 Hz 處 $-85.001$ dB，漸近衰減 $6\times4 = 24$ dB/octave。

This is the section that answers the question posed in the introduction. What `scipy.signal.butter(N, Wn, btype='low')` returns is **the product of three steps**, and the fact that $b_k$, $a_k$ have no simple closed form is because one of those steps is transcendental.

**Step one, the analogue Butterworth prototype.** The normalised prototype ($|s| = 1$) places its poles at equal angles,

$$
s_k = e^{\,j\pi(2k + N + 1)/(2N)}, \qquad k = 0, 1, \dots, N-1
$$

i.e. for $N = 4$: 112.5°, 157.5°, 202.5°, 247.5°. That equal spacing is precisely why the Butterworth magnitude-squared response is flat — it pulls $|H|^2$ into the reciprocal of a polynomial.

**Step two, frequency pre-warp.** The bilinear map squeezes the whole $s$-axis into the unit circle, sending an analogue frequency $\omega$ to

$$
\Omega = 2 f_s \tan\!\left(\frac{\omega}{2}\right) = 2 f_s \tan\!\left(\frac{\pi f}{f_s}\right)
$$

so the prototype must be scaled to

$$
\Omega_c = 2 f_s \tan\!\left(\frac{\pi f_c}{f_s}\right) = 2 f_s \tan\!\left(\frac{\pi W_n}{2}\right)
$$

for its -3 dB point to land back on $f_c$ after mapping. Note the $\pi W_n/2$ inside the parentheses, where $W_n = f_c/(f_s/2)$ is the cutoff normalised to Nyquist — it is easy to be off by a factor of two here. The measurement here, $\Omega_c = 125.8293$ rad/s against the unwarped $2\pi f_c = 125.6637$ rad/s (ratio 1.0013), confirms the formula.

**Step three, the bilinear (Tustin) transform,**

$$
s = 2 f_s \frac{z - 1}{z + 1}
\quad\Longleftrightarrow\quad
z = \frac{2 f_s + s}{2 f_s - s}
$$

Substituting the analogue poles gives the digital poles. The prototype has no finite zeros, so its relative degree is $N$ and all $N$ of them land at **$z = -1$**, the image of $s = \infty$. **That is the signature of every bilinear-transformed all-pole design**, and the most direct evidence here that `butter()`'s output is what it claims to be.

**Why no closed form?** Because $\Omega_c$ contains $\tan$, which cannot be algebraically eliminated. The pole locations are a rational function of $\tan$, so the poles do have a closed form (derived above), but expanding them into $z^{-1}$ polynomial coefficients requires carrying the $\tan$ along, and what emerges is nothing concise. **"Butterworth coefficients are ugly" is not a quirk of SciPy; it is the nature of the pre-warp.**

Verification: the hand-derived digital poles match `tf2zpk(butter(4, 0.04))` to $1.66\times10^{-13}$, the numerator coefficients to $1.36\times10^{-20}$ and the denominator to $1.78\times10^{-15}$. Measured on the returned filter, $|H(0)| = 0.000000$ dB (unity DC gain), the -3 dB point is at 19.9882 Hz (specification 20 Hz, error -0.0118 Hz), the -6 dB point at 22.9164 Hz, $|H|$ at 200 Hz is $-85.001$ dB, and the asymptote is $6\times4 = 24$ dB/octave.

## 相位與群延遲：為何必須 unwrap Phase and Group Delay: Why `unwrap` Is Mandatory

$\arg H(e^{j\omega})$ 以模 $2\pi$ 定義，因此 `np.angle` 的輸出永遠被限制在 $(-\pi, \pi]$。當真實相位穿過 $\pm 180^\circ$ 時，`np.angle` 會**跳回**另一側，在圖上畫出一道垂直的不連續線——那條線的長度是 $2\pi$，而其對應的物理內容是零。`np.unwrap` 沿頻率軸累加正確的 $2\pi$，把相位還原成連續函數。

跳變次數取決於**淨相位掃描量**，而不是只取決於系統階數：

$$
\phi(\pi) = \arg H\left(e^{j\pi}\right) = \sum_k \angle(1 - z_k e^{-j\pi}) - \sum_m \angle(1 - p_m e^{-j\pi})
$$

unwrap 過的相位是連續遞減函數，原始相位每當它穿過 180° 的奇數倍就跳一次。因此穿越次數的下界是 $|\phi(\pi)|/360$，但**上界沒有簡單形式**：只要相位不是單調的（高階 Butterworth 的相位在截止頻率附近因群延遲陡峭而來回擺動），原始相位就會反覆穿越。本文實測的跳變次數為：Butterworth $N = 1, 2, 3, 4, 6, 8$ 分別為 **0、0、1、1、4、22** 次；`firwin(65, 20, fs=1000)`（相對次數 64）為 **59** 次。

**這個數列沒有一個乾淨的公式可以預測，但結論卻非常乾淨：永遠 unwrap。** 本文系統 1 實測跳變次數為 **0**，因此它的相位曲線即使不 unwrap 也「看起來沒問題」——這正是此錯誤能長期存活的原因：只有在恰好會穿越的系統上才會顯形。本文另以 4 階 Butterworth 作為會穿越的示範（實測最大跳變 357.4°，發生在 19.78 與 20.02 Hz 之間），並且必須承認它的淨掃描量是 $-360^\circ$ 而**不是** $-4\times180^\circ$：4 個位於 $z = -1$ 的分子零點各貢獻 $-\omega/2 = -90^\circ$（合計 $-360^\circ$），而 2 對共軛極點在 Nyquist 處各貢獻 0 淨相位。零點與極點互相抵消，所以淨掃描量取決於完整的極零點配置，而不只是階數。

The argument $\arg H(e^{j\omega})$ is defined modulo $2\pi$, so `np.angle`'s output is confined to $(-\pi, \pi]$. When the true phase crosses $\pm180^\circ$ the function **jumps back** to the other side, drawing a vertical discontinuity whose length is $2\pi$ and whose physical content is zero. `np.unwrap` accumulates the correct multiples of $2\pi$ along the frequency axis, restoring a continuous function.

The number of crossings is set by the **net phase sweep**, not by the system order alone:

$$
\phi(\pi) = \arg H\left(e^{j\pi}\right) = \sum_k \angle(1 - z_k e^{-j\pi}) - \sum_m \angle(1 - p_m e^{-j\pi})
$$

The unwrapped phase is continuous and decreasing, and the raw phase jumps each time it crosses an odd multiple of 180°. The count is therefore bounded *below* by $|\phi(\pi)|/360$, but there is **no simple formula for an upper bound**: as soon as the phase is non-monotone — which it is near the cutoff of higher-order Butterworth filters, where the group delay is steep — the raw phase crosses back and forth repeatedly. The measured counts here are 0, 0, 1, 1, 4 and 22 for Butterworth orders $N = 1, 2, 3, 4, 6, 8$, and 59 for `firwin(65, 20, fs=1000)` (relative degree 64).

**That sequence has no clean predictive formula, yet the conclusion is perfectly clean: always unwrap.** System 1 is measured with **0** jumps, so its phase plot looks fine even when plotted wrongly — which is exactly why this mistake survives for years: it only becomes visible on a system that happens to cross. This article therefore supplies a 4th-order Butterworth as the crossing case (measured maximum jump 357.4° between 19.78 and 20.02 Hz), and has to admit that its net sweep is $-360^\circ$ and **not** $-4	imes180^\circ$: the four numerator zeros at $z=-1$ each contribute $-\omega/2 = -90^\circ$ (total $-360^\circ$), while the two conjugate pole pairs each contribute zero net phase at Nyquist. Zeros and poles partially cancel, so the net sweep depends on the entire pole-zero layout and not on the order alone.

# Materials & Methods 材料與方法

**數據與系統**：兩個二階系統。系統 1 為穩定低通，$b = [0.1, 0.2, 0.1]$、$a = [1.0, -1.2, 0.5]$；系統 2 為不穩定，$b = [1.0, -0.5]$、$a = [1.0, -2.2, 1.32]$。取樣率 $f_s = 1000$ Hz，一併傳入 `freqz` 與 `group_delay`。另取 4 階 Butterworth（$W_n = 0.04$，即 20 Hz）作為相位穿越的示範與雙線性轉換的驗證對象。

**工具**：NumPy 用於複數運算；SciPy 的 `tf2zpk`、`freqz`、`group_delay`、`lfilter`、`zpk2tf`、`butter`、`windows.dpss`；Matplotlib 繪圖。樣式與色彩語意取自共用的 `scripts/theme.py`。

**實作要點**：
1. **印出 $|p|$ 並以 Jury 判據交叉驗證**穩定性；兩者不一致即視為程式錯誤。
2. **反 Z 轉換以長除法與留數法兩條路徑實作**，並與 `lfilter` 三方比對，同時印出絕對誤差。
3. **留數法特別處理兩個易錯點**：分子補零至與分母同次數且以降冪排列；$h[n]$ 的指數為 $n-1$ 而非 $n$。
4. **狀態空間以直接形式 II 實作**，並同時驗證特徵值等於極點、模擬輸出等於 `lfilter`。
5. **`butter()` 的係數以三步驟手算重建**（原型 → 預畸變 → 雙線性），逐項與 `scipy` 比對極點與 $b$、$a$。
6. **相位一律 `np.unwrap`**，並額外量測原始相位的跳變次數與位置，使「為何需要 unwrap」成為可檢驗的事實。
7. **不穩定系統的脈衝響應以半對數軸呈現**，並疊上解析包絡 $2|r||p|^n$。
8. **重數在極零點圖上以同心圈與文字標出**。
9. `np.random.seed(42)`；所有 dB 轉換經 `theme.mag_db`。

**Data and systems**: two second-order systems. System 1 is a stable low-pass with $b = [0.1, 0.2, 0.1]$, $a = [1.0, -1.2, 0.5]$; System 2 is unstable with $b = [1.0, -0.5]$, $a = [1.0, -2.2, 1.32]$. The sampling rate $f_s = 1000$ Hz is passed to both `freqz` and `group_delay`. A 4th-order Butterworth ($W_n = 0.04$, i.e. 20 Hz) serves as the phase-crossing demonstration and as the object of the bilinear verification.

**Tools**: NumPy for complex arithmetic; SciPy's `tf2zpk`, `freqz`, `group_delay`, `lfilter`, `zpk2tf`, `butter`, `windows.dpss`; Matplotlib for the figures. Styling and colour semantics come from the shared `scripts/theme.py`.

**Implementation highlights**:
1. **Print $|p|$ and cross-check stability against the Jury criterion**; any disagreement is treated as a bug.
2. **The inverse Z-transform is implemented twice** — long division and residues — and compared three ways against `lfilter`, with absolute errors printed.
3. **The residue route handles two easy-to-miss points explicitly**: the numerator is zero-padded to the denominator's degree and written in descending powers, and the exponent of $h[n]$ is $n-1$, not $n$.
4. **The state space is implemented in direct form II** and verified twice: eigenvalues equal poles, and simulated output equals `lfilter`.
5. **`butter()`'s coefficients are rebuilt by hand in three steps** (prototype, pre-warp, bilinear) and compared pole by pole and coefficient by coefficient against SciPy.
6. **Phase is always `np.unwrap`-ed**, and the number and location of the raw phase's jumps are measured, making "why unwrap" a checkable fact rather than a claim.
7. **The unstable impulse response is shown on a logarithmic axis** with the analytic envelope $2|r||p|^n$ overlaid.
8. **Multiplicities are marked on the pole-zero plot** with concentric circles and a text label.
9. `np.random.seed(42)`; all dB conversions go through `theme.mag_db`.

---

# Python Implementation & Visualization 實作與視覺化

完整腳本為 `scripts/07_ztransform_demo.py`。以下為核心結構的節錄；完整內容請直接執行腳本。

The complete script is `scripts/07_ztransform_demo.py`. Below is an excerpt of its core structure; run the script for the full version.

```python
import os, sys
import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import (butter, freqz, group_delay, lfilter, tf2zpk, zpk2tf)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import theme

theme.apply_theme()
np.random.seed(42)

FS = 1000.0
B1 = np.array([0.1, 0.2, 0.1]);  A1 = np.array([1.0, -1.2, 0.5])   # stable
B2 = np.array([1.0, -0.5]);       A2 = np.array([1.0, -2.2, 1.32])  # UNSTABLE
Z1, P1, K1 = tf2zpk(B1, A1)
Z2, P2, K2 = tf2zpk(B2, A2)

# ---- inverse Z-transform, route 1: long division in z^-1 ------------
def inv_z_series(b, a, n_max):
    h = np.zeros(n_max + 1)
    for n in range(n_max + 1):
        acc = b[n] if n < b.size else 0.0
        for k in range(1, min(n, a.size - 1) + 1):
            acc -= a[k] * h[n - k]
        h[n] = acc
    return h

# ---- inverse Z-transform, route 2: residues -------------------------
def inv_z_residue(b, a, n_max):
    na = a.size
    bp = np.zeros(na);  bp[:min(b.size, na)] = b[:na]     # pad, then DESCENDING
    _, p, _ = tf2zpk(b, a);  p = np.atleast_1d(p)
    r = np.array([np.polyval(bp, pi)
                  / np.prod([pi - pj for j, pj in enumerate(p) if j != i])
                  for i, pi in enumerate(p)])
    h = np.zeros(n_max + 1);  h[0] = bp[0]
    h[1:] = np.real(np.sum(r[:, None] * p[:, None] ** np.arange(n_max), axis=0))
    return h, r, p          # exponent is n-1

# ---- state space: direct form II -----------------------------------
def direct_form_ii(b, a):
    order = a.size - 1
    bb = np.zeros(order + 1);  bb[:min(b.size, order + 1)] = b[:order + 1]
    A = np.zeros((order, order))
    A[0, :] = -a[1:order + 1]                  # row 0 = [-a1 ... -aN]
    for i in range(1, order):
        A[i, i - 1] = 1.0                     # sub-diagonal ones
    Bmat = np.zeros(order);  Bmat[0] = 1.0
    C = bb[1:order + 1] - a[1:order + 1] * bb[0]
    return A, Bmat, C, bb[0]

# ---- butter(): prototype -> pre-warp -> bilinear -------------------
ORDER, CUTOFF, FS = 4, 20.0, 1000.0
WN = CUTOFF / (FS / 2)
b_but, a_but = butter(ORDER, WN, btype="low")
proto = np.exp(1j * np.pi * (2 * np.arange(ORDER) + ORDER + 1) / (2 * ORDER))
OMEGA_C = 2.0 * FS * np.tan(np.pi * WN / 2.0)      # note the /2
p_analogue = OMEGA_C * proto
p_bl = (2.0 * FS + p_analogue) / (2.0 * FS - p_analogue)
z_bl = -np.ones(ORDER)                              # signature: all zeros at -1
b_hand, a_hand = zpk2tf(z_bl, p_bl, OMEGA_C ** ORDER / np.prod(2 * FS - p_analogue))

# ---- figures: fs is passed to freqz, phase is unwrapped ------------
W, H = freqz(B1, A1, worN=2048, fs=FS)              # Hz, not rad/sample
PH_DEG = np.unwrap(np.angle(H)) * 180.0 / np.pi
W_B, H_B = freqz(b_but, a_but, worN=2048, fs=FS)
n_wrap = int(np.sum(np.abs(np.diff(np.angle(H_B) * 180 / np.pi)) > 180.0))
axu.semilogy(n, np.maximum(np.abs(h2), 1e-3), ...)
axu.semilogy(n, 2 * np.abs(r).max() * np.abs(P2)[0] ** n, ls="--", ...)
p1 = theme.save(fig, "fig07_polezero.png")
p2 = theme.save(fig2, "fig07_freqz.png")
p3 = theme.save(fig3, "fig07_impulse.png")
```

![兩個系統的極零點圖](assets/fig07_polezero.png)

*Figure 1 — 兩個系統的極零點圖。(a) 系統 1（穩定）：兩個極點在 $0.6 \pm j0.3742$、$|p| = 0.7071$ 處以紅叉標出並直接標註模長；$z = -1$ 處的**二重零點**以同心雙圈與「multiplicity 2」標出，並落在單位圓上；(b) 系統 2（不穩定）：極點在 $1.1 \pm j0.3317$、$|p| = 1.1489$ 處，明顯位於單位圓之外。兩個面板都在 $|z| > 1$ 的區域加上淡紅色陰影，標示「極點永遠不該落下的地方」*

*Figure 1 — Pole-zero plots of the two systems. (a) System 1, stable: the two poles at $0.6 \pm j0.3742$ with $|p| = 0.7071$ are red crosses labelled with their moduli; the **double zero at $z = -1$** is drawn as concentric circles with "multiplicity 2" and sits exactly on the unit circle. (b) System 2, unstable: poles at $1.1 \pm j0.3317$ with $|p| = 1.1489$, visibly outside the unit circle. Both panels shade the region $|z| > 1$ faintly red, marking where a pole must never sit*

![頻率響應與相位， Hz 明確傳入 freqz](assets/fig07_freqz.png)

*Figure 2 — 頻率響應與相位，$f_s = 1000$ Hz 明確傳入 `freqz`。(a) 系統 1 的幅度（dB）與絕對 -3 dB 交點 140.95 Hz，注意其通帶在低頻處微微隆起至 +3 dB，因此「-3 dB」在此是絕對值而非相對截止頻率；(b) 系統 1 的相位——**二階系統在此頻帶內不穿越**，實測原始相位跳變 0 次，因此兩條曲線重合，這個面板同時示範了「不跳變」的情況；(c) 4 階 Butterworth 的幅度，24 dB/octave 漸近線、200 Hz 處 -85.0 dB；(d) 同一個 Butterworth 的相位，原始 `np.angle` 在 19.8 Hz 處出現 357.4° 的假性跳變（紅虛線），`np.unwrap` 後為一條連續斜坡，終點 -359.99°（恰好一整圈：4 個 $z=-1$ 的零點貢獻 $-360^\circ$，2 對共軛極點貢獻 0）*

*Figure 2 — Frequency responses and phases, with `fs = 1000` Hz passed explicitly to `freqz`. (a) System 1's magnitude in dB with its absolute -3 dB crossing at 140.95 Hz; note that its passband bulges slightly to +3 dB at low frequency, so "-3 dB" here is an absolute level and not a relative cutoff. (b) System 1's phase — **a second-order system does not cross in this band**, with zero measured raw-phase jumps, so the two curves coincide; this panel also shows the "does not cross" case. (c) The 4th-order Butterworth's magnitude, 24 dB/octave asymptote, -85.0 dB at 200 Hz. (d) The same Butterworth's phase: the raw `np.angle` makes a spurious 357.4° jump at 19.8 Hz (red dashed) while the unwrapped phase is a continuous ramp ending at -359.99°, exactly one full turn (the four $z=-1$ zeros contribute $-360^\circ$ and the two conjugate pole pairs contribute zero)*

![兩個系統的脈衝響應](assets/fig07_impulse.png)

*Figure 3 — 兩個系統的脈衝響應。(a) 系統 1 以線性軸繪製，可看到衰減振盪：$h[0] = 0.1$ 升至 0.434 後衰減，$h[49] = 3.73\times10^{-8}$；(b) 系統 2 以**半對數軸**繪製 $|h[n]|$，並疊上解析包絡 $2|r||p|^n = 2.3749 \times 1.1489^n$（黑色虛線）。50 個樣本內增長 **1402 倍**，峰值 $|h| = 1475.06$ 落在 $n = 48$。$|h[n]|$ 在 $n \approx 8$ 處觸及零是共軛極點對的餘弦因子所致，不是數值問題*

*Figure 3 — Impulse responses of the two systems. (a) System 1 on a linear axis, showing the decaying oscillation: $h[0] = 0.1$ rises to 0.434 and decays, reaching $h[49] = 3.73\times10^{-8}$. (b) System 2 on a **logarithmic axis**, plotting $|h[n]|$ with the analytic envelope $2|r||p|^n = 2.3749 \times 1.1489^n$ overlaid as a black dashed line. It grows **1402x** within 50 samples with a peak of $|h| = 1475.06$ at $n = 48$. The touch towards zero near $n \approx 8$ is the cosine factor of a conjugate pole pair, not a numerical artefact*

---

# Results 結果

**極點與穩定性**：系統 1 的零點為 $-1.0000 \pm 0.0000j$（**二重**）、極點為 $0.6000 \pm 0.3742j$，$|p| = 0.7071$，增益 $k = 0.100000$，**所有極點在單位圓內：True**。系統 2 的零點為 $0.5000$、極點為 $1.1000 \pm 0.3317j$，$|p| = \mathbf{1.1489}$，增益 $k = 1.000000$，**所有極點在單位圓內：False**。兩者皆與不求根的 Jury 判據一致（系統 1 的 $|a_2| = 0.5000 < 1$ 且 $|a_1| = 1.2000 < 1 + a_2 = 1.5000$，判定穩定；系統 2 的 $a_2 = 1.3200$ 使 $|a_2| > 1$，判定不穩定）。

**反 Z 轉換（系統 1）**：`lfilter`、長除法與留數法三者給出完全相同的序列 $h[0..12] = 0.10000,\ 0.32000,\ 0.43400,\ 0.36080,\ 0.21596,\ 0.07875,\ -0.01348,\ -0.05555,\ -0.05992,\ -0.04413,\ -0.02300,\ -0.00553,\ 0.00486$。留數為 $r = 0.16 \pm 0.32339j$。長除法與 `lfilter` 的最大差為 $8.3\times10^{-17}$、留數法與 `lfilter` 為 $1.4\times10^{-16}$。

**反 Z 轉換（系統 2）**：三者同樣一致，$h[0..12] = 1.00000,\ 1.70000,\ 2.42000,\ 3.08000,\ 3.58160,\ 3.81392,\ 3.66291,\ 3.02403,\ 1.81783,\ 0.00750,\ -2.38304,\ -5.25258,\ -8.41007$，留數為 $r = 0.85 \pm 0.82916j$，誤差分別為 $7.1\times10^{-15}$ 與 $1.8\times10^{-15}$。**$h[n]$ 在 $n = 9$ 之後改變符號並急劇增大**，這就是不穩定性的時域signature：響應不收斂。

**狀態空間**：系統 1 的 $A = \begin{bmatrix}1.2 & -0.5\\1 & 0\end{bmatrix}$、$B = [1, 0]^T$、$C = [0.32,\ 0.05]$、$D = 0.1000$；特徵值 $0.600000 \pm 0.374166j$ 與極點的最大差為 **0.0**，模擬輸出與 `lfilter` 差 $5.6\times10^{-17}$。系統 2 的 $A = \begin{bmatrix}2.2 & -1.32\\1 & 0\end{bmatrix}$、$C = [1.7,\ -1.32]$、$D = 1.0000$；特徵值 $1.100000 \pm 0.331662j$ 與極點差 **0.0**，模擬差 $1.8\times10^{-15}$。

**`butter()` 的來源**：$N = 4$、$W_n = 0.0400$。原型極點在 $|s| = 1$、角度 112.5°、157.5°、-157.5°、-112.5°；預畸變 $\Omega_c = 2 f_s \tan(\pi W_n/2) = 125.8293$ rad/s（未預畸變的 $2\pi f_c = 125.6637$ rad/s，比值 1.0013）；雙線性映射得 $|z| = [0.89019519,\ 0.89019519,\ 0.95313400,\ 0.95313400]$，與 `scipy` 完全一致（最大差 $1.66\times10^{-13}$）。分子係數 $b = [1.329373\times10^{-5},\ 5.317492\times10^{-5},\ 7.976237\times10^{-5},\ 5.317492\times10^{-5},\ 1.329373\times10^{-5}]$（手算差 $1.36\times10^{-20}$），分母 $a = [1,\ -3.671729,\ 5.067998,\ -3.115967,\ 0.719910]$（手算差 $1.78\times10^{-15}$）。四個分子根全在 $|z| = 1$ 上且位於 $z = -1$——雙線性轉換全極點設計的簽名。在回傳的濾波器上量得：$|H(0)| = 0.000000$ dB（單位直流增益）、-3 dB 點 19.9882 Hz（規格 20 Hz，誤差 -0.0118 Hz）、-6 dB 點 22.9164 Hz、200 Hz 處 -85.001 dB、群延遲在 5 / 20 / 45 Hz 分別為 21.35 / 29.49 / 4.57 samples。

**頻率響應與相位**：系統 1 的 $|H|$ 在 5 / 20 / 45 / 100 / 200 / 400 Hz 分別為 +2.51 / +2.61 / +2.99 / +1.80 / -10.50 / -36.08 dB；低頻處的 +3 dB 隆起來自分子在 $z = -1$ 的二重零點。$|H|$ 降至 -3 dB（絕對值，非相對截止頻率）的頻率為 140.95 Hz。相位（unwrap 後）在 5 / 20 / 45 / 100 / 200 / 400 Hz 為 -3.0 / -12.3 / -30.1 / -87.4 / -147.2 / -173.1 度。群延遲在同一批頻率為 1.67 / 1.78 / 2.25 / 3.06 / 0.73 / 0.21 samples，0–500 Hz 內的範圍為 0.185–3.201 samples，**跨度 3.016 samples，因此 $\tau_g$ 不是常數，此 IIR 沒有線性相位**。原始 `np.angle` 的跳變次數：系統 1 為 **0 次**、4 階 Butterworth 為 **1 次**（最大跳變 357.4°，在 19.78 與 20.02 Hz 之間）；unwrap 後的 Butterworth 相位在 500 Hz 為 **-359.99°**（恰好一整圈）：4 個位於 $z=-1$ 的分子零點各貢獻 $-\omega/2 = -90^\circ$、合計 $-360^\circ$，而 2 對共軛極點在 Nyquist 處各貢獻 0 淨相位——**淨掃描量不是 $-N\pi$**，因為零點與極點部分互相抵消。

**脈衝響應與包絡**：系統 1 的 $|h|$ 由 0.1000 衰減到 $3.731\times10^{-8}$（50 個樣本），$\sum_n h^2 = 0.49333$ 有限（BIBO 穩定）。系統 2 的 $|h|$ 由 1.0000 增長到 1401.5936，**50 個樣本內 1402 倍**，峰值 1475.0619 落在 $n = 48$。兩者的 $|h[n]|/|p|^{n-1}$ 分別被解析上界 $\sum_k |r_k| = 0.7216$ 與 $2.3749$ 限制，實測最大值為 **0.7216** 與 **2.3739**——**包絡確實以恰好 $|p|$ 縮放**。注意 $|p|^{49} = 899.6$ 而樸素的 $h[49]/h[0] = 1401.6$：**同一個 $|p|$，兩個不同的數字**，因為早期樣本仍在瞬態中；系統 1 的晚期對數斜率 -0.25180 與 $\ln|p| = -0.34657$ 的差距同理，來自餘弦波紋而非誤差。

**Poles and stability**: System 1 has zeros at $-1.0000 \pm 0.0000j$ (**double**) and poles at $0.6000 \pm 0.3742j$ with $|p| = 0.7071$, gain $k = 0.100000$, and **all poles inside the unit circle: True**. System 2 has a zero at $0.5000$ and poles at $1.1000 \pm 0.3317j$ with $|p| = \mathbf{1.1489}$, gain $k = 1.000000$, and **all poles inside the unit circle: False**. Both agree with the root-free Jury criterion (System 1: $|a_2| = 0.5000 < 1$ and $|a_1| = 1.2000 < 1 + a_2 = 1.5000$, stable; System 2: $a_2 = 1.3200$ violates $|a_2| < 1$, not stable).

**Inverse Z-transform, System 1**: `lfilter`, long division and the residues all return the identical sequence $h[0..12] = 0.10000,\ 0.32000,\ 0.43400,\ 0.36080,\ 0.21596,\ 0.07875,\ -0.01348,\ -0.05555,\ -0.05992,\ -0.04413,\ -0.02300,\ -0.00553,\ 0.00486$, with residues $r = 0.16 \pm 0.32339j$. The maximum differences from `lfilter` are $8.3\times10^{-17}$ (long division) and $1.4\times10^{-16}$ (residues).

**Inverse Z-transform, System 2**: again identical across all three routes, $h[0..12] = 1.00000,\ 1.70000,\ 2.42000,\ 3.08000,\ 3.58160,\ 3.81392,\ 3.66291,\ 3.02403,\ 1.81783,\ 0.00750,\ -2.38304,\ -5.25258,\ -8.41007$ with residues $r = 0.85 \pm 0.82916j$ and differences of $7.1\times10^{-15}$ and $1.8\times10^{-15}$. **$h[n]$ changes sign and accelerates after $n = 9$** — the time-domain signature of instability: the response does not converge.

**State space**: for System 1, $A = \begin{bmatrix}1.2 & -0.5\\1 & 0\end{bmatrix}$, $B = [1,0]^T$, $C = [0.32,\ 0.05]$, $D = 0.1000$; the eigenvalues $0.600000 \pm 0.374166j$ differ from the poles by **0.0** and the simulated output differs from `lfilter` by $5.6\times10^{-17}$. For System 2, $A = \begin{bmatrix}2.2 & -1.32\\1 & 0\end{bmatrix}$, $C = [1.7,\ -1.32]$, $D = 1.0000$; eigenvalues $1.100000 \pm 0.331662j$ differ from the poles by **0.0** and the simulation by $1.8\times10^{-15}$.

**Where `butter()` comes from**: $N = 4$, $W_n = 0.0400$. The prototype poles sit at $|s| = 1$ with angles 112.5°, 157.5°, -157.5°, -112.5°; the pre-warp gives $\Omega_c = 2f_s\tan(\pi W_n/2) = 125.8293$ rad/s against the unwarped $2\pi f_c = 125.6637$ rad/s (ratio 1.0013); the bilinear map yields $|z| = [0.89019519,\ 0.89019519,\ 0.95313400,\ 0.95313400]$, matching `scipy` exactly (maximum difference $1.66\times10^{-13}$). The numerator $b = [1.329373\times10^{-5},\ 5.317492\times10^{-5},\ 7.976237\times10^{-5},\ 5.317492\times10^{-5},\ 1.329373\times10^{-5}]$ (hand-derived difference $1.36\times10^{-20}$) and the denominator $a = [1,\ -3.671729,\ 5.067998,\ -3.115967,\ 0.719910]$ (difference $1.78\times10^{-15}$). All four numerator roots lie at $|z| = 1$ on $z = -1$: the signature of a bilinear-transformed all-pole design. Measured on the returned filter: $|H(0)| = 0.000000$ dB (unity DC gain), -3 dB point 19.9882 Hz (specification 20 Hz, error -0.0118 Hz), -6 dB point 22.9164 Hz, -85.001 dB at 200 Hz, and group delay 21.35 / 29.49 / 4.57 samples at 5 / 20 / 45 Hz.

**Frequency response and phase**: System 1's $|H|$ is +2.51 / +2.61 / +2.99 / +1.80 / -10.50 / -36.08 dB at 5 / 20 / 45 / 100 / 200 / 400 Hz; the +3 dB bulge at low frequency comes from the double zero at $z = -1$. $|H|$ falls to -3 dB (absolute, not a relative cutoff) at 140.95 Hz. The unwrapped phase is -3.0 / -12.3 / -30.1 / -87.4 / -147.2 / -173.1 degrees at the same frequencies, and the group delay is 1.67 / 1.78 / 2.25 / 3.06 / 0.73 / 0.21 samples, spanning 0.185–3.201 samples over 0–500 Hz — **a spread of 3.016 samples, so $\tau_g$ is not constant and this IIR has no linear phase.** The raw `np.angle` jumps **0 times** for System 1 and **once** for the 4th-order Butterworth (maximum jump 357.4° between 19.78 and 20.02 Hz); the unwrapped Butterworth phase reaches **-359.99°** at 500 Hz (exactly one full turn): the four numerator zeros at $z=-1$ each contribute $-\omega/2 = -90^\circ$ for a total of $-360^\circ$ while the two conjugate pole pairs contribute zero net phase at Nyquist — **the net sweep is not $-N\pi$**, because zeros and poles partially cancel.

**Impulse responses and envelopes**: System 1's $|h|$ falls from 0.1000 to $3.731\times10^{-8}$ over 50 samples and $\sum_n h^2 = 0.49333$ is finite (BIBO stable). System 2's $|h|$ grows from 1.0000 to 1401.5936 — **1402x within 50 samples** — peaking at 1475.0619 at $n = 48$. Both are bounded by the analytic limit on $|h[n]|/|p|^{n-1}$, namely $\sum_k |r_k| = 0.7216$ and $2.3749$, and the measured maxima are **0.7216** and **2.3739**: **the envelope scales by exactly $|p|$**. Note that $|p|^{49} = 899.6$ while the naive $h[49]/h[0] = 1401.6$: **the same $|p|$ produces two different numbers**, because the early samples are still transient. The gap between System 1's late log-slope of -0.25180 and $\ln|p| = -0.34657$ has the same origin — the cosine ripple, not an error.

---

# Discussion 討論

Z 轉換提供了分析數位系統的統一框架，而本文最有價值的部分不是這個框架本身，而是它**讓「為什麼 Butterworth 係數長那樣」變成一個能手算的問題**。本文從原型出發重建了 `butter(4, 0.04)` 的全部係數，最大差異在 $10^{-13}$ 量級。這件事有兩個實踐上的意義：

第一，**設計不再依賴黑箱**。當你在除錯時遇到一個行為怪異的濾波器，可以從極點位置反推它是什麼原型、什麼截止頻率、哪一步被預畸變動過。第三篇量到的 Butterworth 群延遲在截止頻率處達 29.49 samples、在 45 Hz 掉到 4.57 samples，這個陡峭的非線性正是極點集中在單位圓附近（$|p| = 0.890$ 與 $0.953$）的直接後果——用極零點圖一眼就能預期到。

第二，**「常數偏移」這個假設是有代價的**。系統 1 的群延遲在 0–500 Hz 內跨越 3.016 個樣本。第六篇在 ECG 上正是因為這個非線性而無法用單一平移完全對齊 QRS，留下 13.9 ms 的殘餘定位誤差。**兩個看似不相干的問題——頻率響應與時間對齊——由同一個極點配置決定。**

極點位置也決定了頻率選擇性：靠近單位圓的極點產生尖銳的頻率峰值，這正是 Butterworth、Chebyshev 等 IIR 設計的理論基礎。值得留意的是，本文的系統 1 分子在 $z = -1$ 的二重零點使其低頻通帶隆起，實測 $|H|$ 在 64.70 Hz 處達峰值 +3.187 dB——**一個純二階 Butterworth 低通並不是「通帶平坦到 DC」**，因為它的分母極點使 DC 增益只有 -20 dB 而峰值在 +3 dB。實際使用時通常會加上雙二階串聯的增益正規化，這是 `butter` 在 SOS 模式下做的事。

**Z 轉換與 DFT 的關係**：DFT 是 Z 轉換在單位圓上等距取樣的結果，這解釋了為什麼可以用 `freqz`（在單位圓上計算 $H(z)$）取得濾波器的頻率響應。但也因為如此，**當 ROC 不包含單位圓時，`freqz` 的輸出沒有物理意義**。系統 2 的 ROC 是 $|z| > 1.1489$，不包含單位圓，因此它的 $|H(e^{j\omega})|$ 嚴格說並不存在——`freqz` 印出的那條曲線只是代數上的代入值。本文的圖表刻意只對系統 1 畫頻率響應，原因即在此；系統 2 只畫極零點圖與脈衝響應。

**相位繪圖是容易出錯的地方，而危險之處在於它「常常看起來沒問題」**。本文實測的原始相位跳變次數隨 Butterworth 階數變化為 0、0、1、1、4、22（$N = 1$ 到 8），65 抽頭 FIR 為 59 次——既不遵循任何簡單公式，也無法事先預測。**唯一可靠的做法是無條件 unwrap。** 若要快速檢查手邊的圖，可以並排比較 `np.angle` 與 `np.unwrap(np.angle)` 兩條線：若重合，該系統恰好不穿越（本文系統 1 即如此）；若不重合，你原本看到的就是假象。

The Z-transform provides a unified framework for analysing digital systems, and the most valuable part of this article is not the framework itself but the fact that it **turns "why do Butterworth coefficients look like that" into a question you can work out by hand**. All the coefficients of `butter(4, 0.04)` were rebuilt here from the prototype, agreeing to $10^{-13}$. That has two practical consequences.

First, **design no longer depends on a black box**. Facing a filter that behaves strangely, the pole locations tell you which prototype it came from, what cutoff it was designed for, and where the pre-warp bit. The Butterworth's group delay, measured in Article 03 as 29.49 samples at the cutoff falling to 4.57 samples at 45 Hz, is a direct consequence of poles clustered near the unit circle ($|p| = 0.890$ and $0.953$) — predictable at a glance from the pole-zero plot.

Second, **the assumption of a constant offset has a price**. System 1's group delay spans 3.016 samples across 0–500 Hz. In Article 06 it was exactly this non-linearity that prevented a single shift from aligning the QRS perfectly, leaving a 13.9 ms residual localisation error. **Two apparently unrelated problems — frequency response and time alignment — are set by the same pole configuration.**

Pole locations also determine frequency selectivity: poles near the unit circle produce sharp spectral peaks, the shared basis of Butterworth and Chebyshev IIR designs. Worth noting is that System 1's double zero at $z = -1$ makes its low-frequency passband bulge, with $|H|$ peaking at +3.187 dB near 64.70 Hz — **a plain second-order Butterworth low-pass is not "flat to DC"**, because its denominator poles put the DC gain at -20 dB while the peak sits at +3 dB. Real designs therefore add gain normalisation across the biquad cascade, which is what `butter` does in SOS mode.

**The Z-transform and the DFT**: the DFT is the Z-transform sampled at equally spaced points on the unit circle, which is why `freqz` (evaluating $H(z)$ on the circle) yields a filter's frequency response. But for exactly that reason, **when the ROC excludes the unit circle the output of `freqz` has no physical meaning.** System 2's ROC is $|z| > 1.1489$, which excludes the unit circle, so its $|H(e^{j\omega})|$ does not strictly exist — the curve `freqz` prints is only an algebraic substitution. This is why the figures here deliberately plot a frequency response for System 1 only; System 2 gets a pole-zero plot and an impulse response.

**Plotting phase is error-prone, and the danger is that it very often looks fine.** The measured raw-phase jump counts here run 0, 0, 1, 1, 4, 22 for Butterworth orders 1 through 8, and 59 for a 65-tap FIR — following no simple formula and not predictable in advance. **The only reliable practice is to unwrap unconditionally.** A quick check on any plot at hand is to compare `np.angle` against `np.unwrap(np.angle)`: if they coincide, the system happens not to cross (as System 1 does here); if they do not, what you were looking at was an artefact.

---

# Conclusion 結論

本文從 Z 轉換的定義出發，說明收斂域為何決定 DTFT 是否存在與系統是否因果，把極點、零點與重數連到頻率響應上，並以印出 $|p|$ 加 Jury 判據的方式確立穩定性是一個精確的算術條件。三項先前只被「背下來」的內容在此以數值驗證：反 Z 轉換的長除法路徑與留數路徑、極點與狀態空間特徵值的等同、以及 `butter()` 係數的三步來源。讀者現在應能：

1. 由差分方程式係數求出極點與零點，並**以 $|p|$ 與 Jury 判據雙重確認**穩定性。
2. 以長除法與留數法兩條路徑求出因果反 Z 轉換，並解釋為何留數的指數是 $n-1$。
3. 說明 ROC 如何決定 DTFT 是否存在，以及同一有理式配不同 ROC 為何是不同的系統。
4. 由直接形式 II 寫出狀態空間矩陣，並驗證特徵值即極點。
5. 由類比原型、預畸變與雙線性轉換手算 `butter()` 的係數，並解釋為何沒有閉式表達式。
6. 判斷一個相位曲線是否會穿越 $\pm 180^\circ$，並說明為何 `np.unwrap` 是必要的。
7. 辨認重數（多重零點、重複極點）對響應的影響，並在極零點圖上標示重數。

下一篇將進入統計訊號處理領域，介紹自相關、功率譜密度（PSD）以及 Welch 方法等隨機信號分析技術。

Starting from the definition of the Z-transform, this article showed how the ROC decides whether the DTFT exists and whether the system is causal, connected poles, zeros and multiplicities to the frequency response, and established stability as an exact arithmetic condition by printing $|p|$ and cross-checking it against the Jury criterion. Three things previously merely memorised are now verified numerically: the two routes to the inverse Z-transform, the identity of poles with state-space eigenvalues, and the three-step origin of `butter()`'s coefficients. Readers should now be able to:

1. Obtain poles and zeros from difference-equation coefficients and **confirm stability twice**, via $|p|$ and via the Jury criterion.
2. Compute the causal inverse Z-transform by both long division and residues, and explain why the residue exponent is $n-1$.
3. Explain how the ROC decides whether a DTFT exists, and why one rational form with two different ROCs is two different systems.
4. Write the direct-form-II state-space matrix and verify that its eigenvalues are the poles.
5. Compute `butter()`'s coefficients by hand from the analogue prototype, the pre-warp and the bilinear transform, and explain why no closed form exists.
6. Predict whether a phase curve crosses $\pm180^\circ$, and say why `np.unwrap` is necessary.
7. Recognise the effect of multiplicity (multiple zeros, repeated poles) and mark it on a pole-zero plot.

The next article enters statistical signal processing, introducing autocorrelation, the power spectral density, and Welch's method for random-signal analysis.

---

# Appendix 附錄

## 完整程式碼

本章的完整可執行腳本為 `scripts/07_ztransform_demo.py`，產生三張圖：`assets/fig07_polezero.png`、`assets/fig07_freqz.png`、`assets/fig07_impulse.png`。腳本依序印出：兩個系統的零點、極點、模長、增益與穩定性判定；Jury 判據的交叉驗證；兩個系統以 `lfilter`、長除法、留數法三方比對的 $h[0..12]$ 與絕對誤差；兩者的狀態空間矩陣、特徵值與模擬誤差；`butter(4, 20 Hz)` 的三步重建（原型角度、預畸變頻率、雙線性極點、$b$ 與 $a$）與逐項差異；回傳濾波器的 $f_s/2$ 增益、-3 dB 與 -6 dB 頻點、200 Hz 衰減與群延遲；系統 1 的幅度、相位、群延遲與原始相位的跳變次數；以及兩個系統的脈衝響應衰減/增長倍數、包絡比值與其解析上界。修改 `B1/A1`、`B2/A2`、`FS` 或 `ORDER/CUTOFF` 即可重現整組比較。

The complete executable script is `scripts/07_ztransform_demo.py`, producing `assets/fig07_polezero.png`, `assets/fig07_freqz.png` and `assets/fig07_impulse.png`. It prints, in order: both systems' zeros, poles, moduli, gains and stability verdicts; the Jury cross-check; the $h[0..12]$ sequences and absolute errors for both systems compared three ways across `lfilter`, long division and the residues; both state-space matrices with their eigenvalues and simulation errors; the three-step reconstruction of `butter(4, 20 Hz)` (prototype angles, pre-warped frequency, bilinear poles, $b$ and $a$) with itemised differences; the returned filter's gain at DC, its -3 dB and -6 dB frequencies, its attenuation at 200 Hz and its group delay; System 1's magnitude, phase, group delay and raw-phase jump count; and both impulse responses with their decay/growth factors, envelope ratios and analytic bounds. Changing `B1/A1`, `B2/A2`, `FS` or `ORDER/CUTOFF` reproduces the whole comparison.

> **想看本篇三道練習的完整解答？** 三題都有可執行的程式碼、量測結果表格，以及解釋機制（而非只給數字）的段落：[07_solutions.md 練習解答 →](../solutions/07_solutions.md)

> **Looking for the worked solutions to this article's three exercises?** Each has runnable code, the measured numbers, and a section on the mechanism rather than just the value: [the solutions →](../solutions/07_solutions.md)

## 建議練習 Exercises

1. **把雙線性轉換推廣到任意原型，並解釋 Chebyshev 係數的來源。** 以 Chebyshev I 為例：其幅度平方響應為 $|H|^2 = 1/(1 + \varepsilon^2 C_N^2(\Omega/\Omega_c))$，其中 $T_N(x) = \cos(N\arccos x)$ 是 Chebyshev 多項式。取 $N = 4$、$\varepsilon = 0.1$（即 0.1 dB 通帶紋波），用多項式展開求出類比極點，再以本文的預畸變與雙線性轉換得到數位係數，並與 `scipy.signal.cheby1(4, 0.1, 20, fs=1000)` 比對。你應該會看到幾件事：(a) 極點**不再**等角分布於單位圓，而是沿著等橢圓分布——這就是 Chebyshev 濾波器「極點在通過橢圓上」的來源；(b) 分母係數比 Butterworth 大得多（紋波換取停帶衰減）；(c) 通帶內出現紋波而非平坦。最後量測其 -3 dB 點——**注意：Chebyshev 的 $f_c$ 定義為紋波界邊界而非 -3 dB 點**，這與 Butterworth 的約定不同，比較時必須先確認。

   **Generalise the bilinear transform to any prototype and explain Chebyshev's coefficients.** For Chebyshev I, $|H|^2 = 1/(1 + \varepsilon^2 C_N^2(\Omega/\Omega_c))$ with $T_N(x) = \cos(N\arccos x)$. Take $N = 4$ and $\varepsilon = 0.1$ (0.1 dB passband ripple), expand to find the analogue poles, apply the pre-warp and bilinear transform above, and compare against `scipy.signal.cheby1(4, 0.1, 20, fs=1000)`. Three things should emerge: (a) the poles are **no longer** equally spaced around the unit circle but distributed along a passing ellipse — the origin of the "poles lie on an ellipse" statement about Chebyshev filters; (b) the denominator coefficients are much larger (ripple bought at the price of stopband); (c) the passband ripples instead of being flat. Finally measure the -3 dB point — **note that Chebyshev's $f_c$ is defined at the ripple limit, not at -3 dB**, which differs from Butterworth's convention and must be checked before comparing the two.

2. **找出 ROC 決定系統的那個例子。** 取 $H(z) = 1/(1 - 0.5z^{-1})$，分別以 ROC $|z| > 0.5$ 與 $|z| < 0.5$ 計算反 Z 轉換（留數法的指數記得是 $n-1$），並用 `scipy.signal.lfilter` 對照因果版本、用長除法在 $z^{-1}$ 的**負次方**上展開對照反因果版本。你應該會得到 $h[n] = 0.5^n u[n]$ 與 $h[n] = -(-0.5)^n u[-n-1]$。接著畫出兩者的頻率響應（用 ROC 判斷是否存在），並回答：為什麼兩者的極零點圖完全相同、而工程性質（因果性、相位）卻完全不同？最後加上一個 $z = -1$ 的零點（分子變成 $1 + z^{-1}$），觀察反因果版本的響應如何變化，並檢查它是否最小相位。

   **Find the example where the ROC decides the system.** Take $H(z) = 1/(1 - 0.5z^{-1})$ and compute the inverse Z-transform for ROC $|z| > 0.5$ and for ROC $|z| < 0.5$ (remembering the residue exponent is $n-1$), checking the causal version against `scipy.signal.lfilter` and the anti-causal one against a power-series expansion in **negative** powers of $z^{-1}$. You should obtain $h[n] = 0.5^n u[n]$ and $h[n] = -(-0.5)^n u[-n-1]$. Plot both frequency responses (using the ROC to decide whether they exist) and answer why the two pole-zero plots are identical while their engineering properties — causality, phase — are entirely different. Finally add a zero at $z = -1$ (numerator becomes $1 + z^{-1}$), watch how the anti-causal response changes, and check whether it remains minimum phase.

3. **推翻相位穿越次數的「預測式」。** 先用最直覺的猜測：4 階 Butterworth 的相位從 0 走到 $-N\pi$，所以應穿越 $\lfloor (N-1)/2 \rfloor = 1$ 次。然後對 $N = 1, 2, 3, 4, 6, 8$ 各設計一個純 Butterworth 低通（`butter(N, 20, fs=1000)`），用 `freqz` 在 8192 點上算出 $\arg H$，統計相鄰取樣點之間原始相位跳變超過 180° 的次數。你會量到 **0、0、1、1、4、22**——**猜測在 $N \geq 6$ 時失效**。接著用 `group_delay` 畫出 $\tau_g(\omega)$，找出跳變集中發生的頻率區段，並證明該處的 $\tau_g$ 極大（相位在此變化最劇烈，因此同樣的 $\phi$ 掃描量會反覆穿越邊界）。最後改用 FIR：`firwin(65, 20, fs=1000)`（相對次數 $M - N = 64$），統計跳變次數，你會得到 **59** 次而非 $\lfloor 64/2 \rfloor = 32$——同樣是相位非單調造成的。再回到第三篇：`butter(4, 20, fs=1000)` 的群延遲為 21.35 / 29.49 / 4.57 samples 於 5 / 20 / 45 Hz，請解釋為何這三個數字無法由「$-d\phi/d\omega$ 的平均值」直接算出，以及第六篇 ECG 的 13.9 ms 殘餘定位誤差為何正是這個非線性的後果。

   **Refute the "formula" for the number of phase crossings.** Start from the most natural guess: a 4th-order Butterworth's phase sweeps from 0 to $-N\pi$, so it should cross $\lfloor (N-1)/2 \rfloor = 1$ time. Then design pure Butterworth low-passes of orders $N = 1, 2, 3, 4, 6, 8$ (`butter(N, 20, fs=1000)`), evaluate $\arg H$ on 8192 points with `freqz`, and count adjacent sample pairs whose phase jumps by more than 180°. You will measure **0, 0, 1, 1, 4, 22** — **the guess fails from $N \geq 6$ onwards.** Next plot $\tau_g(\omega)$ with `group_delay`, locate the band where the jumps concentrate, and show that $\tau_g$ is extreme there (the phase changes most steeply, so the same total sweep crosses the boundary repeatedly). Finally switch to an FIR, `firwin(65, 20, fs=1000)` with relative degree $M - N = 64$, and count: you get **59**, not $\lfloor 64/2 \rfloor = 32$, again because the phase is non-monotone. Return to Article 03: the Butterworth's group delay is 21.35 / 29.49 / 4.57 samples at 5 / 20 / 45 Hz; explain why these three numbers cannot be obtained from an "average of $-d\phi/d\omega$", and why the 13.9 ms residual localisation error of Article 06's ECG is a consequence of exactly this non-linearity.

4. **Generalise the bilinear transform to any prototype and explain Chebyshev's coefficients.** For Chebyshev I, $|H|^2 = 1/(1 + \varepsilon^2 C_N^2(\Omega/\Omega_c))$ with $T_N(x) = \cos(N\arccos x)$. Take $N = 4$ and $\varepsilon = 0.1$ (0.1 dB passband ripple), expand to find the analogue poles, apply the pre-warp and bilinear transform above, and compare against `scipy.signal.cheby1(4, 0.1, 20, fs=1000)`. Three things should emerge: (a) the poles are **no longer** equally spaced around the unit circle but distributed along a passing ellipse — the origin of the "poles lie on an ellipse" statement about Chebyshev filters; (b) the denominator coefficients are much larger (ripple bought at the price of stopband); (c) the passband ripples instead of being flat. Finally measure the -3 dB point — **note that Chebyshev's $f_c$ is defined at the ripple limit, not at -3 dB**, which differs from Butterworth's convention and must be checked before comparing the two.
5. **Find the example where the ROC decides the system.** Take $H(z) = 1/(1 - 0.5z^{-1})$ and compute the inverse Z-transform for ROC $|z| > 0.5$ and for ROC $|z| < 0.5$ (remembering the residue exponent is $n-1$), checking the causal version against `scipy.signal.lfilter` and the anti-causal one against a power-series expansion in **negative** powers of $z^{-1}$. You should obtain $h[n] = 0.5^n u[n]$ and $h[n] = -(-0.5)^n u[-n-1]$. Plot both frequency responses (using the ROC to decide whether they exist) and answer why the two pole-zero plots are identical while their engineering properties — causality, phase — are entirely different. Finally add a zero at $z = -1$ (numerator becomes $1 + z^{-1}$), watch how the anti-causal response changes, and check whether it remains minimum phase.
6. **Refute the "formula" for the number of phase crossings.** Start from the most natural guess: a 4th-order Butterworth's phase sweeps from 0 to $-N\pi$, so it should cross $\lfloor (N-1)/2 \rfloor = 1$ time. Then design pure Butterworth low-passes of orders $N = 1, 2, 3, 4, 6, 8$ (`butter(N, 20, fs=1000)`), evaluate $\arg H$ on 8192 points with `freqz`, and count adjacent sample pairs whose phase jumps by more than 180°. You will measure **0, 0, 1, 1, 4, 22** — **the guess fails from $N \geq 6$ onwards.** Next plot $\tau_g(\omega)$ with `group_delay`, locate the band where the jumps concentrate, and show that $\tau_g$ is extreme there (the phase changes most steeply, so the same total sweep crosses the boundary repeatedly). Finally switch to an FIR, `firwin(65, 20, fs=1000)` with relative degree $M - N = 64$, and count: you get **59**, not $\lfloor 64/2 \rfloor = 32$, again because the phase is non-monotone. Return to Article 03: the Butterworth's group delay is 21.35 / 29.49 / 4.57 samples at 5 / 20 / 45 Hz; explain why these three numbers cannot be obtained from an "average of $-d\phi/d\omega$", and why the 13.9 ms residual localisation error of Article 06's ECG is a consequence of exactly this non-linearity.

## 參考文獻 References

- Oppenheim, A. V., Schafer, R. W., & Buck, J. R. *Discrete-Time Signal Processing*. Prentice Hall, 1999. (Chapters 2, 3 and 6: difference equations, the Z-transform, ROC and stability)
- Proakis, J. G. & Manolakis, D. G. *Digital Signal Processing: Principles, Algorithms, and Applications*. Pearson, 2006. (Chapter 3: the Z-transform applied to LTI systems; Chapter 7: the bilinear transform)
- Kuo, T. & Raj, F. *Digital Filter Design*. Wiley-IEEE Press, 2012. (Butterworth and Chebyshev prototypes, and the frequency pre-warp)
- S. K. Mitra, *Digital Signal Processing: A Computer-Based Approach*. McGraw-Hill, 2005. (State-space realisations, direct form II, controllability and observability)
- SciPy Signal Documentation. https://docs.scipy.org/doc/scipy/reference/signal.html (`tf2zpk`, `zpk2tf`, `freqz`, `group_delay`, `lfilter`, `butter`)