# 進階實戰與工程專題（Jupyter Notebooks）

這套進階單元延續 [01_dsp_basics](../01_dsp_basics/README.md) 的「**生活直覺 → 視覺化圖表 → 動手改參數 → 常見工程陷阱**」風格，帶你深入數位訊號處理在真實工程中最常遇到、也最實用的 8 個主題。

> 若需要查閱原始論文風格的嚴謹數學推導與數值驗證表，可前往 [docs/archive_articles/](../../docs/archive_articles/) 與 [solutions/](../../solutions/)。

## 進階單元目錄

| 單元 | Notebook | 你會學到什麼 | 對應原始論文參考 |
|---|---|---|---|
| **08** | [08_reconstruction_and_quantization.ipynb](08_reconstruction_and_quantization.ipynb) | DAC 重建（ZOH vs 線性 vs Sinc）與量化動態範圍（6 dB/bit） | [01-intro.md](../../docs/archive_articles/01-intro.md) |
| **09** | [09_phase_delay_and_circular_conv.ipynb](09_phase_delay_and_circular_conv.ipynb) | 相位延遲／群延遲差異與 FFT 循環卷積補零陷阱 | [03-convolution.md](../../docs/archive_articles/03-convolution.md) |
| **10** | [10_z_transform_and_stability.ipynb](10_z_transform_and_stability.ipynb) | Z 轉換與極零點：為什麼系統會發散爆炸？ | [07-z-transform.md](../../docs/archive_articles/07-z-transform.md) |
| **11** | [11_psd_and_welch.ipynb](11_psd_and_welch.ipynb) | 功率譜密度（PSD）：為什麼不能只做一次 FFT？Welch 法實戰 | [08-statistical-psd.md](../../docs/archive_articles/08-statistical-psd.md) |
| **12** | [12_fir_filter_design.ipynb](12_fir_filter_design.ipynb) | FIR 濾波器設計：窗函數法 vs Parks–McClellan 等波紋最佳化 | [09-fir-design.md](../../docs/archive_articles/09-fir-design.md) |
| **13** | [13_adaptive_filtering_lms.ipynb](13_adaptive_filtering_lms.ipynb) | 自適應濾波（LMS / NLMS）：主動抗噪耳機如何即時消音 | [10-adaptive-filtering.md](../../docs/archive_articles/10-adaptive-filtering.md) |
| **14** | [14_parametric_spectral_ar.ipynb](14_parametric_spectral_ar.ipynb) | 短資料的救星：AR 參數化譜估計與階數選擇 | [11-parametric-spectral.md](../../docs/archive_articles/11-parametric-spectral.md) |
| **15** | [15_multirate_dsp.ipynb](15_multirate_dsp.ipynb) | 多速率處理：降取樣、升取樣、抗混疊與分數倍變速 | [12-multirate.md](../../docs/archive_articles/12-multirate.md) |
