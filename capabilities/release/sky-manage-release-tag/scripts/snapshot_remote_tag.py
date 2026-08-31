#!/usr/bin/env python3
"""Fetch one authoritative remote release tag into an isolated local ref."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any


class SnapshotError(RuntimeError):
    """The remote tag could not be snapshotted without ambiguity."""


RELEASE_TAG_RE = re.compile(
    r"^v(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)$"
)


def git(repo: Path, arguments: list[str], *, required: bool = True) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo), *arguments],
        check=False,
        capture_output=True,
        text=True,
    )
    if required and result.returncode != 0:
        raise SnapshotError(result.stderr.strip() or "git command failed")
    return result.stdout.strip() if result.returncode == 0 else ""


def validate(repo: Path, remote: str, tag: str) -> str:
    if not RELEASE_TAG_RE.fullmatch(tag):
        raise SnapshotError("tag must use exact vX.Y.Z release syntax")
    tracking_ref = f"refs/qdd/remote-tags/{remote}/{tag}"
    git(repo, ["check-ref-format", tracking_ref])
    return tracking_ref


def remote_snapshot(repo: Path, remote: str, tag: str) -> dict[str, str]:
    full_ref = f"refs/tags/{tag}"
    output = git(
        repo,
        ["ls-remote", "--tags", remote, full_ref, f"{full_ref}^{{}}"],
    )
    refs: dict[str, str] = {}
    for line in output.splitlines():
        fields = line.split()
        if len(fields) == 2:
            refs[fields[1]] = fields[0].lower()
    object_sha = refs.get(full_ref)
    peeled_sha = refs.get(f"{full_ref}^{{}}")
    if not object_sha:
        raise SnapshotError(f"remote tag does not exist: {tag}")
    if not peeled_sha:
        raise SnapshotError(f"remote release tag is not annotated: {tag}")
    return {"object_sha": object_sha, "peeled_sha": peeled_sha}


def local_snapshot(repo: Path, tag: str) -> dict[str, Any]:
    full_ref = f"refs/tags/{tag}"
    object_sha = git(
        repo,
        ["rev-parse", "--verify", "--end-of-options", full_ref],
        required=False,
    )
    if not object_sha:
        return {"exists": False}
    return {
        "exists": True,
        "object_sha": object_sha.lower(),
        "peeled_sha": git(
            repo,
            ["rev-parse", "--verify", "--end-of-options", f"{full_ref}^{{}}"],
        ).lower(),
    }


def snapshot(repo: Path, remote: str, tag: str) -> dict[str, Any]:
    repo = repo.resolve()
    git(repo, ["rev-parse", "--git-dir"])
    tracking_ref = validate(repo, remote, tag)
    before = remote_snapshot(repo, remote, tag)
    git(
        repo,
        [
            "fetch",
            "--quiet",
            "--no-tags",
            remote,
            f"+refs/tags/{tag}:{tracking_ref}",
        ],
    )
    fetched = {
        "object_sha": git(repo, ["rev-parse", tracking_ref]).lower(),
        "peeled_sha": git(repo, ["rev-parse", f"{tracking_ref}^{{}}"]).lower(),
    }
    after = remote_snapshot(repo, remote, tag)
    if before != after:
        raise SnapshotError("remote tag changed while it was being snapshotted; retry")
    if fetched != after:
        raise SnapshotError("fetched tag does not match fresh remote object and peeled refs")
    local = local_snapshot(repo, tag)
    local_matches = bool(
        local.get("exists")
        and local.get("object_sha") == after["object_sha"]
        and local.get("peeled_sha") == after["peeled_sha"]
    )
    return {
        "status": "PASS",
        "tag": tag,
        "remote": remote,
        "remote_object_sha": after["object_sha"],
        "remote_peeled_sha": after["peeled_sha"],
        "tracking_ref": tracking_ref,
        "source_ref": after["peeled_sha"],
        "local": local,
        "local_matches_remote": local_matches,
        "local_stale": bool(local.get("exists") and not local_matches),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--remote", default="origin")
    parser.add_argument("--tag", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        print(json.dumps(snapshot(args.repo, args.remote, args.tag), indent=2, sort_keys=True))
        return 0
    except SnapshotError as error:
        print(f"BLOCKED: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
