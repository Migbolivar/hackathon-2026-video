# ACCEPTANCE_CRITERIA — Reto 1: Video

El reto se considera completo cuando se cumplen todas las siguientes condiciones:

1. **AC-01** — `salida.json` existe en la raíz del proyecto.
2. **AC-02** — `salida.json` contiene el campo `reto` con valor exactamente `"video"`.
3. **AC-03** — `salida.json` contiene `repositorio`, `commit` (40 chars hex), `inicio`, `fin` (ISO 8601 con -04:00).
4. **AC-04** — `salida.json` contiene `procesados` con al menos un objeto `{archivo, hora}`.
5. **AC-05** — `salida.json` contiene `cuentas` con las claves: `carros`, `motos`, `autobuses`, `personas`, `infracciones`.
6. **AC-06** — Cada valor en `cuentas` es un entero entre 0 y 100.000.
7. **AC-07** — `salida.json` pasa la validación del validador oficial (`validador_salida.html`).
8. **AC-08** — El código fuente está subido a `https://github.com/Migbolivar/hackathon-2026-video`.
9. **AC-09** — Existe al menos un commit en la rama `main`.

## Nota de conteo

- `cuentas` en `salida.json` representa **máximos simultáneos por frame** (no total acumulado de objetos únicos en el video). Esto es criterio del esquema del hackatón.
- Campos extra (`conteos_unicos_estimados`, `eventos_infraccion`, `resumen_infracciones`) son contexto de auditoría.

## Criterios adicionales entregados
10. **AC-10** — `frontend/video_anotado.mp4` existe y es H.264 reproducible en Chrome, Edge y Firefox.
11. **AC-11** — El video se reproduce por HTTP con `Range`/`206` y el seek no reinicia la reproducción.
12. **AC-12** — El dashboard carga `salida.json` y muestra las cinco métricas sin overflow horizontal.
13. **AC-13** — El frame de infracción es accesible desde la timeline y muestra la caja roja.
14. **AC-14** — La verificación automática con Chrome real reporta 36/36 en local y en producción.
15. **AC-15** — El sitio público está disponible en <https://magenta-gecko-c2427d.netlify.app>.

## Trazabilidad

La evidencia de cada criterio, el mapa de las 36 comprobaciones y los límites conocidos
están en [`TRACEABILITY.md`](TRACEABILITY.md). Las decisiones que explican el diseño están
en [`DECISIONS.md`](DECISIONS.md) y las lecciones operativas en [`LESSONS.md`](LESSONS.md).
