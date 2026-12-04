# 03｜卷積定理、群延遲與線性相位的數學筆記

> **建議先看互動式 Notebook**：[04 濾波入門](../../curriculum/01_dsp_basics/04_filtering_basics.ipynb)、[09 相位延遲與循環卷積](../../curriculum/02_dsp_advanced/09_phase_delay_and_circular_conv.ipynb)  
> **實戰題解**：[03_solutions.md](../../solutions/03_solutions.md) ｜ **圖表腳本**：`python scripts/03_convolution_demo.py`

---

## 1. 離散卷積與卷積定理

線性時不變（LTI）系統對輸入 $x[n]$ 的輸出，就是與脈衝響應 $h[n]$ 做卷積：

$$
y[n] = (x * h)[n] = \sum_{k=-\infty}^{\infty} x[k]\,h[n-k]
$$

轉到頻域後，卷積會變成單純的逐點相乘：$Y(e^{j\omega}) = X(e^{j\omega}) \cdot H(e^{j\omega})$。

**實務關鍵**：若用 FFT 計算長度 $N$ 與長度 $M$ 的卷積，兩者都必須先補零到至少 $N + M - 1$，否則超出右邊界的尾巴會繞回開頭造成**循環卷積**誤差。

---

## 2. 群延遲（Group Delay）與線性相位

群延遲定義為相位對角頻率的負導數，代表「某個頻率成分通過濾波器被延遲了幾個樣本」：

$$
\tau_g(\omega) = -\frac{d}{d\omega}\angle H(e^{j\omega})
$$

- **線性相位 FIR（係數對稱或反對稱）**：所有頻率的群延遲都是固定常數 $(M-1)/2$，因此脈衝波形通過後只會平移、**形狀不歪斜**。
- **IIR 濾波器（如單向 Butterworth）**：不同頻率延遲不同，會在脈衝後緣拖出振鈴（ringing）；若離線處理需要零延遲，請用雙向濾波 `sosfiltfilt`。

![FIR 線性相位與 IIR 暫態響應對比](../../assets/fig03_convolution.png)
