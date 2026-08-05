#!/usr/bin/env python3
"""Emit a clean, deterministic JSON view of GitLab vulnerabilities."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from typing import Any, Iterable
from urllib.parse import urlencode


REPORT_TYPES = {
    "all",
    "sast",
    "dependency_scanning",
    "container_scanning",
    "secret_detection",
}
SEVERITIES = {"all", "critical", "high", "medium", "low", "info", "unknown"}
STATES = {"detected", "confirmed", "resolved", "dismissed"}
SEVERITY_ORDER = {
    "critical": 0,
    "high": 1,
    "medium": 2,
    "low": 3,
    "info": 4,
    "unknown": 5,
}


class AuditError(RuntimeError):
    """A bounded CLI or response failure."""


def run_glab(arguments: list[str]) -> Any:
    result = subprocess.run(
        ["glab", *arguments],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or "glab command failed"
        raise AuditError(detail)
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError as error:
        raise AuditError(f"GitLab returned invalid JSON: {error.msg}") from error


def resolve_project_id(explicit_project: str | None) -> str:
    if explicit_project:
        return explicit_project
    payload = run_glab(["repo", "view", "--output", "json"])
    project_id = payload.get("id") if isinstance(payload, dict) else None
    if project_id in (None, ""):
        raise AuditError("could not resolve a GitLab project from the current repository")
    return str(project_id)


def fetch_pages(project_id: str, report_type: str) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    page = 1
    while True:
        query = {"per_page": 100, "page": page}
        if report_type != "all":
            query["report_type"] = report_type
        payload = run_glab(
            [
                "api",
                f"projects/{project_id}/vulnerabilities?{urlencode(query)}",
            ]
        )
        if not isinstance(payload, list):
            raise AuditError("GitLab vulnerabilities endpoint did not return a JSON array")
        findings.extend(item for item in payload if isinstance(item, dict))
        if len(payload) < 100:
            return findings
        page += 1


def normalized_location(finding: dict[str, Any]) -> dict[str, Any]:
    nested = finding.get("finding")
    location = nested.get("location") if isinstance(nested, dict) else None
    location = location if isinstance(location, dict) else {}
    dependency = location.get("dependency")
    dependency = dependency if isinstance(dependency, dict) else {}
    package = dependency.get("package")
    package = package if isinstance(package, dict) else {}
    return {
        "file": location.get("file"),
        "package": package.get("name"),
        "version": dependency.get("version"),
    }


def normalize_finding(finding: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": finding.get("id"),
        "severity": finding.get("severity"),
        "state": finding.get("state"),
        "report_type": finding.get("report_type"),
        "title": finding.get("title"),
        "location": normalized_location(finding),
        "url": finding.get("web_url") or finding.get("url"),
    }


def filter_findings(
    findings: Iterable[dict[str, Any]],
    severity: str,
    states: set[str],
) -> list[dict[str, Any]]:
    selected = [
        normalize_finding(finding)
        for finding in findings
        if finding.get("state") in states
        and (severity == "all" or finding.get("severity") == severity)
    ]
    return sorted(
        selected,
        key=lambda item: (
            SEVERITY_ORDER.get(str(item["severity"]), 99),
            str(item["report_type"] or ""),
            str(item["id"] or ""),
        ),
    )


def summarize(findings: Iterable[dict[str, Any]]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for finding in findings:
        key = str(finding.get("severity") or "unknown")
        counts[key] = counts.get(key, 0) + 1
    return dict(sorted(counts.items(), key=lambda item: SEVERITY_ORDER.get(item[0], 99)))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Read GitLab vulnerabilities and write JSON only to stdout."
    )
    parser.add_argument("--project", help="Numeric project ID or URL-encoded GitLab project path")
    parser.add_argument("--report-type", choices=sorted(REPORT_TYPES), default="sast")
    parser.add_argument("--severity", choices=sorted(SEVERITIES), default="critical")
    parser.add_argument(
        "--state",
        action="append",
        choices=sorted(STATES),
        dest="states",
        help="Repeat to select states; defaults to detected and confirmed",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    states = set(args.states or ["detected", "confirmed"])
    try:
        project_id = resolve_project_id(args.project)
        findings = filter_findings(
            fetch_pages(project_id, args.report_type),
            args.severity,
            states,
        )
        result = {
            "project_id": project_id,
            "filters": {
                "report_type": args.report_type,
                "severity": args.severity,
                "states": sorted(states),
            },
            "count": len(findings),
            "by_severity": summarize(findings),
            "findings": findings,
            "report_timestamp": datetime.now(timezone.utc).isoformat(),
            "scanner_coverage": "unknown",
            "access_limitations": [],
        }
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    except AuditError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
