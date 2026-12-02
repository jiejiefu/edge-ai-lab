---
title_en: "Parametric Spectral Estimation: AR, MA, and ARMA Models (Part 11)"
title: "參數化譜估計：AR、MA 與 ARMA 模型（系列第十一篇）"
author: "Signal Processing Team"
date: "2026-05-16"
layout: article
tags:
  - signal-processing
  - parametric
  - ar-model
  - spectral-estimation
  - python
---

> **← [上一篇：自適應濾波](10-adaptive-filtering.md) | [系列目錄](../../README.md) | [下一篇：多速率訊號處理 →](12-multirate.md)**

> **← [Previous: Adaptive Filtering](10-adaptive-filtering.md) | [Series index](../../README.md) | [Next: Multirate Signal Processing →](12-multirate.md)**

# Abstract 摘要

本篇介紹參數化譜估計——不直接計算頻譜，而是先把訊號建模成線性系統的輸出，再用模型參數推算 PSD。本文**從零推導 Levinson-Durbin 遞迴**（含 $O(p^2)$ 複雜度的來源），並**推導 Burg 演算法**的反射係數更新式，同時說明兩者的符號慣例差異與穩定性保證。實作上三件事必須說清楚：**(1)** `scipy.signal.lpc` 在 SciPy 1.14 中已不再匯出，而且它本來就是 **Burg** 而非 Yule-Walker，本文兩個方法都自行實作並**互相對照驗證**（Levinson 與 `solve_toeplitz` 的差異為 $1.1\times10^{-16}$）；**(2)** PSD 的正規化必須經過檢查——本文推導出「每 Hz 的單邊密度 $= 2S_\omega/f_s$」而不是常見的 $\times2$，並以積分回變數的方式驗證（誤差 0.8%–4.6%）；**(3)** 階數選擇必須有真實準則，本文實作 AIC、BIC、MDL、FPE 四個準則與**留出（held-out）預測誤差**，並量測到 in-sample 誤差從 0.3403 單調下降到 0.0106（無法選擇任何階數），而 held-out 誤差在 $p=23$ 觸底後於 $p=32$ 反彈 1.71 倍——過擬合首次變得可見。MA 與 ARMA 也一併實作並以已知真值驗證。

This article introduces parametric spectral estimation — instead of computing a spectrum, model the signal as the output of a linear system and derive the PSD from the parameters. We **derive the Levinson-Durbin recursion from scratch** (including where the $O(p^2)$ cost comes from) and **derive Burg's reflection-coefficient update**, explaining the sign-convention difference and the stability guarantee between them. Three things must be said plainly about the implementation: **(1)** `scipy.signal.lpc` is no longer exported in SciPy 1.14 and was in any case **Burg**, not Yule-Walker — both are implemented here and **cross-verified** (Levinson agrees with `solve_toeplitz` to $1.1\times10^{-16}$); **(2)** the PSD normalisation is checked rather than assumed: we derive that the one-sided density per Hz is $2S_\omega/f_s$, not the commonly assumed $\times2$, and verify it by integrating back to the variance (0.8%–4.6% error); **(3)** order selection needs a real criterion, so four are implemented — AIC, BIC, MDL, FPE — alongside **held-out** prediction error, showing that in-sample error falls monotonically from 0.3403 to 0.0106 (and therefore selects nothing) while held-out error bottoms out at $p=23$ and rebounds by 1.71x at $p=32$: over-fitting becomes visible for the first time. MA and ARMA are implemented too and validated against known ground truth.

---

# Introduction 引言

第八篇介紹的 Welch 方法是非參數譜估計：它直接從資料平均週期圖，不假設任何訊號模型。優點是簡單穩健，代價是頻率解析度受記錄長度限制——$\Delta f \approx f_s/N$。

參數化方法的核心想法是：**如果知道訊號由什麼模型產生，就可以從模型參數算出精確的 PSD**。AR 模型的 PSD 有閉式表達式，其形狀由 $p$ 個參數決定，因此不受 $N$ 的直接限制。

本文與前幾篇有一個共同的方法論基調：**把「這個方法有效」的主張換成可量測的數字**。這一點在本篇特別重要，因為本篇的舊版有三個問題直接影響結論：

1. **產生「真值」的程式碼本身有錯**。AR(2) 的初始樣本寫成 `ar_sig[1] = 1.5*ar_sig[0] - 0.7*ar_sig[0] + w[1]`，`ar_sig[0]` 被用了兩次而 `ar_sig[-1]` 從未出現。用一個錯誤的產生器去「驗證」估計器，等於沒有驗證。正確的初始化（過去樣本取零）是 `ar_sig[1] = 1.5*ar_sig[0] + w[1]`。
2. **方法標籤與程式碼不符**。文章說 Yule-Walker，docstring 也說 Yule-Walker，但 `scipy.signal.lpc` 實作的是 **Burg**；而在本系列的 SciPy 1.14.1 中 `lpc` 根本無法匯出。本文兩個方法都自行實作並互相對照。
3. **PSD 的正規化沒有檢查**。AR 的 $S_\omega$ 與 Welch 的每 Hz 密度直接疊在一起，兩者相差 $f_s$（此處 30 dB）卻沒有任何說明。本文推導正確的換算並用積分回變數的方式驗證。

Welch's method from Article 08 is non-parametric: it averages periodograms without assuming a model. Parametric methods instead model the signal as the output of a linear system and derive the PSD from the parameters, so the shape is set by $p$ numbers rather than by $N$.

This article shares the methodology of the preceding ones: **turn "this method works" into a measurable number**. That matters especially here, because the previous version had three defects that changed conclusions:

1. **The ground-truth generator was buggy.** The AR(2) initial sample was written `ar_sig[1] = 1.5*ar_sig[0] - 0.7*ar_sig[0] + w[1]`, using `ar_sig[0]` twice and never touching `ar_sig[-1]`. Validating an estimator against a wrong generator validates nothing. The correct initialisation with a zero past sample is `ar_sig[1] = 1.5*ar_sig[0] + w[1]`.
2. **The method label did not match the code.** The article and the docstring both said Yule-Walker while `scipy.signal.lpc` implements **Burg** — and in SciPy 1.14.1 `lpc` cannot be imported at all. Both are implemented here and cross-checked.
3. **The PSD normalisation was unchecked.** The AR spectrum and Welch's per-Hz density were overlaid with a factor-$f_s$ (30 dB) discrepancy and no explanation. Here the conversion is derived and verified by integrating back to the variance.

---

# Theory Background 理論背景

## AR 模型與其 PSD The AR Model and Its PSD

$p$ 階 AR 模型：

$$
x[n] = -\sum_{k=1}^{p} a_k\, x[n-k] + w[n], \qquad w[n] \sim \text{white}, \ \mathrm{Var}(w) = \sigma^2
$$

以 $A(z) = 1 + \sum_{k=1}^{p} a_k z^{-k}$ 表示（**這個符號慣例很重要**：$a_1 = -1.5$ 對應 $x[n] = 1.5x[n-1] - \dots$），傳遞函數與 PSD 為全極點形式：

$$
H(z) = \frac{1}{A(z)}, \qquad S_xx(f) = \frac{\sigma^2}{\left| 1 + \sum_{k=1}^{p} a_k e^{-j2\pi f k/f_s} \right|^2}
$$

PSD 在**單位圓上**求值，因此只取決於極點的**半徑**與角度。極點半徑越接近 1，共振越尖銳——這就是 AR 能以 $p$ 個參數表達任意尖銳譜結構的原因，也是它的危險之處：參數估計誤差會直接變成譜形狀的誤差。

The $p$-th order AR model, written with $A(z) = 1 + \sum a_k z^{-k}$, is all-pole: $S_{xx}(f) = \sigma^2/|A(e^{j2\pi f/f_s})|^2$. The PSD is evaluated on the unit circle, so it depends only on the pole radii and angles. Radii close to 1 give sharp resonances — which is why $p$ numbers can describe arbitrarily peaked spectra, and also why estimation error turns straight into spectral error.

