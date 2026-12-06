#!/usr/bin/env python3
"""
Orquestador del pipeline Reto 1 — Video (Hackathon IA 2026) con YOLOv8.

Ejecuta:
  1. src/process_yolo.py   — Detección real con YOLOv8 + video anotado
  2. src/validator.py       — Validación contra esquema oficial
"""

import subprocess
import sys
from pathlib import Path

SCRIPTS = [
    "src/process_yolo.py",
    "src/validator.py",
]


def run(script: str) -> None:
    path = Path(script)
    if not path.exists():
        print(f"[ERROR] No se encontró: {script}")
        sys.exit(1)

    print(f"\n{'=' * 70}")
    print(f"▶ Ejecutando: {script}")
    print(f"{'=' * 70}\n")

    result = subprocess.run([sys.executable, str(path)], cwd=Path(__file__).resolve().parent)
    if result.returncode != 0:
        print(f"\n[ERROR] {script} falló con código {result.returncode}")
        sys.exit(result.returncode)

    print(f"\n[OK] {script} completado\n")


def main() -> None:
    print("🚀 Iniciando pipeline Reto 1 — Video (YOLOv8)")
    for script in SCRIPTS:
        run(script)
    print("✅ Pipeline finalizado. Revisa video_anotado.mp4 y salida.json")


if __name__ == "__main__":
    main()