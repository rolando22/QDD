#!/usr/bin/env bash
set -euo pipefail

usage() {
  echo "Usage: $0 [--jest-config <path>] [--spec <path-to-spec>]" >&2
  exit 2
}

jest_config=""
spec_path=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --jest-config) [[ $# -ge 2 ]] || usage; jest_config=$2; shift 2 ;;
    --spec) [[ $# -ge 2 ]] || usage; spec_path=$2; shift 2 ;;
    *) usage ;;
  esac
done

# Auto-detect only when the caller didn't pass --jest-config explicitly.
# A single hardcoded path misses repos whose config lives elsewhere, which
# would silently fall through to `npx jest` with no --config — resolving
# the wrong config (or none) and giving false positives/negatives on this
# gate. Check the common root-level filenames plus the one non-standard
# location Sky repos are known to use.
if [[ -z $jest_config ]]; then
  for candidate in jest.config.ts jest.config.js jest.config.cjs jest.config.mjs jest.config.json src/test/jest.config.ts; do
    if [[ -f $candidate ]]; then
      jest_config="$candidate"
      break
    fi
  done
fi

has_test_script() {
  node -e "const s=require('./package.json').scripts?.test; process.exit(s ? 0 : 1)" 2>/dev/null
}

run_full() {
  # Prefer the project's own `npm test` for the full-suite run: it already
  # encodes whatever config/flags the repo actually needs, instead of this
  # script guessing a --config path. Explicit --jest-config always wins
  # (the dev named it on purpose), and --spec mode never reaches here.
  if [[ -n $jest_config ]]; then
    npx jest --config="$jest_config" --runInBand --silent --passWithNoTests
  elif has_test_script; then
    npm test --silent -- --passWithNoTests
  else
    npx jest --runInBand --silent --passWithNoTests
  fi
}

run_spec() {
  if [[ -n $jest_config ]]; then
    npx jest --config="$jest_config" "$spec_path" --runInBand --silent
  else
    npx jest "$spec_path" --runInBand --silent
  fi
}

log="$(mktemp)"
trap 'rm -f "$log"' EXIT

if [[ -n $spec_path ]]; then
  if ! run_spec >"$log" 2>&1; then
    if grep -q "globalSetup" "$log"; then
      echo "ADVERTENCIA: fallo en globalSetup, no en el spec. Reintentando con la suite completa." >&2
      tail -5 "$log" >&2
      if ! run_full; then
        echo "ABORT: suite roja — corregir antes de correr mutation testing." >&2
        exit 1
      fi
    else
      echo "ABORT: suite roja en el spec." >&2
      tail -5 "$log" >&2
      exit 1
    fi
  fi
else
  if ! run_full >"$log" 2>&1; then
    echo "ABORT: suite roja — corregir antes de correr mutation testing." >&2
    tail -5 "$log" >&2
    exit 1
  fi
fi

echo "SUITE_GREEN"