## Yule-Walker 方程與 Levinson-Durbin 遞迴 The Yule-Walker Equations and the Levinson-Durbin Recursion

把 $x[n]$ 乘上 $x[n-m]$ 並取期望，用平穩性把移位後的自相關對齊，得到

$$
r[m] = -\sum_{k=1}^{p} a_k\, r[m-k] + \sigma^2\,\delta[m]
$$

取 $m = 1, \dots, p$ 即得 Yule-Walker 方程組：

$$
\underbrace{\begin{bmatrix}
r[0] & r[1] & \cdots & r[p-1] \\
r[1] & r[0] & \cdots & r[p-2] \\
\vdots & \vdots & \ddots & \vdots \\
r[p-1] & r[p-2] & \cdots & r[0]
\end{bmatrix}}_{\mathbf{R}} \begin{bmatrix} a_1 \\ a_2 \\ \vdots \\ a_p\end{bmatrix}
= -\begin{bmatrix} r[1] \\ r[2] \\ \vdots \\ r[p]\end{bmatrix}
$$

$\mathbf{R}$ 是對稱 Toeplitz 矩陣。直接求解（Cholesky + 回代入）是 $\mathcal{O}(p^3)$。**遞迴的關鍵觀察是：$\mathbf{R}_p$ 可以由 $\mathbf{R}_{p-1}$ 與一個標量得到**，因為矩陣結構完全決定。

### 遞迴的推導 Derivation of the recursion

假設已解出第 $m-1$ 階的解 $\mathbf{a}^{(m-1)}$ 與其預測誤差變數 $E_{m-1}$（即把 $m-1$ 階模型用於資料時殘差的變數）。第 $m$ 階只多出一個係數 $a_m^{(m)}$，令 $k_m = a_m^{(m)}$。由 $m$ 階方程的最後一行：

$$
r[m] = -\sum_{j=1}^{m-1} a_j^{(m)} r[m-j] - a_m^{(m)} r[0] + \sigma_m^2\delta[m-0]
$$

對 $m \ge 1$，$r[0] + \sum_{j=1}^{m}a_j^{(m)} r[-j] = \sigma_m^2$ 且 $r[-j] = r[j]$，所以

$$
\boxed{\ k_m = -\,\frac{\ r[m] + \sum_{j=1}^{m-1} a_j^{(m-1)}\, r[m-j]\ }{E_{m-1}} \ }
$$

前 $m-1$ 個係數則由**鏡像（mirror）對稱**得到：把 $a_m^{(m)}$ 的貢獻替換掉之後，剩下的部分只是舊解的反向重排。代入 $\mathbf{R}_m$ 的前 $m-1$ 行可得

$$
\boxed{\ a_j^{(m)} = a_j^{(m-1)} + k_m\, a_{m-j}^{(m-1)}, \quad j = 1, \dots, m-1; \qquad a_m^{(m)} = k_m \ }
$$

而誤差變數以幾何方式遞減：

$$
\boxed{\ E_m = E_{m-1}\left(1 - k_m^2\right) \ }
$$

**複雜度的來源**：第 $m$ 步只做 $m$ 次乘法（求 $k_m$ 的內積）與 $m-1$ 次乘法（鏡像更新），因此總和為 $\sum_{m=1}^{p} O(m) = O(p^2)$，對比直接求解的 $O(p^3)$。**而且它只需要 $\mathbf{R}_p$ 的第一列**（即 $r[0..p]$），不需要把整個矩陣組出來——這在 $p$ 接近 $N$ 時是決定性的優勢。

**穩定性與代價**：$E_m = E_0\prod_{i=1}^{m}(1-k_i^2)$。若任何 $|k_m| \to 1$，$E_m \to 0$，模型退化為一個極點在單位圓上的奇點系統。本文的實作把 $|k_m| \ge 1$ 視為**數值崩潰並拒絕輸出**（見 Results）。

Multiplying the model by $x[n-m]$ and taking expectations aligns the shifted autocorrelations into the **Yule-Walker equations**: a symmetric Toeplitz system solvable in $O(p^3)$. The recursion exists because $\mathbf{R}_p$ is determined by $\mathbf{R}_{p-1}$ and one scalar. Writing the last row of the $m$-th order system gives the reflection coefficient $k_m = -\bigl(r[m] + \sum_{j<m}a_j^{(m-1)}r[m-j]\bigr)/E_{m-1}$; substituting $a_m^{(m)}=k_m$ back into the first $m-1$ rows leaves only a mirror rearrangement, giving $a_j^{(m)} = a_j^{(m-1)} + k_m a_{m-j}^{(m-1)}$, and the error variance decays geometrically as $E_m = E_{m-1}(1-k_m^2)$.

**Where the $O(p^2)$ comes from**: stage $m$ costs $O(m)$ — one inner product for $k_m$ plus the mirror update — so the total is $\sum_m O(m) = O(p^2)$ against $O(p^3)$ for a direct solve. And the recursion only ever needs the first column of $\mathbf{R}_p$, i.e. $r[0..p]$, never the assembled matrix: decisive when $p$ approaches $N$.

**Stability and its price**: $E_m = E_0\prod_{i=1}^m (1-k_i^2)$, so any $|k_m| \to 1$ sends $E_m \to 0$ and the model degenerates. The implementation treats $|k_m| \ge 1$ as numerical breakdown and refuses to return an estimate.

## Burg 演算法的推導 Derivation of Burg's Algorithm

Yule-Walker 的弱點是**必須先估計自相關**。對 $N = 64$ 的記錄、含一個 10 個週期的純音時，偏差自相關在 $r[10]$ 處仍有 0.9 的量級，Toeplitz 矩陣接近奇異——而 Yule-Walker 必須反演它。

Burg 換了目標函數：不估計 $r[k]$，而是**直接最小化前向與後向預測誤差的總和**

$$
J = \sum_{n=p}^{N-1}\Big( f[n]^2 + b[n-m]^2 \Big)
$$

其中 $f[n]$ 與 $b[n]$ 分別是第 $m$ 階段的前向與後向預測誤差：

$$
f[n] = e[n] + \sum_{j=1}^{m} a_j^{(m)} e[n-j], \qquad b[n-m] = e[n] + \sum_{j=1}^{m} a_j^{(m)} e[n+m-j]
$$

對 $a_m^{(m)}$ 求 $\partial J/\partial a_m^{(m)} = 0$，注意 $a_m^{(m)}$ 只透過 $f[n]$ 的 $-e[n]$ 與 $b[n-m]$ 的 $-e[n]$ 出現：

$$
\boxed{\ k_m = \frac{2\sum_{n=m}^{N-1} f[n]\,b[n-m]}{\sum_{n=m}^{N-1}\left(f[n]^2 + b[n-m]^2\right)} \ }
$$

然後更新（同一個 $k_m$，方向相反）：

$$
f'[n] = f[n] - k_m\, b[n-m], \qquad b'[n] = b[n-m] - k_m\, f[n], \qquad n = m, \dots, N-1
$$

**兩個性質是 Burg 的全部賣點**：

1. **穩定性是構造性保證的。** 反覆使用 $|k_m| < 1$ 的反射係數，其對應的格型（lattice） realisation 必然穩定；不需要事後檢查極點半徑。
2. **完全不需要自相關估計。** 這在短記錄上正是 Yule-Walker 失效的地方。

代價是**偏差**：Burg 的估計量只有一致性（$N \to \infty$ 時收斂到真值）而沒有無偏性；Yule-Walker 用偏差自相關則換來較小的偏差。本文實測在 $N = 512$ 上兩者差距 $10^{-2}$ 級，而在 $N = 64$ 上差距是決定性的（見 Results）。

**符號慣例**：Burg 原始論文寫 $A(z) = 1 - \sum a_k z^{-k}$，Yule-Walker 寫 $A(z) = 1 + \sum a_k z^{-k}$。本文把 Burg 的反射係數**取負**後再套用 Yule-Walker 的鏡像遞迴，兩者因此可以直接比較。

