# 07｜Z 轉換、極零點與雙線性轉換的數學筆記

> **建議先看互動式 Notebook**：[10 Z 轉換與穩定性](../../curriculum/02_dsp_advanced/10_z_transform_and_stability.ipynb)  
> **實戰題解**：[07_solutions.md](../../solutions/07_solutions.md) ｜ **圖表腳本**：`python scripts/07_ztransform_demo.py`

---

## 1. Z 轉換與收斂域（ROC）

將離散序列 $x[n]$ 映射到複數平面 $z$ 上：

$$
X(z) = \sum_{n=-\infty}^{\infty} x[n]\,z^{-n}
$$

- **收斂域（ROC）** 決定序列是因果（$|z| > r_{\max}$）還是反因果（$|z| < r_{\min}$）。
- **BIBO 穩定判準**：一個因果系統穩定的充要條件是**所有極點都在單位圓內（$|p_k| < 1$）**，即 ROC 包含單位圓 $|z| = 1$。極點跑到單位圓外（如 $|p| = 1.149$）時，脈衝響應會指數爆炸。

![極零點圖與單位圓穩定性](../../assets/fig07_polezero.png)
![穩定與不穩定系統的脈衝響應](../../assets/fig07_impulse.png)

---

## 2. `butter()` 的係數從哪裡來？

`scipy.signal.butter(N, fc, fs=fs)` 的背後包含三個步驟：
1. 建立類比 Butterworth 原型極點（在左半平面等角分布在半徑 $\Omega_c$ 的圓上）。
2. **頻率預畸變（Pre-warping）**：$\Omega_p = 2f_s \tan(\pi f_c / f_s)$，補償雙線性轉換的頻率壓縮。
3. **雙線性轉換（Bilinear Transform）**：將 $s = 2f_s \frac{1 - z^{-1}}{1 + z^{-1}}$ 代入，把類比左半平面直接映射到數位單位圓內部。

![展開相位與頻率響應](../../assets/fig07_freqz.png)
