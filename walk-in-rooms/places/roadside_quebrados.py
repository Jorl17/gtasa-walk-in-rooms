"""The Xoomer pay shop near El Quebrados, the last stop before a long empty road.

Outside it is a petrol station shop: the Xoomer sign, a shop window around the corner, a glass door with OPEN, and two doors at
the back that say TOILETS and STAFF ONLY. So inside is a shop for drivers who have the desert ahead: water and petrol cans,
road maps, sun hats, fan belts, a board with lost and found notes, a warning about rattlesnakes, a humming drinks cooler and a
till. The STAFF ONLY door leads in behind the counter. The toilet is out of order: both of its doors stay shut, because a flower
pickup of the game lies 0.9 m behind its outer wall and the game picks things up through walls.

The room behind the teleport (X7_11S, 24/7) is 22 x 14 m and the building is 9 x 3.5 m, so the room is our own. What the room of
the game had is here: the two arcade machines in the shop, the drinks and snack machines outside against the front wall."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import checks
import col
import cut
import dff
import sets
import music
import pictures
import saving
import scene
import txd
from flat import GLASS, Model
from place import Place

p = Place('RoadsideQuebrados', 'desn_fuelpay', (-1320, 2698), 18960)
B = p.building
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'RoadsideQuebrados')
TMP = os.path.join(OUT, 'tmp')
os.makedirs(TMP, exist_ok=True)

# Frame of the building: the shop window is at -y, the two doors at +y. The ground of the porch is at z 0.
F, C = 0.06, 2.55                                   # floor and ceiling
X0, X1, Y0, Y1 = -4.37, 4.39, -1.63, 1.63           # inner faces of the outer walls
WX, WY, BX0, BX1 = -4.49, -1.75, -4.49, 4.51        # outer faces
BY1 = 1.75
FRONT_WINDOW = (-4.32, -1.62)                       # x
SIDE_WINDOW = (-1.50, 0.84)                         # y
GLASS_Z = (0.71, 2.01)                              # where the painted panes are
FRONT_DOOR = (-1.448, -0.555)                       # x, at the painted door
STAFF_DOOR = (-0.185, 0.705)
TOILET_DOOR = (2.33, 3.22)
TOP = F + 2.07                                      # top of the openings of the doors
WC_X, WC_Y, THICK = 2.15, 0.02, 0.10                # the toilet is behind these two walls
INNER_DOOR = (2.36, 3.25)


def at(x, y, z):
    return p.world((x, y, z))[0]


# ---------------------------------------------------------------------------------------------------- textures
for name, archive in (('des_woodslats2', 'oldwest'), ('floorboard256128', 'pirateship01'),
                      ('cj_wood1', 'contachou1_lae2'), ('cj_wood5', 'cj_office'), ('sh_tins2', 'new_cabinets2'),
                      ('jarsss1', 'new_cabinets3'), ('cereal3', 'new_cabinets2'), ('ah_bantisto', 'contachou1_lae2')):
    p.texture(name, like=(archive, name))
p.texture('rq_plaster', like=('oldwest', 'des_adobewall3'))     # our own name: it is no part of the outside wall

# All flat colours are squares of one picture, so that they are one material.
COLOURS = dict(alu=(150, 154, 156), black=(34, 32, 32), tin=(96, 100, 98), straw=(196, 164, 104), felt=(104, 78, 54),
               brown=(96, 62, 40), red=(150, 40, 30), green=(72, 96, 62), blue=(64, 104, 148), white=(216, 214, 204),
               cream=(226, 212, 172), yellow=(214, 166, 48), amber=(150, 88, 34), glow=(255, 246, 214), rust=(128, 84, 58),
               jerky=(98, 40, 28))
NAMES = list(COLOURS)
pal = Image.new('RGB', (128, 128))
for i, name in enumerate(NAMES):
    pal.paste(COLOURS[name], (32 * (i % 4), 32 * (i // 4), 32 * (i % 4) + 32, 32 * (i // 4) + 32))
p.texture('rq_pal', pal, plain=True)


def swatch(name):
    i = NAMES.index(name)
    u, v = (i % 4 + 0.5) / 4, (i // 4 + 0.5) / 4
    return lambda pts: np.tile((u, v), (len(pts), 1))


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


# The signs and papers are parts of one picture of 1024 x 1024.
ATLAS = Image.new('RGB', (1024, 1024), (120, 100, 80))
CELLS = {}


def cell(name, box, picture):
    x, y, w, h = box
    ATLAS.paste(picture.convert('RGB').resize((w, h), Image.LANCZOS), (x, y))
    CELLS[name] = (x / 1024, y / 1024, (x + w) / 1024, (y + h) / 1024)


def text(d, at_, words, size, colour, face, width):
    while d.textlength(words, font=font(size, face)) > width:
        size -= 1
    d.text(at_, words, font=font(size, face), fill=colour, anchor='mm')


def board(w, h, ground, lines, edge=None, face='arialbd'):
    """lines: (y as a share, words, letter height as a share, colour)."""
    im = Image.new('RGB', (w, h), ground)
    d = ImageDraw.Draw(im)
    if edge:
        d.rectangle((5, 5, w - 6, h - 6), outline=edge, width=max(3, h // 40))
    for y, words, tall, colour in lines:
        text(d, (w / 2, y * h), words, int(tall * h), colour, face, w * 0.87)
    return im


INK, PAPER, DARKRED, CREAM = (38, 32, 28), (232, 226, 206), (146, 34, 24), (232, 220, 182)
WOOD_SIGN = txd.decode(txd.find('oldwest', 'des_woodslats2')).convert('RGB').rotate(90).resize((512, 512))


def painted(w, h, lines):
    """Letters painted by hand on old boards."""
    im = Image.blend(WOOD_SIGN.crop((0, 0, 512, int(512 * h / w))).resize((w, h)), Image.new('RGB', (w, h), (150, 120, 86)), 0.3)
    d = ImageDraw.Draw(im)
    for y, words, tall, colour in lines:
        text(d, (w / 2, y * h), words, int(tall * h), colour, 'impact', w * 0.9)
    return im


cell('water', (0, 0, 512, 160), painted(512, 160, [(0.34, 'TAKE WATER', .46, CREAM), (0.76, 'it is further than it looks', .22, (240, 196, 90))]))
cell('hats', (512, 0, 256, 80), painted(256, 80, [(0.5, 'SUN HATS  $4', .62, CREAM)]))
cell('belts', (768, 0, 256, 80), painted(256, 80, [(0.5, 'FAN BELTS', .62, CREAM)]))
cell('open', (512, 80, 160, 80), board(160, 80, (176, 30, 26), [(0.5, 'OPEN', .66, (250, 246, 232))], (250, 246, 232)))
cell('cold', (672, 80, 256, 80), board(256, 80, (30, 62, 110), [(0.5, 'ICE COLD', .62, (240, 244, 250))], (240, 244, 250)))
cell('snake', (0, 160, 384, 512), board(384, 512, (228, 190, 58), [
    (0.09, 'WARNING', .10, INK), (0.20, 'RATTLESNAKES', .085, DARKRED), (0.34, 'Watch where you step', .052, INK),
    (0.41, 'and where you put your hands.', .052, INK), (0.53, 'Look under your car', .052, INK), (0.60, 'before you kneel.', .052, INK),
    (0.72, 'BITTEN? Keep still and get', .050, INK), (0.79, 'to a doctor. Do not cut.', .050, INK),
    (0.92, 'SAN ANDREAS PARKS DEPT.', .040, INK)], INK))


def note(w, h, colour, lines):
    """A card written by hand, with a pin."""
    im = board(w, h, colour, [(y, words, tall, INK) for y, words, tall in lines], face='Inkfree')
    d = ImageDraw.Draw(im)
    d.ellipse((w / 2 - 7, 3, w / 2 + 7, 17), fill=(160, 36, 30), outline=(90, 20, 16))
    return im


def lost_and_found():
    """A cork board with what drivers have pinned there."""
    rng = np.random.default_rng(7)
    cork = np.array((160, 112, 68)) + rng.integers(-18, 18, (384, 512, 1))
    im = Image.fromarray(cork.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 511, 383), outline=(78, 50, 30), width=14)
    d.rectangle((150, 20, 362, 66), fill=PAPER)
    text(d, (256, 44), 'LOST & FOUND', 34, DARKRED, 'impact', 196)
    cards = [((28, 80), note(220, 130, (240, 234, 214), [(0.30, 'FOUND: car keys', .19), (0.54, 'on a red tag.', .18), (0.78, 'Ask at the till.', .18)]), 3),
             ((268, 76), note(214, 130, (206, 224, 232), [(0.30, 'LOST: grey hat', .19), (0.54, 'snakeskin band.', .18), (0.78, '$5 reward - Roy', .17)]), -4),
             ((40, 226), note(210, 130, (240, 214, 140), [(0.30, 'RIDE to Bayside', .19), (0.54, 'Friday. Will', .18), (0.78, 'share gas.  J.', .18)]), -3),
             ((272, 222), note(212, 138, (240, 196, 196), [(0.28, 'LOST: husband.', .18), (0.52, 'Went to check the', .15), (0.70, 'radiator, 1989.', .15),
                                                            (0.88, 'No hurry.', .15)]), 4)]
    for xy, card, turn in cards:
        turned = card.convert('RGBA').rotate(turn, Image.BICUBIC, expand=True)
        im.paste(turned, xy, turned)
    return im


cell('lost', (384, 160, 512, 384), lost_and_found())


def road_map():
    """The north-west of the state, from the map of the game, with the place where we are."""
    low, high, size = (-3000, 500), (200, 3000), (640, 500)
    im = Image.new('RGB', (680, 600), PAPER)
    d = ImageDraw.Draw(im)
    text(d, (340, 34), 'SAN ANDREAS - DESERT ROADS', 38, DARKRED, 'impact', 640)
    chart = pictures.state_map(low, high, size)
    c = ImageDraw.Draw(chart)
    for words, x, y in (('BAYSIDE', -2500, 2400), ('EL QUEBRADOS', -1500, 2560), ('LAS BARRANCAS', -760, 1590), ('FORT CARSON', -200, 1050)):
        q = pictures.on_map(x, y, low, high, size)
        c.text(q, words, font=font(17), fill=(255, 250, 225), anchor='mm', stroke_width=3, stroke_fill=(30, 26, 22))
    x, y = pictures.on_map(-1320, 2698, low, high, size)
    c.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(200, 30, 24), outline=(255, 255, 255), width=3)
    c.text((x + 16, y - 16), 'YOU ARE HERE', font=font(20), fill=(255, 224, 60), anchor='lm', stroke_width=3, stroke_fill=(40, 20, 10))
    im.paste(chart, (20, 66))
    text(d, (340, 583), 'Fill up and take water before you leave.', 24, INK, 'arialbd', 640)
    return im


cell('map', (0, 672, 400, 352), road_map())


def photo(name, eye, target):
    """A photo of a place of the desert. It takes a while to draw, so it is kept."""
    path = os.path.join(TMP, 'photo_%s.png' % name)
    if not os.path.exists(path):
        pictures.photo(eye, target, (256, 176)).save(path)
    return Image.open(path)


def postcard(picture, words):
    im = Image.new('RGB', (256, 176), (244, 240, 228))
    im.paste(picture.resize((240, 140)), (8, 8))
    d = ImageDraw.Draw(im)
    text(d, (128, 162), words, 22, DARKRED, 'impact', 236)
    return im


for i, (name, eye, target, words) in enumerate((
        ('dam', (-520, 2120, 75), (-820, 2030, 30), 'THE SHERMAN DAM'),
        ('arch', (-640, 2250, 60), (-900, 2300, 100), 'GREETINGS FROM THE DESERT'),
        ('barrancas', (-650, 1650, 75), (-800, 1520, 30), 'LAS BARRANCAS'),
        ('rocks', (-1350, 2450, 75), (-1550, 2650, 56), 'EL QUEBRADOS'))):
    cell(name, (896, 160 + 88 * i, 128, 88), postcard(photo(name, eye, target), words))
# The real sign of the back door of the staff, from the picture of the building.
cell('staff', (600, 672, 144, 108), pictures.crop('desn_truckstop', 'gb_nastybar15', (168 / 256, 43 / 256, 216 / 256, 80 / 256)))
cell('arcade', (400, 744, 192, 64), board(192, 64, INK, [(0.5, 'GAMES  25c', .56, (240, 200, 70))], (240, 200, 70)))
cell('broken', (400, 544, 256, 128), board(256, 128, PAPER, [(0.33, 'OUT OF ORDER', .24, DARKRED), (0.72, 'NO WATER', .22, INK)], INK,
                                           face='Inkfree'))
cell('label', (640, 816, 128, 128), board(128, 128, (220, 230, 236), [(0.30, 'DRINKING', .18, (30, 62, 110)), (0.55, 'WATER', .26, (30, 62, 110)),
                                                                      (0.82, '5 GAL  $3', .17, DARKRED)], (30, 62, 110)))
cell('jerky', (776, 816, 120, 80), board(160, 96, (214, 184, 128), [(0.33, 'BEEF JERKY', .26, DARKRED), (0.72, '50c a strip', .24, INK)], INK,
                                         face='Inkfree'))
def map_cover():
    im = board(128, 192, (44, 92, 72), [(0.12, 'ROAD MAP', .10, CREAM), (0.24, 'SAN ANDREAS', .08, CREAM), (0.91, '$2', .11, (240, 200, 70))], CREAM)
    im.paste(pictures.state_map((-3000, 500), (200, 3000), (104, 92)), (12, 60))
    return im


cell('cover', (904, 816, 96, 128), map_cover())
cell('cash', (640, 944, 256, 64), board(256, 64, PAPER, [(0.5, 'CASH ONLY', .60, DARKRED)], DARKRED))
def drinks():
    """What stands behind the glass of the cooler: rows of the bottles of the game."""
    im = Image.new('RGB', (240, 320), (188, 204, 208))
    d = ImageDraw.Draw(im)
    bottles = []
    for number in (1543, 1544, 1950, 1520, 1509, 1664):
        name, archive = assets.models()[number][:2]
        thing = scene.Thing(name, archive, np.zeros(3), np.eye(3), number=number)
        v = np.vstack([q.v for q in thing.parts])
        low, high = v.min(0), v.max(0)
        wide_, tall, middle = high[0] - low[0], high[2] - low[2], (low + high) / 2
        size = (48, int(round(48 * tall / wide_)))
        a = np.asarray(scene.picture([thing], middle - (0, 6.0, 0), middle, size, math.degrees(2 * math.atan(wide_ / 2 / 6.0))).convert('RGB'))
        mask = ~(abs(a.astype(int) - (150, 185, 215)) <= 3).all(2)
        bottles.append((Image.fromarray(a), Image.fromarray((mask * 255).astype(np.uint8))))
    for level in range(4):
        base = 78 * level + 72
        d.rectangle((0, base, 239, base + 5), fill=(120, 128, 132))
        for k in range(8):
            picture, mask = bottles[(level * 2 + k // 3) % len(bottles)]
            scale = min(66 / picture.height, 30 / picture.width)
            small = (max(1, int(picture.width * scale)), int(picture.height * scale))
            im.paste(picture.resize(small, Image.LANCZOS), (30 * k + (30 - small[0]) // 2, base - small[1]), mask.resize(small))
    return im


cell('drinks', (752, 520, 240, 290), drinks())
p.texture('rq_signs', ATLAS)


# ---------------------------------------------------------------------------------------------------- shapes
def rect(m, axis, value, low, high, facing, texture, uv=0.5, light=(184, 138), solid=False):
    m.rect(axis, value, low, high, facing, texture, uv, light, solid)


def box(m, low, high, colour, light=(184, 138), solid=False, sides='-x +x -y +y +z -z'):
    """A block of one flat colour. The sides that nobody sees can be left out."""
    for side in sides.split():
        axis, way = 'xyz'.index(side[1]), 1 if side[0] == '+' else -1
        a, b = [i for i in range(3) if i != axis]
        c = np.full((4, 3), (high if way > 0 else low)[axis], float)
        c[:, a], c[:, b] = [low[a], high[a], high[a], low[a]], [low[b], low[b], high[b], high[b]]
        f = np.zeros(3)
        f[axis] = way
        shade = {2: 1.0 if way > 0 else 0.7, 0: 0.86, 1: 0.94}[axis]
        m.face(c, f, 'rq_pal', swatch(colour), (light[0] * shade, light[1] * shade))
    if solid:
        solid_box(m, low, high)


def solid_box(m, low, high):
    """Six faces of collision, without anything to see."""
    for axis in range(3):
        a, b = [i for i in range(3) if i != axis]
        for way, value in ((-1, low[axis]), (1, high[axis])):
            c = np.full((4, 3), value, float)
            c[:, a], c[:, b] = [low[a], high[a], high[a], low[a]], [low[b], low[b], high[b], high[b]]
            n = np.cross(c[1] - c[0], c[2] - c[0])
            m.collide(c if n[axis] * way > 0 else c[::-1])


def wood(m, low, high, texture='cj_wood5', uv=1.0, light=(184, 138), solid=False):
    m.box(low, high, texture, uv, light, solid)


def paper(m, axis, value, centre, z, width, height, facing, name, light=(214, 160)):
    """A sign or a paper flat on a wall, readable from the side that it faces."""
    u0, v0, u1, v1 = CELLS[name]
    side = 1 - axis
    right = facing if axis == 0 else -facing        # the way to the right for someone who looks at it
    c = np.full((4, 3), value, float)
    c[:, side] = [centre - right * width / 2, centre + right * width / 2, centre + right * width / 2, centre - right * width / 2]
    c[:, 2] = [z - height / 2, z - height / 2, z + height / 2, z + height / 2]
    table = {tuple(q.round(4)): t for q, t in zip(c, ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))}
    f = np.zeros(3)
    f[axis] = facing
    m.face(c, f, 'rq_signs', lambda pts: np.array([table[tuple(q.round(4))] for q in pts]), light)


def round_thing(m, centre, radius, height, colour, sides=8, top=None, radius_top=None, axis=2, light=(184, 138), caps=True):
    """A can, a jar or a crown of a hat: a prism from its centre along an axis, with its ends."""
    a, b = [i for i in range(3) if i != axis]
    r1 = radius if radius_top is None else radius_top
    ring = []
    for k in range(sides):
        q = 2 * math.pi * (k + 0.5) / sides
        ring.append((math.cos(q), math.sin(q)))
    point = lambda k, r, h: np.array(centre, float) + np.eye(3)[a] * ring[k][0] * r + np.eye(3)[b] * ring[k][1] * r + np.eye(3)[axis] * h
    for k in range(sides):
        j = (k + 1) % sides
        c = [point(k, radius, 0), point(j, radius, 0), point(j, r1, height), point(k, r1, height)]
        out = (c[0] + c[1]) / 2 - np.array(centre, float)
        out[axis] = 0
        shade = 0.82 + 0.18 * abs(ring[k][0])
        m.face(c, out, 'rq_pal', swatch(colour), (light[0] * shade, light[1] * shade))
    if caps:
        up = np.eye(3)[axis] * np.sign(height)
        m.face([point(k, r1, height) for k in range(sides)], up, 'rq_pal', swatch(top or colour), light)


# ---------------------------------------------------------------------------------------------------- the shell
shell = Model(p)
DADO = 1.0
WINDOW_HOLE = (*FRONT_WINDOW, *GLASS_Z)
FRONT_HOLES = [WINDOW_HOLE, (*FRONT_DOOR, F, TOP)]
BACK_HOLES = [(*STAFF_DOOR, F, TOP)]
SIDE_HOLES = [(*SIDE_WINDOW, *GLASS_Z)]
for base, top, texture, uv, light in ((F, DADO, 'des_woodslats2', 0.8, (168, 122)), (DADO, C, 'rq_plaster', 0.45, (196, 146))):
    shell.wall(1, Y0, (X0, X1), top, 1, texture, FRONT_HOLES, uv=uv, base=base, solid=False, light=light)
    shell.wall(1, Y1, (X0, WC_X), top, -1, texture, BACK_HOLES, uv=uv, base=base, solid=False, light=light)
    shell.wall(0, X0, (Y0, Y1), top, 1, texture, SIDE_HOLES, uv=uv, base=base, solid=False, light=light)
    shell.wall(0, X1, (Y0, WC_Y), top, -1, texture, uv=uv, base=base, solid=False, light=light)
    # The two walls of the toilet.
    shell.wall(0, WC_X, (WC_Y, Y1), top, -1, texture, uv=uv, base=base, solid=False, light=light)
    shell.wall(1, WC_Y, (WC_X, X1), top, -1, texture, uv=uv, base=base, solid=False, light=light)
# The collision of the walls, around the openings. The doorways are a little wider, so that the doors can swing.
wide = lambda o: (o[0] - 0.08, o[1] + 0.08, o[2] - 0.06, o[3] + 0.05)
solid_walls = Model(p)
solid_walls.wall(1, Y0, (X0, X1), C, 1, 'rq_plaster', [WINDOW_HOLE, wide(FRONT_HOLES[1])], base=F)
solid_walls.wall(1, Y1, (X0, X1), C, -1, 'rq_plaster', [wide(q) for q in BACK_HOLES], base=F)
solid_walls.wall(0, X0, (Y0, Y1), C, 1, 'rq_plaster', SIDE_HOLES, base=F)
solid_walls.wall(0, X1, (Y0, Y1), C, -1, 'rq_plaster', base=F)
shell.solid.add(solid_walls.solid.v, solid_walls.solid.t, solid_walls.solid.mat)
solid_box(shell, (WC_X, WC_Y, F), (X1, Y1, C))                 # the whole toilet
# Trim at the top of the dado, and a skirting.
for z0, z1, deep in ((DADO - 0.03, DADO + 0.03, 0.025), (F, F + 0.09, 0.015)):
    for axis, value, way, span, holes in ((1, Y0, 1, (X0, X1), FRONT_HOLES), (1, Y1, -1, (X0, WC_X), BACK_HOLES[:1]),
                                          (0, X0, 1, (Y0, Y1), SIDE_HOLES), (0, X1, -1, (Y0, WC_Y), []),
                                          (0, WC_X, -1, (WC_Y, Y1), []), (1, WC_Y, -1, (WC_X, X1), [(*INNER_DOOR, F, TOP)])):
        cuts = sorted([(h[0], h[1]) for h in holes if h[2] < z1 and h[3] > z0])
        start = span[0]
        for a, b in cuts + [(span[1], span[1])]:
            if a - start > 0.02:
                low, high = [0, 0, z0], [0, 0, z1]
                low[axis], high[axis] = sorted((value, value + way * deep))
                low[1 - axis], high[1 - axis] = start, a
                shell.box(low, high, 'cj_wood5', 1.0, (150, 110), False)
            start = max(start, b)
# Floor and ceiling, with three beams.
shell.rect(2, F, (X0, Y0), (X1, Y1), 1, 'floorboard256128', 0.55, (178, 130), True)
shell.rect(2, C, (X0, Y0), (X1, Y1), -1, 'des_woodslats2', 0.6, (176, 134))
for x in (-2.95, -0.62, 1.55):
    shell.box((x - 0.07, Y0, C - 0.09), (x + 0.07, Y1, C), 'cj_wood5', 1.0, (140, 108), False)
# The sides, the floor and the top of the openings. FRONT and BACK: from the outer face to the inner face.
for hole, a, b in ((WINDOW_HOLE, WY, Y0), ((*FRONT_DOOR, F, TOP), WY, Y0), ((*STAFF_DOOR, F, TOP), Y1, BY1)):
    shell.reveal(1, hole, a, b, 'cj_wood5', floor='cj_wood5', solid=hole == WINDOW_HOLE)     # a door needs room to swing
shell.reveal(0, (*SIDE_WINDOW, *GLASS_Z), WX, X0, 'cj_wood5')
shell.make('ar_rq_shell')

# ---------------------------------------------------------------------------------------------------- the outside
front = Model(p)


def outer_frame(axis, face, way, s0, s1, z0, z1, wide_, colour, bottom=True):
    """A frame around an opening, on the outer face of the building."""
    bars = [(s0 - wide_, s0, z0, z1), (s1, s1 + wide_, z0, z1), (s0 - wide_, s1 + wide_, z1, z1 + wide_)]
    if bottom:
        bars.append((s0 - wide_, s1 + wide_, z0 - wide_, z0))
    for a, b, c, d in bars:
        low, high = [0, 0, c], [0, 0, d]
        low[axis], high[axis] = sorted((face - way * 0.01, face + way * 0.025))
        low[1 - axis], high[1 - axis] = a, b
        box(front, low, high, colour, (176, 96))


outer_frame(1, WY, -1, *FRONT_WINDOW, *GLASS_Z, 0.045, 'alu')
outer_frame(0, WX, -1, *SIDE_WINDOW, *GLASS_Z, 0.045, 'alu')
middle = sum(FRONT_WINDOW) / 2
box(front, (middle - 0.03, WY - 0.02, GLASS_Z[0]), (middle + 0.03, WY + 0.06, GLASS_Z[1]), 'alu', (176, 96), True)
outer_frame(1, WY, -1, *FRONT_DOOR, 0.0, TOP, 0.05, 'alu', False)
outer_frame(1, BY1, 1, *STAFF_DOOR, 0.0, TOP, 0.06, 'brown', False)
paper(front, 1, BY1 + 0.012, sum(TOILET_DOOR) / 2, 1.18, 0.56, 0.28, 1, 'broken', (190, 90))
paper(front, 1, BY1 + 0.012, sum(STAFF_DOOR) / 2, TOP + 0.27, 0.46, 0.33, 1, 'staff', (170, 80))
paper(front, 1, Y0 - 0.055, -2.0, 1.78, 0.42, 0.21, -1, 'open', (220, 180))
paper(front, 1, Y0 - 0.053, -2.0, 1.78, 0.42, 0.21, 1, 'open', (200, 150))
# The sills of the doors, from the ground to the floor, so that nobody sees under a door.
for door, face, way in ((FRONT_DOOR, WY, -1), (STAFF_DOOR, BY1, 1)):
    box(front, (door[0], face - way * 0.02, 0.0), (door[1], face, F), 'tin', (170, 100), sides=('+y' if way > 0 else '-y') + ' +z')
outside = front.make('ar_rq_front')
outside.outside = True

glass = Model(p)
for axis, value, span in ((1, -1.69, FRONT_WINDOW), (0, -4.43, SIDE_WINDOW)):
    c = np.zeros((4, 3))
    c[:, axis] = value
    c[:, 1 - axis] = [span[0], span[1], span[1], span[0]]
    c[:, 2] = [GLASS_Z[0], GLASS_Z[0], GLASS_Z[1], GLASS_Z[1]]
    for way in (1, -1):
        f = np.zeros(3)
        f[axis] = way
        glass.face(c, f, GLASS, lambda pts: np.zeros((len(pts), 2)), (200, 120))
    glass.collide(c, both=True)
pane = glass.make('ar_rq_glass')
pane.flags = 0x200004

# ---------------------------------------------------------------------------------------------------- the counter
counter = Model(p)
CX0, CX1, CY0, CY1 = 0.08, WC_X, 0.24, 0.70
wood(counter, (CX0, CY0 + 0.03, F), (CX1, CY1 - 0.03, 0.98), 'des_woodslats2', 0.9, (160, 118))
wood(counter, (CX0 - 0.05, CY0 - 0.03, 0.98), (CX1, CY1 + 0.03, 1.03), 'cj_wood1', 1.0, (196, 150))
solid_box(counter, (CX0 - 0.03, CY0, F), (CX1, CY1, 1.03))
paper(counter, 1, CY0 + 0.02, 0.62, 0.62, 0.56, 0.14, -1, 'cash')
# A jar of jerky with its card, and a wire stand with folded road maps.
round_thing(counter, (0.30, 0.47, 1.03), 0.11, 0.22, 'amber', 8)
round_thing(counter, (0.30, 0.47, 1.25), 0.09, 0.04, 'red', 8)
for k in range(5):
    box(counter, (0.245 + k * 0.025, 0.352, 1.08), (0.262 + k * 0.025, 0.362, 1.19), 'jerky', sides='-y')
paper(counter, 1, CY0 + 0.02, 0.34, 0.86, 0.20, 0.13, -1, 'jerky')
box(counter, (0.52, 0.44, 1.03), (1.06, 0.52, 1.10), 'brown')
for k in range(3):
    paper(counter, 1, 0.437, 0.615 + 0.175 * k, 1.17, 0.155, 0.23, -1, 'cover')
    box(counter, (0.54 + 0.175 * k, 0.44, 1.10), (0.69 + 0.175 * k, 0.46, 1.285), 'cream', sides='+y +z -x +x')
# A board under the radio.
box(counter, (1.62, 0.34, 1.03), (2.08, 0.64, 1.05), 'brown')
# A small radio with a round speaker, a lit dial and its aerial, turned to the shop.
box(counter, (1.66, 0.40, 1.05), (2.04, 0.54, 1.27), 'brown')
round_thing(counter, (1.76, 0.40, 1.16), 0.075, -0.008, 'black', 10, axis=1)
box(counter, (1.87, 0.392, 1.17), (2.00, 0.40, 1.23), 'cream', (235, 220), sides='-y -x +x +z -z')
for x in (1.885, 1.955):
    round_thing(counter, (x, 0.40, 1.11), 0.022, -0.016, 'alu', 8, axis=1)
box(counter, (2.00, 0.50, 1.27), (2.008, 0.508, 1.56), 'alu', sides='-x +x -y +y +z')
solid_box(counter, (1.12, 0.26, 1.03), (1.67, 0.68, 1.52))     # the till
counter.make('ar_rq_counter')

# ---------------------------------------------------------------------------------------------------- the walls
walls = Model(p)
# Behind the clerk: the map of the desert roads, and the fan belts.
paper(walls, 1, Y1 - 0.012, 1.40, 1.66, 0.90, 0.79, -1, 'map')
box(walls, (0.92, Y1 - 0.012, 1.24), (1.88, Y1, 2.08), 'brown', sides='-y -x +x +z -z')
paper(walls, 1, Y1 - 0.016, 1.40, 1.66, 0.90, 0.79, -1, 'map')
paper(walls, 0, WC_X - 0.012, 0.92, 2.16, 0.62, 0.19, -1, 'belts')


def belt(y, z, radius, drop):
    """A fan belt that hangs on a nail at the wall of the toilet."""
    n = 14
    x0, x1 = WC_X - 0.035, WC_X - 0.015
    ring = lambda k, r: (y + math.sin(2 * math.pi * k / n) * r, z - radius * drop + math.cos(2 * math.pi * k / n) * r * drop)
    for k in range(n):
        o0, o1, i0, i1 = ring(k, radius), ring(k + 1, radius), ring(k, radius - 0.017), ring(k + 1, radius - 0.017)
        walls.face([(x0, *o0), (x0, *o1), (x0, *i1), (x0, *i0)], (-1, 0, 0), 'rq_pal', swatch('black'), (170, 120))
        for a, b, way in ((o0, o1, 1), (i0, i1, -1)):
            out = (0, ((a[0] + b[0]) / 2 - y) * way, ((a[1] + b[1]) / 2 - (z - radius * drop)) * way)
            walls.face([(x0, *a), (x1, *a), (x1, *b), (x0, *b)], out, 'rq_pal', swatch('black'), (150, 106))
    box(walls, (WC_X - 0.06, y - 0.012, z - 0.025), (WC_X, y + 0.012, z), 'alu')


for k, (y, radius, drop) in enumerate(((0.36, 0.13, 1.5), (0.66, 0.11, 1.8), (0.95, 0.15, 1.35), (1.28, 0.12, 1.6))):
    belt(y, 1.98, radius, drop)
    belt(y + 0.03, 1.52, radius * 0.85, drop)
# Over the door to the back: the painted board about water. Beside it: the warning.
paper(walls, 1, Y1 - 0.012, 0.26, 2.31, 0.98, 0.31, -1, 'water')
paper(walls, 1, Y1 - 0.012, -0.73, 1.56, 0.66, 0.88, -1, 'snake')
# The front wall, between the door and the games: hats on pegs, and the board of lost and found things.


def hat(x, z, straw, band):
    y = Y0 + 0.015
    round_thing(walls, (x, y + 0.015, z), 0.165, 0.022, straw, 10, axis=1, light=(188, 138))
    round_thing(walls, (x, y + 0.037, z), 0.092, 0.035, band, 10, axis=1, caps=False)
    round_thing(walls, (x, y + 0.072, z), 0.090, 0.065, straw, 10, radius_top=0.060, axis=1, light=(196, 144))


for x, z, straw, band in ((-0.17, 1.82, 'straw', 'brown'), (0.22, 1.82, 'felt', 'black'), (0.61, 1.82, 'straw', 'red'),
                          (-0.17, 1.40, 'cream', 'green'), (0.22, 1.40, 'straw', 'black'), (0.61, 1.40, 'felt', 'red')):
    hat(x, z, straw, band)
paper(walls, 1, Y0 + 0.012, 0.22, 2.20, 0.82, 0.25, 1, 'hats')
paper(walls, 1, Y0 + 0.012, 1.48, 1.55, 1.06, 0.80, 1, 'lost')
paper(walls, 1, Y0 + 0.012, 3.20, 2.32, 0.72, 0.24, 1, 'arcade')
# The door of the toilet, which stays shut, with its sign.
wood(walls, (INNER_DOOR[0], WC_Y - 0.025, F), (INNER_DOOR[1], WC_Y, TOP), 'cj_wood1')
for low, high in (((INNER_DOOR[0] - 0.07, F), (INNER_DOOR[0], TOP + 0.07)), ((INNER_DOOR[1], F), (INNER_DOOR[1] + 0.07, TOP + 0.07)),
                  ((INNER_DOOR[0], TOP), (INNER_DOOR[1], TOP + 0.07))):
    wood(walls, (low[0], WC_Y - 0.035, low[1]), (high[0], WC_Y, high[1]), 'cj_wood5')
box(walls, (INNER_DOOR[1] - 0.14, WC_Y - 0.075, 1.02), (INNER_DOOR[1] - 0.08, WC_Y - 0.025, 1.08), 'alu', sides='-x +x -y +z -z')
paper(walls, 1, WC_Y - 0.029, sum(INNER_DOOR) / 2, 1.55, 0.56, 0.28, -1, 'broken')
# A clock, and the two pendant lamps with shades of enamel.
for x, y in ((-2.4, -0.15), (0.85, -0.35)):
    box(walls, (x - 0.008, y - 0.008, 2.27), (x + 0.008, y + 0.008, C), 'black', sides='-x +x -y +y')
    round_thing(walls, (x, y, 2.17), 0.21, 0.11, 'green', 10, radius_top=0.05, light=(190, 130))
    round_thing(walls, (x, y, 2.17), 0.212, -0.004, 'glow', 10, light=(255, 250))
walls.make('ar_rq_walls')

# ---------------------------------------------------------------------------------------------------- the goods
goods = Model(p)


def can(m, x, y, z, colour, turn=False, label=True):
    """A plastic water can of five gallons, with its handle and cap."""
    w, d, h = (0.20, 0.30, 0.40) if turn else (0.30, 0.20, 0.40)
    box(m, (x - w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z + h), colour, sides='-x +x -y +y +z')
    box(m, (x - w / 2 + 0.04, y - 0.018, z + h), (x - w / 2 + 0.17, y + 0.018, z + h + 0.045), colour)
    round_thing(m, (x + w / 2 - 0.07, y, z + h), 0.032, 0.035, 'white', 6)
    if label:
        if turn:
            paper(m, 0, x + w / 2 + 0.002, y, z + 0.2, 0.18, 0.18, 1, 'label', (200, 150))
        else:
            paper(m, 1, y + d / 2 + 0.002, x, z + 0.2, 0.18, 0.18, 1, 'label', (200, 150))
            paper(m, 1, y - d / 2 - 0.002, x, z + 0.2, 0.18, 0.18, -1, 'label', (200, 150))


# Under the front window: water, one can high.
for k in range(6):
    can(goods, -3.83 + 0.34 * k, -1.50, F, ('blue', 'white', 'blue', 'blue', 'white', 'green')[k])
solid_box(goods, (-4.0, Y0, F), (-1.96, -1.38, 0.46))
# Under the side window: a low bench with coolant and oil.
wood(goods, (X0, -1.20, 0.36), (-4.02, 0.50, 0.42), 'cj_wood1')
for y in (-1.12, -0.36, 0.42):
    wood(goods, (X0, y - 0.04, F), (-4.05, y + 0.04, 0.36))
solid_box(goods, (X0, -1.20, F), (-4.02, 0.50, 0.66))
for k in range(7):
    y = -1.05 + 0.23 * k
    round_thing(goods, (-4.19, y, 0.42), 0.075, 0.19, ('yellow', 'red', 'black', 'yellow', 'green', 'red', 'black')[k], 8)
    round_thing(goods, (-4.19, y, 0.61), 0.022, 0.03, 'white', 6)
for k in range(4):
    round_thing(goods, (-4.19, -0.98 + 0.42 * k, F), 0.11, 0.22, 'tin', 8)
# A stand with postcards in the middle of the floor, a post with four sides.
PX, PY = -2.45, -0.20
round_thing(goods, (PX, PY, F), 0.22, 0.03, 'black', 10)
box(goods, (PX - 0.02, PY - 0.02, F + 0.03), (PX + 0.02, PY + 0.02, 1.62), 'alu', sides='-x +x -y +y +z')
CARDS = ('dam', 'arch', 'barrancas', 'rocks')
for level, z in enumerate((0.88, 1.12, 1.36)):
    for side, (axis, way) in enumerate(((1, -1), (0, 1), (1, 1), (0, -1))):
        value = (PX if axis == 0 else PY) + way * 0.135
        paper(goods, axis, value, PY if axis == 0 else PX, z, 0.25, 0.172, way, CARDS[(side + level) % 4])
        paper(goods, axis, value - way * 0.004, PY if axis == 0 else PX, z, 0.25, 0.172, -way, CARDS[(side + level) % 4], (120, 90))
    for axis in (0, 1):
        low, high = [PX - 0.006, PY - 0.006, z - 0.10], [PX + 0.006, PY + 0.006, z - 0.088]
        low[axis], high[axis] = (PX, PY)[axis] - 0.135, (PX, PY)[axis] + 0.135
        box(goods, low, high, 'alu')
solid_box(goods, (PX - 0.15, PY - 0.15, F), (PX + 0.15, PY + 0.15, 1.6))
# The drinks cooler in the corner: a white cabinet with a glass door, a motor grille below and its sign above.
KX0, KX1, KY = -4.30, -3.40, 1.02
box(goods, (KX0, KY, F), (KX1, Y1, 2.12), 'white', (196, 150), sides='-x +x +z')
box(goods, (KX0, KY + 0.01, F), (KX1, Y1, 0.28), 'black', sides='-y')
for k in range(4):
    box(goods, (KX0 + 0.08, KY, 0.11 + 0.04 * k), (KX1 - 0.08, KY + 0.01, 0.125 + 0.04 * k), 'alu', sides='-y')
paper(goods, 1, KY + 0.004, (KX0 + KX1) / 2, 1.11, KX1 - KX0 - 0.08, 1.62, -1, 'drinks', (240, 225))
for a, b, c, d in ((KX0, KX0 + 0.05, 0.28, 1.94), (KX1 - 0.05, KX1, 0.28, 1.94), (KX0, KX1, 1.90, 1.96), (KX0, KX1, 0.26, 0.31)):
    box(goods, (a, KY - 0.015, c), (b, KY + 0.004, d), 'alu', sides='-x +x -y +y +z -z')
box(goods, (KX1 - 0.13, KY - 0.05, 0.95), (KX1 - 0.10, KY - 0.015, 1.40), 'black')
box(goods, (KX0, KY, 1.96), (KX1, KY + 0.02, 2.12), 'blue', sides='-y')
paper(goods, 1, KY - 0.003, (KX0 + KX1) / 2, 2.04, 0.50, 0.156, -1, 'cold', (245, 230))
solid_box(goods, (KX0, KY - 0.03, F), (KX1, Y1, 2.12))
goods.make('ar_rq_goods')
# Shelves on the back wall, between the cooler and the warning.
sets.shelves(p, (-2.23, Y1, F), -90, units=2, levels=4, goods=('preserves', 'soup', 'tools', 'sweets'), frame=sets.WOOD,
             colour=(176, 148, 116), empty=0.08, seed=3)

# ---------------------------------------------------------------------------------------------------- things of the game


def rows_turn(degrees):
    a = math.radians(degrees)
    return np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])


def add(number, where, turn=0):
    thing = p.add(number, where)
    thing.rows = rows_turn(turn) @ B.rows
    return thing


till = add(2369, (1.60, 0.70, 1.03))
add(2779, (X1 - 0.52, -1.21, F), -90)
add(2872, (X1 - 0.52, -0.40, F), -90)
# Outside, against the front wall: the drinks and the snack machine of the room of the game. Their files also hold the broken
# machine, which the game shows only after damage.
for number, x in ((1775, 1.45), (1776, 2.85)):
    machine = add(number, (x, WY - 0.50, 1.10 if number == 1775 else 1.12))
    machine.parts = machine.parts[1:] if len(machine.parts) > 1 else machine.parts
    machine.outside = True

# ---------------------------------------------------------------------------------------------------- the building
parts = []
for q in B.parts:
    # The painted doors become real doors.
    toilet_door = lambda i: TOILET_DOOR[0] - 0.1 < q.v[q.t[i]][:, 0].mean() < TOILET_DOOR[1] + 0.1 \
        and q.v[q.t[i]][:, 1].mean() > 0
    q = q.keep([i for i in range(len(q.t)) if q.texture(i) not in ('sw_door17', 'gb_nastybar15') or toilet_door(i)])
    for low, high in (((FRONT_WINDOW[0], WY - 0.05, GLASS_Z[0]), (FRONT_WINDOW[1], Y0 + 0.02, GLASS_Z[1])),
                      ((WX - 0.05, SIDE_WINDOW[0], GLASS_Z[0]), (X0 + 0.02, SIDE_WINDOW[1], GLASS_Z[1])),
                      ((FRONT_DOOR[0], WY - 0.05, 0.001), (FRONT_DOOR[1], Y0 + 0.05, TOP)),
                      ((STAFF_DOOR[0], Y1 - 0.02, 0.001), (STAFF_DOOR[1], BY1 + 0.05, TOP))):
        q = cut.part(q, low, high)
    parts.append(q)
solid = B.collision
for low, high in (((X0, Y0, -0.05), (X1, Y1, C)),
                  ((FRONT_WINDOW[0], WY - 0.05, GLASS_Z[0]), (FRONT_WINDOW[1], Y0 + 0.02, GLASS_Z[1])),
                  ((WX - 0.05, SIDE_WINDOW[0], GLASS_Z[0]), (X0 + 0.02, SIDE_WINDOW[1], GLASS_Z[1])),
                  ((FRONT_DOOR[0] - 0.08, WY - 0.05, 0.01), (FRONT_DOOR[1] + 0.08, Y0 + 0.05, TOP + 0.05)),
                  ((STAFF_DOOR[0] - 0.08, Y1 - 0.02, 0.01), (STAFF_DOOR[1] + 0.08, BY1 + 0.05, TOP + 0.05))):
    solid = cut.collision(solid, low, high)
p.change_building(parts, solid)

# ---------------------------------------------------------------------------------------------------- doors, people, music
street = p.door('shop_narrow', (FRONT_DOOR[1] + 0.03, -1.70, F), 180)
staff = p.door('steel', (STAFF_DOOR[0] - 0.03, 1.69, F), 0)
p.remove_door('X7_11S', -1320.383, 2698.499)
music.add(p, 'radio', (1.85, 0.39, 1.16), 'WCTR', hours=(6, 23), volume=0.35, reach=12)


def heading(dx, dy):
    v = np.array((dx, dy, 0.0)) @ B.rows
    return round(math.degrees(math.atan2(-v[0], v[1]))) % 360


def spot(x, y, z=F + 1.0):
    return '%.2f,%.2f,%.2f' % tuple(at(x, y, z))


CLERK = (1.05, 1.13)
# A widow who has run the last stop for thirty years and sends nobody down the road without water.
CROWD = [(129, CLERK, F + 1.0, (-0.25, -1), 'SHOP, SHP_Serve_Idle')]
# Drivers. Node 1 is before the door, from where they walk straight along the porch to where they come from and go to.
NODES = [(-1.0, -3.5), (-1.0, -0.9), (0.95, -0.35), (-2.0, -0.75), (-3.05, -0.80), (-3.55, 0.10), (-0.45, -0.75), (1.55, -0.85)]
LINKS = [(1, 2), (2, 3), (2, 4), (4, 5), (5, 6), (2, 7), (7, 3), (3, 8)]
SPOTS = [(4, (-1, 0.9)), (6, (-0.3, 1)), (7, (0.6, -1)), (8, (-0.1, -1))]    # postcards, the cooler, the hats, the notes
PAY = (3, (0.1, 1))
EXITS = [(15.0, -3.6), (12.0, -5.6)]


def customers():
    lines = ['[Shop.RoadsideQuebrados]', 'Center=' + spot(0, -1), 'PickRadius=30', 'Max=2', 'Interval=20,60', 'Outside=1']
    lines += ['Exit%d=%s' % (i + 1, spot(*x, 1.0)) for i, x in enumerate(EXITS)]
    lines += ['Node%d=%s' % (i + 1, spot(*x, 1.0)) for i, x in enumerate(NODES)]
    lines += ['Links=' + ','.join('%d-%d' % x for x in LINKS)]
    lines += ['Spot%d=%d, %d' % (i + 1, n, heading(*d)) for i, (n, d) in enumerate(SPOTS)]
    lines += ['Pay=%d, %d' % (PAY[0], heading(*PAY[1]))]
    return '\n'.join(lines) + '\n'


low, high = p.box()
box_ = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*(low - (0, 0, 1)), *(high + (0, 0, 1)))
p.ini = '''[Indoor.RoadsideQuebrados]
Box=%s
NameText=Last Stop
Sky=4
Windows=1
Street=1

%s
[Crowd.RoadsideQuebrados]
Center=%s
%s
''' % (box_, customers(), spot(0, 0),
       '\n'.join('Ped%d=%d, %s, %d\nPed%dAnim=%s' % (i + 1, model, spot(*xy, z), heading(*look), i + 1, anim)
                 for i, (model, xy, z, look, anim) in enumerate(CROWD)))

# ---------------------------------------------------------------------------------------------------- what must work
p.street = at(-1.0, -3.2, 0.3)
p.opening((FRONT_DOOR[0], WY, F - 0.005), (FRONT_DOOR[1], Y0, TOP))
p.opening((STAFF_DOOR[0], Y1, F - 0.005), (STAFF_DOOR[1], BY1, TOP))
p.opening((FRONT_WINDOW[0], WY, GLASS_Z[0]), (FRONT_WINDOW[1], Y0, GLASS_Z[1]))
p.opening((WX, SIDE_WINDOW[0], GLASS_Z[0]), (X0, SIDE_WINDOW[1], GLASS_Z[1]), axis=0)
p.goals = {name: at(x, y, F + 0.3) for name, x, y in (
    ('inside the front door', -1.0, -0.9), ('paying at the counter', 0.95, -0.2), ('the clerk', *CLERK), ('the postcards', -2.45, -0.75),
    ('the cooler', -3.8, 0.1), ('the shelves', -2.2, 0.65), ('the hats', 0.2, -1.0), ('the arcade machines', 2.9, -0.8),
    ('the toilet door', 2.8, -0.45), ('the other side window', -3.6, -0.4), ('outside the staff door', 0.26, 2.6),
    ('outside the toilets', 2.8, 2.6), ('at the drinks machine', 1.45, -3.0))}
EYES = [at(x, y, z) for x, y, z in ((-1.0, -0.9, 1.7), (-3.3, -0.7, 1.7), (-3.6, 0.2, 1.7), (-2.2, 0.6, 1.7), (-0.4, -0.3, 1.7),
                                    (0.95, -0.3, 1.7), (1.05, 1.15, 1.7), (2.7, -0.8, 1.7), (-1.0, -1.4, 1.7),
                                    (0.26, 1.1, 1.7), (-0.4, 0.9, 1.7))]


# The flower pickup of the game behind the shop. kit/saving.py asks every face of a wall that looks away from the room to be 1.9 m
# from it, counting how close CJ comes to a wall: the two walls of the shut toilet, the back wall up to them and the right end.
PICKUP = B.local((-1319, 2705, 50.27))
AWAY = [((WC_X + THICK, WC_Y + THICK), (WC_X + THICK, Y1)), ((WC_X + THICK, WC_Y + THICK), (X1, WC_Y + THICK)),
        ((BX0, BY1), (WC_X, BY1)), ((BX1, -BY1), (BX1, WC_Y))]
for a_, b_ in AWAY:
    near = saving._to_line(PICKUP, a_, b_) + saving.BODY
    assert near >= saving.CLEAR, 'CJ can come within %.2f m of the pickup behind the wall %s to %s' % (near, a_, b_)


def pickup_distance():
    """How close to the pickup CJ can stand inside the room, seen from above."""
    icon = at(*PICKUP)
    around = checks.Space([t for t in p.things() if t not in p.doors], icon - (8, 8, 2.5), icon + (8, 8, 2))
    feet = np.argwhere(around.stand) * checks.CELL + around.low + checks.CELL / 2
    local = np.array([B.local(q) for q in feet])
    inside = (local[:, 0] > X0) & (local[:, 0] < X1) & (local[:, 1] > Y0) & (local[:, 1] < Y1) & (abs(local[:, 2] - F) < 0.4)
    inside &= ~((local[:, 0] > WC_X) & (local[:, 1] > WC_Y))       # inside the shut toilet, where nobody gets
    return np.linalg.norm(feet[inside, :2] - icon[:2], axis=1).min()


SHARP = txd.image


def view(eye, target, fov=75, size=(800, 450), night=False, **kw):
    things = p.things()
    # The pictures of the kit use textures of 128 points. Our signs are parts of a large one, which needs more.
    small, txd.image = txd.image, lambda archive, texture, size=128: SHARP(archive, texture, 1024 if texture == 'rq_signs' else 256)
    if night:
        dark = []
        for t in things:
            parts_ = []
            for q in t.parts:
                q2 = dff.Part(q.v, q.t, q.mat, q.materials, q.uv, q.normal, q.night if q.night is not None else q.day, q.night, q.name, q.extension, q.flags)
                parts_.append(q2)
            d = scene.Thing(t.name, t.archive, t.position, t.rows, parts_, t.collision, t.number)
            d.flags = getattr(t, 'flags', 0)
            dark.append(d)
        things = dark
    im = scene.picture(things, at(*eye), at(*target), size, fov, **kw)
    txd.image = small
    if night:
        a = np.asarray(im).astype(float)
        sky = (abs(a - (150, 185, 215)) <= 3).all(2)
        a[sky] = (16, 20, 40)
        im = Image.fromarray(a.astype(np.uint8))
    return im


def sheet(path, views):
    w, h = views[0].size
    out = Image.new('RGB', (w * 2, h * ((len(views) + 1) // 2)))
    for i, v in enumerate(views):
        out.paste(v, (w * (i % 2), h * (i // 2)))
    out.save(path + '.tmp.png')
    os.replace(path + '.tmp.png', path)


def progress():
    sheet(os.path.join(OUT, 'progress.png'), [
        view((-6.5, -9.0, 2.3), (-0.6, 0, 1.3), 60), view((-4.0, -1.2, 1.95), (0.9, 0.7, 1.15), 85),
        view((1.9, -0.7, 1.95), (-3.0, 0.3, 1.0), 90), view((-1.9, 1.0, 1.95), (1.6, -1.2, 1.15), 90)])


SHEETS = {
    'inside': [((-4.0, -1.2, 1.95), (0.9, 0.7, 1.15), 85), ((1.9, -0.7, 1.95), (-3.0, 0.3, 1.0), 90), ((-1.9, 1.0, 1.95), (1.6, -1.2, 1.15), 90),
               ((-1.0, -1.4, 1.7), (0.7, 1.4, 1.35), 80), ((-0.3, -0.5, 1.7), (-3.6, 1.4, 1.1), 80), ((0.0, 0.0, 1.8), (-4.4, -0.8, 0.8), 85),
               ((0.5, 1.1, 1.75), (1.0, -1.6, 1.3), 90), ((-0.4, -0.6, 1.7), (2.1, 0.9, 1.4), 70), ((1.6, -1.3, 1.8), (4.2, -0.4, 1.0), 85),
               ((-2.4, -1.35, 1.7), (-4.0, -0.9, 0.3), 80), ((2.9, -1.4, 1.75), (2.75, 1.0, 1.1), 75)],
    'outside': [((-6.5, -9.0, 2.3), (-0.6, 0, 1.3), 60), ((3.0, -8.5, 2.0), (0.8, -1.5, 1.2), 60), ((-10.0, -0.5, 2.0), (-4, -0.3, 1.2), 55),
                ((2.0, 8.0, 2.2), (1.2, 1.5, 1.2), 60), ((-2.0, -3.6, 1.6), (-3.2, -1.5, 1.3), 70), ((-1.0, -3.4, 1.6), (-1.0, -1.5, 1.1), 65),
                ((-5.9, -3.1, 1.7), (-3.8, -1.2, 1.3), 65), ((1.2, 3.6, 1.6), (1.4, 1.7, 1.3), 80)],
    'close': [((-1.0, -0.6, 1.7), (-1.0, -1.7, 1.0), 75), ((-1.0, -2.8, 1.7), (-1.0, -1.7, 1.0), 75), ((-1.3, -1.0, 0.9), (-0.7, -1.7, 0.1), 80),
              ((0.26, 2.7, 1.5), (0.26, 1.7, 1.0), 80), ((0.6, 0.9, 1.8), (0.0, 1.7, 1.1), 90), ((2.78, 2.7, 1.5), (2.78, 1.7, 1.0), 80),
              ((2.8, -1.1, 1.7), (2.8, 0.1, 1.0), 80),
              ((-3.3, -0.4, 1.7), (-4.4, -1.6, 1.2), 80), ((0.5, 1.4, 1.75), (1.9, 0.3, 0.9), 90), ((-0.4, -0.2, 1.4), (1.4, 0.45, 1.1), 65)],
}


def look():
    for name, shots in SHEETS.items():
        sheet(os.path.join(TMP, name + '.png'), [view(e, t, f) for e, t, f in shots])
    sheet(os.path.join(TMP, 'night.png'), [view((-6.5, -9.0, 2.3), (-0.6, 0, 1.3), 60, night=True), view((-4.0, -1.2, 1.95), (0.9, 0.7, 1.15), 85, night=True),
                                           view((1.9, -0.7, 1.95), (-3.0, 0.3, 1.0), 90, night=True), view((-1.9, 1.0, 1.95), (1.6, -1.2, 1.15), 90, night=True)])
    g = B.position[2]
    sheet(os.path.join(TMP, 'above.png'), [view((0, -0.6, 11), (0, -0.55, 0), 60, cut=g + 2.3), view((0, -0.6, 11), (0, -0.55, 0), 60, cut=g + 1.3, collision=True)])
    progress()


if __name__ == '__main__':
    if 'look' in sys.argv:
        look()
        sys.exit()
    for t in p.things():
        for q in t.parts:
            for material in q.materials:
                if material['texture']:
                    txd.image(t.archive, material['texture'])
    problems = p.check(EYES)
    near = pickup_distance()
    if near < saving.CLEAR:
        problems.append('CJ can stand %.2f m from the pickup inside the room' % near)
    print('pickup: CJ comes no closer than %.2f m inside the room' % near)
    print('\n'.join(problems) or 'every check passed')
    print(p.save())
    look()
