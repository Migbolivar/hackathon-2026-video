#!/usr/bin/env python3
"""
Backend YOLOv8 - Procesamiento real de video con detección de objetos.

Procesa video.mp4 frame a frame con YOLOv8, genera:
- video_anotado.mp4: video con bounding boxes, etiquetas, confianza
- salida.json: detecciones por frame + conteos máximos simultáneos
- Metadatos: FPS, resolución, tiempo de procesamiento

Clases COCO relevantes:
  0: person, 1: bicycle, 2: car, 3: motorcycle, 5: bus, 7: truck
"""

import json
import os
import subprocess
import sys
import time
from pathlib import Path
from datetime import datetime, timezone, timedelta

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
VIDEO_PATH = DATA_DIR / "video.mp4"
OUTPUT_VIDEO = BASE_DIR / "video_anotado.mp4"
OUTPUT_JSON = BASE_DIR / "salida.json"
RESULTS_JSON = BASE_DIR / "resultados_video.json"

# Configuración YOLO
MODEL_NAME = "yolov8n.pt"  # nano: rápido, ligero
CONF_THRESHOLD = 0.35
IOU_THRESHOLD = 0.45
FRAME_SKIP = 1  # procesar cada N frames (1 = todos)

# Clases COCO que nos interesan (mapeo a nuestros nombres)
CLASS_MAP = {
    0: "personas",      # person
    1: "bicicletas",    # bicycle (no requerida pero detectada)
    2: "carros",        # car
    3: "motos",         # motorcycle
    5: "autobuses",     # bus
    7: "camiones",      # truck (detectado pero no en reporte)
}

# Colores para bounding boxes (BGR)
COLORS = {
    "carros": (0, 165, 255),       # naranja
    "motos": (255, 0, 255),        # magenta
    "autobuses": (0, 255, 255),    # amarillo
    "personas": (0, 255, 0),       # verde
    "bicicletas": (255, 255, 0),   # cyan
    "camiones": (128, 128, 128),   # gris
}

# Offset Venezuela
OFFSET_VE = timedelta(hours=-4)


