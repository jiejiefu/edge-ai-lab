# 02 聲音處理入門：從取樣、FFT 到時頻分析

## 每日 Python AI 程式設計課程 #02

### 聲音處理入門：從取樣、FFT 到時頻分析

**Audio Signal Processing with Python: Sampling, FFT & Spectrograms**

今天正式進入第二個主題：聲音與數位訊號處理。

上一堂課，我們學習如何把圖片轉換成像素矩陣，並使用濾波器和邊緣偵測抽取特徵。今天則把相同的思考方式延伸到一維訊號：**如何從一段隨時間變化的數值中，找出它包含哪些頻率，以及這些頻率何時出現？**

這對設備振動分析尤其重要。例如，馬達、軸承或半導體製程設備的振動訊號，可能包含旋轉頻率、諧波、共振頻率及異常造成的頻率成分。

今天會從基礎數學開始，最後完成一個可以直接執行的 Python 訊號分析程式。

| **學習項目** | **今日內容** |
|---|---|
| 基礎觀念 | Sampling Rate、Amplitude、Nyquist Frequency |
| 基礎演算法 | FFT、Magnitude Spectrum |
| 進階演算法 | STFT、Spectrogram |
| Python 套件 | NumPy、SciPy、Matplotlib |
| 工程應用 | 設備振動分析、異常偵測、音訊分類 |
| 預計時間 | 20–30 分鐘 |

## Part 1. 聲音在電腦中如何表示？

### 1.1 從連續訊號到數位訊號

現實世界的聲音是一種連續時間訊號，可以用函數表示：

\[ x(t) \]

其中，\(t\) 代表時間，而 \(x(t)\) 代表該時間點的訊號振幅。

例如，一個理想的正弦波可以表示為：

\[ x(t)=A\sin(2\pi ft+\phi) \]

其中：

\(A\)：振幅（Amplitude）。

\(f\)：頻率（Frequency），單位是 Hz。

\(t\)：時間，單位是秒。

\(\phi\)：相位（Phase）。

假設：

\[ x(t)=\sin(2\pi 50t) \]

這代表一個頻率為 50 Hz、振幅為 1 的正弦波。

每秒會完成 50 個週期。

我們可以使用 Python 畫出這個訊號：

```
import numpy as npimport matplotlib.pyplot as plt# 取樣參數fs = 1000  # Sampling rate: 1000 Hzduration = 0.1# 建立時間軸t = np.arange(0, duration, 1 / fs)# 產生 50 Hz 正弦波frequency = 50signal = np.sin(2 * np.pi * frequency * t)plt.figure(figsize=(10, 4))plt.plot(t, signal)plt.xlabel("Time (seconds)")plt.ylabel("Amplitude")plt.title("50 Hz Sine Wave")plt.grid(True)plt.tight_layout()plt.show()
```

你會看到一段週期性振盪的波形。

由於觀察時間為 0.1 秒，而訊號頻率為 50 Hz，因此圖中應該包含：

\[ 50\times0.1=5 \]

也就是五個完整週期。

### 1.2 什麼是取樣率？

電腦無法直接儲存連續時間的每一個瞬間，因此必須在固定時間間隔測量訊號。

假設每秒取得 1,000 個樣本，取樣率就是：

\[ f_s=1000\text{ Hz} \]

相鄰樣本的時間間隔為：

\[ T_s=\frac{1}{f_s} \]

所以：

\[ T_s=\frac{1}{1000}=0.001\text{ 秒} \]

也就是每隔 1 毫秒取樣一次。

數位訊號可以表示為：

\[ x[n]=x(nT_s) \]

這裡的 \(n\) 是整數樣本索引。

**請記住：頻率是訊號的特性，取樣率則是我們觀察訊號的速度。兩者不是同一件事。**

例如：

