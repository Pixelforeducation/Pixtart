"""Dependencias inyectables del juego (sustituibles con `app.dependency_overrides` en tests)."""

import random
from datetime import UTC, datetime

from fastapi import Request

from app.play.fuente_cursos import FuenteCursos, FuenteCursosSQL
from app.play.pista import GeneradorPista, GeneradorPistaAnthropic


class MarcarLlegada:
    """Middleware ASGI: anota la hora en que llega cada petición (BUG-015).

    El reloj de las preguntas se mide con esa hora y no con la de después de leer al usuario y su
    partida: con una base lejana eso suma segundos que no son culpa del jugador."""

    def __init__(self, app):  # noqa: ANN001  (aplicación ASGI)
        self.app = app

    async def __call__(self, scope, receive, send):  # noqa: ANN001
        if scope["type"] == "http":
            scope.setdefault("state", {})["llegada"] = datetime.now(UTC)
        await self.app(scope, receive, send)


def ahora(request: Request) -> datetime:
    """Reloj del servidor (aware, UTC): la hora de llegada de la petición si se conoce."""
    return getattr(request.state, "llegada", None) or datetime.now(UTC)


def rng() -> random.Random:
    """RNG por petición; nunca el `random` global."""
    return random.Random()


def fuente_cursos() -> FuenteCursos:
    return FuenteCursosSQL()


def generador_pista() -> GeneradorPista:
    return GeneradorPistaAnthropic()
