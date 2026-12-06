#!/usr/bin/env python3
"""
Parte 2 — Generación de salida.json.

Lee resultados_video.json y genera salida.json con el esquema oficial
del validador del hackatón (reto: video).

Uso:
    python src/generate_salida.py
"""

import json
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
RESULTADOS_PATH = BASE_DIR / "resultados_video.json"
SALIDA_PATH = BASE_DIR / "salida.json"

# Offset de zona horaria Venezuela (-04:00)
OFFSET_VE = timedelta(hours=-4)


def main() -> None:
    print("=" * 60)
    print("PARTE 2 — Generación de salida.json")
    print("=" * 60)

    if not RESULTADOS_PATH.exists():
        print(f"[ERROR] No se encontró {RESULTADOS_PATH}")
        print("        Ejecuta primero: python src/ingest_video.py")
        sys.exit(1)

    with open(RESULTADOS_PATH, "r", encoding="utf-8") as f:
        resultados = json.load(f)

    cuentas = resultados.get("cuentas", {})

    ahora = datetime.now(timezone(OFFSET_VE))
    fin = ahora + timedelta(seconds=1)

    salida = {
        "reto": "video",
        "repositorio": "hackathon-ia/participante-017",
        "commit": "0" * 40,  # Se remplaza con el hash real al hacer commit
        "inicio": ahora.isoformat(),
        "fin": fin.isoformat(),
        "procesados": [
            {
                "archivo": "video.mp4",
                "hora": ahora.isoformat(),
            }
        ],
        "cuentas": {
            "carros": int(cuentas.get("carros", 0)),
            "motos": int(cuentas.get("motos", 0)),
            "autobuses": int(cuentas.get("autobuses", 0)),
            "personas": int(cuentas.get("personas", 0)),
            "infracciones": int(cuentas.get("infracciones", 0)),
        },
    }

    with open(SALIDA_PATH, "w", encoding="utf-8") as f:
        json.dump(salida, f, ensure_ascii=False, indent=2)

    print(f"[+] salida.json generado en: {SALIDA_PATH}")
    print(f"    Cuentas: {salida['cuentas']}")


if __name__ == "__main__":
    main()
