"""Cavendish & Pike, auctioneers, in the shop arcade below the Rodeo terrace, on the road out of Los Santos to the west (model
sunset11_law2). It is the viewing day before a sale.

The arcade has six arches with painted dark glass and painted doors. All six become real: the two arches that show doors get double
doors, the other four become shop windows. The louvres in the round tops of the arches stay as they are.

West half: the saleroom, with the rostrum and its gavel, the clerk's desk with two telephones, rows of chairs and the next lot on an
easel. East half: the lots on a long table and on plinths, a longcase clock, a chaise longue, a glazed cabinet, and crated paintings.

All positions are (a, b, z): a goes along the front to the right of someone who looks in from the street, b goes into the building
from the inner face of the front wall, and z is up from the pavement."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import cut
import film
import life
import pictures
import scene
import sets
from place import Place

p = Place('RodeoAuction', 'sunset11_law2', (282, -1436), 101160)
building = p.building                       # the model is not turned

YAW = 207.06                                # the direction of the front, along a
_a = math.radians(YAW)
ALONG, IN = np.array((math.cos(_a), math.sin(_a), 0)), np.array((-math.sin(_a), math.cos(_a), 0))
ORIGIN = np.array((9.62, 19.30, -13.91)) - 0.45 * ALONG + 0.15 * IN        # where a, b and z are 0

W, D = 19.35, 9.0
F = 0.04                                    # our floor over the pavement
H = 4.34                                    # the ceiling
ARCHES = [(u + 0.45, u + 0.45 + 2.255) for u in (0.0, 3.07, 6.18, 10.01, 13.11, 16.19)]
DOOR_ARCHES = (2, 3)                        # these two show doors outside
TOP = 3.59                                  # the top of the glass under the louvres
OUT_B = -0.43                               # the outer face of the wall
GLASS_B = -0.16                             # where the arches have their glass


def local(a, b, z=0.0):
    return ORIGIN + a * ALONG + b * IN + (0, 0, z)


def world(a, b, z=0.0):
    return p.world(local(a, b, z))[0]


# ---------------------------------------------------------------------------------------------------------------- textures
def font(size, name='timesbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def noise(a, seed, amount):
    rng = np.random.default_rng(seed)
    return Image.fromarray(np.clip(a + rng.normal(0, amount, a.shape[:2])[..., None], 0, 255).astype(np.uint8))


def surfaces():
    rng = np.random.default_rng(31)
    # A herringbone floor: blocks of 4 x 1 squares of 16 pixels, which repeat every 8 squares.
    a = np.zeros((256, 256, 3))
    grid = np.zeros((16, 16), int)
    tones = [rng.uniform(0.82, 1.16) for _ in range(64)]
    for y in range(16):
        for x in range(16):
            k = (x - y) % 8
            flat = k < 4                    # a block that lies along x, and else along y
            index = ((x - k) % 16 + 16 * y) if flat else (x + 16 * ((y - (7 - k)) % 16))
            tone = tones[index % 64]
            block = np.tile(np.array((142, 94, 54.0)) * tone, (16, 16, 1))
            grain = rng.normal(0, 0.05, 16)
            block *= 1 + (grain[:, None, None] if flat else grain[None, :, None])
            if flat:
                block[:1] *= 0.62
                if k == 0:
                    block[:, :1] *= 0.62
            else:
                block[:, :1] *= 0.62
                if k == 7:
                    block[:1] *= 0.62
            a[16 * y:16 * y + 16, 16 * x:16 * x + 16] = block
    p.texture('au_floor', noise(a, 32, 3), plain=True)

    # Green damask: a stylised flower in a lattice, a little paler than the ground.
    image = Image.new('RGB', (256, 256), (44, 74, 62))
    d = ImageDraw.Draw(image)
    pale = (62, 98, 80)
    for cx, cy in ((64, 64), (192, 192), (192, -64), (-64, 192), (64, 320), (320, 64), (192, 64 - 256), (64, 64 + 256)):
        for k in range(8):
            t = k * math.pi / 4
            x, y = cx + 26 * math.cos(t), cy + 34 * math.sin(t)
            d.ellipse((x - 9, y - 13, x + 9, y + 13), fill=pale)
        d.ellipse((cx - 14, cy - 18, cx + 14, cy + 18), fill=(52, 86, 70), outline=pale, width=4)
        d.polygon([(cx, cy - 70), (cx + 10, cy - 52), (cx, cy - 40), (cx - 10, cy - 52)], fill=pale)
        d.polygon([(cx, cy + 70), (cx + 10, cy + 52), (cx, cy + 40), (cx - 10, cy + 52)], fill=pale)
    for k in range(-256, 512, 128):
        d.line((k, 0, k + 256, 256), fill=(56, 90, 74), width=2)
        d.line((k + 256, 0, k, 256), fill=(56, 90, 74), width=2)
    p.texture('au_damask', noise(np.asarray(image, float), 33, 3), plain=True)

    x = np.tile(np.arange(256), (256, 1))
    fold = 0.66 + 0.34 * np.abs(np.sin(x / 256 * 6 * math.pi + 0.6 * np.sin(x / 37))) ** 1.4
    p.texture('au_velvet', noise(fold[..., None] * np.array((128, 26, 36), float), 34, 4), plain=True)
    p.texture('au_paint', noise(np.full((64, 64, 3), 236, float), 35, 3), plain=True)

    image = Image.new('RGB', (256, 256), (124, 30, 34))      # the runner between the chairs, with a border
    d = ImageDraw.Draw(image)
    for inset, colour, width in ((10, (206, 170, 96), 6), (22, (60, 16, 24), 8), (34, (206, 170, 96), 3)):
        d.line((inset, 0, inset, 256), fill=colour, width=width)
        d.line((255 - inset, 0, 255 - inset, 256), fill=colour, width=width)
    for y in range(0, 256, 64):
        d.polygon([(128, y + 8), (158, y + 32), (128, y + 56), (98, y + 32)], outline=(178, 130, 80), width=4)
        d.ellipse((120, y + 24, 136, y + 40), fill=(206, 170, 96))
    p.texture('au_runner', noise(np.asarray(image, float), 36, 8), plain=True)


surfaces()

# The paintings are pictures of the game.
ART = {'yachts': ('picture_frame', 34), 'lake': ('picture_frame', 5), 'hills': ('picture_frame', 23), 'rose': ('picture_frame', 29),
       'church': ('picture_frame', 33), 'cat': ('picture_frame', 7), 'rowboat': ('picture_frame_clip', 6), 'ship': ('picture_frame', 19),
       'harbour': ('picture_frame_clip', 4), 'bridge': ('picture_frame', 28), 'city': ('picture_frame', 3), 'palms': ('picture_frame_clip', 8)}
ART_CELLS = {}


def art():
    sheet = Image.new('RGB', (1024, 1024), (70, 60, 50))
    for k, (name, (archive, n)) in enumerate(ART.items()):
        x, y = (k % 4) * 256, (k // 4) * 256
        inner = (0.1, 0.1, 0.9, 0.9) if name not in ('rose', 'cat', 'church') else (0.17, 0.17, 0.83, 0.83)
        sheet.paste(pictures.crop(archive, 'cj_painting%d' % n, inner, (256, 256)).convert('RGB'), (x, y))
        ART_CELLS[name] = ((x + 2) / 1024, (y + 2) / 1024, (x + 254) / 1024, (y + 254) / 1024)
    # A map of the state from the radar of the game, as an old survey map.
    old = np.asarray(pictures.state_map(size=(512, 512)).convert('L'), float)
    old = np.array((86, 62, 40), float) + (old / 255)[..., None] * np.array((150, 148, 126), float)
    sheet.paste(noise(old, 41, 4).resize((256, 256)), (0, 768))
    ART_CELLS['map'] = (2 / 1024, 770 / 1024, 254 / 1024, 1022 / 1024)
    p.texture('au_art', sheet)


art()

INK, CREAM, RED, BRASS_INK, GREEN = (38, 30, 26), (238, 229, 200), (128, 32, 30), (52, 36, 10), (34, 58, 48)
CELLS, ATLASES, _shelf = {}, [], [0, 0, 0]


def cell(name, image):
    """Put a paper on the next free place of the sheets. CELLS[name]: the sheet, and where the paper is on it."""
    w, h = image.size
    x, y, row = _shelf
    if x + w > 1024:
        x, y, row = 0, y + row + 4, 0
    if not ATLASES or y + h > 1024:
        ATLASES.append(Image.new('RGB', (1024, 1024), CREAM))
        x, y, row = 0, 0, 0
    ATLASES[-1].paste(image, (x, y))
    CELLS[name] = ('au_papers%d' % len(ATLASES), (x + 1) / 1024, (y + 1) / 1024, (x + w - 1) / 1024, (y + h - 1) / 1024)
    _shelf[:] = [x + w + 4, y, max(row, h)]


def paper(name, size, ground, lines, border=None):
    """lines: (text, height as a share, letter size, colour, font)."""
    w, h = size
    image = Image.new('RGB', size, ground)
    d = ImageDraw.Draw(image)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(2, w // 100))
    for text, y, letters, colour, face in lines:
        f = font(letters, face)
        while d.textlength(text, font=f) > w * 0.86 and f.size > 8:
            f = font(f.size - 1, face)
        d.text((w / 2, y * h), text, font=f, fill=colour, anchor='mm')
    cell(name, noise(np.asarray(image, float), len(name), 3))


GOLD = (222, 186, 108)
paper('sign', (1024, 176), GREEN, [('CAVENDISH & PIKE', .38, 92, GOLD, 'timesbd'), ('AUCTIONEERS  AND  VALUERS', .78, 42, CREAM, 'times')], GOLD)
paper('board', (640, 360), GREEN, [('CAVENDISH', .2, 88, GOLD, 'timesbd'), ('& PIKE', .43, 88, GOLD, 'timesbd'),
                                   ('Auctioneers and Valuers', .66, 44, CREAM, 'timesi'), ('ESTABLISHED 1911', .83, 36, GOLD, 'times')], GOLD)
paper('plaque', (360, 300), (182, 146, 82), [('VIEWING', .2, 62, BRASS_INK, 'timesbd'), ('TODAY', .42, 62, BRASS_INK, 'timesbd'),
                                             ('Sale on Saturday', .66, 34, BRASS_INK, 'timesi'), ('at two o\'clock', .82, 34, BRASS_INK, 'timesi')], BRASS_INK)
paper('sale', (384, 256), CREAM, [('FINE ART SALE', .17, 46, RED, 'timesbd'), ('Pictures, silver, furniture', .42, 30, INK, 'timesi'),
                                  ('Saturday, 2 p.m.', .62, 34, INK, 'timesbd'), ('Catalogue $5', .84, 28, INK, 'times')], INK)
paper('catalogue', (192, 256), (92, 28, 32), [('CAVENDISH', .18, 30, GOLD, 'timesbd'), ('& PIKE', .3, 30, GOLD, 'timesbd'),
                                              ('Fine Art Sale', .56, 26, CREAM, 'timesi'), ('1992', .8, 28, GOLD, 'timesbd')], GOLD)
paper('phones', (320, 128), CREAM, [('TELEPHONE BIDS', .34, 36, GREEN, 'timesbd'), ('booked at the desk', .72, 28, INK, 'timesi')], GREEN)
paper('boot', (320, 192), CREAM, [('LOT 13', .18, 40, RED, 'timesbd'), ('A boot, left foot.', .48, 30, INK, 'times'),
                                  ('The other one is', .68, 28, INK, 'timesi'), ('still being worn.', .85, 28, INK, 'timesi')], INK)
paper('rules', (320, 384), CREAM, [('CONDITIONS OF SALE', .09, 28, INK, 'timesbd')] + [
    (t, .21 + .082 * i, 23, INK, 'times') for i, t in enumerate(('The highest bidder buys.', 'Lots are sold as they are.',
                                                                'A premium of ten percent', 'is added to the price.', 'Pay and collect by Monday.',
                                                                'The auctioneer may refuse', 'any bid.', 'No refunds.'))], INK)
paper('ledger', (256, 192), (236, 232, 214), [('LOT     BIDDER     $', .1, 22, INK, 'courbd')] + [
    ('%2d  ........  .......' % n, .24 + .11 * i, 20, (30, 40, 90), 'cour') for i, n in enumerate(range(8, 15))])
paper('crate', (256, 128), (168, 134, 92), [('FRAGILE', .3, 46, (110, 30, 24), 'arialbd'), ('CAVENDISH & PIKE', .63, 24, INK, 'arialbd'),
                                            ('THIS SIDE UP', .85, 22, INK, 'arialbd')])
for n in range(1, 25):
    paper('lot%d' % n, (80, 56), CREAM, [('LOT', .24, 16, INK, 'arial'), (str(n), .66, 32, INK, 'arialbd')], INK)
paper('crest', (192, 192), (182, 146, 82), [('C & P', .42, 54, BRASS_INK, 'timesbd'), ('1911', .72, 32, BRASS_INK, 'times')], BRASS_INK)
face_ = Image.new('RGB', (192, 192), (232, 222, 190))       # the dial of the longcase clock
_d = ImageDraw.Draw(face_)
_d.ellipse((8, 8, 183, 183), outline=(150, 110, 50), width=8)
for k, roman in enumerate(('XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')):
    t = k * math.pi / 6
    _d.text((96 + 66 * math.sin(t), 96 - 66 * math.cos(t)), roman, font=font(17), fill=INK, anchor='mm')
_d.line((96, 96, 96 - 34, 96 - 20), fill=INK, width=7)
_d.line((96, 96, 96 + 2, 96 - 52), fill=INK, width=4)
_d.ellipse((89, 89, 103, 103), fill=(150, 110, 50))
cell('dial', face_)
for n, atlas in enumerate(ATLASES):
    p.texture('au_papers%d' % (n + 1), atlas)

# ---------------------------------------------------------------------------------------------------------------- tools
s = sets.Set(p, 'room', local(0, 0), YAW - 90, 3)         # in the set, x is a, y is b and z is z
q = s.mesh
PAINT, WOOD, METAL = 'au_paint', 'cj_wood1', 'metalic_64'
WHITE, BLACK = (255, 255, 255), (28, 26, 28)
IVORY, GILT, BRASS, SILVER = (242, 232, 208), (212, 168, 78), (220, 176, 90), (226, 230, 236)
MAHOGANY, DARKWOOD, BRONZE, MARBLE = (122, 66, 44), (86, 52, 36), (70, 58, 46), (228, 224, 216)


def box(a0, b0, z0, a1, b1, z1, texture=WOOD, colour=WHITE, skip='', tile=1.0, solid=False, light=1.0):
    q.box((a0, b0, z0), (a1, b1, z1), texture, colour, tile, False, skip, light=light)
    if solid:
        q.solid((a0, b0, z0), (a1, b1, z1))


def face(points, normal, texture=PAINT, colour=WHITE, light=None, uv=None, tile=1.0):
    q.face(points, normal, texture, colour, tile, False, light, uv)


def rod(start, end, radius, colour=BRASS, sides=6, far=None, texture=METAL, caps=False):
    q.rod(start, end, radius, texture, colour, sides, caps, far)


def disc(a, b, z, radius, texture=PAINT, colour=WHITE, sides=10, light=None, up=1):
    face([(a + radius * math.cos(k), b + radius * math.sin(k), z) for k in np.arange(sides) * 2 * math.pi / sides], (0, 0, up),
         texture, colour, light)


def lathe(a, b, z, profile, colour, sides=10, texture=PAINT):
    """A round thing from rings (height over z, radius)."""
    for (z0, r0), (z1, r1) in zip(profile, profile[1:]):
        rod((a, b, z + z0), (a, b, z + z1), max(r0, 0.004), colour, sides, max(r1, 0.004), texture)
    disc(a, b, z + profile[-1][0], max(profile[-1][1], 0.004), texture, colour, sides)
    disc(a, b, z + profile[0][0], max(profile[0][1], 0.004), texture, colour, sides, up=-1)


def card(name, corners, normal, texture=None, light=1.0):
    """A paper, or with `texture` a part of another sheet. corners: lower left, lower right, upper right, upper left, as who looks
    at it sees them."""
    if texture:
        u0, v0, u1, v1 = ART_CELLS[name]
    else:
        texture, u0, v0, u1, v1 = CELLS[name]
    face(corners, normal, texture, light=light, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])


def upright_card(name, a, b, z, width, height, looks, **how):
    """A card that stands upright and faces the direction `looks`: '+a', '-a', '+b' or '-b'."""
    normal = {'+a': (1, 0, 0), '-a': (-1, 0, 0), '+b': (0, 1, 0), '-b': (0, -1, 0)}[looks]
    right = np.array({'+a': (0, 1, 0), '-a': (0, -1, 0), '+b': (-1, 0, 0), '-b': (1, 0, 0)}[looks], float) * width / 2
    at, up = np.array((a, b, z), float), np.array((0, 0, height / 2))
    card(name, [at - right - up, at + right - up, at + right + up, at - right + up], normal, **how)


def tag(n, a, b, z, looks):
    upright_card('lot%d' % n, a, b, z + 0.035, 0.10, 0.07, looks)


def painting(name, a, b, z, width, height, looks, depth=0.035):
    """A painting in a gilt frame whose middle is at z. b or a is the plane of the wall or of the board behind it."""
    out = np.array({'+a': (1, 0, 0), '-a': (-1, 0, 0), '+b': (0, 1, 0), '-b': (0, -1, 0)}[looks], float)
    right = np.array((-out[1], out[0], 0))
    at, up, rim = np.array((a, b, z), float), np.array((0, 0, 1.0)), 0.06
    w, h = width / 2, height / 2
    for x0, x1, z0, z1 in ((-w - rim, w + rim, h, h + rim), (-w - rim, w + rim, -h - rim, -h), (-w - rim, -w, -h, h), (w, w + rim, -h, h)):
        corners = [at + right * x + up * zz + out * yy for x in (x0, x1) for zz in (z0, z1) for yy in (0, depth)]
        q.box(np.min(corners, 0), np.max(corners, 0), METAL, GILT, 0.6, False,
              {'+a': 'x', '-a': 'X', '+b': 'y', '-b': 'Y'}[looks])
    front = at + out * 0.012
    card(name, [front - right * w - up * h, front + right * w - up * h, front + right * w + up * h, front - right * w + up * h],
         out, 'au_art', 1.05)


def plinth(a, b, height=0.9, size=0.36, colour=MARBLE):
    r = size / 2
    box(a - r - 0.04, b - r - 0.04, F, a + r + 0.04, b + r + 0.04, F + 0.08, PAINT, colour, 'z')
    box(a - r + 0.03, b - r + 0.03, F + 0.08, a + r - 0.03, b + r - 0.03, F + height - 0.06, PAINT, colour, 'zZ')
    box(a - r - 0.02, b - r - 0.02, F + height - 0.06, a + r + 0.02, b + r + 0.02, F + height, PAINT, colour)
    q.solid((a - r - 0.04, b - r - 0.04, F), (a + r + 0.04, b + r + 0.04, F + height + 0.45))
    s.occupies((a - r - 0.04, b - r - 0.04, F), (a + r + 0.04, b + r + 0.04, F + height))


# ---------------------------------------------------------------------------------------------------------------- the shell
# the floor, with the reveals of the arches
face([(0, 0, F), (W, 0, F), (W, D, F), (0, D, F)], (0, 0, 1), 'au_floor', (246, 236, 224), 0.95, tile=2.0)
q.collision.add_faces(np.array([(0, 0, F), (W, 0, F), (W, D, F), (0, D, F)], float), np.array([(0, 1, 2), (0, 2, 3)]), 4)
for a0, a1 in ARCHES:
    face([(a0, GLASS_B, F), (a1, GLASS_B, F), (a1, 0, F), (a0, 0, F)], (0, 0, 1), WOOD, (132, 100, 76), 0.9)
    face([(a0, GLASS_B, 0), (a1, GLASS_B, 0), (a1, GLASS_B, F), (a0, GLASS_B, F)], (0, -1, 0), WOOD, DARKWOOD, 0.8)
    q.collision.add_faces(np.array([(a0, GLASS_B, F), (a1, GLASS_B, F), (a1, 0, F), (a0, 0, F)], float), np.array([(0, 1, 2), (0, 2, 3)]), 4)
    for a, side in ((a0, 1), (a1, -1)):
        face([(a, GLASS_B, F), (a, 0, F), (a, 0, TOP), (a, GLASS_B, TOP)], (side, 0, 0), PAINT, IVORY, 0.85)
    face([(a0, GLASS_B, TOP), (a1, GLASS_B, TOP), (a1, 0, TOP), (a0, 0, TOP)], (0, 0, -1), PAINT, IVORY, 0.75)

# A stone step under each arch, from the outer face of the wall to the glass.
for a0, a1 in ARCHES:
    face([(a0, OUT_B - 0.04, F), (a1, OUT_B - 0.04, F), (a1, GLASS_B, F), (a0, GLASS_B, F)], (0, 0, 1), PAINT, (190, 182, 168), 0.95)
    face([(a0, OUT_B - 0.04, 0), (a1, OUT_B - 0.04, 0), (a1, OUT_B - 0.04, F), (a0, OUT_B - 0.04, F)], (0, -1, 0), PAINT, (160, 152, 140))
    q.collision.add_faces(np.array([(a0, OUT_B - 0.04, F), (a1, OUT_B - 0.04, F), (a1, GLASS_B, F), (a0, GLASS_B, F)], float),
                          np.array([(0, 1, 2), (0, 2, 3)]), 4)

# The walls: wooden panels up to the hip, damask above, a cornice. Each wall is a rectangle from `low` to `high` along it.
DADO = 1.05


def wall(side, low, high, z0=F, z1=H):
    normal = {'W': (1, 0, 0), 'E': (-1, 0, 0), 'N': (0, -1, 0), 'S': (0, 1, 0)}[side]
    at = {'W': lambda x, z: (0, x, z), 'E': lambda x, z: (W, x, z), 'N': lambda x, z: (x, D, z), 'S': lambda x, z: (x, 0, z)}[side]
    for bottom, top, texture, colour, tile in ((F, DADO, WOOD, (150, 100, 70), 1.0), (DADO, H, 'au_damask', WHITE, 1.1)):
        bottom, top = max(bottom, z0), min(top, z1)
        if top > bottom:
            face([at(low, bottom), at(high, bottom), at(high, top), at(low, top)], normal, texture, colour, 0.92, tile=tile)


def moulding(side, low, high, z0, z1, deep, texture=WOOD, colour=WHITE):
    a0, b0, a1, b1, skip = {'W': (0, low, deep, high, 'x'), 'E': (W - deep, low, W, high, 'X'), 'N': (low, D - deep, high, D, 'Y'),
                            'S': (low, 0, high, deep, 'y')}[side]
    box(a0, b0, z0, a1, b1, z1, texture, colour, skip)


for side, length in (('W', D), ('E', D), ('N', W)):
    wall(side, 0, length)
    moulding(side, 0, length, F, F + 0.14, 0.035, colour=DARKWOOD)
    moulding(side, 0, length, DADO, DADO + 0.06, 0.045, colour=DARKWOOD)
    moulding(side, 0, length, H - 0.55, H - 0.51, 0.025, PAINT, GILT)          # the picture rail
    moulding(side, 0, length, H - 0.16, H, 0.09, PAINT, IVORY)
    for x in np.arange(0.75, length - 0.3, 0.9):                                 # the fields of the panels
        for z in (0.3, 0.86):
            moulding(side, x - 0.33, x + 0.33, z, z + 0.022, 0.014, colour=(96, 62, 46))
        for y in (x - 0.33, x + 0.308):
            moulding(side, y, y + 0.022, 0.322, 0.86, 0.014, colour=(96, 62, 46))
# the front wall between and over the arches
edges = [0.0] + [e for arch in ARCHES for e in arch] + [W]
for i in range(0, len(edges), 2):
    wall('S', edges[i], edges[i + 1], F, TOP)
    moulding('S', edges[i], edges[i + 1], F, F + 0.14, 0.03, colour=DARKWOOD)
    moulding('S', edges[i], edges[i + 1], DADO, DADO + 0.06, 0.035, colour=DARKWOOD)
wall('S', 0, W, TOP, H)
moulding('S', 0, W, H - 0.16, H, 0.09, PAINT, IVORY)
moulding('S', 0, W, TOP, TOP + 0.1, 0.05, colour=DARKWOOD)
for low, high in (((-0.15, -0.0), (0, D)), ((W, 0), (W + 0.15, D)), ((-0.15, D), (W + 0.15, D + 0.15))):
    q.solid((*low, 0), (*high, H))
for i in range(0, len(edges), 2):
    q.solid((edges[i], GLASS_B, 0), (edges[i + 1], 0, H))
for a0, a1 in ARCHES:
    q.solid((a0, GLASS_B, TOP), (a1, 0, H))

# the ceiling, with beams
face([(0, 0, H), (W, 0, H), (W, D, H), (0, D, H)], (0, 0, -1), PAINT, (238, 233, 220), 0.92, tile=3.0)
for a in (3.2, 6.4, 9.45, 12.9, 16.1):
    box(a - 0.09, 0, H - 0.14, a + 0.09, D, H, PAINT, (226, 218, 198), 'Z')
for b in (2.2, 6.8):
    box(0, b - 0.06, H - 0.08, W, b + 0.06, H, PAINT, (226, 218, 198), 'Z')

# two columns between the saleroom and the lots
for b in (2.6, 6.4):
    a = 9.45
    box(a - 0.2, b - 0.2, F, a + 0.2, b + 0.2, F + 0.42, WOOD, DARKWOOD, 'z')
    rod((a, b, F + 0.42), (a, b, H - 0.34), 0.13, IVORY, 10, 0.11, PAINT)
    for z, r in ((F + 0.42, 0.17), (H - 0.42, 0.16)):
        rod((a, b, z), (a, b, z + 0.08), r, GILT, 10, None, METAL, True)
    box(a - 0.19, b - 0.19, H - 0.34, a + 0.19, b + 0.19, H - 0.14, PAINT, IVORY, 'Z')
    q.solid((a - 0.2, b - 0.2, F), (a + 0.2, b + 0.2, H))
    s.occupies((a - 0.2, b - 0.2, F), (a + 0.2, b + 0.2, F + 1.0))


def chandelier(a, b, drop, arms):
    z = H - drop
    disc(a, b, H - 0.006, 0.22, METAL, BRASS, 10, 0.9, -1)
    rod((a, b, z + 0.45), (a, b, H), 0.014, BRASS, 4)
    lathe(a, b, z - 0.12, [(0, 0.02), (0.07, 0.085), (0.2, 0.03), (0.42, 0.055), (0.57, 0.015)], BRASS, 8, METAL)
    for k in range(arms):
        t = 2 * math.pi * (k + 0.5) / arms
        x, y = a + 0.48 * math.cos(t), b + 0.48 * math.sin(t)
        mx, my = a + 0.26 * math.cos(t), b + 0.26 * math.sin(t)
        rod((a, b, z), (mx, my, z - 0.1), 0.012, BRASS, 4)
        rod((mx, my, z - 0.1), (x, y, z + 0.02), 0.012, BRASS, 4)
        disc(x, y, z + 0.03, 0.05, METAL, BRASS, 6)
        rod((x, y, z + 0.03), (x, y, z + 0.13), 0.014, IVORY, 5, None, PAINT)
        rod((x, y, z + 0.13), (x, y, z + 0.19), 0.022, (255, 232, 170), 5, 0.004, PAINT)
        for sign in (1, -1):
            face([(x, y, z), (x + 0.02, y, z - 0.05), (x, y, z - 0.11), (x - 0.02, y, z - 0.05)], (0, sign, 0), PAINT, (228, 238, 246), 1.35)


chandelier(4.8, 4.5, 1.25, 8)
chandelier(14.6, 4.5, 1.25, 8)

# ---------------------------------------------------------------------------------------------------------------- the rostrum
DAIS = F + 0.22
box(0.0, 3.2, F, 1.5, 5.8, DAIS, WOOD, (128, 84, 58), 'zx', solid=True)
box(1.47, 3.17, DAIS - 0.04, 1.53, 5.83, DAIS + 0.004, METAL, GILT, 'z')
# the pulpit: a front with a panel, two cheeks and a sloping top; the auctioneer stands behind it, at the lower a
box(1.18, 3.98, DAIS, 1.26, 5.02, DAIS + 1.02, WOOD, MAHOGANY, 'z')
for b in (3.98, 4.94):
    box(0.86, b, DAIS, 1.18, b + 0.08, DAIS + 1.02, WOOD, MAHOGANY, 'z')
for b0, b1, z0, z1 in ((4.12, 4.88, 0.18, 0.21), (4.12, 4.88, 0.82, 0.85), (4.12, 4.15, 0.21, 0.82), (4.85, 4.88, 0.21, 0.82)):
    box(1.26, b0, DAIS + z0, 1.275, b1, DAIS + z1, METAL, GILT, 'x')
disc_at = (1.262, 4.5, DAIS + 0.52)
upright_card('crest', disc_at[0] + 0.006, 4.5, disc_at[2], 0.34, 0.34, '+a')
box(0.8, 3.92, DAIS + 1.02, 1.34, 5.08, DAIS + 1.07, WOOD, DARKWOOD)
q.solid((0.86, 3.98, DAIS), (1.3, 5.02, DAIS + 1.07))
s.occupies((0.86, 3.98, DAIS), (1.3, 5.02, DAIS + 1.07))
TOP_R = DAIS + 1.07
# the gavel on its block, and the open book of the lots
box(1.02, 4.12, TOP_R, 1.14, 4.24, TOP_R + 0.025, WOOD, (176, 120, 78), 'z')
rod((1.08, 4.13, TOP_R + 0.055), (1.08, 4.23, TOP_R + 0.055), 0.03, (164, 104, 62), 8, None, WOOD, True)
rod((1.08, 4.18, TOP_R + 0.055), (0.9, 4.27, TOP_R + 0.012), 0.011, (176, 120, 78), 5, None, WOOD, True)
for b0 in (4.42, 4.66):
    card('ledger', [(0.9, b0 + 0.23, TOP_R + 0.006), (0.9, b0, TOP_R + 0.006), (1.2, b0, TOP_R + 0.006), (1.2, b0 + 0.23, TOP_R + 0.006)], (0, 0, 1))
# behind it: a red cloth on a brass rail, and the name of the house
for k in range(8):
    b0, b1 = 2.9 + k * 0.4, 2.9 + (k + 1) * 0.4
    x0, x1 = (0.06, 0.13) if k % 2 == 0 else (0.13, 0.06)
    face([(x0, b0, DAIS), (x1, b1, DAIS), (x1, b1, 3.52), (x0, b0, 3.52)], (1, 0, 0), 'au_velvet', light=1.0 - 0.14 * (k % 2), tile=1.4)
rod((0.15, 2.82, 3.55), (0.15, 6.18, 3.55), 0.022, BRASS, 8, None, METAL, True)
box(0.14, 3.62, 2.02, 0.19, 5.38, 3.06, WOOD, DARKWOOD)
upright_card('board', 0.196, 4.5, 2.54, 1.68, 0.945, '+a')
painting('church', 0.0, 1.0, 2.7, 0.9, 1.1, '+a')
painting('ship', 0.0, 7.55, 2.45, 1.0, 0.85, '+a')
upright_card('rules', 0.02, 8.45, 1.75, 0.45, 0.54, '+a')


# ---------------------------------------------------------------------------------------------------------------- the clerk
def clerk_desk():
    a0, a1, b0, b1 = 1.08, 1.76, 6.85, 8.25
    box(a0 - 0.03, b0 - 0.03, F + 0.72, a1 + 0.03, b1 + 0.03, F + 0.76, WOOD, DARKWOOD)
    for b in (b0, b1 - 0.34):
        box(a0, b, F, a1, b + 0.34, F + 0.72, WOOD, MAHOGANY, 'zZ')
        for z in (0.2, 0.44):
            box(a0 - 0.008, b + 0.05, F + z, a0, b + 0.29, F + z + 0.18, WOOD, (150, 92, 62), 'X')
            box(a0 - 0.022, b + 0.14, F + z + 0.08, a0 - 0.008, b + 0.2, F + z + 0.1, METAL, BRASS)
    box(a1 - 0.04, b0 + 0.34, F + 0.14, a1, b1 - 0.34, F + 0.72, WOOD, MAHOGANY, 'zZ')      # the closed front
    q.solid((a0, b0, F), (a1, b1, F + 0.76))
    s.occupies((a0, b0, F), (a1, b1, F + 0.76))
    z = F + 0.76
    sets.telephone(p, tuple(local(1.53, 7.12, z)), YAW + 180, (110, 30, 34), seed=4)
    sets.telephone(p, tuple(local(1.53, 7.98, z)), YAW + 180, (32, 32, 36), seed=5)
    card('ledger', [(1.15, 7.72, z + 0.004), (1.15, 7.38, z + 0.004), (1.41, 7.38, z + 0.004), (1.41, 7.72, z + 0.004)], (0, 0, 1))
    box(1.53, 7.42, z, 1.71, 7.68, z + 0.1, METAL, (64, 92, 76))                        # the cash box
    q.vessel((1.22, 7.2, z), 0.085, 0.035, 0.042, 0.06, IVORY, (90, 54, 34), PAINT, sides=8)
    disc(1.58, 6.95, z + 0.012, 0.06, METAL, BRASS, 8)                                   # a banker's lamp
    rod((1.58, 6.95, z), (1.58, 6.95, z + 0.27), 0.009, BRASS, 5)
    rod((1.58, 6.88, z + 0.29), (1.58, 7.07, z + 0.29), 0.04, (40, 110, 70), 8, None, PAINT, True)
    upright_card('phones', 1.798, 7.55, F + 0.52, 0.55, 0.22, '+a')


clerk_desk()
SEATS = []


def chair(a, b, looks, colour=MAHOGANY, solid=True):
    """A chair of the saleroom: dark wood with a red seat and an upholstered back. looks: '+a' or '-a'.
    solid=False: for the clerk's chair, which the clerk walks up to sit on."""
    f = {'+a': 1, '-a': -1}[looks]
    at = lambda front, side, z: (a + front * f, b + side, F + z)

    def block(front0, front1, side0, side1, z0, z1, texture=WOOD, tint=colour, skip=''):
        x0, x1 = sorted((a + front0 * f, a + front1 * f))
        box(x0, b + side0, F + z0, x1, b + side1, F + z1, texture, tint, skip)

    block(-0.21, 0.21, -0.22, 0.22, 0.38, 0.43, skip='z')
    block(-0.19, 0.20, -0.20, 0.20, 0.43, 0.47, 'au_velvet', WHITE, 'z')
    for side in (-0.18, 0.18):
        rod(at(0.17, side, 0), at(0.17, side, 0.38), 0.022, colour, 4, 0.026, WOOD)
        rod(at(-0.22, side, 0), at(-0.18, side, 0.43), 0.022, colour, 4, 0.026, WOOD)
        rod(at(-0.18, side, 0.43), at(-0.24, side, 0.94), 0.026, colour, 4, 0.02, WOOD)
    block(-0.262, -0.205, -0.165, 0.165, 0.62, 0.90, 'au_velvet', WHITE)
    block(-0.265, -0.215, -0.2, 0.2, 0.90, 0.95)
    q.solid((a - 0.22, b - 0.22, F), (a + 0.22, b + 0.22, F + (0.47 if solid else 0.3)))     # people step onto 0.3
    if solid:
        x0, x1 = sorted((a - 0.27 * f, a - 0.19 * f))
        q.solid((x0, b - 0.2, F + 0.47), (x1, b + 0.2, F + 0.95))
    s.occupies((a - 0.24, b - 0.23, F), (a + 0.22, b + 0.23, F + 0.47))
    SEATS.append((a, b))


