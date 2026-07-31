#!/usr/bin/env bash
set -euo pipefail

target=""
title=""
description_file=""
ticket=""
squash="false"

usage() {
  echo "Usage: create-mr.sh --title <text> --description-file <path> --target <branch> [--ticket VC-123] [--squash]" >&2
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target) target="${2:-}"; shift 2 ;;
    --title) title="${2:-}"; shift 2 ;;
    --description-file) description_file="${2:-}"; shift 2 ;;
    --ticket) ticket="${2:-}"; shift 2 ;;
    --squash) squash="true"; shift ;;
    *) usage; exit 2 ;;
  esac
done

if [[ -z "$title" || -z "$description_file" || ! -f "$description_file" || -z "$target" ]]; then
  usage
  exit 2
fi
command -v glab >/dev/null 2>&1 || {
  echo "ERROR: glab is required" >&2
  exit 3
}

source_branch="$(git branch --show-current)"
if [[ -z "$source_branch" || "$source_branch" == "$target" ]]; then
  echo "ERROR: invalid source/target branch" >&2
  exit 3
fi
case "$source_branch" in
  main|master)
    echo "ERROR: protected source branch" >&2
    exit 3
    ;;
esac

if [[ -n "$(git status --porcelain)" ]]; then
  echo "ERROR: worktree is not clean; commit or resolve local changes before MR creation" >&2
  exit 3
fi

upstream="$(git rev-parse --abbrev-ref --symbolic-full-name '@{upstream}' 2>/dev/null || true)"
if [[ -z "$upstream" ]]; then
  echo "ERROR: source branch has no upstream; run sky-push-branch first" >&2
  exit 3
fi
local_sha="$(git rev-parse HEAD)"
tracking_sha="$(git rev-parse "$upstream")"
remote_name="$(git config --get "branch.${source_branch}.remote" || true)"
remote_ref="$(git config --get "branch.${source_branch}.merge" || true)"
if [[ -z "$remote_name" || "$remote_name" == "." || -z "$remote_ref" ]]; then
  echo "ERROR: source branch upstream is not a publishable remote branch" >&2
  exit 3
fi
if [[ "$remote_ref" != "refs/heads/${source_branch}" ]]; then
  echo "ERROR: source branch must track the same-named remote branch" >&2
  exit 3
fi
remote_sha="$(git ls-remote --heads "$remote_name" "$remote_ref" | awk 'NR == 1 {print $1}')"
if [[ -z "$remote_sha" ]]; then
  echo "ERROR: source branch does not exist on its configured remote" >&2
  exit 3
fi
if [[ "$local_sha" != "$tracking_sha" || "$local_sha" != "$remote_sha" ]]; then
  echo "ERROR: source branch is not synchronized with its current remote SHA" >&2
  exit 3
fi

if ! existing_mrs="$(
  glab mr list \
    --source-branch "$source_branch" \
    --target-branch "$target" \
    --state opened \
    --output json
)"; then
  echo "ERROR: unable to verify whether an open MR already exists" >&2
  exit 3
fi
normalized_existing="$(printf '%s' "$existing_mrs" | tr -d '[:space:]')"
if [[ -n "$normalized_existing" && "$normalized_existing" != "[]" && "$normalized_existing" == \[*\] ]]; then
  printf '%s\n' "$existing_mrs"
  exit 0
fi
if [[ "$normalized_existing" != "[]" ]]; then
  echo "ERROR: GitLab MR lookup returned an unexpected response" >&2
  exit 3
fi

description_summary="$(<"$description_file")"
if [[ -z "${description_summary//[[:space:]]/}" ]]; then
  echo "ERROR: MR description summary must not be empty" >&2
  exit 3
fi
forbidden='(^|[[:space:]])(Validation|Validación|Pipeline|Worktree|peeled|git diff|git ls-remote|npm run|npm test|/(Users|home)/|refs/(heads|tags)|force-with-lease|--force)([[:space:]]|:|$)'
if printf '%s\n' "$description_summary" | grep -Eiq "$forbidden"; then
  echo "ERROR: MR description contains operational or local-process content" >&2
  exit 3
fi

description="## 📌 Descripción
${description_summary}"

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

args=(
  mr create
  --title "$title"
  --description "$description"
  --source-branch "$source_branch"
  --target-branch "$target"
  --remove-source-branch
  --yes
)
if [[ "$squash" == "true" ]]; then
  args+=(--squash-before-merge)
fi
glab "${args[@]}"
