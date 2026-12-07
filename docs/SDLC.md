# SDLC — Ciclo de vida del desarrollo (Reto 1: Video)

Chequeo del proyecto contra el proceso de Software Development Life Cycle
(SDLC): planificación → diseño → implementación → pruebas → despliegue →
documentación → operaciones.

---

## Resumen ejecutivo

| Fase | Resultado |
|---|---|
| **Requisitos** | ✅ Parcial — AC-01…AC-15 definidos y capturados (adopción selectiva del PRD-CE, Plan B). AC-07 y AC-10 abiertos al cierre. |
| **Diseño** | ✅ Aprobado — ADRs en `DECISIONS.md`; arquitectura en `ARCHITECTURE.md` y `DESIGN.md`. |
| **Implementación** | ✅ Con fixes de runtime (stream error, timeline seek) aplicados post-verificación. |
| **Pruebas** | ✅ **Green: 37/37 local + 37/37 producción** (Chrome real vía Playwright) + validador de esquema. |
| **Despliegue** | ✅ Netlify (producción) vía GitHub Action + servidor local con Range/206. |
| **Documentación** | ✅ `TRACEABILITY.md`, `DECISIONS.md`, `LESSONS.md`, `ACCEPTANCE_CRITERIA.md` sincronizados. |
| **Operaciones** | ⚠️ Sin runbooks operativos del pipeline YOLO ni plan de rollback. |

## Fases del SDLC en el proyecto

### 1. Requisitos

- Fuente: `PRD.md`, `ACCEPTANCE_CRITERIA.md` (AC-01…AC-15), `USER_FLOWS.md`, `TASKS.md`.
- Decisión: adopción **selectiva** (Plan B) de documentación + ACRs + ADRs + lecciones en
  lugar de framework completo de gobierno de desarrollo.
- Resultado: requisitos conocidos y trazables a checks; dos criterios abiertos al cierre.

### 2. Diseño

- Decisiones registradas en `DECISIONS.md` (7 ADRs): reproducción por HTTP con `Range`,
  server local propio (`tools/serve_local.mjs`), checks con Chrome real, enfoque
  determinista (YOLOv8) sin LLM en la entrega vigente.

### 3. Implementación

- Base: commits de feature (`09115f8`…`ee78e20`), fixes de integración:
  - `3e7896d` — manejo de errores en stream del servidor local (Range/206).
  - `9fe797e` — seek desde timeline (`STATE.timelineEvents`) + check de regresión 28.
- CI: `fc133d3` (gitleaks + pip-audit), `886311a` (cache pip), `1a7d9da` (deploy Netlify),
  `739e9fa` (guard del pipeline por input ausente).

### 4. Pruebas

- Nivel 1 — Unitario/esquema: `python src/validator.py` sobre `salida.json`.
- Nivel 2 — Integración/reproducibilidad: `tools/serve_local.mjs` + suite Playwright
  (`tools/verify/verify.mjs`, 37 checks): reproducción, seek, overlay, timeline, HTTP.
- Nivel 3 — Sistema/aceptación: verificación en local y en producción con Chrome real.
- CI: workflow `Validar salida.json` (validación, gitleaks, pip-audit, deploy).

### 5. Despliegue

- Producción: Netlify (`magenta-gecko-c2427d.netlify.app`) vía GitHub Action.
- Desarrollo local: `node tools/serve_local.mjs` → `http://localhost:8000/frontend/index.html`.

### 6. Documentación

- `TRACEABILITY.md` (mapa de checks, evidencia, límites), `DECISIONS.md` (ADRs),
  `LESSONS.md` (lecciones), `ACCEPTANCE_CRITERIA.md` (ACs).

### 7. Operaciones y mantenimiento

- CI/CD operativo, secrets de deploy configurados, artefactos de verificación en
  `tools/verify/artifacts/`.

## Matriz fase × criterio

| Fase | Criterios asociados |
|---|---|
| Requisitos | AC-01…AC-15 |
| Diseño | Decisiones de diseño que motivan los checks AC-10…AC-13 |
| Implementación | Fix stream, fix timeline, checks 27–28 |
| Pruebas | AC-10, AC-11, AC-12, AC-13, AC-14 |
| Despliegue | AC-08, AC-15, AC-14 |
| Documentación | AC-01…AC-15 (trazabilidad) |

## Conclusiones

- El proyecto transitó las fases del SDLC con resultado **verde** en la fase de pruebas y
  despliegue, con documentación trazable.
- Deudas conocidas: AC-07 (validador oficial no disponible), AC-10 (Edge/Firefox no
  automatizados), operativa de pipeline YOLO, runbooks.

## Referencias

- [`ACCEPTANCE_CRITERIA.md`](ACCEPTANCE_CRITERIA.md)
- [`TRACEABILITY.md`](TRACEABILITY.md)
- [`DECISIONS.md`](DECISIONS.md)
- [`LESSONS.md`](LESSONS.md)
- [`ARCHITECTURE.md`](ARCHITECTURE.md) · [`DESIGN.md`](DESIGN.md) · [`PRD.md`](PRD.md)
- [`TECH_STACK.md`](TECH_STACK.md) · [`USER_FLOWS.md`](USER_FLOWS.md) · [`TASKS.md`](TASKS.md)
