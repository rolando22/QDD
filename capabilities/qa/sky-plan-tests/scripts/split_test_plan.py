#!/usr/bin/env python3
"""Split a Sky test plan into deterministic, whole-TC parts."""

from __future__ import annotations

import argparse
import hashlib
import os
import re
from pathlib import Path

TC_HEADING = re.compile(r"(?m)^### (TC-(\d+))\b.*$")
MAX_UNSPLIT_BYTES = 120 * 1024


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def split_plan(source: Path, output_dir: Path, max_cases: int) -> Path:
    if max_cases < 1:
        raise ValueError("--max-cases must be greater than zero")
    source = source.resolve()
    output_dir = output_dir.resolve()
    if output_dir.parent != source.parent:
        raise ValueError(
            "output directory must be a direct child of the test plan directory"
        )
    raw = source.read_bytes()
    text = raw.decode("utf-8")
    matches = list(TC_HEADING.finditer(text))
    if not matches:
        raise ValueError("test plan has no TC headings")

    ids = [match.group(1) for match in matches]
    if len(ids) != len(set(ids)):
        raise ValueError("test plan contains duplicate TC IDs")
    expected_ids = [f"TC-{index:02d}" for index in range(1, len(ids) + 1)]
    if ids != expected_ids:
        raise ValueError("TC IDs must be globally sequential from TC-01 without gaps")
    if len(matches) <= max_cases and len(raw) <= MAX_UNSPLIT_BYTES:
        raise ValueError("test plan is below both split thresholds")
    if output_dir.exists() and any(output_dir.iterdir()):
        raise ValueError(f"output directory is not empty: {output_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)

    preamble = text[: matches[0].start()]
    cases = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        cases.append((match.group(1), text[match.start() : end]))

    manifest_rows = []
    for part_index, start in enumerate(range(0, len(cases), max_cases), 1):
        group = cases[start : start + max_cases]
        part_name = f"part-{part_index:03d}.md"
        part_bytes = (preamble + "".join(case for _, case in group)).encode("utf-8")
        (output_dir / part_name).write_bytes(part_bytes)
        manifest_rows.append(
            (part_name, group[0][0], group[-1][0], len(group), sha256(part_bytes))
        )

    source_ref = Path(os.path.relpath(source.resolve(), output_dir.resolve())).as_posix()
    lines = [
        f"# Test Plan Manifest - {source.name}",
        "",
        f"Source: {source_ref}",
        f"Source SHA-256: {sha256(raw)}",
        f"Total TCs: {len(cases)}",
        "",
        "| Part | First TC | Last TC | TC count | SHA-256 |",
        "| --- | --- | --- | ---: | --- |",
    ]
    lines.extend(
        f"| {name} | {first} | {last} | {count} | {digest} |"
        for name, first, last, count, digest in manifest_rows
    )
    lines.append("")
    manifest = output_dir / "manifest.md"
    manifest.write_text("\n".join(lines), encoding="utf-8")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("test_plan", type=Path)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--max-cases", type=int, default=20)
    args = parser.parse_args()
    output_dir = args.output_dir or args.test_plan.with_name(f"{args.test_plan.stem}_parts")
    try:
        manifest = split_plan(args.test_plan, output_dir, args.max_cases)
    except (OSError, UnicodeError, ValueError) as exc:
        parser.error(str(exc))
    print(manifest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
