"""The Amity, the seafood diner of Blueberry. It has the teleport DINER2 of the game. No shop script: a restaurant to walk into.

The room is our own, from the shared sets: the room of the game does not fit the shape of this building. Coordinates in this file
are those of the world, because the building is not turned."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import pictures
import scene
import sets
import txd
from place import Place

p = Place('DinerBlueberry', 'ce_bar01', (292, -195), 12620)

DOOR_H = 2.07  # the height of the openings for our doors
FLOOR, CEILING = 0.78, 3.46  # the floor of the front doorway; the flat roof of the low part of the building is at 3.58
HIGH = CEILING - FLOOR
FRONT, SOUTH, NORTH = 293.03, -201.62, -189.52  # the inner faces of the outer walls of the dining room
DIVIDER = (303.10, 303.25)  # the wall between the dining room and the back room
EAST = 307.60  # the inner face of the east wall of the back room
WC = (307.75, 311.60, -197.40, -193.70)  # the rest room: x from, to, y from, to
ANNEX = (295.21, 300.27, -189.34, -185.54)  # the kitchen
BASE = np.array((299.0, -195.0, FLOOR))  # the point from which our shell is measured


def L(x, y, z=FLOOR):
    """World -> frame of the building."""
    return tuple(p.building.local(np.array([[x, y, z]], float))[0])


def W(x, y, z=0.0):
    """World x and y, height above the floor -> the coordinates of the shell."""
    return np.array((x - BASE[0], y - BASE[1], z))


# ------------------------------------------------------------------------------------------------ pictures and textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def worn(picture, seed, amount=1.0):
    """Grain and stains, like the textures of the game."""
    rng = np.random.default_rng(seed)
    a = np.asarray(picture.convert('RGB'), float)
    h, w = a.shape[:2]
    stains = np.asarray(Image.fromarray(rng.integers(0, 255, (9, 9), np.uint8)).resize((w, h), Image.BICUBIC), float)
    a = a * (1 - 0.14 * amount + 0.14 * amount * stains[..., None] / 255) + rng.normal(0, 5 * amount, (h, w, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')


def text(draw, width, y, words, size, colour, face='arialbd'):
    f = font(size, face)
    long = draw.textlength(words, font=f)
    assert long < width * 0.9, 'the text does not fit: ' + words
    draw.text(((width - long) / 2, y), words, font=f, fill=colour)
    return y + size + 5


def floor_picture():
    """Square tiles, sea blue and off-white, with grout."""
    im = Image.new('RGB', (256, 256), (214, 210, 196))
    d = ImageDraw.Draw(im)
    for i in range(2):
        for j in range(2):
            if (i + j) % 2:
                d.rectangle((128 * i, 128 * j, 128 * i + 127, 128 * j + 127), fill=(58, 104, 122))
    for k in (0, 128):
        d.line((k, 0, k, 255), fill=(128, 124, 112), width=2)
        d.line((0, k, 255, k), fill=(128, 124, 112), width=2)
    return worn(im, 5)


def menu_picture():
    im = Image.new('RGB', (1024, 512), (236, 228, 204))
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, 1015, 503), outline=(32, 66, 96), width=18)
    text(d, 1024, 34, 'THE AMITY  -  SEAFOOD & GRILL', 52, (150, 36, 30), 'georgiab')
    left = (('Fish & Chips', '3.75'), ('Catfish Basket', '4.25'), ('Shrimp Roll', '3.50'), ('Crab Cakes', '4.50'), ('Mystery Catch', '1.99'))
    right = (('Clam Chowder', '1.95'), ('Burger & Fries', '2.80'), ('Lemon Pie, slice', '1.25'), ('Coffee', '.50'), ('Sprunk', '.75'))
    f = font(38, 'georgiab')
    for x0, items in ((48, left), (540, right)):
        for i, (what, price) in enumerate(items):
            y = 138 + 66 * i
            d.text((x0, y), what, font=f, fill=(32, 46, 66))
            d.text((x0 + 436 - d.textlength(price, font=f), y), price, font=f, fill=(32, 46, 66))
    text(d, 1024, 458, 'We fry from six in the morning to ten at night', 28, (90, 70, 50), 'georgiai')
    return worn(im, 1)


def specials_picture():
    im = Image.new('RGB', (512, 512), (30, 40, 44))
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, 505, 505), outline=(132, 92, 52), width=22)
    y = text(d, 512, 62, 'TODAY', 80, (240, 220, 130), 'comicbd')
    for words in ('Chowder in a mug', 'and a roll', '2.25', '', 'Friday: all the', 'catfish you can eat'):
        y = text(d, 512, y + 2, words or ' ', 44, (232, 236, 228), 'comicbd')
    return worn(im, 2)


def restroom_picture():
    im = Image.new('RGB', (512, 128), (32, 66, 96))
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, 505, 121), outline=(236, 228, 204), width=6)
    text(d, 512, 30, 'REST ROOM', 62, (236, 228, 204))
    return worn(im, 3)


def photo(name, *args, **kw):
    """pictures.photo, kept in a file: a wide view takes many seconds to draw."""
    path = os.path.join(os.path.dirname(__file__), '..', 'out', p.name, 'photo_%s.png' % name)
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        pictures.photo(*args, **kw).save(path)
    return Image.open(path).convert('RGB')


def mounted(name, caption, seed, *args, **kw):
    im = Image.new('RGB', (512, 384), (232, 222, 194))
    im.paste(photo(name, *args, size=(464, 290), **kw), (24, 22))
    d = ImageDraw.Draw(im)
    text(d, 512, 324, caption, 34, (56, 40, 28), 'georgiab')
    return worn(im, seed).resize((512, 512), Image.LANCZOS)


def plate_picture():
    """The dirty plate of the game, seen from above."""
    path = os.path.join(os.path.dirname(__file__), '..', 'out', p.name, 'photo_plate.png')
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        dish = scene.place(2829, (0, 0, 0), (0, 0, 0, 1))
        colour = scene.view([dish], (0, -0.001, 6), (0, 0, 0), (512, 512), 6, culling=False)[0]
        Image.fromarray(np.clip(colour * 1.5, 0, 255).astype(np.uint8)).crop((53, 63, 393, 403)).resize((256, 256), Image.LANCZOS).save(path)
    return Image.open(path).convert('RGB')


def plate(mesh, x, y, z, turn=0.0):
    """A flat plate and its mug: about 30 triangles. The model of the game has 700."""
    mesh.face([(x + 0.2 * np.cos(a), y + 0.2 * np.sin(a), z + 0.012) for a in turn + np.arange(12) * np.pi / 6],
              (0, 0, 1), 'db_plate', fit=True, light=1.0)
    mx, my = x + 0.27 * np.cos(turn + 0.4), y + 0.27 * np.sin(turn + 0.4)
    mesh.rod((mx, my, z), (mx, my, z + 0.1), 0.042, 'cj_white_wall2', (236, 232, 222), sides=7, caps=False)
    mesh.face([(mx + 0.042 * np.cos(a), my + 0.042 * np.sin(a), z + 0.085) for a in np.arange(7) * 2 * np.pi / 7],
              (0, 0, 1), 'cj_wood1', (110, 75, 50))


p.texture('db_plate', plate_picture(), plain=True)
def clock_picture():
    im = Image.new('RGB', (256, 256), (238, 232, 214))
    d = ImageDraw.Draw(im)
    for i in range(60):
        a = np.radians(i * 6)
        inner = 92 if i % 5 == 0 else 108
        d.line((128 + inner * np.sin(a), 128 - inner * np.cos(a), 128 + 118 * np.sin(a), 128 - 118 * np.cos(a)), fill=(30, 40, 56), width=7 if i % 5 == 0 else 2)
    d.line((128, 128, 180, 98), fill=(30, 40, 56), width=10)
    d.line((128, 128, 96, 44), fill=(30, 40, 56), width=7)
    d.ellipse((119, 119, 137, 137), fill=(170, 40, 30))
    return worn(im, 9)


p.texture('db_clock', clock_picture())
def boards_picture():
    """Upright boards, painted sea green."""
    im = Image.new('RGB', (256, 256), (86, 146, 148))
    d = ImageDraw.Draw(im)
    for x in range(0, 256, 32):
        d.line((x, 0, x, 255), fill=(52, 96, 100), width=3)
        d.line((x + 3, 0, x + 3, 255), fill=(122, 176, 174), width=2)
    return worn(im, 10, 0.6)


p.texture('db_boards', boards_picture(), plain=True)
p.texture('db_floor', floor_picture(), plain=True)
p.texture('db_menu', menu_picture())
p.texture('db_special', specials_picture())
p.texture('db_wc', restroom_picture())
p.texture('db_photo1', mounted('pier', 'Angel Pine, the old bridge', 6, (-2150, -2560, 45), (-2000, -2700, 5), radius=500, fov=62, old=True))
p.texture('db_photo2', mounted('lake', 'Fern Ridge, 1974', 7, (640, -90, 45), (720, -220, 0), radius=500, fov=65, old=True))
p.texture('db_photo3', mounted('town', 'Blueberry, from the south', 8, (240, -330, 40), (260, -180, 0), radius=400, fov=62, old=True))

# ------------------------------------------------------------------------------------------------ the shell of the room
shell = sets.Set(p, 'shell', L(*BASE), 270, 1)
m = shell.mesh
CREAM = dict(texture='cj_white_wall2', colour=(248, 236, 204), tile=2.0)
TEAL = dict(texture='db_boards', tile=1.0)
RAIL = (245, 240, 225)


def wall(axis, at, low, high, facing, holes=(), wainscot=True, rail=True):
    """An inner wall face in the plane axis = `at` (0: x, 1: y), from low to high on the other axis, seen towards `facing`.
    holes: (from, to, bottom, top), heights above the floor."""
    edges = sorted({low, high, *[e for h in holes for e in h[:2] if low < e < high]})
    for a, b in zip(edges, edges[1:]):
        inside = [h for h in holes if h[0] <= a + 1e-6 and h[1] >= b - 1e-6]
        spans, z = [], 0.0
        for h in sorted(inside, key=lambda h: h[2]):
            if h[2] > z:
                spans.append((z, h[2]))
            z = max(z, h[3])
        if z < HIGH:
            spans.append((z, HIGH))
        for z0, z1 in spans:
            bands = [(z0, min(z1, 1.0), TEAL if wainscot else CREAM), (max(z0, 1.0), z1, CREAM)]
            for y0, y1, look in bands:
                if y1 - y0 > 0.005:
                    pts = [(a, y0), (b, y0), (b, y1), (a, y1)]
                    m.face([W(at, u, z) if axis == 0 else W(u, at, z) for u, z in pts],
                           (facing, 0, 0) if axis == 0 else (0, facing, 0), **look)
            if wainscot and rail and z0 < 0.97 and z1 > 1.03:
                t = at + 0.025 * facing
                p0, p1 = sorted((at, t))
                if axis == 0:
                    m.box(W(p0, a, 0.97), W(p1, b, 1.03), 'cj_white_wall2', RAIL, skip='x' if facing > 0 else 'X')
                else:
                    m.box(W(a, p0, 0.97), W(b, p1, 1.03), 'cj_white_wall2', RAIL, skip='y' if facing > 0 else 'Y')


def floor(x0, x1, y0, y1, texture='db_floor', tile=0.6, colour=(255, 255, 255), ceiling=True):
    m.face([W(x0, y0), W(x1, y0), W(x1, y1), W(x0, y1)], (0, 0, 1), texture, colour, tile)
    if ceiling:
        m.face([W(x0, y0, HIGH), W(x1, y0, HIGH), W(x1, y1, HIGH), W(x0, y1, HIGH)], (0, 0, -1), 'gun_ceiling3', (235, 232, 222), 1.2, light=0.9)
    m.solid(tuple(W(x0, y0, -0.18)), tuple(W(x1, y1, 0.0)))


def solid(x0, x1, y0, y1, z0=0.0, z1=HIGH):
    m.solid(tuple(W(x0, y0, z0)), tuple(W(x1, y1, z1)))


# The windows of the building: (wall coordinate along the wall from, to), sill and head above the floor.
SILL, HEAD = 1.40 - FLOOR, 2.76 - FLOOR
WIN_FRONT = ((-201.02, -198.49), (-192.68, -190.16))
WIN_SOUTH = (293.63, 296.16)
WIN_KITCHEN, KSILL, KHEAD = (297.27, 299.41), 1.70 - FLOOR, 2.78 - FLOOR

# The dining room. The front doorway is a niche of the building, 1.5 m wide at the door, with slanting sides outside.
NICHE = (-196.19, -194.69)
DOOR_TOP_FRONT = 3.28 - FLOOR
JAMB = 293.86
wall(0, FRONT, SOUTH, -196.44, 1, [(a, b, SILL, HEAD) for a, b in WIN_FRONT])
wall(0, FRONT, -194.44, NORTH, 1, [(a, b, SILL, HEAD) for a, b in WIN_FRONT])
# The boxes around the front door, inside the slanting sides of the niche.
for y0, y1, s in ((-196.66, -196.24, 1), (-194.22, -194.64, -1)):
    near, far = y0, y1  # at the front wall, at the door
    pts = [(FRONT, near), (JAMB - 0.06, far - 0.02 * s), (JAMB, far - 0.02 * s), (JAMB, NICHE[0] if s > 0 else NICHE[1])]
    wall(1, NICHE[0] if s > 0 else NICHE[1], 293.67, JAMB, s, wainscot=False)
    wall(0, JAMB, min(NICHE[0] if s > 0 else NICHE[1], far - 0.25 * s), max(NICHE[0] if s > 0 else NICHE[1], far - 0.25 * s), 1)
    edge = (NICHE[0] if s > 0 else NICHE[1]) - 0.25 * s
    wall(1, edge, FRONT, JAMB, -s)
    solid(FRONT, JAMB, min(edge, edge + 0.22 * s), max(edge, edge + 0.22 * s))
# The front wall beside the niche, where the building had no collision.
solid(292.81, FRONT, -196.72, -196.20)
solid(292.81, FRONT, -194.68, -194.16)
# The wall over the front door, and the ceiling of the little hall.
wall(0, JAMB, NICHE[0] - 0.02, NICHE[1] + 0.02, 1, [(NICHE[0] - 0.02, NICHE[1] + 0.02, 0, DOOR_TOP_FRONT)], wainscot=False)
m.face([W(293.70, NICHE[0], DOOR_TOP_FRONT), W(JAMB, NICHE[0], DOOR_TOP_FRONT), W(JAMB, NICHE[1], DOOR_TOP_FRONT),
        W(293.70, NICHE[1], DOOR_TOP_FRONT)], (0, 0, -1), 'cj_white_wall2', (220, 215, 200))
m.face([W(292.80, -196.69), W(FRONT, -196.69), W(FRONT, -194.19), W(292.80, -194.19)], (0, 0, 1), 'metalic_64', (150, 150, 150), 0.6)

wall(1, SOUTH, FRONT, DIVIDER[0], 1, [(*WIN_SOUTH, SILL, HEAD)])
KDOOR, PASS = (295.35, 296.30), (296.65, 299.05, 1.14, 1.92)
wall(1, NORTH, FRONT, DIVIDER[0], -1, [(*KDOOR, 0, 2.12), PASS])
ARCH = (-199.3, -193.3, 0, 2.35)
for x, facing in ((DIVIDER[0], -1), (DIVIDER[1], 1)):
    wall(0, x, SOUTH, NORTH, facing, [ARCH])
# The sides of the openings in our own walls.
def reveal(x0, x1, y0, y1, z0, z1, along, sill=False, colour=(245, 240, 225)):
    """The inner sides of an opening through a wall of ours. along: 0 when the wall runs along x, 1 along y."""
    look = dict(texture='cj_white_wall2', colour=colour)
    if along == 0:
        for x, n in ((x0, 1), (x1, -1)):
            m.face([W(x, y0, z0), W(x, y1, z0), W(x, y1, z1), W(x, y0, z1)], (n, 0, 0), **look)
    else:
        for y, n in ((y0, 1), (y1, -1)):
            m.face([W(x0, y, z0), W(x1, y, z0), W(x1, y, z1), W(x0, y, z1)], (0, n, 0), **look)
    m.face([W(x0, y0, z1), W(x1, y0, z1), W(x1, y1, z1), W(x0, y1, z1)], (0, 0, -1), **look)
    if sill:
        m.face([W(x0, y0, z0), W(x1, y0, z0), W(x1, y1, z0), W(x0, y1, z0)], (0, 0, 1), **look)


reveal(*DIVIDER, ARCH[0], ARCH[1], 0, ARCH[3], 1)
solid(*DIVIDER, SOUTH, ARCH[0])
solid(*DIVIDER, ARCH[1], NORTH)
solid(*DIVIDER, ARCH[0], ARCH[1], ARCH[3], HIGH)

# The corner beside the kitchen, where the building had no collision.
solid(295.01, ANNEX[0], NORTH, ANNEX[2])
solid(ANNEX[1], ANNEX[1] + 0.1, ANNEX[2], ANNEX[3])
solid(EAST, EAST + 0.2, -190.90, NORTH)
solid(EAST, EAST + 0.2, WC[3], -191.79)
# The wall between the dining room and the kitchen, with a hatch for the plates.
NW = (NORTH, ANNEX[2])  # its two faces
reveal(*KDOOR, *NW, 0, 2.12, 0)
reveal(PASS[0], PASS[1], *NW, PASS[2], PASS[3], 0, sill=True)
m.box(W(PASS[0] - 0.08, NORTH - 0.16, PASS[2] - 0.05), W(PASS[1] + 0.08, ANNEX[2] + 0.08, PASS[2] + 0.004), 'metalic_64', (205, 208, 212))
solid(ANNEX[0], KDOOR[0], *NW)
solid(KDOOR[1], ANNEX[1], NW[0], NW[1], 0, PASS[2])
solid(KDOOR[1], PASS[0], *NW)
solid(PASS[1], ANNEX[1], *NW)
solid(PASS[0], PASS[1], NW[0], NW[1], PASS[3], HIGH)
solid(*KDOOR, NW[0], NW[1], 2.12, HIGH)

# The kitchen.
TILES = dict(texture='mp_gs_kitchwall', colour=(235, 240, 240), tile=1.2)


def tiled(axis, at, low, high, facing, holes=()):
    global CREAM
    before, CREAM = CREAM, TILES
    wall(axis, at, low, high, facing, holes, wainscot=False)
    CREAM = before


BACKDOOR = (-187.785, -186.895)  # y of the opening
tiled(1, ANNEX[2], ANNEX[0], ANNEX[1], 1, [(*KDOOR, 0, 2.12), PASS])
tiled(1, ANNEX[3], ANNEX[0], ANNEX[1], -1, [(*WIN_KITCHEN, KSILL, KHEAD)])
tiled(0, ANNEX[0], ANNEX[2], ANNEX[3], 1, [(*BACKDOOR, 0, DOOR_H)])
tiled(0, ANNEX[1], ANNEX[2], ANNEX[3], -1)

# The back room.
SDOOR = (303.61, 304.50)  # x of the opening of the south door
EDOOR = (-191.785, -190.895)  # y of the opening of the east door
WCDOOR = (-196.42, -195.53)
wall(1, SOUTH, DIVIDER[1], EAST, 1, [(*SDOOR, 0, DOOR_H)])
wall(1, NORTH, DIVIDER[1], EAST, -1)
wall(0, EAST, SOUTH, NORTH, -1, [(*EDOOR, 0, DOOR_H), (*WCDOOR, 0, DOOR_H)])
reveal(EAST, WC[0], *WCDOOR, 0, DOOR_H, 1)
solid(EAST, WC[0], SOUTH, WCDOOR[0])
solid(EAST, WC[0], WCDOOR[1], WC[3])
solid(EAST, WC[0], *WCDOOR, DOOR_H, HIGH)
# The rest room.
tiled(0, WC[0], WC[2], WC[3], 1, [(*WCDOOR, 0, DOOR_H)])
tiled(0, WC[1], WC[2], WC[3], -1)
tiled(1, WC[2], WC[0], WC[1], 1)
tiled(1, WC[3], WC[0], WC[1], -1)
solid(EAST, 311.81, WC[2] - 0.2, WC[2])
solid(WC[1], 311.81, WC[2], WC[3])

floor(FRONT, DIVIDER[0], SOUTH, NORTH)
floor(DIVIDER[0], DIVIDER[1], ARCH[0], ARCH[1], ceiling=False)
floor(DIVIDER[1], EAST, SOUTH, NORTH)
floor(EAST, WC[0], *WCDOOR, 'metalic_64', 0.6, (170, 170, 170), ceiling=False)
floor(*WC, 'mp_apt1_bathfloor1', 1.2)
floor(*ANNEX[:2], ANNEX[2], ANNEX[3], 'mp_apt1_bathfloor1', 1.2)
floor(*KDOOR, NORTH, ANNEX[2], 'metalic_64', 0.6, (170, 170, 170), ceiling=False)
m.solid(tuple(W(292.80, -196.69, -0.18)), tuple(W(JAMB, -194.19, 0.0)))

# The three back doors. Each was painted on the building, in a shallow niche 1.14 to 1.2 m wide and 2 m high. A steel frame
# fills the niche around an opening for a door of 0.95 x 2.10 m.
STEEL_FRAME = dict(texture='metalic_64', colour=(150, 154, 158), tile=0.8)


def back_door(axis, door, inner, niche, opening, facing):
    """door: the plane of the door leaf. inner: the inner face of the wall. niche, opening: from and to along the wall.
    facing: the outward direction of the wall."""
    def at(u, d, z):
        return W(d, u, z) if axis == 0 else W(u, d, z)

    def quad(pts, normal, **look):
        m.face([at(*q) for q in pts], (normal[1], normal[0], normal[2]) if axis == 0 else normal, **look)

    front = door - 0.03 * facing  # behind the leaf
    low, high = -0.2, 2.02  # heights: the foot of the niche, and above the opening
    # A little wider than the niche, so that nobody sees past its edge.
    for a, b in ((niche[0] - 0.07, opening[0]), (opening[1], niche[1] + 0.07)):
        quad([(a, front, low), (b, front, low), (b, front, 2.11), (a, front, 2.11)], (0, facing, 0), **STEEL_FRAME)
    quad([(opening[0], front, DOOR_H), (opening[1], front, DOOR_H), (opening[1], front, 2.11), (opening[0], front, 2.11)], (0, facing, 0), **STEEL_FRAME)
    quad([(opening[0], front, low), (opening[1], front, low), (opening[1], front, 0), (opening[0], front, 0)], (0, facing, 0),
         texture='cj_white_wall2', colour=(170, 165, 155))
    for u, n in ((opening[0], 1), (opening[1], -1)):
        quad([(u, front, 0), (u, inner, 0), (u, inner, DOOR_H), (u, front, DOOR_H)], (n, 0, 0), **STEEL_FRAME)
    quad([(opening[0], front, DOOR_H), (opening[1], front, DOOR_H), (opening[1], inner, DOOR_H), (opening[0], inner, DOOR_H)], (0, 0, -1), **STEEL_FRAME)
    quad([(opening[0], front, 0), (opening[1], front, 0), (opening[1], inner, 0), (opening[0], inner, 0)], (0, 0, 1),
         texture='metalic_64', colour=(120, 120, 122))
    a, b = sorted((front, inner))
    for u0, u1 in ((niche[0], opening[0]), (opening[1], niche[1])):
        if axis == 0:
            solid(a, b, u0, u1)
        else:
            solid(u0, u1, a, b)


back_door(1, -201.71, SOUTH, (303.45, 304.66), SDOOR, -1)
back_door(0, 307.70, EAST, (-191.91, -190.77), EDOOR, 1)
back_door(0, 295.11, ANNEX[0], (-187.91, -186.77), BACKDOOR, -1)

# ------------------------------------------------------------------------------------------------ things on the walls


def panel(texture, axis, at, facing, along, z, width, tall, deep=0.03, frame=(105, 70, 45)):
    """A flat thing with a picture on a wall of the shell."""
    a, b = sorted((at, at + deep * facing))
    u0, u1 = along - width / 2, along + width / 2
    border = 0.035
    if axis == 0:
        m.box(W(a, u0 - border, z - tall / 2 - border), W(b, u1 + border, z + tall / 2 + border), 'cj_wood1', frame, skip='x' if facing > 0 else 'X')
        t = at + (deep + 0.003) * facing
        ring = [W(t, u0, z - tall / 2), W(t, u1, z - tall / 2), W(t, u1, z + tall / 2), W(t, u0, z + tall / 2)]
        m.face(ring, (facing, 0, 0), texture, fit=True, light=1.0)
    else:
        m.box(W(u0 - border, a, z - tall / 2 - border), W(u1 + border, b, z + tall / 2 + border), 'cj_wood1', frame, skip='y' if facing > 0 else 'Y')
        t = at + (deep + 0.003) * facing
        ring = [W(u0, t, z - tall / 2), W(u1, t, z - tall / 2), W(u1, t, z + tall / 2), W(u0, t, z + tall / 2)]
        m.face(ring, (0, facing, 0), texture, fit=True, light=1.0)


def life_ring(axis, at, facing, along, z, radius=0.36):
    """A red and white life ring on a wall."""
    out = np.array((1.0, 0, 0) if axis == 0 else (0, 1.0, 0)) * facing

    def section(i):
        """The six corners of the ring's cross section, which two pieces of the ring share."""
        a = i % 16 * np.pi / 8
        u, v = np.cos(a), np.sin(a)
        centre = (W(at + 0.075 * facing, along + radius * u, z + radius * v) if axis == 0
                  else W(along + radius * u, at + 0.075 * facing, z + radius * v))
        spoke = np.array((0, u, v) if axis == 0 else (u, 0, v))
        return [centre + 0.07 * (spoke * np.cos(t) + out * np.sin(t)) for t in np.arange(7) % 6 * np.pi / 3], centre

    for i in range(16):
        colour = (195, 45, 35) if i // 2 % 2 else (238, 236, 228)
        (one, c0), (two, c1) = section(i), section(i + 1)
        for k in range(6):
            corners = [one[k], two[k], two[k + 1], one[k + 1]]
            m.face(corners, np.mean(corners, axis=0) - (c0 + c1) / 2, 'cj_white_wall2', colour, 0.5)


