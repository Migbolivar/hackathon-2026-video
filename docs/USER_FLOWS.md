# USER_FLOWS — Reto 1: Video

## Flujo principal
1. Usuario coloca `video.mp4` en `data/`
2. Usuario ejecuta `python main.py`
3. Sistema lee el video frame a frame
4. YOLOv8n detecta objetos y OpenCV detecta vehículos en rojo
5. Sistema calcula máximos simultáneos por categoría
6. Sistema genera `salida.json` con el esquema oficial
7. Sistema valida el formato de `salida.json`
8. Usuario entrega `salida.json` al validador del hackatón

## Estados del flujo
- **Inicio**: `python main.py`
- **Procesamiento**: lectura de video y detección
- **Salida**: `salida.json` generado
- **Validación**: verificación de esquema
- **Fin**: listo para entregar

## Puntos de decisión
- Si el video no existe → error y fin
- Si la detección falla → error y fin
- Si el JSON no es válido → error y fin
