#!/usr/bin/env bash
set -euo pipefail

usage() {
  echo "Usage: find-repos.sh <search-term> [path|name|ssh|web|json]" >&2
}

term="${1:-}"
format="${2:-path}"
group_path="${SKY_GITLAB_GROUP_PATH:-}"
if [[ -z "$term" ]]; then
  usage
  exit 2
fi
if [[ -z "$group_path" ]]; then
  echo "ERROR: SKY_GITLAB_GROUP_PATH is required" >&2
  exit 3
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
    -f search="$term"
)"

case "$format" in
  path) jq -r '.[].path_with_namespace' <<<"$results" ;;
  name) jq -r '.[].name' <<<"$results" ;;
  ssh) jq -r '.[].ssh_url_to_repo' <<<"$results" ;;
  web) jq -r '.[].web_url' <<<"$results" ;;
  json) jq -c '.[] | {id,name,path_with_namespace,ssh_url_to_repo,web_url}' <<<"$results" ;;
  *)
    usage
    exit 2
    ;;
esac
