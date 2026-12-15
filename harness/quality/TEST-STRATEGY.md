# Estrategia de pruebas

Objetivo: que un acierto nunca se vea como error y un error nunca se vea como acierto. Todo lo demás
(efectos, animaciones, colores bonitos) es secundario. Este archivo es obligatorio para cualquier
cambio que toque corrección, puntuación, vidas, XP, tiempo, progreso o datos de cursos.

## Reglas de oráculo (las más importantes)

**O1 · El oráculo es independiente del código que se prueba.** Un test no puede sacar la respuesta
esperada del mismo dato que el código ya transformó. Ejemplo real (2026-12-14): la primera versión de
`test_oraculo_correccion.py` respondía con el índice guardado después de barajar; al romper a propósito
el barajado, el test siguió en verde. La versión correcta responde «como una persona»: busca el
*texto* correcto del autor en las opciones que el jugador ve. Si no puedes nombrar de dónde sale el
valor esperado sin mencionar la función probada, el test es circular.

**O2 · La UI no decide si algo es correcto.** El color, el icono, el texto «¡Correcto!» y las marcas
del camino salen solo del veredicto del servidor (`res.correcta`). Ninguna función del frontend
recalcula la corrección. `esCasi` solo puede cambiar el *tono* de un error, nunca convertirlo en
acierto ni un acierto en error.

**O3 · Ida y vuelta de toda clave.** Para cada pregunta válida: responder con cada variante aceptada
da `CORRECTA`, por la función pura **y** por la API de punta a punta. Para cada respuesta distinta de
la clave, `INCORRECTA` (sin falsos positivos).

**O4 · Prueba de mutación manual en cada oráculo nuevo.** Antes de dar por bueno un test de
corrección, rompe a propósito el código que protege (invierte una condición, quita un remapeo),
verifica que el test falla y revierte con `git checkout -- <archivo>`. Anota en el commit qué mutación
probaste.

**O5 · Lo que el jugador escribe llega con el valor que quiso.** Para cada tipo con texto libre, una
tabla de entradas reales (coma decimal, separador de miles, NBSP, `−`, `’`, mayúsculas, acentos,
espacios) con su valor esperado. Ver `harness/courses/QUESTION-TYPES.md`.

## Capas

| Capa | Herramienta | Qué cubre | Dónde |
| --- | --- | --- | --- |
| Reglas puras | pytest | corrección, XP, vidas, tiempo, selección; sin red ni reloj real | `backend/tests/test_game_*.py` |
| Oráculo | pytest y Vitest | reglas O1–O5 | `test_oraculo_correccion.py`, `oraculo.test.tsx` |
| Propiedades | Hypothesis y fast-check | miles de entradas generadas: ida y vuelta de números en 5 idiomas, variantes de clave, barajado | `backend/tests/test_propiedades_correccion.py`, `frontend/src/test/propiedades.test.ts` |
| Paridad backend–frontend | tablas JSON compartidas | servidor, modo simulado y demo califican igual | `harness/fixtures/*.json` |
| Contrato de importación | esquema generado + cursos de ejemplo | lo que el LLM entrega se importa o falla como debe | `backend/tests/test_esquema_curso.py`, `harness/fixtures/cursos/` |
| Integración | pytest + TestClient + SQLite en memoria | API, permisos, importación, persistencia | `backend/tests/test_play*.py`, `test_pipeline_api.py` |
| Componentes | Vitest + Testing Library | la UI muestra lo que dice el servidor; teclado y foco | `frontend/src/test/` |
| De punta a punta | Playwright (pendiente, fase 2) | flujos reales en navegador, incluido doble envío | — |

## Determinismo

- Reloj: siempre `ahora` inyectado (`app.play.deps.ahora`), nunca `datetime.now()` en reglas.
  En el frontend, `vi.useFakeTimers()` para temporizadores.
- Azar: `random.Random(seed)` inyectado (`deps.rng`). Nunca el `random` global.
- Fechas: guardar en UTC; decidir «qué día es» con la zona IANA del perfil y comparar fechas de
  calendario, nunca restar 24 h. Probar siempre: cambio de horario, corte de las 04:00 (Q73), fin
  de año y un usuario que cambia de zona.
- Red: los tests no llaman a ninguna API de IA (`app.llm.falso.LLMFalso`). Ninguna prueba nueva
  depende de internet.

## Reglas para agentes y personas

1. **Primero el test que falla.** Para un bug: escribir el test que lo reproduce, verlo fallar,
   arreglar, verlo pasar. Si no se puede reproducir, se registra como `sospecha` y no se «arregla»
   a ciegas.
2. **Prohibido** borrar, saltar (`skip`) o aflojar un test para que pase. Un test equivocado se
   corrige en un commit propio explicando por qué el esperado anterior era incorrecto.
3. **Bug confirmado sin arreglo** → `xfail(strict=True)` / `it.fails` con su ID. Nunca `skip`.
4. **Sin reintentos que oculten fallas.** Un test intermitente es un bug del test o del código: se
   registra y se arregla; no se agrega `retry`.
5. **Un cambio, una verificación completa:** `make verify` (o `scripts/verificar.sh`) en verde antes
   de cada commit. Se reporta la salida, no un resumen optimista.
6. **Cada assert dice qué compara.** Mensajes con el tipo y el enunciado de la pregunta para que una
   falla se entienda sin depurar.
7. **No «verde» con datos vacíos.** Un test que recorre una colección comprueba que no está vacía
   (ej.: `respondidas >= len(CERRADAS)`).

## Lista de revisión antes de dar algo por hecho

- [ ] ¿Hay un test que fallaba antes del cambio y pasa después?
- [ ] ¿El oráculo es independiente (O1) y se probó con una mutación (O4)?
- [ ] ¿Se probaron las entradas raras de O5 que aplican?
- [ ] ¿La UI solo refleja el veredicto del servidor (O2)?
- [ ] ¿`make verify` pasa completo y su salida está en el reporte?
- [ ] ¿`BUG-REGISTRY.md` y `harness/core/PROGRESS.md` están al día?
