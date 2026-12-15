# Registro de bugs

Cada incidencia tiene un ID estable. Un bug **confirmado** tiene una prueba que lo reproduce y que
hoy falla a propósito (`xfail(strict=True)` en pytest, `it.fails` en Vitest). Quien lo arregla quita
esa marca **en el mismo commit** y cambia el estado a `arreglado`. `scripts/harness_check.py` falla
si un bug confirmado no nombra una prueba que exista.

Origen: `confirmado` (reproducido en este repo) · `sospecha` (razonamiento sobre el código, sin
reproducir) · `externo` (documentado en otras apps; ver `BUG-CATALOG.md`). Una sospecha nunca se
presenta como bug confirmado.

Severidad: `alta` (califica mal o pierde progreso) · `media` (confunde, se puede rodear) · `baja`.

## Abiertos

### BUG-001 · Numérica: «1,000» se envía en silencio como 1
- **Estado:** confirmado · **Severidad:** alta · **Encontrado:** 2026-12-14
- **Pasos:** pregunta `numeric` con respuesta 1000 → escribir `1,000` → Enviar.
- **Esperado:** se califica como 1000, o se pide aclarar antes de enviar.
- **Observado:** el frontend convierte con `Number(v.replace(",", "."))` y envía `1`; el backend
  hace lo mismo con texto (`_a_numero`). Resultado: «Incorrecto» con una respuesta correcta.
- **Causa:** la coma se trata siempre como decimal. En México la coma separa miles.
- **Decisión pendiente (P10):** regla de coma y punto. Propuesta: coma decimal solo si no hay punto
  y no coincide con el patrón de miles `^\d{1,3}(,\d{3})+$`; en caso ambiguo, la UI muestra
  «Se enviará: 1000» antes de confirmar.
- **Prueba:** `frontend/src/test/oraculo.test.tsx` → «BUG-001».

### BUG-002 · Los acentos siempre cuentan en `fill_text`
- **Estado:** confirmado · **Severidad:** media · **Encontrado:** 2026-12-14
- **Observado:** la clave `París` rechaza `Paris`. `corregir(..., ignorar_acentos=...)` existe pero
  ninguna ruta lo activa (`backend/app/game/correccion.py:67`).
- **Decisión pendiente (P11):** ignorar acentos por defecto, por curso o nunca. Mientras tanto,
  `harness/courses/QUESTION-TYPES.md` exige listar la variante sin acento cuando no cambia el
  significado.
- **Prueba:** se escribe con la decisión (el comportamiento esperado depende de P11).

### BUG-003 · Caracteres invisibles y apóstrofo tipográfico rechazan respuestas correctas
- **Estado:** confirmado · **Severidad:** media · **Encontrado:** 2026-12-14
- **Observado:** `Par​ís` (espacio de ancho cero, típico al pegar) y `it’s` (el teclado de
  iOS cambia `'` por `’`) se califican incorrectos contra `París` e `it's`.
- **Arreglo propuesto:** en `normalizar`, quitar caracteres de formato (categoría Unicode `Cf`) y
  unificar comillas y apóstrofos tipográficos con las rectas. Aplica a `fill_text`; en `fill_code`
  solo los invisibles.
- **Pruebas:** `backend/tests/test_oraculo_correccion.py` → `test_bug_003_caracter_invisible`,
  `test_bug_003_apostrofo_tipografico`.

### BUG-004 · Numérica: el signo menos tipográfico (−) no se acepta
- **Estado:** confirmado · **Severidad:** baja · **Encontrado:** 2026-12-14
- **Observado:** `−2` (U+2212, común al copiar de un PDF) es incorrecto contra `-2`.
- **Arreglo propuesto:** reemplazar U+2212 por `-` en `_a_numero` y en el campo del frontend.
- **Prueba:** `backend/tests/test_oraculo_correccion.py` → `test_bug_004_menos_tipografico`.

### BUG-005 · Puntuación final y espacios dentro del código
- **Estado:** confirmado · **Severidad:** media · **Encontrado:** 2026-12-14
- **Observado:** `París.` es incorrecto contra `París`; en `fill_code`, `x=1` es incorrecto contra
  `x = 1`.
- **Decisión pendiente (P12):** ignorar puntuación final en `fill_text` y espacios alrededor de
  operadores en `fill_code`. Mientras tanto, el harness de cursos exige listar variantes.
- **Prueba:** se escribe con la decisión.

### SOS-001 · Doble envío: error en rojo junto a una respuesta correcta
- **Estado:** sospecha (sin reproducir) · **Severidad:** alta si se confirma
- **Razonamiento:** `responder` en `frontend/src/pages/Jugar.tsx` se protege con el estado
  `enviando`, que se lee del cierre del render anterior. Dos disparos en el mismo tick (clic y Enter,
  o clic justo cuando el temporizador llama `onAgotado`) pueden enviar dos veces. El servidor
  rechaza el segundo con «Ya respondiste esa pregunta» y la UI lo muestra con `role="alert"`,
  aunque el primero fue correcto.
- **Cómo confirmarlo:** test de `Jugar` con una API falsa que tarda en responder; disparar
  `responder` dos veces sin esperar entre ellas; esperar un solo POST y ningún error visible.
- **Arreglo si se confirma:** guarda con `useRef` (síncrona) además del estado, y en el servidor
  responder de forma idempotente la misma pregunta con el mismo veredicto.

### SOS-002 · Respuesta a tiempo marcada como agotada
- **Estado:** sospecha (sin reproducir) · **Severidad:** alta si se confirma
- **Razonamiento:** el servidor marca timeout si `tiempo_ms` del cliente supera el límite
  (`backend/app/play/servicio.py`, `responder`), y `correcta = correcta and not timeout`. Si el
  cliente cuenta tiempo que el jugador no vio (animaciones, pestaña en segundo plano, pausa),
  una respuesta correcta se muestra como incorrecta.
- **Cómo confirmarlo:** test de `Jugar` con reloj falso: pausar, avanzar el reloj, reanudar,
  responder dentro del tiempo visible y verificar el `tiempo_ms` enviado.

## Arreglados

Ninguno todavía.
