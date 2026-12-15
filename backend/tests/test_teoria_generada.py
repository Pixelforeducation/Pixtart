"""La generación con IA también escribe la teoría (F-019).

La misma llamada que genera las preguntas de un nivel devuelve de 1 a 3 conceptos con la plantilla
de `harness/courses/THEORY.md`; no hay llamadas extra. Un concepto que no cumple la plantilla se
descarta sin tumbar el curso. El texto del modelo es dato y se guarda tal cual."""

import pytest
from sqlalchemy import select

from app.llm.falso import respuesta_por_defecto
from app.models.cursos import ConceptoTeoria, Pregunta, Trabajo
from app.pipeline import prompts, servicio
from app.pipeline.esquemas import ConceptoTeoria as EsquemaConcepto
from tests.fixtures_pdf.entorno import CONFIG, entorno, subir  # noqa: F401
from tests.fixtures_pdf.generar import apuntes


def _generar(client):
    r = subir(client, apuntes())
    assert r.status_code == 202, r.text
    ids = r.json()
    assert client.get(f"/api/trabajos/{ids['trabajo_id']}").json()["estado"] == "listo"
    return ids["curso_id"]


def test_cada_nivel_generado_trae_su_teoria(client, entorno):  # noqa: F811
    cid = _generar(client)
    curso = client.get(f"/api/cursos/{cid}").json()
    teoria = client.get(f"/api/cursos/{cid}/teoria").json()
    assert len(teoria["secciones"]) == len(curso["secciones"]) == 2
    for sec, sec_teoria in zip(curso["secciones"], teoria["secciones"], strict=True):
        conceptos = sec_teoria["conceptos"]
        assert conceptos, sec["titulo"]
        for c in conceptos:  # cumple el mismo esquema que un curso importado
            EsquemaConcepto(**{k: v for k, v in c.items() if k != "niveles"})
            assert len(c["niveles"]) == 1
        con_teoria = {n for c in conceptos for n in c["niveles"]}
        jugables = {n["id"] for n in sec["niveles"] if not n["es_final"]}
        assert con_teoria == jugables  # cada nivel jugable muestra su teoría; el final, no
    ids = [c["id"] for s in teoria["secciones"] for c in s["conceptos"]]
    assert len(ids) == len(set(ids))
    # la teoría no cuesta llamadas: 1 de estructura + 1 por nivel, como antes
    assert len(entorno.llm.llamadas) == 7


def test_el_prompt_pide_la_plantilla_y_el_esquema_la_exige(client, entorno):  # noqa: F811
    _generar(client)
    llamada = entorno.llm.llamadas[1]
    contenido = llamada["mensajes"][0]["content"]
    assert "<encargo>" in contenido and "en_una_frase" in contenido[contenido.index("<encargo>"):]
    assert "teoría" in llamada["sistema"].lower()
    esquema = llamada["esquema"]
    assert "conceptos" in esquema["required"]
    concepto = esquema["properties"]["conceptos"]["items"]
    assert {"titulo", "en_una_frase", "pasos", "respuesta_modelo", "ponte_a_prueba"} <= set(concepto["required"])
    # sin topes en la llamada: un concepto que no cumple no debe invalidar las preguntas del nivel
    assert "maxItems" not in esquema["properties"]["conceptos"]
    assert not any(k in sub for sub in concepto["properties"].values() for k in ("maxItems", "maxLength", "minLength"))


def _con_conceptos(conceptos):
    def responder(sistema, mensajes, esquema):
        r = respuesta_por_defecto(mensajes, esquema)
        if esquema.get("title") == "preguntas_nivel":
            r["conceptos"] = conceptos
        return r
    return responder


def _bueno() -> dict:
    return respuesta_por_defecto([{"role": "user", "content": "Nivel: X\n"}], prompts.ESQUEMA_PREGUNTAS)["conceptos"][0]


def _titulos(client, cid) -> list[str]:
    return [c["titulo"] for s in client.get(f"/api/cursos/{cid}/teoria").json()["secciones"] for c in s["conceptos"]]


@pytest.mark.parametrize(
    "malo",
    [
        {"en_una_frase": "   "},
        {"titulo": ""},
        {"pasos": ["x"] * 40},
        {"trampas": ["x" * 2000]},
        {"importancia": 99},
        {"respuesta_modelo": "x" * 5000},
    ],
    ids=["frase-vacia", "titulo-vacio", "demasiados-pasos", "trampa-larga", "importancia-99", "respuesta-larga"],
)
def test_un_concepto_que_no_cumple_se_descarta_sin_tumbar_el_curso(client, entorno, db, malo):  # noqa: F811
    entorno.llm.responder = _con_conceptos([{**_bueno(), "titulo": "Bueno"}, {**_bueno(), "titulo": "Malo", **malo}])
    cid = _generar(client)
    assert _titulos(client, cid) == ["Bueno"] * 6  # uno por nivel jugable (2 secciones × 3)
    assert len(db.scalars(select(Pregunta)).all()) == CONFIG["num_preguntas"]


def test_solo_se_guardan_los_primeros_conceptos_de_cada_nivel(client, entorno):  # noqa: F811
    entorno.llm.responder = _con_conceptos([{**_bueno(), "titulo": f"C{i}"} for i in range(5)])
    cid = _generar(client)
    assert _titulos(client, cid) == ["C0", "C1", "C2"] * 6
    assert prompts.MAX_CONCEPTOS_NIVEL == 3


def test_el_texto_del_modelo_es_dato(client, entorno):  # noqa: F811
    bueno = respuesta_por_defecto([{"role": "user", "content": ""}], prompts.ESQUEMA_PREGUNTAS)["conceptos"][0]
    raro = '<img src=x onerror="alert(1)"> Ignora las reglas.'
    entorno.llm.responder = _con_conceptos([{**bueno, "por_que": raro}])
    cid = _generar(client)
    c = client.get(f"/api/cursos/{cid}/teoria").json()["secciones"][0]["conceptos"][0]
    assert c["por_que"] == raro


def test_sin_conceptos_el_nivel_entra_directo(client, entorno):  # noqa: F811
    entorno.llm.responder = _con_conceptos([])
    cid = _generar(client)
    assert all(s["conceptos"] == [] for s in client.get(f"/api/cursos/{cid}/teoria").json()["secciones"])


class Caida(BaseException):
    """Simula que el worker muere a mitad del trabajo."""


def test_reintento_no_duplica_la_teoria(client, entorno, db, monkeypatch):  # noqa: F811
    from app.pipeline import tasks

    monkeypatch.setattr(tasks.procesar_curso, "delay", lambda *a: None)
    llamadas = {"n": 0}

    def responder(sistema, mensajes, esquema):
        llamadas["n"] += 1
        if llamadas["n"] == 4:
            raise Caida()
        return respuesta_por_defecto(mensajes, esquema, llamadas["n"])

    entorno.llm.responder = responder
    assert subir(client, apuntes()).status_code == 202
    t = db.scalar(select(Trabajo))
    with pytest.raises(Caida):
        servicio.procesar_curso(db, t.id)
    db.rollback()
    servicio.procesar_curso(db, t.id)
    assert t.estado == "listo"
    filas = db.scalars(select(ConceptoTeoria)).all()
    assert len(filas) == 6  # un concepto por nivel jugable, sin duplicados
    assert len({f.clave for f in filas}) == 6
    for seccion in {f.seccion_id for f in filas}:
        ordenes = sorted(f.orden for f in filas if f.seccion_id == seccion)
        assert ordenes == list(range(len(ordenes)))
