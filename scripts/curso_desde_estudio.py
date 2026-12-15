"""Convierte una página de estudio (formato del repositorio Sistemas-Operativos del autor) en un
curso de Pixtart con teoría (F-018).

La página trae:
- tarjetas `<article class="concept" id=…>` con la plantilla de explicación (en una frase, por qué
  existe, diagrama, pasos, costo, trampas, respuesta modelo, ponte a prueba);
- un banco JSON `<script type="application/json" id="bank">` con preguntas ligadas a cada concepto.

Salida: un JSON que valida contra `harness/schemas/curso-v1.schema.json`. Cada bloque (h2) es una
sección y cada concepto un nivel que muestra su teoría antes de jugar. El texto es dato: se
extrae como texto plano y nunca se interpreta.

Uso: python scripts/curso_desde_estudio.py RUTA/index.html SALIDA.json [--titulo T] [--tema T]
"""

from __future__ import annotations

import argparse
import html as html_lib
import json
import re
import sys
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path

#: Tipos del banco → tipos de Pixtart. `match` y `multi` no existen en el juego y se omiten.
TIPOS = {"mcq": "multiple_choice", "tf": "true_false", "fill": "fill_text", "order": "ordering", "open": "open"}
VACIOS = {"br", "img", "input", "meta", "link", "hr", "source", "wbr", "col", "area", "base", "path",
          "rect", "line", "circle", "polygon", "polyline", "ellipse", "use", "stop"}
MAX_PREGUNTAS = 200


@dataclass
class Nodo:
    tag: str
    attrs: dict[str, str]
    hijos: list[Nodo | str] = field(default_factory=list)

    def clases(self) -> set[str]:
        return set(self.attrs.get("class", "").split())

    def texto(self) -> str:
        partes: list[str] = []
        for h in self.hijos:
            if isinstance(h, str):
                partes.append(h)
            elif h.tag == "sup":
                partes.append("^" + h.texto())
            elif h.tag == "code":
                partes.append("`" + h.texto() + "`")
            elif h.tag not in ("svg", "script", "style", "summary"):
                partes.append(h.texto())
        return re.sub(r"\s+", " ", "".join(partes)).strip()

    def buscar(self, tag: str | None = None, clase: str | None = None) -> list[Nodo]:
        res = []
        for h in self.hijos:
            if isinstance(h, Nodo):
                if (tag is None or h.tag == tag) and (clase is None or clase in h.clases()):
                    res.append(h)
                res.extend(h.buscar(tag, clase))
        return res

    def primero(self, tag: str | None = None, clase: str | None = None) -> Nodo | None:
        r = self.buscar(tag, clase)
        return r[0] if r else None


class _Arbol(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.raiz = Nodo("raiz", {})
        self.pila = [self.raiz]

    def handle_starttag(self, tag, attrs):
        n = Nodo(tag, {k: v or "" for k, v in attrs})
        self.pila[-1].hijos.append(n)
        if tag not in VACIOS:
            self.pila.append(n)

    def handle_startendtag(self, tag, attrs):
        self.pila[-1].hijos.append(Nodo(tag, {k: v or "" for k, v in attrs}))

    def handle_endtag(self, tag):
        for i in range(len(self.pila) - 1, 0, -1):
            if self.pila[i].tag == tag:
                del self.pila[i:]
                return

    def handle_data(self, data):
        self.pila[-1].hijos.append(data)


def _sin_prefijo(texto: str, *prefijos: str) -> str:
    for p in prefijos:
        if texto.lower().startswith(p.lower()):
            return texto[len(p):].strip()
    return texto


def _lista(n: Nodo | None) -> list[str]:
    return [li.texto() for li in n.buscar("li")] if n else []


def concepto(art: Nodo) -> dict:
    titulo = art.primero("h3").texto()
    tldr = art.primero("p", "tldr")
    frase = _sin_prefijo(tldr.texto(), "En una frase:") if tldr else ""
    if not frase:  # tarjetas de «repaso rápido»: el primer párrafo hace de resumen
        p = art.primero("p")
        frase = p.texto() if p else titulo
    frase = frase[:1].upper() + frase[1:]
    porque = art.primero("details", "why")
    figura = art.primero("figure", "diagram")
    diagrama = ""
    if figura:
        svg = figura.primero("svg")
        cap = figura.primero("figcaption")
        diagrama = " ".join(x for x in [(svg.attrs.get("aria-label", "") if svg else ""), (cap.texto() if cap else "")] if x)
    costo = art.primero(clase="tradeoff")
    modelo = art.primero("details", "model")
    imp = re.search(r"Imp\s*(\d+)", art.texto())
    minutos = art.attrs.get("data-minutes")
    c = {
        "id": art.attrs["id"],
        "titulo": titulo,
        "en_una_frase": frase,
        "por_que": porque.texto() if porque else "",
        "pasos": _lista(art.primero("ol", "steps")),
        "diagrama": diagrama,
        "costo": _sin_prefijo(costo.texto(), "Costo / contraste:", "Costo:") if costo else "",
        "trampas": _lista(art.primero("ul", "traps")),
        "respuesta_modelo": modelo.texto() if modelo else "",
        "ponte_a_prueba": _lista(art.primero("details", "check")),
    }
    if imp:
        c["importancia"] = min(10, max(1, int(imp.group(1))))
    if minutos and minutos.isdigit():
        c["minutos"] = int(minutos)
    return c


def plano(texto: str) -> str:
    """Texto del banco → texto plano (el importador rechaza HTML): `<code>` → `…`, `<sup>` → ^."""
    t = re.sub(r"<code>(.*?)</code>", r"`\1`", texto, flags=re.S)
    t = re.sub(r"<sup>(.*?)</sup>", r"^\1", t, flags=re.S)
    t = re.sub(r"<sub>(.*?)</sub>", r"_\1", t, flags=re.S)
    t = re.sub(r"<br\s*/?>", " ", t)
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"[ \t]+", " ", html_lib.unescape(t)).strip()


