"""The shack on the beach of Fisher's Lagoon, as the home of a retired man of Ocean Docks who builds ships in bottles.

He worked 31 years at the docks. Now his workbench stands under the long window, where he sees the water. One room: the bench,
his berth, a small cooker and sink, a table for meals, the finished ships on the high wall, and what he kept from the docks.
Outside, under the window, is the seat where he looks at the lagoon."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import dff
import life
import music
import pictures
import scene
import sets
import txd
from place import Place

p = Place('BottledShips', 'sw_shack02', (2161.6, -102.5), 19420)
building = p.building
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'BottledShips')

# All positions are in the frame of the building. The door is at +y, the long window at -x, towards the lagoon.
WEST, EAST, SOUTH, NORTH = -2.29, 2.30, -2.80, 2.80  # the inner faces of the walls
OUTER_WEST, OUTER_NORTH = -2.49, 3.01
DOORWAY = (0.71, 1.91)  # the open doorway of the building, 1.2 m wide
DOOR = (0.98, 1.87)  # ours, for a door of 0.95 m
DOOR_TOP = 2.07
WINDOW = (-1.66, 1.84)  # along y
SILL = 0.80
GLASS_X = -2.40


def window_top(y):
    return 1.56 + (y - WINDOW[0]) / (WINDOW[1] - WINDOW[0]) * 0.14


def ceiling(x, y):
    """The height of the roof boards of the building above a point of the room."""
    u, v = (x - WEST) / (EAST - WEST), (y - SOUTH) / (NORTH - SOUTH)
    return (1 - u) * ((1 - v) * 1.56 + v * 1.87) + u * ((1 - v) * 2.55 + v * 2.79)


# ---------------------------------------------------------------------------------------------------------------- textures
def font(size, name='segoepr'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def grain(image, seed=1, amount=5):
    noise = np.random.default_rng(seed).normal(0, amount, (image.size[1], image.size[0], 1))
    return Image.fromarray(np.clip(np.asarray(image.convert('RGB'), float) + noise, 0, 255).astype(np.uint8))


def boards(colour, seed, chips=0):
    """Upright boards, four on a metre, from the floor boards of the game."""
    wood = np.asarray(txd.image(building.archive, 'sw_woodflloor', 256))[..., :3].astype(float).mean(2)
    value = (wood - wood.mean()) * 0.8
    out = np.clip(np.array(colour, float) + value[..., None], 0, 255)
    rng = np.random.default_rng(seed)
    for x in range(0, 256, 64):
        out[:, x:x + 3] *= 0.55
        out[:, x + 3:x + 64] += rng.normal(0, 7)
    image = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(image)
    r = random.Random(seed)
    for _ in range(chips):
        x, y = r.randrange(256), r.randrange(256) if r.random() < 0.4 else r.randrange(190, 256)
        d.ellipse((x, y, x + r.randrange(2, 7), y + r.randrange(2, 12)), fill=(128, 106, 82))
    return grain(image, seed, 5)


def ticking():
    """The striped cover of a sailor's mattress."""
    image = Image.new('RGB', (128, 128), (205, 196, 170))
    d = ImageDraw.Draw(image)
    for x in range(0, 128, 16):
        d.rectangle((x, 0, x + 4, 127), fill=(62, 76, 108))
        d.line((x + 8, 0, x + 8, 127), fill=(120, 130, 150))
    return grain(image, 3, 6)


def blanket():
    image = Image.new('RGB', (128, 128), (128, 46, 38))
    d = ImageDraw.Draw(image)
    for y in (18, 30, 98, 110):
        d.rectangle((0, y, 127, y + 5), fill=(36, 34, 42))
    return grain(image, 4, 9)


p.texture('ar_lower', boards((78, 112, 110), 5, 90), plain=True)
p.texture('ar_upper', boards((176, 148, 108), 6), plain=True)
p.texture('ar_floor', boards((112, 82, 58), 7), plain=True)
p.texture('ar_ticking', ticking(), plain=True)
p.texture('ar_blanket', blanket(), plain=True)
p.texture('ar_bottle', Image.new('RGBA', (16, 16), (170, 214, 190, 62)), plain=True)


def signs():
    """One sheet with everything that has writing on it."""
    image = Image.new('RGB', (512, 512), (228, 218, 192))
    d = ImageDraw.Draw(image)

    def centred(text, box, size, colour, name='segoepr'):
        x0, y0, x1, y1 = box
        while d.textlength(text, font=font(size, name)) > (x1 - x0) * 0.88:
            size -= 2
        d.text(((x0 + x1 - d.textlength(text, font=font(size, name))) / 2, y0), text, font=font(size, name), fill=colour)
    # the name board outside, (0, 0, 512, 160)
    d.rectangle((0, 0, 511, 159), fill=(36, 62, 76))
    d.rectangle((7, 7, 504, 152), outline=(214, 190, 120), width=4)
    centred('SHIPS IN BOTTLES', (0, 18, 512, 90), 52, (236, 222, 176), 'georgiab')
    centred('A. PELL  \u00b7  ring the bell', (0, 92, 512, 150), 36, (236, 222, 176), 'georgia')
    # the orders, written by hand, (0, 160, 256, 400)
    d.rectangle((0, 160, 255, 399), fill=(232, 228, 204))
    centred('ORDERS', (0, 164, 256, 204), 28, (40, 40, 90), 'segoeprb')
    for i, line in enumerate(('Mrs. Ruiz: schooner', 'Tavern: a tug, $35', 'Barber: any ship', 'Church raffle: 2', 'Danny. CHRISTMAS')):
        d.text((14, 212 + 34 * i), line, font=font(21), fill=(30, 34, 80))
    d.line((14, 259, 214, 257), fill=(30, 34, 80), width=2)
    # the label of the first ship, (256, 160, 512, 224)
    d.rectangle((256, 160, 511, 223), fill=(214, 196, 150))
    centred('No. 1  (sank)', (256, 162, 512, 222), 34, (40, 30, 30))
    # the tide table, (256, 224, 512, 440)
    d.rectangle((256, 224, 511, 439), fill=(236, 232, 218))
    d.rectangle((256, 224, 511, 272), fill=(36, 62, 76))
    centred('TIDES \u00b7 NOVEMBER 1992', (256, 232, 512, 268), 20, (236, 222, 176), 'arialbd')
    centred('day      high      low', (256, 276, 512, 298), 18, (30, 30, 30), 'arialbd')
    for i in range(6):
        d.text((278, 304 + 21 * i), '%2d      %d:%02d     %d:%02d' % (16 + i, 4 + i, (13 + 47 * i) % 60, 10 + i % 3, (31 + 41 * i) % 60),
               font=font(17, 'cour'), fill=(30, 30, 30))
    # the plaque of his retirement, (0, 400, 256, 512)
    d.rectangle((0, 400, 255, 511), fill=(178, 142, 70))
    d.rectangle((5, 405, 250, 506), outline=(92, 70, 30), width=3)
    centred('OCEAN DOCKS', (0, 410, 256, 440), 24, (52, 36, 12), 'georgiab')
    centred('A. PELL  \u00b7  CRANE 4', (0, 444, 256, 470), 18, (52, 36, 12), 'georgia')
    centred('1958 - 1989', (0, 474, 256, 500), 20, (52, 36, 12), 'georgia')
    return grain(image, 9, 3)


p.texture('ar_signs', signs())
BOARD, ORDERS, FIRSTSHIP = (0, 0, 512, 160), (0, 160, 256, 400), (256, 160, 512, 224)
TIDES, PLAQUE = (256, 224, 512, 440), (0, 400, 256, 512)


def photo(name, eye, target, size=(384, 256), **options):
    saved = os.path.join(OUT, 'photo_%s.png' % name)
    if not os.path.exists(saved):
        os.makedirs(OUT, exist_ok=True)
        pictures.photo(eye, target, size, **options).save(saved)
    return Image.open(saved).convert('RGB')


def photos():
    """Two old photos of the docks on one texture."""
    sheet = Image.new('RGB', (512, 512), (230, 222, 200))
    sheet.paste(photo('cranes', (2850, -2300, 45), (2740, -2450, 22), old=True, radius=300, fov=65), (0, 0))
    sheet.paste(photo('ship', (2900, -2330, 16), (2830, -2440, 10), old=True, radius=300, fov=65), (0, 256))
    return sheet


