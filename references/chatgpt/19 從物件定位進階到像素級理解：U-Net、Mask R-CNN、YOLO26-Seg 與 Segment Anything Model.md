
每日 Python AI 程式設計課程 #19：Image Segmentation
從物件定位進階到像素級理解：U-Net、Mask R-CNN、YOLO26-Seg 與 Segment Anything Model
Computer Vision
Deep Learning
Image Segmentation
Python + PyTorch
Trinetra AI Solutions Pvt Ltd("https://images.openai.com/static-rsc-4/y_D4XCBDuTqUFMLHAVTcBAoYBXhgzHgQ95CAYVXdKXyuskZ4WZ6MU3KZmUlCADny0LHJuWO1Mvo_72_OKCXlcVYNazmiPIzijAgFLR50eP6KF46gsarhSgKPVINaPAA2Oc8tU73PRimMLAVPJFYTeOLAUUpWtpgVmGnAOlXz7Kg?purpose=inline")



trinetraaidata.com("https://trinetraaidata.com/?utm_source=chatgpt.com")
2026 年 11 月 5 日｜第 19 課
預計 25–30 分鐘
上一堂 #18，我們學會了 Object Detection，透過 YOLO 找出物件的 Bounding Box。
但想像一個半導體瑕疵檢測情境：
	•	Scratch（刮傷）可能是細長、不規則的形狀。  
	•	Crack（裂痕）可能只有幾個 Pixels 寬。  
	•	Contamination（異物）可能是不規則的區域。  
	•	Particle（微粒）可能與周圍背景顏色非常接近。  
如果只用 Bounding Box 框住它們，會有一個問題：
我們知道瑕疵在哪裡，卻不知道瑕疵實際佔據哪些 Pixels。
這就是 Image Segmentation 要解決的問題。
今天的學習路線：
Image Classification
       ↓
Object Detection
       ↓
Image Segmentation
       ↓
Pixel-level Understanding
       ↓
Industrial Vision Inspection

1. 今日學習目標
完成今天課程後，你應該能夠：
主題|學習目標|
Image Segmentation|理解像素級分類|
Semantic Segmentation|區分不同像素的語意類別|
Instance Segmentation|區分同類別的不同物件|
U-Net|理解 Encoder-Decoder 架構|
Skip Connection|理解如何保留空間資訊|
Mask R-CNN|理解 Detection + Segmentation|
Dice / IoU|評估 Segmentation 品質|
YOLO26-Seg|實際執行預訓練分割模型|
SAM 3.1|認識 Promptable Segmentation|
Edge AI|將模型整合進工業視覺系統|
2. 三種重要的 Segmentation
這是今天最重要的概念。
2.1 Semantic Segmentation：語意分割
Perception("https://images.openai.com/static-rsc-4/GdkHg8kCscCb_32oAxmh5nHuub9uCDWT0An806E0pMQPiScgTU5W9CKVFX-uE-8FHdOyUhGAZM1Rh0ONhg5rDKDMWmD6JC872VO7Nrh9X5AeFrouL7I3bUMV8Bq21rwJWq0FerqQqplx40ZR4Cj-WUBPLOhvZXfGCzfRmlsdckQ?purpose=inline")



stevengong.co("https://stevengong.co/notes/Perception?utm_source=chatgpt.com")
Semantic Segmentation 的任務是：
判斷每一個 Pixel 屬於哪一個類別。
例如一張道路影像：
Pixel Classification:

Sky       → Class 0
Road      → Class 1
Building  → Class 2
Car       → Class 3
Person    → Class 4
假設影像大小為：
\[ H=480,\quad W=640 \]
模型輸出可能是一張：
\[ Mask\in\mathbb{R}^{480\times640} \]
每個 Pixel 都有自己的 Class ID。
例如：
semantic_mask = [    [0, 0, 0, 1, 1],    [0, 0, 2, 2, 1],    [3, 3, 2, 2, 1]]

注意：這只是示意矩陣。
如果圖片中有兩台車，Semantic Segmentation 會把兩台車都標記成 Car，不會自動區分是哪一台車。
2.2 Instance Segmentation：實例分割
Panoptic Segmentation: Unifying Semantic and Instance Segmentation | DigitalOcean("https://images.openai.com/static-rsc-4/YxRxKpf9bWVAirC3S4mXOzDZQ9EwbOSub5JpSdgOx5G9pK0kIsqrlWNwVO2U_6FJ9JwsqeKU3aeWJ2xOiITJqkNGhPOW2n58qUSZo82B0w4foRCajci6YxUY26m6D4dUuCJob6wfEI0fuCGXGEUCCns5Seoc8yS1vh0K99R5CIE?purpose=inline")



