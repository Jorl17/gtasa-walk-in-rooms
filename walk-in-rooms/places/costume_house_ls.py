"""Abernathy's costume house on the Walk of Fame in Vinewood, in the old shop `holbuild10_law` with the two striped awnings.
It has rented costumes to the film studios since the silent days.

One long hall, as high as both floors of the building. A gallery runs along the back and both ends, with a second row of clothes. The
rails are sorted by centuries, with painted signs. A sewing room is at the west end under the gallery.

The small story, for people who look: up on the east gallery a grey coat stands alone on a form. Its collar has four names: three
heroes of old pictures who wore it, and the owner's father, who wore it to his wedding. The order book says "not for hire".

In the frame of the building the front is at -y."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import dff
import life
import music
import scene
import stairs
from place import Place

p = Place('CostumeHouseLS', 'holbuild10_law', (1199, -1129), 100380)

# The floor is 30 cm above the pavement, because the land below the building rises to 4.63 below its origin at the back.
F, G, C = -4.62, -1.22, 3.20            # floor, floor of the gallery, ceiling
X0, X1, Y0, Y1 = -9.60, 10.75, -2.00, 6.30  # the inner faces of the walls
EDGE = 4.30                              # the front edge of the back gallery
WEST_EDGE, EAST_EDGE = -6.30, 7.40       # the edges of the two end galleries
SLAB = 0.20
UNDER = G - SLAB

# ---- 1. The building: cut out the painted shop windows, doors and upper windows.
BAY_W, BAY_E = (-5.91, -0.05), (1.16, 7.02)
BAY_TOP = -2.52
# Upper windows: (x0, x1, z0, z1). The tower windows are cut below the ceiling.
UPPER = [(-9.03, -6.49, 0.07, 3.10), (-5.05, -0.76, 0.55, 2.27), (2.02, 6.31, 0.65, 2.37), (7.59, 10.13, 0.17, 3.10)]
METAL_W, METAL_E = (-9.03, -6.49), (7.59, 10.13)
METAL_TOP = -2.45

building = p.building
CUTS = [((a, -2.62, -5.3), (b, -0.90, BAY_TOP)) for a, b in (BAY_W, BAY_E)] + \
       [((a, -2.27, -5.3), (b, -1.90, METAL_TOP)) for a, b in (METAL_W, METAL_E)] + \
       [((a, -2.26, z0), (b, -1.50, z1)) for a, b, z0, z1 in UPPER]
parts = list(building.parts)
for low, high in CUTS:
    parts = [cut.part(q, low, high) for q in parts]
solid = building.collision
solid = cut.collision(solid, (X0, Y0, F - 0.02), (X1, Y1, C + 0.04))
for low, high in CUTS[:4]:
    solid = cut.collision(solid, (low[0], -3.6, F - 0.02), (high[0], Y0 + 0.01, high[2]))
p.change_building(parts, solid)


# ---- 2. Textures of our own: a palette, the clothes, the signs.
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


PAL = {}
_colours = [
    ('wood', (122, 82, 50)), ('darkwood', (74, 48, 32)), ('lightwood', (176, 132, 84)), ('brass', (196, 160, 78)),
    ('steel', (132, 136, 142)), ('black', (30, 28, 28)), ('white', (232, 228, 216)), ('cream', (222, 206, 170)),
    ('red', (150, 38, 36)), ('crimson', (110, 24, 40)), ('blue', (48, 70, 128)), ('navy', (30, 40, 74)),
    ('green', (52, 98, 66)), ('olive', (108, 106, 62)), ('yellow', (214, 172, 58)), ('orange', (192, 108, 44)),
    ('brown', (112, 74, 46)), ('tan', (182, 148, 104)), ('grey', (116, 116, 120)), ('lightgrey', (178, 178, 180)),
    ('silver', (196, 202, 210)), ('skin', (206, 160, 126)), ('pink', (206, 128, 142)), ('purple', (96, 60, 116)),
    ('hairblond', (214, 180, 108)), ('hairred', (164, 80, 40)), ('hairblack', (40, 32, 30)), ('hairwhite', (214, 212, 208)),
    ('glassdark', (90, 104, 116)), ('mirror', (150, 176, 190)), ('glow', (255, 236, 184)), ('coat', (128, 130, 132))]
_sheet = Image.new('RGB', (128, 64))
for i, (name, colour) in enumerate(_colours):
    x, y = i % 8 * 16, i // 8 * 16
    ImageDraw.Draw(_sheet).rectangle((x, y, x + 15, y + 15), fill=colour)
    PAL[name] = ((x + 8) / 128, (y + 8) / 64)
p.texture('ar_chpal', _sheet, plain=True)

# The clothes: sixteen kinds on one sheet, 8 x 2 cells of 64 x 256. In each cell the left 44 px show the garment from the front,
# and the right 20 px the sleeve edge that one sees on a rail.
CELL = {}


def garment_sheet():
    im = Image.new('RGB', (512, 512), (60, 50, 44))
    d = ImageDraw.Draw(im)
    rng = random.Random(7)
    kinds = [
        # name, body, sleeve, trim, pattern
        ('toga', (226, 220, 204), (226, 220, 204), (150, 30, 40), 'drape'),
        ('legion', (150, 40, 34), (150, 40, 34), (192, 154, 70), 'armour'),
        ('doublet', (92, 36, 56), (150, 120, 70), (206, 170, 80), 'buttons'),
        ('cloak', (40, 56, 92), (40, 56, 92), (196, 190, 170), 'drape'),
        ('shirt', (150, 52, 40), (150, 52, 40), (228, 214, 180), 'plaid'),
        ('suede', (168, 122, 70), (168, 122, 70), (92, 60, 36), 'fringe'),
        ('vest', (60, 46, 36), (214, 204, 180), (190, 150, 70), 'buttons'),
        ('calico', (84, 118, 140), (84, 118, 140), (232, 226, 210), 'dots'),
        ('silver', (184, 190, 200), (184, 190, 200), (206, 84, 40), 'zip'),
        ('flight', (214, 118, 40), (214, 118, 40), (40, 40, 44), 'zip'),
        ('tail', (32, 30, 34), (32, 30, 34), (232, 228, 220), 'buttons'),
        ('flapper', (70, 130, 110), (70, 130, 110), (224, 196, 110), 'dots'),
        ('gown', (164, 46, 70), (164, 46, 70), (226, 190, 120), 'drape'),
        ('soldier', (98, 100, 66), (98, 100, 66), (188, 160, 90), 'buttons'),
        ('navyc', (38, 46, 80), (38, 46, 80), (200, 168, 80), 'buttons'),
        ('ermine', (108, 26, 34), (232, 226, 214), (232, 226, 214), 'ermine')]
    for n, (name, body, sleeve, trim, pattern) in enumerate(kinds):
        x, y = n % 8 * 64, n // 8 * 256
        CELL[name] = (x, y)
        d.rectangle((x, y, x + 63, y + 255), fill=(52, 42, 36))
        shade = lambda c, k: tuple(min(255, int(v * k)) for v in c)
        # front view
        d.polygon([(x + 1, y + 34), (x + 14, y + 14), (x + 30, y + 14), (x + 43, y + 34), (x + 43, y + 254), (x + 1, y + 254)], fill=body)
        for k in range(4, 44, 9):  # folds
            d.line((x + k, y + 60, x + k + rng.randint(-3, 3), y + 252), fill=shade(body, 0.72), width=2)
        d.rectangle((x + 1, y + 34, x + 9, y + 160), fill=shade(sleeve, 0.9))
        d.rectangle((x + 35, y + 34, x + 43, y + 160), fill=shade(sleeve, 0.9))
        d.polygon([(x + 17, y + 14), (x + 22, y + 34), (x + 27, y + 14)], fill=shade(trim, 0.9))
        if pattern == 'buttons':
            for k in range(46, 170, 22):
                d.ellipse((x + 19, y + k, x + 25, y + k + 6), fill=trim)
            d.rectangle((x + 1, y + 150, x + 43, y + 158), fill=shade(trim, 0.7))
        elif pattern == 'drape':
            d.line((x + 12, y + 16, x + 40, y + 140), fill=trim, width=6)
            d.rectangle((x + 1, y + 240, x + 43, y + 254), fill=trim)
        elif pattern == 'armour':
            for k in range(44, 130, 13):
                d.rectangle((x + 10, y + k, x + 34, y + k + 8), fill=(160, 150, 130))
            for k in range(2, 42, 7):
                d.rectangle((x + k, y + 150, x + k + 4, y + 200), fill=trim)
        elif pattern == 'plaid':
            for k in range(44, 250, 18):
                d.line((x + 1, y + k, x + 43, y + k), fill=trim, width=2)
            for k in range(8, 44, 11):
                d.line((x + k, y + 36, x + k, y + 252), fill=shade(trim, 0.8), width=1)
        elif pattern == 'fringe':
            for k in range(2, 43, 4):
                d.line((x + k, y + 90, x + k, y + 118), fill=trim, width=1)
                d.line((x + k, y + 224, x + k, y + 254), fill=trim, width=2)
        elif pattern == 'dots':
            for k in range(60):
                a, b = rng.randint(2, 40), rng.randint(60, 248)
                d.ellipse((x + a, y + b, x + a + 2, y + b + 2), fill=trim)
        elif pattern == 'zip':
            d.line((x + 22, y + 34, x + 22, y + 170), fill=trim, width=3)
            d.rectangle((x + 26, y + 60, x + 36, y + 72), fill=trim)
            d.rectangle((x + 1, y + 150, x + 43, y + 160), fill=shade(trim, 1.0))
        elif pattern == 'ermine':
            d.rectangle((x + 16, y + 30, x + 28, y + 254), fill=trim)
            for k in range(44, 250, 16):
                d.line((x + 22, y + k, x + 22, y + k + 6), fill=(30, 26, 26), width=2)
        # sleeve edge: shoulder, sleeve with a cuff, then the skirt of the garment
        e = x + 44
        d.rectangle((e, y, e + 19, y + 255), fill=shade(body, 0.8))
        d.rectangle((e + 3, y + 8, e + 16, y + 164), fill=sleeve)
        d.line((e + 3, y + 8, e + 3, y + 164), fill=shade(sleeve, 0.6), width=2)
        d.rectangle((e + 3, y + 154, e + 16, y + 165), fill=trim)
        d.line((e + 10, y + 170, e + 10, y + 255), fill=shade(body, 0.6), width=2)
        d.rectangle((e, y + 246, e + 19, y + 255), fill=shade(trim, 0.85))
    return im


p.texture('ar_chclothes', garment_sheet(), plain=True)

# The signs and papers, on one sheet of 1024 x 1024.
SIGN = {}
_signs = Image.new('RGB', (1024, 1024), (40, 32, 28))


def panel(name, box, ground, lines, border=None, angle=0):
    """lines: (text, size, font, colour). The text is centred and shrunk until it fits."""
    x0, y0, x1, y1 = box
    im = Image.new('RGB', (x1 - x0, y1 - y0), ground)
    d = ImageDraw.Draw(im)
    w, h = im.size
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=4)
    sized = []
    for text, size, face, colour in lines:
        f = font(size, face)
        while d.textlength(text, font=f) > w * 0.9:
            size -= 2
            f = font(size, face)
        sized.append((text, f, size, colour))
    total = sum(s * 1.25 for _, _, s, _ in sized)
    y = (h - total) / 2
    for text, f, size, colour in sized:
        d.text(((w - d.textlength(text, font=f)) / 2, y), text, font=f, fill=colour)
        y += size * 1.25
    _signs.paste(im, (x0, y0))
    SIGN[name] = box


OLD, GOLD, INK = (222, 204, 160), (232, 190, 90), (44, 34, 30)
ERAS = [('rome', 'ROME', (112, 34, 32)), ('1492', '1492', (36, 62, 100)), ('cowboys', 'COWBOYS', (120, 76, 36)), ('space', 'SPACE', (38, 40, 60)),
        ('pirates', 'PIRATES', (34, 56, 50)), ('twenties', 'THE 1920s', (78, 44, 84)), ('army', 'ARMY & NAVY', (78, 84, 50)), ('kings', 'KINGS & QUEENS', (96, 26, 44))]
for i, (name, text, ground) in enumerate(ERAS):
    panel(name, (i % 2 * 384, i // 2 * 96, i % 2 * 384 + 384, i // 2 * 96 + 96), ground, [(text, 62, 'georgiab', OLD)], border=GOLD)
panel('front', (0, 384, 1024, 512), (36, 62, 52), [('ABERNATHY COSTUME CO.', 70, 'georgiab', GOLD), ('PERIOD WARDROBE FOR MOTION PICTURES  -  SINCE 1919', 26, 'georgia', OLD)], border=GOLD)
panel('book', (0, 512, 384, 800), (228, 220, 196),
      [('ORDER BOOK   1992', 26, 'georgiab', INK), ('Vinewood Pix: 14 togas, Fri.', 22, 'segoepr', (30, 40, 110)), ('Solarin pilot: 2 silver suits', 22, 'segoepr', (30, 40, 110)),
       ('Ballad of Red Gulch: 9 hats', 22, 'segoepr', (30, 40, 110)), ('1 horse (left side)', 22, 'segoepr', (30, 40, 110)), ('Grey coat: NOT FOR HIRE', 24, 'segoepr', (150, 30, 30))])
panel('stains', (384, 512, 704, 800), (232, 228, 214),
      [('CAME BACK WITH', 30, 'arialbd', INK), ('toga  - grape juice', 24, 'segoepr', INK), ('vest  - axle grease', 24, 'segoepr', INK), ('gown  - candle wax', 24, 'segoepr', INK),
       ('cuirass - mustard', 24, 'segoepr', INK), ('tail coat - stage blood', 24, 'segoepr', INK), ('silver suit - do not ask', 24, 'segoepr', INK)])
panel('coat', (704, 512, 1024, 800), (234, 226, 198),
      [('GREY FROCK COAT', 26, 'arialbd', INK), ('R. Doyle   1924', 34, 'Inkfree', (30, 40, 110)), ('V. Harlan  1936', 34, 'Inkfree', (40, 90, 60)),
       ('Cole Reyes 1951', 34, 'Inkfree', (120, 40, 40)), ('E. Abernathy', 36, 'Inkfree', (25, 25, 25)), ('my wedding, 1947', 28, 'Inkfree', (25, 25, 25))])
panel('horse', (0, 800, 320, 928), (224, 208, 160), [('HORSE, LEFT SIDE', 34, 'arialbd', INK), ('$40 a day', 28, 'segoepr', INK), ('right side on request', 26, 'segoepr', (150, 30, 30))])
panel('rules', (320, 800, 640, 992), (232, 228, 214),
      [('HIRE TERMS', 30, 'arialbd', INK), ('By the day or by the week', 20, 'arial', INK), ('Deposit on all leather', 20, 'arial', INK), ('Do not wash anything', 20, 'arial', INK),
       ('Hats go back in their box', 20, 'arial', INK)], border=INK)
panel('call', (640, 800, 896, 992), (240, 236, 224), [('CALL SHEET', 30, 'arialbd', INK), ('Stage 2  -  7.00', 22, 'courbd', INK), ('"Sheriff no. 2"', 22, 'courbd', INK),
                                                   ('bring own boots', 22, 'courbd', INK)])
panel('tags', (896, 800, 1024, 864), (226, 210, 170), [('6  7  8  9', 30, 'arialbd', INK)], border=INK)
panel('tags2', (896, 864, 1024, 928), (226, 210, 170), [('10 11 12 13', 26, 'arialbd', INK)], border=INK)
panel('returns', (0, 928, 320, 1024), (36, 62, 52), [('RETURNS', 48, 'georgiab', GOLD)], border=GOLD)
p.texture('ar_chsigns', _signs)

# Textures of the game, under names of our own.
WALL, FLOORTEX, WOODTEX, STONE, STEELDOOR = 'ar_chwall', 'ar_chfloor', 'ar_chwood', 'ar_chstone', 'ar_chsteel'
p.texture(WALL, like=('contachou1_lae2', 'brick'))
_grain = np.random.default_rng(3).integers(-3, 4, (32, 32))
PLASTER = p.texture('ar_chplaster', Image.fromarray((236 + _grain).astype(np.uint8)).resize((256, 256), Image.BILINEAR).convert('RGB'), plain=True)
p.texture(FLOORTEX, like=('contachou1_lae2', 'mp_diner_woodwall'))
p.texture(WOODTEX, like=('contachou1_lae2', 'cj_wood1'))
p.texture(STONE, like=(building.archive, 'lasjmflood1'))
p.texture(STEELDOOR, like=(building.archive, 'alleydoor2'))

GLASS = 'glass'


# ---- 3. A model made of flat faces.
class Mesh:
    def __init__(self, closed=True):
        self.closed = closed               # rods and turned things get lids, so that nobody looks into them
        self.faces = {}                    # texture -> [(points, normal, uvs, colour)]
        self.solid = col.Collision('new', 0)

    def face(self, points, uvs, texture, colour=(255, 255, 255), glow=False, toward=None):
        """points in a ring, counter-clockwise for the viewer. toward: a direction of the viewer, which sets the order."""
        q = np.asarray(points, float)
        n = sum(np.cross(q[i], q[(i + 1) % len(q)]) for i in range(len(q)))
        length = np.linalg.norm(n)
        if length < 1e-9:
            return
        n = n / length
        uvs = list(uvs)
        if toward is not None and n @ np.asarray(toward, float) < 0:
            q, n, uvs = q[::-1], -n, uvs[::-1]
        shade = 1.0 if n[2] > 0.6 else 0.62 if n[2] < -0.6 else 0.9 if abs(n[1]) > 0.7 else 0.78
        day = np.clip(np.asarray(colour, float) * shade * (1.0 if glow else 0.74), 0, 255)
        night = np.clip(np.asarray(colour, float) * shade * (1.0 if glow else 0.52) * (1.0 if glow else np.array([1.04, 0.98, 0.88])), 0, 255)
        self.faces.setdefault(texture, []).append((q, n, uvs, day, night))

    def quad(self, pts, texture, uvs=None, toward=None, colour=(255, 255, 255), glow=False, tile=1.0):
        q = np.asarray(pts, float)
        if uvs is None:
            n = np.cross(q[1] - q[0], q[2] - q[0])
            axis = int(np.argmax(np.abs(n)))
            a, b = [i for i in range(3) if i != axis]
            uvs = [(v[a] / tile, -v[b] / tile) for v in q]
        self.face(q, uvs, texture, colour, glow, toward)

    def sign(self, name, centre, facing, width, height, lean=0.0):
        """A sign or a paper, upright, or flat with facing (0, 0, 1): then its top is towards +y turned by `lean` degrees."""
        c, n = np.asarray(centre, float), np.asarray(facing, float)
        if abs(n[2]) > 0.9:
            a = math.radians(lean)
            right, up = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
        else:
            n = n / np.linalg.norm(n)
            right = np.cross((0, 0, 1), n)
            right /= np.linalg.norm(right)
            up = np.cross(n, right)
        x0, y0, x1, y1 = SIGN[name]
        u0, v0, u1, v1 = x0 / 1024, y0 / 1024, x1 / 1024, y1 / 1024
        r, u = right * width / 2, up * height / 2
        self.face([c - r - u, c + r - u, c + r + u, c - r + u], [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], 'ar_chsigns', toward=n)

    def box(self, low, high, paint='wood', solid=False, skip='', tile=1.0, tint=(255, 255, 255), glow=False):
        """paint: a colour of the palette, or a texture. skip: letters of 'xXyYzZ'."""
        texture = paint if paint.startswith('ar_') else 'ar_chpal'
        for i, letter in enumerate('xXyYzZ'):
            if letter in skip:
                continue
            axis, side = divmod(i, 2)
            a, b = [k for k in range(3) if k != axis]
            c = np.tile(np.array(low, float), (4, 1))
            c[:, axis] = (low, high)[side][axis]
            c[:, a] = [low[a], high[a], high[a], low[a]]
            c[:, b] = [low[b], low[b], high[b], high[b]]
            n = np.zeros(3)
            n[axis] = 2 * side - 1
            uvs = None if paint.startswith('ar_') else [PAL[paint]] * 4
            self.quad(c, texture, uvs, toward=n, colour=tint, glow=glow, tile=tile)
        if solid:
            self.block(low, high)

    def block(self, low, high):
        self.solid.boxes.append((*map(float, low), *map(float, high), 0, 0, 187, 0))

    def flat(self, points, paint, toward, glow=False, tint=(255, 255, 255)):
        self.face(points, [PAL[paint]] * len(points), 'ar_chpal', tint, glow, toward)

    def lathe(self, at, profile, paint, sides=8, squash=1.0, turn=0.0, glow=False):
        """A round thing. profile: (radius, height) from the bottom up. squash: depth as a share of width."""
        at = np.asarray(at, float)
        a = np.arange(sides + 1) * 2 * math.pi / sides + math.pi / sides
        ca, sa = math.cos(turn), math.sin(turn)
        ring = lambda r, z, k: at + (r * math.cos(a[k]) * ca - r * squash * math.sin(a[k]) * sa,
                                     r * math.cos(a[k]) * sa + r * squash * math.sin(a[k]) * ca, z)
        for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
            for k in range(sides):
                pts = [ring(r0, z0, k), ring(r0, z0, k + 1), ring(r1, z1, k + 1), ring(r1, z1, k)]
                mid = sum(pts) / 4
                out = mid - (at + (0, 0, mid[2] - at[2]))
                if abs(z1 - z0) < 1e-6:
                    out = np.array((0, 0, 1.0 if r1 < r0 else -1.0))
                pts = [q for i, q in enumerate(pts) if np.linalg.norm(q - pts[i - 1]) > 1e-5]
                if len(pts) > 2:
                    self.flat(pts, paint, out, glow)
        # A lid and a bottom, so that nobody looks into the body. One that is close above the floor needs no bottom.
        for (r, z), up in ((profile[0], -1), (profile[-1], 1)):
            if self.closed and r > 0.045 and (up > 0 or at[2] + z > F + 0.15):
                self.flat([ring(r, z, k) for k in range(sides)], paint, (0, 0, up), glow)

    def rod(self, start, end, radius, paint, sides=5, end_radius=None, caps=True):
        a, b = np.asarray(start, float), np.asarray(end, float)
        axis = (b - a) / np.linalg.norm(b - a)
        x = np.cross(axis, (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0))
        x /= np.linalg.norm(x)
        y = np.cross(axis, x)
        ring = [x * math.cos(k) + y * math.sin(k) for k in np.arange(sides + 1) * 2 * math.pi / sides]
        far = radius if end_radius is None else end_radius
        for u, v in zip(ring, ring[1:]):
            self.flat([a + u * radius, a + v * radius, b + v * far, b + u * far], paint, u + v)
        # Both ends are closed, but not thin ones such as hangers, and not an end that stands on the floor.
        for centre, r, out in ((a, radius, -axis), (b, far, axis)):
            if caps and self.closed and r > 0.045 and (out[2] > -0.9 or centre[2] > F + 0.15):
                self.flat([centre + u * r for u in ring[:-1]], paint, out)

    def part(self):
        v, t, mat, uv, normal, day, night, materials = [], [], [], [], [], [], [], []
        for texture, group in self.faces.items():
            m = len(materials)
            materials.append(dff.material('', (170, 196, 200, 46)) if texture == GLASS else dff.material(texture))
            for q, n, uvs, d, e in group:
                base = len(v)
                v += list(q)
                uv += uvs
                normal += [n] * len(q)
                day += [(*d, 255)] * len(q)
                night += [(*e, 255)] * len(q)
                for k in range(1, len(q) - 1):
                    t.append((base, base + k, base + k + 1))
                    mat.append(m)
        return dff.Part(np.array(v), t, np.array(mat), materials, np.array(uv), np.array(normal), np.array(day, np.uint8), np.array(night, np.uint8))

    def make(self, name, glass=False, outside=False):
        part = self.part()
        thing = (p.wall_sign if outside else p.make)([part], (0, 0, 0), name=name) if outside else p.make([part], (0, 0, 0), self.solid, name=name)
        if glass:
            thing.flags = 0x200004
        return thing


shell, clothes, props, small, panes = Mesh(), Mesh(), Mesh(), Mesh(closed=False), Mesh()      # small things sit on shelves
plinth = Mesh()       # the foot of the shop fronts, in the pavement: it becomes a part of the building


# ---- 4. The room: floor, walls, ceiling, gallery, stair.
BRICK_TILE = 0.65          # metres that one picture of the bricks covers: a brick is then about 16 x 8 cm
PAINT, PAINT_TILE = (226, 220, 200), 2.4    # the plaster of the sewing room


def wall_y(m, y, x_from, x_to, z_from, z_to, facing, holes, texture=WALL, tint=(238, 214, 190), tile=BRICK_TILE):
    """A wall along x with holes (x0, x1, z0, z1)."""
    xs = sorted({x_from, x_to} | {min(max(h[i], x_from), x_to) for h in holes for i in (0, 1)})
    zs = sorted({z_from, z_to} | {min(max(h[i], z_from), z_to) for h in holes for i in (2, 3)})
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            if not any(h[0] <= (a + b) / 2 <= h[1] and h[2] <= (c + d) / 2 <= h[3] for h in holes):
                m.quad([(a, y, c), (b, y, c), (b, y, d), (a, y, d)], texture, toward=(0, facing, 0), colour=tint, tile=tile)
                m.solid.add_faces(np.array([(a, y, c), (b, y, c), (b, y, d), (a, y, d)], float), np.array([(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)]), 4)


DADO, DADO_TINT = 1.0, (112, 150, 118)
HOLES = [(a, b, F - 1, BAY_TOP) for a, b in (BAY_W, BAY_E)] + [(a, b, F - 1, METAL_TOP) for a, b in (METAL_W, METAL_E)] + UPPER
# The front and back walls: brick with a painted green dado in the hall and on the gallery, plain plaster in the sewing room.
SEWING = (X0 - 1, WEST_EDGE, F - 1, UNDER)
for y, facing, holes in ((Y0, 1, HOLES), (Y1, -1, [])):
    wall_y(shell, y, X0, X1, F, F + DADO, facing, holes + [SEWING], tint=DADO_TINT)
    wall_y(shell, y, X0, X1, F + DADO, C, facing, holes + [SEWING])
    wall_y(shell, y, X0, WEST_EDGE, F, UNDER, facing, holes, texture=PLASTER, tint=PAINT, tile=PAINT_TILE)
# The end walls. All of the west one below the gallery belongs to the sewing room.
for x, facing, z0, z1, texture, tint, tile in (
        (X0, 1, F, UNDER, PLASTER, PAINT, PAINT_TILE), (X0, 1, UNDER, C, WALL, (238, 214, 190), BRICK_TILE),
        (X1, -1, F, F + DADO, WALL, DADO_TINT, BRICK_TILE), (X1, -1, F + DADO, C, WALL, (238, 214, 190), BRICK_TILE)):
    pts = [(x, Y0, z0), (x, Y1, z0), (x, Y1, z1), (x, Y0, z1)]
    shell.quad(pts, texture, toward=(facing, 0, 0), colour=tint, tile=tile)
    shell.solid.add_faces(np.array(pts, float), np.array([(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)]), 4)
# Floor and ceiling.
# The lawn of the map comes up to 1.1 cm above F at the back wall, so the last part of the floor rises 2 cm to cover it.
RISE_Y = 5.6
shell.quad([(X0, Y0, F), (X1, Y0, F), (X1, RISE_Y, F), (X0, RISE_Y, F)], FLOORTEX, toward=(0, 0, 1), colour=(222, 196, 164), tile=1.8)
shell.quad([(X0, RISE_Y, F), (X1, RISE_Y, F), (X1, Y1, F + 0.02), (X0, Y1, F + 0.02)], FLOORTEX, toward=(0, 0, 1), colour=(222, 196, 164), tile=1.8)
shell.solid.add_faces(np.array([(X0, Y0, F), (X1, Y0, F), (X1, Y1, F), (X0, Y1, F)], float), np.array([(0, 1, 2), (0, 2, 3)])[:, ::-1], 4)
shell.quad([(X0, Y0, C), (X1, Y0, C), (X1, Y1, C), (X0, Y1, C)], WOODTEX, toward=(0, 0, -1), colour=(150, 130, 112), tile=2.6)
for x in (-6.4, -3.0, 0.4, 3.8, 7.2):  # roof beams
    shell.box((x - 0.11, Y0, C - 0.28), (x + 0.11, Y1, C), 'darkwood', skip='Z')


# The reveals of the openings, between our wall and the wall of the building.
def reveal(x0, x1, z0, z1, outer, sill=True, left=None):
    """left: where the left side begins, if the building has its own face before that."""
    x0, x1, z0, z1 = x0 - 0.02, x1 + 0.02, z0 - 0.02 if sill else z0, z1 + 0.02  # just behind the faces that the building has there
    near = outer if left is None else left
    for pts, n in (([(x0, near, z0), (x0, Y0, z0), (x0, Y0, z1), (x0, near, z1)], (1, 0, 0)),
                   ([(x1, outer, z0), (x1, Y0, z0), (x1, Y0, z1), (x1, outer, z1)], (-1, 0, 0)),
                   ([(x0, outer, z1), (x1, outer, z1), (x1, Y0, z1), (x0, Y0, z1)], (0, 0, -1))):
        shell.quad(pts, STONE, toward=n, colour=(130, 128, 122))
    if sill:
        shell.quad([(x0, outer, z0), (x1, outer, z0), (x1, Y0, z0), (x0, Y0, z0)], WOODTEX, toward=(0, 0, 1))


# Upper windows: real glass with dark frames.
for x0, x1, z0, z1 in UPPER:
    y = -2.05
    reveal(x0, x1, z0, z1, -2.29, left=-2.17 if x0 == 2.02 else None)
    panes.quad([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], GLASS, [(0, 0)] * 4, toward=(0, -1, 0))
    for x in (x0 + 0.03, *np.linspace(x0, x1, max(2, round((x1 - x0) / 0.85)) + 1)[1:-1], x1 - 0.03):
        shell.box((x - 0.03, y - 0.04, z0), (x + 0.03, y + 0.04, z1), 'darkwood')
    for z in (z0 + 0.03, z0 + (z1 - z0) * 0.68, z1 - 0.03):
        shell.box((x0, y - 0.035, z - 0.03), (x1, y + 0.035, z + 0.03), 'darkwood')
    shell.solid.add_faces(np.array([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], float), np.array([(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)]), 4)

# The two shop fronts: a window on each side of a recessed door, angled like the painted ones.
front_sign = Mesh()       # what stands outside the wall of the building
PLINTH = F - 0.22         # below this a wall is in the pavement
SILL = F + 0.44
STEP_Z = F - 0.15
BAYS = [  # (x0, x1, front y, door y, corners of the recess at the front, at the door, door x)
    (BAY_W[0], BAY_W[1], -2.30, -1.30, (-4.45, -1.50), (-3.62, -2.38), -3.00),
    (BAY_E[0], BAY_E[1], -2.46, -1.45, (2.62, 5.57), (3.47, 4.68), 4.07)]
DOOR_TOP = F + 2.07


def pane(a, b, z0, z1, frame=True):
    """A pane of glass from the point a to b in the plan, with a slim frame."""
    a, b = np.array((*a, 0.0)), np.array((*b, 0.0))
    at = lambda q, z: (q[0], q[1], z)
    along = (b - a) / np.linalg.norm(b - a)
    n = np.array((along[1], -along[0], 0))
    pts = [at(a, z0), at(b, z0), at(b, z1), at(a, z1)]
    panes.quad(pts, GLASS, [(0, 0)] * 4, toward=n)
    shell.solid.add_faces(np.array(pts, float), np.array([(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)]), 4)
    if frame:
        for q in (a + along * 0.02, b - along * 0.02):
            shell.rod(at(q, z0), at(q, z1), 0.028, 'darkwood', sides=4)
        for z in (z0 + 0.02, z1 - 0.02):
            shell.rod(at(a, z), at(b, z), 0.028, 'darkwood', sides=4)


for x0, x1, front, back, (fl, fr), (dl, dr), door_x in BAYS:
    for a, b in (((x0, front), (fl, front)), ((fl, front), (dl, back)), ((dr, back), (fr, front)), ((fr, front), (x1, front))):
        pane(a, b, SILL, BAY_TOP)
        # the low wall under the window
        a3, b3 = np.array((*a, 0.0)), np.array((*b, 0.0))
        n = np.array(((b3 - a3)[1], -(b3 - a3)[0], 0))
        pts = [(*a, F - 0.36), (*b, F - 0.36), (*b, SILL), (*a, SILL)]
        shell.quad([(*a, PLINTH), (*b, PLINTH), (*b, SILL), (*a, SILL)], STONE, toward=n, colour=(128, 126, 120))
        plinth.quad([(*a, F - 0.36), (*b, F - 0.36), (*b, PLINTH), (*a, PLINTH)], 'lasjmflood1', toward=n, colour=(128, 126, 120))
        shell.quad([(*a, F), (*b, F), (*b, SILL), (*a, SILL)], WOODTEX, toward=-n)
        shell.solid.add_faces(np.array(pts, float), np.array([(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)]), 4)
        for q in (a, b):  # a corner post, so no slit shows between two low walls
            front_sign.rod((*q, F - 0.3), (*q, SILL), 0.03, 'darkwood', sides=4)
    # the display platforms behind the glass
    for poly in ([(x0, front), (fl, front), (dl, back), (x0, back)], [(dr, back), (fr, front), (x1, front), (x1, back)]):
        top = [(x, y, SILL) for x, y in poly]
        shell.quad(top, WOODTEX, toward=(0, 0, 1), colour=(170, 60, 60))
        shell.solid.add_faces(np.array(top, float), np.array([(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)]), 4)
    for a, b in ((x0, dl), (dr, x1)):  # the back edge of a platform, towards the hall
        shell.quad([(a, back, F), (b, back, F), (b, back, SILL), (a, back, SILL)], WOODTEX, toward=(0, 1, 0))
        shell.solid.add_faces(np.array([(a, back, F), (b, back, F), (b, back, SILL), (a, back, SILL)], float), np.array([(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)]), 4)
    # the sides of the bay from the platform to the top, and the soffit
    shell.quad([(x0, front, SILL), (x0, back, SILL), (x0, back, BAY_TOP), (x0, front, BAY_TOP)], STONE, toward=(1, 0, 0))
    shell.quad([(x1, front, SILL), (x1, back, SILL), (x1, back, BAY_TOP), (x1, front, BAY_TOP)], STONE, toward=(-1, 0, 0))
    if back < Y0:
        shell.quad([(x0, back, F), (x1, back, F), (x1, Y0, F), (x0, Y0, F)], FLOORTEX, toward=(0, 0, 1))
    top = [(x0, front, BAY_TOP), (x1, front, BAY_TOP), (x1, back, BAY_TOP), (x0, back, BAY_TOP)]
    shell.quad(top, STONE, toward=(0, 0, -1))
    # the bay reaches into the room, so it also needs its sides and its top from there
    for x, f in ((x0, -1), (x1, 1)):
        pts = [(x, Y0, SILL), (x, back, SILL), (x, back, BAY_TOP), (x, Y0, BAY_TOP)]
        shell.quad(pts, WOODTEX, toward=(f, 0, 0))
        shell.quad([(x, Y0, F), (x, back, F), (x, back, SILL), (x, Y0, SILL)], WOODTEX, toward=(f, 0, 0))
        shell.solid.add_faces(np.array(pts, float), np.array([(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)]), 4)
    lid = BAY_TOP + 0.11   # a shelf over the bay: it covers what is left of the old awning inside the wall
    shell.quad([(x0, Y0, lid), (x1, Y0, lid), (x1, back, lid), (x0, back, lid)], WOODTEX, toward=(0, 0, 1))
    shell.quad([(x0, back, BAY_TOP - 0.1), (x1, back, BAY_TOP - 0.1), (x1, back, lid), (x0, back, lid)], WOODTEX, toward=(0, 1, 0))
    for x, f in ((x0, -1), (x1, 1)):
        shell.quad([(x, Y0, BAY_TOP), (x, back, BAY_TOP), (x, back, lid), (x, Y0, lid)], WOODTEX, toward=(f, 0, 0))
    # the recess of the door: a step up from the pavement
    for z, poly in ((STEP_Z, [(fl, front), (fr, front), (dr, back), (dl, back)]),):
        shell.quad([(x, y, z) for x, y in poly], STONE, toward=(0, 0, 1), colour=(122, 120, 114))
        shell.solid.add_faces(np.array([(x, y, z) for x, y in poly], float), np.array([(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)]), 4)
    plinth.quad([(fl, front, F - 0.36), (fr, front, F - 0.36), (fr, front, STEP_Z), (fl, front, STEP_Z)], 'lasjmflood1', toward=(0, -1, 0), colour=(120, 118, 112))
    shell.quad([(dl, back, STEP_Z), (dr, back, STEP_Z), (dr, back, F), (dl, back, F)], STONE, toward=(0, -1, 0))
    # the floor of the room runs up to the door
    shell.quad([(dl, back, F), (dr, back, F), (dr, back + 0.02, F), (dl, back + 0.02, F)], WOODTEX, toward=(0, 0, 1))
    # the door frame: two side strips and a strip above
    for a, b in ((dl, door_x - 0.445), (door_x + 0.445, dr)):
        if b - a > 0.005:
            shell.box((a, back - 0.04, F), (b, back + 0.04, BAY_TOP), 'darkwood', solid=True, skip='z')
    shell.box((door_x - 0.445, back - 0.04, DOOR_TOP), (door_x + 0.445, back + 0.04, BAY_TOP), 'darkwood', solid=True)

p.door('shop_narrow', (BAYS[0][6] - 0.475, BAYS[0][3], F))
p.door('shop_narrow', (BAYS[1][6] - 0.475, BAYS[1][3], F))

# The two side doors of steel: one leaf opens, the rest of the painted double door stays as a fixed leaf.
METAL_Y = -2.12
for (x0, x1), dx in ((METAL_W, -7.25), (METAL_E, 8.75)):
    reveal(x0, x1, F, METAL_TOP, -2.30, sill=False)
    x0, x1 = x0 - 0.02, x1 + 0.02  # as wide as the reveal
    shell.quad([(x0, METAL_Y, F), (x1, METAL_Y, F), (x1, Y0, F), (x0, Y0, F)], WOODTEX, toward=(0, 0, 1))
    top = F + 2.07
    plinth.quad([(x0, METAL_Y, F - 0.36), (x1, METAL_Y, F - 0.36), (x1, METAL_Y, PLINTH), (x0, METAL_Y, PLINTH)], 'lasjmflood1', toward=(0, -1, 0), colour=(120, 118, 112))
    for a, b, z0 in ((x0, dx - 0.42, PLINTH), (dx + 0.42, x1, PLINTH), (dx - 0.42, dx + 0.42, top)):
        if b - a > 0.005:
            u = lambda x: 0.02 + 0.45 * (x - x0) / (x1 - x0)
            pts = [(a, METAL_Y, z0), (b, METAL_Y, z0), (b, METAL_Y, METAL_TOP + 0.02), (a, METAL_Y, METAL_TOP + 0.02)]
            shell.quad(pts, STEELDOOR, [(u(a), 1), (u(b), 1), (u(b), 0), (u(a), 0)], toward=(0, -1, 0), colour=(128, 134, 130))
            shell.quad(pts, STEELDOOR, [(u(a), 1), (u(b), 1), (u(b), 0), (u(a), 0)], toward=(0, 1, 0), colour=(190, 194, 190))
            shell.solid.add_faces(np.array(pts, float), np.array([(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)]), 4)
    # a step before the door, outside
    front_sign.box((dx - 0.6, -2.62, F - 0.36), (dx + 0.6, METAL_Y, STEP_Z), STONE, skip='Yz', tint=(122, 120, 114))
    shell.block((dx - 0.6, -2.62, F - 0.36), (dx + 0.6, METAL_Y, STEP_Z))
    # the fixed leaves: frames and kick plates, so they read as doors and not as a green wall
    for a, b in ((x0 + 0.04, dx - 0.50), (dx + 0.50, x1 - 0.04)):
        if b - a < 0.2:
            continue
        y = METAL_Y - 0.012
        for u0, u1, z0, z1 in ((a, a + 0.05, F, F + 2.12), (b - 0.05, b, F, F + 2.12), (a, b, F + 2.07, F + 2.12), (a, b, F + 0.02, F + 0.28)):
            front_sign.flat([(u0, y, z0), (u1, y, z0), (u1, y, z1), (u0, y, z1)], 'black', (0, -1, 0), tint=(200, 200, 200))
    p.door('push', (dx - 0.475, METAL_Y, F))


p.change_building(p.building.parts + [plinth.part()], p.building.collision)

# The gallery.
def slab(x0, y0, x1, y1):
    shell.quad([(x0, y0, G), (x1, y0, G), (x1, y1, G), (x0, y1, G)], FLOORTEX, toward=(0, 0, 1), colour=(206, 172, 134), tile=2.0)
    shell.quad([(x0, y0, UNDER), (x1, y0, UNDER), (x1, y1, UNDER), (x0, y1, UNDER)], WOODTEX, toward=(0, 0, -1), colour=(190, 170, 150), tile=1.6)
    shell.block((x0, y0, UNDER), (x1, y1, G))


slab(X0, EDGE, X1, Y1)
slab(X0, Y0, WEST_EDGE, EDGE)
slab(EAST_EDGE, Y0, X1, EDGE)
for a, b, y in ((WEST_EDGE, EAST_EDGE, EDGE),):
    shell.quad([(a, y, UNDER), (b, y, UNDER), (b, y, G), (a, y, G)], WOODTEX, toward=(0, -1, 0))
for x, facing in ((WEST_EDGE, 1), (EAST_EDGE, -1)):
    shell.quad([(x, Y0, UNDER), (x, EDGE, UNDER), (x, EDGE, G), (x, Y0, G)], WOODTEX, toward=(facing, 0, 0))
# Posts under the edges.
for x, y in ((-2.35, EDGE + 0.06), (1.6, EDGE + 0.06), (4.9, EDGE + 0.06), (EAST_EDGE + 0.06, 1.2), (EAST_EDGE + 0.06, EDGE + 0.06)):
    props.box((x - 0.06, y - 0.06, F), (x + 0.06, y + 0.06, UNDER), 'darkwood', solid=True, skip='zZ')


def railing(a, b):
    """A rail of wood along the edge of the gallery, from a to b in the plan."""
    a, b = np.array(a, float), np.array(b, float)
    length = np.linalg.norm(b - a)
    for k in np.linspace(0, 1, max(2, int(length / 0.42)) + 1):
        x, y = a + (b - a) * k
        props.box((x - 0.022, y - 0.022, G), (x + 0.022, y + 0.022, G + 0.98), 'wood', skip='zZ')
    low, high = np.minimum(a, b) - 0.045, np.maximum(a, b) + 0.045
    props.box((low[0], low[1], G + 0.96), (high[0], high[1], G + 1.03), 'darkwood')
    props.block((low[0], low[1], G), (high[0], high[1], G + 1.05))


STAIR_X0, STAIR_X1 = -6.20, -5.10
railing((STAIR_X1 + 0.04, EDGE + 0.05), (EAST_EDGE, EDGE + 0.05))
railing((WEST_EDGE - 0.05, Y0 + 0.05), (WEST_EDGE - 0.05, EDGE + 0.04))
railing((EAST_EDGE + 0.05, Y0 + 0.05), (EAST_EDGE + 0.05, EDGE))

# The stair, against the partition of the sewing room.
FOOT, STEPS = -0.45, 19
RISE, GOING = (G - F) / STEPS, (EDGE - FOOT) / STEPS
for i in range(STEPS):
    y0, y1, z = FOOT + i * GOING, FOOT + (i + 1) * GOING, F + (i + 1) * RISE
    shell.box((STAIR_X0, y0, z - RISE - 0.06), (STAIR_X1, y1 + 0.02, z), WOODTEX, skip='')
    shell.block((STAIR_X0, y0, max(F, z - RISE - 0.12)), (STAIR_X1, y1 + 0.02, z))
# the side boards under the steps
for x, facing in ((STAIR_X1 + 0.005, 1), (STAIR_X0 - 0.003, -1)):
    pts = [(x, FOOT, F), (x, FOOT + 0.34, F), (x, EDGE, G - 0.30), (x, EDGE, G), (x, FOOT, F + RISE)]
    shell.quad(pts, WOODTEX, toward=(facing, 0, 0), colour=(150, 120, 96))
    shell.quad(pts, WOODTEX, toward=(-facing, 0, 0), colour=(120, 96, 78))
# its handrail, on the open side
for i in range(0, STEPS, 3):
    y, z = FOOT + (i + 0.5) * GOING, F + (i + 1) * RISE
    props.box((STAIR_X1 - 0.05, y - 0.025, z), (STAIR_X1, y + 0.025, z + 0.95), 'wood', skip='zZ')
props.rod((STAIR_X1 - 0.025, FOOT, F + 1.1), (STAIR_X1 - 0.025, EDGE, G + 1.0), 0.04, 'darkwood', sides=4)
for i in range(STEPS):
    y0, z = FOOT + i * GOING, F + (i + 1) * RISE
    props.solid.add_faces(np.array([(STAIR_X1, y0, z), (STAIR_X1, y0 + GOING, z + RISE), (STAIR_X1, y0 + GOING, z + 0.95), (STAIR_X1, y0, z + 0.95 - RISE)], float),
                          np.array([(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)]), 4)
stairs.add(p, ((STAIR_X0 + STAIR_X1) / 2, FOOT, F), ((STAIR_X0 + STAIR_X1) / 2, EDGE, G), STAIR_X1 - STAIR_X0, STEPS)

# The partition of the sewing room, with its doorway at the back, under the gallery.
DOORWAY = (4.40, 5.45)
for x, facing in ((WEST_EDGE, -1), (STAIR_X0 - 0.01, 1)):
    for a, b, z0 in ((Y0, DOORWAY[0], F), (DOORWAY[1], Y1, F), (DOORWAY[0], DOORWAY[1], F + 2.2)):
        pts = [(x, a, z0), (x, b, z0), (x, b, UNDER), (x, a, UNDER)]
        texture, tint, tile = (PLASTER, PAINT, PAINT_TILE) if facing < 0 else (WALL, (226, 204, 180), BRICK_TILE)
        shell.quad(pts, texture, toward=(facing, 0, 0), colour=tint, tile=tile)
        shell.solid.add_faces(np.array(pts, float), np.array([(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)]), 4)
shell.quad([(WEST_EDGE, Y0, UNDER), (STAIR_X0 - 0.01, Y0, UNDER), (STAIR_X0 - 0.01, Y1, UNDER), (WEST_EDGE, Y1, UNDER)], WOODTEX, toward=(0, 0, 1))
for y, f in ((DOORWAY[0], 1), (DOORWAY[1], -1)):
    shell.quad([(WEST_EDGE, y, F), (STAIR_X0 - 0.01, y, F), (STAIR_X0 - 0.01, y, F + 2.2), (WEST_EDGE, y, F + 2.2)], WOODTEX, toward=(0, f, 0))
shell.quad([(WEST_EDGE, DOORWAY[0], F + 2.2), (STAIR_X0, DOORWAY[0], F + 2.2), (STAIR_X0, DOORWAY[1], F + 2.2), (WEST_EDGE, DOORWAY[1], F + 2.2)], WOODTEX, toward=(0, 0, -1))


# ---- 5. The clothes.
def cell(kind, part, fu, fv):
    """A texture point of a garment. part 0: front view (44 px), 1: sleeve edge (20 px). fu, fv: 0..1 from the left and top."""
    x, y = CELL[kind]
    left, wide = (x + 1, 42) if part == 0 else (x + 45, 18)
    return (left + fu * wide) / 512, (y + 2 + fv * 252) / 512


def garment(at, along, kind, deep=0.50, high=1.35, thick=0.085, lean=0.0, free=False):
    """One thing on a hanger. at: the point on the pole. along: the direction of the pole. It is seen edge-on from the front of
    the rail: a narrow sleeve, and behind it the shoulders that fall away to both sides."""
    at = np.asarray(at, float)
    a = np.array((*along, 0.0))
    out = np.array((a[1], -a[0], 0.0))       # from the rail towards the room
    top, shoulder, bottom = -0.05, -0.19, -0.05 - high
    front, back = out * deep / 2, -out * deep / 2
    skew = a * lean
    P = lambda o, z, s: at + o + a * (s * thick / 2) + (0, 0, z) + skew * (-z / high)
    for s in (-1, 1):                         # the two sides, with the shoulder line
        pts = [P(front, bottom, s * 0.8), P(back, bottom, s * 0.8), P(back, shoulder, s), P(at * 0, top, s * 0.45), P(front, shoulder, s)]
        uv = [cell(kind, 0, 0, 1), cell(kind, 0, 1, 1), cell(kind, 0, 1, 0.16), cell(kind, 0, 0.5, 0.0), cell(kind, 0, 0, 0.16)]
        clothes.face(pts, uv, 'ar_chclothes', (230, 230, 230), toward=a * s)
    edge = [P(front, bottom, -0.8), P(front, bottom, 0.8), P(front, shoulder, 1), P(front, shoulder, -1)]
    uv = [cell(kind, 1, 0, 1), cell(kind, 1, 1, 1), cell(kind, 1, 1, 0.03), cell(kind, 1, 0, 0.03)]
    clothes.face(edge, uv, 'ar_chclothes', toward=out)
    if free:                                  # a rail in the middle of the hall is seen from behind as well
        clothes.face([P(back, bottom, -0.8), P(back, bottom, 0.8), P(back, shoulder, 1), P(back, shoulder, -1)], uv, 'ar_chclothes', toward=-out)
    # the top of the shoulder, towards the person
    if free:
        clothes.face([P(back, shoulder, -1), P(back, shoulder, 1), P(at * 0, top, 0.45), P(at * 0, top, -0.45)],
                     [cell(kind, 1, 0, 0.1), cell(kind, 1, 1, 0.1), cell(kind, 1, 1, 0.0), cell(kind, 1, 0, 0.0)], 'ar_chclothes', toward=(-out + (0, 0, 1)))
    clothes.face([P(front, shoulder, -1), P(front, shoulder, 1), P(at * 0, top, 0.45), P(at * 0, top, -0.45)],
                 [cell(kind, 1, 0, 0.1), cell(kind, 1, 1, 0.1), cell(kind, 1, 1, 0.0), cell(kind, 1, 0, 0.0)], 'ar_chclothes', toward=(out + (0, 0, 1)))


def rail(a, b, z, kinds, high=1.35, seed=1, pole=True, free=False):
    """A rail from a to b (points in the plan), with its pole at height z. The clothes face the right hand side of a->b turned
    to the room. kinds: garments of one century, in runs as a wardrobe keeper sorts them."""
    rng = random.Random(seed)
    a, b = np.array(a, float), np.array(b, float)
    length = np.linalg.norm(b - a)
    along = (b - a) / length
    s, kind, run = 0.09, rng.choice(kinds), 0
    while s < length - 0.07:
        if run <= 0:
            kind, run = rng.choice([k for k in kinds if k != kind] or kinds), rng.randint(2, 4)
        x, y = a + along * s
        garment((x, y, z), along, kind, deep=rng.uniform(0.44, 0.52), high=high * rng.uniform(0.86, 1.06), lean=rng.uniform(-0.035, 0.035), free=free)
        s += rng.uniform(0.105, 0.135)
        run -= 1
    if pole:
        props.rod((*a, z), (*b, z), 0.016, 'steel', sides=4)
        for q in (a, b):
            props.box((q[0] - 0.02, q[1] - 0.02, z - (z - (F if z < G else G))), (q[0] + 0.02, q[1] + 0.02, z + 0.02), 'steel', skip='z')
    low, hi = np.minimum(a, b), np.maximum(a, b)
    n = np.abs(np.array((along[1], along[0]))) * 0.27
    props.block((*(low - n), z - high - 0.1), (*(hi + n), z + 0.03))


# Below the gallery, along the back wall, from west to east. A pole runs from a to b with a->b towards +x, so the clothes face -y.
BACK = 5.86
rail((-4.95, BACK), (-2.52, BACK), F + 1.72, ['toga', 'legion', 'toga'], seed=3)
rail((-2.18, BACK), (1.40, BACK), F + 1.72, ['doublet', 'cloak', 'gown'], seed=4)
rail((1.80, BACK), (4.70, BACK), F + 1.72, ['shirt', 'suede', 'vest', 'calico'], seed=5)
rail((5.10, BACK), (7.25, BACK), F + 1.72, ['silver', 'flight', 'silver'], seed=6)
for name, x in (('rome', -3.72), ('1492', -0.39), ('cowboys', 3.25), ('space', 6.15)):
    w = 1.55
    props.box((x - w / 2 - 0.04, EDGE - 0.035, G - 0.66), (x + w / 2 + 0.04, EDGE - 0.005, G - 0.21), 'darkwood')
    props.sign(name, (x, EDGE - 0.038, G - 0.435), (0, -1, 0), w, 0.39)
    for dx in (-w / 2 + 0.1, w / 2 - 0.1):
        props.rod((x + dx, EDGE - 0.02, G - 0.22), (x + dx, EDGE - 0.02, UNDER), 0.008, 'black', sides=3)
# On the gallery: the back wall and both ends.
rail((-9.30, BACK), (-6.55, BACK), G + 1.66, ['tail', 'flapper'], seed=7)
rail((-5.90, BACK), (-2.40, BACK), G + 1.66, ['shirt', 'vest', 'cloak', 'tail'], seed=8)
rail((-1.95, BACK), (1.60, BACK), G + 1.66, ['flapper', 'gown', 'flapper', 'tail'], seed=9)
rail((2.05, BACK), (5.60, BACK), G + 1.66, ['soldier', 'navyc'], seed=10)
rail((6.05, BACK), (10.35, BACK), G + 1.66, ['ermine', 'gown', 'doublet'], seed=11)
rail((-9.16, -0.55), (-9.16, 3.90), G + 1.66, ['soldier', 'navyc', 'soldier'], seed=12)
rail((10.31, 3.90), (10.31, -0.30), G + 1.66, ['ermine', 'cloak', 'doublet'], seed=13)
for name, x in (('pirates', -4.15), ('twenties', -0.18), ('army', 3.82), ('kings', 8.2)):
    props.sign(name, (x, Y1 - 0.012, G + 2.35), (0, -1, 0), 1.9, 0.475)
# Two free rails in the hall, of things that wait to be collected.
rail((-0.55, 0.55), (1.45, 0.55), F + 1.62, ['toga', 'silver', 'shirt', 'gown'], high=1.2, seed=14, free=True)


# ---- 6. Figures in costume: in the four shop windows and on the floor.
def full_size(m, x, y, z, coat, legs, turn=0.0, skirt=None, arms=None, head='skin', hat=None, sides=6):
    """A dress figure of 1.75 m. turn: degrees, 0 faces -y."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    at = lambda u, v, w: np.array((x + u * c - v * s, y + u * s + v * c, z + w))
    m.lathe((x, y, z), [(0.19, 0.0), (0.19, 0.03), (0.02, 0.04)], 'darkwood', sides)
    if skirt:
        m.lathe((x, y, z), [(0.33, 0.06), (0.24, 0.55), (0.12, 1.02)], skirt, 9, squash=0.8)
    else:
        for u in (-0.09, 0.09):
            m.rod(at(u, 0, 0.04), at(u, 0, 0.92), 0.052, legs, sides=5, end_radius=0.078)
    m.lathe((x, y, z), [(0.125, 0.90), (0.135, 1.02), (0.115, 1.12), (0.175, 1.38), (0.16, 1.46), (0.05, 1.52), (0.045, 1.58)], coat, sides, squash=0.66, turn=math.radians(turn))
    for u in (-1, 1):
        m.rod(at(u * 0.19, 0, 1.42), at(u * 0.27, -0.01, 1.08), 0.05, arms or coat, sides=4, end_radius=0.035)
        m.rod(at(u * 0.27, -0.01, 1.08), at(u * 0.28, -0.07, 0.82), 0.033, arms or coat, sides=4, end_radius=0.027)
    m.lathe(at(0, 0, 0), [(0.04, 1.56), (0.09, 1.61), (0.10, 1.69), (0.075, 1.76), (0.01, 1.79)], head, sides)
    if hat == 'cowboy':
        m.lathe(at(0, 0, 0), [(0.19, 1.73), (0.18, 1.745), (0.09, 1.75), (0.08, 1.87), (0.01, 1.88)], 'brown', 10)
    elif hat == 'helmet':
        m.lathe(at(0, 0, 0), [(0.115, 1.69), (0.11, 1.78), (0.06, 1.83), (0.01, 1.84)], 'brass', sides)
        m.box(at(-0.012, -0.09, 1.81), at(0.012, 0.09, 1.93), 'red')
    elif hat == 'topper':
        m.lathe(at(0, 0, 0), [(0.15, 1.745), (0.09, 1.75), (0.085, 1.93), (0.01, 1.932)], 'black', 10)
    elif hat == 'feather':
        m.lathe(at(0, 0, 0), [(0.11, 1.73), (0.105, 1.78), (0.01, 1.81)], 'purple', sides)
        m.rod(at(0.06, 0, 1.79), at(0.16, 0.06, 2.0), 0.022, 'white', sides=3, end_radius=0.004)


