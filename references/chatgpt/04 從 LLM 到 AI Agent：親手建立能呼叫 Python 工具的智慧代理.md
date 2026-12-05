# 04 從 LLM 到 AI Agent：親手建立能呼叫 Python 工具的智慧代理

## 每日 Python AI 程式設計課程 #04

2026 年 10 月 20 日 · AI Agent & LLM · 約 25–30 分鐘

### 從 LLM 到 AI Agent：親手建立能呼叫 Python 工具的智慧代理

前面三堂課，我們依序接觸了影像處理、音訊訊號分析，以及 NLP 文字分類。今天正式進入 AI Agent。

今天的核心問題是：

如果 LLM 不只回答問題，還能自行選擇 Python 函式、取得真實計算結果，再根據結果完成任務，該如何設計這個系統？

我們會使用 Ollama 和 Python，建立一個能查詢設備狀態、計算風險分數、整理維護建議的 Agent。整個範例在本機執行，不需要付費 API，也不需要 GPU 才能開始。

今日實作目標

LLM 負責決定怎麼做，Python 負責真正執行。

完成課程後，你將能夠：

分辨一般 LLM、Tool Calling 與 AI Agent。

定義 Python 工具並讓 LLM 選擇呼叫。

實作多輪工具呼叫迴圈。

加入輸入驗證、錯誤處理與執行上限。

理解如何將這個架構延伸到 Edge AI、PHM 與遊戲 Agent。

### Part 1. 什麼是 AI Agent？

#### 1.1 一般 LLM 與 Agent 的差異

假設你詢問模型：

請比較 ETCH-01 與 CMP-02 的設備狀態，計算風險分數並提出維護建議。

一般 LLM 只能根據它收到的上下文產生回答。如果沒有設備資料，它可能猜測數值，或只是描述一般性的維護方法。

但 Agent 可以擁有實際可用的工具。

一般 LLM

使用者問題

LLM

文字回答

具備工具的 Agent

使用者問題

LLM：決定使用哪個工具

Python 執行工具

回傳實際結果給 LLM

整合結果並回答

這裡有個重要觀念：LLM 並不是直接執行 Python。

LLM 產生的是結構化的工具呼叫請求，例如：

```
{
  "name": "get_asset_snapshot",
  "arguments": {
    "asset_id": "ETCH-01"
  }
}
```

接著，由我們寫好的 Python 程式檢查工具名稱與參數，才真正執行函式，並將結果送回模型。

這就是 Tool Calling（工具呼叫），也是許多 Agent 系統的核心機制。Ollama 已提供工具呼叫功能；官方在 2025 年 5 月 28 日的文件中說明了多種支援工具呼叫的模型與執行方式。

Ollama Blog

+1

#### 1.2 Agent 的核心迴圈

一般的 Agent 工作流程可以表示為：

```
        ┌────────────────────┐
        │ 使用者提出任務      │
        └─────────┬──────────┘
                  ▼
        ┌────────────────────┐
        │ LLM 選擇工具或回答  │◄──────────┐
        └─────────┬──────────┘           │
                  ▼                      │
        ┌────────────────────┐           │
        │ Python 執行工具     │           │
        └─────────┬──────────┘           │
                  ▼                      │
        ┌────────────────────┐           │
        │ 回傳工具執行結果    │───────────┘
        └────────────────────┘

        沒有下一個工具呼叫時 → 最終回答
```

實際系統還需要停止條件、例外處理、權限控制，以及必要時的人工確認。

### Part 2. 先寫工具，再讓 AI 使用工具

在引入 LLM 之前，先確認 Python 函式本身能正常運作。

今天會建立兩個唯讀工具：

get_asset_snapshot()：取得設備的感測器數值。

calculate_risk_score()：使用明確定義的公式計算示範風險分數。

我們使用合成資料，不會連接真實設備或執行任何維護操作。

#### 2.1 第一個工具：查詢設備狀態