ROWS = (3.25, 4.3, 5.35, 6.4)
for i, a in enumerate(ROWS):
    for k, b in enumerate((2.0, 2.66, 3.32, 5.55, 6.21, 6.87)):
        chair(a, b, '-a')
        if (i, k) in ((0, 1), (0, 4), (1, 3), (2, 0), (3, 2), (3, 5)):        # a catalogue waits on some seats
            x, y = a - 0.06, b - 0.07 + 0.02 * k
            card('catalogue', [(x + 0.1, y, F + 0.475), (x + 0.1, y + 0.14, F + 0.475), (x - 0.09, y + 0.14, F + 0.475), (x - 0.09, y, F + 0.475)],
                 (0, 0, 1))
chair(0.55, 7.55, '+a', DARKWOOD, solid=False)                                                 # the clerk's chair
# the runner from the rostrum between the chairs
face([(1.55, 3.85, F + 0.008), (7.6, 3.85, F + 0.008), (7.6, 5.05, F + 0.008), (1.55, 5.05, F + 0.008)], (0, 0, 1), 'au_runner', light=1.0,
     uv=[(0, 0), (0, 5), (1, 5), (1, 0)])


def easel(a, b, looks, name, width, height, z, n):
    """A painting on an easel. looks: where the front of the painting looks."""
    out = np.array({'+a': (1, 0, 0), '-b': (0, -1, 0)}[looks], float)
    right = np.array((-out[1], out[0], 0))
    at = lambda x, back, zz: tuple(np.array((a, b, F + zz)) + right * x - out * back)
    for x in (-0.36, 0.36):
        rod(at(x * 1.25, -0.02, 0), at(x * 0.3, 0.1, 1.95), 0.022, MAHOGANY, 5, None, WOOD, True)
    rod(at(0, 0.62, 0), at(0, 0.1, 1.9), 0.022, MAHOGANY, 5, None, WOOD, True)
    ledge = z - height / 2 - 0.09
    low = np.minimum(at(-width / 2 - 0.06, -0.06, ledge - 0.04), at(width / 2 + 0.06, 0.05, ledge))
    high = np.maximum(at(-width / 2 - 0.06, -0.06, ledge - 0.04), at(width / 2 + 0.06, 0.05, ledge))
    q.box(low, high, WOOD, MAHOGANY)
    front = np.array((a, b, F + z)) + out * 0.015
    painting(name, *front, width, height, looks)
    board = [front + right * x * (width / 2 + 0.06) + (0, 0, up * (height / 2 + 0.06)) for x, up in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    face(board, tuple(-out), WOOD, (170, 130, 90))
    x, y, zz = front + out * 0.045
    tag(n, x, y, F + ledge - F - 0.075, looks)
    low = np.minimum(at(-width / 2 - 0.08, -0.08, 0), at(width / 2 + 0.08, 0.3, 0))
    high = np.maximum(at(-width / 2 - 0.08, -0.08, 0), at(width / 2 + 0.08, 0.3, 0))
    q.solid((low[0], low[1], F), (high[0], high[1], F + 1.9))
    s.occupies((low[0], low[1], F), (high[0], high[1], F + 1.9))


easel(0.95, 2.2, '+a', 'yachts', 0.85, 0.68, 1.42, 14)          # the lot that is next
# paintings along the back wall of the saleroom, each with its number
for a, name, wide, high, z, n in ((2.6, 'hills', 1.15, 0.85, 2.3, 15), (4.35, 'rose', 0.6, 0.8, 2.05, 16), (5.75, 'lake', 1.25, 0.95, 2.45, 17),
                                  (7.4, 'cat', 0.65, 0.65, 1.95, 18), (8.7, 'bridge', 0.8, 0.65, 2.55, 19)):
    painting(name, a, D, z, wide, high, '-b')
    tag(n, a + wide / 2 - 0.05, D - 0.015, z - high / 2 - 0.19, '-b')
    rod((a, D - 0.01, z + high / 2 + 0.06), (a, D - 0.01, H - 0.53), 0.004, BRASS, 3)

# the catalogues on a small table between the two doors
box(9.2, 0.08, F + 0.72, 10.15, 0.6, F + 0.76, WOOD, DARKWOOD)
for a in (9.24, 10.07):
    for b in (0.11, 0.53):
        box(a, b, F, a + 0.04, b + 0.04, F + 0.72, WOOD, MAHOGANY, 'zZ')
q.solid((9.2, 0.08, F), (10.15, 0.6, F + 0.76))
s.occupies((9.2, 0.08, F), (10.15, 0.6, F + 0.76))
for k in range(4):
    z = F + 0.764 + 0.012 * k
    x, y = 9.3 + 0.008 * k, 0.16 + 0.004 * k
    card('catalogue', [(x, y, z), (x + 0.21, y, z), (x + 0.21, y + 0.29, z), (x, y + 0.29, z)], (0, 0, 1))
upright_card('sale', 9.82, 0.36, F + 0.92, 0.45, 0.3, '+b')
box(9.61, 0.335, F + 0.76, 10.03, 0.355, F + 1.08, WOOD, DARKWOOD, 'z')
upright_card('plaque', (ARCHES[3][1] + ARCHES[4][0]) / 2, OUT_B - 0.02, 1.62, 0.5, 0.42, '-b')

# ---------------------------------------------------------------------------------------------------------------- the lots
# a long table with a green cloth to the floor
TA0, TA1, TB0, TB1, TZ = 13.1, 16.7, 4.05, 4.95, F + 0.82
box(TA0, TB0, F, TA1, TB1, TZ, PAINT, (24, 46, 36), 'z')
box(TA0 - 0.015, TB0 - 0.015, TZ - 0.07, TA1 + 0.015, TB1 + 0.015, TZ + 0.004, PAINT, (28, 56, 44), 'z')
box(TA0 - 0.018, TB0 - 0.018, TZ - 0.085, TA1 + 0.018, TB1 + 0.018, TZ - 0.07, METAL, GILT, 'zZ')
q.solid((TA0, TB0, F), (TA1, TB1, TZ + 0.3))
s.occupies((TA0, TB0, F), (TA1, TB1, TZ))
Z = TZ + 0.006
# silver: a teapot, a jug and two candlesticks
lathe(13.45, 4.5, Z, [(0, 0.06), (0.03, 0.09), (0.1, 0.085), (0.14, 0.04), (0.17, 0.012), (0.19, 0.02)], SILVER, 10, METAL)
rod((13.52, 4.5, Z + 0.06), (13.62, 4.5, Z + 0.15), 0.016, SILVER, 5, 0.009)
rod((13.37, 4.5, Z + 0.11), (13.31, 4.5, Z + 0.07), 0.009, SILVER, 4)
rod((13.31, 4.5, Z + 0.07), (13.38, 4.5, Z + 0.035), 0.009, SILVER, 4)
lathe(13.74, 4.36, Z, [(0, 0.035), (0.02, 0.05), (0.09, 0.045), (0.14, 0.03)], SILVER, 8, METAL)
for a, b in ((13.35, 4.78), (13.85, 4.72)):
    lathe(a, b, Z, [(0, 0.06), (0.02, 0.02), (0.22, 0.012), (0.25, 0.028)], SILVER, 8, METAL)
    rod((a, b, Z + 0.25), (a, b, Z + 0.36), 0.01, IVORY, 5, None, PAINT, True)
tag(1, 13.55, 4.14, Z, '-b')
# porcelain: plates that stand on small rests, and a bowl
for a, colour in ((14.3, (64, 96, 156)), (14.62, (150, 50, 46))):
    for r, b, tint in ((0.14, 4.68, IVORY), (0.105, 4.677, colour), (0.055, 4.674, IVORY)):
        face([(a + r * math.cos(t), b, Z + 0.15 + r * math.sin(t)) for t in np.arange(12) * math.pi / 6], (0, -1, 0), PAINT, tint, 1.05)
    face([(a + 0.14 * math.cos(t), 4.69, Z + 0.15 + 0.14 * math.sin(t)) for t in np.arange(12) * math.pi / 6], (0, 1, 0), PAINT, IVORY, 0.8)
    box(a - 0.07, 4.66, Z, a + 0.07, 4.72, Z + 0.02, WOOD, DARKWOOD, 'z')
q.vessel((14.46, 4.33, Z), 0.09, 0.05, 0.12, 0.006, IVORY, (210, 214, 224), PAINT, sides=10)
tag(2, 14.46, 4.14, Z, '-b')


def ship(a, b, z):
    """A model ship with three masts on a stand, its bow at the higher a."""
    for x in (a - 0.14, a + 0.14):
        box(x - 0.02, b - 0.05, z, x + 0.02, b + 0.05, z + 0.05, WOOD, DARKWOOD, 'z')
    hull = [(a - 0.27, z + 0.13), (a - 0.19, z + 0.05), (a + 0.19, z + 0.05), (a + 0.3, z + 0.14)]
    for sign, y in ((-1, b - 0.055), (1, b + 0.055)):
        face([(x, y, zz) for x, zz in hull], (0, sign, 0), WOOD, (110, 66, 40))
    for (x0, z0), (x1, z1) in zip(hull, hull[1:] + hull[:1]):
        normal = (z1 - z0, 0, x0 - x1)
        face([(x0, b - 0.055, z0), (x0, b + 0.055, z0), (x1, b + 0.055, z1), (x1, b - 0.055, z1)], normal, WOOD, (140, 92, 60))
    for dx, tall in ((-0.15, 0.34), (0.0, 0.42), (0.15, 0.36)):
        rod((a + dx, b, z + 0.13), (a + dx, b, z + 0.13 + tall), 0.005, DARKWOOD, 4, None, WOOD)
        for sign in (-1, 1):         # a fore-and-aft sail behind each mast
            face([(a + dx - 0.006, b, z + 0.18), (a + dx - 0.13, b, z + 0.19), (a + dx - 0.006, b, z + 0.11 + tall)], (0, sign, 0),
                 PAINT, (236, 228, 204))
    face([(a + 0.156, b, z + 0.14 + 0.36), (a + 0.156, b, z + 0.15), (a + 0.29, b, z + 0.14)], (0, -1, 0), PAINT, (232, 222, 196))
    face([(a + 0.156, b, z + 0.14 + 0.36), (a + 0.156, b, z + 0.15), (a + 0.29, b, z + 0.14)], (0, 1, 0), PAINT, (232, 222, 196))


ship(15.2, 4.55, Z)
tag(3, 15.2, 4.14, Z, '-b')
# a jewel case with a string of pearls, its lid open
box(15.72, 4.3, Z, 16.06, 4.55, Z + 0.06, WOOD, MAHOGANY, 'z')
face([(15.74, 4.32, Z + 0.062), (16.04, 4.32, Z + 0.062), (16.04, 4.53, Z + 0.062), (15.74, 4.53, Z + 0.062)], (0, 0, 1), 'au_velvet')
box(15.72, 4.55, Z + 0.06, 16.06, 4.575, Z + 0.28, WOOD, MAHOGANY)
for k in range(14):
    t = k * 2 * math.pi / 14
    a, b = 15.89 + 0.09 * math.cos(t), 4.43 + 0.055 * math.sin(t)
    box(a - 0.011, b - 0.011, Z + 0.063, a + 0.011, b + 0.011, Z + 0.083, PAINT, (250, 246, 236), 'z')
tag(4, 15.89, 4.14, Z, '-b')
# a brass telescope on three short legs
for t in (0.6, 2.7, 4.8):
    rod((16.42 + 0.11 * math.cos(t), 4.5 + 0.11 * math.sin(t), Z), (16.42, 4.5, Z + 0.17), 0.008, BRASS, 4)
rod((16.2, 4.62, Z + 0.15), (16.62, 4.38, Z + 0.22), 0.028, BRASS, 8, 0.042, METAL, True)
tag(5, 16.42, 4.14, Z, '-b')
for n, a in ((6, 13.6), (20, 14.9), (9, 16.2)):
    tag(n, a, 4.86, Z, '+b')

# the blue and white vase in the window
plinth(14.69, 1.55, 0.78)
lathe(14.69, 1.55, F + 0.78, [(0, 0.09), (0.04, 0.1), (0.2, 0.17), (0.34, 0.15), (0.46, 0.06), (0.56, 0.055), (0.6, 0.085)], (232, 236, 244), 12)
for z0, z1, r0, r1 in ((0.17, 0.23, 0.163, 0.173), (0.31, 0.34, 0.165, 0.154)):
    rod((14.69, 1.55, F + 0.78 + z0), (14.69, 1.55, F + 0.78 + z1), r0 + 0.004, (50, 80, 160), 12, r1 + 0.004, PAINT)
tag(21, 14.69, 1.33, F + 0.78, '-b')
easel(17.75, 1.7, '-b', 'rowboat', 0.9, 0.72, 1.4, 22)            # a picture for the street


def bust(a, b, hair):
    plinth(a, b, 1.05, 0.34, (62, 56, 58))
    z = F + 1.05
    lathe(a, b, z, [(0, 0.11), (0.04, 0.075), (0.08, 0.09), (0.13, 0.16), (0.2, 0.14), (0.24, 0.05), (0.3, 0.045), (0.33, 0.075), (0.39, 0.095),
                    (0.46, 0.085), (0.5, 0.04)], MARBLE, 10)
    face([(a - 0.016, b - 0.096, z + 0.38), (a + 0.016, b - 0.096, z + 0.38), (a, b - 0.122, z + 0.37)], (0, -0.6, 1), PAINT, MARBLE, 1.1)
    face([(a - 0.016, b - 0.096, z + 0.42), (a, b - 0.122, z + 0.37), (a - 0.016, b - 0.096, z + 0.38)], (-1, -0.5, 0), PAINT, MARBLE, 0.8)
    face([(a + 0.016, b - 0.096, z + 0.42), (a, b - 0.122, z + 0.37), (a + 0.016, b - 0.096, z + 0.38)], (1, -0.5, 0), PAINT, MARBLE, 0.8)
    if hair:
        lathe(a, b + 0.02, z + 0.4, [(0, 0.105), (0.08, 0.095), (0.13, 0.05)], (208, 204, 196), 10)


bust(16.55, 8.45, True)
bust(17.3, 8.45, False)
tag(10, 16.55, 8.24, F + 1.05, '-b')
tag(11, 17.3, 8.24, F + 1.05, '-b')

# Lot 13, under a glass dome: one boot
plinth(11.3, 4.6, 0.95, 0.4, (110, 70, 54))
BZ = F + 0.95
box(11.14, 4.44, BZ, 11.46, 4.76, BZ + 0.025, 'au_velvet', WHITE, 'z')
LEATHER, SOLE = (104, 56, 30), (38, 26, 20)


def outline(points, b0, b1, colour):
    """A flat shape in (a, z) with a thickness from b0 to b1. The first point must see every other one."""
    for b, out in ((b0, -1), (b1, 1)):
        face([(a, b, z) for a, z in points], (0, out, 0), PAINT, colour, 1.0)
    area = sum(a0 * z1 - a1 * z0 for (a0, z0), (a1, z1) in zip(points, points[1:] + points[:1]))
    for (a0, z0), (a1, z1) in zip(points, points[1:] + points[:1]):
        normal = np.array((z1 - z0, 0, a0 - a1)) * (1 if area > 0 else -1)
        face([(a0, b0, z0), (a1, b0, z1), (a1, b1, z1), (a0, b1, z0)], normal, PAINT, colour, 0.85)


Y = BZ + 0.05                  # the top of the sole
outline([(11.425, Y), (11.43, Y + 0.05), (11.415, Y + 0.11), (11.30, Y + 0.12), (11.265, Y + 0.075), (11.17, Y + 0.058),
         (11.125, Y + 0.025), (11.15, Y)], 4.555, 4.645, LEATHER)
outline([(11.30, Y + 0.11), (11.415, Y + 0.10), (11.43, Y + 0.30), (11.37, Y + 0.275), (11.295, Y + 0.305)], 4.553, 4.647, LEATHER)
outline([(11.135, BZ + 0.025), (11.33, BZ + 0.025), (11.33, Y), (11.135, Y)], 4.548, 4.652, SOLE)
outline([(11.355, BZ + 0.025), (11.435, BZ + 0.025), (11.435, Y), (11.355, Y)], 4.548, 4.652, SOLE)         # the heel
for z in (0.14, 0.24):
    box(11.30, 4.55, Y + z, 11.428, 4.553, Y + z + 0.008, PAINT, (214, 170, 110), 'Y')                         # stitches
box(11.33, 4.545, Y + 0.085, 11.36, 4.556, Y + 0.115, METAL, GILT, 'Y')                                        # a buckle
upright_card('boot', 11.3, 4.355, BZ - 0.2, 0.3, 0.18, '-b')

# the longcase clock, at the end of the saleroom wall
CA = 10.45
box(CA - 0.24, D - 0.32, F, CA + 0.24, D, F + 0.42, WOOD, (104, 56, 36), 'zY', solid=True)
box(CA - 0.17, D - 0.26, F + 0.42, CA + 0.17, D, F + 1.55, WOOD, MAHOGANY, 'zZY')
box(CA - 0.26, D - 0.33, F + 1.55, CA + 0.26, D, F + 2.12, WOOD, (104, 56, 36), 'Y')
box(CA - 0.29, D - 0.36, F + 2.12, CA + 0.29, D, F + 2.18, WOOD, DARKWOOD, 'Y')
face([(CA - 0.29, D - 0.33, F + 2.18), (CA + 0.29, D - 0.33, F + 2.18), (CA, D - 0.33, F + 2.34)], (0, -1, 0), WOOD, DARKWOOD)
upright_card('dial', CA, D - 0.334, F + 1.83, 0.4, 0.4, '-b')
face([(CA - 0.09, D - 0.262, F + 0.6), (CA + 0.09, D - 0.262, F + 0.6), (CA + 0.09, D - 0.262, F + 1.4), (CA - 0.09, D - 0.262, F + 1.4)],
     (0, -1, 0), PAINT, (30, 20, 16))
rod((CA, D - 0.268, F + 1.38), (CA + 0.02, D - 0.268, F + 0.82), 0.006, BRASS, 4)
face([(CA + 0.022 + 0.06 * math.cos(t), D - 0.272, F + 0.78 + 0.06 * math.sin(t)) for t in np.arange(10) * math.pi / 5], (0, -1, 0), METAL, BRASS, 1.1)
for x in (-0.2, 0.2):
    rod((CA + x, D - 0.3, F + 2.18), (CA + x, D - 0.3, F + 2.28), 0.025, BRASS, 6, 0.004, METAL)
q.solid((CA - 0.26, D - 0.34, F), (CA + 0.26, D, F + 2.2))
s.occupies((CA - 0.26, D - 0.34, F), (CA + 0.26, D, F + 2.2))
tag(7, CA + 0.2, D - 0.345, F + 0.3, '-b')


def chaise(a0, a1, b0, b1):
    """A chaise longue with a rolled end at the low a, against the back wall."""
    for a in (a0 + 0.04, a1 - 0.1):
        for b in (b0 + 0.04, b1 - 0.1):
            rod((a + 0.03, b + 0.03, F), (a + 0.03, b + 0.03, F + 0.22), 0.022, GILT, 6, 0.04, METAL)
    box(a0, b0, F + 0.22, a1, b1, F + 0.34, WOOD, MAHOGANY, skip='z')
    box(a0 + 0.03, b0 + 0.03, F + 0.34, a1 - 0.03, b1 - 0.03, F + 0.48, 'au_velvet', skip='z')
    box(a0 + 0.02, b0 + 0.04, F + 0.34, a0 + 0.22, b1 - 0.04, F + 0.80, 'au_velvet', skip='z')
    rod((a0 + 0.1, b0 + 0.02, F + 0.82), (a0 + 0.1, b1 - 0.02, F + 0.82), 0.11, WHITE, 8, None, 'au_velvet', True)
    box(a0 + 0.2, b1 - 0.13, F + 0.48, a1 - 0.55, b1 - 0.03, F + 0.86, 'au_velvet')
    box(a0 + 0.2, b1 - 0.14, F + 0.86, a1 - 0.55, b1 - 0.02, F + 0.91, WOOD, MAHOGANY)
    q.solid((a0, b0, F), (a1, b1, F + 0.6))
    s.occupies((a0, b0, F), (a1, b1, F + 0.6))


chaise(11.25, 13.15, 8.08, 8.86)
tag(8, 12.8, 8.06, F + 0.36, '-b')
painting('map', 12.2, D, 2.2, 1.3, 1.3, '-b')
tag(23, 13.0, D - 0.015, 1.5, '-b')

# a glazed cabinet with glass and porcelain on its shelves
KA0, KA1, KB = 13.85, 15.55, D - 0.42
box(KA0, KB, F, KA1, D, F + 0.8, WOOD, MAHOGANY, 'zY')
for a in (KA0, (KA0 + KA1) / 2 - 0.02, KA1 - 0.04):
    box(a, KB, F + 0.8, a + 0.04, KB + 0.04, F + 2.1, WOOD, MAHOGANY, 'zZ')
for a in (KA0, KA1 - 0.04):
    box(a, KB + 0.04, F + 0.8, a + 0.04, D, F + 2.1, WOOD, MAHOGANY, 'zZY')
face([(KA0, D - 0.02, F + 0.8), (KA1, D - 0.02, F + 0.8), (KA1, D - 0.02, F + 2.1), (KA0, D - 0.02, F + 2.1)], (0, -1, 0), 'au_velvet', (190, 190, 190))
box(KA0 - 0.04, KB - 0.04, F + 2.1, KA1 + 0.04, D, F + 2.2, WOOD, DARKWOOD, 'Y')
for k, z in enumerate((0.8, 1.23, 1.66)):
    box(KA0 + 0.04, KB + 0.02, F + z, KA1 - 0.04, D - 0.02, F + z + 0.025, WOOD, DARKWOOD, 'Y')
    for i in range(6):
        a, zz = KA0 + 0.2 + 0.26 * i, F + z + 0.025
        if (i + k) % 3 == 0:
            face([(a + 0.1 * math.cos(t), D - 0.06, zz + 0.1 + 0.1 * math.sin(t)) for t in np.arange(8) * math.pi / 4], (0, -1, 0), PAINT, IVORY, 1.05)
            face([(a + 0.06 * math.cos(t), D - 0.064, zz + 0.1 + 0.06 * math.sin(t)) for t in np.arange(8) * math.pi / 4], (0, -1, 0), PAINT,
                 ((60, 90, 150), (150, 56, 50), (70, 120, 90))[k], 1.05)
        else:
            tint = ((232, 236, 244), (170, 206, 214), (220, 170, 90), (150, 56, 60))[(i + 2 * k) % 4]
            lathe(a, KB + 0.2, zz, [(0, 0.035), (0.1, 0.06), (0.17, 0.02), (0.24, 0.032)] if (i + k) % 3 == 1 else
                  [(0, 0.03), (0.02, 0.01), (0.07, 0.012), (0.13, 0.05)], tint, 6)
for a in (KA0 + 0.75, KA1 - 0.8):
    box(a, KB - 0.02, F + 0.35, a + 0.03, KB, F + 0.45, METAL, BRASS, 'Y')
face([((KA0 + KA1) / 2 - 0.004, KB - 0.003, F + 0.08), ((KA0 + KA1) / 2 + 0.004, KB - 0.003, F + 0.08),
      ((KA0 + KA1) / 2 + 0.004, KB - 0.003, F + 0.74), ((KA0 + KA1) / 2 - 0.004, KB - 0.003, F + 0.74)], (0, -1, 0), PAINT, BLACK)
q.solid((KA0, KB, F), (KA1, D, F + 2.2))
s.occupies((KA0, KB, F), (KA1, D, F + 2.2))
tag(12, KA1 - 0.2, KB - 0.01, F + 0.62, '-b')

painting('harbour', 16.4, D, 2.45, 0.9, 0.7, '-b')
painting('palms', 17.6, D, 2.3, 0.7, 0.9, '-b')
painting('city', 11.0, D, 2.75, 0.7, 0.55, '-b')
painting('hills', W, 2.4, 2.2, 1.3, 0.95, '-a')


def crate(a0, b0, z0, a1, b1, z1, label=None):
    """A packing crate: boards with a darker frame of battens on each face."""
    box(a0, b0, z0, a1, b1, z1, WOOD, (196, 158, 112), 'z')
    t, o = 0.07, 0.012
    for x in (a0 - o, a1 - t + o):
        for y in (b0 - o, b1 - t + o):
            box(x, y, z0, x + t, y + t, z1 + 0.004, WOOD, (150, 112, 74), 'z')
    for zz in (z0 + 0.004, z1 - t):
        box(a0 - o, b0 + t, zz, a0, b1 - t, zz + t, WOOD, (150, 112, 74), 'X')
        box(a0 + t, b0 - o, zz, a1 - t, b0, zz + t, WOOD, (150, 112, 74), 'Y')
    if label:
        upright_card('crate', a0 - o - 0.003, (b0 + b1) / 2, (z0 + z1) / 2, min(0.56, b1 - b0 - 0.2), min(0.28, z1 - z0 - 0.16), '-a')


crate(18.35, 6.2, F, 19.27, 7.5, F + 0.8, True)
crate(18.45, 6.35, F + 0.8, 19.27, 7.25, F + 1.35, True)
crate(18.55, 7.75, F, 19.27, 8.85, F + 1.15, True)
q.solid((18.35, 6.2, F), (19.27, 7.5, F + 1.35))
q.solid((18.55, 7.75, F), (19.27, 8.85, F + 1.15))
s.occupies((18.35, 6.2, F), (19.3, 7.5, F + 1.35))
s.occupies((18.55, 7.75, F), (19.3, 8.85, F + 1.15))
# an open crate with a picture that is half unpacked, and straw
for a0, b0, a1, b1 in ((18.4, 4.3, 19.25, 4.36), (18.4, 5.44, 19.25, 5.5), (18.4, 4.36, 18.46, 5.44), (19.19, 4.36, 19.25, 5.44)):
    box(a0, b0, F, a1, b1, F + 0.42, WOOD, (196, 158, 112), 'z')
rng = np.random.default_rng(8)
for _ in range(130):
    a, b, z = rng.uniform(18.5, 19.15), rng.uniform(4.42, 5.38), F + rng.uniform(0.28, 0.44)
    t = rng.uniform(0, math.pi)
    face([(a, b, z), (a + 0.14 * math.cos(t), b + 0.14 * math.sin(t), z + rng.uniform(-0.04, 0.06)), (a + 0.01, b + 0.02, z)], (0, 0, 1), PAINT,
         (214, 176, 82), 0.85 + rng.uniform(-0.2, 0.2))
face([(18.46, 4.36, F + 0.26), (19.19, 4.36, F + 0.26), (19.19, 5.44, F + 0.26), (18.46, 5.44, F + 0.26)], (0, 0, 1), PAINT, (170, 140, 80))
painting('ship', 18.9, 4.9, F + 0.66, 0.8, 0.62, '-a')
q.solid((18.4, 4.3, F), (19.25, 5.5, F + 1.0))
s.occupies((18.4, 4.3, F), (19.25, 5.5, F + 0.5))
# its lid and two empty frames lean on the wall beside it
face([(18.95, 3.35, F), (18.95, 4.15, F), (19.32, 4.15, F + 1.1), (19.32, 3.35, F + 1.1)], (-1, 0, 0.3), WOOD, (188, 150, 104))
for b0, high in ((2.55, 0.95), (3.0, 0.72)):
    for y0, y1, z0, z1 in ((0, 0.62, 0, 0.07), (0, 0.62, high - 0.07, high), (0, 0.07, 0.07, high - 0.07), (0.55, 0.62, 0.07, high - 0.07)):
        x = lambda z: 19.02 + 0.3 * z / high - 0.14 * (b0 == 2.55)
        face([(x(z0), b0 + y0, F + z0), (x(z0), b0 + y1, F + z0), (x(z1), b0 + y1, F + z1), (x(z1), b0 + y0, F + z1)], (-1, 0, 0.3), METAL, GILT)
q.solid((18.85, 2.55, F), (W, 4.15, F + 0.9))
s.occupies((18.85, 2.55, F), (W, 4.15, F + 0.9))
# a carpet of the sale hangs on a brass rod, and one lies before the chaise
RUG = s.texture('ab_rug')
rod((W - 0.05, 6.05, 3.62), (W - 0.05, 8.75, 3.62), 0.022, BRASS, 8, None, METAL, True)
face([(W - 0.04, 8.6, 1.7), (W - 0.04, 6.2, 1.7), (W - 0.04, 6.2, 3.6), (W - 0.04, 8.6, 3.6)], (-1, 0, 0), RUG, uv=[(0, 0), (0, 1), (1, 1), (1, 0)])
face([(11.0, 6.4, F + 0.008), (13.4, 6.4, F + 0.008), (13.4, 7.9, F + 0.008), (11.0, 7.9, F + 0.008)], (0, 0, 1), RUG,
     uv=[(0, 0), (1, 0), (1, 1), (0, 1)])


def post(a, b):
    lathe(a, b, F, [(0, 0.15), (0.03, 0.05), (0.06, 0.02), (0.9, 0.02), (0.93, 0.04), (0.97, 0.025)], BRASS, 8, METAL)
    q.solid((a - 0.06, b - 0.06, F), (a + 0.06, b + 0.06, F + 0.95))


# a red rope before the rug and the chaise
POSTS = ((11.1, 6.1), (12.2, 6.1), (13.3, 6.1))
for a, b in POSTS:
    post(a, b)
for (a, b), (c, d) in zip(POSTS, POSTS[1:]):
    points = [(a + (c - a) * t, b + (d - b) * t, F + 0.91 - 0.16 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 6)]
    for x, y in zip(points, points[1:]):
        rod(x, y, 0.022, (176, 34, 46), 5, None, PAINT)


def sconce(a, b, z, out):
    """A brass arm with a small shade on a wall. out: the direction from the wall."""
    x, y = a + out[0] * 0.14, b + out[1] * 0.14
    box(a - 0.04, b - 0.008 if out[1] > 0 else b - 0.008, z - 0.1, a + 0.04, b + 0.008, z + 0.1, METAL, BRASS)
    rod((a, b, z - 0.05), (x, y, z), 0.011, BRASS, 4)
    q.rod((x, y, z), (x, y, z + 0.14), 0.085, PAINT, (255, 226, 160), 8, False, 0.045, True)
    disc(x, y, z + 0.02, 0.078, PAINT, (255, 242, 200), 8, 1.35, -1)


for a in ((ARCHES[0][1] + ARCHES[1][0]) / 2, (ARCHES[1][1] + ARCHES[2][0]) / 2, (ARCHES[3][1] + ARCHES[4][0]) / 2,
          (ARCHES[4][1] + ARCHES[5][0]) / 2):
    sconce(a, 0.01, 2.35, (0, 1))

# ---------------------------------------------------------------------------------------------------------------- windows and doors
FRAME = (58, 46, 34)
glass = sets.Mesh(s)
sets.glass(p, 'ar_windowglass')
MID_B = (GLASS_B - 0.09) / 2


def frame(a0, a1, z0, z1):
    box(a0, GLASS_B, z0, a1, -0.09, z1, METAL, FRAME)


def pane(a0, a1, z0, z1):
    glass.face([(a0, MID_B, z0), (a1, MID_B, z0), (a1, MID_B, z1), (a0, MID_B, z1)], (0, -1, 0), 'ar_windowglass', fit=True)


DOOR_HALF, DOOR_HIGH = 0.92, 2.07
DOORS = []
for i, (a0, a1) in enumerate(ARCHES):
    c = (a0 + a1) / 2
    for x0, x1 in ((a0 - 0.14, a0), (a1, a1 + 0.14)):      # the painted glass that we took away reached behind the jambs
        face([(x0, GLASS_B, 0), (x1, GLASS_B, 0), (x1, GLASS_B, TOP), (x0, GLASS_B, TOP)], (0, -1, 0), METAL, FRAME)
    frame(a0, a0 + 0.06, F, TOP)
    frame(a1 - 0.06, a1, F, TOP)
    frame(a0 + 0.06, a1 - 0.06, TOP - 0.07, TOP)
    frame(a0 + 0.06, a1 - 0.06, 2.12, 2.2)
    frame(c - 0.025, c + 0.025, 2.2, TOP - 0.07)
    pane(a0 + 0.06, c - 0.025, 2.2, TOP - 0.07)
    pane(c + 0.025, a1 - 0.06, 2.2, TOP - 0.07)
    q.solid((a0, GLASS_B, 2.12), (a1, -0.09, TOP))
    if i in DOOR_ARCHES:
        for x, y in ((a0 + 0.06, c - DOOR_HALF), (c + DOOR_HALF, a1 - 0.06)):
            if y - x > 0.06:
                pane(x, y - 0.04, F, 2.12)
        for x in (c - DOOR_HALF - 0.04, c + DOOR_HALF):
            frame(x, x + 0.04, F, 2.12)
            q.solid((min(x, c - DOOR_HALF - 0.04) if x < c else x, GLASS_B, F), (x + 0.04 if x < c else a1, -0.09, 2.12))
        q.solid((a0, GLASS_B, F), (c - DOOR_HALF, -0.09, 2.12))
        for hinge, degrees in ((c - DOOR_HALF - 0.03, YAW), (c + DOOR_HALF + 0.03, YAW - 180)):
            DOORS.append(p.door('portal', tuple(local(hinge, -0.09, F)), degrees))
    else:
        frame(a0 + 0.06, a1 - 0.06, F, F + 0.14)
        frame(c - 0.025, c + 0.025, F + 0.14, 2.12)
        pane(a0 + 0.06, c - 0.025, F + 0.14, 2.12)
        pane(c + 0.025, a1 - 0.06, F + 0.14, 2.12)
        q.solid((a0, GLASS_B, F), (a1, -0.09, 2.12))
q.make()
glass.make(glass=True)

# ---------------------------------------------------------------------------------------------------------------- outside
o = sets.Set(p, 'outside', local(0, 0), YAW - 90, 5)
out = sets.Mesh(o)
SA, SW = (ARCHES[3][0] + ARCHES[4][1]) / 2, 4.9
out.box((SA - SW / 2 - 0.08, OUT_B - 0.05, 4.62), (SA + SW / 2 + 0.08, OUT_B + 0.02, 5.62), METAL, GILT, 1.0, False, 'Y')
texture, u0, v0, u1, v1 = CELLS['sign']
out.face([(SA - SW / 2, OUT_B - 0.056, 4.7), (SA + SW / 2, OUT_B - 0.056, 4.7), (SA + SW / 2, OUT_B - 0.056, 5.54),
          (SA - SW / 2, OUT_B - 0.056, 5.54)], (0, -1, 0), texture, light=1.05, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])