digitalocean.com("https://www.digitalocean.com/community/tutorials/panoptic-segmentation?utm_source=chatgpt.com")
Instance Segmentation 不只知道物件屬於哪個類別，還要區分不同的物件實例。
例如：
Car #1 → Mask 1
Car #2 → Mask 2
Car #3 → Mask 3
Person #1 → Mask 4
Person #2 → Mask 5
每個物件都有自己的 Mask。
這種方式非常適合：
	•	工業瑕疵個別定位。  
	•	晶圓表面異物數量統計。  
	•	零件尺寸與面積測量。  
	•	物件追蹤與機器人視覺。  
2.3 Panoptic Segmentation：全景分割
Image Segmentation For Computer Vision | TELUS Digital("https://images.openai.com/static-rsc-4/h73oTEqRpsQsdkxSdNiO7VdQ4ckE1vy1LiQEZa0nvADOdNna06Q5CTRcHRhqtBaG1LH_9f_FvS6uhMio7JfXwL4UwsbVO4YzCGWOG5eDKXI4AM2MSFWZw4SnFQvndWXbAjVR1QT3Jph09veLzrWLHve8vjti3KhiN3_-Atg7XIg?purpose=inline")



telusdigital.com("https://www.telusdigital.com/insights/data-and-ai/article/guide-to-image-segmentation?utm_source=chatgpt.com")
Panoptic Segmentation 結合：
	•	Semantic Segmentation：背景及場景語意。  
	•	Instance Segmentation：可以區分的個別物件。  
例如：
Background:
    Sky
    Road
    Building

Individual Objects:
    Car #1
    Car #2
    Person #1
    Person #2
三者比較
比較|Semantic|Instance|Panoptic|
Pixel-level Classification|✓|✓|✓|
區分不同物件實例|✗|✓|✓|
背景語意理解|✓|非主要任務|✓|
複雜度|中|中～高|高|
常見應用|場景理解|瑕疵定位|自動駕駛|
今天的實作以 Instance Segmentation 為主，並透過 U-Net 理解 Semantic Segmentation。

3. 基礎方法：Traditional Image Segmentation
在 Deep Learning 出現以前，我們就能透過影像處理進行分割。
其中最重要的基礎方法之一：
Thresholding（閾值分割）。
假設圖片是灰階影像：
\[ I(x,y)\in[0,255] \]
我們設定 Threshold \(T\)：
\[ M(x,y)= \begin{cases} 1 & I(x,y)>T\\ 0 & I(x,y)\leq T \end{cases} \]
每一個 Pixel 根據亮度被分成前景或背景。
Belajar Segmentasi Citra Digital: Dari Thresholding sampai Watershed dengan Python | Medium("https://images.openai.com/static-rsc-4/AitmUoudPr3-_XF7dn67P38a6X0aji_1V_LUvnCrgXJ0hKdXxgCGAphv_NEBexjFZvVcZwKOm4OczOP9EdOq7TOCOJkT3hZpaz9rqbxICmaNeA95fDVBjhxN9EAOBrQ0Nk6MiUn3roahmN33c56oMbfX1eJZ3XO1N2ANuscpIwQ?purpose=inline")



medium.com("https://medium.com/%40naufal_alfi_rabani/belajar-segmentasi-citra-digital-dari-thresholding-sampai-watershed-dengan-python-47e44ae1b147?utm_source=chatgpt.com")
3.1 Otsu's Thresholding
Otsu 是一種自動選擇全域 Threshold 的方法。
它會根據灰階直方圖，尋找能夠讓兩個分群具有較低類內變異的閾值。
\[ \sigma^2_{between} = \omega_0\omega_1(\mu_0-\mu_1)^2 \]
其中：
	•	\(\omega_0,\omega_1\)：兩個灰階群組的比例。  
	•	\(\mu_0,\mu_1\)：兩個群組的平均灰階值。  