| **參數** | **數值** | **意義** |
|---|---|---|
| 訊號頻率 | 50 Hz | 每秒振盪 50 次 |
| 取樣率 | 1,000 Hz | 每秒記錄 1,000 個樣本 |
| 取樣間隔 | 1 ms | 相鄰樣本的時間距離 |
| 觀察時間 | 1 秒 | 共取得 1,000 個樣本 |

## Part 2. Nyquist Frequency：為什麼取樣率很重要？

這是數位訊號處理中非常重要的基礎。

根據取樣定理，對於頻寬有限、最高頻率為 \(f_{\max}\) 的理想訊號，若要在適當的前提下重建原始訊號，取樣率必須滿足：

\[ f_s>2f_{\max} \]

對應的 Nyquist Frequency 為：

\[ f_N=\frac{f_s}{2} \]

例如，若取樣率是 1,000 Hz：

\[ f_N=500\text{ Hz} \]

因此，500 Hz 是這個取樣率對應的 Nyquist 頻率。

如果訊號中存在高於 Nyquist 頻率的成分，又沒有適當的抗混疊處理，就可能發生 **Aliasing（混疊）**：不同的真實頻率在取樣後可能呈現相同或難以區分的數位結果。

這會讓後續的頻率分析產生錯誤解讀。SciPy Documentation

#### 工程上的例子

假設你要分析一台高速旋轉設備的振動。

如果你想研究的異常特徵位於 8 kHz，但感測器的取樣率只有 10 kHz：

\[ f_N=\frac{10,000}{2}=5,000\text{ Hz} \]

8 kHz 已經超過 Nyquist 頻率，無法在這個取樣設定下可靠地分析該頻率成分。

你需要重新評估取樣率、類比前端及抗混疊濾波器。

**實務上，不能只看取樣率；感測器頻寬、類比濾波器及資料擷取系統也必須符合需求。**

## Part 3. FFT：如何知道訊號包含哪些頻率？

我們已經知道如何在時間軸觀察訊號。

但有些異常不容易直接從波形判斷。例如，兩段訊號的振幅可能看起來相似，卻具有不同的頻率組成。

這時就可以使用 Fourier Transform。

### 3.1 傅立葉轉換的直覺

傅立葉分析的核心思想是：

複雜的訊號，可以透過不同頻率的正弦波與餘弦波來表示或近似。

例如：

\[ x(t)=\sin(2\pi50t)+0.5\sin(2\pi120t) \]

這個訊號同時包含：

50 Hz 成分，振幅為 1。

120 Hz 成分，振幅為 0.5。

直接觀察時間波形，可能不容易看出兩種成分。

但轉換到頻率領域後，就能找出主要頻率。

離散傅立葉轉換（DFT）可以寫成：

\[ X[k]= \sum_{n=0}^{N-1} x[n]e^{-j2\pi kn/N} \]

其中：

\(x[n]\)：輸入訊號。

\(N\)：樣本數。

\(k\)：頻率索引。

\(X[k]\)：對應頻率的複數係數。

實際程式通常使用 FFT（Fast Fourier Transform），這是一類高效率計算 DFT 的演算法。

對長度為 \(N\) 的訊號，典型 FFT 演算法的時間複雜度為：

\[ O(N\log N) \]

這比直接計算 DFT 的 \(O(N^2)\) 更有效率。

### 3.2 使用 SciPy 計算 FFT

Python 的 SciPy 提供 scipy.fft，包含 rfft、rfftfreq 等函式，適合分析實數輸入訊號。SciPy Documentation

安裝：

```
python -m pip install numpy scipy matplotlib
```

以下先分析同時包含 50 Hz 與 120 Hz 的訊號：

