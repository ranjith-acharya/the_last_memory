"""Spoken lines, made offline by the Kokoro voice model.

To use a real actor instead, save the recording as films/<film>/voices/<shot>_<number>.wav
(for example house_1.wav for the first line of the "house" shot). It is used automatically.
"""
import hashlib
from pathlib import Path

import numpy as np
import soundfile

from .mixer import SR

ROOT = Path(__file__).resolve().parent.parent
MODELS, CACHE = ROOT / "models", ROOT / "out" / "voice_cache"
_engine = None


def _resample(x, ratio):
    n = int(len(x) * ratio)
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)


def _trim(x):
    loud = np.flatnonzero(np.abs(x) > 0.012 * np.max(np.abs(x)))
    return x[max(loud[0] - 400, 0):loud[-1] + 2500]


def speak(film, shot, number, text, voice, speed=1.0, pitch=1.0):
    """Returns one spoken line at the film's sample rate. pitch above 1 sounds younger."""
    global _engine
    actor = ROOT / "films" / film / "voices" / f"{shot}_{number}.wav"
    if actor.exists():
        x, rate = soundfile.read(actor)
        x = x.mean(1) if x.ndim > 1 else x
        pitch = 1.0
    else:
        key = hashlib.sha1(f"{text}|{voice}|{speed}|{pitch}".encode()).hexdigest()[:16]
        CACHE.mkdir(parents=True, exist_ok=True)
        saved = CACHE / f"{key}.wav"
        if not saved.exists():
            if _engine is None:
                from kokoro_onnx import Kokoro
                _engine = Kokoro(str(MODELS / "kokoro-v1.0.onnx"), str(MODELS / "voices-v1.0.bin"))
            made, rate = _engine.create(text, voice=voice, speed=speed / pitch, lang="en-gb" if voice[0] == "b" else "en-us")
            soundfile.write(saved, made, rate)
        x, rate = soundfile.read(saved)
    x = _trim(_resample(x, SR / rate / pitch))
    return x / np.sqrt(np.mean(x[np.abs(x) > .05 * np.max(np.abs(x))] ** 2)) * 0.16
