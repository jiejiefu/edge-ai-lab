# 課程架構 v2

> 取代原本「11 個主題 + 多條閱讀路徑」的編排。目標讀者是新手，終點是 **Edge AI 部署工程師**。

## 只要記得兩件事

1. **主線**：第 0 章到第 7 章，照順序讀。
2. **選修書架**：需要哪個領域再拿，不影響主線。

已經會的章節可以跳過，用該章的里程碑自我檢查。

## 主線（68 個單元，已有 47 個）

| 章 | 里程碑（讀完你能做到） |
|---|---|
| 0 起步 | 能打開筆記、算陣列、畫圖 |
| 1 數學工具箱 | 看懂後面會用到的公式 |
| 2 機器學習基本功 | 會切資料、訓練、評估，不被分數騙 |
| 3 神經網路 | 自己訓練一個分類模型 |
| 4 讓模型變小變快 | 量出成本，把模型匯出並壓縮 |
| 5 部署 | 用 Runtime 跑起來，並證明結果沒錯 |
| 6 上裝置 | 理解 C++、記憶體、硬體限制 |
| 7 畢業專題 | 端到端做完一個可展示的作品 |

### 第 0 起步

里程碑：能打開筆記、算陣列、畫圖。

| 順序 | 單元 | 主題 | 狀態 |
|---|---|---|---|
| 0-01 | [FND01](curriculum/00_foundations/FND01_colab_and_notebooks.ipynb) | Colab 與 Notebook 上手 | ✅ |
| 0-02 | [FND02](curriculum/00_foundations/FND02_numpy_arrays_and_broadcasting.ipynb) | NumPy 陣列與廣播 | ✅ |
| 0-03 | [FND03](curriculum/00_foundations/FND03_vectorization_and_speed.ipynb) | 向量化與效能 | ✅ |
| 0-04 | [FND04](curriculum/00_foundations/FND04_matplotlib_basics.ipynb) | Matplotlib 看懂資料 | ✅ |

### 第 1 數學工具箱

里程碑：看懂後面會用到的公式。

| 順序 | 單元 | 主題 | 狀態 |
|---|---|---|---|
| 1-01 | [FND05](curriculum/00_foundations/FND05_vectors_matrices_dot_product.ipynb) | 向量、矩陣與內積 | ✅ |
| 1-02 | FND11 | 三角函數與波 | 🆕 新增 |
| 1-03 | FND06 | 微分與梯度 | ⬜ |
| 1-04 | FND12 | 積分：累積與面積 | 🆕 新增 |
| 1-05 | FND07 | 機率與常見分布 | ⬜ |
| 1-06 | FND08 | 最大似然與損失 | ⬜ |
| 1-07 | FND13 | 傅立葉轉換的數學直覺 | 🆕 新增 |
| 1-08 | FND09 | 浮點數與數值誤差 | ⬜ |

### 第 2 機器學習基本功

里程碑：會切資料、訓練、評估，不被分數騙。

| 順序 | 單元 | 主題 | 狀態 |
|---|---|---|---|
| 2-01 | ML01 | 線性迴歸 | ⬜ |
| 2-02 | ML02 | 邏輯迴歸 | ⬜ |
| 2-03 | ML03 | 資料切分與洩漏 | ⬜ |
| 2-04 | ML05 | 評估指標與 PR/ROC | ⬜ |
| 2-05 | FND10 | 可重現實驗與亂數種子 | ⬜ |

### 第 3 神經網路

里程碑：自己訓練一個分類模型。

| 順序 | 單元 | 主題 | 狀態 |
|---|---|---|---|
| 3-01 | [DL01](curriculum/03_deep_learning/DL01_neuron_and_gradient_descent.ipynb) | 神經元與梯度下降 | ✅ |
| 3-02 | [DL02](curriculum/03_deep_learning/DL02_backprop_xor.ipynb) | 反向傳播解 XOR | ✅ |
| 3-03 | [DL05](curriculum/03_deep_learning/DL05_activation_functions.ipynb) | 激活函數 | ✅ |
| 3-04 | [DL06](curriculum/03_deep_learning/DL06_loss_and_softmax.ipynb) | 損失函數與 softmax | ✅ |
| 3-05 | [DL07](curriculum/03_deep_learning/DL07_optimizers.ipynb) | 優化器 | ✅ |
| 3-06 | [DL08](curriculum/03_deep_learning/DL08_learning_rate_schedules.ipynb) | 學習率排程 | ✅ |
| 3-07 | [DL09](curriculum/03_deep_learning/DL09_weight_initialization.ipynb) | 權重初始化 | ✅ |
| 3-08 | [DL03](curriculum/03_deep_learning/DL03_pytorch_training_overfitting.ipynb) | 訓練迴圈與過擬合 | ✅ |
| 3-09 | [DL15](curriculum/03_deep_learning/DL15_pytorch_vs_tensorflow_loop.ipynb) | PyTorch 與 TensorFlow 對照 | ✅ |
| 3-10 | [DL04](curriculum/03_deep_learning/DL04_cnn_as_learned_filters.ipynb) | CNN 與可學習濾波器 | ✅ |
| 3-11 | [DL10](curriculum/03_deep_learning/DL10_normalization_layers.ipynb) | 正規化層 | ✅ |
| 3-12 | [DL11](curriculum/03_deep_learning/DL11_residual_connections.ipynb) | 殘差連接 | ✅ |

