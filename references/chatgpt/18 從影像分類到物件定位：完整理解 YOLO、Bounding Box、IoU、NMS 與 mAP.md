
每日 Python AI 程式設計課程 #18：Object Detection
從影像分類到物件定位：完整理解 YOLO、Bounding Box、IoU、NMS 與 mAP
Computer Vision
Deep Learning
YOLO26
Python + OpenCV
Object Detection | CloudFactory Computer Vision Wiki("https://images.openai.com/static-rsc-4/f007cHOZtsR8cRzIHxlLSJMDAy9XU2fKGV8XPiLYBpsW6NqNbATA2Zdn8K3A0vrMfOgUOH4nLxBBk-matglBcyilHX5Q01-ZnBBl9yg-5DDnCE_rhv3H4Q5kLrIaRy-xsk5Gl95aIW4a_1wmRl0h6psIR7fVzwuEnPsyIWDe4Bs?purpose=inline")



wiki.cloudfactory.com("https://wiki.cloudfactory.com/docs/mp-wiki/model-families/object-detector?utm_source=chatgpt.com")
2026 年 11 月 4 日｜第 18 課
預計 25–30 分鐘
上一堂 #17，我們從零建立了 CNN，學會 Convolution、Pooling、Backpropagation，並使用 PyTorch 訓練 CIFAR-10 Image Classification Model。
今天往前邁進一步：
CNN 可以告訴我們圖片裡有什麼，而 Object Detection 不只要辨識物件，還必須告訴我們物件在哪裡。
這是工業視覺檢測、半導體晶圓瑕疵定位、智慧攝影機及機器人視覺的重要基礎。
今天會實際執行 YOLO26，並且親自用 NumPy 實作 IoU 和 Non-Maximum Suppression。

1. 今日學習目標
技術|學習內容|
Object Detection|物件辨識與定位|
Bounding Box|物件座標表示|
IoU|預測框與真實框的重疊程度|
NMS|移除重複偵測框|
One-stage Detector|YOLO|
Two-stage Detector|Faster R-CNN|
Precision / Recall|評估偵測品質|
AP / mAP|物件偵測標準評估指標|
YOLO26|最新一代即時物件偵測架構|
Edge Deployment|ONNX、TensorRT 等模型部署|
今天的實作成果：
Object Detection Pipeline
Input Image
RGB Image

YOLO Backbone + Neck
Feature Extraction / Multi-scale Features

Detection Head
Bounding Box + Class + Confidence

Detection Results
Object Class + Coordinates + Confidence
2. Image Classification vs Object Detection
先理解這兩種任務的根本差異。
通用图像 — skimage 0.25.0 文档 - scikit-image 图像处理库



Image Classification
回答：這張圖片是什麼？
Cat: 95%
Dog:  3%
Guía de tareas de detección de objetos  |  Google AI Edge  |  Google AI for Developers("https://images.openai.com/static-rsc-4/fM5i2UAv6y25kaqEZlpmSmKKNKU9VDMSo6BySCfQwep8MdI2IcdNwG1iNi09_g8yQ_1c6NWB5oTYHQj_3ZuWbZnCZRkqS1NkKhzNm4a1hyKhlwk0bMJxohmlon3QhcHuLy9UZumZBmLZ0m3_NyH5njpBKt_dsNV6CuCbQyoXQtg?purpose=inline")



Object Detection
回答：有哪些物件？各自在哪裡？
Cat: 95%
Dog: 91%
Cat: 87%
兩者輸出不同：
比較|Classification|Detection|
判斷類別|✓|✓|
物件位置|✗|✓|
Bounding Box|✗|✓|
同張圖片多物件|通常不處理個別定位|✓|
主要用途|整張圖片分類|物件定位與分類|
例如半導體 AOI（Automated Optical Inspection）：
	•	Classification：判斷整張 Die Image 是否有瑕疵。  
	•	Object Detection：找出刮傷、裂痕、異物的具體位置。  
