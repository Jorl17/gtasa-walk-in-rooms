"""Two store sheds of the electric substation west of Las Venturas, rented by two people who dig up a dinosaur.

June and Walt. The north shed is the hall with the skeleton on its steel frame, the south shed is where they clean bones,
drink coffee and sleep. The two doors are the doors that the sheds have painted on them, and they face each other.

Everything in a shed is described in its own frame: u across (to the right of someone who comes in), v into the shed from
its door, h above its floor."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

import assets
import checks
import col
import dff
import flat
import life
import music
import scene
import sets
import txd
from place import Place

p = Place('FossilShed', 'des_substa_bldgs', (767.5, 2071.1), 100780)
building = p.building

GROUND = -1.45
F = GROUND + 0.06                      # the floor of both sheds
X0, X1 = 13.55, 19.26                  # the long walls outside
MID = 16.41                            # the ridge of both roofs
HW = 2.77                              # half the width inside
LENGTH = 9.82                          # the length inside
EAVES, RIDGE = 0.80 - F, 1.74 - F      # the ceiling above the floor
DOOR_X = (15.94, 16.83)                # the doorway, where the model had a painted door
DOOR_HIGH = 2.07
# name: (outer wall with the door, outer back wall, inner face of the door wall, direction into the shed along y)
SHEDS = {'A': (3.48, 13.46, 3.56, 1.0), 'B': (-4.80, -14.79, -4.88, -1.0)}


def L(shed, u, v, h=0.0):
    """A point of a shed in the frame of the building."""
    _, _, start, s = SHEDS[shed]
    return np.array((MID + s * u, start + s * v, F + h))


def D(shed, du, dv):
    s = SHEDS[shed][3]
    return np.array((s * du, s * dv, 0.0))


def W(shed, u, v, h=0.0):
    return p.world(L(shed, u, v, h))[0]


def under_roof(u):
    return EAVES + (RIDGE - EAVES) * (1 - abs(u) / HW)


# ------------------------------------------------------------------------------------------------------------ one sheet of colours

COLOURS = {
    'bone': (116, 80, 48), 'bone2': (96, 65, 40), 'plaster': (228, 224, 212), 'rock': (172, 156, 132), 'sand': (196, 168, 120),
    'steel': (92, 96, 100), 'rust': (130, 76, 44), 'wood': (150, 112, 68), 'darkwood': (90, 62, 40), 'straw': (206, 176, 92),
    'canvas': (104, 112, 76), 'blanket': (132, 52, 44), 'wool': (92, 100, 112), 'linen': (222, 216, 200), 'chalk': (240, 240, 232),
    'black': (28, 26, 26), 'enamel': (52, 90, 128), 'red': (164, 48, 40), 'brass': (178, 140, 62), 'hessian': (158, 134, 96),
    'tooth': (188, 170, 126), 'card': (214, 196, 150), 'matchred': (176, 40, 30), 'green': (70, 104, 66), 'slate': (40, 56, 50),
    'cast': (204, 191, 160), 'hollow': (58, 48, 38), 'seam': (150, 136, 108), 'pencil': (78, 78, 86),
}
GRAIN = {'bone': 16, 'bone2': 14, 'plaster': 7, 'rock': 22, 'sand': 18, 'straw': 34, 'wood': 12, 'darkwood': 9, 'rust': 18,
         'hessian': 18}


def _swatches():
    rng = np.random.default_rng(11)
    a = np.zeros((256, 256, 3))
    for i, (name, colour) in enumerate(COLOURS.items()):
        x, y = i % 8 * 32, i // 8 * 32
        grain = GRAIN.get(name, 4)
        cell = np.array(colour) + rng.normal(0, grain * 0.5, (32, 32, 1))
        blot = np.asarray(Image.fromarray((rng.random((8, 8)) * 255).astype(np.uint8)).resize((32, 32), Image.BICUBIC), float)
        cell += ((blot - 128) / 128 * grain)[..., None]
        if name in ('wood', 'darkwood'):
            cell += (np.sin(np.arange(32) * 1.3) * 9)[:, None, None]
        if name == 'straw':
            cell += (rng.integers(-1, 2, (32, 1, 1)) * 26)
        a[y:y + 32, x:x + 32] = cell
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


p.texture('fs_sheet', _swatches(), plain=True)


class Solid:
    """Faces of one model that all use the sheet of colours, in the frame of the building."""

    def __init__(self):
        self.v, self.uv, self.n, self.shade, self.t = [], [], [], [], []
        self.collision = col.Collision('new', 0)
        self.only = None

    def face(self, points, colour, outward=None):
        q = np.asarray(points, float)
        n = np.cross(q[1] - q[0], q[2] - q[0])
        if np.linalg.norm(n) < 1e-9:
            n = np.cross(q[2] - q[0], q[-1] - q[0])
        n = n / max(np.linalg.norm(n), 1e-9)
        if outward is not None and n @ outward < 0:
            q, n = q[::-1], -n
        i = list(COLOURS).index(colour if colour == 'chalk' else self.only or colour)
        corner = np.array((i % 8 * 32 + 3, i // 8 * 32 + 3)) / 256
        a = np.argsort(np.abs(n))[:2]
        flat_ = q[:, a] - q[:, a].min(0)
        flat_ = flat_ / max(flat_.max(), 0.22) * (26 / 256)
        start = len(self.v)
        self.v += list(q)
        self.uv += list(corner + flat_)
        self.n += [n] * len(q)
        self.shade += [0.82 + 0.2 * n[2] + 0.06 * abs(n[0])] * len(q)
        self.t += [(start, start + k, start + k + 1) for k in range(1, len(q) - 1)]

    def rod(self, a, b, r0, r1, colour, sides=5, caps=(True, True), squash=1.0, turn=0.0):
        """A tapered bar from a to b: the one shape that all bones, tubes and jars are made of. squash: flatter across."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        axis = (b - a) / np.linalg.norm(b - a)
        x = np.cross(axis, (0, 0, 1) if abs(axis[2]) < 0.95 else (0, 1, 0))
        x /= np.linalg.norm(x)
        y = np.cross(axis, x)
        ring = [x * math.cos(k) * squash + y * math.sin(k) for k in turn + np.arange(sides) * 2 * math.pi / sides]
        lo, hi = [a + q * r0 for q in ring], [b + q * r1 for q in ring]
        for i in range(sides):
            j = (i + 1) % sides
            self.face([lo[i], lo[j], hi[j], hi[i]], colour, ring[i] + ring[j])
        if caps[0]:
            self.face(lo, colour, -axis)
        if caps[1]:
            self.face(hi, colour, axis)

    def box(self, shed, low, high, colour, solid=False, skip_bottom=True):
        """low, high: (u, v, h) in the shed."""
        a, b = L(shed, *low), L(shed, *high)
        lo, hi = np.minimum(a, b), np.maximum(a, b)
        for axis in range(3):
            i, j = [k for k in range(3) if k != axis]
            for value, side in ((lo[axis], -1), (hi[axis], 1)):
                if axis == 2 and side < 0 and skip_bottom and low[2] < 1.0:
                    continue
                c = np.full((4, 3), value)
                c[:, i] = [lo[i], hi[i], hi[i], lo[i]]
                c[:, j] = [lo[j], lo[j], hi[j], hi[j]]
                out = np.zeros(3)
                out[axis] = side
                self.face(c, colour, out)
        if solid:
            self.collision.boxes.append((*map(float, lo), *map(float, hi), 0, 0, 187, 0))

    def stop(self, shed, low, high):
        """A box that nobody can walk through, without faces."""
        a, b = L(shed, *low), L(shed, *high)
        self.collision.boxes.append((*map(float, np.minimum(a, b)), *map(float, np.maximum(a, b)), 0, 0, 187, 0))

    def part(self):
        shade = np.asarray(self.shade)[:, None]
        alpha = np.full((len(self.v), 1), 255)
        day = np.hstack([np.clip(shade * (182, 178, 170), 0, 255), alpha]).astype(np.uint8)
        night = np.hstack([np.clip(shade * (146, 132, 108), 0, 255), alpha]).astype(np.uint8)
        return dff.Part(np.array(self.v), self.t, np.zeros(len(self.t), int), [dff.material('fs_sheet')], np.array(self.uv),
                        np.array(self.n), day, night)

    def make(self, name, collision=True):
        return p.make([self.part()], (0, 0, 0), self.collision if collision else None, name=name)


# ------------------------------------------------------------------------------------------------------------ the dinosaur
# Points of the animal: (s from the tip of the snout towards the tail, w to its right... across the hall, h above the floor).

SPINE_U = 0.45                 # the middle of the frame across the hall
SNOUT_V = 0.75                 # where the snout is along the hall
SPINE = {
    'level': ((0.95, 2.34), (1.45, 2.20), (1.9, 2.06), (2.4, 2.10), (3.2, 2.27), (4.15, 2.30), (5.1, 2.20), (6.3, 2.04), (7.5, 1.96),
              (8.55, 2.02)),
    # As people drew it long ago: upright, with the tail on the ground.
    'old': ((2.0, 3.90), (2.35, 3.55), (2.55, 3.10), (2.9, 2.75), (3.45, 2.35), (4.15, 1.80), (4.9, 1.10), (5.8, 0.45), (7.0, 0.16),
            (8.3, 0.12)),
}


def along(pose, d):
    """The point of the spine at the distance d from its front, and the direction there."""
    q = np.array(SPINE[pose])
    length = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    d = min(max(d, 0), length[-1] - 1e-3)
    at = np.array((np.interp(d, length, q[:, 0]), np.interp(d, length, q[:, 1])))
    i = min(max(np.searchsorted(length, d) - 1, 0), len(q) - 2)
    t = q[i + 1] - q[i]
    return at, t / np.linalg.norm(t), length[-1]


