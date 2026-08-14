import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2
import threading
import tkinter as tk
from tkinter import font as tkfont
from PIL import Image, ImageTk

import config
from ui.estilos import COLOR, FUENTE, SENTIMIENTO_COLOR, VENTANA_W, VENTANA_H, PANEL_IZQ_W, VIDEO_W, VIDEO_H
from core.Modelo import class_names, procesar_frame, analizar_frase
from core.stt import SpeechToText


class App:
    def __init__(self, root: tk.Tk):
        self.root         = root
        self.root.title("Sistema de Análisis Vocacional")
        self.root.configure(bg=COLOR["bg_principal"])
        self.root.geometry(f"{VENTANA_W}x{VENTANA_H}")
        self.root.resizable(False, False)

        self.pregunta_idx = 0
        self.respuestas   = []
        self.overlay      = {}
        self.camera       = cv2.VideoCapture(0)
        self.corriendo    = True
        self.grabando     = False

        print("[APP] Iniciando STT...")
        self.stt = SpeechToText()

        self._build_fonts()
        self._build_ui()
        self._actualizar_video()
        self.root.protocol("WM_DELETE_WINDOW", self._cerrar)

    # ── Fuentes ────────────────────────────────────────────────────────────────
    def _build_fonts(self):
        self.f = {k: tkfont.Font(family=v[0], size=v[1],
                                  weight=v[2] if len(v) > 2 else "normal")
                  for k, v in FUENTE.items()}

    # ── UI ─────────────────────────────────────────────────────────────────────
    def _build_ui(self):
        self._build_panel_izquierdo()
        self._build_panel_derecho()
        self._actualizar_pregunta()

    def _build_panel_izquierdo(self):
        izq = tk.Frame(self.root, bg=COLOR["bg_panel"],
                       width=PANEL_IZQ_W, bd=0,
                       highlightthickness=1,
                       highlightbackground=COLOR["borde"])
        izq.pack(side=tk.LEFT, fill=tk.Y, padx=(16, 8), pady=16)
        izq.pack_propagate(False)

        # Encabezado
        header = tk.Frame(izq, bg=COLOR["acento"], height=4)
        header.pack(fill=tk.X)

        tk.Label(izq, text="ANÁLISIS VOCACIONAL",
                 bg=COLOR["bg_panel"], fg=COLOR["acento"],
                 font=self.f["titulo"], pady=14).pack(anchor="w", padx=16)

        tk.Frame(izq, bg=COLOR["borde"], height=1).pack(fill=tk.X, padx=16)

        # Contador
        self.lbl_contador = tk.Label(izq, bg=COLOR["bg_panel"],
                                     fg=COLOR["texto_dim"],
                                     font=self.f["micro"], anchor="w")
        self.lbl_contador.pack(anchor="w", padx=16, pady=(12, 2))

        # Pregunta
        self.lbl_pregunta = tk.Label(izq, bg=COLOR["bg_panel"],
                                     fg=COLOR["texto"], font=self.f["pregunta"],
                                     wraplength=PANEL_IZQ_W - 40,
                                     justify="left", anchor="w")
        self.lbl_pregunta.pack(anchor="w", padx=16, pady=(0, 16))

        # Entrada
        tk.Label(izq, text="RESPUESTA", bg=COLOR["bg_panel"],
                 fg=COLOR["texto_dim"], font=self.f["micro"]).pack(
                 anchor="w", padx=16)

        entrada_wrap = tk.Frame(izq, bg=COLOR["acento"],
                                highlightthickness=0, padx=1, pady=1)
        entrada_wrap.pack(fill=tk.X, padx=16, pady=(4, 0))

        entrada_inner = tk.Frame(entrada_wrap, bg=COLOR["bg_entrada"])
        entrada_inner.pack(fill=tk.X)

        self.entrada = tk.Text(entrada_inner, bg=COLOR["bg_entrada"],
                               fg=COLOR["texto"], font=self.f["entrada"],
                               height=4, bd=0, insertbackground=COLOR["acento"],
                               wrap=tk.WORD, padx=10, pady=8,
                               relief="flat", selectbackground=COLOR["acento"])
        self.entrada.pack(fill=tk.X)
        self.entrada.bind("<Return>", self._enviar)

        # Botones
        btn_frame = tk.Frame(izq, bg=COLOR["bg_panel"])
        btn_frame.pack(fill=tk.X, padx=16, pady=(10, 0))

        self.btn_mic = tk.Button(btn_frame, text="🎙  HABLAR",
                                 bg=COLOR["azul"], fg="#ffffff",
                                 font=self.f["titulo"], bd=0,
                                 cursor="hand2", relief="flat",
                                 activebackground=COLOR["azul_hover"],
                                 activeforeground="#fff",
                                 command=self._iniciar_grabacion, pady=9)
        self.btn_mic.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))

        self.btn_enviar = tk.Button(btn_frame, text="ENVIAR  ↵",
                                    bg=COLOR["acento"], fg="#ffffff",
                                    font=self.f["titulo"], bd=0,
                                    cursor="hand2", relief="flat",
                                    activebackground=COLOR["acento_hover"],
                                    activeforeground="#fff",
                                    command=self._enviar, pady=9)
        self.btn_enviar.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Estado micrófono
        self.lbl_mic_estado = tk.Label(izq, text="", bg=COLOR["bg_panel"],
                                       fg=COLOR["azul"], font=self.f["micro"])
        self.lbl_mic_estado.pack(anchor="w", padx=16, pady=(6, 0))

        # Resultado sentimiento
        self.lbl_resultado = tk.Label(izq, text="", bg=COLOR["bg_panel"],
                                      fg=COLOR["verde"], font=self.f["pregunta"],
                                      wraplength=PANEL_IZQ_W - 40, justify="left")
        self.lbl_resultado.pack(anchor="w", padx=16, pady=(10, 0))

        # Historial
        tk.Frame(izq, bg=COLOR["borde"], height=1).pack(
            fill=tk.X, padx=16, pady=(16, 6))
        tk.Label(izq, text="HISTORIAL", bg=COLOR["bg_panel"],
                 fg=COLOR["texto_dim"], font=self.f["micro"]).pack(
                 anchor="w", padx=16)

        hist_wrap = tk.Frame(izq, bg=COLOR["bg_historial"],
                             highlightthickness=1,
                             highlightbackground=COLOR["borde"])
        hist_wrap.pack(fill=tk.BOTH, expand=True, padx=16, pady=(4, 16))

        self.hist_text = tk.Text(hist_wrap, bg=COLOR["bg_historial"],
                                 fg=COLOR["texto_dim"], font=self.f["micro"],
                                 bd=0, state=tk.DISABLED, wrap=tk.WORD,
                                 padx=8, pady=8, relief="flat")
        self.hist_text.pack(fill=tk.BOTH, expand=True)

        # Tags de color en historial
        self.hist_text.tag_config("pos", foreground=COLOR["verde"])
        self.hist_text.tag_config("neg", foreground=COLOR["rojo"])
        self.hist_text.tag_config("neu", foreground=COLOR["gris"])

    def _build_panel_derecho(self):
        der = tk.Frame(self.root, bg=COLOR["bg_principal"])
        der.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True,
                 padx=(8, 16), pady=16)

        # Encabezado
        tk.Frame(der, bg=COLOR["acento"], height=4).pack(fill=tk.X)

        top = tk.Frame(der, bg=COLOR["bg_panel"],
                       highlightthickness=1,
                       highlightbackground=COLOR["borde"])
        top.pack(fill=tk.X)

        tk.Label(top, text="DETECCIÓN EN VIVO",
                 bg=COLOR["bg_panel"], fg=COLOR["acento"],
                 font=self.f["titulo"], pady=10).pack(side=tk.LEFT, padx=16)

        # Chips de clases
        chips = tk.Frame(top, bg=COLOR["bg_panel"])
        chips.pack(side=tk.RIGHT, padx=12)
        for nombre in class_names.values():
            tk.Label(chips, text=nombre, bg=COLOR["clase_bg"],
                     fg=COLOR["clase_fg"], font=self.f["micro"],
                     padx=7, pady=3, relief="flat").pack(
                     side=tk.LEFT, padx=2)

        # Video
        video_frame = tk.Frame(der, bg="#000",
                               highlightthickness=1,
                               highlightbackground=COLOR["borde"])
        video_frame.pack(fill=tk.BOTH, expand=True, pady=(8, 0))

        self.lbl_video = tk.Label(video_frame, bg="#000")
        self.lbl_video.pack(fill=tk.BOTH, expand=True)

        # Barra inferior con sentimiento
        barra = tk.Frame(der, bg=COLOR["bg_panel"],
                         highlightthickness=1,
                         highlightbackground=COLOR["borde"])
        barra.pack(fill=tk.X, pady=(6, 0))

        self.lbl_sentimiento_video = tk.Label(barra, text="● En espera",
                                              bg=COLOR["bg_panel"],
                                              fg=COLOR["texto_dim"],
                                              font=self.f["titulo"], pady=8)
        self.lbl_sentimiento_video.pack(side=tk.LEFT, padx=16)

    # ── Micrófono ──────────────────────────────────────────────────────────────
    def _iniciar_grabacion(self):
        if self.grabando or self.pregunta_idx >= len(config.PREGUNTAS):
            return
        self.grabando = True
        self.btn_mic.config(text="⏹  GRABANDO...", bg="#b71c1c",
                            state=tk.DISABLED)
        self.btn_enviar.config(state=tk.DISABLED)
        self.lbl_mic_estado.config(text="● Escuchando… habla ahora",
                                   fg=COLOR["rojo"])
        threading.Thread(target=self._grabar_y_transcribir, daemon=True).start()

    def _grabar_y_transcribir(self):
        texto = self.stt.escuchar(duracion_max=10)
        self.root.after(0, self._al_terminar_grabacion, texto)

    def _al_terminar_grabacion(self, texto):
        self.grabando = False
        self.btn_mic.config(text="🎙  HABLAR", bg=COLOR["azul"],
                            state=tk.NORMAL)
        self.btn_enviar.config(state=tk.NORMAL)
        if texto:
            self.entrada.delete("1.0", tk.END)
            self.entrada.insert(tk.END, texto)
            self.lbl_mic_estado.config(
                text=f'✔ "{texto[:45]}{"…" if len(texto)>45 else ""}"',
                fg=COLOR["verde"])
        else:
            self.lbl_mic_estado.config(text="✘ No se detectó voz",
                                       fg=COLOR["rojo"])

    # ── Envío ──────────────────────────────────────────────────────────────────
    def _actualizar_pregunta(self):
        total = len(config.PREGUNTAS)
        idx   = self.pregunta_idx
        if idx < total:
            self.lbl_contador.config(text=f"PREGUNTA  {idx+1} / {total}")
            self.lbl_pregunta.config(text=config.PREGUNTAS[idx])
            self.btn_enviar.config(state=tk.NORMAL, text="ENVIAR  ↵")
            self.btn_mic.config(state=tk.NORMAL)
        else:
            self.lbl_contador.config(text="✔  CUESTIONARIO COMPLETADO")
            self.lbl_pregunta.config(text="Has respondido todas las preguntas.")
            self.btn_enviar.config(state=tk.DISABLED, text="COMPLETADO")
            self.btn_mic.config(state=tk.DISABLED)
            self.entrada.config(state=tk.DISABLED)

    def _enviar(self, event=None):
        if self.pregunta_idx >= len(config.PREGUNTAS) or self.grabando:
            return "break"
        texto = self.entrada.get("1.0", tk.END).strip()
        if not texto:
            return "break"
        self.btn_enviar.config(state=tk.DISABLED)
        self.btn_mic.config(state=tk.DISABLED)
        threading.Thread(target=self._analizar, args=(texto,), daemon=True).start()
        self.entrada.delete("1.0", tk.END)
        return "break"

    def _analizar(self, texto):
        resultado          = analizar_frase(texto)
        resultado["frase"] = texto
        self.overlay       = resultado
        etiqueta  = resultado["etiqueta"]
        confianza = resultado["confianza"]
        color_hex = SENTIMIENTO_COLOR.get(etiqueta, "#fff")
        num = self.pregunta_idx + 1
        self.respuestas.append((num, texto, etiqueta, confianza))
        self.root.after(0, self._mostrar_resultado,
                        etiqueta, confianza, color_hex, num, texto)

    def _mostrar_resultado(self, etiqueta, confianza, color_hex, num, texto):
        self.lbl_resultado.config(fg=color_hex,
            text=f"Sentimiento: {etiqueta}  ({confianza:.0%})")
        self.lbl_sentimiento_video.config(fg=color_hex,
            text=f"● {etiqueta}  {confianza:.0%}")

        tag = {"Positiva": "pos", "Negativa": "neg"}.get(etiqueta, "neu")
        self.hist_text.config(state=tk.NORMAL)
        self.hist_text.insert(tk.END,
            f"[{num}] {etiqueta} ({confianza:.0%})\n", tag)
        self.hist_text.insert(tk.END,
            f"    {texto[:60]}{'…' if len(texto)>60 else ''}\n",
            "neu")
        self.hist_text.see(tk.END)
        self.hist_text.config(state=tk.DISABLED)

        self.lbl_mic_estado.config(text="")
        self.pregunta_idx += 1
        self._actualizar_pregunta()

    # ── Video ──────────────────────────────────────────────────────────────────
    def _actualizar_video(self):
        if not self.corriendo:
            return
        ret, frame = self.camera.read()
        if ret:
            frame = procesar_frame(frame, self.overlay or None)
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img   = Image.fromarray(frame).resize(
                        (VIDEO_W, VIDEO_H), Image.LANCZOS)
            imgtk = ImageTk.PhotoImage(image=img)
            self.lbl_video.imgtk = imgtk
            self.lbl_video.config(image=imgtk)
        self.root.after(30, self._actualizar_video)

    def _cerrar(self):
        self.corriendo = False
        self.camera.release()
        self.stt.cerrar()
        self.root.destroy()