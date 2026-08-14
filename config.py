import os

BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "assets", "best.pt")

# STT
STT_MODEL_SIZE = "small"
STT_LANGUAGE   = "es"

# Audio
SAMPLE_RATE     = 16000
CHANNELS        = 1
CHUNK           = 1024
SILENCE_THRESH  = 500
SILENCE_SECONDS = 1.5

# Preguntas del cuestionario
PREGUNTAS = [
    "¿Prefieres actividades relacionadas con leer, investigar y analizar información, "
    "o disfrutas más de tareas prácticas y manuales?",
    "¿Sueles buscar espacios para expresar tu creatividad (dibujar, escribir, diseñar), "
    "o te inclinas más hacia actividades estructuradas y organizadas?",
    "¿Te interesa resolver problemas sociales y ambientales, o te enfocas más en "
    "alcanzar metas personales y profesionales?",
    "¿Evitas actividades que requieren hablar en público o dar presentaciones?",
    "¿Te incomoda trabajar en ambientes muy competitivos o bajo presión constante?",
]