def mannequin(m, x, y, z, *figure, size=0.8, **more):
    """A figure in a shop window. It is smaller than a person, so that its hat fits under the top of the window."""
    part = Mesh()
    full_size(part, x, y, z, *figure, **more)
    foot = np.array((x, y, z))
    for texture, faces in part.faces.items():
        m.faces.setdefault(texture, []).extend((foot + (q - foot) * size, *rest) for q, *rest in faces)
    props.block((x - 0.14, y - 0.14, z), (x + 0.14, y + 0.14, z + 1.8 * size))


mannequin(props, -5.20, -1.72, SILL, 'tan', 'blue', turn=15, hat='cowboy')
mannequin(props, -0.77, -1.72, SILL, 'red', 'skin', turn=-15, hat='helmet', arms='skin')
mannequin(props, 1.90, -1.90, SILL, 'green', 'green', turn=12, skirt='green', hat='feather', arms='skin')
mannequin(props, 6.30, -1.90, SILL, 'black', 'black', turn=-12, hat='topper')


# ---- 7. Hats, shoes, wigs and masks.
def hat(m, x, y, z, kind, colour):
    if kind == 'brim':
        m.lathe((x, y, z), [(0.165, 0.0), (0.08, 0.018), (0.072, 0.13), (0.0, 0.14)], colour, 6)
    elif kind == 'top':
        m.lathe((x, y, z), [(0.12, 0.0), (0.078, 0.01), (0.082, 0.19), (0.0, 0.192)], colour, 6)
    elif kind == 'helmet':
        m.lathe((x, y, z), [(0.13, 0.0), (0.12, 0.08), (0.0, 0.16)], colour, 6)
        m.box((x - 0.012, y - 0.09, z + 0.13), (x + 0.012, y + 0.09, z + 0.21), 'red')
    elif kind == 'crown':
        m.lathe((x, y, z), [(0.085, 0.0), (0.095, 0.07)], colour, 6)
        corner = lambda k: (x + 0.095 * math.cos((k + 0.5) * math.pi / 3), y + 0.095 * math.sin((k + 0.5) * math.pi / 3), z + 0.07)
        for k in range(6):                                              # one point on each of the six faces of the band
            left, right = corner(k), corner(k + 1)
            tip = ((left[0] + right[0]) / 2, (left[1] + right[1]) / 2, z + 0.13)
            out = ((left[0] + right[0]) / 2 - x, (left[1] + right[1]) / 2 - y, 0)
            m.flat([left, right, tip], colour, out)
            m.flat([left, right, tip], colour, (-out[0], -out[1], 0))
    else:  # a soft cap
        m.lathe((x, y, z), [(0.11, 0.0), (0.10, 0.06), (0.0, 0.09)], colour, 6)


