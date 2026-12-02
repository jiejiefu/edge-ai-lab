---
title_en: "Adaptive Filtering: LMS and RLS Algorithms (Part 10)"
title: "自適應濾波：LMS 與 RLS 演算法（系列第十篇）"
author: "Signal Processing Team"
date: "2026-05-16"
layout: article
tags:
  - signal-processing
  - adaptive-filtering
  - lms
  - rls
  - python
---

> **← [上一篇：FIR 濾波器設計方法](09-fir-design.md) | [系列目錄](../../README.md) | [下一篇：參數化譜估計 →](11-parametric-spectral.md)**

> **← [Previous: FIR Filter Design Methods](09-fir-design.md) | [Series index](../../README.md) | [Next: Parametric Spectral Estimation →](11-parametric-spectral.md)**

# Abstract 摘要

本篇介紹自適應濾波，並從**最陡下降法**出發完整推導 LMS、NLMS 與 RLS 三個演算法。理論部分給出代價函數 $J(\mathbf{w}) = E[d^2] - 2\mathbf{w}^T\mathbf{r} + \mathbf{w}^T\mathbf{R}\mathbf{w}$ 的梯度、LMS 的瞬時梯度估計、**失調量（misadjustment）方程** $\mathcal{M} = \frac{\mu\,\mathrm{tr}(\mathbf{R})}{2 - \mu\lambda_{\max}}$ 及其極限形式，並說明 RLS 的**數值穩定性陷阱**（遺忘因子、$\mathbf{P}$ 的對稱性、Joseph 形式）——這是文獻常略過而實務上最常咬人的部分。實作部分刻意做三件與常見示範不同的事：輸入改為**有色 AR(1) 過程**（$\kappa = 15.96$，而白噪聲只有 1.17），因為白噪聲是 LMS 的最佳情況、無法展示任何東西；繪在對數軸上的量是**指數加權 MSE**而非未平均的 $e[n]^2$（後者的 max/median 比達 25–31 倍，其峰值量的是量測噪聲而不是演算法）；步長掃描**跨越穩定性邊界**（$2/\lambda_{\max} = 0.3387$），證明教科書近似 $2/(M\sigma_x^2) = 0.2126$ 會讓你做出「 名義上穩定、實際上不能用」的濾波器。實測結果：RLS 在 65 個樣本內收斂，NLMS 105，LMS 821。

This article introduces adaptive filtering and derives LMS, NLMS and RLS from **steepest descent**. The theory gives the gradient of the cost $J(\mathbf{w}) = E[d^2] - 2\mathbf{w}^T\mathbf{r} + \mathbf{w}^T\mathbf{R}\mathbf{w}$, LMS's instantaneous gradient estimate, the **misadjustment equation** $\mathcal{M} = \mu\,\mathrm{tr}(\mathbf{R})/(2-\mu\lambda_{\max})$ with its limit forms, and the **numerical-stability traps** of RLS (forgetting factor, symmetry of $\mathbf{P}$, the Joseph form) — the part the literature usually skips and that bites hardest in practice. The implementation deliberately does three things a typical demonstration does not: the input is a **coloured AR(1) process** ($\kappa = 15.96$ against 1.17 for white noise), because white noise is the best possible case for LMS and demonstrates nothing; the quantity on the log axis is an **exponentially weighted MSE**, not the unaveraged $e[n]^2$ (whose max/median ratio is 25-31x, so its peak measures the measurement noise rather than the algorithm); and the step-size sweep **crosses the stability boundary** ($2/\lambda_{\max} = 0.3387$), showing that the textbook approximation $2/(M\sigma_x^2) = 0.2126$ yields a filter that is nominally stable and practically useless. Measured: RLS settles in 65 samples, NLMS in 105, LMS in 821.

---

# Introduction 引言

前九篇文章中的濾波器都是「靜態」的——係數一旦設計完成就不再改變。這在信號統計特性已知且穩定的情況下足夠。然而在許多實際場景中，信號或噪聲的特性會隨時間變化：通信信道的衰落、語音信號的非平穩性、心電圖中的工頻干擾漂移。在這些場景中，濾波器必須能「自我調整」。

自適應濾波器透過一個回饋迴路不斷更新係數：計算輸出誤差 → 根據誤差調整係數 → 用新係數處理下一個樣本。這個過程在每個樣本時刻重複，使濾波器能追蹤信號變化。

本文與本系列其他文章有一個方法論上的差異：**它先檢驗別人常做的示範是否真的展示了它宣稱的東西**。文獻與教科書中處理 LMS/NLMS/RLS 比較的標準示範有兩個結構性問題，本文逐一修正並說明原因：

1. **用白噪聲當輸入。** 白噪聲的相關矩陣特徵值全部相等（$\kappa = 1$），這是 plain LMS 的**最佳**情況。教科書說 RLS 比 LMS 快，理由正是輸入相關矩陣病態；用白噪聲去示範這件事，等於把要證明的東西拿掉。本文的輸入是 AR(1) 有色過程，$\kappa = 15.96$。
2. **把未平均的 $e[n]^2$ 稱為 MSE 並畫在對數軸上。** $e[n]^2 = [d[n] - \mathbf{w}^T\mathbf{x}[n]]^2$ 是**瞬時平方誤差**，不是均方；即使訊號在統計上平穩，單一 $|e|$ 仍服從 Rice 分佈，$\max/\text{median}$ 比值本文實測為 25–31 倍。本文改用時間常數 100 樣本的**指數加權 MSE**，並把量測噪聲的地板 $\sigma_v^2 = 10^{-4}$（-40.0 dB）畫成參考線——地板之上的超出量就是**失調量**。

The filters in the first nine articles were all static: once designed, the coefficients never changed. That is sufficient when signal statistics are known and stationary, but not for channel fading, non-stationary speech, or drifting power-line interference in ECG.

An adaptive filter updates its coefficients through a feedback loop: compute the output error, adjust the coefficients from the error, process the next sample with the new coefficients.

This article differs from the rest of the series in one methodological respect: **it checks whether the standard demonstration actually demonstrates what it claims.** Two structural problems are corrected here:

1. **White noise as input.** White noise has an isotropic correlation matrix ($\kappa = 1$), the *best* case for plain LMS. The textbook reason RLS beats LMS is that the correlation matrix is ill-conditioned; demonstrating it with white noise removes the very thing being demonstrated. Here the input is an AR(1) coloured process with $\kappa = 15.96$.
2. **Calling the unaveraged $e[n]^2$ an "MSE" and plotting it on a log axis.** $e[n]^2$ is the *instantaneous squared error*, not a mean square; even for a stationary error, $|e|$ is Rice-distributed and the $\max/\text{median}$ ratio measures 25-31x here. This article uses an exponentially weighted MSE with a 100-sample time constant and draws the measurement-noise floor $\sigma_v^2 = 10^{-4}$ (-40.0 dB) as a reference; the excess above the floor is the **misadjustment**.

---

# Theory Background 理論背景

## 自適應濾波器的基本結構 The Basic Structure

$M$ 階自適應 FIR 由兩個部分組成：

1. **可調 FIR 濾波結構**：$y[n] = \mathbf{w}^T[n]\,\mathbf{x}[n]$，其中 $\mathbf{x}[n] = [x[n], x[n-1], \dots, x[n-M+1]]^T$，$\mathbf{w}[n] \in \mathbb{R}^M$。
2. **更新規則**：由誤差 $e[n] = d[n] - y[n]$ 決定 $\mathbf{w}[n+1]$。

所有自適應演算法都可視為**最小化某個代價函數 $\mathbf{w}$ 的隨機梯度法**。差別只在於梯度是怎麼估計的。

An $M$-th order adaptive FIR has two parts:

1. **A tunable FIR filter structure**: $y[n] = \mathbf{w}^T[n]\,\mathbf{x}[n]$, where $\mathbf{x}[n] = [x[n], x[n-1], \dots, x[n-M+1]]^T$ and $\mathbf{w}[n] \in \mathbb{R}^M$.
2. **An update rule**: the error $e[n] = d[n] - y[n]$ determines $\mathbf{w}[n+1]$.

