"""The prologue film: shot order, words, and what the brothers do in each shot.

Edit SHOTS to change timing or lines. The pictures, captions, voices and music all follow it.
"""
import numpy as np
from engine.poses import mix, pose, run

FPS = 24
TITLE = "THE LAST MEMORY"
SONG_BEAT = 0.42        # seconds per beat of the lullaby

# (name, shader, seconds, [(start, end, speaker, words)])   times are counted from the start of the shot
SHOTS = [
    ("window", "window", 17.0, [
        (5.6, 9.8, "", "In Sarn, we light a lantern for everyone we refuse to forget."),
        (11.0, 13.8, "", "This one has no name.")]),
    ("house", "house", 13.0, [
        (1.0, 3.2, "DARO", "Imri. The roof is on fire."),
        (3.8, 5.6, "IMRI", "Only the left side."),
        (6.3, 8.2, "DARO", "We are leaving. Now."),
        (9.0, 12.4, "IMRI", "One thing. We take one thing.")]),
    ("fox", "fox", 8.5, [
        (0.6, 3.0, "DARO", "The fox I carved for you."),
        (3.7, 8.0, "IMRI", "That's a fox? All these years I thought it was a potato.")]),
    ("beam", "house", 3.0, []),
    ("run", "street", 11.5, [
        (1.4, 3.8, "IMRI", "Daro, I can't see the river."),
        (4.4, 7.2, "DARO", "You can hear it. Walk to the sound."),
        (7.8, 11.0, "IMRI", "I can hear my heart. It's not helping.")]),
    ("song", "street", 33.5, [
        (1.0, 6.0, "DARO", "One for the river, two for the rain..."),
        (6.4, 9.0, "IMRI", "No. Not now. I'm seventeen."),
        (9.2, 14.2, "DARO", "Three for the road that goes nowhere again..."),
        (14.6, 16.2, "IMRI", "I hate you."),
        (16.6, 21.6, "DARO", "Four for the light that we leave at the door..."),
        (24.0, 29.8, "IMRI", "And five for the fool who comes back for more.")]),
    ("bridge", "bridge", 11.5, []),
    ("edge", "edge", 13.0, [
        (1.0, 3.6, "DARO", "I've got you. I've got you."),
        (4.2, 5.8, "DARO", "Look at me."),
        (6.8, 8.4, "IMRI", "Daro..."),
        (9.8, 12.2, "DARO", "I won't let go.")]),
    ("hands", "hands", 7.0, [(1.6, 3.6, "IMRI", "I know.")]),
    ("fall", "fall", 4.6, []),
    ("title", "title", 24.5, []),
]

SONG_LINES = [(1.0, 0), (9.2, 1), (16.6, 2), (24.0, 3)]   # start time inside the "song" shot, line number
TITLE_IN = 5.0
BREAK_AT = 7.4          # when the bridge breaks, inside the "bridge" shot
SLIP_AT = 5.4           # when the hands part, inside the "hands" shot


SECONDS = {name: sec for name, _, sec, _ in SHOTS}


def starts():
    out, s = {}, 0.0
    for name, _, sec, _ in SHOTS:
        out[name] = s
        s += sec
    return out, s


NOBODY = pose((9, 9), 0.1, 1)


def smooth(a, b, x):
    k = np.clip((x - a) / (b - a), 0, 1)
    return float(k * k * (3 - 2 * k))


