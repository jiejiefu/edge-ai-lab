# 11 Hybrid Search：結合關鍵字搜尋與語意搜尋，打造更可靠的 RAG

## 每日 Python AI 程式設計課程 #11

### Hybrid Search：結合關鍵字搜尋與語意搜尋，打造更可靠的 RAG

NLP / RAG

中階

約 25–30 分鐘

2026 年 10 月 28 日 · 接續第 10 課：RAG 品質評估

上一課，我們學會用 Recall@K、Precision@K 與 MRR 評估 RAG 的檢索品質。今天進一步解決一個很實際的問題：

為什麼使用者明明輸入正確的設備編號或故障碼，RAG 卻找不到相關文件？

例如，使用者詢問：

ETCH-01 的 RMS 超標後，工程師發現什麼問題？

知識庫中有一份文件：

設備 ETCH-01 發生振動異常。檢查後發現感測器支架鬆動，重新固定後 RMS 恢復正常。

另一份文件則寫著：

軸承異常可能造成振動能量增加，應進一步分析頻譜與歷史趨勢。

兩份文件都可能有用，但回答「ETCH-01 發生了什麼事」時，第一份才是直接證據。

今天要學會如何結合兩種搜尋方法：

BM25：擅長比對精確詞彙，例如 ETCH-01、E1042、RMS。

Dense Retrieval：利用 Embedding 理解語意，例如「感測器固定不牢」與「支架鬆動」之間的關聯。

RRF（Reciprocal Rank Fusion）：將兩種搜尋結果的排名融合，產生新的候選清單。

### 1. 核心觀念：為什麼需要兩種搜尋方法？

方法 A：BM25 關鍵字檢索

找到與查詢詞彙匹配的文件，尤其適合設備編號、錯誤代碼、零件名稱及數值標籤。

查詢：ETCH-01 RMS

優勢：精確詞彙匹配

限制：不一定理解同義詞或不同表達方式。

方法 B：Dense Retrieval 語意檢索

將查詢和文件轉成向量，利用向量相似度尋找語意相關內容。

查詢：設備振動突然變大，可能是哪裡出問題？

優勢：能找出語意相近、用詞不同的文件。

限制：不保證精確識別每個設備編號或故障碼。

方法 C：Hybrid Search

將兩種方法的排名融合，讓精確匹配與語意理解互相補足。

這不是單純把兩個分數相加。BM25 的分數尺度可能從數分到數十，Dense Similarity 通常落在另一個範圍，直接相加可能讓某一種搜尋方法不合理地主導結果。Qdrant 的官方文件也特別說明了這個尺度差異。

Qdrant

### 2. 基礎與進階方法

| **方法** | **核心原理** | **適合的情境** |
|---|---|---|
| BM25 | 根據詞頻、文件長度及詞彙稀有程度評分 | 故障碼、設備 ID、精確名稱 |
| Dense Retrieval | 比較查詢與文件的向量相似度 | 自然語言問答、同義表達 |
| RRF | 根據不同搜尋結果的排名融合 | 不想直接比較不同尺度的分數 |
| Cross-Encoder Reranker | 對問題與候選文件進行更細緻的相關性判斷 | 候選文件已找到，但排名仍不理想 |

今天先從最容易落地的 BM25 + Dense Retrieval + RRF 開始。

#### RRF 的數學原理

假設同一份文件在 BM25 排名第 1、Dense Retrieval 排名第 4，採用排名從 1 開始的慣例，RRF 分數為：

\[ \operatorname{RRF}(d) =\sum_{m=1}^{M}\frac{1}{c+r_m(d)} \]

其中：

\(d\)：文件。

\(M\)：搜尋方法數量。

\(r_m(d)\)：文件在第 \(m\) 種搜尋方法中的排名。

\(c\)：平滑常數，常見設定是 60。

因此：

\[ \operatorname{RRF}(d) =\frac{1}{61}+\frac{1}{64} \]

如果文件只出現在其中一個搜尋結果，則只累加該搜尋方法的貢獻。

關鍵是：RRF 看的是排名，不是原始相似度分數。 這種方法由 Cormack、Clarke 與 Buettcher 發表於 2009 年 SIGIR 會議論文。

DOI

### 3. 動手實作：建立一個可執行的 Hybrid Search

這次使用 8 份模擬半導體設備文件，在同一個 Python 程式內比較 BM25、Dense Retrieval 與 Hybrid Search。

#### 安裝套件

需要 Python 3.10 以上版本。

```
python -m pip install -U numpy jieba rank-bm25 sentence-transformers
```

建立檔案 lesson11_hybrid_search.py。

第一次執行時，Sentence Transformers 會下載多語言 Embedding 模型，因此需要網路連線。此模型的官方模型卡列出 384 維向量輸出，支援多種語言，適合本課的入門實驗。

Hugging Face

#### 完整 Python 程式碼

