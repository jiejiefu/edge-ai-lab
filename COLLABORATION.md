# 共同編輯規則（人與 AI 都適用）

## 動手前（必做）
```bash
python tools/collab.py     # 抓遠端，列出未合併分支、認領、撞檔風險
```
別人認領的單元或正在改的檔案，不要動；需要時先請 repo 擁有者協調。

## 流程
1. 從最新 `main` 開分支：`<作者>/<主題>`，例如 `claude/sys-track`。
2. 第一個 commit 只放認領檔 `collab/claims/<主題>.md`，**立刻 push**，讓別人看得到。
3. 一個分支只做一件事，保持小而短命。
4. 完成後 `git fetch`，把 `origin/main` 併進分支，跑下方檢查。
5. 刪掉自己的認領檔，push，開 PR。由 repo 擁有者決定合併。
6. 合併後刪除分支。

不直接 push `main`、不 force push、不改別人的分支。
例外：擁有者明確要求時。

## 認領檔格式
```markdown
- 作者：
- 分支：
- 單元：SYS01, SYS02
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

寫作規範：[NOTEBOOK_GUIDE.md](NOTEBOOK_GUIDE.md)　編號規則：[CONTRIBUTING.md](CONTRIBUTING.md)
