
每日 Python AI 程式設計課程 #03
NLP Fundamentals · 2026 年 10 月 19 日
自然語言處理入門：從 Tokenization、TF-IDF 到文字分類器
今天開始第三個主題：Natural Language Processing（NLP，自然語言處理）。
前兩堂課，我們分別學會將影像轉成數值矩陣，以及使用 FFT 分析訊號的頻率。今天要解決另一個問題：
電腦不會像人一樣直接理解一句話，那麼我們要如何把文字轉成數學特徵，讓程式能夠分類、搜尋與分析文字？
今天會從不需要大型語言模型的傳統 NLP 開始，實作一個能自動分類設備維修紀錄的 Python 程式，再進一步理解 Transformer 與 LLM 的差異。
預計學習時間：25 分鐘
Python 3.10+ · scikit-learn · 不需要 GPU 或下載大型模型

本堂課的學習目標
	•	理解 Tokenization 與 Bag of Words。  
	•	推導 TF-IDF 的核心概念。  
	•	使用 Logistic Regression 訓練文字分類器。  
	•	理解傳統 NLP、Transformer Embeddings 與 LLM 的適用情境。  
	•	將文字分類應用於設備維護、錯誤日誌與 AI Agent。  
Part 1. 電腦如何讀懂文字？
1.1 第一個步驟：Tokenization
假設我們收到一筆設備異常紀錄：
The vibration sensor reports abnormal RMS values.
對人類而言，這句話描述了振動感測器回報異常的 RMS 數值。
但對程式而言，這首先只是一串字元。
我們可以把它拆成多個 Token（詞元）：
The
vibration
sensor
reports
abnormal
RMS
values
這個過程稱為 Tokenization（詞元切分）。
在傳統英文 NLP 中，Token 通常是單字或標點符號；在現代語言模型中，Token 也可能是子詞、字元片段，甚至是其他模型定義的特殊符號。
例如，現代模型的 Tokenizer 可能將一個不常見的單字拆成多個子詞，而不是把整個單字當成一個 Token。
Hugging Face 的官方文件說明，Tokenizer 不僅負責切分文字，也會將 Token 轉換成模型可使用的整數 ID，並依模型需求加入特殊 Token。
favicons.png �
Hugging Face
+1

1.2 用 Python 實際觀察
先不依賴任何 NLP 套件，直接用 Python 的字串處理功能：
text = "The vibration sensor reports abnormal RMS values."tokens = text.lower().replace(".", "").split()print(tokens)

輸出：
['the', 'vibration', 'sensor', 'reports',
 'abnormal', 'rms', 'values']
這只是最簡單的切分方式，不是完整的英文 Tokenizer。
例如，can't、high-frequency、標點符號與多種語言的處理，都可能需要更完整的規則。
Part 2. Bag of Words：把文字變成數字
電腦需要數值，才能使用傳統機器學習演算法。因此，下一步是將文字轉成特徵向量。
假設我們有三筆紀錄：
	•	Document A：sensor detects vibration  
	•	Document B：sensor detects heat  
	•	Document C：network detects timeout  
建立詞彙表：
\[ V=[\text{sensor},\text{vibration},\text{heat}, \text{network},\text{timeout}] \]
每個詞彙對應向量中的一個位置。
Document A 就可以表示為：
\[ \mathbf{x}_A=[1,1,0,0,0] \]
Document B：
\[ \mathbf{x}_B=[1,0,1,0,0] \]
Document C：
\[ \mathbf{x}_C=[0,0,0,1,1] \]
這種方法稱為 Bag of Words（詞袋模型）。
它忽略了原本的語序，主要關注每個詞出現多少次。
使用 scikit-learn 實作
安裝套件：
python -m pip install scikit-learn
程式碼：
from sklearn.feature_extraction.text import CountVectorizerdocuments = [    "sensor detects vibration",    "sensor detects heat",    "network detects timeout",]vectorizer = CountVectorizer()X = vectorizer.fit_transform(documents)print("Vocabulary:")print(vectorizer.get_feature_names_out())print("\nFeature matrix:")print(X.toarray())

預期輸出：
Vocabulary:
['detects' 'heat' 'network' 'sensor' 'timeout' 'vibration']

Feature matrix:
[[1 0 0 1 0 1]
 [1 1 0 1 0 0]
 [1 0 1 0 1 0]]
CountVectorizer 會自動建立詞彙表，並把每份文件轉成詞頻向量。它通常使用稀疏矩陣儲存結果，避免為大量不存在的詞彙浪費記憶體。
1__#$!@%!#__favicons.png �
scikit-learn 1.5.2 documentation
+1

