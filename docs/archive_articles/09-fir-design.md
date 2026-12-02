---
title_en: "FIR Filter Design Methods (Part 9)"
title: "FIR 濾波器設計方法（系列第九篇）"
author: "Signal Processing Team"
date: "2026-05-16"
layout: article
tags:
  - signal-processing
  - fir-filter
  - filter-design
  - linear-phase
  - python
---

> **← [上一篇：統計訊號處理與 PSD 估計](08-statistical-psd.md) | [系列目錄](../../README.md) | [下一篇：自適應濾波 →](10-adaptive-filtering.md)**

> **← [Previous: Statistical Signal Processing and PSD Estimation](08-statistical-psd.md) | [Series index](../../README.md) | [Next: Adaptive Filtering →](10-adaptive-filtering.md)**

# Abstract 摘要

本篇系統性地介紹 FIR（有限脈衝響應）濾波器的兩種設計方法，並把每一個數字都變成可量測、可反駁的東西。理論部分先**完整推導線性相位的充分條件**——注意是「充分」而非「充要」：係數**對稱或反對稱**都能給出精確線性相位，這對應四種線性相位類型 Type I–IV，而本文以「$H(\pi) = \sum_n h[n](-1)^n$ 的配對消去」直接推導出各類型在 DC 與 Nyquist 的強制零點，並以 -306 至 -330 dB 的實測值確認。其次推導理想響應的**幅度縮放因子 $\omega_c/\pi$**（漏掉它會讓通帶增益多出 $\pi/\omega_c = 5$，即 +13.979 dB），並指出窗函數法的截止頻率定義在 **-6 dB 點而非 -3 dB 點**。實作部分對四種窗函數與 Parks–McClellan 在**完全相同**的 $M = 165$ 抽頭（階數 164、Type I）下比較，實測阻帶衰減、通帶漣波與過渡帶寬；並**公開** `weight=[1, 10]` 這個常被隱藏的代價——它用 9.56 dB 的通帶漣波換來 10.50 dB 的阻帶深度。最後以量測的「階數效率」曲線說明 Parks–McClellan 為何是實務預設。

This article introduces the two systematic FIR design methods and turns every number into something measurable and falsifiable. The theory first derives the **sufficient** condition for linear phase — note "sufficient", not "necessary and sufficient": coefficients that are **symmetric or antisymmetric** both give exact linear phase, which is the four linear-phase Types I–IV. We derive which corner zeros each type is forced to have directly from the pairing in $H(\pi) = \sum_n h[n](-1)^n$, and confirm them at -306 to -330 dB. Next we derive the **amplitude-scaling factor $\omega_c/\pi$** of the ideal response (omit it and the passband gain is off by $\pi/\omega_c = 5$, i.e. +13.979 dB), and note that the window method places its cutoff at the **-6 dB point, not the -3 dB point**. The implementation compares four windows and Parks-McClellan at **identical** $M = 165$ taps (order 164, Type I) and measures stopband attenuation, passband ripple and transition width for each; it also **discloses** the frequently hidden cost of `weight=[1, 10]`, which trades 9.56 dB of passband ripple for 10.50 dB of stopband depth. A measured order-efficiency curve closes the article by explaining why Parks-McClellan is the practical default.

---

# Introduction 引言

在第三篇中，我們使用 `scipy.signal.butter` 設計了 IIR 濾波器。IIR 的優勢在於用較低的階數實現陡峭的衰減，但其非線性相位在某些應用中不可接受——音頻的相位失真會改變音色，影像的相位失真會造成邊緣偏移。

FIR 用階數效率換來兩個性質：**線性相位**（保持波形形狀）與**無條件穩定**（所有極點都在原點，誤差永不振盪）。但「FIR 有線性相位」這句話在實務上太粗：它只在係數滿足特定對稱性時成立，而且不同的對稱性搭配不同的長度奇偶，會強制出不同的零點——這些差別直接決定了你的濾波器能不能在 Nyquist 處有增益。

本篇的組織方式刻意與第三、四篇不同：**先給可反駁的量測，再給解釋**。文中每一個 dB 數字都由 `scripts/09_fir_design_demo.py` 從實際設計出來的濾波器量測並印出，包括四種窗函數的阻帶衰減、通帶漣波、過渡帶寬，以及 Parks-McClellan 在兩組權重下的漣波與深度。若你對某個數字有疑問，可以修改腳本的一個參數重新量測，而不必相信本文。

In Article 3 we used `scipy.signal.butter` to design IIR filters. IIR reaches steep roll-off at low order, but its nonlinear phase is unacceptable in some applications — phase distortion alters audio timbre and shifts image edges.

FIR trades order efficiency for two properties: **linear phase** (waveform shape is preserved) and **unconditional stability** (all poles at the origin, so errors never ring). But "an FIR has linear phase" is too coarse a statement for practice: it holds only when the coefficients satisfy a specific symmetry, and different symmetries combined with different length parities force different zeros — and those differences decide whether your filter can have gain at Nyquist.

This article is organised differently from Articles 03 and 04 on purpose: **falsifiable measurement first, explanation second**. Every dB figure below is measured from the realised filter and printed by `scripts/09_fir_design_demo.py`, including the stopband attenuation, passband ripple and transition width of all four windows and the ripple/depth of Parks-McClellan under two weight vectors. If you doubt a number, change one parameter in the script and re-measure rather than trusting the prose.

---

# Theory Background 理論背景

## FIR 的基本結構與線性相位的充分條件 Basic Structure and the Sufficient Condition for Linear Phase

$M$ 抽頭的因果 FIR 濾波器差分方程式只有前饋項：

$$
y[n] = \sum_{k=0}^{M-1} b_k \, x[n-k], \qquad H(z) = \sum_{k=0}^{M-1} b_k \, z^{-k}
$$

分母為 1，因此所有極點都在 $z = 0$（$M-1$ 個），濾波器**無條件穩定**：任何有限輸入產生的輸出都有界，誤差永不振盪。這是 FIR 相對 IIR 最硬的優勢。

線性相位的**充分**條件是係數對稱或反對稱：

$$
h[n] = \tfrac{1}{2}\,(\,h[n] + h[M-1-n]\,)
$$

具體地說，若對某個 $\beta$ 有

$$
h[n] = \beta\, h[M-1-n], \qquad \beta = +1 \ (\text{對稱}) \quad\text{或}\quad \beta = -1 \ (\text{反對稱})
$$

把 $H(e^{j\omega})$ 依 $n$ 與 $M-1-n$ 配對：

$$
\begin{aligned}
H(e^{j\omega}) &= \sum_{n=0}^{M-1} h[n] e^{-j\omega n} \\
&= e^{-j\omega(M-1)/2} \sum_{n=0}^{M-1} h[n]\, e^{-j\omega\left(n - \frac{M-1}{2}\right)}
\end{aligned}
$$

括號內的和使用 $h[M-1-n] = \beta h[n]$ 配對後只剩 $\cos$ 或 $\sin$：

$$
H(e^{j\omega}) = \begin{cases}
e^{-j\omega(M-1)/2}\,A(\omega), & \beta = +1 \quad (A \text{ 為實函數})\\[4pt]
e^{-j\omega(M-1)/2}\,jB(\omega), & \beta = -1 \quad (B \text{ 為實函數})
\end{cases}
$$

兩種情況下相位都是 $\phi(\omega) = -\omega(M-1)/2 + \text{const}$，因此群延遲為**常數**：

$$
\tau_g(\omega) = -\frac{\mathrm{d}\phi}{\mathrm{d}\omega} = \frac{M-1}{2} \quad [\text{samples}]
$$

**這裡有一個必須說清楚的措辭問題**：「係數對稱是線性相位的充要條件」是錯的。對稱是**充分**條件；真正的條件是「對稱**或**反對稱」，也就是 $\beta = \pm1$。反對稱濾波器（例如理想微分的離散版本）同樣有精確線性相位。把充要條件寫成「對稱」會讓人以為反對稱濾波器沒有線性相位，而實際上微分類濾波器正是最常見的線性相位濾波器之一。本文的實作會把四種類型都做出來並量測其群延遲。