def plan_drawing():
    """His drawing of the next ship: the hull from the side, three masts and their sails, in ink."""
    image = Image.new('RGB', (256, 256), (232, 228, 208))
    d = ImageDraw.Draw(image)
    ink = (40, 56, 120)
    d.line((30, 108, 226, 108, 204, 130, 56, 130, 30, 108), fill=ink, width=2)
    d.line((226, 108, 248, 96), fill=ink, width=2)
    for x, top in ((72, 36), (128, 18), (182, 34)):
        d.line((x, 108, x, top), fill=ink, width=2)
        for y0, y1, w in ((top + 8, top + 34, 18), (top + 40, 100, 24)):
            d.polygon((x - w + 5, y0, x + w - 5, y0, x + w, y1, x - w, y1), outline=ink)
    d.line((30, 144, 226, 144), fill=ink)
    d.line((30, 139, 30, 149), fill=ink)
    d.line((226, 139, 226, 149), fill=ink)
    d.text((100, 142), '7 inches', font=font(12, 'arial'), fill=ink)
    return grain(image.crop((0, 0, 256, 160)).resize((256, 256)), 14, 3)


p.texture('ar_photos', photos(), plain=True)
p.texture('ar_chart', Image.blend(pictures.state_map((1500, -1100), (3000, 400), (256, 256)).convert('RGB'),
                                  Image.new('RGB', (256, 256), (214, 198, 160)), 0.45), plain=True)
p.texture('ar_plan', plan_drawing(), plain=True)
p.texture('ar_outer', like=(building.archive, 'sw_woodflloor'))
CRANES, SHIP, CHART = (0, 0, 384, 256), (0, 256, 384, 512), (0, 0, 512, 512)


# ---------------------------------------------------------------------------------------------------------------- the room
things = sets.Set(p, 'room', (0, 0, 0), -90, 7)
m = things.mesh
panes = sets.Set(p, 'glass', (0, 0, 0), -90, 8)
g = panes.mesh
WOOD = sets.WOOD
DARK = (112, 84, 62)
PALE = (205, 170, 125)
BRASS = (214, 172, 90)
IRON = (62, 62, 68)


def wall(axis, at, facing, start, end, under_roof, holes=()):
    """A wall face of boards, painted up to the height of the sill. top(s): the height under the roof along the wall.
    holes: (from, to, low, high of s)."""
    def top(s):
        return under_roof(s) + 0.12  # the roof boards of the building are a little bent, and hide what is above them

    def point(s, z):
        return (at, s, z) if axis == 0 else (s, at, z)
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    stops = sorted({start, end} | {x for h in holes for x in h[:2] if start < x < end})
    for s, e in zip(stops, stops[1:]):
        hole = next((h for h in holes if h[0] < (s + e) / 2 < h[1]), None)
        spans = [(lambda q: 0.0, lambda q: SILL, 'ar_lower'), (lambda q: SILL, top, 'ar_upper')]
        if hole:
            spans = ([(lambda q: 0.0, lambda q, h=hole: h[2], 'ar_lower')] if hole[2] > 0 else []) + [(hole[3], top, 'ar_upper')]
        for low, high, texture in spans:
            corners = [(s, low(s)), (e, low(e)), (e, high(e)), (s, high(s))]
            m.face([point(*c) for c in corners], normal, texture, uv=[(c[0], -c[1]) for c in corners])
        if not hole:  # the rail on the edge of the paint
            low_, high_ = np.array(point(s, SILL - 0.025), float), np.array(point(e, SILL + 0.01), float)
            high_[axis] += facing * 0.018
            m.box(np.minimum(low_, high_), np.maximum(low_, high_), WOOD, PALE, skip='xy'[axis] if facing > 0 else 'XY'[axis])


wall(0, WEST, 1, SOUTH, NORTH, lambda y: ceiling(WEST, y), [(*WINDOW, SILL, window_top)])
wall(0, EAST, -1, SOUTH, NORTH, lambda y: ceiling(EAST, y))
wall(1, SOUTH, 1, WEST, EAST, lambda x: ceiling(x, SOUTH))
wall(1, NORTH, -1, WEST, EAST, lambda x: ceiling(x, NORTH), [(*DOOR, 0, lambda x: DOOR_TOP)])
def under_roof(part, i):
    """A face of the boards under the roof, as seen from the room."""
    v = part.v[part.t[i]]
    normal = np.cross(v[1] - v[0], v[2] - v[0])
    inside = (v[:, 0] > WEST - 0.02).all() and (v[:, 0] < EAST + 0.02).all() and (np.abs(v[:, 1]) < NORTH + 0.02).all()
    return bool(inside and (v[:, 2] > 1.5).all() and normal[2] < -0.8 * np.linalg.norm(normal))


for part in building.parts:
    for i in range(len(part.t)):
        if under_roof(part, i):
            corners = part.v[part.t[i]]
            m.face(corners, (0, 0, -1), 'ar_upper', (150, 130, 112), uv=[(q[1], q[0]) for q in corners], light=1.0)
m.face([(WEST, SOUTH, 0.004), (EAST, SOUTH, 0.004), (EAST, NORTH, 0.004), (WEST, NORTH, 0.004)], (0, 0, 1), 'ar_floor', tile=1.0)
m.face([(DOOR[0], NORTH, 0.004), (DOOR[1], NORTH, 0.004), (DOOR[1], OUTER_NORTH, 0.004), (DOOR[0], OUTER_NORTH, 0.004)], (0, 0, 1),
       WOOD, DARK)
# rafters under the roof boards
for y in (-2.0, -0.7, 0.6, 1.9):
    m.rod((WEST, y, ceiling(WEST, y) - 0.035), (EAST, y, ceiling(EAST, y) - 0.035), 0.045, WOOD, DARK, sides=4)


def outer_boards():
    """The boards of the outer wall of the building beside the doorway: how its texture lies there, and how bright they are."""
    for part in building.parts:
        for i in range(len(part.t)):
            t = part.t[i]
            v = part.v[t]
            if np.all(np.abs(v[:, 1] - OUTER_NORTH) < 0.02) and v[:, 0].min() < 0 and np.ptp(v[:, 0]) > 1 and np.ptp(v[:, 2]) > 1:
                mapping = np.linalg.lstsq(np.c_[v[:, 0], v[:, 2], np.ones(3)], part.uv[t], rcond=None)[0]
                return mapping, part.day[t][:, :3].mean() / 185


MAPPING, BRIGHT = outer_boards()
# our doorway is narrower: boards of the building fill the rest, and the doorway has its own sides
def doorway_top(x):
    """The upper edge of the doorway of the building, which is a little crooked."""
    return 2.16 + (x - DOORWAY[0]) / (DOORWAY[1] - DOORWAY[0]) * 0.09


for x0, x1, z0, z1 in ((DOORWAY[0] - 0.005, DOOR[0], 0, 2.3), (DOOR[1], DOORWAY[1] + 0.005, 0, 2.3), (DOOR[0], DOOR[1], DOOR_TOP, 2.3)):
    corners = [(x0, OUTER_NORTH, z0), (x1, OUTER_NORTH, z0), (x1, OUTER_NORTH, doorway_top(x1) + 0.006),
               (x0, OUTER_NORTH, doorway_top(x0) + 0.006)]
    m.face(corners, (0, 1, 0), 'ar_outer', uv=[tuple(np.array((q[0], q[2], 1.0)) @ MAPPING) for q in corners], light=BRIGHT)
    m.solid((x0, NORTH, z0), (x1, OUTER_NORTH, z1))
for x, facing in ((DOOR[0], 1), (DOOR[1], -1)):
    m.face([(x, NORTH, 0), (x, OUTER_NORTH, 0), (x, OUTER_NORTH, DOOR_TOP), (x, NORTH, DOOR_TOP)], (facing, 0, 0), WOOD, DARK)
m.face([(DOOR[0], NORTH, DOOR_TOP), (DOOR[1], NORTH, DOOR_TOP), (DOOR[1], OUTER_NORTH, DOOR_TOP), (DOOR[0], OUTER_NORTH, DOOR_TOP)],
       (0, 0, -1), WOOD, DARK)
def door_trim(y0, y1, colour):
    for x0, x1, z0, z1 in ((DOOR[0] - 0.08, DOOR[0], 0, DOOR_TOP + 0.08), (DOOR[1], DOOR[1] + 0.08, 0, DOOR_TOP + 0.08),
                           (DOOR[0], DOOR[1], DOOR_TOP, DOOR_TOP + 0.08)):
        m.box((x0, y0, z0), (x1, y1, z1), WOOD, colour)


door_trim(NORTH - 0.02, NORTH, PALE)

# the sides of the window opening, through the wall
for y, facing in ((WINDOW[0], 1), (WINDOW[1], -1)):
    m.face([(OUTER_WEST, y, SILL), (WEST, y, SILL), (WEST, y, window_top(y)), (OUTER_WEST, y, window_top(y))], (0, facing, 0), WOOD, DARK)
