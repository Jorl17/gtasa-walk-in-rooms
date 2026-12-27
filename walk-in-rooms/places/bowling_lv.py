"""Creek Lanes, a family bowling alley in one unit of the Creek mall in Las Venturas, unchanged since the 1960s.

The painted shop front in the south-east side of the mall becomes real glass with a double door. Behind it: the lobby with the
shoe counter, the snack bar and the lockers of the league, then three pairs of lanes with their curved benches, the approach,
the lanes, the pins, and behind them a narrow passage for the mechanic. The sixth lane is closed and its machine is open.

The building is turned 45 degrees. All points here are (d, s, z): d metres into the room from the front wall, s the y of the
building minus SHIFT, z above the floor. In the frame of the building x = FRONT - d, and at_() returns a point in it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import col
import cut
import dff
import flat
import life
import music
import scene
import sets
from place import Place

p = Place('BowlingLV', 'vgnshopnmall02', (2835, 2502), 100040, shared=True)
B = p.building

# ------------------------------------------------------------------------------------------------------------- the measures
F = -5.48                       # our floor; the pavement of the mall is at -5.56
C = F + 3.5                     # ceiling
FRONT = 68.55                   # the inner face of the front wall
PANEL = 68.67                   # the plane of the painted shop front
SIDE_LOW, SIDE_HIGH = -37.8, -26.35
BAY = (-34.46, -28.98)          # the painted shop front that becomes real
BAY_TOP = -2.25
DOOR = -31.72                   # middle of the double door
DOOR_HALF = 0.92                # half of its opening
DEEP = 38.7                     # the back wall
PART, PART_T = 37.25, 0.12      # the wall between the pits and the passage

LANE, GUTTER, CAP = 1.066, 0.235, 0.31
PAIR = 4 * GUTTER + 2 * LANE + CAP
LANES_FROM = -36.55             # the left edge of the first gutter; left of it is the way to the staff door
PAIRS = [LANES_FROM + k * PAIR + PAIR / 2 for k in range(3)]
CENTRES = [c + e * (CAP / 2 + GUTTER + LANE / 2) for c in PAIRS for e in (-1, 1)]
CLOSED = 5
BENCH_D, BENCH_R = 12.0, 1.24
APPROACH, FOUL, HEAD, MASK, PIT = 13.0, 17.4, 35.7, 35.4, 36.75
WOOD_END = PIT
ROW = 0.264


# We write all measures across the room in s, which is the y of the building minus SHIFT.
SHIFT = 65.6


def L(d, s, z=0.0):
    """In the models, which are moved by SHIFT when they are made."""
    return (FRONT - d, s, F + z)


def at_(d, s, z=0.0):
    """In the frame of the building."""
    return (FRONT - d, s + SHIFT, F + z)


def W(d, s, z=0.0):
    return p.world(at_(d, s, z))[0]


def moved(x, y, z):
    return (x, y + SHIFT, z)


def make(m, name, sign=False):
    """p.make for a flat.Model that was built without SHIFT."""
    parts_ = m.parts()
    for q in parts_:
        q.v = q.v + (0, SHIFT, 0)
    if len(m.solid.v):
        m.solid.v = m.solid.v + (0, SHIFT, 0)
    m.solid.boxes = [(b[0], b[1] + SHIFT, b[2], b[3], b[4] + SHIFT, b[5], *b[6:]) for b in m.solid.boxes]
    if sign:
        return p.wall_sign([dff.merge(parts_)], (0, 0, 0), name=name)
    return p.make([dff.merge(parts_)], (0, 0, 0), m.solid, name=name)


def heading(dd, ds):
    """The heading in the game of someone who looks dd deeper into the room and ds towards +s."""
    x, y = (p.world((-dd, ds, 0))[0] - p.world((0, 0, 0))[0])[:2]
    return round(math.degrees(math.atan2(-x, y))) % 360


# ------------------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def text(d, xy, words, face, size, ink, width, anchor='mm'):
    f = font(size, face)
    while d.textlength(words, font=f) > width and size > 8:
        size -= 2
        f = font(size, face)
    d.text(xy, words, font=f, fill=ink, anchor=anchor)


PALETTE = {
    'white': (232, 228, 215), 'cream': (226, 212, 172), 'teal': (62, 130, 128), 'darkteal': (38, 82, 84),
    'orange': (206, 110, 44), 'red': (160, 44, 40), 'mustard': (200, 160, 60), 'brown': (110, 74, 46),
    'darkwood': (74, 48, 32), 'black': (30, 28, 28), 'shadow': (52, 46, 42), 'steel': (150, 154, 158),
    'chrome': (196, 200, 206), 'gold': (206, 172, 74), 'blue': (44, 66, 138), 'green': (50, 112, 62),
    'purple': (92, 48, 118), 'lamp': (255, 248, 218), 'pink': (196, 90, 120), 'gutter': (44, 42, 46),
    'lane': (190, 140, 78), 'skin': (188, 150, 112), 'grey': (108, 106, 104), 'sky': (120, 170, 200),
}


def palette():
    im = Image.new('RGB', (256, 256))
    for i, colour in enumerate(PALETTE.values()):
        x, y = 32 * (i % 8), 32 * (i // 8)
        tile = np.zeros((32, 32, 3)) + colour
        tile *= np.linspace(1.1, 0.9, 32)[None, :, None]
        im.paste(Image.fromarray(tile.clip(0, 255).astype(np.uint8)), (x, y))
    return im


PAINT = p.texture('bw_paint', palette(), plain=True)


def swatch(name):
    i = list(PALETTE).index(name)
    u, v = (i % 8 + 0.5) / 8, (i // 8 + 0.5) / 8
    return lambda pts: np.stack([u + 0.03 * np.sin(pts[:, 0] * 7 + pts[:, 1] * 5), np.full(len(pts), v)], 1)


def carpet():
    """The loud carpet of the 1960s: stars, rings and crooked bars in orange, teal and cream on dark purple."""
    rnd = np.random.default_rng(7)
    size = 512
    im = Image.new('RGB', (size, size), (52, 34, 70))
    d = ImageDraw.Draw(im)
    colours = [(214, 112, 40), (52, 150, 146), (222, 206, 160), (180, 52, 80), (200, 164, 56)]
    for n in range(70):
        x, y = rnd.integers(0, size, 2)
        c = colours[n % 5]
        r = int(rnd.integers(12, 30))
        a = rnd.random() * 6.3
        for dx in (-size, 0, size):
            for dy in (-size, 0, size):
                X, Y = x + dx, y + dy
                if n % 3 == 0:          # a star with four long points
                    pts = [(X + math.cos(a + k * math.pi / 4) * (r if k % 2 == 0 else r / 4),
                            Y + math.sin(a + k * math.pi / 4) * (r if k % 2 == 0 else r / 4)) for k in range(8)]
                    d.polygon(pts, fill=c)
                elif n % 3 == 1:        # a ring
                    d.ellipse([X - r / 2, Y - r / 2, X + r / 2, Y + r / 2], outline=c, width=6)
                else:                   # a crooked bar
                    pts = [(X + math.cos(a) * r, Y + math.sin(a) * r), (X, Y), (X + math.cos(a + 2) * r, Y + math.sin(a + 2) * r)]
                    d.line(pts, fill=c, width=8, joint='curve')
    return p.texture('bw_carpet', im, plain=True)


def boards(name, base, count=16, seed=3):
    """Narrow boards that run along the lane."""
    rnd = np.random.default_rng(seed)
    a = np.zeros((256, 128, 3))
    step = 128 // count
    for k in range(count):
        tone = np.array(base) * (0.9 + 0.18 * rnd.random())
        a[:, k * step:(k + 1) * step] = tone
        a[:, k * step] = tone * 0.72
    grain = rnd.normal(0, 4, (256, 1, 1)) + rnd.normal(0, 3, (256, 128, 1))
    return p.texture(name, Image.fromarray(np.clip(a + grain, 0, 255).astype(np.uint8)), plain=True)


def panelling():
    """Upright wood panels with a dark joint every 25 cm."""
    rnd = np.random.default_rng(11)
    a = np.zeros((128, 128, 3))
    for k in range(4):
        tone = np.array((126, 84, 50)) * (0.9 + 0.2 * rnd.random())
        a[:, k * 32:(k + 1) * 32] = tone
        a[:, k * 32:k * 32 + 2] = tone * 0.5
    a += np.sin(np.arange(128) * 0.9 + rnd.random(128) * 2)[None, :, None] * 5 + rnd.normal(0, 3, (128, 128, 1))
    return p.texture('bw_panel', Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), plain=True)


def plaster():
    rnd = np.random.default_rng(5)
    a = np.array((214, 198, 158)) + rnd.normal(0, 4, (128, 128, 1))
    return p.texture('bw_plaster', Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), plain=True)


CARPET, LANEWOOD, APPWOOD = carpet(), boards('bw_lane', (196, 144, 80)), boards('bw_approach', (222, 180, 118), 8, 4)
WOODWALL, PLASTER = panelling(), plaster()
CEIL = p.texture('whiteceil_int', like=('svvgmid', 'whiteceil_int'))


def numbers():
    """A sheet of small white plates with the numbers 1 to 64: shoe sizes and lockers."""
    im = Image.new('RGB', (512, 512), (228, 220, 196))
    d = ImageDraw.Draw(im)
    for n in range(64):
        x, y = 64 * (n % 8), 64 * (n // 8)
        d.rectangle([x + 2, y + 2, x + 61, y + 61], outline=(120, 92, 50), width=3)
        text(d, (x + 32, y + 33), str(n + 1), 'arialbd', 40, (40, 30, 24), 54)
    return p.texture('bw_numbers', im)


NUMBERS = numbers()


def number_uv(n):
    """Corner coordinates of plate n (from 1): bottom left, bottom right, top right, top left."""
    x, y = ((n - 1) % 8) / 8, ((n - 1) // 8) / 8
    return [(x, y + 0.125), (x + 0.125, y + 0.125), (x + 0.125, y), (x, y)]


TEAMS = [('PIN PUSHERS', 14, 1, 43), ('ALLEY CATS', 12, 3, 37), ('TEN HIGH', 9, 6, 29), ('SPARE PARTS', 6, 9, 20),
         ('GUTTER KINGS', 0, 15, 2)]


def league_board():
    im = Image.new('RGB', (512, 512), (36, 58, 46))
    d = ImageDraw.Draw(im)
    d.rectangle([6, 6, 505, 505], outline=(150, 108, 60), width=12)
    chalk, yellow = (232, 232, 222), (238, 214, 120)
    text(d, (256, 62), 'CREEK LANES LEAGUE', 'arialbd', 42, yellow, 450)
    text(d, (256, 108), 'SEASON 1992  -  THURSDAYS 8 PM', 'arial', 24, chalk, 440)
    for x, head in ((40, 'TEAM'), (330, 'W'), (390, 'L'), (455, 'PTS')):
        text(d, (x, 158), head, 'arialbd', 28, yellow, 90, 'lm' if x == 40 else 'mm')
    d.line([(36, 182), (476, 182)], fill=chalk, width=3)
    for i, (team, won, lost, points) in enumerate(TEAMS):
        y = 220 + i * 52
        text(d, (40, y), team, 'comicbd', 32, chalk, 265, 'lm')
        for x, v in ((330, won), (390, lost), (455, points)):
            text(d, (x, y), str(v), 'comicbd', 32, chalk, 55)
    text(d, (256, 478), 'sign up at the shoe counter', 'comic', 24, chalk, 400)
    return p.texture('bw_league', im)


def menu_board():
    im = Image.new('RGB', (1024, 256), (238, 228, 196))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1023, 62], fill=(160, 44, 40))
    text(d, (512, 32), 'SNACK BAR', 'arialbd', 44, (250, 240, 210), 900)
    left = [('HOT DOG', '1.25'), ('CHEESEBURGER', '2.10'), ('FRIES', '0.90'), ('NACHOS', '1.60')]
    right = [('COFFEE', '0.45'), ('SODA', '0.75'), ('ROOT BEER FLOAT', '1.35'), ('PIE, SLICE', '1.10')]
    for x, rows in ((40, left), (544, right)):
        for i, (what, price) in enumerate(rows):
            y = 96 + i * 42
            text(d, (x, y), what, 'arialbd', 32, (50, 34, 28), 330, 'lm')
            text(d, (x + 440, y), '$' + price, 'arialbd', 32, (50, 34, 28), 100, 'rm')
    return p.texture('bw_menu', im)


def plate(name, size, lines, back, ink, border=True):
    im = Image.new('RGB', size, back)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle([6, 6, size[0] - 7, size[1] - 7], outline=ink, width=6)
    for words, y, high, face in lines:
        text(d, (size[0] / 2, y), words, face, high, ink, size[0] * 0.88)
    return p.texture(name, im)


def mural():
    """The board above the pins: the name of the house between starbursts, one texture for the whole width."""
    im = Image.new('RGB', (1024, 128), (38, 82, 84))
    d = ImageDraw.Draw(im)
    cream, orange = (232, 218, 176), (214, 112, 40)
    d.rectangle([0, 0, 1023, 10], fill=orange)
    d.rectangle([0, 117, 1023, 127], fill=orange)
    for x, y, r in ((70, 64, 46), (200, 40, 20), (260, 88, 28), (764, 40, 28), (826, 90, 20), (954, 64, 46)):
        pts = [(x + math.cos(k * math.pi / 8) * (r if k % 2 == 0 else r / 3.5),
                y + math.sin(k * math.pi / 8) * (r if k % 2 == 0 else r / 3.5)) for k in range(16)]
        d.polygon(pts, fill=cream if r > 30 else orange)
    text(d, (512, 66), 'CREEK LANES', 'ariblk', 82, cream, 420)
    return p.texture('bw_mural', im)


def pin_skin():
    """White with two red bands around the neck. v = 0 is the top of the pin."""
    im = Image.new('RGB', (32, 128), (236, 232, 220))
    d = ImageDraw.Draw(im)
    for z in (0.262, 0.228):
        y = int(128 * (1 - z / 0.38))
        d.rectangle([0, y - 4, 31, y + 3], fill=(178, 36, 34))
    a = np.array(im, float) * np.r_[np.linspace(0.82, 1.06, 16), np.linspace(1.06, 0.82, 16)][None, :, None]
    return p.texture('bw_pin', Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), plain=True)


def score_sheet():
    im = Image.new('RGB', (256, 256), (236, 232, 214))
    d = ImageDraw.Draw(im)
    ink = (40, 60, 120)
    text(d, (128, 22), 'CREEK LANES', 'arialbd', 24, ink, 230)
    for row in range(5):
        y = 46 + row * 40
        d.rectangle([8, y, 247, y + 34], outline=ink, width=2)
        for k in range(10):
            x = 58 + k * 19
            d.line([(x, y), (x, y + 34)], fill=ink, width=1)
            d.rectangle([x + 9, y, x + 18, y + 10], outline=ink)
    for row, (name, marks) in enumerate((('MARGE', '9/X8172X'), ('DEL', 'X729/6-'), ('JUNIOR', '3-5/4'))):
        y = 46 + row * 40
        text(d, (32, y + 18), name, 'comicbd', 13, (30, 30, 30), 46)
        for k, m in enumerate(marks):
            text(d, (64 + k * 19, y + 22), m, 'comic', 17, (30, 30, 30), 18)
    return p.texture('bw_score', im)


LEAGUE, MENU, MURAL, PIN, SCORE = league_board(), menu_board(), mural(), pin_skin(), score_sheet()
SHIRTNAMES = [plate('bw_shirt%d' % i, (256, 128), [(words, 64, 46, 'ariblk')], back, ink, False) for i, (words, back, ink) in enumerate(
    (('PIN PUSHERS', PALETTE['teal'], PALETTE['cream']), ('ALLEY CATS', PALETTE['red'], PALETTE['cream']),
     ('GUTTER KINGS', PALETTE['mustard'], PALETTE['black'])))]
CLOSED_SIGN = plate('bw_closed', (256, 128), [('LANE 6', 42, 44, 'arialbd'), ('CLOSED', 90, 44, 'arialbd')],
                    (236, 230, 208), (150, 34, 30))
STAFF_SIGN = plate('bw_staff', (256, 64), [('STAFF ONLY', 33, 36, 'arialbd')], (236, 230, 208), (40, 40, 44))
SHOE_SIGN = plate('bw_shoes', (512, 128), [('SHOE RENTAL  $1.00', 46, 46, 'arialbd'), ('socks on, street shoes left here', 96, 28, 'arial')],
                  (38, 82, 84), (236, 224, 184))
TROPHY_SIGN = plate('bw_trophy', (512, 64), [('HOUSE CHAMPIONS 1961 - 1991', 33, 36, 'arialbd')], (206, 172, 74), (50, 34, 20))
CALENDAR = plate('bw_cal', (256, 256), [('A.C. PARTS', 40, 30, 'arialbd'), ('PINSETTER SERVICE', 74, 22, 'arial'),
                                        ('AUGUST 1992', 130, 30, 'arialbd'), ('oil lane 1-6 daily', 190, 26, 'comic'),
                                        ('belt for no. 6 - ordered', 226, 22, 'comic')], (232, 226, 204), (40, 40, 60))
NEON = plate('bw_front', (1024, 256), [('CREEK LANES', 100, 128, 'ariblk'), ('BOWLING  -  SNACK BAR  -  SINCE 1961', 206, 44, 'arialbd')],
             (38, 82, 84), (246, 228, 170))
OPEN_SIGN = plate('bw_hours', (256, 256), [('OPEN', 58, 62, 'arialbd'), ('NOON TO 11 PM', 130, 30, 'arialbd'),
                                           ('LEAGUE NIGHT', 188, 30, 'arial'), ('THURSDAY', 222, 30, 'arial')],
                  (236, 230, 208), (38, 82, 84))


# ------------------------------------------------------------------------------------------------------------- helpers
def box(m, d0, d1, s0, s1, z0, z1, colour, solid=False, light=(182, 128), skip=(), texture=PAINT, uv=None):
    """A box between two depths, two places across and two heights. skip: 'front' (towards the door), 'back', 'low' and 'high' (s),
    'under', 'top'."""
    lo, hi = L(d1, s0, z0), L(d0, s1, z1)
    names = {(0, -1): 'back', (0, 1): 'front', (1, -1): 'low', (1, 1): 'high', (2, -1): 'under', (2, 1): 'top'}
    for axis in range(3):
        a, b = [i for i in range(3) if i != axis]
        for value, side in ((lo[axis], -1), (hi[axis], 1)):
            if names[axis, side] in skip or axis == 2 and side < 0 and z0 < 1.1:
                continue
            c = np.full((4, 3), value, float)
            c[:, a] = [lo[a], hi[a], hi[a], lo[a]]
            c[:, b] = [lo[b], lo[b], hi[b], hi[b]]
            facing = np.zeros(3)
            facing[axis] = side
            k = 1.0 if axis == 2 else (0.86 if axis == 1 else 0.93)
            m.face(c, facing, texture, uv or swatch(colour), (int(light[0] * k), int(light[1] * k)))
    if solid:
        solid_box(m, d0, d1, s0, s1, z0, z1)


def solid_box(m, d0, d1, s0, s1, z0, z1):
    lo, hi = L(d1, s0, z0), L(d0, s1, z1)
    m.solid.boxes.append((*map(float, lo), *map(float, hi), 4, 0, 0, 0))


def quad(m, points, facing, texture, uv, light=(182, 128), solid=False):
    """points and facing in (d, s, z). uv: a colour of the palette, or four texture points."""
    pts = [L(*q) for q in points]
    f = (-facing[0], facing[1], facing[2])
    if isinstance(uv, str):
        mapping = swatch(uv)
    else:
        table = {tuple(np.round(q, 4)): t for q, t in zip(pts, uv)}
        mapping = lambda x, table=table: np.array([table[tuple(np.round(q, 4))] for q in x])
    m.face(pts, f, texture, mapping, light, solid)


def card(m, d, s0, s1, z0, z1, texture, facing=-1, uv=(0, 0, 1, 1), light=(196, 150)):
    """A picture on a wall across the room, at depth d. facing -1: seen from the door side."""
    left, right = (s0, s1) if facing < 0 else (s1, s0)
    u0, v0, u1, v1 = uv
    quad(m, [(d, left, z0), (d, right, z0), (d, right, z1), (d, left, z1)], (facing, 0, 0), texture,
         [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light)


def number_uv(n):
    """Where the number n (1 to 64) is on the NUMBERS texture."""
    u, v = (n - 1) % 8 / 8, (n - 1) // 8 / 8
    return (u, v, u + 0.125, v + 0.125)


def side_card(m, s, d0, d1, z0, z1, texture, facing, uv=(0, 0, 1, 1), light=(196, 150)):
    """A picture on a wall along the room, at s. facing: towards +s (1) or -s (-1)."""
    left, right = (d1, d0) if facing < 0 else (d0, d1)
    u0, v0, u1, v1 = uv
    quad(m, [(left, s, z0), (right, s, z0), (right, s, z1), (left, s, z1)], (0, facing, 0), texture,
         [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light)


def lathe(m, at, profile, colour, sides=8, light=(190, 134), texture=PAINT, height=None):
    """A turned shape at (d, s, z): profile is a list of (radius, height) from the bottom up. With `height`, the texture goes
    around once and from top (v=0) to bottom."""
    base = np.array(L(*at), float)
    ang = np.linspace(0, 2 * math.pi, sides + 1)
    for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
        for i, (a, b) in enumerate(zip(ang, ang[1:])):
            ring = [base + (r * math.cos(t), r * math.sin(t), z) for r, z, t in ((r0, z0, a), (r0, z0, b), (r1, z1, b), (r1, z1, a))]
            uvs = [(i / sides, z0), (i / sides + 1 / sides, z0), (i / sides + 1 / sides, z1), (i / sides, z1)]
            keep = [k for k in range(4) if k == 0 or np.linalg.norm(ring[k] - ring[k - 1]) > 1e-4]
            if len(keep) == 4 and np.linalg.norm(ring[3] - ring[0]) < 1e-4:
                keep = keep[:3]
            if len(keep) < 3:
                continue
            mid = (a + b) / 2
            facing = np.array([math.cos(mid) * (z1 - z0), math.sin(mid) * (z1 - z0), r0 - r1])
            if np.linalg.norm(facing) < 1e-6:
                continue
            k = 0.74 + 0.26 * abs(math.cos(mid - 0.8))
            if height:
                table = {tuple(np.round(ring[j], 4)): (uvs[j][0], min(0.996, max(0.004, 1 - uvs[j][1] / height))) for j in keep}
                mapping = lambda x, table=table: np.array([table[tuple(np.round(q, 4))] for q in x])
            else:
                mapping = swatch(colour)
            m.face([ring[j] for j in keep], facing, texture, mapping, (int(light[0] * k), int(light[1] * k)))


def ball_pictures():
    """One upright strip for each colour, which goes once around a ball. The shade and the shine are painted in it, so that the
    faces of the ball do not show as steps of light."""
    im = Image.new('RGB', (64 * len(BALLS), 256))
    y, x = np.mgrid[0:256, 0:64]
    around = 0.88 + 0.12 * np.cos(2 * math.pi * x / 64)
    down = np.interp(y / 255, (0, 0.5, 1), (1.14, 1.0, 0.56))
    shine = np.exp(-(((x - 12) / 6) ** 2 + ((y - 62) / 20) ** 2))
    for i, colour in enumerate(BALLS):
        a = np.array(PALETTE[colour]) * (around * down)[..., None]
        a = a + shine[..., None] * (235 - a) * 0.8
        strip = Image.fromarray(a.clip(0, 255).astype(np.uint8))
        d = ImageDraw.Draw(strip)
        for cx, cy in ((36, 40), (49, 40), (42, 72)):       # the finger holes
            d.ellipse((cx - 4, cy - 8, cx + 4, cy + 8), fill=(14, 12, 12))
        im.paste(strip, (64 * i, 0))
    return im


BALLS = ('red', 'blue', 'green', 'purple', 'black', 'orange', 'teal', 'pink', 'mustard')
BALL = p.texture('bw_balls', ball_pictures().resize((512, 128), Image.LANCZOS), plain=True)


def ball(m, d, s, z, colour, r=0.108):
    # The poles are pulled in and the rings beside them pushed out: with so few faces a true sphere looks pointed.
    centre = np.array(L(d, s, z), float)
    start = 2.4 * d + 1.7 * s           # the finger holes of the balls in a row look to different sides
    around, column = np.linspace(0, 1, 11), BALLS.index(colour)
    heights = np.radians((-90, -45, 0, 45, 90))
    for low, high in zip(heights, heights[1:]):
        for a, b in zip(around, around[1:]):
            corners = [(a, low), (b, low), (b, high), (a, high)]
            if low < -1.5:
                corners = [(a, low), (b, high), (a, high)]
            elif high > 1.5:
                corners = corners[:3]
            points = [centre + r * (0.91 if abs(v) > 1.5 else 1.04 if v else 1.0) * np.array((math.cos(v) * math.cos(start + 2 * math.pi * u), math.cos(v) * math.sin(start + 2 * math.pi * u),
                                             math.sin(v))) for u, v in corners]
            table = {tuple(np.round(q, 4)): ((column + 0.08 + 0.84 * u) / len(BALLS), 0.5 - 0.48 * v / (math.pi / 2)) for q, (u, v) in zip(points, corners)}
            m.face(points, sum(points) / len(points) - centre, BALL, lambda x, table=table: np.array([table[tuple(np.round(q, 4))] for q in x]),
                   (206, 156))


def rod(m, a, b, width, colour, light=(190, 134), caps=False):
    """A square bar between two points (d, s, z)."""
    a, b = np.array(L(*a), float), np.array(L(*b), float)
    along = b - a
    along /= np.linalg.norm(along)
    u = np.cross(along, (0, 0, 1) if abs(along[2]) < 0.9 else (1, 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(along, u)
    ring = [u * width / 2 + v * width / 2, -u * width / 2 + v * width / 2, -u * width / 2 - v * width / 2, u * width / 2 - v * width / 2]
    for i in range(4):
        j = (i + 1) % 4
        m.face([a + ring[i], a + ring[j], b + ring[j], b + ring[i]], ring[i] + ring[j], PAINT, swatch(colour), light)
    if caps:
        for end, way in ((a, -along), (b, along)):
            m.face([end + corner for corner in ring], way, PAINT, swatch(colour), light)


def game(number, d, s, z=0.0, spin=0, solid=False, front=None):
    """A model of the game with the middle of its footprint at (d, s) and its lowest point at z. spin: degrees counter-clockwise
    from the way it stands in the frame of the building."""
    thing = p.add(number, (0, 0, 0))
    turn = sets.turn(spin)
    v = np.vstack([q.v for q in thing.parts]) @ turn
    low, high = v.min(0), v.max(0)
    move = np.array(L(d, s, z)) - ((low + high) / 2 * (1, 1, 0) + (0, 0, low[2]))
    thing.position = p.world(move + (0, SHIFT, 0))[0]
    thing.rows = turn @ B.rows
    thing.box = low + move, high + move
    if solid:
        things.solid.boxes.append((*map(float, thing.box[0]), *map(float, thing.box[1]), 4, 0, 0, 0))
    return thing


shell, lanes, things, small, glass = (flat.Model(p) for _ in range(5))

# ------------------------------------------------------------------------------------------------------------- the building
low, high = moved(68.45, BAY[0], -5.75), moved(68.8, BAY[1], BAY_TOP)
parts = [cut.part(q, low, high) for q in B.parts]
solid = B.collision
solid = cut.collision(solid, moved(FRONT - DEEP - 0.15, SIDE_LOW - 0.1, F + 0.03), moved(68.6, SIDE_HIGH + 0.1, C + 0.06))
solid = cut.collision(solid, moved(68.4, BAY[0], F + 0.03), moved(69.2, BAY[1], BAY_TOP))
p.change_building(parts, solid)

# ------------------------------------------------------------------------------------------------------------- floor, ceiling, walls
W0, W1 = SIDE_LOW, SIDE_HIGH


def floor(m, d0, d1, s0, s1, texture, per_metre, z=0.0, light=(172, 122)):
    m.rect(2, F + z, (FRONT - d1, s0), (FRONT - d0, s1), 1, texture, uv=per_metre, light=light)


floor(shell, 0, APPROACH, W0, W1, CARPET, 0.45)
floor(shell, APPROACH, PART, W0, LANES_FROM, CARPET, 0.45)
floor(shell, APPROACH, PART, LANES_FROM + 3 * PAIR, W1, WOODWALL, 0.8)
quad(shell, [(PART, W0, 0), (DEEP, W0, 0), (DEEP, W1, 0), (PART, W1, 0)], (0, 0, 1), PAINT, 'steel', (70, 55))
# One flat floor to walk on, also over the gutters.
shell.collide(np.array([L(0, W0), L(DEEP, W0), L(DEEP, W1), L(0, W1)]), both=False)
shell.solid.add_faces(np.array([L(0, W0), L(DEEP, W0), L(DEEP, W1), L(0, W1)]), np.array([(2, 1, 0), (3, 2, 0)]), 4)

# ceiling
shell.rect(2, C, (FRONT - DEEP, W0), (FRONT, W1), -1, CEIL, uv=0.4, light=(150, 118))
shell.collide(np.array([L(0, W0, 3.5), L(0, W1, 3.5), L(DEEP, W1, 3.5), L(DEEP, W0, 3.5)]))

BAY_H = BAY_TOP - F


def wall_long(s, facing, d0, d1, wood=1.15, light=(176, 124)):
    """A side wall: wood panels below, painted plaster above, and a rail between them."""
    span = (FRONT - d1, FRONT - d0)
    shell.wall(1, s, span, F + wood, facing, WOODWALL, uv=1.0, base=F, light=light, v=(F, F + wood))
    shell.wall(1, s, span, C, facing, PLASTER, uv=0.7, base=F + wood, light=light)
    box(shell, d0, d1, min(s, s + facing * 0.02), max(s, s + facing * 0.02), wood, wood + 0.06, 'orange',
        skip=('front', 'back', 'low' if facing > 0 else 'high'))


wall_long(W0, 1, 0, PART)
wall_long(W1, -1, 0, PART)
for s, f in ((W0, 1), (W1, -1)):
    shell.wall(1, s, (FRONT - DEEP, FRONT - PART), C, f, PLASTER, uv=0.7, base=F, light=(110, 90))
shell.wall(0, FRONT - DEEP, (W0, W1), C, 1, PLASTER, uv=0.7, base=F, light=(110, 90))
# the front wall, with the shop front as a hole
HOLE = (BAY[0], BAY[1], F, BAY_TOP)
shell.wall(0, FRONT, (W0, W1), F + 1.15, -1, WOODWALL, [HOLE], v=(F, F + 1.15), uv=1.0, base=F)
shell.wall(0, FRONT, (W0, W1), C, -1, PLASTER, [HOLE], uv=0.7, base=F + 1.15)
# The sides and the top of the shop front, up to the painted plane; from there to the street the building has them already.
for y, f in ((BAY[0], 1), (BAY[1], -1)):
    back = FRONT - (68.8 if f > 0 else PANEL)     # the building has its own face from there on
    quad(shell, [(0, y, 0), (back, y, 0), (back, y, BAY_H), (0, y, BAY_H)], (0, f, 0), PAINT, 'steel', (178, 126))
    shell.collide(np.array([(FRONT, y, F), (69.0, y, F), (69.0, y, BAY_TOP), (FRONT, y, BAY_TOP)]), both=True)
quad(shell, [(0, BAY[0], BAY_H), (FRONT - PANEL, BAY[0], BAY_H), (FRONT - PANEL, BAY[1], BAY_H), (0, BAY[1], BAY_H)], (0, 0, -1), PAINT, 'steel', (150, 110))
# the threshold
quad(shell, [(0, BAY[0], 0), (FRONT - 69.0, BAY[0], 0), (FRONT - 69.0, BAY[1], 0), (0, BAY[1], 0)], (0, 0, 1), PAINT, 'steel', (170, 120), True)
quad(shell, [(FRONT - 69.0, BAY[0], -0.09), (FRONT - 69.0, BAY[1], -0.09), (FRONT - 69.0, BAY[1], 0), (FRONT - 69.0, BAY[0], 0)], (-1, 0, 0), PAINT,
     'steel', (160, 110))

# the wall between the pits and the passage, with the staff door and the hatch behind lane 6
STAFF = (W0 + 0.13, W0 + 1.02)
HATCH = (CENTRES[CLOSED] - 0.55, CENTRES[CLOSED] + 0.55)
STAFF_HOLE = (STAFF[0], STAFF[1], F, F + 2.07)
HATCH_HOLE = (HATCH[0], HATCH[1], F + 0.35, F + 1.55)
for x, f in ((FRONT - PART - PART_T, -1), (FRONT - PART, 1)):
    shell.wall(0, x, (W0, W1), C, f, PLASTER, [STAFF_HOLE, HATCH_HOLE], uv=0.7, base=F)
for y0, y1, z0, z1 in (STAFF_HOLE, HATCH_HOLE):      # the sides of the two openings
    x0, x1 = FRONT - PART - PART_T, FRONT - PART
    for y, f in ((y0, 1), (y1, -1)):
        shell.face([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], (0, f, 0), WOODWALL, lambda pts: np.stack([pts[:, 0] * 2, -pts[:, 2]], 1), solid=True)
    for z, f in ((z1, -1), (z0, 1)):
        if z > F + 0.01:
            shell.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, f), WOODWALL, lambda pts: np.stack([pts[:, 1], pts[:, 0] * 2], 1), solid=True)

# ------------------------------------------------------------------------------------------------------------- the shop front
FX = PANEL - 0.02


def bar(s0, s1, z0, z1):
    box(glass, FRONT - (FX + 0.025), FRONT - (FX - 0.025), s0, s1, z0, z1, 'chrome', light=(178, 126))


def pane(s0, s1, z0, z1):
    for side in (-1, 1):
        glass.face([(FX, s0, F + z0), (FX, s1, F + z0), (FX, s1, F + z1), (FX, s0, F + z1)], (side, 0, 0), flat.GLASS,
                   lambda pts: pts[:, 1:] * 0.1)
    for tri in (np.array([(0, 1, 2), (0, 2, 3)]), np.array([(2, 1, 0), (3, 2, 0)])):
        glass.solid.add_faces(np.array([(FX, s0, F + z0), (FX, s1, F + z0), (FX, s1, F + z1), (FX, s0, F + z1)]), tri, 45)


DOOR_L, DOOR_R = DOOR - DOOR_HALF, DOOR + DOOR_HALF
for y0, y1 in ((BAY[0], DOOR_L - 0.07), (DOOR_R + 0.07, BAY[1])):
    bar(y0, y0 + 0.06, 0, BAY_H)
    bar(y1 - 0.06, y1, 0, BAY_H)
    for z0, z1 in ((0.0, 0.1), (1.0, 1.05), (2.07, 2.13), (BAY_H - 0.07, BAY_H)):
        bar(y0 + 0.06, y1 - 0.06, z0, z1)
    pane(y0 + 0.06, y1 - 0.06, 0.1, BAY_H - 0.07)
for y in (DOOR_L - 0.035, DOOR_R + 0.035):
    bar(y - 0.035, y + 0.035, 0, BAY_H)
bar(DOOR_L, DOOR_R, 2.07, 2.17)
bar(DOOR_L, DOOR_R, BAY_H - 0.07, BAY_H)
bar(DOOR - 0.025, DOOR + 0.025, 2.17, BAY_H - 0.07)
pane(DOOR_L, DOOR - 0.025, 2.17, BAY_H - 0.07)
pane(DOOR + 0.025, DOOR_R, 2.17, BAY_H - 0.07)
# the hours, on the inside of the left window, seen from the street
for side, s0, s1 in ((1, BAY[0] + 0.5, BAY[0] + 1.02),):
    quad(glass, [(FRONT - FX - 0.012, s0, 1.25), (FRONT - FX - 0.012, s1, 1.25), (FRONT - FX - 0.012, s1, 1.77), (FRONT - FX - 0.012, s0, 1.77)],
         (-1, 0, 0), OPEN_SIGN, [(0, 1), (1, 1), (1, 0), (0, 0)], (200, 160))
    quad(things, [(FRONT - FX - 0.006, s0, 1.25), (FRONT - FX - 0.006, s1, 1.25), (FRONT - FX - 0.006, s1, 1.77),
                                      (FRONT - FX - 0.006, s0, 1.77)], (1, 0, 0), PAINT, 'cream', (190, 140))

# ------------------------------------------------------------------------------------------------------------- the lanes
def strip(m, d0, d1, s0, s1, z, texture, v_per_metre=0.5, light=(186, 132)):
    """A flat strip of wood along the lane: the boards run with d."""
    quad(m, [(d0, s0, z), (d1, s0, z), (d1, s1, z), (d0, s1, z)], (0, 0, 1), texture,
         [(0, d0 * v_per_metre), (0, d1 * v_per_metre), (1, d1 * v_per_metre), (1, d0 * v_per_metre)], light)


def gutter(m, s0, s1, d0, d1):
    quad(m, [(d0, s0, -0.06), (d1, s0, -0.06), (d1, s1, -0.06), (d0, s1, -0.06)], (0, 0, 1), PAINT, 'gutter', (170, 120))
    for y, f in ((s0, 1), (s1, -1)):
        quad(m, [(d0, y, -0.06), (d1, y, -0.06), (d1, y, 0), (d0, y, 0)], (0, f, 0), PAINT, 'grey', (170, 120))
    quad(m, [(d0, s0, -0.06), (d0, s1, -0.06), (d0, s1, 0), (d0, s0, 0)], (1, 0, 0), PAINT, 'shadow')


strip(lanes, APPROACH, FOUL, LANES_FROM, LANES_FROM + 3 * PAIR, 0.0, APPWOOD, 0.5)
for i, c in enumerate(CENTRES):
    strip(lanes, FOUL, WOOD_END, c - LANE / 2, c + LANE / 2, 0.0, LANEWOOD, 0.4)
    for y0, y1 in ((c - LANE / 2 - GUTTER, c - LANE / 2), (c + LANE / 2, c + LANE / 2 + GUTTER)):
        gutter(lanes, y0, y1, FOUL, WOOD_END)
    # the seven arrows, the dots before them and the dots of the approach
    for k in range(-3, 4):
        d = 22.4 - abs(k) * 0.16
        y = c + k * 0.135
        quad(lanes, [(d, y - 0.032, 0.002), (d, y + 0.032, 0.002), (d + 0.17, y, 0.002)], (0, 0, 1), PAINT, 'red' if k == 0 else 'darkwood')
    for d, ys in ((FOUL + 2.1, (-0.39, -0.26, -0.13, 0.13, 0.26, 0.39)), (13.6, (-0.27, -0.135, 0, 0.135, 0.27)),
                  (15.1, (-0.27, -0.135, 0, 0.135, 0.27))):
        for y in ys:
            quad(lanes, [(d, c + y - 0.02, 0.002), (d, c + y + 0.02, 0.002), (d + 0.045, c + y, 0.002)], (0, 0, 1), PAINT, 'darkwood')
    # the foul line
    quad(lanes, [(FOUL - 0.06, c - LANE / 2, 0.003), (FOUL, c - LANE / 2, 0.003), (FOUL, c + LANE / 2, 0.003), (FOUL - 0.06, c + LANE / 2, 0.003)],
         (0, 0, 1), PAINT, 'black')
    quad(lanes, [(PIT, c - LANE / 2, -0.06), (PIT, c + LANE / 2, -0.06), (PIT, c + LANE / 2, 0), (PIT, c - LANE / 2, 0)], (1, 0, 0), PAINT, 'black')
    # the black cushion at the back of the pit
    if i != CLOSED:
        card_y = (c - LANE / 2 - GUTTER, c + LANE / 2 + GUTTER)
        quad(lanes, [(PART - 0.01, card_y[0], -0.06), (PART - 0.01, card_y[1], -0.06), (PART - 0.01, card_y[1], 0.75), (PART - 0.01, card_y[0], 0.75)],
             (-1, 0, 0), PAINT, 'black', (120, 90))
quad(lanes, [(PIT, LANES_FROM, -0.06), (PART, LANES_FROM, -0.06), (PART, LANES_FROM + 3 * PAIR, -0.06), (PIT, LANES_FROM + 3 * PAIR, -0.06)],
     (0, 0, 1), PAINT, 'black', (90, 70))
quad(lanes, [(PART - 0.002, LANES_FROM, -0.06), (PART - 0.002, LANES_FROM + 3 * PAIR, -0.06), (PART - 0.002, LANES_FROM + 3 * PAIR, 0),
             (PART - 0.002, LANES_FROM, 0)], (-1, 0, 0), PAINT, 'black', (90, 70))
for y, f in ((LANES_FROM, 1), (LANES_FROM + 3 * PAIR, -1)):
    quad(lanes, [(PIT, y, -0.06), (PART, y, -0.06), (PART, y, 0), (PIT, y, 0)], (0, f, 0), PAINT, 'black', (90, 70))
# the raised caps between the two lanes of each pair, and the boards between the pairs
for c in PAIRS:
    box(lanes, APPROACH + 0.5, WOOD_END, c - CAP / 2, c + CAP / 2, 0.0, 0.05, 'darkwood')
for c in [PAIRS[0] - PAIR / 2] + [c + PAIR / 2 for c in PAIRS]:
    edge0, edge1 = max(c - 0.02, LANES_FROM), min(c + 0.02, LANES_FROM + 3 * PAIR)
    box(lanes, FOUL, MASK, edge0, edge1, 0.0, 0.03, 'darkwood')
    box(lanes, MASK - 0.1, PART, edge0, edge1, 0.0, 0.4, 'darkteal', solid=True)       # the walls between the pin decks

# ------------------------------------------------------------------------------------------------------------- pins
PIN_SHAPE = [(0.036, 0.0), (0.06, 0.11), (0.026, 0.25), (0.035, 0.32), (0.0, 0.38)]


def pin(m, d, s, z=0.0):
    lathe(m, (d, s, z), PIN_SHAPE, 'white', 6, (222, 170), PIN, height=0.38)


def lying_pin(m, d, s, turn):
    """A pin on its side with its middle at (d, s). turn: the way its head points, from the d axis, in radians."""
    middle = np.array(L(d, s, 0.061), float)
    axis = np.array((-math.cos(turn), math.sin(turn), 0.0))
    side, up = np.array((math.sin(turn), math.cos(turn), 0.0)), np.array((0.0, 0.0, 1.0))
    ang = np.linspace(0, 2 * math.pi, 7)
    for (r0, h0), (r1, h1) in zip(PIN_SHAPE, PIN_SHAPE[1:]):
        for i, (a, b) in enumerate(zip(ang, ang[1:])):
            ring = [middle + axis * (h - 0.19) + r * (math.cos(t) * side + math.sin(t) * up) for r, h, t in
                    ((r0, h0, a), (r0, h0, b), (r1, h1, b), (r1, h1, a))]
            uvs = np.array([(j / 6, min(0.996, max(0.004, 1 - h / 0.38))) for j, h in ((i, h0), (i + 1, h0), (i + 1, h1), (i, h1))])
            keep = [0, 1, 2, 3] if r1 else [0, 1, 2]
            mid = (a + b) / 2
            facing = (math.cos(mid) * side + math.sin(mid) * up) * (h1 - h0) + axis * (r0 - r1)
            table = {tuple(np.round(ring[j], 4)): uvs[j] for j in keep}
            m.face([ring[j] for j in keep], facing, PIN, lambda x, table=table: np.array([table[tuple(np.round(q, 4))] for q in x]), (210, 160))
    end = [middle - axis * 0.19 + PIN_SHAPE[0][0] * (math.cos(t) * side + math.sin(t) * up) for t in ang[:-1]]
    m.face(end, -axis, PAINT, swatch('cream'), (200, 150))


for i, c in enumerate(CENTRES):
    if i == CLOSED:
        continue
    standing = [(row, k) for row in range(4) for k in range(row + 1)]
    for row, k in standing:
        if (i, row, k) in ((1, 3, 0), (3, 2, 1), (3, 3, 3), (3, 3, 2)):      # a frame that is half played
            continue
        pin(small, HEAD + row * ROW, c + (k - row / 2) * 0.305)
    solid_box(small, HEAD - 0.07, HEAD + 3 * ROW + 0.07, c - 0.53, c + 0.53, 0.0, 0.38)
ball(small, 26.4, CENTRES[3] - 0.1, 0.108, 'blue')

# ------------------------------------------------------------------------------------------------------------- above the pins
MZ0, MZ1 = 0.95, 1.95
width = 3 * PAIR
for k, c in enumerate(PAIRS):
    left, right = c - PAIR / 2, c + PAIR / 2
    if k == 2:
        right = c - CAP / 2                        # the panel before lane 6 has come off
    share = lambda y: (y - LANES_FROM) / width
    card(things, MASK, left, right, MZ0, MZ1, MURAL, uv=(share(left), 0, share(right), 1), light=(214, 190))
    quad(things, [(MASK + 0.02, left, MZ0), (MASK + 0.02, right, MZ0), (MASK + 0.02, right, MZ1), (MASK + 0.02, left, MZ1)],
         (1, 0, 0), PAINT, 'shadow', (100, 80))
    box(things, MASK - 0.03, MASK + 0.02, left, right, MZ0 - 0.05, MZ0, 'chrome')
    # a tube under the board lights the pins
    quad(things, [(MASK + 0.04, left, MZ0 - 0.04), (MASK + 0.2, left, MZ0 - 0.04), (MASK + 0.2, right, MZ0 - 0.04),
                  (MASK + 0.04, right, MZ0 - 0.04)], (0, 0, -1), PAINT, 'lamp', (255, 255))
    quad(things, [(MASK + 0.04, left, MZ0 - 0.039), (MASK + 0.2, left, MZ0 - 0.039), (MASK + 0.2, right, MZ0 - 0.039),
                  (MASK + 0.04, right, MZ0 - 0.039)], (0, 0, 1), PAINT, 'shadow', (100, 80))
dark = CENTRES[CLOSED] - LANE / 2 - GUTTER
quad(things, [(PART - 0.006, LANES_FROM, -0.06), (PART - 0.006, dark, -0.06), (PART - 0.006, dark, MZ1), (PART - 0.006, LANES_FROM, MZ1)],
     (-1, 0, 0), PAINT, 'black', (90, 70))
# above the board, up to the ceiling, over all six lanes
quad(things, [(MASK, LANES_FROM, MZ1), (MASK, W1, MZ1), (MASK, W1, 3.5), (MASK, LANES_FROM, 3.5)], (-1, 0, 0), PAINT, 'darkteal', (150, 110))
quad(things, [(MASK + 0.02, LANES_FROM, MZ1), (MASK + 0.02, W1, MZ1), (MASK + 0.02, W1, 3.5), (MASK + 0.02, LANES_FROM, 3.5)],
     (1, 0, 0), PAINT, 'shadow', (100, 80))
box(things, MASK - 0.02, MASK, LANES_FROM, W1, MZ1, MZ1 + 0.06, 'orange')
solid_box(things, MASK - 0.02, MASK + 0.04, LANES_FROM, CENTRES[CLOSED] - LANE / 2 - GUTTER, MZ0, MZ1)
solid_box(things, MASK - 0.02, MASK + 0.04, LANES_FROM, W1, MZ1, 3.5)
for y in [LANES_FROM + 0.03] + [c - PAIR / 2 for c in PAIRS[1:]]:
    box(things, MASK - 0.01, MASK + 0.05, y - 0.03, y + 0.03, 0.0, MZ1, 'darkteal')
    solid_box(things, MASK - 0.02, MASK + 0.06, y - 0.04, y + 0.04, 0.0, MZ1)
# the lane numbers hang over the foul line
for i, c in enumerate(CENTRES):
    card(things, FOUL + 0.2, c - 0.16, c + 0.16, 2.72, 3.04, NUMBERS, uv=(i % 8 / 8, 0, i % 8 / 8 + 0.125, 0.125))
    card(things, FOUL + 0.22, c - 0.16, c + 0.16, 2.72, 3.04, PAINT, facing=1, uv=(0.3, 0.02, 0.31, 0.03))
    rod(things, (FOUL + 0.21, c, 3.04), (FOUL + 0.21, c, 3.5), 0.02, 'chrome')

# ------------------------------------------------------------------------------------------------------------- the open machine of lane 6
c = CENTRES[CLOSED]
for d in (MASK + 0.12, PART - 0.12):
    for y in (c - 0.66, c + 0.66):
        box(things, d - 0.03, d + 0.03, y - 0.03, y + 0.03, 0.0, 1.6, 'grey', solid=True)
    box(things, d - 0.03, d + 0.03, c - 0.66, c + 0.66, 1.5, 1.56, 'grey')
for y in (c - 0.66, c + 0.66):
    box(things, MASK + 0.12, PART - 0.12, y - 0.03, y + 0.03, 1.5, 1.56, 'grey')
# the table with its ten cups, the motor, the wheels and the belt
box(things, HEAD - 0.12, HEAD + 3 * ROW + 0.1, c - 0.55, c + 0.55, 0.92, 0.97, 'mustard', light=(196, 140), solid=True)
for row in range(4):
    for k in range(row + 1):
        lathe(things, (HEAD + row * ROW, c + (k - row / 2) * 0.305, 0.80), [(0.045, 0.0), (0.07, 0.12)], 'chrome', 6)
for y in (c - 0.3, c + 0.3):
    rod(things, (HEAD + 0.4, y, 0.97), (HEAD + 0.4, y, 1.5), 0.05, 'chrome')
for d in (HEAD + 0.4, HEAD + 0.75):
    box(things, d - 0.03, d + 0.03, c - 0.66, c + 0.66, 1.5, 1.56, 'grey')
box(things, HEAD + 0.55, HEAD + 0.95, c - 0.45, c - 0.05, 1.56, 1.82, 'green')
for d, z, r in ((HEAD + 0.75, 1.69, 0.13), (HEAD + 0.1, 1.53, 0.2)):
    a = np.linspace(0, 2 * math.pi, 11)
    for u, v in zip(a, a[1:]):
        quad(things, [(d, c, z), (d + r * math.cos(u), c, z + r * math.sin(u)), (d + r * math.cos(v), c, z + r * math.sin(v))],
             (0, -1, 0), PAINT, 'steel')
        quad(things, [(d, c, z), (d + r * math.cos(u), c, z + r * math.sin(u)), (d + r * math.cos(v), c, z + r * math.sin(v))],
             (0, 1, 0), PAINT, 'steel')
rod(things, (HEAD + 0.75, c, 1.82), (HEAD + 0.1, c, 1.73), 0.04, 'black', caps=True)
rod(things, (HEAD + 0.75, c, 1.56), (HEAD + 0.1, c, 1.33), 0.04, 'black', caps=True)
for d, y, turn in ((HEAD - 0.6, c + 0.25, 0.65), (HEAD + 0.2, c - 0.2, 2.3), (HEAD + 0.55, c + 0.3, -0.4)):     # pins that lie about
    lying_pin(small, d, y, turn)
# the board that came off leans against the side wall
quad(things, [(33.2, W1 - 0.24, 0.0), (34.6, W1 - 0.24, 0.0), (34.6, W1 - 0.03, 1.0), (33.2, W1 - 0.24 + 0.21, 1.0)], (0, -1, 0.2),
     PAINT, 'darkteal')
# a toolbox, a rag and the sign at the foul line
box(things, 34.3, 34.75, c - 0.42, c - 0.2, 0.0, 0.18, 'red', solid=True)
rod(things, (34.33, c - 0.31, 0.24), (34.72, c - 0.31, 0.24), 0.025, 'chrome')
for d in (34.34, 34.71):
    rod(things, (d, c - 0.31, 0.18), (d, c - 0.31, 0.25), 0.025, 'chrome')
quad(things, [(34.0, c + 0.05, 0.004), (34.25, c - 0.05, 0.004), (34.4, c + 0.2, 0.004), (34.1, c + 0.3, 0.004)], (0, 0, 1), PAINT, 'pink')
for y in (c - 0.3, c + 0.3):
    box(things, FOUL - 0.14, FOUL - 0.1, y - 0.015, y + 0.015, 0.0, 0.75, 'chrome')
    box(things, FOUL - 0.2, FOUL - 0.04, y - 0.08, y + 0.08, 0.0, 0.025, 'black')
box(things, FOUL - 0.135, FOUL - 0.11, c - 0.31, c + 0.31, 0.45, 0.78, 'cream', skip=('front',))
card(things, FOUL - 0.137, c - 0.31, c + 0.31, 0.45, 0.78, CLOSED_SIGN)
solid_box(things, FOUL - 0.2, FOUL - 0.04, c - 0.36, c + 0.36, 0.0, 0.8)

# ------------------------------------------------------------------------------------------------------------- the pits of the players
BALL_COLOURS = ['red', 'blue', 'green', 'purple', 'black', 'orange', 'teal', 'pink', 'mustard']


def bench(sc, colour):
    """A bench as a half ring around the players of one pair of lanes. They sit with their backs to the lobby."""
    def at(r, t, z):
        return (BENCH_D - r * math.cos(t), sc + r * math.sin(t), z)
    angles = np.linspace(-math.pi / 2, math.pi / 2, 7)
    for a, b in zip(angles, angles[1:]):
        mid = (a + b) / 2
        out = (-math.cos(mid), math.sin(mid), 0)
        inward = (math.cos(mid), -math.sin(mid), 0)
        for r0, r1, z0, z1, colour_, top in ((0.9, 1.15, 0.0, 0.3, 'darkwood', False), (0.86, 1.17, 0.3, 0.42, colour, True),
                                            (1.12, BENCH_R, 0.0, 0.95, colour, True)):
            quad(things, [at(r0, a, z0), at(r0, b, z0), at(r0, b, z1), at(r0, a, z1)], inward, PAINT, colour_, (186, 130))
            quad(things, [at(r1, a, z0), at(r1, b, z0), at(r1, b, z1), at(r1, a, z1)], out, PAINT, 'darkwood', (170, 118))
            quad(things, [at(r0, a, z1), at(r0, b, z1), at(r1, b, z1), at(r1, a, z1)], (0, 0, 1), PAINT, colour_ if top else 'darkwood', (206, 144))
        quad(things, [at(1.11, a, 0.68), at(1.11, b, 0.68), at(1.11, b, 0.74), at(1.11, a, 0.74)], inward, PAINT, 'cream', (196, 138))
        for r, z in ((0.88, 0.42), (BENCH_R, 0.95)):
            pts = [at(r, a, 0), at(r, b, 0)]
            things.collide(np.array([L(pts[0][0], pts[0][1], 0), L(pts[1][0], pts[1][1], 0), L(pts[1][0], pts[1][1], z),
                                     L(pts[0][0], pts[0][1], z)]), both=True)
        things.collide(np.array([L(*at(0.88, a, 0.42)), L(*at(0.88, b, 0.42)), L(*at(BENCH_R, b, 0.42)), L(*at(BENCH_R, a, 0.42))]), both=True)
    for t, side in ((angles[0], -1), (angles[-1], 1)):          # the two ends of the ring
        for r0, r1, z0, z1, colour_ in ((0.9, 1.15, 0.0, 0.3, 'darkwood'), (0.86, 1.17, 0.3, 0.42, colour), (1.12, BENCH_R, 0.0, 0.95, colour)):
            quad(things, [at(r0, t, z0), at(r1, t, z0), at(r1, t, z1), at(r0, t, z1)], (1, 0, 0), PAINT, colour_, (176, 122))


def score_table(sc):
    s0, s1, d0, d1 = sc + 0.36, sc + 0.86, 12.45, 12.9
    box(things, d0, d1, s0, s1, 0.70, 0.75, 'cream', light=(204, 146))
    box(things, 12.62, 12.74, sc + 0.55, sc + 0.67, 0.0, 0.70, 'chrome')
    box(things, 12.5, 12.86, sc + 0.43, sc + 0.79, 0.0, 0.03, 'black')
    solid_box(things, d0, d1, s0, s1, 0.0, 0.75)
    # the sheet reads right for the bowler on the bench: its top is farther from him
    quad(things, [(12.5, sc + 0.43, 0.753), (12.5, sc + 0.79, 0.753), (12.86, sc + 0.79, 0.753), (12.86, sc + 0.43, 0.753)], (0, 0, 1),
         SCORE, [(0, 1), (1, 1), (1, 0), (0, 0)], (214, 160))
    rod(small, (12.55, sc + 0.81, 0.758), (12.7, sc + 0.83, 0.758), 0.012, 'mustard')
    # the lamp over the table
    rod(things, (12.68, sc + 0.61, 2.08), (12.68, sc + 0.61, 3.5), 0.03, 'chrome')
    lathe(things, (12.68, sc + 0.61, 1.86), [(0.27, 0.0), (0.2, 0.14), (0.06, 0.24), (0.0, 0.24)], 'orange', 10)
    a = np.linspace(0, 2 * math.pi, 11)
    for u, v in zip(a, a[1:]):
        quad(things, [(12.68, sc + 0.61, 1.9), (12.68 + 0.27 * math.cos(u), sc + 0.61 + 0.27 * math.sin(u), 1.861),
                      (12.68 + 0.27 * math.cos(v), sc + 0.61 + 0.27 * math.sin(v), 1.861)], (0, 0, -1), PAINT, 'lamp', (255, 255))


for k, sc in enumerate(PAIRS):
    bench(sc, ('orange', 'teal', 'orange')[k])
    score_table(sc)
    # the ball return: the hood where the balls come up, and the cradle with three balls
    box(things, 13.55, 14.05, sc - 0.19, sc + 0.19, 0.0, 0.5, ('teal', 'orange', 'teal')[k], solid=True)
    box(things, 13.6, 14.0, sc - 0.13, sc + 0.13, 0.5, 0.6, 'chrome')
    box(things, 14.05, 14.95, sc - 0.15, sc + 0.15, 0.05, 0.3, 'darkteal', solid=True)
    for y in (sc - 0.13, sc + 0.13):
        rod(things, (14.05, y, 0.38), (14.95, y, 0.38), 0.025, 'chrome')
    for n in range(3):
        ball(small, 14.22 + 0.27 * n, sc, 0.42, BALL_COLOURS[(3 * k + n) % 9])
    # the rack with the house balls, behind the bench
    y0, y1 = sc - 0.85, sc + 0.85
    for y in (y0, y1 - 0.05):
        box(things, 9.0, 9.4, y, y + 0.05, 0.0, 0.92, 'darkwood')
    for z in (0.28, 0.72):
        for d in (9.04, 9.34):
            box(things, d, d + 0.03, y0 + 0.05, y1 - 0.05, z, z + 0.035, 'chrome')
        for n in range(6):
            ball(small, 9.2, y0 + 0.19 + n * 0.264, z + 0.125, BALL_COLOURS[(n + 2 * k + int(z * 7)) % 9])
    box(things, 9.0, 9.4, y0, y1, 0.92, 0.96, 'darkwood')
    solid_box(things, 9.0, 9.4, y0, y1, 0.0, 0.96)

# ------------------------------------------------------------------------------------------------------------- the shoe counter
CS0, CS1 = -28.2, -27.6          # the counter; the clerk stands between it and the shelves
box(things, 1.25, 4.8, CS0 + 0.04, CS1, 0.0, 0.97, 'teal', solid=True, skip=('top',))
box(things, 1.25, 4.8, CS0, CS0 + 0.04, 0.0, 0.1, 'black')
for d in np.arange(1.55, 4.7, 0.6):
    box(things, d, d + 0.06, CS0 + 0.02, CS0 + 0.045, 0.12, 0.9, 'cream', skip=('high',))
box(things, 1.2, 4.85, CS0 - 0.06, CS1 + 0.02, 0.97, 1.03, 'cream', light=(206, 148))
box(things, 1.25, 1.31, CS1, W1, 0.0, 0.97, 'teal', solid=True)      # closes the front end up to the wall
till = game(2369, 2.0, -27.9, 1.03)  # a till of the game without the name of a restaurant on its screen
# The side of a bowling shoe, toe to the left: (along, up) in parts of its length.
SHOE = ((0.0, 0.0), (1.0, 0.0), (1.0, 0.36), (0.93, 0.48), (0.68, 0.45), (0.46, 0.36), (0.14, 0.24), (0.0, 0.12))
SHOE_COLOURS = (((160, 44, 40), (44, 66, 138)), ((110, 74, 46), (226, 212, 172)))     # body, and toe and heel


def shoe_picture(body, ends, ground):
    """128 x 64: the whole shoe on the colour `ground`."""
    im = Image.new('RGB', (128, 64), ground)
    d = ImageDraw.Draw(im)
    at = lambda u, v: (3 + 122 * u, 62 - 122 * v)
    d.polygon([at(*q) for q in SHOE], fill=body)
    d.polygon([at(*q) for q in ((0.0, 0.0), (0.27, 0.0), (0.23, 0.27), (0.14, 0.24), (0.0, 0.12))], fill=ends)
    d.polygon([at(*q) for q in ((0.72, 0.0), (1.0, 0.0), (1.0, 0.36), (0.93, 0.48), (0.77, 0.46))], fill=ends)
    d.polygon([at(*q) for q in ((0.68, 0.45), (0.93, 0.48), (0.86, 0.34), (0.74, 0.34))], fill=(24, 18, 16))       # the opening
    for k in range(4):      # the laces
        x, y = at(0.4 + 0.08 * k, 0.33 + 0.033 * k)
        d.line((x - 2, y - 4, x + 5, y + 8), fill=(236, 232, 220), width=3)
    d.rectangle((*at(0.0, 0.065), *at(1.0, 0.0)), fill=(238, 232, 214))
    d.line((*at(0.02, 0.025), *at(0.98, 0.025)), fill=(70, 50, 36), width=2)
    return im


HOLE = PALETTE['darkwood']
SHOES = [p.texture('bw_shoe%d' % i, shoe_picture(*c, (52, 34, 24)), plain=True) for i, c in enumerate(SHOE_COLOURS)]


def prism(m, d, length, s0, s1, z, profile, texture, edge, light=(204, 152)):
    """A body with the side view `profile`, from d over `length`, between s0 and s1. Both sides show the picture of the body."""
    top = max(v for _, v in profile)
    for s, facing in ((s0, -1), (s1, 1)):
        points = [(d + u * length, s, z + v * length) for u, v in profile]
        quad(m, points, (0, facing, 0), texture, [(0.02 + 0.96 * u, 0.97 - 0.94 * v / top) for u, v in profile], light)
    for (u0, v0), (u1, v1) in zip(profile, profile[1:] + profile[:1]):
        quad(m, [(d + u0 * length, s0, z + v0 * length), (d + u1 * length, s0, z + v1 * length), (d + u1 * length, s1, z + v1 * length),
                 (d + u0 * length, s1, z + v0 * length)], (v1 - v0, 0, u0 - u1), PAINT, edge, light)


for n, d in enumerate((3.95, 4.3)):                                   # a pair that came back
    prism(small, d, 0.29, -28.08 + 0.06 * n, -27.97 + 0.06 * n, 1.03, list(SHOE), SHOES[0], 'red')

# the spray for the shoes
can = Image.new('RGB', (128, 128), (120, 170, 200))
d = ImageDraw.Draw(can)
d.rectangle((0, 0, 127, 22), fill=(60, 62, 70))
d.rectangle((0, 40, 127, 104), fill=(236, 232, 218))
for u in (32, 96):
    text(d, (u, 60), 'SHOE', 'arialbd', 18, (160, 44, 40), 40)
    text(d, (u, 84), 'SPRAY', 'arialbd', 18, (160, 44, 40), 40)
SPRAY = p.texture('bw_spray', can)
lathe(small, (3.4, -27.8, 1.03), [(0.042, 0.0), (0.042, 0.2), (0.016, 0.23), (0.016, 0.27), (0.0, 0.27)], 'sky', texture=SPRAY, height=0.27)
# the pigeonholes with the numbered pairs
PS = -26.68
box(things, 1.4, 5.1, PS, W1, 0.0, 0.34, 'darkwood', solid=True)
solid_box(things, 1.4, 5.1, PS, W1, 0.0, 2.02)
COLS, ROWS = 10, 4
cell = 3.7 / COLS
for r in range(ROWS + 1):
    box(things, 1.4, 5.1, PS, W1, 0.34 + r * 0.41, 0.34 + r * 0.41 + 0.025, 'brown')
for k in range(COLS + 1):
    d = 1.4 + k * cell
    box(things, max(1.4, d - 0.012), min(5.1, d + 0.012), PS, W1, 0.34, 2.02, 'brown')
quad(things, [(1.4, W1 - 0.005, 0.34), (5.1, W1 - 0.005, 0.34), (5.1, W1 - 0.005, 2.0), (1.4, W1 - 0.005, 2.0)], (0, -1, 0), PAINT, 'darkwood', (150, 108))
rnd = np.random.default_rng(3)
for r in range(ROWS):
    for k in range(COLS):
        z = 0.366 + r * 0.41
        d = 1.4 + k * cell
        side_card(small, PS - 0.003, d + cell / 2 - 0.05, d + cell / 2 + 0.05, z - 0.045, z + 0.035, NUMBERS, -1,
                  uv=number_uv((ROWS - 1 - r) * COLS + (COLS - 1 - k) + 1))
        if rnd.random() < 0.14:
            continue                    # out on somebody's feet
        side_card(small, PS + 0.05, d + 0.025, d + 0.345, z - 0.002, z + 0.158, SHOES[(r + k + 1) % 2], -1)
side_card(things, PS - 0.004, 2.1, 4.4, 2.1, 2.68, SHOE_SIGN, -1)
box(things, 2.06, 4.44, PS - 0.001, W1, 2.06, 2.72, 'darkwood', skip=('high',))

# ------------------------------------------------------------------------------------------------------------- the snack bar
SS0, SS1 = -36.45, -35.85
box(things, 1.6, 4.8, SS0, SS1 - 0.04, 0.0, 1.0, 'orange', solid=True, skip=('top',))
for d in np.arange(1.7, 4.75, 0.25):
    box(things, d, d + 0.03, SS1 - 0.04, SS1 - 0.02, 0.1, 0.92, 'cream', skip=('low',))
box(things, 1.55, 4.85, SS0 - 0.02, SS1 + 0.06, 1.0, 1.06, 'red', light=(200, 144))
box(things, 1.6, 4.8, SS1 - 0.04, SS1 - 0.02, 0.0, 0.1, 'black', skip=('low',))
box(things, 1.6, 1.66, W0, SS0, 0.0, 1.0, 'orange', solid=True)
# the back shelf with the coffee maker, the urn, cups and the hot dog roller
box(things, 1.8, 4.6, W0, W0 + 0.34, 0.0, 0.9, 'darkwood', solid=True)
box(things, 1.78, 4.62, W0, W0 + 0.37, 0.9, 0.94, 'chrome')
lathe(small, (2.15, W0 + 0.18, 0.94), [(0.15, 0.0), (0.15, 0.36), (0.12, 0.4), (0.03, 0.44), (0.0, 0.44)], 'chrome', 10)
box(small, 2.55, 2.95, W0 + 0.03, W0 + 0.33, 0.94, 1.02, 'black')
box(small, 2.55, 2.65, W0 + 0.03, W0 + 0.33, 1.02, 1.36, 'black')
box(small, 2.55, 2.95, W0 + 0.03, W0 + 0.33, 1.3, 1.38, 'black')
lathe(small, (2.8, W0 + 0.18, 1.02), [(0.08, 0.0), (0.09, 0.08), (0.06, 0.15), (0.0, 0.15)], 'brown')
for n in range(3):
    lathe(small, (3.2 + 0.11 * n, W0 + 0.2, 0.94), [(0.028, 0.0), (0.042, 0.13 + 0.02 * n), (0.0, 0.13 + 0.02 * n)], 'white', 6)
box(small, 3.75, 4.45, W0 + 0.02, W0 + 0.34, 0.94, 1.08, 'steel')
for n in range(5):
    rod(small, (3.8, W0 + 0.06 + 0.055 * n, 1.1), (4.4, W0 + 0.06 + 0.055 * n, 1.1), 0.035, 'red')
side_card(things, W0 + 0.004, 1.8, 4.6, 1.75, 2.45, MENU, 1, light=(220, 180))
# on the counter: a pie under a glass bell, a napkin box, ketchup and mustard
lathe(small, (2.2, -36.12, 1.06), [(0.16, 0.0), (0.16, 0.015), (0.0, 0.015)], 'white', 10)
lathe(small, (2.2, -36.12, 1.075), [(0.12, 0.0), (0.13, 0.05), (0.0, 0.06)], 'mustard', 10)
holder = Image.new('RGB', (128, 128), (196, 200, 206))
d = ImageDraw.Draw(holder)
for x in (6, 116):
    d.rectangle((x, 0, x + 5, 127), fill=(120, 124, 132))
d.polygon(((20, 0), (108, 0), (108, 46), (64, 70), (20, 46)), fill=(244, 242, 236))       # the napkins in the slot
d.line((20, 46, 64, 70, 108, 46), fill=(150, 148, 144), width=3)
text(d, (64, 98), 'NAPKINS', 'arialbd', 22, (70, 72, 80), 104)
NAPKINS = p.texture('bw_napkins', holder)
for facing, at in ((1, -36.08), (-1, -36.2)):
    side_card(small, at, 3.28, 3.44, 1.06, 1.2, NAPKINS, facing)
box(small, 3.28, 3.44, -36.2, -36.08, 1.06, 1.2, 'chrome', skip=('low', 'high'))
box(small, 3.3, 3.42, -36.19, -36.09, 1.2, 1.215, 'white')
for n, (name, body) in enumerate((('KETCHUP', (170, 38, 32)), ('MUSTARD', (214, 168, 40)))):
    bottle = Image.new('RGB', (128, 128), body)
    d = ImageDraw.Draw(bottle)
    d.rectangle((0, 46, 127, 96), fill=(240, 236, 220))
    for u in (32, 96):
        text(d, (u, 71), name, 'arialbd', 14, body if n == 0 else (120, 80, 20), 42)
    lathe(small, (3.65 + 0.13 * n, -36.1, 1.06), [(0.042, 0.0), (0.042, 0.15), (0.012, 0.2), (0.0, 0.23)], 'red', 8,
          texture=p.texture('bw_sauce%d' % n, bottle), height=0.23)
# three red stools
for d in (2.3, 3.15, 4.0):
    lathe(things, (d, -35.52, 0.0), [(0.18, 0.0), (0.04, 0.04), (0.035, 0.6)], 'chrome', 8)
    lathe(things, (d, -35.52, 0.6), [(0.035, 0.0), (0.17, 0.02), (0.17, 0.1), (0.0, 0.11)], 'red', 10)
    solid_box(things, d - 0.15, d + 0.15, -35.67, -35.37, 0.0, 0.71)

# ------------------------------------------------------------------------------------------------------------- tables
TABLES = [(3.0, -33.75), (6.6, -35.2), (6.6, -28.9)]
for d, s in TABLES:
    lathe(things, (d, s, 0.0), [(0.25, 0.0), (0.04, 0.03), (0.035, 0.7)], 'chrome', 8)
    lathe(things, (d, s, 0.7), [(0.035, 0.0), (0.38, 0.0), (0.38, 0.04), (0.0, 0.04)], 'cream', 12, (206, 146))
    solid_box(things, d - 0.3, d + 0.3, s - 0.3, s + 0.3, 0.0, 0.74)
    for e, spin in ((-0.62, -90), (0.62, 90)):      # the front of chair 1720 is at -y; both look at the table
        game(1720, d + e, s, 0.0, spin, solid=True)
for d, s, colour in ((2.9, -33.65, 'red'), (6.5, -35.3, 'white'), (6.75, -35.05, 'red')):
    lathe(small, (d, s, 0.74), [(0.03, 0.0), (0.042, 0.11), (0.0, 0.11)], colour, 7)
lathe(small, (3.1, -33.83, 0.74), [(0.09, 0.0), (0.12, 0.012), (0.0, 0.012)], 'white', 10)

# ------------------------------------------------------------------------------------------------------------- lockers
# Two tiers of eight doors on the front wall, left of the window.
LK0, LK1, LKD = W0 + 0.05, -34.6, 0.42
box(things, 0.0, LKD, LK0, LK1, 0.0, 0.08, 'black')
box(things, 0.0, LKD - 0.02, LK0, LK1, 0.08, 1.86, 'darkteal', skip=('front',))
solid_box(things, 0.0, LKD, LK0, LK1, 0.0, 1.86)
wide = (LK1 - LK0) / 8
for k in range(8):
    for t in range(2):
        s0, z0 = LK0 + k * wide + 0.012, 0.1 + t * 0.88
        box(things, LKD - 0.02, LKD, s0, s0 + wide - 0.024, z0, z0 + 0.85, 'teal' if (k + t) % 2 else 'cream', skip=('front',))
        for n in range(3):
            card_z = z0 + 0.62 + n * 0.045
            quad(things, [(LKD + 0.002, s0 + 0.08, card_z), (LKD + 0.002, s0 + wide - 0.1, card_z), (LKD + 0.002, s0 + wide - 0.1, card_z + 0.014),
                          (LKD + 0.002, s0 + 0.08, card_z + 0.014)], (1, 0, 0), PAINT, 'shadow')
        card(small, LKD + 0.003, s0 + wide / 2 - 0.07, s0 + wide / 2 + 0.05, z0 + 0.45, z0 + 0.57, NUMBERS, facing=1,
             uv=number_uv(9 + (1 - t) * 8 + (7 - k)))     # 9 to 24, from the left
        box(small, LKD, LKD + 0.025, s0 + wide - 0.08, s0 + wide - 0.055, z0 + 0.36, z0 + 0.46, 'chrome')
BAG = [(0.0, 0.0), (0.4, 0.0), (0.4, 0.15), (0.33, 0.24), (0.2, 0.25), (0.07, 0.24), (0.0, 0.15)]     # the end of a bag, round at the top
for k, colour in enumerate(('red', 'blue', 'green')):     # bowling bags on top
    s0 = LK0 + 0.25 + k * 1.05
    bag = Image.new('RGB', (128, 64), PALETTE[colour])
    d = ImageDraw.Draw(bag)
    d.line((4, 13, 124, 13), fill=(222, 218, 204), width=4)         # the zip
    d.rectangle((60, 10, 68, 20), fill=(196, 200, 206))
    d.rectangle((0, 24, 127, 46), fill=(236, 232, 218))
    text(d, (64, 35), 'CREEK LANES', 'arialbd', 17, (30, 28, 28), 116)
    d.rectangle((0, 55, 127, 63), fill=(36, 30, 28))
    skin = p.texture('bw_bag%d' % k, bag)
    for at, facing, turned in ((0.37, 1, True), (0.05, -1, False)):
        quad(things, [(at, s0 + a, 1.86 + b) for a, b in BAG], (facing, 0, 0), skin, [(1 - a / 0.4 if turned else a / 0.4, 1 - b / 0.25) for a, b in BAG], (206, 152))
    for (a0, b0), (a1, b1) in zip(BAG, BAG[1:] + BAG[:1]):
        quad(things, [(0.05, s0 + a0, 1.86 + b0), (0.37, s0 + a0, 1.86 + b0), (0.37, s0 + a1, 1.86 + b1), (0.05, s0 + a1, 1.86 + b1)],
             (0, b1 - b0, a0 - a1), PAINT, colour)
    rod(things, (0.21, s0 + 0.1, 2.1), (0.21, s0 + 0.16, 2.2), 0.025, 'black')
    rod(things, (0.21, s0 + 0.16, 2.2), (0.21, s0 + 0.26, 2.2), 0.025, 'black')
    rod(things, (0.21, s0 + 0.26, 2.2), (0.21, s0 + 0.3, 2.1), 0.025, 'black')

# ------------------------------------------------------------------------------------------------------------- team shirts
# Three shirts behind glass on the front wall, right of the window.
SH0, SH1 = -28.75, -26.5
box(things, 0.0, 0.03, SH0, SH1, 0.85, 2.25, 'darkwood', skip=('front',))
quad(things, [(0.031, SH0 + 0.05, 0.9), (0.031, SH1 - 0.05, 0.9), (0.031, SH1 - 0.05, 2.2), (0.031, SH0 + 0.05, 2.2)], (1, 0, 0), PAINT, 'cream', (200, 146))
for z0, z1 in ((0.85, 0.9), (2.2, 2.25)):
    box(things, 0.03, 0.14, SH0, SH1, z0, z1, 'brown', skip=('front',))
for y in (SH0, SH1 - 0.05):
    box(things, 0.03, 0.14, y, y + 0.05, 0.9, 2.2, 'brown', skip=('front',))
for n, (colour, name) in enumerate(zip(('teal', 'red', 'mustard'), SHIRTNAMES)):
    y = SH0 + 0.4 + n * 0.73
    shape = [(-0.17, 1.12), (0.17, 1.12), (0.17, 1.72), (-0.17, 1.72)]
    quad(things, [(0.06, y + a, z) for a, z in shape], (1, 0, 0), PAINT, colour, (210, 156))
    for e in (-1, 1):       # short sleeves
        quad(things, [(0.059, y + e * 0.17, 1.72), (0.059, y + e * 0.17, 1.5), (0.059, y + e * 0.29, 1.45), (0.059, y + e * 0.33, 1.6)], (1, 0, 0),
             PAINT, colour, (196, 146))
    quad(things, [(0.062, y - 0.07, 1.72), (0.062, y + 0.07, 1.72), (0.062, y, 1.62)], (1, 0, 0), PAINT, 'white', (214, 160))
    card(small, 0.064, y - 0.155, y + 0.155, 1.36, 1.52, name, facing=1)
    rod(things, (0.06, y, 1.72), (0.06, y, 1.86), 0.012, 'chrome')
quad(things, [(0.135, SH0 + 0.05, 0.9), (0.135, SH1 - 0.05, 0.9), (0.135, SH1 - 0.05, 2.2), (0.135, SH0 + 0.05, 2.2)], (1, 0, 0), flat.GLASS,
     [(0, 0), (1, 0), (1, 1), (0, 1)])
solid_box(things, 0.0, 0.14, SH0, SH1, 0.85, 2.25)

# ------------------------------------------------------------------------------------------------------------- the league board and the trophies
side_card(things, W1 - 0.028, 5.55, 7.05, 1.0, 2.5, LEAGUE, -1)
box(things, 5.5, 7.1, W1 - 0.026, W1, 0.95, 2.55, 'darkwood', skip=('high',))
TS = W1 - 0.4
box(things, 7.4, 9.6, TS, W1, 0.0, 0.85, 'darkwood', solid=True)
box(things, 7.38, 9.62, TS - 0.02, W1, 0.85, 0.89, 'brown')
for d in (7.4, 9.55):
    box(things, d, d + 0.05, TS, W1, 0.89, 2.15, 'darkwood')
for z in (1.45, 2.1):
    box(things, 7.45, 9.55, TS, W1, z, z + 0.035, 'brown')
solid_box(things, 7.4, 9.6, TS, W1, 0.85, 2.15)
side_card(things, TS - 0.022, 7.7, 9.3, 0.55, 0.75, TROPHY_SIGN, -1)


def cup(d, z, high):
    lathe(small, (d, W1 - 0.2, z), [(0.075, 0.0), (0.075, 0.04), (0.018, 0.06), (0.018, 0.4 * high), (0.085, 0.65 * high), (0.095, high),
                                    (0.0, high)], 'gold', 8, (222, 168))


for d, high in ((7.7, 0.34), (8.15, 0.46), (8.65, 0.3), (9.15, 0.4)):
    cup(d, 0.89, high)
for d, high in ((7.85, 0.3), (8.5, 0.52), (9.1, 0.28)):
    cup(d, 1.485, high)

# ------------------------------------------------------------------------------------------------------------- the jukebox, a waste bin, a fire extinguisher
juke = game(1732, 7.0, W0 + 0.3, 0.0, 180, solid=True)
lathe(things, (5.35, W0 + 0.28, 0.0), [(0.17, 0.0), (0.2, 0.7), (0.0, 0.7)], 'grey', 10)
solid_box(things, 5.15, 5.55, W0 + 0.08, W0 + 0.48, 0.0, 0.7)

# ------------------------------------------------------------------------------------------------------------- the way to the staff door
floor_mat = (PART - 1.3, PART - 0.15)
box(things, *floor_mat, W0 + 0.15, W0 + 1.05, 0.0, 0.012, 'shadow')
for d, colour in ((15.2, 'cream'), (21.0, 'cream'), (27.0, 'cream')):     # benches for those who watch
    box(things, d, d + 1.5, W0, W0 + 0.3, 0.40, 0.46, 'brown')
    for e in (0.1, 1.34):
        box(things, d + e, d + e + 0.06, W0, W0 + 0.27, 0.0, 0.40, 'black')
    solid_box(things, d, d + 1.5, W0, W0 + 0.3, 0.0, 0.46)


def old_photo(name, eye, target):
    import pictures
    image = pictures.photo(eye, target, old=True).convert('RGB').resize((256, 256), Image.LANCZOS)
    return p.texture(name, image)


PHOTOS = [old_photo('bw_photo0', (2760, 2400, 18), (2835, 2480, 14)), old_photo('bw_photo1', (2560, 2320, 24), (2500, 2420, 10)),
          old_photo('bw_photo2', (2905, 2250, 25), (2800, 2300, 12))]
for n, d in enumerate((18.2, 24.0, 30.0)):
    box(things, d - 0.05, d + 0.9, W0, W0 + 0.012, 1.3, 2.1, 'darkwood', skip=('low',))
    side_card(things, W0 + 0.014, d, d + 0.85, 1.35, 2.05, PHOTOS[n], 1)

# The long walls beside the lanes: boards of the firms that pay for the league, the honour board, and more photos.
ADS = [plate('bw_ad%d' % n, (512, 256), rows, back, ink) for n, (rows, back, ink) in enumerate((
    ([('CREEK MALL AUTO', 70, 52, 'arialbd'), ('tires  brakes  batteries', 138, 36, 'arial'), ('League sponsor since 1979', 200, 30, 'comic')],
     PALETTE['darkteal'], PALETTE['cream']),
    ([("MA BECKETT'S DINER", 70, 46, 'arialbd'), ('open late on league nights', 138, 36, 'comic'), ('free pie for a 200 game', 200, 34, 'arial')],
     PALETTE['cream'], PALETTE['red']),
    ([('THE 300 CLUB', 52, 52, 'arialbd'), ('D. Ruiz  1983', 112, 34, 'arial'), ('P. Okafor  1987', 158, 34, 'arial'),
      ('June Hollis  1991', 204, 34, 'arial')], PALETTE['darkwood'], PALETTE['gold']),
    ([('NO FOOD OR DRINK', 90, 50, 'arialbd'), ('beyond the benches', 164, 40, 'arial')], PALETTE['red'], PALETTE['white'])))]
for s, facing, hung in ((W1, -1, ((17.0, ADS[0]), (20.6, PHOTOS[1]), (24.2, ADS[2]), (27.8, PHOTOS[0]), (31.4, ADS[1]))),
                        (W0, 1, ((21.0, ADS[1]), (27.0, ADS[3]), (33.0, ADS[0])))):
    for d, picture in hung:
        wide = 0.85 if picture in PHOTOS else 1.4
        side_card(things, s + facing * 0.014, d, d + wide, 1.4, 2.1, picture, facing)
        box(things, d - 0.05, d + wide + 0.05, *sorted((s, s + facing * 0.012)), 1.35, 2.15, 'darkwood', skip=('low' if facing > 0 else 'high',))
    for d in np.arange(18.8 if facing < 0 else 16.6, 33.0, 3.6):        # pennants between them
        for colour, a, b in (('orange', 0.0, 0.62), ('teal', 0.72, 1.34)):
            quad(things, [(d + a, s + facing * 0.012, 2.5), (d + b, s + facing * 0.012, 2.5), (d + (a + b) / 2, s + facing * 0.012, 2.22)],
                 (0, facing, 0), PAINT, colour, (210, 156))
card(things, PART - 0.004, STAFF[1] + 0.05, STAFF[1] + 0.55, 1.5, 1.625, STAFF_SIGN)

# ------------------------------------------------------------------------------------------------------------- the passage of the mechanic
box(things, DEEP - 0.34, DEEP, -32.0, -30.0, 0.82, 0.9, 'brown', solid=True)      # workbench
for y in (-31.95, -30.11):
    box(things, DEEP - 0.3, DEEP - 0.05, y, y + 0.06, 0.0, 0.82, 'shadow')
solid_box(things, DEEP - 0.34, DEEP, -32.0, -30.0, 0.0, 0.82)
box(small, DEEP - 0.3, DEEP - 0.08, -31.6, -31.2, 0.9, 1.05, 'red')
box(small, DEEP - 0.3, DEEP - 0.12, -30.7, -30.55, 0.9, 1.0, 'steel')
rod(small, (DEEP - 0.32, -30.95, 0.92), (DEEP - 0.18, -30.8, 0.92), 0.03, 'chrome')
for z in (0.5, 1.1, 1.7):       # spare pins on shelves
    box(things, DEEP - 0.22, DEEP, -35.6, -33.4, z, z + 0.035, 'darkwood')
    for n in range(8):
        if (n + int(z * 3)) % 5:
            pin(small, DEEP - 0.11, -35.45 + n * 0.27, z + 0.035)
for y in (-35.62, -33.4):
    box(things, DEEP - 0.22, DEEP, y, y + 0.04, 0.0, 1.75, 'darkwood')
solid_box(things, DEEP - 0.22, DEEP, -35.62, -33.36, 0.0, 1.75)
quad(things, [(DEEP - 0.004, -29.1, 1.1), (DEEP - 0.004, -28.5, 1.1), (DEEP - 0.004, -28.5, 1.7), (DEEP - 0.004, -29.1, 1.7)], (-1, 0, 0),
     CALENDAR, [(0, 1), (1, 1), (1, 0), (0, 0)], (170, 130))
BACK = PART + PART_T
for i, c in enumerate(CENTRES[:CLOSED]):       # the backs of the five machines that work
    box(things, BACK, BACK + 0.1, c - 0.48, c + 0.48, 0.0, 1.15, 'darkteal', skip=('front',), solid=True)
    box(things, BACK + 0.1, BACK + 0.12, c - 0.3, c + 0.1, 0.25, 0.75, 'black', skip=('front',))
    box(things, BACK + 0.1, BACK + 0.14, c + 0.18, c + 0.38, 0.55, 0.85, 'green', skip=('front',))
    rod(things, (BACK + 0.13, c - 0.1, 0.75), (BACK + 0.13, c + 0.26, 0.85), 0.025, 'black')
    card(small, BACK + 0.105, c - 0.14, c + 0.14, 0.82, 1.1, NUMBERS, facing=1, uv=number_uv(i + 1))
rod(things, (BACK + 0.05, CENTRES[0] - 0.48, 1.3), (BACK + 0.05, CENTRES[CLOSED - 1] + 0.48, 1.3), 0.07, 'chrome')   # the shaft
for c in CENTRES[:CLOSED]:
    box(things, BACK, BACK + 0.1, c - 0.04, c + 0.04, 1.15, 1.34, 'grey')
# the lane oil and a rack of spare belts in the corner beyond lane 6
lathe(things, (DEEP - 0.22, W1 - 0.24, 0.0), [(0.18, 0.0), (0.18, 0.62), (0.15, 0.66), (0.0, 0.66)], 'red', 8)
solid_box(things, DEEP - 0.4, DEEP - 0.04, W1 - 0.42, W1 - 0.06, 0.0, 0.66)
box(things, DEEP - 0.06, DEEP, -27.5, -26.8, 1.5, 1.56, 'darkwood', skip=('high',))
for n in range(3):
    y = -27.45 + n * 0.25
    for y0, y1, z0, z1 in ((y, y + 0.018, 0.9, 1.5), (y + 0.11, y + 0.128, 0.9, 1.5), (y, y + 0.128, 0.882, 0.9)):
        box(things, DEEP - 0.04, DEEP - 0.02, y0, y1, z0, z1, 'black', skip=('high',))
for y in (-35.0, -31.0, -27.3):       # bare bulbs
    rod(things, (37.95, y, 3.2), (37.95, y, 3.5), 0.015, 'black')
    lathe(things, (37.95, y, 3.08), [(0.0, 0.0), (0.05, 0.05), (0.02, 0.12), (0.0, 0.12)], 'lamp', 6, (255, 255))

# ------------------------------------------------------------------------------------------------------------- the lamps of the hall
def panel(d, s, deep=0.5, wide_=1.1):
    quad(things, [(d, s - wide_ / 2, 3.485), (d + deep, s - wide_ / 2, 3.485), (d + deep, s + wide_ / 2, 3.485), (d, s + wide_ / 2, 3.485)],
         (0, 0, -1), PAINT, 'lamp', (255, 250))
    box(things, d - 0.04, d + deep + 0.04, s - wide_ / 2 - 0.04, s + wide_ / 2 + 0.04, 3.486, 3.499, 'chrome', skip=('top',))


for d in (1.8, 5.2, 8.0):
    for s in (-35.3, -32.0, -28.7):
        panel(d, s)
for d in (15.0, 20.5, 26.0, 31.5):
    for s in PAIRS:
        panel(d, s, 0.3, 1.4)

# ------------------------------------------------------------------------------------------------------------- the models
make(shell, 'ar_bowl_room')
make(lanes, 'ar_bowl_lanes')
make(things, 'ar_bowl_things')
make(small, 'ar_bowl_small')
make(glass, 'ar_bowl_glass')

# the sign on the porch of the mall
outside = flat.Model(p)
SX = 73.0
outside.face([(SX + 0.03, -34.4, -2.12), (SX + 0.03, -29.1, -2.12), (SX + 0.03, -29.1, -0.8), (SX + 0.03, -34.4, -0.8)], (1, 0, 0), NEON,
             lambda pts: np.stack([(pts[:, 1] + 34.4) / 5.3, (-0.8 - pts[:, 2]) / 1.32], 1), (210, 190))
for y0, y1, z0, z1 in ((-34.48, -29.02, -0.8, -0.72), (-34.48, -29.02, -2.2, -2.12), (-34.48, -34.4, -2.12, -0.8), (-29.1, -29.02, -2.12, -0.8)):
    for axis, value, f in ((0, SX + 0.05, 1),):
        outside.rect(0, value, (y0, z0), (y1, z1), f, PAINT, light=(190, 150))
        outside.faces[PAINT][-1] = outside.faces[PAINT][-1][:2] + (swatch('orange'),) + outside.faces[PAINT][-1][3:]
outside.rect(0, SX - 0.0, (-34.48, -2.2), (-29.02, -0.72), -1, PAINT, light=(150, 110))
outside.faces[PAINT][-1] = outside.faces[PAINT][-1][:2] + (swatch('shadow'),) + outside.faces[PAINT][-1][3:]
make(outside, 'ar_bowl_sign', sign=True)

# ------------------------------------------------------------------------------------------------------------- doors
DX = PANEL - 0.05
p.door('shop_narrow', moved(DX, DOOR_L - 0.03, F), 90)
p.door('shop_narrow', moved(DX, DOOR_R + 0.03, F), 270)
p.door('steel', moved(FRONT - PART - PART_T / 2, STAFF[0] - 0.03, F), 90)

# ------------------------------------------------------------------------------------------------------------- the zone
centre = W(DEEP / 2 - 0.1, (W0 + W1) / 2)
half_d, half_s = DEEP / 2 + 0.2, (W1 - W0) / 2 + 0.15
turned = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0])) % 360
p.ini = '''[Indoor.BowlingLV]
; one unit of the Creek mall that never had an enex; the box is turned with the walls
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
Rotation=%.1f
NameText=Creek Lanes
Sky=4
Windows=1
''' % (centre[0] - half_d, centre[1] - half_s, centre[2] - 1, centre[0] + half_d, centre[1] + half_s, centre[2] + 3.8, turned)

# ------------------------------------------------------------------------------------------------------------- the people
h = life.Home(p)
POINTS = {'street': (-2.6, DOOR - 0.45), 'in': (1.3, DOOR - 0.45), 'mid': (5.2, -30.6),
          'behind': (5.45, -27.2), 'shoes': (3.0, -27.15),
          'turn': (8.0, -33.17), 'snack': (5.3, -36.0), 'woman': (3.0, -37.0), 'snackin': (5.0, -37.0),
          'pit': (10.0, -33.17), 'front': (13.15, -33.17), 'b0': (13.15, -35.1),
          'corner': (8.0, -36.8),
          'aisle': (9.6, -37.2), 'far': (36.4, -37.2), 'passage': (37.85, -37.2), 'machine': (37.85, -27.4)}
for name, (d, s) in POINTS.items():
    h.point(name, *at_(d, s))
h.link('street', 'in', 'mid', 'behind', 'shoes')
h.link('mid', 'turn', 'pit', 'front', 'b0')
h.link('mid', 'snack', 'snackin', 'woman')
h.link('turn', 'corner', 'aisle', 'far', 'passage', 'machine')


def bench_spot(sc, t, r=1.02):
    return (BENCH_D - r * math.cos(t), sc + r * math.sin(t))


def look_in(t):
    """From a place on the ring towards its middle, in the frame of the building."""
    return (-math.cos(t), -math.sin(t))


def spot(name, point, at, look, action, up=0.0):
    h.spot(name, point, (FRONT - at[0], at[1] + SHIFT), (-look[0], look[1]), action, F, up)


spot('clerk', 'shoes', (2.6, -27.15), (0, -1), 'stand')
spot('clerk2', 'shoes', (4.2, -27.15), (0, -1), 'talk')
spot('cook', 'woman', (2.9, -37.05), (0, 1), 'stand')
spot('cook2', 'woman', (3.9, -37.05), (0, 1), 'talk')
spot('bench0', 'b0', bench_spot(PAIRS[0], math.radians(-40)), (math.cos(math.radians(-40)), -math.sin(math.radians(-40))), 'sit', 0.05)
spot('mech', 'machine', (37.75, CENTRES[CLOSED]), (-1, 0), 'look')
h.away(*at_(-3.9, -58.0))
h.away(*at_(-3.9, -20.0))
h.away_during('TAXIODD', 'INTRO2', 'SWEET2')
h.person(59, 'man', {11: ('clerk', 'clerk2'), 23: 'out'})
h.person(56, 'woman', {11: ('cook', 'cook2'), 22: 'out'})
h.person(94, 'man', {13: 'bench0', 21: 'out'})
h.person(50, 'man', {10: 'mech', 18: 'out'})

music.add(p, 'jukebox', moved(FRONT - 7.0, juke.box[1][1] - 0.02, F + 0.9), 'Bounce FM', hours=(12, 23), volume=0.4, reach=16)

# ------------------------------------------------------------------------------------------------------------- what must work
p.street = p.world(moved(71.6, DOOR - 0.45, F + 0.5))[0]
g = lambda d, s: W(d, s, 0.6)
p.goals = {'inside the front door': g(1.3, DOOR), 'at the shoe counter': g(3.0, -28.65), 'behind the shoe counter': g(3.0, -27.15),
           'at the snack bar': g(5.4, -35.3), 'behind the snack bar': g(3.0, -37.15), 'at the lockers': g(1.0, -36.0),
           'at the shirts': g(0.9, -27.6), 'at the trophies': g(8.5, -27.4), 'at the jukebox': g(7.0, -36.6),
           'among the bench of lanes 1 and 2': g(11.8, PAIRS[0] - 0.25), 'among the bench of lanes 3 and 4': g(11.8, PAIRS[1] - 0.25),
           'among the bench of lanes 5 and 6': g(11.8, PAIRS[2] - 0.25), 'on the approach': g(16.0, CENTRES[2]), 'at the closed lane': g(16.0, CENTRES[5]),
           'before the staff door': g(36.4, -37.2), 'in the passage': g(38.0, -34.0), 'behind lane 6': g(38.0, -27.3)}
p.opening(moved(PANEL - 0.2, DOOR_L, F), moved(PANEL + 0.02, DOOR_R, F + 2.07), axis=0)
p.opening(moved(PANEL - 0.2, DOOR_L, F + 2.07), moved(PANEL + 0.02, DOOR_R, BAY_TOP), axis=0)
p.opening(moved(PANEL - 0.2, BAY[0], F), moved(PANEL + 0.02, DOOR_L - 0.07, BAY_TOP), axis=0)
p.opening(moved(PANEL - 0.2, DOOR_R + 0.07, F), moved(PANEL + 0.02, BAY[1], BAY_TOP), axis=0)

EYES = [W(d, s, 1.65) for d, s in ((1.3, DOOR), (4.0, -30.0), (7.0, -33.0), (3.0, -37.15), (3.0, -27.15), (12.2, PAIRS[1]),
                                                (16.0, -33.0), (25.0, -30.0), (34.5, -35.0), (20.0, -37.2), (36.2, -37.2), (38.0, -33.0),
                                                (38.0, -27.3), (8.0, -28.0))]

# ------------------------------------------------------------------------------------------------------------- pictures
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name)
VIEWS = {  # name: eye (d, s, z), target (d, s, z), field of view
    'door': ((0.5, -31.6, 1.75), (14, -32.3, 0.6), 90), 'lobby_left': ((6.8, -30.2, 1.9), (1.2, -36.6, 0.9), 85),
    'lobby_right': ((5.8, -34.0, 1.9), (2.8, -26.8, 0.9), 85), 'front_wall': ((5.5, -31.8, 1.8), (0.0, -31.8, 1.3), 100),
    'pits': ((7.6, -37.0, 2.4), (13.6, -30.5, 0.4), 80), 'bench': ((15.4, -30.0, 1.8), (11.4, -32.6, 0.5), 80),
    'lanes': ((11.2, -32.1, 2.1), (30, -32.1, 0.0), 75), 'pins': ((31.5, -32.6, 1.3), (36.2, -31.8, 0.3), 70),
    'machine': ((32.8, -29.3, 1.7), (36.4, -27.0, 0.8), 70), 'back_to_front': ((24.0, -36.9, 2.1), (9, -30, 0.6), 80),
    'trophies': ((7.0, -30.2, 1.7), (7.6, -26.4, 1.3), 80), 'aisle': ((10.0, -37.1, 1.75), (30, -37.2, 0.9), 75),
    'passage': ((38.1, -37.5, 1.75), (37.9, -30, 0.9), 85), 'passage_right': ((38.2, -31.0, 1.75), (37.6, -26.5, 0.8), 85),
    'snack': ((5.6, -33.2, 1.75), (2.4, -37.4, 1.2), 75), 'shoes': ((3.6, -30.2, 1.75), (3.0, -26.4, 1.0), 75),
}


def shot(name, size=(1600, 1000)):
    e, t, fov = VIEWS[name]
    return scene.picture(p.things(), W(*e), W(*t), size, fov)


def plan(d, s, height, size=(1600, 1000), fov=50, cut_at=2.0, swings=None):
    """From straight above, with the front of the house at the left."""
    eye, target = W(d, s, height), W(d, s, 0)
    up = W(d, s - 1, 0) - target
    return scene.picture(p.things(), eye, target, size, fov, cut=p.building.position[2] + F + cut_at, swings=swings, up=tuple(up))


def street(eye, target, size=(1600, 1000), fov=60):
    return scene.picture(p.things(), p.world(moved(*eye))[0], p.world(moved(*target))[0], size, fov)


if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'tmp'), exist_ok=True)
    if 'views' in sys.argv:
        for name in sys.argv[sys.argv.index('views') + 1:] or [*VIEWS, 'plan', 'seats', 'outside', 'window']:
            if name == 'plan':
                image = plan(19.3, -32.1, 33, (2000, 800), 62, swings=p)
            elif name == 'seats':
                image = plan(12.2, -32.1, 13, (1600, 900), 48)
            elif name == 'tables':
                image = plan(4.6, -32.1, 12, (1600, 1400), 52)
            elif name == 'outside':
                image = street((86, -26, -2.6), (68.7, -32.2, -3.0))
            elif name == 'window':
                image = street((71.4, -30.0, -3.8), (60, -33.5, -4.6), fov=75)
            else:
                image = shot(name)
            image.save(os.path.join(OUT, 'tmp', name + '.png'))
    elif 'progress' in sys.argv:
        tile = (533, 450)
        images = [street((83, -25, -2.8), (68.7, -32.2, -3.2), tile)] + [shot(n, tile) for n in ('door', 'pits', 'lobby_right', 'lobby_left', 'machine')]
        image = Image.new('RGB', (1600, 900), (24, 24, 24))
        for i, part in enumerate(images):
            image.paste(part, (533 * (i % 3), 450 * (i // 3)))
        image.save(os.path.join(OUT, 'progress.png'))
        plan(19.3, -32.1, 33, (1600, 640), 62, swings=p).save(os.path.join(OUT, 'plan.png'))
    else:
        problems = sets.clashes(p) if getattr(p, 'sets', None) else []
        problems += p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
        print(p.zone_text())
