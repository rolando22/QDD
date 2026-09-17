#!/usr/bin/env python3
"""Validate and render the QDD Sky seed without owning provider storage."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

MARKER_RE = re.compile(r"^QDD-SEED-([A-Z-]+):\s*(.+)$")
SECTION_RE = re.compile(
    r"(?ms)^### (?P<heading>[^\n]+)\n\n(?P<body>.*?)(?=^### |^## |\Z)"
)


class SeedError(ValueError):
    pass


def resolve_memory_dir(explicit: str | None) -> Path:
    if explicit:
        return Path(explicit).expanduser().resolve()
    script = Path(__file__).resolve()
    for ancestor in script.parents:
        for relative in (Path("docs/memory"), Path("_qdd-docs/memory")):
            candidate = ancestor / relative
            if (candidate / "qdd-sky.seed.json").is_file():
                return candidate
    raise SeedError("cannot locate docs/memory or _qdd-docs/memory")


def checksum(payload: str) -> str:
    return "sha256:" + hashlib.sha256(payload.encode("utf-8")).hexdigest()


def parse_sections(text: str) -> dict[str, str]:
    sections: dict[str, str] = {}
    for match in SECTION_RE.finditer(text):
        heading = match.group("heading").strip()
        body = match.group("body").strip()
        sections[heading] = f"# {heading}\n\n{body}\n"
    return sections


def load_seed(memory_dir: Path) -> tuple[dict[str, Any], dict[str, str]]:
    manifest_path = memory_dir / "qdd-sky.seed.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    source = memory_dir / manifest.get("source", "")
    if not source.is_file():
        raise SeedError(f"missing seed source: {source}")
    sections = parse_sections(source.read_text(encoding="utf-8"))
    return manifest, sections


def validate(
    manifest: dict[str, Any],
    sections: dict[str, str],
    *,
    verify_checksums: bool = True,
) -> None:
    if manifest.get("schema_version") != 1:
        raise SeedError("schema_version must be 1")
    if not isinstance(manifest.get("seed_version"), int):
        raise SeedError("seed_version must be an integer")
    if manifest.get("provider_scope") != "project":
        raise SeedError("provider_scope must be project")
    if manifest.get("topic_prefix") != "qdd-sky/":
        raise SeedError("topic_prefix must be qdd-sky/")

    entries = manifest.get("entries")
    if not isinstance(entries, list) or not entries:
        raise SeedError("entries must be a non-empty list")

    ids: set[str] = set()
    active_headings: set[str] = set()
    for entry in entries:
        entry_id = entry.get("id")
        if not isinstance(entry_id, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", entry_id):
            raise SeedError(f"invalid entry id: {entry_id!r}")
        if entry_id in ids:
            raise SeedError(f"duplicate entry id: {entry_id}")
        ids.add(entry_id)

        status = entry.get("status")
        if status == "retired":
            if not entry.get("retirement"):
                raise SeedError(f"retired entry lacks retirement reason: {entry_id}")
            continue
        if status != "active":
            raise SeedError(f"invalid status for {entry_id}: {status!r}")

        heading = entry.get("heading")
        if heading not in sections:
            raise SeedError(f"active entry has no source section: {entry_id}")
        active_headings.add(heading)
        expected = checksum(sections[heading])
        actual = entry.get("checksum")
        if not isinstance(actual, str) or not (
            actual == "PENDING" or re.fullmatch(r"sha256:[0-9a-f]{64}", actual)
        ):
            raise SeedError(f"invalid checksum for {entry_id}: {actual!r}")
        if verify_checksums and actual != expected:
            raise SeedError(f"checksum mismatch for {entry_id}: expected {expected}, got {actual}")
        if entry.get("type") not in {"learning", "pattern"}:
            raise SeedError(f"invalid memory type for {entry_id}")
        if not isinstance(entry.get("tags"), list) or not entry["tags"]:
            raise SeedError(f"active entry lacks tags: {entry_id}")

    extra = set(sections) - active_headings
    if extra:
        raise SeedError(f"source sections missing active manifest entries: {sorted(extra)}")


def desired_record(manifest: dict[str, Any], sections: dict[str, str], entry: dict[str, Any]) -> dict[str, Any]:
    payload = sections[entry["heading"]]
    content = (
        f"QDD-SEED-ID: {entry['id']}\n"
        f"QDD-SEED-VERSION: {manifest['seed_version']}\n"
        f"QDD-SEED-CHECKSUM: {entry['checksum']}\n"
        f"QDD-SEED-SOURCE: {manifest['source']}\n\n"
        f"{payload}"
    )
    return {
        "id": entry["id"],
        "title": entry["heading"],
        "topic_key": manifest["topic_prefix"] + entry["id"],
        "type": entry["type"],
        "scope": manifest["provider_scope"],
        "checksum": entry["checksum"],
        "tags": entry["tags"],
        "content": content,
    }


def extract_existing(raw: Any) -> list[dict[str, Any]]:
    if not isinstance(raw, list):
        raise SeedError("existing provider state must be a normalized JSON array")
    required = {"project", "scope", "topic_key", "content"}
    observations: list[dict[str, Any]] = []
    for index, item in enumerate(raw):
        if not isinstance(item, dict):
            raise SeedError(f"existing observation {index} must be an object")
        missing = required - set(item)
        if missing:
            raise SeedError(
                f"existing observation {index} lacks required fields: {sorted(missing)}"
            )
        if not all(isinstance(item[field], str) and item[field] for field in required):
            raise SeedError(f"existing observation {index} has invalid identity or content fields")
        observations.append(item)
    return observations


def parse_managed_content(content: str) -> tuple[dict[str, str], str]:
    header, separator, payload = content.partition("\n\n")
    if not separator:
        return {}, ""
    markers: dict[str, str] = {}
    for line in header.splitlines():
        match = MARKER_RE.match(line)
        if match:
            markers[match.group(1).lower().replace("-", "_")] = match.group(2).strip()
    return markers, payload


def normalize_engram_result(text: str) -> dict[str, str]:
    """Normalize Engram mem_get_observation's documented text result."""
    if not isinstance(text, str) or not text.strip():
        raise SeedError("Engram observation result must be non-empty text")
    header, separator, remainder = text.partition("\n")
    if not separator or not re.fullmatch(r"#\S+ \[[^\]]+\] .+", header.strip()):
        raise SeedError("Engram observation result has an unsupported header")

    metadata_match = re.search(r"(?m)^Session:\s*.*$", remainder)
    if not metadata_match:
        raise SeedError("Engram observation result lacks metadata")
    content = remainder[: metadata_match.start()].rstrip() + "\n"
    metadata_text = remainder[metadata_match.start() :]
    metadata: dict[str, str] = {}
    for key in ("Project", "Scope", "Topic"):
        match = re.search(rf"(?m)^{key}:\s*(.+?)\s*$", metadata_text)
        if not match:
            raise SeedError(f"Engram observation result lacks {key}")
        metadata[key.lower()] = match.group(1).strip()
    return {
        "observation_header": header.strip(),
        "project": metadata["project"],
        "scope": metadata["scope"],
        "topic_key": metadata["topic"],
        "content": content,
    }