m.face([(OUTER_WEST, WINDOW[0], SILL), (OUTER_WEST, WINDOW[1], SILL), (WEST, WINDOW[1], SILL), (WEST, WINDOW[0], SILL)], (0, 0, 1), WOOD, PALE)
m.face([(OUTER_WEST, WINDOW[0], window_top(WINDOW[0])), (OUTER_WEST, WINDOW[1], window_top(WINDOW[1])),
        (WEST, WINDOW[1], window_top(WINDOW[1])), (WEST, WINDOW[0], window_top(WINDOW[0]))], (0, 0, -1), WOOD, DARK)

# the long window: a frame with four lights, the glass of the game made clear, and a sill
for y in (WINDOW[0] + 0.025, -0.79, 0.09, 0.965, WINDOW[1] - 0.025):
    m.box((GLASS_X - 0.025, y - 0.025, SILL), (GLASS_X + 0.025, y + 0.025, window_top(y)), WOOD, (190, 190, 186))
for z0, z1 in ((SILL, SILL), (1.22, 1.22), (None, None)):
    if z0 is None:
        m.rod((GLASS_X, WINDOW[0], window_top(WINDOW[0]) - 0.025), (GLASS_X, WINDOW[1], window_top(WINDOW[1]) - 0.025), 0.03, WOOD,
              (190, 190, 186), sides=4)
    else:
        m.box((GLASS_X - 0.02, WINDOW[0], z0), (GLASS_X + 0.02, WINDOW[1], z0 + 0.045), WOOD, (190, 190, 186))
g.face([(GLASS_X, WINDOW[0], SILL), (GLASS_X, WINDOW[1], SILL), (GLASS_X, WINDOW[1], window_top(WINDOW[1])),
        (GLASS_X, WINDOW[0], window_top(WINDOW[0]))], (1, 0, 0), sets.CLEAR_GLASS, fit=True)
g.solid((GLASS_X - 0.03, WINDOW[0], SILL), (GLASS_X + 0.03, WINDOW[1], 1.75))
m.box((WEST - 0.02, WINDOW[0] - 0.04, SILL - 0.035), (WEST + 0.06, WINDOW[1] + 0.04, SILL), WOOD, PALE)


# ---------------------------------------------------------------------------------------------------------------- tools
def box(low, high, colour=DARK, texture=WOOD, solid=False, tile=1.0):
    m.box(low, high, texture, colour, tile, solid=solid)


def rod(a, b, radius, colour=DARK, texture=WOOD, sides=6, **options):
    m.rod(a, b, radius, texture, colour, sides, **options)


def steel(a, b, radius, colour=(200, 200, 205), sides=6, **options):
    m.rod(a, b, radius, sets.STEEL, colour, sides, **options)


def white(low, high, colour):
    m.box(low, high, sets.WHITE, colour)


