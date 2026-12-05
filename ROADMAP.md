# 學習地圖 Roadmap

> 由 `python tools/curriculum.py` 自動產生，請改 `curriculum/curriculum.yaml`，不要手改本檔。
> 架構說明見 [ARCHITECTURE.md](ARCHITECTURE.md)。

共 128 個單元，已完成 126。✅ 可閱讀　⬜ 規劃中

## 第 0 章 起步（4/4）

能打開筆記、算陣列、畫圖

| 狀態 | ID | 主題 |
|---|---|---|
| ✅ | [FND01](curriculum/00_foundations/FND01_colab_and_notebooks.ipynb) | Colab 與 Notebook 上手 |
| ✅ | [FND02](curriculum/00_foundations/FND02_numpy_arrays_and_broadcasting.ipynb) | NumPy 陣列與廣播 |
| ✅ | [FND03](curriculum/00_foundations/FND03_vectorization_and_speed.ipynb) | 向量化與效能 |
| ✅ | [FND04](curriculum/00_foundations/FND04_matplotlib_basics.ipynb) | Matplotlib 看懂資料 |

## 第 1 章 數學工具箱（8/8）

看懂後面會用到的公式

| 狀態 | ID | 主題 |
|---|---|---|
| ✅ | [FND05](curriculum/00_foundations/FND05_vectors_matrices_dot_product.ipynb) | 向量、矩陣與內積 |
| ✅ | [FND06](curriculum/00_foundations/FND06_trigonometry_and_waves.ipynb) | 三角函數與波 |
| ✅ | [FND07](curriculum/00_foundations/FND07_derivatives_and_gradients.ipynb) | 微分與梯度 |
| ✅ | [FND08](curriculum/00_foundations/FND08_integrals_and_area.ipynb) | 積分：累積與面積 |
| ✅ | [FND09](curriculum/00_foundations/FND09_probability_and_distributions.ipynb) | 機率與常見分布 |
| ✅ | [FND10](curriculum/00_foundations/FND10_maximum_likelihood_and_loss.ipynb) | 最大似然與損失 |
| ✅ | [FND11](curriculum/00_foundations/FND11_fourier_intuition.ipynb) | 傅立葉轉換的數學直覺 |
| ✅ | [FND12](curriculum/00_foundations/FND12_floating_point.ipynb) | 浮點數與數值誤差 |

## 第 2 章 機器學習基本功（5/5）

會切資料、訓練、評估，不被分數騙

| 狀態 | ID | 主題 |
|---|---|---|
| ✅ | [ML01](curriculum/02_ml/ML01_linear_regression.ipynb) | 線性迴歸 |
| ✅ | [ML02](curriculum/02_ml/ML02_logistic_regression.ipynb) | 邏輯迴歸 |
| ✅ | [ML03](curriculum/02_ml/ML03_data_splitting_and_leakage.ipynb) | 資料切分與洩漏 |
| ✅ | [ML04](curriculum/02_ml/ML04_metrics_pr_roc.ipynb) | 評估指標與 PR/ROC |
| ✅ | [ML05](curriculum/02_ml/ML05_reproducibility_and_seeds.ipynb) | 可重現實驗與亂數種子 |

## 第 3 章 神經網路（12/12）

自己訓練一個分類模型

