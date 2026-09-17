#!/usr/bin/env python3
"""Refresh the source seed checksums during QDD maintenance, never installation."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "capabilities/assurance/sky-seed-native-memory/scripts"))
from seed_memory import SeedError, checksum, load_seed, validate


def write_checksums(memory_dir: Path, manifest: dict[str, Any], sections: dict[str, str]) -> None:
    validate(manifest, sections, verify_checksums=False)
    for entry in manifest["entries"]:
        if entry["status"] == "active":
            entry["checksum"] = checksum(sections[entry["heading"]])
    path = memory_dir / "qdd-sky.seed.json"
    path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--memory-dir", type=Path, default=ROOT / "docs/memory")
    args = parser.parse_args()
    try:
        manifest, sections = load_seed(args.memory_dir)
        write_checksums(args.memory_dir, manifest, sections)
    except (OSError, ValueError, SeedError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