HATS = [('brim', 'brown'), ('brim', 'black'), ('brim', 'tan'), ('brim', 'white'), ('top', 'black'), ('top', 'grey'), ('helmet', 'brass'),
        ('helmet', 'silver'), ('crown', 'yellow'), ('cap', 'olive'), ('cap', 'navy'), ('cap', 'red'), ('brim', 'olive'), ('cap', 'green')]
# The hat shelves: an open unit that stands free in the hall, with hats on both sides.
HX0, HX1, HY = -3.75, -1.65, 2.55
for x in (HX0, (HX0 + HX1) / 2, HX1):
    props.box((x - 0.03, HY - 0.30, F), (x + 0.03, HY + 0.30, F + 1.78), 'darkwood', skip='z')
rng = random.Random(21)
for k, z in enumerate((0.16, 0.58, 1.02, 1.46, 1.78)):
    props.box((HX0 + 0.01, HY - 0.29, F + z - 0.035), (HX1 - 0.01, HY + 0.29, F + z), 'wood')
    if z < 1.7:
        for i in range(5 if k % 2 else 4):
            for side in (-0.14, 0.14):
                kind, colour = rng.choice(HATS)
                hat(small, HX0 + 0.24 + i * 0.405 + rng.uniform(-0.02, 0.02), HY + side, F + z, kind, colour)
