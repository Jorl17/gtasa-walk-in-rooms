"""The white wedding chapel with the purple roof in Las Venturas (model wddngchpl01_lvs), a quick wedding by day and night.

The west wing is the front office: the desk with the price list, the rail of rented dresses and jackets, the plastic
flowers. The wing to the east holds the chapel: pews, the altar under neon hearts, the electric organ. The south end is the
photo corner with a painted sunset, the table with the cake, and the way out to the cars. The building is not turned, so
its frame is the world moved to its origin: +y is north, -x the street."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

import col
import cut
import scene
import sets
from place import Place

p = Place('WeddingChapelLV', 'wddngchpl01_lvs', (2448, 1292), 19120)
B = p.building


def local(x, y, z):
    return p.world((x, y, z))[0]


# ---- the measures, in the frame of the building
F = -6.42                       # floor; the pavement is at -6.70, the steps of the three doors at -6.50 and -6.33
H = 2.90                        # ceiling over the floor, under the lowest eave of the roof
TOP = F + H
WEST, SOUTH, NORTH = -7.95, -6.73, 7.11      # inner faces of the outer walls, in the planes of the painted doors
NAVE_W, NAVE_E = -0.17, 6.96
WING_S, WING_N = -2.15, 5.56                 # the two side wings
BAY_S, BAY_N = -1.42, 4.84                   # the outer part of the west wing
STEP_X = -5.36
EAST = 8.38
# The openings through the walls of the building.
W_DOOR = (0.945, 2.38)          # y; a 'front' door of 1.5 x 2.5 m stands in it
N_DOOR = (2.63, 4.06)           # x
DOOR_TOP = F + 2.47
S_DOOR = (0.15, 2.45)           # x; the double door, both leaves held open
S_TOP = -4.34
SILL, HEAD = -5.37, -3.66
W_WINDOWS = ((-0.98, 0.27), (3.09, 4.34))    # y
N_WINDOWS = ((0.41, 1.80), (4.93, 6.31))     # x
AISLE = 1.72                    # y of the middle of the aisle, under the ridge of the east roof


# ---------------------------------------------------------------------------------------------------- textures of our own
def grain(im, amount, seed=1):
    rng = np.random.default_rng(seed)
    a = np.asarray(im.convert('RGB'), float) + rng.normal(0, amount, (im.size[1], im.size[0], 1))
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def font(size, name='arialbd'):
    return ImageFont.truetype(name + '.ttf', size)


def centred(d, width, y, text, f, fill, shadow=None):
    w = d.textlength(text, font=f)
    assert w <= width * 0.9, 'too wide: ' + text
    if shadow:
        d.text(((width - w) / 2 + 2, y + 2), text, font=f, fill=shadow)
    d.text(((width - w) / 2, y), text, font=f, fill=fill)


def wallpaper():
    """Pink paper with a narrow satin stripe and small white hearts."""
    im = Image.new('RGB', (256, 256), (232, 172, 188))
    d = ImageDraw.Draw(im)
    for x in range(0, 256, 64):
        d.rectangle((x, 0, x + 22, 255), fill=(238, 188, 202))
        d.line((x + 27, 0, x + 27, 255), fill=(214, 148, 166), width=2)

    def heart(cx, cy, s):
        pts = []
        for k in range(40):
            t = k / 40 * 2 * math.pi
            pts.append((cx + s * 16 * math.sin(t) ** 3 / 16, cy - s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16))
        d.polygon(pts, fill=(246, 214, 222))
    for i, x in enumerate(range(44, 256, 64)):
        for y in range(16 + 32 * (i % 2), 256, 64):
            heart(x, y, 7)
    return grain(im, 3)


def checker():
    im = Image.new('RGB', (128, 128), (236, 230, 222))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 63, 63), fill=(190, 110, 130))
    d.rectangle((64, 64, 127, 127), fill=(190, 110, 130))
    return grain(im, 6, 2)


def price_list():
    im = grain(Image.new('RGB', (512, 384), (248, 240, 222)), 3, 3)
    d = ImageDraw.Draw(im)
    purple, ink = (98, 52, 112), (40, 28, 40)
    d.rectangle((6, 6, 505, 377), outline=(176, 138, 60), width=7)
    d.rectangle((18, 18, 493, 365), outline=(176, 138, 60), width=2)
    centred(d, 512, 26, 'Our Weddings', font(48, 'timesbi'), purple)
    for y, name, price, what in ((98, 'THE SWEETHEART', '$29', 'vows, license, one witness'),
                                 (178, 'THE ROMANCE', '$79', 'organ, flowers, three photos'),
                                 (258, 'THE UNFORGETTABLE', '$199', 'all that, cake, champagne and video')):
        d.text((38, y), name, font=font(29, 'timesbd'), fill=ink)
        d.text((474 - d.textlength(price, font=font(33, 'timesbd')), y - 3), price, font=font(33, 'timesbd'), fill=(160, 40, 60))
        assert d.textlength(name, font=font(29, 'timesbd')) < 360
        d.text((38, y + 34), what, font=font(23, 'timesi'), fill=ink)
    centred(d, 512, 332, 'Dress $15  -  Jacket $10', font(23, 'timesbd'), purple)
    return im


def card(lines, size=(256, 128), ground=(250, 246, 232), edge=(160, 60, 90)):
    im = grain(Image.new('RGB', size, ground), 3, 5)
    d = ImageDraw.Draw(im)
    d.rectangle((3, 3, size[0] - 4, size[1] - 4), outline=edge, width=4)
    for text, y, points, name, fill in lines:
        centred(d, size[0], y, text, font(points, name), fill)
    return im


def sunset():
    """A backdrop as a sign painter makes it: Mount Chiliad seen across the county, against an evening sky."""
    w, h = 768, 512
    eye, target = (-2900.0, -900.0, 60.0), (-2320.0, -1630.0, 260.0)
    things = [t for t in scene.around(-2400, -1500, 1500, lod=True) if t.parts]
    colour, depth = scene.view(things, eye, target, (w, h), 62)
    land = depth < 1e8
    rows = np.arange(h)[:, None]
    stops = np.array([0, 0.3, 0.55, 0.72, 1.0]) * h
    sky = np.stack([np.interp(rows[:, 0], stops, c) for c in zip((72, 40, 110), (170, 66, 130), (240, 110, 100), (255, 190, 90), (190, 80, 90))], 1)
    out = np.repeat(sky[:, None, :], w, 1)
    lum = np.clip(colour @ (0.3, 0.6, 0.1), 0, 255)[..., None] / 255
    out = np.where(land[..., None], (38, 18, 58) + lum * np.array((150, 80, 110)), out)
    # The sea in the foreground, with the light of the sun on it.
    sea = int(h * 0.76)
    out[sea:] = np.stack([np.interp(np.arange(h - sea), (0, h - sea), c) for c in zip((200, 90, 100), (50, 24, 80))], 1)[:, None, :]
    im = Image.fromarray(out.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    cx, cy = int(w * 0.74), int(h * 0.52)
    glow = Image.new('L', (w, h), 0)
    ImageDraw.Draw(glow).ellipse((cx - 74, cy - 74, cx + 74, cy + 74), fill=150)
    im = Image.composite(Image.new('RGB', (w, h), (255, 214, 130)), im, glow.filter(ImageFilter.GaussianBlur(22)))
    d = ImageDraw.Draw(im)
    d.ellipse((cx - 36, cy - 36, cx + 36, cy + 36), fill=(255, 238, 176))
    rng = random.Random(8)
    for _ in range(150):  # brush strokes on the water
        y = rng.randint(sea + 4, h - 6)
        spread = 24 + (y - sea) * 0.9
        x = cx + rng.uniform(-spread, spread)
        d.line((x - rng.uniform(5, 22), y, x + rng.uniform(5, 22), y), fill=(255, 190 + rng.randint(-20, 30), 110), width=3)
    im = im.filter(ImageFilter.ModeFilter(5)).filter(ImageFilter.SMOOTH)
    return grain(im, 5, 9).resize((512, 512), Image.LANCZOS)


def keys():
    im = Image.new('RGB', (256, 32), (236, 230, 214))
    d = ImageDraw.Draw(im)
    for i in range(29):
        x = i * 256 / 28
        d.line((x, 0, x, 31), fill=(90, 80, 66))
        if i % 7 not in (2, 6) and i < 27:
            d.rectangle((x + 6, 0, x + 12, 19), fill=(24, 20, 18))
    return im


p.texture('ar_paper', wallpaper(), plain=True)
p.texture('ar_check', checker(), plain=True)
p.texture('ar_white', grain(Image.new('RGB', (64, 64), (240, 236, 230)), 4), plain=True)
p.texture('ar_gold', grain(Image.new('RGB', (64, 64), (210, 172, 80)), 18, 7), plain=True)
folds = np.linspace(0, 6 * math.pi, 64)
p.texture('ar_cloth', grain(Image.fromarray(np.repeat((224 + 22 * np.sin(folds))[None, :], 64, 0).astype(np.uint8)), 4, 11), plain=True)
p.texture('ar_prices', price_list().resize((512, 512), Image.LANCZOS))
p.texture('ar_rent', card([('WEDDING WEAR', 26, 27, 'timesbd', (98, 52, 112)), ('for rent', 62, 26, 'timesbi', (160, 40, 60))]))
p.texture('ar_refund', card([('No refunds', 22, 33, 'segoepr', (28, 36, 100)), ("after 'I do'", 66, 30, 'segoepr', (28, 36, 100))],
                            ground=(252, 240, 160), edge=(230, 214, 130)))
p.texture('ar_photo', card([('PHOTO MEMORIES', 24, 24, 'timesbd', (98, 52, 112)), ('3 pictures  $5', 66, 28, 'timesbi', (160, 40, 60))]))
p.texture('ar_wait', card([('PLEASE, NO RICE', 26, 24, 'arialbd', (60, 30, 50)), ('confetti at the desk  $1', 70, 19, 'arial', (60, 30, 50))]))
p.texture('ar_sunset', sunset(), plain=True)
p.texture('ar_keys', keys(), plain=True)
p.texture('ar_vegdoor', like=('wddngchpl', 'vegdoor1_int'))

# ---------------------------------------------------------------------------------------------------- the building
# The painted doors and the painted glass go, and everything that stands inside our rooms.
INSIDE = [((-5.45, -2.2), (0.0, 5.62)), ((-8.0, -1.45), (-5.3, 4.89)), ((-0.2, -6.73), (6.98, 7.13)), ((6.9, -2.2), (8.45, 5.62))]
BOXES = [((x0, y0, F - 0.6), (x1, y1, TOP + 0.02)) for (x0, y0), (x1, y1) in INSIDE]
W_HOLE = ((-8.2, W_DOOR[0], F), (-7.9, W_DOOR[1], DOOR_TOP))
N_HOLE = ((N_DOOR[0], 7.05, F), (N_DOOR[1], 7.35, DOOR_TOP))
S_HOLE = ((S_DOOR[0], -7.12, -6.325), (S_DOOR[1], -6.70, S_TOP))   # the top of the step stays
WINDOW_HOLES = [((-8.2, a, SILL), (-7.9, b, HEAD)) for a, b in W_WINDOWS] + [((a, 7.05, SILL), (b, 7.35, HEAD)) for a, b in N_WINDOWS]
parts = []
for q in B.parts:
    q = q.keep([i for i in range(len(q.t)) if q.texture(i) not in ('vegdoor1_int', 'sw_wind07')])
    for low, high in BOXES + [W_HOLE, N_HOLE, S_HOLE] + WINDOW_HOLES:
        q = cut.part(q, low, high)
    parts.append(q)
solid = B.collision
for low, high in [((a[0], a[1], F - 0.02), b) for a, b in BOXES] + [W_HOLE, N_HOLE, S_HOLE] + WINDOW_HOLES:
    solid = cut.collision(solid, low, high)

# ---------------------------------------------------------------------------------------------------- the shell
base = sets.Set(p, 'shell', (0, 0, 0), -90, 1)   # facing -90: the frame of the set is the frame of the building
g = sets.Mesh(base)
CARPET = 'mp_motel_carpet1'
for name in (CARPET,):
    base.texture(name)
PINK = (255, 255, 255)
WHITE = (255, 255, 255)
GILT = 'ar_gold'


def rects(u0, u1, v0, v1, holes):
    us = sorted({u0, u1, *(min(max(q, u0), u1) for h in holes for q in h[:2])})
    vs = sorted({v0, v1, *(min(max(q, v0), v1) for h in holes for q in h[2:])})
    for a, b in zip(us, us[1:]):
        for c, d in zip(vs, vs[1:]):
            if not any(h[0] < (a + b) / 2 < h[1] and h[2] < (c + d) / 2 < h[3] for h in holes):
                yield a, b, c, d


def wall(axis, at, facing, u0, u1, holes=(), deep=0.1, z1=TOP):
    """An upright wall at `at` along `axis`, seen towards `facing`: paper above a white wainscot with a gilt rail, solid behind."""
    q = lambda d, u, z: (d, u, z) if axis == 0 else (u, d, z)
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    for z0, top, texture, colour, tile in ((F, F + 0.9, 'ar_white', (240, 232, 228), 1.0), (F + 0.9, z1, 'ar_paper', WHITE, 1.3)):
        for a, b, c, d in rects(u0, u1, z0, top, holes):
            g.face([q(at, a, c), q(at, b, c), q(at, b, d), q(at, a, d)], normal, texture, colour, tile)
    for a, b, c, d in rects(u0, u1, F, z1, holes):
        lo, hi = sorted((at, at - facing * deep))
        g.solid((lo, a, c), (hi, b, d)) if axis == 0 else g.solid((a, lo, c), (b, hi, d))
    for z0, top, thick, texture in ((F + 0.9, F + 0.945, 0.022, GILT), (F, F + 0.1, 0.016, 'ar_white'), (z1 - 0.07, z1, 0.03, GILT)):
        for a, b, c, d in rects(u0, u1, z0, top, holes):
            lo, hi = sorted((at, at + facing * thick))
            low, high = ((lo, a, c), (hi, b, d)) if axis == 0 else ((a, lo, c), (b, hi, d))
            g.box(low, high, texture, (225, 215, 210), skip=('x' if facing > 0 else 'X') if axis == 0 else ('y' if facing > 0 else 'Y'))


def window_hole(a, b):
    return (a, b, SILL, HEAD)


# The outer walls, around the cross of the floor.
wall(0, WEST, 1, BAY_S, BAY_N, holes=[window_hole(*w) for w in W_WINDOWS] + [(*W_DOOR, F, DOOR_TOP)], deep=0.19)
wall(1, BAY_S, 1, WEST, STEP_X)
wall(1, BAY_N, -1, WEST, STEP_X)
wall(0, STEP_X, 1, WING_S, BAY_S)
wall(0, STEP_X, 1, BAY_N, WING_N)
wall(1, WING_S, 1, STEP_X, NAVE_W)
wall(1, WING_N, -1, STEP_X, NAVE_W)
wall(0, NAVE_W, 1, WING_N, NORTH)
wall(1, NORTH, -1, NAVE_W, NAVE_E, holes=[window_hole(*w) for w in N_WINDOWS] + [(*N_DOOR, F, DOOR_TOP)], deep=0.18)
wall(0, NAVE_E, -1, WING_N, NORTH)
wall(1, WING_N, -1, NAVE_E, EAST)
wall(0, EAST, -1, WING_S, WING_N)
wall(1, WING_S, 1, NAVE_E, EAST)
wall(0, NAVE_E, -1, SOUTH, WING_S)
wall(1, SOUTH, 1, NAVE_W, NAVE_E, holes=[(*S_DOOR, F, S_TOP)], deep=0.3)
wall(0, NAVE_W, 1, SOUTH, WING_S)

# The two walls inside: between the office and the chapel, and between the chapel and the photo corner.
ARCH = (AISLE - 1.0, AISLE + 1.0)
ARCH_TOP = F + 2.45
PHOTO_DOOR = (0.45, 1.95)
PHOTO_TOP = F + 2.3
wall(0, NAVE_W, -1, WING_S, WING_N, holes=[(*ARCH, F, ARCH_TOP)], deep=0.0)
wall(0, NAVE_W + 0.12, 1, WING_S + 0.0, WING_N, holes=[(*ARCH, F, ARCH_TOP)], deep=0.0)
wall(1, WING_S - 0.12, -1, NAVE_W, NAVE_E, holes=[(*PHOTO_DOOR, F, PHOTO_TOP)], deep=0.0)
wall(1, WING_S, 1, NAVE_W + 0.12, NAVE_E, holes=[(*PHOTO_DOOR, F, PHOTO_TOP)], deep=0.0)
for low, high in (((NAVE_W, WING_S, F), (NAVE_W + 0.12, ARCH[0], TOP)), ((NAVE_W, ARCH[1], F), (NAVE_W + 0.12, WING_N, TOP)),
                  ((NAVE_W, ARCH[0], ARCH_TOP), (NAVE_W + 0.12, ARCH[1], TOP)),
                  ((NAVE_W, WING_S - 0.12, F), (PHOTO_DOOR[0], WING_S, TOP)), ((PHOTO_DOOR[1], WING_S - 0.12, F), (NAVE_E, WING_S, TOP)),
                  ((PHOTO_DOOR[0], WING_S - 0.12, PHOTO_TOP), (PHOTO_DOOR[1], WING_S, TOP))):
    g.solid(low, high)
g.face([(NAVE_W, WING_N, F), (NAVE_W + 0.12, WING_N, F), (NAVE_W + 0.12, WING_N, TOP), (NAVE_W, WING_N, TOP)], (0, 1, 0), 'ar_paper', WHITE, 1.3)
# The casings of the two doorways: the sides and the top, with a gilt frame.
for y, n in ((ARCH[0], 1), (ARCH[1], -1)):
    g.face([(NAVE_W, y, F), (NAVE_W + 0.12, y, F), (NAVE_W + 0.12, y, ARCH_TOP), (NAVE_W, y, ARCH_TOP)], (0, n, 0), 'ar_white')
g.face([(NAVE_W, ARCH[0], ARCH_TOP), (NAVE_W + 0.12, ARCH[0], ARCH_TOP), (NAVE_W + 0.12, ARCH[1], ARCH_TOP), (NAVE_W, ARCH[1], ARCH_TOP)],
       (0, 0, -1), 'ar_white')
for x, out in ((NAVE_W, -1), (NAVE_W + 0.12, 1)):
    lo, hi = sorted((x, x + out * 0.035))
    g.box((lo, ARCH[0] - 0.09, F), (hi, ARCH[0], ARCH_TOP + 0.09), GILT)
    g.box((lo, ARCH[1], F), (hi, ARCH[1] + 0.09, ARCH_TOP + 0.09), GILT)
    g.box((lo, ARCH[0], ARCH_TOP), (hi, ARCH[1], ARCH_TOP + 0.09), GILT)
for x, n in ((PHOTO_DOOR[0], 1), (PHOTO_DOOR[1], -1)):
    g.face([(x, WING_S - 0.12, F), (x, WING_S, F), (x, WING_S, PHOTO_TOP), (x, WING_S - 0.12, PHOTO_TOP)], (n, 0, 0), 'ar_white')
g.face([(PHOTO_DOOR[0], WING_S - 0.12, PHOTO_TOP), (PHOTO_DOOR[1], WING_S - 0.12, PHOTO_TOP), (PHOTO_DOOR[1], WING_S, PHOTO_TOP),
        (PHOTO_DOOR[0], WING_S, PHOTO_TOP)], (0, 0, -1), 'ar_white')


def flat(x0, x1, y0, y1, z, texture, colour=WHITE, tile=1.0, up=1):
    g.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, up), texture, colour, tile)


ROOMS = [(WEST, STEP_X, BAY_S, BAY_N), (STEP_X, NAVE_W, WING_S, WING_N), (NAVE_W, NAVE_E, SOUTH, WING_S - 0.12),
         (NAVE_W, NAVE_W + 0.12, WING_S, WING_N), (NAVE_W + 0.12, NAVE_E, WING_S - 0.12, WING_N), (NAVE_E, EAST, WING_S, WING_N),
         (NAVE_W, NAVE_E, WING_N, NORTH)]
# Floors: checked vinyl in the office, pink carpet in the chapel, a red runner on the aisle, grey-blue carpet for the photographs.
flat(WEST, STEP_X, BAY_S, BAY_N, F, 'ar_check', (240, 236, 232), 0.8)
flat(STEP_X, NAVE_W, WING_S, WING_N, F, 'ar_check', (240, 236, 232), 0.8)
flat(NAVE_W, NAVE_W + 0.12, ARCH[0], ARCH[1], F, CARPET, (215, 80, 90), 1.2)
RUNNER = (AISLE - 0.62, AISLE + 0.62)
for x0, x1, y0, y1 in ((NAVE_W + 0.12, 6.25, WING_S, RUNNER[0]), (NAVE_W + 0.12, 6.25, RUNNER[1], WING_N),
                       (6.25, EAST, WING_S, WING_N), (NAVE_W, NAVE_E, WING_N, NORTH)):
    flat(x0, x1, y0, y1, F, CARPET, (255, 176, 196), 1.6)
flat(NAVE_W + 0.12, 6.25, *RUNNER, F, CARPET, (215, 80, 90), 1.2)
flat(NAVE_W, NAVE_E, SOUTH, WING_S - 0.12, F, CARPET, (196, 188, 214), 1.6)
flat(*PHOTO_DOOR, WING_S - 0.12, WING_S, F, CARPET, (196, 188, 214), 1.6)
# The sills of the three doorways to the outside.
flat(-8.15, WEST, *W_DOOR, F, GILT, (190, 180, 170), 0.6)
flat(*N_DOOR, NORTH, 7.30, F, GILT, (190, 180, 170), 0.6)
for x0, x1, y0, y1 in ROOMS + [(-8.15, WEST, *W_DOOR), (*N_DOOR, NORTH, 7.3), (*S_DOOR, -7.06, SOUTH)]:
    g.solid((x0, y0, F - 0.25), (x1, y1, F))
    if (x1 - x0) > 1.0 and (y1 - y0) > 1.0:
        flat(x0, x1, y0, y1, TOP, 'ar_white', (236, 226, 226), 1.0, -1)
        g.collision.add_faces(np.array([(x0, y0, TOP), (x1, y0, TOP), (x1, y1, TOP), (x0, y1, TOP)], float), np.array([(0, 2, 1), (0, 3, 2)]), 0)
flat(NAVE_W, NAVE_W + 0.12, WING_S, WING_N, TOP, 'ar_white', (236, 226, 226), 1.0, -1)
# The floor is 8 cm lower than the step of the double door.
g.face([(S_DOOR[0], SOUTH, F), (S_DOOR[1], SOUTH, F), (S_DOOR[1], SOUTH, -6.34), (S_DOOR[0], SOUTH, -6.34)], (0, 1, 0), GILT, (190, 180, 170), 0.6)
# The doorways of the building are a little deeper than the walls: their sides and tops.
for x0, x1, y, facing in ((W_DOOR[0], W_DOOR[1], None, 0), (N_DOOR[0], N_DOOR[1], None, 1)):
    for u, n in ((x0, 1), (x1, -1)):
        q = (lambda d, z: (d, u, z)) if facing == 0 else (lambda d, z: (u, d, z))
        d0, d1 = (-8.15, WEST) if facing == 0 else (NORTH, 7.3)
        g.face([q(d0, F), q(d1, F), q(d1, DOOR_TOP), q(d0, DOOR_TOP)], (0, n, 0) if facing == 0 else (n, 0, 0), 'ar_white')
    lo = (-8.15, x0) if facing == 0 else (x0, NORTH)
    hi = (WEST, x1) if facing == 0 else (x1, 7.3)
    flat(lo[0], hi[0], lo[1], hi[1], DOOR_TOP, 'ar_white', (220, 214, 210), 1.0, -1)
# Above the two front doors the painted doors of the building were taller than ours: a white panel closes it.
g.box((-8.12, W_DOOR[0] - 0.03, DOOR_TOP - 0.02), (-8.09, W_DOOR[1] + 0.03, -3.63), 'ar_white', (228, 228, 232), skip='zZyY')
g.box((N_DOOR[0], 7.22, DOOR_TOP - 0.02), (N_DOOR[1], 7.25, -3.63), 'ar_white', (228, 228, 232), skip='zZxX')
# The hole of the north door in the building is 14 cm wider than our opening.
for x0, x1 in ((2.56, N_DOOR[0]), (N_DOOR[1], 4.14)):
    g.box((x0 - 0.02, 7.22, F - 0.1), (x1 + 0.02, 7.25, -3.63), 'ar_white', (228, 228, 232), skip='zZxX')
shell = p.make([g.part()], (0, 0, 0), g.collision, rows=B.rows, name='ar_wed_shell')
p.change_building(parts, solid)
# The step of the building before the double door is 37 cm high: a low one before it.
step = sets.Mesh(base)
step.box((-0.31, -8.46, -6.72), (2.46, -8.07, -6.52), 'ar_white', (165, 160, 150), skip='z')
step.solid((-0.31, -8.46, -6.72), (2.46, -8.07, -6.52))
p.wall_sign([step.part()], (0, 0, 0), name='ar_wed_step').collision = step.collision

# ---------------------------------------------------------------------------------------------------- windows and doors
DRAPE = (245, 120, 165)
for a, b in W_WINDOWS:
    sets.window(p, (WEST, (a + b) / 2, F), 0, width=b - a, sill=SILL - F, height=HEAD - SILL, wall=0.19, panes=2, drapes='open',
                cloth='ar_cloth', cloth_colour=DRAPE)
for a, b in N_WINDOWS:
    sets.window(p, ((a + b) / 2, NORTH, F), 270, width=b - a, sill=SILL - F, height=HEAD - SILL, wall=0.18, panes=2, drapes='open',
                cloth='ar_cloth', cloth_colour=DRAPE)
# The two doors to the street: white panelled doors of 1.5 x 2.5 m that swing, where the painted doors were.
p.door('front_white', (-8.05, W_DOOR[1] + 0.035, F), 270)
p.door('front_white', (N_DOOR[1] + 0.035, 7.20, F), 180)

# The double door to the cars stands open day and night: its leaves are the painted door of the building.
for name, hinge, side in (('ar_wed_leaf1', S_DOOR[0] + 0.035, 1), ('ar_wed_leaf2', S_DOOR[1] - 0.035, -1)):
    m = sets.Mesh(base)
    y0, y1 = SOUTH + 0.01, SOUTH + 1.12
    z0, z1 = F + 0.01, S_TOP - 0.02
    for s in (1, -1):
        # The handle of the painted door is near its left edge, which we put at the free end.
        free_u, hinge_u = 0.0, 1.0
        x = hinge + s * 0.025
        m.face([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], (s, 0, 0), 'ar_vegdoor',
               uv=[(hinge_u, 0.999), (free_u, 0.999), (free_u, 0.001), (hinge_u, 0.001)])
    for y, n in ((y0, -1), (y1, 1)):
        m.face([(hinge - 0.025, y, z0), (hinge + 0.025, y, z0), (hinge + 0.025, y, z1), (hinge - 0.025, y, z1)], (0, n, 0), 'ar_white')
    flat_ = [(hinge - 0.025, y0, z1), (hinge + 0.025, y0, z1), (hinge + 0.025, y1, z1), (hinge - 0.025, y1, z1)]
    m.face(flat_, (0, 0, 1), 'ar_white')
    m.solid((hinge - 0.03, y0, z0), (hinge + 0.03, y1, z1))
    p.make([m.part()], (0, 0, 0), m.collision, rows=B.rows, name=name)

# ---------------------------------------------------------------------------------------------------- furniture
f = sets.Mesh(base)
rng = random.Random(29)


def box(x0, y0, z0, x1, y1, z1, texture='ar_white', colour=WHITE, **more):
    """z is over the floor."""
    f.box((x0, y0, F + z0), (x1, y1, F + z1), texture, colour, **more)


def rod(a, b, radius, texture='ar_white', colour=WHITE, **more):
    if radius < 0.03:
        more.setdefault('caps', False)         # nobody sees the ends of a thin bar
    f.rod((a[0], a[1], F + a[2]), (b[0], b[1], F + b[2]), radius, texture, colour, **more)


def solid_(x0, y0, z0, x1, y1, z1):
    f.solid((x0, y0, F + z0), (x1, y1, F + z1))


def sign(axis, at, facing, middle, z, wide, high, texture, frame=GILT):
    """A framed sheet on a wall."""
    a, b = middle - wide / 2, middle + wide / 2
    lo, hi = sorted((at, at + facing * 0.025))
    if frame:
        for u0, u1, v0, v1 in ((a - 0.035, b + 0.035, z - 0.035, z), (a - 0.035, b + 0.035, z + high, z + high + 0.035),
                               (a - 0.035, a, z, z + high), (b, b + 0.035, z, z + high)):
            box(*((lo, u0, v0, hi, u1, v1) if axis == 0 else (u0, lo, v0, u1, hi, v1)), frame)
    d = at + facing * 0.012
    q = (lambda u, v: (d, u, F + v)) if axis == 0 else (lambda u, v: (u, d, F + v))
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    f.face([q(a, z), q(b, z), q(b, z + high), q(a, z + high)], normal, texture, fit=True, light=1.05)


def flower(x, y, z, colour, r=0.045, both=False):
    """A plastic bloom: five corners around a yellow middle, tipped up."""
    z = F + z
    c = np.array((x, y, z))
    turn0 = rng.uniform(0, 6.28)
    tip = np.array((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), 1.0))
    tip /= np.linalg.norm(tip)
    u = np.cross(tip, (1.0, 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(tip, u)
    ring = [c + (u * math.cos(turn0 + k * 1.2566) + v * math.sin(turn0 + k * 1.2566)) * r + tip * 0.004 for k in range(5)]
    f.face(ring, tip, 'ar_white', colour, light=1.05)
    if both:  # near the eyes, so that people also see it from below
        f.face([q - tip * 0.002 for q in ring], -tip, 'ar_white', colour, light=0.85)
    f.face([c + tip * 0.012 + (u * math.cos(k * 2.09) + v * math.sin(k * 2.09)) * r * 0.28 for k in range(3)], tip, 'ar_white', (245, 200, 60), light=1.1)


BLOOMS = ((235, 50, 80), (255, 150, 185), (250, 245, 240), (255, 210, 60), (170, 90, 200), (255, 120, 60))
LEAF = (60, 125, 70)


def bunch(x, y, z, colours, count=9, spread=0.11, vase=True, vase_colour=(150, 190, 215), tall=0.17, both=False):
    """Flowers on their stems. vase=True: with a vase, which stands at z and is `tall` high."""
    if vase:
        rod((x, y, z), (x, y, z + tall), 0.3 * tall, colour=vase_colour, sides=7, end_radius=0.42 * tall, caps=True)
        z += tall
    for k in range(count):
        a, d = k * 2.4 + rng.uniform(0, 1), spread * math.sqrt((k + 0.5) / count)
        dx, dy, dz = d * math.cos(a), d * math.sin(a), 0.07 + 0.09 * (1 - d / spread) + rng.uniform(0, 0.04)
        if vase:
            leaf = [(x - dy * 0.12, y + dx * 0.12, F + z), (x + dy * 0.12, y - dx * 0.12, F + z), (x + dx, y + dy, F + z + dz)]
            for way in (1, -1):  # seen from both sides
                f.face(leaf, (way * dx, way * dy, way * 0.3), 'ar_white', LEAF)
        flower(x + dx, y + dy, z + dz, colours[k % len(colours)], both=both)


# ---- the office
# The desk: white vinyl with gilt buttons, a pink top. The clerk sits north of it.
DX0, DX1, DY0, DY1 = -4.15, -1.75, 3.75, 4.3
box(DX0, DY0, 0.06, DX1, DY0 + 0.1, 1.0, 'ar_cloth', (245, 220, 224))
box(DX0 + 0.04, DY0 + 0.04, 0, DX1 - 0.04, DY0 + 0.12, 0.06, GILT)
for x in (DX0, DX1 - 0.06):
    box(x, DY0 + 0.1, 0, x + 0.06, DY1, 1.0, 'ar_cloth', (245, 220, 224))
box(DX0 + 0.06, DY0 + 0.1, 0.55, DX1 - 0.06, DY1, 0.58)                       # the shelf of the clerk
box(DX0 - 0.05, DY0 - 0.07, 1.0, DX1 + 0.05, DY1 + 0.02, 1.05, 'ar_cloth', (235, 130, 165))
for x in np.arange(DX0 + 0.3, DX1 - 0.1, 0.45):
    for z in (0.35, 0.7):
        box(x - 0.025, DY0 - 0.012, z - 0.025, x + 0.025, DY0, z + 0.025, GILT, skip='Y')
solid_(DX0 - 0.05, DY0 - 0.07, 0, DX1 + 0.05, DY1 + 0.02, 1.05)
# A heart on the front of the desk.
heart = lambda t: (16 * math.sin(t) ** 3 / 16, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16)
MID = (DX0 + DX1) / 2
f.face([(MID + 0.22 * heart(t)[0], DY0 - 0.015, F + 0.55 + 0.22 * heart(t)[1]) for t in np.arange(0, 6.28, 0.26)], (0, -1, 0), 'ar_white',
       (225, 40, 75), light=1.15)
# On it: the bell, the till box, a telephone with a cord, forms for the license, and a velvet tray with rings.
rod((-3.95, 3.92, 1.05), (-3.95, 3.92, 1.07), 0.07, GILT, sides=10)
rod((-3.95, 3.92, 1.07), (-3.95, 3.92, 1.12), 0.058, GILT, sides=10, end_radius=0.015)
# The till: a drawer with its handle towards the clerk, keys in rows and a display on a stalk.
box(-2.3, 3.9, 1.05, -1.86, 4.24, 1.13, 'metalic_64', (90, 90, 100))
box(-2.17, 4.24, 1.085, -1.99, 4.252, 1.105, GILT, skip='y')
box(-2.26, 3.93, 1.13, -1.9, 4.2, 1.19, 'metalic_64', (150, 150, 160), skip='z')
for i in range(5):
    for j in range(3):
        x, y = -2.22 + 0.06 * i, 4.04 + 0.05 * j
        box(x, y, 1.19, x + 0.042, y + 0.034, 1.205, colour=(220, 90, 90) if i == 4 else (245, 242, 230), skip='z')
box(-2.1, 3.96, 1.19, -2.06, 3.99, 1.27, 'metalic_64', (90, 90, 100))
box(-2.21, 3.94, 1.27, -1.95, 4.0, 1.36, 'metalic_64', (150, 150, 160))
box(-2.19, 4.0, 1.29, -1.97, 4.004, 1.34, colour=(60, 130, 90), skip='y')
box(-3.72, 4.0, 1.05, -3.48, 4.2, 1.11, colour=(210, 60, 80))
box(-3.75, 4.05, 1.11, -3.45, 4.12, 1.15, colour=(190, 45, 65))
for k in range(3):
    box(-3.15 + 0.008 * k, 3.95, 1.05 + 0.006 * k, -2.93 + 0.008 * k, 4.24, 1.056 + 0.006 * k, colour=(245, 242, 230), skip='z')
box(-2.75, 3.88, 1.05, -2.45, 4.1, 1.08, 'ar_cloth', (120, 30, 60))
for i in range(4):
    for j in range(2):
        x, y = -2.70 + 0.066 * i, 3.93 + 0.1 * j
        rod((x, y, 1.08), (x, y, 1.096), 0.018, GILT, sides=6, caps=False)
# The card with the one joke, standing on the desk.
f.face([(-3.40, 3.84, F + 1.052), (-3.14, 3.84, F + 1.052), (-3.14, 3.89, F + 1.19), (-3.40, 3.89, F + 1.19)], (0, -1, 0.35), 'ar_refund', fit=True)
f.face([(-3.40, 3.89, F + 1.19), (-3.14, 3.89, F + 1.19), (-3.14, 3.95, F + 1.052), (-3.40, 3.95, F + 1.052)], (0, 1, 0.4), 'ar_white')
# The stool of the clerk.
CX, CY = -2.95, 4.82
rod((CX, CY, 0), (CX, CY, 0.03), 0.22, 'metalic_64', (120, 120, 125), sides=10)
rod((CX, CY, 0.03), (CX, CY, 0.46), 0.04, 'metalic_64', (160, 160, 165), sides=6)
rod((CX, CY, 0.46), (CX, CY, 0.53), 0.21, 'ar_cloth', (200, 60, 100), sides=12)
box(CX - 0.2, CY + 0.2, 0.7, CX + 0.2, CY + 0.25, 1.0, 'ar_cloth', (200, 60, 100))
rod((CX, CY + 0.22, 0.5), (CX, CY + 0.22, 0.72), 0.02, 'metalic_64', (160, 160, 165), sides=5)
solid_(CX - 0.2, CY - 0.2, 0, CX + 0.2, CY + 0.25, 0.53)
# The price list and the desk light on the wall behind.
sign(1, WING_N, -1, -2.95, 1.42, 1.52, 1.14, 'ar_prices')
for x in (-3.4, -2.5):
    box(x - 0.09, WING_N - 0.14, 2.66, x + 0.09, WING_N - 0.02, 2.72, GILT)
    box(x - 0.07, WING_N - 0.12, 2.64, x + 0.07, WING_N - 0.04, 2.66, colour=(255, 245, 205), light=1.4, skip='Z')
# A key board is nothing for a chapel: here hang the veils on their pegs.
for k, x in enumerate((-1.35, -0.95, -0.55)):
    box(x - 0.03, WING_N - 0.07, 1.80, x + 0.03, WING_N, 1.84, GILT, skip='Y')
    for dx0, dx1, z0 in ((-0.14, 0.0, 0.95 + 0.1 * k), (0.0, 0.15, 1.1)):
        f.face([(x - 0.02, WING_N - 0.06, F + 1.82), (x + 0.02, WING_N - 0.06, F + 1.82), (x + dx1, WING_N - 0.09, F + z0),
                (x + dx0, WING_N - 0.09, F + z0)], (0, -1, 0), 'ar_cloth', (255, 252, 250), tile=0.3, light=1.1)

# The rack of plastic flowers against the north wall of the outer office, three steps high.
RX0, RX1 = -7.55, -5.6
for k, (z, deep) in enumerate(((0.30, 0.52), (0.68, 0.36), (1.06, 0.20))):
    box(RX0, BAY_N - deep, z, RX1, BAY_N - deep + 0.18, z + 0.03)
    for j, x in enumerate(np.arange(RX0 + 0.18, RX1 - 0.1, 0.33)):
        bunch(x, BAY_N - deep + 0.09, z + 0.03, (BLOOMS[(k + 2 * j) % 6], BLOOMS[(k + 2 * j) % 6], BLOOMS[(k + j + 3) % 6]), count=5, spread=0.1)
for x in (RX0, RX1 - 0.04):
    box(x, BAY_N - 0.52, 0, x + 0.04, BAY_N - 0.02, 0.30)
    box(x, BAY_N - 0.20, 0.30, x + 0.04, BAY_N - 0.02, 1.06)
solid_(RX0, BAY_N - 0.52, 0, RX1, BAY_N, 1.30)
sign(1, BAY_N, -1, -6.57, 1.75, 0.9, 0.42, 'ar_wait')

# A pink couch for those who wait, and a table with the newspaper.
SX0, SX1 = -7.45, -5.6
for low, high, colour in (((SX0, BAY_S + 0.02, 0.12), (SX1, BAY_S + 0.72, 0.42), (235, 120, 155)),
                          ((SX0, BAY_S + 0.02, 0.42), (SX1, BAY_S + 0.24, 0.95), (225, 105, 142)),
                          ((SX0, BAY_S + 0.24, 0.42), (SX0 + 0.16, BAY_S + 0.72, 0.64), (225, 105, 142)),
                          ((SX1 - 0.16, BAY_S + 0.24, 0.42), (SX1, BAY_S + 0.72, 0.64), (225, 105, 142))):
    box(*low, *high, 'ar_cloth', colour)
for x in (SX0 + 0.05, SX1 - 0.13):
    for y in (BAY_S + 0.08, BAY_S + 0.6):
        box(x, y, 0, x + 0.08, y + 0.08, 0.12, GILT)
box((SX0 + SX1) / 2 - 0.01, BAY_S + 0.24, 0.42, (SX0 + SX1) / 2 + 0.01, BAY_S + 0.72, 0.425, colour=(150, 60, 90), skip='z')
solid_(SX0, BAY_S, 0, SX1, BAY_S + 0.72, 0.5)
solid_(SX0, BAY_S, 0.5, SX1, BAY_S + 0.24, 0.95)

# The rail of rented clothes along the south wall of the office.
HY = WING_S + 0.34
rod((-4.95, HY, 1.72), (-1.85, HY, 1.72), 0.018, 'metalic_64', sides=6)
for x in (-4.95, -1.85):
    rod((x, HY, 0.03), (x, HY, 1.74), 0.022, 'metalic_64', sides=6)
    box(x - 0.03, HY - 0.25, 0, x + 0.03, HY + 0.25, 0.04, 'metalic_64')
solid_(-5.0, WING_S, 0, -1.8, HY + 0.24, 1.75)
box(-4.85, WING_S + 0.04, 2.0, -1.95, WING_S + 0.06, 2.02, GILT)
sign(1, WING_S, 1, -3.4, 2.1, 0.96, 0.48, 'ar_rent')


TURN = math.radians(40)


def hung(x, du, dv, z):
    """A point of a garment: du along the rail and dv across it, before the garment is turned on its hanger."""
    c, sn = math.cos(TURN), math.sin(TURN)
    return (x + du * c + dv * sn, HY - du * sn + dv * c, F + z)


def hanger(x, z=1.64):
    rod((x, HY, z + 0.02), (x, HY, 1.74), 0.006, 'metalic_64', sides=4, caps=False)
    rod(np.subtract(hung(x, 0, -0.19, z - 0.05), (0, 0, F)), (x, HY, z + 0.03), 0.007, GILT, sides=4, caps=False)
    rod((x, HY, z + 0.03), np.subtract(hung(x, 0, 0.19, z - 0.05), (0, 0, F)), 0.007, GILT, sides=4, caps=False)


def garment(x, rows, colour, texture='ar_cloth'):
    """Cloth that hangs across the rail: rows of (z, half depth across the rail, half width along the rail)."""
    for (z0, d0, w0), (z1, d1, w1) in zip(rows, rows[1:]):
        a = [hung(x, du * w0, dv * d0, z0) for du, dv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        b = [hung(x, du * w1, dv * d1, z1) for du, dv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i, n in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))):
            j = (i + 1) % 4
            n = np.subtract(hung(0, n[0], n[1], 0), (0, HY, F))
            f.face([a[i], a[j], b[j], b[i]], n, texture, colour, tile=0.5, light=(1.0, 0.78, 1.08, 0.72)[i])


def dress(x, colour, long=True):
    hanger(x)
    hem = 0.22 if long else 0.72
    garment(x, [(1.60, 0.19, 0.022), (1.42, 0.14, 0.035), (1.16, 0.10, 0.028), (0.78, 0.23, 0.07), (hem, 0.30, 0.10)], colour)
    garment(x, [(1.19, 0.108, 0.035), (1.14, 0.108, 0.035)], (255, 205, 90), 'ar_white')


def jacket(x, colour):
    hanger(x)
    garment(x, [(1.62, 0.21, 0.022), (1.50, 0.23, 0.04), (0.88, 0.19, 0.045)], colour)
    for s in (-1, 1):
        garment_arm = [hung(x, 0, s * 0.22, 1.55), hung(x, 0, s * 0.25, 0.90)]
        f.rod(garment_arm[0], garment_arm[1], 0.038, 'ar_cloth', colour, sides=6, end_radius=0.028)
    # The lapels, on the side that faces the room.
    f.face([hung(x, -0.038, 0.232, 1.54), hung(x, 0, 0.236, 1.2), hung(x, 0.038, 0.232, 1.54)], np.subtract(hung(0, 0, 1, 0), (0, HY, F)), 'ar_white', (30, 26, 34))


for k, (kind, colour) in enumerate((('dress', (255, 252, 248)), ('dress', (255, 244, 225)), ('dress', (255, 170, 195)), ('dress', (190, 235, 215)),
                                    ('dress', (250, 250, 255)), ('dress', (255, 225, 120)), ('jacket', (150, 195, 245)), ('jacket', (245, 240, 232)),
                                    ('jacket', (150, 60, 165)), ('jacket', (232, 190, 80)), ('jacket', (60, 55, 65)), ('jacket', (190, 45, 60)))):
    x = -4.78 + 0.262 * k + (0.04 if kind == 'jacket' else 0)
    jacket(x, colour) if kind == 'jacket' else dress(x, colour, long=k != 5)
# A shelf of shoes under the jackets.
box(-3.0, WING_S + 0.04, 0.02, -1.95, WING_S + 0.34, 0.06, 'metalic_64')
for k, x in enumerate(np.arange(-2.95, -2.05, 0.24)):
    colour = ((245, 242, 236), (40, 36, 40), (235, 140, 170), (40, 36, 40))[k]
    for dx in (0, 0.11):
        box(x + dx, WING_S + 0.08, 0.06, x + dx + 0.08, WING_S + 0.30, 0.11, colour=colour, skip='z')
        box(x + dx, WING_S + 0.08, 0.11, x + dx + 0.08, WING_S + 0.18, 0.15, colour=colour, skip='z')

# The changing booth: a curtain on a gilt rail in the corner, drawn half.
BX, BY = -1.45, -0.95
rod((BX, BY, 2.1), (NAVE_W, BY, 2.1), 0.016, GILT, sides=6)
rod((BX, BY, 2.1), (BX, WING_S, 2.1), 0.016, GILT, sides=6)


def curtain(a, b, colour, z0=0.12, z1=2.08):
    a, b = np.array(a, float), np.array(b, float)
    n = max(3, int(np.linalg.norm(b - a) / 0.09))
    across = np.array((-(b - a)[1], (b - a)[0])) / np.linalg.norm(b - a)
    pts = [a + (b - a) * i / n + across * (0.035 if i % 2 else -0.035) for i in range(n + 1)]
    for i, (u, v) in enumerate(zip(pts, pts[1:])):
        ring = [(*u, F + z0), (*v, F + z0), (*v, F + z1), (*u, F + z1)]
        normal = np.array((v[1] - u[1], u[0] - v[0], 0))
        for way in (1, -1):
            f.face(ring, normal * way, 'ar_cloth', colour, tile=0.4, light=1.05 if i % 2 else 0.8)


curtain((BX, BY), (BX + 0.55, BY), (190, 40, 85))
curtain((BX, WING_S + 0.05), (BX, BY - 0.02), (190, 40, 85))
solid_(BX - 0.05, WING_S, 0, BX + 0.05, BY + 0.03, 2.1)
solid_(BX, BY - 0.05, 0, BX + 0.55, BY + 0.05, 2.1)
# The long mirror for the bride, on the wall of the chapel: a gilt frame and a plain pane just behind the real glass.
MY0, MY1, MZ0, MZ1 = -0.55, 0.35, 0.12, 2.02
for y0, y1, z0, z1 in ((MY0 - 0.06, MY1 + 0.06, MZ0 - 0.06, MZ0), (MY0 - 0.06, MY1 + 0.06, MZ1, MZ1 + 0.06),
                       (MY0 - 0.06, MY0, MZ0, MZ1), (MY1, MY1 + 0.06, MZ0, MZ1)):
    box(NAVE_W - 0.045, y0, z0, NAVE_W, y1, z1, GILT, skip='X')
f.face([(NAVE_W - 0.004, MY0, F + MZ0), (NAVE_W - 0.004, MY1, F + MZ0), (NAVE_W - 0.004, MY1, F + MZ1), (NAVE_W - 0.004, MY0, F + MZ1)],
       (-1, 0, 0), 'metalic_64', (185, 205, 215))
p.mirror('WeddingChapelLVBooth', [local(NAVE_W - 0.024, MY1, F + MZ0), local(NAVE_W - 0.024, MY0, F + MZ0),
                                  local(NAVE_W - 0.024, MY0, F + MZ1), local(NAVE_W - 0.024, MY1, F + MZ1)])

# ---- the chapel
PEW_X = (1.05, 2.25, 3.45, 4.65)       # the backs of the benches, which look east
PINK_SEAT = (240, 130, 165)


def pew(back, y0, y1, end_at_aisle):
    box(back + 0.1, y0 + 0.06, 0.36, back + 0.56, y1 - 0.06, 0.45, 'ar_cloth', PINK_SEAT)
    box(back, y0 + 0.06, 0.34, back + 0.1, y1 - 0.06, 0.92)
    box(back + 0.1, y0 + 0.08, 0.55, back + 0.125, y1 - 0.08, 0.86, 'ar_cloth', PINK_SEAT, skip='x')
    box(back - 0.015, y0 + 0.06, 0.92, back + 0.11, y1 - 0.06, 0.96, GILT)
    for y in (y0, y1 - 0.06):
        box(back - 0.02, y, 0, back + 0.58, y + 0.06, 0.62)
        box(back - 0.02, y, 0.62, back + 0.14, y + 0.06, 0.98)
    q = lambda y, z: (back - 0.004, y, F + z)
    mid = (y0 + y1) / 2
    f.face([q(y0 + 0.06, 0.66), q(y1 - 0.06, 0.66), q(y1 - 0.06, 0.74), q(y0 + 0.06, 0.74)], (-1, 0, 0), 'ar_cloth', (245, 130, 170), tile=0.5)
    f.face([(back - 0.008, mid + 0.11 * heart(t)[0], F + 0.70 + 0.11 * heart(t)[1]) for t in np.arange(0, 6.28, 0.7)], (-1, 0, 0), 'ar_white',
           (225, 40, 75), light=1.1)
    y = end_at_aisle
    # A small gilt cup on the end of the pew holds them.
    bunch(back + 0.05, y, 0.98, ((250, 245, 240), (255, 150, 185)), count=6, spread=0.085, vase_colour=(215, 170, 70), tall=0.09)
    box(back + 0.02, y - 0.004, 0.62, back + 0.05, y + 0.004, 0.96, colour=(255, 120, 165))
    solid_(back - 0.02, y0, 0, back + 0.57, y1, 0.45)
    solid_(back - 0.02, y0, 0.45, back + 0.12, y1, 0.96)


NORTH_PEW, SOUTH_PEW = (AISLE + 0.82, AISLE + 3.05), (AISLE - 3.05, AISLE - 0.82)
for back in PEW_X:
    pew(back, *NORTH_PEW, NORTH_PEW[0] + 0.03)
    pew(back, *SOUTH_PEW, SOUTH_PEW[1] - 0.03)

# The platform of the altar.
AX, AY0, AY1, STEP = 6.25, AISLE - 1.65, AISLE + 1.65, 0.18
box(AX, AY0, 0, EAST, AY1, STEP, 'ar_white', (236, 228, 230), skip='zZX')
g_colour = (215, 80, 90)
f.face([(AX, AY0, F + STEP), (EAST, AY0, F + STEP), (EAST, AY1, F + STEP), (AX, AY1, F + STEP)], (0, 0, 1), CARPET, g_colour, 1.2)
box(AX - 0.012, AY0, STEP - 0.04, AX, AY1, STEP + 0.004, GILT)
solid_(AX, AY0, 0, EAST, AY1, STEP)

# Behind the altar: a red velvet curtain, and on it three hearts of neon tube.
curtain((EAST - 0.07, AISLE + 1.45), (EAST - 0.07, AISLE - 1.45), (165, 25, 65), z0=STEP, z1=2.72)
box(EAST - 0.16, AISLE - 1.55, 2.72, EAST, AISLE + 1.55, 2.83, GILT)


def neon(cy, cz, size, colour, out=0.14, tube=0.017, steps=21):
    pts = []
    for t in np.linspace(0, 2 * math.pi, steps):
        u, v = heart(t)
        pts.append((EAST - out, cy - size * u, cz + size * v))
    for a, b in zip(pts, pts[1:]):
        f.rod((a[0], a[1], F + a[2]), (b[0], b[1], F + b[2]), tube, 'ar_white', colour, sides=3, caps=False)


neon(AISLE, 1.72, 0.68, (255, 40, 110))
neon(AISLE, 1.75, 0.49, (255, 120, 180), 0.16)
neon(AISLE - 0.84, 2.25, 0.24, (120, 220, 255), 0.15, 0.013, 13)
neon(AISLE + 0.84, 2.25, 0.24, (120, 220, 255), 0.15, 0.013, 13)
NEON_FACES = len(f.t)

# A small white stand before the man who holds the ceremony, with a cushion for the rings.
PX = 6.62
box(PX - 0.17, AISLE - 0.17, STEP, PX + 0.17, AISLE + 0.17, STEP + 0.05, GILT)
rod((PX, AISLE, STEP + 0.05), (PX, AISLE, STEP + 0.82), 0.08, sides=10)
box(PX - 0.2, AISLE - 0.26, STEP + 0.82, PX + 0.2, AISLE + 0.26, STEP + 0.87)
box(PX - 0.11, AISLE - 0.11, STEP + 0.87, PX + 0.11, AISLE + 0.11, STEP + 0.93, 'ar_cloth', (210, 40, 70))
for dy in (-0.035, 0.035):
    rod((PX, AISLE + dy, STEP + 0.93), (PX, AISLE + dy, STEP + 0.945), 0.025, GILT, sides=8, caps=False)
solid_(PX - 0.2, AISLE - 0.26, STEP, PX + 0.2, AISLE + 0.26, STEP + 0.95)

# Two white columns with flowers, and tall candles.
for y in (AY0 + 0.3, AY1 - 0.3):
    box(EAST - 0.62, y - 0.17, STEP, EAST - 0.28, y + 0.17, STEP + 0.06)
    rod((EAST - 0.45, y, STEP + 0.06), (EAST - 0.45, y, STEP + 0.95), 0.085, sides=10)
    box(EAST - 0.6, y - 0.15, STEP + 0.95, EAST - 0.3, y + 0.15, STEP + 1.0)
    bunch(EAST - 0.45, y, STEP + 1.0, ((250, 245, 240), (255, 150, 185), (235, 50, 80)), count=15, spread=0.21, vase_colour=(245, 240, 235), both=True)
    solid_(EAST - 0.62, y - 0.18, STEP, EAST - 0.28, y + 0.18, STEP + 1.2)
for y in (AY0 + 0.75, AY1 - 0.75):
    x = EAST - 0.42
    rod((x, y, STEP), (x, y, STEP + 0.03), 0.11, GILT, sides=8)
    rod((x, y, STEP + 0.03), (x, y, STEP + 1.05), 0.016, GILT, sides=6)
    for k, dy in enumerate((-0.12, 0, 0.12)):
        z = STEP + (1.05, 1.14, 1.05)[k]
        rod((x, y, STEP + 0.95), (x, y + dy, z), 0.01, GILT, sides=4, caps=False)
        rod((x, y + dy, z), (x, y + dy, z + 0.16), 0.014, colour=(255, 235, 215), sides=5)
        rod((x, y + dy, z + 0.165), (x, y + dy, z + 0.22), 0.012, colour=(255, 190, 90), sides=4, end_radius=0.001)
    solid_(x - 0.13, y - 0.16, STEP, x + 0.13, y + 0.16, STEP + 1.3)

# The electric organ in the north corner: two keyboards, coloured tabs, a speaker cloth. Its player sits south of it.
OX, OY = 7.67, WING_N - 0.03
WOODEN = (150, 96, 66)
base.texture('cj_wood1')
box(OX - 0.6, OY - 0.42, 0.0, OX + 0.6, OY, 0.62, 'cj_wood1', WOODEN)
for x in (OX - 0.6, OX + 0.53):
    box(x, OY - 0.7, 0.55, x + 0.07, OY - 0.42, 0.9, 'cj_wood1', WOODEN)
    box(x, OY - 0.68, 0, x + 0.07, OY - 0.61, 0.55, 'cj_wood1', WOODEN)
for y0, z in ((OY - 0.70, 0.70), (OY - 0.56, 0.80)):
    box(OX - 0.53, y0, z - 0.05, OX + 0.53, OY - 0.42, z, 'cj_wood1', WOODEN)
    f.face([(OX - 0.48, y0 + 0.01, F + z + 0.002), (OX + 0.48, y0 + 0.01, F + z + 0.002), (OX + 0.48, y0 + 0.14, F + z + 0.002),
            (OX - 0.48, y0 + 0.14, F + z + 0.002)], (0, 0, 1), 'ar_keys', uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
box(OX - 0.6, OY - 0.42, 0.62, OX + 0.6, OY, 1.12, 'cj_wood1', WOODEN)
for k, x in enumerate(np.arange(OX - 0.45, OX + 0.44, 0.075)):
    box(x, OY - 0.445, 0.88, x + 0.045, OY - 0.42, 0.93, colour=((235, 60, 60), (245, 240, 230), (245, 240, 230), (240, 200, 60))[k % 4])
box(OX - 0.26, OY - 0.46, 0.97, OX + 0.26, OY - 0.42, 1.0, 'cj_wood1', WOODEN)
f.face([(OX - 0.17, OY - 0.465, F + 1.0), (OX + 0.17, OY - 0.465, F + 1.0), (OX + 0.17, OY - 0.43, F + 1.24), (OX - 0.17, OY - 0.43, F + 1.24)],
       (0, -1, 0.14), 'ar_white', (244, 238, 220))
for z in (1.05, 1.09, 1.13, 1.17):
    f.face([(OX - 0.13, OY - 0.47 + (z - 1.0) * 0.14, F + z), (OX + 0.13, OY - 0.47 + (z - 1.0) * 0.14, F + z),
            (OX + 0.13, OY - 0.469 + (z - 1.0) * 0.14, F + z + 0.008), (OX - 0.13, OY - 0.469 + (z - 1.0) * 0.14, F + z + 0.008)],
           (0, -1, 0.14), 'ar_white', (40, 36, 40))
box(OX - 0.45, OY - 0.425, 0.12, OX + 0.45, OY - 0.42, 0.52, 'ar_cloth', (170, 130, 80), skip='Y')
for x in (OX - 0.2, OX - 0.06, OX + 0.08):
    box(x, OY - 0.62, 0.03, x + 0.07, OY - 0.42, 0.06, GILT)
bunch(OX + 0.36, OY - 0.2, 1.12, ((255, 150, 185), (250, 245, 240)), count=8, spread=0.1)
solid_(OX - 0.6, OY - 0.7, 0, OX + 0.6, OY, 1.12)
box(OX - 0.34, OY - 1.18, 0.46, OX + 0.34, OY - 0.90, 0.54, 'ar_cloth', (120, 40, 60))
for x in (OX - 0.30, OX + 0.24):
    for y in (OY - 1.16, OY - 0.96):
        box(x, y, 0, x + 0.06, y + 0.04, 0.46, 'cj_wood1', WOODEN)
solid_(OX - 0.34, OY - 1.18, 0, OX + 0.34, OY - 0.9, 0.54)

# In the south corner beside the altar: a heart of flowers on an easel.
HX, HY2 = 7.75, WING_S + 0.55
for dx, dy in ((-0.25, -0.12), (0.25, -0.12), (0.0, 0.28)):
    rod((HX + dy, HY2 + dx, 0), (HX, HY2, 1.25), 0.016, GILT, sides=5)
f.face([(HX - 0.04, HY2 + 0.34 * heart(t)[0], F + 1.22 + 0.34 * heart(t)[1]) for t in np.linspace(0, 2 * math.pi, 17)[:-1]], (-1, 0, 0), 'ar_cloth',
       (200, 30, 60), light=1.05)
for n, t in enumerate(np.linspace(0, 2 * math.pi, 27)[:-1]):
    u, v = heart(t)
    cy, cz = HY2 + 0.34 * u, F + 1.22 + 0.34 * v
    f.face([(HX - 0.065, cy + 0.065 * math.cos(k * 1.2566 + n), cz + 0.065 * math.sin(k * 1.2566 + n)) for k in range(5)], (-1, 0, 0),
           'ar_white', (250, 245, 240) if n % 3 else (255, 150, 185), light=1.05)
    f.face([(HX - 0.068, cy + 0.022 * math.cos(k * 2.09), cz + 0.022 * math.sin(k * 2.09)) for k in range(3)], (-1, 0, 0), 'ar_white',
           (245, 200, 60), light=1.1)
solid_(HX - 0.15, HY2 - 0.35, 0, HX + 0.3, HY2 + 0.35, 1.55)

# The north side: two flower stands between the windows and the door.
for x in (2.25, 4.5):
    rod((x, NORTH - 0.22, 0), (x, NORTH - 0.22, 0.03), 0.14, GILT, sides=8)
    rod((x, NORTH - 0.22, 0.03), (x, NORTH - 0.22, 0.72), 0.025, GILT, sides=6)
    bunch(x, NORTH - 0.22, 0.72, ((255, 210, 60), (255, 150, 185), (170, 90, 200)), count=11, spread=0.15, vase_colour=(245, 240, 235))
    solid_(x - 0.15, NORTH - 0.37, 0, x + 0.15, NORTH - 0.07, 1.05)

# ---- the photo corner: the painted sunset on a roll, a white bench, the camera on its legs and two lamps.
SY0, SY1 = -6.3, -2.75
rod((NAVE_E - 0.1, SY0 - 0.12, 2.62), (NAVE_E - 0.1, SY1 + 0.12, 2.62), 0.055, 'metalic_64', sides=8)
f.face([(NAVE_E - 0.1, SY1, F + 0.06), (NAVE_E - 0.1, SY0, F + 0.06), (NAVE_E - 0.1, SY0, F + 2.6), (NAVE_E - 0.1, SY1, F + 2.6)], (-1, 0, 0),
       'ar_sunset', fit=True, light=1.12)
rod((NAVE_E - 0.1, SY0, 0.05), (NAVE_E - 0.1, SY1, 0.05), 0.025, 'metalic_64', sides=6)
solid_(NAVE_E - 0.12, SY0, 0, NAVE_E, SY1, 2.6)
QX, QY = 5.95, (SY0 + SY1) / 2
box(QX - 0.2, QY - 0.6, 0.40, QX + 0.22, QY + 0.6, 0.45)
for y in (QY - 0.58, QY + 0.52):
    for x in (QX - 0.18, QX + 0.14):
        box(x, y, 0, x + 0.06, y + 0.06, 0.40)
for y in np.linspace(QY - 0.55, QY + 0.55, 7):
    top = 0.9 + 0.14 * math.cos((y - QY) / 0.6 * math.pi / 2)
    box(QX + 0.17, y - 0.022, 0.45, QX + 0.21, y + 0.022, top)
    f.rod((QX + 0.19, y, F + top), (QX + 0.19, y, F + top + 0.03), 0.04, 'ar_white', sides=6)
box(QX + 0.165, QY - 0.6, 0.74, QX + 0.215, QY + 0.6, 0.79)
solid_(QX - 0.2, QY - 0.6, 0, QX + 0.22, QY + 0.6, 0.45)
solid_(QX + 0.15, QY - 0.6, 0.45, QX + 0.22, QY + 0.6, 1.0)
TX, TY = 3.55, QY
for dx, dy in ((-0.3, 0), (0.16, -0.26), (0.16, 0.26)):
    rod((TX + dx, TY + dy, 0), (TX, TY, 1.25), 0.016, 'metalic_64', (90, 90, 95), sides=5)
box(TX - 0.11, TY - 0.14, 1.25, TX + 0.09, TY + 0.14, 1.44, 'metalic_64', (55, 55, 60))
rod((TX + 0.09, TY, 1.34), (TX + 0.19, TY, 1.34), 0.062, 'metalic_64', (40, 40, 44), sides=10)
rod((TX + 0.19, TY, 1.34), (TX + 0.195, TY, 1.34), 0.045, 'ar_white', (90, 120, 160), sides=10)
box(TX - 0.06, TY - 0.05, 1.44, TX + 0.03, TY + 0.05, 1.53, colour=(225, 225, 228))
solid_(TX - 0.3, TY - 0.27, 0, TX + 0.2, TY + 0.27, 1.5)
for y in (-3.0, -6.15):
    for dx, dy in ((-0.2, 0), (0.12, -0.18), (0.12, 0.18)):
        rod((4.55 + dx, y + dy, 0), (4.55, y, 0.55), 0.014, 'metalic_64', (110, 110, 115), sides=4)
    rod((4.55, y, 0.5), (4.55, y, 1.9), 0.018, 'metalic_64', (140, 140, 145), sides=5)
    turn_ = math.atan2(QY - y, QX - 4.55)
    d = np.array((math.cos(turn_), math.sin(turn_), 0))
    a = np.array((4.55, y, F + 1.98))
    f.rod(a - d * 0.1, a + d * 0.1, 0.09, 'metalic_64', (60, 60, 66), sides=10, end_radius=0.17, caps=False, inside=True)
    f.rod(a + d * 0.07, a + d * 0.075, 0.14, 'ar_white', (255, 250, 225), sides=10)
    solid_(4.35, y - 0.19, 0, 4.7, y + 0.19, 2.1)
sign(1, WING_S - 0.12, -1, 3.05, 1.55, 0.9, 0.45, 'ar_photo')

# The table of the unforgettable package: a cake of three floors and champagne.
KX0, KX1, KY = 3.0, 4.35, SOUTH + 0.4
box(KX0, KY - 0.36, 0.72, KX1, KY + 0.36, 0.76)
for a, b, n in (((KX0, KY + 0.36), (KX1, KY + 0.36), None), ((KX0, KY - 0.36), (KX0, KY + 0.36), None), ((KX1, KY + 0.36), (KX1, KY - 0.36), None)):
    curtain(a, b, (250, 205, 220), z0=0.04, z1=0.72)
CKX = 3.45
z = 0.76
for radius, high in ((0.23, 0.14), (0.16, 0.13), (0.095, 0.12)):
    rod((CKX, KY, z), (CKX, KY, z + high), radius, colour=(255, 250, 240), sides=14)
    rod((CKX, KY, z + 0.015), (CKX, KY, z + 0.04), radius + 0.006, colour=(250, 130, 170), sides=14, caps=False)
    for k in range(int(radius * 28)):
        a = k / int(radius * 28) * 6.283
        flower(CKX + radius * 0.82 * math.cos(a), KY + radius * 0.82 * math.sin(a), z + high + 0.008, (235, 50, 80), 0.028)
    z += high
f.face([(CKX + 0.07 * heart(t)[0], KY, F + z + 0.07 + 0.07 * heart(t)[1]) for t in np.arange(0, 6.28, 0.42)], (0, 1, 0), 'ar_white', (230, 40, 80))
f.face([(CKX + 0.07 * heart(t)[0], KY, F + z + 0.07 + 0.07 * heart(t)[1]) for t in np.arange(0, 6.28, 0.42)], (0, -1, 0), 'ar_white', (230, 40, 80))
for x, y in ((3.9, KY - 0.12), (4.12, KY + 0.08)):
    rod((x, y, 0.76), (x, y, 0.98), 0.042, colour=(40, 95, 55), sides=8)
    rod((x, y, 0.98), (x, y, 1.08), 0.018, GILT, sides=6)
for x, y in ((3.86, KY + 0.18), (4.0, KY + 0.21), (4.2, KY - 0.18), (4.27, KY + 0.24)):
    rod((x, y, 0.76), (x, y, 0.85), 0.006, colour=(200, 225, 235), sides=4)
    rod((x, y, 0.85), (x, y, 0.93), 0.014, colour=(245, 220, 150), sides=7, end_radius=0.033, inside=True)
solid_(KX0, SOUTH, 0, KX1, KY + 0.38, 1.25)

# ---- confetti: on the runner, round the altar, and out of the double door.
PAPER = ((255, 80, 140), (255, 220, 60), (90, 200, 255), (255, 255, 255), (150, 230, 120), (210, 110, 240))


def confetti(x0, x1, y0, y1, count, z=0.006):
    for _ in range(count):
        x, y, a, s = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(0, 6.28), rng.uniform(0.014, 0.024)
        u, v = np.array((math.cos(a), math.sin(a))) * s, np.array((-math.sin(a), math.cos(a))) * s * 0.55
        f.face([(*(np.array((x, y)) + q), F + z) for q in (-u - v, u - v, u + v, -u + v)], (0, 0, 1), 'ar_white', rng.choice(PAPER), light=1.05)


confetti(0.1, 6.1, RUNNER[0] - 0.12, RUNNER[1] + 0.12, 42)
confetti(5.3, 6.2, 0.2, 3.2, 24)
confetti(0.3, 2.2, -6.6, -2.4, 28)

# ---- lamps: a chandelier over the aisle and flat round lamps elsewhere.
def lamp(x, y, z=H, r=0.2):
    f.rod((x, y, F + z - 0.05), (x, y, F + z), r, 'ar_gold', sides=12)
    f.rod((x, y, F + z - 0.11), (x, y, F + z - 0.05), r * 0.55, 'ar_white', (255, 236, 190), sides=12, end_radius=r * 0.85)


for x in (1.8, 4.4):
    rod((x, AISLE, 2.55), (x, AISLE, H), 0.012, GILT, sides=4)
    rod((x, AISLE, 2.50), (x, AISLE, 2.56), 0.09, GILT, sides=10)
    for k in range(6):
        a = k * math.pi / 3
        ex, ey = x + 0.32 * math.cos(a), AISLE + 0.32 * math.sin(a)
        rod((x, AISLE, 2.52), (ex, ey, 2.47), 0.009, GILT, sides=4, caps=False)
        rod((ex, ey, 2.47), (ex, ey, 2.56), 0.022, colour=(255, 232, 175), sides=6, end_radius=0.004)
        f.face([(ex - 0.011, ey, F + 2.465), (ex, ey, F + 2.425), (ex + 0.011, ey, F + 2.465)], (0, -1, 0), 'ar_white', (215, 240, 255), light=1.35)
        f.face([(ex - 0.011, ey, F + 2.465), (ex, ey, F + 2.425), (ex + 0.011, ey, F + 2.465)], (0, 1, 0), 'ar_white', (215, 240, 255), light=1.35)
for x, y in ((-6.6, 1.7), (-2.9, 1.7), (-2.9, -0.8), (3.0, 6.35), (3.3, -4.5), (1.0, -3.3), (7.4, -0.9), (7.4, 4.0)):
    lamp(x, y)

fittings = p.make([f.part()], (0, 0, 0), f.collision, rows=B.rows, name='ar_wed_things')
# The neon glows at night too.
part = fittings.parts[0]
glow = np.unique(np.asarray(part.t)[[i for i in range(len(part.t))
                                     if (p.building.local(fittings.world(part.v[part.t[i]]))[:, 0] > EAST - 0.2).all()
                                     and part.day[part.t[i]][:, 0].max() > 100
                                     and (p.building.local(fittings.world(part.v[part.t[i]]))[:, 2] > F + 0.9).all()
                                     and (np.abs(p.building.local(fittings.world(part.v[part.t[i]]))[:, 1] - AISLE) < 1.15).all()
                                     and part.day[part.t[i]][0, 2] > part.day[part.t[i]][0, 1] * 1.2]])
part.night[glow, :3] = part.day[glow, :3] = np.minimum(part.day[glow, :3].astype(int) * 2, 255)

# ---------------------------------------------------------------------------------------------------- the people
def heading(dx, dy):
    return round(math.degrees(math.atan2(-dx, dy))) % 360


def point(x, y, z):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, z))


def box_(x0, y0, x1, y1, z0, z1):
    return '%s, %s' % (point(x0, y0, z0), point(x1, y1, z1))


p.ini = '''[Indoor.WeddingChapelLV]
Box=%s
Out1=%s
Out2=%s
Out3=%s
Out4=%s
NameText=Wedding Chapel
Sky=4
Windows=1
''' % (box_(-8.0, -6.9, 8.4, 7.2, F - 0.3, TOP + 0.6), box_(-8.3, -7.2, -0.3, -2.25, F - 0.5, 0), box_(-8.3, 5.65, -0.3, 7.5, F - 0.5, 0),
       box_(7.05, -7.2, 8.6, -2.25, F - 0.5, 0), box_(7.05, 5.65, 8.6, 7.5, F - 0.5, 0))

# (model, x, y, height over a standing person, direction, animation, what they do)
PEOPLE = [(150, CX, CY, 0.0, (0, -1), 'INT_OFFICE, OFF_Sit_Bored_Loop', 'the tired clerk on the stool behind the desk'),
          (249, 7.15, AISLE, STEP, (-1, 0), 'GRAVEYARD, prst_loopa', 'the man in the glittering coat, holds the ceremony'),
          (91, 5.78, AISLE + 0.36, 0.0, (1, 0), 'DEALER, DEALER_IDLE', 'the bride in white'),
          (187, 5.78, AISLE - 0.36, 0.0, (1, 0), 'PED, XPRESSscratch', 'the groom, nervous'),
          (235, PEW_X[0] + 0.33, SOUTH_PEW[0] + 0.55, -0.03, (1, 0), 'INT_HOUSE, LOU_Loop', 'the guest who sleeps in the last pew')]
p.ini += '\n[Crowd.WeddingChapelLV]\nCenter=%s\nRadius=45\n' % point(0, 0, F + 1.0) + ''.join(
    'Ped%d=%d, %s, %d\nPed%dAnim=%s\n' % (i + 1, c[0], point(c[1], c[2], F + 1.0 + c[3]), heading(*c[4]), i + 1, c[5]) for i, c in enumerate(PEOPLE))

# A guest or a couple that comes in from the street: the desk, the rail, the back of the chapel, the photo corner.
GROUND = -6.70
NODES = [(-9.6, 1.66), (-7.0, 1.66), (-4.6, 1.66), (-3.0, 3.15), (-3.5, -0.75), (-1.0, 1.66), (0.55, 1.66), (0.55, -1.0), (0.8, -1.8),
         (1.2, -3.2), (2.7, -4.5), (0.5, 3.0), (0.5, 6.3)]
LINKS = [(1, 2), (2, 3), (3, 4), (3, 5), (3, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 11), (7, 12), (12, 13)]
SPOTS = [(5, (0, -1), 'looks at the dresses and jackets'), (11, (1, 0), 'looks at the painted sunset'),
         (13, (1, 0), 'watches the ceremony from the back')]
EXITS = [(-12.0, -11.0), (-10.5, 19.0)]
p.ini += '''
[Shop.WeddingChapelLV]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=25,70
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=4, %d
''' % (point(-1.0, 1.0, F + 1.0), *[point(x, y, GROUND + 1.0) for x, y in EXITS],
       '\n'.join('Node%d=%s' % (i + 1, point(x, y, (F if x > -8.1 else GROUND) + 1.0)) for i, (x, y) in enumerate(NODES)),
       ','.join('%d-%d' % q for q in LINKS), '\n'.join('Spot%d=%d, %d' % (i + 1, n, heading(*d)) for i, (n, d, _) in enumerate(SPOTS)),
       heading(0, 1))

# ---------------------------------------------------------------------------------------------------- what must work
p.map_lines.append('NoOccluder=2467.39, 1283.28, 0.770373')
p.street = local(-10.2, 1.66, -6.2)
p.opening((-8.15, W_DOOR[0], F), (WEST, W_DOOR[1], DOOR_TOP), axis=0)
p.opening((N_DOOR[0], NORTH, F), (N_DOOR[1], 7.30, DOOR_TOP))
p.opening((S_DOOR[0], -7.06, F), (S_DOOR[1], SOUTH, S_TOP))
p.goals = {name: local(x, y, F + 0.5) for name, (x, y) in {
    'inside the front door': (-7.0, 1.66), 'at the desk': (-3.0, 3.1), 'behind the desk': (-4.7, 4.9), 'flower rack': (-6.6, 3.6),
    'couch': (-6.5, -0.25), 'rail of clothes': (-3.4, -1.0), 'booth': (-0.7, -1.6), 'aisle': (3.0, AISLE), 'before the altar': (5.6, AISLE),
    'organ': (6.6, 4.2), 'north door': (3.35, 6.4), 'photo corner': (2.6, -4.5), 'bench': (5.2, -4.5), 'cake': (3.6, -5.6)}.items()}
p.goals['outside the double door'] = local(1.3, -9.2, -6.2)
EYES = [local(x, y, F + 1.65) for x, y in ((-7.0, 1.66), (-4.0, 1.0), (-3.0, 3.1), (-6.5, 3.6), (-2.0, -1.2), (1.0, AISLE), (5.6, AISLE),
                                           (3.0, 6.3), (6.8, 4.2), (6.8, -1.2), (1.2, -3.2), (3.0, -4.5), (1.2, -6.0), (-6.8, -0.4), (3.35, 6.5))]


def views():
    """out/WeddingChapelLV: progress.png, and a sheet of views."""
    folder = p.save()
    things = p.things()

    def eye(e, t, size=(800, 500), fov=75, **kw):
        return scene.picture(kw.pop('things', things), local(e[0], e[1], e[2]), local(t[0], t[1], t[2]), size, fov, **kw)
    Z = F + 1.65
    eye((0.15, 0.2, F + 2.15), (6.8, 2.2, F + 1.0), (1600, 900), 88).save(os.path.join(folder, 'progress.png'))
    shots = [eye((-19.0, 1.5, -4.6), (-7.0, 1.7, -4.8), fov=65), eye((-15.0, 15.0, -2.0), (0, 0, -5.0), fov=70),
             eye((-7.4, 0.4, Z), (-2.0, 3.6, F + 1.1), fov=85), eye((-6.6, 3.4, Z), (-2.6, -1.8, F + 1.0), fov=85),
             eye((-2.0, 0.9, Z), (-7.4, 2.8, F + 1.0), fov=85), eye((-2.9, 1.8, Z), (-3.0, 5.5, F + 1.45), fov=70),
             eye((-1.5, 1.72, Z), (8.3, 1.72, F + 1.1), fov=75), eye((2.6, AISLE, Z), (8.3, AISLE, F + 1.35), fov=65),
             eye((7.0, 0.2, F + 2.0), (1.0, 3.0, F + 0.6), fov=85), eye((5.5, 2.6, Z), (7.8, 5.4, F + 0.7), fov=75),
             eye((5.0, 6.2, Z), (0.5, 4.5, F + 0.8), fov=85), eye((5.4, 0.0, Z), (7.8, -1.8, F + 0.8), fov=75),
             eye((0.3, -3.0, Z), (6.5, -5.2, F + 1.0), fov=80), eye((5.6, -2.8, Z), (1.0, -6.6, F + 0.8), fov=85),
             eye((2.6, -5.5, Z), (3.9, -6.6, F + 0.7), fov=75), eye((1.4, -12.0, -4.8), (1.3, -6.0, -5.3), fov=60),
             eye((-0.5, -1.0, 6.0), (-0.4, -0.3, -6.0), (800, 500), 70, cut=local(0, 0, TOP - 0.4)[2]),
             eye((-0.5, -0.5, 16.0), (-0.4, -0.3, -6.0), (800, 500), 45, cut=local(0, 0, F + 1.2)[2], collision=True)]
    sheet = Image.new('RGB', (1600, 500 * len(shots) // 2))
    for i, v in enumerate(shots):
        sheet.paste(v, (800 * (i % 2), 500 * (i // 2)))
    sheet.save(os.path.join(folder, 'views.png'))


if __name__ == '__main__':
    problems = sets.clashes(p) + p.check(EYES)
    print('\n'.join(problems) or 'every check passed')
    views()
    print('saved')