def outside_model():
    part = out.part()
    spin = sets.turn(o.yaw)
    part.v, part.normal = part.v @ spin, part.normal @ spin
    return p.wall_sign([part], tuple(local(0, 0)))


# ---------------------------------------------------------------------------------------------------------------- the building
# The arcade loses its painted glass behind our six arches, and the wall opens at the two doors.
ROWS_OF_FRAME = np.array((ALONG, IN, (0, 0, 1)))
parts = []
for part in building.parts:
    middle = (part.v[part.t].mean(1) - ORIGIN) @ ROWS_OF_FRAME.T
    painted = np.array([part.texture(i) == 'frostedglass256128' for i in range(len(part.t))])
    ours = painted & (middle[:, 0] > -0.1) & (middle[:, 0] < W + 0.1) & (middle[:, 1] > -0.6) & (middle[:, 1] < 0.2)
    parts.append(part.keep(np.flatnonzero(~ours)))
solid = cut.collision(building.collision, (0, 0, F - 0.02), (W, D, H), rows=ROWS_OF_FRAME, origin=ORIGIN)
for i in DOOR_ARCHES:
    a0, a1 = ARCHES[i]
    solid = cut.collision(solid, (a0, -0.7, 0.02), (a1, 0.1, 2.3), rows=ROWS_OF_FRAME, origin=ORIGIN)
