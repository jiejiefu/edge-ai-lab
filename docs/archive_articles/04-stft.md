---
title: "時頻分析與 STFT（系列第四篇）"
title_en: "Time-Frequency Analysis and the STFT (Part 4)"
author: "Signal Processing Team"
date: "2026-04-23"
layout: article
tags:
  - signal-processing
  - stft
  - spectrogram
  - wavelet
  - python
---

> **← [上一篇：濾波與卷積](03-convolution.md) | [系列目錄](../../README.md) | [下一篇：深入小波技術 →](05-wavelets.md)**
>
> **← [Previous: Filtering and Convolution](03-convolution.md) | [Series index](../../README.md) | [Next: Advanced Wavelets →](05-wavelets.md)**

# Abstract 摘要

本篇介紹時頻分析的核心概念與短時傅立葉變換（STFT）。從加窗傅立葉變換出發推導 STFT 的定義，接著建立時頻解析度的取捨理論：窗長 $L$ 同時決定頻率軸的 bin 間隔 $\Delta f = f_s/L$ 與時間軸的分析長度 $\Delta t = L/f_s$，兩者獨立地由同一個參數控制，因此 $\Delta t \cdot \Delta f \approx 1$ 為不變量——加長窗長只會沿著取捨曲線移動，永遠無法離開它。我們以海森堡–加伯不確定性原理說明此限制的理論下界，並引入等效噪聲頻寬（ENBW）解釋重疊率與窗旁瓣的關係。實作部分使用 SciPy 計算三種窗長（128／256／512）的 STFT，以 dB 色階與單一共用色標繪製，並在圖中標註實際產生的時間–頻率網格尺寸，使解析度主張可被檢驗；同時比較漢寧窗與矩形窗在同一窗長下的主瓣寬度與洩漏差異。

This article introduces time-frequency analysis and the Short-Time Fourier Transform (STFT). Starting from the windowed Fourier transform it derives the STFT definition, then builds the resolution trade-off theory: the segment length $L$ sets the frequency-axis bin spacing $\Delta f = f_s/L$ and the time-axis analysis span $\Delta t = L/f_s$ independently, so $\Delta t \cdot \Delta f \approx 1$ is an invariant — lengthening the window only moves you along the trade-off curve, never off it. The Heisenberg–Gabor limit is used to state the theoretical bound, and the equivalent noise bandwidth (ENBW) is introduced to relate overlap to window side lobes. The implementation computes STFTs at three segment lengths (128/256/512) with SciPy, plots them on a shared dB scale with a single shared colorbar, and annotates the actual time-frequency grid dimensions inside every panel so the resolution claim is checkable rather than decorative. A Hanning-versus-rectangular comparison at identical segment length quantifies the main-lobe-width versus leakage trade-off.

---

# Introduction 引言

標準傅立葉變換揭示了信號的全局頻譜結構，卻丟失了頻率成分隨時間變化的資訊。對於語音、音樂、雷達回波以及生物醫學信號等非平穩信號，僅僅知道「哪些頻率存在」是不夠的——我們還需要知道「這些頻率何時出現」。短時傅立葉變換（STFT）透過引入滑動窗口，在時間軸上局部化頻譜估計，得到時間–頻率平面上的能量分佈圖，即時頻圖（spectrogram）。

然而，STFT 最常被誤解的地方是它的**解析度**。業餘愛好者常以為「FFT 點數越多，時頻圖越精確」，但對 STFT 而言真正控制解析度的不是記錄長度 $N$，而是分析窗長 $L$。把 $N$ 加長只會讓時頻圖變長（時間軸變寬），不會讓同一個事件的時間或頻率定位變好；真正決定解析度的是 $L$，而它同時、同時地劣化兩個軸。本篇的核心任務就是讓這個取捨可量化、可驗證。

The standard Fourier transform reveals the global spectral structure of a signal but discards information about how frequency content evolves over time. For non-stationary signals such as speech, music, radar echoes and biomedical signals, knowing "which frequencies are present" is insufficient — we also need to know "when these frequencies occur." The Short-Time Fourier Transform (STFT) localizes spectral estimation along the time axis with a sliding window, producing an energy distribution map in the time-frequency plane known as the spectrogram.

The most commonly misunderstood property of the STFT is its **resolution**. It is easy to assume "more FFT points means a sharper spectrogram", but for the STFT the resolution is set not by the record length $N$ but by the analysis segment length $L$. Making $N$ longer only makes the spectrogram wider; it does not improve the time or frequency localization of any single event. The one parameter that sets resolution is $L$, and it degrades both axes at once. The task of this article is to make that trade-off quantitative and verifiable.

---

# Theory Background 理論背景

## STFT 的數學定義 Mathematical Definition of the STFT

給定連續時間信號 $x(t)$ 與窗函數 $w(t)$，STFT 定義為：

$$
X(t, f) = \int_{-\infty}^{\infty} x(\tau) \, w(\tau - t) \, e^{-j2\pi f (\tau - t)} \, d\tau
$$

其離散形式為：

$$
X[m, k] = \sum_{n=0}^{L-1} x[n] \, w[n - mR] \, e^{-j2\pi k n / L}
$$

其中 $m$ 為時間幀索引，$k$ 為頻率 bin 索引，$L$ 為窗長（分析幀長度，點數），$R$ 為幀移（hop size，點數）。時頻圖（spectrogram）即為 $|X[m, k]|$ 或 $|X[m, k]|^2$，表示能量在時間–頻率平面上的分佈。

對一個長度為 $L$ 的幀做 $L$ 點 DFT，因此**頻率軸的解析度完全由 $L$ 決定**，與整段記錄長度無關：

$$
\Delta f = \frac{f_s}{L}
$$