```
import numpy as npimport matplotlib.pyplot as pltfrom scipy.fft import rfft, rfftfreq# 取樣參數fs = 1000duration = 2.0N = int(fs * duration)t = np.arange(N) / fs# 建立兩種頻率的混合訊號signal = (    1.0 * np.sin(2 * np.pi * 50 * t)    + 0.5 * np.sin(2 * np.pi * 120 * t))# 計算實數輸入訊號的 FFTspectrum = rfft(signal)# 計算對應的頻率座標frequencies = rfftfreq(N, d=1 / fs)# 計算單邊振幅頻譜amplitude = np.abs(spectrum) / N# 將正頻率的振幅乘以 2# DC 與偶數長度訊號的 Nyquist 項不應乘以 2if N % 2 == 0:    amplitude[1:-1] *= 2else:    amplitude[1:] *= 2# 找出主要頻率peak_indices = np.argsort(amplitude[1:])[-2:] + 1
```

#### 預期輸出

```
Dominant frequencies:
50.00 Hz, amplitude = 1.000
120.00 Hz, amplitude = 0.500
```

圖中應該會在 50 Hz 和 120 Hz 附近看到明顯的峰值。

#### 這段程式有三個重點

**第一：rfft()**

對實數輸入訊號計算 FFT，利用頻譜的共軛對稱性，只回傳非負頻率部分。

**第二：rfftfreq()**

建立每個 FFT 頻率索引對應的實際頻率座標。

如果取樣率是 \(f_s\)，樣本數是 \(N\)，頻率解析度為：

\[ \Delta f=\frac{f_s}{N} \]

在本例中：

\[ \Delta f=\frac{1000}{2000}=0.5\text{ Hz} \]

因此，相鄰頻率格點相差 0.5 Hz。

**第三：振幅正規化**

直接計算 np.abs(spectrum)，得到的值並不會直接等於原始正弦波振幅。

對本例這種完整週期、頻率剛好落在 FFT 格點上的理想訊號，可以透過除以 \(N\)，再將正頻率的非 DC、非 Nyquist 項乘以 2，得到對應的單邊振幅。

對非整數週期、加窗訊號或其他情況，還需要考慮頻譜洩漏與窗函數的振幅校正。

## Part 4. 進階：為什麼只有 FFT 還不夠？

到目前為止，我們可以知道訊號中有 50 Hz 與 120 Hz 的成分。

但如果 50 Hz 只出現在前兩秒，120 Hz 只出現在後兩秒，單看整段訊號的 FFT，無法直接得知兩種頻率各自出現的時間。

這就是 FFT 作為整段訊號分析工具的限制之一。

如果需要同時了解「什麼頻率」與「什麼時候出現」，就可以使用 **短時傅立葉轉換（Short-Time Fourier Transform, STFT）**。

### 4.1 STFT 的基本概念

STFT 會將訊號切成多個有重疊的短時間片段，再對每個片段進行傅立葉轉換。

可以將它理解成：

原始訊號

```
    |
    v
```

切出第一個時間窗口

```
    |
    v
```

計算 FFT

```
    |
    v
```

窗口向前移動

```
    |
    v
```

再次計算 FFT

```
    |
    v
```

重複執行

```
    |
    v
```

組合成時頻圖

數學上，可以寫成：

\[ X(m,\omega)= \sum_n x[n]w[n-mH]e^{-j\omega n} \]

其中：

\(x[n]\)：原始訊號。

\(w[n]\)：窗口函數。

\(m\)：時間窗口索引。

\(H\)：每次窗口移動的樣本數。

\(\omega\)：角頻率。

不同時間窗口的頻率分析結果組合起來，就形成時頻表示。

### 4.2 什麼是 Spectrogram？

Spectrogram（頻譜圖）通常將時間放在 X 軸、頻率放在 Y 軸，再用顏色表示某個時間與頻率位置的能量或振幅大小。

這種表示方式常見於：

語音辨識。

音訊事件分類。

音樂訊號分析。

機械振動監測。

非穩態訊號與異常事件偵測。

在 Python 中，可以使用 SciPy 的 scipy.signal.stft() 計算 STFT，或使用 librosa 進行更完整的音訊分析。SciPy 的官方訊號處理教學涵蓋取樣、FFT 與訊號分析；librosa 則提供頻譜視覺化及音訊特徵處理工具。SciPy Documentation