for i, (kind, colour) in enumerate((('brim', 'tan'), ('top', 'black'), ('helmet', 'brass'), ('crown', 'yellow'), ('brim', 'black'))):
    hat(small, HX0 + 0.24 + i * 0.405, HY, F + 1.78, kind, colour)
props.block((HX0 - 0.03, HY - 0.31, F), (HX1 + 0.03, HY + 0.31, F + 1.95))


# The shoe rack under the stair, with a size tag on each shelf.
def shoe(m, x, y, z, colour, boot=False):
    """A shoe with its heel at x, the toe towards +x."""
    m.box((x, y - 0.045, z), (x + 0.11, y + 0.045, z + 0.085), colour, skip='z')
    m.box((x + 0.11, y - 0.042, z), (x + 0.24, y + 0.042, z + 0.048), colour, skip='zx')
    if boot:
        m.box((x + 0.005, y - 0.043, z + 0.085), (x + 0.095, y + 0.043, z + 0.27), colour, skip='z')


SX0, SX1 = STAIR_X0 + 0.04, STAIR_X1 - 0.02
rng = random.Random(22)
for z, y_from in ((0.08, 0.55), (0.45, 1.15), (0.82, 1.70), (1.25, 2.40)):
    props.box((SX0, y_from, F + z - 0.03), (SX1, 4.20, F + z), 'wood')
    y = y_from + 0.09
    while y < 4.12:
        colour = rng.choice(['black', 'brown', 'tan', 'black', 'red', 'white', 'darkwood', 'silver'])
        boot = z > 0.3 and rng.random() < 0.3 and z < 1.0
        for d in (0.0, 0.115):
            shoe(small, SX1 - 0.30, y + d, F + z, colour, boot)
        y += 0.29
    for k in range(int((4.15 - y_from) / 0.9) + 1):
        props.sign('tags' if k % 2 == 0 else 'tags2', (SX1 + 0.004, y_from + 0.22 + k * 0.9, F + z - 0.03 - 0.035), (1, 0, 0), 0.16, 0.075)
