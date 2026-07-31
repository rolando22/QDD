#!/usr/bin/env python3
"""Discover Sky repositories related to Sabre/SWS/host integrations.

Outputs:
- repo-index.json: local and optional remote repository evidence.
- discovery-tasks.md: actionable task backlog for the agent/reviewer.

The script intentionally uses only Python stdlib. Remote GitLab discovery is
optional and uses `glab api` when `--remote` is provided.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any
from urllib.parse import quote


EXCLUDE_DIRS = {
    ".git",
    ".idea",
    ".next",
    ".nuxt",
    ".turbo",
    ".venv",
    "__pycache__",
    "build",
    "coverage",
    "dist",
    "node_modules",
    "tmp",
}

EXCLUDE_REPOS = {
    ".tmp-app-business-navbar-inspect",
    "_worktrees",
    "SkySkills",
    "SkyDocs",
    "html-docs",
    "logs",
    "output",
    "reports",
    "skydocs-spec",
}

EXCLUDE_FILES = {
    "package-lock.json",
    "npm-shrinkwrap.json",
    "pnpm-lock.yaml",
    "yarn.lock",
}

TEXT_EXTENSIONS = {
    ".bash",
    ".conf",
    ".env",
    ".feature",
    ".graphql",
    ".html",
    ".ini",
    ".js",
    ".json",
    ".md",
    ".mjs",
    ".properties",
    ".sh",
    ".ts",
    ".tsx",
    ".txt",
    ".vue",
    ".xml",
    ".yaml",
    ".yml",
}

LOCAL_PATTERNS = [
    {
        "id": "binary-security-token",
        "pattern": r"BinarySecurityToken",
        "category": "direct-soap",
        "weight": 6,
        "task": "Map SOAP session token usage and release/ignore behavior.",
    },
    {
        "id": "sso-generate-token",
        "pattern": r"SSO_GenerateToken|GenerateTokenRQ|GenerateTokenRS",
        "category": "direct-soap",
        "weight": 6,
        "task": "Map Sabre SSO token generation and retry/error handling.",
    },
    {
        "id": "sabre-command",
        "pattern": r"SabreCommandLLSRQ|SabreCommand",
        "category": "direct-soap",
        "weight": 5,
        "task": "Catalog SabreCommand functional errors and parser paths.",
    },
    {
        "id": "travel-itinerary",
        "pattern": r"TravelItineraryReadRS|TravelItinerary|GetReservationRQ|GetReservationRS",
        "category": "direct-soap",
        "weight": 5,
        "task": "Map reservation read responses and missing-field warnings.",
    },
    {
        "id": "air-ticketing",
        "pattern": r"AirTicket|AirTicketRQ|TicketingDocument|Ticketing|TicketDoc",
        "category": "direct-soap",
        "weight": 4,
        "task": "Catalog ticketing/document errors and thrown messages.",
    },
    {
        "id": "sabre-session-manager-client",
        "pattern": r"@skyairline/sabre-session-manager-client|sabre-session-manager-client|fetchSessionToken|releaseSessionToken|sabreDcClientWithContext",
        "category": "session-client",
        "weight": 6,
        "task": "Map session-manager usage, token lifecycle, and downstream calls.",
    },
    {
        "id": "sabre-config",
        "pattern": r"CLIENTS?\.SABRE|clients[._-]sabre|sabre-dc|sabre-ws|SABRE_WS|SABRE_DC|CLIENT_SABRE",
        "category": "direct-config",
        "weight": 3,
        "task": "Locate host endpoints, timeouts, and environment config keys.",
    },
    {
        "id": "sabre-auth-headers",
        "pattern": r"x-client-id|x-session-context-id|X-session-context-id|SoapSabreAuthGuard|SabreAuthGuard",
        "category": "session-client",
        "weight": 4,
        "task": "Map auth/session headers propagated to Sabre/SWS clients.",
    },
    {
        "id": "invalid-security-token",
        "pattern": r"InvalidSecurityToken|USG_INVALID_SECURITY_TOKEN|Client\.InvalidSecurityToken",
        "category": "known-error",
        "weight": 7,
        "task": "Document invalid token propagation and session-manager checks.",
    },
    {
        "id": "retryable-network",
        "pattern": r"ECONNABORTED|ECONNRESET|ECONNREFUSED|ETIMEDOUT|EAI_AGAIN|ENOTFOUND|socket hang up|status code 50[234]|statusCode.?50[234]",
        "category": "known-error",
        "weight": 4,
        "task": "Catalog retry policy and max-attempt behavior.",
    },
    {
        "id": "sabre-generic-error",
        "pattern": r"SabreSonic|Error getting .*Sabre|Error .*Sabre|SABRE.*ERROR|GENERAL SABRE ERROR|ERR\.SP\.PROVIDER_ERROR|ApplicationError|NotProcessed",
        "category": "known-error",
        "weight": 4,
        "task": "Normalize generic Sabre messages into actionable categories.",
    },
    {
        "id": "pnr-domain",
        "pattern": r"\bPNR\b|sabreH2|sabreH8|retrieve-pnr|reservation.*sabre",
        "category": "related-domain",
        "weight": 1,
        "task": "Check if this repo only propagates Sabre data or calls host directly.",
    },
]

REMOTE_PROJECT_TERMS = [
    "sabre",
    "sws",
    "pnr",
    "ticket-doc",
    "session-manager",
    "low-fare",
    "reservation-cancel",
    "add-seats",
]

REMOTE_BLOB_TERMS = [
    "BinarySecurityToken",
    "SabreCommandLLSRQ",
    "sabre-session-manager-client",
    "sabreDcClientWithContext",
    "TravelItineraryReadRS",
    "GetReservationRQ",
    "InvalidSecurityToken",
    "SABRE_WS",
    "CLIENTS.SABRE",
]


def default_work_dir(workspace: Path) -> Path:
    return workspace / ".sky-ai" / "work" / "sky-triage-sabre"


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def read_text(path: Path, max_bytes: int) -> str | None:
    try:
        if path.stat().st_size > max_bytes:
            return None
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None


def sanitize_evidence_line(line: str) -> str:
    if re.search(r"BinarySecurityToken|binary security token", line, re.IGNORECASE):
        return "BinarySecurityToken: PRESENTE/REDACTED"
    return line.strip()[:240]


def is_repo_dir(path: Path) -> bool:
    if not path.is_dir() or path.name in EXCLUDE_REPOS or path.name.startswith("."):
        return False
    markers = [".git", "package.json", "src", "changelog.md", "CHANGELOG.md"]
    return any((path / marker).exists() for marker in markers)


def find_local_repos(workspace: Path) -> list[Path]:
    return sorted([child for child in workspace.iterdir() if is_repo_dir(child)], key=lambda p: p.name.lower())


def iter_text_files(repo: Path, max_files: int) -> tuple[list[Path], bool]:
    files: list[Path] = []
    truncated = False
    for root, dirs, names in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        for name in names:
            if name in EXCLUDE_FILES:
                continue
            path = Path(root) / name
            if path.suffix.lower() not in TEXT_EXTENSIONS and name not in {"Dockerfile", "package.json"}:
                continue
            files.append(path)
            if len(files) >= max_files:
                return files, True
    return files, truncated


def scan_repo(repo: Path, workspace: Path, regexes: list[tuple[dict[str, Any], re.Pattern[str]]], max_files: int, max_bytes: int) -> dict[str, Any]:
    files, truncated = iter_text_files(repo, max_files)
    counters: Counter[str] = Counter()
    categories: Counter[str] = Counter()
    examples: dict[str, list[dict[str, Any]]] = defaultdict(list)
    matched_files: set[str] = set()

    for path in files:
        text = read_text(path, max_bytes)
        if text is None:
            continue
        rel = path.relative_to(workspace).as_posix()
        for line_no, line in enumerate(text.splitlines(), start=1):
            for meta, regex in regexes:
                if regex.search(line):
                    counters[meta["id"]] += 1
                    categories[meta["category"]] += 1
                    matched_files.add(rel)
                    if len(examples[meta["id"]]) < 5:
                        examples[meta["id"]].append(
                            {
                                "path": rel,
                                "line": line_no,
                                "text": sanitize_evidence_line(line),
                                "category": meta["category"],
                                "task": meta["task"],
                            }
                        )

    score = sum(counters[meta["id"]] * meta["weight"] for meta, _ in regexes)
    role = classify_repo(counters, categories, repo.name)
    return {
        "name": repo.name,
        "path": repo.relative_to(workspace).as_posix(),
        "role": role,
        "score": score,
        "matched_file_count": len(matched_files),
        "scanned_file_count": len(files),
        "scan_truncated": truncated,
        "pattern_counts": dict(sorted(counters.items())),
        "category_counts": dict(sorted(categories.items())),
        "examples": dict(examples),
    }


def classify_repo(counters: Counter[str], categories: Counter[str], repo_name: str) -> str:
    direct = categories["direct-soap"] + categories["direct-config"]
    session = categories["session-client"]
    known_error = categories["known-error"]
    name = repo_name.lower()
    if "configuration" in name or name == "config-server":
        return "host-config"
    if direct >= 3 or "sabre" in name or name.startswith("sws-"):
        return "direct-host-integration"
    if session >= 2:
        return "session-client"
    if known_error >= 2:
        return "host-error-propagator"
    if counters:
        return "host-related"
    return "no-sabre-evidence"


def run_glab_api(path: str, timeout: int) -> tuple[Any | None, str | None]:
    if shutil.which("glab") is None:
        return None, "glab not found"
    try:
        result = subprocess.run(
            ["glab", "api", path],
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, str(exc)
    if result.returncode != 0:
        return None, (result.stderr or result.stdout).strip()
    try:
        return json.loads(result.stdout), None
    except json.JSONDecodeError as exc:
        return None, f"invalid json from glab: {exc}"


def encoded_group_path(gitlab_group: str) -> str:
    group = gitlab_group.strip().strip("/")
    if not group:
        raise ValueError("GitLab group path must not be empty")
    return quote(group, safe="")


def remote_project_search(gitlab_group: str, timeout: int) -> tuple[list[dict[str, Any]], list[str]]:
    errors: list[str] = []
    found: dict[int, dict[str, Any]] = {}
    group_path = encoded_group_path(gitlab_group)
    for term in REMOTE_PROJECT_TERMS:
        payload, error = run_glab_api(
            f"groups/{group_path}/projects?include_subgroups=true&per_page=100&search={term}",
            timeout,
        )
        if error:
            errors.append(f"project search {term}: {error}")
            continue
        for item in payload or []:
            project_id = item.get("id")
            if project_id is None:
                continue
            found.setdefault(
                int(project_id),
                {
                    "id": int(project_id),
                    "path_with_namespace": item.get("path_with_namespace"),
                    "ssh_url_to_repo": item.get("ssh_url_to_repo"),
                    "web_url": item.get("web_url"),
                    "matched_project_terms": [],
                    "matched_blob_terms": [],
                    "blob_hits": [],
                },
            )
            found[int(project_id)]["matched_project_terms"].append(term)
    return list(found.values()), errors


def remote_blob_search(
    gitlab_group: str,
    timeout: int,
    max_project_lookups: int,
) -> tuple[list[dict[str, Any]], list[str]]:
    errors: list[str] = []
    found: dict[int, dict[str, Any]] = {}
    group_path = encoded_group_path(gitlab_group)
    for term in REMOTE_BLOB_TERMS:
        payload, error = run_glab_api(
            f"groups/{group_path}/search?scope=blobs&search={term}&per_page=50",
            timeout,
        )
        if error:
            errors.append(f"blob search {term}: {error}")
            continue
        for item in payload or []:
            project_id = item.get("project_id")
            if project_id is None:
                continue
            project_id = int(project_id)
            found.setdefault(
                project_id,
                {
                    "id": project_id,
                    "path_with_namespace": None,
                    "ssh_url_to_repo": None,
                    "web_url": None,
                    "matched_project_terms": [],
                    "matched_blob_terms": [],
                    "blob_hits": [],
                },
            )
            if term not in found[project_id]["matched_blob_terms"]:
                found[project_id]["matched_blob_terms"].append(term)
            found[project_id]["blob_hits"].append({"term": term, "path": item.get("path")})

    unresolved = [project_id for project_id, item in found.items() if not item["path_with_namespace"]]
    for project_id in unresolved[:max_project_lookups]:
        payload, error = run_glab_api(f"projects/{project_id}", timeout)
        if error:
            errors.append(f"project lookup {project_id}: {error}")
            continue
        found[project_id]["path_with_namespace"] = payload.get("path_with_namespace")
        found[project_id]["ssh_url_to_repo"] = payload.get("ssh_url_to_repo")
        found[project_id]["web_url"] = payload.get("web_url")

    return list(found.values()), errors


def merge_remote(projects: list[dict[str, Any]], blobs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    merged: dict[int, dict[str, Any]] = {}
    for item in projects + blobs:
        project_id = item.get("id")
        if project_id is None:
            continue
        project_id = int(project_id)
        base = merged.setdefault(
            project_id,
            {
                "id": project_id,
                "path_with_namespace": item.get("path_with_namespace"),
                "ssh_url_to_repo": item.get("ssh_url_to_repo"),
                "web_url": item.get("web_url"),
                "matched_project_terms": [],
                "matched_blob_terms": [],
                "blob_hits": [],
            },
        )
        for key in ("path_with_namespace", "ssh_url_to_repo", "web_url"):
            if not base.get(key) and item.get(key):
                base[key] = item[key]
        for term in item.get("matched_project_terms", []):
            if term not in base["matched_project_terms"]:
                base["matched_project_terms"].append(term)
        for term in item.get("matched_blob_terms", []):
            if term not in base["matched_blob_terms"]:
                base["matched_blob_terms"].append(term)
        base["blob_hits"].extend(item.get("blob_hits", []))

    def remote_score(item: dict[str, Any]) -> int:
        return len(item["matched_project_terms"]) + (3 * len(item["matched_blob_terms"])) + len(item["blob_hits"])

    for item in merged.values():
        item["score"] = remote_score(item)
        if item["matched_blob_terms"]:
            item["role"] = "remote-code-host-evidence"
        elif any(term in {"sabre", "sws", "session-manager"} for term in item["matched_project_terms"]):
            item["role"] = "remote-name-host-candidate"
        else:
            item["role"] = "remote-related-candidate"
    return sorted(merged.values(), key=lambda item: (-item["score"], item.get("path_with_namespace") or ""))


def build_tasks(index: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# Sky Sabre Discovery Tasks")
    lines.append("")
    lines.append(f"Generated: {index['generated_at']}")
    lines.append("")
    lines.append("Principle: current skills and memories are seed evidence only; do not assume complete coverage.")
    lines.append("")
    lines.append("## P0 - Direct host integrations")
    lines.append("")
    direct = [repo for repo in index["local_repos"] if repo["role"] in {"direct-host-integration", "session-client"}]
    for repo in direct[:30]:
        lines.append(f"- [ ] `{repo['name']}` ({repo['role']}, score {repo['score']}): map endpoints, clients, retries, thrown errors, and log signatures.")
        for pattern_id, examples in list(repo.get("examples", {}).items())[:3]:
            first = examples[0]
            lines.append(f"  - evidence `{pattern_id}`: `{first['path']}:{first['line']}`")
    if not direct:
        lines.append("- [ ] No local direct host integrations found; run remote discovery and clone candidates.")

    lines.append("")
    lines.append("## P1 - Remote candidates to clone or inspect")
    lines.append("")
    remote = index.get("remote_repos", [])
    for repo in remote[:40]:
        path = repo.get("path_with_namespace") or f"project:{repo.get('id')}"
        terms = ", ".join(repo.get("matched_blob_terms") or repo.get("matched_project_terms") or [])
        lines.append(f"- [ ] `{path}` ({repo.get('role')}, score {repo.get('score')}): inspect because matched `{terms}`.")
        hits = repo.get("blob_hits") or []
        for hit in hits[:2]:
            lines.append(f"  - code hit `{hit.get('term')}` in `{hit.get('path')}`")
    if not remote:
        lines.append("- [ ] Remote discovery not run or no remote candidates found.")

    lines.append("")
    lines.append("## P2 - Error catalog enrichment")
    lines.append("")
    lines.append("- [ ] For each P0/P1 repo, add entries to the workspace-local `error-catalog.json` with signatures, category, likely services, quick checks, and confidence rules.")
    lines.append("- [ ] Promote confirmed production findings from logs/Dynatrace into the catalog as `status: confirmed`; leave unverified findings as `candidate`.")
    lines.append("- [ ] Keep evidence separated by `repo`, `path`, `log`, `deployed`, and `inference` when documenting a new signature.")
    lines.append("")
    lines.append("## P3 - Agent validation")
    lines.append("")
    lines.append("- [ ] Run `sabre_triage_agent.py --log-text '<known error>'` for each confirmed catalog signature.")
    lines.append("- [ ] Verify the output points to the expected category, service family, and 1-3 concrete checks.")
    lines.append("- [ ] If output is vague, enrich the catalog before changing the script.")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Discover Sabre/SWS/host repositories and generate task backlog.")
    parser.add_argument("--workspace", default=str(Path.cwd()), help="Sky workspace path.")
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Directory for generated artifacts. Defaults to <workspace>/.sky-ai/work/sky-triage-sabre.",
    )
    parser.add_argument("--remote", action="store_true", help="Run remote GitLab project and code discovery using glab.")
    parser.add_argument(
        "--gitlab-group",
        default=os.environ.get("SKY_GITLAB_GROUP_PATH"),
        help="Exact GitLab group path. Required for --remote; may come from SKY_GITLAB_GROUP_PATH.",
    )
    parser.add_argument("--max-files-per-repo", type=int, default=2500)
    parser.add_argument("--max-file-bytes", type=int, default=500_000)
    parser.add_argument("--remote-timeout", type=int, default=20)
    parser.add_argument("--max-remote-project-lookups", type=int, default=80)
    parser.add_argument("--json", action="store_true", help="Print repo-index JSON to stdout.")
    args = parser.parse_args()

    workspace = Path(args.workspace).expanduser().resolve()
    if not workspace.is_dir():
        parser.error(f"workspace is not a directory: {workspace}")
    if args.remote and not (args.gitlab_group or "").strip():
        parser.error("--remote requires --gitlab-group or SKY_GITLAB_GROUP_PATH")

    output_dir = (
        Path(args.output_dir).expanduser().resolve()
        if args.output_dir
        else default_work_dir(workspace)
    )
    output_dir.mkdir(parents=True, exist_ok=True)

    regexes = [(meta, re.compile(meta["pattern"], re.IGNORECASE)) for meta in LOCAL_PATTERNS]
    local_repos = [
        scan_repo(repo, workspace, regexes, args.max_files_per_repo, args.max_file_bytes)
        for repo in find_local_repos(workspace)
    ]
    local_repos = [repo for repo in local_repos if repo["score"] > 0]
    local_repos.sort(key=lambda repo: (-repo["score"], repo["name"]))

    remote_repos: list[dict[str, Any]] = []
    remote_errors: list[str] = []
    if args.remote:
        projects, errors = remote_project_search(args.gitlab_group, args.remote_timeout)
        remote_errors.extend(errors)
        blobs, errors = remote_blob_search(
            args.gitlab_group,
            args.remote_timeout,
            args.max_remote_project_lookups,
        )
        remote_errors.extend(errors)
        remote_repos = merge_remote(projects, blobs)

    index = {
        "generated_at": utc_now(),
        "workspace": ".",
        "gitlab_group": args.gitlab_group.strip() if args.remote else None,
        "remote_enabled": args.remote,
        "local_pattern_ids": [meta["id"] for meta in LOCAL_PATTERNS],
        "remote_project_terms": REMOTE_PROJECT_TERMS,
        "remote_blob_terms": REMOTE_BLOB_TERMS,
        "local_repos": local_repos,
        "remote_repos": remote_repos,
        "remote_errors": remote_errors,
    }

    (output_dir / "repo-index.json").write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (output_dir / "discovery-tasks.md").write_text(build_tasks(index), encoding="utf-8")

    summary = {
        "local_repos": len(local_repos),
        "remote_repos": len(remote_repos),
        "remote_errors": len(remote_errors),
        "repo_index": os.path.relpath(output_dir / "repo-index.json", workspace),
        "discovery_tasks": os.path.relpath(output_dir / "discovery-tasks.md", workspace),
    }
    if args.json:
        print(json.dumps(index, indent=2, ensure_ascii=False))
    else:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
