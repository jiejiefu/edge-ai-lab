# 10｜自適應濾波（LMS / NLMS / RLS）：實戰題解

> **對應單元**：[13 自適應濾波 LMS](../curriculum/02_dsp_advanced/13_adaptive_filtering_lms.ipynb)  
> **原理筆記**：[10-adaptive-filtering.md](../docs/math_notes/10-adaptive-filtering.md) ｜ **驗證腳本**：`python solutions/10_solutions_demo.py`

---

## 練習 1：輸入訊號越「有色」（條件數 $\kappa$ 越大），LMS 就會變慢多少？

### 實測結果（`A_POLE` 從 `0.0` 掃到 `0.9`，$\kappa$ 從 `1.11` 升到 `74.72`）
- **LMS 收斂時間**：從 `512` samples 拉長到 `967` samples（幾乎線性成長 `5.9 * kappa + 606.6`）。更危險的是穩定步長上限 $2/\lambda_{\max}$ 從 `1.9285` 暴跌到 **`0.0899`**——固定 $\mu = 0.01$ 在白雜訊只用掉 `0.5%` 穩定預算，在有色輸入卻用掉 `11.1%`！
- **RLS 收斂時間**：始終穩定在 `57 ~ 109` samples，完全不受 $\kappa$ 影響（因為 RLS 內部會把相關矩陣 $\mathbf{R}$ 反矩陣除掉）。
- **NLMS 落在中間**：`32 → 156` samples，它正規化了總功率，但沒有正規化各頻率方向的形狀。

![練習 1：LMS、NLMS 與 RLS 在不同輸入條件數 kappa 下的收斂速度](../assets/solutions/sol10_kappa.png)

---

## 練習 2：RLS 的數值穩定性與對稱性檢查

> **原題勘誤**：
> 1. 原題用 `trace(abs(P - P.T))` 檢查逆相關矩陣 $\mathbf{P}$ 是否失去對稱性——這個指標對**任何矩陣永遠等於 0**（因為反對稱矩陣的對角線本來就全為 0！改用 Frobenius 範數才正確，實測僅 `4.4e-17`）。
> 2. 原題以為提高遺忘因子 $\lambda$ 會讓 $\mathbf{P}$ 溢位（Overflow）；實測 $\mathbf{P}$ 反而會**縮小** 20 倍（`1.50e-2 → 7.57e-4`），真正要注意的反而是定點數下的**下溢（Underflow）**。

![練習 2：RLS 逆相關矩陣 P 隨遺忘因子 lambda 變化的數值規模與穩定性](../assets/solutions/sol10_rls_stability.png)

---

## 練習 3：測量雜訊 $\sigma_v$ 放大 10 倍，失調量（Misadjustment）曲線會平移幾 dB？

> **原題勘誤**：原題猜測 `SIGMA_V` 從 `0.01` 升到 `0.1`（雜訊功率放大 100 倍）會讓兩條 dB 曲線相差 $20\log_{10}(100) = 20\text{ dB}$（先不論 $20\log_{10}100$ 其實是 `40 dB`）；實測偏移量只有 **`-0.04 ~ +0.34 dB`**（接近 **0 dB**）！

### 為什麼幾乎不動？
因為**失調量（Misadjustment）本身是一個「比值」**：$(\text{超額 MSE}) / (\text{背景雜訊地板})$。當背景雜訊功率變 100 倍時，分子跟分母同時乘上 100，兩者相除剛好消掉！

![練習 3：不同背景雜訊水準下的失調量曲線幾乎重合](../assets/solutions/sol10_misadjustment.png)
