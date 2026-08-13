#!/usr/bin/env bash
set -euo pipefail

if [[ ! -f package.json ]]; then
  echo "ABORT: no package.json in cwd. Ejecutar desde la raíz del microservicio." >&2
  exit 1
fi

if grep -qE '"(vue|single-spa)"' package.json; then
  echo "ABORT: microfrontend detectado. sky-mutation-test aplica solo a microservicios backend con specs Jest." >&2
  exit 2
fi

if ! find src -name '*.spec.ts' -print -quit 2>/dev/null | grep -q .; then
  echo "ABORT: no se encontraron specs en src/." >&2
  exit 3
fi

if git check-ignore -q node_modules; then
  echo "OK: node_modules está gitignoreado."
else
  echo "ABORT: node_modules NO está en .gitignore." >&2
  exit 4
fi

echo "CONTEXT_OK"
