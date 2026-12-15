# Progreso

Bitácora de sesiones, la más reciente arriba. Cada entrada: qué cambió, cómo se verificó (salida
real de `make verify`) y qué queda pendiente.

## 2026-12-14 · Rama `harness-pruebas`: harness de pruebas y oráculos de corrección

**Qué cambió**
- `AGENTS.md` reescrito como mapa corto que apunta a `harness/`.
- Harness nuevo: flujo de trabajo, decisiones, definición de terminado, lista de funciones
  (`funciones.json`), estrategia de pruebas con reglas de oráculo O1–O5, registro de bugs, catálogo
  de bugs típicos con fuentes y contrato de calificación por tipo de pregunta.
- `HARNESS-CURSOS-LLM.md`: límite corregido a 1–200 preguntas y reglas para que el LLM escriba
  respuestas que no se califiquen mal (variantes, números sin separador de miles, autorrevisión).
- Pruebas nuevas: `backend/tests/test_oraculo_correccion.py` (ida y vuelta pura y de punta a punta
  por la API), `frontend/src/test/oraculo.test.tsx`, `backend/tests/test_harness.py`.
- `scripts/verificar.sh`, `scripts/harness_check.py` y `Makefile` (`make verify`).

**Bugs encontrados:** BUG-001 a BUG-005 confirmados; SOS-001 y SOS-002 como sospechas. Ninguno se
arregló en esta sesión: quedan como `xfail(strict=True)` / `it.fails` o con decisión pendiente.

**Lección registrada:** el primer oráculo era circular (usaba la clave ya barajada) y no detectó un
bug inyectado. Se rehízo para responder por el texto del autor; con la mutación fallan 15 pruebas.
El verificador del harness también se probó con 3 mutaciones; la primera versión dejaba pasar una.

**Verificación (`make verify`, salida real)**
```text
harness_check: OK
All checks passed!
728 passed, 3 xfailed in 26.08s
 Test Files  18 passed (18)
      Tests  148 passed (148)
verificar: TODO EN VERDE
```

**Pendiente:** F-005 a F-012 en `funciones.json`; decisiones P10–P12 del autor; sin commit todavía.