p.change_building(parts, solid)
outside_model()

# The model of the arcade is only its front and its roof. Behind the front there is no wall and no ground, so nobody can get there.
# For the check that nothing of the room sticks out, two walls that are never drawn close it at the back and at the left.
_walls = [((-0.3, -0.3), (-0.3, D + 0.3)), ((-0.3, D + 0.3), (W + 0.3, D + 0.3))]
_closed = np.array([[world(*q) for q in ((*low, -0.5), (*high, -0.5), (*high, H + 1.0), (*low, -0.5), (*high, H + 1.0), (*low, H + 1.0))]
                    for low, high in _walls]).reshape(-1, 3, 3)


class Closed:
    solid = staticmethod(lambda shell=p.original: np.concatenate([shell.solid(), _closed]))
    parts = p.original.parts       # kit/textures.py reads them


p.in_game = Closed

# ---------------------------------------------------------------------------------------------------------------- the zone
corners = np.array([world(a, b, z) for a in (-0.1, W + 0.1) for b in (-0.1, D + 0.1) for z in (-0.4, H + 0.15)])
p.ini = '''[Indoor.RodeoAuction]
; the ground floor of a shop arcade that never had an enex
Box=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
NameText=Cavendish and Pike
Sky=4
Windows=1
''' % (*corners.min(0), *corners.max(0))

