#!/usr/bin/env python3
"""Show unmerged remote branches, their claims, and files touched by more than one."""
import subprocess
from collections import defaultdict


def git(*args):
    result = subprocess.run(["git", *args], capture_output=True, text=True)
    return result.returncode, result.stdout.strip()


def main():
    # Fetch every branch, even in a single-branch clone.
    code, _ = git("fetch", "--prune", "origin", "+refs/heads/*:refs/remotes/origin/*")
    if code:
        raise SystemExit("git fetch failed; the status below would be stale")
    _, refs = git("for-each-ref", "--format=%(refname:short)", "refs/remotes/origin")
    touched = defaultdict(list)
    seen = set()
    print("## 留言")
    for ref in ["origin/main", *refs.splitlines()]:
        _, names = git("ls-tree", "-r", "--name-only", ref, "collab/messages")
        for name in names.splitlines():
            if name.endswith("README.md") or name in seen:
                continue
            seen.add(name)
            _, text = git("-c", "core.quotepath=false", "show", f"{ref}:{name}")
            print(f"\n{name}（{ref}）\n{text}")
    for ref in refs.splitlines():
        if ref in ("origin", "origin/HEAD", "origin/main"):
            continue
        _, ahead = git("log", "--oneline", f"origin/main..{ref}")
        if not ahead:
            continue
        code, files = git("diff", "--name-only", f"origin/main...{ref}")
        if code:
            print(f"\n{ref}: no merge base found, run `git fetch --unshallow`")
            continue
        print(f"\n## {ref}（未合併 {len(ahead.splitlines())} 個 commit）")
        for name in files.splitlines():
            touched[name].append(ref)
            print(f"   {name}")
            if name.startswith("collab/claims/"):
                _, claim = git("show", f"{ref}:{name}")
                print("   " + claim.replace("\n", "\n   "))
    shared = {name: refs for name, refs in touched.items() if len(refs) > 1}
    print("\n## 撞檔風險")
    if not shared:
        print("   目前沒有多個分支改同一檔案")
    for name, owners in sorted(shared.items()):
        print(f"   {name}: {', '.join(owners)}")


if __name__ == "__main__":
    main()
