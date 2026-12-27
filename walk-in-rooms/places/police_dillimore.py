"""The police station of Dillimore, with the look of the police room of the game (interior 6).

In the frame of the building the street is at +x. Ground floor: the public lobby behind the front door, a counter window to the squad
room, evidence and interview rooms, the back door, the locker room with showers, and in the north wing the cells. A stair behind the
lobby goes up to the detectives and on to the roof, so that the back door and the roof door of Enterable Hidden Interiors are one walk.

The story does not touch this station: it is open from the start, and no mission plays in it. So nothing here tells of a mission."""
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import col
import cut
import dff
import doors
import people as people_
import pictures
import scene
import stairs
import txd
from place import Place
import sets

p = Place('PoliceDillimore', 'sw_copshop', (628, -572), 12680)

F0, F1, ROOF = -4.90, -1.69, 3.31  # ground floor (the front porch), upper floor, roof
C0, C1 = -1.95, 0.75  # ceilings
HUT_TOP = 6.20
X0, X1, Y0, Y1 = -15.55, 5.09, -5.80, 16.40  # main block, inside the walls
WX0, WX1, WY0, WY1 = -11.55, 1.10, 16.75, 31.40  # north wing
AY0, AY1 = 0.80, 8.45  # the walls of the closed archive upstairs, south of the detectives and west of the landing
UX0 = -5.60  # the upper floor ends here, the rest is a closed attic
SX0, SX1, SY0, SY1, SYH = -3.30, -0.05, 8.40, 14.00, 12.00  # stairwell; above the upper floor it ends at SYH, under the roof hut
PX = 0.10  # the partition between the lobby and the squad room
FR = (3.45, 3.42, 7.16)  # recess of the front door: inner wall x, its two sides y
BR = (-13.75, -10.00, -5.05)  # recess of the back door: sides x, inner wall y
HEAD = 2.07

# 1. Textures of the police room of the game.
INT = {'WALL_UP': ('genintintpoliceb', 'coptop_blue'), 'WALL_LOW': ('genintintpoliceb', 'copbtm_green'),
       'BROWN': ('genintintpoliceb', 'coptop_brown'), 'PINK': ('genintintpoliceb', 'coptop_pink'), 'LOBBY_FLOOR': ('genintintpoliceb', 'pol_flr164'),
       'BORDER': ('genintintpoliceb', 'pol_flr2'), 'CHECK': ('genintintpoliceb', 'pol_flr3'), 'CARPET': ('genintintpoliceb', 'p_floor3'),
       'CELL_WALL': ('genintintpoliceb', 'cop_cellwall'), 'CELL_FLOOR': ('genintintpoliceb', 'cop_cellfloor'),
       'TILE_UP': ('genintintpoliceb', 'breezewall'), 'TILE_LOW': ('genintintpoliceb', 'breezewall2'), 'LOCKER': ('genintintpoliceb', 'lockers'),
       'COUNTER': ('genintintpoliceb', 'p_countr'), 'STAIR': ('genintintpoliceb', 'pol_stairs2'),
       'BENCH': ('genintintpoliceb', 'cop_bench'), 'BARS': ('genintintpolicea', 'copcell_bars'), 'NOTICE': ('genintintpolicea', 'cop_notice'),
       'TARGET': ('police_props_un', 'cj_mantarget'), 'LAMP': ('int_policea03a', 'striplight1'), 'METAL': ('police_props', 'cj_sheetmetal'),
       'WOOD': ('genintintpolicea', 'la_kitch3'), 'CUSHION': ('cj_office', 'cj_cushion2'), 'PLASTIC': ('cj_office', 'cj_plastic'),
       'DRAWERS': ('police_props', 'filling')}
T = {key: p.texture(name, like=(archive, name)) for key, (archive, name) in INT.items()}
T['BRICK'] = p.texture('sw_brick05', like=('cunte_cop', 'sw_brick05'))
T['CEIL'] = p.texture('ar_ceil', like=('genintintpoliceb', 'pol_flr164'))
T['GLASS'] = sets.glass(p)
T['IRON'] = p.texture('ar_iron', Image.new('RGB', (16, 16), (40, 40, 44)), plain=True)
doors.model('office')  # its textures
T['WOODTRIM'] = p.texture('ar_trim', Image.fromarray(txd.image('ar_doors', 'osa_lspd_mahog')).convert('RGB'), plain=True)
T['STALL'] = p.texture('ar_stall', Image.new('RGB', (16, 16), (146, 150, 152)), plain=True)
T['FELT'] = p.texture('ar_felt', Image.new('RGB', (16, 16), (104, 30, 34)), plain=True)
T['WHITE'] = p.texture('ar_white', Image.new('RGB', (16, 16), (208, 206, 196)), plain=True)
T['GOLD'] = p.texture('ar_gold', Image.new('RGB', (16, 16), (214, 172, 66)), plain=True)


def font(size, name='arialbd.ttf'):
    return ImageFont.truetype('C:/Windows/Fonts/' + name, size)


def sign(rows, size=(512, 128), ground=(222, 216, 196), ink=(40, 32, 26), border=True):
    rng = np.random.default_rng(len(rows[0][2]))
    a = np.array(ground, float) - rng.random(size[::-1])[..., None] * 18
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((4, 4, size[0] - 5, size[1] - 5), outline=ink, width=4)
    for y, height, text in rows:
        while d.textlength(text, font=font(height)) > size[0] * 0.86:
            height -= 1
        d.text((size[0] / 2, y), text, font=font(height), fill=ink, anchor='mm')
    return im


