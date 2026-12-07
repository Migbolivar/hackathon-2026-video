# Reto 1 — Video (Hackathon IA 2026)

Pipeline de visión computacional y dashboard web para el Reto 1 del Hackathon IA 2026.
Procesa `data/video.mp4` con YOLOv8n, detecta carros, motos, autobuses, personas e
infracciones (vehículos rojos), genera `salida.json` con el esquema oficial y un video
anotado reproducible en el navegador.

**Demo:** <https://magenta-gecko-c2427d.netlify.app>

## Resultado

| Métrica | Valor |
|---|---|
| Frames procesados | 8.993 (29,97 FPS, 300,07 s) |
| Carros | 8 |
| Motos | 7 |
| Autobuses | 3 |
| Personas | 17 |
| Infracciones | 1 (desde el frame 731, t = 24,39 s) |
| Procesamiento | 1.324,73 s en CPU (~6,8 FPS) |
| Video anotado | H.264 High, 1280x720, yuv420p, `+faststart`, 51,7 MB |
| Verificación | 36/36 comprobaciones con Chrome real (local y producción) |

> Los conteos son **máximos simultáneos por frame**, no el total de objetos únicos que
> aparecen en el video. Es el criterio del enunciado.

## Estructura

```
P1IA/
├── data/
│   └── video.mp4                    # Insumo del hackathon (no versionado)
├── src/
│   ├── process_yolo.py              # Detección YOLOv8 + salida.json + video raw
│   ├── render_annotated.py          # Re-render H.264 desde salida.json
│   ├── validator.py                 # Validación del esquema oficial
│   ├── ingest_video.py              # Pipeline anterior (referencia)
│   └── generate_salida.py           # Pipeline anterior (referencia)
├── frontend/
│   ├── index.html                   # Dashboard
│   ├── css/style.css
│   ├── js/app.js
│   ├── video_anotado.mp4            # Video final H.264 para el navegador
│   ├── poster.jpg                   # Frame de la infracción (24,5 s)
│   └── salida.json                  # Copia servida por el frontend
├── tools/
│   ├── serve_local.mjs              # Servidor local con Range/206
│   └── verify/                      # Verificación con Playwright + Chrome
├── docs/                            # PRD, arquitectura, diseño, etc.
├── main.py                          # Orquestador del pipeline
├── salida.json                      # Entregable oficial
├── netlify.toml                     # Configuración de despliegue
└── README.md
```

## Requisitos

- Python 3.10+ (probado con 3.12)
- `ffmpeg` en el `PATH` (para el video H.264)
- Node.js 20+ (solo para el servidor local y la verificación)
- Google Chrome (la verificación usa el canal `chrome` de Playwright)

## Instalación

```bash
python -m venv .venv
source .venv/bin/activate        # Linux/macOS
# .venv\Scripts\activate         # Windows

pip install -r requirements.txt
```

> La primera ejecución descarga `yolov8n.pt` (~6 MB). El archivo también queda en la
> raíz del repositorio.

## Pipeline

```bash
python main.py
```

Esto ejecuta:

1. `src/process_yolo.py`: lee el video frame a frame, detecta objetos con YOLOv8n,
   marca vehículos rojos como infracción y escribe `salida.json` con las detecciones
   por frame.
2. `src/validator.py`: valida el esquema oficial de `salida.json`.

El video raw que produce OpenCV (`video_anotado.mp4` en la raíz) usa el códec `mp4v`,
que no es fiable en navegadores. Para generar el video web se re-renderiza desde
`salida.json` **sin volver a ejecutar YOLO**:

```bash
python src/render_annotated.py --crf 31
```

Salida por defecto: `frontend/video_anotado.mp4` (H.264, 1280x720, `yuv420p`,
`+faststart`, sin audio). Opciones útiles:

```bash
python src/render_annotated.py --max-frames 120 --output /tmp/prueba.mp4
python src/render_annotated.py --width 1920 --height 1080 --crf 28
```

Para regenerar el póster del frame de la infracción:

```bash
ffmpeg -ss 24.5 -i frontend/video_anotado.mp4 -frames:v 1 -q:v 3 frontend/poster.jpg
```

## Frontend local

El dashboard consume `/salida.json` y el video por HTTP. **No abras `index.html` con
`file:///`**: el `fetch` y el seek del video fallan.

```bash
# Desde la raíz del repositorio
node tools/serve_local.mjs
```

Abre <http://localhost:8000/frontend/index.html>. Para otro puerto:

```bash
PORT=8080 node tools/serve_local.mjs
```

`tools/serve_local.mjs` implementa `Range`/`206`, igual que Netlify. No uses
`python3 -m http.server`: devuelve `200` completo y Chrome reinicia el video al hacer
seek.

## Verificación automática

La verificación abre la página con Chrome real (Playwright), comprueba HTTP, JSON,
soporte H.264, metadatos, `play()`, avance real, seek a la infracción, overlay,
`Range`, consola, requests y maquetación. Guarda capturas y un JSON de evidencia en
`tools/verify/artifacts/` (ignorado por Git).

```bash
cd tools/verify
npm install

# Local (con tools/serve_local.mjs corriendo)
node verify.mjs http://localhost:8000/frontend/index.html

# Producción
node verify.mjs https://magenta-gecko-c2427d.netlify.app/
```

Resultado esperado: `36 passed, 0 failed`.

## Despliegue

El sitio se publica desde `frontend/` con `netlify.toml`:

```bash
npx netlify-cli deploy --prod --dir=frontend
```

El video y el póster llevan cabeceras de caché larga; `salida.json` se sirve como
`application/json`. El plan gratuito de Netlify inyecta su insignia «Powered by
Netlify» en la esquina inferior derecha; no forma parte del código del proyecto.

## Validación oficial

`salida.json` cumple el esquema del validador del hackatón y pasa la validación local:

```bash
python src/validator.py
```

También puedes cargar `salida.json` en el validador oficial del hackatón si dispones
del HTML publicado por la organización.

## Documentación

- [docs/PRD.md](docs/PRD.md) — problema, alcance y criterios de éxito
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — pipeline, frontend y despliegue
- [docs/DESIGN.md](docs/DESIGN.md) — sistema visual y accesibilidad
- [docs/TECH_STACK.md](docs/TECH_STACK.md) — tecnologías y versiones
- [docs/TASKS.md](docs/TASKS.md) — tareas completadas
- [docs/USER_FLOWS.md](docs/USER_FLOWS.md) — flujos de usuario
- [docs/ACCEPTANCE_CRITERIA.md](docs/ACCEPTANCE_CRITERIA.md) — criterios de aceptación AC-01…AC-15
- [docs/TRACEABILITY.md](docs/TRACEABILITY.md) — criterio → evidencia → estado y mapa de los 36 checks
- [docs/DECISIONS.md](docs/DECISIONS.md) — decisiones técnicas (ADRs)
- [docs/LESSONS.md](docs/LESSONS.md) — lecciones aprendidas

## Notas

- `data/video.mp4` no se versiona por tamaño; `salida.json` sí es parte del entregable.
- `frontend/salida.json` es una copia necesaria porque Netlify publica solo `frontend/`.
- El video final está en H.264 (no H.265) para compatibilidad con Chrome, Edge, Firefox
  y Safari.
- Los artefactos de verificación (`tools/verify/artifacts/`) y `node_modules/` no se
  versionan.
