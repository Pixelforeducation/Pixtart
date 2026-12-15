"""Oráculo de corrección: una respuesta correcta nunca se califica como incorrecta.

Ver `harness/quality/TEST-STRATEGY.md` (regla O1) y `harness/quality/BUG-REGISTRY.md`.

- Ida y vuelta: cada pregunta del curso de ejemplo, ya barajada como se guarda, respondida con
  su propia clave, es CORRECTA; y cada opción distinta de la clave es INCORRECTA.
- De punta a punta: el mismo curso, jugado por la API real con la clave guardada en la base,
  recibe `correcta: true` en todas las preguntas de todos los niveles.
- Los bugs confirmados quedan como `xfail(strict=True)`: el test pasa a fallar cuando alguien
  arregla el bug sin actualizar el registro.
"""

import random
from datetime import UTC, datetime

import pytest
from fastapi import Request

from app.auth.deps import usuario_actual
from app.ejemplo.curso_regex import CURSO, FINALES, crear_curso
from app.game.correccion import Correccion, corregir
from app.game.tipos import TIPOS_ABIERTOS, Pregunta, TipoPregunta
from app.main import app
from app.models.cursos import Pregunta as PreguntaDB
from app.models.usuarios import Usuario
from app.pipeline.barajado import barajar
from app.play import deps

T0 = datetime(2026, 12, 14, 15, 0, tzinfo=UTC)
T = TipoPregunta


def _originales() -> list[dict]:
    """Preguntas tal como las escribió el autor, ANTES de barajar: la fuente independiente."""
    todas = [d for _, niveles in CURSO for _, _, ps in niveles for d in ps]
    return todas + [d for _, ps in FINALES for d in ps]


def _preguntas_ejemplo() -> list[dict]:
    return [barajar(d) for d in _originales()]


ORIGINAL_POR_ENUNCIADO = {d["enunciado"]: d for d in _originales()}


def _texto_correcto(d: dict):
    """Lo que el autor quiso que fuera correcto, en texto (no en índices)."""
    if d["tipo"] == "multiple_choice":
        return d["opciones"][d["respuesta"]]
    if d["tipo"] == "ordering":
        return [d["opciones"][i] for i in d["respuesta"]]
    return d["respuesta"]


def _respuesta_humana(tipo: str, enunciado: str, opciones: list[str] | None):
    """Responde como una persona: busca en las opciones que VE el texto correcto del autor."""
    correcto = _texto_correcto(ORIGINAL_POR_ENUNCIADO[enunciado])
    if tipo == "multiple_choice":
        return opciones.index(correcto)
    if tipo == "ordering":
        return [opciones.index(t) for t in correcto]
    if tipo in ("fill_text", "fill_code"):
        return correcto[0]
    return correcto


def _modelo(d: dict) -> Pregunta:
    return Pregunta(
        id="x",
        tipo=T(d["tipo"]),
        enunciado=d["enunciado"],
        respuesta=d["respuesta"],
        opciones=tuple(d.get("opciones") or ()),
        tolerancia=d.get("tolerancia"),
    )


CERRADAS = [d for d in _preguntas_ejemplo() if T(d["tipo"]) not in TIPOS_ABIERTOS]


def test_el_curso_de_ejemplo_cubre_todos_los_tipos_cerrados():
    cubiertos = {T(d["tipo"]) for d in CERRADAS}
    assert cubiertos == {T(t) for t in T if T(t) not in TIPOS_ABIERTOS}


def test_los_enunciados_del_ejemplo_son_unicos():
    assert len(ORIGINAL_POR_ENUNCIADO) == len(_originales())


@pytest.mark.parametrize("d", _originales(), ids=lambda d: d["enunciado"][:40])
def test_barajar_conserva_lo_que_es_correcto(d):
    b = barajar(d)
    assert _texto_correcto(b) == _texto_correcto(d)
    assert sorted(b.get("opciones") or []) == sorted(d.get("opciones") or [])


@pytest.mark.parametrize("d", CERRADAS, ids=lambda d: d["enunciado"][:40])
def test_la_respuesta_humana_se_califica_correcta(d):
    p = _modelo(d)
    humana = _respuesta_humana(d["tipo"], d["enunciado"], d.get("opciones"))
    assert corregir(p, humana) is Correccion.CORRECTA


