#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage:
  verify-tag-chain.sh [--remote] [--strict] <repo-path> <base-ref> <next-ref> [<next-ref> ...]

Examples:
  verify-tag-chain.sh /workspace/repo v2.9.6 v3.0.1 v3.1.1 HEAD
  verify-tag-chain.sh --remote /workspace/repo v2.9.6 v3.0.1 v3.1.1

Validates ancestry with peeled commits, so annotated tag object hashes do not
produce false positives or false failures. With --strict, validates the
release-commit/tag/merge shape required by hotfix rebuild MRs.
EOF
}

REMOTE=false
STRICT=false
while [[ "${1:-}" == "--remote" || "${1:-}" == "--strict" ]]; do
  if [[ "$1" == "--remote" ]]; then REMOTE=true; fi
  if [[ "$1" == "--strict" ]]; then STRICT=true; fi
  shift
done

if [[ $# -lt 3 ]]; then
  usage
  exit 2
fi

REPO_PATH="$1"
shift

if [[ ! -d "$REPO_PATH/.git" ]] && ! git -C "$REPO_PATH" rev-parse --git-dir >/dev/null 2>&1; then
  echo "FAIL: not a git repo: $REPO_PATH" >&2
  exit 2
fi

cd "$REPO_PATH"

refs=("$@")
fail=0

peel_ref() {
  git rev-parse --verify "$1^{}" 2>/dev/null
}

object_ref() {
  git rev-parse --verify "$1" 2>/dev/null
}

echo "== Ref report =="
for ref in "${refs[@]}"; do
  object="$(object_ref "$ref" || true)"
  peeled="$(peel_ref "$ref" || true)"
  if [[ -z "$peeled" ]]; then
    echo "FAIL ref $ref: not found or not peelable to commit"
    fail=1
    continue
  fi
  echo "$ref object=${object:0:40} peeled=${peeled:0:40}"
done

echo
echo "== Ancestry checks =="
for ((i = 0; i < ${#refs[@]} - 1; i++)); do
  from="${refs[$i]}"
  to="${refs[$((i + 1))]}"
  from_commit="$(peel_ref "$from" || true)"
  to_commit="$(peel_ref "$to" || true)"
  if [[ -z "$from_commit" || -z "$to_commit" ]]; then
    echo "FAIL $from -> $to: missing ref"
    fail=1
    continue
  fi
  if git merge-base --is-ancestor "$from_commit" "$to_commit"; then
    echo "OK   $from -> $to"
  else
    echo "FAIL $from -> $to"
    fail=1
  fi
done

if $REMOTE; then
  echo
  echo "== Remote refs =="
  for ref in "${refs[@]}"; do
    if [[ "$ref" == "HEAD" ]]; then
      continue
    fi
    git ls-remote origin "refs/tags/$ref" "refs/tags/$ref^{}" "refs/heads/$ref" || true
  done
fi

if $STRICT; then
  echo
  echo "== Strict release-history checks =="

  # refs[0] is the previous release. Every following ref until the final merge
  # must be an annotated tag whose peeled commit is metadata-only.
  for ((i = 1; i < ${#refs[@]} - 1; i++)); do
    tag="${refs[$i]}"
    version="${tag#v}"
    tag_type="$(git cat-file -t "$tag" 2>/dev/null || true)"
    release_commit="$(peel_ref "$tag" || true)"

    if [[ "$tag_type" != "tag" ]]; then
      echo "FAIL $tag: rebuilt releases must use annotated tags"
      fail=1
      continue
    fi

    subject="$(git log -1 --format=%s "$release_commit")"
    prefix="🔖 chore: release $tag with "
    if [[ "$subject" != "$prefix"* ]]; then
      echo "FAIL $tag: release subject must start '$prefix'"
      fail=1
    fi

    tickets="${subject#"$prefix"}"
    if ! printf '%s\n' "$tickets" | grep -Eq '^[A-Z]+-[0-9]+( and [A-Z]+-[0-9]+)*$'; then
      echo "FAIL $tag: release subject must list ticket(s) as 'VC-123 [and VC-456]'"
      fail=1
    fi

    parent="$(git rev-parse "${release_commit}^" 2>/dev/null || true)"
    if [[ -n "$parent" ]]; then
      while IFS= read -r changed_path; do
        case "$changed_path" in
          changelog.md|CHANGELOG.md|package.json|package-lock.json|yarn.lock|pnpm-lock.yaml|npm-shrinkwrap.json) ;;
          *)
            echo "FAIL $tag: release bump mixes functional path $changed_path"
            fail=1
            ;;
        esac
      done < <(git diff-tree --no-commit-id --name-only -r "$parent" "$release_commit")
    fi

    tag_body="$(git for-each-ref "refs/tags/$tag" --format='%(contents)')"
    if ! printf '%s\n' "$tag_body" | grep -Eq '^Type: (PROD|HOTFIX)$'; then
      echo "FAIL $tag: tag message needs Type: PROD or Type: HOTFIX"
      fail=1
    fi
    for ticket in $tickets; do
      [[ "$ticket" == "and" ]] && continue
      if ! printf '%s\n' "$tag_body" | grep -qw "$ticket"; then
        echo "FAIL $tag: ticket $ticket is absent from annotated tag message"
        fail=1
      fi
    done
    while IFS= read -r ticket; do
      [[ -z "$ticket" ]] && continue
      if ! printf '%s\n' "$tickets" | grep -qw "$ticket"; then
        echo "FAIL $tag: tag ticket $ticket is absent from release subject"
        fail=1
      fi
    done < <(printf '%s\n' "$tag_body" | grep -oE '[A-Z]+-[0-9]+' | sort -u || true)
  done

  final_ref="${refs[$((${#refs[@]} - 1))]}"
  final_commit="$(peel_ref "$final_ref" || true)"
  previous_tag="${refs[$((${#refs[@]} - 2))]}"
  previous_commit="$(peel_ref "$previous_tag" || true)"
  parent_line="$(git rev-list --parents -n1 "$final_commit" 2>/dev/null || true)"
  parent_count=$(( $(wc -w <<< "$parent_line") - 1 ))
  final_subject="$(git log -1 --format=%s "$final_commit")"
  first_parent="$(git rev-parse "${final_commit}^1" 2>/dev/null || true)"
  if [[ "$parent_count" -ne 2 ]]; then
    echo "FAIL $final_ref: final commit must be a two-parent --no-ff merge"
    fail=1
  fi
  if [[ "$first_parent" != "$previous_commit" ]]; then
    echo "FAIL $final_ref: first parent must be the last rebuilt tag $previous_tag"
    fail=1
  fi
  if [[ "$final_subject" != "chore: merge main after rebuilt release tags" ]]; then
    echo "FAIL $final_ref: merge subject must be exactly 'chore: merge main after rebuilt release tags'"
    fail=1
  fi
fi

echo
echo "== First-parent tail =="
last_ref="${refs[$((${#refs[@]} - 1))]}"
last_commit="$(peel_ref "$last_ref" || true)"
if [[ -n "$last_commit" ]]; then
  git log --first-parent --decorate --oneline --max-count=20 "$last_commit"
fi

if [[ $fail -ne 0 ]]; then
  echo
  echo "Result: FAIL"
  exit 1
fi

echo
echo "Result: OK"