def case_board():
    """The board of the detectives: photos of places of the county and a piece of its map, joined by red strings."""
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name)
    os.makedirs(folder, exist_ok=True)
    rng = np.random.default_rng(6)
    im = Image.fromarray(np.clip(np.array((150.0, 112, 74)) + rng.normal(0, 14, (256, 512, 1)), 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    # (file, eye, target): the gas station across the road, a street of Blueberry, the farms and the hills.
    views = (('gas', (640, -590, 24), (662, -562, 17)), ('blueberry', (255, -190, 12), (215, -150, 4)),
             ('farm', (-60, -60, 22), (-20, 0, 5)), ('mine', (850, -30, 80), (815, -90, 66)), ('road', (600, -420, 30), (660, -480, 18)))
    pins = []
    for (name, eye, target), (x, y) in zip(views, ((14, 20), (370, 14), (26, 146), (384, 150), (196, 162))):
        path = os.path.join(folder, 'case_%s.png' % name)
        if not os.path.exists(path):
            pictures.photo(eye, target, (112, 84)).save(path)
        d.rectangle((x - 4, y - 4, x + 115, y + 95), fill=(226, 222, 208))
        im.paste(Image.open(path).convert('RGB'), (x, y))
        pins.append((x + 56, y + 2))
    im.paste(pictures.state_map((350, -850), (950, -450), (168, 112)).convert('RGB'), (172, 34))
    for k, pin in enumerate(pins):
        end = (210 + 24 * k, 70 + 12 * (k % 3))
        d.line((pin, end), fill=(176, 30, 24), width=3)
        for q in (pin, end):
            d.ellipse((q[0] - 4, q[1] - 4, q[0] + 4, q[1] + 4), fill=(200, 40, 30))
    d.rectangle((0, 0, 511, 255), outline=(92, 66, 40), width=8)
    return im


def height_chart():
    im = sign(((0, 10, ' '),), (128, 512), (214, 210, 198), border=False)
    d = ImageDraw.Draw(im)
    for cm in range(105, 216, 5):
        y = int((220 - cm) / 120 * 511)
        d.line((6, y, 120 if cm % 10 == 0 else 44, y), fill=(30, 28, 26), width=4 if cm % 10 == 0 else 2)
        if cm % 10 == 0:
            d.text((118, y - 3), '%d\'%d"' % divmod(round(cm / 2.54), 12), font=font(22), fill=(30, 28, 26), anchor='rd')
    return im


def county_map():
    low, high, size = (-200, -1000), (1300, 0), (1024, 512)
    im = pictures.state_map(low, high, size).convert('RGB')
    d = ImageDraw.Draw(im)
    for name, x, y in (('DILLIMORE', 660, -560), ('BLUEBERRY', 200, -180), ('RED COUNTY', 700, -120)):
        d.text(pictures.on_map(x, y, low, high, size), name, font=font(38), fill=(255, 255, 255), anchor='mm', stroke_width=3, stroke_fill=(20, 16, 12))
    d.rectangle((0, 0, 1023, 511), outline=(226, 218, 196), width=12)
    return im


def box_label():
    """The label on a box of the evidence room."""
    im = sign(((22, 34, 'EVIDENCE'), (64, 24, 'Case no. ........'), (100, 24, 'Red County Sheriff')), (256, 128))
    return im


def wall_clock():
    im = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((2, 2, 125, 125), fill=(226, 222, 208), outline=(34, 30, 28), width=8)
    for hour in range(12):
        a = hour * math.pi / 6
        d.line((64 + 45 * math.sin(a), 64 - 45 * math.cos(a), 64 + 54 * math.sin(a), 64 - 54 * math.cos(a)), fill=(34, 30, 28), width=4)
    d.line((64, 64, 40, 46), fill=(34, 30, 28), width=7)  # ten past ten
    d.line((64, 64, 92, 42), fill=(34, 30, 28), width=5)
    return im


SIGNS = {
    'box': box_label(),
    'rights': sign(((44, 36, 'KNOW YOUR'), (90, 44, 'RIGHTS'), (148, 20, 'You have the right'), (174, 20, 'to remain silent.'),
                    (206, 20, 'You have the right'), (232, 20, 'to a lawyer.')), (256, 256)),
    'armory': sign(((64, 60, 'ARMORY'),)),
    'desk': sign(((44, 52, 'FRONT DESK'), (96, 26, 'Please wait here'))),
    'private': sign(((64, 56, 'OFFICERS ONLY'),)),
    'cells': sign(((64, 60, 'HOLDING CELLS'),)),
    'detect': sign(((64, 60, 'DETECTIVES'),)),
    'evidence': sign(((64, 60, 'EVIDENCE ROOM'),)),
    'interview': sign(((64, 60, 'INTERVIEW'),)),
    'chief': sign(((64, 60, 'CHIEF OF POLICE'),)),
    'booking': sign(((64, 60, 'BOOKING'),)),
}
PAPER = {name: p.texture('ar_s_' + name, picture) for name, picture in SIGNS.items()}
PAPER['chart'] = p.texture('ar_chart', height_chart())
PAPER['map'] = p.texture('ar_map', county_map())
PAPER['case'] = p.texture('ar_case', case_board())
PAPER['clock'] = p.texture('ar_clock', wall_clock(), plain=True)
T['CARDBOARD'] = p.texture('ar_cardboard', Image.new('RGB', (16, 16), (166, 130, 86)), plain=True)
T['MIRROR'] = p.texture('ar_mirror', Image.new('RGB', (16, 16), (74, 88, 98)), plain=True)

# 2. Meshes. Lamps light the faces; every storey has its own.
LAMPS = {F0: [(2.3, -2.5), (2.3, 2.0), (2.3, 10.0), (2.3, 14.0), (-3.0, 1.0), (-7.5, 2.0), (-7.5, 7.0), (-7.0, 12.5), (-2.0, -3.5), (-8.0, -3.4),
              (-12.8, -2.8), (-12.8, 4.0), (-12.8, 10.0), (-13.3, 15.0), (-5.4, 19.5), (-5.4, 24.0), (-1.2, 20.0), (-1.2, 25.0), (-9.3, 29.6),
              (-2.5, 29.6), (-1.7, 11.0)],
         F1: [(2.3, 2.6), (2.3, 6.6), (-3.0, 2.6), (-3.0, 6.6), (2.3, 9.6), (2.5, 14.0), (-1.7, 11.0)],
         ROOF: [(-1.7, 9.4)]}


def shade(v):
    light = np.empty(len(v))
    for i, q in enumerate(v):
        floor = F0 if q[2] < F1 - 0.05 else F1 if q[2] < 1.6 else ROOF
        near = min(math.hypot(q[0] - x, q[1] - y) for x, y in LAMPS[floor])
        light[i] = np.clip(172 - 15 * near, 82, 165)
    day = np.stack([light, light, light * 0.97, np.full(len(v), 255)], 1).astype(np.uint8)
    night = np.stack([light * 0.84, light * 0.81, light * 0.75, np.full(len(v), 255)], 1).astype(np.uint8)
    return day, night


class Mesh:
    """Faces in metres of the building, each visible from the side that `facing` points to. solid: they also stop people. A flat
    rectangle and a box stop people with a box of collision, which the game finds much faster than faces. Only slopes use faces."""

    def __init__(self):
        self.v, self.t, self.mat, self.uv, self.names, self.hard, self.boxes = [], [], [], [], [], [], []

    def quad(self, corners, facing, texture, uv, solid=False):
        c, uv = np.array(corners, float), np.array(uv, float)
        if np.cross(c[1] - c[0], c[2] - c[0]) @ np.array(facing, float) < 0:
            c, uv = c[::-1], uv[::-1]
        if texture not in self.names:
            self.names.append(texture)
        base = len(self.v)
        self.v += list(c)
        self.uv += list(uv)
        self.t += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
        self.mat += [self.names.index(texture)] * 2
        self.hard += [solid] * 2

    def rect(self, axis, at, facing, a, b, texture, scale=(1.0, 1.0), size=2.4, solid=True, fit=False, top=None):
        """A rectangle in the plane `axis` = at, from a to b on the other two axes, in pieces so that the light can change over it.
        scale: metres for one picture. fit: the whole picture once, upright and not mirrored for someone who looks at it.
        top: the height at which a picture begins. None: a whole number of pictures above height 0."""
        others = [i for i in range(3) if i != axis]
        right = 1 if axis == 2 else (-facing if axis == 1 else facing)

        def uv(s, h):
            if fit:
                u = (s - a[0]) / (b[0] - a[0])
                return (u if right > 0 else 1 - u), (b[1] - h) / (b[1] - a[1])
            return s * right / scale[0], ((top or 0.0) - h) / scale[1]
        if solid:
            low, high = [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]
            low[axis], high[axis] = sorted((at, at - facing * 0.04))
            low[others[0]], low[others[1]] = a
            high[others[0]], high[others[1]] = b
            self.boxes.append((low, high))
        n = [1, 1] if fit else [max(1, int(math.ceil((b[i] - a[i]) / size - 1e-6))) for i in (0, 1)]
        for i in range(n[0]):
            for j in range(n[1]):
                corners, points = [], []
                for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    q = [0.0, 0.0, 0.0]
                    s, h = a[0] + (b[0] - a[0]) * (i + di) / n[0], a[1] + (b[1] - a[1]) * (j + dj) / n[1]
                    q[axis], q[others[0]], q[others[1]] = at, s, h
                    corners.append(q)
                    points.append(uv(s, h))
                normal = [0, 0, 0]
                normal[axis] = facing
                self.quad(corners, normal, texture, points)

    def box(self, low, high, texture, scale=1.0, solid=True, skip='', size=4.0):
        if solid:
            self.boxes.append((low, high))
        for i, letter in enumerate('xXyYzZ'):
            if letter in skip:
                continue
            axis, side = divmod(i, 2)
            o = [k for k in range(3) if k != axis]
            self.rect(axis, (low, high)[side][axis], 2 * side - 1, (low[o[0]], low[o[1]]), (high[o[0]], high[o[1]]), texture, (scale, scale), size, False)

    def part(self, origin):
        v, t = np.array(self.v), np.array(self.t)
        normal = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
        normal /= np.linalg.norm(normal, axis=1)[:, None]
        day, night = shade(v)
        return dff.Part(v - origin, t, self.mat, [dff.material(n) for n in self.names], self.uv, np.repeat(normal[::2], 4, 0), day, night)

    def make(self, origin, flags=None):
        q = self.part(np.array(origin, float))
        c = col.Collision('new', 0)
        hard = np.array(self.hard)
        if hard.any():
            c.add_faces(q.v, q.t[hard], 1)
        for low, high in self.boxes:
            c.boxes.append((*(np.array(low, float) - origin), *(np.array(high, float) - origin), 1, 0, 187, 0))
        thing = p.make([q], origin, c)
        if flags:
            thing.flags = flags
        return thing


def holes_of(a0, a1, z0, z1, holes):
    """The rectangle (along, height) without the holes, as smaller rectangles."""
    cuts_a = sorted({a0, a1, *[min(max(v, a0), a1) for h in holes for v in h[:2]]})
    cuts_z = sorted({z0, z1, *[min(max(v, z0), z1) for h in holes for v in h[2:]]})
    for x, y in zip(cuts_a, cuts_a[1:]):
        for u, w in zip(cuts_z, cuts_z[1:]):
            mx, mz = (x + y) / 2, (u + w) / 2
            if y - x > 1e-4 and w - u > 1e-4 and not any(h[0] < mx < h[1] and h[2] < mz < h[3] for h in holes):
                yield x, y, u, w


shell = Mesh()


def wall(axis, at, facing, a0, a1, floor, top, up, low=None, holes=()):
    """A face of a wall across `axis` at `at`, seen towards `facing`. With `low` it has the dado of the game up to 1.1 m.
    The pictures of the police room have their dark band at the top, so each band of the wall begins its picture at its top."""
    bands = ((floor, top, up),) if low is None else ((floor, floor + 1.1, low), (floor + 1.1, top, up))
    for z0, z1, texture in bands:
        scale = (2.3, 2.3) if texture == T['BRICK'] else (2.0, max(z1 - z0, 1.1))
        for x, y, u, w in holes_of(a0, a1, z0, z1, holes):
            shell.rect(axis, at, facing, (x, u), (y, w), texture, scale, top=None if texture == T['BRICK'] else z1)


def passage(axis, start, end, low, high, floor, head, texture=None):
    """The four inner faces of an opening that goes along `axis` from start to end."""
    texture, side = texture or T['WOODTRIM'], 1 - axis
    shell.rect(side, low, 1, (start, floor), (end, head), texture, (1.0, 1.0))
    shell.rect(side, high, -1, (start, floor), (end, head), texture, (1.0, 1.0))
    a, b = [0, 0], [0, 0]
    a[side], a[axis], b[side], b[axis] = low, start, high, end
    shell.rect(2, head, -1, a, b, texture, (1.0, 1.0))
    # The floor of the opening is drawn 1 mm up, so that it does not flicker with the floors beside it. Its collision lies flush
    # with those floors: a box that stands even 1 mm above the floor is an edge that CJ does not walk over.
    shell.rect(2, floor + 0.001, 1, a, b, T['LOBBY_FLOOR'], (1.0, 1.0), solid=False)
    shell.boxes.append(((a[0], a[1], floor - 0.04), (b[0], b[1], floor)))


def partition(axis, at, a0, a1, floor, top, minus, plus, holes=(), thick=0.10):
    """A thin wall with two sides. minus, plus: (upper texture, lower texture) of the side towards -axis and +axis.
    holes: (a0, a1, z0, z1). The inner faces of each hole are closed with wood."""
    wall(axis, at - thick / 2, -1, a0, a1, floor, top, *minus, holes=holes)
    wall(axis, at + thick / 2, 1, a0, a1, floor, top, *plus, holes=holes)
    for h0, h1, z0, z1 in holes:
        passage(axis, at - thick / 2, at + thick / 2, h0, h1, z0, z1)


def slab(x0, x1, y0, y1, z, facing, texture, scale=1.2, ground=None):
    """ground: for a slab that lies a few millimetres above a floor, the height of that floor. The slab is then only drawn there,
    and its collision lies flush with the floor, because a box that stands even 1 mm above the floor is an edge that CJ does not
    walk over."""
    shell.rect(2, z, facing, (x0, y0), (x1, y1), texture, (scale, scale), 4.0, solid=ground is None)
    if ground is not None:
        shell.boxes.append(((x0, y0, ground - 0.04), (x1, y1, ground)))


TEAL = (T['WALL_UP'], T['WALL_LOW'])
BROWN = (T['BROWN'], T['WALL_LOW'])
PINK = (T['PINK'], T['WALL_LOW'])
CELL = (T['CELL_WALL'], None)
TILED = (T['TILE_UP'], T['TILE_LOW'])

# 3. Windows: (axis of the wall, outside plane, inner plane, from, to, bottom, top).
FRONT_WINDOWS = [(0, 5.17, X1, -3.64, 1.48, -4.07, -2.87), (0, 5.17, X1, 9.34, 14.45, -4.07, -2.87), (0, 1.14, WX1, 20.42, 27.66, -4.07, -2.87)]
BAR_WINDOWS = [(0, -15.63, X0, -3.05, 4.04, -4.20, -2.01), (0, -15.63, X0, 6.50, 13.58, -4.20, -2.01), (1, 31.47, WY1, -8.80, -1.71, -4.20, -2.01)]
UP_Z = (-0.815, 0.235)
UP_WINDOWS = [(0, 5.27, X1, a, b, *UP_Z) for a, b in ((-5.12, -4.07), (-3.36, -2.31), (-0.61, 0.44), (1.15, 2.19), (3.89, 4.94))]
UP_WINDOWS += [(1, -5.98, Y0, a, b, *UP_Z) for a, b in ((-4.89, -3.92), (-2.33, -1.36), (-0.69, 0.29), (1.87, 2.84), (3.50, 4.47))]
UP_WINDOWS += [(1, 16.57, Y1, a, b, *UP_Z) for a, b in ((-0.71, 0.27), (1.86, 2.83), (3.49, 4.47))]


def holes_on(windows, axis, inner):
    return [(w[3], w[4], w[5], w[6]) for w in windows if w[0] == axis and abs(w[2] - inner) < 1e-6]


# The windows of the archive stay painted, as the building has them.
UP_WINDOWS = [w for w in UP_WINDOWS if not (w[0] == 1 and w[2] < 0 or w[0] == 0 and w[4] < AY0)]
ALL_WINDOWS = FRONT_WINDOWS + BAR_WINDOWS + UP_WINDOWS
glass, bars = Mesh(), Mesh()
for window in ALL_WINDOWS:
    axis, outer, inner, a, b, z0, z1 = window
    side = 1 - axis
    out = 1 if outer > inner else -1
    pane = outer - out * (0.05 if window in UP_WINDOWS else 0.0)
    start, end = sorted((inner, outer))
    shell.rect(side, a, 1, (start, z0), (end, z1), T['WHITE'], solid=False)
    shell.rect(side, b, -1, (start, z0), (end, z1), T['WHITE'], solid=False)
    for h, facing in ((z0, 1), (z1, -1)):
        low, high = [0, 0], [0, 0]
        low[side], low[axis], high[side], high[axis] = a, start, b, end
        shell.rect(2, h, facing, low, high, T['WHITE'], solid=False)

    def stick(a0, a1, h0, h1):
        low, high = [0.0, 0.0, h0], [0.0, 0.0, h1]
        low[axis], high[axis] = sorted((pane - out * 0.045, pane - out * 0.005))
        low[side], high[side] = a0, a1
        shell.box(low, high, T['WHITE'], solid=False)
    for x in np.linspace(a, b - 0.05, max(2, int((b - a) / 0.9) + 1)):
        stick(x, x + 0.05, z0, z1)
    stick(a, b, z0, z0 + 0.05)
    stick(a, b, z1 - 0.05, z1)
    for facing in (-1, 1):
        glass.rect(axis, pane + facing * 0.004, facing, (a, z0), (b, z1), T['GLASS'], fit=True)
    if window in BAR_WINDOWS:
        for facing in (-1, 1):
            bars.rect(axis, inner + out * (0.03 + facing * 0.003), facing, (a, z0), (b, z1), T['BARS'], (1.4, z1 - z0), 20.0, solid=False)

# 4. Ground floor.
floor = F0
front_h, back_h = holes_on(FRONT_WINDOWS, 0, X1), holes_on(BAR_WINDOWS, 0, X0)
# Floors: lobby with the dark squares of the game along its walls, the rest as the game has it.
slab(PX, FR[0], Y0, Y1, floor, 1, T['LOBBY_FLOOR'])
slab(FR[0], X1, Y0, FR[1], floor, 1, T['LOBBY_FLOOR'])
slab(FR[0], X1, FR[2], Y1, floor, 1, T['LOBBY_FLOOR'])
for x0, x1, y0, y1 in ((PX + 0.5, PX + 0.95, Y0 + 0.5, Y1 - 0.5), (X1 - 0.95, X1 - 0.5, Y0 + 0.5, FR[1] - 0.5),
                       (X1 - 0.95, X1 - 0.5, FR[2] + 0.5, Y1 - 0.5)):
    slab(x0, x1, y0, y1, floor + 0.004, 1, T['BORDER'], 0.45, ground=floor)
slab(-10, PX, -1.40, SY0, floor, 1, T['CHECK'])
slab(-10, PX, Y0, -1.40, floor, 1, T['LOBBY_FLOOR'])
slab(-10, SX0, SY0, Y1, floor, 1, T['CHECK'])
slab(SX0, PX, SY0, Y1, floor, 1, T['LOBBY_FLOOR'])
slab(X0, -10, -1.40, 13.70, floor, 1, T['LOBBY_FLOOR'])
slab(X0, -10, 13.70, Y1, floor, 1, T['CELL_FLOOR'])
slab(X0, -10, BR[2], -1.40, floor, 1, T['LOBBY_FLOOR'])
slab(X0, BR[0], Y0, BR[2], floor, 1, T['LOBBY_FLOOR'])
# Ceiling, open over the stairs.
for x0, x1, y0, y1 in ((X0, -10, BR[2], Y1), (X0, BR[0], Y0, BR[2]), (-10, SX0, Y0, Y1), (SX0, SX1, Y0, 9.5), (SX0, SX1, SY1, Y1),
                       (SX1, FR[0], Y0, Y1), (FR[0], X1, Y0, FR[1]), (FR[0], X1, FR[2], Y1)):
    slab(x0, x1, y0, y1, C0, -1, T['CEIL'])
# Outer walls.
wall(0, X1, -1, Y0, FR[1], floor, C0, *TEAL, holes=front_h)
wall(0, X1, -1, FR[2], Y1, floor, C0, *TEAL, holes=front_h)
wall(1, FR[1], -1, FR[0], X1, floor, C0, *TEAL)
wall(1, FR[2], 1, FR[0], X1, floor, C0, *TEAL)
FRONT_DOOR = (4.57, 6.01, floor, -2.44)  # 3 cm inside the glass door of the game
wall(0, FR[0], -1, FR[1], FR[2], floor, C0, *TEAL, holes=[FRONT_DOOR])
passage(0, FR[0], 3.68, *FRONT_DOOR[:2], floor, FRONT_DOOR[3])
wall(1, Y0, 1, PX, X1, floor, C0, *TEAL)
wall(1, Y0, 1, -10, PX, floor, C0, *BROWN)
wall(1, Y0, 1, X0, BR[0], floor, C0, *BROWN)
wall(1, Y0, 1, BR[1], -10, floor, C0, *BROWN)
wall(0, BR[0], -1, Y0, BR[2], floor, C0, *BROWN)
wall(0, BR[1], 1, Y0, BR[2], floor, C0, *BROWN)
BACK_DOOR = (-12.76, -10.98, floor, floor + 0.30 + HEAD)
wall(1, BR[2], 1, BR[0], BR[1], floor, C0, *BROWN, holes=[BACK_DOOR])
passage(1, -5.22, BR[2], *BACK_DOOR[:2], floor + 0.30, BACK_DOOR[3])
# Around our two leaves the painted door was wider: brick.
for a, b, z0, z1 in holes_of(-12.93, -10.81, -4.60, -2.38, [(BACK_DOOR[0], BACK_DOOR[1], -4.61, BACK_DOOR[3])]):
    wall(1, -5.22, -1, a, b, z0, z1, T['BRICK'])
# The porch is 30 cm higher than the floor: a landing and a step inside.
shell.box((BR[0] + 0.2, BR[2], floor), (BR[1] - 0.2, -4.35, floor + 0.30), T['STAIR'], skip='zy')
shell.box((BR[0] + 0.2, -4.35, floor), (BR[1] - 0.2, -3.95, floor + 0.15), T['STAIR'], skip='zy')
wall(0, X0, 1, Y0, 13.70, floor, C0, *BROWN, holes=back_h)
wall(0, X0, 1, 13.70, Y1, floor, C0, *TILED)
wall(1, Y1, -1, X0, -10, floor, C0, *TILED)
NORTH_DOOR = (-6.40, -4.40, floor, floor + 2.30)
wall(1, Y1, -1, -10, SX0, floor, C0, *BROWN, holes=[NORTH_DOOR])
wall(1, Y1, -1, SX0, PX, floor, C0, *BROWN)
wall(1, Y1, -1, PX, X1, floor, C0, *TEAL)
passage(1, Y1, WY0, *NORTH_DOOR[:2], floor, NORTH_DOOR[3], T['METAL'])

# The counter window of the game between lobby and squad room, and the staff door.
WINDOW = (1.20, 5.60, floor + 1.05, floor + 2.40)
STAFF = (6.55, 7.44, floor, floor + HEAD)
partition(0, PX, Y0, SY0, floor, C0, BROWN, TEAL, holes=[WINDOW, STAFF])
partition(0, PX, SY0, Y1, floor, C0, BROWN, TEAL)
shell.box((PX - 0.28, WINDOW[0], floor + 1.00), (PX + 0.30, WINDOW[1], floor + 1.07), T['COUNTER'])
for y in (WINDOW[0] - 0.08, WINDOW[1]):
    shell.box((PX - 0.08, y, floor + 1.07), (PX + 0.08, y + 0.08, floor + 2.48), T['WOODTRIM'], solid=False)
shell.box((PX - 0.08, WINDOW[0], floor + 2.40), (PX + 0.08, WINDOW[1], floor + 2.48), T['WOODTRIM'], solid=False)

# Evidence and interview rooms at the south end of the squad room.
EVID = (-8.90, -8.01, floor, floor + HEAD)
INTV = (-3.30, -2.41, floor, floor + HEAD)
partition(1, -1.40, -10, PX - 0.05, floor, C0, BROWN, BROWN, holes=[EVID, INTV])
partition(0, -5.50, Y0, -1.45, floor, C0, BROWN, PINK)
# Locker room, its door from the back corridor and from the squad room, and the showers.
LOCK = (1.20, 2.09, floor, floor + HEAD)
partition(0, -10, Y0, Y1, floor, C0, BROWN, BROWN, holes=[(-3.60, -2.71, floor, floor + HEAD), LOCK])
partition(1, -1.40, X0, -10.05, floor, C0, BROWN, BROWN, holes=[(-11.55, -10.55, floor, floor + 2.30)])
partition(1, 13.70, X0, -10.05, floor, C0, BROWN, TILED, holes=[(-11.60, -10.50, floor, floor + 2.30)])
# Shower heads and drains.
for x in (-15.0, -13.8, -12.6):
    shell.box((x - 0.02, Y1 - 0.02, floor + 0.9), (x + 0.02, Y1 - 0.001, floor + 2.1), T['METAL'], solid=False)
    shell.box((x - 0.05, Y1 - 0.20, floor + 2.06), (x + 0.05, Y1 - 0.02, floor + 2.12), T['METAL'], solid=False)
    shell.box((x - 0.06, Y1 - 0.03, floor + 1.05), (x + 0.06, Y1 - 0.001, floor + 1.17), T['METAL'], solid=False)
    slab(x - 0.12, x + 0.12, 15.4, 15.64, floor + 0.005, 1, T['METAL'], 0.24, ground=floor)

# 5. North wing: cells on the left, a corridor, the sergeant's office on the right, booking at the end.
CX, DX, BY = -7.20, -3.45, 27.75  # cell fronts, office wall, booking wall
slab(WX0, DX, WY0, BY, floor, 1, T['CELL_FLOOR'])
slab(DX, WX1, WY0, BY, floor, 1, T['CHECK'])
slab(WX0, WX1, BY, WY1, floor, 1, T['LOBBY_FLOOR'])
slab(NORTH_DOOR[0], NORTH_DOOR[1], Y1, WY0, floor + 0.002, 1, T['LOBBY_FLOOR'], ground=floor)
slab(WX0, WX1, WY0, WY1, C0, -1, T['CEIL'])
wall(1, WY0, 1, WX0, CX, floor, C0, *CELL)
wall(1, WY0, 1, CX, DX, floor, C0, *PINK, holes=[NORTH_DOOR])
wall(1, WY0, 1, DX, WX1, floor, C0, *BROWN)
wall(0, WX0, 1, WY0, BY, floor, C0, *CELL)
wall(0, WX0, 1, BY, WY1, floor, C0, *PINK)
wall(0, WX1, -1, WY0, BY, floor, C0, *BROWN, holes=holes_on(FRONT_WINDOWS, 0, WX1))
wall(0, WX1, -1, BY, WY1, floor, C0, *PINK)
wall(1, WY1, -1, WX0, WX1, floor, C0, *PINK, holes=holes_on(BAR_WINDOWS, 1, WY1))
BOOK = (-5.90, -4.80, floor, floor + 2.30)
partition(1, BY, WX0, WX1, floor, C0, PINK, PINK, holes=[BOOK])
OFFICE = (21.00, 21.89, floor, floor + HEAD)
partition(0, DX, WY0, BY - 0.05, floor, C0, PINK, BROWN, holes=[OFFICE])
# The south end of the office is the armory, whose steel door stays shut.
ARMORY = 19.60
partition(1, ARMORY, DX + 0.05, WX1, floor, C0, BROWN, BROWN)
face = ARMORY + 0.05
for a, b, z0, z1 in ((-1.79, -1.69, 0.0, 2.18), (-0.73, -0.63, 0.0, 2.18), (-1.69, -0.73, 2.08, 2.18)):  # the frame
    shell.box((a, face, floor + z0), (b, face + 0.04, floor + z1), T['METAL'], solid=False, skip='y')
shell.box((-1.69, face, floor), (-0.73, face + 0.02, floor + 2.08), T['IRON'], solid=False, skip='y')
shell.box((-0.88, face + 0.02, floor + 1.00), (-0.80, face + 0.08, floor + 1.06), T['GOLD'], solid=False, skip='y')
cell_bars = Mesh()
for k in range(3):
    y0, y1 = WY0 + k * (BY - 0.05 - WY0) / 3, WY0 + (k + 1) * (BY - 0.05 - WY0) / 3
    if k:
        partition(1, y0, WX0, CX, floor, C0, CELL, CELL)
        shell.rect(0, CX, 1, (y0 - 0.05, floor), (y0 + 0.05, C0), T['IRON'], solid=False)
    gate = (y0 + 1.25, y0 + 2.45)
    for a, b in ((y0 + 0.05, gate[0]), (gate[1], y1 - 0.05)):
        shell.boxes.append(((CX - 0.03, a, floor), (CX + 0.03, b, C0)))
    for a, b in ((y0 + 0.05, gate[0]), (gate[1], y1 - 0.05)):
        cell_bars.rect(0, CX, 1, (a, floor), (b, C0), T['BARS'], (1.4, C0 - floor), 6.0)
    cell_bars.rect(0, CX, 1, (gate[0], floor + 2.15), (gate[1], C0), T['BARS'], (1.4, C0 - floor), 6.0)
    # The gate stands open, slid along the bars.
    cell_bars.rect(0, CX + 0.07, 1, (gate[1], floor), (gate[1] + 0.95, floor + 2.15), T['BARS'], (1.4, C0 - floor), 6.0)
    for a in gate:
        shell.box((CX - 0.03, a - 0.03, floor), (CX + 0.03, a + 0.03, C0), T['IRON'])
    # A bunk along the back of the cell.
    shell.box((WX0, y0 + 0.25, floor + 0.38), (WX0 + 0.75, y0 + 2.35, floor + 0.46), T['BENCH'])
    for a in (y0 + 0.35, y0 + 2.17):
        shell.box((WX0, a, floor), (WX0 + 0.68, a + 0.08, floor + 0.38), T['IRON'])
    shell.box((WX0 + 0.05, y0 + 0.30, floor + 0.46), (WX0 + 0.70, y0 + 0.75, floor + 0.55), T['WHITE'], solid=False)

# The bars are seen from both sides.
front_of = len(cell_bars.t)
for i in range(0, front_of, 2):
    c = [cell_bars.v[i * 2 + k] for k in range(4)]
    uv = [cell_bars.uv[i * 2 + k] for k in range(4)]
    normal = np.cross(np.subtract(c[1], c[0]), np.subtract(c[2], c[0]))
    cell_bars.quad([np.array(x) - 0.004 * np.sign(normal) for x in c], -normal, T['BARS'], uv)

# 6. The stairs. One well: from the floor to the upper floor in two long flights, then four short ones to the roof.
slope = Mesh()  # only collision, under the steps


def flight(x0, x1, y_low, y_high, z_low, z_high):
    """Steps from (y_low, z_low) up to (y_high, z_high). People walk on a slope, which the steps touch with their edges."""
    steps = max(1, math.ceil((z_high - z_low) / 0.18))
    x = (x0 + x1) / 2
    stairs.add(p, (x, y_low, z_low), (x, y_high, z_high), x1 - x0, steps)
    dy, dz = (y_high - y_low) / steps, (z_high - z_low) / steps
    out = 1 if dy > 0 else -1
    for i in range(steps):
        a, b, z = y_low + i * dy, y_low + (i + 1) * dy, z_low + (i + 1) * dz
        shell.rect(1, a, -out, (x0, z - dz), (x1, z), T['STAIR'], (1.0, 1.0), 4.0, solid=False)
        shell.rect(2, z, 1, (x0, min(a, b)), (x1, max(a, b)), T['STAIR'], (1.0, 1.0), 4.0, solid=False)
    corners = [(x0, y_low, z_low), (x1, y_low, z_low), (x1, y_high, z_high), (x0, y_high, z_high)]
    slope.quad(corners, (0, 0, 1), T['STAIR'], ((0, 0), (1, 0), (1, 1), (0, 1)), solid=True)
    under = [(x, y, z - 0.10) for x, y, z in corners]
    shell.quad(under, (0, 0, -1), T['CEIL'], ((0, 0), (1, 0), (1, 1), (0, 1)), solid=False)
    for x, facing in ((x0, -1), (x1, 1)):
        side = [(x, y_low, z_low - 0.10), (x, y_high, z_high - 0.10), (x, y_high, z_high), (x, y_low, z_low)]
        shell.quad(side, (facing, 0, 0), T['WOODTRIM'], ((0, 0), (2, 0), (2, 0.1), (0, 0.1)), solid=False)


EAST, WEST = (-1.62, SX1), (SX0, -1.73)
flight(*EAST, 9.5, 12.9, F0, -3.30)
flight(*WEST, 12.9, 9.5, -3.30, F1)
for lane, z0, z1 in ((EAST, F1, -0.20), (WEST, -0.20, 0.81), (EAST, 0.81, 2.06), (WEST, 2.06, ROOF)):
    flight(*lane, *((9.5, 11.1) if lane == EAST else (11.1, 9.5)), z0, z1)


def landing(y0, y1, z):
    shell.rect(2, z, 1, (SX0, y0), (SX1, y1), T['STAIR'], (1.2, 1.2), 4.0)
    shell.rect(2, z - 0.10, -1, (SX0, y0), (SX1, y1), T['CEIL'], (1.2, 1.2), 4.0, solid=False)
    for y, facing in ((y0, -1), (y1, 1)):
        shell.rect(1, y, facing, (SX0, z - 0.10), (SX1, z), T['WOODTRIM'], (1.0, 0.1), 4.0, solid=False)


landing(12.9, SY1, -3.30)
for z in (-0.20, 2.06):
    landing(11.1, SYH, z)
for z in (F1, 0.81, ROOF + 0.016):
    landing(SY0, 9.5, z)


def rail(x0, x1, y, z):
    """A wooden hand rail on posts, with a board that stops people."""
    shell.box((x0, y - 0.03, z + 0.92), (x1, y + 0.03, z + 0.99), T['WOODTRIM'], solid=False)
    for x in np.linspace(x0, x1 - 0.04, max(2, int((x1 - x0) / 0.3) + 1)):
        shell.box((x, y - 0.015, z), (x + 0.04, y + 0.015, z + 0.92), T['IRON'], solid=False, skip='zZ')
    shell.boxes.append(((x0, y - 0.03, z), (x1, y + 0.03, z + 1.0)))


rail(SX0, SX1, 12.05, -0.20)
rail(-1.62, SX1, 9.53, ROOF)
mid = -1.675


def divider(y0, y1, bottom0, bottom1, top0, top1):
    """A panel between the lanes from y0 to y1; its bottom goes from bottom0 to bottom1 and its top from top0 to top1."""
    for x, facing in ((mid - 0.05, -1), (mid + 0.05, 1)):
        c = [(x, y0, bottom0), (x, y1, bottom1), (x, y1, top1), (x, y0, top0)]
        shell.quad(c, (facing, 0, 0), T['BROWN'], ((0, 0), (3, 0), (3, 1), (0, 1)))
        slope.quad(c, (facing, 0, 0), T['BROWN'], ((0, 0), (3, 0), (3, 1), (0, 1)), solid=True)
    shell.quad([(mid - 0.05, y0, top0), (mid + 0.05, y0, top0), (mid + 0.05, y1, top1), (mid - 0.05, y1, top1)], (0, 0, 1), T['WOODTRIM'],
               ((0, 0), (0.1, 0), (0.1, 3), (0, 3)), solid=False)
    for y, b, t, facing in ((y0, bottom0, top0, -1), (y1, bottom1, top1, 1)):
        shell.rect(1, y, facing, (mid - 0.05, b), (mid + 0.05, t), T['WOODTRIM'], (0.1, 1.0), 4.0, solid=False)


divider(9.5, 12.9, F0, F0, F1 + 0.9, -3.30 + 0.9)
divider(9.5, 11.1, F1, F1, 0.81 + 0.9, -0.20 + 0.9)
divider(9.5, 11.1, 0.81, 0.81, ROOF + 0.9, 2.06 + 0.9)
# Under the second flight nobody can stand: a closet wall.
wall(1, 9.50, -1, SX0, mid, F0, F1 - 0.14, *BROWN)
# The walls of the well.
for x, facing in ((SX0, 1), (SX1, -1)):
    wall(0, x, facing, 9.5, SY1, F0, F1, T['BROWN'], T['WALL_LOW'])
    wall(0, x, facing, 9.5, SY1, F1, C1, *BROWN)
    wall(0, x, facing, SY0 + 0.08, SYH, C1, HUT_TOP, T['BROWN'])
    wall(0, x, facing, SY0, 9.5, F0 + 2.35, C0, T['BROWN'])
    wall(0, x, facing, SY0, 9.5, F1 + 2.35, C1, T['BROWN'])
    # The sides of the well above the entrances, seen from the rooms.
    wall(0, x - facing * 0.01, -facing, SY0, 9.5, F0 + 2.35, C0, T['BROWN'])
    wall(0, x - facing * 0.01, -facing, SY0, 9.5, F1 + 2.35, C1, T['BROWN'])
    wall(0, x - facing * 0.01, -facing, 9.5, SY1, F0, C0, *((T['BROWN'], T['WALL_LOW'])))
    wall(0, x - facing * 0.01, -facing, 9.5, SY1, F1, C1, *BROWN)
# Wood around the entrances of the well, which closes the ends of its thin walls.
for x in (SX0 - 0.005, SX1 + 0.005):
    for z in (F0, F1):
        shell.box((x - 0.02, 9.48, z), (x + 0.02, 9.52, z + 2.39), T['WOODTRIM'], solid=False, skip='z')
        shell.box((x - 0.02, SY0, z + 2.33), (x + 0.02, 9.48, z + 2.37), T['WOODTRIM'], solid=False, skip='Y')
    shell.box((x - 0.02, SY1 - 0.015, F0), (x + 0.02, SY1 + 0.025, C1), T['WOODTRIM'], solid=False, skip='zZ')
wall(1, SY1, -1, SX0, SX1, F0, C1, T['BROWN'])
wall(1, SY1 + 0.01, 1, SX0, SX1, F0, C0, *BROWN)
wall(1, SY1 + 0.01, 1, SX0, SX1, F1, C1, *BROWN)
wall(1, SYH, -1, SX0, SX1, C1, HUT_TOP, T['BROWN'])
slab(SX0, SX1, SYH, SY1, C1, -1, T['CEIL'])
slab(SX0, SX1, SY0 + 0.08, SYH, HUT_TOP, -1, T['CEIL'])
wall(1, SY0, -1, SX0, SX1, C1, ROOF, T['BROWN'])
# The door to the roof.
HUT_DOOR = (-2.13, -1.24, ROOF, ROOF + HEAD)
wall(1, 8.48, 1, SX0, SX1, ROOF, HUT_TOP, T['BROWN'], holes=[HUT_DOOR])
passage(1, 8.30, 8.48, *HUT_DOOR[:2], ROOF + 0.016, HUT_DOOR[3], T['METAL'])
for a, b, z0, z1 in holes_of(-2.23, -1.14, ROOF, ROOF + 2.04, [(HUT_DOOR[0], HUT_DOOR[1], ROOF - 1, HUT_DOOR[3])]):
    wall(1, 8.40, -1, a, b, z0, z1, T['BRICK'])

# 7. Upper floor: the detectives, crowded into the part that the station uses, and the chief. The rest is a closed archive.
floor = F1
for x0, x1, y0, y1 in ((UX0, SX0, AY0, AY1), (SX0, SX1, AY0, SY0), (SX0, SX1, SY1, Y1), (SX1, X1, AY0, Y1)):
    slab(x0, x1, y0, y1, floor, 1, T['CARPET'])
    slab(x0, x1, y0, y1, C1, -1, T['CEIL'])
wall(0, X1, -1, AY0, Y1, floor, C1, *BROWN, holes=holes_on(UP_WINDOWS, 0, X1))
wall(0, UX0, 1, AY0, AY1, floor, C1, *BROWN)
wall(1, AY0, 1, UX0, X1, floor, C1, *BROWN)
wall(1, AY1, -1, UX0, SX0, floor, C1, *BROWN)
wall(0, SX0, 1, AY1, 9.5, floor, floor + 2.39, *BROWN)
wall(1, Y1, -1, SX1, X1, floor, C1, *BROWN, holes=holes_on(UP_WINDOWS, 1, Y1))
CHIEF = (1.00, 1.89, floor, floor + HEAD)
partition(1, 11.40, SX1, X1, floor, C1, BROWN, PINK, holes=[CHIEF])
partition(0, SX1 - 0.05, SY1, Y1, floor, C1, BROWN, PINK)
wall(1, Y1 - 0.004, 1, SX1 - 0.10, SX1, floor, C1, T['BROWN'])    # its end, which one sees through the north window


# 8. Furniture of our own: lockers, benches, shelves.
def lockers(x0, x1, y0, y1, facing, floor_=F0):
    """A row of lockers with the doors of the game on the side `facing`."""
    shell.box((x0, y0, floor_), (x1, y1, floor_ + 1.95), T['LOCKER'], skip='z' + ('X' if facing > 0 else 'x'))
    x = x1 if facing > 0 else x0
    n = max(1, round((y1 - y0) / 0.45))
    for i in range(n):
        shell.rect(0, x, facing, (y0 + i * (y1 - y0) / n, floor_), (y0 + (i + 1) * (y1 - y0) / n, floor_ + 1.95), T['LOCKER'], fit=True)


def bench(x0, x1, y0, y1, floor_=F0):
    shell.box((x0, y0, floor_ + 0.40), (x1, y1, floor_ + 0.47), T['BENCH'])
    for k in (0.06, 0.94):
        y = y0 + (y1 - y0) * k
        shell.box((x0 + 0.08, y - 0.03, floor_), (x1 - 0.08, y + 0.03, floor_ + 0.40), T['IRON'])


lockers(X0 + 0.001, X0 + 0.50, 4.30, 6.30, 1)
lockers(-10.55, -10.051, 3.20, 8.60, -1)
lockers(-10.55, -10.051, 9.20, 12.80, -1)
bench(-12.60, -12.20, 4.00, 7.60)
bench(-12.60, -12.20, 9.30, 12.20)
# Lobby benches under the front windows.
bench(X1 - 0.50, X1 - 0.08, -2.60, 0.60)
bench(X1 - 0.50, X1 - 0.08, 10.00, 13.20)
# Booking: a bench with a rail for handcuffs.
bench(WX0 + 0.05, WX0 + 0.48, 28.40, 30.60)
shell.box((WX0, 28.6, F0 + 0.95), (WX0 + 0.05, 30.4, F0 + 1.00), T['IRON'], solid=False)


def shelves(x0, x1, y0, y1, floor_):
    """Open shelves with boxes of files."""
    for x in (x0, x1 - 0.04):
        shell.box((x, y0, floor_), (x + 0.04, y1, floor_ + 1.9), T['METAL'])
    rng = np.random.default_rng(int(abs(x0 * 17)))
    for z in (0.15, 0.65, 1.15, 1.65):
        shell.box((x0 + 0.04, y0, floor_ + z), (x1 - 0.04, y1, floor_ + z + 0.03), T['METAL'])
        x = x0 + 0.1
        while x < x1 - 0.45:
            w, h = rng.uniform(0.25, 0.40), rng.uniform(0.18, 0.34)
            if rng.random() < 0.8:
                shell.box((x, y0 + 0.05, floor_ + z + 0.03), (x + w, y1 - 0.05, floor_ + z + 0.03 + h), T['CARDBOARD'], solid=False, skip='z')
                middle, tall = x + w / 2, min(h - 0.06, 0.11)
                shell.rect(1, y1 - 0.048, 1, (middle - tall, floor_ + z + 0.03 + (h - tall) / 2), (middle + tall, floor_ + z + 0.03 + (h + tall) / 2),
                           PAPER['box'], solid=False, fit=True)
            x += w + 0.08


shelves(-9.90, -7.40, Y0 + 0.02, Y0 + 0.50, F0)
shelves(-7.30, -5.60, Y0 + 0.02, Y0 + 0.50, F0)

# The glass of the gun cabinet of the chief.
glass.rect(0, SX1 + 0.36, 1, (12.20, F1 + 0.50), (13.60, F1 + 1.95), T['GLASS'], fit=True)
# Towels on hooks beside the door of the showers.
for x in (-15.0, -14.3, -13.6, -12.9, -12.2):
    shell.box((x, 13.60, F0 + 0.95), (x + 0.42, 13.645, F0 + 1.65), T['WHITE'], solid=False)
    shell.box((x + 0.15, 13.60, F0 + 1.65), (x + 0.27, 13.649, F0 + 1.70), T['IRON'], solid=False)

# 9. Signs and boards on the walls, a little in front of them.
signs = Mesh()


def hang(axis, at, facing, centre, height, width, tall, texture, floor_=F0, part=(0, 0, 1, 1)):
    """A flat paper on a wall at `at`, its middle at `centre` along the wall and `height` above the floor."""
    a, b = (centre - width / 2, floor_ + height - tall / 2), (centre + width / 2, floor_ + height + tall / 2)
    signs.rect(axis, at + 0.015 * facing, facing, a, b, texture, fit=True, solid=False)
    u0, v0, u1, v1 = part
    signs.uv[-4:] = [(u0 + q[0] * (u1 - u0), v0 + q[1] * (v1 - v0)) for q in signs.uv[-4:]]


hang(0, PX + 0.05, 1, 3.4, 2.72, 1.5, 0.375, PAPER['desk'])
hang(0, PX + 0.05, 1, 7.0, 2.35, 0.9, 0.225, PAPER['private'])
hang(0, PX + 0.05, 1, -2.8, 1.75, 1.95, 1.30, PAPER['map'])
hang(0, PX + 0.05, 1, 12.2, 1.70, 1.60, 0.90, T['NOTICE'], part=(0, 0, 1, 0.5))
hang(1, Y1, -1, 3.9, 1.70, 1.80, 0.95, T['NOTICE'], part=(0, 0.5, 1, 1))
hang(0, -10 + 0.05, 1, -0.2, 1.75, 1.50, 0.80, T['NOTICE'], part=(0, 0, 1, 0.5))
hang(1, -1.40 + 0.05, 1, -5.6, 1.75, 1.20, 0.75, T['NOTICE'], part=(0, 0.5, 0.5, 1))
hang(1, -1.40 + 0.05, 1, -8.46, 2.30, 0.9, 0.225, PAPER['evidence'])
hang(1, -1.40 + 0.05, 1, -2.86, 2.30, 0.9, 0.225, PAPER['interview'])
hang(1, Y1, -1, -5.4, 2.55, 1.2, 0.30, PAPER['cells'])
hang(1, BY - 0.05, -1, -5.35, 2.50, 0.9, 0.225, PAPER['booking'])
hang(0, WX0, 1, 29.5, 1.60, 0.55, 1.76, PAPER['chart'])
hang(1, 11.40 - 0.05, -1, 1.45, 2.30, 0.9, 0.225, PAPER['chief'], F1)
hang(0, UX0, 1, 4.2, 1.60, 2.0, 1.0, PAPER['case'], F1)
hang(1, BY + 0.05, 1, -0.8, 1.70, 1.50, 0.75, PAPER['map'])
hang(1, ARMORY + 0.07, 1, -1.21, 1.60, 0.62, 0.155, PAPER['armory'])
hang(0, DX + 0.05, 1, 25.2, 1.70, 1.90, 0.95, PAPER['map'])
hang(1, BY - 0.05, -1, -1.6, 1.70, 1.60, 0.90, T['NOTICE'], part=(0, 0, 1, 0.5))
hang(1, AY1, -1, -4.4, 1.55, 0.7, 0.7, T['TARGET'], F1)
hang(1, AY0, 1, 0.6, 1.60, 1.5, 1.0, PAPER['map'], F1)
hang(0, PX + 0.05, 1, 6.999, 2.62, 0.9, 0.225, PAPER['detect'])

# The interview room: the mirror of the watchers, a clock and the rights of whoever sits there.
signs.box((-5.45, -4.75, F0 + 1.02), (-5.42, -2.45, F0 + 2.18), T['METAL'], solid=False, skip='x')
signs.rect(0, -5.415, 1, (-4.68, F0 + 1.09), (-2.52, F0 + 2.11), T['MIRROR'], solid=False)
hang(1, Y0, 1, -2.5, 2.35, 0.36, 0.36, PAPER['clock'])
hang(0, PX - 0.05, -1, -3.6, 1.65, 0.65, 0.65, PAPER['rights'])
# The briefing corner in the north of the squad room.
hang(0, -10 + 0.05, 1, 12.0, 1.75, 2.40, 1.20, PAPER['map'])
hang(0, -10 + 0.05, 1, 9.9, 1.75, 1.10, 0.70, T['NOTICE'], part=(0.5, 0.5, 1, 1))
hang(0, -10 + 0.05, 1, 14.2, 1.75, 1.20, 0.60, PAPER['case'])
hang(1, Y1, -1, -8.3, 2.35, 0.36, 0.36, PAPER['clock'])

# Lamps: the striplights of the game, one under the ceiling at each point.
for z, ceiling in ((F0, C0), (F1, C1)):
    for x, y in LAMPS[z]:
        if SX0 < x < SX1 and y > 9.5:
            continue
        signs.box((x - 0.16, y - 0.60, ceiling - 0.09), (x + 0.16, y + 0.60, ceiling - 0.002), T['WHITE'], solid=False, skip='zZ')
        signs.rect(2, ceiling - 0.09, -1, (x - 0.16, y - 0.60), (x + 0.16, y + 0.60), T['LAMP'], fit=True, solid=False)

shell.make((-5, 8, F0))
q = slope.part(np.array((-1.7, 11, F0)))
slope_collision = col.Collision('new', 0)
slope_collision.add_faces(q.v, q.t[np.array(slope.hard)], 1)
# Only collision: one tiny face under the floor carries it.
tiny = q.keep([0])
tiny.v = tiny.v * 0.001 + (0, 0, -0.05)
p.make([tiny], (-1.7, 11, F0), slope_collision)
glass.make((-5, 8, F0 + 0.01), 0x200004)
bars.make((-5, 8, F0 + 0.02), 0x200000)
cell_bars.make((CX, 22, F0), 0x200000)
signs.make((-5, 8, F0 + 0.03))

# 10. The building: painted doors and windows go, holes for the windows, and the rooms are cut out of the collision.
parts = []
for q in p.building.parts:
    q = q.keep([i for i in range(len(q.t)) if q.texture(i) not in ('sw_wind01', 'sw_copdoor1', 'black16', 'sw_bars')])
    for window in ALL_WINDOWS:
        axis, outer, inner, a, b, z0, z1 = window
        out = 1 if outer > inner else -1
        low, high = [0.0, 0.0, z0], [0.0, 0.0, z1]
        low[axis], high[axis] = sorted((inner - out * 0.02, outer + out * (0.05 if window in UP_WINDOWS else 0.002)))
        low[1 - axis], high[1 - axis] = a, b
        q = cut.part(q, low, high, **p.in_building(p.building))
    q = cut.part(q, (SX0 + 0.01, 8.48, ROOF - 0.08), (SX1 - 0.01, SYH - 0.01, ROOF + 0.05), **p.in_building(p.building))
    q = cut.part(q, (HUT_DOOR[0], 8.20, ROOF + 0.01), (HUT_DOOR[1], 8.50, HUT_DOOR[3]), **p.in_building(p.building))
    parts.append(q)
solid = p.building.collision
ROOMS = (((X0, BR[2], F0), (-10, Y1, C0)), ((X0, Y0, F0), (BR[0], BR[2], C0)), ((BR[1], Y0, F0), (-10, BR[2], C0)), ((-10, Y0, F0), (FR[0], Y1, C0)),
         ((FR[0], Y0, F0), (X1, FR[1], C0)), ((FR[0], FR[2], F0), (X1, Y1, C0)), ((WX0, Y1 - 0.01, F0), (WX1, WY1, C0)),
         ((UX0, AY0, F1), (SX0, AY1, C1)), ((SX0, AY0, F1), (X1, Y1, C1)), ((SX0, SY0, F0), (SX1, SY1, C1)), ((SX0, 8.48, C1 - 0.01), (SX1, SYH, HUT_TOP)))
for low, high in ROOMS:
    solid = cut.collision(solid, (low[0], low[1], low[2] + 0.005), (high[0], high[1], high[2] + 0.02))
HOLES = [((3.30, FRONT_DOOR[0], F0 + 0.005), (5.30, FRONT_DOOR[1], FRONT_DOOR[3])), ((BACK_DOOR[0], -6.05, F0 + 0.31), (BACK_DOOR[1], -4.90, BACK_DOOR[3])),
         ((HUT_DOOR[0], 8.10, ROOF + 0.005), (HUT_DOOR[1], 8.55, HUT_DOOR[3]))]
for axis, outer, inner, a, b, z0, z1 in ALL_WINDOWS:
    low, high = [0.0, 0.0, z0], [0.0, 0.0, z1]
    low[axis], high[axis] = sorted((inner, outer + (0.2 if outer > inner else -0.2)))
    low[1 - axis], high[1 - axis] = a, b
    HOLES.append((tuple(low), tuple(high)))
for low, high in HOLES:
    solid = cut.collision(solid, low, high)
p.change_building(parts, solid)


# 11. Furniture. All pieces are one model, so that the game draws each texture once. The desks and the other things are those of the
# game. Chairs and filing cabinets are simple copies of ours, with the textures of the game.
furniture = []  # (points, faces, material, uv, normals) in the frame of the building
solids = []  # boxes of collision


def turning(yaw):
    a = math.radians(yaw)
    return np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])


