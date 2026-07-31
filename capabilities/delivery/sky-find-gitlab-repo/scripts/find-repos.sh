#!/usr/bin/env bash
set -euo pipefail

usage() {
  echo "Usage: find-repos.sh <search-term> [path|name|ssh|web|json|open] [limit]" >&2
}

term="${1:-}"
format="${2:-path}"
limit="${3:-50}"
group_path="${SKY_GITLAB_GROUP_PATH:-}"
if [[ -z "$term" ]]; then
  usage
  exit 2
fi
if [[ -z "$group_path" ]]; then
  echo "ERROR: SKY_GITLAB_GROUP_PATH is required" >&2
  exit 3
fi
if [[ ! "$limit" =~ ^[1-9][0-9]*$ ]]; then
  echo "ERROR: limit must be a positive integer" >&2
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

results="$(
  encoded_group="$(printf '%s' "$group_path" | jq -sRr @uri)"
  glab api --paginate --method GET "groups/${encoded_group}/projects" \
    -f include_subgroups=true \
    -f simple=true \
    -f per_page=100 \
    -f search="$term" | jq -s 'add'
)"
limited_results="$(jq -c --argjson limit "$limit" '.[0:$limit]' <<<"$results")"

open_url() {
  local url="$1"
  if command -v xdg-open >/dev/null 2>&1; then
    xdg-open "$url" >/dev/null 2>&1
  elif command -v open >/dev/null 2>&1; then
    open "$url" >/dev/null 2>&1
  else
    echo "ERROR: no supported browser opener is available" >&2
    return 3
  fi
}

case "$format" in
  path) jq -r '.[].path_with_namespace' <<<"$limited_results" ;;
  name) jq -r '.[].name' <<<"$limited_results" ;;
  ssh) jq -r '.[].ssh_url_to_repo' <<<"$limited_results" ;;
  web) jq -r '.[].web_url' <<<"$limited_results" ;;
  json) jq -c '.[] | {id,name,path_with_namespace,ssh_url_to_repo,web_url}' <<<"$limited_results" ;;
  open)
    count="$(jq 'length' <<<"$limited_results")"
    if [[ "$count" -eq 0 ]]; then
      echo "ERROR: repository not found: $term" >&2
      exit 4
    fi
    if [[ "$count" -ne 1 ]]; then
      echo "ERROR: open requires one confirmed match; select one exact project path from:" >&2
      jq -r '.[].path_with_namespace' <<<"$limited_results" >&2
      exit 4
    fi
    repo_path="$(jq -r '.[0].path_with_namespace' <<<"$limited_results")"
    web_url="$(jq -r '.[0].web_url' <<<"$limited_results")"
    if [[ -z "$web_url" || "$web_url" == "null" ]]; then
      echo "ERROR: confirmed project has no web URL" >&2
      exit 4
    fi
    echo "Opening $repo_path"
    open_url "$web_url"
    ;;
  *)
    usage
    exit 2
    ;;
esac