$M$ 為因果 FIR 的差異性必須寫清楚：$M$ 是**抽頭數**（係數個數），**階數**是 $M-1$。`scipy.signal.firwin(165, ...)` 回傳 165 個係數、階數 164；`remez(166, ...)` 回傳 166 個係數、階數 165。這一抽之差在文獻裡經常造成「相同階數」的假比較——本篇兩種方法都在 $M = 165$（階數 164）上設計，兩者都是 Type I。

An $M$-tap causal FIR has feedforward terms only. Its denominator is 1, so all $M-1$ poles sit at $z = 0$ and the filter is **unconditionally stable**: any finite input produces a bounded output and errors never ring. That is FIR's hardest advantage over IIR.

The **sufficient** condition for linear phase is that the coefficients be symmetric or antisymmetric. Writing $h[M-1-n] = \beta h[n]$ with $\beta = \pm1$ and pairing the terms of $H(e^{j\omega})$ about the centre tap $(M-1)/2$ leaves only a cosine ($\beta=+1$) or a sine ($\beta=-1$) sum, so the phase is $-\omega(M-1)/2 + \text{const}$ and the group delay is the constant $(M-1)/2$.

**A wording point that must not be glossed over**: "symmetric coefficients are necessary and sufficient for linear phase" is false. Symmetry is *sufficient*; the actual condition is "symmetric **or** antisymmetric", i.e. $\beta = \pm1$. Antisymmetric filters — the discrete ideal differentiator being the standard example — also have exact linear phase. Writing the condition as "symmetric" makes one think antisymmetric filters lack linear phase, when in fact differentiators are among the most common linear-phase filters. The script builds all four types and measures their group delay.

$M$ counts **taps** (coefficients); the **order** is $M-1$. `firwin(165, ...)` returns 165 coefficients, order 164; `remez(166, ...)` returns 166, order 165. That one-tap difference is the source of many bogus "same order" comparisons — here both families are designed at $M = 165$ (order 164), both Type I.

## 四種線性相位類型與其強制零點 The Four Linear-Phase Types and Their Forced Zeros

把「對稱／反對稱」與「$M$ 的奇偶」組合起來，就得到四種類型。關鍵問題是：哪些零點是**被迫**存在的？

直接從兩個角落的響應看：

$$
H(0) = \sum_{n=0}^{M-1} h[n], \qquad H(\pi) = \sum_{n=0}^{M-1} h[n]\,(-1)^n
$$

兩者都是對 $n$ 與 $M-1-n$ 的**配對和**，因此能否消去只取決於奇偶性與對稱性：

- **$H(0)$**：若反對稱（任何奇偶），則 $h[n] + h[M-1-n] = 0$，每一對都消去 → **強制零點在 DC**。若對稱（任何奇偶），則和為 $2\sum h[n]$，一般不為零。
- **$H(\pi)$**：注意 $(-1)^{M-1-n} = (-1)^{M-1}\,(-1)^n$。
  - $M$ **偶**、**對稱**：$(-1)^{M-1-n} = -(-1)^n$，故 $h[n](-1)^n + h[M-1-n](-1)^{M-1-n} = h[n](-1)^n - h[n](-1)^n = 0$ → **強制零點在 Nyquist**。
  - $M$ **奇**、**反對稱**：$(-1)^{M-1-n} = +(-1)^n$，故該和為 $h[n](-1)^n + (-h[n])(-1)^n = 0$ → **同樣強制零點在 Nyquist**。

| 類型 | 對稱性 | $M$ | 自由參數 | DC | Nyquist | $\tau_g$ |
|------|--------|-----|---------|-----|---------|---------|
| **Type I** | 對稱 | 奇 | $(M+1)/2$ | — | — | $(M-1)/2$ |
| **Type II** | 對稱 | 偶 | $M/2$ | — | **0（強制）** | $(M-1)/2$ |
| **Type III** | 反對稱 | 奇 | $(M-1)/2$ | **0（強制）** | **0（強制）** | $(M-1)/2$ |
| **Type IV** | 反對稱 | 偶 | $M/2$ | **0（強制）** | — | $(M-1)/2$ |

這裡必須誠實指出：**關於 Type III 與 Type IV 的角落零點，次級文獻的說法並不一致**。上表是由上面的配對推導得出，並且由腳本以隨機係數直接驗證（見 Results）。Type IV 的 $H(\pi) = 2\sum_{n<M/2} h[n](-1)^n$ 一般不為零——一個最簡單的反例是 $M=4$ 的 $h=[a,b,-b,-a]$，其 $H(\pi) = 2(a-b)$；只有 $a=b$ 時才會消去。所以「Type IV 在 Nyquist 有強制零點」的說法是不對的。

工程上的後果：

1. **奇數長度是預設選擇**。Type II 與 Type IV 的 $\tau_g = (M-1)/2$ 是**半個樣本**（例如 $M=34$ 給出 16.5 samples）。對多數取樣系統，半樣本延遲無法用整數延遲線補償，所以規格驅動的設計通常取奇數抽頭。
2. **想要 Nyquist 處的增益就不能用偶數長度**。例如以 Nyquist 附近的能量做特徵的高通濾波器，必須用奇數長度。
3. **Type III/IV 給出高通或微分特性**，因為它們在 DC 有強制零點——這正是「反對稱 = 線性相位微分器」的來源。

Combining "symmetric/antisymmetric" with "parity of $M$" gives the four types. The question that matters is which zeros are **forced**. Both corner responses are pair sums over $n$ and $M-1-n$, so cancellation depends only on parity and symmetry: antisymmetry of either parity forces $H(0)=0$; even length with symmetry *or* odd length with antisymmetry forces $H(\pi)=0$.

| Type | Symmetry | $M$ | Free parameters | DC | Nyquist | $\tau_g$ |
|------|----------|-----|-----------------|----|---------|----------|
| **Type I** | symmetric | odd | $(M+1)/2$ | — | — | $(M-1)/2$ |
| **Type II** | symmetric | even | $M/2$ | — | **0 (forced)** | $(M-1)/2$ |
| **Type III** | antisymmetric | odd | $(M-1)/2$ | **0 (forced)** | **0 (forced)** | $(M-1)/2$ |
| **Type IV** | antisymmetric | even | $M/2$ | **0 (forced)** | — | $(M-1)/2$ |

Here one point deserves honesty: **secondary sources disagree about the corner zeros of Types III and IV**. The table above follows from the pairing argument and is verified directly by the script with random coefficients. For Type IV, $H(\pi) = 2\sum_{n<M/2}h[n](-1)^n$ is generally non-zero — the minimal counterexample is $M=4$ with $h=[a,b,-b,-a]$, whose $H(\pi)=2(a-b)$; it cancels only when $a=b$. The widespread claim that Type IV has a forced Nyquist zero is therefore incorrect.

The engineering consequences: odd lengths are the default because Types II and IV give a **half-sample** delay ($M=34 \Rightarrow 16.5$ samples) that no integer delay line can compensate; any filter needing gain at Nyquist must use an odd length; and Types III/IV give high-pass or differentiation behaviour precisely because their DC zero is forced — that is where "antisymmetric = linear-phase differentiator" comes from.

## 理想濾波器、幅度縮放與吉布斯現象 Ideal Filters, Amplitude Scaling and Gibbs

理想低通的頻率響應與其反傅立葉變換為

$$
H_d(e^{j\omega}) = \begin{cases} 1, & |\omega| \le \omega_c \\ 0, & \text{otherwise} \end{cases}
\qquad\Longrightarrow\qquad
h_d[n] = \frac{1}{2\pi}\int_{-\omega_c}^{\omega_c} e^{j\omega n}\, d\omega = \frac{\sin(\omega_c n)}{\pi n}
$$

**幅度縮放的細節常被漏掉。** 上式可以寫成

