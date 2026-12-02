# 初學者互動式教學主線（Jupyter Notebooks）

這套教學專為**剛接觸訊號處理、或覺得原論文版文章太艱深**的學習者設計。
每一份 Notebook 都遵循「**生活直覺 → 視覺化圖表 → 動手改參數 → 常見迷思 → 小挑戰**」的節奏，先建立物理與圖形直覺，再於文末銜接 [articles/](../../docs/archive_articles/) 的嚴謹理論與數學推導。

## 環境設定（Python `.venv`）

本專案預設使用 `/Users/jiejiefu/Documents/Visual_Studio_Code/.venv`，已於 [.vscode/settings.json](../.vscode/settings.json) 設定好直譯器路徑：

1. 用 VS Code 開啟任一 `.ipynb` 檔案。
2. 若右上角尚未顯示該環境，點擊 **Select Kernel → Python Environments → `/Users/jiejiefu/Documents/Visual_Studio_Code/.venv/bin/python`**。
3. 依序執行每個 Cell，並試著修改裡面的頻率、取樣率或濾波參數觀察圖表變化。

## 學習路線圖

| 單元 | Notebook | 你會學到什麼 | 對應進階參考 |
|---|---|---|---|
| **00** | [00_hello_signal.ipynb](00_hello_signal.ipynb) | 訊號是什麼？振幅、頻率、相位與波形疊加 | [01-intro.md](../../docs/archive_articles/01-intro.md) |
| **01** | [01_sampling_and_aliasing.ipynb](01_sampling_and_aliasing.ipynb) | 取樣定理、車輪倒轉（混疊）與量化階梯 | [01-intro.md](../../docs/archive_articles/01-intro.md) |
| **02** | [02_fft_intuition.ipynb](02_fft_intuition.ipynb) | 用 `rfft` 把混合波拆回單一頻率、對抗雜訊 | [02-fft.md](../../docs/archive_articles/02-fft.md) |
| **03** | [03_windowing_and_leakage.ipynb](03_windowing_and_leakage.ipynb) | 頻譜洩漏、Hann 窗與「補零不能提高解析度」 | [02-fft.md](../../docs/archive_articles/02-fft.md) |
| **04** | [04_filtering_basics.ipynb](04_filtering_basics.ipynb) | 移動平均濾波、Butterworth 低通濾波器實戰 | [03-convolution.md](../../docs/archive_articles/03-convolution.md) |
| **05** | [05_stft_spectrogram.ipynb](05_stft_spectrogram.ipynb) | 隨時間變化的頻率：STFT 頻譜圖與時間/頻率取捨 | [04-stft.md](../../docs/archive_articles/04-stft.md) |
| **06** | [06_wavelet_denoising.ipynb](06_wavelet_denoising.ipynb) | 多尺度放大鏡：手寫 Haar 小波與軟閾值去噪 | [05-wavelets.md](../../docs/archive_articles/05-wavelets.md) |
| **07** | [07_ecg_capstone.ipynb](07_ecg_capstone.ipynb) | 實戰總結：模擬 ECG 心跳訊號去噪與心率計算 | [06-end-to-end.md](../../docs/archive_articles/06-end-to-end.md) |

## 學完之後往哪裡去？

當你對時域、頻域、濾波、STFT 與小波都有直覺後，可以進入 [articles/](../../docs/archive_articles/) 閱讀論文風格的進階系列（包含完整的 Z 轉換、統計功率譜 PSD、FIR 設計、自適應濾波、參數化譜估計與多速率處理），並搭配 [solutions/](../solutions/) 的 36 題練習深入驗證。
