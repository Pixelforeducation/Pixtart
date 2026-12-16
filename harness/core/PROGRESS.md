# Progreso

Bitácora de sesiones, la más reciente arriba. Cada entrada: qué cambió, cómo se verificó (salida
real de `make verify`) y qué queda pendiente.








## 2026-12-16 · Licencia MIT

- Se agregó la licencia MIT con la autorización del equipo.
- Verificación con `make verify` en una copia limpia: harness y Ruff OK, 915 pruebas de
  backend aprobadas y 1 omitida, 249 pruebas de frontend en 26 archivos y build correcto.
- Pendiente: desplegar una demo pública con backend y base de datos propios.

## 2026-12-15 · Demo del frontend en GitHub Pages

- GitHub Pages solo sirve estáticos: se publica la demo con la API simulada (`VITE_MOCK=1`), no el
  juego completo. Workflow `.github/workflows/pages.yml` (push a `main` o manual); `npm run build:demo`
  compila y copia `index.html` a `404.html` para que las rutas de React Router funcionen en Pages.
- Base configurable: `vite.config.ts` usa `PIXTART_BASE` (por defecto `/`, Docker y local no cambian).
  Nuevo `frontend/src/publico.ts` (`publico()` antepone `BASE_URL`); lo usan los sprites, fondos,
  nivel final, `Auth`, el registro del SW y el `basename` del router. `sw.js` calcula sus rutas desde
  su alcance (caché `pixtart-v2`); `manifest.webmanifest` usa rutas relativas.
- Verificado a mano: build con `PIXTART_BASE=/Pixtart/` servido bajo `/Pixtart/`: HTML, CSS (9-slice),
  sprites, nivel final, `sw.js` y manifest responden 200; sin rutas `/sprites`… absolutas en el
  bundle; Chrome headless muestra el login con sprites y bordes.
- `make verify`: harness OK, ruff OK, pytest 916, vitest 26 archivos / 249, build OK.
- Pendiente: activar *Settings → Pages → Source: GitHub Actions* en el repo; el workflow solo
  corre al llegar a `main`. Sin prueba automática de la base `/Pixtart/`.

## 2026-12-15 · Preguntas de la materia y no obvias (F-020)

- Reporte del autor: un LLM que siguió el harness preguntó sobre todo las fechas de los exámenes de
  una página de calendario. El prompt pedía «basa todo en el documento» y las fechas sí estaban;
  faltaba decir qué parte del documento es materia.
- Nuevo `harness/courses/QUESTION-QUALITY.md`: reglas R1–R11 (relevancia y nada obvio), dos pruebas
  por pregunta, ejemplos malo → mejor y lista de revisión. Decisión D-2026-12-15-03.
- Las reglas entran al prompt de `HARNESS-CURSOS-LLM.md` (con «menos preguntas antes que relleno»)
  y a `SISTEMA` de la IA de la app; su paso de estructura ya no crea niveles con páginas de
  logística. `VERSION_PROMPT` 2026-12-15.2. Enlazado desde `AGENTS.md`, `harness/README.md`,
  `AGENT-WORKFLOW.md` y `QUESTION-TYPES.md`.
- No es un filtro por palabras: el curso de SO tiene preguntas buenas con «Variante del examen».
- Pruebas: `backend/tests/test_calidad_preguntas.py` (27). Antes del cambio fallaban 23; quitar el
  bloque de `SISTEMA` y el aviso de la estructura hace fallar 12.
- `make verify`: harness OK, ruff OK, pytest 914, vitest 25 archivos / 247, build OK.
- Pendiente: la app no avisa al revisar el borrador si una pregunta parece de logística; probar
  el prompt nuevo con un PDF real que traiga calendario.

## 2026-12-15 · Curso de SO en JSON con la plantilla completa; sin plantillas en «Crear curso»

- `cursos/sistemas-operativos.json` (325 KB, 4 secciones, 35 conceptos, 200 preguntas), generado por
  `scripts/curso_so_harness.py`: parte de la conversión ya verificada y agrega diagramas en texto
  numerados como los pasos (antes eran una frase sacada del SVG; 14 conceptos no tenían) y 33
  analogías con «dónde se rompe». Las preguntas no cambian (prueba compara con la base).
