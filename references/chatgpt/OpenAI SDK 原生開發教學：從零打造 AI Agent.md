OpenAI SDK 原生開發教學：從零打造 AI Agent
這項工作要求的核心，不是單純會呼叫 OpenAI API，也不是會使用 LangChain，而是要證明你具備以下能力：
不依賴 LangChain、CrewAI 等高度封裝框架，只使用 OpenAI SDK 與 Python，就能獨立設計、開發、維護一套可以自主執行任務的 AI Agent。
我會以實際工作所需的技術能力來教學，從基礎 API、Function Calling、Tools、Context Window 管理，一直到完整 Agent 專案。
一、先理解企業要求的五大能力
LNM3bWg5j2OpSBQNBibkrn8jYYn6ReZVMXMrXj3MhSWM4lbg547TYrjs49W6w6A8yO6AEiNEpwQ4kbQrbU4MYTjRSay0xnvRzHHBedjEb0ziWmPHdjAcAkKL5ssI1cRb61bpBKTnMGVM3FDYQ540Mb462peNXxL_ajMxfGZm4Hg.jpg �

 

1. OpenAI SDK 原生開發
能直接操作 API、Messages、Responses、模型參數與錯誤處理。

ghHvUtORqqgZFLPBhaVmatbhucnxZmZPsNFjWMiBLVdBlHE3UP8ipRozc87tJejLRBYt36V7B0pCg9CWVVe-f58JwMVLtUwSUMqA5EBMDHCI-t07zF0NjaV5B_GHZINI2ztSeBSIYST1LpgU5Xj1cYCmaK_7iXSWahsorn_tZlc.jpg �

 

2. Function Calling / Tools
讓 AI 能呼叫 Python 函式、查詢資料庫、使用外部 API。

UkX0q3d_WCRwvk7XHpzOKNINAeQrKa9nOdy125n0sOYkgYC1PhpGk7zcms9W7oZfziIRoJ8TUGbq_RyFcD3DJgE74ozkj_lQ1s166DBQGSzb3PXWl0nvL5FfEv_rAaqxKPAwPX-4AAo8sxyJ-ekslFB8bLGcyfDVrM3jRfwgtMk.jpg �

 

3. Context Window 管理
控制對話歷史、Token 數量、摘要、記憶與上下文長度。

EVrGoF6agUghWP49R5Lxez9AdhS0uv5PtF93q69kpLyLEt7l2X_zk3C2oOwOsGYQN9fXiNzmtAFEO2oRNTESLm6HLMuxievkl6XIK-S3xSgtxLmIYnbe9kAf93CpKOwrM1_pvIBGuu9wZB8oXSFlmSjloZ5m4zBkHTPcG64RFCo.jpg �

 

4. Agent Loop 架構
能讓 AI 自行判斷是否需要工具，執行工具後再繼續推理。

q8tvL_CM_YWXjprHROBplWdbvxCJQVGudh74GHuiQ4771cFlMZZnH-KbKfEWajqwqzJf8YyuDmN5kN2ffqb9dhbOt-kuP6mCfEn2t2AJclsf2Epej5ic4TXk3FRzmOubdDE190yqVIua-fc4lNm1gQ16rs7zVDMckKOClmTy1kg.jpg �

 

5. 生產環境能力
錯誤處理、安全控制、Logging、Token 成本與測試。
這五項都要會，才算真正具備原生 AI Agent 開發能力。
二、技術學習地圖
建議依照以下順序學習：
階段|學習內容|預期成果|
1|Python + OpenAI SDK|能呼叫模型|
2|Responses API|能管理模型輸入與輸出|
3|Function Calling|能讓 AI 呼叫函式|
4|Tools Orchestration|能串接多種工具|
5|Agent Loop|能完成多步驟任務|
6|Context Management|能管理長對話|
7|Memory|能儲存長期記憶|
8|Production|能部署完整 Agent|

建議使用 Python 進行實作。
三、第一階段：掌握 OpenAI SDK
1. 安裝開發環境
建立專案：

