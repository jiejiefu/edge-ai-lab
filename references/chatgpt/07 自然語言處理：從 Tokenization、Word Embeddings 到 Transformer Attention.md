# 07 自然語言處理：從 Tokenization、Word Embeddings 到 Transformer Attention

## 每日 Python AI 程式設計課程 #07

### 自然語言處理：從 Tokenization、Word Embeddings 到 Transformer Attention

**日期：2026 年 10 月 23 日｜預計 25–30 分鐘｜Python 3.10+**

上一課，我們從原始音訊學到 STFT、Mel Spectrogram 與 Whisper。今天進入自然語言處理（Natural Language Processing, NLP），開始理解現代 LLM 的核心原理。

今天不只是呼叫模型 API，而是要自己寫程式，理解文字如何一步步轉換成模型能處理的數值。

完成今天的課程後，你應該能夠：

理解 Tokenization 為什麼不等於切割單字。

說明 Token ID 與 Word Embedding 的差異。

使用 NumPy 實作 Scaled Dot-Product Attention。

理解 Transformer 如何透過 Attention 建立上下文關係。

將這些觀念應用到設備維護紀錄分析與 AI Agent 系統。

## Part 1. LLM 如何理解文字？

先看一個工業場景。

假設系統收到兩筆設備紀錄：

紀錄 A：ETCH-01 的振動 RMS 持續上升，需要檢查軸承。

紀錄 B：ETCH-01 的振動 RMS 恢復正常，不需要檢查軸承。

兩筆紀錄有許多相同的詞彙，但意思卻不同。

如果我們只計算單字出現的次數，可能會認為這兩筆紀錄非常相似，卻忽略了「持續上升」與「恢復正常」的差別。

現代 NLP 模型需要處理三個核心問題：

**Tokenization：** 如何將文字轉換成離散的 Token。

**Embedding：** 如何將 Token 轉換成向量。

**Attention：** 如何根據上下文，決定應該關注哪些 Token。

整體流程如下：

原始文字

```
   |
   v
Tokenization
   |
   v
Token IDs
   |
   v
Token Embeddings
   |
   v
Positional Information
   |
   v
Self-Attention
   |
   v
Contextual Representations
   |
   v
```

分類、問答、摘要、文字生成

這是理解現代 Transformer architecture 的基本起點。

## Part 2. Tokenization：文字如何變成數字？

### 2.1 最簡單的方法：以空白切割

假設我們有一句英文：

```
text = "The machine vibration is increasing"tokens = text.split()print(tokens)
```

輸出：

```
['The', 'machine', 'vibration', 'is', 'increasing']
```

這種方法很直覺，但有幾個問題。

**問題一：標點符號。**

```
machine
machine,
machine.
```

如果沒有適當的前處理，這些字串可能被視為不同的 Token。

**問題二：未知詞彙。**

如果模型只記得 vibration，卻遇到 vibrational，應該怎麼辦？

**問題三：中文沒有空白分隔每個詞。**

例如：

設備振動異常需要檢查

單純使用 split()，整句就會被當成一個 Token。

這對需要分析中文的 NLP 系統並不理想。

### 2.2 進階方法：Subword Tokenization

現代 Transformer 模型常使用子詞切分方法，包括：

**BPE（Byte Pair Encoding）：** 透過學習常見片段的合併規則建立詞彙表。

**WordPiece：** 根據訓練資料中的統計特性學習子詞詞彙。

**Unigram：** 使用子詞詞彙與機率模型，選擇合適的切分方式。

這些方法能在詞彙表大小與文字表示能力之間取得折衷。

例如，某個模型可能把一個較少見的英文單字切成兩個子詞，而不是將整個單字視為未知詞。

實際如何切分，取決於該模型訓練時使用的 Tokenizer 與詞彙表，不能自行假設所有模型都會產生相同結果。Hugging Face

#### 動手實作：比較不同 Tokenization 方法

安裝環境只需要 NumPy：

```
python -m pip install numpy
```

建立 lesson07_nlp.py：