def piece(corners, uv, material):
    c = np.array(corners, float)
    normal = np.cross(c[1] - c[0], c[2] - c[0])
    furniture.append((c, np.array([(0, 1, 2), (0, 2, 3)]), material, np.array(uv, float), np.tile(normal / np.linalg.norm(normal), (4, 1))))


def block(at_, yaw, low, high, texture, skip='z', front=None):
    """A box in the frame of a piece of furniture at `at_`, turned by yaw. front: (letter, texture, u1) for one face with another
    picture."""
    turn = turning(yaw)
    for i, letter in enumerate('xXyYzZ'):
        if letter in skip:
            continue
        axis, side = divmod(i, 2)
        o = [k for k in range(3) if k != axis]
        name, u1 = texture, 1.0
        if front and front[0] == letter:
            name, u1 = front[1], front[2]
        corners = []
        for p_, q_ in ((0, 0), (1, 0), (1, 1), (0, 1)):
            v = np.zeros(3)
            v[axis] = (low, high)[side][axis]
            v[o[0]] = (low, high)[p_][o[0]]
            v[o[1]] = (low, high)[q_][o[1]]
            corners.append(v)
        uv = [(0, 1), (u1, 1), (u1, 0), (0, 0)]
        normal = np.zeros(3)
        normal[axis] = 2 * side - 1
        if np.cross(corners[1] - corners[0], corners[2] - corners[0]) @ normal < 0:
            corners, uv = corners[::-1], uv[::-1]
        piece([c @ turn + at_ for c in corners], uv, dff.material(name))


