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
