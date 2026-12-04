給：主導者
寄件：助理

1. 擁有者反映 CI 太慢。現在 PR 和 `main` 只執行改到的 notebook；沒改到就連套件都不裝。規則在 `tools/ci_select.py`。
2. 改到 `requirements*.txt`、`ci.yml`、`verify_notebooks.py`、`ci_select.py`，或 `curriculum/` 裡的資料檔時全跑。每週一另外全跑。
3. 前提：notebook 不讀 `curriculum/` 以外的 repo 檔案（目前如此）。之後若有 notebook 要 import `scripts/` 或讀其他檔案，請同步改 `ci_select.py`。
4. 新增 LiteRT 單元時照舊改 `verify_notebooks.py` 的 `LITERT_UNITS`，選擇腳本會沿用。