```
import re

def simple_tokenize(text: str) -> list[str]:
    """使用空白切割文字。"""
    return text.split()

def regex_tokenize(text: str) -> list[str]:
    """將英文單字、數字與標點符號分開。"""
    return re.findall(
        r"[A-Za-z]+|\d+(?:\.\d+)?|[^\w\s]",
        text,
    )

english = "Machine vibration is increasing!"

chinese = "設備振動異常，需要檢查。"

print("Simple tokenizer:")
print(simple_tokenize(english))

print("\nRegex tokenizer:")
print(regex_tokenize(english))

print("\nChinese with whitespace tokenizer:")
print(simple_tokenize(chinese))
```

預期輸出：

```
Simple tokenizer:
['Machine', 'vibration', 'is', 'increasing!']

Regex tokenizer:
['Machine', 'vibration', 'is', 'increasing', '!']

Chinese with whitespace tokenizer:
```

['設備振動異常，需要檢查。']

注意：這個 Regex Tokenizer 只是教學範例，不是真正的 BPE 或 WordPiece，也不適合直接用於正式中文 NLP。

它的目的是讓你理解：**Tokenization 的規則會影響模型看到的輸入。**

### 2.3 使用真正的預訓練 Tokenizer

實際專案中，通常直接使用與模型配套的 Tokenizer，而不是自行發明一套切分規則。

例如，使用 Hugging Face Transformers 的 AutoTokenizer。

官方文件：Tokenizer API。Hugging Face

安裝：

```
python -m pip install transformers
```

執行以下範例：

```
from transformers import AutoTokenizermodel_name = "Qwen/Qwen2.5-0.5B-Instruct"tokenizer = AutoTokenizer.from_pretrained(model_name)text = "設備振動異常，需要檢查軸承。"# Convert text into token IDs.encoded = tokenizer(    text,    add_special_tokens=True,)print("Token IDs:")print(encoded["input_ids"])print("\nTokens:")print(tokenizer.convert_ids_to_tokens(    encoded["input_ids"]))print("\nDecoded text:")print(tokenizer.decode(    encoded["input_ids"]))
```

第一次執行需要連線下載 Tokenizer 檔案。

這裡使用 Qwen2.5 的公開模型 Tokenizer 作為示範；它並不代表今天最新的 LLM，也不需要下載整個模型權重才能完成 Tokenization。

參考：Qwen2.5-0.5B-Instruct 模型頁面。

#### Token ID 是什麼？

假設 Tokenizer 產生：

設備 → 1052

振動 → 2087

異常 → 3160

以上數字只是示意，並非前述模型的實際 Token ID。

這些 ID 只是詞彙表中的索引，**數字本身沒有語意，也不能因為 3160 大於 1052，就認為「異常」比「設備」更重要。**

接下來，模型需要將這些離散索引轉換成向量。

## Part 3. Word Embeddings：從 Token ID 到向量

### 3.1 為什麼需要向量？

神經網路擅長處理數值，但 Token ID 只是類別索引。

假設有以下詞彙：

```
machine → 0
motor   → 1
bearing → 2
banana  → 3
```

直接把這些數字輸入模型，並不會讓模型自動理解 machine 與 motor 比 banana 更接近。

因此，我們需要 Embedding。

假設 Embedding Dimension 為 4：

\[ E \in \mathbb{R}^{V\times d} \]

其中：

\(V\)：詞彙表大小。

\(d\)：向量維度。

\(E\)：Embedding Matrix。

每個 Token ID 都可以用來查詢矩陣中的一列：

\[ \mathbf{e}_i=E[i] \]

例如：

\[ E= \begin{bmatrix} 0.2 & 0.1 & 0.7 & 0.4\\ 0.3 & 0.2 & 0.8 & 0.5\\ 0.9 & 0.1 & 0.2 & 0.6\\ 0.1 & 0.8 & 0.1 & 0.2 \end{bmatrix} \]

這代表四個 Token 各自有一個四維向量。

在真實模型中，Embedding 通常是透過訓練學習到的參數，而不是人工指定。

