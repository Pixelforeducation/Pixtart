# Tipos de pregunta: contrato y cómo se califican

Fuente de verdad del comportamiento **actual**. Si el código cambia, este archivo cambia en el mismo
commit. Código: `backend/app/game/correccion.py` (calificación), `backend/app/pipeline/validacion.py`
(validación), `backend/app/pipeline/esquemas.py` (importación), `frontend/src/components/Pregunta.tsx`
(entrada del jugador).

Una pregunta inválida (`valida = false`) nunca se sirve en el juego.

| Tipo | `respuesta` | `opciones` | Cómo se califica hoy |
| --- | --- | --- | --- |
| `multiple_choice` | entero, índice desde 0 | lista, mínimo 3 | igualdad de índice. Se barajan al guardar y la clave se remapea |
| `true_false` | booleano (`true`/`false`, nunca texto) | — | igualdad de booleano |
| `fill_text` | lista de textos aceptados | — | NFC, espacios colapsados (incluye NBSP), sin distinguir mayúsculas. **Los acentos cuentan** (BUG-002). La puntuación cuenta (BUG-005) |
| `fill_code` | lista de textos aceptados | — | como `fill_text` pero **distingue mayúsculas**. Los espacios internos cuentan salvo que se colapsan varios en uno (BUG-005) |
| `numeric` | número; `tolerancia` opcional (0 por defecto) | — | `|x − r| ≤ tolerancia + 1e-9`. El texto `3,5` vale 3.5. `1,000` vale 1 (BUG-001). `−2` tipográfico no se acepta (BUG-004). No acepta fracciones ni `%` |
| `ordering` | lista con el orden correcto de índices | lista, mínimo 2 | igualdad exacta de la lista. Se barajan al guardar y la clave se remapea |
| `open`, `math_problem`, `proof` | texto de referencia | — | autoevaluación del jugador: envía `{"autoevaluacion": true}` o `false` |

## Reglas para quien escribe preguntas (personas o LLM)

Estas reglas evitan falsos «Incorrecto» mientras las decisiones P10–P12 siguen abiertas:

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

## Política pendiente (decisiones del equipo)

| ID | Pregunta | Propuesta |
| --- | --- | --- |
| P10 | ¿Cómo se interpreta la coma en números? | Decimal si no hay punto y no parece separador de miles; si es ambiguo, la UI confirma el valor |
| P11 | ¿Los acentos cuentan en `fill_text`? | No cuentan por defecto; el autor puede exigirlos por pregunta |
| P12 | ¿Puntuación final y espacios en código? | Ignorar puntuación final en `fill_text` y espacios alrededor de operadores en `fill_code` |
