# 06 音訊與語音處理：從 STFT、Mel Spectrogram 到 Whisper 語音辨識

## 每日 Python AI 程式設計課程 #06

### 音訊與語音處理：從 STFT、Mel Spectrogram 到 Whisper 語音辨識

**日期：2026 年 10 月 22 日｜預計 25–30 分鐘｜Python 3.10+**

今天從電腦視覺轉向音訊處理（Audio Processing）。

在半導體設備與 Edge AI 系統中，聲音和振動訊號經常包含設備運轉狀態的線索。例如，馬達轉速改變、軸承磨損、異常摩擦或設備碰撞，都可能改變訊號的頻率分布與能量。

今天要建立一套完整的音訊分析流程：

**原始波形 → 頻譜分析 → Mel Spectrogram → 特徵擷取 → AI 模型應用。**

我們會先使用合成音訊學習訊號處理，再認識語音辨識模型，最後討論如何將這些技術整合到工業設備的預測性維護系統（PHM）。

## Part 1. 音訊在電腦裡是什麼？

### 1.1 從聲音到數位訊號

電腦不能直接處理我們聽到的聲音，而是需要透過麥克風將聲波轉換成數位訊號。

數位音訊可以表示為一個一維陣列：

\[ x[n],\quad n=0,1,\ldots,N-1 \]

其中：

\(x[n]\)：第 \(n\) 個取樣點的振幅。

\(n\)：取樣點的索引。

\(N\)：取樣點總數。

最重要的參數是取樣率（Sampling Rate）。

假設取樣率為 16,000 Hz，代表每秒取樣 16,000 次。

一段 3 秒的音訊就包含：

\[ N=16000\times3=48000 \]

個取樣點。

#### Python 實作：產生一段音訊

```
import numpy as npsample_rate = 16000duration = 3.0t = np.arange(    int(sample_rate * duration)) / sample_ratefrequency = 440.0audio = 0.5 * np.sin(    2 * np.pi * frequency * t)print("Sampling rate:", sample_rate)print("Duration:", len(audio) / sample_rate)print("Number of samples:", len(audio))print("Amplitude range:", audio.min(), audio.max())
```

預期輸出：

```
Sampling rate: 16000
Duration: 3.0
Number of samples: 48000
Amplitude range: approximately -0.5 0.5
```

這段程式產生了一個 440 Hz 的正弦波，對應標準音高 A4。

但實際設備的聲音遠比正弦波複雜，通常包含多種頻率、諧波、背景噪聲與瞬態訊號。

我們需要更好的方法來理解它。

## Part 2. 核心觀念：為什麼需要 STFT？

### 2.1 時域與頻域

音訊分析有兩個重要的觀察角度。

**時域（Time Domain）**

觀察訊號的振幅如何隨時間變化。

可以用來分析：

訊號何時開始。

振幅是否突然增加。

是否出現瞬間衝擊。

設備運轉是否產生週期性變化。

**頻域（Frequency Domain）**

觀察訊號由哪些頻率組成，以及各頻率的能量大小。

可以用來分析：

馬達運轉頻率。

軸承故障相關頻率。

機械共振。

不同聲音的頻率分布。

如果只觀察時域，可能很難直接判斷訊號包含哪些頻率。

因此，我們會使用傅立葉轉換（Fourier Transform）。

#### 傅立葉轉換的直覺

可以把複雜訊號想像成許多不同頻率的正弦波相加。

例如：

\[ x(t)= 0.7\sin(2\pi100t) + 0.3\sin(2\pi500t) \]

這個訊號包含 100 Hz 與 500 Hz 兩種成分。

傅立葉轉換能幫助我們分析這些頻率成分。

不過，直接對整段音訊執行 FFT，只能得到整段訊號的頻率資訊，難以知道每個頻率在什麼時間出現。

這就是短時傅立葉轉換（Short-Time Fourier Transform，STFT）的用途。

### 2.2 STFT 的數學原理

STFT 將訊號切成一段段彼此重疊的短時間視窗，再對每個視窗進行傅立葉轉換。

