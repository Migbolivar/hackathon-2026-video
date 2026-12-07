# PRD — Reto 1: Video (Hackathon IA 2026)

## 1. Problema
El reto individual 1 del Hackathon IA 2026 requiere analizar un archivo de video (`video.mp4`) y generar un archivo `salida.json` con conteos de objetos detectados: carros, motos, autobuses, personas e infracciones (vehículos en rojo). El resultado debe cumplir estrictamente el esquema del validador público del hackatón.

## 2. Propuesta de valor
Proveer un pipeline automatizado en Python que procese video, detecte objetos con YOLOv8n, cuente métricas de tráfico y genere el `salida.json` listo para entregar al validador oficial, reduciendo el esfuerzo manual y asegurando el formato correcto. Como valor añadido, se entrega un video anotado reproducible y un dashboard web para inspeccionar los resultados.

## 3. Usuarios objetivo
- Participantes del Hackathon IA 2026
- Evaluadores del Sistema de Evaluación del Hackatón
- Público que quiera revisar la demo sin instalar Python

## 4. User journeys y user stories
- Como participante, quiero procesar `video.mp4` y obtener `salida.json` para entregar al validador.
- Como evaluador, quiero validar que `salida.json` cumpla el esquema oficial sin errores de formato.
- Como evaluador, quiero reproducir el video anotado y revisar las detecciones en un navegador.
- Como visitante, quiero abrir una URL pública y ver las métricas sin descargar el repositorio.

## 5. Requerimientos funcionales
- Leer `video.mp4` frame a frame.
- Detectar y contar: carros, motos, autobuses, personas, infracciones (vehículos en rojo).
- Criterio de conteo: máximo simultáneo por frame.
- Generar `salida.json` con el esquema exacto del validador.
- Validar `salida.json` contra el esquema antes de entregar.
- Generar un video anotado H.264 reproducible en navegadores.
- Servir un dashboard que consuma `salida.json` y el video por HTTP.

## 6. Requerimientos no funcionales
- El pipeline debe ejecutarse en Python 3.10+.
- Dependencias mínimas y documentadas en `requirements.txt`.
- Código comentado y documentado.
- Compatible con CPU (sin requerir GPU obligatoriamente).
- El video debe ser H.264 (no H.265) para compatibilidad con Chrome, Edge, Firefox y Safari.
- El servidor local debe soportar `Range`/`206` para que el seek no reinicie el video.
- El dashboard debe ser responsive, accesible por teclado y tolerante a errores de red.
- El sitio público debe servirse por HTTPS.

## 7. Alcance del MVP
- Procesar un solo video (`video.mp4`).
- Generar `salida.json` válido.
- Validación local del formato.
- Video anotado reproducible.
- Dashboard local y desplegado.

## 8. Fuera de alcance
- Procesamiento de múltiples videos en lote.
- Entrenamiento de un modelo propio.
- Autenticación de usuarios o base de datos.
- Edición del video desde el navegador.

## 9. Criterios de éxito
- `salida.json` pasa la validación del validador oficial (`validador_salida.html`).
- El repositorio en GitHub contiene código fuente, documentación, `salida.json` y el video.
- Commit y push exitosos a `https://github.com/Migbolivar/hackathon-2026-video`.
- La demo pública reproduce el video, muestra las métricas y permite llegar al frame de infracción.
- La verificación automática con Chrome real reporta 36/36 comprobaciones en local y producción.