#### 重要觀念

Embedding 不是字典中預先寫好的語意定義。

模型會在訓練過程中調整向量，使其適合學習任務。

另外，現代 Transformer 中的 Token Embedding 只是模型輸入表示的一部分；經過多層 Attention 後，每個 Token 的表示還會根據上下文持續改變。

### 3.2 Python 實作：Embedding Lookup

```
import numpy as np# Reproducible random initialization.rng = np.random.default_rng(42)vocab = {    "machine": 0,    "motor": 1,    "bearing": 2,    "banana": 3,}embedding_dim = 4vocab_size = len(vocab)# A toy embedding matrix.# These random vectors do NOT contain learned semantics.embedding_matrix = rng.normal(    loc=0.0,    scale=0.1,    size=(vocab_size, embedding_dim),)tokens = ["machine", "motor", "bearing"]token_ids = np.array([    vocab[token]    for token in tokens])embeddings = embedding_matrix[token_ids]print("Token IDs:")print(token_ids)print("\nEmbedding shape:")
```

預期的形狀：

```
Token IDs:
[0 1 2]

Embedding shape:
(3, 4)
```

Embedding 的形狀是：

\[ (3,4) \]

代表三個 Token，每個 Token 對應一個四維向量。

**請特別注意：** 上述向量是隨機初始化的，因此不能用來判斷 machine 和 motor 是否具有相似語意。

如果要讓向量具有語意，需要透過適當的訓練目標與資料學習。

## Part 4. Transformer 的核心：Self-Attention

現在我們已經能將文字轉換成向量。

接下來是今天最重要的觀念。

假設我們有這句話：

The machine stopped because it overheated.

模型在處理 it 時，需要根據上下文判斷它指的是什麼。

Self-Attention 的概念是：讓序列中的每個 Token，根據相關性從其他 Token 的表示中取得資訊。

它不只是尋找相同的字，而是學習在不同上下文中應該關注哪些資訊。

### 4.1 Query、Key、Value 是什麼？

Self-Attention 會為每個 Token 的輸入向量產生三種表示：

**Query（Q）：** 目前的 Token 想尋找什麼資訊。

**Key（K）：** 每個 Token 提供什麼可供比對的特徵。

**Value（V）：** 每個 Token 實際提供的內容表示。

這是幫助理解的比喻；在真實模型中，Q、K、V 都是由可學習的線性投影產生。

數學上：

\[ Q=XW_Q \]\[ K=XW_K \]\[ V=XW_V \]

其中 \(X\) 是輸入向量矩陣，而 \(W_Q,W_K,W_V\) 是模型學習到的權重矩陣。

### 4.2 Scaled Dot-Product Attention

Attention 的核心公式是：

\[ \boxed{ \operatorname{Attention}(Q,K,V) = \operatorname{softmax} \left( \frac{QK^\top}{\sqrt{d_k}} \right)V } \]

我們拆開理解。

**第一步：計算相似程度**

\[ S=QK^\top \]

透過 Query 與 Key 的內積，計算各 Token 之間的注意力分數。

**第二步：縮放分數**