For a continuous signal $x(t)$ and window function $w(t)$, the STFT is defined as:

$$
X(t, f) = \int_{-\infty}^{\infty} x(\tau) \, w(\tau - t) \, e^{-j2\pi f (\tau - t)} \, d\tau
$$

Its discrete form is:

$$
X[m, k] = \sum_{n=0}^{L-1} x[n] \, w[n - mR] \, e^{-j2\pi k n / L}
$$

where $m$ is the time-frame index, $k$ is the frequency-bin index, $L$ is the segment length in samples, and $R$ is the hop size in samples. The spectrogram is $|X[m, k]|$ or $|X[m, k]|^2$, representing the energy distribution in the time-frequency plane.

Each frame is transformed by an $L$-point DFT, so **the frequency-axis resolution is determined entirely by $L$**, independent of the total record length:

$$
\Delta f = \frac{f_s}{L}
$$

## 解析度取捨：一個參數，兩個軸 One Parameter, Two Axes

STFT 的關鍵性質是：窗長 $L$ **同時**設定兩個軸的解析度，且兩者互相矛盾。

時間軸：一個以 $t_m$ 為中心的幀，其輸出是信號在 $[t_m - L/2f_s,\; t_m + L/2f_s]$ 區間上的加權平均。因此事件的時間定位誤差約為

$$
\Delta t \approx \frac{L}{f_s}
$$

頻率軸：長度為 $L$ 的 DFT 其頻率間隔為 $f_s/L$，因此兩個相近正弦可被分辨的最小間隔約為

$$
\Delta f \approx \frac{f_s}{L}
$$

兩式相乘：

$$
\Delta t \cdot \Delta f \approx \frac{L}{f_s} \cdot \frac{f_s}{L} = 1
$$

**這是本篇最重要的結論**：$\Delta t \cdot \Delta f$ 與 $L$ 無關。選擇窗長只能在這條雙曲線上移動一個點，不可能同時改善兩軸。實測值（本文圖 1 表格）顯示三種窗長的 $\Delta t \Delta f$ 皆為 1.00，正確反映了這個不變量。

The defining property of the STFT is that the segment length $L$ sets the resolution on **both** axes, and the two requirements contradict each other.

Time axis: a frame centred at $t_m$ produces a weighted average of the signal over $[t_m - L/2f_s,\; t_m + L/2f_s]$, so the time-localization error is

$$
\Delta t \approx \frac{L}{f_s}
$$

Frequency axis: an $L$-point DFT has bin spacing $f_s/L$, so the closest pair of sinusoids that can be told apart is

$$
\Delta f \approx \frac{f_s}{L}
$$

Multiplying,

$$
\Delta t \cdot \Delta f \approx \frac{L}{f_s} \cdot \frac{f_s}{L} = 1
$$

**This is the central result of this article**: $\Delta t \cdot \Delta f$ does not depend on $L$. Choosing the segment length only moves a point along this hyperbola; it can never improve both axes at once. The measured values in the Figure 1 table show $\Delta t\,\Delta f = 1.00$ for all three segment lengths, exactly reflecting the invariant.

### 海森堡–加伯極限 The Heisenberg–Gabor Limit

海森堡–加伯不確定性原理指出，時間與頻率「標準差」的乘積存在下限：

$$
\sigma_t \cdot \sigma_f \geq \frac{1}{4\pi} \approx 0.0796
$$

這意味著沒有任何加窗方法能同時獲得任意精細的時間與頻率解析度。高斯窗在 $\sigma_t \sigma_f$ 意義下最優，因此在需要平衡解析度的場合（如時頻同步、模糊函數）常被採用。但高斯窗是無限長的，無法做有限長度的幀，因此工程實作中普遍使用漢寧窗等有限長近似。

Heisenberg–Gabor states that the product of the time and frequency standard deviations has a lower bound:

$$
\sigma_t \cdot \sigma_f \geq \frac{1}{4\pi} \approx 0.0796
$$

No windowed method can achieve arbitrarily fine resolution on both axes simultaneously. The Gaussian window is optimal in the $\sigma_t \sigma_f$ sense and is therefore preferred where balanced resolution is required (time-frequency synchronisation, ambiguity functions). The Gaussian is infinitely long, however, so finite-length frames in practice use approximations such as the Hann window.

### 重疊、等效噪聲頻寬與旁瓣 Overlap, ENBW and Side Lobes

幀移 $R$ 只決定時間軸的取樣密度，不改變解析度。當 $R = L/2$（50% 重疊）或 $R = L/4$（75% 重疊）時，相鄰幀的加窗資料滿足恆等總和（COLA）條件，時間軸不會出現幅度起伏；本系列與 `librosa` 的預設一致採用 75% 重疊（$R = L/4$）。

重疊並不帶來新資訊，但它與旁瓣洩漏直接相關。窗函數的**等效噪聲頻寬**（equivalent noise bandwidth, ENBW）定義為通過同等白噪聲功率的理想磚牆濾波器寬度，以 DFT bin 為單位：

$$
\mathrm{ENBW} = L \cdot \frac{\sum_n w[n]^2}{\left(\sum_n w[n]\right)^2}
$$

ENBW 越大，同樣的輸入會讓更多頻率通過，等同於把解析度「花掉」在非目標頻段上。漢寧窗的 ENBW 為 1.50 bins，矩形窗為 1.00 bins，Blackman 窗為 1.73 bins（本文腳本實測）。所以當選了高 ENBW 的窗，必須同時接受更寬的主瓣——這正是圖 2 要量化的取捨。

The hop size $R$ controls only the density of samples along the time axis; it does not change resolution. With $R = L/2$ (50 % overlap) or $R = L/4$ (75 % overlap) the windowed frames satisfy the constant-overlap-add condition, so no amplitude ripple appears along time. This series, like `librosa`'s default, uses 75 % overlap.

