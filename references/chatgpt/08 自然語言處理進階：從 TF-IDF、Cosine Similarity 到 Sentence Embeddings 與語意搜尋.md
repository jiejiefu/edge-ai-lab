# 08 自然語言處理進階：從 TF-IDF、Cosine Similarity 到 Sentence Embeddings 與語意搜尋

## 每日 Python AI 程式設計課程 #08

### 自然語言處理進階：從 TF-IDF、Cosine Similarity 到 Sentence Embeddings 與語意搜尋

**日期：2026 年 10 月 24 日｜預計 25–30 分鐘｜Python 3.10+**

上一課，我們學習了 Tokenization、Embedding 與 Transformer Attention。今天開始把這些知識應用到實際的軟體系統：**讓程式從大量文字中，自動找出與問題最相關的文件。**

假設半導體設備發生振動異常，你希望 AI Agent 能從過去數千筆維護紀錄中，找出類似的故障事件。

傳統關鍵字搜尋可能找不到這筆紀錄，因為使用者輸入「設備晃動加劇」，歷史紀錄卻寫著「振動 RMS 持續上升」。

今天要實作三個層次：

**TF-IDF：** 利用文字特徵找出相似文件。

**Sentence Embeddings：** 利用語意向量搜尋不同措辭的相似內容。

**Hybrid Search：** 結合關鍵字與語意搜尋，建立更適合實際專案的檢索系統。

最後，你會得到一個可以延伸至 RAG、PHM 維護知識庫與 AI Agent 的 Python 原型。

## Part 1. 為什麼我們需要語意搜尋？

先建立一組設備維護紀錄：

| **ID** | **歷史維護紀錄** |
|---|---|
| EVT-001 | ETCH-01 振動 RMS 持續上升，疑似軸承磨損。 |
| EVT-002 | ETCH-01 軸承溫度偏高，建議檢查潤滑系統。 |
| EVT-003 | CMP-02 壓力感測器讀值飄移，需要重新校正。 |
| EVT-004 | ETCH-03 主軸異音增加，建議檢查傳動部件。 |
| EVT-005 | ETCH-01 振動 RMS 維持正常，設備運作穩定。 |

假設使用者詢問：

蝕刻設備運轉時晃動加劇，可能是旋轉零件耗損，過去有沒有類似案例？

這個問題與 EVT-001、EVT-004 都有關聯，但文字並不完全相同。

我們需要區分三種搜尋能力：

| **方法** | **如何判斷相關性** | **優點** | **限制** |
|---|---|---|---|
| 關鍵字搜尋 | 是否包含指定詞彙 | 快速、容易解釋 | 容易漏掉不同措辭 |
| TF-IDF + Cosine Similarity | 文字特徵向量是否相似 | 成熟、成本低 | 不真正理解語意 |
| Sentence Embeddings | 句子向量在語意空間中是否接近 | 能處理部分語意相近、措辭不同的內容 | 仍可能誤判專業術語、數值與否定句 |

今天會逐步實作後兩種方法。

## Part 2. 基礎方法：TF-IDF

### 2.1 TF-IDF 是什麼？

TF-IDF 是傳統資訊檢索中廣泛使用的文字特徵表示方法。

全名是 Term Frequency–Inverse Document Frequency。

它試圖回答一個問題：

**某個詞彙對於理解這份文件，到底有多重要？**

TF-IDF 包含兩個部分。

#### 第一部分：TF（Term Frequency）

TF 衡量某個詞在一份文件中出現的頻率。

例如：

文件 A：振動異常，振動持續上升。

文件 B：軸承溫度偏高。

「振動」在文件 A 中出現兩次，在文件 B 中則完全沒有出現。

TF 越高，代表這個詞在該文件中出現得越頻繁。

不過，單純計算頻率容易讓常見詞彙占據過高權重。

#### 第二部分：IDF（Inverse Document Frequency）

IDF 衡量一個詞在整個文件集合中有多罕見。

直覺上：

幾乎每份文件都有的詞，區分能力通常較低。

只出現在少數文件的詞，可能更有助於區分文件。

常見的平滑版本可以寫成：

\[ \operatorname{IDF}(t) = \log\left( \frac{N+1}{df(t)+1} \right)+1 \]

其中：

\(N\)：文件總數。

\(df(t)\)：包含詞彙 \(t\) 的文件數。