Every adaptive algorithm can be read as **stochastic gradient descent on some cost function of $\mathbf{w}$**. The only difference is how the gradient is estimated.

## 最陡下降法 Steepest Descent

先看我們真正想解的問題。定義**均方誤差**代價函數

$$
J(\mathbf{w}) = E\!\left[\left(d[n] - \mathbf{w}^T\mathbf{x}[n]\right)^2\right]
$$

令 $\mathbf{r} = E[\mathbf{x}[n]d[n]]$（交叉相關向量）與 $\mathbf{R} = E[\mathbf{x}[n]\mathbf{x}^T[n]]$（自相關矩陣）。展開二次項：

$$
J(\mathbf{w}) = E[d^2] - 2\,\mathbf{w}^T\mathbf{r} + \mathbf{w}^T\mathbf{R}\,\mathbf{w}
$$

這是一個**凸**二次函數（$\mathbf{R}$ 半正定），其梯度為

$$
\nabla_{\mathbf{w}} J = 2\left(\mathbf{R}\mathbf{w} - \mathbf{r}\right)
$$

最陡下降法沿負梯度方向前進：

$$
\mathbf{w}[n+1] = \mathbf{w}[n] - \mu\, \nabla_{\mathbf{w}} J \big|_{\mathbf{w}[n]}
= \mathbf{w}[n] + 2\mu\left(\mathbf{r} - \mathbf{R}\mathbf{w}[n]\right)
$$

**這裡有兩個麻煩，而它們就是所有改進的來源。** 第一，$\mathbf{r}$ 與 $\mathbf{R}$ **未知**——它們是統計量，而我們只有一個樣本。第二，即使知道，收斂速度取決於 $\mathbf{R}$ 的**特徵值分佈**：在 $\mathbf{R}$ 的特徵向量座標下，各方向的收斂率正比於 $\mu\lambda_i$，因此整體需要約 $M\kappa$ 個樣本（$\kappa = \lambda_{\max}/\lambda_{\min}$）。$\kappa$ 大時最慢的方向主導了一切。

An $M$-th order adaptive FIR has two parts: the tunable FIR structure $y[n]=\mathbf{w}^T[n]\mathbf{x}[n]$, and the update rule driven by $e[n]=d[n]-y[n]$. Every adaptive algorithm can be read as stochastic gradient descent on some cost. The differences lie entirely in how the gradient is estimated.

Define the **mean squared error** cost, expand it with $\mathbf{r}=E[\mathbf{x}d]$ and $\mathbf{R}=E[\mathbf{x}\mathbf{x}^T]$, and differentiate:

$$
J(\mathbf{w}) = E[d^2] - 2\mathbf{w}^T\mathbf{r} + \mathbf{w}^T\mathbf{R}\mathbf{w},
\qquad \nabla_{\mathbf{w}} J = 2(\mathbf{R}\mathbf{w} - \mathbf{r})
$$

$$
\mathbf{w}[n+1] = \mathbf{w}[n] - \mu\,\nabla_{\mathbf{w}}J = \mathbf{w}[n] + 2\mu\left(\mathbf{r}-\mathbf{R}\mathbf{w}[n]\right)
$$

**Two difficulties follow, and they are the source of every improvement.** First, $\mathbf{r}$ and $\mathbf{R}$ are *unknown* statistics — we have one sample. Second, even if they were known, the convergence rate along each eigenvector of $\mathbf{R}$ is proportional to $\mu\lambda_i$, so the slowest direction dominates and the overall time constant is roughly $M\kappa$ with $\kappa=\lambda_{\max}/\lambda_{\min}$. This is exactly why a **coloured** input is required for the comparison to mean anything: for white noise $\kappa=1$ and the problem is already solved in the best case.

## LMS：以瞬時梯度取代統計梯度 LMS: Replacing Statistics with One Sample

最直接的做法是用單一樣本取代期望值。注意 $J$ 的梯度中 $\mathbf{r}-\mathbf{R}\mathbf{w}$ 這一項，可以**完全**由當前樣本寫出：

$$
\mathbf{r} - \mathbf{R}\mathbf{w}
\approx \mathbf{x}[n]\left(d[n] - \mathbf{w}^T[n]\mathbf{x}[n]\right) = e[n]\,\mathbf{x}[n]
$$

於是得到 **LMS**：

$$
\boxed{\ \mathbf{w}[n+1] = \mathbf{w}[n] + \mu\, e[n]\, \mathbf{x}[n], \qquad e[n] = d[n] - \mathbf{w}^T[n]\mathbf{x}[n]\ }
$$

每次更新只需 $2M+1$ 次乘法，這是它的全部優勢。代價有兩項：

- **統計量的方差**：$e[n]\mathbf{x}[n]$ 是 $\mathbf{r}-\mathbf{R}\mathbf{w}$ 的**無偏但高方差**估計，方差正比於 $E[e^2]\mathbf{x}\mathbf{x}^T$。樣本數越少，這個方差越大。
- **失調量（misadjustment）**：即使已收斂，權重仍在真值附近抖動。定義失調量為超出的均方誤差比例

$$
\mathcal{M} = \frac{J(\infty) - J_{\min}}{J_{\min}}
$$

標準結果（LMS 在均方意義下的穩定與失調量）是

$$
\boxed{\ 0 < \mathcal{M} \approx \frac{\mu\,\mathrm{tr}(\mathbf{R})}{2 - \mu\lambda_{\max}}\ \le\ \frac{\mu}{2}\sum_{i=1}^{M}\frac{1}{1-\mu\lambda_i}\ }
$$

三個立即可讀出的結論：

1. **失調量正比於 $\mu$**：步長越大，收斂越快但殘餘誤差越大。這是本篇圖 3 要量測的東西。
2. **穩定性要求 $\mu < 2/\lambda_{\max}$**，而失調量在 $\mu \to 2/\lambda_{\max}^-$ 時發散。兩者由**同一個**特徵值控制——這就是為什麼「步長」只有一個自由度可調。
3. $\mathrm{tr}(\mathbf{R}) = \sum_i \lambda_i = M\sigma_x^2$ 給出常見的近似 $\mathcal{M} \approx \frac{\mu M \sigma_x^2}{2(1-\mu\lambda_{\max})}$，而把 $\lambda_{\max}$ 換成 $M\sigma_x^2$ 就得到流傳最廣的**穩定條件近似**

$$
\mu < \frac{2}{M\sigma_x^2}
$$

**這個近似是不安全的**，本文稍後會用量測證明：在有色輸入上它比真實限制寬鬆 1.59 倍，而在它之內就已經 unusable。

The obvious fix is to replace the expectation by a single sample. The combination $\mathbf{r}-\mathbf{R}\mathbf{w}$ can be written *entirely* in terms of the current sample, giving **LMS**: $\mathbf{w}[n+1] = \mathbf{w}[n] + \mu e[n]\mathbf{x}[n]$, costing $2M+1$ multiplications per update. Two costs follow: the estimate $e[n]\mathbf{x}[n]$ of $\mathbf{r}-\mathbf{R}\mathbf{w}$ is unbiased but high-variance, and even after convergence the weights jitter around the truth. The mean-square stability limit and the **misadjustment** are

$$
0 < \mathcal{M} \approx \frac{\mu\,\mathrm{tr}(\mathbf{R})}{2-\mu\lambda_{\max}} \le \frac{\mu}{2}\sum_{i=1}^{M}\frac{1}{1-\mu\lambda_i}, \qquad 0<\mu<\frac{2}{\lambda_{\max}}
$$

Three conclusions follow immediately: misadjustment grows linearly in $\mu$; stability and misadjustment are controlled by the *same* eigenvalue, so step size is the only knob; and the ubiquitous approximation $\mu < 2/(M\sigma_x^2)$ follows by replacing $\lambda_{\max}$ with $M\sigma_x^2$. **That approximation is unsafe**, as the measurements below show.

## NLMS：把輸入功率正規化 NLMS: Normalising the Input Power

LMS 的 $\mu$ 同時扮演兩個角色：控制收斂速度與控制穩定性，但兩者都被輸入功率 $\sigma_x^2$ 綁死。若輸入功率變動（例如語音的靜音與爆音），固定的 $\mu$ 要麼太慢要麼發散。NLMS 用**即時輸入功率**取代其平均值：

