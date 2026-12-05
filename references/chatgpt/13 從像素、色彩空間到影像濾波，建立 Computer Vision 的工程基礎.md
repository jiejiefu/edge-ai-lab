# 13 從像素、色彩空間到影像濾波，建立 Computer Vision 的工程基礎

## 每日 Python AI 程式設計課程 #13：影像處理基礎與 OpenCV

### 從像素、色彩空間到影像濾波，建立 Computer Vision 的工程基礎

Computer Vision

入門 → 中階

Python 實作

25–30 分鐘

2026 年 10 月 30 日｜第 13 課｜OpenCV 4.12 文件、NumPy 2.5 文件

過去三堂課，我們主要研究 NLP、RAG、Hybrid Search 與 Reranking。

今天開始進入另一個重要領域：Image Processing & Computer Vision（影像處理與電腦視覺）。

這次不急著使用 YOLO 或 Vision Transformer，而是從最基本的影像資料結構開始。

你需要先真正理解：

一張圖片在 Python 裡面究竟是什麼？

RGB、BGR、Grayscale、HSV 有什麼差別？

為什麼影像可以透過矩陣運算進行處理？

Gaussian Blur、Median Blur、Bilateral Filter 分別解決什麼問題？

如何將這些技術應用到半導體晶圓、設備零件及工業視覺檢測？

### 1. 今日學習目標

完成本課後，你應該可以：

| **知識** | **學習成果** |
|---|---|
| Image Representation | 理解影像的 Tensor、Shape、Dtype |
| Color Space | 理解 RGB、BGR、Grayscale、HSV |
| NumPy | 透過陣列操作讀取及修改像素 |
| Image Filtering | 理解 Kernel、Convolution、Gaussian Filter |
| Noise Reduction | 比較 Gaussian、Median、Bilateral Filter |
| OpenCV | 建立可執行的影像處理 Pipeline |

### 2. 影像究竟是什麼？Image Representation

先從一個最基本的觀念開始：

電腦不認識照片，只認識數字。

一張 256 × 256 的灰階圖片，本質上是一個二維矩陣。

#### Grayscale Image：灰階影像

### 0

### 30

### 60

### 90

### 120

### 150

### 180

### 210

### 255

示意：每個像素是一個 0–255 的亮度數值。

0：黑色。

255：白色。

介於兩者之間：不同程度的灰色。

#### 2.1 彩色影像：RGB / BGR

彩色圖片通常使用三個 Channel：

Red：紅色

Green：綠色

Blue：藍色

每個像素都有三個數字：

```
pixel = [255, 0, 0]
```

但這裡有一個非常重要的細節：

OpenCV 預設讀取彩色圖片時，使用的是 BGR，而不是 RGB。

| **格式** | **第一個 Channel** | **第二個 Channel** | **第三個 Channel** |
|---|---|---|---|
| RGB | Red | Green | Blue |
| BGR | Blue | Green | Red |

因此：

```
# OpenCV 的 BGR 格式blue_pixel = [255, 0, 0]red_pixel = [0, 0, 255]
```

這個問題經常出現在 OpenCV 與 PyTorch、PIL、Matplotlib 整合時。

#### 2.2 NumPy 的影像資料結構

OpenCV 讀取圖片後，通常會得到一個 NumPy ndarray。

```
import cv2import numpy as npimage = np.zeros((256, 256, 3), dtype=np.uint8)print(image.shape)print(image.dtype)
```

輸出：

```
(256, 256, 3)
uint8
```

這三個維度代表：

\[ Image \in \mathbb{R}^{H\times W\times C} \]

H：Height，高度。

W：Width，寬度。

C：Channels，色彩通道數。

不同影像格式的 Shape

| **影像類型** | **Shape** |
|---|---|
| 256 × 256 灰階 | (256, 256) |
| 256 × 256 RGB | (256, 256, 3) |
| 256 × 256 RGBA | (256, 256, 4) |
| 256 × 256 × 3 批次影像 | (256, 256, 3) 單張 |

批次影像在深度學習中常另外增加 Batch 維度，例如 NCHW 或 NHWC。

NumPy 的 ndarray 支援多維索引、切片及向量化運算，是影像處理的重要基礎。

NumPy 科学计算库+1

#### 2.3 如何讀取單一像素？

