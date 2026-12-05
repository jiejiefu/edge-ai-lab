# 學習地圖 Roadmap

> 由 `python tools/curriculum.py` 自動產生，請改 `curriculum/curriculum.yaml`，不要手改本檔。
> 擴充規則見 [CONTRIBUTING.md](CONTRIBUTING.md)。

共 11 個主題、125 個單元，已完成 66。✅ 可閱讀　⬜ 規劃中
P1 優先製作，P2 其次，P3 之後。

## 建議閱讀路徑

- **Edge AI 部署（建議主線）**：[DL01](curriculum/03_deep_learning/DL01_neuron_and_gradient_descent.ipynb) → [DL02](curriculum/03_deep_learning/DL02_backprop_xor.ipynb) → [DL03](curriculum/03_deep_learning/DL03_pytorch_training_overfitting.ipynb) → [DL15](curriculum/03_deep_learning/DL15_pytorch_vs_tensorflow_loop.ipynb) → [DL04](curriculum/03_deep_learning/DL04_cnn_as_learned_filters.ipynb) → [EDGE01](curriculum/04_edge_ai/EDGE01_onnx_export_and_latency.ipynb) → [DEP01](curriculum/05_deployment/DEP01_deployment_flow_and_verification.ipynb) → [DEP02](curriculum/05_deployment/DEP02_preprocessing_consistency.ipynb) → [DEP03](curriculum/05_deployment/DEP03_trustworthy_benchmark.ipynb) → [EDGE02](curriculum/04_edge_ai/EDGE02_quantization.ipynb) → [EDGE05](curriculum/04_edge_ai/EDGE05_static_vs_dynamic_quantization.ipynb) → [EDGE03](curriculum/04_edge_ai/EDGE03_per_layer_sensitivity.ipynb) → [EDGE08](curriculum/04_edge_ai/EDGE08_mixed_precision_sweep.ipynb) → [DEP06](curriculum/05_deployment/DEP06_litert_conversion.ipynb) → [SYS01](curriculum/06_systems/SYS01_params_and_macs.ipynb) → [SYS04](curriculum/06_systems/SYS04_cpp_int8_convolution.ipynb) → PRJ02
- **Deep Learning 入門**：[FND02](curriculum/00_foundations/FND02_numpy_arrays_and_broadcasting.ipynb) → FND06 → [DL01](curriculum/03_deep_learning/DL01_neuron_and_gradient_descent.ipynb) → [DL02](curriculum/03_deep_learning/DL02_backprop_xor.ipynb) → [DL05](curriculum/03_deep_learning/DL05_activation_functions.ipynb) → [DL06](curriculum/03_deep_learning/DL06_loss_and_softmax.ipynb) → [DL07](curriculum/03_deep_learning/DL07_optimizers.ipynb) → [DL03](curriculum/03_deep_learning/DL03_pytorch_training_overfitting.ipynb) → [DL15](curriculum/03_deep_learning/DL15_pytorch_vs_tensorflow_loop.ipynb) → [DL04](curriculum/03_deep_learning/DL04_cnn_as_learned_filters.ipynb) → [DL10](curriculum/03_deep_learning/DL10_normalization_layers.ipynb) → [DL11](curriculum/03_deep_learning/DL11_residual_connections.ipynb) → [DL12](curriculum/03_deep_learning/DL12_transfer_learning.ipynb)
- **從訊號到 AI**：[DSP00](curriculum/01_dsp_basics/00_hello_signal.ipynb) → [DSP01](curriculum/01_dsp_basics/01_sampling_and_aliasing.ipynb) → [DSP02](curriculum/01_dsp_basics/02_fft_intuition.ipynb) → [DSP04](curriculum/01_dsp_basics/04_filtering_basics.ipynb) → [DSP05](curriculum/01_dsp_basics/05_stft_spectrogram.ipynb) → [DL01](curriculum/03_deep_learning/DL01_neuron_and_gradient_descent.ipynb) → [DL04](curriculum/03_deep_learning/DL04_cnn_as_learned_filters.ipynb) → SEQ06 → PRJ04

## FND｜基礎工具：Python、NumPy、數學（P2，5/10）