@pytest.mark.parametrize("d", CERRADAS, ids=lambda d: d["enunciado"][:40])
def test_la_clave_guardada_se_califica_correcta(d):
    p = _modelo(d)
    if p.tipo in (T.FILL_TEXT, T.FILL_CODE):
        for aceptada in d["respuesta"]:  # cada variante aceptada, no solo la primera
            assert corregir(p, aceptada) is Correccion.CORRECTA, aceptada
            assert corregir(p, f"  {aceptada} ") is Correccion.CORRECTA  # espacios de sobra
    else:
        assert corregir(p, d["respuesta"]) is Correccion.CORRECTA


@pytest.mark.parametrize("d", CERRADAS, ids=lambda d: d["enunciado"][:40])
def test_una_respuesta_distinta_de_la_clave_es_incorrecta(d):
    p = _modelo(d)
    if p.tipo is T.MULTIPLE_CHOICE:
        for i in range(len(p.opciones)):
            if i != p.respuesta:
                assert corregir(p, i) is Correccion.INCORRECTA
    elif p.tipo is T.TRUE_FALSE:
        assert corregir(p, not p.respuesta) is Correccion.INCORRECTA
    elif p.tipo is T.ORDERING:
        invertida = list(reversed(p.respuesta))
        if invertida != list(p.respuesta):
            assert corregir(p, invertida) is Correccion.INCORRECTA
    elif p.tipo is T.NUMERIC:
        fuera = float(p.respuesta) + float(p.tolerancia or 0) + 1
        assert corregir(p, fuera) is Correccion.INCORRECTA
    else:
        assert corregir(p, "respuesta-que-no-existe-123") is Correccion.INCORRECTA


@pytest.mark.parametrize(
    ("valor", "escrito"),
    [(3.5, "3.5"), (3.5, "3,5"), (3.5, " 3.5 "), (-2, "-2"), (1000, 1000), (0.3, 0.1 + 0.2)],
)
def test_numerica_acepta_formas_equivalentes(valor, escrito):
    p = Pregunta(id="n", tipo=T.NUMERIC, enunciado="e", respuesta=valor)
    assert corregir(p, escrito) is Correccion.CORRECTA


def test_texto_tolera_nfd_nbsp_y_mayusculas():
    p = Pregunta(id="t", tipo=T.FILL_TEXT, enunciado="e", respuesta=["París"])
    for escrito in ["parís", "París ", "PARÍS"]:
        assert corregir(p, escrito) is Correccion.CORRECTA, repr(escrito)


# ---- Bugs arreglados (BUG-REGISTRY, «Arreglados»): quedan como pruebas de regresión. ----


def test_bug_004_menos_tipografico():
    p = Pregunta(id="n", tipo=T.NUMERIC, enunciado="e", respuesta=-2)
    assert corregir(p, "\u22122") is Correccion.CORRECTA


def test_bug_003_caracter_invisible():
    p = Pregunta(id="t", tipo=T.FILL_TEXT, enunciado="e", respuesta=["París"])
    assert corregir(p, "Par\u200bís") is Correccion.CORRECTA


def test_bug_003_apostrofo_tipografico():
    p = Pregunta(id="t", tipo=T.FILL_TEXT, enunciado="e", respuesta=["it's"])
    assert corregir(p, "it\u2019s") is Correccion.CORRECTA


# ---- De punta a punta por la API ----


@pytest.fixture
def jugador(client, db):
    u = Usuario(correo="oraculo@x.com", hash_contrasena="x", fecha_nacimiento=T0.date())
    db.add(u)
    db.commit()

    def usuario_test(request: Request) -> Usuario:
        return db.get(Usuario, request.headers["x-usuario"])

    app.dependency_overrides[usuario_actual] = usuario_test
    app.dependency_overrides[deps.ahora] = lambda: T0
    app.dependency_overrides[deps.rng] = lambda: random.Random(7)
    return {"u": u, "h": {"x-usuario": u.id}}