```
# 取得 y=100, x=150 的像素pixel = image[100, 150]# 取得該像素的 B、G、Rblue, green, red = pixel# 取得整張圖片的第一個 Channelblue_channel = image[:, :, 0]
```

注意：Python 的影像索引是：

```
image[y, x]
```

不是 image[x, y]。

這個觀念在後續的物件定位、ROI（Region of Interest）與 Bounding Box 都非常重要。

### 3. Color Space：理解不同色彩空間

為什麼要有 RGB、Grayscale、HSV 這麼多種格式？

因為不同任務需要不同的影像表示方式。

A New Chaotic-Based RGB Image Encryption Technique Using a Nonlinear Rotational 16 × 16 DNA Playfair Matrix

RGB / BGR

保留彩色資訊，適合一般圖片顯示、影像分類與深度學習模型輸入。

Spindle for industrial machinery.Black and white toned

Grayscale

將三個顏色通道轉換為一個亮度通道，適合邊緣偵測、紋理分析與傳統影像檢測。

Colors in ArcGIS symbols

HSV

將顏色分為 Hue（色相）、Saturation（飽和度）、Value（明度），適合顏色分割與特定顏色物件追蹤。

#### 3.1 RGB 轉換為 Grayscale

常見的亮度轉換公式為：

\[ Y=0.299R+0.587G+0.114B \]

為什麼 Green 的權重最高？

因為這個公式近似人眼對不同顏色亮度的感知。

在 OpenCV 中：

```
gray = cv2.cvtColor(    image,    cv2.COLOR_BGR2GRAY)
```

#### 3.2 RGB 轉換為 HSV

HSV 可以讓我們更容易針對顏色進行篩選。

例如：

```
hsv = cv2.cvtColor(    image,    cv2.COLOR_BGR2HSV)
```

OpenCV 的 HSV 數值範圍：

| **Channel** | **意義** | **OpenCV 數值範圍** |
|---|---|---|
| H | Hue 色相 | 0–179 |
| S | Saturation 飽和度 | 0–255 |
| V | Value 明度 | 0–255 |

注意，OpenCV 的 Hue 範圍不是一般常見的 0–360 度，而是 0–179。

OpenCV Documentation

### 4. Image Filtering：影像濾波的數學原理

這是今天最重要的實作部分。

影像中經常包含 Noise，例如：

感測器雜訊。

光線不足造成的影像雜訊。

相機感光元件的隨機誤差。

工業設備拍攝環境中的干擾。

我們可以透過 Image Filtering 降低雜訊。

#### 4.1 Kernel 是什麼？

Kernel（卷積核）是一個小型矩陣，會在影像上逐步移動，利用周圍像素計算新的像素值。

假設我們使用一個 3 × 3 的平均濾波器：

\[ K=\frac{1}{9} \begin{bmatrix} 1&1&1\\ 1&1&1\\ 1&1&1 \end{bmatrix} \]

如果目前的像素周圍是：

\[ I= \begin{bmatrix} 10&20&30\\ 20&100&40\\ 30&40&50 \end{bmatrix} \]

那麼中央像素的新數值：