for y in (0.55, 4.2):
    props.box((SX0, y - 0.02, F), (SX1, y + 0.02, F + (0.45 if y < 1 else 1.55)), 'darkwood', skip='z')
props.block((SX0, 0.55, F), (SX1, 1.7, F + 0.5))
props.block((SX0, 1.7, F), (SX1, 4.2, F + 1.4))


# The wall of masks and wigs, behind the counter.
def head(m, x, y, z, wig=None):
    """A wooden head on a peg, its face towards -y."""
    m.lathe((x, y, z), [(0.055, 0.0), (0.03, 0.09), (0.085, 0.15), (0.092, 0.23), (0.01, 0.31)], 'lightwood', 6)
    if wig:
        colour, long_ = wig
        m.lathe((x, y + 0.012, z), [(0.102, 0.23), (0.085, 0.30), (0.01, 0.34)], colour, 6)
        drop = 0.02 if long_ else 0.14
        for u in (-0.095, 0.095):
            m.box((x + u - 0.022, y - 0.03, z + drop), (x + u + 0.022, y + 0.07, z + 0.245), colour)
        m.box((x - 0.085, y + 0.05, z + drop), (x + 0.085, y + 0.10, z + 0.25), colour)


def mask(m, x, y, z, colour, kind):
    """A mask on the wall, facing -y."""
    outline = [(-0.09, 0.07), (-0.07, -0.07), (0.0, -0.13), (0.07, -0.07), (0.09, 0.07), (0.05, 0.12), (-0.05, 0.12)]
    front = [(x + u * 0.72, y - 0.06, z + v * 0.82) for u, v in outline]
    back = [(x + u, y, z + v) for u, v in outline]
    m.flat(front, colour, (0, -1, 0))
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        mid = np.array((outline[i][0] + outline[j][0], 0, outline[i][1] + outline[j][1]))
        m.flat([front[i], front[j], back[j], back[i]], colour, mid + (0, -0.05, 0))
    for u in (-0.03, 0.03):  # eyes
        m.flat([(x + u - 0.018, y - 0.062, z + 0.02), (x + u + 0.018, y - 0.062, z + 0.02), (x + u + 0.012, y - 0.062, z + 0.045), (x + u - 0.012, y - 0.062, z + 0.045)], 'black', (0, -1, 0))
    mouth = [(-0.035, -0.045), (0, -0.075), (0.035, -0.045), (0, -0.055)] if kind else [(-0.035, -0.07), (0, -0.04), (0.035, -0.07), (0, -0.058)]
    m.flat([(x + u, y - 0.062, z + v) for u, v in mouth], 'red' if colour != 'red' else 'black', (0, -1, 0))


rng = random.Random(23)
for z in (0.95, 1.45):
    props.box((7.75, Y1 - 0.24, F + z - 0.03), (10.65, Y1, F + z), 'wood')
    for i in range(8):
        wig = (rng.choice(['hairblond', 'hairred', 'hairblack', 'hairwhite', 'brown']), rng.random() < 0.6) if (i + int(z * 2)) % 4 != 3 else None
        head(small, 7.96 + i * 0.355, Y1 - 0.14, F + z, wig)
props.block((7.75, Y1 - 0.24, F), (10.65, Y1, F + 1.8))
rng = random.Random(24)
for r, z in enumerate((2.12, 2.48)):
    for i in range(8 - r):
        mask(small, 7.96 + i * 0.355 + r * 0.17, Y1 - 0.01, F + z, rng.choice(['white', 'white', 'red', 'yellow', 'black', 'green', 'silver', 'skin']), rng.random() < 0.6)
# A low cupboard with drawers under the heads.
props.box((7.75, Y1 - 0.45, F), (10.65, Y1, F + 0.82), WOODTEX, solid=True, skip='zY', tile=1.4)
for i in range(4):
    for j in range(2):
        x, z = 7.82 + i * 0.71, F + 0.12 + j * 0.34
        props.box((x, Y1 - 0.465, z), (x + 0.62, Y1 - 0.45, z + 0.28), 'wood', skip='Y')
        props.box((x + 0.24, Y1 - 0.48, z + 0.13), (x + 0.38, Y1 - 0.465, z + 0.16), 'brass', skip='Y')


