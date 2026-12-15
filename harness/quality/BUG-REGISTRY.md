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

### SOS-002 · Respuesta a tiempo marcada como agotada
- **Estado:** sospecha (sin reproducir) · **Severidad:** alta si se confirma
- **Razonamiento:** el servidor marca timeout si `tiempo_ms` del cliente supera el límite
  (`backend/app/play/servicio.py`, `responder`), y `correcta = correcta and not timeout`. Si el
  cliente cuenta tiempo que el jugador no vio (animaciones, pestaña en segundo plano, pausa),
  una respuesta correcta se muestra como incorrecta.
- **Cómo confirmarlo:** test de `Jugar` con reloj falso: pausar, avanzar el reloj, reanudar,
  responder dentro del tiempo visible y verificar el `tiempo_ms` enviado.

## Arreglados

Las pruebas siguen en la suite como regresión. Decisiones aplicadas: P10, P11 y P12 (2026-12-14).

### BUG-001 · Numérica: «1,000» se enviaba en silencio como 1
- **Estado:** arreglado (2026-12-14) · **Severidad:** alta
- **Causa:** la coma se trataba siempre como decimal, en el frontend y en el backend.
- **Arreglo:** regla P10 en `texto_a_numero` (backend) y `textoANumero` (frontend). Si el texto
  tiene separadores, la pantalla muestra «Se enviará como …» antes de enviar. El editor de
  preguntas usa la misma regla.
- **Prueba:** `frontend/src/test/oraculo.test.tsx` → «BUG-001»; tabla compartida
  `harness/fixtures/numeros.json` en `frontend/src/test/numero.test.ts` y
  `backend/tests/test_correccion_entradas.py`.

### BUG-002 · Los acentos siempre contaban en `fill_text`
- **Estado:** arreglado (2026-12-14) · **Severidad:** media
- **Arreglo (P11):** en `fill_text` los acentos no cuentan por defecto; la ñ sí cuenta (año ≠ ano).
  En `fill_code` siguen contando.
- **Prueba:** `harness/fixtures/correccion.json` («paris», «el ano») en
  `backend/tests/test_correccion_entradas.py` y `frontend/src/test/correccion.test.ts`.

### BUG-003 · Caracteres invisibles y apóstrofo tipográfico rechazaban respuestas correctas
- **Estado:** arreglado (2026-12-14) · **Severidad:** media
- **Arreglo:** `limpiar` quita la categoría Unicode `Cf` y unifica comillas tipográficas.
- **Prueba:** `backend/tests/test_oraculo_correccion.py` → `test_bug_003_caracter_invisible`,
  `test_bug_003_apostrofo_tipografico`.

### BUG-004 · Numérica: el signo menos tipográfico (−) no se aceptaba
- **Estado:** arreglado (2026-12-14) · **Severidad:** baja
- **Prueba:** `backend/tests/test_oraculo_correccion.py` → `test_bug_004_menos_tipografico`.

### BUG-005 · Puntuación final y espacios dentro del código
- **Estado:** arreglado (2026-12-14) · **Severidad:** media
- **Arreglo (P12):** `fill_text` ignora puntuación al inicio y al final (`¿París?`); `fill_code`
  ignora espacios junto a operadores (`x=1` = `x = 1`) pero no entre palabras (`returnx` ≠
  `return x`).
- **Prueba:** `harness/fixtures/correccion.json` en las dos suites.

### BUG-006 · Doble envío: error rojo junto a una respuesta correcta (antes SOS-001)
- **Estado:** arreglado (2026-12-14) · **Severidad:** alta
- **Reproducción:** dos clics en «Responder» en el mismo instante mandaban dos POST; el servidor
  respondía 409 «Ya respondiste esa pregunta» al segundo y la interfaz lo mostraba como error.
- **Arreglo:** guarda síncrona con `useRef` en `frontend/src/pages/Jugar.tsx`, atada a
  «intento:pregunta»; y el servidor es idempotente: repetir devuelve el primer veredicto con
  `repetida: true`, sin cobrar vida ni dar XP.
- **Prueba:** `frontend/src/test/dobleEnvio.test.tsx`;
  `backend/tests/test_oraculo_correccion.py` → `test_bug_006_*`.

### BUG-007 · El modo simulado y la demo calificaban distinto que el servidor
- **Estado:** arreglado (2026-12-14) · **Severidad:** media
- **Observado:** `frontend/src/api/mock.ts` ignoraba mayúsculas en `fill_code`, y
  `frontend/src/nivel-final/demo.ts` tenía su propia comparación.
- **Arreglo:** ambos usan `frontend/src/lib/correccion.ts`, probado con la misma tabla que el
  backend.
- **Prueba:** `frontend/src/test/correccion.test.ts`.

### BUG-008 · Iniciar un nivel dos veces a la vez daba 500 y un error rojo
- **Estado:** arreglado (2026-12-14) · **Severidad:** alta
- **Encontrado:** al correr la app real en el navegador. React StrictMode manda dos `iniciar`
  simultáneos; los dos leían «sin partida en curso» y el segundo chocaba con la restricción
  UNIQUE de `juego_tarjetas` → 500, aunque la partida sí se había creado. También puede pasar
  con dos toques o dos pestañas.
- **Arreglo:** `backend/app/play/router.py` captura `IntegrityError`, deshace y retoma la partida
  que creó la otra petición (misma respuesta).
- **Prueba:** `backend/tests/test_oraculo_correccion.py` → `test_bug_008_iniciar_dos_veces_a_la_vez_no_da_500`.

### BUG-009 · Un error del servidor sin JSON se mostraba como «not valid JSON»
- **Estado:** arreglado (2026-12-14) · **Severidad:** media
- **Observado:** con un 500 en texto plano, la pantalla decía «Unexpected token 'I', "Internal S"…
  is not valid JSON».
- **Arreglo:** `frontend/src/api/cliente.ts` muestra «El servidor tuvo un problema (error 500)…».
- **Prueba:** `frontend/src/test/clienteErrores.test.ts`.

