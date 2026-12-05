建議在 macOS 上做成一個 Python 語音辨識比較測試工具，同一份 WAV 音檔分別測試兩個模型：

1. WhisperKit-CoreML：使用 Apple Silicon 的 Core ML / Neural Engine 加速。
2. Breeze-ASR-25：使用 MediaTek 的 Whisper-large-v2 微調模型，特別針對台灣繁體中文、台灣口音及中英混合語音最佳化。

兩者的執行架構不同：

| 項目 | WhisperKit-CoreML | Breeze-ASR-25 |
| --- | --- | --- |
| 執行方式 | WhisperKit CLI | Python Transformers |
| 加速 | Core ML / Apple Silicon | PyTorch / MPS |
| 繁體中文 | 支援 | 特別優化 |
| 中英混合 | 支援 | 特別優化 |
| Python 整合 | 透過 CLI | 原生 Python |
| 本機運算 | 是 | 是 |

注意：Breeze-ASR-25 是 Hugging Face Transformers 模型，不是可以直接放進 WhisperKit 的 Core ML 模型。

Hugging Face

+2

## 1. 安裝環境

建議使用 Apple Silicon Mac（M1/M2/M3/M4）。

bash

```bash
# 建立環境
mkdir mac-asr-test
cd mac-asr-test

python3 -m venv .venv
source .venv/bin/activate

# 安裝 Python 套件
pip install --upgrade pip

pip install \
  torch \
  torchaudio \
  transformers \
  accelerate \
  librosa \
  soundfile \
  numpy
```

安裝 WhisperKit CLI：

bash

```bash
brew install whisperkit-cli
```

確認安裝：

bash

```bash
whisperkit-cli --help
```

## 2. 準備 WhisperKit-CoreML

我建議使用官方 WhisperKit 專案建置 CLI，而不是依賴第三方 Python 套件。

bash

```bash
git clone https://github.com/argmaxinc/whisperkit.git
cd whisperkit

# 安裝建置環境
make setup

# 下載 CoreML 模型
make download-model MODEL=large-v3
```

測試模型：

bash

```bash
swift run transcribe \
  --model-path "Models/whisperkit-coreml/openai_whisper-large-v3" \
  --audio-path "/path/to/test.wav"
```

這是官方文件提供的 CLI 使用方式。

GitHub

## 3. 建立 Python 測試程式

回到 `mac-asr-test` 目錄，建立：

`asr_test.py`

這個版本提供：

- 同一個音檔測試兩個模型。
- 自動轉成 16kHz 單聲道。
- 記錄辨識時間。
- 輸出辨識文字。
- 將測試結果存成 TXT。
- 可以單獨測試 Breeze 或 WhisperKit。

python

```python
import argparse
import time
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
import librosa
import torch

MODEL_ID = "MediaTek-Research/Breeze-ASR-25"


def load_audio(audio_path):
    """讀取音檔並轉成 16kHz mono"""
    audio, sr = sf.read(audio_path)

    if audio.ndim == 2:
        audio = audio.mean(axis=1)

    if sr != 16000:
        audio = librosa.resample(
            audio.astype(np.float32),
            orig_sr=sr,
            target_sr=16000
        )

    return audio.astype(np.float32)


def test_breeze(audio):
    """使用 Breeze-ASR-25 進行辨識"""

    from transformers import (
        WhisperProcessor,
        WhisperForConditionalGeneration,
        pipeline
    )

    print("\nLoading Breeze-ASR-25...")

    device = "mps" if torch.backends.mps.is_available() else "cpu"

    print("Device:", device)

    processor = WhisperProcessor.from_pretrained(MODEL_ID)

    dtype = torch.float16 if device == "mps" else torch.float32

    model = WhisperForConditionalGeneration.from_pretrained(
        MODEL_ID,
        torch_dtype=dtype
    ).to(device).eval()

    asr = pipeline(
        "automatic-speech-recognition",
        model=model,
        tokenizer=processor.tokenizer,
        feature_extractor=processor.feature_extractor,
        device=device,
        chunk_length_s=0
    )

    start = time.perf_counter()

    result = asr(
        {"raw": audio, "sampling_rate": 16000},
        return_timestamps=True
    )

    elapsed = time.perf_counter() - start

    return {
        "text": result["text"],
        "time": elapsed
    }


def test_whisperkit(audio_path, whisperkit_dir, model_path):
    """透過官方 WhisperKit CLI 執行 CoreML"""

    print("\nRunning WhisperKit-CoreML...")

    command = [
        "swift",
        "run",
        "--package-path", str(whisperkit_dir),
        "transcribe",
        "--model-path", str(model_path),
        "--audio-path", str(audio_path)
    ]

    start = time.perf_counter()

    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    elapsed = time.perf_counter() - start

    if result.returncode != 0:
        raise RuntimeError(result.stderr)

    return {
        "text": result.stdout.strip(),
        "time": elapsed
    }


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--audio", required=True)
    parser.add_argument(
        "--engine",
        choices=["both", "breeze", "whisperkit"],
        default="both"
    )

    parser.add_argument(
        "--whisperkit-dir",
        default="../whisperkit"
    )

    parser.add_argument(
        "--whisperkit-model",
        default="../whisperkit/Models/whisperkit-coreml/openai_whisper-large-v3"
    )

    args = parser.parse_args()

    audio_path = Path(args.audio).expanduser().resolve()

    if not audio_path.exists():
        raise FileNotFoundError(audio_path)

    print("=" * 60)
    print("macOS ASR Benchmark")
    print("=" * 60)
    print("Audio:", audio_path)

    audio = load_audio(str(audio_path))

    print("Duration:", round(len(audio) / 16000, 2), "seconds")

    results = {}

    if args.engine in ("both", "breeze"):
        try:
            results["Breeze-ASR-25"] = test_breeze(audio)
        except Exception as e:
            print("Breeze error:", e)

    if args.engine in ("both", "whisperkit"):
        try:
            results["WhisperKit-CoreML"] = test_whisperkit(
                str(audio_path),
                Path(args.whisperkit_dir).expanduser().resolve(),
                Path(args.whisperkit_model).expanduser().resolve()
            )
        except Exception as e:
            print("WhisperKit error:", e)

    print("\n" + "=" * 60)
    print("RESULT")
    print("=" * 60)

    for name, result in results.items():
        print(f"\n[{name}]")
        print("Time:", round(result["time"], 2), "seconds")
        print("Text:")
        print(result["text"])

    output_file = audio_path.with_suffix(".asr.txt")

    with open(output_file, "w", encoding="utf-8") as f:
        for name, result in results.items():
            f.write(f"\n{'=' * 50}\n")
            f.write(f"{name}\n")
            f.write(f"Time: {result['time']:.2f}s\n")
            f.write(result["text"] + "\n")

    print("\nSaved:", output_file)


if __name__ == "__main__":
    main()
```

