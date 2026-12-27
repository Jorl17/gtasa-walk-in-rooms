"""The general store of Blueberry under the sign "LOCALS ONLY!", in the north end of sw_block05.

The front part of the building is the shop: the owner stands behind a long counter and faces the door. The flat-roofed part
behind it is the stock room, with a card table for the regulars, the back door and the side door. The roof of that part is where
Helena shoots at the targets (gf_meeting.scm), so the roof and its collision stay. The teleport led to the 24/7 room X7_11C,
which other buildings still use: its drinks and snack machines and its two arcade machines are in the shop."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import col
import cut
import dff
import pictures
import scene
import sets
import txd
from place import Place

p = Place('StoreBlueberry', 'sw_block05', (273, -158), 18640, shared=True, after='AmmuBlueberry')
B = p.building
p.context += [t for t in scene.around(273, -158, 250) if t.name.startswith(('cs_landbit', 'cunte_roads', 'cuntyeland'))
              and t.name not in {c.name for c in p.context}]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))


def local(*q):
    return p.world(q)[0]


# Frame of the building: the street is at +x, the side door at +y, the back door at -x.
F = 0.23                              # floor, just above the step before the front door
X0, XP, X1 = 5.56, (13.42, 13.54), 21.75     # back wall, the wall between stock room and shop, front wall
Y0, Y1, Y1B = 13.66, 25.92, 25.40     # south wall, north wall of the shop, north wall of the stock room
H, HB = 3.4, 3.2                      # ceilings: the roofs are at 6.14 and 3.55
# The front wall follows the porch of the building, 25 cm behind it.
FRONT = [(X1, Y0), (X1, 17.92), (20.81, 18.75), (20.81, 20.92), (X1, 21.75), (X1, Y1)]
DOOR = (19.41, 20.30)                 # of the front door, along y
STAFF = (23.95, 24.84)                # the door to the stock room, along y
SIDE = (8.82, 9.71)                   # the side door, along x
BACK = (19.35, 20.34)                 # the back door, along y: the recess of the building
HEAD = F + 2.07

# ---------------------------------------------------------------------------------------------------- textures
for name, archive in (('des_ghotwood1', 'cw_truckstopcs_t'), ('mp_apt1_ceiling', 'rybath'), ('cj_sheetmetal', 'genintint711_1'),
                      ('gun_ceiling3', 'genintint711_1'), ('cj_white_wall2', 'genintint711_1')):
    p.texture(name, like=(archive, name))
p.texture('sb_rug', pictures.crop('contachou1_lae2', 'ab_rug', size=(128, 128)).convert('RGB'), plain=True)
p.texture('sb_boots', pictures.crop('queensammo_sfs', 'ammu_boots', size=(256, 256)).convert('RGB'), plain=True)
for i in (1, 2, 3, 5, 6, 7):
    archive = 'gb_magazines01' if i < 4 else 'gb_books01'
    p.texture('sb_mag%d' % i, pictures.crop(archive, 'gb_magazine0%d' % i, (0, 0, 0.75, 1), (128, 256)).convert('RGB'))


def tinted(name, tint, source=('genintint711_1', 'cj_white_wall2')):
    grey = np.asarray(pictures.crop(*source, size=(128, 128)).convert('L'), float)
    grey = grey / grey.mean()
    picture = Image.fromarray(np.clip(grey[..., None] * tint, 0, 255).astype(np.uint8))
    return p.texture(name, picture, plain=True)


tinted('sb_green', (112, 128, 92))
tinted('sb_concrete', (118, 114, 106))
tinted('sb_block', (176, 170, 152))
tinted('sb_dark', (58, 46, 38))
tinted('sb_alu', (150, 152, 150))


def font(size, face='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % face, size)


def sign(name, size, background, texts, border=None, face='arialbd'):
    """texts: (y as a share of the height, text, letter height as a share, colour)."""
    w, h = size
    picture = Image.new('RGB', size, background)
    d = ImageDraw.Draw(picture)
    if border:
        d.rectangle((3, 3, w - 4, h - 4), outline=border, width=max(3, h // 30))
    margin = max(w // 20, max(3, h // 30) + 8)
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while d.textlength(text, font=font(s, face)) > w - 2 * margin:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, picture)


CREAM, RED, GREEN, INK = (232, 222, 192), (150, 40, 32), (40, 66, 44), (44, 36, 30)
sign('sb_boot', (512, 128), GREEN, [(0.5, "WORK BOOTS", .56, CREAM)], border=CREAM)
sign('sb_oil', (512, 128), CREAM, [(0.36, "MOTOR OIL", .42, RED), (0.76, "$2 a quart", .26, INK)], border=INK)
sign('sb_food', (512, 256), (40, 52, 40), [(0.20, "ROLLS & COFFEE", .20, (236, 214, 140)), (0.45, "EGG ROLL ..... $1.50", .14, CREAM),
     (0.63, "HAM ROLL ..... $2.00", .14, CREAM), (0.81, "COFFEE ......... 50c", .14, CREAM)], border=(150, 110, 60))
sign('sb_lotto', (256, 128), (232, 192, 52), [(0.36, "LOTTO", .48, RED), (0.77, "draw on Saturday", .18, INK)], border=RED)
sign('sb_drinks', (512, 128), RED, [(0.5, "COLD DRINKS", .52, CREAM)], border=CREAM)
sign('sb_mags', (512, 128), GREEN, [(0.5, "PAPERS & MAGAZINES", .44, CREAM)], border=CREAM)
sign('sb_staff', (256, 64), CREAM, [(0.5, "PRIVATE", .5, RED)], border=RED)
sign('sb_note', (256, 128), (242, 236, 214), [(0.24, "Not from", .28, INK), (0.52, "Blueberry?", .30, INK),
     (0.80, "Then pay cash.", .25, INK)], face='segoepr')
sign('sb_delivery', (256, 256), (240, 236, 222), [(0.16, "DRIVERS", .15, RED), (0.36, "bring it to the", .12, INK),
     (0.52, "SIDE DOOR", .15, INK), (0.70, "before noon", .12, INK), (0.86, "and count it!", .11, INK)], face='Inkfree')
sign('sb_label', (128, 64), (176, 34, 28), [(0.34, "MOTOR OIL", .30, CREAM), (0.72, "10W-40", .28, (240, 200, 70))])

GLASS = 'glass'      # not a texture: the plain glass of the windows


class Model:
    """Flat faces in the frame of the building, gathered for one model, with their collision."""

    def __init__(self):
        self.faces, self.solid = {}, col.Collision('new', 0)

    def face(self, points, facing, texture, uv, light=(178, 126), solid=False):
        points = np.asarray(points, float)
        n = sum(np.cross(points[i], points[(i + 1) % len(points)]) for i in range(len(points)))
        if np.dot(n, facing) < 0:
            points = points[::-1]
        self.faces.setdefault(texture, []).append((points, np.asarray(facing, float) / np.linalg.norm(facing), uv, light))
        if solid:
            self.collide(points)

    def collide(self, points, both=True):
        t = np.array([(0, k, k + 1) for k in range(1, len(points) - 1)])
        self.solid.add_faces(np.asarray(points, float), t, 4)
        if both:
            self.solid.add_faces(np.asarray(points, float), t[:, ::-1], 4)

    def rect(self, axis, at, low, high, facing, texture, uv=None, light=(178, 126), solid=False, fit=False):
        """An upright or flat rectangle at the coordinate `at` of `axis`. uv: repeats per metre. fit: the texture fills it once and
        reads correctly from the side that it faces."""
        a, b = [i for i in range(3) if i != axis]
        c = np.full((4, 3), at, float)
        c[:, a] = [low[0], high[0], high[0], low[0]]
        c[:, b] = [low[1], low[1], high[1], high[1]]
        f = np.zeros(3)
        f[axis] = facing
        if fit:
            u = (c[:, a] - low[0]) / (high[0] - low[0])
            v = (c[:, b] - low[1]) / (high[1] - low[1])
            if axis == 2:
                v = 1 - v
            else:
                if (axis == 1 and facing > 0) or (axis == 0 and facing < 0):
                    u = 1 - u
                v = 1 - v
            table = {tuple(q.round(4)): (s, t) for q, s, t in zip(c, u, v)}
            mapping = lambda pts, table=table: np.array([table[tuple(q.round(4))] for q in pts])
        else:
            k = uv or 0.5
            mapping = lambda pts, a=a, b=b, k=k: np.stack([pts[:, a] * k, -pts[:, b] * k], 1)
        self.face(c, f, texture, mapping, light, solid)

    def box(self, low, high, texture, uv=None, light=(178, 126), solid=True):
        for axis in range(3):
            a, b = [i for i in range(3) if i != axis]
            for value, side in ((low[axis], -1), (high[axis], 1)):
                if axis == 2 and side < 0 and value < 1.1:
                    continue
                self.rect(axis, value, (low[a], low[b]), (high[a], high[b]), side, texture, uv, light, solid)

    def wall(self, start, end, z0, z1, inward, texture, holes=(), uv=0.5, solid=True, light=(178, 126)):
        """An upright wall from `start` to `end` (x, y), seen from `inward`. holes: (from, to, z from, z to), where from and to
        are values of the coordinate that changes most along the wall."""
        start, end = np.array(start, float), np.array(end, float)
        k = int(np.argmax(np.abs(end - start)))
        lo, hi = sorted((start[k], end[k]))
        at = lambda s: start + (end - start) * (s - start[k]) / (end[k] - start[k])
        along = sorted({lo, hi} | {min(max(h[i], lo), hi) for h in holes for i in (0, 1)})
        up = sorted({z0, z1} | {min(max(h[i], z0), z1) for h in holes for i in (2, 3)})
        unit = (end - start) / np.linalg.norm(end - start)
        for s0, s1 in zip(along, along[1:]):
            for a, b in zip(up, up[1:]):
                if any(h[0] <= (s0 + s1) / 2 <= h[1] and h[2] <= (a + b) / 2 <= h[3] for h in holes):
                    continue
                c = [(*at(s0), a), (*at(s1), a), (*at(s1), b), (*at(s0), b)]
                self.face(c, (*inward, 0), texture, lambda pts, u=unit: np.stack([(pts[:, :2] @ u) * uv, -pts[:, 2] * uv], 1), light)
                if solid:
                    self.collide(c)

    def tunnel(self, outer, inner, z0, z1, texture, floor=None):
        """The four sides of an opening between two lines: outer (two points x, y) and inner (the same two, further in).
        floor: the texture of its floor, or None for no floor."""
        (a, b), (c, d) = np.array(outer, float), np.array(inner, float)
        middle = (a + b + c + d) / 4
        for q, r in ((a, c), (b, d)):
            face = [(*q, z0), (*r, z0), (*r, z1), (*q, z1)]
            side = r - q
            normal = np.array((-side[1], side[0]))
            if (middle - q) @ normal < 0:
                normal = -normal
            self.face(face, (*normal, 0), texture, lambda pts: np.stack([pts[:, 0] + pts[:, 1], -pts[:, 2]], 1))
            self.collide(face)
        for z, up, t in ((z0, 1, floor), (z1, -1, texture)):
            if t:
                face = [(*a, z), (*b, z), (*d, z), (*c, z)]
                self.face(face, (0, 0, up), t, lambda pts: pts[:, :2] * 0.6)
                self.collide(face)

    def parts(self):
        out = []
        for texture, group in self.faces.items():
            v, t, uvs, normals, day, night = [], [], [], [], [], []
            for points, facing, uv, light in group:
                base = len(v)
                v += list(points)
                uvs += list(uv(points))
                normals += [facing] * len(points)
                day += [(light[0], light[0], light[0] - 4, 255)] * len(points)
                night += [(light[1], light[1] - 6, light[1] - 16, 255)] * len(points)
                t += [(base, base + k, base + k + 1) for k in range(1, len(points) - 1)]
            material = dff.material('', (150, 175, 175, 60)) if texture == GLASS else dff.material(texture)
            out.append(dff.Part(np.array(v), t, np.zeros(len(t), int), [material], uvs, np.array(normals),
                                np.array(day, np.uint8), np.array(night, np.uint8)))
        return out

    def make(self, name):
        return p.make([dff.merge(self.parts())], (0, 0, 0), self.solid, name=name)


def rows_turn(degrees):
    a = math.radians(degrees)
    return np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])


def add(number, at, turn=0):
    """A model of the game at a local point, turned against the building."""
    thing = p.add(number, at)
    thing.rows = rows_turn(turn) @ B.rows
    return thing


def block(low, high):
    """An invisible box of collision, for a piece that has none."""
    solid = col.Collision('new', 0)
    v = np.array([[x, y, z] for z in (low[2], high[2]) for x, y in ((low[0], low[1]), (high[0], low[1]), (high[0], high[1]), (low[0], high[1]))])
    t = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
    solid.add_faces(v, np.array(t), 4)
    return solid


# ---------------------------------------------------------------------------------------------------- the windows
# (outer line: the painted pane of the building, z from, z to, inner line: the wall of the room), each as two points (x, y).
def on_front(y0, y1):
    return ((21.9, y0), (21.9, y1)), ((X1, y0), (X1, y1))


def on_angle(x_pane, y_pane, x_room, y_room):
    return ((x_pane[0], y_pane[0]), (x_pane[1], y_pane[1])), ((x_room[0], y_room[0]), (x_room[1], y_room[1]))


WINDOWS = [
    (*on_front(14.44, 17.51), 0.75, 2.82, 1),
    (*on_angle((21.10, 21.78), (18.63, 18.02), (21.03, 21.71), (18.557, 17.952)), 0.73, 2.84, 2),
    (*on_angle((21.10, 21.78), (21.04, 21.64), (21.03, 21.71), (21.115, 21.715)), 0.76, 2.88, 3),
    (*on_front(22.16, 25.13), 0.76, 2.88, 4),
    (((6.01, 25.48), (8.55, 25.48)), ((6.01, Y1B), (8.55, Y1B)), 0.48, 2.74, 5),
    (((9.97, 25.48), (12.51, 25.48)), ((9.97, Y1B), (12.51, Y1B)), 0.48, 2.74, 6),
]
holes_in = lambda axis, key: [(min(i[0][axis], i[1][axis]), max(i[0][axis], i[1][axis]), z0, z1) for o, i, z0, z1, n in WINDOWS if n in key]

shell, glass = Model(), Model()
DADO = F + 0.95
WALLS = []          # (start, end, inward, holes) of the shop
for start, end, inward, holes in (
        (FRONT[0], FRONT[1], (-1, 0), holes_in(1, (1,))),
        (FRONT[1], FRONT[2], (-0.665, -0.747), holes_in(0, (2,))),
        (FRONT[2], FRONT[3], (-1, 0), [(DOOR[0], DOOR[1], F, HEAD)]),
        (FRONT[3], FRONT[4], (-0.665, 0.747), holes_in(0, (3,))),
        (FRONT[4], FRONT[5], (-1, 0), holes_in(1, (4,))),
        ((XP[1], Y1), (X1, Y1), (0, -1), []),
        ((XP[1], Y0), (X1, Y0), (0, 1), []),
        ((XP[1], Y0), (XP[1], Y1), (1, 0), [(STAFF[0], STAFF[1], F, HEAD)])):
    shell.wall(start, end, F, DADO, inward, 'des_ghotwood1', holes, uv=0.55)
    shell.wall(start, end, DADO, H, inward, 'sb_green', holes, uv=0.5)
    # A rail on top of the planks.
    a, b = np.array(start, float) + np.array(inward) * 0.015, np.array(end, float) + np.array(inward) * 0.015
    shell.wall(a, b, DADO - 0.02, DADO + 0.05, inward, 'sb_dark', holes, solid=False)
# The stock room: bare painted blocks.
for start, end, inward, holes in (
        ((XP[0], Y0), (XP[0], Y1B), (-1, 0), [(STAFF[0], STAFF[1], F, HEAD)]),
        ((X0, Y0), (XP[0], Y0), (0, 1), []),
        ((X0, Y1B), (XP[0], Y1B), (0, -1), holes_in(0, (5, 6)) + [(SIDE[0], SIDE[1], F, HEAD)]),
        ((X0, Y0), (X0, Y1B), (1, 0), [(BACK[0] + 0.05, BACK[1] - 0.05, F, HEAD)])):
    shell.wall(start, end, F, HB, inward, 'sb_block', holes, uv=0.45)
# The wall between the two rooms, above the lower ceiling and north of the stock room.
shell.wall((XP[0], Y1B), (XP[0], Y1), F, HB, (-1, 0), 'sb_block')
# Floors and ceilings.
shell.face([(*q, F) for q in [(XP[1], Y0)] + FRONT + [(XP[1], Y1)]], (0, 0, 1), 'des_ghotwood1',
           lambda pts: np.stack([pts[:, 1] * 0.4, pts[:, 0] * 0.4], 1), (170, 122), solid=False)
for low, high in (((XP[1], Y0), (20.81, Y1)), ((20.81, Y0), (X1, 17.92)), ((20.81, 21.75), (X1, Y1))):
    shell.collide(np.array([(low[0], low[1], F), (high[0], low[1], F), (high[0], high[1], F), (low[0], high[1], F)]), both=False)
for tri in (((20.81, 17.92), (X1, 17.92), (20.81, 18.75)), ((20.81, 20.92), (X1, 21.75), (20.81, 21.75))):
    shell.collide(np.array([(*q, F) for q in tri]), both=False)
shell.rect(2, H, (XP[1], Y0), (X1, Y1), -1, 'mp_apt1_ceiling', 0.5, light=(165, 120))
shell.rect(2, F, (X0, Y0), (XP[0], Y1B), 1, 'sb_concrete', 0.35, light=(150, 105), solid=True)
shell.rect(2, HB, (X0, Y0), (XP[0], Y1B), -1, 'sb_block', 0.4, light=(140, 100))
# Dark beams under the ceiling of the shop.
for y in (16.0, 19.2, 22.4):
    shell.box((XP[1], y - 0.09, H - 0.16), (X1, y + 0.09, H - 0.002), 'des_ghotwood1', 0.6, light=(115, 85), solid=False)
# The opening between the two rooms.
shell.tunnel(((XP[0], STAFF[0]), (XP[0], STAFF[1])), ((XP[1], STAFF[0]), (XP[1], STAFF[1])), F, HEAD, 'sb_dark', floor='des_ghotwood1')
# Front door: from the painted door of the porch to the wall of the room.
shell.tunnel(((21.01, DOOR[0]), (21.01, DOOR[1])), ((20.81, DOOR[0]), (20.81, DOOR[1])), F, HEAD, 'sb_dark', floor='des_ghotwood1')
shell.wall((21.01, BACK[0]), (21.01, DOOR[0]), F, 2.33, (1, 0), 'sb_dark')
shell.wall((21.01, DOOR[1]), (21.01, 20.37), F, 2.33, (1, 0), 'sb_dark')
shell.wall((21.01, DOOR[0]), (21.01, DOOR[1]), HEAD, 2.33, (1, 0), 'sb_dark')
# The porch: its angled walls, which the building no longer has as collision, and its floor.
for a, b in (((22.0, 17.96), (21.01, 18.84)), ((21.01, 20.83), (22.01, 21.71))):
    for s0, s1, h0, h1 in ((21.01, 22.01, 0.06, 0.73), (21.01, 22.01, 2.86, 3.47), (21.01, 21.1, 0.73, 2.86), (21.78, 22.01, 0.73, 2.86)):
        at = lambda x: (x, a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]))
        shell.collide(np.array([(*at(s0), h0), (*at(s1), h0), (*at(s1), h1), (*at(s0), h1)]))
shell.collide(np.array([(21.01, 18.84, 0.06), (21.01, DOOR[0], 0.06), (21.01, DOOR[0], 3.47), (21.01, 18.84, 3.47)]))
shell.collide(np.array([(21.01, DOOR[1], 0.06), (21.01, 20.83, 0.06), (21.01, 20.83, 3.47), (21.01, DOOR[1], 3.47)]))
# Side door: from the recess to the wall of the stock room.
shell.tunnel(((SIDE[0], 25.485), (SIDE[1], 25.485)), ((SIDE[0], Y1B), (SIDE[1], Y1B)), F, HEAD, 'sb_dark', floor='sb_concrete')
# The floor of the recess is 5 cm lower.
shell.wall((SIDE[0], 25.485), (SIDE[1], 25.485), 0.13, F, (0, 1), 'sb_alu', solid=False)
shell.wall((8.76, 25.485), (SIDE[0], 25.485), 0.14, 2.41, (0, 1), 'sb_dark')
shell.wall((SIDE[1], 25.485), (9.76, 25.485), 0.14, 2.41, (0, 1), 'sb_dark')
shell.wall((SIDE[0], 25.485), (SIDE[1], 25.485), HEAD, 2.41, (0, 1), 'sb_dark')
# Back door: the recess gets a slope up to the floor, and the frame of the door is at its end.
shell.face([(5.0, BACK[0] - 0.11, 0.05), (5.46, BACK[0] - 0.11, F), (5.46, BACK[1] - 0.01, F), (5.0, BACK[1] - 0.01, 0.05)], (0, 0, 1),
           'sb_concrete', lambda pts: pts[:, :2] * 0.6, solid=True)
shell.tunnel(((5.46, BACK[0] + 0.05), (5.46, BACK[1] - 0.05)), ((X0, BACK[0] + 0.05), (X0, BACK[1] - 0.05)), F, HEAD, 'sb_dark',
             floor='sb_concrete')
shell.wall((5.46, BACK[0] - 0.11), (5.46, BACK[0] + 0.05), 0.05, 2.17, (-1, 0), 'sb_dark')
shell.wall((5.46, BACK[1] - 0.05), (5.46, BACK[1]), 0.05, 2.17, (-1, 0), 'sb_dark')

# The windows: the sides of each hole, the pane with its frame, and the collision of the pane.
for outer, inner, z0, z1, n in WINDOWS:
    shell.tunnel(outer, inner, z0, z1, 'sb_dark', floor='des_ghotwood1')
    a, b = np.array(outer, float)
    along = (b - a) / np.linalg.norm(b - a)
    normal = np.array((-along[1], along[0]))
    if normal @ (a - np.array(inner[0], float)) < 0:
        normal = -normal
    quad = [(*a, z0), (*b, z0), (*b, z1), (*a, z1)]
    for s in (1, -1):
        glass.face(quad, (*(normal * s), 0), GLASS, lambda pts: pts[:, 1:] * 0.5, light=(200, 120))
    glass.collide(quad)
    width = np.linalg.norm(b - a)
    bars = [(0, 0.04, z0, z1), (width - 0.04, width, z0, z1), (0.04, width - 0.04, z0, z0 + 0.04), (0.04, width - 0.04, z1 - 0.04, z1)]
    if width > 2:
        bars.append((width / 2 - 0.02, width / 2 + 0.02, z0 + 0.04, z1 - 0.04))
    for s0, s1, h0, h1 in bars:
        for offset in (0.015, -0.015):
            c, d = a + along * s0 + normal * offset, a + along * s1 + normal * offset
            for way in (1, -1):
                shell.face([(*c, h0), (*d, h0), (*d, h1), (*c, h1)], (*(normal * way), 0), 'sb_alu',
                           lambda pts: pts[:, 1:] * 1.0, (190, 130))
# Ceiling lamps of the shop and the stock room.
for x in (15.6, 19.2):
    for y in (15.0, 17.6, 20.8, 24.2):
        shell.rect(2, H - 0.012, (x - 0.55, y - 0.2), (x + 0.55, y + 0.2), -1, 'gun_ceiling3', fit=True, light=(255, 230))
for x, y in ((7.6, 17.0), (11.4, 17.0), (7.4, 23.2), (11.4, 23.2)):
    shell.rect(2, HB - 0.012, (x - 0.6, y - 0.13), (x + 0.6, y + 0.13), -1, 'gun_ceiling3', fit=True, light=(255, 225))
shell.make('ar_sb_shell')

# ---------------------------------------------------------------------------------------------------- furniture of our own
own = Model()
WOOD = 'des_ghotwood1'


def poster(axis, at, centre, z, width, height, facing, texture, light=(200, 150)):
    own.rect(axis, at, (centre - width / 2, z - height / 2), (centre + width / 2, z + height / 2), facing, texture, fit=True, light=light)


def can(x, y, z, facing=0.0, radius=0.065, tall=0.17):
    """A can of motor oil. facing: the direction, in degrees, from which the whole label is read."""
    turned = math.radians(facing - 90)
    ring = [(x + radius * math.cos(turned + k * math.pi / 3), y + radius * math.sin(turned + k * math.pi / 3)) for k in range(7)]
    for k, (a, b) in enumerate(zip(ring, ring[1:])):
        face = [(*a, z), (*b, z), (*b, z + tall), (*a, z + tall)]
        # The label goes around twice, so that all of it is seen from any side. Its left is at the left of the viewer.
        u = {tuple(np.round(q, 4)): ((k % 3 + i) / 3, v) for i, q, v in
             ((0, face[0], 1), (1, face[1], 1), (1, face[2], 0), (0, face[3], 0))}
        own.face(face, ((a[0] + b[0]) / 2 - x, (a[1] + b[1]) / 2 - y, 0), 'sb_label',
                 lambda pts, u=u: np.array([u[tuple(np.round(q, 4))] for q in pts]), (200, 145))
    own.face([(*q, z + tall) for q in ring[:-1]], (0, 0, 1), 'sb_alu', lambda pts: pts[:, :2] * 2, (210, 150))


# Behind the counter, above the shelves: the signs.
poster(0, XP[1] + 0.02, 17.35, F + 2.45, 0.9, 0.45, 1, 'sb_lotto')
poster(0, XP[1] + 0.02, 18.6, F + 2.3, 0.86, 0.43, 1, 'sb_note')
poster(0, XP[1] + 0.02, 24.4, F + 2.33, 0.8, 0.2, 1, 'sb_staff')
# South wall: the work boots at the back, then the magazines, the cold drinks at the front.
poster(1, Y0 + 0.03, 15.1, F + 1.55, 2.4, 1.3, 1, 'sb_boots', light=(190, 140))
for x0, x1, z0, z1 in ((13.85, 16.35, 0.86, 0.9), (13.85, 16.35, 2.2, 2.24), (13.86, 13.9, 0.9, 2.2), (16.3, 16.34, 0.9, 2.2)):
    own.box((x0, Y0, F + z0), (x1, Y0 + 0.07, F + z1), WOOD, 0.8, solid=False)
poster(1, Y0 + 0.02, 15.1, F + 2.6, 1.8, 0.45, 1, 'sb_boot')
# A bench to try them on.
own.box((14.3, Y0 + 0.55, F + 0.4), (15.6, Y0 + 0.95, F + 0.46), WOOD, 1.0)
for x in (14.36, 15.5):
    own.box((x, Y0 + 0.6, F), (x + 0.05, Y0 + 0.9, F + 0.4), 'sb_dark', 1.0, solid=False)
# The magazine rack: a sloped wooden rack with three rows of covers.
own.box((16.7, Y0, F), (18.3, Y0 + 0.34, F + 0.5), WOOD, 0.8)
own.box((16.7, Y0, F + 0.5), (18.3, Y0 + 0.04, F + 1.55), WOOD, 0.8)
for x in (16.7, 18.26):
    own.box((x, Y0 + 0.04, F + 0.5), (x + 0.04, Y0 + 0.2, F + 1.55), WOOD, 0.8, solid=False)
for row in range(3):
    z = F + 0.52 + 0.34 * row
    own.box((16.74, Y0 + 0.04, z - 0.02), (18.26, Y0 + 0.24, z), WOOD, 0.8, solid=False)
    for i in range(6):
        x = 16.78 + 0.245 * i
        a, b = Y0 + 0.19, Y0 + 0.09
        own.face([(x, a, z), (x + 0.21, a, z), (x + 0.21, b, z + 0.29), (x, b, z + 0.29)], (0, 1, 0.3),
                 'sb_mag%d' % (1, 5, 2, 6, 3, 7)[(i + 2 * row) % 6],
                 lambda pts, x=x, z=z: np.stack([(x + 0.21 - pts[:, 0]) / 0.21, 1 - (pts[:, 2] - z) / 0.29], 1), (210, 160))
poster(1, Y0 + 0.02, 17.5, F + 1.9, 1.6, 0.4, 1, 'sb_mags')
poster(1, Y0 + 0.02, 19.75, F + 2.8, 1.8, 0.45, 1, 'sb_drinks')
# North wall: the bar for rolls and coffee, with its board.
own.box((14.5, Y1 - 0.62, F), (17.3, Y1, F + 0.98), WOOD, 0.8)
own.box((14.45, Y1 - 0.68, F + 0.98), (17.35, Y1, F + 1.03), 'sb_dark', 1.0, light=(210, 160))
poster(1, Y1 - 0.02, 15.9, F + 2.05, 1.7, 0.85, -1, 'sb_food')
# Window display: cans of motor oil and petrol cans on a low stand, seen from the street.
own.box((21.2, 14.7, F), (21.68, 17.3, F + 0.48), WOOD, 0.8)
for level, count in enumerate((4, 3, 2)):
    for i in range(count):
        for x in (21.34, 21.5):
            can(x, 14.92 + 0.14 * i + 0.07 * level, F + 0.48 + 0.17 * level)
for i in range(6):
    for j in range(2 - i % 2):
        can(21.34 + 0.16 * j, 15.7 + 0.2 * i, F + 0.48)
for y, z in ((16.95, 0.48), (16.95, 0.66)):
    own.box((21.3, y - 0.14, F + z), (21.62, y + 0.14, F + z + 0.18), 'sb_dark', 1.0, solid=False)
# The second window has the same kind of stand, with petrol cans.
own.box((21.2, 22.35, F), (21.68, 24.95, F + 0.48), WOOD, 0.8)
# A pallet of oil on the end of the first island, under its price.
for level, (nx, ny) in enumerate(((4, 3), (3, 2), (2, 1))):
    for i in range(nx):
        for j in range(ny):
            can(19.6 + 0.14 * i + 0.07 * level, 16.3 + 0.14 * j + 0.07 * level, F + 0.3 + 0.17 * level, 270)
own.box((19.5, 16.2, F), (20.14, 16.72, F + 0.3), WOOD, 1.0)
poster(0, 20.16, 16.46, F + 0.15, 0.5, 0.22, 1, 'sb_oil')
# Cans of oil on the top shelf of that island.
for i in range(12):
    can(16.75 + 0.22 * i, 16.35 + 0.32 * (i % 2), F + 1.425, 270)
# Stock room: the board for the drivers at the side door.
poster(1, Y1B - 0.02, 13.0, F + 1.55, 0.6, 0.6, -1, 'sb_delivery')
# Nobody walks through the cans.
for low, high in (((21.2, 14.7), (21.68, 17.3)), ((21.2, 22.35), (21.68, 24.95)), ((19.5, 16.2), (20.14, 16.72))):
    solid = block((*low, F), (*high, F + 1.0))
    own.solid.add(solid.v, solid.t, 4)
own.make('ar_sb_furn')
glass_thing = glass.make('ar_sb_glass')
glass_thing.flags = 0x200004                     # seen from both sides, and drawn last

# ---------------------------------------------------------------------------------------------------- sets
CLERK_X = 14.91
sets.counter(p, (CLERK_X, 19.9, F), 0, width=3.4, front_colour=(150, 105, 80), top_colour=(120, 88, 62), style='panels',
             items=('jar', 'papers', 'bell'), seed=31)
sets.shelves(p, (XP[1], 19.9, F), 0, units=4, goods=('preserves', 'soup'), frame='cj_wood1', colour=(150, 115, 85),
             height=1.85, seed=32)
sets.shelves(p, (18.05, 16.05, F), 90, units=3, levels=3, goods=('soup', 'preserves'), double=True, height=1.4, empty=0.18,
             frame='cj_wood1', colour=(165, 130, 95), seed=33)
sets.shelves(p, (18.0, 21.75, F), 90, units=3, levels=3, goods=('cleaning', 'tools'), double=True, height=1.4,
             frame='cj_wood1', colour=(165, 130, 95), seed=34)
sets.drinks_machine(p, (19.6, Y0, F), 90, kinds=('sprunk', 'snacks'), waste_bin=False, seed=35)

# ---------------------------------------------------------------------------------------------------- models of the game
# A stag above the shelves behind the counter.
add(1736, (XP[1] + 0.3, 19.9, F + 2.55), 90).collision = None
# Rolls and coffee.
add(2500, (14.85, Y1 - 0.25, F + 1.03), 0)     # its origin is at its foot
add(2500, (15.35, Y1 - 0.25, F + 1.03), 0)
add(2342, (16.15, Y1 - 0.38, F + 1.12), 180)
add(2342, (16.85, Y1 - 0.38, F + 1.12), 0)
# The table at the window, where the regulars watch who comes in.
TABLE = (19.95, 23.6)                        # clear of the end of the shelf at x 19.4
add(2644, (TABLE[0], TABLE[1], F + 0.43))
CHAIRS = [(TABLE[0], TABLE[1] - 0.78, 0), (TABLE[0], TABLE[1] + 0.78, 180)]     # (x, y, direction that the sitter looks)
# The two arcade machines of the room, on the north wall.
add(2681, (18.35, Y1 - 0.55, F))
add(2778, (19.35, Y1 - 0.55, F))
# Petrol cans on the stand in the second window.
for y in (22.6, 23.1, 23.6, 24.1, 24.6):
    add(1650, (21.42, y, F + 0.48 + 0.3), 90)
add(1885, (20.4, 17.75, F))                # baskets by the door
# The stock room: oil drums, cartons, shelves, the card table and the television.
for x, y in ((6.15, 14.3), (7.0, 14.25), (6.2, 15.15)):
    add(3632, (x, y, F + 0.48))
for number, x, y, z in ((1221, 8.3, 14.3, 0.46), (1220, 9.35, 14.2, 0.34), (1230, 8.35, 14.3, 1.3), (1221, 10.3, 14.3, 0.46),
                        (1230, 6.3, 17.0, 0.42), (1220, 6.2, 24.6, 0.34)):
    add(number, (x, y, F + z))
sets.shelves(p, (XP[0], 17.6, F), 180, units=4, goods=('parcels', 'soup', 'tools'), height=2.0, empty=0.25, seed=36)
sets.shelves(p, (XP[0], 21.9, F), 180, units=2, goods=('parcels',), height=2.0, empty=0.3, seed=37)
CARDS = (7.6, 22.9)
add(2644, (CARDS[0], CARDS[1], F + 0.43))
STOCK_CHAIRS = [(CARDS[0], CARDS[1] - 0.78, 0), (CARDS[0] - 0.78, CARDS[1], 270), (CARDS[0] + 0.78, CARDS[1], 90),
                (CARDS[0], CARDS[1] + 0.78, 180)]
for x, y, looks in CHAIRS + STOCK_CHAIRS:
    # The back of the chair of the game is towards +y.
    add(1720, (x, y, F), looks + 180).collision = block((-0.25, -0.25, 0.0), (0.25, 0.25, 0.95))
# A stack of tyres (the truck tyre of the game at the size of a car tyre), and the mop.
part = dff.merge(dff.read(assets.files().get(assets.models()[1327][0] + '.dff')))
for material in part.materials:
    p.texture(material['texture'], like=(assets.models()[1327][1], material['texture']))
points = part.v - (part.v.min(0) + part.v.max(0)) / 2
points = points * 0.72 / np.ptp(points, axis=0).max()
if np.ptp(points[:, 2]) > np.ptp(points[:, 0]):
    points = points[:, [2, 1, 0]] * (-1, 1, 1)          # laid flat
thick = np.ptp(points[:, 2])
colour = lambda k: np.tile(np.array((k, k, k, 255), np.uint8), (len(points), 1))
stack = []
for x, y, levels in ((11.6, 14.15, 4), (12.45, 14.2, 3)):
    for level in range(levels):
        stack.append(dff.Part(points + (x, y, F + thick * (level + 0.5)), part.t, part.mat, part.materials, part.uv, part.normal,
                              colour(130), colour(95)))
    block_ = block((x - 0.36, y - 0.36, F), (x + 0.36, y + 0.36, F + thick * levels))
    p.make([dff.merge([stack.pop() for _ in range(levels)])], (0, 0, 0), block_, name='ar_sb_tyres%d' % levels)
add(1778, (12.9, 25.0, F))
own2 = Model()
# A work bench, the rug under the card table and two pallets.
own2.box((X0, 16.0, F + 0.86), (X0 + 0.7, 18.3, F + 0.92), WOOD, 1.0)
for y in (16.05, 18.2):
    own2.box((X0 + 0.05, y, F), (X0 + 0.65, y + 0.07, F + 0.86), 'sb_dark', 1.0)
own2.rect(2, F + 0.006, (CARDS[0] - 1.5, CARDS[1] - 1.4), (CARDS[0] + 1.5, CARDS[1] + 1.4), 1, 'sb_rug', fit=True, light=(160, 112))
for x in (8.9, 10.4):
    for k in range(4):
        own2.box((x, 16.4 + 0.3 * k, F + 0.1), (x + 1.1, 16.62 + 0.3 * k, F + 0.14), WOOD, 1.0, solid=False)
    for k in range(3):
        own2.box((x + 0.5 * k, 16.4, F), (x + 0.5 * k + 0.1, 17.52, F + 0.1), 'sb_dark', 1.0, solid=False)
own2.box((X0, 22.3, F), (X0 + 0.55, 23.4, F + 0.6), WOOD, 1.0)
own2.make('ar_sb_stand')
for x, y, z in ((9.45, 17.0, 0.5), (10.95, 16.8, 0.5), (10.95, 16.95, 1.12)):
    add(1221 if z < 1 else 1220, (x, y, F + z))
add(1650, (X0 + 0.35, 16.4, F + 1.22), 30)
add(1650, (X0 + 0.35, 16.8, F + 1.22), 70)
add(2500, (X0 + 0.35, 17.8, F + 0.92), 90)
add(1749, (X0 + 0.3, 22.85, F + 0.6), 90)

# ---------------------------------------------------------------------------------------------------- pictures
old = pictures.photo((300.0, -215.0, 14.0), (250.0, -160.0, 3.0), old=True)
sets.picture(p, (16.9, Y1, F), 270, image=pictures.photo((287.0, -158.0, 4.0), (268.0, -158.0, 3.0), old=True),
             name='sb_photo1', width=0.6, height=0.45, z=2.75)
sets.picture(p, (XP[1], 22.55, F), 0, image=old, name='sb_photo2', width=0.9, height=0.65, z=1.95)
# The drivers' map of the state, on the wall of the stock room, and a picture of the mountain.
sets.picture(p, (X0, 15.0, F), 0, image=pictures.state_map(size=(512, 512)), name='sb_map', width=1.5, height=1.5, z=1.75)
sets.picture(p, (11.6, Y0, F), 90, image=pictures.photo((-2000.0, -1100.0, 90.0), (-2330.0, -1640.0, 420.0), radius=600, lod=True),
             name='sb_mount', width=1.1, height=0.8, z=1.95)

# ---------------------------------------------------------------------------------------------------- doors
p.door('shop_narrow', (20.86, DOOR[1] + 0.03, F), 270)
p.door('steel', (SIDE[0] - 0.03, 25.45, F), 0)
p.door('steel', (5.50, BACK[0] + 0.02, F), 90)
p.door('panel', (XP[0] + 0.06, STAFF[0] - 0.03, F), 90)

# ---------------------------------------------------------------------------------------------------- the building
# The painted windows and doors of the north end of the block go.
PAINTED = ('sw_genx4', 'sw_door13', 'mp_bluemetaldoor_256', 'mp_bluemetaldoor_2')
parts = []
for q in B.parts:
    gone = [i for i in range(len(q.t)) if q.texture(i).startswith(PAINTED) and q.v[q.t[i]][:, 1].min() > 13.4 and q.v[q.t[i]][:, 0].min() > 4.9]
    parts.append(q.keep([i for i in range(len(q.t)) if i not in set(gone)]))
solid = B.collision
CUTS = [((X0, Y0, 0.06), (XP[1], Y1B, HB + 0.05)), ((XP[0], Y0, 0.06), (20.81, Y1, H + 0.05)), ((20.8, Y0, 0.06), (X1, 17.93, H + 0.05)),
        ((20.8, 21.74, 0.06), (X1, Y1, H + 0.05)),
        ((20.8, 17.93, 0.21), (22.1, 21.74, 3.47)),          # the porch with its door, above its step
        ((XP[1], 25.3, 0.06), (13.6, 25.92, H)),
        ((X1 - 0.05, 14.44, 0.75), (22.1, 17.51, 2.82)), ((X1 - 0.05, 22.16, 0.76), (22.1, 25.13, 2.88)),
        ((6.01, Y1B - 0.05, 0.48), (8.55, 26.2, 2.74)), ((9.97, Y1B - 0.05, 0.48), (12.51, 26.2, 2.74)),
        ((SIDE[0], Y1B - 0.05, F), (SIDE[1], 26.2, HEAD)), ((4.9, BACK[0] + 0.05, F), (X0 + 0.05, BACK[1] - 0.05, HEAD))]
for low, high in CUTS:
    solid = cut.collision(solid, low, high)
p.change_building(parts, solid)
# ---------------------------------------------------------------------------------------------------- shop, teleport, zone
p.remove_door('X7_11C', 273.195, -158.091)
# The occluder of the block hides the room from the street. The one of the Ammu-Nation removes the other two.
p.map_lines.append('NoOccluder=268.071, -176.512, -0.68824')
pts = p.world([(x, y, z) for x in (4.9, 22.1) for y in (13.5, 26.2) for z in (-0.5, 3.7)])
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*pts.min(0), *pts.max(0))


def node(x, y, z=F + 0.04):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, z))


turn = lambda h: (h + ANGLE) % 360      # the game counts counter-clockwise from north; in the building 0 faces +y
PAY = (16.0, 19.9)
# 1 street, 2 porch, 3 inside, 4 counter; 5-7 south aisle; 8-10 north aisle and the coffee bar.
NODES = [(23.6, 19.85), (21.5, 19.85), (20.1, 19.85), PAY, (16.2, 15.6), (17.5, 15.6), (19.6, 15.6), (15.8, 23.6), (15.9, 24.6),
         (17.9, 23.6)]
LINKS = '1-2,2-3,3-4,4-5,5-6,6-7,4-8,8-9,8-10'
SPOTS = [(7, 180), (6, 180), (5, 90), (9, 0), (10, 180)]   # cold drinks, magazines, boots, rolls and coffee, groceries
p.ini = '''[Indoor.StoreBlueberry]
Box=%s
Rotation=%.4f
Name=X7_11C
Audio=seven11
Sky=4
Windows=1

[Shop.StoreBlueberry]
Center=%s
Radius=50
PickRadius=30
Max=2
Interval=15,45
Clerk=200, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=4, %.0f
''' % (box, ANGLE % 360, node(17.0, 20.0), *local(14.5, 19.9, F + 1.0), turn(270), node(24.6, 5.0, 0.06), node(24.6, 38.0, 0.06),
       '\n'.join('Node%d=%s' % (i + 1, node(*q, 0.06 if i == 0 else F + 0.04)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(90))
# People who are inside already: (model, (x, y), height above the floor plus 1, heading in the building, animation, what they do).
CROWD = [(161, CHAIRS[0][:2], 0.35, 0, 'INT_OFFICE, OFF_Sit_Drink', 'drinks coffee at the table by the window'),
         (159, CHAIRS[1][:2], 0.35, 180, 'INT_OFFICE, OFF_Sit_Read', 'reads across from the first one'),
         (202, STOCK_CHAIRS[2][:2], 0.35, 90, 'INT_OFFICE, OFF_Sit_Bored_Loop', 'waits at the card table in the stock room'),
         (158, (11.9, 17.4), 0.0, 270, 'COP_AMBIENT, Copbrowse_loop', 'looks over the shelves of the stock room')]
p.ini += '\n[Crowd.StoreBlueberry]\nCenter=%s\nRadius=45\n' % node(15.0, 20.0) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, c[0], *local(c[1][0], c[1][1], F + 1.0 + c[2]), turn(c[3]), i + 1, c[4])
    for i, c in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- what must work
p.street = local(24.0, 19.85, 0.35)
p.opening((20.81, DOOR[0], F), (22.0, DOOR[1], HEAD), 0)
p.opening((X1, 14.44, 0.75), (22.0, 17.51, 2.82), 0)


def angled_window(a, b, inward, z0, z1):
    """An opening in the frame of a window at an angle: a and b are the ends of its pane, inward how far the room wall is behind it."""
    a, b = np.array(a), np.array(b)
    along = (b - a) / np.linalg.norm(b - a)
    out = np.array((along[1], -along[0]))
    if out[0] < 0:
        out, along = -out, -along
    rows = np.array([[out[1], -out[0], 0], [out[0], out[1], 0], [0, 0, 1]]) @ B.rows     # x along the pane, y outward
    half = np.linalg.norm(b - a) / 2
    p.openings.append({'low': (-half, -inward, z0), 'high': (half, 0.09, z1), 'axis': 1, 'rows': rows,
                       'origin': local(*(a + b) / 2, 0.0)})


angled_window((21.10, 18.63), (21.78, 18.02), 0.1, 0.73, 2.84)
angled_window((21.10, 21.04), (21.78, 21.64), 0.1, 0.76, 2.88)
p.opening((X1, 22.16, 0.76), (22.01, 25.13, 2.88), 0)
p.opening((6.01, Y1B, 0.48), (8.55, 25.59, 2.74))
p.opening((9.97, Y1B, 0.48), (12.51, 25.59, 2.74))
p.opening((SIDE[0], Y1B, F), (SIDE[1], 25.59, HEAD))
p.explain('wallwindblank_256 is still painted glass', 'it is the plain plaster of the walls of the stock room: the texture has no glass in it')
p.opening((5.0, BACK[0] + 0.05, F), (X0, BACK[1] - 0.05, HEAD), 0)
p.goals = {name: local(*q) for name, q in {
    'inside the door': (20.0, 19.85, 0.45), 'in front of the owner': (16.0, 19.9, 0.45), 'behind the counter': (14.3, 19.9, 0.45),
    'cold drinks': (19.6, 15.6, 0.45), 'magazines': (17.5, 15.4, 0.45), 'boots': (16.3, 15.4, 0.45), 'coffee bar': (15.9, 24.6, 0.45),
    'arcade': (18.9, 24.4, 0.45), 'window table': (20.7, 23.6, 0.45), 'stock room': (10.0, 20.0, 0.45),
    'card table': (8.9, 24.0, 0.45), 'outside the side door': (9.25, 27.0, 0.45), 'outside the back door': (3.8, 19.85, 0.35)}.items()}
EYES = [local(*q) for q in ((20.3, 19.85, 1.85), (16.1, 19.9, 1.85), (14.3, 21.0, 1.85), (16.0, 15.2, 1.85), (19.5, 15.4, 1.85),
                            (20.9, 17.3, 1.85), (16.0, 24.4, 1.85), (20.5, 22.4, 1.85), (18.0, 24.0, 1.85), (12.3, 24.4, 1.85),
                            (9.2, 24.3, 1.85), (7.0, 19.8, 1.85), (10.5, 16.0, 1.85), (12.0, 20.0, 1.85))]


def look(eye, target, size=(800, 500), fov=75, things=None, **kw):
    return scene.picture(things or p.things(), local(*eye), local(*target), size, fov, **kw)


def progress():
    """One picture of the room in the building, without its roof."""
    path = os.path.join(p.save(), 'progress.png')
    neighbours = [t for things in p._before().values() for t in things]        # the Ammu-Nation in the same building
    picture = look((27.0, 10.0, 15.0), (14.0, 20.5, 0.0), (1600, 900), 70, things=p.things() + neighbours,
                   cut=B.position[2] + 2.55)
    picture.save(path + '.new.png')
    os.replace(path + '.new.png', path)


def sheet():
    views = [look((31.0, 19.8, 3.0), (20.0, 19.8, 1.8), fov=65), look((23.3, 19.2, 1.7), (20.0, 20.3, 1.4), fov=80),
             look((20.2, 19.85, 1.9), (13.5, 19.9, 1.3), fov=90), look((15.9, 19.9, 1.9), (22.0, 19.9, 1.3), fov=90),
             look((20.6, 17.3, 1.9), (14.0, 14.5, 1.0), fov=80), look((14.2, 15.3, 1.9), (21.5, 16.0, 1.1), fov=80),
             look((20.6, 22.3, 1.9), (14.0, 25.5, 1.0), fov=80), look((14.2, 23.0, 1.9), (21.5, 24.3, 1.0), fov=80),
             look((12.8, 24.5, 1.9), (6.5, 18.0, 0.9), fov=85), look((6.2, 17.5, 1.9), (11.5, 25.0, 1.0), fov=85),
             look((-3.0, 24.0, 3.0), (6.0, 19.5, 1.2), fov=55), look((12.0, 36.0, 3.0), (10.0, 25.0, 1.5), fov=55),
             look((14.5, 20.0, 24.0), (14.5, 19.9, 0.0), fov=52, cut=B.position[2] + 2.55),
             look((14.5, 20.0, 24.0), (14.5, 19.9, 0.0), fov=52, cut=B.position[2] + 1.3, collision=True)]
    out = Image.new('RGB', (1600, 500 * ((len(views) + 1) // 2)))
    for i, v in enumerate(views):
        out.paste(v, (800 * (i % 2), 500 * (i // 2)))
    out.save(os.path.join(p.save(), 'views.png'))


if __name__ == '__main__':
    for thing in p.things():
        for part in thing.parts:
            for material in part.materials:
                if material['texture']:
                    txd.image(thing.archive, material['texture'])
    for problem in sets.clashes(p):
        print(problem)
    progress()
    sheet()
    if '--quick' not in sys.argv:
        problems = p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
    print(p.save(), 'zone box:', box)
