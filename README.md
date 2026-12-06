# Reto 1 — Video (Hackathon IA 2026)

Pipeline de visión computacional para el Reto 1 del Hackathon IA 2026.
Procesa `video.mp4`, detecta y cuenta vehículos, personas e infracciones,
y genera `salida.json` con el esquema oficial del validador.

## Estructura
```
P1IA/
├── .github/workflows/validate.yml   # CI: validación automática
├── data/
│   ├── video.mp4                    # Insumo del hackathon
│   └── IA_RETO_INDIVIDUAL_1_VIDEO_enunciado.pdf
├── docs/                            # Documentación Vibecoding
├── src/                             # Código fuente
├── main.py                          # Orquestador
├── salida.json                      # Archivo de entrega (generado)
├── requirements.txt                 # Dependencias
└── README.md
```

## Instalación
```bash
# 1. Crear entorno virtual
python -m venv .venv
source .venv/bin/activate      # Linux/Mac
# .venv\Scripts\activate       # Windows

# 2. Instalar dependencias
pip install -r requirements.txt
```

> Nota: La primera ejecución descargará automáticamente el modelo YOLOv8n (~6 MB).

## Uso
```bash
python main.py
```

Esto ejecutará las 3 partes:
1. **Ingesta**: analiza `video.mp4` y cuenta objetos
2. **Generación**: crea `salida.json`
3. **Validación**: verifica el formato contra el esquema oficial

## Validación del validador oficial
Abre `validador_salida.html` en tu navegador y carga `salida.json` para
verificar que el formato sea correcto.

## Despliegue a GitHub
```bash
git add .
git commit -m "feat: pipeline Reto 1 video completo"
git push origin main
```

## Documentación
Ver carpeta `docs/` para PRD, DESIGN, ARCHITECTURE, TECH_STACK, TASKS,
USER_FLOWS y ACCEPTANCE_CRITERIA.
