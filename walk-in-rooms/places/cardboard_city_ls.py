"""A retired postman has built the whole of Los Santos out of cardboard, on one table of 6 by 5 m, in the closed pawn shop
north of the corner supermarket in Little Mexico (`lan2buildblk02`, the east front).

The table stands in the middle of the room with a way all round it, and two steps at its front to look down from. The ground of
the model is the map of the game, painted over. Its blocks stand where the map has buildings, and as high as the game's buildings
there. At the south wall he cuts windows out of newspapers, on the north wall hang 31 years of his letters that came back, and
at the back is the chest with the houses that the city has torn down.

The small story, for people who look: one tiny figure with a post bag stands before a door of the model. The note on the edge of
the table says that today it is at the last door of his old route.

Coordinates in this file: u from the south wall to the north, v from the street wall to the back (west), w up from the floor.
The model has the north of the map at the back: its u is the map's x and its v is the map's y."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

import cut
import film
import life
import pictures
import scene
import sets
from place import Place

p = Place('CardboardCityLS', 'lan2buildblk02', (1836.5, -1414.0), 101000)

F = 0.06                                   # our floor over the origin of the building, 5 cm over the pavement
ORIGIN = np.array((11.33, -5.42, F))       # the inner corner at the street, south, in the frame of the building
W, D, H = 10.8, 12.0, 4.2                  # the room
FACADE = -0.15                             # v of the painted shop front
DOOR = (1.53, 2.42)
DOOR_U = sum(DOOR) / 2
SILL, HEAD = 1.0, 4.02
TRANSOM = (2.13, 4.02)
WINDOWS = ((0.24, 1.36), (2.62, 5.06), (5.78, 8.04), (8.20, 10.50))
DADO = 1.0


def L(u, v, w=0.0):
    """A point of the room in the frame of the building."""
    return tuple(float(x) for x in ORIGIN + (-v, u, w))


def span(u0, v0, w0, u1, v1, w1):
    """A box of the room as (low, high) in the frame of the building."""
    a, b = np.array(L(u0, v0, w0)), np.array(L(u1, v1, w1))
    return np.minimum(a, b), np.maximum(a, b)


# ---- 1. The building: take out the room, and the painted door and windows of the shop front.
HOLES = [(a, b, SILL, HEAD) for a, b in WINDOWS] + [(*DOOR, -0.07, 2.07), (*DOOR, *TRANSOM)]
parts = [cut.part(q, *span(0, -0.02, -0.10, W, D, H + 0.02)) for q in p.building.parts]
solid = cut.collision(p.building.collision, *span(0, -0.02, -0.02, W, D, H + 0.02))
for u0, u1, w0, w1 in HOLES:
    low, high = span(u0, -0.75, w0, u1, 0.02, w1)
    parts = [cut.part(q, low, high) for q in parts]
    solid = cut.collision(solid, low, high)
p.change_building(parts, solid)


# ---- 2. Textures.
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def fitted(d, text, size, name, width):
    face = font(size, name)
    while d.textlength(text, font=face) > width:
        size -= 1
        face = font(size, name)
    return face


def noisy(image, seed, spread=5, grain=1):
    a = np.asarray(image, float)
    rng = np.random.default_rng(seed)
    n = rng.normal(0, spread, (a.shape[0] // grain, a.shape[1] // grain))
    n = np.repeat(np.repeat(n, grain, 0), grain, 1)[..., None]
    return Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8))


def plain(name, colour, seed, size=64, spread=5):
    return p.texture(name, noisy(Image.new('RGB', (size, size), colour), seed, spread), plain=True)


PLASTER = plain('ar_ccplaster', (236, 232, 222), 1)
CARD = plain('ar_cccard', (228, 228, 228), 2, spread=7)     # tinted by the points: cardboard, paint, cloth
KRAFTC = plain('ar_cckraft', (206, 166, 116), 4, spread=9)
BOARDS = p.texture('ar_ccboards', like=('jeffers4_lae', 'floorboard256128'))

# The ground of the model: the map of the game, painted over with soft colours.
WEST, EAST, SOUTH, NORTH = 60, 2940, -2800, -400   # 2880 x 2400 m on 6 x 5 m: one centimetre is 4.8 m
MAP = np.asarray(pictures.state_map((WEST, SOUTH), (EAST, NORTH), (1920, 1600)), float)
PAINTS = (  # a colour of the radar map -> the paint that he has used
    ((0, 0, 0), (96, 88, 80)), ((255, 255, 255), (198, 170, 128)), ((158, 158, 158), (170, 158, 134)), ((195, 195, 195), (186, 176, 152)),
    ((57, 105, 41), (104, 128, 76)), ((122, 136, 68), (146, 148, 94)), ((234, 196, 96), (224, 198, 136)), ((113, 137, 170), (100, 138, 152)),
    ((115, 98, 80), (146, 118, 86)), ((74, 18, 0), (110, 66, 50)))


def painted_map():
    known = np.array([a for a, _ in PAINTS], float)
    paint = np.array([b for _, b in PAINTS], float)
    nearest = np.concatenate([((MAP[y:y + 100, :, None, :] - known[None, None]) ** 2).sum(3).argmin(2) for y in range(0, 1600, 100)])
    im = Image.fromarray(paint[nearest].astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)).resize((1024, 1024), Image.LANCZOS)
    a = np.asarray(im, float)
    rng = np.random.default_rng(12)
    strokes = np.asarray(Image.fromarray(rng.integers(108, 148, (128, 32)).astype(np.uint8)).resize((1024, 1024), Image.BICUBIC), float)
    a = a + (strokes[..., None] - 128) * 0.55 + rng.normal(0, 3, (1024, 1024, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


p.texture('ar_ccmap', painted_map(), plain=True)


def newsprint(d, box, rng, ink=(74, 70, 66)):
    """Lines of print, as on a piece cut out of a newspaper."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(206, 200, 184))
    for y in range(y0 + 1, y1, 2):
        x = x0 + 1
        while x < x1 - 1:
            long = rng.randint(1, 4)
            d.line((x, y, min(x + long, x1 - 1), y), fill=ink)
            x += long + 2


def block_sheet():
    """Row 1: eight walls of 128 x 256, with windows cut from newspapers. Row 2: eight roofs of 128 x 128. A wall cell is 16 x 32 cm."""
    rng = random.Random(61)
    im = Image.new('RGB', (1024, 512), (180, 150, 110))
    walls = (  # ground, window width and height, step across and up
        ((196, 164, 118), 14, 14, 30, 34), ((214, 196, 156), 12, 16, 26, 36), ((160, 156, 146), 18, 12, 30, 26),
        ((164, 110, 82), 12, 14, 26, 30), ((216, 210, 196), 20, 13, 28, 24), ((120, 140, 150), 26, 15, 32, 21),
        ((182, 170, 150), 28, 11, 34, 20), ((150, 146, 130), 36, 22, 60, 60))
    for i, (ground, ww, wh, dx, dy) in enumerate(walls):
        cell = Image.new('RGB', (128, 256), ground)
        d = ImageDraw.Draw(cell)
        for x in range(0, 128, 3):          # the corrugation shows through
            d.line((x, 0, x, 255), fill=tuple(c - 6 for c in ground))
        for y in range(252 - dy, -1, -dy):  # from the pavement up
            for x in range((128 % dx) // 2 + (dx - ww) // 2, 128 - ww, dx):
                left, top = x + rng.randint(-1, 1), y + (dy - wh) // 2 + rng.randint(-1, 1)
                newsprint(d, (left, top, left + ww, top + wh), rng)
                d.rectangle((left, top, left + ww, top + wh), outline=tuple(int(c * 0.55) for c in ground))
        d.rectangle((0, 254, 127, 255), fill=(90, 74, 56))
        im.paste(noisy(cell, 70 + i, 4), (i * 128, 0))
    for i, ground in enumerate(((190, 158, 112), (174, 146, 108), (150, 148, 140), (166, 92, 66), (130, 120, 108), (204, 190, 160),
                                (120, 134, 100), (178, 128, 88))):
        cell = Image.new('RGB', (128, 128), ground)
        d = ImageDraw.Draw(cell)
        dark, light = tuple(int(c * 0.72) for c in ground), tuple(min(255, int(c * 1.14)) for c in ground)
        d.rectangle((0, 0, 127, 127), outline=dark, width=7)
        if i in (0, 5):     # a strip of brown tape
            d.polygon([(0, 50), (127, 40), (127, 70), (0, 80)], fill=light)
        if i in (1, 2):     # a hatch and a water tank of card
            d.rectangle((24, 30, 60, 62), fill=dark)
            d.ellipse((74, 70, 108, 104), fill=light, outline=dark, width=3)
        if i in (3, 6, 7):  # painted tiles
            for y in range(12, 120, 11):
                d.line((8, y, 119, y), fill=dark, width=2)
        im.paste(noisy(cell, 90 + i, 6), (i * 128, 256))
    for x in range(0, 1024, 5):              # row 3: the cut edge of corrugated card, for the hills
        ImageDraw.Draw(im).line((x, 384, x + 2, 511), fill=(146, 116, 80), width=2)
    return im


p.texture('ar_ccblocks', block_sheet(), plain=True)

_signs = Image.new('RGB', (1024, 1024), (120, 92, 66))
SIGN = {}
INK, PAPER, KRAFT, RED, BLUE = (44, 36, 34), (232, 225, 204), (200, 170, 124), (150, 40, 34), (36, 46, 92)


def panel(name, box, ground, lines, border=None, left=False):
    """lines: (text, size, font, colour), each one shrunk until it fits."""
    x0, y0, x1, y1 = box
    im = Image.new('RGB', (x1 - x0, y1 - y0), ground)
    d = ImageDraw.Draw(im)
    w, h = im.size
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=3)
    sized = [(text, fitted(d, text, size, face, w * 0.88), colour) for text, size, face, colour in lines]
    total = sum(f.size * 1.26 for _, f, _ in sized)
    y = (h - total) / 2
    for text, f, colour in sized:
        d.text((w * 0.06 if left else (w - d.textlength(text, font=f)) / 2, y), text, font=f, fill=colour)
        y += f.size * 1.26
    _signs.paste(noisy(im, x0 + 7 * y0 + 3, 3), (x0, y0))
    SIGN[name] = box


panel('name', (0, 0, 640, 200), PAPER, [('LOS SANTOS', 82, 'georgiab', INK), ('all of it, in cardboard', 46, 'Inkfree', BLUE),
                                        ('come in and look', 40, 'Inkfree', BLUE)], border=INK)
panel('hands', (640, 0, 1024, 200), KRAFT, [('PLEASE LOOK', 46, 'arialbd', INK), ('with your eyes.', 40, 'Inkfree', INK),
                                            ('The glue is older than you.', 30, 'Inkfree', INK)])
panel('torn', (0, 200, 448, 640), PAPER, [('WHAT THE CITY TOOK DOWN', 30, 'arialbd', RED),
                                         ('1961  Alvarez bakery, Little Mexico', 30, 'Inkfree', INK),
                                         ('1964  11 houses, Cedar St. (freeway)', 30, 'Inkfree', INK),
                                         ('1968  the Jefferson bath house', 30, 'Inkfree', INK),
                                         ('1971  Mr. Bell, shoes and his stairs', 30, 'Inkfree', INK),
                                         ('1975  nine porches on Ash St.', 30, 'Inkfree', INK),
                                         ('1979  the Glen Park boat shed', 30, 'Inkfree', INK),
                                         ('1983  the Odom house, blue door', 30, 'Inkfree', INK),
                                         ('1988  both palms and the barber', 30, 'Inkfree', INK),
                                         ('1991  corner grocery, Idlewood', 30, 'Inkfree', INK),
                                         ('they are all in the drawers', 28, 'Inkfree', BLUE)])