panel('db_menu', 1, NORTH, -1, 301.2, 1.95, 2.0, 1.0)
panel('db_special', 0, DIVIDER[0], -1, -191.2, 1.7, 0.8, 0.8)
panel('db_photo1', 1, SOUTH, 1, 297.65, 1.75, 0.9, 0.68)
panel('db_photo2', 1, SOUTH, 1, 300.4, 1.75, 0.9, 0.68)
panel('db_photo3', 0, FRONT, 1, -197.55, 1.65, 0.8, 0.6)
panel('db_photo1', 0, EAST, -1, -199.4, 1.75, 0.9, 0.68)
panel('db_photo3', 0, EAST, -1, -193.8, 1.75, 0.9, 0.68)
panel('db_photo2', 1, NORTH, -1, 294.1, 1.75, 0.8, 0.6)
panel('db_photo1', 0, DIVIDER[1], 1, -191.0, 1.75, 0.8, 0.6)
panel('db_wc', 0, EAST, -1, -195.97, 2.3, 0.6, 0.15, 0.015)
life_ring(0, DIVIDER[0], -1, -200.5, 1.85)
# A clock over the passage to the back room.
ring = [W(DIVIDER[0] - 0.045, -196.3 + 0.24 * np.sin(a), 2.48 + 0.24 * np.cos(a)) for a in np.arange(12) * np.pi / 6]
m.face(ring, (-1, 0, 0), 'db_clock', fit=True, light=1.0)
for a, b in zip(ring, ring[1:] + ring[:1]):
    back = np.array((0.045, 0, 0))
    m.face([a, b, b + back, a + back], (a + b) / 2 - W(DIVIDER[0] - 0.045, -196.3, 2.48), 'metalic_64', (90, 95, 105))
