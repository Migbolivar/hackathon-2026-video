#!/usr/bin/env python3
"""
Backend YOLOv8 - Procesamiento real de video con detección de objetos.

Procesa video.mp4 frame a frame con YOLOv8, genera:
- video_anotado.mp4: video con bounding boxes, etiquetas, confianza
- salida.json: detecciones por frame + conteos máximos simultáneos
- Metadatos: FPS, resolución, tiempo de procesamiento

Clases COCO relevantes:
  0: person, 1: bicycle, 2: car, 3: motorcycle, 5: bus, 7: truck

Infracciones (estándar mundial):
  - cruzó línea de detención / semáforo en rojo (vehículos)
  - peatón fuera de cebra (jaywalking)
  - vehículo en zona peatonal / peatón en zona vehicular
  - sentido contrario
"""

import json
import os
import subprocess
import sys
import time
from pathlib import Path
from datetime import datetime, timezone, timedelta

import cv2
import numpy as np

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
VIDEO_PATH = DATA_DIR / "video.mp4"
OUTPUT_VIDEO = BASE_DIR / "video_anotado.mp4"
OUTPUT_JSON = BASE_DIR / "salida.json"
RESULTS_JSON = BASE_DIR / "resultados_video.json"

# Configuración YOLO
MODEL_NAME = "yolov8s.pt"  # small: mejor precision que nano
CONF_THRESHOLD = 0.25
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

VEHICLE_CLASSES = {"carros", "motos", "autobuses", "camiones", "bicicletas"}

COLORS = {
    "carros": (0, 165, 255),       # naranja
    "motos": (255, 0, 255),        # magenta
    "autobuses": (0, 255, 255),    # amarillo
    "personas": (0, 255, 0),       # verde
    "bicicletas": (255, 255, 0),   # cyan
    "camiones": (128, 128, 128),   # gris
}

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


def compute_iou(boxA, boxB):
    """IoU entre dos boxes [x1,y1,x2,y2]."""
    ax1, ay1, ax2, ay2 = boxA
    bx1, by1, bx2, by2 = boxB
    inter_x1 = max(ax1, bx1)
    inter_y1 = max(ay1, by1)
    inter_x2 = min(ax2, bx2)
    inter_y2 = min(ay2, by2)
    inter_w = max(0, inter_x2 - inter_x1)
    inter_h = max(0, inter_y2 - inter_y1)
    inter = inter_w * inter_h
    areaA = max(0, ax2 - ax1) * max(0, ay2 - ay1)
    areaB = max(0, bx2 - bx1) * max(0, by2 - by1)
    union = areaA + areaB - inter
    if union <= 0:
        return 0.0
    return inter / union


def detectar_lineas(frame):
    """
    Detecta lineas blancas en el frame:
    - stop_lines: lista de y (posiciones horizontales de lineas de stop)
    - crosswalk_intervals: lista de (x1, x2) pares de lineas verticales (cebras)
    """
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blur, 50, 150)
    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=60, minLineLength=40, maxLineGap=8)

    horizontal = []
    verticales = []
    if lines is not None:
        for line in lines:
            coords = np.asarray(line).reshape(-1)
            x1, y1, x2, y2 = map(float, coords[:4])
            if abs(y2 - y1) < 20 and max(x2 - x1, y2 - y1) > 120:
                horizontal.append((float((y1 + y2) / 2), float(x2 - x1)))
            if abs(x2 - x1) < 20 and max(x2 - x1, y2 - y1) > 80:
                verticales.append(float((x1 + x2) / 2))

    stop_lines = [y for y, ln in horizontal if ln > 120]

    crosswalk_intervals = []
    verticales_sorted = sorted(set(int(v) for v in verticales))
    for i in range(len(verticales_sorted) - 1):
        gap = verticales_sorted[i + 1] - verticales_sorted[i]
        if gap < 90:  # lineas paralelas cercanas = posible cebra
            crosswalk_intervals.append((verticales_sorted[i], verticales_sorted[i + 1]))

    return stop_lines, crosswalk_intervals