其形式為：

\[ X(m,k)= \sum_{n=0}^{N-1} x[n+mH]w[n]e^{-j2\pi kn/N} \]

其中：

| **符號** | **意義** |
|---|---|
| \(x[n]\) | 原始音訊 |
| \(w[n]\) | 視窗函數，例如 Hann Window |
| \(N\) | FFT 視窗長度 |
| \(H\) | 每次移動的取樣點數 |
| \(m\) | 時間視窗索引 |
| \(k\) | 頻率索引 |

STFT 的輸出是複數矩陣。

我們通常先取其絕對值：

\[ M(m,k)=|X(m,k)| \]

這樣就能得到每個時間區段與頻率位置的振幅大小。

接著，將振幅轉換為分貝（dB），就能得到容易觀察的頻譜圖。

官方參考：librosa STFT API 文件。Librosa

#### 重要的工程取捨：時間解析度與頻率解析度

假設取樣率為 16,000 Hz，FFT 長度為 1,024：

\[ \Delta f=\frac{f_s}{N} =\frac{16000}{1024} \approx15.625\text{ Hz} \]

這代表相鄰頻率格點約相差 15.625 Hz。

如果增加 FFT 長度，頻率解析度通常會提高，但時間定位能力會下降。

| **FFT 長度** | **頻率格點間距（16 kHz）** | **特性** |
|---|---|---|
| 256 | 62.5 Hz | 較好的時間定位，頻率解析度較低 |
| 1,024 | 15.625 Hz | 常見的折衷設定 |
| 4,096 | 3.90625 Hz | 頻率解析度較高，但視窗更長 |

注意：頻率格點間距不等於實際能分辨兩個相近頻率的能力，後者還受到視窗函數、訊號長度與訊噪比影響。

**實務原則：分析瞬間衝擊時，通常需要較好的時間解析度；分析相近的機械頻率時，則可能需要較高的頻率解析度。**

## Part 3. 進階特徵：Mel Spectrogram 是什麼？

STFT 是分析聲音的基礎，但在語音辨識等應用中，我們經常使用 Mel Spectrogram。

### 3.1 為什麼要使用 Mel Scale？

人耳對不同頻率的感知並不是完全線性的。

Mel Scale 是一種模擬人類音高感知特性的頻率尺度，在低頻區域提供較細緻的頻率刻度，並在高頻區域逐漸增加每個刻度所涵蓋的頻率範圍。

Mel Spectrogram 的主要流程為：

原始音訊

```
    |
    v
STFT
    |
    v
```

功率頻譜

```
    |
    v
Mel Filter Bank
    |
    v
Mel Spectrogram
    |
    v
```

轉換為 dB

```
    |
    v
```

輸入模型

數學上，可以簡化表示為：

\[ S_{\text{Mel}}=F_{\text{Mel}}|X|^2 \]

其中：

\(X\)：STFT 的複數輸出。

\(|X|^2\)：功率頻譜。

\(F_{\text{Mel}}\)：Mel 濾波器組。

\(S_{\text{Mel}}\)：Mel 頻譜。

Mel 濾波器會將相鄰頻率區域的能量加權整合，形成較精簡的特徵表示。

這類表示廣泛用於語音辨識、音訊分類及部分聲音事件偵測模型。

官方參考：librosa Mel Spectrogram API 文件。

### 3.2 STFT 與 Mel Spectrogram 的差異

| **比較項目** | **STFT Spectrogram** | **Mel Spectrogram** |
|---|---|---|
| 頻率尺度 | 線性頻率格點 | Mel 頻率尺度 |
| 主要用途 | 頻率分析、訊號診斷 | 語音與音訊特徵表示 |
| 頻率細節 | 可直接觀察各頻率格點 | 經 Mel 濾波器整合 |
| 常見應用 | 振動分析、頻譜檢查 | 語音辨識、音訊分類 |

對於半導體設備的機械振動分析，不應因為 Mel Spectrogram 在語音模型中很常見，就直接認定它優於線性頻譜。

如果需要精確追蹤軸承故障頻率或機械共振，線性頻譜可能更直觀。