Otsu 會尋找使類間變異最大的 Threshold。
它適合前景與背景灰階分布具有一定區別的影像，但對複雜光照、紋理與低對比度影像不一定有效。

OpenCV Documentation

3.2 Python 實作：使用 OpenCV
安裝：
pip install opencv-python numpy
為了讓程式可以直接執行，我們先建立一張模擬工業影像。
import cv2import numpy as np# ==========================================# 1. Create a synthetic grayscale image# ==========================================image = np.full(    (320, 480),    220,    dtype=np.uint8)# Draw two dark objectscv2.circle(    image,    (150, 160),    55,    60,    -1)cv2.rectangle(    image,    (280, 100),    (390, 220),    90,    -1)# Add Gaussian noiserng = np.random.default_rng(42)noise = rng.normal(

預期輸出：
Otsu Threshold: 約 150
Foreground ratio: 約 0.15
實際 Threshold 和比例會依 OpenCV 版本及影像運算結果略有差異。
產生：
	•	original.png：原始灰階影像。  
	•	segmentation_mask.png：二值分割結果。  
3.3 傳統方法的限制
問題|說明|
光線變化|同一個物件可能有不同亮度|
低對比度|前景和背景難以區分|
複雜紋理|容易產生錯誤分割|
重疊物件|不容易區分不同 Instance|
不規則形狀|需要額外影像處理|
因此，我們需要 Deep Learning。

4. U-Net：影像分割的重要經典架構
必學架構
UNet and its Family: UNet++, Residual UNet, and Attention UNet("https://images.openai.com/static-rsc-4/biSC8eXAdxMwf_F9qB0r55yuOsQDI4reYL0hlItP8G_yJslNBulmHu3rsV0B7eWFW00_aMDrPsxsvlHdJ99XLD_S-WK3EbJmEaG53ewCu2MS4jWG5tf8rADaczFLLs59WTjRHMvNQKxgQRWxb6LGKY1-NY2IH93k0KyQO8DQNf0?purpose=inline")



vizuaranewsletter.com("https://www.vizuaranewsletter.com/p/unet-and-its-family-unet-residual?utm_source=chatgpt.com")
U-Net 由 Olaf Ronneberger、Philipp Fischer、Thomas Brox 提出，論文發表於 2015 年 5 月 18 日，原本應用於 Biomedical Image Segmentation。

DOI+1

U-Net 的架構非常值得理解，因為它是很多影像分割模型的重要基礎。
4.1 Encoder：提取特徵
Encoder 負責：
	•	Convolution。  
	•	ReLU。  
	•	Max Pooling。  
	•	Feature Extraction。  
隨著網路深入：
Input Image
    ↓
512 × 512
    ↓
256 × 256
    ↓
128 × 128
    ↓
64 × 64
    ↓
32 × 32
空間解析度逐漸降低，但 Feature Channels 通常增加。
這讓模型能理解較大範圍的上下文資訊。
例如：
	•	一個物件的整體形狀。  
	•	物件周圍的環境。  
	•	物件與背景的關係。  
4.2 Decoder：恢復空間解析度
Decoder 會逐漸將 Feature Map 放大：
32 × 32
    ↓
64 × 64
    ↓
128 × 128
    ↓
256 × 256
    ↓
512 × 512
最後產生 Pixel-level Prediction。
但這裡有一個問題：
Pooling 會降低空間解析度，可能讓細節資訊流失。
4.3 Skip Connection：U-Net 的關鍵
U-Net 將 Encoder 早期的 Feature Maps 傳遞到 Decoder 對應的階段。
Encoder                  Decoder

512 × 512 ───────────────→ 512 × 512
      ↓                          ↑
256 × 256 ───────────────→ 256 × 256
      ↓                          ↑
128 × 128 ───────────────→ 128 × 128
      ↓                          ↑
 64 × 64 ───────────────→ 64 × 64
      ↓                          ↑
              Bottleneck
透過 Skip Connection，Decoder 不必完全依靠低解析度特徵重建物件邊界。
這對於細小瑕疵尤其重要。
4.4 U-Net 的優缺點
優點|限制|
適合 Pixel-level Prediction|模型需要像素級標註|
Encoder-Decoder 結構清楚|高解析度影像耗費記憶體|
Skip Connection 保留細節|小資料集容易過度擬合|
適合醫療與工業影像|需要依任務設計模型|
如果你的任務是晶圓表面 Scratch / Crack 的精確形狀分析，U-Net 是非常值得建立的第一個 Deep Learning Baseline。