def solid_box(at_, yaw, low, high):
    v = np.array([[x, y, z] for x in (low[0], high[0]) for y in (low[1], high[1]) for z in (low[2], high[2])]) @ turning(yaw) + at_
    solids.append((*v.min(0), *v.max(0), 1, 0, 187, 0))


def chair(x, y, floor_=F0, yaw=0):
    """An office chair. The person on it looks towards +y turned by yaw."""
    at_ = np.array((x, y, floor_))
    for low, high in (((-0.20, -0.03, 0.02), (0.28, 0.03, 0.07)), ((-0.03, -0.20, 0.02), (0.03, 0.28, 0.07)),
                      ((-0.03, -0.03, 0.07), (0.03, 0.03, 0.42))):
        block(at_, yaw, low, high, T['PLASTIC'])
    block(at_, yaw, (-0.25, -0.24, 0.42), (0.25, 0.24, 0.50), T['CUSHION'], skip='')
    block(at_, yaw, (-0.22, -0.29, 0.50), (0.22, -0.23, 1.02), T['CUSHION'])
    solid_box(at_, yaw, (-0.27, -0.20, 0), (0.27, 0.27, 0.9))


def cabinet(x, y, floor_=F0, yaw=0):
    """A filing cabinet of three drawers. Its front looks towards +x turned by yaw."""
    at_ = np.array((x, y, floor_))
    block(at_, yaw, (-0.33, -0.24, 0), (0.33, 0.24, 1.62), T['IRON'], front=('X', T['DRAWERS'], 0.62))
    solid_box(at_, yaw, (-0.33, -0.24, 0), (0.33, 0.24, 1.62))