如果任務是語音辨識，或希望使用以 Mel 特徵訓練的模型，Mel Spectrogram 就是合理選擇。

## Part 4. 動手實作：建立音訊特徵分析工具

今天的主要實作會完成以下工作：

產生一段包含不同頻率的模擬音訊。

加入少量隨機噪聲。

計算 STFT。

計算 Mel Spectrogram。

擷取 RMS、Zero-Crossing Rate 等特徵。

輸出圖表與 WAV 音訊檔案。

### 4.1 安裝環境

建立虛擬環境：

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
python -m pip install numpy matplotlib soundfile librosa==1.0.0
```

截至 2026 年 10 月，**librosa 1.0.0 已於 2026 年 8 月 11 日正式發布**，這是該專案進入正式穩定版本的重要里程碑。Librosa

### 4.2 完整 Python 程式碼

將以下程式儲存為 lesson06_audio_analysis.py。

```
"""Lesson 06: Audio Analysis with STFT and Mel SpectrogramRequirements:    Python 3.10+    numpy    matplotlib    soundfile    librosa==1.0.0Run:    python lesson06_audio_analysis.pyOutputs:    synthetic_audio.wav    audio_analysis.png"""import numpy as npimport matplotlib.pyplot as pltimport librosaimport librosa.displayimport soundfile as sf# --------------------------------------------------# 1. Generate synthetic audio# --------------------------------------------------SAMPLE_RATE = 16000DURATION = 3.0rng = np.random.default_rng(42)num_samples = int(SAMPLE_RATE * DURATION)t = np.arange(num_samples) / SAMPLE_RATEaudio = np.zeros(num_samples, dtype=np.float32)# Segment 1: 440 Hz sine wave, from 0 to 1 second.mask1 = t < 1.0audio[mask1] = (    0.5 * np.sin(2 * np.pi * 440 * t[mask1]))# Segment 2: 880 Hz sine wave, from 1 to 2 seconds.mask2 = (t >= 1.0) & (t < 2.0)audio[mask2] = (    0.5 * np.sin(2 * np.pi * 880 * t[mask2]))# Segment 3: Linear frequency sweep, from 300 to 1500 Hz.mask3 = t >= 2.0local_t = t[mask3] - 2.0
```

### 4.3 執行與觀察

執行：

```
python lesson06_audio_analysis.py
```

程式會產生兩個檔案：

synthetic_audio.wav：模擬音訊。

audio_analysis.png：四個區塊組成的分析圖。

你應該能觀察到：

**Waveform：** 三段訊號的振幅隨時間變化。

**STFT Spectrogram：** 前一秒主要出現 440 Hz 的頻率線，第二秒轉為 880 Hz，最後一秒則呈現由低頻向高頻延伸的軌跡。

**Mel Spectrogram：** 與 STFT 類似，但頻率軸經過 Mel 尺度轉換。

**RMS 與 Zero-Crossing Rate：** RMS 用來描述局部訊號能量，Zero-Crossing Rate 則描述訊號跨越零點的頻繁程度。

實際輸出的特徵矩陣形狀會受到音訊長度、FFT 視窗及 Hop Length 影響。

#### 常見問題

**1. 為什麼圖表的頻率看起來不精確？**

FFT 的頻率軸是離散的，實際頻率不一定恰好落在某個頻率格點上。另外，視窗長度也會影響頻率解析度。

**2. 為什麼 RMS 與 Zero-Crossing Rate 的曲線數值差異很大？**

RMS 是振幅量級的指標，Zero-Crossing Rate 則通常介於 0 與 1 之間。它們的定義和尺度不同，不宜直接比較數值大小。

**3. 為什麼不能直接把任何音訊輸入模型？**

模型通常對取樣率、聲道數、音訊長度、振幅正規化及特徵格式有特定要求。輸入資料必須符合模型的前處理規格。

## Part 5. 進階應用：使用 Whisper 進行語音辨識

前面我們學會了如何分析音訊。

現在進一步思考：如果輸入的不是機械聲，而是一段工程師的語音，例如：

「ETCH-01 最近振動幅度增加，請檢查最近一天的設備紀錄。」

我們可以使用自動語音辨識（Automatic Speech Recognition，ASR），將語音轉換成文字，再交給 NLP 或 AI Agent 處理。

### 5.1 Whisper 的工作原理

Whisper 是一種基於 Encoder–Decoder Transformer 的語音模型。

它會將音訊轉換成模型可處理的特徵，再產生對應的文字序列。

2022 年 12 月 6 日發表的論文 Robust Speech Recognition via Large-Scale Weak Supervision，介紹了以約 68 萬小時的音訊資料進行大規模弱監督訓練的方法。Whisper 能在多種語言與不同音訊環境下執行語音辨識，也支援語音翻譯等任務。arXiv

官方論文：Robust Speech Recognition via Large-Scale Weak Supervision。

#### Whisper 與傳統方法的差異

| **比較項目** | **傳統音訊特徵與分類器** | **Whisper** |
|---|---|---|
| 主要輸入 | 手工設計的特徵 | 音訊特徵 |
| 主要輸出 | 分類標籤或分數 | 語音轉錄文字 |
| 訓練需求 | 依任務而定 | 使用預訓練語音模型 |
| 常見用途 | 設備聲音分類、異常偵測 | 語音轉錄、語音翻譯 |
| 資源需求 | 可依任務做得很輕量 | 依模型大小而定 |

Whisper 並不是專門用來判斷軸承是否故障的模型。

如果任務是辨識「工程師說了什麼」，它很適合評估；如果任務是判斷「設備是否出現異常摩擦聲」，就應該考慮音訊分類、異常偵測或其他適合該任務的模型。

### 5.2 使用 Python 執行語音辨識

這是今天的選修實作，需要下載預訓練模型與額外套件。

安裝：

```
python -m pip install -U transformers torch
```

接著準備一段名為 speech.wav 的真實語音錄音。

為了減少前處理上的混淆，下面直接使用 librosa 將音訊讀取並轉換成 16 kHz 單聲道波形。

```
import librosafrom transformers import pipeline# Load the speech recording and resample it to 16 kHz.audio, sample_rate = librosa.load(    "speech.wav",    sr=16000,    mono=True,)# Load a small Whisper model for a local CPU demonstration.asr = pipeline(    task="automatic-speech-recognition",    model="openai/whisper-tiny",    device=-1,)# Run speech recognition.result = asr(    {        "raw": audio,        "sampling_rate": sample_rate,    },    generate_kwargs={        "language": "chinese",        "task": "transcribe",    },)print("Recognized text:")print(result["text"])
```

第一次執行時，程式需要下載模型權重；CPU 推論可能需要等待一段時間。

Hugging Face 官方文件提供 Whisper 的 Pipeline 與模型載入範例，也說明了語言設定與長音訊處理方式。Hugging Face

參考：Hugging Face Transformers Whisper 文件。

**工程注意事項：**

whisper-tiny 是方便入門的模型，不代表它在所有語言與環境中都能達到最佳辨識品質。

設備專有名詞、料號、縮寫與數字需要額外驗證。

如果音訊超過模型的單次輸入長度，必須正確處理分段與時間戳。

對於正式工業系統，應使用自己的測試資料評估辨識錯誤率、延遲與記憶體需求。

## Part 6. 從音訊特徵走向 PHM 與 Edge AI

今天的技術可以分成兩條不同的工程路線。

### 路線 A：設備聲音與振動異常偵測

```
Microphone / Vibration Sensor
              |
              v
       Signal Acquisition
              |
              v
       Filtering / STFT
              |
              v
     Feature Extraction
       RMS / FFT / Mel
              |
              v
    Anomaly Detection Model
              |
              v
      Health Monitoring
              |
              v
       Alert / Inspection