5. Segmentation Loss：如何訓練模型？
Segmentation 和 Classification 有一個很大的差異：
Classification 主要評估整張圖片的預測結果。
Segmentation 則要逐一考慮每個 Pixel。
5.1 Binary Cross Entropy
對於二元分割：
	•	1：Foreground。  
	•	0：Background。  
BCE Loss：
\[ L_{BCE} = -\frac{1}{N} \sum_{i=1}^{N} [y_i\log(p_i)+(1-y_i)\log(1-p_i)] \]
其中：
	•	\(y_i\)：Ground Truth。  
	•	\(p_i\)：模型預測的機率。  
	•	\(N\)：Pixel 數量。  
5.2 Dice Score
Dice 是分割領域常見的重要指標：
\[ Dice= \frac{2|P\cap G|} {|P|+|G|} \]
其中：
	•	\(P\)：Prediction Mask。  
	•	\(G\)：Ground Truth Mask。  
範圍：
\[ 0\leq Dice\leq1 \]
Dice|表示|
0|完全沒有重疊|
0.5|重疊程度較低|
0.8|分割品質較好|
1.0|完全重合|
5.3 Dice Loss
因為我們希望 Dice 越高越好，所以可以定義：
\[ L_{Dice}=1-Dice \]
實際訓練時，也可以結合 BCE：
\[ L=L_{BCE}+\lambda L_{Dice} \]
這樣能同時考慮 Pixel-level Classification 與區域重疊程度。
5.4 Python：實作 Dice 與 IoU
import numpy as npdef calculate_dice(pred, target, eps=1e-7):    # Convert masks to boolean arrays    pred = np.asarray(pred) > 0    target = np.asarray(target) > 0    # Intersection    intersection = np.logical_and(        pred,        target    ).sum()    # Dice coefficient    dice = (        2 * intersection + eps    ) / (        pred.sum() + target.sum() + eps    )    return dicedef calculate_iou(pred, target, eps=1e-7):    pred = np.asarray(pred) > 0    target = np.asarray(target) > 0    intersection = np.logical_and(        pred,        target    ).sum()

預期輸出：
Dice: 0.8
IoU: 0.6667
兩者有以下關係：
\[ Dice=\frac{2IoU}{1+IoU} \]
所以 Dice 和 IoU 並不是完全獨立的指標。
工業應用注意：
假設瑕疵只佔整張影像的 0.1%，即使模型把全部 Pixels 都預測成 Background，也可能有非常高的 Pixel Accuracy。
但這樣的模型完全沒有用。
因此，評估工業瑕疵分割時，應該同時觀察 Dice、IoU、Recall、Precision，以及每一種瑕疵的獨立表現。

6. 進階架構：Mask R-CNN
Distributed Mask RCNN training with Amazon SageMakerCV | Artificial Intelligence("https://images.openai.com/static-rsc-4/HnOfdkDPpGcxGhnm7kHw2u-O5IyTuXQNNdK6eoXZaU39hUH5Lvh1RFUu2K9ZGoRGjsuxeitCyEruwdST-oOYe5RLA6jb2JcQ1SSf4rBEDm0tnqHX7rcnaFILOXUihHfKOiZUnUdIgZDJKNjb18mLvWjU7T-eDjk5HTzUaHwJkw8?purpose=inline")



aws.amazon.com("https://aws.amazon.com/blogs/machine-learning/distributed-mask-rcnn-training-with-amazon-sagemakercv/?utm_source=chatgpt.com")
Mask R-CNN 是 Instance Segmentation 的經典架構。
它可以視為 Faster R-CNN 的延伸。
原本 Faster R-CNN 主要輸出：
Object Class
Bounding Box
Confidence
Mask R-CNN 多增加一個 Mask Branch：
Input Image
     ↓
Backbone
     ↓
Feature Pyramid
     ↓
Region Proposal Network
     ↓
ROI Align
     ↓
 ┌──────────┬──────────┬──────────┐
 │ Class    │ BBox     │ Mask     │
 │ Head     │ Head     │ Head     │
 └──────────┴──────────┴──────────┘
     ↓