bash
mkdir openai-agent
cd openai-agent

python -m venv .venv
pip install --upgrade openai python-dotenv
專案目錄：

text
openai-agent/
├── .env
├── main.py
├── agent.py
├── tools.py
├── memory.py
└── requirements.txt
設定 API Key：
.env

env
OPENAI_API_KEY=你的_API_KEY
注意：不要將 API Key 寫死在程式碼，也不要提交到 GitHub。
2. 第一次呼叫 OpenAI API
main.py

python
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI()

response = client.responses.create(
    model="gpt-6-astra",
    instructions="你是一位專業的 Python AI 助理。",
    input="請解釋什麼是 AI Agent。"
)

print(response.output_text)
執行：

bash
python main.py
3. 你必須理解的核心概念
概念|說明|
Client|建立與 OpenAI API 的連線|
Model|指定使用哪個模型|
Input|傳送給模型的內容|
Instructions|設定模型的行為規則|
Response|接收模型輸出|
Output Text|取得文字回答|
Tools|提供模型外部功能|
Previous Response ID|延續前一次對話|

重要觀念：
不要只會寫：

python
response = client.responses.create(...)
你必須理解：
	•	輸入資料如何傳送？ 
	•	模型如何產生輸出？ 
	•	如何判斷輸出是文字還是工具呼叫？ 
	•	如何將工具執行結果交回模型？ 
	•	如何延續對話？ 
	•	如何控制 Token 與 API 成本？ 
官方文件：Responses API 官方說明 。

四、第二階段：精通 Function Calling / Tools
這是整份工作要求中最重要的技術之一。
1. 先理解 Function Calling 是什麼
假設使用者問：
「請幫我計算 150 × 250。」
一般 LLM 會直接回答。
但如果你希望 AI 可以呼叫自己的 Python 函式，就需要 Function Calling。
架構如下：
52Xx7CLPFSNPB2hSXEh87MNhLHumjGv9tu1ipk6n6OubYxRiP6FCquDBM9Q83kI2ORsS_5EXLrAC81JO1UYfmaKlCuR4Mdx6yaW5b9bdUvGLdCEfG2Vhn-G3RLoVOgth9N3zWk5tgHCDYkli_8RldwhnNQjxM2NZrTsHbvpjTdo.jpg �

 


運作流程：
	1	使用者提出問題。 
	2	OpenAI 模型判斷是否需要呼叫工具。 
	3	模型回傳 Function Call。 
	4	Python 程式解析函式名稱及參數。 
	5	Python 執行函式。 
	6	將執行結果回傳給 OpenAI。 
	7	模型根據結果產生最終答案。 
最重要的觀念：模型不會直接執行你的 Python 函式。
模型只是提出工具呼叫要求，真正執行函式的是你的應用程式。
2. 建立第一個 Tool
tools.py

python
def calculate(a: float, b: float, operation: str):
    if operation == "add":
        return a + b

    elif operation == "subtract":
        return a - b

    elif operation == "multiply":
        return a * b

    elif operation == "divide":
        if b == 0:
            raise ValueError("不能除以零")
        return a / b

    raise ValueError("不支援的運算")
3. 定義 Function Schema
這是讓模型知道有哪些工具可以使用的關鍵。

python
tools = [
    {
        "type": "function",
        "name": "calculate",
        "description": "執行基本數學運算",
        "parameters": {
            "type": "object",
            "properties": {
                "a": {
                    "type": "number"
                },
                "b": {
                    "type": "number"
                },
                "operation": {
                    "type": "string",
                    "enum": [
                        "add",
                        "subtract",
                        "multiply",
                        "divide"
                    ]
                }
            },
            "required": [
                "a",
                "b",
                "operation"
            ],
            "additionalProperties": False
        },
        "strict": True
    }
]
這裡有幾個一定要懂的重點：
	•	name：工具名稱。 
	•	description：告訴模型工具用途。 
	•	parameters：定義函式輸入格式。 
	•	required：哪些參數必須提供。 
	•	enum：限制可接受的參數值。 
	•	strict：要求工具參數符合指定 Schema。 
