"""Convertidor de páginas de estudio (formato del repositorio de SO del autor) a cursos con teoría."""

import json
import sys
from pathlib import Path

from app.pipeline.esquemas import CursoImportado

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import curso_desde_estudio as cde  # noqa: E402

BANCO = [
    {"id": "1", "block": "linux", "concept": "c-buddy", "type": "mcq", "q": "¿Qué usa <code>alloc_pages</code>?",
     "options": ["Buddy", "Slab"], "answer": 0, "expl": "2<sup>k</sup> marcos."},
    {"id": "2", "block": "linux", "concept": "c-buddy", "type": "tf", "q": "Fusiona vecinos cualesquiera.", "answer": False, "expl": ""},
    {"id": "3", "block": "linux", "concept": "c-buddy", "type": "fill", "q": "Se llama ____.", "answer": ["buddy"], "expl": ""},
    {"id": "4", "block": "linux", "concept": "c-buddy", "type": "order", "q": "Ordena.", "steps": ["a", "b", "c"], "expl": ""},
    {"id": "5", "block": "linux", "concept": "c-buddy", "type": "match", "q": "Relaciona.", "pairs": [], "expl": ""},
    {"id": "6", "block": "linux", "concept": "c-buddy", "type": "open", "q": "Explica.", "model": "Modelo.", "rubric": ["r1"], "expl": ""},
    {"id": "7", "block": "linux", "concept": "", "type": "tf", "q": "Repaso general.", "answer": True, "expl": ""},
]
HTML = f"""<html><body>
<h2 class="block-title">Linux por dentro</h2>
<article class="concept" id="c-buddy" data-minutes="25">
  <header><h3>Algoritmo buddy</h3><span class="badge">Nivel 2 · Imp 6</span></header>
  <p class="tldr"><strong>En una frase:</strong> asigna bloques de 2<sup>k</sup>.</p>
  <details class="why"><summary>¿Por qué existe?</summary><p>El DMA necesita memoria contigua.</p></details>
  <figure class="diagram"><svg aria-label="64 se divide en 32"><rect/></svg><figcaption>Diapositiva 61.</figcaption></figure>
  <ol class="steps"><li>Se redondea.</li><li>Se divide.</li></ol>
  <div class="tradeoff"><strong>Costo / contraste:</strong> fragmentación interna.</div>
  <ul class="traps"><li>No es slab.</li></ul>
  <details class="model"><summary>Respuesta modelo</summary><p>Linux usa buddy.</p></details>
  <details class="check"><summary>Ponte a prueba</summary><ol><li>¿Por qué?</li></ol></details>
</article>
<script type="application/json" id="bank">{json.dumps(BANCO)}</script>
</body></html>"""


def test_convierte_teoria_y_preguntas():
    curso, resumen = cde.convertir(HTML, "SO", "SO")
    CursoImportado.model_validate(curso)  # válido contra el esquema del importador
    s = curso["secciones"][0]
    assert s["titulo"] == "Linux por dentro"
    c = s["teoria"][0]
    assert c == {
        "id": "c-buddy", "titulo": "Algoritmo buddy", "en_una_frase": "Asigna bloques de 2^k.",
        "por_que": "El DMA necesita memoria contigua.", "pasos": ["Se redondea.", "Se divide."],
        "diagrama": "64 se divide en 32 Diapositiva 61.", "costo": "fragmentación interna.",
        "trampas": ["No es slab."], "respuesta_modelo": "Linux usa buddy.", "ponte_a_prueba": ["¿Por qué?"],
        "importancia": 6, "minutos": 25,
    }
    nivel, repaso = s["niveles"]
    assert nivel["conceptos"] == ["c-buddy"]
    tipos = [p["tipo"] for p in nivel["preguntas"]]
    assert tipos == ["multiple_choice", "true_false", "fill_text", "ordering", "open"]  # «match» se omite
    mc = nivel["preguntas"][0]
    assert mc["enunciado"] == "¿Qué usa `alloc_pages`?" and mc["explicacion"] == "2^k marcos."
    assert nivel["preguntas"][3]["respuesta"] == [0, 1, 2]
    assert "Rúbrica: r1" in nivel["preguntas"][4]["explicacion"]
    assert repaso == {"titulo": "Repaso del bloque", "conceptos": [], "preguntas": [
        {"tipo": "true_false", "enunciado": "Repaso general.", "explicacion": "", "respuesta": True}]}
    assert resumen == {"preguntas": 6, "omitidas": {"tipo": 1, "tope": 0, "sin_concepto": 0}, "conceptos": 1}


def test_respeta_el_tope_de_200():
    banco = [{**BANCO[1], "id": str(i), "q": f"Afirmación {i}"} for i in range(230)]
    html = HTML.split('<script type="application/json"')[0] + f'<script type="application/json" id="bank">{json.dumps(banco)}</script>'
    curso, resumen = cde.convertir(html, "SO", "SO")
    assert resumen["preguntas"] == 200 and resumen["omitidas"]["tope"] == 30
    CursoImportado.model_validate(curso)