# The hood over the cooker, and a shelf with pots over the sink.
m.box(W(ANNEX[1] - 0.6, -188.8, 1.75), W(ANNEX[1], -187.7, 1.92), 'metalic_64', (185, 190, 196))
m.box(W(ANNEX[1] - 0.3, -188.45, 1.92), W(ANNEX[1], -188.05, HIGH), 'metalic_64', (160, 165, 172), skip='Z')
m.box(W(ANNEX[1] - 0.28, -187.55, 1.65), W(ANNEX[1], -185.75, 1.69), 'cj_wood1', (190, 160, 120))
for k, (y, radius, tall) in enumerate(((-187.3, 0.11, 0.18), (-186.95, 0.09, 0.13), (-186.6, 0.12, 0.22), (-186.2, 0.07, 0.24))):
    foot = W(ANNEX[1] - 0.15, y, 1.69)
    m.rod(foot, foot + (0, 0, tall), radius, 'metalic_64', ((200, 204, 210), (180, 70, 50), (200, 204, 210), (230, 222, 200))[k], sides=8)
life_ring(0, FRONT, 1, -193.55, 1.75)
life_ring(1, NORTH, -1, 306.3, 1.8)
m.make()

# ------------------------------------------------------------------------------------------------ the sets
BLUE = (48, 112, 140)