```
ASSETS = {    "ETCH-01": {        "rms_mm_s": 4.8,        "temperature_c": 72.0,        "baseline_rms_mm_s": 2.2,    },    "CMP-02": {        "rms_mm_s": 2.4,        "temperature_c": 55.0,        "baseline_rms_mm_s": 2.0,    },}def normalize_asset_id(asset_id: str) -> str:    """Normalize an asset identifier."""    return (        asset_id.strip()        .upper()        .replace("_", "-")        .replace(" ", "-")    )def get_asset_snapshot(asset_id: str) -> str:    """Get sensor measurements for a known industrial asset.    Args:        asset_id: Asset ID, such as ETCH-01 or CMP-02.    """    asset_id = normalize_asset_id(asset_id)    if asset_id not in ASSETS:        return (            f"Error: unknown asset ID {asset_id}. "            f"Allowed IDs: {', '.join(ASSETS)}"
```

預期結果：

```
{'asset_id': 'ETCH-01',
 'rms_mm_s': 4.8,
 'temperature_c': 72.0,
 'baseline_rms_mm_s': 2.2}
```

這裡刻意將設備 ID 限制在已知清單內。未來即使 LLM 傳入錯誤的 ID，工具也不會任意讀取其他資源。

#### 2.2 第二個工具：計算風險分數

這裡使用一個教學用的示範公式：

\[ R=100\left(0.7r+0.3t\right) \]

其中：

\[ r=\min\left(\frac{\text{RMS}}{5},1\right) \]

\[ t=\min\left(\max\left(\frac{T-60}{40},0\right),1\right) \]

\(R\) 是 0–100 的示範風險分數，\(T\) 是攝氏溫度。這些係數與門檻只是為了教學而設定，不是經過驗證的設備故障模型，也不能直接用於實際維護決策。

```
def calculate_risk_score(asset_id: str) -> str:    """Calculate an illustrative risk score for a known asset.    Args:        asset_id: Asset ID, such as ETCH-01 or CMP-02.    """    asset_id = normalize_asset_id(asset_id)    if asset_id not in ASSETS:        return f"Error: unknown asset ID {asset_id}"    data = ASSETS[asset_id]    rms_component = min(data["rms_mm_s"] / 5.0, 1.0)    temperature_component = min(        max((data["temperature_c"] - 60.0) / 40.0, 0.0),        1.0,    )    score = round(        100 * (            0.7 * rms_component            + 0.3 * temperature_component        ),        1,    )    if score >= 70:        level = "high"    elif score >= 40:        level = "warning"    else:        level = "normal"    return str({
```

預期結果：

```
ETCH-01: risk_score = 76.2, risk_level = high
CMP-02:  risk_score = 33.6, risk_level = normal
```

這兩個函式都不需要 LLM，就能提供可重現的結果。這點很重要：數值計算交給 Python，語言理解與任務選擇才交給 LLM。

### Part 3. 讓 LLM 自行選擇工具

接下來進入真正的 Agent 實作。

#### 3.1 環境準備

需要安裝：

Python 3.10 或更新版本。

Ollama。

支援工具呼叫的本機模型。

Ollama 官方 Python 套件。

安裝套件：

```
python -m pip install -U ollama
```

下載模型並確認可以正常執行：

```
ollama pull qwen3.5:0.8b
ollama run qwen3.5:0.8b
```

Ollama 官方模型庫目前列有 Qwen3.5 系列及工具能力；官方 Python SDK 也提供直接將 Python 函式傳入 tools 的方式。模型的工具選擇品質會依大小、量化方式、提示詞與任務而異。

ollama.com

+2

如果你使用的模型無法穩定輸出工具呼叫，可以先改用 qwen3.5:2b 或其他經實際測試支援 Tool Calling 的模型。

#### 3.2 完整程式：建立第一個 Tool-Calling Agent

將以下程式儲存為 lesson04_agent.py。

