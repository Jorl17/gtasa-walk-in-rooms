"""The white barn of Blueberry Acres (model sw_tempbarn01), the west one of the pair, as the house of an old railway engineer. His one
marble run fills it: it starts under the roof, goes along the walls of the loft, down the rail of the stair, round the kitchen, through the
cupboard, into the bedroom and back through a picture, round the lamp above the table, through a funnel, over a xylophone, past three bells
and through two gates, and ends in a zinc bucket beside his
armchair. Each of its six sections has its own colour and number. A chain with little buckets takes the marbles up again.

The barn of the game is 30 m long and open at both ends. We give the engineer the eastern 8 m, with a plank wall across the barn behind
him, a door and windows in the east gateway, and windows in the gaps that the barn already has. The loft floor was there before.
The same model stands on the map five times, so only this one gets our number.

All positions are (x, y, z) in the frame of the barn: x to the east, y to the north.

In a cup for eggs beside the bed lies one glass marble that never runs. The card says Agnes. The chart of the yearly times on the wall has
no time for 1987."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import checks
import cut
import dff
import flat
import life
import moving
import scene
import sets
import stairs
from place import Place

p = Place('MarbleRun', 'sw_tempbarn01', (-133.0, -93.7), 101080)
barn = p.building
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'MarbleRun')
W = lambda *q: p.world(q)[0]
rng = random.Random(11)

F = 0.03                              # the floor downstairs
LOFT = 3.53                           # the floor of the loft in the middle of the barn
X0, X1 = 6.62, 14.62                  # the faces of the west partition and of the east wall that the rooms see
XOUT = 14.985                         # the outer face of our walls in the east gateway, just inside the planks of the barn
YS, YN = -7.05, 7.05                  # the faces of the south and north walls downstairs
PART = -2.72                          # the wall between the bedroom (south of it) and the big room: its two faces
PART_N = -2.60
STEPS, TREAD, FOOT_Y = 20, 0.25, 4.6
TOP_Y = FOOT_Y - STEPS * TREAD        # -0.4
STAIR_X = (6.66, 7.74)
CHAIN = (13.8, -2.05)
TABLE = (10.9, 1.1)


def ceil_at(y):
    """The underside of the loft floor, as the barn has it."""
    return 3.09 if abs(y) <= 2.4 else 3.09 - (abs(y) - 2.4) * (3.09 - 2.44) / 4.7


def roof_at(y):
    """The underside of the roof over the loft."""
    a = abs(y)
    return 9.2 - a * (9.2 - 7.13) / 2.4 if a <= 2.4 else 3.53 + (5.75 - a) * (6.2 - 3.53) / 3.35


# ---------------------------------------------------------------------------------------------- textures
for name, source in (('mr_planks', 'sw_barnwood1'), ('mr_floor', 'sw_barnfloor1')):
    p.texture(name, like=(barn.archive, source))


def font(name, size):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def paper(size, ground=(226, 215, 186), seed=1):
    g = np.random.default_rng(seed)
    a = np.ones((size[1], size[0], 3)) * ground + g.normal(0, 5, (size[1], size[0], 1))
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


INK, RED = (38, 30, 24), (140, 38, 30)
TIMES = {1968: '1:05', 1969: '1:40', 1970: '2:10', 1971: '2:30', 1972: '3:15', 1973: '3:20', 1974: '4:00', 1975: '4:25',
         1976: '5:10', 1977: '5:30', 1978: '5:35', 1979: '6:20', 1980: '7:00', 1981: '7:15', 1982: '7:50', 1983: '8:20',
         1984: '8:45', 1985: '9:05', 1986: '9:40', 1987: '', 1988: '9:40', 1989: '10:15', 1990: '10:35', 1991: '11:10', 1992: '11:40'}
COLOURS = (('RED', (178, 42, 36)), ('BLUE', (44, 82, 160)), ('GREEN', (48, 128, 62)), ('AMBER', (214, 142, 28)),
           ('WHITE', (232, 232, 224)), ('BLACK', (30, 30, 34)))

# The run has six sections, each in its own colour. Every point is lower than the one before.
SECTIONS = [
    ((196, 42, 34), [                  # red: under the roof of the loft
        (13.95, -1.83, 6.54), (14.20, -1.74, 6.52), (14.33, -1.45, 6.49), (14.36, 0.0, 6.40), (14.34, 1.6, 6.30), (13.9, 2.1, 6.22), (12.2, 2.12, 6.06),
        (10.4, 2.05, 5.86), (9.45, 1.75, 5.68), (9.05, 1.0, 5.42), (9.0, 0.1, 5.05), (8.82, -0.5, 4.80), (8.35, -0.86, 4.64),
        (7.90, -0.70, 4.55), (7.72, -0.30, 4.47)]),
    ((244, 188, 20), [                 # yellow: down the rail of the stair
        (7.72, 1.0, 3.55), (7.72, 2.4, 2.56), (7.75, 3.6, 2.48)]),
    ((236, 106, 22), [                 # orange: round the kitchen and through the cupboard
        (7.95, 4.7, 2.44), (8.15, 6.2, 2.38), (8.8, 6.83, 2.36), (11.0, 6.83, 2.34), (13.4, 6.83, 2.32), (14.15, 6.55, 2.31),
        (14.36, 5.8, 2.30), (14.36, 4.0, 2.29), (14.36, 2.6, 2.28), (14.36, 1.7, 2.27), (14.36, 0.4, 2.26), (14.36, -1.3, 2.25),
        (14.1, -2.15, 2.24), (13.85, -2.66, 2.23)]),
    ((30, 104, 208), [                 # blue: round the bedroom
        (13.9, -3.15, 2.22), (14.34, -3.7, 2.21), (14.37, -5.0, 2.20), (14.35, -6.35, 2.19), (13.85, -6.82, 2.18), (10.8, -6.83, 2.165),
        (7.5, -6.82, 2.15), (6.98, -6.4, 2.145), (6.96, -5.0, 2.135), (6.98, -3.7, 2.125), (7.5, -3.2, 2.12), (9.6, -3.15, 2.11),
        (10.45, -3.05, 2.105), (10.6, -2.66, 2.10)]),
    ((28, 158, 72), [                  # green: back through the picture, round the lamp above the table
        (10.6, -2.0, 2.095), (10.5, -0.4, 2.085), (10.44, 0.6, 2.075), (10.42, 1.1, 2.067), (10.56, 1.44, 2.06), (10.9, 1.58, 2.054),
        (11.24, 1.44, 2.048), (11.40, 1.12, 2.042), (11.75, 0.99, 2.037), (13.0, 0.98, 2.024), (13.9, 0.9, 2.012), (14.32, 0.68, 2.0)]),
    ((150, 48, 168), [                 # purple: the last fall, along the window to the bucket
        (14.30, 0.56, 1.685), (14.32, 0.37, 1.665), (14.34, 0.18, 1.63), (14.35, -0.2, 1.52), (14.35, -0.55, 1.40), (14.36, -0.95, 1.18),
        (14.30, -1.45, 1.00), (14.08, -1.82, 0.78), (13.93, -2.02, 0.62)]),
]
RUN = [q for _, points in SECTIONS for q in points]
SECTION_OF = [n for n, (_, points) in enumerate(SECTIONS) for _ in points]


def smooth(points, step=0.29):
    """Return a line through the points without sharp corners, with a point about every `step` metres, and the section of each
    of its pieces. The line never climbs."""
    q = np.array(points, float)
    q = np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]])
    out, sections = [q[1]], []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1], q[i], q[i + 1], q[i + 2]
        n = max(1, int(round(np.linalg.norm(c - b) / step)))
        for k in range(1, n + 1):
            t = k / n
            point = 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
            point[2] = min(b[2] + (c[2] - b[2]) * t, out[-1][2] - 0.0005)
            out.append(point)
            sections.append(SECTION_OF[i])
    return np.array(out), sections


TRACK, PIECE_SECTION = smooth(RUN)
PIECES = np.linalg.norm(np.diff(TRACK, axis=0), axis=1)
METRES = [float(sum(d for d, m in zip(PIECES, PIECE_SECTION) if m == n)) for n in range(len(SECTIONS))]
SECONDS = [int(round(700 * m / sum(METRES))) for m in METRES]          # 700 seconds: the time of 1992 on the chart
SECONDS[-1] += 700 - sum(SECONDS)


def plan_sheet():
    """His own drawing of the run, from above."""
    im = paper((512, 384), (214, 220, 214), 4)
    d = ImageDraw.Draw(im)
    for x in range(0, 512, 24):
        d.line((x, 0, x, 384), fill=(186, 200, 206))
    for y in range(0, 384, 24):
        d.line((0, y, 512, y), fill=(186, 200, 206))
    at = lambda q: (40 + (q[0] - 6.6) * 52, 196 - q[1] * 22.5)
    for low, high in (((6.62, YS), (X1, YN)), ((6.62, PART), (X1, PART_N))):
        d.rectangle((*at((low[0], high[1])), *at((high[0], low[1]))), outline=(60, 70, 100), width=2)
    d.line([at(q) for q in TRACK], fill=(30, 40, 90), width=3)
    for i, q in enumerate(TRACK[::30]):
        x, y = at(q)
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(236, 232, 214), outline=RED, width=2)
        d.text((x, y), str(i + 1), font=font('arialbd', 12), fill=RED, anchor='mm')
    d.rectangle((250, 338, 500, 376), fill=(236, 232, 214), outline=INK)
    d.text((375, 357), 'THE RUN  -  sheet 14', font=font('segoepr', 22), fill=INK, anchor='mm')
    return im


def chart_sheet():
    im = paper((384, 512), (230, 222, 196), 2)
    d = ImageDraw.Draw(im)
    d.text((192, 30), 'ONE RUN, TOP TO BUCKET', font=font('arialbd', 23), fill=INK, anchor='mm')
    d.text((192, 58), 'timed every New Year', font=font('Inkfree', 24), fill=INK, anchor='mm')
    d.line((24, 76, 360, 76), fill=INK, width=2)
    for i, (year, time) in enumerate(sorted(TIMES.items())):
        x, y = 24 + (i // 13) * 180, 98 + (i % 13) * 31
        d.text((x, y), str(year), font=font('cour', 23), fill=INK, anchor='lm')
        if time:
            d.text((x + 150, y), time, font=font('Inkfree', 26), fill=RED if year == 1992 else (30, 40, 90), anchor='rm')
        else:
            d.line((x + 108, y, x + 150, y), fill=(30, 40, 90), width=2)
    d.ellipse((258, 422, 366, 456), outline=RED, width=3)
    d.text((192, 500), 'aim: a quarter of an hour', font=font('Inkfree', 23), fill=INK, anchor='mm')
    return im


def paper_sheet():
    """All that is written, on one texture: see CUTS."""
    sheet = paper((1024, 1024), (222, 212, 184), 3)
    sheet.paste(chart_sheet(), (0, 0))
    sheet.paste(plan_sheet(), (384, 0))
    d = ImageDraw.Draw(sheet)
    # the sign at the door
    d.rectangle((384, 384, 683, 511), fill=(222, 178, 34), outline=INK, width=6)
    d.text((534, 448), 'DUCK', font=font('arialbd', 92), fill=INK, anchor='mm')
    # the card under the egg cup
    d.rectangle((684, 384, 1023, 511), fill=(236, 230, 210), outline=(120, 100, 70), width=3)
    d.text((854, 424), 'AGNES', font=font('Inkfree', 56), fill=(30, 40, 90), anchor='mm')
    d.text((854, 478), 'she stays where she is', font=font('Inkfree', 30), fill=(30, 40, 90), anchor='mm')
    # labels of the drawers
    for i, (name, rgb) in enumerate(COLOURS):
        x, y = 384 + (i % 3) * 200, 520 + (i // 3) * 68
        d.rectangle((x, y, x + 190, y + 60), fill=(236, 230, 210), outline=INK, width=3)
        d.ellipse((x + 12, y + 15, x + 42, y + 45), fill=rgb, outline=INK, width=2)
        d.text((x + 115, y + 30), name, font=font('courbd', 34), fill=INK, anchor='mm')
    # the face of the clock
    d.ellipse((4, 524, 252, 772), fill=(236, 230, 210), outline=(60, 44, 28), width=14)
    for k in range(12):
        a = math.radians(k * 30)
        d.text((128 + 90 * math.sin(a), 648 - 90 * math.cos(a)), str(k or 12), font=font('times', 30), fill=INK, anchor='mm')
    d.line((128, 648, 128 + 42, 648 - 34), fill=INK, width=9)
    d.line((128, 648, 128 - 14, 648 + 76), fill=INK, width=5)
    d.ellipse((118, 638, 138, 658), fill=(150, 110, 40))
    # a sheet of sketches of a gate and of the lift
    d.rectangle((264, 664, 744, 1016), fill=(228, 222, 200), outline=(120, 100, 70), width=2)
    d.text((504, 690), 'LIFT: 1 marble every 40 seconds', font=font('Inkfree', 30), fill=INK, anchor='mm')
    for x in (350, 500):
        d.ellipse((x - 46, 724, x + 46, 816), outline=INK, width=3)
        d.ellipse((x - 46, 900, x + 46, 992), outline=INK, width=3)
        for k in range(8):
            a = math.radians(k * 45)
            d.line((x, 770, x + 46 * math.cos(a), 770 + 46 * math.sin(a)), fill=INK, width=2)
        d.line((x - 46, 770, x - 46, 946), fill=INK, width=3)
        d.line((x + 46, 770, x + 46, 946), fill=INK, width=3)
        for y in range(790, 930, 46):
            d.polygon([(x + 34, y), (x + 62, y), (x + 57, y + 20), (x + 39, y + 20)], outline=INK)
    d.line((580, 760, 720, 790), fill=INK, width=4)
    d.line((650, 776, 650, 716), fill=INK, width=3)
    d.rectangle((630, 716, 670, 736), outline=INK, width=3)
    d.text((655, 830), 'gate B', font=font('Inkfree', 30), fill=RED, anchor='mm')
    d.text((655, 868), '3 g too heavy', font=font('Inkfree', 28), fill=INK, anchor='mm')
    # the number plates of the sections, an arrow and the sign for the cat
    for n, (rgb, _) in enumerate(SECTIONS):
        y = 664 + n * 60
        d.rectangle((752, y, 1022, y + 58), fill=(244, 240, 226), outline=rgb, width=5)
        d.rectangle((752, y, 806, y + 58), fill=rgb)
        d.text((779, y + 29), str(n + 1), font=font('arialbd', 38), fill=(255, 255, 255), anchor='mm')
        d.text((914, y + 29), '%.1f m   %d s' % (METRES[n], SECONDS[n]), font=font('arialbd', 24), fill=INK, anchor='mm')
    d.rectangle((2, 782, 258, 880), fill=(244, 240, 226))
    d.polygon([(16, 812), (158, 812), (158, 788), (244, 831), (158, 874), (158, 850), (16, 850)], fill=INK)
    d.rectangle((2, 884, 258, 1020), fill=(244, 240, 226), outline=(178, 42, 36), width=10)
    d.text((130, 928), 'CAT', font=font('arialbd', 44), fill=INK, anchor='mm')
    d.text((130, 978), 'CROSSING', font=font('arialbd', 40), fill=INK, anchor='mm')
    return sheet


p.texture('mr_paper', paper_sheet())
CUTS = {'arrow': (2, 782, 258, 880), 'cat': (2, 884, 258, 1020), **{'plate%d' % n: (752, 664 + n * 60, 1022, 722 + n * 60)
        for n in range(len(SECTIONS))}, 'chart': (0, 0, 384, 512), 'plan': (384, 0, 896, 384), 'duck': (384, 384, 684, 512), 'agnes': (684, 384, 1024, 512),
        'clock': (0, 520, 256, 776), 'lift': (264, 664, 744, 1016), **{n: (384 + (i % 3) * 200, 520 + (i // 3) * 68,
        574 + (i % 3) * 200, 580 + (i // 3) * 68) for i, (n, _) in enumerate(COLOURS)}}
def engine_photo():
    """An old brown photograph of the engine that he drove."""
    im = paper((512, 384), (205, 184, 148), 5)
    d = ImageDraw.Draw(im)
    dark, mid, pale = (52, 36, 24), (98, 74, 50), (168, 146, 112)
    d.rectangle((0, 290, 511, 383), fill=(150, 126, 92))
    d.polygon([(0, 250), (110, 205), (230, 240), (360, 195), (511, 245), (511, 290), (0, 290)], fill=pale)
    d.rectangle((0, 318, 511, 326), fill=dark)
    for x in range(8, 512, 34):
        d.rectangle((x, 326, x + 18, 338), fill=mid)
    d.rectangle((150, 190, 380, 262), fill=dark)                      # the boiler
    d.ellipse((356, 190, 404, 262), fill=mid, outline=dark, width=4)
    d.rectangle((60, 140, 160, 275), fill=dark)                       # the cab
    d.rectangle((48, 130, 172, 146), fill=mid)
    d.rectangle((78, 160, 140, 205), fill=(196, 176, 140))
    d.ellipse((96, 172, 122, 205), fill=mid)
    d.polygon([(336, 190), (330, 118), (370, 118), (364, 190)], fill=dark)
    d.ellipse((228, 165, 280, 215), fill=dark)
    for x, y, r in ((352, 98, 24), (318, 70, 32), (270, 52, 40), (210, 44, 44), (140, 50, 40)):
        d.ellipse((x - r, y - r, x + r, y + r), fill=(228, 214, 184))
    d.rectangle((54, 262, 410, 282), fill=mid)
    d.polygon([(400, 262), (452, 312), (396, 312)], fill=dark)
    for x, r in ((100, 34), (196, 44), (290, 44), (372, 24)):
        d.ellipse((x - r, 318 - 2 * r, x + r, 318), fill=dark, outline=pale, width=4)
        for k in range(8):
            a = math.radians(k * 45)
            d.line((x, 318 - r, x + (r - 5) * math.cos(a), 318 - r + (r - 5) * math.sin(a)), fill=pale, width=3)
    d.line((196, 274, 290, 274), fill=(214, 196, 160), width=7)
    d.text((256, 362), 'No. 9 at Blueberry siding, 1958', font=font('Inkfree', 28), fill=dark, anchor='mm')
    d.rectangle((0, 0, 511, 383), outline=(232, 224, 202), width=12)
    return im


p.texture('mr_photo', engine_photo().resize((512, 256)))


# ---------------------------------------------------------------------------------------------- our faces
class Kit:
    def __init__(self, label):
        self.capped = False           # close the ends of the bars, for the bars that people see from their ends
        self.s = sets.Set(p, label, (0, 0, 0), -90, 0)  # facing -90: the frame of the set is that of the barn
        self.m = self.s.mesh

    def quad(self, points, texture='cj_wood1', colour=(255, 255, 255), out=None, both=False, tile=1.0, light=None, uv=None):
        q = np.asarray(points, float)
        n = sum(np.cross(q[i], q[(i + 1) % len(q)]) for i in range(len(q)))
        n = n / (np.linalg.norm(n) + 1e-12)
        if out is not None and n @ np.asarray(out, float) < 0:
            n = -n
        self.m.face(q, n, texture, colour, tile, light=light, uv=uv)
        if both:
            self.m.face(q, -n, texture, colour, tile, light=light, uv=uv)

    def box(self, low, high, texture='cj_wood1', colour=(255, 255, 255), tile=1.0, skip='', solid=False, light=1.0):
        self.m.box(tuple(low), tuple(high), texture, colour, tile, solid=solid, skip=skip, light=light)

    def bar(self, a, b, r, colour=(255, 255, 255), texture='cj_wood1', sides=4, caps=False):
        caps = caps or self.capped
        self.m.rod(tuple(a), tuple(b), r, texture, colour, sides, caps=caps)

    def sheet(self, cutname, centre, normal, width, height, turned=0.0):
        """A written sheet on a wall, read from the side that `normal` points to. turned: degrees."""
        n = np.asarray(normal, float)
        side = np.cross((0, 0, 1), n)
        side = side / np.linalg.norm(side)
        up = np.cross(n, side)
        a = math.radians(turned)
        side, up = side * math.cos(a) + up * math.sin(a), up * math.cos(a) - side * math.sin(a)
        c = np.asarray(centre, float)
        q = [c - side * width / 2 - up * height / 2, c + side * width / 2 - up * height / 2,
             c + side * width / 2 + up * height / 2, c - side * width / 2 + up * height / 2]
        x0, y0, x1, y1 = (v / 1024 for v in CUTS[cutname])
        self.m.face(q, n, 'mr_paper', uv=[(x0, y1), (x1, y1), (x1, y0), (x0, y0)], light=1.12)

    def done(self):
        self.m.make()


def wall(k, axis, at, span, z0, z1, facing, texture, colour, holes=(), tile=1.6, solid=True, light=None):
    """An upright wall at `at` of `axis`, over `span` of the other one, with holes (from, to, z from, z to)."""
    side = 1 - axis
    along = sorted({*span, *(min(max(h[i], span[0]), span[1]) for h in holes for i in (0, 1))})
    up = sorted({z0, z1, *(min(max(h[i], z0), z1) for h in holes for i in (2, 3))})
    for s0, s1 in zip(along, along[1:]):
        for a, b in zip(up, up[1:]):
            if any(h[0] <= (s0 + s1) / 2 <= h[1] and h[2] <= (a + b) / 2 <= h[3] for h in holes):
                continue
            q = np.full((4, 3), at, float)
            q[:, side] = (s0, s1, s1, s0)
            q[:, 2] = (a, a, b, b)
            n = np.zeros(3)
            n[axis] = facing
            k.m.face(q, n, texture, colour, tile, light=light)
            if solid:
                low, high = q.min(0), q.max(0)
                low[axis], high[axis] = at - 0.03, at + 0.03
                k.m.solid(low, high)


# ---------------------------------------------------------------------------------------------- the barn: its light, and two holes
STAIR_HOLE = ((X0, TOP_Y, 2.0), (7.84, 4.35, 3.8))
CHAIN_HOLE = ((13.62, -2.27, 2.0), (13.98, -1.83, 3.8))


def warm(part):
    """An even warm light for the inner sides of the barn and the underside of its roof. The outside stays as it is."""
    day, night = part.day.copy(), part.night.copy()
    for m, material in enumerate(part.materials):
        here = np.unique(part.t[part.mat == m])
        inner = here[(np.abs(part.v[here, 0]) < 14.8) & (np.abs(part.v[here, 1]) < 7.3)]
        if material['texture'] in ('sw_barnwood1', 'sw_barnwood2'):
            day[inner, :3], night[inner, :3] = (122, 100, 72), (86, 64, 40)
        elif material['texture'] == 'sw_barnfloor1':
            day[inner, :3], night[inner, :3] = (135, 122, 104), (92, 74, 54)
    q = part.keep(np.arange(len(part.t)))
    q.day, q.night = day, night
    return q


parts = [warm(q) for q in barn.parts]
solid = barn.collision
for low, high in (STAIR_HOLE, CHAIN_HOLE):
    parts = [cut.part(q, low, high) for q in parts]
    solid = cut.collision(solid, low, high)
ours = scene.Thing(barn.name, barn.archive, barn.position, barn.rows, parts, solid, barn.number, barn.quaternion)
p.model(ours, 'ar_marble_barn')
p.context[p.context.index(barn)] = p.building = ours
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (barn.number, ours.number, *barn.position))

# ---------------------------------------------------------------------------------------------- the walls
PAINT, PANEL = (164, 178, 168), 'mp_apt1_woodpanel'
DOOR = (1.25, 2.14)                                # the door in the east wall, along y
WIN_E = (0.5, 1.0, 0.95, 1.1)                      # windows: middle, width, sill, height
WIN_N = (8.85, 1.2, 0.95, 1.05)
WIN_L = (0.0, 1.2, 1.12, 0.82)                      # the loft, over its floor
CLERE = (7.46, 12.40, 6.23, 6.92)


def hole(window, floor=F):
    middle, width, sill, height = window
    return middle - width / 2, middle + width / 2, floor + sill, floor + sill + height


s = Kit('walls')
door_hole = (*DOOR, F, F + 2.07)
# downstairs: the east wall, with the door and a window, and the planks outside in the gateway
for y0, y1 in ((YS, PART), (PART_N, -2.4), (-2.4, 2.4), (2.4, YN)):
    for a, b in ((F, 0.95), (0.95, min(ceil_at(y0), ceil_at(y1)))):
        wall(s, 0, X1, (y0, y1), a, b, -1, PANEL if b <= 0.96 else 'cj_white_wall2', (205, 190, 170) if b <= 0.96 else PAINT,
             (door_hole, hole(WIN_E)))
wall(s, 0, XOUT, (-2.53, 2.53), 0.0, 2.80, 1, 'mr_planks', (178, 178, 176), (door_hole, hole(WIN_E)), tile=2.2, light=1.0)
# the reveals of the door
for y, f in ((DOOR[0], 1), (DOOR[1], -1)):
    s.quad([(X1, y, F), (XOUT, y, F), (XOUT, y, F + 2.07), (X1, y, F + 2.07)], out=(0, f, 0), colour=(190, 170, 150))
s.quad([(X1, DOOR[0], F + 2.07), (XOUT, DOOR[0], F + 2.07), (XOUT, DOOR[1], F + 2.07), (X1, DOOR[1], F + 2.07)], out=(0, 0, -1))
s.quad([(X1 - 0.02, DOOR[0], F + 0.004), (15.02, DOOR[0], F + 0.004), (15.02, DOOR[1], F + 0.004), (X1 - 0.02, DOOR[1], F + 0.004)],
       out=(0, 0, 1), colour=(140, 120, 100))
# south and north
for y, facing, holes in ((YS, 1, ()), (YN, -1, (hole(WIN_N),))):
    wall(s, 1, y, (X0, X1), F, 0.95, facing, PANEL, (205, 190, 170), holes)
    wall(s, 1, y, (X0, X1), 0.95, 2.45, facing, 'cj_white_wall2', PAINT, holes)
wall(s, 1, 7.505, (6.79, 10.47), 0.0, 2.14, 1, 'mr_planks', (178, 178, 176), (hole(WIN_N),), tile=2.2, light=1.0)
# between the bedroom and the big room: a doorway, and two holes for the run
DOORWAY = (7.95, 9.05, F, F + 2.1)
through = (DOORWAY, (13.70, 14.02, 2.12, 2.36), (10.45, 10.76, 2.04, 2.27))
for y, facing in ((PART, -1), (PART_N, 1)):
    wall(s, 1, y, (X0, X1), F, 0.95, facing, PANEL, (205, 190, 170), through, solid=False)
    wall(s, 1, y, (X0, X1), 0.95, 3.09, facing, 'cj_white_wall2', PAINT, through, solid=False)
for a, b in ((X0, DOORWAY[0]), (DOORWAY[1], X1)):
    s.m.solid((a, PART, F), (b, PART_N, 3.05))
for x, f in ((DOORWAY[0], 1), (DOORWAY[1], -1)):
    s.quad([(x, PART, F), (x, PART_N, F), (x, PART_N, DOORWAY[3]), (x, PART, DOORWAY[3])], out=(f, 0, 0), colour=(170, 140, 110))
s.quad([(DOORWAY[0], PART, DOORWAY[3]), (DOORWAY[1], PART, DOORWAY[3]), (DOORWAY[1], PART_N, DOORWAY[3]),
        (DOORWAY[0], PART_N, DOORWAY[3])], out=(0, 0, -1), colour=(170, 140, 110))
for x0, x1, z0, z1 in through[1:]:                  # the collars of the two holes
    for y in (PART - 0.01, PART_N + 0.01):
        for a, b in (((x0 - 0.035, z0 - 0.035), (x1 + 0.035, z0)), ((x0 - 0.035, z1), (x1 + 0.035, z1 + 0.035)),
                     ((x0 - 0.035, z0), (x0, z1)), ((x1, z0), (x1 + 0.035, z1))):
            s.quad([(a[0], y, a[1]), (b[0], y, a[1]), (b[0], y, b[1]), (a[0], y, b[1])],
                   out=(0, 1 if y > PART else -1, 0), colour=(150, 110, 80))
    for x in (x0, x1):
        s.quad([(x, PART, z0), (x, PART_N, z0), (x, PART_N, z1), (x, PART, z1)], both=True, colour=(110, 80, 60))
    for z in (z0, z1):
        s.quad([(x0, PART, z), (x1, PART, z), (x1, PART_N, z), (x0, PART_N, z)], both=True, colour=(110, 80, 60))


def across(k, x, facing, texture, colour, tile):
    """One side of the wall across the barn: from the ground to the roof."""
    n = (facing, 0, 0)
    for a, b in ((-7.5, -2.4), (-2.4, 2.4), (2.4, 7.5)):
        k.m.face([(x, a, 0.0), (x, b, 0.0), (x, b, ceil_at(b) + 0.02), (x, a, ceil_at(a) + 0.02)], n, texture, colour, tile)
    for a, b in ((-5.78, -2.4), (-2.4, 0.0), (0.0, 2.4), (2.4, 5.78)):
        # the roof jumps at 2.4 m from the middle, so take the height on the side of this piece
        za, zb = (roof_at(q * 0.9999) if a >= -2.4 and b <= 2.4 else roof_at(max(abs(q), 2.4001)) for q in (a, b))
        k.m.face([(x, a, ceil_at(a) + 0.02), (x, b, ceil_at(b) + 0.02), (x, b, zb + 0.03), (x, a, za + 0.03)], n, texture, colour, tile)


across(s, X0, 1, 'mr_planks', (196, 164, 122), 2.2)
across(s, X0 - 0.1, -1, 'mr_planks', (150, 140, 130), 2.2)
s.m.solid((X0 - 0.1, -7.5, 0.0), (X0, 7.5, 2.45))
s.m.solid((X0 - 0.1, -5.75, 2.45), (X0, 5.75, 3.6))
for a, b, high in ((-5.75, -4.2, 4.8), (-4.2, -2.4, 6.0), (-2.4, 2.4, 7.1), (2.4, 4.2, 6.0), (4.2, 5.75, 4.8)):
    s.m.solid((X0 - 0.1, a, 3.6), (X0, b, high))
# the loft: the lining of the gable with its window, and the planks outside in the hay door
win = hole(WIN_L, LOFT)


def gable(y0, y1, z_from, holes):
    ys = sorted({y0, y1, *(q for h in holes for q in h[:2] if y0 < q < y1)})
    for a, b in zip(ys, ys[1:]):
        inner = abs(a) <= 2.4 and abs(b) <= 2.4
        za, zb = (roof_at(q * 0.9999) if inner else roof_at(max(abs(q), 2.4001)) for q in (a, b))
        cuts = [h for h in holes if h[0] <= (a + b) / 2 <= h[1]]
        lows = [z_from] + ([cuts[0][3]] if cuts else [])
        for i, low in enumerate(lows):
            top = (cuts[0][2], cuts[0][2]) if cuts and i == 0 else (za + 0.02, zb + 0.02)
            s.m.face([(X1, a, low), (X1, b, low), (X1, b, top[1]), (X1, a, top[0])], (-1, 0, 0), 'mr_planks', (200, 168, 126), 2.2)


for a, b in ((-5.74, -2.4), (-2.4, 0.0), (0.0, 2.4), (2.4, 5.74)):
    gable(a, b, 3.40 if abs(a) > 2.4 or abs(b) > 2.4 else 3.45, (win,))
s.m.solid((X1, -2.4, 3.55), (X1 + 0.06, win[0], 7.1))
s.m.solid((X1, win[1], 3.55), (X1 + 0.06, 2.4, 7.1))
s.m.solid((X1, win[0], 3.55), (X1 + 0.06, win[1], win[2]))
s.m.solid((X1, win[0], win[3]), (X1 + 0.06, win[1], 7.1))
wall(s, 0, XOUT, (-2.55, 2.55), 3.09, 6.98, 1, 'mr_planks', (178, 178, 176), (win,), tile=2.2, solid=False, light=1.0)
# the cut edges of the loft floor at the two holes, from the ceiling under it
for (low, high), edges in ((STAIR_HOLE, 'XyY'), (CHAIN_HOLE, 'xXyY')):
    for e in edges:
        axis = 'xy'.index(e.lower())
        at = (low if e.islower() else high)[axis]
        other = 1 - axis
        stops = sorted({low[other], high[other], *(v for v in (-2.4, 2.4) if other == 1 and low[1] < v < high[1])})
        for a, b in zip(stops, stops[1:]):
            q = np.zeros((4, 3))
            q[:, axis] = at
            q[:, other] = (a, b, b, a)
            z = [ceil_at(at if axis == 1 else v) - 0.04 for v in (a, b, b, a)]
            q[:, 2] = (z[0], z[1], LOFT + 0.005, LOFT + 0.005)
            n = np.zeros(3)
            n[axis] = 1 if e.islower() else -1
            s.quad(q, out=n, colour=(150, 120, 90), both=True)
# boards downstairs
s.m.face([(X0, YS, F), (X1, YS, F), (X1, YN, F), (X0, YN, F)], (0, 0, 1), 'mr_floor', (255, 240, 215), 3.0)
for y in (-6.9, -5.1, -3.3, 3.6, 5.4):              # beams under the loft floor
    if y < TOP_Y or y > 3.4:
        s.box((X0 if y < TOP_Y or y > 4.35 else 7.9, y - 0.06, ceil_at(y) - 0.09), (X1, y + 0.06, ceil_at(y) + 0.02), colour=(130, 105, 85))
s.done()

p.door('worn', (14.75, DOOR[0] - 0.03, F), 90)
p.opening((X1 - 0.02, DOOR[0], F), (15.02, DOOR[1], F + 2.07), 0)
sets.window(p, (X1, WIN_E[0], F), 180, width=WIN_E[1], sill=WIN_E[2], height=WIN_E[3], wall=0.38, drapes='open', frame=(214, 206, 186))
sets.window(p, (WIN_N[0], YN, F), 270, width=WIN_N[1], sill=WIN_N[2], height=WIN_N[3], wall=0.47, drapes='open', frame=(214, 206, 186))
sets.window(p, (X1, WIN_L[0], LOFT), 180, width=WIN_L[1], sill=WIN_L[2], height=WIN_L[3], wall=0.38, drapes='open', frame=(214, 206, 186))
for y, facing in ((2.41, 270), (-2.38, 90)):
    sets.window(p, ((CLERE[0] + CLERE[1]) / 2, y, 0.0), facing, width=CLERE[1] - CLERE[0], sill=CLERE[2], height=CLERE[3] - CLERE[2],
                wall=0.1, panes=5, drapes=None, frame=(214, 206, 186))

# ---------------------------------------------------------------------------------------------- the stair and the rails
t = Kit('stair')
RISE = (LOFT - F) / STEPS
for i in range(STEPS):
    y1, y0, z = FOOT_Y - i * TREAD, FOOT_Y - (i + 1) * TREAD, F + (i + 1) * RISE
    t.box((STAIR_X[0], y0, z - 0.04), (STAIR_X[1], y1 + 0.02, z), colour=(205, 170, 130), tile=1.0)
    t.quad([(STAIR_X[0], y1, z - RISE), (STAIR_X[1], y1, z - RISE), (STAIR_X[1], y1, z - 0.04), (STAIR_X[0], y1, z - 0.04)],
           out=(0, 1, 0), colour=(150, 120, 95))
    t.m.solid((STAIR_X[0], y0, max(z - 0.3, 0)), (STAIR_X[1], y1, z))
    # the closed side under the flight, and the rail
    t.quad([(STAIR_X[1], y0, F), (STAIR_X[1], y1, F), (STAIR_X[1], y1, z - 0.04), (STAIR_X[1], y0, z - 0.04)], out=(1, 0, 0),
           colour=(165, 135, 105), both=True)
    t.m.solid((7.73, y0, F), (7.77, y1, z + 0.9))
t.quad([(STAIR_X[0], TOP_Y, F), (STAIR_X[1], TOP_Y, F), (STAIR_X[1], TOP_Y, LOFT - 0.04), (STAIR_X[0], TOP_Y, LOFT - 0.04)],
       out=(0, -1, 0), colour=(165, 135, 105), both=True)
t.m.solid((STAIR_X[0], TOP_Y - 0.02, F), (STAIR_X[1], TOP_Y + 0.02, LOFT - 0.3))
line = lambda y: F + (FOOT_Y - y) / (FOOT_Y - TOP_Y) * (LOFT - F)          # the line of the noses of the steps
t.bar((7.77, FOOT_Y + 0.05, line(FOOT_Y) + 0.9), (7.77, TOP_Y, line(TOP_Y) + 0.9), 0.035, (150, 100, 70), sides=6)
for y in (FOOT_Y - 0.04, 3.4, 2.15, 0.9, TOP_Y + 0.02):
    t.bar((7.77, y, max(line(y) - 0.02, F)), (7.77, y, line(y) + 0.92), 0.03, (130, 95, 70), caps=False)
# cupboard doors in the side of the stair
for y in (0.0, 0.75):
    for grow, x, rgb in ((0.02, 7.744, (70, 50, 38)), (0.0, 7.747, (150, 112, 84))):
        t.quad([(x, y - grow, F + 0.1 - grow), (x, y + 0.65 + grow, F + 0.1 - grow), (x, y + 0.65 + grow, F + 1.35 + grow),
                (x, y - grow, F + 1.35 + grow)], colour=rgb, out=(1, 0, 0))
    t.box((7.75, y + 0.52, F + 0.72), (7.775, y + 0.57, F + 0.77), 'metalic_64', (190, 160, 90))
# the guard rails in the loft around the stair
for y in (TOP_Y + 0.03, 0.55, 1.5, 2.45, 3.4, 4.38):
    t.bar((7.89, y, LOFT - 0.05), (7.89, y, LOFT + 1.0), 0.03, (130, 95, 70))
for x in (STAIR_X[0] + 0.05, 7.27):
    t.bar((x, 4.38, LOFT - 0.05), (x, 4.38, LOFT + 1.0), 0.03, (130, 95, 70))
for z in (LOFT + 0.5, LOFT + 0.98):
    t.bar((7.89, TOP_Y, z), (7.89, 4.38, z), 0.03, (150, 100, 70))
    t.bar((STAIR_X[0], 4.38, z), (7.89, 4.38, z), 0.03, (150, 100, 70))
t.m.solid((7.86, TOP_Y, LOFT), (7.92, 4.40, LOFT + 1.02))
t.m.solid((X0, 4.35, LOFT), (7.92, 4.41, LOFT + 1.02))
t.done()
stairs.add(p, (7.2, FOOT_Y + TREAD, F), (7.2, TOP_Y, LOFT), 1.06, STEPS)

# ---------------------------------------------------------------------------------------------- the run
r = Kit('run')
r.capped = True
PAINTED = 'cj_white_wall2'            # a plain plaster, which we tint as paint
HALF, DEEP, SKIN = 0.062, 0.062, 0.012
MARBLE = 0.042


def shade(rgb, by):
    return tuple(int(min(255, v * by)) for v in rgb)


def channel(k, line_, colours, gaps=()):
    """Three faces, bent along the line: a floor and two sides, each seen from inside and from outside. colours: one for each
    piece. gaps: the pieces that we leave out. Return the direction across the channel at each point."""
    sides = []
    for i in range(len(line_)):
        a, b = line_[max(i - 1, 0)], line_[min(i + 1, len(line_) - 1)]
        d = (b - a)[:2]
        d = d / np.linalg.norm(d)
        sides.append(np.array((-d[1], d[0], 0)))
    up = np.array((0, 0, DEEP))
    for i in range(len(line_) - 1):
        if i in gaps:
            continue
        a, b, u, v, rgb = line_[i], line_[i + 1], sides[i], sides[i + 1], colours[i]
        floor = [a - u * HALF, b - v * HALF, b + v * HALF, a + u * HALF]
        k.quad(floor, PAINTED, shade(rgb, 0.72), out=(0, 0, 1), light=1.2)
        k.quad(floor, PAINTED, shade(rgb, 0.8), out=(0, 0, -1), light=0.95)
        for sign in (1, -1):
            wall_ = [a + u * sign * HALF, b + v * sign * HALF, b + v * sign * (HALF + SKIN) + up, a + u * sign * (HALF + SKIN) + up]
            k.quad(wall_, PAINTED, shade(rgb, 1.15), out=-u * sign + (0, 0, 0.1), light=1.2)
            k.quad(wall_, PAINTED, rgb, out=u * sign, light=1.15)
    return sides


def at_y(section, y):
    """Return the number of the point of a section that is nearest to y."""
    return min((i for i, m in enumerate(PIECE_SECTION) if m == section), key=lambda i: abs(TRACK[i][1] - y))


XYLOPHONE = range(at_y(5, 0.1), at_y(5, -0.5))
SIDES = channel(r, TRACK, [SECTIONS[n][0] for n in PIECE_SECTION], XYLOPHONE)
length = float(PIECES.sum())
RAINBOW = [rgb for rgb, _ in SECTIONS]


def marble(k, at, rgb, size=MARBLE):
    """A round glass marble: five faces around, four from pole to pole, with a white swirl through them."""
    at = np.asarray(at, float)
    rings = [[at + size * np.array((math.cos(h) * math.cos(a), math.cos(h) * math.sin(a), math.sin(h)))
              for a in np.arange(5) * 2 * math.pi / 5 + j * 0.5] for j, h in enumerate((-1.571, -0.7, 0.0, 0.7, 1.571))]
    for j in range(4):
        for i in range(5):
            low, high = rings[j], rings[j + 1]
            tris = ([[low[i], low[(i + 1) % 5], high[i]]] if j else []) + ([[low[(i + 1) % 5], high[(i + 1) % 5], high[i]]] if j < 3 else [])
            if j == 0:
                tris = [[low[0], high[(i + 1) % 5], high[i]]]
            for n, tri in enumerate(tris):
                swirl = (i + j) % 5 == 0 and n == 0
                k.quad(tri, PAINTED, (255, 255, 250) if swirl else rgb, out=np.mean(tri, 0) - at, light=1.38 if j > 1 else 1.05)


def on_stair(q):
    return abs(q[0] - 7.72) < 0.12 and TOP_Y - 0.1 < q[1] < 2.5


def over_table(q):
    return abs(q[0] - TABLE[0]) < 0.6 and abs(q[1] - TABLE[1]) < 0.58 and q[2] < 2.2


def near_wall(q):
    return q[2] < 3.5 and min(X1 - q[0], q[0] - X0, abs(q[1] - YN), abs(q[1] - YS), abs(q[1] - PART), abs(q[1] - PART_N)) < 0.42


# what holds it up: painted posts in the loft, on the table and on the stair, arms on the walls, and rods from the ceiling
done, on_table = 0.0, 0
for i in range(1, len(TRACK) - 1):
    done += np.linalg.norm(TRACK[i] - TRACK[i - 1])
    q = TRACK[i]
    section = PIECE_SECTION[i]
    rgb = SECTIONS[section][0]
    if done < (1.0 if near_wall(q) else 1.35) or i in XYLOPHONE:
        continue
    done = 0.0
    base = q - (0, 0, 0.012)
    if on_stair(q):
        r.bar((7.77, q[1], line(q[1]) + 0.9), base, 0.022, rgb, PAINTED, 6)
    elif q[2] > 3.6:                                   # a post that stands on the floor of the loft
        x = q[0]
        if x > 13.9 and -0.9 < q[1] < 1.0:             # the work bench is below: the post stands beside it and reaches over
            x = 13.86
            r.bar((x, q[1], base[2]), base, 0.018, rgb, PAINTED, 4)
        r.bar((x, q[1], LOFT - 0.05), (x, q[1], base[2]), 0.028, rgb, PAINTED, 6)
        r.bar((x, q[1], LOFT), (x, q[1], LOFT + 0.05), 0.08, (240, 236, 224), PAINTED, 6, caps=True)
        r.m.solid((x - 0.04, q[1] - 0.04, LOFT), (x + 0.04, q[1] + 0.04, q[2]))
    elif section == 4 and abs(q[0] - TABLE[0]) < 0.52 and abs(q[1] - TABLE[1]) < 0.28:
        on_table += 1
        if on_table % 2:
            for side in (-0.07, 0.07):
                r.bar((q[0] + side * 0.6, q[1] + side, F + 0.76), base + SIDES[i] * side * 0.5, 0.016, rgb, PAINTED, 4)
    elif near_wall(q):
        walls_ = [(X1, q[1]), (q[0], YN), (q[0], YS), (q[0], PART), (q[0], PART_N), (X0, q[1])]
        near = min(walls_, key=lambda w: math.hypot(q[0] - w[0], q[1] - w[1]))
        if near[1] in (PART, PART_N) and (DOORWAY[0] < q[0] < DOORWAY[1] or min(abs(q[0] - 10.6), abs(q[0] - 13.85)) < 0.35):
            continue
        foot_ = np.array((near[0], near[1], base[2]))
        r.bar(foot_, base, 0.018, rgb, PAINTED, 4)
        r.bar(foot_ - (0, 0, 0.2), base * 0.4 + foot_ * 0.6, 0.014, rgb, PAINTED, 4)
    else:
        side = SIDES[i] * 0.082
        r.bar(base - side, base + side, 0.014, rgb, PAINTED, 4, caps=True)
        r.bar(base + side, (q[0] + side[0], q[1] + side[1], ceil_at(q[1])), 0.012, rgb, PAINTED, 4)
# CJ walks below the run. Only where it is low enough to bump into is it solid.
for a, b in zip(TRACK, TRACK[1:]):
    floor = LOFT if a[2] > 3.5 else F
    if 0.3 < a[2] - floor < 1.85 and not on_stair(a):
        r.m.solid(np.minimum(a, b) - (0.05, 0.05, 0.02), np.maximum(a, b) + (0.05, 0.05, 0.07))

travelled = np.concatenate([[0], np.cumsum(PIECES)])
for n, far in enumerate(np.linspace(1.2, length - 0.3, 26)):
    j = min(int(np.searchsorted(travelled, far)), len(TRACK) - 2)
    if j not in XYLOPHONE:
        marble(r, TRACK[j] + (0, 0, MARBLE + 0.004), RAINBOW[(n * 5 + 2) % 6])


def sheet_both(k, cutname, centre, facing, width, height):
    """A plate that is read from both sides."""
    c_, f = np.asarray(centre, float), np.asarray(facing, float)
    k.sheet(cutname, c_ + f * 0.0012, f, width, height)
    k.sheet(cutname, c_ - f * 0.0012, -f, width, height)


# the number plates, each one over its section but the last, and arrows that show the way
for n, (x, y, facing, lift) in enumerate(((11.3, 2.1, (0, -1, 0), 0.2), (7.72, 1.6, (1, 0, 0), 0.24), (9.6, 6.83, (0, -1, 0), -0.14),
                                         (9.6, -6.83, (0, 1, 0), -0.14), (10.52, -0.8, (1, 0, 0), 0.19),
                                         (14.35, -0.72, (-1, 0, 0), -0.14))):
    q = min((TRACK[i] for i, m in enumerate(PIECE_SECTION) if m == n), key=lambda q: math.hypot(q[0] - x, q[1] - y))
    centre = q + np.asarray(facing) * 0.085 + (0, 0, lift)
    sheet_both(r, 'plate%d' % n, centre, facing, 0.5, 0.108)
    if lift > 0:
        r.bar(q + (0, 0, DEEP), centre - (0, 0, 0.054), 0.008, SECTIONS[n][0], PAINTED, 4)
for n, far in enumerate((6.0, 17.0, 27.0, 41.0, 52.0)):
    j = int(np.searchsorted(travelled, far))
    q, across_ = TRACK[j], SIDES[j]
    forward = np.array((across_[1], -across_[0], 0))
    for sign in (1, -1):
        normal = across_ * sign
        left = np.cross((0, 0, 1), normal)
        a, b = (0, 1) if forward @ left > 0 else (1, 0)
        centre = q + normal * (HALF + SKIN + 0.004) + (0, 0, 0.03)
        quad_ = [centre - left * 0.08 - (0, 0, 0.028), centre + left * 0.08 - (0, 0, 0.028), centre + left * 0.08 + (0, 0, 0.028),
                 centre - left * 0.08 + (0, 0, 0.028)]
        x0, y0, x1, y1 = (v / 1024 for v in CUTS['arrow'])
        u0, u1 = (x0, x1) if a == 0 else (x1, x0)
        r.m.face(quad_, normal, 'mr_paper', uv=[(u0, y1), (u1, y1), (u1, y0), (u0, y0)], light=1.12)

# the funnel: the run comes in at its rim, and the marble goes round and drops out below
FX, FY = 14.30, 0.56
r.m.rod((FX, FY, 1.75), (FX, FY, 1.99), 0.05, PAINTED, (240, 196, 30), 10, caps=False, end_radius=0.2, inside=True)
r.m.rod((FX, FY, 1.99), (FX, FY, 2.015), 0.215, PAINTED, (196, 42, 34), 10, caps=False, end_radius=0.215, inside=True)
r.bar((X1, FY, 1.86), (FX + 0.1, FY, 1.86), 0.016, (150, 48, 168), PAINTED)
marble(r, (FX - 0.07, FY + 0.05, 1.92), (30, 104, 208), 0.038)

# the xylophone stair: a bar for each note, the longest at the top
NOTES = ((214, 40, 40), (240, 120, 20), (244, 200, 20), (60, 170, 60), (30, 130, 210), (70, 70, 200), (150, 48, 168))
for n, t_ in enumerate(np.linspace(0, 1, len(NOTES))):
    i = XYLOPHONE.start + int(round(t_ * (len(XYLOPHONE) - 1)))
    q = TRACK[XYLOPHONE.start] * (1 - t_) + TRACK[XYLOPHONE.stop] * t_
    half = 0.2 - 0.012 * n
    r.box((q[0] - half, q[1] - 0.038, q[2] - 0.022), (q[0] + half, q[1] + 0.038, q[2] + 0.006), PAINTED, NOTES[n], light=1.25)
for side in (-0.11, 0.11):
    r.bar(TRACK[XYLOPHONE.start] + (side, 0, -0.04), TRACK[XYLOPHONE.stop] + (side, 0, -0.04), 0.014, (150, 96, 62), PAINTED)
marble(r, TRACK[XYLOPHONE.start + len(XYLOPHONE) // 2] + (0, 0, MARBLE + 0.012), (236, 106, 22))


def bell(k, x, y, z, size):
    k.m.rod((x, y, z - size), (x, y, z), size * 0.8, 'metalic_64', (255, 200, 70), 8, caps=False, end_radius=size * 0.28, inside=True)
    k.m.rod((x, y, z), (x, y, z + 0.012), size * 0.28, 'metalic_64', (255, 200, 70), 8)
    k.bar((x, y, z - size * 1.2), (x, y, z - size * 0.6), 0.008, (90, 80, 70), 'metalic_64')


for y, size in ((-0.55, 0.062), (-0.68, 0.052), (-0.8, 0.044)):      # the three bells
    i = at_y(5, y)
    q = TRACK[i]
    b_ = q + (-0.13, 0, 0)
    bell(r, b_[0], b_[1], q[2] + 0.01, size)
    r.bar((b_[0], b_[1], q[2] + 0.02), (X1, b_[1], q[2] + 0.02), 0.006, (90, 80, 70), 'metalic_64')
for y, rgb in ((-1.12, (196, 42, 34)), (-1.34, (28, 158, 72))):      # the two little gates
    i = at_y(5, y)
    q, u = TRACK[i], SIDES[i]
    for side in (-1, 1):
        r.bar(q + u * side * 0.095 - (0, 0, 0.02), q + u * side * 0.095 + (0, 0, 0.2), 0.012, (240, 236, 224), PAINTED)
    r.bar(q - u * 0.11 + (0, 0, 0.19), q + u * 0.11 + (0, 0, 0.19), 0.012, (240, 236, 224), PAINTED)
    r.quad([q - u * 0.07 + (0, 0, 0.08), q + u * 0.07 + (0, 0, 0.08), q + u * 0.07 + (0, 0, 0.18), q - u * 0.07 + (0, 0, 0.18)],
           PAINTED, rgb, both=True)

# a see-saw in the loft: a beam on a pivot that the marble tips, with its counterweight
q = min(TRACK[:80], key=lambda q: math.hypot(q[0] - 12.9, q[1] - 2.11))
pivot = q + (0, -0.13, -0.02)
r.bar((pivot[0], pivot[1], LOFT - 0.05), pivot, 0.026, (244, 188, 20), PAINTED, 6)
r.bar(pivot + (-0.34, 0, 0.11), pivot + (0.34, 0, -0.07), 0.024, (30, 104, 208), PAINTED, 4, caps=True)
marble(r, pivot + (0.36, 0, -0.08), (196, 42, 34), 0.07)
r.box(pivot + (-0.41, -0.05, 0.08), pivot + (-0.32, 0.05, 0.17), PAINTED, (244, 188, 20))

# a tunnel through a stack of books on top of the wardrobe
TY = -5.0
tz = TRACK[at_y(3, TY) if TRACK[at_y(3, TY)][0] < 7.5 else 0][2]
tz = min((q for i, q in enumerate(TRACK[:-1]) if PIECE_SECTION[i] == 3), key=lambda q: math.hypot(q[0] - 6.96, q[1] - TY))[2]
BOOKS = ((140, 40, 40), (40, 90, 60), (50, 60, 120), (190, 150, 60), (110, 60, 110), (60, 110, 130))
for side, x0, x1 in ((0, X0 + 0.02, 6.86), (1, 7.06, 7.2)):
    z = F + 1.9
    for n in range(3):
        high = (tz + DEEP + 0.035 - z) / (3 - n)
        r.box((x0, TY - 0.17 + n * 0.015, z), (x1, TY + 0.17 - n * 0.01, z + high - 0.006), PAINTED, BOOKS[side * 3 + n])
        z += high
r.box((X0 + 0.02, TY - 0.19, tz + DEEP + 0.035), (7.22, TY + 0.16, tz + DEEP + 0.095), PAINTED, (170, 60, 40))
# a tunnel through a cake tin, on the kitchen wall
q = min((q for i, q in enumerate(TRACK[:-1]) if PIECE_SECTION[i] == 2), key=lambda q: math.hypot(q[0] - 12.2, q[1] - 6.83))
centre = q + (0, 0, 0.035)
r.m.rod(centre - (0.17, 0, 0), centre + (0.17, 0, 0), 0.105, 'metalic_64', (205, 80, 70), 10, caps=False, inside=True)
for x in (-0.17, 0.155):
    r.m.rod(centre + (x, 0, 0), centre + (x + 0.015, 0, 0), 0.115, 'metalic_64', (235, 225, 200), 10, caps=False, inside=True)

# a small railway signal on the table, under the run
SX, SY = TABLE[0] - 0.42, TABLE[1] + 0.2
ST = F + 0.752
r.bar((SX, SY, ST), (SX, SY, ST + 0.5), 0.014, (240, 236, 224), PAINTED, 6, caps=True)
r.m.rod((SX, SY, ST), (SX, SY, ST + 0.025), 0.06, PAINTED, (60, 60, 64), 8)
r.box((SX - 0.012, SY - 0.22, ST + 0.42), (SX + 0.012, SY - 0.01, ST + 0.47), PAINTED, (214, 40, 40))
r.box((SX - 0.016, SY - 0.17, ST + 0.42), (SX + 0.016, SY - 0.14, ST + 0.47), PAINTED, (250, 250, 244))
r.box((SX - 0.03, SY - 0.03, ST + 0.34), (SX + 0.03, SY + 0.03, ST + 0.39), PAINTED, (28, 158, 72), light=1.38)

# the level crossing for the cat, beside the door to the bedroom
CGX, CGY = 9.2, PART_N + 0.14
r.bar((CGX, CGY, F), (CGX, CGY, F + 0.62), 0.018, (240, 236, 224), PAINTED, 6)
sheet_both(r, 'cat', (CGX, CGY, F + 0.72), (0, 1, 0), 0.34, 0.18)
for n in range(6):                                                    # the barrier stands open
    a_ = np.array((CGX + 0.22, CGY + 0.02, F + 0.14 + n * 0.13))
    r.bar(a_, a_ + (0.0, 0, 0.13), 0.018, (214, 40, 40) if n % 2 == 0 else (250, 250, 244), PAINTED, 6)
r.box((CGX + 0.18, CGY - 0.04, F), (CGX + 0.26, CGY + 0.08, F + 0.15), PAINTED, (60, 60, 64))
r.m.solid((CGX - 0.04, PART_N, F), (CGX + 0.28, CGY + 0.1, F + 0.8))
for y in (CGY + 0.26, CGY + 0.4):                                     # a metre of toy rails
    r.box((CGX - 0.3, y, F), (CGX + 0.35, y + 0.02, F + 0.02), 'metalic_64', (180, 184, 190))
for n in range(6):
    x = CGX - 0.27 + n * 0.115
    r.box((x, CGY + 0.22, F + 0.002), (x + 0.045, CGY + 0.46, F + 0.012), PAINTED, (90, 62, 44))
r.done()

# ---------------------------------------------------------------------------------------------- the lift: a chain with little buckets
c = Kit('lift')
ZINC, IRON = (170, 176, 180), (90, 88, 90)
cx, cy = CHAIN
LOW_AXLE, HIGH_AXLE, WHEEL = F + 0.27, 6.82, 0.13
for y in (cy - WHEEL, cy + WHEEL):
    for side in (-0.012, 0.012):
        c.quad([(cx + side, y - 0.006, LOW_AXLE), (cx + side, y + 0.006, LOW_AXLE), (cx + side, y + 0.006, HIGH_AXLE),
                (cx + side, y - 0.006, HIGH_AXLE)], 'metalic_64', IRON, both=True)


def cup_of_chain(y, z, up, rgb=None):
    """A little bucket on the chain: open above on the way up, upside down on the way down."""
    a, b = 0.028, 0.04
    low = [(cx + dx * a, y + dy * a, z) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    high = [(cx + dx * b, y + dy * b, z + 0.06) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    if not up:
        low, high = [(q[0], q[1], 2 * z + 0.06 - q[2]) for q in low], [(q[0], q[1], 2 * z + 0.06 - q[2]) for q in high]
    for i in range(4):
        j = (i + 1) % 4
        q = [low[i], low[j], high[j], high[i]]
        c.quad(q, 'metalic_64', ZINC, out=np.mean(q, 0) - (cx, y, z + 0.03), both=True)
    c.quad(low, 'metalic_64', ZINC, out=(0, 0, 1), both=True)
    if rgb:
        marble(c, (cx, y, z + 0.05), rgb, 0.032)


for n, z in enumerate(np.arange(0.62, 6.6, 0.42)):
    cup_of_chain(cy + WHEEL + 0.04, z, True, RAINBOW[n % 6] if n % 3 == 0 else None)
    cup_of_chain(cy - WHEEL - 0.04, z + 0.2, False)
# the frame of the upper wheel, on the loft floor, and of the lower one, in the bucket
for x in (cx - 0.09, cx + 0.09):
    c.box((x - 0.02, cy - 0.03, LOFT - 0.05), (x + 0.02, cy + 0.03, HIGH_AXLE + 0.04), colour=(150, 120, 95))
    c.bar((x, cy - 0.25, LOFT), (x, cy, LOFT + 0.9), 0.018, (150, 120, 95))
c.bar((cx - 0.12, cy, HIGH_AXLE), (cx + 0.12, cy, HIGH_AXLE), 0.012, IRON, 'metalic_64')
c.bar((cx - 0.24, cy, LOW_AXLE), (cx + 0.24, cy, LOW_AXLE), 0.012, IRON, 'metalic_64')
# the zinc bucket, with what has arrived
c.m.vessel((cx, cy, F), 0.36, 0.2, 0.245, 0.2, ZINC, (110, 112, 116), 'metalic_64', sides=12)
for n, (dx, dy, dz) in enumerate([(d * math.cos(a), d * math.sin(a), dz) for count, d, dz in ((11, 0.185, 0.0), (7, 0.11, 0.022),
                                  (4, 0.045, 0.05)) for a, dz in ((k * 6.283 / count + dz * 9, dz) for k in range(count))]):
    marble(c, (cx + dx, cy + dy, F + 0.235 + dz), RAINBOW[n % 6], 0.038)
for side in (-1, 1):
    c.bar((cx + side * 0.247, cy, F + 0.33), (cx + side * 0.2, cy + 0.16, F + 0.44), 0.008, IRON, 'metalic_64')
c.bar((cx + 0.2, cy + 0.16, F + 0.44), (cx - 0.2, cy + 0.16, F + 0.44), 0.008, IRON, 'metalic_64')
c.m.solid((cx - 0.25, cy - 0.25, F), (cx + 0.25, cy + 0.25, 3.0))
c.m.solid((cx - 0.18, cy - 0.22, LOFT), (cx + 0.18, cy + 0.22, LOFT + 1.6))
c.done()


def wheel(name, centre, radius, light, speed, spokes=6, texture='metalic_64'):
    """A wheel that turns about the x axis of the barn, as a model of its own."""
    m = flat.Model(p)
    rim = [(math.cos(2 * math.pi * k / 12), math.sin(2 * math.pi * k / 12)) for k in range(12)]
    uv = lambda pts: pts[:, 1:] * 3
    for x in (-0.022, 0.022):
        for (a0, b0), (a1, b1) in zip(rim, rim[1:] + rim[:1]):
            q = [(x, a0 * radius, b0 * radius), (x, a1 * radius, b1 * radius), (x, a1 * radius * 0.82, b1 * radius * 0.82),
                 (x, a0 * radius * 0.82, b0 * radius * 0.82)]
            for f in (1, -1):
                m.face(q, (f, 0, 0), texture, uv, light)
        for k in range(spokes):
            a = 2 * math.pi * k / spokes
            u, v = np.array((0, math.cos(a), math.sin(a))), np.array((0, -math.sin(a), math.cos(a))) * 0.012
            q = [np.array((x, 0, 0)) - v, u * radius * 0.86 - v + (x, 0, 0), u * radius * 0.86 + v + (x, 0, 0), np.array((x, 0, 0)) + v]
            for f in (1, -1):
                m.face(q, (f, 0, 0), texture, uv, light)
    thing = p.make([dff.merge(m.parts())], centre, name=name)
    moving.turn(p, thing, 'x', speed)
    return thing


p.texture('metalic_64', like=('contachou1_lae2', 'metalic_64'))
p.texture('mr_paddle', Image.new('RGB', (16, 16), (236, 106, 22)), plain=True)
wheel('ar_marble_wheel_lo', (cx, cy, LOW_AXLE), WHEEL, (110, 80), 38)
wheel('ar_marble_wheel_hi', (cx, cy, HIGH_AXLE), WHEEL, (110, 80), 38)

wheel('ar_marble_clock', (X1 - 0.26, -0.95, 1.04), 0.12, (178, 126), 90, spokes=8, texture='mr_paddle')

# ---------------------------------------------------------------------------------------------- the furniture that he made
h_ = Kit('wood')
WOODC = (215, 180, 140)


def table(k, x, y, lx, ly, z, high, colour):
    k.box((x - lx / 2, y - ly / 2, z + high - 0.05), (x + lx / 2, y + ly / 2, z + high), colour=colour)
    for dx in (-1, 1):
        for dy in (-1, 1):
            a, b = x + dx * (lx / 2 - 0.08), y + dy * (ly / 2 - 0.08)
            k.box((a - 0.03, b - 0.03, z), (a + 0.03, b + 0.03, z + high - 0.05), colour=colour, skip='zZ')
    k.m.solid((x - lx / 2, y - ly / 2, z), (x + lx / 2, y + ly / 2, z + high))


def chair(k, x, y, heading, colour, z=F):
    """A painted wooden chair of our own. heading: where the person on it looks, degrees in the barn."""
    a = math.radians(heading)
    f, side = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
    at = lambda u, v, w: np.array((x, y, z)) + side * u + f * v + (0, 0, w)

    def block_(u0, u1, v0, v1, w0, w1):
        q = [at(u0, v0, 0), at(u1, v0, 0), at(u1, v1, 0), at(u0, v1, 0)]
        k.quad([p_ + (0, 0, w1) for p_ in q], colour=colour, out=(0, 0, 1))
        k.quad([p_ + (0, 0, w0) for p_ in q], colour=colour, out=(0, 0, -1))
        for i in range(4):
            four = [q[i] + (0, 0, w0), q[(i + 1) % 4] + (0, 0, w0), q[(i + 1) % 4] + (0, 0, w1), q[i] + (0, 0, w1)]
            k.quad(four, colour=colour, out=np.mean(four, 0) - at((u0 + u1) / 2, (v0 + v1) / 2, (w0 + w1) / 2))

    block_(-0.22, 0.22, -0.21, 0.22, 0.42, 0.46)
    for u in (-0.19, 0.19):
        block_(u - 0.022, u + 0.022, 0.15, 0.194, 0.0, 0.42)
        block_(u - 0.022, u + 0.022, -0.21, -0.166, 0.0, 0.93)
    block_(-0.17, 0.17, -0.205, -0.175, 0.76, 0.90)
    block_(-0.17, 0.17, -0.20, -0.18, 0.60, 0.66)
    back = [at(u, v, 0) for u in (-0.22, 0.22) for v in (-0.21, -0.17)]
    k.m.solid(np.min(back, 0) + (0, 0, 0.46), np.max(back, 0) + (0, 0, 0.93))
    corners = [at(u, v, 0) for u in (-0.23, 0.23) for v in (-0.22, 0.23)]
    k.m.solid(np.min(corners, 0), np.max(corners, 0) + (0, 0, 0.46))


# the table under the lamp, and its chairs
table(h_, TABLE[0], TABLE[1], 1.2, 0.7, F, 0.75, WOODC)
chair(h_, TABLE[0], TABLE[1] + 0.84, 270, (90, 130, 150))
chair(h_, TABLE[0], TABLE[1] - 0.86, 90, (170, 70, 55))
for dx, dy, rgb in ((0.42, 0.25, (232, 228, 214)), (0.42, -0.27, (90, 120, 150))):    # two cups
    h_.m.vessel((TABLE[0] + dx, TABLE[1] + dy, F + 0.75), 0.09, 0.034, 0.042, 0.065, rgb, (90, 55, 35), 'cj_white_wall2', sides=8)
h_.box((TABLE[0] - 0.55, TABLE[1] - 0.3, F + 0.752), (TABLE[0] - 0.25, TABLE[1] - 0.05, F + 0.765), 'cj_white_wall2', (225, 215, 190))
# the lamp: a green shade on a long cord, with the run around it
lx, ly = TABLE
h_.bar((lx, ly, 2.28), (lx, ly, 3.09), 0.008, (40, 40, 40), 'metalic_64')
h_.m.rod((lx, ly, 2.06), (lx, ly, 2.28), 0.22, 'cj_white_wall2', (70, 120, 90), 12, caps=False, end_radius=0.06, inside=True)
h_.quad([(lx + 0.17 * math.cos(a), ly + 0.17 * math.sin(a), 2.09) for a in np.arange(10) * math.pi / 5], 'cj_white_wall2',
        (255, 240, 190), out=(0, 0, -1), light=1.38)

# the chest of drawers for the marbles, by colour, against the wall to the bedroom
CH = (9.5, 10.6)
h_.box((CH[0], PART_N, F), (CH[1], PART_N + 0.45, F + 0.86), colour=(180, 140, 105), solid=True, skip='z')
for i, (name, rgb) in enumerate(COLOURS):
    col_, row = i % 2, i // 2
    x0, z0 = CH[0] + 0.04 + col_ * 0.53, F + 0.08 + row * 0.24
    open_ = 0.26 if i == 4 else 0.0
    front = PART_N + 0.452 + open_
    if open_:                                          # one drawer stands open, with its marbles
        h_.box((x0, PART_N + 0.45, z0), (x0 + 0.49, front, z0 + 0.03), colour=(160, 125, 95))
        h_.box((x0, PART_N + 0.45, z0 + 0.13), (x0 + 0.49, front, z0 + 0.145), colour=(96, 74, 58))
        for x in (x0, x0 + 0.47):
            h_.box((x, PART_N + 0.45, z0), (x + 0.02, front, z0 + 0.17), colour=(160, 125, 95))
        for a in range(7):
            for b in range(2):
                marble(h_, (x0 + 0.06 + a * 0.062, PART_N + 0.52 + b * 0.09, z0 + 0.17), rgb, 0.032)
    h_.box((x0, front - 0.02, z0), (x0 + 0.49, front, z0 + 0.2), colour=(215, 175, 130))
    h_.sheet(name, (x0 + 0.245, front + 0.002, z0 + 0.12), (0, 1, 0), 0.19, 0.06)
for i, x in enumerate((9.65, 9.9, 10.15, 10.4)):       # jars of marbles on top
    h_.m.vessel((x, PART_N + 0.2, F + 0.86), 0.09, 0.055, 0.062, 0.075, (200, 215, 215), COLOURS[i][1], 'cj_white_wall2', sides=8)
    for k in range(6):
        a = k * 1.1
        marble(h_, (x + 0.032 * math.cos(a), PART_N + 0.2 + 0.032 * math.sin(a), F + 0.945), COLOURS[i][1])
    marble(h_, (x, PART_N + 0.2, F + 0.965), COLOURS[i][1])

# the kitchen cupboard that the run goes through
CY0, CY1, CXF = 3.45, 4.65, 14.14
for y in (CY0, CY1):
    wall(h_, 1, y, (CXF, X1), F, 2.2, -1 if y == CY0 else 1, 'cj_wood1', WOODC, solid=False)
    for f in (1, -1):
        wall(h_, 1, y, (CXF, X1), 2.4, 2.52, f, 'cj_wood1', WOODC, solid=False)
    for f in (1, -1):
        wall(h_, 1, y, (CXF, 14.29), 2.2, 2.4, f, 'cj_wood1', WOODC, solid=False)
        wall(h_, 1, y, (14.46, X1), 2.2, 2.4, f, 'cj_wood1', WOODC, solid=False)
    wall(h_, 1, y, (CXF, X1), F, 2.2, 1 if y == CY0 else -1, 'cj_wood1', (170, 140, 110), solid=False)
h_.box((CXF, CY0, 2.52), (X1, CY1, 2.56), colour=WOODC)
h_.box((CXF, CY0, F), (X1, CY1, F + 0.85), colour=(185, 150, 115), skip='z')
for y in (CY0 + 0.06, (CY0 + CY1) / 2 + 0.02):
    h_.box((CXF - 0.02, y, F + 0.1), (CXF, y + 0.52, F + 0.78), colour=(225, 190, 150), skip='X')
    h_.box((CXF - 0.04, y + 0.42, F + 0.42), (CXF - 0.02, y + 0.46, F + 0.47), 'metalic_64', (190, 160, 90))
for z in (F + 1.25, F + 1.68):
    h_.box((CXF + 0.04, CY0, z), (X1, CY1, z + 0.03), colour=WOODC)
    for i in range(5):
        y = CY0 + 0.16 + i * 0.22
        ring = [(X1 - 0.04, y + 0.1 * math.cos(a), z + 0.135 + 0.1 * math.sin(a)) for a in np.arange(10) * math.pi / 5]
        h_.quad(ring, 'cj_white_wall2', ((232, 228, 214), (120, 150, 180))[i % 2], out=(-1, 0, 0))
    for i in range(3):
        h_.m.vessel((CXF + 0.16, CY0 + 0.25 + i * 0.34, z + 0.03), 0.09, 0.036, 0.042, 0.05, (232, 228, 214), (200, 190, 170),
                    'cj_white_wall2', sides=8)
h_.m.solid((CXF, CY0, F), (X1, CY1, 2.55))

# the clock on the east wall: its pendulum is a little wheel under the run, that the marbles push round
kx, ky = X1, -0.95
h_.box((X1 - 0.09, ky - 0.21, F + 1.36), (X1, ky + 0.21, F + 2.06), colour=(150, 100, 70), skip='X')
h_.sheet('clock', (X1 - 0.092, ky, F + 1.73), (-1, 0, 0), 0.36, 0.36)
h_.bar((X1 - 0.06, ky, F + 1.36), (X1 - 0.23, ky, 1.05), 0.009, (90, 80, 70), 'metalic_64')

# the chart and the plans on the walls
h_.sheet('chart', (12.36, PART_N + 0.012, F + 1.7), (0, 1, 0), 0.96, 1.28)
h_.sheet('plan', (11.0, PART_N + 0.012, F + 1.52), (0, 1, 0), 0.68, 0.51, turned=-1.5)
h_.sheet('plan', (X0 + 0.012, -1.7, LOFT + 1.55), (1, 0, 0), 1.3, 0.98)
h_.sheet('lift', (X0 + 0.012, 0.0, LOFT + 1.5), (1, 0, 0), 0.8, 0.59, turned=3)
h_.sheet('lift', (X1 - 0.012, -1.45, LOFT + 1.45), (-1, 0, 0), 0.66, 0.48, turned=-3)

# the sign at the door, outside and inside
h_.sheet('duck', (XOUT + 0.02, (DOOR[0] + DOOR[1]) / 2, F + 2.3), (1, 0, 0), 0.46, 0.196)
h_.sheet('duck', (X1 - 0.014, (DOOR[0] + DOOR[1]) / 2 + 0.83, F + 1.65), (-1, 0, 0), 0.4, 0.17, turned=4)

# his cap and coat on pegs by the door
COAT, COAT_DARK = (46, 50, 66), (32, 34, 46)
CLOTH = 'mr_cloth'                                    # a plain weave
weave = np.random.default_rng(7).normal(0, 9, (64, 64)) + 200 + 10 * (np.indices((64, 64)).sum(0) % 2)
p.texture(CLOTH, Image.fromarray(np.dstack([weave.clip(0, 255).astype(np.uint8)] * 3)), plain=True)
for y in (2.82, 3.2):
    h_.bar((X1, y, F + 1.72), (X1 - 0.11, y, F + 1.75), 0.014, (130, 95, 70))
h_.m.rod((X1 - 0.11, 2.82, F + 1.74), (X1 - 0.11, 2.82, F + 1.84), 0.1, CLOTH, COAT, 10, end_radius=0.085)
h_.box((X1 - 0.27, 2.75, F + 1.74), (X1 - 0.19, 2.89, F + 1.755), texture=CLOTH, colour=COAT_DARK)
for z0, z1, w0, w1, d in ((0.72, 1.3, 0.23, 0.18, 0.1), (1.3, 1.62, 0.18, 0.21, 0.11), (1.62, 1.72, 0.21, 0.05, 0.08)):
    front = [(X1 - d, 3.2 - w0, F + z0), (X1 - d, 3.2 + w0, F + z0), (X1 - d, 3.2 + w1, F + z1), (X1 - d, 3.2 - w1, F + z1)]
    h_.quad(front, CLOTH, COAT, out=(-1, 0, 0))
    for a_, b_, f in ((0, 3, -1), (1, 2, 1)):
        h_.quad([front[a_], front[b_], (X1, front[b_][1], front[b_][2]), (X1, front[a_][1], front[a_][2])], texture=CLOTH, colour=COAT_DARK, out=(0, f, 0))
for side in (-1, 1):
    h_.bar((X1 - 0.11, 3.2 + side * 0.2, F + 1.58), (X1 - 0.1, 3.2 + side * 0.25, F + 0.98), 0.045, COAT_DARK, CLOTH, sides=6, caps=True)
for z in (1.0, 1.18, 1.36):
    h_.box((X1 - 0.125, 3.19, F + z), (X1 - 0.11, 3.215, F + z + 0.025), 'metalic_64', (210, 180, 100))
h_.done()

# ---------------------------------------------------------------------------------------------- the bedroom
b = Kit('bedroom')
bed_ = b.s.game(1794, 12.1, -5.3, F, spin=-111)     # it had to make room, and stands crooked
b.s.solid_game(bed_, 12.1, -5.3, 0.55)
# the night stand with the egg cup, and the one marble that never runs
NX, NY = 9.55, -6.35
b.box((NX - 0.26, NY - 0.22, F + 0.52), (NX + 0.26, NY + 0.22, F + 0.56), colour=(190, 145, 110))
b.box((NX - 0.23, NY - 0.19, F + 0.34), (NX + 0.23, NY + 0.19, F + 0.52), colour=(160, 120, 90))
for dx in (-0.22, 0.22):
    for dy in (-0.18, 0.18):
        b.box((NX + dx - 0.02, NY + dy - 0.02, F), (NX + dx + 0.02, NY + dy + 0.02, F + 0.34), colour=(160, 120, 90), skip='zZ')
b.m.solid((NX - 0.26, NY - 0.22, F), (NX + 0.26, NY + 0.22, F + 0.56))
b.m.rod((NX, NY, F + 0.56), (NX, NY, F + 0.575), 0.032, 'cj_white_wall2', (232, 228, 214), 10, end_radius=0.012)
b.m.vessel((NX, NY, F + 0.575), 0.05, 0.012, 0.032, 0.022, (232, 228, 214), (200, 195, 180), 'cj_white_wall2', sides=10)
marble(b, (NX, NY, F + 0.625), (90, 190, 200), 0.026)
b.quad([(NX - 0.09, NY + 0.07, F + 0.562), (NX + 0.09, NY + 0.07, F + 0.562), (NX + 0.09, NY + 0.14, F + 0.562),
        (NX - 0.09, NY + 0.14, F + 0.562)], 'mr_paper', out=(0, 0, 1), light=1.15,
       uv=[(x / 1024, y / 1024) for x, y in ((1024, 384), (684, 384), (684, 512), (1024, 512))])
# the wardrobe at the west wall, lower than the run
b.box((X0, -5.6, F), (X0 + 0.55, -4.4, F + 1.9), colour=(170, 125, 95), skip='zx', solid=True)
for y in (-5.57, -4.99):
    b.box((X0 + 0.55, y, F + 0.08), (X0 + 0.565, y + 0.56, F + 1.84), colour=(205, 160, 120), skip='x')
for y in (-5.07, -4.91):
    b.box((X0 + 0.565, y, F + 1.0), (X0 + 0.585, y + 0.03, F + 1.12), 'metalic_64', (190, 160, 90))
chair(b, 7.45, -3.55, 315, (100, 130, 90))
table(b, 8.0, -3.95, 0.6, 0.6, F, 0.72, (200, 165, 125))
b.m.vessel((8.05, -3.95, F + 0.72), 0.06, 0.03, 0.055, 0.035, (90, 120, 150), (150, 150, 155), 'cj_white_wall2', sides=8)
b.quad([(9.5, -5.2, F + 0.005), (11.0, -5.2, F + 0.005), (11.0, -4.0, F + 0.005), (9.5, -4.0, F + 0.005)], 'ah_bantisto',
       out=(0, 0, 1), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
def framed_print(x, y, z, facing, width, height, cutname=None):
    side = np.array((0.0, width / 2 + 0.03, height / 2 + 0.03))
    b.box((min(x, x - facing * 0.03), y - side[1], z - side[2]), (max(x, x - facing * 0.03), y + side[1], z + side[2]),
          colour=(110, 72, 48))
    at_ = x + facing * 0.002
    if cutname:
        b.sheet(cutname, (at_, y, z), (facing, 0, 0), width, height)
    else:
        q = [(at_, y - facing * width / 2, z - height / 2), (at_, y + facing * width / 2, z - height / 2),
             (at_, y + facing * width / 2, z + height / 2), (at_, y - facing * width / 2, z + height / 2)]
        b.m.face(q, (facing, 0, 0), 'mr_photo', uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.15)


framed_print(X1 - 0.03, -5.7, F + 1.5, -1, 0.5, 0.38)
framed_print(X1 - 0.03, -4.55, F + 1.5, -1, 0.4, 0.3)
framed_print(X0 + 0.03, -6.3, F + 1.5, 1, 0.66, 0.5, 'plan')
# the picture that the run goes through: the photo of his old engine, with a hole in it
PX, PY, PZ = 10.6, PART - 0.025, 2.12
half_w, half_h = 0.55, 0.36
hole_ = (10.47, 10.74, 2.05, 2.265)


def framed(x0, x1, z0, z1):
    u = lambda x: (PX + half_w - x) / (2 * half_w)         # read from the south
    v = lambda z: (PZ - 0.14 + half_h - z) / (2 * half_h)
    q = [(x0, PY, z0), (x1, PY, z0), (x1, PY, z1), (x0, PY, z1)]
    b.m.face(q, (0, -1, 0), 'mr_photo', uv=[(1 - u(a), v(c_)) for a, _, c_ in q], light=1.15)


Z0, Z1 = PZ - 0.14 - half_h, PZ - 0.14 + half_h
for x0, x1, z0, z1 in ((PX - half_w, hole_[0], Z0, Z1), (hole_[1], PX + half_w, Z0, Z1), (hole_[0], hole_[1], Z0, hole_[2]),
                       (hole_[0], hole_[1], hole_[3], Z1)):
    if z1 > z0:
        framed(x0, x1, z0, z1)
for low, high in (((PX - half_w - 0.05, PY - 0.02, Z0 - 0.05), (PX + half_w + 0.05, PART, Z0)),
                  ((PX - half_w - 0.05, PY - 0.02, Z1), (PX + half_w + 0.05, PART, Z1 + 0.05)),
                  ((PX - half_w - 0.05, PY - 0.02, Z0), (PX - half_w, PART, Z1)),
                  ((PX + half_w, PY - 0.02, Z0), (PX + half_w + 0.05, PART, Z1))):
    b.box(low, high, colour=(120, 80, 50))
b.done()

# ---------------------------------------------------------------------------------------------- the loft
a = Kit('loft')
# the work bench under the window, with what he files and glues
a.box((13.95, -0.85, LOFT + 0.68), (14.6, 0.95, LOFT + 0.73), colour=(200, 160, 120))
for x in (14.0, 14.55):
    for y in (-0.8, 0.9):
        a.box((x - 0.035, y - 0.035, LOFT), (x + 0.035, y + 0.035, LOFT + 0.68), colour=(150, 120, 95), skip='zZ')
a.m.solid((13.95, -0.85, LOFT), (14.6, 0.95, LOFT + 0.73))
for y, rgb in ((-0.65, (170, 60, 50)), (-0.45, (70, 110, 150)), (-0.25, (200, 170, 70))):
    a.m.vessel((14.42, y, LOFT + 0.73), 0.12, 0.05, 0.05, 0.09, rgb, (150, 150, 155), 'metalic_64', sides=8)
for y0 in (0.15, 0.27, 0.39):                             # spare lengths of channel
    a.box((14.02, y0, LOFT + 0.73), (14.55, y0 + 0.06, LOFT + 0.75), colour=(214, 172, 112))
a.box((14.1, -0.1, LOFT + 0.73), (14.4, 0.04, LOFT + 0.76), 'metalic_64', (120, 122, 126))
a.box((14.05, 0.6, LOFT + 0.73), (14.25, 0.85, LOFT + 0.81), 'metalic_64', (80, 110, 90))
# his stool
a.box((13.35, 0.05, LOFT + 0.42), (13.69, 0.39, LOFT + 0.46), colour=(100, 130, 90))
for x in (13.39, 13.65):
    for y in (0.09, 0.35):
        a.bar((x, y, LOFT), (x, y, LOFT + 0.42), 0.022, (100, 130, 90))
# under the slopes: a long chest, shelves with tins, crates, a railway lantern
for x0, x1, y0, y1, high, rgb in ((8.4, 9.9, -4.3, -3.7, 0.5, (90, 115, 90)), (10.4, 11.1, -4.35, -3.75, 0.42, (180, 145, 110)),
                                  (10.5, 11.0, -4.3, -3.8, 0.72, (165, 130, 100)), (8.5, 9.2, 3.7, 4.35, 0.55, (180, 145, 110)),
                                  (12.9, 14.3, 3.55, 4.15, 0.48, (120, 80, 60))):
    a.box((x0, y0, LOFT - 0.15), (x1, y1, LOFT + high), colour=rgb, solid=True)
    a.box((x0 - 0.01, y0 - 0.01, LOFT + high - 0.09), (x1 + 0.01, y1 + 0.01, LOFT + high - 0.06), 'metalic_64', (110, 105, 100), skip='zZ')
for z in (0.45, 0.9):
    a.box((11.5, -3.75, LOFT + z), (13.2, -3.45, LOFT + z + 0.03), colour=(170, 135, 105))
    for i in range(7):
        x = 11.64 + i * 0.23
        a.m.rod((x, -3.6, LOFT + z + 0.03), (x, -3.6, LOFT + z + 0.2), 0.075, 'metalic_64',
                ((160, 60, 50), (70, 100, 140), (190, 160, 80), (110, 130, 100))[(i + int(z * 4)) % 4], 8)
for x in (11.52, 13.18):
    a.box((x - 0.02, -3.75, LOFT - 0.1), (x + 0.02, -3.45, LOFT + 0.95), colour=(150, 120, 95), skip='z')
a.m.solid((11.5, -3.77, LOFT), (13.2, -3.43, LOFT + 1.15))
LX, LY = 9.0, -4.0                                       # the lantern on the long chest
a.m.rod((LX, LY, LOFT + 0.5), (LX, LY, LOFT + 0.54), 0.09, 'metalic_64', (60, 62, 60), 10)
a.m.rod((LX, LY, LOFT + 0.54), (LX, LY, LOFT + 0.72), 0.065, 'cj_white_wall2', (200, 70, 50), 10, caps=False)
a.m.rod((LX, LY, LOFT + 0.72), (LX, LY, LOFT + 0.79), 0.085, 'metalic_64', (60, 62, 60), 10, end_radius=0.03)
# a signal arm of the railway, leaning on the wall across the barn
a.bar((6.75, 1.7, LOFT), (6.68, 1.7, LOFT + 2.1), 0.035, (90, 90, 95), 'metalic_64')
a.box((6.69, 1.72, LOFT + 1.75), (6.73, 2.65, LOFT + 1.95), 'cj_white_wall2', (170, 45, 35))
a.box((6.731, 2.3, LOFT + 1.75), (6.735, 2.42, LOFT + 1.95), 'cj_white_wall2', (232, 228, 214))
# rolls of old plans, standing in a crate
a.box((9.85, 3.5, LOFT - 0.1), (10.45, 4.0, LOFT + 0.22), colour=(150, 115, 90))
a.m.solid((9.8, 3.45, LOFT - 0.1), (10.5, 4.05, LOFT + 0.9))
for i in range(9):
    x, y = 9.95 + (i % 3) * 0.19, 3.6 + (i // 3) * 0.15
    a.m.rod((x, y, LOFT), (x + rng.uniform(-0.06, 0.06), y + rng.uniform(-0.05, 0.05), LOFT + rng.uniform(0.55, 0.85)), 0.038,
            'cj_white_wall2', (222, 210, 178), 6)
# a new piece that he is still trying out, on two trestles
for x, z in ((8.7, 0.62), (10.6, 0.50)):
    for y in (2.75, 3.05):
        a.bar((x, y, LOFT - 0.02), (x, 2.9, LOFT + z), 0.02, (150, 120, 95))
    a.bar((x, 2.8, LOFT + z), (x, 3.0, LOFT + z), 0.02, (150, 120, 95), caps=True)
trial = np.array([(8.55 + 0.3 * i, 2.9, LOFT + 0.66 - 0.0189 * i) for i in range(8)])
channel(a, trial, [(244, 188, 20)] * len(trial))
for i, t_ in enumerate((0.2, 1.5)):
    marble(a, (8.55 + t_, 2.9, LOFT + 0.69 - 0.063 * t_), COLOURS[i + 1][1])
a.m.solid((8.55, 2.7, LOFT), (10.65, 3.1, LOFT + 0.7))
a.quad([(9.0, -2.0, LOFT + 0.012), (11.8, -2.0, LOFT + 0.012), (11.8, -0.2, LOFT + 0.012), (9.0, -0.2, LOFT + 0.012)], 'ah_bantisto',
       out=(0, 0, 1), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
# the loft lamp, on a long cord from the ridge
for x, y in ((10.6, -1.4), (13.0, 1.0)):
    a.bar((x, y, LOFT + 2.72), (x, y, roof_at(y)), 0.007, (40, 40, 40), 'metalic_64')
a.done()

# ---------------------------------------------------------------------------------------------- the armchair and the kitchen
g = Kit('living')
CHAIR = (12.55, -1.75)
arm = g.s.game(1755, *CHAIR, F, spin=180)             # it looks north, at the run and the table
g.s.solid_game(arm, *CHAIR, 0.9)
g.quad([(10.0, -1.3, F + 0.005), (13.2, -1.3, F + 0.005), (13.2, 0.45, F + 0.005), (10.0, 0.45, F + 0.005)], 'ah_bantisto',
       out=(0, 0, 1), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
g.done()
def cloth(k, points, rgb, out):
    k.quad(points, 'cj_white_wall2', rgb, out=out, both=True, light=1.15)


# a knitted blanket in stripes, over one arm and over the back of the armchair
d_ = Kit('cloths')
STRIPES = ((196, 42, 34), (244, 188, 20), (30, 104, 208), (240, 236, 224), (28, 158, 72))
for n, rgb in enumerate(STRIPES):
    y0, y1 = -1.74 + n * 0.08, -1.66 + n * 0.08
    cloth(d_, [(12.89, y0, 0.62), (13.13, y0, 0.645), (13.13, y1, 0.645), (12.89, y1, 0.62)], rgb, (0, 0, 1))
    cloth(d_, [(13.13, y0, 0.645), (13.14, y0, 0.27), (13.14, y1, 0.27), (13.13, y1, 0.645)], rgb, (1, 0, 0))
    x0, x1 = 12.18 + n * 0.15, 12.33 + n * 0.15
    cloth(d_, [(x0, -2.265, 1.14), (x1, -2.265, 1.14), (x1, -2.06, 1.125), (x0, -2.06, 1.125)], rgb, (0, 0, 1))

# the tools of the run on a board
d_.box((X1 - 0.03, 4.75, F + 1.05), (X1, 6.05, F + 2.0), colour=(120, 92, 70))
TX = X1 - 0.045
IRON_, HANDLE = (176, 180, 188), (214, 130, 40)
d_.bar((TX, 4.95, F + 1.25), (TX, 4.95, F + 1.72), 0.022, HANDLE, caps=True)                    # a hammer
d_.box((TX - 0.025, 4.86, F + 1.72), (TX + 0.01, 5.06, F + 1.8), 'metalic_64', IRON_)
cloth(d_, [(TX, 5.2, F + 1.3), (TX, 5.34, F + 1.3), (TX, 5.27, F + 1.82), (TX, 5.22, F + 1.82)], IRON_, (-1, 0, 0))   # a saw
d_.box((TX - 0.015, 5.18, F + 1.2), (TX + 0.01, 5.36, F + 1.31), colour=HANDLE)
for side in (-1, 1):                                                                       # pliers
    d_.bar((TX, 5.56 + side * 0.07, F + 1.3), (TX, 5.56 - side * 0.03, F + 1.62), 0.014, (196, 42, 34), caps=True)
    d_.bar((TX, 5.56 - side * 0.03, F + 1.62), (TX, 5.56 - side * 0.012, F + 1.76), 0.012, IRON_, 'metalic_64', caps=True)
d_.box((TX - 0.01, 5.78, F + 1.2), (TX + 0.01, 5.86, F + 1.86), colour=(244, 188, 20))            # a rule
for z in (1.3, 1.4, 1.5, 1.6, 1.7, 1.8):
    d_.box((TX - 0.014, 5.78, F + z), (TX - 0.009, 5.82, F + z + 0.008), colour=(40, 36, 30))

# his hand lamp from the railway, on a hook
LH = (X1 - 0.13, 6.3, F + 1.78)
d_.bar((X1, LH[1], LH[2] + 0.28), (LH[0], LH[1], LH[2] + 0.28), 0.01, (90, 88, 90), 'metalic_64', caps=True)
for z0, z1, radius, rgb in ((0.0, 0.035, 0.08, (52, 56, 58)), (0.035, 0.17, 0.062, (240, 70, 40)), (0.17, 0.22, 0.078, (52, 56, 58))):
    d_.m.rod((LH[0], LH[1], LH[2] + z0), (LH[0], LH[1], LH[2] + z1), radius, 'cj_white_wall2', rgb, 8)
for side in (-0.06, 0.06):
    d_.bar((LH[0], LH[1] + side, LH[2] + 0.22), (LH[0], LH[1], LH[2] + 0.28), 0.008, (90, 88, 90), 'metalic_64')

# the bed has a quilt in patches and a wooden end
HEAD = np.array((0.934, -0.357, 0.0))
ACROSS = np.array((0.357, 0.934, 0.0))
bed_points = np.vstack([p.original.local(bed_.world(q.v)) for q in bed_.parts])
pillows = np.vstack([p.original.local(bed_.world(q.v[np.unique(q.t[q.mat == i])])) for q in bed_.parts
                     for i, m in enumerate(q.materials) if 'pillow' in m['texture'].lower()])
h0, h1 = (bed_points @ HEAD).min(), (pillows @ HEAD).min()
u0, u1 = (bed_points @ ACROSS).min(), (bed_points @ ACROSS).max()
at_bed = lambda h, u, z: HEAD * h + ACROSS * u + (0, 0, z)
PATCHES = ((180, 60, 54), (222, 170, 62), (70, 110, 160), (232, 224, 204), (86, 134, 90), (150, 84, 130))
for i in range(5):
    for j in range(5):
        a, b_ = h0 + 0.04 + (h1 - h0 - 0.04) * i / 5, h0 + 0.04 + (h1 - h0 - 0.04) * (i + 1) / 5
        c_, e_ = u0 + (u1 - u0) * j / 5, u0 + (u1 - u0) * (j + 1) / 5
        cloth(d_, [at_bed(a, c_, 0.805), at_bed(b_, c_, 0.805), at_bed(b_, e_, 0.805), at_bed(a, e_, 0.805)],
              PATCHES[(i * 2 + j * 3) % 6], (0, 0, 1))
    for u, side in ((u0 - 0.012, -1), (u1 + 0.012, 1)):
        a, b_ = h0 + (h1 - h0) * i / 5, h0 + (h1 - h0) * (i + 1) / 5
        cloth(d_, [at_bed(a, u, 0.805), at_bed(b_, u, 0.805), at_bed(b_, u, 0.5), at_bed(a, u, 0.5)], PATCHES[(i + side) % 6],
              ACROSS * side)


def slab(k, h_from, h_to, u_from, u_to, z0, z1, rgb):
    q = [at_bed(h_from, u_from, 0), at_bed(h_to, u_from, 0), at_bed(h_to, u_to, 0), at_bed(h_from, u_to, 0)]
    middle = at_bed((h_from + h_to) / 2, (u_from + u_to) / 2, (z0 + z1) / 2)
    for i in range(4):
        four = [q[i] + (0, 0, z0), q[(i + 1) % 4] + (0, 0, z0), q[(i + 1) % 4] + (0, 0, z1), q[i] + (0, 0, z1)]
        k.quad(four, colour=rgb, out=np.mean(four, 0) - middle)
    k.quad([v + (0, 0, z1) for v in q], colour=rgb, out=(0, 0, 1))


middle_u = (u0 + u1) / 2
slab(d_, h0 - 0.05, h0, u0, u1, 0.34, 0.84, (176, 120, 78))
for a, b_ in ((u0 + 0.1, middle_u - 0.06), (middle_u + 0.06, u1 - 0.1)):                # two panels
    slab(d_, h0 - 0.065, h0 - 0.05, a, b_, 0.44, 0.74, (120, 76, 50))
slab(d_, h0 - 0.08, h0 + 0.02, u0 - 0.05, u1 + 0.05, 0.84, 0.9, (110, 70, 46))
for u in (u0 - 0.04, u1 + 0.04):
    d_.bar(at_bed(h0 - 0.03, u, F), at_bed(h0 - 0.03, u, 0.98), 0.045, (110, 70, 46), sides=6, caps=True)
# the quilt and the wooden end are as solid as the bed
for h in np.arange(h0, h1, 0.3):
    for u in np.arange(u0, u1, 0.3):
        middle = at_bed(min(h + 0.15, h1 - 0.1), min(u + 0.15, u1 - 0.1), 0)
        d_.m.solid((middle[0] - 0.14, middle[1] - 0.14, F), (middle[0] + 0.14, middle[1] + 0.14, 0.82))
d_.done()

sets.kitchen(p, (12.22, YN, F), 270, units=('fridge', 'sink', 'unit', 'cooker'), style='green', splash=None, wall_shelf=False, seed=3)
for x, y, top in ((10.0, -4.9, ceil_at(-4.9)), (11.4, 5.0, ceil_at(5.0)), (8.9, 0.9, 3.09)):
    sets.ceiling_lamps(p, (x, y, F), 0, ceiling=top - F, columns=1, style='bulb')
sets.ceiling_lamps(p, (10.6, -1.4, LOFT), 0, ceiling=3.2, columns=1, style='bulb')
sets.ceiling_lamps(p, (13.0, 1.0, LOFT), 0, ceiling=3.2, columns=1, style='bulb')

# ---------------------------------------------------------------------------------------------- what the game needs
ANGLE = math.degrees(math.atan2(barn.rows[0, 1], barn.rows[0, 0]))


def turned_box(x0, y0, x1, y1, z0, z1):
    middle = W((x0 + x1) / 2, (y0 + y1) / 2, z0)
    hx, hy = (x1 - x0) / 2, (y1 - y0) / 2
    return '%.3f,%.3f,%.3f, %.3f,%.3f,%.3f' % (middle[0] - hx, middle[1] - hy, middle[2], middle[0] + hx, middle[1] + hy, middle[2] + z1 - z0)


p.ini = '''[Indoor.MarbleRun]
Box=%s
Rotation=%.2f
Sky=4
Windows=1
''' % (turned_box(X0, YS, XOUT, YN, F - 0.3, 7.2), ANGLE % 180)

# ---------------------------------------------------------------------------------------------- the two old people
life_ = life.Home(p)
for name, x, y, z in (('street', 16.6, 1.7, F), ('door', 13.9, 1.7, F), ('north', 12.4, 2.9, F), ('cook', 13.3, 5.5, F),
                      ('west', 9.3, 2.9, F), ('mid', 9.3, -0.9, F), ('arm', 11.5, -0.9, F), ('bucket', 13.4, -0.85, F),
                      ('hall', 8.5, -2.1, F), ('in', 8.5, -3.2, F), ('bed', 9.2, -3.4, F), ('south', 11.8, 0.15, F), ('head', 12.4, 2.05, F), ('foot', 8.6, 5.3, F), ('bedside', 10.2, -5.3, F), ('stairfoot', 7.2, 5.1, F),
                      ('stairhead', 7.2, -1.1, LOFT), ('loft', 9.4, -1.7, LOFT), ('bench', 12.9, -0.9, LOFT)):
    life_.point(name, x, y, z)
life_.link('street', 'door', 'north', 'west', 'mid', 'arm', 'bucket')
life_.link('north', 'cook')
life_.link('mid', 'hall', 'in', 'bed', 'bedside')
life_.link('west', 'foot', 'stairfoot', 'stairhead', 'loft', 'bench')
life_.link('arm', 'south')
life_.link('north', 'head')
life_.spot('watch', 'bucket', (13.45, -1.3), (0.5, -1), 'look', F)
life_.spot('armchair', 'arm', (CHAIR[0], CHAIR[1] + 0.05), (0, 1), 'sit', F, up=0.08)
life_.spot('table', 'south', (TABLE[0], TABLE[1] - 0.86), (0, 1), 'at_table', F, up=0.09)
life_.spot('visit', 'head', (TABLE[0], TABLE[1] + 0.84), (0, -1), 'at_table', F, up=0.09)
life_.spot('cooker', 'cook', (13.3, 5.95), (0, 1), 'stand', F)
life_.spot('bench', 'bench', (13.35, 0.1), (1, 0.1), 'wash', LOFT)
life_.spot('listen', 'west', (9.5, 2.0), (1, -0.4), 'look', F)
life_.spot('sleep', 'bedside', (12.1, -5.3), (-1, 0.25), 'sleep_right', F)
life_.away(27.0, -8.0, 0.0)
life_.away(25.0, 16.0, 0.0)
life_.away_during('CPRACE')
life_.person(161, 'man', {5: 'watch', 7: 'table', 8: 'bench', 12: 'cooker', 13: 'table', 14: 'bench', 16: 'watch', 17: 'armchair',
                          22: 'sleep'})
life_.person(157, 'woman', {15: 'listen', 17: 'visit', 19: 'listen', 20: 'out'})

class Closed:
    """The barn with what we have put into its openings, for the check that nothing of the room sticks out."""
    quads = [((15.0, -2.55, 0.0), (15.0, 2.55, 0.0), (15.0, 2.55, 7.0), (15.0, -2.55, 7.0)),
             ((6.8, 7.52, 0.0), (10.46, 7.52, 0.0), (10.46, 7.52, 2.14), (6.8, 7.52, 2.14)),
             *[((7.4, y, 6.2), (12.45, y, 6.2), (12.45, y, 6.95), (7.4, y, 6.95)) for y in (-2.48, 2.52)]]
    walls = np.array([[W(*q[i]) for i in three] for q in quads for three in ((0, 1, 2), (0, 2, 3))])
    solid = staticmethod(lambda: np.vstack([p.original.solid(), Closed.walls]))
    parts = p.original.parts


p.in_game = Closed
p.street = W(16.6, 1.7, F + 0.5)
at = lambda x, y, z=F: W(x, y, z + 0.5)
p.goals = {'inside the door': at(13.8, 1.7), 'at the table': at(10.9, 2.65), 'at the armchair': at(11.6, -0.8),
           'at the cooker': at(13.2, 5.6), 'at the sink': at(11.7, 5.6), 'at the cupboard': at(13.6, 4.0),
           'in the bedroom': at(9.2, -3.45), 'at the night stand': at(9.6, -5.6), 'at the foot of the stair': at(7.2, 5.1),
           'at the head of the stair': at(7.2, -1.1, LOFT), 'at the bench': at(13.0, -0.7, LOFT), 'under the slope': at(10.5, -2.8, LOFT)}
EYES = [W(x, y, z + 1.62) for x, y, z in ((13.6, 1.7, F), (12.0, 3.0, F), (9.4, 2.5, F), (9.4, -1.0, F), (12.0, -0.8, F), (11.0, 5.5, F),
                                         (8.6, -3.8, F), (11.0, -3.6, F), (13.6, -4.5, F), (7.2, 4.9, F), (7.2, -1.2, LOFT),
                                         (11.5, -1.8, LOFT), (13.0, 0.0, LOFT), (11.0, 3.0, LOFT))]


def shot(eye, target, size=(1600, 1000), fov=80, without_roof=0.0, **options):
    options.setdefault('textures', {'mr_paper': 1024, 'mr_photo': 256, None: 256})
    things = p.things()
    if without_roof:                  # the roof comes down so low that a cut through the whole scene would keep most of it
        low = [cut.part(q, (-20, -10, without_roof), (20, 10, 12)) for q in p.building.parts]
        bare = scene.Thing(p.building.name, p.building.archive, p.building.position, p.building.rows, low, p.building.collision,
                           p.building.number, p.building.quaternion)
        things = [bare if t is p.building else t for t in things]
    return scene.picture(things, W(*eye), W(*target), size, fov=fov, **options)


def views():
    z0 = barn.position[2]
    Z, U = F + 1.65, LOFT + 1.65
    return {
        'from_door': lambda: shot((14.2, 1.7, Z), (9.5, 0.4, 1.4), fov=92),
        'table': lambda: shot((12.9, 3.6, Z + 0.1), (10.4, 0.3, 1.2), fov=75),
        'bucket': lambda: shot((11.9, 0.3, Z), (14.3, -2.2, 0.6), fov=72),
        'armchair': lambda: shot((11.4, 1.9, Z), (12.6, -2.4, 1.0), fov=72),
        'east_wall': lambda: shot((10.2, 0.6, Z), (14.6, 0.4, 1.6), fov=85),
        'kitchen': lambda: shot((9.6, 3.4, Z), (13.2, 6.8, 1.3), fov=85),
        'north_window': lambda: shot((10.6, 3.8, Z), (8.6, 7.0, 1.7), fov=80),
        'cupboard': lambda: shot((12.0, 3.0, Z), (14.4, 4.3, 1.5), fov=70),
        'stair': lambda: shot((10.6, 4.8, Z), (7.5, 0.6, 2.2), fov=85),
        'chest': lambda: shot((10.3, -0.7, F + 1.5), (10.1, -2.5, 0.8), fov=65),
        'chart': lambda: shot((11.7, -0.9, F + 1.6), (11.7, -2.6, 1.75), fov=70),
        'from_west': lambda: shot((8.3, 3.4, Z), (13.0, -1.0, 1.3), fov=92),
        'bedroom': lambda: shot((8.3, -3.1, Z), (12.6, -5.8, 0.8), fov=92),
        'bedroom_back': lambda: shot((13.9, -3.2, Z), (8.0, -5.4, 1.0), fov=92),
        'picture': lambda: shot((10.3, -4.7, F + 1.65), (10.6, -2.7, 1.9), fov=65),
        'egg_cup': lambda: shot((9.6, -5.75, F + 1.15), (NX, NY, F + 0.56), fov=50),
        'loft_up_stair': lambda: shot((7.3, -1.5, U), (11.5, 0.4, LOFT + 1.2), fov=92),
        'loft_bench': lambda: shot((11.4, -1.8, U), (14.3, 0.2, LOFT + 1.0), fov=80),
        'loft_start': lambda: shot((11.2, -1.0, U - 0.2), (13.9, -1.6, 6.0), fov=80),
        'loft_back': lambda: shot((13.6, 0.9, U), (7.0, -0.6, LOFT + 1.0), fov=92),
        'loft_south': lambda: shot((10.4, -1.6, U), (10.4, -4.4, LOFT + 0.3), fov=92),
        'loft_north': lambda: shot((11.0, 0.8, U), (10.6, 4.4, LOFT + 0.3), fov=92),
        'outside_door': lambda: shot((21.0, 1.0, 2.2), (15.0, 0.6, 2.2), fov=70),
        'outside_wide': lambda: shot((27.0, -9.0, 4.0), (10.0, 1.0, 3.0), fov=65),
        'outside_north': lambda: shot((9.6, 13.0, 2.0), (9.0, 7.0, 1.6), fov=65),
        'outside_south': lambda: shot((3.0, -20.0, 5.0), (3.0, 0.0, 3.0), fov=75),
        'from_west_barn': lambda: shot((-4.0, -1.0, 1.7), (6.6, 0.5, 3.0), fov=85),
        'through_window': lambda: shot((17.3, 0.5, 1.65), (11.0, 0.3, 1.2), fov=60),
        'door_close': lambda: shot((13.0, 1.9, 1.6), (14.8, 1.7, 1.3), fov=70),
        'plan': lambda: shot((10.7, -0.05, 17.5), (10.7, 0.0, F), (1600, 1300), fov=54, cut=z0 + 2.3, swings=p),
        'plan_loft': lambda: shot((10.7, -0.05, 18.5), (10.7, 0.0, LOFT), (1600, 1300), fov=50, cut=z0 + LOFT + 1.0, without_roof=LOFT + 0.9),
        'table_above': lambda: shot((TABLE[0], TABLE[1] - 0.02, 3.0), (TABLE[0], TABLE[1], F), fov=90, cut=z0 + 1.45),
        'bedchair_above': lambda: shot((7.7, -3.77, 3.0), (7.7, -3.75, F), fov=60, cut=z0 + 1.5),
        'arm_above': lambda: shot((12.8, -1.62, 3.0), (12.8, -1.6, F), fov=75, cut=z0 + 1.6),
        'stool_above': lambda: shot((13.7, 0.18, LOFT + 2.6), (13.7, 0.2, LOFT), fov=75, cut=z0 + LOFT + 1.2),
    }


def sheets(folder):
    all_ = views()
    progress = Image.new('RGB', (1599, 900))
    for i, name in enumerate(('from_west', 'east_wall', 'loft_up_stair', 'table', 'bedroom_back', 'bucket')):
        picture = all_[name]().crop((207, 0, 1393, 1000)).resize((533, 450), Image.LANCZOS)
        progress.paste(picture, ((i % 3) * 533, (i // 3) * 450))
    progress.save(os.path.join(folder, 'progress.png'))
    plan = Image.new('RGB', (1600, 2600))
    plan.paste(all_['plan'](), (0, 0))
    plan.paste(all_['plan_loft'](), (0, 1300))
    plan.save(os.path.join(folder, 'plan.png'))


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'views':
        folder = os.path.join(p.save(), 'tmp')
        os.makedirs(folder, exist_ok=True)
        for name in sys.argv[2:] or list(views()):
            views()[name]().save(os.path.join(folder, name + '.png'))
    elif sys.argv[1:] == ['sheets']:
        sheets(p.save())
    else:
        print('the run is %.0f m long, from %.2f down to %.2f' % (length, TRACK[0, 2], TRACK[-1, 2]))
        assert (np.diff(TRACK[:, 2]) < 0).all(), 'a marble would stop'
        problems = sets.clashes(p) + p.check(EYES) + checks.inside_out(p.building, p.original)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