Bag of Words 有什麼限制？
例如：
The machine is working.
The machine is not working.
兩句話只差一個 not，意思卻完全不同。
Bag of Words 不會自然理解這種語意關係。雖然它能保留 not 這個詞的特徵，但它不知道否定詞會如何改變整句話的含義。
此外，單純的詞袋模型也難以辨識同義詞，例如 machine failure 與 equipment breakdown。
這就是後續 TF-IDF、N-grams、Word Embeddings 與 Transformer 出現的原因之一。
Part 3. TF-IDF：找出更有辨識力的詞
假設一份維修報告中，每篇紀錄都出現 the、system 或 error，這些詞未必能有效區分不同的故障類型。
反過來說，bearing、MQTT、timeout 可能更有助於辨識某些問題。
TF-IDF 的目的，就是降低在許多文件中都很常見的詞的權重，並提高對特定文件比較有辨識力的詞的相對權重。
TF-IDF 是兩個概念的組合：
	•	TF（Term Frequency）： 詞在目前文件中出現的頻率。  
	•	IDF（Inverse Document Frequency）： 詞在整個文件集合中的稀有程度。  
一種常見的平滑 IDF 定義為：
\[ \operatorname{IDF}(t)= \log\left(\frac{1+N}{1+\operatorname{df}(t)}\right)+1 \]
其中：
	•	\(N\)：文件總數。  
	•	\(\operatorname{df}(t)\)：至少包含詞 \(t\) 的文件數量。  
最後：
\[ \operatorname{TFIDF}(t,d) = \operatorname{TF}(t,d)\times\operatorname{IDF}(t) \]
這是概念上的簡化介紹。實際的 TfidfVectorizer 還會依設定進行正規化等處理。
用程式觀察 TF-IDF
from sklearn.feature_extraction.text import TfidfVectorizerdocuments = [    "bearing vibration abnormal",    "bearing vibration high",    "network connection timeout",]vectorizer = TfidfVectorizer()X = vectorizer.fit_transform(documents)terms = vectorizer.get_feature_names_out()for row_index, document in enumerate(documents):    print(f"\nDocument: {document}")    row = X.getrow(row_index)    for col_index, value in zip(row.indices, row.data):        print(f"{terms[col_index]:15s} {value:.3f}")

這段程式會顯示每份文件中各個詞的 TF-IDF 權重。
你應該觀察到：bearing 與 vibration 因為出現在多份文件中，其辨識力可能低於只出現在特定文件的詞。不過，權重也受到詞頻與向量正規化影響，不能只憑單一數值就斷定詞的重要性。
官方參考：scikit-learn TfidfVectorizer 文件("https://scikit-learn.org/1.7/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html?utm_source=chatgpt.com")。
1__#$!@%!#__favicons.png �
scikit-learn 1.7.2 documentation

Part 4. 實戰：建立設備維護紀錄分類器
現在將前面的概念整合成一個小型 NLP 專案。
我們希望根據維護紀錄，自動分類成三種問題：

sensor — 感測器／振動問題
例如 vibration、bearing、RMS、FFT、sensor drift

network — 網路連線問題
例如 MQTT、connection、latency、packet loss

software — 軟體錯誤
例如 Python exception、API error、dependency、configuration
我們會使用：
	1	TfidfVectorizer：文字轉數值特徵。  
	2	LogisticRegression：根據特徵預測類別。  
	3	Pipeline：將前處理與模型串成同一個流程。  
	4	train_test_split：保留部分資料作為測試集。  
完整 Python 程式碼
將以下內容儲存為 lesson03_nlp_classifier.py。
"""Lesson 03: NLP text classificationClassify industrial maintenance tickets into:    - sensor    - network    - softwarePython 3.10+Install:    python -m pip install scikit-learn"""from sklearn.feature_extraction.text import TfidfVectorizerfrom sklearn.linear_model import LogisticRegressionfrom sklearn.metrics import classification_reportfrom sklearn.model_selection import train_test_splitfrom sklearn.pipeline import Pipeline# 1. 建立教學用資料集# 注意：這些是合成範例，不是真實設備資料。data = {    "sensor": [        "The vibration sensor reports abnormal RMS values",        "Accelerometer readings show a sudden vibration spike",        "Motor bearing produces a strong high frequency signal",        "Sensor temperature exceeds the normal operating range",        "FFT analysis reveals a new frequency peak",        "Pressure sensor values drift during machine operation",        "Acoustic signal contains repeated mechanical impacts",        "Vibration amplitude increased after spindle startup",        "High frequency vibration appears near the bearing",        "The sensor signal contains irregular samples",    ],    "network": [        "MQTT messages are not arriving at the broker",

執行方式
python lesson03_nlp_classifier.py
不需要下載外部資料，也不需要 GPU。
預期輸出
程式會顯示：
	•	三種類別的 precision、recall、F1-score。  
	•	三筆新維護紀錄的預測類別。  
	•	詞彙表大小，以及訓練與測試樣本數。  
