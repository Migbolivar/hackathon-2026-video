# TECH_STACK — Reto 1: Video

| Capa | Tecnología | Versión | Reasoning |
|------|------------|---------|-----------|
| Lenguaje | Python | 3.12 | Estándar para visión computacional, fácil de leer y mantener |
| Video / CV | OpenCV | 4.x | Lectura frame a frame, dibujo de cajas y detección HSV |
| Detección de objetos | YOLOv8n (ultralytics) | 8.x | Modelo nano ligero para car, motorcycle, bus, person, truck |
| Detección de color (infracciones) | OpenCV HSV | 4.x | Detecta vehículos rojos sin dependencia extra |
| Render de video | FFmpeg + libx264 | 6.x | H.264 reproducible en Chrome, Edge, Firefox y Safari |
| Generación JSON | json (stdlib) | — | Sin dependencias externas |
| Fechas | datetime + dateutil | — | ISO 8601 con offset -04:00 |
| Frontend | HTML + CSS + JavaScript | — | Sin framework ni build; carga rápida |
| Gráficos | Chart.js | 4.x (CDN) | Gráfico de conteos sin empaquetado |
| Servidor local | Node.js | 20+ | Servidor estático con `Range`/`206` |
| Verificación | Playwright + Chrome real | 1.x | Comprueba reproducción, seek, red y maquetación |
| Entorno | venv + pip | — | Aislamiento de dependencias |
| Deploy | Netlify | — | Publica `frontend/` con HTTPS y caché |
| CI | GitHub Actions | — | Validación automática en cada push |

## Dependencias principales
- `opencv-python`
- `ultralytics`
- `python-dateutil`

## Dependencias de desarrollo
- `ffmpeg` (sistema)
- `node` + `npm`
- `@playwright/test` / `playwright` (en `tools/verify`)
- Google Chrome (canal `chrome` de Playwright)