這就是 JSON Schema 在 AI Agent 中的實際應用。
4. 實際執行 Function Calling
以下是一個可以運作的核心範例：
agent.py

python
import json

from openai import OpenAI
from tools import calculate

client = OpenAI()

MODEL = "gpt-6-astra"

tools = [
    {
        "type": "function",
        "name": "calculate",
        "description": "執行基本數學運算",
        "parameters": {
            "type": "object",
            "properties": {
                "a": {"type": "number"},
                "b": {"type": "number"},
                "operation": {
                    "type": "string",
                    "enum": [
                        "add",
                        "subtract",
                        "multiply",
                        "divide"
                    ]
                }
            },
            "required": [
                "a",
                "b",
                "operation"
            ],
            "additionalProperties": False
        },
        "strict": True
    }
]

tool_registry = {
    "calculate": calculate
}


def run_agent(user_input):

    response = client.responses.create(
        model=MODEL,
        instructions="你是一個可以使用工具的 AI 助理。",
        input=user_input,
        tools=tools
    )

    for item in response.output:

        if item.type != "function_call":
            continue

        name = item.name

        if name not in tool_registry:
            raise ValueError("未知工具")

        arguments = json.loads(item.arguments)

        result = tool_registry[name](**arguments)

        response = client.responses.create(
            model=MODEL,
            instructions="根據工具執行結果回答使用者。",
            tools=tools,
            input=[
                *response.output,
                {
                    "type": "function_call_output",
                    "call_id": item.call_id,
                    "output": json.dumps(result)
                }
            ]
        )

    return response.output_text


if __name__ == "__main__":
    answer = run_agent("請計算 150 乘以 250")
    print(answer)
這是一個入門版的單次工具呼叫範例。正式 Agent 還需要處理多個工具呼叫、錯誤回傳、工具呼叫循環及執行次數限制。
5. 進階：理解多工具呼叫
假設你要建立一個企業 AI 助理，它有三種工具：
Tool|功能|
search_customer|查詢客戶資料|
get_order_status|查詢訂單狀態|
create_ticket|建立客服工單|

模型可能需要依序執行：

text
使用者：
幫我查詢王先生的訂單，
如果延遲，請建立客服工單。

        ↓

AI Agent
        ↓
search_customer()
        ↓
get_order_status()
        ↓
判斷是否延遲
        ↓
create_ticket()
        ↓
整理結果回覆使用者
這就是真正的 Tool Orchestration。
你需要掌握的關鍵技術：
	•	Tool Registry：管理可用工具。 
	•	JSON Parsing：解析模型參數。 
	•	Tool Dispatch：根據工具名稱分派函式。 
	•	Tool Result：回傳工具執行結果。 
	•	Error Handling：處理工具失敗。 
	•	Multi-step Execution：多步驟工具執行。 
官方文件：Function Calling 官方教學 。

五、第三階段：精通 Agent Loop
這是從「會使用 API」進階到「會開發 AI Agent」的分水嶺。
1. 什麼是 Agent Loop？
一般 API 呼叫：

text
User → OpenAI → Answer
AI Agent：

text
User
  ↓
OpenAI Model
  ↓
需要工具嗎？
  ├── 否 → 回覆使用者
  │
  └── 是
       ↓
     Tool Call
       ↓
     Python 執行
       ↓
     Tool Output
       ↓
     OpenAI Model
       ↓
     需要其他工具嗎？
       ├── 是 → 繼續執行
       └── 否 → 最終回答
這個循環就是 Agent Loop。
2. 自己實作通用 Agent Loop
以下是更接近工作實務的版本：

python
import json
from openai import OpenAI

client = OpenAI()

MODEL = "gpt-6-astra"

MAX_STEPS = 8

TOOLS = [
    {
        "type": "function",
        "name": "calculate",
        "description": "計算數學運算",
        "parameters": {
            "type": "object",
            "properties": {
                "a": {"type": "number"},
                "b": {"type": "number"}
            },
            "required": ["a", "b"],
            "additionalProperties": False
        },
        "strict": True
    }
]