panel('comeback', (448, 200, 832, 280), KRAFT, [('IN CASE THEY COME BACK', 30, 'arialbd', INK)], border=INK)
panel('letters_title', (448, 280, 1024, 360), KRAFT, [('MY LETTERS THAT CAME BACK', 40, 'arialbd', INK), ('1961 - 1992', 30, 'Inkfree', INK)])
panel('today', (448, 360, 768, 520), PAPER, [('WHERE AM I TODAY?', 32, 'Inkfree', RED), ('At the last door', 32, 'Inkfree', BLUE),
                                            ('of my round.', 32, 'Inkfree', BLUE), ('Route 9, no. 214', 30, 'Inkfree', BLUE)], left=True)
panel('sneeze', (768, 360, 1024, 440), PAPER, [('NO SNEEZING', 30, 'arialbd', RED), ('near the airport', 28, 'Inkfree', INK)])
panel('drawer1', (768, 440, 896, 480), PAPER, [('CEDAR ST.', 24, 'Inkfree', INK)])
panel('drawer2', (896, 440, 1024, 480), PAPER, [('ASH ST.', 24, 'Inkfree', INK)])
panel('drawer3', (768, 480, 896, 520), PAPER, [('JEFFERSON', 24, 'Inkfree', INK)])
panel('drawer4', (896, 480, 1024, 520), PAPER, [('IDLEWOOD', 24, 'Inkfree', INK)])
panel('windows', (448, 520, 768, 640), KRAFT, [('WINDOWS', 40, 'arialbd', INK), ('small - tall - shops', 30, 'Inkfree', INK)])


def news(box, seed, head):
    x0, y0, x1, y1 = box
    im = Image.new('RGB', (x1 - x0, y1 - y0), (206, 200, 184))
    d, rng = ImageDraw.Draw(im), random.Random(seed)
    d.text((8, 4), head, font=fitted(d, head, 30, 'timesbd', im.width - 16), fill=INK)
    for x in range(8, im.width - 70, 72):
        for y in range(42, im.height - 6, 6):
            d.line((x, y, x + rng.randint(40, 62), y), fill=(92, 88, 82), width=2)
    for _ in range(3):   # pictures with windows that he has not cut out yet
        px, py = rng.randint(10, im.width - 74), rng.randint(44, im.height - 58)
        d.rectangle((px, py, px + 62, py + 50), fill=(120, 116, 108), outline=INK)
        for i in range(3):
            for j in range(2):
                d.rectangle((px + 7 + i * 19, py + 7 + j * 22, px + 17 + i * 19, py + 22 + j * 22), fill=(60, 58, 56))
    _signs.paste(noisy(im, seed, 4), (x0, y0))
    SIGN['news%d' % seed] = box


news((768, 520, 1024, 712), 1, 'LOS SANTOS GAZETTE')
news((768, 712, 1024, 904), 2, 'HOMES TO MAKE WAY FOR ROAD')

# Old photos: the postman in his working years, and the street that he walked.
who = film.person('bmost', p.world(L(5.0, 3.0))[0], p.world(L(5.0, 2.0, 1.0))[0])
face = scene.picture([who], p.world(L(5.15, 1.7, 1.5))[0], p.world(L(5.0, 3.0, 1.66))[0], (480, 576), 17, textures=512).resize((160, 192), Image.LANCZOS)
a = np.array(face, float)
a[(abs(a - (150, 185, 215)) <= 3).all(2)] = (126, 122, 112)
face = ImageOps.colorize(ImageOps.grayscale(Image.fromarray(a.astype(np.uint8))), (38, 26, 18), (240, 224, 190))
ImageDraw.Draw(face).rectangle((0, 0, 159, 191), outline=(236, 228, 204), width=8)
_signs.paste(face, (0, 640))
SIGN['portrait'] = (0, 640, 160, 832)
street = pictures.photo((2140, -1630, 19), (2180, -1660, 14), (256, 192), radius=120, old=True, lod=True)
_signs.paste(street, (160, 640))
SIGN['street'] = (160, 640, 416, 832)
cal = Image.new('RGB', (160, 192), PAPER)
d = ImageDraw.Draw(cal)
d.rectangle((0, 0, 159, 40), fill=RED)
d.text((80 - d.textlength('1992', font=font(30)) / 2, 4), '1992', font=font(30), fill=PAPER)
for k in range(30):
    x, y = 8 + k % 7 * 21, 50 + k // 7 * 26
    d.text((x, y), str(k + 1), font=font(13, 'arial'), fill=INK)
    if k < 23:
        d.line((x - 1, y + 16, x + 16, y - 1), fill=BLUE, width=2)
_signs.paste(cal, (416, 640))
SIGN['calendar'] = (416, 640, 576, 832)
p.texture('ar_ccsigns', _signs)


def envelopes():
    """Six rows of letters pinned side by side, with the years on tags: the stamps and the red marks of the post."""
    rng = random.Random(1961)
    im = Image.new('RGB', (1024, 512), (150, 116, 80))
    im = noisy(im, 5, 9, 2)
    years = ('1961-65', '1966-70', '1971-75', '1976-80', '1981-86', '1987-92')
    marks = ('MOVED', 'NO SUCH NUMBER', 'RETURN TO SENDER', 'HOUSE GONE', 'NOT HERE', 'RETURNED')
    for row in range(6):
        y = 6 + row * 84
        ImageDraw.Draw(im).rectangle((4, y + 24, 86, y + 52), fill=PAPER)
        ImageDraw.Draw(im).text((10, y + 28), years[row], font=font(19, 'Inkfree'), fill=INK)
        for col in range(9):
            old = 1 - row / 7
            paper = tuple(int(a * (1 - old * 0.35) + b * old * 0.35) for a, b in zip((238, 234, 222), (206, 174, 120)))
            e = Image.new('RGBA', (96, 62), paper + (255,))
            d = ImageDraw.Draw(e)
            d.rectangle((0, 0, 95, 61), outline=(120, 100, 76))
            d.rectangle((73, 5, 89, 24), fill=rng.choice(((150, 60, 50), (60, 90, 130), (80, 120, 80))), outline=(250, 250, 240))
            for k in range(3):
                d.line((24, 30 + k * 8, 24 + rng.randint(30, 58), 30 + k * 8), fill=(58, 58, 100), width=2)
            if rng.random() < 0.75:
                mark = rng.choice(marks)
                stamp = Image.new('RGBA', (96, 24), (0, 0, 0, 0))
                s = ImageDraw.Draw(stamp)
                f = fitted(s, mark, 14, 'arialbd', 86)
                width = s.textlength(mark, font=f)
                s.rectangle((2, 2, width + 8, 21), outline=RED + (255,), width=2)
                s.text((5, 3), mark, font=f, fill=RED + (255,))
                stamp = stamp.rotate(rng.uniform(-14, 14), expand=True, resample=Image.BICUBIC)
                e.alpha_composite(stamp, (2, 0))
            e = e.rotate(rng.uniform(-5, 5), expand=True, resample=Image.BICUBIC)
            im.paste(e, (96 + col * 102 + rng.randint(-3, 3), y + rng.randint(0, 6)), e)
    return im


p.texture('ar_ccletters', envelopes())

letters = Image.new('RGBA', (256, 32), (0, 0, 0, 0))   # the letters in the hills
d = ImageDraw.Draw(letters)
for i, c in enumerate('VINEWOOD'):
    f = font(30)
    d.text((i * 32 + 16 - d.textlength(c, font=f) / 2, -2), c, font=f, fill=(250, 248, 238, 255))
p.texture('ar_ccwood', letters)
p.texture('ar_cclamp', Image.new('RGB', (16, 16), (255, 255, 255)), plain=True)

# ---- 3. The room.
s = sets.Set(p, 'room', ORIGIN, 0, 1)          # facing 0: the frame of the set is (u, v, w)
m = s.mesh
panes = sets.Mesh(s)
WOODT, STEELT = sets.WOOD, sets.STEEL
CREAM_W, GREEN_W = (232, 220, 190), (92, 112, 92)
OAK, DARKWOOD, MID = (186, 146, 108), (112, 80, 56), (150, 110, 80)
STEELC, IRON, BRASS = (176, 178, 182), (84, 82, 84), (214, 170, 84)


def box(u0, v0, w0, u1, v1, w1, colour=OAK, texture=WOODT, solid=False, skip='', tile=1.0, light=1.0, mesh=None):
    (mesh or m).box((u0, v0, w0), (u1, v1, w1), texture, colour, tile, solid=solid, skip=skip, light=light)


def card(name, centre, facing, width, height, up=(0, 0, 1), turn=0.0, light=None):
    """A paper of the sheet on a flat face. facing: the direction to the reader. up: its top. turn: degrees, slightly askew."""
    c, n, up = (np.asarray(q, float) for q in (centre, facing, up))
    right = np.cross(up, n)
    right, up = right / np.linalg.norm(right), up / np.linalg.norm(up)
    a = math.radians(turn)
    right, up = right * math.cos(a) + up * math.sin(a), up * math.cos(a) - right * math.sin(a)
    right, up = right * width / 2, up * height / 2
    x0, y0, x1, y1 = SIGN[name]
    uv = np.array([(x0, y1), (x1, y1), (x1, y0), (x0, y0)], float) / 1024
    m.face([c - right - up, c + right - up, c + right + up, c - right + up], n, 'ar_ccsigns', uv=uv, light=light)


def wall(axis, at, facing, a0, a1, w0, w1, colour, texture=PLASTER, holes=(), tile=2.0):
    """An upright wall at u=at (axis 0) or v=at (axis 1) from a0 to a1, with holes (from, to, w from, w to)."""
    along = sorted({a0, a1} | {min(max(h[i], a0), a1) for h in holes for i in (0, 1)})
    up = sorted({w0, w1} | {min(max(h[i], w0), w1) for h in holes for i in (2, 3)})
    for s0, s1 in zip(along, along[1:]):
        for z0, z1 in zip(up, up[1:]):
            if any(h[0] <= (s0 + s1) / 2 <= h[1] and h[2] <= (z0 + z1) / 2 <= h[3] for h in holes):
                continue
            q = np.zeros((4, 3))
            q[:, axis], q[:, 1 - axis], q[:, 2] = at, (s0, s1, s1, s0), (z0, z0, z1, z1)
            n = np.zeros(3)
            n[axis] = facing
            m.face(q, n, texture, colour, tile)
            low, high = q.min(0), q.max(0)
            low[axis], high[axis] = sorted((at, at - facing * 0.1))
            m.solid(low, high)


wall(1, 0.0, 1, 0, W, 0, DADO, GREEN_W, holes=HOLES)
wall(1, 0.0, 1, 0, W, DADO, H, CREAM_W, holes=HOLES, tile=4.0)
for axis, at, facing, a1 in ((0, 0.0, 1, D), (0, W, -1, D), (1, D, -1, W)):
    wall(axis, at, facing, 0, a1, 0, DADO, GREEN_W)
    wall(axis, at, facing, 0, a1, DADO, H, CREAM_W, tile=4.0)
