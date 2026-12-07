# ARCHITECTURE — Reto 1: Video

## Estructura de carpetas
```
P1IA/
├── .github/workflows/validate.yml   # CI: validación automática
├── data/                             # Insumos del hackathon (video.mp4, enunciado.pdf)
├── docs/                             # Documentación
├── frontend/
│   ├── index.html                    # Dashboard
│   ├── css/style.css                 # Sistema visual y responsive
│   ├── js/app.js                     # Timeline, overlay, Chart.js, visor JSON
│   ├── video_anotado.mp4             # Video final H.264 para el navegador
│   ├── poster.jpg                    # Póster del frame de infracción
│   └── salida.json                   # Copia servida por el frontend
├── src/
│   ├── process_yolo.py               # Detección YOLOv8 + salida.json + video raw
│   ├── render_annotated.py           # Re-render H.264 desde salida.json
│   ├── validator.py                  # Validación del esquema
│   ├── ingest_video.py               # Pipeline anterior (referencia)
│   └── generate_salida.py            # Pipeline anterior (referencia)
├── tools/
│   ├── serve_local.mjs               # Servidor estático con Range/206
│   └── verify/                       # Playwright + Chrome real (36 aserciones)
├── main.py                           # Orquestador del pipeline
├── salida.json                       # Archivo de entrega (generado)
├── netlify.toml                      # Publicación de frontend/
├── requirements.txt                  # Dependencias Python
└── README.md                         # Instrucciones de uso
```

## Flujo de datos
1. `main.py` invoca `src/process_yolo.py`
2. `process_yolo.py` lee `data/video.mp4` con OpenCV frame a frame
3. YOLOv8n detecta objetos; se registra el máximo simultáneo por clase
4. OpenCV HSV detecta vehículos en rojo (infracciones)
5. Se escribe `salida.json` con metadatos, detecciones por frame y conteos
6. `src/validator.py` valida el esquema antes de finalizar
7. `src/render_annotated.py` re-renderiza el video anotado desde `salida.json` con
   `libx264` (sin volver a ejecutar YOLO)
8. El frontend consume `frontend/salida.json` y `frontend/video_anotado.mp4`

## Pipeline de video
- **Entrada:** `data/video.mp4` (1920x1088, 29,97 FPS, 8.993 frames).
- **Detección:** YOLOv8n con `conf=0.35`, `iou=0.45`, todas las clases COCO relevantes
  (`person`, `bicycle`, `car`, `motorcycle`, `bus`, `truck`).
- **Infracción:** un vehículo es infracción si su caja contiene suficiente superficie
  roja (HSV) y supera el umbral de confianza.
- **Conteo:** máximo simultáneo por frame para `carros`, `motos`, `autobuses`,
  `personas` e `infracciones`.
- **Salida:** `salida.json` numera frames 1..8993 con
  `timestamp = frame / fps` y la clave `detecciones_por_frame`.
- **Video raw:** OpenCV escribe `video_anotado.mp4` con `mp4v` (no fiable en navegador).
- **Video web:** `render_annotated.py` decodifica el original, dibuja las cajas desde
  `salida.json`, mapea `frame = index + 1` y codifica H.264 1280x720, `yuv420p`,
  `+faststart`, sin audio.

## Frontend
- Dashboard oscuro de una sola página, sin framework ni build.
- `app.js` carga `/salida.json`, pinta métricas, gráfico Chart.js y timeline.
- El video ya trae las anotaciones quemadas; el canvas de cajas interactivas está
  desactivado por defecto y se activa con un toggle.
- El mapeo de frame es `round(currentTime * fps) + 1`, con escalado desde 1920x1088 y
  letterbox.
- Estados de error visibles si falla el `fetch`, el video o el códec.

## Servidor local
`tools/serve_local.mjs` sirve la raíz del repositorio con `Content-Type` correcto y
soporte `Range`/`206`. Es necesario porque `python3 -m http.server` responde `200`
completo y Chrome reinicia el video al hacer seek. Netlify implementa el mismo
comportamiento en producción.

## Verificación
`tools/verify/verify.mjs` usa Playwright con el canal `chrome` real y comprueba:
HTTP, JSON, soporte H.264, metadatos, `play()`, avance real, seek a la infracción,
overlay, `Range`, consola, requests y maquetación (tokens, padding, overflow,
tipografía y tarjetas contenidas). Guarda capturas y evidencia JSON en
`tools/verify/artifacts/`.

## Componentes
- **process_yolo.py**: entrada de video, detección, conteo y `salida.json`
- **render_annotated.py**: render H.264 reproducible desde las detecciones
- **validator.py**: control de calidad del JSON de salida
- **main.py**: punto de entrada y orquestación
- **serve_local.mjs**: servidor de desarrollo con Range
- **verify.mjs**: verificación end-to-end en navegador real

## Base de datos
No aplica (no se usa base de datos; el entregable es un archivo JSON).

## Autenticación/autorización
No aplica (sitio público de solo lectura).

## Servicios externos
- **Netlify** sirve `frontend/` en producción.
- El procesamiento de IA es 100 % local; no se envían datos a servicios en la nube.

## Arquitectura de IA
YOLOv8n ejecuta inferencia local sobre cada frame del video. No se usan APIs externas
de visión.

## Configuración de entorno
Variables en `.env.example` (placeholder para futuras extensiones). El deploy usa
`netlify.toml` con `publish = "frontend"`.

## Manejo de errores
- Si no se encuentra `video.mp4`, el script termina con mensaje descriptivo.
- Si YOLOv8n no puede cargar el modelo, se informa al usuario.
- Si `salida.json` no pasa validación, se reporta el error específico.
- Si el navegador no soporta H.264, el dashboard muestra un aviso visible.

## Pruebas y despliegue
- Prueba manual: `python main.py` y revisar `salida.json`.
- Prueba de navegador: `node tools/serve_local.mjs` + `verify.mjs` (36/36).
- CI: GitHub Actions valida en cada push.
- Despliegue: `npx netlify-cli deploy --prod --dir=frontend`.
