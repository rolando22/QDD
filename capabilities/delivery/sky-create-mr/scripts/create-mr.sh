#!/usr/bin/env bash
set -euo pipefail

target=""
title=""
description_file=""
ticket=""
squash="false"
delete_source_branch="true"
push_policy="ensure"
prepared_sha=""
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

usage() {
  echo "Usage: create-mr.sh --title <text> --description-file <path> --target <branch>" \
    "[--ticket VC-123] [--squash] [--keep-source-branch]" \
    "[--push-policy ensure|verify-only] [--prepared-sha <sha>]" >&2
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target) target="${2:-}"; shift 2 ;;
    --title) title="${2:-}"; shift 2 ;;
    --description-file) description_file="${2:-}"; shift 2 ;;
    --ticket) ticket="${2:-}"; shift 2 ;;
    --squash) squash="true"; shift ;;
    --keep-source-branch) delete_source_branch="false"; shift ;;
    --push-policy) push_policy="${2:-}"; shift 2 ;;
    --prepared-sha) prepared_sha="${2:-}"; shift 2 ;;
    *) usage; exit 2 ;;
  esac
done

if [[ "$push_policy" != "ensure" && "$push_policy" != "verify-only" ]]; then
  usage
  exit 2
fi

if [[ -z "$title" || -z "$description_file" || ! -f "$description_file" || -z "$target" ]]; then
  usage
  exit 2
fi
command -v glab >/dev/null 2>&1 || {
  echo "ERROR: glab is required" >&2
  exit 3
}
command -v jq >/dev/null 2>&1 || {
  echo "ERROR: jq is required" >&2
  exit 3
}

render_args=(--summary-file "$description_file")
if [[ -n "$ticket" ]]; then
  render_args+=(--ticket "$ticket")
fi
if description="$("${script_dir}/render-description.sh" "${render_args[@]}")"; then
  :
else
  render_status=$?
  exit "$render_status"
fi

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

local_sha="$(git rev-parse HEAD)"
if [[ -n "$prepared_sha" ]]; then
  if [[ "$prepared_sha" != "$local_sha" ]]; then
    echo "ERROR: prepared SHA does not match current HEAD" >&2
    exit 3
  fi
elif [[ -n "$(git status --porcelain)" ]]; then
  echo "ERROR: worktree is not clean; commit or resolve local changes before MR creation" >&2
  exit 3
fi
remote_name="$(git config --get "branch.${source_branch}.remote" || true)"
if [[ -z "$remote_name" ]]; then
  configured_remotes=()
  while IFS= read -r configured_remote; do
    [[ -n "$configured_remote" ]] && configured_remotes+=("$configured_remote")
  done < <(git remote)
  if [[ "${#configured_remotes[@]}" -ne 1 ]]; then
    echo "ERROR: unable to resolve one exact remote for the source branch" >&2
    exit 3
  fi
  remote_name="${configured_remotes[0]}"
fi
if [[ "$remote_name" == "." ]]; then
  echo "ERROR: source branch remote is not publishable" >&2
  exit 3
fi
remote_ref="refs/heads/${source_branch}"
remote_url="$(git remote get-url "$remote_name")"
if [[ -z "$remote_url" ]]; then
  echo "ERROR: unable to resolve the source project remote URL" >&2
  exit 3
fi
read_back_mr() {
  local iid="$1"
  local state_label="$2"
  local mr_json
  if ! mr_json="$(glab mr view "$iid" --repo "$remote_url" --output json)"; then
    echo "ERROR: unable to read the merge request back" >&2
    return 3
  fi
  "${script_dir}/verify-readback.sh" \
    --source "$source_branch" \
    --target "$target" \
    --sha "$local_sha" \
    --title "$title" \
    --description "$description" \
    --squash "$squash" \
    --delete-source-branch "$delete_source_branch" \
    --state-label "$state_label" \
    <<<"$mr_json"
}

find_open_iid() {
  jq -r '[.[] | select(.state == "opened")][0].iid // empty' <<<"$1"
}

