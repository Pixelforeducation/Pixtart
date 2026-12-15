"""Punto de entrada de la API de Pixtart."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.routers import incluir_routers
from app.play.deps import MarcarLlegada

app = FastAPI(title="Pixtart API", version="0.1.0")
app.add_middleware(MarcarLlegada)  # BUG-015: el reloj del juego cuenta desde que llega la petición


@app.get("/api/salud")
def salud() -> dict[str, str]:
    return {"estado": "ok"}




@app.exception_handler(RequestValidationError)
async def _validacion(_: Request, exc: RequestValidationError) -> JSONResponse:
    """Convierte los 422 de pydantic al formato del contrato, sin repetir valores enviados."""
    campos = []
    for e in exc.errors():
        loc = [str(x) for x in e.get("loc", ()) if x not in ("body", "query", "path")]
        campos.append(".".join(loc) or "petición")
    detalle = "Revisa estos campos: " + ", ".join(dict.fromkeys(campos)) + "."
    # Los mensajes de nuestros propios validadores explican qué falla (p. ej. un nivel que cita un
    # concepto de teoría inexistente); los demás errores no se detallan para no repetir valores.
    motivos = [
        str(e.get("msg", "")).removeprefix("Value error, ")
        for e in exc.errors()
        if e.get("type") == "value_error"
    ]
    if motivos:
        detalle += " " + " ".join(dict.fromkeys(m.rstrip(".") + "." for m in motivos))
    return JSONResponse(status_code=422, content={"detail": detalle, "campos": campos})


incluir_routers(app)
