#!/usr/bin/env python3
"""
Parte 1 — Ingesta y análisis de video.

Lee video.mp4 frame a frame, detecta objetos con YOLOv8n y vehículos en rojo
con OpenCV (HSV). Calcula el máximo simultáneo por categoría y guarda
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

# Clases de COCO que nos interesan (índices de YOLOv8)
COCO_CLASS_MAP = {
    2: "carros",      # car
    3: "autobuses",   # bus
    5: "autobuses",   # bus (algunas variantes)
    7: "camiones",    # truck (no se pide pero está disponible)
    # Nota: YOLOv8 usa índices estándar de COCO:
    # 2 = car, 3 = motorcycle, 5 = bus, 7 = truck
}
# Ajuste correcto para YOLOv8 COCO:
YOLO_CLASS_IDS = {
    2: "carros",      # car
    3: "motos",       # motorcycle
    5: "autobuses",   # bus
}

# Umbral de confianza para detecciones
CONF_THRESHOLD = 0.4


def detectar_color_rojo(frame) -> bool:
    """
    Detecta si hay un vehículo predominantemente rojo en el frame.
    Retorna True si se detecta suficiente área roja.
    """
    import cv2
    import numpy as np

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # Rojo tiene dos rangos en HSV (cerca de 0 y cerca de 180)
    mascara1 = cv2.inRange(hsv, (0, 100, 100), (10, 255, 255))
    mascara2 = cv2.inRange(hsv, (160, 100, 100), (180, 255, 255))
    mascara = cv2.bitwise_or(mascara1, mascara2)

    # Umbral: al menos 500 pixeles rojos significativos
    pixeles_rojos = cv2.countNonZero(mascara)
    return pixeles_rojos > 500


def main() -> None:
    print("=" * 60)
    print("PARTE 1 — Ingesta y análisis de video")
    print("=" * 60)

    import cv2

    if not VIDEO_PATH.exists():
        print(f"[ERROR] No se encontró el video en: {VIDEO_PATH}")
        print("        Asegúrate de haber copiado video.mp4 a data/")
        sys.exit(1)

    print(f"[+] Cargando modelo YOLOv8n...")
    try:
        from ultralytics import YOLO
    except ImportError:
        print("[ERROR] ultralytics no instalado: pip install -r requirements.txt")
        sys.exit(1)

    modelo = YOLO("yolov8n.pt")  # Descarga automática si no existe localmente

    print(f"[+] Abriendo video: {VIDEO_PATH}")
    cap = cv2.VideoCapture(str(VIDEO_PATH))

    if not cap.isOpened():
        print(f"[ERROR] No se pudo abrir el video: {VIDEO_PATH}")
        sys.exit(1)

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    print(f"[+] Video: {total_frames} frames a {fps:.2f} FPS")

    # Contadores de máximo simultáneo por categoría
    maximos = {
        "carros": 0,
        "motos": 0,
        "autobuses": 0,
        "personas": 0,
        "infracciones": 0,
    }

    frame_idx = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_idx += 1

        # Detección de objetos con YOLOv8n
        resultados = modelo(frame, verbose=False)[0]

        conteo_frame = {
            "carros": 0,
            "motos": 0,
            "autobuses": 0,
            "personas": 0,
        }

        for caja in resultados.boxes:
            clase_id = int(caja.cls[0])
            confianza = float(caja.conf[0])

            if confianza < CONF_THRESHOLD:
                continue

            if clase_id in YOLO_CLASS_IDS:
                categoria = YOLO_CLASS_IDS[clase_id]
                conteo_frame[categoria] += 1

        # Personas (clase 0 en COCO = person)
        for caja in resultados.boxes:
            clase_id = int(caja.cls[0])
            confianza = float(caja.conf[0])
            if clase_id == 0 and confianza >= CONF_THRESHOLD:
                conteo_frame["personas"] += 1

        # Infracciones: vehículos en rojo
        es_rojo = detectar_color_rojo(frame)
        conteo_frame["infracciones"] = 1 if es_rojo else 0

        # Actualizar máximos simultáneos
        for categoria in maximos:
            if conteo_frame[categoria] > maximos[categoria]:
                maximos[categoria] = conteo_frame[categoria]

        if frame_idx % 30 == 0:
            print(f"    Procesado frame {frame_idx}/{total_frames}...")

    cap.release()

    print(f"\n[+] Análisis completado. Máximos simultáneos:")
    for categoria, valor in maximos.items():
        print(f"    {categoria}: {valor}")

    resultados_finales = {
        "video": VIDEO_PATH.name,
        "total_frames": total_frames,
        "fps": fps,
        "cuentas": maximos,
    }

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(resultados_finales, f, ensure_ascii=False, indent=2)

    print(f"[+] Resultados guardados en: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
