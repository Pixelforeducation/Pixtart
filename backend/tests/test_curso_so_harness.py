"""`cursos/sistemas-operativos.json`: el curso de SO completo con la plantilla de
`harness/courses/THEORY.md`, listo para «Importar curso generado con tu LLM»."""

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import pytest
from fastapi import Request

from app.auth.deps import usuario_actual
from app.main import app
from app.models.usuarios import Usuario
from app.pipeline.esquemas import CursoImportado

RAIZ = Path(__file__).resolve().parents[2]
ARCHIVO = RAIZ / "cursos/sistemas-operativos.json"
sys.path.insert(0, str(RAIZ / "scripts"))
import curso_so_harness as so  # noqa: E402


def _curso() -> dict:
    return json.loads(ARCHIVO.read_text(encoding="utf-8"))


def test_el_archivo_esta_al_dia_con_el_script():
    assert _curso() == so.construir(), "corre: python3 scripts/curso_so_harness.py"


def test_cumple_la_plantilla_de_teoria():
    curso = CursoImportado.model_validate(_curso())
    conceptos = [c for s in curso.secciones for c in s.teoria]
    assert len(conceptos) == 35
    for c in conceptos:
        assert c.en_una_frase and c.pasos and c.respuesta_modelo and c.ponte_a_prueba, c.id
        # diagrama de cajas y flechas en varios renglones, con los números de los pasos
        renglones = c.diagrama.splitlines()
        assert len(renglones) >= 3, c.id
        assert "1" in c.diagrama, c.id
        assert max(len(r) for r in renglones) <= 60, c.id
        if c.analogia:
            assert "↔" in c.analogia and "Se rompe" in c.analogia, c.id
    assert sum(1 for c in conceptos if c.analogia) >= 30


def test_las_preguntas_son_las_de_la_base_verificada():
    """El script solo agrega teoría: preguntas y respuestas quedan idénticas a la conversión."""
    base = json.loads(so.BASE.read_text(encoding="utf-8"))
    nuevo = _curso()
    preguntas = lambda c: [n["preguntas"] for s in c["secciones"] for n in s["niveles"]]  # noqa: E731
    assert preguntas(nuevo) == preguntas(base)
    assert sum(len(p) for p in preguntas(nuevo)) == 200


@pytest.fixture
def h(client, db):
    u = Usuario(correo="so@x.com", hash_contrasena="x", fecha_nacimiento=datetime(2000, 1, 1, tzinfo=UTC).date())
    db.add(u)
    db.commit()

    def usuario_test(request: Request) -> Usuario:
        return db.get(Usuario, request.headers["x-usuario"])

    app.dependency_overrides[usuario_actual] = usuario_test
    return {"x-usuario": u.id}


def test_se_importa_como_desde_la_pantalla(client, h):
    r = client.post("/api/cursos/importar", json=_curso(), headers=h)
    assert r.status_code == 201, r.text[:500]
    cid = r.json()["curso_id"]
    curso = client.get(f"/api/cursos/{cid}", headers=h).json()
    pregs = [p for s in curso["secciones"] for n in s["niveles"] for p in n["preguntas"]]
    assert len(pregs) == 200 and all(p["valida"] for p in pregs), [p["problemas"] for p in pregs if not p["valida"]][:3]
    teoria = client.get(f"/api/cursos/{cid}/teoria", headers=h).json()
    buddy = next(c for s in teoria["secciones"] for c in s["conceptos"] if c["id"] == "c-linux-buddy")
    assert "\n" in buddy["diagrama"] and buddy["niveles"]  # los renglones llegan tal cual