因為這是只有 30 筆合成資料的小型教學資料集，測試結果可能隨資料內容與切分方式而變動。不要把這個測試分數當成真實工業系統的預期準確率。
這個 Pipeline 為什麼重要？
我們沒有手動為每個詞指定權重，也不需要自行撰寫分類規則。
Raw Text
   |
   v
TF-IDF Vectorizer
   |
   v
Sparse Feature Vectors
   |
   v
Logistic Regression
   |
   v
Predicted Category
這是傳統機器學習專案中很常見的結構。
而且將 TfidfVectorizer 與分類器包在同一個 Pipeline 裡，可以確保 TF-IDF 的詞彙表與 IDF 權重只從訓練資料學習，避免測試資料資訊洩漏進訓練流程。
這個做法比先對全部資料執行 fit_transform() 再切分更正確。
Part 5. 進階方法：從 TF-IDF 到 Transformer
TF-IDF 是很好的起點，但它不擅長直接理解同義詞、上下文或長距離語意關係。
接下來的 NLP 學習可以分成三個層次。
Level 1 — 傳統 NLP

今天實作
TF-IDF + Logistic Regression
	•	優點：快速、成本低、容易解釋。  
	•	適合：分類規則相對穩定、標註資料有限、需要低延遲的文字分類。  
	•	限制：缺乏深層語意理解。  
工程成熟度：成熟，可在適當評估與監控下用於正式環境。
Level 2 — Transformer Embeddings
將文字轉成語意向量
例如 Sentence Transformers 可以將句子轉成向量，再使用相似度計算找出語意接近的文字。
	•	適合：語意搜尋、相似工單查找、文件檢索、RAG。  
	•	優點：可以找到措辭不同但意思相近的句子。  
	•	限制：模型選擇、語言能力、向量維度與推論成本都需要評估。  
官方專案：Sentence Transformers GitHub("https://github.com/huggingface/sentence-transformers?utm_source=chatgpt.com")。
2__#$!@%!#__favicons.png �
GitHub
+1

Level 3 — LLM 與上下文理解
利用大型語言模型理解、摘要與結構化抽取
例如從維護紀錄抽取：
{
  "asset": "Motor A",
  "symptom": "High vibration",
  "severity": "high",
  "recommended_action": "Inspect bearing"
}
	•	適合：非結構化紀錄整理、複雜問答、維護建議草稿。  
	•	限制：可能產生錯誤內容，需驗證輸出、控制權限及處理敏感資料。  
工程上可以使用成熟的模型與推論工具，但不能把模型能夠執行等同於已通過生產環境驗證。
延伸程式：使用預訓練 Embedding 搜尋相似工單
安裝：
python -m pip install -U sentence-transformers
第一次執行時，需要下載模型；這比前面的 TF-IDF 範例更耗時，也需要額外的記憶體。
from sentence_transformers import SentenceTransformer# 第一次執行會下載預訓練模型model = SentenceTransformer(    "sentence-transformers/all-MiniLM-L6-v2")tickets = [    "The motor has abnormal vibration near the bearing",    "The MQTT client cannot connect to the broker",    "The API service crashes after deployment",    "The equipment shows unusual mechanical oscillation",]# 將句子轉成向量embeddings = model.encode(    tickets,    normalize_embeddings=True,)query = "Machine vibration has increased"query_embedding = model.encode(    [query],    normalize_embeddings=True,)# 向量內積：因為已正規化，所以等於 cosine similarityscores = embeddings @ query_embedding[0]for index in scores.argsort()[::-1]:    print(f"{scores[index]:.3f} | {tickets[index]}")

預期結果是把與機械振動語意較接近的工單排在前面，但實際分數與排序仍取決於模型、資料與查詢內容，不能假設一定符合預期。
all-MiniLM-L6-v2 是 Sentence Transformers 專案提供的預訓練句向量模型，官方文件示範了如何將句子編碼成向量並計算相似度。
2__#$!@%!#__favicons.png �
GitHub
+1

選擇原則： 若只需要穩定分類，先建立 TF-IDF baseline；若需要語意搜尋，再評估 Embeddings；若需要綜合多份資料、生成摘要或回答問題，才進一步評估 LLM 與 RAG。
Part 6. 中文 NLP 有什麼不同？
今天的分類器使用英文範例，因為 TfidfVectorizer 的預設切詞方式比較適合以空白分隔單字的語言。
中文文字通常沒有相同的空白分詞習慣。
例如：
設備振動異常，請檢查軸承。
如果直接使用預設的英文式 Tokenizer，整句中文可能被當成一個長詞，而不是分割成有意義的詞語。
處理中文時，可以考慮：
	•	使用 jieba 等中文斷詞工具。  
	•	使用支援中文的預訓練 Tokenizer。  
	•	對特定任務測試字元 N-grams。  
