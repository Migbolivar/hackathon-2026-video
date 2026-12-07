# ACCEPTANCE_CRITERIA — Reto 1: Video

El reto se considera completo cuando se cumplen todas las siguientes condiciones:

1. `salida.json` existe en la raíz del proyecto.
2. `salida.json` contiene el campo `reto` con valor exactamente `"video"`.
3. `salida.json` contiene `repositorio`, `commit` (40 chars hex), `inicio`, `fin` (ISO 8601 con -04:00).
4. `salida.json` contiene `procesados` con al menos un objeto `{archivo, hora}`.
5. `salida.json` contiene `cuentas` con las claves: `carros`, `motos`, `autobuses`, `personas`, `infracciones`.
6. Cada valor en `cuentas` es un entero entre 0 y 100.000.
7. `salida.json` pasa la validación del validador oficial (`validador_salida.html`).
8. El código fuente está subido a `https://github.com/Migbolivar/hackathon-2026-video`.
9. Existe al menos un commit en la rama `main`.

## Criterios adicionales entregados
10. `frontend/video_anotado.mp4` existe y es H.264 reproducible en Chrome, Edge y Firefox.
11. El video se reproduce por HTTP con `Range`/`206` y el seek no reinicia la reproducción.
12. El dashboard carga `salida.json` y muestra las cinco métricas sin overflow horizontal.
13. El frame de infracción es accesible desde la timeline y muestra la caja roja.
14. La verificación automática con Chrome real reporta 33/33 en local y en producción.
15. El sitio público está disponible en <https://magenta-gecko-c2427d.netlify.app>.
