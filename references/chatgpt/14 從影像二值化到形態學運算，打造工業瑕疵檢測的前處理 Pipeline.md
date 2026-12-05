
每日 Python AI 程式設計課程 #14：Thresholding & Morphological Operations
從影像二值化到形態學運算，打造工業瑕疵檢測的前處理 Pipeline
Computer Vision
Python 實作
入門 → 中階
25–30 分鐘
Algorithms for Vision-Based Quality Control of Circularly Symmetric Components("https://images.openai.com/static-rsc-4/s3SOA6jizoDaeTx7sl_RrRGCCukGnVsJvtQRbSOsL9pj0Jryi0gYtq26aONTdpBjv_lwlJ3_3cq4T581nTQc2mZ0EnQFQUQ0v5v_HP1IGw1g-2Lu55685LUoi2_xT6ccgNPO75WYF0WdPBAN0bYN3w1cpQysHS1bcM-4nn0qWuk?purpose=inline")



mdpi.com("https://www.mdpi.com/1424-8220/23/5/2539?utm_source=chatgpt.com")
2026 年 10 月 31 日｜第 14 課｜以 OpenCV 4.12 API 為主要實作基準
上一堂我們學習了：
	•	Image Representation：像素、Shape、Channel。  
	•	Color Space：RGB、BGR、Grayscale、HSV。  
	•	Image Filtering：Gaussian、Median、Bilateral Filter。  
今天繼續往下走。
假設你有一張半導體晶圓的照片，想要找出表面的刮痕、污點或異常區域。
直接將圖片交給 AI 模型之前，有沒有辦法先透過傳統演算法，把感興趣的區域從背景分離出來？
答案就是今天的主題：
Thresholding（二值化）＋ Morphological Operations（形態學運算）。

1. 今日學習目標
主題|學習成果|
Binary Thresholding|理解如何將灰階圖片轉成黑白遮罩|
Otsu Thresholding|自動尋找適合的全域閾值|
Adaptive Thresholding|處理不同區域光線不均勻的影像|
Erosion / Dilation|理解前景區域的縮小與擴張|
Opening / Closing|去除雜訊、填補物件內部孔洞|
Morphological Gradient|透過形態學運算取得物件輪廓|
Computer Vision Pipeline|建立一套簡單的工業影像前處理流程|
2. Thresholding：什麼是影像二值化？
先回顧上一堂課：
一張 Grayscale Image 的像素範圍通常是 0–255。
假設有一張圖片：
	•	黑色背景：20。  
	•	灰色區域：100。  
	•	白色物件：230。  
