"""Hal's Pawn & Loan in Angel Pine: the corner unit of wtown_shops with the painted hardware windows, which nobody could enter.

A counter with a wire screen, the things people never came back for, and a wedding dress in the corner window. The building
also has a row of painted liquor fronts and a loading bay. Those are not changed, so other places can follow in them.

Everything is laid out in the frame of the building. The two painted windows are a few degrees off its axes, so the inner walls
behind them are too.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import dff
import music
import scene
import sets
import txd
from place import Place

p = Place('PawnAngelPine', 'wtown_shops', (-2109, -2398), 18700, shared=True)
building = p.building

# ---------------------------------------------------------------------------------------------------------------- measures
F, C = -4.50, -0.75  # floor (the pavement is at -4.55) and ceiling
SILL, HEAD = -4.00, -1.00  # the glass of the painted windows
EAST, NORTH = -1.90, -13.00
FRONT_TEXTURE = 'sw_hardware02'


class Front:
    """A painted window: u goes to the right for someone outside, v goes into the shop, z is the height of the building."""

    def __init__(self, a, b):
        self.origin = np.array((*a, 0.0))
        along = np.array((b[0] - a[0], b[1] - a[1], 0.0))
        self.along = along / np.linalg.norm(along)
        self.inward = np.array((-self.along[1], self.along[0], 0.0))
        self.rows = np.array((self.along, self.inward, (0, 0, 1.0)))

    def at(self, u, v, z):
        return self.origin + self.along * u + self.inward * v + (0, 0, z)

    def bar(self, u0, u1, z0, z1, v0=-0.05, v1=0.06, colour=(52, 54, 60)):
        """A solid piece of the frame."""
        corners = {(i, j, k): self.at((u0, u1)[i], (v0, v1)[j], (z0, z1)[k]) for i in (0, 1) for j in (0, 1) for k in (0, 1)}
        for axis in range(3):
            for side in (0, 1):
                a, b = [x for x in range(3) if x != axis]
                q = []
                for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    key = [0, 0, 0]
                    key[axis], key[a], key[b] = side, i, j
                    q.append(corners[tuple(key)])
                surface(q, self.rows[axis] * (1 if side else -1), 'metalic_64', colour, 0.6)

    def pane(self, u0, u1, z0, z1):
        q = [self.at(u0, 0.035, z0), self.at(u1, 0.035, z0), self.at(u1, 0.035, z1), self.at(u0, 0.035, z1)]
        g.face(q, -self.inward, 'a51_glass', (200, 200, 200), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
        solid_faces(q)
        solid_faces(q[::-1])

    def reveal(self, u0, u1, z0, z1, depth, floor=False):
        """The inner sides of an opening, from the painted front to the inner wall."""
        sides = [((u0, z0), (u0, z1), self.along), ((u1, z1), (u1, z0), -self.along), ((u0, z1), (u1, z1), np.array((0, 0, -1.0))),
                 ((u1, z0), (u0, z0), np.array((0, 0, 1.0)))]
        for (a, za), (b, zb), normal in sides:
            start = 0.0 if not floor else -0.02
            surface([self.at(a, start, za), self.at(b, start, zb), self.at(b, depth, zb), self.at(a, depth, za)], normal, 'cj_wood1',
                    (110, 80, 56), 1.0)


# West: the painted front from y -16.88 (u 0) to the corner. South: from the corner to x -2.05.
WEST = Front((-11.18, -16.88), (-11.44, -22.38))
SOUTH = Front((-11.44, -22.38), (-2.05, -22.41))
DEPTH_W, DEPTH_S = 0.18, 0.19


def west_x(y):
    """The inner side of the west wall, on the inner plane of the west front."""
    a, b = WEST.at(0, DEPTH_W, 0), WEST.at(5.5, DEPTH_W, 0)
    return a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])


def south_y(x):
    a, b = SOUTH.at(0, DEPTH_S, 0), SOUTH.at(9.0, DEPTH_S, 0)
    return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])


Y0 = south_y(-11.25)
SW, SE = (west_x(Y0), Y0), (EAST, south_y(EAST))
NE, NW = (EAST, NORTH), (west_x(NORTH), NORTH)

# ---------------------------------------------------------------------------------------------------------------- textures
W = 'pw_white'
p.texture(W, Image.new('RGB', (16, 16), (244, 244, 240)), plain=True)
sets.glass(p)
p.texture('pw_cloth', like=('bdupshifi', 'bdup2_speakers'))
p.texture('pw_tapes', like=('dr_gsnew', 'cd_tex1'))
p.texture('pw_light', like=('contachou1_lae2', 'cj_wood1'))

INK, RED, BLUE, CREAM, GOLD = (32, 26, 22), (160, 34, 28), (30, 42, 110), (236, 226, 196), (232, 190, 84)


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


# All signs, notes and tags are on one sheet, so that they cost one draw call.
SHEET = Image.new('RGB', (1024, 1024), CREAM)
REGIONS = {}


def paper(name, box, ground, rows, border=None, seed=1):
    """rows: (text, size, colour, font), centred and spread over the height of the box."""
    x, y, w, h = box
    noise = np.random.default_rng(seed).normal(0, 4, (h, w, 1))
    im = Image.fromarray(np.clip(np.array(ground, float) + noise, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((6, 6, w - 7, h - 7), outline=border, width=5)
    faces = []
    for text, size, _, face in rows:  # the largest size up to the wanted one that leaves a margin
        while d.textlength(text, font=font(size, face)) > 0.9 * w:
            size -= 1
        faces.append(font(size, face))
    heights = [f.getbbox('Ag$')[3] for f in faces]
    gap = (h - sum(heights)) / (len(rows) + 1)
    assert gap >= 0, 'too many lines: %s' % name
    top = gap
    for (text, _, colour, _), f, high in zip(rows, faces, heights):
        wide = d.textlength(text, font=f)
        d.text(((w - wide) / 2, top), text, font=f, fill=colour)
        top += high + gap
    SHEET.paste(im, (x, y))
    REGIONS[name] = (x / 1024, y / 1024, (x + w) / 1024, (y + h) / 1024)


paper('main', (0, 0, 1024, 192), (44, 58, 46), [("HAL'S  PAWN & LOAN", 84, GOLD, 'georgiab'), ('Angel Pine  -  cash today', 46, CREAM, 'georgiai')], GOLD)
paper('pawn', (0, 192, 512, 160), (150, 30, 24), [('PAWN', 112, (250, 236, 190), 'impact')], (250, 236, 190), 2)
paper('loans', (512, 192, 512, 160), (30, 44, 84), [('LOANS', 112, (250, 236, 190), 'impact')], (250, 236, 190), 3)
paper('gold', (0, 352, 512, 160), (238, 206, 80), [('WE BUY GOLD', 62, INK, 'impact'), ('rings - chains - teeth', 30, RED, 'arialbd')], INK, 4)
paper('terms', (512, 352, 256, 320), (232, 230, 220), [('LOAN TERMS', 34, INK, 'arialbd'), ('90 days to redeem', 22, INK, 'arial'), ('10% a month', 22, INK, 'arial'),
                                                      ('Keep your ticket', 22, INK, 'arial'), ('After 90 days', 22, INK, 'arial'), ('the item is sold', 22, INK, 'arial'),
                                                      ('I.D. required', 24, RED, 'arialbd')], INK, 5)
paper('heard', (768, 352, 256, 192), (246, 232, 140), [("I've heard it.", 34, BLUE, 'segoepr'), ('Cash or ticket?', 30, BLUE, 'segoepr'), ('- Hal', 26, BLUE, 'segoepr')], seed=6)
paper('dress', (768, 544, 256, 128), (240, 238, 228), [('WEDDING DRESS  size 8', 18, BLUE, 'segoepr'), ('never worn  $60', 26, BLUE, 'segoepr')], seed=7)
paper('nofire', (0, 512, 512, 96), (40, 36, 34), [('ASK BEFORE PLAYING', 56, CREAM, 'arialbd')], seed=8)
paper('tvs', (0, 608, 512, 96), (236, 232, 216), [('ALL SETS TESTED', 46, RED, 'impact')], INK, 9)
PRICES = ('$25', '$40', '$12', '$85', '$150', '$8', '$60', '$35')
for i, text in enumerate(PRICES):
    paper('tag%d' % i, (128 * i, 704, 128, 64), (240, 226, 160), [(text, 34, INK, 'segoeprb')], seed=10 + i)
paper('unclaimed', (0, 768, 512, 128), (228, 214, 176), [('UNCLAIMED - FOR SALE', 40, INK, 'courbd')], INK, 20)
paper('open', (512, 768, 256, 128), (232, 230, 220), [('OPEN 9 TO 6', 30, RED, 'arialbd'), ('closed Sundays', 24, INK, 'arial')], INK, 21)

# A clock face, and satin with a lace pattern for the dress.
clock = Image.new('RGB', (192, 192), (44, 34, 26))
d = ImageDraw.Draw(clock)
d.ellipse((8, 8, 183, 183), fill=(236, 230, 210), outline=(150, 120, 60), width=7)
for hour in range(1, 13):
    a = math.radians(30 * hour)
    text, f = str(hour), font(19, 'georgiab')
    d.text((96 + 68 * math.sin(a) - d.textlength(text, font=f) / 2, 96 - 68 * math.cos(a) - 11), text, font=f, fill=INK)
d.line((96, 96, 137, 72), fill=INK, width=7)
d.line((96, 96, 96, 38), fill=INK, width=4)
SHEET.paste(clock, (768, 768))
REGIONS['clock'] = (768 / 1024, 768 / 1024, 960 / 1024, 960 / 1024)
p.texture('pw_sheet', SHEET)

noise = np.random.default_rng(31).normal(0, 3, (256, 256, 1))
satin = np.array((236, 232, 222.)) + 9 * np.sin(np.arange(256) * 2 * math.pi / 32)[None, :, None] + noise
satin = Image.fromarray(np.clip(satin, 0, 255).astype(np.uint8))
d = ImageDraw.Draw(satin)
for y in range(206, 256, 16):
    for x in range(0, 256, 16):
        d.ellipse((x + 3, y + 3, x + 13, y + 13), outline=(190, 182, 166), width=2)
p.texture('pw_satin', satin, plain=True)

# ---------------------------------------------------------------------------------------------------------------- meshes
LAMPS = [(-9.6, -19.6), (-6.6, -20.2), (-9.2, -15.6), (-6.2, -15.8), (-3.2, -16.0), (-3.2, -19.6)]
LAMP_Z = C - 0.85
# red, blue, velvet, green, black, brown leather
PAINTS = [(150, 30, 24), (30, 58, 112), (96, 14, 30), (44, 90, 66), (30, 28, 30), (110, 72, 40)]


class Lit(sets.Mesh):
    """Warm pools under the hanging lamps on a darker ground."""

    def material(self, texture):
        if texture in self.materials:  # the set would copy and pack the texture again for every face
            return self.materials.index(texture)
        return super().material(texture)

    def face(self, points, normal, texture='cj_wood1', colour=(255, 255, 255), *args, **kw):
        # A strong colour on the points looks pale in the light of the game, so it goes into a material of its own.
        if texture == W and max(colour) < 200 and (max(colour) - min(colour) > 35 or max(colour) < 75):
            k = min(range(len(PAINTS)), key=lambda i: sum((a - b) ** 2 for a, b in zip(PAINTS[i], colour)))
            texture, colour = 'paint%d' % k, (255, 255, 255)
        super().face(points, normal, texture, colour, *args, **kw)

    def part(self):
        part = super().part()
        part.materials = [dff.material(W, colour=PAINTS[int(x['texture'][5:])] + (255,)) if x['texture'].startswith('paint') else x
                          for x in part.materials]
        d = np.stack([np.linalg.norm((part.v - (x, y, LAMP_Z - 0.4)) * (1, 1, 0.65), axis=1) for x, y in LAMPS], 1)
        k = np.clip(0.66 + 0.40 * np.exp(-(d / 1.9) ** 2).sum(1), 0.66, 1.14)[:, None] * (1.0, 0.91, 0.77)
        for colours in (part.day, part.night):
            colours[:, :3] = np.clip(colours[:, :3] * k, 0, 255)
        return part


S = sets.Set(p, 'shell', (0, 0, 0), -90, 1)  # its frame is the frame of the building
S.mesh = m = Lit(S)
G = sets.Set(p, 'glass', (0, 0, 0), -90, 2)
g = G.mesh
SOLIDS = []  # (name, low, high) of things that stand on the floor, to find people in them
rng = np.random.default_rng(18700)


FACES = []  # flat faces that stop people. A set keeps only boxes, so we add these to its model at the end.


def solid_faces(points):
    """Collision of a flat face whose points go counter-clockwise as seen from its front."""
    FACES.append(np.array(points, float))


def surface(points, normal, *args, solid=True, **kw):
    """A face that also stops people."""
    q = np.array(points, float)
    m.face(q, normal, *args, **kw)
    if np.cross(q[1] - q[0], q[2] - q[0]) @ normal < 0:
        q = q[::-1]
    if solid:
        solid_faces(q)


def stop(name, low, high):
    m.solid(low, high)
    SOLIDS.append((name, np.array(low, float), np.array(high, float)))


def box(low, high, texture='cj_wood1', colour=(255, 255, 255), tile=1.0, **kw):
    m.box(low, high, texture, colour, tile, **kw)


def card(name, centre, normal, width, height, tilt=0.0, light=1.1):
    """A sign or paper of the sheet. It faces `normal`, which is level."""
    n = np.array(normal, float)
    n /= np.linalg.norm(n)
    right, up = np.cross((0, 0, 1.0), n), np.array((0, 0, 1.0))
    a = math.radians(tilt)
    right, up = right * math.cos(a) + up * math.sin(a), up * math.cos(a) - right * math.sin(a)
    c = np.array(centre, float)
    q = [c - right * width / 2 - up * height / 2, c + right * width / 2 - up * height / 2,
         c + right * width / 2 + up * height / 2, c - right * width / 2 + up * height / 2]
    u0, v0, u1, v1 = REGIONS[name]
    m.face(q, n, 'pw_sheet', uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=light)


def tag(i, centre, normal=(-1, 0, 0), tilt=6):
    card('tag%d' % (i % len(PRICES)), centre, normal, 0.13, 0.065, tilt if i % 2 else -tilt, 1.15)


# ---------------------------------------------------------------------------------------------------------------- the fronts
DOOR_U = (0.37, 1.26)
DOOR_TOP = F + 2.07

# The west window next to the door: the door, a side pane and a pane above both.
WEST.pane(1.40, 2.76, SILL, DOOR_TOP)
WEST.pane(0.37, 2.76, DOOR_TOP + 0.07, HEAD)
WEST.bar(0.25, DOOR_U[0], F - 0.05, HEAD)
WEST.bar(DOOR_U[1], 1.40, F - 0.05, DOOR_TOP, v1=DEPTH_W)
WEST.bar(2.76, 2.82, SILL, HEAD)
WEST.bar(DOOR_U[1], 2.76, DOOR_TOP, DOOR_TOP + 0.07, v1=DEPTH_W)
WEST.bar(DOOR_U[0], DOOR_U[1], DOOR_TOP, DOOR_TOP + 0.07, v1=0.06)
WEST.bar(DOOR_U[0], 2.76, HEAD - 0.04, HEAD + 0.02)
WEST.bar(1.40, 2.82, SILL - 0.07, SILL + 0.02)
WEST.reveal(*DOOR_U, F, DOOR_TOP, DEPTH_W, floor=True)
WEST.reveal(1.40, 2.76, SILL, DOOR_TOP, DEPTH_W)
WEST.reveal(0.37, 2.76, DOOR_TOP + 0.07, HEAD, DEPTH_W)
# The three other windows.
WINDOWS = ((WEST, 3.01, 5.20, DEPTH_W), (SOUTH, 0.46, 4.72, DEPTH_S), (SOUTH, 5.16, 9.06, DEPTH_S))
for f, u0, u1, depth in WINDOWS:
    f.pane(u0, u1, SILL, HEAD)
    for a, b in ((u0 - 0.03, u0 + 0.02), (u1 - 0.02, u1 + 0.03), ((u0 + u1) / 2 - 0.022, (u0 + u1) / 2 + 0.022)):
        f.bar(a, b, SILL, HEAD)
    f.bar(u0, u1, SILL - 0.03, SILL + 0.03)
    f.bar(u0, u1, HEAD - 0.04, HEAD + 0.02)
    f.reveal(u0, u1, SILL, HEAD, depth)
door = p.door('shop_narrow', WEST.at(DOOR_U[0] - 0.03, 0.095, F), math.degrees(math.atan2(WEST.along[1], WEST.along[0])))

# ---------------------------------------------------------------------------------------------------------------- the room
def wall(a, b, holes=()):
    """A wall from a to b, seen from its left. holes: (from, to, low, high) with distances in metres from a. Wood panels below,
    old mustard paint above."""
    a, b = np.array(a, float), np.array(b, float)
    length = np.linalg.norm(b - a)
    way = (b - a) / length
    normal = np.array((-way[1], way[0], 0))
    cuts = sorted({0.0, length} | {float(s) for s in np.arange(1.2, length, 1.2)} | {h[i] for h in holes for i in (0, 1)})
    heights = sorted({F, F + 1.1, F + 2.2, F + 3.1, C} | {h[i] for h in holes for i in (2, 3)})
    for s0, s1 in zip(cuts, cuts[1:]):
        for z0, z1 in zip(heights, heights[1:]):
            if any(h[0] < (s0 + s1) / 2 < h[1] and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                continue
            q = [(*(a + way * s0), z0), (*(a + way * s1), z0), (*(a + way * s1), z1), (*(a + way * s0), z1)]
            low = z1 <= F + 1.1 + 1e-6
            shade = 0.82 if z1 <= F + 0.2 or z0 >= F + 3.1 else 1.0
            if low:
                surface(q, normal, 'mp_apt1_woodpanel', (185, 160, 140), 1.1, light=shade)
            else:
                surface(q, normal, 'cj_white_wall2', (176, 146, 92), 2.0, light=shade)
    for s0, s1 in zip(cuts, cuts[1:]):  # a rail on top of the panels
        if not any(h[0] < (s0 + s1) / 2 < h[1] and h[2] < F + 1.12 < h[3] for h in holes):
            q = [(*(a + way * s + normal[:2] * 0.012), z) for s, z in ((s0, F + 1.08), (s1, F + 1.08), (s1, F + 1.14), (s0, F + 1.14))]
            m.face(q, normal, 'cj_wood1', (120, 86, 60))


def hole(f, a, b, u0, u1, z0, z1, depth):
    """The opening of a front as a hole of wall(a, b)."""
    a, b = np.array(a, float), np.array(b, float)
    way = (b - a) / np.linalg.norm(b - a)
    s0, s1 = sorted(float((f.at(u, depth, 0)[:2] - a) @ way) for u in (u0, u1))
    return s0, s1, z0, z1


wall(NW, SW, [hole(WEST, NW, SW, *DOOR_U, F, DOOR_TOP, DEPTH_W), hole(WEST, NW, SW, 1.40, 2.76, SILL, DOOR_TOP, DEPTH_W),
              hole(WEST, NW, SW, 0.37, 2.76, DOOR_TOP + 0.07, HEAD, DEPTH_W), hole(WEST, NW, SW, 3.01, 5.20, SILL, HEAD, DEPTH_W)])
wall(SW, SE, [hole(SOUTH, SW, SE, 0.46, 4.72, SILL, HEAD, DEPTH_S), hole(SOUTH, SW, SE, 5.16, 9.06, SILL, HEAD, DEPTH_S)])
wall(SE, NE)
wall(NE, NW)

corner = lambda s, t: (np.array(SW) * (1 - s) + np.array(SE) * s) * (1 - t) + (np.array(NW) * (1 - s) + np.array(NE) * s) * t
for i in range(8):
    for j in range(8):
        q = [corner((i + a) / 8, (j + b) / 8) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
        edge = 0.85 if i in (0, 7) or j in (0, 7) else 1.0
        surface([(x, y, F) for x, y in q], np.array((0, 0, 1.0)), 'ws_stationfloor', (150, 122, 96), 1.6, light=edge)
        surface([(x, y, C) for x, y in q], np.array((0, 0, -1.0)), 'tiletop', (150, 132, 104), 2.4, light=edge)
for y in (-19.9, -16.0):
    box((west_x(y), y - 0.09, C - 0.16), (EAST, y + 0.09, C), 'pw_light', (100, 72, 50))

# ---------------------------------------------------------------------------------------------------------------- the counter
CX0, CX1 = -4.35, -3.75  # front and back of the counter
CY0, CY1, CASE = -20.0, -14.7, -16.4  # south end, north end, and where the glass case begins
TOP = F + 1.05

# The closed part with the wire screen.
box((CX0 + 0.04, CY0, F), (CX0 + 0.1, CASE, TOP - 0.05), 'mp_apt1_woodpanel', (150, 112, 86), 1.1, skip='z')
for y in (CY0, CASE - 0.04):
    box((CX0 + 0.1, y, F), (CX1 - 0.02, y + 0.04, TOP - 0.05), 'mp_apt1_woodpanel', (150, 112, 86), 1.1, skip='zx')
for y in np.arange(CY0 + 0.2, CASE - 0.5, 0.82):
    box((CX0 + 0.02, y, F + 0.18), (CX0 + 0.04, y + 0.62, TOP - 0.2), 'cj_wood1', (96, 68, 46), skip='X')
box((CX0 + 0.04, CY0, F + 0.35), (CX1 - 0.04, CASE, F + 0.38), colour=(130, 96, 68))  # the shelf of the clerk
box((CX0 - 0.06, CY0 - 0.04, TOP - 0.05), (CX1 + 0.02, CASE, TOP), colour=(165, 118, 76))
stop('counter', (CX0 - 0.06, CY0 - 0.04, F), (CX1 + 0.02, CASE, TOP))
STEEL_DARK = (78, 80, 84)
SCREEN_X, SCREEN_TOP = CX0 + 0.14, F + 2.2
GAP = (-18.05, -17.35)  # where things are passed through
for y in np.arange(CY0 + 0.05, CASE - 0.01, 0.135):
    low = TOP + (0.24 if GAP[0] < y < GAP[1] else 0)
    m.rod((SCREEN_X, y, low), (SCREEN_X, y, SCREEN_TOP), 0.008, colour=STEEL_DARK, sides=4, caps=False)
for z in (TOP + 0.5, SCREEN_TOP):
    box((SCREEN_X - 0.015, CY0, z - 0.015), (SCREEN_X + 0.015, CASE, z + 0.015), 'metalic_64', STEEL_DARK)
for y in (CY0 + 0.02, GAP[0], GAP[1], CASE - 0.02):
    box((SCREEN_X - 0.022, y - 0.022, TOP), (SCREEN_X + 0.022, y + 0.022, SCREEN_TOP), 'metalic_64', STEEL_DARK, skip='z')
box((SCREEN_X - 0.015, GAP[0], TOP + 0.225), (SCREEN_X + 0.015, GAP[1], TOP + 0.255), 'metalic_64', STEEL_DARK)
m.solid((SCREEN_X - 0.02, CY0, TOP), (SCREEN_X + 0.02, CASE, SCREEN_TOP))
# The south end of the clerk's side: the same screen down to the floor.
for x in np.arange(SCREEN_X + 0.14, EAST - 0.05, 0.14):
    m.rod((x, CY0, F + 1.1), (x, CY0, SCREEN_TOP), 0.008, colour=STEEL_DARK, sides=4, caps=False)
box((CX1 - 0.02, CY0 - 0.02, F), (EAST, CY0 + 0.02, F + 1.1), 'mp_apt1_woodpanel', (150, 112, 86), 1.1, skip='z')
box((SCREEN_X, CY0 - 0.015, SCREEN_TOP - 0.015), (EAST, CY0 + 0.015, SCREEN_TOP + 0.015), 'metalic_64', STEEL_DARK)
stop('screen', (SCREEN_X, CY0 - 0.02, F), (EAST, CY0 + 0.02, SCREEN_TOP))
card('main', (SCREEN_X - 0.03, (CY0 + CASE) / 2, SCREEN_TOP + 0.3), (-1, 0, 0), 3.0, 0.5625)
box((SCREEN_X - 0.028, (CY0 + CASE) / 2 - 1.53, SCREEN_TOP + 0.0), (SCREEN_X + 0.0, (CY0 + CASE) / 2 + 1.53, SCREEN_TOP + 0.6), colour=(80, 56, 40))
card('terms', (SCREEN_X - 0.03, -19.35, TOP + 0.55), (-1, 0, 0), 0.36, 0.45)
card('heard', (SCREEN_X - 0.03, -16.95, TOP + 0.52), (-1, 0, 0), 0.30, 0.225, tilt=-5)
for y, wide, high, z in ((-19.35, 0.36, 0.45, 0.55), (-16.95, 0.29, 0.21, 0.52)):  # the backs of the papers, for Hal
    box((SCREEN_X - 0.026, y - wide / 2, TOP + z - high / 2), (SCREEN_X - 0.02, y + wide / 2, TOP + z + high / 2), W, (214, 208, 192))
card('open', (CX0 + 0.012, -19.4, F + 0.62), (-1, 0, 0), 0.4, 0.2)
card('gold', (CX0 + 0.012, -17.4, F + 0.6), (-1, 0, 0), 1.0, 0.31)
# A bell, a ticket book and a ring box on the counter.
m.rod((CX0 + 0.04, -17.15, TOP), (CX0 + 0.04, -17.15, TOP + 0.05), 0.05, colour=(255, 214, 120), sides=8, end_radius=0.012)
box((CX0 - 0.02, -17.86, TOP), (CX0 + 0.11, -17.66, TOP + 0.02), W, (228, 214, 150))
box((CX0 + 0.0, -17.55, TOP), (CX0 + 0.09, -17.46, TOP + 0.05), W, (110, 30, 36))
S.game(2369, -4.0, -18.9, TOP, spin=-90)

# The glass case with watches and jewellery.
box((CX0, CASE, F), (CX1, CY1, F + 0.78), 'mp_apt1_woodpanel', (170, 128, 96), 1.1, skip='z')
box((CX0 + 0.03, CASE + 0.03, F + 0.78), (CX1 - 0.03, CY1 - 0.03, F + 0.80), W, (112, 22, 34), skip='z')
for x in (CX0, CX1 - 0.025):
    for y in (CASE, CY1 - 0.025):
        box((x, y, F + 0.78), (x + 0.025, y + 0.025, TOP), 'metalic_64', (200, 180, 130), skip='z')
    box((x, CASE, TOP - 0.025), (x + 0.025, CY1, TOP), 'metalic_64', (200, 180, 130))
for y in (CASE, CY1 - 0.025):
    box((CX0, y, TOP - 0.025), (CX1, y + 0.025, TOP), 'metalic_64', (200, 180, 130))
for q, n in (([(CX0 + 0.012, CASE, F + 0.8), (CX0 + 0.012, CY1, F + 0.8), (CX0 + 0.012, CY1, TOP - 0.02), (CX0 + 0.012, CASE, TOP - 0.02)], (-1, 0, 0)),
             ([(CX0, CASE, TOP - 0.008), (CX1, CASE, TOP - 0.008), (CX1, CY1, TOP - 0.008), (CX0, CY1, TOP - 0.008)], (0, 0, 1))):
    g.face(q, n, 'a51_glass', (210, 210, 210), uv=[(0.02, 0.02), (0.14, 0.02), (0.14, 0.14), (0.02, 0.14)])
stop('glass case', (CX0, CASE, F), (CX1, CY1, TOP))
for y in (-16.15, -15.55):
    watch = S.game(2710, -4.12, y, TOP - 0.25, spin=-90 + float(rng.uniform(-15, 15)))
def flat(x0, y0, x1, y1, z, colour):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1), W, colour, light=1.25)


GOLD_, SILVER = (255, 206, 100), (228, 232, 240)
flat(CX0 + 0.08, -15.3, CX1 - 0.08, -14.78, F + 0.803, (30, 28, 30))
for i in range(4):
    for j in range(4):  # rings in rows on black velvet
        x, y, c = CX0 + 0.12 + 0.11 * j, -15.25 + 0.12 * i, GOLD_ if (i + j) % 3 else SILVER
        turn = [(math.cos(t * math.pi / 4), math.sin(t * math.pi / 4)) for t in range(9)]
        for (c0, s0), (c1, s1) in zip(turn, turn[1:]):
            m.face([(x + 0.02 + r * u, y + 0.02 + r * v, F + 0.806) for r, u, v in ((0.022, c0, s0), (0.022, c1, s1), (0.013, c1, s1), (0.013, c0, s0))],
                   (0, 0, 1), W, c, light=1.25)
for k, y in enumerate((-15.95, -15.87, -15.79)):  # chains
    for i in range(12):
        x = CX0 + 0.07 + 0.036 * i
        d = 0.005 if i % 2 else -0.005
        m.face([(x, y - d, F + 0.806), (x + 0.036, y + d, F + 0.806), (x + 0.036, y + d + 0.006, F + 0.806), (x, y - d + 0.006, F + 0.806)],
               (0, 0, 1), W, GOLD_ if k != 1 else SILVER, light=1.25)
for i, y in enumerate((-16.2, -15.75, -15.2, -14.85)):
    tag(i + 4, (CX0 - 0.004, y, F + 0.72))


# ---------------------------------------------------------------------------------------------------------------- behind the counter
def radio(x, y, z):
    """A radio cassette recorder that faces west."""
    box((x, y - 0.27, z), (x + 0.14, y + 0.27, z + 0.24), W, (44, 42, 46), skip='z')
    for side in (-0.16, 0.16):
        m.rod((x - 0.012, y + side, z + 0.11), (x, y + side, z + 0.11), 0.085, 'pw_cloth', (220, 220, 220), sides=10)
    box((x - 0.006, y - 0.06, z + 0.06), (x, y + 0.06, z + 0.16), W, (130, 132, 136), skip='X')
    for dy in (-0.2, 0.2):
        box((x + 0.05, y + dy - 0.012, z + 0.24), (x + 0.08, y + dy + 0.012, z + 0.29), 'metalic_64', (150, 150, 155), skip='z')
    box((x + 0.05, y - 0.212, z + 0.29), (x + 0.08, y + 0.212, z + 0.312), 'metalic_64', (150, 150, 155))


def toolbox(x, y, z, colour):
    box((x, y - 0.24, z), (x + 0.24, y + 0.24, z + 0.17), W, colour, skip='z')
    box((x - 0.006, y - 0.05, z + 0.10), (x, y + 0.05, z + 0.14), 'metalic_64', (200, 200, 205), skip='X')
    for dy in (-0.14, 0.12):
        box((x + 0.11, y + dy, z + 0.17), (x + 0.13, y + dy + 0.02, z + 0.22), 'metalic_64', (90, 90, 94), skip='z')
    box((x + 0.11, y - 0.14, z + 0.22), (x + 0.13, y + 0.14, z + 0.245), 'metalic_64', (90, 90, 94))


def parcel(x, y, z, sx, sy, sz, number):
    """A cardboard box with its pawn tag, taped shut."""
    shade = ((205, 172, 130), (168, 140, 108), (222, 196, 160))[number % 3]
    box((x, y, z), (x + sx, y + sy, z + sz), 'chipboard_256128', shade, 0.6, skip='z')
    box((x - 0.002, y + sy * 0.18, z), (x, y + sy * 0.26, z + sz), W, (170, 140, 96), skip='Xz')
    tag(number, (x - 0.004, y + sy * 0.64, z + sz * 0.55))


def case(x, y, z, width, height, colour, number):
    """A suitcase or the case of an instrument, lying with its handle to the front."""
    box((x, y, z), (x + 0.3, y + width, z + height), W, colour)  # closed below: the upper ones are seen from under their shelf
    for a in (0.2, 0.75):
        box((x - 0.006, y + width * a, z + height * 0.55), (x, y + width * a + 0.05, z + height * 0.75), 'metalic_64', (220, 222, 225), skip='X')
    box((x - 0.035, y + width * 0.4, z + height * 0.28), (x - 0.005, y + width * 0.6, z + height * 0.42), W, (30, 28, 30), skip='X')
    tag(number, (x - 0.004, y + width * 0.12, z + height * 0.3))


def camera(x, y, z):
    box((x, y - 0.08, z), (x + 0.07, y + 0.08, z + 0.10), W, (36, 34, 36), skip='z')
    box((x + 0.01, y - 0.075, z + 0.10), (x + 0.06, y + 0.075, z + 0.122), 'metalic_64', (210, 212, 215), skip='z')
    m.rod((x - 0.06, y, z + 0.052), (x, y, z + 0.052), 0.038, 'metalic_64', (90, 92, 96), sides=8)


# Deep shelves along the east wall, up to the screen: the things that are still in their 90 days.
SHELF_X = EAST - 0.44
for y in np.arange(CY0 + 0.1, -14.55, 1.34):
    box((SHELF_X, y, F), (SHELF_X + 0.04, y + 0.04, F + 2.45), 'metalic_64', (110, 112, 116))
for z in (0.06, 0.68, 1.30, 1.92, 2.45):
    box((SHELF_X, CY0 + 0.1, F + z), (EAST, -14.56, F + z + 0.035), colour=(140, 105, 74))
stop('back shelves', (SHELF_X, CY0 + 0.1, F), (EAST, -14.56, F + 2.5))
BACK = SHELF_X + 0.06
for i, y in enumerate(np.arange(CY0 + 0.25, -15.1, 0.52)):
    parcel(BACK, y, F + 0.095, 0.3, 0.38, 0.22 + 0.06 * (i % 3), i)
    if i % 3 == 0:
        toolbox(BACK, y + 0.2, F + 0.715, ((150, 36, 30), (36, 70, 120), (80, 90, 60))[(i // 3) % 3])
        tag(i + 2, (BACK - 0.008, y + 0.33, F + 0.79))
    elif i % 3 == 1:
        camera(BACK + 0.03, y + 0.2, F + 0.715)
        tag(i + 3, (SHELF_X - 0.004, y + 0.2, F + 0.695))
    else:
        parcel(BACK, y, F + 0.715, 0.28, 0.34, 0.26, i + 5)
for i, y in enumerate((-19.4, -16.4)):
    radio(BACK, y, F + 1.335)
    tag(i + 1, (BACK - 0.016, y - 0.02, F + 1.37))
RADIO = (BACK + 0.07, -19.4, F + 1.46)
music.add(p, 'radio', RADIO, 'K-DST', hours=(9, 18), volume=0.35, reach=11)
for number, y, z in ((1785, -18.5, 1.335), (1783, -17.6, 1.335), (1788, -15.4, 1.335)):
    S.game(number, EAST - 0.24, y, F + z, spin=-90)
    tag(int(-y), (SHELF_X - 0.004, y + 0.1, F + z - 0.02))
for i, y in enumerate(np.arange(CY0 + 0.3, -14.9, 0.72)):
    if i % 2:
        case(BACK, y, F + 1.955, 0.62, 0.22 + 0.06 * (i % 3), PAINTS[(5, 1, 0, 4)[i % 4]], i)
        if i % 3 == 0:
            case(BACK, y + 0.05, F + 2.235, 0.5, 0.16, PAINTS[3], i + 2)
    else:
        parcel(BACK, y, F + 1.955, 0.32, 0.5 - 0.1 * (i % 3), 0.28 + 0.05 * (i % 3), i + 3)
# Hal's safe in the north end, and his stool.
safe = S.game(2332, -2.4, -13.55, F, spin=-90)
stop('safe', (-2.85, -14.0, F), (-1.9, -13.05, F + 0.95))
for dx, dy in ((-0.11, -0.11), (0.11, -0.11), (-0.11, 0.11), (0.11, 0.11)):
    m.rod((-2.72 + dx * 1.3, -18.7 + dy * 1.3, F), (-2.72 + dx * 0.8, -18.7 + dy * 0.8, F + 0.62), 0.018, 'cj_wood1', sides=5, caps=False)
m.rod((-2.72, -18.7, F + 0.62), (-2.72, -18.7, F + 0.67), 0.17, 'cj_red_leather', sides=10)
m.solid((-2.89, -18.87, F), (-2.55, -18.53, F + 0.67))
m.rod((EAST - 0.03, -14.0, F + 3.15), (EAST, -14.0, F + 3.15), 0.02, colour=(150, 150, 150))
card('clock', (EAST - 0.035, -14.0, F + 3.15), (-1, 0, 0), 0.55, 0.55)

# ---------------------------------------------------------------------------------------------------------------- north wall: guitars and amplifiers


def outline_body(x, y, z, outline, colour, texture, thick=0.09):
    """A guitar body from its outline of (height, half width), seen from the south."""
    for (h0, w0), (h1, w1) in zip(outline, outline[1:]):
        m.face([(x - w0, y, z + h0), (x + w0, y, z + h0), (x + w1, y, z + h1), (x - w1, y, z + h1)], (0, -1, 0), texture, colour, 0.5, light=1.15)
        for side in (-1, 1):
            m.face([(x + side * w0, y, z + h0), (x + side * w0, y + thick, z + h0), (x + side * w1, y + thick, z + h1), (x + side * w1, y, z + h1)],
                   (side, 0, 0), 'cj_wood1', (130, 90, 60), 0.5)
    for h, w, n in ((outline[0][0], outline[0][1], -1), (outline[-1][0], outline[-1][1], 1)):
        m.face([(x - w, y, z + h), (x + w, y, z + h), (x + w, y + thick, z + h), (x - w, y + thick, z + h)], (0, 0, n), 'cj_wood1', (130, 90, 60))


def guitar(x, z, kind, colour):
    y = NORTH - 0.13
    if kind == 'acoustic':
        outline_body(x, y, z, [(0.0, 0.05), (0.04, 0.14), (0.12, 0.19), (0.20, 0.17), (0.28, 0.122), (0.36, 0.14), (0.43, 0.13), (0.48, 0.06)], colour, 'pw_light')
        m.rod((x, y - 0.002, z + 0.30), (x, y, z + 0.30), 0.052, W, (30, 20, 14), sides=12)
        box((x - 0.065, y - 0.012, z + 0.11), (x + 0.065, y, z + 0.14), W, (50, 30, 20))
        neck = 0.46
    else:
        outline_body(x, y, z, [(0.0, 0.07), (0.05, 0.16), (0.15, 0.17), (0.23, 0.11), (0.31, 0.14), (0.37, 0.12), (0.39, 0.05)], colour, W, 0.05)
        box((x - 0.075, y - 0.006, z + 0.07), (x + 0.075, y, z + 0.29), W, (230, 225, 212), skip='Y')
        for h in (0.13, 0.22):
            box((x - 0.05, y - 0.02, z + h), (x + 0.05, y - 0.006, z + h + 0.035), W, (30, 28, 30), skip='Y')
        m.rod((x + 0.09, y - 0.025, z + 0.09), (x + 0.09, y, z + 0.09), 0.018, sides=6)
        neck = 0.37
    box((x - 0.027, y - 0.012, z + neck), (x + 0.027, y + 0.02, z + 0.93), colour=(80, 50, 32))
    for i in range(7):
        h = neck + 0.04 + 0.06 * i
        box((x - 0.027, y - 0.016, z + h), (x + 0.027, y - 0.012, z + h + 0.005), 'metalic_64', (220, 220, 225), skip='Yz')
    box((x - 0.045, y - 0.012, z + 0.93), (x + 0.045, y + 0.012, z + 1.08), colour=(70, 40, 26))
    for i in range(3):
        for side in (-1, 1):
            box((x + side * 0.045, y - 0.006, z + 0.955 + 0.04 * i), (x + side * 0.045 + side * 0.022, y + 0.008, z + 0.975 + 0.04 * i), 'metalic_64')
    for dx in (-0.013, 0.0, 0.013):
        box((x + dx - 0.0012, y - 0.02, z + 0.12), (x + dx + 0.0012, y - 0.018, z + 0.98), W, (215, 212, 200), skip='YzZ')
    box((x - 0.035, y + 0.02, z + 0.90), (x + 0.035, NORTH, z + 0.925), 'metalic_64', (60, 60, 62))


for x, z, kind, colour, price in ((-10.05, F + 1.45, 'acoustic', (255, 205, 140), 3), (-9.45, F + 1.6, 'electric', (170, 34, 28), 4),
                                  (-8.85, F + 1.45, 'acoustic', (200, 140, 90), 7), (-8.25, F + 1.6, 'electric', (28, 56, 130), 4),
                                  (-7.65, F + 1.45, 'electric', (36, 32, 34), 3), (-7.05, F + 1.6, 'acoustic', (255, 225, 170), 0)):
    guitar(x, z, kind, colour)
    tag(price, (x + 0.11, NORTH - 0.14, z + 0.0), (0, -1, 0))
card('nofire', (-8.55, NORTH - 0.008, F + 3.0), (0, -1, 0), 2.4, 0.45)


def amplifier(x, z, width, height):
    y0 = NORTH - 0.36
    box((x, y0, z), (x + width, NORTH, z + height), W, (34, 32, 34), skip='z')
    m.face([(x + 0.04, y0 - 0.004, z + 0.04), (x + width - 0.04, y0 - 0.004, z + 0.04), (x + width - 0.04, y0 - 0.004, z + height - 0.13),
            (x + 0.04, y0 - 0.004, z + height - 0.13)], (0, -1, 0), 'pw_cloth', (200, 200, 200), fit=True)
    box((x + 0.04, y0 - 0.006, z + height - 0.11), (x + width - 0.04, y0, z + height - 0.03), 'metalic_64', (190, 180, 140), skip='Y')
    for i in range(int((width - 0.16) / 0.09)):
        box((x + 0.1 + 0.09 * i, y0 - 0.022, z + height - 0.09), (x + 0.135 + 0.09 * i, y0 - 0.006, z + height - 0.055), W, (30, 28, 28), skip='Y')


for x, z, width, height in ((-10.15, 0.0, 0.75, 0.62), (-9.3, 0.0, 0.62, 0.52), (-9.27, 0.52, 0.55, 0.34), (-8.55, 0.0, 0.8, 0.68), (-7.6, 0.0, 0.55, 0.46)):
    amplifier(x, F + z, width, height)
stop('amplifiers', (-10.15, NORTH - 0.36, F), (-7.05, NORTH, F + 0.86))
tag(3, (-9.8, NORTH - 0.37, F + 0.62 - 0.05), (0, -1, 0))
tag(0, (-8.1, NORTH - 0.37, F + 0.64), (0, -1, 0))
# A pair of tall speakers, the surfboard of someone, and a stag head that came with a loan.
for x in (-6.55, -5.95):
    S.game(2229, x, -13.3, F)
    stop('speaker', (x - 0.19, -13.56, F), (x + 0.19, NORTH, F + 1.4))
tag(4, (-6.25, -13.57, F + 0.9), (0, -1, 0))
board = S.game(2405, -5.15, -13.12, F)
stop('surfboard', (-5.43, -13.22, F), (-4.87, NORTH, F + 2.5))
S.game(1736, -4.2, NORTH - 0.33, F + 2.35)
tag(6, (-4.2, NORTH - 0.02, F + 2.2), (0, -1, 0))
# A rack of fishing rods and golf clubs in a barrel.
m.rod((-4.3, -13.45, F), (-4.3, -13.45, F + 0.55), 0.2, 'cj_wood1', (130, 92, 64), sides=12, caps=False, inside=True)
for h in (0.08, 0.47):
    m.rod((-4.3, -13.45, F + h), (-4.3, -13.45, F + h + 0.035), 0.207, 'metalic_64', (70, 70, 72), sides=12, caps=False)
for i in range(4):  # golf clubs
    a = i * 1.5
    foot = (-4.3 + 0.05 * math.cos(a), -13.45 + 0.05 * math.sin(a), F + 0.05)
    end = np.array((-4.3 + 0.19 * math.cos(a), -13.45 + 0.19 * math.sin(a), F + 1.0 + 0.06 * i))
    m.rod(foot, end, 0.009, colour=(200, 202, 208), sides=4, caps=False)
    m.rod(end - (end - foot) * 0.04, end + (end - foot) * 0.2, 0.018, W, (30, 28, 30), sides=5)
for i in range(3):  # fishing rods with their reels
    a = 0.7 + i * 2.1
    foot = np.array((-4.3 - 0.06 * math.cos(a), -13.45 - 0.06 * math.sin(a), F + 0.05))
    end = np.array((-4.3 + 0.3 * math.cos(a), -13.45 - 0.14 - 0.02 * i + 0.1 * math.sin(a), F + 2.0 + 0.12 * i))
    m.rod(foot, end, 0.011, 'cj_wood1', (110, 70, 44), sides=4, end_radius=0.003, caps=False)
    hold = foot + (end - foot) * 0.42
    m.rod(hold - (0.03, 0, 0), hold + (0.03, 0, 0), 0.035, colour=(190, 192, 198), sides=8)
stop('barrel', (-4.52, -13.67, F), (-4.08, -13.23, F + 1.1))
tag(2, (-4.3, -13.665, F + 0.34), (0, -1, 0))

# ---------------------------------------------------------------------------------------------------------------- west wall: televisions
TY0, TY1 = -16.3, -13.55
TX = west_x(TY0)
for y in (TY0, (TY0 + TY1) / 2 - 0.02, TY1 - 0.04):
    for x in (west_x(y) + 0.02, west_x(y) + 0.52):
        box((x, y, F), (x + 0.04, y + 0.04, F + 2.27), 'metalic_64', (100, 102, 106))
for z in (0.14, 0.9, 1.66, 2.27):  # the large sets are 71 cm high
    q = [(west_x(TY0), TY0), (west_x(TY0) + 0.58, TY0), (west_x(TY1) + 0.58, TY1), (west_x(TY1), TY1)]
    m.face([(x, y, F + z) for x, y in q], (0, 0, 1), 'cj_wood1', (140, 105, 74))
    m.face([(x, y, F + z - 0.035) for x, y in q], (0, 0, -1), 'cj_wood1', (90, 66, 48))
    m.face([(*q[1], F + z - 0.035), (*q[2], F + z - 0.035), (*q[2], F + z), (*q[1], F + z)], (1, 0, 0), 'cj_wood1', (170, 128, 90))
    for i in (0, 2):
        m.face([(*q[i], F + z - 0.035), (*q[i + 1], F + z - 0.035), (*q[i + 1], F + z), (*q[i], F + z)], (0, i - 1, 0), 'cj_wood1', (140, 105, 74))
stop('television rack', (west_x(TY0), TY0, F), (west_x(TY1) + 0.6, TY1, F + 2.35))
for number, y, z in ((1752, -15.8, 0.14), (1750, -14.95, 0.14), (1749, -14.1, 0.14), (1747, -15.75, 0.9), (1786, -14.55, 0.9),
                     (1749, -15.7, 1.66), (1750, -14.75, 1.66)):
    S.game(number, west_x(y) + 0.31, y, F + z, spin=90)
    tag(int(abs(y * 3)), (west_x(y) + 0.59, y + 0.18, F + z - 0.02), (1, 0, 0))
for i, y in enumerate((-16.1, -15.35, -14.6, -13.95)):
    x = west_x(y) + 0.14
    if i % 2:
        box((x, y, F + 2.27), (x + 0.34, y + 0.5, F + 2.49), W, PAINTS[(5, 0)[i // 2]], skip='z')
        box((x + 0.34, y + 0.18, F + 2.35), (x + 0.37, y + 0.32, F + 2.4), W, (30, 28, 30), skip='x')
    else:
        box((x, y, F + 2.27), (x + 0.34, y + 0.4, F + 2.55), 'chipboard_256128', (190, 160, 122), 0.6, skip='z')
card('tvs', (west_x(-14.9) + 0.07, -14.9, F + 2.85), (1, 0, 0), 1.9, 0.356)

# ---------------------------------------------------------------------------------------------------------------- the windows, from inside
# A low display below the sills, along the south windows and the west window.
def plinth(low, high):
    box(low, high, 'mp_apt1_woodpanel', (130, 96, 72), 1.1, skip='zZ')
    box((low[0], low[1], high[2] - 0.001), high, W, (86, 30, 34), skip='xXyYz')
    stop('window display', low, (high[0], high[1], SHOW + 0.65))


SHOW = F + 0.42
plinth((-9.6, -22.17, F), (-2.6, -21.68, SHOW))
plinth((west_x(-19.95) + 0.01, -20.95, F), (-10.55, -19.95, SHOW))
for number, x, spin in ((1747, -8.9, 0), (1752, -6.0, 0), (1750, -3.2, 0)):
    S.game(number, x, -21.93, SHOW, spin=spin)
    tag(int(-x), (x + 0.2, -22.14, SHOW + 0.06), (0, -1, 0))
S.game(1839, -7.9, -21.92, SHOW)
S.game(1840, -7.35, -21.92, SHOW)
S.game(2192, -4.0, -21.92, SHOW, spin=20)
tag(2, (-4.0, -22.13, SHOW + 0.06), (0, -1, 0))
for x, colour in ((-5.15, (150, 36, 30)), (-4.65, (44, 80, 120))):
    box((x - 0.2, -22.02, SHOW), (x + 0.2, -21.8, SHOW + 0.16), W, colour, skip='z')
    box((x - 0.16, -22.0, SHOW + 0.16), (x + 0.16, -21.82, SHOW + 0.26), 'metalic_64', (120, 122, 126), skip='z')
    tag(int(-x), (x, -22.14, SHOW + 0.06), (0, -1, 0))
radio_y = -20.45
box((-10.85, radio_y - 0.27, SHOW), (-10.71, radio_y + 0.27, SHOW + 0.24), W, (150, 36, 30), skip='z')
for side in (-0.16, 0.16):
    m.rod((-10.862, radio_y + side, SHOW + 0.11), (-10.85, radio_y + side, SHOW + 0.11), 0.085, 'pw_cloth', sides=10)
box((-10.80, radio_y - 0.2, SHOW + 0.24), (-10.76, radio_y + 0.2, SHOW + 0.30), 'metalic_64', (150, 150, 155), skip='z')
tag(1, (-10.99, radio_y, SHOW + 0.06), (-1, 0, 0))
# Signs that hang behind the glass and face the street. Their backs are plain boards.
# Each hangs in one half of its window, beside the middle bar.
for name, centre, normal, wide in (('pawn', (-7.75, -22.0, HEAD - 0.42), (0, -1, 0), 1.2), ('loans', (-3.35, -22.0, HEAD - 0.42), (0, -1, 0), 1.2),
                                   ('gold', (west_x(-20.45) + 0.17, -20.45, HEAD - 0.42), (-1, 0, 0), 0.9)):
    n = np.array(normal, float)
    c = np.array(centre)
    card(name, c + n * 0.012, n, wide, wide * 0.3125)
    half = np.abs(np.cross((0, 0, 1.0), n)) * wide / 2 + np.abs(n) * 0.01 + (0, 0, wide * 0.156)
    box(c - half, c + half, colour=(120, 88, 62))
    for side in (-0.42 * wide, 0.42 * wide):
        at_ = c + np.cross((0, 0, 1.0), n) * side
        m.rod(at_ + (0, 0, 0.18), at_ + (0, 0, HEAD - centre[2] + 0.28), 0.004, colour=(60, 60, 62), sides=4, caps=False)

# The wedding dress on its stand in the corner window.
DRESS = (-10.45, -21.45)


def lathe(centre, profile, sides, texture, colour, squash=1.0, folds=0.0, turn=0.0):
    """A turned shape from (height, radius). squash narrows it from front to back, folds makes waves that fade upwards."""
    top = profile[-1][0]
    across = np.array((math.cos(turn), math.sin(turn), 0))
    deep = np.array((-math.sin(turn), math.cos(turn), 0))
    rings = []
    for h, r in profile:
        wave = folds * max(0.0, 1 - h / 1.0)
        ring = []
        for i in range(sides + 1):
            a = 2 * math.pi * i / sides
            rr = r * (1 + (wave if i % 2 else -wave))
            ring.append(np.array((*centre, 0)) + across * rr * math.cos(a) + deep * rr * squash * math.sin(a) + (0, 0, F + h))
        rings.append(ring)
    for k, (lo, hi) in enumerate(zip(rings, rings[1:])):
        for i in range(sides):
            out = (lo[i] + lo[i + 1] + hi[i] + hi[i + 1]) / 4 - (*centre, F + profile[k][0])
            out[2] = 0
            v0, v1 = 1 - profile[k][0] / top, 1 - profile[k + 1][0] / top
            m.face([lo[i], lo[i + 1], hi[i + 1], hi[i]], out, texture, colour, uv=[(i / sides * 3, v0), ((i + 1) / sides * 3, v0),
                   ((i + 1) / sides * 3, v1), (i / sides * 3, v1)], light=1.0 + 0.1 * math.cos(2 * math.pi * (i + 0.5) / sides - 4.0))


FACING = math.radians(-45)  # its front looks south-west, through the corner
lathe(DRESS, [(0.02, 0.50), (0.22, 0.43), (0.50, 0.31), (0.78, 0.20), (1.00, 0.125)], 24, 'pw_satin', (255, 252, 244), 0.85, 0.07, FACING)
lathe(DRESS, [(1.00, 0.125), (1.05, 0.13), (1.22, 0.175), (1.34, 0.19), (1.41, 0.16), (1.44, 0.065)], 14, 'pw_satin', (255, 252, 244), 0.6, 0.0, FACING)
m.rod((*DRESS, F + 0.985), (*DRESS, F + 1.04), 0.132, W, (214, 190, 170), sides=14, caps=False)
right = np.array((math.cos(FACING), math.sin(FACING), 0))
# the top of the bodice, around the neck of the stand
deep = np.array((-right[1], right[0], 0))
m.face([np.array((*DRESS, F + 1.44)) + 0.065 * (right * math.cos(a) + 0.6 * deep * math.sin(a)) for a in np.arange(14) * math.pi / 7], (0, 0, 1),
       'pw_satin', (255, 252, 244))
for side in (-1, 1):
    a = np.array((*DRESS, F + 1.36)) + right * side * 0.15
    m.rod(a, a + right * side * 0.08 - (0, 0, 0.10), 0.062, 'pw_satin', sides=8, end_radius=0.045)
m.rod((*DRESS, F + 1.43), (*DRESS, F + 1.52), 0.035, 'cj_wood1', sides=8)
m.rod((*DRESS, F + 1.52), (*DRESS, F + 1.56), 0.05, 'cj_wood1', sides=8, end_radius=0.02)
stop('wedding dress', (DRESS[0] - 0.42, DRESS[1] - 0.42, F), (DRESS[0] + 0.42, DRESS[1] + 0.42, F + 1.55))
front = np.array((math.cos(FACING - math.pi / 2), math.sin(FACING - math.pi / 2), 0))
card('dress', np.array((*DRESS, F + 1.21)) + front * 0.125, front, 0.22, 0.11, tilt=5)

# ---------------------------------------------------------------------------------------------------------------- the middle of the room
# A table of odds and ends.
TAB = (-7.9, -18.9, -6.3, -18.1)
box((TAB[0], TAB[1], F + 0.72), (TAB[2], TAB[3], F + 0.76), colour=(150, 110, 76))
for x in (TAB[0] + 0.04, TAB[2] - 0.1):
    for y in (TAB[1] + 0.04, TAB[3] - 0.1):
        box((x, y, F), (x + 0.06, y + 0.06, F + 0.72), colour=(110, 80, 56), skip='zZ')
box((TAB[0] + 0.06, TAB[1] + 0.06, F + 0.2), (TAB[2] - 0.06, TAB[3] - 0.06, F + 0.23), colour=(120, 90, 62))
stop('table', (TAB[0], TAB[1], F), (TAB[2], TAB[3], F + 1.1))
card('unclaimed', (-7.1, TAB[1] - 0.004, F + 0.62), (0, -1, 0), 0.8, 0.2)
# Two crates of video tapes, a typewriter, a sewing machine and a lamp.
for x in (-7.75, -7.35):
    box((x, -18.8, F + 0.76), (x + 0.34, -18.22, F + 0.9), colour=(170, 130, 90), skip='z')
    for k in range(9):
        h = F + 0.95 + 0.012 * ((k * 5) % 3)
        sleeve = ((30, 28, 30), PAINTS[0], PAINTS[1], (190, 150, 90), PAINTS[3])[(k * 3) % 5]
        y = -18.76 + 0.058 * k
        box((x + 0.07, y, F + 0.82), (x + 0.27, y + 0.035, h), W, sleeve, skip='z')
        if k % 3:
            start = x + 0.09 + 0.02 * (k % 4)
            flat(start, y + 0.008, start + 0.08, y + 0.027, h + 0.002, (236, 232, 216))
box((-6.92, -18.68, F + 0.76), (-6.52, -18.34, F + 0.86), W, (60, 100, 90), skip='z')  # typewriter
for k in range(3):
    for i in range(6):
        box((-6.9 + 0.06 * i, -18.67 + 0.055 * k, F + 0.86 + 0.012 * k), (-6.865 + 0.06 * i, -18.635 + 0.055 * k, F + 0.875 + 0.012 * k), W, (30, 30, 32), skip='z')
m.rod((-6.9, -18.4, F + 0.89), (-6.54, -18.4, F + 0.89), 0.028, W, (26, 24, 26))
box((-6.83, -18.41, F + 0.9), (-6.6, -18.4, F + 1.05), W, (236, 232, 216))
S.game(2238, -6.45, -18.2, F + 0.76)
# The glass of the lava lamp of the game is nearly invisible, so it gets a tinted one of ours around it.
p.texture('ar_lava', Image.new('RGBA', (16, 16), (236, 132, 70, 150)), plain=True)
g.rod((-6.45, -18.2, F + 1.07), (-6.45, -18.2, F + 1.46), 0.088, 'ar_lava', sides=8, end_radius=0.075)
S.game(2192, -7.0, -18.2, F + 0.23)
box((-7.75, -18.75, F + 0.23), (-7.3, -18.3, F + 0.5), 'chipboard_256128', (200, 168, 128), 0.6, skip='z')
tag(5, (-7.53, TAB[1] + 0.035, F + 0.35), (0, -1, 0))
tag(6, (-6.5, TAB[1] - 0.006, F + 0.74), (0, -1, 0))
# An exercise bike that has done few miles, and a red tool chest.
bike = S.game(2630, -8.5, -16.2, F, spin=65)
stop('exercise bike', (-9.2, -16.75, F), (-7.8, -15.65, F + 1.25))
CHEST = (-6.5, -15.3, -5.65, -14.78)
box((CHEST[0], CHEST[1], F + 0.08), (CHEST[2], CHEST[3], F + 0.95), W, (150, 36, 30))
for k in range(5):
    z = F + 0.14 + 0.16 * k
    box((CHEST[0] + 0.03, CHEST[1] - 0.012, z), (CHEST[2] - 0.03, CHEST[1], z + 0.13), W, (165, 42, 34), skip='Y')
    box((CHEST[0] + 0.1, CHEST[1] - 0.03, z + 0.09), (CHEST[2] - 0.1, CHEST[1] - 0.012, z + 0.11), 'metalic_64', (220, 222, 226), skip='Y')
for x in (CHEST[0] + 0.08, CHEST[2] - 0.08):
    for y in (CHEST[1] + 0.08, CHEST[3] - 0.08):
        m.rod((x - 0.03, y, F + 0.05), (x + 0.03, y, F + 0.05), 0.05, W, (30, 28, 30))
stop('tool chest', (CHEST[0], CHEST[1], F), (CHEST[2], CHEST[3], F + 0.95))
toolbox(-6.15, -15.05, F + 0.95, (36, 70, 120))
tag(4, (CHEST[0] + 0.2, CHEST[1] - 0.034, F + 0.8), (0, -1, 0))
# A rug, and a mat inside the door.
box((-8.4, -20.3, F), (-5.6, -17.0, F + 0.008), 'ab_rug', tile=3.3, skip='z', faces={'Z': dict(fit=True)})
box((west_x(-17.7) + 0.08, -18.2, F), (west_x(-17.7) + 0.9, -17.25, F + 0.012), 'ab_rug', (140, 120, 96), 1.0, skip='z')
# Framed pictures that nobody redeemed, high up.
for x, z, width, height, picture in ((-6.3, 2.75, 0.9, 0.62, 'cj_painting1'), (-5.2, 2.9, 0.55, 0.7, 'cj_painting18'), (-10.2, 3.05, 0.6, 0.45, 'cj_painting18')):
    box((x - width / 2 - 0.035, NORTH - 0.025, F + z - height / 2 - 0.035), (x + width / 2 + 0.035, NORTH, F + z + height / 2 + 0.035), colour=(170, 132, 70), skip='Y')
    m.face([(x - width / 2, NORTH - 0.028, F + z - height / 2), (x + width / 2, NORTH - 0.028, F + z - height / 2),
            (x + width / 2, NORTH - 0.028, F + z + height / 2), (x - width / 2, NORTH - 0.028, F + z + height / 2)], (0, -1, 0), picture, fit=True)
# Hanging lamps with enamel shades.
for x, y in LAMPS:
    m.rod((x, y, LAMP_Z + 0.16), (x, y, C), 0.008, colour=(30, 28, 26), sides=4, caps=False)
    m.rod((x, y, LAMP_Z + 0.18), (x, y, LAMP_Z - 0.02), 0.05, W, (52, 90, 70), sides=12, end_radius=0.22, caps=False)
    ring = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)]
    for (c0, s0), (c1, s1) in zip(ring, ring[1:]):  # the bright inner side of the shade
        q = [(x + 0.215 * c0, y + 0.215 * s0, LAMP_Z - 0.022), (x + 0.045 * c0, y + 0.045 * s0, LAMP_Z + 0.17),
             (x + 0.045 * c1, y + 0.045 * s1, LAMP_Z + 0.17), (x + 0.215 * c1, y + 0.215 * s1, LAMP_Z - 0.022)]
        m.face(q, (-c0 - c1, -s0 - s1, -1), W, (255, 224, 160), light=1.35)
    m.rod((x, y, LAMP_Z + 0.0), (x, y, LAMP_Z + 0.09), 0.045, W, (255, 242, 205), sides=8)

m.make()
g.make(glass=True)
for thing, faces in ((p.set_models[False][0], FACES),):
    points = np.vstack(faces)
    starts = np.cumsum([0] + [len(f) for f in faces])
    thing.collision.add_faces(points, np.array([(a, a + i, a + i + 1) for a, f in zip(starts, faces) for i in range(1, len(f) - 1)]), 0)

# ---------------------------------------------------------------------------------------------------------------- the building
# The painted windows and the collision behind them, where the glass and the door are now.
HOLES = [(WEST, 0.37, 2.76, SILL, HEAD), (WEST, *DOOR_U, F, SILL)] + [(f, u0, u1, SILL, HEAD) for f, u0, u1, _ in WINDOWS]
parts = []
for q in building.parts:
    for f, u0, u1, z0, z1 in HOLES:
        q = cut.part(q, (u0, -0.2, z0), (u1, 0.2, z1), rows=f.rows, origin=f.origin, only=lambda i, q=q: q.texture(i) == FRONT_TEXTURE)
    parts.append(q)
solid = building.collision
for f, u0, u1, z0, z1 in HOLES + [(WEST, DOOR_U[0] - 0.06, DOOR_U[1] + 0.06, F, DOOR_TOP + 0.08)]:
    solid = cut.collision(solid, (u0, -0.2, z0), (u1, 0.3, z1), rows=f.rows, origin=f.origin)
p.change_building(parts, solid)

# ---------------------------------------------------------------------------------------------------------------- the zone and the people
ANGLE = math.degrees(math.atan2(building.rows[0, 1], building.rows[0, 0]))


def at(x, y, z):
    return '%.2f,%.2f,%.2f' % tuple(p.world((x, y, z))[0])


def heading(dx, dy):
    x, y = (p.world((dx, dy, 0))[0] - p.world((0, 0, 0))[0])[:2]
    return round(math.degrees(math.atan2(-x, y))) % 360


middle = p.world(((SW[0] + EAST) / 2, (SW[1] + NORTH) / 2, 0))[0]
half = np.array(((EAST - SW[0]) / 2, (NORTH - SW[1]) / 2))
zone = '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (*(middle[:2] - half), building.position[2] + F - 0.3, *(middle[:2] + half), building.position[2] + C + 0.2)
# (model, x, y, the direction they look, animation, what they do)
CROWD = [(94, -3.05, -17.65, (-1, 0), 'BAR, BARman_idle', 'Hal, behind the wire screen'),
         (159, -5.0, -17.7, (1, 0), 'ped, IDLE_chat', 'tells Hal the story of the thing he brought'),
         (161, -8.4, -14.25, (0, 1), 'COP_AMBIENT, Coplook_think', 'looks at the guitars'),
         (196, -9.55, -20.5, (-1, -1), 'COP_AMBIENT, Coplook_loop', 'looks at the wedding dress')]
p.ini = '''[Indoor.PawnAngelPine]
Box=%s
Rotation=%.3f
Name=CSCHP
Sky=4
Windows=1

[Crowd.PawnAngelPine]
Center=%s
Radius=45
''' % (zone, ANGLE % 360, at(-6.5, -17.6, F + 1.0)) + ''.join(
    'Ped%d=%d, %s, %d\nPed%dAnim=%s\n' % (i + 1, model, at(x, y, F + 1.0), heading(*look), i + 1, anim)
    for i, (model, x, y, look, anim, _) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------------------- the checks
world = lambda x, y, z: p.world((x, y, z))[0]
p.street = p.world(WEST.at(0.8, -1.8, F + 0.5))[0]
p.goals = {name: world(x, y, F + 0.5) for name, (x, y) in {
    'inside the door': (-9.9, -17.7), 'at the wire screen': (-4.9, -17.7), 'at the glass case': (-4.9, -15.6), 'guitars': (-9.0, -14.2),
    'televisions': (-9.6, -15.0), 'the dress': (-9.4, -20.6), 'the table': (-7.1, -19.6), 'behind the counter': (-3.1, -18.0),
    'the safe': (-3.2, -13.9), 'the speakers': (-6.2, -14.2)}.items()}
for f, u0, u1, z0, z1, depth in [(WEST, *DOOR_U, F, DOOR_TOP, DEPTH_W), (WEST, 1.40, 2.76, SILL, DOOR_TOP, DEPTH_W),
                                 (WEST, 0.37, 2.76, DOOR_TOP + 0.07, HEAD, DEPTH_W)] + [(f, a, b, SILL, HEAD, d_) for f, a, b, d_ in WINDOWS]:
    p.openings.append({'low': (u0, 0.0, z0), 'high': (u1, depth, z1), 'axis': 1, 'rows': f.rows @ building.rows, 'origin': world(*f.origin)})
EYES = [world(x, y, F + 1.65) for x, y in ((-9.9, -17.7), (-8.0, -20.8), (-5.0, -20.8), (-9.4, -20.3), (-9.3, -14.3), (-6.0, -14.2),
                                            (-5.0, -17.7), (-7.0, -17.0), (-3.1, -17.0), (-3.1, -14.0), (-9.9, -18.8), (-5.2, -15.4))]


p.explain('the front of cj_till', 'it stands on the counter behind the wire screen: its keys are towards Hal and customers see its back')


def own_checks():
    return ['ped %d stands in %s' % (model, what) for model, x, y, *_ in CROWD for what, lo, hi in SOLIDS
            if lo[2] < F + 1.7 and hi[2] > F + 0.1 and lo[0] - 0.22 < x < hi[0] + 0.22 and lo[1] - 0.22 < y < hi[1] + 0.22]


def views():
    """out/PawnAngelPine: progress.png and sheets of views."""
    folder = p.save()
    things = p.things()
    z = F + 1.65

    def eye(e, t, size=(800, 500), fov=80, **kw):
        return scene.picture(kw.pop('things', things), world(*e), world(*t), size, fov, **kw)

    def sheet(name, shots):
        im = Image.new('RGB', (1600, 500 * ((len(shots) + 1) // 2)))
        for i, v in enumerate(shots):
            im.paste(v, (800 * (i % 2), 500 * (i // 2)))
        im.save(os.path.join(folder, name))

    eye((-10.6, -17.4, F + 2.1), (-3.5, -18.0, F + 1.0), (1600, 900), 92).save(os.path.join(folder, 'progress.png'))
    sheet('views.png', [eye((-10.4, -17.7, z), (-4.0, -17.7, F + 1.1)), eye((-6.3, -17.6, z), (-3.0, -17.5, F + 1.2)),
                        eye((-7.0, -18.6, z), (-9.0, -13.0, F + 1.2)), eye((-5.2, -14.0, z), (-10.8, -15.5, F + 1.0)),
                        eye((-7.0, -16.8, z), (-10.6, -21.6, F + 1.0)), eye((-10.0, -16.0, z), (-4.0, -21.8, F + 0.9)),
                        eye((-10.2, -20.6, z), (-4.0, -13.5, F + 1.0)), eye((-3.0, -15.0, z), (-3.2, -20.0, F + 0.8)),
                        eye((-4.9, -19.3, z), (-3.2, -13.0, F + 1.3)), eye((-4.6, -15.4, F + 1.7), (-4.0, -15.55, F + 0.8), fov=65)])
    sheet('views_outside.png', [eye((-19, -19.5, -2.6), (-11.0, -19.5, -2.8), fov=65), eye((-6.5, -31, -2.6), (-6.5, -22, -2.8), fov=65),
                                eye((-17.0, -27.5, -2.4), (-9.0, -20.5, -2.9), fov=65), eye((-13.2, -18.6, -2.8), (-10.5, -18.4, -3.1), fov=75),
                                eye((-14.0, -21.8, -2.8), (-9.0, -19.0, -3.2), fov=65), eye((-8.6, -25.0, -2.7), (-7.6, -18.0, -3.3), fov=65)])
    mid = building.position[2]
    sheet('views_above.png', [eye((-6.5, -17.5, 14), (-6.5, -17.45, F), fov=45, cut=mid + F + 2.6),
                              eye((-6.5, -17.5, 14), (-6.5, -17.45, F), fov=45, cut=mid + F + 1.2, collision=True)])


if __name__ == '__main__':
    for t in p.things():
        for part in t.parts:
            for mat in part.materials:
                if mat['texture']:
                    txd.image(t.archive, mat['texture'])
    problems = p.check(EYES) + own_checks() + sets.clashes(p)
    print('\n'.join(problems) or 'every check passed')
    for model, x, y, look, anim, what in CROWD:
        print('ped %d %s at %s heading %d: %s' % (model, what, at(x, y, F + 1.0), heading(*look), anim))
    print('radio behind the counter at', at(*RADIO))
    views()
    print(p.save())
