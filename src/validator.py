#!/usr/bin/env python3
"""
Parte 3 — Validación de salida.json contra el esquema oficial.

Valida que salida.json cumpla con el formato requerido por el validador
del hackatón (reto: video).

Uso:
    python src/validator.py
"""

import json
import re
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
SALIDA_PATH = BASE_DIR / "salida.json"

# Patrón de commit: 40 caracteres hexadecimales
PATRON_COMMIT = re.compile(r"^[0-9a-fA-F]{40}$")
# Patrón de archivo: solo nombre sin rutas
PATRON_ARCHIVO = re.compile(r"^[A-Za-z0-9._-]+$")


def main() -> None:
    print("=" * 60)
    print("PARTE 3 — Validación de salida.json")
    print("=" * 60)

    if not SALIDA_PATH.exists():
        print(f"[ERROR] No se encontró {SALIDA_PATH}")
        sys.exit(1)

    with open(SALIDA_PATH, "r", encoding="utf-8") as f:
        salida = json.load(f)

    errores = []

    # 1. reto debe ser exactamente "video"
    if salida.get("reto") != "video":
        errores.append("Campo 'reto' debe ser exactamente 'video'")

    # 2. repositorio: string no vacío, patrón válido
    repositorio = salida.get("repositorio", "")
    if not repositorio or not re.match(r"^[A-Za-z0-9._/-]+$", repositorio):
        errores.append("Campo 'repositorio' inválido")

    # 3. commit: 40 caracteres hexadecimales
    commit = salida.get("commit", "")
    if not PATRON_COMMIT.match(commit):
        errores.append("Campo 'commit' debe tener 40 caracteres hexadecimales")

    # 4. inicio y fin: ISO 8601 con zona horaria
    for campo in ["inicio", "fin"]:
        valor = salida.get(campo, "")
        if not valor:
            errores.append(f"Campo '{campo}' está vacío")
        else:
            try:
                # Validar formato básico ISO 8601
                datetime.fromisoformat(valor)
            except Exception:
                errores.append(f"Campo '{campo}' no es una fecha ISO 8601 válida: {valor}")

    # 5. fin debe ser posterior a inicio
    try:
        inicio = datetime.fromisoformat(salida.get("inicio", ""))
        fin = datetime.fromisoformat(salida.get("fin", ""))
        if fin <= inicio:
            errores.append("Campo 'fin' debe ser posterior a 'inicio'")
    except Exception:
        pass

    # 6. procesados: lista con objetos {archivo, hora}
    procesados = salida.get("procesados", [])
    if not isinstance(procesados, list) or len(procesados) == 0:
        errores.append("Campo 'procesados' debe ser una lista con al menos un elemento")
    else:
        for i, item in enumerate(procesados):
            archivo = item.get("archivo", "")
            hora = item.get("hora", "")
            if not PATRON_ARCHIVO.match(archivo):
                errores.append(f"procesados[{i}].archivo inválido: {archivo}")
            try:
                datetime.fromisoformat(hora)
            except Exception:
                errores.append(f"procesados[{i}].hora no es ISO 8601 válido: {hora}")

    # 7. cuentas: objeto con las 5 claves, enteros 0–100.000
    cuentas = salida.get("cuentas", {})
    claves_requeridas = ["carros", "motos", "autobuses", "personas", "infracciones"]
    for clave in claves_requeridas:
        if clave not in cuentas:
            errores.append(f"Falta clave 'cuentas.{clave}'")
        else:
            valor = cuentas[clave]
            if not isinstance(valor, int) or isinstance(valor, bool):
                errores.append(f"cuentas.{clave} debe ser entero (no bool)")
            elif valor < 0 or valor > 100000:
                errores.append(f"cuentas.{clave} debe estar entre 0 y 100.000 (valor: {valor})")

    if errores:
        print(f"\n[ERROR] Se encontraron {len(errores)} problema(s):")
        for err in errores:
            print(f"    - {err}")
        sys.exit(1)
    else:
        print(f"\n[OK] salida.json pasó todas las validaciones del esquema oficial.")
        print(f"    Reto: {salida['reto']}")
        print(f"    Cuentas: {salida['cuentas']}")


if __name__ == "__main__":
    # Import datetime aquí para no romper si se importa como módulo
    from datetime import datetime

    main()
