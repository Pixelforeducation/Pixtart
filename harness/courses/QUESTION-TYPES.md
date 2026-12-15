# Tipos de pregunta: contrato y cómo se califican

Fuente de verdad del comportamiento **actual**. Si el código cambia, este archivo cambia en el mismo
commit. Código: `backend/app/game/correccion.py` (calificación), `backend/app/pipeline/validacion.py`
(validación), `backend/app/pipeline/esquemas.py` (importación), `frontend/src/components/Pregunta.tsx`
(entrada del jugador).

Una pregunta inválida (`valida = false`) nunca se sirve en el juego.

Casos de ejemplo ejecutables, compartidos por backend y frontend: `harness/fixtures/correccion.json`
y `harness/fixtures/numeros.json`. Si cambias una regla, cambia primero esa tabla.

En todos los textos se aplica primero `limpiar`: NFC, se quitan caracteres invisibles (Unicode
`Cf`, p. ej. U+200B), las comillas tipográficas pasan a rectas y los espacios (incluido NBSP) se
colapsan.

| Tipo | `respuesta` | `opciones` | Cómo se califica |
| --- | --- | --- | --- |
| `multiple_choice` | entero, índice desde 0 | lista, mínimo 3, sin repetidas | igualdad de índice. Se barajan al guardar y la clave se remapea |
| `true_false` | booleano (`true`/`false`, nunca texto) | — | igualdad de booleano |
| `fill_text` | lista de textos aceptados | — | sin distinguir mayúsculas **ni acentos** (la ñ sí cuenta: año ≠ ano); se ignora la puntuación al inicio y al final (`¿París?`, `París.`) |
| `fill_code` | lista de textos aceptados | — | **distingue mayúsculas y acentos**; ignora espacios junto a operadores y signos (`x=1` = `x = 1`, `print( 'a' )` = `print('a')`) pero no entre palabras (`returnx` ≠ `return x`) |
| `numeric` | número; `tolerancia` (0 por defecto) | — | `|x − r| ≤ tolerancia + 1e-9`, leyendo el texto con la regla P10 (abajo). No acepta fracciones ni `%` |
| `ordering` | lista con el orden correcto de índices | lista, mínimo 2, sin repetidas | igualdad exacta de la lista. Se barajan al guardar y la clave se remapea |
| `open`, `math_problem`, `proof` | texto de referencia | — | autoevaluación del jugador: envía `{"autoevaluacion": true}` o `false` |

### Lectura de números (P10)

- Los espacios (también NBSP y espacio fino) se ignoran: `1 000` = 1000. `−` vale como `-`.
- Con coma **y** punto, el que aparece al final es el decimal: `1,234.5` = `1.234,5` = 1234.5.
- Solo comas: si forman grupos de miles (`1,000`, `12,345,678`) son miles; si no, coma decimal
  (`3,5` = 3.5). Ojo: `1,500` es mil quinientos.
- Solo puntos: varios grupos de tres (`1.000.000`) son miles; si no, punto decimal (`1.000` = 1).
- Si el texto tiene separadores, la pantalla muestra «Se enviará como …» antes de enviar.

### Respuestas repetidas

Responder dos veces la misma pregunta devuelve el primer veredicto con `repetida: true`, sin
cobrar vida ni dar XP otra vez (BUG-006).

## Reglas para quien escribe preguntas (personas o LLM)

Estas reglas son para que una respuesta correcta se califique bien. Qué vale la pena preguntar
(de la materia y no de la logística del curso, nada obvio) está en `QUESTION-QUALITY.md`.

El calificador ya tolera acentos, puntuación final, espacios en código y separadores de miles.
Aun así, estas reglas evitan los casos que ninguna normalización cubre:

1. **`fill_text`: lista todas las variantes aceptables.** Con y sin acento si no cambia el
   significado (`["París", "Paris"]`), singular y plural si ambos valen, sin punto final.
2. **`fill_code`: una variante por cada forma de espaciado razonable** (`["x = 1", "x=1"]`) y por
   cada comilla válida (`["print('a')", "print(\"a\")"]`).
3. **`numeric`: valores sin separador de miles** y una `tolerancia` explícita cuando hay redondeo.
   Si la respuesta es 1000, el enunciado pide «escribe el número sin comas».
4. **No uses `numeric` para fracciones o porcentajes** si no indicas el formato decimal esperado en
   el enunciado («escribe 0.5, no 1/2»).
5. **`multiple_choice` y `ordering`: textos distintos entre sí.** La validación ya marca inválida
   una pregunta con opciones repetidas (tras normalizar), y una pregunta inválida no se juega.
6. **Distractores claramente falsos según la fuente**, no «casi correctos» por redacción.
7. **Una sola respuesta defendible.** Si hay dos interpretaciones válidas, usa `open` o reescribe.

## Decisiones aplicadas

P10, P11 y P12 se aprobaron el 2026-12-14 con las propuestas del harness; ver
`harness/core/DECISIONS.md`.