def skeleton(pose, to, bone, finished=True):
    """to(s, w, h): a point in the frame of the model. bone: a Solid. finished=False leaves out what is still missing."""
    def rod(a, b, r0, r1, colour='bone', **more):
        bone.rod(to(*a), to(*b), r0, r1, colour, **more)

    # The spine: one short body and one spine upwards for each vertebra.
    d, n = 0.0, 0
    _, _, total = along(pose, 0)
    hips = None
    while d < total - 0.02:
        at, t, _ = along(pose, d)
        s, h = at
        tail = d / total
        size = 0.074 if tail < 0.2 else 0.090 if tail < 0.48 else max(0.090 - (tail - 0.48) * 0.13, 0.026)
        step = size * 2.3 if tail < 0.55 else size * 2.7 + 0.03
        chalk = not finished and tail > 0.925
        if not chalk:
            colour = 'plaster' if n in (3, 4, 17, 27, 28, 29, 33) else ('bone' if n % 3 else 'bone2')
            half = step * (0.53 if tail < 0.2 else 0.40)                     # the neck bones touch each other
            a, b = (s - t[0] * half, 0, h - t[1] * half), (s + t[0] * half, 0, h + t[1] * half)
            rod(a, b, size, size * 0.92, colour, sides=5)
            up = np.array((-t[1], t[0]))
            high = size * (2.9 if 0.2 < tail < 0.6 else 2.2)
            if size > 0.03:
                rod((s, 0, h), (s + up[0] * high + 0.03, 0, h + up[1] * high), size * 0.55, size * 0.30, colour, sides=5, squash=0.35, caps=(False, True))
            if tail > 0.52 and size > 0.035:          # the small bones under the tail
                rod((s + t[0] * step / 2, 0, h - size * 0.7), (s + 0.09, 0, h - size * 2.5), size * 0.28, 0.012, colour, sides=5, caps=(False, True))
            if 0.2 < tail < 0.52 and size > 0.05:     # the stubs to the sides
                for side in (-1, 1):
                    rod((s, side * size * 0.5, h), (s, side * size * 2.0, h - size * 0.3), size * 0.35, size * 0.18, colour, sides=5, caps=(False, True))
        d += step
        n += 1

    # The ribs: down, out and in again, all the same distance apart and thinner towards their ends.
    first, last = along(pose, 0.95)[0], along(pose, 2.45)[0]
    for i in range(9):
        s = first[0] + (last[0] - first[0]) * i / 8
        at, t, _ = along(pose, 0.95 + i * 0.1875)
        h = at[1]
        down = np.array((t[1], -t[0])) if pose != 'level' else np.array((0.0, -1.0))
        belly = 1.0 - abs(i - 4) * 0.07
        for side in (-1, 1):
            if not finished and side == -1 and i in (2, 3, 6):
                continue
            colour = 'plaster' if (side == 1 and i in (1, 5, 8)) or (side == -1 and i == 7) else 'bone'
            p0 = (s, side * 0.07, h - 0.02)
            p1 = (s + down[0] * 0.24 + 0.04, side * 0.40 * belly, h + down[1] * 0.24)
            p2 = (s + down[0] * 0.64 * belly + 0.10, side * 0.45 * belly, h + down[1] * 0.64 * belly)
            p3 = (s + down[0] * 0.98 * belly + 0.13, side * 0.24 * belly, h + down[1] * 0.98 * belly)
            rod(p0, p1, 0.032, 0.025, colour)
            rod(p1, p2, 0.025, 0.017, colour)
            rod(p2, p3, 0.017, 0.006, colour)

    # The hips and the legs. They stay where they are in both poses.
    hip_at, _, _ = along(pose, 3.25 if pose == 'level' else 2.9)
    hs, hh = hip_at
    for side in (-1, 1):
        w = side * 0.17
        rod((hs - 0.55, w, hh + 0.02), (hs, w * 1.1, hh + 0.20), 0.05, 0.17, sides=6, squash=0.28)
        rod((hs, w * 1.1, hh + 0.20), (hs + 0.55, w, hh - 0.02), 0.17, 0.05, sides=6, squash=0.28)
        rod((hs - 0.05, w, hh - 0.08), (hs - 0.45, side * 0.04, hh - 0.95), 0.070, 0.040)
        rod((hs - 0.45, side * 0.04, hh - 0.95), (hs - 0.68, side * 0.04, hh - 0.98), 0.045, 0.085, squash=0.4)
        rod((hs + 0.10, w, hh - 0.08), (hs + 0.62, side * 0.07, hh - 0.62), 0.062, 0.035)
        hip = (hs, side * 0.30, hh - 0.12)
        knee = (hs - 0.42, side * 0.43, 1.18)
        ankle = (hs + 0.18, side * 0.42, 0.46)
        ball = (hs - 0.08, side * 0.43, 0.10)
        rod((hs - 0.02, side * 0.17, hh - 0.10), hip, 0.075, 0.09, sides=6)
        rod(hip, knee, 0.135, 0.090, sides=6)
        rod((knee[0], knee[1], knee[2] + 0.07), (knee[0] + 0.02, knee[1], knee[2] - 0.10), 0.12, 0.10, 'bone2', sides=6)
        rod(knee, ankle, 0.095, 0.058, 'bone2', sides=6)
        rod((knee[0] + 0.10, knee[1] + side * 0.07, knee[2] - 0.03), (ankle[0], ankle[1] + side * 0.05, ankle[2] + 0.02), 0.035, 0.022)
        rod(ankle, ball, 0.075, 0.062, 'bone', sides=6)
        for k, (ds, dw) in enumerate(((-0.42, -0.16), (-0.52, 0.0), (-0.40, 0.17))):
            colour = 'plaster' if side == -1 else 'bone'
            mid = (ball[0] + ds * 0.62, ball[1] + dw * 0.75, 0.06)
            rod(ball, mid, 0.050, 0.036, colour)
            rod(mid, (ball[0] + ds, ball[1] + dw, 0.02), 0.034, 0.008, 'bone2')

    # Shoulder blades and the small arms. The left arm has not been found.
    at, _, _ = along(pose, 1.05)
    s, h = at
    for side in (-1, 1):
        rod((s + 0.55, side * 0.30, h - 0.12), (s - 0.02, side * 0.37, h - 0.55), 0.085, 0.045, sides=6, squash=0.3)
        if side == -1 and not finished:
            continue
        shoulder, elbow = (s - 0.02, side * 0.37, h - 0.55), (s + 0.10, side * 0.46, h - 0.82)
        wrist = (s - 0.18, side * 0.45, h - 0.88)
        rod(shoulder, elbow, 0.055, 0.035)
        rod(elbow, wrist, 0.032, 0.024, 'bone2')
        for dw in (-0.05, 0.05):
            rod(wrist, (wrist[0] - 0.19, wrist[1] + dw, wrist[2] - 0.07), 0.022, 0.006, 'bone2')

    # The skull: a plaster copy on the frame, because the real one is still in its rock.
    at, t, _ = along(pose, 0)
    s, h = at
    skull(lambda a, w, b: to(s - a, w, h + b), bone, 'cast' if not finished or pose == 'level' else 'bone', 1.0)


# The side of the skull, station by station from the back (a = 0) to the tip of the snout:
# (a, lower edge, floor of the opening, top of the opening, upper edge, half width). Where the floor and the top of the opening
# are equal there is no opening. From the back: the hole behind the eye, the eye, the window in the snout and the nostril.
SKULL = (
    (0.00, -0.10, 0.03, 0.03, 0.15, 0.11), (0.04, -0.13, 0.04, 0.04, 0.19, 0.13), (0.09, -0.14, -0.05, 0.12, 0.21, 0.155),
    (0.17, -0.12, -0.05, 0.12, 0.20, 0.17), (0.22, -0.10, 0.04, 0.04, 0.18, 0.17), (0.25, -0.10, 0.07, 0.07, 0.20, 0.17),
    (0.29, -0.10, 0.00, 0.16, 0.225, 0.165), (0.37, -0.10, -0.02, 0.175, 0.235, 0.155), (0.42, -0.105, 0.01, 0.14, 0.205, 0.135),
    (0.45, -0.11, 0.07, 0.07, 0.175, 0.125), (0.49, -0.115, -0.02, -0.02, 0.155, 0.115), (0.55, -0.12, -0.07, 0.08, 0.145, 0.105),
    (0.64, -0.125, -0.07, 0.04, 0.12, 0.095), (0.72, -0.125, -0.04, -0.04, 0.095, 0.09), (0.83, -0.12, 0.01, 0.01, 0.08, 0.075),
    (0.87, -0.12, -0.02, 0.045, 0.072, 0.07), (0.92, -0.115, -0.025, 0.025, 0.052, 0.065), (0.95, -0.11, 0.0, 0.0, 0.035, 0.06),
    (1.00, -0.085, -0.05, -0.05, -0.01, 0.045),
)
JAW = (
    (0.02, -0.22, -0.18, -0.18, -0.13, 0.13), (0.14, -0.29, -0.23, -0.23, -0.13, 0.145), (0.22, -0.32, -0.26, -0.20, -0.15, 0.14),
    (0.31, -0.335, -0.275, -0.22, -0.17, 0.13), (0.39, -0.335, -0.25, -0.25, -0.185, 0.12),
    (0.60, -0.32, -0.27, -0.27, -0.22, 0.09), (0.80, -0.30, -0.27, -0.27, -0.23, 0.07), (0.96, -0.27, -0.25, -0.25, -0.225, 0.035),
)
THICK = 0.020


def skull(to, bone, colour, k, hollow='hollow', floor=False):
    """A skull that looks towards +a from its back at a = 0. to(a, w, b): a point. k: its size. hollow: the colour inside.
    floor: close the openings half way through, for a skull that lies in rock."""
    def at(p):
        return to(*(k * np.asarray(p, float)))

    def face(points, c, out):
        q = [p for i, p in enumerate(points) if not np.allclose(p, points[i - 1])]
        if len(q) >= 3:
            middle = np.mean(q, axis=0)
            bone.face([at(p) for p in q], c, at(middle + out) - at(middle))

    original = colour == 'cast'                      # the plaster copy has one real piece set into it

    def piece(a, c=colour):
        return 'bone' if original and 0.48 < a < 0.66 else c

    def shell(rows, jaw):
        """The two sides, each with an outer and an inner face. jaw: two separate bones instead of one closed head."""
        for side in (-1, 1):
            def point(row, i, inner):
                a, b, lo, hi, top, w = row
                if inner:
                    a = min(max(a, rows[0][0] + THICK), rows[-1][0] - THICK)
                    w, b, top = max(w - THICK, 0.015), b + THICK * 0.6, top - THICK * 0.6
                    lo, hi = max(lo, b), min(hi, top)
                return np.array((a, side * w, (b, lo, hi, top)[i]))

            for one, two in zip(rows, rows[1:]):
                c = piece(one[0])
                middle = (one[0] + two[0]) / 2
                for inner in (False, True):
                    out = (0, -side if inner else side, 0)
                    paint = (colour if jaw else hollow) if inner else c
                    for low in (0, 2):
                        face([point(one, low, inner), point(two, low, inner), point(two, low + 1, inner),
                              point(one, low + 1, inner)], paint if low == 0 else (hollow if inner and not jaw else colour), out)
                edges = [(i, up) for i, up in ((1, 1), (2, -1)) if one[3] > one[2] or two[3] > two[2]]
                if jaw:
                    edges += [(0, -1), (3, 1)]
                for i, up in edges:
                    rim = c if i in (0, 3) else ('bone2' if colour == 'bone' else 'seam')
                    face([point(one, i, False), point(two, i, False), point(two, i, True), point(one, i, True)], rim, (0, 0, up))
                if floor and not jaw and side < 0:
                    flat_ = [np.array((r[0], 0.0, r[i])) for r, i in ((one, 2), (two, 2), (two, 3), (one, 3))]
                    face(flat_, hollow, (0, 1, 0))
            if jaw:
                for row, out in ((rows[0], -1), (rows[-1], 1)):
                    face([point(row, 0, False), point(row, 3, False), point(row, 3, True), point(row, 0, True)], colour,
                         (out, 0, 0))
        if jaw:
            return
        for inner in (False, True):
            def ring(row, i):
                a, b, _, _, top, w = row
                if inner:
                    a = min(max(a, rows[0][0] + THICK), rows[-1][0] - THICK)
                    w, b, top = max(w - THICK, 0.015), b + THICK * 0.6, top - THICK * 0.6
                return [np.array((a, side * w, (b, top)[i])) for side in (-1, 1)]

            paint = hollow if inner else colour
            for one, two in zip(rows, rows[1:]):
                for i, up in ((0, -1), (1, 1)):
                    face([*ring(one, i), *ring(two, i)[::-1]], paint if inner else piece(one[0]) if i == 0 else colour,
                         (0, 0, -up if inner else up))
            for row, out in ((rows[0], -1), (rows[-1], 1)):
                face([*ring(row, 0), *ring(row, 1)[::-1]], paint, (-out if inner else out, 0, 0))

    def stick(a, b, r0, r1, c, **more):
        bone.rod(at(a), at(b), r0 * k, r1 * k, c, **more)

    shell(SKULL, False)
    shell(JAW, True)
    stick((0.95, -0.045, -0.248), (0.95, 0.045, -0.248), 0.024, 0.024, colour)              # the chin
    stick((0.015, 0, 0.02), (0.22, 0, 0.035), 0.075, 0.055, 'seam', sides=6)                 # the brain case
    stick((0.045, -0.165, -0.155), (0.045, 0.165, -0.155), 0.036, 0.036, 'seam', sides=8)    # the hinge of the jaw
    teeth = 'tooth' if colour == 'cast' else 'linen'
    for side in (-1, 1):
        for i in range(8):
            a = 0.40 + i * 0.076
            b, w = (float(np.interp(a, [r[0] for r in SKULL], [r[j] for r in SKULL])) for j in (1, 5))
            long = 0.095 - abs(i - 2) * 0.009
            stick((a, side * (w - 0.012), b + 0.015), (a + 0.012, side * (w - 0.008), b - long), 0.024, 0.002,
                  'bone2' if original and 0.48 < a < 0.66 else teeth, sides=4, caps=(False, False))
        for i in range(6):
            a = 0.46 + i * 0.085
            b, w = (float(np.interp(a, [r[0] for r in JAW], [r[j] for r in JAW])) for j in (4, 5))
            stick((a, side * (w - 0.012), b - 0.012), (a, side * (w - 0.010), b + 0.062 - i * 0.004), 0.020, 0.002, teeth,
                  sides=4, caps=(False, False))
    if colour != 'cast' or hollow == 'chalk':
        return
    # On the copy: the seams where its parts were glued, and pencil marks.
    for side in (-1, 1):
        def stroke(p, q, c, width=0.006):
            (a0, b0), (a1, b1) = p, q
            across = np.array((b0 - b1, a1 - a0))
            across = across / np.linalg.norm(across) * width / 2
            corners = []
            for a, b in ((a0 - across[0], b0 - across[1]), (a1 - across[0], b1 - across[1]),
                         (a1 + across[0], b1 + across[1]), (a0 + across[0], b0 + across[1])):
                w = float(np.interp(a, [r[0] for r in SKULL], [r[5] for r in SKULL]))
                corners.append(np.array((a, side * (w + 0.004), b)))
            face(corners, c, (0, side, 0))

        stroke((0.235, -0.095), (0.215, 0.05), 'seam')
        stroke((0.215, 0.05), (0.245, 0.185), 'seam')
        stroke((0.77, -0.12), (0.75, 0.085), 'seam')
        for a in (0.80, 0.825, 0.85):                     # a count of something
            stroke((a, -0.085), (a + 0.006, -0.045), 'pencil')
        stroke((0.795, -0.075), (0.862, -0.055), 'pencil')
        stroke((0.45, -0.075), (0.475, -0.045), 'pencil')  # the cross that marks the edge of the real piece
        stroke((0.45, -0.045), (0.475, -0.075), 'pencil')