def repeated(make, spots):
    """make(at, facing) makes a set at each spot. The kit joins what we build into one model."""
    for at, facing in spots:
        make(at, facing)


# Windows: the two of the front and the one of the south side have the same size.
def window(at, facing, width, sill, height, wall_):
    return sets.window(p, at, facing, width=width, sill=sill, height=height, wall=wall_, panes=2, frame=(215, 218, 215), drapes=None, opening=False)


repeated(lambda at, facing: window(at, facing, 2.53, SILL, HEAD - SILL, 0.23),
         [(L(FRONT, (a + b) / 2), 0) for a, b in WIN_FRONT] + [(L(sum(WIN_SOUTH) / 2, SOUTH), 90)])
window(L(sum(WIN_KITCHEN) / 2, ANNEX[3]), 270, 2.14, KSILL, KHEAD - KSILL, 0.20)

# Booths for four: two at the front windows, two on the south side, two in the back room. They stand 17 cm off the glass.
BOOTHS = [((FRONT + 0.17, -199.75), 0), ((FRONT + 0.17, -191.42), 0), ((297.65, SOUTH), 90), ((300.40, SOUTH), 90),
          ((EAST, -199.40), 180), ((EAST, -193.80), 180)]
repeated(lambda at, facing: sets.booth(p, at, facing, colour=BLUE, table=(232, 224, 200), plates=0, seed=3),
         [(L(*xy), f) for xy, f in BOOTHS])


