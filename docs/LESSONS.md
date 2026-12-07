# LESSONS — Lecciones aprendidas

Registro de los fallos que costaron tiempo y de la regla que evita repetirlos. Cada
lección enlaza con la decisión o la comprobación que la convierte en algo verificable.

---

## LL-001 — HTTP 200 no prueba que el video se reproduzca

- **Fecha:** 2026-12-06
- **Contexto:** primeras comprobaciones del frontend y del MP4.
- **Síntoma:** `curl` y el servidor devolvían `200`, pero el video no avanzaba de forma
  fiable o el seek reiniciaba la reproducción. Un `play()` programático podía resolver
  mientras el clic real del usuario no hacía nada.
- **Causa raíz:** el código HTTP describe el transporte, no la decodificación. Un `200`
  no dice si el códec es compatible, si `readyState` llegó a `HAVE_CURRENT_DATA`, si la
  política de autoplay bloquea, si el `Range` funciona o si un overlay intercepta el clic.
- **Lección:** la reproducción se prueba en un navegador real, con metadatos, avance de
  `currentTime` y un clic físico sobre el control nativo. El estado HTTP es solo el
  primer filtro.
- **Acción:** `verify.mjs` comprueba `video.error`, `readyState`, duración, resolución,
  `play()`, avance, pausa, errores de reproducción y clic real (checks 03–13 y 26). La
  evidencia queda en `tools/verify/artifacts/*.json`.
- **Relacionado:** `TEST-001`, `AC-10`, `AC-14`.

---

## LL-002 — El overlay tapaba los controles nativos

- **Fecha:** 2026-12-06
- **Contexto:** panel de información superpuesto al video en el dashboard.
- **Síntoma:** al hacer clic donde debería estar el botón de play, el evento lo recibía el
  panel (`DIV`) y no el `VIDEO`. El usuario no podía pausar, cambiar el volumen ni usar la
  barra de progreso. La comprobación «el panel de info no tapa los controles» falló en la
  primera pasada.
- **Causa raíz:** el panel era un elemento absoluto con `pointer-events` por defecto y
  `bottom: 0`, justo encima de la barra de controles de Chrome. Además, el video tenía un
  manejador de clic que hacía seek y competía con play/pausa.
- **Lección:** cualquier capa informativa sobre un video debe ser transparente a los
  eventos y reservar espacio para la barra nativa. Si se añade interacción propia, se
  implementa con controles explícitos y accesibles, no secuestrando el clic del video.
- **Acción:** `.video-overlay-info` usa `pointer-events: none` y
  `bottom: calc(var(--space-4) + 56px)`; se eliminó el seek-on-click. Los checks 24 y 25
  verifican el `hitTarget` y el estilo; el check 26 hace un clic real. Captura:
  `tools/verify/artifacts/controls-crop.png`.
- **Relacionado:** `DES-001`, `AC-11`, `AC-14`.

---

## LL-003 — Local no es producción

- **Fecha:** 2026-12-06
- **Contexto:** verificación del dashboard en el servidor local y en Netlify.
- **Síntoma:** pasar la suite en local no garantizaba el mismo resultado en el sitio
  publicado. Cambian el origen, las cabeceras, la caché y la base de rutas; Netlify publica
  solo `frontend/`, así que `/salida.json` y `/video_anotado.mp4` deben existir allí.
- **Causa raíz:** el entorno local usa un servidor propio con `Range`/`206`, mientras que
  producción pasa por la CDN y la configuración de Netlify. Un archivo presente en la raíz
  del repo no está necesariamente en el deploy.
- **Lección:** la misma suite se ejecuta contra los dos entornos, y el deploy se trata como
  un artefacto que hay que verificar, no como una consecuencia automática del push.
- **Acción:** 36/36 en local (`localhost_frontend_index.html.json`) y 36/36 en producción
  (`magenta-gecko-c2427d.netlify.app.json`), con Chrome 158.0.8127.108. El deploy
  `6b160a58ee6b1563bb48c274` queda identificado en la documentación.
- **Relacionado:** `ARC-001`, `DEP-001`, `AC-14`, `AC-15`.

---

## LL-004 — No abrir el dashboard con `file://`

- **Fecha:** 2026-12-06
- **Contexto:** primera prueba manual del frontend en Windows.
- **Síntoma:** al abrir `frontend/index.html` con doble clic, el `fetch` de `/salida.json`
  fallaba y el video no permitía seek. La página parecía «rota» sin serlo.
- **Causa raíz:** el origen `file://` no permite `fetch` de archivos locales con las mismas
  reglas que HTTP y no ofrece respuestas `Range`/`206`. El navegador aplica restricciones
  de seguridad que no existen cuando el sitio se sirve por HTTP.
- **Lección:** el frontend se sirve siempre por HTTP, incluso en desarrollo. El servidor
  local debe soportar `Range` para que el comportamiento sea el de producción.
- **Acción:** `README.md` y `docs/README.md` advierten explícitamente de no usar `file://`;
  `tools/serve_local.mjs` implementa `Accept-Ranges` y `206`. El check 30 verifica la
  respuesta parcial.
- **Relacionado:** `ARC-002`, `AC-11`.

---

## Regla operativa

Antes de declarar una entrega como terminada:

1. `python src/validator.py` pasa.
2. `node tools/serve_local.mjs` sirve el dashboard por HTTP.
3. `verify.mjs` da **36/36** en local.
4. `verify.mjs` da **36/36** en la URL pública.
5. Se revisan las capturas del frame de infracción y de los controles.

Si algo falla, la evidencia concreta está en `tools/verify/artifacts/`; no se discute de
memoria.


## LL-005 — "Cuentas" = máximo simultáneo por frame (no total único)
- **Problema**: confusión natural al leer `cuentas` como "total en el video" cuando el esquema define máximos simultáneos por frame.
- **Acción**: documentar explícitamente en README/AC; agregar `conteos_unicos_estimados` y `resumen_infracciones` como contexto.
- **Cuidado**: tracking IoU simple sobrecuenta IDs únicos por oclusiones/switches; usar como estimación, no como verdad oficial.

## LL-006 — Infracciones heurísticas necesitan calibración
- **Problema**: regla inicial solo "vehículo rojo" (1 infracción) subestimaba; heurística de jaywalking/líneas sin calibración de ROI sobre-detectaba (54480 eventos).
- **Acción**: dedupe por `track_id+tipo`, conservar señal roja (defendible), jaywalking solo sostenido y fuera de franja central estimada; desactivar sentido-contrario hasta calibrar dirección.
- **Aprendizaje**: sin ROI/líneas calibradas del video, las reglas de tráfico deben declararse heurísticas y auditarse por evento.
