# 12 Cross-Encoder Reranking

## 每日 Python AI 程式設計課程 #12：Cross-Encoder Reranking

NLP / RAG

中階進階

25–30 分鐘

2026 年 10 月 29 日｜延續第 11 課 Hybrid Search

今天要把昨天的 BM25 + Dense Retrieval + RRF 搜尋系統，再往前推進一步：讓模型重新閱讀每份候選文件與使用者問題，重新判斷哪些文件真正相關。

這是實務 RAG 系統常用的兩階段檢索架構。第一階段負責快速找出候選文件，第二階段使用較精細但計算成本較高的模型重新排序。

Sentence Transformers documentation+1

### 1. 今天要學會什麼？

完成本課後，你應該能夠：

解釋 Bi-Encoder 與 Cross-Encoder 的差異。

使用 Python 載入多語言 Reranker。

將 Hybrid Search 的 Top-K 結果重新排序。

使用 MRR@K 衡量排序改善，而不是只看模型分數。

判斷 Reranker 適合部署在 RAG 流程的哪個位置。

### 2. 核心概念：為什麼搜尋完還要重新排序？

假設使用者詢問：

ETCH-01 的振動 RMS 超標後，工程師最後發現什麼問題？

搜尋系統找到以下四份文件：

文件 A：軸承診斷 SOP

說明如何分析振動頻譜、軸承狀態及歷史趨勢。

主題相關，但未回答事件結果

文件 B：ETCH-01 維護紀錄

檢查發現感測器支架鬆動；重新固定後，RMS 恢復正常。

直接回答問題

文件 C：ETCH-02 維護紀錄

設備底座固定螺栓鬆動，完成固定後重新量測。

情況相似，但設備不同

文件 D：冷卻系統警報

E1042 代表冷卻流量低於設定門檻。

無直接關聯

傳統搜尋可能因為文件 A 包含大量「振動」、「RMS」、「軸承」等詞彙，而把它排在前面。

但真正回答問題的是文件 B。

Reranker 的工作，就是重新判斷候選文件與完整問題之間的相關性。

### 3. Bi-Encoder 與 Cross-Encoder 的差異

#### 方法 A：Bi-Encoder（雙編碼器）

使用者問題

Query Embedding

候選文件

Document Embeddings

問題與文件分別編碼，文件向量可以預先計算並建立索引，適合從大量資料中快速找出候選文件。

#### 方法 B：Cross-Encoder（交叉編碼器）

問題

候選文件

同時輸入 Transformer

模型在同一序列中分析問題與文件的關係

### 相關性分數

Cross-Encoder 直接對每一組「問題、文件」進行評分，能更細緻地分析兩者的交互關係，但每份文件都需要額外推論成本。

Sentence Transformers documentation+1

#### 兩種方法什麼時候用？

| **比較項目** | **Bi-Encoder** | **Cross-Encoder** |
|---|---|---|
| 輸出 | 向量 | 相關性分數 |
| 文件能否預先計算 | 可以 | 不行，必須配合查詢重新評分 |
| 大型知識庫初步搜尋 | 適合 | 不適合直接逐份掃描 |
| 小型候選集精細排序 | 可以 | 適合 |
| 典型用途 | Retrieval | Reranking |

Cross-Encoder 的核心優勢，不是取代原本的搜尋，而是對搜尋已經找到的文件進行更精細的判斷。

### 4. 動手實作：使用多語言 BGE Reranker

今天選擇 BAAI/bge-reranker-v2-m3。

這是 BAAI 發布的多語言重排序模型，官方模型卡連結了 2023–2024 年的 BGE-M3 與 Reranker v2 相關論文，並採用 Apache-2.0 授權。它可以作為繁體中文、英文與混合語言 RAG 的實驗起點，但仍須以自己的資料驗證效果。

Hugging Face+1

官方資源：

BGE Reranker v2 M3 模型卡

BGE Reranker 官方文件

Sentence Transformers CrossEncoder 文件

#### 安裝環境

建議使用 Python 3.10 以上版本與獨立虛擬環境。

```
python -m venv .venv
```

Windows：

```
.venv\Scripts\activate
```

macOS / Linux：

```
source .venv/bin/activate
```

安裝套件：

```
python -m pip install -U sentence-transformers
```

注意：模型約有 568M 參數，首次執行需要下載模型權重，可能需要數 GB 的儲存空間。CPU 可以執行，但速度通常比 GPU 慢。

Hugging Face+1

#### 完整程式碼

建立 lesson12_reranker.py。

為了專注理解 Reranker，本範例將前一課 Hybrid Search 產生的 Top-K 文件直接放進 candidates。實際整合時，只需要把這份模擬清單替換成你的真實搜尋結果。

