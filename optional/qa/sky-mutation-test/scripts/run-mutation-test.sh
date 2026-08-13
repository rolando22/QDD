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

# Sky may have already approved Stryker as a persistent devDependency (see
# SKILL.md's "Ephemeral mode" section). In that case there's nothing to
# install, no version range to resolve, and nothing to restore — just run
# it. This check must happen before the Node/Stryker version validation
# below, which only matters for the ephemeral install path.
stryker_available() {
  node -e "require.resolve('@stryker-mutator/core/package.json')" 2>/dev/null
}

if stryker_available; then
  echo "Stryker ya está instalado de forma persistente en este repo — se corre sin ciclo efímero."
  mkdir -p ".sky-qa/${ticket}"
  if $incremental; then
    npx stryker run --incremental 2>&1 | tee ".sky-qa/${ticket}/stryker-stdout.log"
  else
    npx stryker run 2>&1 | tee ".sky-qa/${ticket}/stryker-stdout.log"
  fi
  rm -f stryker.config.json
  rm -rf .stryker-tmp/
  echo "STRYKER_PERSISTENT"
  if $prune; then
    echo "PRUNE_PENDING no aplica: la instalación es persistente, no efímera."
  fi
  exit 0
fi

echo "Stryker no está instalado — se instalará de forma efímera."

# Stryker's Node requirement moves with its major version (Stryker 9.x needs
# Node >=22; several Sky MSs still run Node 18 per .nvmrc). Pin a range known
# to work with the *effective* Node running this script — not just the
# declared .nvmrc — and abort rather than silently installing an
# incompatible `latest`.
declared_node=""
[[ -f .nvmrc ]] && declared_node=$(<.nvmrc)
effective_node=$(node -v)
node_major=${effective_node#v}
node_major=${node_major%%.*}
if [[ -n $declared_node && $declared_node != "$effective_node"* && $declared_node != "v$node_major"* ]]; then
  echo "ADVERTENCIA: .nvmrc declara $declared_node pero Node efectivo es $effective_node." >&2
fi

case "$node_major" in
  22|23|24) stryker_range="^9" ;;
  18|20) stryker_range="^8" ;;
  *)
    echo "ABORT: Node $effective_node sin rango de Stryker validado. Verificar compatibilidad en https://stryker-mutator.io antes de continuar." >&2
    exit 5
    ;;
esac

# The repo is dirty when this runs (uncommitted ticket work). A textual
# backup — not `git checkout` — is the only way to restore package.json
# without destroying dependencies the dev added as part of their ticket.
STRYKER_BACKUP_DIR="/tmp/sky-stryker-backup-$$"
mkdir -p "$STRYKER_BACKUP_DIR"
had_lockfile=false
cp package.json "$STRYKER_BACKUP_DIR/package.json.bak"
if [[ -f package-lock.json ]]; then
  had_lockfile=true
  cp package-lock.json "$STRYKER_BACKUP_DIR/package-lock.json.bak"
fi
git status --porcelain >"$STRYKER_BACKUP_DIR/git-status-before.txt"
echo "Backup guardado en: $STRYKER_BACKUP_DIR"

restore() {
  echo "Restaurando backup..."
  cp "$STRYKER_BACKUP_DIR/package.json.bak" package.json
  if $had_lockfile; then
    cp "$STRYKER_BACKUP_DIR/package-lock.json.bak" package-lock.json
  else
    rm -f package-lock.json
  fi
  rm -f stryker.config.json
  rm -rf .stryker-tmp/
  echo "Restauración completada."
}
# Safety net for Ctrl-C or a Stryker crash; the primary restore below
# disarms it once it has already run. Registered before `npm install` so an
# interrupted or failed install (401/403, network) is also rolled back.
trap restore EXIT

npm install --save-dev \
  "@stryker-mutator/core@${stryker_range}" \
  "@stryker-mutator/jest-runner@${stryker_range}" \
  "@stryker-mutator/typescript-checker@${stryker_range}"

mkdir -p ".sky-qa/${ticket}"
if $incremental; then
  npx stryker run --incremental 2>&1 | tee ".sky-qa/${ticket}/stryker-stdout.log"
else
  npx stryker run 2>&1 | tee ".sky-qa/${ticket}/stryker-stdout.log"
fi

restore
trap - EXIT

# .sky-qa/<ticket>/ holds this run's own report artifacts (expected new
# untracked files, needed by Step 6) — exclude it so the check only flags
# genuinely unexpected drift, not the deliverable it just produced.
git status --porcelain >"$STRYKER_BACKUP_DIR/git-status-after.txt"
grep -vF ".sky-qa/${ticket}/" "$STRYKER_BACKUP_DIR/git-status-before.txt" >"$STRYKER_BACKUP_DIR/before-filtered.txt" || true
grep -vF ".sky-qa/${ticket}/" "$STRYKER_BACKUP_DIR/git-status-after.txt" >"$STRYKER_BACKUP_DIR/after-filtered.txt" || true
if diff -q "$STRYKER_BACKUP_DIR/before-filtered.txt" "$STRYKER_BACKUP_DIR/after-filtered.txt" >/dev/null; then
  echo "RESTORE_CLEAN"
else
  echo "RESTORE_DIFF:" >&2
  diff "$STRYKER_BACKUP_DIR/before-filtered.txt" "$STRYKER_BACKUP_DIR/after-filtered.txt" >&2 || true
fi

echo "node_modules/ conserva @stryker-mutator/* (gitignoreado — git no lo ve)."
if $prune; then
  echo "PRUNE_PENDING: correr 'npm prune' manualmente para limpiar node_modules."
fi
