#!/usr/bin/env bash
set -euo pipefail

branch="$(git branch --show-current)"
remote="${1:-$(git config --get "branch.${branch}.remote" || true)}"

if [[ -z "$branch" ]]; then
  echo "ERROR: detached HEAD" >&2
  exit 3
fi
case "$branch" in
  main|master)
    echo "ERROR: refusing to push protected branch $branch" >&2
    exit 3
    ;;
esac
if [[ -z "$remote" || "$remote" == "." ]]; then
  echo "ERROR: explicit or configured publishable remote is required" >&2
  exit 3
fi
git remote get-url "$remote" >/dev/null
git push --set-upstream "$remote" "$branch"

local_sha="$(git rev-parse HEAD)"
remote_sha="$(git ls-remote --heads "$remote" "refs/heads/$branch" | awk 'NR == 1 {print $1}')"
if [[ -z "$remote_sha" || "$remote_sha" != "$local_sha" ]]; then
  echo "ERROR: remote SHA verification failed" >&2
  exit 4
fi
printf 'branch=%s\nremote=%s\nsha=%s\n' "$branch" "$remote" "$remote_sha"