| 狀態 | ID | 主題 |
|---|---|---|
| ✅ | [DL01](curriculum/03_deep_learning/DL01_neuron_and_gradient_descent.ipynb) | 神經元與梯度下降 |
| ✅ | [DL02](curriculum/03_deep_learning/DL02_backprop_xor.ipynb) | 反向傳播解 XOR |
| ✅ | [DL03](curriculum/03_deep_learning/DL03_activation_functions.ipynb) | 激活函數 |
| ✅ | [DL04](curriculum/03_deep_learning/DL04_loss_and_softmax.ipynb) | 損失函數與 softmax |
| ✅ | [DL05](curriculum/03_deep_learning/DL05_optimizers.ipynb) | 優化器 |
| ✅ | [DL06](curriculum/03_deep_learning/DL06_learning_rate_schedules.ipynb) | 學習率排程 |
| ✅ | [DL07](curriculum/03_deep_learning/DL07_weight_initialization.ipynb) | 權重初始化 |
| ✅ | [DL08](curriculum/03_deep_learning/DL08_pytorch_training_overfitting.ipynb) | 訓練迴圈與過擬合 |
| ✅ | [DL09](curriculum/03_deep_learning/DL09_pytorch_vs_tensorflow_loop.ipynb) | PyTorch 與 TensorFlow 對照 |
| ✅ | [DL10](curriculum/03_deep_learning/DL10_cnn_as_learned_filters.ipynb) | CNN 與可學習濾波器 |
| ✅ | [DL11](curriculum/03_deep_learning/DL11_normalization_layers.ipynb) | 正規化層 |
| ✅ | [DL12](curriculum/03_deep_learning/DL12_residual_connections.ipynb) | 殘差連接 |

## 第 4 章 讓模型變小變快（14/14）

量出成本，把模型匯出並壓縮

| 狀態 | ID | 主題 |
|---|---|---|
| ✅ | [EDGE01](curriculum/04_edge_ai/EDGE01_params_and_macs.ipynb) | 參數量與 MACs |
| ✅ | [EDGE02](curriculum/04_edge_ai/EDGE02_memory_peak.ipynb) | 記憶體峰值與 activation |
| ✅ | [EDGE03](curriculum/04_edge_ai/EDGE03_onnx_export_and_latency.ipynb) | ONNX 匯出與延遲 |
| ✅ | [EDGE04](curriculum/04_edge_ai/EDGE04_quantization.ipynb) | int8 量化 |
| ✅ | [EDGE05](curriculum/04_edge_ai/EDGE05_per_layer_sensitivity.ipynb) | 逐層敏感度 |
| ✅ | [EDGE06](curriculum/04_edge_ai/EDGE06_graph_optimization_and_fusion.ipynb) | 圖最佳化與運算融合 |
| ✅ | [EDGE07](curriculum/04_edge_ai/EDGE07_static_vs_dynamic_quantization.ipynb) | 靜態與動態量化 |
| ✅ | [EDGE08](curriculum/04_edge_ai/EDGE08_calibration_methods.ipynb) | 校準方法 |
| ✅ | [EDGE09](curriculum/04_edge_ai/EDGE09_per_tensor_vs_per_channel.ipynb) | per-tensor 與 per-channel |
| ✅ | [EDGE10](curriculum/04_edge_ai/EDGE10_mixed_precision_sweep.ipynb) | 混合精度掃描 |
| ✅ | [EDGE11](curriculum/04_edge_ai/EDGE11_quantization_aware_training.ipynb) | 量化感知訓練 |
| ✅ | [EDGE12](curriculum/04_edge_ai/EDGE12_pruning.ipynb) | 剪枝 |
| ✅ | [EDGE13](curriculum/04_edge_ai/EDGE13_knowledge_distillation.ipynb) | 知識蒸餾 |
| ✅ | [EDGE14](curriculum/04_edge_ai/EDGE14_efficient_convolutions.ipynb) | 輕量卷積 |

## 第 5 章 部署（11/11）

用 Runtime 跑起來，並證明結果沒錯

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
| ✅ | [DEP09](curriculum/05_deployment/DEP09_threads_batch_throughput.ipynb) | 執行緒、batch 與吞吐 |
| ✅ | [DEP10](curriculum/05_deployment/DEP10_model_versioning_and_regression.ipynb) | 模型版本與回歸測試 |
| ✅ | [DEP11](curriculum/05_deployment/DEP11_unsupported_operators.ipynb) | 不支援的運算子與 fallback |

## 第 6 章 上裝置（8/9）

理解 C++、記憶體、硬體限制