| 狀態 | ID | 主題 |
|---|---|---|
| ✅ | [FND01](curriculum/00_foundations/FND01_colab_and_notebooks.ipynb) | Colab 與 Notebook 上手 |
| ✅ | [FND02](curriculum/00_foundations/FND02_numpy_arrays_and_broadcasting.ipynb) | NumPy 陣列與廣播 |
| ✅ | [FND03](curriculum/00_foundations/FND03_vectorization_and_speed.ipynb) | 向量化與效能 |
| ✅ | [FND04](curriculum/00_foundations/FND04_matplotlib_basics.ipynb) | Matplotlib 看懂資料 |
| ✅ | [FND05](curriculum/00_foundations/FND05_vectors_matrices_dot_product.ipynb) | 向量、矩陣與內積 |
| ⬜ | FND06 | 微分與梯度 |
| ⬜ | FND07 | 機率與常見分布 |
| ⬜ | FND08 | 最大似然與損失 |
| ⬜ | FND09 | 浮點數與數值誤差 |
| ⬜ | FND10 | 可重現實驗與亂數種子 |

## DSP｜訊號處理直覺（P3，16/16）

| 狀態 | ID | 主題 |
|---|---|---|
| ✅ | [DSP00](curriculum/01_dsp_basics/00_hello_signal.ipynb) | 訊號是什麼 |
| ✅ | [DSP01](curriculum/01_dsp_basics/01_sampling_and_aliasing.ipynb) | 取樣與混疊 |
| ✅ | [DSP02](curriculum/01_dsp_basics/02_fft_intuition.ipynb) | FFT 直覺 |
| ✅ | [DSP03](curriculum/01_dsp_basics/03_windowing_and_leakage.ipynb) | 頻譜洩漏與窗函數 |
| ✅ | [DSP04](curriculum/01_dsp_basics/04_filtering_basics.ipynb) | 濾波入門 |
| ✅ | [DSP05](curriculum/01_dsp_basics/05_stft_spectrogram.ipynb) | STFT 頻譜圖 |
| ✅ | [DSP06](curriculum/01_dsp_basics/06_wavelet_denoising.ipynb) | 小波去噪 |
| ✅ | [DSP07](curriculum/01_dsp_basics/07_ecg_capstone.ipynb) | ECG 專題 |
| ✅ | [DSP08](curriculum/02_dsp_advanced/08_reconstruction_and_quantization.ipynb) | 重建與量化 |
| ✅ | [DSP09](curriculum/02_dsp_advanced/09_phase_delay_and_circular_conv.ipynb) | 相位延遲與循環卷積 |
| ✅ | [DSP10](curriculum/02_dsp_advanced/10_z_transform_and_stability.ipynb) | Z 轉換與穩定性 |
| ✅ | [DSP11](curriculum/02_dsp_advanced/11_psd_and_welch.ipynb) | PSD 與 Welch |
| ✅ | [DSP12](curriculum/02_dsp_advanced/12_fir_filter_design.ipynb) | FIR 設計 |
| ✅ | [DSP13](curriculum/02_dsp_advanced/13_adaptive_filtering_lms.ipynb) | 自適應濾波 |
| ✅ | [DSP14](curriculum/02_dsp_advanced/14_parametric_spectral_ar.ipynb) | AR 參數化譜估計 |
| ✅ | [DSP15](curriculum/02_dsp_advanced/15_multirate_dsp.ipynb) | 多速率處理 |

## ML｜機器學習基礎（P2，0/10）

| 狀態 | ID | 主題 |
|---|---|---|
| ⬜ | ML01 | 線性迴歸 |
| ⬜ | ML02 | 邏輯迴歸 |
| ⬜ | ML03 | 資料切分與洩漏 |
| ⬜ | ML04 | 偏差與變異 |
| ⬜ | ML05 | 評估指標與 PR/ROC |
| ⬜ | ML06 | 決策樹與隨機森林 |
| ⬜ | ML07 | 梯度提升 |
| ⬜ | ML08 | K-means 與 PCA |
| ⬜ | ML09 | 特徵工程 |
| ⬜ | ML10 | 類別不平衡與門檻 |

## DL｜Deep Learning（P1，15/15）

