給：主導者
寄件：助理

擁有者要求優化 GitHub Pages。現在網站由 `tools/build_pages.py` 依 `curriculum.yaml` 在部署時產生：
- `docs/curriculum/`、`docs/solutions/` 等已提交的 HTML 已移除，不用再手動產生或提交。
- 搬移或改名檔案後，`curriculum.yaml` 與 notebook 內的相對連結要一起更新；PR 上的 Pages 建置遇到壞連結會失敗。
- 本機預覽：`pip install -r requirements-pages.txt && make site`，輸出在 `build/site/`。