def build_plan(
    manifest: dict[str, Any],
    sections: dict[str, str],
    existing: list[dict[str, Any]],
    project: str,
) -> list[dict[str, Any]]:
    plan: list[dict[str, Any]] = []
    for entry in manifest["entries"]:
        topic_key = manifest["topic_prefix"] + entry["id"]
        matches = []
        for item in existing:
            if item.get("topic_key") != topic_key or item.get("scope", "project") != "project":
                continue
            if item["project"] != project:
                continue
            matches.append(item)

        desired = desired_record(manifest, sections, entry) if entry["status"] == "active" else entry
        row = {"id": entry["id"], "topic_key": topic_key,
               "approval_id": checksum(json.dumps(
                   {"project": project, "desired": desired,
                    "observed": sorted(matches, key=lambda item: json.dumps(item, sort_keys=True))},
                   sort_keys=True, ensure_ascii=False))}
        if entry["status"] == "retired":
            state = "RETIRED_PRESERVED" if matches else "RETIRED_NOT_PRESENT"
            plan.append({**row, "state": state})
            continue
        if not matches:
            plan.append({**row, "state": "ADD"})
            continue
        if len(matches) != 1:
            plan.append({**row, "state": "CONFLICT"})
            continue

        markers, payload = parse_managed_content(str(matches[0].get("content", "")))
        stored_id = markers.get("id")
        stored_checksum = markers.get("checksum")
        actual_checksum = checksum(payload) if payload else ""
        if stored_id != entry["id"] or not stored_checksum or stored_checksum != actual_checksum:
            state = "CONFLICT"
        elif stored_checksum == entry["checksum"]:
            state = "UNCHANGED"
        elif not re.fullmatch(r"[0-9]+", markers.get("version", "")):
            state = "CONFLICT"
        elif int(markers["version"]) >= manifest["seed_version"]:
            state = "CONFLICT"
        else:
            state = "UPDATE"
        plan.append({**row, "state": state})
    return plan


