#!/usr/bin/env python3
"""Snapshot a remote tag and resolve the exact user-selected rebuild source."""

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
SHA_RE = re.compile(r"^[0-9a-fA-F]{40,64}$")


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


def validate_tag(tag: str) -> None:
    if not RELEASE_TAG_RE.fullmatch(tag):
        raise SnapshotError("tag must use exact vX.Y.Z release syntax")


def immutable_tracking_ref(
    repo: Path, remote: str, tag: str, object_sha: str
) -> str:
    tracking_ref = f"refs/qdd/remote-tag-snapshots/{remote}/{tag}/{object_sha}"
    git(repo, ["check-ref-format", tracking_ref])
    return tracking_ref


def ref_snapshot(repo: Path, ref: str) -> dict[str, str]:
    return {
        "object_sha": git(
            repo, ["rev-parse", "--verify", "--end-of-options", ref]
        ).lower(),
        "peeled_sha": git(
            repo, ["rev-parse", "--verify", "--end-of-options", f"{ref}^{{}}"]
        ).lower(),
    }


def is_ancestor(repo: Path, ancestor: str, descendant: str) -> bool:
    result = subprocess.run(
        ["git", "-C", str(repo), "merge-base", "--is-ancestor", ancestor, descendant],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode not in {0, 1}:
        raise SnapshotError(result.stderr.strip() or "git merge-base failed")
    return result.returncode == 0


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
    return {"exists": True, **ref_snapshot(repo, full_ref)}


def snapshot(
    repo: Path, remote: str, tag: str, selected_ref: str | None
) -> dict[str, Any]:
    repo = repo.resolve()
    git(repo, ["rev-parse", "--git-dir"])
    validate_tag(tag)
    if selected_ref is not None and not (
        selected_ref.startswith("refs/") or SHA_RE.fullmatch(selected_ref)
    ):
        raise SnapshotError("source ref must be a full refs/... name or full commit SHA")

    local_before = local_snapshot(repo, tag)
    selected_before = ref_snapshot(repo, selected_ref) if selected_ref else None
    before = remote_snapshot(repo, remote, tag)
    tracking_ref = immutable_tracking_ref(repo, remote, tag, before["object_sha"])
    git(
        repo,
        [
            "fetch",
            "--quiet",
            "--no-tags",
            remote,
            f"refs/tags/{tag}:{tracking_ref}",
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
    if local != local_before:
        raise SnapshotError("local tag changed while evidence was being collected; retry")
    if selected_ref:
        selected = ref_snapshot(repo, selected_ref)
        if selected != selected_before:
            raise SnapshotError("selected source changed while evidence was being collected; retry")
        source_kind = "explicit_local_ref"
        source_input = selected_ref
    else:
        selected = after
        source_kind = "remote_published_tag"
        source_input = "remote"

    local_matches = bool(
        local.get("exists")
        and local.get("object_sha") == after["object_sha"]
        and local.get("peeled_sha") == after["peeled_sha"]
    )
    source_contains_remote = is_ancestor(
        repo, after["peeled_sha"], selected["peeled_sha"]
    )
    remote_contains_source = is_ancestor(
        repo, selected["peeled_sha"], after["peeled_sha"]
    )
    if selected["peeled_sha"] == after["peeled_sha"]:
        relationship = "same_commit"
    elif source_contains_remote:
        relationship = "selected_source_contains_remote"
    elif remote_contains_source:
        relationship = "remote_contains_selected_source"
    else:
        relationship = "diverged"

    return {
        "status": "PASS",
        "tag": tag,
        "remote": remote,
        "remote_object_sha": after["object_sha"],
        "remote_peeled_sha": after["peeled_sha"],
        "tracking_ref": tracking_ref,
        "source_input": source_input,
        "source_kind": source_kind,
        "source_ref": selected["peeled_sha"],
        "source_relationship": relationship,
        "source_contains_remote": source_contains_remote,
        "remote_contains_source": remote_contains_source,
        "requires_exclusion_confirmation": bool(
            selected["peeled_sha"] != after["peeled_sha"]
            and not source_contains_remote
        ),
        "local": local,
        "local_matches_remote": local_matches,
        "local_stale": bool(local.get("exists") and not local_matches),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--remote", default="origin")
    parser.add_argument("--tag", required=True)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument(
        "--source-remote",
        action="store_true",
        help="use the freshly snapshotted published remote tag as the source",
    )
    source.add_argument(
        "--source-ref",
        help="use this explicit full refs/... name or full commit SHA as the source",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        selected_ref = None if args.source_remote else args.source_ref
        print(
            json.dumps(
                snapshot(args.repo, args.remote, args.tag, selected_ref),
                indent=2,
                sort_keys=True,
            )
        )
        return 0
    except SnapshotError as error:
        print(f"BLOCKED: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
