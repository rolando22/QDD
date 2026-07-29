#!/usr/bin/env python3
"""Verify a local release ref chain and optional remote tags without mutation."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any


DEFAULT_METADATA_PATHS = {
    "CHANGELOG.md",
    "changelog.md",
    "package.json",
    "package-lock.json",
    "npm-shrinkwrap.json",
    "pnpm-lock.yaml",
    "yarn.lock",
}


class VerificationError(RuntimeError):
    """Invalid repository, ref, or Git response."""


def git(
    repo: Path,
    arguments: list[str],
    *,
    required: bool = True,
) -> tuple[int, str, str]:
    result = subprocess.run(
        ["git", "-C", str(repo), *arguments],
        check=False,
        capture_output=True,
        text=True,
    )
    if required and result.returncode != 0:
        raise VerificationError(result.stderr.strip() or "git command failed")
    return result.returncode, result.stdout.strip(), result.stderr.strip()


def peel(repo: Path, ref: str) -> str | None:
    code, output, _ = git(
        repo,
        ["rev-parse", "--verify", "--end-of-options", f"{ref}^{{}}"],
        required=False,
    )
    return output if code == 0 else None


def object_type(repo: Path, ref: str) -> str | None:
    code, output, _ = git(repo, ["cat-file", "-t", ref], required=False)
    return output if code == 0 else None


def changed_paths(repo: Path, ref: str) -> list[str]:
    commit = peel(repo, ref)
    if not commit:
        return []
    code, parent, _ = git(
        repo,
        ["rev-parse", "--verify", "--end-of-options", f"{commit}^"],
        required=False,
    )
    if code != 0:
        _, output, _ = git(
            repo,
            ["diff-tree", "--root", "--no-commit-id", "--name-only", "-r", commit],
        )
        return sorted(path for path in output.splitlines() if path)
    _, output, _ = git(
        repo,
        ["diff-tree", "--no-commit-id", "--name-only", "-r", parent, commit],
    )
    return sorted(path for path in output.splitlines() if path)


def remote_tag(repo: Path, remote: str, tag: str) -> dict[str, Any]:
    full_ref = f"refs/tags/{tag}"
    _, output, _ = git(
        repo,
        ["ls-remote", "--tags", remote, full_ref, f"{full_ref}^{{}}"],
    )
    refs: dict[str, str] = {}
    for line in output.splitlines():
        fields = line.split()
        if len(fields) == 2:
            refs[fields[1]] = fields[0]
    return {
        "object_sha": refs.get(full_ref),
        "peeled_sha": refs.get(f"{full_ref}^{{}}") or refs.get(full_ref),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument(
        "--require-annotated",
        action="append",
        default=[],
        metavar="TAG",
        help="Repeat for every tag that must be annotated",
    )
    parser.add_argument(
        "--metadata-only",
        action="append",
        default=[],
        metavar="REF",
        help="Repeat for release commits that may change metadata paths only",
    )
    parser.add_argument(
        "--allow-path",
        action="append",
        default=[],
        help="Additional exact path allowed by --metadata-only",
    )
    parser.add_argument("--remote", help="Compare named local tags with this remote")
    parser.add_argument("refs", nargs="+", help="Ordered refs whose ancestry must hold")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        git(args.repo, ["rev-parse", "--git-dir"])
        refs = [{"ref": ref, "peeled_sha": peel(args.repo, ref)} for ref in args.refs]
        ancestry: list[dict[str, Any]] = []
        for left, right in zip(refs, refs[1:]):
            passed = False
            if left["peeled_sha"] and right["peeled_sha"]:
                code, _, _ = git(
                    args.repo,
                    [
                        "merge-base",
                        "--is-ancestor",
                        str(left["peeled_sha"]),
                        str(right["peeled_sha"]),
                    ],
                    required=False,
                )
                passed = code == 0
            ancestry.append({"from": left["ref"], "to": right["ref"], "pass": passed})

        annotations = [
            {
                "tag": tag,
                "object_type": object_type(args.repo, f"refs/tags/{tag}"),
                "pass": object_type(args.repo, f"refs/tags/{tag}") == "tag",
            }
            for tag in args.require_annotated
        ]

        allowed_paths = DEFAULT_METADATA_PATHS | set(args.allow_path)
        metadata = []
        for ref in args.metadata_only:
            paths = changed_paths(args.repo, ref)
            unexpected = sorted(set(paths) - allowed_paths)
            metadata.append(
                {
                    "ref": ref,
                    "changed_paths": paths,
                    "unexpected_paths": unexpected,
                    "pass": bool(peel(args.repo, ref)) and not unexpected,
                }
            )

        remote = []
        if args.remote:
            for tag in args.require_annotated:
                local_object = git(
                    args.repo,
                    [
                        "rev-parse",
                        "--verify",
                        "--end-of-options",
                        f"refs/tags/{tag}",
                    ],
                    required=False,
                )[1] or None
                local_peeled = peel(args.repo, f"refs/tags/{tag}")
                remote_refs = remote_tag(args.repo, args.remote, tag)
                remote.append(
                    {
                        "tag": tag,
                        "local_object_sha": local_object,
                        "local_peeled_sha": local_peeled,
                        **remote_refs,
                        "pass": (
                            bool(remote_refs["object_sha"])
                            and local_object == remote_refs["object_sha"]
                            and local_peeled == remote_refs["peeled_sha"]
                        ),
                    }
                )

        checks = [
            *(item["peeled_sha"] is not None for item in refs),
            *(item["pass"] for item in ancestry),
            *(item["pass"] for item in annotations),
            *(item["pass"] for item in metadata),
            *(item["pass"] for item in remote),
        ]
        report = {
            "status": "PASS" if all(checks) else "FAIL",
            "refs": refs,
            "ancestry": ancestry,
            "annotated_tags": annotations,
            "metadata_only": metadata,
            "remote_tags": remote,
        }
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0 if report["status"] == "PASS" else 1
    except VerificationError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