\[ I'(x,y)=\frac{10+20+30+20+100+40+30+40+50}{9} \]

\[ I'(x,y)=37.78 \]

原本中央像素是 100，經過平均後變成約 38。

這就是最基本的 Image Filtering。

OpenCV 的 filter2D() 可以實作自訂 Kernel，而 GaussianBlur、MedianBlur 等則提供更專門的濾波方法。

OpenCV Documentation+1

#### 4.2 三種重要濾波器

A. Gaussian Blur — 高斯濾波

PPT - EE 6358 Computer vision Image Filtering PowerPoint Presentation, free download - ID:3108647

Learn Noise Reduction and Smoothing | Image Processing with OpenCV

A novel hybrid fruit fly and simulated annealing optimized faster R-CNN for detection and classification of tomato plant leaf diseases | Scientific Reports

7

使用 Gaussian Distribution 作為權重，距離中央像素越近，通常權重越大。

\[ G(x,y)=\frac{1}{2\pi\sigma^2} e^{-\frac{x^2+y^2}{2\sigma^2}} \]

適合降低 Gaussian Noise，但也會模糊邊緣。

```
result = cv2.GaussianBlur(    image,    (5, 5),    sigmaX=1.2)
```

B. Median Blur — 中值濾波

MedicalImage Processing And MATLAB for Image Processing Medicine

Adding Custom Salt and Pepper Noise to Images | by Barira Khan Ghauri | Medium

Blur Filters with OpenCV | by Turgay Ceylan | Medium

8

取周圍像素的中位數，而不是平均值。

例如：

```
[10, 12, 11,
 13, 255, 12,
 11, 10, 12]
```

中央的 255 是異常亮點。中位數可以排除這種極端值。

```
result = cv2.medianBlur(    image,    5)
```

特別適合 Salt-and-Pepper Noise。

C. Bilateral Filter — 雙邊濾波

Image processing. Digital images are everywhere, from… | by Imane Abasalah | Medium

PPT - Edge Detection PowerPoint Presentation, free download - ID:2831252

PPT - Recent progress in optical flow PowerPoint Presentation, free download - ID:3887569

7

同時考慮空間距離與像素強度差異。

距離近，而且亮度或顏色相似的像素，才會有較大的權重。

```
result = cv2.bilateralFilter(    image,    d=9,    sigmaColor=50,    sigmaSpace=50)
```

適合希望降低雜訊、同時保留物體邊界的情境，但通常比一般 Gaussian Filter 慢。

OpenCV 官方文件也明確比較了這些濾波器的特性：Gaussian 適合 Gaussian Noise、Median 適合 Salt-and-Pepper Noise，而 Bilateral 能較好地保留邊緣。

OpenCV Documentation

#### 三種方法怎麼選？

| **雜訊 / 任務** | **優先嘗試** |
|---|---|
| Gaussian Noise | Gaussian Blur |
| Salt-and-Pepper Noise | Median Blur |
| 降噪但希望保留邊界 | Bilateral Filter |
| 簡單平滑 | Mean Filter |
| 強調邊緣 | 後續課程的 Sobel / Canny |

### 5. Python 實作：建立完整影像處理 Pipeline

今天不需要另外下載圖片，我們使用 NumPy 與 OpenCV 自動產生一張模擬工業影像，再加入兩種雜訊。

這樣你可以在任何電腦上重現相同的實驗。

#### 安裝環境

```
python -m pip install -U numpy opencv-python
```

建立：

```
lesson13_image_processing.py
```

#### 完整程式碼

```
import argparsefrom pathlib import Pathimport cv2import numpy as np# ============================================================# 1. 建立模擬工業影像# ============================================================def create_synthetic_image():    """    建立一張模擬工業零件的彩色圖片。    OpenCV 使用 BGR 色彩順序。    """    image = np.zeros((360, 520, 3), dtype=np.uint8)    # 深灰色背景    image[:] = (35, 35, 35)    # 模擬橘色工業零件    cv2.rectangle(        image,        (55, 55),        (225, 280),        (0, 140, 255),        -1    )    # 模擬綠色圓形元件    cv2.circle(        image,        (380, 150),
```

#### 執行方式

使用自動產生的測試圖片：

```
python lesson13_image_processing.py
```

使用自己的照片：

```
python lesson13_image_processing.py --image ./sample.png
```

#### 預期輸出

輸出目錄

```
lesson13_output/
├── 01_original.png
├── 02_grayscale.png
├── 03_hsv_orange_mask.png
├── 04_mean_filter.png
├── 05_gaussian_noisy.png
├── 06_gaussian_blur.png
├── 07_bilateral_filter.png
├── 08_salt_pepper_noisy.png
└── 09_median_blur.png
```

OpenCV Color Spaces and Conversion: An Introduction

Color Detection in OpenCV: A Hands-On Project to Master HSV Filtering | by Vinit Gupta | Medium

Image Segmentation Using Color Spaces in OpenCV + Python – Real Python

8

這次程式包含：

原始影像。

灰階轉換。

HSV 顏色分割。

Mean Filter。

Gaussian Noise。

Gaussian Blur。

Bilateral Filter。

Salt-and-Pepper Noise。

Median Blur。

#### 常見錯誤與注意事項

| **問題** | **原因** | **解決方式** |
|---|---|---|
| 圖片顏色不正確 | BGR / RGB 混淆 | 使用 cv2.cvtColor() |
| 圖片讀取失敗 | 路徑錯誤 | 檢查 cv2.imread() 是否回傳 None |
| 像素數值溢位 | uint8 數值範圍 0–255 | 運算前轉成 float32 |
| 濾波結果過度模糊 | Kernel 太大 | 調整 Kernel Size |
| HSV 找不到物件 | 色彩範圍不適合 | 調整 H、S、V 門檻 |
| 邊緣被破壞 | 選錯濾波器 | 嘗試 Median 或 Bilateral |

### 6. 進一步認識：從傳統影像處理走向 AI Computer Vision

今天學的 Gaussian、Median、HSV 等，屬於傳統影像處理方法，不需要訓練神經網路。

但現代 Computer Vision 已經發展到另一個層次。

### Computer Vision 技術發展地圖

成熟基礎技術

Classical Image Processing

OpenCV、Thresholding、Morphology、Sobel、Canny、Template Matching。

適合規則明確、光線可控、需要低延遲與可解釋處理的場景。

成熟深度學習應用

CNN / Object Detection

ResNet、YOLO 等，用於分類、物件偵測、缺陷辨識。

需要標註資料、訓練、驗證與部署最佳化。

研究與進階應用

Vision Transformer / Foundation Models

SAM 2、視覺語言模型、Promptable Segmentation。

可降低部分標註與開發成本，但不代表能直接取代領域驗證。

#### 值得認識的模型與工具

Computer Vision’s Impacts in 60 Applications | Ultralytics

Ultralytics YOLO26

可部署工具鏈

截至 2026-10-30，官方文件已提供 YOLO26 的物件偵測與 ONNX、TensorRT、OpenVINO 等匯出流程。適合進一步研究 Edge AI 影像檢測。

官方文件：Model Export

Ultralytics Docs+1

【画像解析】Segment Anything 2 （SAM2）の使い方｜Pythonで画像�E“®‰æ‚ðŽ©“®ƒZƒOƒ�ƒ“ƒg‚·‚éŽè�‡‚Ü‚Æ‚ß�yƒR�[ƒh—á•t‚«�z - ゆずかきのブログ

SAM 2

研究型 Foundation Model

Meta 於 2024 年發布，可透過點、框等提示分割圖片及影片中的物件。SAM 2.1 開發套件於 2024-09-30 公開。適合研究半導體影像的互動式標註與分割，但部署仍須評估 GPU、延遲及實際缺陷辨識品質。

官方 GitHub · 論文

GitHub+1

opencv icon

OpenCV

成熟生產工具

提供影像讀取、濾波、色彩轉換、幾何變換、邊緣偵測及影像分析。今天的程式就是使用這套工具。

OpenCV 4.12 Python Tutorials

OpenCV Documentation

我的建議：不要把所有問題都交給深度學習。

在工業影像應用中，傳統方法經常是更合理的第一步。當缺陷型態複雜、背景變動大，或需要辨識不規則的異常物件時，再評估深度學習模型。

### 7. 實際工程連結：半導體與 PHM

這一部分特別值得思考。

你過去的 Edge AI Platform 主要處理振動、FFT、RMS、Peak Frequency 等訊號。

現在加入影像後，可以把系統延伸為多模態工業診斷平台。

AI quality inspection for semiconductor and microchip manufacturing: a technical guide | Hypernology

apac.hypernology.net

#### 半導體影像處理應用

| **應用場景** | **影像處理技術** |
|---|---|
| Wafer Defect Inspection | Thresholding、Morphology、Segmentation |
| 晶圓表面刮痕 | Edge Detection、Texture Analysis |
| Die / Package 外觀檢測 | Object Detection、Classification |
| 焊點與封裝檢測 | ROI、輪廓分析、影像分割 |
| 設備零件磨損 | Image Registration、Anomaly Detection |

#### 如何與 PHM 整合？

想像設備在運作時，同時取得：

```
Vibration Sensor
       |
       v
RMS / FFT / Peak Frequency
       |
       +------------------+
                          |
Camera Image              |
       |                  |
       v                  |
OpenCV Preprocessing      |
       |                  |
       v                  |
Defect / Wear Detection   |
       |                  |
       +--------+---------+
                |
                v
        Multimodal Analysis
                |
                v
            AI Agent
                |
                v
      Maintenance Recommendation
```

例如：

振動 RMS 持續升高。

相機影像發現設備零件表面磨損。

AI Agent 將影像結果、感測器趨勢與歷史維護紀錄交叉分析。

系統提供有來源依據的異常摘要，交由工程師確認。

這就是從單純的 Predictive Maintenance 逐漸走向 Multimodal Industrial AI。

### 8. 今日實作挑戰

### 30 分鐘學習檢查表

完成 Image Representation

能夠解釋 Shape、Dtype、Channel，以及 BGR 和 RGB 的差別。

完成 Color Space Conversion

實際產生 Grayscale 與 HSV Mask。

比較三種濾波器

觀察 Gaussian、Median、Bilateral 的結果差異。

使用自己的圖片

透過 --image 參數輸入一張圖片，檢查影像處理輸出。

完成進度：0/4

#### 加分挑戰：自己調整濾波參數

嘗試將：

```
ratio = 0.02
```

改為：

```
ratio = 0.08
```

再比較：

```
median_3 = cv2.medianBlur(sp_noisy, 3)median_5 = cv2.medianBlur(sp_noisy, 5)median_7 = cv2.medianBlur(sp_noisy, 7)
```

觀察：

Kernel 越大，雜訊是否越容易消除？

零件邊緣是否也跟著消失？

哪一種設定最適合保留小型缺陷？

提示：濾波器不是越強越好。假如要偵測晶圓表面極細微的刮痕，過度平滑可能會直接把缺陷消除。

### 9. 官方學習資源

以下是今天值得收藏的官方資源，主要參考 OpenCV 4.12 與 NumPy 2.5 文件。

Quizlet Logo PNG, Vector (AI, EPS, CDR, PDF, SVG) - iconLogoVector

OpenCV — Image Processing

官方影像處理教學

包含色彩空間、濾波、Thresholding、Morphology、Contours、Histograms。

Numpy

NumPy — Array Fundamentals

NumPy 2.5 官方文件

理解 ndarray、Indexing、Slicing、Broadcasting 與向量化運算。

Ultralytics | 4YFN Barcelona 2026

Ultralytics — YOLO

官方文件

未來進入 Object Detection、Segmentation 與 Edge Deployment 的實作資源。

Update: Expanding access to Meta Segment Anything 2.1 on Amazon SageMaker JumpStart

Meta — SAM 2

官方 GitHub

研究 Promptable Segmentation、影像及影片分割。

### 10. 接下來的課程進度

今天正式開啟 Computer Vision 學習路線。接下來不會只是不斷介紹 OpenCV 函數，而是從數學原理、演算法到深度學習逐步建立能力。

### Computer Vision 學習路線

#13｜Image Representation & Filtering  
本日完成主題  
像素、色彩空間、Gaussian / Median / Bilateral。

#14｜Thresholding & Morphological Operations  
二值化、Otsu、Erosion、Dilation、Opening、Closing。

#15｜Edge Detection & Contours  
Sobel、Laplacian、Canny、輪廓與物件幾何分析。

#16｜Feature Extraction & Image Matching  
Harris、SIFT、ORB、Feature Matching。

#17｜Image Classification with CNN  
Convolution、Pooling、ResNet、Transfer Learning。

#18｜Object Detection with YOLO  
Bounding Box、IoU、NMS、mAP、模型部署。

#19｜Image Segmentation  
U-Net、Semantic Segmentation、Instance Segmentation、SAM。

#20｜Industrial Vision Mini Project  
整合實作  
建立一個簡易半導體表面瑕疵檢測 Pipeline，結合 OpenCV 與深度學習。

後續其他領域

Audio / Speech Processing：訊號、STFT、Spectrogram、Whisper。

NLP：Tokenization、Transformer、Fine-tuning。

AI Agents / LLM：Tool Calling、LangGraph、Memory、Multi-Agent。

綜合專案：多模態 Edge AI + PHM Agent。

今天最重要的觀念：影像處理不是從呼叫 YOLO 開始，而是從理解像素與數學運算開始。

當你能夠理解一張圖片如何表示、如何轉換、如何濾波，以及每種操作對資訊造成什麼影響，未來閱讀 CNN、Vision Transformer、SAM 或工業影像檢測系統時，就不會只是在使用模型，而是真正理解整個 Computer Vision Pipeline。
