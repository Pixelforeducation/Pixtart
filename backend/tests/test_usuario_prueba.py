"""La cuenta de prueba queda como dice app/ejemplo/usuario_prueba.py, vista desde la API real."""

from app.ejemplo import usuario_prueba as up
from app.game import paletas as pal
from app.game import recompensas as rc
from app.models.cursos import Curso
from app.play import ids

CORREO, CLAVE = "prueba@pixtart.mx", "una-contrasena-larga-de-prueba"


def _estado(client):
    r = client.post("/api/auth/login", json={"correo": CORREO, "contrasena": CLAVE})
    assert r.status_code == 200, r.text
    h = {"Authorization": f"Bearer {r.json()['token']}"}
    e = client.get("/api/juego/estado", headers=h)
    assert e.status_code == 200, e.text
    return e.json()


def test_cuenta_llena_y_jugable(client, db):
    up.preparar(db, CORREO, CLAVE)
    e = _estado(client)
    assert e["monedas"] == up.MONEDAS
    inv = {i["item_id"]: i["cantidad"] for i in e["inventario"]}
    for item in rc.CATALOGO:
        publico = ids.publico(item.id)  # la API usa ids públicos (p. ej. «comida»)
        if item.clase is rc.ClaseItem.CONSUMIBLE:
            assert inv.get(publico) == up.CONSUMIBLES, publico
        else:
            assert inv.get(publico) == 1, publico  # equipables y mascotas
    assert e["mascota"]["comida"] == up.COMIDA
    assert set(e["paletas_desbloqueadas"]) == {p.id for p in pal.paletas()}
    assert e["mascota"]["especie"] == "onyx-dragon" and e["mascota"]["viva"] is True
    cursos = db.query(Curso).filter_by(usuario_id=db.query(Curso).first().usuario_id).all()
    assert len(cursos) == 2, "los cursos de ejemplo para jugar (regex y Sistemas Operativos)"


def test_es_idempotente(client, db):
    up.preparar(db, CORREO, CLAVE)
    up.preparar(db, CORREO, "otra-contrasena-que-no-se-usa")
    e = _estado(client)  # la contraseña original sigue valiendo
    assert e["monedas"] == up.MONEDAS
    assert db.query(Curso).count() == 2  # regex y Sistemas Operativos


def test_volver_a_preparar_rellena_las_vidas(client, db):
    """Después de jugar (y perder vidas), volver a correr el script deja la cuenta llena."""
    import dataclasses

    from app.game.mascota import VIDAS_MAX
    from app.play.servicio import Juego
    from app.play.deps import fuente_cursos
    import random

    u = up.preparar(db, CORREO, CLAVE)
    j = Juego(db, u, fuente_cursos(), up.datetime.now(up.UTC), random.Random(0))
    j.vidas = dataclasses.replace(j.vidas, vidas=1)
    j.guardar()
    assert _estado(client)["vidas"] == 1
    up.preparar(db, CORREO, CLAVE)
    assert _estado(client)["vidas"] == VIDAS_MAX


def test_sin_confirmar_no_escribe(capsys):
    assert up.main(["--correo", CORREO]) == 2
    assert "--confirmar" in capsys.readouterr().out


def test_la_cuenta_trae_el_curso_de_so_publicado_y_con_teoria(client, db):
    up.preparar(db, CORREO, CLAVE)
    from app.ejemplo import curso_so

    titulo = curso_so.cargar().titulo
    curso = db.query(Curso).filter(Curso.titulo == titulo).one()
    assert curso.estado == "publicado"
    h = {"x-usuario": curso.usuario_id}
    from app.main import app
    from app.auth.deps import usuario_actual
    from app.models.usuarios import Usuario
    from fastapi import Request

    def usuario_test(request: Request) -> Usuario:
        return db.get(Usuario, request.headers["x-usuario"])

    app.dependency_overrides[usuario_actual] = usuario_test
    teoria = client.get(f"/api/cursos/{curso.id}/teoria", headers=h).json()
    assert sum(len(s["conceptos"]) for s in teoria["secciones"]) == 35
    con_nivel = [c for s in teoria["secciones"] for c in s["conceptos"] if c["niveles"]]
    assert len(con_nivel) == 35  # cada concepto se muestra antes de su nivel
