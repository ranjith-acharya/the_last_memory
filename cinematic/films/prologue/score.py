"""Everything you hear in the prologue: voices, music and effects.

THE THEME is a lullaby in three beats. It returns in a new form each time:
  window  music box, only the first notes      a child's memory
  run     low strings over drums               fear
  song    hummed with piano and cello          home
  edge    slow strings                         he is losing him
  title   music box, with the last line missing
"""
import numpy as np

from sound_tools import instruments as ins
from sound_tools.mixer import SR, Track, band, loudness, rng, save
from sound_tools.voices import speak
from . import story as film

VOICES = {"": ("bf_emma", 1.0), "DARO": ("am_michael", 0.97), "IMRI": ("am_puck", 1.05)}
SAY = {"Imri": "Imree", "Daro": "Dahro"}      # spelling that makes the voice model say the names correctly
# speed and loudness for lines that should not be spoken normally
DELIVERY = {("window", 1): (.80, .9), ("window", 2): (.72, .85), ("house", 1): (1.05, 1.1), ("house", 3): (1.1, 1.25), ("fox", 2): (.95, 1.0),
            ("run", 1): (1.12, 1.2), ("run", 2): (1.0, 1.15), ("run", 3): (1.05, 1.1),
            ("song", 1): (.66, 1.25), ("song", 3): (.70, 1.25), ("song", 5): (.70, 1.35), ("song", 6): (.62, 1.25), ("song", 4): (.9, .85),
            ("edge", 1): (1.1, 1.3), ("edge", 2): (.95, 1.25), ("edge", 3): (.75, 1.0), ("edge", 4): (.82, 1.1), ("hands", 1): (.68, 1.15)}

# Notes are semitones above A3, then beats. Three beats to a bar.
THEME = [
    [(12, 1), (15, 1), (14, 1), (12, 2), (7, 1), (8, 1), (12, 1), (10, 1), (7, 3)],                 # One for the river, two for the rain
    [(12, 1), (15, 1), (14, 1), (12, 1), (14, 1), (15, 1), (17, 1), (15, 1), (12, 1), (14, 3)],     # Three for the road that goes nowhere again
    [(19, 1), (17, 1), (15, 1), (17, 1), (15, 1), (14, 1), (15, 1), (14, 1), (12, 1), (10, 3)],     # Four for the light that we leave at the door
    [(7, 1), (12, 1), (15, 1), (14, 1), (12, 1), (7, 1), (8, 1), (11, 2), (14, 1), (12, 4)],        # And five for the fool who comes back for more
]
AM, F, DM, E, C, G = (0, 3, 7), (-4, 0, 3), (-7, -4, 0), (-5, -1, 2), (-9, -5, 0 + 7), (-2, 2, 5)
CHORDS = [[AM, AM, F, C], [AM, F, DM, E], [C, G, F, G], [AM, F, E, AM]]


def play(track, at, line, beat, tool, vol, pan=0.0, up=0, hold=1.0):
    """Plays one line of the theme and returns the time it ends."""
    for note, beats in THEME[line]:
        track.add(at, tool(ins.hz(note + up), beats * beat * hold), vol, pan)
        at += beats * beat
    return at


def chord(track, at, sec, notes, vol, up=0, **kw):
    for i, n in enumerate(notes):
        track.add(at, ins.strings(ins.hz(n + up), sec, **kw), vol, (-1) ** i * .4)


def waltz(track, at, line, beat, vol):
    """Left hand of the piano: one low note, then two soft chords."""
    if line == 3:
        at += beat                  # this line starts one beat early, on the word "And"
    for c in CHORDS[line]:
        track.add(at, ins.piano(ins.hz(c[0] - 12), 3.0), vol * 1.2, -.2)
        for k in (1, 2):
            for n in c[1:]:
                track.add(at + k * beat, ins.piano(ins.hz(n), 1.8, .9), vol * .45, -.1)
        at += 3 * beat