| 狀態 | ID | 主題 |
|---|---|---|
| ✅ | [SYS01](curriculum/06_systems/SYS01_roofline.ipynb) | roofline 與記憶體頻寬 |
| ✅ | [SYS02](curriculum/06_systems/SYS02_cpp_int8_convolution.ipynb) | C++ 手寫 int8 卷積 |
| ✅ | [SYS03](curriculum/06_systems/SYS03_memory_ownership_and_raii.ipynb) | 記憶體所有權與 RAII |
| ✅ | [SYS04](curriculum/06_systems/SYS04_sanitizers.ipynb) | Sanitizer 抓記憶體錯誤 |
| ✅ | [SYS05](curriculum/06_systems/SYS05_onnxruntime_cpp.ipynb) | ONNX Runtime C++ API |
| ✅ | [SYS06](curriculum/06_systems/SYS06_linux_profiling.ipynb) | Linux 效能分析 |
| ✅ | [SYS07](curriculum/06_systems/SYS07_arm_and_simd.ipynb) | ARM 與 SIMD |
| ✅ | [SYS08](curriculum/06_systems/SYS08_npu_and_delegate.ipynb) | NPU 與 delegate |
| ⬜ | SYS09 | Android 部署 |

## 第 7 章 畢業專題（4/5）

端到端做完一個可展示的作品

| 狀態 | ID | 主題 |
|---|---|---|
| ✅ | [PRJ01](curriculum/07_projects/PRJ01_digits_to_edge.ipynb) | 手寫數字上邊緣 |
| ✅ | [PRJ02](curriculum/07_projects/PRJ02_vibration_end_to_end.ipynb) | 振動異常分類端到端 |
| ✅ | [PRJ03](curriculum/07_projects/PRJ03_raspberry_pi_benchmark.ipynb) | Raspberry Pi benchmark |
| ⬜ | PRJ04 | Android 分類 App |
| ✅ | [PRJ05](curriculum/07_projects/PRJ05_model_regression_ci.ipynb) | 模型回歸 CI |

## 選修 A：訊號處理（16/16）

建議先讀完第 3 章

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

## 選修 A：時間序列（13/13）

建議先讀完第 3 章

| 狀態 | ID | 主題 |
|---|---|---|
| ✅ | [SEQ01](curriculum/08_timeseries/SEQ01_windowing.ipynb) | 時間序列切窗 |
| ✅ | [SEQ02](curriculum/08_timeseries/SEQ02_baselines.ipynb) | 基準模型與滑動預測 |
| ✅ | [SEQ03](curriculum/08_timeseries/SEQ03_statistical_anomaly.ipynb) | 統計式異常偵測 |
| ✅ | [SEQ04](curriculum/08_timeseries/SEQ04_isolation_forest.ipynb) | Isolation Forest |
| ✅ | [SEQ05](curriculum/08_timeseries/SEQ05_autoencoder_anomaly.ipynb) | Autoencoder 異常偵測 |
| ✅ | [SEQ06](curriculum/08_timeseries/SEQ06_cnn1d.ipynb) | 1D CNN 分類 |
| ✅ | [SEQ07](curriculum/08_timeseries/SEQ07_lstm_gru.ipynb) | LSTM 與 GRU |
| ✅ | [SEQ08](curriculum/08_timeseries/SEQ08_concept_drift.ipynb) | 概念漂移 |
| ✅ | [SEQ09](curriculum/08_timeseries/SEQ09_alert_threshold.ipynb) | 告警門檻與誤報 |
| ✅ | [SEQ10](curriculum/08_timeseries/SEQ10_streaming_inference.ipynb) | 串流推論 |
| ✅ | [SEQ11](curriculum/08_timeseries/SEQ11_ecg_classification.ipynb) | ECG 分類 |
| ✅ | [SEQ12](curriculum/08_timeseries/SEQ12_keyword_spotting.ipynb) | 關鍵字喚醒 |
| ✅ | [SEQ13](curriculum/08_timeseries/SEQ13_sensor_monitoring.ipynb) | 感測器異常監控 |

## 選修 B：電腦視覺（12/12）

建議先讀完第 3 章

