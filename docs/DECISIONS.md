# DECISIONS — Registro de decisiones (ADR)

Registro de las decisiones técnicas y de producto que sostienen la entrega del Reto 1.
Cada ADR conserva el contexto, la alternativa elegida, las alternativas descartadas y
las consecuencias. Las decisiones son fechadas y estables: si una se revisa, se añade
una nueva entrada que la sustituya en lugar de reescribir la historia.

Formato: `ID — Título`, estado, fecha, contexto, decisión, alternativas y consecuencias.

---

## TECH-001 — Detección con YOLOv8n en CPU

- **Estado:** Aceptada
- **Fecha:** 2026-12-06
- **Ámbito:** pipeline de visión (`src/process_yolo.py`)

### Contexto
El video tiene 8.993 frames (29,97 FPS, 300,07 s, 1920×1088). El entorno de ejecución no
garantiza GPU y el hackatón exige un resultado reproducible en una máquina de desarrollo
convencional. La precisión importa, pero el tiempo de procesamiento y la facilidad de
instalación también.

### Decisión
Usar `yolov8n.pt` (modelo nano de Ultralytics) en CPU, con `conf=0.35`, `iou=0.45` y las
clases COCO relevantes (`person`, `bicycle`, `car`, `motorcycle`, `bus`, `truck`). Las
infracciones se detectan con un filtro HSV sobre el ROI del vehículo (rojo > 25 %), no con
un modelo entrenado aparte.

### Alternativas consideradas

| Alternativa | Pros | Contras |
|---|---|---|
| **YOLOv8n en CPU (elegida)** | Instalación simple, sin GPU, ~6,8 FPS, reproducible | Menor precisión que modelos grandes; puede perder objetos pequeños |
| YOLOv8m/l en CPU | Mejor precisión en objetos pequeños | 3–5× más lento; el procesamiento pasaría de ~22 min a más de una hora |
| YOLOv8 con GPU o API en la nube | Mucho más rápido; precisión alta | Requiere hardware o credenciales; rompe la reproducibilidad local y añade coste |

### Consecuencias
- El pipeline completo tarda **1.324,73 s** (~22 min) y procesa a **6,79 FPS**.
- Los conteos son **máximos simultáneos por frame**, no objetos únicos; se documenta para
  evitar interpretaciones erróneas.
- La detección de infracción por color es explicable y no añade dependencias, pero es
  sensible a iluminación y oclusiones.
- Cualquier cambio de modelo o umbral debe re-ejecutar el pipeline y actualizar
  `salida.json` y el video anotado.

### Evidencia
`salida.json` → `metadatos_procesamiento`; `docs/ARCHITECTURE.md` → «Pipeline de video».

---

## TECH-002 — Video web H.264 720p CRF 31

- **Estado:** Aceptada
- **Fecha:** 2026-12-06
- **Ámbito:** `src/render_annotated.py`, `frontend/video_anotado.mp4`

### Contexto
El video original pesa 165,5 MB y el primer render de OpenCV usaba `mp4v`, que Chrome no
reproduce de forma fiable. El entregable debe verse en el navegador, incluir las cajas
quemadas y caber en un deploy estático gratuito sin sacrificar legibilidad.

### Decisión
Re-renderizar desde `salida.json` con FFmpeg/libx264: **1280×720**, `yuv420p`, **CRF 31**,
`+faststart`, sin audio. El resultado pesa **51,7 MB** y se reproduce en Chrome. El render
no vuelve a ejecutar YOLO: dibuja las detecciones ya guardadas.

### Alternativas consideradas

| Alternativa | Pros | Contras |
|---|---|---|
| **H.264 720p CRF 31 (elegida)** | Compatibilidad universal; ~51,7 MB; `faststart` para seek | Más pesado que H.265; 720p pierde detalle frente a 1080p |
| H.265/HEVC 720p | Mejor compresión | Soporte irregular en Chrome/Firefox; riesgo de no reproducirse |
| H.264 1080p CRF 23 | Más detalle y calidad | Archivo mucho mayor; más tiempo de codificación y de descarga |
| Mantener `mp4v` de OpenCV | Cero trabajo extra | No reproducible en navegadores; invalida la demo |

### Consecuencias
- El video es reproducible sin plugins y el seek funciona con `Range`/`206`.
- Las anotaciones van quemadas; el canvas interactivo es una capa adicional opcional.
- El archivo sigue siendo el activo más pesado del repo y del deploy; se sirve desde
  `frontend/` y no se versiona el original en Git.
- Un cambio de detecciones exige re-render, no re-inferencia.

