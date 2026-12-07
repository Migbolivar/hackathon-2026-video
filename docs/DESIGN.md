# DESIGN — Reto 1: Video

## Dirección visual y principios de UX
El proyecto entrega dos experiencias complementarias:

1. **CLI**: `python main.py` procesa el video y muestra progreso por consola.
2. **Dashboard web**: inspección visual de métricas, timeline y video anotado.

El dashboard sigue una estética **oscura, densa en datos y profesional**, con acento cian,
tipografía serif para titulares y sans-serif para la interfaz. Principios:

- La métrica más importante (infracciones) se distingue por color, no solo por texto.
- El video es el protagonista; los controles no compiten con la imagen.
- Toda la información es legible sin depender del color.
- El estado de error siempre es visible y explicable.

## Sistema de diseño
Tokens en `frontend/css/style.css` (`:root`):

- **Superficies**: `--bg-deep` (#0a0f1a), `--bg-surface` (#111827),
  `--bg-elevated` (#1a2235), `--bg-input` (#0b1220).
- **Texto**: `--text-primary` (#f1f5f9), `--text-secondary` (#94a3b8),
  `--text-muted` (#64748b).
- **Acentos semánticos**: cian `--accent-primary` (#22d3ee), rojo
  `--accent-danger` (#f87171), verde `--accent-success` (#4ade80), ámbar
  `--accent-warning` (#fbbf24).
- **Colores por clase**: carros naranja, motos magenta, autobuses amarillo, personas
  verde, infracciones rojo.
- **Tipografía**: `Source Serif 4` para titulares, `Inter` para UI, monoespaciada para
  JSON y cifras.
- **Escala**: 11/13/15/18/24/36/56 px; espaciado base 4 px; radios 4–16 px.
- **Sombras y transiciones**: sombras suaves y transiciones de 120–300 ms.

## Componentes reutilizables
- **Header**: marca, navegación por anclas y descarga de `salida.json`.
- **Hero**: titular, resumen y tarjetas de métricas.
- **Panel de video**: reproductor, póster, toggle de cajas interactivas, pantalla
  completa y aviso de estado.
- **Sidebar**: métricas, gráfico Chart.js, timeline de eventos y visor JSON.
- **Modal**: detalle de una detección con clase, confianza, frame y timestamp.
- **Botones**: primario, secundario, texto e icono, con estados hover/focus/disabled.

## Estados
- **Cargando**: esqueletos y mensaje de carga mientras llega `salida.json`.
- **Procesando**: barra de progreso del pipeline en consola.
- **Éxito**: métricas, gráfico, timeline y video disponibles.
- **Error**: mensaje descriptivo si falla el `fetch`, el video o el códec.
- **Vacío**: aviso si no hay detecciones para el frame actual.

## Navegación y formularios
Navegación por anclas (`#video`, `#metricas`, `#timeline`, `#json`). No hay formularios
de entrada; la interacción principal es reproducir, hacer seek, activar el overlay,
abrir el modal y descargar el JSON.

## Responsive y accesibilidad
- **Breakpoints**: móvil (< 640 px), tablet (640–1023 px) y escritorio (≥ 1024 px).
- La rejilla de métricas pasa a 3 columnas desde 640 px y el layout a dos columnas
  desde 1024 px.
- `:focus-visible` con contorno cian en todos los controles.
- Atributos ARIA en navegación, métricas, timeline, modal y botones (21 atributos).
- `prefers-reduced-motion` desactiva animaciones y transiciones.
- Contraste alto texto/fondo y etiquetas con fondo para no depender del video.
- El canvas decorativo lleva `aria-hidden="true"`; la información equivalente está en
  el texto y la timeline.