def build(path):
    at, total = film.starts()
    s = at
    fx, music, dry, talk = (Track(total) for _ in range(4))
    slip, brk = s["hands"] + film.SLIP_AT, s["bridge"] + film.BREAK_AT

    # --- voices ---
    spoken = []
    for name, _, sec, words in film.SHOTS:
        for i, (a, b, who, text) in enumerate(words, 1):
            voice, pitch = VOICES[who]
            speed, vol = DELIVERY.get((name, i), (1.0, 1.0))
            for word, sound in SAY.items():
                text = text.replace(word, sound)
            x = speak("prologue", name, i, text, voice, speed, pitch)
            if len(x) / SR > b - a + .15:
                print(f"  Line {name}_{i} lasts {len(x) / SR:.1f}s but its caption shows for {b - a:.1f}s")
            spoken.append((f"{name}_{i}", s[name] + a + .1, len(x) / SR))
            talk.add(s[name] + a + .1, x, vol, {"DARO": .12, "IMRI": -.12, "": 0}[who])

    # --- rain, fire, wood ---
    r = dry.curve([(0, 0), (1.5, .30), (s["window"] + 13, .30), (s["house"], .05), (s["run"], .05), (s["bridge"], .12), (s["bridge"] + 1.5, .40),
                   (s["hands"], .30), (slip, .20), (slip + .35, 0), (total, 0)])
    f = dry.curve([(0, 0), (s["window"] + 13, 0), (s["house"], .42), (s["fox"], .25), (s["beam"], .5), (s["run"], .48), (s["song"], .26),
                   (s["song"] + 22, .10), (s["bridge"], .10), (s["bridge"] + 2, .10), (s["hands"], .05), (slip, 0), (total, 0)])
    grid = np.arange(0, total + 1, .25)
    slow = 1 + .17 * np.interp(np.arange(dry.n) / SR, grid, rng.standard_normal(len(grid)))
    for ch in range(2):
        dry.x[ch] += band(dry.n, 700, 9000) * r * .42 + band(dry.n, 90, 500) * r * .25
        dry.x[ch] += (band(dry.n, 35, 220) * .9 + band(dry.n, 250, 1800) * .22) * f * slow
    for _ in range(1500):
        when = rng.uniform(0, total - 1)
        v = f[int(when * SR)]
        if v > .02:
            n = max(int(rng.uniform(.004, .022) * SR), 64)
            dry.add(when, band(n, 900, 7000) * np.exp(-np.arange(n) / (n / 4)), v * rng.uniform(.1, .7), rng.uniform(-.8, .8))
    fx.add(2.0, ins.bell(6), .10, -.4)
    fx.add(s["window"] + 3.85, ins.match_strike(), .32)
    fx.add(s["window"] + 13.3, ins.whoosh(3.8), .8)
    fx.add(s["house"] + 2.6, ins.creak(1.2, 120), .08, -.5)
    fx.add(s["beam"] + .35, ins.creak(.7, 170), .22, -.3)
    fx.add(s["beam"] + .85, ins.crack(), .7, -.2)
    fx.add(s["beam"] + 1.42, ins.thud(48, 1.0) + np.pad(ins.crack(.8), (0, int(.2 * SR)))[:int(1.0 * SR)], .9)
    for k in range(int(11.3 * 9.6 / np.pi)):
        fx.add(s["run"] + k * np.pi / 9.6, ins.step(True), .24 * rng.uniform(.8, 1.1), .12)
        fx.add(s["run"] + k * np.pi / 10.18 + .11, ins.step(True), .19 * rng.uniform(.8, 1.1), -.12)
    for k in range(int((film.SECONDS["song"] - 1) * 4.3 / np.pi)):
        fx.add(s["song"] + k * np.pi / 4.3, ins.step(True), .09 * rng.uniform(.8, 1.1), .12)
        fx.add(s["song"] + k * np.pi / 4.515 + .2, ins.step(True), .07 * rng.uniform(.8, 1.1), -.12)
    b = s["edge"] + 4.0
    while b < slip:                 # a heartbeat, until the grip fails
        dry.add(b, ins.thud(46, .30), .5)
        dry.add(b + .17, ins.thud(40, .26), .35)
        b += .92
    for k in range(int(film.BREAK_AT * 9.5 / np.pi)):
        fx.add(s["bridge"] + k * np.pi / 9.5, ins.step(False), .14, -.5 + .04 * k)
    for when, sec, fr, v in [(2.4, 1.0, 150, .12), (4.6, 1.1, 170, .18), (6.3, 1.2, 210, .32)]:
        fx.add(s["bridge"] + when, ins.creak(sec, fr), v, .1)
    fx.add(brk - .03, ins.crack(.35), 1.0)
    for k in range(16):
        fx.add(brk + .08 + k * .085 + rng.uniform(0, .05), ins.crack(.35), rng.uniform(.2, .5), rng.uniform(-.7, .5))
    fx.add(brk + .1, ins.thud(42, 1.6), .9)

    # --- music ---
    box = lambda f_, sec: ins.music_box(f_)
    # window: the first half of the theme, small and far away
    play(music, s["window"] + 4.9, 0, .60, box, .10, .1)
    chord(music, s["window"] + 4.6, 10.0, (-12, 0, 7), .045, a=3, r=3)
    # house: one held, uneasy chord
    chord(music, s["house"], 13.0, (-12, -5, 0), .05, a=3, r=2)
    chord(music, s["fox"], 8.5, (-4, 3, 7), .045, a=1.5, r=2)
    # run: the theme low and urgent over drums
    beat = .36
    end = s["run"] + 11.3
    when, k = s["run"] + .1, 0
    while when < end - .2:
        music.add(when, ins.drum(), .42 if k % 6 == 0 else (.22 if k % 6 in (3, 4) else 0), 0)
        root = (0, 0, -4, -9, 0, -4, -7, -5)[(k // 3) % 8]
        music.add(when, ins.cello(ins.hz(root - 12), beat * .55, .02, .06), .22, -.25)
        music.add(when + beat / 2, ins.cello(ins.hz(root), beat * .45, .02, .06), .13, .25)
        when, k = when + beat, k + 1
    play(music, s["run"] + .1 + 6 * beat, 0, beat, ins.cello, .20, .2, -12)
    play(music, s["run"] + .1 + 18 * beat, 1, beat, ins.cello, .22, .2, -12)
    # song: Daro hums low, Imri an octave higher, over the waltz
    beat = film.SONG_BEAT
    for a, line in film.SONG_LINES:
        now = s["song"] + a
        imri = line == 3
        play(music, now, line, beat, ins.hum, .085 if imri else .10, -.12 if imri else .12, 0 if imri else -12, .97)
        play(music, now, line, beat, lambda f_, sec: ins.piano(f_, max(sec * 1.6, 1.4)), .085, .15)
        waltz(music, now, line, beat, .10)
        if line >= 2:
            play(music, now, line, beat, ins.cello, .055 if line == 2 else .085, -.3, -12 if line == 2 else 0)
    last = s["song"] + film.SONG_LINES[3][0]
    chord(music, s["song"] + 13.6, 3.2, AM, .05)
    chord(music, last - 2.0, 2.4, (-5, 2, 7), .05, a=1.4, r=.8)
    for i, c in enumerate(CHORDS[3]):
        chord(music, last + beat * (1 + 3 * i), 3 * beat + .9, c + (c[0] + 12,), .055, a=.5, r=.9)
    # bridge: drums under a rising line that stops when the bridge does
    for i, n in enumerate((0, 1, 3, 5, 7, 8)):
        music.add(s["bridge"] + 1.0 + i * 1.05, ins.cello(ins.hz(n - 12), 1.25, .25, .3), .10 + .022 * i, 0)
        music.add(s["bridge"] + 1.0 + i * 1.05, ins.drum(48, .9), .20 + .05 * i)
    # edge and hands: the theme, slow, growing, never finished
    slow_beat = .74
    done = play(music, s["edge"] + .6, 0, slow_beat, ins.cello, .15, .1, 0, 1.06)
    for i, c in enumerate(CHORDS[0]):
        chord(music, s["edge"] + .6 + i * 3 * slow_beat, 3 * slow_beat + .8, c, .055 + .006 * i, a=.8, r=.9)
    for i, (n, c) in enumerate(zip((19, 17, 15, 20), (C, G, F, E))):
        gap = (slip - done) / 4
        music.add(done + i * gap, ins.cello(ins.hz(n), gap * 1.04, .2, .12), .15 + .025 * i, .1)
        chord(music, done + i * gap, gap + .15, c + (c[0] + 12,), .075 + .015 * i, a=.4, r=.15)
    # silence while he falls, then the bell
    fx.add(s["fall"] + 3.9, ins.bell(10), 1.0)
    # title: three lines of the theme. The fourth is Imri's, and it does not come.
    now = s["title"] + film.TITLE_IN
    for line in range(3):
        for i, c in enumerate(CHORDS[line]):
            chord(music, now + i * 3 * .46, 3 * .46 + 1.0, c, .030 + .006 * line, a=.8, r=1.0)
        now = play(music, now, line, .46, box, .12, .1)

    # --- mix: music steps back while someone speaks ---
    speech = np.clip(loudness(talk.x) / .05, 0, 1)
    bed = (dry.x + fx.echo(2.6, .28)) * (1 - .45 * speech) + music.echo(3.2, .38) * 1.05 * (1 - .40 * speech)
    voice = talk.echo(1.1, .10) * 1.35
    power = lambda x, a, sec: np.sqrt(np.mean(x[:, int(a * SR):int((a + sec) * SR)] ** 2))
    for line, a, sec in spoken:
        clear = 20 * np.log10(power(voice, a, sec) / power(bed, a, sec))
        print(f"  {line}: {sec:.1f}s, voice is {clear:.0f} dB above the background" + ("  <- hard to hear" if clear < 5 else ""))
    out = bed + voice
    out *= dry.curve([(0, 1), (total - 1.6, 1), (total - .1, 0), (total, 0)])
    save(path, out)
