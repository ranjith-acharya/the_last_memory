"""Speaks one passage for each character with Kokoro. actors.py copies these voices for the acted lines.

    .venv\\Scripts\\python -m sound_tools.cast prologue
"""
import importlib
import sys

import soundfile

from .mixer import SR
from .voices import ROOT, speak

if __name__ == "__main__":
    film = sys.argv[1]
    out = ROOT / "out" / "cast"
    out.mkdir(parents=True, exist_ok=True)
    for who, (voice, pitch, passage) in importlib.import_module(f"films.{film}.dialogue").CAST.items():
        x = speak(film, "cast", who, passage, voice, 1.0, pitch)
        soundfile.write(out / f"{who or 'NARRATOR'}.wav", x * 2, SR)
        print(who or "NARRATOR", f"{len(x) / SR:.1f}s")