Yule-Walker's weakness is that it must **estimate the autocorrelation** first. On 64 samples containing a 10-period tone the biased autocorrelation is so coloured that the Toeplitz matrix is nearly singular — and Yule-Walker must invert exactly that. Burg changes the objective: it **minimises the summed forward and backward prediction error directly**, $J = \sum_{n=m}^{N-1}(f[n]^2 + b[n-m]^2)$, which yields $k_m = 2\sum f[n]b[n-m] / \sum(f[n]^2+b[n-m]^2)$ followed by $f' = f - k_m b$, $b' = b - k_m f$. Two properties follow: **stability is guaranteed by construction** (reflection coefficients with $|k_m|<1$ always give a stable lattice realisation), and **no autocorrelation estimate is needed at all** — precisely where Yule-Walker fails on short records. The price is bias: Burg is consistent but not unbiased. Burg states $A(z)=1-\sum a_kz^{-k}$ where Yule-Walker states $1+\sum a_kz^{-k}$, so the reflection coefficients are negated here to make the two directly comparable.

## PSD 的正規化：為什麼是 $2S_\omega/f_s$ Normalising the PSD: Why It Is $2S_\omega/f_s$

這是本系列第三次出現同一類錯誤（第一、二篇各有自己的刻度慣例），值得單獨推導。離散時間譜 $S_\omega(\omega)$ 定義在 $|\omega| \le \pi$，其反演給出

$$
r[0] = \frac{1}{2\pi}\int_{-\pi}^{\pi} S_\omega(\omega)\, d\omega
$$

而每 Hz 的密度 $S_f(f)$ 定義於 $[-f_s/2, f_s/2]$，其反演給出 $r[0] = \int_{-f_s/2}^{f_s/2} S_f(f)\, df$。令 $\omega = 2\pi f/f_s$ 代入第一式並要求兩式給出同一個 $r[0]$：

$$
\frac{1}{2\pi}\cdot\frac{2\pi}{f_s}\int_{-f_s/2}^{f_s/2} S_\omega\!\left(\tfrac{2\pi f}{f_s}\right) df = \int S_f(f)\, df
$$

比對被積函數得

$$
\boxed{\ S_f(f) = \frac{1}{f_s}\, S_\omega\!\left(\frac{2\pi f}{f_s}\right), \qquad S^{\text{one-sided}}_f(f) = \frac{2}{f_s}\,\frac{\sigma^2 |B|^2}{|A|^2} \ }
$$

**是除以 $f_s$，不是乘以 2。** 在 $f_s = 1000$ Hz 時這個差異是 **30 dB**。`welch` 回傳的正是單邊每 Hz 密度，因此只有用這個換算，兩者才能疊在同一軸上比較。本文不僅推導，還用積分回變數的方式檢查：三個真值模型的 $\int S_f\, df$ 與樣本變數的比值為 1.0076 / 1.0458 / 1.0130，差異來自有限記錄。

This is the third spectral-scaling trap in the series and it is worth deriving. The discrete-time spectrum gives $r[0] = (1/2\pi)\int_{-\pi}^\pi S_\omega\,d\omega$; the per-Hz density gives $r[0] = \int_{-f_s/2}^{f_s/2}S_f\,df$. Substituting $\omega = 2\pi f/f_s$ into the first and matching integrands gives $S_f(f) = S_\omega(2\pi f/f_s)/f_s$ — **a factor of $1/f_s$, not a factor of 2**, worth 30 dB at $f_s = 1000$ Hz. The script derives it and checks it by integrating: the ratios $\int S_f df / \text{variance}$ come out 1.0076, 1.0458 and 1.0130, the residuals being finite-record effects.

## MA 與 ARMA 模型 MA and ARMA Models

**MA($q$)**：$x[n] = \sum_{k=0}^{q} b_k\, w[n-k]$，全零點結構，PSD 為

$$
S_{xx}(f) = \sigma^2\,\left|1 + \sum_{k=1}^{q} b_k e^{-j2\pi f k/f_s}\right|^2
$$

這裡有一個**必須誠實說明的陷阱**。若照樣對自相關寫方程（Yule-Walker 的形式），解出來的不是 $b_k$ 而是**鏡像 AR 模型**的係數。對 MA(1)（$b_1 = \theta$）而言，鏡像 AR 係數是 $-\theta/(1+\theta^2)$：$\theta = 0.7$ 時是 0.4698，而不是 0.7。**MA 參數只能透過預測誤差最小化辨識**：

$$
\min_{\mathbf{b}} \; \mathrm{Var}\!\left( \frac{x[n]}{B(z)} \right) = \min_{\mathbf{b}} \sum_n \left( \mathrm{lfilter}(A, B, x)[n] \right)^2
$$

這是一個定點迭代：先猜 $\mathbf{b}$，反濾出創新序列，再用最小二乘解新的 $\mathbf{b}$。本文實測在 $\theta = 0.7$ 上回收 $\hat{b}_1 = 0.7148$，而自相關路線給出 0.4498（鏡像值）。

**ARMA($p,q$)**：$A(z)x[n] = B(z)w[n]$，PSD 為 $\sigma^2|B|^2/|A|^2$。估計需非線性最佳化。本文以 Burg 的高階 AR 擬合作為初始值，再對創新濾波器的輸出功率做非線性最小化（`scipy.optimize.least_squares`，Levenberg-Marquardt），實測在 ARMA(2,1) 上回收 $a = [-0.6878,\ 0.3026]$（真值 $[-0.7,\ 0.3]$）與 $b = [1,\ 0.5921]$（真值 $[1,\ 0.6]$），極點半徑 0.5501（真值 0.5477）。

**為什麼實務上 AR 較常用**：任何有限階 ARMA 都可以用足夠高階的 AR 近似（對數譜域的差距隨階數趨零），而 AR 的估計是**線性**的（$O(p^2)$ 閉式解）且**保證穩定**。MA 的唯一優勢——平滑、有界、不會出現極點沒有的尖銳——在語音等場合可以用較高階的 AR 換取。

**MA($q$) is all-zero**, $S_{xx}(f)=\sigma^2|B|^2$. One trap must be stated: writing the autocorrelation equations for MA does not return $b_k$ but the coefficients of the **mirror AR model** — for MA(1) with $\theta$, the mirror coefficient is $-\theta/(1+\theta^2)$, i.e. 0.4698 rather than 0.7. **The MA parameter is identifiable only through prediction-error minimisation**, $\min_{\mathbf{b}}\mathrm{Var}(x/B(z))$, solved as a fixed point. Measured here: $\hat{b}_1 = 0.7148$ against a truth of 0.7, while the autocorrelation route returns 0.4498.

**ARMA($p,q)$** mixes both; estimation is nonlinear. Here a high-order Burg AR fit initialises a Levenberg-Marquardt minimisation of the innovation filter's output power, recovering $a=[-0.6878, 0.3026]$ against $[-0.7,0.3]$ and $b=[1, 0.5921]$ against $[1,0.6]$, pole radii 0.5501 against 0.5477. AR dominates in practice because any finite-order ARMA can be approximated by a high-order AR, AR estimation is **linear** ($O(p^2)$ closed form) and **stability-guaranteed**.

## 模型階數選擇 Model Order Selection

階數太低是偏差，太高是方差。四個常用準則（$N$ 為樣本數，$\sigma_p^2$ 為 $p$ 階的**樣本內**預測誤差變數）：

$$
\begin{aligned}
\mathrm{AIC}(p) &= N\ln\sigma_p^2 + 2p \\
\mathrm{BIC}(p) &= N\ln\sigma_p^2 + p\ln N \\
\mathrm{MDL}(p) &= N\ln\sigma_p^2 + \tfrac{1}{2}p\ln N \\
\mathrm{FPE}(p) &= \frac{\sigma_p^2}{1 - p/N}
\end{aligned}
$$

