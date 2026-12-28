"""Instruments and sound effects made from numbers. Nothing here is a recording, so nothing needs a licence."""
import numpy as np
from .mixer import SR, band, env, rng


def _t(sec):
    return np.arange(int(sec * SR)) / SR


def hz(semitones, base=220.0):
    """Pitch counted in semitones above A3."""
    return base * 2 ** (semitones / 12)


# --- instruments ---------------------------------------------------------------
def music_box(f, sec=2.6):
    t = _t(sec)
    out = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / d) for r, a, d in
              [(1, 1, .95), (2.0, .22, .5), (2.76, .30, .28), (5.40, .16, .11), (8.93, .07, .05)])
    return out * np.minimum(t / .0015, 1) * env(len(t), .001, .2)


def piano(f, sec=3.2, soft=0.6):
    t = _t(sec)
    out = np.zeros_like(t)
    for det in (-.0006, .0007):
        for k in range(1, 13):
            fk = f * k * np.sqrt(1 + .00035 * k * k) * (1 + det)
            if fk < 9000:
                out += np.sin(2 * np.pi * fk * t + k) * np.exp(-t * (.55 + .33 * k)) / k ** (1.0 + soft)
    knock = band(len(t), 80, 900) * np.exp(-t / .012) * .10
    return (out * .55 + knock) * np.minimum(t / .004, 1) * env(len(t), .001, .35)


def cello(f, sec, a=.22, r=.35):
    t = _t(sec)
    n = len(t)
    vib = .0055 * np.sin(2 * np.pi * 5.3 * t + rng.uniform(0, 6)) * np.clip((t - .25) / .5, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * (1 + vib)) / SR
    out = np.zeros(n)
    for k in range(1, 15):
        h = f * k
        if h < 7000:
            body = 1 + 1.1 * np.exp(-((h - 280) / 90) ** 2) + .9 * np.exp(-((h - 480) / 130) ** 2) + .5 * np.exp(-((h - 1100) / 350) ** 2)
            out += np.sin(k * ph + k * k) * body / k ** 1.35
    bow = band(n, 900, 4500) * .05
    return (out * .32 + bow) * env(n, min(a, sec / 3), min(r, sec / 3))


def strings(f, sec, a=1.2, r=1.6):
    t = _t(sec)
    out = np.zeros_like(t)
    for i, det in enumerate((-.0045, -.0015, .0018, .005)):
        wob = 1 + .0018 * np.sin(2 * np.pi * (4.6 + .4 * i) * t + i * 2)
        ph = 2 * np.pi * np.cumsum(f * (1 + det) * wob) / SR
        for k in range(1, 8):
            out += np.sin(k * ph + i * k) / k ** 1.7
    return out / 6 * env(len(t), min(a, sec / 2.2), min(r, sec / 2.2))


def hum(f, sec):
    """A soft closed-mouth singing tone."""
    t = _t(sec)
    n = len(t)
    vib = .006 * np.sin(2 * np.pi * 5.1 * t) * np.minimum(t / .5, 1)
    scoop = -.02 * np.exp(-t / .05)
    ph = 2 * np.pi * np.cumsum(f * (1 + vib + scoop)) / SR
    out = np.zeros(n)
    for k in range(1, 9):
        h = f * k
        out += np.sin(k * ph) * (np.exp(-((h - 260) / 190) ** 2) + .22 * np.exp(-((h - 900) / 350) ** 2) + .05) / k ** .5
    return (out + band(n, 500, 2500) * .035) * env(n, .06, .10)


def drum(f=52, sec=.7):
    t = _t(sec)
    return (np.sin(2 * np.pi * (f * t + 1.6 * (1 - np.exp(-t / .035)))) * np.exp(-t / (sec / 4.5))
            + band(len(t), 60, 900) * np.exp(-t / .018) * .35)


# --- effects -------------------------------------------------------------------
def bell(sec, f=110.0):
    t = _t(sec)
    out = np.zeros_like(t)
    for r, a, d in [(.5, .7, 7), (1, 1, 5.5), (1.19, .65, 4), (1.5, .4, 3.4), (2, .7, 3), (2.51, .3, 1.8), (2.66, .25, 1.6),
                    (3.01, .28, 1.4), (4.1, .2, .9), (5.4, .13, .6), (6.8, .08, .4)]:
        out += a * np.sin(2 * np.pi * f * r * t + r) * np.exp(-t / d) * (1 + .12 * np.sin(2 * np.pi * (.5 + .3 * r) * t))
    return (out / 4.2 + band(len(t), 300, 3500) * np.exp(-t / .03) * .2) * np.minimum(t / .002, 1)


def thud(f=60, sec=.35):
    t = _t(sec)
    return np.sin(2 * np.pi * f * t * (1 + .6 * np.exp(-t / .03))) * np.exp(-t / (sec / 4))


def step(wet):
    t = _t(.16)
    return (band(len(t), 250, 1800 if wet else 900) * np.exp(-t / .028) + np.sin(2 * np.pi * 75 * t) * np.exp(-t / .03)) * .6


def crack(sec=.5):
    t = _t(sec)
    return band(len(t), 200, 3200) * (np.exp(-t / .02) + .4 * np.exp(-((t - .11) / .02) ** 2) + .3 * np.exp(-((t - .22) / .03) ** 2))


def creak(sec, f=190):
    t = _t(sec)
    n = len(t)
    saw = (np.cumsum(f * (1 + .35 * t / sec + .06 * np.sin(2 * np.pi * 7 * t))) / SR) % 1 * 2 - 1
    grit = np.sin(2 * np.pi * np.cumsum(28 + 20 * np.sin(t * 5)) / SR) > .2
    x = np.fft.rfft(saw * grit)
    q = np.fft.rfftfreq(n, 1 / SR)
    return np.fft.irfft(x / (1 + (q / 1600) ** 4) / (1 + (250 / np.maximum(q, 1)) ** 2), n) * env(n, .1, .2)


def match_strike():
    t = _t(.9)
    return band(len(t), 1500, 8000) * (np.exp(-((t - .10) / .06) ** 2) + .55 * np.exp(-((t - .28) / .12) ** 2))


def whoosh(sec):
    t = _t(sec)
    return band(len(t), 40, 700) * (t / sec) ** 2.2