- Quitada la sección «Plantillas de tipos e instrucciones» de «Crear curso» (D-2026-12-15-02).
- Pruebas: `test_curso_so_harness.py` (al día con el script, plantilla, preguntas idénticas,
  importación por la API con 200 válidas); `crearCurso.test.tsx` comprueba que ya no hay plantillas.

## 2026-12-15 · Plantilla de teoría en el harness y teoría generada por la IA (F-019)

- Nuevo `harness/courses/THEORY.md`: la plantilla del repositorio de estudio del autor (CLAUDE.md
  §4: frase → por qué → analogía con dónde se rompe → pasos «actor → acción → qué cambia» con
  diagrama numerado → costo → trampas → respuesta modelo → ponte a prueba), el aprendizaje
  dirigido por preguntas, qué va visible y qué plegado, y una lista de revisión. Enlazado desde
  `AGENTS.md`, `harness/README.md` y `AGENT-WORKFLOW.md`. Decisión D-2026-12-15-01.
- `HARNESS-CURSOS-LLM.md`: el prompt pide la plantilla paso a paso; respuesta modelo de 5 a 8 líneas
  (decía 3 a 5, el repositorio pide 5–8).
- Faltaba: un curso generado con la IA de la app no traía teoría. Ahora la llamada de preguntas de
  cada nivel devuelve de 1 a 3 conceptos (7 llamadas, igual que antes); se guardan con el mismo
  modelo que la importación y el que no cumple se descarta.
- Encontrado por la prueba antes de entrar: con topes en el esquema de la llamada, un concepto con
  40 pasos invalidaba la respuesta entera y el curso terminaba en error. Los topes quedan solo en
  Pydantic (por concepto).
- Panel: los saltos de línea se perdían (un diagrama en texto salía en un renglón). Diagrama en
  `<pre>` y `pre-line` en los textos.
- `make verify`: harness OK, ruff OK, pytest 883, vitest 25 archivos / 247, build OK.
- Pendiente: la teoría generada no se puede editar desde la revisión del borrador; el curso de SO
  sembrado conserva sus diagramas de una línea (vienen de los SVG de la página).

## 2026-12-14 · Teoría antes de jugar (F-018) y tiempo agotado

- Tiempo agotado (reporte del autor): **no se reprodujo**. Navegador contra Docker: a los 17 s se
  envía `respuesta: null`, la caja sale roja «Se acabó el tiempo» y se pierde una vida; en el
  nivel final, «El monstruo te golpea». Nueva matriz `tiempoAgotado.test.tsx` (sin tocar nada,
  con la correcta seleccionada sin enviar, marca de progreso). El modo simulado ya devuelve
  `tiempo_agotado`. La mascota decía «No pasa nada» aunque cuesta vida: ahora «Cuenta como error».
- Teoría: esquema (`teoria` por sección, `conceptos` por nivel), tabla `conceptos_teoria`,
  `GET /cursos/{id}/teoria`, panel al tocar el nivel y botón por sección. 422 con el motivo.
- `scripts/curso_desde_estudio.py` convierte la página de estudio de SO del autor: 35 conceptos,
  200 preguntas (33 `match`/`multi` omitidas), sembrado y publicado en la cuenta de prueba.
- `make verify`: harness OK, ruff OK, pytest 871, tsc OK, vitest 25 archivos / 246, build OK.

## 2026-12-14 · Base de Neon movida a Virginia

- Proyecto nuevo `spring-glitter-98232679` (`aws-us-east-1`, Postgres 18). El de Sydney
  (`dry-pond-51228299`) sigue intacto. Se empezó limpio: tablas y cuenta de prueba.
- Ida y vuelta 338→88 ms. En Docker: `responder` 5.5→1.2 s, `iniciar` 7.7→1.5 s.
- `usuario_prueba` ahora también rellena las vidas (antes quedaban las de la última partida).

## 2026-12-14 · Envíos lentos y reloj que no se detenía (BUG-014 a 016)

- Medido contra Neon: 338 ms por consulta (Sydney); `responder` 5.5 s, `iniciar` 7.7 s.
- BUG-014: árbol del curso leído dos veces y N+1 por sección. Memoria por sesión y joins:
  responder 19→12 consultas, iniciar 24→17. Tope por ruta en `test_rendimiento.py`.
  En Docker contra Neon: responder 2.8–4.0 s (antes 5.5 s).