實際的 TF-IDF 還會受到詞頻計算方式與向量正規化設定影響。以下使用的 scikit-learn 實作會處理這些細節。Scikit-learn

#### 最後：TF-IDF 向量

將每份文件轉換成向量：

\[ \mathbf{x}_d = [w_1,w_2,\ldots,w_n] \]

其中每個 \(w_i\) 都是對應詞彙的 TF-IDF 權重。

例如，假設整個詞彙表只有四個詞：

["振動", "軸承", "溫度", "校正"]

某份文件就可以被表示為：

\[ \mathbf{x}_A=[0.8,0.7,0,0] \]

以上數值僅為示意。

如此一來，我們就能透過數學方法比較兩份文件。

### 2.2 Cosine Similarity：比較兩個向量

接下來介紹 Cosine Similarity，也就是餘弦相似度。

公式如下：

\[ \boxed{ \operatorname{sim}(A,B) = \frac{\mathbf{A}\cdot\mathbf{B}} {\|\mathbf{A}\|\|\mathbf{B}\|} } \]

它計算兩個向量方向的相似程度。

一般而言：

接近 \(1\)：向量方向相似。

接近 \(0\)：向量在方向上接近正交。

接近 \(-1\)：向量方向相反。

不過，TF-IDF 向量通常是非負的，因此一般不會出現負的餘弦相似度。

**注意：相似度不是機率。** 即使分數是 0.8，也不代表文件有 80% 的機率是正確答案。

### 2.3 Python 實作：建立 TF-IDF 搜尋引擎

#### 安裝

```
python -m pip install -U scikit-learn
```

建立 lesson08_search.py：

```
from sklearn.feature_extraction.text import TfidfVectorizerfrom sklearn.metrics.pairwise import cosine_similaritydocuments = [    "ETCH-01 振動 RMS 持續上升，疑似軸承磨損。",    "ETCH-01 軸承溫度偏高，建議檢查潤滑系統。",    "CMP-02 壓力感測器讀值飄移，需要重新校正。",    "ETCH-03 主軸異音增加，建議檢查傳動部件。",    "ETCH-01 振動 RMS 維持正常，設備運作穩定。",]query = "ETCH-01 振動 RMS 軸承磨損"# 中文沒有使用空白分隔所有詞彙。# 使用字元 n-gram，讓 TF-IDF 可以比較中文字元片段。vectorizer = TfidfVectorizer(    analyzer="char",    ngram_range=(2, 4),    sublinear_tf=True,)# 將歷史紀錄轉換成 TF-IDF 矩陣。document_vectors = vectorizer.fit_transform(documents)# 將查詢轉換到相同的向量空間。query_vector = vectorizer.transform([query])# 計算查詢與所有文件的餘弦相似度。scores = cosine_similarity(    query_vector,    document_vectors,).ravel()# 由高到低排序。ranked_indices = scores.argsort()[::-1]
```

#### 為什麼這裡使用 analyzer="char"？

這是今天非常重要的工程細節。

scikit-learn 的 TfidfVectorizer 預設使用以詞彙為基礎的切分方式。但中文不像英文，通常不會在每個詞之間加上空白。

因此，我們改用：

```
analyzer="char"ngram_range=(2, 4)
```

這會將文字轉換成長度介於 2 到 4 個字元的片段。

例如：

設備振動異常

可能會產生：

設備

備振

振動

動異

異常

設備振

備振動

振動異

動異常

```
...
```

實際產生的片段還會包含其他長度為 2 至 4 的組合。

這種方法可以直接處理中文文字，不必另外安裝中文分詞工具。

但它仍然是字元層級的特徵，不會真正理解「振動」與「晃動」在語意上的關係。

#### 預期結果

執行程式後會印出相似度最高的三筆文件。

由於查詢包含 ETCH-01、振動、RMS 與 軸承，包含這些特徵的紀錄通常會獲得較高的分數。

這種方法適合：

設備編號搜尋。

錯誤代碼搜尋。

型號與零件編號搜尋。

需要快速建立基準系統的情境。

官方文件：scikit-learn TfidfVectorizer

## Part 3. 進階方法：Sentence Embeddings

TF-IDF 很有效率，但有一個明顯的限制。

例如：

文件 A：設備振動異常。

文件 B：機台運轉時晃動加劇。

兩句話描述的情境可能非常接近，但使用的詞彙不同。

如果只比較字元片段，系統可能無法充分捕捉這種關係。

這時可以使用 Sentence Embeddings。

