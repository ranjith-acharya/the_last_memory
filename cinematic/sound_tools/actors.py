"""Performs the dialogue with Chatterbox, an open voice model that can gasp, laugh, sigh and cry.

    .venv_voice\\Scripts\\python -m sound_tools.actors prologue                 lines that have no recording yet
    .venv_voice\\Scripts\\python -m sound_tools.actors prologue --only fox_5     do these lines again

Each line is performed several times. Speech recognition checks the words and the best take is kept.
"""
import argparse
import difflib
import importlib
import re
import time

import librosa
import numpy as np
import soundfile
import torch
from chatterbox.tts_turbo import ChatterboxTurboTTS
from faster_whisper import WhisperModel

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEAT = {"talk": .8, "soft": .7, "shout": 1.0, "sing": .7}


def words(text):
    return re.sub(r"[^a-z ]", "", re.sub(r"\[.*?\]", "", text.lower()).replace("-", " ")).split()


def trim(x, sr):
    loud = np.flatnonzero(np.abs(x) > .015 * np.max(np.abs(x)))
    return x[max(loud[0] - int(.03 * sr), 0):loud[-1] + int(.12 * sr)]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("film")
    ap.add_argument("--only")
    ap.add_argument("--takes", type=int, default=3)
    a = ap.parse_args()
    script = importlib.import_module(f"films.{a.film}.dialogue")
    folder = ROOT / "films" / a.film / "voices"
    folder.mkdir(exist_ok=True)
    todo = [l for l in script.ALL if (l[0] in a.only.split(",") if a.only else not (folder / f"{l[0]}.wav").exists())]
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"{len(todo)} lines on {device}", flush=True)
    actor = ChatterboxTurboTTS.from_pretrained(device=device)
    ear = WhisperModel("base.en", device="cpu", compute_type="int8")
    todo.sort(key=lambda l: l[2])                       # one character at a time
    now = None
    for name, _, who, caption, performed, style in todo:
        if who != now:
            actor.prepare_conditionals(str(ROOT / "out" / "cast" / f"{who or 'NARRATOR'}.wav"))
            now = who
        text = (performed or caption).replace("Imri", "Imree").replace("Daro", "Dahro")
        best, began = None, time.time()
        for take in range(a.takes):
            torch.manual_seed(100 * take + len(text))
            x = trim(actor.generate(text, temperature=HEAT[style]).squeeze().cpu().numpy(), actor.sr)
            sec = len(x) / actor.sr
            heard = " ".join(s.text for s in ear.transcribe(librosa.resample(x, orig_sr=actor.sr, target_sr=16000), language="en")[0])
            want = words(caption)
            score = difflib.SequenceMatcher(None, " ".join(want), " ".join(words(heard))).ratio() if want else 1.0
            score -= .3 * max(sec / (1.5 + .5 * len(want)) - 1.4, 0)      # punish long empty takes
            if best is None or score > best[0] + .02:
                best = (score, x, heard.strip(), sec)
            if score > .93 and style != "shout":
                break
        score, x, heard, sec = best
        if style == "sing":
            x = librosa.effects.time_stretch(x, rate=float(np.clip(sec / 4.4, .72, 1)))
        soundfile.write(folder / f"{name}.wav", x / np.max(np.abs(x)) * .9, actor.sr, subtype="PCM_16")
        print(f"{name}: {score:.2f} {len(x) / actor.sr:.1f}s [{time.time() - began:.0f}s to make] heard: {heard}", flush=True)