- BUG-015: la hora del servidor se toma al llegar la petición (middleware), no tras leer la base.
- BUG-016: la respuesta espera al `mostrar` pendiente; la pantalla dice «el reloj está detenido»
  mientras se envía.
- Navegador contra el Docker nuevo: 21 s leyendo la explicación y la P2 (15 s) sale «¡Correcto!».
- Pendiente P14: mover Neon a EE. UU. (la causa de fondo de la lentitud).

## 2026-12-14 · Aciertos que salían rojos en opción múltiple (BUG-010 a 013)

- Reporte del autor: en el nivel final elige la opción correcta, la opción se marca como correcta,
  pero el cuadro sale rojo y el monstruo ataca.
- Causa (BUG-010): el reloj del servidor empezaba al responder la pregunta anterior; leer la
  explicación y las animaciones consumían el tiempo de la siguiente. Nueva ruta `…/mostrar`.
- Encontrados al investigar: BUG-011 (sin margen para el tiempo del navegador), BUG-012 (el veredicto
  por tiempo decía «Incorrecto»; ahora `tiempo_agotado` y «Se acabó el tiempo») y BUG-013 (doble
  clic en el nivel final mandaba dos respuestas).
- Cada uno con prueba que falla sin el arreglo (mutación comprobada en el frontend).
- En la app real contra Neon: 25 s leyendo la explicación y la P2 (19 s) respondida bien sale
  «¡Correcto!»; `mostrar` 204 antes de cada `responder`; sin errores JS.
- `make verify`: 851 pruebas de backend, 234 de frontend, build OK.

## 2026-12-14 · Cuenta de prueba llena en Neon

- `backend/app/ejemplo/usuario_prueba.py`: crea o rellena una cuenta con 100 000 monedas, 99 de
  cada consumible, todos los equipables y mascotas, paletas desbloqueadas, Nox activa y el curso
  de ejemplo. Es idempotente y pide `--confirmar` porque escribe en `DATABASE_URL`.
  Prueba: `backend/tests/test_usuario_prueba.py`.
- En Neon (proyecto Pixtart, rama production) se crearon las tablas con `app.core.crear_tablas`
  y la cuenta `prueba@pixtart.mx`. La contraseña no se guarda en el repo.
- Se comprobó con login real contra Neon y `GET /api/juego/estado`, y en el navegador (Perfil).
- El Docker en marcha usa su Postgres local, no Neon: su contenedor es anterior al cambio de `.env`.

## 2026-12-14 · App real en el navegador (Chrome headless)

API (puerto 8100, SQLite temporal) y Vite (puerto 5180) con un curso de 4 preguntas; un guion
de Playwright jugó el nivel como una persona.

**Resultado:** `1,000`, `paris.` y `x=1` se califican correctos; dos clics simultáneos mandan
un solo POST; 0 alertas de error; 0 errores de JavaScript.

**Bugs que solo aparecieron al correr la app:** BUG-008 (500 por dos `iniciar` simultáneos) y
BUG-009 (mensaje «not valid JSON»). Además, el aviso «Se enviará como 1,000» repetía lo escrito;
ahora muestra «1000».

**Lección:** las pruebas unitarias no cubrían la concurrencia de StrictMode. Esto justifica F-010
(Playwright en `make verify`).

## 2026-12-14 · Investigación, pruebas por propiedades, esquema del curso e IA_SERVIDOR

**Qué cambió**
- `harness/design/INVESTIGACION-2026-12-14.md`: fondos, color, personajes interactivos, bugs de
  apps parecidas y tecnología, con fuentes y marca de fiabilidad.
- Pruebas por propiedades: Hypothesis (backend) y fast-check (frontend), ambas como
  dependencias de desarrollo.
- F-011: esquema `harness/schemas/curso-v1.schema.json` generado desde Pydantic, con prueba de
  sincronía, y cursos de ejemplo válidos e inválidos.
- F-012: `IA_SERVIDOR=false` por defecto. `obtener_key_descifrada` devuelve None y `POST /api/keys`
  responde 403; las keys guardadas se conservan. Hay un test que limita qué módulos pueden crear
  clientes de IA. La suite general corre con `IA_SERVIDOR=true` (conftest) para seguir probando
  esos flujos con `LLMFalso`.
- El veredicto de cada opción tiene nombre accesible (WCAG 1.4.1).