Instance Segmentation
ROI Align 是什麼？
ROI Align（Region of Interest Align）負責從 Feature Map 擷取物件區域特徵。
它改善了早期 ROI Pooling 的座標量化問題，讓區域特徵能更精確對齊。
這對精細 Mask Prediction 很重要。
U-Net vs Mask R-CNN
項目|U-Net|Mask R-CNN|
主要用途|Semantic Segmentation|Instance Segmentation|
架構|Encoder-Decoder|Two-stage Detector|
Bounding Box|非必要|有|
Instance 分離|需額外處理|原生支援|
適合|連續區域、醫療、表面分割|多物件個別定位|

7. 2026 值得認識的 Segmentation 模型
這裡區分三個層次：經典方法、目前可部署模型，以及前沿 Foundation Model。
Symmetry Breaking in the U-Net: Hybrid Deep-Learning Multi-Class Segmentation of HeLa Cells in Reflected Light Microscopy Images("https://images.openai.com/static-rsc-4/zRhXk8ZJdEPcYRkZUxMu2oDLPMMtPXgq8lleg-EjdFjTMkdhvS0do5qZGTv0uvRwdRlTZeJGIIbZqEIkm3FSgQq8RLeMc0eDA69J-U5fZJcvD_vySOYVWcAUpJDiTP1EYTy26Ek_qaHeg8Cyr8-Mm1oojTwEGMkvrlnmYamjIWg?purpose=inline")



U-Net
成熟經典架構
2015 年提出
適合專用資料集、醫療影像、半導體表面瑕疵分割。通常需要自行訓練或 Fine-tune。

Train a YOLO26 Instance Segmentation Model with Custom Data("https://images.openai.com/static-rsc-4/TmVlrPlLWb86d3wBuAXsupMIStn6WMgjOJ0_M4GKC5udlc4AE3LtKuCLM95Kqwj5ouUqvGIDwUUoTG6WKuOzezs2b5LUvDs7DeZi2AeHor2RpcbQ0u0LE9oHJHqnxVRkR2RFAkLcxVAALrrX3dLYgDaSki7F4jqBPO4d1Kj9TyU?purpose=inline")



YOLO26-Seg
可訓練與部署
2026 年 1 月 YOLO26 系列發布
提供 Instance Segmentation 預訓練權重，可直接推論、Fine-tune 和匯出 ONNX 等格式。

Ultralytics Docs+1


Breaking the boundaries of Segmentation | by Sudharshan Reddy Thammaiahgari | Medium("https://images.openai.com/static-rsc-4/1tWhHpLCykd8z5knT3F5KxJRr7rl0es55ig4QQkLIbLR2--8EgWOk2mK09fiYQr0fxmI7aPNxvnmmqCjyVeKLPtsgJBHTJTCkTX8JrZpo2VTmr48w7579NZZSGdz78PWohIXwpznVKPrPMn_9z71eZ25OVgzyyVsMctcia7L3UE?purpose=inline")



SAM 3.1
前沿 Foundation Model
2026 年 3 月 27 日 SAM 3.1 更新
支援文字、點、框等提示方式進行分割，並改進影片中的多物件追蹤效率。

Meta AI+1

SAM 3.1 有什麼特別？
傳統 U-Net：
Image
  ↓
Trained Model
  ↓
Segmentation Mask
SAM 3.1：
Image / Video
      +
Text Prompt / Point / Box
      ↓
SAM 3.1
      ↓
Promptable Segmentation
      ↓
Mask + Object Tracking
例如：
Prompt: "red car"
模型可以根據文字提示找出符合條件的物件並產生 Mask。
SAM 3.1 的 Object Multiplex 技術讓多個物件可以共同處理。Meta 在 2026 年 3 月 27 日的更新中，報告在單張 H100 GPU 上處理中等數量物件時，影片處理吞吐量可從 16 FPS 提升到 32 FPS。這是官方特定測試條件下的數據，不應直接視為一般 Edge Device 的效能。

Meta AI

另外，SAM 3.1 的官方程式庫列出 Python 3.12、PyTorch 2.7 以上及 CUDA 12.6 以上等環境需求，模型權重取得也有授權及存取條件。它是值得研究的模型，但不能直接等同於輕量化、即插即用的工業 Edge AI 模型。

GitHub


