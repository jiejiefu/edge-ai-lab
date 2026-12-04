# 04｜STFT 與時頻不確定性的數學筆記

> **建議先看互動式 Notebook**：[05 STFT 與頻譜圖](../../curriculum/01_dsp_basics/05_stft_spectrogram.ipynb)  
> **實戰題解**：[04_solutions.md](../../solutions/04_solutions.md) ｜ **圖表腳本**：`python scripts/04_stft_demo.py`

---

## 1. 短時傅立葉變換（STFT）定義

STFT 每次用滑動窗函數 $w[n]$ 框出時間 $mH$ 附近的一小段訊號做離散傅立葉變換：

$$
X[m, k] = \sum_{n=0}^{L-1} x[n + mH]\,w[n]\,e^{-j2\pi kn/L}
$$

其中 $L$ 是窗長（`nperseg`），$H$ 是每次滑動的步距（`hop = L - noverlap`）。

---

## 2. 時間－頻率不確定性原理

STFT 的時間寬度 $\Delta t = L / f_s$ 與頻率解析度 $\Delta f = f_s / L$ 永遠互為倒數：

$$
\Delta t \cdot \Delta f = 1
$$

- 把整段錄音 $N$ 拉長只會增加時間軸有幾格，**不會改變單一視窗的 $\Delta f$**。
- **COLA 重建條件**：如果要從 STFT 係數無失真地重疊相加還原回時域訊號，窗函數在步距 $H$ 下的總和 $\sum_m w[n - mH]$ 必須為常數（對 Hann 窗而言，75% 重疊即 $H = L/4$ 最穩）。

![不同窗長下的 STFT 頻譜圖](../../assets/fig04_spectrogram.png)
![Hann 窗與矩形窗在 STFT 下的旁瓣差異](../../assets/fig04_window_compare.png)
