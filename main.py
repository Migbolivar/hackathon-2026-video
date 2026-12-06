#!/usr/bin/env python3
"""
Orquestador del pipeline Reto 1 — Video (Hackathon IA 2026).

Ejecuta las 3 partes del pipeline:
  1. src/ingest_video.py   — Análisis de video y conteo de objetos
  2. src/generate_salida.py — Generación de salida.json
  3. src/validator.py       — Validación contra el esquema oficial
"""

import subprocess
import sys
from pathlib import Path

SCRIPTS = [
    "src/ingest_video.py",
    "src/generate_salida.py",
    "src/validator.py",
]


def run(script: str) -> None:
    path = Path(script)
    if not path.exists():
        print(f"[ERROR] No se encontró el script: {script}")
        sys.exit(1)

    print(f"\n{'=' * 60}")
    print(f"▶ Ejecutando: {script}")
    print(f"{'=' * 60}\n")

    result = subprocess.run([sys.executable, str(path)], cwd=Path(__file__).resolve().parent)
    if result.returncode != 0:
        print(f"\n[ERROR] El script {script} falló con código {result.returncode}")
        sys.exit(result.returncode)

    print(f"\n[OK] {script} completado exitosamente\n")


def main() -> None:
    print("🚀 Iniciando pipeline Reto 1 — Video")
    for script in SCRIPTS:
        run(script)
    print("✅ Pipeline finalizado. Revisa salida.json")


if __name__ == "__main__":
    main()
