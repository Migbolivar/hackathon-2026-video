# TRACEABILITY — Reto 1: Video

Este documento conecta cada criterio de aceptación con su evidencia verificable.
Los identificadores `AC-01`…`AC-15` son estables: se usan en la documentación, en los
commits y en la conversación con evaluadores. No sustituye al validador oficial ni a
`tools/verify/verify.mjs`; es el índice que permite responder «¿dónde está probado esto?».

## Convenciones

| Estado | Significado |
|---|---|
| **Cumplido** | Hay evidencia ejecutada y reproducible en el repositorio. |
| **Parcial** | Se cumple en el alcance declarado, con una limitación explícita. |
| **Pendiente** | Falta una ejecución o un artefacto externo para cerrarlo. |

Tipos de evidencia:

- **Auto**: comprobación de `tools/verify/verify.mjs` con Chrome real.
- **Script**: `src/validator.py`, `git` o metadatos del pipeline.
- **Manual**: inspección visual o revisión del artefacto publicado.

## Matriz de criterios

| ID | Criterio | Evidencia principal | Tipo | Estado |
|---|---|---|---|---|
| **AC-01** | `salida.json` existe en la raíz. | `salida.json`; checks 02 y 16; `python src/validator.py`. | Auto + Script | Cumplido |
| **AC-02** | `reto` vale exactamente `"video"`. | Campo `reto` de `salida.json`; `src/validator.py`. | Script | Cumplido |
| **AC-03** | `repositorio`, `commit` (40 hex), `inicio` y `fin` (ISO 8601 con `-04:00`). | Campos de `salida.json`; `src/validator.py`. | Script | Cumplido |
| **AC-04** | `procesados` contiene al menos un `{archivo, hora}`. | `procesados[0]` de `salida.json`; `src/validator.py`. | Script | Cumplido |
| **AC-05** | `cuentas` contiene `carros`, `motos`, `autobuses`, `personas`, `infracciones`. | `salida.json`; checks 02, 14 y 23; `src/validator.py`. | Auto + Script | Cumplido |
| **AC-06** | Cada valor de `cuentas` es entero entre 0 y 100.000. | `src/validator.py`. | Script | Cumplido |
| **AC-07** | `salida.json` pasa el validador oficial (`validador_salida.html`). | `src/validator.py` pasa en local. El HTML oficial no está en el repositorio ni se distribuye una URL en el enunciado. | Manual | **Pendiente** |
| **AC-08** | El código está en `https://github.com/Migbolivar/hackathon-2026-video`. | `git remote -v`; historial publicado en `main`. | Script | Cumplido |
| **AC-09** | Existe al menos un commit en `main`. | `git log --oneline main`; la entrega de código quedó en `09115f8` y los commits posteriores son de documentación. | Script | Cumplido |
| **AC-10** | `frontend/video_anotado.mp4` existe y es H.264 reproducible en Chrome, Edge y Firefox. | Checks 03–13, 32 y 37; metadatos H.264 High 1280×720, `yuv420p`, `+faststart`. | Auto | **Parcial**: Chrome verificado; Edge/Firefox no automatizado |
| **AC-11** | El video se reproduce por HTTP con `Range`/`206` y el seek no reinicia la reproducción. | Checks 24–27, 31 y 32; el check 27 confirma que `currentTime` queda en 24,5 s tras el seek, no en 0. | Auto | Cumplido |
| **AC-12** | El dashboard carga `salida.json` y muestra las cinco métricas sin overflow horizontal. | Checks 02, 14–23. | Auto | Cumplido |
| **AC-13** | El frame de infracción es accesible desde la timeline y muestra la caja roja. | Checks 27, 28 y 30; captura `*-infraccion.png`. | Auto + Manual | Cumplido |
| **AC-14** | La verificación con Chrome real reporta 37/37 en local y en producción. | `tools/verify/artifacts/localhost_frontend_index.html.json` y `magenta-gecko-c2427d.netlify.app.json`. | Auto | **Cumplido**: suite local y producción re-ejecutadas contra el bundle corregido, ambas en **37/37**. |
| **AC-15** | El sitio público está disponible en <https://magenta-gecko-c2427d.netlify.app>. | Check 01 en producción; deploy `6b160a58ee6b1563bb48c274`. | Auto + Manual | Cumplido |

### Criterios sin comprobación de navegador

`AC-02`, `AC-03`, `AC-04`, `AC-06`, `AC-07`, `AC-08` y `AC-09` no dependen del
dashboard. Su evidencia se obtiene con:

```bash
python src/validator.py
git remote -v
git log --oneline main
```

`AC-07` es el único criterio abierto: el enunciado nombra `validador_salida.html`, pero
no incluye el archivo ni una URL. La validación local cubre el mismo esquema, y queda
pendiente cargar `salida.json` en el HTML oficial cuando esté disponible y adjuntar la
captura o el resultado.

## Mapa de las 37 comprobaciones

Cada fila es una aserción exacta de `tools/verify/verify.mjs`, en el orden en que se
ejecuta.