這兩種任務的資料標註方式和模型架構都不同。

3. Bounding Box：如何表示物件的位置？
Dipping into YOLO inference. YOLO, also known as You Only Look Once… | by Patsatya | Medium("https://images.openai.com/static-rsc-4/dNwZUCrolBEvW-NDhB7MXQnmzKtywFs286VmYIxYTGyvq4FLtliUaWlKNkkEgnUsf-IMaED1LIVpzwioWa_2hjEuxvV1Q2ifwfZRDdUuNZYhbQNq4_l_LWimnpuk3y9Kr_fvy6NMLnLo4nwrf6rdE0gfevOt5x0NLku39Abz7cI?purpose=inline")



medium.com("https://medium.com/%40patsatya3/dipping-into-yolo-inference-e94c4fac1bee?utm_source=chatgpt.com")
最常見的 Bounding Box 表示方式之一是：
\[ B=(x_1,y_1,x_2,y_2) \]
其中：
	•	\(x_1,y_1\)：左上角座標。  
	•	\(x_2,y_2\)：右下角座標。  
假設一張圖片大小為 640 × 480：
box = [100, 120, 300, 350]x1, y1, x2, y2 = boxwidth = x2 - x1height = y2 - y1print("Width:", width)print("Height:", height)

輸出：
Width: 200
Height: 230
3.1 另一種表示方法：XYWH
YOLO 訓練資料通常採用：
\[ (x_c,y_c,w,h) \]
其中：
	•	\(x_c,y_c\)：Bounding Box 中心點。  
	•	\(w,h\)：Bounding Box 寬度與高度。  
