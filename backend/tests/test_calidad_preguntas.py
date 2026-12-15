"""F-020: los dos prompts que generan cursos piden preguntas de la materia y no obvias.

Origen: un LLM que siguió el harness preguntó las fechas de los exámenes de una página de
calendario en lugar del contenido (reporte del autor, 2026-12-15). Las reglas viven en
`harness/courses/QUESTION-QUALITY.md`; estas pruebas comprueban que llegan al prompt del LLM del
estudiante (`HARNESS-CURSOS-LLM.md`) y al de la IA de la app (`prompts.SISTEMA`).
"""

import re
from pathlib import Path

import pytest

from app.pipeline import prompts

RAIZ = Path(__file__).resolve().parents[2]
REGLAS = RAIZ / "harness/courses/QUESTION-QUALITY.md"


def _prompt_estudiante() -> str:
    """Solo el bloque citado («> …») de «Prompt para copiar»: lo que el estudiante pega."""
    texto = (RAIZ / "HARNESS-CURSOS-LLM.md").read_text(encoding="utf-8")
    seccion = texto.split("## Prompt para copiar", 1)[1].split("\n## ", 1)[0]
    return "\n".join(
        linea[1:].strip() for linea in seccion.splitlines() if linea.startswith(">")
    ).lower()


PROMPTS = {
    "HARNESS-CURSOS-LLM.md": _prompt_estudiante,
    "prompts.SISTEMA": lambda: prompts.SISTEMA.lower(),
}

# Cada idea de QUESTION-QUALITY.md con las palabras que deben aparecer en el prompt.
# Se busca la idea, no una frase exacta: cualquiera de las variantes basta.
IDEAS = {
    "R1 fechas de exámenes": [r"fechas? de (los )?ex[aá]menes"],
    "R1 calificación y ponderación": [r"calificaci[oó]n", r"ponderaci[oó]n"],
    "R1 profesor u horario": [r"profesor", r"horario"],
    "R2 páginas de logística": [r"log[ií]stica"],
    "R2 temario y calendario": [r"temario", r"calendario"],
    "R3 el documento como objeto": [r"n[uú]mero de p[aá]gina", r"diapositiva"],
    "prueba 1: nunca tomó este curso": [r"nunca tom[oó] este curso"],
    "prueba 2: sin estudiar": [r"no estudi[oó]", r"sin haber estudiado"],
    "R7 respuesta en el enunciado": [r"respuesta no (aparece|est[aá]) en el enunciado"],
    "R8 distractores creíbles": [r"distractores? (son|deben ser)? ?(errores|cre[ií]bles|plausibles)"],
    "R10 aplicar o explicar": [r"aplicar, comparar"],
}

# Solo para el estudiante: la IA de la app debe dar exactamente N preguntas por nivel, así que su
# defensa es no crear niveles con páginas de logística (test_la_estructura_salta_la_logistica).
IDEAS_ESTUDIANTE = {"R6 menos preguntas antes que relleno": [r"menos preguntas"]}


@pytest.mark.parametrize("nombre", PROMPTS)
@pytest.mark.parametrize("idea", IDEAS)
def test_el_prompt_pide_cada_regla(nombre, idea):
    texto = PROMPTS[nombre]()
    assert any(re.search(p, texto) for p in IDEAS[idea]), f"{nombre} no dice: {idea}"


@pytest.mark.parametrize("idea", IDEAS_ESTUDIANTE)
def test_el_prompt_del_estudiante_prefiere_menos_preguntas(idea):
    texto = _prompt_estudiante()
    assert any(re.search(p, texto) for p in IDEAS_ESTUDIANTE[idea]), idea


def test_la_estructura_salta_la_logistica():
    """El primer paso de la IA de la app elige los niveles: una página de calendario no puede
    volverse un nivel, porque todas sus preguntas serían de fechas."""
    mensajes = prompts.mensajes_estructura("[página 1] Calendario", {
        "num_preguntas": 10, "dificultad": 2, "tipos": ["true_false"],
    }, max_niveles=5)
    encargo = mensajes[0]["content"].split("<encargo>", 1)[1].lower()
    assert re.search(r"log[ií]stica", encargo)
    assert "calendario" in encargo and "temario" in encargo


def test_las_reglas_del_harness_existen_y_citan_el_origen():
    texto = REGLAS.read_text(encoding="utf-8")
    for regla in [f"R{i}" for i in range(1, 12)]:
        assert f"| {regla} |" in texto, f"falta {regla} en QUESTION-QUALITY.md"
    assert "fechas de los exámenes" in texto  # el caso real que motivó las reglas


def test_no_es_un_filtro_por_palabras():
    """«Examen» puede ser contenido: el curso de SO tiene preguntas buenas que lo usan.
    Las reglas lo dicen para que nadie convierta R1 en una lista negra de palabras."""
    curso = (RAIZ / "cursos/sistemas-operativos.json").read_text(encoding="utf-8")
    assert "Variante del examen" in curso
    assert "No es un filtro por palabras" in REGLAS.read_text(encoding="utf-8")


def test_cambio_de_prompt_cambia_la_version():
    """Cada cambio de prompt lleva versión nueva, para saber con qué reglas se generó algo."""
    assert prompts.VERSION_PROMPT != "2026-12-15.1"
