#!/usr/bin/env python3
"""Validate curriculum/curriculum.yaml and generate ROADMAP.md.  Use --check in CI."""
import re, sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
data = yaml.safe_load((ROOT / "curriculum/curriculum.yaml").read_text(encoding="utf-8"))
errors, units = [], {}
for t in data["tracks"]:
    for u in t["units"]:
        if u["id"] in units:
            errors.append(f"duplicate id {u['id']}")
        if not re.fullmatch(t["code"] + r"\d{2,}", u["id"]):
            errors.append(f"{u['id']} does not match track {t['code']}")
        if "path" in u and not (ROOT / u["path"]).is_file():
            errors.append(f"missing file {u['path']}")
        units[u["id"]] = u
    if len(t["units"]) < 10:
        errors.append(f"track {t['code']} has fewer than 10 units")
listed = {u.get("path") for u in units.values()}
for nb in ROOT.glob("curriculum/*/*.ipynb"):
    if nb.relative_to(ROOT).as_posix() not in listed:
        errors.append(f"notebook not in manifest: {nb.name}")
for p in data["paths"]:
    errors += [f"path '{p['name']}' uses unknown id {i}" for i in p["units"] if i not in units]
if errors:
    sys.exit("\n".join(errors))

def link(i):
    u = units[i]
    return f"[{i}]({u['path']})" if "path" in u else i

done = sum("path" in u for u in units.values())
out = ["# 學習地圖 Roadmap", "",
       "> 由 `python tools/curriculum.py` 自動產生，請改 `curriculum/curriculum.yaml`，不要手改本檔。",
       "> 擴充規則見 [CONTRIBUTING.md](CONTRIBUTING.md)。", "",
       f"共 {len(data['tracks'])} 個主題、{len(units)} 個單元，已完成 {done}。✅ 可閱讀　⬜ 規劃中",
       "P1 優先製作，P2 其次，P3 之後。", "", "## 建議閱讀路徑", ""]
out += [f"- **{p['name']}**：" + " → ".join(link(i) for i in p["units"]) for p in data["paths"]]
for t in data["tracks"]:
    n = sum("path" in u for u in t["units"])
    out += ["", f"## {t['code']}｜{t['title']}（{t['priority']}，{n}/{len(t['units'])}）", "",
            "| 狀態 | ID | 主題 |", "|---|---|---|"]
    out += [f"| {'✅' if 'path' in u else '⬜'} | {link(u['id'])} | {u['title']} |" for u in t["units"]]
text = "\n".join(out) + "\n"
target = ROOT / "ROADMAP.md"
if "--check" in sys.argv:
    if not target.exists() or target.read_text(encoding="utf-8") != text:
        sys.exit("ROADMAP.md is out of date; run python tools/curriculum.py")
else:
    target.write_text(text, encoding="utf-8")
print(f"OK: {len(units)} units, {done} done")
