# 09｜FIR 濾波器設計的數學筆記

> **建議先看互動式 Notebook**：[12 FIR 濾波器設計](../../curriculum/02_dsp_advanced/12_fir_filter_design.ipynb)  
> **實戰題解**：[09_solutions.md](../../solutions/09_solutions.md) ｜ **圖表腳本**：`python scripts/09_fir_design_demo.py`

---

## 1. 線性相位的四種類型

FIR 係數只要滿足**對稱**（$h[n] = h[M-1-n]$，Type I/II）或**反對稱**（$h[n] = -h[M-1-n]$，Type III/IV），就能保證嚴格線性相位（群延遲固定為 $(M-1)/2$）。
- 注意：**偶數長度對稱（Type II）**在 Nyquist 頻率處必為零，不適合設計高通濾波器。

---

## 2. 窗函數法 vs Parks–McClellan（Remez）

- **窗函數法（`firwin`）**：將理想 $\operatorname{sinc}$ 脈衝響應乘上窗函數截斷。優點是簡單好調，缺點是阻帶衰減受限於窗函數本身的旁瓣地板（例如 Hamming 卡在約 `-43 ~ -60 dB`）。
- **Parks–McClellan（`remez`）**：求解 Chebyshev 極小化最大誤差問題（Alternation Theorem），讓通帶與阻帶誤差呈**等波紋（Equiripple）**均勻分布，在相同階數下可得到最窄的過渡帶（往往比窗函數法省下 30%～50% 抽頭數）。

![窗函數法設計特性](../../assets/fig09_window_method.png)
![Parks-McClellan 與窗函數法比較](../../assets/fig09_pm_vs_window.png)
![兩種設計法的脈衝響應對比](../../assets/fig09_impulse.png)