def table_set(at, facing):
    """A square table for four with its chairs."""
    s = sets.Set(p, 'table', at, facing, 9)
    s.note['seats'] = True
    t = s.mesh
    t.rod((0, 0, 0), (0, 0, 0.03), 0.26, sides=8)
    t.rod((0, 0, 0.03), (0, 0, 0.72), 0.045)
    t.solid((-0.06, -0.06, 0), (0.06, 0.06, 0.72))
    t.box((-0.44, -0.44, 0.72), (0.44, 0.44, 0.76), 'metalic_64', (195, 198, 202))
    t.box((-0.41, -0.41, 0.76), (0.41, 0.41, 0.764), 'cj_white_wall2', (232, 224, 200), skip='z')
    t.solid((-0.44, -0.44, 0), (0.44, 0.44, 0.764))
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        def spot(a, b, z):
            """a: away from the table, b: across."""
            return (dx * a - dy * b, dy * a + dx * b, z)

        def block(a0, a1, b0, b1, z0, z1, **look):
            q, r = spot(a0, b0, z0), spot(a1, b1, z1)
            t.box(np.minimum(q, r), np.maximum(q, r), **look)

        for a in (0.54, 0.90):
            for b in (-0.18, 0.18):
                t.rod(spot(a, b, 0), spot(a, b, 0.43), 0.018, sides=4, caps=False)
        for b in (-0.18, 0.18):
            t.rod(spot(0.90, b, 0.43), spot(0.93, b, 0.92), 0.018, sides=4, caps=False)
        block(0.50, 0.93, -0.21, 0.21, 0.43, 0.48, texture='mp_cloth_subwall', colour=BLUE, tile=0.8)
        block(0.895, 0.945, -0.21, 0.21, 0.66, 0.92, texture='mp_cloth_subwall', colour=BLUE, tile=0.8)
        q, r = spot(0.50, -0.21, 0), spot(0.93, 0.21, 0.48)
        t.solid(tuple(np.minimum(q, r)), tuple(np.maximum(q, r)))
        q, r = spot(0.88, -0.21, 0.48), spot(0.95, 0.21, 0.94)
        t.solid(tuple(np.minimum(q, r)), tuple(np.maximum(q, r)))
    for x, c in ((-0.06, (190, 35, 30)), (0.06, (225, 180, 30))):
        t.rod((x, 0.02, 0.764), (x, 0.02, 0.9), 0.03, 'cj_white_wall2', c)
        t.rod((x, 0.02, 0.9), (x, 0.02, 0.94), 0.02, 'cj_white_wall2', c, end_radius=0.006)
    plate(t, 0.0, -0.2, 0.764, 0.7)
    t.make()
    s.occupies((-0.93, -0.93, 0), (0.93, 0.93, 1.0))
    return s