### 第 4 讓模型變小變快

里程碑：量出成本，把模型匯出並壓縮。

| 順序 | 單元 | 主題 | 狀態 |
|---|---|---|---|
| 4-01 | [SYS01](curriculum/06_systems/SYS01_params_and_macs.ipynb) | 參數量與 MACs | ✅ |
| 4-02 | [SYS02](curriculum/06_systems/SYS02_memory_peak.ipynb) | 記憶體峰值與 activation | ✅ |
| 4-03 | [EDGE01](curriculum/04_edge_ai/EDGE01_onnx_export_and_latency.ipynb) | ONNX 匯出與延遲 | ✅ |
| 4-04 | [EDGE02](curriculum/04_edge_ai/EDGE02_quantization.ipynb) | int8 量化 | ✅ |
| 4-05 | [EDGE03](curriculum/04_edge_ai/EDGE03_per_layer_sensitivity.ipynb) | 逐層敏感度 | ✅ |
| 4-06 | [EDGE04](curriculum/04_edge_ai/EDGE04_graph_optimization_and_fusion.ipynb) | 圖最佳化與運算融合 | ✅ |
| 4-07 | [EDGE05](curriculum/04_edge_ai/EDGE05_static_vs_dynamic_quantization.ipynb) | 靜態與動態量化 | ✅ |
| 4-08 | [EDGE06](curriculum/04_edge_ai/EDGE06_calibration_methods.ipynb) | 校準方法 | ✅ |
| 4-09 | [EDGE07](curriculum/04_edge_ai/EDGE07_per_tensor_vs_per_channel.ipynb) | per-tensor 與 per-channel | ✅ |
| 4-10 | [EDGE08](curriculum/04_edge_ai/EDGE08_mixed_precision_sweep.ipynb) | 混合精度掃描 | ✅ |
| 4-11 | [EDGE09](curriculum/04_edge_ai/EDGE09_quantization_aware_training.ipynb) | 量化感知訓練 | ✅ |
| 4-12 | [EDGE10](curriculum/04_edge_ai/EDGE10_pruning.ipynb) | 剪枝 | ✅ |
| 4-13 | [EDGE11](curriculum/04_edge_ai/EDGE11_knowledge_distillation.ipynb) | 知識蒸餾 | ✅ |
| 4-14 | [EDGE12](curriculum/04_edge_ai/EDGE12_efficient_convolutions.ipynb) | 輕量卷積 | ✅ |

### 第 5 部署

里程碑：用 Runtime 跑起來，並證明結果沒錯。

| 順序 | 單元 | 主題 | 狀態 |
|---|---|---|---|
| 5-01 | [DEP01](curriculum/05_deployment/DEP01_deployment_flow_and_verification.ipynb) | 部署流程總覽與數值驗證 | ✅ |
| 5-02 | [DEP02](curriculum/05_deployment/DEP02_preprocessing_consistency.ipynb) | 前處理一致性 | ✅ |
| 5-03 | [DEP03](curriculum/05_deployment/DEP03_trustworthy_benchmark.ipynb) | 可信的 benchmark | ✅ |
| 5-04 | [DEP04](curriculum/05_deployment/DEP04_onnxruntime_session_options.ipynb) | ONNX Runtime 執行設定 | ✅ |
| 5-05 | [DEP05](curriculum/05_deployment/DEP05_inspect_the_graph.ipynb) | 計算圖檢查 | ✅ |
| 5-06 | [DEP06](curriculum/05_deployment/DEP06_litert_conversion.ipynb) | LiteRT 轉換 | ✅ |
| 5-07 | [DEP07](curriculum/05_deployment/DEP07_litert_full_integer.ipynb) | LiteRT 全整數量化 | ✅ |
| 5-08 | [DEP08](curriculum/05_deployment/DEP08_onnxruntime_vs_litert.ipynb) | ONNX Runtime 與 LiteRT 比較 | ✅ |
| 5-09 | DEP09 | 執行緒、batch 與吞吐 | ⬜ |
| 5-10 | DEP10 | 模型版本與回歸測試 | ⬜ |
| 5-11 | DEP11 | 不支援的運算子與 fallback | ⬜ |

