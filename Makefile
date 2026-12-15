# Atajos. Cada objetivo llama a un script que también funciona sin make.
.PHONY: help verify harness-check test-backend test-frontend lint

help:            ## Lista los objetivos
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | sed 's/:.*##/ —/'

verify:          ## Verificación completa (obligatoria antes de cada commit)
	bash scripts/verificar.sh

harness-check:   ## Coherencia del harness (registro de bugs, funciones, rutas)
	python3 scripts/harness_check.py

test-backend:    ## Solo pytest
	cd backend && .venv/bin/pytest -q

test-frontend:   ## Solo vitest, una pasada
	cd frontend && npx vitest run

lint:            ## Solo ruff
	cd backend && .venv/bin/ruff check .