def house(t, late=False):
    g = -0.56
    # Imri digs through the chest, then turns to his brother holding something small
    dig = 0.035 * np.sin(t * 7.0) * (1 - smooth(3.2, 3.8, t))
    look = smooth(3.2, 3.9, t) * (1 - smooth(5.8, 6.4, t)) + smooth(8.4, 9.0, t)
    look = 1.0 if late else look
    kneel = ((1.35, -0.05), (0.15, -1.50))
    work = pose((0.40, 0), 0.80, 1, lean=0.60, legs=kneel, ground=g, nod=0.35, coat=-0.15,
                hands=((0.70 + dig, -0.29 - dig), (0.76 - dig, -0.28 + dig)), bend=-1)
    talk = pose((0.40, 0), 0.80, 1, lean=0.10, legs=kneel, ground=g, nod=-0.25, coat=-0.05,
                hands=((0.58, -0.02), (0.62, -0.16)), bend=-1)
    b = mix(work, talk, look)
    step = smooth(5.9, 6.8, t)
    x = -0.62 + 0.22 * step
    a = pose((x, 0), 0.92, 1, lean=0.05 + 0.10 * step + 0.012 * np.sin(t * 2.2), ground=g, nod=0.10,
             legs=((0.24, 0.12), (-0.20, -0.30)), coat=-0.05 + 0.04 * np.sin(t * 1.7),
             arms=((0.15, 0.45), (-0.12, 0.12)),
             hands=((x + 0.27, -0.02 + 0.02 * np.sin(t * 2)) if step > 0.5 and not late else None, None), bend=-1)
    if late:   # both throw themselves back from the falling beam
        k = smooth(0.9, 1.4, t)
        duck_a = pose((-0.80, 0), 0.92, 1, lean=-0.35, ground=g, legs=((0.75, 0.0), (-0.1, -0.75)), nod=-0.1,
                      hands=((-0.52, 0.12), (-0.58, 0.18)), bend=-1)
        duck_b = pose((0.62, 0), 0.80, 1, lean=0.45, ground=g, legs=kneel, nod=0.5,
                      hands=((0.66, 0.10), (0.60, 0.12)), bend=1)
        a, b = mix(a, duck_a, k), mix(b, duck_b, k)
    return a, b, (0.92, 0.80, 1, 1)


def street(t, song):
    g = -0.555
    if not song:
        ph = t * 9.6
        ax, bx = 0.24 + 0.03 * np.sin(t * 0.9), -0.20 + 0.04 * np.sin(t * 0.7 + 1)
        a = run(ax, g, 0.66, 1, ph, 1.0)
        b = run(bx, g, 0.58, 1, ph * 1.06 + 1.1, 1.0)
        grip = (a[1] * 0.45 + b[1] * 0.55) + np.array([0.01, -0.17 + 0.012 * np.sin(ph * 2)])
        a = run(ax, g, 0.66, 1, ph, 1.0, hands=(grip, None))
        b = run(bx, g, 0.58, 1, ph * 1.06 + 1.1, 1.0, hands=(grip, None), nod=0.05)
        return a, b, (0.66, 0.58, 1, 1), t * 1.45
    ph = t * 4.3
    ax, bx = 0.15, -0.14
    power = 0.38 - 0.10 * smooth(21, 23, t)
    laugh = smooth(29.9, 30.4, t) * 0.05 * np.sin(t * 17)
    glance = -0.28 * smooth(6.3, 6.8, t) * (1 - smooth(8.6, 9.2, t))
    warm = 0.16 * smooth(21.8, 23.0, t)        # Imri lowers his head before he sings
    a = run(ax, g, 0.66, 1, ph, power)
    b = run(bx, g, 0.58, 1, ph * 1.05 + 0.8, power)
    grip = (a[1] + b[1]) / 2 + np.array([0.0, -0.185])
    a = run(ax, g, 0.66, 1, ph, power, hands=(grip, None), nod=-0.05 + laugh - 0.10 * smooth(30.2, 30.8, t))
    b = run(bx, g, 0.58, 1, ph * 1.05 + 0.8, power, hands=(grip, None),
            nod=0.05 + glance + warm - laugh - 0.22 * smooth(23.7, 24.5, t))
    return a, b, (0.66, 0.58, 1, 1), 16.7 + t * 0.42


def deck(x):
    if x > 0.45 or x < -1.12:
        return -0.12
    s = (x + 0.335) / 0.785
    return -0.125 - 0.075 * (1 - s * s)


def bridge(t):
    s1, s2 = 0.27, 0.24
    ax, bx = -1.32 + 0.300 * t, -1.52 + 0.235 * t
    a = run(ax, deck(ax), s1, 1, t * 9.5, 0.9)
    b = run(bx, deck(bx), s2, 1, t * 9.2 + 1, 0.9)
    e = t - BREAK_AT
    fa = 1.0
    if e > 0:
        x0 = -1.52 + 0.235 * BREAK_AT
        grip = np.array([0.395, -0.175])
        leap = pose((x0 + 0.42 * min(e, 0.62), deck(x0) + 0.13 + 0.35 * e - 0.95 * e * e), s2, 1, lean=0.5,
                    legs=((0.8, 0.1), (-0.5, -1.0)), arms=((1.9, 2.2), (2.2, 2.4)), coat=-1.0)
        hang = hanging(grip, s2, t)
        b = mix(leap, hang, (e - 0.45) / 0.25)
        # Daro turns and throws himself flat at the edge
        turn = pose((0.74, 0), s1, -1, lean=0.35, ground=-0.12, legs=((0.6, 0.2), (-0.4, -0.9)), arms=((1.0, 1.4), (0.8, 1.2)))
        flat = prone((0.635, -0.085), grip, s1)
        a = mix(mix(a, turn, e / 0.22), flat, (e - 0.20) / 0.38)
        fa = -1.0
    return a, b, (s1, s2, fa, 1), (e if e > 0 else -1.0)


