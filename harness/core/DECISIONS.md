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

## Abiertas (no aplicar hasta que el autor decida)

| ID | Pregunta | Recomendación |
| --- | --- | --- |
| P13 | ¿Barajar las opciones al importar un curso? Hoy solo se barajan los generados por IA; un LLM suele poner la correcta en la misma posición | Barajar `multiple_choice` salvo si una opción dice «todas/ninguna de las anteriores»; `ordering` siempre |
| P14 | ¿Mover la base de Neon de Sydney a una región de EE. UU.? Cada consulta cuesta 338 ms desde aquí y enviar una respuesta hace 12 (BUG-014) | Crear el proyecto en `aws-us-east-1` (o la región más cercana a los jugadores) y copiar los datos; no se hace sin el autor |
| P2 | ¿El producto se llama Pixtart o Uolingo? | Pixtart, mientras no se diga otra cosa |
| P4 | ¿PvP v1 con ítems y mascotas? | Sin ítems ni mascotas |
| P5 | ¿Cozy Fantasy reemplaza a Pradera como paleta base? | No; tema de la interfaz aparte |
| P6 | ¿Training cuenta para la racha? | Sí, como «repaso» |
| P7 | ¿Base de datos de desarrollo? | Neon en EE. UU. o solo Docker |
| P8 | ¿Configurar Alembic? | Sí, con una migración base que no cambie tablas |
| P9 | ¿Versión de esquema dentro del JSON? | Campo opcional `version_esquema` |
