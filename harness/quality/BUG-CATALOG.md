# Catálogo preventivo de bugs en apps de quiz, repaso y juego

Bugs documentados en apps parecidas (quizzes, flashcards, rachas, juegos web) y la prueba que los
previene en Pixtart. Son `externo` o `riesgo`: no son bugs confirmados aquí hasta que una prueba los
reproduzca (ver `BUG-REGISTRY.md`). Investigación del 2026-12-14; la lista no es exhaustiva.

Fuentes: las marcadas con † se leyeron completas; el resto se conoce por resultados de búsqueda y
conviene abrirlas antes de citarlas en un trabajo formal.

## A. Corrección de respuestas (prioridad máxima)

| ID | Riesgo | Evidencia externa | Prevención en Pixtart |
| --- | --- | --- | --- |
| A1 | Texto idéntico a la vista pero con otra codificación Unicode (NFC/NFD) se califica mal | [Canvas: normalización Unicode](https://community.canvaslms.com/t5/Canvas-Ideas/Languages-Option-to-implement-unicode-normalization-for-answer/idi-p/447514), [Unicode FAQ](https://www.unicode.org/faq/normalization.html) | `normalizar` aplica NFC; cubierto por `test_texto_tolera_nfd_nbsp_y_mayusculas` |
| A2 | Espacio duro (NBSP) o espacios de sobra al pegar | [Canvas: NBSP marca incorrecto](https://community.canvaslms.com/t5/Canvas-Question-Forum/How-to-get-Canvas-to-recognize-a-correct-answer-in-Fill-in/td-p/209080), [Anki: el espacio rompe la comparación](https://forums.ankiweb.net/t/space-causes-a-mismatch/47038) | Cubierto; caracteres invisibles (U+200B) abiertos en BUG-003 |
| A3 | Acentos, mayúsculas y puntuación decididos sin política | [Articulate: correctas marcadas mal](https://community.articulate.com/discussions/articulate-storyline/issue-with-quiz-saying-answers-are-incorrect-when-they-are-correct), [caso real de calificación en español](https://peerlist.io/tlondi/articles/shipping-spanish-exposed-a-grading-bug-that-had-been-failing-englishspeaking-kids-all-along) | Política escrita en `QUESTION-TYPES.md`; BUG-002 y BUG-005 |
| A4 | Teclados móviles que cambian `'` por `’` o `-` por `−` | Comportamiento conocido de la puntuación inteligente de iOS | BUG-003 y BUG-004 |
| A5 | Separador decimal y de miles según el país | — | BUG-001 |
| A6 | Barajar opciones sin remapear la clave | Bug real evitado en Pixtart (`REPORTE-avance.md`) | `test_barajar_conserva_lo_que_es_correcto` y la prueba de punta a punta |
| A7 | Comparar flotantes con `==` | Problema clásico de coma flotante | `EPSILON_NUMERICO`; caso `0.1 + 0.2` cubierto |

## B. Estado de la interfaz

| ID | Riesgo | Evidencia externa | Prevención |
| --- | --- | --- | --- |
| B1 | Doble envío: dos POST por una respuesta, el segundo devuelve error | [React: efectos dos veces en StrictMode](https://blog.openreplay.com/useeffect-runs-twice/), [dos POST por envío](https://dev.to/theuniverseson/my-web-app-fired-two-post-requests-per-submit-the-fix-taught-me-what-react-strictmode-is-actually-hg2) | SOS-001: guarda síncrona con `useRef` y servidor idempotente |
| B2 | Respuestas que llegan fuera de orden pisan el estado más nuevo | [OpenReplay](https://blog.openreplay.com/useeffect-runs-twice/) | Ignorar respuestas de una pregunta que ya no está en pantalla; `AbortController` en efectos |
| B3 | La UI calcula «correcto» por su cuenta y contradice al servidor | — | Regla O2 de `TEST-STRATEGY.md` |
| B4 | Temporizador que sigue o se duplica tras pausar o cambiar de pestaña | — | SOS-002; pruebas con `vi.useFakeTimers()` |
| B5 | El reloj del servidor empieza antes de que la pregunta se vea (explicación, animaciones) y un acierto llega como tiempo agotado | BUG-010 (visto en este proyecto) | El reloj empieza con `POST …/mostrar`; prueba que lee 2 min y responde en 3 s |
| B6 | Una protección arreglada en una pantalla falta en otra que hace lo mismo | BUG-013 (doble clic arreglado en `Jugar`, no en el nivel final) | Toda pantalla que llama `responder` tiene su prueba de doble clic |
| B7 | Un veredicto por tiempo se presenta como «Incorrecto» junto a la opción elegida marcada como correcta | BUG-012 | El servidor dice `tiempo_agotado`; la UI muestra el motivo |
| B8 | La latencia de red o de base se cobra como tiempo del jugador | BUG-015, BUG-016 | Hora de llegada (middleware); el aviso de «mostrar» va antes que la respuesta; reloj detenido y visible mientras se envía |
| B9 | Rutas lentas por consultas repetidas (N+1) con una base lejana | BUG-014 | Tope de consultas por ruta en `test_rendimiento.py` |

## C. Fechas, rachas y repaso

| ID | Riesgo | Evidencia externa | Prevención |
| --- | --- | --- | --- |
| C1 | Racha rota en el cambio de horario (día de 23 o 25 h) | [Candle: «The One-Hour Bug»](https://www.trycandle.app/blog/the-one-hour-bug), [Clozemaster: racha reiniciada a las 23 h](https://forum.clozemaster.com/t/streak-reset-at-11-pm/7776), [guía de rachas y DST](https://dev.to/charlie_brinicombe/streak-timezone-dst-handling-the-complete-implementation-guide-3bja) | Comparar fechas de calendario en zona IANA; test con DST |
| C2 | Día contado en UTC y no en la zona del usuario | [Cursor: racha por día UTC](https://forum.cursor.com/t/time-zone-issue/166050), [Habitify: progreso desplazado por zona](https://intercom.help/habitify-app/en/articles/9388236-effect-on-progress-when-changing-timezone) | Corte de las 04:00 en la zona del perfil (Q73), con test |
| C3 | Guardar un desfase fijo en vez de la zona IANA | [Time zones will break your app](https://dev.to/tl77/time-zones-will-break-your-app-1358) | Guardar el nombre IANA |
| C4 | Una tarjeta repasada vuelve a salir porque la vista no refresca al cambiar el día | [Anki: tarjeta vencida de nuevo tras repasar](https://forums.ankiweb.net/t/scheduling-error/34164) | Training (fase 3): recalcular vencimientos al pedir la sesión, con reloj inyectado |
| C5 | Repaso duplicado tras sincronizar o reintentar | [Anki: registro duplicado](https://forums.ankiweb.net/t/latest-review-not-updating-due-date/43341) | Training: idempotencia por (usuario, pregunta, intento) |

## D. Juego (Phaser dentro de React)

| ID | Riesgo | Evidencia externa | Prevención |
| --- | --- | --- | --- |
| D1 | Dos canvas por montar el juego dos veces | [Stack Overflow: canvas duplicado](https://kiwix.lema.org/stackoverflow.com_en_all_2023-11/questions/73910900/why-are-multiple-canvases-being-made-in-my-phaser-react-app) | `game.destroy(true)` en la limpieza del efecto; test que cuenta `canvas` en el DOM tras montar, desmontar y volver a montar |
| D2 | Listeners que sobreviven a `destroy` | [Foro de Phaser](https://phaser.discourse.group/t/possible-bug-fix-on-game-destroy-for-multiple-phaser-instances/3578) | Contar listeners de `window` antes y después de salir del nivel final |

## E. Harness y proceso (lecciones de equipos que usan agentes)

| ID | Riesgo | Evidencia | Prevención |
| --- | --- | --- | --- |
| E1 | El agente declara terminado algo que no funciona de punta a punta | [Anthropic: harnesses para agentes de larga duración](https://anthropic.com/engineering/effective-harnesses-for-long-running-agents) † | `harness/core/funciones.json` con `pasa` y `evidencia`; una función por sesión |
| E2 | Un `AGENTS.md` enorme que nadie verifica y se desactualiza | [OpenAI: harness engineering](https://openai.com/index/harness-engineering/) † | `AGENTS.md` corto como mapa; `scripts/harness_check.py` valida enlaces y registro |
| E3 | Tests que pasan sin probar nada (oráculo circular, colección vacía) | Caso real en este repo (2026-12-14) | Reglas O1, O4 y 7 de `TEST-STRATEGY.md` |

## F. Hallazgos de la investigación del 2026-12-14

Detalle y fuentes en `harness/design/INVESTIGACION-2026-12-14.md`, sección 4.

| ID | Riesgo | Evidencia externa | Prevención |
| --- | --- | --- | --- |
| F1 | «Mi respuesta debió aceptarse» es el 72 % de los reportes de Duolingo | [Duolingo: user reports](https://blog.duolingo.com/how-user-reports-improve-course-content) | Calificación tolerante (D-04), tablas compartidas y F-017 |
| F2 | Reestructurar un curso marca unidades no estudiadas como completas | [Android Authority](https://androidauthority.com/duolingo-broken-updated-courses-why-i-quit-3686405) | Test: editar un curso publicado no cambia el progreso ganado |
| F3 | Veredicto comunicado solo con rojo y verde | [Xbox XAG 102](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/102), [WCAG 1.4.1](https://accessibility.psu.edu/legibility/contrast/colorcoding) | Icono, texto y nombre accesible; probado en `frontend/src/test/oraculo.test.tsx` |
| F4 | Posición de la respuesta correcta predecible en cursos importados | Sesgo de posición de los LLM (conocido) | Decisión P13 |