```

這條路線可以用於設備狀態監測，但不能只因為 RMS 或頻譜發生變化，就直接認定設備故障。

還需要考慮設備轉速、負載、感測器位置、背景噪聲與正常運轉模式等因素。

### 路線 B：語音與 AI Agent 整合

工程師語音

```
    |
    v
Whisper ASR
    |
    v
```

文字內容

```
    |
    v
LLM / AI Agent
    |
    v
```

呼叫設備查詢工具

```
    |
    v
```

Python / PHM 系統

```
    |
    v
```

整理設備資料與檢查建議

例如，工程師可以透過語音詢問：

「請比較 ETCH-01 今天與昨天的振動 RMS，並列出差異最大的時間區段。」

系統可以先將語音轉成文字，再由 Agent 選擇查詢工具，最後交由 Python 計算數值差異。

這種設計將語音理解、語言推理與數值計算分開，較容易進行測試與維護。

不過，若系統會自動發出警報、修改設備參數或執行維護操作，就必須加入權限控制、輸出驗證及必要的人工確認。

## Part 7. 今日練習

### 練習一：改變 FFT 長度

將程式中的：

```
N_FFT = 1024HOP_LENGTH = 256
```

改成：

```
N_FFT = 4096HOP_LENGTH = 256
```

重新執行並比較 STFT 圖。

**思考問題：**

頻率格點間距改變多少？

440 Hz 與 880 Hz 的頻率線有什麼不同？

為什麼分析瞬間衝擊時，FFT 長度不一定越大越好？

提示：FFT 長度從 1,024 增加到 4,096，理論頻率格點間距會從 15.625 Hz 降低至約 3.906 Hz。

但更長的分析視窗會涵蓋更多時間樣本，因此可能降低對短暫事件的時間定位能力。

### 練習二：建立簡單的音訊特徵分類規則

請使用今天計算出的 RMS 與 Zero-Crossing Rate，建立一個簡單的規則分類器。

例如：

```
rms_mean = float(np.mean(rms))zcr_mean = float(np.mean(zcr))if rms_mean > 0.4:    label = "high_energy"elif zcr_mean > 0.15:    label = "high_zero_crossing_rate"else:    label = "other"print("Predicted class:", label)
```

這裡的門檻只是示範，並不是可靠的設備異常判定標準。

真正的練習目標是理解：**特徵可以轉換成模型輸入，也可以先透過簡單規則建立 baseline，再比較機器學習方法是否有改善。**

## 今日總結

今天我們完成了音訊處理的第一個完整流程。

| **技術** | **核心觀念** | **常見應用** |
|---|---|---|
| Waveform | 觀察振幅與時間的關係 | 訊號品質檢查 |
| FFT | 分析頻率成分 | 馬達與振動頻率分析 |
| STFT | 同時觀察時間與頻率 | 瞬態事件、時變頻譜 |
| Mel Spectrogram | 以 Mel 尺度表示頻譜能量 | 語音辨識、音訊分類 |
| RMS | 衡量局部訊號能量 | 振動與聲音強度監測 |
| Zero-Crossing Rate | 衡量訊號跨越零點的頻繁程度 | 部分音訊分類任務 |
| Whisper | 以預訓練模型將語音轉換成文字 | 語音助理、語音紀錄 |

最重要的觀念是：

**先理解原始訊號與特徵，再選擇模型；不要只因為某個模型熱門，就忽略它真正解決的是什麼問題。**

如果你能理解 STFT 的時間與頻率解析度取捨，並能親手建立音訊特徵分析工具，就已經具備進一步研究聲音分類、異常偵測與語音模型的基礎。

#### 延伸閱讀

librosa 官方文件 — Python 音訊與音樂訊號處理。

librosa GitHub Repository — 原始碼與範例。

Whisper 官方 GitHub Repository — 語音辨識模型與推論工具。

Whisper 原始研究論文 — 2022 年發表的大規模弱監督語音辨識研究。

Hugging Face Transformers 音訊模型文件 — 音訊分類與模型應用。

下一課 #07：自然語言處理進階——從 Tokenization、Word Embeddings 到 Transformer Attention，使用 Python 理解 LLM 如何處理文字。

I noticed you haven’t viewed this scheduled task in a while. Would you like me to keep it running?