### 第 6 上裝置

里程碑：理解 C++、記憶體、硬體限制。

| 順序 | 單元 | 主題 | 狀態 |
|---|---|---|---|
| 6-01 | [SYS03](curriculum/06_systems/SYS03_roofline.ipynb) | roofline 與記憶體頻寬 | ✅ |
| 6-02 | [SYS04](curriculum/06_systems/SYS04_cpp_int8_convolution.ipynb) | C++ 手寫 int8 卷積 | ✅ |
| 6-03 | [SYS05](curriculum/06_systems/SYS05_memory_ownership_and_raii.ipynb) | 記憶體所有權與 RAII | ✅ |
| 6-04 | [SYS06](curriculum/06_systems/SYS06_sanitizers.ipynb) | Sanitizer 抓記憶體錯誤 | ✅ |
| 6-05 | [SYS07](curriculum/06_systems/SYS07_onnxruntime_cpp.ipynb) | ONNX Runtime C++ API | ✅ |
| 6-06 | [SYS08](curriculum/06_systems/SYS08_linux_profiling.ipynb) | Linux 效能分析 | ✅ |
| 6-07 | [SYS09](curriculum/06_systems/SYS09_arm_and_simd.ipynb) | ARM 與 SIMD | ✅ |
| 6-08 | [SYS10](curriculum/06_systems/SYS10_npu_and_delegate.ipynb) | NPU 與 delegate | ✅ |
| 6-09 | SYS11 | Android 部署 | ⬜ |

### 第 7 畢業專題

里程碑：端到端做完一個可展示的作品。

| 順序 | 單元 | 主題 | 狀態 |
|---|---|---|---|
| 7-01 | PRJ01 | 手寫數字上邊緣 | ⬜ |
| 7-02 | PRJ02 | 振動異常分類端到端 | ⬜ |
| 7-03 | PRJ08 | Raspberry Pi benchmark | ⬜ |
| 7-04 | PRJ09 | Android 分類 App | ⬜ |
| 7-05 | PRJ10 | 模型回歸 CI | ⬜ |

## 選修書架

### A 訊號與時間序列

建議先讀完第 3 章。

| 順序 | 單元 | 主題 | 狀態 |
|---|---|---|---|
| A-01 | [DSP00](curriculum/01_dsp_basics/00_hello_signal.ipynb) | 訊號是什麼 | ✅ |
| A-02 | [DSP01](curriculum/01_dsp_basics/01_sampling_and_aliasing.ipynb) | 取樣與混疊 | ✅ |
| A-03 | [DSP02](curriculum/01_dsp_basics/02_fft_intuition.ipynb) | FFT 直覺 | ✅ |
| A-04 | [DSP03](curriculum/01_dsp_basics/03_windowing_and_leakage.ipynb) | 頻譜洩漏與窗函數 | ✅ |
| A-05 | [DSP04](curriculum/01_dsp_basics/04_filtering_basics.ipynb) | 濾波入門 | ✅ |
| A-06 | [DSP05](curriculum/01_dsp_basics/05_stft_spectrogram.ipynb) | STFT 頻譜圖 | ✅ |
| A-07 | [DSP06](curriculum/01_dsp_basics/06_wavelet_denoising.ipynb) | 小波去噪 | ✅ |
| A-08 | [DSP07](curriculum/01_dsp_basics/07_ecg_capstone.ipynb) | ECG 專題 | ✅ |
| A-09 | [DSP08](curriculum/02_dsp_advanced/08_reconstruction_and_quantization.ipynb) | 重建與量化 | ✅ |
| A-10 | [DSP09](curriculum/02_dsp_advanced/09_phase_delay_and_circular_conv.ipynb) | 相位延遲與循環卷積 | ✅ |
| A-11 | [DSP10](curriculum/02_dsp_advanced/10_z_transform_and_stability.ipynb) | Z 轉換與穩定性 | ✅ |
| A-12 | [DSP11](curriculum/02_dsp_advanced/11_psd_and_welch.ipynb) | PSD 與 Welch | ✅ |
| A-13 | [DSP12](curriculum/02_dsp_advanced/12_fir_filter_design.ipynb) | FIR 設計 | ✅ |
| A-14 | [DSP13](curriculum/02_dsp_advanced/13_adaptive_filtering_lms.ipynb) | 自適應濾波 | ✅ |
| A-15 | [DSP14](curriculum/02_dsp_advanced/14_parametric_spectral_ar.ipynb) | AR 參數化譜估計 | ✅ |
| A-16 | [DSP15](curriculum/02_dsp_advanced/15_multirate_dsp.ipynb) | 多速率處理 | ✅ |
| A-17 | SEQ01 | 時間序列切窗 | ⬜ |
| A-18 | SEQ02 | 基準模型與滑動預測 | ⬜ |
| A-19 | SEQ03 | 統計式異常偵測 | ⬜ |
| A-20 | SEQ04 | Isolation Forest | ⬜ |
| A-21 | SEQ05 | Autoencoder 異常偵測 | ⬜ |
| A-22 | SEQ06 | 1D CNN 分類 | ⬜ |
| A-23 | SEQ07 | LSTM 與 GRU | ⬜ |
| A-24 | SEQ08 | 概念漂移 | ⬜ |
| A-25 | SEQ09 | 告警門檻與誤報 | ⬜ |
| A-26 | SEQ10 | 串流推論 | ⬜ |
| A-27 | PRJ03 | ECG 分類 | ⬜ |
| A-28 | PRJ04 | 關鍵字喚醒 | ⬜ |
| A-29 | PRJ07 | 感測器異常監控 | ⬜ |

