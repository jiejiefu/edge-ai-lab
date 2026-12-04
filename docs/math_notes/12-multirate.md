# 12｜多速率訊號處理與濾波器組筆記

> **建議先看互動式 Notebook**：[15 多速率訊號處理](../../curriculum/02_dsp_advanced/15_multirate_dsp.ipynb)  
> **實戰題解**：[12_solutions.md](../../solutions/12_solutions.md) ｜ **圖表腳本**：`python scripts/12_multirate_demo.py`

---

## 1. 降取樣、升取樣與分數倍轉換

- **$M$ 倍降取樣（Decimation）**：先通過截止在 $f_s / (2M)$ 的低通抗混疊濾波器，再每 $M$ 點取 1 點。
- **$L$ 倍升取樣（Interpolation）**：先在樣本間補 $L-1$ 個零（會產生高頻鏡像鬼影），再通過截止在 $f_s / (2L)$（相對於升頻後速率）的補償低通濾波器（增益乘上 $L$）。
- **分數倍轉換（$L / M$）**：先升 $L$ 倍再降 $M$ 倍時，兩顆濾波器可合併成同一顆低通，相對於高頻中間速率的正確截止頻率為 $\min\!\left(\frac{1}{2L},\ \frac{1}{2M}\right)$（即原始輸入頻寬的 $\min(f_s/2,\ (L/M)\cdot f_s/2)$）。實務上使用 `scipy.signal.resample_poly` 的多相實作即可一次搞定。

![降取樣前未抗混疊濾波的災難](../../assets/fig12_decimation.png)
![分數倍轉換與升頻鏡像抑制](../../assets/fig12_rate_conversion.png)

---

## 2. 兩通道完美重建（PR）濾波器組

將訊號拆成低頻與高頻兩個子帶各自 2 倍降取樣處理後，只要分析／合成濾波器組滿足正交／雙正交條件並補齊延遲對齊，就能以機器精度等級（MSE $\sim 10^{-32}$）完美還原原訊號。

![兩通道完美重建濾波器組誤差](../../assets/fig12_filterbank.png)
