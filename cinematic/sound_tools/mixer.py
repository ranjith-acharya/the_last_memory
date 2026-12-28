"""Basic sound tools shared by every film: noise, mixing, echo and saving."""
import wave
import numpy as np

SR = 44100
rng = np.random.default_rng(7)


def band(n, lo, hi):
    """Noise that only contains sound between two pitches."""
    m = 2 ** int(np.ceil(np.log2(max(n, 64))))          # this length is much faster to compute
    f = np.fft.rfft(rng.standard_normal(m))
    hz = np.fft.rfftfreq(m, 1 / SR)
    f *= 1 / (1 + (lo / np.maximum(hz, 1)) ** 4) / (1 + (hz / hi) ** 4)
    x = np.fft.irfft(f, m)[:n]
    return x / np.max(np.abs(x))


def env(n, a, r):
    """Fade in over a seconds and out over r seconds."""
    t = np.arange(n) / SR
    return np.minimum(t / a, 1) * np.minimum((n / SR - t) / r, 1).clip(0)


class Track:
    """An empty stereo recording that sounds can be placed on."""

    def __init__(self, seconds):
        self.n = int(seconds * SR)
        self.x = np.zeros((2, self.n))

    def add(self, at, snd, vol=1.0, pan=0.0):
        i = int(at * SR)
        if 0 <= i < self.n:
            s = snd[:self.n - i] * vol
            self.x[0, i:i + len(s)] += s * np.sqrt((1 - pan) / 2) * 1.414
            self.x[1, i:i + len(s)] += s * np.sqrt((1 + pan) / 2) * 1.414

    def curve(self, points):
        """Volume over the whole film from (time, level) points."""
        x, y = zip(*points)
        return np.interp(np.arange(self.n) / SR, x, y)

    def echo(self, sec, wet):
        """The same recording heard in a large space."""
        n = int(sec * SR)
        m = 2 ** int(np.ceil(np.log2(self.n + n)))
        out = np.zeros_like(self.x)
        for ch in range(2):
            ir = band(n, 120, 4200) * np.exp(-np.arange(n) / SR / (sec / 5))
            ir /= np.sqrt(np.sum(ir ** 2))
            out[ch] = np.fft.irfft(np.fft.rfft(self.x[ch], m) * np.fft.rfft(ir, m), m)[:self.n]
        return self.x + wet * out


def loudness(x, sec=0.25):
    """Smoothed loudness, used to turn the music down while someone speaks."""
    n = int(sec * SR)
    p = np.concatenate([[0], np.cumsum(np.mean(x, 0) ** 2)])
    i = np.arange(x.shape[1])
    return np.sqrt((p[np.minimum(i + n, len(p) - 1)] - p[np.maximum(i - n, 0)]) / (2 * n))


def save(path, x):
    x = np.tanh(x * 0.86 / np.percentile(np.abs(x), 99.9)) * 0.95
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x.T * 32767).astype("<i2").tobytes())