$$
\boxed{\ \mathbf{w}[n+1] = \mathbf{w}[n] + \frac{\mu}{\|\mathbf{x}[n]\|^2 + \epsilon}\, e[n]\, \mathbf{x}[n]\ }
$$

其中 $\epsilon$ 防止除零。代換 $\mu \to \mu/\mathrm{tr}(\mathbf{R})$ 後，LMS 的兩個不等式變成

$$
0 < \mathcal{M}_{\text{NLMS}} \approx \frac{\mu}{2 - \mu} \quad\text{且}\quad 0 < \mu < 2
$$

**完全不再出現 $\sigma_x^2$**。代價是 $\epsilon$ 與 $\|\mathbf{x}[n]\|^2$ 的一次除法（$O(M)$ 開銷），以及在輸入功率極低時 $\epsilon$ 會抑制更新——這是刻意設計的「靜音時不要瘋狂更新」行為。

NLMS 用歸一化步長解決 LMS 對輸入功率的敏感性。代換 $\mu\to\mu/\mathrm{tr}(\mathbf{R})$ 之後，失調量與穩定條件都變成 $\mu$ 的純函數，輸入功率**完全消失**：$\mathcal{M}\approx\mu/(2-\mu)$，且 $0<\mu<2$。代價是一次 $O(M)$ 的除法，以及 $\epsilon$ 在輸入功率極低時抑制更新的刻意行為。

NLMS replaces the fixed step size with the **instantaneous input power**: the boxed update divides by $\|\mathbf{x}[n]\|^2 + \epsilon$, where $\epsilon$ prevents division by zero. Substituting $\mu \to \mu/\mathrm{tr}(\mathbf{R})$ turns LMS's two inequalities into the pair displayed above: $\mathcal{M}_{\text{NLMS}} \approx \mu/(2 - \mu)$ and $0 < \mu < 2$.

**$\sigma_x^2$ no longer appears at all.** The price is one division by $\|\mathbf{x}[n]\|^2 + \epsilon$ ($O(M)$ cost), and the fact that $\epsilon$ suppresses updates when the input power is very low — the deliberate "do not update wildly during silence" behaviour.

## RLS：以指數加權最小二乘取代均方 RLS: Exponentially Weighted Least Squares

RLS 換了一個目標函數：不最小化 $J(\mathbf{w})$，而最小化**指數加權的歷史平方誤差和**

$$
J_{N}(\mathbf{w}) = \sum_{n=0}^{N}\lambda^{N-n}\left(d[n] - \mathbf{w}^T\mathbf{x}[n]\right)^2, \qquad 0 < \lambda \le 1
$$

$\lambda = 1$ 是純最小二乘（無限記憶）；$\lambda < 1$ 讓舊樣式的權重以 $\lambda^k$ 衰減，等效記憶長度約 $1/(1-\lambda)$ 個樣本。這個目標函數的梯度不需要統計量：

$$
\frac{\partial J_N}{\partial\mathbf{w}} = -2\sum_{n}\lambda^{N-n}e[n]\mathbf{x}[n] = 0
\quad\Longrightarrow\quad
\mathbf{w} = \mathbf{R}_N^{-1}\,\mathbf{r}_N
$$

其中 $\mathbf{R}_N = \sum_n \lambda^{N-n}\mathbf{x}[n]\mathbf{x}^T[n]$。**關鍵是 $\mathbf{R}_N$ 可以遞推更新**，不需要累加所有歷史：

$$
\mathbf{R}_N = \lambda\,\mathbf{R}_{N-1} + \mathbf{x}[N]\mathbf{x}^T[N]
$$

用矩陣求逆引理（Sherman–Morrison）把 $\mathbf{R}_N^{-1}$ 也變成遞推量，得到標準的 RLS：

$$
\begin{aligned}
\mathbf{k}[n] &= \frac{\mathbf{P}[n-1]\,\mathbf{x}[n]}{\lambda + \mathbf{x}^T[n]\,\mathbf{P}[n-1]\,\mathbf{x}[n]} \\[6pt]
e[n] &= d[n] - \mathbf{w}^T[n-1]\,\mathbf{x}[n] \\[4pt]
\mathbf{w}[n] &= \mathbf{w}[n-1] + \mathbf{k}[n]\,e[n] \\[4pt]
\mathbf{P}[n] &= \frac{1}{\lambda}\left(\mathbf{P}[n-1] - \mathbf{k}[n]\,\mathbf{x}^T[n]\,\mathbf{P}[n-1]\right)
\end{aligned}
$$

其中 $\mathbf{P} \approx \mathbf{R}^{-1}$。

**為什麼 RLS 快？** 在 $\mathbf{R}$ 的特徵向量座標下，RLS 每個方向的收斂因子是 $1 - \mu\lambda_i/(1-\mu\lambda_i)$（$\mu \equiv 1$），對**所有**方向都相同。換言之 RLS 把 $\mathbf{R}$「正規化」掉了，收斂時間與 $\kappa$ **無關**——這正是 LMS 受 $\kappa$ 折磨的那個量。代價是每步 $O(M^2)$。

### RLS 的數值穩定性 Numerical Stability of RLS

這是文獻通常略過、但實務上最常咬人的部分。RLS 對 $\mathbf{P}$ 的更新式 $\mathbf{P} \leftarrow \lambda^{-1}(\mathbf{P} - \mathbf{k}\mathbf{x}^T\mathbf{P})$ 在**精確算術**下保持對稱正定，但在**浮點算術**下不保證：

1. **對稱性喪失。** $\mathbf{P}$ 理論上是對稱的，但 $\mathbf{x}^T\mathbf{P} \neq (\mathbf{P}\mathbf{x})^T$ 在浮點下不成立。誤差的累積會讓 $\mathbf{P}$ 漸漸失去正定性。**量測方法**：每步計算 $\|\mathbf{P} - \mathbf{P}^T\|/\|\mathbf{P}\|$。
2. **遺忘因子 $\lambda$ 接近 1。** $\lambda \to 1$ 時 $\mathbf{P} \propto 1/\lambda^{n}$ 增長，$\lambda = 0.9999$ 在數千步後就會溢出 $64$ 位元。$\lambda = 0.98$ 時記憶長度 $\approx 50$ 個樣本，$\lambda = 0.999$ 時 $\approx 1000$。
3. **$\delta$ 的選擇。** $\mathbf{P}[-1] = \delta^{-1}\mathbf{I}$，$\delta$ 通常取 $\sigma_x^2$ 的量級。若 $\delta$ 太小（例如 0.01 配 $\sigma_x^2 = 1.88$），前幾十步的更新會極其激進，容易在有色輸入上暫時發散。
4. **緩解手段**：每次更新後強制對稱 $\mathbf{P} \leftarrow (\mathbf{P} + \mathbf{P}^T)/2$，並使用 Joseph 形式
   $\mathbf{P}[n] = \frac{1}{\lambda}\left(\mathbf{P}[n-1] - \frac{\mathbf{k}[n]\mathbf{k}^T[n]}{\lambda + \mathbf{x}^T\mathbf{P}[n-1]\mathbf{x}[n]}\right)$（較慢但條件數更好），或在方陣 $\mathbf{R}$ 上直接求解而不是維護 $\mathbf{P}$（平方根 RLS／QR-RLS）。

RLS 換了目標函數：最小化**指數加權歷史平方誤差和**，其解為 $\mathbf{w}=\mathbf{R}_N^{-1}\mathbf{r}_N$，而 $\mathbf{R}_N$ 可遞推更新 $\mathbf{R}_N=\lambda\mathbf{R}_{N-1}+\mathbf{x}\mathbf{x}^T$。配合 Sherman–Morrison 引理即得標準 RLS。

**為什麼快**：在 $\mathbf{R}$ 的特徵向量座標下 RLS 每個方向的收斂因子相同，收斂時間與 $\kappa$ **無關**——正是 LMS 受 $\kappa$ 折磨的那個量。代價是每步 $O(M^2)$。