def paper(centre, normal, width, box_, texture='ar_signs'):
    """A part of a sheet on an upright rectangle."""
    n = np.asarray(normal, float)
    across = np.cross((0, 0, 1), n)
    x0, y0, x1, y1 = box_
    height = width * (y1 - y0) / (x1 - x0)
    c = [np.asarray(centre, float) + across * width / 2 * i + np.array((0, 0, height / 2 * j)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.face(c, n, texture, uv=[(x0 / 512, y1 / 512), (x1 / 512, y1 / 512), (x1 / 512, y0 / 512), (x0 / 512, y0 / 512)], light=1.1)
    return width, height


def framed(centre, normal, width, box_, texture='ar_photos', colour=DARK):
    n = np.asarray(normal, float)
    across = np.cross((0, 0, 1), n)
    w, h = paper(np.asarray(centre, float) + n * 0.022, n, width, box_, texture)
    for du, dv, su, sv in ((0, h / 2 + 0.015, w / 2 + 0.03, 0.015), (0, -h / 2 - 0.015, w / 2 + 0.03, 0.015),
                           (-w / 2 - 0.015, 0, 0.015, h / 2), (w / 2 + 0.015, 0, 0.015, h / 2)):
        c = np.asarray(centre, float) + across * du + np.array((0, 0, dv))
        half = np.abs(across) * su + np.array((0, 0, sv)) + np.abs(n) * 0.014
        m.box(c - half + n * 0.014, c + half + n * 0.014, WOOD, colour)


# ---------------------------------------------------------------------------------------------------------------- ships
SAILS, SEA = (238, 232, 214), (46, 92, 104)
HULLS = ((128, 44, 36), (36, 56, 78), (52, 74, 50), (34, 30, 30), (150, 110, 60))


def ship(c, along, hull, masts, high=0.085, folded=False):
    """A model ship of about 17 cm on the sea of putty. c: the middle of its sea. folded: without the sea, with the masts laid
    back on the deck, as it goes into the bottle."""
    c, a = np.asarray(c, float), np.asarray(along, float)
    s = np.cross((0, 0, 1), a)
    at = lambda u, v, z: c + a * u + s * v + np.array((0, 0, z))
    if not folded:
        m.face([at(-0.12, -0.028, 0), at(0.12, -0.028, 0), at(0.12, 0.028, 0), at(-0.12, 0.028, 0)], (0, 0, 1), sets.WHITE, SEA)
    deck = [at(-0.075, -0.021, 0.026), at(0.05, -0.021, 0.026), at(0.092, 0, 0.03), at(0.05, 0.021, 0.026), at(-0.075, 0.021, 0.026)]
    keel = [at(-0.062, -0.008, 0.002), at(0.045, -0.008, 0.002), at(0.066, 0, 0.002), at(0.045, 0.008, 0.002), at(-0.062, 0.008, 0.002)]
    for i in range(5):
        j = (i + 1) % 5
        out = (deck[i] + deck[j]) / 2 - at(0, 0, 0.02)
        m.face([keel[i], keel[j], deck[j], deck[i]], out, sets.WHITE, hull)
    m.face(deck, (0, 0, 1), sets.WHITE, (222, 200, 152))
    for i in range(masts):
        u = -0.048 + i * 0.098 / max(masts - 1, 1)
        h = high * (1.0 if i == masts // 2 else 0.82)
        if folded:
            v = (i - 1) * 0.012
            steel(at(u, v, 0.032), at(u - h, v, 0.046), 0.0025, (150, 105, 65), 4)
            m.face([at(u - h * 0.8, v - 0.011, 0.047), at(u - h * 0.3, v - 0.011, 0.042), at(u - h * 0.3, v + 0.011, 0.042),
                    at(u - h * 0.8, v + 0.011, 0.047)], (0, 0, 1), sets.WHITE, SAILS)
            continue
        steel(at(u, 0, 0.026), at(u, 0, 0.026 + h), 0.0022, (120, 90, 60), 3, caps=False)
        for z, w in ((0.04, 0.03), (0.04 + h * 0.44, 0.022)):
            sail = [at(u + 0.006, -w, z), at(u + 0.006, w, z), at(u + 0.012, w * 0.8, z + h * 0.34), at(u + 0.012, -w * 0.8, z + h * 0.34)]
            for side in (1, -1):
                m.face(sail, a * side, sets.WHITE, SAILS)


def bottle(c, along, hull=0, masts=2, empty=False):
    """A bottle that lies on a cradle of two blocks, with a ship in it. c: the point on the shelf under its middle."""
    c, a = np.asarray(c, float), np.asarray(along, float)
    s = np.cross((0, 0, 1), a)
    r = 0.066
    mid = c + (0, 0, 0.02 + r)
    at = lambda u: mid + a * u
    g.rod(at(-0.15), at(0.11), r, 'ar_bottle', sides=8, caps=False)
    g.rod(at(0.11), at(0.155), r, 'ar_bottle', sides=8, caps=False, end_radius=0.022)
    g.rod(at(0.155), at(0.215), 0.022, 'ar_bottle', sides=8, caps=False)
    g.face([at(-0.15) + s * r * math.cos(k) + np.array((0, 0, r * math.sin(k))) for k in np.arange(8) * math.pi / 4], -a, 'ar_bottle')
    steel(at(0.21), at(0.24), 0.023, (176, 134, 88), 6)  # the cork
    for u in (-0.09, 0.06):
        low, high = c + a * (u - 0.015) - s * 0.045, c + a * (u + 0.015) + s * 0.045
        box(np.minimum(low, high), np.maximum(low, high) + (0, 0, 0.032), DARK)
    if not empty:
        ship(mid - (0, 0, 0.05), a, HULLS[hull % len(HULLS)], masts)


# ---------------------------------------------------------------------------------------------------------------- the workbench
BENCH = (WEST + 0.07, -1.55, WEST + 0.72, 1.75)  # x0, y0, x1, y1
TOP = 0.765
x0, y0, x1, y1 = BENCH
box((x0, y0, TOP - 0.05), (x1, y1, TOP), PALE)
for y in (y0 + 0.05, y0 + 1.05, y1 - 0.55, y1 - 0.11):
    for x in (x0 + 0.02, x1 - 0.08):
        box((x, y, 0), (x + 0.06, y + 0.06, TOP - 0.05))
box((x0 + 0.03, y0 + 0.08, 0.22), (x0 + 0.33, y1 - 0.08, 0.25))
m.solid((x0, y0, 0), (x1 - 0.15, y1, TOP))  # open under its front edge, for his knees
# drawers at the north end
box((x0 + 0.04, y1 - 0.52, 0.3), (x1 - 0.03, y1 - 0.12, TOP - 0.05), (150, 116, 84))
for z in (0.42, 0.6):
    steel((x1 - 0.022, y1 - 0.38, z), (x1 - 0.022, y1 - 0.26, z), 0.009, BRASS)
# timber under it, and a crate of empty bottles
rng = random.Random(31)
for i in range(7):
    rod((x0 + 0.08 + 0.035 * (i % 3), -1.3 + rng.uniform(-0.1, 0.1), 0.265 + 0.028 * (i // 3)),
        (x0 + 0.1 + 0.035 * (i % 3), -0.2 + rng.uniform(-0.1, 0.1), 0.265 + 0.028 * (i // 3)), 0.015, PALE, sides=4)
box((x0 + 0.1, 0.35, 0.25), (x0 + 0.5, 0.95, 0.29), DARK)
for y0_, y1_ in ((0.35, 0.37), (0.93, 0.95)):
    box((x0 + 0.1, y0_, 0.29), (x0 + 0.5, y1_, 0.42), DARK)
for i, y in enumerate((0.45, 0.58, 0.71, 0.84)):
    g.rod((x0 + 0.2 + 0.05 * (i % 2), y, 0.29), (x0 + 0.2 + 0.05 * (i % 2), y, 0.49), 0.043, 'ar_bottle', sides=8)
    g.rod((x0 + 0.2 + 0.05 * (i % 2), y, 0.49), (x0 + 0.2 + 0.05 * (i % 2), y, 0.57), 0.017, 'ar_bottle', sides=6)

SEAT = (-1.0, 0.05)
# the ship that he is building: the bottle on its cradle before him, the hull outside it with the masts laid flat
bottle((-1.93, 0.22, TOP), (0, -1, 0), empty=True)
m.face([(-1.955, 0.1, TOP + 0.04), (-1.905, 0.1, TOP + 0.04), (-1.905, 0.34, TOP + 0.04), (-1.955, 0.34, TOP + 0.04)], (0, 0, 1),
       sets.WHITE, SEA)
ship((-1.74, -0.04, TOP + 0.002), (0, 1, 0), HULLS[1], 3, folded=True)
for i, dy in enumerate((-0.04, 0.0, 0.04)):  # the threads that will raise the masts
    steel((-1.74, 0.0 + dy, TOP + 0.042), (-1.66 + 0.02 * i, 0.19 + dy, TOP + 0.004), 0.0014, (240, 236, 220), 3, caps=False)
# long tweezers, a fine saw, glue, paint and brushes
for dy in (0.0, 0.018):
    steel((-1.7, -0.45 + dy, TOP + 0.006), (-1.73, -0.17, TOP + 0.006), 0.0035, (190, 192, 200), 4)
steel((-1.66, 0.3, TOP + 0.006), (-1.74, 0.55, TOP + 0.006), 0.0025, (170, 170, 176), 4)
white((-1.7, 0.56, TOP), (-1.66, 0.6, TOP + 0.07), (222, 214, 190))  # glue
steel((-1.68, 0.58, TOP + 0.07), (-1.68, 0.58, TOP + 0.1), 0.012, (190, 90, 40))
for i, colour in enumerate(((168, 48, 40), (44, 70, 130), (230, 226, 210), (40, 90, 60))):
    steel((-2.08, 0.5 + 0.07 * i, TOP), (-2.08, 0.5 + 0.07 * i, TOP + 0.05), 0.028, colour, 8)
    steel((-2.08, 0.5 + 0.07 * i, TOP + 0.05), (-2.08, 0.5 + 0.07 * i, TOP + 0.058), 0.029, (190, 190, 195), 8)
steel((-2.1, 0.82, TOP), (-2.1, 0.82, TOP + 0.1), 0.04, (130, 150, 160), 8)  # jar of brushes
for dx, dy in ((0.03, 0.03), (-0.02, 0.05), (0.04, -0.03)):
    rod((-2.1, 0.82, TOP + 0.03), (-2.1 + dx, 0.82 + dy, TOP + 0.2), 0.004, PALE, sides=3)
# the plan of the ship, on paper
m.face([(-1.98, -0.68, TOP + 0.002), (-1.68, -0.68, TOP + 0.002), (-1.68, -0.2, TOP + 0.002), (-1.98, -0.2, TOP + 0.002)], (0, 0, 1),
       'ar_plan', uv=[(0, 0), (0, 1), (1, 1), (1, 0)])
# his mug: 9 cm high
steel((-1.66, 0.82, TOP), (-1.66, 0.82, TOP + 0.09), 0.042, (60, 96, 140), 10)
steel((-1.66, 0.862, TOP + 0.025), (-1.66, 0.892, TOP + 0.05), 0.007, (60, 96, 140), 4)
steel((-1.66, 0.892, TOP + 0.05), (-1.66, 0.862, TOP + 0.072), 0.007, (60, 96, 140), 4)
# a lamp on an arm
steel((-2.1, -0.4, TOP), (-2.1, -0.4, TOP + 0.02), 0.07, IRON, 10)
steel((-2.1, -0.4, TOP), (-2.14, -0.3, TOP + 0.36), 0.01, IRON)
steel((-2.14, -0.3, TOP + 0.36), (-1.97, -0.08, TOP + 0.42), 0.01, IRON)
steel((-1.97, -0.08, TOP + 0.45), (-1.93, -0.03, TOP + 0.36), 0.035, (60, 110, 82), 10, end_radius=0.085, inside=True, caps=False)
m.face([(-1.93 + 0.06 * math.cos(a), -0.03 + 0.06 * math.sin(a), TOP + 0.375) for a in np.arange(8) * math.pi / 4], (0, 0, -1),
       sets.WHITE, (255, 236, 180), light=1.38)
# a vise at the south end, and a finished ship beside it
box((x1 - 0.16, -1.53, TOP), (x1 - 0.02, -1.42, TOP + 0.06), (80, 80, 88), sets.STEEL)
box((x1 - 0.16, -1.39, TOP), (x1 - 0.02, -1.35, TOP + 0.06), (80, 80, 88), sets.STEEL)
steel((x1 - 0.09, -1.42, TOP + 0.03), (x1 - 0.09, -1.3, TOP + 0.03), 0.01)
steel((x1 - 0.13, -1.3, TOP + 0.03), (x1 - 0.05, -1.3, TOP + 0.03), 0.006)
bottle((-2.0, -0.98, TOP), (0, 1, 0), 2, 3)
# the radio at the north end
RADIO = (-1.98, 1.42)
box((RADIO[0] - 0.09, RADIO[1] - 0.18, TOP), (RADIO[0] + 0.09, RADIO[1] + 0.18, TOP + 0.21), (140, 92, 58))
white((RADIO[0] + 0.09, RADIO[1] - 0.15, TOP + 0.04), (RADIO[0] + 0.094, RADIO[1] + 0.02, TOP + 0.17), (196, 176, 132))
for z in (0.065, 0.095, 0.125):
    white((RADIO[0] + 0.094, RADIO[1] - 0.14, TOP + z), (RADIO[0] + 0.096, RADIO[1] + 0.01, TOP + z + 0.008), (92, 72, 52))
white((RADIO[0] + 0.09, RADIO[1] + 0.05, TOP + 0.12), (RADIO[0] + 0.094, RADIO[1] + 0.15, TOP + 0.17), (230, 214, 160))
for y in (0.07, 0.13):
    steel((RADIO[0] + 0.09, RADIO[1] + y, TOP + 0.06), (RADIO[0] + 0.115, RADIO[1] + y, TOP + 0.06), 0.018, BRASS, 8)
steel((RADIO[0] - 0.05, RADIO[1] + 0.14, TOP + 0.21), (RADIO[0] - 0.08, RADIO[1] + 0.3, TOP + 0.52), 0.004)


def chair(x, y, look):
    """A wooden chair with an open back. The sitter looks in the direction `look`, in degrees, and the back is behind them."""
    a = math.radians(look)
    ahead, across = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
    at = lambda f, s, z: np.array((x, y, z)) + ahead * f + across * s
    for s in (-0.18, 0.18):
        rod(at(0.17, s, 0.01), at(0.17, s, 0.43), 0.022, sides=4)
        rod(at(-0.17, s, 0.01), at(-0.215, s, 0.92), 0.024, sides=4)
        rod(at(0.17, s, 0.16), at(-0.175, s, 0.16), 0.012, sides=4)
    for s in (-0.09, 0.0, 0.09):
        rod(at(-0.19, s, 0.45), at(-0.212, s, 0.84), 0.012, (170, 130, 92), sides=4)
    rod(at(-0.212, -0.2, 0.87), at(-0.212, 0.2, 0.87), 0.035, (170, 130, 92), sides=4)
    seat = [at(-0.2, -0.2, 0.455), at(0.2, -0.21, 0.455), at(0.2, 0.21, 0.455), at(-0.2, 0.2, 0.455)]
    under = [q - (0, 0, 0.04) for q in seat]
    m.face(seat, (0, 0, 1), WOOD, (178, 138, 98))
    for i in range(4):
        j = (i + 1) % 4
        m.face([under[i], under[j], seat[j], seat[i]], (seat[i] + seat[j]) / 2 - at(0, 0, 0.455), WOOD, DARK)
    for low, high, f0, f1 in ((0, 0.455, -0.23, 0.21), (0.455, 0.92, -0.24, -0.18)):
        a_, b_ = at(f0, -0.2, low), at(f1, 0.2, high)
        m.solid(np.minimum(a_, b_), np.maximum(a_, b_))


chair(*SEAT, 180)  # at the bench: he sees the bottle, and the lagoon behind it

# ---------------------------------------------------------------------------------------------------------------- his berth
BED = (WEST + 0.02, SOUTH + 0.02, -0.25, -1.94)
bx0, by0, bx1, by1 = BED
box((bx0, by0, 0), (bx1, by1, 0.46), (146, 110, 78))
for x in (bx0 + 0.55, bx0 + 1.5):
    box((x - 0.4, by1, 0.08), (x + 0.4, by1 + 0.016, 0.38), (168, 130, 94))
    steel((x - 0.07, by1 + 0.03, 0.25), (x + 0.07, by1 + 0.03, 0.25), 0.011, BRASS)
box((bx0, by0, 0.46), (bx0 + 0.05, by1, 0.92), DARK)
box((bx1 - 0.05, by0, 0.46), (bx1, by1, 0.76), DARK)
m.box((bx0 + 0.05, by0 + 0.02, 0.46), (bx1 - 0.05, by1 - 0.02, 0.62), 'ar_ticking', tile=0.6)
m.box((bx0 + 0.68, by0 + 0.015, 0.5), (bx1 - 0.052, by1 - 0.005, 0.648), 'ar_blanket', tile=0.8)
white((bx0 + 0.1, by0 + 0.14, 0.62), (bx0 + 0.46, by1 - 0.12, 0.72), (236, 232, 222))
box((bx0 + 0.55, by1 - 0.035, 0.46), (bx1 - 0.55, by1, 0.69), DARK)  # the board that keeps a sleeper in
m.solid((bx0, by0, 0), (bx1, by1, 0.66))
# a shelf over the berth: books, his late wife's photograph would be a face we do not have, so his own photograph of the quay
box((-1.85, SOUTH, 1.2), (-0.5, SOUTH + 0.17, 1.23), DARK)
for i in range(9):
    x = -1.8 + 0.047 * i
    white((x, SOUTH + 0.02, 1.23), (x + 0.04, SOUTH + 0.14, 1.23 + 0.17 + 0.025 * (i * 3 % 4) - 0.02),
          ((120, 48, 40), (48, 66, 96), (60, 86, 60), (160, 130, 80), (60, 50, 46))[i % 5])
framed((-0.82, SOUTH + 0.03, 1.36), (0, 1, 0), 0.3, SHIP)

# ---------------------------------------------------------------------------------------------------------------- the cooker and the sink
# the cooker, its front to the north
cx0, cx1, cf = 1.55, 2.13, SOUTH + 0.58
box((cx0, SOUTH + 0.02, 0.08), (cx1, cf, 0.85), (226, 222, 206), sets.WHITE)
for x in (cx0 + 0.02, cx1 - 0.06):
    for y in (SOUTH + 0.04, cf - 0.06):
        box((x, y, 0), (x + 0.04, y + 0.04, 0.08), IRON, sets.STEEL)
box((cx0, SOUTH + 0.02, 0.85), (cx1, cf, 0.88), (70, 70, 76), sets.STEEL)
box((cx0, SOUTH + 0.02, 0.88), (cx1, SOUTH + 0.07, 1.05), (226, 222, 206), sets.WHITE)
white((cx0 + 0.07, cf, 0.18), (cx1 - 0.07, cf + 0.006, 0.6), (190, 186, 172))
white((cx0 + 0.15, cf + 0.006, 0.3), (cx1 - 0.15, cf + 0.009, 0.5), (44, 40, 38))
steel((cx0 + 0.12, cf + 0.035, 0.58), (cx1 - 0.12, cf + 0.035, 0.58), 0.012)
for i in range(4):
    steel((cx0 + 0.11 + 0.12 * i, cf, 0.74), (cx0 + 0.11 + 0.12 * i, cf + 0.035, 0.74), 0.025, IRON, 8)
for x in (cx0 + 0.16, cx1 - 0.16):
    steel((x, SOUTH + 0.32, 0.88), (x, SOUTH + 0.32, 0.892), 0.11, (40, 40, 44), 12)
    steel((x, SOUTH + 0.32, 0.892), (x, SOUTH + 0.32, 0.9), 0.045, (110, 110, 116), 8)
steel((cx0 + 0.16, SOUTH + 0.32, 0.9), (cx0 + 0.16, SOUTH + 0.32, 1.04), 0.1, (60, 120, 112), 10, end_radius=0.075)  # kettle
steel((cx0 + 0.16, SOUTH + 0.32, 1.04), (cx0 + 0.16, SOUTH + 0.32, 1.08), 0.022, IRON)
steel((cx0 + 0.23, SOUTH + 0.32, 0.96), (cx0 + 0.33, SOUTH + 0.32, 1.05), 0.014, (60, 120, 112), 5)
steel((cx0 + 0.11, SOUTH + 0.32, 1.04), (cx0 + 0.16, SOUTH + 0.32, 1.14), 0.008, IRON, 4)
steel((cx0 + 0.16, SOUTH + 0.32, 1.14), (cx0 + 0.21, SOUTH + 0.32, 1.04), 0.008, IRON, 4)
m.solid((cx0, SOUTH, 0), (cx1, cf, 0.9))
# the sink in a cupboard, with its tap
sx0, sx1, sf = 0.45, 1.45, SOUTH + 0.55
box((sx0, SOUTH + 0.02, 0), (sx1, sf - 0.02, 0.73), (96, 132, 128), sets.WHITE)
for x in (sx0 + 0.03, sx0 + 0.515):
    white((x, sf - 0.02, 0.08), (x + 0.455, sf, 0.78), (116, 152, 146))
for x in (sx0 + 0.43, sx0 + 0.55):
    steel((x, sf + 0.014, 0.52), (x, sf + 0.014, 0.66), 0.01, BRASS)
# the top around the basin
for low, high in (((sx0, SOUTH, 0.84), (0.66, sf + 0.02, 0.89)), ((1.24, SOUTH, 0.84), (sx1, sf + 0.02, 0.89)),
                  ((0.66, SOUTH, 0.84), (1.24, SOUTH + 0.14, 0.89)), ((0.66, sf - 0.08, 0.84), (1.24, sf + 0.02, 0.89))):
    box(low, high, PALE)
    box((*low[:2], 0.73), (high[0], min(high[1], sf - 0.02), 0.84), (96, 132, 128), sets.WHITE)
m.face([(0.66, SOUTH + 0.14, 0.745), (1.24, SOUTH + 0.14, 0.745), (1.24, sf - 0.08, 0.745), (0.66, sf - 0.08, 0.745)], (0, 0, 1),
       sets.WHITE, (104, 112, 118))
# the enamel sides of the basin, 3 mm before the sides of the top
for a_, b_, n_ in (((0.663, SOUTH + 0.143), (1.237, SOUTH + 0.143), (0, 1, 0)), ((0.663, sf - 0.083), (1.237, sf - 0.083), (0, -1, 0)),
                   ((0.663, SOUTH + 0.143), (0.663, sf - 0.083), (1, 0, 0)), ((1.237, SOUTH + 0.143), (1.237, sf - 0.083), (-1, 0, 0))):
    m.face([(*a_, 0.745), (*b_, 0.745), (*b_, 0.892), (*a_, 0.892)], n_, sets.WHITE, (168, 172, 172))
steel((0.95, SOUTH + 0.07, 0.89), (0.95, SOUTH + 0.07, 1.13), 0.018)
steel((0.95, SOUTH + 0.07, 1.13), (0.95, SOUTH + 0.26, 1.13), 0.015)
steel((0.95, SOUTH + 0.26, 1.135), (0.95, SOUTH + 0.26, 1.07), 0.015)
for x in (0.83, 1.07):
    steel((x, SOUTH + 0.07, 0.89), (x, SOUTH + 0.07, 0.95), 0.014)
    steel((x - 0.035, SOUTH + 0.07, 0.95), (x + 0.035, SOUTH + 0.07, 0.95), 0.008)
white((0.52, SOUTH + 0.1, 0.89), (0.61, SOUTH + 0.16, 0.92), (226, 200, 120))  # soap
for i, x in enumerate((1.3, 1.37)):
    steel((x, SOUTH + 0.14 + 0.1 * i, 0.89), (x, SOUTH + 0.14 + 0.1 * i, 0.98), 0.038, ((226, 222, 206), (150, 60, 50))[i], 8)
m.solid((sx0, SOUTH, 0), (sx1, sf, 0.89))
# a shelf with tins above, and the pan on its nail
box((0.5, SOUTH, 1.45), (2.05, SOUTH + 0.18, 1.48), DARK)
for i, colour in enumerate(((168, 60, 45), (60, 100, 70), (60, 80, 130), (190, 150, 60), (168, 60, 45), (226, 222, 206), (60, 100, 70))):
    x = 0.62 + 0.2 * i
    steel((x, SOUTH + 0.09, 1.48), (x, SOUTH + 0.09, 1.61 + 0.03 * (i % 2)), 0.055, colour, 8)
    steel((x, SOUTH + 0.09, 1.515), (x, SOUTH + 0.09, 1.575), 0.057, (228, 220, 198), 8, caps=False)
steel((1.75, SOUTH + 0.01, 1.22), (1.75, SOUTH + 0.055, 1.22), 0.13, IRON, 12)
steel((1.75, SOUTH + 0.033, 1.35), (1.75, SOUTH + 0.033, 1.44), 0.012, IRON, 5)

# ---------------------------------------------------------------------------------------------------------------- the table
TABLE = (1.91, -0.55)
tx, ty = TABLE
for dx in (-0.31, 0.33):
    for dy in (-0.33, 0.33):
        box((tx + dx - 0.025, ty + dy - 0.025, 0), (tx + dx + 0.025, ty + dy + 0.025, 0.71))
box((tx - 0.37, ty - 0.39, 0.71), (tx + 0.38, ty + 0.39, 0.745), PALE)
m.solid((tx - 0.37, ty - 0.39, 0), (tx + 0.38, ty + 0.39, 0.745))
# a plate with bread and a tin of fish before his seat (the south one), a mug, the newspaper, cards for a visitor
steel((tx - 0.02, ty - 0.2, 0.745), (tx - 0.02, ty - 0.2, 0.76), 0.125, (232, 230, 220), 14)
white((tx - 0.08, ty - 0.24, 0.76), (tx + 0.02, ty - 0.17, 0.8), (188, 140, 80))
steel((tx + 0.05, ty - 0.18, 0.76), (tx + 0.05, ty - 0.18, 0.79), 0.035, (150, 156, 166), 10)
steel((tx - 0.17, ty - 0.25, 0.762), (tx - 0.17, ty - 0.1, 0.762), 0.007)
steel((tx + 0.21, ty - 0.22, 0.745), (tx + 0.21, ty - 0.22, 0.835), 0.042, (226, 222, 206), 10)
m.face([(tx - 0.2, ty + 0.08, 0.747), (tx + 0.14, ty + 0.05, 0.747), (tx + 0.17, ty + 0.31, 0.747), (tx - 0.17, ty + 0.34, 0.747)],
       (0, 0, 1), sets.WHITE, (222, 216, 196))
for i in range(5):
    y = ty + 0.11 + 0.045 * i
    steel((tx - 0.15, y + 0.012, 0.749), (tx + 0.11, y - 0.012, 0.749), 0.003, (90, 88, 84), 3, caps=False)
white((tx + 0.22, ty + 0.14, 0.745), (tx + 0.29, ty + 0.24, 0.768), (158, 48, 42))  # a deck of cards
CHAIRS = ((tx - 0.22, ty - 0.6, 90), (tx - 0.22, ty + 0.6, 270))
for x, y, look in CHAIRS:
    chair(x, y, look)
# a lamp on a chain over the table
lx, ly = tx - 0.1, ty
steel((lx, ly, 2.0), (lx, ly, ceiling(lx, ly)), 0.006, IRON, 3, caps=False)
steel((lx, ly, 1.86), (lx, ly, 2.0), 0.19, (170, 60, 46), 10, end_radius=0.05, inside=True, caps=False)
m.face([(lx + 0.14 * math.cos(a), ly + 0.14 * math.sin(a), 1.9) for a in np.arange(10) * math.pi / 5], (0, 0, -1), sets.WHITE,
       (255, 238, 186), light=1.38)

# ---------------------------------------------------------------------------------------------------------------- the ships on the high wall
SHELVES = (1.33, 1.71, 2.09)
for z in SHELVES:
    box((EAST - 0.2, -1.55, z - 0.028), (EAST, 0.95, z), DARK)
    for y in (-1.45, -0.3, 0.85):
        rod((EAST - 0.16, y, z - 0.03), (EAST - 0.01, y, z - 0.15), 0.012, sides=4)
n = 0
for k, z in enumerate(SHELVES):
    for i, y in enumerate((-1.3, -0.82, -0.34, 0.14, 0.62) if k < 2 else (-1.1, -0.45, 0.2)):
        if k == 0 and i == 4:
            continue
        bottle((EAST - 0.09, y + (0.04 if k == 1 else 0), z), (0, 1 if (i + k) % 2 else -1, 0), n * 3 % 5, 1 + (n * 7 + 1) % 3)
        n += 1
# the first one that he made, where the ship lies on its side
bottle((EAST - 0.09, 0.62, SHELVES[0]), (0, 1, 0), empty=True)
white((EAST - 0.105, 0.55, SHELVES[0] + 0.035), (EAST - 0.07, 0.68, SHELVES[0] + 0.055), HULLS[4])
for a_, b_ in (((0.57, 0.04), (0.53, 0.11)), ((0.64, 0.055), (0.68, 0.035))):
    steel((EAST - 0.09, a_[0], SHELVES[0] + a_[1]), (EAST - 0.08, b_[0], SHELVES[0] + b_[1]), 0.0025, (150, 110, 70), 4)
paper((EAST - 0.203, 0.62, SHELVES[0] - 0.015), (-1, 0, 0), 0.14, FIRSTSHIP)

# a barrel with rolled plans and a boat hook, between the table and the door
for z0, z1, r0, r1 in ((0.0, 0.28, 0.17, 0.2), (0.28, 0.56, 0.2, 0.17)):
    rod((2.06, 1.45, z0), (2.06, 1.45, z1), r0, (150, 108, 72), sides=10, end_radius=r1, caps=False)
for z in (0.08, 0.48):
    steel((2.06, 1.45, z), (2.06, 1.45, z + 0.035), 0.192, IRON, 10, caps=False)
m.face([(2.06 + 0.17 * math.cos(a), 1.45 + 0.17 * math.sin(a), 0.558) for a in np.arange(10) * math.pi / 5], (0, 0, 1), WOOD, (60, 44, 32))
for dx, dy, h, colour in ((-0.05, 0.02, 0.92, (226, 220, 200)), (0.04, -0.06, 0.84, (188, 204, 214)), (0.02, 0.07, 1.0, (226, 220, 200))):
    low_, high_ = np.array((2.06 + dx * 0.4, 1.45 + dy * 0.4, 0.3)), np.array((2.06 + dx * 1.5, 1.45 + dy * 1.5, h))
    m.rod(low_, high_, 0.025, sets.WHITE, colour, 8)
    m.rod(low_ + (high_ - low_) * 0.78, low_ + (high_ - low_) * 0.84, 0.027, sets.WHITE, (150, 56, 46), 8, caps=False)  # the string
rod((2.08, 1.45, 0.3), (2.24, 1.52, 1.85), 0.018, PALE)
steel((2.24, 1.52, 1.85), (2.24, 1.52, 1.97), 0.012, IRON)
steel((2.24, 1.52, 1.9), (2.18, 1.49, 1.86), 0.01, IRON)
m.solid((1.86, 1.25, 0), (2.3, 1.65, 0.6))

# ---------------------------------------------------------------------------------------------------------------- what he kept of the docks
S = (0, -1, 0)
face = NORTH - 0.004
framed((-1.76, NORTH, 1.22), S, 0.56, CRANES)
framed((-1.76, NORTH, 1.68), S, 0.3, PLAQUE, 'ar_signs', PALE)
framed((-1.08, NORTH, 1.42), S, 0.5, CHART, 'ar_chart', PALE)
paper((-0.6, face, 1.34), S, 0.27, ORDERS)
paper((-0.3, face, 1.45), S, 0.3, TIDES)
# pegs with his work jacket, the hook of a docker and a coil of line
box((-0.02, NORTH - 0.035, 1.86), (0.88, NORTH, 1.94), DARK)
for x in (0.17, 0.55, 0.78):
    steel((x, NORTH - 0.03, 1.9), (x, NORTH - 0.11, 1.93), 0.012)


def cloth(corners, colour, depth):
    """A flat piece of cloth on the north wall, `depth` in front of it, with its edges."""
    front = [(x, NORTH - depth, z) for x, z in corners]
    m.face(front, S, sets.WHITE, colour)
    middle = np.mean(front, 0)
    for a_, b_ in zip(front, front[1:] + front[:1]):
        side = np.cross(np.subtract(b_, a_), S)
        if side @ (np.add(a_, b_) / 2 - middle) < 0:
            side = -side
        m.face([a_, b_, (b_[0], NORTH, b_[2]), (a_[0], NORTH, a_[2])], side, sets.WHITE, tuple(int(v * 0.75) for v in colour))


JACKET, SLEEVE = (48, 58, 80), (38, 46, 66)
cloth([(-0.02, 1.16), (0.36, 1.16), (0.35, 1.7), (0.27, 1.8), (0.07, 1.8), (-0.01, 1.7)], JACKET, 0.07)
for side in (-1, 1):  # sleeves and the collar
    x = 0.17 + side * 0.17
    cloth([(x, 1.72), (x + side * 0.05, 1.68), (x + side * 0.11, 1.14), (x + side * 0.02, 1.13)], SLEEVE, 0.09)
    cloth([(0.17, 1.66), (0.17 + side * 0.1, 1.81), (0.17 + side * 0.03, 1.87)], (48, 54, 70), 0.1)
    cloth([(0.17 + side * 0.04, 1.34), (0.17 + side * 0.13, 1.34), (0.17 + side * 0.13, 1.45), (0.17 + side * 0.04, 1.45)], SLEEVE, 0.085)
for z in (1.25, 1.39, 1.53):
    steel((0.17, NORTH - 0.075, z), (0.17, NORTH - 0.09, z), 0.016, (190, 160, 90), 6)
steel((0.55, NORTH - 0.08, 1.9), (0.55, NORTH - 0.08, 1.7), 0.02, (160, 112, 72), 6)  # the docker's hook
steel((0.55, NORTH - 0.08, 1.7), (0.55, NORTH - 0.08, 1.52), 0.01, IRON, 5)
steel((0.55, NORTH - 0.08, 1.52), (0.63, NORTH - 0.08, 1.47), 0.01, IRON, 5)
steel((0.63, NORTH - 0.08, 1.47), (0.67, NORTH - 0.08, 1.56), 0.007, IRON, 5)
for k in range(3):
    ring = [(0.78 + (0.12 - 0.012 * k) * math.sin(a), NORTH - 0.04 - 0.012 * k, 1.74 + 0.16 * math.cos(a)) for a in np.arange(13) * math.pi / 6]
    for a_, b_ in zip(ring, ring[1:]):
        steel(a_, b_, 0.012, (188, 160, 110), 4, caps=False)
# his sea chest under them, with a coil of rope on it
box((-1.35, 2.34, 0), (-0.35, NORTH - 0.02, 0.45), (92, 116, 96))
box((-1.37, 2.32, 0.4), (-0.33, NORTH - 0.02, 0.48), (72, 96, 80))
for x in (-1.2, -0.52):
    box((x, 2.31, 0), (x + 0.05, 2.325, 0.48), IRON, sets.STEEL)
white((-0.89, 2.31, 0.3), (-0.81, 2.32, 0.4), BRASS)
m.solid((-1.37, 2.32, 0), (-0.33, NORTH, 0.48))


# his hard hat from the docks, on the chest
HAT = (-0.66, 2.55, 0.48)
ring_at = lambda r, z, sx=1.0: [(HAT[0] + r * sx * math.cos(a), HAT[1] + r * math.sin(a), HAT[2] + z) for a in np.arange(13) * math.pi / 6]
shell = [ring_at(0.14, 0.012, 1.1), ring_at(0.11, 0.018, 1.1), ring_at(0.103, 0.075, 1.08), ring_at(0.07, 0.125), ring_at(0.012, 0.142)]
for low_, high_ in zip(shell, shell[1:]):
    for i in range(12):
        quad = [low_[i], low_[i + 1], high_[i + 1], high_[i]]
        out = np.mean(quad, 0) - (HAT[0], HAT[1], HAT[2] - 0.05)
        m.face(quad, out, sets.WHITE, (232, 180, 40))
steel((HAT[0] - 0.08, HAT[1], HAT[2] + 0.13), (HAT[0] + 0.08, HAT[1], HAT[2] + 0.13), 0.014, (226, 172, 34), 6)
# a rag rug in stripes before the bench and the table
STRIPES = ((150, 66, 52), (196, 178, 140), (66, 86, 112), (196, 178, 140), (110, 100, 74), (196, 178, 140), (150, 66, 52))
y = -1.05
for i, colour in enumerate(STRIPES * 2):
    wide = 0.06 if i % 2 == 0 else 0.11
    m.face([(-0.25, y, 0.009), (0.95, y, 0.009), (0.95, y + wide, 0.009), (-0.25, y + wide, 0.009)], (0, 0, 1), sets.WHITE, colour)
    y += wide
for x in (-0.29, 0.99):
    for i in range(14):
        steel((x - 0.04 * np.sign(0.35 - x), -1.03 + 0.085 * i, 0.01), (x + 0.02 * np.sign(x - 0.35), -1.03 + 0.085 * i, 0.01), 0.005,
              (196, 178, 140), 3, caps=False)


# ---------------------------------------------------------------------------------------------------------------- doors and the map
door = p.door('worn', (DOOR[1] + 0.03, 2.9, 0.0), 180, (-90, 90))
# A stack of crates of the map stands inside the shack, on the place of his chest. It goes behind the back wall.
crates = [t for t in p.context if t.name == 'packing_carates2'][0]
old = building.local(crates.position)
p.move('packing_carates2', tuple(crates.position[:2]), p.world((0.6, -3.7, old[2]))[0] - crates.position)

m.make()
g.make(glass=True)

# ---------------------------------------------------------------------------------------------------------------- outside
outside = sets.Set(p, 'outside', (0, 0, 0), -90, 9)
m = outside.mesh
door_trim(OUTER_NORTH, OUTER_NORTH + 0.02, DARK)
# the name board left of the door, and the bell
y = OUTER_NORTH + 0.03
m.box((-1.5, OUTER_NORTH, 1.3), (0.34, y, 1.9), WOOD, DARK)
paper((-0.58, y + 0.004, 1.6), (0, 1, 0), 1.76, BOARD)
steel((0.5, OUTER_NORTH, 1.75), (0.5, OUTER_NORTH + 0.11, 1.75), 0.01, IRON, 5)
steel((0.5, OUTER_NORTH + 0.11, 1.75), (0.5, OUTER_NORTH + 0.11, 1.64), 0.015, BRASS, 8, end_radius=0.055)
steel((0.5, OUTER_NORTH + 0.11, 1.64), (0.5, OUTER_NORTH + 0.11, 1.5), 0.004, (188, 160, 110), 3, caps=False)
# a life ring on the wall
for i in range(16):
    a0, a1 = i * math.pi / 8, (i + 1) * math.pi / 8
    pts = [(-2.0 + 0.27 * math.cos(a), OUTER_NORTH + 0.05, 1.15 + 0.27 * math.sin(a)) for a in (a0 - 0.05, a1 + 0.05)]     # overlapping
    steel(pts[0], pts[1], 0.052, ((200, 56, 40), (236, 232, 220))[(i // 2) % 2], 8, caps=False)
# the seat under the window, where he looks at the lagoon
SHORE = (-2.78, 0.1)
box((-2.98, -0.55, 0.36), (-2.55, 0.8, 0.41), (156, 140, 120))
for yy in (-0.45, 0.65):
    box((-2.93, yy, 0), (-2.6, yy + 0.09, 0.36), (120, 104, 88))
m.solid((-2.98, -0.55, 0), (-2.55, 0.8, 0.41))
steel((-2.75, 0.62, 0.41), (-2.75, 0.62, 0.5), 0.042, (226, 222, 206), 10)
p.wall_sign([m.part()], (0, 0, 0), name='ar_ships_wall')

# ---------------------------------------------------------------------------------------------------------------- the building
INNER = (lambda v: np.all(np.abs(v[:, 0] - WEST) < 0.02), lambda v: np.all(np.abs(v[:, 0] - EAST) < 0.02),
         lambda v: np.all(np.abs(v[:, 1] - SOUTH) < 0.02), lambda v: np.all(np.abs(v[:, 1] - NORTH) < 0.02))


def replaced(part, i):
    """A face of the building that we draw ourselves: the inner walls, the floor and the painted window."""
    v = part.v[part.t[i]]
    if part.texture(i) == 'sw_shedwindow1' or under_roof(part, i):
        return True
    low, high = v.min(0), v.max(0)
    if low[0] > OUTER_WEST - 0.01 and high[0] < WEST + 0.01 and low[1] > WINDOW[0] - 0.01 and high[1] < WINDOW[1] + 0.01 and low[2] > SILL - 0.01:
        return True  # the sides of the window opening
    if low[0] > DOORWAY[0] - 0.01 and high[0] < DOORWAY[1] + 0.01 and low[1] > NORTH - 0.01 and high[1] < OUTER_NORTH + 0.02:
        return True  # the sides of the doorway
    inside = (v[:, 0] > WEST - 0.02).all() and (v[:, 0] < EAST + 0.02).all() and (v[:, 1] > SOUTH - 0.02).all()
    if inside and np.all(np.abs(v[:, 2]) < 0.01):
        return True
    return bool(inside and (v[:, 1] < NORTH + 0.02).all() and any(f(v) for f in INNER))


p.change_building([q.keep([i for i in range(len(q.t)) if not replaced(q, i)]) for q in building.parts], building.collision)

# ---------------------------------------------------------------------------------------------------------------- what must work
p.opening((DOOR[0], NORTH, 0.02), (DOOR[1], OUTER_NORTH, DOOR_TOP))
p.opening((OUTER_WEST, WINDOW[0], SILL), (WEST, WINDOW[1], 1.70), 0)

corners = p.world([(x, y_, z) for x in (WEST, EAST) for y_ in (SOUTH, NORTH) for z in (-0.2, 2.8)])
low, high = corners.min(0), corners.max(0)
p.ini = '''[Indoor.BottledShips]
Box=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
NameText=Ships in Bottles
Sky=12
Windows=1
''' % (*low, *high)

p.street = p.world((1.3, 4.0, 0.06))[0]
spot = lambda x, y_: p.world((x, y_, 0.25))[0]
p.goals = {'inside the door': spot(1.1, 2.0), 'at the bench': spot(-0.7, 0.1), 'at the ships': spot(1.2, 0.6),
           'beside the berth': spot(-1.0, -1.5), 'at the cooker': spot(1.8, -1.75), 'at the sink': spot(0.9, -1.8),
           'at the sea chest': spot(-0.8, 1.9), 'at the seat outside': p.world((-3.5, 0.1, 0.3))[0]}

h = life.Home(p)
for name, x, y_ in (('street', 1.3, 4.0), ('inside', 1.3, 2.1), ('middle', 0.3, 0.7), ('by the chair', -1.15, 0.95),
                    ('by the berth', -0.9, -1.35), ('cooker', 1.75, -1.75), ('by the table', 1.05, -0.64), ('sink', 0.7, -1.7), ('corner', -3.6, 4.0),
                    ('shore', -3.6, 0.1)):
    h.point(name, x, y_, 0.02)
h.link('street', 'inside', 'middle', 'by the chair')
h.link('middle', 'by the berth', 'sink', 'cooker')
h.link('middle', 'by the table')
h.link('street', 'corner', 'shore')
h.spot('bed', 'by the berth', (-1.2, -2.37), (0, 1), 'sleep_left', 0.0, up=-0.06)
h.spot('bench', 'by the chair', (SEAT[0] - 0.03, SEAT[1]), (-1, 0), 'at_table', 0.0, up=0.085)
h.spot('meal', 'by the table', (CHAIRS[0][0], CHAIRS[0][1] + 0.03), (0, 1), 'eat', 0.0, up=0.085)
h.spot('cooker', 'cooker', (1.75, -1.9), (0, -1), 'stand', 0.0)
h.spot('ships', 'middle', (1.45, 0.72), (1, -0.4), 'look', 0.0)
h.spot('seat', 'shore', SHORE, (-1, 0), 'sit', 0.0, up=0.04)
h.away(6.5, 11.0, 0.3)
h.away(-4.5, 14.0, 0.0)
h.away_during('TRIA')
h.person(210, 'man', {0: 'bed', 6: 'cooker', 7: 'bench', 11: 'seat', 12: 'meal', 14: 'bench', 17: 'out', 19: 'cooker', 20: ('meal', 'ships'),
                      22: 'bed'})

music.add(p, 'radio', (RADIO[0] + 0.1, RADIO[1], TOP + 0.1), 'K-Rose', hours=(7, 11, 14, 17), volume=0.3, reach=10)

eye = lambda x, y_, z=1.6: p.world((x, y_, z))[0]
EYES = [eye(*q) for q in ((1.3, 2.3), (0.3, 0.8), (-0.8, 0.5), (-0.9, -1.4), (1.0, -1.6), (1.2, 0.4), (-0.6, 2.0), (-1.2, 0.0, 1.4))]


def shot(eye_at, target, fov=85, size=(1600, 1000), cut_at=None, **options):
    return scene.picture(p.things(), p.world(eye_at)[0], p.world(target)[0], size, fov,
                         cut=None if cut_at is None else building.position[2] + cut_at, **options)


VIEWS = {'in': ((1.35, 2.5, 1.75), (-1.3, -0.9, 0.7), 90), 'bench': ((0.2, -0.9, 1.6), (-2.3, 0.4, 0.75), 75),
         'ships': ((-1.3, 0.9, 1.55), (2.3, -0.6, 1.1), 80), 'kitchen': ((0.2, 0.2, 1.65), (1.2, -2.8, 0.8), 80),
         'berth': ((0.5, 0.0, 1.55), (-1.5, -2.6, 0.55), 75), 'docks': ((0.4, -1.0, 1.55), (-0.8, 2.8, 1.1), 80),
         'door': ((-1.0, -0.8, 1.6), (1.6, 2.8, 1.0), 75), 'work': ((-1.0, 0.35, 1.35), (-2.0, 0.0, 0.8), 65),
         'north': ((-0.6, 7.2, 1.8), (-0.2, 2.9, 1.2), 60), 'west': ((-8.0, 1.6, 2.0), (-2.4, 0.2, 1.0), 55),
         'look_in': ((-3.7, -0.5, 1.45), (0.5, 0.2, 0.9), 75), 'south': ((3.0, -8.5, 2.4), (-0.2, -3.0, 0.8), 65),
         'doorway': ((1.3, 4.6, 1.6), (0.9, 1.0, 1.0), 70)}
PLAN = ((0.0, 0.1, 7.6), (0.0, 0.101, 0.0), 50)


def plan(size=(1200, 1200)):
    return shot(*PLAN, size=size, cut_at=1.56)


if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'tmp'), exist_ok=True)
    if 'views' in sys.argv:
        for name in sys.argv[sys.argv.index('views') + 1:] or [*VIEWS, 'plan']:
            if name == 'plan':
                plan().save(os.path.join(OUT, 'tmp', 'plan.png'))
            else:
                e, target, fov = VIEWS[name]
                shot(e, target, fov).save(os.path.join(OUT, 'tmp', name + '.png'))
    elif 'progress' in sys.argv:
        image = Image.new('RGB', (1600, 900), (30, 30, 30))
        for i, name in enumerate(('west', 'in', 'bench', 'ships', 'docks')):
            e, target, fov = VIEWS[name]
            image.paste(shot(e, target, fov, (533, 450)), (533 * (i % 3), 450 * (i // 3)))
        image.paste(plan((533, 450)), (1066, 450))
        image.save(os.path.join(OUT, 'progress.png'))
    else:
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
        print(p.ini)
