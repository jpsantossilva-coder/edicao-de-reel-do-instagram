"""Transcreve um áudio em português com o tempo de cada palavra.

Uso:
    pip install faster-whisper
    ffmpeg -i narracao.mp3 -ac 1 -ar 16000 narracao.wav
    python scripts/transcrever.py narracao.wav
"""
import sys
import wave

import numpy as np
from faster_whisper import WhisperModel

with wave.open(sys.argv[1]) as w:
    if (w.getnchannels(), w.getframerate(), w.getsampwidth()) != (1, 16000, 2):
        sys.exit("O arquivo precisa ser WAV mono, 16 kHz, 16 bits (veja o comando do ffmpeg acima).")
    audio = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768

modelo = WhisperModel("small", device="cpu", compute_type="int8")
trechos, _ = modelo.transcribe(audio, language="pt", word_timestamps=True)
for trecho in trechos:
    for p in trecho.words:
        print(f"{p.start:.2f}\t{p.end:.2f}\t{p.word.strip()}", flush=True)
