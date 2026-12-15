# Definición de terminado

Una tarea está terminada solo si se cumple **todo** lo que le aplica. Si algo no se pudo verificar,
se dice explícitamente y la tarea no se marca como terminada.

## Siempre

- [ ] `make verify` pasa completo; la salida real (líneas de resumen) está en el reporte.
- [ ] Hay al menos un test que fallaba antes del cambio y pasa después, o el cambio es solo de
      documentación.
- [ ] Ningún test se borró, saltó ni aflojó.
- [ ] `harness/core/PROGRESS.md` tiene una entrada nueva con fecha, cambio, verificación y pendientes.
- [ ] El commit está en una rama de trabajo, no en `main`, y no se hizo `git push` sin permiso.

## Si toca corrección, puntuación, vidas, XP, tiempo o progreso

- [ ] El oráculo es independiente del código probado (regla O1) y se probó con una mutación (O4).
- [ ] Las entradas raras de la regla O5 que aplican están cubiertas.
- [ ] `harness/courses/QUESTION-TYPES.md` describe el comportamiento nuevo.

## Si toca la interfaz

- [ ] Lo que se muestra (color, icono, texto) sale del veredicto del servidor (O2).
- [ ] Hay un test de componente con Testing Library que lo comprueba.
- [ ] Se puede usar con teclado y no depende solo del color.

## Si arregla un bug registrado

- [ ] Se quitó `xfail` o `it.fails` en el mismo commit.
- [ ] El bug pasó a «Arreglados» en `harness/quality/BUG-REGISTRY.md` con el commit y la prueba.

## Si es una función de `funciones.json`

- [ ] `"pasa": true` con `"evidencia"` que nombra el test o comando.