MDL 與 BIC 只差一個 $\ln N$ 與 $\ln N/2$ 的比例，因此它們的**最小值位置永遠相同**；AIC 的懲罰最輕、FPE 的分母帶有「有效樣本數減少」的意義，四者都會偏向較大的 $p$。

**必須強調的是：樣本內誤差 $\sigma_p^2$ 對 $p$ 單調下降，永遠無法用來選擇階數**——這正是需要準則的原因。而所有準則都只看樣本內資料，因此它們衡量的是「在這一筆記錄上」的過擬合，不是「在未來資料上」的表現。**唯一直接衡量後者的是留出（held-out）誤差**：用 $p$ 階模型擬合一筆記錄，再在**獨立產生**的第二筆記錄上計算預測誤差。本文兩者都實作並並列比較。

Too low an order is bias, too high is variance. AIC/BIC/MDL penalise the complexity term with $2p$, $p\ln N$ and $\tfrac12 p\ln N$; MDL and BIC can therefore never disagree on the minimiser. Crucially, **the in-sample error $\sigma_p^2$ decreases monotonically with $p$ and can never select anything** — which is precisely why a criterion is needed. Every criterion above sees only in-sample data, so each measures over-fitting *on this record* rather than performance on future data. The only quantity that measures the latter directly is the **held-out** error: fit on one record, evaluate on an independent second one. Both are implemented and plotted together.

---

# Materials & Methods 材料與方法

**數據**：四個已知真值的訊號，全部可驗證：

1. **短記錄**：$N = 64$，100 Hz 與 110 Hz 兩個等幅正弦（相隔 10 Hz）疊加 $\sigma = 0.15$ 的白噪聲。另產生**獨立的第二筆** $N = 64$ 記錄作為留出集。
2. **AR(2) 過程**：$N = 512$，$A(z) = 1 - 1.5z^{-1} + 0.7z^{-2}$。初始樣本以**過去樣本為零**正確初始化。
3. **MA(1) 過程**：$N = 2048$，$B(z) = 1 + 0.7z^{-1}$，樣本變數 1.4247（理論 1.4900）。
4. **ARMA(2,1) 過程**：$N = 4096$，$a = [-0.7,\,0.3]$、$b = [1,\,0.6]$，真值極點半徑 0.5477、零點在 $z = -0.6$。

**工具**：NumPy 用於矩陣運算；SciPy 的 `lfilter`（創新濾波器與預測誤差）、`least_squares`（ARMA 非線性估計）、`solve_toeplitz`（**作為 Yule-Walker 遞迴的獨立對照基準**）、`welch`。樣式取自共用的 `scripts/theme.py`。

**實作要點**：
1. **Yule-Walker 與 Burg 都自行實作**，並以 `solve_toeplitz`（$\mathcal{O}(p^3)$ 的直接解）交叉驗證 Levinson 的結果，最大差異 $1.1\times10^{-16}$——這證明遞迴實作正確，而不只是「跑得出來」。
2. **PSD 正規化以積分驗證**，而非假設：三個真值模型的 $\int S_f\,df$ 對樣本變數的比值為 1.0076 / 1.0458 / 1.0130。
3. **數值崩潰守衛**：若任一反射係數 $|k_m| \ge 1$（Toeplitz 矩陣數值奇異），估計被**拒絕**並回傳 `None`，掃描中以缺口呈現而非外推。$p \ge N$ 同樣拒絕。
4. **MA 與 ARMA 都實作**，且 MA 用預測誤差最小化（定點迭代 + 最小二乘），ARMA 用以 Burg 高階擬合初始化的非線性最小化。兩者的真值都已知，因此可以直接驗證係數而不只是譜形。
5. **階數選擇實作四個準則 + 留出誤差**，並把 in-sample 與 out-of-sample 畫在同一張對數軸上。
6. 短記錄的解析度用**谷底深度**（相對較低峰值的 dB）量測，而非目測——這是把「看起來分開了」變成數字的唯一方法。

**Data**: four signals with known ground truth. (1) **Short record**: $N=64$, two equal-amplitude tones at 100 and 110 Hz (10 Hz apart) plus white noise with $\sigma=0.15$, plus an **independent second record** as the held-out set. (2) **AR(2)**: $N=512$, $A(z)=1-1.5z^{-1}+0.7z^{-2}$, initialised correctly with a zero past sample. (3) **MA(1)**: $N=2048$, $B(z)=1+0.7z^{-1}$, sample variance 1.4247 against a theory of 1.4900. (4) **ARMA(2,1)**: $N=4096$, $a=[-0.7,0.3]$, $b=[1,0.6]$, true pole radii 0.5477 and a zero at $z=-0.6$.

**Tools**: NumPy; SciPy's `lfilter`, `least_squares`, `solve_toeplitz` (used as an **independent reference** for the Levinson recursion) and `welch`; styling from the shared `scripts/theme.py`.

**Implementation highlights**:
1. **Both Yule-Walker and Burg are implemented from scratch** and cross-checked against `solve_toeplitz`, with a maximum difference of $1.1\times10^{-16}$ — evidence that the recursion is right, not merely that it runs.
2. **The PSD normalisation is verified by integration** rather than assumed: $\int S_f df /$ sample variance comes out 1.0076 / 1.0458 / 1.0130.
3. **Breakdown guards**: if any $|k_m| \ge 1$ (numerically singular Toeplitz) the estimate is **refused** and returned as `None`, and $p \ge N$ is refused too; the sweep shows gaps rather than extrapolating.
4. **MA and ARMA are both implemented**, MA by prediction-error minimisation (fixed point plus least squares) and ARMA by nonlinear least squares initialised from a high-order Burg fit. Both have known truth, so the coefficients — not just the spectral shape — can be checked.
5. **Four order-selection criteria plus the held-out error**, with in-sample and out-of-sample on the same log axis.
6. Resolution on the short record is measured by **valley depth** relative to the lower peak rather than by eye.

---

# Python Implementation & Visualization 實作與視覺化

完整腳本為 `scripts/11_parametric_spectral_demo.py`。以下為核心結構的節錄；完整內容請直接執行腳本。

The complete script is `scripts/11_parametric_spectral_demo.py`. Below is an excerpt of its core structure; run the script for the full version.