def verify_engram_write(manifest: dict, sections: dict, existing: list[dict],
                        project: str, approved: list[dict], entry_id: str) -> dict:
    """Bind one write to the approved seed and freshly read provider observation."""
    previous = [row for row in approved if row.get("id") == entry_id]
    current = [row for row in build_plan(manifest, sections, existing, project)
               if row["id"] == entry_id]
    if (len(previous) != 1 or len(current) != 1
            or current[0]["state"] not in ("ADD", "UPDATE")
            or previous[0] != current[0]):
        raise SeedError(f"CONFLICT: {entry_id} changed after approval; preview a new plan")
    entry = next(entry for entry in manifest["entries"] if entry["id"] == entry_id)
    return desired_record(manifest, sections, entry)


def parser() -> argparse.ArgumentParser:
    command = argparse.ArgumentParser()
    command.add_argument("--memory-dir")
    subcommands = command.add_subparsers(dest="command", required=True)
    subcommands.add_parser("check")
    subcommands.add_parser("list")
    render = subcommands.add_parser("render")
    render.add_argument("--id", required=True)
    plan = subcommands.add_parser("plan")
    plan.add_argument("--existing-file", required=True)
    plan.add_argument("--project", required=True)
    verify = subcommands.add_parser("verify-engram")
    verify.add_argument("--existing-file", required=True)
    verify.add_argument("--project", required=True)
    verify.add_argument("--approved-plan", required=True)
    verify.add_argument("--id", required=True)
    normalize = subcommands.add_parser("normalize-engram")
    normalize.add_argument("--input-file", required=True)
    return command


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        memory_dir = resolve_memory_dir(args.memory_dir)
        manifest, sections = load_seed(memory_dir)
        validate(manifest, sections)
        if args.command == "check":
            active = sum(entry["status"] == "active" for entry in manifest["entries"])
            retired = sum(entry["status"] == "retired" for entry in manifest["entries"])
            print(f"VALID active={active} retired={retired} seed_version={manifest['seed_version']}")
        elif args.command == "list":
            for entry in manifest["entries"]:
                print(json.dumps({key: entry[key] for key in ("id", "heading", "status")}, ensure_ascii=False))
        elif args.command == "render":
            entry = next((item for item in manifest["entries"] if item["id"] == args.id), None)
            if not entry or entry["status"] != "active":
                raise SeedError(f"active seed id not found: {args.id}")
            print(json.dumps(desired_record(manifest, sections, entry), ensure_ascii=False))
        elif args.command == "plan":
            raw = json.loads(Path(args.existing_file).read_text(encoding="utf-8"))
            print(json.dumps(build_plan(manifest, sections, extract_existing(raw), args.project), indent=2))
        elif args.command == "normalize-engram":
            result = Path(args.input_file).read_text(encoding="utf-8")
            print(json.dumps(normalize_engram_result(result), ensure_ascii=False))
        elif args.command == "verify-engram":
            raw = json.loads(Path(args.existing_file).read_text(encoding="utf-8"))
            approved = json.loads(Path(args.approved_plan).read_text(encoding="utf-8"))
            if not isinstance(approved, list) or not all(isinstance(row, dict) for row in approved):
                raise SeedError("approved plan must be the JSON array returned by plan")
            print(json.dumps(verify_engram_write(manifest, sections, extract_existing(raw),
                                                args.project, approved, args.id), ensure_ascii=False))
        return 0
    except (OSError, json.JSONDecodeError, SeedError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
