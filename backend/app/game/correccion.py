"""Corrección determinista por tipo de pregunta.

Contrato y política: `harness/courses/QUESTION-TYPES.md` (decisiones P10–P12).

MC → índice; VF → bool; fill_text → texto normalizado (sin distinguir mayúsculas ni acentos, sin
puntuación final); fill_code → distingue mayúsculas y acentos, ignora espacios junto a operadores;
numeric → |x − r| ≤ tolerancia, con coma o punto decimal y separadores de miles; ordering → lista
exacta; open/math_problem/proof → `AUTOEVALUAR`. En todos los textos se quitan caracteres
invisibles y se unifican comillas tipográficas. Una respuesta mal formada es incorrecta, nunca un
error.
"""

from __future__ import annotations

import math
import re
import unicodedata
from enum import StrEnum
from typing import Any

from app.game.tipos import TIPOS_ABIERTOS, Pregunta, TipoPregunta

T = TipoPregunta
EPSILON_NUMERICO = 1e-9


class Correccion(StrEnum):
    CORRECTA = "correcta"
    INCORRECTA = "incorrecta"
    AUTOEVALUAR = "autoevaluar"


def _ok(cond: bool) -> Correccion:
    return Correccion.CORRECTA if cond else Correccion.INCORRECTA


# Comillas y apóstrofos tipográficos (los teclados móviles los ponen solos) → rectos.
_COMILLAS = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201a": "'", "\u201b": "'",
                           "\u2032": "'", "\u00b4": "'", "\u201c": '"', "\u201d": '"',
                           "\u201e": '"', "\u201f": '"', "\u00ab": '"', "\u00bb": '"'})
_PUNTUACION_FINAL = ".,;:!?¡¿…"
_OPERADOR = re.compile(r"\s*([=+\-*/<>!&|,;:()\[\]{}%^~?.])\s*")
_MENOS = str.maketrans({"\u2212": "-", "\u2012": "-", "\u2013": "-", "\ufe63": "-", "\uff0d": "-"})


def quitar_acentos(texto: str) -> str:
    """Quita acentos y diéresis; la ñ es una letra y se conserva (año ≠ ano)."""
    salida = []
    for c in texto:
        if c in "ñÑ":
            salida.append(c)
            continue
        base = unicodedata.normalize("NFD", c)
        salida.append("".join(x for x in base if unicodedata.category(x) != "Mn"))
    return "".join(salida)


def limpiar(texto: str) -> str:
    """NFC, sin caracteres invisibles (categoría Cf, p. ej. U+200B) y con comillas rectas."""
    t = unicodedata.normalize("NFC", texto)
    t = "".join(c for c in t if unicodedata.category(c) != "Cf")
    return t.translate(_COMILLAS)


def normalizar(texto: str, *, mayusculas: bool = True, acentos: bool = False) -> str:
    """Colapsa espacios; `mayusculas=True` ignora mayúsculas; `acentos=True` ignora acentos."""
    t = " ".join(limpiar(texto).split())
    if mayusculas:
        t = t.casefold()
    if acentos:
        t = quitar_acentos(t)
    return t


def _texto_fill(texto: str, *, acentos: bool) -> str:
    """fill_text: como `normalizar` y además sin puntuación al inicio (¿¡) ni al final."""
    return normalizar(texto, acentos=acentos).strip(_PUNTUACION_FINAL + " ")


def _texto_codigo(texto: str) -> str:
    """fill_code: distingue mayúsculas; `x = 1` equivale a `x=1`, pero `return x` ≠ `returnx`."""
    return _OPERADOR.sub(r"\1", normalizar(texto, mayusculas=False))


def _es_entero(x: Any) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


_MILES_COMA = re.compile(r"^-?\d{1,3}(,\d{3})+(\.\d+)?$")
_MILES_PUNTO = re.compile(r"^-?\d{1,3}(\.\d{3}){2,}(,\d+)?$")