TABLES = [(297.20, -197.15), (300.55, -197.15), (298.85, -193.90)]
repeated(table_set, [(L(*xy), 270) for xy in TABLES])

COUNTER_X, COUNTER_Y = 298.9, -190.62  # the edge where the waitress stands
sets.counter(p, L(COUNTER_X, COUNTER_Y), 270, width=4.4, front='db_boards', front_colour=(255, 255, 255), top='cj_white_wall2',
             top_colour=(225, 222, 210), style='slats', till=True, items=('donuts', 'coffee', 'jar'), seed=4)
STOOL_X = (297.3, 298.1, 298.9, 299.7, 300.5)
sets.stools(p, L(COUNTER_X, COUNTER_Y - 0.69), 270, count=5, spacing=0.8, colour=BLUE, seed=2)

# The kitchen: fridge, cooker and sink along the east wall, and a steel table under the window.
sets.kitchen(p, L(ANNEX[1], ANNEX[3] - 1.7), 180, units=('sink', 'cooker'), style='steel', splash=None, wall_shelf=False,
             things=0, seed=5)
sets.kitchen(p, L(ANNEX[0], -186.05), 0, units=('fridge',), style='steel', splash=None, wall_shelf=False, things=0, seed=6)
prep = sets.Set(p, 'prep', L(297.73, ANNEX[3]), 270, 6)
t = prep.mesh
t.box((-0.66, -0.66, 0.80), (0.66, -0.04, 0.85), 'metalic_64', (210, 213, 216))
t.box((-0.62, -0.62, 0.25), (0.62, -0.08, 0.28), 'metalic_64', (170, 173, 176))
for x in (-0.63, 0.63):
    for y in (-0.62, -0.08):
        t.rod((x, y, 0), (x, y, 0.8), 0.025, sides=5, caps=False)
for x, r, h, c in ((-0.38, 0.13, 0.22, (175, 180, 185)), (-0.05, 0.09, 0.14, (180, 60, 45))):
    t.rod((x, -0.33, 0.85), (x, -0.33, 0.85 + h), r, 'metalic_64', c, sides=10)
t.box((0.16, -0.55, 0.85), (0.6, -0.2, 0.88), 'cj_wood1', (215, 175, 125))
t.solid((-0.66, -0.66, 0), (0.66, -0.04, 0.85))
t.make()
prep.occupies((-0.66, -0.66, 0), (0.66, -0.04, 0.85))

# The walls of the room are tiled already. 2 cm into the wall, where the set expects its tiles.
sets.bathroom(p, L(WC[1] + 0.02, -195.55), 180, width=2.4, mirror='cabinet', tiles=None, seed=7)
sets.drinks_machine(p, L(304.8, NORTH), 270, kinds=('sprunk', 'snacks'), seed=8)

LAMPS = [(294.2, -199.75), (294.2, -191.42), (297.65, -200.7), (300.4, -200.7), (297.2, -197.15), (300.55, -197.15),
         (298.85, -193.90), (297.7, -191.0), (300.3, -191.0), (306.6, -199.4), (306.6, -193.8), (304.5, -196.6),
         (297.6, -187.5), (309.6, -195.5), (295.2, -195.4)]
lamps = sets.Set(p, 'lamps', L(*BASE), 270, 2)
for x, y in LAMPS:
    u, v, _ = W(x, y)
    drop = lamps.random.uniform(0.32, 0.45)
    lamps.mesh.rod((u, v, HIGH - drop), (u, v, HIGH), 0.008, colour=(45, 45, 48), sides=4, caps=False)
    lamps.mesh.rod((u, v, HIGH - drop - 0.18), (u, v, HIGH - drop), 0.22, 'kb_lightshade', (130, 205, 200), sides=8, caps=False,
                   end_radius=0.08, inside=True)
    lamps.mesh.face([(u + 0.19 * np.cos(k), v + 0.19 * np.sin(k), HIGH - drop - 0.15) for k in np.arange(8) * np.pi / 4],
                    (0, 0, -1), 'cj_white_wall2', (255, 245, 205), light=1.38)
for k, ((x, y), facing) in enumerate(BOOTHS):
    v, spin = ((-1.3, 0.6), (-0.7, 3.6))[k % 2]  # one plate on each table, not always on the same side
    u, w, _ = W(*(np.array((x, y)) + (np.array((0.0, v, 0)) @ sets.turn(facing + 90))[:2]))
    plate(lamps.mesh, u, w, 0.778, spin + k)
    # The post of the table is deep inside the box of the table. Without collision of its own, the check counts it as soft.
    cu, cw, _ = W(*(np.array((x, y)) + (np.array((0.0, -0.86, 0)) @ sets.turn(facing + 90))[:2]))
    lamps.mesh.solid((cu - 0.06, cw - 0.06, 0.0), (cu + 0.06, cw + 0.06, 0.72))
lamps.mesh.make()

# ------------------------------------------------------------------------------------------------ the building
parts = []
for q in p.building.parts:
    q = q.keep([i for i in range(len(q.t)) if q.texture(i) not in ('sw_wind23', 'alleydoor4', 'black16')])
    # The wall above the painted back doors, which are 8 cm lower than our doors.
    for low, high in (((SDOOR[0], -202.1, 2.76), (SDOOR[1], -201.5, 2.87)),
                      ((307.4, EDOOR[0], 2.76), (307.9, EDOOR[1], 2.87)),
                      ((294.9, BACKDOOR[0], 2.76), (295.3, BACKDOOR[1], 2.87)),
                      # The floor of the front niche, where our floor is.
                      ((292.7, -196.8, 0.77), (293.8, -194.1, 0.79)),
                      ):
        q = cut.part(q, L(*low), L(*high))
    parts.append(q)