# The road and the outer part of the pavement are one large piece of land, which the checks do not load by themselves.
_here = {(t.name, *t.position.round(1)) for t in p.context}
p.context += [t for t in scene.ground([world(a, b) for a in (-10, 0, 10, 20, 32) for b in (-5, -9)])
              if (t.name, *t.position.round(1)) not in _here]

# ---------------------------------------------------------------------------------------------------------------- the people
# The staff: the auctioneer goes through his book at the rostrum, the clerk keeps the desk, and the porter shows the lots.
h = life.Home(p)
for name, a, b, z in (('street', 11.6, -5.0, 0), ('step', 11.6, -2.0, 0), ('door', 11.6, 1.15, F), ('front', 8.0, 1.15, F), ('west', 2.45, 1.1, F),
                      ('by the easel', 2.45, 3.0, F), ('low', 0.65, 0.8, F), ('middle', 2.45, 6.4, F), ('by the dais', 0.5, 6.45, F),
                      ('dais', 0.5, 5.45, DAIS), ('behind the desk', 0.45, 6.95, F), ('side', 2.45, 8.4, F)):
    h.point(name, *local(a, b, z))
h.link('street', 'step', 'door', 'front', 'west', 'by the easel', 'side')
h.link('west', 'low')
h.link('by the easel', 'middle', 'by the dais', 'dais')
h.link('by the dais', 'behind the desk')


