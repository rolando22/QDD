#!/usr/bin/env python3
"""Plan or apply narrow release metadata edits without JSON reserialization."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any


class MetadataError(RuntimeError):
    """Unsafe or unsupported metadata input."""


SEMVER_RE = re.compile(r"^(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)$")


def validate_version(version: str) -> None:
    if not SEMVER_RE.fullmatch(version):
        raise MetadataError("version must use X.Y.Z semantic version syntax")


def safe_repo_file(repo: Path, path: Path) -> Path:
    """Return an in-repository metadata target without following symlinks."""
    repo = repo.resolve()
    if path.is_symlink():
        raise MetadataError(f"release metadata target cannot be a symlink: {path.name}")
    try:
        path.resolve().relative_to(repo)
    except ValueError as error:
        raise MetadataError(f"release metadata target escapes repository: {path}") from error
    return path


def require_clean_worktree(repo: Path) -> None:
    result = subprocess.run(
        ["git", "-C", str(repo), "status", "--porcelain"],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise MetadataError("repository must be a Git worktree for --write")
    if result.stdout.strip():
        raise MetadataError("repository worktree must be clean before --write")


class JsonStringEditor:
    """Locate selected JSON string values and replace only their lexical spans."""

    def __init__(self, text: str, replacements: dict[tuple[object, ...], str]) -> None:
        self.text = text
        self.replacements = replacements
        self.index = 0
        self.spans: list[tuple[int, int, str, tuple[object, ...]]] = []

    def skip_space(self) -> None:
        while self.index < len(self.text) and self.text[self.index].isspace():
            self.index += 1

    def parse_string(self) -> tuple[str, int, int]:
        self.skip_space()
        if self.index >= len(self.text) or self.text[self.index] != '"':
            raise MetadataError("expected a JSON string")
        start = self.index
        self.index += 1
        escaped = False
        while self.index < len(self.text):
            character = self.text[self.index]
            self.index += 1
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == '"':
                token = self.text[start : self.index]
                return json.loads(token), start, self.index
        raise MetadataError("unterminated JSON string")

    def parse_value(self, path: tuple[object, ...]) -> None:
        self.skip_space()
        if self.index >= len(self.text):
            raise MetadataError("unexpected end of JSON")
        character = self.text[self.index]
        if character == "{":
            self.parse_object(path)
        elif character == "[":
            self.parse_array(path)
        elif character == '"':
            _, start, end = self.parse_string()
            if path in self.replacements:
                self.spans.append((start, end, self.replacements[path], path))
        else:
            match = re.match(r"(?:true|false|null|-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?)", self.text[self.index :])
            if not match:
                raise MetadataError(f"unsupported JSON token at character {self.index}")
            self.index += len(match.group(0))

    def parse_object(self, path: tuple[object, ...]) -> None:
        self.index += 1
        self.skip_space()
        if self.index < len(self.text) and self.text[self.index] == "}":
            self.index += 1
            return
        while True:
            key, _, _ = self.parse_string()
            self.skip_space()
            if self.index >= len(self.text) or self.text[self.index] != ":":
                raise MetadataError("expected ':' after JSON object key")
            self.index += 1
            self.parse_value((*path, key))
            self.skip_space()
            if self.index < len(self.text) and self.text[self.index] == "}":
                self.index += 1
                return
            if self.index >= len(self.text) or self.text[self.index] != ",":
                raise MetadataError("expected ',' or '}' in JSON object")
            self.index += 1

    def parse_array(self, path: tuple[object, ...]) -> None:
        self.index += 1
        self.skip_space()
        if self.index < len(self.text) and self.text[self.index] == "]":
            self.index += 1
            return
        item_index = 0
        while True:
            self.parse_value((*path, item_index))
            item_index += 1
            self.skip_space()
            if self.index < len(self.text) and self.text[self.index] == "]":
                self.index += 1
                return
            if self.index >= len(self.text) or self.text[self.index] != ",":
                raise MetadataError("expected ',' or ']' in JSON array")
            self.index += 1

    def render(self) -> tuple[str, set[tuple[object, ...]]]:
        self.parse_value(())
        self.skip_space()
        if self.index != len(self.text):
            raise MetadataError("unexpected content after JSON document")
        rendered = self.text
        for start, end, value, _ in reversed(self.spans):
            rendered = rendered[:start] + json.dumps(value) + rendered[end:]
        return rendered, {path for _, _, _, path in self.spans}


def update_json_versions(
    text: str,
    replacements: dict[tuple[object, ...], str],
) -> tuple[str, set[tuple[object, ...]]]:
    for path, value in replacements.items():
        if path and path[-1] == "version":
            validate_version(value)
    json.loads(text)
    updated, changed_paths = JsonStringEditor(text, replacements).render()
    json.loads(updated)
    return updated, changed_paths


def add_changelog_entry(text: str, version: str, entry: str) -> str:
    validate_version(version)
    normalized_entry = entry.strip()
    if not normalized_entry:
        raise MetadataError("changelog entry is empty")
    version_pattern = re.compile(
        rf"(?mi)^##\s+\[?v?{re.escape(version)}\]?(?:\s|$)"
    )
    if not version_pattern.search(normalized_entry):
        raise MetadataError(f"changelog entry has no level-two heading for version {version}")
    if version_pattern.search(text):
        raise MetadataError(f"changelog already contains version {version}")
    unreleased = re.search(r"(?mi)^##\s+\[?Unreleased\]?\s*$", text)
    if unreleased:
        following = re.search(r"(?m)^##[ \t]+", text[unreleased.end() :])
        insertion_at = unreleased.end() + following.start() if following else len(text)
        prefix, suffix = text[:insertion_at], text[insertion_at:]
        separator = "" if prefix.endswith("\n\n") else ("\n" if prefix.endswith("\n") else "\n\n")
        ending = "\n\n" if suffix else "\n"
        return f"{prefix}{separator}{normalized_entry}{ending}{suffix}"
    first_section = re.search(r"(?m)^##\s+", text)
    if first_section:
        prefix = "## [Unreleased]\n\n"
        return (
            text[: first_section.start()]
            + prefix
            + normalized_entry
            + "\n\n"
            + text[first_section.start() :]
        )
    separator = "" if not text or text.endswith("\n\n") else ("\n" if text.endswith("\n") else "\n\n")
    return f"{text}{separator}## [Unreleased]\n\n{normalized_entry}\n"


def build_changes(
    repo: Path,
    version: str,
    changelog_entry: str | None,
) -> dict[Path, str]:
    validate_version(version)
    changes: dict[Path, str] = {}
    package = repo / "package.json"
    if package.is_file():
        safe_repo_file(repo, package)
        original = package.read_text(encoding="utf-8")
        updated, found = update_json_versions(original, {("version",): version})
        if ("version",) not in found:
            raise MetadataError("package.json has no top-level string version")
        if updated != original:
            changes[package] = updated

    lockfile = repo / "package-lock.json"
    if lockfile.is_file():
        safe_repo_file(repo, lockfile)
        original = lockfile.read_text(encoding="utf-8")
        updated, found = update_json_versions(
            original,
            {
                ("version",): version,
                ("packages", "", "version"): version,
            },
        )
        if ("version",) not in found:
            raise MetadataError("package-lock.json has no top-level string version")
        if updated != original:
            changes[lockfile] = updated

    if changelog_entry is not None:
        changelog = next(
            (path for path in (repo / "CHANGELOG.md", repo / "changelog.md") if path.is_file()),
            None,
        )
        if changelog is None:
            changelog = repo / "CHANGELOG.md"
            original = "# Changelog\n\n## [Unreleased]\n"
        else:
            safe_repo_file(repo, changelog)
            original = changelog.read_text(encoding="utf-8")
        updated = add_changelog_entry(original, version, changelog_entry)
        if updated != original:
            changes[changelog] = updated

    if not package.is_file() and not lockfile.is_file() and changelog_entry is None:
        raise MetadataError("no supported release metadata input was found")
    return changes


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--version", required=True)
    parser.add_argument(
        "--changelog-entry-file",
        type=Path,
        help="Prepared version section to insert after the complete Unreleased section",
    )
    parser.add_argument(
        "--write",
        action="store_true",
        help="Apply the planned edits; without this flag the command is read-only",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        repo = args.repo.resolve()
        if not repo.is_dir():
            raise MetadataError(f"repository path is not a directory: {repo}")
        entry = (
            args.changelog_entry_file.read_text(encoding="utf-8")
            if args.changelog_entry_file
            else None
        )
        changes = build_changes(repo, args.version, entry)
        if args.write:
            require_clean_worktree(repo)
            for path, content in changes.items():
                path.write_text(content, encoding="utf-8")
        result: dict[str, Any] = {
            "status": "WRITTEN" if args.write else "PLANNED",
            "version": args.version,
            "changed_files": sorted(str(path.relative_to(repo)) for path in changes),
        }
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    except (MetadataError, OSError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
