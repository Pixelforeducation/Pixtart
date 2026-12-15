#!/usr/bin/env bash
# Verificación completa sin credenciales de IA. Sale con error en el primer paso que falle.
# Uso: bash scripts/verificar.sh   (o: make verify)
set -euo pipefail
RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
paso() { printf '\n== %s\n' "$1"; }

paso "1/6 Coherencia del harness"
python3 "$RAIZ/scripts/harness_check.py"

paso "2/6 Lint del backend (ruff)"
( cd "$RAIZ/backend" && .venv/bin/ruff check . )

paso "3/6 Tests del backend (pytest)"
( cd "$RAIZ/backend" && .venv/bin/pytest -q -p no:cacheprovider )

paso "4/6 Tipos del frontend (tsc)"
( cd "$RAIZ/frontend" && npx tsc --noEmit )

paso "5/6 Tests del frontend (vitest, una pasada)"
( cd "$RAIZ/frontend" && npx vitest run )

paso "6/6 Build del frontend (copia aislada, como en Docker: sin acceso a harness/)"
AISLADA="$(mktemp -d)"
trap 'rm -rf "$AISLADA"' EXIT
( cd "$RAIZ/frontend" && tar --exclude=node_modules --exclude=dist -cf - . ) | tar -xf - -C "$AISLADA"
ln -s "$RAIZ/frontend/node_modules" "$AISLADA/node_modules"
( cd "$AISLADA" && npm run --silent build -- --logLevel warn )

printf '\nverificar: TODO EN VERDE\n'
