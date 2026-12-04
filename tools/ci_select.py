#!/usr/bin/env python3
"""決定 CI 要執行哪些 notebook：只有改到的才跑，影響全部的檔案改動時全跑。

不給 --base 代表全跑（每週排程、手動執行，或找不到比較基準）。
"""

import argparse
import os
import subprocess

from verify_notebooks import LITERT_UNITS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 這些檔案改了，沒辦法判斷影響哪幾本，整組重跑
SHARED = ("tools/verify_notebooks.py", "tools/ci_select.py", ".github/workflows/ci.yml")
MAIN_DEPS = ("requirements.txt", "requirements-dl.txt", "requirements-tf.txt")
LITERT_DEPS = ("requirements-litert.txt",)
# curriculum/ 裡這些檔案不會影響 notebook 的執行結果
HARMLESS = (".md", "curriculum/curriculum.yaml")

ALL = "all"


def select(changed):
    """回傳 (一般工作, LiteRT 工作)；每項是 ALL 或要跑的 notebook 清單。"""
    main, litert = [], []
    main_all = litert_all = False
    for path in changed:
        if path in SHARED:
            return ALL, ALL
        if path in MAIN_DEPS:
            main_all = True
        elif path in LITERT_DEPS:
            litert_all = True
        elif path.startswith("curriculum/"):
            if path.endswith(".ipynb"):
                if os.path.exists(os.path.join(ROOT, path)):
                    if os.path.basename(path).startswith(LITERT_UNITS):
                        litert.append(path)
                    else:
                        main.append(path)
            elif not path.endswith(HARMLESS):
                # 資料檔之類：不知道哪本會讀它，保守起見全跑
                main_all = litert_all = True
    return (ALL if main_all else main), (ALL if litert_all else litert)


def changed_files(base):
    """列出 base 到 HEAD 改過的檔案；比較失敗回傳 None。"""
    result = subprocess.run(
        ["git", "-c", "core.quotepath=false", "diff", "--name-only", "--no-renames", base, "HEAD"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return None
    return result.stdout.splitlines()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="", help="比較基準的 commit；留空代表全跑")
    args = parser.parse_args()

    changed = changed_files(args.base) if args.base else None
    if changed is None:
        chosen = (ALL, ALL)
    else:
        chosen = select(changed)

    lines = []
    for name, value in zip(("main", "litert"), chosen):
        run = value == ALL or len(value) > 0
        files = "" if value == ALL else " ".join(value)
        lines.append(f"{name}_run={'true' if run else 'false'}")
        lines.append(f"{name}_files={files}")
        label = "全部" if value == ALL else (files or "略過")
        print(f"{name}: {label}")

    output = os.environ.get("GITHUB_OUTPUT")
    if output:
        with open(output, "a", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