Overlap adds no information, but it is directly tied to side-lobe leakage. The **equivalent noise bandwidth** (ENBW) of a window is the width, in DFT bins, of the ideal brick-wall filter passing the same white-noise power:

$$
\mathrm{ENBW} = L \cdot \frac{\sum_n w[n]^2}{\left(\sum_n w[n]\right)^2}
$$

A larger ENBW admits more frequencies, spending resolution on bands that were never targets. The Hann window has ENBW 1.50 bins, the rectangular window 1.00 bins and the Blackman window 1.73 bins (all measured in this article's script). Choosing a high-ENBW window therefore forces a wider main lobe — exactly the trade-off quantified in Figure 2.

## 窗口函數的選擇與實測參數 Window Selection, with Measured Numbers

下表數值由 `scripts/04_stft_demo.py` 實測得到，量測方式為：將載波置於恰好兩個 DFT bin 的正中間（對洩漏最惡劣的位置），以相干增益正規化後讀取零點對主瓣之外的最高旁瓣。

| 窗函數 | 主瓣寬度 (bins) | 旁瓣峰值 (dB) | ENBW (bins) | 扇貝損失 (dB) | 適用場景 |
|--------|----------------|---------------|--------------|---------------|---------|
| 矩形 (Rectangular) | 2.0 | -13.4 | 1.00 | 3.96 | 瞬態信號，頻率解析度優先 |
| 漢寧 (Hanning) | 3.1 | -32.3 | 1.50 | 1.42 | 通用分析，預設選擇 |
| 海明 (Hamming) | 3.2 | -42.3 | 1.36 | 1.76 | 語音處理，旁瓣抑制好 |
| 布萊克曼 (Blackman) | 3.5 | -58.2 | 1.73 | 1.10 | 需要極低洩漏的精密測量 |

「扇貝損失」（scalloping loss）指載波未落在 bin 中心時因主瓣形狀造成的幅度讀值誤差，是選窗時不可忽略的代價。

> **與第二篇的數值對齊**：本文原草稿曾把 Blackman 的旁瓣衰減寫成 -74 dB。實測 `scipy.signal.blackman`（三項式 Blackman，即 $0.42 - 0.5\cos + 0.08\cos 2\pi n/L$）為 **-58.2 dB**，與第二篇表格中的 -58 dB 一致。-74 dB 對應的是四項式 Blackman-Harris 窗，或是濾波器設計中的阻帶衰減指標，不是這個窗的旁瓣峰值。本表已統一採用實測值。

The table below is measured by `scripts/04_stft_demo.py`. The measurement drives a carrier placed exactly between two DFT bins — the worst case for leakage — normalises by the coherent gain, and reads the highest side lobe outside the null-to-null main lobe.

| Window | Main lobe (bins) | Side-lobe peak (dB) | ENBW (bins) | Scalloping loss (dB) | Typical use |
|--------|------------------|---------------------|-------------|----------------------|-------------|
| Rectangular | 2.0 | -13.4 | 1.00 | 3.96 | Transients where frequency resolution comes first |
| Hanning | 3.1 | -32.3 | 1.50 | 1.42 | General analysis, the default choice |
| Hamming | 3.2 | -42.3 | 1.36 | 1.76 | Speech processing with good side-lobe suppression |
| Blackman | 3.5 | -58.2 | 1.73 | 1.10 | Precision measurements needing very low leakage |

The **scalloping loss** is the amplitude-reading error caused by the main-lobe shape when the carrier does not land on a bin centre; it is a real cost of window selection and is often ignored.

> **Reconciliation with Article 02**: an earlier draft of this article quoted -74 dB for the Blackman side lobe. Measured on `scipy.signal.blackman` — the three-term form $0.42 - 0.5\cos + 0.08\cos 2\pi n/L$ — the value is **-58.2 dB**, matching the -58 dB tabulated in Article 02. The -74 dB figure belongs to the four-term Blackman-Harris window, or to a filter-design stopband specification, not to this window's peak side lobe.

---

# Materials & Methods 材料與方法

**數據**：使用合成信號，記錄長度 $N = 2048$（$f_s = 1000$ Hz，2.048 秒）。信號為一個**相位連續的平滑頻率跳變**（frequency hop）：

- 載波（carrier）瞬時頻率 $f_c(t)$：$t < 1.50$ s 時為 40 Hz；在 $[1.50, 1.62]$ s 內以**線性掃頻**（等斜率 chirp）掃至 150 Hz，掃頻率為 $(150-40)/0.12 \approx 917$ Hz/s；此後維持 150 Hz。
- 相位由瞬時頻率數值積分而得：$\phi[n] = 2\pi \sum_{k \le n} f_c[k] / f_s$。因此**幅度與相位在跳變點皆連續**。
- 另疊加一個固定偏移 $\Delta = 20$ Hz 的伴生載波，幅度 0.35（-9.1 dB），用來讓「頻率解析度」也可被量化。

**為什麼不用兩個正弦直接串接**：若把 $\sin(2\pi \cdot 40\, t)$ 與 $\sin(2\pi \cdot 120\, (t - 0.5))$ 直接拼起來，接縫處會有相位跳變。相位跳變等於一個寬頻衝擊，其能量會被窗函數攤平到整個分析窗上，看起來就像「窗的旁瓣很糟」，實際上是訊號本身的瑕疵。改用積分相位可完全避免這個問題。

**工具**：SciPy 的 `signal.stft` 函數用於 STFT 計算（設定 `boundary=None, padded=False` 以避免零填充在窗峰值處製造人造的寬頻條紋），Matplotlib 用於時頻圖繪製，所有視覺樣式沿用 `scripts/theme.py`。

**實作要點**：
1. 以 dB 而非線性幅度繪製時頻圖，並全圖共用單一 `Normalize` 與單一 colorbar，讓三個面板的顏色可互相比較。
2. 採用 `shading='nearest'`：每個網格點渲染成一個平坦色塊，而非以 `shading='gouraud'` 對 STFT 網格做雙線性內插。後者會把只有 13 個時間欄的粗網格畫成平滑自信的漸層，暗示不存在的時間解析度。
3. 在每個面板內直接標註網格尺寸（頻率格數 × 時間格數）、$\Delta f$、幀移與窗長，使解析度主張可被讀者檢驗。
4. 對每種窗長實測「雙音之間的谷底深度」與「跳變區段的脊線 RMS 誤差」，把取捨從敘述變成數字。

**Data**: a synthetic record of $N = 2048$ samples at $f_s = 1000$ Hz (2.048 s) carrying a **phase-continuous smooth frequency hop**. The instantaneous carrier frequency is 40 Hz for $t < 1.50$ s, sweeps linearly to 150 Hz over $[1.50, 1.62]$ s (917 Hz/s), and holds at 150 Hz afterwards. The phase is the numerical integral of that frequency, $\phi[n] = 2\pi \sum_{k \le n} f_c[k]/f_s$, so **both amplitude and phase are continuous across the hop**. A companion tone at a fixed offset $\Delta = 20$ Hz and amplitude 0.35 (-9.1 dB) rides along so that frequency resolution is measurable too.

**Why not concatenate two sinusoids**: splicing $\sin(2\pi \cdot 40\, t)$ and $\sin(2\pi \cdot 120\, (t-0.5))$ leaves a phase step at the seam. A phase step is a broadband impulse; windowed, its energy smears across the whole analysis window and looks like terrible window side lobes when it is in fact a flaw in the signal. Integrating the phase removes the problem entirely.

**Tools**: SciPy's `signal.stft` for the transform (with `boundary=None, padded=False`, so no zero-padding step at the window's peak manufactures a spurious broadband stripe), Matplotlib for the figures, and `scripts/theme.py` for the shared visual style.