### 3.1 句子如何變成向量？

Sentence Embedding 模型會將整段文字映射到固定維度的向量空間。

例如：

\[ f(\text{「設備振動異常」}) = [0.12,0.85,-0.23,\ldots] \]\[ f(\text{「機台運轉時晃動加劇」}) = [0.15,0.81,-0.19,\ldots] \]

以上數值是示意，不是實際模型輸出。

如果模型學到這兩句話在語意上接近，它們的向量就可能具有較高的相似度。

這類方法的重要研究基礎之一，是 2019 年發表的 Sentence-BERT 論文。該研究提出利用 Siamese 與 Triplet 架構訓練句子表示，讓句子可以透過向量相似度有效比較。DOI

### 3.2 為什麼不直接使用一般 BERT 比較所有文件？

假設有 10,000 筆維護紀錄。

如果每次搜尋都將查詢與每份文件配對，並使用需要聯合處理句子對的模型計算相關性，就會產生大量運算。

Sentence Embedding 的策略不同：

預先計算每份文件的向量。

將向量儲存起來。

查詢時只計算新查詢的向量。

透過向量相似度找出 Top-K 文件。

當文件集合不常改變時，這種設計特別有效率。

Sentence Transformers 官方文件也將 Bi-Encoder 描述為可用於語意搜尋、文字相似度與聚類的固定維度向量表示方法。Sbert

### 3.3 模型選擇：中文專案不能隨便拿英文模型來用

這點值得特別注意。

上一課曾示範 all-MiniLM-L6-v2。它是一個常見的輕量級英文句子向量模型，但不應直接假設它適合繁體中文維護紀錄。

今天我們改用支援多語言的模型：

**sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2**

官方模型頁面列出 50 種支援語言，並提供 ONNX 等部署相關資產。它可以作為多語言語意搜尋的基準模型，但不代表它已針對你的半導體領域完成驗證。Hugging Face

模型參考：Multilingual MiniLM 模型卡

## Part 4. 動手實作：建立語意搜尋引擎

接下來把 TF-IDF 與 Sentence Embeddings 放在同一個程式中，觀察兩種方法的差異。

### 4.1 安裝套件

```
python -m pip install -U scikit-learn sentence-transformers
```

第一次執行時，Sentence Transformers 會下載模型權重。

如果你目前只想練習 TF-IDF，可以先執行前一節的程式；這一節需要額外的模型下載時間。

### 4.2 完整程式碼

將以下程式存成 lesson08_semantic_search.py：

```
from sklearn.feature_extraction.text import TfidfVectorizerfrom sklearn.metrics.pairwise import cosine_similarityfrom sentence_transformers import SentenceTransformer# --------------------------------------------------# 1. Historical maintenance records# --------------------------------------------------records = [    {        "id": "EVT-001",        "text": "ETCH-01 振動 RMS 持續上升，疑似軸承磨損。",    },    {        "id": "EVT-002",        "text": "ETCH-01 軸承溫度偏高，建議檢查潤滑系統。",    },    {        "id": "EVT-003",        "text": "CMP-02 壓力感測器讀值飄移，需要重新校正。",    },    {        "id": "EVT-004",        "text": "ETCH-03 主軸異音增加，建議檢查傳動部件。",    },    {        "id": "EVT-005",        "text": "ETCH-01 振動 RMS 維持正常，設備運作穩定。",    },    {        "id": "EVT-006",        "text": "MOLD-02 模具溫度偏低，檢查加熱器與溫控器。",    },]
```

### 4.3 執行後應該觀察什麼？

程式會針對兩種查詢，分別執行 TF-IDF 與語意搜尋。

**查詢一：**

ETCH-01 振動 RMS 軸承磨損

這是一個包含明確設備編號與技術詞彙的查詢。

TF-IDF 應該能有效利用這些字元特徵。

**查詢二：**

蝕刻設備運轉時晃動加劇，可能是旋轉零件耗損。

這個查詢沒有完全重複歷史紀錄的措辭。

此時值得觀察 Sentence Embeddings 是否能找出 EVT-001 或 EVT-004 等可能相關的紀錄。

注意，實際排名與分數取決於模型。不能保證某一筆紀錄一定排第一，也不能單憑分數判斷故障原因。

#### 這段程式的工程重點

```
document_embeddings = model.encode(
    texts,
    normalize_embeddings=True,
    convert_to_numpy=True,
)
```