| 狀態 | ID | 主題 |
|---|---|---|
| ✅ | [CV01](curriculum/09_vision/CV01_images_and_color.ipynb) | 影像與色彩 |
| ✅ | [CV02](curriculum/09_vision/CV02_filters_and_edges.ipynb) | 傳統濾波與邊緣 |
| ✅ | [CV03](curriculum/09_vision/CV03_data_augmentation.ipynb) | 資料增強 |
| ✅ | [CV04](curriculum/09_vision/CV04_image_classification.ipynb) | 影像分類 |
| ✅ | [CV05](curriculum/09_vision/CV05_mobilenet.ipynb) | MobileNet |
| ✅ | [CV06](curriculum/09_vision/CV06_detection_and_iou.ipynb) | 物件偵測與 IoU |
| ✅ | [CV07](curriculum/09_vision/CV07_nms_and_map.ipynb) | NMS 與 mAP |
| ✅ | [CV08](curriculum/09_vision/CV08_semantic_segmentation.ipynb) | 語意分割 |
| ✅ | [CV09](curriculum/09_vision/CV09_quantizing_vision_models.ipynb) | 視覺模型量化 |
| ✅ | [CV10](curriculum/09_vision/CV10_vision_transformer.ipynb) | Vision Transformer |
| ✅ | [CV11](curriculum/09_vision/CV11_defect_detection.ipynb) | 影像瑕疵偵測 |
| ✅ | [CV12](curriculum/09_vision/CV12_realtime_camera.ipynb) | 相機即時偵測 |

## 選修 C：端側生成式 AI（11/11）

建議先讀完第 5 章

| 狀態 | ID | 主題 |
|---|---|---|
| ✅ | [LLM01](curriculum/10_llm/LLM01_attention_intuition.ipynb) | Attention 直覺 |
| ✅ | [LLM02](curriculum/10_llm/LLM02_tokenization.ipynb) | Tokenization |
| ✅ | [LLM03](curriculum/10_llm/LLM03_embedding.ipynb) | Embedding |
| ✅ | [LLM04](curriculum/10_llm/LLM04_self_attention.ipynb) | Self-attention |
| ✅ | [LLM05](curriculum/10_llm/LLM05_tiny_transformer.ipynb) | 手寫小型 Transformer |
| ✅ | [LLM06](curriculum/10_llm/LLM06_sampling_and_decoding.ipynb) | 取樣與解碼 |
| ✅ | [LLM07](curriculum/10_llm/LLM07_kv_cache.ipynb) | KV cache |
| ✅ | [LLM08](curriculum/10_llm/LLM08_lora.ipynb) | LoRA |
| ✅ | [LLM09](curriculum/10_llm/LLM09_llm_quantization.ipynb) | LLM 量化 |
| ✅ | [LLM10](curriculum/10_llm/LLM10_rag.ipynb) | 檢索增強 RAG |
| ✅ | [LLM11](curriculum/10_llm/LLM11_memory_budget.ipynb) | 端側 LLM 記憶體估算 |

## 選修 D：延伸機器學習（8/8）

建議先讀完第 2、3 章

| 狀態 | ID | 主題 |
|---|---|---|
| ✅ | [ADV01](curriculum/11_advanced/ADV01_bias_variance.ipynb) | 偏差與變異 |
| ✅ | [ADV02](curriculum/11_advanced/ADV02_trees_and_forests.ipynb) | 決策樹與隨機森林 |
| ✅ | [ADV03](curriculum/11_advanced/ADV03_gradient_boosting.ipynb) | 梯度提升 |
| ✅ | [ADV04](curriculum/11_advanced/ADV04_kmeans_and_pca.ipynb) | K-means 與 PCA |
| ✅ | [ADV05](curriculum/11_advanced/ADV05_feature_engineering.ipynb) | 特徵工程 |
| ✅ | [ADV06](curriculum/11_advanced/ADV06_imbalance_and_threshold.ipynb) | 類別不平衡與門檻 |
| ✅ | [ADV07](curriculum/11_advanced/ADV07_transfer_learning.ipynb) | 遷移學習 |
| ✅ | [ADV08](curriculum/11_advanced/ADV08_autoencoder.ipynb) | Autoencoder |
