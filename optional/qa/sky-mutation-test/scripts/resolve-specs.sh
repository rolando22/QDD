#!/usr/bin/env bash
set -euo pipefail

# Resolves each Jest spec path to its source-under-test (SUT) file using the
# fallback chain described in SKILL.md Step 3. Prints one tab-separated line
# per spec: RESOLVED|UNRESOLVED <tab> spec_path <tab> sut_path-or-dash <tab> fallback.

resolve_one() {
  local spec_path=$1
  local sut

  # Fallback 1 — sibling: create-booking.interactor.spec.ts -> create-booking.interactor.ts
  sut=$(echo "$spec_path" | sed 's/\.spec\.ts$/.ts/')
  if [[ -f $sut ]]; then
    printf 'RESOLVED\t%s\t%s\tsibling\n' "$spec_path" "$sut"
    return
  fi

  # Fallback 2 — spec under __tests__/, SUT one level up
  sut="$(dirname "$spec_path")/../$(basename "$spec_path" .spec.ts).ts"
  if [[ -f $sut ]]; then
    printf 'RESOLVED\t%s\t%s\ttests-dir\n' "$spec_path" "$sut"
    return
  fi

  # Fallback 3 — parse the spec's relative imports (excluding mock/helper/fixture).
  # POSIX ERE has no negative lookahead; filter with a second grep instead.
  local import_line
  import_line=$(grep -E "^import .+ from ['\"](\./|\.\./)" "$spec_path" 2>/dev/null \
    | grep -viE 'mock|helper|fixture' | head -3 || true)
  if [[ -n $import_line ]]; then
    printf 'UNRESOLVED\t%s\t-\timports-need-review\n' "$spec_path"
    return
  fi

  # Fallback 4 — unresolved, does not abort the run
  printf 'UNRESOLVED\t%s\t-\tnone\n' "$spec_path"
}

if [[ $# -eq 0 ]]; then
  echo "Usage: $0 <spec-path> [<spec-path> ...]" >&2
  exit 2
fi

for spec in "$@"; do
  resolve_one "$spec"
done