box(0, 0, DADO - 0.03, 0.025, D, DADO + 0.03, DARKWOOD, skip='x')
box(W - 0.025, 0, DADO - 0.03, W, D, DADO + 0.03, DARKWOOD, skip='X')
box(0, D - 0.025, DADO - 0.03, W, D, DADO + 0.03, DARKWOOD, skip='Y')
m.face([(0, 0, 0), (W, 0, 0), (W, D, 0), (0, D, 0)], (0, 0, 1), BOARDS, (206, 188, 166), 2.2)
m.solid((0, 0, -0.1), (W, D, 0.0))
m.face([(0, 0, H), (W, 0, H), (W, D, H), (0, D, H)], (0, 0, -1), PLASTER, (214, 206, 186), 4.0)
m.solid((0, 0, H), (W, D, H + 0.1))
for v in (3.0, 6.2, 9.4):
    box(0, v - 0.08, H - 0.14, W, v + 0.08, H, DARKWOOD, skip='Z')

# The reveals of the openings, the frames and the glass.
FRAME = (132, 142, 120)
for u0, u1, w0, w1 in HOLES:
    w0 = max(w0, 0.0)
    for u, n in ((u0, 1), (u1, -1)):
        m.face([(u, FACADE, w0), (u, 0, w0), (u, 0, w1), (u, FACADE, w1)], (n, 0, 0), PLASTER, FRAME, 1.0)
    m.face([(u0, FACADE, w1), (u1, FACADE, w1), (u1, 0, w1), (u0, 0, w1)], (0, 0, -1), PLASTER, FRAME, 1.0)
    m.face([(u0, FACADE, w0), (u1, FACADE, w0), (u1, 0, w0), (u0, 0, w0)], (0, 0, 1), WOODT if w0 else PLASTER, OAK if w0 else (150, 140, 120), 1.0)
for u0, u1 in WINDOWS:
    bars = [] if u1 - u0 < 1.5 else [(u0 + u1) / 2]
    for a, b, c, e in [(u0, u0 + 0.035, SILL, HEAD), (u1 - 0.035, u1, SILL, HEAD), (u0, u1, SILL, SILL + 0.035), (u0, u1, HEAD - 0.035, HEAD),
                       (u0, u1, 2.90, 2.94)] + [(x - 0.018, x + 0.018, SILL, HEAD) for x in bars]:
        box(a, -0.12, c, b, -0.07, e, FRAME, PLASTER)
    panes.face([(u0, -0.095, SILL), (u1, -0.095, SILL), (u1, -0.095, HEAD), (u0, -0.095, HEAD)], (0, -1, 0), sets.CLEAR_GLASS)
    panes.solid((u0, -0.12, SILL), (u1, -0.07, HEAD))
    box(u0 - 0.04, 0.0, SILL - 0.05, u1 + 0.04, 0.12, SILL, MID)
panes.face([(DOOR[0], -0.095, TRANSOM[0]), (DOOR[1], -0.095, TRANSOM[0]), (DOOR[1], -0.095, TRANSOM[1]), (DOOR[0], -0.095, TRANSOM[1])],
           (0, -1, 0), sets.CLEAR_GLASS)
panes.solid((DOOR[0], -0.12, TRANSOM[0]), (DOOR[1], -0.07, TRANSOM[1]))
box(DOOR[0], -0.12, TRANSOM[0] - 0.06, DOOR[1], 0.0, TRANSOM[0], FRAME, PLASTER, solid=True)

# The card in the window, to be read from the street and from inside.
box(3.30, 0.045, SILL, 4.42, 0.065, SILL + 0.39, KRAFT, CARD)
card('name', (3.86, 0.042, SILL + 0.195), (0, -1, 0), 1.08, 0.34)
card('name', (3.86, 0.068, SILL + 0.195), (0, 1, 0), 1.08, 0.34)

# ---- 4. The table with the city. Its own model, so that the room stays apart from the many small things.
TU0, TU1, TV0, TV1, T = 2.4, 8.4, 3.7, 8.7, 0.74
city = sets.Set(p, 'city', ORIGIN, 0, 2)
c = city.mesh


def cu(x):
    return TU0 + (x - WEST) / 480


def cv(y):
    return TV0 + (y - SOUTH) / 480


def map_uv(u, v):
    return (u - TU0) / (TU1 - TU0), (TV1 - v) / (TV1 - TV0)


def draped(u0, v0, u1, v1, w, light=1.0):
    """A flat piece of the painted map at the height w."""
    q = [(u0, v0, w), (u1, v0, w), (u1, v1, w), (u0, v1, w)]
    c.face(q, (0, 0, 1), 'ar_ccmap', uv=np.array([map_uv(a, b) for a, b, _ in q]), light=light)


draped(TU0, TV0, TU1, TV1, T)
# The table: a cardboard rim round the top, a frame, trestle legs, and a cloth that hides the boxes under it.
for a, b, d_, e in ((TU0 - 0.06, TV0 - 0.06, TU1 + 0.06, TV0), (TU0 - 0.06, TV1, TU1 + 0.06, TV1 + 0.06), (TU0 - 0.06, TV0, TU0, TV1),
                    (TU1, TV0, TU1 + 0.06, TV1)):
    box(a, b, T - 0.09, d_, e, T + 0.006, (182, 146, 100), CARD, tile=0.5, mesh=c)
box(TU0, TV0, T - 0.08, TU1, TV1, T - 0.001, DARKWOOD, skip='Z', mesh=c)
for u in (TU0 + 0.08, TU0 + 2.02, TU0 + 3.98, TU1 - 0.08):
    for v in (TV0 + 0.08, (TV0 + TV1) / 2, TV1 - 0.08):
        box(u - 0.04, v - 0.04, 0, u + 0.04, v + 0.04, T - 0.08, DARKWOOD, mesh=c)
c.solid((TU0 - 0.06, TV0 - 0.06, 0.0), (TU1 + 0.06, TV1 + 0.06, T + 0.56))     # nobody walks into the towers
for u, v, wide, deep, high in ((3.1, 4.4, 0.7, 0.5, 0.36), (3.3, 5.3, 0.5, 0.45, 0.3), (7.3, 7.9, 0.8, 0.5, 0.4), (4.9, 8.1, 0.6, 0.45, 0.33),
                               (7.6, 4.5, 0.55, 0.55, 0.42)):
    box(u, v, 0, u + wide, v + deep, high, (232, 222, 210), KRAFTC, tile=0.6, mesh=c)
    box(u + wide / 2 - 0.035, v - 0.004, high * 0.45, u + wide / 2 + 0.035, v + deep + 0.004, high + 0.004, (128, 100, 68), CARD, mesh=c)
    box(u - 0.005, v + deep / 2 - 0.03, high, u + wide + 0.005, v + deep / 2 + 0.03, high + 0.006, (150, 120, 84), CARD, mesh=c)

# (x, y, width, depth) in steps of 6 m from the north west corner of the map, and the height in metres: made once from the white
# blocks of the radar map and the heights of the game's buildings on them.
BLOCKS = [
    (232, 184, 11, 11, 57), (164, 197, 11, 11, 11), (191, 203, 11, 11, 24), (297, 204, 11, 11, 21), (440, 215, 11, 11, 31),
    (226, 226, 11, 11, 38), (439, 226, 11, 11, 33), (218, 129, 11, 10, 174), (300, 145, 11, 10, 40), (281, 224, 11, 10, 38),
    (237, 226, 10, 11, 38), (432, 155, 10, 10, 23), (98, 200, 10, 10, 20), (420, 145, 9, 11, 45), (98, 155, 11, 9, 18),
    (278, 133, 9, 10, 53), (206, 92, 8, 11, 121), (221, 96, 11, 8, 34), (218, 142, 8, 11, 20), (218, 153, 8, 11, 22),
    (139, 100, 9, 9, 70), (191, 223, 9, 9, 32), (432, 146, 10, 8, 22), (448, 172, 10, 8, 21), (264, 134, 7, 11, 211),
    (458, 149, 7, 11, 20), (262, 206, 7, 11, 35), (153, 207, 7, 11, 15), (297, 215, 11, 7, 25), (451, 221, 7, 11, 28),
    (170, 79, 9, 8, 15), (144, 156, 9, 8, 10), (174, 230, 8, 9, 21), (460, 169, 7, 10, 27), (116, 215, 7, 10, 9),
    (273, 268, 10, 7, 7), (221, 108, 6, 11, 42), (178, 127, 11, 6, 77), (149, 129, 11, 6, 37), (205, 149, 6, 11, 23),
    (234, 152, 6, 11, 34), (234, 175, 11, 6, 33), (243, 184, 6, 11, 49), (436, 186, 6, 11, 7), (274, 201, 6, 11, 24),
    (167, 211, 11, 6, 13), (325, 277, 11, 6, 11), (397, 283, 11, 6, 19), (257, 300, 11, 6, 7), (268, 300, 11, 6, 7),
    (256, 321, 11, 6, 8), (267, 321, 11, 6, 10), (392, 352, 6, 11, 13), (392, 363, 6, 11, 12), (348, 377, 11, 6, 11),
    (248, 136, 8, 8, 244), (235, 141, 8, 8, 98), (280, 310, 8, 8, 8), (185, 80, 9, 7, 9), (239, 118, 9, 7, 115),
    (288, 132, 7, 9, 51), (184, 136, 7, 9, 10), (65, 201, 9, 7, 43), (99, 214, 9, 7, 17), (254, 373, 7, 9, 13),
    (278, 373, 7, 9, 13), (152, 98, 10, 6, 17), (154, 197, 6, 10, 15), (154, 218, 6, 10, 14), (198, 62, 8, 7, 20),
    (187, 94, 11, 5, 21), (235, 167, 11, 5, 27), (437, 166, 5, 11, 9), (221, 185, 5, 11, 23), (175, 197, 5, 11, 12),
    (126, 209, 5, 11, 14), (229, 247, 11, 5, 11), (246, 247, 11, 5, 14), (326, 264, 5, 11, 22), (425, 324, 11, 5, 11),
    (436, 324, 11, 5, 12), (460, 322, 5, 11, 30), (460, 333, 5, 11, 22), (438, 352, 11, 5, 12), (267, 162, 6, 9, 73),
    (410, 162, 6, 9, 6), (324, 306, 9, 6, 13), (324, 316, 9, 6, 13), (278, 321, 9, 6, 12), (324, 327, 9, 6, 13),
    (266, 373, 6, 9, 13), (291, 373, 6, 9, 13), (303, 373, 6, 9, 13), (190, 170, 5, 10, 32), (440, 337, 5, 10, 12),
    (228, 108, 7, 7, 192), (331, 167, 7, 7, 20), (243, 156, 8, 6, 293), (324, 161, 8, 6, 27), (165, 187, 8, 6, 18),
    (183, 197, 6, 8, 10), (279, 300, 8, 6, 7), (201, 130, 9, 5, 83), (65, 163, 9, 5, 6), (434, 222, 5, 9, 26),
    (454, 110, 4, 11, 23), (152, 118, 11, 4, 13), (295, 112, 4, 11, 18), (244, 129, 11, 4, 19), (199, 170, 11, 4, 15),
    (82, 171, 4, 11, 16), (397, 179, 11, 4, 14), (82, 182, 4, 11, 16), (189, 197, 11, 4, 10), (447, 204, 11, 4, 21),
    (249, 206, 4, 11, 15), (361, 256, 11, 4, 9), (429, 257, 11, 4, 7), (461, 344, 4, 11, 22), (400, 152, 7, 6, 15),
    (279, 165, 7, 6, 24), (307, 297, 6, 7, 13), (339, 327, 6, 7, 13), (104, 23, 5, 8, 6), (125, 139, 8, 5, 13),
    (182, 149, 4, 10, 18), (88, 170, 4, 10, 41), (224, 175, 5, 8, 113), (239, 109, 6, 6, 145), (228, 117, 6, 6, 41),
    (284, 117, 6, 6, 61), (387, 132, 9, 4, 17), (235, 129, 4, 9, 91), (424, 156, 4, 9, 32), (144, 170, 4, 9, 19),
    (194, 187, 6, 6, 49), (65, 186, 4, 9, 24), (297, 227, 9, 4, 12), (213, 229, 6, 6, 22), (233, 311, 6, 6, 28),
    (232, 99, 7, 5, 36), (125, 156, 5, 7, 15), (145, 197, 7, 5, 14), (334, 287, 7, 5, 6), (169, 134, 3, 11, 9),
    (228, 142, 3, 11, 13), (316, 152, 11, 3, 17), (382, 166, 3, 11, 8), (150, 177, 11, 3, 8), (299, 196, 11, 3, 18),
    (210, 198, 3, 11, 18), (222, 200, 3, 11, 33), (191, 214, 11, 3, 24), (210, 209, 3, 11, 7), (267, 232, 3, 11, 19),
    (393, 250, 11, 3, 8), (174, 266, 3, 11, 24), (387, 276, 3, 11, 8), (291, 303, 3, 11, 9), (105, 142, 4, 8, 14),
    (179, 189, 8, 4, 18), (82, 203, 8, 4, 22), (276, 117, 5, 6, 22), (289, 125, 10, 3, 22), (267, 129, 6, 5, 20),
    (447, 131, 3, 10, 27), (458, 144, 6, 5, 17), (311, 145, 3, 10, 38), (288, 159, 3, 10, 18), (59, 167, 6, 5, 7),
    (382, 180, 5, 6, 8), (145, 183, 3, 10, 21), (116, 200, 3, 10, 11), (55, 221, 6, 5, 14), (126, 220, 5, 6, 14),
    (363, 264, 10, 3, 12), (379, 276, 6, 5, 12), (123, 23, 4, 7, 7), (410, 145, 4, 7, 19), (172, 157, 7, 4, 12),
    (277, 190, 4, 7, 7), (173, 96, 9, 3, 25), (173, 102, 9, 3, 17), (173, 119, 9, 3, 11), (177, 136, 3, 9, 12),
    (329, 146, 3, 9, 16), (362, 152, 3, 9, 16), (82, 160, 9, 3, 39), (458, 160, 9, 3, 29), (184, 170, 3, 9, 18),
    (65, 177, 3, 9, 23), (150, 183, 9, 3, 11), (123, 194, 9, 3, 8), (138, 197, 3, 9, 14), (183, 208, 3, 9, 10),
    (147, 216, 3, 9, 14), (381, 257, 9, 3, 10), (393, 257, 3, 9, 7), (312, 264, 3, 9, 6), (325, 287, 9, 3, 8),
    (291, 314, 3, 9, 10), (125, 146, 5, 5, 17), (211, 189, 5, 5, 72), (357, 272, 5, 5, 11), (363, 324, 5, 5, 13),
    (409, 333, 5, 5, 11), (236, 44, 6, 4, 11), (162, 100, 6, 4, 14), (163, 118, 6, 4, 11), (204, 142, 8, 3, 18),
    (87, 141, 4, 6, 51), (76, 149, 8, 3, 19), (109, 160, 6, 4, 16), (234, 163, 6, 4, 34), (420, 159, 3, 8, 28),
    (420, 169, 8, 3, 31), (89, 187, 3, 8, 21), (47, 201, 8, 3, 25), (344, 227, 8, 3, 8), (274, 224, 3, 8, 15),
    (131, 233, 8, 3, 20), (382, 264, 8, 3, 11), (361, 277, 6, 4, 11), (254, 312, 8, 3, 72), (347, 102, 2, 11, 48),
    (195, 129, 2, 11, 22), (153, 147, 11, 2, 6), (279, 154, 11, 2, 19), (228, 156, 2, 11, 13), (301, 170, 11, 2, 6),
]
HILL_CELL = 8  # steps of 6 m
CELL_M = 0.0125  # one step of 6 m on the table
MASK = np.asarray(Image.fromarray(MAP.astype(np.uint8)).resize((480, 400), Image.BOX), float)