| # | Comprobación | Criterios |
|---:|---|---|
| 01 | HTTP del documento = 200 | AC-14, AC-15 |
| 02 | salida.json cargado y UI renderizada | AC-01, AC-05, AC-12 |
| 03 | Chrome soporta H.264/MP4 | AC-10 |
| 04 | video.error es null | AC-10 |
| 05 | readyState >= 2 (HAVE_CURRENT_DATA) | AC-10 |
| 06 | duración ≈ 300 s | AC-10 |
| 07 | resolución 1280×720 | AC-10 |
| 08 | fuente = video_anotado.mp4 | AC-10 |
| 09 | póster = poster.jpg | AC-13 |
| 10 | play() resuelve sin error | AC-10, AC-14 |
| 11 | el video avanza (currentTime > 1 s) | AC-10, AC-14 |
| 12 | el video no está pausado | AC-10 |
| 13 | sin error durante la reproducción | AC-10 |
| 14 | 5 tarjetas de métricas | AC-05, AC-12 |
| 15 | timeline con eventos | AC-12 |
| 16 | visor JSON completo | AC-01, AC-12 |
| 17 | contador total visible | AC-12 |
| 18 | overlay informa frame/tiempo/objetos | AC-12, AC-13 |
| 19 | sin desbordamiento horizontal | AC-12 |
| 20 | tokens CSS resueltos | AC-12 |
| 21 | layout con padding | AC-12 |
| 22 | hero con tipografía display | AC-12 |
| 23 | 5 métricas dentro del sidebar | AC-05, AC-12 |
| 24 | el panel de info no tapa los controles | AC-11, AC-14 |
| 25 | panel de info con pointer-events: none | AC-11 |
| 26 | clic real en play nativo reproduce | AC-10, AC-11, AC-14 |
| 27 | salto al frame de infracción | AC-11, AC-13 |
| 28 | clic en timeline abre modal y busca frame | AC-13 |
| 29 | toggle de overlay activa aria-pressed | AC-13 |
| 30 | overlay dibuja cajas sobre el frame | AC-13 |
| 31 | MP4 responde 206 a Range | AC-11 |
| 32 | MP4 Content-Type video/mp4 | AC-10, AC-11 |
| 33 | sin errores de consola | AC-14 |
| 34 | sin excepciones de página | AC-14 |
| 35 | sin requests fallidos | AC-14 |
| 36 | sin respuestas HTTP >= 400 | AC-14 |
| 37 | el navegador descargó el MP4 | AC-10 |

## Evidencia ejecutada

| Entorno | Resultado | Fecha (UTC-4) | Navegador | Artefacto |
|---|---|---|---|---|
| Local (`http://localhost:8000/frontend/index.html`) | 37/37 | 2026-12-07 12:45 | Chrome 158.0.8127.108 | `tools/verify/artifacts/localhost_frontend_index.html.json` |
| Producción (`https://magenta-gecko-c2427d.netlify.app/`) | 37/37 | 2026-12-07 13:10 | Chrome 158.0.8127.108 | `tools/verify/artifacts/magenta-gecko-c2427d.netlify.app.json` |

Los artefactos incluyen capturas de la página completa y del frame de infracción. Están
ignorados por Git para no versionar binarios, pero se regeneran con los comandos de la
sección siguiente.

## Cómo reproducir la evidencia

```bash
# 1. Validación del esquema
python src/validator.py

# 2. Servidor local con Range/206
node tools/serve_local.mjs
# http://localhost:8000/frontend/index.html

# 3. Verificación con Chrome real
cd tools/verify
npm install
node verify.mjs http://localhost:8000/frontend/index.html
node verify.mjs https://magenta-gecko-c2427d.netlify.app/
```

Resultado esperado: `37 passed, 0 failed` en ambos entornos. El comando sale con código
1 si falla cualquier aserción.

## Límites conocidos y siguiente acción

1. **AC-07 — validador oficial.** Cargar `salida.json` en `validador_salida.html` cuando
   la organización lo publique, guardar captura o JSON del resultado y cambiar el estado
   a **Cumplido**. No se inventa una URL que el enunciado no proporciona.
2. **AC-10 — Edge/Firefox.** El formato es H.264 sin audio y debería reproducirse, pero
   la automatización solo cubre Chrome. Para cerrarlo: ejecutar `verify.mjs` con
   `channel: "msedge"` y `channel: "firefox"` en Playwright, o hacer una prueba manual
   documentada en ambos navegadores.
3. **Estabilidad del check 34 (resuelto).** En algunas re-ejecuciones, Chrome cancela una
   petición de rango del MP4 al hacer seek y Playwright la reporta como `net::ERR_ABORTED`;
   el check «sin requests fallidos» la contaba como fallo aunque el `206`, la reproducción y
   el seek funcionan. Se excluyó `net::ERR_ABORTED` de las peticiones de media en
   `tools/verify/verify.mjs`. Las ejecuciones registradas volvieron a **37/37**: la local
   (2026-12-07 12:45) y la producción (2026-12-07 13:10), esta última tras el redeploy
   automatizado del fix de timeline vía GitHub Actions.
4. **Documentación y despliegue.** `docs/` no se publica en Netlify; los cambios de este
   documento no requieren redeploy del sitio.

## Historial

| Fecha | Cambio |
|---|---|
| 2026-12-06 | Versión inicial: AC-01…AC-15, mapa de 36 checks y evidencia local/producción. |
| 2026-12-07 | Fix de error handling en stream del servidor local, fix de seek desde timeline + check 28 en la suite (37 checks), actualización de la matriz de trazabilidad y re-verificación en producción (37/37). |


> Nota (2026-12-07): `cuentas` = máximo simultáneo por frame (criterio del esquema). Ver ADR-009 y LL-005.