free = p.building.collision
for low, high in (((FRONT, SOUTH, 0.3), (EAST, NORTH, 3.52)),
                  ((EAST - 0.01, WC[2], 0.3), (WC[1], WC[3], 3.52)),
                  ((ANNEX[0], NORTH - 0.01, 0.3), (ANNEX[1], ANNEX[3], 3.52)),
                  ((292.5, -196.60, 0.3), (298.3, -194.28, 3.40)),
                  ((SDOOR[0], -202.2, FLOOR), (SDOOR[1], -201.5, 2.87)),
                  ((307.4, EDOOR[0], FLOOR), (308.0, EDOOR[1], 2.87)),
                  ((294.8, BACKDOOR[0], FLOOR), (295.3, BACKDOOR[1], 2.87))):
    free = cut.collision(free, L(*low), L(*high))
p.change_building(parts, free)

# The sides of the front doorway, outside: the floor of the niche up to the door.
# ------------------------------------------------------------------------------------------------ doors
door = p.swap_door('gen_doorext01', 'shop_tall')
south_door = p.door('steel', L(SDOOR[0] - 0.03, -201.71, FLOOR + 0.01), 0)
east_door = p.door('steel', L(307.70, EDOOR[0] - 0.03, FLOOR + 0.01), 90)
back = p.door('steel', L(295.11, BACKDOOR[0] - 0.03, FLOOR + 0.01), 90)
wc_door = p.door('panel', L(307.675, WCDOOR[0] - 0.03, FLOOR + 0.01), 90)

# Large machines that the game shows only from close by would appear late behind the windows. A number of our own gives them 100 m.
for thing in [t for t in p.room if t.name in ('cj_sprunk1', 'cj_candyvendor')]:
    p.model(thing)

# ------------------------------------------------------------------------------------------------ the zone and the people
p.remove_door('DINER2', 291.974, -195.463)
p.date_door('DINER2')
low, high = p.box()
box = '%.2f,%.2f,%.1f, %.2f,%.2f,%.1f' % (292.85, -201.7, low[2] - 0.3, 311.7, -185.45, high[2] + 0.4)
p.ini = '''[Indoor.DinerBlueberry]
Box=%s
Name=DINER2
Audio=diner2
Sky=4
Windows=1
''' % box


def heading(dx, dy):
    return round(float(np.degrees(np.arctan2(-dx, dy)))) % 360


GROUND = 0.58  # the pavement
# (model, x, y, height over a standing person, direction, animation, what they do). The loops of FOOD have the body 35 cm low.
CROWD = [(168, 298.80, -188.24, 0.0, (1, 0), 'INT_SHOP, shop_loop', 'the cook, at the cooker'),
         (129, 299.50, -190.10, 0.0, (0, -1), 'BAR, Barserve_loop', 'the waitress, behind the counter'),
         (158, 293.95, -198.92, 0.35, (0, -1), 'FOOD, FF_Sit_Eat1', 'eats in the booth at the south front window'),
         (196, 294.45, -200.58, 0.35, (0, 1), 'FOOD, FF_Sit_Eat2', 'eats across from the first one'),
         (202, 298.90, -191.72, 0.25, (0, 1), 'INT_OFFICE, OFF_Sit_Drink', 'drinks coffee on the third stool'),
         (159, 301.27, -197.15, 0.35, (-1, 0), 'FOOD, FF_Sit_Eat3', 'eats at the second table'),
         (133, 306.55, -194.63, 0.35, (0, 1), 'FOOD, FF_Sit_Look', 'looks around in a booth of the back room')]
p.ini += '\n[Crowd.DinerBlueberry]\nCenter=%.2f,%.2f,%.2f\nRadius=45\n' % (299.0, -195.0, FLOOR + 1) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %d\nPed%dAnim=%s\n' % (i + 1, c[0], c[1], c[2], FLOOR + 1 + c[3], heading(*c[4]), i + 1, c[5])
    for i, c in enumerate(CROWD))