def hill_levels():
    """Layers of card for the hills: higher the farther a green place of the north is from the streets."""
    r, g, b = MASK[..., 0], MASK[..., 1], MASK[..., 2]
    green = ((g > r + 8) & (g > b + 12)) | ((abs(r - 115) < 14) & (abs(g - 98) < 14))
    green[int((NORTH + 960) / 6):] = False
    deep = np.zeros(green.shape, int)
    part = green.copy()
    for _ in range(36):
        deep += part
        part = part & np.roll(part, 1, 0) & np.roll(part, -1, 0) & np.roll(part, 1, 1) & np.roll(part, -1, 1)
    deep[:2] = deep[2:4].max()
    small = np.array([[np.median(deep[y:y + HILL_CELL, x:x + HILL_CELL]) for x in range(0, 480, HILL_CELL)] for y in range(0, 96, HILL_CELL)])
    level = np.clip(np.ceil(small / 4.5), 0, 4).astype(int)
    return level


LEVEL = hill_levels()
STEP_W = 0.03


def hill_at(x, y):
    """The height of the hills at a step of the map."""
    i, j = int(y // HILL_CELL), int(x // HILL_CELL)
    return STEP_W * LEVEL[i, j] if 0 <= i < LEVEL.shape[0] and 0 <= j < LEVEL.shape[1] else 0.0


def rectangles(mask):
    """Whole rectangles that cover a mask: (column, row, width, height)."""
    free = mask.copy()
    rows, columns = free.shape
    for i in range(rows):
        for j in range(columns):
            if free[i, j]:
                wide = 1
                while j + wide < columns and free[i, j + wide]:
                    wide += 1
                high = 1
                while i + high < rows and free[i + high, j:j + wide].all():
                    high += 1
                free[i:i + high, j:j + wide] = False
                yield j, i, wide, high


def cell_uv(column, top, width, height, sheet=(1024, 512)):
    """Four texture points of a face: lower left, lower right, upper right, upper left of a piece of the sheet of the blocks."""
    x0, y0, x1, y1 = column + 1, top + 1, column + width - 1, top + height - 1
    return np.array([(x0, y1), (x1, y1), (x1, y0), (x0, y0)], float) / sheet


def sides(u0, v0, u1, v1, w0, w1, cell, light=1.0):
    """The four walls of a block. cell(width, height) -> the texture points."""
    for q, n, shade in (([(u0, v0, w0), (u1, v0, w0), (u1, v0, w1), (u0, v0, w1)], (0, -1, 0), 1.0),
                        ([(u1, v1, w0), (u0, v1, w0), (u0, v1, w1), (u1, v1, w1)], (0, 1, 0), 0.82),
                        ([(u0, v1, w0), (u0, v0, w0), (u0, v0, w1), (u0, v1, w1)], (-1, 0, 0), 0.9),
                        ([(u1, v0, w0), (u1, v1, w0), (u1, v1, w1), (u1, v0, w1)], (1, 0, 0), 0.9)):
        wide = abs(q[1][0] - q[0][0]) + abs(q[1][1] - q[0][1])
        c.face(q, n, 'ar_ccblocks', uv=cell(wide, w1 - w0), light=shade * light)


for k in range(1, LEVEL.max() + 1):
    for j, i, wide, high in rectangles(LEVEL >= k):
        u0, u1 = TU0 + j * HILL_CELL * CELL_M, TU0 + (j + wide) * HILL_CELL * CELL_M
        v1, v0 = TV1 - i * HILL_CELL * CELL_M, TV1 - (i + high) * HILL_CELL * CELL_M
        sides(u0, v0, u1, v1, T + (k - 1) * STEP_W, T + k * STEP_W,
              lambda wide_, high_: cell_uv(128, 256, 32, 24), light=0.9)
        draped(u0, v0, u1, v1, T + k * STEP_W, light=0.9 + k * 0.035)

rng = random.Random(1992)
ROOFS = {}
tall = []
for n, (x, y, wide, deep, high) in enumerate(BLOCKS[:196]):   # the smallest of the list are left out
    u0, u1 = TU0 + x * CELL_M + 0.003, TU0 + (x + wide) * CELL_M - 0.003
    v1, v0 = TV1 - y * CELL_M - 0.003, TV1 - (y + deep) * CELL_M + 0.003
    base = T + hill_at(x + wide / 2, y + deep / 2)
    raised = min(max(high / 480 * 1.4, 0.014), 0.52) + rng.uniform(-0.002, 0.003)
    if high < 11:
        style, roof = rng.choice((0, 1, 3, 1, 0)), rng.choice((3, 0, 6, 7, 1, 3))
    elif high < 30:
        style, roof = rng.choice((0, 2, 3, 4, 6, 7)), rng.choice((0, 1, 2, 4, 5))
    else:
        style, roof = rng.choice((5, 4, 6, 5)), rng.choice((2, 5, 1))
    sides(u0, v0, u1, v1, base, base + raised,
          lambda wide_, high_: cell_uv(style * 128, max(0, 256 - int(high_ * 800)), max(24, min(128, int(wide_ * 800))), min(256, int(high_ * 800))))
    c.face([(u0, v0, base + raised), (u1, v0, base + raised), (u1, v1, base + raised), (u0, v1, base + raised)], (0, 0, 1), 'ar_ccblocks',
           uv=cell_uv(roof * 128, 256, 128, 128), light=1.05)
    if high > 75:
        tall.append(((u0 + u1) / 2, (v0 + v1) / 2, base + raised, min(u1 - u0, v1 - v0)))

# The towers in the middle have a second, smaller storey and a mast, as the real ones do.
for u, v, w, wide in sorted(tall, key=lambda q: -q[2])[:7]:
    r = wide * 0.3
    sides(u - r, v - r, u + r, v + r, w, w + 0.045, lambda a, b: cell_uv(4 * 128, 200, 40, 36))
    c.face([(u - r, v - r, w + 0.045), (u + r, v - r, w + 0.045), (u + r, v + r, w + 0.045), (u - r, v + r, w + 0.045)], (0, 0, 1), 'ar_ccblocks',
           uv=cell_uv(5 * 128, 256, 128, 128))
    c.rod((u, v, w + 0.045), (u, v, w + 0.10), 0.0022, STEELT, IRON, sides=3, caps=False)

# The roads of the map, to stand cars and lamps on.
ROAD = MASK.max(2) < 45


def road_places(count, seed, apart):
    """(u, v, along) on roads of the map, `apart` metres of the table from each other. along: the road runs along u."""
    rows, columns = np.nonzero(ROAD[96:396, 4:476])
    order = list(range(len(rows)))
    random.Random(seed).shuffle(order)
    found = []
    for k in order:
        i, j = rows[k] + 96, columns[k] + 4
        across, up = ROAD[i, j - 3:j + 4].sum(), ROAD[i - 3:i + 4, j].sum()
        if abs(across - up) < 2:
            continue
        u, v = TU0 + (j + 0.5) * CELL_M, TV1 - (i + 0.5) * CELL_M
        if all((u - a) ** 2 + (v - b) ** 2 > apart ** 2 for a, b, _ in found):
            found.append((u, v, across > up))
            if len(found) == count:
                break
    return found


PAINT = ((170, 50, 40), (60, 90, 150), (226, 220, 200), (60, 120, 80), (220, 180, 50), (70, 68, 72), (150, 150, 156))
for u, v, along in road_places(60, 3, 0.2):
    a, b = (0.009, 0.0042) if along else (0.0042, 0.009)
    box(u - a, v - b, T, u + a, v + b, T + 0.0065, rng.choice(PAINT), CARD, skip='z', mesh=c)
for u, v, along in road_places(32, 11, 0.3):
    du, dv = (0, 0.008) if along else (0.008, 0)
    c.rod((u + du, v + dv, T), (u + du, v + dv, T + 0.03), 0.0012, STEELT, IRON, sides=3, caps=False)
    box(u + du - 0.0038, v + dv - 0.0038, T + 0.029, u + du + 0.0038, v + dv + 0.0038, T + 0.036, (255, 240, 180), 'ar_cclamp', skip='z', mesh=c)

# Parks: little tufts of green paper.
r_, g_, b_ = MASK[..., 0], MASK[..., 1], MASK[..., 2]
rows, columns = np.nonzero(((g_ > r_ + 20) & (g_ > b_ + 20))[92:390])
picked = random.Random(5).sample(range(len(rows)), min(64, len(rows)))
for k in picked:
    u, v = TU0 + (columns[k] + 0.5) * CELL_M, TV1 - (rows[k] + 92.5) * CELL_M
    r, h_ = rng.uniform(0.006, 0.009), rng.uniform(0.016, 0.026)
    colour = rng.choice(((86, 126, 66), (110, 140, 70), (70, 104, 60)))
    ring = [(u + r * math.cos(a), v + r * math.sin(a), T + 0.004) for a in (0.3, 2.4, 4.5)]
    for q0, q1 in zip(ring, ring[1:] + ring[:1]):
        mid = ((q0[0] + q1[0]) / 2 - u, (q0[1] + q1[1]) / 2 - v, 0.004)
        c.face([q0, q1, (u, v, T + h_)], mid, CARD, colour, 0.3, light=1.0)

# The letters in the hills, readable from the front and from behind.
hu, hv = cu(880), cv(-780)
hill_top = max(hill_at((u - TU0) / CELL_M, (TV1 - hv) / CELL_M) for u in np.linspace(hu - 0.34, hu + 0.34, 9)) + T
for n_, side in (((0, -1, 0), 1), ((0, 1, 0), -1)):
    q = [(hu - side * 0.34, hv, hill_top + 0.012), (hu + side * 0.34, hv, hill_top + 0.012), (hu + side * 0.34, hv, hill_top + 0.097),
         (hu - side * 0.34, hv, hill_top + 0.097)]
    c.face(q, n_, 'ar_ccwood', uv=np.array([(0, 1), (1, 1), (1, 0), (0, 0)], float), light=1.3)
for u in np.linspace(hu - 0.3, hu + 0.3, 5):
    c.rod((u, hv + 0.002, T), (u, hv + 0.002, hill_top + 0.014), 0.0015, WOODT, DARKWOOD, sides=3, caps=False)

# The pier with its wheel.
pu = cu(372)
for v0_, v1_ in ((cv(-2040), cv(-1700)),):
    box(pu - 0.022, v0_, T + 0.016, pu + 0.022, v1_, T + 0.023, (190, 150, 104), WOODT, mesh=c)
    for v in np.arange(v0_ + 0.02, v1_, 0.07):
        for u in (pu - 0.018, pu + 0.018):
            c.rod((u, v, T), (u, v, T + 0.016), 0.002, WOODT, DARKWOOD, sides=3, caps=False)
    hub = np.array((pu, v0_ + 0.08, T + 0.105))
    spokes = [hub + (0.062 * math.cos(a), 0, 0.062 * math.sin(a)) for a in np.arange(9) * math.pi / 4]
    for k, (q0, q1) in enumerate(zip(spokes, spokes[1:])):
        c.rod(q0, q1, 0.0025, CARD, (210, 70, 60), sides=3, caps=False)
        c.rod(hub, q0, 0.0015, CARD, (230, 225, 205), sides=3, caps=False)
        box(q0[0] - 0.006, q0[1] - 0.006, q0[2] - 0.014, q0[0] + 0.006, q0[1] + 0.006, q0[2] - 0.004, PAINT[k % 5], CARD, mesh=c)
    for side in (-0.035, 0.035):
        c.rod((pu + side, hub[1] + 0.006, T + 0.02), tuple(hub), 0.0025, STEELT, IRON, sides=3, caps=False)


def paper_plane(at, heading, size, mesh=c):
    """A folded paper plane. heading: degrees, the direction of its nose."""
    a = math.radians(heading)
    f, side = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
    at = np.array(at, float)
    nose, tail = at + f * size, at - f * size * 0.6
    left, right = tail + side * size * 0.62 + (0, 0, size * 0.12), tail - side * size * 0.62 + (0, 0, size * 0.12)
    keel = tail - (0, 0, size * 0.25)
    for q, n_ in (((nose, left, tail), (0, 0, 1)), ((nose, tail, right), (0, 0, 1)), ((nose, tail, keel), side)):
        mesh.face(q, n_, CARD, (246, 244, 236), 0.3, light=1.1)
        mesh.face(q, tuple(-np.asarray(n_, float)), CARD, (214, 212, 206), 0.3, light=1.0)


for x, y, heading in ((1520, -2600, 0), (1800, -2600, 0), (2040, -2490, 135), (1500, -2420, 90), (1640, -2425, 90)):
    paper_plane((cu(x), cv(y), T + 0.016), heading, 0.04)
# The little figure with the post bag, in front of a door of a house near the front of the table.
FX, FY = 2105, -2085
fu, fv = cu(FX), cv(FY)
box(fu - 0.05, fv + 0.022, T, fu + 0.05, fv + 0.10, T + 0.052, (214, 196, 156), CARD, mesh=c)     # his last house
c.face([(fu - 0.058, fv + 0.014, T + 0.05), (fu + 0.058, fv + 0.014, T + 0.05), (fu + 0.058, fv + 0.061, T + 0.082), (fu - 0.058, fv + 0.061, T + 0.082)],
       (0, -0.6, 0.8), CARD, (170, 78, 58), 0.3)
c.face([(fu + 0.058, fv + 0.108, T + 0.05), (fu - 0.058, fv + 0.108, T + 0.05), (fu - 0.058, fv + 0.061, T + 0.082), (fu + 0.058, fv + 0.061, T + 0.082)],
       (0, 0.6, 0.8), CARD, (150, 66, 50), 0.3)
for side in (-1, 1):
    c.face([(fu + side * 0.05, fv + 0.022, T + 0.052), (fu + side * 0.05, fv + 0.10, T + 0.052), (fu + side * 0.05, fv + 0.061, T + 0.08)],
           (side, 0, 0), CARD, (214, 196, 156), 0.3)
box(fu - 0.009, fv + 0.020, T, fu + 0.009, fv + 0.022, T + 0.032, (150, 40, 34), CARD, mesh=c)                       # its red door
for side in (-1, 1):
    box(fu + side * 0.0045 - 0.0028, fv - 0.003, T, fu + side * 0.0045 + 0.0028, fv + 0.004, T + 0.013, (40, 44, 70), CARD, mesh=c)
    box(fu + side * 0.0105 - 0.0022, fv - 0.002, T + 0.014, fu + side * 0.0105 + 0.0022, fv + 0.003, T + 0.028, (70, 110, 170), CARD, mesh=c)
box(fu - 0.008, fv - 0.004, T + 0.013, fu + 0.008, fv + 0.005, T + 0.029, (70, 110, 170), CARD, mesh=c)
box(fu - 0.0055, fv - 0.0045, T + 0.029, fu + 0.0055, fv + 0.0055, T + 0.039, (130, 88, 62), CARD, mesh=c)
box(fu - 0.0065, fv - 0.006, T + 0.039, fu + 0.0065, fv + 0.0065, T + 0.043, (44, 60, 100), CARD, mesh=c)
box(fu + 0.008, fv - 0.009, T + 0.008, fu + 0.019, fv + 0.001, T + 0.019, (150, 96, 52), CARD, mesh=c)               # the bag

# The notes on the rim of the table, leaning, read by who stands there.
lean = (0, -0.5, 0.85)
card('today', (fu, TV0 - 0.045, T + 0.052), lean, 0.17, 0.085, up=(0, 0.85, 0.5))
card('sneeze', (cu(1500), TV0 - 0.045, T + 0.04), lean, 0.2, 0.062, up=(0, 0.85, 0.5))

# Night: the little lamps shine.
part = c.part()
lamp = c.materials.index('ar_cclamp')
points = np.unique(np.array(part.t)[np.array(part.mat) == lamp])
part.day[points] = (235, 220, 160, 255)
part.night[points] = (255, 236, 160, 255)
where = ORIGIN + (0, 0, 0)
part.v = np.stack([-part.v[:, 1], part.v[:, 0], part.v[:, 2]], 1)          # from (u, v, w) to the frame of the building
part.normal = np.stack([-part.normal[:, 1], part.normal[:, 0], part.normal[:, 2]], 1)
hull = sets.Mesh(city)
for b in c.collision.boxes:
    low, high = span(*b[:6])
    hull.collision.boxes.append((*(low - ORIGIN), *(high - ORIGIN), *b[6:]))
p.make([part], tuple(ORIGIN), hull.collision)

# ---- 5. The two steps before the table, to look down on the city.
for u0, u1, v0, v1, w in ((5.9, 7.5, 2.62, 3.02, 0.22), (5.9, 7.5, 3.02, 3.62, 0.44)):
    box(u0, v0, 0, u1, v1, w, MID, solid=True)
    box(u0 - 0.01, v0 - 0.02, w - 0.035, u1 + 0.01, v0, w, DARKWOOD)
    box(u0 + 0.1, v0 + 0.03, w, u1 - 0.1, v1 - 0.03, w + 0.004, (150, 60, 50), CARD, skip='z', tile=0.4)

# ---- 6. The south wall: his work bench, where the city is cut and glued.
BU, BV0, BV1, BH = 0.78, 4.7, 7.7, 0.80
box(0.0, BV0, BH - 0.05, BU, BV1, BH, OAK)
for u in (0.06, BU - 0.08):
    for v in (BV0 + 0.08, (BV0 + BV1) / 2, BV1 - 0.08):
        box(u - 0.035, v - 0.035, 0, u + 0.035, v + 0.035, BH - 0.05, DARKWOOD)
box(0.04, BV0 + 0.1, 0.22, BU - 0.1, BV1 - 0.1, 0.25, MID)
m.solid((0, BV0, 0), (BU, BV1, BH))
for k, v in enumerate((4.85, 5.4, 6.9)):    # stacks of old newspapers below
    for i in range(5 + k):
        box(0.10, v, 0.25 + i * 0.022, 0.55, v + 0.38, 0.27 + i * 0.022, (198 - i % 2 * 24, 192 - i % 2 * 24, 176 - i % 2 * 22), CARD, skip='z')


def flat_paper(name, u, v, w, wide, deep, turn=0.0, top=(-1, 0)):
    """A paper that lies on something. top: where its upper edge points, in (u, v)."""
    card(name, (u, v, w), (0, 0, 1), wide, deep, up=(*top, 0), turn=turn, light=0.98)


flat_paper('news1', 0.42, 5.05, BH + 0.003, 0.48, 0.34, 4)
flat_paper('news2', 0.40, 7.15, BH + 0.004, 0.46, 0.33, -9)


def open_box(u, v, w, wide, deep, high, colour=(188, 152, 106)):
    """A card box without a lid, with sides seen from inside and outside."""
    t = 0.008
    box(u, v, w, u + wide, v + deep, w + 0.01, colour, CARD)
    for a, b, d_, e in ((u, v, u + wide, v + t), (u, v + deep - t, u + wide, v + deep), (u, v + t, u + t, v + deep - t),
                        (u + wide - t, v + t, u + wide, v + deep - t)):
        box(a, b, w + 0.01, d_, e, w + high, colour, CARD)


for k, v in enumerate((5.55, 5.86, 6.62)):   # boxes of windows, cut out one by one
    open_box(0.08, v, BH, 0.26, 0.26, 0.09)
    for i in range(34):
        a, b = 0.11 + rng.random() * 0.18, v + 0.03 + rng.random() * 0.18
        z = BH + 0.02 + rng.random() * 0.045
        du, dv = (0.02, 0.028) if rng.random() < 0.5 else (0.028, 0.02)
        x0, y0 = 768 + rng.randrange(0, 200), 570 + rng.randrange(0, 110)
        m.face([(a, b, z), (a + du, b, z), (a + du, b + dv, z + 0.008), (a, b + dv, z + 0.008)], (0, 0, 1), 'ar_ccsigns',
               uv=np.array([(x0, y0 + 30), (x0 + 24, y0 + 30), (x0 + 24, y0), (x0, y0)], float) / 1024, light=1.0)
card('windows', (0.341, 5.685, BH + 0.047), (1, 0, 0), 0.2, 0.075)
# Scissors, lying open.
for side in (-1, 1):
    end = (0.56 + 0.0, 6.02 + side * 0.055, BH + 0.008)
    m.rod((0.56, 6.02 - side * 0.0, BH + 0.008), (0.40, 6.02 - side * 0.035, BH + 0.008), 0.006, STEELT, STEELC, sides=4, end_radius=0.001)
    m.rod((0.56, 6.02, BH + 0.008), (0.63, 6.02 + side * 0.035, BH + 0.008), 0.005, STEELT, IRON, sides=4)
    ring_ = [(0.66 + 0.03 * math.cos(a), 6.02 + side * 0.047 + 0.022 * math.sin(a), BH + 0.008) for a in np.arange(9) * math.pi / 4]
    for q0, q1 in zip(ring_, ring_[1:]):
        m.rod(q0, q1, 0.006, CARD, (180, 50, 40), sides=4, caps=False)
# A pot of glue with its brush, a cutting board with a half made house, a ruler and pencils in a tin.
m.vessel((0.58, 5.38, BH), 0.095, 0.042, 0.047, 0.065, (210, 210, 204), (236, 226, 188), texture=CARD)
m.rod((0.56, 5.38, BH + 0.05), (0.66, 5.40, BH + 0.19), 0.007, WOODT, (190, 60, 50), sides=5)
box(0.24, 6.18, BH, 0.72, 6.56, BH + 0.008, (70, 112, 84), CARD)
box(0.38, 6.28, BH + 0.008, 0.52, 6.44, BH + 0.085, (200, 170, 120), CARD)
m.face([(0.37, 6.27, BH + 0.085), (0.53, 6.27, BH + 0.085), (0.53, 6.36, BH + 0.135), (0.37, 6.36, BH + 0.135)], (0, -0.5, 0.87), CARD, (170, 84, 62), 0.3)
box(0.71, 6.56, BH, 0.74, 6.96, BH + 0.005, (214, 190, 130))
m.vessel((0.16, 6.30, BH), 0.11, 0.035, 0.036, 0.008, (120, 130, 140), (60, 60, 60), texture=STEELT)
for k, colour in enumerate(((200, 60, 50), (60, 90, 160), (210, 180, 60), (60, 60, 60))):
    m.rod((0.16 + 0.008 * k - 0.012, 6.30, BH + 0.02), (0.14 + 0.022 * k - 0.02, 6.27 + 0.02 * (k % 2), BH + 0.19), 0.004, CARD, colour, sides=4)
# A lamp with a jointed arm.
m.rod((0.14, 6.72, BH), (0.14, 6.72, BH + 0.025), 0.07, STEELT, (60, 90, 70), sides=8)
for q0, q1 in (((0.14, 6.72, BH + 0.02), (0.10, 6.66, BH + 0.34)), ((0.10, 6.66, BH + 0.34), (0.32, 6.40, BH + 0.50))):
    m.rod(q0, q1, 0.008, STEELT, IRON, sides=4)
m.rod((0.32, 6.40, BH + 0.52), (0.38, 6.34, BH + 0.43), 0.03, STEELT, (60, 90, 70), sides=8, caps=False, end_radius=0.085, inside=True)
# Sheets of card that lean on the wall, and a shelf with rolls of paper above the bench.
for k, (v, high, colour) in enumerate(((7.85, 1.25, (255, 244, 230)), (7.95, 1.05, (214, 204, 190)), (8.05, 1.35, (236, 224, 208)))):
    m.face([(0.28 - k * 0.07, v, 0.0), (0.28 - k * 0.07, v + 0.8, 0.0), (0.03 + k * 0.006, v + 0.8, high), (0.03 + k * 0.006, v, high)], (1, 0, 0.2),
           KRAFTC, colour, 0.8, light=1.0)
m.solid((0, 7.85, 0), (0.3, 8.85, 1.3))
box(0.0, 4.9, 1.66, 0.26, 7.5, 1.69, DARKWOOD)
for v, colour in ((5.05, (90, 120, 84)), (5.2, (150, 70, 60)), (5.35, (80, 100, 140)), (5.5, (210, 190, 140)), (7.0, (190, 156, 108))):
    m.rod((0.02, v, 1.75), (0.24, v, 1.75), 0.055, CARD, colour, sides=8)
for k, v in enumerate((5.75, 6.1, 6.45)):    # shoe boxes: trees, cars, roofs
    box(0.01, v, 1.69, 0.25, v + 0.3, 1.82, ((188, 152, 106), (120, 96, 120), (188, 152, 106))[k], CARD)
    box(0.005, v - 0.005, 1.82, 0.255, v + 0.305, 1.85, (160, 128, 90), CARD)
card('calendar', (0.012, 4.45, 1.55), (1, 0, 0), 0.30, 0.36)


def chair(u, v, facing, colour=MID):
    """A wooden chair. facing: (du, dv) where the person on it looks."""
    f = np.array((*facing, 0.0))
    side = np.array((-f[1], f[0], 0.0))
    at = lambda a, b, c_: np.array((u, v, 0.0)) + f * a + side * b + (0, 0, c_)
    def block(a0, b0, c0, a1, b1, c1, tint):
        corners = np.array([at(a0, b0, c0), at(a1, b1, c1)])
        m.box(corners.min(0), corners.max(0), WOODT, tint)
    block(-0.22, -0.22, 0.42, 0.22, 0.22, 0.46, colour)
    for a in (-0.19, 0.19):
        for b in (-0.19, 0.19):
            block(a - 0.022, b - 0.022, 0.0, a + 0.022, b + 0.022, 0.42, DARKWOOD)
    for b in (-0.19, 0.19):
        block(-0.212, b - 0.022, 0.46, -0.172, b + 0.022, 0.94, DARKWOOD)
    block(-0.208, -0.17, 0.78, -0.176, 0.17, 0.92, colour)
    block(-0.205, -0.17, 0.60, -0.179, 0.17, 0.66, colour)
    corners = np.array([at(-0.22, -0.22, 0), at(0.22, 0.22, 0.46)])
    m.solid(corners.min(0), corners.max(0))
    back = np.array([at(-0.212, -0.22, 0.46), at(-0.172, 0.22, 0.94)])
    m.solid(back.min(0), back.max(0))


chair(1.06, 6.34, (-1, 0))

# ---- 7. The north wall: the letters, and his bag and cap on their nails.
LV0, LV1, LW0, LW1 = 3.9, 9.3, 1.09, 3.11
m.face([(W - 0.015, LV1, LW0), (W - 0.015, LV0, LW0), (W - 0.015, LV0, LW1), (W - 0.015, LV1, LW1)], (-1, 0, 0), 'ar_ccletters',
       uv=np.array([(0, 1), (1, 1), (1, 0), (0, 0)], float), light=0.95)
# Who looks north has -v on the right, so the years read from the left.
for v0_, v1_, w0_, w1_ in ((LV0 - 0.05, LV1 + 0.05, LW1, LW1 + 0.05), (LV0 - 0.05, LV1 + 0.05, LW0 - 0.05, LW0),
                           (LV0 - 0.05, LV0, LW0, LW1), (LV1, LV1 + 0.05, LW0, LW1)):
    box(W - 0.035, v0_, w0_, W, v1_, w1_, DARKWOOD, skip='X')
card('letters_title', (W - 0.014, (LV0 + LV1) / 2, LW1 + 0.30), (-1, 0, 0), 2.1, 0.29)
for k in range(8):      # the newest ones, not yet pinned, in shoe boxes on a low bench
    v = LV0 + 0.05 + k * 0.67
    open_box(W - 0.38, v, 0.46, 0.34, 0.4, 0.14, (188, 152, 106) if k % 3 else (130, 110, 130))
    for i in range(5):
        a = v + 0.06 + i * 0.062
        box(W - 0.35, a, 0.47, W - 0.07, a + 0.012, 0.61 + rng.uniform(-0.01, 0.03), (232 - i % 3 * 14, 226 - i % 3 * 16, 208 - i % 3 * 22), CARD,
            skip='z')
box(W - 0.42, LV0, 0.42, W, LV1, 0.46, OAK)
for v in (LV0 + 0.1, (LV0 + LV1) / 2, LV1 - 0.1):
    box(W - 0.38, v - 0.03, 0, W - 0.04, v + 0.03, 0.42, DARKWOOD)
m.solid((W - 0.42, LV0, 0), (W, LV1, 0.62))
# The bag and the cap, near the front.
LEATHERC, NAVY = (108, 52, 12), (44, 58, 100)
box(W - 0.028, 2.30, 1.70, W, 3.45, 1.84, DARKWOOD, skip='X')
for v in (2.55, 3.15):
    m.rod((W - 0.02, v, 1.76), (W - 0.11, v, 1.79), 0.016, WOODT, MID, sides=6)
for q0, q1 in (((W - 0.07, 3.15, 1.79), (W - 0.075, 3.36, 1.30)), ((W - 0.07, 3.15, 1.79), (W - 0.075, 2.94, 1.30))):
    m.rod(q0, q1, 0.014, CARD, (96, 60, 36), sides=4, caps=False)
box(W - 0.15, 2.90, 0.98, W - 0.03, 3.40, 1.32, LEATHERC, sets.LEATHER, tile=0.5)
box(W - 0.17, 2.89, 1.14, W - 0.02, 3.41, 1.34, (84, 38, 8), sets.LEATHER, tile=0.5)
for v in (3.0, 3.29):
    box(W - 0.18, v, 1.10, W - 0.17, v + 0.035, 1.20, BRASS, STEELT)
for v, lean_ in ((3.04, -0.02), (3.13, 0.015), (3.22, 0.035)):    # letters that stick out of it
    m.face([(W - 0.09, v - 0.055, 1.30), (W - 0.09, v + 0.055, 1.30), (W - 0.09, v + 0.055 + lean_, 1.40), (W - 0.09, v - 0.055 + lean_, 1.40)],
           (-1, 0, 0), CARD, (232, 226, 208), 0.3)
m.rod((W - 0.10, 2.55, 1.76), (W - 0.10, 2.55, 1.84), 0.105, CARD, NAVY, sides=10)
m.rod((W - 0.10, 2.55, 1.84), (W - 0.10, 2.55, 1.885), 0.135, CARD, NAVY, sides=10, end_radius=0.115)
box(W - 0.27, 2.47, 1.755, W - 0.17, 2.63, 1.775, (26, 24, 28), CARD)
box(W - 0.212, 2.53, 1.785, W - 0.20, 2.57, 1.83, BRASS, STEELT)
card('portrait', (W - 0.012, 1.55, 1.75), (-1, 0, 0), 0.34, 0.41)
card('street', (W - 0.012, 0.85, 1.55), (-1, 0, 0), 0.46, 0.345, turn=2)

# ---- 8. The back: the chest with the houses that were torn down.
CU0, CU1, CV, CH = 3.5, 7.3, 11.38, 0.98
box(CU0, CV, 0.08, CU1, D, CH - 0.04, (150, 108, 76))
box(CU0 - 0.04, CV - 0.04, CH - 0.04, CU1 + 0.04, D, CH, OAK)
for u in (CU0 + 0.06, CU1 - 0.06):
    box(u - 0.05, CV + 0.02, 0, u + 0.05, D, 0.08, DARKWOOD)
m.solid((CU0, CV - 0.04, 0), (CU1, D, CH))
for i in range(5):
    for j in range(3):
        u0, w0 = CU0 + 0.05 + i * 0.742, 0.13 + j * 0.27
        if (i, j) == (2, 2):
            box(u0 + 0.01, CV - 0.005, w0, u0 + 0.68, CV + 0.002, w0 + 0.23, (50, 34, 24), CARD)
            continue
        box(u0, CV - 0.018, w0, u0 + 0.70, CV, w0 + 0.24, (170, 124, 88))
        for u in (u0 + 0.16, u0 + 0.54):
            box(u - 0.03, CV - 0.04, w0 + 0.07, u + 0.03, CV - 0.018, w0 + 0.095, BRASS, STEELT)
        card('drawer%d' % ((i + 2 * j) % 4 + 1), (u0 + 0.35, CV - 0.020, w0 + 0.16), (0, -1, 0), 0.20, 0.062)


def house(u, v, w, wide, deep, high, colour, roof):
    box(u, v, w, u + wide, v + deep, w + high, colour, CARD)
    for v_a, n_ in ((v, -1), (v + deep, 1)):
        m.face([(u - 0.008, v_a + n_ * 0.006, w + high), (u + wide + 0.008, v_a + n_ * 0.006, w + high), (u + wide + 0.008, v + deep / 2, w + high + 0.038),
                (u - 0.008, v + deep / 2, w + high + 0.038)], (0, n_, 1.3), CARD, roof, 0.3, light=1.0)
    for a, n_ in ((u, -1), (u + wide, 1)):
        m.face([(a, v, w + high), (a, v + deep, w + high), (a, v + deep / 2, w + high + 0.036)], (n_, 0, 0), CARD, colour, 0.3)
    box(u + wide * 0.4, v - 0.002, w, u + wide * 0.6, v, w + high * 0.62, (86, 60, 46), CARD)
    for a in (0.08, 0.72):
        box(u + wide * a, v - 0.002, w + high * 0.35, u + wide * (a + 0.2), v, w + high * 0.72, (86, 104, 126), CARD)


# The drawer that stands open, with its houses.
du0, dw = CU0 + 0.05 + 2 * 0.742, 0.13 + 2 * 0.27
box(du0, CV - 0.50, dw, du0 + 0.70, CV - 0.005, dw + 0.012, (150, 110, 76))
for a, b, d_, e in ((du0, CV - 0.50, du0 + 0.018, CV), (du0 + 0.682, CV - 0.50, du0 + 0.70, CV)):
    box(a, b, dw + 0.012, d_, e, dw + 0.06, (150, 110, 76))
box(du0, CV - 0.52, dw - 0.005, du0 + 0.70, CV - 0.50, dw + 0.09, (170, 124, 88))
for u in (du0 + 0.07, du0 + 0.63):
    box(u - 0.03, CV - 0.542, dw + 0.03, u + 0.03, CV - 0.52, dw + 0.055, BRASS, STEELT)
card('comeback', (du0 + 0.35, CV - 0.522, dw + 0.045), (0, -1, 0), 0.40, 0.084)
m.solid((du0, CV - 0.52, dw), (du0 + 0.70, CV, dw + 0.11))
for i, (colour, roof) in enumerate((((222, 200, 160), (170, 80, 60)), ((150, 170, 190), (90, 80, 76)), ((200, 150, 130), (110, 70, 60)),
                                    ((214, 214, 196), (80, 110, 90)), ((190, 160, 116), (150, 60, 50)), ((160, 180, 150), (100, 90, 80)))):
    house(du0 + 0.06 + i % 3 * 0.215, CV - 0.42 + i // 3 * 0.20, dw + 0.012, 0.13, 0.10, 0.085, colour, roof)
# Three that do not fit the drawers stand on top of the chest.
house(CU0 + 0.25, CV + 0.2, CH, 0.26, 0.2, 0.17, (90, 130, 170), (80, 70, 66))
house(CU0 + 0.72, CV + 0.22, CH, 0.34, 0.18, 0.12, (206, 180, 130), (160, 70, 56))
house(CU1 - 0.6, CV + 0.18, CH, 0.22, 0.22, 0.22, (178, 116, 86), (90, 80, 70))
card('torn', (5.4, D - 0.012, 1.95), (0, -1, 0), 1.0, 0.98)
box(4.87, D - 0.008, 1.43, 5.93, D, 2.47, KRAFT, CARD, skip='Y')

# ---- 9. The corner where he sits, and the store of card opposite.
# A small table with a kettle and a mug beside the armchair, and a shelf with his tins.
box(2.0, 10.72, 0.56, 2.5, 11.22, 0.60, OAK)
for u in (2.05, 2.45):
    for v in (10.77, 11.17):
        box(u - 0.022, v - 0.022, 0, u + 0.022, v + 0.022, 0.56, DARKWOOD)
m.solid((2.0, 10.72, 0), (2.5, 11.22, 0.6))
m.rod((2.33, 11.04, 0.60), (2.33, 11.04, 0.73), 0.085, STEELT, (190, 190, 196), sides=10, end_radius=0.065)
m.rod((2.33, 11.04, 0.73), (2.33, 11.04, 0.77), 0.065, STEELT, IRON, sides=10, end_radius=0.02)
m.rod((2.27, 11.04, 0.66), (2.17, 11.04, 0.75), 0.014, STEELT, (190, 190, 196), sides=5)
m.vessel((2.14, 10.86, 0.60), 0.095, 0.038, 0.042, 0.07, (200, 210, 214), (90, 52, 30), texture=CARD)
box(0.5, D - 0.22, 1.55, 2.4, D, 1.58, DARKWOOD)
for u, colour, high in ((0.65, (150, 50, 44), 0.16), (0.9, (60, 90, 130), 0.2), (1.1, (190, 160, 90), 0.13), (1.55, (90, 120, 84), 0.18)):
    m.rod((u, D - 0.11, 1.58), (u, D - 0.11, 1.58 + high), 0.07, CARD, colour, sides=10)
    m.rod((u, D - 0.11, 1.58 + high), (u, D - 0.11, 1.60 + high), 0.072, STEELT, STEELC, sides=10)
box(1.85, D - 0.18, 1.58, 2.25, D - 0.06, 1.82, (112, 74, 48))          # a clock
m.face([(1.93, D - 0.181, 1.62), (2.17, D - 0.181, 1.62), (2.17, D - 0.181, 1.80), (1.93, D - 0.181, 1.80)], (0, -1, 0), CARD, (236, 232, 214), 0.3)
m.rod((2.05, D - 0.186, 1.71), (2.05, D - 0.186, 1.775), 0.004, CARD, (30, 28, 28), sides=3)
m.rod((2.05, D - 0.186, 1.71), (2.095, D - 0.186, 1.70), 0.005, CARD, (30, 28, 28), sides=3)
box(0.35, 9.9, 0.0, 2.6, 11.6, 0.012, (132, 62, 52), CARD, skip='z', tile=0.4)
box(0.45, 10.0, 0.012, 2.5, 11.5, 0.016, (170, 140, 100), CARD, skip='z', tile=0.4)
# Flat card, sorted by size, and cartons that still wait to be cut.
for k in range(14):
    a = rng.uniform(-0.03, 0.03)
    box(8.3 + a, 10.9 - a, k * 0.032, 9.7 + a, D - 0.1 - a, k * 0.032 + 0.03, (240 - k % 3 * 30, 232 - k % 3 * 30, 222 - k % 3 * 30), KRAFTC)
m.solid((8.3, 10.9, 0), (9.7, D, 0.46))
for u, v, w, wide, deep, high in ((9.85, 11.25, 0, 0.8, 0.65, 0.55), (10.0, 11.35, 0.55, 0.6, 0.5, 0.42), (9.95, 10.35, 0, 0.7, 0.7, 0.5),
                                  (7.6, 11.45, 0, 0.55, 0.45, 0.4)):
    box(u, v, w, u + wide, v + deep, w + high, (240, 232, 222), KRAFTC, solid=True, tile=0.6)
    box(u + wide / 2 - 0.035, v - 0.003, w + high * 0.55, u + wide / 2 + 0.035, v + deep + 0.003, w + high + 0.004, (206, 180, 130), CARD)
for k in range(9):
    flat_paper('news2' if k == 8 else 'news1', 8.75 + rng.uniform(-0.02, 0.02), 11.25, 0.452 + k * 0.004, 0.5, 0.36, rng.uniform(-12, 12), top=(0, 1))

# ---- 10. The front: a chair for who comes to look, a bench under the windows, a coat stand and the visitors' book.
chair(4.0, 2.1, (0, 1), (140, 90, 70))
box(3.8, 2.7, 0.60, 4.2, 3.1, 0.63, OAK)
m.rod((4.0, 2.9, 0.0), (4.0, 2.9, 0.6), 0.028, WOODT, DARKWOOD, sides=8)
m.rod((4.0, 2.9, 0.0), (4.0, 2.9, 0.03), 0.16, WOODT, DARKWOOD, sides=10)
m.solid((3.8, 2.7, 0), (4.2, 3.1, 0.63))
m.vessel((3.93, 2.84, 0.63), 0.095, 0.038, 0.042, 0.07, (214, 150, 90), (84, 50, 30), texture=CARD)
m.rod((4.08, 2.98, 0.63), (4.08, 2.98, 0.645), 0.085, CARD, (232, 230, 220), sides=10)
for k in range(4):
    m.rod((4.08 + 0.035 * math.cos(k * 1.6), 2.98 + 0.035 * math.sin(k * 1.6), 0.645),
          (4.08 + 0.035 * math.cos(k * 1.6), 2.98 + 0.035 * math.sin(k * 1.6), 0.66), 0.028, CARD, (196, 140, 80), sides=8)
box(8.4, 0.14, 0.42, 10.4, 0.56, 0.46, OAK)
for u in (8.5, 10.3):
    box(u - 0.04, 0.18, 0, u + 0.04, 0.52, 0.42, DARKWOOD)
m.solid((8.4, 0.14, 0), (10.4, 0.56, 0.46))
box(8.6, 0.18, 0.46, 9.3, 0.52, 0.52, (150, 60, 54), CARD)
flat_paper('news2', 9.9, 0.36, 0.464, 0.4, 0.29, 7, top=(0, 1))
m.rod((0.42, 0.55, 0), (0.42, 0.55, 1.78), 0.022, WOODT, DARKWOOD, sides=8)
m.rod((0.42, 0.55, 0), (0.42, 0.55, 0.04), 0.2, WOODT, DARKWOOD, sides=10)
for a in range(4):
    end = (0.42 + 0.14 * math.cos(a * 1.57 + 0.4), 0.55 + 0.14 * math.sin(a * 1.57 + 0.4), 1.74)
    m.rod((0.42, 0.55, 1.62), end, 0.012, WOODT, DARKWOOD, sides=5)
m.rod((0.50, 0.66, 1.02), (0.52, 0.68, 1.68), 0.11, CARD, (96, 100, 82), sides=8, end_radius=0.05)    # a rain coat
m.solid((0.2, 0.35, 0), (0.65, 0.8, 1.8))
# The visitors' book on a stand.
m.rod((0.75, 3.2, 0), (0.75, 3.2, 0.98), 0.03, WOODT, DARKWOOD, sides=8)
m.rod((0.75, 3.2, 0), (0.75, 3.2, 0.03), 0.18, WOODT, DARKWOOD, sides=10)
box(0.55, 2.98, 0.98, 0.95, 3.42, 1.01, OAK)
box(0.58, 3.01, 1.01, 0.92, 3.39, 1.03, (96, 44, 40), CARD)
m.face([(0.60, 3.03, 1.032), (0.90, 3.03, 1.032), (0.90, 3.37, 1.032), (0.60, 3.37, 1.032)], (0, 0, 1), CARD, (236, 230, 212), 0.4)
for k in range(9):
    box(0.62, 3.06 + k * 0.032, 1.032, 0.74 + rng.uniform(0, 0.12), 3.063 + k * 0.032, 1.033, (60, 60, 100), CARD, skip='z')
m.solid((0.55, 2.98, 0), (0.95, 3.42, 1.02))
card('hands', (0.012, 2.1, 1.6), (1, 0, 0), 0.56, 0.29, turn=-2)

m.make()
panes.make(glass=True)
# A sill of stone before the door: the pavement ends 40 cm before the shop front. It belongs outside, so it is a model of its own.
sill = sets.Set(p, 'sill', ORIGIN, 0, 3)
step = sets.Mesh(sill)
step.box((DOOR[0] - 0.08, -0.52, -0.12), (DOOR[1] + 0.08, 0.0, 0.0), PLASTER, (150, 148, 142), solid=True, skip='z')
part = step.part()
part.v = np.stack([-part.v[:, 1], part.v[:, 0], part.v[:, 2]], 1)
part.normal = np.stack([-part.normal[:, 1], part.normal[:, 0], part.normal[:, 2]], 1)
hull = sets.Mesh(sill)
low, high = span(*step.collision.boxes[0][:6])
hull.collision.boxes.append((*(low - ORIGIN), *(high - ORIGIN), *step.collision.boxes[0][6:]))
p.make([part], tuple(ORIGIN), hull.collision).outside = True

# The armchair of the game, turned to the room.
chairman = s.game(1765, 1.15, 10.85, spin=0)
s.solid_game(chairman, 1.15, 10.85)

sets.ceiling_lamps(p, L(5.4, 6.2), 0, ceiling=H, columns=3, spacing=(2.3, 2.3), style='shade', colour=(232, 214, 170))
for u, v in ((1.4, 6.2), (9.4, 6.2), (5.4, 10.6), (5.4, 1.5)):
    sets.ceiling_lamps(p, L(u, v), 0, ceiling=H, columns=1, style='shade', colour=(232, 214, 170), seed=int(u * 7 + v))

# ---- 11. The door, and what the game must know.
p.door('shop_narrow', L(DOOR[0] - 0.03, -0.07, 0.0), 90)
p.opening(*span(DOOR[0], FACADE, -0.07, DOOR[1], 0.02, 2.07), axis=0)
p.opening(*span(DOOR[0], FACADE, TRANSOM[0], DOOR[1], 0.02, TRANSOM[1]), axis=0)
for u0, u1 in WINDOWS:
    p.opening(*span(u0, FACADE, SILL, u1, 0.02, HEAD), axis=0)

low, high = span(-0.1, -0.1, -0.4, W + 0.1, D + 0.1, H + 0.15)
corners = p.world(np.array([low, high]))
low, high = corners.min(0), corners.max(0)
p.ini = '''[Indoor.CardboardCityLS]
; a shut pawn shop that never had an enex
Box=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
NameText=The Cardboard City
Sky=4
Windows=1
''' % (*low, *high)

p.street = p.world(L(DOOR_U, -2.4, 0.3))[0]
g = lambda u, v, w=0.0: p.world(L(u, v, w + 0.5))[0]
p.goals = {'inside the door': g(1.98, 1.2), 'before the table': g(3.2, 3.2), 'on the steps': g(6.7, 3.3, 0.44), 'at the bench': g(1.6, 6.3),
           'at the letters': g(9.6, 6.5), 'behind the table': g(5.4, 9.7), 'in the corner': g(1.6, 9.8), 'at the card store': g(8.6, 10.2),
           'at the bag': g(9.9, 2.8), 'at the chair': g(3.2, 1.7)}
EYES = [p.world(L(*q))[0] for q in ((1.98, 0.8, 1.6), (4.5, 2.6, 1.6), (6.7, 3.3, 2.05), (1.6, 4.2, 1.6), (1.6, 8.6, 1.6), (5.4, 9.8, 1.6),
                                    (9.4, 8.0, 1.6), (9.4, 3.4, 1.6), (8.8, 1.5, 1.6), (2.8, 10.0, 1.6))]

# ---- 12. The postman and the neighbour, with day plans for the add-on room-life.
h = life.Home(p)
PAVE = -0.055
for name, u, v, w in (('street', DOOR_U, -1.6, PAVE), ('inside', DOOR_U, 0.9, 0), ('front', 2.6, 1.55, 0), ('front left', 1.75, 2.9, 0),
                      ('left', 1.75, 6.34, 0), ('back left', 1.75, 9.4, 0), ('armchair', 1.2, 10.05, 0), ('beside bench', 1.5, 5.5, 0), ('back', 4.2, 9.6, 0),
                      ('at the chest', 5.9, 10.3, 0), ('back right', 9.2, 9.6, 0), ('right', 9.5, 6.4, 0), ('table front', 4.2, 1.2, 0),
                      ('before the chair', 3.2, 2.61, 0), ('before the step', 6.7, 2.35, 0), ('on the step', 6.7, 2.82, 0.22),
                      ('on top', 6.7, 3.3, 0.44)):
    h.point(name, *L(u, v, w))
h.link('street', 'inside', 'front', 'front left', 'left', 'back left', 'back', 'at the chest')
h.link('back left', 'armchair')
h.link('back', 'back right', 'right')
h.link('front', 'table front', 'before the step', 'on the step', 'on top')
h.link('front', 'before the chair')
h.link('left', 'beside bench')


def spot(name, point, at, look, action, w=0.0, up=0.0):
    h.spot(name, point, L(*at)[:2], (-look[1], look[0]), action, F + w, up=up)


spot('bench', 'beside bench', (1.06, 5.55), (-1, 0), 'wash')
spot('table', 'left', (1.95, 6.0), (1, 0), 'talk')
spot('armchair', 'armchair', (1.2, 10.85), (0, -1), 'lounge', up=-0.04)
spot('chest', 'at the chest', (5.9, 10.3), (0, 1), 'stand')
spot('letters', 'right', (9.75, 6.4), (1, 0), 'look')
spot('chair', 'before the chair', (4.0, 2.1), (0, 1), 'sit', up=0.08)
spot('steps', 'on top', (6.7, 3.3), (0, 1), 'look', w=0.44)
h.away_during('TWAR7', 'TAXIODD', 'CPRACE')     # their points are on the road before the shop
h.away(*L(18.5, -1.6, PAVE))
h.away(*L(-17.0, -1.6, PAVE))
h.person(15, 'man', {8: 'bench', 11: 'table', 12: 'armchair', 14: 'chest', 15: 'bench', 17: 'letters', 19: 'table', 20: 'out'})
h.person(10, 'woman', {10: 'chair', 12: 'out', 16: 'steps', 17: 'chair', 19: 'out'})

# ---- Views.
VIEWS = {   # name: eye (u, v, w), target, field of view
    'outside': ((2.6, -9.5, 2.0), (5.6, 0.0, 2.1), 70),
    'entry': ((1.9, 0.5, 1.75), (7.0, 7.5, 0.5), 85),
    'from_steps': ((6.0, 3.0, 2.15), (4.8, 7.0, 0.5), 80),
    'city': ((5.4, 2.4, 3.3), (5.4, 6.3, 0.6), 70),
    'towers': ((3.2, 3.4, 1.75), (5.6, 6.2, 0.75), 55),
    'hills': ((5.4, 5.2, 1.6), (5.2, 8.2, 0.75), 60),
    'pier': ((1.9, 4.6, 1.5), (3.6, 5.9, 0.7), 55),
    'figure': ((cu(FX) + 0.08, cv(FY) - 0.42, T + 0.30), (cu(FX), cv(FY), T + 0.03), 45),
    'bench': ((2.3, 4.4, 1.75), (0.2, 6.4, 0.8), 70),
    'letters': ((7.6, 4.4, 1.7), (10.8, 7.2, 1.5), 80),
    'bag': ((8.9, 3.3, 1.6), (10.8, 2.3, 1.45), 70),
    'chest': ((5.6, 9.0, 1.75), (5.4, 12.0, 0.9), 70),
    'torn': ((5.4, 10.2, 1.7), (5.4, 12.0, 1.9), 55),
    'corner': ((3.4, 8.9, 1.75), (0.9, 11.5, 0.7), 75),
    'store': ((7.0, 9.3, 1.75), (10.0, 11.6, 0.3), 75),
    'front_inside': ((6.6, 5.2, 2.4), (4.0, 0.0, 1.2), 85),
    'front_north': ((5.4, 3.0, 1.7), (9.8, 0.0, 0.9), 80),
    'door': ((3.6, 2.6, 1.6), (1.2, 0.0, 1.2), 70),
}
PEOPLE = (('bmost', (1.95, 6.0), (1, 0)), ('bfost', (6.7, 3.3), (0, 1)))


def shot(name, size=(1600, 1000), swings=None, people=True):
    eye, target, fov = VIEWS[name]
    things = p.things()
    if people:
        for model, uv, d in PEOPLE:
            w = 0.44 if model == 'bfost' else 0.0
            things = things + [film.person(model, p.world(L(*uv, w))[0], p.world(L(uv[0] + d[0], uv[1] + d[1], w + 1.0))[0])]
    if eye[1] < 0:
        things = things + [t for t in scene.ground([p.world(L(u, v))[0] for u in (0.5, 5.0, 10.0) for v in (-0.4, -2.0, -6.0)])
                          if t.name != p.building.name]
    return scene.picture(things, p.world(L(*eye))[0], p.world(L(*target))[0], size, fov, swings=swings,
                         textures={'ar_ccsigns': 1024, 'ar_ccletters': 1024, 'ar_ccmap': 1024, 'ar_ccblocks': 1024, None: 256})


def progress():
    out = Image.new('RGB', (1600, 900))
    for i, name in enumerate(('outside', 'entry', 'city', 'from_steps')):
        out.paste(shot(name, (800, 450)), (800 * (i % 2), 450 * (i // 2)))
    return out


def plan():
    z = p.building.position[2] + F
    eye = p.world(L(5.4, 6.0, 16.0))[0]
    return scene.picture(p.things(), eye, p.world(L(5.4, 6.001, 0.0))[0], (1400, 1500), 46, cut=z + 2.6, swings=p,
                         textures={'ar_ccmap': 1024, None: 256})


if __name__ == '__main__':
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name)
    if 'views' in sys.argv:
        os.makedirs(os.path.join(out, 'views'), exist_ok=True)
        for name in sys.argv[sys.argv.index('views') + 1:] or list(VIEWS):
            shot(name).save(os.path.join(out, 'views', '%s.png' % name))
    elif 'plan' in sys.argv:
        p.save()
        plan().save(os.path.join(out, 'plan.png'))
    elif 'progress' in sys.argv:
        p.save()
        progress().save(os.path.join(out, 'progress.png'))
    else:
        problems = p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