### Evidencia
`docs/ARCHITECTURE.md` → «Pipeline de video»; checks 03–13, 31 y 36 de `verify.mjs`.

---

## ARC-001 — Frontend estático y Netlify

- **Estado:** Aceptada
- **Fecha:** 2026-12-06
- **Ámbito:** `frontend/`, `netlify.toml`

### Contexto
El dashboard es de solo lectura: carga un JSON, pinta métricas, una timeline y un video.
No hay autenticación, base de datos ni escritura. Se necesita una URL pública HTTPS con
el mínimo coste operativo y sin un build que añada puntos de fallo.

### Decisión
Construir el frontend con **HTML + CSS + JavaScript vanilla** y Chart.js por CDN, sin
framework ni paso de build. Publicar únicamente `frontend/` en **Netlify** mediante
`netlify.toml` (`publish = "frontend"`).

### Alternativas consideradas

| Alternativa | Pros | Contras |
|---|---|---|
| **Estático + Netlify (elegida)** | Cero build, deploy inmediato, HTTPS y cabeceras, gratis | Sin SSR; depende de CDN para Chart.js; `docs/` no se publica |
| React/Vite + Netlify | Componentes y ecosistema | Build, dependencias y configuración extra para una sola página |
| Backend propio (Node/Python) | Podría generar el JSON al vuelo | Infraestructura y mantenimiento innecesarios; no aporta al reto |
| GitHub Pages | Integrado con GitHub | Sin cabeceras personalizadas; rutas y caché menos controlables |

### Consecuencias
- El sitio se sirve como archivos estáticos; no hay servidor que mantener.
- `frontend/salida.json` es una copia obligatoria porque Netlify no publica la raíz.
- Chart.js es una dependencia externa de runtime; si la CDN falla, el gráfico no carga,
  pero las métricas y el video siguen funcionando.
- Los cambios en `docs/` o `src/` no requieren redeploy.

### Evidencia
`netlify.toml`; `frontend/`; deploy `6b160a58ee6b1563bb48c274`.

---

## ARC-002 — Servidor local con `Range`/`206`

- **Estado:** Aceptada
- **Fecha:** 2026-12-06
- **Ámbito:** `tools/serve_local.mjs`

### Contexto
Abrir el dashboard con `file:///` rompe el `fetch` de `/salida.json` y el seek del video.
`python3 -m http.server` responde `200` completo y sin `Accept-Ranges`; Chrome reinicia o
no puede saltar a un punto del MP4. El entorno local debe parecerse a producción.

### Decisión
Implementar un servidor estático mínimo en Node.js que envíe `Content-Type` correcto,
`Accept-Ranges: bytes`, `Content-Range` y **206 Partial Content** cuando llega una
petición `Range`. Se usa para desarrollo y para la verificación local.

### Alternativas consideradas

| Alternativa | Pros | Contras |
|---|---|---|
| **Servidor propio con Range/206 (elegida)** | Paridad con Netlify; sin dependencias; control total | Código propio que mantener; no es un servidor de producción |
| `python3 -m http.server` | Ya instalado; una línea | Sin `Range`; el seek falla; no representa producción |
| `npx serve` / `http-server` | Maduro y rápido de arrancar | Dependencia adicional; comportamiento de Range variable según versión |
| Servidor backend completo | Máxima flexibilidad | Sobredimensionado para archivos estáticos |

### Consecuencias
- El seek funciona en local y la verificación puede comprobar `206` de verdad.
- El servidor es solo para desarrollo; producción usa Netlify.
- Cualquier cambio en el manejo de rutas debe mantener la raíz del repo como base para
  que `/frontend/...` y `/salida.json` resuelvan igual que en el dashboard.

### Evidencia
`tools/serve_local.mjs`; checks 30 y 31; `docs/ARCHITECTURE.md` → «Servidor local».

---

## DES-001 — Overlay no interactivo y sin seek-on-click

- **Estado:** Aceptada
- **Fecha:** 2026-12-06
- **Ámbito:** `frontend/css/style.css`, `frontend/js/app.js`

### Contexto
El panel de información del video se superponía a la barra de controles nativa y los
clics sobre el video provocaban un seek. El usuario no podía pausar ni usar el volumen:
el overlay «se comía» los clics. La verificación con Chrome real lo detectó (check 24).

### Decisión
- El panel `.video-overlay-info` usa `pointer-events: none` y se eleva con
  `bottom: calc(var(--space-4) + 56px)` para dejar libre la barra nativa.
- Se elimina el seek-on-click del video; el usuario navega con la barra de progreso, la
  timeline y las flechas del teclado.