# ---- 8. The counter, with the order book and what came back.
CX0, CX1, CY0, CY1 = 7.55, 9.85, 2.30, 2.92
CTOP = F + 0.98
props.box((CX0, CY0, F), (CX1, CY0 + 0.3, CTOP - 0.05), WOODTEX, skip='z', tile=1.4)
for x in (CX0, CX1 - 0.05):
    props.box((x, CY0 + 0.3, F), (x + 0.05, CY1, CTOP - 0.05), WOODTEX, skip='z')
for z in (0.08, 0.5):
    props.box((CX0 + 0.05, CY0 + 0.3, F + z), (CX1 - 0.05, CY1 - 0.03, F + z + 0.03), 'wood')
for i in range(3):
    x = CX0 + 0.14 + i * 0.73
    props.box((x, CY0 - 0.012, F + 0.16), (x + 0.6, CY0, F + 0.76), 'darkwood', skip='Y')
props.box((CX0 - 0.06, CY0 - 0.07, CTOP - 0.05), (CX1 + 0.06, CY1 + 0.03, CTOP), 'darkwood')
props.block((CX0 - 0.06, CY0 - 0.07, F), (CX1 + 0.06, CY1 + 0.03, CTOP))
# The order book lies open towards the owner: it reads from the back.
props.box((8.30, 2.42, CTOP), (8.90, 2.84, CTOP + 0.035), 'red', skip='z')
props.sign('book', (8.60, 2.63, CTOP + 0.037), (0, 0, 1), 0.54, 0.40, lean=180)
# The list of the stains, on a board that stands at the front, for the people who bring things back.
props.box((7.62, 2.34, CTOP), (8.08, 2.38, CTOP + 0.44), 'darkwood')
props.sign('stains', (7.85, 2.336, CTOP + 0.23), (0, -1, 0), 0.42, 0.38)
# Returned things, folded, with their tags.
z = CTOP
for colour, w in (('white', 0.52), ('crimson', 0.46), ('silver', 0.42), ('tan', 0.38)):
    props.box((9.10, 2.40, z), (9.10 + w, 2.80, z + 0.055), colour, skip='z')
    props.box((9.10 + w - 0.03, 2.385, z + 0.012), (9.10 + w - 0.09, 2.40, z + 0.045), 'cream', skip='Y')
    z += 0.056
props.box((9.22, 2.52, z), (9.40, 2.66, z + 0.004), 'purple', skip='z')  # a stain on the top one
# A bell.
props.lathe((8.12, 2.45, CTOP), [(0.07, 0.0), (0.06, 0.04), (0.012, 0.065), (0.012, 0.09)], 'brass', 8)
# A cash box in place of a till.
props.box((9.55, 2.62, CTOP), (9.80, 2.84, CTOP + 0.11), 'steel', skip='z')
# A basket of things on the floor, waiting for the laundry.
props.box((9.95, 1.20, F), (10.60, 1.95, F + 0.44), 'tan', solid=True)
for k, (colour, dx, dy) in enumerate((('white', 0.0, 0.0), ('red', 0.12, 0.2), ('blue', 0.2, 0.05), ('olive', 0.04, 0.3))):
    props.box((10.0 + dx, 1.25 + dy, F + 0.36 + k * 0.045), (10.4 + dx * 0.7, 1.55 + dy, F + 0.46 + k * 0.045), colour, skip='z')
props.sign('returns', (8.87, Y0 + 0.012, F + 2.55), (0, 1, 0), 1.2, 0.36)
props.sign('rules', (7.30, Y0 + 0.012, F + 1.55), (0, 1, 0), 0.56, 0.34)

# ---- 9. The mirror with three wings and the platform before it.
MX, MY = 1.55, 3.45
props.box((MX - 0.75, MY - 1.35, F), (MX + 0.75, MY - 0.35, F + 0.16), WOODTEX, skip='z')
props.box((MX - 0.66, MY - 1.27, F + 0.16), (MX + 0.66, MY - 0.43, F + 0.175), 'crimson', skip='z')
props.block((MX - 0.75, MY - 1.35, F), (MX + 0.75, MY - 0.35, F + 0.16))


def wing(a, b, paint='mirror'):
    """One upright leaf of the mirror from a to b, its glass on the side towards -y."""
    a, b = np.array(a, float), np.array(b, float)
    along = (b - a) / np.linalg.norm(b - a)
    n = np.array((along[1], -along[0]))
    q = lambda s, z, o=0.0: (*(a + (b - a) * s + n * o), F + z)
    if paint:
        props.flat([q(0.05, 0.16, 0.004), q(0.95, 0.16, 0.004), q(0.95, 1.95, 0.004), q(0.05, 1.95, 0.004)], paint, (*n, 0))
        props.flat([q(0.2, 1.1, 0.006), q(0.32, 1.1, 0.006), q(0.58, 1.9, 0.006), q(0.46, 1.9, 0.006)], 'lightgrey', (*n, 0))
    props.flat([q(0, 0.05, -0.02), q(1, 0.05, -0.02), q(1, 2.02, -0.02), q(0, 2.02, -0.02)], 'darkwood', (*-n, 0))
    for s0, s1, z0, z1 in ((0, 0.05, 0.05, 2.02), (0.95, 1.0, 0.05, 2.02), (0.05, 0.95, 0.05, 0.16), (0.05, 0.95, 1.95, 2.02)):
        props.flat([q(s0, z0, 0.012), q(s1, z0, 0.012), q(s1, z1, 0.012), q(s0, z1, 0.012)], 'wood', (*n, 0))
    for s, d in ((0, -1), (1, 1)):  # the edges, so nobody looks between the glass and the back
        props.flat([q(s, 0.05, -0.02), q(s, 0.05, 0.012), q(s, 2.02, 0.012), q(s, 2.02, -0.02)], 'darkwood', (*(along * d), 0))


wing((MX - 0.45, MY), (MX + 0.45, MY), paint=None)
wing((MX - 0.93, MY - 0.38), (MX - 0.45, MY))
wing((MX + 0.45, MY), (MX + 0.93, MY - 0.38))
props.block((MX - 0.47, MY - 0.06, F), (MX + 0.47, MY + 0.05, F + 2.0))
for d in (-1, 1):  # the two side wings stand at an angle
    for k in range(3):
        x, y = MX + d * (0.45 + 0.16 * (k + 0.5)), MY - 0.127 * (k + 0.5)
        props.block((x - 0.09, y - 0.08, F), (x + 0.09, y + 0.08, F + 2.0))
GY = MY - 0.014
# the pane behind the real mirror, for when it is off
props.flat([(MX - 0.45, MY + 0.008, F + 0.05), (MX + 0.45, MY + 0.008, F + 0.05), (MX + 0.45, MY + 0.008, F + 2.02), (MX - 0.45, MY + 0.008, F + 2.02)], 'mirror', (0, -1, 0))
p.mirror('CostumeHouseLS', p.world([(MX - 0.405, GY, F + 0.16), (MX + 0.405, GY, F + 0.16), (MX + 0.405, GY, F + 1.95), (MX - 0.405, GY, F + 1.95)]), deep=4.5)


# ---- 10. Half a horse, a rocket suit, swords of wood, the grey coat.
def horse(x, y):
    """The front half of a horse on a board, side view to the front. It looks towards -x."""
    z = F
    props.box((x - 0.75, y - 0.28, z), (x + 0.42, y + 0.28, z + 0.08), 'darkwood', skip='z', solid=True)
    for dy in (-0.14, 0.14):  # two legs, one of them lifted a little
        lift = 0.14 if dy < 0 else 0.0
        props.rod((x - 0.36, y + dy, z + 0.82), (x - 0.40 - lift, y + dy, z + 0.46 + lift / 2), 0.085, 'brown', sides=6, end_radius=0.05)
        props.rod((x - 0.40 - lift, y + dy, z + 0.46 + lift / 2), (x - 0.37 - lift / 2, y + dy, z + 0.14 + lift), 0.048, 'brown', sides=6, end_radius=0.042)
        props.rod((x - 0.37 - lift / 2, y + dy, z + 0.14 + lift), (x - 0.38 - lift / 2, y + dy, z + 0.08 + lift), 0.05, 'black', sides=6, end_radius=0.065, caps=True)
    props.rod((x + 0.20, y, z + 1.03), (x - 0.22, y, z + 1.05), 0.27, 'brown', sides=10, end_radius=0.29)  # the body
    props.rod((x - 0.22, y, z + 1.05), (x - 0.48, y, z + 1.02), 0.29, 'brown', sides=10, end_radius=0.17, caps=True)
    props.rod((x - 0.34, y, z + 1.10), (x - 0.66, y, z + 1.58), 0.17, 'brown', sides=8, end_radius=0.095)  # the neck
    props.rod((x - 0.60, y, z + 1.63), (x - 0.98, y, z + 1.36), 0.115, 'brown', sides=8, end_radius=0.062, caps=True)  # the head
    for dy in (-0.06, 0.06):
        props.rod((x - 0.63, y + dy, z + 1.69), (x - 0.62, y + dy, z + 1.84), 0.032, 'brown', sides=4, end_radius=0.004)
        props.box((x - 0.75, y + dy * 1.9 - 0.006, z + 1.575), (x - 0.72, y + dy * 1.9 + 0.006, z + 1.605), 'black')
    for k in range(7):  # the mane
        s = k / 6
        cx, cz = x - 0.22 - 0.36 * s, z + 1.30 + 0.46 * s
        props.box((cx - 0.045, y - 0.025, cz - 0.075), (cx + 0.075, y + 0.025, cz + 0.035), 'hairblack')
    props.box((x - 0.14, y - 0.30, z + 1.30), (x + 0.20, y + 0.30, z + 1.345), 'red')  # a saddle cloth
    # the cut: a board of plywood with its struts
    props.box((x + 0.20, y - 0.31, z + 0.72), (x + 0.235, y + 0.31, z + 1.37), 'lightwood')
    props.rod((x + 0.22, y, z + 0.08), (x + 0.22, y, z + 0.72), 0.035, 'lightwood', sides=4)
    props.rod((x + 0.40, y, z + 0.08), (x + 0.23, y, z + 0.90), 0.03, 'lightwood', sides=4)
    props.block((x - 0.75, y - 0.3, z), (x + 0.4, y + 0.3, z + 1.45))
    props.block((x - 1.0, y - 0.12, z + 1.3), (x - 0.55, y + 0.12, z + 1.85))
    props.block((x + 0.36, y - 0.24, z), (x + 0.88, y - 0.18, z + 0.95))
    # its price card on a little easel
    props.rod((x + 0.62, y - 0.2, z), (x + 0.62, y - 0.2, z + 0.72), 0.018, 'darkwood', sides=4)
    props.box((x + 0.36, y - 0.215, z + 0.736), (x + 0.88, y - 0.205, z + 0.944), 'darkwood', skip='y')
    props.sign('horse', (x + 0.62, y - 0.222, z + 0.84), (0, -1, 0), 0.52, 0.208)


horse(5.20, 1.30)

# The rocket suit, on a round plinth.
RX, RY = 6.45, 3.35
props.lathe((RX, RY, F), [(0.46, 0.0), (0.44, 0.14), (0.01, 0.141)], 'navy', 12)
for dx in (-0.12, 0.12):
    props.lathe((RX + dx, RY, F + 0.14), [(0.10, 0.0), (0.105, 0.14), (0.075, 0.16), (0.09, 0.50), (0.078, 0.56), (0.11, 0.84)], 'silver', 8)
    props.lathe((RX + dx, RY - 0.035, F + 0.14), [(0.115, 0.0), (0.095, 0.11), (0.01, 0.12)], 'orange', 8, squash=1.3)
props.lathe((RX, RY, F + 0.98), [(0.20, 0.0), (0.19, 0.08), (0.20, 0.12), (0.25, 0.46), (0.22, 0.55), (0.10, 0.60)], 'silver', 10, squash=0.68)
for dx in (-1, 1):
    props.rod((RX + dx * 0.25, RY, F + 1.47), (RX + dx * 0.40, RY - 0.04, F + 1.12), 0.082, 'silver', sides=7, end_radius=0.066)
    props.rod((RX + dx * 0.40, RY - 0.04, F + 1.12), (RX + dx * 0.43, RY - 0.12, F + 0.86), 0.066, 'silver', sides=7, end_radius=0.055)
    props.rod((RX + dx * 0.43, RY - 0.12, F + 0.86), (RX + dx * 0.44, RY - 0.14, F + 0.76), 0.062, 'orange', sides=7, end_radius=0.04, caps=True)
    props.rod((RX + dx * 0.13, RY + 0.21, F + 1.0), (RX + dx * 0.13, RY + 0.21, F + 1.56), 0.10, 'red', sides=8, caps=True)
    props.rod((RX + dx * 0.13, RY + 0.21, F + 1.0), (RX + dx * 0.13, RY + 0.21, F + 0.86), 0.055, 'black', sides=8, end_radius=0.095)
props.box((RX - 0.11, RY - 0.20, F + 1.20), (RX + 0.11, RY - 0.165, F + 1.36), 'black')
for i, colour in enumerate(('red', 'yellow', 'green')):
    props.box((RX - 0.08 + i * 0.06, RY - 0.208, F + 1.26), (RX - 0.045 + i * 0.06, RY - 0.20, F + 1.30), colour)
props.lathe((RX, RY, F + 1.57), [(0.14, 0.0), (0.145, 0.03), (0.19, 0.12), (0.19, 0.24), (0.14, 0.33), (0.01, 0.37)], 'white', 10)
props.flat([(RX - 0.12, RY - 0.187, F + 1.66), (RX + 0.12, RY - 0.187, F + 1.66), (RX + 0.12, RY - 0.187, F + 1.83), (RX - 0.12, RY - 0.187, F + 1.83)], 'glassdark', (0, -1, 0))
props.rod((RX + 0.10, RY, F + 1.92), (RX + 0.16, RY, F + 2.12), 0.008, 'steel', sides=3)
props.block((RX - 0.46, RY - 0.46, F), (RX + 0.46, RY + 0.46, F + 1.9))