def thing(number, x, y, floor_=F0, yaw=0, lift=0.0, solid=True):
    """A thing of the game, turned by yaw, with the middle of the floor that it takes at (x, y)."""
    name, archive = assets.models()[number][:2]
    parts = scene.Thing(name, archive, (0, 0, 0), number=number).parts
    turn = turning(yaw)
    v = np.vstack([q.v for q in parts]) @ turn
    shift = np.array((x, y, floor_ + lift)) - (*((v.min(0) + v.max(0))[:2] / 2), v[:, 2].min())
    for q in parts:
        points = q.v @ turn + shift
        normal = q.normal @ turn if q.normal is not None else np.tile((0, 0, 1.0), (len(points), 1))
        for i, material in enumerate(q.materials):
            faces = q.t[q.mat == i]
            if len(faces):
                used, index = np.unique(faces, return_inverse=True)
                texture = material['texture']
                if texture:
                    p.texture(texture, like=(archive, texture))
                furniture.append((points[used], index.reshape(-1, 3), material, q.uv[used], normal[used]))
    if solid:
        # Narrow boxes side by side, so that nothing of a wide desk is far from the collision.
        low, high = v.min(0) + shift, v.max(0) + shift
        nx, ny = (max(1, int(math.ceil((high[i] - low[i]) / 0.45))) for i in (0, 1))
        for i in range(nx):
            for j in range(ny):
                a = low + (high - low) * (i / nx, j / ny, 0)
                solids.append((*a, *(a + (high - low) * (1 / nx, 1 / ny, 1)), 1, 0, 187, 0))