def test_jugar_todo_el_curso_con_la_clave_siempre_es_correcto(client, db, jugador):
    curso = crear_curso(db, jugador["u"].id)
    h = jugador["h"]
    respondidas = 0
    for _ in range(200):  # cota: cada vuelta completa al menos un nivel
        camino = client.get(f"/api/juego/cursos/{curso.id}/camino", headers=h)
        assert camino.status_code == 200, camino.text
        pendientes = [
            n
            for s in camino.json()["secciones"]
            for n in s["niveles"]
            if n["tipo"] != "cofre" and n["estado"] in ("actual", "disponible")
        ]
        if not pendientes:
            break
        nivel = pendientes[0]
        ini = client.post(f"/api/juego/niveles/{nivel['id']}/iniciar", headers=h)
        assert ini.status_code == 200, ini.text
        ini = ini.json()
        for servida in ini["preguntas"]:
            guardada = db.get(PreguntaDB, servida["id"])
            assert servida.get("opciones") == guardada.opciones  # lo que ve el jugador
            if guardada.tipo in {str(t) for t in TIPOS_ABIERTOS}:
                respuesta = {"autoevaluacion": True}
            else:  # independiente de la clave guardada: texto del autor, opciones servidas
                respuesta = _respuesta_humana(
                    guardada.tipo, servida["enunciado"], servida.get("opciones")
                )
            r = client.post(
                f"/api/juego/intentos/{ini['intento_id']}/responder",
                json={"pregunta_id": servida["id"], "respuesta": respuesta, "tiempo_ms": 1000},
                headers=h,
            )
            assert r.status_code == 200, r.text
            assert r.json()["correcta"] is True, (guardada.tipo, guardada.enunciado)
            respondidas += 1
        fin = client.post(f"/api/juego/intentos/{ini['intento_id']}/terminar", headers=h)
        assert fin.status_code == 200, fin.text
    else:
        pytest.fail("el camino no terminó: algún nivel no se completa")
    assert respondidas >= len(CERRADAS)


def _primer_nivel(client, db, jugador):
    curso = crear_curso(db, jugador["u"].id)
    camino = client.get(f"/api/juego/cursos/{curso.id}/camino", headers=jugador["h"]).json()
    nivel = next(n for s in camino["secciones"] for n in s["niveles"] if n["estado"] == "actual")
    ini = client.post(f"/api/juego/niveles/{nivel['id']}/iniciar", headers=jugador["h"]).json()
    servida = next(
        q for q in ini["preguntas"]
        if db.get(PreguntaDB, q["id"]).tipo not in {str(t) for t in TIPOS_ABIERTOS}
    )
    bien = _respuesta_humana(db.get(PreguntaDB, servida["id"]).tipo, servida["enunciado"], servida.get("opciones"))
    return ini["intento_id"], servida["id"], bien


def test_bug_006_respuesta_repetida_devuelve_el_mismo_veredicto(client, db, jugador):
    """Doble envío (clic + Enter, o clic justo al agotarse el tiempo): el segundo POST no debe
    convertirse en un error rojo junto al acierto ni cobrar dos veces."""
    intento, pid, bien = _primer_nivel(client, db, jugador)
    url = f"/api/juego/intentos/{intento}/responder"
    cuerpo = {"pregunta_id": pid, "respuesta": bien, "tiempo_ms": 1000}
    r1 = client.post(url, json=cuerpo, headers=jugador["h"])
    r2 = client.post(url, json=cuerpo, headers=jugador["h"])
    assert r1.status_code == 200 and r1.json()["correcta"] is True, r1.text
    assert r2.status_code == 200, r2.text
    assert r2.json()["correcta"] is True
    assert r2.json()["repetida"] is True
    assert r2.json()["xp_ganada"] == r1.json()["xp_ganada"]
    assert r2.json()["vidas"] == r1.json()["vidas"]


def test_bug_006_la_primera_respuesta_manda(client, db, jugador):
    """Si el segundo envío trae otra respuesta (p. ej. `null` del temporizador), cuenta la primera."""
    intento, pid, bien = _primer_nivel(client, db, jugador)
    url = f"/api/juego/intentos/{intento}/responder"
    client.post(url, json={"pregunta_id": pid, "respuesta": bien, "tiempo_ms": 1000}, headers=jugador["h"])
    r2 = client.post(url, json={"pregunta_id": pid, "respuesta": None, "tiempo_ms": 30000}, headers=jugador["h"])
    assert r2.status_code == 200, r2.text
    assert r2.json()["correcta"] is True