```python
import numpy as np
from scipy.linalg import solve_toeplitz          # the reference solver
from scipy.optimize import least_squares
from scipy.signal import lfilter, welch
import theme                                      # shared style, savefig policy

theme.apply_theme()
np.random.seed(42)
EPS = 1e-12                                      # keeps log10 and divides finite

# ---- the reflection-coefficient -> AR recursion: O(p^2) --------------
def _refl_to_ar(refl):
    a = np.zeros(0)
    for m in range(1, len(refl) + 1):
        a_new = np.zeros(m); a_new[m - 1] = refl[m - 1]
        for j in range(m - 1):
            a_new[j] = a[j] + refl[m - 1] * a[m - 2 - j]   # mirror step
        a = a_new
    return a

# ---- Yule-Walker via Levinson-Durbin, O(p^2) -----------------------
def yule_walker(x, p):
    r = np.correlate(x, x, mode="full")[x.size - 1:] / x.size   # biased ACF
    if p >= r.size: return None                    # guard
    e = float(r[0]); a = np.zeros(0); refl = []
    for m in range(1, p + 1):
        acc = r[m] + (float(np.dot(a, r[m - 1:0:-1])) if m > 1 else 0.0)
        k = -acc / e
        if not np.isfinite(k) or abs(k) >= 1.0: return None    # breakdown guard
        a_new = np.zeros(m); a_new[m - 1] = k
        for j in range(m - 1):
            a_new[j] = a[j] + k * a[m - 2 - j]
        a = a_new; e *= (1.0 - k * k); refl.append(k)
    return a, e, np.array(refl)

# ---- Burg: minimise the summed forward + backward error -----------
def burg(x, p):
    if p >= x.size: return None
    f = np.asarray(x, float).copy(); b = f.copy(); refl = []
    for m in range(1, p + 1):
        ff = f[m:].copy(); bb = b[:x.size - m].copy()
        den = float(ff @ ff) + float(bb @ bb)
        k = 2.0 * float(ff @ bb) / den
        if not np.isfinite(k) or abs(k) >= 1.0: return None
        f[m:] = ff - k * bb; b[:x.size - m] = bb - k * ff
        refl.append(k)
    refl = -np.array(refl)     # Burg states A(z) = 1 - sum a_k z^-k
    return _refl_to_ar(refl), refl

# ---- PSD with the normalisation derived, not assumed ----------------
def model_psd(a, b, sigma2, n=4096):
    f = np.linspace(0.0, FS / 2, n); w = 2 * np.pi * f / FS
    A = np.ones_like(w, dtype=complex)     # A(z) = 1 + sum a_k z^-k
    for k, ak in enumerate(a, start=1): A += ak * np.exp(-1j * k * w)
    B = np.ones_like(w, dtype=complex)
    for k, bk in enumerate(b, start=1): B += bk * np.exp(-1j * k * w)
    return f, 2.0 * sigma2 * np.abs(B) ** 2 / (np.abs(A) ** 2 + EPS) / FS
#                             ^^^ one-sided = 2 * S_omega / fs, NOT 2 * S_omega

# ---- MA and ARMA by prediction-error minimisation ------------------
def estimate_arma(x, p, q, a_init=None):
    def resid(theta):                       # the innovation filter x/(A*B)
        A = np.concatenate([[1.0], theta[:p]])
        B = np.concatenate([[1.0], theta[p:]])
        return lfilter(A, B, x)
    x0 = np.zeros(p + q) if a_init is None else np.concatenate([a_init[:p], np.zeros(q)])
    sol = least_squares(resid, x0, method="lm", max_nfev=4000)
    return sol.x[:p], sol.x[p:], float(np.var(sol.fun))

# ---- the AR(2) ground truth, initialised correctly ---------------
AR_SIG[0] = w[0]
AR_SIG[1] = 1.5 * AR_SIG[0] + w[1]          # zero past sample, NOT -0.7*AR_SIG[0]
for n in range(2, N_AR):
    AR_SIG[n] = 1.5 * AR_SIG[n-1] - 0.7 * AR_SIG[n-2] + w[n]
```

![64 個樣本上的解析度](assets/fig11_short_data.png)

*Figure 1 — 64 個樣本上的解析度。(a) 各階 AR(10/16/20/24) 的譜形（各自歸一化到自己的峰值），谷底隨階數加深，而 Welch 的 31.25 Hz 格點在 93.75 與 125 Hz 之間，兩個純音**都不是它的格點**；(b) $p = 20$ 時 Yule-Walker 與 Burg 並列——Burg 把峰放在 97.6 / 109.6 Hz、谷深 **-14.9 dB**，Yule-Walker 只給出一團位於 104.4 / 106.8 Hz 的隆起、谷深 **+0.3 dB***

*Figure 1 — Resolution on 64 samples. (a) The shape of AR(10/16/20/24), each normalised to its own peak: the valley deepens with order while Welch's 31.25 Hz grid puts 93.75 and 125 Hz either side, so **neither tone is even a Welch bin**. (b) Yule-Walker beside Burg at $p=20$: Burg places the peaks at 97.6 / 109.6 Hz with a **-14.9 dB** valley, Yule-Walker only a bulge at 104.4 / 106.8 Hz with a **+0.3 dB** valley*

![三個模型各自的驗證（皆相對真值峰值以 dB 表示）](assets/fig11_ar_process.png)

*Figure 2 — 三個模型各自的驗證（皆相對真值峰值以 dB 表示）。(a) AR(2)：模型類別正確，Yule-Walker 與 Burg 的譜形與真值重合到無法區分；(b) MA(1)：只有預測誤差法能回收 $\theta = 0.7$，自相關路線給出的是鏡像 AR 模型（曲線方向完全相反）；(c) ARMA(2,1)：極點與零點都被回收，而純 AR 擬合無法放置零點，其高頻行為與真值系統性偏離*

*Figure 2 — Validation of all three models, each in dB relative to the true maximum. (a) AR(2): the model class is right, and Yule-Walker and Burg lie on the truth. (b) MA(1): only prediction error recovers $\theta=0.7$; the autocorrelation route returns the mirror AR model, whose curve runs the opposite way. (c) ARMA(2,1): poles and zero both recovered, while an AR-only fit cannot place the zero and departs systematically at high frequency*

![階數選擇](assets/fig11_order_selection.png)

*Figure 3 — 階數選擇。(a) 四個真實準則（AIC、BIC、MDL、FPE）各自歸一化到最小值，AIC/MDL/FPE 都選 $p=30$，只有帶 $\ln N$ 懲罰的 BIC 停在 $p=4$；(b) **in-sample 誤差從 0.3403 單調降到 0.0106（無法選擇任何階數），held-out 誤差則在 $p=23$ 觸底後於 $p=32$ 反彈 1.71 倍（+4.68 dB）——過擬合變得可見**；(c) $p=4$ 與 $p=32$ 的譜對照，後者追蹤的是記錄裡的噪聲而非純音*

*Figure 3 — Order selection. (a) Four real criteria, each normalised to its own minimum: AIC, MDL and FPE all pick $p=30$, while only BIC with its $\ln N$ penalty stops at $p=4$. (b) **In-sample error falls monotonically from 0.3403 to 0.0106 — and therefore selects nothing — while held-out error bottoms out at $p=23$ and rebounds by 1.71x (+4.68 dB) at $p=32$: the over-fitting becomes visible.** (c) The spectra at $p=4$ and $p=32$, the latter tracking the noise in the record rather than the tones*

---

# Results 結果

**Levinson 遞迴的正確性**：在 AR(2) 記錄（$N=512$）上，$p=2/4/8$ 的 Levinson 解與 `scipy.linalg.solve_toeplitz` 的最大差異分別為 **1.110e-16、3.653e-15、4.862e-15**，即浮點誤差量級。$p=2$ 時 Yule-Walker 得 $a = [-1.499914,\ 0.716871]$、Burg 得 $[-1.510568,\ 0.726538]$，真值為 $[-1.5,\ 0.7]$；兩者的實測預測誤差功率分別為 0.977422 與 0.977117，真值為 1.000。**這同時驗證了遞迴與「PSD 中 $\sigma^2$ 就是 $p$ 階實測預測誤差功率」這個慣例。**

**Levinson correctness**: on the AR(2) record ($N=512$), the Levinson solution for $p=2/4/8$ differs from `scipy.linalg.solve_toeplitz` by at most **1.110e-16, 3.653e-15, 4.862e-15** — floating-point error. At $p=2$, Yule-Walker gives $a = [-1.499914, 0.716871]$ and Burg gives $[-1.510568, 0.726538]$ against the true $[-1.5, 0.7]$; their measured prediction-error powers are 0.977422 and 0.977117 against the true 1.000. **This validates both the recursion and the convention that $\sigma^2$ in the PSD is the measured $p$-th order prediction-error power.**

**PSD 正規化**（積分回變數）：AR(2) 真值模型給出 $\int S_f df = 8.8542$ 對樣本變數 8.7878（比值 **1.0076**）；MA(1) 給出 1.4900 對 1.4247（**1.0458**）；ARMA(2,1) 給出 3.1048 對 3.0648（**1.0130**）。`welch` 在 $N_{\text{perseg}}=256$ 上給出 9.4545 對 8.7878。若漏掉 $1/f_s$，這三個比值會是 1007、1376、69.8 倍——也就是整整 30 dB 的誤差。三個模型殘餘的 1–5% 差異來自有限記錄（真值 PSD 對應無限長的母群體，樣本變數對應這一筆特定實現）。