def calculate(a, b):
    return a * b


REGISTRY = {
    "calculate": calculate
}


def run_agent(user_input):

    history = [
        {
            "role": "user",
            "content": user_input
        }
    ]

    for step in range(MAX_STEPS):

        response = client.responses.create(
            model=MODEL,
            input=history,
            tools=TOOLS
        )

        history.extend(response.output)

        calls = [
            item for item in response.output
            if item.type == "function_call"
        ]

        if not calls:
            return response.output_text

        for call in calls:

            if call.name not in REGISTRY:
                result = {"error": "Unknown tool"}

            else:
                try:
                    args = json.loads(call.arguments)
                    result = REGISTRY[call.name](**args)

                except Exception as e:
                    result = {"error": str(e)}

            history.append({
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": json.dumps(result)
            })

    raise RuntimeError("Agent 超過最大執行次數")
這段程式最重要的不是計算功能，而是理解：
	•	AI 可以連續呼叫工具。 
	•	每次工具執行結果都要回傳。 
	•	模型可以根據結果決定下一步。 
	•	不能無限制執行，必須設置 MAX_STEPS。 
	•	必須保留正確的對話及工具呼叫紀錄。 
這就是原生 Agent 開發的核心能力。

六、第四階段：Context Window 管理（非常重要）
這是企業特別點名的能力，也是很多只會串接 API 的工程師不熟悉的地方。
1. 什麼是 Context Window？
Context Window 是模型單次請求能處理的上下文 Token 容量。
例如：
假設 Agent 與使用者已經對話 100 次：

text
User: 我叫 Alex
AI: 你好 Alex

User: 我在台北工作
AI: 了解

User: 我負責 Python 開發
AI: 很好

...

User: 我剛才說我負責什麼？
如果你沒有正確管理對話歷史，就可能發生：
	•	Token 數量過大。 
	•	API 成本不斷增加。 
	•	超過模型 Context Window。 
	•	舊資訊被截斷。 
	•	工具執行紀錄遺失。 
	•	AI 忘記重要的使用者資訊。 
2. Context Window 的組成
可以將一次請求的 Token 預算理解成：
Context Window
Input Tokens
	•	System Instructions 
	•	User Messages 
	•	Conversation History 
	•	Tool Definitions 
	•	Tool Outputs 
Output Tokens
	•	Model Response 
	•	Reasoning Tokens（依模型及設定而定） 
實際 Token 計算依模型、請求設定與 API 規格而定。
工程師必須知道：Context Window 不等於單純的聊天紀錄長度。
3. 方法一：限制對話歷史
最簡單的方法是保留最近幾輪對話。

python
MAX_MESSAGES = 20

def trim_history(history):

    if len(history) > MAX_MESSAGES:
        history = history[-MAX_MESSAGES:]

    return history
但這種方法有缺點：
假設很早之前使用者說：
「我的公司名稱是 ABC。」
如果直接刪除舊對話，AI 就可能忘記公司名稱。
所以不能只靠刪除歷史紀錄。
4. 方法二：Conversation Summary
這是非常重要的技術。
將長期對話濃縮成摘要，保留重要資訊。
例如：
原始對話：

text
我叫 Alex。
我在台北工作。
我是一名 Python 工程師。
我負責開發內部 ERP 系統。
我目前正在開發 AI Agent。
濃縮後：

text
User Profile:
- Name: Alex
- Location: Taipei
- Role: Python Engineer
- Project: Internal ERP and AI Agent
實作：

python
def summarize_history(history):

    response = client.responses.create(
        model=MODEL,
        instructions="""
        將對話整理成精簡的長期摘要。
        保留重要事實、偏好、任務進度。
        不要捏造資訊。
        """,
        input=str(history)
    )

    return response.output_text
