#!/usr/bin/env python3
"""Inspect one local and optional remote release tag without mutating refs."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any


class TagInspectionError(RuntimeError):
    """Invalid input, repository, or Git response."""

RELEASE_TAG_RE = re.compile(
    r"^v(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)$"
)


def validate_release_tag(tag: str) -> None:
    if not RELEASE_TAG_RE.fullmatch(tag):
        raise TagInspectionError("tag must use exact vX.Y.Z release syntax")


def git(repo: Path, arguments: list[str], *, required: bool = True) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo), *arguments],
        check=False,
        capture_output=True,
        text=True,
    )
    if required and result.returncode != 0:
        raise TagInspectionError(result.stderr.strip() or "git command failed")
    return result.stdout.strip() if result.returncode == 0 else ""


def local_tag(repo: Path, tag: str) -> dict[str, Any]:
    full_ref = f"refs/tags/{tag}"
    object_sha = git(
        repo,
        ["rev-parse", "--verify", "--end-of-options", full_ref],
        required=False,
    )
    if not object_sha:
        return {"exists": False}
    object_type = git(repo, ["cat-file", "-t", object_sha])
    peeled_sha = git(
        repo,
        ["rev-parse", "--verify", "--end-of-options", f"{full_ref}^{{}}"],
    )
    message = git(repo, ["for-each-ref", full_ref, "--format=%(contents)"])
    return {
        "exists": True,
        "object_sha": object_sha,
        "object_type": object_type,
        "peeled_sha": peeled_sha,
        "annotated": object_type == "tag",
        "message": message,
    }


def remote_tag(repo: Path, remote: str, tag: str) -> dict[str, Any]:
    full_ref = f"refs/tags/{tag}"
    output = git(
        repo,
        ["ls-remote", "--tags", remote, full_ref, f"{full_ref}^{{}}"],
    )
    refs: dict[str, str] = {}
    for line in output.splitlines():
        fields = line.split()
        if len(fields) == 2:
            refs[fields[1]] = fields[0]
    object_sha = refs.get(full_ref)
    peeled_sha = refs.get(f"{full_ref}^{{}}") or object_sha
    return {
        "exists": bool(object_sha),
        "object_sha": object_sha,
        "peeled_sha": peeled_sha,
        "annotated": bool(object_sha and refs.get(f"{full_ref}^{{}}")),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--tag", required=True, help="Exact tag name, for example v2.1.0")
    parser.add_argument("--remote", help="Read remote refs with git ls-remote")
    parser.add_argument("--expected-commit", help="Expected peeled commit SHA or ref")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        validate_release_tag(args.tag)
        git(args.repo, ["rev-parse", "--git-dir"])
        local = local_tag(args.repo, args.tag)
        remote = remote_tag(args.repo, args.remote, args.tag) if args.remote else None
        expected_sha = (
            git(
                args.repo,
                [
                    "rev-parse",
                    "--verify",
                    "--end-of-options",
                    f"{args.expected_commit}^{{}}",
                ],
            )
            if args.expected_commit
            else None
        )
        checks = {
            "local_exists": bool(local.get("exists")),
            "local_is_annotated": bool(local.get("annotated")),
        }
        if expected_sha:
            checks["expected_commit_matches"] = local.get("peeled_sha") == expected_sha
        if remote is not None:
            checks.update(
                {
                    "remote_exists": bool(remote.get("exists")),
                    "remote_is_annotated": bool(remote.get("annotated")),
                    "remote_object_matches": (
                        local.get("object_sha") == remote.get("object_sha")
                    ),
                    "remote_peeled_matches": (
                        local.get("peeled_sha") == remote.get("peeled_sha")
                    ),
                }
            )
        report = {
            "tag": args.tag,
            "local": local,
            "remote": remote,
            "expected_commit": expected_sha,
            "checks": checks,
            "status": "PASS" if all(checks.values()) else "FAIL",
        }
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0 if report["status"] == "PASS" else 1
    except TagInspectionError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