YOLO 標註格式通常將它們正規化到 0～1：
\[ x_c'=\frac{x_c}{W} \]
\[ y_c'=\frac{y_c}{H} \]
\[ w'=\frac{w}{W} \]
\[ h'=\frac{h}{H} \]
Python 轉換：
def xyxy_to_xywh(box, image_width, image_height):    x1, y1, x2, y2 = box    # Calculate center    xc = (x1 + x2) / 2    yc = (y1 + y2) / 2    # Calculate size    w = x2 - x1    h = y2 - y1    # Normalize to 0~1    return [        xc / image_width,        yc / image_height,        w / image_width,        h / image_height    ]box = [100, 120, 300, 350]normalized_box = xyxy_to_xywh(    box,    image_width=640,    image_height=480)print(normalized_box)

輸出：
[0.3125, 0.4896, 0.3125, 0.4792]
重要：
	•	推論時常見 xyxy，單位為像素。  
	•	YOLO 標註常見 xywh，數值為正規化座標。  
	•	不同模型、資料集與 API 的座標規格可能不同，必須確認。  

4. IoU：模型預測的位置準不準？
這是今天最重要的數學概念之一。
IoU 全名：
Intersection over Union（交集除以聯集）
Large-Scale Oil Palm Trees Detection from High-Resolution Remote Sensing Images Using Deep Learning("https://images.openai.com/static-rsc-4/FTNzmXUQ-p7OEZJZ4J3Keo41lfGDWx1w7VoXGuxAXN2_2ruMRWvNiXT0sjnua6qyvJBjxvc-VzWg13zzFTRlh0HXp5eZGda_25xIrooPXnoZJgL1lrJSU_LLB-IsJ8RvCDZgzAMD5Z-6bdA0GqtkJWUWht0a2o4LSVDbKpVJDcw?purpose=inline")



mdpi.com("https://www.mdpi.com/2504-2289/6/3/89?utm_source=chatgpt.com")
假設：
	•	Ground Truth：人工標註的真實框。  
	•	Prediction：模型預測的框。  
公式：
\[ IoU=\frac{Area(A\cap B)}{Area(A\cup B)} \]
範圍：
\[ 0\leq IoU\leq1 \]
IoU|解讀|
0|完全沒有重疊|
0.25|重疊程度較低|
0.50|重疊程度中等|
0.75|重疊程度較高|
1.00|完全重合|
4.1 Python：自己實作 IoU
這次不直接使用 OpenCV 或 PyTorch，先使用 NumPy 理解計算過程。
安裝：
pip install numpy
import numpy as npdef calculate_iou(box_a, box_b):    """    Calculate Intersection over Union (IoU).    Box format:        [x1, y1, x2, y2]    """    # Calculate intersection coordinates    x1 = max(box_a[0], box_b[0])    y1 = max(box_a[1], box_b[1])    x2 = min(box_a[2], box_b[2])    y2 = min(box_a[3], box_b[3])    # Intersection width and height    inter_w = max(0, x2 - x1)    inter_h = max(0, y2 - y1)    intersection = inter_w * inter_h    # Individual box areas    area_a = (        max(0, box_a[2] - box_a[0]) *        max(0, box_a[3] - box_a[1])    )    area_b = (        max(0, box_b[2] - box_b[0]) *        max(0, box_b[3] - box_b[1])    )

輸出：
IoU: 0.3913
代表預測框和真實框只有約 39.13% 的 IoU。
4.2 IoU 的工程用途
IoU 不只是模型評估指標，還會影響：
	1	判斷模型預測是否正確。  
	2	計算 Object Detection 的 AP。  
	3	NMS 移除重複 Bounding Box。  
	4	訓練時部分 Bounding Box Regression Loss。  
這個概念未來在半導體缺陷定位時非常重要。
因為一個模型可能成功辨識 Scratch，但框的位置偏離真正的刮痕。
只看分類正確率是不夠的。

5. NMS：為什麼模型會產生重複 Bounding Boxes？
假設一張圖片裡只有一個人。
模型卻可能產生：
Person: 95%
Person: 92%
Person: 88%
Person: 83%
而且這些 Bounding Boxes 都框住同一個人。
Non-Maximum Suppression(NMS)란   낙낙이



naknaklee.github.io("https://naknaklee.github.io/etc/2021/03/08/NMS/?utm_source=chatgpt.com")
我們需要一種方法，把重複預測過濾掉。
這就是：
Non-Maximum Suppression（NMS）。
5.1 NMS 的演算法
Input:
    Bounding Boxes
    Confidence Scores

        ↓

Sort by Confidence

        ↓

Select Highest Score Box

        ↓

Calculate IoU with Other Boxes

        ↓

Remove Boxes with IoU > Threshold

        ↓

Repeat Until No Boxes Remain
例如：
Box|Confidence|
A|0.95|
B|0.88|
C|0.80|
假設：
	•	A 和 B 的 IoU = 0.85。  
	•	A 和 C 的 IoU = 0.10。  
	•	NMS Threshold = 0.50。  
那麼：
	•	保留 A。  
	•	B 與 A 高度重疊，移除 B。  
	•	C 與 A 重疊程度低，保留 C。  
最後得到：
Keep: A, C
Remove: B
5.2 Python：自己實作 NMS
import numpy as npdef nms(boxes, scores, iou_threshold=0.5):    """    Greedy Non-Maximum Suppression.    Args:        boxes: (N, 4), XYXY format        scores: (N,), confidence scores        iou_threshold: suppression threshold    Returns:        indices of selected boxes    """    boxes = np.asarray(boxes, dtype=float)    scores = np.asarray(scores, dtype=float)    if len(boxes) == 0:        return []    # Sort by confidence, highest first    order = np.argsort(scores)[::-1]    keep = []    while len(order) > 0:        # Select highest-confidence box        current = order[0]        keep.append(current)        # Remaining candidates

預期輸出：
Selected indices: [np.int64(0), np.int64(2)]

Box 0: Score=0.95
Box 2: Score=0.8
5.3 NMS 的重要參數
參數|功能|
Confidence Threshold|過濾低信心預測|
IoU Threshold|決定重疊程度多少時需要抑制|
Class-aware NMS|不同類別分別執行 NMS|
Soft-NMS|不直接刪除重疊框，而是降低分數|
注意：Confidence Threshold 和 IoU Threshold 是兩個不同概念。
	•	Confidence：模型認為這個預測有多可信。  
	•	IoU：兩個 Bounding Boxes 有多重疊。  
另外，這裡實作的是簡化的 Greedy NMS，實際 YOLO 推論會使用經過最佳化的實作。

6. Object Detection Architecture：One-stage vs Two-stage
目前物件偵測有兩個重要架構方向。
A. Two-stage Detector：Faster R-CNN
Zero to Hero: Guide to Object Detection using Deep Learning: Faster R-CNN,YOLO,SSD – CV-Tricks.com("https://images.openai.com/static-rsc-4/rBatFV8EkxpbVsa1LocXaVFMV7J2IDRam_GYnlsNO5GFQav8QPwWGHg-YhUKf89T5OmAEpGslfGBBU7REuq0dGsKwTL1sEinq0S1RDXnXmcdNZK-xh6JdgUeIm7OYKGXxF0CB0F6sFxHrNasfaT5iNB58hd0pU_Aqb4tdD4PEbU?purpose=inline")



cv-tricks.com("https://cv-tricks.com/object-detection/faster-r-cnn-yolo-ssd/?utm_source=chatgpt.com")
主要流程：
Input Image
     ↓
CNN Backbone
     ↓
Region Proposal Network
     ↓
Region of Interest
     ↓
Classification + Box Regression
第一階段找出可能有物件的區域，第二階段進行分類及位置修正。
優點：架構成熟、具有較完整的候選區域處理流程。
缺點：流程較複雜，通常推論成本較高。

B. One-stage Detector：YOLO
How YOLOv8-Based Multi-Weed Detection Boosts Cotton Precision Agriculture? - GeoPard Agriculture("https://images.openai.com/static-rsc-4/sH9yc3ZwyqhmCL2Vre_LD_T7w-PvKTGP8M8HvMeepCBoPZaWaR15E0v-Rtk7lGJjzuZLV7a9N2PjInQJUZaM-VBj9BBK6djWzsT7a14CRSHlJhyfddP8CHDt8g-KysaVep9H7xliORIVAKaCRhgmhWlqFOasQpvoKIkZ4DZ6RBc?purpose=inline")



geopard.tech("https://geopard.tech/blog/how-yolov8-based-multi-weed-detection-boosts-cotton-precision-agriculture/?utm_source=chatgpt.com")
主要流程：
Input Image
     ↓
Backbone
     ↓
Neck
     ↓
Detection Head
     ↓
Bounding Boxes + Classes
直接從影像特徵預測物件類別與位置。
優點：推論流程精簡，適合即時影像及 Edge AI。
缺點：需要仔細考慮不同物件尺度、資料分布及精度需求。
架構比較
項目|Faster R-CNN|YOLO|
架構|Two-stage|One-stage|
Region Proposal|RPN|直接預測|
推論延遲|通常較高|通常較低|
即時應用|視模型及硬體而定|常見選擇|
工業應用|高精度檢測|即時定位、瑕疵檢測|
這兩種架構都值得學習，不是說 YOLO 在所有情況下都比較好。

7. 2026 年最新模型：YOLO26
本堂進階重點
YOLO26：面向实时目标检测的关键架构增强与性能基准测试 - 技术栈



Ultralytics YOLO26
	•	2026 年 1 月 14 日正式發布。  
	•	2026 年 6 月 2 日發表技術論文。  
	•	支援 Detection、Segmentation、Classification、Pose、OBB 等任務。  
	•	提供 n / s / m / l / x 不同模型尺寸。  

Ultralytics+2
7.1 YOLO26 有什麼新技術？
幾個值得理解的技術：
技術|說明|
End-to-end NMS-free|支援不需要額外 NMS 的推論模式|
MuSGD|結合 Muon 與 SGD 的 Optimizer|
Progressive Loss|調整訓練時不同 Detection Head 的監督方式|
STAL|改善小物件的正樣本分配|
DFL-free|移除 Distribution Focal Loss，簡化 Regression Head|
特別注意：
YOLO26 並不是所有推論模式都完全不使用 NMS。它提供原生 End-to-end 的 NMS-free 選項；一般 one-to-many 推論路徑仍可使用 NMS。

Ultralytics Docs+1

7.2 目前值得認識的模型
模型|技術定位|適合研究的方向|
YOLO26|即時 Detection|Edge AI、即時瑕疵定位|
Faster R-CNN|Two-stage|高精度物件偵測基準|
RT-DETR|Transformer Detector|即時 Detection、端到端架構|
YOLOE-26|Open-vocabulary Vision|文字或視覺提示式偵測與分割|
其中 YOLO26 已有公開程式碼、模型權重與訓練／驗證／推論／匯出流程；但能使用不等於已經在你的產線上通過驗證。

Ultralytics Docs+1


8. 今日完整實作：使用 YOLO26 偵測物件
Hands-on Project
今天直接使用預訓練模型，不必先花時間訓練自己的資料集。
8.1 環境安裝
pip install -U ultralytics opencv-python numpy
若要使用 NVIDIA GPU，請先依照官方 PyTorch 安裝頁選擇正確的 CUDA 版本：
PyTorch Installation("https://pytorch.org/get-started/locally/?utm_source=chatgpt.com")
驗證：
import torchimport ultralyticsprint("PyTorch:", torch.__version__)print("Ultralytics:", ultralytics.__version__)print("CUDA:", torch.cuda.is_available())

8.2 執行 YOLO26
Object Detection with Ultralytics YOLO("https://images.openai.com/static-rsc-4/qs8R_TQlSGKbd9ZZfpClMZ_6l_Wj5JnrVXCI6AcdHbacCFFBxP9-kLcwt3m8jC7sw8gOHCuR8U6yQ_bn2Q0GtV6qlQkT-zl9YC6Uetky6Wx2LSPL3MgMjPkkkAcQQs0ZXFD5Y41wOSAObGUZwboOGu3c7XiwyBqvkUQYwFb6-fM?purpose=inline")



docs.ultralytics.com("https://docs.ultralytics.com/tasks/detect/?utm_source=chatgpt.com")
使用官方文件提供的測試圖片：
https://ultralytics.com/images/bus.jpg
程式碼：
import cv2from ultralytics import YOLO# ==================================================# 1. Load pretrained YOLO26 model# ==================================================model = YOLO("yolo26n.pt")# ==================================================# 2. Define image source# ==================================================image_url = "https://ultralytics.com/images/bus.jpg"# ==================================================# 3. Run object detection# ==================================================results = model.predict(    source=image_url,    conf=0.25,    imgsz=640,    verbose=False)# ==================================================# 4. Process detection results# ==================================================

執行：
python object_detection.py
第一次執行時會下載 yolo26n.pt 模型權重，並透過網路取得測試圖片。
預期結果：
	•	偵測到圖片中的 Bus。  
	•	偵測到多個 Person。  
	•	印出每個物件的類別、信心分數與 Bounding Box。  
	•	產生 yolo26_detection.jpg。  
Ultralytics 官方 Python API 支援從圖片、影片、資料夾、PIL Image 及 NumPy Array 執行推論。

Ultralytics

8.3 理解模型輸出
YOLO 的結果可以視為一組結構化資料：
{    "class": "person",    "confidence": 0.92,    "bbox": [120, 80, 250, 400]}

這個結構非常重要。
因為你未來可以把 Detection 結果直接送給：
	•	Flask Backend  
	•	SQLAlchemy Database  
	•	React Frontend  
	•	AI Agent  
	•	工業設備告警系統  
例如：
Camera
  ↓
YOLO Detection
  ↓
Structured JSON
  ↓
Flask API
  ↓
Database
  ↓
AI Agent
  ↓
Inspection Report
這就不只是單純的影像辨識程式，而是可以整合進完整 Edge AI Platform 的元件。

9. 進階：如何評估 Object Detection？
Object Detection 不應該只看 Accuracy。
最重要的指標包括：
9.1 Precision 與 Recall
\[ Precision=\frac{TP}{TP+FP} \]
\[ Recall=\frac{TP}{TP+FN} \]
指標|意義|
TP|正確偵測|
FP|錯誤偵測|
FN|漏掉真正存在的物件|
舉例：
某條產線有 100 個真正的瑕疵：
	•	模型找到 90 個。  
	•	找到的 90 個裡，有 81 個是真的瑕疵。  
則：
\[ Recall=\frac{90}{100}=90\% \]
\[ Precision=\frac{81}{90}=90\% \]
在工業檢測裡，漏掉真正瑕疵（FN）可能造成很大的成本，因此不能只追求 Precision。
9.2 AP 與 mAP
AP：Average Precision。
可以理解為 Precision-Recall Curve 下的面積。
mAP：Mean Average Precision。
將不同類別的 AP 取平均。
常見指標：
指標|意義|
mAP@0.50|IoU Threshold = 0.50 的平均 AP|
mAP@0.75|IoU Threshold = 0.75 的平均 AP|
mAP@0.50:0.95|IoU 從 0.50 到 0.95，每隔 0.05 計算 AP 再取平均|
其中 mAP@0.50:0.95 是 COCO 評估中非常重要的指標。

Ultralytics+1

9.3 使用 YOLO 官方 Validation
如果未來已經訓練自己的模型：
from ultralytics import YOLOmodel = YOLO("best.pt")metrics = model.val(    data="wafer_defects.yaml")print("mAP50:", metrics.box.map50)print("mAP50-95:", metrics.box.map)print("Precision:", metrics.box.mp)print("Recall:", metrics.box.mr)

這會進行完整驗證，而不是只看幾張圖片的推論結果。

10. 延伸實務：建立自己的半導體瑕疵 Detection Dataset
現在把今天的知識連結到實際工業應用。
假設我們要偵測四種 Die Surface Defects：
Class ID|類別|
0|Normal|
1|Scratch|
2|Crack|
3|Contamination|
資料夾可以這樣安排：
wafer_defects/
│
├── images/
│   ├── train/
│   └── val/
│
├── labels/
│   ├── train/
│   └── val/
│
└── wafer_defects.yaml
YOLO Label 範例：
1 0.512 0.423 0.120 0.085
2 0.725 0.610 0.080 0.120
每一行代表：
class_id x_center y_center width height
這些座標都是正規化到 0～1 的數值，且類別 ID 從 0 開始。

Ultralytics

資料集 YAML：
path: ./wafer_defects

train: images/train
val: images/val

names:
  0: normal
  1: scratch
  2: crack
  3: contamination
使用預訓練模型 Fine-tuning：
from ultralytics import YOLOmodel = YOLO("yolo26n.pt")model.train(    data="wafer_defects.yaml",    epochs=80,    imgsz=640,    batch=16,    device=0)

這是一個需要自行準備標註資料集的訓練範例，不是下載後就能直接完成的專案。
工業影像的三個重要問題
1. Small Object Detection
半導體刮痕可能只有幾個 pixels。
可以研究：
	•	提高 Input Resolution。  
	•	Image Tiling。  
	•	Multi-scale Feature Extraction。  
	•	小物件專用 Detection Head。  
YOLO26 官方也提供 P2 架構變體以研究小物件偵測，但 P2 目前提供的是 YAML 架構設定，並非直接可下載的對應預訓練權重。

Ultralytics Docs

2. Class Imbalance
正常圖片可能有數萬張，真正的 Crack 可能只有數百張。
需要考慮：
	•	Class-aware Sampling。  
	•	Data Augmentation。  
	•	Hard Example Mining。  
	•	分類別 Precision / Recall。  
3. Data Leakage
不能將同一片 Wafer 的高度相似影像隨機拆到 Train 和 Test，否則可能造成模型評估過度樂觀。
應該考慮依照 Wafer ID、Lot ID、Machine ID 或時間區段進行分組切分。
與你過去的 Edge AI Platform 整合
Industrial Vision + Edge AI
Industrial Camera / AOI

YOLO26 Detection
Defect Class + Bounding Box + Confidence

Flask API + Database
Store inspection events and image references

AI Agent
Summarize anomalies and retrieve historical events

Engineer Review / Decision
Human-in-the-loop
更進一步，可以將影像瑕疵資訊與原本的 PHM 特徵整合：
Visual Defect
      +
Vibration Features
      +
Equipment Health Score
      ↓
Multimodal Anomaly Analysis
      ↓
AI Agent
      ↓
Maintenance Recommendation
例如，同一台設備的振動異常與影像刮痕比例同時上升，可能值得進一步檢查設備狀態。
不過，這只是跨模態分析的應用構想，兩者是否具有因果關係，仍需要獨立驗證。
另外，實際將 YOLO26 用於企業內部私有系統、SaaS 或嵌入式產品前，務必檢查 Ultralytics 的 AGPL-3.0 與 Enterprise 授權條件。官方授權頁對私有部署有明確說明。

Ultralytics


11. Edge AI Deployment：從 PyTorch 到 ONNX
模型訓練成功只是第一步。
實際部署時，通常還要考慮：
	•	CPU / GPU / NPU 相容性。  
	•	推論延遲。  
	•	記憶體使用量。  
	•	模型檔案大小。  
	•	影像前處理成本。  
	•	Camera 到 API 的整體延遲。  
YOLO26 可以匯出為 ONNX：
from ultralytics import YOLOmodel = YOLO("best.pt")model.export(    format="onnx",    imgsz=640)

常見部署目標：
Runtime / Format|主要應用|
PyTorch|開發與訓練|
ONNX Runtime|跨平台推論|
TensorRT|NVIDIA GPU 加速|
OpenVINO|Intel 硬體推論|
Core ML|Apple 裝置|
LiteRT / TFLite|行動與邊緣裝置|
官方文件也提供 FP16、INT8 等量化匯出選項。實際效能必須在目標設備上 Benchmark。

Ultralytics Docs


12. 今日練習
Exercise A：自己計算 IoU
已知兩個 Bounding Boxes：
box_a = [10, 10, 100, 100]box_b = [50, 50, 150, 150]

請計算 IoU，並判斷是否大於 0.5。
選擇你認為正確的 IoU

0.16

0.25

0.33

0.50
檢查答案


Exercise B：修改 NMS Threshold
使用剛才的 NMS 程式，嘗試：
	•	Threshold = 0.3  
	•	Threshold = 0.5  
	•	Threshold = 0.9  
觀察保留的 Bounding Box 數量。
思考： Threshold 越高，是否代表越容易保留重複框？
提示：NMS 只有在 IoU 大於 Threshold 時才會抑制候選框。

Exercise C：工業應用延伸
假設模型偵測到：
detections = [    {        "class": "scratch",        "confidence": 0.94,        "bbox": [100, 120, 250, 180]    },    {        "class": "crack",        "confidence": 0.87,        "bbox": [300, 200, 380, 310]    }]

請設計一個 Python 函式，將 Detection Results 轉成 JSON，供 Flask API 儲存。
延伸：如果 Crack 的 Confidence 大於 0.85，就建立一筆待工程師確認的 Inspection Event。

13. 本堂知識整理
核心概念|必須理解|
Classification|判斷圖片類別|
Object Detection|判斷物件類別及位置|
Bounding Box|表示物件的矩形座標|
XYXY|左上與右下座標|
XYWH|中心點與寬高|
IoU|衡量預測框與真實框的重疊程度|
NMS|移除重複偵測|
YOLO|One-stage Detector|
Faster R-CNN|Two-stage Detector|
Precision / Recall|偵測品質評估|
AP / mAP|物件偵測標準評估|
ONNX|跨平台模型交換格式|
官方教材與 GitHub
以下都是可以持續深入研究的原始資源：
資源|內容|
Ultralytics YOLO26("https://docs.ultralytics.com/models/yolo26/?utm_source=chatgpt.com")|YOLO26 官方模型文件|
Ultralytics GitHub("https://github.com/ultralytics/ultralytics?utm_source=chatgpt.com")|Python 原始碼|
YOLO26 Paper("https://arxiv.org/abs/2606.03748?utm_source=chatgpt.com")|2026 年技術論文|
Object Detection Dataset("https://docs.ultralytics.com/datasets/detect/?utm_source=chatgpt.com")|YOLO 標註格式|
YOLO Performance Metrics("https://docs.ultralytics.com/guides/yolo-performance-metrics/?utm_source=chatgpt.com")|IoU、AP、mAP|
Faster R-CNN Tutorial("https://docs.pytorch.org/tutorials/intermediate/torchvision_tutorial.html?utm_source=chatgpt.com")|PyTorch 兩階段偵測實作|
YOLO Export("https://docs.ultralytics.com/modes/export/?utm_source=chatgpt.com")|ONNX、TensorRT 等部署|

14. 後續課程進度
Computer Vision Progress
#18 已完成
	1	#13 Image Representation & Filtering  
	2	#14 Thresholding & Morphological Operations  
	3	#15 Edge Detection & Contour Analysis  
	4	#16 Feature Extraction & Image Matching  
	5	#17 CNN & Image Classification  
	6	#18 Object Detection — YOLO、IoU、NMS、mAP  

下一堂 #19
Image Segmentation：從 Bounding Box 進階到 Pixel-level Understanding
Panoptic Segmentation with UPSNet | by Vaishak V.Kumar | TDS Archive | Medium("https://images.openai.com/static-rsc-4/Uh7tKz8Yps-WV5ODgoz87MQjvwxPOBpGxPk4cQLi-T00dStYtro-7BlEFBifcpbY7kg2Yei-AFL9nrU6cdAn-ZASCbddAeq878zYLRYF3ReU3-gRDBNI4xZm--JGlfcyGSvFK60s5Pn_Fp3shTx87CQaVUj8hx9Ec0V9xG5vE9U?purpose=inline")



medium.com("https://medium.com/data-science/panoptic-segmentation-with-upsnet-12ecd871b2a3?utm_source=chatgpt.com")
下一堂將學習：
	1	Semantic Segmentation。  
	2	Instance Segmentation。  
	3	U-Net 架構。  
	4	Encoder / Decoder。  
	5	Mask R-CNN。  
	6	Dice Loss / IoU Loss。  
	7	Segment Anything Model（SAM）。  
	8	半導體微小瑕疵的 Pixel-level Segmentation。  後續規劃  
	•	#20：Industrial Vision Mini Project — 建立完整瑕疵定位與分割系統。  
	•	#21：Computer Vision Review — 綜合實作。  
	•	#22：Audio & Speech Processing — Digital Signal、Sampling、Frequency Domain。  
	•	#23：STFT、Spectrogram、MFCC。  
	•	#24：Audio Classification — CNN 分析聲音。  
	•	#25：Speech Recognition — Whisper 與語音辨識。  
	•	後續：NLP → Transformers → Embeddings → RAG → AI Agents → LangGraph。  
今天最值得帶走的工程觀念：
CNN 解決的是「看懂圖片」，Object Detection 進一步解決「找出物件的位置」。
而對工業 AI 而言，真正重要的不是模型能不能畫出 Bounding Box，而是它能否在不同設備、光照、產品批次與運作條件下，穩定找出真正值得工程師處理的異常。
這也是從 Computer Vision Developer 走向 Industrial AI Engineer 的重要一步。