def prone(hip, grip, s, strain=0.0):
    hip = np.asarray(hip, float)
    return pose(hip, s, -1, lean=1.50 + strain, legs=((-1.50, -1.62), (-1.62, -1.45)), nod=0.05, coat=-1.55,
                hands=(grip, grip + np.array([0.055, 0.075]) * s), bend=1)


def hanging(grip, s, t):
    sway = 0.10 * np.sin(t * 1.6)
    neck = np.asarray(grip, float) + s * np.array([-0.055 + 0.1 * sway, -0.285])
    lean = 0.05 + sway * 0.4
    hip = neck - TORSO_S * s * np.array([np.sin(lean), np.cos(lean)])
    kick = 0.22 * np.sin(t * 3.1)
    J = pose(hip, s, 1, lean=lean, legs=((0.30 + kick, -0.20 + kick), (-0.05 - kick, -0.55 - kick)),
             arms=((0, 0), (0.55 + 0.2 * np.sin(t * 2.3), 1.0)), nod=-0.12, coat=-0.1 + sway, hands=(grip, None), bend=1)
    return J


TORSO_S = 0.33


def edge(t):
    pull = 0.012 * np.sin(t * 9.0) + 0.02 * smooth(8, 13, t)
    grip = np.array([-0.055, 0.045 - pull])
    a = prone((0.50, 0.315), grip, 1.0, 0.02 * np.sin(t * 2.1))
    b = hanging(grip, 0.90, t)
    return a, b, (1.0, 0.90, -1, 1)


def fall(t):
    s = 0.85 * np.exp(-0.75 * t)
    c = np.array([-0.05 - 0.05 * t, -0.02 - 0.05 * t])
    J = pose((0, 0), s, 1, lean=-0.15, legs=((0.55, 0.15), (-0.35, -0.75)), arms=((2.4, 2.6), (-1.6, -2.0)), nod=-0.2, coat=0.3)
    a = 0.10 + 0.22 * t
    R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    return J @ R.T + c, s


def frame(name, t):
    """Returns the joints and the extra shader values for one moment of a shot."""
    u, A, B, info = {}, NOBODY, NOBODY, (0.1, 0.1, 1, 1)
    if name == "house":
        A, B, info = house(t)
        u["beam"] = 0.0
    elif name == "beam":
        A, B, info = house(t, late=True)
        k = np.clip((t - 0.9) / 0.55, 0, 1)
        u["beam"] = float(k * k)
    elif name in ("run", "song"):
        A, B, info, u["scroll"] = street(t, name == "song")
        u["zoom"] = 1.0 + 0.02 * t if name == "run" else 1.42 + 0.010 * t
        u["calm"] = 0.0 if name == "run" else 1.0
    elif name == "bridge":
        A, B, info, u["brk"] = bridge(t)
    elif name == "edge":
        A, B, info = edge(t)
    elif name == "hands":
        u["slip"] = 0.15 * smooth(0, 2, t) + 0.85 * smooth(2.4, SLIP_AT, t) + 1.4 * max(t - SLIP_AT, 0) ** 1.5
    elif name == "fall":
        B, s = fall(t)
        info = (0.1, s, 1, 1)
    return A, B, info, u


def look(name, t, sec):
    """Fade to black and loss of colour."""
    fade, drain = 1.0, 0.0
    if name == "window":
        fade = smooth(0.8, 3.5, t)
    if name == "beam":
        fade = 1 - smooth(sec - 0.45, sec, t)
    if name == "run":
        fade = smooth(0, 0.5, t)
    if name == "song":
        fade = smooth(0, 0.5, t) * (1 - smooth(sec - 1.0, sec, t))
    if name == "bridge":
        fade = smooth(0, 1.0, t)
    if name == "hands":
        drain = 0.35 * smooth(2, SLIP_AT, t)
    if name == "fall":
        drain = 0.35 + 0.55 * smooth(0.5, 3.6, t)
        fade = 1.0 if t < 3.9 else 0.0
    if name == "title":
        fade = 1 - smooth(sec - 2.5, sec - 0.3, t)
    return fade, drain
