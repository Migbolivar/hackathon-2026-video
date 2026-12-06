#!/usr/bin/env python3
"""
Parte 1 — Ingesta y análisis de video (OpenCV puro).

Lee video.mp4 frame a frame, detecta objetos en movimiento con
background subtraction, los clasifica por tamaño/aspect ratio en:
carros, motos, autobuses, personas, e infracciones (vehículos en rojo
detectados por color HSV).

Calcula el máximo simultáneo por categoría y guarda
resultados en resultados_video.json.

Uso:
    python src/ingest_video.py
"""

import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
VIDEO_PATH = DATA_DIR / "video.mp4"
OUTPUT_PATH = BASE_DIR / "resultados_video.json"

# Procesar cada N frames para acelerar (video tiene ~9000 frames)
FRAME_SKIP = 5

# Áreas mínimas para clasificar objetos (en pixeles)
AREA_MIN_CARRO = 2500
AREA_MIN_AUTOBUS = 6000
AREA_MIN_MOTO = 800
AREA_MIN_PERSONA = 1500

# Umbral de píxeles rojos para infracción
UMBRAL_ROJO = 400


def detectar_color_rojo(frame) -> bool:
    """Detecta si hay suficiente área roja en el frame (vehículo en rojo)."""
    import cv2
    import numpy as np

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # Rojo tiene dos rangos en HSV
    mascara1 = cv2.inRange(hsv, (0, 100, 100), (10, 255, 255))
    mascara2 = cv2.inRange(hsv, (160, 100, 100), (180, 255, 255))
    mascara = cv2.bitwise_or(mascara1, mascara2)

    pixeles_rojos = cv2.countNonZero(mascara)
    return pixeles_rojos > UMBRAL_ROJO


def clasificar_objeto(ancho: int, alto: int, area: int) -> str:
    """
    Clasifica un objeto detectado por sus dimensiones y área.
    Retorna: 'carros', 'autobuses', 'motos', 'personas' o ''
    """
    ratio = ancho / alto if alto > 0 else 0

    # Autobús: muy grande y ancho
    if area >= AREA_MIN_AUTOBUS and ancho > 120:
        return "autobuses"

    # Carro: mediano-grande
    if area >= AREA_MIN_CARRO and 40 <= ancho <= 200 and 30 <= alto <= 150:
        return "carros"

    # Persona: alto y estrecho
    if AREA_MIN_PERSONA <= area < AREA_MIN_CARRO and alto > ancho and 20 <= ancho <= 80:
        return "personas"

    # Moto: pequeño y ancho
    if AREA_MIN_MOTO <= area < AREA_MIN_CARRO and ancho > 40 and 30 <= alto <= 100:
        return "motos"

    return ""


def main() -> None:
    print("=" * 60)
    print("PARTE 1 — Ingesta y análisis de video (OpenCV)")
    print("=" * 60)

    import cv2
    import numpy as np

    if not VIDEO_PATH.exists():
        print(f"[ERROR] No se encontró el video en: {VIDEO_PATH}")
        print("        Asegúrate de haber copiado video.mp4 a data/")
        sys.exit(1)

    print(f"[+] Abriendo video: {VIDEO_PATH}")
    cap = cv2.VideoCapture(str(VIDEO_PATH))

    if not cap.isOpened():
        print(f"[ERROR] No se pudo abrir el video: {VIDEO_PATH}")
        sys.exit(1)

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    print(f"[+] Video: {total_frames} frames a {fps:.2f} FPS")
    print(f"[+] Procesando cada {FRAME_SKIP} frames para acelerar")

    # Background subtractor para detectar objetos en movimiento
    back_sub = cv2.createBackgroundSubtractorMOG2(
        history=500, varThreshold=50, detectShadows=True
    )

    # Contadores de máximo simultáneo por categoría
    maximos = {
        "carros": 0,
        "motos": 0,
        "autobuses": 0,
        "personas": 0,
        "infracciones": 0,
    }

    frame_idx = 0
    frames_procesados = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_idx += 1

        # Saltar frames para acelerar
        if frame_idx % FRAME_SKIP != 0:
            continue

        frames_procesados += 1

        # Redimensionar para procesamiento más rápido
        frame_pequeno = cv2.resize(frame, (640, 360))

        # Detección de objetos en movimiento
        mascara = back_sub.apply(frame_pequeno)

        # Limpiar máscara: eliminar sombras y ruido
        _, mascara = cv2.threshold(mascara, 200, 255, cv2.THRESH_BINARY)
        mascara = cv2.morphologyEx(mascara, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        mascara = cv2.morphologyEx(mascara, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))

        # Encontrar contornos
        contornos, _ = cv2.findContours(
            mascara, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        conteo_frame = {
            "carros": 0,
            "motos": 0,
            "autobuses": 0,
            "personas": 0,
        }

        for conturo in contornos:
            area = cv2.contourArea(conturo)
            if area < AREA_MIN_MOTO:
                continue

            x, y, w, h = cv2.boundingRect(conturo)
            categoria = clasificar_objeto(w, h, area)

            if categoria in conteo_frame:
                conteo_frame[categoria] += 1

        # Infracciones: vehículos en rojo (detectar en frame completo reducido)
        es_rojo = detectar_color_rojo(frame_pequeno)
        conteo_frame["infracciones"] = 1 if es_rojo else 0

        # Actualizar máximos simultáneos
        for categoria in maximos:
            if conteo_frame[categoria] > maximos[categoria]:
                maximos[categoria] = conteo_frame[categoria]

        if frames_procesados % 20 == 0:
            print(
                f"    Procesado frame {frame_idx}/{total_frames} "
                f"({frames_procesados} analizados)..."
            )

    cap.release()

    print(f"\n[+] Análisis completado. Frames analizados: {frames_procesados}/{total_frames}")
    print(f"[+] Máximos simultáneos:")
    for categoria, valor in maximos.items():
        print(f"    {categoria}: {valor}")

    resultados_finales = {
        "video": VIDEO_PATH.name,
        "total_frames": total_frames,
        "fps": fps,
        "frames_analizados": frames_procesados,
        "cuentas": maximos,
    }

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(resultados_finales, f, ensure_ascii=False, indent=2)

    print(f"[+] Resultados guardados en: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