### 4.3 完整實作：追蹤頻率隨時間變化

這次我們建立一段四秒的模擬訊號：

前兩秒：50 Hz。

後兩秒：120 Hz。

全程加入少量隨機雜訊。

接著比較整段 FFT 與 STFT 頻譜圖。

```
import numpy as npimport matplotlib.pyplot as pltfrom scipy.fft import rfft, rfftfreqfrom scipy.signal import stft# 固定亂數種子，方便重現結果rng = np.random.default_rng(42)# 取樣參數fs = 1000duration = 4.0N = int(fs * duration)t = np.arange(N) / fs# 建立隨時間改變頻率的訊號signal = np.zeros(N, dtype=np.float64)first_half = t < 2.0signal[first_half] = np.sin(    2 * np.pi * 50 * t[first_half])signal[~first_half] = np.sin(    2 * np.pi * 120 * t[~first_half])# 加入高斯雜訊signal += rng.normal(    loc=0.0,    scale=0.15,    size=N)
```

#### 預期結果

執行後會看到兩張圖：

**第一張：時間波形**

訊號會在兩秒附近由 50 Hz 切換到 120 Hz，但直接觀察波形不一定容易分辨這個變化。

**第二張：STFT 頻譜圖**

應該可以看到：

前半段在 50 Hz 附近有較強的頻率成分。

後半段在 120 Hz 附近有較強的頻率成分。

其他位置會出現較弱的能量，來源包括雜訊、窗口效應與頻率切換造成的頻譜擴散。

這就是 STFT 相較於單次 FFT 的優勢：它能呈現頻率成分隨時間的變化。

#### 參數應該怎麼選？

本例使用：

```
nperseg=256noverlap=192
```

在取樣率 1,000 Hz 的情況下，每個窗口涵蓋：

\[ T_w=\frac{256}{1000}=0.256\text{ 秒} \]

窗口移動的樣本數為：

\[ H=256-192=64 \]

也就是每次移動：

\[ T_H=\frac{64}{1000}=0.064\text{ 秒} \]

窗口之間有 75% 的重疊。

| **參數調整** | **影響** |
|---|---|
| 增加 nperseg | 通常改善頻率解析能力，但時間定位較不精細 |
| 減少 nperseg | 時間定位通常較精細，但頻率解析能力下降 |
| 增加 noverlap | 增加時間上的分析密度，但計算量也會增加 |
| 改用不同窗口 | 會改變頻譜洩漏與主瓣寬度等特性 |

這反映了時頻分析的一個重要取捨：**時間解析度與頻率解析度無法在固定條件下無限制地同時提升。**

另外，nperseg 是窗口長度，而不是實際取樣率。增加窗口長度不會讓原始訊號擁有更多真實資訊，只會改變頻譜分析方式。

## Part 5. 從傳統訊號處理走向 AI

現在，我們已經具備建立音訊或振動分析 Pipeline 的基本能力。

接下來可以將訊號處理與機器學習結合。

| **技術** | **方法類型** | **常見用途** | **注意事項** |
|---|---|---|---|
| FFT | 傳統訊號分析 | 頻率辨識、諧波分析 | 不直接呈現頻率發生的時間 |
| STFT | 時頻分析 | 非穩態訊號、音訊與振動事件 | 需要選擇窗口與重疊參數 |
| MFCC | 傳統音訊特徵 | 語音處理、音訊分類 | 並非所有音訊任務的最佳特徵 |
| CNN | 深度學習 | 對頻譜圖進行分類 | 需要合適的訓練資料與驗證 |
| Whisper | 預訓練語音辨識模型 | 語音轉文字 | 推論成本、語言與資料品質會影響結果 |

例如，OpenAI Whisper 是一個可實際使用的開源語音辨識系統，其官方 GitHub 專案包含模型使用方式與安裝說明。它不只是研究概念，但部署前仍須評估運算資源、延遲、語言需求及實際辨識品質。t.co

官方資源：