8. 今日完整實作：YOLO26 Instance Segmentation
Hands-on Project
今天使用 YOLO26-Seg，實際將物件偵測進一步轉換成 Pixel-level Mask。
8.1 安裝環境
pip install -U ultralytics opencv-python numpy
8.2 載入模型
使用官方提供的 COCO 預訓練權重：
from ultralytics import YOLOmodel = YOLO("yolo26n-seg.pt")

這是 Nano 版本，適合先學習完整推論流程。
8.3 執行 Segmentation
TensorRT YOLOv8 Instance Segmentation | by Matteo Mendula | Medium("https://images.openai.com/static-rsc-4/Q-LE8DW3Sh1K3fA4tJHaBbKtXXzspHBaMDZATneZ46EfAygdzntyWGpNFVmcKz9o6zwbiTHmHSoXBAUJp86hEFMCHFESLx556x09_7DmNb3KY8WwFY6jeH1ZGyzHtWKCCNVg44UPdeDkTdC_NaYxGcjASI-JL8xki25dl4pMXqM?purpose=inline")



medium.com("https://medium.com/%40mattemendu/tensorrt-yolov8-instance-segmentation-3665a31d6136?utm_source=chatgpt.com")
import cv2import numpy as npfrom ultralytics import YOLO# ==========================================# 1. Load pretrained segmentation model# ==========================================model = YOLO("yolo26n-seg.pt")# ==========================================# 2. Input image# ==========================================image_url = "https://ultralytics.com/images/bus.jpg"# ==========================================# 3. Run segmentation# ==========================================results = model.predict(    source=image_url,    conf=0.25,    imgsz=640,    verbose=False)# ==========================================# 4. Process results# ==========================================

執行：
python segmentation.py
第一次執行會下載預訓練模型。
預期輸出：
Number of masks: N

Saved: mask_0.png
Saved: mask_1.png
Saved: mask_2.png

Segmentation completed!
N 會依實際偵測結果而定。
產生的檔案：
檔案|內容|
segmentation_result.jpg|所有物件的彩色 Mask 與標註|
mask_0.png|第一個物件的 Binary Mask|
mask_1.png|第二個物件的 Binary Mask|
mask_2.png|第三個物件的 Binary Mask|
8.4 理解 YOLO Segmentation 輸出
這裡與上一堂的 Detection 有很大差異。
上一堂：
result.boxes

今天：
result.masks

官方 API 中常用的輸出：
Attribute|意義|
result.boxes|Bounding Boxes|
result.masks.data|Binary Masks|
result.masks.xy|Pixel-level Polygon|
result.masks.xyn|Normalized Polygon|
result.names|Class ID 對應的類別名稱|
每個 Instance 都有對應的 Mask、Class、Confidence 及 Bounding Box。

Ultralytics Docs

重要陷阱：
	1	result.masks 可能是 None，代表沒有偵測到 Mask。  
	2	Mask 的解析度可能與原始圖片不同，若要疊回原始影像，需要確認尺寸並正確 Resize。  
	3	模型使用 COCO 預訓練權重，不能期待它直接辨識所有半導體瑕疵。  
	4	mask > 0 只是二值化輸出，不能直接當成經過產線驗證的精確瑕疵邊界。  

9. 工業應用：如何將 Segmentation 用於半導體瑕疵分析？
這是今天最值得思考的實務部分。
假設 AOI 系統拍攝了一張 Wafer Surface Image。
CMC | Free Full-Text | Attention-Enhanced YOLOv8-Seg with WGAN-GP-Based Generative Data Augmentation for High-Precision Surface Defect Detection on Coarsely Ground SiC Wafers("https://images.openai.com/static-rsc-4/SVY-BPt2sTyxY_bMMFrqvEpNgQaDjDbrqUjAJ05Hc8tl3YED_gRi5Hlwk1kDO0OSSDet56WiTEF7DM3dDveEF-QOxHyjCGLDoBw9eCzThN978JNEz4j4YJGSt4BK4xCGDqMTT0aev23euQD7fLrEaVpvOzx2GbMqjV0Hzp41lVg?purpose=inline")



techscience.com("https://www.techscience.com/cmc/v87n2/66613/html?utm_source=chatgpt.com")
我們希望模型可以辨識：
Class 0: Normal
Class 1: Scratch
Class 2: Crack
Class 3: Contamination
傳統 Object Detection：
Scratch:
    BBox = [100, 120, 300, 180]