$$
h_d[n] = \frac{\omega_c}{\pi}\;\mathrm{sinc}\!\left(\frac{\omega_c\, n}{\pi}\right),
\qquad \mathrm{sinc}(u) = \frac{\sin \pi u}{\pi u}
$$

其中 $\omega_c/\pi$ **不是可省略的常數**。少了它，$h[n] = \mathrm{sinc}(\omega_c n/\pi)$ 的直流增益是

$$
\sum_n \mathrm{sinc}\!\left(\tfrac{\omega_c n}{\pi}\right) = \frac{\pi}{\omega_c}
$$

對 $f_c = 100$ Hz、$f_s = 1000$ Hz，$\omega_c = 0.628319$ rad/sample，$\pi/\omega_c = 5$，也就是**通帶增益整整多了 +13.979 dB**。腳本以 4001 點截斷直接量測：未縮放時 $|H(0)| = 4.99755$（+13.975 dB），乘上 $\omega_c/\pi$ 後 $|H(0)| = 0.99951$（-0.004 dB）。`scipy.signal.firwin` 內部已替你乘上這個因子，這也是為什麼它給出的通帶增益是 1 而你手寫的版本不是。

$h_d[n]$ 無限長且非因果，必須截斷。截斷造成時域不連續，於是頻域出現**吉布斯現象**：截止頻率附近約 9% 的過衝，長度增加時只會變窄、不會變小。加窗是標準解法。

The ideal low-pass and its inverse transform are as given above. Writing the impulse response as $(\omega_c/\pi)\,\mathrm{sinc}(\omega_c n/\pi)$ exposes a detail that is routinely skipped: **the factor $\omega_c/\pi$ is not optional**. Dropping it leaves a DC gain of $\pi/\omega_c = 5$ for $f_c = 100$ Hz at $f_s = 1000$ Hz, i.e. **+13.979 dB of excess passband gain**. The script measures both directly on a 4001-point truncation: 4.99755 (+13.975 dB) unscaled against 0.99951 (-0.004 dB) scaled. `firwin` applies the factor internally, which is why its passband gain is 1 and a hand-rolled version's is not.

Truncating the infinite, non-causal $h_d[n]$ creates a time-domain discontinuity and hence the Gibbs phenomenon: roughly 9% overshoot near the cutoff that narrows but never shrinks as the length grows. Windowing is the standard remedy.

## 窗函數法與過渡帶的代價 The Window Method and the Price of the Transition Band

窗函數法把理想響應乘上窗 $w[n]$：

$$
h[n] = h_d[n]\; w[n], \quad n = 0, 1, \dots, M-1
$$

第二篇已量測四種窗的主瓣寬度與旁瓣峰值。把它們接到濾波器設計上，得到一個關鍵的取捨：**主瓣越寬，過渡帶越寬，但旁瓣地板越低**。

這裡有兩個容易被誤用的量測慣例，本文都明確標示：

1. **窗函數法的截止頻率定義在 -6 dB 點，不是 -3 dB 點。** `firwin(M, f_c, fs=fs)` 的 $f_c$ 落在響應穿越 -6 dB 的位置。腳本實測四種窗的 $f(-6\,\mathrm{dB})$ 皆為 99.983–100.013 Hz，與名義值 100 Hz 的誤差不超過 0.017 Hz；但 $f(-3\,\mathrm{dB})$ 只有 96.845–98.726 Hz，**比 $f_c$ 低 1.3% 至 3.2%**，且比值隨窗而變（0.9871 / 0.9737 / 0.9756 / 0.9686）。若規格書要求「-3 dB 截止在 100 Hz」，用海明窗必須傳 `cutoff = 102.50 Hz`。
2. **同一抽頭數下，「阻帶邊緣的衰減」與「遠端阻帶的地板」是兩個不同的量。** 前者是規格關心的（在指定的 $f_s$ 處最差多少），後者才對應窗自身的旁瓣層級（第二篇表格量測的東西）。在 $M=165$ 時兩者對布萊克曼窗相差 96 dB，因為布萊克曼的過渡帶極寬（其 -30 dB 點已在 110.18 Hz），規格的阻帶邊緣仍落在斜坡上。

第二篇的窗表格給出旁瓣峰值 -13.26 / -31.48 / -42.68 / -58.12 dB（矩形／漢寧／海明／布萊克曼），這是**三項** `scipy.signal.blackman` 的值，也是正確的值。本文舊版曾引用「布萊克曼 -74 dB」，該數字對不上任何一種 SciPy 內建窗，本文已依實測值更正。

The window method multiplies the ideal response by $w[n]$. Article 02 measured the four windows' main-lobe widths and peak side lobes; connecting those to filter design gives the trade: **a wider main lobe means a wider transition band but a lower side-lobe floor**.

Two measurement conventions must be stated explicitly, because both are routinely mishandled:

1. **The window method's cutoff is the -6 dB point, not the -3 dB point.** Measured, all four windows put $f(-6\,\mathrm{dB})$ between 99.983 and 100.013 Hz — within 0.017 Hz of nominal — while $f(-3\,\mathrm{dB})$ is only 96.845 to 98.726 Hz, i.e. 1.3% to 3.2% *below* $f_c$, with a window-dependent ratio (0.9871 / 0.9737 / 0.9756 / 0.9686). If a specification says "-3 dB cutoff at 100 Hz", a Hamming design needs `cutoff = 102.50 Hz`.
2. **At fixed length, the attenuation at the specified stopband edge and the far-stopband floor are different quantities.** The first is what a specification asks for; the second corresponds to the window's own side-lobe level, which is what Article 02's table measures. At $M=165$ the two differ by 96 dB for Blackman, because its transition band is so wide that its -30 dB point is already at 110.18 Hz and the specified stopband edge is still on the skirt.

Article 02's window table gives peak side lobes of -13.26 / -31.48 / -42.68 / -58.12 dB for rectangular / Hann / Hamming / Blackman — these are the values of the three-term `scipy.signal.blackman`, and they are the correct ones. An earlier version of this article quoted "Blackman -74 dB", which matches no SciPy window; the figure has been corrected to the measured value.

## Parks-McClellan（Remez）演算法與交替定理 Parks-McClellan and the Alternation Theorem

Parks-McClellan（又稱 Remez 交換）以 minimax 準則設計：

$$
\min_{\mathbf{b}}\; \max_{\omega} \max_{i} \left| \frac{W_i\left(H(e^{j\omega}) - H_{d,i}(e^{j\omega})\right)}{E_i} \right|
$$

其中 $W_i$ 是各帶權重、$E_i$ 是各帶期望誤差。解的特徵是**等漣波**：通帶與阻帶的漣波在交替的頻點上取到同一個界 $\delta$，並且通帶與阻帶的**加權**漣波相等，即 $W_{\text{pb}}\delta_{\text{pb}} = W_{\text{sb}}\delta_{\text{sb}}$。這就是為什麼 `weight=[1, 10]` 必然同時改變兩個漣波——它們是同一個預算的兩種花法。

交替定理（de la Vallée-Poussin）給出最優性的判準：若加權誤差在**至少 $L+2$ 個**頻點上交替取到 $\pm\delta$（$L$ 為獨立過渡帶數目），該解即為最優。單帶低通（$L=1$）因此需要至少 3 個交替極值。

相對窗函數法，Parks-McClellan 的優勢是**階數效率**：在相同抽頭數下過渡帶更窄，或在相同過渡帶下抽頭更少。

The Parks-McClellan (Remez exchange) algorithm minimises the weighted maximum error. The solution is **equiripple**: the ripples hit the same bound $\delta$ at alternating frequencies, and the *weighted* ripples are equal, $W_{\text{pb}}\delta_{\text{pb}} = W_{\text{sb}}\delta_{\text{sb}}$. That identity is exactly why `weight=[1, 10]` necessarily changes both ripples — they are two ways of spending one budget. The de la Vallée-Poussin alternation theorem certifies optimality: the weighted error must attain $\pm\delta$ at at least $L+2$ alternating frequencies, so a single-transition-band low-pass needs at least three.

