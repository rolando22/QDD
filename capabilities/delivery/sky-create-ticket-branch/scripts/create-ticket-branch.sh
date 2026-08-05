#!/usr/bin/env bash
set -euo pipefail

ticket="${1:-}"
kind="${2:-}"
base="${3:-}"
style="${4:-}"

if [[ -z "$ticket" || -z "$kind" || -z "$base" ]]; then
  echo "Usage: create-ticket-branch.sh <ticket> <feature|fix> <base-ref> [--flat]" >&2
  exit 2
fi
if [[ ! "$ticket" =~ ^[A-Za-z]+-[0-9]+$ ]]; then
  echo "ERROR: invalid ticket: $ticket" >&2
  exit 2
fi
if [[ "$kind" != "feature" && "$kind" != "fix" ]]; then
  echo "ERROR: kind must be feature or fix" >&2
  exit 2
fi
if [[ -n "$style" && "$style" != "--flat" ]]; then
  echo "ERROR: optional style must be --flat" >&2
  exit 2
fi
git rev-parse --is-inside-work-tree >/dev/null
if [[ -n "$(git status --porcelain)" ]]; then
  echo "ERROR: worktree is not clean; refusing to carry or discard existing changes" >&2
  exit 3
fi

normalized_ticket="$(printf '%s' "$ticket" | tr '[:upper:]' '[:lower:]')"
branch="${kind}/${normalized_ticket}"
if [[ "$style" == "--flat" ]]; then
  branch="${kind}-${normalized_ticket}"
fi
if git show-ref --verify --quiet "refs/heads/$branch"; then
  echo "ERROR: local branch already exists: $branch" >&2
  exit 3
fi

git rev-parse --verify "${base}^{commit}" >/dev/null
git switch --create "$branch" "$base"
printf 'branch=%s\nbase=%s\nsha=%s\n' \
  "$branch" "$base" "$(git rev-parse HEAD)"
