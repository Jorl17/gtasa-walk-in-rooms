"""The walk-in lobby of All Saints General Hospital, Los Santos: the glass doors at the top of the steps, a waiting room where one
takes a number, a reception behind thick glass, a treatment room behind a curtain, a closed lift and the locked doors to the wards.

CJ wakes up on the pavement in front of this hospital (1180.8, -1325.6) and the ambulance is parked there, so everything we add is at
or behind the painted doors of the building.

Rooms are measured from O, the middle of the doorway at floor level: x = 0 at the door wall and negative into the building, y along the
front with +y to the north, z above the floor of the landing."""
import functools
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import col
import cut
import dff
import life
import people as people_
import scene
import script
import sets
import txd
from place import Place
from script import number

p = Place('HospitalAllSaints', 'hospital_law', (1134.25, -1338.08), 19600)

O = p.building.local((1171.73, -1323.54, 14.40))
F, H = 0.01, 3.2                              # floor and ceiling
BACK, FRONT, SOUTH, NORTH = -12.0, -0.15, -6.9, 7.1
GLAZED, TOP = 3.84, 2.53                      # half width and height of the painted doors, which become glass
DOORS_AT = (-1.92, 1.92)                      # the middle of each double door
OFFICE_X, OFFICE_Y = -8.2, -2.0               # the reception office is behind x and south of y
TREAT_X, TREAT_Y = -7.6, 3.6                  # the treatment room is behind x and north of y


def L(x, y, z=0.0):
    """A point of the room in the frame of the building."""
    return (O[0] + x, O[1] + y, O[2] + z)


def W(x, y, z=0.0):
    """A point of the room in the world."""
    return p.world(L(x, y, z))[0]


# ---------------------------------------------------------------------------------------------------------------- textures
def noise(size, base, spread, seed, blur=0.0):
    rng = np.random.default_rng(seed)
    a = np.clip(np.array(base, float) + rng.normal(0, spread, (size, size, 1)), 0, 255).astype(np.uint8)
    im = Image.fromarray(a)
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im


def floor_tiles():
    """Four speckled vinyl tiles of 50 cm, two shades, with their seams."""
    rng = np.random.default_rng(5)
    im = Image.new('RGB', (256, 256))
    d = ImageDraw.Draw(im)
    for i in range(2):
        for j in range(2):
            c = (192, 186, 170) if (i + j) % 2 == 0 else (174, 174, 160)
            d.rectangle((i * 128, j * 128, i * 128 + 127, j * 128 + 127), fill=c)
    a = np.array(im, float) + rng.normal(0, 7, (256, 256, 1))
    dots = rng.random((256, 256))
    a[dots > 0.975] -= 34
    a[dots < 0.02] += 30
    a[::128, :] -= 30
    a[:, ::128] -= 30
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def ceiling_tiles():
    im = noise(128, (214, 212, 204), 6, 9)
    d = ImageDraw.Draw(im)
    d.line((0, 0, 127, 0), fill=(160, 158, 150), width=3)
    d.line((0, 0, 0, 127), fill=(160, 158, 150), width=3)
    return im


PAINT = p.texture('ar_h_paint', noise(32, (232, 232, 232), 4, 1), plain=True)
PLASTER = p.texture('ar_h_plaster', noise(128, (236, 236, 236), 9, 2, 0.8), plain=True)
TILE = p.texture('ar_h_floor', floor_tiles(), plain=True)
CEIL = p.texture('ar_h_ceil', ceiling_tiles(), plain=True)
WOOD = p.texture('cj_lightwood', like=('bitsnbobs', 'cj_lightwood'))
GLASS = sets.glass(p)


def font(size, name='arialbd.ttf'):
    return ImageFont.truetype('C:/Windows/Fonts/' + name, size)


# All signs and papers are on one picture, so that they cost one draw call.
SHEET = Image.new('RGB', (1024, 1024), (128, 128, 128))
CARDS, RECTS = {}, {}


def paste(name, im):
    CARDS[name] = im


def pack_sheet():
    """Put the signs on the sheet, the highest first, in rows."""
    x = y = high = 0
    for name, im in sorted(CARDS.items(), key=lambda q: -q[1].height):
        if x + im.width > 1024:
            x, y, high = 0, y + high + 2, 0
        assert y + im.height <= 1024, 'the sheet of signs is full at ' + name
        SHEET.paste(im, (x, y))
        RECTS[name] = (x + 0.5, y + 0.5, x + im.width - 0.5, y + im.height - 0.5)
        x, high = x + im.width + 2, max(high, im.height)


def card(size, lines, ground=(232, 228, 214), ink=(30, 34, 40), border=None, face='arialbd.ttf'):
    """A sign with centred lines: (y, height of the letters, text, colour)."""
    im = Image.new('RGB', size, ground)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((4, 4, size[0] - 5, size[1] - 5), outline=border, width=4)
    for line in lines:
        y, high, text = line[:3]
        colour = line[3] if len(line) > 3 else ink
        while d.textlength(text, font=font(high, face)) > size[0] * 0.88:
            high -= 1
        d.text((size[0] / 2, y), text, font=font(high, face), fill=colour, anchor='mm')
    return im


