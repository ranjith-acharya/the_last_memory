"""Makes a film.

    python make.py prologue                  full film, saved to out/prologue.mp4
    python make.py prologue --height 720     faster and smaller
    python make.py prologue --sound          only the soundtrack, saved to out/prologue.wav
    python make.py prologue --stills DIR     a picture every few seconds, for checking
"""
import argparse
import importlib

from engine import render

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film")
    ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--quality", type=int, default=21, help="lower is better and bigger (18 to 26)")
    ap.add_argument("--sound", action="store_true")
    ap.add_argument("--stills")
    ap.add_argument("--every", type=float, default=2.5)
    ap.add_argument("--only", help="shot names, with --stills")
    a = ap.parse_args()
    part = lambda name: importlib.import_module(f"films.{a.film}.{name}")
    if a.sound:
        (render.HERE / "out").mkdir(exist_ok=True)
        part("score").build(render.HERE / "out" / f"{a.film}.wav")
    elif a.stills:
        render.stills(part("story"), part("shaders").SHOTS, a.height, a.stills, a.every, a.only)
    else:
        render.video(part("story"), part("shaders").SHOTS, part("score").build, a.film, a.height, a.quality)
