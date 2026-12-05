每日 Python AI 程式設計課程 #05
電腦視覺進階：OpenCV 瑕疵偵測、輪廓分析與 YOLO 物件偵測
日期：2026 年 10 月 21 日｜預計 25–30 分鐘｜Python 3.10+
今天進入 Computer Vision（電腦視覺）。
在前幾堂課中，我們已經接觸影像矩陣、FFT 頻率分析、NLP 文字分類，以及 AI Agent 的工具呼叫。今天要把影像處理進一步帶入實際工程問題：
如果半導體設備的相機拍到一張影像，我們如何利用程式找出異常區域？什麼時候應該使用傳統影像處理，什麼時候應該使用深度學習？
我們會從最基本的二值化與輪廓偵測開始，實作一個能自動尋找疑似瑕疵的 Python 程式，再進一步使用物件偵測模型。
今天不需要真實工業照片，也不需要 GPU。我們會先自行產生一張模擬影像，確保程式可以獨立執行。

Part 1. 建立電腦視覺的基本觀念
1.1 一張影像在電腦裡是什麼？
一張灰階影像，可以表示為二維矩陣：
\[ I \in \mathbb{R}^{H\times W} \]
其中：
	•	\(H\)：影像高度。
	•	\(W\)：影像寬度。
	•	\(I(x,y)\)：座標 \((x,y)\) 的像素值。
對於常見的 8-bit 灰階影像：
\[ I(x,y)\in\{0,1,\ldots,255\} \]
通常 0 表示黑色，255 表示白色。
彩色影像則通常包含三個色彩通道。在 OpenCV 中，讀取彩色影像時預設採用 BGR 順序，而不是許多其他工具使用的 RGB。
例如，一張 640 × 480 的灰階影像包含：
\[ 640\times480=307,200 \]
個像素。
這些像素就是傳統影像處理演算法的輸入。
1.2 從影像到瑕疵偵測
假設我們正在檢查半導體設備的零件，想找出表面上的深色異常點。
可以建立這樣的流程：
原始影像
    |
    v
灰階轉換
    |
    v
影像去噪
    |
    v
二值化 Thresholding
    |
    v
形態學處理 Morphology
    |
    v
輪廓偵測 Contour Detection
    |
    v
篩選疑似瑕疵
    |
    v
輸出座標與標註影像
這種方法不需要訓練神經網路。
只要瑕疵與背景在亮度、顏色或形狀上有足夠明顯的差異，就可能有效。
但如果瑕疵形狀複雜、背景變化大，或不同類型的缺陷具有相似外觀，單純依靠閾值與輪廓就可能失效。
這也是我們稍後要引入深度學習的原因。

Part 2. 基礎方法：Thresholding 與 Contour Detection
2.1 二值化是什麼？
二值化的目的，是把灰階影像轉換成黑白遮罩。
最簡單的二值化公式為：
\[ B(x,y)= \begin{cases} 255, & I(x,y)>T\\ 0, & I(x,y)\leq T \end{cases} \]
其中 \(T\) 是設定的閾值。
如果我們要找的是比背景更暗的區域，可以使用反向二值化：
\[ B(x,y)= \begin{cases} 255, & I(x,y)\leq T\\ 0, & I(x,y)>T \end{cases} \]
此時，深色區域會變成白色，而其他區域變成黑色。
這個轉換很重要，因為後續的輪廓偵測可以利用白色區域尋找物件邊界。
官方參考：OpenCV 4.13：Image Thresholding。docs.opencv.ac.cn("https://docs.opencv.ac.cn/4.13.0/d7/d4d/tutorial_py_thresholding.html?utm_source=chatgpt.com")
2.2 全域閾值的問題
假設影像左側較暗、右側較亮。
如果使用固定閾值 \(T=120\)，左側背景可能也會被誤認為瑕疵。
這就是 Global Thresholding（全域閾值）的限制：所有像素都使用相同的判斷標準。
有兩種常見的改善方向：
方法|原理|適用情境|
Global Thresholding|所有像素共用一個閾值|背景均勻、光線穩定|
Otsu Thresholding|根據灰階直方圖自動選擇全域閾值|影像灰階分布適合分成兩群|
Adaptive Thresholding|根據局部鄰域計算閾值|光照不均、背景亮度變化|
注意：Otsu 不是萬能的自動瑕疵偵測器。它仍然使用全域閾值，若影像的前景與背景灰階分布重疊嚴重，結果仍可能不理想。
2.3 輪廓偵測
當我們有了二值影像，就可以使用 OpenCV 的 findContours() 找出連續的邊界。
例如，假設一個白色圓形位於黑色背景上，輪廓就是圓形物件的邊界。
找到輪廓後，我們可以進一步計算：
	•	面積：cv2.contourArea()
	•	外接矩形：cv2.boundingRect()
	•	周長：cv2.arcLength()
	•	形狀特徵：例如圓度、長寬比。