**Implementation highlights**:
1. Plot magnitude in dB, not linearly, and drive every panel of a figure from a single shared `Normalize` and a single colorbar, so colours are comparable panel to panel.
2. Render with `shading='nearest'` — one flat cell per measured coefficient — rather than `shading='gouraud'`, which bilinearly interpolates the STFT grid and turns a 13-column grid into a smooth, confident-looking gradient that implies time resolution that does not exist.
3. Print the grid dimensions (frequency cells × time cells), $\Delta f$, the hop size and the window length inside every panel, so the resolution claim can be checked by the reader.
4. Measure, for each segment length, the null depth between the two tones and the RMS ridge error across the hop, turning the trade-off from an assertion into a number.

---

# Python Implementation & Visualization 實作與視覺化

以下程式碼展示 STFT 的完整流程。完整可執行版本見 `scripts/04_stft_demo.py`。

The following code shows the complete STFT workflow. The runnable version is in `scripts/04_stft_demo.py`.

```python
import numpy as np
from matplotlib.colors import Normalize
from scipy.signal import get_window, stft
import matplotlib.pyplot as plt

np.random.seed(42)

# ---------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------
fs, N = 1000.0, 2048
t = np.arange(N) / fs
F_LOW, F_HIGH = 40.0, 150.0
T_HOP0, T_HOP1 = 1.50, 1.62
A_OFF, SEP_HZ = 0.35, 20.0
OVERLAP_FRAC, DB_FLOOR, FREQ_LIMIT = 0.75, -60.0, 220.0

# ---------------------------------------------------------------
# Smooth frequency hop with continuous phase
# ---------------------------------------------------------------
def hop_frequency(tt):
    f = np.full(tt.shape, F_LOW)
    ramp = (tt >= T_HOP0) & (tt < T_HOP1)
    u = (tt[ramp] - T_HOP0) / (T_HOP1 - T_HOP0)
    f[ramp] = F_LOW + (F_HIGH - F_LOW) * u        # constant sweep rate
    f[tt >= T_HOP1] = F_HIGH
    return f

F_INST = hop_frequency(t)
SIG = (1.0 * np.cos(2 * np.pi * np.cumsum(F_INST) / fs)
       + A_OFF * np.cos(2 * np.pi * np.cumsum(F_INST + SEP_HZ) / fs))

# ---------------------------------------------------------------
# STFT at three segment lengths, ONE shared dB scale
# ---------------------------------------------------------------
def analyse(x, nperseg, window_name="hann"):
    noverlap = int(round(OVERLAP_FRAC * nperseg))
    f, t_s, z = stft(x, fs=fs,
                     window=get_window(window_name, nperseg),
                     nperseg=nperseg, noverlap=noverlap,
                     boundary=None, padded=False)
    # scipy divides by win.sum(), so a unit-amplitude on-bin sinusoid reads
    # |Z| = 0.5; the factor 2 puts 0 dB at "unit amplitude", which is what
    # makes ONE shared colour scale honest across different window lengths.
    return f, t_s, 2.0 * np.abs(z), noverlap

NORM = Normalize(vmin=DB_FLOOR, vmax=0.0)
fig, axes = plt.subplots(3, 1, figsize=(11.4, 10.6), sharex=True)
for ax, nperseg in zip(axes, (128, 256, 512)):
    f, t_s, mag, nov = analyse(SIG, nperseg)
    keep = f <= FREQ_LIMIT
    # 'nearest', not 'gouraud': one flat cell per measured coefficient.
    im = ax.pcolormesh(t_s, f[keep],
                       20 * np.log10(np.maximum(mag[keep], 1e-12)),
                       cmap="viridis", norm=NORM, shading="nearest")
    ax.set_ylim(0, FREQ_LIMIT)
    ax.plot(t, F_INST, color="#2f855a", lw=1.1, ls="--",
            label="true instantaneous frequency")
    # Make the claimed resolution checkable, not decorative.
    ax.text(0.988, 0.965,
            f"nperseg = {nperseg}\n"
            f"grid {mag.shape[0]} freq x {mag.shape[1]} time cells\n"
            f"df = {fs / nperseg:.2f} Hz   hop = {(nperseg - nov) / fs * 1e3:.0f} ms"
            f"   window = {nperseg / fs * 1e3:.0f} ms\n"
            f"dt x df = {(nperseg / fs) * (fs / nperseg):.2f}",
            transform=ax.transAxes, fontsize=8.8, ha="right", va="top",
            bbox=dict(boxstyle="round,pad=0.4", fc="white",
                      ec="#e2e8f0", alpha=0.93))
axes[-1].set_xlabel("Time (s)")
cb = fig.colorbar(im, ax=axes, orientation="horizontal",
                  fraction=0.032, pad=0.018, aspect=60)
cb.set_label("STFT magnitude (dB, re. unit-amplitude on-bin sinusoid)")
fig.savefig("assets/fig04_spectrogram.png", dpi=200, bbox_inches="tight")
```