def test_bug_008_iniciar_dos_veces_a_la_vez_no_da_500(client, db, jugador, monkeypatch):
    """React StrictMode (o dos toques) manda dos `iniciar` simultáneos. Los dos leen «no hay
    partida en curso»; el segundo chocaba al crear las mismas tarjetas (UNIQUE) y respondía 500,
    que la UI mostraba como error rojo aunque la partida sí se creó. Se simula que la segunda
    petición leyó antes de que la primera guardara."""
    from app.play.servicio import Juego

    curso = crear_curso(db, jugador["u"].id)
    camino = client.get(f"/api/juego/cursos/{curso.id}/camino", headers=jugador["h"]).json()
    nivel = next(n for s in camino["secciones"] for n in s["niveles"] if n["estado"] == "actual")
    url = f"/api/juego/niveles/{nivel['id']}/iniciar"
    r1 = client.post(url, headers=jugador["h"])
    assert r1.status_code == 200, r1.text

    viejo_intentos, viejo_tarjetas = Juego._intentos_nivel, Juego._tarjetas
    vista_vieja = {"intentos": 1, "tarjetas": 1}

    def intentos_viejos(self, nivel_id, estado):
        if estado == "en_curso" and vista_vieja["intentos"]:
            vista_vieja["intentos"] -= 1
            return []
        return viejo_intentos(self, nivel_id, estado)

    def tarjetas_viejas(self, curso_id):
        if vista_vieja["tarjetas"]:
            vista_vieja["tarjetas"] -= 1
            return {}
        return viejo_tarjetas(self, curso_id)

    monkeypatch.setattr(Juego, "_intentos_nivel", intentos_viejos)
    monkeypatch.setattr(Juego, "_tarjetas", tarjetas_viejas)
    r2 = client.post(url, headers=jugador["h"])
    assert r2.status_code == 200, r2.text
    assert r2.json()["intento_id"] == r1.json()["intento_id"]


def _respuesta_de(db, servida):
    guardada = db.get(PreguntaDB, servida["id"])
    if guardada.tipo in {str(t) for t in TIPOS_ABIERTOS}:
        return {"autoevaluacion": True}
    return _respuesta_humana(guardada.tipo, servida["enunciado"], servida.get("opciones"))


def test_bug_010_leer_la_explicacion_no_agota_el_tiempo_de_la_siguiente(client, db, jugador):
    """El jugador responde la 1, se queda leyendo la explicación 2 minutos, pasa a la 2 y la
    responde bien en 3 s. Debe ser correcta: el tiempo de la 2 empieza cuando se muestra."""
    from datetime import timedelta

    curso = crear_curso(db, jugador["u"].id)
    camino = client.get(f"/api/juego/cursos/{curso.id}/camino", headers=jugador["h"]).json()
    nivel = next(n for s in camino["secciones"] for n in s["niveles"] if n["estado"] == "actual")
    ini = client.post(f"/api/juego/niveles/{nivel['id']}/iniciar", headers=jugador["h"]).json()
    url = f"/api/juego/intentos/{ini['intento_id']}"
    p1, p2 = ini["preguntas"][0], ini["preguntas"][1]
    r1 = client.post(f"{url}/responder", headers=jugador["h"], json={
        "pregunta_id": p1["id"], "respuesta": _respuesta_de(db, p1), "tiempo_ms": 2000})
    assert r1.json()["correcta"] is True
    lectura = T0 + timedelta(minutes=2)  # leyendo la explicación de la 1
    app.dependency_overrides[deps.ahora] = lambda: lectura
    m = client.post(f"{url}/mostrar", headers=jugador["h"], json={"pregunta_id": p2["id"]})
    assert m.status_code == 204, m.text
    app.dependency_overrides[deps.ahora] = lambda: lectura + timedelta(seconds=3)
    r2 = client.post(f"{url}/responder", headers=jugador["h"], json={
        "pregunta_id": p2["id"], "respuesta": _respuesta_de(db, p2), "tiempo_ms": 3000})
    assert r2.json()["correcta"] is True, r2.json()


def test_bug_010_sin_mostrar_el_servidor_sigue_poniendo_limite(client, db, jugador):
    """El arreglo no abre una trampa: quien nunca avisa «mostrar» y tarda de verdad, agota."""
    from datetime import timedelta

    curso = crear_curso(db, jugador["u"].id)
    camino = client.get(f"/api/juego/cursos/{curso.id}/camino", headers=jugador["h"]).json()
    nivel = next(n for s in camino["secciones"] for n in s["niveles"] if n["estado"] == "actual")
    ini = client.post(f"/api/juego/niveles/{nivel['id']}/iniciar", headers=jugador["h"]).json()
    p1 = ini["preguntas"][0]
    app.dependency_overrides[deps.ahora] = lambda: T0 + timedelta(minutes=10)
    r = client.post(f"/api/juego/intentos/{ini['intento_id']}/responder", headers=jugador["h"],
                    json={"pregunta_id": p1["id"], "respuesta": _respuesta_de(db, p1), "tiempo_ms": 1000})
    assert r.json()["correcta"] is False