```
from sentence_transformers import CrossEncoder# ============================================================# 1. 模擬上一階段 Hybrid Search 的候選文件#    這些文件已經完成初步檢索與排序。# ============================================================query = "ETCH-01 的振動 RMS 超標後，工程師最後發現什麼問題？"candidates = [    {        "id": "SOP-002",        "text": (            "軸承診斷應結合振動頻譜、轉速、負載、"            "潤滑狀態與歷史維護紀錄。"        ),    },    {        "id": "EVT-104-A",        "text": (            "設備 ETCH-01 發生振動 RMS 上升事件，"            "工程師開始檢查感測器與設備狀態。"        ),    },    {        "id": "EVT-205-A",        "text": (            "ETCH-02 的振動異常經檢查後發現"            "底座固定螺栓鬆動，完成固定後重新量測。"        ),    },    {        "id": "EVT-104-B",        "text": (
```

#### 預期輸出

執行：

```
python lesson12_reranker.py
```

你會看到兩組排名、各文件的 Reranker 分數，以及 MRR@5 前後比較。

模型的實際分數與排序會依權重版本及執行環境而定，這裡不預設一定會改善。

特別注意：Reranker 分數不是可靠的答案正確率或機率。 分數主要用來比較同一個查詢下的候選文件；不要直接把不同查詢的原始分數拿來當成統一的可信度門檻。

Hugging Face+1

### 5. 數學觀念：為什麼用 MRR 評估？

假設正確文件在重排序前排第 4 名，重排序後排第 1 名。

MRR（Mean Reciprocal Rank）的單筆倒數排名為：

\[ RR=\frac{1}{\text{正確文件排名}} \]

因此：

第 4 名：\(RR=1/4=0.25\)

第 1 名：\(RR=1/1=1.0\)

如果測試集包含多個問題，MRR 就是每個問題 RR 的平均值：

\[ MRR@K=\frac{1}{N}\sum_{i=1}^{N}RR_i@K \]

本課程式碼只用一個問題示範，所以得到的是單筆 RR，而不是有代表性的整體模型評估。

正式評估時，應準備多個問題、人工標註相關文件，並比較重排序前後的 MRR@K、Recall@K 和延遲。否則，即使一個案例改善，也不能證明整個系統變好。

### 6. 基礎方法、進階方法與實務選擇

| **方法** | **優點** | **代價與限制** |
|---|---|---|
| BM25 排序 | 快速、容易除錯 | 不善於理解語意 |
| Dense Retrieval | 適合大規模語意搜尋 | 可能漏掉精確代碼或混淆相似設備 |
| Hybrid Search + RRF | 同時利用詞彙與語意檢索 | 候選文件仍可能排序不佳 |
| Cross-Encoder Reranker | 更精細地比較問題與文件 | 每個候選都需要推論 |
| 學習式或 LLM-based Reranker | 可探索更複雜的相關性判斷 | 通常更需要計算資源與部署評估 |

從成熟度來看，Cross-Encoder 重排序已是成熟的資訊檢索方法；BAAI/bge-reranker-v2-m3 是可下載、自行部署的公開權重模型。至於是否適合你的正式產品，仍取決於繁體中文與設備領域的評估結果、授權審查、硬體、吞吐量和延遲要求。

BGE documentation+1

### 7. 與 Edge AI / PHM 專案的連結

在你的 Edge AI Platform 中，完整的檢索流程可以是：

使用者問題

例如：ETCH-01 的 RMS 為什麼升高？

Hybrid Search

BM25 + Embedding + RRF，取回 Top-K 文件

Cross-Encoder Reranker

重新判斷文件與問題的相關性

LLM / AI Agent

根據證據產生摘要、維護建議與引用

有三個工程細節值得特別注意：

設備 ID 與時間範圍先過濾。 ETCH-01 的維護紀錄不應被 ETCH-02 的相似事件取代。

先做候選檢索，再做精細排序。 不需要讓 Reranker 逐份閱讀數萬份文件。

將排序品質與答案品質分開評估。 Reranker 找到正確證據，不代表 LLM 一定能正確回答；還要驗證生成內容是否忠於證據。

### 8. 今日練習

#### 完成後請自我檢查

成功執行程式

看到 Reranking 前後的文件排名與 MRR@5。

觀察正確文件的排名變化

確認 EVT-104-B 是否上升，並檢查模型是否把不同設備的相似事件排得太前面。

比較不同候選數量

嘗試只傳入前 3 份或全部 6 份候選文件，記錄排序品質與推論時間。

完成 0/3 項

下一課 #13：影像處理基礎——使用 NumPy 與 OpenCV 理解像素、灰階、色彩空間及影像濾波。

接下來會開始影像處理與電腦視覺的漸進式課程，再逐步串接音訊、NLP 與 AI Agent，並定期以小型專案整合所學。
