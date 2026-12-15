# Calidad de las preguntas: relevantes y no obvias

Fuente de verdad de **qué** se pregunta (F-020). `QUESTION-TYPES.md` dice cómo se califica una
pregunta; este archivo dice si vale la pena hacerla. Si cambian estas reglas, cambian en el mismo
commit este archivo, el prompt de `HARNESS-CURSOS-LLM.md` y `SISTEMA` en
`backend/app/pipeline/prompts.py`. Prueba: `backend/tests/test_calidad_preguntas.py`.

## Por qué existe

Reporte del autor (2026-12-15): un LLM que siguió el harness generó un curso donde una página
preguntaba sobre todo las **fechas de los exámenes** en lugar del contenido de la materia. El
material traía una página de calendario y el LLM la trató como contenido. El prompt pedía «no
inventes datos» y «basa todo en el documento», y el LLM cumplió las dos cosas: las fechas sí
estaban en el documento. Faltaba decir qué parte del documento es materia y qué parte no.

## Las dos pruebas de cada pregunta

Antes de dejar una pregunta, responde estas dos preguntas:

1. **¿Es de la materia?** ¿La respondería bien alguien que domina el tema pero **nunca tomó este
   curso** (otra escuela, otro profesor, otro semestre)? Si no, la pregunta es sobre el curso
   como evento y se quita.
2. **¿Hace pensar?** ¿La acertaría alguien que **no estudió**, solo leyendo el enunciado y las
   opciones? Si sí, es obvia y se reescribe.

## Reglas de relevancia

| ID | Regla | Ejemplo malo | Mejor |
| --- | --- | --- | --- |
| R1 | Pregunta sobre la materia, no sobre la logística del curso: nada de fechas de exámenes o entregas, ponderación o calificación, horario, salón, nombre del profesor o ayudantes, reglas de clase, plataformas, avisos. | «¿Qué día es el segundo parcial?» | «¿Qué pasa con el TLB al cambiar de proceso?» |
| R2 | Las páginas de logística (portada, temario, calendario, forma de evaluar, índice, bibliografía, avisos) no generan preguntas. Solo sirven para saber qué temas pesan más (`importancia`). | Tres preguntas sobre el calendario de la página 2. | Ninguna pregunta de esa página; el tema que el temario marca como más largo recibe más preguntas. |
| R3 | Nada sobre el documento como objeto: número de página, de diapositiva o de capítulo, cuántos temas tiene, qué ejemplo usó el autor, quién escribió el libro o qué edición es. | «¿En qué diapositiva se explica la paginación?» | «¿Qué problema de la segmentación resuelve la paginación?» |
| R4 | Un dato suelto (fecha, nombre, cifra) solo se pregunta si es contenido de la materia y el material lo trata como importante. | «¿En qué año se publicó el libro de texto?» | En un curso de Historia, «¿En qué año cayó Tenochtitlan?» sí vale. |
| R5 | Las preguntas se reparten según el peso de cada tema en el material. Ningún detalle menor ni ninguna página acapara un nivel. | 6 de 8 preguntas de un nivel sobre una nota al pie. | Una pregunta por idea del nivel; lo menor va al repaso rápido. |
| R6 | Si el material casi no tiene contenido de la materia (solo temario o avisos), no se rellena con logística: se avisa al usuario y se generan solo las preguntas que el contenido real permite. | 20 preguntas sobre un temario de una página. | Avisar «el archivo solo trae el temario» y pedir los apuntes. |

## Reglas contra las preguntas obvias

| ID | Regla | Ejemplo malo | Mejor |
| --- | --- | --- | --- |
| R7 | La respuesta no aparece en el enunciado, ni completa ni como la única palabra que se repite en una opción. | «La memoria virtual usa memoria ____ para simular más RAM» con respuesta «virtual». | «Cuando una página no está en RAM, el hardware genera un ____.» (fallo de página) |
| R8 | Los distractores son errores que de verdad comete alguien que estudió a medias: del mismo tema, de la misma categoría y de largo parecido. Nada de opciones de broma, de otro tema ni absurdas. La correcta no es la más larga ni la única con detalles. | ¿Qué algoritmo reemplaza la página usada menos recientemente? «LRU», «Una pizza», «Windows». | «LRU», «FIFO», «Óptimo (Belady)», «Reloj (segunda oportunidad)». |
| R9 | En `true_false`, la afirmación no es una frase copiada tal cual del material. Las falsas cambian algo que importa (una causa, un orden, una condición), no una palabra que delata. Sin «siempre» o «nunca» como pista. | Copiar textual «Un proceso es un programa en ejecución» como verdadera. | «Dos procesos del mismo programa comparten su pila.» (falsa; cada uno tiene la suya) |
| R10 | La mayoría de las preguntas piden aplicar, comparar, predecir o explicar por qué; recordar una definición no basta. El calentamiento puede ser de memoria, pero de contenido de la materia. | Ocho preguntas «¿Qué es X?» seguidas. | «Con estos 4 procesos y quantum 2, ¿cuál termina primero?» |
| R11 | Cada pregunta mide una idea distinta. No se repite la misma pregunta con otras palabras dentro de un nivel ni entre niveles. | «¿Qué es un semáforo?» y «Un semáforo es…» en el mismo nivel. | Una sobre qué es y otra sobre qué pasa si dos procesos hacen `wait` a la vez. |

## Lo que no es una regla

- **No es un filtro por palabras.** «Examen» o «fecha» pueden ser contenido legítimo: el curso de
  `cursos/sistemas-operativos.json` tiene preguntas como «Variante del examen: …», que piden
  resolver un ejercicio real. Lo que manda es la prueba 1, no la palabra.
- **No es inventar.** Si las preguntas buenas no alcanzan el número pedido, se hacen menos
  preguntas antes que rellenar con logística u obviedades (el importador acepta de 1 a 200).

## Lista de revisión (para quien revisa el borrador)

- [ ] Ninguna pregunta habla de fechas, calificaciones, horarios, el profesor o el documento.
- [ ] Ninguna página de temario, calendario o avisos aparece en `fuente_pagina`.
- [ ] Ninguna respuesta se puede adivinar leyendo solo el enunciado y las opciones.
- [ ] Los distractores son errores creíbles del mismo tema.
- [ ] Los temas con más peso en el material tienen más preguntas.