Segmentation：
Scratch:
    Mask = 逐像素的瑕疵區域
有了 Mask 以後，我們可以計算更多資訊。
9.1 瑕疵面積
\[ A=\sum_{x,y}M(x,y) \]
如果 Mask 是二值影像：
def calculate_defect_area(mask):    area = np.sum(mask > 0)    return int(area)

例如：
Defect Area: 1,250 pixels
9.2 瑕疵比例
\[ R=\frac{A_{defect}}{A_{inspection}} \]
def calculate_defect_ratio(    mask,    inspection_area):    defect_area = np.sum(mask > 0)    ratio = defect_area / inspection_area    return ratio

9.3 瑕疵長寬比
def calculate_aspect_ratio(mask):    points = cv2.findNonZero(        mask.astype(np.uint8)    )    if points is None:        return 0.0    x, y, w, h = cv2.boundingRect(points)    if min(w, h) == 0:        return 0.0    return max(w, h) / min(w, h)

例如：
特徵|可能的意義|
Defect Area|瑕疵大小|
Aspect Ratio|瑕疵形狀是否細長|
Perimeter|瑕疵邊界長度|
Circularity|瑕疵是否接近圓形|
Defect Count|瑕疵數量|
這些特徵可以繼續進入傳統 Machine Learning 或異常分析模型。
注意：面積與長度目前都是 Pixel 單位。如果要換算成實際 μm，需要先進行相機校正及像素尺度校準。
9.4 整合 Edge AI Platform
Industrial Vision Intelligence Pipeline
AOI / Industrial Camera
Image Acquisition

YOLO26-Seg / U-Net
Pixel-level Defect Segmentation

Feature Extraction
Area / Perimeter / Shape / Count

Flask API + SQLAlchemy
Inspection Records / Historical Trends

AI Agent
Summarization / Historical Analysis / Recommendations

Engineer Review
Human-in-the-loop Decision
再進一步，將 Vision 與你熟悉的 PHM 系統整合：
Vision Features|Sensor Features|
Scratch Area|accRMS|
Crack Count|peakFreq|
Contamination Ratio|displacement|
Defect Distribution|FFT Features|
接著可以進行：
	•	不同設備的瑕疵分布比較。  
	•	不同 Lot 的品質趨勢分析。  
	•	設備振動與產品瑕疵的關聯性研究。  
	•	LLM Agent 自動彙整 Inspection Report。  
但必須注意，相關性不等於因果性，模型還需要時間對齊、設備識別、製程條件控制及獨立驗證。

10. 今日小練習
Exercise A：理解 Semantic 與 Instance Segmentation
假設圖片中有三台汽車，請選出正確敘述。

Semantic Segmentation 會產生三個不同的車輛 Instance Mask。

Instance Segmentation 可以分別產生三台汽車的 Mask。

Object Detection 可以直接提供每個 Pixel 的完整分割結果。
檢查答案


Exercise B：計算瑕疵面積
已知：
defect_mask = np.array([    [0, 1, 1, 0],    [0, 1, 1, 0],    [0, 0, 1, 0],    [0, 0, 0, 0]])

請計算：
	1	瑕疵面積。  
	2	整張影像的瑕疵比例。  
提示：
area = np.sum(defect_mask > 0)ratio = area / defect_mask.size

參考答案：Area = 5 Pixels；Ratio = 31.25%。

Exercise C：進階延伸
假設你的模型輸出：
inspection_result = {    "class": "crack",    "confidence": 0.96,    "defect_area": 1250,    "aspect_ratio": 8.5}

請設計一個 Python 函式：
def generate_inspection_status(result):    # TODO    pass

判斷：
	•	Confidence 大於 0.90。  
	•	Defect Area 大於 1000。  
	•	Class 為 crack。  
全部符合時，輸出：
NEED_ENGINEER_REVIEW
否則輸出：
NORMAL_REVIEW_QUEUE
這個練習可以直接延伸成 Flask API 的 Inspection Event 判斷邏輯。

11. 今日知識整理與官方資源
核心概念|今天學到的內容|
Thresholding|透過灰階門檻分割影像|
Otsu|自動選擇全域 Threshold|
Semantic Segmentation|Pixel-level Class Prediction|
Instance Segmentation|個別物件 Mask|
Panoptic Segmentation|結合 Semantic 與 Instance|
U-Net|Encoder-Decoder|
Skip Connection|保留空間細節|
Mask R-CNN|Detection + Mask Branch|
Dice / IoU|分割品質評估|
YOLO26-Seg|即時 Instance Segmentation|
SAM 3.1|Promptable Segmentation|
官方文件、GitHub 與論文

