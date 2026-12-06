# PRD — Reto 1: Video (Hackathon IA 2026)

## 1. Problema
El reto individual 1 del Hackathon IA 2026 requiere analizar un archivo de video (`video.mp4`) y generar un archivo `salida.json` con conteos de objetos detectados: carros, motos, autobuses, personas e infracciones (vehículos en rojo). El resultado debe cumplir estrictamente el esquema del validador público del hackatón.

## 2. Propuesta de valor
Proveer un pipeline automatizado en Python que procese video, detecte objetos con YOLOv8n, cuente métricas de tráfico y genere el `salida.json` listo para entregar al validador oficial, reduciendo el esfuerzo manual y asegurando el formato correcto.

## 3. Usuarios objetivo
- Participantes del Hackathon IA 2026
- Evaluadores del Sistema de Evaluación del Hackatón

## 4. User journeys y user stories
- Como participante, quiero procesar `video.mp4` y obtener `salida.json` para entregar al validador.
- Como evaluador, quiero validar que `salida.json` cumpla el esquema oficial sin errores de formato.

## 5. Requerimientos funcionales
- Leer `video.mp4` frame a frame.
- Detectar y contar: carros, motos, autobuses, personas, infracciones (vehículos en rojo).
- Criterio de conteo: máximo simultáneo por frame.
- Generar `salida.json` con el esquema exacto del validador.
- Validar `salida.json` contra el esquema antes de entregar.

## 6. Requerimientos no funcionales
- El script debe ejecutarse en Python 3.10+.
- Dependencias mínimas y documentadas en `requirements.txt`.
- Código comentado y documentado.
- Compatible con CPU (sin requerir GPU obligatoriamente).

## 7. Alcance del MVP
- Procesar un solo video (`video.mp4`).
- Generar `salida.json` válido.
- Validación local del formato.

## 8. Fuera de alcance
- Interfaz de usuario gráfica.
- Procesamiento de múltiples videos en lote.
- Despliegue en la nube (el entregable es el archivo JSON + código en GitHub).

## 9. Criterios de éxito
- `salida.json` pasa la validación del validador oficial (`validador_salida.html`).
- El repositorio en GitHub contiene código fuente, documentación y `salida.json`.
- Commit y push exitosos a `https://github.com/Migbolivar/hackathon-2026-video`.
