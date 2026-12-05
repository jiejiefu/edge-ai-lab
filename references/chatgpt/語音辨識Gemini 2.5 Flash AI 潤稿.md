你可以採用「Breeze-ASR-25 語音辨識 → Gemini 2.5 Flash AI 潤稿 → 輸出繁體中文」的兩階段架構。

我會建議不要讓 Gemini 重新辨識語音，而是讓它專門負責：

1. 修正 Breeze-ASR-25 辨識後的錯字及不自然用詞。
2. 根據台灣人的口語習慣調整文字。
3. 自動補上逗號、句號、問號及適當的段落。
4. 去除「嗯、呃、那個」等沒有意義的口頭禪。
5. 保留原本說話者的意思，不擅自增加內容。
6. 一律以台灣繁體中文（zh-TW）輸出。

整體流程：

語音輸入

WAV / MP3 / 麥克風錄音

Breeze-ASR-25

第一階段語音轉文字 Speech-to-Text

保留原始辨識結果

Google Gemini 2.5 Flash

第二階段錯字修正、台灣口語潤飾、標點斷句

最終繁體中文逐字稿

自然、通順、正確斷句

## 1. 安裝 Python 套件

Gemini 建議使用 Google 官方新版 Python SDK：`google-genai`，而不是舊版 `google-generativeai`。

Google APIs

+1

bash

```bash
pip install -U google-genai python-dotenv
```

到 Google AI Studio 取得 Gemini API Key：