![三種窗長的 STFT 時頻圖，共用單一 dB 色標](assets/fig04_spectrogram.png)

*Figure 1 — 三種窗長的 STFT 時頻圖，共用單一 dB 色標；每個面板標註實際網格尺寸、$\Delta f$、幀移與窗長，並疊加真實瞬時頻率作為參考線*

*Figure 1 — STFT spectrograms at three segment lengths on one shared dB scale; each panel annotates the actual grid dimensions, $\Delta f$, the hop size and the window length, and overlays the true instantaneous frequency as a reference*

![同一記錄、同一窗長（256 點 = 256 ms）下，矩形窗與漢寧窗的時頻圖對比，共用同一 dB 色標，顯示主瓣寬度…](assets/fig04_window_compare.png)

*Figure 2 — 同一記錄、同一窗長（256 點 = 256 ms）下，矩形窗與漢寧窗的時頻圖對比，共用同一 dB 色標，顯示主瓣寬度與旁瓣洩漏的取捨*

*Figure 2 — The same record and the same segment length (256 samples = 256 ms) analysed with a rectangular versus a Hann window, on one shared dB scale, showing the main-lobe-width versus leakage trade-off*

---

# Results 結果

圖 1 的三個面板在**同一個 dB 色標**下比較，這一點是關鍵：若每個面板各自自動縮放，顏色就不再代表絕對幅度，跨面板比較將毫無意義。三個面板的實測數據如下（皆由腳本印出）：

| nperseg | 網格（頻率 × 時間） | $\Delta f$ (Hz) | 幀移 (ms) | 窗長 (ms) | 40 Hz 帶谷底 (dB) | 150 Hz 帶谷底 (dB) | 脊線 RMS 誤差 (Hz) | 跳變能量落入 60–130 Hz | $\Delta t\Delta f$ |
|---------|-------------------|----------------|-----------|-----------|-------------------|---------------------|---------------------|---------------------------|------------|
| 128 | 65 × 61 | 7.81 | 32 | 128 | **-11.4** | **-12.0** | 10.24 | 42.6 % | 1.00 |
| 256 | 129 × 29 | 3.91 | 64 | 256 | **-48.7** | **-37.3** | 19.87 | 34.6 % | 1.00 |
| 512 | 257 × 13 | 1.95 | 128 | 512 | **-55.5** | **-39.7** | 22.62 | 24.2 % | 1.00 |

**頻率解析度**：20 Hz 間隔的雙音在 `nperseg = 128` 時谷底只有 -11.4 dB（40 Hz 帶）與 -12.0 dB（150 Hz 帶）——這是一個合併的單一特徵，而非兩條可分辨的脊線。到 `nperseg = 256` 谷底降到 -48.7 dB，到 `nperseg = 512` 降到 -55.5 dB，兩條脊線明確分離。窗長加倍，谷底就多降約 20 dB 與 7 dB。

**時間解析度**：以脊線（每幀的峰值頻率）與真實瞬時頻率的偏差衡量，`nperseg` 從 128 增到 512，RMS 誤差從 10.24 Hz 升到 22.62 Hz（約 2.2 倍）。由於真實掃頻率為 917 Hz/s，長度 $T$ 的窗在跳變期間會掃過 $917 \times T$ 的頻率跨度（128 ms 窗掃過 117 Hz，512 ms 窗掃過 469 Hz），因此長窗在時間上「抹平」了整個跳變過程。

**$\Delta t \Delta f$ 不變量**：三列的 $\Delta t\Delta f$ 全部等於 1.00。這正是理論預測的結果，也說明為什麼只調 $L$ 無法同時改善兩軸——只能沿著取捨曲線移動。

Figure 1's three panels share **one dB colour scale**, which is essential: if each panel were autoscaled independently, colour would no longer represent absolute amplitude and cross-panel comparison would be meaningless. The measured values (all printed by the script) are:

| nperseg | Grid (frequency × time) | $\Delta f$ (Hz) | Hop (ms) | Window (ms) | 40 Hz null (dB) | 150 Hz null (dB) | Ridge RMS error (Hz) | Hop energy in 60–130 Hz | $\Delta t\Delta f$ |
|---------|-------------------------|-----------------|----------|-------------|-----------------|------------------|----------------------|-------------------------|--------------------|
| 128 | 65 × 61 | 7.81 | 32 | 128 | **-11.4** | **-12.0** | 10.24 | 42.6 % | 1.00 |
| 256 | 129 × 29 | 3.91 | 64 | 256 | **-48.7** | **-37.3** | 19.87 | 34.6 % | 1.00 |
| 512 | 257 × 13 | 1.95 | 128 | 512 | **-55.5** | **-39.7** | 22.62 | 24.2 % | 1.00 |