官方參考：OpenCV 4.13：Contours—Getting Started。docs.opencv.tw("https://docs.opencv.tw/4.13.0/d4/d73/tutorial_py_contours_begin.html?utm_source=chatgpt.com")
這些特徵可以幫助我們排除過小的雜訊，或找出尺寸異常的區域。

Part 3. 實作：建立一個模擬瑕疵偵測系統
今天的實作目標：
	1	自動產生一張有亮度漸層與雜訊的灰階影像。
	2	在影像中加入四個深色的模擬瑕疵。
	3	比較全域閾值與自適應閾值的結果。
	4	利用形態學處理去除部分雜訊。
	5	使用輪廓分析找出候選區域。
	6	輸出標註影像。
3.1 安裝環境
建立虛擬環境：
python -m venv .venv
Windows：
.venv\Scripts\activate
macOS / Linux：
source .venv/bin/activate
安裝套件：
python -m pip install numpy opencv-python
3.2 完整 Python 程式碼
將以下程式儲存為 lesson05_cv_defect_detection.py。
"""Lesson 05: Classical Computer Vision for Defect DetectionRequirements:    Python 3.10+    numpy    opencv-pythonRun:    python lesson05_cv_defect_detection.pyOutput:    cv_defect_demo.png"""import cv2import numpy as npdef create_synthetic_image(    height: int = 480,    width: int = 640,) -> np.ndarray:    """    Create a synthetic grayscale image with:    - Uneven background illumination    - Gaussian noise    - Four dark defect-like regions    This is synthetic data for learning, not real factory imagery.    """    rng = np.random.default_rng(42)    # Create a horizontal illumination gradient.    gradient = np.linspace(        85,

3.3 執行程式
python lesson05_cv_defect_detection.py
程式會在目前工作目錄輸出：
cv_defect_demo.png
這張圖由四個區塊組成：
區塊|內容|
Original|原始影像與模擬瑕疵|
Global Threshold|全域閾值的結果|
Adaptive Threshold|自適應閾值的結果|
Candidates|偵測到的候選區域與外接矩形|
在這組合成資料中，自適應閾值應能比全域閾值更好地處理亮度漸層，但候選區域數量可能因參數設定而異。
請注意：候選區域不一定等於真實瑕疵數量。 即使在這種簡單的合成影像中，雜訊仍可能造成誤報，而相鄰的瑕疵也可能被合併成同一個輪廓。

Part 4. 進階觀念：為什麼需要 Morphology？
二值化後的影像經常會出現一些不理想的結果：
	•	瑕疵內部出現小洞。
	•	背景產生零散的白點。
	•	瑕疵邊界不完整。
	•	相鄰物件彼此連接。
這時可以使用數學形態學（Mathematical Morphology）。
4.1 Erosion 與 Dilation
Erosion（侵蝕）
讓前景區域縮小，有助於移除小型白色雜訊，但也可能使細小瑕疵消失。
Dilation（膨脹）
讓前景區域擴大，有助於連接鄰近區域，但也可能使原本分離的物件合併。
兩者組合後，就能建立常見的形態學運算。
4.2 Opening 與 Closing
Opening（開運算）：
\[ A\circ B=(A\ominus B)\oplus B \]
先侵蝕，再膨脹。
主要用途是移除相對細小的前景雜訊。
Closing（閉運算）：
\[ A\bullet B=(A\oplus B)\ominus B \]
先膨脹，再侵蝕。
主要用途是填補小孔洞，或連接距離很近的前景區域。
其中：
	•	\(A\)：二值影像。
	•	\(B\)：結構元素，也就是 Kernel。
	•	\(\ominus\)：侵蝕運算。
	•	\(\oplus\)：膨脹運算。
在今天的程式中，我們使用：
kernel = cv2.getStructuringElement(    cv2.MORPH_ELLIPSE,    (3, 3),)cleaned = cv2.morphologyEx(    binary,    cv2.MORPH_OPEN,    kernel,)

這裡選擇 3 × 3 的橢圓形 Kernel，主要是為了移除小型雜訊，同時盡量保留瑕疵的基本形狀。
但 Kernel 不應盲目固定。
如果瑕疵非常細小，過大的 Kernel 可能直接消除真正的瑕疵。因此，Kernel 的形狀與尺寸應該根據實際影像解析度、瑕疵尺寸及驗證結果決定。

