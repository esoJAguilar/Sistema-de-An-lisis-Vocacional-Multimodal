import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2
from ultralytics import YOLO
from pysentimiento import create_analyzer
import config
from ui.estilos import COLORES_YOLO, SENTIMIENTO_BGR

# ── YOLO ───────────────────────────────────────────────────────────────────────
model      = YOLO(config.MODEL_PATH)
class_names = model.names
print("Clases:", class_names)

# ── Sentimiento ────────────────────────────────────────────────────────────────
print("Cargando modelo de sentimiento...")
analyzer = create_analyzer(task="sentiment", lang="es")
print("¡Modelo de sentimiento listo!")

TRADUCCION = {
    "POS": ("Positiva", SENTIMIENTO_BGR["POS"]),
    "NEG": ("Negativa", SENTIMIENTO_BGR["NEG"]),
    "NEU": ("Neutral",  SENTIMIENTO_BGR["NEU"]),
}

def analizar_frase(frase: str) -> dict:
    resultado   = analyzer.predict(frase)
    sent        = resultado.output
    confianza   = resultado.probas[sent]
    etiqueta, color = TRADUCCION[sent]
    return {"sentimiento": sent, "etiqueta": etiqueta,
            "confianza": confianza, "color": color}

def get_color(clase_nombre: str) -> tuple:
    lower = clase_nombre.lower()
    for emocion, color in COLORES_YOLO.items():
        if emocion in lower:
            return color
    return (255, 255, 255)

def procesar_frame(frame, overlay: dict | None = None):
    resultados = model(frame, verbose=False)[0]

    for box in resultados.boxes:
        x1, y1, x2, y2 = map(int, box.xyxy[0])
        confianza    = float(box.conf[0])
        clase_id     = int(box.cls[0])
        clase_nombre = class_names[clase_id]
        color        = get_color(clase_nombre)

        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        etiqueta = f"{clase_nombre} {confianza:.0%}"
        (w, h), _ = cv2.getTextSize(etiqueta, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
        cv2.rectangle(frame, (x1, y1 - h - 10), (x1 + w + 6, y1), color, -1)
        cv2.putText(frame, etiqueta, (x1 + 3, y1 - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)

    if overlay:
        texto = f"{overlay['etiqueta']} {overlay['confianza']:.0%}"
        frase = overlay.get("frase", "")[:50]
        color = overlay["color"]
        cv2.rectangle(frame, (0, 0), (430, 70), (15, 10, 25), -1)
        cv2.rectangle(frame, (0, 0), (430, 70), color, 1)
        cv2.putText(frame, f"Sentimiento: {texto}", (10, 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        cv2.putText(frame, f'"{frase}"', (10, 55),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (180, 180, 200), 1)

    return frame