def _plano_rec(x):
    if isinstance(x, str):
        return plano(x)
    if isinstance(x, list):
        return [_plano_rec(v) for v in x]
    return x


def pregunta(q: dict) -> dict | None:
    tipo = TIPOS.get(q["type"])
    if tipo is None:
        return None
    q = {k: _plano_rec(v) for k, v in q.items()}
    p: dict = {"tipo": tipo, "enunciado": q["q"], "explicacion": q.get("expl", "")}
    if tipo == "multiple_choice":
        p["opciones"], p["respuesta"] = q["options"], q["answer"]
    elif tipo == "true_false":
        p["respuesta"] = bool(q["answer"])
    elif tipo == "fill_text":
        p["respuesta"] = q["answer"] if isinstance(q["answer"], list) else [q["answer"]]
    elif tipo == "ordering":
        p["opciones"], p["respuesta"] = q["steps"], list(range(len(q["steps"])))
    else:  # open: el jugador se autoevalúa con la respuesta modelo
        p["respuesta"] = q.get("model", "")
        rubrica = q.get("rubric") or []
        modelo = q.get("model", "")
        p["explicacion"] = " ".join(x for x in [modelo, ("Rúbrica: " + "; ".join(rubrica)) if rubrica else ""] if x)
    return p


def convertir(html: str, titulo: str, tema: str) -> tuple[dict, dict]:
    arbol = _Arbol()
    arbol.feed(html)
    banco_txt = re.search(r'<script type="application/json" id="bank">(.*?)</script>', html, re.S)
    banco = json.loads(banco_txt.group(1)) if banco_txt else []
    por_concepto: dict[str, list[dict]] = {}
    for q in banco:
        por_concepto.setdefault(q.get("concept", ""), []).append(q)

    secciones: list[dict] = []
    actual: dict | None = None
    omitidas = {"tipo": 0, "tope": 0, "sin_concepto": len(por_concepto.get("", []))}
    total = 0
    # Recorre en orden de documento: cada h2.block-title abre sección; cada article.concept, nivel.
    def recorrer(n: Nodo):
        nonlocal actual, total
        for h in n.hijos:
            if not isinstance(h, Nodo):
                continue
            if h.tag == "h2" and "block-title" in h.clases():
                actual = {"titulo": h.texto()[:200], "teoria": [], "niveles": []}
                secciones.append(actual)
            elif h.tag == "article" and "concept" in h.clases() and actual is not None and h.attrs.get("id") and h.primero("h3"):
                c = concepto(h)
                actual["teoria"].append(c)
                preguntas = []
                for q in por_concepto.get(c["id"], []):
                    p = pregunta(q)
                    if p is None:
                        omitidas["tipo"] += 1
                    elif total >= MAX_PREGUNTAS:
                        omitidas["tope"] += 1
                    else:
                        preguntas.append(p)
                        total += 1
                actual["niveles"].append({"titulo": c["titulo"][:200], "conceptos": [c["id"]], "preguntas": preguntas})
            else:
                recorrer(h)

    recorrer(arbol.raiz)
    # Preguntas de repaso del bloque (sin concepto): un nivel «Repaso» al final de su sección.
    bloque_de = {c: q["block"] for q in banco for c in [q.get("concept")] if c}
    for s in secciones:
        bloques = [bloque_de.get(c["id"]) for c in s["teoria"]]
        bloque = max(set(bloques) - {None}, key=bloques.count, default=None)
        repaso = []
        for q in por_concepto.get("", []):
            if q.get("block") != bloque:
                continue
            omitidas["sin_concepto"] -= 1
            p = pregunta(q)
            if p is None:
                omitidas["tipo"] += 1
            elif total >= MAX_PREGUNTAS:
                omitidas["tope"] += 1
            else:
                repaso.append(p)
                total += 1
        if repaso:
            s["niveles"].append({"titulo": "Repaso del bloque", "conceptos": [], "preguntas": repaso})
    # Un nivel sin preguntas no se puede jugar: su teoría se queda en la sección, sin nivel propio.
    for s in secciones:
        s["niveles"] = [n for n in s["niveles"] if n["preguntas"]]
    secciones = [s for s in secciones if s["niveles"]]
    curso = {"titulo": titulo, "tema": tema, "secciones": secciones}
    return curso, {"preguntas": total, "omitidas": omitidas, "conceptos": sum(len(s["teoria"]) for s in secciones)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("html", type=Path)
    ap.add_argument("salida", type=Path)
    ap.add_argument("--titulo", default="Sistemas Operativos (examen final)")
    ap.add_argument("--tema", default="Sistemas Operativos")
    a = ap.parse_args(argv)
    curso, resumen = convertir(a.html.read_text(encoding="utf-8"), a.titulo, a.tema)
    a.salida.write_text(json.dumps(curso, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(resumen, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