# What a station of a small town has.
def box_(low, high, texture, floor_=F0, solid=False, skip='z'):
    block(np.array((0.0, 0.0, floor_)), 0, low, high, texture, skip)
    if solid:
        solid_box(np.array((0.0, 0.0, floor_)), 0, low, high)


def table(x0, x1, y0, y1, floor_=F0, high=0.75):
    box_((x0, y0, high - 0.05), (x1, y1, high), T['WOOD'], floor_)
    for x in (x0 + 0.04, x1 - 0.09):
        for y in (y0 + 0.04, y1 - 0.09):
            box_((x, y, 0), (x + 0.05, y + 0.05, high - 0.05), T['METAL'], floor_)
    solid_box(np.array((0.0, 0.0, floor_)), 0, (x0, y0, 0), (x1, y1, high))


def coffee_machine(x, y, z, floor_):
    box_((x, y, z), (x + 0.28, y + 0.30, z + 0.07), T['PLASTIC'], floor_)
    box_((x, y, z + 0.07), (x + 0.10, y + 0.30, z + 0.40), T['PLASTIC'], floor_)
    box_((x, y, z + 0.30), (x + 0.28, y + 0.30, z + 0.42), T['PLASTIC'], floor_, skip='')
    box_((x + 0.12, y + 0.08, z + 0.07), (x + 0.26, y + 0.22, z + 0.21), T['IRON'], floor_)


def radio(x, y, z, floor_):
    """A radio set with a speaker, a display and two knobs towards +x."""
    box_((x, y, z), (x + 0.34, y + 0.62, z + 0.24), T['PLASTIC'], floor_)
    box_((x + 0.34, y + 0.04, z + 0.04), (x + 0.345, y + 0.28, z + 0.20), T['IRON'], floor_, skip='x')
    box_((x + 0.34, y + 0.34, z + 0.13), (x + 0.345, y + 0.56, z + 0.19), T['GOLD'], floor_, skip='x')
    for k in (0.37, 0.49):
        box_((x + 0.34, y + k, z + 0.05), (x + 0.37, y + k + 0.05, z + 0.10), T['METAL'], floor_, skip='x')


def water(x, y, floor_):
    """A water cooler."""
    box_((x - 0.18, y - 0.18, 0), (x + 0.18, y + 0.18, 1.05), T['WHITE'], floor_, solid=True)
    box_((x - 0.13, y - 0.13, 1.05), (x + 0.13, y + 0.13, 1.50), T['METAL'], floor_)


def cups(x, y, z, floor_):
    for k in range(3):
        box_((x + 0.13 * k, y, z), (x + 0.13 * k + 0.08, y + 0.08, z + 0.10), T['WHITE'], floor_)


DESK, TABLE = 2605, 2607
# The squad room: two desks where the two officers of Busy Pedestrians sit, two more, files and the flag. Whoever works at a desk
# of the game with a screen (DESK) looks towards its turn, and at TABLE, the other desk, the opposite way.
thing(DESK, -2.5, 2.25, yaw=180)
chair(-2.5, 3.0, yaw=180)
thing(TABLE, -2.05, 0.05, yaw=-90)
chair(-1.2, -0.2, yaw=90)
for x, y, yaw in ((-6.8, 0.8, 180), (-6.8, 4.6, 0)):
    thing(DESK, x, y, yaw=yaw)
    chair(x, y + (0.75 if yaw == 180 else -0.75), yaw=yaw)
for y in (5.5, 6.05, 6.6):
    cabinet(-9.65, y)
water(-9.6, -0.9, F0)
thing(2614, -9.91, 4.0, yaw=90, lift=1.35, solid=False)
box_((-8.95, 7.45, 0), (-7.85, 8.05, 0.95), T['WHITE'], solid=True)  # the photocopier
box_((-8.93, 7.47, 0.95), (-8.17, 8.03, 1.05), T['PLASTIC'])
# The briefing: two rows of chairs that face the map on the west wall, and the table of whoever speaks.
for x in (-7.7, -6.4):
    for y in (10.2, 11.4, 12.6, 13.8):
        chair(x, y, yaw=90)
table(-9.35, -8.75, 11.3, 12.7)
for y in (16.0, 15.45):
    cabinet(-9.62, y)
# The desk officer behind the counter window.
chair(-1.0, 4.0, yaw=-90)
# Interview room: a bare table and two chairs. Evidence room: cabinets.
thing(TABLE, -2.5, -4.1)
chair(-2.5, -3.35, yaw=180)
chair(-2.5, -5.0, yaw=0)
cabinet(-9.6, -2.2)
cabinet(-9.6, -2.75)
# Lobby.
thing(1209, 3.2, Y0 + 0.40, yaw=180)
thing(1808, 0.45, 9.0, yaw=90)
# Locker room.
thing(2514, -13.3, -0.98, yaw=180)
thing(2523, -12.0, -1.05, yaw=180)
STALL = (-13.745, -12.855)  # the door of the stall
for x in (-13.97, -12.63):  # its walls of thin panels, away from the window, open at the floor
    block(np.array((x, -1.35, F0)), 0, (-0.015, 0, 0.20), (0.015, 2.10, 2.05), T['STALL'], skip='')
    solid_box(np.array((x, -1.35, F0)), 0, (-0.02, 0, 0), (0.02, 2.10, 2.05))
    block(np.array((x, 0.75, F0)), 0, (-0.025, -0.025, 0), (0.025, 0.025, 2.14), T['METAL'])  # a post
