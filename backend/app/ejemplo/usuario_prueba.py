"""Cuenta de prueba «llena»: muchas monedas, todos los objetos y mascotas, paletas desbloqueadas y
el curso de ejemplo de regex. Solo para probar la app; nunca la uses como cuenta real.

Idempotente: si la cuenta existe, solo la vuelve a llenar (no duplica nada ni borra progreso de
cursos). Usa el registro y el servicio de juego reales, así el estado queda válido.

    cd backend && .venv/bin/python -m app.ejemplo.usuario_prueba --correo prueba@pixtart.mx --confirmar

La contraseña sale de la variable PIXTART_PRUEBA_CONTRASENA o se genera y se imprime una vez.
"""

from __future__ import annotations

import argparse
import dataclasses
import os
import random
import secrets
import sys
from datetime import UTC, date, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import service as auth
from app.ejemplo import curso_regex, curso_so
from app.game import paletas as pal
from app.game import recompensas as rc
from app.game.mascota import Mascota, VIDAS_MAX
from app.models.usuarios import Usuario
from app.play import serial
from app.play.deps import fuente_cursos
from app.play.servicio import Juego

MONEDAS = 100_000
CONSUMIBLES = 99
COMIDA = 999
XP_TEMA = 100_000
XP_MASCOTA = 100_000
MASCOTA_ACTIVA = "mascota_nox"


def preparar(
    db: Session, correo: str, contrasena: str, ahora: datetime | None = None
) -> Usuario:
    ahora = ahora or datetime.now(UTC)
    correo = auth.normalizar_correo(correo)
    usuario = db.scalar(select(Usuario).where(Usuario.correo == correo))
    if usuario is None:
        usuario = auth.registrar(
            db, correo, contrasena, date(1995, 1, 1), "America/Mexico_City", ahora.date()
        )

    j = Juego(db, usuario, fuente_cursos(), ahora, random.Random(0))
    consumibles = [i for i in rc.CATALOGO if i.clase is rc.ClaseItem.CONSUMIBLE]
    mascotas = [i for i in rc.CATALOGO if i.clase is rc.ClaseItem.MASCOTA]
    equipables = [
        i for i in rc.CATALOGO
        if i.clase not in (rc.ClaseItem.CONSUMIBLE, rc.ClaseItem.MASCOTA)
    ]

    j.fila.monedas = MONEDAS
    j.inventario = {
        **{i.id: CONSUMIBLES for i in consumibles},
        **{i.id: 1 for i in equipables},
    }
    j.mascotas = [m.id for m in mascotas]
    umbral_max = max(p.xp_color_min for p in pal.paletas())
    j.progreso = dataclasses.replace(
        j.progreso,
        xp_color=max(j.progreso.xp_color, umbral_max),
        escudos=max(j.progreso.escudos, 2),
        xp_total_por_tema={
            **dict(j.progreso.xp_total_por_tema), curso_regex.TEMA: XP_TEMA,
        },
    )
    nox = rc.ITEMS[MASCOTA_ACTIVA]
    j.vidas = dataclasses.replace(
        j.vidas,
        mascota=Mascota(nox.id, nox.especie or "", nox.rareza),
        vidas=VIDAS_MAX,
        comida=COMIDA,
        muerta_hasta=None,
    )
    j.extras = dataclasses.replace(
        j.extras,
        evoluciones={m.id: serial.EvolucionMascota(xp=XP_MASCOTA) for m in mascotas},
    )
    j.guardar()
    curso_regex.sembrar(db, correo)
    curso_so.sembrar(db, correo)  # con teoría (F-018)
    return usuario


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--correo", default="prueba@pixtart.mx")
    ap.add_argument(
        "--confirmar", action="store_true",
        help="obligatorio: escribe en la base de DATABASE_URL",
    )
    args = ap.parse_args(argv)
    if not args.confirmar:
        print("Escribe en la base configurada en DATABASE_URL. Repite con --confirmar.")
        return 2
    from app.core.db import SessionLocal

    contrasena = os.environ.get("PIXTART_PRUEBA_CONTRASENA")
    generada = contrasena is None
    contrasena = contrasena or secrets.token_urlsafe(12)
    with SessionLocal() as db:
        existia = db.scalar(
            select(Usuario).where(Usuario.correo == auth.normalizar_correo(args.correo))
        )
        preparar(db, args.correo, contrasena)
    print(f"Cuenta de prueba lista: {args.correo}")
    if existia is not None:
        print("Ya existía: se rellenó sin cambiar su contraseña.")
    elif generada:
        print(f"Contraseña (guárdala, no se vuelve a mostrar): {contrasena}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