- Los controles nativos de Chrome siguen visibles y funcionales; el canvas de cajas se
  activa con un toggle explícito.

### Alternativas consideradas

| Alternativa | Pros | Contras |
|---|---|---|
| **Overlay no interactivo + controles nativos (elegida)** | Accesibilidad inmediata; menos código; controles conocidos | El overlay no puede tener botones propios; el seek es por barra/timeline |
| Controles personalizados | Control visual total | Más código, más estados y más riesgo de accesibilidad |
| Ocultar el overlay | Elimina el conflicto | Se pierde la información de frame/tiempo/objetos |
| Mantener seek-on-click | Un clic salta de punto | Compite con play/pausa y con la barra; fue el fallo original |

### Consecuencias
- Los controles nativos son la única fuente de verdad para play, volumen y pantalla
  completa; el overlay es solo informativo.
- El seek sigue disponible por la barra de progreso y por la timeline de infracción.
- La solución se validó con un clic real de Playwright (check 26), no con `play()`
  programático.

### Evidencia
`frontend/css/style.css` (`.video-overlay-info`); `frontend/js/app.js`; checks 24–26;
captura `tools/verify/artifacts/controls-crop.png`.

---

## TEST-001 — Playwright con Chrome real

- **Estado:** Aceptada
- **Fecha:** 2026-12-06
- **Ámbito:** `tools/verify/verify.mjs`

### Contexto
Las primeras comprobaciones se apoyaban en `curl`/HTTP 200 y en `play()` programático.
Ambas cosas pueden pasar mientras el usuario ve un video que no reproduce, un overlay que
tapa los controles o un seek que reinicia la descarga. Hacía falta evidencia del navegador
real, con códec, políticas de autoplay y layout.

### Decisión
Verificar con **Playwright** usando el canal `chrome` (Chrome instalado, no el Chromium
empaquetado) en modo headless. La suite ejecuta **36 aserciones**: HTTP, JSON, soporte
H.264, metadatos, reproducción real, clic nativo en play, seek al frame de infracción,
overlay, `Range`/`206`, consola, requests y maquetación. Se ejecuta en local y en
producción, y guarda capturas y un JSON de evidencia.

### Alternativas consideradas

| Alternativa | Pros | Contras |
|---|---|---|
| **Playwright + Chrome real (elegida)** | Comprueba códec, autoplay, clic y layout reales; repetible | Requiere Chrome y Node; headless no es un usuario humano |
| `curl` + HTTP 200 | Rápido y sin navegador | No prueba decodificación, reproducción ni controles |
| Playwright con Chromium empaquetado | Instalación autocontenida | No es el Chrome del usuario; puede diferir en códecs y controles |
| Checklist manual | Detecta lo visual | No es repetible ni fiable en cada cambio |

### Consecuencias
- La suite detectó el fallo del overlay y el del `Range` antes de la entrega.
- El resultado es **36/36** en local y producción con Chrome **158.0.8127.108**.
- La evidencia binaria (capturas) no se versiona; el JSON se regenera.
- CI puede ejecutar la suite si el runner tiene Chrome; si no, la verificación queda como
  paso manual documentado.

### Evidencia
`tools/verify/verify.mjs`; `tools/verify/artifacts/*.json`; `docs/TRACEABILITY.md`.

---

## DEP-001 — Despliegue en Netlify desde `frontend/`

- **Estado:** Aceptada
- **Fecha:** 2026-12-06
- **Ámbito:** `netlify.toml`, sitio público

### Contexto
El entregable exige una URL pública que reproduzca el video y muestre las métricas sin
instalar nada. El sitio es estático y el repositorio ya contiene `frontend/` con el JSON
y el MP4. Se necesita HTTPS, un dominio estable y un deploy reproducible.

### Decisión
Publicar **solo `frontend/`** en Netlify con `netlify.toml`, usando
`npx netlify-cli deploy --prod --dir=frontend`. El sitio queda en
<https://magenta-gecko-c2427d.netlify.app> (deploy `6b160a58ee6b1563bb48c274`).

### Alternativas consideradas

| Alternativa | Pros | Contras |
|---|---|---|
| **Netlify desde `frontend/` (elegida)** | HTTPS, CDN, deploy por CLI, gratis; `Range` gestionado | El plan gratuito inyecta su insignia; `docs/` no se publica |
| GitHub Pages | Integrado con el repo; gratis | Configuración de rutas y cabeceras más limitada; requiere rama/artefacto |
| Vercel | Experiencia similar a Netlify | Migración sin beneficio claro; otra configuración que mantener |
| Servidor propio | Control total | Coste, TLS, disponibilidad y operación fuera del alcance |

