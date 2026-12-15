"""Esquema del curso y cursos de ejemplo (harness/fixtures/cursos/).

- El esquema publicado para el LLM del estudiante coincide con los modelos del importador.
- Cada curso válido se importa, todas sus preguntas quedan válidas y su clave se califica correcta.
- Cada curso inválido falla como dice su campo `$espera`.
"""

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import pytest
from fastapi import Request

from app.auth.deps import usuario_actual
from app.game.correccion import Correccion, corregir
from app.game.tipos import Pregunta, TipoPregunta
from app.main import app
from app.models.cursos import Curso
from app.models.usuarios import Usuario
from app.pipeline.servicio import pregunta_a_dict, preguntas_del_curso

RAIZ = Path(__file__).resolve().parents[2]
CURSOS = RAIZ / "harness/fixtures/cursos"
sys.path.insert(0, str(RAIZ / "scripts"))
import generar_esquema  # noqa: E402

ABIERTOS = {TipoPregunta.OPEN, TipoPregunta.MATH_PROBLEM, TipoPregunta.PROOF}


def test_esquema_publicado_coincide_con_los_modelos():
    publicado = generar_esquema.DESTINO.read_text(encoding="utf-8")
    assert publicado == generar_esquema.esquema(), (
        "harness/schemas/curso-v1.schema.json está desactualizado: corre "
        "backend/.venv/bin/python scripts/generar_esquema.py"
    )


@pytest.fixture
def autor(client, db):
    u = Usuario(correo="autor@x.com", hash_contrasena="x", fecha_nacimiento=datetime(2000, 1, 1, tzinfo=UTC).date())
    db.add(u)
    db.commit()

    def usuario_test(request: Request) -> Usuario:
        return db.get(Usuario, request.headers["x-usuario"])

    app.dependency_overrides[usuario_actual] = usuario_test
    return {"x-usuario": u.id}


def _cargar(ruta: Path) -> tuple[dict, dict]:
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    return datos, datos.pop("$espera", {"estado": 201})


#: Cursos de ejemplo que se siembran en la app: deben pasar el mismo oráculo que los fixtures.
EJEMPLOS = [RAIZ / "backend/app/ejemplo/curso_sistemas_operativos.json"]


@pytest.mark.parametrize(
    "ruta", sorted((CURSOS / "validos").glob("*.json")) + EJEMPLOS, ids=lambda p: p.stem
)
def test_curso_valido_se_importa_y_su_clave_es_correcta(client, db, autor, ruta):
    datos, _ = _cargar(ruta)
    r = client.post("/api/cursos/importar", json=datos, headers=autor)
    assert r.status_code == 201, r.text
    preguntas = preguntas_del_curso(db.get(Curso, r.json()["curso_id"]))
    esperadas = sum(len(n["preguntas"]) for s in datos["secciones"] for n in s["niveles"])
    importadas = [p for p in preguntas if p.enunciado in {
        q["enunciado"] for s in datos["secciones"] for n in s["niveles"] for q in n["preguntas"]
    }]
    assert len(importadas) == esperadas
    # F-018: la teoría vuelve tal cual, en orden, con los niveles que la muestran.
    teoria = client.get(f"/api/cursos/{r.json()['curso_id']}/teoria", headers=autor).json()
    titulos_nivel = {}
    for sec_api in client.get(f"/api/cursos/{r.json()['curso_id']}", headers=autor).json()["secciones"]:
        for n in sec_api["niveles"]:
            titulos_nivel[str(n["id"])] = n["titulo"]
    for sec, sec_api in zip(datos["secciones"], teoria["secciones"], strict=True):
        assert [c["id"] for c in sec_api["conceptos"]] == [c["id"] for c in sec.get("teoria", [])]
        for c, c_api in zip(sec.get("teoria", []), sec_api["conceptos"], strict=True):
            for k, v in c.items():
                assert c_api[k] == v, (c["id"], k)
            assert sorted(titulos_nivel[str(n)] for n in c_api["niveles"]) == sorted(
                n["titulo"] for n in sec["niveles"] if c["id"] in n.get("conceptos", [])
            )
    for p in importadas:
        assert p.valida, (p.enunciado, p.problemas)
        modelo = Pregunta.desde_dict({**pregunta_a_dict(p), "id": p.id})
        if modelo.tipo not in ABIERTOS:
            clave = modelo.respuesta[0] if modelo.tipo in (TipoPregunta.FILL_TEXT, TipoPregunta.FILL_CODE) else modelo.respuesta
            assert corregir(modelo, clave) is Correccion.CORRECTA, p.enunciado


@pytest.mark.parametrize("ruta", sorted((CURSOS / "invalidos").glob("*.json")), ids=lambda p: p.stem)
def test_curso_invalido_falla_como_se_espera(client, db, autor, ruta):
    datos, espera = _cargar(ruta)
    r = client.post("/api/cursos/importar", json=datos, headers=autor)
    assert r.status_code == espera["estado"], r.text
    if "mensaje" in espera:  # el motivo le llega a quien importa, no solo el código
        assert espera["mensaje"] in r.text, r.text
    if "invalidas" in espera:
        por_enunciado = {p.enunciado: p for p in preguntas_del_curso(db.get(Curso, r.json()["curso_id"]))}
        for enunciado, problema in espera["invalidas"].items():
            p = por_enunciado[enunciado]
            assert not p.valida, enunciado
            assert problema in p.problemas, (enunciado, p.problemas)
