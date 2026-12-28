"""Draws a film with moderngl and joins it with its sound. Run it through make.py."""
import multiprocessing
import subprocess
import time
from pathlib import Path

import imageio_ffmpeg
import moderngl
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import shader_base

HERE = Path(__file__).resolve().parent.parent
FONT = "C:/Windows/Fonts/pala.ttf"
FONT_I = "C:/Windows/Fonts/palai.ttf"
NAME_COLOUR = {"DARO": (226, 160, 92), "IMRI": (150, 188, 214)}


class Renderer:
    def __init__(self, film, shots, w, h):
        self.film, self.w, self.h = film, w, h
        self.ctx = moderngl.create_standalone_context()
        print("Graphics card in use:", self.ctx.info["GL_RENDERER"], flush=True)
        tri = self.ctx.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4").tobytes())
        self.vaos = {}
        for key, src in {**{k: shader_base.COMMON + v for k, v in shots.items()}, "post": shader_base.POST}.items():
            prog = self.ctx.program(vertex_shader=shader_base.VERTEX, fragment_shader=src)
            self.vaos[key] = (prog, self.ctx.vertex_array(prog, [(tri, "2f", "v")]))
        self.hdr = self.ctx.texture((w, h), 4, dtype="f2")
        self.hdr.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        self.hdr.repeat_x = self.hdr.repeat_y = False
        self.scene = self.ctx.framebuffer([self.hdr])
        self.final = self.ctx.framebuffer([self.ctx.texture((w, h), 3)])
        self.text = self.ctx.texture((w, h), 4)
        self.text_key = None

    def set(self, prog, **values):
        for k, v in values.items():
            if k in prog:       # the compiler drops values a shader never uses
                if isinstance(v, np.ndarray):
                    prog[k].write(v.astype("f4").tobytes())
                else:
                    prog[k].value = v

    def caption(self, key):
        if key == self.text_key:
            return
        self.text_key = key
        im = Image.new("RGBA", (self.w, self.h), (240, 230, 214, 0))
        d = ImageDraw.Draw(im)
        u = self.h / 1080
        if key == "TITLE":
            f = ImageFont.truetype(FONT, int(92 * u))
            word, gap = self.film.TITLE, 20 * u
            x = (self.w - sum(d.textlength(c, f) + gap for c in word) + gap) / 2
            for c in word:
                d.text((x, self.h / 2), c, font=f, fill=(244, 232, 212, 255), anchor="lm")
                x += d.textlength(c, f) + gap
        elif key:
            who, words = key
            lines = words.split("\n")
            f = ImageFont.truetype(FONT if who else FONT_I, int(42 * u))
            y = self.h * 0.925
            if who:
                fn = ImageFont.truetype(FONT, int(24 * u))
                d.text((self.w / 2, y - 24 * u), " ".join(who), font=fn, fill=NAME_COLOUR[who] + (255,), anchor="mm",
                       stroke_width=max(1, int(2 * u)), stroke_fill=(0, 0, 0, 255))
            for i, line in enumerate(lines):
                d.text((self.w / 2, y + (i * 50 + (18 if who else 8)) * u), line, font=f, fill=(244, 236, 222, 255), anchor="mm",
                       stroke_width=max(1, int(3 * u)), stroke_fill=(0, 0, 0, 255))
        self.text.write(im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes())

    def draw(self, name, shader, sec, words, t):
        film = self.film
        A, B, info, extra = film.frame(name, t)
        prog, vao = self.vaos[shader]
        self.set(prog, res=(self.w, self.h), t=t, A=A, B=B, fig_info=tuple(map(float, info)), **extra)
        self.scene.use()
        vao.render()
        self.hdr.build_mipmaps()
        alpha = 0.0
        for a, b, who, text in words:
            if a <= t <= b:
                self.caption((who, text))
                alpha = min((t - a) / .25, (b - t) / .25, 1.0)
        if name == "title" and t > film.TITLE_IN:
            self.caption("TITLE")
            alpha = film.smooth(film.TITLE_IN, film.TITLE_IN + 2.5, t) * (1 - film.smooth(sec - 2.8, sec - .8, t))
        fade, drain = film.look(name, t, sec)
        prog, vao = self.vaos["post"]
        self.hdr.use(0)
        self.text.use(1)
        self.set(prog, img=0, text=1, res=(self.w, self.h), t=t, fade=float(fade), drain=float(drain), text_a=float(alpha))
        self.final.use()
        vao.render()
        return self.final.read(components=3, alignment=1)


def stills(film, shots, height, folder, every, only):
    w = height * 16 // 9
    r = Renderer(film, shots, w, height)
    out = Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    for name, shader, sec, words in film.SHOTS:
        if only and name not in only.split(","):
            continue
        for t in np.arange(min(1.0, every / 2), sec, every):
            raw = r.draw(name, shader, sec, words, float(t))
            Image.frombytes("RGB", (w, height), raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(out / f"{name}_{t:05.2f}.png")


def video(film, shots, build_sound, title, height, quality):
    w, out = height * 16 // 9, HERE / "out"
    out.mkdir(exist_ok=True)
    silent, wav, target = out / f"{title}_pictures.mp4", out / f"{title}.wav", out / f"{title}.mp4"
    maker = multiprocessing.Process(target=build_sound, args=(wav,))     # sound is made while the pictures render
    maker.start()
    r = Renderer(film, shots, w, height)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    enc = subprocess.Popen([ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{height}",
                            "-r", str(film.FPS), "-i", "-", "-vf", "vflip", "-c:v", "libx264", "-preset", "fast", "-crf", str(quality),
                            "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
    total, done, begin, began = round(film.starts()[1] * film.FPS), 0, 0.0, time.time()
    for name, shader, sec, words in film.SHOTS:
        while done / film.FPS < begin + sec - 1e-6:
            enc.stdin.write(r.draw(name, shader, sec, words, done / film.FPS - begin))
            done += 1
        begin += sec
        print(f"{name}: {done}/{total} frames, {time.time() - began:.0f}s", flush=True)
    enc.stdin.close()
    if enc.wait():
        raise SystemExit("The video encoder failed.")
    maker.join()
    if maker.exitcode:
        raise SystemExit("Making the sound failed.")
    subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", str(silent), "-i", str(wav), "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                    "-movflags", "+faststart", "-shortest", str(target)], check=True)
    silent.unlink()
    print(f"Saved {target}")
