# Teoría: cómo se arma y cómo se muestra

Fuente de verdad de la sección de teoría (F-018, F-019). Copia el método del repositorio de
estudio del autor, https://github.com/cristoredentor/Sistemas-Operativos (CLAUDE.md §3–4 y
estudio/pagina/investigacion/), adaptado a Pixtart. Si cambia la plantilla, cambian en el mismo
commit este archivo, el prompt de `HARNESS-CURSOS-LLM.md`, `SISTEMA` en
`backend/app/pipeline/prompts.py` y `backend/app/pipeline/esquemas.py`.

Código: `backend/app/pipeline/esquemas.py` (`ConceptoTeoria`, validación al importar),
`backend/app/pipeline/servicio.py` (guardar teoría importada y generada),
`backend/app/pipeline/prompts.py` (lo que se le pide a la IA de la app),
`frontend/src/components/PanelTeoria.tsx` (panel), `scripts/curso_desde_estudio.py` (convertidor
de la página de estudio). Pruebas: `backend/tests/test_teoria.py`,
`backend/tests/test_teoria_generada.py`, `frontend/src/test/teoria.test.tsx`.

## 1. De dónde salen los conceptos

El repositorio de estudio sigue un aprendizaje **dirigido por preguntas de examen**: se estudia un
tema para poder responder sus preguntas, no para «cubrir las diapositivas». En Pixtart:

1. Primero se eligen las preguntas del nivel; después, los conceptos que hacen falta para
   responderlas. **Toda pregunta de un nivel debe poder responderse con la teoría de ese nivel.**
2. Un concepto = una idea con un mecanismo propio (p. ej. «Algoritmo buddy»), no un capítulo.
   Lo que no merece tarjeta propia va a un concepto de «repaso rápido» al final de la sección
   (en el repositorio: «Nivel 3: repaso rápido»).
3. El material es la fuente de verdad. Si choca con el conocimiento general, se dice en `trampas`
   o en `costo` y se da la versión del material.
4. Prioridad = importancia × debilidad. `importancia` (1–10) dice cuánto pesa en el material;
   `minutos`, cuánto cuesta estudiarlo. Primero lo importante.

## 2. La plantilla (una tarjeta por concepto)

Mismos encabezados siempre, en este orden. El repositorio pide ~300–450 palabras más el diagrama.

| # | Paso del repositorio | Campo del curso | Cómo se escribe |
| --- | --- | --- | --- |
| 0 | Dónde vive (tema → subtema → vecinos) | la sección y el nivel; `titulo` | Sin campo propio: lo da su lugar en el camino. El `titulo` es una afirmación o pregunta clara. |
| 1 | En una frase (respuesta primero) | `en_una_frase` (obligatorio) | Qué es, qué problema resuelve y su truco clave. ≤ 35 palabras. |
| 2 | ¿Por qué existe? | `por_que` | Historia de 2–3 líneas: problema → por qué falla lo obvio → idea clave. |
| 3 | Analogía → tabla de equivalencias | `analogia` | 3–5 equivalencias «cotidiano ↔ técnico», una por línea, y **dónde se rompe**. Nunca reemplaza la respuesta técnica. Opcional. |
| 4 | Mecanismo paso a paso + diagrama | `pasos`, `diagrama` | Cada paso «actor → acción → estructura que cambia»; estado inicial y final explícitos. El diagrama en texto (cajas y flechas con →) usa **los mismos números** que los pasos. |
| 5 | Costo y contraste | `costo` | Qué se gana, qué se paga y contra qué alternativa (Linux vs Windows, VM vs contenedor…). |
| 6 | Trampas de examen | `trampas` | 2–3 errores típicos y por qué están mal (p. ej. «la respuesta es buddy, no slab»). |
| 7 | Respuesta modelo | `respuesta_modelo` | 5–8 líneas: definición y problema → componentes → paso a paso → ejemplo → ventaja y límite. |
| 8 | Tu turno | `ponte_a_prueba` | 2–3 preguntas para responder sin mirar: un «¿por qué?», «reescribe los pasos», un caso borde. No repiten las preguntas del nivel. |
| — | Etiquetas de la tarjeta | `importancia`, `minutos` | Opcionales. |