### Consecuencias
- El sitio público es de solo lectura y no expone `src/`, `data/` ni `docs/`.
- `frontend/salida.json` debe mantenerse sincronizado con el `salida.json` de la raíz.
- Los cambios de documentación no requieren redeploy; los de `frontend/` sí.
- La insignia «Powered by Netlify» es del plan gratuito y no forma parte del código.

### Evidencia
`netlify.toml`; check 01 en producción; `docs/TASKS.md` → «Parte 7».

---

## Índice rápido

| ID | Decisión | Archivo principal |
|---|---|---|
| TECH-001 | YOLOv8n en CPU | `src/process_yolo.py` |
| TECH-002 | H.264 720p CRF 31 | `src/render_annotated.py` |
| ARC-001 | Frontend estático + Netlify | `frontend/`, `netlify.toml` |
| ARC-002 | Servidor local con `Range`/`206` | `tools/serve_local.mjs` |
| DES-001 | Overlay no interactivo | `frontend/css/style.css`, `frontend/js/app.js` |
| TEST-001 | Playwright + Chrome real | `tools/verify/verify.mjs` |
| DEP-001 | Deploy Netlify desde `frontend/` | `netlify.toml` |

---

## ADR-008: No adoptar awslabs/aidlc-workflows (AI-DLC)

**Fecha:** 2026-12-07  
**Estado:** Aceptado (no aplicable)

### Contexto
Se evaluó `awslabs/aidlc-workflows` (AI-Driven Development Life Cycle) como posible framework para estructurar el desarrollo asistido por IA en el proyecto.

### Decisión
**No adoptar / no instalar.**

### Razones
1. **Alcance incorrecto**: AI-DLC es un framework para *estructurar el desarrollo de software asistido por IA* (workflow profiles: Classic, Feature, Bugfix, Infra, etc.), no un framework de MLOps / ML lifecycle. No cubre entrenamiento, inferencia, monitoreo de drift, registry de modelos, experiment tracking, data versioning.
2. **Proyecto en estado final**: El ciclo de desarrollo ya cerró (código → tests 37/37 → CI green → deploy automatizado → docs + SDLC). AI-DLC aporta valor para *trabajo futuro* con asistente IA, no para validar lo ya entregado.
3. **Overhead sin retorno**: Instalar `aidlc`, configurar harness (`opencode`), aprender 11 profiles y sus stages añade complejidad sin resolver ninguna deuda actual (AC-07, AC-10, runbooks operativos).
4. **Tooling actual suficiente**: opencode + skills (planificación, TDD, code-review, security, CI/CD) ya cubren lo que AI-DLC ofrecería para desarrollo asistido.

### Alternativas para trabajo futuro
Si el proyecto evoluciona y se quiere estructurar desarrollo asistido por IA:
- `aidlc config --harness opencode` + profiles: `feature`, `bugfix`, `infra`, `security-patch`, `refactor`.
- Para MLOps real: evaluar MLflow, Kubeflow, DVC, ClearML, ZenML (fuera de alcance de AI-DLC).

### Referencias
- Repo: https://github.com/awslabs/aidlc-workflows
- Docs: workflow profiles, scopes & depth, getting started



## ADR-009 — Conteos como máximo simultáneo por frame + métricas de contexto

- **Estado**: Aceptada (2026-12-07)
- **Contexto**: el campo oficial `cuentas` del esquema reporta máximos simultáneos por frame. Esto genera confusión frente al total de objetos únicos en el video.
- **Decisión**: mantener `cuentas` como máximo simultáneo (cumplimiento del esquema) y agregar campos extra de auditoría: `conteos_unicos_estimados` (tracks únicos aproximados) y `resumen_infracciones`/`eventos_infraccion` (deduplicados por track+tipo).
- **Consecuencias**: el entregable sigue siendo válido para el validador; los reportes deben aclarar explícitamente la semántica para evitar lecturas erróneas.


## ADR-010 — Hardening de seguridad previo a publicación

- **Estado**: Aceptada (2026-12-07)
- **Contexto**: auditoría de seguridad del propio código/config antes de publicar (sin pruebas activas contra producción).
- **Decisión**: CSP + headers de seguridad en Netlify; escape defensivo de datos dinámicos en frontend; bind local a 127.0.0.1; lock de dependencias Python usado en CI; pesos YOLO fuera de tracking; prueba de regresión `tests/test_security_config.py`.
- **Consecuencias**: menor superficie XSS/clickjacking/config drift; la insignia Netlify free puede quedar bloqueada por CSP (aceptado).