# Swords of wood in a barrel, and spears.
def swords(x, y):
    props.lathe((x, y, F), [(0.24, 0.0), (0.29, 0.30), (0.27, 0.62)], 'wood', 10)
    for z in (0.08, 0.50):
        props.lathe((x, y, F), [(0.262 if z < 0.3 else 0.29, z), (0.268 if z < 0.3 else 0.292, z + 0.04)], 'black', 10)
    props.flat([(x + 0.27 * math.cos(k), y + 0.27 * math.sin(k), F + 0.6) for k in np.arange(10) * math.pi / 5], 'black', (0, 0, 1))
    rng = random.Random(25)
    for k in range(9):
        a = k * 2.4
        base = np.array((x + 0.09 * math.cos(a), y + 0.09 * math.sin(a), F + 0.1))
        d = np.array((0.14 * math.cos(a), 0.14 * math.sin(a), 1.0))
        d /= np.linalg.norm(d)
        side = np.cross(d, (0, 1, 0))
        side /= np.linalg.norm(side)
        hilt = base + d * rng.uniform(0.78, 0.95)
        props.rod(base, hilt, 0.022, 'lightgrey' if k % 3 else 'lightwood', sides=3)
        props.rod(hilt - side * 0.09, hilt + side * 0.09, 0.016, 'brass' if k % 2 else 'darkwood', sides=4, caps=True)
        props.rod(hilt, hilt + d * 0.16, 0.022, 'brown', sides=3)
    props.block((x - 0.29, y - 0.29, F), (x + 0.29, y + 0.29, F + 1.3))


swords(-0.55, 3.55)


# The grey coat, alone on a form at the front of the east gallery, by the window. Its collar stands open to the hall.
def form(m, x, y, z, coat, turn=0.0, skirts=True):
    """A tailor's dummy on a pole. turn: degrees, 0 faces -y."""
    m.lathe((x, y, z), [(0.21, 0.0), (0.19, 0.03), (0.03, 0.06), (0.022, 0.62)], 'darkwood', 8)
    if skirts:
        m.lathe((x, y, z), [(0.26, 0.50), (0.17, 0.98)], coat, 10, squash=0.7, turn=math.radians(turn))
    m.lathe((x, y, z), [(0.165, 0.96), (0.14, 1.10), (0.20, 1.40), (0.19, 1.47), (0.06, 1.55), (0.055, 1.62)], coat, 10, squash=0.66, turn=math.radians(turn))
    m.lathe((x, y, z), [(0.04, 1.62), (0.055, 1.65), (0.01, 1.70)], 'darkwood', 6)


GX, GY2 = 8.15, -0.95
form(props, GX, GY2, G, 'coat', turn=-90)
for dy in (-0.21, 0.21):
    props.rod((GX, GY2 + dy * 0.75, G + 1.44), (GX - 0.02, GY2 + dy * 1.42, G + 0.82), 0.055, 'coat', sides=5, end_radius=0.042)
for k in range(5):
    z = 1.0 + k * 0.085                  # the buttons sit on the front, which is deeper higher up
    front = 0.66 * float(np.interp(z, (0.96, 1.10, 1.40), (0.165, 0.14, 0.20))) + 0.004
    props.box((GX - front - 0.012, GY2 - 0.012, G + z), (GX - front + 0.01, GY2 + 0.012, G + z + 0.025), 'black', skip='X')
for dy in (-1, 1):  # the lapels
    props.flat([(GX - 0.135, GY2 + dy * 0.01, G + 1.30), (GX - 0.125, GY2 + dy * 0.11, G + 1.46), (GX - 0.09, GY2 + dy * 0.05, G + 1.55)], 'grey', (-1, 0, 0.2))
props.block((GX - 0.25, GY2 - 0.3, G), (GX + 0.25, GY2 + 0.3, G + 1.7))
props.block((GX - 0.03, GY2 + 0.30, G), (GX + 0.03, GY2 + 0.80, G + 1.45))
# the label from inside the collar, turned out and pinned to a music stand beside it
props.rod((GX, GY2 + 0.55, G), (GX, GY2 + 0.55, G + 1.02), 0.02, 'black', sides=4)
props.box((GX - 0.015, GY2 + 0.32, G + 1.0), (GX + 0.015, GY2 + 0.78, G + 1.44), 'darkwood')
props.sign('coat', (GX - 0.018, GY2 + 0.55, G + 1.22), (-1, 0, 0), 0.42, 0.38)

# A trunk and hat boxes on the west gallery, by its window.
for x, y, w, d, h, colour in ((-8.9, -1.55, 0.9, 0.5, 0.45, 'green'), (-7.6, -1.62, 0.7, 0.45, 0.4, 'darkwood')):
    props.box((x, y, G), (x + w, y + d, G + h), colour, solid=True, skip='z')
    for u in (0.12, w - 0.16):
        props.box((x + u, y - 0.008, G), (x + u + 0.05, y + d + 0.008, G + h + 0.008), 'brass', skip='z')
for k, colour in enumerate(('cream', 'pink', 'blue')):
    props.lathe((-8.45, -1.3, G + 0.45), [(0.21 - k * 0.025, k * 0.17), (0.21 - k * 0.025, k * 0.17 + 0.165), (0.01, k * 0.17 + 0.17)], colour, 6)
props.block((-8.68, -1.53, G + 0.45), (-8.22, -1.07, G + 0.97))


# Things from old pictures on the high walls.
def wheel(x, y, z, radius=0.62):
    """A wagon wheel on the front wall, seen from the hall."""
    ring = [(x + radius * math.cos(a), y, z + radius * math.sin(a)) for a in np.arange(13) * 2 * math.pi / 12]
    for a, b in zip(ring, ring[1:]):
        props.rod(a, b, 0.045, 'darkwood', sides=4)
    for a in ring[:-1][::1]:
        props.rod((x, y, z), a, 0.022, 'wood', sides=4)
    props.rod((x, y - 0.03, z), (x, y + 0.09, z), 0.09, 'darkwood', sides=8, caps=True)


def shield(x, y, z, facing, colour, emblem):
    """A round shield on a wall, facing along (0, facing, 0), with two spears crossed behind it."""
    for d in (-1, 1):
        a, b = np.array((x - d * 0.55, y, z - 0.75)), np.array((x + d * 0.55, y, z + 0.75))
        props.rod(a, b, 0.018, 'wood', sides=4)
        props.rod(b, b + (b - a) * 0.12, 0.05, 'silver', sides=4, end_radius=0.003)
    props.rod((x, y + facing * 0.02, z), (x, y + facing * 0.08, z), 0.40, colour, sides=14, end_radius=0.34, caps=True)
    props.rod((x, y + facing * 0.08, z), (x, y + facing * 0.13, z), 0.13, emblem, sides=8, end_radius=0.02, caps=True)


wheel(0.65, Y0 + 0.07, G + 1.55)
shield(-5.75, Y0 + 0.03, G + 1.55, 1, 'red', 'brass')
shield(6.95, Y0 + 0.03, G + 1.55, 1, 'blue', 'silver')
# Round hat boxes on a high shelf along both end walls of the gallery.
rng = random.Random(31)
for x, d in ((X0, 1), (X1, -1)):
    props.box((min(x, x + d * 0.45), -0.4, G + 2.02), (max(x, x + d * 0.45), 4.1, G + 2.06), 'wood')
    y = -0.2
    while y < 3.8:
        r = rng.uniform(0.2, 0.26)
        colour, high = rng.choice(['cream', 'pink', 'blue', 'green', 'white', 'tan']), rng.uniform(0.2, 0.3)
        small.lathe((x + d * 0.23, y + r, G + 2.06), [(r, 0.0), (r, high), (r * 1.05, high + 0.05), (0.01, high + 0.055)], colour, 6)
        if rng.random() < 0.35:
            small.lathe((x + d * 0.23, y + r, G + 2.06 + high + 0.056), [(r * 0.8, 0.0), (r * 0.8, 0.18), (0.01, 0.21)],
                        rng.choice(['cream', 'red', 'tan']), 6)
        y += 2 * r + rng.uniform(0.04, 0.2)
# ---- 11. The sewing room.
def chair(x, y, facing, z=F):
    """A wooden chair. facing: the direction in which the sitter looks, degrees, 0 is +x."""
    a = math.radians(facing)
    f, s = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
    q = lambda u, v, w: (x + f[0] * u + s[0] * v, y + f[1] * u + s[1] * v, z + w)
    for u in (-0.19, 0.19):
        for v in (-0.19, 0.19):
            props.rod(q(u, v, 0), q(u, v, 0.45), 0.022, 'darkwood', sides=4)
    lo = np.minimum(q(-0.22, -0.22, 0.45), q(0.22, 0.22, 0.45))
    hi = np.maximum(q(-0.22, -0.22, 0.45), q(0.22, 0.22, 0.45))
    props.box((lo[0], lo[1], z + 0.43), (hi[0], hi[1], z + 0.47), 'wood')
    for v in (-0.19, 0.19):
        props.rod(q(-0.2, v, 0.47), q(-0.23, v, 0.95), 0.02, 'darkwood', sides=4)
    for w in (0.72, 0.9):
        props.rod(q(-0.218, -0.2, w), q(-0.224, 0.2, w), 0.03, 'wood', sides=4)
    props.block((lo[0], lo[1], z), (hi[0], hi[1], z + 0.47))
    back = np.array((q(-0.215, -0.22, 0), q(-0.23, 0.22, 0)))
    props.block((*(back.min(0)[:2] - 0.02), z + 0.47), (*(back.max(0)[:2] + 0.02), z + 0.95))


def sewing_machine(x, y, cloth):
    """A black machine on a table along the west wall. Its seamstress sits at +x and looks to -x."""
    h = F + 0.74
    props.box((x - 0.30, y - 0.55, h - 0.045), (x + 0.30, y + 0.55, h), WOODTEX)
    for dx in (-0.26, 0.26):
        for dy in (-0.5, 0.5):
            props.rod((x + dx, y + dy, F), (x + dx, y + dy, h - 0.045), 0.022, 'black', sides=4)
    props.block((x - 0.30, y - 0.55, F), (x + 0.30, y + 0.55, h))
    props.box((x - 0.12, y - 0.2, h), (x + 0.04, y + 0.22, h + 0.045), 'black', skip='z')
    props.box((x - 0.10, y + 0.11, h + 0.045), (x + 0.02, y + 0.2, h + 0.27), 'black', skip='z')  # the column
    props.box((x - 0.09, y - 0.17, h + 0.20), (x + 0.01, y + 0.2, h + 0.29), 'black')  # the arm
    props.box((x - 0.085, y - 0.17, h + 0.10), (x + 0.005, y - 0.10, h + 0.20), 'black')  # the head with the needle
    props.rod((x - 0.04, y - 0.135, h + 0.045), (x - 0.04, y - 0.135, h + 0.10), 0.005, 'silver', sides=3)
    props.rod((x - 0.04, y + 0.2, h + 0.2), (x - 0.04, y + 0.245, h + 0.2), 0.075, 'brass', sides=10, caps=True)  # the wheel
    props.rod((x - 0.04, y + 0.02, h + 0.29), (x - 0.04, y + 0.02, h + 0.37), 0.03, cloth, sides=8, caps=True)  # a spool
    # the cloth under the needle, falling over the front of the table
    props.box((x - 0.08, y - 0.48, h + 0.048), (x + 0.29, y - 0.09, h + 0.06), cloth)
    props.box((x + 0.30, y - 0.48, h - 0.36), (x + 0.315, y - 0.09, h + 0.055), cloth)


sewing_machine(-9.22, 0.35, 'crimson')
chair(-8.65, 0.20, 180)
sewing_machine(-9.22, 2.30, 'blue')
chair(-8.62, 2.45, 165)
# Bolts of cloth in a rack on the back wall.
for k, z in enumerate((0.55, 1.15, 1.75)):
    props.box((-9.55, Y1 - 0.55, F + z - 0.04), (-7.75, Y1, F + z), 'wood')
for x in (-9.55, -8.65, -7.78):
    props.box((x, Y1 - 0.55, F), (x + 0.04, Y1, F + 2.2), 'darkwood', skip='z')
rng = random.Random(26)
colours = ['red', 'blue', 'green', 'yellow', 'white', 'purple', 'tan', 'navy', 'crimson', 'olive', 'pink', 'silver', 'black', 'orange']
for z in (0.04, 0.55, 1.15, 1.75):
    x = -9.42
    while x < -7.85:
        r = rng.uniform(0.07, 0.11)
        colour = rng.choice(colours)
        small.rod((x + r, Y1 - 0.54, F + z + r), (x + r, Y1 - 0.02, F + z + r), r, colour, sides=6)
        end = [(x + r + r * math.cos(k), Y1 - 0.54, F + z + r + r * math.sin(k)) for k in np.arange(6) * math.pi / 3]
        props.flat(end, colour, (0, -1, 0))
        props.flat([(x + r - 0.022, Y1 - 0.545, F + z + r), (x + r, Y1 - 0.545, F + z + r - 0.022), (x + r + 0.022, Y1 - 0.545, F + z + r),
                    (x + r, Y1 - 0.545, F + z + r + 0.022)], 'cream', (0, -1, 0))
        x += 2 * r + 0.015