Against the window method the advantage is **order efficiency**: a narrower transition band at the same length, or fewer taps for the same transition band.

---

# Materials & Methods 材料與方法

**規格**（全篇所有設計共用同一份）：$f_s = 1000$ Hz、截止頻率 100 Hz、標稱過渡帶 20 Hz，故**通帶 0–90 Hz、阻帶 110–500 Hz**。兩種方法都在 **$M = 165$ 抽頭（階數 164，Type I）** 上設計。

**工具**：NumPy 用於陣列運算；SciPy 的 `firwin`（窗函數法）、`remez`（Parks-McClellan）、`freqz`（響應）、`group_delay`（群延遲）、`get_window`（窗，注意 `fftbins=False` 才是對稱窗）、`np.correlate`（時域延遲的獨立驗證）。樣式、色彩語意與存檔政策取自共用的 `scripts/theme.py`。

**實作要點**：
1. 以 **65536 點**的 `freqz` 網格量測每一個設計的**通帶中位數、峰對峰漣波、指定阻帶邊緣的最大衰減、遠端（300–500 Hz）阻帶地板、-3 dB 與 -6 dB 頻率、以及過渡帶寬度**。過渡帶寬度定義為 -6 dB 點與「半衰減點」（通帶中位數減去阻帶衰減的一半）之間的距離：兩個位準都落在同一段陡峭斜坡上，因此對窗函數設計（斜坡而非乾淨的帶）與等漣波設計（過渡帶置中）都有定義。
2. **同時報告兩個阻帶數字**並解釋為何對深窗會相差數十 dB（見 Theory）。這是把本文與第二篇的窗表格接起來的關鍵。
3. 明確量測並公開 `weight=[1, 10]` 的代價：在同一 $M$ 下比較等權重與加權兩種設計的漣波與深度，並以差值量化。
4. 以**結構性實驗**（隨機係數、$M$ = 8/9、對稱與反對稱）與**真實窗函數設計**（$M$ = 33/34）兩種方式驗證四種類型的強制零點，並在精確的 $f=0$ 與 $f=f_s/2$ 上求值（不使用會把真零點截斷在 -240 dB 的對數地板）。
5. 群延遲以**三種獨立方式**量測：理論值 $(M-1)/2$、`scipy.signal.group_delay`、以及把白雜訊送進濾波器後量測互相關峰（時域驗證，不依賴相位計算）。
6. 以 **41 至 641 抽頭的掃描**量測「達到 -60 dB 阻帶衰減所需的抽頭數」，並註明窗函數法的曲線會在窗自身旁瓣地板處出現平台、因此並非單調。

**Data**: one specification for every design — $f_s = 1000$ Hz, cutoff 100 Hz, nominal transition 20 Hz, hence passband 0–90 Hz and stopband 110–500 Hz. Both families are designed at **$M = 165$ taps (order 164, Type I)**.

**Tools**: NumPy; SciPy's `firwin`, `remez`, `freqz`, `group_delay`, `get_window` (note `fftbins=False` for the *symmetric* window) and `np.correlate` for an independent time-domain delay check. Styling, colour semantics and savefig policy come from the shared `scripts/theme.py`.

**Implementation highlights**:
1. Every design is measured on a **65536-point** `freqz` grid: passband median, peak-to-peak ripple, worst attenuation at the specified stopband edge, far-stopband floor (300–500 Hz), the -3 dB and -6 dB frequencies, and a transition width taken between the -6 dB point and the half-attenuation point.
2. **Two stopband numbers are reported together**, because for a deep window they differ by tens of dB. This is what reconnects the article to Article 02's window table.
3. The cost of `weight=[1, 10]` is measured, not hidden: the same $M$, two weight vectors, ripple and depth quoted as differences.
4. The forced zeros are verified twice — structurally (random coefficients at $M = 8/9$, symmetric and antisymmetric) and with real windowed designs ($M = 33/34$) — evaluated exactly at $f=0$ and $f=f_s/2$ rather than through a dB floor that would clip a true zero at -240 dB.
5. Group delay is measured **three independent ways**: theory, `scipy.signal.group_delay`, and the cross-correlation peak of white noise pushed through the filter.
6. A 41-to-641-tap sweep measures how many taps each method needs for -60 dB, with a note that the window-method curves plateau at the window's own side-lobe floor and are therefore not monotone.

---

# Python Implementation & Visualization 實作與視覺化

完整腳本為 `scripts/09_fir_design_demo.py`。以下為核心結構的節錄；完整內容請直接執行腳本。

The complete script is `scripts/09_fir_design_demo.py`. Below is an excerpt of its core structure; run the script for the full version.

```python
import numpy as np
from scipy.signal import firwin, freqz, get_window, group_delay, remez
import theme                      # shared style, colours and savefig policy

theme.apply_theme()
np.random.seed(42)

FS, CUTOFF, TRANSITION = 1000.0, 100.0, 20.0
F_PASS, F_STOP, NYQUIST = 90.0, 110.0, 500.0
BANDS, DESIRED = [0.0, 90.0, 110.0, 500.0], [1.0, 0.0]
NTAPS = 165                        # 165 taps = order 164 = Type I for BOTH
WORN = 65536                       # 0.0076 Hz measurement grid

def fir_type(h):                   # length parity x symmetry
    tol = 1e-9 * max(1.0, np.max(np.abs(h)))
    antisym = np.max(np.abs(h + h[::-1])) <= tol
    return ("III" if antisym else "I") if h.size % 2 else ("IV" if antisym else "II")

def measure(h):
    """ripple, two stopband numbers, -3/-6 dB points, transition width"""
    f, H = freqz(h, worN=WORN, fs=FS)
    g = theme.mag_db(np.abs(H))
    pb, sb = (f >= 0) & (f <= F_PASS), (f >= F_STOP) & (f <= NYQUIST)
    med = np.median(g[pb]); atten = g[sb].max()
    f6 = crossing(f, g, med - 6.0)               # firwin's convention
    fhalf = crossing(f, g, med + atten / 2.0)
    return dict(ripple_pp=g[pb].ptp(), attenuation=atten,
                far_floor=g[f >= 300.0].max(), f_6db=f6,
                transition=fhalf - f6, ...)

# the ideal low-pass of each type, from its closed form
def ideal_lowpass(kind, M): ...     # I: sin(wc m)/(pi m)   II: + cos terms
                                   # III: odd kernel       IV: sin((1+/-m)wc)
def windowed_lowpass(kind, M):
    h = ideal_lowpass(kind, M); h /= np.max(np.abs(h))
    # fftbins=False: SciPy's DEFAULT window is periodic and NOT symmetric
    # about (M-1)/2, which would destroy the symmetry the type is about
    return h * get_window("hann", M, fftbins=False)

# one length, two families, two weight vectors
h_ham = firwin(NTAPS, CUTOFF, window="hamming", fs=FS)
h_eq  = remez(NTAPS, BANDS, DESIRED, weight=[1.0, 1.0],  fs=FS)
h_wt  = remez(NTAPS, BANDS, DESIRED, weight=[1.0, 10.0], fs=FS)

# group delay, three independent ways
_, gd = group_delay_trace(h_ham)                 # flat at (M-1)/2
probe = np.random.randn(20000)                   # time-domain check
lag = np.argmax(np.correlate(np.convolve(probe, h_ham, "full"), probe, "full")) \
      - (probe.size - 1)
```

![窗函數法在 下的四種窗](assets/fig09_window_method.png)

*Figure 1 — 窗函數法在 $M = 165$ 下的四種窗。(a) 過渡帶區域放大（60–145 Hz）——原本 20 Hz 的過渡帶只佔 0–500 Hz 軸的 4%，圖內以 inset 顯示完整的 0–500 Hz 頻譜；(b) 群延遲：四種設計完全重合於 $(M-1)/2 = 82.0$，與 `group_delay` 的 82.0000 及白雜訊互相關量得的 82 一致*

