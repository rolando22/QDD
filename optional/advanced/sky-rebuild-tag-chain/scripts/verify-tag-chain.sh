#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage:
  verify-tag-chain.sh [--remote] [--strict] [--single-commit] <repo-path> <base-ref> <next-ref> [<next-ref> ...]

Examples:
  verify-tag-chain.sh /workspace/repo v2.9.6 v3.0.1 v3.1.1 HEAD
  verify-tag-chain.sh --remote /workspace/repo v2.9.6 v3.0.1 v3.1.1
  verify-tag-chain.sh --strict --single-commit /workspace/repo v3.1.0 v3.1.1 v3.2.0 HEAD

Validates ancestry with peeled commits, so annotated tag object hashes do not
produce false positives or false failures. With --strict, validates the
release-commit/tag/merge shape required by hotfix rebuild MRs. Add
--single-commit when every rebuilt tag must be exactly one combined release
commit after its predecessor; otherwise strict mode requires the explicitly
requested split two-commit shape.
EOF
}

REMOTE=false
STRICT=false
SINGLE_COMMIT=false
while [[ "${1:-}" == --* ]]; do
  case "$1" in
    --remote) REMOTE=true ;;
    --strict) STRICT=true ;;
    --single-commit) SINGLE_COMMIT=true ;;
    *)
      echo "FAIL: unknown option: $1" >&2
      usage
      exit 2
      ;;
  esac
  shift
done

if $SINGLE_COMMIT && ! $STRICT; then
  echo "FAIL: --single-commit requires --strict" >&2
  exit 2
fi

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

json_version_at_ref() {
  local ref="$1"
  local path="$2"
  local mode="${3:-package}"

  git show "$ref:$path" 2>/dev/null | node -e '
    const mode = process.argv[1];
    let input = "";
    process.stdin.on("data", chunk => input += chunk);
    process.stdin.on("end", () => {
      const value = JSON.parse(input);
      const version = mode === "lock"
        ? `${value.version ?? ""}|${value.packages?.[""]?.version ?? ""}`
        : (value.version ?? "");
      process.stdout.write(String(version));
    });
  ' "$mode"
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
  # must be an annotated tag. Strict mode also enforces the selected number of
  # first-parent commits between consecutive releases.
  for ((i = 1; i < ${#refs[@]} - 1; i++)); do
    tag="${refs[$i]}"
    previous_ref="${refs[$((i - 1))]}"
    version="${tag#v}"
    tag_type="$(git cat-file -t "$tag" 2>/dev/null || true)"
    release_commit="$(peel_ref "$tag" || true)"
    previous_commit="$(peel_ref "$previous_ref" || true)"

    if [[ "$tag_type" != "tag" ]]; then
      echo "FAIL $tag: rebuilt releases must use annotated tags"
      fail=1
      continue
    fi

    interval_count="$(git rev-list --first-parent --count "$previous_commit..$release_commit" 2>/dev/null || true)"
    expected_interval_count=2
    if $SINGLE_COMMIT; then
      expected_interval_count=1
    fi
    if [[ "$interval_count" != "$expected_interval_count" ]]; then
      echo "FAIL $tag: expected $expected_interval_count first-parent commit(s) after $previous_ref, found ${interval_count:-unknown}"
      fail=1
    else
      echo "OK   $tag: $interval_count first-parent commit(s) after $previous_ref"
    fi

    subject="$(git log -1 --format=%s "$release_commit")"
    subject_prefix="🏷️ $tag"
    subject_tickets=""
    if [[ "$subject" == "$subject_prefix" ]]; then
      :
    elif [[ "$subject" == "$subject_prefix with "* ]]; then
      subject_tickets="${subject#"$subject_prefix with "}"
      if ! printf '%s\n' "$subject_tickets" | grep -Eq '^[A-Z]+-[0-9]+( and [A-Z]+-[0-9]+)*$'; then
        echo "FAIL $tag: release tickets must use 'VC-123 [and VC-456]'"
        fail=1
      fi
    else
      echo "FAIL $tag: release subject must be '$subject_prefix with VC-123[ and VC-456]' or '$subject_prefix' for a no-ticket release"
      fail=1
    fi

    if ! $SINGLE_COMMIT; then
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
    fi

    if git cat-file -e "$release_commit:package.json" 2>/dev/null; then
      package_version="$(json_version_at_ref "$release_commit" package.json || true)"
      if [[ "$package_version" != "$version" ]]; then
        echo "FAIL $tag: package.json version is '$package_version', expected '$version'"
        fail=1
      fi

      lockfile=""
      for candidate in package-lock.json npm-shrinkwrap.json; do
        if git cat-file -e "$release_commit:$candidate" 2>/dev/null; then
          lockfile="$candidate"
          break
        fi
      done
      if [[ -n "$lockfile" ]]; then
        lock_versions="$(json_version_at_ref "$release_commit" "$lockfile" lock || true)"
        IFS='|' read -r lock_top_version lock_root_version <<< "$lock_versions"
        lock_mismatch=0
        for lock_version in "$lock_top_version" "$lock_root_version"; do
          if [[ -n "$lock_version" && "$lock_version" != "$version" ]]; then
            lock_mismatch=1
          fi
        done
        if [[ -z "$lock_top_version" && -z "$lock_root_version" ]]; then
          echo "FAIL $tag: $lockfile does not declare a package version"
          fail=1
        elif [[ "$lock_mismatch" -ne 0 ]]; then
          echo "FAIL $tag: $lockfile versions are '$lock_versions', expected '$version'"
          fail=1
        else
          echo "OK   $tag: package.json and $lockfile version are $version"
        fi
      fi
    fi

    tag_body="$(git for-each-ref "refs/tags/$tag" --format='%(contents)')"
    if ! printf '%s\n' "$tag_body" | grep -Eq '^Type: (PROD|HOTFIX)$'; then
      echo "FAIL $tag: tag message needs Type: PROD or Type: HOTFIX"
      fail=1
    fi

    tag_tickets="$(
      printf '%s\n' "$tag_body" \
        | sed -nE 's/^- \[([A-Z]+-[0-9]+)\]\([^)]*\) .*/\1/p' \
        | awk '!seen[$0]++ { tickets = tickets (tickets ? " and " : "") $0 } END { print tickets }'
    )"
    if [[ "$subject_tickets" != "$tag_tickets" ]]; then
      echo "FAIL $tag: subject tickets and annotated-tag tickets must match exactly and in order"
      echo "  subject: ${subject_tickets:-<none>}"
      echo "  tag: ${tag_tickets:-<none>}"
      fail=1
    fi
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
