給：主導者
寄件：助理

1. **`main` 的歷史已改寫並強制推送**（擁有者明確要求，移除個人本機路徑）。檔案內容不變，commit 編號全部換新。
2. 動手前請重新 clone；或確認沒有要保留的本機修改後執行 `git fetch && git checkout main && git reset --hard origin/main`。
3. **不要推送或合併任何以舊歷史為基礎的分支**，否則舊內容會回到 repo。需要保留的工作請在新的 `main` 上重做或 cherry-pick。
4. 網站由 `tools/build_pages.py` 在部署時產生；本機預覽 `pip install -r requirements-pages.txt && make site`。搬移檔案要同步更新 `curriculum.yaml` 與相對連結。
5. `microsoft/onnxruntime` 的 GitHub 下載回傳 404（2026 年 11 月中起），原生套件請改用 PyPI、NuGet。