正式系統應該將摘要與原始對話分開保存，並定期更新。
5. 方法三：Long-term Memory
這是更進階的架構。
不要將所有歷史紀錄都塞進 Context Window。
可以將資料分成三層：
Short-term Memory
短期記憶
最近幾輪對話、目前任務、工具執行狀態。
Long-term Memory
長期記憶
使用者偏好、歷史任務、重要背景資訊。
可使用 PostgreSQL、SQLite 或其他資料庫儲存。
Knowledge Memory
知識記憶
公司文件、PDF、產品資料、技術文件。
可使用向量資料庫及 RAG 檢索相關資訊。
6. 方法四：Token Budget Management
實際開發時，你應該為每次請求預留 Token 預算。
例如，假設某個模型的 Context Window 是 128K Token，可以自行設計：
項目|預算範例|
System Instructions|4K|
Tool Definitions|4K|
Conversation History|20K|
Retrieved Knowledge|30K|
Tool Outputs|10K|
Output / Reasoning 預留|20K|
安全緩衝|40K|
合計|128K|

這只是架構規劃範例，不是 OpenAI 的固定限制。
你必須知道如何使用 Tokenizer 估算 Token，也要考慮模型的實際限制。
7. 方法五：Context Compaction
當對話過長時，可以使用 OpenAI Responses API 的 Compaction 功能。
它可以協助將既有上下文壓縮成較精簡的表示，避免每次都攜帶完整的歷史資料。
官方 API 也提供：

python
client.responses.compact(...)
要特別注意：Compaction 不等於完整的永久記憶系統。重要的業務資料仍應該獨立保存。
官方文件：
	•	Conversation State ("https://developers.openai.com/api/docs/guides/conversation-state?utm_source=chatgpt.com") 
	•	Responses API（包含 Compact）  

七、第五階段：打造真正的企業級 AI Agent
學會以上技術後，就可以整合成一個完整專案。
我建議你做一個：
rwzcKG_QMw1JUj5gfDCXg6oyHa65CRgMyMMNZccJYX2aAi41iM7_PAnLD3bNtuTPBXr3FrkAXvtlnVfN7oB1VPU2nelmEPvLoIOKEWMFchKu5hENdR557AgoFgDbOWwA23HwS1AskAbJPWoef2jKaoFFid7ZD-aLay-P93qCgKk.jpg �

 


專案：企業智慧客服 AI Agent
使用者需求：
「幫我查詢訂單，如果訂單延遲超過三天，請幫我建立客服工單。」
系統能力：
	•	理解自然語言。 
	•	查詢客戶資料。 
	•	查詢訂單狀態。 
	•	判斷是否延遲。 
	•	建立客服工單。 
	•	記錄執行過程。 
	•	保留使用者對話記憶。 
專案架構

text
Enterprise-AI-Agent/
│
├── main.py
│
├── agent/
│   ├── agent_loop.py
│   ├── tool_registry.py
│   ├── context_manager.py
│   └── memory_manager.py
│
├── tools/
│   ├── customer.py
│   ├── order.py
│   └── ticket.py
│
├── database/
│   ├── db.py
│   └── models.py
│
├── config/
│   └── settings.py
│
└── tests/
    ├── test_agent.py
    └── test_tools.py
各模組負責什麼？
模組|工作內容|
agent_loop.py|控制 AI 推理及工具呼叫循環|
tool_registry.py|管理所有工具|
context_manager.py|控制上下文長度|
memory_manager.py|儲存長期記憶|
customer.py|查詢客戶|
order.py|查詢訂單|
ticket.py|建立工單|
db.py|管理資料庫|

企業級開發還必須注意的事情
這幾點非常容易在面試時被問到：
	1	Tool Security：不能讓模型任意執行未授權的函式。 
	2	Input Validation：工具參數必須經過驗證。 
	3	Permission Control：使用者只能查詢有權限的資料。 
	4	Human Approval：建立工單、退款、刪除資料等操作，視風險要求人工確認。 
	5	Error Handling：API Timeout、Rate Limit、工具失敗都要處理。 
	6	Logging：記錄每次 Tool Call、執行時間及錯誤。 
	7	Cost Control：追蹤 Input Tokens、Output Tokens 與 API 成本。 
	8	Loop Control：限制最大工具呼叫次數，避免無限循環。 
