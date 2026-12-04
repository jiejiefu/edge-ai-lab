# 10｜自適應濾波（LMS / NLMS / RLS）筆記

> **建議先看互動式 Notebook**：[13 自適應濾波 LMS](../../curriculum/02_dsp_advanced/13_adaptive_filtering_lms.ipynb)  
> **實戰題解**：[10_solutions.md](../../solutions/10_solutions.md) ｜ **圖表腳本**：`python scripts/10_adaptive_filtering_demo.py`

---

## 1. LMS 與 NLMS 更新式

當未知系統或噪音環境會隨時間變化時，自適應濾波器透過最小化瞬時誤差 $e[n] = d[n] - \mathbf{w}_n^{\mathsf{T}}\mathbf{x}_n$ 線上調整權重：

$$
\text{LMS:}\quad \mathbf{w}_{n+1} = \mathbf{w}_n + \mu\,e[n]\,\mathbf{x}_n
$$

$$
\text{NLMS:}\quad \mathbf{w}_{n+1} = \mathbf{w}_n + \frac{\mu}{\epsilon + \|\mathbf{x}_n\|_2^2}\,e[n]\,\mathbf{x}_n
$$

- **LMS 穩定條件**：$0 < \mu < 2/\lambda_{\max}$，其中 $\lambda_{\max}$ 是輸入相關矩陣 $\mathbf{R}$ 的最大特徵值。當輸入高度有色（條件數 $\kappa = \lambda_{\max}/\lambda_{\min}$ 很大）時，LMS 收斂會明顯變慢。
- **NLMS** 用輸入能量正規化步長，穩定範圍固定在 $0 < \mu < 2$，對訊號音量變化更穩健。

---

## 2. RLS（遞迴最小平方）

RLS 每一步利用逆相關矩陣 $\mathbf{P}_n$ 把特徵值擴散度消掉，收斂速度幾乎不受輸入條件數 $\kappa$ 影響（往往比 LMS 快一個數量級），代價是每步計算複雜度從 $\mathcal{O}(M)$ 升到 $\mathcal{O}(M^2)$。

![LMS、NLMS 與 RLS 收斂曲線對比](../../assets/fig10_convergence.png)
![收斂後的濾波器係數追蹤](../../assets/fig10_coefficients.png)
![步長對收斂速度與穩定性的影響](../../assets/fig10_stepsize.png)
