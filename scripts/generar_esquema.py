#!/usr/bin/env python3
"""Genera harness/schemas/curso-v1.schema.json desde los modelos Pydantic del importador.

El esquema es lo que el LLM del estudiante debe respetar (HARNESS-CURSOS-LLM.md). No se edita a
mano: `backend/tests/test_esquema_curso.py` falla si el archivo no coincide con los modelos.
Uso: backend/.venv/bin/python scripts/generar_esquema.py
"""

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "backend"))

from app.pipeline.esquemas import CursoImportado  # noqa: E402

DESTINO = RAIZ / "harness/schemas/curso-v1.schema.json"


def esquema() -> str:
    s = CursoImportado.model_json_schema()
    s = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "https://pixtart.local/schemas/curso-v1.schema.json",
        "description": "Curso para importar en Pixtart (POST /api/cursos/importar). Generado desde "
        "backend/app/pipeline/esquemas.py; reglas de cada tipo en harness/courses/QUESTION-TYPES.md.",
        **s,
    }
    return json.dumps(s, ensure_ascii=False, indent=2) + "\n"


if __name__ == "__main__":
    DESTINO.write_text(esquema(), encoding="utf-8")
    print(f"escrito {DESTINO.relative_to(RAIZ)}")