| 狀態 | ID | 主題 |
|---|---|---|
| ✅ | [DL01](curriculum/03_deep_learning/DL01_neuron_and_gradient_descent.ipynb) | 神經元與梯度下降 |
| ✅ | [DL02](curriculum/03_deep_learning/DL02_backprop_xor.ipynb) | 反向傳播解 XOR |
| ✅ | [DL03](curriculum/03_deep_learning/DL03_pytorch_training_overfitting.ipynb) | 訓練迴圈與過擬合 |
| ✅ | [DL15](curriculum/03_deep_learning/DL15_pytorch_vs_tensorflow_loop.ipynb) | PyTorch 與 TensorFlow 對照 |
| ✅ | [DL04](curriculum/03_deep_learning/DL04_cnn_as_learned_filters.ipynb) | CNN 與可學習濾波器 |
| ✅ | [DL05](curriculum/03_deep_learning/DL05_activation_functions.ipynb) | 激活函數 |
| ✅ | [DL06](curriculum/03_deep_learning/DL06_loss_and_softmax.ipynb) | 損失函數與 softmax |
| ✅ | [DL07](curriculum/03_deep_learning/DL07_optimizers.ipynb) | 優化器 |
| ✅ | [DL08](curriculum/03_deep_learning/DL08_learning_rate_schedules.ipynb) | 學習率排程 |
| ✅ | [DL09](curriculum/03_deep_learning/DL09_weight_initialization.ipynb) | 權重初始化 |
| ✅ | [DL10](curriculum/03_deep_learning/DL10_normalization_layers.ipynb) | 正規化層 |
| ✅ | [DL11](curriculum/03_deep_learning/DL11_residual_connections.ipynb) | 殘差連接 |
| ✅ | [DL12](curriculum/03_deep_learning/DL12_transfer_learning.ipynb) | 遷移學習 |
| ✅ | [DL13](curriculum/03_deep_learning/DL13_autoencoder.ipynb) | Autoencoder |
| ✅ | [DL14](curriculum/03_deep_learning/DL14_attention_intuition.ipynb) | Attention 直覺 |

## EDGE｜模型最佳化：量化與壓縮（P1，12/12）

| 狀態 | ID | 主題 |
|---|---|---|
| ✅ | [EDGE01](curriculum/04_edge_ai/EDGE01_onnx_export_and_latency.ipynb) | ONNX 匯出與延遲 |
| ✅ | [EDGE02](curriculum/04_edge_ai/EDGE02_quantization.ipynb) | int8 量化 |
| ✅ | [EDGE03](curriculum/04_edge_ai/EDGE03_per_layer_sensitivity.ipynb) | 逐層敏感度 |
| ✅ | [EDGE04](curriculum/04_edge_ai/EDGE04_graph_optimization_and_fusion.ipynb) | 圖最佳化與運算融合 |
| ✅ | [EDGE05](curriculum/04_edge_ai/EDGE05_static_vs_dynamic_quantization.ipynb) | 靜態與動態量化 |
| ✅ | [EDGE06](curriculum/04_edge_ai/EDGE06_calibration_methods.ipynb) | 校準方法 |
| ✅ | [EDGE07](curriculum/04_edge_ai/EDGE07_per_tensor_vs_per_channel.ipynb) | per-tensor 與 per-channel |
| ✅ | [EDGE08](curriculum/04_edge_ai/EDGE08_mixed_precision_sweep.ipynb) | 混合精度掃描 |
| ✅ | [EDGE09](curriculum/04_edge_ai/EDGE09_quantization_aware_training.ipynb) | 量化感知訓練 |
| ✅ | [EDGE10](curriculum/04_edge_ai/EDGE10_pruning.ipynb) | 剪枝 |
| ✅ | [EDGE11](curriculum/04_edge_ai/EDGE11_knowledge_distillation.ipynb) | 知識蒸餾 |
| ✅ | [EDGE12](curriculum/04_edge_ai/EDGE12_efficient_convolutions.ipynb) | 輕量卷積 |

## DEP｜推論 Runtime 與部署（P1，8/11）

| 狀態 | ID | 主題 |
|---|---|---|
| ✅ | [DEP01](curriculum/05_deployment/DEP01_deployment_flow_and_verification.ipynb) | 部署流程總覽與數值驗證 |
| ✅ | [DEP02](curriculum/05_deployment/DEP02_preprocessing_consistency.ipynb) | 前處理一致性 |
| ✅ | [DEP03](curriculum/05_deployment/DEP03_trustworthy_benchmark.ipynb) | 可信的 benchmark |
| ✅ | [DEP04](curriculum/05_deployment/DEP04_onnxruntime_session_options.ipynb) | ONNX Runtime 執行設定 |
| ✅ | [DEP05](curriculum/05_deployment/DEP05_inspect_the_graph.ipynb) | 計算圖檢查 |
| ✅ | [DEP06](curriculum/05_deployment/DEP06_litert_conversion.ipynb) | LiteRT 轉換 |
| ✅ | [DEP07](curriculum/05_deployment/DEP07_litert_full_integer.ipynb) | LiteRT 全整數量化 |
| ✅ | [DEP08](curriculum/05_deployment/DEP08_onnxruntime_vs_litert.ipynb) | ONNX Runtime 與 LiteRT 比較 |
| ⬜ | DEP09 | 執行緒、batch 與吞吐 |
| ⬜ | DEP10 | 模型版本與回歸測試 |
| ⬜ | DEP11 | 不支援的運算子與 fallback |

