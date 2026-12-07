# USER_FLOWS — Reto 1: Video

## Flujo principal (pipeline)
1. Usuario coloca `video.mp4` en `data/`
2. Usuario ejecuta `python main.py`
3. Sistema lee el video frame a frame
4. YOLOv8n detecta objetos y OpenCV detecta vehículos en rojo
5. Sistema calcula máximos simultáneos por categoría
6. Sistema genera `salida.json` con el esquema oficial
7. Sistema valida el formato de `salida.json`
8. Usuario entrega `salida.json` al validador del hackatón

## Flujo de video anotado
1. Usuario ejecuta `python src/render_annotated.py --crf 31`
2. El script lee `data/video.mp4` y `salida.json`
3. Dibuja las cajas y etiquetas de cada frame
4. Codifica H.264 1280x720 con `+faststart`
5. Escribe `frontend/video_anotado.mp4`

## Flujo del dashboard (local)
1. Usuario ejecuta `node tools/serve_local.mjs`
2. Abre `http://localhost:8000/frontend/index.html`
3. El dashboard carga `salida.json` y el video por HTTP
4. El usuario reproduce, hace seek y activa las cajas interactivas si lo desea
5. El usuario puede descargar `salida.json` o abrir el detalle de una detección

## Flujo del dashboard (producción)
1. Usuario abre <https://magenta-gecko-c2427d.netlify.app>
2. Netlify sirve `frontend/` por HTTPS con soporte `Range`
3. El dashboard muestra métricas, gráfico, timeline y video
4. El usuario llega al frame de infracción desde la timeline

## Estados del flujo
- **Inicio**: `python main.py` o apertura del dashboard
- **Procesamiento**: lectura de video y detección
- **Salida**: `salida.json` y video anotado generados
- **Validación**: verificación de esquema
- **Verificación**: Playwright + Chrome real (36 aserciones)
- **Fin**: listo para entregar o demostrar

## Puntos de decisión
- Si el video no existe → error y fin
- Si la detección falla → error y fin
- Si el JSON no es válido → error y fin
- Si el navegador no soporta H.264 → aviso visible y fin de la reproducción
- Si el `fetch` de `salida.json` falla → estado de error con reintento
