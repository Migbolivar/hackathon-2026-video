#!/usr/bin/env python3
"""
Re-renderiza el video anotado a partir de data/video.mp4 + salida.json.

No vuelve a ejecutar YOLO: reutiliza las detecciones ya guardadas en
salida.json y dibuja las cajas, etiquetas y el panel de conteos sobre cada
frame. La codificación se hace con ffmpeg/libx264 (H.264 + yuv420p +
faststart), que es el formato reproducible en Chrome, Edge, Firefox y Safari.

Uso:
    python src/render_annotated.py
    python src/render_annotated.py --max-frames 120 --output /tmp/test.mp4

Salida por defecto:
    frontend/video_anotado.mp4   (1280x720, H.264, ~300 s)
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
VIDEO_PATH = BASE_DIR / "data" / "video.mp4"
JSON_PATH = BASE_DIR / "salida.json"
DEFAULT_OUTPUT = BASE_DIR / "frontend" / "video_anotado.mp4"

# Colores BGR (OpenCV)
COLORS = {
    "carros": (0, 165, 255),       # naranja
    "motos": (255, 0, 255),        # magenta
    "autobuses": (0, 255, 255),    # amarillo
    "personas": (0, 255, 0),       # verde
    "bicicletas": (255, 255, 0),   # cyan
    "camiones": (160, 160, 160),   # gris claro
}
INFRACTION_COLOR = (0, 0, 255)     # rojo
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
PANEL_ALPHA = 0.55

# Etiquetas cortas para el panel superior
COUNT_LABELS = [
    ("carros", "carros"),
    ("motos", "motos"),
    ("autobuses", "buses"),
    ("personas", "personas"),
    ("infracciones", "infracciones"),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Re-renderiza el video anotado.")
    parser.add_argument("--video", type=Path, default=VIDEO_PATH, help="Video de entrada")
    parser.add_argument("--json", type=Path, default=JSON_PATH, help="salida.json con detecciones")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="MP4 de salida")
    parser.add_argument("--width", type=int, default=1280, help="Ancho de salida (default 1280)")
    parser.add_argument("--height", type=int, default=720, help="Alto de salida (default 720)")
    parser.add_argument("--crf", type=int, default=28, help="Calidad x264 (menor = mejor)")
    parser.add_argument("--preset", default="veryfast", help="Preset de x264")
    parser.add_argument("--max-frames", type=int, default=0, help="Limitar frames (pruebas)")
    return parser.parse_args()


def find_ffmpeg() -> str:
    """Busca ffmpeg en PATH o en la carpeta estática usada durante el hackathon."""
    found = shutil.which("ffmpeg")
    if found:
        return found
    candidate = Path("/tmp/ffmpeg-7.0.2-amd64-static/ffmpeg")
    if candidate.exists():
        return str(candidate)
    sys.exit("[ERROR] ffmpeg no encontrado. Instálalo o agrega la ruta estática.")


def load_detections(path: Path) -> tuple[dict[int, dict], dict]:
    """Devuelve {numero_de_frame: frame_data} y los metadatos del JSON."""
    with path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)

    frames = {int(item["frame"]): item for item in data.get("detecciones_por_frame", [])}
    meta = data.get("metadatos_procesamiento", {})
    return frames, meta


def draw_label(frame, text: str, x: int, y: int, color, scale: float = 0.5) -> None:
    """Dibuja una etiqueta con fondo de color y texto blanco."""
    import cv2

    (tw, th), baseline = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, scale, 1)
    top = max(0, y - th - baseline - 6)
    cv2.rectangle(frame, (x, top), (x + tw + 8, top + th + baseline + 6), color, -1)
    cv2.putText(
        frame,
        text,
        (x + 4, top + th + 2),
        cv2.FONT_HERSHEY_SIMPLEX,
        scale,
        WHITE,
        1,
        cv2.LINE_AA,
    )


def draw_hud(frame, frame_number: int, timestamp: float, counts: dict, width: int) -> None:
    """Panel superior semitransparente con frame, tiempo y conteos."""
    import cv2

    bar_height = 42
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (width, bar_height), BLACK, -1)
    cv2.addWeighted(overlay, PANEL_ALPHA, frame, 1 - PANEL_ALPHA, 0, frame)

    header = f"YOLOv8n  |  frame {frame_number}  |  t={timestamp:05.1f}s"
    cv2.putText(frame, header, (12, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.5, WHITE, 1, cv2.LINE_AA)

    x = 12
    y = 34
    for key, label in COUNT_LABELS:
        value = int(counts.get(key, 0))
        color = INFRACTION_COLOR if key == "infracciones" and value else COLORS.get(key, WHITE)
        cv2.circle(frame, (x + 4, y - 4), 4, color, -1)
        text = f"{label}: {value}"
        cv2.putText(frame, text, (x + 14, y), cv2.FONT_HERSHEY_SIMPLEX, 0.42, WHITE, 1, cv2.LINE_AA)
        (tw, _), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.42, 1)
        x += tw + 34


def render(args: argparse.Namespace) -> int:
    import cv2

    if not args.video.exists():
        sys.exit(f"[ERROR] No existe el video: {args.video}")
    if not args.json.exists():
        sys.exit(f"[ERROR] No existe el JSON: {args.json}")

    detections, meta = load_detections(args.json)
    fps = float(meta.get("fps_video") or 29.97)
    if fps <= 0:
        fps = 29.97

    cap = cv2.VideoCapture(str(args.video))
    if not cap.isOpened():
        sys.exit(f"[ERROR] OpenCV no pudo abrir: {args.video}")

    src_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    src_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if args.max_frames:
        total = min(total, args.max_frames)

    scale_x = args.width / src_w
    scale_y = args.height / src_h

    args.output.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = find_ffmpeg()

    cmd = [
        ffmpeg,
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgr24",
        "-s",
        f"{args.width}x{args.height}",
        "-r",
        f"{fps:.6f}",
        "-i",
        "-",
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        args.preset,
        "-crf",
        str(args.crf),
        "-pix_fmt",
        "yuv420p",
        "-profile:v",
        "high",
        "-level",
        "4.0",
        "-g",
        "60",
        "-movflags",
        "+faststart",
        str(args.output),
    ]

    print("=" * 72)
    print("RE-RENDER DE VIDEO ANOTADO (sin re-ejecutar YOLO)")
    print("=" * 72)
    print(f"[+] Entrada : {args.video} ({src_w}x{src_h}, {fps:.2f} FPS, {total} frames)")
    print(f"[+] Salida  : {args.output} ({args.width}x{args.height}, H.264 CRF {args.crf})")
    print(f"[+] ffmpeg  : {ffmpeg}")
    print("[+] Codificando... (puede tardar varios minutos)")

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    started = time.time()
    written = 0
    try:
        for index in range(total):
            ok, frame = cap.read()
            if not ok:
                break

            frame_number = index + 1  # salida.json numera desde 1
            frame = cv2.resize(frame, (args.width, args.height), interpolation=cv2.INTER_AREA)

            data = detections.get(frame_number)
            if data:
                counts = data.get("conteos", {})
                # El HUD va primero para que las etiquetas de las cajas queden encima.
                draw_hud(frame, frame_number, frame_number / fps, counts, args.width)
                for det in data.get("detecciones", []):
                    x1, y1, x2, y2 = det.get("bbox", [0, 0, 0, 0])
                    x1 = max(0, min(args.width - 1, int(round(x1 * scale_x))))
                    y1 = max(0, min(args.height - 1, int(round(y1 * scale_y))))
                    x2 = max(0, min(args.width - 1, int(round(x2 * scale_x))))
                    y2 = max(0, min(args.height - 1, int(round(y2 * scale_y))))
                    if x2 <= x1 or y2 <= y1:
                        continue

                    is_infraction = bool(det.get("infraccion"))
                    color = INFRACTION_COLOR if is_infraction else COLORS.get(det.get("clase"), WHITE)
                    thickness = 3 if is_infraction else 2
                    cv2.rectangle(frame, (x1, y1), (x2, y2), color, thickness)

                    label = f"{det.get('clase', '?')} {float(det.get('confianza', 0)):.2f}"
                    if is_infraction:
                        label = "INFRACCION " + label
                    draw_label(frame, label, x1, y1, color)
            else:
                draw_hud(frame, frame_number, frame_number / fps, {}, args.width)

            try:
                proc.stdin.write(frame.tobytes())
            except BrokenPipeError:
                print("\n[ERROR] ffmpeg cerró el pipe antes de terminar.")
                break

            written += 1
            if written % 300 == 0 or written == total:
                elapsed = time.time() - started
                rate = written / elapsed if elapsed else 0
                eta = (total - written) / rate if rate else 0
                pct = written / total * 100 if total else 100
                print(
                    f"    {written:5d}/{total} frames ({pct:5.1f}%)  "
                    f"{rate:6.1f} fps  ETA {eta:5.1f}s",
                    flush=True,
                )
    finally:
        cap.release()
        try:
            proc.stdin.close()
        except Exception:
            pass
        returncode = proc.wait()

    if returncode != 0:
        sys.exit(f"[ERROR] ffmpeg terminó con código {returncode}")

    elapsed = time.time() - started
    size_mb = args.output.stat().st_size / (1024 * 1024)
    print(f"[OK] {written} frames en {elapsed:.1f}s -> {args.output} ({size_mb:.1f} MB)")
    return 0


def main() -> int:
    return render(parse_args())


if __name__ == "__main__":
    raise SystemExit(main())
