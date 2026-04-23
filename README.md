這個資料夾用於建立「以論文風格」呈現的訊號處理系列文章。已建立以下基礎資產，方便後續撰寫與產出可重現的圖表：
- templates/markdown-article-template.md：通用 Markdown 文章模板（適用中文論文風格的結構與欄位）
- articles/01-intro.md：第一篇入門文章的草稿示例
- scripts/generate_demo.py：產生示範信號與小波分解圖的腳本
- assets/：放置產出的圖像資源，例如 fig01_wavelet_demo.png 等
- 其他：若要擴充，可以新增 articles/02-intro.md、02-wavelets.md 等等，並用 per-article 的前置模板指引撰寫

執行指引
- 產生示範圖：
  1) 確認在 signal-processing 目錄下
  2) 執行: python3 scripts/generate_demo.py
- 產出圖像位於 assets/fig01_wavelet_demo.png（或其他命名，依腳本輸出）
- 新增文章時，請參考 templates/markdown-article-template.md，填入相對欄位與內容，並以 01、02、... 的序號命名檔案，例如 articles/01-intro.md、articles/02-wavelets.md。

附註
- 已安裝的套件需包含 NumPy、SciPy、Matplotlib、PyWavelets，可在虛擬環境或系統 Python 下執行。
- 本專案的圖像將以 assets/ 路徑為主，文章中的圖像引用請使用相對路徑，例如 ![Figure 1](assets/fig01_wavelet_demo.png)。
