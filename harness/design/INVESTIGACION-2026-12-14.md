# Investigación: fondos, color, personajes, bugs y tecnología (2026-12-14)

Investigación independiente para Pixtart (juego educativo pixel-art). Complementa
`../design/investigacion/` (arte, escenas, juego-ui, nivel-final), que no cubría teoría del color
con evidencia, personajes interactivos ni bugs.

**Fiabilidad.** Cada fuente lleva una marca:
- **[P]** fuente primaria: el equipo que lo hizo, un estándar o un estudio revisado.
- **[G]** guía de practicante reconocido.
- **[V]** material de un proveedor o con intereses comerciales; úsalo con cautela.

Todas se conocen por resultados de búsqueda; ábrelas antes de citarlas formalmente.

**Regla vigente (D-2026-12-14-02):** nada de lo de aquí entra si rompe una prueba o hace que un
veredicto se lea mal. Lo visual sirve a la corrección, no al revés.

---

## 1. Fondos

### Qué dicen los expertos
- **Varias capas simples mejor que una o dos detalladas.** La riqueza sale de la suma de capas y
  de la paralaje; con 3–4 capas basta para dar profundidad.
  [G] [Pixelblog 23 – Parallax](https://www.slynyrd.com/blog/2019/11/12/pixelblog-23-parallax-scrolling),
  [G] [Pixelblog 62 – Landscape Backgrounds](https://www.slynyrd.com/blog/2026/5/27/pixelblog-62-landscape-backgrounds)
- **Perspectiva atmosférica.** Lo lejano tiene menos saturación, menos contraste de valor y
  se acerca al color del cielo. Lo cercano lleva los colores más saturados, y pocos.
  [G] [Lospec: paletas de baja saturación](https://lospec.com/palette-list/tag/lowsaturation)
- **Rampas con desplazamiento de tono (hue shifting).** Las sombras se van hacia el azul o violeta
  y las luces hacia el amarillo, en lugar de solo oscurecer o aclarar. Antes de usar tramado
  (dithering), conviene probar con un tono más en la rampa.
  [G] [OpenGameArt – Color Palettes](https://opengameart.org/content/chapter-5-color-palettes),
  [G] [Adobe – pixel art colour palette](https://www.adobe.com/uk/products/firefly/discover/pixel-art-colour-palette.html)
- **El texto se mide contra la zona de menor contraste del fondo**, no contra su color promedio.
  [P] [Xbox Accessibility Guideline 102](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/102)

### Aplicado a Pixtart
1. **Tres capas por escena:** cielo, lejana desaturada y media. El primer plano jugable queda
   aparte. La capa lejana tiene como máximo 40 % de la saturación de la media.
2. **Las preguntas nunca van directo sobre el fondo:** siempre sobre un panel sólido. Así el
   contraste del texto no depende del arte y se puede probar.
3. **Fondo calmado durante la pregunta.** El movimiento de paralaje se detiene o baja mientras
   hay una pregunta activa, y siempre con `prefers-reduced-motion`. El fondo no debe competir con
   el enunciado.
4. **Cada sección del curso tiene su paleta de fondo**, igual que los niveles por zona, con una
   rampa de 4–5 tonos con hue shift. Los colores de veredicto (acierto y error) quedan
   **reservados** y no aparecen en ningún fondo, para no confundirse con un resultado.

## 2. Color

### Qué dice la evidencia
- **Lo más sólido es el contraste y la accesibilidad.** Las afirmaciones del tipo «el azul calma» o
  «el 90 % del juicio es por color» son convención o cifras sin fuente primaria clara.
  [G] [Columbia CTL – UX colors](https://compiled.ctl.columbia.edu/articles/ux-colors),
  [P] [arXiv – color en juegos móviles para adolescentes](https://arxiv.org/html/2402.19064v1)
- **El significado del color depende de la cultura** (por ejemplo, rojo y dorado son positivos
  en China). [P] [Estudio 2025 sobre apps de aprendizaje temprano](https://ideas.repec.org/a/bdz/arasoc/v4y2025i9p54-62.html)
- **WCAG 1.4.1:** el color no puede ser la única forma de transmitir información. Rojo y verde
  fallan para la daltonía más común; se recomienda usar azul en lugar de verde o sumar forma y
  texto. [P] [Penn State – color coding](https://accessibility.psu.edu/legibility/contrast/colorcoding),
  [P] [Game Accessibility Guidelines](https://gameaccessibilityguidelines.com/ensure-no-essential-information-is-conveyed-by-a-fixed-colour-alone/)
- **WCAG 1.4.11:** 3:1 para componentes e iconos con información (barras de vida, foco). Para
  texto, 4.5:1. [G] [Abratabia – visual accessibility](https://abratabia.com/game-accessibility/visual-accessibility.php)
- **Pasar la prueba de contraste no garantiza que funcione para personas daltónicas.**
  [V] [AudioEye](https://www.audioeye.com/post/8-ways-to-design-a-color-blind-friendly-website/)
- **Generar paletas en OKLCH.** Da pasos perceptualmente parejos y lo usan Tailwind v4 y Radix,
  pero el contraste se verifica par por par. El modo oscuro no se invierte: se redefinen solo
  los tokens semánticos.
  [G] [Evil Martians – OKLCH](https://evilmartians.com/chronicles/exploring-the-oklch-ecosystem-and-its-tools),
  [G] [LogRocket – OKLCH](https://blog.logrocket.com/oklch-css-consistent-accessible-color-palettes),
  [G] [Hex docs – Color palettes](https://hexdocs.pm/color/palettes.html)
- **Duolingo no usa gris**, porque se ve sin vida junto a una paleta brillante. Las sombras toman
  el color del fondo. Duo solo va sobre ciertos fondos, porque su verde «vibra» contra otros.
  [P] [Duolingo – Illustration](https://design.duolingo.com/illustration),
  [P] [Duolingo – Marketing assets](https://design.duolingo.com/marketing/assets)

### Aplicado a Pixtart
1. **Dos capas de tokens.** Primitivos (rampas OKLCH por tono) y semánticos (`--acierto`,
   `--error`, `--superficie`, `--texto`). Pradera, Cozy Fantasy y el modo oscuro solo cambian los
   semánticos.
2. **El veredicto siempre lleva tres señales:** color, icono (✓ ✗) y texto («¡Correcto!» /
   «Incorrecto»). Ya se cumple y lo prueba `frontend/src/test/oraculo.test.tsx`
   («no depende solo del color»).
3. **Opción de daltonía** que cambia el verde de acierto por azul. Va en una sola variable, así
   que es barata.
4. **Prueba automática de contraste:** un test que lee los tokens semánticos de cada paleta y
   exige 4.5:1 para texto y 3:1 para `--acierto` y `--error` contra `--superficie`. Pendiente:
   F-014 en `harness/core/funciones.json`.
5. **Colores de veredicto reservados:** ninguna decoración usa el verde o rojo de veredicto.

## 3. Personajes interactivos (mascota y NPC)

### Qué dice la evidencia
- **Los agentes pedagógicos ayudan:** g = 0.42 en aprendizaje y g = 0.48 en motivación en K-12,
  según metaanálisis citados en
  [P] [Frontiers in Psychology 2021](https://www.frontiersin.org/articles/10.3389/fpsyg.2021.797236/full).
- **El diseño emocional positivo ayuda a retener** (g ≈ 0.35), más que a transferir (g ≈ 0.27).
  Un agente entusiasta mejoró la retención pero no la transferencia.
  [P] [Springer ETR&D 2023](https://link.springer.com/article/10.1007/s11423-023-10213-4),
  [P] [Springer EPR 2025, 58 artículos](https://link.springer.com/article/10.1007/s10648-025-10050-2)
- **Cuidado con el exceso de «juice».** Mucha retroalimentación hace difícil saber qué fue lo
  importante. En un juego educativo, lo importante es cuál respuesta era la correcta.
  [P] [arXiv 2011.09201 – game feel](https://arxiv.org/pdf/2011.09201)
- **Duolingo anima a sus personajes con la máquina de estados de Rive.** Las entradas controlan la
  boca (visemas), las expresiones y la cámara, y las expresiones se combinan al momento.
  [P] [Rive – Lily de Duolingo](https://rive.app/blog/duolingo-s-ai-powered-video-call-brings-lily-to-life),
  [P] [Duolingo – visemes](https://blog.duolingo.com/world-character-visemes)
- **El lenguaje de formas de Duolingo:** formas redondeadas (lo puntiagudo «no es de la marca»),
  unas 15 formas por personaje, tamaños variados para dar ritmo y boca asimétrica, que es lo más
  expresivo. [P] [Duolingo – Characters](https://design.duolingo.com/illustration/characters),
  [P] [Shape language](https://blog.duolingo.com/shape-language-duolingos-art-style/)
- **En sprites pequeños los ojos lo son todo:** mover un ojo un píxel cambia la expresión. La
  silueta debe reconocerse rellenada de negro. Para la ropa basta con 2–3 tonos por parte.
  Respirar y parpadear se logra con 2–3 cuadros o cambios de color.
  [G] [PixNote – personajes](https://pixnote.net/en/learn/character),
  [G] [ModDB – 8 ways to improve pixel characters](https://www.moddb.com/games/innkeep/tutorials/eight-ways-to-improve-your-pixel-art-characters),
  [G] [WigglyPaint – animation guide](https://wigglypaint.com/blog/pixel-art-animation-guide/)

### Aplicado a Pixtart: máquina de estados de la mascota
La mascota reacciona **solo a eventos del servidor** (veredicto, vidas, racha), nunca a lo que la
UI suponga. Así un acierto no puede verse triste.

| Estado | Lo dispara | Expresión (sprite 32×32) | Duración |
| --- | --- | --- | --- |
| `idle` | por defecto | respira (2 cuadros) y parpadea cada 3–6 s al azar con semilla | bucle |
| `atenta` | aparece una pregunta | ojos abiertos, leve inclinación hacia el enunciado | hasta responder |
| `pensando` | lleva más del 60 % del tiempo | mira hacia arriba, gota de sudor | hasta responder |
| `alegre` | `correcta: true` | ojos «^ ^», salto con squash and stretch | 600 ms |
| `racha` | `correcta` y racha ≥ 3 | `alegre` + destello | 800 ms |
| `animo` | `correcta: false` | cejas hacia arriba, gesto de ánimo; **nunca burla ni enojo** | 800 ms |
| `herida` | vida perdida | parpadeo de daño de 2 cuadros | 400 ms |
| `dormida` | mascota sin vidas | ojos cerrados, «z» | hasta revivir |

Reglas:
1. Una sola función pura `estadoMascota(evento, anterior)` con tests de tabla. El veredicto
   nunca se deriva del sprite.
2. Las reacciones duran poco (≤ 800 ms) y no bloquean «Siguiente»: el feedback no debe tapar cuál
   era la respuesta correcta.
3. Con `prefers-reduced-motion`, la animación se reemplaza por un cambio de cuadro estático.
4. El NPC no es un chatbot (decisión del plan): sus frases salen de listas fijas por estado.

## 4. Bugs típicos de apps parecidas (nuevos frente a `BUG-CATALOG.md`)

- **El 72 % de los reportes de Duolingo son «mi respuesta debió aceptarse».** Es el bug número
  uno del género y justifica la prioridad de este harness.
  [P] [Duolingo – user reports](https://blog.duolingo.com/how-user-reports-improve-course-content)
- **Acentos y pronombres marcados como error, y vidas perdidas con respuestas correctas.**
  [G] [Duolingo annoyances](https://mvanec.substack.com/p/duolingo-annoyances)
- **La racha cuenta hasta la medianoche en la zona del dispositivo**, y soporte no la restaura.
  Hay quejas por cambios de zona.
  [G] [Duolingo Wiki](https://duolingo.fandom.com/wiki/File:Traffic-sign.jpg) (fuente débil)
- **Reestructurar un curso marca como completas unidades no estudiadas.**
  [G] [Android Authority](https://androidauthority.com/duolingo-broken-updated-courses-why-i-quit-3686405)
- **Progreso perdido al cambiar de dispositivo o versión, y tarjetas que se repiten tras
  responderlas** (Anki). [G] [AnkiWeb – sync](https://forums.ankiweb.net/c/anki/syncing-and-ankiweb/8),
  [G] [Tarjetas repetidas](https://forums.ankiweb.net/t/anking-repeating-cards-that-i-ve-already-answered/69314)
- **Lecciones que se congelan o no se completan.** Es difícil de reproducir sin registros.

Prevención para Pixtart (se agrega a `harness/quality/BUG-CATALOG.md`):
- Botón «Reportar: mi respuesta era correcta» que guarde la pregunta, la respuesta y la versión
  del calificador. Cada reporte válido se vuelve un caso de `harness/fixtures/correccion.json`.
- Editar un curso publicado no altera el progreso ya ganado: test de migración de progreso.
- Las respuestas son idempotentes (ya hecho, BUG-006); lo mismo aplica a terminar nivel y abrir
  cofres.

## 5. Tecnología recomendada

| Necesidad | Recomendación | Por qué | Alternativa descartada |
| --- | --- | --- | --- |
| Pruebas de punta a punta | **Playwright** | WebKit incluido (Safari/iPhone), paralelismo gratis, trazas | Cypress: paralelismo de pago, WebKit experimental. [G] [BetterStack](https://betterstack.com/community/guides/scaling-nodejs/playwright-vs-cypress/) |
| Pruebas por propiedades | **Hypothesis** (Python) y **fast-check** (TS) | Generan miles de entradas y reducen el contraejemplo; ideal para `corregir` y `textoANumero` | Solo tablas a mano |
| Animación de la mascota | **Sprites pixel art + máquina de estados propia en TS** | Coherente con el estilo, 0 KB extra, testeable | Rive: ideal para vector y lo usa Duolingo, pero su runtime WASM pesa ≈78 KB y el estilo vectorial choca con el pixel art. [P] [Rive vs Lottie](https://rive.app/blog/rive-as-a-lottie-alternative), [G] [Rive en React](https://dev.to/alex_barashkov/optimization-techniques-for-rive-animations-in-react-apps-1a8p) |
| Repaso (Training) | **`fsrs` (py-fsrs, oficial)** en el backend | Implementación oficial de FSRS; las tarjetas usan UTC | Escribir FSRS a mano. [P] [py-fsrs](https://open-spaced-repetition.github.io/py-fsrs/fsrs.html), [P] [awesome-fsrs](https://github.com/open-spaced-repetition/awesome-fsrs) |
| Paletas | **Tokens OKLCH en CSS** + test de contraste | Funciona nativo en navegadores modernos, sin librería | Sass y HSL: pasos de luz desiguales |
| Juego del nivel final | **Phaser 3 (ya está)** con `game.destroy(true)` en la limpieza | Ya integrado y probado | — |

Orden sugerido: Hypothesis y fast-check primero (barato, protege la calificación); después
Playwright (F-010); FSRS cuando empiece Training; la mascota con estados cuando termine la parte
funcional.