**Mutaciones:** forzar el punto como decimal → fast-check da el contraejemplo 100000 en de-DE y
es-ES.

**Lección:** Vitest no revisa tipos; un test con una prop inexistente pasó en Vitest y lo atrapó
`tsc` dentro de `make verify`. Por eso verify incluye tsc.

**Hallazgo sin decidir:** la importación no baraja opciones (P13 en DECISIONS).

**Verificación (`make verify`, salida real)**
```text
harness_check: OK
All checks passed!
842 passed in 27.11s
 Test Files  22 passed (22)
      Tests  224 passed (224)
verificar: TODO EN VERDE
```

**Pendiente:** F-008 (SOS-002), F-010 (Playwright), F-014 a F-017, decisión P13.

## 2026-12-14 · Arreglo de calificación (P10–P12) y doble envío

**Qué cambió**
- `backend/app/game/correccion.py`: `limpiar` (invisibles, comillas), `texto_a_numero` (regla
  P10), `fill_text` sin acentos ni puntuación de borde, `fill_code` sin espacios junto a operadores.
- `frontend/src/lib/numero.ts` y `frontend/src/lib/correccion.ts`: mismas reglas en el cliente.
  La numérica muestra «Se enviará como …»; el editor, el modo simulado y la demo las usan.
- `responder` idempotente en el servidor y guarda síncrona en `Jugar.tsx` (BUG-006).
- Tablas compartidas `harness/fixtures/numeros.json` y `harness/fixtures/correccion.json`, que
  corren en pytest y en Vitest.

**Bugs:** BUG-001 a BUG-007 arreglados. SOS-001 se confirmó (dos POST) y pasó a BUG-006.
SOS-002 sigue abierto.

**Mutaciones:** quitar la regla de miles y bajar a minúsculas el código en el frontend → 8 fallos;
quitar la guarda `useRef` → la prueba de doble envío falla (2 POST).

**Contrato:** `test_play.py` pedía 409 al repetir; se reemplazó por la comprobación del nuevo
contrato (200, `repetida`, sin XP ni vida extra). `CONTRATO.md` actualizado.

**Verificación (`make verify`, salida real)**
```text
harness_check: OK
All checks passed!
825 passed in 26.14s
 Test Files  21 passed (21)
      Tests  217 passed (217)
verificar: TODO EN VERDE
```

## 2026-12-14 · Rama `harness-pruebas`: harness de pruebas y oráculos de corrección

**Qué cambió**
- `AGENTS.md` reescrito como mapa corto que apunta a `harness/`.
- Harness nuevo: flujo de trabajo, decisiones, definición de terminado, lista de funciones
  (`funciones.json`), estrategia de pruebas con reglas de oráculo O1–O5, registro de bugs, catálogo
  de bugs típicos con fuentes y contrato de calificación por tipo de pregunta.
- `HARNESS-CURSOS-LLM.md`: límite corregido a 1–200 preguntas y reglas para que el LLM escriba
  respuestas que no se califiquen mal (variantes, números sin separador de miles, autorrevisión).
- Pruebas nuevas: `backend/tests/test_oraculo_correccion.py` (ida y vuelta pura y de punta a punta
  por la API), `frontend/src/test/oraculo.test.tsx`, `backend/tests/test_harness.py`.
- `scripts/verificar.sh`, `scripts/harness_check.py` y `Makefile` (`make verify`).

**Bugs encontrados:** BUG-001 a BUG-005 confirmados; SOS-001 y SOS-002 como sospechas. Ninguno se
arregló en esta sesión: quedan como `xfail(strict=True)` / `it.fails` o con decisión pendiente.

**Lección registrada:** el primer oráculo era circular (usaba la clave ya barajada) y no detectó un
bug inyectado. Se rehízo para responder por el texto del autor; con la mutación fallan 15 pruebas.
El verificador del harness también se probó con 3 mutaciones; la primera versión dejaba pasar una.

**Verificación (`make verify`, salida real)**
```text
harness_check: OK
All checks passed!
728 passed, 3 xfailed in 26.08s
 Test Files  18 passed (18)
      Tests  148 passed (148)
verificar: TODO EN VERDE
```

**Pendiente:** F-005 a F-012 en `funciones.json`; decisiones P10–P12 del autor; sin commit todavía.
