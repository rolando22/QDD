#!/usr/bin/env python3
"""Build a compact candidate error catalog from repo-index.json.

This script converts discovery evidence into broad candidate signatures without
copying source snippets. Confirmed incidents should still be promoted manually
with stronger, runtime-backed entries.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from typing import Any


GENERATED_PREFIX = "generated-"
PACKAGE_ROOT = Path(__file__).resolve().parents[1]
SERVICE_REPO_ROLES = {"direct-host-integration", "session-client", "host-error-propagator", "host-related"}
HOST_CALL_ROLES = {"direct-host-integration", "session-client"}
HOST_CALL_CATEGORIES = {"direct-config", "direct-soap", "session-client"}


def default_work_dir(workspace: Path) -> Path:
    return workspace / ".sky-ai" / "work" / "sky-triage-sabre"


def display_path(path: Path, workspace: Path) -> str:
    try:
        return path.relative_to(workspace).as_posix()
    except ValueError:
        return path.as_posix()


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def load_json(path: Path, fallback: Any) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return fallback


def catalog_entries(value: Any) -> list[dict[str, Any]]:
    if isinstance(value, dict):
        value = value.get("entries", [])
    return [item for item in value or [] if isinstance(item, dict)]


def manual_entries(*catalogs: Any) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    seen: set[str] = set()
    for catalog in catalogs:
        for item in catalog_entries(catalog):
            entry_id = str(item.get("id", ""))
            if entry_id.startswith(GENERATED_PREFIX) or entry_id in seen:
                continue
            if entry_id:
                seen.add(entry_id)
            result.append(item)
    return result


def repo_names_with_pattern(
    repo_index: dict[str, Any],
    pattern_id: str,
    max_services: int,
    roles: set[str] | None = SERVICE_REPO_ROLES,
    required_categories: set[str] | None = None,
    min_score: int = 0,
) -> list[str]:
    repos: list[tuple[int, str]] = []
    for repo in repo_index.get("local_repos", []):
        if roles is not None and repo.get("role") not in roles:
            continue
        score = int(repo.get("score", 0))
        if score < min_score:
            continue
        category_counts = repo.get("category_counts", {})
        if required_categories and not any(int(category_counts.get(category, 0)) > 0 for category in required_categories):
            continue
        count = int(repo.get("pattern_counts", {}).get(pattern_id, 0))
        if count <= 0:
            continue
        repos.append((count, repo.get("name", "")))
    repos.sort(key=lambda item: (-item[0], item[1]))
    return [name for _, name in repos if name][:max_services]


def remote_names_with_terms(repo_index: dict[str, Any], terms: set[str], max_services: int) -> list[str]:
    repos: list[tuple[int, str]] = []
    for repo in repo_index.get("remote_repos", []):
        matched = set(repo.get("matched_blob_terms", [])) | set(repo.get("matched_project_terms", []))
        if not matched.intersection(terms):
            continue
        path = repo.get("path_with_namespace") or ""
        name = path.rsplit("/", 1)[-1] if path else str(repo.get("id"))
        repos.append((int(repo.get("score", 0)), name))
    repos.sort(key=lambda item: (-item[0], item[1]))
    return [name for _, name in repos if name][:max_services]


def unique(items: list[str]) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for item in items:
        if item and item not in seen:
            seen.add(item)
            out.append(item)
    return out


def entry(
    entry_id: str,
    category: str,
    signatures: list[str],
    likely_services: list[str],
    quick_checks: list[str],
    generated_at: str,
    confidence: float,
    weight: int = 2,
) -> dict[str, Any]:
    return {
        "id": entry_id,
        "status": "candidate",
        "category": category,
        "weight": weight,
        "confidence": confidence,
        "signatures": signatures,
        "likely_services": unique(likely_services),
        "quick_checks": quick_checks,
        "source": [f"generated:repo-index:{generated_at}"],
        "notes": [
            "Generated from discovery without source snippets. Confirm with runtime evidence before promoting to confirmed."
        ],
    }


def build_entries(repo_index: dict[str, Any], max_services: int) -> list[dict[str, Any]]:
    generated_at = repo_index.get("generated_at") or utc_now()
    session_repos = unique(
        repo_names_with_pattern(repo_index, "sabre-session-manager-client", max_services)
        + remote_names_with_terms(repo_index, {"sabre-session-manager-client", "session-manager"}, max_services)
    )[:max_services]
    soap_repos = unique(
        repo_names_with_pattern(repo_index, "binary-security-token", max_services)
        + repo_names_with_pattern(repo_index, "sso-generate-token", max_services)
        + remote_names_with_terms(repo_index, {"BinarySecurityToken", "GetReservationRQ"}, max_services)
    )[:max_services]
    command_repos = unique(
        repo_names_with_pattern(repo_index, "sabre-command", max_services)
        + remote_names_with_terms(repo_index, {"SabreCommandLLSRQ"}, max_services)
    )[:max_services]
    generic_repos = unique(repo_names_with_pattern(repo_index, "sabre-generic-error", max_services))[:max_services]
    retry_repos = unique(
        repo_names_with_pattern(
            repo_index,
            "retryable-network",
            max_services,
            roles=HOST_CALL_ROLES,
            required_categories=HOST_CALL_CATEGORIES,
            min_score=100,
        )
    )[:max_services]
    ticket_repos = unique(repo_names_with_pattern(repo_index, "air-ticketing", max_services))[:max_services]
    pnr_repos = unique(repo_names_with_pattern(repo_index, "pnr-domain", max_services))[:max_services]

    entries = [
        entry(
            "generated-session-client-usage",
            "session-token",
            ["sabre-session-manager-client", "fetchSessionToken", "releaseSessionToken", "sabreDcClientWithContext"],
            session_repos,
            [
                "If the log mentions session manager client calls, inspect token fetch/release boundaries before classifying as provider outage.",
                "Compare consumer errors with sabre-session-manager and renewal cron logs in the same window.",
            ],
            generated_at,
            confidence=0.58,
            weight=2,
        ),
        entry(
            "generated-soap-token-usage",
            "session-token",
            ["BinarySecurityToken", "SSO_GenerateToken", "GenerateTokenRQ", "GetReservationRQ"],
            soap_repos,
            [
                "Extract the SOAP operation and token lifecycle; preserve relevant local evidence and gate only remote publication.",
                "Check whether close/ignore transaction was attempted after the failing SOAP call.",
            ],
            generated_at,
            confidence=0.56,
            weight=2,
        ),
        entry(
            "generated-sabre-command-errors",
            "functional-sabre-error",
            ["SabreCommandLLSRQ", "SabreCommand", "ERR.SP.PROVIDER_ERROR", "ApplicationError"],
            command_repos,
            [
                "Extract the nested Sabre message before deciding if this is outage, validation, or reservation state.",
                "Look for successful side effects before an ApplicationError; some flows intentionally continue.",
            ],
            generated_at,
            confidence=0.62,
            weight=3,
        ),
        entry(
            "generated-sabre-generic-errors",
            "possible-sabre",
            ["Error getting pnr from Sabre", "Error getting ticketingDocument from Sabre", "GENERAL SABRE ERROR", "SabreSonic"],
            generic_repos,
            [
                "Treat generic Sabre messages as routing clues, not root cause.",
                "Find the downstream response payload or trace_id before escalating.",
            ],
            generated_at,
            confidence=0.52,
            weight=2,
        ),
        entry(
            "generated-retryable-network-errors",
            "network-or-provider-intermittency",
            ["ECONNABORTED", "ECONNRESET", "ECONNREFUSED", "ETIMEDOUT", "EAI_AGAIN", "ENOTFOUND", "socket hang up"],
            retry_repos,
            [
                "Confirm whether retryable errors are isolated to one service or shared across multiple host/SWS integrations.",
                "Inspect retry maxAttempts before declaring provider outage.",
            ],
            generated_at,
            confidence=0.64,
            weight=3,
        ),
        entry(
            "generated-ticketing-document-errors",
            "functional-sabre-error",
            ["TicketingDocument", "TicketDoc", "Error getting tickets details", "Error getting tickets details by pnr"],
            ticket_repos,
            [
                "Separate ticket lookup errors from session-token errors; both can surface in ticket document flows.",
                "Check whether the failure happened before or after fetching the ticket list.",
            ],
            generated_at,
            confidence=0.57,
            weight=2,
        ),
        entry(
            "generated-pnr-reservation-errors",
            "possible-sabre",
            ["PNR not found", "Error getting PNR", "retrieve-pnr", "sabreH2", "sabreH8"],
            pnr_repos,
            [
                "Separate local traceability missing PNR from Sabre returning no reservation.",
                "Check partition/storefront and domain values when H2/H8 appears in the flow.",
            ],
            generated_at,
            confidence=0.5,
            weight=1,
        ),
    ]
    return [item for item in entries if item["likely_services"]]


def main() -> int:
    parser = argparse.ArgumentParser(description="Build compact Sabre candidate catalog from repo-index.json.")
    parser.add_argument("--workspace", default=str(Path.cwd()), help="Sky workspace path.")
    parser.add_argument("--repo-index", default=None)
    parser.add_argument(
        "--catalog",
        "--output",
        dest="catalog",
        default=None,
        help="Catalog path. Defaults to <workspace>/.sky-ai/work/sky-triage-sabre/error-catalog.json.",
    )
    parser.add_argument("--max-services", type=int, default=16)
    args = parser.parse_args()

    workspace = Path(args.workspace).expanduser().resolve()
    if not workspace.is_dir():
        parser.error(f"workspace is not a directory: {workspace}")
    work_dir = default_work_dir(workspace)
    repo_index_path = (
        Path(args.repo_index).expanduser().resolve()
        if args.repo_index
        else work_dir / "repo-index.json"
    )
    output_path = (
        Path(args.catalog).expanduser().resolve()
        if args.catalog
        else work_dir / "error-catalog.json"
    )

    repo_index = load_json(repo_index_path, {})
    if not repo_index:
        print(f"repo-index not found or invalid: {repo_index_path}", file=sys.stderr)
        return 1

    output_path.parent.mkdir(parents=True, exist_ok=True)
    packaged = load_json(PACKAGE_ROOT / "references" / "error-catalog.json", [])
    existing = load_json(output_path, [])
    manual = manual_entries(packaged, existing)
    generated = build_entries(repo_index, args.max_services)
    output = {"entries": manual + generated}
    output_path.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "manual": len(manual),
                "generated": len(generated),
                "catalog": display_path(output_path, workspace),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
