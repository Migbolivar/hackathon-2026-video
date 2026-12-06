# README — Reto 1: Video

## Descripción
Pipeline de visión computacional para el Reto 1 del Hackathon IA 2026. Procesa `video.mp4`, detecta y cuenta vehículos, personas e infracciones, y genera `salida.json` con el esquema oficial del validador.

## Estructura
- `data/`: insumos del hackathon (video.mp4, enunciado.pdf)
- `src/`: código fuente del pipeline
- `docs/`: documentación Vibecoding (PRD, DESIGN, ARCHITECTURE, etc.)
- `salida.json`: archivo de entrega (generado automáticamente)

## Instalación
```bash
# 1. Clonar el repositorio
git clone https://github.com/Migbolivar/hackathon-2026-video.git
cd hackathon-2026-video

# 2. Crear entorno virtual
python -m venv .venv
source .venv/bin/activate   # Linux/Mac
# .venv\Scripts\activate    # Windows

# 3. Instalar dependencias
pip install -r requirements.txt
```

## Uso
```bash
python main.py
```

Esto generará `salida.json` en la raíz del proyecto.

## Validación
Abrir `validador_salida.html` en el navegador y cargar `salida.json` para verificar el formato.

## Despliegue a GitHub
```bash
git add .
git commit -m "mensaje descriptivo"
git push origin main
```

## Documentación
Ver carpeta `docs/` para PRD, DESIGN, ARCHITECTURE, TECH_STACK, TASKS, USER_FLOWS y ACCEPTANCE_CRITERIA.