```
"""Lesson 04: Local Python AI AgentRequires Python 3.10+ and a running Ollama server.Install:    python -m pip install -U ollamaPrepare model:    ollama pull qwen3.5:0.8bRun:    python lesson04_agent.py"""import jsonimport osfrom ollama import chatMODEL = os.getenv("OLLAMA_MODEL", "qwen3.5:0.8b")# --------------------------------------------------# 1. Synthetic industrial sensor data# --------------------------------------------------ASSETS = {    "ETCH-01": {        "rms_mm_s": 4.8,        "temperature_c": 72.0,        "baseline_rms_mm_s": 2.2,    },    "CMP-02": {        "rms_mm_s": 2.4,        "temperature_c": 55.0,        "baseline_rms_mm_s": 2.0,
```

#### 3.3 執行與觀察

執行：

```
python lesson04_agent.py
```

正常情況下，執行過程會顯示類似以下的工具呼叫紀錄：

```
[Tool call] get_asset_snapshot: {'asset_id': 'ETCH-01'}
[Tool result] {"asset_id": "ETCH-01", ...}

[Tool call] calculate_risk_score: {'asset_id': 'ETCH-01'}
[Tool result] {"asset_id": "ETCH-01", "risk_score": 76.2, ...}
```

模型可能先查詢一台設備，再查詢另一台；也可能在同一輪提出多個工具呼叫。因此，實際呼叫順序及輪數不一定相同。

最後，Agent 應整理兩台設備的 RMS、溫度、風險分數，並根據工具提供的資料提出建議。

注意： LLM 產生的文字不保證每次都正確。若模型未呼叫工具便直接回答，或傳入錯誤參數，應檢查工具呼叫紀錄、模型設定及提示詞，而不是相信輸出一定可靠。

### Part 4. 深入理解：Agent 的工程設計

#### 4.1 為什麼工具需要明確的型別與描述？

你可能注意到，工具函式有型別註記和 docstring：

```
def get_asset_snapshot(asset_id: str) -> str:    """Get sensor measurements for a known industrial asset."""
```

這些資訊有助於 SDK 建立工具的參數描述，讓模型知道：

工具能做什麼。

需要哪些參數。

參數的型別與意義。

哪些工具適合目前任務。

如果工具名稱、描述或參數不清楚，模型就可能選錯工具，或產生不正確的參數。

在實際專案中，工具應該設計得小而明確。例如：

get_sensor_history(asset_id, hours)

calculate_rms(asset_id, start_time, end_time)

search_maintenance_records(asset_id, keyword)

每個工具只負責一項可驗證的工作，比讓 LLM 自行撰寫任意程式碼並直接執行更容易測試與控制。

#### 4.2 為什麼需要 MAX_STEPS？

Agent 可能發生循環：

```
LLM → Tool A → LLM → Tool A → LLM → ...
```

因此，實際系統需要限制最大工具呼叫輪數，並設定：

每次模型呼叫的逾時時間。

工具執行的逾時時間。

最大 token 數與成本。

失敗重試次數。

工具參數驗證。

執行紀錄與追蹤。

今天的 MAX_STEPS = 5 是最基本的停止條件，不是完整的生產環境可靠性機制。

#### 4.3 Agent 不等於一定需要框架

對於兩三個工具，純 Python 迴圈通常就足夠。

當系統開始需要持久化狀態、複雜流程、人工審核、失敗恢復與多步驟協作時，再考慮使用 LangGraph 等框架。LangGraph 官方文件提供了更細緻的流程控制、狀態管理與工具執行設計。

GitHub

+1

| **方法** | **適合情境** | **主要代價** |
|---|---|---|
| 純 Python Tool Calling | 學習、小型 Agent、少量工具 | 需要自行管理迴圈與狀態 |
| LangChain Agent | 快速整合模型與工具 | 需要理解框架抽象及依賴 |
| LangGraph | 複雜流程、狀態持久化、人工介入 | 設計及維護成本較高 |