def note(size, texts, tape=True):
    """A note that somebody wrote by hand, with a strip of tape."""
    im = card(size, [(y, h, t) for y, h, t in texts], ground=(240, 236, 206), ink=(34, 40, 92), face='segoepr.ttf')
    if tape:
        ImageDraw.Draw(im).rectangle((size[0] // 2 - 28, 0, size[0] // 2 + 28, 14), fill=(190, 178, 132))
    return im


NAVY, RED, GREEN, CREAM = (34, 52, 86), (168, 38, 34), (44, 96, 72), (232, 228, 214)
paste('reception', card((512, 96), [(50, 60, 'RECEPTION', CREAM)], ground=NAVY, border=CREAM))
board = card((256, 192), [(30, 30, 'NOW SERVING', CREAM)], ground=(22, 22, 24), border=(120, 120, 120))
ImageDraw.Draw(board).text((128, 118), '84', font=font(128), fill=(255, 66, 44), anchor='mm')
paste('board', board)
paste('take', card((256, 96), [(30, 32, 'TAKE A NUMBER', CREAM), (70, 26, 'and have a seat', CREAM)], ground=RED, border=CREAM))
paste('ticket', card((128, 176), [(22, 18, 'ALL SAINTS'), (44, 14, 'your number'), (100, 64, '131'), (152, 13, 'Please keep it')],
                     ground=(238, 234, 220)))
paste('joke', note((256, 144), [(48, 30, 'Please take a number.'), (100, 30, 'Yes, even for that.')]))
paste('wards', card((384, 128), [(34, 40, 'WARDS', CREAM), (80, 26, 'Staff only', CREAM), (108, 22, 'Visitors ring the bell', CREAM)],
                    ground=NAVY, border=CREAM))
paste('treatment', card((256, 64), [(33, 34, 'TREATMENT 1', CREAM)], ground=GREEN, border=CREAM))
paste('lift', card((192, 64), [(33, 38, 'LIFT', CREAM)], ground=NAVY, border=CREAM))
paste('emergency', card((512, 64), [(33, 36, 'EMERGENCY  \u00b7  OPEN 24 HOURS', CREAM)], ground=RED, border=CREAM))
paste('hours', card((192, 256), [(34, 26, 'VISITING', NAVY), (64, 26, 'HOURS', NAVY), (116, 30, '2 - 4 pm'), (156, 30, '7 - 8 pm'),
                                 (204, 17, 'Two visitors to a bed.'), (230, 17, 'Ask the nurse first.')], border=NAVY))
smoke = card((192, 256), [(212, 30, 'NO SMOKING', RED)], border=RED)
d = ImageDraw.Draw(smoke)
d.rectangle((48, 96, 130, 112), fill=(244, 244, 240), outline=(60, 60, 60))
d.rectangle((130, 96, 148, 112), fill=(196, 130, 60))
d.ellipse((36, 40, 156, 160), outline=RED, width=12)
d.line((54, 58, 138, 142), fill=RED, width=12)
paste('smoking', smoke)
paste('flu', card((192, 256), [(38, 34, 'FLU SHOTS', GREEN), (100, 26, 'Fridays'), (134, 26, '9 to noon'), (192, 18, 'No appointment.'),
                               (218, 18, 'Bring your card.')], border=GREEN))
paste('hands', card((192, 256), [(44, 30, 'PLEASE', NAVY), (82, 30, 'WASH', NAVY), (120, 30, 'YOUR HANDS', NAVY), (184, 18, 'Colds travel.'),
                                 (210, 18, 'Do not take one home.')], border=NAVY))
paste('cards', card((384, 64), [(33, 28, 'Insurance cards at the window', NAVY)], border=NAVY))
paste('kids', card((384, 64), [(33, 34, "CHILDREN'S CORNER", CREAM)], ground=(206, 112, 40), border=CREAM))
clock = Image.new('RGB', (128, 128), (60, 60, 64))
d = ImageDraw.Draw(clock)
d.ellipse((4, 4, 123, 123), fill=(236, 234, 224), outline=(40, 40, 44), width=4)
for k in range(12):
    a = k * math.pi / 6
    d.line((64 + 46 * math.sin(a), 64 - 46 * math.cos(a), 64 + 54 * math.sin(a), 64 - 54 * math.cos(a)), fill=(30, 30, 30), width=4)
d.line((64, 64, 64 + 26, 64 + 14), fill=(20, 20, 20), width=6)
d.line((64, 64, 64 - 8, 64 - 44), fill=(20, 20, 20), width=4)
d.ellipse((59, 59, 69, 69), fill=(150, 30, 30))
paste('clock', clock)
calendar = card((160, 208), [(26, 26, 'MARCH', RED), (54, 20, '1992')], ground=(240, 238, 228))
d = ImageDraw.Draw(calendar)
for k in range(31):
    x, y = 14 + 22 * (k % 7), 84 + 24 * (k // 7)  # 1 March 1992 was a Sunday
    d.text((x, y), str(k + 1), font=font(13, 'arial.ttf'), fill=(40, 40, 44))
paste('calendar', calendar)
# The film on the light box: a chest, blurred as an X-ray picture is.
xray = Image.new('L', (192, 224), 18)
d = ImageDraw.Draw(xray)
d.ellipse((22, 30, 92, 190), fill=46)
d.ellipse((100, 30, 170, 190), fill=46)
for k in range(8):
    y = 40 + 19 * k
    d.arc((24, y, 130, y + 62), 190, 268, fill=132, width=6)
    d.arc((62, y, 168, y + 62), 272, 350, fill=132, width=6)
for k in range(15):
    d.rounded_rectangle((88, 14 + 14 * k, 104, 24 + 14 * k), 3, fill=176)
d.ellipse((84, 112, 130, 178), fill=92)
d.line((96, 34, 30, 20), fill=150, width=7)
d.line((96, 34, 162, 20), fill=150, width=7)
xray = xray.filter(ImageFilter.GaussianBlur(2.2))
ImageDraw.Draw(xray).text((10, 204), 'L', font=font(16), fill=210)
paste('exit', card((192, 64), [(33, 40, 'EXIT', CREAM)], ground=GREEN, border=CREAM))
paste('xray', Image.merge('RGB', (xray, xray, xray.point(lambda v: min(255, int(v * 1.12) + 6)))))
chart = card((192, 256), [(34, 54, 'E'), (84, 40, 'F P'), (124, 30, 'T O Z'), (158, 22, 'L P E D'), (188, 17, 'P E C F D'), (214, 13, 'E D F C Z P'), (236, 10, 'F E L O P Z D')], ground=(240, 240, 234))
paste('chart', chart)
paste('letters', card((192, 64), [(33, 46, 'A    B    C', (40, 40, 40))], ground=(236, 222, 170)))
paste('coffee', card((192, 96), [(32, 34, 'HOT COFFEE', CREAM), (72, 22, '25 cents', CREAM)], ground=(96, 58, 36), border=CREAM))
paste('sugar', note((192, 96), [(34, 26, 'No sugar.'), (68, 26, 'Sorry.')]))
pack_sheet()
SIGNS = p.texture('ar_h_signs', SHEET)


# ---------------------------------------------------------------------------------------------------------------- meshes
LAMPS = [(x, y) for x in (-2.2, -5.6) for y in (-4.6, -0.6, 3.4)] + [(-10.2, -4.4), (-10.2, 0.4), (-9.8, 5.4), (-2.2, 6.0)]


class Mesh:
    """Faces in room coordinates for one model, coloured in their points, with their collision boxes."""

    def __init__(self):
        self.faces, self.boxes = {}, []

    def quad(self, corners, normal, texture=PAINT, colour=(255, 255, 255), uv=None, tile=1.0, glow=False):
        c = np.array(corners, float)
        if uv is None:
            n = int(np.argmax(np.abs(normal)))
            a, b = [k for k in range(3) if k != n]
            uv = [(q[a] / tile, -q[b] / tile) for q in c]
        uv = list(uv)
        if np.cross(c[1] - c[0], c[2] - c[0]) @ np.asarray(normal, float) < 0:
            c, uv = c[::-1], uv[::-1]
        self.faces.setdefault(texture, []).append((c, np.asarray(normal, float) / np.linalg.norm(normal), uv, colour, glow))

    def rect(self, axis, at, a, b, facing, texture=PAINT, colour=(255, 255, 255), tile=1.0, size=1.4, glow=False):
        """A rectangle at `at` of `axis`, from a to b on the other two axes, in pieces so that the light can change over it."""
        o = [i for i in range(3) if i != axis]
        n = [max(1, int(math.ceil((b[i] - a[i]) / size - 1e-6))) for i in (0, 1)]
        normal = np.zeros(3)
        normal[axis] = facing
        for i in range(n[0]):
            for j in range(n[1]):
                corners = []
                for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    q = np.zeros(3)
                    q[axis] = at
                    q[o[0]] = a[0] + (b[0] - a[0]) * (i + di) / n[0]
                    q[o[1]] = a[1] + (b[1] - a[1]) * (j + dj) / n[1]
                    corners.append(q)
                self.quad(corners, normal, texture, colour, None, tile, glow)

    def box(self, low, high, colour, texture=PAINT, solid=False, skip='', tile=1.0, glow=False, size=3.0):
        """skip: faces that nobody sees, letters of xXyYzZ."""
        for i, letter in enumerate('xXyYzZ'):
            if letter not in skip:
                axis, side = divmod(i, 2)
                o = [k for k in range(3) if k != axis]
                self.rect(axis, (low, high)[side][axis], (low[o[0]], low[o[1]]), (high[o[0]], high[o[1]]), 2 * side - 1, texture, colour, tile, size, glow)
        if solid:
            self.boxes.append((low, high))

    def solid(self, low, high):
        self.boxes.append((low, high))

    def rod(self, a, b, radius, colour, sides=6):
        a, b = np.array(a, float), np.array(b, float)
        along = (b - a) / np.linalg.norm(b - a)
        side = np.cross(along, (0, 0, 1) if abs(along[2]) < 0.9 else (1, 0, 0))
        side /= np.linalg.norm(side)
        other = np.cross(along, side)
        ring = [radius * (math.cos(t) * side + math.sin(t) * other) for t in np.arange(sides) * 2 * math.pi / sides]
        for k in range(sides):
            u, v = ring[k], ring[(k + 1) % sides]
            self.quad([a + u, a + v, b + v, b + u], u + v, PAINT, colour)
        for end, way in ((a, -along), (b, along)):
            for k in range(1, sides - 1):
                self.quad([end + ring[0], end + ring[k], end + ring[k + 1], end + ring[0]], way, PAINT, colour)

    def ball(self, centre, radius, colour):
        centre = np.array(centre, float)
        at = lambda i, j: centre + radius * np.array([math.cos(j) * math.cos(i), math.cos(j) * math.sin(i), math.sin(j)])
        for k in range(8):
            for m in range(5):
                i0, i1 = k * math.pi / 4, (k + 1) * math.pi / 4
                j0, j1 = -math.pi / 2 + m * math.pi / 5, -math.pi / 2 + (m + 1) * math.pi / 5
                corners = [at(i0, j0), at(i1, j0), at(i1, j1), at(i0, j1)]
                normal = at((i0 + i1) / 2, (j0 + j1) / 2) - centre
                self.quad(corners, normal, PAINT, colour if k % 2 else (240, 236, 220))

    def sign(self, name, centre, normal, width, height, glow=False):
        """A sign of the sheet that someone who looks at it reads from left to right."""
        right = {(1, 0, 0): (0, 1, 0), (-1, 0, 0): (0, -1, 0), (0, 1, 0): (-1, 0, 0), (0, -1, 0): (1, 0, 0), (0, 0, 1): (0, 1, 0)}[tuple(normal)]
        up = (-1, 0, 0) if normal[2] else (0, 0, 1)
        c, r, u = np.array(centre, float), np.array(right) * width / 2, np.array(up) * height / 2
        x0, y0, x1, y1 = RECTS[name]
        self.quad([c - r - u, c + r - u, c + r + u, c - r + u], normal, SIGNS, (255, 255, 255),
                  [(x0 / 1024, y1 / 1024), (x1 / 1024, y1 / 1024), (x1 / 1024, y0 / 1024), (x0 / 1024, y0 / 1024)], glow=glow)

    def make(self, label):
        origin = np.array(L(-6, 0, 0))
        v, t, mat, uv, normal, day, night, materials = [], [], [], [], [], [], [], []
        for m, (texture, faces) in enumerate(self.faces.items()):
            materials.append(dff.material(texture))
            for corners, n, st, colour, glow in faces:
                base = len(v)
                for q, s in zip(corners, st):
                    v.append(np.array(L(*q)) - origin)
                    uv.append(s)
                    normal.append(n)
                    near = min(math.hypot(q[0] - x, q[1] - y) for x, y in LAMPS)
                    light = 1.0 if glow else float(np.clip(0.75 - 0.07 * near + 0.02 * n[2], 0.5, 0.73))
                    if not glow and n[2] < -0.5:
                        light *= 0.93
                    day.append((*np.clip(np.array(colour) * light, 0, 255), 255))
                    night.append((*np.clip(np.array(colour) * light * (1 if glow else np.array((0.82, 0.79, 0.73))), 0, 255), 255))
                t += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
                mat += [m, m]
        part = dff.Part(np.array(v), t, mat, materials, uv, np.array(normal), np.array(day, np.uint8), np.array(night, np.uint8))
        c = col.Collision('new', 0)
        for low, high in self.boxes:
            c.boxes.append((*(np.array(L(*low)) - origin), *(np.array(L(*high)) - origin), 1, 0, 187, 0))
        return p.make([part], tuple(origin), c, name='ar_hosp_' + label)


shell, fit, small, glazing = Mesh(), Mesh(), Mesh(), Mesh()

# ---------------------------------------------------------------------------------------------------------------- walls
UPPER, DADO, RAIL = (232, 226, 208), (146, 176, 160), (112, 84, 62)
STEEL, DARK, WHITE = (150, 156, 160), (52, 54, 58), (240, 240, 234)


def wall(axis, at, a, b, facing, z0=0.0, z1=H):
    """One face of a wall with the green lower part and its rail. axis 0: a wall along y at x = at; 1: along x at y = at."""
    span = lambda lo, hi: ((a, lo), (b, hi))
    for lo, hi, colour in ((0.0, 1.05, DADO), (1.05, H, UPPER)):
        lo, hi = max(lo, z0), min(hi, z1)
        if hi - lo > 0.01:
            shell.rect(axis, at, (a, lo), (b, hi), facing, PLASTER, colour, 1.6)
    if z0 < 1.0 and z1 > 1.1:
        low, high = [0, 0, 1.04], [0, 0, 1.11]
        low[axis], high[axis] = sorted((at, at + facing * 0.025))
        low[1 - axis], high[1 - axis] = a, b
        shell.box(low, high, RAIL, skip=('x' if facing > 0 else 'X') if axis == 0 else ('y' if facing > 0 else 'Y'))


def partition(axis, at, a, b, holes=()):
    """A wall of 12 cm with two faces. holes: (from, to, bottom, top)."""
    cuts, done = sorted(holes), a
    pieces = []
    for h0, h1, bottom, top in cuts:
        pieces.append((done, h0, 0.0, H))
        if bottom > 0:
            pieces.append((h0, h1, 0.0, bottom))
        pieces.append((h0, h1, top, H))
        done = h1
    pieces.append((done, b, 0.0, H))
    for s0, s1, z0, z1 in pieces:
        if s1 - s0 < 0.02:
            continue
        for side in (-1, 1):
            wall(axis, at + side * 0.06, s0, s1, side, z0, z1)
        low, high = [0, 0, z0], [0, 0, z1]
        low[axis], high[axis] = at - 0.06, at + 0.06
        low[1 - axis], high[1 - axis] = s0, s1
        shell.solid(tuple(low), tuple(high))
    for s, way in ((a, -1), (b, 1)):
        shell.rect(1 - axis, s, (at - 0.06, 0.0), (at + 0.06, H), way, PLASTER, UPPER)
    for h0, h1, bottom, top in cuts:  # the inside faces of the openings
        for s, way in ((h0, 1), (h1, -1)):
            shell.rect(1 - axis, s, (at - 0.06, bottom), (at + 0.06, top), way, PLASTER, UPPER)
        low, high = [0, 0], [0, 0]
        low[axis], high[axis] = at - 0.06, at + 0.06
        low[1 - axis], high[1 - axis] = h0, h1
        shell.rect(2, top, (low[0], low[1]), (high[0], high[1]), -1, PLASTER, UPPER)


# The outer walls of the room. The front one has the wide opening of the doors.
wall(0, BACK, SOUTH, NORTH, 1)
wall(0, FRONT, SOUTH, -GLAZED, -1)
wall(0, FRONT, GLAZED, NORTH, -1)
wall(0, FRONT, -GLAZED, GLAZED, -1, TOP, H)
wall(1, SOUTH, BACK, FRONT, 1)
wall(1, NORTH, BACK, FRONT, -1)
for low, high in (((BACK - 0.15, SOUTH, 0), (BACK, NORTH, H)), ((BACK, SOUTH - 0.15, 0), (FRONT, SOUTH, H)), ((BACK, NORTH, 0), (FRONT, NORTH + 0.15, H)),
                  ((FRONT, SOUTH, 0), (-0.02, -GLAZED, H)), ((FRONT, GLAZED, 0), (-0.02, NORTH, H)), ((FRONT, -GLAZED, TOP), (-0.02, GLAZED, H)),
                  ((BACK, SOUTH, -0.25), (FRONT, NORTH, F)), ((BACK, SOUTH, H), (FRONT, NORTH, H + 0.1))):
    shell.solid(low, high)
shell.rect(2, F, (BACK, SOUTH), (FRONT, NORTH), 1, TILE, (245, 245, 240), 1.0, 1.5)
shell.rect(2, F + 0.001, (FRONT - 0.05, -GLAZED), (0.1, GLAZED), 1, PLASTER, (130, 132, 134))  # the threshold
shell.solid((FRONT, -GLAZED, -0.25), (0.02, GLAZED, F - 0.002))
shell.rect(2, H, (BACK, SOUTH), (FRONT, NORTH), -1, CEIL, (255, 255, 252), 0.6, 1.5)
for y, way in ((-GLAZED, 1), (GLAZED, -1)):
    shell.rect(1, y, (FRONT, 0), (0.0, TOP), way, PAINT, (170, 172, 172))
shell.rect(2, TOP, (FRONT, -GLAZED), (0.0, GLAZED), -1, PAINT, (170, 172, 172))

# The reception office and the treatment room.
partition(0, OFFICE_X, SOUTH, OFFICE_Y + 0.06, holes=((-6.2, -2.6, 1.05, 2.3),))
partition(1, OFFICE_Y, BACK, OFFICE_X - 0.06, holes=((-10.525, -9.635, 0.0, 2.07),))
partition(0, TREAT_X, TREAT_Y - 0.06, NORTH, holes=((4.15, 5.75, 0.0, 2.2),))
partition(1, TREAT_Y, BACK, TREAT_X - 0.06)

# Lines on the floor that show the way, as hospitals paint them.
for colour, points in (((46, 92, 160), [(-0.5, -1.7), (-6.9, -1.7), (-6.9, -4.4), (-7.95, -4.4)]),
                       ((168, 52, 44), [(-0.5, 1.7), (-3.0, 1.7), (-3.0, 3.6), (-6.7, 3.6), (-6.7, 5.2), (-7.55, 5.2)])):
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        shell.rect(2, F + 0.004, (min(x0, x1) - 0.04, min(y0, y1) - 0.04), (max(x0, x1) + 0.04, max(y0, y1) + 0.04), 1, PLASTER, colour, 1.0, 3.0)
# A mat inside each door.
for y in DOORS_AT:
    shell.rect(2, F + 0.008, (-1.35, y - 0.85), (-0.3, y + 0.85), 1, PLASTER, (92, 88, 80), 0.5)

# Ceiling lamps: a tube in a steel tray.
for x, y in LAMPS:
    shell.box((x - 0.2, y - 0.66, H - 0.07), (x + 0.2, y + 0.66, H), STEEL, skip='Zz')
    shell.rect(2, H - 0.07, (x - 0.2, y - 0.66), (x + 0.2, y + 0.66), -1, PAINT, (255, 252, 236), glow=True)

# ---------------------------------------------------------------------------------------------------------------- the glass front
METAL = (118, 122, 126)


def bar(y0, y1, z0, z1):
    shell.box((-0.11, y0, z0), (-0.03, y1, z1), METAL, solid=True)


for y0, y1 in ((-3.84, -3.78), (-2.90, -2.84), (-1.0, -0.94), (-0.03, 0.03), (0.94, 1.0), (2.84, 2.90), (3.78, 3.84)):
    bar(y0, y1, 0.0, TOP)
for y0, y1 in ((-3.78, -2.90), (-0.94, -0.03), (0.03, 0.94), (2.90, 3.78)):
    bar(y0, y1, 0.0, 0.12)
    bar(y0, y1, TOP - 0.06, TOP)
    for way in (-1, 1):
        glazing.rect(0, -0.07 + way * 0.004, (y0, 0.12), (y1, TOP - 0.06), way, GLASS, (255, 255, 255), size=3.0)
    glazing.solid((-0.085, y0, 0.0), (-0.055, y1, TOP))
for cy in DOORS_AT:
    bar(cy - 0.92, cy + 0.92, 2.07, 2.13)
    bar(cy - 0.92, cy + 0.92, TOP - 0.06, TOP)
    for way in (-1, 1):
        glazing.rect(0, -0.07 + way * 0.004, (cy - 0.92, 2.13), (cy + 0.92, TOP - 0.06), way, GLASS, (255, 255, 255), size=3.0)
    glazing.solid((-0.085, cy - 0.92, 2.07), (-0.055, cy + 0.92, TOP))
for y in DOORS_AT:
    small.sign('emergency', (-0.028, y, 2.3), (1, 0, 0), 1.6, 0.2)
    small.rect(0, -0.029, (y - 0.8, 2.2), (y + 0.8, 2.4), -1, PAINT, RED)  # its back
    small.sign('exit', (-0.116, y, 2.33), (-1, 0, 0), 0.5, 0.17)
    small.box((-0.114, y - 0.27, 2.235), (-0.03, y + 0.27, 2.425), STEEL)

# A steel trim around the whole opening on the outside, which covers the edge of the painted doors of the building.
for low, high in (((-GLAZED - 0.04, 0.0), (-GLAZED + 0.04, TOP + 0.05)), ((GLAZED - 0.04, 0.0), (GLAZED + 0.04, TOP + 0.05)),
                  ((-GLAZED + 0.04, TOP - 0.04), (GLAZED - 0.04, TOP + 0.05))):
    shell.box((-0.005, low[0], low[1]), (0.006, high[0], high[1]), METAL, PLASTER)

# ---------------------------------------------------------------------------------------------------------------- reception
# Thick glass in a steel frame, a ledge, a tray for papers and holes to talk through.
X = OFFICE_X
for y0, y1, z0, z1 in ((-6.2, -6.12, 1.05, 2.3), (-2.68, -2.6, 1.05, 2.3), (-4.44, -4.36, 1.05, 2.3), (-6.12, -2.68, 2.22, 2.3), (-6.12, -2.68, 1.05, 1.1)):
    fit.box((X - 0.075, y0, z0), (X + 0.075, y1, z1), STEEL)
for y0, y1 in ((-6.12, -4.44), (-4.36, -2.68)):
    for x, way in ((X - 0.03, -1), (X + 0.03, 1)):
        glazing.rect(0, x, (y0, 1.1), (y1, 2.22), way, GLASS, (200, 240, 225), size=3.0)
glazing.solid((X - 0.04, -6.2, 1.05), (X + 0.04, -2.6, 2.3))
for x, way in ((X + 0.0315, 1), (X - 0.0315, -1)):
    plate = [(x, -3.55 + 0.14 * math.cos(a), 1.55 + 0.14 * math.sin(a)) for a in np.arange(12) * math.pi / 6 + math.pi / 12]
    for k in range(1, 11, 2):
        small.quad([plate[0], plate[k], plate[k + 1], plate[(k + 2) % 12]], (way, 0, 0), PAINT, STEEL)
for k in range(19):
    ring, a = (0, 0) if k == 0 else (0.05, k * math.pi / 3) if k < 7 else (0.1, k * math.pi / 6)
    y, z = -3.55 + ring * math.cos(a), 1.55 + ring * math.sin(a)
    for x, way in ((X + 0.033, 1), (X - 0.033, -1)):
        small.rect(0, x, (y - 0.012, z - 0.012), (y + 0.012, z + 0.012), way, PAINT, DARK)
fit.box((X + 0.06, -6.3, 1.0), (X + 0.34, -2.5, 1.05), WHITE, WOOD, solid=True, tile=1.0)
for y in (-6.1, -4.4, -2.7):
    fit.box((X + 0.06, y - 0.025, 0.82), (X + 0.22, y + 0.025, 1.0), STEEL)
fit.box((X - 0.14, -3.85, 1.051), (X + 0.2, -3.25, 1.068), (96, 100, 104))
small.sign('reception', (X + 0.068, -4.9, 2.62), (1, 0, 0), 1.7, 0.32)
small.sign('board', (X + 0.068, -2.9, 2.7), (1, 0, 0), 0.72, 0.54, glow=True)
small.sign('cards', (X + 0.068, -5.3, 0.78), (1, 0, 0), 0.9, 0.15)
small.sign('hands', (X + 0.068, -6.55, 1.62), (1, 0, 0), 0.36, 0.48)

# Behind the glass: the desk of the nurse.
fit.box((-8.65, -6.45, 0.70), (-8.26, -2.4, 0.74), WHITE, WOOD, solid=True)
for y in (-6.45, -4.0, -2.45):
    fit.box((-8.62, y, 0.0), (-8.28, y + 0.05, 0.70), (182, 178, 164), solid=True)
# Her screen: a thick tube that looks at her, and a keyboard.
fit.box((-8.55, -5.35, 0.75), (-8.40, -5.15, 0.80), (206, 198, 176))
fit.box((-8.62, -5.45, 0.80), (-8.30, -5.05, 1.12), (214, 206, 184))
fit.box((-8.625, -5.41, 0.84), (-8.621, -5.09, 1.08), (48, 84, 74), glow=True, skip='X')
fit.box((-8.64, -4.95, 0.74), (-8.57, -4.55, 0.765), (206, 198, 176))
fit.solid((-8.64, -5.45, 0.74), (-8.3, -5.05, 1.12))
for k, (x, y) in enumerate(((-8.55, -4.3), (-8.6, -3.3), (-8.45, -2.85), (-8.6, -6.0))):
    small.box((x - 0.11, y - 0.15, 0.741), (x + 0.11, y + 0.15, 0.744 + 0.012 * (k % 3)), (244, 242, 230), skip='z')
# Filing cabinets, shelves of patient folders, the calendar and the clock on the back wall.
for k in range(4):
    y = -6.7 + 0.52 * k
    fit.box((BACK, y, 0.0), (BACK + 0.55, y + 0.5, 1.32), (128, 134, 128), solid=True, skip='x')
    for j in range(4):
        fit.box((BACK + 0.55, y + 0.03, 0.05 + 0.32 * j), (BACK + 0.562, y + 0.47, 0.34 + 0.32 * j), (156, 164, 156), skip='x')
        fit.box((BACK + 0.562, y + 0.17, 0.24 + 0.32 * j), (BACK + 0.585, y + 0.33, 0.27 + 0.32 * j), DARK, skip='x')
rng = np.random.default_rng(8)
for z in (1.1, 1.5, 1.9):
    fit.box((BACK, -4.4, z), (BACK + 0.3, -2.5, z + 0.03), WHITE, WOOD, skip='x')
    y = -4.36
    while y < -2.62:
        wide, tall = 0.035 + 0.04 * rng.random(), 0.25 + 0.07 * rng.random()
        colour = [(204, 178, 112), (172, 96, 74), (104, 138, 150), (190, 186, 168)][rng.integers(4)]
        small.box((BACK + 0.02, y, z + 0.03), (BACK + 0.26, y + wide, z + 0.03 + tall), colour, skip='xz')
        y += wide + 0.008
small.sign('calendar', (BACK + 0.012, -5.6, 1.85), (1, 0, 0), 0.34, 0.44)
small.sign('clock', (BACK + 0.012, -3.45, 2.6), (1, 0, 0), 0.34, 0.34)

# ---------------------------------------------------------------------------------------------------------------- back wall: lift and wards
# A lift with two steel doors, its frame, the lamp of the floors and the call button.
fit.box((BACK, 1.55, 0.0), (BACK + 0.07, 1.67, 2.22), (92, 96, 100), skip='x', solid=True)
fit.box((BACK, 3.13, 0.0), (BACK + 0.07, 3.25, 2.22), (92, 96, 100), skip='x', solid=True)
fit.box((BACK, 1.67, 2.1), (BACK + 0.07, 3.13, 2.22), (92, 96, 100), skip='x')
for y0, y1 in ((1.67, 2.395), (2.405, 3.13)):
    fit.box((BACK, y0, 0.0), (BACK + 0.035, y1, 2.1), (172, 176, 180), skip='x', solid=True)
fit.box((BACK + 0.001, 2.395, 0.0), (BACK + 0.02, 2.405, 2.1), DARK, skip='x')
fit.box((BACK, 2.15, 2.28), (BACK + 0.05, 2.65, 2.42), DARK, skip='x')
for k, y in enumerate((2.24, 2.4, 2.56)):
    small.box((BACK + 0.05, y - 0.035, 2.32), (BACK + 0.058, y + 0.035, 2.38), (255, 190, 60) if k == 0 else (90, 80, 60), skip='x', glow=k == 0)
small.box((BACK, 3.34, 1.02), (BACK + 0.03, 3.46, 1.22), STEEL, skip='x')
small.box((BACK + 0.03, 3.375, 1.09), (BACK + 0.042, 3.425, 1.14), (190, 50, 40), skip='x')
small.sign('lift', (BACK + 0.012, 2.4, 2.62), (1, 0, 0), 0.6, 0.2)
# The locked doors to the wards: two leaves with round windows and push plates.
fit.box((BACK, -1.26, 0.0), (BACK + 0.06, -1.16, 2.2), RAIL, skip='x', solid=True)
fit.box((BACK, 0.96, 0.0), (BACK + 0.06, 1.06, 2.2), RAIL, skip='x', solid=True)
fit.box((BACK, -1.16, 2.1), (BACK + 0.06, 0.96, 2.2), RAIL, skip='x')
for y0, y1, plate in ((-1.16, -0.105, -0.3), (-0.095, 0.96, 0.02)):
    fit.box((BACK, y0, 0.0), (BACK + 0.04, y1, 2.1), (112, 138, 126), skip='x', solid=True)
    cy = (y0 + y1) / 2
    for radius, deep, colour in ((0.2, 0.044, STEEL), (0.16, 0.047, (40, 56, 64))):
        ring = [(BACK + deep, cy + radius * math.cos(a), 1.55 + radius * math.sin(a)) for a in np.arange(12) * math.pi / 6 + math.pi / 12]
        for k in range(1, 11, 2):
            small.quad([ring[0], ring[k], ring[k + 1], ring[(k + 2) % 12]], (1, 0, 0), PAINT, colour)
    small.box((BACK + 0.04, plate, 0.98), (BACK + 0.052, plate + 0.16, 1.32), STEEL, skip='x')
    small.box((BACK + 0.04, y0 + 0.04, 0.05), (BACK + 0.048, y1 - 0.04, 0.3), STEEL, skip='x')
small.sign('wards', (BACK + 0.012, -0.1, 2.66), (1, 0, 0), 1.35, 0.45)
# A fire extinguisher and a bell push between the doors and the lift.
small.rod((BACK + 0.13, 1.3, 0.55), (BACK + 0.13, 1.3, 1.02), 0.09, (178, 36, 30), 8)
small.rod((BACK + 0.13, 1.3, 1.02), (BACK + 0.13, 1.3, 1.1), 0.03, DARK)
small.box((BACK, 1.24, 0.72), (BACK + 0.05, 1.36, 0.82), DARK, skip='x')
small.box((BACK, 1.2, 1.3), (BACK + 0.025, 1.3, 1.42), (196, 160, 80), skip='x')

# ---------------------------------------------------------------------------------------------------------------- the waiting room
ROWS = (-2.4, -4.0, -5.6)
SEATS = [-6.0 + 0.56 * k for k in range(5)]
SEAT_COLOURS = {-2.4: (208, 114, 52), -4.0: (208, 114, 52), -5.6: (62, 118, 130)}
RIGHT = [0.15 + 0.56 * k for k in range(4)]  # two shorter rows right of the middle aisle
BLOCKS = [(x, SEATS, SEAT_COLOURS[x]) for x in ROWS] + [(-4.3, RIGHT, (62, 118, 130)), (-5.9, RIGHT, (208, 114, 52))]
for x, seats_, colour in BLOCKS:
    for y in seats_:  # a moulded plastic seat that looks to the reception, which is toward -x
        fit.box((x - 0.22, y - 0.23, 0.42), (x + 0.20, y + 0.23, 0.46), colour)
        fit.box((x + 0.19, y - 0.22, 0.56), (x + 0.235, y + 0.22, 0.90), colour)
        small.box((x + 0.20, y - 0.10, 0.40), (x + 0.23, y - 0.07, 0.62), DARK, skip='zZ')
        small.box((x + 0.20, y + 0.07, 0.40), (x + 0.23, y + 0.10, 0.62), DARK, skip='zZ')
    low, high = seats_[0] - 0.23, seats_[-1] + 0.23
    fit.box((x - 0.02, low, 0.36), (x + 0.06, high, 0.42), DARK)
    for y in (low + 0.12, (low + high) / 2, high - 0.12):
        fit.box((x - 0.01, y - 0.03, 0.0), (x + 0.05, y + 0.03, 0.36), DARK, skip='zZ')
        fit.box((x - 0.2, y - 0.035, 0.0), (x + 0.24, y + 0.035, 0.035), DARK, skip='z')
    fit.solid((x - 0.22, low, 0.0), (x + 0.2, high, 0.46))
    fit.solid((x + 0.19, low, 0.46), (x + 0.235, high, 0.9))

# The post with the paper numbers, between the two doors, and the note on it.
TX, TY = -1.45, 0.0
fit.rod((TX, TY, 0.0), (TX, TY, 0.03), 0.2, DARK, 10)
fit.rod((TX, TY, 0.03), (TX, TY, 1.0), 0.035, STEEL, 8)
fit.box((TX - 0.09, TY - 0.13, 1.0), (TX + 0.09, TY + 0.13, 1.26), (178, 40, 34))
fit.box((TX - 0.028, TY - 0.3, 1.45), (TX + 0.0, TY + 0.3, 1.70), (178, 40, 34))
fit.rod((TX - 0.014, TY - 0.25, 1.26), (TX - 0.014, TY - 0.25, 1.46), 0.012, STEEL)
fit.rod((TX - 0.014, TY + 0.25, 1.26), (TX - 0.014, TY + 0.25, 1.46), 0.012, STEEL)
fit.solid((TX - 0.12, TY - 0.16, 0.0), (TX + 0.12, TY + 0.16, 1.26))
small.sign('take', (TX + 0.002, TY, 1.575), (1, 0, 0), 0.58, 0.22)
small.sign('take', (TX - 0.03, TY, 1.575), (-1, 0, 0), 0.58, 0.22)
small.sign('ticket', (TX + 0.094, TY, 1.075), (1, 0, 0), 0.09, 0.125)  # the next paper hangs out of the box
small.box((TX + 0.09, TY - 0.06, 1.14), (TX + 0.093, TY + 0.06, 1.155), DARK, skip='x')
small.sign('joke', (X + 0.068, -2.3, 1.55), (1, 0, 0), 0.36, 0.2)

# A rack of old magazines on the south wall.
MAGS = [p.texture(n, like=('gb_magazines01', n)) for n in ('gb_magazine01', 'gb_magazine02', 'gb_magazine03')]
for z in (1.0, 1.32):
    fit.box((-3.6, SOUTH, z - 0.02), (-2.2, SOUTH + 0.09, z), WHITE, WOOD, skip='y')
    fit.box((-3.6, SOUTH + 0.075, z), (-2.2, SOUTH + 0.09, z + 0.05), WHITE, WOOD)
    for k in range(5):
        x = -3.56 + 0.27 * k
        small.quad([(x, SOUTH + 0.072, z), (x + 0.22, SOUTH + 0.072, z), (x + 0.22, SOUTH + 0.022, z + 0.29), (x, SOUTH + 0.022, z + 0.29)], (0, 1, 0.17),
                   MAGS[(k + int(z > 1.2)) % 3], (255, 255, 255), [(1, 1), (0, 1), (0, 0), (1, 0)])
small.sign('flu', (-4.6, SOUTH + 0.012, 1.7), (0, 1, 0), 0.45, 0.6)
small.sign('smoking', (-1.2, SOUTH + 0.012, 1.75), (0, 1, 0), 0.42, 0.56)
small.sign('hours', (FRONT - 0.012, -5.4, 1.75), (-1, 0, 0), 0.5, 0.66)
small.sign('smoking', (BACK + 0.012, -1.62, 1.75), (1, 0, 0), 0.3, 0.4)
small.sign('hours', (-6.2, SOUTH + 0.012, 1.7), (0, 1, 0), 0.45, 0.6)

# ---------------------------------------------------------------------------------------------------------------- the children's corner
fit.rect(2, F + 0.012, (-3.8, 4.95), (-1.5, 7.0), 1, PLASTER, (196, 92, 70), 0.7, 3.0)
fit.rect(2, F + 0.016, (-3.62, 5.13), (-1.68, 6.82), 1, PLASTER, (232, 190, 92), 0.7, 3.0)
TBX, TBY = -2.55, 6.35
fit.box((TBX - 0.3, TBY - 0.3, 0.42), (TBX + 0.3, TBY + 0.3, 0.46), (240, 232, 200), solid=True)
for dx in (-0.26, 0.21):
    for dy in (-0.26, 0.21):
        fit.box((TBX + dx, TBY + dy, 0.0), (TBX + dx + 0.05, TBY + dy + 0.05, 0.42), (80, 130, 180), skip='zZ')
for side, colour in ((-1, (190, 60, 52)), (1, (70, 140, 90))):  # two small chairs that look at the table
    x = TBX + side * 0.55
    fit.box((x - 0.16, TBY - 0.16, 0.25), (x + 0.16, TBY + 0.16, 0.29), colour)
    fit.box((x + side * 0.13, TBY - 0.16, 0.291), (x + side * 0.16, TBY + 0.16, 0.62), colour)
    for dx in (-0.15, 0.11):
        for dy in (-0.15, 0.11):
            fit.box((x + dx, TBY + dy, 0.0), (x + dx + 0.04, TBY + dy + 0.04, 0.25), colour, skip='zZ')
    fit.solid((x - 0.16, TBY - 0.16, 0.0), (x + 0.16, TBY + 0.16, 0.29))
    fit.solid((min(x + side * 0.13, x + side * 0.16), TBY - 0.16, 0.29), (max(x + side * 0.13, x + side * 0.16), TBY + 0.16, 0.62))
# Toy 1: a tower of three blocks. Toy 2: a wooden truck. Toy 3: a ball.
for k, (dx, dy, colour) in enumerate(((0.0, 0.0, (206, 62, 48)), (0.012, -0.01, (66, 110, 186)), (-0.008, 0.012, (232, 188, 60)))):
    x, y, z = TBX + dx, TBY + dy, 0.46 + 0.1 * k
    small.box((x - 0.05, y - 0.05, z), (x + 0.05, y + 0.05, z + 0.1), colour, skip='z')
    x0, y0, x1, y1 = RECTS['letters']
    u0, u1 = (x0 + k * (x1 - x0) / 3) / 1024, (x0 + (k + 1) * (x1 - x0) / 3) / 1024
    small.quad([(x + 0.0505, y - 0.045, z + 0.005), (x + 0.0505, y + 0.045, z + 0.005), (x + 0.0505, y + 0.045, z + 0.095), (x + 0.0505, y - 0.045, z + 0.095)],
               (1, 0, 0), SIGNS, (255, 255, 255), [(u0, y1 / 1024), (u1, y1 / 1024), (u1, y0 / 1024), (u0, y0 / 1024)])
x, y = -3.15, 5.4
small.box((x - 0.2, y - 0.07, 0.06), (x + 0.2, y + 0.07, 0.1), (178, 132, 80), WOOD)
small.box((x - 0.2, y - 0.07, 0.1), (x - 0.07, y + 0.07, 0.24), (206, 62, 48))
small.box((x - 0.05, y - 0.065, 0.1), (x + 0.19, y + 0.065, 0.17), (80, 150, 90))
for dx in (-0.13, 0.12):
    small.rod((x + dx, y - 0.1, 0.055), (x + dx, y - 0.07, 0.055), 0.055, DARK, 8)
    small.rod((x + dx, y + 0.07, 0.055), (x + dx, y + 0.1, 0.055), 0.055, DARK, 8)
small.ball((-1.95, 5.35, 0.14), 0.12, (196, 50, 44))
small.sign('kids', (-2.55, NORTH - 0.012, 1.75), (0, -1, 0), 1.3, 0.22)

# ---------------------------------------------------------------------------------------------------------------- coffee and the north wall
# The coffee machine, with a dent in its front.
CX0, CX1, CY = -6.65, -5.9, NORTH - 0.6
BROWN = (122, 82, 58)
fit.box((CX0, CY, 0.0), (CX1, NORTH, 1.75), BROWN, skip='Yy', solid=True)
# The lower front is a fan of flat quads around the dent, and the dent itself is an uneven ring of triangles.
MX, MZ = (CX0 + CX1) / 2, 0.31
outer = [(CX1, CY, MZ), (CX1, CY, 0.62), (MX, CY, 0.62), (CX0, CY, 0.62), (CX0, CY, MZ), (CX0, CY, 0.0), (MX, CY, 0.0), (CX1, CY, 0.0)]
rim = [(MX - 0.03 + 0.19 * far * math.cos(k * math.pi / 4), CY, 0.34 + 0.15 * far * math.sin(k * math.pi / 4))
       for k, far in enumerate((1.0, 0.8, 1.05, 0.9, 0.75, 1.1, 0.85, 0.95))]
pit = (MX - 0.07, CY + 0.03, 0.37)
fit.rect(1, CY, (CX0, 0.62), (CX1, 1.75), -1, PAINT, BROWN)
for k in range(8):
    fit.quad([outer[k], outer[(k + 1) % 8], rim[(k + 1) % 8], rim[k]], (0, -1, 0), PAINT, BROWN)
    a, b = rim[k], rim[(k + 1) % 8]
    normal = np.cross(np.subtract(b, a), np.subtract(pit, a))
    if normal[1] > 0:
        normal = -normal
    shade = 1.0 - 0.14 * math.sin((k + 0.5) * math.pi / 4)  # the upper side of the dent is darker than the lower one
    fit.quad([a, b, pit, pit], normal, PAINT, tuple(min(255, c * shade) for c in BROWN))
fit.box((CX0 + 0.1, CY - 0.012, 0.82), (CX0 + 0.45, CY, 1.12), DARK, skip='Y')  # where the cup stands
fit.box((CX0 + 0.08, CY - 0.09, 0.8), (CX0 + 0.47, CY, 0.82), STEEL, skip='Y')
small.rod((CX0 + 0.28, CY - 0.05, 0.821), (CX0 + 0.28, CY - 0.05, 0.93), 0.038, (236, 232, 220), 8)
small.box((CX0 + 0.52, CY - 0.012, 0.85), (CX0 + 0.68, CY, 1.2), STEEL, skip='Y')
for k in range(3):
    small.box((CX0 + 0.55, CY - 0.024, 1.11 - 0.08 * k), (CX0 + 0.65, CY - 0.012, 1.15 - 0.08 * k), (200, 60, 44) if k == 0 else WHITE, skip='Y')
small.sign('coffee', ((CX0 + CX1) / 2, CY - 0.014, 1.5), (0, -1, 0), 0.6, 0.3)
small.sign('sugar', (CX0 + 0.42, CY + 0.001 - 0.014, 0.69), (0, -1, 0), 0.24, 0.12)
small.sign('hands', (-7.3, NORTH - 0.012, 1.65), (0, -1, 0), 0.36, 0.48)
small.sign('smoking', (-0.9, NORTH - 0.012, 1.75), (0, -1, 0), 0.34, 0.45)
small.sign('flu', (FRONT - 0.012, 6.2, 1.7), (-1, 0, 0), 0.45, 0.6)
small.sign('clock', (FRONT - 0.012, 5.2, 2.55), (-1, 0, 0), 0.38, 0.38)

# ---------------------------------------------------------------------------------------------------------------- the treatment room
small.sign('treatment', (TREAT_X + 0.068, 4.95, 2.45), (1, 0, 0), 0.9, 0.225)
# The curtain, half drawn, on a rail.
fit.rod((TREAT_X - 0.09, 4.1, 2.17), (TREAT_X - 0.09, 5.8, 2.17), 0.018, STEEL)
folds = [(TREAT_X - 0.09 + (0.055 if k % 2 else -0.025), 4.17 + 0.052 * k) for k in range(11)]
for (x0, y0), (x1, y1) in zip(folds, folds[1:]):
    for way in (1, -1):
        normal = np.cross((x1 - x0, y1 - y0, 0), (0, 0, 1)) * way
        light = (150, 196, 196) if (x1 > x0) == (way > 0) else (124, 172, 176)
        fit.quad([(x0, y0, 0.22), (x1, y1, 0.22), (x1, y1, 2.15), (x0, y0, 2.15)], normal, PAINT, light)
fit.solid((TREAT_X - 0.12, 4.15, 0.0), (TREAT_X - 0.02, 4.7, 2.15))
# The couch with its paper sheet and pillow.
fit.box((-11.92, 4.35, 0.56), (-11.2, 6.25, 0.64), (62, 116, 108), solid=True)
fit.box((-11.88, 4.4, 0.641), (-11.24, 5.85, 0.648), WHITE, skip='z')
fit.box((-11.84, 5.82, 0.648), (-11.28, 6.18, 0.74), WHITE, skip='z')
for x in (-11.86, -11.3):
    for y in (4.42, 6.14):
        fit.box((x, y, 0.0), (x + 0.05, y + 0.05, 0.56), STEEL, skip='zZ')
fit.box((-11.86, 4.42, 0.18), (-11.25, 6.19, 0.21), STEEL)
fit.solid((-11.92, 4.35, 0.0), (-11.2, 6.25, 0.56))
# The lamp on its arm from the ceiling.
fit.rod((-10.7, 5.3, H), (-10.7, 5.3, 2.45), 0.035, STEEL)
fit.rod((-10.7, 5.3, 2.45), (-11.45, 5.3, 2.05), 0.028, STEEL)
fit.rod((-11.45, 5.3, 2.05), (-11.55, 5.3, 1.88), 0.24, (206, 208, 200), 12)
for k in range(1, 11):
    ring = [(-11.55 + 0.19 * math.cos(a), 5.3 + 0.19 * math.sin(a), 1.877) for a in (0.0, k * math.pi / 6, (k + 1) * math.pi / 6)]
    fit.quad(ring + ring[:1], (-0.45, 0, -0.9), PAINT, (255, 250, 214), glow=True)
# The medicine cabinet: a white cupboard below and one with glass doors above, with bottles.
fit.box((-11.95, 6.6, 0.0), (-10.95, NORTH, 0.86), WHITE, solid=True, skip='Y')
fit.box((-11.97, 6.57, 0.86), (-10.93, NORTH, 0.9), STEEL, skip='Y')
fit.box((-11.455, 6.59, 0.06), (-11.445, 6.6, 0.82), DARK, skip='Y')
for x in (-11.56, -11.36):
    small.box((x, 6.57, 0.52), (x + 0.02, 6.6, 0.66), STEEL, skip='Y')
fit.box((-11.9, 7.03, 1.2), (-11.0, NORTH, 1.95), (206, 210, 204), skip='Y')
fit.solid((-11.9, 6.82, 1.2), (-11.0, NORTH, 1.95))
for x0, x1 in ((-11.9, -11.86), (-11.47, -11.43), (-11.04, -11.0)):
    fit.box((x0, 6.82, 1.2), (x1, 7.03, 1.95), WHITE)
for z in (1.2, 1.45, 1.7, 1.93):
    fit.box((-11.86, 6.82, z), (-11.04, 7.03, z + 0.02), WHITE)
    if z < 1.9:
        x = -11.82
        while x < -11.12:
            wide, tall = 0.04 + 0.03 * rng.random(), 0.09 + 0.09 * rng.random()
            if not -11.5 < x + wide / 2 < -11.4:
                colour = [(150, 92, 46), (226, 224, 214), (80, 130, 160), (170, 60, 50)][rng.integers(4)]
                small.rod((x + wide / 2, 6.93, z + 0.02), (x + wide / 2, 6.93, z + 0.02 + tall), wide / 2, colour)
            x += wide + 0.03
glazing.rect(1, 6.815, (-11.86, 1.22), (-11.04, 1.93), -1, GLASS, (255, 255, 255), size=3.0)
# An eye chart, and a drip stand with its bag of salt water.
small.sign('chart', (BACK + 0.012, 4.55, 1.65), (1, 0, 0), 0.45, 0.6)
DX, DY = -11.65, 6.42
fit.rod((DX, DY, 0.0), (DX, DY, 1.75), 0.014, STEEL)
fit.rod((DX - 0.1, DY, 1.75), (DX + 0.1, DY, 1.75), 0.012, STEEL)
for a in (0.0, 2.1, 4.2):
    fit.rod((DX, DY, 0.03), (DX + 0.2 * math.cos(a), DY + 0.2 * math.sin(a), 0.03), 0.016, DARK)
small.box((DX + 0.04, DY - 0.05, 1.48), (DX + 0.1, DY + 0.05, 1.7), (196, 214, 222))
fit.solid((DX - 0.08, DY - 0.08, 0.0), (DX + 0.08, DY + 0.08, 1.75))
# The X-ray on its light box.
fit.box((-10.7, 7.04, 1.18), (-9.8, NORTH, 2.12), STEEL, skip='Y')
fit.rect(1, 7.039, (-10.66, 1.22), (-9.84, 2.08), -1, PAINT, (236, 244, 255), glow=True)
small.sign('xray', (-10.25, 7.034, 1.65), (0, -1, 0), 0.66, 0.77, glow=True)
# A sink with a tap on the side wall, a stool, and a steel tray on legs.
SY = TREAT_Y + 0.06
fit.box((-9.3, SY, 0.72), (-8.7, SY + 0.42, 0.86), WHITE, skip='yZ', solid=True)
for low, high in (((-9.3, SY, 0.86), (-9.24, SY + 0.42, 0.88)), ((-8.76, SY, 0.86), (-8.7, SY + 0.42, 0.88)),
                  ((-9.24, SY + 0.36, 0.86), (-8.76, SY + 0.42, 0.88)), ((-9.24, SY, 0.86), (-8.76, SY + 0.1, 0.88))):
    fit.box(low, high, WHITE, skip='z')
fit.rect(2, 0.861, (-9.24, SY + 0.1), (-8.76, SY + 0.36), 1, PAINT, (176, 186, 190))
fit.rod((-9.0, SY + 0.2, 0.0), (-9.0, SY + 0.2, 0.72), 0.07, WHITE, 8)
small.sign('hands', (-9.0, SY + 0.012, 1.45), (0, 1, 0), 0.33, 0.44)
sets.tap(p, L(-9.0, SY + 0.05, F + 0.88), 90, reach=0.15, high=0.14)
fit.rod((-10.5, 3.98, 0.0), (-10.5, 3.98, 0.48), 0.03, STEEL)
fit.solid((-10.67, 3.81, 0.0), (-10.33, 4.15, 0.54))
fit.rod((-10.5, 3.98, 0.48), (-10.5, 3.98, 0.54), 0.17, DARK, 10)
fit.rod((-10.5, 3.98, 0.0), (-10.5, 3.98, 0.03), 0.2, DARK, 8)
fit.box((-11.9, 3.75, 0.82), (-11.3, 4.15, 0.85), STEEL, solid=True)
for x in (-11.88, -11.35):
    for y in (3.77, 4.1):
        fit.box((x, y, 0.0), (x + 0.03, y + 0.03, 0.82), STEEL, skip='zZ')
for k in range(3):
    small.rod((-11.78 + 0.17 * k, 3.95, 0.85), (-11.78 + 0.17 * k, 3.95, 0.93 + 0.03 * k), 0.045, [(236, 234, 224), (150, 92, 46), (200, 204, 208)][k], 8)

# ---------------------------------------------------------------------------------------------------------------- models and game furniture
def put(number_, x, y, spin=0, z=0.0):
    """A model of the game with the middle of its footprint at (x, y), turned by `spin` degrees."""
    thing = p.add(number_, L(x, y, z))
    points = np.vstack([q.v for q in thing.parts]) @ sets.turn(spin)
    low, high = points.min(0), points.max(0)
    middle = (low + high) / 2
    thing.position = p.world(L(x - middle[0], y - middle[1], z - low[2] + F))[0]
    thing.rows = sets.turn(spin) @ p.building.rows
    return thing


put(1369, -0.75, 4.5, -90)          # the wheelchair, waiting by the doors with its seat to the room
put(1997, -9.3, 3.05, 90)           # a trolley along the corridor wall
fit.boxes.append(((-10.31, 2.59, 0.0), (-8.3, 3.51, 0.95)))
put(2001, -0.65, 6.55)
put(2001, -0.65, -6.35)
put(1806, -9.38, -4.4, -90)         # the chair of the nurse looks to +x, the glass
sets.drinks_machine(p, L(-4.6, NORTH, F), 270, kinds=('snacks',), waste_bin=False)
sets.telephone(p, L(-8.48, -3.75, 0.74), 180, colour=(206, 196, 170))
sets.cup(p, L(-8.62, -3.1, 0.74), 180, mug=True)

shell.make('shell')
fit.make('fit')
small.make('small')
panes = glazing.make('glass')
panes.flags = 4  # see-through, drawn last

# ---------------------------------------------------------------------------------------------------------------- the building
low, high = np.array(L(-0.1, -GLAZED, -0.02)), np.array(L(0.02, GLAZED, TOP))
p.map_lines.append('NoOccluder=1161.94, -1316.49, 12.1555')
p.change_building([cut.part(q, low, high) for q in p.building.parts],
                  cut.collision(p.building.collision, L(-0.1, -GLAZED, 0.006), L(0.02, GLAZED, TOP)))

# ---------------------------------------------------------------------------------------------------------------- doors and the zone
entrance = []
for cy in DOORS_AT:
    entrance += [p.door('shop_narrow', L(-0.07, cy - 0.95, F), 90), p.door('shop_narrow', L(-0.07, cy + 0.95, F), 270)]
staff = p.door('office', L(-10.555, OFFICE_Y, F), 0)

low, high = p.box()
p.ini = '''[Indoor.HospitalAllSaints]
Box=%.1f,%.1f,%.1f, %.1f,%.1f,%.1f
Sky=4
Windows=1
''' % (*(low - (0, 0, 0.5)), *(high + (0, 0, 0.5)))

# ---------------------------------------------------------------------------------------------------------------- health
# A first aid kit in the treatment room. With pickup type 15 of the game, it comes back slowly after CJ takes it.
FIRST_AID, COMES_BACK_SLOWLY = 1240, 15
KIT = W(-9.45, 6.45, 0.6)


def first_aid(name, point):
    """Return a script that makes the pickup once, when CJ is near. A saved game can still contain an earlier pickup at this point, so we
    remove it first. We do not make the pickup again when CJ comes back, so leaving does not refill it."""
    centre = tuple(float(v) for v in point)
    x, y, z = centre
    area = (x - 0.3, x + 0.3, y - 0.3, y + 0.3, z - 0.5, z + 0.5)
    f, W_, IF, JUMP, GO = people_.f, people_.WAIT, people_.IF, people_.JUMP, people_.GO
    out = [[0x0000, []], [0x03A4, [(0xE, name)]],
           [W_, [number(1000)]], [IF, [number(1)]], [0x0256, [number(0)]], people_.near(people_.PLAYER, centre, 45), [JUMP, [('label', 2)]],
           [0x0AA5, [number(people_.REMOVE_PICKUPS), number(6), number(6), *map(f, reversed(area)), (script.END, b'')]],
           [0x032B, [number(FIRST_AID), number(COMES_BACK_SLOWLY), number(0), *map(f, centre), (3, 0)]],  # we can use any model with this command
           [W_, [number(60000)]], [GO, [('label', 9)]]]
    return people_.check(script.write(out))


p.script('AR HospitalFirstAid', first_aid(b'ARHOSFA', KIT))

# ---------------------------------------------------------------------------------------------------------------- people
# Two nurses work in shifts behind the glass, and a doctor comes through.
h = life.Home(p)


def point(name, x, y, z=F):
    h.point(name, *L(x, y, z))


point('landing', 0.9, -1.92, 0.01)
point('foot', 5.2, -1.92, -1.40)
point('street', 7.6, 2.2, -1.34)
point('door', -1.1, -1.92)
point('aisle', -1.1, -1.0)
point('middle', -6.9, -1.0)
point('staff', -10.07, -1.2)
point('office', -10.07, -2.9)
point('nurse', -8.86, -3.0)
point('north', -6.9, 4.9)
point('curtain', -8.2, 5.2)
point('treat', -10.0, 5.0)
point('filing', -10.6, -4.5)
h.link('street', 'foot', 'landing', 'door', 'aisle', 'middle', 'staff', 'office', 'nurse')
h.link('middle', 'north', 'curtain', 'treat')
h.link('office', 'filing')
h.away(*L(7.6, 11.0, -1.32))
h.away_during('AMBULAN', 'TAXIODD')     # the ambulance brings its patients to this door
h.spot('desk', 'nurse', L(-9.36, -4.4)[:2], (1, 0), 'at_table', L(0, 0, F)[2], up=0.08)
h.spot('files', 'filing', L(-11.0, -5.6)[:2], (-1, 0), 'look', L(0, 0, F)[2])
h.spot('window', 'nurse', L(-9.4, -2.75)[:2], (1, -0.3), 'stand', L(0, 0, F)[2])
h.spot('film', 'treat', L(-10.25, 6.15)[:2], (0, 1), 'look', L(0, 0, F)[2])
h.spot('rounds', 'treat', L(-10.6, 4.95)[:2], (-1, 0), 'stand', L(0, 0, F)[2])
h.spot('call', 'north', L(-7.0, 4.3)[:2], (1, -0.4), 'talk', L(0, 0, F)[2])
h.person(148, 'woman', {6: 'desk', 11: 'files', 12: 'desk', 18: 'out'})
h.person(150, 'woman', {18: 'desk', 2: ('window', 'files'), 4: 'desk', 6: 'out'})
h.person(70, 'man', {7: 'film', 9: 'call', 10: 'out', 13: 'rounds', 15: 'film', 16: 'out', 21: 'call', 23: 'out'})

# Three patients are always waiting: an old woman who reads, a man who stares at the board, and a young man who cannot sit still.
WAITING = [(129, ROWS[0], SEATS[3], -0.04, 'INT_OFFICE, OFF_Sit_Read'),
           (58, ROWS[1], SEATS[1], 0.10, 'PED, SEAT_idle'),
           (23, ROWS[2], SEATS[4], 0.28, 'FOOD, FF_Sit_Look')]
p.ini += '\n[Crowd.HospitalAllSaints]\nCenter=%.2f,%.2f,%.2f\nRadius=45\n' % tuple(W(-5, 0, 1)) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, 90\nPed%dAnim=%s\n' % (i + 1, model, *W(x, y, F + 1.0 + up), i + 1, anim)
    for i, (model, x, y, up, anim) in enumerate(WAITING))
p.explain('the place still has a [Crowd.] section', 'the crowd is three patients, and the people of the day plan are two nurses and a doctor')

# ---------------------------------------------------------------------------------------------------------------- what must work
p.street = W(1.0, -1.92, 0.5)
for cy in DOORS_AT:
    p.opening(L(-0.15, cy - 0.92, 0.0), L(0.0, cy + 0.92, 2.07), axis=0)
    p.opening(L(-0.15, cy - 0.92, 2.13), L(0.0, cy + 0.92, TOP - 0.06), axis=0)
for y0, y1 in ((-3.78, -2.90), (-0.94, -0.03), (0.03, 0.94), (2.90, 3.78)):
    p.opening(L(-0.15, y0, 0.12), L(0.0, y1, TOP - 0.06), axis=0)

p.goals = {'inside the doors': W(-1.0, -1.92, 0.55), 'the other door': W(-1.0, 1.92, 0.55), 'at the reception window': W(-7.4, -4.4, 0.55),
           'behind the glass': W(-10.0, -3.9, 0.55), 'at the doors to the wards': W(-11.2, -0.1, 0.55), 'at the lift': W(-11.2, 2.2, 0.55),
           'in the treatment room': W(-10.0, 5.0, 0.55), 'at the snack machine': W(-4.6, 5.7, 0.55), 'in the children\'s corner': W(-3.6, 5.6, 0.55),
           'between the rows': W(-4.8, -4.4, 0.55)}
EYES = [W(x, y, F + 1.65) for x, y in ((-1.0, -1.92), (-1.0, 1.92), (-1.0, 0.0), (-3.2, -0.5), (-7.3, -4.4), (-4.8, -4.4), (-1.6, -5.8), (-6.5, 0.5),
                                       (-11.0, -0.1), (-10.2, 2.2), (-6.8, 5.0), (-3.4, 5.0), (-10.2, 4.8), (-8.8, 5.6), (-10.4, -3.4), (-10.0, -5.8),
                                       (-1.0, 6.0), (-0.9, -4.5))]


SMALL_IMAGE = txd.image


def look(eye, target, size=(1600, 1000), fov=75, **kw):
    return scene.picture(p.things(), W(*eye), W(*target), size, fov, **kw)


def saved(picture, name):
    path = os.path.join(p.save(), name)
    picture.save(path + '.new.png')
    os.replace(path + '.new.png', path)


def large_textures(on):
    """The kit pictures shrink every texture to 128 points, which blurs the signs. Read them larger for our pictures, but not for
    the checks."""
    txd.image = functools.lru_cache(None)(lambda archive, texture, size=512: SMALL_IMAGE(archive, texture, size)) if on else SMALL_IMAGE


def progress():
    large_textures(True)
    saved(look((-0.45, 3.0, 2.5), (-7.6, -2.0, 0.6), (1600, 900), 96), 'progress.png')
    large_textures(False)


VIEWS = {'in_from_the_door': ((-0.5, -1.9, 1.7), (-8.0, -1.0, 1.0), 90), 'reception': ((-4.6, -1.0, 1.7), (-8.4, -4.4, 1.3), 75),
         'waiting': ((-7.4, -1.2, 2.0), (-2.0, -5.0, 0.7), 80), 'north': ((-1.0, 2.0, 1.9), (-5.5, 7.0, 0.7), 85),
         'back_wall': ((-6.4, 0.4, 1.7), (-12.0, 0.8, 1.3), 75), 'children': ((-0.9, 4.0, 1.7), (-3.4, 6.6, 0.3), 75),
         'treatment': ((-7.9, 4.4, 1.9), (-11.4, 6.2, 0.9), 90), 'treatment_back': ((-11.3, 4.0, 1.9), (-8.0, 6.3, 1.0), 95),
         'office': ((-9.0, -2.4, 1.9), (-11.4, -5.8, 0.8), 95), 'office_desk': ((-11.3, -2.8, 2.0), (-8.6, -5.0, 0.8), 85),
         'to_the_doors': ((-6.8, 0.6, 1.7), (0.0, 0.0, 1.1), 85), 'door_close': ((-1.4, -0.3, 1.6), (0.0, -2.2, 1.2), 75),
         'coffee': ((-5.7, 4.9, 1.6), (-6.4, 6.6, 0.8), 70),
         'from_the_landing': ((3.4, -0.6, 1.65), (-3.0, -0.2, 1.0), 80), 'from_the_street': ((14.0, -0.2, 0.5), (0.0, 0.0, 0.9), 55)}

if __name__ == '__main__':
    print(p.save(), 'models used', p.used)
    progress()
    if 'views' not in sys.argv:
        problems = p.check(EYES)
        print('\n'.join(map(str, problems)) or 'every check passed')
    else:
        large_textures(True)
        folder = os.path.join(p.save(), 'views')
        os.makedirs(folder, exist_ok=True)
        for name, (eye, target, fov) in VIEWS.items():
            if len(sys.argv) < 3 or name in sys.argv:
                look(eye, target, fov=fov, swings=None).save(os.path.join(folder, name + '.png'))
        if len(sys.argv) < 3 or 'plan' in sys.argv:
            scene.picture(p.things(), W(-5.6, 0.1, 17.5), W(-5.61, 0.1, 0), (1600, 1000), 62, cut=W(0, 0, 2.9)[2], swings=p).save(
                os.path.join(folder, 'plan.png'))