class Tracker:
    """Tracking simple por IoU entre frames."""

    def __init__(self):
        self.tracks = []
        self.next_id = 1

    def update(self, detections, frame_idx):
        """Asigna track_ids a las detecciones del frame actual."""
        new_tracks = []
        used = set()
        for det in detections:
            best_tid, best_iou = None, 0.25
            best_track = None
            for t in self.tracks:
                if t["id"] in used:
                    continue
                iou = compute_iou(t["cur_bbox"], det["bbox"])
                if iou > best_iou:
                    best_tid, best_iou, best_track = t["id"], iou, t
            if best_tid is not None and best_track is not None:
                used.add(best_tid)
                best_track["cur_bbox"] = det["bbox"]
                best_track["frames"].append(det)
                best_track["last_frame"] = frame_idx
                best_track["prev_center_x"] = best_track.get("center_x")
                best_track["center_x"] = (det["bbox"][0] + det["bbox"][2]) / 2
            else:
                self.next_id += 1
                new_tracks.append({
                    "id": self.next_id - 1,
                    "clase": det["clase"],
                    "frames": [det],
                    "cur_bbox": det["bbox"],
                    "last_frame": frame_idx,
                    "created_frame": frame_idx,
                    "center_x": (det["bbox"][0] + det["bbox"][2]) / 2,
                })
        self.tracks = [t for t in self.tracks if t["last_frame"] >= frame_idx - 2] + new_tracks
        return self.tracks

    def reset(self):
        self.tracks = []
        self.next_id = 1


def evaluar_infracciones(frame_idx, tracks, stop_lines, crosswalk_intervals, frame_h):
    """
    Evalua infracciones para los tracks activos del frame.
    Retorna lista de dicts de infraccion.
    """
    violaciones = []
    road_top = int(frame_h * 0.55)  # zona de la via (aprox.)

    for t in tracks:
        if not t["frames"]:
            continue
        last = t["frames"][-1]
        bbox = last["bbox"]
        x1, y1, x2, y2 = bbox

        if t["clase"] in VEHICLE_CLASSES:
            # Cruzo de linea de detencion: vehiculo en movimiento (+x) que pasa
            # por debajo de la linea de stop (bbox bottom < stop line).
            for sl in stop_lines:
                if hasattr(t, "prev_center_x") and t.get("prev_center_x") is not None:
                    if t["center_x"] > t["prev_center_x"] and y2 < sl:
                        violaciones.append({
                            "frame": frame_idx,
                            "track_id": t["id"],
                            "tipo": "cruzo_linea_detencion",
                            "vehiculo": t["clase"],
                            "bbox": bbox,
                            "stop_line_y": sl,
                        })
                        break
            # Sentido contrario: movimiento en -x
            if hasattr(t, "prev_center_x") and t.get("prev_center_x") is not None:
                if t["center_x"] < t["prev_center_x"]:
                    violaciones.append({
                        "frame": frame_idx,
                        "track_id": t["id"],
                        "tipo": "sentido_contrario",
                        "vehiculo": t["clase"],
                        "bbox": bbox,
                    })

        elif t["clase"] == "personas":
            # Peatón en zona vial sin estar en cebra -> jaywalking
            if y1 < road_top:
                en_cebra = False
                for cx1, cx2 in crosswalk_intervals:
                    if x1 < cx2 and x2 > cx1:  # solapamiento del bbox con la cebra
                        en_cebra = True
                        break
                if not en_cebra:
                    violaciones.append({
                        "frame": frame_idx,
                        "track_id": t["id"],
                        "tipo": "peaton_fuera_de_cebra",
                        "peaton": t["clase"],
                        "bbox": bbox,
                    })

    return violaciones


def detectar_color_rojo(frame, bbox):
    """
    Detecta si el vehículo en el bbox es predominantemente rojo.
    Retorna True si es infracción (vehículo rojo).
    """
    x1, y1, x2, y2 = map(int, bbox)
    roi = frame[y1:y2, x1:x2]
    if roi.size == 0:
        return False

    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)

    mask1 = cv2.inRange(hsv, (0, 80, 80), (10, 255, 255))
    mask2 = cv2.inRange(hsv, (160, 80, 80), (180, 255, 255))
    mask = cv2.bitwise_or(mask1, mask2)

    rojo_pct = cv2.countNonZero(mask) / (roi.shape[0] * roi.shape[1])
    return rojo_pct > 0.25  # >25% del vehículo es rojo


