# DESIGN — Reto 1: Video

## Dirección visual y principios de UX
Este reto entrega un script de línea de comandos (CLI), no una aplicación con interfaz gráfica. La experiencia de usuario se centra en:
- Un solo punto de entrada: `python main.py`
- Salida clara por consola con indicadores de progreso
- Generación automática de `salida.json` en la raíz del proyecto

## Componentes reutilizables
- `src/ingest_video.py`: lógica de lectura de video y detección de objetos
- `src/generate_salida.py`: armado del JSON de salida
- `src/validator.py`: validación del esquema de salida
- `main.py`: orquestador del pipeline

## Estados
- **Cargando**: mensaje al iniciar detección
- **Procesando**: indicador de frame actual / total
- **Éxito**: `salida.json` generado y validado
- **Error**: mensaje descriptivo si falla la detección o la validación

## Navegación y formularios
No aplica (interfaz de consola).

## Responsive y accesibilidad
No aplica (script CLI).
