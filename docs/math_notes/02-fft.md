# 02｜傅立葉變換與窗函數的數學筆記

> **建議先看互動式 Notebook**：[02 FFT 直覺](../../curriculum/01_dsp_basics/02_fft_intuition.ipynb)、[03 窗函數與洩漏](../../curriculum/01_dsp_basics/03_windowing_and_leakage.ipynb)  
> **實戰題解**：[02_solutions.md](../../solutions/02_solutions.md) ｜ **圖表腳本**：`python scripts/02_fft_demo.py`

---

## 1. 為什麼 FFT 比直接算快這麼多？

直接照定義計算 $N$ 點 DFT 需要 $N^2$ 次乘加運算；Cooley–Tukey radix-2 FFT 透過把序列拆成**偶數項**與**奇數項**兩半遞迴計算：

$$
X[k] = E[k] + W_N^k O[k], \qquad X[k + N/2] = E[k] - W_N^k O[k]
$$

因為 $W_N^k = e^{-j2\pi k/N}$ 具有週期性與對稱性，每層只需 $N/2$ 次蝴蝶運算，總共 $\log_2 N$ 層，複雜度從 $\mathcal{O}(N^2)$ 降到 $\mathcal{O}(N \log N)$（例如 $N=4096$ 時運算量差了約 340 倍）。

---

## 2. 頻譜洩漏與窗函數的兩大指標

DFT 隱含了「把長度 $N$ 的訊號首尾相接無限重複」。如果接縫處出現斷崖跳變，遠端旁瓣只能以 $1/f$（`-6 dB/octave`）緩慢衰減；若用 Hann 等平滑窗把兩端壓到 0，接縫連續，衰減就能加速到 $1/f^3$（`-18 dB/octave`）。

選窗函數時主要看兩個指標：
1. **主瓣寬度 / 旁瓣峰值**：主瓣越窄解析度越好，但旁瓣越高越容易蓋住旁邊的小訊號。
2. **相干增益（Coherent Gain）與 ENBW**：加窗會讓整體振幅縮小，因此振幅要除以 `sum(w)` 補回；補回後單一 bin 收進來的白雜訊功率會放大 **ENBW** 倍（Hann 窗為 `1.5` 倍）。

![四種窗函數的頻譜比較](../../assets/fig02_window_comparison.png)

---

## 3. 補零（Zero-Padding）與解析度上限

在 $N$ 點資料後面補零到 $M$ 點，數學上只是把**同一段 $N$ 點訊號的 DTFT** 畫在更密的頻率格點上，時間長度 $T = N/f_s$ 並沒有增加，因此**無法把原本糊在一起的兩個頻率分開**。

真正決定頻率解析度的是觀測時間 $T$：$\Delta f \approx f_s / N = 1 / T$。

![補零只做內插不提高解析度](../../assets/fig02_zero_padding.png)
![真正拉長紀錄才能分辨相近頻率](../../assets/fig02_resolution.png)
