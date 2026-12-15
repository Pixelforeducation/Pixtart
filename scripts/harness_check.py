#!/usr/bin/env python3
"""Valida que el harness diga la verdad. Sin dependencias: solo la biblioteca estándar.

Comprueba:
1. `harness/core/funciones.json`: forma correcta, ids únicos, y toda entrada con `pasa: true`
   tiene `evidencia`.
2. `harness/quality/BUG-REGISTRY.md`: cada bug confirmado nombra una prueba que existe y menciona
   su ID (salvo que su prueba dependa de una decisión pendiente); y cada prueba marcada con un ID
   de bug (`BUG-123`) en `xfail` o `it.fails` tiene su entrada en el registro.
3. Rutas citadas entre comillas invertidas en los .md del harness existen en el repo.
4. `AGENTS.md` sigue siendo un mapa corto (≤ 120 líneas).

Uso: python3 scripts/harness_check.py   (sale con 1 si hay problemas)
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DOCS = [RAIZ / "AGENTS.md", RAIZ / "HARNESS-CURSOS-LLM.md", *sorted((RAIZ / "harness").rglob("*.md"))]
RAICES_DE_RUTA = ("backend/", "frontend/", "harness/", "scripts/")
CAMPOS = {"id", "prioridad", "categoria", "descripcion", "pasos", "pasa", "evidencia"}
MAX_LINEAS_AGENTS = 120


def revisar_funciones() -> list[str]:
    ruta = RAIZ / "harness/core/funciones.json"
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        return [f"funciones.json no se puede leer: {e}"]
    errores: list[str] = []
    vistos: set[str] = set()
    for i, f in enumerate(datos.get("funciones", [])):
        donde = f"funciones.json[{i}]"
        faltan = CAMPOS - set(f)
        if faltan:
            errores.append(f"{donde}: faltan campos {sorted(faltan)}")
            continue
        if not re.fullmatch(r"F-\d{3}", str(f["id"])):
            errores.append(f"{donde}: id inválido {f['id']!r} (usa F-000)")
        if f["id"] in vistos:
            errores.append(f"{donde}: id repetido {f['id']}")
        vistos.add(f["id"])
        if not isinstance(f["pasa"], bool):
            errores.append(f"{f['id']}: 'pasa' debe ser true o false")
        if f["pasa"] and not str(f["evidencia"]).strip():
            errores.append(f"{f['id']}: 'pasa' es true sin 'evidencia' (qué test o comando lo prueba)")
        if not isinstance(f["pasos"], list) or not f["pasos"]:
            errores.append(f"{f['id']}: 'pasos' debe ser una lista no vacía")
    if not vistos:
        errores.append("funciones.json no tiene funciones")
    return errores


def _secciones_bugs(texto: str) -> dict[str, str]:
    partes = re.split(r"^### ", texto, flags=re.M)
    return {m.group(1): p for p in partes if (m := re.match(r"((?:BUG|SOS)-\d{3})\b", p))}


def revisar_registro() -> list[str]:
    registro = (RAIZ / "harness/quality/BUG-REGISTRY.md").read_text(encoding="utf-8")
    secciones = _secciones_bugs(registro)
    errores: list[str] = []
    for bug_id, cuerpo in secciones.items():
        if not bug_id.startswith("BUG-") or "confirmado" not in cuerpo.split("\n", 3)[1]:
            continue
        linea = next((ln for ln in cuerpo.splitlines() if ln.startswith("- **Prueba")), "")
        if "se escribe con la decisión" in linea:
            continue
        rutas = re.findall(r"`((?:backend|frontend)/[^`\s]+)`", linea)
        if not rutas:
            errores.append(f"{bug_id}: confirmado sin prueba citada en '- **Prueba:**'")
        for r in rutas:
            archivo = RAIZ / r
            if not archivo.exists():
                errores.append(f"{bug_id}: la prueba citada no existe: {r}")
            elif bug_id not in archivo.read_text(encoding="utf-8").replace("_", "-").upper():
                errores.append(f"{bug_id}: {r} no menciona {bug_id}")
    # Sentido inverso: toda marca de bug en las pruebas está registrada.
    pruebas = [*(RAIZ / "backend/tests").glob("test_*.py"), *(RAIZ / "frontend/src/test").glob("*.test.ts*")]
    for archivo in pruebas:
        texto = archivo.read_text(encoding="utf-8").replace("_", "-").upper()  # test_bug_003 → BUG-003
        for bug_id in set(re.findall(r"BUG-\d{3}", texto)):
            if bug_id not in secciones:
                rel = archivo.relative_to(RAIZ)
                errores.append(f"{rel} cita {bug_id}, que no está en BUG-REGISTRY.md")
    return errores


def revisar_rutas() -> list[str]:
    errores: list[str] = []
    for doc in DOCS:
        for ruta in re.findall(r"`([^`\s]+)`", doc.read_text(encoding="utf-8")):
            ruta = re.sub(r":\d+(-\d+)?$", "", ruta)  # quita :línea
            if not ruta.startswith(RAICES_DE_RUTA) or any(c in ruta for c in "*<>{}"):
                continue
            if not (RAIZ / ruta).exists():
                errores.append(f"{doc.relative_to(RAIZ)}: ruta inexistente `{ruta}`")
    return errores


def revisar_agents() -> list[str]:
    n = len((RAIZ / "AGENTS.md").read_text(encoding="utf-8").splitlines())
    if n > MAX_LINEAS_AGENTS:
        return [f"AGENTS.md tiene {n} líneas; debe ser un mapa de ≤ {MAX_LINEAS_AGENTS}"]
    return []


def main() -> int:
    errores = revisar_funciones() + revisar_registro() + revisar_rutas() + revisar_agents()
    for e in errores:
        print(f"✗ {e}")
    if errores:
        print(f"harness_check: {len(errores)} problema(s)")
        return 1
    print("harness_check: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
