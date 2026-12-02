# Signal Processing Series Release Pack (六篇系列發佈版草稿)

本檔案整合六篇稿件的正式草案文本與資源索引，方便審閱與後續輸出為 HTML/PDF。內容採用中文為主、英文雙語對照的排版風格，包含公式、程式碼片段與圖像說明。

目錄與檔案對應
- 01-intro.md -- signal-processing/articles/01-intro.md
- 02-fft.md -- signal-processing/articles/02-fft.md
- 03-convolution.md -- signal-processing/articles/03-convolution.md
- 04-stft.md -- signal-processing/articles/04-stft.md
- 05-wavelets.md -- signal-processing/articles/05-wavelets.md
- 06-end-to-end.md -- signal-processing/articles/06-end-to-end.md

摘要與規範
- 風格：中文主體，段落前置英文對照，公式以 LaTeX/Markdown 風格呈現，代碼區塊使用 Python/Markdown 的標準 fence。
- 圖像管理：所有圖像放置於 assets/，並以相同命名規範引用。
- 引用風格：根據 GB/T 7714-2015（中文）並可延伸至 IEEE 风格，如需雙語輸出可加上英文版引用。

各篇關鍵要點（中/英摘要）
- 04-STFT：核心概念、窗函數與時頻分析、STFT 與 spectrogram 的實作與解讀。
- 05-Wavelets：母小波選擇、去噪流程、Wavelet Packets 與多解析度分析。
- 06-End-to-End：端到端的工作流、資料與版本管理、可重現性、輸出格式。

可執行與渲染說明
- 轉成 HTML/PDF 的建議流程如下：
  - HTML：pandoc -s 01-intro.md -o 01-intro.html --mathjax --css your-style.css
  - PDF：pandoc 01-intro.md -o 01-intro.pdf --pdf-engine=xelatex --include-in-header=header.tex
- 額外：若你使用 Pandoc 的 CSL 引用，可以追加 --citeproc 以自動處理 bib 或 CSL。

資源與圖像清單
- fig01_wavelet_demo.png (assets 內)
- fig02_fft_spectrum_no_window.png
- fig02_fft_spectrum_hamming.png
- fig04_spectrogram.png
- fig03_convolution.png 以及 fig03_spectrum.png
- fig05_denoising.png、fig05_wp.png
- fig06_pipeline.png、fig06_results.png

審閱清單（示意）
- 文章結構完整性：Abstract、Introduction、Theory Background、Methods、Results、Discussion、Conclusion、Appendix 是否齊全。
- 語言風格：中英雙語排版是否一致、術語譯名一致。
- 圖像與程式碼：所有引用的檔案存在於對應路徑，代碼片段可直接執行。
- 公式排版：LaTeX 公式在 Pandoc 渲染下是否排版正確。

備註
- 如需，我可以在下一個迭代提供六篇的完整 Markdown 內容逐篇貼出，或匯出為單一壓縮檔案與清單，方便你本地導入與審閱。若需要我生成特定格式的打包（如 .zip），也可告知。
