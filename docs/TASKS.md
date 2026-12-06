# TASKS — Reto 1: Video

## Parte 1: Ingesta y análisis de video
- [ ] Copiar `video.mp4` y enunciado a `data/`
- [ ] Implementar `src/ingest_video.py`: lectura de video con OpenCV
- [ ] Implementar detección de objetos con YOLOv8n (carros, motos, autobuses, personas)
- [ ] Implementar detección de vehículos en rojo (infracciones)
- [ ] Criterio de conteo: máximo simultáneo por frame
- [ ] Generar `resultados_video.json` intermedio

## Parte 2: Generación de salida.json
- [ ] Implementar `src/generate_salida.py`
- [ ] Armar JSON con esquema oficial: reto, repositorio, commit, inicio, fin, procesados, cuentas
- [ ] Validar tipos y rangos (enteros 0–100.000, fechas ISO 8601)

## Parte 3: Validación
- [ ] Implementar `src/validator.py`
- [ ] Validar `salida.json` contra el esquema del validador oficial
- [ ] Ejecutar validador local antes de entregar

## Parte 4: GitHub y CI
- [ ] Inicializar repositorio git local
- [ ] Crear commits por parte SDD
- [ ] Agregar remote: `https://github.com/Migbolivar/hackathon-2026-video.git`
- [ ] Crear `.github/workflows/validate.yml`
- [ ] Push a rama `main`

## Documentación
- [ ] Crear `docs/PRD.md`
- [ ] Crear `docs/DESIGN.md`
- [ ] Crear `docs/TECH_STACK.md`
- [ ] Crear `docs/TASKS.md`
- [ ] Crear `docs/ARCHITECTURE.md`
- [ ] Crear `docs/USER_FLOWS.md`
- [ ] Crear `docs/ACCEPTANCE_CRITERIA.md`
- [ ] Crear `docs/README.md`
- [ ] Crear `docs/.env.example`
- [ ] Crear `README.md` en raíz