RLS changes the objective: instead of minimising $J(\mathbf{w})$, it minimises the **exponentially weighted sum of past squared errors** displayed above, whose solution is $\mathbf{w} = \mathbf{R}_N^{-1}\mathbf{r}_N$ with $\mathbf{R}_N = \sum_n \lambda^{N-n}\mathbf{x}[n]\mathbf{x}^T[n]$. The key is that $\mathbf{R}_N$ updates recursively, $\mathbf{R}_N = \lambda\mathbf{R}_{N-1} + \mathbf{x}[N]\mathbf{x}^T[N]$, without storing the whole history. Applying the matrix inversion lemma (Sherman–Morrison) to $\mathbf{R}_N^{-1}$ gives the standard RLS recursion shown above.

**Why RLS is fast.** In the eigenvector coordinates of $\mathbf{R}$, RLS has the same convergence factor in every direction, so its convergence time is **independent of $\kappa$** — the very quantity that plagues LMS. The price is $O(M^2)$ per step.

**Numerical stability** is the part the literature usually skips and practice most often bites. The $\mathbf{P}$ update preserves symmetry and positive definiteness in exact arithmetic but not in floating point: (1) **loss of symmetry** — $\mathbf{x}^T\mathbf{P} \neq (\mathbf{P}\mathbf{x})^T$ in floating point, measurable as $\|\mathbf{P}-\mathbf{P}^T\|/\|\mathbf{P}\|$; (2) **$\lambda \to 1$** makes $\mathbf{P} \propto \lambda^{-n}$ grow, and $\lambda = 0.9999$ overflows 64 bits after a few thousand steps; (3) **too small a $\delta$** makes the first few dozen updates extremely aggressive and can cause a temporary divergence on coloured input; (4) the remedies are forced symmetrisation, the Joseph form, or solving $\mathbf{R}$ directly (square-root / QR-RLS).

---

# Materials & Methods 材料與方法

**數據**：系統識別場景——未知系統為 5 抽頭 FIR $\mathbf{w}^\ast = [0.3,\,0.5,\,1.0,\,0.5,\,0.3]$，記錄長度 $N = 2000$。

**輸入刻意選為有色過程**：$x[n] = 0.7\,x[n-1] + v[n]$，$v$ 為單位白噪聲。實測 $\sigma_x^2 = 1.8817$（理論值 $1/(1-0.7^2) = 1.9608$，差異來自有限記錄）。**期望訊號** $d[n] = (\mathbf{w}^\ast{}^T\mathbf{x}[n]) + w[n]$，量測噪聲 $\sigma_v = 0.01$，因此**誤差功率地板**為 $\sigma_v^2 = 10^{-4}$（-40.0 dB）。

**工具**：NumPy 用於矩陣運算；樣式、色彩語意與存檔政策取自共用的 `scripts/theme.py`。

**實作要點**：
1. **實測並印出 $\mathbf{R}$ 的特徵值**以證明輸入確實病態：本文的 $\kappa = 15.963$（特徵值 0.3699 / 0.5088 / 0.8114 / 1.9274 / 5.9053），對照同長度白噪聲記錄的 $\kappa = 1.168$。這一步不可省：沒有它就無法宣稱「這個比較有意義」。
2. **繪在對數軸上的是指數加權 MSE** $\text{EWMA}[n] = 0.99\,\text{EWMA}[n-1] + 0.01\,e[n]^2$（時間常數 100 樣本），並把 $\sigma_v^2$ 畫成有標籤的參考線。同時印出未平均 $e[n]^2$ 的 max/median 比值，作為「為何不能那樣畫」的證據。
3. **只在 $n \ge M-1 = 4$ 之後繪圖**。在此之前抽頭向量尚未填滿，誤差被初始化為零，那段零值畫在對數軸上會是假的「完美收斂」。
4. **收斂速度的判準用權重誤差 $\|\mathbf{w}_n - \mathbf{w}^\ast\|_2 < 10^{-2}$ 的首個樣本**，這是無歧義的；MSE 曲線要經過 100 樣本時間常數才會反映出收斂，用它計時會系統性高估。
5. 步長掃描取 11 個值（0.002 至 0.40），跨越兩條界線：$2/(M\sigma_x^2) = 0.2126$ 與 $2/\lambda_{\max} = 0.3387$。發散的執行在權重超過 $10^{12}$ 時**提前中止**並把剩餘誤差標記為發散，避免浮點溢出，同時在圖上以截斷值呈現。
6. 圖 2 畫**權重誤差向量**（$\mathbf{w}_{est} - \mathbf{w}^\ast$，逐係數標註數值）與**誤差範數收斂軌跡**，而非「5 個點、4 條線」的估計值對照——後者三條線重疊成一個點，什麼也看不出來。

**Data**: system identification — the unknown system is a 5-tap FIR $\mathbf{w}^\ast=[0.3,0.5,1.0,0.5,0.3]$, record length $N=2000$.

**The input is deliberately coloured**: $x[n]=0.7x[n-1]+v[n]$ with $v$ unit white noise, giving $\sigma_x^2=1.8817$ (theory 1.9608; the gap is the finite record). **Desired signal** $d[n]=\mathbf{w}^{\ast T}\mathbf{x}[n]+w[n]$ with measurement noise $\sigma_v=0.01$, so the **error-power floor** is $10^{-4}$ (-40.0 dB).

**Tools**: NumPy for the matrix algebra; styling, colour semantics and savefig policy from the shared `scripts/theme.py`.

**Implementation highlights**:
1. **The eigenvalues of $\mathbf{R}$ are measured and printed** to prove the input really is ill-conditioned: $\kappa = 15.963$ here against $1.168$ for a white record of the same length. Without this step the comparison cannot be claimed to mean anything.
2. **The quantity on the log axis is an exponentially weighted MSE** with a 100-sample time constant, with $\sigma_v^2$ drawn as a labelled reference line. The max/median ratio of the unaveraged $e[n]^2$ is printed as the evidence for why it cannot be plotted instead.
3. **Nothing is plotted before $n \ge M-1 = 4$**: the tap vector is not yet full, the error is initialised to zero, and those zeros on a log axis are a fake "perfect convergence".
4. **Convergence speed is timed on** $\lVert\mathbf{w}_n-\mathbf{w}^\ast\rVert_2 < 10^{-2}$, which is unambiguous. The MSE curve needs its 100-sample time constant to reflect convergence and systematically overestimates the time.
5. Eleven step sizes from 0.002 to 0.40 straddle both $2/(M\sigma_x^2)=0.2126$ and $2/\lambda_{\max}=0.3387$. A diverging run is **stopped** once the weights exceed $10^{12}$ to avoid floating-point overflow, and the remaining error is marked as diverged.
6. Figure 2 plots the **weight-error vector** (per-coefficient values annotated) and the **error-norm trace**, not a 5-point, 4-series marker plot of the estimates, in which the three curves collapse onto one dot.

---

# Python Implementation & Visualization 實作與視覺化

完整腳本為 `scripts/10_adaptive_filtering_demo.py`。以下為核心結構的節錄；完整內容請直接執行腳本。

The complete script is `scripts/10_adaptive_filtering_demo.py`. Below is an excerpt of its core structure; run the script for the full version.

