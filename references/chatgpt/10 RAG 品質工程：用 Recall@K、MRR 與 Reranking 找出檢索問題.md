
每日 Python AI 程式設計課程 #10
RAG 品質工程：用 Recall@K、MRR 與 Reranking 找出檢索問題
NLP / LLM
中階
約 25–30 分鐘
2026 年 10 月 27 日 · 延續第 9 課的 RAG 實作
上一課，我們完成了基本的 RAG Pipeline：文件切分、Embedding、向量檢索，以及透過 Ollama 呼叫 LLM 產生回答。
今天要解決一個更接近真實工程的問題：
為什麼 RAG 明明找到了文件，LLM 卻仍然回答錯誤？
可能是檢索結果漏掉關鍵證據、正確文件排名太後面、Top-K 包含太多無關資訊，也可能是生成模型沒有忠實使用檢索內容。
今天先不換更大的 LLM，而是用 Python 建立一套可以量測檢索品質的評估程式。
本課學習目標
	•	實作 Precision@K、Recall@K 與 MRR。  
	•	建立一組有標準答案的 RAG 評估資料。  
	•	比較 Top-K 從 1、3 到 5 時的檢索品質。  
	•	理解 Bi-Encoder 與 Cross-Encoder Reranker 的差異。  
	•	將檢索評估連結到半導體設備維護與 PHM 系統。  

Part 1｜先理解：怎樣才算檢索成功？
假設使用者詢問：
ETCH-01 的振動 RMS 上升後，工程師發現什麼問題？
知識庫有以下文件片段：
文件 ID|內容|是否相關|
EVT-104-A|ETCH-01 發生振動 RMS 上升事件|是|
EVT-104-B|發現感測器支架鬆動，重新固定後 RMS 恢復|是|
EVT-117-A|ETCH-03 聯軸器鬆動|否|
SOP-002-A|軸承故障的常見特徵|部分情境相關，但不是本次事件的直接證據|
如果檢索結果的順序是：
Rank 1  EVT-117-A    錯誤設備
Rank 2  SOP-002-A    一般診斷知識
Rank 3  EVT-104-B    正確的維護紀錄
Rank 4  EVT-104-A    正確的異常事件
即使正確文件已經被找到，當系統只取 Top-2 時，LLM 仍然看不到真正的歷史處理結果。
這就是為什麼不能只看向量相似度，還需要評估排名品質。
Part 2｜三個必須會用的指標
1. Precision@K：取回的內容有多精準？
\[ P@K=\frac{\text{Top-K 中相關文件數}}{K} \]
適合觀察檢索結果中有多少是有用的內容。

2. Recall@K：重要證據有沒有找到？
\[ R@K=\frac{\text{Top-K 中相關文件數}}{\text{所有已標記的相關文件數}} \]
適合衡量 LLM 是否有機會看到回答問題所需的證據。

3. MRR：第一個正確結果排第幾名？
\[ RR@K= \begin{cases} 1/r, & \text{第一個相關結果在第 }r\text{ 名}\\ 0, & \text{Top-K 沒有相關結果} \end{cases} \]
\[ MRR@K=\frac{1}{N}\sum_{i=1}^{N}RR_i@K \]
特別適合 FAQ、故障碼查詢，以及使用者主要依賴第一筆結果的搜尋介面。
舉例來說，假設一個問題有兩份相關文件，而系統的 Top-3 是：
1. 不相關文件
2. 相關文件 A
3. 相關文件 B
那麼：
	•	Precision@3 = 2/3  
	•	Recall@3 = 2/2 = 1.0  
	•	RR@3 = 1/2 = 0.5  
這三個指標回答的是不同問題。對需要將多個片段送入 LLM 的 RAG，Recall@K 通常很重要；對只顯示第一筆搜尋結果的系統，MRR 可能更有代表性。

Qdrant


