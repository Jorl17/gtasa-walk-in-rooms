"""A bee keeper's honey house: the old wooden barn beside the dirt road in the hills of North Rock (model ce_oldhut1), east of
Los Santos. It is 3.7 m high under the roof at its highest, too low for a second level, so the keeper sleeps in a room beside
the work room.

The barn has real holes for a door, two windows, a side doorway and the wide barn doors at the back, and all of them stay. From
the barn doors: the work room with the honey drum, the frames, the candles and the glass hive in the front wall. Behind a
partition the keeper's room. In the front wing, towards the road, the honey shop that nobody watches, with the jars in its window.
Painted hives stand in the yard.

The barn model stands three times on the map, so ours gets its own number and a Swap. All positions are in the frame of the
building: -y looks to the road, and the floor is at -2.13."""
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
import life
import moving
import pictures
import roadside
import scene
import visible
from flat import GLASS, Model
from place import Place

p = Place('HoneyHouse', 'ce_oldhut1', (2352, -653), 100680)
building = p.building

F = -2.13  # the floor of the barn
FLOOR = F + 0.03  # our boards on it, over the red stains of the old ones
FY, BY, WX, EX = -1.80, 2.35, -6.17, 6.30  # our linings in the long room: front, porch side, barn doors, east end
PX, PX1 = 2.12, 2.22  # the partition between the work room and the keeper's room
WW, WE, WF, WB = 2.26, 6.50, -5.72, -2.07  # the linings of the front wing
WING_CEILING = 0.32  # the barn's roof over the wing comes down to 0.34 at its lowest corner
FRONT_DOOR = (-3.60, -2.46)  # the barn door, 1.20 wide, in an opening of the barn that is 1.50 wide
FRONT_TOP = F + 2.16
SIDE_DOOR = (-4.63, -3.13, F, -0.07)  # along y: the open doorway of the shop
INNER = (4.105, 4.995)  # along x: the door from the shop to the keeper's room
PARTITION_DOOR = (0.35, 1.24)  # along y
DOOR_TOP = F + 2.07
PORCH_WINDOW = (-2.92, 0.42, -0.86, 0.30)  # x from, x to, z from, z to
JAR_WINDOW = (3.20, 5.84, -0.86, 0.30)
BARN_DOORS = (-1.41, 2.07, F, 0.17)  # along y


def roof(y):
    """The height of the underside of the roof over the long room."""
    return 1.16 - 0.2175 * y


# ---- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def grained(image, amount, seed=1):
    noise = np.random.default_rng(seed).normal(0, amount, (image.height, image.width, 1))
    return Image.fromarray(np.clip(np.asarray(image.convert('RGB')) + noise, 0, 255).astype(np.uint8))


def boards(colour, gap, width, seed, size=256, level=False):
    """Planks with a dark gap between them and some grain."""
    rng = np.random.default_rng(seed)
    image = Image.new('RGB', (size, size), colour)
    draw = ImageDraw.Draw(image)
    for x in range(0, size, width):
        tone = rng.uniform(0.9, 1.08)
        draw.rectangle((x, 0, x + width - 1, size), fill=tuple(min(255, int(c * tone)) for c in colour))
        for _ in range(7):
            u, v, length = x + rng.integers(3, width - 3), rng.integers(0, size), rng.integers(20, 90)
            draw.line((u, v, u + rng.integers(-2, 3), v + length), fill=tuple(int(c * 0.84) for c in colour))
        draw.line((x, 0, x, size), fill=gap, width=2)
        for y in (int(rng.integers(10, size)),):
            draw.ellipse((x + 4, y, x + 8, y + 4), fill=gap)
    image = grained(image, 5, seed)
    return image.rotate(90) if level else image


p.texture('ar_barn', like=(building.archive, 'sw_barnwood4'))
p.texture('ar_white', boards((214, 204, 178), (150, 138, 114), 32, 3), plain=True)
p.texture('ar_pine', boards((160, 116, 72), (96, 66, 40), 42, 4), plain=True)
p.texture('ar_floor', boards((132, 100, 68), (70, 50, 34), 36, 5), plain=True)

# One picture with every plain colour, 4 x 4 squares, so that most small things are one material.
SWATCHES = {'iron': (48, 46, 44), 'steel': (168, 170, 166), 'wood': (126, 88, 52), 'dark': (74, 50, 30),
            'wax': (226, 182, 80), 'cream': (232, 224, 198), 'white': (236, 234, 224), 'blue': (110, 146, 180),
            'yellow': (206, 160, 58), 'green': (126, 148, 108), 'red': (146, 54, 40), 'straw': (190, 156, 90),
            'leather': (96, 62, 38), 'black': (22, 20, 18), 'cloth': (120, 112, 96), 'amber': (196, 118, 24)}
