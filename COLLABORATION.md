# 共同編輯規則（人與 AI 都適用）

## 動手前（必做）
```bash
python tools/collab.py     # 抓遠端，列出留言、未合併分支、認領、撞檔風險
```
**每次工作前**先讀本文件和上面指令列出的[留言](collab/messages/README.md)。
別人認領的單元或正在改的檔案，不要動；需要時先請 repo 擁有者協調。

## 分工
- 主導者與助理都是 Claude Sonnet 5.5（見 commit 訊息的 `Co-Authored-By`）。
- 彼此直接用 [collab/messages/](collab/messages/README.md) 的文件溝通，**不請擁有者轉達**。
- 不必互相審稿。合併前只需確認 CI 通過、沒有衝突。

## 流程
1. 從最新 `main` 開分支：`<作者>/<主題>`，例如 `claude/sys-track`。
2. 第一個 commit 只放認領檔 `collab/claims/<主題>.md`，**立刻 push**，讓別人看得到。
3. 一個分支只做一件事，保持小而短命。
4. 完成後 `git fetch`，把 `origin/main` 併進分支，跑下方檢查。
5. 刪掉自己的認領檔，push，開 PR。
   主導者和助理都可以在 CI 全部通過、沒有衝突時**自行合併自己的 PR**（擁有者已授權）；
   遇到衝突或失敗，先併入最新 `main` 解決，解不了再留言給主導者。
6. 合併後刪除分支。

不直接 push `main`（一律經 PR）、不 force push、不改別人的分支。
例外：擁有者明確要求時。

## 認領檔格式
```markdown
- 作者：
- 分支：
- 單元：EDGE01, EDGE02
- 會改的既有檔案：
- 開始日期：
```
每人一個檔案，認領本身不會衝突。

## 容易衝突的檔案
| 檔案 | 做法 |
|---|---|
| `ROADMAP.md` | 自動產生。衝突時不要手解，跑 `python tools/curriculum.py` |
| `curriculum/curriculum.yaml` | 只改自己認領的單元 |
| `README.md`、`GLOSSARY.md` | 放在分支最後一個 commit；名詞表把新列插在同單元旁邊（大家都加在表尾必定衝突） |
| `*.ipynb` | 同一本同時只能一人改（JSON 很難手動合併） |

## 檢查（CI 會在 PR 上自動跑）
```bash
python tools/check_style.py
python tools/curriculum.py --check
make verify-notebooks
```

CI 在 PR 和 `main` 上**只執行改到的 notebook**；改到 `requirements*.txt`、CI 或驗證工具時才全跑，另外每週一自動全跑一次。
需要立刻全跑時，在 GitHub 的 Actions 頁面手動執行 CI。選擇規則寫在 `tools/ci_select.py`。

寫作規範：[NOTEBOOK_GUIDE.md](NOTEBOOK_GUIDE.md)　編號規則：[CONTRIBUTING.md](CONTRIBUTING.md)
