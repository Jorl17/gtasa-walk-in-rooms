"""Ibarra's lock and key shop, third generation, behind the closed shop front with the red tiles south of City Hall (`lacityhall3_lan`).

A narrow, high room with a gallery at the back. The west wall holds keys from the floor to the ceiling, each on a hook with a tag:
people left them when a house came down, a car was sold or a hotel closed. None of them fits anything any more. The counter stands
before that wall. Under the gallery are the two cutting machines, the blank drawers and the apprentice's practice door with seven
locks. Up the stair, cut-open locks from every century hang over a reading desk. Under the stair stands the safe that nobody has
opened since 1931, with the book of those who tried.

The small story, for people who look: among the keys behind the counter one hook is empty. Its tag says that the house is gone, and
that Mrs. Reyes came back for the key anyway.

Coordinates in this file: u from the west wall to the east, v from the street wall to the back, w up from the floor."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

import cut
import film
import life
import pictures
import scene
import sets
import stairs
from place import Place

p = Place('KeyMakerLS', 'lacityhall3_lan', (1450, -1862), 100820)

# The inner corner at the street, west, on the floor. The front of the building is at y -1862.77 there, the pavement at 12.55.
ORIGIN = p.building.local([(1446.15, -1862.62, 12.62)])[0]
W, D, H = 6.0, 9.2, 5.1                      # the room
FACADE = -0.15                               # v of the front of the building, on the ground floor
SLAB_TOP, SLAB_UNDER, EDGE = 2.55, 2.40, 6.0  # the gallery, and v of its front edge
DOOR_U = 3.03
DOOR = (DOOR_U - 0.445, DOOR_U + 0.445)
WINDOWS = ((0.40, 2.34), (3.68, 5.56))       # in the two painted windows
SILL, HEAD = 0.62, 2.48
TRANSOM = (2.13, 2.43)
DADO = 0.95
STAIR_U0, FOOT, STEPS = 4.80, 1.95, 15       # the stair runs along the east wall up to the gallery
RISE, GOING = SLAB_TOP / STEPS, (EDGE - FOOT) / STEPS


def L(u, v, w=0.0):
    """A point of the room in the frame of the building."""
    return tuple(ORIGIN + (u, v, w))


# ---- 1. The building: take out the room and the glass of the painted shop front.
HOLES = [(a, b, SILL, HEAD) for a, b in WINDOWS] + [(*DOOR, -0.07, 2.07), (*DOOR, *TRANSOM)]
parts = [cut.part(q, L(0, -0.02, -0.12), L(W, D, H + 0.02)) for q in p.building.parts]
solid = cut.collision(p.building.collision, L(0, -0.02, -0.02), L(W, D, H + 0.02))
for u0, u1, w0, w1 in HOLES:
    parts = [cut.part(q, L(u0, -0.75, w0), L(u1, 0.02, w1)) for q in parts]
    solid = cut.collision(solid, L(u0, -0.75, w0), L(u1, 0.02, w1))
p.change_building(parts, solid)


# ---- 2. Textures of our own.
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def fitted(d, text, size, name, width):
    face = font(size, name)
    while d.textlength(text, font=face) > width:
        size -= 1
        face = font(size, name)
    return face


BRASS, STEEL_C, IRON, COPPER = (196, 160, 74), (176, 180, 186), (86, 80, 74), (170, 104, 66)
TAG_WORDS = ('RM 12', 'SHED', 'BACK', 'CELLAR', 'PIER 9', 'ATTIC', 'GARAGE', 'BARN', 'TRUNK', 'DESK', 'MAIL', 'RM 31', 'No. 4',
             'BOAT', 'TRUCK', 'HOTEL', 'GATE', '1968', 'UPSTAIRS', 'PANTRY', 'LOCKER 7', 'OFFICE', 'RM 7', '22 ELM', 'MAMA', 'CLUB')


def key_sheet():
    """8 x 8 hooks of the key wall, a key and a tag on each, on stained boards. One cell is 14 cm wide and 17 cm high."""
    rng = random.Random(1931)
    S, C = 2, 128
    image = Image.new('RGB', (8 * C * S, 8 * C * S), (66, 52, 42))
    d = ImageDraw.Draw(image)
    for x in range(0, 8 * C * S, 4):   # grain
        d.line((x, 0, x, 8 * C * S), fill=(62 + rng.randint(-5, 7), 49 + rng.randint(-4, 5), 39), width=3)
    for row in range(8):
        y = row * C * S
        d.rectangle((0, y + 6, 8 * C * S, y + 16), fill=(44, 33, 26))  # the strip that holds the hooks
        for column in range(8):
            x = column * C * S + C * S // 2 + rng.randint(-10, 10)
            top = y + 16 + rng.randint(-2, 4)
            colour = rng.choice((BRASS, BRASS, STEEL_C, STEEL_C, IRON, COPPER))
            light = tuple(min(255, c + 55) for c in colour)
            d.ellipse((x - 5, y + 6, x + 5, y + 18), fill=(190, 190, 186))
            d.line((x, y + 14, x, top + 14), fill=(190, 190, 186), width=4)
            r = rng.randint(22, 32)
            bow = (x - r, top + 10, x + r, top + 10 + int(r * rng.choice((1.4, 1.7, 2.0))))
            shape = rng.choice(('round', 'round', 'square', 'clover'))
            if shape == 'round':
                d.ellipse(bow, outline=colour, width=11)
                d.arc(bow, 150, 250, fill=light, width=4)
            elif shape == 'square':
                d.rounded_rectangle(bow, radius=12, outline=colour, width=12)
            else:
                m = (bow[1] + bow[3]) // 2
                for cx, cy in ((x, bow[1] + 14), (x - 14, m + 4), (x + 14, m + 4)):
                    d.ellipse((cx - 15, cy - 15, cx + 15, cy + 15), outline=colour, width=8)
            end = bow[3] + rng.randint(62, 110)
            d.rectangle((x - 7, bow[3] - 3, x + 7, end), fill=colour)
            d.line((x - 5, bow[3], x - 5, end), fill=light, width=3)
            side = rng.choice((-1, 1))
            if rng.random() < 0.5:   # a flat key with teeth
                for k in range(rng.randint(3, 6)):
                    z = end - 10 - k * 11
                    d.rectangle((min(x, x + side * rng.randint(12, 20)), z, max(x, x + side * 7), z + 7), fill=colour)
            else:                    # an old key with a bit
                d.rectangle((min(x, x + side * 28), end - 30, max(x, x + side * 28), end - 4), fill=colour)
                d.rectangle((min(x + side * 14, x + side * 20), end - 22, max(x + side * 14, x + side * 20), end - 4), fill=(62, 49, 39))
            # the tag on its string
            tx = x + rng.choice((-1, 1)) * rng.randint(30, 52)
            ty = top + rng.randint(105, 150)
            d.line((x, bow[1] + 6, tx, ty), fill=(186, 174, 150), width=2)
            tag = Image.new('RGBA', (108, 52), (0, 0, 0, 0))
            t = ImageDraw.Draw(tag)
            paper = rng.choice(((226, 208, 164), (232, 222, 190), (214, 190, 140), (222, 214, 200), (200, 214, 206)))
            t.polygon([(14, 0), (107, 0), (107, 51), (14, 51), (0, 38), (0, 13)], fill=paper)
            t.ellipse((7, 21, 17, 31), fill=(90, 74, 52))
            word = rng.choice(TAG_WORDS)
            t.text((24, 8), word, font=fitted(t, word, 30, 'Inkfree', 78), fill=(40, 36, 60))
            tag = tag.rotate(rng.uniform(-24, 24), expand=True, resample=Image.BICUBIC)
            image.paste(tag, (int(tx - tag.width / 2), int(ty - 8)), tag)
    return image.resize((8 * C, 8 * C), Image.LANCZOS)


p.texture('ar_kmkeys', key_sheet())

# One sheet of 1024 x 1024 for signs, papers, labels and photos.
_signs = Image.new('RGB', (1024, 1024), (60, 44, 34))
SIGN = {}


def panel(name, box, ground, lines, border=None, aged=True):
    """lines: (text, size, font, colour), centred, each one shrunk until it fits."""
    x0, y0, x1, y1 = box
    im = Image.new('RGB', (x1 - x0, y1 - y0), ground)
    d = ImageDraw.Draw(im)
    w, h = im.size
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=3)
    sized = [(text, fitted(d, text, size, face, w * 0.88), colour) for text, size, face, colour in lines]
    total = sum(f.size * 1.22 for _, f, _ in sized)
    y = (h - total) / 2
    for text, f, colour in sized:
        d.text(((w - d.textlength(text, font=f)) / 2, y), text, font=f, fill=colour)
        y += f.size * 1.22
    if aged:
        noise = np.random.default_rng(x0 + y0 * 7).normal(0, 4, (h, w, 1))
        im = Image.fromarray(np.clip(np.asarray(im, float) + noise, 0, 255).astype(np.uint8))
    _signs.paste(im, (x0, y0))
    SIGN[name] = box


INK, PAPER, CARD, GOLD, GREEN = (40, 34, 40), (232, 224, 200), (222, 206, 164), (224, 184, 90), (34, 62, 50)
panel('board', (0, 0, 640, 128), GREEN, [('IBARRA  LOCK & KEY', 58, 'georgiab', GOLD), ('KEYS CUT  SINCE 1921', 36, 'georgia', GOLD)], border=GOLD)
panel('cut', (640, 0, 1024, 128), CARD, [('KEYS CUT', 56, 'georgiab', INK), ('while you wait', 40, 'Inkfree', (150, 40, 36))], border=INK)
panel('reyes', (0, 128, 384, 384), (228, 210, 164), [('Mrs. Reyes', 58, 'Inkfree', INK), ('front door, Ash St.', 34, 'Inkfree', INK),
                                               ('house pulled down 1974', 30, 'Inkfree', INK), ('CAME BACK FOR IT', 40, 'Inkfree', (160, 30, 30)),
                                               ('anyway. May 1989', 34, 'Inkfree', (160, 30, 30))])
panel('rule', (384, 128, 768, 320), PAPER, [('NO COPIES', 52, 'arialbd', INK), ('of a key for a door', 30, 'georgia', INK),
                                            ('that you cannot show us.', 30, 'georgia', INK), ('- the management', 24, 'georgiai', INK)])
panel('prices', (768, 128, 1024, 448), CARD, [('PRICES', 40, 'georgiab', INK), ('house key    $1', 28, 'Inkfree', INK),
                                              ('car key    $3', 28, 'Inkfree', INK), ('old iron key   $8', 28, 'Inkfree', INK),
                                              ('new lock   $12', 28, 'Inkfree', INK), ('opening a trunk  $5', 28, 'Inkfree', INK),
                                              ('the safe: ask', 28, 'Inkfree', INK)], border=INK)
panel('practice', (384, 320, 768, 420), (60, 48, 36), [('PRACTICE DOOR', 44, 'georgiab', GOLD), ('seven locks, one morning', 26, 'georgiai', GOLD)], border=GOLD)
panel('safeplate', (384, 420, 640, 480), (176, 142, 66), [('HARTMAN SAFE WORKS', 26, 'georgiab', (50, 36, 16)), ('No. 1188', 20, 'georgia', (50, 36, 16))], border=(90, 70, 30), aged=False)
panel('nocourage', (0, 384, 384, 512), PAPER, [('SHUT SINCE 1931.', 34, 'Inkfree', INK), ('Please do not', 28, 'Inkfree', INK), ('encourage it.', 28, 'Inkfree', INK)])

# The open book on the safe.
book = Image.new('RGB', (512, 320), (226, 216, 188))
d = ImageDraw.Draw(book)
d.line((256, 0, 256, 320), fill=(150, 136, 110), width=5)
entries = (('1931  J. Ibarra (lost the paper)', '1958  man from the bank, 2 days'), ('1933  Ibarra again, by ear', '1963  a professor. no.'),
           ('1936  the maker sent a man', '1971  R. Ibarra, age 9, with spoon'), ('1940  Mr. Cole, locksmith, SF', '1977  two sailors. removed.'),
           ('1947  Ibarra, on his birthday', '1984  R. Ibarra, no spoon'), ('1952  a medium from Las Venturas', '1990  lady with a dream. no.'))
for i, pair in enumerate(entries):
    for j, text in enumerate(pair):
        x, y = 12 + j * 260, 44 + i * 42
        d.line((x, y + 26, x + 232, y + 26), fill=(170, 180, 196), width=1)
        d.text((x, y), text, font=fitted(d, text, 22, 'Inkfree', 232), fill=(36, 36, 80))
for j in range(2):
    d.text((28 + j * 256, 10), 'WHO TRIED THE SAFE', font=fitted(d, 'WHO TRIED THE SAFE', 18, 'georgiab', 200), fill=(90, 40, 30))
_signs.paste(book, (0, 512))
SIGN['book'] = (0, 512, 512, 832)

LABELS = (('rome', 'ROME', 'ward lock, bronze'), ('spain', '1620', 'chest lock, iron'), ('lever', '1784', 'lever lock'),
          ('pad', '1855', 'spring padlock'), ('pin', '1861', 'pin cylinder'), ('time', '1888', 'bank time lock'),
          ('hotel', '1912', 'hotel mortise'), ('car', '1954', 'car door'))
for i, (name, year, what) in enumerate(LABELS):
    x, y = 512 + i % 2 * 256, 512 + i // 2 * 80
    panel(name, (x, y, x + 256, y + 80), PAPER, [(year, 38, 'georgiab', INK), (what, 24, 'georgiai', INK)])


def portrait(model, box):
    """An old photo of one of the family: a person of the game before a plain cloth."""
    x0, y0, x1, y1 = box
    who = film.person(model, p.world(L(2.0, 3.0))[0], p.world(L(2.0, 2.0, 1.0))[0])
    eye, target = p.world(L(2.12, 1.85, 1.62))[0], p.world(L(2.0, 3.0, 1.55))[0]
    im = scene.picture([who], eye, target, ((x1 - x0) * 3, (y1 - y0) * 3), 40, textures=512).resize((x1 - x0, y1 - y0), Image.LANCZOS)
    a = np.asarray(im, float)
    a[(abs(a - (150, 185, 215)) <= 3).all(2)] = (120, 116, 108)
    im = ImageOps.colorize(ImageOps.grayscale(Image.fromarray(a.astype(np.uint8))), (38, 26, 18), (240, 224, 190))
    ImageDraw.Draw(im).rectangle((0, 0, im.width - 1, im.height - 1), outline=(232, 222, 196), width=8)
    _signs.paste(im, (x0, y0))


for i, model in enumerate(('hmori', 'hmost', 'hmyri')):
    portrait(model, (i * 170, 832, i * 170 + 160, 1024))
    SIGN['family%d' % i] = (i * 170, 832, i * 170 + 160, 1024)
shopfront = pictures.photo(tuple(p.world(L(5.0, -9.0, 1.7))[0]), tuple(p.world(L(3.0, 0.0, 1.4))[0]), (256, 192), radius=60, old=True, lod=False)
_signs.paste(shopfront, (512, 832))
SIGN['shopphoto'] = (512, 832, 768, 1024)
face = Image.new('RGB', (256, 192), (232, 224, 200))  # a clock
d = ImageDraw.Draw(face)
d.ellipse((33, 1, 223, 191), fill=(236, 232, 216), outline=(120, 90, 40), width=10)
for k in range(12):
    a = k * math.pi / 6
    d.line((128 + 68 * math.sin(a), 96 - 68 * math.cos(a), 128 + 80 * math.sin(a), 96 - 80 * math.cos(a)), fill=INK, width=5 if k % 3 == 0 else 2)
d.line((128, 96, 92, 72), fill=INK, width=8)
d.line((128, 96, 140, 30), fill=INK, width=5)
_signs.paste(face, (768, 832))
SIGN['clock'] = (801, 833, 991, 1023)
for i, word in enumerate(('RM 14', 'CELLAR', 'No. 9', 'PORCH')):
    tag = Image.new('RGB', (64, 64), (226, 208, 164) if i % 2 else (232, 222, 190))
    d = ImageDraw.Draw(tag)
    d.ellipse((27, 6, 37, 16), fill=(90, 74, 52))
    d.text((32 - d.textlength(word, font=fitted(d, word, 24, 'Inkfree', 56)) / 2, 26), word, font=fitted(d, word, 24, 'Inkfree', 56), fill=INK)
    _signs.paste(tag, (768 + i * 64, 448))
    SIGN['tag%d' % i] = (768 + i * 64, 448, 832 + i * 64, 512)
p.texture('ar_kmsigns', _signs)

ledger = Image.new('RGB', (256, 256), (228, 218, 190))   # the open order book on the counter
d = ImageDraw.Draw(ledger)
scrawl = random.Random(7)
d.line((128, 0, 128, 256), fill=(140, 124, 100), width=3)
for y in range(30, 250, 16):
    for x in (10, 138):
        d.line((x, y, x + 108, y), fill=(168, 178, 196))
        if scrawl.random() < 0.7:
            word = '%s  $%d' % (scrawl.choice(('2 house keys', '1 car key', 'padlock', 'trunk', 'new lock', 'mailbox key')), scrawl.randint(1, 12))
            d.text((x + 3, y - 14), word, font=font(13, 'Inkfree'), fill=(40, 40, 80))
p.texture('ar_kmledger', ledger)

drawer = Image.new('RGB', (256, 256), (128, 88, 52))   # 4 x 4 little drawers with a brass handle and a number
d = ImageDraw.Draw(drawer)
for i in range(16):
    x, y = i % 4 * 64, i // 4 * 64
    d.rectangle((x + 1, y + 1, x + 62, y + 62), outline=(60, 38, 22), width=3)
    d.rectangle((x + 5, y + 5, x + 58, y + 58), outline=(166, 120, 76), width=1)
    d.rectangle((x + 18, y + 12, x + 46, y + 28), fill=(230, 220, 190), outline=(176, 142, 66), width=2)
    number = str(101 + i * 3)
    d.text((x + 32 - d.textlength(number, font=font(13, 'Inkfree')) / 2, y + 12), number, font=font(13, 'Inkfree'), fill=INK)
    d.ellipse((x + 25, y + 37, x + 39, y + 49), fill=(206, 170, 80), outline=(110, 84, 30), width=2)
p.texture('ar_kmdrawer', drawer)

# ---- 3. Our models: one for the solid things, one for the glass.
s = sets.Set(p, 'keymaker', ORIGIN, -90, 1)   # facing -90: the frame of the set is (u, v, w)
m = s.mesh
panes = sets.Mesh(s)
_metal = np.random.default_rng(3).normal(226, 9, (64, 1, 1)) + np.random.default_rng(4).normal(0, 4, (64, 64, 1))
_plaster = np.random.default_rng(5).normal(236, 5, (128, 128, 1)) + np.random.default_rng(6).normal(0, 2, (128, 128, 3))
p.texture('ar_kmplaster', Image.fromarray(np.clip(_plaster, 0, 255).astype(np.uint8)).resize((64, 64), Image.BILINEAR), plain=True)
p.texture('ar_kmmetal', Image.fromarray(np.clip(np.repeat(_metal, 3, 2), 0, 255).astype(np.uint8)), plain=True)
WOODT, WALLT, STEELT = sets.WOOD, 'ar_kmplaster', 'ar_kmmetal'
CREAM_W, GREEN_W = (228, 214, 180), (86, 116, 96)
OAK, DARKWOOD, MID = (190, 150, 112), (110, 78, 56), (150, 110, 80)
BRASSC, IRONC, BLACKC = (240, 190, 84), (92, 90, 92), (40, 38, 38)


def box(u0, v0, w0, u1, v1, w1, colour=OAK, texture=WOODT, solid=False, skip='', tile=1.0, light=1.0):
    m.box((u0, v0, w0), (u1, v1, w1), texture, colour, tile, solid=solid, skip=skip, light=light)


def card(name, centre, facing, width, height, up=(0, 0, 1), light=None, mesh=m):
    """A sign or paper of the sheet on a flat face. facing: the direction to the reader. up: the top of the paper."""
    c, n, up = (np.asarray(q, float) for q in (centre, facing, up))
    right = np.cross(up, n)
    right, up = right / np.linalg.norm(right) * width / 2, up / np.linalg.norm(up) * height / 2
    x0, y0, x1, y1 = SIGN[name]
    uv = np.array([(x0, y1), (x1, y1), (x1, y0), (x0, y0)], float) / 1024
    mesh.face([c - right - up, c + right - up, c + right + up, c - right + up], n, 'ar_kmsigns', uv=uv, light=light)


def wall(axis, at, facing, a0, a1, w0, w1, colour, texture=WALLT, holes=(), tile=2.0, solid=True):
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
            if solid:
                low, high = q.min(0), q.max(0)
                low[axis], high[axis] = sorted((at, at - facing * 0.1))
                m.solid(low, high)


# The front wall, with the two windows, the door and the light above it.
front_holes = HOLES
wall(1, 0.0, 1, 0, W, 0, DADO, GREEN_W, holes=front_holes)
wall(1, 0.0, 1, 0, W, DADO, H, CREAM_W, holes=front_holes)
# The other walls. The west wall is behind the keys and the drawers.
wall(0, 0.0, 1, 0, D, 0, H, (120, 96, 76), WOODT)
for axis, at, facing, a1 in ((0, W, -1, D), (1, D, -1, W)):
    wall(axis, at, facing, 0, a1, 0, DADO, GREEN_W)
    wall(axis, at, facing, 0, a1, DADO, H, CREAM_W, tile=4.0)
# A dark rail on top of the green paint, on the east and back walls, and a low one under the windows.
for u0, u1 in ((0.0, DOOR[0]), (DOOR[1], W)):
    box(u0, 0.0, DADO - 0.62, u1, 0.015, DADO - 0.58, DARKWOOD, skip='y')
box(W - 0.025, 0.0, DADO - 0.03, W, D, DADO + 0.03, DARKWOOD, skip='X')
box(0.4, D - 0.025, DADO - 0.03, W, D, DADO + 0.03, DARKWOOD, skip='Y')

# Floor boards and ceiling with three beams.
m.face([(0, 0, 0), (W, 0, 0), (W, D, 0), (0, D, 0)], (0, 0, 1), WOODT, (150, 118, 92), 1.4)
m.solid((0, -0.1, -0.1), (W, D, 0.0))
m.face([(0, 0, H), (W, 0, H), (W, D, H), (0, D, H)], (0, 0, -1), WALLT, (206, 192, 166), 2.5)
m.solid((0, 0, H), (W, D, H + 0.1))
for v in (1.5, 4.0, 6.6):
    box(0, v - 0.08, H - 0.16, W, v + 0.08, H, DARKWOOD, skip='Z')

# The reveals of the openings through the wall of the building, painted like the old door frame.
OLIVE = (128, 136, 96)
for u0, u1, w0, w1 in HOLES:
    w0 = max(w0, 0.0)
    for u, n in ((u0, 1), (u1, -1)):
        m.face([(u, FACADE, w0), (u, 0, w0), (u, 0, w1), (u, FACADE, w1)], (n, 0, 0), WALLT, OLIVE, 1.0)
    m.face([(u0, FACADE, w1), (u1, FACADE, w1), (u1, 0, w1), (u0, 0, w1)], (0, 0, -1), WALLT, OLIVE, 1.0)
    m.face([(u0, FACADE, w0), (u1, FACADE, w0), (u1, 0, w0), (u0, 0, w0)], (0, 0, 1), WOODT if w0 else WALLT, OAK if w0 else (150, 140, 120), 1.0)
# The glass, with slim frames. Each window has the upright bar that the painted one had.
for k, (u0, u1) in enumerate(WINDOWS):
    bar = u1 - 0.40 if k == 0 else u0 + 0.40
    for a, b, c, e in ((u0, u0 + 0.025, SILL, HEAD), (u1 - 0.025, u1, SILL, HEAD), (bar - 0.012, bar + 0.012, SILL, HEAD),
                       (u0, u1, SILL, SILL + 0.025), (u0, u1, HEAD - 0.025, HEAD)):
        box(a, -0.11, c, b, -0.07, e, (118, 108, 84), STEELT)
    panes.face([(u0, -0.09, SILL), (u1, -0.09, SILL), (u1, -0.09, HEAD), (u0, -0.09, HEAD)], (0, -1, 0), sets.CLEAR_GLASS)
    panes.solid((u0, -0.11, SILL), (u1, -0.07, HEAD))
panes.face([(DOOR[0], -0.09, TRANSOM[0]), (DOOR[1], -0.09, TRANSOM[0]), (DOOR[1], -0.09, TRANSOM[1]), (DOOR[0], -0.09, TRANSOM[1])],
           (0, -1, 0), sets.CLEAR_GLASS)
panes.solid((DOOR[0], -0.11, TRANSOM[0]), (DOOR[1], -0.07, TRANSOM[1]))
box(DOOR[0], -0.12, TRANSOM[0] - 0.06, DOOR[1], 0.0, TRANSOM[0], OLIVE, WALLT, solid=True)


# ---- 4. The window displays.
def ring(centre, radius, thick, axis, colour, parts=10, texture=STEELT, arc=(0, 360)):
    """A ring of bars around `axis` (0 to 2) of the room."""
    a, b = [k for k in range(3) if k != axis]
    angles = np.radians(np.linspace(*arc, parts + 1))
    points = []
    for t in angles:
        q = np.array(centre, float)
        q[a] += radius * math.cos(t)
        q[b] += radius * math.sin(t)
        points.append(q)
    for q0, q1 in zip(points, points[1:]):
        m.rod(q0, q1, thick, texture, colour, sides=3, caps=arc != (0, 360))


def eye_ring(u, v, w, outer, inner, colour, sides=8):
    """A flat ring that faces east, for the bow of a key that hangs before the wall."""
    a = np.arange(sides + 1) * 2 * math.pi / sides + math.pi / 2
    for p0, p1 in zip(a, a[1:]):
        q = [(u, v + r * math.cos(t), w + r * math.sin(t)) for r, t in ((inner, p0), (outer, p0), (outer, p1), (inner, p1))]
        m.face(q, (1, 0, 0), STEELT, colour, 0.3, light=1.0)


def padlock(u, v, w, size, colour, facing=-1):
    """A padlock that stands on the height w. facing: the direction along v that its keyhole shows."""
    half, deep = size / 2, size * 0.18
    outline = [(-0.55, 0), (0.55, 0), (1.0, 0.22), (1.0, 0.8), (-1.0, 0.8), (-1.0, 0.22)]
    for side in (-1, 1):
        m.face([(u + a * half, v + side * deep, w + b * size) for a, b in outline], (0, side, 0), STEELT, colour, 0.3)
    for (a0, b0), (a1, b1) in zip(outline, outline[1:] + outline[:1]):
        m.face([(u + a0 * half, v - deep, w + b0 * size), (u + a1 * half, v - deep, w + b1 * size), (u + a1 * half, v + deep, w + b1 * size),
                (u + a0 * half, v + deep, w + b0 * size)], (b1 - b0, 0, a0 - a1), STEELT, colour, 0.3)
    top, leg, thick = w + size * 1.12, size * 0.28, size * 0.07
    for a, b in (((u - leg, v, w + size * 0.8), (u - leg, v, top)), ((u - leg, v, top), (u + leg, v, top)), ((u + leg, v, top), (u + leg, v, w + size * 0.8))):
        m.rod(a, b, thick, STEELT, (190, 192, 196), sides=4)
    f = v + facing * size * 0.19
    m.face([(u - size * 0.07, f, w + size * 0.18), (u + size * 0.07, f, w + size * 0.18), (u + size * 0.07, f, w + size * 0.45),
            (u - size * 0.07, f, w + size * 0.45)], (0, facing, 0), STEELT, (30, 26, 22), 1.0)


for u0, u1 in WINDOWS:   # a shelf behind each window, on two brackets
    box(u0 - 0.04, 0.0, SILL - 0.05, u1 + 0.04, 0.34, SILL, MID, solid=True)
    for u in (u0 + 0.12, u1 - 0.12):
        box(u - 0.025, 0.0, SILL - 0.3, u + 0.025, 0.06, SILL - 0.05, DARKWOOD)
        m.rod((u, 0.3, SILL - 0.05), (u, 0.02, SILL - 0.3), 0.018, WOODT, DARKWOOD, sides=4)
    m.solid((u0 - 0.04, 0.0, 0.0), (u1 + 0.04, 0.34, SILL + 0.6))
# Left window: the old sign of the shop, a key as long as an arm, and padlocks.
big = (0.70, 0.20, SILL + 0.60)
for v_, n_ in ((0.17, -1), (0.23, 1)):   # the bow: a flat ring with two faces
    for k in range(12):
        t0, t1 = k * math.pi / 6, (k + 1) * math.pi / 6
        m.face([(big[0] + r * math.cos(t), v_, big[2] + r * math.sin(t)) for r, t in ((0.12, t0), (0.21, t0), (0.21, t1), (0.12, t1))],
               (0, n_, 0), STEELT, BRASSC, 0.3, light=1.0)
for k in range(12):
    t0, t1 = k * math.pi / 6, (k + 1) * math.pi / 6
    t = (t0 + t1) / 2
    m.face([(big[0] + 0.12 * math.cos(a), v_, big[2] + 0.12 * math.sin(a)) for v_, a in ((0.17, t0), (0.17, t1), (0.23, t1), (0.23, t0))],
           (-math.cos(t), 0, -math.sin(t)), STEELT, BRASSC, 0.3)
    m.face([(big[0] + 0.21 * math.cos(a), v_, big[2] + 0.21 * math.sin(a)) for v_, a in ((0.17, t0), (0.23, t0), (0.23, t1), (0.17, t1))],
           (math.cos(t), 0, math.sin(t)), STEELT, BRASSC, 0.3)
m.rod((big[0] + 0.17, big[1], big[2]), (big[0] + 1.12, big[1], big[2]), 0.042, STEELT, BRASSC, sides=8)
for u, long in ((1.52, 0.20), (1.66, 0.14), (1.71, 0.20)):
    box(u - 0.028, big[1] - 0.03, big[2] - long, u + 0.028, big[1] + 0.03, big[2], BRASSC, STEELT)
for u in (0.75, 1.20):   # the posts of the big key stay beside the sign KEYS CUT
    m.rod((u, 0.2, SILL), (u, 0.2, big[2] - 0.04), 0.012, STEELT, IRONC, sides=4)
for u, size, colour in ((0.55, 0.14, BRASSC), (0.84, 0.10, IRONC), (1.08, 0.17, (150, 100, 60)), (1.35, 0.09, BRASSC)):
    padlock(u, 0.17, SILL, size, colour)
card('cut', (1.58, 0.29, SILL + 0.11), (0, -1, 0), 0.54, 0.18)
card('cut', (1.58, 0.30, SILL + 0.11), (0, 1, 0), 0.54, 0.18)
# Right window: locks on a red cloth, on little steps.
box(3.78, 0.02, SILL, 5.46, 0.32, SILL + 0.012, (150, 44, 40), WALLT)
box(4.25, 0.14, SILL, 5.0, 0.30, SILL + 0.16, (132, 36, 34), WALLT)
for u, v, w, size, colour in ((3.98, 0.12, SILL, 0.15, IRONC), (4.45, 0.22, SILL + 0.16, 0.2, BRASSC), (4.82, 0.22, SILL + 0.16, 0.13, (150, 100, 60)),
                              (5.28, 0.13, SILL, 0.11, BRASSC)):
    padlock(u, v, w, size, colour)
for u in (4.3, 4.62, 4.95):   # loose keys lie on the cloth
    ring((u, 0.07, SILL + 0.018), 0.025, 0.006, 2, BRASSC, 8)
    box(u + 0.025, 0.062, SILL + 0.012, u + 0.13, 0.078, SILL + 0.022, BRASSC, STEELT)
    box(u + 0.10, 0.038, SILL + 0.012, u + 0.125, 0.065, SILL + 0.022, BRASSC, STEELT)
# The name board hangs at the top of the right window, to be read from the street.
box(4.13, 0.04, 2.07, 5.53, 0.07, 2.38, DARKWOOD)
card('board', (4.83, 0.036, 2.225), (0, -1, 0), 1.38, 0.28)
card('board', (4.83, 0.074, 2.225), (0, 1, 0), 1.38, 0.28)
for u in (4.25, 5.41):
    m.rod((u, 0.055, 2.38), (u, 0.055, HEAD), 0.005, STEELT, IRONC, sides=4, caps=False)

# ---- 5. The key wall: hooks from 0.95 m to the ceiling, along the whole west wall.
CELL_U, CELL_W = 0.14, 0.17
rng = random.Random(900)
KEYS_ON_WALL = 0


def keys_patch(v0, w0, columns, rows, at=0.006):
    """A patch of hooks cut from the sheet, facing east. v0, w0: its lower corner."""
    global KEYS_ON_WALL
    i, j = rng.randint(0, 8 - columns), rng.randint(0, 8 - rows)
    KEYS_ON_WALL += columns * rows
    v1, w1 = v0 + columns * CELL_U, w0 + rows * CELL_W
    # Who looks west has +v on the right.
    uv = np.array([(i, j + rows), (i + columns, j + rows), (i + columns, j), (i, j)], float) / 8
    m.face([(at, v0, w0), (at, v1, w0), (at, v1, w1), (at, v0, w1)], (1, 0, 0), 'ar_kmkeys', uv=uv, light=0.98)


for w_from, rows in ((DADO + 0.03, 8), (SLAB_TOP + 0.06, 14)):
    v, last = 0.32, D - 0.06
    while v < last - CELL_U:
        columns = min(4, int((last - v) / CELL_U))
        row = 0
        while row < rows:
            n = min(4, rows - row)
            keys_patch(v, w_from + row * CELL_W, columns, n)
            row += n
        v += columns * CELL_U
for w in (DADO, SLAB_TOP + 0.03, SLAB_TOP + 0.06 + 14 * CELL_W):
    box(0.0, 0.28, w - 0.015, 0.02, D, w + 0.03, DARKWOOD)
box(0.0, 0.27, DADO, 0.025, 0.31, H - 0.1, DARKWOOD)


def real_key(v, w, colour, long, side, old):
    """A key of real shape on a nail, in front of the wall, seen from the east."""
    u = 0.055
    m.rod((0.0, v, w), (u + 0.008, v, w), 0.004, STEELT, (190, 190, 186), sides=3, caps=False)
    eye_ring(u, v, w - 0.026, 0.028, 0.017, colour)
    box(u - 0.005, v - 0.0055, w - 0.05 - long, u + 0.005, v + 0.0055, w - 0.048, colour, STEELT, skip='xZ')
    if old:
        a, b = sorted((v, v + side * 0.026))
        box(u - 0.004, a, w - 0.05 - long, u + 0.004, b, w - 0.022 - long, colour, STEELT, skip='x')
    else:
        for k in range(3):
            a, b = sorted((v, v + side * (0.012 + 0.004 * (k % 2))))
            box(u - 0.004, a, w - 0.048 - long + k * 0.016, u + 0.004, b, w - 0.039 - long + k * 0.016, colour, STEELT, skip='x')


def manila(v, w, turn):
    """A tag on a string below a real key."""
    c, sn = math.cos(turn), math.sin(turn)
    points = [(0.066, v + a * c - b * sn, w + a * sn + b * c) for a, b in ((-0.02, -0.026), (0.02, -0.026), (0.02, 0.016), (0, 0.03), (-0.02, 0.016))]
    x0, y0, x1, y1 = SIGN['tag%d' % rng.randrange(4)]
    uv = np.array([(x0, y1), (x1, y1), (x1, y0 + 18), ((x0 + x1) / 2, y0), (x0, y0 + 18)], float) / 1024
    m.face(points, (1, 0, 0), 'ar_kmsigns', uv=uv, light=1.0)
    m.face([(0.064, v - 0.0015, w + 0.02), (0.064, v + 0.0015, w + 0.02), (0.064, v + 0.0015, w + 0.085), (0.064, v - 0.0015, w + 0.085)],
           (1, 0, 0), WALLT, (170, 156, 128), 0.3)


# Two rails with real keys behind the counter, and the empty hook with its tag.
EMPTY_V = 4.05
for row, w in enumerate((1.78, 1.50)):
    box(0.006, 1.15, w - 0.012, 0.022, 4.75, w + 0.022, DARKWOOD)
    for i in range(20 if row == 0 else 19):
        v = 1.25 + i * 0.178 + row * 0.085
        if row == 1 and abs(v - EMPTY_V) < 0.13:
            continue
        colour = rng.choice((BRASSC, BRASSC, (196, 200, 206), IRONC, (210, 140, 90)))
        long = rng.uniform(0.055, 0.1)
        real_key(v, w, colour, long, rng.choice((-1, 1)), rng.random() < 0.4)
        if rng.random() < 0.6:
            manila(v + rng.uniform(-0.01, 0.01), w - 0.10 - long, rng.uniform(-0.2, 0.2))
box(0.006, EMPTY_V - 0.11, 1.30, 0.04, EMPTY_V + 0.11, 1.53, (70, 50, 40))   # its own little board
for q0, q1 in (((0.072, EMPTY_V, 1.525), (0.072, EMPTY_V, 1.478)), ((0.072, EMPTY_V, 1.478), (0.072, EMPTY_V + 0.022, 1.478)),
               ((0.072, EMPTY_V + 0.022, 1.478), (0.072, EMPTY_V + 0.022, 1.498)), ((0.038, EMPTY_V, 1.52), (0.072, EMPTY_V, 1.52))):
    m.rod(q0, q1, 0.0045, STEELT, BRASSC, sides=4)
m.rod((0.070, EMPTY_V + 0.008, 1.482), (0.066, EMPTY_V + 0.015, 1.45), 0.0012, WALLT, (200, 190, 160), sides=3, caps=False)
card('reyes', (0.066, EMPTY_V + 0.015, 1.395), (1, 0, 0), 0.165, 0.11)

# Blank drawers along the foot of the key wall.
def drawers(u0, u1, v0, v1, w0, w1, facing):
    """A cabinet of little drawers, about 14 cm each, whole ones only. facing: (axis, side) of its front."""
    axis, side = facing
    box(u0, v0, w0, u1, v1, w1, MID, solid=True, skip=('xX' if axis == 0 else 'yY')[(side + 1) // 2])
    at = (u0, v0, w0)[axis] if side < 0 else (u1, v1, w1)[axis]
    a0, a1 = (v0, v1) if axis == 0 else (u0, u1)
    q = np.zeros((4, 3))
    q[:, axis], q[:, 1 - axis], q[:, 2] = at, (a0, a1, a1, a0), (w0, w0, w1, w1)
    n = np.zeros(3)
    n[axis] = side
    right = np.cross((0, 0, 1), n)
    t = q @ right
    columns, rows = round((a1 - a0) / 0.14), round((w1 - w0) / 0.14)   # one picture of the texture has 4 x 4 drawers
    uv = np.stack([(t - t.min()) / (a1 - a0) * columns / 4, (w1 - q[:, 2]) / (w1 - w0) * rows / 4], 1)
    m.face(q, n, 'ar_kmdrawer', uv=uv, light=0.95)


drawers(0.0, 0.32, 0.45, 5.2, 0.0, 0.90, (0, 1))
box(0.0, 0.42, 0.90, 0.35, 5.23, 0.93, DARKWOOD)

# ---- 6. The counter, with the brass bell, and what lies on it.
CU0, CU1, CV0, CV1, CH = 1.34, 1.90, 2.05, 4.65, 0.98
box(CU0 + 0.06, CV0 + 0.04, 0.0, CU1 - 0.04, CV1 - 0.04, CH - 0.05, (140, 100, 70), solid=False)
box(CU0, CV0, CH - 0.05, CU1, CV1, CH, (176, 128, 84))
m.solid((CU0, CV0, 0), (CU1, CV1, CH))
for k in range(4):
    a = CV0 + 0.10 + k * 0.625
    box(CU1 - 0.04, a, 0.14, CU1 - 0.02, a + 0.52, CH - 0.17, (172, 126, 86))
    box(CU1 - 0.022, a + 0.06, 0.20, CU1 - 0.014, a + 0.46, CH - 0.23, (132, 94, 64))
box(CU1 - 0.04, CV0, 0.02, CU1, CV1, 0.10, DARKWOOD)
# the bell
m.rod((1.72, 2.95, CH), (1.72, 2.95, CH + 0.015), 0.07, WOODT, DARKWOOD, sides=10)
m.rod((1.72, 2.95, CH + 0.015), (1.72, 2.95, CH + 0.045), 0.055, STEELT, BRASSC, sides=10, caps=False, end_radius=0.047)
m.rod((1.72, 2.95, CH + 0.045), (1.72, 2.95, CH + 0.068), 0.047, STEELT, BRASSC, sides=10, caps=False, end_radius=0.02)
m.rod((1.72, 2.95, CH + 0.066), (1.72, 2.95, CH + 0.09), 0.02, STEELT, BRASSC, sides=8)
# the key that the customer has brought, a tray of blanks, a small vise, a mug, the ledger and the price stand
ring((1.66, 3.34, CH + 0.008), 0.028, 0.006, 2, IRONC, 8)
box(1.54, 3.33, CH, 1.64, 3.35, CH + 0.012, IRONC, STEELT)
box(1.54, 3.35, CH, 1.565, 3.38, CH + 0.012, IRONC, STEELT)
box(1.45, 3.62, CH, 1.75, 4.02, CH + 0.012, (110, 80, 56))
for edge in ((1.45, 3.62, 1.47, 4.02), (1.73, 3.62, 1.75, 4.02), (1.45, 3.62, 1.75, 3.64), (1.45, 4.00, 1.75, 4.02)):
    box(edge[0], edge[1], CH + 0.012, edge[2], edge[3], CH + 0.035, (110, 80, 56))
for k in range(8):
    v = 3.66 + k * 0.042
    box(1.50, v, CH + 0.012, 1.63, v + 0.014, CH + 0.02, BRASSC, STEELT)
    box(1.63, v - 0.008, CH + 0.012, 1.69, v + 0.022, CH + 0.02, BRASSC, STEELT)
box(1.48, 4.30, CH, 1.60, 4.44, CH + 0.05, (60, 90, 110), STEELT)
for v in (4.31, 4.40):
    box(1.50, v, CH + 0.05, 1.58, v + 0.03, CH + 0.12, IRONC, STEELT)
m.rod((1.54, 4.28, CH + 0.04), (1.54, 4.46, CH + 0.04), 0.008, STEELT, (200, 200, 200), sides=5)
m.vessel((1.50, 2.72, CH), 0.095, 0.04, 0.043, 0.07, (210, 200, 176), (80, 48, 28), texture=WALLT)
ring((1.50, 2.67, CH + 0.05), 0.025, 0.006, 0, (210, 200, 176), 6, WALLT, (90, 270))
box(1.50, 2.14, CH, 1.86, 2.52, CH + 0.014, (104, 52, 40), WALLT)
m.face([(1.82, 2.17, CH + 0.016), (1.82, 2.49, CH + 0.016), (1.54, 2.49, CH + 0.016), (1.54, 2.17, CH + 0.016)], (0, 0, 1), 'ar_kmledger',
       uv=np.array([(0, 1), (1, 1), (1, 0), (0, 0)], float), light=0.95)
card('prices', (1.80, 4.52, CH + 0.16), (1, -0.25, 0.12), 0.22, 0.28)
card('prices', (1.79, 4.522, CH + 0.16), (-1, 0.25, -0.12), 0.22, 0.28)
# The rule of the house, by the door on the east wall.
card('rule', (W - 0.012, 0.55, 1.75), (-1, 0, 0), 0.50, 0.25)


# ---- 7. Chairs, stools and the two cutting machines.
def chair(u, v, facing, w=0.0, colour=MID, back=True):
    """A wooden chair. facing: (du, dv) where the person on it looks."""
    f = np.array((*facing, 0.0))
    side = np.array((-f[1], f[0], 0.0))
    at = lambda a, b, c: np.array((u, v, w)) + f * a + side * b + (0, 0, c)
    def block(a0, b0, c0, a1, b1, c1, tint):
        corners = np.array([at(a0, b0, c0), at(a1, b1, c1)])
        m.box(corners.min(0), corners.max(0), WOODT, tint)
    block(-0.22, -0.22, 0.42, 0.22, 0.22, 0.46, colour)
    for a in (-0.19, 0.19):
        for b in (-0.19, 0.19):
            block(a - 0.022, b - 0.022, 0.0, a + 0.022, b + 0.022, 0.42, DARKWOOD)
    if back:
        for b in (-0.19, 0.19):
            block(-0.22, b - 0.022, 0.46, -0.18, b + 0.022, 0.95, DARKWOOD)
        block(-0.225, -0.21, 0.76, -0.19, 0.21, 0.93, colour)
    low, high = np.minimum(at(-0.22, -0.22, 0), at(0.22, 0.22, 0)), np.maximum(at(-0.22, -0.22, 0), at(0.22, 0.22, 0))
    m.solid(low, high + (0, 0, 0.46))


# Where a customer waits, by the right window.
chair(5.62, 1.02, (-1, 0))

# The workbench under the gallery, against the back wall.
BU0, BU1, BV, BH = 0.45, 3.15, 8.45, 0.92
box(BU0, BV, BH - 0.07, BU1, D, BH, (168, 122, 80))
for u in (BU0 + 0.05, (BU0 + BU1) / 2, BU1 - 0.05):
    for v in (BV + 0.06, D - 0.06):
        box(u - 0.04, v - 0.04, 0.0, u + 0.04, v + 0.04, BH - 0.07, DARKWOOD)
box(BU0 + 0.05, BV + 0.2, 0.3, BU1 - 0.05, D - 0.02, 0.33, MID)
m.solid((BU0, BV, 0), (BU1, D, BH))


def cutter(u, paint):
    """A key cutting machine: base, motor, wheel under a guard, and the carriage with two vises and its lever. Its front is
    towards -v."""
    v, w = BV + 0.36, BH
    box(u - 0.27, v - 0.19, w, u + 0.27, v + 0.2, w + 0.07, paint, STEELT)
    box(u - 0.2, v + 0.02, w + 0.07, u + 0.08, v + 0.19, w + 0.27, paint, STEELT)
    m.rod((u + 0.08, v + 0.1, w + 0.18), (u + 0.2, v + 0.1, w + 0.18), 0.075, STEELT, paint, sides=10)
    m.rod((u - 0.22, v - 0.02, w + 0.21), (u + 0.02, v - 0.02, w + 0.21), 0.012, STEELT, (210, 210, 212), sides=6)
    m.rod((u - 0.015, v - 0.02, w + 0.21), (u + 0.005, v - 0.02, w + 0.21), 0.07, STEELT, (206, 208, 212), sides=14)
    box(u - 0.03, v - 0.06, w + 0.265, u + 0.02, v + 0.03, w + 0.295, paint, STEELT)
    m.rod((u - 0.22, v - 0.12, w + 0.12), (u + 0.2, v - 0.12, w + 0.12), 0.016, STEELT, (210, 210, 212), sides=6)
    for du in (-0.14, 0.09):
        box(u + du - 0.045, v - 0.15, w + 0.07, u + du + 0.045, v - 0.08, w + 0.15, IRONC, STEELT)
        box(u + du - 0.04, v - 0.135, w + 0.15, u + du + 0.04, v - 0.11, w + 0.19, (170, 170, 172), STEELT)
        m.rod((u + du, v - 0.15, w + 0.11), (u + du, v - 0.19, w + 0.11), 0.016, STEELT, BLACKC, sides=8)
        box(u + du - 0.035, v - 0.128, w + 0.19, u + du + 0.07, v - 0.118, w + 0.198, BRASSC, STEELT)
    m.rod((u + 0.2, v - 0.12, w + 0.12), (u + 0.27, v - 0.24, w + 0.2), 0.012, STEELT, (200, 200, 200), sides=6)
    m.rod((u + 0.27, v - 0.24, w + 0.2), (u + 0.29, v - 0.27, w + 0.225), 0.024, STEELT, BLACKC, sides=8)


cutter(1.0, (110, 138, 116))
cutter(2.35, (150, 70, 60))
for k in range(14):   # filings and blanks between the machines
    u, v = rng.uniform(1.45, 1.9), rng.uniform(BV + 0.08, BV + 0.4)
    box(u, v, BH, u + rng.uniform(0.04, 0.07), v + 0.012, BH + 0.006, BRASSC, STEELT)
box(1.45, D - 0.2, BH, 1.85, D - 0.04, BH + 0.1, (90, 70, 56))
# A board with files and tools over the bench.
box(0.6, D - 0.02, 1.35, 3.0, D, 2.0, (140, 112, 80))
for k, u in enumerate(np.linspace(0.75, 1.75, 7)):
    long = 0.2 + 0.03 * (k % 3)
    m.rod((u, D - 0.035, 1.62), (u, D - 0.035, 1.62 - long), 0.008, STEELT, (170, 172, 176), sides=5)
    m.rod((u, D - 0.035, 1.62), (u, D - 0.035, 1.73), 0.017, WOODT, (210, 170, 110), sides=6)
for k, u in enumerate((2.05, 2.3, 2.55, 2.8)):   # rings of blanks
    ring((u, D - 0.04, 1.80), 0.06, 0.007, 1, (190, 192, 196), 8)
    for j in range(5):
        du = (j - 2) * 0.022
        box(u + du - 0.006, D - 0.05, 1.58 - 0.012 * (j % 2), u + du + 0.006, D - 0.04, 1.75, BRASSC if k % 2 else (196, 200, 206), STEELT)
chair(3.0, 7.75, (0, 1), back=False)

# The practice door with seven locks, in its own frame on the back wall.
PU0, PU1 = 3.55, 4.55
box(PU0 - 0.09, D - 0.14, 0.0, PU0, D, 2.12, DARKWOOD, solid=True)
box(PU1, D - 0.14, 0.0, PU1 + 0.09, D, 2.12, DARKWOOD, solid=True)
box(PU0 - 0.09, D - 0.14, 2.03, PU1 + 0.09, D, 2.14, DARKWOOD, solid=True)
box(PU0, D - 0.09, 0.02, PU1, D - 0.04, 2.02, (124, 140, 110), WALLT, solid=True)
for w0, w1 in ((0.16, 0.66), (1.62, 1.90)):
    box(PU0 + 0.14, D - 0.10, w0, PU1 - 0.14, D - 0.09, w1, (104, 120, 94), WALLT)
FV = D - 0.09
for i, (w, kind, colour) in enumerate(((1.86, 'chain', BRASSC), (1.56, 'bolt', IRONC), (1.36, 'rim', BRASSC), (1.14, 'knob', BRASSC),
                                       (0.94, 'bolt', BRASSC), (0.74, 'pad', IRONC), (0.40, 'rim', IRONC))):
    u = PU1 - 0.17
    if kind == 'rim':
        box(u - 0.08, FV - 0.045, w - 0.06, u + 0.14, FV, w + 0.06, colour, STEELT)
        m.rod((u + 0.02, FV - 0.06, w), (u + 0.02, FV - 0.045, w), 0.026, STEELT, (210, 210, 210), sides=8)
    elif kind == 'bolt':
        box(u - 0.09, FV - 0.02, w - 0.035, u + 0.10, FV, w + 0.035, colour, STEELT)
        m.rod((u - 0.05, FV - 0.035, w), (PU1 + 0.04, FV - 0.035, w), 0.016, STEELT, (200, 200, 204), sides=6)
        m.rod((u + 0.02, FV - 0.035, w), (u + 0.02, FV - 0.08, w), 0.014, STEELT, colour, sides=6)
    elif kind == 'knob':
        box(u + 0.02, FV - 0.012, w - 0.11, u + 0.10, FV, w + 0.07, colour, STEELT)
        m.rod((u + 0.06, FV - 0.012, w), (u + 0.06, FV - 0.05, w), 0.018, STEELT, colour, sides=8)
        m.rod((u + 0.06, FV - 0.045, w), (u + 0.06, FV - 0.085, w), 0.038, STEELT, colour, sides=10)
    elif kind == 'pad':
        box(u - 0.02, FV - 0.015, w + 0.03, u + 0.16, FV, w + 0.07, IRONC, STEELT)
        padlock(u + 0.08, FV - 0.035, w - 0.09, 0.12, BRASSC)
    else:
        box(u - 0.03, FV - 0.025, w - 0.02, u + 0.04, FV, w + 0.02, colour, STEELT)
        box(u + 0.12, FV - 0.025, w - 0.02, u + 0.19, FV, w + 0.02, colour, STEELT)
        for k in range(9):
            a = u + 0.02 + k * 0.014
            z = w - 0.055 * math.sin(math.pi * k / 8)
            box(a - 0.009, FV - 0.024, z - (0.004 if k % 2 else 0.008), a + 0.009, FV - 0.018, z + (0.004 if k % 2 else 0.008), colour, STEELT, skip='Y')
card('practice', (4.05, D - 0.12, 2.28), (0, -1, 0), 0.82, 0.22)

# A tall cabinet of drawers on the east wall under the gallery.
drawers(W - 0.36, W, 6.45, 8.65, 0.0, 1.66, (0, -1))
box(W - 0.40, 6.42, 1.66, W, 8.68, 1.70, DARKWOOD)
for k, v in enumerate((6.75, 7.2, 8.25)):
    box(W - 0.3, v - 0.12, 1.70, W - 0.08, v + 0.12, 1.84 + 0.04 * (k % 2), (168, 130, 84), WALLT)

# ---- 8. The safe under the stair, shut since 1931, with its book and card.
SU, SV0, SV1 = W - 0.82, 5.00, 5.90
box(SU + 0.03, SV0, 0.08, W - 0.02, SV1, 1.16, (58, 70, 62), STEELT)
m.solid((SU, SV0, 0), (W, SV1, 1.2))
for v in (SV0 + 0.08, SV1 - 0.08):
    for u in (SU + 0.12, W - 0.12):
        m.rod((u, v, 0.0), (u, v, 0.08), 0.05, STEELT, (46, 46, 48), sides=8)
box(SU + 0.0, SV0 + 0.09, 0.17, SU + 0.03, SV1 - 0.09, 1.08, (72, 86, 76), STEELT)
ring((SU - 0.005, 5.37, 0.72), 0.085, 0.012, 0, BRASSC, 14)
m.rod((SU, 5.37, 0.72), (SU - 0.035, 5.37, 0.72), 0.055, STEELT, (200, 200, 200), sides=14)
for k in range(3):
    a = k * 2 * math.pi / 3 + 0.4
    end = (SU - 0.04, 5.65 + 0.11 * math.cos(a), 0.62 + 0.11 * math.sin(a))
    m.rod((SU - 0.04, 5.65, 0.62), end, 0.014, STEELT, BRASSC, sides=6)
    m.rod((end[0], end[1], end[2]), (end[0] - 0.03, end[1], end[2]), 0.022, STEELT, BRASSC, sides=8)
m.rod((SU, 5.65, 0.62), (SU - 0.05, 5.65, 0.62), 0.03, STEELT, BRASSC, sides=8)
for w in (0.3, 0.95):
    m.rod((SU - 0.004, SV0 + 0.11, w - 0.05), (SU - 0.004, SV0 + 0.11, w + 0.05), 0.022, STEELT, IRONC, sides=8)
card('safeplate', (SU - 0.004, 5.45, 0.96), (-1, 0, 0), 0.30, 0.07)
card('nocourage', (SU - 0.006, 5.47, 0.38), (-1, 0, 0), 0.33, 0.11)
# The book lies open on a sloped board on top, to be read by who stands before the safe.
box(SU + 0.05, 5.13, 1.16, SU + 0.46, 5.77, 1.19, DARKWOOD)
tilt = np.array((-0.34, 0, 1.0))
card('book', (SU + 0.24, 5.45, 1.25), tilt, 0.56, 0.35, up=(1.0, 0, 0.34), light=1.0)
box(SU + 0.40, 5.15, 1.19, SU + 0.46, 5.75, 1.27, DARKWOOD)

# ---- 9. The stair and the gallery.
for i in range(STEPS):
    v0, v1, w = FOOT + i * GOING, FOOT + (i + 1) * GOING, (i + 1) * RISE
    box(STAIR_U0, v0, w - 0.05, W, v1 + 0.02, w, (166, 126, 90))
    box(STAIR_U0 + 0.01, v1 - 0.01, w - RISE, W, v1 + 0.01, w - 0.05, (112, 84, 62))
    m.solid((STAIR_U0, v0, max(0.0, w - RISE - 0.12)), (W, v1 + 0.02, w))
# the string on the open side, and the rail on it
for u, n in ((STAIR_U0 - 0.004, -1), (STAIR_U0 + 0.006, 1)):
    m.face([(u, FOOT, 0), (u, FOOT + 0.34, 0), (u, EDGE, SLAB_TOP - 0.27), (u, EDGE, SLAB_TOP), (u, FOOT, RISE)], (n, 0, 0), WOODT, DARKWOOD, 1.0)
for i in range(0, STEPS, 2):
    v, w = FOOT + (i + 0.5) * GOING, (i + 1) * RISE
    box(STAIR_U0 - 0.04, v - 0.018, w - 0.1, STAIR_U0, v + 0.018, w + 0.93, MID)
m.rod((STAIR_U0 - 0.02, FOOT, 1.02), (STAIR_U0 - 0.02, EDGE, SLAB_TOP + 0.99), 0.032, WOODT, DARKWOOD, sides=8)
box(STAIR_U0 - 0.055, FOOT - 0.05, 0.0, STAIR_U0 + 0.015, FOOT + 0.02, 1.12, DARKWOOD)
for i in range(STEPS):
    v0, w = FOOT + i * GOING, (i + 1) * RISE
    m.solid((STAIR_U0 - 0.05, v0, w + 0.05), (STAIR_U0, v0 + GOING, w + 0.95))
stairs.add(p, L((STAIR_U0 + W) / 2, FOOT, 0), L((STAIR_U0 + W) / 2, EDGE, SLAB_TOP), W - STAIR_U0, STEPS)
# The gallery floor, on a beam and two posts.
m.face([(0, EDGE, SLAB_TOP), (W, EDGE, SLAB_TOP), (W, D, SLAB_TOP), (0, D, SLAB_TOP)], (0, 0, 1), WOODT, (170, 134, 104), 1.4)
m.face([(0, EDGE, SLAB_UNDER), (W, EDGE, SLAB_UNDER), (W, D, SLAB_UNDER), (0, D, SLAB_UNDER)], (0, 0, -1), WOODT, (196, 168, 140), 1.2)
m.face([(0, EDGE, SLAB_UNDER), (W, EDGE, SLAB_UNDER), (W, EDGE, SLAB_TOP), (0, EDGE, SLAB_TOP)], (0, -1, 0), WOODT, DARKWOOD, 1.0)
m.solid((0, EDGE, SLAB_UNDER), (W, D, SLAB_TOP))
box(0, EDGE + 0.02, SLAB_UNDER - 0.14, STAIR_U0, EDGE + 0.14, SLAB_UNDER, DARKWOOD)
for u in (0.42, STAIR_U0 - 0.02):
    box(u - 0.055, EDGE + 0.03, 0.0, u + 0.055, EDGE + 0.14, SLAB_UNDER - 0.14, DARKWOOD, solid=True)
# the rail along the edge
for u in np.linspace(0.05, STAIR_U0 - 0.03, 24):
    box(u - 0.018, EDGE + 0.04, SLAB_TOP, u + 0.018, EDGE + 0.076, SLAB_TOP + 0.96, MID, skip='zZ')
box(0.0, EDGE + 0.02, SLAB_TOP + 0.96, STAIR_U0, EDGE + 0.10, SLAB_TOP + 1.02, DARKWOOD)
m.solid((0.0, EDGE + 0.02, SLAB_TOP), (STAIR_U0, EDGE + 0.10, SLAB_TOP + 1.02))

# ---- 10. Upstairs: locks cut open, a shelf with the large ones, and the desk of the grandfather.
G = SLAB_TOP
box(0.55, D - 0.03, G + 0.72, 4.75, D, G + 2.22, (46, 82, 62), WALLT)
for u0, u1, w0, w1 in ((0.50, 4.80, G + 2.22, G + 2.28), (0.50, 4.80, G + 0.66, G + 0.72), (0.50, 0.55, G + 0.72, G + 2.22), (4.75, 4.80, G + 0.72, G + 2.22)):
    box(u0, D - 0.06, w0, u1, D, w1, DARKWOOD)


def cut_lock(u, w, kind):
    """A lock with its cover taken off, on the board: the case, and what moves inside."""
    f, k_ = D - 0.03, 1.5   # everything below is measured for a lock of two thirds the size
    part = lambda a0, c0, a1, c1, deep, colour: box(u + a0 * k_, f - deep, w + c0 * k_, u + a1 * k_, f, w + c1 * k_, colour, STEELT, skip='Y')

    def spring(a, c0, c1):
        for k in range(5):
            z0, z1 = c0 + k * (c1 - c0) / 5, c0 + (k + 1) * (c1 - c0) / 5
            lean = 0.02 if k % 2 else -0.02
            x, z0, z1 = u + a * k_, z0 * k_, z1 * k_
            m.face([(x - lean, f - 0.04, w + z0), (x - lean, f - 0.04, w + z0 + 0.009), (x + lean, f - 0.04, w + z1 + 0.009),
                    (x + lean, f - 0.04, w + z1)], (0, -1, 0), STEELT, (214, 216, 220), 0.3)
    rod = lambda a, c, r, deep, colour: m.rod((u + a * k_, f - deep, w + c * k_), (u + a * k_, f, w + c * k_), r * k_, STEELT, colour, sides=10)
    if kind == 'rome':
        part(-0.16, -0.11, 0.16, 0.11, 0.012, (110, 150, 120))
        for a in (-0.08, -0.02, 0.04):
            part(a, -0.02, a + 0.03, 0.09, 0.035, COPPER)
        part(-0.14, -0.07, 0.14, -0.03, 0.045, (150, 120, 70))
        ring((u + 0.165, f - 0.03, w - 0.075), 0.052, 0.012, 1, COPPER, 8)
    elif kind == 'spain':
        part(-0.17, -0.12, 0.17, 0.12, 0.012, IRONC)
        for a, c in ((-0.145, -0.095), (0.145, -0.095), (-0.145, 0.095), (0.145, 0.095)):
            rod(a, c, 0.013, 0.028, (170, 170, 170))
        part(-0.13, 0.01, 0.10, 0.04, 0.04, (170, 168, 160))
        part(0.06, -0.04, 0.09, 0.01, 0.04, (170, 168, 160))
        ring((u - 0.06, f - 0.03, w - 0.06), 0.068, 0.012, 1, (60, 56, 52), 10)
        m.rod((u - 0.18, f - 0.03, w + 0.06), (u + 0.03, f - 0.03, w + 0.135), 0.009, STEELT, (200, 190, 160), sides=5)
    elif kind == 'lever':
        part(-0.16, -0.12, 0.16, 0.12, 0.012, (70, 66, 62))
        for k in range(4):
            part(-0.13, -0.01 + k * 0.024, 0.05 + k * 0.012, 0.009 + k * 0.024, 0.03 + k * 0.006, BRASSC)
        part(-0.02, -0.06, 0.17, -0.035, 0.03, (200, 202, 206))
        rod(-0.12, 0.04, 0.016, 0.06, IRONC)
        spring(0.11, 0.0, 0.08)
    elif kind == 'pad':
        rod(0.0, -0.02, 0.12, 0.016, BRASSC)
        rod(0.0, -0.02, 0.095, 0.022, (86, 66, 34))
        ring((u, f - 0.03, w + 0.12), 0.105, 0.021, 1, (200, 202, 206), 8, arc=(0, 180))
        spring(-0.04, -0.08, 0.02)
        part(-0.01, -0.03, 0.08, 0.0, 0.045, (200, 202, 206))
    elif kind == 'pin':
        part(-0.17, -0.06, 0.17, 0.10, 0.02, BRASSC)
        part(-0.15, -0.045, 0.15, 0.012, 0.035, (222, 190, 112))
        for k, long in enumerate((0.03, 0.045, 0.022, 0.038, 0.028)):
            a = -0.11 + k * 0.055
            part(a - 0.009, -0.03 + long - 0.02, a + 0.009, -0.03 + long + 0.012, 0.047, (176, 90, 60))
            part(a - 0.009, -0.03 + long + 0.012, a + 0.009, 0.052, 0.047, (190, 192, 196))
            spring(a, 0.052, 0.092)
    elif kind == 'time':
        part(-0.18, -0.12, 0.18, 0.12, 0.012, (120, 118, 112))
        for a in (-0.085, 0.085):
            rod(a, 0.02, 0.066, 0.035, BRASSC)
            rod(a, 0.02, 0.048, 0.042, (232, 226, 206))
            part(a - 0.004, 0.02, a + 0.004, 0.058, 0.046, BLACKC)
        part(-0.14, -0.09, 0.14, -0.065, 0.03, (200, 202, 206))
    elif kind == 'hotel':
        part(-0.11, -0.12, 0.11, 0.12, 0.012, IRONC)
        part(0.11, -0.11, 0.135, 0.11, 0.016, BRASSC)
        part(0.02, 0.03, 0.16, 0.065, 0.035, BRASSC)
        part(-0.06, -0.06, 0.15, -0.03, 0.035, (200, 202, 206))
        rod(-0.04, 0.045, 0.03, 0.04, (170, 170, 170))
        spring(-0.06, -0.02, 0.02)
    else:
        part(-0.17, -0.09, 0.17, 0.09, 0.014, (40, 60, 90))
        rod(-0.09, 0.0, 0.045, 0.05, (200, 202, 206))
        part(-0.07, -0.012, 0.15, 0.012, 0.032, (190, 192, 196))
        part(0.12, -0.05, 0.17, 0.05, 0.036, (170, 170, 172))


for i, (name, year, what) in enumerate(LABELS):
    u, w = 1.05 + i % 4 * 1.07, G + (1.92 if i < 4 else 1.22)
    cut_lock(u, w, name)
    card(name, (u, D - 0.034, w - 0.26), (0, -1, 0), 0.36, 0.112)
# A shelf with the big locks that do not fit on the board.
box(0.55, D - 0.26, G + 0.40, 4.75, D, G + 0.44, MID, solid=True)
for u in (0.7, 2.65, 4.6):
    m.rod((u, D - 0.22, G + 0.40), (u, D - 0.01, G + 0.18), 0.02, WOODT, DARKWOOD, sides=4)
for u, size, colour in ((0.85, 0.2, IRONC), (1.45, 0.14, (150, 100, 60)), (2.4, 0.24, BRASSC), (3.35, 0.16, IRONC), (4.3, 0.2, (110, 150, 120))):
    padlock(u, D - 0.13, G + 0.44, size, colour)
for k in range(3):   # crates of keys that wait for a hook
    u, v = 0.62 + k * 0.52, D - 0.52 - 0.03 * k
    box(u - 0.22, v - 0.17, G, u + 0.22, v + 0.17, G + 0.02, (170, 134, 90))
    for a0, b0, a1, b1 in ((-0.22, -0.17, 0.22, -0.15), (-0.22, 0.15, 0.22, 0.17), (-0.22, -0.15, -0.20, 0.15), (0.20, -0.15, 0.22, 0.15)):
        box(u + a0, v + b0, G, u + a1, v + b1, G + 0.2, (176, 138, 92))
    for j in range(16):
        a, b, z = rng.uniform(-0.17, 0.1), rng.uniform(-0.12, 0.11), G + 0.08 + 0.004 * j
        colour = rng.choice((BRASSC, IRONC, (196, 200, 206)))
        du, dv = (0.09, 0.012) if j % 2 else (0.012, 0.09)
        box(u + a, v + b, z, u + a + du, v + b + dv, z + 0.008, colour, STEELT, skip='z')
    m.solid((u - 0.22, v - 0.17, G), (u + 0.22, v + 0.17, G + 0.2))
# The desk of the grandfather, against the east wall, with his chair, a lamp and his ledgers.
DU, DV0, DV1 = W - 0.62, 6.75, 8.05
box(DU, DV0, G + 0.72, W, DV1, G + 0.76, (140, 96, 66))
for v0, v1 in ((DV0 + 0.04, DV0 + 0.34), (DV1 - 0.08, DV1 - 0.04)):
    box(DU + 0.05, v0, G, W - 0.03, v1, G + 0.72, (122, 84, 58))
for w in (G + 0.24, G + 0.48):
    box(DU + 0.03, DV0 + 0.08, w, DU + 0.05, DV0 + 0.30, w + 0.2, (150, 108, 74))
    m.rod((DU + 0.03, DV0 + 0.19, w + 0.1), (DU, DV0 + 0.19, w + 0.1), 0.012, STEELT, BRASSC, sides=6)
m.solid((DU, DV0, G), (W, DV1, G + 0.76))
box(DU + 0.1, 7.2, G + 0.76, DU + 0.42, 7.62, G + 0.775, (232, 224, 200), WALLT)
box(DU + 0.1, 7.405, G + 0.775, DU + 0.42, 7.415, G + 0.777, (90, 70, 50), WALLT)
for k, colour in enumerate(((100, 40, 36), (44, 64, 90), (60, 80, 52))):
    box(W - 0.3, DV1 - 0.34 + 0.01 * k, G + 0.76 + k * 0.05, W - 0.06, DV1 - 0.06, G + 0.805 + k * 0.05, colour, WALLT)
m.rod((W - 0.16, DV0 + 0.16, G + 0.76), (W - 0.16, DV0 + 0.16, G + 0.79), 0.075, STEELT, BRASSC, sides=10)
m.rod((W - 0.16, DV0 + 0.16, G + 0.79), (W - 0.16, DV0 + 0.16, G + 1.07), 0.012, STEELT, BRASSC, sides=6)
m.rod((W - 0.16, DV0 + 0.16, G + 1.02), (W - 0.16, DV0 + 0.16, G + 1.14), 0.13, WALLT, (60, 120, 82), sides=10, caps=False, end_radius=0.055, inside=True)
chair(DU - 0.55, 7.4, (1, 0), w=G, colour=(130, 60, 48))
# Three generations over the desk, and the shop in the old days.
for i, v in enumerate((6.95, 7.40, 7.85)):
    box(W - 0.02, v - 0.17, G + 1.22, W, v + 0.17, G + 1.66, DARKWOOD)
    card('family%d' % i, (W - 0.024, v, G + 1.44), (-1, 0, 0), 0.30, 0.38)
box(W - 0.02, 7.05, G + 1.78, W, 7.75, G + 2.30, DARKWOOD)
card('shopphoto', (W - 0.024, 7.40, G + 2.04), (-1, 0, 0), 0.62, 0.46)

# The key rack of a hotel that closed, high on the street wall: 36 pigeonholes, most with the key still in them.
rack = Image.new('RGB', (1024, 384), (86, 56, 36))
d = ImageDraw.Draw(rack)
hotel = random.Random(1978)
d.text((512 - d.textlength('HOTEL ALDER  -  36 rooms  -  closed 1978', font=font(38, 'georgiab')) / 2, 10),
       'HOTEL ALDER  -  36 rooms  -  closed 1978', font=font(38, 'georgiab'), fill=GOLD)
for i in range(36):
    x, y = 14 + i % 12 * 83, 64 + i // 12 * 105
    d.rectangle((x, y, x + 76, y + 96), fill=(40, 26, 18), outline=(150, 108, 72), width=3)
    number = str((i // 12 + 1) * 100 + i % 12 + 1)
    d.rectangle((x + 18, y + 6, x + 58, y + 24), fill=(210, 176, 100))
    d.text((x + 38 - d.textlength(number, font=font(15)) / 2, y + 6), number, font=font(15), fill=INK)
    if hotel.random() < 0.85:
        cx = x + 38 + hotel.randint(-8, 8)
        d.ellipse((cx - 10, y + 32, cx + 10, y + 50), outline=(214, 170, 80), width=5)
        d.rectangle((cx - 3, y + 49, cx + 3, y + 78), fill=(214, 170, 80))
        d.rectangle((cx, y + 68, cx + 12, y + 78), fill=(214, 170, 80))
    elif hotel.random() < 0.8:
        d.polygon([(x + 14, y + 74), (x + 60, y + 58), (x + 66, y + 72), (x + 20, y + 88)], fill=(226, 218, 196))
p.texture('ar_kmrack', rack.resize((1024, 512), Image.LANCZOS))
box(1.25, 0.0, 3.05, 4.75, 0.06, 4.40, DARKWOOD, skip='y')
m.face([(4.68, 0.062, 3.10), (1.32, 0.062, 3.10), (1.32, 0.062, 4.35), (4.68, 0.062, 4.35)], (0, 1, 0), 'ar_kmrack',
       uv=np.array([(0, 1), (1, 1), (1, 0), (0, 0)], float))

# ---- 11. The wall over the stair, the clock, and the lamps.
turns = np.arange(16) * math.pi / 8   # the face of the clock is round, so its paper is cut round as well
x0, y0, x1, y1 = SIGN['clock']
m.face([(W - 0.03, 3.3 + 0.26 * math.cos(t), 2.75 + 0.26 * math.sin(t)) for t in turns], (-1, 0, 0), 'ar_kmsigns', light=1.0,
       uv=np.array([((x0 + x1) / 2 - math.cos(t) * (x1 - x0) / 2, (y0 + y1) / 2 - math.sin(t) * (y1 - y0) / 2) for t in turns]) / 1024)
ring((W - 0.03, 3.3, 2.75), 0.27, 0.025, 0, (150, 110, 70), 16, WOODT)
# Rows of old keys as large as a hand on a board over the stair: hotel keys with their brass plates.
box(W - 0.02, 4.0, 2.75, W, 5.6, 3.85, DARKWOOD)
for row in range(3):
    for column in range(7):
        v, w = 4.13 + column * 0.22, 3.72 - row * 0.34
        m.rod((W - 0.02, v, w), (W - 0.05, v, w), 0.006, STEELT, BRASSC, sides=4)
        ring((W - 0.045, v, w - 0.035), 0.03, 0.007, 0, IRONC if row == 1 else BRASSC, 8)
        box(W - 0.05, v - 0.007, w - 0.17, W - 0.038, v + 0.007, w - 0.062, IRONC if row == 1 else BRASSC, STEELT)
        box(W - 0.05, v, w - 0.17, W - 0.038, v + 0.035, w - 0.14, IRONC if row == 1 else BRASSC, STEELT)


def lamp(u, v, w, top):
    """A green shade on a flex from the ceiling at `top` down to the height w."""
    m.rod((u, v, w + 0.14), (u, v, top), 0.006, STEELT, BLACKC, sides=4, caps=False)
    m.rod((u, v, w + 0.16), (u, v, w), 0.05, STEELT, (58, 104, 76), sides=10, caps=False, end_radius=0.2, inside=True)
    m.rod((u, v, w + 0.20), (u, v, w + 0.14), 0.05, STEELT, BRASSC, sides=8)
    disc = [(u + 0.13 * math.cos(k), v + 0.13 * math.sin(k), w + 0.045) for k in np.arange(8) * math.pi / 4]
    m.face(disc, (0, 0, -1), WALLT, (255, 240, 200), 1.0, light=1.35)


lamp(1.62, 2.75, 2.45, H)
lamp(1.62, 4.25, 2.45, H)
lamp(3.9, 2.5, 3.15, H)
lamp(3.0, 4.6, 3.6, H)
lamp(1.7, 7.9, 2.03, SLAB_UNDER)
lamp(3.05, 7.3, 2.03, SLAB_UNDER)
lamp(2.6, 7.7, G + 1.98, H)

m.make()
panes.make(glass=True)

# ---- 12. The door, and what the game must know.
# Two of the game's own occluders reach the room and would hide it from some places in the street.
p.map_lines += ['NoOccluder=1452.47, -1854.93, 6.9022', 'NoOccluder=1481.26, -1790.07, 11.0866']
p.door('portal', L(DOOR_U - 0.475, -0.07, 0.0))
p.opening(L(DOOR[0], FACADE, -0.07), L(DOOR[1], 0.02, 2.07))
p.opening(L(DOOR[0], FACADE, TRANSOM[0]), L(DOOR[1], 0.02, TRANSOM[1]))
for u0, u1 in WINDOWS:
    p.opening(L(u0, FACADE, SILL), L(u1, 0.02, HEAD))
p.street = p.world(L(DOOR_U, -2.6, 0.3))[0]
g = lambda u, v, w=0.0: p.world(L(u, v, w + 0.5))[0]
p.goals = {'inside the door': g(3.0, 1.0), 'at the counter': g(2.4, 3.3), 'behind the counter': g(0.8, 3.3), 'at the chair': g(4.9, 1.0),
           'at the safe': g(4.6, 5.4), 'at the machines': g(1.6, 7.9), 'at the practice door': g(4.0, 8.4), 'at the drawers': g(5.1, 7.5),
           'foot of the stair': g(5.4, 1.6), 'top of the stair': g(5.4, 6.4, G), 'the cut locks': g(2.6, 8.2, G), 'the desk': g(4.6, 8.3, G),
           'over the shop': g(1.0, 6.6, G)}
EYES = [p.world(L(*q))[0] for q in ((3.0, 0.9, 1.6), (2.6, 3.3, 1.6), (0.8, 2.0, 1.6), (0.8, 5.5, 1.6), (3.3, 5.6, 1.6), (1.6, 7.8, 1.6),
                                    (4.3, 7.8, 1.6), (5.4, 2.2, 1.9), (5.4, 6.4, G + 1.6), (2.0, 7.0, G + 1.6), (4.3, 8.3, G + 1.6), (3.0, 1.4, 1.9))]


# ---- 13. People, with day plans for the add-on room-life. The key maker is in from eight to seven and does the books upstairs.
# The apprentice works at the back and eats on the stool. One customer comes before noon and waits, and comes again in the afternoon.
h = life.Home(p)
PAVE = -0.07
for name, u, v, w in (('street', DOOR_U, -1.6, PAVE), ('inside', DOOR_U, 0.8, 0), ('middle', 3.2, 1.6, 0), ('before the chair', 4.6, 1.2, 0),
                      ('front left', 0.85, 1.4, 0), ('behind', 0.85, 2.4, 0), ('before the counter', 2.5, 3.3, 0), ('room', 3.2, 5.4, 0),
                      ('back', 3.0, 7.0, 0), ('at the machine', 1.05, 7.4, 0), ('at the second', 2.2, 7.4, 0), ('at the stool', 3.65, 8.1, 0),
                      ('at the door with locks', 4.1, 7.8, 0), ('foot', 5.4, 1.6, 0), ('halfway', 5.4, (FOOT + EDGE) / 2, SLAB_TOP / 2),
                      ('top', 5.4, EDGE + 0.3, SLAB_TOP), ('landing', 4.3, 6.6, SLAB_TOP), ('at the desk', 5.1, 6.45, SLAB_TOP)):
    h.point(name, *L(u, v, w))
h.link('street', 'inside', 'middle', 'before the chair')
h.link('middle', 'front left', 'behind')
h.link('middle', 'before the counter')
h.link('middle', 'room', 'back', 'at the machine')
h.link('back', 'at the second')
h.link('at the door with locks', 'at the stool')
h.link('back', 'at the door with locks')
h.link('middle', 'foot', 'halfway', 'top', 'landing', 'at the desk')


def spot(name, point, u, v, look, action, w=0.0, up=0.0):
    x, y, z = L(u, v, w)
    h.spot(name, point, (x, y), look, action, z, up=up)


spot('serving', 'behind', 0.82, 3.25, (1, 0), 'stand')
spot('second machine', 'at the second', 2.25, 8.05, (0, 1), 'stand')
spot('books', 'at the desk', DU - 0.55, 7.4, (1, 0), 'at_table', SLAB_TOP, up=0.09)
spot('machine', 'at the machine', 1.05, 8.05, (0, 1), 'wash')
spot('locks', 'at the door with locks', 4.05, 8.45, (0, 1), 'look')
spot('lunch', 'at the stool', 3.0, 7.75, (0, 1), 'eat', up=0.09)
spot('waiting', 'before the chair', 5.62, 1.02, (-1, 0), 'sit', up=0.09)
spot('customer', 'before the counter', 2.35, 3.3, (-1, 0), 'talk')
h.away_during('CESAR1', 'CPRACE')
h.away(*L(DOOR_U - 16, -1.6, PAVE))
h.away(*L(DOOR_U + 16, -1.6, PAVE))
h.person(43, 'man', {8: 'books', 9: 'serving', 12: 'second machine', 13: 'books', 14: 'serving', 17: 'second machine', 18: 'serving', 19: 'out'})
h.person(46, 'man', {9: 'machine', 11: 'locks', 13: 'lunch', 14: 'machine', 16: 'locks', 17: 'machine', 19: 'out'})
h.person(14, 'man', {0: 'out', 10: 'waiting', 11: 'customer', 12: 'out', 15: 'customer', 16: 'out'})

# For the pictures: the three as they stand at eleven o'clock. (model, (u, v), direction of looking)
PEOPLE = [('hmori', (0.82, 3.25), (1, 0)), ('hmyri', (1.05, 8.05), (0, 1)), ('bmori', (2.35, 3.30), (-1, 0))]

DOORS = ()

p.explain('floor: a hole of', 'on floor 2 this is the open front of the shop, which the gallery looks down on behind its rail')
p.explain('floor: people fall through a hole of', 'on floor 2 this is the open front of the shop, which the gallery looks down on behind its rail')
p.explain('sill: no floor or ground is visible', 'on floor 2 this is the street door below, seen from the height of the gallery')
p.explain('walk through ar_keymakerls0, 0.4 x 0.5 m', 'on floor 2 these are two lamps that hang over the open front, out of reach')
p.explain('seats: new at (-27.76', 'the waiting chair looks at the key wall and the counter, not at the shelf of the window beside it')

# ---- pictures
VIEWS = {
    'outside': ((6.2, -7.5, 1.8), (3.0, 0.0, 1.5), 62),
    'outside_close': ((2.4, -2.6, 1.6), (3.6, 1.0, 1.4), 80),
    'entry': ((3.2, 0.35, 1.7), (1.9, 6.0, 1.7), 90),
    'key_wall': ((4.5, 1.4, 1.75), (0.0, 5.2, 2.1), 75),
    'counter': ((3.9, 2.1, 1.65), (0.6, 3.6, 1.05), 70),
    'behind_counter': ((0.95, 2.0, 1.6), (0.1, 4.2, 1.35), 75),
    'story': ((0.75, 4.0, 1.55), (0.05, 4.07, 1.42), 55),
    'safe': ((3.4, 4.7, 1.65), (5.6, 5.55, 0.75), 70),
    'book': ((4.65, 5.45, 1.72), (5.5, 5.45, 1.2), 55),
    'machines': ((3.0, 6.55, 1.7), (1.2, 9.0, 1.0), 75),
    'practice': ((2.9, 6.7, 1.6), (4.6, 9.2, 1.2), 75),
    'under_gallery': ((0.8, 6.3, 1.75), (5.8, 8.2, 0.9), 85),
    'stair': ((2.4, 0.9, 1.75), (5.6, 4.6, 1.6), 80),
    'locks': ((3.4, 6.45, 4.2), (2.2, 9.2, 3.6), 80),
    'desk': ((2.9, 6.7, 4.2), (6.0, 7.7, 3.4), 75),
    'from_gallery': ((3.6, 6.3, 4.25), (1.4, 0.6, 1.2), 90),
    'note': ((4.3, 5.45, 0.9), (5.2, 5.45, 0.4), 45),
    'sign': ((1.9, -2.2, 1.6), (1.55, 0.3, 0.75), 30),
    'cabinet': ((3.1, 7.5, 1.55), (6.0, 7.55, 0.8), 68),
    'front_inside': ((3.2, 5.3, 1.7), (2.9, 0.0, 1.3), 85),
    'hotel_rack': ((3.0, 3.6, 2.2), (3.0, 0.0, 3.72), 70),
    'clock': ((2.6, 3.0, 2.2), (6.0, 3.9, 2.8), 70),
    'counter_top': ((2.9, 2.2, 1.75), (1.55, 3.0, 0.95), 65),
}


def shot(name, size=(1600, 1000), swings=None, people=True):
    eye, target, fov = VIEWS[name]
    extra = [film.person(model, p.world(L(*uv))[0], p.world(L(uv[0] + d[0], uv[1] + d[1], 1.0))[0]) for model, uv, d in PEOPLE] if people else []
    things = p.things() + extra
    if eye[1] < 0:   # the street, for the pictures from outside
        things += [t for t in scene.ground([p.world(L(3.0, -6.0))[0]]) if t.name.startswith('roads')]
    return scene.picture(things, p.world(L(*eye))[0], p.world(L(*target))[0], size, fov, swings=swings, textures={'ar_kmsigns': 1024, 'ar_kmkeys': 1024, 'ar_kmrack': 1024, 'ar_kmledger': 256, None: 256})


def progress():
    out = Image.new('RGB', (1600, 900))
    for i, name in enumerate(('outside', 'entry', 'key_wall', 'from_gallery')):
        out.paste(shot(name, (800, 450)), (800 * (i % 2), 450 * (i // 2)))
    return out


def plan():
    z = p.building.position[2] + ORIGIN[2]
    out = Image.new('RGB', (2000, 1500))
    for i, (cut_at, look) in enumerate(((SLAB_UNDER - 0.3, 0.0), (SLAB_TOP + 2.0, SLAB_TOP))):
        eye = p.world(L(3.0, 4.6, look + 12))[0]
        image = scene.picture(p.things(), eye, p.world(L(3.0, 4.601, look))[0], (1000, 1500), 52, cut=z + cut_at, swings=p)
        out.paste(image, (1000 * i, 0))
    return out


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
        progress().save(os.path.join(out, 'progress.png'))
    else:
        print(KEYS_ON_WALL, 'keys on the wall sheets')
        problems = p.check(EYES, DOORS)
        print('\n'.join(problems) or 'every check passed')
        print(p.save(), 'zone:', getattr(p, 'zone_numbers', 'none'))
