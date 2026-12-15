# Decisiones vigentes

Orden de precedencia cuando dos fuentes chocan:

1. Este archivo (decisiones fechadas y aprobadas por el autor).
2. `../decisiones/respuestas-2026-11-24.txt` (cuestionario Q2–Q110).
3. Specs en `../openspec/` (propuestas; ninguna aprobada).

Cada decisión nueva lleva fecha, quién la aprobó y qué decisión anterior reemplaza. Una opción
recomendada no es una decisión hasta que el autor la aprueba.

## D-2026-12-14-01 · Cursos sin API keys
- **Aprobó:** el autor, al aprobar el plan del harness (2026-12-14).
- **Decisión:** los cursos se generan con el LLM personal del estudiante usando
  `HARNESS-CURSOS-LLM.md` y se importan. Pixtart no requiere API keys de proveedores de IA ni paga
  inferencia de usuarios. Las partidas funcionan sin LLM.
- **Reemplaza:** Q50, Q81, Q83 y Q103 (BYOK obligatorio; pista con la IA del jugador).
- **Pendiente de aplicar:** apagar BYOK con una bandera sin borrar datos (fase 2, opción P1-A del
  plan).

## D-2026-12-14-02 · Prioridad: funcionalidad y pruebas antes que estética
- **Aprobó:** el autor (2026-12-14).
- **Decisión:** el foco es que el juego califique y muestre bien. Todo cambio pasa por
  `harness/quality/TEST-STRATEGY.md`. Los cambios visuales van después y no pueden romper pruebas.

## D-2026-12-14-03 · Harness dentro del repo
- **Aprobó:** el autor, al aprobar el plan (2026-12-14).
- **Decisión:** `harness/` en este repo es la fuente de verdad del proceso; `../openspec/` queda
  como histórico de propuestas.

## D-2026-12-14-04 · Calificación tolerante (P10, P11, P12)
- **Aprobó:** el autor («arregla los bugs con tus propuestas», 2026-12-14).
- **Decisión:** números con coma o punto según la regla de `courses/QUESTION-TYPES.md` y aviso
  «Se enviará como …»; acentos ignorados en `fill_text` (la ñ cuenta); puntuación final ignorada en
  `fill_text`; espacios junto a operadores ignorados en `fill_code`.
- **Reemplaza:** la comparación literal de `correccion.py` anterior a esta fecha.

## D-2026-12-14-05 · Responder es idempotente
- **Aprobó:** el autor, junto con D-04.
- **Decisión:** repetir `responder` sobre la misma pregunta devuelve el primer veredicto
  (`repetida: true`) en lugar de 409.

## D-2026-12-14-06 · Teoría por concepto antes de jugar (F-018)
- **Aprobó:** el autor («implementa un apartado para teoría… que se despliegue al hacerle click al
  botón actual de cada curso», 2026-12-14).
- **Decisión:** el curso trae `teoria` por sección (plantilla del repositorio de estudio del autor:
  en una frase, por qué, pasos, diagrama en texto, costo, trampas, respuesta modelo, ponte a
  prueba) y cada nivel cita `conceptos` de su sección. Al tocar un nivel con teoría se abre el
  panel y «¡Jugar el nivel!» entra; sin teoría, entra directo como antes. Cada sección con teoría
  tiene su botón «Teoría». «Lo domino» vive en el navegador (`localStorage`), no en el servidor.
- **Reglas:** la teoría es texto plano (la UI nunca la interpreta como HTML); un concepto de otra
  sección o un `id` repetido rechaza la importación con el motivo (422). Si la teoría no carga, el
  camino funciona igual.
- **Fuente:** `scripts/curso_desde_estudio.py` convierte la página de estudio y su banco sin LLM;
  `match` y `multi` no existen en el juego y se omiten.

## D-2026-12-15-01 · La plantilla de teoría vive en el harness y la IA de la app también la escribe (F-019)
- **Aprobó:** el autor («copia en nuestro harness los aspectos de cómo armar la sección de teoría
  basándote en ese repositorio… ve lo que falte y continúa», 2026-12-15).
- **Decisión:** `harness/courses/THEORY.md` es la fuente de verdad de la plantilla (CLAUDE.md §4 del
  repositorio de estudio) y de cómo se muestra. La generación con IA de la app pide de 1 a 3
  conceptos por nivel **en la misma llamada** que sus preguntas (sin costo de llamadas extra).
- **Reglas:** importar es estricto (422); generar es tolerante: el concepto que no cumple se
  descarta y el curso sigue. Los saltos de línea de la teoría se respetan (diagrama en `<pre>`).
  Respuesta modelo de 5 a 8 líneas, como en el repositorio (antes el prompt decía 3 a 5).

## D-2026-12-15-02 · Sin plantillas de tipos e instrucciones en «Crear curso»
- **Aprobó:** el autor («delete this section… the one of plantilla y tipo de instrucciones»,
  2026-12-15).
- **Decisión:** se quitan los botones «Usar Probabilidad / Fuentes / Sistemas Operativos» y
  `PLANTILLAS_CURSO`. El formulario arranca vacío con la mezcla de tipos por defecto. La prueba
  `crearCurso.test.tsx` ahora comprueba que la sección no aparece.

## D-2026-12-15-03 · Preguntas de la materia y no obvias (F-020)
- **Aprobó:** el autor («añade al harness una sección que evite hacer preguntas demasiado obvias o
  no relacionadas con el curso… se centró en preguntar las fechas de los exámenes», 2026-12-15).
- **Decisión:** `harness/courses/QUESTION-QUALITY.md` es la fuente de verdad de qué se pregunta
  (R1–R11 y dos pruebas: «¿la respondería quien domina el tema sin haber tomado este curso?» y
  «¿la acertaría quien no estudió?»). Las reglas van en el prompt del estudiante, en `SISTEMA` de
  la IA de la app, y el paso de estructura de la app no crea niveles con páginas de logística.
- **Reglas:** no es un filtro por palabras («examen» o «fecha» pueden ser materia); el estudiante
  prefiere menos preguntas antes que relleno. La app no rechaza preguntas por esto: es criterio
  del LLM y de quien revisa el borrador.

## Abiertas (no aplicar hasta que el autor decida)

| ID | Pregunta | Recomendación |
| --- | --- | --- |
| P13 | ¿Barajar las opciones al importar un curso? Hoy solo se barajan los generados por IA; un LLM suele poner la correcta en la misma posición | Barajar `multiple_choice` salvo si una opción dice «todas/ninguna de las anteriores»; `ordering` siempre |
| ~~P14~~ | **Resuelta 2026-12-14:** la base pasó de Sydney a Virginia (`aws-us-east-1`, proyecto Neon `spring-glitter-98232679`). Ida y vuelta 338→88 ms; `responder` 5.5→1.2 s | — |
| P2 | ¿El producto se llama Pixtart o Uolingo? | Pixtart, mientras no se diga otra cosa |
| P4 | ¿PvP v1 con ítems y mascotas? | Sin ítems ni mascotas |
| P5 | ¿Cozy Fantasy reemplaza a Pradera como paleta base? | No; tema de la interfaz aparte |
| P6 | ¿Training cuenta para la racha? | Sí, como «repaso» |
| P7 | ¿Base de datos de desarrollo? | Neon en EE. UU. o solo Docker |
| P8 | ¿Configurar Alembic? | Sí, con una migración base que no cambie tablas |
| P9 | ¿Versión de esquema dentro del JSON? | Campo opcional `version_esquema` |