NODES = [(291.6, -195.4), (294.6, -195.4), (296.0, -195.4), (296.0, -192.7), (298.9, -195.6), (302.0, -195.4), (304.8, -195.9)]
LINKS = '1-2,2-3,3-4,3-5,5-6,6-7'
SPOTS = [(4, (0, 1)), (5, (0, -1)), (7, (0, 1))]  # the hatch, the first table, the back room
EXITS = [(292.3, -182.0), (292.3, -178.0)]
p.ini += '''
[Shop.DinerBlueberry]
Center=%s
Radius=40
PickRadius=30
Max=2
Interval=20,50
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=4, %d
''' % ('%.2f,%.2f,%.2f' % (299.0, -195.0, FLOOR + 1), *['%.2f,%.2f,%.2f' % (x, y, GROUND + 1) for x, y in EXITS],
       '\n'.join('Node%d=%.2f,%.2f,%.2f' % (i + 1, x, y, (GROUND if x < 292.8 else FLOOR) + 1) for i, (x, y) in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %d' % (i + 1, n, heading(*d)) for i, (n, d) in enumerate(SPOTS)), heading(0, 1))

# Every seat and table, with exact points, for the animations that come later.
SEATS = []
for k, ((x, y), facing) in enumerate(BOOTHS):
    rows = sets.turn(facing + 90)
    at = np.array((x, y, FLOOR))
    for u in (-0.83, 0.83):
        for v in (-0.45, -1.25):
            point = at + np.array((u, v, 0.47)) @ rows
            look = np.array((-np.sign(u), 0, 0)) @ rows
            SEATS.append(dict(kind='booth', number=k + 1, seat=[round(float(c), 2) for c in point], heading=heading(look[0], look[1]),
                              table=[round(float(c), 2) for c in at + np.array((0, v, 0.78)) @ rows]))
for k, (x, y) in enumerate(TABLES):
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        SEATS.append(dict(kind='chair', number=k + 1, seat=[round(x + 0.71 * dx, 2), round(y + 0.71 * dy, 2), round(FLOOR + 0.48, 2)],
                          heading=heading(-dx, -dy), table=[round(x + 0.25 * dx, 2), round(y + 0.25 * dy, 2), round(FLOOR + 0.76, 2)]))
for i, x in enumerate(STOOL_X):
    SEATS.append(dict(kind='stool', number=i + 1, seat=[x, round(COUNTER_Y - 0.69 - 0.42, 2), round(FLOOR + 0.74, 2)], heading=0,
                      table=[x, round(COUNTER_Y - 0.55, 2), round(FLOOR + 1.04, 2)]))

# ------------------------------------------------------------------------------------------------ what must work
p.street = p.world(L(291.0, -195.4, 1.2))[0]
p.opening(L(293.70, NICHE[0] + 0.005, FLOOR), L(JAMB, NICHE[1] - 0.03, 3.265), 0)
p.opening(L(SDOOR[0], -201.84, FLOOR), L(SDOOR[1], SOUTH, FLOOR + DOOR_H), 1)
p.opening(L(EAST, EDOOR[0], FLOOR), L(307.80, EDOOR[1], FLOOR + DOOR_H), 0)
p.opening(L(295.01, BACKDOOR[0], FLOOR), L(ANNEX[0], BACKDOOR[1], FLOOR + DOOR_H), 0)
for a, b in WIN_FRONT:
    p.opening(L(292.80, a, FLOOR + SILL), L(FRONT, b, FLOOR + HEAD), 0)
p.opening(L(WIN_SOUTH[0], -201.84, FLOOR + SILL), L(WIN_SOUTH[1], SOUTH, FLOOR + HEAD), 1)
p.opening(L(WIN_KITCHEN[0], ANNEX[3], FLOOR + KSILL), L(WIN_KITCHEN[1], -185.34, FLOOR + KHEAD), 1)


def spot(x, y, z=0.6):
    return p.world(L(x, y, FLOOR + z))[0]


p.goals = {'inside the front door': spot(294.6, -195.4), 'behind the counter': spot(299.0, -190.05), 'the kitchen': spot(297.6, -187.6),
           'the back room': spot(304.6, -196.5), 'the rest room': spot(309.0, -195.9), 'at the south door': spot(304.05, -200.6),
           'at the east door': spot(306.6, -191.3), 'at the kitchen door': spot(296.2, -187.3), 'beside the south booths': spot(298.8, -199.3)}


def eye(x, y, z=1.7):
    return spot(x, y, z)


EYES = [eye(295.0, -195.4), eye(296.0, -199.0), eye(296.0, -192.5), eye(301.8, -195.5), eye(295.8, -190.0),
        eye(300.8, -190.1), eye(296.4, -187.3), eye(304.5, -198.0), eye(304.5, -191.4), eye(304.1, -200.4),
        eye(306.4, -191.3), eye(309.0, -195.8), eye(294.6, -198.5, 1.5)]
DOORS = ()


def look(e, target, size=(800, 500), fov=80, **kw):
    return scene.picture(p.things(), e, target, size, fov, **kw)


def outside(x, y, z):
    return p.world(L(x, y, z))[0]


def sheet(views, path, size):
    im = Image.new('RGB', (size[0] * 2, size[1] * ((len(views) + 1) // 2)))
    for i, (e, target, fov, kw) in enumerate(views):
        im.paste(look(e, target, size, fov, **kw), (size[0] * (i % 2), size[1] * (i // 2)))
    im.save(path + '.new.png')
    os.replace(path + '.new.png', path)


PROGRESS = [(outside(279, -207, 4.2), outside(298, -195, 2.0), 62, {}), (eye(295.0, -196.6, 2.0), eye(302, -192.5, 0.7), 90, {}),
            (eye(302.6, -193.0, 2.0), eye(295, -199.5, 0.6), 90, {}), (outside(300, -194, 30), outside(300.05, -194, 0), 48, dict(cut=3.0))]
VIEWS = {
    'views': [(outside(280, -195, 3), outside(296, -195, 2), 65, {}), (outside(285, -212, 3.5), outside(297, -199, 1.8), 65, {}),
              (outside(312, -214, 4), outside(303, -198, 1.8), 65, {}), (outside(318, -184, 4), outside(305, -193, 1.8), 65, {}),
              (outside(288, -180, 3.5), outside(297, -188, 1.8), 65, {}), (outside(289.0, -200.5, 2.3), outside(294, -199.5, 1.7), 60, {}),
              (eye(295.0, -195.4), eye(303, -195.4, 1.0), 90, {}), (eye(296.0, -194.5), eye(293, -199.5, 0.8), 90, {}),
              (eye(296.0, -194.5), eye(293, -190.5, 0.8), 90, {}), (eye(302.5, -199.0), eye(295, -200.5, 0.8), 90, {}),
              (eye(295.6, -193.5), eye(300.5, -190.0, 0.9), 90, {}), (eye(301.8, -194.0), eye(295.0, -196.0, 0.9), 90, {}),
              (eye(302.3, -196.5), eye(307, -196.0, 1.0), 90, {}), (eye(304.5, -195.0), eye(305.5, -201.6, 0.9), 90, {}),
              (eye(304.5, -196.0), eye(305.3, -189.5, 0.9), 90, {}), (eye(295.6, -188.9, 1.8), eye(300, -186.5, 0.9), 95, {}),
              (eye(299.9, -188.8, 1.8), eye(295, -186.8, 0.9), 95, {}), (eye(308.1, -196.0, 1.8), eye(311.5, -195.4, 0.8), 95, {}),
              (eye(294.9, -195.0, 1.6), eye(293.0, -195.6, 1.3), 90, {}), (eye(304.2, -199.6, 1.6), eye(304.0, -201.8, 1.0), 80, {}),
              (eye(305.9, -191.4, 1.6), eye(307.8, -191.3, 1.0), 80, {}), (eye(297.0, -187.4, 1.6), eye(295.0, -187.3, 1.0), 80, {}),
              (outside(300, -194, 40), outside(300.05, -194, 0), 40, dict(cut=3.0)),
              (outside(300, -194, 40), outside(300.05, -194, 0), 40, dict(cut=2.0, collision=True))],
}

if __name__ == '__main__':
    folder = p.save()
    json.dump(SEATS, open(os.path.join(folder, 'seats.json'), 'w'), indent=1)
    print(folder, '| models used:', p.used, '| zone box:', box)
    if 'views' in sys.argv:
        sheet(VIEWS['views'], os.path.join(folder, 'views.png'), (800, 500))
        sys.exit()
    # The checks take most of a minute, so the picture is its own run: `python diner_blueberry.py progress`.
    if 'progress' in sys.argv:
        sheet(PROGRESS, os.path.join(folder, 'progress.png'), (800, 450))
        sys.exit()
    problems = sets.clashes(p) + p.check(EYES, DOORS)
    print('\n'.join(problems) or 'every check passed')
