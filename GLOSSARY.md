# 名詞表

不懂的詞先查這裡。最後一欄是第一次介紹它的單元。

| 中文 | English | 白話 | 單元 |
|---|---|---|---|
| 核心 | Kernel | 背後執行程式、記住變數的 Python | FND01 |
| 形狀 | Shape | 陣列每個方向有幾格 | FND02 |
| 廣播 | Broadcasting | 小陣列自動展開配合大陣列 | FND02 |
| 向量化 | Vectorization | 整批一起下指令，少寫迴圈 | FND03 |
| 直方圖 | Histogram | 看數值分布的圖 | FND04 |
| 內積 | Dot product | 對應相乘再相加 | FND05 |
| 弧度 | Radian | 用弧長量角度，一圈 2π | FND06 |
| 相位 | Phase | 波從哪個角度出發 | FND06 |
| 微分 | Derivative | 某一點的坡度 | FND07 |
| 積分 | Integral | 把很多小段累加起來 | FND08 |
| 標準差 | Standard deviation | 離平均大約多遠 | FND09 |
| 似然 | Likelihood | 假設有多能解釋資料 | FND10 |
| 傅立葉轉換 | Fourier transform | 把訊號拆成各頻率的波 | FND11 |
| 浮點數 | Floating point | 近似表示小數的方式 | FND12 |
| 迴歸 | Regression | 預測一個數字 | ML01 |
| 邏輯迴歸 | Logistic regression | 算出屬於某類的機率 | ML02 |
| 資料洩漏 | Data leakage | 訓練偷看到測試資訊 | ML03 |
| 精確率／召回率 | Precision / Recall | 喊中的準不準／該抓的抓到多少 | ML04 |
| 亂數種子 | Random seed | 亂數的起點 | ML05 |
| 神經元 | Neuron | 輸入乘權重、加偏差 | DL01 |
| 權重／偏差 | Weight / Bias | 模型裡可調整的數字 | DL01 |
| 損失 | Loss | 猜得多差的分數，越小越好 | DL01 |
| 梯度 | Gradient | 數字動一點，損失變多少（坡度） | DL01 |
| 梯度下降 | Gradient descent | 往下坡方向一步步調整 | DL01 |
| 學習率 | Learning rate | 每一步跨多大 | DL01 |
| 激活函數 | Activation function | 把輸出「壓彎」，讓網路能學彎曲的規則 | DL02 |
| 反向傳播 | Backpropagation | 由後往前一次算出所有坡度 | DL02 |
| 交叉熵 | Cross-entropy | 分類用的損失 | DL02 |
| 連鎖律 | Chain rule | 每一步的影響倍數乘起來 | DL02 |
| 訓練集／驗證集 | Train / Validation set | 課本／模擬考 | DL08 |
| 過擬合 | Overfitting | 背答案，換題就不會 | DL08 |
| 正則化 | Regularization | 限制模型亂背的方法 | DL08 |
| 卷積／卷積核 | Convolution / Kernel | 小表格在圖上滑動相乘相加 | DL10 |
| 參數量／MACs | Parameters / MACs | 存幾個數字／做幾次乘加 | DL10 |
| 梯度消失 | Vanishing gradient | 坡度連乘後小到學不動 | DL03 |
| ReLU / Sigmoid / Tanh | — | 常見的三種激活函數 | DL03 |
| 原始分數 | Logits | 還沒換成機率的分數 | DL04 |
| softmax | Softmax | 分數變成加起來是 1 的機率 | DL04 |
| 迴歸 | Regression | 預測一個數字 | DL04 |
| 優化器 | Optimizer | 決定每一步怎麼走的規則 | DL05 |
| 動量 | Momentum | 保留部分上一步的速度 | DL05 |
| 學習率排程 | Learning rate schedule | 訓練途中照計畫調整步伐大小 | DL06 |
| 暖身 | Warmup | 一開始步伐由小慢慢加大 | DL06 |
| 權重初始化 | Weight initialization | 訓練前怎麼給權重起始值 | DL07 |
| Xavier / He 初始化 | Xavier / He initialization | 依每層輸入數量決定起始值大小 | DL07 |
| 批次正規化 | Batch Normalization | 依同一批資料調整每個特徵 | DL11 |
| 層正規化 | Layer Normalization | 依每一筆資料自己調整 | DL11 |
| 殘差連接 | Residual connection | 原本的輸入直接加到輸出上 | DL12 |
| 遷移學習 | Transfer learning | 舊任務學到的東西拿來做新任務 | ADV07 |
| 微調 | Fine-tuning | 用舊權重當起點繼續訓練 | ADV07 |
| 自編碼器 | Autoencoder | 壓縮再還原的網路 | ADV08 |
| 異常偵測 | Anomaly detection | 找出和平常不一樣的資料 | ADV08 |
| 注意力 | Attention | 依相似度做加權平均 | LLM01 |
| 通道 | Channel | 圖片或中間結果的一層數字表格 | EDGE01 |
| 張量 | Tensor | 裝數字的多維表格 | EDGE01 |
| 掛鉤 | Hook | 資料流過時順便呼叫的函式 | EDGE01 |
| 位元組 | Byte | 容量單位，float32 占 4 個 | EDGE01 |
| 記憶體 | Memory / RAM | 程式執行時放資料的地方 | EDGE02 |
| 峰值記憶體 | Peak memory | 過程中用量最高的那一刻 | EDGE02 |
| 行程 | Process | 作業系統裡一個正在跑的程式 | EDGE02 |
| 記憶體頻寬 | Memory bandwidth | 每秒能搬多少資料 | SYS01 |
| 運算密度 | Arithmetic intensity | 每搬 1 byte 做幾次乘加 | SYS01 |
| roofline | Roofline model | 用兩個上限畫出的速度屋頂 | SYS01 |
| 快取 | Cache | 靠近處理器的小而快的記憶體 | SYS01 |
| 編譯器 | Compiler | 把程式文字翻成機器能直接執行的程式 | SYS02 |
| 型別 | Type | 一個變數能裝什麼 | SYS02 |
| 溢位 | Overflow | 數字太大，盒子裝不下 | SYS02 |
| 累加器 | Accumulator | 一路加總用的大盒子 | SYS02 |
| 重新量化 | Requantization | 把 int32 的總和縮回 int8 | SYS02 |
| 記憶體洩漏 | Memory leak | 借了沒還 | SYS03 |
| 指標 | Pointer | 記著東西放在哪裡的地址 | SYS03 |
| RAII | Resource Acquisition Is Initialization | 把借來的東西綁在變數上，變數消失就歸還 | SYS03 |
| 所有權 | Ownership | 誰負責歸還 | SYS03 |
| 參考 | Reference | 原本那一份的別名，借來用、不接手 | SYS03 |
| 記憶體池 | Memory arena | 先借一大塊，重複分配使用 | SYS03 |
| Sanitizer | Sanitizer | 編譯時加裝的執行期偵測器 | SYS04 |
| 越界 | Out of bounds | 讀寫超出資料的範圍 | SYS04 |
| 釋放後使用 | Use after free | 還了之後又拿來用 | SYS04 |
| 重複釋放 | Double free | 同一塊還兩次 | SYS04 |
| 未定義行為 | Undefined behavior | C++ 不保證結果的操作 | SYS04 |
| 邊界情況 | Edge case | 容易出錯的特殊輸入 | SYS04 |
| API | Application Programming Interface | 開放給你呼叫的一組功能 | SYS05 |
| 標頭檔 | Header | 功能的菜單，寫著有哪些函式 | SYS05 |
| 函式庫 | Library | 真正做事的現成程式 | SYS05 |
| 連結 | Link | 編譯時把程式接上函式庫 | SYS05 |
| 效能分析 | Profiling | 先量時間和資源花在哪 | SYS06 |
| CPU 時間 | CPU time | 處理器真正工作的時間 | SYS06 |
| 熱點 | Hotspot | 最花時間的地方 | SYS06 |
| Amdahl 定律 | Amdahl's law | 只加速一部分，整體提升有上限 | SYS06 |
| 缺頁 | Page fault | 記憶體還沒準備好，系統得停下處理 | SYS06 |
| SIMD | Single Instruction, Multiple Data | 一個指令同時處理一排數字 | SYS07 |
| 暫存器 | Register | 處理器手邊放數字的格子 | SYS07 |
| 通道（SIMD） | Lane | 寬暫存器裡的一份 | SYS07 |
| 自動向量化 | Auto-vectorization | 編譯器自己改用 SIMD | SYS07 |
| Intrinsics | Intrinsics | 直接指定特定指令的內建函式 | SYS07 |
| 交叉編譯 | Cross-compile | 在甲機器做出給乙機器的程式 | SYS07 |
| 模擬器 | Emulator | 假裝成另一種機器 | SYS07 |
| NPU | Neural Processing Unit | 專做神經網路運算的晶片 | SYS08 |
| Delegate | Delegate | 把部分工作交給加速器的外掛 | SYS08 |
| 退回 | Fallback | 加速器不支援，改由 CPU 做 | SYS08 |
| 圖切割 | Graph partitioning | 把模型分成交給不同裝置的幾塊 | SYS08 |
| 損益平衡點 | Break-even point | 開始划算的那個大小 | SYS08 |
| 推論 | Inference | 用訓練好的模型回答問題 | EDGE03 |
| 延遲 | Latency | 一次回答花的時間 | EDGE03 |
| 量化 | Quantization | 用較少位元存數字 | EDGE04 |
| 校準 | Calibration | 餵樣本量出中間值的範圍 | EDGE04 |
| SQNR | Signal-to-quantization-noise ratio | 原輸出相對誤差的大小，越高越好 | EDGE05 |
| 混合精度 | Mixed precision | 部分層用整數、部分保留小數 | EDGE05 |
| 計算圖 | Computation graph | 模型的步驟與資料流向 | EDGE06 |
| 運算融合 | Operator fusion | 把相鄰步驟併成一步 | EDGE06 |
| 靜態量化 | Static quantization | 中間值的範圍事先量好 | EDGE07 |
| 動態量化 | Dynamic quantization | 中間值的範圍執行時才量 | EDGE07 |
| 節點 | Node | 模型檔裡的一個運算步驟 | EDGE07 |
| 離群值 | Outlier | 離大多數很遠的值 | EDGE08 |
| 百分位數校準 | Percentile calibration | 丟掉最極端的一小部分再定範圍 | EDGE08 |
| 通道 | Channel | 卷積核各自產生的一路輸出 | EDGE09 |
| per-tensor / per-channel | Per-tensor / per-channel | 整層一個刻度／每通道一個刻度 | EDGE09 |
| 門檻 | Threshold | 事先訂好的及格線 | EDGE10 |
| 量化感知訓練 | Quantization-aware training (QAT) | 訓練時就模擬量化 | EDGE11 |
| 直通估計 | Straight-through estimator | 算坡度時假裝沒有四捨五入 | EDGE11 |
| 剪枝 | Pruning | 把不重要的權重拿掉 | EDGE12 |
| 知識蒸餾 | Knowledge distillation | 小模型模仿大模型的輸出 | EDGE13 |
| 深度可分離卷積 | Depthwise separable convolution | 通道各自卷積再混合 | EDGE14 |
| 容許誤差 | Tolerance | 差多少以內算一樣 | DEP01 |
| 黃金測資 | Golden data | 事先存好的輸入與標準答案 | DEP01 |
| 回歸測試 | Regression test | 改版後重跑，確認沒變差 | DEP01 |
| 前處理 | Preprocessing | 餵給模型前的整理手續 | DEP02 |
| 正規化 | Normalization | 把數值調到固定範圍 | DEP02 |
| 基準測試 | Benchmark | 用固定方法量效能 | DEP03 |
| A/A 測試 | A/A test | 自己和自己比，量出雜訊 | DEP03 |
| 吞吐量 | Throughput | 每秒處理多少 | DEP03 |
| 執行緒 | Thread | 同時做事的工人 | DEP03 |
| 執行設定 | Session options | 建立 Session 時可調的旋鈕 | DEP04 |
| 執行後端 | Execution provider | 實際負責運算的硬體介面 | DEP04 |
| 運算子集版本 | Opset | 運算子定義的版本 | DEP05 |
| 形狀 | Shape | 每個方向有幾格 | DEP05 |
| 執行環境 | Runtime | 在裝置上讀模型並執行的程式 | DEP06 |
| LiteRT | LiteRT | Google 的裝置端執行環境，用 .tflite 檔 | DEP06 |
| 張量 | Tensor | 模型裡傳遞的多維陣列 | DEP06 |
| 全整數量化 | Full-integer quantization | 權重和中間值都用整數算 | DEP07 |
| 量化器 | Quantizer | 「要怎麼量化」的設定 | DEP07 |
| 刻度 | Scale | 整數的一格代表多少 | DEP07 |
| 零點 | Zero point | 代表 0 的那個整數 | DEP07 |
| Batch | Batch | 一次一起處理的一批 | DEP09 |
| 並行請求 | Concurrent requests | 同一段時間內一起處理的多個請求 | DEP09 |
| 雜湊值 | Hash | 由檔案內容算出的指紋 | DEP10 |
| 模型身分證 | Model card | 記錄版本、輸入格式、資料來源的說明 | DEP10 |
| 上線關卡 | Release gate | 沒達標就不准上線的自動規則 | DEP10 |
| 版本退回 | Rollback | 換回上一個可用的版本 | DEP10 |
| 運算子 | Operator | 模型裡的一種計算步驟 | DEP11 |
| 自訂運算子 | Custom operator | 自己定義、別人不認得的步驟 | DEP11 |
| 驗收條件 | Acceptance criteria | 事先定好、用來判斷合格的清單 | PRJ01 |
| 回歸測試 | Regression test | 檢查改版後有沒有退步 | PRJ05 |
| 95 百分位延遲 | p95 latency | 偏慢情況的時間 | PRJ03 |
| 通道 | Channel | 一種顏色的那張表 | CV01 |
| 中值濾波 | Median filter | 取鄰居排序後中間值 | CV02 |
| 資料增強 | Data augmentation | 製造合理的變化版本 | CV03 |
| 混淆矩陣 | Confusion matrix | 真實對預測的表 | CV04 |
| MobileNet | MobileNet | 用可分離卷積省計算的網路 | CV05 |
| 交併比 | IoU | 兩框重疊程度 | CV06 |
| 非極大值抑制 | NMS | 刪掉重複框 | CV07 |
| 語意分割 | Semantic segmentation | 每個像素分類 | CV08 |
| 逐通道量化 | Per-channel quantization | 每個通道各用一把尺 | CV09 |
| 圖塊 | Patch | 圖的小方塊 | CV10 |
| 丟幀 | Frame dropping | 跳過來不及處理的畫面 | CV12 |
| 詞元 | Token | 模型看到的一塊文字 | LLM02 |
| 嵌入向量 | Embedding | 代表詞的一組數字 | LLM03 |
| 因果遮罩 | Causal mask | 不准看未來 | LLM04 |
| 自迴歸 | Autoregression | 用自己的輸出繼續猜 | LLM05 |
| 溫度 | Sampling temperature | 控制抽樣機率尖或平 | LLM06 |
| 鍵值快取 | KV cache | 抄下舊字算過的結果 | LLM07 |
| 低秩微調 | LoRA | 只訓練兩個瘦長小矩陣 | LLM08 |
| 分組量化 | Group-wise quantization | 每小組權重各用一把尺 | LLM09 |
| 檢索增強生成 | RAG | 先查資料再回答 | LLM10 |
| 滑動視窗 | Sliding window | 每次看固定長度的一段 | SEQ01 |
| 基準模型 | Baseline | 先要贏過的簡單方法 | SEQ02 |
| 殘差 | Residual | 實際和預期的差 | SEQ03 |
| 孤立森林 | Isolation forest | 越快被隨機切開越可疑 | SEQ04 |
| 重建誤差 | Reconstruction error | 還原結果和原輸入的差 | SEQ05 |
| 一維卷積 | 1D convolution | 沿時間掃描的小濾鏡 | SEQ06 |
| 長短期記憶 | LSTM | 用閘門決定記住或忘掉 | SEQ07 |
| 概念漂移 | Concept drift | 判斷規則隨時間改變 | SEQ08 |
| 誤報 | False alarm | 沒事卻告警 | SEQ09 |
| 環形緩衝區 | Ring buffer | 固定大小、新蓋舊 | SEQ10 |
| 關鍵字喚醒 | Keyword spotting | 聽到特定詞才啟動 | SEQ12 |
| 偏差與變異 | Bias and variance | 偏得多遠、晃得多大 | ADV01 |
| 隨機森林 | Random forest | 很多樹投票 | ADV02 |
| 梯度提升 | Gradient boosting | 一棵棵修正殘差 | ADV03 |
| 主成分分析 | PCA | 找變化最大的方向 | ADV04 |
| 特徵工程 | Feature engineering | 把資料換成好用的說法 | ADV05 |
