---
title: "<TITLE>（系列第 N 篇）"
title_en: "<TITLE> (Part N)"
author: "<AUTHOR>"
date: "<YYYY-MM-DD>"
layout: article
tags:
  - signal-processing
  - <topic-tag>
  - python
---

> **← [上一篇：上一篇標題](XX-prev.md) | [系列目錄](../README.md) | [下一篇：下一篇標題 →](XX-next.md)**

> **← [Previous: Previous Title](XX-prev.md) | [Series index](../README.md) | [Next: Next Title →](XX-next.md)**

# Abstract 摘要

<中文摘要，150-250 字，概述本篇核心內容與貢獻>

<English abstract, 150-250 words, summarizing the core content and contributions of this article>

---

# Introduction 引言

<中文：描述研究背景、本篇在系列中的定位、與前篇的銜接>

<English: Describe the research background, this article's position in the series, and connection to the previous article>

---

# Theory Background 理論背景

## 子標題一 Subtitle One

<中文理論展開>

$$
<LaTeX 公式>
$$

<English theoretical development>

$$
<Same LaTeX formula>
$$

<!-- Each formula copy follows its surrounding language and is hidden in the
other view, so both readers see the formula once. -->

## 子標題二 Subtitle Two

<中文理論展開>

<English theoretical development>

---

# Materials & Methods 材料與方法

**數據**：<描述數據來源與特性>

**工具**：NumPy, SciPy, Matplotlib, PyWavelets

**實作要點**：
1. <要點 1>
2. <要點 2>
3. <要點 3>

**Data**: <Data source and characteristics in English>

**Tools**: NumPy, SciPy, Matplotlib, PyWavelets

**Implementation highlights**:
1. <Highlight 1>
2. <Highlight 2>
3. <Highlight 3>

---

# Python Implementation & Visualization 實作與視覺化

<中文：簡述程式碼結構與視覺化目標>

<English: Brief description of code structure and visualization goals>

```python
import numpy as np
import matplotlib.pyplot as plt
# ... other imports

np.random.seed(42)  # 確保可重現性 / Ensure reproducibility

# ============================================================
# Parameters
# ============================================================
# ...

# ============================================================
# Signal generation / processing
# ============================================================
# ...

# ============================================================
# Visualization
# ============================================================
# ...
plt.savefig('assets/fig<N>_<topic>.png', dpi=150)
```

![圖 N：<中文圖說>](assets/fig<N>_<topic>.png)

*Figure N — <English figure caption>.*

---

# Results 結果

<中文：描述圖表結果、數據觀察、與理論的對應>

<English: Describe figure results, data observations, and correspondence with theory>

---

# Discussion 討論

<中文：解釋結果意義、限制、與前篇/後續文章的關聯>

<English: Interpret results, limitations, and connections to previous/subsequent articles>

---

# Conclusion 結論

<中文：要點回顧、讀者應掌握的技能、下一篇預告>

<English: Key takeaways, skills readers should now possess, teaser for next article>

---

# Appendix 附錄

<補充材料、建議練習、完整程式碼路徑>

<Supplementary materials, suggested exercises, full code path>

> **想看本篇三道練習的完整解答？** 三題都有可執行的程式碼、量測結果表格，以及解釋機制（而非只給數字）的段落：[NN_solutions.md 練習解答 →](../solutions/NN_solutions.md)

> **Looking for the worked solutions to this article's three exercises?** Each has runnable code, the measured numbers, and a section on the mechanism rather than just the value: [the solutions →](../solutions/NN_solutions.md)

## 建議練習 Suggested Exercises

1. **<中文題目一>**

   **<English version one>**

2. **<中文題目二>**

   **<English version two>**

3. **<中文題目三>**

   **<English version three>**

## 參考文獻 References

- <作者>. *<書名>*. <出版社>, <年份>. (<章節說明>)
- <Author>. "<論文標題>." *<期刊名>*, <卷>(<期>):<頁碼>, <年份>.