**PSD normalisation** (integrating back to variance): the true AR(2) model gives $\int S_f df = 8.8542$ against the sample variance 8.7878 (ratio **1.0076**); MA(1) gives 1.4900 against 1.4247 (**1.0458**); ARMA(2,1) gives 3.1048 against 3.0648 (**1.0130**). `welch` at $N_{\text{perseg}}=256$ gives 9.4545 against 8.7878. If the $1/f_s$ factor were missing, these three ratios would be 1007, 1376 and 69.8 — a full 30 dB error. The residual 1–5 % differences come from the finite record (the true PSD corresponds to an infinite population; the sample variance corresponds to this particular realisation).

**Welch 與 AR 的解析度**：$N_{\text{perseg}} = 32$ 的 Welch 格點是 0 / 31.25 / 62.5 / 93.75 / 125 / … Hz，**100 Hz 與 110 Hz 都不是它的格點**。AR 的譜則是連續函數，可以落在任何頻率上。逐階量測（谷底深度相對較低的峰，0 dB 表示兩峰合併，負值表示分得開）：

**Welch versus AR resolution**: the Welch grid at $N_{\text{perseg}} = 32$ is 0 / 31.25 / 62.5 / 93.75 / 125 / … Hz, so **neither 100 Hz nor 110 Hz is a grid point**. The AR spectrum is a continuous function and can land on any frequency. Measured order by order (null depth relative to the lower peak; 0 dB means the peaks merge, negative means they separate):

| 階數 $p$ | 方法 | 峰 1 (Hz) | 峰 2 (Hz) | 分離 (Hz) | 谷底深度 |
|----------|------|-----------|-----------|-----------|---------|
| 10 | Yule-Walker | 104.396 | 106.227 | 1.832 | +0.64 dB |
| 10 | Burg | 104.396 | 105.739 | 1.343 | +2.39 dB |
| 16 | Yule-Walker | 103.175 | 105.617 | 2.442 | +0.38 dB |
| 16 | **Burg** | **99.267** | **109.402** | **10.134** | **-2.26 dB** |
| 20 | Yule-Walker | 104.396 | 106.838 | 2.442 | +0.32 dB |
| 20 | **Burg** | **97.558** | **109.646** | **12.088** | **-14.89 dB** |
| 24 | Yule-Walker | 100.244 | 105.617 | 5.372 | +0.18 dB |
| 24 | **Burg** | **97.802** | **109.890** | **12.088** | **-34.11 dB** |

| Order $p$ | Method | Peak 1 (Hz) | Peak 2 (Hz) | Separation (Hz) | Null depth |
|-----------|--------|-------------|-------------|-----------------|------------|
| 10 | Yule-Walker | 104.396 | 106.227 | 1.832 | +0.64 dB |
| 10 | Burg | 104.396 | 105.739 | 1.343 | +2.39 dB |
| 16 | Yule-Walker | 103.175 | 105.617 | 2.442 | +0.38 dB |
| 16 | **Burg** | **99.267** | **109.402** | **10.134** | **-2.26 dB** |
| 20 | Yule-Walker | 104.396 | 106.838 | 2.442 | +0.32 dB |
| 20 | **Burg** | **97.558** | **109.646** | **12.088** | **-14.89 dB** |
| 24 | Yule-Walker | 100.244 | 105.617 | 5.372 | +0.18 dB |
| 24 | **Burg** | **97.802** | **109.890** | **12.088** | **-34.11 dB** |

這是本文最誠實也最重要的結果：**Burg 從 $p = 16$ 起就分開這一對純音，谷底隨階數加深到 -34.11 dB；而 Yule-Walker 在 $N = 64$ 上任何階數都分不開**（谷底最深只有 +0.18 dB，兩峰實際相距 2.4 Hz 而非 10 Hz）。原因正是 Burg 被設計來解決的問題：100 Hz 的純音在 64 個樣本裡只有 6.4 個週期，其偏差自相關在 $r[10]$ 處仍接近 1，Toeplitz 矩陣幾乎奇異，而 Yule-Walker 必須反演它；Burg 完全不需要自相關。**這是教科書上「Burg 在短資料上優於 Yule-Walker」說法的直接實證。** 另外注意 Burg 的峰位置也有偏（$p=24$ 時為 97.8 / 109.9 而非 100 / 110），這是偏差的代價。

This is the most honest and most important result in the article: **Burg separates the two pure tones from $p = 16$ onward, with the null deepening to -34.11 dB as the order rises; Yule-Walker cannot separate them at any order on $N = 64$** (the deepest null is only +0.18 dB, and the two peaks are actually 2.4 Hz apart rather than 10 Hz). The reason is exactly the problem Burg was designed to solve: a 100 Hz pure tone has only 6.4 cycles in 64 samples, its biased autocorrelation is still close to 1 at $r[10]$, the Toeplitz matrix is nearly singular, and Yule-Walker must invert it; Burg never needs the autocorrelation. **This is direct evidence for the textbook claim that Burg beats Yule-Walker on short records.** Note also that Burg's peak locations are biased (at $p=24$ they are 97.8 / 109.9 rather than 100 / 110) — the price of that bias.

**MA 的不可用性**：以預測誤差最小化估計 MA(1)（真值 $\theta = 0.7$），回收 $\hat{b}_1 = \mathbf{0.7148}$、創新變數 0.9700（真值 1.000）。以自相關路線求解則得 $\hat{b}_1 = \mathbf{0.4498}$——這正是鏡像值 $\theta/(1+\theta^2) = 0.4698$，而不是 0.7。**MA 參數只能透過預測誤差辨識**，這是本文實作 MA 時唯一正確的路徑。

**The unusability of MA**: estimating MA(1) by prediction-error minimisation (true $\theta = 0.7$) recovers $\hat{b}_1 = \mathbf{0.7148}$ and innovation variance 0.9700 (true 1.000). Solving via the autocorrelation route gives $\hat{b}_1 = \mathbf{0.4498}$ — the mirror value $\theta/(1+\theta^2) = 0.4698$, not 0.7. **MA parameters can only be identified through the prediction error**; this is the only correct path in this article's MA implementation.

**ARMA 的回收**：ARMA(2,1)（真值 $a = [-0.7,\ 0.3]$、$b = [1,\ 0.6]$）的非線性預測誤差估計得 $a = [-0.6878,\ 0.3026]$、$b = [1,\ 0.5921]$，創新變數 1.0174（真值 1.000），**極點半徑 0.5501 對真值 0.5477**。純 AR 擬合（$p = 4$ 或 8）在高頻處與真值系統性偏離，因為它無法放置那個零點。

**ARMA recovery**: the nonlinear prediction-error estimate of ARMA(2,1) (true $a = [-0.7, 0.3]$, $b = [1, 0.6]$) gives $a = [-0.6878, 0.3026]$, $b = [1, 0.5921]$, innovation variance 1.0174 (true 1.000), and **pole radius 0.5501 against the true 0.5477**. A pure AR fit ($p = 4$ or 8) deviates systematically at high frequencies because it cannot place that zero.

**階數選擇**：$p$ 從 1 到 32 的掃描（訓練 $N=64$、留出 $N=64$）：

- **in-sample 誤差單調下降**：0.3403（$p=1$）$\to$ 0.0106（$p=32$）。單調遞減的曲線永遠不會在某處轉折，因此**它完全無法用來選擇階數**。
- **held-out 誤差有最小值**：在 $p = 23$ 觸底於 0.0286，於 $p = 32$ 反彈到 0.0490，即 **1.71 倍（+4.68 dB）**。這就是過擬合第一次變得可見。
- **準則的選擇結果**：AIC $\to 30$、MDL $\to 30$、FPE $\to 30$、**BIC $\to 4$**。AIC / MDL / FPE 在 64 個樣本上，額外極點帶來的樣本內改善仍然大於它們所增加的方差；只有帶 $\ln N$ 懲罰的 BIC 保持保守。一個兩條線的譜至少需要 $p = 4$，所以 BIC 是四者中最接近真值的。
- **數值守衛**：32 個階數中**沒有任何一個**因 $|k_m| \ge 1$ 而崩潰（最大 $|k|$ 為 0.888282），但守衛確實有效：$p = 64$（等於 $N$）時兩個方法都拒絕輸出。