def texto_a_numero(texto: str) -> float | None:
    """Interpreta un número escrito por una persona (P10). Misma regla que el frontend
    (`frontend/src/lib/numero.ts`).

    - Espacios (incluidos NBSP y finos) se ignoran: `1 000` = 1000. El menos tipográfico vale `-`.
    - Con coma y punto, el último que aparece es el decimal: `1,234.5` y `1.234,5` = 1234.5.
    - Solo comas: patrón de miles (`1,000`, `12,345,678`) = miles; si no, coma decimal (`3,5`).
    - Solo puntos: varios grupos de tres (`1.000.000`) = miles; si no, punto decimal (`1.000` = 1).
    """
    t = "".join(limpiar(texto).translate(_MENOS).split())
    if not t:
        return None
    if "," in t and "." in t:
        decimal = "," if t.rfind(",") > t.rfind(".") else "."
        miles = "." if decimal == "," else ","
        t = t.replace(miles, "").replace(decimal, ".")
    elif "," in t:
        t = t.replace(",", "") if _MILES_COMA.match(t) else t.replace(",", ".")
    elif _MILES_PUNTO.match(t):
        t = t.replace(".", "")
    if not re.fullmatch(r"[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?", t):
        return None
    v = float(t)
    return v if math.isfinite(v) else None


def _a_numero(x: Any) -> float | None:
    if isinstance(x, bool):
        return None
    if isinstance(x, (int, float)):
        v = float(x)
        return v if math.isfinite(v) else None
    if isinstance(x, str):
        return texto_a_numero(x)
    return None


def corregir(
    pregunta: Pregunta, respuesta: Any, *, ignorar_acentos: bool | None = None
) -> Correccion:
    """`ignorar_acentos=None` aplica la política del tipo: fill_text los ignora (P11) y
    fill_code los respeta."""
    tipo = pregunta.tipo
    if tipo in TIPOS_ABIERTOS:
        return Correccion.AUTOEVALUAR
    if tipo is T.MULTIPLE_CHOICE:
        return _ok(_es_entero(respuesta) and respuesta == int(pregunta.respuesta))
    if tipo is T.TRUE_FALSE:
        return _ok(isinstance(respuesta, bool) and respuesta is bool(pregunta.respuesta))
    if tipo in (T.FILL_TEXT, T.FILL_CODE):
        if not isinstance(respuesta, str):
            return Correccion.INCORRECTA
        if tipo is T.FILL_TEXT:
            acentos = True if ignorar_acentos is None else ignorar_acentos

            def forma(x: str) -> str:
                return _texto_fill(x, acentos=acentos)
        else:
            acentos = bool(ignorar_acentos)

            def forma(x: str) -> str:
                t = _texto_codigo(x)
                return quitar_acentos(t) if acentos else t

        dada = forma(respuesta)
        aceptadas = {forma(str(a)) for a in pregunta.respuesta}
        return _ok(bool(dada) and dada in aceptadas)
    if tipo is T.NUMERIC:
        v = _a_numero(respuesta)
        if v is None:
            return Correccion.INCORRECTA
        tol = max(float(pregunta.tolerancia or 0), 0.0)
        return _ok(abs(v - float(pregunta.respuesta)) <= tol + EPSILON_NUMERICO)
    if tipo is T.ORDERING:
        if not isinstance(respuesta, (list, tuple)) or not all(map(_es_entero, respuesta)):
            return Correccion.INCORRECTA
        return _ok(list(respuesta) == [int(x) for x in pregunta.respuesta])
    raise ValueError(f"tipo no soportado: {tipo}")  # pragma: no cover


def autoevaluar(pregunta: Pregunta, la_acerte: bool) -> Correccion:
    """Resultado de una pregunta abierta según la autoevaluación del jugador."""
    if pregunta.tipo not in TIPOS_ABIERTOS:
        raise ValueError("solo las preguntas abiertas se autoevalúan")
    return _ok(la_acerte)