### Part 5. 從教學範例走向實際 AI 系統

現在這個 Agent 只使用合成數據和兩個唯讀工具，但架構可以延伸到更真實的工程問題。

Edge AI / PHM

讓工具讀取經驗證的感測器特徵、健康分數、設備狀態與歷史維護紀錄。LLM 負責整合證據，數值演算法則負責實際計算。

RAG 與知識檢索

新增搜尋工具，從維修手冊、SOP 或歷史工單找出相關證據，再由模型整理回答。

安全與人工審核

查詢資料可以自動化；寄信、修改設定或控制設備等具有副作用的操作，則應加入權限檢查與必要的人工核准。

#### 模型與工具的選擇原則

截至 2026 年 10 月，Ollama 官方模型庫已列出具備工具能力的 Qwen3.5 系列，但「支援工具呼叫」不代表每個模型都能可靠完成複雜任務。小模型適合低成本試驗，較複雜的工具選擇與多步驟規劃則需要以實際測試集評估。

ollama.com

+1

正式部署時，至少要測試：

正確工具選擇率。

參數格式正確率。

工具執行成功率。

最終答案是否忠實引用工具結果。

平均延遲、記憶體與運算成本。

面對錯誤輸入或惡意指令時的安全性。

這些指標比單純看模型回答得是否流暢，更能反映 Agent 是否適合工程應用。

### Part 6. 今日練習

請先完成基礎版本，再挑戰進階版本。

學習檢查清單

0/3

練習 A：加入第三台設備

在 ASSETS 新增 WIRE-03，加入 RMS、溫度與 baseline，確認兩個工具都能查詢新設備。

練習 B：讓 Agent 比較兩台設備

改寫使用者任務，要求 Agent 比較兩台設備的 RMS 與風險分數，並明確區分量測數據與示範風險分數。

練習 C：加入安全限制

測試不存在的設備 ID；確認工具回報錯誤，不會編造設備資料。

#### 進階思考題

假設你的 Agent 有十個工具，其中一個可以發送維護通知郵件，另一個可以修改設備參數。

你會採取哪些措施，避免模型因誤解指令而執行不應執行的操作？

建議從四個方向思考：

Allowlist： 只允許明確註冊的工具。

Validation： 驗證參數、型別與範圍。

Authorization： 根據使用者權限決定能否執行。

Human-in-the-loop： 高風險操作在執行前要求人工確認。

這些不是額外的裝飾，而是讓 Agent 能夠進入真實軟體系統的基本工程要求。

### 今日總結與參考資料

今天完成的核心架構是：

\[ \text{User Request} \rightarrow \text{LLM} \rightarrow \text{Tool Call} \rightarrow \text{Python Execution} \rightarrow \text{Tool Result} \rightarrow \text{Final Answer} \]

最重要的三個觀念：

LLM 負責理解任務與選擇工具，不應取代可靠的數值計算。

Python 負責執行工具，並驗證模型提供的參數。

Agent 的可靠性取決於整個系統，包括模型、工具、流程控制、監控與安全機制。

#### 延伸閱讀

Ollama 官方 Tool Calling 文件 — 工具呼叫與多輪執行。

Ollama Python SDK 官方範例 — Python 函式如何成為模型工具。

Qwen3.5 官方 Ollama 模型庫 — 模型系列、可用版本與工具能力。

LangGraph 官方 GitHub — 更複雜的 Agent 流程與狀態管理。

這套純 Python 的 Agent 迴圈也可以作為你先前本機 Ollama Agent 專案的基礎：把今天的設備查詢工具換成遊戲狀態、地圖資訊與導航工具，就能進一步研究 LLM 高階規劃與 Python 實際控制之間的分工。

下一課 #05：電腦視覺進階——從 OpenCV 影像前處理、輪廓偵測，到物件偵測模型與 Edge AI 部署。