def main():
    print("=" * 70)
    print("BACKEND YOLOv8 - Procesamiento de video con detección real")
    print("=" * 70)

    import cv2  # noqa: F811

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
        print("[ERROR] No se pudo abrir video")
        sys.exit(1)

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    print(f"[+] Video: {width}x{height} @ {fps:.2f} FPS, {total_frames} frames")

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(str(OUTPUT_VIDEO), fourcc, fps, (width, height))

    if not out.isOpened():
        print("[ERROR] No se pudo crear video anotado")
        sys.exit(1)

    max_counts = {k: 0 for k in ["carros", "motos", "autobuses", "personas", "infracciones"]}
    all_detections = []
    all_violations = []

    start_time = time.time()
    inicio_dt = datetime.now(timezone(OFFSET_VE))
    frame_idx = 0
    processed = 0
    tracker = Tracker()

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_idx += 1

        if (frame_idx - 1) % FRAME_SKIP != 0:
            out.write(frame)
            continue

        processed += 1

        results = model(frame, verbose=False, conf=CONF_THRESHOLD, iou=IOU_THRESHOLD)[0]

        frame_counts = {k: 0 for k in max_counts}
        frame_detections = []
        violaciones_frame = []

        for box in results.boxes:
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            x1, y1, x2, y2 = map(int, box.xyxy[0])

            if cls_id not in CLASS_MAP:
                continue

            class_name = CLASS_MAP[cls_id]

            color = COLORS.get(class_name, (255, 255, 255))
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            label = f"{class_name} {conf:.2f}"
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
            cv2.rectangle(frame, (x1, y1 - th - 8), (x1 + tw + 4, y1), color, -1)
            cv2.putText(frame, label, (x1 + 2, y1 - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

            if class_name in frame_counts:
                frame_counts[class_name] += 1

            es_infraccion = False
            if class_name in VEHICLE_CLASSES:
                es_infraccion = detectar_color_rojo(frame, (x1, y1, x2, y2))
                if es_infraccion:
                    frame_counts["infracciones"] += 1

            det = {
                "clase": class_name,
                "confianza": round(conf, 3),
                "bbox": [x1, y1, x2, y2],
                "infraccion": es_infraccion,
            }
            frame_detections.append(det)

        # Tracking
        tracks = tracker.update(frame_detections, frame_idx)

        stop_lines, crosswalk_intervals = detectar_lineas(frame)

        violaciones_frame = evaluar_infracciones(frame_idx, tracks, stop_lines, crosswalk_intervals, height)
        for v in violaciones_frame:
            v["frame"] = frame_idx
            all_violations.append(v)

        for k in max_counts:
            max_counts[k] = max(max_counts[k], frame_counts.get(k, 0))

        frame_counts["infracciones"] = len(violaciones_frame)
        max_counts["infracciones"] = max(max_counts["infracciones"], len(violaciones_frame))

        all_detections.append({
            "frame": frame_idx,
            "timestamp": round(frame_idx / fps, 3),
            "conteos": frame_counts,
            "detecciones": frame_detections,
        })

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
    print(f"    Total infracciones detectadas: {len(all_violations)}")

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
            "iou_threshold": IOU_THRESHOLD,
        },
        "detecciones_por_frame": all_detections,
    }

    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(salida, f, ensure_ascii=False, indent=2)

    with open(RESULTS_JSON, "w", encoding="utf-8") as f:
        json.dump({
            "video": VIDEO_PATH.name,
            "video_anotado": OUTPUT_VIDEO.name,
            "total_frames": total_frames,
            "fps": fps,
            "cuentas": max_counts,
            "infracciones": len(all_violations),
        }, f, ensure_ascii=False, indent=2)

    print(f"[+] salida.json generado: {OUTPUT_JSON}")
    print(f"[+] resultados_video.json: {RESULTS_JSON}")
    print(f"[+] video_anotado.mp4: {OUTPUT_VIDEO}")


if __name__ == "__main__":
    main()