SciPy FFT 官方文件

SciPy 訊號處理教學

librosa 官方文件

OpenAI Whisper GitHub Repository

## Part 6. 工程應用：如何把今天的知識用在 PHM？

以設備健康監測為例，一個基本的訊號分析架構可以設計成：

```
Vibration Sensor
       |
       v
Data Acquisition
       |
       v
Signal Validation
       |
       v
Preprocessing
       |
       +----> Filtering
       |
       +----> Windowing
       |
       v
Feature Extraction
       |
       +----> RMS
       |
       +----> FFT Peaks
       |
       +----> Spectrogram
       |
       v
Anomaly Detection Model
       |
       v
Health Score / Alert
       |
       v
Maintenance Review
```

在這個架構中，FFT 和 STFT 都只是分析工具，不能單憑某個頻率峰值就直接斷定設備故障。

真正的 PHM 系統通常還需要：

**資料品質檢查：** 確認取樣率、時間戳、感測器飽和與缺失資料。

**特徵工程：** 計算 RMS、峰值、頻率峰值、頻帶能量等指標。

**基準建立：** 比較不同設備、不同轉速及不同運轉條件。

**模型驗證：** 使用歷史資料評估誤報、漏報與跨設備泛化能力。

**線上監測：** 檢查資料分布變化，並持續評估模型表現。

如果設備轉速會改變，頻率峰值也可能隨之移動，因此需要結合轉速資訊或適當的階次分析（Order Tracking），避免將正常工況變化誤判為異常。

這是從演算法範例走向工業應用時，非常重要的工程思維。

## Part 7. 今日練習

今天請完成以下兩個練習。

#### 練習一：改變取樣率與訊號頻率

將第一個 FFT 程式中的參數改成：

```
fs = 500frequency_1 = 50frequency_2 = 120
```

並確保取樣率、時間軸與訊號產生方式都一致。

思考：

Nyquist 頻率是多少？

120 Hz 是否仍然低於 Nyquist 頻率？

如果將第二個訊號頻率改成 280 Hz，會發生什麼事？

**提示：** 當取樣率只有 500 Hz 時，Nyquist 頻率是 250 Hz。280 Hz 已超過這個範圍，可能產生混疊。

#### 練習二：比較不同 STFT 窗口大小

在第二個完整程式中，分別測試：

```
nperseg=128noverlap=96
```

以及：

```
nperseg=512noverlap=384
```

比較兩張頻譜圖：

哪一張比較容易觀察短暫的頻率變化？

哪一張比較容易區分相近的頻率？

如果要偵測短暫的異常衝擊，窗口大小應該如何選擇？

**提示：** 不要只比較圖像是否漂亮，還要思考你的任務究竟需要更精細的時間定位，還是更精細的頻率區分。

## Part 8. 今日總結與下一步

今天從最基礎的正弦波開始，建立了數位訊號處理的重要觀念：

**Sampling：** 將連續訊號轉換成離散數值。

**Nyquist Frequency：** 理解取樣率與可分析頻率範圍的關係。

**FFT：** 將訊號轉換到頻率領域，找出主要頻率成分。

**STFT：** 分析頻率如何隨時間變化。

**工程應用：** 將訊號處理延伸到音訊、設備振動與 PHM。

### 建議的延伸閱讀

SciPy FFT 教學：深入理解 FFT、頻率格點與頻譜計算。

SciPy Signal Processing Tutorial：學習取樣、濾波與訊號處理基礎。

librosa 官方文件：進一步研究音訊特徵與頻譜視覺化。

OpenAI Whisper 原始碼：了解如何將預訓練語音辨識模型應用於實際系統。

**下一課預告：自然語言處理（NLP）入門——從 Tokenization、詞頻與 TF-IDF，到建立第一個文字分類器。**

我們會從不需要大型語言模型的傳統 NLP 方法開始，理解電腦如何將文字轉換成數值特徵，再逐步進入 Embeddings、Transformer 與 LLM。