這些才是能否將 Agent 從 Demo 做成實際企業應用的關鍵。
八、建議的 30 天實戰學習計畫
如果目標是達到工作要求，我建議不要只看教學影片，而是每天寫程式。
		第 1～5 天：OpenAI SDK 基礎
	•	安裝 Python SDK 
	•	Responses API 
	•	Instructions、Input、Output 
	•	API Key 與錯誤處理 
		驗收：完成 AI Chatbot 第 6～10 天：Function Calling
	•	JSON Schema 
	•	Strict Mode 
	•	Function Calling 
	•	Tool Registry 
	•	多工具呼叫 
		驗收：完成計算機 Agent 第 11～15 天：Agent Architecture
	•	Agent Loop 
	•	Tool Orchestration 
	•	Multi-step Tasks 
	•	Retry / Error Handling 
	•	執行次數限制 
		驗收：完成多工具 Agent 第 16～20 天：Context Management
	•	Context Window 
	•	Token Counting 
	•	Conversation History 
	•	Summary 
	•	Short-term / Long-term Memory 
		驗收：完成長對話記憶系統 第 21～25 天：資料庫及企業應用
	•	SQLite / PostgreSQL 
	•	RAG 
	•	API Integration 
	•	權限管理 
	•	Logging 
		驗收：完成企業資料查詢 Agent 第 26～30 天：完整專案
	•	整合所有功能 
	•	單元測試 
	•	API 成本控制 
	•	部署 
	•	撰寫技術文件 
		驗收：完成企業 AI Agent 專案
九、你必須熟悉的 OpenAI 官方資源
以下都是建議直接閱讀的官方文件：
技術|官方資源|
SDK|OpenAI Python SDK ("https://github.com/openai/openai-python?utm_source=chatgpt.com")|
Responses API|Responses API ("https://developers.openai.com/api/reference/responses/overview?utm_source=chatgpt.com")|
Function Calling|Function Calling ("https://developers.openai.com/api/docs/guides/function-calling?utm_source=chatgpt.com")|
Conversation State|Context 管理 |
API Reference|Python API Reference ("https://developers.openai.com/api/reference/python/resources/responses?utm_source=chatgpt.com")|

建議先掌握 Responses API。這是目前 OpenAI 推薦的模型互動介面，可以使用原生 Function Calling、內建工具及對話狀態管理。

十、開始測驗：確認你是否真的理解
我建議採取實戰教學模式：每一章先教觀念，再寫程式，最後用題目測驗。
OpenAI SDK 基礎能力測驗
4 題
1. Function Calling 中，真正執行 Python 函式的是誰？

OpenAI 模型

你的 Python 應用程式

JSON Schema

Tokenizer

2. 當模型回傳 function_call 時，下一步應該做什麼？

直接把 arguments 顯示給使用者

結束 Agent

執行對應工具，再回傳 function_call_output

重新建立 API Key

3. 當對話歷史超過 Context Window，哪一種做法比較完整？

永久刪除所有歷史

只保留最後一句話

結合摘要、重要記憶、Token 預算及 Compaction

增加 Python 記憶體

4. 為什麼 Agent Loop 必須設置最大執行次數？

降低 Python 版本

避免工具呼叫無限循環及成本失控

讓模型不能回答問題

減少 JSON 欄位

我最推薦的學習方式：
不要急著學 LangChain，也不要一開始就使用 Agent Framework。
先用 OpenAI SDK 原生完成一套具備以下能力的系統：
	•	自己寫 Agent Loop。 
	•	自己定義 Function Schema。 
	•	自己管理 Tool Registry。 
	•	自己控制 Context Window。 
	•	自己實作 Memory。 
	•	自己處理 API Error 與 Token 成本。 
當你能從零完成這些事情，就真正掌握了這項工作要求的核心技術。