def spot(name, point, a, b, look, action, z=F, up=0.0):
    to = look[0] * ALONG + look[1] * IN
    h.spot(name, point, tuple(local(a, b)[:2]), tuple(to[:2]), action, ORIGIN[2] + z, up=up)


spot('rostrum', 'dais', 0.55, 4.5, (1, 0), 'stand', DAIS)
spot('desk', 'behind the desk', 0.6, 7.55, (1, 0), 'at_table', F, up=0.1)
spot('easel', 'by the easel', 2.3, 1.35, (0.8, 0.6), 'talk')
spot('book', 'low', 0.6, 1.0, (0, 1), 'look')
h.away(*local(-8.0, -5.0, 0))
h.away(*local(29.0, -5.0, 0))
h.person(147, 'man', {9: 'rostrum', 12: 'book', 13: 'rostrum', 18: 'out'})
h.person(150, 'woman', {9: 'desk', 19: 'out'})
h.person(98, 'man', {8: 'book', 9: 'easel', 17: 'out'})

# Four who came to look: two sit and study the sale, one bends over the lots, one looks at the pictures.
GUESTS = [(219, (ROWS[1], 2.66), (-1, 0), 'PED, SEAT_idle', 1.0),
          (187, (ROWS[2], 6.21), (-1, 0), 'INT_OFFICE, OFF_Sit_Watch', 1.0),
          (91, (15.45, 3.45), (-0.15, 1), 'COP_AMBIENT, Copbrowse_loop', 1.0),
          (240, (5.0, 7.9), (0.15, 1), 'ON_LOOKERS, lkaround_loop', 1.0)]


