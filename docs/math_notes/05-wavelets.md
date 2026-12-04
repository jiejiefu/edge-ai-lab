# 05｜小波變換與多解析度分析的數學筆記

> **建議先看互動式 Notebook**：[06 小波去噪](../../curriculum/01_dsp_basics/06_wavelet_denoising.ipynb)  
> **實戰題解**：[05_solutions.md](../../solutions/05_solutions.md) ｜ **圖表腳本**：`python scripts/05_wavelets_demo.py`（需 `PyWavelets`）

---

## 1. 離散小波變換（DWT）與濾波器組

DWT 每一層都把訊號同時送進一對互補的半帶濾波器並做 2 倍降取樣：
- **低通 $h[n]$** → 近似係數 $cA_j$（保留大趨勢，繼續往下一層拆）。
- **高通 $g[n]$** → 細節係數 $cD_j$（保留該尺度的尖峰與高頻細節）。

高頻解析時間好、低頻解析頻率好，剛好彌補 STFT 固定視窗的不足。

---

## 2. 閾值去噪（Donoho–Johnstone）

利用最細一層細節係數 `cD1` 的中位數絕對偏差（MAD）估計雜訊標準差，再計算通用閾值 $\lambda$：

$$
\hat\sigma = \frac{\operatorname{median}(|cD_1|)}{0.6745}, \qquad \lambda = \hat\sigma\sqrt{2\ln N}
$$

- **硬閾值（Hard）**：小於 $\lambda$ 歸零，大於 $\lambda$ 保留原值（尖峰高度不縮水，適合保真度要求高的應用）。
- **軟閾值（Soft）**：大於 $\lambda$ 的值也往零縮減 $\lambda$（輸出較平滑，但峰值會略微變矮）。

![硬閾值與軟閾值去噪比較](../../assets/fig05_denoising.png)

---

## 3. 小波封包（Wavelet Packet）

傳統 DWT 只會繼續拆低頻 `cA`，遇到高頻也有密集窄帶訊號時解析度不夠；**小波封包（WPT）**則同時把高頻 `cD` 也繼續拆下去，形成完整的高低頻二元樹。

![小波封包在高頻多成分訊號的表現](../../assets/fig05_wp.png)
