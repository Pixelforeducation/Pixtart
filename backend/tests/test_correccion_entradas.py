"""Regla O5: lo que una persona escribe se califica con el valor que quiso decir.

Política: harness/courses/QUESTION-TYPES.md (P10 números, P11 acentos, P12 puntuación y código).
Cada tabla incluye casos que DEBEN seguir siendo incorrectos, para que relajar la comparación no
convierta errores en aciertos.
"""

import json
from pathlib import Path

import pytest

from app.game.correccion import Correccion, corregir, texto_a_numero
from app.game.tipos import Pregunta, TipoPregunta as T

OK, MAL = Correccion.CORRECTA, Correccion.INCORRECTA


def _num(valor, tolerancia=None):
    return Pregunta("n", T.NUMERIC, "e", valor, tolerancia=tolerancia)


@pytest.mark.parametrize(
    ("escrito", "valor"),
    [
        ("1000", 1000), ("1,000", 1000), ("1 000", 1000), ("1 000", 1000),  # BUG-001
        ("12,345,678", 12345678), ("1.000.000", 1000000),
        ("1,234.5", 1234.5), ("1.234,5", 1234.5),
        ("3,5", 3.5), ("3.5", 3.5), ("0,25", 0.25), (".5", 0.5), ("1e3", 1000),
        ("−2", -2), ("-2", -2), ("+7", 7),
    ],
)
def test_numero_escrito(escrito, valor):
    assert texto_a_numero(escrito) == pytest.approx(valor)
    assert corregir(_num(valor), escrito) is OK


@pytest.mark.parametrize("escrito", ["", "-", "abc", "1/2", "50%", "1,5,6", "1..2", "nan", "inf"])
def test_numero_ilegible_es_incorrecto(escrito):
    assert texto_a_numero(escrito) is None
    assert corregir(_num(0.5), escrito) is MAL


def test_numero_distinto_sigue_siendo_incorrecto():
    assert corregir(_num(1000), "1,001") is MAL
    assert corregir(_num(1.5), "1,500") is MAL  # 1,500 se lee como mil quinientos


FT = Pregunta("t", T.FILL_TEXT, "e", ("París", "el año"))


@pytest.mark.parametrize(
    "escrito",
    ["París", "paris", "PARIS", "París.", "¿París?", "París!", " París… ", "Par​ís",
     "París", "el año", "El año."],
)
def test_texto_equivalente_es_correcto(escrito):
    assert corregir(FT, escrito) is OK


@pytest.mark.parametrize("escrito", ["Parí", "Pa ris", "el ano", "año", ".", "¿?"])
def test_texto_distinto_es_incorrecto(escrito):
    assert corregir(FT, escrito) is MAL


FC = Pregunta("c", T.FILL_CODE, "e", ("x = 1", "print('a')", "return x"))


@pytest.mark.parametrize(
    "escrito",
    ["x=1", "x  =  1", "print('a')", "print( 'a' )", "print(‘a’)", "return x",
     "return  x"],
)
def test_codigo_equivalente_es_correcto(escrito):
    assert corregir(FC, escrito) is OK


@pytest.mark.parametrize("escrito", ["X = 1", "x = 2", "returnx", "Return x", "print(a)"])
def test_codigo_distinto_es_incorrecto(escrito):
    assert corregir(FC, escrito) is MAL


def test_codigo_respeta_acentos():
    p = Pregunta("c", T.FILL_CODE, "e", ("año = 1",))
    assert corregir(p, "ano = 1") is MAL


# Tabla compartida con el modo simulado del frontend (frontend/src/test/correccion.test.ts).
CASOS = json.loads(
    (Path(__file__).resolve().parents[2] / "harness/fixtures/correccion.json").read_text(encoding="utf-8")
)["casos"]


@pytest.mark.parametrize(("tipo", "clave", "tol", "dada", "esperado"), CASOS)
def test_tabla_compartida(tipo, clave, tol, dada, esperado):
    p = Pregunta.desde_dict({"id": "x", "tipo": tipo, "respuesta": clave, "tolerancia": tol})
    assert (corregir(p, dada) is OK) is esperado
