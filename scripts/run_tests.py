#!/usr/bin/env python3

import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    tests = sorted(
        path
        for path in ROOT.glob("**/test_*.py")
        if ".git" not in path.parts and "__pycache__" not in path.parts
    )
    if not tests:
        print("No tests found.", file=sys.stderr)
        return 1

    environment = os.environ.copy()
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    failures = []

    for test_file in tests:
        relative = test_file.relative_to(ROOT)
        print(f"\n=== {relative} ===", flush=True)
        result = subprocess.run(
            [sys.executable, str(test_file)],
            cwd=ROOT,
            env=environment,
            check=False,
        )
        if result.returncode != 0:
            failures.append((relative, result.returncode))

    print(f"\nExecuted {len(tests)} test files.")
    if failures:
        for path, returncode in failures:
            print(f"FAILED {path} (exit {returncode})", file=sys.stderr)
        return 1

    print("All test files passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
