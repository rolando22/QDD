#!/usr/bin/env bash
set -euo pipefail

repo_url="${1:-}"
destination="${2:-}"
gitlab_host="${SKY_GITLAB_HOST:-}"

if [[ -z "$repo_url" || -z "$destination" ]]; then
  echo "Usage: clone-exact.sh <resolved-git-url> <destination>" >&2
  exit 2
fi

if [[ -e "$destination" ]]; then
  echo "ERROR: destination already exists: $destination" >&2
  exit 3
fi
if [[ -z "$gitlab_host" || "$gitlab_host" == */* || "$gitlab_host" == *:* ]]; then
  echo "ERROR: SKY_GITLAB_HOST must be a hostname" >&2
  exit 3
fi

case "$repo_url" in
  "git@${gitlab_host}:"*|"ssh://git@${gitlab_host}/"*|"https://${gitlab_host}/"*) ;;
  *)
    echo "ERROR: URL is not an approved GitLab repository URL" >&2
    exit 3
    ;;
esac

git clone -- "$repo_url" "$destination"
git -C "$destination" remote get-url origin
git -C "$destination" status --short --branch
