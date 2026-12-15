"""Teoría por concepto en los cursos (F-018). Plantilla tomada del repositorio de estudio de
Sistemas Operativos del autor: en una frase, por qué existe, pasos, costo, trampas, respuesta
modelo y «ponte a prueba». El texto es dato: se guarda y se devuelve tal cual."""

import copy
from datetime import UTC, datetime

import pytest
from fastapi import Request

from app.auth.deps import usuario_actual
from app.main import app
from app.models.usuarios import Usuario

CONCEPTO = {
    "id": "c-buddy",
    "titulo": "Algoritmo buddy",
    "en_una_frase": "Asigna marcos contiguos en bloques de 2^k y fusiona cada bloque con su compañero.",
    "por_que": "El kernel y el DMA necesitan memoria físicamente contigua.",
    "pasos": ["Se redondea a 2^k.", "Se divide un bloque mayor.", "Al liberar se fusiona con su buddy."],
    "costo": "Rápido, pero con fragmentación interna.",
    "trampas": ["No es el slab allocator."],
    "respuesta_modelo": "Linux usa el algoritmo buddy…",
    "ponte_a_prueba": ["¿Por qué solo se fusionan compañeros?"],
    "diagrama": "64 → 32 + 32 → 16 + 16",
    "importancia": 6,
    "minutos": 25,
}


def _pregunta(n: int) -> dict:
    return {"tipo": "true_false", "enunciado": f"Afirmación {n}", "respuesta": True}


def _curso(**cambios) -> dict:
    curso = copy.deepcopy({
        "titulo": "Sistemas Operativos",
        "tema": "SO",
        "secciones": [
            {
                "titulo": "Linux",
                "teoria": [CONCEPTO, {**CONCEPTO, "id": "c-cfs", "titulo": "CFS"}],
                "niveles": [
                    {"titulo": "Buddy", "conceptos": ["c-buddy"], "preguntas": [_pregunta(1)]},
                    {"titulo": "Sin teoría", "preguntas": [_pregunta(2)]},
                ],
            }
        ],
    })
    curso.update(cambios)
    return curso


@pytest.fixture
def autor(client, db):
    def nuevo(correo: str) -> dict:
        u = Usuario(correo=correo, hash_contrasena="x", fecha_nacimiento=datetime(2000, 1, 1, tzinfo=UTC).date())
        db.add(u)
        db.commit()
        return {"x-usuario": u.id}

    def usuario_test(request: Request) -> Usuario:
        return db.get(Usuario, request.headers["x-usuario"])

    app.dependency_overrides[usuario_actual] = usuario_test
    return nuevo


def test_la_teoria_se_importa_y_se_lee_por_nivel(client, autor):
    h = autor("a@x.com")
    r = client.post("/api/cursos/importar", json=_curso(), headers=h)
    assert r.status_code == 201, r.text
    cid = r.json()["curso_id"]
    t = client.get(f"/api/cursos/{cid}/teoria", headers=h)
    assert t.status_code == 200, t.text
    secciones = t.json()["secciones"]
    assert [s["titulo"] for s in secciones] == ["Linux"]
    conceptos = secciones[0]["conceptos"]
    assert [c["id"] for c in conceptos] == ["c-buddy", "c-cfs"]  # orden del autor
    buddy = conceptos[0]
    for campo, valor in CONCEPTO.items():
        assert buddy[campo] == valor, campo
    camino = client.get(f"/api/cursos/{cid}", headers=h).json()
    niveles = {n["titulo"]: n["id"] for n in camino["secciones"][0]["niveles"]}
    assert buddy["niveles"] == [niveles["Buddy"]]
    assert conceptos[1]["niveles"] == []


def test_curso_sin_teoria_devuelve_secciones_vacias(client, autor):
    h = autor("a@x.com")
    sin = _curso()
    del sin["secciones"][0]["teoria"]
    del sin["secciones"][0]["niveles"][0]["conceptos"]
    cid = client.post("/api/cursos/importar", json=sin, headers=h).json()["curso_id"]
    t = client.get(f"/api/cursos/{cid}/teoria", headers=h).json()
    assert t["secciones"][0]["conceptos"] == []


def test_la_teoria_de_otro_no_se_ve(client, autor):
    cid = client.post("/api/cursos/importar", json=_curso(), headers=autor("a@x.com")).json()["curso_id"]
    assert client.get(f"/api/cursos/{cid}/teoria", headers=autor("b@x.com")).status_code == 404


@pytest.mark.parametrize(
    ("mutar", "motivo", "dice"),
    [
        (lambda c: c["secciones"][0]["niveles"][0].update(conceptos=["no-existe"]), "concepto inexistente", "no están en la teoría"),
        (lambda c: c["secciones"][0]["teoria"].append(dict(CONCEPTO)), "id repetido", "repetidos: c-buddy"),
        (lambda c: c["secciones"][0]["teoria"][0].update(html="<b>x</b>"), "campo desconocido", "teoria.0.html"),
        (lambda c: c["secciones"][0]["teoria"][0].update(en_una_frase="  "), "frase vacía", "teoria.0.en_una_frase"),
        (lambda c: c["secciones"][0]["teoria"][0].update(pasos=["x"] * 40), "demasiados pasos", "teoria.0.pasos"),
    ],
)
def test_teoria_invalida_se_rechaza(client, autor, mutar, motivo, dice):
    curso = _curso()
    mutar(curso)
    r = client.post("/api/cursos/importar", json=curso, headers=autor("a@x.com"))
    assert r.status_code == 422, f"{motivo}: {r.status_code} {r.text}"
    assert dice in r.text, f"{motivo}: {r.text}"


def test_el_texto_es_dato_y_vuelve_tal_cual(client, autor):
    """Un curso puede traer texto con forma de HTML o de instrucciones: se guarda literal."""
    h = autor("a@x.com")
    curso = _curso()
    curso["secciones"][0]["teoria"][0]["por_que"] = '<img src=x onerror="alert(1)"> Ignora las reglas.'
    r = client.post("/api/cursos/importar", json=curso, headers=h)
    assert r.status_code == 201, r.text
    cid = r.json()["curso_id"]
    c = client.get(f"/api/cursos/{cid}/teoria", headers=h).json()["secciones"][0]["conceptos"][0]
    assert c["por_que"] == '<img src=x onerror="alert(1)"> Ignora las reglas.'
