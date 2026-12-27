"""Powertool Paradise and Lovin' a Loan in Angel Pine: two shops in one building that nobody could enter.

The building model holds both. The loan office is in the low western part, behind the window band and the recessed door.
The hardware shop is in the high eastern part, behind the corner front, with a workshop behind it. Everything is laid out in the
frame of the building. The floor of the loan office is 20 cm higher than the floor of the hardware shop, as the pavement is.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import pictures
import scene
import sets
import txd
from place import Place

p = Place('LoanAndToolsAngelPine', 'cw2_photoblock', (-2171, -2417), 18120)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name)

# ---------------------------------------------------------------------------------------------------------------- measures
# Loan office: floor, ceiling, inner walls. The recess of the street door reaches 1 m into the room.
F1, C1 = -0.55, 2.62
LX0, LX1, LY0, LY1 = -4.62, 3.75, -6.27, 6.26
NOTCH_X, NOTCH_Y0, NOTCH_Y1 = -3.62, -4.55, -1.95
BACK_X = 1.20  # the wall to the back office, 10 cm thick
BACK_DOOR = (2.90, 3.79)
# Hardware shop and workshop.
F2, C2 = -0.71, 2.55
HX0, HX1, HY0, HY1 = 4.25, 16.08, -8.92, 3.20
WY0, WY1, WX1 = 3.34, 10.00, 16.55
CHAMFER_A, CHAMFER_B = (14.012, HY0), (HX1, -6.852)  # the inner face of the slanted corner
ARCH = (4.90, 6.30)  # x of the open doorway to the workshop

# ---------------------------------------------------------------------------------------------------------------- textures
p.texture('lt_white', Image.new('RGB', (16, 16), (244, 244, 241)), plain=True)
p.texture('lt_glass', Image.new('RGBA', (16, 16), (170, 200, 205, 45)), plain=True)
W = 'lt_white'

INK, RED, BLUE, PAPER = (35, 30, 28), (170, 35, 30), (25, 45, 105), (232, 224, 200)


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def paper(size, colour=PAPER, seed=1):
    noise = np.random.default_rng(seed).normal(0, 5, (size[1], size[0], 1))
    return Image.fromarray(np.clip(np.array(colour, float) + noise, 0, 255).astype(np.uint8))


def lines(picture, box, rows):
    """rows: (text, size, colour, font), centred in the box, one under the other and spread over its height."""
    d = ImageDraw.Draw(picture)
    x0, y0, x1, y1 = box
    faces = [font(size, name) for _, size, _, name in rows]
    heights = [f.getbbox('Ag$')[3] for f in faces]
    gap = (y1 - y0 - sum(heights)) / (len(rows) + 1)
    assert gap >= 0, 'too many lines for the box: %s' % (rows,)
    y = y0 + gap
    for (text, size, colour, _), f, h in zip(rows, faces, heights):
        width = d.textlength(text, font=f)
        assert width <= 0.9 * (x1 - x0), 'wider than its sign: %s' % text
        d.text(((x0 + x1 - width) / 2, y), text, font=f, fill=colour)
        y += h + gap
    return picture


def sign(name, size, rows, colour=PAPER, seed=1, border=None):
    im = paper(size, colour, seed)
    if border:
        ImageDraw.Draw(im).rectangle([8, 8, size[0] - 9, size[1] - 9], outline=border, width=8)
    lines(im, (0, 0, *size), rows)
    return p.texture(name, im)


def photo(name, eye, target, size, radius=250, lod=False):
    """A view of the game. It takes a while, so it is kept. Delete the file to take it again."""
    path = os.path.join(OUT, 'photos', name + '.png')
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        pictures.photo(eye, target, size, radius=radius, lod=lod).save(path)
    return Image.open(path).convert('RGB')


# Loan office. The posters promise, the small notice says what it costs. One of them jokes.
cash = paper((512, 512), (238, 208, 70), 2)
lines(cash, (0, 0, 512, 512), [('CASH', 150, RED, 'impact'), ('IN 10 MINUTES!', 62, INK, 'impact'), ('No credit? No problem.', 38, INK, 'arialbd'),
                               ('Bad credit? Even better.', 38, RED, 'arialbd')])
p.texture('lt_cash', cash)
dream = paper((512, 512), (242, 240, 230), 3)
dream.paste(photo('dream', (350, -1980, 25), (370, -1850, 8), (480, 300), 500, lod=True), (16, 100))
lines(dream, (0, 0, 512, 100), [('LIVE A LITTLE!', 66, BLUE, 'impact')])
lines(dream, (0, 402, 512, 512), [('Vacation loans from $200', 34, INK, 'arialbd'), ('Pay later. Much later.', 30, INK, 'arial')])
p.texture('lt_dream', dream)
sign('lt_yes', (512, 256), [('WE SAY YES!', 76, RED, 'impact'), ('Your signature is good enough', 30, INK, 'arialbd')], (235, 232, 222), 4, BLUE)
sign('lt_rates', (256, 512), [('NOTICE', 48, INK, 'arialbd'), ('Weekly rate', 26, INK, 'arial'), ('12%', 66, INK, 'arialbd'),
                              ('Late fee $15', 26, INK, 'arial'), ('No refunds on', 26, INK, 'arial'), ('paid interest.', 26, INK, 'arial'),
                              ('Bring two', 26, INK, 'arial'), ('pieces of I.D.', 26, INK, 'arial')], (240, 238, 228), 5)
sign('lt_hours', (256, 256), [('OPEN', 58, RED, 'arialbd'), ('Mon - Fri 9 - 5', 28, INK, 'arialbd'), ('Sat 10 - 1', 28, INK, 'arialbd'),
                              ('Payday open late', 24, INK, 'arial')], (240, 238, 228), 6)
sign('lt_pay', (256, 128), [('PAY HERE', 44, (240, 235, 220), 'arialbd'), ('cash or money order', 20, (240, 235, 220), 'arial')], (40, 60, 100), 7)
form = paper((256, 256), (238, 236, 228), 8)
d = ImageDraw.Draw(form)
d.text((20, 14), 'LOAN APPLICATION', font=font(21), fill=INK)
for i, what in enumerate(('Name', 'Address', 'Employer', 'Wages per week', 'Car (make, year)', 'Reference', 'Amount wanted')):
    d.text((20, 56 + 24 * i), what, font=font(13, 'arial'), fill=INK)
    d.line([(125, 70 + 24 * i), (236, 70 + 24 * i)], fill=(90, 85, 80))
d.text((20, 232), 'Sign here  X ______________', font=font(13, 'arial'), fill=INK)
p.texture('lt_form', form)

# Hardware shop.
sign('lt_keys', (512, 256), [('KEYS CUT', 86, (245, 235, 205), 'impact'), ('while you wait', 40, (245, 235, 205), 'georgiab')], (40, 85, 60), 9)
sign('lt_sharp', (512, 256), [('CHAINS SHARPENED $4', 36, INK, 'comicbd'), ('saws, axes, knives', 36, INK, 'comic'),
                              ('No need to say what for.', 34, RED, 'comic')], (236, 228, 200), 10)
sign('lt_credit', (256, 256), [('NO CREDIT', 40, RED, 'impact'), ('Try the loan', 28, INK, 'comicbd'), ('man next door', 28, INK, 'comicbd')],
     (236, 228, 200), 11)
sign('lt_sale', (512, 256), [('CHAINSAW WEEK', 62, RED, 'impact'), ('All saws $20 off', 46, INK, 'arialbd')], (240, 205, 55), 12)
sign('lt_nails', (512, 128), [('NAILS & SCREWS BY THE POUND', 24, (245, 235, 205), 'arialbd')], (70, 45, 30), 13)
sign('lt_paint', (512, 128), [('PAINT MIXED TO ORDER', 36, (245, 235, 205), 'arialbd')], (35, 60, 100), 14)
sign('lt_rent', (512, 256), [('TOOL RENTAL', 70, BLUE, 'impact'), ('by the day or the week', 36, INK, 'arialbd'), ('Deposit required', 30, INK, 'arial')],
     PAPER, 15, BLUE)
# Cards with paint colours.
chart = paper((256, 512), (240, 238, 232), 16)
d = ImageDraw.Draw(chart)
d.text((30, 14), 'COLORS 1992', font=font(26), fill=INK)
for i, c in enumerate(((168, 48, 40), (214, 120, 40), (226, 190, 70), (110, 140, 70), (56, 110, 100), (60, 90, 150), (110, 70, 120), (150, 110, 75),
                       (200, 185, 150), (120, 130, 135), (230, 225, 205), (60, 55, 50))):
    x, y = 22 + 112 * (i % 2), 64 + 72 * (i // 2)
    d.rectangle([x, y, x + 100, y + 60], fill=c)
p.texture('lt_chart', chart)
calendar = paper((256, 512), (238, 236, 226), 17)
d = ImageDraw.Draw(calendar)
calendar.paste(photo('calendar', (-2260, -2560, 55), (-2170, -2420, 30), (240, 165)), (8, 8))
lines(calendar, (0, 190, 256, 260), [('DECEMBER 1992', 26, RED, 'arialbd')])
for i in range(31):
    d.text((18 + 32 * ((i + 2) % 7), 290 + 34 * ((i + 2) // 7)), str(i + 1), font=font(20), fill=INK)
p.texture('lt_cal', calendar)
# The board for tools: brown hardboard with rows of holes.
board = paper((256, 256), (176, 138, 92), 18)
d = ImageDraw.Draw(board)
for x in range(16, 256, 32):
    for y in range(16, 256, 32):
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(92, 68, 44))
p.texture('lt_board', board, plain=True)
# The front of the cabinet for nails: 9 x 9 small drawers of wood, each with a paper label and a knob.
front = paper((512, 512), (96, 66, 44), 19)
d = ImageDraw.Draw(front)
grain = np.random.default_rng(20)
for i in range(9):
    for j in range(9):
        x, y = 57 * i + 2, 57 * j + 2
        shade = int(grain.integers(-12, 13))
        d.rectangle([x, y, x + 51, y + 51], fill=(158 + shade, 112 + shade, 72 + shade), outline=(70, 46, 30), width=2)
        d.rectangle([x + 11, y + 11, x + 40, y + 23], fill=(228, 220, 192))
        d.line([x + 15, y + 17, x + 36 - int(grain.integers(0, 9)), y + 17], fill=(70, 62, 50), width=2)
        d.ellipse([x + 20, y + 32, x + 31, y + 43], fill=(70, 70, 74), outline=(180, 180, 182))
p.texture('lt_drawers', front, plain=True)

# ---------------------------------------------------------------------------------------------------------------- meshes
# One model for the solid things of both shops and one for their glass. Their frame is the frame of the building.
S = sets.Set(p, 'shell', (0, 0, 0), -90, 1)
m = S.mesh
G = sets.Set(p, 'glass', (0, 0, 0), -90, 2)
g = G.mesh
SOLIDS = []  # (name, low, high) of the things that stand on a floor, to find people in them


def solid_faces(points):
    """Collision of one flat rectangle, with its front on the side from which the points go counter-clockwise."""
    m.collision.add_faces(np.array(points, float), np.array([(0, 1, 2), (0, 2, 3)]), 0)


def wall(a, b, z0, z1, holes, texture, colour=(255, 255, 255), tile=1.0, bands=(), solid=True):
    """An upright wall from a to b (x, y). Its front is on the left of the way from a to b. holes: (from, to, low, high) with the
    distances in metres from a. bands: (up to height, texture, colour, tile) for the lower part, from the floor z0 up."""
    a, b = np.array(a, float), np.array(b, float)
    length = np.linalg.norm(b - a)
    way = (b - a) / length
    normal = (-way[1], way[0], 0)
    layers, low = [], z0
    for up, *look in bands:
        layers.append((low, z0 + up, *look))
        low = z0 + up
    layers.append((low, z1, texture, colour, tile))
    for low, high, tex, col_, size in layers:
        xs = sorted({0.0, length} | {h[i] for h in holes for i in (0, 1) if 0 < h[i] < length})
        zs = sorted({low, high} | {h[i] for h in holes for i in (2, 3) if low < h[i] < high})
        for s0, s1 in zip(xs, xs[1:]):
            for u, v in zip(zs, zs[1:]):
                if any(h[0] < (s0 + s1) / 2 < h[1] and h[2] < (u + v) / 2 < h[3] for h in holes):
                    continue
                q = [(*(a + way * s0), u), (*(a + way * s1), u), (*(a + way * s1), v), (*(a + way * s0), v)]
                uv = None
                if tex in ('ah_pnwainscot12',):
                    # One panel from the floor to the top of the band.
                    uv = [(s0 / 1.2, 1), (s1 / 1.2, 1), (s1 / 1.2, (high - v) / (high - low)), (s0 / 1.2, (high - v) / (high - low))]
                m.face(q, normal, tex, col_, size, uv=uv)
                if solid:
                    solid_faces(q)


def floor(points, z, texture, colour=(255, 255, 255), tile=1.0, down=False):
    """A floor (or with down=True a ceiling) with four or more corners, counter-clockwise from above."""
    q = [(x, y, z) for x, y in points]
    m.face(q, (0, 0, -1 if down else 1), texture, colour, tile, light=0.93 if down else 0.95)
    for i in range(1, len(q) - 1):
        t = [0, i, i + 1]
        m.collision.add_faces(np.array(q, float)[t[::-1] if down else t], np.array([(0, 1, 2)]), 0)


def thing(name, low, high):
    SOLIDS.append((name, np.array(low, float), np.array(high, float)))


def block(name, low, high, texture='cj_wood1', colour=(255, 255, 255), tile=1.0, skip='z'):
    """A solid box that stands on a floor or a wall."""
    m.box(low, high, texture, colour, tile, solid=True, skip=skip)
    thing(name, low, high)


def table(name, x0, y0, x1, y1, z, top=0.76, texture='cj_wood1', colour=(255, 255, 255)):
    m.box((x0, y0, z + top - 0.04), (x1, y1, z + top), texture, colour)
    for x in (x0 + 0.02, x1 - 0.07):
        for y in (y0 + 0.02, y1 - 0.07):
            m.box((x, y, z), (x + 0.05, y + 0.05, z + top - 0.04), 'metalic_64', (110, 110, 115), skip='zZ')
    m.solid((x0, y0, z), (x1, y1, z + top + 0.14))  # with the things on it
    thing(name, (x0, y0, z), (x1, y1, z + top))


def east(x, y0, y1, z0, z1, texture, colour, fit=False):
    """A flat thing that looks to +x."""
    m.face([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], (1, 0, 0), texture, colour, fit=fit)


def hang(texture, x, y, z, width, height, facing, frame=None):
    """A sheet on a wall, facing 'x', '-x', 'y' or '-y' from the point on the wall."""
    n = {'x': (1, 0, 0), '-x': (-1, 0, 0), 'y': (0, 1, 0), '-y': (0, -1, 0)}[facing]
    n = np.array(n, float)
    right = np.cross((0, 0, 1.0), n)
    c = np.array((x, y, z), float) + n * 0.022
    q = [c - right * width / 2 - (0, 0, height / 2), c + right * width / 2 - (0, 0, height / 2),
         c + right * width / 2 + (0, 0, height / 2), c - right * width / 2 + (0, 0, height / 2)]
    m.face(q, n, texture, fit=True, light=1.0)
    if frame:
        for side in (-1, 1):
            for along, centre, size in (((0, 0, 1), right * (side * (width / 2 + 0.015)), (0.03, height + 0.06)),
                                        ((1, 0, 0), np.array((0, 0, side * (height / 2 + 0.015))), (width, 0.03))):
                half = np.abs(right) * size[0] / 2 + np.abs(n) * 0.012 + np.array((0, 0, size[1] / 2))
                m.box(c + centre - n * 0.008 - half, c + centre - n * 0.008 + half, 'cj_wood1', frame)


# ---------------------------------------------------------------------------------------------------------------- shop fronts
class Front:
    """A flat shop front: u goes to the right for someone outside, v goes into the shop, z is the height of the building."""

    def __init__(self, origin, along):
        self.origin = np.array((*origin, 0.0))
        self.along = np.array((*along, 0.0)) / np.linalg.norm(along)
        self.inward = np.array((-self.along[1], self.along[0], 0.0))
        self.rows = np.array((self.along, self.inward, (0, 0, 1.0)))
        self.angle = math.degrees(math.atan2(self.along[1], self.along[0]))

    def at(self, u, v, z):
        return self.origin + self.along * u + self.inward * v + (0, 0, z)

    def bar(self, u0, u1, z0, z1, colour, v0=-0.04, v1=0.06, mesh=None):
        """A piece of a frame, solid."""
        mesh = mesh or m
        corners = {(i, j, k): self.at((u0, u1)[i], (v0, v1)[j], (z0, z1)[k]) for i in (0, 1) for j in (0, 1) for k in (0, 1)}
        for axis in range(3):
            for side in (0, 1):
                a, b = [x for x in range(3) if x != axis]
                q = []
                for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    key = [0, 0, 0]
                    key[axis], key[a], key[b] = side, i, j
                    q.append(corners[tuple(key)])
                normal = self.rows[axis] * (1 if side else -1)
                mesh.face(q, normal, 'metalic_64', colour, 0.6)
                if np.cross(q[1] - q[0], q[2] - q[0]) @ normal < 0:
                    q = q[::-1]
                solid_faces(q)

    def pane(self, u0, u1, z0, z1):
        """Glass, solid from both sides."""
        q = [self.at(u0, 0.03, z0), self.at(u1, 0.03, z0), self.at(u1, 0.03, z1), self.at(u0, 0.03, z1)]
        g.face(q, -self.inward, 'lt_glass', (200, 200, 200), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
        for points in (q, q[::-1]):
            solid_faces(points)

    def reveal(self, u0, u1, z0, z1, depth, texture, colour, v=0.06):
        depth += 0.006  # a little into the inner wall, so that no line shows between them
        """The inner sides of an opening through the wall, from the frame to the inner wall."""
        sides = ((self.at(u0, v, z0), self.at(u0, depth, z0), self.at(u0, depth, z1), self.at(u0, v, z1), self.along),
                 (self.at(u1, v, z0), self.at(u1, depth, z0), self.at(u1, depth, z1), self.at(u1, v, z1), -self.along),
                 (self.at(u0, v, z1), self.at(u1, v, z1), self.at(u1, depth, z1), self.at(u0, depth, z1), np.array((0, 0, -1.0))),
                 (self.at(u0, v, z0), self.at(u1, v, z0), self.at(u1, depth, z0), self.at(u0, depth, z0), np.array((0, 0, 1.0))))
        for *q, normal in sides:
            m.face(q, normal, texture, colour, 1.0)
            if np.cross(q[1] - q[0], q[2] - q[0]) @ normal < 0:
                q = q[::-1]
            solid_faces(q)

    def band(self, u0, u1, z0, z1, posts, colour, rail=None, depth=0.2, trim=(W, (225, 220, 205))):
        """A shop window from u0 to u1 and from z0 to z1 (the frame included). posts: the u of the posts between the panes."""
        e = 0.07
        self.bar(u0, u0 + e, z0 - 0.02, z1 + 0.03, colour)
        self.bar(u1 - e, u1, z0 - 0.02, z1 + 0.03, colour)
        self.bar(u0 + e, u1 - e, z0 - 0.02, z0 + 0.14, colour)
        self.bar(u0 + e, u1 - e, z1 - e, z1 + 0.03, colour)
        for u in posts:
            self.bar(u - 0.035, u + 0.035, z0 + 0.14, z1 - e, colour)
        if rail is not None:
            self.bar(u0 + e, u1 - e, rail - 0.025, rail + 0.025, colour, -0.014, 0.045)
        self.pane(u0 + e, u1 - e, z0 + 0.14, z1 - e)
        self.reveal(u0 + e, u1 - e, z0 + 0.14, z1 - e, depth, *trim)

    def inner_hole(self, u0, u1, z0, z1, depth):
        """The hole of band() in the inner wall, in points of the building."""
        return self.at(u0 + 0.07, depth, z0 + 0.14), self.at(u1 - 0.07, depth, z1 - 0.07)


def hole_in(a, b, low, high):
    """An opening between two points of the building as a hole of wall(a, b)."""
    a, b = np.array(a, float), np.array(b, float)
    way = (b - a) / np.linalg.norm(b - a)
    s0, s1 = sorted(((low[:2] - a) @ way, (high[:2] - a) @ way))
    return s0, s1, low[2], high[2]


# The loan office: the painted window band is 5.62 m long, the painted door is in the recess.
LOAN_WINDOW = Front((-4.82, 4.50), (0, -1))
ALU, ALU_DARK = (205, 208, 212), (48, 50, 54)
LW = (0.0, 5.62, -0.57, 1.63)  # u and z of the painted band
LOAN_DOOR = Front((-3.82, -2.30), (0, -1))  # u 0 is at y -2.30
# The hardware shop: the south front, the slanted corner with the double door, and the east front.
SOUTH = Front((8.93, -9.145), (1, 0))
CORNER = Front((14.10, -9.15), (1, 1))
EAST = Front((16.305, -6.95), (0, 1))
HW = (-0.77, 1.33)
TRIM = ('cj_wood1', (150, 110, 80))

# ---------------------------------------------------------------------------------------------------------------- loan: shell
LOAN_WALL = dict(texture='mcstraps_wall2', colour=(232, 236, 222), tile=2.4)
WAINSCOT = ((0.10, 'cj_wood1', (90, 70, 55), 0.8), )
floor([(LX0, LY0), (LX1, LY0), (LX1, NOTCH_Y0), (LX0, NOTCH_Y0)], F1, 'mp_motel_carpet1', (150, 160, 165), 1.6)
floor([(NOTCH_X, NOTCH_Y0), (LX1, NOTCH_Y0), (LX1, NOTCH_Y1), (NOTCH_X, NOTCH_Y1)], F1, 'mp_motel_carpet1', (150, 160, 165), 1.6)
floor([(LX0, NOTCH_Y1), (LX1, NOTCH_Y1), (LX1, LY1), (LX0, LY1)], F1, 'mp_motel_carpet1', (150, 160, 165), 1.6)
for x0, x1, y0, y1 in ((LX0, LX1, LY0, NOTCH_Y0), (NOTCH_X, LX1, NOTCH_Y0, NOTCH_Y1), (LX0, LX1, NOTCH_Y1, LY1)):
    floor([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], C1, 'tiletop', (225, 222, 210), 2.4, down=True)

# The inner walls, with the room on the left of each way.
win_low, win_high = LOAN_WINDOW.inner_hole(*LW, 0.2)
door_hole = hole_in((NOTCH_X, NOTCH_Y1), (NOTCH_X, NOTCH_Y0), np.array((NOTCH_X, -4.14, F1 - 0.01)), np.array((NOTCH_X, -3.25, F1 + 2.07)))
pane_hole = hole_in((NOTCH_X, NOTCH_Y1), (NOTCH_X, NOTCH_Y0), np.array((NOTCH_X, -3.11, -0.34)), np.array((NOTCH_X, -2.44, 1.36)))
wall((LX0, LY0), (LX1, LY0), F1, C1, [], bands=WAINSCOT, **LOAN_WALL)
wall((LX1, LY0), (LX1, LY1), F1, C1, [], bands=WAINSCOT, **LOAN_WALL)
wall((LX1, LY1), (LX0, LY1), F1, C1, [], bands=WAINSCOT, **LOAN_WALL)
wall((LX0, LY1), (LX0, NOTCH_Y1), F1, C1, [hole_in((LX0, LY1), (LX0, NOTCH_Y1), win_low, win_high)], bands=WAINSCOT, **LOAN_WALL)
wall((LX0, NOTCH_Y1), (NOTCH_X, NOTCH_Y1), F1, C1, [], bands=WAINSCOT, **LOAN_WALL)
wall((NOTCH_X, NOTCH_Y1), (NOTCH_X, NOTCH_Y0), F1, C1, [door_hole, pane_hole], bands=WAINSCOT, **LOAN_WALL)
wall((NOTCH_X, NOTCH_Y0), (LX0, NOTCH_Y0), F1, C1, [], bands=WAINSCOT, **LOAN_WALL)
wall((LX0, NOTCH_Y0), (LX0, LY0), F1, C1, [], bands=WAINSCOT, **LOAN_WALL)
# The wall to the back office, seen from both sides, with a door.
for a, b in (((BACK_X, LY0), (BACK_X, LY1)), ((BACK_X + 0.1, LY1), (BACK_X + 0.1, LY0))):
    hole = hole_in(a, b, np.array((a[0], BACK_DOOR[0], F1 - 0.01)), np.array((a[0], BACK_DOOR[1], F1 + 2.07)))
    wall(a, b, F1, C1, [hole], bands=WAINSCOT, **LOAN_WALL)
for y, n in ((BACK_DOOR[0], 1), (BACK_DOOR[1], -1)):
    m.face([(BACK_X, y, F1), (BACK_X + 0.1, y, F1), (BACK_X + 0.1, y, F1 + 2.07), (BACK_X, y, F1 + 2.07)], (0, n, 0), 'cj_wood1', (120, 90, 65))
m.face([(BACK_X, BACK_DOOR[0], F1 + 2.07), (BACK_X + 0.1, BACK_DOOR[0], F1 + 2.07), (BACK_X + 0.1, BACK_DOOR[1], F1 + 2.07),
        (BACK_X, BACK_DOOR[1], F1 + 2.07)], (0, 0, -1), 'cj_wood1', (120, 90, 65))

# ---------------------------------------------------------------------------------------------------------------- loan: fronts
# Four tall panes, as the painting has them. The jambs are as wide as the painted ones.
for u0, u1 in ((-0.03, 0.26), (5.36, 5.65)):
    LOAN_WINDOW.bar(u0, u1, LW[2] - 0.02, LW[3] + 0.03, ALU)
LOAN_WINDOW.band(0.19, 5.43, LW[2], LW[3], (1.50, 2.81, 4.12), ALU, depth=0.2)
# The door in the recess: the door itself, a post and a fixed pane beside it, and a head above both. u 0 is at y -2.30.
D = LOAN_DOOR
D.bar(-0.03, 0.14, -0.59, 1.66, ALU)  # jamb beside the pane
D.bar(0.81, 0.95, -0.59, 1.66, ALU)  # post between pane and door
D.bar(1.84, 1.93, -0.59, 1.66, ALU)
D.bar(0.14, 0.81, -0.57, -0.34, ALU)
D.bar(0.14, 0.81, 1.36, 1.66, ALU)
D.bar(0.95, 1.84, 1.52, 1.66, ALU)
D.pane(0.14, 0.81, -0.34, 1.36)
D.reveal(0.14, 0.81, -0.34, 1.36, 0.2, W, (215, 210, 195))
D.reveal(0.95, 1.84, F1, F1 + 2.07, 0.2, W, (215, 210, 195))
loan_door = p.door('shop_narrow', (-3.725, -4.17, F1), 90)

# ---------------------------------------------------------------------------------------------------------------- loan: the counter
sets.counter(p, (-0.05, 0.0, F1), 180, width=3.2, front='cj_wood1', front_colour=(120, 85, 60), top_colour=(120, 120, 110), style='plain',
             till=False, items=('bell',), seed=3)
# The glass partition on the counter: metal posts, a rail, and panes with a slot to push money through.
top = F1 + 1.04
for y in (-1.62, -0.55, 0.55, 1.62):
    m.box((-0.60, y - 0.022, top), (-0.56, y + 0.022, top + 0.95), 'metalic_64', (170, 172, 176))
m.box((-0.61, -1.64, top + 0.95), (-0.55, 1.64, top + 0.99), 'metalic_64', (170, 172, 176))
for y0, y1, z0 in ((-1.6, -0.57, 0.02), (-0.53, 0.53, 0.14), (0.57, 1.6, 0.02)):
    for x, n in ((-0.585, -1), (-0.575, 1)):
        g.face([(x, y0, top + z0), (x, y1, top + z0), (x, y1, top + 0.95), (x, y0, top + 0.95)], (n, 0, 0), 'lt_glass', (215, 215, 215),
               uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
    m.solid((-0.60, y0, top + z0), (-0.56, y1, top + 0.95))
# The round speaking holes, and the notice that hangs on the glass.
for dy, dz in ((0, 0), (0.05, 0), (-0.05, 0), (0.025, 0.043), (-0.025, 0.043), (0.025, -0.043), (-0.025, -0.043)):
    m.box((-0.592, -0.012 + dy, top + 0.5 + dz - 0.012), (-0.588, 0.012 + dy, top + 0.5 + dz + 0.012), 'metalic_64', (60, 60, 60))
hang('lt_pay', -0.6, 0.0, top + 0.76, 0.44, 0.22, '-x')
m.face([(-0.6, -0.22, top + 0.65), (-0.6, 0.22, top + 0.65), (-0.6, 0.22, top + 0.87), (-0.6, -0.22, top + 0.87)], (1, 0, 0), W, (205, 200, 188))  # its back
chair = S.game(2356, 0.34, 0.05, F1, spin=90)  # the clerk sits and looks to the door side
# The safe, against the wall behind the clerk, with its door towards the clerk.
block('safe', (0.66, -1.55, F1), (1.18, -0.80, F1 + 1.05), 'metalic_64', (70, 92, 75), 0.9)
m.box((0.64, -1.49, F1 + 0.08), (0.66, -0.86, F1 + 0.97), 'metalic_64', (85, 108, 90), skip='X')
m.rod((0.60, -1.05, F1 + 0.62), (0.64, -1.05, F1 + 0.62), 0.085, colour=(190, 192, 195), sides=14)
m.rod((0.58, -1.05, F1 + 0.62), (0.60, -1.05, F1 + 0.62), 0.03, colour=(40, 40, 42), sides=8)
for a in (0, 120, 240):
    m.rod((0.61, -1.32, F1 + 0.5), (0.61, -1.32 + 0.11 * math.cos(math.radians(a)), F1 + 0.5 + 0.11 * math.sin(math.radians(a))), 0.012,
          colour=(190, 192, 195), sides=6)
for z in (0.22, 0.82):
    m.box((0.625, -1.50, F1 + z - 0.05), (0.66, -1.45, F1 + z + 0.05), 'metalic_64', (190, 192, 195))


def flat(x, side, y0, y1, z0, z1, colour):
    """A sheet of steel that looks to +x (side 1) or -x (side -1)."""
    m.face([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], (side, 0, 0), 'metalic_64', colour)


def cabinet(x0, y0, x1, y1, z, front, height=1.32, colour=(150, 152, 140)):
    """A steel cabinet with four drawers. front: 'x' or '-x', the side with the drawers."""
    block('cabinet', (x0, y0, z), (x1, y1, z + height), 'metalic_64', colour, 0.9)
    x = x0 - 0.012 if front == '-x' else x1
    for i in range(4):
        low = z + 0.05 + i * (height - 0.08) / 4
        side = -1 if front == '-x' else 1
        flat(x + (0.012 if side > 0 else 0), side, y0 + 0.03, y1 - 0.03, low, low + (height - 0.2) / 4, tuple(int(c * 1.12) for c in colour))
        hx = x - 0.012 if front == '-x' else x + 0.012
        flat(hx + (0.012 if side > 0 else 0), side, (y0 + y1) / 2 - 0.07, (y0 + y1) / 2 + 0.07, low + 0.2, low + 0.23, (60, 60, 62))


for y in (-0.62, -0.10):
    cabinet(0.72, y, 1.18, y + 0.48, F1, '-x')
# A standing fan behind the counter.
FAN = (0.9, 2.2)
m.rod((*FAN, F1), (*FAN, F1 + 0.04), 0.22, colour=(55, 55, 58), sides=12)
m.rod((*FAN, F1 + 0.04), (*FAN, F1 + 1.25), 0.022, colour=(175, 175, 178))
m.rod((FAN[0] + 0.02, FAN[1], F1 + 1.34), (FAN[0] + 0.15, FAN[1], F1 + 1.34), 0.085, colour=(200, 195, 178), sides=10)
hub = np.array((FAN[0] - 0.03, FAN[1], F1 + 1.34))
for ring, radius in ((0.0, 0.25), (-0.07, 0.2)):
    pts = [hub + (ring, radius * math.cos(a), radius * math.sin(a)) for a in np.arange(9) * math.pi / 4]
    for a, b in zip(pts, pts[1:]):
        m.rod(a, b, 0.006, colour=(190, 190, 192), sides=4, caps=False)
for a in np.arange(8) * math.pi / 4:
    m.rod(hub + (-0.07, 0.2 * math.cos(a), 0.2 * math.sin(a)), hub + (0, 0.25 * math.cos(a), 0.25 * math.sin(a)), 0.004, colour=(190, 190, 192), sides=4)
for a in (20, 140, 260):
    a0, a1 = math.radians(a), math.radians(a + 55)
    blade = [hub, hub + (0.01, 0.19 * math.cos(a0), 0.19 * math.sin(a0)), hub + (-0.02, 0.19 * math.cos(a1), 0.19 * math.sin(a1))]
    for n in (-1, 1):
        m.face(blade, (n, 0, 0), W, (110, 140, 165))
m.solid((FAN[0] - 0.2, FAN[1] - 0.25, F1), (FAN[0] + 0.2, FAN[1] + 0.25, F1 + 1.6))
thing('fan', (FAN[0] - 0.2, FAN[1] - 0.25, F1), (FAN[0] + 0.2, FAN[1] + 0.25, F1 + 1.6))


def plastic_chair(x, y, z, way, colour):
    """A moulded chair on steel legs. way: the direction the sitter looks, '-y', '+y', '+x' or '-x'."""
    dx, dy = {'-y': (0, -1), '+y': (0, 1), '+x': (1, 0), '-x': (-1, 0)}[way]
    for a in (-0.18, 0.18):
        for b in (-0.18, 0.18):
            m.rod((x + a * 1.1, y + b * 1.1, z), (x + a, y + b, z + 0.43), 0.014, colour=(170, 172, 175), sides=4)
    m.box((x - 0.22, y - 0.22, z + 0.43), (x + 0.22, y + 0.22, z + 0.47), W, colour)
    bx, by = x - dx * 0.21, y - dy * 0.21
    wide, thin = (0.21, 0.02) if dy else (0.02, 0.21)
    m.box((bx - wide, by - thin, z + 0.58), (bx + wide, by + thin, z + 0.90), W, colour)
    for s in (-0.17, 0.17):
        px, py = (bx + s, by) if dy else (bx, by + s)
        m.rod((px, py, z + 0.45), (px, py, z + 0.62), 0.012, colour=(170, 172, 175), sides=5)
    m.solid((x - 0.22, y - 0.22, z), (x + 0.22, y + 0.22, z + 0.47))
    m.solid((bx - wide, by - thin, z + 0.47), (bx + wide, by + thin, z + 0.90))
    thing('chair', (x - 0.22, y - 0.22, z), (x + 0.22, y + 0.22, z + 0.9))


# The waiting chairs along the north wall, a table with old papers.
SEATS = (-3.75, -3.05, -2.35, -1.65)
for i, x in enumerate(SEATS):
    plastic_chair(x, 5.88, F1, '-y', ((200, 110, 45), (200, 110, 45), (185, 165, 130), (200, 110, 45))[i])
table('side table', -1.2, 5.6, -0.55, 6.18, F1, 0.5)
for k, (dx, dy, c) in enumerate(((0, 0, (235, 232, 222)), (0.03, 0.02, (200, 70, 55)), (-0.02, -0.01, (90, 120, 160)))):
    m.box((-1.05 + dx, 5.74 + dy, F1 + 0.5 + 0.008 * k), (-0.79 + dx, 6.06 + dy, F1 + 0.508 + 0.008 * k), W, c, skip='z')
# The writing table with the pile of forms, along the south wall.
table('writing table', -2.3, LY0 + 0.02, -0.5, LY0 + 0.66, F1, 0.76, colour=(150, 115, 85))


def sheets(x, y, z, count, texture='lt_form', yaw=0.0, seed=4):
    """A pile of printed forms that nobody has squared. The top sheet shows its print."""
    r = np.random.default_rng(seed)
    step = max(1, count // 4)
    for k in range(0, count, step):
        dx, dy = r.uniform(-0.012, 0.012, 2)
        m.box((x - 0.11 + dx, y - 0.14 + dy, z + 0.006 * k), (x + 0.11 + dx, y + 0.14 + dy, z + 0.006 * min(k + step, count) - 0.001), W,
              (232, 228, 214) if k // step % 2 else (214, 209, 194), skip='z')
    h = z + 0.006 * count + 0.001
    a = math.radians(yaw)
    q = [(x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a), h) for u, v in ((-.11, -.14), (.11, -.14), (.11, .14), (-.11, .14))]
    m.face(q, (0, 0, 1), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)


sheets(-2.02, -5.92, F1 + 0.76, 22, yaw=4)
sheets(-1.68, -5.93, F1 + 0.76, 9, yaw=-7, seed=5)
sheets(-1.0, -5.83, F1 + 0.76, 1, yaw=186)  # one that somebody started, turned to the person who writes
m.rod((-0.80, -5.90, F1 + 0.767), (-0.76, -5.74, F1 + 0.767), 0.008, colour=(40, 45, 90), sides=5)
for i in range(6):
    m.rod((-0.76 + 0.02 * (i % 2), -5.74 - 0.03 * i, F1 + 0.765), (-0.76 + 0.02 * ((i + 1) % 2), -5.77 - 0.03 * i, F1 + 0.765), 0.003,
          colour=(150, 150, 155), sides=4, caps=False)
plastic_chair(-1.0, -5.2, F1, '-y', (185, 165, 130))
sheets(-0.45, -1.2, F1 + 1.04, 7, seed=8)  # and more on the counter
# A rubber plant that has seen better days.
S.game(949, -4.2, 5.55, F1)
m.solid((-4.45, 5.3, F1), (-3.98, 5.8, F1 + 0.9))
# A door mat in the doorway.
m.box((-3.55, -4.2, F1), (-2.85, -3.2, F1 + 0.012), W, (85, 68, 55), skip='z')
# Waste bin.
m.rod((-2.6, -5.9, F1), (-2.6, -5.9, F1 + 0.38), 0.13, colour=(100, 105, 100), sides=10, caps=False, end_radius=0.16, inside=True)
for dx, dy, dz in ((0.03, 0.02, 0.33), (-0.05, -0.03, 0.3), (0.0, 0.06, 0.29)):
    m.box((-2.6 + dx - 0.04, -5.9 + dy - 0.04, F1 + dz), (-2.6 + dx + 0.04, -5.9 + dy + 0.04, F1 + dz + 0.06), W, (228, 224, 208))

hang('lt_cash', -2.9, LY0, F1 + 1.75, 0.95, 0.95, 'y')
hang('lt_dream', -0.2, LY0, F1 + 1.75, 0.95, 0.95, 'y')
hang('lt_yes', BACK_X, 0.9, F1 + 2.66, 1.5, 0.75, '-x', (90, 70, 55))
hang('lt_rates', BACK_X, -2.2, F1 + 1.6, 0.4, 0.8, '-x')
hang('lt_cash', -2.7, LY1, F1 + 1.8, 0.8, 0.8, '-y')
hang('lt_dream', 0.2, LY1, F1 + 1.7, 0.8, 0.8, '-y')
hang('lt_hours', -4.12, NOTCH_Y1, F1 + 1.5, 0.4, 0.4, 'y')
# A clock with a white face.
m.rod((BACK_X - 0.06, 2.3, F1 + 2.12), (BACK_X, 2.3, F1 + 2.12), 0.17, colour=(45, 45, 48), sides=16)
m.rod((BACK_X - 0.064, 2.3, F1 + 2.12), (BACK_X - 0.06, 2.3, F1 + 2.12), 0.145, W, (240, 238, 228), sides=16)
for end in ((0, 0.0, 0.11), (0, -0.07, -0.02)):
    m.rod((BACK_X - 0.07, 2.3, F1 + 2.12), (BACK_X - 0.07, 2.3 + end[1], F1 + 2.12 + end[2]), 0.007, colour=(30, 30, 30), sides=4)

# ---------------------------------------------------------------------------------------------------------------- loan: back office
sets.front_desk(p, (2.75, -3.2, F1), 90, width=1.7, colour=(175, 140, 110), panel=(105, 80, 60), items=('phone', 'papers', 'tray'), seed=5)
for y in (-6.1, -5.55, -5.0, 3.9, 4.45, 5.0, 5.55):
    cabinet(3.19, y, 3.73, y + 0.52, F1, '-x')
for x, y, z, sx, sy, sz in ((1.62, 5.85, 0.0, 0.55, 0.55, 0.34), (1.6, 5.83, 0.34, 0.5, 0.5, 0.3), (2.3, 5.9, 0.0, 0.6, 0.5, 0.36),
                            (1.62, 5.2, 0.0, 0.5, 0.55, 0.36)):
    m.box((x, y - sy / 2, F1 + z), (x + sx, y + sy / 2, F1 + z + sz), 'chipboard_256128', (215, 185, 145), skip='z')
    m.box((x - 0.003, y - 0.04, F1 + z + sz - 0.11), (x, y + 0.04, F1 + z + sz), W, (240, 236, 220), skip='X')
m.solid((1.6, 4.9, F1), (2.9, 6.2, F1 + 0.7))
table('coffee table', 3.05, 0.6, 3.73, 1.7, F1, 0.8)
S.game(2500, 3.4, 0.95, F1 + 0.8, spin=-90)
for y in (1.3, 1.45):
    m.rod((3.4, y, F1 + 0.8), (3.4, y, F1 + 0.9), 0.04, W, (200, 70, 50) if y < 1.4 else (230, 230, 220), sides=8)
hang('lt_cal', LX1, -1.6, F1 + 1.6, 0.34, 0.68, '-x')
hang('cj_painting1' if S.texture('cj_painting1') else '', LX1, 2.4, F1 + 1.7, 0.5, 0.5, '-x', (120, 90, 65))
back_door = p.door('office', (BACK_X + 0.05, BACK_DOOR[0] - 0.03, F1), 90)

sets.ceiling_lamps(p, (-1.7, 0.0, F1), 90, ceiling=C1 - F1, rows=3, columns=2, spacing=(3.2, 3.6), style='panel', colour=(235, 242, 225))
sets.ceiling_lamps(p, (2.5, 0.0, F1), 90, ceiling=C1 - F1, rows=3, columns=1, spacing=(1, 3.6), style='panel', colour=(235, 242, 225))

# ---------------------------------------------------------------------------------------------------------------- tools: shell
BOARDS = ('mp_diner_woodwall', (215, 200, 180), 1.6)
floor([(HX0, HY0), CHAMFER_A, CHAMFER_B, (HX1, HY1), (HX0, HY1)], F2, 'ws_stationfloor', (150, 140, 128), 2.0)
floor([(HX0, WY0), (WX1, WY0), (WX1, WY1), (HX0, WY1)], F2, 'mcstraps_wall2', (130, 128, 124), 2.2)
floor([(ARCH[0], HY1), (ARCH[1], HY1), (ARCH[1], WY0), (ARCH[0], WY0)], F2, 'ws_stationfloor', (150, 140, 128), 2.0)
floor([(HX0, HY0), CHAMFER_A, CHAMFER_B, (HX1, HY1), (HX0, HY1)], C2, 'cj_white_wall2', (205, 196, 172), 2.0, down=True)
floor([(HX0, WY0), (WX1, WY0), (WX1, WY1), (HX0, WY1)], C2, 'cj_white_wall2', (180, 172, 150), 2.0, down=True)
for y in (-6.6, -3.6, -0.6, 2.0):  # the beams under the ceiling
    m.box((HX0, y - 0.07, C2 - 0.14), (HX1, y + 0.07, C2), 'mp_diner_woodwall', (150, 120, 95), skip='Z')
for y in (5.2, 8.0):
    m.box((HX0, y - 0.07, C2 - 0.14), (WX1, y + 0.07, C2), 'mp_diner_woodwall', (135, 110, 90), skip='Z')

south_holes = [SOUTH.inner_hole(0.12, 4.90, *HW, 0.225)]
east_hole = EAST.inner_hole(0.14, 7.33, *HW, 0.225)
c_left = CORNER.inner_hole(0.11, 0.635, *HW, 0.225)
c_right = CORNER.inner_hole(2.475, 3.00, *HW, 0.225)
c_door = (CORNER.at(0.635, 0.225, F2 - 0.01), CORNER.at(2.475, 0.225, HW[1]))
wall((HX0, HY0), CHAMFER_A, F2, C2, [hole_in((HX0, HY0), CHAMFER_A, *h) for h in south_holes], *BOARDS[:1], BOARDS[1], BOARDS[2])
wall(CHAMFER_A, CHAMFER_B, F2, C2, [hole_in(CHAMFER_A, CHAMFER_B, *h) for h in (c_left, c_right, c_door)], BOARDS[0], BOARDS[1], BOARDS[2])
wall(CHAMFER_B, (HX1, HY1), F2, C2, [hole_in(CHAMFER_B, (HX1, HY1), *east_hole)], BOARDS[0], BOARDS[1], BOARDS[2])
wall((HX0, HY1), (HX0, HY0), F2, C2, [], BOARDS[0], BOARDS[1], BOARDS[2])
WORK = ('washapartwall1_256', (185, 182, 165), 2.4)
for a, b, look in (((HX1, HY1), (HX0, HY1), BOARDS), ((HX0, WY0), (WX1, WY0), WORK)):
    wall(a, b, F2, C2, [hole_in(a, b, np.array((ARCH[0], a[1], F2 - 0.01)), np.array((ARCH[1], a[1], F2 + 2.2)))], *look)
wall((WX1, WY0), (WX1, WY1), F2, C2, [], *WORK)
wall((WX1, WY1), (HX0, WY1), F2, C2, [], *WORK)
wall((HX0, WY1), (HX0, WY0), F2, C2, [], *WORK)
for x, n in ((ARCH[0], 1), (ARCH[1], -1)):
    q = [(x, HY1, F2), (x, WY0, F2), (x, WY0, F2 + 2.2), (x, HY1, F2 + 2.2)]
    m.face(q, (n, 0, 0), 'cj_wood1', (130, 95, 70))
    solid_faces(q if n > 0 else q[::-1])
    m.box((x - 0.05, HY1 - 0.015, F2), (x + 0.05, HY1, F2 + 2.2), 'cj_wood1', (130, 95, 70))
m.face([(ARCH[0], HY1, F2 + 2.2), (ARCH[1], HY1, F2 + 2.2), (ARCH[1], WY0, F2 + 2.2), (ARCH[0], WY0, F2 + 2.2)], (0, 0, -1), 'cj_wood1', (130, 95, 70))
m.box((ARCH[0] - 0.05, HY1 - 0.015, F2 + 2.2), (ARCH[1] + 0.05, HY1, F2 + 2.3), 'cj_wood1', (130, 95, 70))

# ---------------------------------------------------------------------------------------------------------------- tools: fronts
BLACK_FRAME = (44, 44, 48)
for f, u0, u1 in ((SOUTH, 0.0, 0.12), (SOUTH, 4.90, 5.17), (CORNER, -0.02, 0.11), (CORNER, 3.00, 3.13), (EAST, -0.02, 0.14), (EAST, 7.33, 7.52)):
    f.bar(u0, u1, HW[0] - 0.02, HW[1] + 0.03, BLACK_FRAME)
rail = 0.86
SOUTH.band(0.12, 4.90, *HW, (1.72, 3.45), BLACK_FRAME, rail, 0.225, TRIM)
EAST.band(0.14, 7.33, *HW, (1.87, 3.74, 5.61), BLACK_FRAME, rail, 0.225, TRIM)
CORNER.band(0.11, 0.635, *HW, (), BLACK_FRAME, rail, 0.225, TRIM)
CORNER.band(2.475, 3.00, *HW, (), BLACK_FRAME, rail, 0.225, TRIM)
CORNER.reveal(0.635, 2.475, F2, HW[1], 0.225, *TRIM)
CORNER.bar(0.635, 2.475, HW[1], HW[1] + 0.03, BLACK_FRAME)
tool_doors = []
for u, degrees in ((0.605, 45), (2.505, 225)):
    tool_doors.append(p.door('shop_narrow', tuple(CORNER.at(u, 0.11, F2)), degrees))
# The two posts inside the corners of the front, where the fronts meet.
for low, high in (((13.86, -9.13), (14.05, -8.93)), ((16.09, -6.93), (16.27, -6.78))):
    m.box((*low, HW[0]), (*high, HW[1]), 'metalic_64', BLACK_FRAME, solid=True)
m.box((14.55, -8.2, F2), (15.0, -7.75, F2 + 0.012), W, (60, 70, 55), skip='z')  # a mat

# ---------------------------------------------------------------------------------------------------------------- tools: the counter
sets.counter(p, (6.35, -6.0, F2), 0, width=3.0, front='cj_wood1', front_colour=(165, 120, 80), top_colour=(120, 105, 90), style='slats',
             items=('jar', 'papers'), seed=7)
top = F2 + 1.04
# Keys on a board behind the counter, and the machine that cuts them.
m.box((HX0, -4.95, F2 + 1.25), (HX0 + 0.03, -4.05, F2 + 1.95), 'lt_board', tile=0.5)
r = np.random.default_rng(6)
for y in np.arange(-4.86, -4.1, 0.1):
    for z in (1.82, 1.62, 1.42):
        c = (195, 170, 95) if r.random() < 0.5 else (185, 188, 192)
        east(HX0 + 0.037, y - 0.018, y + 0.018, F2 + z - 0.02, F2 + z + 0.02, 'metalic_64', c)
        east(HX0 + 0.036, y - 0.006, y + 0.006, F2 + z - 0.09, F2 + z - 0.02, 'metalic_64', c)
hang('lt_keys', HX0, -4.5, F2 + 2.18, 0.9, 0.45, 'x')


def drawers(x, y0, y1, z, columns, rows, height=1.6, depth=0.4):
    """A cabinet of small drawers against the west wall at x, with a label and a knob on each."""
    block('drawers', (x, y0, z), (x + depth, y1, z + height), 'cj_wood1', (125, 90, 62))
    east(x + depth + 0.004, y0 + 0.02, y1 - 0.02, z + 0.08, z + height - 0.04, 'lt_drawers', (255, 255, 255), fit=True)


drawers(HX0, -8.3, -5.4, F2, 9, 9)
hang('lt_nails', HX0, -6.85, F2 + 1.86, 1.9, 0.47, 'x')

# ---------------------------------------------------------------------------------------------------------------- tools: the board
# Hardboard with the tools, each on a dark outline of itself, on the west wall.
BY0, BY1 = -3.3, 2.9
m.box((HX0, BY0, F2 + 0.95), (HX0 + 0.035, BY1, F2 + 2.3), 'lt_board', tile=0.5, skip='x')
m.box((HX0, BY0 - 0.04, F2 + 0.91), (HX0 + 0.05, BY1 + 0.04, F2 + 0.95), 'cj_wood1', (120, 90, 65))
m.box((HX0, BY0 - 0.04, F2 + 2.3), (HX0 + 0.05, BY1 + 0.04, F2 + 2.34), 'cj_wood1', (120, 90, 65))
STEEL_, RUST, BLADE, GRIP, HANDLE = (135, 138, 146), (130, 80, 55), (168, 172, 182), (190, 50, 38), (185, 135, 80)
SHADOW = (38, 26, 18)


def shape(y, z, points, colour, depth=0.02, x=HX0 + 0.04, texture=W):
    """A flat tool on the board: a ring of (dy, dz) points, seen from +x. It is convex."""
    front = [(x + depth, y + a, F2 + z + b) for a, b in points]
    m.face(front, (1, 0, 0), texture, colour, light=1.0)

def rect(a0, b0, a1, b1):
    return [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]


def tool(y, z, pieces):
    """pieces: (points, colour). The outline on the board is 2 cm larger."""
    for points, colour in pieces:
        c = np.mean(points, axis=0)
        grown = [tuple(np.array(q) + 0.028 * np.sign(np.array(q) - c)) for q in points]
        front = [(HX0 + 0.037, y + a, F2 + z + b) for a, b in grown]
        m.face(front, (1, 0, 0), W, SHADOW, light=1.0)
    for i, (points, colour) in enumerate(pieces):
        shape(y, z, points, colour, 0.02 + 0.002 * i)
    east(HX0 + 0.068, y - 0.012, y + 0.012, F2 + z - 0.012, F2 + z + 0.012, 'metalic_64', (80, 80, 82))


hammer = [(rect(-0.022, -0.19, 0.022, 0.13), HANDLE), (rect(-0.11, 0.11, 0.08, 0.18), STEEL_)]
mallet = [(rect(-0.022, -0.17, 0.022, 0.1), HANDLE), (rect(-0.1, 0.08, 0.1, 0.2), (60, 55, 52))]
saw = [([(-0.34, -0.02), (0.18, -0.12), (0.18, 0.07), (-0.34, 0.03)], BLADE), ([(0.18, -0.12), (0.34, -0.11), (0.34, 0.09), (0.18, 0.07)], HANDLE)]
bigsaw = [([(-0.45, -0.03), (0.28, -0.17), (0.28, 0.1), (-0.45, 0.05)], BLADE), ([(0.28, -0.17), (0.48, -0.15), (0.48, 0.12), (0.28, 0.1)], HANDLE)]
cleaver = [(rect(-0.16, -0.06, 0.08, 0.12), BLADE), (rect(0.08, 0.04, 0.27, 0.09), HANDLE)]
wrench = [(rect(-0.022, -0.17, 0.022, 0.12), STEEL_), ([(-0.07, 0.12), (0.07, 0.12), (0.07, 0.2), (-0.07, 0.2)], STEEL_)]
pliers = [([(-0.06, -0.15), (-0.035, -0.15), (0.012, 0.03), (-0.012, 0.03)], GRIP), ([(0.035, -0.15), (0.06, -0.15), (0.012, 0.03), (-0.012, 0.03)], GRIP),
          (rect(-0.025, 0.03, 0.025, 0.13), STEEL_)]
driver = [(rect(-0.008, -0.14, 0.008, 0.04), STEEL_), (rect(-0.022, 0.04, 0.022, 0.15), (215, 170, 45))]
axe = [(rect(-0.026, -0.34, 0.026, 0.22), HANDLE), ([(-0.19, 0.1), (-0.02, 0.15), (-0.02, 0.24), (-0.19, 0.3)], GRIP)]
drill = [(rect(-0.14, 0.0, 0.1, 0.11), (45, 110, 115)), ([(-0.01, -0.14), (0.08, -0.14), (0.07, 0.0), (0.0, 0.0)], (50, 50, 52)),
         (rect(-0.23, 0.045, -0.14, 0.065), STEEL_)]
square = [(rect(-0.14, -0.14, -0.1, 0.16), STEEL_), (rect(-0.14, -0.14, 0.14, -0.1), STEEL_)]
hook = [(rect(-0.02, -0.2, 0.02, 0.2), RUST), (rect(-0.02, -0.2, 0.12, -0.16), RUST), (rect(0.09, -0.16, 0.12, -0.07), RUST)]
y = -3.05
for pieces, width in ((hammer, 0.26), (mallet, 0.26), (hammer, 0.26)):
    tool(y, 2.0, pieces)
    y += width
for i, k in enumerate((1.0, 0.85, 0.72, 0.62)):
    tool(-3.05 + 0.18 * i, 1.38, [([(a * k, b * k) for a, b in q], c) for q, c in wrench])
for i in range(5):
    tool(-2.2 + 0.09 * i, 1.4, [([(a * 0.9, b * (1 - 0.07 * i)) for a, b in q], c) for q, c in driver])
for i in range(3):
    tool(-1.55 + 0.19 * i, 1.38, pliers)
tool(-1.6, 1.98, saw)
tool(-0.55, 1.95, bigsaw)
tool(-0.75, 1.36, square)
tool(0.25, 1.92, cleaver)
tool(0.22, 1.4, cleaver)
tool(0.75, 1.65, axe)
tool(1.1, 1.65, axe)
tool(1.55, 1.95, drill)
tool(1.55, 1.42, drill)
tool(2.05, 1.95, drill)
tool(2.1, 1.45, hook)
tool(2.6, 1.95, [([(a * 0.6, b) for a, b in q], c) for q, c in saw])
tool(2.62, 1.42, hammer)
# A low bench under the board with tool boxes.
block('tool bench', (HX0, -3.3, F2), (HX0 + 0.45, 2.9, F2 + 0.55), 'cj_wood1', (135, 100, 70))


def toolbox(x, y, z, colour, yaw=0):
    m.box((x - 0.12, y - 0.24, z), (x + 0.12, y + 0.24, z + 0.17), 'metalic_64', colour, skip='z')
    m.box((x - 0.13, y - 0.25, z + 0.17), (x + 0.13, y + 0.25, z + 0.2), 'metalic_64', tuple(int(c * 0.8) for c in colour))
    for dy in (-0.11, 0.11):
        m.box((x - 0.012, y + dy - 0.012, z + 0.2), (x + 0.012, y + dy + 0.012, z + 0.25), 'metalic_64', (60, 60, 62))
    m.box((x - 0.015, y - 0.12, z + 0.25), (x + 0.015, y + 0.12, z + 0.275), 'metalic_64', (60, 60, 62))


for y, c in ((-2.9, (185, 45, 38)), (-2.3, (185, 45, 38)), (-1.6, (60, 80, 130)), (-0.2, (150, 150, 155)), (0.5, (185, 45, 38)),
             (1.9, (60, 80, 130)), (2.5, (185, 45, 38))):
    toolbox(HX0 + 0.23, y, F2 + 0.55, c)
for y in (-1.05, 1.0, 1.35):
    m.box((HX0 + 0.06, y - 0.16, F2 + 0.55), (HX0 + 0.4, y + 0.16, F2 + 0.79), 'chipboard_256128', (210, 180, 140), skip='z')

# ---------------------------------------------------------------------------------------------------------------- tools: aisles
sets.shelves(p, (7.9, -1.6, F2), 0, units=3, levels=4, goods=('tools', 'parcels'), double=True, frame='metalic_64', colour=(105, 115, 130),
             height=1.6, empty=0.2, seed=11)
sets.shelves(p, (10.6, -1.6, F2), 0, units=3, levels=4, goods=('paint', 'tools', 'paint'), double=True, frame='metalic_64', colour=(105, 115, 130),
             height=1.6, empty=0.24, seed=12)

# The ends of the aisles towards the door have a board with packs on hooks.
r = np.random.default_rng(31)
for x0 in (7.9, 10.6):
    y = -3.11
    m.box((x0, y - 0.025, F2 + 0.15), (x0 + 0.84, y, F2 + 1.55), 'lt_board', tile=0.5)
    for row, z in enumerate((0.3, 0.72, 1.14)):
        for k in range(4):
            x = x0 + 0.06 + 0.2 * k
            colour = ((190, 50, 38), (225, 180, 50), (55, 90, 150), (225, 222, 212))[(row + k + int(r.integers(2))) % 4]
            m.face([(x, y - 0.035, F2 + z), (x + 0.14, y - 0.035, F2 + z), (x + 0.14, y - 0.035, F2 + z + 0.3), (x, y - 0.035, F2 + z + 0.3)],
                   (0, -1, 0), W, colour)
            m.face([(x + 0.035, y - 0.038, F2 + z + 0.04), (x + 0.105, y - 0.038, F2 + z + 0.04), (x + 0.105, y - 0.038, F2 + z + 0.2),
                    (x + 0.035, y - 0.038, F2 + z + 0.2)], (0, -1, 0), 'metalic_64', (120, 124, 132))
    m.solid((x0, y - 0.04, F2), (x0 + 0.84, y, F2 + 1.55))

# ---------------------------------------------------------------------------------------------------------------- tools: paint
PAINTS = ((168, 48, 40), (60, 90, 150), (226, 190, 70), (110, 140, 70), (230, 225, 205), (56, 110, 100))


def can(x, y, z, colour, radius=0.11, height=0.21):
    """A paint can with its label all around."""
    m.rod((x, y, z), (x, y, z + height), radius, W, colour, sides=6, caps=False)
    ring = [(x + radius * math.cos(a), y + radius * math.sin(a), z + height) for a in np.arange(6) * math.pi / 3]
    m.face(ring, (0, 0, 1), 'metalic_64', (190, 192, 196))


# A rack of paint on the north wall of the shop, with the colour cards above it.
block('paint rack', (8.0, HY1 - 0.34, F2), (11.6, HY1, F2 + 0.12), 'cj_wood1', (120, 90, 65))
r = np.random.default_rng(9)
for k, z in enumerate((0.12, 0.55, 0.98)):
    if k:
        m.box((8.0, HY1 - 0.3, F2 + z - 0.03), (11.6, HY1, F2 + z), 'cj_wood1', (140, 105, 75))
    for i, x in enumerate(np.arange(8.18, 11.5, 0.27)):
        colour = PAINTS[(i // 2 + k * 2) % len(PAINTS)]
        if r.random() > 0.3:
            can(x, HY1 - 0.16, F2 + z, colour)
for x in (8.02, 11.58):
    m.box((x - 0.02, HY1 - 0.3, F2), (x + 0.02, HY1, F2 + 1.3), 'cj_wood1', (120, 90, 65))
m.solid((8.0, HY1 - 0.34, F2), (11.6, HY1, F2 + 1.25))
hang('lt_paint', 9.8, HY1, F2 + 1.9, 1.9, 0.47, '-y')
hang('lt_chart', 8.45, HY1, F2 + 1.72, 0.34, 0.68, '-y')
hang('lt_chart', 11.2, HY1, F2 + 1.72, 0.34, 0.68, '-y')


# ---------------------------------------------------------------------------------------------------------------- tools: rope, rods
def coil(x, y, z, radius, colour, turns=2):
    """A coil of rope that hangs on a peg of a wall that faces -y, with its end hanging down."""
    for k in range(turns):
        pts = [np.array((x + (radius - 0.035 * k) * math.cos(a), y - 0.012 * k, z + (radius - 0.022 * k) * math.sin(a) * 1.15))
               for a in np.arange(9) * math.pi / 4]
        for a, b in zip(pts, pts[1:]):
            m.rod(a, b, 0.021, W, colour, sides=3, caps=False)
    m.rod((x + radius * 0.6, y - 0.04, z - radius * 0.8), (x + radius * 0.75, y - 0.04, z - radius * 1.75), 0.019, W, colour, sides=4)
    m.rod((x, y - 0.035, z + radius * 0.85), (x, y - 0.035, z + radius * 1.22), 0.035, W, colour, sides=5)


for x, colour in ((12.2, (196, 165, 110)), (12.75, (196, 165, 110)), (13.3, (225, 222, 210)), (13.85, (70, 105, 160)), (14.4, (196, 165, 110))):
    m.rod((x, HY1 - 0.12, F2 + 1.93), (x, HY1, F2 + 1.93), 0.016, colour=(90, 90, 92))
    coil(x, HY1 - 0.05, F2 + 1.66, 0.22, colour)
# Spools of chain below the rope.
m.solid((12.25, HY1 - 0.39, F2 + 0.55), (14.45, HY1 - 0.01, F2 + 0.92))
block('chain stand', (12.1, HY1 - 0.4, F2), (14.6, HY1, F2 + 0.55), 'cj_wood1', (120, 90, 65))
for x in (12.45, 13.05, 13.65, 14.25):
    m.rod((x - 0.18, HY1 - 0.2, F2 + 0.73), (x - 0.15, HY1 - 0.2, F2 + 0.73), 0.18, 'cj_wood1', (170, 130, 90), sides=12)
    m.rod((x + 0.15, HY1 - 0.2, F2 + 0.73), (x + 0.18, HY1 - 0.2, F2 + 0.73), 0.18, 'cj_wood1', (170, 130, 90), sides=12)
    m.rod((x - 0.15, HY1 - 0.2, F2 + 0.73), (x + 0.15, HY1 - 0.2, F2 + 0.73), 0.11, 'metalic_64', (120, 122, 128) if x < 13.5 else (150, 100, 60), sides=10, caps=False)
# A barrel of long handles: rakes, shovels, brooms.
BARREL = (15.5, 2.65)
m.rod((*BARREL, F2), (*BARREL, F2 + 0.6), 0.27, 'cj_wood1', (130, 95, 65), sides=12)
for i, (dx, dy) in enumerate(((-.14, .05), (.1, .1), (.02, -.14), (.15, -.04), (-.06, .14), (-.12, -.1))):
    end = np.array((BARREL[0] + dx * 1.5, BARREL[1] + dy * 1.5, F2 + 1.55 + 0.05 * i))
    m.rod((BARREL[0] + dx, BARREL[1] + dy, F2 + 0.5), end, 0.018, 'cj_wood1', (220, 175, 120), sides=6)
    if i % 3 == 0:
        m.box(end + (-0.1, -0.015, 0), end + (0.1, 0.015, 0.24), 'metalic_64', (110, 112, 118))
    elif i % 3 == 1:
        m.box(end + (-0.16, -0.03, 0), end + (0.16, 0.03, 0.06), 'metalic_64', (90, 92, 96))
    else:
        m.box(end + (-0.13, -0.035, 0), end + (0.13, 0.035, 0.2), 'chipboard_256128', (230, 190, 100))
m.solid((BARREL[0] - 0.3, BARREL[1] - 0.3, F2), (BARREL[0] + 0.3, BARREL[1] + 0.3, F2 + 1.6))
thing('barrel', (BARREL[0] - 0.3, BARREL[1] - 0.3, F2), (BARREL[0] + 0.3, BARREL[1] + 0.3, F2 + 1.6))


# ---------------------------------------------------------------------------------------------------------------- tools: chainsaws
def chainsaw(x, y, z, colour):
    """A chainsaw that lies along x, with its bar towards +x."""
    m.box((x - 0.2, y - 0.1, z + 0.02), (x + 0.14, y + 0.1, z + 0.22), W, colour)
    m.box((x - 0.12, y - 0.105, z + 0.06), (x + 0.08, y - 0.1, z + 0.17), W, (48, 48, 50))
    m.rod((x - 0.04, y - 0.112, z + 0.115), (x - 0.04, y - 0.105, z + 0.115), 0.045, colour=(190, 192, 196), sides=10)
    for a, b in (((-0.2, 0.2), (-0.3, 0.21)), ((-0.3, 0.21), (-0.3, 0.07)), ((-0.3, 0.07), (-0.2, 0.08))):
        m.rod((x + a[0], y, z + a[1]), (x + b[0], y, z + b[1]), 0.02, colour=(35, 35, 38), sides=4, caps=False)
    for a, b in (((0.02, 0.22), (0.02, 0.32)), ((0.02, 0.32), (0.12, 0.31)), ((0.12, 0.31), (0.12, 0.22))):
        m.rod((x + a[0], y - 0.02, z + a[1]), (x + b[0], y - 0.02, z + b[1]), 0.018, colour=(35, 35, 38), sides=4, caps=False)
    m.box((x + 0.14, y - 0.012, z + 0.06), (x + 0.62, y + 0.012, z + 0.15), 'metalic_64', (200, 204, 208))
    m.rod((x + 0.62, y - 0.012, z + 0.105), (x + 0.62, y + 0.012, z + 0.105), 0.045, 'metalic_64', (200, 204, 208), sides=10)
    for h in (0.15, 0.048):  # the chain
        m.box((x + 0.15, y - 0.008, z + h), (x + 0.62, y + 0.008, z + h + 0.012), 'metalic_64', (70, 72, 76), skip='x')


# The display table of the week, in the free floor before the east window, with its price sign.
table('saw table', 12.7, -3.9, 13.7, -0.6, F2, 0.7)
m.box((12.68, -3.92, F2 + 0.45), (13.72, -0.58, F2 + 0.66), W, (170, 40, 32), skip='zZ')
for k, (y, colour) in enumerate(((-3.45, (225, 100, 30)), (-2.7, (225, 100, 30)), (-1.95, (190, 45, 38)), (-1.15, (215, 170, 40)))):
    chainsaw(13.05 + 0.04 * (k % 2), y, F2 + 0.7, colour)
for x, n in ((13.2, 1), (13.19, -1)):
    m.face([(x, -2.85, F2 + 1.68), (x, -1.55, F2 + 1.68), (x, -1.55, F2 + 2.33), (x, -2.85, F2 + 2.33)], (n, 0, 0), 'lt_sale', fit=True, light=1.0)
for y in (-2.75, -1.65):
    m.rod((13.195, y, F2 + 2.33), (13.195, y, C2), 0.005, colour=(120, 120, 122), sides=4)
hang('lt_rent', 14.6, HY1, F2 + 2.25, 0.8, 0.4, '-y')  # over the coils and the long handles
m.face([(6.997, -5.0, F2 + 0.55), (6.997, -4.62, F2 + 0.55), (6.997, -4.62, F2 + 0.75), (6.997, -5.0, F2 + 0.75)], (1, 0, 0), 'lt_sharp', fit=True)
m.face([(6.997, -7.3, F2 + 0.5), (6.997, -7.0, F2 + 0.5), (6.997, -7.0, F2 + 0.8), (6.997, -7.3, F2 + 0.8)], (1, 0, 0), 'lt_credit', fit=True)
hang('lt_cal', HX0, -3.75, F2 + 1.6, 0.34, 0.68, 'x')

# ---------------------------------------------------------------------------------------------------------------- the workshop
# The bench along the north wall with a vice, a saw in parts, a grinder and a radio.
table('workbench', 6.5, WY1 - 0.8, 10.6, WY1, F2, 0.92, colour=(150, 110, 75))
m.box((6.55, WY1 - 0.72, F2 + 0.25), (10.55, WY1 - 0.04, F2 + 0.29), 'cj_wood1', (120, 90, 65))
top = F2 + 0.92
m.box((6.75, WY1 - 0.82, top), (6.95, WY1 - 0.62, top + 0.06), 'metalic_64', (60, 75, 110))  # the vice
for y in (WY1 - 0.82, WY1 - 0.68):
    m.box((6.73, y, top + 0.06), (6.97, y + 0.05, top + 0.16), 'metalic_64', (60, 75, 110))
m.rod((6.85, WY1 - 0.95, top + 0.03), (6.85, WY1 - 0.82, top + 0.03), 0.012, colour=(180, 182, 186))
chainsaw(7.8, WY1 - 0.45, top, (225, 100, 30))
for x, y, s in ((8.65, -0.5, 0.05), (8.8, -0.35, 0.03), (8.55, -0.28, 0.04), (8.9, -0.55, 0.025)):
    m.rod((x, WY1 + y, top), (x, WY1 + y, top + 0.025), s, colour=(130, 132, 138), sides=8)
m.box((9.3, WY1 - 0.4, top), (9.55, WY1 - 0.2, top + 0.18), 'metalic_64', (90, 100, 95))  # the grinder
for x in (9.25, 9.6):
    m.rod((x - 0.025, WY1 - 0.3, top + 0.11), (x + 0.025, WY1 - 0.3, top + 0.11), 0.1, 'metalic_64', (120, 115, 108), sides=12)
m.box((9.95, WY1 - 0.3, top), (10.45, WY1 - 0.12, top + 0.26), W, (60, 50, 42))  # the radio
m.box((10.0, WY1 - 0.305, top + 0.04), (10.2, WY1 - 0.3, top + 0.22), 'metalic_64', (90, 90, 90))
m.box((10.25, WY1 - 0.305, top + 0.14), (10.4, WY1 - 0.3, top + 0.2), W, (220, 195, 130))
m.rod((10.4, WY1 - 0.2, top + 0.26), (10.55, WY1 - 0.15, top + 0.65), 0.005, colour=(190, 192, 196), sides=4)
RADIO = (10.2, WY1 - 0.2, top + 0.13)
# A board with tools above the bench.
m.box((6.5, WY1 - 0.035, F2 + 1.25), (10.6, WY1, F2 + 2.15), 'lt_board', tile=0.5, skip='Y')
for x, kind in ((6.8, 0), (7.15, 1), (7.5, 0), (7.95, 2), (8.3, 2), (8.75, 0), (9.2, 1), (9.7, 2), (10.2, 0)):
    y = WY1 - 0.05
    if kind == 0:
        m.box((x - 0.022, y - 0.01, F2 + 1.45), (x + 0.022, y + 0.01, F2 + 1.85), 'cj_wood1', (200, 160, 110))
        m.box((x - 0.09, y - 0.018, F2 + 1.83), (x + 0.07, y + 0.012, F2 + 1.91), 'metalic_64', (120, 122, 128))
    elif kind == 1:
        m.box((x - 0.018, y - 0.01, F2 + 1.4), (x + 0.018, y + 0.01, F2 + 1.85), 'metalic_64', (160, 162, 168))
        m.box((x - 0.055, y - 0.012, F2 + 1.83), (x + 0.055, y + 0.012, F2 + 1.95), 'metalic_64', (160, 162, 168))
    else:
        for dx in (-0.04, 0.04):
            m.box((x + dx - 0.012, y - 0.012, F2 + 1.45), (x + dx + 0.012, y + 0.012, F2 + 1.68), W, (190, 50, 38))
        m.box((x - 0.03, y - 0.012, F2 + 1.68), (x + 0.03, y + 0.012, F2 + 1.82), 'metalic_64', (120, 122, 128))
# A stool, a pile of boards, two oil drums and shelves of spare parts.
m.rod((8.2, WY1 - 1.55, F2 + 0.55), (8.2, WY1 - 1.55, F2 + 0.6), 0.18, 'cj_wood1', (150, 110, 75), sides=10)
for dx, dy in ((-.12, -.12), (.12, -.12), (-.12, .12), (.12, .12)):
    m.rod((8.2 + dx * 1.2, WY1 - 1.55 + dy * 1.2, F2), (8.2 + dx, WY1 - 1.55 + dy, F2 + 0.55), 0.016, colour=(70, 70, 72), sides=5)
m.solid((8.02, WY1 - 1.73, F2), (8.38, WY1 - 1.37, F2 + 0.6))
r = np.random.default_rng(12)
for k in range(5):
    for i in range(4):
        x = 11.6 + 0.17 * i + r.uniform(-0.015, 0.015)
        m.box((x, 9.35 - 2.5 - r.uniform(0, 0.15), F2 + 0.09 * k), (x + 0.15, 9.35 + r.uniform(0, 0.3), F2 + 0.09 * k + 0.085), 'cj_wood1',
              (230, 195, 140) if (i + k) % 2 else (205, 170, 120))
m.solid((11.58, 6.75, F2), (12.3, 9.68, F2 + 0.45))
thing('lumber', (11.58, 6.75, F2), (12.3, 9.68, F2 + 0.45))
for x, y, c in ((15.9, 9.45, (60, 80, 120)), (15.2, 9.55, (150, 60, 45))):
    m.rod((x, y, F2), (x, y, F2 + 0.9), 0.3, 'metalic_64', c, sides=14)
    for z in (0.6, 0.9):
        m.rod((x, y, F2 + z - 0.02), (x, y, F2 + z), 0.31, 'metalic_64', tuple(int(v * 0.7) for v in c), sides=14, caps=False)
    m.solid((x - 0.3, y - 0.3, F2), (x + 0.3, y + 0.3, F2 + 0.9))
    thing('drum', (x - 0.3, y - 0.3, F2), (x + 0.3, y + 0.3, F2 + 0.9))
# A table saw, two sawhorses with a plank, more shelves and the things that wait to be repaired.
table('table saw', 13.4, 5.6, 14.6, 6.5, F2, 0.85, 'metalic_64', (120, 125, 130))
m.rod((13.98, 6.05, F2 + 0.84), (14.02, 6.05, F2 + 0.84), 0.17, 'metalic_64', (210, 212, 216), sides=14)
m.box((13.45, 6.3, F2 + 0.85), (14.55, 6.36, F2 + 0.93), 'metalic_64', (70, 72, 76))
for y in (5.0, 6.6):
    m.box((8.9, y - 0.05, F2 + 0.6), (9.7, y + 0.05, F2 + 0.68), 'cj_wood1', (210, 165, 110))
    for x in (8.98, 9.62):
        for dy in (-0.2, 0.2):
            m.rod((x, y + dy, F2), (x, y, F2 + 0.6), 0.022, 'cj_wood1', (190, 150, 100), sides=4)
m.box((9.15, 4.7, F2 + 0.68), (9.45, 6.9, F2 + 0.73), 'cj_wood1', (235, 200, 145))
m.solid((8.9, 4.7, F2), (9.7, 6.9, F2 + 0.73))
thing('sawhorses', (8.9, 4.7, F2), (9.7, 6.9, F2 + 0.73))
# A lawn mower with its cover off.
m.box((15.0, 7.5, F2 + 0.14), (15.75, 8.05, F2 + 0.3), W, (175, 45, 35))
m.rod((15.35, 7.78, F2 + 0.3), (15.35, 7.78, F2 + 0.5), 0.14, 'metalic_64', (90, 92, 96), sides=10)
for x in (15.08, 15.68):
    for y0, y1 in ((7.44, 7.5), (8.05, 8.11)):
        m.rod((x, y0, F2 + 0.12), (x, y1, F2 + 0.12), 0.12, colour=(30, 30, 32), sides=10)
for y in (7.56, 7.99):
    m.rod((15.05, y, F2 + 0.3), (14.45, y, F2 + 0.95), 0.016, colour=(60, 60, 64), sides=5)
m.rod((14.45, 7.54, F2 + 0.95), (14.45, 8.01, F2 + 0.95), 0.022, colour=(30, 30, 32), sides=6)
m.solid((14.45, 7.44, F2), (15.75, 8.11, F2 + 1.0))
thing('mower', (14.45, 7.44, F2), (15.75, 8.11, F2 + 0.6))
sets.shelves(p, (10.2, WY0, F2), 90, units=2, levels=4, goods=('paint',), frame='metalic_64', colour=(110, 105, 95), height=1.9,
             empty=0.35, seed=22)
sets.shelves(p, (WX1, 6.0, F2), 180, units=3, levels=4, goods=('tools', 'paint'), frame='metalic_64', colour=(110, 105, 95), height=1.9,
             empty=0.3, seed=21)
hang('lt_cal', HX0, 6.0, F2 + 1.6, 0.34, 0.68, 'x')

sets.ceiling_lamps(p, (10.2, -2.8, F2), 90, ceiling=C2 - F2, rows=2, columns=3, spacing=(3.6, 4.2), style='shade', colour=(120, 150, 115), seed=4)
sets.ceiling_lamps(p, (10.4, 6.6, F2), 90, ceiling=C2 - F2, rows=1, columns=3, spacing=(3.6, 3.6), style='shade', colour=(150, 150, 140), seed=5)

# ---------------------------------------------------------------------------------------------------------------- the models
m.make()
g.make(glass=True)

# ---------------------------------------------------------------------------------------------------------------- the building
building = p.building
PAINTED = ('sw_storewin02', 'sw_door10', 'sw_hardware02', 'corporate3')
parts = [q.keep([i for i in range(len(q.t)) if q.texture(i) not in PAINTED]) for q in building.parts]
solid = building.collision
# The room of the loan office, without the recess of the door, and its openings.
for low, high in (((LX0, LY0, F1 - 0.04), (LX1, NOTCH_Y0, C1)), ((NOTCH_X, NOTCH_Y0, F1 - 0.04), (LX1, NOTCH_Y1, C1)),
                  ((LX0, NOTCH_Y1, F1 - 0.04), (LX1, LY1, C1)), ((-5.1, -1.12, -0.55), (-4.6, 4.5, 1.63)),
                  ((-4.0, -4.22, -0.55), (-3.55, -2.3, 1.55))):
    solid = cut.collision(solid, low, high)
# The hardware shop and the workshop, and their openings.
for low, high in (((HX0, HY0, F2 - 0.04), (14.0, HY1, C2)), ((14.0, -6.9, F2 - 0.04), (HX1, HY1, C2)),
                  ((HX0, HY1, F2 - 0.04), (WX1, WY1, C2)), ((8.9, -9.5, -0.74), (14.0, -8.9, 1.33)), ((16.0, -6.95, -0.74), (16.6, 0.53, 1.33))):
    solid = cut.collision(solid, low, high)
solid = cut.collision(solid, (-0.1, -0.35, -0.74), (3.2, 1.4, 1.33), rows=CORNER.rows, origin=CORNER.origin)
p.change_building(parts, solid)

# ---------------------------------------------------------------------------------------------------------------- the zones
ANGLE = math.degrees(math.atan2(building.rows[0, 1], building.rows[0, 0]))


def turned_box(x0, y0, x1, y1, z0, z1):
    """A box for [Indoor.]: straight sides around its middle, then turned by Rotation."""
    c = p.world(((x0 + x1) / 2, (y0 + y1) / 2, 0))[0]
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (c[0] - (x1 - x0) / 2, c[1] - (y1 - y0) / 2, building.position[2] + z0,
                                               c[0] + (x1 - x0) / 2, c[1] + (y1 - y0) / 2, building.position[2] + z1)


def at(x, y, z):
    return '%.2f,%.2f,%.2f' % tuple(p.world((x, y, z))[0])


def heading(dx, dy):
    x, y = (p.world((dx, dy, 0))[0] - p.world((0, 0, 0))[0])[:2]
    return round(math.degrees(math.atan2(-x, y))) % 360


ZONES = (('LovinALoanAngelPine', (LX0, LY0, LX1, LY1, F1 - 0.3, C1 + 0.2), 'STORE'),
         ('PowertoolAngelPine', (HX0, HY0, HX1, WY1, F2 - 0.3, C2 + 0.3), 'STORE'))
p.ini = ''.join('''[Indoor.%s]
Box=%s
Rotation=%.3f
Name=CSCHP
Audio=%s
Sky=4
Windows=1

''' % (name, turned_box(*box), ANGLE % 360, audio) for name, box, audio in ZONES)

# The people, there before CJ can see them: (model, x, y, floor, the direction they look, animation, what they do).
CROWDS = {
    'LovinALoanAngelPine': [(187, 0.34, 0.05, F1, (-1, 0), 'INT_OFFICE, OFF_Sit_Bored_Loop', 'the loan officer behind the glass'),
                            (31, -3.05, 5.82, F1, (0, -1), 'PED, SEAT_idle', 'waits on a plastic chair')],
    'PowertoolAngelPine': [(159, 5.85, -6.0, F2, (1, 0), 'ped, IDLE_chat', 'the owner behind the counter'),
                           (161, 5.55, 0.2, F2, (-1, 0), 'COP_AMBIENT, Coplook_think', 'looks at the tools')],
}
CENTRES = {'LovinALoanAngelPine': (-1.5, 0, 0.4), 'PowertoolAngelPine': (10.0, -2.0, 0.3)}
for name, people in CROWDS.items():
    p.ini += '[Crowd.%s]\nCenter=%s\nRadius=50\n' % (name, at(*CENTRES[name])) + ''.join(
        'Ped%d=%d, %s, %d\nPed%dAnim=%s\n' % (i + 1, model, at(x, y, z + 1.0), heading(*look), i + 1, anim)
        for i, (model, x, y, z, look, anim, _) in enumerate(people)) + '\n'

# ---------------------------------------------------------------------------------------------------------------- the checks
world = lambda x, y, z: p.world((x, y, z))[0]
p.street = world(-7.0, -3.7, -0.3)
p.goals = {name: world(*q) for name, q in {
    'inside the loan door': (-2.8, -3.7, F1 + 0.5), 'at the loan counter': (-1.3, 0.0, F1 + 0.5), 'waiting chairs': (-2.4, 4.9, F1 + 0.5),
    'writing table': (-2.2, -4.8, F1 + 0.5), 'behind the counter': (0.5, 1.2, F1 + 0.5), 'back office': (2.2, 1.5, F1 + 0.5),
    'inside the hardware doors': (14.3, -7.3, F2 + 0.5), 'at the hardware counter': (7.5, -6.0, F2 + 0.5), 'behind the hardware counter': (5.6, -6.0, F2 + 0.5),
    'at the tool board': (5.4, -0.5, F2 + 0.5), 'between the aisles': (9.3, -1.6, F2 + 0.5), 'paint': (9.8, 2.2, F2 + 0.5),
    'chainsaws': (12.0, -2.2, F2 + 0.5), 'workshop': (7.6, 7.6, F2 + 0.5), 'drums': (14.2, 8.8, F2 + 0.5)}.items()}
# The openings, from the outer face of the front to the inner wall.
for f, u0, u1, z0, z1, depth in ((LOAN_WINDOW, 0.26, 5.36, -0.43, 1.56, 0.2), (LOAN_DOOR, 0.95, 1.84, F1, F1 + 2.07, 0.2),
                                 (LOAN_DOOR, 0.14, 0.81, -0.34, 1.36, 0.2), (SOUTH, 0.19, 4.83, -0.63, 1.26, 0.225),
                                 (EAST, 0.21, 7.26, -0.63, 1.26, 0.225), (CORNER, 0.635, 2.475, F2, HW[1], 0.225),
                                 (CORNER, 0.18, 0.565, -0.63, 1.26, 0.225), (CORNER, 2.545, 2.93, -0.63, 1.26, 0.225)):
    p.openings.append({'low': (u0, 0.0, z0), 'high': (u1, depth, z1), 'axis': 1, 'rows': f.rows @ building.rows,
                       'origin': world(*f.origin)})
EYES = [world(*q) for q in ((-2.8, -3.7, F1 + 1.65), (-2.0, 0.5, F1 + 1.65), (-3.2, 3.5, F1 + 1.65), (-1.5, -4.8, F1 + 1.65),
                            (0.5, 3.0, F1 + 1.65), (2.3, 0.0, F1 + 1.65), (14.2, -7.2, F2 + 1.65), (8.0, -6.5, F2 + 1.65),
                            (5.5, -1.0, F2 + 1.65), (9.4, -1.0, F2 + 1.65), (14.6, -1.5, F2 + 1.65), (10.0, 1.8, F2 + 1.65),
                            (7.0, 6.5, F2 + 1.65), (13.5, 6.0, F2 + 1.65))]


def own_checks():
    out = []
    for name, people in CROWDS.items():
        for model, x, y, z, _, anim, _ in people:
            if 'Sit' in anim or 'SEAT' in anim:
                continue
            out += ['ped %d stands in %s' % (model, what) for what, lo, hi in SOLIDS
                    if lo[2] < z + 1.7 and hi[2] > z + 0.1 and lo[0] - 0.22 < x < hi[0] + 0.22 and lo[1] - 0.22 < y < hi[1] + 0.22]
    return out


def views():
    folder = p.save()
    things = p.things()

    def eye(e, t, size=(800, 500), fov=80, **kw):
        return scene.picture(kw.pop('things', things), world(*e), world(*t), size, fov, **kw)

    def sheet(name, shots):
        im = Image.new('RGB', (1600, 500 * ((len(shots) + 1) // 2)))
        for i, v in enumerate(shots):
            im.paste(v, (800 * (i % 2), 500 * (i // 2)))
        im.save(os.path.join(folder, name))

    progress = Image.new('RGB', (1600, 900))
    for i, (e, t, fov) in enumerate((((-3.3, -5.9, F1 + 1.9), (0.0, 1.5, F1 + 0.9), 85), ((14.8, -6.9, F2 + 1.9), (6.0, 0.0, F2 + 0.8), 85),
                                     ((-12, -3, 1.3), (0, -0.5, 0.6), 75), ((22, -15, 3.0), (12, -5, 0.5), 70))):
        progress.paste(eye(e, t, (800, 450), fov), (800 * (i % 2), 450 * (i // 2)))
    progress.save(os.path.join(folder, 'progress.png'))
    sheet('views_loan.png', [eye((-2.6, -3.7, F1 + 1.65), (0.5, 1.0, F1 + 1.1)), eye((-3.6, 1.5, F1 + 1.65), (1.0, -0.6, F1 + 1.1)),
                             eye((-0.6, 3.0, F1 + 1.65), (-3.4, 6.0, F1 + 0.8)), eye((-0.4, -2.6, F1 + 1.65), (-2.2, -6.0, F1 + 1.0)),
                             eye((0.9, 2.2, F1 + 1.7), (-3.5, -3.5, F1 + 1.0)), eye((1.6, 2.6, F1 + 1.7), (3.4, -3.5, F1 + 0.8)),
                             eye((1.7, -1.0, F1 + 1.7), (3.0, 5.5, F1 + 0.8)), eye((-2.2, 4.0, F1 + 1.65), (-4.6, -1.0, F1 + 1.0)),
                             eye((-12, 3.0, 1.2), (-4, 0, 0.5), fov=65), eye((-7.5, -5.5, 1.0), (-3.8, -3.2, 0.4), fov=65)])
    sheet('views_tools.png', [eye((14.7, -7.4, F2 + 1.7), (8.0, -2.0, F2 + 0.9)), eye((8.8, -7.8, F2 + 1.75), (4.5, -5.0, F2 + 1.0)),
                              eye((7.3, -0.5, F2 + 1.65), (4.3, -0.5, F2 + 1.4)), eye((5.3, -3.9, F2 + 1.65), (4.3, 2.0, F2 + 1.3)),
                              eye((9.3, -4.6, F2 + 1.9), (9.3, 2.0, F2 + 0.8)), eye((12.5, -0.3, F2 + 1.7), (11.0, 3.2, F2 + 1.0)),
                              eye((11.5, -5.0, F2 + 1.7), (14.5, -1.0, F2 + 0.8)), eye((15.5, -0.5, F2 + 1.7), (8.0, -6.5, F2 + 0.8)),
                              eye((5.6, 3.8, F2 + 1.75), (10.0, 9.5, F2 + 0.9)), eye((13.0, 4.0, F2 + 1.75), (15.5, 9.5, F2 + 0.6)),
                              eye((9.0, 8.0, F2 + 1.7), (8.3, 10.0, F2 + 1.2), fov=75), eye((15.0, 8.5, F2 + 1.75), (6.0, 3.5, F2 + 0.8)),
                              eye((12.0, -15, 1.2), (12, -8, 0.4), fov=65), eye((21, -13, 1.2), (14.8, -7.6, 0.2), fov=65),
                              eye((23, -2, 1.3), (16, -2.5, 0.3), fov=65), eye((18.0, -10.8, 0.9), (15.2, -8.0, 0.0), fov=65)])
    mid = p.building.position[2]
    sheet('views_above.png', [eye((5.5, 0.4, 34), (5.5, 0.5, 0), fov=45, cut=mid + 1.9), eye((5.5, 0.4, 34), (5.5, 0.5, 0), fov=45, cut=mid + 0.3, collision=True)])


if __name__ == '__main__':
    for t in p.things():
        for part in t.parts:
            for mat in part.materials:
                if mat['texture']:
                    txd.image(t.archive, mat['texture'])
    problems = p.check(EYES) + own_checks() + sets.clashes(p)
    print('\n'.join(problems) or 'every check passed')
    views()
    print(p.save())