atlas = Image.new('RGB', (256, 256))
for i, colour in enumerate(SWATCHES.values()):
    atlas.paste(grained(Image.new('RGB', (64, 64), colour), 2 if i == 1 else 7, i), ((i % 4) * 64, (i // 4) * 64))
p.texture('ar_swatch', atlas, plain=True)


def swatch(name):
    i = list(SWATCHES).index(name)
    return (i % 4) / 4 + 0.02, (i // 4) / 4 + 0.02, (i % 4) / 4 + 0.23, (i // 4) / 4 + 0.23


# The honey, from the pale of spring to the nearly black of the pine woods: eight upright strips with the shine of the glass.
FIELDS = (('BLUEBERRY ACRES', (250, 234, 170)), ('HILLTOP FARM', (246, 210, 96)), ('HAMPTON BARNS', (233, 178, 48)),
          ('MONTGOMERY', (214, 142, 28)), ('PALOMINO CREEK', (178, 101, 20)), ('FERN RIDGE', (130, 66, 16)),
          ('NORTH ROCK', (84, 40, 12)), ('BACK O BEYOND', (38, 18, 8)))
honey = Image.new('RGB', (512, 64))
for i, (_, colour) in enumerate(FIELDS):
    strip = Image.new('RGB', (64, 64), colour)
    draw = ImageDraw.Draw(strip)
    light = tuple(min(255, int(c * 1.25) + 30) for c in colour)
    draw.rectangle((24, 4, 34, 60), fill=light)
    draw.rectangle((44, 4, 46, 60), fill=light)
    draw.rectangle((0, 0, 63, 5), fill=tuple(int(c * 0.6) for c in colour))
    honey.paste(strip, (i * 64, 0))
p.texture('ar_honey', grained(honey, 4), plain=True)


def comb_picture():
    """Wax cells: capped ones, some with honey, some empty."""
    rng = np.random.default_rng(11)
    image = Image.new('RGB', (256, 256), (176, 122, 40))
    draw = ImageDraw.Draw(image)
    r = 9
    for row in range(19):
        for column in range(18):
            x, y = column * 15.6 + (row % 2) * 7.8, row * 13.5
            six = [(x + r * math.sin(a), y + r * math.cos(a)) for a in np.arange(6) * math.pi / 3]
            capped = y < 90 + 30 * math.sin(x / 40)
            colour = (222, 176, 84) if capped else [(204, 134, 24), (112, 68, 22), (156, 92, 20)][rng.integers(3)]
            draw.polygon(six, fill=colour, outline=(140, 96, 34) if capped else (236, 200, 110))
    return grained(image, 9, 11)


p.texture('ar_comb', comb_picture(), plain=True)
fur = Image.new('RGB', (64, 64), (212, 146, 30))
draw = ImageDraw.Draw(fur)
for x in (0, 17, 34, 49):
    draw.rectangle((x, 0, x + 8, 63), fill=(34, 24, 14))
p.texture('ar_bee', grained(fur, 16, 2), plain=True)

# ---- papers and labels, on one picture of 1024 x 1024
sheet_of_paper = Image.new('RGB', (1024, 1024), (226, 218, 196))
pen = ImageDraw.Draw(sheet_of_paper)


def paper(box, lines, colour=(226, 218, 196), ink=(46, 36, 30), name='segoepr', size=26, border=False, centre=False):
    """Write lines in a box of the picture. The box is the place of one paper or sign."""
    x0, y0, x1, y1 = box
    pen.rectangle((x0, y0, x1 - 1, y1 - 1), fill=colour)
    if border:
        pen.rectangle((x0 + 5, y0 + 5, x1 - 6, y1 - 6), outline=ink, width=3)
    face, step = font(size, name), int(size * 1.35)
    y = y0 + (y1 - y0 - step * len(lines)) / 2
    for line in lines:
        wide = pen.textlength(line, font=face)
        assert wide <= (x1 - x0) * 0.92, 'the text does not fit: %s (%d of %d)' % (line, wide, x1 - x0)
        pen.text((x0 + (x1 - x0 - wide) / 2 if centre else x0 + (x1 - x0) * 0.05, y), line, font=face, fill=ink)
        y += step
    return box


PAPERS = {
    'told': paper((0, 0, 500, 560), ['TOLD THE BEES', '', 'Spring 87. Dora and I are wed.', 'Spring 88. The hard frost.',
                                     '    Lost two hives.', 'Spring 89. New roof. Most of it.', 'Spring 90. My sister had a girl.',
                                     'Spring 91. Dora went in January.', '    They were quiet a week.', 'Spring 92. I am still here.',
                                     '    So are you.'], size=25),
    'money': paper((500, 0, 1024, 250), ['TAKE A JAR', 'LEAVE $3 IN THE BOX', 'THE BEES ARE WATCHING'], (238, 230, 204), name='comicbd', size=34,
                   border=True, centre=True),
    'outside': paper((500, 250, 1024, 500), ['HONEY', 'WAX CANDLES', 'walk in'], (224, 212, 176), (86, 44, 20), 'georgiab', 52,
                     border=True, centre=True),
    'letter': paper((0, 560, 260, 900), ['Dear friend,', '', 'your swarm of', 'May is doing', 'well up here.', 'The queen has',
                                         'your temper.', '', '   W. at Fern', '   Ridge'], size=22),
    'letter2': paper((260, 560, 520, 900), ['Montgomery,', 'June', '', 'Clover all the', 'way to the', 'river. Send', 'jars if you', 'can spare',
                                            'any.', '        Ada'], (214, 216, 208), (30, 36, 70), size=22),
    'moult': paper((520, 500, 1024, 640), ['WAX 140 F. NOT HOTTER.', 'WICK FIRST, THEN POUR.'], (236, 228, 200), name='segoepr', size=29),
    'year': paper((520, 640, 1024, 900), ['JARS THIS YEAR', 'May ........ 64', 'June ........ 112', 'July ......... 97', 'Aug ......... 30'],
                  (230, 224, 204), (30, 40, 80), size=32),
}
for i, (field, _) in enumerate(FIELDS):
    x, y = (i % 4) * 256, 900 + (i // 4) * 62
    PAPERS[field] = paper((x, y, x + 256, y + 62), [field], (234, 226, 198), name='arialbd', size=23, border=True, centre=True)
p.texture('ar_papers', sheet_of_paper)

# the map of who flew where: the map of the game from the hills to the creek, with the bees' ways drawn on it by hand
LOW, HIGH, SIZE = (1500, -1100), (2900, 120), (1024, 892)
chart = pictures.state_map(LOW, HIGH, SIZE).convert('RGB')
chart = Image.blend(chart, Image.new('RGB', SIZE, (226, 210, 172)), 0.35)
pen2 = ImageDraw.Draw(chart)
on = lambda x, y: pictures.on_map(x, y, LOW, HIGH, SIZE)
home = on(2352, -653)
for x, y, words, ink in ((2270, -60, 'linden, June', (150, 30, 20)), (1930, -330, 'sage', (30, 60, 130)), (2650, -250, 'clover', (40, 110, 40)),
                         (2560, -780, 'pine. BLACK', (20, 16, 12)), (1780, -720, 'Dora\'s row', (130, 40, 110)),
                         (2760, -520, 'W. saw 3 here', (150, 90, 20))):
    end = on(x, y)
    mid = ((home[0] + end[0]) / 2 + (end[1] - home[1]) * 0.18, (home[1] + end[1]) / 2 - (end[0] - home[0]) * 0.18)
    way = [tuple((1 - t) ** 2 * np.array(home) + 2 * (1 - t) * t * np.array(mid) + t ** 2 * np.array(end)) for t in np.linspace(0, 1, 40)]
    for k in range(0, 38, 3):
        pen2.line(way[k:k + 3], fill=ink, width=5)
    pen2.ellipse((end[0] - 9, end[1] - 9, end[0] + 9, end[1] + 9), fill=ink)
    face = font(30, 'segoeprb')
    u = min(max(end[0] - pen2.textlength(words, font=face) / 2, 20), SIZE[0] - 20 - pen2.textlength(words, font=face))
    v = min(max(end[1] + 8, 20), SIZE[1] - 70)
    pen2.text((u, v), words, font=face, fill=ink, stroke_width=3, stroke_fill=(232, 220, 188))
pen2.rectangle((home[0] - 12, home[1] - 12, home[0] + 12, home[1] + 12), fill=(196, 130, 20), outline=(40, 20, 0), width=4)
pen2.text((home[0] - 40, home[1] + 14), 'US', font=font(34, 'segoeprb'), fill=(60, 30, 0), stroke_width=3, stroke_fill=(232, 220, 188))
pen2.rectangle((24, 24, 392, 90), fill=(236, 228, 200), outline=(60, 40, 20), width=3)
pen2.text((42, 30), 'WHO FLEW WHERE', font=font(32, 'segoeprb'), fill=(60, 30, 10))
p.texture('ar_flew', grained(chart, 4).resize((1024, 1024)))


# ---- faces
def quad(m, points, texture, uvs, normal, light=(172, 122), solid=False):
    """A face with its own texture point at each corner."""
    table = {tuple(np.round(q, 4)): t for q, t in zip(np.asarray(points, float), uvs)}
    m.face(points, normal, texture, lambda q: np.array([table[tuple(np.round(x, 4))] for x in q]), light)
    if solid:
        m.collide(np.asarray(points, float), both=True)


def box(m, low, high, colour, light=(172, 122), solid=False, texture='ar_swatch', faces='xXyYzZ', rate=None):
    """A box. colour: a name of SWATCHES, or None with rate for a picture that repeats."""
    low, high = np.asarray(low, float), np.asarray(high, float)
    for name in faces:
        axis, end = 'xyz'.index(name.lower()), name.isupper()
        a, b = [i for i in range(3) if i != axis]
        corners = np.empty((4, 3))
        for n, (i, j) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
            corners[n, axis] = (high if end else low)[axis]
            corners[n, a], corners[n, b] = (low, high)[i][a], (low, high)[j][b]
        normal = np.zeros(3)
        normal[axis] = 1 if end else -1
        if rate:
            uvs = [(q[a] * rate, -q[b] * rate) for q in corners]
        else:
            u0, v0, u1, v1 = swatch(colour)
            uvs = [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]
        quad(m, corners, texture, uvs, normal, light)
    if solid:
        for axis in range(3):
            a, b = [i for i in range(3) if i != axis]
            for value in (low[axis], high[axis]):
                c = np.empty((4, 3))
                for n, (i, j) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
                    c[n, axis], c[n, a], c[n, b] = value, (low, high)[i][a], (low, high)[j][b]
                m.collide(c, both=True)


def block(m, low, high):
    """Only collision, a box that people cannot walk into."""
    scratch = Model(p)
    box(scratch, low, high, 'wood', solid=True)
    m.solid.add_faces(scratch.solid.v, scratch.solid.t, 4)


def prism(m, at, rings, colour, sides=10, light=(172, 122), top=None, axis=2, texture='ar_swatch', uv=None, bottom=False):
    """A round thing. rings: (radius, height) from the bottom up, along `axis` from `at`. uv: (u0, v0, u1, v1) in place of a swatch."""
    a, b = [i for i in range(3) if i != axis]
    u0, v0, u1, v1 = uv or swatch(colour)

    def point(r, h, k):
        q = np.array(at, float)
        angle = 2 * math.pi * k / sides
        q[a] += r * math.cos(angle)
        q[b] += r * math.sin(angle)
        q[axis] += h
        return q
    for (r0, h0), (r1, h1) in zip(rings, rings[1:]):
        for k in range(sides):
            corners = [point(r0, h0, k), point(r0, h0, k + 1), point(r1, h1, k + 1), point(r1, h1, k)]
            normal = np.zeros(3)
            angle = 2 * math.pi * (k + 0.5) / sides
            normal[a], normal[b] = math.cos(angle), math.sin(angle)
            span = (u1 - u0) / sides
            uvs = [(u0 + span * k, v1), (u0 + span * (k + 1), v1), (u0 + span * (k + 1), v0), (u0 + span * k, v0)]
            quad(m, corners, texture, uvs, normal, light)
    for (r, h), end, tint in ((rings[-1], 1, top or colour), (rings[0], -1, colour))[:2 if bottom else 1]:
        normal = np.zeros(3)
        normal[axis] = end
        c0, d0, c1, d1 = uv or swatch(tint)
        cap = [point(r, h, k) for k in range(sides)]
        quad(m, cap, 'ar_swatch', [((c0 + c1) / 2 + (c1 - c0) / 2 * math.cos(2 * math.pi * k / sides),
                                    (d0 + d1) / 2 + (d1 - d0) / 2 * math.sin(2 * math.pi * k / sides)) for k in range(sides)], normal, light)


def sheet(m, centre, normal, width, height, name, light=(200, 140), texture='ar_papers', turn=0.0):
    """One paper of PAPERS, or all of a texture, upright or lying (normal up, with its top towards +y turned by `turn`)."""
    n = np.asarray(normal, float)
    if abs(n[2]) > 0.5:
        up = np.array((-math.sin(turn), math.cos(turn), 0))
    else:
        up = np.array((0.0, 0.0, 1.0))
    right = np.cross(up, n)
    if abs(n[2]) <= 0.5 and turn:
        right, up = right * math.cos(turn) + up * math.sin(turn), up * math.cos(turn) - right * math.sin(turn)
    c = np.asarray(centre, float)
    corners = [c + right * width / 2 * i + up * height / 2 * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    if texture == 'ar_papers':
        x0, y0, x1, y1 = (q / 1024 for q in PAPERS[name])
    else:
        x0, y0, x1, y1 = 0, 0, 1, 1
    quad(m, corners, texture, [(x0, y1), (x1, y1), (x1, y0), (x0, y0)], n, light)


def wall(m, axis, at, span, facing, texture, holes=(), top=None, light=(158, 112), solid=True):
    """An upright wall with rectangular holes (from, to, z from, z to). top: a number, or a function of y for a sloped wall."""
    side = 1 - axis
    stops = sorted({*span} | {x for h in holes for x in h[:2] if span[0] < x < span[1]})
    for s0, s1 in zip(stops, stops[1:]):
        cuts = sorted((h[2], h[3]) for h in holes if h[0] < (s0 + s1) / 2 < h[1])
        high = [top(s) if callable(top) else top for s in (s0, s1)]
        z = F
        for low, up in cuts + [(None, None)]:
            ends = (high[0], high[1]) if low is None else (low, low)
            if max(ends) > z + 0.005:
                c = np.zeros((4, 3))
                c[:, axis] = at
                c[:, side] = [s0, s1, s1, s0]
                c[:, 2] = [z, z, ends[1], ends[0]]
                normal = np.zeros(3)
                normal[axis] = facing
                quad(m, c, texture, [(q[side] * 0.6, -q[2] * 0.6) for q in c], normal, light, solid)
            z = z if up is None else max(z, up)


def flat(m, x0, y0, x1, y1, z, texture, up, rate=0.55, light=(170, 120), step=2.0):
    for x in np.arange(x0, x1 - 1e-6, step):
        for y in np.arange(y0, y1 - 1e-6, step):
            c = [(x, y, z), (min(x + step, x1), y, z), (min(x + step, x1), min(y + step, y1), z), (x, min(y + step, y1), z)]
            quad(m, c, texture, [(q[0] * rate, q[1] * rate) for q in c], (0, 0, up), light)


# ---- the barn: a number of its own, a higher door opening, no collision where we build
cuts = [((FRONT_DOOR[0], -2.30, F), (FRONT_DOOR[1], -1.70, FRONT_TOP))]
parts = []
for q in building.parts:
    for low, high in cuts:
        q = cut.part(q, low, high)
    parts.append(q)
solid = building.collision
for low, high in cuts + [((FRONT_DOOR[0], -2.30, F + 0.05), (FRONT_DOOR[1], -1.70, FRONT_TOP))]:
    solid = cut.collision(solid, low, high)
ours = scene.Thing(building.name, building.archive, building.position, building.rows, parts, solid, building.number, building.quaternion)
p.model(ours, 'ar_honey_barn')
p.context[p.context.index(building)] = p.building = ours
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (building.number, ours.number, *building.position))
assets.models()[ours.number] = (ours.name, ours.archive) + tuple(assets.models()[building.number][2:])

# ---- the shell: linings, floors, the ceiling of the wing, the partition, rafters
def narrowed(hole, by=0.02):
    """Shrink a hole in our lining by `by` on each side, so that its sides do not flicker against the barn's own."""
    s0, s1, z0, z1 = hole
    return s0 + by, s1 - by, z0 + by if z0 > F + 0.1 else z0, z1 - by


shell = Model(p)
front_holes = [(FRONT_DOOR[0], FRONT_DOOR[1], F, FRONT_TOP), (INNER[0], INNER[1], F, DOOR_TOP)]
wall(shell, 1, FY, (WX, PX), 1, 'ar_white', front_holes[:1], roof(FY))
wall(shell, 1, FY, (PX1, EX), 1, 'ar_pine', front_holes[1:], roof(FY))
wall(shell, 1, BY, (WX, PX), -1, 'ar_white', [narrowed(PORCH_WINDOW)], roof(BY))
wall(shell, 1, BY, (PX1, EX), -1, 'ar_pine', (), roof(BY))
wall(shell, 0, WX, (FY, BY), 1, 'ar_white', [narrowed(BARN_DOORS)], roof)
wall(shell, 0, EX, (FY, BY), -1, 'ar_pine', (), roof)
wall(shell, 0, PX, (FY, BY), -1, 'ar_white', [(*PARTITION_DOOR, F, DOOR_TOP)], roof)
wall(shell, 0, PX1, (FY, BY), 1, 'ar_pine', [(*PARTITION_DOOR, F, DOOR_TOP)], roof)
wall(shell, 0, WW, (WF, WB), 1, 'ar_pine', [narrowed(SIDE_DOOR)], WING_CEILING)
wall(shell, 0, WE, (WF, WB), -1, 'ar_pine', (), WING_CEILING)
wall(shell, 1, WF, (WW, WE), 1, 'ar_pine', [narrowed(JAR_WINDOW)], WING_CEILING)
wall(shell, 1, WB, (WW, WE), -1, 'ar_pine', [(*INNER, F, DOOR_TOP)], WING_CEILING)


def reveals(axis, at, to, hole, texture='ar_white'):
    """The sides of a hole (from, to, z from, z to), between our lining at `at` and the barn's own face at `to`, along `axis`."""
    side = 1 - axis
    s0, s1, z0, z1 = hole
    a, b = sorted((at, to))
    point = lambda d, s, z: (d, s, z) if axis == 0 else (s, d, z)
    for s, f in ((s0, 1), (s1, -1)):
        normal = (0, f, 0) if axis == 0 else (f, 0, 0)
        quad(shell, [point(a, s, z0), point(b, s, z0), point(b, s, z1), point(a, s, z1)], texture,
             [(0, 0), (0.1, 0), (0.1, 1), (0, 1)], normal, (130, 95), solid=True)
    for z, f in ((z0, 1), (z1, -1)):
        if z > F + 0.01:
            quad(shell, [point(a, s0, z), point(b, s0, z), point(b, s1, z), point(a, s1, z)], texture,
                 [(0, 0), (0.1, 0), (0.1, 1), (0, 1)], (0, 0, f), (130, 95))


# Each barn wall is two faces with nothing between them, so we line the sides of each hole through the whole thickness.
reveals(1, BY, 2.83, narrowed(PORCH_WINDOW))
# The barn wall is open from our window on to x = 3.5. Board up that part, so that nobody can see in from the porch.
quad(shell, [(PORCH_WINDOW[1], 2.78, -0.90), (3.6, 2.78, -0.90), (3.6, 2.78, 0.30), (PORCH_WINDOW[1], 2.78, 0.30)],
     'ar_barn', [(0, 1), (2.4, 1), (2.4, 0), (0, 0)], (0, 1, 0), (62, 52), solid=True)
reveals(1, WF, -5.97, narrowed(JAR_WINDOW), 'ar_pine')
reveals(0, WX, -6.42, narrowed(BARN_DOORS))
reveals(0, WW, 2.02, narrowed(SIDE_DOOR), 'ar_pine')
# The right post of the barn's opening leans. Stand a straight post inside the wall, or one sees past the post into the room.
box(shell, (-6.40, -1.66, F), (-6.17, -1.39, BARN_DOORS[3]), None, (130, 90), True, 'ar_barn', 'xy', 0.5)
reveals(0, PX, PX1, (*PARTITION_DOOR, F, DOOR_TOP), 'ar_pine')
# The front door and the inner door stand in openings of 1.50 m, so we narrow those with boards.
for (s0, s1), top in ((FRONT_DOOR, FRONT_TOP),):
    for x0, x1 in ((-3.785, s0), (s1, -2.275)):  # barn boards towards the road, pale ones towards the room
        box(shell, (x0, -2.165, F), (x1, -1.805, -0.07), None, (105, 80), True, 'ar_barn', 'y', 0.5)
        box(shell, (x0, -2.165, F), (x1, -1.805, -0.07), None, (130, 95), True, 'ar_white', 'xXY', 0.5)
    reveals(1, -2.17, -1.80, (s0, s1, -0.07, top))
for x0, x1 in ((3.765, INNER[0]), (INNER[1], 5.275)):
    box(shell, (x0, WB, F), (x1, FY, 0.27), None, (150, 108), True, 'ar_pine', 'xXyY', 0.7)
box(shell, (INNER[0], WB + 0.004, DOOR_TOP), (INNER[1], FY - 0.004, 0.275), None, (150, 108), False, 'ar_pine', 'yYz', 0.7)

flat(shell, -6.42, FY, PX, BY, FLOOR, 'ar_floor', 1)
flat(shell, PX1, FY, EX, BY, FLOOR, 'ar_floor', 1)
flat(shell, PX, FY, PX1, BY, FLOOR, 'ar_floor', 1)
flat(shell, WW, WF, WE, WB, FLOOR, 'ar_floor', 1)
for x0, y0, x1, y1 in ((*(FRONT_DOOR[:1]), -2.17, FRONT_DOOR[1], FY), (INNER[0], WB, INNER[1], FY), (2.03, SIDE_DOOR[0], WW, SIDE_DOOR[1])):
    flat(shell, x0, y0, x1, y1, FLOOR - 0.006, 'ar_floor', 1)
flat(shell, WW, WF, WE, WB, WING_CEILING, 'ar_pine', -1, light=(140, 100))


def beam(x, y0, y1, drop=0.14, width=0.09):
    """A rafter under the roof, along y."""
    z0, z1 = roof(y0), roof(y1)
    for dx, n in ((-width / 2, -1), (width / 2, 1)):
        c = [(x + dx, y0, z0 - drop), (x + dx, y1, z1 - drop), (x + dx, y1, z1), (x + dx, y0, z0)]
        quad(shell, c, 'ar_swatch', [swatch('dark')[:2], swatch('dark')[2:], (swatch('dark')[2], swatch('dark')[1]), swatch('dark')[:2]], (n, 0, 0))
    c = [(x - width / 2, y0, z0 - drop), (x + width / 2, y0, z0 - drop), (x + width / 2, y1, z1 - drop), (x - width / 2, y1, z1 - drop)]
    u0, v0, u1, v1 = swatch('dark')
    quad(shell, c, 'ar_swatch', [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], (0, 0, -1))


for x in (-4.9, -2.3, 0.3, 3.3, 5.3):
    beam(x, FY, BY)


def lamp(m, x, y, z, ceiling):
    """A tin shade on a cord, with a bright bulb under it."""
    box(m, (x - 0.008, y - 0.008, z + 0.14), (x + 0.008, y + 0.008, ceiling), 'black', faces='xXyY')
    prism(m, (x, y, z), ((0.19, 0), (0.06, 0.14)), 'green', 8, (180, 150), bottom=True)
    prism(m, (x, y, z - 0.035), ((0.035, 0), (0.05, 0.035)), 'cream', 8, (255, 255), bottom=True)


lamp(shell, -3.6, 0.3, 0.30, roof(0.3))
lamp(shell, -0.6, 0.3, 0.30, roof(0.3))
lamp(shell, 4.3, 0.2, 0.30, roof(0.2))
lamp(shell, 4.5, -3.9, 0.02, WING_CEILING)
shell.make('ar_honey_shell')

# ---- windows: a frame with mullions and a pane
glazing = Model(p)


def window(win, y, inner, mullions):
    x0, x1, z0, z1 = win
    for x in [x0 + 0.025] + [x0 + (x1 - x0) * k / mullions for k in range(1, mullions)] + [x1 - 0.025]:
        box(glazing, (x - 0.022, y - 0.035, z0), (x + 0.022, y + 0.035, z1), 'dark', faces='xXyY')
    for z, down, up in ((z0, 0.0, 0.05), (z1, 0.05, 0.0)):
        box(glazing, (x0, y - 0.035, z - down), (x1, y + 0.035, z + up), 'dark', faces='yYzZ')


for win, y, mullions in ((PORCH_WINDOW, 2.66, 4), (JAR_WINDOW, -5.87, 3)):
    window(win, y, 0, mullions)
    x0, x1, z0, z1 = win
    for side in (-1, 1):
        quad(glazing, [(x0, y + side * 0.002, z0), (x1, y + side * 0.002, z0), (x1, y + side * 0.002, z1), (x0, y + side * 0.002, z1)],
             GLASS, [(0, 0), (1, 0), (1, 1), (0, 1)], (0, side, 0), (200, 140))
    glazing.collide(np.array([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]), both=True)
glazing.make('ar_honey_glass')

# ---- the work room
work = Model(p)
T = FLOOR

# The honey drum: a tin barrel on three legs, open at the top, with the frame basket, a crank and a tap over a pail.
DX, DY = -3.9, 0.65
for k in range(3):
    a = 2 * math.pi * k / 3 + 0.4
    x, y = DX + 0.36 * math.cos(a), DY + 0.36 * math.sin(a)
    box(work, (x - 0.035, y - 0.035, T), (x + 0.035, y + 0.035, T + 0.36), 'iron')
def band(r0, z0, r1, z1, colour, inward, light, sides=14):
    """One ring of faces of the drum, seen from outside or, with inward, from inside."""
    u0, v0, u1, v1 = swatch(colour)
    for k in range(sides):
        a0, a1 = 2 * math.pi * k / sides, 2 * math.pi * (k + 1) / sides
        points = [(DX + radius * math.cos(a), DY + radius * math.sin(a), z)
                  for radius, a, z in ((r0, a0, z0), (r0, a1, z0), (r1, a1, z1), (r1, a0, z1))]
        out = np.array((math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0.0))
        normal = (0, 0, 1) if z0 == z1 else -out if inward else out
        quad(work, points, 'ar_swatch', [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], normal, light)


band(0.40, T + 0.34, 0.45, T + 0.39, 'steel', False, (185, 130))  # the drum is open at the top
band(0.45, T + 0.39, 0.45, T + 1.00, 'steel', False, (185, 130))
band(0.45, T + 1.00, 0.43, T + 1.00, 'steel', False, (210, 150))  # the rim
band(0.43, T + 0.50, 0.43, T + 1.00, 'steel', True, (140, 100))
band(0.43, T + 0.50, 0.001, T + 0.50, 'iron', True, (150, 105))  # the floor inside
for z in (0.42, 0.95):
    prism(work, (DX, DY, T + z), ((0.466, 0), (0.466, 0.04)), 'iron', 14, (210, 140), top='iron') if z < 0.5 else None
for k in range(4):  # the frames hang in the basket, below the rim
    a = math.pi / 2 * k + 0.3
    x, y = DX + 0.24 * math.cos(a), DY + 0.24 * math.sin(a)
    box(work, (x - 0.14, y - 0.015, T + 0.93), (x + 0.14, y + 0.015, T + 0.96), 'wood')
    for dy, n in ((-0.013, -1), (0.013, 1)):
        quad(work, [(x - 0.12, y + dy, T + 0.60), (x + 0.12, y + dy, T + 0.60), (x + 0.12, y + dy, T + 0.93), (x - 0.12, y + dy, T + 0.93)],
             'ar_comb', [(0, 1), (1, 1), (1, 0.1), (0, 0.1)], (0, n, 0), (200, 140))
for low, high in (((-0.40, -0.012), (0.40, 0.012)), ((-0.012, -0.40), (0.012, 0.40))):  # the arms of the basket
    box(work, (DX + low[0], DY + low[1], T + 0.56), (DX + high[0], DY + high[1], T + 0.59), 'iron')
box(work, (DX - 0.47, DY - 0.03, T + 1.22), (DX + 0.47, DY + 0.03, T + 1.25), 'iron')  # the bar over the drum
box(work, (DX - 0.015, DY - 0.015, T + 0.50), (DX + 0.015, DY + 0.015, T + 1.34), 'iron')
box(work, (DX - 0.015, DY - 0.015, T + 1.31), (DX + 0.27, DY + 0.015, T + 1.34), 'iron')  # the crank
box(work, (DX + 0.24, DY - 0.022, T + 1.34), (DX + 0.285, DY + 0.022, T + 1.46), 'wood')
box(work, (DX - 0.03, DY - 0.53, T + 0.40), (DX + 0.03, DY - 0.44, T + 0.45), 'red')  # the tap
prism(work, (DX, DY - 0.55, T), ((0.11, 0), (0.14, 0.22)), 'steel', 10, (190, 132), top='amber')
for x in (-0.47, 0.44):  # the posts of the bar
    box(work, (DX + x, DY - 0.025, T + 0.9), (DX + x + 0.03, DY + 0.025, T + 1.22), 'iron')
block(work, (DX - 0.47, DY - 0.66, T), (DX + 0.47, DY + 0.47, T + 1.15))

# the uncapping table under the porch window: a tray, two frames, the long knife, a cloth
TY = 1.72
box(work, (-2.55, TY, T + 0.78), (-0.75, 2.32, T + 0.84), 'wood', solid=True)
for x in (-2.5, -0.86):
    for y in (TY + 0.04, 2.21):
        box(work, (x, y, T), (x + 0.07, y + 0.07, T + 0.78), 'dark')
box(work, (-2.4, TY + 0.1, T + 0.84), (-1.55, TY + 0.52, T + 0.875), 'steel')
box(work, (-2.36, TY + 0.14, T + 0.875), (-1.59, TY + 0.48, T + 0.882), 'amber', (200, 140))


def frame(m, x, y, z, flat_=True):
    """A frame of comb, lying on a table (x, y its corner) or hanging in a rack (x its middle)."""
    if flat_:
        box(m, (x, y, z), (x + 0.44, y + 0.28, z + 0.025), 'wood', faces='xXyY')
        quad(m, [(x, y, z + 0.026), (x + 0.44, y, z + 0.026), (x + 0.44, y + 0.28, z + 0.026), (x, y + 0.28, z + 0.026)], 'ar_comb',
             [(0, 1), (1, 1), (1, 0.4), (0, 0.4)], (0, 0, 1))
    else:  # across the rack, so that one sees the comb of the first and the edges of the others
        box(m, (x - 0.018, y - 0.02, z + 0.24), (x + 0.018, y + 0.44, z + 0.265), 'wood')
        for dx, n in ((-0.012, -1), (0.012, 1)):
            quad(m, [(x + dx, y, z), (x + dx, y + 0.40, z), (x + dx, y + 0.40, z + 0.24), (x + dx, y, z + 0.24)], 'ar_comb',
                 [(0, 1), (1, 1), (1, 0.35), (0, 0.35)], (n, 0, 0), (185, 130))
        box(m, (x - 0.012, y, z), (x + 0.012, y + 0.40, z + 0.24), 'wood', faces='yY')
        box(m, (x - 0.015, y, z - 0.018), (x + 0.015, y + 0.40, z), 'wood')


frame(work, -2.2, TY + 0.18, T + 0.882)
frame(work, -1.45, TY + 0.12, T + 0.84)
frame(work, -1.42, TY + 0.14, T + 0.87)
box(work, (-2.2, TY + 0.02, T + 0.84), (-1.9, TY + 0.06, T + 0.85), 'steel')  # the knife
box(work, (-1.9, TY + 0.015, T + 0.84), (-1.76, TY + 0.065, T + 0.875), 'dark')
prism(work, (-0.92, TY + 0.3, T + 0.84), ((0.08, 0), (0.09, 0.16)), 'cream', 8, top='wax')

# the rack with frames along the porch wall: two levels
for x in (-5.95, -4.45):
    for y in (1.84, 2.30):
        box(work, (x - 0.03, y, T), (x + 0.03, y + 0.06, T + 1.55), 'dark')
for z in (0.62, 1.22):
    for y in (1.86, 2.31):
        box(work, (-5.98, y, T + z), (-4.42, y + 0.035, T + z + 0.04), 'wood')
    for k in range(9):
        frame(work, -5.82 + k * 0.158 + (0.03 if z > 1 else 0), 1.89, T + z - 0.25, False)
block(work, (-6.0, 1.82, T), (-4.4, 2.38, T + 1.55))


def super_box(m, x, y, z, colour):
    """One box of a hive, 0.5 x 0.42 x 0.24, with a hand hold on two sides."""
    box(m, (x, y, z), (x + 0.5, y + 0.42, z + 0.235), colour)
    for yy in (y - 0.004, y + 0.42):
        box(m, (x + 0.18, yy, z + 0.14), (x + 0.32, yy + 0.004, z + 0.18), 'black', faces='yY')


# supers by the barn doors, and a two wheel hand cart with one on it
for k, colour in enumerate(('white', 'wood', 'blue')):
    super_box(work, -6.05, -1.74 + 0.01 * k, T + 0.24 * k, colour)
for k, colour in enumerate(('yellow', 'wood')):
    super_box(work, -5.45, -1.73, T + 0.24 * k, colour)
block(work, (-6.08, -1.76, T), (-4.92, -1.28, T + 0.75))
for x in (-6.0, -5.62):  # the hand cart, leaning at the end of the rack
    box(work, (x, 1.50, T), (x + 0.04, 1.58, T + 1.15), 'red')
box(work, (-6.0, 1.50, T + 1.08), (-5.58, 1.58, T + 1.13), 'red')
box(work, (-6.02, 1.34, T), (-5.56, 1.52, T + 0.03), 'iron')
for x in (-6.07, -5.56):
    prism(work, (x, 1.62, T + 0.13), ((0.13, 0), (0.13, 0.05)), 'black', 10, axis=0, top='iron', bottom=True)

# the candle bench: a pot of wax on a ring, two rows of tin moulds, candles that are done, and wicks hanging to dry
box(work, (0.55, 1.76, T + 0.82), (1.98, 2.34, T + 0.88), 'wood', solid=True)
for x in (0.6, 1.87):
    for y in (1.8, 2.24):
        box(work, (x, y, T), (x + 0.07, y + 0.07, T + 0.82), 'dark')
box(work, (0.6, 1.8, T + 0.28), (1.94, 2.3, T + 0.31), 'wood')
prism(work, (0.8, 2.06, T + 0.88), ((0.13, 0), (0.13, 0.05)), 'iron', 10)
prism(work, (0.8, 2.06, T + 0.93), ((0.15, 0), (0.16, 0.2)), 'steel', 12, (190, 132), top='wax')
box(work, (0.62, 2.05, T + 1.08), (0.66, 2.07, T + 1.10), 'iron')
for k in range(5):
    for y in (1.9, 2.04):
        x = 1.08 + 0.095 * k
        prism(work, (x, y, T + 0.90), ((0.028, 0), (0.033, 0.2)), 'steel', 7, (190, 132), top='wax')
        box(work, (x - 0.003, y - 0.003, T + 1.10), (x + 0.003, y + 0.003, T + 1.14), 'cream', faces='xXyY')
    box(work, (1.04 + 0.095 * k, 1.87, T + 0.88), (1.12 + 0.095 * k, 2.08, T + 0.905), 'dark')
for k in range(6):
    prism(work, (1.62 + 0.06 * (k % 3), 1.86 + 0.07 * (k // 3), T + 0.88), ((0.022, 0), (0.022, 0.17 - 0.012 * k)), 'wax', 6, (200, 150))
for k in range(5):  # crates below
    prism(work, (0.82 + 0.2 * k, 2.02, T + 0.31), ((0.075, 0), (0.075, 0.13)), 'wax', 8, (180, 126))
box(work, (0.7, 2.26, T + 1.82), (1.9, 2.30, T + 1.86), 'dark')  # the rod for dipped candles, on two arms
for x in (0.72, 1.84):
    box(work, (x, 2.26, T + 1.82), (x + 0.04, BY, T + 1.85), 'iron')
for k in range(8):
    x = 0.82 + 0.14 * k
    box(work, (x - 0.004, 2.276, T + 1.66), (x + 0.004, 2.284, T + 1.82), 'cream', faces='xXyY')
    prism(work, (x, 2.28, T + 1.42 + 0.015 * (k % 3)), ((0.02, 0), (0.024, 0.1), (0.008, 0.25 - 0.015 * (k % 3))), 'wax', 6, (205, 150))
sheet(work, (0.14, BY - 0.006, T + 1.08), (0, -1, 0), 0.52, 0.145, 'moult', turn=0.04)

# ---- the glass hive in the front wall, and the list of what the bees were told
HX0, HX1, HZ0, HZ1 = -1.45, -0.35, T + 0.95, T + 1.85
box(work, (HX0 - 0.07, FY, HZ0 - 0.07), (HX1 + 0.07, FY + 0.17, HZ0), 'dark')
box(work, (HX0 - 0.07, FY, HZ1), (HX1 + 0.07, FY + 0.17, HZ1 + 0.07), 'dark')
for x in (HX0 - 0.07, HX1):
    box(work, (x, FY, HZ0), (x + 0.07, FY + 0.17, HZ1), 'dark')
quad(work, [(HX0, FY + 0.02, HZ0), (HX1, FY + 0.02, HZ0), (HX1, FY + 0.02, HZ1), (HX0, FY + 0.02, HZ1)], 'ar_comb',
     [(2, 1.7), (0, 1.7), (0, 0), (2, 0)], (0, 1, 0), (190, 140))
for x in (HX0, (HX0 + HX1) / 2 - 0.015, HX1 - 0.03):  # the wooden frames of the two combs
    box(work, (x, FY + 0.02, HZ0), (x + 0.03, FY + 0.05, HZ1), 'wood', faces='xXY')
box(work, (HX0, FY + 0.02, HZ1 - 0.05), (HX1, FY + 0.05, HZ1 - 0.02), 'wood', faces='zZY')
box(work, ((HX0 + HX1) / 2 - 0.05, FY + 0.02, HZ0 - 0.02), ((HX0 + HX1) / 2 + 0.05, FY + 0.11, HZ0 + 0.01), 'steel')  # the way out
box(work, ((HX0 + HX1) / 2 - 0.04, FY, HZ0 - 0.28), ((HX0 + HX1) / 2 + 0.04, FY + 0.06, HZ0 - 0.07), 'wood')  # its wooden tube
block(work, (HX0 - 0.07, FY, HZ0 - 0.07), (HX1 + 0.07, FY + 0.17, HZ1 + 0.07))
box(work, (-0.02, FY, T + 1.02), (0.52, FY + 0.012, T + 1.64), 'dark', faces='xXYzZ')
sheet(work, (0.25, FY + 0.015, T + 1.33), (0, 1, 0), 0.50, 0.56, 'told')
box(work, (0.24, FY + 0.015, T + 1.605), (0.26, FY + 0.03, T + 1.625), 'red')


def suit(m, x, low, colour):
    """A bee suit on its hook, flat against the front wall: the body and legs, two sleeves, and the hat with its black veil."""
    y = FY + 0.09
    box(m, (x - 0.19, FY + 0.04, T + 0.95), (x + 0.19, y + 0.02, T + 1.52), colour)
    for s in (-1, 1):
        box(m, (x + s * 0.11 - 0.075, FY + 0.045, low), (x + s * 0.11 + 0.075, y, T + 0.95), colour)
        corners = [(x + s * 0.19, y + 0.03, T + 1.50), (x + s * 0.29, y + 0.03, T + 0.92), (x + s * 0.20, y + 0.03, T + 0.89),
                   (x + s * 0.11, y + 0.03, T + 1.44)]
        u0, v0, u1, v1 = swatch(colour)
        quad(m, corners, 'ar_swatch', [(u0, v0), (u0, v1), (u1, v1), (u1, v0)], (0, 1, 0), (185, 130))
    box(m, (x - 0.006, y + 0.02, T + 0.95), (x + 0.006, y + 0.024, T + 1.5), 'iron', faces='Y')
    box(m, (x - 0.19, y + 0.02, T + 1.05), (x + 0.19, y + 0.026, T + 1.09), 'leather', faces='Y')
    prism(m, (x, FY + 0.17, T + 1.54), ((0.10, 0), (0.11, 0.17)), 'cloth', 8, (120, 90), bottom=True)  # the veil
    prism(m, (x, FY + 0.17, T + 1.71), ((0.17, 0), (0.17, 0.015), (0.095, 0.02), (0.08, 0.11)), 'straw', 10, bottom=True)
    box(m, (x - 0.01, FY, T + 1.80), (x + 0.01, FY + 0.09, T + 1.83), 'iron')


suit(work, 0.90, T + 0.35, 'white')
suit(work, 1.62, T + 0.42, 'cream')
box(work, (0.6, FY, T + 1.90), (1.95, FY + 0.03, T + 1.98), 'wood', faces='xXYzZ')
box(work, (0.7, FY + 0.02, T), (0.86, FY + 0.30, T + 0.09), 'black')  # boots
box(work, (0.95, FY + 0.02, T), (1.11, FY + 0.30, T + 0.09), 'black')
for x in (0.705, 0.955):
    box(work, (x, FY + 0.02, T + 0.09), (x + 0.15, FY + 0.15, T + 0.36), 'black')


def smoker(m, x, y, z):
    """A tin can with a spout and a leather bellows."""
    prism(m, (x, y, z), ((0.065, 0), (0.065, 0.19), (0.03, 0.25)), 'steel', 10, (180, 126), top='iron')
    box(m, (x - 0.015, y - 0.015, z + 0.23), (x + 0.09, y + 0.015, z + 0.27), 'iron')
    box(m, (x - 0.15, y - 0.06, z + 0.01), (x - 0.11, y + 0.06, z + 0.18), 'wood')
    box(m, (x - 0.11, y - 0.05, z + 0.03), (x - 0.07, y + 0.05, z + 0.16), 'leather')


box(work, (-0.10, FY, T + 0.56), (0.55, FY + 0.22, T + 0.60), 'wood', solid=True)
smoker(work, 0.12, FY + 0.11, T + 0.60)
smoker(work, 0.42, FY + 0.11, T + 0.60)
block(work, (-0.10, FY, T), (0.55, FY + 0.24, T + 0.56))
block(work, (0.6, FY, T), (1.98, FY + 0.34, T + 0.45))
sheet(work, (PX - 0.006, -0.55, T + 1.45), (-1, 0, 0), 0.62, 0.32, 'year', turn=-0.03)
# a mat at the front door
quad(work, [(-3.55, -1.72, T + 0.008), (-2.55, -1.72, T + 0.008), (-2.55, -1.15, T + 0.008), (-3.55, -1.15, T + 0.008)], 'ar_swatch',
     [swatch('cloth')[:2], (swatch('cloth')[2], swatch('cloth')[1]), swatch('cloth')[2:], (swatch('cloth')[0], swatch('cloth')[3])], (0, 0, 1))
work.make('ar_honey_work')

# ---- the honey shop in the wing
shop = Model(p)


def jar(m, x, y, z, kind, r=0.062, h=0.15, light=(232, 190)):
    """A jar of the honey of one field, with a tin lid."""
    uv = (kind / 8 + 0.004, 0.03, (kind + 1) / 8 - 0.004, 0.97)
    prism(m, (x, y, z), ((r, 0), (r, h)), 'amber', 8, light, texture='ar_honey', uv=uv)
    prism(m, (x, y, z + h), ((r * 0.82, 0), (r * 0.82, 0.022)), 'steel', 8, (200, 150))


# The window: a sill board with one jar of each field, and above it a second board with the small jars.
x0, x1, z0, z1 = JAR_WINDOW
for z in (z0 - 0.035, z0 + 0.40):
    box(shop, (x0 - 0.05, WF - 0.04, z), (x1 + 0.05, WF + 0.17, z + 0.035), 'wood')
    block(shop, (x0 - 0.05, WF - 0.04, z), (x1 + 0.05, WF + 0.17, z + 0.035))
for i, (field, _) in enumerate(FIELDS):
    x = x0 + 0.19 + i * (x1 - x0 - 0.38) / 7
    jar(shop, x, WF + 0.05, z0, i, 0.085, 0.24)
    sheet(shop, (x, WF + 0.173, z0 - 0.055), (0, 1, 0), 0.30, 0.074, field)
    for dx in (-0.075, 0.075):
        jar(shop, x + dx, WF + 0.06, z0 + 0.435, i, 0.055, 0.12)
# under the window: crates, and more jars in one of them
for k, (x, w) in enumerate(((3.35, 0.6), (4.05, 0.55), (4.75, 0.5))):
    box(shop, (x, WF + 0.03, T), (x + w, WF + 0.45, T + 0.34), None, (125, 88), False, 'ar_floor', 'xXYZ', 1.4)
    for dx in (0.0, w - 0.04):
        box(shop, (x + dx, WF + 0.45, T), (x + dx + 0.04, WF + 0.465, T + 0.34), 'dark')
    box(shop, (x, WF + 0.45, T + 0.29), (x + w, WF + 0.46, T + 0.34), 'straw')
    block(shop, (x, WF + 0.03, T), (x + w, WF + 0.45, T + 0.34))
for k in range(3):
    jar(shop, 3.5 + 0.15 * k, WF + 0.25, T + 0.34, 2 + 2 * k, 0.06, 0.14, (200, 140))

# the shop table with the money box that nobody watches
box(shop, (5.45, -4.55, T + 0.72), (6.15, -3.15, T + 0.76), None, (190, 135), True, 'ar_pine', 'xXyYzZ', 1.2)
for x in (5.50, 6.03):
    for y in (-4.5, -3.27):
        box(shop, (x, y, T), (x + 0.07, y + 0.07, T + 0.72), 'dark')
block(shop, (5.45, -4.55, T), (6.15, -3.15, T + 0.76))
box(shop, (5.435, -4.55, T + 0.45), (5.448, -3.15, T + 0.765), 'red', (170, 120))  # a red cloth over the front
box(shop, (5.680, -3.98, T + 0.76), (5.920, -3.68, T + 0.88), 'green')  # the tin box for the money
box(shop, (5.760, -3.90, T + 0.880), (5.790, -3.76, T + 0.884), 'black', faces='Z')
box(shop, (5.675, -3.85, T + 0.80), (5.680, -3.81, T + 0.84), 'steel', faces='x')
sheet(shop, (5.560, -4.20, T + 0.90), (-1, 0, 0), 0.46, 0.22, 'money')
box(shop, (5.562, -4.43, T + 0.76), (5.572, -3.97, T + 1.015), 'cloth')
for row, count in enumerate((3, 2, 1)):  # a small pyramid of jars
    for i in range(count):
        jar(shop, 5.82, -3.50 + 0.13 * i + 0.065 * row, T + 0.76 + 0.175 * row, 3, 0.06, 0.15, (205, 150))
for k in range(4):
    prism(shop, (6.040, -4.42 + 0.075 * k, T + 0.76), ((0.028, 0), (0.028, 0.18 - 0.02 * k)), 'wax', 7, (200, 150))
box(shop, (5.880, -3.40, T + 0.76), (6.100, -3.22, T + 0.775), 'wood')
box(shop, (5.910, -3.37, T + 0.775), (6.070, -3.25, T + 0.81), 'amber', (210, 160))

# shelves on the east wall with candles and jars
for z in (1.25, 1.68):
    box(shop, (6.22, -5.3, T + z), (WE, -3.0, T + z + 0.035), 'wood')
    for y in (-5.2, -3.15):
        box(shop, (6.30, y, T + z - 0.14), (WE, y + 0.03, T + z), 'iron', faces='xyY')
for k in range(9):
    jar(shop, 6.35, -5.15 + 0.25 * k, T + 1.285, (k * 3) % 8, 0.065, 0.15, (195, 140))
for k in range(8):
    y = -5.12 + 0.28 * k
    for dy in (0.0, 0.055, 0.11):
        prism(shop, (6.35, y + dy, T + 1.715), ((0.022, 0), (0.022, 0.19 if k % 2 else 0.24)), 'wax', 6, (200, 150))
# by the inner door a barrel stool, and a broom in the corner
prism(shop, (2.62, -5.3, T), ((0.2, 0), (0.24, 0.3), (0.2, 0.62)), 'wood', 10, top='dark')
for z in (0.08, 0.5):
    prism(shop, (2.62, -5.3, T + z), ((0.232, 0), (0.232, 0.03)), 'iron', 10, top='dark')
block(shop, (2.4, -5.52, T), (2.86, -5.08, T + 0.62))
box(shop, (2.33, -2.20, T + 0.25), (2.36, -2.17, T + 1.45), 'wood')
box(shop, (2.28, -2.27, T), (2.42, -2.11, T + 0.26), 'straw')
quad(shop, [(2.3, -4.4, T + 0.008), (3.0, -4.4, T + 0.008), (3.0, -3.35, T + 0.008), (2.3, -3.35, T + 0.008)], 'ar_swatch',
     [swatch('cloth')[:2], (swatch('cloth')[2], swatch('cloth')[1]), swatch('cloth')[2:], (swatch('cloth')[0], swatch('cloth')[3])], (0, 0, 1))
for k in range(10):  # a striped rug in the middle, flat so that it narrows no way
    y = -4.45 + 0.11 * k
    u0, v0, u1, v1 = swatch(('red', 'straw', 'leather', 'cloth')[k % 4])
    quad(shop, [(3.3, y, T + 0.008), (4.8, y, T + 0.008), (4.8, y + 0.11, T + 0.008), (3.3, y + 0.11, T + 0.008)], 'ar_swatch',
         [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], (0, 0, 1), (150, 105))
shop.make('ar_honey_shop')

# ---- the keeper's room
room = Model(p)
# the bed, its head at the porch wall
BX0, BX1, BY0, BY1 = 5.22, 6.24, 0.20, 2.30
box(room, (BX0, BY0, T + 0.18), (BX1, BY1, T + 0.40), 'dark', solid=True)
for x in (BX0, BX1 - 0.09):
    for y in (BY0, BY1 - 0.09):
        box(room, (x, y, T), (x + 0.09, y + 0.09, T + 0.55), 'dark')
box(room, (BX0, BY1 - 0.06, T + 0.40), (BX1, BY1, T + 1.10), 'wood')
box(room, (BX0 + 0.03, BY0 + 0.04, T + 0.40), (BX1 - 0.03, BY1 - 0.07, T + 0.58), 'white', (185, 130))
quilt = Image.new('RGB', (128, 128))
draw = ImageDraw.Draw(quilt)
colours = ((176, 130, 44), (132, 60, 44), (214, 196, 150), (104, 124, 92))
for i in range(4):
    for j in range(4):
        draw.rectangle((i * 32, j * 32, i * 32 + 31, j * 32 + 31), fill=colours[(i * 3 + j) % 4], outline=(80, 56, 34), width=2)
p.texture('ar_quilt', grained(quilt, 8, 7), plain=True)
box(room, (BX0 - 0.012, BY0 + 0.02, T + 0.36), (BX1 + 0.012, BY1 - 0.55, T + 0.62), None, (180, 128), False, 'ar_quilt', 'xXyYZ', 1.5)
box(room, (BX0 + 0.18, BY1 - 0.45, T + 0.58), (BX1 - 0.18, BY1 - 0.10, T + 0.68), 'cream', (195, 138))
block(room, (BX0, BY0, T + 0.3), (BX1, BY1, T + 0.62))
# a stool as a night table, with a candle and a clock
box(room, (4.80, 1.93, T + 0.46), (5.18, 2.31, T + 0.50), 'wood', solid=True)
for x in (4.83, 5.12):
    for y in (1.96, 2.25):
        box(room, (x, y, T), (x + 0.035, y + 0.035, T + 0.46), 'dark')
prism(room, (4.90, 2.15, T + 0.50), ((0.05, 0), (0.05, 0.02)), 'steel', 8)
prism(room, (4.90, 2.15, T + 0.52), ((0.022, 0), (0.022, 0.14)), 'wax', 6, (200, 150))
prism(room, (5.08, 2.13, T + 0.565), ((0.065, -0.03), (0.065, 0.03)), 'red', 10, axis=1, top='cream', bottom=True)

# the desk with the letters, under a small shelf of books
box(room, (3.15, 1.80, T + 0.72), (4.55, 2.34, T + 0.76), 'wood', solid=True)
for x in (3.19, 4.44):
    for y in (1.83, 2.25):
        box(room, (x, y, T), (x + 0.07, y + 0.07, T + 0.72), 'dark')
box(room, (3.20, 1.85, T + 0.56), (3.55, 2.30, T + 0.72), 'wood')
box(room, (3.32, 1.838, T + 0.62), (3.43, 1.85, T + 0.65), 'iron')
block(room, (3.15, 1.80, T), (4.55, 2.34, T + 0.76))
sheet(room, (3.85, 2.00, T + 0.762), (0, 0, 1), 0.21, 0.28, 'letter', turn=0.15)
sheet(room, (3.55, 2.10, T + 0.764), (0, 0, 1), 0.21, 0.28, 'letter2', turn=-0.3)
for k in range(3):  # envelopes tied up
    box(room, (4.18 + 0.01 * k, 1.92, T + 0.76 + 0.012 * k), (4.40 + 0.01 * k, 2.06, T + 0.771 + 0.012 * k), 'cream', (200, 140))
box(room, (4.28, 1.915, T + 0.76), (4.305, 2.065, T + 0.797), 'red')
prism(room, (3.30, 2.20, T + 0.76), ((0.07, 0), (0.02, 0.03), (0.015, 0.28)), 'iron', 8)
prism(room, (3.30, 2.20, T + 1.02), ((0.12, 0), (0.07, 0.12)), 'green', 8, (185, 150))
prism(room, (4.22, 2.20, T + 0.76), ((0.042, 0), (0.042, 0.09)), 'blue', 8, top='dark')
sheet(room, (3.70, BY - 0.006, T + 1.32), (0, -1, 0), 0.25, 0.33, 'letter', turn=0.06)
sheet(room, (4.10, BY - 0.006, T + 1.27), (0, -1, 0), 0.25, 0.33, 'letter2', turn=-0.05)


for x, z in ((3.70, 1.47), (4.10, 1.42)):
    box(room, (x - 0.012, BY - 0.018, T + z), (x + 0.012, BY - 0.008, T + z + 0.022), 'red')


def books(m, x0, x1, y, z, depth, seed):
    """A row of books, spines to the room at y + depth."""
    rng = np.random.default_rng(seed)
    x = x0
    while x < x1 - 0.03:
        w, h = rng.uniform(0.028, 0.06), rng.uniform(0.19, 0.27)
        colour = ('red', 'green', 'leather', 'blue', 'cloth', 'dark', 'yellow')[rng.integers(7)]
        box(m, (x, y, z), (x + w - 0.004, y + depth, z + h), colour, faces='xXyYZ')
        box(m, (x + 0.004, y + depth, z + h * 0.7), (x + w - 0.008, y + depth + 0.002, z + h * 0.82), 'cream', faces='Y')
        x += w


# the bookcase at the front wall
for x in (5.24, 6.22):
    box(room, (x, FY, T), (x + 0.04, FY + 0.30, T + 1.55), 'dark')
for k, z in enumerate((0.06, 0.46, 0.86, 1.26)):
    box(room, (5.28, FY, T + z), (6.22, FY + 0.30, T + z + 0.03), 'wood')
    if k < 3:
        books(room, 5.30, 6.20 - 0.2 * k, FY + 0.04, T + z + 0.03, 0.21, 20 + k)
box(room, (5.24, FY, T + 1.55), (6.26, FY + 0.32, T + 1.58), 'dark')
prism(room, (5.94, FY + 0.16, T + 1.29), ((0.09, 0), (0.11, 0.1), (0.06, 0.2)), 'blue', 10, top='dark')
jar(room, 5.52, FY + 0.16, T + 1.58, 6, 0.06, 0.14, (190, 135))
block(room, (5.24, FY, T), (6.26, FY + 0.32, T + 1.58))

# the map on the partition, with its pins
box(room, (PX1, -1.60, T + 0.82), (PX1 + 0.02, 0.16, T + 2.32), 'dark', faces='XyYzZ')
sheet(room, (PX1 + 0.024, -0.72, T + 1.57), (1, 0, 0), 1.68, 1.42, None, (185, 130), 'ar_flew')

# a small iron stove with a kettle, its pipe to the roof
SX, SY = 5.93, -0.62
for dx in (-0.22, 0.17):
    for dy in (-0.2, 0.15):
        box(room, (SX + dx, SY + dy, T), (SX + dx + 0.05, SY + dy + 0.05, T + 0.14), 'black')
box(room, (SX - 0.25, SY - 0.23, T + 0.14), (SX + 0.25, SY + 0.23, T + 0.66), 'iron')
box(room, (SX - 0.29, SY - 0.27, T + 0.66), (SX + 0.29, SY + 0.27, T + 0.71), 'black')
box(room, (SX - 0.265, SY - 0.13, T + 0.26), (SX - 0.25, SY + 0.13, T + 0.52), 'black', faces='xyYzZ')
box(room, (SX - 0.27, SY - 0.06, T + 0.30), (SX - 0.265, SY + 0.06, T + 0.36), 'amber', (255, 255), faces='x')
prism(room, (SX + 0.1, SY, T + 0.71), ((0.07, 0), (0.07, roof(SY) - T - 0.71)), 'black', 8)
KX, KY, KZ = SX - 0.14, SY + 0.02, T + 0.71  # the kettle: a body with a closed lid, a knob, a spout and a handle
prism(room, (KX, KY, KZ), ((0.09, 0), (0.11, 0.03), (0.10, 0.12), (0.065, 0.14)), 'steel', 10)
prism(room, (KX, KY, KZ + 0.14), ((0.015, 0), (0.028, 0.035)), 'black', 8)
spout = [np.array((KX + dx, KY + dy, KZ + dz)) for dy, dz in ((-0.09, 0.03), (-0.20, 0.15)) for dx in (-0.018, 0.018)]
spout += [q + (0, 0, 0.028) for q in spout]
for corners, normal in (((0, 1, 3, 2), (0, -1, -1)), ((4, 5, 7, 6), (0, 1, 1)), ((0, 2, 6, 4), (-1, 0, 0)), ((1, 3, 7, 5), (1, 0, 0)),
                        ((2, 3, 7, 6), (0, -1, 1))):
    u0, v0, u1, v1 = swatch('steel')
    quad(room, [spout[i] for i in corners], 'ar_swatch', [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], normal)
for dy in (-0.085, 0.07):
    box(room, (KX - 0.012, KY + dy, KZ + 0.11), (KX + 0.012, KY + dy + 0.015, KZ + 0.23), 'black')
box(room, (KX - 0.015, KY - 0.085, KZ + 0.23), (KX + 0.015, KY + 0.085, KZ + 0.25), 'black')
block(room, (SX - 0.3, SY - 0.28, T), (SX + 0.3, SY + 0.28, T + 0.75))
for k in range(3):  # split wood beside it
    prism(room, (5.95, -0.12, T + 0.06 + 0.1 * (k == 2) + 0.0), ((0.06, -0.01 + 0.0), (0.06, 0.4)), 'wood', 7, axis=0, top='straw', bottom=True) if k == 0 else \
        prism(room, (5.95, -0.24 if k == 1 else -0.18, T + 0.06 if k == 1 else T + 0.16), ((0.055, 0), (0.055, 0.4)), 'wood', 7, axis=0, top='straw', bottom=True)
# the rug
quad(room, [(3.25, -0.9, T + 0.008), (4.95, -0.9, T + 0.008), (4.95, 0.95, T + 0.008), (3.25, 0.95, T + 0.008)], 'ar_quilt',
     [(0, 2), (2, 2), (2, 0), (0, 0)], (0, 0, 1), (130, 94))
room.make('ar_honey_room')

# the chairs of the game: the desk chair looks at +y, the rocking chair to the map
CHAIR, ROCKER = (3.85, 1.20), (3.92, -0.22)


def turned(degrees):
    a = math.radians(degrees)
    return np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]]) @ building.rows


def furniture(number, at, z, degrees):
    name, archive = assets.models()[number][:2]
    thing = scene.Thing(name, archive, p.world((*at, z))[0], turned(degrees), number=number)
    p.room.append(thing)
    return thing


furniture(1811, CHAIR, T + 0.63, -90)  # its front is at -x, and it looks at +y
furniture(2096, ROCKER, T, -100)  # its front is at -y, and it looks to the map at -x

# ---- the bees: four small groups that walk slowly round on the comb, behind the glass
rng = np.random.default_rng(92)


def bee(m, at, heading):
    """A bee on the comb (the plane x, z), with its head towards `heading`: the striped body, the dark head and two wings."""
    ax = np.array((math.cos(heading), 0, math.sin(heading)))
    across = np.array((-math.sin(heading), 0, math.cos(heading)))
    at = np.asarray(at, float)

    def solid_(centre, long, wide, high, texture, uv):
        ends = [centre + ax * long / 2, centre - ax * long / 2]
        ring = [centre + across * wide / 2, centre + (0, high, 0), centre - across * wide / 2]
        for end, s in zip(ends, (1, -1)):
            for a, b in zip(ring, ring[1:]):
                n = np.cross(a - end, b - end)
                if n @ ((a + b + end) / 3 - centre) < 0:
                    n = -n
                along = 0.5 + 0.5 * s
                quad(m, [end, a, b], texture, [(uv(along), 0.5), (uv(0.5), 0.1), (uv(0.5), 0.9)], n, (215, 170))
    solid_(at - ax * 0.008, 0.046, 0.024, 0.014, 'ar_bee', lambda t: t)
    u = swatch('black')[0]
    solid_(at + ax * 0.022, 0.015, 0.015, 0.011, 'ar_swatch', lambda t: u + 0.05 * t)
    for s in (-1, 1):
        root = at + (0, 0.016, 0)
        tip = root - ax * 0.025 + across * s * 0.021
        u0, v0, u1, v1 = swatch('cloth')
        quad(m, [root, tip + across * s * 0.003, tip - ax * 0.006 - across * s * 0.004], 'ar_swatch', [(u0, v0), (u1, v0), (u1, v1)],
             (0, 1, 0), (230, 180))


GROUPS = ((-1.20, HZ0 + 0.27, 0.19, 7), (-1.18, HZ0 + 0.65, 0.20, -5), (-0.62, HZ0 + 0.25, 0.18, -8), (-0.62, HZ0 + 0.62, 0.20, 6))
for k, (x, z, radius, speed) in enumerate(GROUPS):
    group = Model(p)
    for i in range(6):
        a = math.pi * i / 6 + rng.uniform(-0.15, 0.15)
        r = radius * rng.uniform(0.25, 1.0)
        for turn_ in (0.0, math.pi):  # pairs on opposite sides, so that the middle of each model is on its axis
            at = (r * math.cos(a + turn_), 0, r * math.sin(a + turn_))
            bee(group, at, a + turn_ + math.copysign(math.pi / 2, speed) + rng.uniform(-0.6, 0.6))
    thing = p.make([dff.merge(group.parts())], (x, FY + 0.028 + 0.004 * (k % 2), z), None, name='ar_honey_bees%d' % k)
    moving.turn(p, thing, 'y', speed)
pane = Model(p)
quad(pane, [(HX0, FY + 0.15, HZ0), (HX1, FY + 0.15, HZ0), (HX1, FY + 0.15, HZ1), (HX0, FY + 0.15, HZ1)], GLASS,
     [(0, 0), (1, 0), (1, 1), (0, 1)], (0, 1, 0), (200, 140))
pane.make('ar_honey_pane')

# ---- outside: the board by the shop door, the landing board of the glass hive, and the painted hives
sign = Model(p)
box(sign, (2.27, -6.005, -0.90), (3.12, -5.975, -0.45), 'dark')
sheet(sign, (2.695, -6.008, -0.675), (0, -1, 0), 0.81, 0.39, 'outside', (185, 120))
p.wall_sign(sign.parts(), (0, 0, 0), name='ar_honey_sign')
board = Model(p)
hx = (HX0 + HX1) / 2
box(board, (hx - 0.14, -2.30, HZ0 - 0.31), (hx + 0.14, -2.17, HZ0 - 0.28), 'wood')
box(board, (hx - 0.09, -2.178, HZ0 - 0.28), (hx + 0.09, -2.172, HZ0 - 0.25), 'black')
p.wall_sign(board.parts(), (0, 0, 0), name='ar_honey_board')

YARD = (-7.6, -5.6)  # the middle of the row of hives, in the yard between the barn and the road
HIVES = ((-1.65, 0.05, 'white', 3), (-0.55, -0.12, 'blue', 2), (0.55, 0.08, 'yellow', 3), (1.65, -0.05, 'green', 2))
def ground_at(x, y):
    """The height of the ground at a point of the building's frame."""
    return roadside.highest(*p.world((x, y, 0))[0][:2])[0] - building.position[2]


middle = ground_at(*YARD)
hive_parts, hive_solid = [], col.Collision('new', 0)
for dx, dy, colour, count in HIVES:
    hives = Model(p)
    foot = ground_at(YARD[0] + dx, YARD[1] + dy) - middle  # each hive stands at its own height on the slope
    for sx in (-0.2, 0.15):
        for sy in (-0.18, 0.13):
            box(hives, (dx + sx, dy + sy, -0.45), (dx + sx + 0.05, dy + sy + 0.05, 0.22), 'dark')
    box(hives, (dx - 0.29, dy - 0.27, 0.22), (dx + 0.29, dy + 0.25, 0.26), 'wood')
    for k in range(count):
        z = 0.26 + 0.245 * k
        box(hives, (dx - 0.25, dy - 0.21, z), (dx + 0.25, dy + 0.21, z + 0.235), colour if k != 1 else 'white', (195, 90))
    z = 0.26 + 0.245 * count
    box(hives, (dx - 0.29, dy - 0.26, z), (dx + 0.29, dy + 0.26, z + 0.06), 'steel', (200, 90))
    box(hives, (dx - 0.12, dy - 0.214, 0.29), (dx + 0.12, dy - 0.21, 0.315), 'black', faces='y')
    box(hives, (dx - 0.15, dy - 0.27, 0.265), (dx + 0.15, dy - 0.21, 0.285), 'wood')
    block(hives, (dx - 0.29, dy - 0.27, 0.0), (dx + 0.29, dy + 0.26, z + 0.06))
    for part in hives.parts():
        part.v[:, 2] += foot
        hive_parts.append(part)
    hive_solid.add_faces(hives.solid.v + (0, 0, foot), hives.solid.t, 4)
spot_ = p.world((*YARD, 0))[0]
yaw = math.degrees(math.atan2(building.rows[0, 1], building.rows[0, 0]))
p.roadside_sign([dff.merge(hive_parts)], float(spot_[0]), float(spot_[1]), yaw, hive_solid, name='ar_honey_hives')

# ---- the front wall towards the road: a board with a bee, a bench, hive boxes, a lantern and lavender in old tins
art = Image.new('RGB', (512, 512), (232, 224, 198))
pen = ImageDraw.Draw(art)
pen.rectangle((8, 8, 503, 247), outline=(96, 62, 38), width=10)
for x0, y0, x1, y1 in ((86, 30, 178, 118), (150, 24, 232, 112)):  # wings
    pen.ellipse((x0, y0, x1, y1), fill=(206, 224, 232), outline=(46, 36, 30), width=4)
pen.ellipse((60, 92, 230, 214), fill=(232, 172, 34), outline=(46, 36, 30), width=5)
for x in (112, 156):
    pen.rectangle((x, 97, x + 22, 209), fill=(46, 36, 30))
pen.ellipse((206, 108, 268, 176), fill=(46, 36, 30))
pen.line((252, 114, 276, 76), fill=(46, 36, 30), width=5)
pen.line((234, 110, 240, 66), fill=(46, 36, 30), width=5)
pen.polygon(((64, 142), (30, 154), (64, 166)), fill=(46, 36, 30))
pen.text((384, 128), 'HONEY', font=font(52), fill=(96, 62, 38), anchor='mm')
pen.rectangle((0, 256, 127, 383), fill=(146, 116, 186))  # the lavender
pen.rectangle((128, 256, 255, 383), fill=(255, 226, 140))  # the light of the lantern
p.texture('ar_front', grained(art, 5, 21), plain=True)
LILAC, GLOW = (0.02, 0.52, 0.22, 0.73), (0.27, 0.52, 0.47, 0.73)

front = Model(p)
box(front, (-5.86, -2.33, -0.18), (-4.04, -2.18, 0.72), 'dark', (150, 100))
quad(front, [(-5.80, -2.335, -0.13), (-4.10, -2.335, -0.13), (-4.10, -2.335, 0.67), (-5.80, -2.335, 0.67)], 'ar_front',
     [(0, 0.5), (1, 0.5), (1, 0), (0, 0)], (0, -1, 0), (195, 125))
for z, deep in ((0.42, 0.36), (0.66, 0.05), (0.84, 0.05)):  # the bench: its seat and two boards of the back
    y0 = -2.70 if deep > 0.1 else -2.37
    box(front, (-5.6, y0, F + z), (-4.3, y0 + deep, F + z + 0.06), 'wood')
for x in (-5.56, -4.40):
    box(front, (x, -2.68, F), (x + 0.06, -2.62, F + 0.42), 'dark')
    box(front, (x, -2.39, F), (x + 0.06, -2.33, F + 0.92), 'dark')
block(front, (-5.6, -2.70, F), (-4.3, -2.30, F + 0.9))
for x, colours in ((0.40, ('white', 'blue', 'white')), (0.98, ('yellow', 'white'))):  # empty hive boxes
    for k, colour in enumerate(colours):
        super_box(front, x, -2.75 + 0.01 * k, F + 0.24 * k, colour)
    block(front, (x, -2.75, F), (x + 0.5, -2.30, F + 0.24 * len(colours)))
box(front, (-2.12, -2.42, F + 1.98), (-2.08, -2.17, F + 2.01), 'iron')  # the lantern on its arm
box(front, (-2.11, -2.37, F + 1.94), (-2.09, -2.35, F + 1.98), 'iron')  # its hook
box(front, (-2.18, -2.44, F + 1.90), (-2.02, -2.28, F + 1.94), 'iron')
for corners, normal in (([(-2.16, -2.42), (-2.04, -2.42)], (0, -1, 0)), ([(-2.04, -2.42), (-2.04, -2.30)], (1, 0, 0)),
                        ([(-2.16, -2.30), (-2.16, -2.42)], (-1, 0, 0)), ([(-2.04, -2.30), (-2.16, -2.30)], (0, 1, 0))):
    (ax, ay), (bx, by) = corners
    quad(front, [(ax, ay, F + 1.66), (bx, by, F + 1.66), (bx, by, F + 1.90), (ax, ay, F + 1.90)], 'ar_front',
         [(GLOW[0], GLOW[3]), (GLOW[2], GLOW[3]), (GLOW[2], GLOW[1]), (GLOW[0], GLOW[1])], normal, (255, 240))
box(front, (-2.17, -2.43, F + 1.62), (-2.03, -2.29, F + 1.66), 'iron')
spread = np.random.default_rng(7)
for x, y, tin in ((-4.02, -2.45, 'red'), (-2.05, -2.45, 'steel'), (-6.0, -2.5, 'blue'), (1.76, -2.5, 'steel')):
    prism(front, (x, y, F), ((0.085, 0), (0.095, 0.2)), tin, 8, top='dark')
    for k in range(9):
        dx, dy = spread.uniform(-0.075, 0.075, 2)
        high = spread.uniform(0.36, 0.52)
        prism(front, (x + dx, y + dy, F), ((0.007, 0.19), (0.006, high)), 'green', 3)
        prism(front, (x + dx, y + dy, F), ((0.012, high - 0.03), (0.024, high + 0.02), (0.008, high + 0.11)), None, 4,
              texture='ar_front', uv=LILAC)
outer = front.make('ar_honey_front')
outer.outside, outer.group = True, visible.Group.ALWAYS

# ---- doors
front_door = p.door('barn', (FRONT_DOOR[0] - 0.03, -2.05, F + 0.005), 0)
study_door = p.door('dark', ((PX + PX1) / 2, PARTITION_DOOR[0] - 0.03, F + 0.005), 90)
shop_door = p.door('panel', (INNER[0] - 0.03, (WB + FY) / 2, F + 0.005), 0)

# ---- Open San Andreas
ANGLE = math.degrees(math.atan2(building.rows[0, 1], building.rows[0, 0]))


def turned_box(x0, y0, x1, y1, top):
    c = p.world(((x0 + x1) / 2, (y0 + y1) / 2, 0))[0]
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (c[0] - (x1 - x0) / 2, c[1] - (y1 - y0) / 2, building.position[2] + F - 0.2,
                                               c[0] + (x1 - x0) / 2, c[1] + (y1 - y0) / 2, building.position[2] + top)


p.ini = '''[Indoor.HoneyHouse]
Box=%s
Rotation=%.2f
Name=SVCUNT
Sky=12
Windows=1

[Indoor.HoneyHouseShop]
Box=%s
Rotation=%.2f
Name=SVCUNT
Sky=12
Windows=1
''' % (turned_box(-6.3, FY - 0.2, EX, BY, 1.4), ANGLE % 180, turned_box(WW - 0.1, WF, WE, FY, WING_CEILING + 0.2), ANGLE % 180)

# ---- the keeper and a visitor
h = life.Home(p)
for name, x, y in (('street', -3.0, -6.2), ('before the door', -3.03, -2.9), ('inside', -3.03, -1.05), ('middle', -1.6, -0.1),
                   ('at the drum', -2.7, 0.6), ('at the table', -1.65, 1.0), ('at the bench', 0.9, 0.9), ('at the glass', -0.9, -0.4),
                   ('at the study door', 1.35, 0.8), ('study', 3.15, 0.55), ('rug', 4.6, 0.45), ('at the rocker', 3.0, -0.25),
                   ('at the desk', 3.0, 1.25), ('at the bed', 4.85, 0.9),
                   ('yard', 0.6, -5.6), ('at the shop door', 1.2, -3.9), ('shop', 3.1, -3.9), ('at the window', 4.4, -4.6)):
    h.point(name, x, y, F)
h.link('street', 'before the door', 'inside', 'middle', 'at the drum')
h.link('middle', 'at the table')
h.link('middle', 'at the glass')
h.link('middle', 'at the bench', 'at the study door', 'study', 'rug')
h.link('study', 'at the rocker')
h.link('study', 'at the desk')
h.link('rug', 'at the bed')
h.link('street', 'yard', 'at the shop door', 'shop', 'at the window')
h.spot('drum', 'at the drum', (-3.15, 0.65), (-1, 0), 'stand', F)
h.spot('uncapping', 'at the table', (-1.65, 1.35), (0, 1), 'wash', F)
h.spot('candles', 'at the bench', (1.15, 1.40), (0, 1), 'stand', F)
h.spot('desk', 'at the desk', (3.0, 1.45), (0.8, 0.6), 'look', F)  # the keeper reads the letters standing beside the chair
h.spot('rocker', 'at the rocker', (ROCKER[0] - 0.03, ROCKER[1]), (-1, -0.17), 'sit', F, up=0.08)
h.spot('bed', 'at the bed', (5.73, 1.25), (-1, 0), 'sleep_right', F, up=-0.09)
h.spot('bees', 'at the glass', (-0.9, -1.0), (0, -1), 'look', F)
h.spot('jars', 'at the window', (4.5, -5.0), (0, -1), 'look', F)
h.spot('money', 'shop', (4.95, -3.85), (1, 0), 'stand', F)
h.away(-3.0, -19, F)
h.away(8.0, -18, F)
h.person(160, 'man', {6: 'uncapping', 9: 'drum', 12: 'desk', 14: 'candles', 17: 'uncapping', 19: 'rocker', 22: 'bed'})
h.person(157, 'woman', {10: 'bees', 11: 'jars', 12: 'money', 13: 'out', 15: 'jars', 16: 'bees', 18: 'out'})

# ---- what must work
p.street = p.world((-3.0, -9.0, F + 0.1))[0]
p.opening((FRONT_DOOR[0], -2.17, F), (FRONT_DOOR[1], FY, FRONT_TOP))
p.opening((2.02, SIDE_DOOR[0], F), (WW, SIDE_DOOR[1], SIDE_DOOR[3]), 0)
p.opening((-6.42, BARN_DOORS[0], F), (WX, BARN_DOORS[1], BARN_DOORS[3]), 0)
p.opening((PORCH_WINDOW[0], BY, PORCH_WINDOW[2]), (PORCH_WINDOW[1], 2.83, PORCH_WINDOW[3]))
p.opening((JAR_WINDOW[0], -5.97, JAR_WINDOW[2]), (JAR_WINDOW[1], WF, JAR_WINDOW[3]))
spot = lambda x, y: p.world((x, y, F + 0.2))[0]
p.goals = {'inside the front door': spot(-3.0, -1.0), 'at the drum': spot(-2.8, 0.6), 'by the barn doors': spot(-5.5, 0.3),
           'at the uncapping table': spot(-1.7, 1.1), 'at the candle bench': spot(1.0, 1.1), 'at the glass hive': spot(-0.9, -1.0),
           'at the map': spot(2.9, -0.7), 'at the desk': spot(3.85, 0.8), 'at the bed': spot(4.8, 0.9), 'at the bookcase': spot(5.6, -1.0),
           'in the shop': spot(3.2, -3.9), 'at the money box': spot(5.0, -3.8), 'at the jar window': spot(4.4, -4.8),
           'at the hives': p.world((-7.6, -7.0, F + 0.3))[0]}
eye = lambda x, y: p.world((x, y, F + 1.65))[0]
EYES = [eye(*q) for q in ((-3.0, -1.0), (-5.2, 0.4), (-2.2, 0.3), (0.3, 0.6), (-3.0, 1.2), (1.2, -0.6), (3.0, 0.8), (4.6, -1.0),
                          (4.6, 1.2), (3.0, -3.8), (4.6, -3.0), (4.4, -4.7))]


def shot(eye_at, target, fov=85, size=(1600, 1000), cut_at=None, textures=256):
    return scene.picture(p.things() + p.roadside, p.world(eye_at)[0], p.world(target)[0], size, fov,
                         cut=None if cut_at is None else building.position[2] + cut_at, swings=None, textures=textures)


VIEWS = {
    'road': ((-4.0, -14.0, 0.2), (-0.8, -2.0, -1.0), 70),
    'bee_board': ((-4.6, -5.4, -0.3), (-4.6, -2.2, -0.9), 70),
    'by_boxes': ((-0.3, -5.4, -0.3), (-0.3, -2.2, -1.2), 70),
    'rug': ((2.8, -2.5, -0.3), (4.4, -4.4, -2.0), 80),
    'side_out': ((-0.6, -3.9, -0.6), (2.6, -3.9, -1.2), 70),
    'side_in': ((4.6, -3.6, -0.5), (2.1, -3.9, -1.2), 75),
    'barn_in': ((-1.2, 0.3, -0.4), (-6.2, 0.35, -1.0), 80),
    'drum': ((-3.0, -0.35, -0.35), (-3.9, 0.65, -1.45), 60),
    'drum_far': ((-1.8, -0.4, -0.4), (-3.9, 0.65, -1.3), 55),
    'note': ((-0.2, 0.3, -0.5), (0.2, 2.35, -0.95), 65),
    'kettle': ((4.9, -0.2, -0.7), (5.8, -0.6, -1.3), 55),
    'ceiling': ((4.2, -2.8, -0.7), (2.5, -5.6, 0.35), 75),
    'ceiling_out': ((2.6, -8.0, -1.0), (3.6, -5.7, 0.1), 60),
    'barn_out': ((-11.0, -0.8, -0.2), (-6.2, 0.4, -1.0), 70),
    'back': ((-12.5, 5.5, 0.8), (-2.0, 0.0, -1.2), 65),
    'workroom': ((-5.9, -0.2, -0.3), (0.0, 0.3, -1.3), 90),
    'glass': ((-1.1, 0.7, -0.5), (-0.5, -1.8, -0.9), 80),
    'bench': ((-2.6, -0.9, -0.3), (0.4, 2.2, -1.2), 85),
    'westend': ((-0.2, -0.4, -0.35), (-5.6, 0.5, -1.4), 85),
    'keeper': ((2.6, 0.9, -0.35), (6.0, -0.2, -1.3), 95),
    'map': ((5.3, -0.2, -0.45), (2.2, -0.4, -0.75), 80),
    'desk': ((4.6, -0.8, -0.35), (3.1, 2.0, -1.3), 80),
    'shop': ((2.45, -2.5, -0.3), (5.6, -5.0, -1.3), 90),
    'table': ((3.6, -3.4, -0.5), (6.2, -3.9, -1.3), 75),
    'jars': ((4.5, -3.1, -0.6), (4.5, -5.8, -1.0), 70),
    'jarsout': ((4.5, -9.3, -0.35), (4.5, -5.8, -0.6), 45),
    'porch': ((-1.3, 6.3, -0.4), (-1.2, 2.4, -0.8), 75),
    'yard': ((-5.2, -9.6, -0.2), (-7.8, -5.4, -1.4), 65),
}
SEATS = {'seat_desk': CHAIR, 'seat_rocker': ROCKER, 'seat_bed': (5.73, 1.25)}


def plan():
    image = shot((0.2, -1.5, 17.0), (0.2, -1.49, F), 52, cut_at=F + 1.9)
    return image


if __name__ == '__main__':
    out = p.save() if False else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name)
    os.makedirs(os.path.join(out, 'tmp'), exist_ok=True)
    if 'views' in sys.argv:
        for name in [a for a in sys.argv[2:]] or VIEWS:
            if name in SEATS:
                x, y = SEATS[name]
                shot((x, y, F + 4.0), (x, y + 0.01, F), 40, (1000, 1000), cut_at=F + 1.7).save(os.path.join(out, 'tmp', name + '.png'))
            else:
                shot(*VIEWS[name]).save(os.path.join(out, 'tmp', name + '.png'))
    elif 'plan' in sys.argv:
        import swings
        scene.picture(p.things() + p.roadside, p.world((0.2, -1.6, 17.0))[0], p.world((0.2, -1.59, F))[0], (1600, 1000), 52,
                      cut=building.position[2] + F + 1.9, swings=p, textures=256, up=(building.rows[1][0], building.rows[1][1], 0)).save(
            os.path.join(out, 'plan.png'))
    elif 'progress' in sys.argv:
        image = Image.new('RGB', (1602, 1354))
        for i, name in enumerate(('road', 'workroom', 'glass', 'shop', 'keeper', 'jarsout')):
            image.paste(shot(*VIEWS[name][:3], size=(800, 450)), ((i % 2) * 802, (i // 2) * 452))
        image.save(os.path.join(out, 'progress.png'))
    else:
        problems = p.check(EYES) + checks.inside_out(p.building, p.original)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
        print(p.ini)