## SYS｜系統：C++、記憶體、硬體（P2，10/11）

| 狀態 | ID | 主題 |
|---|---|---|
| ✅ | [SYS01](curriculum/06_systems/SYS01_params_and_macs.ipynb) | 參數量與 MACs |
| ✅ | [SYS02](curriculum/06_systems/SYS02_memory_peak.ipynb) | 記憶體峰值與 activation |
| ✅ | [SYS03](curriculum/06_systems/SYS03_roofline.ipynb) | roofline 與記憶體頻寬 |
| ✅ | [SYS04](curriculum/06_systems/SYS04_cpp_int8_convolution.ipynb) | C++ 手寫 int8 卷積 |
| ✅ | [SYS05](curriculum/06_systems/SYS05_memory_ownership_and_raii.ipynb) | 記憶體所有權與 RAII |
| ✅ | [SYS06](curriculum/06_systems/SYS06_sanitizers.ipynb) | Sanitizer 抓記憶體錯誤 |
| ✅ | [SYS07](curriculum/06_systems/SYS07_onnxruntime_cpp.ipynb) | ONNX Runtime C++ API |
| ✅ | [SYS08](curriculum/06_systems/SYS08_linux_profiling.ipynb) | Linux 效能分析 |
| ✅ | [SYS09](curriculum/06_systems/SYS09_arm_and_simd.ipynb) | ARM 與 SIMD |
| ✅ | [SYS10](curriculum/06_systems/SYS10_npu_and_delegate.ipynb) | NPU 與 delegate |
| ⬜ | SYS11 | Android 部署 |

## CV｜電腦視覺（P2，0/10）

| 狀態 | ID | 主題 |
|---|---|---|
| ⬜ | CV01 | 影像與色彩 |
| ⬜ | CV02 | 傳統濾波與邊緣 |
| ⬜ | CV03 | 資料增強 |
| ⬜ | CV04 | 影像分類 |
| ⬜ | CV05 | MobileNet |
| ⬜ | CV06 | 物件偵測與 IoU |
| ⬜ | CV07 | NMS 與 mAP |
| ⬜ | CV08 | 語意分割 |
| ⬜ | CV09 | 視覺模型量化 |
| ⬜ | CV10 | Vision Transformer |

## SEQ｜時間序列與異常偵測（P3，0/10）

| 狀態 | ID | 主題 |
|---|---|---|
| ⬜ | SEQ01 | 時間序列切窗 |
| ⬜ | SEQ02 | 基準模型與滑動預測 |
| ⬜ | SEQ03 | 統計式異常偵測 |
| ⬜ | SEQ04 | Isolation Forest |
| ⬜ | SEQ05 | Autoencoder 異常偵測 |
| ⬜ | SEQ06 | 1D CNN 分類 |
| ⬜ | SEQ07 | LSTM 與 GRU |
| ⬜ | SEQ08 | 概念漂移 |
| ⬜ | SEQ09 | 告警門檻與誤報 |
| ⬜ | SEQ10 | 串流推論 |

## LLM｜LLM 與端側生成（P3，0/10）

| 狀態 | ID | 主題 |
|---|---|---|
| ⬜ | LLM01 | Tokenization |
| ⬜ | LLM02 | Embedding |
| ⬜ | LLM03 | Self-attention |
| ⬜ | LLM04 | 手寫小型 Transformer |
| ⬜ | LLM05 | 取樣與解碼 |
| ⬜ | LLM06 | KV cache |
| ⬜ | LLM07 | LoRA |
| ⬜ | LLM08 | LLM 量化 |
| ⬜ | LLM09 | 檢索增強 RAG |
| ⬜ | LLM10 | 端側 LLM 記憶體估算 |

## PRJ｜實戰專題（P2，0/10）

| 狀態 | ID | 主題 |
|---|---|---|
| ⬜ | PRJ01 | 手寫數字上邊緣 |
| ⬜ | PRJ02 | 振動異常分類端到端 |
| ⬜ | PRJ03 | ECG 分類 |
| ⬜ | PRJ04 | 關鍵字喚醒 |
| ⬜ | PRJ05 | 影像瑕疵偵測 |
| ⬜ | PRJ06 | 相機即時偵測 |
| ⬜ | PRJ07 | 感測器異常監控 |
| ⬜ | PRJ08 | Raspberry Pi benchmark |
| ⬜ | PRJ09 | Android 分類 App |
| ⬜ | PRJ10 | 模型回歸 CI |