Part 5. 從傳統影像處理走向深度學習
現在我們已經能用傳統方法找出疑似瑕疵。
接下來的問題是：
如果背景非常複雜、瑕疵形狀不固定，或者我們想辨識不同類型的缺陷，應該怎麼辦？
這時可以考慮深度學習。
5.1 傳統方法與深度學習的差異
比較項目|OpenCV 傳統方法|YOLO 物件偵測|
核心原理|人工設計影像處理規則|從訓練資料學習特徵|
訓練資料|通常不需要|依任務可能需要標註資料|
背景變化|對照明與背景較敏感|有機會學習更複雜的背景變化|
可解釋性|閾值、面積、形狀容易檢查|需搭配模型輸出與錯誤分析|
運算成本|通常較低|視模型大小與硬體而定|
適用情境|規則明確、背景穩定的檢查|物件種類多、形狀複雜的辨識|
沒有任何一種方法永遠比較好。
如果只要檢查固定背景上的圓孔直徑，傳統影像處理可能更容易維護。
如果要在複雜場景中辨識多種不同物件，深度學習通常更值得評估。
5.2 認識 2026 年的 YOLO26
截至 2026 年 10 月，Ultralytics 的官方文件將 YOLO26 列為 2026 年 1 月發布的即時視覺模型系列。
官方文件介紹了物件偵測、實例分割、姿態估計、影像分類等任務，也說明了其可選擇不使用傳統非極大值抑制（NMS）的端到端推論方式。Ultralytics Docs("https://docs.ultralytics.com/models/yolo26?utm_source=chatgpt.com")
這些是已發布的模型與工具，不代表每一種工業瑕疵都能直接辨識。
特別是預訓練模型的類別與資料分布可能和工廠影像差異很大，因此正式應用通常需要自己的資料集、驗證流程與適當的微調。
另外，官方文件目前將 YOLO27 描述為尚未發布、仍在研發階段的系列。不要把未發布的研究規劃與已可使用的模型混為一談。Ultralytics Docs("https://docs.ultralytics.com/models?utm_source=chatgpt.com")
5.3 實作 YOLO26 物件偵測
如果想測試預訓練模型，可以另外安裝：
python -m pip install -U ultralytics
將一張真實照片放在目前目錄，命名為 your_image.jpg，然後執行：
from ultralytics import YOLO# 載入 YOLO26 Nano 預訓練模型。# 第一次執行時會下載模型權重。model = YOLO("yolo26n.pt")# 對影像執行物件偵測。results = model.predict(    source="your_image.jpg",    imgsz=640,    conf=0.25,    save=True,)# 列出偵測結果。for result in results:    if result.boxes is None:        continue    for box in result.boxes:        class_id = int(box.cls[0])        confidence = float(box.conf[0])        xyxy = box.xyxy[0].tolist()        print(            f"class={model.names[class_id]}, "            f"confidence={confidence:.3f}, "            f"box={xyxy}"        )

官方快速入門使用 YOLO("yolo26n.pt") 載入模型，並透過 predict() 執行推論。Ultralytics Docs("https://docs.ultralytics.com/models/yolo26?utm_source=chatgpt.com")
程式會：
	1	載入預訓練模型。
	2	對輸入影像進行推論。
	3	輸出辨識類別、信心分數與邊界框座標。
	4	將標註影像儲存在預設的 runs/detect/ 輸出目錄下。
重要限制： 一般預訓練模型不會自動認識所有工業瑕疵。如果你輸入的是模擬圓點，模型也不保證會將它們辨識成瑕疵。
若要辨識特定的晶圓刮痕、封裝缺陷或設備零件異常，通常需要建立對應的資料集，並評估微調模型的必要性。
官方文件也提供了 ONNX、TensorRT、OpenVINO 等匯出選項，但實際部署前仍需測量目標硬體上的延遲、記憶體使用量與精度。Ultralytics Docs("https://docs.ultralytics.com/modes/export?utm_source=chatgpt.com")
商業部署時，也應先確認所選套件與模型的授權條款是否符合專案需求。

Part 6. 與半導體、Edge AI 及 PHM 的連結
今天的兩條技術路線，可以放進同一個工業視覺系統中。
路線 A：傳統影像處理
Camera
   |
   v
OpenCV Preprocessing
   |
   v
Thresholding
   |
   v
Contour Analysis
   |
   v
Defect Candidates
   |
   v
Rule-based Decision
適合：
	•	固定背景上的零件尺寸量測。
	•	特定位置的異常點檢查。
	•	需要低運算成本的邊緣設備。
	•	可以透過明確規則描述的視覺檢測。
路線 B：深度學習
Camera
   |
   v
Image Preprocessing
   |
   v
YOLO / Segmentation Model
   |
   v