[Google AI Studio – API Key](<https://aistudio.google.com/apikey?utm_source=chatgpt.com>)

建立專案目錄：

text

```text
speech_project/
│
├── .env
├── main.py
├── gemini_polish.py
└── output/
    ├── asr_raw.txt
    └── transcript_final.txt
```

`.env`：

env

```env
GEMINI_API_KEY=你的_GEMINI_API_KEY
```

注意：不要把 API Key 寫死在 Python 程式碼中，也不要上傳 `.env` 到 GitHub。

## 2. 最重要：設計 Gemini 潤稿 Prompt

這一步其實比模型參數更重要。

因為你要的不是一般中文作文潤飾，而是符合台灣人日常說話方式的語音逐字稿。

我建議採用以下規則：

| 項目 | 處理方式 |
| --- | --- |
| 繁簡中文 | 統一繁體中文 |
| 台灣用語 | 軟體、影片、資訊、資料 |
| 英文術語 | 保留原文，例如 Python、API |
| 口頭禪 | 移除無意義的嗯、呃、那個 |
| 斷句 | 依照語意補標點 |
| 錯別字 | 根據上下文修正 |
| 原始語意 | 不得擅自改變 |
| 語氣 | 保留自然的台灣口語 |

以下是我建議直接使用的 System Instruction。

Gemini System Instruction：

python

```python
SYSTEM_PROMPT = """
你是一位精通台灣繁體中文的專業語音逐字稿編輯。

你的工作是將語音辨識系統產生的原始文字，
整理成自然、通順、符合台灣人語言習慣的繁體中文。

請嚴格遵守以下規則：

【一、語言與用詞】
1. 一律使用台灣繁體中文（zh-TW）。
2. 使用台灣常見用語，不使用中國大陸慣用詞。
3. 例如：
   - 软件 → 軟體
   - 视频 → 影片
   - 信息 → 資訊
   - 网络 → 網路
   - 质量 → 品質
   - 数据 → 資料
4. 中英文混合時，保留正確的英文專有名詞。
5. Python、API、AI、GPU 等技術名詞不要任意翻譯。

【二、文字修正】
1. 修正明顯的錯字及語音辨識錯誤。
2. 根據前後文判斷不合理的詞語。
3. 修正不自然的語句，但不可改變原本意思。
4. 不得自行增加原文沒有提到的資訊。
5. 不確定的專有名詞，不要擅自猜測或替換。

【三、斷句與標點】
1. 根據語意自動斷句。
2. 適當加入逗號、句號、問號及冒號。
3. 太長的句子應拆成容易閱讀的短句。
4. 不要每隔幾個字就換行。
5. 不同主題或段落應適度分段。

【四、口語整理】
1. 移除沒有意義的語助詞，例如：
   嗯、呃、啊、那個、就是說。
2. 如果語助詞具有語氣或語意功能，則應保留。
3. 保留說話者自然的台灣口語風格。
4. 不要將口語過度改寫成正式公文或書面文章。
5. 不要過度濃縮內容。

【五、輸出格式】
1. 只輸出整理後的逐字稿。
2. 不要輸出修改說明。
3. 不要輸出摘要。
4. 不要加上「以下是修正後的內容」。
5. 一律使用繁體中文。

請以忠實原意、自然流暢、正確斷句為最高原則。
"""
```

這個 Prompt 的重點是：讓 Gemini 當文字編輯，而不是讓它當內容創作者。

## 3. 建立 Gemini 潤稿程式

建立 `gemini_polish.py`：

python

```python
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("找不到 GEMINI_API_KEY，請檢查 .env")

client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-2.5-flash"

SYSTEM_PROMPT = """
你是一位精通台灣繁體中文的專業語音逐字稿編輯。

請將輸入的語音辨識文字整理成自然、
符合台灣人說話方式的繁體中文。

規則：

1. 一律使用台灣繁體中文。
2. 修正明顯錯字及不合理的辨識結果。
3. 根據上下文修正語句。
4. 自動加入正確的標點符號。
5. 根據語意進行合理斷句。
6. 適度分段，方便閱讀。
7. 移除沒有意義的嗯、呃、那個等口頭禪。
8. 保留自然的台灣口語風格。
9. 保留英文、技術名詞及專有名詞。
10. 不得擅自增加、刪除重要資訊。
11. 不確定的專有名詞不要自行猜測。
12. 不要改寫成正式公文或摘要。

只輸出潤飾後的完整逐字稿。
不要輸出解釋或修改說明。
"""


def polish_transcript(
    raw_text: str,
    temperature: float = 0.2
) -> str:

    if not raw_text or not raw_text.strip():
        return ""

    response = client.models.generate_content(
        model=MODEL_NAME,

        contents=raw_text,

        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=temperature,
            max_output_tokens=8192,
        )
    )

    if not response.text:
        raise RuntimeError("Gemini 沒有產生有效文字")

    return response.text.strip()


if __name__ == "__main__":

    raw_text = """
    今天我們要來介紹一個新的 AI 工具
    那這個工具主要就是可以幫助我們
    在 Python 裡面使用 API
    然後讓整個工作流程變得更有效率
    """

    result = polish_transcript(raw_text)

    print("\n===== Gemini 潤稿結果 =====\n")
    print(result)
```

這裡使用：

- `temperature=0.2`：降低自由發揮，讓輸出比較穩定。
- `max_output_tokens=8192`：提供較充足的輸出空間。
- `system_instruction`：固定 Gemini 的編輯角色。
- `response.text`：取得潤飾後的文字。

Google 官方 SDK 的 `generate_content()` 就是這種呼叫方式。

Google APIs

## 4. 把 Breeze-ASR-25 接上 Gemini

如果你已經有 Breeze-ASR-25 的辨識程式，最簡單的方法就是把 ASR 輸出的 `text` 傳給 `polish_transcript()`。

例如：

python

```python
from gemini_polish import polish_transcript

# 假設這是 Breeze-ASR-25 的辨識結果
asr_result = {
    "text": """
    今天我們要來介紹一個新的 AI 工具
    那這個工具主要就是可以幫助我們
    在 Python 裡面使用 API
    然後讓整個工作流程變得更有效率
    """
}

# 第一階段：Breeze-ASR-25
raw_text = asr_result["text"]

# 第二階段：Gemini 2.5 Flash
final_text = polish_transcript(raw_text)

# 輸出結果
with open(
    "output/transcript_final.txt",
    "w",
    encoding="utf-8"
) as f:
    f.write(final_text)

print(final_text)
```

實際輸出可能會像這樣：

Breeze-ASR-25 原始辨識結果

辨識文字

今天我們要來介紹一個新的 AI 工具 那這個工具主要就是可以幫助我們 在 Python 裡面使用 API 然後讓整個工作流程變得更有效率

Gemini 2.5 Flash 潤稿結果

今天我們要來介紹一個新的 AI 工具。這個工具主要可以幫助我們在 Python 裡面使用 API，讓整個工作流程變得更有效率。

繁體中文・自然斷句

## 5. 如果要直接使用 Breeze-ASR-25 完整辨識

如果你還沒有 ASR 的 Python 程式，可以參考 Hugging Face 官方模型卡的 Transformers 實作。

MediaTek-Research/Breeze-ASR-25 at main

+1

安裝：

bash

```bash
pip install -U transformers datasets accelerate
pip install torch torchaudio
```

以下是簡化版的 ASR + Gemini 整合範例：

python

```python
import torch
import torchaudio

from transformers import (
    WhisperProcessor,
    WhisperForConditionalGeneration,
    AutomaticSpeechRecognitionPipeline
)

from gemini_polish import polish_transcript


# =========================
# 1. 載入 Breeze-ASR-25
# =========================

MODEL_ID = "MediaTek-Research/Breeze-ASR-25"

device = "cuda" if torch.cuda.is_available() else "cpu"

processor = WhisperProcessor.from_pretrained(MODEL_ID)

model = WhisperForConditionalGeneration.from_pretrained(
    MODEL_ID
).to(device).eval()

asr_pipeline = AutomaticSpeechRecognitionPipeline(
    model=model,
    tokenizer=processor.tokenizer,
    feature_extractor=processor.feature_extractor,
    chunk_length_s=0
)


# =========================
# 2. 語音辨識
# =========================

audio_path = "input_audio.wav"

waveform, sample_rate = torchaudio.load(audio_path)

# 轉成單聲道
if waveform.shape[0] > 1:
    waveform = waveform.mean(dim=0, keepdim=True)

# 重採樣至 16kHz
if sample_rate != 16000:
    waveform = torchaudio.transforms.Resample(
        sample_rate,
        16000
    )(waveform)

waveform = waveform.squeeze().numpy()

asr_result = asr_pipeline(
    waveform,
    return_timestamps=True
)

raw_text = asr_result["text"]


# =========================
# 3. Gemini 潤稿
# =========================

final_text = polish_transcript(raw_text)


# =========================
# 4. 儲存結果
# =========================

with open(
    "transcript_final.txt",
    "w",
    encoding="utf-8"
) as f:

    f.write(final_text)


print("===== 原始辨識 =====")
print(raw_text)

print("\n===== Gemini 潤稿 =====")
print(final_text)
```

這樣就完成兩個模型的串接。

補充：這是單次完整辨識的簡化版本。長錄音建議保留 Breeze 的時間戳記與段落資訊，分段交給 Gemini 處理，並在段落交界保留上下文，避免切斷句子或漏掉前後文。

## 6. 我特別建議再增加兩個功能

這兩個功能對實際使用很有幫助。

### A. 加入專有名詞字典

如果你經常錄製技術討論、會議或課程，可能會遇到：

- Breeze 把人名辨識錯誤。
- Gemini 把英文技術名稱翻譯掉。
- 公司名稱、產品名稱被自動改寫。
- API、模型名稱、程式語言名稱被誤判。

建議加入自訂字典：

python

```python
CUSTOM_DICTIONARY = """
請特別注意以下專有名詞：

- Breeze-ASR-25
- Gemini 2.5 Flash
- Python
- PyTorch
- Transformers
- Hugging Face
- MediaTek
- NVIDIA
- API
- LLM
- GPU

這些名稱請盡量保留原始拼寫，
不要任意翻譯或修改。
"""
```

在呼叫 Gemini 時，可以將它加入 System Instruction：

python

```python
system_instruction=SYSTEM_PROMPT + "\n" + CUSTOM_DICTIONARY
```

這樣可以降低技術名詞被誤改的機率。

### B. 同時保留原始稿與潤稿版本

建議不要覆蓋 Breeze 的原始結果。

| 檔案 | 用途 |
| --- | --- |
| `transcript_raw.txt` | Breeze 原始辨識 |
| `transcript_final.txt` | Gemini 潤稿結果 |
| `transcript_review.txt` | 人工校對版本 |

尤其是人名、數字、日期、金額與技術規格，Gemini 即使能修正上下文，也可能自行推測錯誤，重要內容仍應對照錄音確認。

## 7\. 我的推薦架構

如果你打算把它發展成一套長期使用的語音轉文字工具，我會建議採用這個架構：

## 台灣繁體中文 AI 語音轉錄系統

1. Breeze-ASR-25
   辨識台灣華語、英文夾雜及專有名詞
2. 文字分段與上下文管理
   保留時間戳記，避免長篇文字超出處理範圍
3. Gemini 2.5 Flash
   錯字修正、標點、語意斷句、口語潤飾
4. OpenCC（可選）
   必要時統一台灣繁體用字，例如 s2twp
5. 輸出管理
   TXT、SRT、VTT、DOCX

相關官方資源：

- [Breeze-ASR-25 GitHub](<https://github.com/mtkresearch/Breeze-ASR-25?utm_source=chatgpt.com>)
- [Breeze-ASR-25 Hugging Face](<https://huggingface.co/MediaTek-Research/Breeze-ASR-25?utm_source=chatgpt.com>)
- [Gemini API 官方文件](<https://ai.google.dev/gemini-api/docs?utm_source=chatgpt.com>)
- [Google GenAI Python SDK](<https://github.com/googleapis/python-genai?utm_source=chatgpt.com>)
- [OpenCC 繁簡轉換](<https://github.com/BYVoid/OpenCC?utm_source=chatgpt.com>)

## 8\. 我想再確認你的實際使用情境

我可以進一步幫你設計一套完整的 Python 程式，包含 ASR、Gemini、斷句、檔案輸出及錯誤處理。

我想先確認一件事：

你主要希望 Gemini 把辨識結果整理成哪一種文字風格？

主要逐字稿風格

natural 自然口語逐字稿：保留台灣人說話習慣，只修錯字及斷句。

乾淨逐字稿：刪除口頭禪、重複語句，讓文字流暢。

正式文章：將口語轉成通順、正式的書面繁體中文。

會議紀錄：整理發言、重點及討論內容。

希望額外具備的功能

[x]保留中英文混用

[x]自動分段及標點

[x]移除口頭禪

[x]保留原始時間戳記

[ ]支援長錄音（1～3 小時）

[ ]輸出 SRT 字幕檔

 依照我的需求設計完整 Python 專案