def heading(look):
    x, y = (look[0] * ALONG + look[1] * IN)[:2]
    return math.degrees(math.atan2(-x, y)) % 360


p.ini += '\n[Crowd.RodeoAuction]\nCenter=%.2f,%.2f,%.2f\nRadius=45\n' % tuple(world(9, 4, 1)) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *world(*at, F + up), heading(look), i + 1, anim)
    for i, (model, at, look, anim, up) in enumerate(GUESTS))
p.explain('the place still has a [Crowd.] section', 'the [Crowd] holds four visitors, and the day plan holds the three people who work there')

# ---------------------------------------------------------------------------------------------------------------- what must work
p.street = world(11.6, -2.2, 0.5)
for i, (a0, a1) in enumerate(ARCHES):
    c = (a0 + a1) / 2
    holes = [(a0, a1, F, TOP)]
    if i in DOOR_ARCHES:        # the door, the glass beside it and the glass over it
        holes = [(c - DOOR_HALF, c + DOOR_HALF, F, F + DOOR_HIGH), (a0, c - 0.96, F, TOP), (c + 0.96, a1, F, TOP),
                 # These overlap the first one, or a view that passes from one to the next would count as a hole.
                 (a0, c - 0.6, F + 0.45, TOP), (c + 0.6, a1, F + 0.45, TOP), (a0, a1, F + 0.45, TOP)]
    for x0, x1, z0, z1 in holes:
        # A little wider than our glass at the jambs, for views that graze them.
        x0, x1 = (x0 - 0.2 if x0 == a0 else x0), (x1 + 0.2 if x1 == a1 else x1)
        p.opening((x0, OUT_B, z0), (x1, 0.0, z1), 1, YAW, tuple(ORIGIN))
