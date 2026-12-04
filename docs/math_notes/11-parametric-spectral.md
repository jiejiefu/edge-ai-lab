# 11｜參數化譜估計（AR / MA / ARMA）筆記

> **建議先看互動式 Notebook**：[14 AR 參數化譜估計](../../curriculum/02_dsp_advanced/14_parametric_spectral_ar.ipynb)  
> **實戰題解**：[11_solutions.md](../../solutions/11_solutions.md) ｜ **圖表腳本**：`python scripts/11_parametric_spectral_demo.py`

---

## 1. 為什麼短資料適合用 AR 模型？

傳統 FFT 受限於雷利解析度 $\Delta f \approx f_s/N$；當紀錄極短（如 $N=64$）時，相近的雙音會直接合併。
自回歸模型 $\mathrm{AR}(p)$ 假設訊號由白雜訊 $\varepsilon[n]$ 通過全極點系統產生：

$$
x[n] = -\sum_{k=1}^{p} a_k\,x[n-k] + \varepsilon[n], \qquad S_{xx}(f) = \frac{\sigma_\varepsilon^2}{\left|1 + \sum_{k=1}^{p} a_k e^{-j2\pi f k/f_s}\right|^2}
$$

因為模型不在資料兩端硬做加窗截斷，只要信噪比足夠，AR 譜估計就能畫出比 FFT 銳利許多的共振峰。

![短資料下的 FFT 與 AR 譜估計比較](../../assets/fig11_short_data.png)
![AR、MA 與 ARMA 模型特性比較](../../assets/fig11_ar_process.png)

---

## 2. 階數選擇（AIC 與 BIC）

階數 $p$ 選太小會糊掉，選太大則會把雜訊擬合成假峰。常用準則透過懲罰項平衡擬合誤差 $\hat\sigma_p^2$ 與參數個數：

$$
\mathrm{AIC}(p) = N\ln\hat\sigma_p^2 + 2p, \qquad \mathrm{BIC}(p) = N\ln\hat\sigma_p^2 + p\ln N
$$

資料量 $N$ 較大時，BIC 的懲罰比 AIC 更重，較不容易過度擬合。

![AIC、BIC 與保留集誤差的階數選擇](../../assets/fig11_order_selection.png)