def test_bug_010_mostrar_solo_reinicia_una_vez(client, db, jugador):
    """Llamar «mostrar» muchas veces no da tiempo infinito."""
    from datetime import timedelta

    curso = crear_curso(db, jugador["u"].id)
    camino = client.get(f"/api/juego/cursos/{curso.id}/camino", headers=jugador["h"]).json()
    nivel = next(n for s in camino["secciones"] for n in s["niveles"] if n["estado"] == "actual")
    ini = client.post(f"/api/juego/niveles/{nivel['id']}/iniciar", headers=jugador["h"]).json()
    url = f"/api/juego/intentos/{ini['intento_id']}"
    p1 = ini["preguntas"][0]
    client.post(f"{url}/mostrar", headers=jugador["h"], json={"pregunta_id": p1["id"]})
    app.dependency_overrides[deps.ahora] = lambda: T0 + timedelta(minutes=10)
    client.post(f"{url}/mostrar", headers=jugador["h"], json={"pregunta_id": p1["id"]})
    r = client.post(f"{url}/responder", headers=jugador["h"],
                    json={"pregunta_id": p1["id"], "respuesta": _respuesta_de(db, p1), "tiempo_ms": 1000})
    assert r.json()["correcta"] is False


def test_bug_011_clic_en_el_ultimo_instante_cuenta(client, db, jugador):
    """El navegador mide unos ms de más (render, red). Un clic con la barra aún en pie llega
    como 30.4 s en una pregunta de 30 s: no debe salir «tiempo agotado». Pasado el margen, sí."""
    curso = crear_curso(db, jugador["u"].id)
    camino = client.get(f"/api/juego/cursos/{curso.id}/camino", headers=jugador["h"]).json()
    nivel = next(n for s in camino["secciones"] for n in s["niveles"] if n["estado"] == "actual")
    ini = client.post(f"/api/juego/niveles/{nivel['id']}/iniciar", headers=jugador["h"]).json()
    url = f"/api/juego/intentos/{ini['intento_id']}/responder"
    p1, p2 = ini["preguntas"][0], ini["preguntas"][1]
    justo = p1["tiempo_s"] * 1000 + 400
    r1 = client.post(url, headers=jugador["h"], json={
        "pregunta_id": p1["id"], "respuesta": _respuesta_de(db, p1), "tiempo_ms": justo})
    assert r1.json()["correcta"] is True, r1.json()
    tarde = p2["tiempo_s"] * 1000 + 5000
    r2 = client.post(url, headers=jugador["h"], json={
        "pregunta_id": p2["id"], "respuesta": _respuesta_de(db, p2), "tiempo_ms": tarde})
    assert r2.json()["correcta"] is False


def test_bug_012_la_respuesta_dice_si_fue_por_tiempo(client, db, jugador):
    """Si una respuesta correcta llega tarde, el jugador debe leer «se acabó el tiempo», no
    «incorrecto» junto a su opción marcada como la correcta. El servidor lo dice explícitamente."""
    from datetime import timedelta

    curso = crear_curso(db, jugador["u"].id)
    camino = client.get(f"/api/juego/cursos/{curso.id}/camino", headers=jugador["h"]).json()
    nivel = next(n for s in camino["secciones"] for n in s["niveles"] if n["estado"] == "actual")
    ini = client.post(f"/api/juego/niveles/{nivel['id']}/iniciar", headers=jugador["h"]).json()
    url = f"/api/juego/intentos/{ini['intento_id']}/responder"
    p1, p2 = ini["preguntas"][0], ini["preguntas"][1]
    r1 = client.post(url, headers=jugador["h"], json={
        "pregunta_id": p1["id"], "respuesta": _respuesta_de(db, p1), "tiempo_ms": 1000}).json()
    assert r1["correcta"] is True and r1["tiempo_agotado"] is False
    app.dependency_overrides[deps.ahora] = lambda: T0 + timedelta(minutes=10)
    r2 = client.post(url, headers=jugador["h"], json={
        "pregunta_id": p2["id"], "respuesta": _respuesta_de(db, p2), "tiempo_ms": 1000}).json()
    assert r2["correcta"] is False and r2["tiempo_agotado"] is True
    otra = client.post(url, headers=jugador["h"], json={
        "pregunta_id": p2["id"], "respuesta": _respuesta_de(db, p2), "tiempo_ms": 1000}).json()
    assert otra["repetida"] is True and otra["tiempo_agotado"] is True