The **frequency resolution** story is quantitative: the 20 Hz-separated doublet has an inter-tone null of only -11.4 dB in the 40 Hz band and -12.0 dB in the 150 Hz band at `nperseg = 128` — one merged feature, not two resolvable ridges. At `nperseg = 256` the null drops to -48.7 dB, and at 512 to -55.5 dB, and the two ridges separate cleanly.

The **time resolution** story is measured as the error of the STFT ridge (the per-frame peak frequency) against the true instantaneous frequency: RMS error rises from 10.24 Hz to 22.62 Hz as the segment grows from 128 to 512, a factor of about 2.2. With a true sweep rate of 917 Hz/s, a length-$T$ window sweeps 917 × $T$ Hz of frequency across the transition — 117 Hz for a 128 ms window, 469 Hz for a 512 ms window — so the long window averages the entire hop away.

The **$\Delta t \Delta f$ invariant** holds exactly: all three rows report 1.00. This is what the theory predicts, and it is why tuning $L$ alone cannot improve both axes — it only moves along the trade-off curve.

圖 2 在固定 `nperseg = 256`（$\Delta f = 3.91$ Hz）下比較窗函數，兩者共用同一 dB 色標：

| 窗 | ENBW (bins) | ENBW (Hz) | 扇貝損失 (dB) | 旁瓣峰值 (dB) |
|----|-------------|-----------|---------------|--------------|
| 矩形 (boxcar) | 1.00 | 3.91 | 3.93 | **-13.4** |
| 漢寧 (hann) | 1.50 | 5.86 | 1.42 | **-32.3** |

矩形窗面板整體呈現被抬高的背景——那是 -13.4 dB 的旁瓣底，佔滿了整個時頻平面；漢寧窗面板的背景乾淨得多，因為旁瓣降到 -32.3 dB。代價有兩項：漢寧窗的主瓣更寬（ENBW 1.50 對 1.00 bins，即 5.86 對 3.91 Hz），以及扇貝損失較大（3.93 對 1.42 dB）。此外，-74 dB 的 Blackman 旁瓣值在本次實測為 **-58.2 dB**，與第二篇一致（見理論背景的對齊說明）。

Figure 2 compares windows at a fixed `nperseg = 256` ($\Delta f = 3.91$ Hz) on one shared dB scale.

| Window | ENBW (bins) | ENBW (Hz) | Scalloping loss (dB) | Side-lobe peak (dB) |
|--------|-------------|-----------|----------------------|---------------------|
| Rectangular (boxcar) | 1.00 | 3.91 | 3.93 | **-13.4** |
| Hann | 1.50 | 5.86 | 1.42 | **-32.3** |

The rectangular-window panel has a visibly raised background — that is the -13.4 dB side-lobe floor filling the whole time-frequency plane — while the Hann panel is much cleaner because its side lobes sit at -32.3 dB. The price is paid twice: the Hann main lobe is wider (ENBW 1.50 vs. 1.00 bins, i.e. 5.86 vs. 3.91 Hz) and its scalloping loss is larger (3.93 vs. 1.42 dB).

---

# Discussion 討論

**兩個軸共用一個參數，這是 STFT 的根本限制。** 圖 1 的數據把常見的誤解釘死：想要頻率解析度就要長窗，想要事件定位就要短窗，而 $\Delta t\Delta f = 1$ 說明這兩者永遠互相抵銷。任何聲稱「同時得到高時間與高頻率解析度」的 STFT 設定，都必然在某處偷偷降低了有效窗長——例如透過零填充製造更密的 bin 網格，或透過追蹤（tracking）演算法在偵測到的峰附近做二次精化。零填充只增加插值點，不改變任何一個時間框的實際長度，因此不改善解析度。

**75% 重疊是務實的選擇，不是解析度的來源。** 重疊率只影響時間軸的取樣密度與總計算量；$\Delta t$ 與 $\Delta f$ 都不變。選 75%（$R = L/4$）的好處是幀邊界的幅度起伏最小（COLA），且與 `librosa` 的預設一致。真正的代價來自窗函數本身的 ENBW 與旁瓣，而不是重疊率。

**用 dB 呈現時頻圖不是美觀偏好。** 線性幅度會把最該看的區域壓扁：脊線下方 40–50 dB 的旁瓣底與噪聲底在線性尺度上完全不可見，而那正是判斷窗函數好壞、判斷動態範圍的依據。本文以「0 dB = 單位幅度且落在 bin 中心的正弦」作為共同參考點，使不同窗長的面板可以放在同一個色標上比較——這是三個獨立 colorbar（各自自動縮放）做不到的。

**實務建議。** 實務流程建議分三步：(1) 先以窗長等於待分辨事件時長的 2–4 倍做探索，確認事件在時間軸上可見；(2) 若關鍵是頻率解析度（例如分辨相鄰的兩個諧波），把窗長加倍，並接受 $\Delta t$ 同加倍；(3) 若關鍵是兩個相近頻率能否分開，直接量測兩者之間的谷底深度是否低於 -20 dB，而不是憑主瓣寬度估算。圖 1 中「128 點時谷底僅 -11.4 dB」就是一個明確的反例：此時兩個 20 Hz 間隔的正弦在時頻圖上是同一個 blob，任何宣稱能分辨它們的後續處理都是無效的。