```python
import numpy as np
import theme                      # shared style, colours and savefig policy

theme.apply_theme()
np.random.seed(42)

M, N, SIGMA_V = 5, 2000, 0.01
W_TRUE  = np.array([0.3, 0.5, 1.0, 0.5, 0.3])
FLOOR   = SIGMA_V ** 2                      # the achievable error power
A_POLE  = 0.7                               # coloured, NOT white
X = np.zeros(N); X[0] = drive[0]
for n in range(1, N):
    X[n] = A_POLE * X[n - 1] + drive[n]      # AR(1): kappa ~ 16, not 1
D = np.convolve(X, W_TRUE, mode="full")[:N] + SIGMA_V * np.random.randn(N)

# kappa is the whole story, so it is measured rather than asserted
EIG = np.linalg.eigvalsh(sample_autocorr(X, M))
KAPPA = EIG.max() / EIG.min()                # 15.96 here, 1.17 for white noise
MU_BOUND = 2.0 / EIG.max()                   # true mean-square limit
MU_NAIVE = 2.0 / (M * X.var())              # the textbook approximation

DIVERGE_CAP = 1e12                          # stop before float overflow

def lms(x, d, order, mu):
    w, e = np.zeros(order), np.full(x.size, DIVERGE_CAP)
    ewma = np.full(x.size, DIVERGE_CAP ** 2); W = np.zeros((x.size, order))
    for n in range(order - 1, x.size):
        xn = x[n - order + 1:n + 1][::-1]
        en = d[n] - w @ xn
        w = w + mu * en * xn
        if not np.all(np.isfinite(w)) or np.max(np.abs(w)) > DIVERGE_CAP:
            return w, e, ewma, W, n        # diverged at sample n
        e[n] = en
        ewma[n] = 0.99 * ewma[n - 1] + 0.01 * en * en if n > order - 1 else en * en
        W[n] = w
    return w, e, ewma, W, -1

def nlms(x, d, order, mu, eps=1e-6):
    w = w + (mu / (xn @ xn + eps)) * en * xn   # normaliser removes sigma_x^2

def rls(x, d, order, lam=0.99, delta=1.0):
    Px = P @ xn; k = Px / (lam + xn @ Px)
    w = w + k * en; P = (P - np.outer(k, xn @ P)) / lam

def settle_sample(W, thr=1e-2):            # unambiguous convergence timer
    nrm = np.linalg.norm(W - W_TRUE, axis=1)
    idx = np.flatnonzero(nrm[M - 1:] < thr)
    return int(M - 1 + idx[0]) if idx.size else -1

MU_SWEEP = [0.002, 0.005, 0.01, 0.02, 0.03, 0.06, 0.10, 0.15, 0.21, 0.30, 0.40]
```

![三種演算法的收斂，以量測噪聲地板 為參考線](assets/fig10_convergence.png)

*Figure 1 — 三種演算法的收斂，以**量測噪聲地板** $\sigma_v^2 = 10^{-4}$ 為參考線。(a) 全記錄、對數橫軸——三條曲線都收斂到地板上，但只有對數軸才看得出 RLS 在 $n = 65$ 就到了；(b) 前 400 樣本線性放大——在線性全軸上 RLS 的速度完全不可見，並標出理論值 $2M = 10$ 與實測 65 的差距*

*Figure 1 — Convergence of the three algorithms against the **measurement-noise floor** $\sigma_v^2 = 10^{-4}$. (a) The full record on a log x-axis: all three settle onto the floor, but only a log axis shows that RLS is there by $n=65$. (b) A linear zoom on the first 400 samples, where RLS's speed is entirely invisible on a linear full-record axis; the theoretical $2M=10$ and the measured 65 are both marked*

![權重估計誤差](assets/fig10_coefficients.png)

*Figure 2 — 權重估計誤差。(a) 誤差**向量** $\mathbf{w}_{est}-\mathbf{w}^\ast$ 的逐係數長條圖，每個值都標註出來——三種演算法全部落在真值的 0.006 之內，這個量級只有在畫誤差而非估計值時才看得見；(b) $\|\mathbf{w}_n - \mathbf{w}^\ast\|_2$ 的對數收斂軌跡，與 $10^{-2}$ 的收斂門檻線*

*Figure 2 — Weight-estimate error. (a) The error **vector** $\mathbf{w}_{est}-\mathbf{w}^\ast$ as annotated per-coefficient bars: all three land within 0.006 of the truth, a scale only visible when plotting the error rather than the estimate. (b) The log-scale trace of $\lVert\mathbf{w}_n-\mathbf{w}^\ast\rVert_2$ against the $10^{-2}$ settling threshold*

![LMS 步長從 0.002 掃到 0.40，跨越兩條穩定性界線](assets/fig10_stepsize.png)

*Figure 3 — LMS 步長從 0.002 掃到 0.40，跨越兩條穩定性界線。(a) 各 $\mu$ 的 EWMA 收斂曲線（發散者以虛線標出並在 10 處截斷），兩條界線以垂直虛線標示；(b) 穩態地板相對噪聲地板的 dB 對 $\mu$——**可用範圍在 $\mu \approx 0.03$ 就結束**，遠低於兩個教科書極限 0.213 與 0.339*

*Figure 3 — The LMS step size swept from 0.002 to 0.40, across both stability limits. (a) The EWMA convergence curves per $\mu$ (diverged runs dashed and clipped at 10), with both limits marked. (b) Steady-state floor in dB relative to the noise floor against $\mu$: the **usable range ends near $\mu \approx 0.03$**, far below both textbook limits 0.213 and 0.339*

---

# Results 結果

**輸入確實病態**：有色 AR(1) 輸入的 $\mathbf{R}$ 特徵值為 0.3699 / 0.5088 / 0.8114 / 1.9274 / 5.9053，**條件數 $\kappa = 15.963$**；同長度白噪聲記錄的特徵值為 0.9027 / 0.9366 / 0.9528 / 1.0370 / 1.0547，**$\kappa = 1.168$**。這就是「白噪聲示範什麼也證明不了」的量化理由：LMS 的收斂時間約為 $M\kappa$，$\kappa = 1.17$ 時 $M\kappa \approx 6$，$\kappa = 15.96$ 時 $M\kappa \approx 80$。

**穩定性界線**：$2/\lambda_{\max} = 0.3387$ 是真正的均方穩定極限；教科書近似 $2/(M\sigma_x^2) = 0.2126$，**比真實極限寬鬆 1.59 倍**。

**三種演算法的收斂**（門檻 $\|\mathbf{w}_n-\mathbf{w}^\ast\|_2 < 10^{-2}$）：

| 演算法 | 參數 | 收斂樣本 | $\max|\mathbf{w}-\mathbf{w}^\ast|$ | $\|\mathbf{w}-\mathbf{w}^\ast\|_2$ | EWMA 地板 | 高於地板 |
|--------|------|---------|---------------------------|----------------------|-----------|---------|
| LMS | $\mu = 0.01$ | **821** | 0.001612 | 0.002401 | 1.1127e-04 | +0.464 dB |
| NLMS | $\mu = 0.5$ | **105** | 0.004980 | 0.005929 | 1.5939e-04 | +2.025 dB |
| RLS | $\lambda = 0.99$ | **65** | 0.001561 | 0.002479 | 1.0848e-04 | +0.354 dB |

RLS 比 LMS **快 12.6 倍**、比 NLMS 快 1.6 倍。三者的最終權重誤差都在 0.006 之內——這正是舊版「5 個點、4 條線」標記圖看不出任何東西的原因。RLS 的理論收斂樣本數是 $2M = 10$，實測 $\lambda = 0.99$ 時為 65：差距來自遺忘因子 $\lambda = 0.99$ 的有限記憶（等效約 100 個樣本）與量測噪聲地板。

**遺忘因子的作用是「最終精度對跟蹤能力」，不是「收斂快慢」**：

| $\lambda$ | 等效記憶 $1/(1-\lambda)$ | 收斂樣本 | 最終 $\|\mathbf{w}-\mathbf{w}^\ast\|_2$ |
|-----------|--------------------------|---------|----------------------------------|
| 1.00 | $\infty$ | 77 | 0.000881 |
| 0.99 | 100 | 65 | 0.002479 |
| 0.95 | 20 | 42 | 0.006652 |

$\lambda$ 越小，收斂越快但最終估計越粗糙——因為更短的記憶平均掉了更多噪聲，代價是估計的方差更大。$\lambda = 1$ 的最終精度最好（0.000881，是 $\lambda = 0.95$ 的 7.6 倍），但它在非平穩訊號上完全無法跟蹤。**這是 RLS 唯一的實質調參旋鈕。**

RLS 的失調量最小（+0.354 dB），LMS 次之（+0.464 dB），NLMS 最大（+2.025 dB）。NLMS 的理論失調量 $\mu/(2-\mu) = 0.333$ 對應 +1.24 dB，與實測的 +2.03 dB 同量級但偏高，差異來自 $\epsilon = 10^{-6}$ 在輸入功率極低的樣本上抑制了更新。