Part 3｜建立可重複執行的評估程式
這一課會使用與上一課相同的多語言 Embedding 模型，但將資料和評估程式整理成一個獨立檔案。
3.1 安裝環境
需要 Python 3.10 以上版本，以及以下套件：
python -m pip install -U sentence-transformers numpy
建立 lesson10_rag_eval.py。
3.2 建立測試知識庫與標準答案
評估不能只準備問題，還需要人工確認哪些文件才是真正相關的證據。這些標註就是 Ground Truth。
# lesson10_rag_eval.pyimport numpy as npfrom sentence_transformers import SentenceTransformer# 教學用模擬資料，不是真實設備維護紀錄。corpus = [    {        "id": "SOP-001-A",        "text": (            "當設備振動 RMS 連續三個採樣視窗超過警戒值時，"            "系統應建立異常事件並通知設備工程師。"        ),    },    {        "id": "SOP-001-B",        "text": (            "工程師應確認感測器固定狀態與資料品質，"            "再比對 RMS、Peak Frequency 與歷史基線。"        ),    },    {        "id": "SOP-001-C",        "text": (            "若振動異常持續，應依現場安全程序安排檢查，"            "不可只根據單一模型分數判定軸承損壞。"        ),    },    {        "id": "SOP-002-A",        "text": (            "軸承故障的常見線索包括振動趨勢升高、"            "特定頻帶能量增加與異音。"        ),    },

執行：
python lesson10_rag_eval.py
第一次執行會下載 Embedding 模型，需要網路連線。
如何看輸出？
程式會先列出每個問題的 Top-3 文件 ID，再列出 K=1、3、5 的整體指標。
分數會依實際模型版本與檢索排序而定，因此不應預先假設固定結果。
你應該觀察：
	•	增加 K 後，Recall@K 是否提高？  
	•	Precision@K 是否下降？  
	•	正確文件是否經常排在第 3 名以後？  
	•	哪一類問題最容易找錯文件？  
這就是一個最小可用的離線檢索評估框架。

Part 4｜如何解讀實驗結果？
假設某次測試出現以下現象。以下數值僅為示意，不是前述程式的實測結果。
Top-K 的品質與上下文成本
示意數據：Recall 通常隨 K 增加而提高，但傳入 LLM 的文件數與成本也增加。
unknown.png �
■ Recall@K
■ Precision@K

這種情況代表：
	•	K=1：第一筆通常很相關，但可能漏掉必要的第二份證據。  
	•	K=3：可以看到更多證據，通常是值得測試的起點。  
	•	K=5：找到更多相關內容，但也可能帶入較多雜訊。  
Recall 通常不會因為增加 K 而下降，但 Precision 不保證一定單調下降，實際結果仍取決於排名與資料分布。
不要直接把 Top-K 設得越大越好。 正確做法是根據測試集找出品質、延遲與上下文成本之間的平衡點。

Part 5｜進階方法：加入 Reranker
如果正確文件已經出現在 Top-5，卻經常排在最後面，可以考慮 Reranking。
兩階段檢索架構
第一階段：Bi-Encoder
快速計算問題與文件的向量相似度

取回候選文件 Top-20
優先確保正確文件有被找到

第二階段：Cross-Encoder Reranker
將問題與每份候選文件一起輸入模型，重新計算相關性

重新排序 Top-3 或 Top-5，再交給 LLM
Bi-Encoder 分別計算問題與文件的向量，適合快速搜尋大量資料。Cross-Encoder 則同時讀取問題與候選文件，能更細緻地評估兩者關係，但計算成本較高。因此，先檢索候選集合，再進行重排序，是常見的工程設計。

Sentence Transformers documentation

可選實作：多語言 BGE Reranker
截至 2026 年 10 月 27 日，BAAI/bge-reranker-v2-m3 的官方模型卡仍提供可用的多語言 Cross-Encoder 推論範例。官方資料列出的模型規模約為 568M 參數，權重約 2.27 GB，部署前應評估記憶體與推論資源。

Hugging Face+1

安裝：
python -m pip install -U FlagEmbedding
以下程式可接在上面的 retrieve() 後面，作為獨立的進階測試：
from FlagEmbedding import FlagReranker# 首次執行需要下載模型。# CPU 可以測試，但大量候選文件會比較慢。reranker = FlagReranker(    "BAAI/bge-reranker-v2-m3",    use_fp16=False,)def rerank(query: str, candidates: list[dict]) -> list[dict]:    """重新排序已經檢索到的候選文件。"""    if not candidates:        return []    pairs = [        [query, candidate["text"]]        for candidate in candidates    ]    scores = reranker.compute_score(        pairs,        normalize=False,    )    # 將 Reranker 分數與原始文件一起排序。    reranked = []    for candidate, score in zip(candidates, scores):        item = candidate.copy()        item["rerank_score"] = float(score)        reranked.append(item)    return sorted(