例如使用字元 N-grams：
from sklearn.feature_extraction.text import TfidfVectorizerdocuments = [    "設備振動異常",    "設備溫度過高",    "網路連線失敗",]vectorizer = TfidfVectorizer(    analyzer="char",    ngram_range=(2, 4),)X = vectorizer.fit_transform(documents)print("Feature shape:", X.shape)print(vectorizer.get_feature_names_out()[:20])

這會建立由二至四個連續字元構成的特徵。它不需要先做中文斷詞，但可能產生大量重疊特徵，也不會自動理解完整語意，因此應依資料規模與任務評估效果。
Part 7. 與 Edge AI、PHM 及 AI Agent 的連結
今天的分類器可以延伸成設備維護系統中的一個小型服務。
資料來源
設備日誌、維修工單、警報訊息
NLP 前處理
清理文字、Tokenization、TF-IDF 或 Embeddings
文字分類／語意檢索
故障分類、相似工單搜尋、事件歸類
Agent 或維護工作流程
整理證據、產生建議、通知人員、等待人工確認
在實際專案中，可以讓振動分析模組提供 RMS、FFT 峰值及異常分數，再讓 NLP 模組處理維修紀錄。兩者結合後，便有機會建立同時利用數值訊號與文字紀錄的 PHM 系統。
但要注意，文字分類器不能只憑一段工單就決定設備是否故障。它應該作為輔助分類或檢索工具，並與感測器數據、設備狀態及經驗證的維護規則共同使用。
對 Edge AI 部署而言，TF-IDF 模型通常相對輕量；Transformer Embeddings 與 LLM 則需要額外評估延遲、記憶體、運算資源與資料隱私。
Part 8. 今日練習
請在完成程式後，嘗試以下兩個延伸任務。
練習 A：加入新的故障類別
在原始資料中增加一個 database 類別，包含 5–10 筆資料，例如資料庫連線失敗、查詢逾時及交易錯誤。重新訓練模型，觀察新的分類結果。
練習 B：比較單詞與雙詞特徵
將：
ngram_range=(1, 2)

改成：
ngram_range=(1, 1)

比較兩個版本在相同測試集上的 precision、recall 與 F1-score。
思考：connection timeout 這種雙詞特徵，為什麼可能比單獨的 connection 更有辨識力？
參考方向：
	•	新增類別後，訓練與測試資料都必須包含足夠的樣本。  
	•	保持相同的資料切分，才能較公平地比較兩種 N-gram 設定。  
	•	小型資料集的分數容易受到切分影響；正式評估應使用更多標註資料，並考慮交叉驗證。  
	•	不要在切分前對整份資料執行 fit_transform()，以免產生資料洩漏。  

今日總結
今天完成了從文字到機器學習的第一條完整流程：
\[ \text{Text} \rightarrow \text{Tokens} \rightarrow \text{TF-IDF} \rightarrow \text{Classifier} \rightarrow \text{Prediction} \]
請記住三個關鍵差異：
	1	Tokenization：決定文字如何切分及表示。  
	2	TF-IDF：把詞彙轉成能反映文件特徵的數值向量。  
	3	Embeddings：利用模型學習文字的向量表示，讓語意相似度可以被計算。  
今日參考資料
	•	scikit-learn：Working With Text Data("https://scikit-learn.org/1.3/tutorial/text_analytics/working_with_text_data.html?utm_source=chatgpt.com") — 從詞袋、TF-IDF 到文字分類的實作教學。 1__#$!@%!#__favicons.png �  scikit-learn 1.3.2 documentation     
	•	scikit-learn：TfidfVectorizer("https://scikit-learn.org/1.7/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html?utm_source=chatgpt.com") — TF-IDF 參數與特徵轉換。 1__#$!@%!#__favicons.png �  scikit-learn 1.7.2 documentation     
	•	Hugging Face：Tokenizer 文件("https://huggingface.co/docs/transformers/main_classes/tokenizer?utm_source=chatgpt.com") — 現代 Transformer Tokenizer 的編碼、特殊 Token 與輸入處理。 favicons.png �  Hugging Face     
	•	Sentence Transformers GitHub("https://github.com/huggingface/sentence-transformers?utm_source=chatgpt.com") — 句向量、語意搜尋與重新排序的實作。 2__#$!@%!#__favicons.png �  GitHub     
下一課：AI Agent 入門——從 LLM API、Structured Output 到 Tool Calling，親手建立第一個能呼叫 Python 工具的 Agent。
我們將從傳統的「輸入文字、輸出分類」進一步走向「理解任務、選擇工具、執行程式並整理結果」的 AI 系統。