\[ S'=\frac{S}{\sqrt{d_k}} \]

當向量維度較大時，縮放有助於控制分數的尺度。

**第三步：轉換成權重**

\[ A=\operatorname{softmax}(S') \]

Softmax 會將每一列的分數轉換成總和為 1 的權重。

**第四步：加權整合資訊**

\[ O=AV \]

每個 Token 都會根據 Attention 權重，整合其他 Token 的 Value 向量。

這就是 Scaled Dot-Product Attention 的基本流程。它來自 2017 年發表的論文 Attention Is All You Need，也是現代 Transformer 的重要基礎。DOI

### 4.3 動手實作：使用 NumPy 寫出 Attention

這次不呼叫模型 API，而是自己實作公式。

```
import numpy as npdef softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:    """數值穩定的 Softmax。"""    x = x - np.max(x, axis=axis, keepdims=True)    exp_x = np.exp(x)    return exp_x / np.sum(        exp_x,        axis=axis,        keepdims=True,    )def scaled_dot_product_attention(    Q: np.ndarray,    K: np.ndarray,    V: np.ndarray,) -> tuple[np.ndarray, np.ndarray]:    """    Q: (sequence_length, key_dim)    K: (sequence_length, key_dim)    V: (sequence_length, value_dim)    Returns:        output: (sequence_length, value_dim)        attention_weights: (sequence_length, sequence_length)    """    key_dim = Q.shape[-1]    # Step 1: Similarity scores.    scores = Q @ K.T
```

執行後會得到：

一個 \(3\times3\) 的 Attention 權重矩陣。

一個 \(3\times2\) 的輸出矩陣。

每一列 Attention 權重的總和皆為 1。

也就是：

\[ A\in\mathbb{R}^{3\times3} \]\[ O\in\mathbb{R}^{3\times2} \]

#### 如何理解輸出？

假設第一個 Token 的 Attention 權重為：

\[ [0.3,\ 0.2,\ 0.5] \]

這代表在這次運算中，第一個 Token 的輸出會分別取用三個 Value 向量的 30%、20% 與 50%。

實際權重由 Q 與 K 的數值決定。

在真實 Transformer 中，Q、K、V 都是模型學習到的表示；它們並不是這裡手動指定的固定數值。

**這段程式的目的，是讓你理解 Attention 的運算方式，而不是建立一個真正能理解語言的 LLM。**

## Part 5. 從基本 Attention 走向現代 LLM

到目前為止，我們使用的是單層、單頭的簡化 Attention。

實際的 Transformer 還有幾個重要設計。

### 5.1 Positional Information：模型如何知道順序？

假設兩個句子分別是：

設備停止後，工程師重新啟動設備。

工程師重新啟動設備後，設備停止。

這兩句包含幾乎相同的詞彙，但事件順序不同。

Self-Attention 本身不會自動保留序列的先後順序，因此模型需要位置資訊。

一種經典做法是 Positional Encoding；現代模型也可能採用其他位置表示方法。

這使模型不只能處理 Token 的內容，也能利用它們在序列中的位置關係。

### 5.2 Multi-Head Attention：為什麼需要多個 Head？

單一 Attention Head 只使用一組 Q、K、V 投影。

Multi-Head Attention 則讓模型使用多組不同的投影，在不同表示子空間中計算 Attention。

直覺上，不同 Head 可以學習不同的關係，例如：

語法結構。

遠距離的文字關聯。

特定詞彙與上下文的關係。

不過，不能保證每個 Head 都會形成明確、獨立的人類語言學功能；實際行為需要透過模型分析驗證。

### 5.3 Causal Mask：為什麼 GPT 不能偷看未來？

在自回歸文字生成中，模型需要依照順序預測下一個 Token。

例如：

設備的振動正在 ______

模型應該根據前面的內容預測下一個 Token，而不能在訓練時直接讀取答案後面的內容。

因此，GPT 類模型通常使用 Causal Mask，限制每個位置只能關注允許的先前位置。

相較之下，BERT 類模型通常採用雙向上下文表示，能利用序列中兩側的資訊。

這兩種設計適合不同任務，不能單純認為其中一種一定比較好。

## Part 6. 進階工程實作：使用 PyTorch Attention API

前面我們用 NumPy 理解數學。

實際開發時，則可以使用 PyTorch 提供的 Attention 實作。

PyTorch 目前的 torch.nn.functional.scaled_dot_product_attention 能根據硬體與輸入條件，選擇可用的 Attention 實作，包括部分最佳化的 CUDA Kernel。PyTorch Docs

安裝：

```
python -m pip install torch
```

接著執行：

```
import torchimport torch.nn.functional as Ftorch.manual_seed(42)# Shape: (batch_size, num_heads, sequence_length, head_dim)batch_size = 1num_heads = 2sequence_length = 4head_dim = 8Q = torch.randn(    batch_size,    num_heads,    sequence_length,    head_dim,)K = torch.randn_like(Q)V = torch.randn_like(Q)output = F.scaled_dot_product_attention(    Q,    K,    V,    dropout_p=0.0,)print("Q shape:", Q.shape)print("Output shape:", output.shape)
```

預期輸出形狀：

```
Q shape: torch.Size([1, 2, 4, 8])
Output shape: torch.Size([1, 2, 4, 8])
```

這代表：

1 個 batch。

2 個 Attention Heads。

每個序列有 4 個 Token。

每個 Head 的向量維度為 8。

此範例使用的是一般雙向 Attention，沒有加入 Causal Mask。

如果要模擬自回歸生成，可使用：

```
output = F.scaled_dot_product_attention(    Q,    K,    V,    is_causal=True,    dropout_p=0.0,)

is_causal=True 會套用因果遮罩，讓每個位置不能關注未來位置。
```

這裡的張量維度是教學用設定，不是任何特定 LLM 的實際架構規格。

另外，PyTorch 的 Attention API 可能根據裝置與輸入條件採用不同 Kernel；不同後端的數值結果也可能存在微小差異。PyTorch Docs

官方參考：PyTorch Scaled Dot-Product Attention 文件。

## Part 7. 技術選型：哪些已成熟，哪些還需要評估？

理解原理後，還需要知道在真實專案中如何選擇工具。

| **技術** | **成熟度** | **適合的任務** | **工程注意事項** |
|---|---|---|---|
| Regex / Rule-based Tokenization | 成熟 | 格式固定的文字清理 | 規則容易忽略語言差異 |
| BPE / WordPiece / Unigram | 廣泛使用 | 預訓練 Transformer 的文字前處理 | 必須使用與模型配套的 Tokenizer |
| Word Embeddings | 成熟的基礎技術 | 文字表示、檢索與分類 | 隨機向量不等於學到語意 |
| Transformer Attention | 成熟的核心架構 | NLP、LLM、多模態模型 | 記憶體與運算成本需依序列長度評估 |
| FlashAttention 等最佳化方法 | 已有實用實作 | 加速特定 GPU Attention 工作負載 | 效能取決於硬體、資料型態與輸入形狀 |
| 最新 LLM 架構與研究方法 | 依技術而異 | 推理、生成、Agent、長上下文 | 需透過基準測試驗證品質、成本與延遲 |

這裡要區分兩件事：

**研究成果不等於生產環境可直接使用的方案。**

例如，Attention 的基本數學原理已經相當成熟；但某個新模型是否適合你的設備維護系統，仍然需要評估其繁體中文能力、上下文長度、推論延遲、記憶體需求及輸出可靠性。

## Part 8. 實際專案：將設備維護紀錄轉換成 AI Agent 的輸入

現在把今天學到的觀念連接到 Edge AI 與 PHM。

假設系統收集了以下設備事件：

```
events = [    "ETCH-01 振動 RMS 持續上升",    "ETCH-01 軸承溫度超過警戒值",    "ETCH-02 振動 RMS 維持正常",]
```

未來可以將這些紀錄交給 NLP 系統進行分類、語意檢索或摘要。

一種可行的架構是：

設備事件與維護紀錄

```
          |
          v
       Tokenizer
          |
          v
  Embedding / Transformer
          |
          v
  文字分類與語意表示
          |
          v
   檢索或摘要系統
          |
          v
       AI Agent
          |
          v
    查詢 PHM 工具
          |
          v
  數值分析與維護建議
```

這裡需要特別注意：

**LLM 的語言理解能力，不代表它能可靠地完成數值診斷。**

如果 Agent 要比較兩天的 RMS、計算異常比例或分析趨勢，應該將這些工作交給可測試的 Python 函式，而不是讓 LLM 憑文字直接估算。

例如：

```
def calculate_rms_change(    yesterday: float,    today: float,) -> float:    """計算 RMS 的相對變化百分比。"""    if yesterday <= 0:        raise ValueError(            "yesterday must be greater than zero"        )    return (        (today - yesterday)        / yesterday        * 100.0    )change = calculate_rms_change(    yesterday=0.20,    today=0.26,)print(f"RMS change: {change:.1f}%")
```

輸出：

```
RMS change: 30.0%
```

在正式系統中，應該由 Python 計算實際數值，再將結果交給 LLM 解釋；並且要同時檢查量測單位、取樣條件與設備運轉狀態。

這也是 AI Agent 工程中很重要的設計原則：

**讓 LLM 負責理解與規劃，讓程式負責可驗證的計算。**

## Part 9. 今日練習

今天的練習分成兩個難度。

### 練習 A：觀察 Attention 權重

在 NumPy 範例中，嘗試修改 Q 與 K 的數值。

例如：

```
Q = np.array([    [1.0, 0.0],    [1.0, 0.0],    [0.0, 1.0],])K = np.array([    [1.0, 0.0],    [0.0, 1.0],    [1.0, 1.0],])
```

重新執行 Attention。

請觀察：

哪些 Token 的權重變高？

為什麼改變 Q 會影響注意力分布？

為什麼即使使用相同的 V，輸出仍會改變？

**提示：** Attention 權重由 Q 與 K 決定，而輸出則是依照這些權重對 V 進行加權整合。

### 練習 B：理解 Tokenization 的代價

請將以下三筆文字交給你安裝的 Tokenizer：

```
sentences = [    "設備正常",    "設備振動異常，需要檢查軸承",    "設備振動異常，需要立即停止運轉",]
```

觀察每筆文字的 Token 數量：

```
for sentence in sentences:    encoded = tokenizer(        sentence,        add_special_tokens=True,    )    print(        f"Text: {sentence}\n"        f"Token count: {len(encoded['input_ids'])}\n"    )
```

思考：

字數增加時，Token 數量是否一定按相同比例增加？

為什麼 Token 數量會影響 LLM 的輸入成本與處理時間？

如果要處理大量設備紀錄，為什麼應該先測試 Tokenizer 的實際行為？

這個練習能幫助你建立一個很重要的工程直覺：**文字長度、Token 數量與模型運算成本彼此相關，但不是簡單的一對一關係。**

## 今日總結

今天我們建立了從文字到 Transformer 的完整概念鏈。

| **階段** | **技術** | **核心問題** |
|---|---|---|
| 1 | Tokenization | 文字如何切分成離散單位？ |
| 2 | Token IDs | 如何使用整數表示 Token？ |
| 3 | Embeddings | 如何將 Token 轉換成向量？ |
| 4 | Positional Information | 如何保留序列順序？ |
| 5 | Self-Attention | 如何根據上下文整合資訊？ |
| 6 | Multi-Head Attention | 如何從不同表示子空間學習關係？ |
| 7 | Causal Mask | 如何限制自回歸模型只能利用允許的上下文？ |

如果只記住三件事，就記住以下內容：

**Token ID 是索引，不是語意。**

**Embedding 是向量表示，語意能力來自適當的訓練。**

**Attention 透過可學習的 Q、K、V，根據上下文整合資訊。**

理解這三件事後，再學習 LLM 的 Prompt、RAG、Function Calling、Agent Planning 與 Memory，就能更清楚地理解它們各自解決的問題。

#### 延伸閱讀

Attention Is All You Need — 原始 Transformer 論文，2017 年

Hugging Face Tokenization Algorithms

Hugging Face Transformers 官方文件

Hugging Face Tokenizers GitHub Repository

PyTorch Scaled Dot-Product Attention 官方文件

### 下一課 #08：文字分類與語意檢索——從 TF-IDF、Cosine Similarity 到 Sentence Embeddings

下一課會進一步回答一個實際問題：

**如何讓系統從數千筆設備維護紀錄中，找到與目前異常最相關的歷史事件？**

我們將從傳統的 TF-IDF 與 Cosine Similarity 開始，再進階到 Sentence Embeddings、語意搜尋，以及它們如何成為 RAG 和 AI Agent 的基礎。
