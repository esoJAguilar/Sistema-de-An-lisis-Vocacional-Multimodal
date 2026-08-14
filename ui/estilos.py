# ── Paleta de colores ──────────────────────────────────────────────────────────
COLOR = {
    "bg_principal":  "#0a0a0f",
    "bg_panel":      "#0f0f1a",
    "bg_entrada":    "#1a1a2e",
    "bg_historial":  "#0d0d18",
    "borde":         "#1e1e3a",
    "acento":        "#7c3aed",       # violeta
    "acento_hover":  "#9d5cf5",
    "verde":         "#00e676",
    "rojo":          "#ff5252",
    "azul":          "#2979ff",
    "azul_hover":    "#5393ff",
    "gris":          "#bdbdbd",
    "texto":         "#e8e8f0",
    "texto_dim":     "#6b6b8a",
    "texto_muy_dim": "#3a3a5c",
    "clase_bg":      "#1a0a3a",
    "clase_fg":      "#b39ddb",
}

SENTIMIENTO_COLOR = {
    "Positiva": COLOR["verde"],
    "Negativa": COLOR["rojo"],
    "Neutral":  COLOR["gris"],
}

# Colores BGR para OpenCV (overlay en video)
COLORES_YOLO = {
    "happy":    (0, 255, 0),
    "sad":      (255, 0, 0),
    "angry":    (0, 0, 255),
    "surprise": (0, 255, 255),
    "fear":     (128, 0, 128),
    "disgust":  (0, 128, 0),
    "neutral":  (200, 200, 200),
}

SENTIMIENTO_BGR = {
    "POS": (0, 230, 118),
    "NEG": (82, 82, 255),
    "NEU": (189, 189, 189),
}

# ── Tipografía ─────────────────────────────────────────────────────────────────
FUENTE = {
    "titulo":   ("Consolas", 13, "bold"),
    "pregunta": ("Consolas", 11),
    "entrada":  ("Consolas", 11),
    "small":    ("Consolas",  9),
    "micro":    ("Consolas",  8),
}

# ── Dimensiones ────────────────────────────────────────────────────────────────
VENTANA_W   = 1280
VENTANA_H   = 740
PANEL_IZQ_W = 530
VIDEO_W     = 660
VIDEO_H     = 490