p.explain('still painted glass', 'that is the shop next door, in the part of the arcade that steps back, which this place does not use')
p.goals = {'inside the first door': world(7.75, 1.4, 0.1), 'inside the second door': world(11.6, 1.4, 0.1), 'before the rostrum': world(2.3, 4.45, 0.1),
           'behind the rostrum': world(0.5, 4.5, 0.3), 'at the clerk': world(2.3, 7.5, 0.1), 'behind the chairs': world(5.0, 8.0, 0.1),
           'at the window of the saleroom': world(1.5, 0.8, 0.1), 'at the lots': world(14.9, 3.4, 0.1), 'behind the lots': world(14.9, 6.0, 0.1),
           'at the boot': world(11.3, 3.6, 0.1), 'at the cabinet': world(14.7, 7.7, 0.1), 'at the crates': world(17.6, 5.0, 0.1),
           'at the window of the lots': world(16.2, 1.2, 0.1)}
EYES = [world(a, b, 1.7) for a, b in ((7.75, 1.3), (11.6, 1.3), (2.3, 1.2), (2.3, 4.5), (0.6, 2.2), (2.3, 8.2), (5.0, 8.0), (8.2, 4.5), (11.3, 3.2),
                                      (14.9, 3.0), (17.0, 3.0), (14.9, 6.5), (17.6, 5.5), (16.2, 1.0), (11.0, 7.2), (9.8, 1.4))]

VIEWS = {  # name: (eye in (a, b, z), target, field of view)
    'street': ((17.0, -13.0, 2.3), (9.0, 0.0, 2.6), 80),
    'front_door': ((12.6, -5.0, 1.7), (10.2, 0.0, 1.9), 75),
    'window_west': ((2.6, -3.0, 1.7), (3.4, 3.0, 1.2), 72),
    'window_east': ((16.6, -3.2, 1.7), (14.8, 3.0, 1.2), 72),
    'entry': ((11.5, 0.7, 1.7), (6.0, 6.0, 1.1), 88),
    'entry_lots': ((10.3, 0.8, 1.7), (16.0, 6.5, 1.0), 85),
    'saleroom': ((8.6, 4.5, 2.0), (0.0, 4.5, 1.4), 82),
    'from_rostrum': ((0.6, 4.6, 2.05), (8.0, 4.4, 0.9), 85),
    'clerk': ((3.4, 5.6, 1.9), (0.6, 7.6, 0.8), 75),
    'rostrum': ((3.2, 2.9, 1.65), (0.6, 4.7, 1.3), 70),
    'pictures': ((5.4, 3.4, 1.75), (5.4, 9.0, 2.0), 90),
    'lots': ((14.9, 1.8, 2.0), (14.9, 5.0, 0.8), 80),
    'table_close': ((14.9, 2.9, 1.65), (14.9, 4.6, 0.85), 75),
    'boot': ((11.6, 3.3, 1.55), (11.25, 4.7, 0.95), 60),
    'clock_chaise': ((11.6, 4.9, 1.8), (11.8, 9.0, 1.2), 80),
    'cabinet': ((15.2, 6.0, 1.7), (15.3, 9.0, 1.3), 80),
    'crates': ((15.8, 4.6, 1.75), (19.3, 5.8, 0.9), 85),
    'back': ((18.6, 2.4, 2.2), (8.0, 6.5, 0.9), 85),
}
PEOPLE = [(147, (0.55, 4.5), (1, 0), DAIS), (98, (2.3, 1.35), (0.8, 0.6), F), (91, (15.45, 3.45), (-0.15, 1), F), (240, (5.0, 7.9), (0.15, 1), F)]


def names():
    """Model number of a person -> the name of the model."""
    rows = (line.split(',') for line in open(assets.GAME + 'data/peds.ide', encoding='latin1'))
    return {int(q[0]): q[1].strip() for q in rows if len(q) > 5 and q[0].strip().isdigit()}


def shot(name, size=(1600, 1000), people=False):
    eye, target, fov = VIEWS[name]
    NAMES = names()
    extra = [film.person(NAMES[model], world(a, b, z), world(a + d[0], b + d[1], z + 1.0)) for model, (a, b), d, z in PEOPLE] if people else []
    return scene.picture(p.things() + extra, world(*eye), world(*target), size, fov, swings=p if name == 'front_door' else None, textures=512)


def above(a0, b0, a1, b1, size=(1400, 1000)):
    """A part of the room from straight above, with the ceiling and the upper floor cut away."""
    c = ((a0 + a1) / 2, (b0 + b1) / 2)
    high = max((a1 - a0) / size[0], (b1 - b0) / size[1]) * size[0]
    return scene.picture(p.things(), world(c[0], c[1], 40), world(c[0], c[1] + 0.02, 0), size, math.degrees(2 * math.atan(high / 2 / 39)),
                         cut=world(0, 0, 2.3)[2], textures=256, up=(*IN[:2], 0))


if __name__ == '__main__':
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name)
    os.makedirs(os.path.join(folder, 'views'), exist_ok=True)
    words = sys.argv[1:]
    if 'views' in words:
        for name in words[words.index('views') + 1:] or list(VIEWS):
            shot(name, people=name in ('saleroom', 'entry', 'back', 'pictures', 'window_east')).save(os.path.join(folder, 'views', name + '.png'))
    elif 'plan' in words:
        plan = scene.picture(p.things(), world(W / 2, D / 2, 40), world(W / 2, D / 2 + 0.02, 0), (2000, 1150), 30, cut=world(0, 0, 2.3)[2],
                             swings=p, textures=256, up=(*IN[:2], 0))
        plan.save(os.path.join(folder, 'plan.png'))
        above(0, 0, 9.7, 9).save(os.path.join(folder, 'views', 'above_saleroom.png'))
        above(9.3, 0, 19.35, 9).save(os.path.join(folder, 'views', 'above_lots.png'))
    else:
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
        sheet = Image.new('RGB', (1599, 1000))
        for i, name in enumerate(('street', 'entry', 'saleroom', 'from_rostrum', 'lots', 'back')):
            people = name in ('entry', 'saleroom', 'back')
            sheet.paste(shot(name, (1066, 1000), people).resize((533, 500), Image.LANCZOS), ((i % 3) * 533, (i // 3) * 500))
        sheet.save(os.path.join(folder, 'progress.png'))
