#!/usr/bin/env bash
set -euo pipefail

usage() {
  echo "Usage: $0 check|preview|apply --npmrc <path> --scope <@scope> --registry-url <url> [--token-env <name>] [--probe] [--approved-preview-sha256 <sha>]" >&2
  exit 2
}

hash_sha256() {
  if command -v shasum >/dev/null 2>&1; then
    shasum -a 256 | awk '{print $1}'
  elif command -v sha256sum >/dev/null 2>&1; then
    sha256sum | awk '{print $1}'
  else
    echo "BLOCKED: no SHA-256 command available" >&2
    exit 3
  fi
}

[[ $# -ge 1 ]] || usage
operation=$1
shift
npmrc_path=""
scope=""
registry_url=""
token_env="NPM_TOKEN"
probe=false
approved_sha=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --npmrc) [[ $# -ge 2 ]] || usage; npmrc_path=$2; shift 2 ;;
    --scope) [[ $# -ge 2 ]] || usage; scope=$2; shift 2 ;;
    --registry-url) [[ $# -ge 2 ]] || usage; registry_url=$2; shift 2 ;;
    --token-env) [[ $# -ge 2 ]] || usage; token_env=$2; shift 2 ;;
    --probe) probe=true; shift ;;
    --approved-preview-sha256) [[ $# -ge 2 ]] || usage; approved_sha=$2; shift 2 ;;
    *) usage ;;
  esac
done

[[ -n $npmrc_path && -n $scope && -n $registry_url ]] || usage
[[ $scope =~ ^@[A-Za-z0-9._-]+$ ]] || { echo "BLOCKED: scope must have @scope form" >&2; exit 2; }
[[ $registry_url =~ ^https?://[^/]+(/.*)?$ ]] || { echo "BLOCKED: registry URL must be HTTP(S)" >&2; exit 2; }
[[ $token_env =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]] || { echo "BLOCKED: invalid token environment-variable name" >&2; exit 2; }

registry_url=${registry_url%/}/
registry_without_scheme=${registry_url#*://}
scope_key="${scope}:registry="
scope_line="${scope_key}${registry_url}"
token_key="//${registry_without_scheme}:_authToken="
token_line="${token_key}"'$'"{${token_env}}"
preview_payload=$(printf 'file=%s\nscope=%s\ncredential=%s\nmode=0600\npreserve_unrelated=yes\n' \
  "$npmrc_path" "$scope_line" "$token_line")
preview_sha=$(printf '%s' "$preview_payload" | hash_sha256)

render_preview() {
  printf '%s\n' \
    "NPM registry repair preview:" \
    "- file: ${npmrc_path}" \
    "- scope mapping: ${scope_line}" \
    "- credential mapping: ${token_line}" \
    "- file mode: 0600" \
    "- preserves unrelated lines: yes" \
    "- preview SHA-256: ${preview_sha}"
}

mapping_status() {
  local key=$1 expected=$2
  [[ -f $npmrc_path ]] || { printf 'MISSING'; return; }
  if awk -v key="$key" -v expected="$expected" 'index($0,key)==1 {count++; if ($0==expected) exact++} END {exit !(count==1 && exact==1)}' "$npmrc_path"; then
    printf 'READY'
  else
    printf 'MISSING'
  fi
}

run_check() {
  local scope_status credential_status token_status live_status status
  scope_status=$(mapping_status "$scope_key" "$scope_line")
  credential_status=$(mapping_status "$token_key" "$token_line")
  if [[ -n ${!token_env:-} ]]; then token_status=READY; else token_status=MISSING; fi
  live_status=NOT_REQUESTED
  if $probe; then
    if [[ $scope_status == READY && $credential_status == READY && $token_status == READY ]] &&
      command -v npm >/dev/null 2>&1 &&
      npm ping --userconfig "$npmrc_path" --registry "$registry_url" --loglevel=error >/dev/null 2>&1; then
      live_status=READY
    else
      live_status=FAILED
    fi
  fi
  status=READY
  if [[ $scope_status != READY || $credential_status != READY || $token_status != READY || $live_status == FAILED ]]; then
    status=INCOMPLETE
  fi
  printf 'STATUS=%s\nSCOPE_MAPPING=%s\nCREDENTIAL_MAPPING=%s\nTOKEN_ENV=%s\nLIVE_PROBE=%s\n' \
    "$status" "$scope_status" "$credential_status" "$token_status" "$live_status"
}

apply_repair() {
  [[ -n $approved_sha ]] || { echo "BLOCKED: approved preview SHA-256 is required" >&2; exit 4; }
  [[ $approved_sha == "$preview_sha" ]] || { echo "BLOCKED: preview changed; request approval again" >&2; exit 4; }
  [[ -n ${!token_env:-} ]] || { echo "BLOCKED: credential environment variable is not available" >&2; exit 4; }

  local parent temp saw_scope=false saw_token=false line
  parent=$(dirname "$npmrc_path")
  [[ -d $parent ]] || { echo "BLOCKED: npmrc parent directory does not exist" >&2; exit 4; }
  temp=$(mktemp "${parent}/.npmrc-repair.XXXXXX")
  trap 'rm -f "$temp"' EXIT

  if [[ -f $npmrc_path ]]; then
    while IFS= read -r line || [[ -n $line ]]; do
      if [[ $line == "$scope_key"* ]]; then
        if ! $saw_scope; then printf '%s\n' "$scope_line" >>"$temp"; saw_scope=true; fi
      elif [[ $line == "$token_key"* ]]; then
        if ! $saw_token; then printf '%s\n' "$token_line" >>"$temp"; saw_token=true; fi
      else
        printf '%s\n' "$line" >>"$temp"
      fi
    done <"$npmrc_path"
  fi
  $saw_scope || printf '%s\n' "$scope_line" >>"$temp"
  $saw_token || printf '%s\n' "$token_line" >>"$temp"
  chmod 600 "$temp"
  mv "$temp" "$npmrc_path"
  trap - EXIT
  echo "APPLIED: exact approved npm registry repair"
}

case "$operation" in
  check) [[ -z $approved_sha ]] || usage; run_check ;;
  preview) [[ $probe == false && -z $approved_sha ]] || usage; render_preview ;;
  apply) [[ $probe == false ]] || usage; apply_repair ;;
  *) usage ;;
esac
