"""Output formatting helpers for release-unit-audit."""

from __future__ import annotations

from pathlib import Path


PROJECT_RELEASES_URL = (
    "https://skyagile.atlassian.net/projects/VC?"
    "selectedItem=com.atlassian.jira.jira-projects-plugin%3Arelease-page"
)


def bool_from_trailers(commits: list[dict[str, object]], key: str) -> bool:
    def trailer_is_true(commit: dict[str, object]) -> bool:
        trailers = commit["trailers"]
        assert isinstance(trailers, dict)
        return trailers.get(key, "").strip().lower() == "true"

    return any(map(trailer_is_true, commits))


def output_markdown(all_commits: list[dict[str, object]], selected: list[dict[str, object]]) -> str:
    missing = [c for c in all_commits if not c["trailers"]]
    lines = ["# Jira Release Audit", "", "## Selected commits"]
    if selected:
        lines.extend(format_selected_commit(commit) for commit in selected)
    else:
        lines.append("- none")
    lines.extend(["", "## Commits without trailers"])
    if missing:
        lines.extend(f"- {commit['short']} {commit['subject']}" for commit in missing)
    else:
        lines.append("- none")
    return "\n".join(lines)


def format_selected_commit(commit: dict[str, object]) -> str:
    trailers = commit["trailers"]
    assert isinstance(trailers, dict)
    release = trailers.get("Jira-Release") or trailers.get("Release-Unit", "missing")
    release_id = trailers.get("Jira-Release-Id")
    suffix = f"Jira-Release: {release}"
    if release_id:
        suffix += f", Jira-Release-Id: {release_id}"
    return (
        f"- {commit['short']} {commit['subject']} "
        f"({suffix})"
    )


def output_manifest(
    repo: Path,
    rev_range: str,
    jira_release: str | None,
    jira_release_id: str | None,
    jira_release_url: str | None,
    selected: list[dict[str, object]],
    version: str | None,
    base_tag: str | None,
    base_tag_source: str | None,
    base_tag_status: str | None,
) -> str:
    lines = manifest_header(
        repo,
        rev_range,
        jira_release,
        jira_release_id,
        jira_release_url,
        version,
        base_tag,
        base_tag_source,
        base_tag_status,
    )
    lines.extend(manifest_commits(selected))
    lines.extend(manifest_checks(selected))
    return "\n".join(lines)


def manifest_header(
    repo: Path,
    rev_range: str,
    jira_release: str | None,
    jira_release_id: str | None,
    jira_release_url: str | None,
    version: str | None,
    base_tag: str | None,
    base_tag_source: str | None,
    base_tag_status: str | None,
) -> list[str]:
    inferred_base = base_tag or rev_range.split("..", 1)[0]
    inferred_version = version or "vX.Y.Z"
    release_name = jira_release or "UNKNOWN"
    release_id = jira_release_id or "UNKNOWN"
    release_url = jira_release_url or "UNKNOWN"
    return [
        f"tagVersion: {inferred_version}",
        f"baseTag: {inferred_base}",
        f"baseTagSource: {base_tag_source or 'prod'}",
        f"baseTagStatus: {base_tag_status or 'already-in-prod'}",
        "targetEnv: stage",
        "jiraRelease:",
        f"  id: \"{release_id}\"",
        f"  name: \"{release_name}\"",
        f"  url: \"{release_url}\"",
        f"  releasesPageUrl: \"{PROJECT_RELEASES_URL}\"",
        "repos:",
        f"  - name: {repo.name}",
        f"    path: {repo}",
        f"    sourceRange: {rev_range}",
        "    includeCommits:",
    ]


def manifest_commits(selected: list[dict[str, object]]) -> list[str]:
    if not selected:
        return ["      - NONE"]
    return [f"      - {commit['short']}" for commit in selected]


def manifest_checks(selected: list[dict[str, object]]) -> list[str]:
    return [
        "checks:",
        f"  config: {str(bool_from_trailers(selected, 'Config-Change')).lower()}",
        f"  rabbitmq: {str(bool_from_trailers(selected, 'RabbitMQ-Change')).lower()}",
        f"  db: {str(bool_from_trailers(selected, 'DB-Change')).lower()}",
    ]