我們將歷史紀錄的 Embedding 預先計算一次，而不是每次查詢都重新計算全部文件。

這是向量檢索系統的重要最佳化。

另一個細節是：

```
scores = document_embeddings @ query_embedding
```

因為向量已經做 L2 正規化，所以內積等於餘弦相似度。

如果沒有正規化，就不能直接把內積當成餘弦相似度。

## Part 5. 進一步理解：為什麼語意搜尋仍然不夠？

到這裡，我們已經能搜尋相似文件。

但在實際工業系統中，仍然存在一些重要問題。

### 問題一：語意相似不代表事實相同

比較以下兩筆紀錄：

紀錄 A：振動 RMS 超過警戒值，需要停機檢查。

紀錄 B：振動 RMS 低於警戒值，設備運作正常。

這兩句話有大量相同詞彙。

如果只使用 TF-IDF，兩份文件可能會得到不低的相似度。

即使使用 Sentence Embeddings，也不能保證模型一定能正確辨識數值方向與否定語意。

因此，涉及設備狀態時，還需要額外設計：

結構化欄位，例如設備 ID、時間戳記、警戒值。

數值條件，例如 RMS 是否超過閾值。

事件類型，例如異常、恢復正常、維護完成。

明確的資料來源與時間範圍。

不要讓語意相似度取代實際的數值判斷。

### 問題二：設備編號與技術術語可能比一般語意更重要

假設使用者要查：

ETCH-01 的軸承維護紀錄

此時，設備編號 ETCH-01 必須被精確處理。

如果語意搜尋找到了 ETCH-02 或 ETCH-03 的紀錄，即使描述非常相似，也可能不是使用者需要的答案。

因此，實務上通常需要將檢索拆成不同層次：

使用者查詢

```
    |
    v
```

解析設備 ID、日期與條件

```
    |
    v
```

必要的結構化條件篩選

```
    |
    v
```

TF-IDF / 關鍵字搜尋

```
    +
    v
```

Dense Embedding 語意搜尋

```
    |
    v
```

合併候選文件

```
    |
    v
```

重新排序

```
    |
    v
```

輸出 Top-K 文件與來源

這種做法就是 Hybrid Search 的基本思路。

## Part 6. 進階工程：Hybrid Search 與 Reranking

前面的程式已經分別實作兩種搜尋方法。

下一步不是直接選擇其中一種，而是考慮如何將它們結合。

### 6.1 Hybrid Search：混合搜尋

假設：

TF-IDF 找到候選文件 A、B、C。

Dense Embeddings 找到候選文件 B、C、D。

合併後：

```
TF-IDF       → A, B, C
Embeddings   → B, C, D
                    |
                    v
```

候選文件集合 → A, B, C, D

接著，可以採用兩種常見策略。

#### 方法 A：分數加權

\[ S_{\text{hybrid}}(d) = \alpha S_{\text{lexical}}(d) + (1-\alpha)S_{\text{semantic}}(d) \]

其中：

\(S_{\text{lexical}}\)：文字特徵相似度。

\(S_{\text{semantic}}\)：語意相似度。

\(\alpha\)：控制兩種方法的權重。

例如：

\[ \alpha=0.4 \]

表示在這個簡化公式中，文字特徵與語意分數分別占 40% 與 60%。

但這個比例不是通用最佳值。兩種分數的分布可能不同，應透過驗證資料決定是否需要正規化與如何調整權重。

#### 方法 B：Reciprocal Rank Fusion

另一種方法是 Reciprocal Rank Fusion，簡稱 RRF。

它不直接比較兩種搜尋分數，而是比較各文件在不同搜尋結果中的名次。

常見公式：

\[ \operatorname{RRF}(d) = \sum_{r\in R} \frac{1}{k+\operatorname{rank}_r(d)} \]

其中：

\(R\)：不同搜尋方法的排名結果。

\(\operatorname{rank}_r(d)\)：文件在某個結果中的名次。

\(k\)：控制排名貢獻的平滑參數。

RRF 的優點是，不必假設 TF-IDF 分數與 Embedding 分數具有相同的尺度。

在實際專案中，這通常值得作為混合檢索的候選方法。

### 6.2 Reranking：先找候選，再精確排序

假設資料庫有 100,000 筆維護紀錄。

直接使用較昂貴的模型對全部文件進行深度比較，可能需要大量運算。

一種常見的兩階段架構是：

**第一階段：Retrieval**

