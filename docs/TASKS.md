# TASKS — Reto 1: Video

## Parte 1: Ingesta y análisis de video
- [x] Copiar `video.mp4` y enunciado a `data/`
- [x] Implementar lectura de video con OpenCV (`src/process_yolo.py`)
- [x] Implementar detección de objetos con YOLOv8n (carros, motos, autobuses, personas)
- [x] Implementar detección de vehículos en rojo (infracciones)
- [x] Criterio de conteo: máximo simultáneo por frame
- [x] Generar `resultados_video.json` intermedio

## Parte 2: Generación de salida.json
- [x] Armar JSON con esquema oficial: reto, repositorio, commit, inicio, fin, procesados, cuentas
- [x] Validar tipos y rangos (enteros 0–100.000, fechas ISO 8601)
- [x] Usar el repositorio y el commit reales (no placeholders)
- [x] Incluir detecciones por frame y metadatos de procesamiento

## Parte 3: Validación
- [x] Implementar `src/validator.py`
- [x] Validar `salida.json` contra el esquema del validador oficial
- [x] Ejecutar validador local antes de entregar

## Parte 4: Video anotado reproducible
- [x] Implementar `src/render_annotated.py` (re-render sin repetir YOLO)
- [x] Codificar H.264 1280x720, `yuv420p`, `+faststart`, sin audio
- [x] Verificar reproducción real en Chrome (no solo HTTP 200)
- [x] Generar póster del frame de infracción (24,5 s)

## Parte 5: Frontend
- [x] Dashboard oscuro con métricas, timeline y Chart.js
- [x] Canvas de cajas interactivas con toggle (desactivado por defecto)
- [x] Visor de `salida.json` y modal de detalle
- [x] Manejo de errores de red, video y códec
- [x] Responsive en 3 breakpoints y accesibilidad (`focus-visible`, ARIA, reduced motion)
- [x] Corregir overflow horizontal y tokens CSS inválidos

## Parte 6: Servidor local y verificación
- [x] Implementar `tools/serve_local.mjs` con `Range`/`206`
- [x] Implementar `tools/verify/verify.mjs` con Playwright + Chrome real
- [x] 36/36 comprobaciones en local
- [x] 36/36 comprobaciones en producción

## Parte 7: GitHub, CI y despliegue
- [x] Inicializar repositorio git local
- [x] Crear commits por parte SDD
- [x] Agregar remote: `https://github.com/Migbolivar/hackathon-2026-video.git`
- [x] Crear `.github/workflows/validate.yml`
- [x] Push a rama `main`
- [x] Configurar `netlify.toml` para publicar `frontend/`
- [x] Desplegar en <https://magenta-gecko-c2427d.netlify.app>

## Documentación
- [x] Crear `docs/PRD.md`
- [x] Crear `docs/DESIGN.md`
- [x] Crear `docs/TECH_STACK.md`
- [x] Crear `docs/TASKS.md`
- [x] Crear `docs/ARCHITECTURE.md`
- [x] Crear `docs/USER_FLOWS.md`
- [x] Crear `docs/ACCEPTANCE_CRITERIA.md`
- [x] Crear `docs/README.md`
- [x] Crear `docs/.env.example`
- [x] Crear `README.md` en raíz