我們希望將圖片轉換成只有黑色與白色的影像。
這個過程稱為 Binary Thresholding。
2.1 Global Thresholding：全域閾值
假設我們設定閾值：
\[ T=120 \]
所有像素都使用相同的判斷條件：
\[ I'(x,y)= \begin{cases} 255 & I(x,y)>T\\ 0 & I(x,y)\leq T \end{cases} \]
簡單說：
	•	大於 120：白色。  
	•	小於或等於 120：黑色。  
互動式二值化實驗
Threshold
120

20
Black
50
Black
90
Black
110
Black
120
Black
130
White
150
White
180
White
220
White
250
White
白色表示通過閾值的像素，黑色表示未通過。
OpenCV 實作：
import cv2_, binary = cv2.threshold(    gray,    120,    255,    cv2.THRESH_BINARY)

其中：
	•	gray：輸入灰階圖片。  
	•	120：Threshold。  
	•	255：通過閾值後的最大像素值。  
	•	THRESH_BINARY：一般二值化。  
2.2 OpenCV 其他 Threshold Types
方法|判斷結果|
THRESH_BINARY|大於 T 為白色|
THRESH_BINARY_INV|大於 T 為黑色|
THRESH_TRUNC|大於 T 的值截斷為 T|
THRESH_TOZERO|小於等於 T 的值變成 0|
THRESH_TOZERO_INV|大於 T 的值變成 0|
特別注意 THRESH_BINARY_INV：
如果你的目標物件是黑色，而背景是白色，可以使用反向二值化，讓目標物件變成白色。
這樣在後續 Morphological Operations 中會比較直觀。

3. Otsu Thresholding：讓電腦自動尋找閾值
剛剛的問題是：
Threshold = 120 是我們自己決定的。
如果換一張圖片，亮度分布改變了，120 可能就不適合。
有沒有辦法自動尋找最佳 Threshold？
這就是 Otsu's Method。
3.1 Otsu 的數學概念
Otsu 的核心想法是：
將所有像素分成兩組：
	•	Class 1：低亮度像素。  
	•	Class 2：高亮度像素。  
希望兩組內部的差異越小越好。
數學上，Otsu 尋找使加權類內變異數最小的閾值：
\[ \sigma_w^2(T)= \omega_1(T)\sigma_1^2(T) + \omega_2(T)\sigma_2^2(T) \]
其中：
	•	\(\omega_1,\omega_2\)：兩組像素的比例。  
	•	\(\sigma_1^2,\sigma_2^2\)：兩組的變異數。  
演算法會測試不同閾值，找出使上述目標最小的 T。
3.3.9.7. Otsu thresholding — Scipy lecture notes("https://images.openai.com/static-rsc-4/5CMot8722mATurrNF528LeOfQCl1aceJuWVDWijl7kfKT73U48AZQAvjcMCeAl8Q2b4nH8GpVFKkFwIX-rbGMSCNLTbnRQPZYc1-hdauvpbitXNy1WeK3a8PW42RsPVJGqNU4ZLm-aK-g_2lhOV1FEEFL5AsQxjFpbvT0tYkNXo?purpose=inline")



pdebuyl.be("https://pdebuyl.be/tmp/sln/packages/scikit-image/auto_examples/plot_threshold.html?utm_source=chatgpt.com")
理想情況下，影像直方圖有兩個明顯峰值，分別代表背景與前景。
3.2 Python 實作
import cv2gray = cv2.imread(    "sample.png",    cv2.IMREAD_GRAYSCALE)# 先進行 Gaussian Blur，降低雜訊。blur = cv2.GaussianBlur(    gray,    (5, 5),    0)# Otsu 自動決定 Threshold。threshold_value, binary = cv2.threshold(    blur,    0,    255,    cv2.THRESH_BINARY + cv2.THRESH_OTSU)print("Selected Threshold:", threshold_value)

這裡有個重要細節：
threshold_value 是 OpenCV 回傳的實際閾值，而不是我們事先指定的 120。
什麼時候使用 Otsu？
適合：
	•	背景與物件亮度差異明顯。  
	•	Histogram 有明顯雙峰。  
	•	整張圖片光線相對一致。  
不適合：
	•	光線有嚴重局部變化。  
	•	背景亮度與物件亮度高度重疊。  
	•	影像包含多種複雜材質與紋理。  

4. Adaptive Thresholding：處理不均勻光線
這是今天非常重要的進階技術。
想像你用相機拍攝一片晶圓：
	•	左側受到較弱的光線。  
	•	右側受到較強的光線。  
	•	中間有一個需要辨識的微小缺陷。  
如果整張圖片只使用同一個 Threshold，可能造成：
	•	左側背景被誤認為物件。  
	•	右側缺陷無法被辨識。  
	•	二值化結果不完整。  
Adaptive Thresholding 就是為了解決這種問題。
4.1 核心原理
Global Threshold：
\[ T(x,y)=T \]
所有像素共用同一個閾值。
Adaptive Threshold：
\[ T(x,y)= \text{LocalMean}(x,y)-C \]
每個像素根據附近區域計算自己的 Threshold。
其中：
	•	LocalMean：周圍像素的平均值。  
	•	C：自行設定的常數。  
OpenCV 提供兩種主要方法：
方法|計算方式|
Adaptive Mean|周圍區域的平均值減去 C|
Adaptive Gaussian|周圍區域的高斯加權平均值減去 C|
Image Segmentation in Computer Vision [Updated 2024] | Encord("https://images.openai.com/static-rsc-4/rUwskDA_G4txpkimYJiNNQkuY2QFnMX0DxHde9C4fSpHfw8tY3_q7MTg3muCrUVP2grfzFZj415CL5qOr7WIJ-JSrKZrZ32yGe0SZFO_MAv7nVQyxrlnwLgRajVp64iYgbQgypDpBGZdWbSTMRFRc8BCvjjzDqxSsTXoN8As2ig?purpose=inline")



Thresholding 정리: Binary 이미지, Otsu vs Adaptive Threshold 차이



When a uniform threshold is not enough | by Sébastien Gilbert | TDS Archive | Medium("https://images.openai.com/static-rsc-4/eAlyDx7LrUwlpRTym1sGAxpTC5pIRlw-2IbBkv4wEXFB7x-1WkuSE2W3TALwBo7oXramF1OqlsJIzPrDDcrWgM22Qy3hYhXB48I20CAuiQZwGTeqSuziHjsBrzpVnRrbbhj3v-qEvsYP9toMc_3yjJR7fMU11nlNAGK-xO8Too4?purpose=inline")

5

4.2 Python 實作
# Adaptive Mean Thresholdingadaptive_mean = cv2.adaptiveThreshold(    gray,    255,    cv2.ADAPTIVE_THRESH_MEAN_C,    cv2.THRESH_BINARY_INV,    31,    7)# Adaptive Gaussian Thresholdingadaptive_gaussian = cv2.adaptiveThreshold(    gray,    255,    cv2.ADAPTIVE_THRESH_GAUSSIAN_C,    cv2.THRESH_BINARY_INV,    31,    7)

參數：
	•	31：Block Size，必須是大於 1 的奇數。  
	•	7：C，從區域平均值中減去的常數。  
Block Size 越大，參考的局部範圍越大；越小則越重視細節，但也可能對雜訊更敏感。
三種 Thresholding 比較
方法|閾值|光照變化|運算|
Global|手動設定|不擅長|低|
Otsu|自動全域|不擅長|低|
Adaptive|自動局部|較擅長|較高|
官方參考：OpenCV Image Thresholding("https://docs.opencv.ac.cn/4.12.0/d7/d4d/tutorial_py_thresholding.html?utm_source=chatgpt.com")。

OpenCV 计算机视觉库+1


5. Morphological Operations：形態學運算
現在我們已經有一張 Binary Image。
但是仔細觀察，通常還是會出現一些問題：
	•	物件周圍有零星白點。  
	•	物件內部有黑色小洞。  
	•	兩個物件之間有細小斷裂。  
	•	物件的邊緣不夠完整。  
這時候就需要 Morphological Operations。
核心概念：
利用一個小型幾何結構（Structuring Element），對影像中的物件形狀進行運算。
5.1 Structuring Element
Structuring Element 可以想成一個小型 Kernel。
例如 3 × 3：
\[ B= \begin{bmatrix} 1&1&1\\ 1&1&1\\ 1&1&1 \end{bmatrix} \]
OpenCV 可以建立不同形狀：
# 矩形rect = cv2.getStructuringElement(    cv2.MORPH_RECT,    (5, 5))# 十字形cross = cv2.getStructuringElement(    cv2.MORPH_CROSS,    (5, 5))# 橢圓形ellipse = cv2.getStructuringElement(    cv2.MORPH_ELLIPSE,    (5, 5))

Contrast Enhancement of Grayscale Images Using Morphological Operators | by Shivanee Jaiswal | TDS Archive | Medium("https://images.openai.com/static-rsc-4/Kdr8GXOsjDi0OD30kpokcCLjj6lBeRH6wq2UUFBRy33bnDmpCRUwAIDoA9PxTPP5eb8Ea49W7RqXTxZsYGO0lX6hCQ-2z7_oJA4zOCemYPw5a2YEoEu_vLhzDH8QE_3QtFMWfE6xPj03s4-Z4JwiHc9HmLnBu65Uf-xM-j6-ITw?purpose=inline")



medium.com("https://medium.com/data-science/contrast-enhancement-of-grayscale-images-using-morphological-operators-de6d483545a1?utm_source=chatgpt.com")
Kernel 的形狀會影響最後的結果，因此不能只考慮大小。
5.2 Erosion：侵蝕
Erosion 會讓白色前景區域縮小。
對二值影像來說，可以理解為：
只有 Kernel 覆蓋範圍內的像素全部都是白色，中央像素才保留為白色。
數學上：
\[ E(A,B)(x,y)= \min_{(i,j)\in B}A(x+i,y+j) \]
Scikit Image - Erosion("https://images.openai.com/static-rsc-4/RyJyUp2JJ6iE_jo9s-cZO9LgYbuhwnU3_-NcAxPNZj-jGZTFaRntoYbGORiM_1LzMptrRPTUm9wvGZ5YFR9pqJyhUSf374Rku_Jxr7RfzeEBX47bbukXl4t52HS3Btm037eMAgo5RLnf57bgMjls1m4MAA_sgSOKLpR0khTU_6Q?purpose=inline")



tutorialspoint.com("https://www.tutorialspoint.com/scikit-image/scikit-image-erosion.htm?utm_source=chatgpt.com")
Python：
kernel = cv2.getStructuringElement(    cv2.MORPH_RECT,    (3, 3))erosion = cv2.erode(    binary,    kernel,    iterations=1)

適合：
	•	移除小型白色雜訊。  
	•	分離相互接觸的物件。  
	•	縮小前景區域。  
缺點：太強的 Erosion 可能會讓細小缺陷直接消失。
5.3 Dilation：膨脹
Dilation 正好相反。
只要 Kernel 覆蓋範圍內存在白色像素，就可能將中央像素擴張成白色。
\[ D(A,B)(x,y)= \max_{(i,j)\in B}A(x+i,y+j) \]
Morphology Filters("https://images.openai.com/static-rsc-4/5IIYo1WQhS6CnQZ0daCd6wBj6J95r4wnif-wVvO_pvvSsMTcmB9sPujJoUP5Tb81-LsTNVRZ8J6gR5HXqQxhiM6CPutSytz9cFgNa23q6I9UDM-DoOBWDfDGFYbgxy1neKMYtdd-P27VAc9YYrDMJdeKLXZ1zl2D-GRlqlmINbs?purpose=inline")



theobjects.com("https://www.theobjects.com/dragonfly/dfhelp/2024-1/Content/Image%20Filtering/Morphology%20Filters.htm?utm_source=chatgpt.com")
Python：
dilation = cv2.dilate(    binary,    kernel,    iterations=1)

適合：
	•	填補小型間隙。  
	•	連接斷裂區域。  
	•	擴大物件輪廓。  

6. Opening & Closing：最實用的兩種組合
Erosion 和 Dilation 通常會組合起來使用。
這也是工業影像前處理最值得熟悉的兩種操作。
6.1 Opening：先侵蝕，再膨脹
\[ Opening(A,B)=(A\ominus B)\oplus B \]
流程：
Original Binary Image
         |
         v
      Erosion
         |
         v
      Dilation
         |
         v
     Opening
PPT - Regions and Binary Images PowerPoint Presentation, free download - ID:5800509("https://images.openai.com/static-rsc-4/MSS6p0_FQCzfO7Wmk64vyvoZ5Fs5LMqjRIHJl6UwF_FAbAhocowJDM-ILp6zkg5PBBXTnHVzCcHLxSt6z-vLzscedNHBZ7Gamj8c4P-ZllVtdqIoFuH5IrvQJCK0e5IVZDGq6TVM6V7KjG8FvZwl5jTlyvTcO1SjvAQcJ55yW3U?purpose=inline")



slideserve.com("https://www.slideserve.com/candid/regions-and-binary-images?utm_source=chatgpt.com")
它的主要用途是：
移除小型白色雜訊，同時盡量保留主要物件。
opening = cv2.morphologyEx(    binary,    cv2.MORPH_OPEN,    kernel)

6.2 Closing：先膨脹，再侵蝕
\[ Closing(A,B)=(A\oplus B)\ominus B \]
流程：
Original Binary Image
         |
         v
      Dilation
         |
         v
      Erosion
         |
         v
      Closing
PPT - Regions and Binary Images PowerPoint Presentation, free download - ID:5800509("https://images.openai.com/static-rsc-4/OMINHLVpnw2V4MBG7cyv4LndcbaLw_3mDbp9nHPOiyJBmlJMOAZIsXjV36-GW2ESxihDlgZxRqlUAsCVGsvcyI1sMDMlkXEORWfiQGtdadt75ip3Zeoqeg1gwE2Jp3Z2BODwWJU3Sq9hKwiUnBls_GcFd9rzlemElJVIDonaSmw?purpose=inline")



slideserve.com("https://www.slideserve.com/candid/regions-and-binary-images?utm_source=chatgpt.com")
它的主要用途是：
填補物件內部的小型黑色孔洞，以及連接細小斷裂。
closing = cv2.morphologyEx(    binary,    cv2.MORPH_CLOSE,    kernel)

Opening vs Closing
比較|Opening|Closing|
操作順序|Erosion → Dilation|Dilation → Erosion|
主要目的|移除白色雜點|填補黑色小洞|
前景效果|清除小型白色區域|填補小型黑色區域|
常見用途|去除灰塵、孤立雜訊|修補缺口、填補孔洞|

7. 進階：Morphological Gradient、Top Hat、Black Hat
除了剛剛的四種運算，還有三種值得認識。
Morphological Gradient
利用膨脹結果減去侵蝕結果：
\[ Gradient(A)=D(A)-E(A) \]
可以取得物件輪廓的近似邊界。
gradient = cv2.morphologyEx(    binary,    cv2.MORPH_GRADIENT,    kernel)

Top Hat
\[ TopHat(A)=A-Opening(A) \]
適合找出相對於周圍背景較亮的小型特徵。
Black Hat
\[ BlackHat(A)=Closing(A)-A \]
適合找出相對於周圍背景較暗的小型特徵。
例如：明亮金屬表面上的暗色凹陷、刮痕或小型污點。
這些方法可以用來做工業影像中的局部特徵強調。
官方文件：OpenCV Morphological Transformations("https://docs.opencv.org/4.12.0/d9/d61/tutorial_py_morphological_ops.html?utm_source=chatgpt.com")。

OpenCV+1


8. Python 完整實作：模擬半導體表面瑕疵檢測
今天我們建立一個比較接近真實工業影像的實驗。
不使用外部圖片，而是自行生成一張具有以下特徵的圖片：
	1	不均勻的背景照明。  
	2	模擬暗色瑕疵。  
	3	Gaussian Noise。  
	4	Salt-and-Pepper Noise。  
然後比較：
	•	Otsu Thresholding。  
	•	Adaptive Thresholding。  
	•	Morphological Opening。  
	•	Morphological Closing。  
安裝
pip install numpy opencv-python
建立：
lesson14_threshold_morphology.py
完整程式碼
import argparsefrom pathlib import Pathimport cv2import numpy as np# ============================================================# 1. Generate Synthetic Industrial Image# ============================================================def create_sample_image(seed=42):    """    建立模擬半導體表面影像。    背景具有不均勻照明，    暗色區域代表模擬表面缺陷。    """    height, width = 360, 520    # 建立由左至右逐漸變亮的背景。    gradient = np.linspace(        75,        205,        width,        dtype=np.float32    )    image = np.tile(        gradient,        (height, 1)    )    image = image.astype(np.uint8)

執行方式
python lesson14_threshold_morphology.py
也可以輸入自己的圖片：
python lesson14_threshold_morphology.py \
    --image sample.png \
    --output results
預期輸出
lesson14_output/
│
├── 01_original.png
├── 02_otsu_threshold.png
├── 03_adaptive_threshold.png
├── 04_morph_opening.png
├── 05_morph_closing.png
└── 06_morph_gradient.png
Thresholding 정리: Binary 이미지, Otsu vs Adaptive Threshold 차이



Binary images and Morphology - Computer Vision | PDF("https://images.openai.com/static-rsc-4/17hx6SdQnvba8_JlMN61wL381W2eTY7492iXynOlvdOA6UI1V9aHqZXsYroAh-lVXD40bGuzCzAqgLZemPS7Zjm2tMWi7WufwJ3dBJ-ggiCDw3Evyx3r31Qd-1Fp2LnQYVYkr-ikKHyEwnFGRTjxmxgm14zWHyfmfB8J_KXtBkk?purpose=inline")



2値画像の膨張・収縮② | 画像認識の技術ブログ | マクセルフロンティア株式会社

8

如何判斷結果好不好？
我們先不要急著追求 AI Accuracy。
先觀察三個指標：
	1	Noise Reduction：背景雜訊有沒有減少？  
	2	Object Preservation：真正的缺陷有沒有被保留下來？  
	3	Shape Preservation：缺陷原本的幾何形狀是否被破壞？  
尤其要注意：
假設一條晶圓刮痕只有 2 個像素寬，使用太大的 Opening Kernel，就可能直接把它消除。
這是工業影像處理中非常重要的工程取捨。

9. 延伸：傳統方法如何與 AI 模型結合？
今天的 Thresholding 與 Morphology 不需要訓練模型，屬於成熟的傳統 Computer Vision 技術。
但是在現代 AI 系統中，它們仍然有重要價值。
以下是截至 2026-10-31 值得認識的模型與工具。
Custom-Train Ultralytics YOLO26 for Instance Segmentation("https://images.openai.com/static-rsc-4/SV0K1FmuzU3Bjar561X8LKoiJY3aRW-1HuuJrykSaPWr1KT87-R9BFXhzS5ciQzeTarPGoV41fcymu9D38Kv3tWoWDw9sRP5rg8_JAanJz-uQxViGSQJAf5uFnDUP2jnU2GyKQL4tdUBXLFW85y-fIiFPtqr1pNHIvA2BpUu5MU?purpose=inline")



YOLO26 Segmentation
可部署模型工具鏈
Ultralytics 官方文件目前提供 YOLO26 Instance Segmentation，包括物件 Mask、分類及模型評估，也支援 ONNX、OpenVINO、TensorRT 等匯出格式。
適合進一步研究工業零件定位與瑕疵區域分割。
官方 Segmentation 文件

Ultralytics Docs+1


Interactive SAM2 Segmentation: Points, Boxes, and Masks | by Eran Feit | Image Segmentation tutorials | Feb, 2026 | Medium("https://images.openai.com/static-rsc-4/LQv7x7AESoS9Xef33DAlqrdW0DEUXW4caT4U2zplzxKG7uXkKyoK4E2TSn1veZDe6VBzrh2khIeSO6KweT43wYUo98aq8a49vr-ouNFyiN_yvy-YR8FEsQYurV-0YSuYz0xsNje4_QH8dFdjmv4iQvZaayL2V4tu300NTmA58aI?purpose=inline")



SAM 2 / SAM 2.1
Foundation Model / 研究應用
Meta 於 2024-07-29 發表 SAM 2，支援透過點、框等提示進行影像與影片分割。SAM 2.1 Developer Suite 於 2024-09-30 公開。
很適合研究如何降低半導體瑕疵影像的人工標註成本。
官方 GitHub · 論文("https://arxiv.org/abs/2408.00714?utm_source=chatgpt.com")

Research - AI at Meta+1

三個層次的技術定位
技術|定位|適合任務|
OpenCV Thresholding|成熟生產技術|背景分離、固定條件檢測|
Morphological Operations|成熟生產技術|遮罩清理、輪廓修補|
YOLO26-Seg|可部署深度學習工具鏈|多物件及缺陷分割|
SAM 2.1|Foundation Model / 標註輔助|互動式影像分割|
提醒：YOLO 預訓練模型並不代表能直接辨識半導體微小缺陷。仍需要領域資料、訓練或微調、獨立驗證，以及實際部署測試。
最值得學習的工程架構，是傳統影像處理與深度學習互相配合，而不是二選一。

10. 與 Edge AI / PHM 的實際連結
假設你正在開發一套 Semiconductor Equipment Inspection System。
可以設計如下：
Industrial Vision Pipeline
Industrial Camera
Wafer / Die / Equipment Image

Preprocessing
Grayscale → Gaussian Blur

Segmentation
Otsu / Adaptive Thresholding

Morphological Processing
Opening / Closing / Gradient

Defect Analysis
Area / Shape / Contour / Position

Edge AI Decision
Anomaly Detection / Event Reporting

PHM Agent
Sensor Data + Image Evidence + Maintenance History
例如：
	•	相機發現設備零件出現異常黑點。  
	•	Thresholding 找出疑似缺陷區域。  
	•	Morphology 清除孤立雜訊。  
	•	後續 Contour Analysis 計算缺陷面積與位置。  
	•	同時結合振動 RMS、FFT 與設備運轉紀錄。  
	•	AI Agent 整合資訊，提供維護建議。  
這樣就能將你原本熟悉的 Sensor-based PHM，擴展成 Multimodal PHM。

11. 今日練習題
Exercise：找出最佳影像前處理參數
任務： 使用今天的程式，測試不同 Adaptive Thresholding 參數與 Morphology Kernel。
1. 選擇 Block Size

11

21

31

51

2. 選擇 C
Threshold Constant
7


3. 選擇 Kernel Size

3 × 3

5 × 5

7 × 7

4. 選擇 Adaptive Method

Adaptive Mean

Adaptive Gaussian
對應 Python 參數
adaptive = cv2.adaptiveThreshold(    gray,    255,    cv2.ADAPTIVE_THRESH_GAUSSIAN_C    if "{method}" == "gaussian"    else cv2.ADAPTIVE_THRESH_MEAN_C,    cv2.THRESH_BINARY_INV,    {block},    {constant})kernel = cv2.getStructuringElement(    cv2.MORPH_ELLIPSE,    ({kernel}, {kernel}))

複製程式碼
思考問題：
	1	Block Size 從 11 增加到 51，結果有什麼變化？  
	2	C 越大，白色前景區域通常會如何變化？  
	3	Kernel 從 3 × 3 增加到 7 × 7，是否可能讓細小缺陷消失？  
	4	如果缺陷本身就是一個黑色小孔洞，使用 Closing 是否會造成誤判？  
參考解答方向：
	•	Block Size 太小：局部雜訊容易影響閾值。  
	•	Block Size 太大：局部適應能力下降，逐漸接近全域判斷。  
	•	C 增加：在本課使用 THRESH_BINARY_INV 的設定下，通常會讓更多像素成為白色前景。  
	•	Kernel 增加：形態學效果變強，但可能消除真正的微小缺陷。  
	•	Closing：可能把原本需要辨識的黑色缺陷孔洞填掉。  

12. 本日重點整理與下一課
今日知識地圖
Thresholding
將灰階轉換為二值遮罩
Global / Otsu / Adaptive
Morphology
調整影像物件的幾何形狀
Erosion / Dilation
Noise Cleaning
清除雜點及填補缺口
Opening / Closing
Feature Enhancement
強調邊緣及局部特徵
Gradient / Top Hat / Black Hat

Computer Vision 課程進度
	1	已完成 #13 Image Representation & Filtering 像素、Color Space、Gaussian、Median、Bilateral。  
	2	本日完成 #14 Thresholding & Morphological Operations 二值化、Otsu、Adaptive、Erosion、Dilation、Opening、Closing。  
	3	#15 Edge Detection & Contours Sobel、Laplacian、Canny、Contour Detection、Bounding Geometry。  
	4	#16 Feature Extraction & Image Matching Harris、SIFT、ORB、Feature Matching。  
	5	#17 CNN & Image Classification Convolution、Pooling、ResNet、Transfer Learning。  
	6	#18 Object Detection YOLO、IoU、NMS、mAP、Edge Deployment。  
	7	#19 Image Segmentation U-Net、Semantic Segmentation、Instance Segmentation、SAM。  
	8	#20 Industrial Vision Mini Project 整合專案 實際建立一套工業表面瑕疵檢測系統。  
官方參考資料
	1	OpenCV 4.12 — Image Thresholding("https://docs.opencv.ac.cn/4.12.0/d7/d4d/tutorial_py_thresholding.html?utm_source=chatgpt.com")  
	2	OpenCV 4.12 — Morphological Transformations("https://docs.opencv.org/4.12.0/d9/d61/tutorial_py_morphological_ops.html?utm_source=chatgpt.com")  
	3	OpenCV — Eroding and Dilating("https://docs.opencv.org/4.12.0/db/df6/tutorial_erosion_dilatation.html?utm_source=chatgpt.com")  
	4	Ultralytics — Instance Segmentation("https://docs.ultralytics.com/tasks/segment?utm_source=chatgpt.com")  
	5	Meta — SAM 2 Paper("https://arxiv.org/abs/2408.00714?utm_source=chatgpt.com")  

今天最值得記住的一句話：
Thresholding 決定哪些像素屬於目標，Morphology 決定如何整理這些目標的形狀。
下一堂我們將進一步研究 Edge Detection & Contours，學習 Sobel、Laplacian、Canny 等演算法，讓電腦不只知道哪裡有物件，還能找出物件的邊界、輪廓、面積與幾何特徵。
這將是從「影像前處理」走向「真正的工業視覺檢測」的重要一步。