Reglas de escritura:

- Solo `id`, `titulo` y `en_una_frase` son obligatorios. **Mejor omitir un campo que rellenarlo**.
- Texto plano: sin HTML ni Markdown. La UI lo muestra como texto (nunca como HTML).
- Si el jugador va corto de tiempo, lo mínimo útil es: frase → pasos → respuesta modelo → ponte a
  prueba. Esos cuatro son los que más vale escribir bien.
- Para expertos sobran 2 y 3 (el ejemplo resuelto estorba a quien ya domina el tema): un curso de
  repaso puede omitir `por_que` y `analogia`.

## 3. Cómo se muestra (UX del repositorio)

Decisiones de estudio/pagina/investigacion/ (ux_estructura.md y diseno_minimalista.md):

- **Siempre visible:** título, `en_una_frase`, diagrama y pasos.
- **Plegado** (`<details>`, sin anidar, uno por bloque): ¿por qué existe?, analogía, costo, trampas,
  respuesta modelo y ponte a prueba. Esconder la respuesta obliga a recordar antes de mirar.
- **«Lo domino»** al final de cada tarjeta, como `<label>` grande (≥ 44 px); vive en el navegador
  (`localStorage`), no en el servidor ni en la XP.
- El color nunca es la única señal (dominado lleva ✓ y texto).
- La teoría se abre al tocar un nivel que tiene conceptos («¡Jugar el nivel!» entra); sin teoría,
  el nivel entra directo. Cada sección con teoría tiene su botón «Teoría». Si la teoría no carga,
  el camino funciona igual.

No se copiaron (son de la página de estudio, no de un juego): plan de 6 días, WOOP, cuenta atrás al
examen, temporizador y to-do. Pixtart ya tiene su propia motivación (mascota, XP, cofres).

## 4. Cómo entra la teoría a un curso

| Vía | Qué hace | Validación |
| --- | --- | --- |
| Importar JSON (`HARNESS-CURSOS-LLM.md`) | `teoria` por sección; cada nivel nombra en `conceptos` los `id` de su sección | Estricta: 422 con el motivo si un nivel cita un concepto inexistente o de otra sección, si un `id` se repite o si un campo no cumple |
| Generar con la IA de la app (F-019) | La **misma llamada** que genera las preguntas de un nivel devuelve de 1 a 3 conceptos; sin llamadas extra | Tolerante: el concepto que no cumple `ConceptoTeoria` se descarta y el curso sigue. El esquema de la llamada no lleva topes a propósito: un tope roto invalidaba la llamada entera y el curso acababa en error |
| Convertir la página de estudio (`scripts/curso_desde_estudio.py`) | Lee las tarjetas `article.concept` y el banco de preguntas sin LLM | `match` y `multi` no existen en el juego y se omiten |

Ejemplo completo: `cursos/sistemas-operativos.json` (35 conceptos, 200 preguntas), listo para
importar. Lo genera `scripts/curso_so_harness.py` a partir de la conversión anterior y le agrega
lo que la página trae como SVG o no trae: diagramas en texto numerados como los pasos y analogías
con dónde se rompen. Prueba: `backend/tests/test_curso_so_harness.py`.

En la generación con IA, el servidor pone la clave del concepto (`n<sección>.<nivel>-<k>`), única en
el curso y estable entre reintentos; los conceptos se guardan en la misma transacción que las
preguntas de su nivel, así que un reintento no los duplica. El nivel final de cada sección no tiene
teoría propia.

## 5. Lista de revisión de un concepto

- [ ] ¿Una pregunta del nivel se puede responder leyendo solo esta tarjeta (y las otras del nivel)?
- [ ] ¿`en_una_frase` responde primero, sin rodeos?
- [ ] ¿Cada paso dice quién actúa, qué hace y qué cambia, con estado inicial y final?
- [ ] ¿El diagrama usa los mismos números que los pasos?
- [ ] ¿La analogía dice dónde deja de funcionar?
- [ ] ¿La respuesta modelo tiene 5–8 líneas y termina en consecuencia o límite?
- [ ] ¿Las preguntas de «ponte a prueba» son distintas de las del nivel?
- [ ] ¿Todo sale del material, sin datos inventados?