**未平均 $e[n]^2$ 不是 MSE**：在最後 400 個樣本上，LMS 的 $e[n]^2$ 最大 1.376e-03、中位數 4.485e-05，**比值 30.7 倍（14.9 dB）**；NLMS 為 25.1 倍（14.0 dB），RLS 為 27.7 倍（14.4 dB）。也就是說，舊版圖 1 那條標著「MSE」的對數曲線，其動態範圍有 14–15 dB 是由量測噪聲的 Rice 分布決定的，而不是由演算法決定。把它稱為 MSE 並宣稱「RLS 收斂到 -40 dB」是把雜訊的離散度誤認為演算法的性能。

**步長掃描**：

| $\mu$ | 收斂樣本 | 最終 EWMA | 高於地板 | 狀態 |
|-------|---------|----------|---------|------|
| 0.002 | 未收斂 | 2.361e-03 | +13.73 dB | 在本記錄長度內太慢 |
| 0.005 | 1675 | 1.527e-04 | +1.84 dB | 收斂 |
| 0.010 | 821 | 1.113e-04 | +0.46 dB | 收斂 |
| 0.020 | 380 | 1.191e-04 | +0.76 dB | 收斂 |
| 0.030 | 240 | 1.532e-04 | +1.85 dB | 收斂 |
| 0.060 | 126 | 1.041e-01 | **+30.18 dB** | 不可用 |
| 0.100 | 100 | 8.568e+03 | **+79.33 dB** | 不可用 |
| 0.150 | — | — | — | **在 n = 892 發散** |
| 0.210 | — | — | — | **在 n = 380 發散** |
| 0.300 | — | — | — | **在 n = 180 發散** |
| 0.400 | — | — | — | **在 n = 41 發散** |

這張表把三件事同時說清楚了。第一，**收斂速度隨 $\mu$ 單調改善**：從 $\mu = 0.005$ 的 1675 個樣本降到 $\mu = 0.10$ 的 100 個。第二，**代價在 $\mu = 0.06$ 就已經爆發**：$\mu = 0.06$ 仍遠低於兩個教科書極限（0.213 與 0.339），但其穩態地板已經比噪聲地板高 **30.18 dB**，而權重看起來「有收斂」（126 個樣本就過了門檻）——這是最危險的失效模式：演算法不發散、報告的誤差也會收斂，但輸出已被失調量污染。第三，**實際發散發生在 $\mu = 0.15$**，比真實均方極限 0.3387 小 2.26 倍：這是因為有限樣本的瞬時 $\mathbf{x}[n]\mathbf{x}^T[n]$ 會超過 $\lambda_{\max}$，均值穩定不等於樣本穩定。

**結論：可用範圍約在 $\mu \in [0.005,\,0.03]$**，對應收斂 1675 至 240 個樣本、失調 0.5 至 1.9 dB。而流傳的近似 $\mu < 2/(M\sigma_x^2) = 0.2126$ 允許的 $\mu$ 是這個範圍的**七倍以上**。相信它的設計會得到一個「名義上穩定、實際上不能用」的濾波器。

**Coloured input**: the eigenvalues of $\mathbf{R}$ for the AR(1) input are 0.3699 / 0.5088 / 0.8114 / 1.9274 / 5.9053, giving **$\kappa = 15.963$**; a white record of the same length gives 0.9027 / 0.9366 / 0.9528 / 1.0370 / 1.0547 and **$\kappa = 1.168$**. Since the LMS settling time is about $M\kappa$, that is $6$ samples versus $80$ — the quantitative reason a white-noise demonstration proves nothing.

**Stability limits**: $2/\lambda_{\max} = 0.3387$ is the true mean-square limit; the textbook approximation $2/(M\sigma_x^2) = 0.2126$ is **1.59x more optimistic**.

**Convergence** (threshold $\lVert\mathbf{w}_n-\mathbf{w}^\ast\rVert_2 < 10^{-2}$):

| Algorithm | Parameter | Settling sample | max abs weight error | weight error norm | EWMA floor | above floor |
|-----------|-----------|-----------------|----------------------|------------------|------------|-------------|
| LMS | $\mu=0.01$ | **821** | 0.001612 | 0.002401 | 1.1127e-04 | +0.464 dB |
| NLMS | $\mu=0.5$ | **105** | 0.004980 | 0.005929 | 1.5939e-04 | +2.025 dB |
| RLS | $\lambda=0.99$ | **65** | 0.001561 | 0.002479 | 1.0848e-04 | +0.354 dB |

RLS is **12.6x faster** than LMS and 1.6x faster than NLMS. All three end within 0.006 of the truth — precisely the scale a 5-point marker plot cannot show. RLS's theoretical settling count is $2M=10$; the measured 65 at $\lambda=0.99$ reflects that forgetting factor's finite memory (about 100 samples) and the noise floor.

**The forgetting factor trades final accuracy against tracking, not settling speed:**

| lambda | memory 1/(1-lambda) | Settling sample | final abs(w - w*) |
|--------|---------------------|-----------------|-------------------|
| 1.00 | inf | 77 | 0.000881 |
| 0.99 | 100 | 65 | 0.002479 |
| 0.95 | 20 | 42 | 0.006652 |

Smaller $\lambda$ settles sooner but at a noisier estimate, because a shorter memory averages over less noise at the price of a larger estimate variance. $\lambda=1$ gives the best final accuracy (0.000881, 7.6x better than $\lambda=0.95$) but cannot track a non-stationary signal at all. **This is RLS's only substantive tuning knob.**

RLS has the smallest misadjustment (+0.354 dB), then LMS (+0.464 dB), then NLMS (+2.025 dB). The theoretical NLMS misadjustment $\mu/(2-\mu)=0.333$ corresponds to +1.24 dB, the same order as the measured +2.03 dB but lower; the gap comes from $\epsilon=10^{-6}$ damping the update on the samples where the input power is small.

**The unaveraged $e[n]^2$ is not an MSE**: over the last 400 samples the max/median ratio of $e[n]^2$ is **30.7x (14.9 dB)** for LMS, 25.1x (14.0 dB) for NLMS and 27.7x (14.4 dB) for RLS. Roughly 14-15 dB of the dynamic range of the old "MSE" curve was set by the Rice-distributed measurement noise rather than by the algorithm. Calling that an MSE and claiming "RLS converges to -40 dB" mistakes the dispersion of noise for algorithm performance.

**Step-size sweep**:

| mu | Settling sample | Final EWMA | Above floor | Status |
|----|-----------------|------------|-------------|--------|
| 0.002 | not settled | 2.361e-03 | +13.73 dB | too slow for this record |
| 0.005 | 1675 | 1.527e-04 | +1.84 dB | converges |
| 0.010 | 821 | 1.113e-04 | +0.46 dB | converges |
| 0.020 | 380 | 1.191e-04 | +0.76 dB | converges |
| 0.030 | 240 | 1.532e-04 | +1.85 dB | converges |
| 0.060 | 126 | 1.041e-01 | **+30.18 dB** | unusable |
| 0.100 | 100 | 8.568e+03 | **+79.33 dB** | unusable |
| 0.150 | - | - | - | **diverged at n = 892** |
| 0.210 | - | - | - | **diverged at n = 380** |
| 0.300 | - | - | - | **diverged at n = 180** |
| 0.400 | - | - | - | **diverged at n = 41** |

Three things at once. Convergence improves monotonically with $\mu$, from 1675 samples at 0.005 to 100 at 0.10. The cost explodes at $\mu = 0.06$, far below both textbook limits: its steady-state floor is already **30.18 dB** above the noise floor while the weights look converged (past the threshold in 126 samples) — the most dangerous failure mode, because the algorithm does not diverge and the reported error does settle, yet the output is polluted by misadjustment. Actual divergence starts at $\mu = 0.15$, **2.26x below** the true mean-square limit of 0.3387, because a finite-sample $\mathbf{x}[n]\mathbf{x}^T[n]$ can exceed $\lambda_{\max}$: mean stability is not sample stability.

