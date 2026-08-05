#!/usr/bin/env python3
"""Audit git commits that carry Sky Jira Release trailers."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from release_unit_format import output_manifest, output_markdown


TRAILER_KEYS = {
    "Jira-Release",
    "Jira-Release-Id",
    "Jira-Release-Url",
    "Release-Unit",
    "Epic",
    "Refs",
    "Deploy-Scope",
    "Config-Change",
    "RabbitMQ-Change",
    "DB-Change",
}


def run_git(repo: Path, args: list[str]) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    if result.returncode != 0:
        raise SystemExit(result.stderr.strip() or f"git failed: {' '.join(args)}")
    return result.stdout


def parse_trailers(body: str) -> dict[str, str]:
    trailers: dict[str, str] = {}
    for line in body.splitlines():
        match = re.match(r"^([A-Za-z][A-Za-z0-9-]*):\s*(.+?)\s*$", line)
        if not match:
            continue
        key, value = match.group(1), match.group(2)
        if key in TRAILER_KEYS:
            trailers[key] = value
    return trailers


def normalize_release_value(value: str | None) -> str | None:
    if not value:
        return None
    normalized = value.strip()
    if normalized.lower().startswith("ru-"):
        normalized = normalized[3:]
    return re.sub(r"\s+", " ", normalized).casefold()


def normalize_release_unit(value: str | None) -> str | None:
    """Legacy compatibility for older tests and Release-Unit trailers."""
    normalized = normalize_release_value(value)
    return normalized.upper() if normalized else None


def collect_commits(repo: Path, rev_range: str) -> list[dict[str, object]]:
    raw = run_git(repo, ["log", "--reverse", "--format=%H%x00%s%x00%B%x1e", rev_range])
    commits: list[dict[str, object]] = []
    for chunk in raw.strip("\x1e\n").split("\x1e"):
        if not chunk.strip():
            continue
        parts = chunk.split("\x00", 2)
        if len(parts) != 3:
            continue
        sha, subject, body = parts
        trailers = parse_trailers(body)
        commits.append(
            {
                "sha": sha,
                "short": sha[:8],
                "subject": subject.strip(),
                "trailers": trailers,
            }
        )
    return commits


def release_matches(
    trailers: dict[str, str],
    jira_release: str | None,
    jira_release_id: str | None,
    legacy_release_unit: str | None,
) -> bool:
    expected_id = normalize_release_value(jira_release_id)
    actual_id = normalize_release_value(trailers.get("Jira-Release-Id"))
    if expected_id and actual_id == expected_id:
        return True

    expected_release = normalize_release_value(jira_release)
    actual_release = normalize_release_value(trailers.get("Jira-Release"))
    if expected_release and actual_release == expected_release:
        return True

    expected_legacy = normalize_release_value(legacy_release_unit)
    actual_legacy = normalize_release_value(trailers.get("Release-Unit"))
    return bool(expected_legacy and actual_legacy == expected_legacy)


def filter_commits(
    commits: list[dict[str, object]],
    jira_release: str | None,
    jira_release_id: str | None,
    legacy_release_unit: str | None,
) -> list[dict[str, object]]:
    if not (jira_release or jira_release_id or legacy_release_unit):
        return commits
    filtered = []
    for commit in commits:
        trailers = commit["trailers"]
        assert isinstance(trailers, dict)
        if release_matches(trailers, jira_release, jira_release_id, legacy_release_unit):
            filtered.append(commit)
    return filtered


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--range", required=True, dest="rev_range")
    parser.add_argument("--jira-release")
    parser.add_argument("--jira-release-id")
    parser.add_argument("--jira-release-url")
    parser.add_argument("--release-unit", help="Legacy Release-Unit trailer filter.")
    parser.add_argument("--version")
    parser.add_argument("--base-tag")
    parser.add_argument("--base-tag-source", choices=["prod", "stage-candidate", "manual"])
    parser.add_argument(
        "--base-tag-status",
        choices=["already-in-prod", "expected-before-this-release", "manually-approved"],
    )
    parser.add_argument("--format", choices=["json", "markdown", "manifest"], default="markdown")
    return parser


def render_output(args: argparse.Namespace, commits: list[dict[str, object]]) -> str:
    selected = filter_commits(commits, args.jira_release, args.jira_release_id, args.release_unit)
    if args.format == "json":
        return json.dumps({"commits": selected, "total": len(commits)}, indent=2)
    if args.format == "manifest":
        return output_manifest(
            args.repo,
            args.rev_range,
            args.jira_release or args.release_unit,
            args.jira_release_id,
            args.jira_release_url,
            selected,
            args.version,
            args.base_tag,
            args.base_tag_source,
            args.base_tag_status,
        )
    return output_markdown(commits, selected)


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    commits = collect_commits(args.repo, args.rev_range)
    print(render_output(args, commits))
    return 0


if __name__ == "__main__":
    sys.exit(main())
