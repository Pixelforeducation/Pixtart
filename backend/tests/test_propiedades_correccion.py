"""Pruebas por propiedades (Hypothesis): miles de entradas generadas, no solo la tabla a mano.

Propiedades (harness/quality/TEST-STRATEGY.md, O1 y O3):
- Un número escrito con separadores de miles y 2 decimales, en formato inglés o europeo, se
  califica correcto contra su valor.
- Una clave de fill_text sigue siendo correcta con mayúsculas, puntuación final, NFD o espacios
  extra; y cambiar una letra la vuelve incorrecta.
- Barajar una pregunta de opción múltiple y responder por el texto del autor siempre es correcto.
"""

import unicodedata

from hypothesis import given, settings
from hypothesis import strategies as st

from app.game.correccion import Correccion, corregir, quitar_acentos
from app.game.tipos import Pregunta, TipoPregunta as T
from app.pipeline.barajado import barajar

OK, MAL = Correccion.CORRECTA, Correccion.INCORRECTA
CENTAVOS = st.integers(min_value=-10**11, max_value=10**11)


@given(CENTAVOS)
def test_numero_con_miles_ingles(c):
    valor = c / 100
    p = Pregunta("n", T.NUMERIC, "e", valor, tolerancia=0.001)
    assert corregir(p, f"{valor:,.2f}") is OK
    assert corregir(p, f"{valor:.2f}") is OK


@given(CENTAVOS)
def test_numero_con_miles_europeo(c):
    valor = c / 100
    europeo = f"{valor:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    p = Pregunta("n", T.NUMERIC, "e", valor, tolerancia=0.001)
    assert corregir(p, europeo) is OK


@given(st.integers(min_value=-10**12, max_value=10**12))
def test_entero_con_espacios_de_miles(n):
    p = Pregunta("n", T.NUMERIC, "e", n)
    assert corregir(p, f"{n:,}".replace(",", " ")) is OK


PALABRA = st.text(alphabet="abcdefghijklmnopqrstuvwxyzáéíóúüñ", min_size=1, max_size=12)
FRASE = st.lists(PALABRA, min_size=1, max_size=4).map(" ".join)


@given(FRASE, st.sampled_from(["", ".", "!", "?", "…"]), st.booleans(), st.booleans())
def test_variantes_de_la_clave_son_correctas(clave, fin, mayus, nfd):
    p = Pregunta("t", T.FILL_TEXT, "e", (clave,))
    dada = (clave.upper() if mayus else clave) + fin
    if nfd:
        dada = unicodedata.normalize("NFD", dada)
    assert corregir(p, "  " + dada.replace(" ", "   ") + " ") is OK


@given(FRASE, st.data())
@settings(max_examples=300)
def test_cambiar_una_letra_es_incorrecto(clave, data):
    base = quitar_acentos(clave)
    i = data.draw(st.sampled_from([k for k, ch in enumerate(base) if ch != " "]))
    otra = data.draw(st.sampled_from([x for x in "bcdfghjkmpqtvwxz" if x != base[i]]))
    p = Pregunta("t", T.FILL_TEXT, "e", (clave,))
    assert corregir(p, base[:i] + otra + base[i + 1 :]) is MAL


@given(st.lists(st.text(min_size=1, max_size=20).filter(lambda s: s.strip()), min_size=3, max_size=6, unique_by=lambda s: " ".join(s.split()).casefold()), st.data())
def test_barajar_y_responder_por_texto_es_correcto(opciones, data):
    resp = data.draw(st.integers(min_value=0, max_value=len(opciones) - 1))
    d = barajar({"tipo": "multiple_choice", "enunciado": "e", "opciones": opciones, "respuesta": resp})
    elegida = d["opciones"].index(opciones[resp])
    p = Pregunta("m", T.MULTIPLE_CHOICE, "e", d["respuesta"], opciones=tuple(d["opciones"]))
    assert corregir(p, elegida) is OK
