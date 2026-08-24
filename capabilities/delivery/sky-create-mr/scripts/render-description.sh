#!/usr/bin/env bash
set -euo pipefail

summary_file=""
ticket=""

usage() {
  echo "Usage: render-description.sh --summary-file <path> [--ticket PROJECT-123]" >&2
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --summary-file) summary_file="${2:-}"; shift 2 ;;
    --ticket) ticket="${2:-}"; shift 2 ;;
    *) usage; exit 2 ;;
  esac
done

if [[ -z "$summary_file" || ! -f "$summary_file" ]]; then
  usage
  exit 2
fi

summary="$(<"$summary_file")"
if [[ -z "${summary//[[:space:]]/}" ]]; then
  echo "ERROR: MR description summary must not be empty" >&2
  exit 3
fi
if grep -Eq '^[[:space:]]*#{1,6}[[:space:]]' <<<"$summary"; then
  echo "ERROR: MR description summary must not contain headings" >&2
  exit 3
fi
if grep -Eq '^[[:space:]]*```' <<<"$summary"; then
  echo "ERROR: MR description summary must not contain code fences" >&2
  exit 3
fi

operational_line='^[[:space:]]*(Validation|Validación|Tests?|Build|Pipeline|Worktree|Refs?|SHA|Commands?)[[:space:]]*:'
operational_detail='(^|[[:space:]])(git (diff|ls-remote|push|tag|status|log)|npm (run|test|ci)|pnpm |yarn |refs/(heads|tags)|force-with-lease|--force|/(Users|home)/)'
if grep -Eiq "$operational_line" <<<"$summary" || grep -Eiq "$operational_detail" <<<"$summary"; then
  echo "ERROR: MR description contains operational or local-process content" >&2
  exit 3
fi

description="## 📌 Descripción
${summary}"

if [[ -n "$ticket" ]]; then
  ticket="$(printf '%s' "$ticket" | tr '[:lower:]' '[:upper:]')"
  if [[ ! "$ticket" =~ ^[A-Z]+-[0-9]+$ ]]; then
    echo "ERROR: ticket must match PROJECT-123" >&2
    exit 3
  fi
  jira_base="${SKY_JIRA_BROWSE_BASE_URL:-}"
  if [[ -z "$jira_base" ]]; then
    echo "ERROR: SKY_JIRA_BROWSE_BASE_URL is required when --ticket is used" >&2
    exit 3
  fi
  description="${description}

## 🔗 Enlace a la incidencia
[Jira - ${ticket}](${jira_base%/}/${ticket})"
fi

printf '%s\n' "$description"
