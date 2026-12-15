"""Curso de ejemplo «Sistemas Operativos» con teoría (F-018).

Se genera desde la página de estudio del autor con `scripts/curso_desde_estudio.py`; aquí solo se
siembra en una cuenta: `python -m app.ejemplo.curso_so --correo X [--reemplazar]`.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.cursos import Curso
from app.models.usuarios import Usuario
from app.pipeline import servicio
from app.pipeline.esquemas import CursoImportado

ARCHIVO = Path(__file__).with_name("curso_sistemas_operativos.json")


def cargar() -> CursoImportado:
    return CursoImportado.model_validate(json.loads(ARCHIVO.read_text(encoding="utf-8")))


def sembrar(db: Session, correo: str, reemplazar: bool = False) -> Curso:
    """Importa y publica el curso para el usuario. Idempotente: si ya lo tiene, lo deja igual."""
    usuario = db.scalar(select(Usuario).where(Usuario.correo == correo.strip().lower()))
    if usuario is None:
        raise LookupError(f"No existe un usuario con el correo {correo}. Regístrate primero.")
    datos = cargar()
    previos = db.scalars(
        select(Curso).where(Curso.usuario_id == usuario.id, Curso.titulo == datos.titulo)
    ).all()
    if previos and not reemplazar:
        return previos[0]
    for c in previos:
        db.delete(c)
    db.flush()
    curso = servicio.importar(db, usuario.id, datos)
    invalidas = [p for p in servicio.preguntas_del_curso(curso) if not p.valida]
    if invalidas:  # el oráculo de test_esquema_curso lo impide; si pasa, queda como borrador
        raise ValueError(f"{len(invalidas)} preguntas no pasan la validación; regenera el JSON.")
    curso.estado = "publicado"
    db.commit()
    return curso


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Carga el curso de ejemplo de Sistemas Operativos.")
    ap.add_argument("--correo", required=True)
    ap.add_argument("--reemplazar", action="store_true", help="borra y vuelve a crear el curso")
    args = ap.parse_args(argv)
    from app.core.db import SessionLocal

    with SessionLocal() as db:
        try:
            curso = sembrar(db, args.correo, args.reemplazar)
        except (LookupError, ValueError) as e:
            print(e, file=sys.stderr)
            return 1
        print(f"Listo: «{curso.titulo}» con {len(curso.secciones)} secciones.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