使用方式：
query = "ETCH-01 振動 RMS 上升的原因與處理結果是什麼？"candidates = retrieve(query, top_k=5)results = rerank(query, candidates)for rank, item in enumerate(results, start=1):    print(rank, item["id"], item["rerank_score"])

注意：Reranker 只能重新排列已經取回的候選文件。如果第一階段完全漏掉正確紀錄，第二階段通常也無法補救。因此，應同時評估第一階段的 Recall 與重排序後的 MRR，而不是只看最終結果。

Part 6｜從傳統指標進入現代 RAG 評估
目前的 Python 程式只評估「有沒有找到正確文件」與「排名是否合理」，尚未檢查 LLM 生成的答案。
完整的 RAG 品質評估至少需要三個層次：
層次|核心問題|可用方法|
Retrieval|有沒有找到必要證據？|Recall@K、MRR、NDCG|
Context|傳給 LLM 的內容是否相關、完整？|Context Precision、Context Recall|
Generation|回答是否有根據、是否正確？|Faithfulness、Answer Relevancy、Factual Correctness|
Ragas 官方文件("https://docs.ragas.io/en/latest/concepts/metrics/available_metrics/?utm_source=chatgpt.com") 列出了 RAG 與 Agent 工作流程的多種評估指標。部分指標會使用 LLM 作為評審，因此需要額外的推論成本，也可能受到評審模型判斷偏差影響。

Ragas

Established methods、Production tools 與 Research 的差異
	•	成熟方法： Precision@K、Recall@K、MRR，以及人工標註的固定測試集。它們適合建立基準，並且容易整合進 CI 測試。  
	•	可用工具： Sentence Transformers、BGE Reranker、Ragas。這些工具可直接用於原型與正式系統，但仍需要針對你的資料、資源與品質目標進行驗證。  
	•	研究與進階評估： LLM-as-a-Judge、自動化評審與 Agentic Evaluation。它們能協助處理複雜的語意品質問題，但不能當成絕對正確的標準答案。  

Part 7｜實際專案：Edge AI / PHM 如何使用這些指標？
想像你的 Edge AI Platform 已經整合設備感測資料、健康分數與維護紀錄。
當健康分數低於警戒門檻時，系統自動整理過去 24 小時的特徵與歷史案例，並提供維護建議。
你可以將今天的評估方式整合成以下流程：
1. 建立固定的維護問答測試集
每個問題都標註正確的設備 ID、事件紀錄與 SOP 來源。

2. 評估檢索品質
量測 Recall@5、MRR，確認正確設備的維護紀錄是否能被找到。

3. 加入安全與來源驗證
確認引用內容與實際來源一致，避免把其他設備的故障原因套用到目前設備。

4. 納入 CI Regression Tests
更換 Embedding 模型、Chunking 策略或 Reranker 後，重新執行固定測試集，檢查品質是否退步。
工業應用還有一個特別重要的問題：沒有找到相關文件，不等於設備沒有故障。
如果使用者查詢的設備或日期沒有對應紀錄，系統應該將其視為證據不足的情境，而不是把空的檢索結果直接解讀為正常狀態。安全相關的維修決策仍應遵循正式 SOP 與人員確認流程。

Part 8｜今日練習
20–30 分鐘實作清單
執行評估程式
記錄 K=1、3、5 的 Precision、Recall 與 MRR。
找出一個失敗案例
查看排名前 3 的文件，判斷是語意檢索錯誤、設備混淆，還是標註不完整。
實作一個改善方案
嘗試 BGE Reranker，或調整 Top-K，重新比較相同測試集。
完成 0/3 項
進階挑戰：加入無答案問題
測試以下問題：
ETCH-99 在 2026 年 10 月 20 日更換軸承後，振動 RMS 降低了多少？
目前的教學資料沒有這筆紀錄。
請注意：這類問題沒有已知的相關文件，因此不適合直接拿來計算一般 Recall@K。你應該另外測試系統是否能拒絕無證據的回答，並將「找不到證據」與「找到證據但回答錯誤」分開統計。
建議解答方向：
	1	建立獨立的無答案測試案例。  
	2	記錄是否存在符合設備 ID 與日期的來源。  
	3	若沒有足夠證據，讓系統回報無法確認，而不是推測 RMS 數值。  
	4	將這項測試納入後續回歸測試。  