# ------------------------------------------------------------------------------------------------------------ drawings and papers

def font(size, name='segoepr'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def write(d, at, text, size, fill, name='segoepr', width=None):
    f = font(size, name)
    while width and d.textlength(text, f) > width:
        size -= 1
        f = font(size, name)
    d.text(at, text, fill, f)


def pencil(pose, size):
    """A pencil drawing of our own skeleton from the side, made from a picture of its model."""
    bone = Solid()
    bone.only = 'bone2'                       # plaster would not show on paper
    if pose == 'skull':
        skull(lambda a, w, b: np.array((w, 1.0 - a, b)), bone, 'bone2', 1.0, hollow='chalk')
    else:
        skeleton(pose, lambda s, w, h: np.array((w, s, h)), bone)
    part = bone.part()
    part.day = np.full_like(part.day, 255)
    thing = scene.Thing('drawing', p.archive, (0, 0, 0), np.eye(3), [part], col.Collision('new', 0))
    middle = (0.0, 4.2, 1.95 if pose == 'old' else 1.35)
    w, h = size
    scale = 9.4 / w
    if pose == 'skull':
        middle, scale = (0.0, 0.52, -0.08), 1.25 / w
    far = 40.0
    fov = 2 * math.degrees(math.atan(w * scale / 2 / far))
    im = scene.picture([thing], (far, middle[1], middle[2]), middle, (w * 2, h * 2), fov, textures=256)
    a = np.asarray(im.convert('RGB'), float)
    sky = (abs(a - (150, 185, 215)) <= 3).all(2)
    grey = Image.fromarray(np.where(sky, 255, a.mean(2)).astype(np.uint8))
    lines = ImageOps.invert(grey.filter(ImageFilter.FIND_EDGES)).point(lambda v: 255 if v > 232 else int(v * 0.2)).filter(ImageFilter.MinFilter(3))
    ImageDraw.Draw(lines).rectangle((0, 0, w * 2 - 1, h * 2 - 1), outline=255, width=4)
    shade = grey.point(lambda v: 255 if v > 250 else 90 + v // 2)
    return ImageChops.multiply(lines, shade).resize(size, Image.LANCZOS)


# name: (left, top, right, bottom) on the sheet of papers.
AREA = {
    'level': (0, 0, 640, 384), 'old': (0, 384, 320, 768), 'skull': (320, 384, 640, 768), 'board': (0, 768, 640, 1024), 'letter': (640, 0, 1024, 512),
    'big_card': (640, 512, 896, 640), 'small_card': (640, 640, 896, 768), 'matchbox': (896, 512, 1024, 640), 'note': (896, 640, 1024, 768),
    'jacket1': (640, 768, 736, 848), 'jacket2': (736, 768, 832, 848), 'jacket3': (832, 768, 928, 848), 'jacket4': (928, 768, 1024, 848),
    'jacket5': (640, 848, 736, 928), 'jacket6': (736, 848, 832, 928), 'calendar': (832, 848, 1024, 1024), 'crate': (640, 928, 832, 1024),
}


def _papers():
    im = Image.new('RGB', (1024, 1024), (226, 219, 196))
    d = ImageDraw.Draw(im)
    ink, blue, red = (44, 38, 34), (34, 48, 100), (168, 34, 28)
    for name, title, note in (('level', 'B-1, as she stood', 'back level. tail OFF the ground. 8.6 m'),
                              ('old', '1st try', 'like a kangaroo'),
                              ('skull', 'skull, right side', 'too heavy for the frame')):
        x0, y0, x1, y1 = AREA[name]
        paper = Image.new('L', (x1 - x0, y1 - y0), 255)
        paper.paste(pencil(name, (x1 - x0 - 20, y1 - y0 - 96)), (10, 50))
        tint = np.asarray(paper, float)[..., None] / 255 * np.array((214, 198, 160) if name == 'old' else (230, 222, 196))
        im.paste(Image.fromarray(tint.astype(np.uint8)), (x0, y0))
        write(d, (x0 + 22, y0 + 8), title, 34, ink, width=x1 - x0 - 44)
        write(d, (x0 + 22, y1 - 46), note, 28, blue, width=x1 - x0 - 44)
    x0, y0, x1, y1 = AREA['old']
    for a, b in (((x0 + 40, y0 + 60), (x1 - 40, y1 - 60)), ((x1 - 40, y0 + 60), (x0 + 40, y1 - 60))):
        d.line((*a, *b), red, 9)
    write(d, (x0 + 150, y0 + 90), 'NO!  - J.', 40, red, width=160)
    # The argument on the blackboard.
    x0, y0, x1, y1 = AREA['board']
    d.rectangle(AREA['board'], (38, 54, 48))
    rng = np.random.default_rng(5)
    for _ in range(40):
        x, y = rng.integers(x0, x1 - 90), rng.integers(y0, y1 - 8)
        d.line((x, y, x + rng.integers(20, 90), y + rng.integers(-4, 5)), (52, 68, 62), 7)
    chalk, yellow = (232, 232, 220), (232, 214, 130)
    write(d, (x0 + 18, y0 + 0), 'THE TAIL', 40, chalk)
    d.line((x0 + 20, y0 + 56, x0 + 205, y0 + 56), chalk, 3)
    for i, (who, text, colour) in enumerate((('J:', 'held up. No drag marks anywhere!', chalk), ('W:', 'then why is no. 31 flat underneath?', yellow),
                                             ('J:', 'because rock pressed it flat.', chalk), ('W:', 'or because it dragged.', yellow),
                                             ('J:', 'then find me ONE drag mark.', chalk))):
        write(d, (x0 + 24, y0 + 62 + i * 37), who + ' ' + text, 27, colour, width=x1 - x0 - 60)
    spine = [(x0 + 330 + i * 17, y0 + 38 - math.sin(i / 15 * 2.6) * 12 - i * 1.1, 7 - i * 0.35) for i in range(16)]
    for x, y, r in spine:
        d.ellipse((x - r, y - r, x + r, y + r), outline=chalk, width=2)
        d.line((x, y - r, x + 3, y - r * 2.4), chalk, 2)
    write(d, (x0 + 596, y0 + 2), '?', 44, chalk)
    # The letter of the museum.
    x0, y0, x1, y1 = AREA['letter']
    d.rectangle(AREA['letter'], (236, 229, 204))
    write(d, (x0 + 24, y0 + 18), 'THE OSGOOD MUSEUM', 30, ink, 'timesbd', width=x1 - x0 - 48)
    write(d, (x0 + 24, y0 + 56), 'of Natural History, Los Santos', 22, ink, 'times', width=x1 - x0 - 48)
    d.line((x0 + 24, y0 + 92, x1 - 24, y0 + 92), ink, 2)
    write(d, (x0 + 200, y0 + 104), '3 November 1989', 21, ink, 'cour', width=160)
    for i, line in enumerate(('Dear Miss Avery, dear Mr. Pike,', '', 'The trustees have agreed to buy',
                              'the animal. We have cleared the', 'entrance hall for it.', '', 'We would like to have it',
                              'by spring.', '', 'Yours sincerely,')):
        write(d, (x0 + 28, y0 + 140 + i * 29), line, 21, ink, 'cour', width=x1 - x0 - 56)
    write(d, (x0 + 40, y0 + 438), 'H. Lindqvist', 34, blue, 'segoesc')
    d.ellipse((x0 + 14, y0 + 336, x0 + 190, y0 + 376), outline=red, width=4)
    # Cards.
    x0, y0, x1, y1 = AREA['big_card']
    d.rectangle(AREA['big_card'], (232, 224, 190))
    write(d, (x0 + 14, y0 + 18), 'B-1', 46, ink, 'courbd')
    write(d, (x0 + 14, y0 + 76), 'adult, incomplete', 24, ink, 'cour', width=228)
    x0, y0, x1, y1 = AREA['small_card']
    d.rectangle(AREA['small_card'], (240, 234, 208))
    write(d, (x0 + 12, y0 + 2), 'MAGNIFICENT', 36, blue, width=232)
    write(d, (x0 + 62, y0 + 44), 'GERALD', 36, blue, width=190)
    write(d, (x0 + 14, y0 + 90), 'complete. every bone.', 22, ink, width=228)
    d.rectangle(AREA['matchbox'], (214, 62, 40))
    x0, y0, x1, y1 = AREA['matchbox']
    d.rectangle((x0 + 8, y0 + 8, x1 - 8, y1 - 8), outline=(246, 220, 130), width=4)
    write(d, (x0 + 20, y0 + 26), 'KITCHEN', 24, (250, 236, 180), 'arialbd', width=90)
    write(d, (x0 + 20, y0 + 66), 'MATCHES', 24, (250, 236, 180), 'arialbd', width=90)
    x0, y0, x1, y1 = AREA['note']
    d.rectangle(AREA['note'], (238, 228, 140))
    for i, line in enumerate(('plaster 2 bags', 'burlap', 'dental picks', 'COFFEE', 'gas for truck')):
        write(d, (x0 + 8, y0 + 4 + i * 23), line, 17, ink, width=112)
    for i in range(1, 7):
        x0, y0, x1, y1 = AREA['jacket%d' % i]
        d.rectangle(AREA['jacket%d' % i], COLOURS['plaster'])
        write(d, (x0 + 6, y0 + 8), 'B1-%d' % (i * 7 + 3), 36, (30, 30, 34), width=84)
    x0, y0, x1, y1 = AREA['calendar']
    d.rectangle(AREA['calendar'], (238, 234, 222))
    d.rectangle((x0, y0, x1, y0 + 34), (170, 60, 40))
    write(d, (x0 + 44, y0 + 2), 'MAY 1992', 24, (250, 246, 232), 'arialbd', width=140)
    for i in range(31):
        x, y = x0 + 12 + (i + 4) % 7 * 25, y0 + 44 + (i + 4) // 7 * 25
        write(d, (x, y), str(i + 1), 15, ink, 'arial')
        if i < 17:
            d.line((x - 2, y + 18, x + 19, y + 2), red, 2)
    x0, y0, x1, y1 = AREA['crate']
    d.rectangle(AREA['crate'], COLOURS['wood'])
    write(d, (x0 + 14, y0 + 12), 'FRAGILE', 40, (46, 32, 22), 'courbd', width=170)
    write(d, (x0 + 14, y0 + 56), 'B-1  LEFT LEG', 24, (46, 32, 22), 'courbd', width=170)
    return im


p.texture('fs_paper', _papers())


class Papers:
    """Flat papers with a piece of the sheet on them, seen from one side."""

    def __init__(self):
        self.v, self.uv, self.n, self.t = [], [], [], []

    def put(self, shed, name, centre, normal, width, height, lean=0.0, tilt=0.0):
        """centre: (u, v, h). normal: (du, dv), the side from which it is read, or (0, 0) for one that lies flat and is read by
        someone who looks towards +du... see `flat`. tilt: degrees, for one that hangs a little crooked."""
        c = L(shed, *centre)
        n = D(shed, *normal)
        n = n / np.linalg.norm(n)
        right = np.cross(-n, (0, 0, 1))
        down = np.array((0, 0, -1.0)) + n * lean
        a = math.radians(tilt)
        right, down = right * math.cos(a) + down * math.sin(a), down * math.cos(a) - right * math.sin(a)
        self.quad(c, right * width / 2, down * height / 2, n, name)

    def flat(self, shed, name, centre, towards, width, height):
        """A paper that lies flat. towards: (du, dv), the direction in which its reader looks."""
        c = L(shed, *centre)
        t = D(shed, *towards)
        t = t / np.linalg.norm(t)
        right = np.cross(t, (0, 0, 1))
        self.quad(c, right * width / 2, -t * height / 2, np.array((0, 0, 1.0)), name)

    def quad(self, c, right, down, normal, name):
        x0, y0, x1, y1 = AREA[name]
        corners = [c - right - down, c + right - down, c + right + down, c - right + down]
        uv = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        if np.cross(corners[1] - corners[0], corners[2] - corners[0]) @ normal < 0:
            corners, uv = corners[::-1], uv[::-1]
        start = len(self.v)
        self.v += corners
        self.uv += [(u / 1024, v / 1024) for u, v in uv]
        self.n += [normal] * 4
        self.t += [(start, start + 1, start + 2), (start, start + 2, start + 3)]

    def make(self, name):
        day = np.tile((188, 184, 174, 255), (len(self.v), 1)).astype(np.uint8)
        night = np.tile((150, 136, 110, 255), (len(self.v), 1)).astype(np.uint8)
        part = dff.Part(np.array(self.v), self.t, np.zeros(len(self.t), int), [dff.material('fs_paper')], np.array(self.uv),
                        np.array(self.n), day, night)
        return p.make([part], (0, 0, 0), name=name)


# ------------------------------------------------------------------------------------------------------------ the sheds themselves

# The painted doors go, and the walls that they are painted on get a doorway.
old = building.parts[0]
position = old.v
door_faces = np.array([old.texture(i) == 'des_backdoor1' for i in range(len(old.t))])
end_wall = np.array([old.texture(i) == 'airportmetalwall256' and any(
    np.allclose(position[old.t[i]][:, 1], SHEDS[s][0], atol=0.03) for s in SHEDS) for i in range(len(old.t))])


def clip(poly, axis, value, keep_below):
    out = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        da, db = (a[axis] - value) * (1 if keep_below else -1), (b[axis] - value) * (1 if keep_below else -1)
        if da <= 0:
            out.append(a)
        if (da < 0 < db) or (db < 0 < da):
            out.append(a + (b - a) * da / (da - db))
    return out


def around_the_door(part, faces):
    """These faces of a wall across y, without the doorway."""
    arrays = [part.v, part.uv]
    extra = [a for a in (part.normal, part.day, part.night) if a is not None]
    table = np.hstack([np.asarray(a, float) for a in arrays + extra])
    rows, tris, mats = [], [], []
    for i in faces:
        poly = [table[k] for k in part.t[i]]
        pieces = [clip(poly, 0, DOOR_X[0], True), clip(poly, 0, DOOR_X[1], False)]
        middle = clip(clip(poly, 0, DOOR_X[0], False), 0, DOOR_X[1], True)
        if middle:
            pieces += [clip(middle, 2, F, True), clip(middle, 2, F + DOOR_HIGH, False)]
        for q in pieces:
            if len(q) < 3:
                continue
            start = len(rows)
            rows += q
            for k in range(1, len(q) - 1):
                tris.append((start, start + k, start + k + 1))
                mats.append(part.mat[i])
    a = np.array(rows)
    at = 0
    out = []
    for array in (part.v, part.uv, part.normal, part.day, part.night):
        if array is None:
            out.append(None)
            continue
        wide = np.asarray(array).shape[1]
        piece = a[:, at:at + wide]
        out.append(np.round(piece).astype(np.uint8) if np.asarray(array).dtype == np.uint8 else piece)
        at += wide
    v, uv, normal, day, night = out
    return dff.Part(v, tris, mats, part.materials, uv, normal, day, night, part.name, part.extension, part.flags)


kept = old.keep(np.nonzero(~door_faces & ~end_wall)[0])
kept.render, kept.skinned = old.render, old.skinned
walls_cut = around_the_door(old, np.nonzero(end_wall)[0])
walls_cut.render, walls_cut.extension = old.render, b''

c = building.collision
shell = col.Collision(c.name, c.model)
shell.boxes = [b for b in c.boxes if not (X0 - 0.1 < b[0] < X0 + 0.1)]     # the two sheds were solid blocks
shell.spheres = list(c.spheres)
shell.add(c.v, c.t, c.mat, c.light)
for shed, (front, back, inner, s) in SHEDS.items():
    y0, y1 = sorted((front, back))
    boxes = [(X0, y0, X0 + 0.08, y1), (X1 - 0.08, y0, X1, y1), (X0, min(back, back - 0.08 * s), X1, max(back, back - 0.08 * s))]
    fy = sorted((front, inner))
    boxes += [(X0, fy[0], DOOR_X[0], fy[1]), (DOOR_X[1], fy[0], X1, fy[1])]
    for x0, a, x1, b in boxes:
        shell.boxes.append((x0, a, GROUND, x1, b, 0.86, 0, 0, 187, 0))
    shell.boxes.append((DOOR_X[0], fy[0], F + DOOR_HIGH, DOOR_X[1], fy[1], 0.86, 0, 0, 187, 0))
p.change_building([dff.merge([kept, walls_cut])], shell)
building = p.building

p.texture('fs_metal', like=(building.archive, 'airportmetalwall256'))


def _concrete():
    rng = np.random.default_rng(23)
    a = np.full((256, 256, 3), (142, 136, 124), float) + rng.normal(0, 4, (256, 256, 1))
    for size, strength in ((8, 12), (32, 9)):
        blot = Image.fromarray((rng.random((size, size)) * 255).astype(np.uint8))
        blot = np.asarray(Image.fromarray(np.tile(np.asarray(blot), (3, 3))).resize((768, 768), Image.BICUBIC), float)
        a += ((blot[256:512, 256:512] - 128) / 128 * strength)[..., None]
    for x, y in rng.integers(0, 254, (320, 2)):
        a[y:y + 2, x:x + 2] += rng.choice((-30, 22))
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


p.texture('fs_floor', _concrete(), plain=True)

for shed in SHEDS:
    front, back, inner, s = SHEDS[shed]
    m = flat.Model(p)
    end = inner + s * LENGTH
    lo, hi = sorted((inner, end))
    xl, xr = MID - HW, MID + HW
    # The floor, the two long walls, the sloped ceiling.
    m.rect(2, F, (xl, lo), (xr, hi), 1, 'fs_floor', 0.33, light=(166, 118), solid=True)
    for x, facing in ((xl, 1), (xr, -1)):
        m.rect(0, x, (lo, F), (hi, F + EAVES), facing, 'fs_metal', 0.45, light=(150, 108))
    for x, out in ((xl, -1), (xr, 1)):
        q = [(x, lo, F + EAVES), (MID, lo, F + RIDGE), (MID, hi, F + RIDGE), (x, hi, F + EAVES)]
        m.face(q, (-out, 0, -2.5), 'fs_metal', lambda pts: np.stack([pts[:, 1] * 0.45, pts[:, 0] * 0.45], 1), light=(108, 80))
    # The end walls with their gables. Each is three pieces around the doorway.
    for y, facing, hole in ((inner, s, True), (end, -s, False)):
        def mapping(pts):
            return np.stack([pts[:, 0] * 0.45, -pts[:, 2] * 0.45], 1)

        def roof(x):
            return F + under_roof(x - MID)

        spans = [(xl, DOOR_X[0], F), (DOOR_X[0], DOOR_X[1], F + DOOR_HIGH), (DOOR_X[1], xr, F)] if hole else [(xl, xr, F)]
        for a, b, z in spans:
            top = [(b, y, roof(b))] + ([(MID, y, F + RIDGE)] if a < MID < b else []) + [(a, y, roof(a))]
            m.face([(a, y, z), (b, y, z)] + top, (0, facing, 0), 'fs_metal', mapping, light=(160, 114))
    front_low, front_high = sorted((front, inner))
    m.reveal(1, (DOOR_X[0], DOOR_X[1], F, F + DOOR_HIGH), front_low, front_high, 'fs_metal', floor='fs_floor', solid=False)
    p.make([dff.merge(m.parts())], (0, 0, 0), m.solid, name='ar_fs_room%s' % shed.lower())
    # The ribs of the roof and the posts in the walls.
    frame = Solid()
    # Between the things on the walls.
    for v in {'A': (0.06, 2.6, 5.95, 9.2, LENGTH - 0.06), 'B': (0.06, 1.9, 4.1, 7.0, LENGTH - 0.06)}[shed]:
        for side in (-1, 1):
            frame.rod(L(shed, side * (HW - 0.04), v, 0), L(shed, side * (HW - 0.04), v, EAVES), 0.045, 0.045, 'rust', sides=4,
                      caps=(False, False), turn=math.pi / 4)
            frame.rod(L(shed, side * (HW - 0.04), v, EAVES - 0.03), L(shed, 0, v, RIDGE - 0.05), 0.045, 0.045, 'rust', sides=4,
                      turn=math.pi / 4)
    frame.rod(L(shed, 0, 0.05, RIDGE - 0.07), L(shed, 0, LENGTH - 0.05, RIDGE - 0.07), 0.04, 0.04, 'rust', sides=4, turn=math.pi / 4)
    frame.make('ar_fs_rib%s' % shed.lower(), collision=False)

door_a = p.door('steel', (DOOR_X[0] - 0.03, (SHEDS['A'][0] + SHEDS['A'][2]) / 2, F), 0, (-90, 90))
door_b = p.door('steel', (DOOR_X[1] + 0.03, (SHEDS['B'][0] + SHEDS['B'][2]) / 2, F), 180, (-90, 90))


def game(number, shed, u, v, h=0.0, facing=(0, -1)):
    """A model of the game whose front is at -y, turned so that its front looks towards `facing` = (du, dv)."""
    name, archive = assets.models()[number][:2]
    d = D(shed, *facing)
    a = math.atan2(d[1], d[0]) + math.pi / 2
    turn = np.array(((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1.0)))
    thing = scene.Thing(name, archive, W(shed, u, v, h), turn @ building.rows, number=number)
    v_ = np.vstack([q.v for q in thing.parts])
    middle = (v_.min(0) + v_.max(0)) / 2          # some models have their origin beside them
    thing.position = thing.position - np.array((middle[0], middle[1], v_[:, 2].min())) @ thing.rows
    p.room.append(thing)
    return thing


# ------------------------------------------------------------------------------------------------------------ the hall

bones = Solid()


def mount(s, w, h):
    """The animal in the hall: its snout towards the door."""
    return L('A', SPINE_U + w, SNOUT_V + s, h)


skeleton('level', mount, bones, finished=False)
bones.make('ar_fs_beast', collision=False)

steel = Solid()


def tube(a, b, r=0.028, colour='steel'):
    steel.rod(mount(*a), mount(*b), r, r, colour, sides=5)


tube((1.2, 0, 0.05), (7.6, 0, 0.05), 0.05)
HINGE = (0.905, 0, 2.12)                                        # right under the hinge of the jaw of the skull
tube(HINGE, (1.35, 0, float(np.interp(1.35, *np.array(SPINE['level']).T)) - 0.095), 0.026)
tube((HINGE[0], -0.15, HINGE[2]), (HINGE[0], 0.15, HINGE[2]), 0.026)
for s in (1.35, 2.3, 3.15, 5.3, 7.2):
    q = np.array(SPINE['level'])
    h = float(np.interp(s, q[:, 0], q[:, 1])) - 0.095
    tube((s, 0, 0.05), (s, 0, h), 0.036)
    tube((s - 0.16, 0, h), (s + 0.16, 0, h), 0.024)
    tube((s, -0.34, 0.035), (s, 0.34, 0.035), 0.035)
    steel.stop('A', (SPINE_U - 0.06, SNOUT_V + s - 0.06, 0), (SPINE_U + 0.06, SNOUT_V + s + 0.06, 1.7))
for s0, s1 in zip((1.35, 1.65, 1.9, 2.3, 3.15, 4.2, 5.3, 6.3), (1.65, 1.9, 2.3, 3.15, 4.2, 5.3, 6.3, 7.2)):
    q = np.array(SPINE['level'])
    a, b = (float(np.interp(s, q[:, 0], q[:, 1])) - 0.095 for s in (s0, s1))
    tube((s0, 0, a), (s1, 0, b), 0.02)
for side in (-1, 1):                                            # a wire from the roof for the tail
    steel.rod(mount(7.35, 0, 2.02), L('A', side * 0.001 + SPINE_U, SNOUT_V + 7.35, under_roof(SPINE_U) - 0.02), 0.006, 0.006, 'steel',
              sides=3)
# Nobody walks through the legs and the ribs.
steel.stop('A', (SPINE_U - 0.50, SNOUT_V + 2.0, 0), (SPINE_U + 0.50, SNOUT_V + 4.55, 1.9))

# Chalk on the floor where bones are still missing: the left arm and the end of the tail.
def chalk_line(points, width=0.022):
    for a, b in zip(points, points[1:]):
        a, b = np.array(a, float), np.array(b, float)
        t = (b - a) / np.linalg.norm(b - a)
        n = np.array((-t[1], t[0])) * width / 2
        steel.face([L('A', *q, 0.006) for q in (a - n, b - n, b + n, a + n)], 'chalk', (0, 0, 1))


for i in range(7):                                              # the end of the tail
    u, v, r = -0.85 - 0.03 * i, 7.55 + i * 0.24, 0.085 - i * 0.008
    chalk_line([(u + r * math.cos(a), v + r * 1.3 * math.sin(a)) for a in np.arange(7) * math.pi / 3])
    chalk_line([(u + r, v), (u + r * 2.8, v + r * 0.8)])      # its spine
for bone_ in (((-1.55, 1.30), (-1.20, 1.75)), ((-1.20, 1.75), (-1.55, 2.10))):
    (u0, v0), (u1, v1) = bone_
    d = np.array((u1 - u0, v1 - v0))
    n = np.array((-d[1], d[0])) / np.linalg.norm(d) * 0.06
    a, b = np.array((u0, v0)), np.array((u1, v1))
    chalk_line([a + n, a + d / 2 + n / 2, b + n, b - n, a + d / 2 - n / 2, a - n, a + n])
for du in (-0.09, 0.02):
    chalk_line([(-1.55 + du, 2.10), (-1.70 + du * 1.6, 2.30), (-1.73 + du * 1.8, 2.42)])
steel.make('ar_fs_frame')

# The sand table with the real skull, half out of its rock.
work = Solid()
TU, TV = -2.15, 3.55                                            # its middle
for du in (-0.45, 0.45):
    for dv in (-0.75, 0.75):
        work.box('A', (TU + du - 0.04, TV + dv - 0.04, 0), (TU + du + 0.04, TV + dv + 0.04, 0.70), 'darkwood')
work.box('A', (TU - 0.53, TV - 0.84, 0.66), (TU + 0.53, TV + 0.84, 0.72), 'wood', skip_bottom=False)
for lo, hi in (((-0.53, -0.84), (-0.48, 0.84)), ((0.48, -0.84), (0.53, 0.84)), ((-0.48, -0.84), (0.48, -0.79)), ((-0.48, 0.79), (0.48, 0.84))):
    work.box('A', (TU + lo[0], TV + lo[1], 0.72), (TU + hi[0], TV + hi[1], 0.84), 'wood')
work.box('A', (TU - 0.48, TV - 0.79, 0.72), (TU + 0.48, TV + 0.79, 0.775), 'sand')
work.stop('A', (TU - 0.53, TV - 0.84, 0), (TU + 0.53, TV + 0.84, 0.95))
rng = np.random.default_rng(9)
for u, v, r, h in ((-0.02, -0.34, 0.34, 0.07), (0.0, 0.02, 0.38, 0.06), (-0.08, 0.36, 0.30, 0.05)):
    work.rod(L('A', TU + u, TV + v, 0.76), L('A', TU + u - 0.01, TV + v + 0.01, 0.775 + h), r, r * 0.8, 'rock', sides=7,
             turn=rng.random())
skull(lambda a, w, b: L('A', TU - 0.10 - b * 1.0, TV - 0.50 + a, 0.868 + w * 0.55), work, 'bone', 1.0, floor=True)
for _ in range(16):                                             # crumbs of rock
    u, v = TU + rng.uniform(0.18, 0.43), TV + rng.uniform(-0.74, 0.74)
    work.rod(L('A', u, v, 0.77), L('A', u, v, 0.77 + rng.uniform(0.02, 0.05)), rng.uniform(0.025, 0.05), 0.012, 'rock', sides=5)


def brush(shed, u, v, h, du, dv):
    a, d = np.array((u, v)), np.array((du, dv)) / math.hypot(du, dv)
    work.rod(L(shed, *a, h + 0.015), L(shed, *(a + d * 0.12), h + 0.015), 0.012, 0.016, 'darkwood')
    work.rod(L(shed, *(a + d * 0.12), h + 0.015), L(shed, *(a + d * 0.19), h + 0.015), 0.018, 0.028, 'straw', squash=0.4)


def pick(shed, u, v, h, du, dv):
    a, d = np.array((u, v)), np.array((du, dv)) / math.hypot(du, dv)
    work.rod(L(shed, *a, h + 0.008), L(shed, *(a + d * 0.15), h + 0.008), 0.007, 0.006, 'linen')
    work.rod(L(shed, *(a + d * 0.15), h + 0.008), L(shed, *(a + d * 0.19 + (0.012, 0)), h + 0.020), 0.004, 0.001, 'linen')


brush('A', TU + 0.40, TV - 0.15, 0.775, -0.2, 1)
brush('A', TU + 0.30, TV + 0.55, 0.775, 1, -0.6)
for i in range(4):
    pick('A', TU + 0.22 + i * 0.05, TV + 0.20 + i * 0.01, 0.775, 0.05, 1)

# The bench at the back wall: tools, jars and a plaster jacket that is half open.
BV = LENGTH - 0.33
work.box('A', (-2.72, BV - 0.30, 0.82), (-0.75, BV + 0.30, 0.88), 'wood', skip_bottom=False)
for u in (-2.66, -1.75, -0.81):
    for v in (BV - 0.25, BV + 0.25):
        work.box('A', (u - 0.035, v - 0.035, 0), (u + 0.035, v + 0.035, 0.82), 'darkwood')
work.stop('A', (-2.72, BV - 0.30, 0), (-0.75, BV + 0.30, 0.95))
work.box('A', (-2.60, BV - 0.20, 0.88), (-2.05, BV + 0.16, 0.90), 'canvas')            # a roll of tools
for i in range(7):
    pick('A', -2.55 + i * 0.075, BV - 0.14, 0.90, 0.02, 1)
for u, colour in ((-1.90, 'enamel'), (-1.72, 'linen'), (-1.55, 'rust')):
    work.rod(L('A', u, BV + 0.16, 0.88), L('A', u, BV + 0.16, 1.03), 0.055, 0.055, colour, sides=7)
    for k, lean in enumerate((-0.03, 0.01, 0.04)):
        work.rod(L('A', u + lean / 2, BV + 0.16, 1.0), L('A', u + lean * 2, BV + 0.16 - 0.01 * k, 1.17), 0.008, 0.007, 'darkwood')
brush('A', -1.45, BV - 0.10, 0.88, 1, 0.3)
work.rod(L('A', -1.15, BV + 0.02, 0.98), L('A', -0.85, BV + 0.06, 0.98), 0.12, 0.10, 'plaster', sides=7)
work.rod(L('A', -1.30, BV, 0.97), L('A', -1.14, BV + 0.02, 0.98), 0.05, 0.075, 'bone', sides=6)

# The scaffold beside the hips.
SU, SV = -0.72, 5.75
for du in (-0.30, 0.30):
    for dv in (-0.62, 0.62):
        work.rod(L('A', SU + du, SV + dv, 0), L('A', SU + du, SV + dv, 1.95), 0.025, 0.025, 'steel', sides=5)
    work.rod(L('A', SU + du, SV - 0.62, 0.25), L('A', SU + du, SV + 0.62, 0.90), 0.014, 0.014, 'steel', sides=4)
    for h in (1.00, 1.95):
        work.rod(L('A', SU + du, SV - 0.62, h), L('A', SU + du, SV + 0.62, h), 0.016, 0.016, 'steel', sides=4)
for dv in (-0.62, 0.62):
    for h in (0.45, 1.00):
        work.rod(L('A', SU - 0.30, SV + dv, h), L('A', SU + 0.30, SV + dv, h), 0.018, 0.018, 'steel', sides=4)
for du in (-0.20, 0.0, 0.20):
    work.box('A', (SU + du - 0.09, SV - 0.68, 1.02), (SU + du + 0.09, SV + 0.68, 1.06), 'wood', skip_bottom=False)
work.stop('A', (SU - 0.33, SV - 0.66, 0), (SU + 0.33, SV + 0.66, 1.9))
work.rod(L('A', SU, SV - 0.3, 1.06), L('A', SU, SV - 0.3, 1.24), 0.09, 0.11, 'steel', sides=8)     # a bucket of plaster
work.rod(L('A', SU, SV - 0.3, 1.24), L('A', SU, SV - 0.3, 1.243), 0.095, 0.095, 'plaster', sides=8)
brush('A', SU - 0.05, SV + 0.2, 1.06, 0.3, 1)


def crate(shed, u0, v0, u1, v1, high, straw=True, base=0.0, solid=True):
    """An open box of planks with straw in it."""
    t = 0.03
    for lo, hi in (((u0, v0), (u1, v0 + t)), ((u0, v1 - t), (u1, v1)), ((u0, v0 + t), (u0 + t, v1 - t)), ((u1 - t, v0 + t), (u1, v1 - t))):
        work.box(shed, (*lo, base), (*hi, base + high), 'wood')
    for h in (0.04, high - 0.09):
        work.box(shed, (u0 - 0.012, v0 - 0.012, base + h), (u1 + 0.012, v0, base + h + 0.05), 'darkwood', skip_bottom=False)
    if straw:
        top = base + high - 0.07
        work.box(shed, (u0 + t, v0 + t, top - 0.02), (u1 - t, v1 - t, top), 'straw')
        for _ in range(26):
            a = np.array((rng.uniform(u0 + 0.08, u1 - 0.08), rng.uniform(v0 + 0.08, v1 - 0.08)))
            k = rng.uniform(0, 6.28)
            d = np.array((math.cos(k), math.sin(k))) * 0.07
            work.rod(L(shed, *(a - d), top), L(shed, *(a + d), top + rng.uniform(0.02, 0.09)), 0.008, 0.002, 'straw', sides=3,
                     caps=(False, False))
    if solid:
        work.stop(shed, (u0, v0, base), (u1, v1, base + high))


papers_a = Papers()
crate('A', 2.16, 6.05, 2.72, 7.05, 0.52)
crate('A', 2.16, 7.20, 2.72, 7.95, 0.42)
crate('A', 2.20, 7.25, 2.70, 7.85, 0.34, base=0.42)
papers_a.put('A', 'crate', (2.14, 6.55, 0.27), (-1, 0), 0.50, 0.25)
for u, v, a, b in ((2.42, 6.4, 0.24, 0.07), (2.45, 6.75, 0.18, 0.05)):      # long bones in the straw
    work.rod(L('A', u - 0.1, v - a, 0.50), L('A', u + 0.1, v + a, 0.52), b, b * 0.55, 'bone', sides=6)
    for s in (-1, 1):
        work.rod(L('A', u + s * 0.1, v + s * a, 0.51), L('A', u + s * 0.12, v + s * (a + 0.08), 0.51), b * 1.3, b * 0.9, 'bone2', sides=6)


def jacket(shed, papers, u, v, base, length, thick, number, along_v=True):
    """A block of bone in plaster and burlap, with its number."""
    d = np.array((0, length / 2)) if along_v else np.array((length / 2, 0))
    a, b = np.array((u, v)) - d, np.array((u, v)) + d
    h = base + thick * 0.87
    middle = (a + b) / 2
    flat_end = d * min(0.13 / (length / 2), 0.6)
    for p0, p1, r0, r1 in ((a, middle - flat_end, 0.75, 1.0), (middle - flat_end, middle + flat_end, 1.0, 1.0),
                           (middle + flat_end, b, 1.0, 0.65)):
        work.rod(L(shed, *p0, h), L(shed, *p1, h), thick * r0, thick * r1, 'plaster', sides=6)
    for f in (0.2, 0.75):
        q = a + (b - a) * f
        work.rod(L(shed, *(q - d * 0.05), h), L(shed, *(q + d * 0.05), h), thick * 1.02, thick * 1.02, 'hessian', sides=6,
                 caps=(False, False))
    high = min(thick * 0.9, 0.17)                    # the flat top is as wide as the parcel is thick
    towards = ((1, 0) if u > 0 else (-1, 0)) if along_v else (0, 1)
    papers.flat(shed, 'jacket%d' % number, (u, v, h + thick * 0.866 + 0.008), towards, high * 1.2, high)


jacket('A', papers_a, 2.40, 8.65, 0.0, 0.85, 0.22, 1)
work.stop('A', (2.15, 8.18, 0), (2.68, 9.12, 0.45))

# The matchbox beside the giant, on a small box with its card.
MU, MV = 1.15, 1.55
work.box('A', (MU - 0.17, MV - 0.17, 0), (MU + 0.17, MV + 0.17, 0.78), 'wood', solid=False)
work.box('A', (MU - 0.19, MV - 0.19, 0.78), (MU + 0.19, MV + 0.19, 0.80), 'darkwood', skip_bottom=False)
work.stop('A', (MU - 0.19, MV - 0.19, 0), (MU + 0.19, MV + 0.19, 0.85))
work.box('A', (MU - 0.075, MV - 0.06, 0.80), (MU + 0.075, MV + 0.06, 0.808), 'card')        # the tray
for lo, hi in (((-0.075, -0.06), (-0.069, 0.06)), ((0.069, -0.06), (0.075, 0.06)), ((-0.069, 0.054), (0.069, 0.06)), ((-0.069, -0.06), (0.069, -0.054))):
    work.box('A', (MU + lo[0], MV + lo[1], 0.808), (MU + hi[0], MV + hi[1], 0.825), 'card')
work.box('A', (MU - 0.066, MV - 0.051, 0.808), (MU + 0.066, MV + 0.051, 0.810), 'linen')
tiny = lambda a, b, r=0.0035: work.rod(L('A', MU + a[0], MV + a[1], 0.814), L('A', MU + b[0], MV + b[1], 0.814), r, r * 0.6, 'bone2', sides=3)
tiny((-0.05, -0.004), (0.035, 0.0), 0.0045)
tiny((0.035, 0.0), (0.058, 0.014), 0.009)
tiny((-0.05, -0.004), (-0.062, -0.032), 0.0025)
for k in range(4):
    for side in (-1, 1):
        tiny((-0.012 + k * 0.011, 0), (-0.018 + k * 0.011, side * 0.020), 0.0022)
for a, b in (((-0.02, 0), (-0.035, -0.030)), ((-0.035, -0.030), (-0.010, -0.040)), ((-0.02, 0), (-0.038, 0.028)), ((-0.038, 0.028), (-0.015, 0.042))):
    tiny(a, b)
work.box('A', (MU + 0.085, MV - 0.06, 0.80), (MU + 0.160, MV + 0.06, 0.832), 'matchred')  # the sleeve of the box
papers_a.flat('A', 'matchbox', (MU + 0.1225, MV, 0.8335), (0, 1), 0.075, 0.11)
card_back = [(MU - 0.115, 0.803, -0.105), (MU + 0.075, 0.803, -0.105), (MU + 0.075, 0.893, -0.128), (MU - 0.115, 0.893, -0.128)]
work.face([L('A', u, MV + 0.25 + dv + 0.002, h) for u, h, dv in card_back], 'card', D('A', 0, 1))
papers_a.put('A', 'small_card', (MU - 0.02, MV + 0.135, 0.848), (0, -1), 0.19, 0.095, lean=0.25)
# The card of the giant, on the frame before the left foot.
work.box('A', (-0.30, 2.28, 0), (-0.27, 2.31, 0.62), 'steel')
work.stop('A', (-0.36, 2.26, 0), (-0.22, 2.33, 0.75))
work.box('A', (-0.425, 2.272, 0.63), (-0.145, 2.282, 0.765), 'card', skip_bottom=False)
papers_a.put('A', 'big_card', (-0.285, 2.268, 0.698), (0, -1), 0.28, 0.135)
work.make('ar_fs_hall')

# Drawings on the right wall, the blackboard on the left wall.
boards = Solid()
BOARD = (6.55, 8.75)
boards.box('A', (-HW + 0.01, BOARD[0] - 0.05, 0.92), (-HW + 0.035, BOARD[1] + 0.05, 1.98), 'darkwood', skip_bottom=False)
boards.box('A', (-HW + 0.035, BOARD[0], 0.93), (-HW + 0.10, BOARD[1], 0.96), 'wood', skip_bottom=False)
for k, colour in enumerate(('chalk', 'chalk', 'red')):
    boards.rod(L('A', -HW + 0.07, 6.9 + k * 0.28, 0.972), L('A', -HW + 0.07, 6.98 + k * 0.28, 0.972), 0.011, 0.011, colour)
boards.make('ar_fs_board', collision=False)
papers_a.put('A', 'board', (-HW + 0.045, sum(BOARD) / 2, 1.49), (1, 0), BOARD[1] - BOARD[0] - 0.04, 0.90)
papers_a.put('A', 'level', (HW - 0.02, 3.55, 1.48), (-1, 0), 1.30, 0.78, tilt=1)
papers_a.put('A', 'old', (HW - 0.02, 4.75, 1.36), (-1, 0), 0.52, 0.63, tilt=-4)
papers_a.put('A', 'skull', (HW - 0.02, 2.05, 1.58), (-1, 0), 0.52, 0.62, tilt=-2)
papers_a.put('A', 'calendar', (-HW + 0.02, 5.45, 1.55), (1, 0), 0.34, 0.32, tilt=2)
papers_a.make('ar_fs_papera')

# ------------------------------------------------------------------------------------------------------------ the camp

work = Solid()
papers_b = Papers()
# The coffee table with two stools, against the left wall.
CU, CV = -2.30, 2.70
work.box('B', (CU - 0.38, CV - 0.36, 0.70), (CU + 0.38, CV + 0.36, 0.74), 'wood', skip_bottom=False)
for du in (-0.32, 0.32):
    for dv in (-0.30, 0.30):
        work.rod(L('B', CU + du, CV + dv, 0), L('B', CU + du, CV + dv, 0.70), 0.028, 0.028, 'darkwood', sides=5)
work.stop('B', (CU - 0.38, CV - 0.36, 0), (CU + 0.38, CV + 0.36, 0.76))
# Two stools. Their box is small, so that somebody can walk up to the seat.
for v in (CV - 0.85, CV + 0.80):
    u = CU + 0.05
    work.rod(L('B', u, v, 0.43), L('B', u, v, 0.48), 0.17, 0.17, 'wood', sides=8)
    for k in range(3):
        a = k * 2.094 + 0.5
        work.rod(L('B', u + 0.16 * math.cos(a), v + 0.16 * math.sin(a), 0), L('B', u + 0.10 * math.cos(a), v + 0.10 * math.sin(a), 0.43),
                 0.022, 0.022, 'darkwood', sides=5)
    work.stop('B', (u - 0.09, v - 0.09, 0), (u + 0.09, v + 0.09, 0.45))
# The pot: enamel, with a lid, a spout and a handle.
pu, pv = CU - 0.20, CV + 0.05
work.rod(L('B', pu, pv, 0.74), L('B', pu, pv, 0.93), 0.085, 0.062, 'enamel', sides=10)
work.rod(L('B', pu, pv, 0.93), L('B', pu, pv, 0.965), 0.064, 0.025, 'enamel', sides=10)
work.rod(L('B', pu, pv, 0.965), L('B', pu, pv, 0.99), 0.016, 0.016, 'black', sides=6)
work.rod(L('B', pu + 0.06, pv, 0.80), L('B', pu + 0.17, pv, 0.93), 0.022, 0.012, 'enamel', sides=6)
for a, b in (((-0.07, 0.89), (-0.14, 0.87)), ((-0.14, 0.87), (-0.14, 0.79)), ((-0.14, 0.79), (-0.08, 0.77))):
    work.rod(L('B', pu + a[0], pv, a[1]), L('B', pu + b[0], pv, b[1]), 0.012, 0.012, 'black', sides=5)
papers_b.flat('B', 'letter', (CU + 0.14, CV - 0.04, 0.743), (-1, 0), 0.22, 0.29)
# The long bench on the right, where they clean bones.
work.box('B', (2.12, 2.2, 0.86), (HW - 0.02, 4.6, 0.91), 'wood', skip_bottom=False)
for v in (2.28, 3.4, 4.52):
    for u in (2.18, HW - 0.09):
        work.box('B', (u - 0.035, v - 0.035, 0), (u + 0.035, v + 0.035, 0.86), 'darkwood')
work.box('B', (2.20, 2.25, 0.30), (HW - 0.05, 4.55, 0.33), 'wood', skip_bottom=False)
work.stop('B', (2.12, 2.2, 0), (HW - 0.02, 4.6, 0.95))
jacket('B', papers_b, 2.45, 2.65, 0.91, 0.5, 0.13, 2)
jacket('B', papers_b, 2.48, 2.75, 0.33, 0.6, 0.15, 3)
jacket('B', papers_b, 2.48, 3.75, 0.33, 0.7, 0.18, 4)
work.box('B', (2.22, 3.20, 0.91), (2.62, 3.75, 0.935), 'canvas')
work.rod(L('B', 2.42, 3.30, 0.975), L('B', 2.40, 3.62, 0.975), 0.035, 0.028, 'bone', sides=6)
for v in (3.29, 3.63):
    work.rod(L('B', 2.42, v - 0.035, 0.975), L('B', 2.41, v + 0.035, 0.975), 0.055, 0.050, 'bone2', sides=6)
brush('B', 2.24, 3.85, 0.91, 0.4, 1)
brush('B', 2.55, 3.90, 0.91, -0.5, 1)
for i in range(3):
    pick('B', 2.25 + i * 0.06, 4.15, 0.91, 0, 1)
work.rod(L('B', 2.50, 4.35, 0.91), L('B', 2.50, 4.35, 1.05), 0.07, 0.08, 'linen', sides=8)
# More of the dig: jackets on the floor and crates with straw.
jacket('B', papers_b, 2.35, 5.45, 0.0, 0.9, 0.26, 5)
jacket('B', papers_b, 1.90, 6.40, 0.0, 0.55, 0.19, 6, along_v=False)
work.stop('B', (2.05, 4.95, 0), (2.65, 5.95, 0.55))
work.stop('B', (1.6, 6.2, 0), (2.2, 6.6, 0.45))
crate('B', -2.72, 4.55, -1.95, 5.45, 0.50)
crate('B', -2.72, 5.62, -2.05, 6.35, 0.40)
crate('B', -2.68, 4.62, -2.05, 5.30, 0.36, base=0.50)
papers_b.put('B', 'crate', (-1.93, 5.0, 0.27), (1, 0), 0.50, 0.25)


def cot(u, colour):
    """A camp bed with its head at the back wall."""
    v0, v1 = 7.82, LENGTH - 0.05
    for du in (-0.36, 0.36):
        work.rod(L('B', u + du, v0, 0.42), L('B', u + du, v1, 0.42), 0.022, 0.022, 'darkwood', sides=5)
        for v in (v0 + 0.15, (v0 + v1) / 2, v1 - 0.15):
            work.rod(L('B', u + du, v, 0.0), L('B', u + du * 0.7, v, 0.42), 0.02, 0.02, 'darkwood', sides=4)
    work.box('B', (u - 0.36, v0, 0.40), (u + 0.36, v1, 0.45), 'canvas', skip_bottom=False)
    work.box('B', (u - 0.37, v0 + 0.02, 0.45), (u + 0.37, v1 - 0.55, 0.49), colour)
    work.box('B', (u - 0.37, v1 - 0.68, 0.49), (u + 0.37, v1 - 0.54, 0.505), 'linen')
    work.box('B', (u - 0.27, v1 - 0.40, 0.45), (u + 0.27, v1 - 0.06, 0.55), 'linen')
    work.stop('B', (u - 0.38, v0, 0), (u + 0.38, v1, 0.5))


cot(-2.33, 'blanket')
cot(2.33, 'wool')
# The radio on a box between the beds.
work.box('B', (-0.57, LENGTH - 0.44, 0), (0.57, LENGTH - 0.04, 0.55), 'darkwood')
work.stop('B', (-0.57, LENGTH - 0.44, 0), (0.57, LENGTH - 0.04, 0.6))
radio = game(2103, 'B', 0.0, LENGTH - 0.24, 0.55, (0, -1))
# A tarpaulin on the floor with the small bones of the week, laid out in rows.
work.box('B', (-0.55, 5.45, 0.0), (0.95, 7.45, 0.012), 'canvas')
for row, (length, thick) in enumerate(((0.34, 0.030), (0.24, 0.024), (0.15, 0.020), (0.09, 0.016))):
    v = 5.75 + row * 0.47
    for k in range(3 + row):
        u = -0.38 + k * (1.15 / (2 + row))
        work.rod(L('B', u, v - length / 2, 0.012 + thick), L('B', u + 0.03, v + length / 2, 0.012 + thick), thick, thick * 0.7,
                 'bone' if (k + row) % 3 else 'bone2', sides=5)
        for end in (-1, 1):
            a = v + end * length / 2
            work.rod(L('B', u + 0.015, a - 0.025, 0.012 + thick), L('B', u + 0.015, a + 0.025, 0.012 + thick), thick * 1.5,
                     thick * 1.1, 'bone2', sides=5)
# Two shovels and a pick by the door.
for k, u in enumerate((1.55, 1.82)):
    work.rod(L('B', u, 0.30, 0.04), L('B', u + 0.04, 0.05, 1.35), 0.022, 0.022, 'wood', sides=5)
    work.rod(L('B', u, 0.34, 0.02), L('B', u + 0.006, 0.29, 0.30), 0.13, 0.085, 'rust' if k else 'steel', sides=5, squash=0.18)
work.rod(L('B', 2.15, 0.28, 0.02), L('B', 2.17, 0.06, 1.0), 0.022, 0.022, 'wood', sides=5)
work.rod(L('B', 1.95, 0.085, 0.97), L('B', 2.40, 0.085, 0.93), 0.006, 0.032, 'steel', sides=5)
work.stop('B', (1.45, 0.0, 0), (2.45, 0.40, 0.9))

# Two pairs of boots at the beds, and their hats on two stands.
for u, v in ((-1.80, 8.35), (1.80, 8.60)):
    for k in (0.0, 0.17):
        work.rod(L('B', u, v + k, 0.0), L('B', u, v + k, 0.24), 0.062, 0.068, 'darkwood', sides=7)
        work.rod(L('B', u, v + k, 0.05), L('B', u + (0.16 if u < 0 else -0.16), v + k, 0.05), 0.058, 0.048, 'darkwood', sides=6)
for u, colour, band in ((-1.05, 'hessian', 'darkwood'), (1.45, 'darkwood', 'hessian')):
    v = LENGTH - 0.36

    def up(h0, h1, r0, r1, c, sides=10):
        work.rod(L('B', u, v, h0), L('B', u, v, h1), r0, r1, c, sides=sides)

    up(0.0, 0.035, 0.17, 0.15, 'darkwood', 8)         # the foot
    up(0.035, 1.19, 0.022, 0.018, 'wood', 5)
    up(1.19, 1.205, 0.215, 0.205, colour)             # the brim
    up(1.205, 1.245, 0.108, 0.106, band)
    up(1.245, 1.33, 0.106, 0.078, colour)
    work.stop('B', (u - 0.1, v - 0.1, 0), (u + 0.1, v + 0.1, 1.35))
work.make('ar_fs_camp')
papers_b.put('B', 'letter', (-HW + 0.02, 2.45, 1.45), (1, 0), 0.30, 0.40, tilt=3)
papers_b.put('B', 'note', (-HW + 0.02, 3.00, 1.38), (1, 0), 0.20, 0.20, tilt=-5)
papers_b.put('B', 'calendar', (-HW + 0.02, 3.55, 1.50), (1, 0), 0.36, 0.33, tilt=1)
papers_b.put('B', 'level', (0.95, LENGTH - 0.02, 1.55), (0, -1), 0.90, 0.54, tilt=-2)
papers_b.make('ar_fs_paperb')

for du, dv in ((0.12, -0.24), (0.02, 0.27)):
    sets.cup(p, L('B', CU + du, CV + dv, 0.74), 0, colour=(206, 200, 184) if dv < 0 else (178, 60, 44), mug=True)

sets.ceiling_lamps(p, L('A', -0.45, 4.6, 0), 90, under_roof(0.45) - 0.02, rows=2, columns=1, spacing=(2.2, 3.9), style='shade',
                   colour=(236, 228, 200))
sets.ceiling_lamps(p, L('B', -0.6, 4.9, 0), 90, under_roof(0.6) - 0.02, rows=2, columns=1, spacing=(2.2, 4.0), style='shade',
                   colour=(236, 228, 200))

# ------------------------------------------------------------------------------------------------------------ people and music

h = life.Home(p)


def point(name, shed, u, v):
    q = L(shed, u, v, 0)
    h.point(name, q[0], q[1], q[2])


def yard(name, x, y):
    h.point(name, x, y, GROUND)


yard('street', 16.4, -0.7)
yard('before A', 16.39, 2.7)
yard('before B', 16.39, -4.0)
point('in A', 'A', -0.05, 0.6)
point('door side', 'A', -1.1, 1.3)
point('table', 'A', -1.1, 3.4)
point('past table', 'A', -1.15, 4.75)
point('left', 'A', -1.75, 5.1)
point('blackboard', 'A', -1.6, 7.3)
point('bench', 'A', -1.75, 8.7)
point('right front', 'A', 1.85, 0.8)
point('right', 'A', 1.85, 3.0)
point('in B', 'B', 0.0, 0.7)
point('mid B', 'B', 0.0, 2.6)
point('chair 1', 'B', -1.3, CV - 0.85)
point('chair 2', 'B', -1.3, CV + 0.80)
point('workbench', 'B', 1.5, 3.4)
point('back B', 'B', 0.0, 5.6)
point('beds', 'B', 0.0, 8.5)
h.link('street', 'before A', 'in A', 'door side', 'table', 'past table', 'left', 'blackboard', 'bench')
h.link('in A', 'right front', 'right')
h.link('street', 'before B', 'in B', 'mid B', 'back B', 'beds')
h.link('in B', 'chair 1')
h.link('mid B', 'chair 1')
h.link('mid B', 'chair 2')
h.link('mid B', 'workbench')


def spot(name, at_point, shed, u, v, look, action, up=0.0):
    q, d = L(shed, u, v, 0), D(shed, *look)
    h.spot(name, at_point, (q[0], q[1]), (d[0], d[1]), action, q[2], up=up)


spot('brush the skull', 'table', 'A', TU + 0.88, TV, (-1, 0), 'wash')
spot('argue', 'blackboard', 'A', -1.95, 7.65, (-1, 0), 'talk')
spot('tools', 'bench', 'A', -1.80, BV - 0.70, (0, 1), 'stand')
spot('measure', 'right', 'A', 1.65, 3.4, (-1, 0), 'look')
spot('coffee 1', 'chair 1', 'B', CU + 0.05, CV - 0.85, (0, 1), 'at_table', up=0.10)
spot('coffee 2', 'chair 2', 'B', CU + 0.05, CV + 0.80, (0, -1), 'at_table', up=0.10)
spot('clean', 'workbench', 'B', 1.82, 3.40, (1, 0), 'stand')
spot('bed june', 'beds', 'B', -2.33, 8.85, (1, 0), 'sleep_left', up=-0.22)
spot('bed walt', 'beds', 'B', 2.33, 8.85, (-1, 0), 'sleep_right', up=-0.22)
# Away: behind the shed walls, east of the yard, where no door looks.
h.away(31.0, -1.5, GROUND)
h.away(31.0, 3.0, GROUND)
# June and Walt. In the middle of the day Walt drives to town or out to the dig.
h.person(131, 'woman', {6: 'coffee 1', 8: 'brush the skull', 11: 'measure', 12: 'coffee 1', 13: 'clean', 15: 'brush the skull',
                        19: 'coffee 1', 21: 'argue', 23: 'bed june'})
h.person(132, 'man', {0: 'bed walt', 7: 'coffee 2', 8: 'tools', 10: 'out', 15: 'clean', 17: 'argue', 19: 'coffee 2', 21: 'tools',
                      22: 'bed walt'})

music.add(p, 'radio', L('B', 0.0, LENGTH - 0.42, 0.65), 'K-DST', hours=(7, 22), volume=0.3, reach=11)

# ------------------------------------------------------------------------------------------------------------ what must work

p.street = p.world((16.4, -0.7, GROUND + 0.1))[0]
for shed, (front, back, inner, s) in SHEDS.items():
    a, b = sorted((front, inner))
    p.opening((DOOR_X[0], a - 0.01, F), (DOOR_X[1], b + 0.01, F + DOOR_HIGH))

spot_ = lambda shed, u, v: W(shed, u, v, 0.2)
p.goals = {'inside the hall': spot_('A', 0.0, 0.7), 'at the sand table': spot_('A', -1.25, 3.5), 'at the bench': spot_('A', -1.8, 8.8),
           'under the tail': spot_('A', 0.45, 8.0), 'behind the tail': spot_('A', 1.2, 9.3), 'right of the skeleton': spot_('A', 1.6, 4.5),
           'at the matchbox': spot_('A', 1.45, 1.0), 'inside the camp': spot_('B', 0.0, 0.7), 'at the coffee table': spot_('B', -1.4, 2.7),
           'at the workbench': spot_('B', 1.6, 3.4), 'between the beds': spot_('B', 0.0, 8.6)}
EYES = [W(s, u, v, 1.65) for s, u, v in (('A', 0.0, 0.8), ('A', -1.3, 2.0), ('A', -1.6, 4.6), ('A', -1.3, 8.3), ('A', 1.7, 7.5),
                                          ('A', 1.7, 2.5), ('B', 0.0, 0.8), ('B', -0.8, 3.0), ('B', 0.9, 5.0), ('B', 0.0, 8.0))]


def indoor(name, shed):
    a, b = L(shed, -HW, 0.0), L(shed, HW, LENGTH)
    c = p.world((a + b) / 2)[0]
    du, dv = HW, LENGTH / 2
    angle = math.degrees(math.atan2(building.rows[0, 1], building.rows[0, 0]))
    z = building.position[2] + F
    return '[Indoor.%s]\nBox=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f\nRotation=%.2f\nName=SVCUNT\nSky=12\n' % (
        name, c[0] - du, c[1] - dv, z - 0.2, c[0] + du, c[1] + dv, z + 3.1, angle % 180)


p.ini = indoor('FossilShed', 'A') + '\n' + indoor('FossilShedCamp', 'B')

# ------------------------------------------------------------------------------------------------------------ pictures

# name: (shed, eye (u, v, h), shed of the target or None, target, field of view)
VIEWS = {
    'from_the_door': ('A', (-0.5, 0.35, 1.7), (0.6, 4.0, 1.4), 95),
    'side': ('A', (-2.6, 1.2, 2.0), (0.8, 5.6, 1.0), 95),
    'skeleton_right': ('A', (2.65, 8.4, 2.0), (-0.2, 3.6, 1.0), 90),
    'skull': ('A', (-1.2, 0.5, 1.9), (0.55, 1.7, 2.1), 70),
    'sand_table': ('A', (-0.85, 2.3, 1.75), (-2.3, 3.7, 0.8), 70),
    'matchbox': ('A', (1.55, 0.9, 1.35), (1.40, 1.55, 0.82), 50),
    'matchbox_wide': ('A', (2.2, 0.4, 1.65), (0.9, 2.0, 1.2), 85),
    'drawings': ('A', (1.05, 3.3, 1.65), (2.77, 3.4, 1.35), 100),
    'blackboard': ('A', (-0.9, 7.65, 1.65), (-2.77, 7.65, 1.45), 75),
    'bench': ('A', (-1.2, 7.9, 1.75), (-1.8, 9.6, 0.9), 75),
    'under_tail': ('A', (1.9, 9.5, 1.7), (-0.8, 6.0, 0.8), 95),
    'chalk': ('A', (-2.2, 9.0, 2.1), (-0.8, 7.9, 0.0), 80),
    'camp_from_door': ('B', (0.0, 0.3, 1.7), (-0.1, 5.0, 0.8), 95),
    'coffee': ('B', (-0.7, 1.6, 1.65), (-2.4, 2.9, 0.8), 75),
    'letter': ('B', (-1.75, 2.55, 1.5), (-2.77, 2.55, 1.4), 60),
    'workbench': ('B', (0.6, 2.0, 1.75), (2.5, 3.8, 0.8), 80),
    'beds': ('B', (0.0, 6.0, 1.75), (0.0, 9.5, 0.6), 100),
    'camp_back': ('B', (0.6, 8.6, 1.75), (-0.4, 2.0, 0.8), 90),
}


def picture(name, size=(1600, 1000), things=None, textures=512):
    shed, eye, target, fov = VIEWS[name]
    return scene.picture(things or p.things(), W(shed, *eye), W(shed, *target), size, fov, textures={'fs_paper': 1024, None: textures})


def outside(eye, target, fov=70, size=(1600, 1000)):
    return scene.picture(p.things(), p.world(eye)[0], p.world(target)[0], size, fov)


def people_things(shed):
    import film
    who = {'A': (('dnfylc', TU + 0.88, TV, (-1, 0)), ('dnmolc1', -1.8, BV - 0.7, (0, 1))), 'B': (('dnmolc1', 1.82, 3.4, (1, 0)),)}[shed]
    return [film.person(model, W(shed, u, v, 0), W(shed, u + look[0], v + look[1], 0)) for model, u, v, look in who]


def plan(shed, size=(800, 1350)):
    """A shed from straight above, cut at 2.3 m, with the door at the bottom."""
    import swings as door_swings
    things = p.things() + door_swings.marks(p)
    c = W(shed, 0, LENGTH / 2, 0)
    up = W(shed, 0, 1, 0) - W(shed, 0, 0, 0)
    fov = 30
    high = 6.5 / 2 / math.tan(math.radians(fov / 2))
    return scene.picture(things, c + (0, 0, high), c, size, fov, up=tuple(up), cut=building.position[2] + F + 2.15, textures=256)


if __name__ == '__main__':
    import time
    start = time.time()
    if 'views' in sys.argv:
        folder = os.path.join(p.save(), 'tmp')
        for name in [a for a in sys.argv[2:]] or VIEWS:
            picture(name).save(os.path.join(folder, name + '.png'))
    elif 'outside' in sys.argv:
        folder = os.path.join(p.save(), 'tmp')
        outside((27.0, -15.0, 1.5), (16.0, -0.5, -0.6)).save(os.path.join(folder, 'outside_east.png'))
        outside((17.6, -1.2, 0.2), (16.3, 3.5, -0.5), 75).save(os.path.join(folder, 'outside_door_a.png'))
        outside((15.3, 0.4, 0.2), (16.5, -4.8, -0.5), 75).save(os.path.join(folder, 'outside_door_b.png'))
    elif 'plan' in sys.argv:
        folder = p.save()
        image = Image.new('RGB', (1600, 1350), 'white')
        image.paste(plan('A'), (0, 0))
        image.paste(plan('B'), (800, 0))
        image.save(os.path.join(folder, 'plan.png'))
    elif 'progress' in sys.argv:
        folder = p.save()
        image = Image.new('RGB', (1600, 900))
        for i, name in enumerate(('from_the_door', 'side', 'skeleton_right', 'sand_table', 'camp_from_door', 'matchbox')):
            shed = VIEWS[name][0]
            things = p.things() + (people_things(shed) if name in ('side', 'camp_from_door') else [])
            image.paste(picture(name, (534, 450), things, 256), (i % 3 * 533, i // 3 * 450))
        image.save(os.path.join(folder, 'progress.png'))
    else:
        problems = p.check(EYES) + checks.inside_out(p.building, p.original)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
        print(p.ini)
        print('seconds %.0f' % (time.time() - start))
