# TECH_STACK — Reto 1: Video

| Capa | Tecnología | Versión | Reasoning |
|------|------------|---------|-----------|
| Lenguaje | Python | 3.12 | Estándar para visión computacional, fácil de leer y mantener |
| Video / CV | OpenCV | 4.x | Lectura de video frame a frame, manejo de frames y colores |
| Detección de objetos | YOLOv8n (ultralytics) | 8.x | Modelo nano ligero, preciso para clases: car, motorcycle, bus, person |
| Detección de color (infracciones) | OpenCV HSV | 4.x | Detecta vehículos en rojo sin dependencia extra |
| Generación JSON | json (stdlib) | — | Sin dependencias externas |
| Fechas | datetime + dateutil | — | ISO 8601 con offset -04:00 |
| Entorno | venv + pip | — | Aislamiento de dependencias |
| CI | GitHub Actions | — | Validación automática en cada push |

## Dependencias principales
- `opencv-python`
- `ultralytics`
- `python-dateutil`