使用 TF-IDF、向量搜尋或 Hybrid Search，先找出 Top-50。

**第二階段：Reranking**

再使用 Cross-Encoder 逐一評估查詢與這 50 筆候選文件的相關性，重新排序。

100,000 筆歷史紀錄

```
          |
          v
   快速檢索 Top-50
          |
          v
   Cross-Encoder Reranker
          |
          v
   最相關的 Top-5
```

Sentence Transformers 官方文件也介紹了 Bi-Encoder 與 Cross-Encoder 組成的兩階段檢索流程。Sbert

#### 兩種模型有什麼不同？

| **特性** | **Bi-Encoder** | **Cross-Encoder** |
|---|---|---|
| 輸入方式 | 分別編碼查詢與文件 | 聯合處理查詢與文件 |
| 文件向量能否預先計算 | 可以 | 一般不能以同樣方式獨立預先計算 |
| 搜尋速度 | 適合大量候選檢索 | 比較適合少量候選重新排序 |
| 主要用途 | 快速找出可能相關的文件 | 更精細地比較候選文件 |

**建議的實作順序：先建立 TF-IDF 與 Dense Retrieval，再考慮 Hybrid Search，最後才加入 Reranker。**

這樣每一步都能獨立測試，也比較容易找出效能瓶頸。

## Part 7. 2026 年的模型與工程工具如何選擇？

截至 2026 年 10 月 24 日，可以先從以下幾種工具與模型開始評估。

| **技術或模型** | **定位** | **適合情境** | **注意事項** |
|---|---|---|---|
| scikit-learn TF-IDF | 成熟的傳統檢索方法 | 關鍵字、技術文件與小型知識庫 | 中文需要適當的分詞或字元特徵設計 |
| Multilingual MiniLM | 輕量多語言句子向量基準 | 原型、語意檢索與相似度比較 | 必須用實際繁體中文領域資料驗證 |
| Qwen3-Embedding-0.6B | 較新的多語言 Embedding 選項 | 跨語言檢索、長文本與較複雜的檢索需求 | 模型規模較大，需評估推論資源 |
| FAISS | 向量相似搜尋與索引工具 | 大量向量的近鄰搜尋 | 必須依資料量、索引與召回率需求選擇 |
| Cross-Encoder Reranker | 候選文件重新排序 | 提升高相關文件的排序品質 | 額外推論成本需納入評估 |

其中，Qwen3-Embedding 系列於 2025 年公開，其官方模型卡列出超過 100 種語言的支援，Qwen3-Embedding-0.6B 為 0.6B 參數、最長 32K 上下文的模型。它可以作為較新、較大型的候選方案，但不代表它在所有繁體中文工業檢索任務上都優於輕量模型。Hugging Face

參考：Qwen3-Embedding-0.6B 官方模型卡

如果未來需要處理數十萬甚至更多筆向量，可以研究 FAISS。它提供精確與近似向量搜尋方法，並支援不同的時間、記憶體與檢索品質取捨。GitHub

參考：FAISS 官方 GitHub Repository

這些技術都已有可用的工程實作，但**模型能否正式部署，仍取決於你自己的資料品質、硬體、延遲預算與驗證結果**。

## Part 8. 實際專案：如何把檢索系統接到 AI Agent？

現在把今天的技術放回 Edge AI Platform 與 PHM 的場景。

假設你的系統有以下資料：

設備事件：

- 設備 ID

- 事件時間

- 振動 RMS

```
- Peak Frequency
```

- 健康分數

- 維護紀錄

- 處理結果

使用者問：

ETCH-01 最近的振動異常，過去是否發生過類似事件？當時是如何處理的？

Agent 可以採用以下流程：

使用者提問

```
    |
    v
```

解析設備 ID 與時間條件

```
    |
    v
```

查詢設備事件資料庫

```
    |
    v
```

搜尋歷史維護紀錄

```
    |
    +---- TF-IDF
    |
    +---- Sentence Embeddings
    |
    v
```

合併與排序候選紀錄

```
    |
    v
```

檢查來源、時間與設備 ID

```
    |
    v
```

將相關證據交給 LLM

```
    |
    v
```

產生附有來源的摘要

這裡最重要的工程設計是：**檢索負責找證據，LLM 負責根據證據組織回答。**

例如，Agent 找到一筆歷史紀錄：

事件 ID：EVT-001

設備：ETCH-01

症狀：振動 RMS 持續上升

處理：檢查軸承與潤滑系統

