# 名詞表

不懂的詞先查這裡。最後一欄是第一次介紹它的單元。

| 中文 | English | 白話 | 單元 |
|---|---|---|---|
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
| 訓練集／驗證集 | Train / Validation set | 課本／模擬考 | DL03 |
| 過擬合 | Overfitting | 背答案，換題就不會 | DL03 |
| 正則化 | Regularization | 限制模型亂背的方法 | DL03 |
| 卷積／卷積核 | Convolution / Kernel | 小表格在圖上滑動相乘相加 | DL04 |
| 參數量／MACs | Parameters / MACs | 存幾個數字／做幾次乘加 | DL04 |
| 推論 | Inference | 用訓練好的模型回答問題 | EDGE01 |
| 延遲 | Latency | 一次回答花的時間 | EDGE01 |
| 量化 | Quantization | 用較少位元存數字 | EDGE02 |
| 校準 | Calibration | 餵樣本量出中間值的範圍 | EDGE02 |
| SQNR | Signal-to-quantization-noise ratio | 原輸出相對誤差的大小，越高越好 | EDGE03 |
| 混合精度 | Mixed precision | 部分層用整數、部分保留小數 | EDGE03 |
