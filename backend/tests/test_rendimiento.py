"""BUG-014: cada consulta a la base cuesta una ida y vuelta (338 ms contra Neon en Sydney, medido
el 2026-12-14), y el jugador espera la suma. Estas pruebas fijan un tope de consultas por ruta
para que no vuelva a crecer sin que se note. Si una ruta necesita más, se sube el tope a propósito
y se explica aquí por qué."""

import random
from contextlib import contextmanager
from datetime import UTC, datetime

import pytest
from fastapi import Request
from sqlalchemy import event

from app.auth.deps import usuario_actual
from app.ejemplo.curso_regex import crear_curso
from app.main import app
from app.models.usuarios import Usuario
from app.play import deps

T0 = datetime(2026, 12, 14, 15, 0, tzinfo=UTC)

#: Tope de consultas SQL por petición (medido con el curso de ejemplo).
#: Antes del arreglo: camino 9, iniciar 24, mostrar 4, responder 19.
TOPES = {"camino": 8, "iniciar": 17, "mostrar": 4, "responder": 12}


@pytest.fixture
def jugador(client, db):
    u = Usuario(correo="rendimiento@x.com", hash_contrasena="x", fecha_nacimiento=T0.date())
    db.add(u)
    db.commit()

    def usuario_test(request: Request) -> Usuario:
        return db.get(Usuario, request.headers["x-usuario"])

    app.dependency_overrides[usuario_actual] = usuario_test
    app.dependency_overrides[deps.ahora] = lambda: T0
    app.dependency_overrides[deps.rng] = lambda: random.Random(7)
    return {"u": u, "h": {"x-usuario": u.id}}


@contextmanager
def contar(db):
    n = {"q": 0}

    def uno(_conn, _cur, sql, *_a, **_k):
        n["q"] += 1
        n.setdefault("sql", []).append(" ".join(sql.split())[:90])

    motor = db.get_bind()
    event.listen(motor, "before_cursor_execute", uno)
    try:
        yield n
    finally:
        event.remove(motor, "before_cursor_execute", uno)


def test_bug_014_consultas_por_ruta_de_juego(client, db, jugador):
    curso = crear_curso(db, jugador["u"].id)
    h = jugador["h"]
    medidas = {}
    db.expire_all()  # que nada venga de la caché de la sesión: como en una petición real
    with contar(db) as n:
        cam = client.get(f"/api/juego/cursos/{curso.id}/camino", headers=h).json()
    medidas["camino"] = n["q"]
    nivel = next(x["id"] for s in cam["secciones"] for x in s["niveles"] if x["estado"] == "actual")
    db.expire_all()
    with contar(db) as n:
        ini = client.post(f"/api/juego/niveles/{nivel}/iniciar", headers=h).json()
    medidas["iniciar"] = n["q"]
    iid, p = ini["intento_id"], ini["preguntas"][0]["id"]
    db.expire_all()
    with contar(db) as n:
        client.post(f"/api/juego/intentos/{iid}/mostrar", headers=h, json={"pregunta_id": p})
    medidas["mostrar"] = n["q"]
    db.expire_all()
    with contar(db) as n:
        r = client.post(f"/api/juego/intentos/{iid}/responder", headers=h,
                        json={"pregunta_id": p, "respuesta": 0, "tiempo_ms": 1000})
    assert r.status_code == 200, r.text
    medidas["responder"] = n["q"]
    sql_responder = n.get("sql", [])
    excedidas = {k: (v, TOPES[k]) for k, v in medidas.items() if v > TOPES[k]}
    assert not excedidas, f"consultas (medidas, tope): {excedidas}; responder: {sql_responder}"


def test_bug_015_el_reloj_del_servidor_se_toma_al_llegar_la_peticion(client, db, jugador):
    """Lo lento de la petición (base de datos lejana) no se le cobra al jugador: la hora que cuenta
    es la de llegada, no la de después de buscar al usuario y su partida."""
    import time
    from datetime import timedelta

    from app.models.juego import IntentoNivel

    curso = crear_curso(db, jugador["u"].id)
    h = jugador["h"]
    cam = client.get(f"/api/juego/cursos/{curso.id}/camino", headers=h).json()
    nivel = next(x["id"] for s in cam["secciones"] for x in s["niveles"] if x["estado"] == "actual")
    ini = client.post(f"/api/juego/niveles/{nivel}/iniciar", headers=h).json()
    iid, p = ini["intento_id"], ini["preguntas"][0]["id"]

    def usuario_lento(request: Request) -> Usuario:
        time.sleep(0.6)  # como una consulta a una base lejana
        return db.get(Usuario, request.headers["x-usuario"])

    app.dependency_overrides[usuario_actual] = usuario_lento
    del app.dependency_overrides[deps.ahora]  # reloj real
    llegada = datetime.now(UTC)
    r = client.post(f"/api/juego/intentos/{iid}/mostrar", headers=h, json={"pregunta_id": p})
    assert r.status_code == 204, r.text
    it = db.get(IntentoNivel, iid)
    db.refresh(it)
    desde = it.reloj_desde if it.reloj_desde.tzinfo else it.reloj_desde.replace(tzinfo=UTC)
    assert desde - llegada < timedelta(seconds=0.3), desde - llegada