def git_value(*args: str) -> str:
    """Devuelve la salida de git o cadena vacía si no hay repositorio."""
    try:
        return subprocess.check_output(
            ["git", *args], cwd=BASE_DIR, text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def repo_slug() -> str:
    """Obtiene owner/repo desde GITHUB_REPOSITORY o desde el remote origin."""
    env_repo = os.environ.get("GITHUB_REPOSITORY", "").strip()
    if env_repo:
        return env_repo

    remote = git_value("config", "--get", "remote.origin.url")
    if remote:
        slug = remote.removesuffix(".git")
        if "github.com/" in slug:
            slug = slug.split("github.com/", 1)[1]
        elif "github.com:" in slug:
            slug = slug.split("github.com:", 1)[1]
        return slug

    return "Migbolivar/hackathon-2026-video"


def detectar_color_rojo(frame, bbox):
    """
    Detecta si el vehículo en el bbox es predominantemente rojo.
    Retorna True si es infracción (vehículo rojo).
    """
    import cv2
    import numpy as np
    
    x1, y1, x2, y2 = map(int, bbox)
    roi = frame[y1:y2, x1:x2]
    if roi.size == 0:
        return False
    
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    
    # Rojo en HSV: dos rangos
    mask1 = cv2.inRange(hsv, (0, 80, 80), (10, 255, 255))
    mask2 = cv2.inRange(hsv, (160, 80, 80), (180, 255, 255))
    mask = cv2.bitwise_or(mask1, mask2)
    
    # Porcentaje de píxeles rojos en el ROI
    rojo_pct = cv2.countNonZero(mask) / (roi.shape[0] * roi.shape[1])
    return rojo_pct > 0.25  # >25% del vehículo es rojo


def main():
    print("=" * 70)
    print("BACKEND YOLOv8 - Procesamiento de video con detección real")
    print("=" * 70)
    
    import cv2
    
    if not VIDEO_PATH.exists():
        print(f"[ERROR] No se encontró: {VIDEO_PATH}")
        sys.exit(1)
    
    print(f"[+] Cargando modelo YOLOv8 ({MODEL_NAME})...")
    try:
        from ultralytics import YOLO
    except ImportError:
        print("[ERROR] ultralytics no instalado: pip install ultralytics")
        sys.exit(1)
    
    model = YOLO(MODEL_NAME)
    
    print(f"[+] Abriendo video: {VIDEO_PATH}")
    cap = cv2.VideoCapture(str(VIDEO_PATH))
    
    if not cap.isOpened():
        print(f"[ERROR] No se pudo abrir video")
        sys.exit(1)
    
    # Propiedades del video
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    print(f"[+] Video: {width}x{height} @ {fps:.2f} FPS, {total_frames} frames")
    
    # Video writer para video anotado
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(str(OUTPUT_VIDEO), fourcc, fps, (width, height))
    
    if not out.isOpened():
        print("[ERROR] No se pudo crear video anotado")
        sys.exit(1)
    
    # Contadores máximos simultáneos
    max_counts = {k: 0 for k in ["carros", "motos", "autobuses", "personas", "infracciones"]}
    
    # Detecciones por frame (para JSON detallado)
    all_detections = []
    
    start_time = time.time()
    inicio_dt = datetime.now(timezone(OFFSET_VE))
    frame_idx = 0
    processed = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_idx += 1
        
        # Saltar frames si FRAME_SKIP > 1
        if (frame_idx - 1) % FRAME_SKIP != 0:
            out.write(frame)  # escribir frame original sin anotar
            continue
        
        processed += 1
        
        # Inferencia YOLO
        results = model(frame, verbose=False, conf=CONF_THRESHOLD, iou=IOU_THRESHOLD)[0]
        
        # Contadores de este frame
        frame_counts = {k: 0 for k in max_counts}
        frame_detections = []
        
        for box in results.boxes:
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            
            if cls_id not in CLASS_MAP:
                continue
            
            class_name = CLASS_MAP[cls_id]
            
            # Dibujar bounding box
            color = COLORS.get(class_name, (255, 255, 255))
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            
            # Etiqueta
            label = f"{class_name} {conf:.2f}"
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
            cv2.rectangle(frame, (x1, y1 - th - 8), (x1 + tw + 4, y1), color, -1)
            cv2.putText(frame, label, (x1 + 2, y1 - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            # Contar
            if class_name in frame_counts:
                frame_counts[class_name] += 1
            
            # Detectar infracción (rojo) para vehículos
            es_infraccion = False
            if class_name in ["carros", "motos", "autobuses", "camiones", "bicicletas"]:
                es_infraccion = detectar_color_rojo(frame, (x1, y1, x2, y2))
                if es_infraccion:
                    frame_counts["infracciones"] += 1
                    # Marcar visualmente como infracción
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 4)
                    cv2.putText(frame, "INFRACCION: VEHICULO ROJO", (x1, y2 + 20),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            
            frame_detections.append({
                "clase": class_name,
                "confianza": round(conf, 3),
                "bbox": [x1, y1, x2, y2],
                "infraccion": es_infraccion
            })
        
        # Actualizar máximos
        for k in max_counts:
            max_counts[k] = max(max_counts[k], frame_counts.get(k, 0))
        
        # Guardar detecciones del frame
        all_detections.append({
            "frame": frame_idx,
            "timestamp": round(frame_idx / fps, 3),
            "conteos": frame_counts,
            "detecciones": frame_detections
        })
        
        # Escribir frame anotado
        out.write(frame)
        
        if processed % 50 == 0:
            elapsed = time.time() - start_time
            print(f"    Frame {frame_idx}/{total_frames} ({processed} procesados) - {elapsed:.1f}s")
    
    cap.release()
    out.release()
    elapsed_total = time.time() - start_time
    
    print(f"\n[+] Procesamiento completado:")
    print(f"    Frames procesados: {processed}/{total_frames}")
    print(f"    Tiempo total: {elapsed_total:.1f}s ({processed/elapsed_total:.1f} FPS)")
    print(f"    Video anotado: {OUTPUT_VIDEO}")
    print(f"    Máximos simultáneos: {max_counts}")
    
    # Generar salida.json con esquema oficial
    fin_dt = datetime.now(timezone(OFFSET_VE))
    
    salida = {
        "reto": "video",
        "repositorio": repo_slug(),
        "commit": git_value("rev-parse", "HEAD") or "0" * 40,
        "inicio": inicio_dt.isoformat(),
        "fin": fin_dt.isoformat(),
        "procesados": [{
            "archivo": "video.mp4",
            "hora": inicio_dt.isoformat()
        }],
        "cuentas": max_counts,
        "metadatos_procesamiento": {
            "modelo": MODEL_NAME,
            "frames_totales": total_frames,
            "frames_procesados": processed,
            "fps_video": round(fps, 2),
            "resolucion": f"{width}x{height}",
            "tiempo_procesamiento_segundos": round(elapsed_total, 2),
            "fps_procesamiento": round(processed / elapsed_total, 2),
            "confianza_minima": CONF_THRESHOLD,
            "iou_threshold": IOU_THRESHOLD
        },
        "detecciones_por_frame": all_detections
    }
    
    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(salida, f, ensure_ascii=False, indent=2)
    
    # Resultados intermedios
    with open(RESULTS_JSON, "w", encoding="utf-8") as f:
        json.dump({
            "video": VIDEO_PATH.name,
            "video_anotado": OUTPUT_VIDEO.name,
            "total_frames": total_frames,
            "fps": fps,
            "cuentas": max_counts
        }, f, ensure_ascii=False, indent=2)
    
    print(f"[+] salida.json generado: {OUTPUT_JSON}")
    print(f"[+] resultados_video.json: {RESULTS_JSON}")
    print(f"[+] video_anotado.mp4: {OUTPUT_VIDEO}")


if __name__ == "__main__":
    main()