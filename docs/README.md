# README — Reto 1: Video

## Descripción
Pipeline de visión computacional y dashboard web para el Reto 1 del Hackathon IA 2026.
Procesa `data/video.mp4`, detecta carros, motos, autobuses, personas e infracciones
(vehículos rojos), y genera `salida.json` con el esquema oficial del validador, además
de un video anotado reproducible en el navegador.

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

Los conteos son **máximos simultáneos por frame**, no el total de objetos únicos.

## Estructura
- `data/`: insumos del hackathon (`video.mp4`, enunciado)
- `src/`: pipeline (`process_yolo.py`, `render_annotated.py`, `validator.py`)
- `frontend/`: dashboard, video H.264, póster y copia de `salida.json`
- `tools/`: servidor local con Range y verificación con Playwright
- `docs/`: documentación (PRD, DESIGN, ARCHITECTURE, etc.)
- `salida.json`: archivo de entrega (generado)

## Instalación
```bash
git clone https://github.com/Migbolivar/hackathon-2026-video.git
cd hackathon-2026-video

python -m venv .venv
source .venv/bin/activate   # Linux/macOS
# .venv\Scripts\activate    # Windows

pip install -r requirements.txt
```

Requiere además `ffmpeg` en el `PATH` y Node.js 20+ para el servidor local y la
verificación.

## Uso
```bash
python main.py
```

Esto ejecuta `src/process_yolo.py` (detección YOLOv8 + `salida.json`) y
`src/validator.py` (esquema oficial). El video web se genera aparte, sin repetir YOLO:

```bash
python src/render_annotated.py --crf 31
```

## Frontend local
No abras `frontend/index.html` con `file:///`: el `fetch` de `/salida.json` y el seek
del video fallan. Usa el servidor con soporte `Range`/`206`:

```bash
node tools/serve_local.mjs
# http://localhost:8000/frontend/index.html
```

## Verificación
```bash
cd tools/verify
npm install
node verify.mjs http://localhost:8000/frontend/index.html
node verify.mjs https://magenta-gecko-c2427d.netlify.app/
```

Resultado esperado: `36 passed, 0 failed`. Las capturas y el JSON de evidencia quedan
en `tools/verify/artifacts/` (ignorado por Git).

## Validación
`python src/validator.py` valida el esquema local. También puedes cargar `salida.json`
en el validador oficial del hackatón si dispones del HTML publicado por la organización.

## Despliegue a GitHub
```bash
git add .
git commit -m "mensaje descriptivo"
git push origin main
```

El sitio se publica desde `frontend/` con `netlify.toml`:

```bash
npx netlify-cli deploy --prod --dir=frontend
```

## Documentación
- [PRD.md](PRD.md) — problema, alcance y criterios de éxito
- [DESIGN.md](DESIGN.md) — sistema visual y accesibilidad
- [ARCHITECTURE.md](ARCHITECTURE.md) — pipeline, frontend y despliegue
- [TECH_STACK.md](TECH_STACK.md) — tecnologías y versiones
- [TASKS.md](TASKS.md) — tareas completadas
- [USER_FLOWS.md](USER_FLOWS.md) — flujos de usuario
- [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md) — criterios AC-01…AC-15
- [TRACEABILITY.md](TRACEABILITY.md) — criterio → evidencia → estado y mapa de los 36 checks
- [DECISIONS.md](DECISIONS.md) — ADRs: TECH, ARC, DES, TEST y DEP
- [LESSONS.md](LESSONS.md) — lecciones LL-001…LL-004
