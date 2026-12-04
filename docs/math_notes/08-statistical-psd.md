# 08｜統計訊號處理與功率譜密度（PSD）筆記

> **建議先看互動式 Notebook**：[11 功率譜密度與 Welch](../../curriculum/02_dsp_advanced/11_psd_and_welch.ipynb)  
> **實戰題解**：[08_solutions.md](../../solutions/08_solutions.md) ｜ **圖表腳本**：`python scripts/08_statistical_psd_demo.py`

---

## 1. 為什麼單次週期圖（Periodogram）不會收斂？

週期圖直接對整段長度 $N$ 的訊號做一次 FFT 並取平方：

$$
\hat S_{xx}(f_k) = \frac{1}{N f_s}\left|\sum_{n=0}^{N-1} x[n]\,e^{-j2\pi kn/N}\right|^2
$$

對有限變異數的隨機過程而言，週期圖雖然是**無偏估計**，但每個 bin 的相對標準差永遠接近 **100%**（自由度只有 2 的 $\chi^2_2$ 分布）——**即使把 $N$ 放大幾百倍，這個劇烈抖動也不會消失**。

---

## 2. Bartlett 與 Welch 法：用解析度換取低變異數

把長度 $N$ 的記錄切成 $K$ 段長度為 $L$ 的子區段，各自算週期圖再平均：
- **Bartlett 法**：不重疊、矩形窗（變異數降為約 $1/K$）。
- **Welch 法**：允許 `50%`～`75%` 重疊並乘上 Hann 等平滑窗，進一步壓低旁瓣洩漏並補回重疊樣本，在同樣解析度下提供更平滑穩定的 PSD 估計。

![Periodogram、Bartlett 與 Welch PSD 比較](../../assets/fig08_psd_comparison.png)
![有色雜訊的 PSD 估計驗證](../../assets/fig08_colored_noise.png)
![正弦波在 Welch PSD 下的表現](../../assets/fig08_sinewave_psd.png)