*Figure 1 — Four windows at $M = 165$. (a) Zoom on the transition band (60-145 Hz) — 20 Hz of transition is only 4% of a 0-500 Hz axis, so the full band is shown in an inset. (b) Group delay: all four designs coincide exactly at $(M-1)/2 = 82.0$, matching `group_delay`'s 82.0000 and the 82 measured by white-noise cross-correlation*

![Parks-McClellan 與窗函數法的三個對照](assets/fig09_pm_vs_window.png)

*Figure 2 — Parks-McClellan 與窗函數法的三個對照。(a) 實測的「阻帶衰減對抽頭數」曲線，標出達到 -60 dB 所需的抽頭數；(b) `weight=[1, 10]` 的代價——三條通帶曲線畫在 ±0.12 dB 上，0.0174 → 0.0523 dB 的漣波差異一目了然；(c) 等漣波交替：通帶內 17 個漣波極值全部落在 ±0.0088 dB 的界上*

*Figure 2 — Three comparisons. (a) Measured stopband attenuation against tap count, marking how many taps each method needs for -60 dB. (b) The `weight=[1, 10]` handicap: three passbands on a +-0.12 dB scale, so the 0.0174 -> 0.0523 dB ripple difference is visible. (c) Equiripple alternation: all 17 passband ripple extrema sit on the +-0.0088 dB bound*

![(a) Hamming 與加權 Parks-McClellan 的脈衝響應疊在一起（單一基線），兩者皆對稱](assets/fig09_impulse.png)

*Figure 3 — (a) Hamming 與加權 Parks-McClellan 的脈衝響應疊在一起（單一基線），兩者皆對稱；(b) 對稱殘差 $|h[n] - h[M-1-n]|$：對稱型恆為 0（Type I），反對稱型為 $2h[n]$（Type III）；(c) 四種類型的幅度響應，DC 與 500 Hz 的強制零點落在 -306 至 -330 dB*

*Figure 3 — (a) The Hamming and weighted Parks-McClellan impulse responses overplotted on a single baseline — both symmetric. (b) The symmetry residual $|h[n]-h[M-1-n]|$: identically zero for Type I, equal to $2h[n]$ for the antisymmetric Type III. (c) The magnitude responses of all four types, with the forced DC and 500 Hz zeros falling between -306 and -330 dB*

---

# Results 結果

**幅度縮放**：$\omega_c = 2\pi \cdot 100/1000 = 0.628319$ rad/sample，$\omega_c/\pi = 0.200000$。在 4001 點的截斷上量測，$h[n] = \mathrm{sinc}(\omega_c n/\pi)$ 的直流增益為 **4.99755（+13.975 dB）**，乘上 $\omega_c/\pi$ 後為 **0.99951（-0.004 dB）**。兩者相差的正是 $\pi/\omega_c = 5.0000$，即 **13.979 dB**。這就是漏掉縮放因子時整個通帶會被放大的倍數。

**四種窗（$M = 165$，全部為 Type I）**：

| 窗函數 | 通帶中位數 (dB) | 漣波 p-p (dB) | 阻帶衰減 @110 Hz | 遠端地板 @300–500 Hz | $f(-3\,\mathrm{dB})$ | $f(-6\,\mathrm{dB})$ | 過渡帶 (Hz) |
|--------|---------------|--------------|-----------------|--------------------|---------------|----------------|------------|
| 矩形 (Rectangular) | -0.0000 | 0.6541 | -25.725 dB | -45.50 dB | 98.726 Hz | 100.013 Hz | 1.728 |
| 漢寧 (Hann) | -0.0001 | 0.0711 | -43.941 dB | -116.51 dB | 97.361 Hz | 99.985 Hz | 6.435 |
| 海明 (Hamming) | +0.0002 | 0.0432 | -50.472 dB | -67.46 dB | 97.553 Hz | 99.989 Hz | 6.784 |
| 布萊克曼 (Blackman) | -0.0000 | 0.3031 | -29.326 dB | -125.43 dB | 96.845 Hz | 99.983 Hz | 5.147 |

四個 $f(-6\,\mathrm{dB})$ 與名義值 100 Hz 的誤差皆在 **0.017 Hz** 以內，確認了 `firwin` 的截止頻率定義在 -6 dB 點。四個 $f(-3\,\mathrm{dB})$/$f(-6\,\mathrm{dB})$ 比值為 0.9871 / 0.9737 / 0.9756 / 0.9686，因此若要把 -3 dB 點放在 100 Hz，海明窗必須傳 `cutoff = 102.50 Hz`。

**兩個阻帶欄位為何相差 96 dB**：「阻帶衰減 @110 Hz」量的是規格指定的阻帶邊緣；「遠端地板 @300–500 Hz」量的是過渡帶之後的地板，也就是第二篇窗表格所對應的旁瓣層級。布萊克曼窗的遠端地板 **-125.43 dB** 是四者中最深的，與第二篇量得的旁瓣排序（-13.26 / -31.48 / -42.68 / -58.12 dB）方向一致；但它的過渡帶太寬——其 -30 dB 點已在 **110.18 Hz**——所以規格邊緣仍在斜坡上，只量到 **-29.326 dB**。漢寧窗則相反：邊緣處 -43.941 dB，遠端 -116.51 dB。**在同一抽頭數下，「最深的窗」不等於「在指定邊緣最好的窗」**，這是本文舊版給出錯誤數字的主要原因。

**同長度的兩種方法（全部 $M = 165$、階數 164、Type I）**：

| 設計 | 漣波 p-p (dB) | 阻帶衰減 @110 Hz | 遠端地板 | 過渡帶 (Hz) |
|------|-------------|-----------------|---------|------------|
| Hamming 窗函數法 | 0.0432 dB | -50.472 dB | -67.46 dB | 6.784 |
| PM 等漣波（1:1） | 0.0174 dB | -59.901 dB | -60.09 dB | 7.351 |
| PM 加權（1:10） | 0.0523 dB | -70.397 dB | -70.42 dB | 8.484 |

**`weight=[1, 10]` 的代價**：相對於等權重的等漣波設計，加權版多出 **10.50 dB** 的阻帶深度，代價是通帶漣波從 0.0174 增為 **0.0523 dB 峰對峰**（即 ±0.0087 → **±0.0262 dB**，比值 9.56 dB）。

（上面的 p-p 半幅是**推導值**；實際在網格上量到的最大漣波極值是未加權設計的 **±0.0088 dB**，
而那正是交替定理讓全部 **17** 個極值落上的界——所以兩個數字在最後一位不同，而兩者都沒錯。）

這正是交替定理的直接後果：通帶與阻帶共用同一個 minimax 預算。注意加權設計的**遠端地板 -70.42 dB 幾乎等於其邊緣值 -70.397 dB**，因為權重把整個阻帶拉平；而未加權的等漣波設計兩者只差 0.19 dB，是真正的「等漣波」。若規格只要求阻帶深度而不要求平坦，用 1:10 是對的；若要求等漣波，用 1:1 才是對的。兩者都不是缺陷，而是同一個最佳化問題的不同取捨。

**四種類型的強制零點**（結構性實驗，隨機係數，精確求值）：

| $M$ | 對稱性 | 類型 | $\|H\|$ @ DC | $\|H\|$ @ 500 Hz |
|----|--------|------|-------------|-----------------|
| 9 | 對稱 | I | +16.74 dB | -16.01 dB |
| 8 | 對稱 | II | +14.63 dB | **-307.33 dB** |
| 9 | 反對稱 | III | **-325.11 dB** | **-321.56 dB** |
| 8 | 反對稱 | IV | **-313.07 dB** | -25.24 dB |

低於 -200 dB 的值代表雙精度捨入層級的**結構性零點**，而 -16.01 與 -25.24 dB 是真正非零的響應。結論正是 Theory 推導的那一組：**Type I 兩個角落皆無強制零點；Type II 在 Nyquist；Type III 在 DC 與 Nyquist；Type IV 在 DC**。

四個真實的窗函數低通設計（漢寧窗，$f_c = 100$ Hz）給出同樣的結論：