props.block((-9.55, Y1 - 0.55, F), (-7.75, Y1, F + 2.2))
# A cutting table with cloth, a pattern and shears.
props.box((-8.35, 3.55, F + 0.82), (-6.95, 4.45, F + 0.87), WOODTEX)
for x in (-8.28, -7.02):
    for y in (3.62, 4.38):
        props.rod((x, y, F), (x, y, F + 0.82), 0.035, 'darkwood', sides=4)
props.box((-8.2, 3.65, F + 0.87), (-7.3, 4.35, F + 0.88), 'purple', skip='z')
props.box((-8.0, 3.8, F + 0.88), (-7.55, 4.2, F + 0.884), 'cream', skip='z')
for d in (-1, 1):
    props.rod((-7.25, 3.9, F + 0.885), (-7.0, 3.9 + d * 0.08, F + 0.885), 0.008, 'steel', sides=3)
props.block((-8.35, 3.55, F), (-6.95, 4.45, F + 0.87))
# The dummy in a wedding dress.
DX, DY = -6.95, 2.55
form(props, DX, DY, F, 'white', turn=-90, skirts=False)
props.lathe((DX, DY, F), [(0.50, 0.02), (0.36, 0.40), (0.24, 0.75), (0.15, 1.02)], 'white', 12)
small.lathe((DX, DY, F), [(0.162, 0.99), (0.167, 1.04)], 'cream', 10)
for dy in (-1, 1):
    props.lathe((DX, DY + dy * 0.19, F + 1.33), [(0.03, 0.0), (0.085, 0.06), (0.07, 0.12), (0.01, 0.14)], 'white', 8)
props.block((DX - 0.45, DY - 0.45, F), (DX + 0.45, DY + 0.45, F + 1.7))
# A shelf with a radio, spools and tins over the machines.
props.box((X0, 1.0, F + 1.50), (X0 + 0.24, 2.0, F + 1.53), 'wood')
props.box((X0 + 0.02, 1.12, F + 1.53), (X0 + 0.19, 1.52, F + 1.76), 'brown', skip='z')
props.box((X0 + 0.19, 1.15, F + 1.57), (X0 + 0.195, 1.32, F + 1.72), 'black', skip='x')
props.box((X0 + 0.19, 1.36, F + 1.63), (X0 + 0.195, 1.49, F + 1.70), 'cream', skip='x')
props.rod((X0 + 0.08, 1.45, F + 1.76), (X0 + 0.04, 1.62, F + 2.08), 0.006, 'steel', sides=3)
for k, colour in enumerate(('red', 'yellow', 'white', 'green', 'blue')):
    props.rod((X0 + 0.12, 1.62 + k * 0.08, F + 1.53), (X0 + 0.12, 1.62 + k * 0.08, F + 1.62), 0.028, colour, sides=7, caps=True)
props.sign('call', (-9.19 - 0.40, -0.75, F + 1.55), (1, 0, 0), 0.34, 0.26)

# The actor waits on a chair by the mirror.
chair(3.45, 1.85, 160)


# ---- 12. Lamps: green shades on long flexes.
def lamp(x, y, z, top):
    props.rod((x, y, z + 0.16), (x, y, top), 0.008, 'black', sides=3)
    props.lathe((x, y, z), [(0.22, 0.0), (0.03, 0.19)], 'green', 8)
    props.flat([(x + 0.22 * math.cos(k), y + 0.22 * math.sin(k), z + 0.002) for k in np.arange(8) * math.pi / 4 + math.pi / 8], 'glow', (0, 0, -1), glow=True)


for x in (-4.6, -1.3, 2.1, 5.5):
    lamp(x, 1.2, G + 1.9, C)
for x in (-4.0, -0.4, 3.2, 6.6, 9.0):
    lamp(x, 4.95, UNDER - 0.42, UNDER)
for x, y in ((-7.9, 1.3), (-7.9, 4.2), (9.0, 0.8)):
    lamp(x, y, UNDER - 0.45, UNDER)
for x, y in ((-7.9, 1.2), (8.9, 1.2)):
    lamp(x, y, G + 2.5, C)

# The sign on the front of the house, between the awnings and the upper windows.
front_sign.box((-2.30, -2.54, -1.87), (3.55, -2.49, -0.89), 'darkwood', tint=(150, 150, 150))   # before the pillar between the shops
front_sign.face([(-2.25, -2.545, -1.83), (3.50, -2.545, -1.83), (3.50, -2.545, -0.93), (-2.25, -2.545, -0.93)],
                [(0, 0.5), (1, 0.5), (1, 0.375), (0, 0.375)], 'ar_chsigns', (150, 150, 150), toward=(0, -1, 0))

shell.make('ar_costume_shell')
clothes.make('ar_costume_rails')
props.make('ar_costume_things')
small.make('ar_costume_small')
panes.make('ar_costume_glass', glass=True)
front_sign.make('ar_costume_sign', outside=True)

# ---- 13. What the game must know.
# Openings, from outside the wall of the building to inside the wall of the room. The two shop doors, the two side doors, the glass of
# the two shop windows and the upper windows.
for x0, x1, front, back, _, _, door_x in BAYS:
    p.opening((door_x - 0.445, front, F), (door_x + 0.445, back + 0.05, DOOR_TOP))
    p.opening((x0 - 0.02, front - 0.035, F + 0.415), (x1 + 0.02, back + 0.2, BAY_TOP))
for dx in (-7.25, 8.75):
    p.opening((dx - 0.42, -2.29, F), (dx + 0.42, Y0 + 0.02, F + 2.07))
for x0, x1, z0, z1 in UPPER:
    p.opening((x0, -2.17 if x0 == 2.02 else -2.29, z0), (x1, Y0 + 0.02, z1))

p.street = p.world((4.07, -4.5, F + 0.3))[0]
# An occluder of the game, 20 by 8 m, fills the hall from the pavement to the ceiling and would hide everything in it.
p.map_lines.append('NoOccluder=1199.57, -1126.8, 31.2356')
g = lambda x, y, z=F: p.world((x, y, z + 0.5))[0]
p.goals = {'inside the east shop door': g(4.07, -0.7), 'inside the west shop door': g(-3.0, -0.6), 'at the counter': g(8.6, 1.6),
           'behind the counter': g(9.0, 3.4), 'the returns door': g(8.75, -1.2), 'at the mirror': g(1.55, 1.4),
           'among the hats': g(-2.7, 1.55), 'before the shoes': g(-4.55, 2.4), 'under COWBOYS': g(3.2, 4.85), 'at the horse': g(4.4, 0.5),
           'the sewing room': g(-7.6, 1.3), 'the delivery door': g(-7.25, -1.1), 'foot of the stair': g(-5.65, -0.75),
           'gallery, above ROME': g(-3.5, 4.85, G), 'gallery, west end': g(-7.6, 0.0, G), 'gallery, the grey coat': g(8.9, -0.2, G), 'gallery, east end': g(9.4, 4.9, G)}
EYES = [p.world(q)[0] for q in (
    (4.07, -0.6, F + 1.6), (-3.0, -0.4, F + 1.6), (8.6, 1.3, F + 1.6), (-0.6, 1.4, F + 1.6), (3.2, 4.8, F + 1.6), (-7.6, 1.0, F + 1.6),
    (-7.25, -1.0, F + 1.6), (8.75, -1.0, F + 1.6), (1.0, 3.9, F + 1.6), (-2.0, 4.9, G + 1.6), (4.5, 4.9, G + 1.6), (-7.8, -0.2, G + 1.6),
    (8.9, -0.1, G + 1.6), (6.4, 0.2, F + 1.6))]

music.add(p, 'radio', (X0 + 0.22, 1.32, F + 1.65), 'K-DST', hours=(9, 18), volume=0.3, reach=10)


# ---- 14. People. Heights: the point of a person is one metre above the floor under him.
def at(x, y):
    return '%.2f,%.2f,%.2f' % tuple(p.world((x, y, F + 1.0))[0])


p.explain('floor: a hole of', 'on floor 2 this is the open middle of the hall, which the gallery goes around behind a solid rail')
p.explain('floor: people fall through a hole of', 'on floor 2 this is the open middle of the hall, which the gallery goes around behind a solid rail')
# The pictures of the check have no pavement and no street. These gaps and this slit were looked at one by one.
p.explain('gap: one sees outside through a gap near (1194.', 'it is the street seen through the glass of the west shop window, at pavement height')
p.explain('gap: one sees outside through a gap near (1198.', 'it is the street seen through the angled glass next to the west shop door')
p.explain('gap: one sees outside through a gap near (1203.', 'it is the street seen through the glass of the east shop window, at pavement height')
p.explain('slit: the wall is open near (1208.', 'the steel leaf stands 12 cm behind the painted one, so a view along the wall goes past the old jamb')
PEOPLE = [  # (model, point, direction of looking, animation)
    (57, (8.65, 3.45), (-0.2, -1), 'COP_AMBIENT, Coplook_think'),      # the owner, behind the counter
    (10, (-8.65, 0.20), (-1, 0), 'INT_OFFICE, OFF_Sit_Type_Loop'),     # the tailor at the first machine
    (20, (3.45, 1.85), (-0.94, 0.34), 'INT_OFFICE, OFF_Sit_Bored_Loop')]  # the actor who waits by the mirror
p.ini = '\n[Crowd.CostumeHouseLS]\nCenter=%s\nRadius=45\n' % at(0.6, 2.0) + ''.join(
    'Ped%d=%d, %s, %.0f\nPed%dAnim=%s\n' % (n, model, at(*xy), life.heading(p, d), n, anim)
    for n, (model, xy, d, anim) in enumerate(PEOPLE, 1))

DOORS = ()

# ---- pictures
VIEWS = {
    'outside': ((-4.0, -17.0, F + 3.2), (0.6, -2.0, F + 2.8), 70),
    'outside_left': ((-13.0, -9.0, F + 2.2), (-2.0, -2.0, F + 2.0), 75),
    'entry': ((4.1, -0.9, F + 1.75), (-1.0, 4.0, F + 1.6), 85),
    'west_door': ((-3.0, -0.7, F + 1.75), (3.0, 4.5, F + 1.4), 85),
    'rails': ((-4.6, 0.2, F + 1.75), (4.0, 5.6, F + 1.5), 75),
    'counter': ((7.9, 0.1, F + 1.75), (9.3, 3.6, F + 0.95), 75),
    'mirror': ((2.5, 0.2, F + 1.75), (1.4, 3.4, F + 0.95), 75),
    'horse': ((3.6, -0.9, F + 1.7), (6.0, 2.8, F + 0.9), 75),
    'hats_shoes': ((-0.9, 0.2, F + 1.7), (-4.6, 2.9, F + 0.8), 75),
    'sewing': ((-6.75, -1.5, F + 1.75), (-8.9, 3.0, F + 0.9), 85),
    'sewing_back': ((-7.3, 5.3, F + 1.7), (-8.2, 0.5, F + 0.9), 85),
    'from_gallery': ((-5.6, 4.7, G + 1.65), (3.0, 0.0, F + 1.0), 85),
    'gallery_rail': ((-5.6, 4.85, G + 1.65), (4.0, 5.9, G + 0.9), 80),
    'gallery_west': ((-7.0, 3.9, G + 1.65), (-8.4, -1.0, G + 0.8), 85),
    'coat': ((7.0, -0.65, G + 1.65), (8.2, -0.6, G + 1.15), 80),
    'back_to_door': ((2.4, 0.3, F + 1.75), (3.6, -2.0, F + 1.9), 100),
    'windows': ((4.9, -4.6, F + 1.6), (1.5, 0.5, F + 1.0), 75),
    'window_left': ((-5.0, -4.4, F + 1.6), (-2.6, 0.5, F + 1.1), 75),
    'label': ((7.55, -0.4, G + 1.45), (8.15, -0.4, G + 1.22), 50),
}


def shot(name, size=(1600, 1000), swings=None, people=True):
    import film
    eye, target, fov = VIEWS[name]
    names = {57: 'omori', 10: 'bfost', 20: 'bmyri'}
    extra = [film.person(names[model], p.world((*xy, F))[0], p.world((xy[0] + d[0], xy[1] + d[1], F + 1.0))[0]) for model, xy, d, _ in PEOPLE] if people else []
    return scene.picture(p.things() + extra, p.world(eye)[0], p.world(target)[0], size, fov, swings=swings)


def progress():
    out = Image.new('RGB', (1600, 1350))
    for i, name in enumerate(('outside', 'entry', 'rails', 'from_gallery', 'counter', 'sewing')):
        out.paste(shot(name).resize((800, 450), Image.LANCZOS), (800 * (i % 2), 450 * (i // 2)))
    return out


def plan():
    z = p.building.position[2]
    out = Image.new('RGB', (2200, 2000))
    for i, (cut_at, look) in enumerate(((UNDER - 0.25, F), (G + 2.3, G))):
        eye = p.world((0.6, 2.1, look + 17))[0]
        image = scene.picture(p.things(), eye, p.world((0.6, 2.11, look))[0], (2200, 1000), 68, cut=z + cut_at, swings=p)
        out.paste(image, (0, 1000 * i))
    return out


if __name__ == '__main__':
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name)
    if 'views' in sys.argv:
        for name in sys.argv[sys.argv.index('views') + 1:] or list(VIEWS):
            shot(name).save(os.path.join(out, 'view_%s.png' % name))
    elif 'plan' in sys.argv:
        p.save()
        plan().save(os.path.join(out, 'plan.png'))
    elif 'progress' in sys.argv:
        progress().save(os.path.join(out, 'progress.png'))
    else:
        problems = p.check(EYES, DOORS)
        print('\n'.join(problems) or 'every check passed')
        print(p.save(), 'zone:', getattr(p, 'zone_numbers', 'none'))