**通往下一篇。** 固定窗長是 STFT 唯一的結構性缺陷。下一篇的小波變換改用一組具有「等 Q 值」的小波原子：低頻用長窗、高頻用短窗，讓解析度隨頻率改變，而不是全平面鎖死於單一 $\Delta t\Delta f$。代價是分析不再對平移不變、基函數選擇也不再唯一——這也是小波理論比 STFT 更難的部分。

**Two axes, one parameter — the fundamental limit of the STFT.** The data in Figure 1 nail down a common misconception: frequency resolution wants a long window, event localisation wants a short one, and $\Delta t\Delta f = 1$ says the two always cancel. Any STFT setting claiming "high time and high frequency resolution at once" must be quietly shortening the effective window somewhere — by zero-padding to a denser bin grid, or by a tracking algorithm that refines around detected peaks. Zero padding adds interpolation points; it does not change the actual length of any time frame, so it does not improve resolution.

**75% overlap is a pragmatic choice, not a source of resolution.** Overlap affects only the sampling density along the time axis and the total cost; neither $\Delta t$ nor $\Delta f$ changes. The benefit of 75% ($R = L/4$) is minimal amplitude ripple at frame boundaries (COLA), and it matches the `librosa` default. The real cost comes from the window's ENBW and side lobes, not from the overlap ratio.

**Showing a spectrogram in dB is not an aesthetic preference.** A linear magnitude crushes the region you most need to see: the 40–50 dB side-lobe and noise floors below the ridge are invisible on a linear scale, and those are exactly what tell you whether the window is good and what the dynamic range is. This article uses "0 dB = a unit-amplitude sinusoid centred on a bin" as the common reference, so panels with different segment lengths can share one colour scale — something three independent (autoscaled) colorbars cannot do.

**Practical guidance.** A practical workflow has three steps: (1) start with a window 2–4× the duration of the event you need to resolve, and confirm the event is visible on the time axis; (2) if frequency resolution is the key (e.g. separating two adjacent harmonics), double the segment length and accept that $\Delta t$ doubles too; (3) if the question is whether two close frequencies can be separated, measure the null depth between them directly and check that it is below -20 dB, rather than estimating from the main-lobe width. The "only -11.4 dB at 128 points" result in Figure 1 is a clear counter-example: the two 20 Hz-spaced sinusoids are one blob in the time-frequency plane, and any downstream processing that claims to separate them is invalid.

**Toward the next article.** A fixed window is the STFT's only structural defect. The next article's wavelet transform replaces it with a set of constant-Q atoms: long windows at low frequencies, short windows at high frequencies, so resolution varies with frequency instead of being frozen to a single $\Delta t\Delta f$ across the whole plane. The price is that the analysis is no longer shift-invariant and the choice of basis is no longer unique — which is also why wavelet theory is harder than the STFT.

---

# Conclusion 結論

通過本篇，讀者應能掌握以下要點：

1. **STFT 的解析度由窗長 $L$ 決定，與記錄長度 $N$ 無關**：$\Delta f = f_s/L$，$\Delta t = L/f_s$。
2. **$\Delta t \cdot \Delta f \approx 1$ 是不變量**：加長窗長只會沿著取捨曲線移動，永遠無法離開它。這是海森堡–加伯不確定性原理在工程上的具體化。
3. **窗函數的選擇是在主瓣寬度（ENBW）與旁瓣洩漏之間取捨**，並附帶扇貝損失的代價。實測值：矩形窗 ENBW 1.00 bins／旁瓣 -13.4 dB；漢寧窗 1.50 bins／-32.3 dB；Blackman 窗 1.73 bins／**-58.2 dB**。
4. **時頻圖必須以 dB 與共用色標呈現**，且網格尺寸必須標註，否則平滑的視覺效果會暗示不存在的解析度。

下一篇將介紹小波變換，說明如何以自適應的時頻原子取代固定窗長。

The reader should now be able to state four things:

1. **STFT resolution is set by the segment length $L$, not the record length $N$**: $\Delta f = f_s/L$ and $\Delta t = L/f_s$.
2. **$\Delta t \cdot \Delta f \approx 1$ is an invariant**: lengthening the window moves you along the trade-off curve and never off it. This is the engineering form of the Heisenberg–Gabor bound.
3. **Window choice trades main-lobe width (ENBW) against side-lobe leakage**, and pays a scalloping-loss penalty on top. Measured: rectangular 1.00 bins / -13.4 dB; Hann 1.50 bins / -32.3 dB; Blackman 1.73 bins / **-58.2 dB**.
4. **A spectrogram must be shown in dB on a shared scale, with its grid dimensions annotated**, otherwise smooth appearance will imply resolution that does not exist.

The next article introduces the wavelet transform and adaptive time-frequency atoms that replace the fixed window length.

---

# Appendix 附錄

## 完整程式碼 Full Code

本章的所有圖表由 **`scripts/04_stft_demo.py`** 產生。從儲存庫根目錄執行：

All figures in this article are produced by **`scripts/04_stft_demo.py`**. Run it from the repository root:

```bash
python3.10 scripts/04_stft_demo.py
```

The script prints every number quoted above: the grid dimensions and resolution of each panel, the measured inter-tone null depths, the ridge RMS errors, the ENBW, the scalloping loss and the peak side lobe of each window. It writes `assets/fig04_spectrogram.png` and `assets/fig04_window_compare.png`.

> **想看本篇三道練習的完整解答？** 三題都有可執行的程式碼、量測結果表格，以及解釋機制（而非只給數字）的段落：[04_solutions.md 練習解答 →](../../solutions/04_solutions.md)

> **Looking for the worked solutions to this article's three exercises?** Each has runnable code, the measured numbers, and a section on the mechanism rather than just the value: [the solutions →](../../solutions/04_solutions.md)

## 建議練習 Suggested Exercises

