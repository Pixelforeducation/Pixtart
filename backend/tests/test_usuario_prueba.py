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
    assert len(cursos) == 1, "el curso de ejemplo para jugar"


def test_es_idempotente(client, db):
    up.preparar(db, CORREO, CLAVE)
    up.preparar(db, CORREO, "otra-contrasena-que-no-se-usa")
    e = _estado(client)  # la contraseña original sigue valiendo
    assert e["monedas"] == up.MONEDAS
    assert db.query(Curso).count() == 1


def test_sin_confirmar_no_escribe(capsys):
    assert up.main(["--correo", CORREO]) == 2
    assert "--confirmar" in capsys.readouterr().out