for x0, x1 in ((-13.95, STALL[0]), (STALL[1], -12.65)):  # its front, beside the door
    block(np.array((0.0, 0.75, F0)), 0, (x0, -0.015, 0.20), (x1, 0.015, 2.05), T['STALL'], skip='')
    solid_box(np.array((0.0, 0.75, F0)), 0, (x0, -0.02, 0), (x1, 0.02, 2.05))
block(np.array((0.0, 0.75, F0)), 0, (-13.95, -0.02, 2.09), (-12.65, 0.02, 2.14), T['METAL'], skip='')  # the rail over the door
# The north wing: the office of the sergeant, and booking.
thing(DESK, -1.2, 23.0, yaw=90)
chair(-0.35, 23.0, yaw=90)
chair(-2.25, 23.0, yaw=-90)
for y in (26.6, 27.15):
    cabinet(0.75, y, yaw=180)
# A table for those who come to report, in the north of the office.
table(-2.3, -1.1, 25.0, 26.4)
for y in (25.35, 26.05):
    chair(-2.75, y, yaw=-90)
    chair(-0.65, y, yaw=90)
thing(DESK, -3.0, 29.5, yaw=90)
chair(-2.2, 29.5, yaw=90)
for k in range(3):
    thing(2602, WX0 + 0.45, WY0 + k * 3.65 + 3.1, yaw=90, lift=0.0)
# Upstairs: four detectives at desks that face each other in pairs, their files, and the chief.
for x in (-1.3, 1.9):
    for y, sy, yaw in ((2.75, 2.00, 0), (3.75, 4.50, 180)):
        thing(DESK, x, y, F1, yaw)
        chair(x, sy, F1, yaw)
thing(DESK, 3.0, 13.6, F1, 180)
chair(3.0, 14.35, F1, 180)
for x in (3.0, 3.55, 4.10):
    cabinet(x, AY0 + 0.36, F1, 90)
water(4.7, 10.9, F1)
# The briefing table in the middle of the floor.
table(-0.85, 1.45, 5.85, 6.75, F1)
for x in (-0.3, 0.9):
    chair(x, 5.50, F1)
    chair(x, 7.10, F1, 180)

# The radio desk of the dispatcher.
table(UX0 + 0.02, UX0 + 0.75, 5.7, 7.5, F1)
radio(UX0 + 0.10, 5.80, 0.75, F1)
radio(UX0 + 0.10, 6.80, 0.75, F1)
box_((UX0 + 0.55, 6.60, 0.75), (UX0 + 0.67, 6.72, 0.78), T['IRON'], F1)  # the microphone
box_((UX0 + 0.60, 6.65, 0.78), (UX0 + 0.62, 6.67, 1.02), T['IRON'], F1)
box_((UX0 + 0.58, 6.63, 1.02), (UX0 + 0.66, 6.69, 1.10), T['PLASTIC'], F1)
chair(UX0 + 1.10, 6.6, F1, 90)
solid_box(np.array((0.0, 0.0, F1)), 0, (UX0 + 0.02, 5.7, 0), (UX0 + 0.75, 7.5, 1.10))  # with the sets on the desk
# The coffee corner.
box_((UX0 + 0.02, 1.1, 0), (UX0 + 0.62, 2.9, 0.86), T['WOOD'], F1, solid=True)
box_((UX0 + 0.02, 1.07, 0.86), (UX0 + 0.66, 2.93, 0.90), T['METAL'], F1)
for y in (1.69, 2.29):
    box_((UX0 + 0.62, y, 0.08), (UX0 + 0.625, y + 0.02, 0.80), T['IRON'], F1)
coffee_machine(UX0 + 0.15, 1.35, 0.90, F1)
cups(UX0 + 0.20, 2.10, 0.90, F1)
solid_box(np.array((0.0, 0.0, F1)), 0, (UX0 + 0.02, 1.07, 0), (UX0 + 0.66, 2.93, 1.32))
# Chairs for those who wait for a detective, along the wall of the stair.
for x in (-3.9, -3.25, -2.6):
    chair(x, AY0 + 0.34, F1)

# The office of the chief: the gun cabinet, a shelf with cups of the shooting team, the flag and two chairs for visitors.
left = SX1 + 0.015  # in front of the wall face of the office, so that nothing of the cabinet is in the face of the stairwell
box_((left, 12.16, 0), (left + 0.38, 13.64, 0.46), T['WOOD'], F1, solid=True)
box_((left, 12.16, 0.46), (left + 0.03, 13.64, 1.99), T['WHITE'], F1)
box_((left, 12.16, 1.99), (left + 0.38, 13.64, 2.08), T['WOOD'], F1, skip='')
for y in (12.16, 13.59, 12.86):
    box_((left + 0.33, y, 0.46), (left + 0.38, y + 0.05, 1.99), T['WOOD'], F1)
for y in (12.36, 12.63, 13.08, 13.35):
    box_((left + 0.10, y, 0.48), (left + 0.20, y + 0.09, 0.95), T['WOOD'], F1)  # the stock
    box_((left + 0.12, y + 0.02, 0.95), (left + 0.17, y + 0.07, 1.85), T['IRON'], F1)  # the barrel
    box_((left + 0.17, y + 0.02, 0.90), (left + 0.21, y + 0.07, 1.20), T['IRON'], F1)
solid_box(np.array((0.0, 0.0, F1)), 0, (left, 12.16, 0), (left + 0.38, 13.64, 2.08))
for y, high in ((14.45, 1.62), (15.10, 1.72), (15.75, 1.62)):  # medals of the chief, in frames
    box_((left, y - 0.24, high - 0.30), (left + 0.03, y + 0.24, high + 0.30), T['WOODTRIM'], F1, skip='x')
    box_((left + 0.03, y - 0.19, high - 0.25), (left + 0.032, y + 0.19, high + 0.25), T['FELT'], F1, skip='x')
    for side in (-1, 1):  # the ribbon
        piece([(left + 0.035, y + side * 0.09, F1 + high + 0.20), (left + 0.035, y + side * 0.03, F1 + high + 0.20),
               (left + 0.035, y, F1 + high), (left + 0.035, y + side * 0.04, F1 + high)][::side], [(0, 0), (1, 0), (1, 1), (0, 1)],
              dff.material(T['WHITE']))
    ring = [(left + 0.038, y + 0.085 * math.cos(a), F1 + high - 0.07 + 0.085 * math.sin(a)) for a in np.arange(8) * math.pi / 4]
    for k in (1, 3, 5):
        piece([ring[0], ring[k], ring[k + 1], ring[k + 2]], [(0, 0), (1, 0), (1, 1), (0, 1)], dff.material(T['GOLD']))
thing(2614, 3.5, 11.51, F1, 180, lift=0.78, solid=False)
for x in (2.5, 3.5):
    chair(x, 12.55, F1, 0)
cabinet(X1 - 0.35, 15.6, F1, 180)

# The locker room: a table for the break.
table(-14.3, -13.2, 2.7, 4.3)
solid_box(np.array((0.0, 0.0, F0)), 0, (-14.3, 2.7, 0), (-13.2, 4.3, 1.10))  # with the things on it
chair(-13.75, 2.3, yaw=0)
chair(-13.75, 4.7, yaw=180)
coffee_machine(-13.9, 3.1, 0.75, F0)
cups(-13.9, 3.9, 0.75, F0)

# Booking: the camera for the photos in front of the height chart, the table for fingerprints, chairs and the lockers for
# the things of prisoners.
for dx, dy in ((-0.25, -0.2), (-0.25, 0.2), (0.25, 0.0)):
    box_((-8.9 + dx - 0.02, 29.5 + dy - 0.02, 0), (-8.9 + dx + 0.02, 29.5 + dy + 0.02, 1.25), T['IRON'])
box_((-9.12, 29.38, 1.25), (-8.72, 29.62, 1.50), T['PLASTIC'])
box_((-9.24, 29.44, 1.30), (-9.12, 29.56, 1.45), T['IRON'])
solid_box(np.array((0.0, 0.0, F0)), 0, (-9.2, 29.25, 0), (-8.6, 29.75, 1.5))
table(-10.0, -8.6, BY + 0.06, BY + 0.66, high=1.05)
box_((-9.8, BY + 0.15, 1.05), (-9.4, BY + 0.55, 1.08), T['IRON'])  # the ink pad
box_((-9.2, BY + 0.15, 1.05), (-8.8, BY + 0.55, 1.06), T['WHITE'])  # the card
for x in (-4.3, -3.65, -3.0, -2.35):
    chair(x, BY + 0.34, yaw=0)
for k in range(6):
    y = 28.1 + k * 0.5
    box_((WX1 - 0.45, y, 0), (WX1 - 0.01, y + 0.49, 1.9), T['LOCKER'], solid=True)
    box_((WX1 - 0.47, y + 0.38, 0.95), (WX1 - 0.45, y + 0.42, 1.10), T['METAL'])

# One model of all the furniture.
names, v, t, mat, uv, normal = [], [], [], [], [], []
materials, base = [], 0
for points, faces, material, uv_, normal_ in furniture:
    if material['texture'] not in names:
        names.append(material['texture'])
        materials.append(material)
    v.append(points)
    t.append(faces + base)
    mat += [names.index(material['texture'])] * len(faces)
    uv.append(uv_)
    normal.append(normal_)
    base += len(points)
v, t, uv, normal = np.vstack(v), np.vstack(t), np.vstack(uv), np.vstack(normal)
day, night = shade(v)
# The game gives its furniture light by direction. Ours has it in the colours.
side = (0.84 + 0.16 * normal[:, 2] + 0.08 * np.abs(normal[:, 1]))[:, None]
day, night = (np.hstack([np.clip(c[:, :3] * side, 0, 255), c[:, 3:]]).astype(np.uint8) for c in (day, night))
origin = np.array((-5, 8, F0 + 0.04))
body = col.Collision('new', 0)
body.boxes = [(*(np.array(b[:3]) - origin), *(np.array(b[3:6]) - origin), *b[6:]) for b in solids]
p.make([dff.Part(v - origin, t, mat, materials, uv, normal, day, night)], tuple(origin), body)

# The elm beside the north wing grew into the sergeant's office. It moves 2.7 m towards the street and turns by a quarter, with its
# far copy.
for name in ('elmsparse_hism',):
    for i, t in enumerate(p.context):
        if t.name == name and math.hypot(t.position[0] - 628.2, t.position[1] + 557.34) < 1:
            old, rows = t.position.copy(), t.rows @ turning(90)
            new = old + (2.7, 0, 0)
            quaternion = scene.quaternion(rows)
            p.context[i] = scene.Thing(t.name, t.archive, new, rows, t.parts, t.collision, t.number, quaternion)
            for number in (t.number, 12078):  # 12078 is the far copy, which p.context leaves out
                p.map_lines.append('Move=%d, %.4f,%.4f,%.4f, %.4f,%.4f,%.4f, %s' % (number, *old, *new, ','.join('%.5f' % v for v in quaternion)))

p.map_lines += ['NoOccluder=616.883, -571.79, 14.6398', 'NoOccluder=615.905, -554.501, 14.6398']  # they would hide the room

# 12. Doors. The glass door of the game at the front stays and swings open by itself.
for x, y, deg in ((BACK_DOOR[0] - 0.03, -5.15, 0), (BACK_DOOR[1] + 0.03, -5.15, 180)):
    p.door('glass', (x, y, F0 + 0.30), deg, (-86, 86))