| 類型 | $M$ | 奇偶 | 對稱性 | $\tau_g$ (samples) | $\|H\|$ @ DC | $\|H\|$ @ 500 Hz |
|------|-----|------|--------|------------------|-------------|-----------------|
| I | 33 | 奇 | 對稱 | 16.0 | +13.95 dB | -77.97 dB |
| II | 34 | 偶 | 對稱 | 16.5 | +14.10 dB | **-329.86 dB** |
| III | 33 | 奇 | 反對稱 | 16.0 | **-306.69 dB** | **-316.11 dB** |
| IV | 34 | 偶 | 反對稱 | 16.5 | **-308.39 dB** | -69.89 dB |

注意 **Type III 與 Type IV 是反對稱的，卻同樣有精確線性相位**——這就是「對稱只是充分條件」的實證。而 $\tau_g$ 在偶數長度時為半樣本（16.5），這是實務上偏好奇數抽頭的直接原因。

**群延遲**（海明設計，$M = 165$）：理論值 $(M-1)/2 = 82.0000$；`scipy.signal.group_delay` 在 200 Hz 得 82.0000，在 0–490 Hz 的全頻段浮動僅 **$3.5\times10^{-7}$ samples**；把白雜訊送進濾波器後量測互相關峰得到 **82 samples**。三種方式一致，證明對稱係數確實給出常數延遲。（$490$ Hz 以上不列入量測：該處響應約 -130 dB，相位在數值上已無意義。）

**階數效率**（實測，非模型）：達到 $A_{\text{stop}} \le -60$ dB 所需抽頭數為——PM 等漣波 **181**、布萊克曼 **261**、漢寧 **341**、海明 **621**、矩形在 641 抽頭內**無法達成**。相較最深窗的 261 抽頭，Parks-McClellan 省下 **1.44 倍**的抽頭數，等於在同一規格下省下 **40.0 samples** 的群延遲。

這組數字有兩個必須說明的地方。其一，窗函數曲線**不是單調的**：它會在窗自身的旁瓣地板處停滯（海明的遠端地板是 -67.46 dB，所以它在邊緣處的衰減會卡在這個量級附近，直到抽頭數多到讓過渡帶窄到邊緣離開斜坡才會突然改善），這就是海明（621）反而比漢寧（341）慢的原因。其二，「阻帶衰減 @110 Hz」這個判準對深窗有利於快速下降，因此上述比較是**對窗函數法有利的保守估計**：若改用遠端地板作判準，差距會更大。

**Amplitude scaling**: $\omega_c = 0.628319$ rad/sample and $\omega_c/\pi = 0.200000$. On a 4001-point truncation, $h[n] = \mathrm{sinc}(\omega_c n/\pi)$ has $|H(0)| = 4.99755$ (+13.975 dB); after multiplying by $\omega_c/\pi$ it reads 0.99951 (-0.004 dB). The difference is exactly $\pi/\omega_c = 5.0000$, i.e. **13.979 dB** — the factor by which the whole passband would be wrong if the scaling were omitted.

**Four windows at $M = 165$** (all Type I):

| Window | Passband median (dB) | Ripple p-p (dB) | A_stop @110 Hz | Far floor @300-500 Hz | f(-3 dB) | f(-6 dB) | Transition (Hz) |
|--------|---------------------|----------------|-----------------|---------------------|----------|----------|---------------|
| Rectangular | -0.0000 | 0.6541 | -25.725 dB | -45.50 dB | 98.726 Hz | 100.013 Hz | 1.728 |
| Hann | -0.0001 | 0.0711 | -43.941 dB | -116.51 dB | 97.361 Hz | 99.985 Hz | 6.435 |
| Hamming | +0.0002 | 0.0432 | -50.472 dB | -67.46 dB | 97.553 Hz | 99.989 Hz | 6.784 |
| Blackman | -0.0000 | 0.3031 | -29.326 dB | -125.43 dB | 96.845 Hz | 99.983 Hz | 5.147 |

All four $f(-6\,\mathrm{dB})$ are within **0.017 Hz** of the nominal 100 Hz, confirming `firwin`'s -6 dB convention. The $f(-3\,\mathrm{dB})/f(-6\,\mathrm{dB})$ ratios are 0.9871 / 0.9737 / 0.9756 / 0.9686, so a Hamming design needs `cutoff = 102.50 Hz` to place the -3 dB point at 100 Hz.

**Why the two stopband columns differ by 96 dB**: the first is the worst value at the *specified* stopband edge; the second is the floor past the transition band, which is what Article 02's window table measures. Blackman's far floor of **-125.43 dB** is the deepest of the four, consistent with the measured side-lobe ranking (-13.26 / -31.48 / -42.68 / -58.12 dB); but its transition band is so wide — its -30 dB point is already at **110.18 Hz** — that the specified edge is still on the skirt and only reads **-29.326 dB**. Hann is the other way round: -43.941 dB at the edge, -116.51 dB far out. **At a fixed tap count the deepest window is not the best window at the specified edge**, which is the main reason the previous version of this article quoted a wrong number.

**Both families at identical length** (all $M = 165$, order 164, Type I):

| Design | Ripple p-p (dB) | A_stop @110 Hz | Far floor | Transition (Hz) |
|--------|----------------|-----------------|-----------|---------------|
| Hamming window | 0.0432 dB | -50.472 dB | -67.46 dB | 6.784 |
| PM equiripple (1:1) | 0.0174 dB | -59.901 dB | -60.09 dB | 7.351 |
| PM weighted (1:10) | 0.0523 dB | -70.397 dB | -70.42 dB | 8.484 |

**The cost of `weight=[1, 10]`**: versus the unweighted equiripple design it buys **10.50 dB** of extra stopband depth and costs passband ripple rising from 0.0174 to **0.0523 dB** peak-to-peak (+-0.0087 to **+-0.0262 dB**, a factor of 9.56 dB). (The p-p halves above are derived; the largest ripple extremum actually measured on the grid is **+-0.0088 dB** for the unweighted design, which is the bound the equiripple alternation theorem puts all **17** extrema on — hence the two figures differ in the last digit, and neither is wrong.) This is a direct consequence of the alternation theorem: passband and stopband share one minimax budget. Note that the weighted design's far floor (-70.42 dB) is almost equal to its edge value (-70.397 dB), because the weight flattens the whole stopband, whereas the unweighted equiripple design differs by only 0.19 dB — it is the genuinely equiripple one. If the specification only demands depth, 1:10 is correct; if it demands equiripple behaviour, 1:1 is. Neither is a defect; they are two points on one optimisation problem.

**Forced zeros of the four types** (structural test, random coefficients, exact evaluation):

| M | symmetry | type | \|H\| at DC | \|H\| at 500 Hz |
|---|----------|------|-------------|-----------------|
| 9 | symmetric | I | +16.74 dB | -16.01 dB |
| 8 | symmetric | II | +14.63 dB | **-307.33 dB** |
| 9 | antisymmetric | III | **-325.11 dB** | **-321.56 dB** |
| 8 | antisymmetric | IV | **-313.07 dB** | -25.24 dB |

Values below -200 dB are **structural zeros** at the level of double-precision round-off, while -16.01 and -25.24 dB are genuinely non-zero responses. The result matches the derivation exactly: **Type I has no forced corner zero; Type II has one at Nyquist; Type III has them at DC and Nyquist; Type IV has one at DC.**

Four real windowed low-pass designs (Hann window, $f_c = 100$ Hz) reproduce it:

| Type | M | parity | symmetry | tau_g (samples) | \|H\| at DC | \|H\| at 500 Hz |
|------|---|--------|----------|-----------------|-------------|-----------------|
| I | 33 | odd | symmetric | 16.0 | +13.95 dB | -77.97 dB |
| II | 34 | even | symmetric | 16.5 | +14.10 dB | **-329.86 dB** |
| III | 33 | odd | antisymmetric | 16.0 | **-306.69 dB** | **-316.11 dB** |
| IV | 34 | even | antisymmetric | 16.5 | **-308.39 dB** | -69.89 dB |