U-Net 原始論文（2015-05-18）
U-Net: Convolutional Networks for Biomedical Image Segmentation("https://arxiv.org/abs/1505.04597?utm_source=chatgpt.com")
理解 Encoder、Decoder、Skip Connection。


Ultralytics Segmentation
官方 Segmentation 教學
YOLO26-Seg 推論、訓練、驗證及 Mask API。


Ultralytics GitHub
ultralytics/ultralytics("https://github.com/ultralytics/ultralytics?utm_source=chatgpt.com")
研究實際模型原始碼及部署流程。


Meta SAM 3 / SAM 3.1
facebookresearch/sam3("https://github.com/facebookresearch/sam3?utm_source=chatgpt.com")
官方模型程式碼、權重、範例及 SAM 3.1 更新資訊。


OpenCV Thresholding
官方影像分割基礎教材("https://docs.opencv.org/4.13.0/d7/d4d/tutorial_py_thresholding.html?utm_source=chatgpt.com")
Global Threshold、Adaptive Threshold、Otsu。


PyTorch Torchvision Segmentation
DeepLabV3 官方文件("https://docs.pytorch.org/vision/main/models/deeplabv3.html?utm_source=chatgpt.com")
了解 Semantic Segmentation 的其他經典架構與預訓練權重。

12. 每日課程進度
Computer Vision Curriculum
#19 完成
	1	#13 Image Representation & Filtering  
	2	#14 Thresholding & Morphological Operations  
	3	#15 Edge Detection & Contour Analysis  
	4	#16 Feature Extraction & Image Matching  
	5	#17 CNN & Image Classification  
	6	#18 Object Detection — YOLO、IoU、NMS、mAP  
	7	#19 Image Segmentation — U-Net、Mask R-CNN、YOLO26-Seg、SAM  

下一堂 #20：Industrial Vision Mini Project
綜合實作
從零建立一套工業影像瑕疵檢測系統。
AI quality inspection for semiconductor and microchip manufacturing: a technical guide | Hypernology("https://images.openai.com/static-rsc-4/66YdMiaYt0A0sL-OQUE0DJ0pFlRboQ93m7w72ZLQktTXnKW7moEzLRn6nnZRwqJGrIKUi1mNYBTJwT7nBHDrj_SsOnTbn5uBBjt0F224vE-B3gCITqVydc_vUMMpRSlpeftoz93Cxdoce28I-Oh93G5pY193kqUr7I1XMwPSrNk?purpose=inline")



apac.hypernology.net("https://apac.hypernology.net/blog/ai-quality-inspection-for-semiconductor-and-microchip-manufacturing-a-technical-guide?utm_source=chatgpt.com")
預計整合：
	1	OpenCV Image Preprocessing。  
	2	YOLO Object Detection。  
	3	YOLO Instance Segmentation。  
	4	Defect Feature Extraction。  
	5	Dice / IoU / Precision / Recall 評估。  
	6	Python Flask REST API。  
	7	Inspection Event JSON。  
	8	React Dashboard 視覺化。  
	9	ONNX Edge Deployment。  
	10	AI Agent 自動生成檢測報告。  
之後的學習路線：
	•	#21：Computer Vision Review & Optimization。  
	•	#22：Digital Signal Processing — Audio Fundamentals。  
	•	#23：STFT、FFT、Spectrogram、MFCC。  
	•	#24：Audio Classification — CNN。  
	•	#25：Speech Recognition — Whisper。  
	•	後續進入 NLP、Transformer、Embedding、RAG、AI Agents、LangGraph。  
今天最重要的觀念：
Object Detection 告訴我們物件在哪裡；Image Segmentation 則讓我們理解物件實際佔據哪些 Pixels。
對於工業 AI，這個差異非常重要。因為當我們能夠精確取得瑕疵的形狀、面積、邊界與分布，就能將原本單純的影像辨識，轉換成可以進一步分析、追蹤與輔助工程決策的結構化製程資訊。
這也是從 Computer Vision 模型應用，走向真正 Industrial AI System 的重要一步。
