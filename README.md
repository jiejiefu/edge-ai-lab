# Edge AI Lab｜從訊號處理到邊緣 AI 的動手教材

可執行的 Jupyter Notebook 教材：訊號處理直覺 → Deep Learning → Edge AI 部署。
Hands-on notebooks from DSP intuition to Deep Learning and Edge AI deployment (Traditional Chinese).

🌐 **[線上閱讀網站](https://jiejiefu.github.io/edge-ai-lab/)**（全部章節、程式與輸出，免安裝）

📍 **[完整學習地圖與閱讀路徑](ROADMAP.md)**　｜　[擴充規則](CONTRIBUTING.md)　｜　[名詞表](GLOSSARY.md)

課程分成**主線**（第 0～7 章，照順序讀）和**選修**。完整清單見 [ROADMAP](ROADMAP.md)。

## 第 0 章 起步

| Notebook | 主題 |
|---|---|
| [FND01_colab_and_notebooks](curriculum/00_foundations/FND01_colab_and_notebooks.ipynb) | Colab 與 Notebook 上手 |
| [FND02_numpy_arrays_and_broadcasting](curriculum/00_foundations/FND02_numpy_arrays_and_broadcasting.ipynb) | NumPy 陣列與廣播 |
| [FND03_vectorization_and_speed](curriculum/00_foundations/FND03_vectorization_and_speed.ipynb) | 向量化與效能 |
| [FND04_matplotlib_basics](curriculum/00_foundations/FND04_matplotlib_basics.ipynb) | Matplotlib 看懂資料 |

## 第 1 章 數學工具箱

| Notebook | 主題 |
|---|---|
| [FND05_vectors_matrices_dot_product](curriculum/00_foundations/FND05_vectors_matrices_dot_product.ipynb) | 向量、矩陣與內積 |
| [FND06_trigonometry_and_waves](curriculum/00_foundations/FND06_trigonometry_and_waves.ipynb) | 三角函數與波 |
| [FND07_derivatives_and_gradients](curriculum/00_foundations/FND07_derivatives_and_gradients.ipynb) | 微分與梯度 |
| [FND08_integrals_and_area](curriculum/00_foundations/FND08_integrals_and_area.ipynb) | 積分：累積與面積 |
| [FND09_probability_and_distributions](curriculum/00_foundations/FND09_probability_and_distributions.ipynb) | 機率與常見分布 |
| [FND10_maximum_likelihood_and_loss](curriculum/00_foundations/FND10_maximum_likelihood_and_loss.ipynb) | 最大似然與損失 |
| [FND11_fourier_intuition](curriculum/00_foundations/FND11_fourier_intuition.ipynb) | 傅立葉轉換的數學直覺 |
| [FND12_floating_point](curriculum/00_foundations/FND12_floating_point.ipynb) | 浮點數與數值誤差 |

## 第 2 章 機器學習基本功

| Notebook | 主題 |
|---|---|
| [ML01_linear_regression](curriculum/02_ml/ML01_linear_regression.ipynb) | 線性迴歸 |
| [ML02_logistic_regression](curriculum/02_ml/ML02_logistic_regression.ipynb) | 邏輯迴歸 |
| [ML03_data_splitting_and_leakage](curriculum/02_ml/ML03_data_splitting_and_leakage.ipynb) | 資料切分與洩漏 |
| [ML04_metrics_pr_roc](curriculum/02_ml/ML04_metrics_pr_roc.ipynb) | 評估指標與 PR/ROC |
| [ML05_reproducibility_and_seeds](curriculum/02_ml/ML05_reproducibility_and_seeds.ipynb) | 可重現實驗與亂數種子 |

## 第 3 章 神經網路

| Notebook | 主題 |
|---|---|
| [DL01_neuron_and_gradient_descent](curriculum/03_deep_learning/DL01_neuron_and_gradient_descent.ipynb) | 神經元與梯度下降 |
| [DL02_backprop_xor](curriculum/03_deep_learning/DL02_backprop_xor.ipynb) | 反向傳播解 XOR |
| [DL03_activation_functions](curriculum/03_deep_learning/DL03_activation_functions.ipynb) | 激活函數 |
| [DL04_loss_and_softmax](curriculum/03_deep_learning/DL04_loss_and_softmax.ipynb) | 損失函數與 softmax |
| [DL05_optimizers](curriculum/03_deep_learning/DL05_optimizers.ipynb) | 優化器 |
| [DL06_learning_rate_schedules](curriculum/03_deep_learning/DL06_learning_rate_schedules.ipynb) | 學習率排程 |
| [DL07_weight_initialization](curriculum/03_deep_learning/DL07_weight_initialization.ipynb) | 權重初始化 |
| [DL08_pytorch_training_overfitting](curriculum/03_deep_learning/DL08_pytorch_training_overfitting.ipynb) | 訓練迴圈與過擬合 |
| [DL09_pytorch_vs_tensorflow_loop](curriculum/03_deep_learning/DL09_pytorch_vs_tensorflow_loop.ipynb) | PyTorch 與 TensorFlow 對照 |
| [DL10_cnn_as_learned_filters](curriculum/03_deep_learning/DL10_cnn_as_learned_filters.ipynb) | CNN 與可學習濾波器 |
| [DL11_normalization_layers](curriculum/03_deep_learning/DL11_normalization_layers.ipynb) | 正規化層 |
| [DL12_residual_connections](curriculum/03_deep_learning/DL12_residual_connections.ipynb) | 殘差連接 |

## 第 4 章 讓模型變小變快

| Notebook | 主題 |
|---|---|
| [EDGE01_params_and_macs](curriculum/04_edge_ai/EDGE01_params_and_macs.ipynb) | 參數量與 MACs |
| [EDGE02_memory_peak](curriculum/04_edge_ai/EDGE02_memory_peak.ipynb) | 記憶體峰值與 activation |
| [EDGE03_onnx_export_and_latency](curriculum/04_edge_ai/EDGE03_onnx_export_and_latency.ipynb) | ONNX 匯出與延遲 |
| [EDGE04_quantization](curriculum/04_edge_ai/EDGE04_quantization.ipynb) | int8 量化 |
| [EDGE05_per_layer_sensitivity](curriculum/04_edge_ai/EDGE05_per_layer_sensitivity.ipynb) | 逐層敏感度 |
| [EDGE06_graph_optimization_and_fusion](curriculum/04_edge_ai/EDGE06_graph_optimization_and_fusion.ipynb) | 圖最佳化與運算融合 |
| [EDGE07_static_vs_dynamic_quantization](curriculum/04_edge_ai/EDGE07_static_vs_dynamic_quantization.ipynb) | 靜態與動態量化 |
| [EDGE08_calibration_methods](curriculum/04_edge_ai/EDGE08_calibration_methods.ipynb) | 校準方法 |
| [EDGE09_per_tensor_vs_per_channel](curriculum/04_edge_ai/EDGE09_per_tensor_vs_per_channel.ipynb) | per-tensor 與 per-channel |
| [EDGE10_mixed_precision_sweep](curriculum/04_edge_ai/EDGE10_mixed_precision_sweep.ipynb) | 混合精度掃描 |
| [EDGE11_quantization_aware_training](curriculum/04_edge_ai/EDGE11_quantization_aware_training.ipynb) | 量化感知訓練 |
| [EDGE12_pruning](curriculum/04_edge_ai/EDGE12_pruning.ipynb) | 剪枝 |
| [EDGE13_knowledge_distillation](curriculum/04_edge_ai/EDGE13_knowledge_distillation.ipynb) | 知識蒸餾 |
| [EDGE14_efficient_convolutions](curriculum/04_edge_ai/EDGE14_efficient_convolutions.ipynb) | 輕量卷積 |

## 第 5 章 部署

| Notebook | 主題 |
|---|---|
| [DEP01_deployment_flow_and_verification](curriculum/05_deployment/DEP01_deployment_flow_and_verification.ipynb) | 部署流程總覽與數值驗證 |
| [DEP02_preprocessing_consistency](curriculum/05_deployment/DEP02_preprocessing_consistency.ipynb) | 前處理一致性 |
| [DEP03_trustworthy_benchmark](curriculum/05_deployment/DEP03_trustworthy_benchmark.ipynb) | 可信的 benchmark |
| [DEP04_onnxruntime_session_options](curriculum/05_deployment/DEP04_onnxruntime_session_options.ipynb) | ONNX Runtime 執行設定 |
| [DEP05_inspect_the_graph](curriculum/05_deployment/DEP05_inspect_the_graph.ipynb) | 計算圖檢查 |
| [DEP06_litert_conversion](curriculum/05_deployment/DEP06_litert_conversion.ipynb) | LiteRT 轉換 |
| [DEP07_litert_full_integer](curriculum/05_deployment/DEP07_litert_full_integer.ipynb) | LiteRT 全整數量化 |
| [DEP08_onnxruntime_vs_litert](curriculum/05_deployment/DEP08_onnxruntime_vs_litert.ipynb) | ONNX Runtime 與 LiteRT 比較 |

## 第 6 章 上裝置

| Notebook | 主題 |
|---|---|
| [SYS01_roofline](curriculum/06_systems/SYS01_roofline.ipynb) | roofline 與記憶體頻寬 |
| [SYS02_cpp_int8_convolution](curriculum/06_systems/SYS02_cpp_int8_convolution.ipynb) | C++ 手寫 int8 卷積 |
| [SYS03_memory_ownership_and_raii](curriculum/06_systems/SYS03_memory_ownership_and_raii.ipynb) | 記憶體所有權與 RAII |
| [SYS04_sanitizers](curriculum/06_systems/SYS04_sanitizers.ipynb) | Sanitizer 抓記憶體錯誤 |
| [SYS05_onnxruntime_cpp](curriculum/06_systems/SYS05_onnxruntime_cpp.ipynb) | ONNX Runtime C++ API |
| [SYS06_linux_profiling](curriculum/06_systems/SYS06_linux_profiling.ipynb) | Linux 效能分析 |
| [SYS07_arm_and_simd](curriculum/06_systems/SYS07_arm_and_simd.ipynb) | ARM 與 SIMD |
| [SYS08_npu_and_delegate](curriculum/06_systems/SYS08_npu_and_delegate.ipynb) | NPU 與 delegate |

## 選修 C：端側生成式 AI

| Notebook | 主題 |
|---|---|
| [LLM01_attention_intuition](curriculum/10_llm/LLM01_attention_intuition.ipynb) | Attention 直覺 |

## 選修 D：延伸機器學習

| Notebook | 主題 |
|---|---|
| [ADV07_transfer_learning](curriculum/11_advanced/ADV07_transfer_learning.ipynb) | 遷移學習 |
| [ADV08_autoencoder](curriculum/11_advanced/ADV08_autoencoder.ipynb) | Autoencoder |

本機執行建議使用獨立 venv：`pip install -r requirements.txt -r requirements-dl.txt jupyter`（DL09 另需 `-r requirements-tf.txt`）。DEP06～DEP08 請另開 venv 安裝 `-r requirements-litert.txt`。

## 訊號處理 DSP

本專案提供**從直覺入門到工程實戰**的數位訊號處理（DSP）學習資源，所有範例皆以 Python（NumPy、SciPy、Matplotlib）實作與視覺化，**所有 Notebook 皆已預先執行並保留圖表輸出，在 GitHub 上免安裝即可直接瀏覽圖文結果**：

1. **初學者互動主線（推薦入門）**：位於 [curriculum/01_dsp_basics/](curriculum/01_dsp_basics/README.md)，8 份 Jupyter Notebook（`00`～`07`），從生活直覺與動手改參數開始。
2. **進階實戰與工程專題**：位於 [curriculum/02_dsp_advanced/](curriculum/02_dsp_advanced/README.md)，8 份 Jupyter Notebook（`08`～`15`），延續同樣的白話直覺與實例，深入 DAC 重建、相位延遲、Z 轉換、Welch PSD、FIR 設計、LMS 自適應濾波、AR 譜估計與多速率處理。
3. **原始論文版參考封存**：原 12 篇雙語論文風格文章與 [solutions/](solutions/) 36 題實測解答保留於 [docs/math_notes/](docs/math_notes/)，供查閱嚴謹數學推導與數值驗證表。

This repository provides a **progressive interactive** signal processing curriculum in Jupyter Notebooks (`00`–`15`), plus archived paper-style references:

1. **Beginner Track (`00`–`07`)**: [curriculum/01_dsp_basics/](curriculum/01_dsp_basics/README.md) — intuition-first interactive notebooks.
2. **Advanced Track (`08`–`15`)**: [curriculum/02_dsp_advanced/](curriculum/02_dsp_advanced/README.md) — practical engineering topics in the same approachable style.
3. **Archived Paper Series**: [docs/math_notes/](docs/math_notes/) & [solutions/](solutions/) — original 12 bilingual deep-dive articles and 36 worked exercises.

## 初學者學習路線 Beginner Track ([curriculum/01_dsp_basics/](curriculum/01_dsp_basics/README.md))

| 單元 | Notebook | 主題 Topic | 原始論文參考 |
|---|---|---|---|
| 00 | [00_hello_signal.ipynb](curriculum/01_dsp_basics/00_hello_signal.ipynb) | 訊號是什麼？振幅、頻率、相位與疊加 | [01-intro.md](docs/math_notes/01-intro.md) |
| 01 | [01_sampling_and_aliasing.ipynb](curriculum/01_dsp_basics/01_sampling_and_aliasing.ipynb) | 取樣與混疊：為什麼車輪會倒轉？ | [01-intro.md](docs/math_notes/01-intro.md) |
| 02 | [02_fft_intuition.ipynb](curriculum/01_dsp_basics/02_fft_intuition.ipynb) | 頻域直覺：用 `rfft` 拆解混合波 | [02-fft.md](docs/math_notes/02-fft.md) |
| 03 | [03_windowing_and_leakage.ipynb](curriculum/01_dsp_basics/03_windowing_and_leakage.ipynb) | 頻譜洩漏、Hann 窗與解析度迷思 | [02-fft.md](docs/math_notes/02-fft.md) |
| 04 | [04_filtering_basics.ipynb](curriculum/01_dsp_basics/04_filtering_basics.ipynb) | 移動平均與 Butterworth 低通濾波器 | [03-convolution.md](docs/math_notes/03-convolution.md) |
| 05 | [05_stft_spectrogram.ipynb](curriculum/01_dsp_basics/05_stft_spectrogram.ipynb) | STFT 與頻譜圖：看見時間的變化 | [04-stft.md](docs/math_notes/04-stft.md) |
| 06 | [06_wavelet_denoising.ipynb](curriculum/01_dsp_basics/06_wavelet_denoising.ipynb) | 多尺度放大鏡：Haar 小波去噪 | [05-wavelets.md](docs/math_notes/05-wavelets.md) |
| 07 | [07_ecg_capstone.ipynb](curriculum/01_dsp_basics/07_ecg_capstone.ipynb) | 實戰小專題：ECG 去噪與心率偵測 | [06-end-to-end.md](docs/math_notes/06-end-to-end.md) |

## 進階工程專題 Advanced Track ([curriculum/02_dsp_advanced/](curriculum/02_dsp_advanced/README.md))

| 單元 | Notebook | 主題 Topic | 原始論文參考 |
|---|---|---|---|
| 08 | [08_reconstruction_and_quantization.ipynb](curriculum/02_dsp_advanced/08_reconstruction_and_quantization.ipynb) | DAC 重建（ZOH vs 線性 vs Sinc）與量化極限 | [01-intro.md](docs/math_notes/01-intro.md) |
| 09 | [09_phase_delay_and_circular_conv.ipynb](curriculum/02_dsp_advanced/09_phase_delay_and_circular_conv.ipynb) | 相位延遲／群延遲與 FFT 循環卷積補零陷阱 | [03-convolution.md](docs/math_notes/03-convolution.md) |
| 10 | [10_z_transform_and_stability.ipynb](curriculum/02_dsp_advanced/10_z_transform_and_stability.ipynb) | Z 轉換與極零點：為什麼系統會發散爆炸？ | [07-z-transform.md](docs/math_notes/07-z-transform.md) |
| 11 | [11_psd_and_welch.ipynb](curriculum/02_dsp_advanced/11_psd_and_welch.ipynb) | 功率譜密度（PSD）：Welch 法實戰 | [08-statistical-psd.md](docs/math_notes/08-statistical-psd.md) |
| 12 | [12_fir_filter_design.ipynb](curriculum/02_dsp_advanced/12_fir_filter_design.ipynb) | FIR 濾波器設計：窗函數法 vs Parks–McClellan | [09-fir-design.md](docs/math_notes/09-fir-design.md) |
| 13 | [13_adaptive_filtering_lms.ipynb](curriculum/02_dsp_advanced/13_adaptive_filtering_lms.ipynb) | 自適應濾波（LMS / NLMS）：主動抗噪耳機原理 | [10-adaptive-filtering.md](docs/math_notes/10-adaptive-filtering.md) |
| 14 | [14_parametric_spectral_ar.ipynb](curriculum/02_dsp_advanced/14_parametric_spectral_ar.ipynb) | 短資料的救星：AR 參數化譜估計 | [11-parametric-spectral.md](docs/math_notes/11-parametric-spectral.md) |
| 15 | [15_multirate_dsp.ipynb](curriculum/02_dsp_advanced/15_multirate_dsp.ipynb) | 多速率處理：降取樣、升取樣與分數倍變速 | [12-multirate.md](docs/math_notes/12-multirate.md) |

## 實戰練習題解 Lab Solutions

12 組延伸練習（共 36 題）皆已改寫為白話實戰題解，附可執行的 Python 驗證腳本與 37 張實測圖表，請見 [solutions/README.md](solutions/README.md)。

```bash
make solutions
```

## 目錄結構 Directory Structure

```
edge-ai-lab/
├── Makefile                    # Standard task runner (verify-notebooks, save-notebooks, figures, solutions)
├── pyproject.toml              # Modern Python project metadata & dependency groups
├── requirements.txt            # Pip-compatible dependency floors
├── README.md                   # Project overview & curriculum roadmap
├── CLAUDE.md                   # Project context & conventions
├── curriculum/                 # Learning tracks
│   ├── 00_foundations/           # Python / NumPy / math basics
│   ├── 01_dsp_basics/            # Beginner interactive track (8 Jupyter notebooks, 00–07)
│   └── 02_dsp_advanced/            # Advanced engineering track (8 Jupyter notebooks, 08–15)
├── solutions/                  # 12 concise lab solution guides + verification scripts
├── scripts/
│   ├── theme.py                # Shared visual theme + DSP helpers
│   ├── 01_intro_demo.py … 12_multirate_demo.py
│   └── experiments/            # Private local experiments (gitignored)
├── assets/                     # 30 math-note PNGs + 37 solution PNGs
├── docs/                       # Math notes (archive_articles/), release notes & template
│   ├── IMPROVEMENT_PLAN.md
│   ├── RELEASE_NOTES.md
│   └── templates/
└── tools/                      # build_series.sh, verify_notebooks.py, pandoc filters & CSS
```

## 快速開始 Quick Start

```bash
# 1. 驗證所有初學者 Notebook（自動使用 .venv）
make verify-notebooks

# 2. 生成進階文章圖表 / 練習解答圖表
make figures
make solutions

# 3. 構建進階文章雙語 HTML（需 pandoc）；PDF 另外需要 xelatex + CJK 字型
make build
```

Every script prints the measurements that the corresponding article quotes, so
article text can be checked against regenerated output. Each script also writes
to `assets/` resolved from its own location, so it works from any directory.

## 視覺樣式 Visual Style

All figures share one theme, defined in `scripts/theme.py`:

- One typography scale, grid weight and savefig policy
- Semantic colours that mean the same thing in every article — green is always a
  known ground truth, red is always an error or a spurious feature, blue is
  always the measured data
- A single perceptual colormap for all 2-D magnitude data, so colour carries the
  same intuition from one figure to the next
- `single_sided_mag()`, the one amplitude-spectrum convention used by every
  script, which makes magnitudes comparable across articles

Figure labels are in English throughout, following DSP convention; article text
and captions are bilingual.

## 技術棧 Tech Stack

- **Python 3.10+** with NumPy, SciPy, Matplotlib, PyWavelets
- **Pandoc** (optional, for HTML export)
- **XeLaTeX** with a CJK font (optional, for PDF export)