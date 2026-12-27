"""The Welcome Pump, the roadside bar and diner of Dillimore, with the furniture and surfaces of the room TSDINER.

The room of the game stays where it is: the mission with Catalina plays its cutscene CAT_1 in it. We build a copy of its parts
inside the building, at the size of the building: the horseshoe bar, the red booths between wooden screens and posts, the two
booths beside the door, the pool table and the things on the walls. Behind the dining room: a kitchen, two toilets and the way
to the back door."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import dff
import scene
import sets
import txd
from place import Place

p = Place('WelcomePump', 'sw_diner1', (682, -473), 12520)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of the building: x to the east, y to the back, the street door is at the front (y -14). The model is not turned.
F = 0.08                                   # our floor, 7 cm above the porch
XW, XE = -6.92, 6.96                       # side walls of the dining room, inside the walls of the building (-7.38, 7.42)
BX0, BX1 = -3.9, 3.94                      # the bay with the street door, which stands before the rest
Y_FRONT, YW, YB = -13.75, -11.85, 2.45     # front wall of the bay, front walls beside it, back wall of the dining room
CEIL = F + 4.05
BACK_Y0, BACK_Y1 = YB + 0.1, 12.8          # the rooms behind
LOW = F + 2.9                              # their ceiling, below the flat roofs at 3.12 and 4.12
SILL, HEAD = 0.94, 2.67                    # the windows of the building
SIDE_WINDOWS = ((-9.92, -8.05), (-5.01, -3.2), (-0.03, 1.85))
FRONT_WINDOWS = ((-3.74, -1.5), (1.54, 3.78))
GLASS_X, GLASS_Y = (-7.28, 7.32), -13.9
STREET_DOOR = (-0.615, 0.825, 2.49)        # opening: from x, to x, top
KITCHEN_DOOR, HALL_WAY = (-1.2, -0.31, F + 2.07), (2.3, 3.4, F + 2.3)
BACK_DOOR = (5.31, 6.2, 2.13)

room = {t.name: t for t in p.interior(681.5, -457, -25, 25, 1)}
ORIGINAL_FLOOR = -26.6
moved = p.put([room[n] for n in ('trukstp02', 'trukstp03', 'trukstp04', 'trukstp05', 'cuntchairs')], 180,
              (681.4, -450.7, ORIGINAL_FLOOR), (0.02, -13.8, F))
for thing in moved:
    p.room.remove(thing)                   # we only take pieces of them
FURNITURE = {t.name: t for t in moved}

# ------------------------------------------------------------------------------------------------------------- textures
for name in ('bbar_wall1', 'bbar_wall4', 'knot_wood128', 'mp_diner_wood', 'wood01'):
    p.texture(name, like=('ab_trukstpa', name))
for name in ('bbar_stuff1', 'bbar_stuff3', 'bbar_plates2', 'bbar_stuff9', 'bbar_sports1', 'bbar_signs1'):
    p.texture(name, like=('ab_trukstpe', name))
for name, archive in (('mp_gs_kitchwall', 'dr_gsnew'), ('cj_white_wall2', 'genintint711_1'), ('mp_apt1_bathfloor1', 'rybath'),
                      ('ws_plasterwall1', 'sw_diner1')):
    p.texture(name, like=(archive, name))


PANES_X, PANES_Y = ((3, 28), (36, 60), (67, 92), (100, 125)), ((15, 52), (55, 92), (95, 113))  # pixels of sw_dinewin
STICKERS = ((41, 26, 56, 45), (75, 15, 92, 34), (100, 64, 124, 79))                           # x0, y0, x1, y1


def window_picture():
    """The painted window of the building with clear panes, so that only the frames and the stickers stay painted. The dirt
    painted on the panes showed as coarse grey pixels from inside."""
    a = np.array(txd.image(B.archive, 'sw_dinewin'), float)[..., :3]
    a = np.dstack([a, np.full(a.shape[:2], 255.0)])
    clear = np.zeros(a.shape[:2], bool)
    for x0, x1 in PANES_X:
        for y0, y1 in PANES_Y:
            clear[y0:y1, x0:x1] = True
    for x0, y0, x1, y1 in STICKERS:
        clear[y0:y1, x0:x1] = False
    a[clear] = (180, 208, 214, 34)
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


p.texture('wp_dinewin', window_picture(), plain=True)


def sign_picture(text, size, back, ink, font='arialbd'):
    im = Image.new('RGB', size, back)
    d = ImageDraw.Draw(im)
    w, h = size
    d.rectangle((3, 3, w - 4, h - 4), outline=ink, width=3)
    s = int(h * 0.6)
    f = lambda: ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % font, s)
    while d.textlength(text, font=f()) > w * 0.84:
        s -= 1
    d.text((w / 2, h / 2), text, font=f(), fill=ink, anchor='mm')
    return im


for name, text in (('wp_men', 'MEN'), ('wp_women', 'WOMEN'), ('wp_rest', 'REST ROOMS'), ('wp_staff', 'KITCHEN - STAFF ONLY'),
                   ('wp_ladle', 'WHO HAS THE BIG LADLE?')):
    p.texture(name, sign_picture(text, (256, 64), (84, 36, 22), (236, 222, 180)))


# ------------------------------------------------------------------------------------------------------------- our faces
class Model:
    """Flat faces in the frame of the building, gathered for one model, with their collision."""

    def __init__(self):
        self.faces, self.solid = {}, col.Collision('new', 0)
        self.extra = []

    def face(self, points, facing, texture, uv, day=(170, 145, 132), night=(84, 66, 52), solid=False):
        points = np.asarray(points, float)
        n = sum(np.cross(points[i], points[(i + 1) % len(points)]) for i in range(len(points)))
        if np.dot(n, facing) < 0:
            points = points[::-1]
        self.faces.setdefault(texture, []).append((points, np.asarray(facing, float) / np.linalg.norm(facing), uv, day, night))
        if solid:
            self.collide(points)

    def collide(self, points, material=4):
        t = np.array([(0, k, k + 1) for k in range(1, len(points) - 1)])
        self.solid.add_faces(np.asarray(points, float), t, material)
        self.solid.add_faces(np.asarray(points, float), t[:, ::-1], material)

    def block(self, low, high):
        self.solid.boxes.append((*map(float, low), *map(float, high), 4, 0, 187, 0))

    def rect(self, axis, at, low, high, facing, texture, scale=(0.5, 0.5), span=None, fit=None, **kw):
        """A rectangle at the coordinate `at` of `axis`. low and high: on the other two axes, in their order.
        scale: repeats per metre. span: (top, bottom, v at top, v at bottom) for a texture with a fixed height.
        fit: (u0, v0, u1, v1) of the texture, which then fills the face once and reads from the side that it faces."""
        a, b = [i for i in range(3) if i != axis]
        c = np.full((4, 3), at, float)
        c[:, a] = [low[0], high[0], high[0], low[0]]
        c[:, b] = [low[1], low[1], high[1], high[1]]
        f = np.zeros(3)
        f[axis] = facing
        if fit is not None:
            def uv(pts):
                s = (pts[:, a] - low[0]) / (high[0] - low[0])
                if (axis == 1 and facing > 0) or (axis == 0 and facing < 0):
                    s = 1 - s
                t = (pts[:, b] - low[1]) / (high[1] - low[1])
                t = 1 - t
                return np.stack([fit[0] + s * (fit[2] - fit[0]), fit[1] + t * (fit[3] - fit[1])], 1)
        elif span is not None:
            top, bottom, v0, v1 = span
            uv = lambda pts: np.stack([pts[:, a] * scale[0], v0 + (top - pts[:, b]) / (top - bottom) * (v1 - v0)], 1)
        else:
            uv = lambda pts: np.stack([pts[:, a] * scale[0], -pts[:, b] * scale[1]], 1)
        self.face(c, f, texture, uv, **kw)

    def box(self, low, high, texture, solid=True, **kw):
        for axis in range(3):
            a, b = [i for i in range(3) if i != axis]
            for value, sign in ((low[axis], -1), (high[axis], 1)):
                self.rect(axis, value, (low[a], low[b]), (high[a], high[b]), sign, texture, **kw)
        if solid:
            self.block(low, high)

    def parts(self):
        out = list(self.extra)
        for texture, group in self.faces.items():
            v, t, uvs, normals, day, night = [], [], [], [], [], []
            for points, facing, uv, d, n in group:
                base = len(v)
                v += list(points)
                uvs += list(uv(points))
                normals += [facing] * len(points)
                day += [(*d, 255)] * len(points)
                night += [(*n, 255)] * len(points)
                t += [(base, base + k, base + k + 1) for k in range(1, len(points) - 1)]
            out.append(dff.Part(np.array(v), t, np.zeros(len(t), int), [dff.material(texture)], uvs, np.array(normals),
                                np.array(day, np.uint8), np.array(night, np.uint8)))
        return out

    def pick(self, thing, keep, move=(0, 0, 0), turn=0, about=(0, 0, 0), clip=None):
        """The triangles of a placed thing whose middle keep(x, y, z) accepts, moved by `move` after a turn about `about`,
        all in the frame of the building. clip: (y from, y to) before the move; what is outside is cut off.
        Their textures go into our archive."""
        R = sets.turn(turn)
        for q in thing.parts:
            v = B.local(thing.world(q.v))
            idx = [i for i in range(len(q.t)) if keep(*v[q.t[i]].mean(0))]
            if not idx:
                continue
            part = q.keep(idx)
            for m in part.materials:
                if m['texture']:
                    p.texture(m['texture'], like=(thing.archive, m['texture']))
            part.v = (B.local(thing.world(part.v)) - about) @ R + about + move
            part.normal = None if part.normal is None else part.normal @ thing.rows @ B.rows.T @ R
            part.extension = b'' if isinstance(part.extension, bytes) else part.extension
            if clip:
                ys = part.v[part.t][:, :, 1]
                if (ys.max(1) < clip[0] + move[1]).all() or (ys.min(1) > clip[1] + move[1]).all():
                    continue
                for y0, y1 in ((-99, clip[0] + move[1]), (clip[1] + move[1], 99)):
                    y = part.v[part.t][:, :, 1] if len(part.t) else np.zeros((0, 3))
                    if len(part.t) and ((y >= y0) & (y <= y1)).all():
                        continue                            # cut.part cannot return nothing
                    elif len(part.t):
                        part = cut.part(part, (-99, y0, -99), (99, y1, 99))
            if len(part.t):
                self.extra.append(part)
        return self

    def make(self, name, flags=None):
        parts = dff.merge(self.parts())
        thing = p.make([parts], (0, 0, 0), self.solid, name=name)
        if flags is not None:
            thing.flags = flags
        return thing


# ------------------------------------------------------------------------------------------------------------- the shell
shell = Model()


def wall(axis, at, span, facing, holes=(), top=CEIL, style='bar'):
    """A wall along the other horizontal axis, with holes (from, to, z from, z to). The bands of the room of the game: the
    dark foot with the orange stripe, light plywood, and dark boards above a red rail."""
    bands = {'bar': ((F, F + 0.65, 'bbar_wall1', (F + 0.65, F, 0.0, 1.0), (120, 100, 90), (52, 40, 32)),
                     (F + 0.65, F + 1.85, 'knot_wood128', (F + 1.85, F + 0.65, 0.5, 1.0), (196, 170, 150), (112, 88, 64)),
                     (F + 1.85, top, 'bbar_wall4', (top, F + 1.85, 0.0, 1.0), (180, 155, 142), (92, 72, 56))),
             'tile': ((F, F + 1.5, 'mp_gs_kitchwall', None, (118, 94, 64), (60, 44, 26)),
                      (F + 1.5, top, 'cj_white_wall2', None, (104, 84, 56), (54, 38, 22)))}[style]
    along = sorted({span[0], span[1]} | {min(max(h[i], span[0]), span[1]) for h in holes for i in (0, 1)})
    for z0, z1, texture, fixed, day, night in bands:
        up = sorted({z0, z1} | {min(max(h[i], z0), z1) for h in holes for i in (2, 3)})
        for s0, s1 in zip(along, along[1:]):
            for a, b in zip(up, up[1:]):
                if any(h[0] <= (s0 + s1) / 2 <= h[1] and h[2] <= (a + b) / 2 <= h[3] for h in holes):
                    continue
                shell.rect(axis, at, (s0, a), (s1, b), facing, texture, (0.42, 0.8) if fixed else (0.8, 0.8), fixed, day=day, night=night,
                           solid=True)


def floor(x0, y0, x1, y1, texture, z=F, scale=0.5, day=(120, 98, 86), night=(74, 58, 44)):
    shell.rect(2, z, (x0, y0), (x1, y1), 1, texture, (scale, scale), day=day, night=night, solid=True)


def ceiling(x0, y0, x1, y1, texture, z, day=(196, 165, 142), night=(104, 82, 62)):
    shell.rect(2, z, (x0, y0), (x1, y1), -1, texture, (0.5, 0.5), day=day, night=night, solid=True)


win = lambda pair: (pair[0], pair[1], SILL, HEAD)
# The bay with the street door.
wall(1, Y_FRONT, (BX0, BX1), 1, [(STREET_DOOR[0], STREET_DOOR[1], F, STREET_DOOR[2])] + [win(w) for w in FRONT_WINDOWS])
for x, facing in ((BX0, 1), (BX1, -1)):
    wall(0, x, (Y_FRONT, YW), facing)
for x0, x1 in ((XW, BX0), (BX1, XE)):
    wall(1, YW, (x0, x1), 1)
for x, facing in ((XW, 1), (XE, -1)):
    wall(0, x, (YW, YB), facing, [win(w) for w in SIDE_WINDOWS])
wall(1, YB, (XW, XE), -1, [(*KITCHEN_DOOR[:2], F, KITCHEN_DOOR[2]), (*HALL_WAY[:2], F, HALL_WAY[2])])
floor(BX0, Y_FRONT, BX1, YW, 'mp_diner_wood')
floor(XW, YW, XE, YB, 'mp_diner_wood')
ceiling(BX0, Y_FRONT, BX1, YW, 'mp_diner_wood', CEIL)
ceiling(XW, YW, XE, YB, 'mp_diner_wood', CEIL)

# The rooms behind. Kitchen: x -4..1.5. The hall from the dining room runs to the right and on to the back door. The toilets
# lie between the kitchen and that way.
KX0, KX1, HX0, CX0, CX1, HY = -4.0, 1.5, 1.6, 4.4, 6.6, 4.4
MEN, WOMEN = (4.5, 7.1), (7.2, 9.8)
TOILET_DOORS = (5.2, 8.0)                  # the hinge of each, the door goes to +y
# kitchen
wall(1, BACK_Y0, (KX0, KX1), 1, [(*KITCHEN_DOOR[:2], F, KITCHEN_DOOR[2])], LOW, 'tile')
wall(1, 9.8, (KX0, KX1), -1, top=LOW, style='tile')
wall(0, KX0, (BACK_Y0, 9.8), 1, top=LOW, style='tile')
wall(0, KX1, (BACK_Y0, 9.8), -1, top=LOW, style='tile')
floor(KX0, BACK_Y0, KX1, 9.8, 'mp_apt1_bathfloor1', scale=0.8, day=(90, 72, 50), night=(44, 32, 18))
ceiling(KX0, BACK_Y0, KX1, 9.8, 'cj_white_wall2', LOW, (96, 76, 50), (50, 36, 20))
# hall and the way to the back door
wall(1, BACK_Y0, (HX0, CX1), 1, [(*HALL_WAY[:2], F, HALL_WAY[2])], LOW)
wall(0, HX0, (BACK_Y0, HY), 1, top=LOW)
wall(1, HY, (HX0, CX0), -1, top=LOW)
wall(0, CX1, (BACK_Y0, BACK_Y1), -1, top=LOW)
wall(0, CX0, (HY, BACK_Y1), 1, [(y + 0.03, y + 0.92, F, F + 2.07) for y in TOILET_DOORS], LOW)
wall(1, BACK_Y1, (CX0, CX1), -1, [(*BACK_DOOR[:2], F - 0.03, BACK_DOOR[2])], LOW)
floor(HX0, BACK_Y0, CX1, HY, 'mp_diner_wood')
floor(CX0, HY, CX1, BACK_Y1, 'mp_diner_wood')
ceiling(HX0, BACK_Y0, CX1, HY, 'mp_diner_wood', LOW)
ceiling(CX0, HY, CX1, BACK_Y1, 'mp_diner_wood', LOW)
# toilets
for (y0, y1), hinge in zip((MEN, WOMEN), TOILET_DOORS):
    wall(1, y0, (HX0, CX0 - 0.1), 1, top=LOW, style='tile')
    wall(1, y1, (HX0, CX0 - 0.1), -1, top=LOW, style='tile')
    wall(0, HX0, (y0, y1), 1, top=LOW, style='tile')
    wall(0, CX0 - 0.1, (y0, y1), -1, [(hinge + 0.03, hinge + 0.92, F, F + 2.07)], LOW, 'tile')
    floor(HX0, y0, CX0 - 0.1, y1, 'mp_apt1_bathfloor1', scale=0.8, day=(90, 72, 50), night=(44, 32, 18))
    ceiling(HX0, y0, CX0 - 0.1, y1, 'cj_white_wall2', LOW, (96, 76, 50), (50, 36, 20))


def lining(axis, a0, a1, z0, z1, b0, b1, texture='wood01', sill=True, threshold=True):
    """The inner faces of an opening. It goes from a0 to a1 along the wall and from b0 to b1 through it."""
    other = 1 - axis
    for a, facing in ((a0, 1), (a1, -1)):
        shell.rect(other, a, (b0, z0), (b1, z1), facing, texture, (1, 0.5), solid=True)
    for z, facing in ((z0, 1), (z1, -1)):
        if (z == z0 and not threshold) or (z == z1 and not sill):
            continue
        low, high = ((a0, b0), (a1, b1)) if axis == 1 else ((b0, a0), (b1, a1))
        shell.rect(2, z, low, high, facing, texture, (1, 1), solid=True)


def casing(axis, at, facing, a0, a1, z0, z1, wide=0.09, bottom=True):
    """A dark wooden frame around an opening, on the face of the wall, as around the windows of the room of the game."""
    b0, b1 = sorted((at, at + facing * 0.03))
    pieces = [(a0 - wide, a0, z0, z1), (a1, a1 + wide, z0, z1), (a0 - wide, a1 + wide, z1, z1 + wide)]
    if bottom:
        pieces.append((a0 - wide, a1 + wide, z0 - 0.06, z0))
    for s0, s1, h0, h1 in pieces:
        low, high = [0, 0, h0], [0, 0, h1]
        low[1 - axis], high[1 - axis] = s0, s1
        low[axis], high[axis] = b0, b1
        shell.box(low, high, 'wood01', solid=False, day=(160, 130, 118), night=(84, 64, 50))


# Street door, back door and the ways inside.
lining(1, STREET_DOOR[0], STREET_DOOR[1], F, STREET_DOOR[2], -13.945, Y_FRONT)
# The outer end of the doorway, behind the frame of the street door: without it one sees past the door from a sharp angle.
lining(1, -0.643, 0.863, F, STREET_DOOR[2], -14.0, -13.945, sill=False)
lining(1, BACK_DOOR[0], BACK_DOOR[1], F - 0.03, BACK_DOOR[2], BACK_Y1, 12.9)
lining(1, BACK_DOOR[0], BACK_DOOR[1], F - 0.03, BACK_DOOR[2], 12.9, 13.0, 'ws_plasterwall1')
lining(1, KITCHEN_DOOR[0], KITCHEN_DOOR[1], F, KITCHEN_DOOR[2], YB, BACK_Y0)
lining(1, HALL_WAY[0], HALL_WAY[1], F, HALL_WAY[2], YB, BACK_Y0)
casing(1, YB, -1, *HALL_WAY[:2], F, HALL_WAY[2], bottom=False)
casing(1, YB, -1, *KITCHEN_DOOR[:2], F, KITCHEN_DOOR[2], bottom=False)
for hinge in TOILET_DOORS:
    lining(0, hinge + 0.03, hinge + 0.92, F, F + 2.07, CX0 - 0.1, CX0)
    casing(0, CX0, 1, hinge + 0.03, hinge + 0.92, F, F + 2.07, bottom=False)
# The windows: from the glass of the building to the wall of the room.
for i, (x, facing) in enumerate(((XW, 1), (XE, -1))):
    for y0, y1 in SIDE_WINDOWS:
        lining(0, y0, y1, SILL, HEAD, *sorted((GLASS_X[i], x)))
        casing(0, x, facing, y0, y1, SILL, HEAD)
for x0, x1 in FRONT_WINDOWS:
    lining(1, x0, x1, SILL, HEAD, GLASS_Y, Y_FRONT)
    casing(1, Y_FRONT, 1, x0, x1, SILL, HEAD)

# The booths stand on a low platform, between screens with a post at their end, as in the room of the game. Dark beams
# cross the ceiling from post to post.
BOOTH_Y = (-8.985, -4.105, 0.91)           # the middle of each window
HALF, AISLE = 1.545, 4.0                   # half the length of a booth, and where the platforms begin (from the middle)
for side, centres in ((1, BOOTH_Y), (-1, BOOTH_Y[:2])):
    x_in, x_out = 0.02 + side * AISLE, XE if side > 0 else XW
    x0, x1 = sorted((x_in, x_out))
    y0, y1 = centres[0] - HALF - 0.1, min(centres[-1] + HALF + 0.1, YB)
    floor(x0, y0, x1, y1, 'knot_wood128', F + 0.19, day=(140, 116, 100), night=(84, 66, 50))
    for axis, at, lo, hi, facing in ((0, x_in, (y0, F), (y1, F + 0.19), -side), (1, y0, (x0, F), (x1, F + 0.19), -1),
                                     (1, y1, (x0, F), (x1, F + 0.19), 1)):
        shell.rect(axis, at, lo, hi, facing, 'wood01', (0.5, 2), solid=True)
    ends = sorted({round(c + d, 3) for c in centres for d in (-HALF - 0.06, HALF + 0.06) if c + d < YB - 0.1})
    for y in ends:
        a, b = sorted((0.02 + side * 4.42, x_out))
        for at, facing in ((y - 0.04, -1), (y + 0.04, 1)):
            shell.rect(1, at, (a, F + 0.19), (b, F + 1.74), facing, 'bbar_wall1', (0.42, 1), (F + 1.74, F + 0.19, 0.0, 1.0),
                       day=(130, 108, 96), night=(60, 46, 36))
        shell.rect(2, F + 1.74, (a, y - 0.04), (b, y + 0.04), 1, 'wood01', (1, 1))
        shell.block((a, y - 0.04, F + 0.19), (b, y + 0.04, F + 1.74))
        post = 0.02 + side * 4.34
        shell.box((post - 0.08, y - 0.08, F + 0.19), (post + 0.08, y + 0.08, CEIL), 'wood01', day=(150, 120, 108), night=(76, 58, 46))
for y in (-10.62, -5.73, -0.6):
    shell.box((XW, y - 0.09, CEIL - 0.18), (XE, y + 0.09, CEIL), 'wood01', solid=False, day=(140, 112, 100), night=(80, 60, 48))
shell.make('ar_wpshell')

# ------------------------------------------------------------------------------------------------------------- the booths
# Six of the booths of the game, one against each window. The fourth window on the left has the pool table instead.
chairs, things = FURNITURE['cuntchairs'], FURNITURE['trukstp03']
booths = Model()
OLD = (-11.145, -8.045, -4.965)            # where the three booths of the game are after the room is put in the building
for side, count in ((1, 3), (-1, 2)):
    for i in range(count):
        move = (0, BOOTH_Y[i] - OLD[i], 0)
        keep = lambda x, y, z, side=side: side * (x - 0.02) > 3.5
        for thing in (chairs, things):
            booths.pick(thing, keep, move, clip=(OLD[i] - HALF, OLD[i] + HALF))
        for d in (-1.08, 1.08):
            x0, x1 = sorted((0.02 + side * 4.55, 0.02 + side * 6.72))
            booths.block((x0, BOOTH_Y[i] + d - 0.46, F + 0.19), (x1, BOOTH_Y[i] + d + 0.46, F + 1.35))
        x0, x1 = sorted((0.02 + side * 4.7, 0.02 + side * 6.72))
        booths.block((x0, BOOTH_Y[i] - 0.45, F + 0.19), (x1, BOOTH_Y[i] + 0.45, F + 1.0))
booths.make('ar_wpbooths')

# The two booths beside the street door, under the front windows. 17 cm closer together than in the game: the bay is narrower.
nooks = Model()
for side in (-1, 1):
    keep = lambda x, y, z, side=side: 0.8 < side * x < 4.1 and y < -12.4
    move = (-side * 0.17, 0, 0)
    nooks.pick(things, keep, move)
    nooks.pick(FURNITURE['trukstp02'], keep, move)         # their platform and the post at its end
    nooks.block((side * 1.31 - 0.11, -12.93, F), (side * 1.31 + 0.11, -12.71, CEIL))
    for x in (1.55, 3.55):
        nooks.block((side * x - 0.22, -13.72, F), (side * x + 0.22, -12.9, F + 1.25))
    nooks.block((side * 2.55 - 0.45, -13.72, F), (side * 2.55 + 0.45, -12.95, F + 0.95))
# The napkin holders of the game are open on the side that stood against a wall, so they show from both sides here.
for q in nooks.extra:
    open_ = [i for i in range(len(q.t)) if q.texture(i) == 'napkin_disp']
    if open_:
        q.t, q.mat = np.vstack([q.t, q.t[open_][:, ::-1]]), np.concatenate([q.mat, q.mat[open_]])
nooks.make('ar_wpnooks')

# ------------------------------------------------------------------------------------------------------------- the bar
# The horseshoe bar with its stools, the rack above it and the fans, all as in the game, 1.2 m further back.
counter = Model()
SHIFT = (0, 1.2, 0)
counter.pick(FURNITURE['trukstp02'], lambda x, y, z: abs(x - 0.02) < 3.0 and -10.7 < y < -2.5, SHIFT)
counter.pick(FURNITURE['trukstp03'], lambda x, y, z: abs(x - 0.02) < 3.4 and -12.4 < y < -2.5 and z > F + 0.4, SHIFT)
counter.pick(FURNITURE['trukstp04'], lambda x, y, z: True, SHIFT)      # stools, till, the rack over the bar and the fans
for x, y in ((2.05, -4.96), (2.05, -9.06), (-2.18, -9.06), (-2.19, -3.76)):     # the posts at the corners of the bar
    counter.block((x - 0.1, y - 0.1, F), (x + 0.1, y + 0.1, CEIL))
# The bar of the game has a way through on its left side, where one would look into the hollow counter. Close its two ends.
for y, facing in ((-3.72, 1), (-3.12, -1)):
    counter.rect(1, y, (-2.0, F), (-1.08, F + 1.0), facing, 'bbar_wall1', (0.42, 1), (F + 1.0, F, 0.0, 1.0), day=(120, 100, 90), night=(52, 40, 32))
counter.block((0.87, -8.2, F), (2.01, -4.9, F + 1.07))
counter.block((-2.13, -8.2, F), (-1.0, -2.05, F + 1.07))
counter.block((-2.13, -9.14, F), (2.01, -8.1, F + 1.07))
for x, ys in ((2.45, (-5.91, -7.28, -8.76)), (-2.45, (-4.41, -5.81, -7.21, -8.75))):
    for y in ys:
        counter.block((x - 0.2, y - 0.2, F), (x + 0.2, y + 0.2, F + 0.72))
counter.make('ar_wpbar')

# ------------------------------------------------------------------------------------------------------------- pool
# The table and its lamp, turned along the wall, in the back left corner where the fourth booth would be.
table = FURNITURE['trukstp05']
all_v = np.vstack([B.local(table.world(q.v))[q.t].mean(1) for q in table.parts])
TROPHY = 0.02 - 6.0                        # further than this from the middle stands the figure in the corner
is_table = all_v[:, 0] > TROPHY
centre = (all_v[is_table].min(0) + all_v[is_table].max(0)) / 2
POOL = np.array((-5.05, 0.05, 0.0))
pool = Model()
pool.pick(table, lambda x, y, z: x > TROPHY, (POOL[0] - centre[0], POOL[1] - centre[1], 0), 90, (centre[0], centre[1], 0))
corner = all_v[~is_table]
if len(corner):
    c = (corner.min(0) + corner.max(0)) / 2
    pool.pick(table, lambda x, y, z: x <= TROPHY, (XW + 0.25 - c[0], 2.1 - c[1], 0))
    pool.block((XW + 0.05, 1.9, F), (XW + 0.45, 2.3, F + 1.6))
pool.block((POOL[0] - 0.8, POOL[1] - 1.32, F), (POOL[0] + 0.8, POOL[1] + 1.32, F + 0.98))
pool.make('ar_wppool')

# ------------------------------------------------------------------------------------------------------------- walls
# The things that hang in the room of the game, cut from its pictures: (texture, part of it, wall axis, at, facing,
# middle along the wall, middle height, width, height).
DECOR = Model()


def hang(texture, cell, axis, at, facing, along, z, width, height):
    DECOR.rect(axis, at + facing * 0.015, (along - width / 2, z - height / 2), (along + width / 2, z + height / 2), facing, texture,
               fit=cell, day=(205, 190, 180), night=(120, 100, 82))


# right wall: licence plates, the Mambas, a beer flag
for i, (cell, dy, dz) in enumerate((((0, 0, .5, .25), -0.3, 0.16), ((.5, 0, 1, .25), 0.3, 0.2), ((0, .25, .5, .5), -0.32, -0.16),
                                    ((.5, .25, 1, .5), 0.29, -0.13), ((0, .5, .5, .75), 0.0, -0.46))):
    hang('bbar_plates2', cell, 0, XE, -1, -6.55 + dy, F + 2.45 + dz, 0.52, 0.27)
hang('bbar_sports1', (.5, 0, 1, .5), 0, XE, -1, -1.62, F + 2.45, 0.85, 0.85)
hang('bbar_stuff3', (.5, 0, 1, .5), 0, XE, -1, -10.9, F + 2.35, 0.7, 0.8)
# left wall: a band poster, beer signs over the pool table, the flag
hang('bbar_stuff9', (.5, 0, .75, 1), 0, XW, 1, -6.55, F + 2.45, 0.42, 1.25)
hang('bbar_stuff1', (.5, .5, 1, 1), 0, XW, 1, -1.62, F + 2.4, 0.75, 0.75)
hang('bbar_stuff9', (.75, 0, 1, .5), 0, XW, 1, -10.9, F + 2.45, 0.6, 0.75)
# back wall: the flag over the kitchen door as in the game, the pennant of the Mambas, beer, the joke of the kitchen
hang('bbar_stuff9', (.75, .5, 1, 1), 1, YB, -1, -0.75, F + 3.0, 0.85, 1.05)
hang('bbar_sports1', (0, .5, .75, 1), 1, YB, -1, 1.0, F + 2.6, 1.2, 0.55)
hang('bbar_signs1', (.26, .27, .49, .73), 1, YB, -1, 1.0, F + 1.62, 0.34, 0.66)
hang('bbar_stuff1', (0, .25, .75, .5), 1, YB, -1, -3.2, F + 2.55, 1.35, 0.45)
hang('bbar_stuff1', (0, .5, .5, 1), 1, YB, -1, -4.9, F + 2.45, 0.7, 0.7)
hang('bbar_stuff3', (0, 0, .5, .5), 1, YB, -1, 5.3, F + 2.55, 0.7, 0.7)
# front walls beside the door
hang('bbar_signs1', (.75, .75, 1, 1), 1, Y_FRONT, 1, 1.18, F + 1.65, 0.34, 0.4)
hang('bbar_stuff1', (.75, .25, 1, .5), 1, YW, 1, -5.4, F + 2.5, 0.5, 0.5)
hang('bbar_sports1', (0, 0, .5, .5), 1, YW, 1, 5.4, F + 2.45, 0.75, 0.75)
# signs of the rooms behind
hang('wp_rest', (0, 0, 1, 1), 1, YB, -1, 2.85, F + 2.56, 0.9, 0.23)
hang('wp_staff', (0, 0, 1, 1), 1, YB, -1, -0.75, F + 2.3, 1.0, 0.25)
hang('wp_men', (0, 0, 1, 1), 0, CX0, 1, TOILET_DOORS[0] + 0.475, F + 2.32, 0.6, 0.16)
hang('wp_women', (0, 0, 1, 1), 0, CX0, 1, TOILET_DOORS[1] + 0.475, F + 2.32, 0.6, 0.16)
# the back corridor: beer signs and licence plates along both of its walls
for y, texture, cell, width, height in ((5.3, 'bbar_stuff1', (.5, .5, 1, 1), 0.7, 0.7), (7.1, 'bbar_sports1', (0, 0, .5, .5), 0.75, 0.75),
                                        (9.3, 'bbar_stuff3', (.5, 0, 1, .5), 0.65, 0.75), (11.3, 'bbar_signs1', (.26, .27, .49, .73), 0.34, 0.66)):
    hang(texture, cell, 0, CX1, -1, y, F + 1.65, width, height)
for y, cell in ((7.05, (0, 0, .5, .25)), (9.9, (.5, .25, 1, .5)), (11.6, (0, .5, .5, .75))):
    hang('bbar_plates2', cell, 0, CX0, 1, y, F + 1.6, 0.52, 0.27)
# The windows of the game have white curtains. Ours are real windows, so only a short pleated curtain hangs above each one.
for axis, at, facing, spans in ((0, XW, 1, SIDE_WINDOWS), (0, XE, -1, SIDE_WINDOWS), (1, Y_FRONT, 1, FRONT_WINDOWS)):
    for s0, s1 in spans:
        edges = np.linspace(s0 - 0.1, s1 + 0.1, int((s1 - s0 + 0.2) / 0.11) + 1)
        for i, (a, b) in enumerate(zip(edges[:-1], edges[1:])):
            shade, low = (232, 228, 214) if i % 2 else (196, 192, 178), HEAD - (0.27 if i % 2 else 0.23)
            for side in (facing, -facing) if axis == 1 else (facing,):    # the street sees the backs at the front windows
                DECOR.rect(axis, at + facing * 0.06, (a, low), (b, HEAD + 0.07), side, 'cj_white_wall2', day=shade,
                           night=tuple(c // 2 for c in shade))
decor = DECOR.make('ar_wpdecor', 4)

# ------------------------------------------------------------------------------------------------------------- kitchen and toilets
UNITS = ('fridge', 'sink', 'unit', 'cooker')
sets.kitchen(p, (-1.25, 9.8, F), 270, units=UNITS, splash=None, things=3)
# The hood over the cooker, the last unit of the row: a steel canopy that narrows to a duct into the ceiling.
widths = [sets.KITCHENS['steel'][u][1] for u in UNITS]
hood = sets.Set(p, 'hood', (-1.25 + sum(widths) / 2 - widths[-1] / 2, 9.8, F), 270, 0)
low, high = ((-0.58, -0.74, 1.72), (0.58, -0.74, 1.72), (0.58, 0, 1.72), (-0.58, 0, 1.72)), ((-0.2, -0.36, 2.2), (0.2, -0.36, 2.2), (0.2, 0, 2.2), (-0.2, 0, 2.2))
steel = dict(texture=sets.STEEL, colour=(150, 138, 118))
for i, out in enumerate(((0, -1, 0.6), (1, 0, 0.6), (-1, 0, 0.6))):
    a, b = ((0, 1), (1, 2), (3, 0))[i]
    hood.mesh.face([low[a], low[b], high[b], high[a]], out, **steel)
hood.mesh.face(low, (0, 0, -1), sets.STEEL, (70, 64, 56))
hood.mesh.box((-0.6, -0.76, 1.66), (0.6, 0, 1.72), skip='Z', **steel)
hood.mesh.box((-0.2, -0.36, 2.2), (0.2, 0, LOW - F), skip='zZY', **steel)
hood.mesh.make()
# The steel work table. The cook stands at y = 0 of the set, where the two shelves are open, and the top has the bread.
table = sets.Set(p, 'work table', (-1.0, 6.0, F), 90, 0)
work, steel = table.mesh, dict(texture=sets.STEEL, colour=(165, 150, 128))
work.box((-1.1, -0.62, 0.06), (1.1, -0.34, 0.87), **steel)
work.box((-1.07, -0.57, 0), (1.07, -0.34, 0.06), colour=(60, 60, 62), texture=sets.STEEL)
for x in (-1.1, 1.05):
    work.box((x, -0.34, 0), (x + 0.05, -0.02, 0.87), **steel)
for z in (0.06, 0.40):
    work.box((-1.05, -0.34, z), (1.05, -0.03, z + 0.03), **steel)
work.box((-1.15, -0.69, 0.87), (1.15, 0.03, 0.92), sets.STEEL, (160, 150, 135))
work.solid((-1.15, -0.69, 0), (1.15, 0.03, 0.92))
for x, z in ((-0.75, 0.09), (-0.4, 0.09), (0.55, 0.43)):  # stacks of folded cloths
    for k in range(3):
        work.box((x, -0.29, z + 0.035 * k), (x + 0.24, -0.08, z + 0.035 * k + 0.028), sets.WHITE, (238, 234, 222), skip='z')


def loaf(x, y, z, crust):
    """A loaf of bread along x, with a rounded crust and rounded ends."""
    profile = ((-0.062, 0), (-0.07, 0.045), (-0.042, 0.085), (0, 0.098), (0.042, 0.085), (0.07, 0.045), (0.062, 0))
    rings = [[(x + dx, y + dy * size, z + dz * size) for dy, dz in profile] for dx, size in ((-0.14, 0.72), (-0.11, 1), (0.11, 1), (0.14, 0.72))]
    for low, high in zip(rings, rings[1:]):
        for k in range(len(profile) - 1):
            work.face([low[k], low[k + 1], high[k + 1], high[k]], (0, profile[k][0] + profile[k + 1][0], 0.07), sets.WHITE, crust)
    work.face(rings[0], (-1, 0, 0), sets.WHITE, (232, 196, 132))
    work.face(rings[-1], (1, 0, 0), sets.WHITE, (232, 196, 132))


work.box((-0.55, -0.47, 0.92), (0.35, -0.13, 0.94), 'wood01', skip='z')  # the bread board
loaf(-0.35, -0.3, 0.94, (186, 122, 58))
loaf(-0.02, -0.29, 0.94, (150, 94, 48))
loaf(0.6, -0.33, 0.92, (200, 140, 70))
work.make()
sets.shelves(p, (KX0, 5.6, F), 0, units=3, goods=('tins', 'jars', 'sauces'), seed=3)
sets.bathroom(p, (HX0, (MEN[0] + MEN[1]) / 2, F), 0, width=2.5, tiles=None, seed=1)
sets.bathroom(p, (HX0, (WOMEN[0] + WOMEN[1]) / 2, F), 0, width=2.5, tiles=None, towel=(150, 90, 100), seed=2)
# The drinks on the horseshoe bar: bottles along its closed end, three beer taps and glasses on its two arms.
bar = sets.Set(p, 'drinks on the bar', (0, 0, 0), 270, 5)  # turned like this, a set has the coordinates of the building
top = F + 1.04
for x0, x1 in ((-1.39, -1.03), (0.93, 1.29)):
    sets._bottles(bar, x0, x1, -8.75, top, 0.3)
for k in range(3):
    y = -6.2 + 0.16 * k
    bar.mesh.rod((-1.45, y, top), (-1.45, y, top + 0.26), 0.035, 'chrome_tube4')
    bar.mesh.rod((-1.45, y, top + 0.26), (-1.45, y, top + 0.4), 0.022, sets.STEEL, ((170, 40, 35), (225, 190, 70), (40, 90, 50))[k])
for x, y in ((-1.4, -4.1), (-1.25, -4.3), (-1.5, -5.4), (-1.3, -7.3), (1.3, -5.6), (1.45, -7.0), (1.3, -7.2)):
    bar.mesh.rod((x, y, top), (x, y, top + 0.14), 0.036, sets.STEEL, (222, 168, 60), sides=6)
    bar.mesh.rod((x, y, top + 0.14), (x, y, top + 0.165), 0.038, sets.WHITE, (245, 240, 225), sides=6)
bar.mesh.make()
# The rest of the kitchen: the freezer and the empties by the door, the beer kegs, the washing up on the east wall, and the
# corner where the orders and the bills are done.
back = sets.Set(p, 'back kitchen', (0, 0, F), 270, 0)  # the coordinates of the building, with z over the floor
k = back.mesh
steel, dim = dict(texture=sets.STEEL, colour=(165, 150, 128)), dict(texture=sets.STEEL, colour=(96, 88, 76))
enamel, timber = (168, 152, 122), dict(texture='wood01', colour=(150, 118, 84))
# the chest freezer, with the seam of its lid and a handle
k.box((-3.98, 2.72, 0.05), (-3.30, 4.00, 0.84), sets.WHITE, enamel, skip='xz')
k.box((-3.98, 2.70, 0.86), (-3.28, 4.02, 0.94), sets.WHITE, (180, 164, 134), skip='x')
k.box((-3.28, 3.20, 0.87), (-3.25, 3.52, 0.91), **dim)
k.solid((-3.98, 2.70, 0), (-3.28, 4.02, 0.94))
# crates of empty bottles for the brewery, along the south wall
for x, z in ((-2.75, 0.0), (-2.75, 0.30), (-2.20, 0.0)):
    k.box((x, 2.60, z), (x + 0.46, 2.94, z + 0.28), **timber)
    k.face([(x + 0.04, 2.64, z + 0.282), (x + 0.42, 2.64, z + 0.282), (x + 0.42, 2.90, z + 0.282), (x + 0.04, 2.90, z + 0.282)], (0, 0, 1),
           sets.STEEL, (70, 56, 34))
k.solid((-2.75, 2.60, 0), (-1.74, 2.94, 0.63))
# beer kegs, and the gas bottle for the taps
for x, y, z in ((-3.74, 7.45, 0.0), (-3.74, 7.93, 0.0), (-3.74, 8.41, 0.0), (-3.74, 7.69, 0.56)):
    k.rod((x, y, z), (x, y, z + 0.56), 0.22, sets.STEEL, (140, 132, 118), sides=8)
    k.rod((x, y, z + 0.40), (x, y, z + 0.44), 0.235, sets.STEEL, (90, 84, 74), sides=8, caps=False)
k.solid((-3.98, 7.22, 0), (-3.50, 8.64, 1.12))
k.rod((-3.82, 8.80, 0), (-3.82, 8.80, 0.85), 0.11, sets.STEEL, (80, 104, 70), sides=8)
k.solid((-3.95, 8.68, 0), (-3.70, 8.92, 0.85))
# the washing up: a steel table with a deep basin, the tap, and plates that wait
x0, y0, y1 = 0.88, 6.90, 8.70
k.box((x0, y0, 0.84), (1.50, y1, 0.90), **steel)
for y in (y0 + 0.02, y1 - 0.07):
    k.box((x0 + 0.02, y, 0), (x0 + 0.07, y + 0.05, 0.84), skip='zZ', **dim)
k.box((x0 + 0.05, y0 + 0.05, 0.30), (1.50, y1 - 0.05, 0.33), skip='X', **steel)
for a, b, normal in (((x0 + 0.07, 7.75), (x0 + 0.07, 8.55), (-1, 0, 0)), ((1.40, 7.75), (1.40, 8.55), (1, 0, 0)),
                     ((x0 + 0.07, 7.75), (1.40, 7.75), (0, -1, 0)), ((x0 + 0.07, 8.55), (1.40, 8.55), (0, 1, 0))):
    k.face([(*a, 0.90), (*b, 0.90), (*b, 0.98), (*a, 0.98)], normal, **steel)
    k.face([(*a, 0.90), (*b, 0.90), (*b, 0.98), (*a, 0.98)], [-v for v in normal], **dim)
k.face([(x0 + 0.07, 7.75, 0.945), (1.40, 7.75, 0.945), (1.40, 8.55, 0.945), (x0 + 0.07, 8.55, 0.945)], (0, 0, 1), sets.STEEL, (108, 118, 106))
k.rod((1.47, 8.15, 0.90), (1.47, 8.15, 1.22), 0.022, **steel, sides=5)
k.rod((1.47, 8.15, 1.21), (1.22, 8.15, 1.18), 0.022, **steel, sides=5)
for y, high in ((7.12, 0.13), (7.42, 0.07)):
    k.rod((1.18, y, 0.90), (1.18, y, 0.90 + high), 0.13, sets.WHITE, (176, 164, 138), sides=8)
for y in (7.45, 8.05):                                     # a steel shelf with pots over the plates
    k.box((1.20, y - 0.04, 1.55), (1.50, y - 0.01, 1.58), **dim)
k.box((1.20, 7.00, 1.58), (1.50, 8.60, 1.61), skip='X', **steel)
for y, r, h in ((7.25, 0.12, 0.20), (7.60, 0.10, 0.15), (8.30, 0.13, 0.24)):
    k.rod((1.35, y, 1.61), (1.35, y, 1.61 + h), r, sets.STEEL, (120, 112, 98), sides=8)
k.solid((x0, y0, 0), (1.50, y1, 0.98))
# a waste bin, and the mop in its bucket
k.rod((1.20, 4.75, 0), (1.20, 4.75, 0.78), 0.24, sets.STEEL, (92, 96, 88), sides=6, end_radius=0.27)
k.solid((0.93, 4.48, 0), (1.47, 5.02, 0.78))
k.rod((1.25, 5.45, 0), (1.25, 5.45, 0.28), 0.15, sets.STEEL, (170, 140, 50), sides=6, end_radius=0.19)
k.rod((1.25, 5.45, 0.28), (1.48, 5.45, 1.42), 0.018, 'wood01', (170, 140, 100), sides=5)
k.solid((1.06, 5.26, 0), (1.50, 5.64, 0.30))
# the desk with the order book, its chair, the spike with the bills, and a card about the ladle
k.box((0.82, 2.62, 0.72), (1.50, 3.72, 0.76), skip='X', **timber)
for y in (2.64, 3.66):
    k.box((0.86, y, 0), (1.50, y + 0.04, 0.72), skip='zZX', **timber)
k.solid((0.82, 2.62, 0), (1.50, 3.72, 0.76))
k.box((0.95, 3.00, 0.76), (1.22, 3.36, 0.79), sets.WHITE, (178, 170, 148), skip='z')
k.box((1.20, 2.74, 0.76), (1.40, 2.92, 0.86), skip='z', **dim)                                  # the cash tin
k.rod((1.30, 3.56, 0.76), (1.30, 3.56, 0.92), 0.008, **steel, sides=4)
k.box((1.24, 3.50, 0.77), (1.36, 3.62, 0.80), sets.WHITE, (170, 150, 110), skip='z')
k.box((0.18, 2.95, 0.43), (0.62, 3.39, 0.47), **timber)
for y in (2.97, 3.34):
    k.box((0.21, y, 0), (0.59, y + 0.03, 0.43), skip='zZ', **timber)
    k.box((0.18, y, 0.47), (0.22, y + 0.03, 0.70), skip='zZ', **timber)
k.box((0.18, 2.95, 0.68), (0.22, 3.39, 0.92), **timber)
k.solid((0.18, 2.95, 0), (0.62, 3.39, 0.47))
k.face([(1.495, 3.62, 1.40), (1.495, 2.72, 1.40), (1.495, 2.72, 1.63), (1.495, 3.62, 1.63)], (-1, 0, 0), 'wp_ladle', (170, 148, 112), fit=True)
k.make()
sets.ceiling_lamps(p, (-1.25, 6.2, F), 90, ceiling=LOW - F, rows=2, columns=1, spacing=(3.0, 3.0))
sets.ceiling_lamps(p, (5.5, 8.2, F), 90, ceiling=LOW - F, rows=3, columns=1, spacing=(3.2, 3.2))
for y in ((MEN[0] + MEN[1]) / 2, (WOMEN[0] + WOMEN[1]) / 2):
    sets.ceiling_lamps(p, (3.0, y, F), 0, ceiling=LOW - F, columns=1)

# The kitchen and the toilets have the dim, yellowed light of an old roadside kitchen. The things of the game and of the sets
# come white, so we tint them: the things of the game go into one model of our own, which also saves draw calls.
DAY_TINT, NIGHT_TINT = (0.62, 0.50, 0.34), (0.46, 0.34, 0.20)
LAMP_GLASS = 'gun_ceiling3'


def tint(part):
    if any(m['texture'] == LAMP_GLASS for m in part.materials) and len(part.materials) == 1:
        return
    lit = np.full((len(part.v), 4), 255, np.uint8)
    lamp = {i for face, m in zip(part.t, part.mat) if part.materials[m]['texture'] == LAMP_GLASS for i in face}
    rest = np.array([i for i in range(len(part.v)) if i not in lamp], int)
    for name, factor in (('day', DAY_TINT), ('night', NIGHT_TINT)):
        colours = getattr(part, name)
        colours = lit.copy() if colours is None else colours.copy()
        colours[rest, :3] = (colours[rest, :3] * factor).astype(np.uint8)
        setattr(part, name, colours)


def behind(thing):
    return thing not in p.doors and thing.parts and all(B.local(thing.world(q.v))[:, 1].min() > YB for q in thing.parts)


for thing in [t for t in p.new if behind(t)]:
    for part in thing.parts:
        tint(part)
# One model per room.
backs = {'ar_wpkitchen': Model(), 'ar_wpmens': Model(), 'ar_wpwomens': Model()}
for thing in [t for t in p.room if t not in p.new and behind(t)]:
    x, y, _ = B.local(thing.position)
    back = backs['ar_wpkitchen' if x < HX0 - 0.05 else 'ar_wpmens' if y < MEN[1] else 'ar_wpwomens']
    back.pick(thing, lambda x, y, z: True)
    if len(thing.solid()):                              # what people bumped into stays solid
        points = B.local(np.vstack([thing.world(q.v) for q in thing.parts]))
        back.block(points.min(0), points.max(0))
    p.room.remove(thing)
for name, back in backs.items():
    if back.extra:
        for part in back.extra:
            tint(part)
        back.make(name)

# ------------------------------------------------------------------------------------------------------------- the building
parts, panes = [], []
ROOM_BOXES = (((BX0, Y_FRONT, F - 0.04), (BX1, YW, CEIL + 0.05)), ((XW, YW, F - 0.04), (XE, BACK_Y0, CEIL + 0.05)),
              ((KX0, BACK_Y0, F - 0.04), (CX1, BACK_Y1, LOW + 0.05)))
PASSAGES = (((STREET_DOOR[0], -14.05, F - 0.04), (STREET_DOOR[1], Y_FRONT + 0.02, STREET_DOOR[2])),
            ((BACK_DOOR[0], BACK_Y1 - 0.02, F - 0.03), (BACK_DOOR[1], 13.1, BACK_DOOR[2])))
for q in B.parts:
    glass = [i for i in range(len(q.t)) if q.texture(i) == 'sw_dinewin']
    if glass:
        panes.append(q.keep(glass))
    # The painted windows become real ones, and the dark recess behind the street door and the painted back door go.
    q = q.keep([i for i in range(len(q.t)) if q.texture(i) not in ('sw_dinewin', 'black256', 'comptdoor4')])
    for low, high in ROOM_BOXES + PASSAGES:
        if len(q.t):
            q = cut.part(q, low, high)
    parts.append(q)
# The wall below the back door, where the painted door reached down to the ground.
grey = next(q for q in B.parts if 'ws_plasterwall1' in [m['texture'] for m in q.materials])
sample = next(i for i in range(len(grey.t)) if grey.texture(i) == 'ws_plasterwall1')
light_day, light_night = grey.day[grey.t[sample][0]], grey.night[grey.t[sample][0]]


def outside_face(points, uv, texture='ws_plasterwall1'):
    return dff.Part(np.array(points, float), [(0, 1, 2), (0, 2, 3)], [0, 0], [next(m for m in grey.materials if m['texture'] == texture)], uv,
                    np.tile((0, 1.0, 0), (4, 1)), np.tile(light_day, (4, 1)), np.tile(light_night, (4, 1)))


low_z = -0.19
parts.append(outside_face([(6.23, 12.9, low_z), (5.28, 12.9, low_z), (5.28, 12.9, F - 0.02), (6.23, 12.9, F - 0.02)],
                          [(0, 0.1), (0.3, 0.1), (0.3, 0), (0, 0)]))
# A doorstep behind the back door.
x0, x1, y0, y1, top = 5.2, 6.31, 12.9, 13.35, -0.05
for quad in (((x0, y0, top), (x1, y0, top), (x1, y1, top), (x0, y1, top)), ((x1, y1, low_z), (x0, y1, low_z), (x0, y1, top), (x1, y1, top)),
             ((x0, y1, low_z), (x0, y0, low_z), (x0, y0, top), (x0, y1, top)), ((x1, y0, low_z), (x1, y1, low_z), (x1, y1, top), (x1, y0, top))):
    q = outside_face(quad, [(0, 0), (0.4, 0), (0.4, 0.2), (0, 0.2)])
    n = np.cross(q.v[1] - q.v[0], q.v[2] - q.v[0])
    q.normal = np.tile(n / np.linalg.norm(n), (4, 1))
    parts.append(q)

solid = B.collision
for low, high in ROOM_BOXES + PASSAGES:
    solid = cut.collision(solid, (low[0], low[1], max(low[2], 0.04)), high)
material = 4
step = np.array([(x0, y0, top), (x1, y0, top), (x1, y1, top), (x0, y1, top)], float)
solid.add_faces(step, np.array([(0, 1, 2), (0, 2, 3)]), material)
# The panes are solid.
for axis, at, spans in ((0, GLASS_X[0], SIDE_WINDOWS), (0, GLASS_X[1], SIDE_WINDOWS), (1, GLASS_Y, FRONT_WINDOWS)):
    for s0, s1 in spans:
        c = np.zeros((4, 3))
        c[:, axis] = at
        c[:, 1 - axis] = [s0, s1, s1, s0]
        c[:, 2] = [SILL, SILL, HEAD, HEAD]
        solid.add_faces(c, np.array([(0, 1, 2), (0, 2, 3)]), material)
        solid.add_faces(c, np.array([(0, 2, 1), (0, 3, 2)]), material)
p.change_building(parts, solid)

for q in panes:
    q.materials = [dict(m, texture='wp_dinewin') for m in q.materials]
    q.extension = b''       # the lights of the building stay on the building only
glass = p.make(panes, (0, 0, 0), name='ar_wpglass', rows=B.rows)
glass.position = B.position
glass.flags = 0x200004

# ------------------------------------------------------------------------------------------------------------- doors
p.swap_door('gen_doorext01')               # the screen door to the street becomes a clear one
p.door('panel', (KITCHEN_DOOR[0] - 0.03, YB + 0.05, F), 0)      # wood, as the door behind the bar of the game
for hinge in TOILET_DOORS:
    p.door('panel', (CX0 - 0.05, hinge, F), 90)
p.door('push', (BACK_DOOR[0] - 0.03, 12.92, F - 0.02), 0)

# ------------------------------------------------------------------------------------------------------------- the game
# The teleport goes. The room of the game stays: the mission with Catalina plays there, and no script of it uses the teleport.
p.remove_door('TSDINER', 681.579, -473.419)
p.date_door('TSDINER')                     # a date still takes the girlfriend into the room of the game
low, high = p.box()
box = '%.2f,%.2f,%.1f, %.2f,%.2f,%.1f' % (*(local(XW - 0.1, Y_FRONT - 0.1, 0)[:2]), low[2] - 0.5, *(local(XE + 0.1, BACK_Y1 + 0.1, 0)[:2]), high[2] + 0.5)
p.ini = '''[Indoor.WelcomePump]
Box=%s
Name=TSDINER
Audio=tsdiner
Sky=4
Windows=1
''' % box


def heading(dx, dy):
    return round(math.degrees(math.atan2(-dx, dy))) % 360


# The people, there before CJ can see them. Model, point (x, y, height of the feet over the floor), way they look, animation.
# The loops of FOOD have the body 0.35 m lower than the ped.
PEOPLE = [
    (214, (0.0, -6.6, 0.0), (0, -1), 'BAR, BARman_idle'),                 # the waitress inside the horseshoe
    (161, (-2.92, -6.5, 0.0), (1, 0), 'BAR, dnk_stndM_loop'),            # a driver with his drink at the bar
    (159, (5.3, -5.15, 0.54), (0, 1), 'FOOD, FF_Sit_Eat1'),              # eating, middle booth on the right
    (133, (-5.3, -10.1, 0.54), (0, 1), 'FOOD, FF_Sit_Look'),             # front booth on the left
    (157, (-3.85, -0.35, 0.0), (-1, 0), 'POOL, POOL_ChalkCue'),          # at the pool table
    (168, (-0.3, 8.7, 0.0), (0, 1), 'INT_SHOP, shop_loop'),              # the cook
]


def ped_lines():
    out = ['[Crowd.WelcomePump]', 'Center=%.2f,%.2f,%.2f' % tuple(local(0, -4, 1.1))]
    for i, (model, (x, y, z), look, anim) in enumerate(PEOPLE):
        out += ['Ped%d=%d, %.2f,%.2f,%.2f, %d' % (i + 1, model, *local(x, y, F + z), heading(*look)), 'Ped%dAnim=%s' % (i + 1, anim)]
    return '\n'.join(out) + '\n'


p.ini += '\n' + ped_lines()

# ------------------------------------------------------------------------------------------------------------- what must work
p.explain('floor and the ceiling both have the texture mp_diner_wood', 'the room of the game has the same plywood on both')
p.explain('sw_wind09 is still painted glass', 'it is the window of a store room of the building that our rooms do not reach')
p.street = local(0.1, -15.2, 0.6)
p.opening((-0.622, -14.0, F), (0.861, Y_FRONT, STREET_DOOR[2]))
p.opening((BACK_DOOR[0], BACK_Y1, F - 0.03), (BACK_DOOR[1], 13.0, BACK_DOOR[2]))
for x0, x1 in FRONT_WINDOWS:
    p.opening((x0, -14.0, SILL), (x1, Y_FRONT, HEAD))
for y0, y1 in SIDE_WINDOWS:
    p.opening((-7.38, y0, SILL), (XW, y1, HEAD), axis=0)
    p.opening((XE, y0, SILL), (7.42, y1, HEAD), axis=0)
p.goals = {'inside the street door': local(0.1, -12.6, 0.6), 'left aisle': local(-3.4, -7.0, 0.6), 'right aisle': local(3.4, -7.0, 0.6),
           'inside the bar': local(0.0, -5.0, 0.6), 'at the pool table': local(-3.5, 0.5, 0.6), 'kitchen': local(-1.0, 7.0, 0.6),
           'mens room': local(3.4, 6.4, 0.6), 'womens room': local(3.4, 9.2, 0.6), 'back door': local(5.7, 12.2, 0.6),
           'behind the back door': local(5.7, 14.5, 0.6)}
EYES = [local(*q, F + 1.7) for q in ((0.1, -12.6), (-3.4, -7.0), (3.4, -7.0), (-3.3, 1.6), (3.3, 1.2), (0.0, -5.0), (-0.8, 6.0),
                                     (5.5, 11.5), (2.9, 3.5), (3.6, 6.3), (-2.6, -12.4), (2.6, -12.4))]


def look(eye, target, size=(800, 500), fov=75, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def progress():
    path = os.path.join(p.save(), 'progress.png')
    look((3.2, -12.6, 2.6), (-1.5, -3.0, 1.0), (1600, 900), 85).save(path + '.new.png')
    os.replace(path + '.new.png', path)


if __name__ == '__main__':
    print(p.save(), 'box:', box)
    if 'views' not in sys.argv:
        progress()
        if 'progress' in sys.argv:
            sys.exit()
        problems = p.check(EYES) + sets.clashes(p)
        print('\n'.join(problems) or 'every check passed')
        sys.exit()
    views = [
        look((0, -25, 3.5), (0, -13, 2.5), fov=60), look((-15, -18, 5), (-3, -5, 2), fov=60),
        look((0.1, -13.2, 1.9), (0.0, -5.0, 1.2), fov=90), look((3.3, -11.3, 2.2), (4.6, -2.0, 0.9)),
        look((-3.3, -11.3, 2.2), (-4.8, -2.0, 0.9)), look((-1.0, 1.9, 2.4), (-5.0, -1.5, 0.9), fov=85),
        look((3.5, 1.9, 2.3), (-1.0, -6.0, 1.0), fov=85), look((0.0, -1.5, 2.2), (0.3, 2.4, 1.8), fov=100),
        look((0.3, -10.8, 2.0), (-2.6, -13.7, 1.1), fov=80), look((-0.3, -10.8, 2.0), (2.6, -13.7, 1.1), fov=80),
        look((1.3, 3.3, 2.0), (-3.0, 9.5, 1.0), fov=90), look((5.4, 3.0, 1.9), (5.6, 12.8, 1.0), fov=70),
        look((4.0, 4.7, 2.2), (1.6, 6.4, 0.8), fov=90), look((4.0, 9.6, 2.2), (1.6, 7.9, 0.8), fov=90),
        look((0, -1.2, 34), (0, -1.1, 0), fov=50, cut=B.position[2] + 2.3), look((0, -1.2, 34), (0, -1.1, 0), fov=50, cut=B.position[2] + 1.2, collision=True),
        look((12, -8, 2.0), (7.2, -5.0, 1.6), fov=70), look((-12, -2, 2.0), (-7.2, -3.0, 1.6), fov=70),
        look((9, 19, 3), (4, 12.9, 1.2), fov=60), look((2.8, -16.8, 1.9), (-0.2, -13.6, 1.4), fov=65),
    ]
    sheet = Image.new('RGB', (1600, 500 * ((len(views) + 1) // 2)))
    for i, view in enumerate(views):
        sheet.paste(view, (800 * (i % 2), 500 * (i // 2)))
    sheet.save(os.path.join(p.save(), 'views.png'))
    for name, view in (('back_above', look((-1.25, 6.1, 14.0), (-1.25, 6.11, 0), (1600, 1000), 40, cut=B.position[2] + 2.3)),
                       ('back_east', look((-3.3, 3.2, 2.1), (1.2, 7.2, 0.6), (1600, 1000), 88)),
                       ('back_west', look((1.1, 8.9, 2.1), (-3.6, 3.8, 0.4), (1600, 1000), 90))):
        view.save(os.path.join(p.save(), name + '.png'))
    print('views saved')
