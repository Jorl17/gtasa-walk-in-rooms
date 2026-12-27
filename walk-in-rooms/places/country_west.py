"""One of the six log cabins beside the Flint County road, as the home and workshop of an old painter.

She has painted the same mountain for years and sells the pictures from her front wall. One room, open to the rafters: her bed,
a cooking corner, a table under the window, the easel in the light of the side window, and a rocking chair to look from.
Only the fifth cabin of the model changes. The other five stay as they are."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

import assets
import col
import cut
import dff
import life
import pictures
import scene
import sets
import txd
from place import Place

p = Place('PaintersCabin', 'cw2_logcabins', (-582.6, -1037.8), 19200)
building = p.building
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'PaintersCabin')

# All positions are in the frame of the building, which is not turned. The road and the front door are at -y.
FLOOR, EAVE, RIDGE = 0.46, 2.63, 3.52  # RIDGE: the highest line of our ceiling
WEST, EAST, SOUTH, NORTH = 3.30, 8.98, 6.50, 10.18  # the inner faces of our walls
MIDDLE = (SOUTH + NORTH) / 2
OUTER = (3.14, 9.14, 6.34, 10.34)  # the walls of the cabin: west, east, front, back
DOOR = (5.695, 6.585)
DOOR_TOP = FLOOR + 1.89
# The windows: the axis through the wall, (from, to) along the wall, bottom, top, and where the glass is.
ROUGHLY = ((1, (4.4, 6.43), 'trail_win3'), (0, (3.24, 8.3), 'wilsd_05_la'), (0, (9.05, 8.3), 'wilsd_05_la'))


def painted_window(axis, at, texture):
    """(axis, (from, to), bottom, top, glass) of a window, exactly as the building has it."""
    found = [q.v[q.t[i]] for q in building.parts for i in range(len(q.t))
             if q.texture(i) == texture and np.abs(q.v[q.t[i]].mean(0)[:2] - at).max() < 1]
    low, high = np.min(np.vstack(found), 0), np.max(np.vstack(found), 0)
    along = 1 - axis if axis == 1 else 1
    return axis, (float(low[along]), float(high[along])), float(low[2]), float(high[2]), float(low[axis])


WINDOWS = tuple(painted_window(*w) for w in ROUGHLY)
PAINTED = ('trail_win3', 'wilsd_05_la', 'villagreen128256')
H = EAVE - FLOOR


# ---- textures
def font(size, name='segoepr'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def grain(image, seed=1, amount=5):
    noise = np.random.default_rng(seed).normal(0, amount, (image.size[1], image.size[0], 1))
    return Image.fromarray(np.clip(np.asarray(image, float) + noise, 0, 255).astype(np.uint8))


def whitewash():
    """The log wall of the cabin, limed white, so that the pictures stand out."""
    logs = np.asarray(txd.image(building.archive, 'cw2_logwall', 256))[..., :3].astype(float)
    grey = logs.mean(2)
    value = np.clip(206 + (grey - grey.mean()) * 0.75, 0, 255)[..., None] * (1.0, 0.975, 0.92)
    return grain(Image.fromarray(np.clip(value, 0, 255).astype(np.uint8)).resize((256, 256)), 2, 4)


PAINTING = (512, 384)  # pixels of one painting: people stand directly before them


def photo(name, eye, target, **options):
    saved = os.path.join(OUT, 'photo_%s_%d.png' % (name, PAINTING[0]))
    if not os.path.exists(saved):
        os.makedirs(OUT, exist_ok=True)
        pictures.photo(eye, target, PAINTING, **options).save(saved)
    return Image.open(saved).convert('RGB')


def painted(image, seed, tint=(1.0, 1.0, 1.0), strength=1.45):
    """A photo of the game as an oil painting: the colour in short strokes, stronger than life."""
    image = ImageEnhance.Color(image.resize(PAINTING, Image.LANCZOS)).enhance(strength)
    a = np.asarray(image.filter(ImageFilter.MedianFilter(5)), float) * tint
    rng = np.random.default_rng(seed)
    out = a.copy()
    h, w = a.shape[:2]
    canvas = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    draw = ImageDraw.Draw(canvas)
    for _ in range(5900):
        x, y = rng.integers(0, w), rng.integers(0, h)
        colour = tuple(int(v) for v in np.clip(out[y, x] + rng.normal(0, 13), 0, 255))
        angle = -0.6 + 0.9 * math.sin(x / 47 + seed) + rng.normal(0, 0.25)
        dx, dy = 8 * math.cos(angle), 8 * math.sin(angle)
        draw.line((x - dx, y - dy, x + dx, y + dy), fill=colour, width=int(rng.integers(3, 6)))
    return grain(canvas, seed, 6)


CHILIAD = ((-700, -1700, 120), (-2320, -1640, 250), dict(radius=1600, lod=True, fov=50))
def part(image, *box):
    """A part of a photo, with the box in 400ths of its width."""
    return image.crop(tuple(round(v * image.width / 400) for v in box))


chiliad = photo('chiliad', *CHILIAD[:2], **CHILIAD[2])
SUBJECTS = [
    painted(chiliad, 1),                                                                             # 0 the mountain
    painted(part(chiliad, 50, 20, 330, 230), 2, (1.18, 0.92, 0.82)),                                # 1 the mountain at dusk
    painted(part(chiliad, 90, 30, 290, 180), 3, (0.78, 0.9, 1.12)),                                 # 2 the mountain at night
    painted(photo('farm', (10, 30, 20), (-90, -50, 4), radius=150, fov=65), 4),                      # 3 a farm
    painted(photo('barn', (-420, -1130, 72), (-390, -1150, 71), radius=150, fov=60), 5),             # 4 a barn on a hill
    painted(photo('road', (-560, -1010, 27), (-640, -1100, 30), radius=250, fov=65), 6),             # 5 the road and a cabin
    painted(photo('works', (-1180, -750, 60), (-1070, -660, 50), radius=200, fov=60), 7, (1.0, 0.95, 0.9)),  # 6 the chemical works
]
UNFINISHED = 7


def unfinished():
    """The picture on the easel: the sky and the top of the mountain are painted, the rest is still charcoal."""
    full = painted(part(chiliad, 70, 0, 330, 200), 8)
    bare = Image.new('RGB', full.size, (228, 220, 200))
    lines = np.asarray(full.convert('L').filter(ImageFilter.GaussianBlur(2)).filter(ImageFilter.FIND_EDGES), float)
    a = np.asarray(bare, float) - np.clip(lines * 4.0, 0, 190)[..., None]
    bare = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    y, x = np.mgrid[0:PAINTING[1], 0:PAINTING[0]] / (PAINTING[0] / 340)
    edge = 128 + 26 * np.sin(x / 29) + 12 * np.sin(x / 7.3) - (x - 170) * 0.18
    return grain(Image.composite(full, bare, Image.fromarray(((y < edge) * 255).astype(np.uint8))), 8, 4)


# Four paintings on each texture of 1024 pixels, the largest that the game gets from us.
for n in range(2):
    atlas = Image.new('RGB', (1024, 1024), (228, 220, 200))
    for i, picture in enumerate((SUBJECTS + [unfinished()])[4 * n:4 * n + 4]):
        atlas.paste(picture, (PAINTING[0] * (i % 2), PAINTING[1] * (i // 2)))
    p.texture('ar_paintings%d' % n, atlas, plain=True)


def flowers():
    """Flowers in a jug on a table, the one painting that is not a view."""
    image = Image.new('RGB', PAINTING, (64, 82, 108))
    d = ImageDraw.Draw(image)
    d.rectangle((0, 290, 512, 384), fill=(150, 104, 62))
    random = np.random.RandomState(9)
    for _ in range(26):
        x, y = random.randint(150, 362), random.randint(40, 190)
        d.line((256, 240, x, y), fill=(70, 112, 52), width=7)
    for _ in range(34):
        x, y, r = random.randint(140, 372), random.randint(34, 180), random.randint(17, 30)
        d.ellipse((x - r, y - r, x + r, y + r), fill=((232, 188, 44), (198, 66, 44), (228, 220, 196))[random.randint(3)])
        d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(92, 56, 28))
    d.polygon([(206, 200), (306, 200), (330, 330), (182, 330)], fill=(176, 82, 52))
    d.rectangle((214, 186, 298, 204), fill=(196, 104, 70))
    return painted(image, 9)


atlas = Image.new('RGB', (1024, 1024), (228, 220, 200))
atlas.paste(flowers(), (0, 0))
p.texture('ar_paintings2', atlas, plain=True)
FLOWERS = 8


def cell(i):
    """The texture of a painting, and its upper left and lower right corner in it."""
    (w, h), x, y = PAINTING, PAINTING[0] * (i % 4 % 2), PAINTING[1] * (i % 4 // 2)
    return 'ar_paintings%d' % (i // 4), ((x + 1) / 1024, (y + 1) / 1024, (x + w - 1) / 1024, (y + h - 1) / 1024)


def signs():
    """One sheet with everything that has writing on it."""
    image = Image.new('RGB', (512, 512), (224, 214, 190))
    d = ImageDraw.Draw(image)

    def centred(text, box, size, colour, name='segoepr'):
        x0, y0, x1, y1 = box
        while d.textlength(text, font=font(size, name)) > (x1 - x0) * 0.88:
            size -= 2
        d.text(((x0 + x1 - d.textlength(text, font=font(size, name))) / 2, y0), text, font=font(size, name), fill=colour)
    # the board outside, (0, 0, 512, 192)
    d.rectangle((0, 0, 511, 191), fill=(232, 224, 200))
    d.rectangle((6, 6, 505, 185), outline=(60, 80, 66), width=6)
    centred('PAINTINGS', (0, 2, 512, 90), 68, (150, 40, 32), 'segoeprb')
    centred('MOUNTAINS $15   TREES $10', (0, 92, 512, 140), 34, (40, 52, 90))
    centred('knock loud', (0, 134, 512, 185), 30, (40, 40, 40))
    # a note, (0, 192, 256, 448)
    for i, line in enumerate(('Kerosene', 'Titanium white!!', 'Coffee', 'Stamps (4)', 'Call Rosie about', 'the frames')):
        d.text((14, 200 + 38 * i), line, font=font(25), fill=(30, 40, 92))
    d.line((14, 260, 160, 258), fill=(30, 40, 92), width=3)
    # a calendar, (256, 192, 512, 448)
    d.rectangle((256, 192, 511, 272), fill=(112, 52, 40))
    centred('FLINT COUNTY', (256, 198, 512, 234), 28, (240, 228, 200), 'arialbd')
    centred('FEED STORE 1992', (256, 236, 512, 270), 22, (240, 228, 200), 'arial')
    centred('NOVEMBER', (256, 278, 512, 308), 24, (30, 30, 30), 'arialbd')
    for i in range(30):
        x, y = 268 + 34 * (i % 7), 312 + 24 * (i // 7)
        d.text((x, y), str(i + 1), font=font(15, 'arial'), fill=(40, 40, 40))
    d.ellipse((332, 358, 362, 382), outline=(160, 40, 30), width=2)
    # a label of the back of the board, (0, 448, 512, 512)
    d.rectangle((0, 448, 511, 511), fill=(196, 170, 120))
    centred('No. 212. Closer this time.', (0, 450, 512, 510), 36, (30, 28, 30))
    return grain(image, 9, 4)


p.texture('ar_signs', signs())
BOARD, NOTE, CALENDAR, LABEL = (0, 0, 512, 192), (0, 192, 256, 448), (256, 192, 512, 448), (0, 448, 512, 512)


def cloth():
    """The dropcloth under the easel, and the blanket of the bed."""
    rng = random.Random(11)
    image = Image.new('RGB', (256, 256), (142, 132, 110))
    d = ImageDraw.Draw(image)
    colours = ((60, 80, 112), (196, 194, 184), (92, 108, 70), (150, 112, 62), (124, 60, 50), (104, 106, 112))
    for _ in range(170):
        x, y, r = rng.randrange(12, 244), rng.randrange(12, 244), rng.choice((1, 1, 2, 2, 3, 6))
        d.ellipse((x - r, y - r * rng.uniform(0.5, 1), x + r, y + r * rng.uniform(0.5, 1)), fill=rng.choice(colours))
    return grain(image, 11, 7)


def quilt():
    rng = random.Random(12)
    image = Image.new('RGB', (256, 256))
    d = ImageDraw.Draw(image)
    colours = ((150, 62, 50), (62, 88, 112), (182, 150, 88), (96, 112, 76), (190, 178, 152), (116, 70, 90))
    for i in range(6):
        for j in range(6):
            c = rng.choice(colours)
            x, y = i * 256 // 6, j * 256 // 6
            d.rectangle((x, y, x + 43, y + 43), fill=c)
            for k in range(6, 42, 9):
                d.line((x + k, y, x + k, y + 42), fill=tuple(min(255, v + 22) for v in c), width=2)
            d.rectangle((x, y, x + 43, y + 43), outline=(70, 56, 46))
    return grain(image, 12, 7)


p.texture('ar_dropcloth', cloth(), plain=True)
p.texture('ar_quilt', quilt(), plain=True)
p.texture('ar_logs', whitewash(), plain=True)


def straw():
    y, x = np.mgrid[0:64, 0:64]
    weave = np.where((x // 4 + y // 4) % 2, 14.0, -14.0) + 8 * np.sin((x + y) * 1.3)
    return grain(Image.fromarray(np.clip(np.array((206, 170, 96)) + weave[..., None], 0, 255).astype(np.uint8)), 13, 9)


p.texture('ar_straw', straw(), plain=True)
for name, archive in (('sw_woodflloor', 'sw_shack2'), ('des_ghotwood1', building.archive)):
    p.texture(name, like=(archive, name))


def glazed(name, panes):
    """The window of the building with see-through glass. panes: rectangles of glass in a picture of 256 x 256."""
    a = np.array(txd.image(building.archive, name, 256))[..., :4].astype(np.uint8)
    a = np.array(Image.fromarray(a, 'RGBA').resize((256, 256)))
    a[..., 3] = 255
    for x0, y0, x1, y1 in panes:
        part = a[y0:y1, x0:x1]
        part[..., 3] = np.where(part[..., :3].mean(2) < 185, 55, 255)
    return Image.fromarray(a, 'RGBA')


p.texture('ar_glassf', glazed('trail_win3', ((27, 14, 229, 117), (27, 134, 229, 238))), plain=True)
p.texture('ar_glasss', glazed('wilsd_05_la', ((24, 29, 122, 204), (133, 29, 232, 204))), plain=True)

# ---- the room. x and y are those of the building, z is over the floor.
things = sets.Set(p, 'room', (0, 0, FLOOR), -90, 3)
m = things.mesh
WOOD = sets.WOOD
DARKWOOD = (120, 92, 70)


def wall(axis, at, facing, start, end, holes=()):
    """A wall face at `at` on the axis, from start to end along the other axis, up to the eave. holes: (from, to, low, high)."""
    point = lambda s, z: (at, s, z) if axis == 0 else (s, at, z)
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    stops = sorted({start, end} | {x for h in holes for x in h[:2] if start < x < end})
    for s, e in zip(stops, stops[1:]):
        hole = next((h for h in holes if h[0] < (s + e) / 2 < h[1]), None)
        for low, high in [(0, H)] if not hole else [(0, hole[2]), (hole[3], H)]:
            if high - low > 0.004:
                m.face([point(s, low), point(e, low), point(e, high), point(s, high)], normal, 'ar_logs', tile=3.0)
                m.solid(*sorted_box(point(s, low), point(e, high), axis, -facing * 0.04))


def sorted_box(a, b, axis, out):
    a, b = np.array(a, float), np.array(b, float)
    low, high = np.minimum(a, b), np.maximum(a, b)
    low[axis], high[axis] = sorted((low[axis], low[axis] + out))
    return low, high


hole = lambda w: (*w[1], w[2] - FLOOR, w[3] - FLOOR)
wall(1, SOUTH, 1, WEST, EAST, [hole(WINDOWS[0]), (*DOOR, 0, DOOR_TOP - FLOOR)])
wall(1, NORTH, -1, WEST, EAST)
wall(0, WEST, 1, SOUTH, NORTH, [hole(WINDOWS[1])])
wall(0, EAST, -1, SOUTH, NORTH, [hole(WINDOWS[2])])
# the gables, and the ceiling of boards under the roof
for x, facing in ((WEST, 1), (EAST, -1)):
    m.face([(x, SOUTH, H), (x, NORTH, H), (x, MIDDLE, RIDGE - FLOOR)], (facing, 0, 0), 'ar_logs', tile=3.0)
for y, towards in ((SOUTH, 1), (NORTH, -1)):
    slope = [(WEST, y, H), (EAST, y, H), (EAST, MIDDLE, RIDGE - FLOOR), (WEST, MIDDLE, RIDGE - FLOOR)]
    normal = np.array((0, (RIDGE - EAVE) * towards, -(MIDDLE - SOUTH)))
    m.face(slope, normal, 'des_ghotwood1', (215, 190, 160), tile=2.2, light=1.0)
    things.mesh.collision.add_faces(np.array([things.point(*q) for q in slope]) - things.at, [(0, 1, 2), (0, 2, 3)], 45)
# rafters along the slopes, the ridge beam and two tie beams
for x in (WEST + 0.07, 4.75, 6.2, 7.65, EAST - 0.07):
    for y in (SOUTH, NORTH):
        m.rod((x, y, H - 0.02), (x, MIDDLE, RIDGE - FLOOR - 0.05), 0.045, WOOD, DARKWOOD, sides=4)
m.box((WEST, MIDDLE - 0.07, RIDGE - FLOOR - 0.14), (EAST, MIDDLE + 0.07, RIDGE - FLOOR - 0.02), WOOD, DARKWOOD, skip='xXZ')
for x in (4.75, 7.65):
    m.box((x - 0.06, SOUTH, H - 0.06), (x + 0.06, NORTH, H + 0.02), WOOD, DARKWOOD, skip='yY')
# the floor
m.face([(WEST, SOUTH, 0), (EAST, SOUTH, 0), (EAST, NORTH, 0), (WEST, NORTH, 0)], (0, 0, 1), 'sw_woodflloor', tile=1.9)
m.solid((WEST - 0.1, SOUTH - 0.06, -0.1), (EAST + 0.1, NORTH + 0.1, 0.0))
# the doorway: threshold, the step down to the ground, and the sides of our wall
m.face([(DOOR[0], OUTER[2], 0), (DOOR[1], OUTER[2], 0), (DOOR[1], SOUTH, 0), (DOOR[0], SOUTH, 0)], (0, 0, 1), WOOD, DARKWOOD)
m.face([(DOOR[0], OUTER[2], -0.3), (DOOR[1], OUTER[2], -0.3), (DOOR[1], OUTER[2], 0), (DOOR[0], OUTER[2], 0)], (0, -1, 0), WOOD, (65, 50, 40))
m.solid((DOOR[0], OUTER[2], -0.3), (DOOR[1], SOUTH, 0))
top = DOOR_TOP - FLOOR
for x, facing in ((DOOR[0], 1), (DOOR[1], -1)):
    m.face([(x, OUTER[2], 0), (x, SOUTH, 0), (x, SOUTH, top), (x, OUTER[2], top)], (facing, 0, 0), WOOD, DARKWOOD)
m.face([(DOOR[0], OUTER[2], top), (DOOR[1], OUTER[2], top), (DOOR[1], SOUTH, top), (DOOR[0], SOUTH, top)], (0, 0, -1), WOOD, DARKWOOD)
for low, high in (((DOOR[0] - 0.08, SOUTH, 0), (DOOR[0], SOUTH + 0.02, top + 0.08)), ((DOOR[1], SOUTH, 0), (DOOR[1] + 0.08, SOUTH + 0.02, top + 0.08)),
                  ((DOOR[0], SOUTH, top), (DOOR[1], SOUTH + 0.02, top + 0.08))):
    m.box(low, high, WOOD, DARKWOOD, skip='y')

# the windows from inside: the sides of the hole up to the glass, and a frame with a sill
for axis, (s, e), z0, z1, glass in WINDOWS:
    inner = SOUTH if axis == 1 else WEST if glass < 5 else EAST
    into = 1 if inner < (8 if axis == 1 else 6) else -1  # from the wall into the room
    z0, z1 = z0 - FLOOR, z1 - FLOOR
    q = lambda along, depth, z: (along, depth, z) if axis == 1 else (depth, along, z)
    n = lambda along, depth, z: q(along, depth, z)
    for value, side in ((s, 1), (e, -1)):
        m.face([q(value, glass, z0), q(value, inner, z0), q(value, inner, z1), q(value, glass, z1)], n(side, 0, 0), WOOD, DARKWOOD)
    for z, side in ((z0, 1), (z1, -1)):
        m.face([q(s, glass, z), q(e, glass, z), q(e, inner, z), q(s, inner, z)], (0, 0, side), WOOD, DARKWOOD)
    for a0, a1, b0, b1, deep in ((s - 0.07, s, z0, z1 + 0.07, 0.02), (e, e + 0.07, z0, z1 + 0.07, 0.02), (s, e, z1, z1 + 0.07, 0.02),
                                 (s - 0.1, e + 0.1, z0 - 0.05, z0, 0.09)):
        a, b = np.array(q(a0, inner, b0), float), np.array(q(a1, inner + into * deep, b1), float)
        m.box(np.minimum(a, b), np.maximum(a, b), WOOD, DARKWOOD)


def canvas(centre, normal, width, picture, up=(0, 0, 1), frame=0.035, height=None, free=False):
    """A painting: a stretched canvas with a thin wooden frame, facing `normal`."""
    c, n, u = np.asarray(centre, float), np.asarray(normal, float), np.asarray(up, float)
    n = n / np.linalg.norm(n)
    u = u - n * (u @ n)
    u /= np.linalg.norm(u)
    across = np.cross(u, n)
    height = height or width * 0.75

    def rect(w, h, d):
        return [c + n * d + across * w / 2 * i + u * h / 2 * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    texture, (u0, v0, u1, v1) = cell(picture)
    m.face(rect(width, height, 0.03), n, texture, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=1.15)
    if frame:
        inner, outer = rect(width, height, 0.031), rect(width + 2 * frame, height + 2 * frame, 0.031)
        for k in range(4):
            j = (k + 1) % 4
            m.face([outer[k], outer[j], inner[j], inner[k]], n, WOOD, (170, 130, 90))
    back = rect(width + 2 * frame, height + 2 * frame, 0.0)
    front = rect(width + 2 * frame, height + 2 * frame, 0.031)
    for k in range(4):
        j = (k + 1) % 4
        side = (front[k] + front[j]) / 2 - (c + n * 0.031)
        m.face([back[k], back[j], front[j], front[k]], side, WOOD, (205, 190, 160))
    if free:  # seen from behind as well
        m.face(back, -n, sets.WHITE, (196, 182, 150))


def paper(centre, normal, width, box):
    """A part of the sheet of signs on an upright rectangle."""
    n = np.asarray(normal, float)
    across = np.cross((0, 0, 1), n)
    x0, y0, x1, y1 = box
    height = width * (y1 - y0) / (x1 - x0)
    c = [np.asarray(centre, float) + across * width / 2 * i + np.array((0, 0, height / 2 * j)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.face(c, n, 'ar_signs', uv=[(x0 / 512, y1 / 512), (x1 / 512, y1 / 512), (x1 / 512, y0 / 512), (x0 / 512, y0 / 512)], light=1.15)


# ---- her pictures
back = (0, -1, 0)
canvas((3.86, NORTH, 1.42), back, 0.62, 0)
canvas((4.72, NORTH, 1.55), back, 0.72, 3)
canvas((5.55, NORTH, 1.34), back, 0.52, 1)
canvas((7.78, NORTH, 1.55), back, 0.66, 4)
canvas((8.56, NORTH, 1.38), back, 0.52, FLOWERS)
canvas((WEST, 9.55, 1.45), (1, 0, 0), 0.5, 2)
canvas((8.45, SOUTH, 1.62), (0, 1, 0), 0.62, 5)
canvas((WEST, 6.95, 1.5), (1, 0, 0), 0.5, 6)
# finished ones that lean against the back wall, the first one with its number on the back
for i, (x, width, picture) in enumerate(((8.62, 0.6, 5), (8.52, 0.52, 1), (8.36, 0.46, 3))):
    height = width * 0.75
    y = NORTH - 0.1 - 0.07 * i
    canvas((x - 0.04 * i, y - 0.02, height / 2 + 0.045), (0, -1, 0.22), width, picture)
# and one that she has turned around: the raw canvas on its wooden frame, with what she wrote on it
x0, x1, y = 7.66, 8.14, NORTH - 0.085
m.face([(x0, y, 0.0), (x1, y, 0.0), (x1, y + 0.06, 0.4), (x0, y + 0.06, 0.4)], (0, -1, 0.15), sets.WHITE, (196, 182, 150))
for a, b, low, high in ((x0, x1, 0.0, 0.04), (x0, x1, 0.36, 0.4), (x0, x0 + 0.04, 0.04, 0.36), (x1 - 0.04, x1, 0.04, 0.36)):
    m.face([(a, y + 0.15 * low - 0.004, low), (b, y + 0.15 * low - 0.004, low), (b, y + 0.15 * high - 0.004, high),
            (a, y + 0.15 * high - 0.004, high)], (0, -1, 0.15), WOOD, (205, 170, 120))
paper((7.9, y + 0.022, 0.2), back, 0.38, LABEL)
m.solid((7.62, NORTH - 0.34, 0), (8.96, NORTH, 0.6))


# ---- the easel, turned to where she stands
EASEL, PAINTER = np.array((7.85, 8.78)), np.array((7.12, 8.2))
face = np.append(PAINTER - EASEL, 0) / np.linalg.norm(PAINTER - EASEL)
side = np.cross((0, 0, 1), face)
at = lambda s, f, z: np.array((*EASEL, z)) + side * s + face * f
for s in (-1, 1):
    m.rod(at(s * 0.36, 0.14, 0), at(s * 0.07, -0.02, 1.82), 0.022, WOOD, (190, 150, 105), sides=5)
m.rod(at(0, -0.48, 0), at(0, -0.04, 1.72), 0.022, WOOD, (190, 150, 105), sides=5)
for z, f, half in ((0.78, 0.095, 0.4), (1.55, 0.04, 0.12)):
    m.rod(at(-half, f, z), at(half, f, z), 0.025, WOOD, (190, 150, 105), sides=4)
canvas(at(0, 0.085, 1.155), face + (0, 0, 0.08), 0.82, UNFINISHED, frame=0.015, height=0.66, free=True)
m.solid((EASEL[0] - 0.3, EASEL[1] - 0.3, 0), (EASEL[0] + 0.3, EASEL[1] + 0.3, 1.6))
# her dropcloth, flat on the floor
m.face([(7.05, 8.05, 0.008), (8.4, 8.05, 0.008), (8.4, 9.3, 0.008), (7.05, 9.3, 0.008)], (0, 0, 1), 'ar_dropcloth', tile=1.7)

# ---- the table of paints under the side window
for x, y in ((8.52, 7.55), (8.9, 7.55), (8.52, 8.45), (8.9, 8.45)):
    m.box((x - 0.025, y - 0.025, 0), (x + 0.025, y + 0.025, 0.7), WOOD, DARKWOOD)
m.box((8.46, 7.48, 0.7), (8.96, 8.52, 0.75), WOOD, (190, 160, 125))
m.solid((8.46, 7.48, 0), (8.96, 8.52, 0.75))
m.solid((8.52, 7.9, 0.75), (8.96, 8.46, 1.1))  # the jars with brushes
rng = random.Random(21)
TUBES = ((40, 70, 150), (230, 230, 220), (185, 55, 40), (225, 175, 40), (70, 120, 65), (110, 75, 50), (120, 60, 120), (60, 150, 170))
for i in range(11):
    x, y = 8.54 + 0.11 * (i % 3) + rng.uniform(-0.02, 0.02), 7.56 + 0.075 * i * 0.62 + rng.uniform(-0.01, 0.01)
    a = rng.uniform(-1.2, 1.2)
    d = np.array((math.cos(a), math.sin(a), 0)) * 0.055
    m.rod((x - d[0], y - d[1], 0.767), (x + d[0], y + d[1], 0.767), 0.017, sets.STEEL, TUBES[i % len(TUBES)], sides=5)
for x, y, n in ((8.82, 8.28, 6), (8.62, 8.36, 4), (8.86, 7.98, 3)):
    m.rod((x, y, 0.75), (x, y, 0.89), 0.05, sets.WHITE, (150, 175, 170), sides=8)
    for i in range(n):
        dx, dy = rng.uniform(-0.07, 0.07), rng.uniform(-0.07, 0.07)
        m.rod((x, y, 0.82), (x + dx, y + dy, 1.09), 0.006, WOOD, (170, 120, 80), sides=3, caps=False)
        m.rod((x + dx, y + dy, 1.09), (x + dx * 1.16, y + dy * 1.16, 1.14), 0.011, sets.STEEL, TUBES[rng.randrange(8)], sides=4)
# the palette
ring = [(8.68 + 0.17 * math.cos(a), 7.86 + 0.13 * math.sin(a), 0.757) for a in np.arange(10) * math.pi / 5]
m.face(ring, (0, 0, 1), WOOD, (225, 195, 150))
for i in range(6):
    a = i * 0.8 + 0.5
    x, y = 8.68 + 0.11 * math.cos(a), 7.86 + 0.08 * math.sin(a)
    m.rod((x, y, 0.757), (x, y, 0.767), 0.028, sets.WHITE, TUBES[i], sides=6)

# ---- the table under the front window
TABLE = (4.38, 6.83)
for dx in (-0.34, 0.34):
    for dy in (-0.25, 0.25):
        m.box((TABLE[0] + dx - 0.025, TABLE[1] + dy - 0.025, 0), (TABLE[0] + dx + 0.025, TABLE[1] + dy + 0.025, 0.7), WOOD, DARKWOOD)
m.box((TABLE[0] - 0.41, TABLE[1] - 0.31, 0.7), (TABLE[0] + 0.41, TABLE[1] + 0.31, 0.745), WOOD, (200, 165, 125))
m.solid((TABLE[0] - 0.41, TABLE[1] - 0.31, 0), (TABLE[0] + 0.41, TABLE[1] + 0.31, 0.745))
for x, y, colour in ((4.14, 6.84, (70, 100, 140)), (4.66, 6.9, (175, 80, 55))):  # a mug at each place
    m.rod((x, y, 0.745), (x, y, 0.845), 0.038, sets.WHITE, colour, sides=8)
    m.rod((x, y + 0.035, 0.775), (x, y + 0.075, 0.8), 0.008, sets.WHITE, colour, sides=4)
m.rod((4.42, 6.65, 0.745), (4.42, 6.65, 0.91), 0.055, sets.WHITE, (90, 130, 150), sides=8)  # a jar with flowers of the meadow
for i, colour in enumerate(((235, 200, 60), (225, 225, 235), (170, 90, 170), (235, 200, 60), (210, 70, 50))):
    dx, dy = 0.09 * math.cos(i * 2.4), 0.07 * math.sin(i * 2.4)
    z = 1.05 + 0.025 * (i % 3)
    m.rod((4.42, 6.65, 0.88), (4.42 + dx, 6.65 + dy, z), 0.004, sets.WHITE, (80, 110, 60), sides=3, caps=False)
    m.rod((4.42 + dx, 6.65 + dy, z), (4.42 + dx, 6.65 + dy, z + 0.02), 0.026, sets.WHITE, colour, sides=6)
# the letter that she is writing
m.face([(4.25, 6.9, 0.747), (4.47, 6.93, 0.747), (4.44, 7.1, 0.747), (4.22, 7.07, 0.747)], (0, 0, 1), sets.WHITE, (235, 232, 215))

# ---- the cooking corner on the back wall
m.box((5.98, NORTH - 0.52, 0), (7.3, NORTH, 0.86), WOOD, (110, 140, 120), skip='Y')
for x0, x1 in ((6.02, 6.43), (6.45, 6.86), (6.88, 7.26)):
    m.face([(x0, NORTH - 0.522, 0.08), (x1, NORTH - 0.522, 0.08), (x1, NORTH - 0.522, 0.8), (x0, NORTH - 0.522, 0.8)], (0, -1, 0),
           WOOD, (80, 110, 92))
for x in (6.34, 6.49, 6.92):
    m.box((x, NORTH - 0.545, 0.55), (x + 0.028, NORTH - 0.522, 0.67), sets.STEEL, (200, 200, 205), skip='Y')
m.box((5.95, NORTH - 0.55, 0.86), (7.33, NORTH, 0.9), WOOD, (205, 175, 135))
m.solid((5.95, NORTH - 0.55, 0), (7.33, NORTH, 0.9))
m.box((6.08, NORTH - 0.46, 0.9), (6.66, NORTH - 0.08, 0.95), sets.STEEL, (90, 90, 96))  # two hot plates
for x in (6.23, 6.51):
    m.rod((x, NORTH - 0.27, 0.95), (x, NORTH - 0.27, 0.962), 0.1, sets.STEEL, (45, 45, 48), sides=10)
m.rod((6.23, NORTH - 0.27, 0.962), (6.23, NORTH - 0.27, 1.11), 0.095, sets.STEEL, (175, 70, 55), sides=10, end_radius=0.07)  # kettle
m.rod((6.23, NORTH - 0.27, 1.11), (6.23, NORTH - 0.27, 1.15), 0.025, sets.STEEL, sides=6)
m.rod((6.16, NORTH - 0.31, 1.03), (6.05, NORTH - 0.37, 1.1), 0.014, sets.STEEL, (175, 70, 55), sides=5)
m.rod((6.98, NORTH - 0.28, 0.9), (6.98, NORTH - 0.28, 0.99), 0.17, sets.STEEL, (170, 175, 180), sides=12, caps=False, inside=True)  # wash bowl
m.face([(6.98 + 0.17 * math.cos(a), NORTH - 0.28 + 0.17 * math.sin(a), 0.93) for a in np.arange(12) * math.pi / 6], (0, 0, 1),
       sets.STEEL, (120, 150, 160))
for z in (1.36, 1.72):
    m.box((5.98, NORTH - 0.2, z - 0.03), (7.3, NORTH, z), WOOD, DARKWOOD, skip='Y')
    for x in (6.03, 7.25):  # a bracket under each end
        m.rod((x, NORTH - 0.16, z - 0.035), (x, NORTH - 0.01, z - 0.16), 0.014, WOOD, DARKWOOD, sides=4)
    for i in range(7):
        x, y = 6.09 + 0.182 * i, NORTH - 0.1
        if z < 1.5:  # preserves in glass, each with its lid and a paper label
            high = 0.13 + 0.025 * ((i * 3) % 3)
            colour = ((150, 40, 50), (205, 140, 30), (95, 120, 50), (90, 35, 80), (215, 165, 60))[i % 5]
            m.rod((x, y, z), (x, y, z + high), 0.058, sets.WHITE, colour, sides=8)
            m.rod((x, y, z + high * 0.3), (x, y, z + high * 0.68), 0.06, sets.WHITE, (232, 224, 200), sides=8, caps=False)
            m.rod((x, y, z + high), (x, y, z + high + 0.022), 0.045, sets.STEEL, (190, 165, 110), sides=8)
        else:        # tins
            colour = ((60, 100, 70), (170, 60, 45), (60, 80, 130), (190, 150, 60))[(i * 3) % 4]
            m.rod((x, y, z), (x, y, z + 0.13), 0.052, sets.STEEL, sides=8)
            m.rod((x, y, z + 0.015), (x, y, z + 0.115), 0.054, sets.WHITE, colour, sides=8, caps=False)

# ---- beside the door: hooks with her smock and hat
m.box((6.85, SOUTH, 1.62), (7.75, SOUTH + 0.035, 1.72), WOOD, DARKWOOD, skip='y')
for x in (6.97, 7.28, 7.62):
    m.rod((x, SOUTH + 0.03, 1.66), (x, SOUTH + 0.1, 1.69), 0.012, sets.STEEL, sides=5)
def cloth_piece(corners, colour, depth):
    """A flat piece of cloth on the front wall, `depth` in front of it, with its edges."""
    middle = np.mean(corners, axis=0)
    m.face([(x, SOUTH + depth, z) for x, z in corners], (0, 1, 0), 'ar_dropcloth', colour, tile=1.4)
    for (x0, z0), (x1, z1) in zip(corners, corners[1:] + corners[:1]):
        out = np.array((z1 - z0, 0, x0 - x1))
        if out @ ((x0 + x1) / 2 - middle[0], 0, (z0 + z1) / 2 - middle[1]) < 0:
            out = -out
        m.face([(x0, SOUTH + depth, z0), (x1, SOUTH + depth, z1), (x1, SOUTH, z1), (x0, SOUTH, z0)], out, 'ar_dropcloth', colour, tile=1.4)


SMOCK = (105, 135, 175)
cloth_piece([(6.8, 0.84), (7.16, 0.84), (7.1, 1.48), (6.86, 1.48)], SMOCK, 0.08)   # the body
cloth_piece([(6.86, 1.48), (7.1, 1.48), (7.02, 1.66), (6.94, 1.66)], SMOCK, 0.08)  # the shoulders on the hook
for side in (-1, 1):                                                              # the sleeves
    x = 6.98 + side * 0.12
    cloth_piece([(x, 1.5), (x + side * 0.07, 1.43), (x + side * 0.15, 0.98), (x + side * 0.06, 0.96)], (88, 115, 155), 0.06)
# her straw hat
m.rod((7.62, SOUTH + 0.085, 1.62), (7.62, SOUTH + 0.1, 1.62), 0.2, 'ar_straw', sides=14)
m.rod((7.62, SOUTH + 0.1, 1.62), (7.62, SOUTH + 0.135, 1.62), 0.105, sets.WHITE, (150, 50, 40), sides=12, caps=False)
m.rod((7.62, SOUTH + 0.135, 1.62), (7.62, SOUTH + 0.19, 1.62), 0.1, 'ar_straw', sides=12, end_radius=0.075)
paper((WEST + 0.004, 7.45, 1.45), (1, 0, 0), 0.26, NOTE)
paper((7.99, SOUTH + 0.004, 1.05), (0, 1, 0), 0.34, CALENDAR)

# ---- lamps on long cords from the ridge
for x in (5.45, 7.1):
    m.rod((x, MIDDLE, 2.3), (x, MIDDLE, RIDGE - FLOOR - 0.14), 0.007, sets.STEEL, sets.DARK, sides=3, caps=False)
    m.rod((x, MIDDLE, 2.15), (x, MIDDLE, 2.3), 0.21, sets.STEEL, (90, 110, 90), sides=10, caps=False, end_radius=0.06, inside=True)
    m.face([(x + 0.16 * math.cos(a), MIDDLE + 0.16 * math.sin(a), 2.19) for a in np.arange(10) * math.pi / 5], (0, 0, -1),
           sets.WHITE, (255, 240, 190), light=1.38)

# ---- the quilt on the bed
BED = (WEST + 1.22, NORTH - 0.62)


# ---- furniture and the door of the game
def turn(degrees):
    a = math.radians(degrees)
    return np.array(((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1)))


def stand(number, x, y, degrees=0, z=0.0):
    """A model of the game, turned counter-clockwise, with the middle of its outline at (x, y) and its underside z over the floor."""
    name, archive = assets.models()[number][:2]
    thing = scene.Thing(name, archive, (0, 0, 0), turn(degrees), number=number)
    v = np.vstack([q.v for q in thing.parts]) @ turn(degrees)
    thing.position = p.world(np.array((x, y, FLOOR + z)) - (*((v.min(0) + v.max(0))[:2] / 2), v.min(0)[2]))[0]
    p.room.append(thing)
    return thing


def high_end(number):
    """The direction, seen from the middle of a model, of its highest part: the back of a chair, the head of a bed."""
    name, archive = assets.models()[number][:2]
    v = np.vstack([q.v for q in scene.Thing(name, archive, (0, 0, 0), np.eye(3), number=number).parts])
    top = v[v[:, 2] > v[:, 2].max() - 0.12]
    d = (top.mean(0) - (v.min(0) + v.max(0)) / 2)[:2]
    return math.degrees(math.atan2(d[1], d[0]))


def seat(number, x, y, look):
    """A chair whose sitter looks in the direction `look`, in degrees: its back is on the other side."""
    thing = stand(number, x, y, look + 180 - high_end(number))
    m.solid((x - 0.24, y - 0.24, 0), (x + 0.24, y + 0.24, 0.5))
    return thing


def chair(x, y, look):
    """A plain wooden chair. The sitter looks in the direction `look`, in degrees, and the back is behind them."""
    a = math.radians(look)
    ahead, across = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
    at_ = lambda f, s, z: np.array((x, y, z)) + ahead * f + across * s
    for s in (-0.18, 0.18):
        m.rod(at_(0.18, s, 0), at_(0.18, s, 0.42), 0.022, WOOD, DARKWOOD, sides=4)
        m.rod(at_(-0.18, s, 0), at_(-0.21, s, 0.93), 0.024, WOOD, DARKWOOD, sides=4)
    for bottom, top, f in ((0.6, 0.65, -0.198), (0.79, 0.9, -0.21)):  # two flat boards across the back
        low, high = at_(f - 0.012, -0.18, bottom), at_(f + 0.012, 0.18, top)
        m.box(np.minimum(low, high), np.maximum(low, high), WOOD, (160, 120, 90))
    low, high = at_(-0.21, -0.21, 0.41), at_(0.21, 0.21, 0.455)
    m.box(np.minimum(low, high), np.maximum(low, high), WOOD, (170, 130, 95))
    low, high = at_(-0.23, -0.22, 0), at_(0.21, 0.22, 0.455)
    m.solid(np.minimum(low, high), np.maximum(low, high))
    low, high = at_(-0.23, -0.21, 0.455), at_(-0.17, 0.21, 0.93)
    m.solid(np.minimum(low, high), np.maximum(low, high))


CHAIRS = ((3.66, TABLE[1], 0), (5.1, TABLE[1], 180))  # x, y, where the sitter looks
for x, y, look in CHAIRS:
    chair(x, y, look)
ROCKER = (7.72, 7.12)
ROCKER_LOOK = math.degrees(math.atan2(EASEL[1] - ROCKER[1], EASEL[0] - ROCKER[0]))
seat(2096, *ROCKER, ROCKER_LOOK)
# the iron bed with its head at the west wall
stand(1800, *BED, 90)
bed_low, bed_high = (WEST + 0.03, NORTH - 1.22), (WEST + 2.41, NORTH - 0.01)
m.solid((*bed_low, 0), (*bed_high, 0.77))
for x in (bed_low[0], bed_high[0] - 0.09):  # the rails at both ends
    m.solid((x, bed_low[1], 0.77), (x + 0.09, bed_high[1], 1.15))
# her quilt over the mattress
x0, x1, y0, y1, z = WEST + 0.85, WEST + 2.24, NORTH - 1.215, NORTH - 0.04, 0.785
m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1), 'ar_quilt', tile=1.1)
m.face([(x0, y0, z - 0.3), (x1, y0, z - 0.3), (x1, y0, z), (x0, y0, z)], (0, -1, 0), 'ar_quilt', tile=1.1)
m.face([(x1, y0, z - 0.24), (x1, y1, z - 0.24), (x1, y1, z), (x1, y0, z)], (1, 0, 0), 'ar_quilt', tile=1.1)
# the pillow: soft, with cut corners in plan, fullest in the middle
a, b, c, d = WEST + 0.27, WEST + 0.74, y0 + 0.2, y1 - 0.2
rings = []
for i, h in ((0.035, 0.775), (0.0, 0.815), (0.012, 0.85), (0.055, 0.885), (0.13, 0.903)):
    x2, x3, y2, y3, corner = a + i, b - i, c + i, d - i, 0.075 - i * 0.3
    rings.append([(x2 + corner, y2, h), (x3 - corner, y2, h), (x3, y2 + corner, h), (x3, y3 - corner, h),
                  (x3 - corner, y3, h), (x2 + corner, y3, h), (x2, y3 - corner, h), (x2, y2 + corner, h)])
for low, high in zip(rings, rings[1:]):
    for k, out in enumerate(((0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1))):
        m.face([low[k], low[(k + 1) % 8], high[(k + 1) % 8], high[k]], (*out, 0.7), sets.WHITE, (238, 234, 222))
m.face(rings[-1], (0, 0, 1), sets.WHITE, (238, 234, 222))
stand(2841, 5.75, 8.05, 0, 0.012)  # a round rug in the middle

door = p.door('panel_low', (DOOR[1] + 0.03, 6.44, FLOOR), 180)  # low, because the eave is only 1.97 m above the floor

# ---- the sign and a picture on the front wall, outside
m.make()
outside = sets.Set(p, 'sign', (0, 0, FLOOR), -90, 4)
m = outside.mesh
y = OUTER[2] - 0.035
m.box((6.93, y, 1.2), (8.93, OUTER[2], 1.96), WOOD, (150, 120, 90), skip='Y')
paper((7.93, y - 0.003, 1.58), (0, -1, 0), 1.96, BOARD)
canvas((7.9, OUTER[2] - 0.012, 0.69), (0, -1, 0), 0.8, 0)
p.wall_sign([m.part()], (0, 0, FLOOR), name='ar_painter_sign')

# ---- the panes of glass, from the faces of the painted windows
GLASS = {'trail_win3': 'ar_glassf', 'wilsd_05_la': 'ar_glasss'}


def mine(q, face):
    """A painted window or door of our cabin."""
    if q.texture(face) not in PAINTED:
        return False
    middle = q.v[q.t[face]].mean(0)
    return OUTER[0] - 0.3 < middle[0] < OUTER[1] + 0.3 and OUTER[2] - 0.3 < middle[1] < OUTER[3] + 0.3


v, t, mat, uv, normal, names, panes = [], [], [], [], [], [], col.Collision('new', 0)
for q in building.parts:
    for i in range(len(q.t)):
        if not mine(q, i) or q.texture(i) not in GLASS:
            continue
        name = GLASS[q.texture(i)]
        if name not in names:
            names.append(name)
        corners = q.v[q.t[i]]
        n = np.cross(corners[1] - corners[0], corners[2] - corners[0])
        n /= np.linalg.norm(n)
        for order, facing in (((0, 1, 2), n), ((0, 2, 1), -n)):
            base = len(v)
            v += list(corners[list(order)])
            uv += list(q.uv[q.t[i]][list(order)])
            normal += [facing] * 3
            t.append((base, base + 1, base + 2))
            mat.append(names.index(name))
        panes.add_faces(corners, [(0, 1, 2), (0, 2, 1)], 45)
day = np.tile(np.array((200, 200, 200, 255), np.uint8), (len(v), 1))
night = np.tile(np.array((110, 105, 95, 255), np.uint8), (len(v), 1))
glass = p.make([dff.Part(np.array(v), t, mat, [dff.material(n) for n in names], np.array(uv), np.array(normal), day, night, 'glass')],
               (0, 0, 0), panes, name='ar_cabin_glass')
glass.flags = 0x4  # drawn last

# ---- the cabin: its painted windows and door go, and the space inside
parts = []
for q in building.parts:
    q = q.keep([i for i in range(len(q.t)) if not mine(q, i)])
    q = cut.part(q, (DOOR[0], OUTER[2] - 0.035, 0.2), (DOOR[1], SOUTH + 0.01, DOOR_TOP))
    parts.append(q)
solid = building.collision
# The top is at the eave: the collision of the roof above it stays.
for low, high in [((WEST, SOUTH, 0.0), (EAST, NORTH, EAVE + 0.02)), ((DOOR[0] - 0.01, OUTER[2] - 0.05, 0.0), (DOOR[1] + 0.01, SOUTH + 0.01, DOOR_TOP))] + [
        ((s, OUTER[2] - 0.05, z0), (e, SOUTH + 0.01, z1)) if axis == 1 else
        ((min(g, 6) - 0.2 if g < 5 else EAST - 0.01, s, z0), (WEST + 0.01 if g < 5 else OUTER[1] + 0.05, e, z1))
        for axis, (s, e), z0, z1, g in WINDOWS]:
    solid = cut.collision(solid, low, high)
p.change_building(parts, solid)

# ---- the openings, what must work, and her day
p.opening((DOOR[0], OUTER[2], 0.1), (DOOR[1], SOUTH, DOOR_TOP))  # from below the step
for axis, (s, e), z0, z1, g in WINDOWS:
    if axis == 1:
        p.opening((s, OUTER[2], z0), (e, SOUTH, z1), 1)
    else:
        p.opening((OUTER[0] if g < 5 else EAST, s, z0), (WEST if g < 5 else OUTER[1], e, z1), 0)

low, high = p.world((WEST, SOUTH, FLOOR - 0.2))[0], p.world((EAST, NORTH, RIDGE))[0]
p.ini = '''[Indoor.PaintersCabin]
Box=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
NameText=Painter's Cabin
Sky=12
Windows=1
''' % (*low, *high)
GROUND = 0.29
p.street = p.world((6.14, 3.4, GROUND))[0]
spot = lambda x, y: p.world((x, y, FLOOR + 0.2))[0]
p.goals = {'inside the door': spot(6.14, 7.0), 'at the table': spot(5.5, 7.6), 'beside the bed': spot(4.6, 8.55),
           'at the cooker': spot(6.5, 9.25), 'at the easel': spot(7.0, 8.4), 'at the rocking chair': spot(7.0, 7.3),
           'beside the cabin': p.world((10.6, 6.0, 0.45))[0]}

h = life.Home(p)
for name, x, y, z in (('street', 6.14, 3.6, GROUND), ('step', 6.14, 5.9, GROUND), ('inside', 6.14, 7.3, FLOOR), ('middle', 6.0, 8.2, FLOOR),
                      ('by the table', 4.62, 8.05, FLOOR), ('by the bed', 4.6, 8.5, FLOOR), ('cooker', 6.5, 9.15, FLOOR),
                      ('easel', 6.8, 8.2, FLOOR), ('rocker', 7.0, 7.6, FLOOR)):
    h.point(name, x, y, z)
h.link('street', 'step', 'inside', 'middle', 'easel', 'rocker', 'inside', 'by the table', 'middle', 'by the bed')
h.link('middle', 'cooker')
h.spot('bed', 'by the bed', (WEST + 1.25, NORTH - 0.62), (0, -1), 'sleep_right', FLOOR, up=0.06)
h.spot('chair', 'by the table', (CHAIRS[1][0] - 0.03, CHAIRS[1][1]), (-1, 0), 'at_table', FLOOR, up=0.085)
h.spot('cooker', 'cooker', (6.45, 9.25), (0, 1), 'stand', FLOOR)
h.spot('easel', 'easel', tuple(PAINTER), tuple(-face[:2]), 'look', FLOOR)
look = (math.cos(math.radians(ROCKER_LOOK)), math.sin(math.radians(ROCKER_LOOK)))
h.spot('rocker', 'rocker', ROCKER, look, 'sit', FLOOR, up=0.08)
h.away(6.14, -13.0, -0.2)
h.away(17.0, 3.4, 0.6)
h.person(197, 'woman', {0: 'bed', 7: 'cooker', 8: 'chair', 9: 'easel', 12: 'chair', 13: 'easel', 16: 'out', 18: 'cooker', 19: 'rocker', 23: 'bed'})

eye = lambda x, y: p.world((x, y, FLOOR + 1.65))[0]
EYES = [eye(*q) for q in ((6.14, 6.9), (6.0, 8.2), (4.6, 8.4), (3.8, 7.7), (5.3, 7.7), (6.6, 9.2), (7.0, 8.3), (8.3, 9.3), (7.2, 7.0))]
Z = FLOOR


def shot(eye_at, target, fov=85, size=(1600, 1000), cut_at=None):
    return scene.picture(p.things(), p.world(eye_at)[0], p.world(target)[0], size, fov,
                         cut=None if cut_at is None else building.position[2] + cut_at)


VIEWS = {'in': ((6.14, 6.75, Z + 1.7), (6.0, 9.6, Z + 0.9), 95), 'west': ((8.6, 7.0, Z + 1.75), (3.6, 9.0, Z + 0.8), 85),
         'east': ((3.6, 8.3, Z + 1.75), (8.6, 8.3, Z + 0.8), 85), 'front': ((6.4, 9.9, Z + 1.75), (5.6, 6.6, Z + 0.7), 95),
         'roof': ((3.6, 7.0, Z + 1.0), (8.5, 9.5, Z + 2.2), 90),
         'table': ((5.9, 8.4, Z + 1.6), (4.2, 6.7, Z + 0.6), 70), 'rocker': ((6.2, 7.3, Z + 1.5), (8.2, 8.0, Z + 0.7), 75),
         'kitchen': ((6.3, 7.6, Z + 1.6), (6.9, 10.0, Z + 1.0), 70), 'bed': ((5.9, 7.5, Z + 1.6), (3.8, 9.7, Z + 0.4), 70),
         'door': ((4.6, 8.4, Z + 1.6), (6.8, 6.5, Z + 1.0), 75),
         'road': ((5.0, -2.5, 2.0), (6.5, 6.4, 1.4), 60), 'outside': ((6.4, 2.4, 1.9), (6.5, 6.4, 1.3), 70),
         'left': ((-1.5, 5.0, 2.0), (4.0, 8.0, 1.5), 65), 'right': ((13.5, 5.0, 2.0), (8.0, 8.5, 1.5), 65),
         'look_in': ((4.4, 5.0, 2.0), (4.5, 8.0, 1.2), 60), 'look_in_east': ((10.6, 8.2, 2.1), (6.0, 8.3, 1.0), 60)}
PLAN = ((6.14, 8.3, 9.0), (6.14, 8.301, 0.0), 45)

if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'tmp'), exist_ok=True)
    if 'views' in sys.argv:
        for name in sys.argv[sys.argv.index('views') + 1:] or VIEWS:
            if name == 'plan':
                shot(*PLAN, size=(1600, 1200), cut_at=2.3).save(os.path.join(OUT, 'tmp', 'plan.png'))
            else:
                e, target, fov = VIEWS[name]
                shot(e, target, fov).save(os.path.join(OUT, 'tmp', name + '.png'))
    elif 'progress' in sys.argv:
        image = Image.new('RGB', (1600, 900), (30, 30, 30))
        for i, name in enumerate(('road', 'in', 'east', 'west', 'front')):
            e, target, fov = VIEWS[name]
            image.paste(shot(e, target, fov, (533, 450)), (533 * (i % 3), 450 * (i // 3)))
        image.paste(shot(*PLAN, size=(533, 450), cut_at=2.3), (1066, 450))
        image.save(os.path.join(OUT, 'progress.png'))
    else:
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
        print(p.ini)
