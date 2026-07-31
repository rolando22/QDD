#!/usr/bin/env python3
"""Resolve and verify a Sky QA test plan or split-plan manifest."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path


TC_HEADING = re.compile(r"(?m)^### (TC-(\d+))\b.*$")
SHA256 = re.compile(r"[0-9a-f]{64}")
PART_NAME = re.compile(r"part-(\d{3})\.md")
MANIFEST_ROW = re.compile(
    r"^\|\s*(part-\d{3}\.md)\s*\|\s*(TC-\d+)\s*\|\s*(TC-\d+)\s*"
    r"\|\s*(\d+)\s*\|\s*([0-9a-f]{64})\s*\|$"
)


@dataclass(frozen=True)
class ParsedPlan:
    raw: bytes
    text: str
    preamble: str
    ids: list[str]
    cases: list[str]


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def expected_id(index: int) -> str:
    return f"TC-{index:02d}"


def parse_plan(path: Path, start_index: int = 1) -> ParsedPlan:
    raw = path.read_bytes()
    text = raw.decode("utf-8")
    matches = list(TC_HEADING.finditer(text))
    if not matches:
        raise ValueError(f"test plan has no TC headings: {path}")

    ids = [match.group(1) for match in matches]
    expected = [
        expected_id(index) for index in range(start_index, start_index + len(ids))
    ]
    if ids != expected:
        raise ValueError("TC IDs must be globally sequential from TC-01 without gaps")

    cases = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        cases.append(text[match.start() : end])
    return ParsedPlan(raw, text, text[: matches[0].start()], ids, cases)


def manifest_value(text: str, label: str) -> str:
    match = re.search(rf"(?m)^{re.escape(label)}:\s*(.+?)\s*$", text)
    if not match:
        raise ValueError(f"manifest is missing {label}")
    return match.group(1)


def resolve_manifest(manifest: Path) -> dict[str, object]:
    manifest = manifest.resolve()
    text = manifest.read_text(encoding="utf-8")

    source_value = manifest_value(text, "Source")
    source_ref = Path(source_value)
    if source_ref.is_absolute():
        raise ValueError("manifest Source must be relative to the manifest")
    source = (manifest.parent / source_ref).resolve()
    execution_root = manifest.parent.parent.resolve()
    try:
        source.relative_to(execution_root)
    except ValueError as exc:
        raise ValueError("manifest Source escapes the plan workspace") from exc
    if not source.is_file():
        raise ValueError(f"manifest source does not exist: {source_value}")

    source_hash = manifest_value(text, "Source SHA-256")
    if not SHA256.fullmatch(source_hash):
        raise ValueError("manifest Source SHA-256 is invalid")
    source_plan = parse_plan(source)
    if digest(source_plan.raw) != source_hash:
        raise ValueError("manifest source SHA-256 does not match the source plan")

    total_value = manifest_value(text, "Total TCs")
    if not total_value.isdigit() or int(total_value) < 1:
        raise ValueError("manifest Total TCs must be a positive integer")
    total_tcs = int(total_value)

    rows = []
    for line in text.splitlines():
        match = MANIFEST_ROW.fullmatch(line)
        if match:
            rows.append(match.groups())
    if not rows:
        raise ValueError("manifest has no part rows")

    execution_files = []
    combined_ids: list[str] = []
    for row_index, (name, first, last, count_value, part_hash) in enumerate(rows, 1):
        name_match = PART_NAME.fullmatch(name)
        if not name_match or int(name_match.group(1)) != row_index:
            raise ValueError("manifest part files must be ordered consecutively from part-001.md")
        part = manifest.parent / name
        if not part.is_file():
            raise ValueError(f"manifest part does not exist: {name}")
        part_plan = parse_plan(part, len(combined_ids) + 1)
        if digest(part_plan.raw) != part_hash:
            raise ValueError(f"manifest SHA-256 does not match {name}")

        count = int(count_value)
        if count != len(part_plan.ids):
            raise ValueError(f"manifest TC count does not match {name}")
        if first != part_plan.ids[0] or last != part_plan.ids[-1]:
            raise ValueError(f"manifest TC range does not match {name}")

        start = len(combined_ids)
        expected_part = source_plan.preamble + "".join(
            source_plan.cases[start : start + count]
        )
        if part_plan.text != expected_part:
            raise ValueError(f"{name} content does not match the authoritative source plan")

        combined_ids.extend(part_plan.ids)
        execution_files.append(str(part.resolve()))

    if total_tcs != len(combined_ids) or total_tcs != len(source_plan.ids):
        raise ValueError("manifest Total TCs does not match source and part counts")
    if combined_ids != source_plan.ids:
        raise ValueError("manifest parts do not preserve the source TC sequence")

    return {
        "input_type": "manifest",
        "manifest": str(manifest),
        "source": str(source),
        "source_sha256": source_hash,
        "total_tcs": total_tcs,
        "execution_files": execution_files,
    }


def resolve_input(path: Path) -> dict[str, object]:
    path = path.resolve()
    if not path.is_file():
        raise ValueError(f"test plan input does not exist: {path}")
    if path.name == "manifest.md":
        return resolve_manifest(path)

    plan = parse_plan(path)
    return {
        "input_type": "plan",
        "manifest": None,
        "source": str(path),
        "source_sha256": digest(plan.raw),
        "total_tcs": len(plan.ids),
        "execution_files": [str(path)],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("test_plan_or_manifest", type=Path)
    args = parser.parse_args()
    try:
        resolved = resolve_input(args.test_plan_or_manifest)
    except (OSError, UnicodeError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(resolved, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
