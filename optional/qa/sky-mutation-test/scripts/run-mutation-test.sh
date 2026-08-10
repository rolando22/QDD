#!/usr/bin/env bash
set -euo pipefail

usage() {
  echo "Usage: $0 --ticket <TICKET> [--incremental] [--prune]" >&2
  exit 2
}

ticket=""
incremental=false
prune=false

while [[ $# -gt 0 ]]; do
  case "$1" in
    --ticket) [[ $# -ge 2 ]] || usage; ticket=$2; shift 2 ;;
    --incremental) incremental=true; shift ;;
    --prune) prune=true; shift ;;
    *) usage ;;
  esac
done

[[ -n $ticket ]] || usage
[[ -f stryker.config.json ]] || {
  echo "ABORT: stryker.config.json no existe. Correr generate-stryker-config.js primero." >&2
  exit 1
}

node -e "const p=require('./package.json'); console.log('jest:', p.devDependencies?.jest || p.dependencies?.jest || 'not found')"

# The repo is dirty when this runs (uncommitted ticket work). A textual
# backup — not `git checkout` — is the only way to restore package.json
# without destroying dependencies the dev added as part of their ticket.
STRYKER_BACKUP_DIR="/tmp/sky-stryker-backup-$$"
mkdir -p "$STRYKER_BACKUP_DIR"
cp package.json "$STRYKER_BACKUP_DIR/package.json.bak"
cp package-lock.json "$STRYKER_BACKUP_DIR/package-lock.json.bak" 2>/dev/null || true
git status --porcelain >"$STRYKER_BACKUP_DIR/git-status-before.txt"
echo "Backup guardado en: $STRYKER_BACKUP_DIR"

restore() {
  echo "Restaurando backup..."
  cp "$STRYKER_BACKUP_DIR/package.json.bak" package.json
  cp "$STRYKER_BACKUP_DIR/package-lock.json.bak" package-lock.json 2>/dev/null || true
  rm -f stryker.config.json
  rm -rf .stryker-tmp/
  echo "Restauración completada."
}
# Safety net for Ctrl-C or a Stryker crash; the primary restore below
# disarms it once it has already run.
trap restore EXIT

npm install --save-dev \
  @stryker-mutator/core \
  @stryker-mutator/jest-runner \
  @stryker-mutator/typescript-checker

mkdir -p ".sky-qa/${ticket}"
if $incremental; then
  npx stryker run --incremental 2>&1 | tee ".sky-qa/${ticket}/stryker-stdout.log"
else
  npx stryker run 2>&1 | tee ".sky-qa/${ticket}/stryker-stdout.log"
fi

restore
trap - EXIT

git status --porcelain >"$STRYKER_BACKUP_DIR/git-status-after.txt"
if diff -q "$STRYKER_BACKUP_DIR/git-status-before.txt" "$STRYKER_BACKUP_DIR/git-status-after.txt" >/dev/null; then
  echo "RESTORE_CLEAN"
else
  echo "RESTORE_DIFF:" >&2
  diff "$STRYKER_BACKUP_DIR/git-status-before.txt" "$STRYKER_BACKUP_DIR/git-status-after.txt" >&2 || true
fi

echo "node_modules/ conserva @stryker-mutator/* (gitignoreado — git no lo ve)."
if $prune; then
  echo "PRUNE_PENDING: correr 'npm prune' manualmente para limpiar node_modules."
fi