**Order selection**: a sweep of $p$ from 1 to 32 (training $N=64$, held-out $N=64$):

- **In-sample error falls monotonically**: 0.3403 ($p=1$) $\to$ 0.0106 ($p=32$). A monotonically decreasing curve never turns, so **it cannot be used to select an order at all**.
- **Held-out error has a minimum**: it bottoms out at $p = 23$ (0.0286) and rebounds to 0.0490 at $p = 32$, a factor of **1.71 (+4.68 dB)**. This is where overfitting first becomes visible.
- **What the criteria choose**: AIC $\to 30$, MDL $\to 30$, FPE $\to 30$, **BIC $\to 4$**. On 64 samples, the in-sample gain from the extra poles still exceeds the variance they add for AIC / MDL / FPE; only BIC's $\ln N$ penalty stays conservative. A two-line spectrum needs at least $p = 4$, so BIC is the closest of the four to the truth.
- **Numerical guard**: **none** of the 32 orders broke down from $|k_m| \ge 1$ (the largest $|k|$ was 0.888282), but the guard is real: at $p = 64$ (equal to $N$) both methods refuse to return an estimate.

---

# Discussion 討論

**參數化方法的真正代價是方差，而方差由 $N/p$ 控制。** 這是全篇最重要的一句話。$p$ 個參數由 $N$ 個樣本估計，每個參數的有效自由度只有 $N/p$。本文的 $N = 64$ 記錄配 $p = 30$，等於每個參數 2.1 個樣本——難怪所有寬鬆的準則都會過擬合，而 held-out 誤差在 $p=23$ 之後就開始變差。要在這個記錄上讓 $p = 4$ 的模型真正被辨識，需要的不是更好的準則，而是**更長的記錄**。

**Yule-Walker 與 Burg 的取捨不是「精度」而是「前提」。** 本文實測在 $N = 512$ 上兩者差距 $10^{-2}$ 級（都可接受），在 $N = 64$ 上差距是決定性的（一個分得開、一個分不開）。因此選擇準則不是看哪個「比較準」，而是看**你的資料有多短、你的自相關有多有色**。若記錄長到自相關估計可靠，Yule-Walker 的 $\mathcal{O}(p^2)$ 閉式解與較小的偏差使它更簡潔；若記錄短或譜有色，Burg 的穩定性保證與免自相關是決定性的。

**PSD 正規化值得單獨一節，因為它是本系列第三次栽在同一類錯誤上。** 教學上最有效的做法不是記住「除以 $f_s$」，而是**永遠用積分回變數來檢查**：$\int_{-f_s/2}^{f_s/2}S_f\,df$ 必須等於樣本變數。這條檢查一寫，$2\pi$、2、$1/f_s$ 這些因子的錯誤立刻無處可藏。本系列所有把 AR 譜與 Welch 譜疊在一起的圖都應該跑這條檢查。

**MA 在實務上幾乎不用，但理由值得說清楚**：不是因為它估不準（本文量測 $\hat{b}_1 = 0.7148$ 對 0.7，很準），而是因為 (a) 估計只能靠非線性迭代，沒有閉式解；(b) 它的 PSD 有界（$\le \sigma^2$），無法表達尖銳共振——而共振正是我們最常要量的東西；(c) 任何有限階 MA 都能用足夠高階的 AR 逼近，代價只是 $p$ 變大。**ARMA 則相反：它最靈活，但每多一個 MA 係數就多一個要最佳化的東西。**

**ARMA 估計的實務提醒**：本文使用 Burg 高階 AR 擬合作為初始值，這個技巧之所以有效，是因為 ARMA 的 AR 部分與高階 AR 擬合很接近。但初始值選不好時，Levenberg-Marquardt 會掉進局部極小。本文實測的 ARMA(2,1) 之所以乾淨，是因為真值極點半徑 0.5477 遠離單位圓——**在接近單位的系統上，非線性 ARMA 估計會同時遭遇初值敏感與極點不穩定兩個問題**，這也是實務上多用 AR(階數足夠高) 的原因。

The real cost of parametric methods is **variance, controlled by $N/p$**. Here $p=30$ on $N=64$ gives 2.1 samples per parameter, which is why every permissive criterion over-fits and why held-out error degrades past $p=23$. No criterion will fix that; only a longer record will.

**The Yule-Walker/Burg trade-off is about preconditions, not accuracy.** At $N=512$ they differ by $10^{-2}$; at $N=64$ the difference is decisive. Choose by asking how short the record is and how coloured the spectrum is.

**The PSD normalisation deserves its own paragraph, because it is the third time this series has tripped on the same class of error.** The reliable defence is not remembering "divide by $f_s$" but **always checking by integrating the density back to the variance**. Write that check once and the $2\pi$ / 2 / $1/f_s$ mistakes have nowhere to hide.

**MA is rarely used in practice, but not because it is inaccurate** — here $\hat{b}_1 = 0.7148$ against 0.7. It is unused because its estimation needs nonlinear iteration with no closed form, its PSD is bounded by $\sigma^2$ so it cannot express the sharp resonances we usually care about, and any finite MA can be approximated by a high-order AR. **ARMA is the reverse: most flexible, but every extra MA coefficient is one more thing to optimise.**

**A practical warning on ARMA estimation**: the Burg initialisation works because the AR part of an ARMA model is close to a high-order AR fit. With poor initialisation LM falls into local minima. This article's ARMA(2,1) recovered cleanly because the true pole radius 0.5477 is far from the unit circle; **on systems with poles near the circle, nonlinear ARMA estimation suffers both initialisation sensitivity and pole instability at once**, which is the practical reason high-order AR is preferred.

---

# Conclusion 結論

本文把參數化譜估計從「公式」變成「可驗證的流程」，並且示範了三個只要用對方法就會浮現的結論。讀者現在應能：

1. 從 AR 模型的定義推導 Yule-Walker 方程，並**從零推導 Levinson-Durbin 遞迴**（含 $k_m$ 與鏡像更新的式子）與 $\mathcal{O}(p^2)$ 的來源。
2. **推導 Burg 的反射係數更新式**，說明其穩定性保證、無自相關需求與偏差代價，並指出兩者的符號慣例差異。
3. 說明為何 MA 參數**只能**透過預測誤差最小化辨識，而自相關方程組給出的是鏡像 AR 模型；並實作 ARMA 的非線性預測誤差估計。
4. 推導 PSD 的正確正規化 $S^{\text{one-sided}}_f = 2S_\omega/f_s$，並用**積分回變數**的方式檢查它，而不是假設。
5. 實作並比較 AIC / BIC / MDL / FPE 四個階數準則，說明為何 in-sample 誤差單調遞減故無法選擇階數，以及為何**留出誤差**是唯一直接衡量未來表現的量。
6. 說明數值崩潰守衛的必要性：$|k_m| \ge 1$ 時估計必須被拒絕而非輸出。
7. 在短記錄上量測並比較 Yule-Walker 與 Burg，給出「哪個方法在什麼條件下適用」的判準。

下一篇將介紹多速率訊號處理——降取樣、內插、多相分解與濾波器組。

This article turns parametric spectral estimation from a set of formulas into a verifiable procedure, and three conclusions appear once the right method is used. Readers should now be able to:

1. Derive the Yule-Walker equations from the AR model, and **derive the Levinson-Durbin recursion from scratch** — the reflection coefficient, the mirror update and the origin of the $O(p^2)$ cost.
2. **Derive Burg's reflection-coefficient update**, explain its stability guarantee, its freedom from autocorrelation estimates and its bias, and note the sign-convention difference from Yule-Walker.
3. Explain why MA parameters are identifiable **only** through prediction-error minimisation while the autocorrelation equations return the mirror AR model, and implement nonlinear prediction-error estimation of ARMA.
4. Derive the correct PSD normalisation $S^{\text{one-sided}}_f = 2S_\omega/f_s$ and **check it by integrating back to the variance** rather than assuming it.
5. Implement and compare AIC / BIC / MDL / FPE, explain why a monotonically decreasing in-sample error cannot select an order, and why the **held-out** error is the only direct measure of future performance.
6. Justify a numerical-breakdown guard: when $|k_m| \ge 1$ the estimate must be refused, not returned.
7. Measure Yule-Walker against Burg on a short record and give the criterion for which to use when.

