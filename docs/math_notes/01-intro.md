# 01｜取樣、重建與量化的數學筆記

> **建議先看互動式 Notebook**：[01 取樣與混疊](../../curriculum/01_dsp_basics/01_sampling_and_aliasing.ipynb)、[08 DAC 重建與量化](../../curriculum/02_dsp_advanced/08_reconstruction_and_quantization.ipynb)  
> **實戰題解**：[01_solutions.md](../../solutions/01_solutions.md) ｜ **圖表腳本**：`python scripts/01_intro_demo.py`

---

## 1. 取樣與混疊折疊公式

把連續訊號 $x_a(t)$ 每隔 $T_s = 1/f_s$ 秒取一個點，就得到離散序列 $x_d[n] = x_a(nT_s)$。
只要原始訊號最高頻率小於 $f_s / 2$（奈奎斯特頻率），取樣就不會遺失資訊；一旦有高於 $f_s / 2$ 的成分溜進來，它會「折疊」成假的低頻：

$$
f_{\text{alias}} = \left| f - \operatorname{round}\!\left(\frac{f}{f_s}\right) f_s \right|
$$

例如 `50 Hz` 用 `60 Hz` 取樣時，會折疊成 $|50 - 60| = 10\text{ Hz}$。這就是為什麼 ADC 前面一定要放**類比抗混疊濾波器**。

![取樣與混疊效應](../../assets/fig01_sampling_aliasing.png)

---

## 2. 為什麼「取樣率夠高」不代表波形自動變好？

取樣定理背後的**理想重建公式**需要把每個離散點乘上無限長的 $\operatorname{sinc}$ 波形再加總：

$$
x_r(t) = \sum_{n=-\infty}^{\infty} x_d[n]\,\operatorname{sinc}\!\left(\frac{t - nT_s}{T_s}\right)
$$

真實的數位類比轉換器（DAC）做不到無限長加總，通常先輸出階梯狀的**零階保持（ZOH）**，再靠後級類比低通濾波器把階梯磨平。這也解釋了為什麼同樣 100 Hz 取樣 5 Hz 訊號，理想 sinc 誤差只有 `1.67e-4`，而未濾波的 ZOH 誤差高達 `0.309`。

![三種重建核的誤差比較](../../assets/fig01_reconstruction.png)

---

## 3. 量化與 ADC 動態範圍（SQNR）

均勻量化把連續振幅切成間隔 $q = 2V_{\text{fs}} / 2^B$ 的階梯。假設誤差均勻分布在 $[-q/2, q/2]$，量化雜訊功率為 $q^2/12$。對於剛好填滿刻度的正弦波，訊號與量化雜訊比（SQNR）為：

$$
\mathrm{SQNR}_{\text{ideal}} = 6.02\,B + 1.76 \quad (\text{dB})
$$

**實務口訣**：ADC 每多 1 個位元，動態範圍就多約 **6 dB**。

---

## 4. DTFT 與 DFT 的關係

- **DTFT** 是對無限長序列做的連續頻譜（單位圓 $z = e^{j\omega}$ 上的連續函數）。
- **DFT（FFT 計算的對象）** 則是把長度 $N$ 的有限序列，在單位圓上等距採樣 $N$ 個點（間隔 $\Delta f = f_s/N$）。當頻率沒剛好落在格點上時，就會看到能量向兩旁擴散的**頻譜洩漏**。

![窗函數洩漏效應](../../assets/fig01_windowing.png)