## 4. 執行測試

準備一個 WAV、MP3 或 M4A 音檔。

例如：

bash

```bash
python asr_test.py --audio ./test.wav
```

只測 Breeze：

bash

```bash
python asr_test.py \
  --audio ./test.wav \
  --engine breeze
```

只測 WhisperKit：

bash

```bash
python asr_test.py \
  --audio ./test.wav \
  --engine whisperkit
```

如果 WhisperKit 放在其他目錄，可以指定：

bash

```bash
python asr_test.py \
  --audio ./test.wav \
  --whisperkit-dir ~/whisperkit \
  --whisperkit-model ~/whisperkit/Models/whisperkit-coreml/openai_whisper-large-v3
```

## 5. 測試結果範例

程式會產生類似以下結果：

text

```text
============================================================
macOS ASR Benchmark
============================================================

Audio: test.wav
Duration: 35.42 seconds

[Breeze-ASR-25]
Time: 8.52 seconds
Text:
今天我們來測試 MediaTek 的 Breeze ASR 25，
看看它對台灣中文以及 English code switching 的辨識效果。

[WhisperKit-CoreML]
Time: 6.31 seconds
Text:
今天我們來測試 MediaTek 的 Breeze ASR 25，
看看它對台灣中文以及 English code switching 的辨識效果。

Saved: test.asr.txt
```

以上為輸出格式示意，不是實際跑分。

## 6. 我建議的測試項目

尤其要測試 Breeze 的台灣中文優勢：

| 測試類型 | 測試內容 |
| --- | --- |
| 台灣國語 | 台灣口音、語助詞 |
| 中英混合 | 今天要 deploy 一個新的 API |
| 專業術語 | Python、Docker、Kubernetes |
| 長時間錄音 | 30 分鐘以上會議 |
| 數字辨識 | 日期、金額、型號 |
| 背景雜音 | 風扇、鍵盤、多人交談 |

另外有兩個注意事項：

- Breeze-ASR-25 模型相當大，建議 Mac 至少有充足的統一記憶體；首次載入也會下載模型。
- 目前程式的 Breeze 計時是純推論時間，WhisperKit 計時包含 CLI 啟動及模型載入，兩者不能直接當成公平的速度比較。應另外做 warm-up 和多次推論測試。

## 7. 參考資源

- [Breeze-ASR-25 模型](<https://huggingface.co/MediaTek-Research/Breeze-ASR-25?utm_source=chatgpt.com>)
- [Breeze-ASR-25 GitHub](<https://github.com/mtkresearch/Breeze-ASR-25?utm_source=chatgpt.com>)
- [WhisperKit 官方 GitHub](<https://github.com/argmaxinc/whisperkit?utm_source=chatgpt.com>)
- [WhisperKit CoreML 模型](<https://huggingface.co/argmaxinc/whisperkit-coreml?utm_source=chatgpt.com>)

## 8. 下一步可以升級成 GUI 測試工具

我會建議下一版做成 Python + Gradio 網頁介面：

## ASR Benchmark

UI 示意

拖曳音檔至此

WAV / MP3 / M4A

### 辨識模型

CoreMLWhisperKit

MPSBreeze-ASR-25

比較結果

| 指標 | WhisperKit | Breeze |
| --- | --- | --- |
| 辨識時間 | — | — |
| RTF | — | — |
| WER | — | — |
| CER | — | — |

WER / CER 需要提供人工校正的參考逐字稿才能計算。

我建議直接做這個 GUI 版本，讓你可以上傳同一個音檔，同時比較兩個模型的辨識文字、速度、RTF、CER，並匯出 CSV 報表。