#!/usr/bin/env bash
set -euo pipefail

source_branch=""
target=""
source_sha=""
title=""
description=""
squash=""
delete_source_branch=""
state_label=""

usage() {
  echo "Usage: verify-readback.sh --source <branch> --target <branch> --sha <sha>" \
    "--title <text> --description <text> --squash true|false" \
    "--delete-source-branch true|false --state-label opened|existing-open" >&2
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --source) source_branch="${2:-}"; shift 2 ;;
    --target) target="${2:-}"; shift 2 ;;
    --sha) source_sha="${2:-}"; shift 2 ;;
    --title) title="${2:-}"; shift 2 ;;
    --description) description="${2:-}"; shift 2 ;;
    --squash) squash="${2:-}"; shift 2 ;;
    --delete-source-branch) delete_source_branch="${2:-}"; shift 2 ;;
    --state-label) state_label="${2:-}"; shift 2 ;;
    *) usage; exit 2 ;;
  esac
done

if [[ -z "$source_branch" || -z "$target" || -z "$source_sha" ||
  -z "$title" || -z "$description" || -z "$state_label" ]]; then
  usage
  exit 2
fi
if [[ "$squash" != "true" && "$squash" != "false" ]]; then
  usage
  exit 2
fi
if [[ "$delete_source_branch" != "true" && "$delete_source_branch" != "false" ]]; then
  usage
  exit 2
fi
command -v jq >/dev/null 2>&1 || {
  echo "ERROR: jq is required" >&2
  exit 3
}

mr_json="$(cat)"
if ! jq -e \
  --arg source "$source_branch" \
  --arg target "$target" \
  --arg sha "$source_sha" \
  --arg title "$title" \
  --arg description "$description" \
  --argjson squash "$squash" \
  --argjson delete_source_branch "$delete_source_branch" \
  'type == "object"
    and (.source_branch == $source)
    and (.target_branch == $target)
    and (.state == "opened")
    and ((.sha // .diff_refs.head_sha // "") == $sha)
    and (.title == $title)
    and (.description == $description)
    and ((has("draft") and .draft == false)
      or (has("work_in_progress") and .work_in_progress == false))
    and (.squash == $squash)
    and ((if has("should_remove_source_branch")
      then .should_remove_source_branch
      else .force_remove_source_branch end) == $delete_source_branch)' \
  >/dev/null <<<"$mr_json"; then
  echo "ERROR: merge request read-back does not match source, target, state," \
    "source SHA, title, description, draft, squash, and cleanup" >&2
  exit 3
fi

jq -c \
  --arg operation_state "$state_label" \
  --arg source_sha "$source_sha" \
  '{
    url: .web_url,
    source: .source_branch,
    target: .target_branch,
    state: $operation_state,
    squash: .squash,
    delete_source_branch: (if has("should_remove_source_branch")
      then .should_remove_source_branch else .force_remove_source_branch end),
    source_sha: $source_sha,
    read_back: "OK",
    pipeline: (.pipeline // null)
  }' \
  <<<"$mr_json"