**Types III and IV are antisymmetric and still have exact linear phase** — the empirical proof that symmetry is only sufficient. And $\tau_g$ is a half sample (16.5) for the even lengths, which is the direct reason odd lengths are preferred in practice.

**Group delay** of the Hamming design: theory $(M-1)/2 = 82.0000$; `scipy.signal.group_delay` gives 82.0000 at 200 Hz and varies by only **$3.5\times10^{-7}$ samples** across 0–490 Hz; white-noise cross-correlation gives **82**. (Above ~490 Hz the response is around -130 dB and the phase is numerically meaningless, so it is excluded.)

**Order efficiency** (measured, not modelled): taps needed for $A_{\text{stop}} \le -60$ dB are PM equiripple **181**, Blackman **261**, Hann **341**, Hamming **621**, and the rectangular window **never reaches it within 641 taps**. Against the deepest window that is a factor of **1.44** in taps, i.e. **40.0 samples** of group delay saved at the same specification.

Two caveats. The window-method curves are **not monotone**: they plateau at the window's own side-lobe floor (Hamming's far floor is -67.46 dB, so its edge attenuation sticks near that level until enough taps narrow the transition band for the edge to leave the skirt), which is why Hamming (621) is slower than Hann (341). And the "@110 Hz" criterion favours the window method's steep drop, so the comparison above is a **conservative estimate in the window method's favour** — using the far floor as the criterion widens the gap.

---

# Discussion 討論

窗函數法與 Parks-McClellan 的取捨不是「簡單 vs 精確」，而是**可否控制**。窗函數法只有兩個旋鈕：窗的種類與抽頭數。它無法獨立控制通帶漣波與阻帶衰減——$M$ 增加時過渡帶變窄，但旁瓣地板是由窗的種類**固定**的，這就是海明窗的衰減在 $M$ 從 241 增到 621 的過程中幾乎不動的原因。Parks-McClellan 提供三個旋鈕：抽頭數、權重、以及各帶邊界的明確位置，因此可以在固定抽頭數下把預算精確地分配到你想要的地方。

**但不要把權重當成免費的旋鈕。** 本文量測到的 10.50 dB 深度對 9.56 dB 漣波，是同一個 minimax 預算的重新分配。真正的問題是「規格允許多少通帶漣波」：若允許 ±0.05 dB，加權是正確的；若需要平坦的阻帶（例如後續還要做誤差補償），1:1 才是正確的。舊版文章把 `weight=[1, 10]` 寫在程式碼裡卻從未揭露其漣波代價，這使得圖上的響應看起來比實際更「免費」。

**關於截止頻率定義的實務建議**：規格書上寫「截止頻率 100 Hz」而不指明衰減量，是本系列反覆出現的錯誤來源。第三篇的 IIR/FIR 對照已經說過一次（-3 dB vs -6 dB），本文把它量化了：窗函數法的 -6 dB 點在名義截止上，而 -3 dB 點低了 1.3–3.2%，且比例隨窗而變。**在規格書上永遠寫「-6 dB 截止」或「-3 dB 截止」，不要只寫「截止」。**

**四種類型在實務上如何選**：需要 Nyquist 處的增益（高頻特徵、能量偵測）→ 奇數長度；需要整數延遲（可串流、即時）→ 奇數長度；需要高通或微分特性而不希望通 DC → Type III（奇數，反對稱）。反過來說，偶數長度唯一的優勢是抽頭數相同時少一個係數——這在多數系統中不值得半個樣本的延遲。

**本文舊版的三個錯誤值得記錄，因為它們都是同一類**：引用了記憶中的表格數字而沒有量測。窗函數的漣波/衰減數字來自第二篇的**旁瓣峰值**，那是窗本身的性質，不是 $M=165$ 的濾波器在**指定阻帶邊緣**的衰減；兩者只在過渡帶足夠窄時才會接近。「同階數」比較的實際抽頭數相差一抽；「對稱是充要條件」則混淆了充分與必要。修正的方法不是更小心地記憶，而是把每個數字變成腳本裡的一行 `print`。

The trade between the window method and Parks-McClellan is not "simple versus precise" but **control**. The window method offers two knobs: the window type and the tap count. It cannot control passband ripple and stopband attenuation independently — increasing $M$ narrows the transition band, but the side-lobe floor is *fixed* by the window type, which is why the Hamming attenuation barely moves while $M$ grows from 241 to 621. Parks-McClellan offers three knobs: taps, weights and explicit band edges, so the budget can be spent exactly where the specification wants it.

**But weights are not a free knob.** The measured 10.50 dB of depth for 9.56 dB of ripple is a reallocation of one minimax budget. The real question is "how much passband ripple does the specification allow?" If it allows +-0.05 dB, weighting is correct; if you need a flat stopband (say, because you will compensate the error later), 1:1 is correct. The previous version of this article put `weight=[1, 10]` in the code without ever disclosing its ripple cost, which made the plotted response look more "free" than it is.

**Practical advice on cutoff conventions**: writing "cutoff 100 Hz" without stating the attenuation level is a recurring source of error in this series. Article 03 raised it for IIR versus FIR (-3 dB versus -6 dB); here it is quantified — the window method's -6 dB point sits at the nominal cutoff while the -3 dB point is 1.3% to 3.2% lower, with a window-dependent ratio. **Always write "-6 dB cutoff" or "-3 dB cutoff" in a specification, never just "cutoff".**

**Choosing among the four types in practice**: need gain at Nyquist (high-frequency features, energy detection) → odd length; need an integer delay (streaming, real time) → odd length; want high-pass or differentiation behaviour without passing DC → Type III (odd, antisymmetric). Conversely, the only advantage of an even length is one fewer coefficient at the same tap count, which in most systems does not justify half a sample of delay.

**The previous version's three errors are worth recording, because they are all the same kind of mistake**: quoting numbers from memory instead of measuring them. The window ripple/attenuation figures came from Article 02's *peak side lobe*, a property of the window itself, not the attenuation of an $M=165$ filter *at the specified stopband edge*; the two agree only when the transition band is narrow enough. The "same order" comparison was one tap apart. And "symmetry is necessary and sufficient" confused sufficient with necessary. The cure is not to remember more carefully but to turn every number into one line of `print` in a script.

---

# Conclusion 結論

本文把 FIR 設計的兩個方法都變成可量測的流程，並把三個常見的說法逐一修正。讀者現在應能：

1. 說明線性相位的**充分**條件是對稱**或**反對稱，並由 $H(0)$ 與 $H(\pi)$ 的配對推導出 Type I–IV 各自在 DC 與 Nyquist 的強制零點；判斷時用「充分」而非「充要」。
2. 解釋 $\omega_c/\pi$ 幅度縮放因子為何不能省略（漏掉會多 +13.979 dB），並說明窗函數法把截止頻率放在 -6 dB 點而非 -3 dB 點，以及兩者之間隨窗而變的 1.3–3.2% 差距。
3. 用 `freqz` 量測一個已實現濾波器的通帶漣波、阻帶衰減與過渡帶寬，並分辨「規格邊緣的衰減」與「遠端阻帶地板」這兩個不同量。
4. 用 `remez` 的權重把 minimax 預算在通帶與阻帶之間重新分配，並**量化**這個取捨而不是假裝它不存在。
5. 區分抽頭數 $M$ 與階數 $M-1$，並在比較兩種設計方法時確保長度與線性相位類型都一致。
6. 說明群延遲 $\tau_g = (M-1)/2$ 為何是 FIR 線性相位的定義式，並以三種獨立方式驗證它。

下一篇將介紹自適應濾波——LMS 與 RLS 演算法，用於處理統計特性隨時間變化的訊號。

This article turned both FIR design methods into a measurable process and corrected three common claims one by one. Readers should now be able to:

