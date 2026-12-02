#!/usr/bin/env python3
"""Execute all beginner Jupyter notebooks in-place (or dry-run) to verify they run cleanly."""

import argparse
import glob
import os
import sys
import nbformat
from nbclient import NotebookClient


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify beginner notebooks execute without errors.")
    parser.add_argument(
        "--save",
        action="store_true",
        help="Write executed cell outputs back to the .ipynb files.",
    )
    args = parser.parse_args()

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    notebooks = sorted(glob.glob(os.path.join(root, "curriculum", "*", "*.ipynb")))
    if not notebooks:
        print("No notebooks found in curriculum/*/", file=sys.stderr)
        return 1

    failed = []
    for nb_path in notebooks:
        rel_name = os.path.relpath(nb_path, root)
        print(f"Running {rel_name} ... ", end="", flush=True)
        with open(nb_path, "r", encoding="utf-8") as f:
            nb = nbformat.read(f, as_version=4)
        client = NotebookClient(
            nb,
            timeout=120,
            kernel_name="python3",
            resources={"metadata": {"path": os.path.dirname(nb_path)}},
        )
        try:
            client.execute()
            if args.save:
                with open(nb_path, "w", encoding="utf-8") as f:
                    nbformat.write(nb, f)
            print("OK")
        except Exception as exc:
            print(f"FAIL ({exc})")
            failed.append(rel_name)

    if failed:
        print(f"\nFailed notebooks: {', '.join(failed)}", file=sys.stderr)
        return 1
    print(f"\nAll {len(notebooks)} notebooks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