**The usable range is roughly $\mu \in [0.005,\,0.03]$**, i.e. 1675 to 240 samples of settling at 0.5 to 1.9 dB of misadjustment. The textbook approximation $\mu < 2/(M\sigma_x^2) = 0.2126$ permits step sizes **more than seven times** larger.

---

# Discussion 討論

自適應濾波的核心取捨是**收斂速度 vs 穩態誤差 vs 計算複雜度**，而本文的量測讓這個取捨第一次有了具體數字。LMS 計算量最小（$O(M)$）但在本輸入上需要 821 個樣本；RLS 收斂最快（65 個樣本）但每步 $O(M^2)$；NLMS 在兩者之間（105 個樣本、$O(M)$），代價是對輸入功率的魯棒性換來了略大的失調量。對於 $M$ 很小（5-32）的系統，RLS 的 $O(M^2)$ 在現代硬體上幾乎不是負擔，這也是為什麼它在生物醫學與雷達中長期是預設。

**有色輸入不是為了讓 RLS 看起來比較好，而是為了讓比較有意義。** 白噪聲下 $\kappa \approx 1$，plain LMS 的表現已經接近最佳，此時 LMS 與 RLS 的差距會被輸入特性而非演算法品質決定。反過來，如果你的實際輸入就是白噪聲，那麼 LMS 確實是正確選擇——**這個結論只有在量測 $\kappa$ 之後才能下**。

**關於步長的實務建議**：不要用 $2/(M\sigma_x^2)$。本文量測到它在有色輸入上寬鬆 1.59 倍，而在它之內 $\mu = 0.06$ 就已經讓誤差高出噪聲地板 30 dB。安全的做法是：(1) 用保守係數（例如真實極限的 1/10）；(2) 在設計階段直接掃描 $\mu$ 並以穩態地板對噪聲地板的 dB 作為接受準則——本文圖 3(b) 就是這樣的準則曲線；(3) 若使用 NLMS，這個問題自動消失，因為穩定條件已與 $\sigma_x^2$ 無關。

**RLS 的實務注意事項**再度強調：$\lambda$ 不要設得過於接近 1（$\lambda = 0.9999$ 在數千步後會讓 $\mathbf{P}$ 溢出）；$\delta$ 應取 $\sigma_x^2$ 的量級，本文用 1.0 而 $\sigma_x^2 = 1.88$；定長度遞迴實作中建議每次更新後強制 $\mathbf{P}$ 對稱化，或改用 QR-RLS 直接求解 $\mathbf{R}$。這些都不是理論問題，而是 32 位元浮點下就會發生的問題。

**為何「把 $e[n]^2$ 稱為 MSE」是個值得記錄的錯誤**：它聽起來无害，卻會系統性地扭曲結論。MSE 是對時間（或樣本）的**期望**；$e[n]^2$ 是這個隨機變數的**一次實現**。把它畫在對數軸上，讀者看到的是噪聲的尖峰，而不是演算法的收斂。本文把地板 $\sigma_v^2$ 畫成參考線之後，超出的量（0.35-2.03 dB）才是可比較的失調量；沒有一條參考線的「MSE 曲線」在物理上沒有意義。

The core trade-off is convergence speed against steady-state error against computation, and the measurements above give it numbers for the first time. LMS is cheapest ($O(M)$) but needs 821 samples on this input; RLS is fastest (65) at $O(M^2)$ per step; NLMS sits between (105 samples, $O(M)$), trading a little misadjustment for immunity to input power. For small $M$ (5-32) the $O(M^2)$ of RLS is nearly free on modern hardware, which is why it has long been the default in biomedical and radar work.

**The coloured input is not there to flatter RLS; it is there to make the comparison mean anything.** Under white noise $\kappa \approx 1$ and plain LMS is already near-optimal, so the gap would be determined by the input rather than by the algorithms. Conversely, if your real input *is* white, then LMS genuinely is the right choice — **but that conclusion can only be drawn after measuring $\kappa$**.

**Practical advice on step size**: do not use $2/(M\sigma_x^2)$. It is 1.59x too optimistic on coloured input, and at $\mu=0.06$ inside it the error already sits 30 dB above the noise floor. Safer practice: (1) use a conservative fraction of the true limit (say one tenth); (2) sweep $\mu$ at design time and accept on the criterion "steady-state floor in dB above the noise floor" — Fig. 3(b) is exactly that curve; (3) use NLMS, where the problem disappears because the stability condition no longer involves $\sigma_x^2$.

**Practical RLS cautions** restated: keep $\lambda$ away from 1 ($\lambda=0.9999$ overflows $\mathbf{P}$ within a few thousand steps); set $\delta$ to the order of $\sigma_x^2$ (1.0 here against $\sigma_x^2=1.88$); in a fixed-point implementation force $\mathbf{P}$ symmetric after each update, or switch to QR-RLS and solve $\mathbf{R}$ directly. None of these are academic — they happen in 32-bit floating point.

**Why "calling $e[n]^2$ an MSE" is worth recording as an error**: it sounds harmless but systematically distorts conclusions. An MSE is an *expectation* over time; $e[n]^2$ is one realisation of that random variable. Plotted on a log axis it shows the peaks of the noise, not the convergence of the algorithm. Only once the floor $\sigma_v^2$ is drawn as a reference does the excess (0.35-2.03 dB) become a comparable misadjustment figure; an "MSE curve" with no reference line has no physical meaning.

---

# Conclusion 結論

本文從最陡下降出發推導了三個自適應演算法，並且把「比較」這件事本身做成了可量測的對象。讀者現在應能：

1. 從 $J(\mathbf{w}) = E[d^2] - 2\mathbf{w}^T\mathbf{r} + \mathbf{w}^T\mathbf{R}\mathbf{w}$ 推出梯度與最陡下降更新，並說明 $\mathbf{R}$ 的特徵值分佈如何決定收斂時間（約 $M\kappa$）。
2. 解釋 LMS 的瞬時梯度代換為何成立（$\mathbf{r}-\mathbf{R}\mathbf{w} \approx e[n]\mathbf{x}[n]$），並**推導或引用失調量方程** $\mathcal{M} \approx \mu\mathrm{tr}(\mathbf{R})/(2-\mu\lambda_{\max})$ 及其極限 $\mathcal{M}\approx\mu/2$。
3. 說明 NLMS 為何把穩定條件變成與 $\sigma_x^2$ 無關的 $0<\mu<2$，以及代價是什麼。
4. 說明 RLS 為何與 $\kappa$ 無關地收斂（$\mathbf{R}$ 被遞推正規化），並列出至少三種數值穩定性陷阱與其緩解手段。
5. **量測**一個輸入的 $\kappa$ 以判斷 LMS 是否合適，並說明為何白噪聲示範無法證明任何事。
6. 區分瞬時平方誤差與均方誤差，並說明為何必須畫出誤差功率地板才能比較失調量。
7. 以實測判斷 $\mu$ 的可用範圍，並說明為何 $2/(M\sigma_x^2)$ 是不安全的近似。

下一篇將介紹參數化譜估計方法——AR、MA、ARMA 模型，在有限數據長度下提供比 Welch 方法更高的頻率解析度。

Starting from steepest descent this article derives three adaptive algorithms and turns the *comparison* itself into something measurable. Readers should now be able to:

1. Differentiate $J(\mathbf{w})=E[d^2]-2\mathbf{w}^T\mathbf{r}+\mathbf{w}^T\mathbf{R}\mathbf{w}$ to obtain the steepest-descent update, and explain how the eigenvalue spread of $\mathbf{R}$ sets the settling time (about $M\kappa$).
2. Explain why the LMS gradient substitution is valid ($\mathbf{r}-\mathbf{R}\mathbf{w}\approx e[n]\mathbf{x}[n]$), and state or derive the misadjustment equation $\mathcal{M}\approx\mu\mathrm{tr}(\mathbf{R})/(2-\mu\lambda_{\max})$ with its $\mathcal{M}\approx\mu/2$ limit.
3. Explain why NLMS makes the stability condition $0<\mu<2$ independent of $\sigma_x^2$, and what it costs.
4. Explain why RLS converges independently of $\kappa$ ($\mathbf{R}$ is recursively normalised), and list at least three numerical-stability traps with their remedies.
5. **Measure** a record's $\kappa$ before choosing LMS, and explain why a white-noise demonstration proves nothing.
6. Distinguish the instantaneous squared error from the mean squared error, and explain why an error-power reference line is required before misadjustments can be compared.
7. Determine the usable range of $\mu$ by measurement, and explain why $2/(M\sigma_x^2)$ is an unsafe approximation.

