# ARCHITECTURE — Reto 1: Video

## Estructura de carpetas
```
P1IA/
├── .github/workflows/validate.yml   # CI: validación automática
├── .vscode/                          # Configuración del editor
├── data/                             # Insumos del hackathon (video.mp4, enunciado.pdf)
├── docs/                             # Documentación Vibecoding
├── src/                              # Código fuente
│   ├── ingest_video.py               # Parte 1: detección y conteo
│   ├── generate_salida.py            # Parte 2: armado de salida.json
│   └── validator.py                  # Parte 3: validación de formato
├── main.py                           # Orquestador del pipeline
├── salida.json                       # Archivo de entrega (generado)
├── requirements.txt                  # Dependencias Python
└── README.md                         # Instrucciones de uso
```

## Flujo de datos
1. `main.py` invoca `src/ingest_video.py`
2. `ingest_video.py` lee `data/video.mp4` con OpenCV
3. YOLOv8n detecta objetos en cada frame; se registra el máximo simultáneo por clase
4. OpenCV HSV detecta vehículos en rojo (infracciones)
5. `src/generate_salida.py` arma `salida.json` con metadatos y conteos
6. `src/validator.py` valida el esquema antes de finalizar

## Componentes
- **ingest_video.py**: entrada de video, detección, conteo
- **generate_salida.py**: transformación a formato de salida
- **validator.py**: control de calidad del JSON de salida
- **main.py**: punto de entrada y orquestación

## Base de datos
No aplica (no se usa base de datos; el entregable es un archivo JSON).

## Autenticación/autorización
No aplica (script local sin usuarios).

## Servicios externos
No aplica (todo el procesamiento es local).

## Arquitectura de IA
YOLOv8n ejecuta inferencia local sobre cada frame del video. No se envían datos a servicios en la nube.

## Configuración de entorno
Variables en `.env.example` (placeholder para futuras extensiones).

## Manejo de errores
- Si no se encuentra `video.mp4`, el script termina con mensaje descriptivo.
- Si YOLOv8n no puede cargar el modelo, se informa al usuario.
- Si `salida.json` no pasa validación, se reporta el error específico.

## Pruebas y despliegue
- Prueba manual: ejecutar `python main.py` y revisar `salida.json`.
- CI: GitHub Actions valida en cada push.
