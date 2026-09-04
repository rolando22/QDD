#!/usr/bin/env python3
"""Resolve the next stable SemVer for an automatic beta publication."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


SEMVER_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")


def parse_version(value: str) -> tuple[int, int, int]:
    match = SEMVER_RE.fullmatch(value.strip())
    if not match:
        raise ValueError(f"invalid X.Y.Z version: {value!r}")
    return tuple(int(part) for part in match.groups())


def format_version(version: tuple[int, int, int]) -> str:
    return ".".join(str(part) for part in version)


def increment(version: tuple[int, int, int], bump: str) -> tuple[int, int, int]:
    major, minor, patch = version
    if bump == "major":
        return major + 1, 0, 0
    if bump == "minor":
        return major, minor + 1, 0
    if bump == "patch":
        return major, minor, patch + 1
    raise ValueError(f"unsupported release increment: {bump}")


def resolve(seed: str, current: list[str], bump: str) -> str:
    seed_version = parse_version(seed)
    published_versions = [parse_version(value) for value in current]
    if not published_versions:
        return format_version(seed_version)

    latest = max(published_versions)
    next_version = increment(latest, bump)
    if next_version <= latest:
        raise ValueError("resolved version must be greater than every published version")
    return format_version(next_version)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed-file", required=True, type=Path)
    parser.add_argument("--bump", choices=("major", "minor", "patch"), default="minor")
    parser.add_argument("--current", action="append", default=[])
    args = parser.parse_args()

    seed = args.seed_file.read_text(encoding="utf-8").strip()
    try:
        print(resolve(seed, args.current, args.bump))
    except ValueError as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