結果：待確認

如果資料庫只有這些資訊，LLM 就不應該自行宣稱「更換軸承後問題已解決」。

這會是錯誤的推論，因為來源並沒有提供維護結果。

在工業應用中，最好保留：

原始紀錄 ID。

事件時間與設備 ID。

檢索分數與排名。

原始資料內容。

最後回答引用了哪些證據。

這樣當 Agent 給出錯誤建議時，才能回溯它使用了哪些資訊。

## Part 9. 今日練習：建立你自己的維護紀錄檢索評估

今天的程式已經可以搜尋文件，但還有一個重要問題：

**怎麼知道搜尋結果真的比較好？**

不能只看幾個分數，就認定某個模型更優秀。

### 練習 A：建立人工標註的測試集

建立三筆查詢：

```
test_queries = [    {        "query": "ETCH-01 振動 RMS 軸承磨損",        "relevant_ids": {"EVT-001"},    },    {        "query": "蝕刻設備晃動加劇，可能是旋轉零件耗損",        "relevant_ids": {"EVT-001", "EVT-004"},    },    {        "query": "CMP-02 壓力感測器需要校正",        "relevant_ids": {"EVT-003"},    },]
```

這裡的 relevant_ids 是示範用的人工標註。

在真實專案中，應由熟悉設備的工程師或領域專家確認哪些紀錄確實相關。

接著，使用兩種搜尋方法分別取得 Top-3，並比較結果。

### 練習 B：計算 Recall@K

Recall@K 衡量：所有已標註的相關文件中，有多少被搜尋系統放進前 K 名。

\[ \operatorname{Recall@K} = \frac{ |\text{Top-K}\cap\text{Relevant}| }{ |\text{Relevant}| } \]

例如：

真正相關的文件共有 4 筆。

搜尋結果的 Top-5 找到其中 3 筆。

那麼：

\[ \operatorname{Recall@5} = \frac{3}{4} = 0.75 \]

代表這次搜尋找到了 75% 的已標註相關文件。

對維護知識庫而言，漏掉重要歷史案例可能比多找到幾筆次要紀錄更值得關注，因此 Recall@K 是一個實用的起點。

如果你的應用特別在意最前面的結果，也可以進一步測量 MRR 或 NDCG。

**額外挑戰：** 將 TF-IDF 與 Sentence Embeddings 的結果合併，再計算一次 Recall@3，看看混合搜尋是否真的改善結果。

不要預設 Hybrid Search 一定比較好；如果沒有改善，應該進一步檢查資料、查詢與模型。

## 今日總結

今天從傳統資訊檢索一路走到現代語意搜尋。

| **階段** | **技術** | **你學到的能力** |
|---|---|---|
| 1 | TF-IDF | 把文字轉換成可比較的特徵 |
| 2 | Cosine Similarity | 衡量文件向量的相似程度 |
| 3 | Sentence Embeddings | 將句子轉換成語意向量 |
| 4 | Dense Retrieval | 預先計算文件向量並快速搜尋 |
| 5 | Hybrid Search | 結合關鍵字與語意檢索 |
| 6 | Reranking | 對少量候選文件重新排序 |
| 7 | Retrieval Evaluation | 使用 Recall@K 等指標評估品質 |

請記住三個核心觀念：

**TF-IDF 擅長利用文字特徵，但不真正理解語意。**

**Sentence Embeddings 能改善不同措辭之間的檢索，但不保證理解所有專業術語、數值與否定句。**

**正式的 AI Agent 檢索系統，需要結構化條件、文字搜尋、語意檢索與可追溯的來源資訊共同運作。**

#### 延伸閱讀

scikit-learn TF-IDF 官方文件

Sentence Transformers 官方使用指南

Sentence-BERT 原始論文，2019 年

FAISS 官方 GitHub Repository

Qwen3-Embedding-0.6B 官方模型卡

### 下一課 #09：從檢索走向 RAG——讓 LLM 根據文件回答問題

下一課將建立在今天的檢索系統上，實作最小可行的 RAG（Retrieval-Augmented Generation）流程：

**文件載入 → Chunking → Embedding → Retrieval → Prompt Construction → LLM 回答與來源引用。**

我們會進一步探討 Chunk Size、Overlap、Top-K、檢索品質，以及如何避免 LLM 根據不完整的文件內容自行補出答案，並使用 Python 建立一個能逐步整合至 AI Agent 的原型。