p.door('steel', (HUT_DOOR[0] - 0.03, 8.38, ROOF), 0, (-100, 100))
p.door('office', (PX, STAFF[0] - 0.03, F0), 90, (-95, 95))
p.door('panel', (STALL[0] - 0.03, 0.75, F0), 0, (-95, 95))
p.door('office', (EVID[0] - 0.03, -1.40, F0), 0, (-95, 95))
p.door('office', (INTV[1] + 0.03, -1.40, F0), 180, (-83, 95))
p.door('office', (CHIEF[0] - 0.03, 11.40, F1), 0, (-95, 95))
p.door('office', (DX, OFFICE[0] - 0.03, F0), 90, (-95, 95))

# 13. The map: the three teleports go. The weapons and armour of the room of the game move here while CJ is near.
p.remove_door('POLICE1', 627.642, -571.789)
p.remove_door('K_DHQR', 611.088, -583.495)
p.remove_door('K_DHQR', 621.239, -569.334)
# (model, ammunition as main.scm gives it, place). 1242 is the body armour.
PICKUPS = [(321, 1, (-13.3, 15.0)),  # the joke weapon in the showers
           (334, 1, (-6.45, -4.4)),  # nightstick
           (346, 35, (-12.4, 3.0)),  # pistol
           (1242, 0, (-8.0, -3.4)), (1242, 0, (-10.4, 30.9))]
p.script('AR PoliceDillimorePickups', people_.pickups(b'ARPDPK', tuple(p.world((-5, 8, F0 + 1))[0]),
                                                   [(model, ammunition, tuple(p.world((x, y, F0 + 0.8))[0])) for model, ammunition, (x, y) in PICKUPS],
                                                   appear=45, forget=70))
low, high = p.box()
p.ini = '''[Indoor.PoliceDillimore]
Box=%.1f,%.1f,%.1f, %.1f,%.1f,%.1f
Name=POLICE1
Sky=4
Windows=1
''' % (*(low - (0, 0, 1)), *(high + (0, 0, 1)))

# 14. People. The officers of Busy Pedestrians keep their script: a gun inside is a wanted level. Their places in the room of the
# game are turned into our squad room.
p.put([], 0, (323.1 + 2.33, 310 - 1.13, 998.15), (-2.5, 3.0, F0))
p.script('AR PoliceDillimore', people_.police(p, [(p.world((x, y, F0 + 1))[0], r) for x, y, r in ((0.0, -1.0, 7.0), (-4.0, 9.0, 9.0),
                                                                                                    (-6.0, 24.0, 8.0))],
                                               p.world((-5, 8, F0 + 1))[0]))


def person(n, model, kind, at_, towards, anim):
    d = p.world((*towards, 0))[0] - p.world((at_[0], at_[1], 0))[0]
    heading = math.degrees(math.atan2(-d[0], d[1])) % 360
    return 'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dType=%d\nPed%dAnim=%s\n' % (n, model, *p.world(at_)[0], heading, n, kind, n, anim)


def crowd(name, rows):
    return '\n[Crowd.PoliceDillimore%s]\nCenter=%.1f,%.1f,%.1f\nRadius=45\n' % (name, *p.world((-5, 8, F0 + 1))[0]) + ''.join(
        person(n + 1, *row) for n, row in enumerate(rows))


PEOPLE = {
    'Lobby': [(283, 6, (-0.65, 2.9, F0 + 1.0), (3.0, 2.9), 'COP_AMBIENT, Coplook_loop'),
              (161, 4, (0.85, 2.9, F0 + 1.0), (-0.65, 2.9), 'ped, IDLE_chat'),
              (131, 5, (4.55, 11.0, F0 + 1.0), (0.0, 11.0), 'PED, SEAT_idle')],
    'Upstairs': [(166, 4, (1.9, 2.0, F1 + 1.0), (1.9, 4.0), 'INT_OFFICE, OFF_Sit_Type_Loop'),
                 (165, 4, (-3.0, 4.6, F1 + 1.0), (-5.6, 4.6), 'ped, IDLE_HBHB')],
    'Back': [(72, 4, (-9.6, 24.0, F0 + 1.0), (-7.0, 24.0), 'CRACK, crckidle4'),
             (283, 6, (-14.0, 7.2, F0 + 1.0), (-15.5, 7.2), 'COP_AMBIENT, Coplook_think')],
}
for name, rows in PEOPLE.items():
    p.ini += crowd(name, rows)

# 15. What must work.
at = lambda x, y, z=F0 + 0.6: p.world((x, y, z))[0]
p.street = at(8.0, 5.3, -5.4)
p.opening((3.45, FRONT_DOOR[0], F0), (3.67, FRONT_DOOR[1], FRONT_DOOR[3]), axis=0)
p.opening((BACK_DOOR[0], -5.22, F0 + 0.30), (BACK_DOOR[1], BR[2], BACK_DOOR[3]))
p.opening((HUT_DOOR[0], 8.30, ROOF), (HUT_DOOR[1], 8.48, HUT_DOOR[3]))
for axis, outer, inner, a, b, z0, z1 in ALL_WINDOWS:
    low, high = [0.0, 0.0, z0], [0.0, 0.0, z1]
    low[axis], high[axis] = sorted((inner, outer))
    low[1 - axis], high[1 - axis] = a, b
    p.opening(tuple(low), tuple(high), axis)
p.goals = {'lobby': at(2.0, 5.3), 'at the counter': at(0.9, 4.0), 'squad room': at(-4.5, 2.5), 'locker room': at(-11.5, 6.0),
           'showers': at(-13.0, 15.0), 'evidence': at(-8.4, -3.0), 'interview': at(-4.3, -3.0), 'in the middle cell': at(-9.0, 22.0),
           'booking': at(-7.0, 29.5), 'sergeant': at(-2.2, 21.0), 'back corridor': at(-11.8, -3.0),
           'behind the back door': at(-11.8, -10.0, -5.0), 'detectives': at(0.3, 5.0, F1 + 0.6), 'chief': at(1.5, 12.5, F1 + 0.6),
           'inside the roof door': at(-1.7, 8.9, ROOF + 0.6), 'on the roof': at(-1.7, 4.0, ROOF + 0.6)}
EYES = [at(x, y, F0 + 1.7) for x, y in ((2.0, 5.3), (2.5, -3.0), (2.5, 12.0), (1.2, 4.0), (-4.5, 2.5), (-8.0, 7.0), (-6.0, 12.0), (-8.4, -3.0),
                                        (-3.0, -3.0), (-11.8, -3.0), (-11.8, 6.0), (-13.0, 15.0), (-5.4, 20.0), (-5.4, 25.0), (-1.5, 21.0),
                                        (-6.0, 29.6))]
EYES += [at(x, y, F1 + 1.7) for x, y in ((0.3, 2.0), (-3.0, 5.0), (2.0, 9.0), (2.0, 13.5))] + [at(-1.7, 8.9, ROOF + 1.7)]
DOORS = ('gen_doorshop3',)


def pictures_():
    """progress.png shows the state, views.png the rooms and the outside."""
    W = lambda x, y, h: at(x, y, F0 + h)
    U = lambda x, y, h: at(x, y, F1 + h)
    things, level = p.things(), p.building.position[2] + F0
    above = (things, at(-5, 12.7, 45), at(-5, 12.8, 0), (800, 600), 55)
    views = [
        (things, at(19, 3, -2.0), at(0, 7, -1.6), (800, 500), 85), (things, at(17, -20, -1.0), at(-3, 8, -2.5), (800, 500), 70),
        (things, W(3.0, 1.0, 1.7), W(0, 7.5, 1.1), (800, 500), 95), (things, W(2.6, 12.5, 1.8), W(0, 1.5, 1.0), (800, 500), 90),
        (things, W(-0.6, 6.0, 1.9), W(-7.5, 0.5, 0.7), (800, 500), 95), (things, W(-8.8, -0.8, 1.9), W(-1.0, 6.5, 0.8), (800, 500), 95),
        (things, W(-10.9, 1.5, 1.8), W(-12.5, 9.0, 0.8), (800, 500), 90), (things, W(-10.6, 14.2, 1.8), W(-15.0, 16.0, 0.8), (800, 500), 95),
        (things, W(-4.0, 17.5, 1.9), W(-9.0, 24.0, 0.8), (800, 500), 95), (things, W(-6.5, 28.3, 1.9), W(-1.0, 31.0, 0.8), (800, 500), 100),
        (things, W(-2.9, 18.0, 1.9), W(0.5, 25.0, 0.8), (800, 500), 95), (things, W(-6.0, -2.3, 1.8), W(-9.5, -5.0, 0.8), (800, 500), 95),
        (things, W(-6.5, 11.0, 1.8), W(-2.0, 9.8, 1.0), (800, 500), 95), (things, W(-10.8, 0.6, 1.8), W(-13.5, -0.8, 0.6), (800, 500), 95),
        (things, U(-4.8, 7.8, 1.9), U(2.0, 2.0, 0.7), (800, 500), 100), (things, U(4.6, 7.9, 1.9), U(-3.0, 2.5, 0.8), (800, 500), 100),
        (things, U(0.5, 12.0, 1.8), U(3.5, 14.5, 0.7), (800, 500), 95), (things, at(-1.7, 5.0, ROOF + 1.7), at(-1.7, 10, ROOF + 1.0), (800, 500), 75),
        (things, at(13, 0.0, -3.2), at(5.2, -1.0, -2.0), (800, 500), 70), (things, at(-28, 8, -3.0), at(-15.5, 7, -3.2), (800, 500), 70),
        (things, W(-11.0, 6.0, 1.9), W(-14.5, -1.0, 0.7), (800, 500), 95), (things, W(-0.6, 30.0, 1.9), W(-9.0, 28.8, 0.8), (800, 500), 100),
        (things, W(-10.5, 30.8, 1.9), W(0.0, 28.0, 0.8), (800, 500), 100), (things, U(3.8, 16.0, 1.9), U(0.0, 12.0, 0.8), (800, 500), 100),
        (things, U(0.3, 12.0, 1.9), U(4.0, 15.5, 0.8), (800, 500), 100), (things, U(-1.0, 6.0, 1.9), U(-5.5, 3.5, 1.0), (800, 500), 100),
        (things, U(2.0, 7.8, 1.9), U(-1.0, 1.0, 0.8), (800, 500), 100), (things, W(-10.6, 2.0, 1.8), W(-13.3, -0.8, 1.0), (800, 500), 90),
        above + (True, level + 2.4), above + (True, p.building.position[2] + F1 + 1.9)]
    with ProcessPoolExecutor(3) as pool:
        defaults = (None, None, None, (800, 500), 75, False, None)
        pics = list(pool.map(scene.picture, *zip(*[v + defaults[len(v):] for v in views])))
    sheet = Image.new('RGB', (1600, 500 * (len(views) // 2) + 100))
    for i, picture in enumerate(pics):
        sheet.paste(picture, (800 * (i % 2), 500 * (i // 2)))
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name)
    sheet.save(os.path.join(folder, 'views.png'))
    main = Image.new('RGB', (1600, 900))
    for i, k in enumerate((0, 3, 4, 14)):
        main.paste(pics[k].resize((800, 500)).crop((0, 25, 800, 475)), (800 * (i % 2), 450 * (i // 2)))
    main.save(os.path.join(folder, 'progress.png'))


if __name__ == '__main__':
    if 'pictures' not in sys.argv:
        p.explain('seats: new at (-0.83, 10.45)', 'it is a step of the stair beside the panel between the two flights, and no seat')
        p.explain('ar_door_panel at [609.2, -576.3, 16.9] has a gap of over 50 cm above it', 'it is the door of a toilet stall, and the stall is open at the top')
        problems = p.check(EYES, DOORS)
        print('\n'.join(problems) or 'every check passed')
        folder = p.save()
        print(folder, 'models used', p.used)
    if 'check' not in sys.argv:
        pictures_()
