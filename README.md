# Edge AI Lab｜從零開始走到邊緣 AI 部署

繁體中文的動手教材。從 Python、數學與訊號處理出發，經過機器學習與神經網路，走到模型壓縮、部署與裝置端實作。每一本 Jupyter Notebook 都保留執行結果，不安裝也能閱讀。

Hands-on notebooks (Traditional Chinese) from Python and DSP basics to deep learning, model optimization and Edge AI deployment.

## 🌐 [開啟線上閱讀網站 →](https://jiejiefu.github.io/edge-ai-lab/)

全部章節、程式與輸出圖表，附搜尋、深色模式與 Colab 按鈕。

| 想做什麼 | 從這裡開始 |
|---|---|
| 照順序學 | [FND01｜Colab 與 Notebook 上手](curriculum/00_foundations/FND01_colab_and_notebooks.ipynb) |
| 看全部單元與進度 | [學習地圖 ROADMAP](ROADMAP.md) |
| 查不懂的詞 | [名詞表 GLOSSARY](GLOSSARY.md) |
| 動手玩參數（免安裝） | [互動實驗室](https://jiejiefu.github.io/edge-ai-lab/interactive/index.html) |

## 課程地圖

主線（第 0～7 章）照順序讀，選修依興趣挑。各章的單元清單與完成狀態以 [ROADMAP](ROADMAP.md) 為準。

| 章 | 單元代號 | 讀完能做到／建議 |
|---|---|---|
| 第 0 章 起步 | FND | 能打開筆記、算陣列、畫圖 |
| 第 1 章 數學工具箱 | FND | 看懂後面會用到的公式 |
| 第 2 章 機器學習基本功 | ML | 會切資料、訓練、評估，不被分數騙 |
| 第 3 章 神經網路 | DL | 自己訓練一個分類模型 |
| 第 4 章 讓模型變小變快 | EDGE | 量出成本，把模型匯出並壓縮 |
| 第 5 章 部署 | DEP | 用 Runtime 跑起來，並證明結果沒錯 |
| 第 6 章 上裝置 | SYS | 理解 C++、記憶體、硬體限制 |
| 第 7 章 畢業專題 | PRJ | 端到端做完一個可展示的作品 |
| 選修 A：訊號處理、時間序列 | DSP、SEQ | 建議先讀完第 3 章 |
| 選修 B：電腦視覺 | CV | 建議先讀完第 3 章 |
| 選修 C：端側生成式 AI | LLM | 建議先讀完第 5 章 |
| 選修 D：延伸機器學習 | ADV | 建議先讀完第 2、3 章 |

章節設計理由與新舊編號對照見 [ARCHITECTURE](ARCHITECTURE.md)。

## 第 7 章 畢業專題

| Notebook | 主題 |
|---|---|
| [PRJ01_digits_to_edge](curriculum/07_projects/PRJ01_digits_to_edge.ipynb) | 手寫數字上邊緣 |
| [PRJ02_vibration_end_to_end](curriculum/07_projects/PRJ02_vibration_end_to_end.ipynb) | 振動異常分類端到端 |
| [PRJ03_raspberry_pi_benchmark](curriculum/07_projects/PRJ03_raspberry_pi_benchmark.ipynb) | Raspberry Pi benchmark |
| [PRJ05_model_regression_ci](curriculum/07_projects/PRJ05_model_regression_ci.ipynb) | 模型回歸 CI |

## 選修 A：時間序列

| Notebook | 主題 |
|---|---|
| [SEQ01_windowing](curriculum/08_timeseries/SEQ01_windowing.ipynb) | 時間序列切窗 |
| [SEQ02_baselines](curriculum/08_timeseries/SEQ02_baselines.ipynb) | 基準模型與滑動預測 |
| [SEQ03_statistical_anomaly](curriculum/08_timeseries/SEQ03_statistical_anomaly.ipynb) | 統計式異常偵測 |
| [SEQ04_isolation_forest](curriculum/08_timeseries/SEQ04_isolation_forest.ipynb) | Isolation Forest |
| [SEQ05_autoencoder_anomaly](curriculum/08_timeseries/SEQ05_autoencoder_anomaly.ipynb) | Autoencoder 異常偵測 |
| [SEQ06_cnn1d](curriculum/08_timeseries/SEQ06_cnn1d.ipynb) | 1D CNN 分類 |
| [SEQ07_lstm_gru](curriculum/08_timeseries/SEQ07_lstm_gru.ipynb) | LSTM 與 GRU |
| [SEQ08_concept_drift](curriculum/08_timeseries/SEQ08_concept_drift.ipynb) | 概念漂移 |
| [SEQ09_alert_threshold](curriculum/08_timeseries/SEQ09_alert_threshold.ipynb) | 告警門檻與誤報 |
| [SEQ10_streaming_inference](curriculum/08_timeseries/SEQ10_streaming_inference.ipynb) | 串流推論 |
| [SEQ11_ecg_classification](curriculum/08_timeseries/SEQ11_ecg_classification.ipynb) | ECG 分類 |
| [SEQ12_keyword_spotting](curriculum/08_timeseries/SEQ12_keyword_spotting.ipynb) | 關鍵字喚醒 |
| [SEQ13_sensor_monitoring](curriculum/08_timeseries/SEQ13_sensor_monitoring.ipynb) | 感測器異常監控 |

## 選修 B：電腦視覺

| Notebook | 主題 |
|---|---|
| [CV01_images_and_color](curriculum/09_vision/CV01_images_and_color.ipynb) | 影像與色彩 |
| [CV02_filters_and_edges](curriculum/09_vision/CV02_filters_and_edges.ipynb) | 傳統濾波與邊緣 |
| [CV03_data_augmentation](curriculum/09_vision/CV03_data_augmentation.ipynb) | 資料增強 |
| [CV04_image_classification](curriculum/09_vision/CV04_image_classification.ipynb) | 影像分類 |
| [CV05_mobilenet](curriculum/09_vision/CV05_mobilenet.ipynb) | MobileNet |
| [CV06_detection_and_iou](curriculum/09_vision/CV06_detection_and_iou.ipynb) | 物件偵測與 IoU |
| [CV07_nms_and_map](curriculum/09_vision/CV07_nms_and_map.ipynb) | NMS 與 mAP |
| [CV08_semantic_segmentation](curriculum/09_vision/CV08_semantic_segmentation.ipynb) | 語意分割 |
| [CV09_quantizing_vision_models](curriculum/09_vision/CV09_quantizing_vision_models.ipynb) | 視覺模型量化 |
| [CV10_vision_transformer](curriculum/09_vision/CV10_vision_transformer.ipynb) | Vision Transformer |
| [CV11_defect_detection](curriculum/09_vision/CV11_defect_detection.ipynb) | 影像瑕疵偵測 |
| [CV12_realtime_camera](curriculum/09_vision/CV12_realtime_camera.ipynb) | 相機即時偵測 |

## 選修 C：端側生成式 AI

| Notebook | 主題 |
|---|---|
| [LLM01_attention_intuition](curriculum/10_llm/LLM01_attention_intuition.ipynb) | Attention 直覺 |
| [LLM02_tokenization](curriculum/10_llm/LLM02_tokenization.ipynb) | Tokenization |
| [LLM03_embedding](curriculum/10_llm/LLM03_embedding.ipynb) | Embedding |
| [LLM04_self_attention](curriculum/10_llm/LLM04_self_attention.ipynb) | Self-attention |
| [LLM05_tiny_transformer](curriculum/10_llm/LLM05_tiny_transformer.ipynb) | 手寫小型 Transformer |
| [LLM06_sampling_and_decoding](curriculum/10_llm/LLM06_sampling_and_decoding.ipynb) | 取樣與解碼 |
| [LLM07_kv_cache](curriculum/10_llm/LLM07_kv_cache.ipynb) | KV cache |
| [LLM08_lora](curriculum/10_llm/LLM08_lora.ipynb) | LoRA |
| [LLM09_llm_quantization](curriculum/10_llm/LLM09_llm_quantization.ipynb) | LLM 量化 |
| [LLM10_rag](curriculum/10_llm/LLM10_rag.ipynb) | 檢索增強 RAG |
| [LLM11_memory_budget](curriculum/10_llm/LLM11_memory_budget.ipynb) | 端側 LLM 記憶體估算 |

## 選修 D：延伸機器學習

| Notebook | 主題 |
|---|---|
| [ADV01_bias_variance](curriculum/11_advanced/ADV01_bias_variance.ipynb) | 偏差與變異 |
| [ADV02_trees_and_forests](curriculum/11_advanced/ADV02_trees_and_forests.ipynb) | 決策樹與隨機森林 |
| [ADV03_gradient_boosting](curriculum/11_advanced/ADV03_gradient_boosting.ipynb) | 梯度提升 |
| [ADV04_kmeans_and_pca](curriculum/11_advanced/ADV04_kmeans_and_pca.ipynb) | K-means 與 PCA |
| [ADV05_feature_engineering](curriculum/11_advanced/ADV05_feature_engineering.ipynb) | 特徵工程 |
| [ADV06_imbalance_and_threshold](curriculum/11_advanced/ADV06_imbalance_and_threshold.ipynb) | 類別不平衡與門檻 |
| [ADV07_transfer_learning](curriculum/11_advanced/ADV07_transfer_learning.ipynb) | 遷移學習 |
| [ADV08_autoencoder](curriculum/11_advanced/ADV08_autoencoder.ipynb) | Autoencoder |

## 訊號處理延伸資料

- [基礎篇導讀](curriculum/01_dsp_basics/README.md)與[進階篇導讀](curriculum/02_dsp_advanced/README.md)
- [12 篇數學筆記](docs/math_notes/)：想看嚴謹推導時再讀
- [36 題實戰題解](solutions/README.md)：附可執行的驗證腳本與圖表

## 在自己電腦執行

需要 Python 3.10 以上。建議使用獨立的虛擬環境（venv）。

```bash
git clone https://github.com/jiejiefu/edge-ai-lab.git
cd edge-ai-lab
python3 -m venv .venv
source .venv/bin/activate            # Windows：.venv\Scripts\activate
pip install -r requirements.txt jupyter
jupyter lab
```

依章節加裝：

| 範圍 | 指令 |
|---|---|
| 神經網路、壓縮與部署 | `pip install -r requirements-dl.txt` |
| DL09（TensorFlow 對照） | `pip install -r requirements-tf.txt` |
| DEP06～DEP08（LiteRT，請另開一個 venv） | `pip install -r requirements-litert.txt` |

SYS 章的部分單元另需 C++ 編譯器，請看各筆記開頭的說明。

## 參與開發

先讀 [共同編輯規則](COLLABORATION.md)、[寫作規範](NOTEBOOK_GUIDE.md)與[擴充規則](CONTRIBUTING.md)。

| 指令 | 用途 |
|---|---|
| `python tools/collab.py` | 動手前查看留言、認領與撞檔風險 |
| `python tools/check_style.py` | 檢查程式寫法 |
| `python tools/curriculum.py` | 由 `curriculum.yaml` 更新 ROADMAP |
| `make verify-notebooks` | 執行 notebook 確認沒壞 |
| `pip install -r requirements-pages.txt && make site` | 在 `build/site/` 產生網站預覽 |
| `make figures`、`make solutions` | 重新產生數學筆記與題解的圖 |

網站在每次合併到 `main` 時自動建置部署。每本筆記的縮圖取自它的第一張輸出圖。

## 目錄結構

```
edge-ai-lab/
├── curriculum/     # Notebook 與課程清單 curriculum.yaml
├── solutions/      # 訊號處理實戰題解與驗證腳本
├── docs/           # 數學筆記、互動實驗室
├── scripts/        # 數學筆記的圖表腳本與共用樣式 theme.py
├── assets/         # 圖表
├── tools/          # 檢查、建站與協作工具
├── collab/         # 協作認領與留言
└── references/     # 參考草稿
```