The next article introduces parametric spectral estimation — AR, MA and ARMA models — which give higher frequency resolution than Welch's method with limited data.

---

# Appendix 附錄

## 完整程式碼 Full Code

本章所有程式碼整合在 `scripts/10_adaptive_filtering_demo.py`，產生三張圖：`assets/fig10_convergence.png`、`assets/fig10_coefficients.png`、`assets/fig10_stepsize.png`。腳本依序印出：輸入自相關矩陣的特徵值與條件數、兩條穩定性界線、三種演算法的收斂樣本與最終誤差、未平均 $e[n]^2$ 的 max/median 比值，以及 11 個步長的完整掃描表。修改 `A_POLE` 可直接觀察 $\kappa$ 對三者差距的影響：把 `A_POLE` 設為 0 會回到白噪聲的情形，LMS 與 RLS 的差距隨之消失。

All code from this article is consolidated in `scripts/10_adaptive_filtering_demo.py`, which produces three figures: `assets/fig10_convergence.png`, `assets/fig10_coefficients.png` and `assets/fig10_stepsize.png`. It prints, in order: the eigenvalues of the input autocorrelation matrix and the condition number, both stability limits, the settling sample and final error of all three algorithms, the max/median ratio of the unaveraged $e[n]^2$, and the full 11-point step-size sweep. Changing `A_POLE` shows the effect of $\kappa$ directly: setting it to 0 returns to the white-noise case and the LMS/RLS gap disappears with it.

> **想看本篇三道練習的完整解答？** 三題都有可執行的程式碼、量測結果表格，以及解釋機制（而非只給數字）的段落：[10_solutions.md 練習解答 →](../../solutions/10_solutions.md)

> **Looking for the worked solutions to this article's three exercises?** Each has runnable code, the measured numbers, and a section on the mechanism rather than just the value: [the solutions →](../../solutions/10_solutions.md)

## 建議練習 Suggested Exercises

1. **把 $\kappa$ 掃描一遍，畫出「收斂樣本數對 $\kappa$」的曲線。** 令 `A_POLE` 依序取 0.0, 0.3, 0.5, 0.7, 0.8, 0.9，每個值都量測 LMS、NLMS、RLS 的收斂樣本（門檻 $\|\mathbf{w}-\mathbf{w}^\ast\|_2 < 10^{-2}$）。你會看到 LMS 的收斂樣本數隨 $\kappa$ **近似線性**增長（$\kappa$ 從 1.17 增到約 361 時，收斂樣本從約 10 增到數百），而 RLS 幾乎不變——這就是「RLS 把 $\mathbf{R}$ 正規化掉」的實證。同時注意 `MU_BOUND = 2/lambda_max` 隨 $\kappa$ 下降：$A_POLE = 0.9$ 時 LMS 的可用 $\mu$ 會小到不可用，這時只有 NLMS 與 RLS 是可行的選擇。

   **Sweep $\kappa$ and plot settling time against it.** Set `A_POLE` to 0.0, 0.3, 0.5, 0.7, 0.8, 0.9 in turn and measure the settling sample (threshold $\lVert\mathbf{w}-\mathbf{w}^\ast\rVert_2<10^{-2}$) for LMS, NLMS and RLS. The LMS settling count grows approximately **linearly** in $\kappa$ while RLS barely moves — direct evidence that RLS normalises $\mathbf{R}$ away. Watch `MU_BOUND = 2/lambda_max` fall with $\kappa$: at $A_POLE=0.9$ the usable LMS range becomes so small that NLMS and RLS are the only viable choices.

2. **量測 RLS 的數值對稱性誤差，並示範 Joseph 形式。** 在 `rls()` 的每次 $\mathbf{P}$ 更新之後加入 `asym = np.trace(np.abs(P - P.T)) / np.trace(np.abs(P))` 並印出它對 $n$ 的變化。你會看到 $\mathbf{P}$ 的非對稱性隨樣本數緩慢累積。接著把更新式換成 Joseph 形式 $\mathbf{P} \leftarrow \lambda^{-1}(\mathbf{P} - \mathbf{k}\mathbf{k}^T/(\lambda+\mathbf{x}^T\mathbf{P}\mathbf{x}))$，比較兩者在 2000 步後的殘餘誤差。最後把 `lam` 從 0.99 逐一提高到 0.999、0.9999、0.99999，找出 $\mathbf{P}$ 開始溢出（在 64 位元下約 1e308）時的樣本數，並說明為何 $\lambda \approx 1$ 在嵌入式系統上特別危險。

   **Measure RLS's symmetry error and try the Joseph form.** After each $\mathbf{P}$ update, print `asym = trace(abs(P - P.T)) / trace(abs(P))` and watch it accumulate. Then swap in the Joseph update $\mathbf{P} \leftarrow \lambda^{-1}(\mathbf{P}-\mathbf{k}\mathbf{k}^T/(\lambda+\mathbf{x}^T\mathbf{P}\mathbf{x}))$ and compare the residual error after 2000 steps. Finally raise `lam` from 0.99 through 0.999, 0.9999 and 0.99999, find the sample at which $\mathbf{P}$ overflows 64-bit range, and explain why $\lambda\approx1$ is especially dangerous on embedded systems.

3. **量測失調量對 $\mu$ 的線性關係，並檢查它是否與 $\mathrm{tr}(\mathbf{R})$ 成正比。** 用本腳本的 LMS 掃描結果，在 $\mu \in [0.005,\,0.03]$ 這個可用區間內取樣，畫出「EWMA 地板相對噪聲地板的 dB」對 $\mu$ 的曲線，並與理論式 $\mu\,\mathrm{tr}(\mathbf{R})/(2-\mu\lambda_{\max})$ 疊在一起。然後把 `SIGMA_V` 從 0.01 改到 0.1（地板變 100 倍）再掃一次：理論式預測兩條 dB 曲線會**垂直平移** $\Delta = 20\log_{10}(100) = 20$ dB，因為失調量是相對量。實測結果應該確認這一點——這也是「失調量與地板無關、只與 $\mu$ 有關」這個定義的實測意義。

   **Check that misadjustment is linear in $\mu$ and independent of the floor.** Using the LMS sweep, plot "steady-state EWMA floor in dB above the noise floor" against $\mu$ over the usable range $\mu\in[0.005,0.03]$, and overlay the theory $\mu\mathrm{tr}(\mathbf{R})/(2-\mu\lambda_{\max})$. Then change `SIGMA_V` from 0.01 to 0.1 (a 100x higher floor) and repeat: theory predicts the two dB curves are **vertically offset** by $20\log_{10}100 = 20$ dB, because misadjustment is a relative quantity. The measurement should confirm it — which is the measured meaning of "misadjustment depends on $\mu$, not on the floor".

## 參考文獻 References

- Widrow, B. & Stearns, S. D. *Adaptive Signal Processing*. Prentice Hall, 1985. (The classic text: steepest descent, LMS, misadjustment)
- Haykin, S. *Adaptive Filter Theory*. Pearson, 2002. (Chapters 2 and 5: convergence analysis, misadjustment, RLS)
- Sayed, A. H. & Yuk, T. C. "Analysis of steady-state error behavior of the normalized LMS algorithm." *IEEE Transactions on Signal Processing*, 37(3): 366–378, 1989.
- Sayed, A. H. *Adaptive Filters*. Wiley, 2008. (Modern treatment, including RLS numerical conditioning and square-root algorithms)
- Ljung, L. *System Identification: Theory for the User*. Prentice Hall, 1999. (Chapters 6 and 10: prediction-error methods and the conditioning of the correlation matrix)
- Goda, K. & Singh, M. K. *Numerical Recipes*. Cambridge University Press. (Exponentially weighted recursions and their numerical properties)
