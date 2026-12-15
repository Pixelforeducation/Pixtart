# Harness de Pixtart

Todo lo que una persona o un agente necesita para trabajar en este repo sin depender de una
conversación previa. La entrada es `AGENTS.md` en la raíz; este índice lista el resto.

```text
harness/
  core/
    AGENT-WORKFLOW.md     cómo trabajar una sesión: empezar, cambiar, verificar, cerrar
    DECISIONS.md          decisiones vigentes y orden de precedencia
    DEFINITION-OF-DONE.md cuándo algo está terminado
    PROGRESS.md           bitácora de sesiones (la más reciente arriba)
    funciones.json        funciones verificables con `pasa` y `evidencia`
  courses/
    QUESTION-TYPES.md     contrato y calificación de cada tipo de pregunta
  quality/
    TEST-STRATEGY.md      reglas de oráculo O1–O5, capas y determinismo
    BUG-REGISTRY.md       bugs confirmados y sospechas, cada uno con su prueba
    BUG-CATALOG.md        bugs típicos de apps parecidas, con fuentes y prevención
```

Se verifica solo: `python3 scripts/harness_check.py` corre dentro de `make verify` y dentro de
pytest (`backend/tests/test_harness.py`).

Lo que falta del plan (esquema JSON, fixtures, paquete del estudiante, Training, PvP, diseño) se
agrega por fases, cuando su trabajo empieza; ver `harness/core/funciones.json`.
