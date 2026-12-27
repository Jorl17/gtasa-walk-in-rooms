"""The public library of Ocean Flats, in the classical building with columns (model subshop2_sfs), which people can walk into.

The three black doors at the top of the steps become real glass doors. Behind them is the entrance hall with the issue desk,
and to the left the reading room along four real windows. This week of June 1992 the library opened the time capsule that
was sealed in its wall in the summer of 1967. The building is not turned, so its frame is the world moved to its origin."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import cut
import life
import pictures
import scene
import sets
import txd
from place import Place

p = Place('OceanFlatsLibrary', 'subshop2_sfs', (-2733, 117), 19640)
B = p.building
ORIGIN = B.position.copy()
FLOOR_Z = 6.06                      # world height of our floor; the porch of the building is at 6.04


def L(x, y, z=0.0):
    """A point in the frame of the building from world x and y, and the height over our floor."""
    return (x - ORIGIN[0], y - ORIGIN[1], FLOOR_Z - ORIGIN[2] + z)


def W(x, y, z=0.0):
    return p.world(L(x, y, z))[0]


# ---- the measures, x and y in the world
WEST, EAST = -2727.4, -2716.55      # inner faces of the west and east walls
LOBBY_EAST = -2721.57               # inner face of the wall with the doors, whose outer face is at -2721.4
SOUTH, MID, NORTH = 112.5, 122.4, 132.2
SIDE_PANE = 122.6                   # the painted windows in the south side of the porch, which is the north wall of the reading room
CEILING = 4.1
WINDOWS = [(y0 + a, y0 + b) for y0 in (113.5, 118.58) for a, b in ((0.22, 1.67), (2.23, 3.64))]
SILL, HEAD = 1.24, 3.26
PORCH_WINDOWS = [(-2720.37 + a, -2720.37 + b) for a, b in ((0.22, 1.67), (2.23, 3.64))]
DOORWAYS = (124.6, 127.665, 130.8)  # middle of the three painted doors
CLEAR = 1.75                        # width between the columns
TOP = 2.14                          # top of the openings


# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def grain(image, amount=5, seed=1):
    a = np.asarray(image.convert('RGB')).astype(float)
    a += np.random.default_rng(seed).normal(0, amount, a.shape[:2] + (1,))
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def lines(size, ground, rows, seed=1, border=None):
    """A printed or written paper: rows of (text, y, font size, font, ink), each in the middle."""
    im = grain(Image.new('RGB', size, ground), 3, seed)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((8, 8, size[0] - 9, size[1] - 9), outline=border, width=4)
    for text, y, high, name, ink in rows:
        f = font(high, name)
        wide = d.textlength(text, font=f)
        assert wide <= size[0] * 0.9, 'too wide: ' + text
        d.text(((size[0] - wide) / 2, y), text, font=f, fill=ink)
    return im


for name, archive in (('ab_books', 'ab_mafiasuitea'), ('cj_books', 'cj_furniture'), ('mp_apt1_roomfloor', 'rylounge'),
                      ('cj_wood5', 'cj_office'), ('csnewspaper', 'csnewspaper'), ('gb_magazine02', 'gb_books01'),
                      ('gb_magazine05', 'gb_books01'), ('gb_magazine06', 'gb_books01'), ('gb_magazine01', 'cs_ry_props')):
    p.texture(name, like=(archive, name))

INK, BLUE, PAPER = (30, 28, 26), (32, 44, 104), (238, 233, 218)


def plain(name, colour, amount=6, seed=1):
    p.texture(name, grain(Image.new('RGB', (64, 64), colour), amount, seed), plain=True)


plain('ar_white', (232, 228, 216), 4)
plain('ar_cloth', (58, 92, 70), 9, 2)
plain('ar_brass', (188, 150, 70), 12, 3)


def copper():
    """Old sheet copper: a dull band of shine, and green in the corners and along the edges."""
    y, x = np.mgrid[0:128, 0:128] / 127.0
    shine = np.exp(-((x + 0.7 * y - 0.75) / 0.2) ** 2) + 0.45 * np.exp(-((x + 0.7 * y - 1.35) / 0.09) ** 2)
    colour = np.array((128, 74, 46), float) + shine[..., None] * np.array((66, 52, 36), float)
    edge = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))
    corner = np.hypot(np.minimum(x, 1 - x), np.minimum(y, 1 - y))
    rng = np.random.default_rng(4)
    patches = np.asarray(Image.fromarray((rng.random((16, 16)) * 255).astype(np.uint8)).resize((128, 128), Image.BICUBIC)) / 255.0
    green = np.clip((0.24 - corner) * 6, 0, 1) + np.clip((0.04 - edge) * 25, 0, 1)
    green = np.clip(green * (0.3 + patches), 0, 0.85)[..., None]
    colour = colour * (1 - green) + np.array((82, 138, 116), float) * green
    return grain(Image.fromarray(colour.clip(0, 255).astype(np.uint8)), 5, 4)
plain('ar_hole', (16, 12, 10), 3, 14)
plain('ar_leather', (122, 84, 52), 10, 5)
plain('ar_brick', (150, 78, 60), 18, 6)
plain('ar_sheet', (188, 178, 160), 8, 7)


def bricks():
    im = grain(Image.new('RGB', (128, 128), (176, 168, 154)), 8, 8)
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(8)
    for row in range(8):
        for k in range(-1, 5):
            x = k * 32 + (row % 2) * 16
            tone = int(rng.integers(-18, 19))
            d.rectangle((x + 1, row * 16 + 1, x + 30, row * 16 + 14), fill=(146 + tone, 76 + tone // 2, 58 + tone // 3))
    return grain(im, 6, 9)


def tie_dye():
    y, x = np.mgrid[0:128, 0:128] - 64.0
    r, a = np.hypot(x, y), np.arctan2(y, x)
    k = (r / 13 + a * 3 / (2 * math.pi) * 2 + 0.35 * np.sin(a * 9)) % 6
    colours = np.array([(196, 52, 62), (226, 128, 40), (232, 196, 60), (64, 140, 84), (44, 100, 160), (122, 60, 140)], float)
    i = k.astype(int) % 6
    t = (k % 1)[..., None]
    out = colours[i] * (1 - t) + colours[(i + 1) % 6] * t
    return grain(Image.fromarray(out.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.4)), 10, 10)


def badge():
    im = Image.new('RGB', (64, 64), (236, 200, 60))
    d = ImageDraw.Draw(im)
    d.ellipse((7, 7, 57, 57), outline=INK, width=6)
    d.line((32, 8, 32, 56), fill=INK, width=6)
    d.line((32, 32, 15, 49), fill=INK, width=6)
    d.line((32, 32, 49, 49), fill=INK, width=6)
    return im


def drawers():
    """The front of the card catalogue: 4 x 4 drawers with a brass handle and the letters."""
    im = grain(Image.new('RGB', (512, 512), (132, 90, 54)), 9, 11)
    d = ImageDraw.Draw(im)
    names = ('A - Ba', 'Be - Bz', 'C', 'D', 'E - F', 'G', 'H', 'I - J', 'K - L', 'M', 'N - O', 'P - Q', 'R', 'S', 'T - V', 'W - Z')
    for i, name in enumerate(names):
        x, y = (i % 4) * 128, (i // 4) * 128
        d.rectangle((x + 4, y + 4, x + 123, y + 123), outline=(70, 44, 24), width=4)
        d.rectangle((x + 16, y + 28, x + 112, y + 66), fill=(232, 224, 200), outline=(176, 140, 70), width=4)
        d.text((x + 64, y + 47), name, font=font(30), fill=INK, anchor='mm')
        d.ellipse((x + 50, y + 82, x + 78, y + 104), fill=(186, 148, 66), outline=(90, 68, 30), width=3)
    return im


p.texture('ar_bricks', bricks(), plain=True)
p.texture('ar_copper', copper())
p.texture('ar_dye', tie_dye(), plain=True)
p.texture('ar_badge', badge())
p.texture('ar_drawers', drawers())
p.texture('ar_card', lines((512, 256), PAPER, [
    ('THE 1967 TIME CAPSULE', 26, 34, 'timesbd', INK),
    ('Sealed in the wall of this library', 92, 28, 'times', INK),
    ('on 21 June 1967', 126, 28, 'times', INK),
    ('Opened this week. Please do not touch.', 188, 26, 'timesi', INK)], border=(60, 50, 40)))
p.texture('ar_banner', lines((1024, 256), (232, 196, 92), [
    ('HELLO, 1992!', 24, 110, 'comicbd', (150, 44, 40)),
    ('we left you some things  -  love, the summer of 67', 166, 34, 'comic', BLUE)], border=(64, 120, 90)))
p.texture('ar_future', lines((256, 256), PAPER, [
    ('LETTERS', 26, 40, 'timesbd', INK), ('TO 2017', 74, 40, 'timesbd', INK), ('One sheet each.', 140, 24, 'times', INK),
    ('Seal it, sign it,', 172, 24, 'times', INK), ('leave it here.', 204, 24, 'times', INK)], border=(60, 50, 40)))
p.texture('ar_unclaimed', lines((256, 256), (240, 226, 140), [
    ('One letter from', 26, 28, 'segoepr', BLUE), ('1967 is still', 66, 28, 'segoepr', BLUE), ('here.', 106, 28, 'segoepr', BLUE),
    ('Moonbeam R.,', 156, 28, 'segoepr', BLUE), ('ask at the desk!', 196, 28, 'segoepr', BLUE)]))
p.texture('ar_quiet', lines((256, 128), PAPER, [('QUIET PLEASE', 22, 28, 'timesbd', INK), ('People are reading', 78, 22, 'times', INK)],
                            border=(60, 50, 40)))
p.texture('ar_goat', lines((256, 256), PAPER, [
    ('To whoever put', 30, 27, 'segoepr', BLUE), ('a goat bell in', 70, 27, 'segoepr', BLUE), ('the capsule:', 110, 27, 'segoepr', BLUE),
    ('we have some', 160, 27, 'segoepr', BLUE), ('questions.', 200, 27, 'segoepr', BLUE)]))
p.texture('ar_plaque', lines((512, 256), (178, 142, 70), [
    ('TO THE CITY OF 1992', 40, 42, 'timesbd', (48, 34, 14)), ('from the city of 1967', 112, 34, 'timesi', (48, 34, 14)),
    ('Open after twenty-five years', 176, 30, 'times', (48, 34, 14))], border=(96, 72, 30)))
p.texture('ar_envelope', lines((256, 128), (226, 214, 184), [('To: Whoever you are', 40, 20, 'segoepr', BLUE),
                                                             ('June 1967', 80, 18, 'segoepr', BLUE)]))


def clock():
    im = grain(Image.new('RGB', (256, 256), (206, 196, 172)), 3, 20)
    d = ImageDraw.Draw(im)
    d.ellipse((4, 4, 251, 251), fill=(236, 232, 218), outline=(70, 46, 28), width=18)
    for k in range(12):
        a = math.radians(k * 30)
        d.line([(128 + r * math.sin(a), 128 - r * math.cos(a)) for r in (86, 102)], fill=INK, width=7)
    for angle, long, wide in ((135, 60, 11), (0, 90, 7)):   # half past four: after school
        a = math.radians(angle)
        d.line((128, 128, 128 + long * math.sin(a), 128 - long * math.cos(a)), fill=INK, width=wide)
    return im


def runner():
    """A red hall runner along x, paler where people walk."""
    im = Image.new('RGB', (256, 128), (112, 44, 38))
    d = ImageDraw.Draw(im)
    for y, colour in ((6, (192, 158, 100)), (16, (52, 60, 70))):
        d.rectangle((0, y, 255, y + 5), fill=colour)
        d.rectangle((0, 122 - y, 255, 127 - y), fill=colour)
    for x in range(16, 256, 32):
        d.polygon([(x, 44), (x + 13, 64), (x, 84), (x - 13, 64)], outline=(192, 158, 100), width=3)
    a = np.asarray(im).astype(float)
    y, x = np.mgrid[0:128, 0:256]
    worn = np.exp(-((y - 64) / 27.0) ** 2) * (0.34 + 0.12 * np.sin(x / 19.0) * np.sin(x / 7.0))
    a = a * (1 - worn[..., None]) + np.array((160, 132, 108), float) * worn[..., None]
    return grain(Image.fromarray(a.clip(0, 255).astype(np.uint8)), 13, 41)


p.texture('ar_runner', runner())


def quilt():
    """A wall hanging of squares that the neighbourhood sewed."""
    im = Image.new('RGB', (512, 256), (96, 66, 46))
    d = ImageDraw.Draw(im)
    colours = ((176, 66, 58), (222, 150, 58), (228, 204, 120), (84, 128, 88), (60, 100, 148), (128, 80, 134), (226, 214, 184))
    rng = np.random.default_rng(31)
    for i in range(8):
        for j in range(4):
            x, y = 8 + i * 62, 8 + j * 60
            a, b = rng.choice(len(colours), 2, replace=False)
            d.rectangle((x, y, x + 59, y + 57), fill=colours[a])
            if (i + j) % 2:
                d.polygon([(x + 30, y + 6), (x + 53, y + 29), (x + 30, y + 52), (x + 7, y + 29)], fill=colours[b])
            else:
                d.ellipse((x + 12, y + 11, x + 47, y + 46), fill=colours[b])
    return grain(im, 11, 32)


p.texture('ar_quilt', quilt())


def reading_poster():
    im = lines((512, 640), (44, 100, 112), [('SUMMER', 30, 92, 'arialbd', (244, 220, 130)), ('READING', 130, 92, 'arialbd', (244, 220, 130)),
                                            ('Ten books, one stamp each', 540, 32, 'arial', PAPER),
                                            ('Cards at the desk', 584, 28, 'arial', PAPER)], seed=21, border=(244, 220, 130))
    d = ImageDraw.Draw(im)
    d.ellipse((176, 250, 336, 410), fill=(236, 150, 60))
    for i, colour in enumerate(((168, 52, 48), (60, 96, 140), (86, 122, 74), (190, 140, 62))):
        d.rectangle((110 + 14 * i, 490 - 30 * i, 402 - 14 * i, 516 - 30 * i), fill=colour, outline=INK, width=3)
    return im


p.texture('ar_clock', clock())
p.texture('ar_reading', reading_poster().resize((512, 512), Image.LANCZOS))
for name, text in (('ar_class1', '000 - 299'), ('ar_class2', '300 - 699'), ('ar_class3', '700 - 999')):
    p.texture(name, lines((128, 128), PAPER, [(text, 50, 22, 'arialbd', INK)], border=(60, 50, 40)))


def outside_sign():
    """An open book beside the name of this library."""
    im = grain(Image.new('RGB', (1024, 256), (52, 62, 50)), 6, 12)
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, 1013, 245), outline=(196, 164, 92), width=8)
    gold = (226, 208, 150)
    for side in (-1, 1):   # an open book
        d.polygon([(127, 84), (127 + side * 85, 60), (127 + side * 85, 176), (127, 204)], fill=gold)
        for k in range(4):
            d.line((127 + side * 14, 108 + 22 * k, 127 + side * 72, 92 + 22 * k), fill=(52, 62, 50), width=5)
    d.line((127, 84, 127, 204), fill=(52, 62, 50), width=6)
    for text, y, size in (('OCEAN FLATS', 36, 72), ('PUBLIC LIBRARY', 140, 66)):
        f = font(size, 'timesbd')
        assert d.textlength(text, font=f) < 750
        d.text((605, y), text, font=f, fill=(232, 218, 166), anchor='ma')
    return im


p.texture('ar_sign', outside_sign())


def old_photo(name, eye, target):
    """A photo of 1967, taken from the game."""
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'OceanFlatsLibrary')
    saved = os.path.join(folder, name + '.png')
    if not os.path.exists(saved):
        os.makedirs(folder, exist_ok=True)
        pictures.photo(eye, target, (512, 384), 200, 55, old=True).save(saved)
    return Image.open(saved).convert('RGB')


photo_front = old_photo('photo_front', (-2690, 127.7, 9), (-2720, 127.7, 11))
photo_street = old_photo('photo_street', (-2694, 100, 14), (-2722, 122, 10))
p.texture('ar_photo', photo_front.resize((256, 256), Image.LANCZOS))

# ---------------------------------------------------------------------------------------------------- the building
# The painted doors go between the columns, and the glass of four lower windows.
DOOR_HOLES = [((LOBBY_EAST - 0.01, y - 0.84, 0.014), (-2721.38, y + 0.84, TOP - 0.03)) for y in DOORWAYS]
WINDOW_HOLES = [((-2716.57, a, SILL), (-2716.27, b, HEAD)) for a, b in WINDOWS] \
    + [((a, MID - 0.02, SILL), (b, SIDE_PANE + 0.02, HEAD)) for a, b in PORCH_WINDOWS]
# The collision of the reading room reaches up to the face of the porch, so the holes in it are deeper.
PORCH_SIGHT = [((a, MID - 0.02, SILL), (b, 123.05, HEAD)) for a, b in PORCH_WINDOWS]
INSIDE = [((WEST - 0.1, SOUTH, -0.1), (EAST, MID, CEILING)), ((WEST - 0.1, MID - 0.1, -0.1), (LOBBY_EAST, NORTH, CEILING))]
parts = list(B.parts)
for low, high in DOOR_HOLES + WINDOW_HOLES + INSIDE:
    parts = [cut.part(q, L(*low), L(*high)) for q in parts]
solid = B.collision
# The collision of the porch is a few boxes, so we also take out the space in which the leaves swing, between the columns.
SWINGS = [((-2721.40, y - 0.875, 0.03), (-2720.4, y + 0.875, TOP)) for y in DOORWAYS]
for low, high in DOOR_HOLES + SWINGS + WINDOW_HOLES + PORCH_SIGHT + INSIDE:
    solid = cut.collision(solid, L(low[0], low[1], low[2] - (0.02 if low[2] == 0 else 0)), L(*high))
# The lowest step of the porch is a wall of 30 cm in the collision. A short ramp before it lets everybody climb it.
corners = [(-2715.45, 123.05, 3.33), (-2715.45, 132.44, 3.33), (-2715.91, 132.44, 3.64), (-2715.91, 123.05, 3.64)]
ramp = np.array([L(x, y, z - FLOOR_Z) for x, y, z in corners])
solid.add_faces(ramp, np.array([(0, 1, 2), (0, 2, 3)]) if np.cross(ramp[1] - ramp[0], ramp[2] - ramp[0])[2] > 0
                else np.array([(0, 2, 1), (0, 3, 2)]), int(solid.mat[0]) if len(solid.mat) else 0)
p.change_building(parts, solid)

# ---------------------------------------------------------------------------------------------------- the shell
base = sets.Set(p, 'shell', (0, 0, 0), -90, 1)     # facing -90: the frame of the set is the frame of the building
g = sets.Mesh(base)
WOODEN, DARK, BOARD = 'cj_wood5', (150, 116, 92), (236, 226, 200)
PANEL, WALLS = 'mp_diner_woodwall', 'cj_white_wall2'
FLOORWOOD = 'mp_apt1_roomfloor'


def face(mesh, points, normal, texture, colour=(255, 255, 255), tile=1.0, **kw):
    mesh.face([L(*q) for q in points], normal, texture, colour, tile, **kw)


def box(mesh, low, high, texture=WOODEN, colour=(255, 255, 255), tile=1.0, **kw):
    mesh.box(L(*low), L(*high), texture, colour, tile, **kw)


def block(mesh, low, high):
    mesh.solid(L(*low), L(*high))


def rod(mesh, a, b, radius, texture=WOODEN, colour=(255, 255, 255), **kw):
    mesh.rod(L(*a), L(*b), radius, texture, colour, **kw)


def rects(u0, u1, z0, z1, holes):
    us = sorted({u0, u1, *(min(max(q, u0), u1) for h in holes for q in h[:2])})
    zs = sorted({z0, z1, *(min(max(q, z0), z1) for h in holes for q in h[2:])})
    for a, b in zip(us, us[1:]):
        for c, d in zip(zs, zs[1:]):
            if not any(h[0] < (a + b) / 2 < h[1] and h[2] < (c + d) / 2 < h[3] for h in holes):
                yield a, b, c, d


def wall(axis, at, facing, u0, u1, holes=(), deep=0.25, panel=True):
    """An upright wall at `at` along world axis `axis`, seen towards `facing`, with dark boards up to 1.1 m."""
    q = lambda d, u, z: (d, u, z) if axis == 0 else (u, d, z)
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    for z0, z1, texture, colour, tile in ((0.0, 1.1, PANEL, (168, 138, 112), 1.1), (1.1, CEILING, WALLS, BOARD, 2.0)):
        for a, b, c, d in rects(u0, u1, z0, z1, holes):
            face(g, [q(at, a, c), q(at, b, c), q(at, b, d), q(at, a, d)], normal, texture, colour, tile)
    for a, b, c, d in rects(u0, u1, 0, CEILING, holes):
        lo, hi = sorted((at, at - facing * deep))
        block(g, (lo, a, c), (hi, b, d)) if axis == 0 else block(g, (a, lo, c), (b, hi, d))
    for z0, z1, thick, tint in ((1.1, 1.15, 0.03, (196, 164, 130)), (0.0, 0.1, 0.02, (150, 120, 100)),
                                (CEILING - 0.12, CEILING, 0.07, (230, 220, 196))):
        for a, b, c, d in rects(u0, u1, z0, z1, holes):
            lo, hi = sorted((at, at + facing * thick))
            low, high = ((lo, a, c), (hi, b, d)) if axis == 0 else ((a, lo, c), (b, hi, d))
            box(g, low, high, WOODEN, tint, skip=('x' if facing > 0 else 'X') if axis == 0 else ('y' if facing > 0 else 'Y'))


wall(0, WEST, 1, SOUTH, NORTH)
wall(1, SOUTH, 1, WEST, EAST)
wall(0, EAST, -1, SOUTH, MID, holes=[(a, b, SILL, HEAD) for a, b in WINDOWS])
wall(1, MID, -1, LOBBY_EAST, EAST, holes=[(a, b, SILL, HEAD) for a, b in PORCH_WINDOWS], deep=SIDE_PANE - MID)
DOOR = (-0.445, 0.445, 0.0, 2.07)   # the door, from the middle of its doorway
HOLES = [(y + DOOR[0], y + DOOR[1], DOOR[2], DOOR[3]) for y in DOORWAYS]
wall(0, LOBBY_EAST, -1, MID, NORTH, holes=HOLES, deep=0.16)
wall(1, NORTH, -1, WEST, LOBBY_EAST)
# The floor and the ceiling, in two rectangles.
for x0, x1, y0, y1 in ((WEST, EAST, SOUTH, MID), (WEST, LOBBY_EAST, MID, NORTH)):
    face(g, [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], (0, 0, 1), FLOORWOOD, (196, 172, 148), 2.0)
    face(g, [(x0, y0, CEILING), (x1, y0, CEILING), (x1, y1, CEILING), (x0, y1, CEILING)], (0, 0, -1), WALLS, (214, 208, 190), 2.0)
    block(g, (x0, y0, -0.12), (x1, y1, 0))
    block(g, (x0, y0, CEILING), (x1, y1, CEILING + 0.1))
# Beams under the ceiling, and two wooden posts where the hall opens into the reading room.
for y in (116.4, 119.6, MID, 126.0, 129.2):
    x1 = EAST if y < MID else LOBBY_EAST
    box(g, (WEST, y - 0.1, CEILING - 0.16), (x1, y + 0.1, CEILING), WOODEN, (190, 160, 132), skip='xXZ')
for x in (LOBBY_EAST - 0.09,):
    box(g, (x - 0.09, MID - 0.09, 0), (x + 0.09, MID + 0.09, CEILING), WOODEN, (184, 152, 124), skip='zZ', solid=True)

# The doorways: a lining through the wall, and a wooden panel on each side of each door.
FRAME = (96, 70, 52)
OUTER = -2721.397                   # just inside the face of the painted doors
for y in DOORWAYS:
    a, b = y - 0.875, y + 0.875
    for u, n in ((a, 1), (b, -1)):
        v = u + 0.004 * n
        face(g, [(LOBBY_EAST, v, 0), (OUTER, v, 0), (OUTER, v, TOP), (LOBBY_EAST, v, TOP)], (0, n, 0), WOODEN, FRAME)
    face(g, [(LOBBY_EAST, a, TOP), (OUTER, a, TOP), (OUTER, b, TOP), (LOBBY_EAST, b, TOP)], (0, 0, -1), WOODEN, FRAME)
    face(g, [(LOBBY_EAST, a, 0.004), (OUTER, a, 0.004), (OUTER, b, 0.004), (LOBBY_EAST, b, 0.004)], (0, 0, 1), WOODEN, (120, 96, 76))
    block(g, (LOBBY_EAST, a, -0.1), (OUTER, b, 0))
    x0, x1 = -2721.54, -2721.43
    box(g, (x0, y - 0.445, 2.07), (x1, y + 0.445, TOP), WOODEN, FRAME, skip='yY', solid=True)
    for side in (-1, 1):
        lo, hi = sorted((y + side * 0.445, y + side * 0.875))
        box(g, (x0, lo, 0), (x1, hi, TOP), WOODEN, FRAME, skip='Z', solid=True)
        for z0, z1 in ((0.2, 0.95), (1.1, 1.95)):   # raised fields, on both sides
            box(g, (x0 - 0.012, lo + 0.1, z0), (x1 + 0.012, hi - 0.1, z1), WOODEN, (132, 100, 74))
g.make()

# Real windows with blinds, in front of each cut hole.
for i, (a, b) in enumerate(PORCH_WINDOWS):
    sets.window(p, L((a + b) / 2, MID), 270, width=b - a, sill=SILL, height=HEAD - SILL, wall=SIDE_PANE - MID + 0.01, panes=1,
                frame=(120, 96, 72), drapes=None, seed=30 + i)
for i, (a, b) in enumerate(WINDOWS):
    sets.window(p, L(EAST, (a + b) / 2), 180, width=b - a, sill=SILL, height=HEAD - SILL, wall=0.26, panes=1,
                frame=(120, 96, 72), drapes=('blind', None)[i % 2], seed=20 + i)


# ---------------------------------------------------------------------------------------------------- shelves of books
def books(mesh, x0, y0, x1, y1, fronts, high=1.92, texture='ab_books'):
    """A bookcase in the box. fronts: the sides with books, of 'xXyY'. The picture has three shelves in 1.15 m."""
    tint = (170, 134, 104)
    box(mesh, (x0, y0, 0), (x1, y1, 0.08), WOODEN, (120, 92, 70), skip='z')
    box(mesh, (x0 - 0.02, y0 - 0.02, 0.08 + high), (x1 + 0.02, y1 + 0.02, 0.13 + high), WOODEN, tint)
    for side in 'xXyY':
        axis = 'xy'.index(side.lower())
        at = (x0, y0)[axis] if side.islower() else (x1, y1)[axis]
        out = -1 if side.islower() else 1
        u0, u1 = (y0, y1) if axis == 0 else (x0, x1)
        q = lambda u, z: (at, u, z) if axis == 0 else (u, at, z)
        normal = (out, 0, 0) if axis == 0 else (0, out, 0)
        ring = [q(u0, 0.08), q(u1, 0.08), q(u1, 0.08 + high), q(u0, 0.08 + high)]
        if side in fronts:
            n = (u1 - u0) / 1.15
            v = high / 1.15
            face(mesh, ring, normal, texture, (232, 224, 214), uv=[(0, v), (n, v), (n, 0), (0, 0)])
            for u in np.linspace(u0, u1, max(int(round((u1 - u0) / 1.1)), 1) + 1):
                lo, hi = sorted((at, at + out * 0.025))
                a, b = max(u - 0.022, u0), min(u + 0.022, u1)
                low, high_ = ((lo, a, 0.08), (hi, b, 0.08 + high)) if axis == 0 else ((a, lo, 0.08), (b, hi, 0.08 + high))
                box(mesh, low, high_, WOODEN, tint, skip='zZ')
        else:
            face(mesh, ring, normal, WOODEN, tint)
    block(mesh, (x0, y0, 0), (x1, y1, high + 0.13))


s = sets.Mesh(base)
books(s, WEST, SOUTH + 0.02, WEST + 0.34, 122.3, 'X')                       # along the west wall of the reading room
books(s, WEST, 126.6, WEST + 0.3, 129.7, 'X')                              # behind the desk
books(s, WEST + 0.34, SOUTH, -2720.9, SOUTH + 0.34, 'Y')                    # along the south wall
for y, one, label in ((115.2, 'ab_books', 'ar_class1'), (117.7, 'cj_books', 'ar_class2'), (120.2, 'ab_books', 'ar_class3')):
    books(s, -2725.6, y - 0.3, -2723.7, y + 0.3, 'yY', high=1.54, texture=one)
    face(s, [(-2723.695, y - 0.12, 1.16), (-2723.695, y + 0.12, 1.16), (-2723.695, y + 0.12, 1.34), (-2723.695, y - 0.12, 1.34)],
         (1, 0, 0), label, fit=True)
s.make()

# ---------------------------------------------------------------------------------------------------- the desk and the hall
d = sets.Mesh(base)
DX0, DX1, DY0, DY1 = -2724.95, -2724.25, 126.6, 129.5     # the issue desk; the librarian sits west of it
box(d, (DX0, DY0, 0.72), (DX1, DY1, 0.76), WOODEN, (214, 178, 140))
box(d, (DX1, DY0, 0), (DX1 + 0.06, DY1, 1.04), PANEL, (176, 144, 116))
box(d, (DX1 - 0.04, DY0 - 0.02, 1.04), (DX1 + 0.14, DY1 + 0.02, 1.08), WOODEN, (214, 178, 140))
for y in (DY0, DY1 - 0.05):
    box(d, (DX0, y, 0), (DX1, y + 0.05, 0.72), PANEL, (160, 130, 106), skip='Z')
block(d, (DX0, DY0, 0), (DX1 + 0.14, DY1, 1.08))
# A tray of borrowing cards, an ink pad with its date stamp, and books that came back.
box(d, (-2724.78, 128.55, 0.76), (-2724.42, 128.80, 0.84), WOODEN, DARK)
for k in range(8):
    box(d, (-2724.76 + 0.04 * k, 128.57, 0.84), (-2724.74 + 0.04 * k, 128.78, 0.88 + 0.01 * (k % 3)), 'ar_white', (240, 230, 190))
box(d, (-2724.70, 128.28, 0.76), (-2724.52, 128.42, 0.785), 'ar_cloth', (80, 60, 60))
rod(d, (-2724.55, 128.20, 0.76), (-2724.55, 128.20, 0.80), 0.03, 'ar_brass')
rod(d, (-2724.55, 128.20, 0.80), (-2724.55, 128.20, 0.88), 0.014, WOODEN, DARK, sides=6)
heights = 0.76
for colour, turn in (((150, 56, 46), 0.0), ((52, 80, 120), 0.02), ((70, 100, 62), -0.015), ((168, 130, 70), 0.01)):
    box(d, (-2724.78 + turn, 129.0 - turn, heights), (-2724.50 + turn, 129.38, heights + 0.045), 'ar_white', colour)
    heights += 0.045
ring = [(DX1 + 0.062, 127.75, 0.55), (DX1 + 0.062, 128.45, 0.55), (DX1 + 0.062, 128.45, 0.90), (DX1 + 0.062, 127.75, 0.90)]
face(d, ring, (1, 0, 0), 'ar_quiet', fit=True, light=1.1)
ring = [(DX1 + 0.062, 126.85, 0.42), (DX1 + 0.062, 127.35, 0.42), (DX1 + 0.062, 127.35, 0.92), (DX1 + 0.062, 126.85, 0.92)]
face(d, ring, (1, 0, 0), 'ar_goat', fit=True, light=1.1)
# The card catalogue against the west wall, on legs.
box(d, (WEST, 123.1, 0.45), (WEST + 0.52, 124.9, 1.45), WOODEN, (182, 140, 104),
    faces={'X': dict(texture='ar_drawers', colour=(255, 255, 255), fit=True)})
for x in (WEST + 0.03, WEST + 0.45):
    for y in (123.13, 124.83):
        box(d, (x, y, 0), (x + 0.04, y + 0.04, 0.45), WOODEN, DARK, skip='Z')
block(d, (WEST, 123.1, 0), (WEST + 0.52, 124.9, 1.45))
# The runner from the middle door to the desk.
face(d, [(-2724.09, 127.12, 0.006), (-2721.62, 127.12, 0.006), (-2721.62, 128.22, 0.006), (-2724.09, 128.22, 0.006)], (0, 0, 1),
     'ar_runner', uv=[(0, 1), (2, 1), (2, 0), (0, 0)])
# A brass umbrella stand between two doors, with three umbrellas.
rod(d, (-2721.76, 129.25, 0), (-2721.76, 129.25, 0.52), 0.13, 'ar_brass', (170, 150, 110), sides=12, caps=False, inside=True)
rod(d, (-2721.76, 129.25, 0), (-2721.76, 129.25, 0.02), 0.13, 'ar_brass', (120, 100, 70), sides=12)
for (x0, y0, x1, y1), colour in (((-2721.80, 129.22, -2721.70, 129.32), (60, 60, 66)),
                                 ((-2721.72, 129.20, -2721.82, 129.14), (110, 200, 140)),
                                 ((-2721.75, 129.30, -2721.71, 129.19), (230, 90, 70))):
    rod(d, (x0, y0, 0.05), (x1, y1, 0.72), 0.035, 'ar_cloth', colour, sides=6)
    rod(d, (x1, y1, 0.72), (x1 + (x1 - x0) * 0.25, y1 + (y1 - y0) * 0.25, 0.9), 0.011, WOODEN, sides=6)
block(d, (-2721.89, 129.12, 0), (-2721.63, 129.38, 0.9))
# A cart of returned books beside the desk, on four small wheels.
CART = (-2724.08, 128.75, -2723.72, 129.45)
rng = np.random.default_rng(12)
for z in (0.16, 0.50, 0.86):
    box(d, (CART[0], CART[1], z), (CART[2], CART[3], z + 0.025), WOODEN, (206, 168, 130))
for x in (CART[0], CART[2] - 0.03):
    for y in (CART[1], CART[3] - 0.03):
        box(d, (x, y, 0.07), (x + 0.03, y + 0.03, 0.94), WOODEN, DARK)
        rod(d, (x + 0.015, y - 0.005, 0.045), (x + 0.015, y + 0.035, 0.045), 0.045, 'ar_hole', sides=8)
for z, end in ((0.185, CART[3] - 0.06), (0.525, CART[3] - 0.2)):
    y = CART[1] + 0.05
    while y < end:
        wide, tall = 0.035 + 0.025 * rng.random(), 0.21 + 0.08 * rng.random()
        tone = ((150, 56, 46), (52, 80, 120), (70, 100, 62), (168, 130, 70), (110, 74, 100))[int(rng.integers(5))]
        box(d, (CART[0] + 0.07, y, z), (CART[2] - 0.05, y + wide, z + tall), 'ar_white', tone, skip='z')
        y += wide + 0.004
box(d, (CART[0] + 0.06, 128.82, 0.885), (CART[2] - 0.08, 129.12, 0.93), 'ar_white', (70, 100, 62))
box(d, (CART[0] + 0.09, 128.85, 0.93), (CART[2] - 0.05, 129.10, 0.97), 'ar_white', (168, 130, 70))
block(d, (CART[0], CART[1], 0), (CART[2], CART[3], 0.97))
# A wooden threshold under each door.
for y in DOORWAYS:
    box(d, (-2721.59, y - 0.47, 0.0), (-2721.405, y + 0.47, 0.022), WOODEN, DARK, skip='z')
# A quilt on the west wall, above the card catalogue and the space beside it.
face(d, [(WEST + 0.02, 122.9, 1.9), (WEST + 0.02, 126.1, 1.9), (WEST + 0.02, 126.1, 3.4), (WEST + 0.02, 122.9, 3.4)], (1, 0, 0),
     'ar_quilt', uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.1)
rod(d, (WEST + 0.04, 122.8, 3.42), (WEST + 0.04, 126.2, 3.42), 0.022, WOODEN, DARK, sides=6)
# Magazines and the newspaper on a sloped rack on the north wall.
box(d, (-2725.1, NORTH - 0.14, 0), (-2723.7, NORTH, 0.5), WOODEN, DARK)
for row, z in enumerate((0.55, 0.95)):
    box(d, (-2725.1, NORTH - 0.14, z - 0.04), (-2723.7, NORTH, z), WOODEN, DARK)
    names = ('gb_magazine01', 'gb_magazine05', 'gb_magazine02', 'gb_magazine06')
    for k, name in enumerate(names if row == 0 else names[::-1]):
        x = -2725.04 + 0.34 * k
        ring = [(x, NORTH - 0.12, z), (x + 0.27, NORTH - 0.12, z), (x + 0.27, NORTH - 0.02, z + 0.34), (x, NORTH - 0.02, z + 0.34)]
        face(d, ring, (0, -1, 0.3), name, uv=[(0, 1), (0.82, 1), (0.82, 0), (0, 0)])
block(d, (-2725.1, NORTH - 0.14, 0), (-2723.7, NORTH, 1.3))
# A small table beside the armchair.
rod(d, (-2726.6, 130.2, 0), (-2726.6, 130.2, 0.55), 0.035, WOODEN, DARK, sides=6)
rod(d, (-2726.6, 130.2, 0.55), (-2726.6, 130.2, 0.58), 0.24, WOODEN, (206, 170, 134), sides=12)
block(d, (-2726.82, 129.98, 0), (-2726.38, 130.42, 0.58))
face(d, [(-2726.75, 130.05, 0.584), (-2726.47, 130.05, 0.584), (-2726.47, 130.35, 0.584), (-2726.75, 130.35, 0.584)], (0, 0, 1),
     'csnewspaper', fit=True)
# The hole in the north wall from which the capsule came, its bricks on a sheet, and the brass plaque.
x0, x1 = -2723.35, -2722.55
face(d, [(x0, NORTH - 0.004, 0.45), (x1, NORTH - 0.004, 0.45), (x1, NORTH - 0.004, 1.05), (x0, NORTH - 0.004, 1.05)], (0, -1, 0),
     'ar_hole')
for k, (x, z) in enumerate(((x0, 0.45), (x0 + 0.17, 0.45), (x0 + 0.6, 0.45), (x0, 0.955), (x0 + 0.64, 0.955), (x1 - 0.09, 0.7))):
    box(d, (x, NORTH - 0.014 - 0.002 * k, z), (x + (0.09 if k == 5 else 0.16), NORTH, z + 0.095), 'ar_brick', (200, 180, 170), skip='Y')
rng = np.random.default_rng(67)
for x, z, w in [(x0 - 0.2 + 0.2 * k, 1.05, 0.19) for k in range(6)] + [(x0 - 0.2 + 0.2 * k, 0.35, 0.19) for k in range(6)] + \
        [(x, z, 0.2) for x in (x0 - 0.2, x1) for z in (0.45, 0.55, 0.65, 0.75, 0.85, 0.95)]:
    out = 0.012 + 0.012 * rng.random()
    box(d, (x, NORTH - out, z), (x + w, NORTH, z + 0.095), 'ar_brick', (235, 220, 210), skip='Y')
face(d, [(-2723.7, 131.45, 0.008), (-2722.2, 131.45, 0.008), (-2722.2, NORTH, 0.008), (-2723.7, NORTH, 0.008)], (0, 0, 1),
     'ar_sheet', tile=0.8)
for x, y, z in ((-2723.55, 131.9, 0), (-2723.55, 131.9, 0.075), (-2723.30, 132.02, 0), (-2723.5, 131.68, 0),
                (-2723.38, 131.98, 0.075)):
    box(d, (x, y, z + 0.008), (x + 0.21, y + 0.1, z + 0.08), 'ar_brick', (240, 225, 215))
rod(d, (-2723.15, 131.6, 0.025), (-2722.86, 131.72, 0.025), 0.016, 'ar_brass', (150, 150, 155), sides=6)   # a chisel
rod(d, (-2723.05, 131.52, 0.03), (-2722.75, 131.5, 0.03), 0.018, WOODEN, sides=6)                           # a hammer
box(d, (-2722.77, 131.45, 0.01), (-2722.70, 131.57, 0.07), 'ar_brass', (110, 110, 118))
def on_north(mesh, x, z, w, h, texture):
    ring = [(x - w / 2, NORTH - 0.02, z), (x + w / 2, NORTH - 0.02, z), (x + w / 2, NORTH - 0.02, z + h), (x - w / 2, NORTH - 0.02, z + h)]
    face(mesh, ring, (0, -1, 0), texture, fit=True, light=1.1)


on_north(d, -2724.4, 1.6, 1.2, 1.5, 'ar_reading')
ring = [(-2723.2 + 0.32 * math.sin(a), NORTH - 0.02, 2.7 + 0.32 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
face(d, ring, (0, -1, 0), 'ar_clock', uv=[(0.5 + (x + 2723.2) / 0.64, 0.5 - (z - 2.7) / 0.64) for x, _, z in ring], light=1.15)
ring = [(-2722.68, 131.95, 0.01), (-2722.22, 131.95, 0.01), (-2722.22, 132.17, 0.33), (-2722.68, 132.17, 0.33)]
face(d, ring, (0, -0.82, 0.57), 'ar_plaque', fit=True, light=1.15)
block(d, (-2723.7, 131.6, 0), (-2722.2, NORTH, 0.35))
d.make()

sets.telephone(p, L(-2724.55, 127.0, 0.76), 180, colour=(40, 40, 44))
sets.cup(p, L(-2724.7, 127.4, 0.76), 0, colour=(70, 110, 130), mug=True)
sets.cup(p, L(-2726.55, 130.15, 0.58), 0, colour=(180, 90, 60), mug=True)


# ---------------------------------------------------------------------------------------------------- the reading room
def legs(mesh, x0, y0, x1, y1, high, thick=0.07):
    for x in (x0 + 0.05, x1 - 0.05 - thick):
        for y in (y0 + 0.05, y1 - 0.05 - thick):
            box(mesh, (x, y, 0), (x + thick, y + thick, high), WOODEN, DARK, skip='zZ')


def green_lamp(mesh, x, y, z):
    """A brass lamp with a long green shade, along y."""
    rod(mesh, (x, y, z), (x, y, z + 0.02), 0.09, 'ar_brass', sides=10)
    rod(mesh, (x, y, z + 0.02), (x, y, z + 0.33), 0.012, 'ar_brass', sides=6)
    rod(mesh, (x, y - 0.2, z + 0.36), (x, y + 0.2, z + 0.36), 0.065, 'ar_cloth', (120, 210, 150), sides=10)


r = sets.Mesh(base)
TX = -2718.3
for y in (115.45, 119.75):
    box(r, (TX - 0.45, y - 1.1, 0.70), (TX + 0.45, y + 1.1, 0.75), WOODEN, (206, 168, 130))
    legs(r, TX - 0.45, y - 1.1, TX + 0.45, y + 1.1, 0.70)
    block(r, (TX - 0.45, y - 1.1, 0), (TX + 0.45, y + 1.1, 1.15))
    for dy in (-0.55, 0.55):
        green_lamp(r, TX, y + dy, 0.75)


def lay(mesh, x, y, z, w, h, texture, angle=0.0, colour=(255, 255, 255), uv=((0, 1), (1, 1), (1, 0), (0, 0))):
    """A paper flat on a table, to be read from the south. w along x, h along y."""
    c, s_ = math.cos(angle), math.sin(angle)
    ring = [(x + c * a - s_ * b, y + s_ * a + c * b, z) for a, b in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    face(mesh, ring, (0, 0, 1), texture, colour, uv=list(uv), light=1.1)


# Books and paper that readers left on the reading tables.
for x, y, colour in ((-2718.5, 116.1, (140, 52, 44)), (-2718.05, 114.7, (50, 74, 112)), (-2718.15, 120.35, (76, 104, 66))):
    box(r, (x - 0.1, y - 0.14, 0.75), (x + 0.1, y + 0.14, 0.79), 'ar_white', colour)
lay(r, -2718.45, 115.0, 0.753, 0.42, 0.3, 'csnewspaper', 1.62)
lay(r, -2718.15, 119.3, 0.753, 0.21, 0.29, 'gb_magazine01', -1.45, uv=((0, 1), (0.82, 1), (0.82, 0), (0, 0)))

# The table in the middle, with what was in the capsule. People look at it from all sides.
CX, CY, T = -2722.2, 117.9, 0.82
box(r, (CX - 0.65, CY - 1.3, 0.74), (CX + 0.65, CY + 1.3, 0.80), WOODEN, (188, 148, 112))
legs(r, CX - 0.65, CY - 1.3, CX + 0.65, CY + 1.3, 0.74, 0.1)
box(r, (CX - 0.57, CY - 1.22, 0.80), (CX + 0.57, CY + 1.22, 0.806), 'ar_cloth', skip='z')
block(r, (CX - 0.65, CY - 1.3, 0), (CX + 0.65, CY + 1.3, 1.1))
Z = 0.808
# The copper box, open, with its lid leaning on it.
bx, by = CX - 0.05, CY + 0.55
SHEET = {k: dict(texture='ar_copper', colour=(255, 255, 255), fit=True) for k in 'xXyYZ'}
box(r, (bx - 0.3, by - 0.2, Z), (bx + 0.3, by + 0.2, Z + 0.008), 'ar_copper', faces=SHEET)
for low, high in (((bx - 0.3, by - 0.2), (bx - 0.292, by + 0.2)), ((bx + 0.292, by - 0.2), (bx + 0.3, by + 0.2)),
                  ((bx - 0.292, by - 0.2), (bx + 0.292, by - 0.192)), ((bx - 0.292, by + 0.192), (bx + 0.292, by + 0.2))):
    box(r, (*low, Z + 0.008), (*high, Z + 0.22), 'ar_copper', faces=SHEET)
ring = [(bx - 0.3, by + 0.52, Z + 0.01), (bx + 0.3, by + 0.52, Z + 0.01), (bx + 0.3, by + 0.21, Z + 0.23), (bx - 0.3, by + 0.21, Z + 0.23)]
face(r, ring, (0, 0.6, 0.8), 'ar_copper', fit=True, light=1.1)
face(r, ring, (0, -0.6, -0.8), 'ar_copper', fit=True)
# A tie-dyed shirt, folded, half over the edge of the box.
box(r, (CX + 0.12, CY - 0.1, Z), (CX + 0.50, CY + 0.30, Z + 0.05), 'ar_dye', tile=0.42)
lay(r, CX - 0.3, CY + 0.15, Z + 0.004, 0.30, 0.20, 'ar_envelope', -0.25)
for k in range(5):  # a bundle of letters with a string
    box(r, (CX - 0.45 + 0.004 * k, CY - 0.28, Z + 0.012 * k), (CX - 0.21 + 0.004 * k, CY - 0.11, Z + 0.012 * k + 0.009), 'ar_white', (232, 218, 186))
box(r, (CX - 0.34, CY - 0.282, Z), (CX - 0.32, CY - 0.108, Z + 0.062), 'ar_cloth', (240, 90, 90))
lay(r, CX + 0.22, CY - 0.45, Z + 0.004, 0.34, 0.46, 'csnewspaper', 0.12)
lay(r, CX - 0.25, CY - 0.62, Z + 0.006, 0.30, 0.22, 'ar_photo', -0.15)
lay(r, CX - 0.27, CY - 0.88, Z + 0.006, 0.26, 0.20, 'ar_photo', 0.2, colour=(230, 215, 190))
# The goat bell: four flat sides that widen downwards, a loop on top, a clapper showing at the mouth and a strap.
gx, gy = CX - 0.07, CY - 0.38
low = [(gx - 0.065, gy - 0.045, Z), (gx + 0.065, gy - 0.045, Z), (gx + 0.065, gy + 0.045, Z), (gx - 0.065, gy + 0.045, Z)]
top = [(gx - 0.04, gy - 0.028, Z + 0.13), (gx + 0.04, gy - 0.028, Z + 0.13), (gx + 0.04, gy + 0.028, Z + 0.13),
       (gx - 0.04, gy + 0.028, Z + 0.13)]
for k, normal in enumerate(((0, -1, 0.14), (1, 0, 0.19), (0, 1, 0.14), (-1, 0, 0.19))):
    face(r, [low[k], low[(k + 1) % 4], top[(k + 1) % 4], top[k]], normal, 'ar_brass', (150, 126, 100))
face(r, top, (0, 0, 1), 'ar_brass', (170, 146, 116))
for x0, z0, x1, z1 in ((-0.025, 0.13, -0.025, 0.16), (-0.025, 0.16, 0.025, 0.16), (0.025, 0.16, 0.025, 0.13)):
    rod(r, (gx + x0, gy, Z + z0), (gx + x1, gy, Z + z1), 0.008, 'ar_brass', (120, 110, 100), sides=6)
box(r, (gx - 0.02, gy - 0.056, Z), (gx + 0.02, gy - 0.044, Z + 0.028), 'ar_hole', skip='z')
box(r, (gx + 0.03, gy - 0.02, Z), (gx + 0.19, gy + 0.02, Z + 0.008), 'ar_leather', skip='z')
# A tambourine, a reel of tape, a wooden flute, sandals and a badge.
for k in range(14):
    a, b = 2 * math.pi * k / 14, 2 * math.pi * (k + 1) / 14
    rod(r, (CX + 0.28 + 0.14 * math.cos(a), CY - 0.92 + 0.14 * math.sin(a), Z + 0.028),
        (CX + 0.28 + 0.14 * math.cos(b), CY - 0.92 + 0.14 * math.sin(b), Z + 0.028), 0.022, WOODEN, (220, 180, 130), sides=6, caps=False)
    if k % 3 == 0:
        rod(r, (CX + 0.28 + 0.14 * math.cos(a), CY - 0.92 + 0.14 * math.sin(a), Z + 0.05),
            (CX + 0.28 + 0.14 * math.cos(a), CY - 0.92 + 0.14 * math.sin(a), Z + 0.058), 0.033, 'ar_brass', sides=8)
lay(r, CX + 0.28, CY - 0.92, Z + 0.02, 0.24, 0.24, 'ar_white', colour=(226, 210, 176))
rod(r, (CX - 0.3, CY - 1.12, Z), (CX - 0.3, CY - 1.12, Z + 0.025), 0.11, 'ar_white', (70, 62, 60), sides=14)
rod(r, (CX - 0.3, CY - 1.12, Z + 0.025), (CX - 0.3, CY - 1.12, Z + 0.032), 0.04, 'ar_brass', (190, 190, 195), sides=8)
rod(r, (CX + 0.03, CY - 1.15, Z + 0.016), (CX + 0.47, CY - 1.18, Z + 0.016), 0.016, WOODEN, (232, 190, 130), sides=8)
for x in (CX + 0.26, CX + 0.42):
    box(r, (x - 0.055, CY + 0.95, Z), (x + 0.055, CY + 1.2, Z + 0.022), 'ar_leather')
    for dy in (1.0, 1.1):
        box(r, (x - 0.058, CY + dy, Z + 0.022), (x + 0.058, CY + dy + 0.025, Z + 0.055), 'ar_leather', (190, 160, 140), skip='z')
rod(r, (CX + 0.02, CY + 0.02, Z), (CX + 0.02, CY + 0.02, Z + 0.012), 0.05, 'ar_brass', sides=14, caps=False)
lay(r, CX + 0.02, CY + 0.02, Z + 0.014, 0.075, 0.075, 'ar_badge')
# The printed card, on a stand at each long side.
for x, n in ((CX + 0.60, 1), (CX - 0.60, -1)):
    ring = [(x, CY - 0.25 * n, Z), (x, CY + 0.25 * n, Z), (x - 0.09 * n, CY + 0.25 * n, Z + 0.23), (x - 0.09 * n, CY - 0.25 * n, Z + 0.23)]
    face(r, ring, (n, 0, 0.39), 'ar_card', fit=True, light=1.15)
    face(r, ring, (-n, 0, -0.39), WOODEN, DARK)

# The box for the next capsule, on its own small table.
NX, NY = -2721.9, 121.3
box(r, (NX - 0.45, NY - 0.35, 0.72), (NX + 0.45, NY + 0.35, 0.76), WOODEN, (206, 168, 130))
legs(r, NX - 0.45, NY - 0.35, NX + 0.45, NY + 0.35, 0.72)
block(r, (NX - 0.45, NY - 0.35, 0), (NX + 0.45, NY + 0.35, 1.1))
box(r, (NX - 0.35, NY - 0.12, 0.76), (NX + 0.02, NY + 0.18, 1.10), WOODEN, (232, 190, 146),
    faces={'y': dict(texture='ar_future', colour=(255, 255, 255), fit=True)})
box(r, (NX - 0.25, NY - 0.02, 1.101), (NX - 0.08, NY + 0.07, 1.103), 'ar_white', (20, 16, 12), skip='z')
for k in range(3):
    lay(r, NX + 0.24, NY, 0.763 + 0.003 * k, 0.21, 0.28, 'ar_white', 0.05 * k - 0.05)
rod(r, (NX + 0.12, NY - 0.2, 0.772), (NX + 0.30, NY - 0.16, 0.772), 0.006, 'ar_brass', (230, 180, 60), sides=6)

# The banner of 1967 and the note about the letter, on the wall that faces the reading room from the north.
ring = [(-2719.9, MID - 0.03, 3.38), (-2717.0, MID - 0.03, 3.38), (-2717.0, MID - 0.03, 3.98), (-2719.9, MID - 0.03, 3.98)]
face(r, ring, (0, -1, 0), 'ar_banner', fit=True, light=1.12)
ring = [(-2720.95, MID - 0.015, 1.3), (-2720.5, MID - 0.015, 1.3), (-2720.5, MID - 0.015, 1.75), (-2720.95, MID - 0.015, 1.75)]
face(r, ring, (0, -1, 0), 'ar_unclaimed', fit=True, light=1.1)
r.make()

sets.picture(p, L(-2717.6, SOUTH, 0), 90, image=photo_front, name='ar_lib_photo1', width=0.9, height=0.68, z=1.75, mount=0.04, seed=3)
sets.picture(p, L(-2721.2, SOUTH, 0), 90, image=photo_street, name='ar_lib_photo2', width=0.9, height=0.68, z=2.65, mount=0.04, seed=4)
sets.picture(p, L(WEST, 128.15, 0), 0, image=photo_front, name='ar_lib_photo3', width=1.5, height=1.0, z=2.95, mount=0.05, seed=6)
folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'OceanFlatsLibrary')
saved = os.path.join(folder, 'photo_houses.png')
if not os.path.exists(saved):
    pictures.photo((-2702, 127, 9), (-2660, 150, 7), (512, 384), 200, 55).save(saved)
sets.picture(p, L(LOBBY_EAST, 129.23, 0), 180, image=Image.open(saved).convert('RGB'), name='ar_lib_photo4', width=1.1, height=0.8,
             z=2.1, mount=0.05, seed=7)
sets.picture(p, L(-2719.3, SOUTH, 0), 90, image=pictures.state_map((-2900, -400), (-2200, 300), (512, 512)), name='ar_lib_map',
             width=1.3, height=1.3, z=1.9, seed=5)

# Chairs of the game. Their front is at -x of the model (2120) and at +y (2309).
room = sets.Set(p, 'seats', L(0, 0, 0), -90, 3)


def put(number, x, y, look, front):
    """A chair of the game with the middle of its footprint at (x, y), that looks in the direction `look` in degrees."""
    u, v, _ = L(x, y)
    spin = (look - front) % 360
    thing = room.game(number, u - room.at[0], v - room.at[1], spin=spin - 0)
    room.solid_game(thing, u - room.at[0], v - room.at[1], 0.9)
    return thing


def chair(x, y, look):
    u, v, _ = L(x, y)
    thing = room.game(2120, -(v - room.at[1]) * 0 + (u - room.at[0]), v - room.at[1], spin=(look - 180) % 360)
    room.solid_game(thing, u - room.at[0], v - room.at[1], 0.9)


for y in (115.45, 119.75):
    for dy in (-0.55, 0.55):
        chair(TX + 0.78, y + dy, 180)
        chair(TX - 0.78, y + dy, 0)
office = room.game(2309, *(np.array(L(-2725.3, 128.05))[:2] - room.at[:2]), spin=(0 - 90) % 360)
room.solid_game(office, *(np.array(L(-2725.3, 128.05))[:2] - room.at[:2]), 0.9)
armchair = room.game(1767, *(np.array(L(-2726.2, 131.4))[:2] - room.at[:2]), spin=90)
room.solid_game(armchair, *(np.array(L(-2726.2, 131.4))[:2] - room.at[:2]), 0.9)
NOOK = (-2721.15, 114.15)
nook = room.game(1767, *(np.array(L(*NOOK))[:2] - room.at[:2]), spin=180)
room.solid_game(nook, *(np.array(L(*NOOK))[:2] - room.at[:2]), 0.9)
room.mesh.make()

sets.ceiling_lamps(p, L(-2721.8, 117.9), 270, CEILING, rows=2, columns=3, spacing=(3.6, 4.6), style='shade', colour=(255, 236, 196),
                   seed=8)
sets.ceiling_lamps(p, L(-2724.3, 127.6), 270, CEILING, rows=2, columns=1, spacing=(3.0, 4.0), style='shade', colour=(255, 236, 196),
                   seed=9)

# ---------------------------------------------------------------------------------------------------- the doors and the sign
for y in DOORWAYS:
    p.door('portal', L(-2721.485, y - 0.475), 90)

sign = sets.Mesh(sets.Set(p, 'sign', (0, 0, 0), -90, 9))
ring = [(-2715.86, 118.3, -1.45), (-2715.86, 122.5, -1.45), (-2715.86, 122.5, -0.40), (-2715.86, 118.3, -0.40)]
face(sign, ring, (1, 0, 0), 'ar_sign', fit=True, light=1.1)
for low, high in (((-2715.91, 118.24, -1.51), (-2715.85, 122.56, -1.45)), ((-2715.91, 118.24, -0.40), (-2715.85, 122.56, -0.34)),
                  ((-2715.91, 118.24, -1.45), (-2715.85, 118.3, -0.40)), ((-2715.91, 122.5, -1.45), (-2715.85, 122.56, -0.40))):
    box(sign, low, high, 'ar_brass', skip='x')
part = sign.part()
outside = p.wall_sign([part], (0, 0, 0), name='ar_libsign')

# An occluder of the game stands inside this long building and would hide parts of the room.
p.map_lines.append('NoOccluder=-2725.72, 117.73, -19.6292')

# ---------------------------------------------------------------------------------------------------- the zone and the people
def point(x, y, z=0.0):
    return '%.2f,%.2f,%.2f' % tuple(W(x, y, z))


p.ini = '''[Indoor.OceanFlatsLibrary]
Box=%s, %s
Box2=%s, %s
Out1=%s
Out2=%s
NameText=Ocean Flats Public Library
Sky=4
Windows=1
''' % (point(WEST, SOUTH, -0.3), point(EAST, MID, CEILING), point(WEST, MID, -0.3), point(LOBBY_EAST, NORTH, CEILING),
       point(-2721.2, 123.2, -0.3), point(-2714.0, 132.4, 4.0))

SIDEWALK = -2.75      # the pavement at the foot of the steps, under our floor
h = life.Home(p)


def walkpoint(name, x, y, z=0.0):
    h.point(name, *L(x, y, z))


walkpoint('street', -2714.3, 127.66, SIDEWALK)
walkpoint('porch', -2720.2, 127.66)
walkpoint('hall', -2723.4, 127.66)
walkpoint('middle', -2723.2, 122.3)
walkpoint('desk south', -2723.4, 125.6)
walkpoint('desk corner', -2725.7, 125.9)
walkpoint('behind desk', -2725.9, 128.9)
walkpoint('chair north', -2723.6, 130.6)
walkpoint('armchair', -2725.0, 131.35)
walkpoint('table', -2720.4, 122.0)
walkpoint('aisle', -2720.3, 117.9)
walkpoint('nook', -2721.15, 116.0)
walkpoint('south aisle', -2720.3, 116.0)
h.link('street', 'porch', 'hall', 'middle', 'table', 'aisle', 'south aisle', 'nook')
h.link('hall', 'desk south', 'desk corner', 'behind desk')
h.link('hall', 'chair north', 'armchair')
h.spot('desk', 'behind desk', L(-2725.3, 128.9)[:2], (1, 0), 'stand', L(0, 0)[2])
h.spot('shelving', 'middle', L(-2724.65, 122.0)[:2], (0, -1), 'stand', L(0, 0)[2])
h.spot('catalogue', 'middle', L(-2726.25, 124.0)[:2], (-1, 0), 'wash', L(0, 0)[2])
h.spot('capsule', 'aisle', L(-2721.05, 117.6)[:2], (-1, 0), 'look', L(0, 0)[2])
h.spot('armchair', 'armchair', L(-2726.2, 131.4)[:2], (1, 0), 'lounge', L(0, 0)[2], up=-0.05)
h.spot('nook', 'nook', L(*NOOK)[:2], (0, 1), 'lounge', L(0, 0)[2], up=-0.05)
h.away_during('DRIV2', 'STEAL1', 'TAXIODD', 'SYN2')     # they have points near the pavement before the steps
h.away(*L(-2714.3, 148.0, SIDEWALK))
h.away(*L(-2714.3, 106.0, SIDEWALK))
h.person(88, 'woman', {9: 'desk', 12: ('shelving', 'catalogue'), 13: 'desk', 18: 'out'})
h.person(72, 'man', {10: 'capsule', 11: 'armchair', 14: 'capsule', 16: 'armchair', 18: 'out'})
h.person(54, 'woman', {14: 'nook', 16: 'capsule', 17: 'out'})

p.street = W(-2712.5, 127.66, SIDEWALK + 0.2)
p.explain('window: ws_fancywindaes2', 'the painted windows that stay are those of the upper floor and of the parts of the building that we do not open')
for y in DOORWAYS:
    p.opening(L(LOBBY_EAST - 0.01, y + DOOR[0], DOOR[2]), L(-2721.40, y + DOOR[1], DOOR[3]), axis=0)
GOALS = {'inside the middle door': (-2722.8, 127.66), 'inside the south door': (-2722.8, 124.6),
         'inside the north door': (-2722.8, 130.8), 'before the desk': (-2723.6, 128.0), 'behind the desk': (-2725.8, 127.0),
         'at the armchair': (-2725.1, 131.3), 'at the card catalogue': (-2725.8, 124.0), 'at the capsule': (-2721.0, 117.9),
         'behind the capsule': (-2723.3, 118.5), 'between the stacks': (-2724.6, 116.4), 'by the west shelves': (-2726.1, 119.0),
         'at the south table': (-2719.6, 114.2), 'by the windows': (-2717.0, 117.6), 'at the map': (-2719.3, 114.3),
         'at the letters box': (-2721.9, 120.4)}
p.goals = {n: W(x, y, 0.2) for n, (x, y) in GOALS.items()}
EYES = [W(x, y, 1.65) for x, y in ((-2723.0, 127.6), (-2723.0, 124.3), (-2722.8, 131.0), (-2725.6, 128.0),
                                  (-2723.2, 122.3), (-2720.5, 118.0), (-2717.1, 117.6), (-2724.6, 114.2), (-2724.6, 118.9),
                                  (-2726.0, 121.3), (-2720.0, 114.0), (-2718.0, 122.0), (-2724.0, 130.0))]


def look(eye, target, size=(800, 500), fov=80, **kw):
    return scene.picture(p.things(), W(*eye), W(*target), size, fov, **kw)


def plan_view(size, height=26.0, z=2.3, **kw):
    return scene.picture(p.things(), W(-2721.8, 122.6, height), W(-2721.8, 122.65, 0.0), size, 46, cut=FLOOR_Z + z, **kw)


def write(image, name):
    path = os.path.join(p.save(), name)
    image.save(path + '.new.png')
    os.replace(path + '.new.png', path)


def progress():
    out = Image.new('RGB', (1600, 900), (20, 20, 20))
    out.paste(look((-2717.3, 121.9, 2.5), (-2724.5, 115.5, 0.5), (800, 450), 84), (0, 0))
    out.paste(look((-2722.1, 124.2, 2.2), (-2725.6, 130.6, 0.7), (800, 450), 90), (800, 0))
    out.paste(look((-2703.0, 124.5, 0.0), (-2721.0, 126.5, 0.6), (533, 450), 68), (0, 450))
    out.paste(plan_view((533, 450)), (533, 450))
    out.paste(look((-2720.3, 116.3, 2.0), (-2722.5, 118.2, 0.75), (534, 450), 70), (1066, 450))
    write(out, 'progress.png')


VIEWS = {
    'out_front': ((-2702.0, 127.7, -1.0), (-2721.4, 127.7, 1.0), 65), 'out_left': ((-2708.0, 110.0, -1.0), (-2718.0, 124.0, 0.5), 70),
    'out_porch': ((-2718.0, 126.0, 1.6), (-2721.6, 129.0, 1.2), 80), 'out_window': ((-2712.0, 116.0, 0.0), (-2718.0, 117.5, 2.2), 70),
    'door_in': ((-2723.6, 127.9, 1.65), (-2721.4, 127.3, 1.1), 80), 'hall': ((-2722.1, 123.0, 2.0), (-2725.8, 130.0, 0.8), 85),
    'desk': ((-2722.4, 127.0, 1.7), (-2725.5, 128.4, 0.8), 75), 'librarian': ((-2726.4, 126.9, 1.8), (-2724.2, 129.0, 0.6), 85),
    'north': ((-2723.6, 128.4, 1.7), (-2723.0, 132.2, 0.5), 75), 'corner': ((-2723.4, 130.0, 1.7), (-2726.8, 131.6, 0.5), 80),
    'catalogue': ((-2723.3, 122.6, 1.7), (-2726.8, 124.4, 0.7), 75), 'room_south': ((-2721.9, 122.2, 2.1), (-2721.0, 114.5, 0.5), 85),
    'room_north': ((-2720.5, 114.6, 1.9), (-2721.0, 122.7, 1.3), 85), 'tables': ((-2720.6, 122.2, 2.0), (-2717.6, 115.5, 0.7), 80),
    'capsule': ((-2720.6, 117.9, 1.8), (-2722.4, 117.9, 0.7), 80), 'capsule_w': ((-2723.9, 116.9, 1.8), (-2722.0, 118.1, 0.7), 75),
    'letters': ((-2721.8, 119.8, 1.6), (-2721.9, 121.6, 0.8), 70), 'stacks': ((-2721.6, 116.0, 1.7), (-2725.8, 117.6, 0.9), 80),
    'aisle': ((-2726.2, 121.8, 1.7), (-2726.0, 114.0, 0.9), 75), 'windows': ((-2723.0, 117.5, 1.7), (-2716.5, 117.5, 1.7), 80),
}


def sheet():
    for name, (eye, target, fov) in VIEWS.items():
        look(eye, target, (1600, 1000), fov).save(os.path.join(p.save(), 'view_%s.png' % name))
    write(plan_view((1600, 1400)), 'views_plan.png')
    write(scene.picture(p.things(), W(TX, 117.6, 7.0), W(TX, 117.601, 0.0), (1600, 1400), 55, cut=FLOOR_Z + 2.0), 'top_tables.png')
    write(scene.picture(p.things(), W(-2724.8, 128.7, 7.0), W(-2724.8, 128.701, 0.0), (1600, 1400), 55, cut=FLOOR_Z + 2.0), 'top_hall.png')
    write(scene.picture(p.things(), W(CX, CY, 3.3), W(CX, CY + 0.001, 0.0), (1600, 1400), 55, cut=FLOOR_Z + 2.0), 'top_capsule.png')
    write(plan_view((1600, 1400), collision=True), 'views_collision.png')


if __name__ == '__main__':
    for thing in p.things():     # txd fails when two threads unpack the same new texture
        for part_ in thing.parts:
            for material in part_.materials:
                if material['texture']:
                    txd.image(thing.archive, material['texture'])
    progress()
    if '--quick' not in sys.argv:
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
    print('numbers used:', p.used)
    if '--views' in sys.argv:
        sheet()
    p.save()
