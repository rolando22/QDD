#!/usr/bin/env python3
"""Fast Sabre/SWS/host triage agent for Sky incidents.

The agent consumes a seed/confirmed error catalog plus the generated repository
index from `sabre_discovery.py`. It does not need external dependencies.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import OrderedDict
from pathlib import Path
from typing import Any


BUILTIN_HEURISTICS = [
    {
        "id": "heuristic-network-retryable",
        "status": "builtin",
        "category": "network-or-provider-intermittency",
        "signatures": ["ECONNABORTED", "ECONNRESET", "ECONNREFUSED", "ETIMEDOUT", "EAI_AGAIN", "ENOTFOUND", "socket hang up"],
        "regex_signatures": [r"\b50[234]\b", r"status code 50[234]"],
        "confidence": 0.62,
        "likely_services": [],
        "quick_checks": [
            "Check if the same retryable error appears across more than one Sabre/SWS service in the same window.",
            "If only one service is affected, inspect local retry/max-attempt handling before escalating as provider outage.",
        ],
    },
    {
        "id": "heuristic-sabre-text",
        "status": "builtin",
        "category": "possible-sabre",
        "signatures": ["Sabre", "SABRE", "SWS", "SabreSonic", "LLSRQ"],
        "confidence": 0.45,
        "likely_services": [],
        "quick_checks": [
            "Run service-specific logs first, then trace by trace_id if available.",
            "Do not assume provider outage until scope is cross-service or a known provider/session signature matches.",
        ],
    },
]
PACKAGE_ROOT = Path(__file__).resolve().parents[1]


def default_work_dir(workspace: Path) -> Path:
    return workspace / ".sky-ai" / "work" / "sky-triage-sabre"


def load_json(path: Path, fallback: Any) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return fallback


def unique(items: list[str]) -> list[str]:
    out: OrderedDict[str, None] = OrderedDict()
    for item in items:
        if item:
            out[str(item)] = None
    return list(out.keys())


def clean_token(value: str) -> str:
    return value.replace("\\/", "/").replace("\\.", ".").strip()


def regex_values(patterns: list[str], text: str) -> list[str]:
    values: list[str] = []
    for pattern in patterns:
        values.extend(clean_token(match) for match in re.findall(pattern, text, re.IGNORECASE | re.DOTALL))
    return unique(values)


def catalog_entries(value: Any) -> list[dict[str, Any]]:
    if isinstance(value, dict):
        value = value.get("entries", [])
    return [item for item in value or [] if isinstance(item, dict)]


def load_catalog(package_root: Path, catalog_path: Path) -> list[dict[str, Any]]:
    sources = [
        load_json(package_root / "references" / "seed-error-catalog.json", []),
        load_json(package_root / "references" / "error-catalog.json", []),
        load_json(catalog_path, []),
        BUILTIN_HEURISTICS,
    ]
    entries: list[dict[str, Any]] = []
    positions: dict[str, int] = {}
    for source in sources:
        for item in catalog_entries(source):
            entry_id = str(item.get("id", ""))
            if entry_id and entry_id in positions:
                entries[positions[entry_id]] = item
            else:
                if entry_id:
                    positions[entry_id] = len(entries)
                entries.append(item)
    return entries


def load_repo_index(repo_index_path: Path) -> dict[str, Any]:
    return load_json(repo_index_path, {"local_repos": [], "remote_repos": []})


def redact_binary_security_token_values(text: str) -> str:
    redacted = re.sub(
        r"(<(?:[A-Za-z0-9_-]+:)?BinarySecurityToken\b[^>]*>).*?(</(?:[A-Za-z0-9_-]+:)?BinarySecurityToken>)",
        r"\1PRESENTE/REDACTED\2",
        text,
        flags=re.IGNORECASE | re.DOTALL,
    )
    redacted = re.sub(
        r"((?:Invalid or Expired\s+)?binary security token\s*[:=]\s*)[^\s<\"'}]+",
        r"\1PRESENTE/REDACTED",
        redacted,
        flags=re.IGNORECASE,
    )
    redacted = re.sub(
        r'("BinarySecurityToken"\s*:\s*")[^"]*(")',
        r"\1PRESENTE/REDACTED\2",
        redacted,
        flags=re.IGNORECASE,
    )
    return redacted


def read_input(args: argparse.Namespace) -> str:
    parts: list[str] = []
    if args.log_text:
        parts.append(args.log_text)
    if args.file:
        try:
            parts.append(Path(args.file).read_text(encoding="utf-8", errors="ignore"))
        except OSError as exc:
            parts.append(f"INPUT_FILE_ERROR {exc}")
    if args.service:
        parts.append(args.service)
    if args.trace_id:
        parts.append(args.trace_id)
    return "\n".join(parts).strip()


def match_entry(entry: dict[str, Any], text: str) -> dict[str, Any] | None:
    text_lower = text.lower()
    matched: list[str] = []
    for signature in entry.get("signatures", []):
        if str(signature).lower() in text_lower:
            matched.append(str(signature))
    for regex_text in entry.get("regex_signatures", []):
        if re.search(regex_text, text, re.IGNORECASE):
            matched.append(f"/{regex_text}/")
    if not matched:
        return None
    weight = float(entry.get("weight", 1.0))
    confidence = float(entry.get("confidence", 0.5))
    return {
        "id": entry.get("id"),
        "status": entry.get("status", "unknown"),
        "category": entry.get("category", "unknown"),
        "matched_signatures": matched,
        "confidence": min(0.98, confidence + (0.03 * max(0, len(matched) - 1))),
        "weight": weight,
        "likely_services": entry.get("likely_services", []),
        "known_flow": entry.get("known_flow", []),
        "quick_checks": entry.get("quick_checks", []),
        "notes": entry.get("notes", []),
        "source": entry.get("source", []),
    }


def repo_candidates(repo_index: dict[str, Any], text: str, service: str | None) -> list[str]:
    text_lower = text.lower()
    candidates: list[str] = []
    if service:
        candidates.append(service)
    for repo in repo_index.get("local_repos", []):
        name = repo.get("name", "")
        if name and name.lower() in text_lower:
            candidates.append(name)
    for repo in repo_index.get("remote_repos", []):
        path = repo.get("path_with_namespace") or ""
        name = path.rsplit("/", 1)[-1] if path else ""
        if name and name.lower() in text_lower:
            candidates.append(name)
    return unique(candidates)[:12]


def choose_primary(matches: list[dict[str, Any]]) -> dict[str, Any] | None:
    if not matches:
        return None
    return sorted(matches, key=lambda item: (item["confidence"] * item["weight"], item["confidence"]), reverse=True)[0]


def confidence_label(value: float) -> str:
    if value >= 0.78:
        return "high"
    if value >= 0.55:
        return "medium"
    return "low"


def recommended_capabilities(args: argparse.Namespace) -> list[dict[str, str]]:
    recommendations: list[dict[str, str]] = []
    if args.trace_id:
        recommendations.append(
            {
                "name": "sky-query-dynatrace",
                "input": f"trace_id={args.trace_id}; service={args.service or '<unknown>'}",
                "reason": "obtain the canonical broad and trace-specific DQL cuts",
            }
        )
    if args.service:
        recommendations.append(
            {
                "name": "sky-inspect-k8s-workload",
                "input": f"service={args.service}; correlator={args.trace_id or '<required>'}",
                "reason": "obtain QA/Stage/TSTS Kubernetes evidence when applicable",
            }
        )
    return recommendations


def infer_environment(text: str) -> str:
    text_lower = text.lower()
    if "stage" in text_lower or "-stage." in text_lower or "/stage" in text_lower:
        return "STAGE"
    if "qa" in text_lower or "-qa." in text_lower or "/qa" in text_lower:
        return "QA"
    if "cert" in text_lower or "api-crt.cert" in text_lower or "dc-cert" in text_lower:
        return "CERT"
    return "UNKNOWN"


def provider_report(text: str, service: str | None) -> dict[str, Any]:
    token_present = bool(re.search(r"BinarySecurityToken|binary security token", text, re.IGNORECASE))
    sanitized_text = redact_binary_security_token_values(text)
    timestamps = regex_values([r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z?"], sanitized_text)
    deployments = regex_values([r"\[([a-z0-9][a-z0-9-]+)\]\s+-"], sanitized_text)
    endpoints = regex_values([r"https?://[^\s\"']*(?:sabre|cert|dc)[^\s\"']*"], sanitized_text)

    return {
        "environment": infer_environment(text),
        "service": service or (deployments[0] if deployments else ""),
        "deployments": deployments[:8],
        "timestamps": {"first": timestamps[0] if timestamps else "", "last": timestamps[-1] if timestamps else ""},
        "registry_ids": regex_values(
            [
                r'"registryId"\s*:\s*"([^"]+)"',
                r'"registryid"\s*:\s*"([^"]+)"',
                r"registryId:\s*([a-z0-9]+)",
                r"RegistryId:\s*([a-z0-9]+)",
                r"Booking Management ::\s*([a-z0-9]+)\s*::",
            ],
            sanitized_text,
        )[:8],
        "pnrs": regex_values([r'"pnr"\s*:\s*"([^"]+)"', r"PNR[:=\s]+([A-Z0-9]{5,8})"], sanitized_text)[:8],
        "session_context_ids": regex_values([r'"x-session-context-id"\s*:\s*"([^"]+)"'], sanitized_text)[:8],
        "client_ids": regex_values([r'"x-client-id"\s*:\s*"([^"]+)"'], sanitized_text)[:8],
        "dc_session_ids": regex_values([r"DCSESSIONID=([^;\"}]+)"], sanitized_text)[:8],
        "conversation_ids": regex_values([r"<eb:ConversationId>([^<]+)</eb:ConversationId>"], sanitized_text)[:8],
        "binary_security_token": "PRESENTE/REDACTED" if token_present else "",
        "application_ids": regex_values([r'"application-id"\s*:\s*"([^"]+)"'], sanitized_text)[:8],
        "endpoints": endpoints[:8],
        "error_codes": regex_values([r'"errorCode"\s*:\s*"([^"]+)"', r"\b(ERR\.SSW\.[A-Z0-9_.-]+)\b"], sanitized_text)[:8],
        "fault_codes": regex_values([r"<faultcode>([^<]+)</faultcode>"], sanitized_text)[:8],
        "messages": regex_values([r'"message"\s*:\s*"([^"]+)"', r"<faultstring>([^<]+)</faultstring>"], sanitized_text)[:8],
        "remote_addresses": regex_values([r"remote_addr=([^\]\s]+)"], sanitized_text)[:8],
        "http_statuses": regex_values([r"status code (\d{3})", r"HTTP: [A-Z]+: [^ ]+ - (\d{3})"], sanitized_text)[:8],
    }


def analyze(args: argparse.Namespace, package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    text = read_input(args)
    workspace = Path(args.workspace).expanduser().resolve()
    work_dir = default_work_dir(workspace)
    catalog_path = Path(args.catalog).expanduser().resolve() if args.catalog else work_dir / "error-catalog.json"
    repo_index_path = Path(args.repo_index).expanduser().resolve() if args.repo_index else work_dir / "repo-index.json"
    catalog = load_catalog(package_root, catalog_path)
    repo_index = load_repo_index(repo_index_path)
    matches = [match for entry in catalog if (match := match_entry(entry, text))]
    primary = choose_primary(matches)

    likely_services = repo_candidates(repo_index, text, args.service)
    for match in matches:
        likely_services.extend(match.get("likely_services", []))
        likely_services.extend(match.get("known_flow", []))
    likely_services = unique(likely_services)[:15]

    if primary:
        category = primary["category"]
        confidence = primary["confidence"]
        primary_status = primary.get("status")
        status = "matched-candidate-signature" if primary_status == "candidate" else "matched-known-signature"
    else:
        category = "unknown"
        confidence = 0.2
        status = "no-known-signature"

    quick_checks: list[str] = []
    for match in sorted(matches, key=lambda item: item["confidence"], reverse=True):
        quick_checks.extend(match.get("quick_checks", []))
    if not quick_checks:
        quick_checks = [
            "Run discovery if this service is not in the repo index.",
            "Search exact error text in logs and code before classifying as provider/Sabre.",
            "If multiple Sabre/SWS services fail in the same window, treat as possible shared provider/session issue.",
        ]

    return {
        "status": status,
        "category": category,
        "confidence": confidence,
        "confidence_label": confidence_label(confidence),
        "primary_match": primary,
        "matches": matches,
        "likely_services": likely_services,
        "quick_checks": unique(quick_checks)[:8],
        "recommended_capabilities": recommended_capabilities(args),
        "provider_report": provider_report(text, args.service),
        "catalog_entries_loaded": len(catalog),
        "repo_index_generated_at": repo_index.get("generated_at"),
    }


def render_provider_report(report: dict[str, Any]) -> list[str]:
    lines: list[str] = []
    lines.append("Provider/CERT report:")
    lines.append("```text")
    lines.append(f"Ambiente: {report.get('environment') or 'UNKNOWN'}")
    if report.get("service"):
        lines.append(f"Servicio principal: {report['service']}")
    if report.get("deployments"):
        lines.append(f"Servicios vistos en logs: {', '.join(report['deployments'])}")
    timestamps = report.get("timestamps", {})
    if timestamps.get("first") or timestamps.get("last"):
        lines.append(f"Ventana UTC: {timestamps.get('first') or 'N/A'} -> {timestamps.get('last') or 'N/A'}")

    field_labels = [
        ("registry_ids", "RegistryId"),
        ("pnrs", "PNR"),
        ("session_context_ids", "x-session-context-id"),
        ("client_ids", "x-client-id"),
        ("dc_session_ids", "DCSESSIONID"),
        ("conversation_ids", "ConversationId"),
        ("application_ids", "application-id"),
        ("endpoints", "Endpoint"),
        ("error_codes", "ErrorCode"),
        ("fault_codes", "FaultCode"),
        ("remote_addresses", "Remote addr"),
        ("http_statuses", "HTTP status"),
    ]
    for key, label in field_labels:
        values = report.get(key) or []
        if values:
            lines.append(f"{label}: {', '.join(values)}")
    if report.get("binary_security_token"):
        lines.append(f"BinarySecurityToken: {report['binary_security_token']}")

    messages = report.get("messages") or []
    if messages:
        lines.append("Mensajes:")
        for message in messages[:5]:
            lines.append(f"- {message}")

    lines.append("")
    lines.append(
        "Preservar datos funcionales confirmados de QA/STAGE; el reporte compacto evita duplicar "
        "credenciales salvo pedido local explícito y protege datos reales/PROD."
    )
    lines.append("```")
    return lines


def render_markdown(result: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append(f"Resultado: `{result['category']}` ({result['confidence_label']} confidence, {result['status']}).")
    primary = result.get("primary_match")
    if primary:
        lines.append(f"Firma principal: `{primary['id']}` ({primary.get('status')}).")
    lines.append("")
    lines.append("Matched signatures:")
    if result["matches"]:
        for match in result["matches"][:8]:
            sigs = ", ".join(f"`{sig}`" for sig in match["matched_signatures"])
            lines.append(f"- `{match['id']}` -> {match['category']}: {sigs}")
    else:
        lines.append("- No known signature matched.")
    lines.append("")
    lines.append("Likely services/repos:")
    if result["likely_services"]:
        for service in result["likely_services"]:
            lines.append(f"- `{service}`")
    else:
        lines.append("- Unknown. Run discovery or inspect trace/deployment first.")
    lines.append("")
    lines.append("Quick checks:")
    for check in result["quick_checks"]:
        lines.append(f"- {check}")
    lines.append("")
    lines.append("Recommended capability handoffs:")
    for item in result["recommended_capabilities"]:
        lines.append(f"- `{item['name']}` — {item['input']} — {item['reason']}")
    lines.append("")
    lines.extend(render_provider_report(result["provider_report"]))
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Classify Sabre/SWS/host errors using the Sky Sabre catalog.")
    parser.add_argument("--log-text", default="", help="Raw log/error text.")
    parser.add_argument("--file", default="", help="File containing log/error text.")
    parser.add_argument("--service", default="", help="Known service/deployment/repo name.")
    parser.add_argument("--trace-id", default="", help="Trace ID if available.")
    parser.add_argument("--workspace", default=str(Path.cwd()), help="Sky workspace path.")
    parser.add_argument("--repo-index", default="", help="Explicit repo-index.json path.")
    parser.add_argument("--catalog", default="", help="Explicit generated error-catalog.json path.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON.")
    args = parser.parse_args()

    workspace = Path(args.workspace).expanduser().resolve()
    if not workspace.is_dir():
        parser.error(f"workspace is not a directory: {workspace}")
    for label, value in (("repo index", args.repo_index), ("catalog", args.catalog)):
        if value and not Path(value).expanduser().is_file():
            parser.error(f"explicit {label} is not a file: {value}")

    try:
        result = analyze(args)
    except ValueError as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(render_markdown(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