count_open_mrs() {
  jq '[.[] | select(.state == "opened")] | length' <<<"$1"
}

has_closed_or_merged_mr() {
  jq -e 'any(.[]; .state == "closed" or .state == "merged")' >/dev/null <<<"$1"
}

lookup_exact_mrs() {
  local result
  if ! result="$(
    glab mr list \
      --repo "$remote_url" \
      --source-branch "$source_branch" \
      --target-branch "$target" \
      --all \
      --per-page 100 \
      --output json
  )"; then
    echo "ERROR: unable to query the exact source/target merge requests" >&2
    return 3
  fi
  if ! jq -e \
    --arg source "$source_branch" \
    --arg target "$target" \
    'type == "array" and all(.[];
      type == "object"
      and (.iid | type == "number")
      and .source_branch == $source
      and .target_branch == $target
      and (.state == "opened" or .state == "closed" or .state == "merged")
    )' \
    >/dev/null <<<"$result"; then
    if jq -e 'type == "array"' >/dev/null 2>&1 <<<"$result"; then
      echo "ERROR: GitLab MR lookup returned an entry outside the exact source/target pair" >&2
    else
      echo "ERROR: GitLab MR lookup returned invalid JSON" >&2
    fi
    return 3
  fi
  printf '%s' "$result"
}

validate_unambiguous_history() {
  local result="$1"
  local open_count
  open_count="$(count_open_mrs "$result")"
  if [[ "$open_count" -gt 1 ]]; then
    echo "ERROR: exact source/target pair has multiple open merge requests" >&2
    return 3
  fi
  if [[ "$open_count" -eq 0 ]] && has_closed_or_merged_mr "$result"; then
    echo "ERROR: exact source/target pair already has only closed or merged merge requests" >&2
    return 3
  fi
}

if [[ -z "$local_sha" ]]; then
  echo "ERROR: unable to resolve source HEAD" >&2
  exit 3
fi

if ! existing_mrs="$(lookup_exact_mrs)"; then
  exit 3
fi
if ! validate_unambiguous_history "$existing_mrs"; then
  exit 3
fi

if [[ "$push_policy" == "ensure" ]]; then
  if ! git push --porcelain --set-upstream "$remote_name" "HEAD:${remote_ref}" >/dev/null; then
    echo "ERROR: unable to push the exact source HEAD to its same-named remote branch" >&2
    exit 3
  fi
else
  remote_sha="$(git ls-remote --heads "$remote_name" "$remote_ref" | awk 'NR == 1 {print $1}')"
  if [[ "$remote_sha" != "$local_sha" ]]; then
    echo "ERROR: remote source SHA does not match expected HEAD under verify-only policy" >&2
    exit 3
  fi
fi

existing_iid="$(find_open_iid "$existing_mrs")"
if [[ -n "$existing_iid" ]]; then
  read_back_mr "$existing_iid" "existing-open"
  exit $?
fi

args=(
  mr create
  --repo "$remote_url"
  --title "$title"
  --description "$description"
  --source-branch "$source_branch"
  --target-branch "$target"
  "--remove-source-branch=${delete_source_branch}"
  "--squash-before-merge=${squash}"
  --yes
)
create_succeeded="true"
if ! glab "${args[@]}" >/dev/null; then
  create_succeeded="false"
fi

if ! created_mrs="$(lookup_exact_mrs)"; then
  exit 3
fi
if ! validate_unambiguous_history "$created_mrs"; then
  exit 3
fi
created_iid="$(find_open_iid "$created_mrs")"
if [[ -z "$created_iid" ]]; then
  if [[ "$create_succeeded" == "false" ]]; then
    echo "ERROR: unable to create merge request and no concurrent exact MR was found" >&2
    exit 3
  fi
  echo "ERROR: created merge request was not found for exact source/target pair" >&2
  exit 3
fi
if [[ "$create_succeeded" == "true" ]]; then
  read_back_mr "$created_iid" "opened"
else
  read_back_mr "$created_iid" "existing-open"
fi
