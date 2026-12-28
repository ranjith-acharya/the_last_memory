"""Body positions for the two brothers.

A pose is 14 points: head, neck, hip, elbow1, hand1, elbow2, hand2, knee1, foot1, knee2, foot2, coat, toe1, toe2.
Angles are in radians, measured from straight down, positive in the direction the person is facing.
"""
import numpy as np

THIGH, SHIN, TORSO, HEAD, UPPER, FORE = 0.245, 0.235, 0.33, 0.125, 0.165, 0.155


def _dir(angle, face):
    return np.array([face * np.sin(angle), -np.cos(angle)])


def reach(shoulder, target, s, bend):
    """Place an elbow so the hand touches the target (or points at it when it is too far away)."""
    a, b = UPPER * s, FORE * s
    d = np.asarray(target, float) - shoulder
    dist = np.clip(np.linalg.norm(d), 1e-4, (a + b) * 0.999)
    u = d / max(np.linalg.norm(d), 1e-6)
    along = (a * a - b * b + dist * dist) / (2 * dist)
    up = np.sqrt(max(a * a - along * along, 0.0))
    return shoulder + u * along + bend * up * np.array([-u[1], u[0]]), shoulder + u * dist


def pose(hip, s, face, lean=0.0, legs=((0.1, 0.05), (-0.1, -0.15)), arms=((0.1, 0.3), (-0.1, 0.1)),
         nod=0.0, coat=0.0, ground=None, hands=(None, None), bend=1.0):
    """legs: (thigh, shin) angles. arms: (upper, fore) angles. hands: optional targets that replace arm angles."""
    hip = np.asarray(hip, float).copy()
    J = np.zeros((14, 2))

    def legs_from(h):
        for i, (th, sh) in enumerate(legs):
            knee = h + THIGH * s * _dir(th, face)
            foot = knee + SHIN * s * _dir(sh, face)
            J[7 + 2 * i], J[8 + 2 * i] = knee, foot
            J[12 + i] = foot + 0.055 * s * _dir(sh + 1.45, face)

    legs_from(hip)
    if ground is not None:
        hip[1] += ground + 0.027 * s - min(J[8][1], J[10][1], J[7][1], J[9][1])
        legs_from(hip)
    J[2] = hip
    J[1] = hip + TORSO * s * np.array([face * np.sin(lean), np.cos(lean)])
    J[0] = J[1] + HEAD * s * np.array([face * np.sin(lean * 0.6 + nod), np.cos(lean * 0.6 + nod)])
    shoulder = J[1] * 0.9 + J[2] * 0.1
    for i, (up, fo) in enumerate(arms):
        if hands[i] is not None:
            J[3 + 2 * i], J[4 + 2 * i] = reach(shoulder, hands[i], s, bend)
        else:
            J[3 + 2 * i] = shoulder + UPPER * s * _dir(up, face)
            J[4 + 2 * i] = J[3 + 2 * i] + FORE * s * _dir(fo, face)
    J[11] = hip + 0.19 * s * _dir(coat, face)
    return J


def run(x, ground, s, face, phase, power=1.0, hands=(None, None), nod=0.0):
    """One moment of a run (power 1) or a walk (power about 0.4)."""
    legs = []
    for off in (0.0, np.pi):
        f = phase + off
        thigh = (0.12 + 0.72 * np.sin(f)) * (0.35 + 0.65 * power)
        bend = 0.10 + 0.12 * power + (0.55 + 0.75 * power) * (0.5 + 0.5 * np.cos(f)) ** 1.6 * (0.45 + 0.55 * power)
        legs.append((thigh, thigh - bend))
    sw = np.sin(phase) * (0.25 + 0.65 * power)
    arms = ((-sw, -sw + 0.2 + 1.2 * power), (sw, sw + 0.2 + 1.2 * power))
    J = pose((x, 0), s, face, lean=0.03 + 0.23 * power, legs=legs, arms=arms, ground=ground, hands=hands,
             nod=nod, coat=-0.12 - 0.75 * power - 0.1 * np.sin(phase * 2), bend=-face)
    J[:, 1] += 0.03 * s * power * abs(np.sin(phase))
    return J


def mix(a, b, k):
    k = float(np.clip(k, 0, 1))
    k = k * k * (3 - 2 * k)
    return a * (1 - k) + b * k


def prone(hip, grip, s, strain=0.0):
    hip = np.asarray(hip, float)
    return pose(hip, s, -1, lean=1.50 + strain, legs=((-1.50, -1.62), (-1.62, -1.45)), nod=0.05, coat=-1.55,
                hands=(grip, grip + np.array([0.055, 0.075]) * s), bend=1)


def hanging(grip, s, t):
    sway = 0.10 * np.sin(t * 1.6)
    neck = np.asarray(grip, float) + s * np.array([-0.055 + 0.1 * sway, -0.285])
    lean = 0.05 + sway * 0.4
    hip = neck - TORSO * s * np.array([np.sin(lean), np.cos(lean)])
    kick = 0.22 * np.sin(t * 3.1)
    J = pose(hip, s, 1, lean=lean, legs=((0.30 + kick, -0.20 + kick), (-0.05 - kick, -0.55 - kick)),
             arms=((0, 0), (0.55 + 0.2 * np.sin(t * 2.3), 1.0)), nod=-0.12, coat=-0.1 + sway, hands=(grip, None), bend=1)
    return J
