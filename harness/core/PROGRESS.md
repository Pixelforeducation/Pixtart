# Progreso

Bitácora de sesiones, la más reciente arriba. Cada entrada: qué cambió, cómo se verificó (salida
real de `make verify`) y qué queda pendiente.


## 2026-12-14 · Arreglo de calificación (P10–P12) y doble envío

**Qué cambió**
- `backend/app/game/correccion.py`: `limpiar` (invisibles, comillas), `texto_a_numero` (regla
  P10), `fill_text` sin acentos ni puntuación de borde, `fill_code` sin espacios junto a operadores.
- `frontend/src/lib/numero.ts` y `frontend/src/lib/correccion.ts`: mismas reglas en el cliente.
  La numérica muestra «Se enviará como …»; el editor, el modo simulado y la demo las usan.
- `responder` idempotente en el servidor y guarda síncrona en `Jugar.tsx` (BUG-006).
- Tablas compartidas `harness/fixtures/numeros.json` y `harness/fixtures/correccion.json`, que
  corren en pytest y en Vitest.

**Bugs:** BUG-001 a BUG-007 arreglados. SOS-001 se confirmó (dos POST) y pasó a BUG-006.
SOS-002 sigue abierto.

**Mutaciones:** quitar la regla de miles y bajar a minúsculas el código en el frontend → 8 fallos;
quitar la guarda `useRef` → la prueba de doble envío falla (2 POST).

**Contrato:** `test_play.py` pedía 409 al repetir; se reemplazó por la comprobación del nuevo
contrato (200, `repetida`, sin XP ni vida extra). `CONTRATO.md` actualizado.

**Verificación (`make verify`, salida real)**
```text
harness_check: OK
All checks passed!
825 passed in 26.14s
 Test Files  21 passed (21)
      Tests  217 passed (217)
verificar: TODO EN VERDE
```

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