1. State that **symmetric *or* antisymmetric** coefficients are *sufficient* for linear phase, derive the forced DC and Nyquist zeros of Types I-IV from the pairing in $H(0)$ and $H(\pi)$, and say "sufficient" rather than "necessary and sufficient".
2. Explain why the $\omega_c/\pi$ amplitude factor cannot be omitted (omitting it costs +13.979 dB), that the window method places its cutoff at the -6 dB point rather than the -3 dB point, and the window-dependent 1.3-3.2% gap between them.
3. Measure passband ripple, stopband attenuation and transition width of a realised filter with `freqz`, and distinguish attenuation at the specified edge from the far-stopband floor.
4. Reallocate the minimax budget between bands with `remez`'s weights and **quantify** that trade-off instead of pretending it is free.
5. Distinguish taps $M$ from order $M-1$, and hold both the length and the linear-phase type fixed when comparing two design methods.
6. Explain why $\tau_g = (M-1)/2$ is the defining identity of linear-phase FIR and verify it three independent ways.

The next article introduces adaptive filters — LMS and RLS — for signals whose statistics change over time.

---

# Appendix 附錄

## 完整程式碼 Full Code

本章所有程式碼整合在 `scripts/09_fir_design_demo.py`，產生三張圖：`assets/fig09_window_method.png`、`assets/fig09_pm_vs_window.png`、`assets/fig09_impulse.png`。腳本內的 `measure()` 是所有表格數值的唯一來源，`fir_type()` 負責分類，`ideal_lowpass()` 與 `windowed_lowpass()` 產生四種類型的真實設計。修改 `CUTOFF`、`TRANSITION` 或 `NTAPS` 即可重新量測整組比較。

All code from this article is consolidated in `scripts/09_fir_design_demo.py`, which produces three figures: `assets/fig09_window_method.png`, `assets/fig09_pm_vs_window.png` and `assets/fig09_impulse.png`. Inside the script, `measure()` is the single source of every table value, `fir_type()` does the classification, and `ideal_lowpass()` / `windowed_lowpass()` build real designs of all four types. Changing `CUTOFF`, `TRANSITION` or `NTAPS` re-measures the whole comparison.

> **想看本篇三道練習的完整解答？** 三題都有可執行的程式碼、量測結果表格，以及解釋機制（而非只給數字）的段落：[09_solutions.md 練習解答 →](../../solutions/09_solutions.md)

> **Looking for the worked solutions to this article's three exercises?** Each has runnable code, the measured numbers, and a section on the mechanism rather than just the value: [the solutions →](../../solutions/09_solutions.md)

## 建議練習 Suggested Exercises

1. **量測「達到同一阻帶衰減所需的抽頭數」，並找出窗函數法曲線的平台位置。** 沿用腳本的 `_atten()` 迴圈，把目標從 -60 dB 改為 -40、-50、-70、-80 dB，對四種窗與 Parks-McClellan 各掃描一次。預期結果是：每條窗函數曲線都會在接近其**遠端地板**處出現水平平台（海明約在 -67 dB、漢寧約在 -116 dB、布萊克曼約在 -125 dB），因為在那個區間內增加抽頭只會讓過渡帶變窄，而規格邊緣仍舊太靠近斜坡。把目標設在平台之上時，抽頭數會呈現階躍式下降——這解釋了為什麼「多加 40 個抽頭完全沒有改善」是窗函數法常見的挫折。Parks-McClellan 的曲線則沒有平台，因為 minimax 解在整個阻帶上是等漣波的。

   **Measure the taps needed for a fixed stopband attenuation and find the plateaus.** Reuse the script's `_atten()` loop, change the target to -40, -50, -70 and -80 dB, and sweep for each of the four windows plus Parks-McClellan. Expect every window curve to flatten out near its own **far floor** (Hamming around -67 dB, Hann around -116 dB, Blackman around -125 dB), because in that region extra taps only narrow the transition band while the specified edge is still too close to the skirt. Targets above a plateau make the tap count drop in steps — which is why "forty more taps and nothing improved" is a familiar window-method frustration. The Parks-McClellan curve has no plateau, because a minimax solution is equiripple across the whole stopband.

2. **用 `firwin` 掃描 Kaiser 窗，把本文的兩個阻帶欄位對照起來。** 對 $\beta = 0, 2, 4, 6, 8, 12$（`get_window(('kaiser', beta), M)`）各設計一個 $M = 165$ 的低通，量測「阻帶衰減 @110 Hz」與「遠端地板 @300–500 Hz」。你會看到 $\beta$ 增大時兩個數字以**不同的速率**下降：遠端地板很快趨近 Kaiser 的理論旁瓣層級，而邊緣值下降得慢得多，因為過渡帶同步變寬。找出使兩者相等的那個 $\beta$——那個設計是「在給定抽頭數下最被動態範圍限制」的工作點。

   **Sweep the Kaiser window and separate the two stopband quantities.** For $\beta = 0, 2, 4, 6, 8, 12$ (`get_window(('kaiser', beta), M)`), design an $M = 165$ low-pass and measure both "attenuation at 110 Hz" and "far floor over 300-500 Hz". The two fall at **different rates** as $\beta$ grows: the far floor approaches the theoretical Kaiser side-lobe level quickly, while the edge value falls slowly because the transition band widens in step. Find the $\beta$ at which they cross — that design is the operating point most limited by dynamic range at a given tap count.

3. **親手破壞並修復對稱性，觀察 Type I-IV 的強制零點如何移動。** 取腳本的 `h_type["I"]`（$M = 33$，對稱），把最後一個係數加上 $0.01$：`h[-1] += 0.01`。用 `freqz` 在 $[0, 500]$ 上量測，你會看到原本在 500 Hz 的 -77.97 dB 立刻變成一個有限值（約 -60 dB 量級），因為不再有配對消去。反過來，把 `h_type["IV"]` 改成偶數長度並強制對稱，觀察 DC 的 -308.39 dB 強制零點消失。再把長度從 33 改成 34，觀察 $\tau_g$ 從 16.0 跳到 16.5——這就是半樣本延遲實際長什麼樣子。

   **Break and repair symmetry, and watch the forced zeros move.** Take the script's `h_type["I"]` ($M = 33$, symmetric) and add `h[-1] += 0.01`. Measure on $[0, 500]$ with `freqz`: the 500 Hz value jumps from -77.97 dB to something finite (of order -60 dB), because the pairing no longer cancels. Conversely, turn `h_type["IV"]` into an even-length symmetric filter and watch its forced -308.39 dB DC zero disappear. Then change the length from 33 to 34 and watch $\tau_g$ jump from 16.0 to 16.5 — that is what a half-sample delay actually looks like.

## 參考文獻 References

- Oppenheim, A. V., Schafer, R. W., & Buck, J. R. *Discrete-Time Signal Processing*. Prentice Hall, 1999. (Chapter 7: linear-phase FIR filters, the four types; Chapter 10: FIR filter design)
- Parks, T. W. & McClellan, J. H. "Chebyshev approximation for nonrecursive digital filters with linear phase." *IEEE Transactions on Circuit Theory*, 19(2):182–194, 1972. (The original Parks-McClellan paper)
- de la Vallée Poussin, C.-E. "Sur les problèmes d'approximation." *Bulletin de l'Académie Royale des Sciences de Belgique*, 37(1): 1–21, 1931. (The alternation theorem)
- Rabiner, L. R. & Gold, B. *Theory and Application of Digital Signal Processing*. Prentice Hall, 1975. (Chapter 6: window design and its transition-band/stopband trade-off)
- Kaiser, J. F. & Karrer, R. "Design of FIR filter windows by frequency-domain techniques." *Proceedings of the IEEE*, 62(4): 414–423, 1974. (Kaiser window design by spectral shaping)
- Smith, S. W. *The Scientist and Engineer's Guide to Digital Signal Processing*. Available at https://dspguide.com. (Chapter 16: windowed-sinc filters)
- SciPy Signal Documentation. https://docs.scipy.org/doc/scipy/reference/signal.html (`firwin`, `remez`, `freqz`, `group_delay`, `get_window`)