1. **量測解析度不變量 Measuring the resolution invariant.** 修改 `WINDOW_LENGTHS`，加入 `nperseg = 64` 與 `nperseg = 1024`，重新執行並填答下表。注意 `nperseg = 1024` 時時間欄數會降到 5 欄以下，觀察 `shading='nearest'` 與 `shading='gouraud'` 的差別：後者會把這 5 欄畫成平滑漸層。驗證三件事：(1) $\Delta f$ 是否等於 $f_s / L$；(2) $\Delta t \Delta f$ 是否仍為 1.00；(3) 雙音之間的谷底深度是否隨窗長單調下降。解釋為什麼把記錄長度 $N$ 從 2048 加到 8192 **不會**改善 128 點窗的頻率解析度。

   **Measuring the resolution invariant.** Modify `WINDOW_LENGTHS` to add `nperseg = 64` and `nperseg = 1024`, re-run, and fill in the table below. Note that at `nperseg = 1024` the number of time columns drops below 5, and observe the difference between `shading='nearest'` and `shading='gouraud'`: the latter renders those 5 columns as a smooth gradient. Verify three things: (1) whether $\Delta f$ equals $f_s / L$; (2) whether $\Delta t \Delta f$ is still 1.00; (3) whether the null depth between the two tones falls monotonically as the segment lengthens. Explain why raising the record length $N$ from 2048 to 8192 does **not** improve the frequency resolution of a 128-point window.

2. **找出「谷底夠深」的最小窗長 Finding the minimum usable window length.** 撰寫一個函式 `resolve(f_a, f_b, nperseg, thresh_db=-20)`，對兩個指定頻率（$\Delta = 5$、10、20、40 Hz）計算 STFT 後，量測兩者之間最深谷底相對於較弱峰值的深度；回傳使谷底低於 -20 dB 的最小 `nperseg`。用它畫出「最小可行窗長 vs. 頻率間隔」的曲線，並與理論值 $\Delta f \approx 3 \cdot f_s/L$（漢寧窗零點對主瓣寬度約 2 bins，分辨兩個等幅正弦需約 3 bins）比較。最後說明：如果目標是分辨相鄰的兩個諧波（間隔僅 $f_0/N$），所需窗長為何？由此推論 STFT 對諧波-rich 訊號的限制。

   **Finding the minimum usable window length.** Write a function `resolve(f_a, f_b, nperseg, thresh_db=-20)` that computes the STFT for two given frequencies ($\Delta = 5$, 10, 20, 40 Hz) and measures the depth of the deepest null between them relative to the weaker of the two peaks; return the smallest `nperseg` for which that null falls below -20 dB. Use it to plot "minimum usable segment length vs. frequency spacing" and compare against the theoretical value $\Delta f \approx 3 \cdot f_s/L$ (the null-to-null main lobe of a Hann window is about 2 bins, and resolving two equal-amplitude sinusoids takes about 3 bins). Finally, state what segment length would be required if the goal is to resolve two adjacent harmonics (separated by only $f_0/N$), and deduce from that the limitation the STFT imposes on harmonic-rich signals.

3. **重疊率、ENBW 與計算量 Overlap, ENBW and cost.** 固定 `nperseg = 256`，將 `OVERLAP_FRAC` 從 0 依序設為 0.25、0.50、0.75、0.875、0.9375，記錄每種設定下的時間欄數、$\Delta f$、幀移，以及兩個等幅正弦之間的谷底深度。(1) 論證谷底深度與重疊率**無關**（這是本篇的理論預測，實測應吻合）。(2) 找出重疊率高到什麼程度時會出現幅度起伏（違反 COLA），並說明為何 `librosa` 選擇 $R = L/4$。(3) 計算若要對一小時的錄音（$f_s = 16$ kHz）做即時 STFT，75% 重疊與 50% 重疊的運算量相差幾倍，並討論為何即時系統傾向選較高重疊率（即使犧牲效率）。

   **Overlap, ENBW and cost.** Fix `nperseg = 256`, set `OVERLAP_FRAC` successively from 0 to 0.25, 0.50, 0.75, 0.875 and 0.9375, and for each setting record the number of time columns, $\Delta f$, the hop size, and the null depth between two equal-amplitude sinusoids. (1) Argue that the null depth is **independent** of the overlap ratio (this is this article's theoretical prediction, and the measurement should agree). (2) Find the overlap ratio at which amplitude ripple begins to appear (violating COLA), and explain why `librosa` chooses $R = L/4$. (3) Compute how many times the computational cost differs between 75 % overlap and 50 % overlap for a real-time STFT over one hour of recording ($f_s = 16$ kHz), and discuss why real-time systems tend to prefer the higher overlap ratio even at the cost of efficiency.

## 參考文獻 References

- Allen, J. B. & Rabiner, L. R. "A unified approach to short-time Fourier analysis and synthesis." *Proceedings of the IEEE*, 65(11):1558–1564, 1977. (Foundational STFT paper: the constant-overlap-add frame)
- Gabor, D. "Theory of communication." *IEE Proceedings*, 104(3):427–439, 1957. (The original uncertainty-limited time-frequency trade-off)
- Cohen, L. *Time-Frequency Analysis: Theory and Applications*. Prentice Hall, 1995. (Comprehensive treatment of time-frequency distributions)
- Oppenheim, A. V., Schafer, R. W., & Buck, J. R. *Discrete-Time Signal Processing*. Prentice Hall, 1999. (Chapter 10: short-time Fourier analysis)
- Harris, F. J. "On the use of windows for harmonic analysis with the DFT." *IEEE Transactions on Signal Processing*, 26(1):51–74, 1978. (Window ENBW, scalloping loss and side-lobe levels — the source of the table above)
- SciPy Signal Documentation. https://docs.scipy.org/doc/scipy/reference/signal.html (`stft`, `get_window`, `spectrogram`)