延伸閱讀：官方文件與模型資源
Sentence Transformers Joins Hugging Face: What This Means for NLP Innovation | Joshua Berkowitz("https://images.openai.com/static-rsc-4/7JZmbhJy8A60WgAKT3zBMMamE2KM3Al3tgIEkPb9eXHdYpSbN1QPibd-oWxqDTtSRcpK729KBENiY4wTAnanUoFaA6bSJBEOYsBAgZCRctJGqlarFUiby0pfpqK6edu8hzTSwlAPIbP89ufeU9vwRyDNU-1BTy2MQWmmxtc0aE4?purpose=inline")



Sentence Transformers — Retrieve & Re-Rank
官方教學說明 Bi-Encoder、語意檢索與 Cross-Encoder 的兩階段架構。
閱讀官方文件("https://www.sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html?utm_source=chatgpt.com") ·

Sentence Transformers documentation


bge-reranker-v2-m3 | AI Model Details("https://images.openai.com/static-rsc-4/J20uvgmq9rdu6ahCyGZaYvZDhZziqpVnLqTCROLFzLZ58gQzNW2uEOp5oEAvefs2smYM7VhBm6044Uz7YtIzkCqgBDod3wvcqTbao7QXfMv4sVMLPCdOTdwQZXKAHUa_o-f4O2SEGvKpXBOS1NIoyRznWxGk1fazxvuI8cGNVFM?purpose=inline")



BAAI/bge-reranker-v2-m3
多語言重排序模型，適合進一步測試繁體中文與技術文件檢索。
官方模型卡("https://huggingface.co/BAAI/bge-reranker-v2-m3?utm_source=chatgpt.com") ·

Hugging Face


Qdrant Logo PNG Vector (SVG) Free Download("https://images.openai.com/static-rsc-4/Ais5_PO1Q56lnD04G32Sa9OvzjljEw3O6tdYc-8PMK7p_5K9QpkMAg5Pmk0uI4UzILesmZm2eR-gVp2kGg1yvxjYFlu6fPcQk4i5V2hvE2OTpew59H-VjVlQKDxKl4VKyLCWREm2VDQxsKr2Pb4spxLXKRRt6ijY6juSYnsWlu4?purpose=inline")



Qdrant — Measuring Retrieval Relevance
檢索指標選擇與評估策略；官方文件於 2026 年 10 月仍有近期更新。
閱讀官方文件("https://qdrant.tech/documentation/search-evaluation/retrieval-relevance/?utm_source=chatgpt.com") ·

Qdrant


RAG Evaluation - ihower's Notes("https://images.openai.com/static-rsc-4/jYcTZiUWeREkwqYhkzEgQKhEyFKT3YiFcCQPNFiBaRzRPZQbtsQZyNCAbHm68C6NLigFjR1DY91mf9gmvq_RwFYV2PGiORCkz2lHla4jw8Ur3AqIzdLq9h0QXxaYuNwhuXWsGyCKUrJcCt594ztujdlAPwUFfwKTF5LTShQrzdI?purpose=inline")



Ragas — RAG 與 Agent 評估
進一步評估 Faithfulness、Context Precision、Context Recall 等品質指標。
官方指標文件("https://docs.ragas.io/en/latest/concepts/metrics/available_metrics/?utm_source=chatgpt.com") ·

Ragas

下一課 #11：Hybrid Search——結合關鍵字與語意搜尋
下一課將從今天的評估結果出發，實作 BM25 + Dense Retrieval + Reciprocal Rank Fusion（RRF）。
我們會特別處理半導體文件中常見的設備 ID、警報代碼、英文縮寫與中文維護描述，理解為什麼純向量搜尋有時會漏掉最重要的精確資訊，以及如何用可測量的方式改善整體檢索品質。