Object or Defect Predictions
   |
   v
Confidence & Quality Checks
   |
   v
Inspection Result
適合：
	•	多類型物件辨識。
	•	背景較複雜的視覺檢查。
	•	需要辨識特定形狀或紋理的瑕疵。
	•	可以取得足夠標註資料並持續驗證的應用。
路線 C：結合 AI Agent
在更完整的系統裡，視覺模型可以成為 Agent 的一項工具：
	1	Python 取得設備影像。
	2	OpenCV 或視覺模型分析影像。
	3	程式產生結構化的檢查結果。
	4	Agent 整合設備感測器、歷史紀錄與檢查結果。
	5	系統產生報告，並在必要時交由工程師確認。
例如：
{
  "asset_id": "ETCH-01",
  "inspection_type": "visual",
  "candidate_count": 3,
  "model_version": "inspection-v1",
  "requires_review": true
}
這份結構化資料可以進一步和 RMS、FFT 峰值、溫度及歷史維修紀錄整合。
不過，視覺模型輸出的候選瑕疵數量，不等於設備故障機率；如果要將它用於 PHM，仍需要驗證瑕疵特徵與實際設備健康狀態之間的關係。

Part 7. 今日練習
請完成以下兩個任務，約需 5 分鐘。
練習一：調整瑕疵偵測參數
將程式中的：
cv2.adaptiveThreshold(    blurred,    255,    cv2.ADAPTIVE_THRESH_GAUSSIAN_C,    cv2.THRESH_BINARY_INV,    31,    8,)

改成：
cv2.adaptiveThreshold(    blurred,    255,    cv2.ADAPTIVE_THRESH_GAUSSIAN_C,    cv2.THRESH_BINARY_INV,    51,    12,)

重新執行，觀察候選區域數量是否改變。
思考：
	•	blockSize 從 31 增加到 51，會如何改變局部閾值的計算範圍？
	•	C 從 8 增加到 12，會如何改變前景區域的判定？
提示：對 THRESH_BINARY_INV 而言，像素必須低於局部閾值才會被設成白色。增加 C 通常會讓局部判斷閾值下降，因而減少部分前景像素，但實際結果仍取決於影像內容。
練習二：加入瑕疵尺寸分類
在輪廓迴圈中，取得 width 與 height 後，加入：
aspect_ratio = width / max(height, 1)if area < 300:    defect_type = "small_candidate"elif aspect_ratio > 2.0:    defect_type = "elongated_candidate"else:    defect_type = "large_or_compact_candidate"print(defect_type)

這可以將候選區域粗略分類成不同形狀。
但這仍然只是幾何規則，不是真正的瑕疵分類模型。正式應用必須根據標註資料驗證分類效果，並處理不同瑕疵的尺寸與外觀重疊問題。

今日總結
今天完成了從影像矩陣到候選瑕疵偵測的完整流程。
技術|今天學到的重點|
Thresholding|將影像轉成黑白遮罩|
Adaptive Thresholding|處理局部亮度變化|
Morphology|移除雜訊或修補前景區域|
Contour Detection|找出物件邊界與幾何特徵|
YOLO26|以預訓練模型進行物件偵測|
Edge AI|根據精度、延遲與資源限制選擇部署方式|
最重要的觀念是：
不要因為深度學習比較熱門，就直接跳過傳統影像處理。
先建立能解釋、能測量、能重現的 baseline，再比較深度學習能否真正改善精度、穩定性或維護成本，才是更可靠的工程方法。
官方參考資料
	1	OpenCV 4.13：Image Thresholding — 全域閾值、自適應閾值與 Otsu 方法。docs.opencv.ac.cn("https://docs.opencv.ac.cn/4.13.0/d7/d4d/tutorial_py_thresholding.html?utm_source=chatgpt.com")
	2	OpenCV 4.13：Contours — 輪廓擷取與繪製。docs.opencv.tw("https://docs.opencv.tw/4.13.0/d4/d73/tutorial_py_contours_begin.html?utm_source=chatgpt.com")
	3	Ultralytics YOLO26 官方文件 — 模型架構、推論範例與任務支援。Ultralytics Docs("https://docs.ultralytics.com/models/yolo26?utm_source=chatgpt.com")
	4	Ultralytics 模型匯出文件 — ONNX、TensorRT 等部署格式與相關設定。Ultralytics Docs("https://docs.ultralytics.com/modes/export?utm_source=chatgpt.com")
	5	OpenCV 官方 GitHub — 原始碼與專案資訊。
下一課 #06：音訊與語音處理——從 STFT、Mel Spectrogram 到語音辨識模型，使用 Python 建立第一個音訊分類流程。
