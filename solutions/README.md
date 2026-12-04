# 實戰練習題解（Lab Solutions）

這裡收錄了 12 組進階練習（共 36 題）的完整解答與驗證腳本。每份解答都附有可直接執行的 Python 腳本（`solutions/NN_solutions_demo.py`）與實測圖表（`assets/solutions/`），專門用來驗證那些「直覺以為對、但實測不一定如此」的工程陷阱。

> **學習建議**：先跟著 [curriculum/01_dsp_basics/](../curriculum/01_dsp_basics/README.md) 與 [curriculum/02_dsp_advanced/](../curriculum/02_dsp_advanced/README.md) 的 16 份互動式 Notebook 建立直覺，再挑感興趣的主題來做這裡的延伸實驗。

## 題解目錄

| 篇號 | 題解文件 | 驗證腳本 | 對應 Notebook 單元 |
|---|---|---|---|
| 01 | [01_solutions.md](01_solutions.md) | `01_solutions_demo.py` | [01 取樣與混疊](../curriculum/01_dsp_basics/01_sampling_and_aliasing.ipynb)、[08 DAC 重建與量化](../curriculum/02_dsp_advanced/08_reconstruction_and_quantization.ipynb) |
| 02 | [02_solutions.md](02_solutions.md) | `02_solutions_demo.py` | [02 FFT 直覺](../curriculum/01_dsp_basics/02_fft_intuition.ipynb)、[03 窗函數與洩漏](../curriculum/01_dsp_basics/03_windowing_and_leakage.ipynb) |
| 03 | [03_solutions.md](03_solutions.md) | `03_solutions_demo.py` | [04 濾波入門](../curriculum/01_dsp_basics/04_filtering_basics.ipynb)、[09 相位延遲與循環卷積](../curriculum/02_dsp_advanced/09_phase_delay_and_circular_conv.ipynb) |
| 04 | [04_solutions.md](04_solutions.md) | `04_solutions_demo.py` | [05 STFT 與頻譜圖](../curriculum/01_dsp_basics/05_stft_spectrogram.ipynb) |
| 05 | [05_solutions.md](05_solutions.md) | `05_solutions_demo.py` | [06 小波去噪](../curriculum/01_dsp_basics/06_wavelet_denoising.ipynb) |
| 06 | [06_solutions.md](06_solutions.md) | `06_solutions_demo.py` | [07 ECG 實戰專題](../curriculum/01_dsp_basics/07_ecg_capstone.ipynb) |
| 07 | [07_solutions.md](07_solutions.md) | `07_solutions_demo.py` | [10 Z 轉換與穩定性](../curriculum/02_dsp_advanced/10_z_transform_and_stability.ipynb) |
| 08 | [08_solutions.md](08_solutions.md) | `08_solutions_demo.py` | [11 功率譜密度與 Welch](../curriculum/02_dsp_advanced/11_psd_and_welch.ipynb) |
| 09 | [09_solutions.md](09_solutions.md) | `09_solutions_demo.py` | [12 FIR 濾波器設計](../curriculum/02_dsp_advanced/12_fir_filter_design.ipynb) |
| 10 | [10_solutions.md](10_solutions.md) | `10_solutions_demo.py` | [13 自適應濾波 LMS](../curriculum/02_dsp_advanced/13_adaptive_filtering_lms.ipynb) |
| 11 | [11_solutions.md](11_solutions.md) | `11_solutions_demo.py` | [14 AR 參數化譜估計](../curriculum/02_dsp_advanced/14_parametric_spectral_ar.ipynb) |
| 12 | [12_solutions.md](12_solutions.md) | `12_solutions_demo.py` | [15 多速率訊號處理](../curriculum/02_dsp_advanced/15_multirate_dsp.ipynb) |

## 重新執行所有驗證腳本

```bash
make solutions
# 或單獨執行
/Users/jiejiefu/Documents/Visual_Studio_Code/.venv/bin/python solutions/01_solutions_demo.py
```