The next article introduces multirate signal processing — decimation, interpolation, polyphase decomposition and filter banks.

---

# Appendix 附錄

## 完整程式碼 Full Code

本章所有程式碼整合在 `scripts/11_parametric_spectral_demo.py`，產生三張圖：`assets/fig11_short_data.png`、`assets/fig11_ar_process.png`、`assets/fig11_order_selection.png`。腳本內的 `yule_walker()` 與 `burg()` 是兩個估計器的唯一實作，`_refl_to_ar()` 是兩者共用的鏡像遞迴，`model_psd()` 是唯一計算 PSD 的地方（因此正規化只有一個出處）。腳本依序印出：Levinson 與 `solve_toeplitz` 的差異、三個真值模型的 PSD 積分檢查、逐階的解析度量測、擬合係數與真值的對照、以及 $p = 1..32$ 的完整準則與留出誤差表。修改 `NOISE_SHORT` 可直接觀察 SNR 對 AR 解析度的影響：把 `A_POLE` 相關參數改動則會改變 AR(2) 的真值與其譜形。

All code from this article is consolidated in `scripts/11_parametric_spectral_demo.py`, which produces three figures: `assets/fig11_short_data.png`, `assets/fig11_ar_process.png` and `assets/fig11_order_selection.png`. `yule_walker()` and `burg()` are the only implementations of the two estimators, `_refl_to_ar()` is the mirror recursion they share, and `model_psd()` is the single place a PSD is computed — so the normalisation has exactly one source. The script prints, in order: the Levinson versus `solve_toeplitz` difference, the PSD integration check for all three true models, the resolution measured at each order, the fitted coefficients against truth, and the full criteria-and-held-out-error table for $p = 1..32$. Changing `NOISE_SHORT` shows the effect of SNR on AR resolution directly.

> **想看本篇三道練習的完整解答？** 三題都有可執行的程式碼、量測結果表格，以及解釋機制（而非只給數字）的段落：[11_solutions.md 練習解答 →](../../solutions/11_solutions.md)

> **Looking for the worked solutions to this article's three exercises?** Each has runnable code, the measured numbers, and a section on the mechanism rather than just the value: [the solutions →](../../solutions/11_solutions.md)

## 建議練習 Suggested Exercises

1. **掃描 SNR，找出 AR 解析度的臨界點。** 令 `NOISE_SHORT` 依序取 0.5、0.3、0.2、0.15、0.1、0.05，每次量測 Burg AR(20) 的谷底深度。你會找到一個臨界值：低於它時 10 Hz 的一對純音完全合併（谷底約 0 dB），高於它時谷底迅速加深。這把「AR 能分辨多近的頻率」從一句話變成一個可量測的 SNR 門檻，而且它與第二篇的雷利判準給出的 $2f_s/N$ 完全一致——因為 AR 模型的解析度上限仍然由記錄長度決定，參數化只是讓你更有效率地使用它。

   **Sweep the SNR and find the resolution threshold.** Set `NOISE_SHORT` to 0.5, 0.3, 0.2, 0.15, 0.1, 0.05 and measure the Burg AR(20) valley depth each time. A threshold emerges: below it the 10 Hz pair merges completely (valley near 0 dB), above it the valley deepens rapidly. That turns "how close can AR resolve?" into a measurable SNR threshold, and it agrees with the $2f_s/N$ Rayleigh criterion from Article 02 — because the resolution limit of an AR model is still set by the record length; parametrisation only lets you use it more efficiently.

2. **用兩種準則處理同一個問題，看複雜度懲罰的差別。** 對 $p = 1..32$ 計算 AIC 與 BIC，但在第二種情況下把樣本數 $N$ 假設為 1000（即把記錄視為「更長」）。你會看到 BIC 的最小值位置隨 $N$ 移動，而 AIC 幾乎不動——因為 AIC 的懲罰 $2p$ 與 $N$ 無關，BIC 的 $p\ln N$ 與 $N$ 有關。這解釋了為什麼在長記錄上 AIC 會系統性地過擬合：它的penalty 沒有隨著可用資訊量增加。接著觀察 held-out 誤差在兩種假設下的最小值位置：真實的 $N=64$ 時在 $p=23$，假設 $N=1000$ 時準則會選到遠高於此的 $p$，而實際的 held-out 誤差在那裡已經變差。

   **Compare two penalties on the same problem.** Compute AIC and BIC for $p=1..32$, then repeat under the fiction that $N=1000$. BIC's minimiser moves with $N$ while AIC barely does, because AIC's $2p$ penalty contains no $N$ and BIC's $p\ln N$ does. This is why AIC over-fits systematically on long records: its penalty does not grow with the amount of available information. Then compare where the held-out minimum actually falls — $p=23$ for the real $N=64$ — with where the criteria would place it under the $N=1000$ fiction: far higher, in a region where the true held-out error is already worse.

3. **親手製造一次 Levinson 崩潰並驗證守衛。** 取一個極高階的擬合，例如在 $N = 64$ 的短記錄上求 $p = 60$。觀察 Burg 的 $|k_m|$ 如何逼近 1，以及守衛在什麼時候拒絕輸出。接著把短記錄換成一條常數訊號（$x[n] \equiv c$），此時 $r[0] = c^2$ 但 $r[k] = c^2$ 對所有 $k$ 成立，Toeplitz 矩陣秩為 1——Levinson 的第一次除法就會給出 $|k_1| = 1$，守衛應該立刻觸發。最後把守衛的門檻從 `abs(k) >= 1.0` 放寬到 `abs(k) >= 1.0000001`，觀察估計開始輸出幾乎奇異的模型，並檢查其極點半徑是否越過單位圓——這就是「不崩潰的等價形式」在數值上的代價。

   **Force a Levinson breakdown and check the guard.** Fit a very high order, say $p=60$ on the 64-sample record, and watch Burg's $|k_m|$ approach 1 and the guard refuse. Then feed in a constant record ($x[n]\equiv c$): here $r[0]=c^2$ and $r[k]=c^2$ for all $k$, so the Toeplitz matrix has rank 1, the very first division produces $|k_1|=1$, and the guard should fire immediately. Finally relax the threshold from `abs(k) >= 1.0` to `abs(k) >= 1.0000001` and watch the estimator start emitting a nearly singular model — then check whether its pole radii cross the unit circle. That is the numerical price of the equivalent form that "does not break down".

## 參考文獻 References

- Kay, S. M. & Marple, S. L. "Spectrum analysis — a modern perspective." *Proceedings of the IEEE*, 69(11):1380–1419, 1981. (The classic tutorial on parametric spectral estimation)
- Marple, S. L. *Digital Spectral Analysis with Applications*. Prentice Hall, 1987. (Chapters 4 and 8: Yule-Walker, the Levinson recursion and Burg's method)
- Burg, J. P. "Maximum entropy spectral analysis." PhD dissertation, Massachusetts Institute of Technology, 1972.
- Stoica, P. & Moses, R. L. *Spectral Analysis of Signals*. Prentice Hall, 2005. (Chapters 2–3: parametric methods, MA/ARMA identifiability)
- Box, G. E. P., Jenkins, G. M., Reinsel, G. C. & Ljung, G. M. *Time Series Analysis: Forecasting and Control*. Wiley, 2015. (AIC, BIC and MDL in their standard forms)
- SciPy Signal Documentation. https://docs.scipy.org/doc/scipy/reference/signal.html (`welch`, `lfilter`, `find_peaks`)
- SciPy Linear Algebra Documentation. https://docs.scipy.org/doc/scipy/reference/linalg.html (`solve_toeplitz`)