### B 電腦視覺

建議先讀完第 3 章。

| 順序 | 單元 | 主題 | 狀態 |
|---|---|---|---|
| B-01 | CV01 | 影像與色彩 | ⬜ |
| B-02 | CV02 | 傳統濾波與邊緣 | ⬜ |
| B-03 | CV03 | 資料增強 | ⬜ |
| B-04 | CV04 | 影像分類 | ⬜ |
| B-05 | CV05 | MobileNet | ⬜ |
| B-06 | CV06 | 物件偵測與 IoU | ⬜ |
| B-07 | CV07 | NMS 與 mAP | ⬜ |
| B-08 | CV08 | 語意分割 | ⬜ |
| B-09 | CV09 | 視覺模型量化 | ⬜ |
| B-10 | CV10 | Vision Transformer | ⬜ |
| B-11 | PRJ05 | 影像瑕疵偵測 | ⬜ |
| B-12 | PRJ06 | 相機即時偵測 | ⬜ |

### C 端側生成式 AI

建議先讀完第 5 章。

| 順序 | 單元 | 主題 | 狀態 |
|---|---|---|---|
| C-01 | [DL14](curriculum/03_deep_learning/DL14_attention_intuition.ipynb) | Attention 直覺 | ✅ |
| C-02 | LLM01 | Tokenization | ⬜ |
| C-03 | LLM02 | Embedding | ⬜ |
| C-04 | LLM03 | Self-attention | ⬜ |
| C-05 | LLM04 | 手寫小型 Transformer | ⬜ |
| C-06 | LLM05 | 取樣與解碼 | ⬜ |
| C-07 | LLM06 | KV cache | ⬜ |
| C-08 | LLM07 | LoRA | ⬜ |
| C-09 | LLM08 | LLM 量化 | ⬜ |
| C-10 | LLM09 | 檢索增強 RAG | ⬜ |
| C-11 | LLM10 | 端側 LLM 記憶體估算 | ⬜ |

### D 延伸機器學習

建議先讀完第 2、3 章。

| 順序 | 單元 | 主題 | 狀態 |
|---|---|---|---|
| D-01 | ML04 | 偏差與變異 | ⬜ |
| D-02 | ML06 | 決策樹與隨機森林 | ⬜ |
| D-03 | ML07 | 梯度提升 | ⬜ |
| D-04 | ML08 | K-means 與 PCA | ⬜ |
| D-05 | ML09 | 特徵工程 | ⬜ |
| D-06 | ML10 | 類別不平衡與門檻 | ⬜ |
| D-07 | [DL12](curriculum/03_deep_learning/DL12_transfer_learning.ipynb) | 遷移學習 | ✅ |
| D-08 | [DL13](curriculum/03_deep_learning/DL13_autoencoder.ipynb) | Autoencoder | ✅ |

## 編排規則

- **順序號**（如 `3-05`）表示閱讀順序；**單元 ID**（如 `DL07`）是固定身分證，不重新編號。
- 一個單元只出現在一個地方，需要引用就放連結。
- 新單元插進某一章時，只重排該章的順序號，ID 往後加。
- 每本維持 [NOTEBOOK_GUIDE](NOTEBOOK_GUIDE.md) 的「平易近人」標準。

## 搬遷步驟

每一步各自開 PR，任何時候停下來，Repo 都保持可用。

- [x] 1. 本文件定案並合併
- [ ] 2. `curriculum.yaml` 改成章節結構，`ROADMAP.md`、`README.md` 由它產生
- [ ] 3. 資料夾改為 `curriculum/ch0_start/` … `ch7_capstone/`、`elective_a_signal/` …，同步更新工具、CI、Colab 連結
- [ ] 4. 逐章修改舊筆記本：先備知識、上一篇／下一篇、章末里程碑
- [ ] 5. 補寫主線缺少的單元（先第 1 章，再第 2 章）

步驟 3 會讓舊的 Colab 與 GitHub 連結失效。
