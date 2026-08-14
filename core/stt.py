import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import whisper
import pyaudio
import numpy as np
import threading
from typing import Callable, Optional
import config

class SpeechToText:
    def __init__(self):
        print(f"[STT] Cargando Whisper '{config.STT_MODEL_SIZE}'...")
        self.model    = whisper.load_model(config.STT_MODEL_SIZE)
        self.language = config.STT_LANGUAGE
        self.audio    = pyaudio.PyAudio()
        print("[STT] Listo.")

    def escuchar(self, duracion_max: int = 10) -> str:
        frames = self._grabar_hasta_silencio(duracion_max)
        return self._transcribir(frames) if frames else ""

    def escuchar_continuo(self, callback: Callable[[str], None],
                          duracion_max_frase: int = 10) -> None:
        try:
            while True:
                frames = self._grabar_hasta_silencio(duracion_max_frase)
                if frames:
                    threading.Thread(
                        target=self._transcribir_y_llamar,
                        args=(frames, callback), daemon=True
                    ).start()
        except KeyboardInterrupt:
            print("\n[STT] Detenido.")
        finally:
            self.cerrar()

    def cerrar(self) -> None:
        self.audio.terminate()
        print("[STT] Recursos liberados.")

    def _grabar_hasta_silencio(self, duracion_max: int) -> list:
        stream = self.audio.open(
            format=config.CHUNK and pyaudio.paInt16,
            channels=config.CHANNELS,
            rate=config.SAMPLE_RATE,
            input=True,
            frames_per_buffer=config.CHUNK
        )
        frames, frames_silencio, voz_detectada = [], 0, False
        max_silencio = int(config.SAMPLE_RATE / config.CHUNK * config.SILENCE_SECONDS)
        max_frames   = int(config.SAMPLE_RATE / config.CHUNK * duracion_max)

        for _ in range(max_frames):
            data     = stream.read(config.CHUNK, exception_on_overflow=False)
            audio_np = np.frombuffer(data, dtype=np.int16)
            if np.abs(audio_np).mean() > config.SILENCE_THRESH:
                voz_detectada = True
                frames_silencio = 0
                frames.append(data)
            elif voz_detectada:
                frames.append(data)
                frames_silencio += 1
                if frames_silencio >= max_silencio:
                    break

        stream.stop_stream()
        stream.close()
        return frames if voz_detectada else []

    def _transcribir(self, frames: list) -> str:
        audio_np  = np.frombuffer(b"".join(frames), dtype=np.int16).astype(np.float32)
        audio_np /= 32768.0
        min_s     = config.SAMPLE_RATE
        if len(audio_np) < min_s:
            audio_np = np.pad(audio_np, (0, min_s - len(audio_np)))
        return self.model.transcribe(
            audio_np, language=self.language)["text"].strip()

    def _transcribir_y_llamar(self, frames: list, callback: Callable) -> None:
        texto = self._transcribir(frames)
        if texto:
            callback(texto)