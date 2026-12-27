"""The workshop of an organ builder in Doherty: the corner of an old brick works, two streets south of CJ's garage.

Nobody could ever enter the building (tempobj_sfs03). We take the north-east corner of its ground, 15 x 9.75 m, with the two
painted doors there, and make the small windows high up in those walls real. A nearly finished church organ stands against the
back wall and almost touches the ceiling. Its bellows are open beside it, the pipe racks are along the west wall, and a loft
with leather and felt is over the voicing bench and the corner for the breaks.

The room frame: x goes east from the inner face of the west wall, y goes north from the inner face of the back wall, h is the
height over our floor. The building is not turned."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import assets
import cut
import dff
import film
import life
import scene
import sets
import stairs
import txd
from place import Place

p = Place('OrganBuilderSF', 'tempobj_sfs03', (-2061.6, -16.2), 100520)
B = p.building
assert np.allclose(B.rows, np.eye(3)), 'the building is turned now, and the room frame has to follow'

# ------------------------------------------------------------------------------------------------------------- the room frame
ORIGIN = np.array([-2061.75, -3.50, 34.38])     # the inner south-west corner of the floor; the yard is at 34.32
W, D, H = 15.0, 9.75, 6.0
NORTH_OUT = 10.04                               # the outer face of the north wall (the brick panels between the pilasters)
EAST_OUT = 15.25                                # the same of the east wall
NICHE_BACK, NICHE_EAST = 9.53, 14.74            # the painted doors of the building are set back into the wall this far
NICHE_N = (5.62, 7.54)                          # the north door niche along x
NICHE_E = (3.15, 5.06)                          # the east door niche along y
NICHE_H = 2.82
SILL, HEAD = 3.02, 4.66                         # the painted small windows
NORTH_WINDOWS = ((1.04, 2.71), (3.32, 5.05), (5.63, 7.40), (8.70, 10.39), (11.03, 12.64), (13.18, 14.93))
EAST_WINDOWS = ((0.29, 1.98), (3.29, 5.06), (5.64, 7.38), (7.97, 9.66))
LOFT_X, LOFT_H = 10.7, 2.75                     # the loft is east of LOFT_X, which meets the north wall between two windows
STAIR = (7.1, LOFT_X, 0.0, 1.2)                 # x of the foot and of the top, and its two sides
STEPS = 16


def L(x, y, h=0.0):
    """A point of the room in the frame of the building."""
    return ORIGIN - B.position + (x, y, h)


def Wd(x, y, h=0.0):
    return p.world(L(x, y, h))[0]


def font(name, size):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


rng = random.Random(1889)

# ------------------------------------------------------------------------------------------------------------- textures
for name, archive in (('des_brick1', 'cxref_savhus'), ('floorboard256128', 'pirateship01'), ('cj_wood1', 'contachou1_lae2'),
                      ('cj_white_wall2', 'genintint711_1'), ('metalic_64', 'contachou1_lae2'), ('a51_glass', 'a51_alpha')):
    p.texture(name, like=(archive, name))
sets.glass(p)
WHITE_BRICK, GRAIN = 'or_white', 'or_grain'
BRICK, FLOOR, WOOD, PLAIN, STEEL, BOARDS = 'des_brick1', 'floorboard256128', 'cj_wood1', 'cj_white_wall2', 'metalic_64', 'or_boards'


def tin_picture():
    """The skin of a tin pipe with its highlight painted in: dark edges, a broad light and a narrow white streak."""
    u = np.linspace(0, 1, 64)
    shade = 92 + 92 * np.clip(1 - np.abs(u - 0.42) / 0.5, 0, 1) + 70 * np.clip(1 - np.abs(u - 0.34) / 0.07, 0, 1) \
        + 34 * np.clip(1 - np.abs(u - 0.68) / 0.06, 0, 1)
    noise = np.random.default_rng(5).normal(0, 2.2, (64, 64))
    a = np.clip(shade[None, :] + noise, 0, 255)
    return Image.fromarray(np.stack([a * 0.97, a * 0.99, a * 1.03], 2).clip(0, 255).astype(np.uint8))


p.texture('or_tin', tin_picture(), plain=True)


def game_picture(archive, name):
    return txd.decode(txd.find(archive, name)).convert('RGB').resize((128, 128), Image.LANCZOS)


def whitewashed():
    a = np.asarray(game_picture('cxref_savhus', 'des_brick1'), float)
    grey = a.mean(2, keepdims=True)
    return Image.fromarray((grey * 0.34 + np.array((168, 162, 148))).clip(0, 255).astype(np.uint8))


def old_boards():
    a = np.asarray(game_picture('cunte_house1', 'darkplanks1'), float)
    return Image.fromarray((a * 0.3 + a.mean(2, keepdims=True) * np.array((0.78, 0.7, 0.6))).clip(0, 255).astype(np.uint8))


def grain():
    """Leather and felt: a light mottled surface, which each face tints."""
    g = np.random.default_rng(11)
    big = np.asarray(Image.fromarray((g.random((10, 10)) * 255).astype(np.uint8)).resize((64, 64), Image.BICUBIC), float)
    a = 214 + (big - 128) * 0.28 + g.normal(0, 9, (64, 64))
    return Image.fromarray(np.stack([a, a, a], 2).clip(0, 255).astype(np.uint8))


p.texture('or_white', whitewashed(), plain=True)
p.texture('or_boards', old_boards(), plain=True)
p.texture('or_grain', grain(), plain=True)


def keys_picture():
    """One octave and a half of keys, which repeats along a keyboard."""
    im = Image.new('RGB', (256, 64), (232, 226, 206))
    d = ImageDraw.Draw(im)
    w = 256 / 14
    for i in range(15):
        d.line((i * w, 0, i * w, 64), fill=(90, 80, 68), width=2)
    for i in range(14):
        if i % 7 not in (2, 6):
            d.rectangle(((i + 0.66) * w, 0, (i + 1.34) * w, 40), fill=(28, 24, 22))
    d.rectangle((0, 58, 256, 64), fill=(188, 178, 156))
    return im


p.texture('or_keys', keys_picture(), plain=True)


def shavings_picture():
    """Curls of wood on the floor, with nothing between them."""
    im = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for _ in range(110):
        x, y = 64 + rng.gauss(0, 30), 64 + rng.gauss(0, 30)
        if not (6 < x < 122 and 6 < y < 122):
            continue
        r = rng.uniform(2, 4.5)
        a = rng.uniform(0, 360)
        c = rng.choice(((206, 166, 108), (180, 136, 82), (218, 182, 126), (150, 108, 66)))
        d.arc((x - r, y - r, x + r, y + r), a, a + rng.uniform(160, 320), fill=(*c, 255), width=rng.choice((1, 2)))
    return im


p.texture('or_shavings', shavings_picture(), plain=True)

# All papers and labels are on one sheet. SHEET: name -> (left, top, right, bottom) in pixels.
SW, SH = 1024, 1024
sheet = Image.new('RGB', (SW, SH), (128, 128, 128))
SHEET = {}
INK = (40, 34, 30)


def area(name, box, back):
    SHEET[name] = box
    d = ImageDraw.Draw(sheet)
    d.rectangle((box[0], box[1], box[2] - 1, box[3] - 1), fill=back)
    return d


def write(d, box, text, face, size, y, fill=INK, x=None, anchor='mm'):
    width = box[2] - box[0]
    while d.textlength(text, font=font(face, size)) > width * (0.90 if x is None else 0.94):
        size -= 1
    d.text(((box[0] + box[2]) / 2 if x is None else box[0] + x, box[1] + y), text, font=font(face, size), fill=fill, anchor=anchor)


# The list of every organ that left the house: a painted board.
box = (0, 0, 512, 640)
d = area('list', box, (44, 32, 24))
d.rectangle((8, 8, 503, 631), outline=(188, 158, 92), width=4)
GOLD, PALE = (222, 192, 118), (232, 222, 196)
write(d, box, 'ORGANS THAT LEFT THIS HOUSE', 'timesbd', 34, 44, GOLD)
write(d, box, 'E. VOGEL & SON,  SAN FIERRO,  SINCE 1889', 'times', 22, 78, GOLD)
ROWS = (('1889', 'St. Brendan', 'San Fierro'), ('1894', 'Chapel of the Sea', 'Bayside'), ('1902', 'First Lutheran', 'Blueberry'),
        ('1907', 'Holy Cross', 'Los Santos'), ('1913', 'Grange Hall', 'Montgomery'), ('1921', "St. Anne", 'Palomino Creek'),
        ('1928', 'Methodist Church', 'Dillimore'), ('1936', 'Our Lady of the Pines', 'Angel Pine'), ('1949', 'Desert Mission', 'El Quebrados'),
        ('1955', 'Baptist Church', 'Fort Carson'), ('1963', 'All Saints', 'Las Venturas'), ('1970', 'St. Michael', 'Las Barrancas'),
        ('1979', 'a small one, four stops', ''), ('1983', 'Seamen\'s Church', 'San Fierro'), ('1988', 'Trinity', 'Las Payasadas'))
for i, (year, church, town) in enumerate(ROWS):
    y = 122 + i * 33
    write(d, box, year, 'times', 23, y, PALE, x=28, anchor='lm')
    write(d, box, church, 'timesi' if not town else 'times', 23, y, PALE, x=94, anchor='lm')
    if town:
        write(d, box, town, 'times', 23, y, PALE, x=486, anchor='rm')

# Drawings of the organ and of pipes, in ink on old paper.
PAPER = (222, 210, 176)


def drawing(name, box, title, kind):
    d = area(name, box, PAPER)
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    line = (72, 58, 46)
    if kind == 'front':
        base = y0 + h - 70
        d.rectangle((x0 + 30, base - 80, x1 - 30, base), outline=line, width=2)
        for k in range(4):
            d.rectangle((x0 + 40 + k * (w - 90) / 4, base - 68, x0 + 30 + (k + 1) * (w - 90) / 4, base - 12), outline=line)
        for left, right, top in ((0.08, 0.30, 0.20), (0.34, 0.66, 0.07), (0.70, 0.92, 0.20)):
            d.rectangle((x0 + left * w, y0 + top * h, x0 + right * w, base - 80), outline=line, width=2)
            n = int((right - left) * w / 12)
            for i in range(n):
                x = x0 + left * w + 6 + i * 12
                t = y0 + top * h + 12 + abs(i - (n - 1) / 2) * 7
                d.rectangle((x - 3, t, x + 3, base - 96), outline=line)
                d.line((x - 3, base - 96, x, base - 82), fill=line)
                d.line((x + 3, base - 96, x, base - 82), fill=line)
        d.line((x0 + 30, base + 18, x1 - 30, base + 18), fill=line)
        for x in (x0 + 30, x1 - 30):
            d.line((x, base + 10, x, base + 26), fill=line)
        d.text(((x0 + x1) / 2, base + 30), '5.20 m', font=font('segoepr', 16), fill=line, anchor='mm')
    elif kind == 'pipes':
        for i in range(8):
            x, top = x0 + 30 + i * (w - 60) / 8, y0 + 40 + i * 17
            d.rectangle((x, top, x + 14, y1 - 90), outline=line, width=2)
            d.polygon([(x, y1 - 90), (x + 14, y1 - 90), (x + 7, y1 - 55)], outline=line)
            d.line((x + 2, y1 - 98, x + 12, y1 - 98), fill=line, width=3)
            d.text((x + 7, y1 - 44), 'CDEFGABC'[i], font=font('segoepr', 14), fill=line, anchor='mm')
    else:  # the section of the bellows
        cy = y0 + h / 2 - 10
        d.line((x0 + 30, cy + 50, x1 - 30, cy + 50), fill=line, width=4)
        d.line((x0 + 30, cy + 40, x1 - 30, cy - 60), fill=line, width=4)
        for k in range(3):
            a, b = 0.3 + 0.2 * k, 0.4 + 0.2 * k
            xa, xb = x0 + 30 + (w - 60) * a, x0 + 30 + (w - 60) * b
            d.line((xa, cy + 50, xb, cy + 40 - 100 * b), fill=line, width=2)
        d.arc((x0 + 40, cy - 10, x0 + 140, cy + 90), 300, 360, fill=line, width=2)
        d.text((x0 + 160, cy + 12), '14°', font=font('segoepr', 16), fill=line, anchor='mm')
    write(d, box, title, 'segoepr', 20, h - 18, line)


drawing('plan1', (512, 0, 1024, 400), 'Opus 74  -  the front, for Father Doyle', 'front')
drawing('plan2', (512, 400, 768, 720), 'Principal 8\'  -  lengths', 'pipes')
drawing('plan3', (768, 400, 1024, 720), 'wind: two folds', 'bellows')

# The note on the console, in handwriting. It is the one joke.
box = (0, 640, 384, 880)
d = area('note', box, (238, 232, 210))
for text, size, y, fill in (('Please do NOT play.', 44, 48, (150, 36, 30)), ('212 pipes are not voiced.', 30, 110, INK),
                            ('And it is not paid for.', 30, 150, INK), ('Yes, this means you, Father.', 29, 205, (30, 40, 100))):
    write(d, box, text, 'segoepr', size, y, fill)

# The labels of the stop knobs, with invented names.
STOPS = ("Bourdon 16'", "Principal 8'", "Vox Junia 8'", "Harbor Flute 8'", "Gambe 8'", "Fog Reed 16'", "Octave 4'", "Cypress Flute 4'",
         "Night Horn 2'", "Mixture IV", "Bay Clarion 8'", "Tremolo")
for i, stop in enumerate(STOPS):
    box = (384 + (i % 2) * 128, 720 + (i // 2) * 44, 384 + (i % 2) * 128 + 128, 720 + (i // 2) * 44 + 40)
    d = area('stop%d' % i, box, (240, 234, 214))
    write(d, box, stop, 'timesbd', 22, 20)

# Small cards.
box = (640, 720, 1024, 816)
d = area('silence', box, (230, 224, 204))
write(d, box, 'QUIET, PLEASE', 'timesbd', 42, 34, (130, 34, 28))
write(d, box, 'WHEN WE ARE VOICING', 'timesbd', 26, 72)
box = (640, 816, 1024, 912)
d = area('june', box, (150, 156, 160))
write(d, box, "June   a'   1979", 'segoepr', 46, 48, (236, 240, 244))
box = (0, 880, 384, 960)
d = area('leave', box, (232, 220, 180))
write(d, box, 'do not move this one', 'segoepr', 30, 40, INK)
box = (640, 912, 1024, 1008)
d = area('labels', box, (222, 210, 176))
write(d, box, 'TIN 75  -  LEAD 25', 'arialbd', 36, 48)
box = (0, 962, 380, 1022)
d = area('crate', box, (214, 190, 150))
write(d, box, "ST. BRIGID'S CHURCH", 'arialbd', 28, 20)
write(d, box, 'ANGEL PINE  -  FRAGILE', 'arialbd', 22, 45, (140, 34, 28))
box = (388, 642, 508, 718)
d = area('unpaid', box, (236, 232, 220))
write(d, box, 'SECOND NOTICE', 'arialbd', 16, 24, (150, 34, 28))
write(d, box, 'balance due', 'times', 17, 52)
p.texture('or_papers', sheet)

# The painted board beside the door, in the street.
board = Image.new('RGB', (256, 128), (44, 32, 24))
d = ImageDraw.Draw(board)
d.rectangle((4, 4, 251, 123), outline=(188, 158, 92), width=3)
for text, size, y in (('E. VOGEL & SON', 30, 34), ('ORGAN BUILDERS', 26, 70), ('SINCE 1889', 18, 102)):
    write(d, (0, 0, 256, 128), text, 'timesbd', size, y, (232, 204, 130))
p.texture('or_sign', board, plain=True)


def rug_picture():
    im = Image.new('RGB', (128, 128), (110, 34, 30))
    d = ImageDraw.Draw(im)
    for inset, colour in ((3, (206, 172, 112)), (10, (44, 40, 66)), (19, (206, 172, 112)), (23, (128, 42, 34))):
        d.rectangle((inset, inset, 127 - inset, 127 - inset), outline=colour, width=4)
    for x in (44, 64, 84):
        d.polygon([(x, 48), (x + 9, 64), (x, 80), (x - 9, 64)], fill=(206, 172, 112), outline=(44, 40, 66))
    return im


p.texture('or_rug', rug_picture(), plain=True)

# The pipe with the name is scratched into its own metal: the letters on a piece of the tin skin.
scratch = tin_picture().resize((256, 64), Image.BICUBIC).rotate(0)
skin = np.asarray(tin_picture().rotate(90).resize((256, 64), Image.BICUBIC))
scratch = Image.fromarray(skin.copy())
d = ImageDraw.Draw(scratch)
d.text((129, 33), "June  a'", font=font('segoepr', 34), fill=(235, 238, 242), anchor='mm')
d.text((128, 32), "June  a'", font=font('segoepr', 34), fill=(46, 46, 52), anchor='mm')
p.texture('or_scratch', scratch)


# ------------------------------------------------------------------------------------------------------------- our meshes
class Model:
    """A mesh in the room frame."""

    def __init__(self):
        self.set = sets.Set(p, 'hall', L(0, 0, 0), -90, 0)
        self.m = self.set.mesh

    def paper(self, name, centre, width, facing, tilt=0.0, light=1.0):
        """A paper of the sheet, readable from the side `facing` (a direction). tilt: turned in its own plane, in degrees."""
        x0, y0, x1, y1 = SHEET[name]
        height = width * (y1 - y0) / (x1 - x0)
        n = np.asarray(facing, float)
        n /= np.linalg.norm(n)
        right = np.cross((0, 0, 1), n) if abs(n[2]) < 0.9 else np.array((1.0, 0, 0))
        right /= np.linalg.norm(right)
        up = np.cross(n, right)
        a = math.radians(tilt)
        right, up = right * math.cos(a) + up * math.sin(a), up * math.cos(a) - right * math.sin(a)
        c = np.asarray(centre, float)
        ring = [c + right * sx * width / 2 + up * sy * height / 2 for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        uv = [(x0 / SW, y1 / SH), (x1 / SW, y1 / SH), (x1 / SW, y0 / SH), (x0 / SW, y0 / SH)]
        self.m.face(ring, n, 'or_papers', uv=uv, light=light)

    def wall(self, axis, at, span, height, facing, texture, holes=(), tile=2.0, colour=(255, 255, 255), base=0.0, solid=True, thick=0.1):
        """An upright wall across `axis` (0 x, 1 y) that people see from `facing`. holes: (from, to, from h, to h)."""
        side = 1 - axis
        along = sorted({span[0], span[1], *(min(max(q, span[0]), span[1]) for h in holes for q in h[:2])})
        up = sorted({base, height, *(min(max(q, base), height) for h in holes for q in h[2:])})
        for s0, s1 in zip(along, along[1:]):
            for z0, z1 in zip(up, up[1:]):
                if any(h[0] <= (s0 + s1) / 2 <= h[1] and h[2] <= (z0 + z1) / 2 <= h[3] for h in holes):
                    continue
                c = np.full((4, 3), at, float)
                c[:, side] = [s0, s1, s1, s0]
                c[:, 2] = [z0, z0, z1, z1]
                n = np.zeros(3)
                n[axis] = facing
                self.m.face(c, n, texture, colour, tile=tile, light=0.93 if axis == 1 else 0.83)
                if solid:
                    low, high = c.min(0), c.max(0)
                    low[axis], high[axis] = sorted((at, at - facing * thick))
                    self.m.solid(low, high)

    def reveal(self, axis, hole, a, b, texture, colour=(255, 255, 255), floor=True, tile=2.0):
        """The faces inside a hole (from, to, from h, to h) through a wall between a and b of `axis`."""
        side = 1 - axis
        s0, s1, z0, z1 = hole
        for s, f in ((s0, 1), (s1, -1)):
            c = np.zeros((4, 3))
            c[:, axis] = [a, b, b, a]
            c[:, side] = s
            c[:, 2] = [z0, z0, z1, z1]
            n = np.zeros(3)
            n[side] = f
            self.m.face(c, n, texture, colour, tile=tile, light=0.8)
        for z, f in ((z0, 1), (z1, -1)):
            if z == z0 and not floor:
                continue
            c = np.zeros((4, 3))
            c[:, axis] = [a, a, b, b]
            c[:, side] = [s0, s1, s1, s0]
            c[:, 2] = z
            self.m.face(c, (0, 0, f), texture, colour, tile=tile, light=1.0 if f > 0 else 0.7)

    def pipe(self, x, y, z, length, radius, front=(0, 1, 0), foot=0.0, mouth=True, texture='or_tin', colour=(255, 255, 255), sides=7,
             cap=False):
        """A standing round pipe: its foot from z up to z + foot, then the body of `length`. Only the faces that someone on
        the side `front` can see are built. The highlight of the texture is in the middle of the front."""
        f = math.atan2(front[1], front[0])
        step = 2 * math.pi / sides
        z0, z1 = z + foot, z + foot + length
        half = math.radians(115)
        angles = np.linspace(-half, half, max(int(round(2 * half / step)), 3) + 1)
        for a, b in zip(angles, angles[1:]):
            pa, pb = (np.array((math.cos(f + q), math.sin(f + q), 0)) for q in (a, b))
            u0, u1 = (a + half) / (2 * half), (b + half) / (2 * half)
            base = np.array((x, y, 0.0))
            ring = [base + pa * radius + (0, 0, z0), base + pb * radius + (0, 0, z0), base + pb * radius + (0, 0, z1), base + pa * radius + (0, 0, z1)]
            self.m.face(ring, pa + pb, texture, colour, uv=[(u0, 1), (u1, 1), (u1, 0), (u0, 0)], light=1.0)
            if foot:
                tip = radius * 0.28
                ring = [base + pa * tip + (0, 0, z), base + pb * tip + (0, 0, z), base + pb * radius + (0, 0, z0), base + pa * radius + (0, 0, z0)]
                self.m.face(ring, pa + pb, texture, colour, uv=[(u0, 1), (u1, 1), (u1, 0), (u0, 0)], light=0.82)
        # the dark inside, which shows at the open top
        if cap:
            ring = [(x + math.cos(k * step) * radius, y + math.sin(k * step) * radius, z1 - 0.004) for k in range(sides)]
            self.m.face(ring, (0, 0, 1), PLAIN, (62, 62, 68), light=1.0)
        if mouth:
            out = np.array((math.cos(f), math.sin(f), 0.0))
            right = np.array((-math.sin(f), math.cos(f), 0.0))
            c = np.array((x, y, z0)) + out * (radius * 1.015)
            w, h = radius * 1.05, min(radius * 0.55, 0.06)
            self.m.face([c - right * w / 2, c + right * w / 2, c + right * w / 2 + (0, 0, h), c - right * w / 2 + (0, 0, h)], out, PLAIN,
                        (34, 30, 30), light=1.0)

    def disc(self, centre, radius, normal, texture, colour, sides=8):
        n = np.asarray(normal, float)
        n /= np.linalg.norm(n)
        a = np.cross(n, (0, 0, 1) if abs(n[2]) < 0.9 else (1, 0, 0))
        a /= np.linalg.norm(a)
        b = np.cross(n, a)
        ring = [np.asarray(centre) + a * math.cos(k) * radius + b * math.sin(k) * radius for k in np.arange(sides) * 2 * math.pi / sides]
        self.m.face(ring, n, texture, colour, tile=0.5, light=1.0)

    def lathe(self, x, y, profile, texture, colour, sides=10):
        """A round thing from (radius, h) points from the bottom up."""
        for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
            for k in range(sides):
                a, b = k * 2 * math.pi / sides, (k + 1) * 2 * math.pi / sides
                ring = [(x + math.cos(a) * r0, y + math.sin(a) * r0, z0), (x + math.cos(b) * r0, y + math.sin(b) * r0, z0),
                        (x + math.cos(b) * r1, y + math.sin(b) * r1, z1), (x + math.cos(a) * r1, y + math.sin(a) * r1, z1)]
                n = np.cross(np.subtract(ring[1], ring[0]), np.subtract(ring[3], ring[0]))
                if not np.linalg.norm(n):
                    n = np.cross(np.subtract(ring[2], ring[0]), np.subtract(ring[3], ring[0]))
                out = np.array((math.cos((a + b) / 2), math.sin((a + b) / 2), 0.0))
                if n @ out < 0 or (abs(z1 - z0) < 1e-6 and n[2] * (r0 - r1) < 0):
                    n = -n
                self.m.face(ring, n, texture, colour, tile=0.5, light=0.75 + 0.25 * max(out @ (-0.4, 0.9, 0), 0))

    def make(self, glass=False):
        self.m.make(glass=glass)


shell, organ, stuff, clear = Model(), Model(), Model(), Model()
OAK, OAK_DARK, OAK_LIGHT = (158, 108, 70), (104, 70, 48), (206, 160, 108)

# ------------------------------------------------------------------------------------------------------------- the shell
m = shell.m
BRICKS = (232, 214, 204)
BRICK_TILE = 1.1                                # metres for one repeat: bricks of about 22 x 7 cm
# floor and ceiling
m.face([(0, 0, 0), (W, 0, 0), (W, D, 0), (0, D, 0)], (0, 0, 1), FLOOR, (236, 222, 204), tile=2.4)
m.solid((0, 0, -0.16), (W, D, 0.0))
m.face([(0, 0, H), (W, 0, H), (W, D, H), (0, D, H)], (0, 0, -1), BOARDS, (206, 194, 180), tile=2.0, light=0.8)
m.solid((0, 0, H), (W, D, H + 0.1))
for y in (2.55, 4.95, 7.35):
    m.box((0.0, y - 0.09, H - 0.24), (W, y + 0.09, H - 0.002), BOARDS, (112, 82, 62), tile=1.5, skip='xXZ')

north_holes = [(a, b, SILL, HEAD) for a, b in NORTH_WINDOWS] + [(*NICHE_N, 0, NICHE_H)]
east_holes = [(a, b, SILL, HEAD) for a, b in EAST_WINDOWS] + [(*NICHE_E, 0, NICHE_H)]
# brick to the loft height, whitewashed brick above
for axis, at, span, facing, holes in ((1, 0.0, (0, W), 1, ()), (0, 0.0, (0, D), 1, ()), (1, D, (0, W), -1, north_holes),
                                      (0, W, (0, D), -1, east_holes)):
    shell.wall(axis, at, span, LOFT_H, facing, BRICK, holes, tile=BRICK_TILE, colour=BRICKS)
    shell.wall(axis, at, span, H, facing, WHITE_BRICK, holes, tile=BRICK_TILE, colour=(246, 240, 226), base=LOFT_H)

# The windows: deep brick reveals, a stone sill, and a steel frame with small panes, as the painted ones had.
STEEL_WINDOW = (78, 82, 80)


def window(axis, a, b):
    """axis 1: in the north wall, from x a to b. axis 0: in the east wall, from y a to b."""
    inner, outer = (D, NORTH_OUT) if axis == 1 else (W, EAST_OUT)
    hole = (a, b, SILL, HEAD)
    shell.reveal(axis, hole, inner, outer + 0.004, WHITE_BRICK, (226, 218, 204))

    def bar(s0, s1, z0, z1, depth=0.05):
        low, high = [0, 0, z0], [0, 0, z1]
        low[1 - axis], high[1 - axis] = s0, s1
        low[axis], high[axis] = outer - 0.11, outer - 0.11 + depth
        m.box(tuple(low), tuple(high), STEEL, STEEL_WINDOW)

    bar(a, a + 0.05, SILL, HEAD)
    bar(b - 0.05, b, SILL, HEAD)
    bar(a, b, SILL, SILL + 0.05)
    bar(a, b, HEAD - 0.05, HEAD)
    for i in range(1, 4):
        s = a + (b - a) * i / 4
        bar(s - 0.012, s + 0.012, SILL + 0.05, HEAD - 0.05, 0.03)
    for i in range(1, 4):
        z = SILL + (HEAD - SILL) * i / 4
        bar(a + 0.05, b - 0.05, z - 0.012, z + 0.012, 0.024)
    at = outer - 0.085
    ring = [(a, at, SILL), (b, at, SILL), (b, at, HEAD), (a, at, HEAD)] if axis == 1 else [(at, a, SILL), (at, b, SILL), (at, b, HEAD), (at, a, HEAD)]
    clear.m.face(ring, (0, -1, 0) if axis == 1 else (-1, 0, 0), 'a51_glass', fit=True)
    low, high = [0, 0, SILL], [0, 0, HEAD]
    low[1 - axis], high[1 - axis], low[axis], high[axis] = a, b, at - 0.02, at + 0.02
    m.solid(tuple(low), tuple(high))
    low[axis], high[axis] = inner, outer
    p.opening(tuple(L(*low)), tuple(L(*high)), axis)


for a, b in NORTH_WINDOWS:
    window(1, a, b)
for a, b in EAST_WINDOWS:
    window(0, a, b)

# The two doors, in wooden fronts that fill the niches of the painted doors.
FRONT_WOOD = (112, 84, 62)


def door_front(axis, niche, door_hole, plane, inner_wall, outer):
    """plane: the middle of the door leaf. A wooden front from 7 cm inside of it to 3 cm outside, with the hole of the door
    and a fanlight above."""
    a, b = plane - 0.07, plane + 0.03
    s0, s1 = door_hole
    fan = (s0, s1, 2.20, 2.72)
    wide = (niche[0] - 0.17, niche[1] + 0.17)
    holes = [(s0, s1, 0.0, 2.07), fan]
    shell.wall(axis, a, wide, NICHE_H + 0.13, -1, BOARDS, holes, tile=1.4, colour=(188, 146, 110), solid=False)
    shell.wall(axis, b, (niche[0] - 0.02, niche[1] + 0.02), NICHE_H + 0.02, 1, BOARDS, holes, tile=1.4, colour=(150, 118, 92), solid=False)
    for hole in holes:
        shell.reveal(axis, hole, a, b, WOOD, FRONT_WOOD, floor=hole[2] > 0, tile=1.0)

    def block(t0, t1, z0, z1, d0=a, d1=b):
        low, high = [0, 0, z0], [0, 0, z1]
        low[1 - axis], high[1 - axis], low[axis], high[axis] = t0, t1, d0, d1
        return tuple(low), tuple(high)

    for t0, t1, z0, z1 in ((wide[0], s0, 0, NICHE_H + 0.13), (s1, wide[1], 0, NICHE_H + 0.13), (s0, s1, 2.07, 2.20),
                           (s0, s1, 2.72, NICHE_H + 0.13)):
        m.solid(*block(t0, t1, z0, z1))
    # the sides of the front where it stands before the wall, and its top
    for s, f in ((wide[0], -1), (wide[1], 1)):
        c = np.zeros((4, 3))
        c[:, axis] = [a, inner_wall, inner_wall, a]
        c[:, 1 - axis] = s
        c[:, 2] = [0, 0, NICHE_H + 0.13, NICHE_H + 0.13]
        n = np.zeros(3)
        n[1 - axis] = f
        m.face(c, n, WOOD, FRONT_WOOD, light=0.85)
        m.solid(*block(min(s, s - f * 0.04), max(s, s - f * 0.04), 0, NICHE_H + 0.13, a, inner_wall))
    low, high = block(*wide, NICHE_H + 0.13, NICHE_H + 0.13, a, inner_wall)
    m.face([(low[0], low[1], low[2]), (high[0], low[1], low[2]), (high[0], high[1], low[2]), (low[0], high[1], low[2])], (0, 0, 1),
           WOOD, FRONT_WOOD)
    m.solid(*block(niche[0], niche[1], NICHE_H, NICHE_H + 0.05, b, inner_wall + 0.1))
    # the fanlight
    mid = plane
    z0, z1 = fan[2], fan[3]
    ring = []
    for s, z in ((s0, z0), (s1, z0), (s1, z1), (s0, z1)):
        q = [0, 0, z]
        q[axis], q[1 - axis] = mid, s
        ring.append(q)
    n = [0, 0, 0]
    n[axis] = -1
    clear.m.face(ring, n, 'a51_glass', fit=True)
    m.box(*block((s0 + s1) / 2 - 0.02, (s0 + s1) / 2 + 0.02, z0, z1, mid - 0.025, mid + 0.025), WOOD, FRONT_WOOD)
    m.solid(*block(s0, s1, z0, z1, mid - 0.02, mid + 0.02))
    low, high = block(s0, s1, 0.0, 2.07, a, outer)
    p.opening(tuple(L(*low)), tuple(L(*high)), axis)
    # The doorway once more, ending at the front: someone who looks down into it from outside sees the floor behind the door.
    low, high = block(s0, s1, 0.0, 2.07, a, b + 0.01)
    p.opening(tuple(L(*low)), tuple(L(*high)), axis)
    low, high = block(s0, s1, *fan[2:], a, b + 0.01)
    p.opening(tuple(L(*low)), tuple(L(*high)), axis)


PLANE_N, PLANE_E = NICHE_BACK - 0.03, NICHE_EAST - 0.03
DOOR_N = (5.66, 7.50)
DOOR_E = (3.66, 4.55)
door_front(1, NICHE_N, DOOR_N, PLANE_N, D, NORTH_OUT)
door_front(0, NICHE_E, DOOR_E, PLANE_E, W, EAST_OUT)
# ------------------------------------------------------------------------------------------------------------- the loft and the stair
BEAM = (120, 88, 62)
x0, x1, y0, y1 = STAIR
# the loft floor: boards on beams
m.face([(LOFT_X, 0, LOFT_H), (W, 0, LOFT_H), (W, D, LOFT_H), (LOFT_X, D, LOFT_H)], (0, 0, 1), FLOOR, (214, 196, 176), tile=2.4)
m.face([(LOFT_X, 0, LOFT_H - 0.2), (W, 0, LOFT_H - 0.2), (W, D, LOFT_H - 0.2), (LOFT_X, D, LOFT_H - 0.2)], (0, 0, -1), BOARDS,
       (150, 122, 100), tile=2.0)
m.face([(LOFT_X, 0, LOFT_H - 0.2), (LOFT_X, D, LOFT_H - 0.2), (LOFT_X, D, LOFT_H), (LOFT_X, 0, LOFT_H)], (-1, 0, 0), BOARDS, BEAM)
m.solid((LOFT_X, 0, LOFT_H - 0.2), (W, D, LOFT_H))
for y in (1.6, 3.4, 5.35, 7.1, 8.85):
    m.box((LOFT_X, y - 0.06, LOFT_H - 0.32), (W, y + 0.06, LOFT_H - 0.2), BOARDS, (112, 82, 62), skip='xXZ')
for x, y in ((LOFT_X + 0.09, 3.4),):
    m.box((x - 0.08, y - 0.08, 0), (x + 0.08, y + 0.08, LOFT_H - 0.2), BOARDS, BEAM, solid=True, skip='zZ')
# the rail of the loft, open at the top of the stair
for y in np.arange(y1 + 0.02, D - 0.02, 1.08):
    m.box((LOFT_X + 0.02, y, LOFT_H), (LOFT_X + 0.09, y + 0.07, LOFT_H + 1.0), WOOD, OAK_DARK, skip='z')
for z in (LOFT_H + 0.5, LOFT_H + 0.96):
    m.box((LOFT_X + 0.035, y1 + 0.02, z), (LOFT_X + 0.075, D, z + 0.06), WOOD, OAK)
m.solid((LOFT_X, y1 + 0.02, LOFT_H), (LOFT_X + 0.1, D, LOFT_H + 1.0))
# the stair along the back wall
rise, tread = LOFT_H / STEPS, (x1 - x0) / STEPS
for i in range(STEPS):
    a, b, z = x0 + i * tread, x0 + (i + 1) * tread, (i + 1) * rise
    m.box((a, y0 + 0.02, z - 0.05), (b + 0.03, y1, z), WOOD, OAK, faces={'Z': {'colour': (196, 150, 104)}})
    m.face([(a, y0 + 0.02, z - rise), (a, y1, z - rise), (a, y1, z - 0.05), (a, y0 + 0.02, z - 0.05)], (-1, 0, 0), WOOD, OAK_DARK)
    m.solid((a, y0, max(z - 2 * rise, 0)), (b, y1, z))
# the string board and the handrail on the open side
side = y1
ring = [(x0, side + 0.005, 0), (x0 + tread * 1.2, side + 0.005, 0), (x1, side + 0.005, LOFT_H - rise * 1.2), (x1, side + 0.005, LOFT_H),
        (x0, side + 0.005, rise)]
m.face(ring, (0, 1, 0), BOARDS, BEAM)
m.face([(px, side - 0.005, pz) for px, _, pz in ring], (0, -1, 0), BOARDS, BEAM, light=0.8)
# boards under the steps, so that the stair is closed from below
m.face([(x0 + tread * 1.2, y0 + 0.02, 0), (x1, y0 + 0.02, LOFT_H - rise * 1.2), (x1, side, LOFT_H - rise * 1.2), (x0 + tread * 1.2, side, 0)],
       (0.6, 0, -0.8), BOARDS, BEAM, light=0.7)
# The collision of the handrail is a thin upright face along the outer edge of the steps.
for i in range(STEPS):
    a, z = x0 + i * tread, (i + 1) * rise
    m.collision.add_faces(np.array([(a, side, z - rise), (a + tread, side, z), (a + tread, side, z + 0.95), (a, side, z + 0.95 - rise)], float),
                          np.array([(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)]), 4)
for i in range(0, STEPS, 3):
    a, z = x0 + i * tread + 0.08, (i + 1) * rise
    m.box((a, side - 0.05, z), (a + 0.05, side, z + 0.92), WOOD, OAK_DARK, skip='z')
organ.m.rod((x0 + 0.08, side - 0.025, rise + 0.92), (x1 + 0.02, side - 0.025, LOFT_H + 0.98), 0.035, WOOD, OAK, sides=6)

# ------------------------------------------------------------------------------------------------------------- the organ
o = organ.m
CASE = (136, 92, 62)
CX = 3.9                                       # the middle of the organ
X0, X1 = 1.6, 6.2
FACE = 1.65                                    # the front of the case
IMPOST = 2.15
# the lower case: a frame with raised panels
o.box((X0, 0.02, 0), (X1, FACE, 0.14), WOOD, OAK_DARK, skip='zy')
o.box((X0, 0.02, 0.14), (X1, FACE - 0.06, IMPOST - 0.12), WOOD, CASE, skip='zyZ', tile=1.5)
for i in range(6):
    a = X0 + 0.07 + i * (X1 - X0 - 0.14) / 6
    b = a + (X1 - X0 - 0.14) / 6 - 0.09
    for z0, z1 in ((0.24, 1.02), (1.14, 1.92)):
        o.box((a + 0.04, FACE - 0.06, z0), (b - 0.04, FACE - 0.035, z1), WOOD, (170, 120, 80), skip='y')
    o.box((a - 0.065, FACE - 0.06, 0.14), (a - 0.005, FACE - 0.01, IMPOST - 0.12), WOOD, OAK_DARK, skip='y')
o.box((X1 - 0.07, FACE - 0.06, 0.14), (X1, FACE - 0.01, IMPOST - 0.12), WOOD, OAK_DARK, skip='y')
# the impost: the shelf on which the front pipes stand
o.box((X0 - 0.08, 0.02, IMPOST - 0.12), (X1 + 0.08, FACE + 0.09, IMPOST), WOOD, OAK_DARK, skip='y')
organ.m.solid((X0 - 0.08, 0, 0), (X1 + 0.08, FACE + 0.09, IMPOST))


def towers():
    """The front: a high tower in the middle, two at the sides, and two flat fields between them. The right field is still
    empty in part: its pipes are not in yet."""
    spans = (('side', 1.6, 2.52, 4.95), ('field', 2.52, 3.35, 3.95), ('middle', 3.35, 4.45, 5.55), ('field', 4.45, 5.28, 3.95),
             ('side', 5.28, 6.2, 4.95))
    for k, (kind, a, b, top) in enumerate(spans):
        tower = kind != 'field'
        front = FACE if tower else FACE - 0.22
        n = {'side': 6, 'field': 6, 'middle': 7}[kind]
        pitch = (b - a - 0.12) / n
        radius = pitch * 0.46
        for i in range(n):
            x = a + 0.06 + pitch * (i + 0.5)
            off = abs(i - (n - 1) / 2) / max((n - 1) / 2, 1)
            if tower:
                head = top - 0.12 - off * 0.55
            else:  # the field falls towards the outside
                head = top - 0.1 - (i if k == 3 else n - 1 - i) * 0.17
            foot = 0.42 - (0.12 * off if tower else 0)
            if k == 3 and i >= 2:
                # not yet in: only the hole in the board
                organ.disc((x, front - 0.04, IMPOST + 0.082), radius * 0.6, (0, 0, 1), PLAIN, (30, 26, 24))
                continue
            organ.pipe(x, front - radius - 0.03, IMPOST, head - IMPOST - foot, radius, foot=foot, cap=False)
        if not tower:
            o.box((a, FACE - 0.5, IMPOST), (b, FACE - 0.12, IMPOST + 0.08), WOOD, OAK, skip='z')
            o.box((a + 0.02, front - 0.19, top), (b - 0.02, front - 0.02, top + 0.14), WOOD, CASE)
        else:
            o.box((a, FACE - 0.35, top), (b, FACE + 0.02, top + 0.12), WOOD, CASE)
            o.box((a - 0.04, FACE - 0.37, top + 0.12), (b + 0.04, FACE + 0.07, top + 0.20), WOOD, OAK_DARK)
            ring = [(a + 0.05, FACE, top + 0.20), (b - 0.05, FACE, top + 0.20), ((a + b) / 2, FACE, top + (0.42 if kind == 'middle' else 0.55))]
            o.face(ring, (0, 1, 0), WOOD, (176, 128, 84))


towers()
# the sides of the upper case, so that the pipes are only seen from the front
for x in (X0 - 0.02, X1 - 0.02):
    o.box((x, 0.02, IMPOST), (x + 0.04, FACE - 0.14, 4.95), WOOD, CASE, skip='z', tile=1.5)
# the posts of the case between the towers and the fields, and the back with the wooden pipes
for x, top in ((X0, 4.95), (2.52, 4.95), (3.35, 5.55), (4.45, 5.55), (5.28, 4.95), (X1, 4.95)):
    o.box((x - 0.06, FACE - 0.14, IMPOST), (x + 0.06, FACE + 0.04, top), WOOD, OAK_DARK, skip='z')
organ.m.solid((X0, 0, IMPOST), (X1, FACE, 5.0))
# inside, seen through the gaps and from the open sides: ranks of wooden pipes of falling length
for row, (y, size, colour) in enumerate(((0.28, 0.17, (176, 128, 80)), (0.72, 0.12, (196, 150, 96)))):
    x = X0 + 0.12
    i = 0
    while x + size < X1 - 0.1:
        tall = 2.75 - 1.6 * ((x - X0) / (X1 - X0)) + 0.5 * row - 0.12 * (i % 2)
        o.box((x, y, IMPOST), (x + size, y + size, IMPOST + max(tall, 0.6)), WOOD, colour, skip='zy', tile=1.0)
        o.face([(x + 0.02, y + size + 0.003, IMPOST + 0.22), (x + size - 0.02, y + size + 0.003, IMPOST + 0.22),
                (x + size - 0.02, y + size + 0.003, IMPOST + 0.27), (x + 0.02, y + size + 0.003, IMPOST + 0.27)], (0, 1, 0), PLAIN, (30, 24, 20))
        x += size + 0.05
        i += 1
# ------------------------------------------------------------------------------------------------------------- the console
KX0, KX1 = 3.1, 4.7                          # its sides
KF, KB = 3.45, 2.75                            # where the player sits, and the side of the organ
for x in (KX0, KX1 - 0.09):
    o.box((x, KB, 0), (x + 0.09, KF, 1.08), WOOD, CASE)
o.box((KX0 + 0.09, KB, 0.12), (KX1 - 0.09, KB + 0.05, 1.24), WOOD, CASE, tile=1.4)
o.box((KX0 + 0.09, KB + 0.05, 0.62), (KX1 - 0.09, KF, 0.70), WOOD, OAK_DARK, skip='xX')
# three rows of keys, each one behind and above the one in front of it
for i, (front, z) in enumerate(((KF - 0.02, 0.74), (KF - 0.15, 0.83), (KF - 0.28, 0.92))):
    a, b = KX0 + 0.29, KX1 - 0.29
    back = front - 0.15
    o.box((a, back, z - 0.055), (b, front - 0.008, z - 0.004), WOOD, OAK_DARK, skip='Z')
    o.face([(a, front, z), (b, front, z), (b, back, z), (a, back, z)], (0, 0, 1), 'or_keys',
           uv=[(0, 1), (3.0, 1), (3.0, 0), (0, 0)], light=1.0)
    for x in np.arange(a + 0.03, b - 0.04, 0.0765):
        o.box((x, back + 0.005, z), (x + 0.02, back + 0.085, z + 0.018), PLAIN, (28, 24, 22), skip='z')
    for x0_, x1_ in ((KX0 + 0.25, a), (b, KX1 - 0.25)):
        o.box((x0_, back, z - 0.05), (x1_, front, z + 0.02), WOOD, CASE)
o.box((KX0, KB, 1.08), (KX1, KF - 0.44, 1.14), WOOD, OAK_DARK)
# the stop jambs: two rows of three knobs on each side, turned to the player
for side, (a, b) in enumerate(((KX0, KX0 + 0.25), (KX1 - 0.25, KX1))):
    o.box((a, KF - 0.42, 0.70), (b, KF - 0.22, 1.22), WOOD, CASE)
    for i in range(6):
        col_, row = i % 2, i // 2
        x = a + 0.064 + col_ * 0.122
        z = 1.14 - row * 0.15
        out = 0.085 if (i + side * 2) % 3 == 0 else 0.035       # some are pulled
        o.rod((x, KF - 0.22, z), (x, KF - 0.22 + out, z), 0.012, WOOD, OAK_DARK, sides=6, caps=False)
        o.rod((x, KF - 0.22 + out, z), (x, KF - 0.22 + out + 0.03, z), 0.028, PLAIN, (232, 224, 200), sides=8)
        organ.paper('stop%d' % (i * 2 + side), (x, KF - 0.217, z - 0.058), 0.112, (0, 1, 0))
# the music desk with the note
o.face([(KX0 + 0.3, KF - 0.44, 1.14), (KX1 - 0.3, KF - 0.44, 1.14), (KX1 - 0.3, KF - 0.54, 1.52), (KX0 + 0.3, KF - 0.54, 1.52)],
       (0, 1, 0.25), WOOD, CASE)
o.face([(KX0 + 0.3, KF - 0.55, 1.52), (KX1 - 0.3, KF - 0.55, 1.52), (KX1 - 0.3, KF - 0.46, 1.14), (KX0 + 0.3, KF - 0.46, 1.14)],
       (0, -1, -0.25), WOOD, CASE)
# the edges of the desk
for x, out in ((KX0 + 0.3, -1), (KX1 - 0.3, 1)):
    o.face([(x, KF - 0.44, 1.14), (x, KF - 0.54, 1.52), (x, KF - 0.55, 1.52), (x, KF - 0.46, 1.14)], (out, 0, 0), WOOD, OAK_DARK)
o.face([(KX0 + 0.3, KF - 0.54, 1.52), (KX1 - 0.3, KF - 0.54, 1.52), (KX1 - 0.3, KF - 0.55, 1.52), (KX0 + 0.3, KF - 0.55, 1.52)],
       (0, 0, 1), WOOD, OAK_DARK)
organ.paper('note', (CX - 0.04, KF - 0.475, 1.33), 0.44, (0, 1, 0.26), tilt=-4, light=1.05)
o.solid((KX0, KB, 0), (KX1, KF, 1.25))
# pedals
for i, x in enumerate(np.arange(KX0 + 0.2, KX1 - 0.2, 0.105)):
    o.box((x, KB + 0.05, 0.02), (x + 0.055, KF + 0.22, 0.075), WOOD, OAK_LIGHT if i % 3 else (80, 56, 40), skip='z')
o.box((KX0 + 0.1, KF + 0.16, 0), (KX1 - 0.1, KF + 0.25, 0.02), WOOD, OAK_DARK, skip='z')
# the bench of the player
o.box((KX0 + 0.25, 3.86, 0.52), (KX1 - 0.25, 4.20, 0.58), WOOD, (170, 116, 76))
for x in (KX0 + 0.29, KX1 - 0.34):
    o.box((x, 3.89, 0), (x + 0.05, 4.17, 0.52), WOOD, OAK_DARK, skip='zZ')
o.solid((KX0 + 0.25, 3.86, 0), (KX1 - 0.25, 4.20, 0.58))

# ------------------------------------------------------------------------------------------------------------- the bellows
# Two boards that are wider apart at one end, with folds of leather between them, on a frame. The side is open to the room.
LEATHER = (112, 62, 36)
bx0, bx1, by0, by1 = 0.14, 1.38, 0.18, 1.62
for x in (bx0 + 0.05, bx1 - 0.12):
    for y in (by0 + 0.05, by1 - 0.12):
        o.box((x, y, 0), (x + 0.08, y + 0.08, 0.42), WOOD, OAK_DARK, skip='zZ')
o.box((bx0, by0, 0.42), (bx1, by1, 0.50), WOOD, (178, 130, 84))


def lid(x, k):
    """The height of the underside of the upper board at x, between the hinge at bx1 and the open end."""
    return 0.50 + k * (bx1 - x) / (bx1 - bx0)


for side, y, out in ((1, by1 - 0.03, 1), (0, by0 + 0.03, -1)):
    for f in range(4):
        xs = (bx0, bx1 - 0.02)
        lo = [0.50 + (lid(x, 0.62) - 0.50) * f / 4 for x in xs]
        hi = [0.50 + (lid(x, 0.62) - 0.50) * (f + 1) / 4 for x in xs]
        mid = [(a + b) / 2 for a, b in zip(lo, hi)]
        deep = y - out * 0.09
        for low, high, ya, yb, light in ((lo, mid, deep, y, 0.72), (mid, hi, y, deep, 1.0)):
            ring = [(xs[0], ya, low[0]), (xs[1], ya, low[1]), (xs[1], yb, high[1]), (xs[0], yb, high[0])]
            o.face(ring, (0, out, 0.35 if light > 0.9 else -0.35), GRAIN, LEATHER, tile=0.6, light=light)
# the folds at the open end
for f in range(4):
    z0, z1 = 0.50 + 0.62 * f / 4, 0.50 + 0.62 * (f + 1) / 4
    zm = (z0 + z1) / 2
    for za, zb, xa, xb, light in ((z0, zm, bx0 + 0.09, bx0, 0.62), (zm, z1, bx0, bx0 + 0.09, 0.9)):
        o.face([(xa, by0 + 0.03, za), (xa, by1 - 0.03, za), (xb, by1 - 0.03, zb), (xb, by0 + 0.03, zb)], (-1, 0, 0), GRAIN, LEATHER, tile=0.6, light=light)
# the upper board, sloping, with weights on it
top = [(bx0 - 0.03, by0 - 0.02, lid(bx0, 0.62)), (bx1, by0 - 0.02, 0.50), (bx1, by1 + 0.02, 0.50), (bx0 - 0.03, by1 + 0.02, lid(bx0, 0.62))]
o.face([(q[0], q[1], q[2] + 0.07) for q in top], (0.3, 0, 1), WOOD, (188, 140, 92), light=1.0)
for a, b in ((0, 1), (2, 3), (3, 0)):
    ring = [top[a], top[b], (top[b][0], top[b][1], top[b][2] + 0.07), (top[a][0], top[a][1], top[a][2] + 0.07)]
    n = {0: (0, -1, 0), 2: (0, 1, 0), 3: (-1, 0, 0)}[a]
    o.face(ring, n, WOOD, OAK)
for x in (0.34, 0.7):
    z = lid(x, 0.62) + 0.07
    o.box((x, 0.6, z + 0.02), (x + 0.24, 1.1, z + 0.14), STEEL, (96, 92, 90))
# the wind trunk into the case
o.box((bx1, 0.55, 0.42), (X0 - 0.08, 0.95, 0.72), WOOD, (184, 134, 86), skip='xX')
o.solid((bx0, by0, 0), (X0, by1, 1.1))

# ------------------------------------------------------------------------------------------------------------- the pipe racks
s = stuff.m
# Along the west wall, from a finger at the south end to four metres at the north end: tin in front, wood behind.
RY0, RY1 = 2.35, 8.55
for y in (RY0, (RY0 + RY1) / 2, RY1):
    s.box((0.02, y - 0.04, 0), (0.09, y + 0.04, 2.5), WOOD, OAK_DARK, skip='zx')
    s.box((0.09, y - 0.04, 0.02), (0.62, y + 0.04, 0.10), WOOD, OAK_DARK, skip='zx')
s.box((0.09, RY0, 0.10), (0.62, RY1, 0.16), WOOD, OAK, skip='zx')
s.solid((0, RY0, 0), (0.6, RY1, 4.4))
s.box((0.52, RY0, 1.02), (0.56, RY1, 1.09), WOOD, OAK)
s.box((0.20, RY0, 2.38), (0.24, RY1, 2.45), WOOD, OAK)
y = RY0 + 0.75
count = 30
for i in range(count):
    t = i / (count - 1)
    length = 0.22 + 3.75 * t ** 1.7
    radius = 0.016 + 0.062 * t
    y += radius
    stuff.pipe(0.46, y, 0.16, length, radius, front=(1, 0, 0), foot=min(0.10 + 0.25 * t, length * 0.4), mouth=i > 5, sides=6)
    y += radius + 0.032 + 0.008 * t
    if y > RY1 - 0.1:
        break
y = RY0 + 0.3
while y < RY1 - 0.3:
    t = (y - RY0) / (RY1 - RY0)
    size = 0.06 + 0.13 * t
    top = 0.16 + 0.5 + 3.2 * t
    s.box((0.12, y, 0.16), (0.12 + size, y + size, top), WOOD, (214, 164, 108) if int(y * 7) % 2 else (140, 96, 60), skip='zx')
    s.face([(0.122 + size, y + 0.012, 0.42), (0.122 + size, y + size - 0.012, 0.42), (0.122 + size, y + size - 0.012, 0.47 + 0.03 * t),
            (0.122 + size, y + 0.012, 0.47 + 0.03 * t)], (1, 0, 0), PLAIN, (34, 26, 20))
    s.box((0.12 + size * 0.3, y + size * 0.3, top), (0.12 + size * 0.7, y + size * 0.7, top + 0.07), WOOD, OAK_DARK, skip='z')
    y += size + 0.06
# the finger pipes stand in a block with holes at the near end
s.box((0.30, RY0 + 0.02, 0.16), (0.60, RY0 + 0.70, 0.62), WOOD, OAK)
for i in range(4):
    for j in range(3):
        stuff.pipe(0.36 + j * 0.09, RY0 + 0.1 + i * 0.16, 0.62, 0.07 + 0.035 * i + 0.01 * j, 0.011, front=(1, 0.4, 0), foot=0.035, mouth=False, sides=6, cap=True)
s.solid((0.0, RY0 - 0.05, 0), (0.64, RY1 + 0.05, 2.5))

# ------------------------------------------------------------------------------------------------------------- the workbench and the drawings
for x in (0.75, 2.6, 4.45):
    for y in (8.95, 9.62):
        s.box((x, y, 0), (x + 0.09, y + 0.09, 0.84), WOOD, OAK_DARK, skip='zZ')
s.box((0.68, 8.88, 0.84), (4.62, 9.74, 0.92), WOOD, (214, 168, 112), solid=True)
s.solid((0.68, 8.88, 0.92), (4.62, 9.74, 1.02))        # the tools on it
s.box((0.75, 9.0, 0.22), (4.54, 9.70, 0.26), WOOD, OAK)
# a plank in work, a plane, a mallet, chisels, the glue pot
s.box((1.0, 9.05, 0.92), (2.7, 9.29, 0.955), WOOD, (236, 200, 140))
s.box((2.05, 9.08, 0.955), (2.33, 9.19, 1.03), WOOD, OAK_DARK)
s.box((2.14, 9.11, 1.03), (2.19, 9.16, 1.09), WOOD, OAK)
for i in range(5):
    x = 3.1 + i * 0.09
    s.rod((x, 9.05, 0.93), (x, 9.2, 0.93), 0.016, WOOD, OAK_LIGHT, sides=6)
    s.rod((x, 9.2, 0.93), (x, 9.33, 0.93), 0.007, STEEL, (190, 190, 195), sides=4)
stuff.lathe(3.95, 9.3, ((0.07, 0.92), (0.085, 0.98), (0.085, 1.06), (0.05, 1.08)), STEEL, (110, 104, 96))
stuff.disc((3.95, 9.3, 1.06), 0.079, (0, 0, 1), PLAIN, (92, 60, 34), sides=10)         # the glue in it
s.box((4.2, 9.1, 0.92), (4.42, 9.22, 1.02), WOOD, (150, 100, 66))
s.rod((4.31, 9.16, 0.97), (4.31, 9.5, 0.95), 0.018, WOOD, OAK_LIGHT, sides=6)
# the vice at the west end
s.box((0.72, 8.78, 0.76), (1.0, 8.88, 0.92), STEEL, (84, 90, 100))
s.rod((0.86, 8.70, 0.83), (0.86, 8.80, 0.83), 0.02, STEEL, (150, 150, 155), sides=6)
s.rod((0.74, 8.70, 0.83), (0.98, 8.70, 0.83), 0.008, STEEL, (170, 170, 175), sides=4)


def clamp(x, z, high=0.55, y=9.72):
    """A screw clamp that hangs from a rail."""
    s.box((x - 0.018, y - 0.04, z - high), (x + 0.018, y - 0.01, z + 0.03), STEEL, (120, 122, 130))
    for level in (z - 0.05, z - high * 0.66):
        s.box((x - 0.03, y - 0.18, level), (x + 0.03, y - 0.01, level + 0.055), WOOD, (214, 112, 60))
    s.rod((x, y - 0.15, z - high * 0.66 - 0.16), (x, y - 0.15, z - high * 0.66), 0.024, WOOD, OAK_DARK, sides=6)


# drawings above the bench
s.box((0.62, 9.73, 1.2), (4.7, 9.748, 2.55), WOOD, (170, 130, 92), skip='Y')
stuff.paper('plan1', (1.55, 9.722, 1.98), 1.35, (0, -1, 0), tilt=1.5)
stuff.paper('plan2', (2.72, 9.72, 1.78), 0.66, (0, -1, 0), tilt=-3)
stuff.paper('plan3', (3.52, 9.721, 2.04), 0.66, (0, -1, 0), tilt=2)
stuff.paper('labels', (3.46, 9.72, 1.42), 0.6, (0, -1, 0), tilt=-2)
stuff.paper('plan2', (4.3, 9.719, 1.7), 0.6, (0, -1, 0), tilt=4)
# a rail with clamps above the drawings, west of the door
s.box((0.3, 9.70, 2.76), (4.9, 9.748, 2.82), WOOD, OAK_DARK)
for i, x in enumerate((0.42, 0.54, 4.62, 4.74, 4.86)):
    clamp(x, 2.78, 0.62 + 0.14 * (i % 3))
# more of them on the open side of the bench shelf
for i, x in enumerate((0.3, 0.44, 0.58)):
    clamp(x, 1.9, 0.6 + 0.1 * i)
# the board with the list of organs, east of the door
s.box((7.86, 9.70, 1.02), (9.22, 9.748, 2.70), WOOD, (188, 158, 92), skip='Y')
stuff.paper('list', (8.54, 9.695, 1.86), 1.28, (0, -1, 0), light=1.08)

# the board with the name of the workshop, outside on the panel west of the door
SX0, SX1, SY0 = 3.45, 4.93, NORTH_OUT + 0.035
s.box((SX0 - 0.04, NORTH_OUT - 0.02, 1.16), (SX1 + 0.04, SY0 - 0.004, 1.98), WOOD, OAK_DARK, skip='y')
s.face([(SX1, SY0, 1.20), (SX0, SY0, 1.20), (SX0, SY0, 1.94), (SX1, SY0, 1.94)], (0, 1, 0), 'or_sign',
       uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)

# ------------------------------------------------------------------------------------------------------------- the casting table
# A long table with a stone bed. A wooden box without a floor slides along it and leaves a thin sheet of tin behind.
for x in (9.55, 11.0, 12.45):
    for y in (8.62, 9.5):
        s.box((x, y, 0), (x + 0.1, y + 0.1, 0.78), WOOD, OAK_DARK, skip='zZ')
s.box((9.45, 8.55, 0.78), (12.65, 9.68, 0.86), WOOD, OAK)
s.box((9.55, 8.66, 0.86), (12.55, 9.56, 0.90), PLAIN, (150, 146, 138))
s.face([(10.55, 8.72, 0.902), (12.45, 8.72, 0.902), (12.45, 9.5, 0.902), (10.55, 9.5, 0.902)], (0, 0, 1), 'or_tin', (230, 232, 236),
       uv=[(0.2, 0), (0.7, 0), (0.7, 1), (0.2, 1)])
for low, high in (((10.22, 8.68, 0.90), (10.55, 8.73, 1.05)), ((10.22, 9.49, 0.90), (10.55, 9.54, 1.05)),
                  ((10.22, 8.73, 0.90), (10.27, 9.49, 1.05)), ((10.50, 8.73, 0.905), (10.55, 9.49, 1.05))):
    s.box(low, high, WOOD, (120, 90, 70))
s.face([(10.27, 8.73, 0.99), (10.50, 8.73, 0.99), (10.50, 9.49, 0.99), (10.27, 9.49, 0.99)], (0, 0, 1), STEEL, (170, 176, 186))
s.solid((9.45, 8.55, 0), (12.65, 9.68, 0.95))
# the melting pot on an iron burner, the ladle, and bars of tin
stuff.lathe(13.0, 9.3, ((0.19, 0.0), (0.16, 0.08), (0.2, 0.42), (0.23, 0.46)), STEEL, (62, 60, 62))
stuff.disc((13.0, 9.3, 0.46), 0.23, (0, 0, 1), STEEL, (48, 46, 48), sides=10)
stuff.lathe(13.0, 9.3, ((0.14, 0.46), (0.21, 0.54), (0.22, 0.72), (0.2, 0.72)), STEEL, (88, 84, 84))
stuff.lathe(13.0, 9.3, ((0.219, 0.70), (0.0, 0.70)), 'or_tin', (206, 208, 214))
s.rod((12.95, 9.2, 0.73), (12.55, 8.8, 0.93), 0.014, STEEL, (90, 90, 94), sides=6)
s.solid((12.75, 9.05, 0), (13.25, 9.55, 0.74))
for i, (x, y, z) in enumerate(((9.7, 9.25, 0.90), (9.7, 9.38, 0.90), (9.72, 9.31, 0.95), (9.95, 9.3, 0.90))):
    s.box((x, y, z), (x + 0.22, y + 0.1, z + 0.045), 'or_tin', (214, 216, 222))
# rolled sheets of tin stand at the wall
for i, x in enumerate((13.45, 13.66, 13.9)):
    stuff.pipe(x, 9.6, 0.0, 1.35 - 0.18 * i, 0.09, front=(0, -1, 0), mouth=False, cap=True, colour=(214, 218, 224))
s.solid((13.34, 9.48, 0), (14.0, 9.72, 1.3))

# ------------------------------------------------------------------------------------------------------------- the voicing bench
# Under the loft: a small wind chest with pipes, where the builder gives each one its voice.
for x in (12.35, 14.35):
    for y in (0.22, 0.9):
        s.box((x, y, 0), (x + 0.09, y + 0.09, 0.84), WOOD, OAK_DARK, skip='zZ')
s.box((12.25, 0.12, 0.84), (14.55, 1.08, 0.92), WOOD, (206, 160, 106), solid=True)
s.box((13.15, 0.25, 0.92), (14.45, 0.55, 1.08), WOOD, CASE)
for i in range(8):
    if i != 5:                                     # one hole is empty: its pipe lies in front
        stuff.pipe(13.25 + i * 0.155, 0.40, 1.08, 0.62 - 0.052 * i, 0.047 - 0.003 * i, foot=0.14)
    else:
        stuff.disc((13.25 + i * 0.155, 0.40, 1.083), 0.022, (0, 0, 1), PLAIN, (30, 26, 24))
# the pipe with the name, on a red cloth
s.face([(12.42, 0.62, 0.924), (13.30, 0.62, 0.924), (13.30, 0.99, 0.924), (12.42, 0.99, 0.924)], (0, 0, 1), PLAIN, (132, 40, 36))
PY, PZ, PR = 0.80, 0.975, 0.05
for k in range(8):
    a, b = k * math.pi / 4 - math.pi / 8, (k + 1) * math.pi / 4 - math.pi / 8
    ring = [(12.62, PY + PR * math.sin(a), PZ + PR * math.cos(a)), (13.16, PY + PR * math.sin(a), PZ + PR * math.cos(a)),
            (13.16, PY + PR * math.sin(b), PZ + PR * math.cos(b)), (12.62, PY + PR * math.sin(b), PZ + PR * math.cos(b))]
    n = (0, math.sin((a + b) / 2), math.cos((a + b) / 2))
    u0, u1 = (k % 4) / 4, (k % 4 + 1) / 4
    s.face(ring, n, 'or_tin', uv=[(u0, 0), (u0, 1), (u1, 1), (u1, 0)], light=1.0)
    foot = [(12.50, PY + PR * 0.3 * math.sin(a), PZ + PR * 0.3 * math.cos(a)), (12.62, PY + PR * math.sin(a), PZ + PR * math.cos(a)),
            (12.62, PY + PR * math.sin(b), PZ + PR * math.cos(b)), (12.50, PY + PR * 0.3 * math.sin(b), PZ + PR * 0.3 * math.cos(b))]
    s.face(foot, n, 'or_tin', uv=[(u0, 0), (u0, 1), (u1, 1), (u1, 0)], light=0.85)
# the letters, a little above the metal, read by someone who stands at the bench and looks south
s.face([(13.10, PY + 0.035, PZ + PR + 0.003), (12.72, PY + 0.035, PZ + PR + 0.003), (12.72, PY - 0.035, PZ + PR + 0.003),
        (13.10, PY - 0.035, PZ + PR + 0.003)], (0, 0, 1), 'or_scratch', uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
s.face([(13.16, PY + PR * math.sin(a), PZ + PR * math.cos(a)) for a in (np.arange(8) - 0.5) * math.pi / 4], (1, 0, 0), PLAIN, (40, 38, 40))
stuff.paper('leave', (12.50, 0.66, 0.928), 0.26, (0, 0, 1), tilt=176)
# tuning cones and a knife
for i in range(3):
    stuff.lathe(14.25 + i * 0.09, 0.85, ((0.012, 0.92), (0.035, 0.93), (0.004, 1.04)), STEEL, (188, 150, 84), sides=8)
s.box((13.5, 0.82, 0.92), (13.72, 0.85, 0.935), STEEL, (170, 170, 176))
# the silence card above the bench
stuff.paper('silence', (13.4, 0.012, 1.95), 0.8, (0, 1, 0), tilt=1)
s.solid((12.25, 0.1, 0.92), (14.55, 0.6, 1.3))

# ------------------------------------------------------------------------------------------------------------- the corner for the breaks
# The harmonium against the east wall, with the globe lamp on it.
HX0, HY0, HY1 = 14.35, 5.95, 7.25
s.box((HX0 + 0.12, HY0, 0), (15.0, HY1, 0.66), WOOD, (112, 66, 46))
s.box((HX0 - 0.12, HY0 + 0.04, 0.66), (15.0, HY1 - 0.04, 0.74), WOOD, (96, 56, 40))
s.face([(HX0 - 0.1, HY0 + 0.14, 0.745), (HX0 + 0.08, HY0 + 0.14, 0.745), (HX0 + 0.08, HY1 - 0.14, 0.745), (HX0 - 0.1, HY1 - 0.14, 0.745)],
       (0, 0, 1), 'or_keys', uv=[(0, 1), (0, 0), (2.5, 0), (2.5, 1)], light=1.0)
s.box((HX0 + 0.12, HY0, 0.74), (15.0, HY1, 1.22), WOOD, (112, 66, 46))
s.box((HX0 + 0.06, HY0 - 0.03, 1.22), (15.0, HY1 + 0.03, 1.27), WOOD, (96, 56, 40))
s.face([(HX0 + 0.117, HY0 + 0.12, 0.94), (HX0 + 0.117, HY1 - 0.12, 0.94), (HX0 + 0.117, HY1 - 0.12, 1.16), (HX0 + 0.117, HY0 + 0.12, 1.16)],
       (-1, 0, 0), GRAIN, (132, 46, 42), tile=0.4)
for i in range(11):
    y = HY0 + 0.14 + i * 0.1
    s.box((HX0 + 0.095, y, 0.94), (HX0 + 0.115, y + 0.022, 1.16), WOOD, (96, 56, 40), skip='X')
for i in range(7):
    y = HY0 + 0.18 + i * 0.158
    s.rod((HX0 + 0.12, y, 0.84), (HX0 + 0.085, y, 0.84), 0.022, PLAIN, (232, 224, 200), sides=8)
for y in (HY0 + 0.25, HY1 - 0.55):
    s.box((HX0 + 0.02, y, 0.08), (HX0 + 0.14, y + 0.3, 0.14), WOOD, OAK_DARK)
s.solid((HX0 - 0.12, HY0, 0), (15.0, HY1, 1.27))
# the globe lamp
stuff.lathe(14.65, 6.95, ((0.09, 1.27), (0.035, 1.30), (0.03, 1.40)), STEEL, (176, 146, 80))
globe = [(0.15 * math.sin(a), 1.54 - 0.145 * math.cos(a)) for a in np.linspace(0.28, math.pi - 0.02, 8)]
for k, (a, b) in enumerate(zip(globe, globe[1:])):
    stuff.lathe(14.65, 6.95, (a, b), GRAIN, ((255, 196, 104), (255, 214, 128), (255, 232, 164), (255, 246, 204), (255, 236, 176), (255, 220, 140),
                                           (240, 196, 116))[k], sides=12)
stuff.lathe(14.65, 6.95, ((0.045, 1.675), (0.035, 1.71), (0.0, 1.72)), STEEL, (176, 146, 80))
# a cup and a framed photo of nothing but a ribbon
s.box((14.62, 6.15, 1.27), (14.68, 6.40, 1.29), WOOD, OAK_DARK)
# the organ stool
stuff.lathe(13.45, 6.6, ((0.17, 0.0), (0.05, 0.05), (0.04, 0.42), (0.18, 0.44), (0.19, 0.50), (0.0, 0.50)), WOOD, (128, 74, 50))
s.solid((13.56, 6.41, 0), (13.94, 6.79, 0.5))

# The stove, with its pipe up through the loft.
SX, SY = 14.45, 8.5
for dx in (-0.2, 0.2):
    for dy in (-0.2, 0.2):
        s.box((SX + dx - 0.03, SY + dy - 0.03, 0), (SX + dx + 0.03, SY + dy + 0.03, 0.14), STEEL, (40, 38, 38))
stuff.lathe(SX, SY, ((0.24, 0.14), (0.30, 0.2), (0.27, 0.55), (0.31, 0.78), (0.33, 0.80), (0.33, 0.84), (0.0, 0.86)), STEEL, (58, 54, 54))
s.face([(SX - 0.31, SY - 0.09, 0.3), (SX - 0.31, SY + 0.09, 0.3), (SX - 0.31, SY + 0.09, 0.48), (SX - 0.31, SY - 0.09, 0.48)], (-1, 0, 0),
       PLAIN, (255, 138, 40), light=1.3)
for z in (0.33, 0.38, 0.43):
    s.box((SX - 0.325, SY - 0.1, z), (SX - 0.31, SY + 0.1, z + 0.015), STEEL, (40, 38, 38))
s.rod((SX, SY, 0.85), (SX, SY, LOFT_H - 0.2), 0.08, STEEL, (60, 56, 56), sides=8, caps=False)
s.rod((SX, SY, LOFT_H), (SX, SY, H), 0.08, STEEL, (60, 56, 56), sides=8, caps=False)
s.solid((SX - 0.36, SY - 0.36, 0), (SX + 0.36, SY + 0.36, 1.0))
s.solid((SX - 0.1, SY - 0.1, LOFT_H), (SX + 0.1, SY + 0.1, H))
# a basket of off-cuts beside it
stuff.lathe(14.5, 7.75, ((0.18, 0.0), (0.23, 0.36), (0.21, 0.36)), WOOD, (150, 110, 70))
stuff.disc((14.5, 7.75, 0.345), 0.212, (0, 0, 1), WOOD, (90, 62, 42), sides=10)
for i in range(6):
    a = i * 1.1
    s.box((14.42 + 0.09 * math.cos(a), 7.68 + 0.09 * math.sin(a), 0.2), (14.50 + 0.09 * math.cos(a), 7.74 + 0.09 * math.sin(a), 0.42 + 0.02 * i),
          WOOD, (214, 170, 116))
s.solid((14.27, 7.52, 0), (14.73, 7.98, 0.45))


def table(x, y):
    s.box((x - 0.38, y - 0.38, 0.70), (x + 0.38, y + 0.38, 0.74), WOOD, (168, 116, 78))
    for dx in (-0.32, 0.27):
        for dy in (-0.32, 0.27):
            s.box((x + dx, y + dy, 0), (x + dx + 0.05, y + dy + 0.05, 0.70), WOOD, OAK_DARK, skip='zZ')
    s.solid((x - 0.38, y - 0.38, 0), (x + 0.38, y + 0.38, 0.74))


TX, TY = 12.85, 7.3
table(TX, TY)
sets.cup(p, L(TX + 0.12, TY - 0.14, 0.74), 0, (232, 232, 224), mug=True)
sets.cup(p, L(TX - 0.18, TY + 0.1, 0.74), 90, (90, 120, 150), mug=True)
s.face([(TX - 0.05, TY + 0.02, 0.744), (TX + 0.27, TY + 0.06, 0.744), (TX + 0.23, TY + 0.31, 0.744), (TX - 0.09, TY + 0.27, 0.744)], (0, 0, 1),
       PLAIN, (228, 222, 200))


WAIT_X, WAIT_Y = 8.55, 7.55


def chair(x, y, facing):
    """A plain wooden chair. facing: where the person looks, as (dx, dy) along one axis."""
    fx, fy = facing
    s.box((x - 0.21, y - 0.21, 0.42), (x + 0.21, y + 0.21, 0.46), WOOD, (150, 100, 66))
    for dx in (-0.19, 0.15):
        for dy in (-0.19, 0.15):
            s.box((x + dx, y + dy, 0), (x + dx + 0.04, y + dy + 0.04, 0.42), WOOD, OAK_DARK, skip='zZ')
    bx, by = x - fx * 0.19, y - fy * 0.19
    across = (abs(fy), abs(fx))
    for k in (-0.19, 0.15):
        a, b = bx + across[0] * k, by + across[1] * k
        s.box((a - 0.02 * abs(fx), b - 0.02 * abs(fy), 0.46), (a + 0.02 * abs(fx) + 0.04 * across[0], b + 0.02 * abs(fy) + 0.04 * across[1], 0.95),
              WOOD, OAK_DARK)
    for z in (0.66, 0.84):
        s.box((bx - 0.17 * across[0] - 0.015 * abs(fx), by - 0.17 * across[1] - 0.015 * abs(fy), z),
              (bx + 0.17 * across[0] + 0.015 * abs(fx), by + 0.17 * across[1] + 0.015 * abs(fy), z + 0.09), WOOD, (170, 116, 78))
    s.solid((x - 0.22, y - 0.22, 0), (x + 0.22, y + 0.22, 0.46))
    ex, ey = bx + across[0] * 0.21, by + across[1] * 0.21
    s.solid((min(bx - across[0] * 0.21, ex) - 0.03 * abs(fx), min(by - across[1] * 0.21, ey) - 0.03 * abs(fy), 0.46),
            (max(bx - across[0] * 0.21, ex) + 0.03 * abs(fx), max(by - across[1] * 0.21, ey) + 0.03 * abs(fy), 0.95))


chair(TX - 0.66, TY, (1, 0))
chair(WAIT_X, WAIT_Y, (0, -1))            # Father Doyle's chair, on the rug
chair(TX, TY - 0.66, (0, 1))

# ------------------------------------------------------------------------------------------------------------- wood on the floor
FLOOR_MARKS = ((2.0, 8.3, 1.5), (3.4, 8.55, 1.1), (1.3, 7.6, 0.8), (13.6, 1.75, 0.9), (10.6, 7.9, 0.9), (7.6, 2.6, 0.7))
for i, (x, y, size) in enumerate(FLOOR_MARKS):
    a = i * 1.3
    h = 0.004 + 0.001 * i
    ring = [(x + math.cos(a + k * math.pi / 2) * size * 0.7, y + math.sin(a + k * math.pi / 2) * size * 0.7, h) for k in range(4)]
    s.face(ring, (0, 0, 1), 'or_shavings', uv=[(0, 0), (1, 0), (1, 1), (0, 1)], light=1.0)

def lying_pipe(x_tip, x_top, y, z, r):
    """A pipe on its side along x: the pointed foot from x_tip, the open top at x_top."""
    neck = x_tip + min(3.7 * r, (x_top - x_tip) * 0.3)
    for k in range(8):
        a, b = k * math.pi / 4, (k + 1) * math.pi / 4
        n = (0, math.sin((a + b) / 2), math.cos((a + b) / 2))
        u0, u1 = (k % 4) / 4, (k % 4 + 1) / 4
        for xa, xb, ra, rb, light in ((neck, x_top, r, r, 1.0), (x_tip, neck, r * 0.3, r, 0.85)):
            ring = [(xa, y + ra * math.sin(a), z + ra * math.cos(a)), (xb, y + rb * math.sin(a), z + rb * math.cos(a)),
                    (xb, y + rb * math.sin(b), z + rb * math.cos(b)), (xa, y + ra * math.sin(b), z + ra * math.cos(b))]
            s.face(ring, n, 'or_tin', uv=[(u0, 0), (u0, 1), (u1, 1), (u1, 0)], light=light)
    stuff.disc((x_top + 0.001, y, z), r, (1, 0, 0), PLAIN, (40, 38, 40))


# A trestle with the next front pipe on it, before the empty field.
for x in (7.95, 9.35):
    for y in (2.55, 3.0):
        s.box((x, y, 0), (x + 0.05, y + 0.05, 0.72), WOOD, OAK_DARK, skip='zZ')
    s.box((x - 0.01, 2.5, 0.72), (x + 0.07, 3.1, 0.79), WOOD, OAK)
    s.box((x - 0.012, 2.66, 0.79), (x + 0.072, 2.94, 0.815), PLAIN, (60, 90, 64))
lying_pipe(7.7, 9.75, 2.8, 0.915, 0.095)
s.solid((7.7, 2.5, 0), (9.75, 3.1, 1.0))

# ------------------------------------------------------------------------------------------------------------- the middle of the hall
def trestle(x, y0_, y1_, high):
    """A trestle along y: two legs and a beam."""
    for y in (y0_ + 0.04, y1_ - 0.09):
        s.box((x, y, 0), (x + 0.07, y + 0.05, high - 0.07), WOOD, OAK_DARK, skip='zZ')
    s.box((x - 0.01, y0_, high - 0.07), (x + 0.08, y1_, high), WOOD, OAK)


# A small house organ in pieces: its case stands on two trestles, open at the top and towards the north.
HA, HB, HY, HZ = 1.65, 3.55, 5.05, 0.5
trestle(HA + 0.15, HY - 0.02, HY + 0.97, HZ)
trestle(HB - 0.22, HY - 0.02, HY + 0.97, HZ)
s.box((HA, HY, HZ), (HB, HY + 0.95, HZ + 0.09), WOOD, OAK)
s.box((HA, HY, HZ + 0.09), (HB, HY + 0.06, HZ + 0.62), WOOD, CASE, tile=1.2)
for x in (HA, HB - 0.06):
    s.box((x, HY + 0.06, HZ + 0.09), (x + 0.06, HY + 0.95, HZ + 0.5), WOOD, CASE)
    s.box((x, HY, HZ + 0.62), (x + 0.06, HY + 0.06, HZ + 1.3), WOOD, OAK_DARK, skip='z')
s.box((HA + 0.06, HY + 0.34, HZ + 0.09), (HB - 0.06, HY + 0.9, HZ + 0.3), WOOD, (170, 120, 78))      # its wind chest
for i in range(12):
    x = HA + 0.12 + i * 0.142
    tall = 0.95 - 0.045 * i
    s.box((x, HY + 0.12, HZ + 0.09), (x + 0.1, HY + 0.22, HZ + 0.09 + tall), WOOD, (196, 150, 96) if i % 2 else (160, 114, 72), skip='z')
    stuff.disc((x + 0.05, HY + 0.62, HZ + 0.302), 0.035, (0, 0, 1), PLAIN, (30, 26, 24))
    if i < 7:                                                        # the other pipes are not back in yet
        for side_ in (1, -1):                                        # round all the way, the case is open
            stuff.pipe(x + 0.05, HY + 0.8, HZ + 0.3, 0.86 - 0.07 * i, 0.052 - 0.003 * i, front=(0, side_, 0), foot=0.14, sides=6,
                       mouth=side_ > 0, cap=side_ > 0)
s.box((HA, HY, HZ + 1.3), (HB, HY + 0.06, HZ + 1.37), WOOD, OAK_DARK)
# the panel of its front leans against a trestle
s.face([(HB + 0.02, HY + 0.1, 0.0), (HB + 0.02, HY + 0.85, 0.0), (HB - 0.14, HY + 0.85, 0.82), (HB - 0.14, HY + 0.1, 0.82)], (1, 0, 0.2), WOOD, CASE)
s.face([(HB + 0.015, HY + 0.1, 0.0), (HB + 0.015, HY + 0.85, 0.0), (HB - 0.145, HY + 0.85, 0.82), (HB - 0.145, HY + 0.1, 0.82)],
       (-1, 0, -0.2), WOOD, OAK_DARK)
s.solid((HA, HY - 0.02, 0), (HB + 0.03, HY + 0.97, HZ + 1.37))

# A wind chest half planked, on its frame: the channels show where the planks are not on yet.
FA, FB, FC, FD = 4.1, 5.35, 6.4, 7.35
for x in (FA, FB - 0.08):
    for y in (FC, FD - 0.08):
        s.box((x, y, 0), (x + 0.08, y + 0.08, 0.66), WOOD, OAK_DARK, skip='zZ')
for y in (FC, FD - 0.07):
    s.box((FA, y, 0.66), (FB, y + 0.07, 0.82), WOOD, OAK)
for i in range(9):
    x = FA + i * (FB - FA - 0.05) / 8
    s.box((x, FC + 0.07, 0.66), (x + 0.05, FD - 0.07, 0.80), WOOD, (214, 168, 112), skip='yY')
s.face([(FA, FC + 0.07, 0.665), (FB, FC + 0.07, 0.665), (FB, FD - 0.07, 0.665), (FA, FD - 0.07, 0.665)], (0, 0, 1), BOARDS, (120, 96, 76))
for i in range(4):
    x = FA + i * 0.155
    s.box((x, FC, 0.82), (x + 0.148, FD, 0.85), WOOD, (222, 176, 118) if i % 2 else (206, 160, 106))
    for k in range(5):
        stuff.disc((x + 0.074, FC + 0.12 + k * 0.18, 0.852), 0.022, (0, 0, 1), PLAIN, (30, 26, 24))
s.box((FB - 0.42, FC + 0.2, 0.82), (FB - 0.27, FC + 0.75, 0.85), WOOD, (222, 176, 118))        # the next plank, loose
s.solid((FA, FC, 0), (FB, FD, 0.86))

# A rack of planks.
for x in (1.7, 2.6, 3.5):
    s.box((x, 7.0, 0), (x + 0.07, 7.07, 1.25), WOOD, OAK_DARK, skip='z')
    s.box((x, 7.38, 0), (x + 0.07, 7.45, 1.25), WOOD, OAK_DARK, skip='z')
    for z in (0.18, 0.62, 1.06):
        s.box((x, 7.07, z), (x + 0.07, 7.38, z + 0.06), WOOD, OAK_DARK)
for level, z in enumerate((0.24, 0.68, 1.12)):
    for i in range(3 - level % 2):
        a = 1.52 + 0.09 * ((level + i) % 3)
        s.box((a, 7.08 + i * 0.1, z), (a + 2.05 - 0.12 * i, 7.165 + i * 0.1, z + 0.05 + 0.02 * ((i + level) % 2)), WOOD,
              ((230, 190, 134), (196, 146, 96), (214, 170, 116))[(i + level) % 3])
s.solid((1.52, 7.0, 0), (3.75, 7.45, 1.2))

# A saw table with a plank on it.
for x in (8.3, 9.32):
    for y in (3.85, 4.5):
        s.box((x, y, 0), (x + 0.08, y + 0.08, 0.8), WOOD, OAK_DARK, skip='zZ')
s.box((8.2, 3.8, 0.8), (9.5, 4.65, 0.87), STEEL, (96, 100, 108))
for k in range(8):                                                   # the upper half of the blade
    a, b = k * math.pi / 8, (k + 1) * math.pi / 8
    ring = [(8.85, 4.22, 0.87), (8.85 + 0.16 * math.cos(a), 4.22, 0.87 + 0.16 * math.sin(a)),
            (8.85 + 0.16 * math.cos(b), 4.22, 0.87 + 0.16 * math.sin(b))]
    for n in (1, -1):
        s.face(ring, (0, n, 0), STEEL, (214, 218, 226))
s.box((8.3, 3.92, 0.87), (9.42, 4.12, 0.91), WOOD, (226, 186, 130))
s.solid((8.2, 3.8, 0), (9.5, 4.65, 0.95))

# A hand cart with a crate for a church.
CA, CB, CY0, CY1 = 4.78, 5.36, 8.45, 9.35
s.box((CA, CY0, 0.36), (CB, CY1, 0.42), WOOD, OAK)
s.solid((CA, CY0, 0.36), (CB, CY1, 0.42))
for x in (CA - 0.07, CB + 0.02):
    s.rod((x, 8.95, 0.27), (x + 0.05, 8.95, 0.27), 0.27, WOOD, OAK_DARK, sides=10)
    s.rod((x - 0.004, 8.95, 0.27), (x + 0.054, 8.95, 0.27), 0.05, STEEL, (70, 70, 76), sides=6)
for x in (CA + 0.02, CB - 0.07):
    s.box((x, CY0 - 0.05, 0), (x + 0.05, CY0, 0.36), WOOD, OAK_DARK, skip='z')
    s.rod((x + 0.025, CY0, 0.40), (x + 0.025, CY0 - 0.3, 0.62), 0.025, WOOD, OAK_DARK, sides=6)
s.box((CA + 0.02, CY0 + 0.08, 0.42), (CB - 0.02, CY1 - 0.04, 0.82), WOOD, (240, 214, 164), tile=0.6)
for z in (0.46, 0.73):
    s.box((CA + 0.01, CY0 + 0.07, z), (CB - 0.01, CY1 - 0.03, z + 0.05), WOOD, OAK_DARK)
stuff.paper('crate', ((CA + CB) / 2, CY0 + 0.068, 0.625), 0.48, (0, -1, 0))
s.solid((CA - 0.07, CY0 - 0.3, 0), (CB + 0.07, CY1, 0.83))

# The rug where Father Doyle waits, and the small table with the letters that nobody has paid.
s.face([(7.65, 6.55, 0.005), (9.95, 6.55, 0.005), (9.95, 8.15, 0.005), (7.65, 8.15, 0.005)], (0, 0, 1), 'or_rug', fit=True)
for x in (9.3, 9.66):
    for y in (7.3, 7.66):
        s.box((x, y, 0), (x + 0.04, y + 0.04, 0.55), WOOD, OAK_DARK, skip='zZ')
s.box((9.27, 7.27, 0.55), (9.73, 7.73, 0.59), WOOD, (150, 100, 66))
for i, (dx, dy, turn) in enumerate(((0.0, 0.0, 8), (0.02, -0.01, -14), (-0.02, 0.02, 26), (0.01, 0.0, -4))):
    stuff.paper('unpaid', (9.5 + dx, 7.5 + dy, 0.6 + 0.012 * i), 0.3, (0, 0, 1), tilt=turn)
s.solid((9.27, 7.27, 0), (9.73, 7.73, 0.62))

# A pipe on its way down from the hoist, above the wind chest.
lying_pipe(3.9, 5.7, 6.85, 2.5, 0.085)
ROPE = (196, 170, 120)
for x in (4.4, 5.35):
    s.rod((x, 6.85, 2.57), (4.85, 6.85, 4.9), 0.014, WOOD, ROPE, sides=4, caps=False)
    s.rod((x - 0.04, 6.85, 2.5), (x + 0.04, 6.85, 2.5), 0.092, WOOD, ROPE, sides=8, caps=False)     # the sling
s.rod((4.85, 6.8, 5.0), (4.85, 6.9, 5.0), 0.14, WOOD, OAK_DARK, sides=10)
s.rod((4.85, 6.85, 5.1), (4.85, 6.85, H), 0.02, STEEL, (60, 60, 66), sides=4, caps=False)
s.rod((4.72, 6.85, 5.0), (FA - 0.03, 6.45, 0.75), 0.012, WOOD, ROPE, sides=4, caps=False)
for ring_, z in ((0.19, 0.03), (0.15, 0.065)):                       # the rest of the rope, coiled on the floor
    for k in range(10):
        a, b = k * math.pi / 5, (k + 1) * math.pi / 5
        s.rod((3.85 + ring_ * math.cos(a), 6.3 + ring_ * math.sin(a), z), (3.85 + ring_ * math.cos(b), 6.3 + ring_ * math.sin(b), z),
              0.022, WOOD, ROPE, sides=4, caps=False)

# ------------------------------------------------------------------------------------------------------------- up in the loft
# Hides of leather over two horses, felt on a rack at the back wall, and crates.
HIDES = ((150, 92, 52), (188, 138, 84), (104, 60, 36), (206, 168, 120))
# Half a skin as it hangs down from its spine: along the spine -1 to 1, and how far down.
SKIN = ((-1.0, 0.0), (1.0, 0.0), (0.82, 0.2), (1.05, 0.42), (0.62, 0.5), (0.7, 0.86), (0.34, 0.7), (0.05, 0.93), (-0.4, 0.72), (-0.72, 0.9),
        (-0.66, 0.52), (-1.05, 0.4), (-0.8, 0.18))


def horse(x, y0_, y1_, z, colours):
    """A wooden horse along y with skins over it."""
    for y in (y0_, y1_ - 0.06):
        for dx in (-0.3, 0.24):
            s.box((x + dx, y, z), (x + dx + 0.06, y + 0.06, z + 0.92), WOOD, OAK_DARK, skip='z')
    s.box((x - 0.06, y0_, z + 0.86), (x + 0.06, y1_, z + 0.94), WOOD, OAK)
    for i, colour in enumerate(colours):
        middle = y0_ + (y1_ - y0_) * (i + 0.5) / len(colours) + 0.04 * (i - 1)
        half, long = (y1_ - y0_) / len(colours) * 0.62, 0.78 + 0.08 * ((i + 1) % 3)
        high = z + 0.945 + 0.006 * i
        for side in (-1, 1):
            ring = [(x + side * (0.02 + 0.3 * min(down * 2.2, 1) + 0.008 * i), middle + u * half * side, high - down * long) for u, down in SKIN]
            # a fan from the spine, because the outline goes in and out
            spine = (x + side * 0.02, middle, high)
            for a, b in zip(ring, ring[1:] + ring[:1]):
                s.face([spine, a, b], (side, 0, 0.3), GRAIN, colour, tile=0.7, light=1.0 if side < 0 else 0.82)
                s.face([spine, a, b], (-side, 0, -0.3), GRAIN, colour, tile=0.7, light=0.5)
    s.solid((x - 0.34, y0_, z), (x + 0.32, y1_, z + 0.98))


horse(12.6, 3.0, 4.9, LOFT_H, HIDES[:3])
horse(12.6, 5.8, 7.7, LOFT_H, (HIDES[3], HIDES[0], HIDES[1]))

FELT = ((150, 40, 36), (52, 96, 60), (214, 204, 176), (62, 72, 116))
for x in (12.0, 13.7, 14.9):
    s.box((x, 0.02, LOFT_H), (x + 0.06, 0.5, LOFT_H + 1.45), WOOD, OAK_DARK, skip='zy')
for row, z in enumerate((0.16, 0.66, 1.16)):
    s.box((12.0, 0.04, LOFT_H + z - 0.04), (14.96, 0.5, LOFT_H + z), WOOD, OAK)
    for i, x in enumerate((12.1, 13.8)):
        for j, (y, radius) in enumerate(((0.19, 0.13), (0.39, 0.085))):
            colour = FELT[(row * 3 + i * 2 + j) % 4]
            length = (1.55, 1.05)[i]
            s.rod((x, y, LOFT_H + z + radius), (x + length, y, LOFT_H + z + radius), radius, GRAIN, colour, sides=8)
            # the end of the roll shows its turns
            for side, at in ((-1, x - 0.002), (1, x + length + 0.002)):
                stuff.disc((at, y, LOFT_H + z + radius), radius * 0.62, (side, 0, 0), GRAIN, tuple(int(c * 0.55) for c in colour))
                stuff.disc((at + side * 0.002, y, LOFT_H + z + radius), radius * 0.3, (side, 0, 0), GRAIN, colour)
s.solid((12.0, 0.02, LOFT_H), (14.96, 0.52, LOFT_H + 1.45))
for x, y, size, z in ((14.36, 2.28, 0.56, 0.0), (14.42, 2.34, 0.42, 0.56), (14.3, 7.42, 0.5, 0.0)):
    s.box((x, y, LOFT_H + z), (x + size, y + size, LOFT_H + z + size), WOOD, (190, 146, 96), solid=True, tile=size, fit=True)
    for k in (0.04, size - 0.09):
        s.box((x - 0.008, y - 0.008, LOFT_H + z + k), (x + size + 0.008, y + size + 0.008, LOFT_H + z + k + 0.05), WOOD, OAK_DARK)

# ------------------------------------------------------------------------------------------------------------- lamps


def lamp(x, y, h, top, radius=0.28):
    s.rod((x, y, h + 0.18), (x, y, top), 0.012, STEEL, (50, 50, 54), sides=4, caps=False)
    s.rod((x, y, h + 0.2), (x, y, h), 0.08, STEEL, (64, 96, 80), sides=8, end_radius=radius, caps=False, inside=True)
    ring = [(x + math.cos(a) * radius * 0.55, y + math.sin(a) * radius * 0.55, h + 0.07) for a in np.arange(8) * math.pi / 4]
    s.face(ring, (0, 0, -1), PLAIN, (255, 240, 196), light=1.35)


for x, y in ((3.0, 6.2), (8.6, 6.2), (8.6, 3.0)):
    lamp(x, y, 4.0, H)
lamp(13.2, 4.3, 2.05, LOFT_H - 0.2, 0.2)
lamp(13.3, 5.1, LOFT_H + 2.1, H, 0.24)

shell.make()
organ.make()
stuff.make()
clear.make(glass=True)

# ------------------------------------------------------------------------------------------------------------- the building
# The painted windows and doors of our corner go, and its solid block of collision is cut out where the room is.


def cut_building(low, high):
    a, b = L(*low), L(*high)
    p.change_building(parts=[cut.part(q, a, b) for q in p.building.parts])


for a, b in NORTH_WINDOWS:
    cut_building((a, D - 0.02, SILL), (b, NORTH_OUT + 0.06, HEAD))
for a, b in EAST_WINDOWS:
    cut_building((W - 0.02, a, SILL), (EAST_OUT + 0.06, b, HEAD))
cut_building((NICHE_N[0] + 0.005, NICHE_BACK - 0.12, -0.3), (NICHE_N[1] - 0.005, NICHE_BACK + 0.12, NICHE_H - 0.005))
cut_building((NICHE_EAST - 0.12, NICHE_E[0] + 0.005, -0.3), (NICHE_EAST + 0.12, NICHE_E[1] - 0.005, NICHE_H - 0.005))
p.change_building(collision=cut.collision(p.building.collision, L(-0.02, -0.02, -0.5), L(EAST_OUT + 0.06, NORTH_OUT + 0.02, H + 0.3)))

# ------------------------------------------------------------------------------------------------------------- the doors
p.door('glass', L(DOOR_N[0] - 0.03, PLANE_N, 0), 0, (-88, 88))
p.door('glass', L(DOOR_N[1] + 0.03, PLANE_N, 0), 180, (-88, 88))
p.door('worn', L(PLANE_E, DOOR_E[0] - 0.03, 0), 90, (-88, 88))

# ------------------------------------------------------------------------------------------------------------- settings and people
low, high = Wd(-0.2, -0.2, -1.0), Wd(W + 0.15, D + 0.15, H + 0.3)
p.ini = '''[Indoor.OrganBuilderSF]
; the workshop of the organ builder; the building never had an enex
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
NameText=Vogel Organ Works
Sky=4
Windows=1
''' % (*low, *high)

h = life.Home(p)
for name, x, y, z in (('street', 6.58, 11.6, -0.06), ('door', 6.58, 8.2, 0), ('mid', 6.6, 5.6, 0), ('east', 10.0, 5.6, 0), ('under', 11.9, 4.3, 0),
                      ('bench', 13.3, 2.4, 0), ('harm', 13.9, 5.45, 0), ('cast', 11.0, 7.6, 0), ('table', 11.75, 6.2, 0), ('console', 6.6, 4.6, 0), ('rug', 8.55, 6.3, 0)):
    h.point(name, *L(x, y, z))
h.link('street', 'door', 'mid', 'east', 'under', 'bench')
h.link('under', 'harm')
h.link('east', 'cast')
h.link('east', 'table')
h.link('mid', 'console')
h.link('mid', 'rug')


def spot(name, point, x, y, look, action, up=0.0):
    hx, hy, hz = L(x, y, 0)
    h.spot(name, point, (hx, hy), look, action, hz, up)


spot('voice', 'bench', 13.0, 1.45, (0, -1), 'wash')
spot('organ', 'console', 5.35, 4.3, (-0.45, -1), 'look')
spot('harmonium', 'harm', 13.45, 6.6, (1, 0), 'sit', 0.13)
spot('casting', 'cast', 11.0, 8.2, (0, 1), 'stand')
spot('waiting', 'rug', WAIT_X, WAIT_Y, (0, -1), 'sit', 0.09)
spot('list', 'door', 8.0, 8.65, (0, 1), 'talk')
h.away(*L(-6.0, 13.5, -0.06))
h.away(*L(19.0, 13.5, -0.06))
h.away_during('RIOT2', 'SWEET6', 'FINALEC')
h.person(95, 'man', {8: 'voice', 12: 'harmonium', 13: ('voice', 'organ'), 19: 'out'})     # Mr Vogel, the builder
h.person(170, 'man', {8: 'casting', 12: 'out', 13: 'casting', 17: 'out'})                  # the apprentice
h.person(68, 'man', {9: 'waiting', 11: 'list', 12: 'out', 14: 'waiting', 16: 'list', 18: 'out'})                # Father Doyle, who waits

# ------------------------------------------------------------------------------------------------------------- what must work
# What the checks cannot know: the loft covers the east end only, and its windows start low over its floor.
p.explain('without a visible floor at [-2.056', 'the loft covers only the east end; below the rest is the plank floor of the room')
p.explain('people fall through a hole of 83', 'the same: that is the open part of the room, seen from the height of the loft')
for at in ('[-2059.9     6.8]', '[-2057.5     6.8]', '[-2055.2     6.8]', '[-2052.2     6.8]', '[-2049.9     6.8]', '[-2047.6     6.8]',
           '[-2046.3    -2.4]', '[-2.0463e+03  7.0000e-01]', '[-2046.3     3. ]', '[-2046.3     5.3]', '[-2.0462e+03  6.0000e-01]'):
    p.explain('door opening at %s (floor 2)' % at, 'a window, not a door: its sill is 27 cm above the floor of the loft, and solid glass closes it')
p.explain('people walk through ar_organbuilder0, 0.9 x 0.3 m', 'the ropes of the hoist, above the heads of the people downstairs')
p.explain('or_shavings is see-through', 'the shavings are a decal 2 mm over the opaque plank floor')
stairs.add(p, L(STAIR[0], 0.6, 0), L(STAIR[1], 0.6, LOFT_H), STAIR[3] - STAIR[2], STEPS)
p.street = Wd(6.58, 11.6, 0.2)
p.goals = {name: Wd(x, y, z + 0.1) for name, x, y, z in (
    ('inside the door', 6.6, 8.5, 0), ('at the organ', 5.35, 4.4, 0), ('at the bench of the organ', 3.9, 4.7, 0), ('at the bellows', 1.3, 2.3, 0),
    ('at the racks', 1.2, 6.0, 0), ('at the workbench', 2.5, 8.3, 0), ('at the voicing bench', 13.3, 1.7, 0), ('at the side door', 13.9, 4.1, 0),
    ('at the harmonium', 12.9, 5.9, 0), ('at the foot of the stair', 7.25, 1.6, 0), ('at the top of the stair', 11.2, 0.6, LOFT_H),
    ('in the loft', 12.3, 8.0, LOFT_H), ('between the small organ and the racks', 1.15, 5.5, 0), ('behind the small organ', 2.6, 6.55, 0),
    ('at the saw table', 7.7, 4.2, 0), ('at the rug', 8.55, 6.5, 0))}
EYES = [Wd(x, y, q) for x, y, q in ((6.6, 8.6, 1.65), (3.0, 5.0, 1.65), (10.0, 5.0, 1.65), (13.3, 4.0, 1.65), (1.5, 7.5, 1.65), (13.4, 8.0, 1.65),
                                    (13.9, 2.0, 1.65), (11.4, 7.8, LOFT_H + 1.6), (13.9, 4.6, LOFT_H + 1.6), (7.5, 8.0, 3.8))]

# ------------------------------------------------------------------------------------------------------------- pictures
VIEWS = {  # name: (eye, target) in the room frame
    'from_door': ((6.6, 8.9, 1.7), (4.8, 1.0, 2.5)),
    'organ': ((9.6, 7.0, 1.6), (3.6, 1.0, 2.9)),
    'console': ((4.6, 4.55, 1.65), (3.8, 2.9, 1.05)),
    'racks': ((5.5, 3.5, 1.7), (0.3, 6.2, 1.5)),
    'bellows': ((2.6, 3.7, 1.7), (0.9, 0.6, 0.7)),
    'workbench': ((3.9, 6.4, 1.7), (1.9, 9.7, 1.5)),
    'casting': ((8.0, 6.2, 1.9), (11.8, 9.5, 0.7)),
    'list': ((8.3, 7.7, 1.6), (8.55, 9.75, 1.8)),
    'breaks': ((11.9, 4.7, 1.7), (14.6, 8.3, 0.9)),
    'voicing': ((12.1, 2.7, 1.75), (13.4, 0.3, 1.0)),
    'name': ((12.95, 1.35, 1.45), (12.9, 0.8, 1.0)),
    'stair': ((5.6, 5.2, 2.0), (10.6, 0.5, 1.7)),
    'loft': ((11.3, 1.0, LOFT_H + 1.65), (13.2, 7.0, LOFT_H + 0.4)),
    'from_loft': ((10.95, 8.0, LOFT_H + 1.6), (3.0, 2.0, 1.6)),
    'east_side': ((9.0, 8.5, 1.7), (14.5, 3.0, 1.6)),
    'yard': ((-1.0, 22.0, 3.0), (8.0, 9.5, 2.8)),
    'side': ((19.5, 14.0, 2.2), (15.0, 3.5, 2.2)),
    'door_out': ((6.0, 12.6, 1.7), (6.8, 8.0, 1.6)),
    'window_out': ((12.0, 17.0, 1.7), (13.6, 8.0, 3.6)),
    'middle': ((5.6, 8.3, 2.5), (2.6, 4.9, 0.6)),
    'rug': ((6.5, 5.0, 2.0), (9.0, 7.7, 0.5)),
    'cart': ((6.6, 6.9, 1.8), (4.7, 9.2, 0.5)),
    'felt': ((11.6, 3.4, LOFT_H + 1.6), (13.6, 0.2, LOFT_H + 0.5)),
}
WHO = (('voice', 95, (13.0, 1.45), (13.0, 0.4)), ('casting', 170, (11.0, 8.2), (11.0, 9.5)), ('list', 68, (8.0, 8.65), (8.55, 9.7)))


PEDS = {95: 'wmost', 170: 'somyst', 68: 'wmoprea'}


def people():
    return [film.person(PEDS[n], Wd(x, y, 0), Wd(lx, ly, 0)) for _, n, (x, y), (lx, ly) in WHO]


def picture(name, size=(1600, 1000), things=None):
    eye, target = VIEWS[name]
    return scene.picture(things or p.things(), Wd(*eye), Wd(*target), size, 80)


def contact(images, columns=2):
    w, h_ = images[0].size
    out = Image.new('RGB', (w * columns, h_ * ((len(images) + columns - 1) // columns)))
    for i, im in enumerate(images):
        out.paste(im, (w * (i % columns), h_ * (i // columns)))
    return out


def plan(cut_h):
    top = Wd(W / 2, D / 2, 19)
    return scene.picture(p.things() + people(), top, Wd(W / 2, D / 2 + 0.01, 0), (1300, 900), 50, cut=ORIGIN[2] + cut_h, swings=p)


def draw(folder):
    """Every view in full size into tmp/, the sheet of the best ones and the plan."""
    os.makedirs(os.path.join(folder, 'tmp'), exist_ok=True)
    things = p.things() + people()
    names = [a for a in sys.argv[1:] if a in VIEWS] or list(VIEWS)
    for name in names:
        picture(name, things=things).save(os.path.join(folder, 'tmp', name + '.png'))
    contact([picture(n, (800, 450), things) for n in ('organ', 'middle', 'rug', 'racks', 'breaks', 'stair')]).save(os.path.join(folder, 'progress.png'))
    contact([plan(2.4), plan(5.0)]).save(os.path.join(folder, 'plan.png'))


if __name__ == '__main__':
    folder = p.save()
    if 'pictures' in sys.argv[1:]:
        draw(folder)
    else:
        problems = sets.clashes(p) + p.check(EYES) + h.check()
        print('\n'.join(problems) or 'every check passed')
        p.save()
