#!/usr/bin/env bash
set -euo pipefail

usage() {
  echo "Usage: $0 inspect <mr-url> | preview <mr-url> <body-file> | post <mr-url> <body-file> <expected-head-sha> <approved-body-sha256>" >&2
  exit 2
}

require_command() {
  command -v "$1" >/dev/null 2>&1 || {
    echo "BLOCKED: required command not found: $1" >&2
    exit 3
  }
}

parse_mr_url() {
  local mr_url=$1
  if [[ $mr_url =~ ^https?://([^/]+)/(.+)/-/merge_requests/([0-9]+)([/?#].*)?$ ]]; then
    host=${BASH_REMATCH[1]}
    project=${BASH_REMATCH[2]}
    iid=${BASH_REMATCH[3]}
  else
    echo "BLOCKED: expected a full GitLab merge-request URL" >&2
    exit 2
  fi
  encoded_project=$(printf '%s' "$project" | jq -sRr @uri)
  mr_endpoint="projects/${encoded_project}/merge_requests/${iid}"
}

api() {
  glab api --hostname "$host" "$@"
}

inspect_mr() {
  local payload
  payload=$(api "${mr_endpoint}/changes")
  printf '%s' "$payload" | jq --arg project "$project" '{
    status: "DONE",
    project: $project,
    iid: .iid,
    url: .web_url,
    state: .state,
    source_branch: .source_branch,
    target_branch: .target_branch,
    head_sha: .sha,
    title: .title,
    changes: [.changes[] | {old_path, new_path, new_file, renamed_file, deleted_file, diff}]
  }'
}

hash_file() {
  if command -v shasum >/dev/null 2>&1; then
    shasum -a 256 "$1" | awk '{print $1}'
  elif command -v sha256sum >/dev/null 2>&1; then
    sha256sum "$1" | awk '{print $1}'
  else
    echo "BLOCKED: no SHA-256 command available" >&2
    exit 3
  fi
}

preview_review() {
  local body_file=$1 payload body_sha
  [[ -f $body_file && -s $body_file ]] || { echo "BLOCKED: body file is missing or empty" >&2; exit 2; }
  payload=$(api "$mr_endpoint")
  body_sha=$(hash_file "$body_file")
  printf '%s' "$payload" | jq --rawfile body "$body_file" --arg project "$project" --arg body_sha "$body_sha" '{
    status: "PREVIEW",
    project: $project,
    iid: .iid,
    url: .web_url,
    head_sha: .sha,
    body_sha256: $body_sha,
    body: $body
  }'
}

post_review() {
  local body_file=$1
  local expected_head_sha=$2
  local approved_body_sha=$3
  [[ -f $body_file ]] || { echo "BLOCKED: body file not found" >&2; exit 2; }
  [[ -s $body_file ]] || { echo "BLOCKED: body file is empty" >&2; exit 2; }

  local current_body_sha
  current_body_sha=$(hash_file "$body_file")
  if [[ $current_body_sha != "$approved_body_sha" ]]; then
    echo "BLOCKED: review body changed; request approval again" >&2
    exit 4
  fi

  local current_head_sha
  current_head_sha=$(api "$mr_endpoint" | jq -er '.sha')
  if [[ $current_head_sha != "$expected_head_sha" ]]; then
    echo "BLOCKED: MR head changed; refresh the review and approval" >&2
    exit 4
  fi

  local body existing created note_id
  body=$(<"$body_file")
  existing=$(api "${mr_endpoint}/notes?per_page=100" | jq --arg body "$body" '[.[] | select(.body == $body)] | last // empty')
  if [[ -n $existing ]]; then
    printf '%s' "$existing" | jq --arg project "$project" --argjson iid "$iid" --arg head_sha "$current_head_sha" '{
      status: "DONE",
      publication: "EXISTING",
      project: $project,
      iid: $iid,
      head_sha: $head_sha,
      comment: {id: .id, url: (.web_url // null), author: (.author.username // .author.name // null), body: .body}
    }'
    return
  fi
  created=$(api --method POST "${mr_endpoint}/notes" --raw-field "body=${body}")
  note_id=$(printf '%s' "$created" | jq -er '.id')
  api "${mr_endpoint}/notes/${note_id}" | jq \
    --arg project "$project" \
    --argjson iid "$iid" \
    --arg head_sha "$current_head_sha" '{
      status: "DONE",
      project: $project,
      iid: $iid,
      head_sha: $head_sha,
      comment: {
        id: .id,
        url: (.web_url // null),
        author: (.author.username // .author.name // null),
        body: .body
      }
    }'
}

require_command glab
require_command jq
[[ $# -ge 2 ]] || usage
command_name=$1
mr_url=$2
parse_mr_url "$mr_url"

case "$command_name" in
  inspect)
    [[ $# -eq 2 ]] || usage
    inspect_mr
    ;;
  preview)
    [[ $# -eq 3 ]] || usage
    preview_review "$3"
    ;;
  post)
    [[ $# -eq 5 ]] || usage
    post_review "$3" "$4" "$5"
    ;;
  *)
    usage
    ;;
esac