```
import reimport numpy as npimport jiebafrom rank_bm25 import BM25Okapifrom sentence_transformers import SentenceTransformer# ============================================================# 1. 建立教學用文件庫# ============================================================documents = [    {        "id": "EVT-104-A",        "text": (            "設備 ETCH-01 發生振動 RMS 上升事件，"            "工程師開始檢查感測器與設備狀態。"        ),    },    {        "id": "EVT-104-B",        "text": (            "ETCH-01 的感測器支架鬆動，重新固定後，"            "振動 RMS 回到歷史範圍，本次事件未更換軸承。"        ),    },    {        "id": "EVT-117-A",        "text": (            "ETCH-03 主軸出現異音，檢查發現聯軸器鬆動，"            "完成緊固後振動趨勢下降。"        ),    },    {
```

#### 執行方式

```
python lesson11_hybrid_search.py
```

程式會顯示每個問題的三種排名，以及整體 Recall@3 和 MRR@3。

由於 Dense Retrieval 使用預訓練模型，實際排序會依模型版本而異；這裡不預先假定 Hybrid Search 一定勝出。

#### 如何判斷結果？

請特別觀察三種情況：

E1042 這類精確故障碼，BM25 是否能將 ERR-E1042 排在前面？

「支架鬆動」與「固定不牢」這種不同表達方式，Dense Retrieval 是否找到相關紀錄？

融合後，是否有文件同時受到兩種搜尋方法支持，因此排名提升？

如果 Hybrid Search 沒有改善，不代表程式錯誤。它可能表示目前測試資料中，兩種搜尋方法找到的文件高度重疊，或其中一種搜尋結果引入了雜訊。

### 4. 進階理解：為什麼 RRF 不保證一定比較好？

假設 BM25 排名如下：

| **排名** | **文件** |
|---|---|
| 1 | ERR-E1042 |
| 2 | SOP-001 |
| 3 | EVT-104-B |

Dense Retrieval 的排名如下：

| **排名** | **文件** |
|---|---|
| 1 | SOP-001 |
| 2 | EVT-104-B |
| 3 | EVT-205-A |

SOP-001 與 EVT-104-B 都在兩份排名清單中出現，因此會累積兩次 RRF 分數。

這是 RRF 的優點：不需要假設 BM25 分數 12.5 與向量相似度 0.82 具有可直接比較的意義。

但也要注意：

如果 BM25 漏掉正確文件，RRF 無法憑空找出它。

如果兩種方法都偏好同一份錯誤文件，融合也可能強化錯誤排名。

如果某一類問題特別依賴精確代碼，可以在評估後調整不同排名來源的權重。

Qdrant 官方文件將 Hybrid Search、RRF、DBSF 與多階段檢索列為可用的搜尋設計；文件亦記載，RRF 參數化從 v1.16.0 起提供，Weighted RRF 從 v1.17.0 起提供。正式部署時應以實際使用的伺服器版本確認功能。

Qdrant

### 5. 從教學程式走向正式系統

成熟方法：BM25 + Dense Retrieval + RRF

適合先建立基準線。使用固定的問題與人工標註相關文件，評估 Recall@K、MRR，再決定是否需要更複雜的架構。

可用於正式系統：Qdrant、Elasticsearch、OpenSearch

這些搜尋系統可將索引、檢索與多階段查詢整合到服務架構中。正式上線仍須測量延遲、資源使用與實際檢索品質。

進階方法：Learned Sparse Retrieval 與 Reranking

SPLADE 等學習式稀疏檢索方法，以及 Cross-Encoder Reranker，可以作為後續比較對象。它們增加模型與部署複雜度，應先證明能改善你的測試集。

參考資源：

Qdrant 官方 Hybrid Search 文件：查詢融合、RRF 與多階段檢索。  
  
Qdrant

rank-bm25 GitHub：本課使用的 Python BM25 套件。官方 README 也提醒，文字前處理與分詞需要自行處理。  
  
GitHub

jieba GitHub：支援繁體中文及自訂詞典的分詞工具。  
  
jieba 0.42.1 文档

Sentence Transformers 語意檢索文件：了解向量相似度、批次檢索與 Top-K 搜尋。  
  
Sentence Transformers documentation

Sentence-BERT 論文：2019 年發表，理解句子向量與語意相似度的基礎。  
  
Hugging Face

### 6. 今日練習

#### 實作檢查清單

比較三種搜尋排名

觀察 BM25、Dense 與 Hybrid 對四個測試問題的排名差異。

新增一份維護紀錄

新增含有「感測器鬆脫」或新設備編號的文件，重新執行測試。

建立自己的評估結論

比較 Recall@3 與 MRR@3，找出 Hybrid Search 有改善或退步的案例。

完成 0/3 項

### 7. 與 Edge AI / PHM 專案的連結

在你的 Edge AI Platform 中，Hybrid Search 可以用來整合不同類型的知識來源：

設備異常事件與歷史維護紀錄。

SOP、故障碼及設備操作手冊。

RMS、Peak Frequency、FFT 等特徵的診斷說明。

Agent 根據檢索證據產生的維護建議。

特別重要的是，設備 ID 與時間範圍最好另外使用結構化條件過濾，而不是只依賴文字相似度。例如查詢 ETCH-01 時，應避免把 ETCH-03 的維護結果當成同一台設備的歷史事實。

下一課 #12：Cross-Encoder Reranking——讓正確證據排得更前面。

我們會在今天的 Hybrid Search 後加入 Reranker，直接比較問題與候選文件的相關性，並沿用 Recall@K、MRR 的評估框架，驗證它是否真的帶來改善。
