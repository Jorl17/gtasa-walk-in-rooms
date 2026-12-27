"""The gas station of Angel Pine: a shop with a till, a toilet, a side door and the workshop with two bays.

The teleport leads to the 24/7 room X7_11S, which is 22 x 14 m and far too large for the building, and Open San Andreas has no
shop script for it, so the room is built here. Other buildings still use that room. The clerk, a mechanic and one customer are a
[Crowd]: they are inside before CJ comes. A few more customers come in from the street ([Shop])."""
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
import scene
import sets
import txd
from place import Place

p = Place('GasStationAngelPine', 'cuntw_ngassta', (-2232, -2558), 12420)
building = p.building
# The ground and the road at this station belong to large models with their middle far away. The checks and pictures need them.
p.context += [t for t in scene.around(-2232, -2558, 110) if t.name in ('cs_landbit_66', 'cuntsrod03')]
GROUND = building.position[2]

# Everything below is in the frame of the building. The front with the porch, the shop door and the two bays is at -y.
F = 0.09                               # floor of the room
C_SHOP, C_WORK = 2.80, 3.40            # ceilings: the roof is at 2.95 over the shop and at 3.64 over the workshop
X0, X1 = -6.03, 4.87                   # inner faces of the end walls
Y_BACK = 2.87
Y_SHOP, Y_WORK = -2.83, -2.70          # inner face of the front wall: behind the windows and behind the bay doors
PART = (-1.68, -1.54)                  # the wall between shop and workshop
WC = (-4.45, 1.15)                     # outer corner of the toilet, in the back left corner of the shop

WINDOW_X = (-6.08, -4.08)              # the corner window: in front,
WINDOW_Y = (-2.88, -0.90)              # and around the corner
WINDOW_Z = (0.55, 2.64)
BAY_CLOSED, BAY_OPEN = (-1.27, 1.29), (2.07, 4.62)
BAY_TOP, BAY_Y = 2.64, -2.78
FRONT_DOOR = (-3.395, -2.505, 2.16)    # x, x, top of the opening
SIDE_DOOR = (0.105, 0.995, 2.16)       # y, y, top
INNER_DOOR = (-0.75, 0.14, 2.16)       # y, y, top
TOILET_DOOR = (-5.74, -4.85, 2.16)     # x, x, top

# ---------------------------------------------------------------- textures

FONTS = 'C:/Windows/Fonts/'


def font(size, name='arialbd.ttf'):
    return ImageFont.truetype(FONTS + name, size)


def aged(im, amount=12):
    a = np.asarray(im).astype(float)
    noise = np.random.default_rng(len(a)).normal(0, amount / 2, a.shape[:2])
    small = np.asarray(Image.fromarray(np.random.default_rng(11).integers(0, 255, (8, 8)).astype(np.uint8)).resize(im.size, Image.BICUBIC)).astype(float)
    a += (noise + (small - 128) / 128 * amount)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def notice(size, paper, lines, frame=(70, 55, 40)):
    """A printed notice. lines: (y, text, height, colour, font file)."""
    im = Image.new('RGB', size, paper)
    d = ImageDraw.Draw(im)
    for y, text, height, colour, *face in lines:
        f = font(height, *face)
        while d.textlength(text, font=f) > size[0] * 0.86:
            height -= 1
            f = font(height, *face)
        d.text(((size[0] - d.textlength(text, font=f)) / 2, y), text, font=f, fill=colour)
    d.rectangle((3, 3, size[0] - 4, size[1] - 4), outline=frame, width=3)
    return aged(im)


def price_list(size, title, rows, paper, ink, head):
    im = Image.new('RGB', size, paper)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, size[0], size[1] // 5), fill=head)
    f = font(size[1] // 9, 'impact.ttf')
    d.text(((size[0] - d.textlength(title, font=f)) / 2, size[1] // 24), title, font=f, fill=paper)
    step = (size[1] * 0.72) / len(rows)
    for i, (name, price) in enumerate(rows):
        y = size[1] * 0.24 + step * i
        f = font(int(step * 0.55))
        d.text((size[0] * 0.07, y), name, font=f, fill=ink)
        d.text((size[0] * 0.93 - d.textlength(price, font=f), y), price, font=f, fill=ink)
    d.rectangle((2, 2, size[0] - 3, size[1] - 3), outline=ink, width=3)
    return aged(im, 8)


def see_through(name, columns, rows):
    """A painted window of the building with see-through panes. columns, rows: the panes of the texture, in its 128 pixels.
    The frames stay as they are painted."""
    a = np.asarray(txd.image('cw_truckstopcs_t', name))[..., :3].astype(np.uint8)
    size = 256
    a = np.asarray(Image.fromarray(a).resize((size, size), Image.LANCZOS))
    alpha = np.full((size, size), 255, np.uint8)
    for y0, y1 in rows:
        for x0, x1 in columns:
            pane = (slice(y0 * 2, y1 * 2), slice(x0 * 2, x1 * 2))
            alpha[pane] = 55
    return Image.fromarray(np.dstack([a, alpha]))


def flecked(base, fleck):
    """A painted or metal surface: soft flecks between two colours, without lines that would look like ribs."""
    mix = Image.fromarray(np.random.default_rng(1).integers(0, 150, (32, 32)).astype(np.uint8)).resize((64, 64), Image.BICUBIC)
    return Image.composite(Image.new('RGB', (64, 64), fleck), Image.new('RGB', (64, 64), base), mix)


p.texture('gs_window', see_through('des_roswin3', ((3, 40), (45, 82), (87, 124)), ((2, 30), (34, 62), (65, 93))), plain=True)
p.texture('gs_bay', see_through('des_garagedoor1', ((4, 41), (46, 82), (87, 123)), ((4, 25), (30, 51), (56, 78), (84, 104))), plain=True)

for name, picture, plain in (
        ('gs_fuel', price_list((256, 256), 'FUEL PER GALLON', (('REGULAR', '$1.12'), ('UNLEADED', '$1.19'), ('PREMIUM', '$1.31'), ('DIESEL', '$1.15')),
                               (236, 229, 208), (40, 30, 25), (150, 45, 30)), False),
        ('gs_service', price_list((256, 256), 'WORKSHOP', (('OIL CHANGE', '$14'), ('TIRE PATCH', '$6'), ('NEW BATTERY', '$39'), ('BRAKE PADS', '$45'), ('TOW, PER MILE', '$2')),
                                  (226, 226, 218), (25, 30, 45), (35, 55, 100)), False),
        ('gs_coffee', notice((256, 128), (90, 52, 30), ((14, 'HOT COFFEE', 40, (250, 232, 190), 'impact.ttf'), (68, '25 CENTS A CUP', 24, (240, 210, 140)))), False),
        ('gs_restroom', notice((256, 128), (232, 228, 214), ((16, 'RESTROOM', 42, (35, 35, 40)), (76, 'CUSTOMERS ONLY', 22, (35, 35, 40)))), False),
        ('gs_staff', notice((256, 128), (150, 40, 30), ((20, 'WORKSHOP', 38, (245, 238, 220)), (76, 'MIND YOUR HEAD', 24, (245, 238, 220)))), False),
        ('gs_ice', notice((256, 128), (205, 228, 240), ((8, 'ICE', 70, (30, 70, 150), 'impact.ttf'), (92, '$1.50 A BAG', 24, (30, 40, 70)))), False),
        ('gs_hands', notice((256, 128), (235, 235, 225), ((24, 'WASH YOUR', 34, (30, 40, 90)), (68, 'HANDS', 34, (30, 40, 90)))), False),
        ('gs_red', flecked((150, 45, 32), (132, 38, 28)), True), ('gs_steel', flecked((138, 141, 144), (128, 131, 135)), True),
        ('gs_dark', flecked((48, 47, 46), (40, 39, 38)), True), ('gs_lamp', flecked((255, 255, 242), (248, 248, 232)), True),
        ('gs_cream', flecked((219, 205, 170), (212, 198, 164)), True), ('gs_yellow', flecked((202, 160, 38), (188, 148, 34)), True),
        ('gs_rubber', flecked((30, 30, 31), (24, 24, 25)), True), ('gs_paint', flecked((142, 62, 46), (130, 54, 40)), True),
        ('gs_white', flecked((226, 224, 214), (218, 216, 206)), True)):
    p.texture(name, picture, plain=plain)

GAME_TEXTURES = (
    ('mp_diner_floordirt', 'mp_diner2'), ('mp_diner_woodwall', 'lasmall2int2'), ('mp_apt1_ceiling', 'labig1int2'), ('ceilingtile1_128', 'genintintfasta'),
    ('concretebigc256', 'genintintcarint3'), ('bigbrick', 'cj_airprt'), ('motel_bathfloor', 'savegenmotel'), ('mp_diner_tilewallalt', 'mp_diner2'),
    ('cj_lightwood', 'cj_commercial'), ('toolwall1', 'genintintcarint3'), ('tool_store', 'genintintcarint3'), ('tool_store2', 'genintintcarint3'),
    ('tyretread_64h', 'genintintcarint3'), ('metal2_256128', 'genintintcarint3'), ('ws_stdcalendar', 'hubint1_sfse'), ('sh_tins1', 'new_cabinets2'), ('sh_tins2', 'new_cabinets2'),
    ('cj_sweets', 'cj_commercial'), ('gb_magazine07', 'gb_books01'), ('gb_magazine02', 'gb_books01'))
for name, archive in GAME_TEXTURES:
    p.texture(name, like=(archive, name), plain=name != 'ws_stdcalendar')
p.texture('gs_news', like=('cuntcuts', 'csnewspaper'))
p.texture('gs_liftpaint', like=('crparkgm_lan2', 'curbyell_64h'), plain=True)      # worn yellow paint with scratches

# ---------------------------------------------------------------- shapes


class Model:
    """Faces and collision boxes of one model of ours, all in the frame of the building."""

    def __init__(self, tint=1.0):
        self.faces, self.boxes, self.tint = {}, [], tint

    def quad(self, corners, uv, texture, light=1.0, glow=False, normal=None):
        """Four corners, counter-clockwise for someone who sees the face."""
        c = [np.asarray(a, float) for a in corners]
        if normal is None:
            normal = np.cross(c[1] - c[0], c[3] - c[0])
        if not np.linalg.norm(normal):
            return      # a face with no size
        self.faces.setdefault(texture, []).append((c, uv, normal / np.linalg.norm(normal), light * self.tint, glow))

    def panel(self, corner, right, up, texture, uv=(0, 0, 1, 1), light=1.0, glow=False):
        """A rectangle seen by someone for whom `right` goes to the right: texts are never mirrored.
        uv: how often the texture repeats, as (u0, v0, u1, v1) with v0 at the top."""
        c, r, u = (np.asarray(a, float) for a in (corner, right, up))
        u0, v0, u1, v1 = uv
        self.quad((c, c + r, c + r + u, c + u), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)), texture, light, glow)

    def box(self, low, high, texture, solid=False, per=None, light=1.0, faces='-x +x -y +y +z', glow=False, **special):
        """A block. special: front='tex' and so on replaces the texture of one side. per: metres for one repeat, or None."""
        (a, b, c), (d, e, f) = low, high
        sides = {'-y': ((a, b, c), (d - a, 0, 0), (0, 0, f - c)), '+y': ((d, e, c), (a - d, 0, 0), (0, 0, f - c)),
                 '-x': ((a, e, c), (0, b - e, 0), (0, 0, f - c)), '+x': ((d, b, c), (0, e - b, 0), (0, 0, f - c)),
                 '+z': ((a, b, f), (d - a, 0, 0), (0, e - b, 0)), '-z': ((a, e, c), (d - a, 0, 0), (0, b - e, 0))}
        names = {'-x': 'west', '+x': 'east', '-y': 'south', '+y': 'north', '+z': 'top', '-z': 'bottom'}
        for side in faces.split():
            corner, right, up = sides[side]
            tex = special.get(names[side], texture)
            uv = (0, 0, 1, 1) if per is None or tex != texture else (0, 0, np.linalg.norm(right) / per, np.linalg.norm(up) / per)
            shade = {'+z': 1.08, '-z': 0.7, '-x': 0.9, '+x': 0.9}.get(side, 1.0)
            self.panel(corner, right, up, tex, uv, light * shade, glow)
        if solid:
            self.solid(low, high)

    def solid(self, low, high):
        self.boxes.append(tuple(map(float, low)) + tuple(map(float, high)) + (0, 0, 0, 0))

    def wall(self, corner, right, up, texture, holes=(), per=1.0, **kw):
        """A rectangle with rectangular holes, given as (from, to, bottom, top) in metres along right and up."""
        right, up = np.asarray(right, float), np.asarray(up, float)
        w, h = np.linalg.norm(right), np.linalg.norm(up)
        xs = sorted({0.0, w} | {v for hole in holes for v in hole[:2] if 0 < v < w})
        ys = sorted({0.0, h} | {v for hole in holes for v in hole[2:] if 0 < v < h})
        for x0, x1 in zip(xs, xs[1:]):
            for y0, y1 in zip(ys, ys[1:]):
                if not any(a <= (x0 + x1) / 2 <= b and c <= (y0 + y1) / 2 <= d for a, b, c, d in holes):
                    self.panel(np.asarray(corner, float) + right / w * x0 + up / h * y0, right / w * (x1 - x0), up / h * (y1 - y0), texture,
                               (x0 / per, -y1 / per, x1 / per, -y0 / per), **kw)

    def ring(self, centre, axis, outer, inner, width, turns=14):
        """A tyre: a thick ring around `axis` (0, 1 or 2) with tread outside and dark rubber on its sides."""
        a, b = [k for k in range(3) if k != axis]

        def at(angle, radius, side):
            q = np.array(centre, float)
            q[a] += radius * math.cos(angle)
            q[b] += radius * math.sin(angle)
            q[axis] += side * width / 2
            return q

        def facing(corners, uv, texture, normal, light):
            if np.cross(corners[1] - corners[0], corners[3] - corners[0]) @ normal < 0:
                corners, uv = corners[::-1], uv[::-1]
            self.quad(corners, uv, texture, light, normal=np.asarray(normal, float))

        for i in range(turns):
            s, t = 2 * math.pi * i / turns, 2 * math.pi * (i + 1) / turns
            m = at((s + t) / 2, 1.0, 0) - np.array(centre, float)
            m[axis] = 0
            facing([at(s, outer, -1), at(t, outer, -1), at(t, outer, 1), at(s, outer, 1)],
                   [(i / 2, 1), ((i + 1) / 2, 1), ((i + 1) / 2, 0), (i / 2, 0)], 'tyretread_64h', m, 0.75)
            facing([at(s, inner, -1), at(t, inner, -1), at(t, inner, 1), at(s, inner, 1)], [(0, 1), (1, 1), (1, 0), (0, 0)], 'gs_dark', -m, 0.45)
            for side in (-1, 1):
                n = np.zeros(3)
                n[axis] = side
                facing([at(s, inner, side), at(s, outer, side), at(t, outer, side), at(t, inner, side)], [(0, 1), (0, 0), (1, 0), (1, 1)], 'gs_rubber', n, 0.9)

    def parts(self):
        v, t, mat, uv, normal, day, night, materials = [], [], [], [], [], [], [], []
        for m, (texture, faces) in enumerate(sorted(self.faces.items())):
            materials.append(dff.material(texture))
            for corners, coords, n, light, glow in faces:
                base = len(v)
                v += list(corners)
                uv += list(coords)
                normal += [n] * 4
                for c in corners:
                    k = light * (0.84 + 0.16 * min(1, max(0, (c[2] - F) / (C_SHOP - F))))
                    day.append(np.clip(np.array((180, 175, 164)) * k, 0, 255) if not glow else (255, 255, 248))
                    night.append(np.clip(np.array((158, 142, 116)) * k, 0, 255) if not glow else (250, 238, 200))
                t += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
                mat += [m, m]
        rgba = lambda a: np.hstack([np.array(a), np.full((len(a), 1), 255)]).astype(np.uint8)
        return [dff.Part(np.array(v), t, mat, materials, np.array(uv), np.array(normal), rgba(day), rgba(night), 'ours')]

    def make(self, flags=0):
        c = None
        if self.boxes:
            c = col.Collision('new', 0)
            c.boxes = self.boxes
        thing = p.make(self.parts(), (0, 0, 0), c)
        thing.flags = flags
        return thing


def turned(thing, x, y, z, yaw):
    """Put a thing with the middle of its outline at (x, y) and its lowest point at z, turned by yaw degrees."""
    a = math.radians(yaw)
    turn = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
    v = np.vstack([q.v for q in thing.parts]) @ turn
    middle = (v.min(0) + v.max(0)) / 2
    thing.rows = turn @ building.rows
    thing.position = p.world((x - middle[0], y - middle[1], z - v[:, 2].min()))[0]
    return thing


def game(number, x, y, z=F, yaw=0):
    return turned(p.add(number, (0, 0, 0)), x, y, z, yaw)


# ---------------------------------------------------------------- the shell: shop, toilet and workshop

shell = Model()


def wall(start, end, low, high, texture, holes=(), per=1.0, light=1.0):
    """A wall seen by someone for whom `start` is at the left end. holes: (from, to, bottom, top), the first two as x or y."""
    start, end = np.asarray(start, float), np.asarray(end, float)
    length = np.linalg.norm(end - start)
    axis = 0 if abs(end[0] - start[0]) > abs(end[1] - start[1]) else 1
    sign = np.sign(end[axis] - start[axis])
    cuts = [(*sorted(((a - start[axis]) * sign, (b - start[axis]) * sign)), c - low, d - low) for a, b, c, d in holes]
    shell.wall((*start[:2], low), (*(end - start)[:2], 0), (0, 0, high - low), texture, cuts, per, light=light)


def shop_wall(start, end, holes=()):
    """Wooden panels below, a red rail, cream paint above."""
    wall(start, end, F, 1.00, 'mp_diner_woodwall', holes, 1.0)
    wall(start, end, 1.00, 1.06, 'gs_red', holes)
    wall(start, end, 1.06, C_SHOP, 'mp_apt1_ceiling', holes, 2.5, 1.1)


front_door = (FRONT_DOOR[0], FRONT_DOOR[1], 0, FRONT_DOOR[2])
side_door = (SIDE_DOOR[0], SIDE_DOOR[1], 0, SIDE_DOOR[2])
inner_door = (INNER_DOOR[0], INNER_DOOR[1], 0, INNER_DOOR[2])
toilet_door = (TOILET_DOOR[0], TOILET_DOOR[1], 0, TOILET_DOOR[2])
front_window = (X0, WINDOW_X[1], *WINDOW_Z)
side_window = (Y_SHOP, WINDOW_Y[1], *WINDOW_Z)
# The shop. Front wall, back wall right of the toilet, left wall with the side window and the side door, the wall to the workshop.
shop_wall((PART[0], Y_SHOP), (X0, Y_SHOP), [front_door, front_window])
shop_wall((WC[0], Y_BACK), (PART[0], Y_BACK))
shop_wall((X0, Y_SHOP), (X0, WC[1]), [side_window, side_door])
shop_wall((PART[0], Y_BACK), (PART[0], Y_SHOP), [inner_door])
# The toilet, outside: its front with the door, and its side behind the counter.
shop_wall((X0, WC[1]), (WC[0], WC[1]), [toilet_door])
shop_wall((WC[0], WC[1]), (WC[0], Y_BACK))
# The toilet, inside: green tiles.
for start, end, holes in (((X0, WC[1] + 0.06), (X0, Y_BACK), []), ((X0, Y_BACK), (WC[0] - 0.06, Y_BACK), []),
                          ((WC[0] - 0.06, Y_BACK), (WC[0] - 0.06, WC[1] + 0.06), []),
                          ((WC[0] - 0.06, WC[1] + 0.06), (X0, WC[1] + 0.06), [toilet_door])):
    wall(start, end, F, C_SHOP, 'mp_diner_tilewallalt', holes, 2.2)
shell.wall((X0, Y_SHOP, F), (PART[0] - X0, 0, 0), (0, WC[1] - Y_SHOP, 0), 'mp_diner_floordirt', per=1.6, light=0.95)
shell.wall((WC[0], WC[1], F), (PART[0] - WC[0], 0, 0), (0, Y_BACK - WC[1], 0), 'mp_diner_floordirt', per=1.6, light=0.95)
shell.wall((X0, WC[1], F), (WC[0] - X0, 0, 0), (0, Y_BACK - WC[1], 0), 'motel_bathfloor', per=1.2)
shell.wall((X0, Y_BACK, C_SHOP), (PART[0] - X0, 0, 0), (0, Y_SHOP - Y_BACK, 0), 'ceilingtile1_128', per=1.2, light=1.05)
# The workshop: painted blocks and a concrete floor.
bays = [(*BAY_CLOSED, 0, BAY_TOP - 0.02), (*BAY_OPEN, 0, BAY_TOP - 0.02)]
wall((X1, Y_WORK), (PART[1], Y_WORK), F, C_WORK, 'bigbrick', bays, 1.6, 0.95)
wall((PART[1], Y_BACK), (X1, Y_BACK), F, C_WORK, 'bigbrick', (), 1.6, 0.95)
wall((PART[1], Y_WORK), (PART[1], Y_BACK), F, C_WORK, 'bigbrick', [inner_door], 1.6, 0.95)
wall((X1, Y_BACK), (X1, Y_WORK), F, C_WORK, 'bigbrick', (), 1.6, 0.95)
shell.wall((PART[1], Y_WORK, F), (X1 - PART[1], 0, 0), (0, Y_BACK - Y_WORK, 0), 'concretebigc256', per=2.6, light=0.82)
shell.wall((PART[1], Y_BACK, C_WORK), (X1 - PART[1], 0, 0), (0, Y_WORK - Y_BACK, 0), 'metal2_256128', per=1.6, light=0.8)
# The floor under the two bays, from the door plane to the wall, and the step of the open bay.
for x0, x1 in (BAY_CLOSED, BAY_OPEN):
    shell.panel((x0, BAY_Y, F), (x1 - x0, 0, 0), (0, Y_WORK - BAY_Y, 0), 'concretebigc256', (0, 0, 1, 0.1), 0.82)
shell.panel((BAY_OPEN[0], BAY_Y, 0.0), (BAY_OPEN[1] - BAY_OPEN[0], 0, 0), (0, 0, F), 'gs_steel', light=0.6)
# The steps under the two doors, so that the wall is closed down to the ground.
shell.panel((FRONT_DOOR[0], -2.98, 0.0), (FRONT_DOOR[1] - FRONT_DOOR[0], 0, 0), (0, 0, F), 'gs_steel', light=0.6)
shell.panel((-6.18, SIDE_DOOR[1], 0.0), (0, SIDE_DOOR[0] - SIDE_DOOR[1], 0), (0, 0, F), 'gs_steel', light=0.6)

# Collision of the floor and of the inner walls.
shell.solid((X0, Y_SHOP, 0.0), (PART[1], Y_BACK, F))
shell.solid((PART[1], BAY_Y, 0.0), (X1, Y_BACK, F))
for low, high in (((PART[0], Y_SHOP, F), (PART[1], INNER_DOOR[0], C_WORK)), ((PART[0], INNER_DOOR[1], F), (PART[1], Y_BACK, C_WORK)),
                  ((PART[0], INNER_DOOR[0], INNER_DOOR[2]), (PART[1], INNER_DOOR[1], C_WORK)),
                  ((X0, WC[1], F), (TOILET_DOOR[0], WC[1] + 0.06, C_SHOP)), ((TOILET_DOOR[1], WC[1], F), (WC[0], WC[1] + 0.06, C_SHOP)),
                  ((TOILET_DOOR[0], WC[1], TOILET_DOOR[2]), (TOILET_DOOR[1], WC[1] + 0.06, C_SHOP)),
                  ((WC[0] - 0.06, WC[1], F), (WC[0], Y_BACK, C_SHOP))):
    shell.solid(low, high)

# Frames of the two inner doors.
linings = [cut.frame((PART[0], INNER_DOOR[0], F - 0.005), (PART[1], INNER_DOOR[1], INNER_DOOR[2]), 0, 'gs_red'),
           cut.frame((TOILET_DOOR[0], WC[1], F - 0.005), (TOILET_DOOR[1], WC[1] + 0.06, TOILET_DOOR[2]), 1, 'gs_red')]
# The outer openings: from the outer wall or the window to the wall of the room.
linings += [cut.frame((FRONT_DOOR[0], -2.98, F - 0.005), (FRONT_DOOR[1], Y_SHOP, FRONT_DOOR[2]), 1, 'gs_steel'),
            cut.frame((-6.18, SIDE_DOOR[0], F - 0.005), (X0, SIDE_DOOR[1], SIDE_DOOR[2]), 0, 'gs_paint'),
            cut.frame((WINDOW_X[0], -2.89, WINDOW_Z[0]), (WINDOW_X[1], Y_SHOP, WINDOW_Z[1]), 1, 'gs_steel'),  # 1 cm into the reveal, or a line of sky shows
            cut.frame((-6.08, Y_SHOP, WINDOW_Z[0]), (X0, WINDOW_Y[1], WINDOW_Z[1]), 0, 'gs_steel')]
for x0, x1 in (BAY_CLOSED, BAY_OPEN):
    for a, b in ((x0 - 0.001, x0), (x1, x1 + 0.001)):
        shell.panel((b, BAY_Y, F) if a < x0 else (a, Y_WORK, F), (0, (Y_WORK - BAY_Y) * (1 if a < x0 else -1), 0), (0, 0, BAY_TOP - F), 'gs_steel', light=0.8)
    shell.panel((x0, Y_WORK, BAY_TOP - 0.02), (x1 - x0, 0, 0), (0, BAY_Y - Y_WORK, 0), 'gs_steel', light=0.7)

# Lamps: tubes under the ceilings.
for x, y, z in ((-3.6, -0.9, C_SHOP), (-3.0, 1.9, C_SHOP), (-5.25, 2.05, C_SHOP), (0.0, 0.2, C_WORK), (3.35, 0.2, C_WORK)):
    length = 0.6 if x < -5 else 1.3
    shell.box((x - length / 2, y - 0.14, z - 0.07), (x + length / 2, y + 0.14, z), 'gs_steel', faces='-x +x -y +y')
    shell.box((x - length / 2 + 0.03, y - 0.11, z - 0.09), (x + length / 2 - 0.03, y + 0.11, z - 0.06), 'gs_lamp', faces='-z -x +x -y +y', glow=True)

# Papers on the walls, 2 cm in front of them.
shell.panel((-2.37, Y_BACK - 0.02, 1.55), (0.66, 0, 0), (0, 0, 0.66), 'gs_fuel')                     # behind the counter
shell.panel((X0 + 0.02, -0.74, 1.55), (0, 0.66, 0), (0, 0, 0.33), 'gs_coffee')                      # over the coffee
shell.panel((-4.80, WC[1] - 0.02, 1.62), (0.33, 0, 0), (0, 0, 0.165), 'gs_restroom')                # beside the toilet door
shell.panel((PART[0] - 0.02, 0.68, 1.55), (0, -0.46, 0), (0, 0, 0.23), 'gs_staff')                  # beside the workshop door
shell.panel((X0 + 0.02, 1.55, 1.45), (0, 0.4, 0), (0, 0, 0.2), 'gs_hands')                          # over the sink
shell.panel((-0.95, Y_BACK - 0.02, 1.15), (1.9, 0, 0), (0, 0, 1.05), 'toolwall1')                   # the tools over the bench
shell.panel((1.45, Y_BACK - 0.02, 1.40), (0.7, 0, 0), (0, 0, 0.9), 'ws_stdcalendar')
shell.panel((X1 - 0.02, 1.45, 1.45), (0, -0.85, 0), (0, 0, 0.85), 'gs_service')
# Mirror over the sink of the toilet.
shell.box((X0, 2.33, 1.72), (X0 + 0.025, 2.78, 2.20), 'gs_steel', faces='+x -y +y +z -z')

shell_thing = shell.make()
shell_thing.parts += linings

# ---------------------------------------------------------------- windows and bay doors

glass = Model()
# The corner window, with the texture coordinates of the painted one.
wx, wy, (z0, z1) = WINDOW_X, WINDOW_Y, WINDOW_Z
glass.quad(((wx[0], wy[0], z0), (wx[1], wy[0], z0), (wx[1], wy[0], z1), (wx[0], wy[0], z1)), ((1, .75), (1, 0), (0, 0), (0, .75)), 'gs_window', 1.1)
glass.quad(((wx[0], wy[1], z0), (wx[0], wy[0], z0), (wx[0], wy[0], z1), (wx[0], wy[1], z1)), ((1, 0), (0, 0), (0, .75), (1, .75)), 'gs_window', 1.1)
glass.solid((wx[0], wy[0] - 0.02, z0), (wx[1], wy[0] + 0.02, z1))
glass.solid((wx[0] - 0.02, wy[0], z0), (wx[0] + 0.02, wy[1], z1))
# The first bay door is shut, and people look through its panes.
glass.panel((BAY_CLOSED[0], BAY_Y, 0.01), (BAY_CLOSED[1] - BAY_CLOSED[0], 0, 0), (0, 0, BAY_TOP - 0.01), 'gs_bay', light=1.1)
glass.solid((BAY_CLOSED[0], BAY_Y - 0.02, 0.0), (BAY_CLOSED[1], BAY_Y + 0.02, BAY_TOP))
# The second stands open: the door has rolled up under the ceiling. Its lowest part shows at the top of the opening.
ox0, ox1 = BAY_OPEN
glass.panel((ox0, BAY_Y, 2.40), (ox1 - ox0, 0, 0), (0, 0, BAY_TOP - 2.40), 'gs_bay', (0, 0.82, 1, 1), 1.1)
glass.quad(((ox0, -2.62, 2.86), (ox1, -2.62, 2.86), (ox1, -0.45, 3.05), (ox0, -0.45, 3.05)), ((0, 1), (1, 1), (1, 0), (0, 0)), 'gs_bay', 0.9)
for x in (ox0 - 0.05, ox1 + 0.01):  # the two rails
    glass.box((x, -2.68, 2.90), (x + 0.04, -0.30, 2.95), 'gs_steel', faces='-x +x -y +y +z -z')
    glass.box((x, -2.70, F), (x + 0.04, -2.66, 2.90), 'gs_steel', faces='-x +x +y')
glass.make(0x200004)  # seen from both sides, and drawn last

# ---------------------------------------------------------------- the shop

# The counter.
m = Model()
m.box((-4.45, 0.62, F), (-2.62, 1.10, 1.00), 'mp_diner_woodwall', per=1.0, faces='-x +x -y +y')
m.box((-4.45, 0.56, 1.00), (-2.58, 1.14, 1.06), 'cj_lightwood', per=0.8)
m.box((-4.45, 0.60, 0.88), (-2.62, 0.62, 1.00), 'gs_red', faces='+x -y +z')
m.panel((-4.38, 0.59, 1.07), (0.38, 0, 0), (0, 0.27, 0), 'gs_news')  # today's paper on the counter
m.solid((-4.45, 0.56, F), (-2.58, 1.14, 1.06))
m.make()
game(2369, -3.95, 0.92, 1.06, 0)                     # the till, its keys to the clerk
counter = sets.Set(p, 'counter goods', (0, 0, 0), 270, 4)  # turned like this, a set has the coordinates of the building
sets._own_row(counter, 'sweets', -3.42, -2.72, 0.64, 1.06, 0.3, 1, 0.0, back=True)
counter.mesh.make()

# The goods behind the counter: sweets, tools and a few tins.
sets.shelves(p, (-3.45, Y_BACK, F), 270, units=2, levels=4, goods=('sweets', 'sweets', 'tools', 'soup'), height=1.75, seed=3)

# Oil and car things on a low stand in the middle of the shop, low enough to see over.
m = Model()
ax0, ax1, ay0, ay1 = -4.55, -3.85, -1.55, -0.35
m.box((ax0 + 0.32, ay0, F), (ax0 + 0.38, ay1, 1.05), 'gs_red', faces='-x +x -y +y +z')
for z in (0.12, 0.52):
    m.box((ax0, ay0, z - 0.04), (ax1, ay1, z), 'gs_steel', faces='-x +x -y +y +z -z')
m.box((ax0, ay0, 1.03), (ax1, ay1, 1.06), 'gs_steel', faces='-x +x -y +y +z -z')  # the board under the petrol cans
m.box((ax0, ay0, F), (ax1, ay1, 0.09), 'gs_dark')
m.solid((ax0, ay0, F), (ax1, ay1, 1.05))
m.make()
# Paint and tools on both sides of the stand. facing 0 looks towards +x, and u runs towards +y.
for x, facing in ((ax0 + 0.38, 0), (ax0 + 0.32, 180)):
    row = sets.Set(p, 'oil stand goods', (x, (ay0 + ay1) / 2, 0), facing, facing + 1)
    front = -(ax1 - ax0 - 0.38 - 0.02) if facing == 0 else -(0.32 - 0.02)
    for z, kinds in ((0.12, ('paint', 'tools')), (0.52, ('tools', 'paint'))):
        u = -0.57
        for k in range(6):
            u = sets._own_row(row, kinds[k % 2], u, 0.57, front, z, 0.3, 1, 0.0, back=True)
            if u > 0.57:
                break
    row.mesh.make()
for y in (-1.25, -0.65):
    game(1650, -4.2, y, 1.05, 90)                    # petrol cans on top

# Coffee between the window and the side door.
m = Model()
m.box((X0, -0.82, 0.84), (-5.58, 0.00, 0.89), 'cj_lightwood', per=0.8, faces='+x -y +y +z -z')
for y in (-0.78, -0.08):
    m.box((-5.65, y, F), (-5.61, y + 0.04, 0.84), 'gs_steel', faces='-x +x -y +y')
m.box((X0, -0.80, 0.30), (-5.62, -0.02, 0.33), 'gs_steel', faces='+x -y +y +z -z')
m.solid((X0, -0.82, F), (-5.58, 0.00, 0.89))
m.make()
# Round paper cups in stacks, upside down: each rim shows below the cup above it.
cups = sets.Set(p, 'paper cups', (0, 0, 0), 270, 0)  # turned like this, a set has the coordinates of the building
for x, y, count in ((-5.77, -0.28, 5), (-5.69, -0.22, 3), (-5.77, -0.15, 4), (-5.70, -0.09, 1)):
    for i in range(count):
        z = 0.89 + 0.022 * i
        cups.mesh.rod((x, y, z), (x, y, z + 0.012), 0.041, sets.WHITE, (250, 250, 250), sides=9, caps=False, end_radius=0.038)
        cups.mesh.rod((x, y, z + 0.012), (x, y, z + 0.022 if i < count - 1 else z + 0.095), 0.037, sets.WHITE, (214, 66, 52),
                      sides=9, caps=i == count - 1, end_radius=0.035 if i < count - 1 else 0.028)
cups.mesh.make()
game(2500, -5.80, -0.56, 0.89, 90)

# A small table at the corner window, with a chair on each side of it.
m = Model()
m.box((-5.62, -2.42, 0.74), (-4.92, -1.76, 0.78), 'cj_lightwood', per=0.8, faces='-x +x -y +y +z -z')
m.box((-5.30, -2.12, F), (-5.24, -2.06, 0.74), 'gs_steel', faces='-x +x -y +y')
m.box((-5.47, -2.27, F), (-5.07, -1.91, F + 0.03), 'gs_steel')
m.panel((-5.56, -2.36, 0.782), (0.34, 0, 0), (0, 0.24, 0), 'gb_magazine07')
m.solid((-5.62, -2.42, F), (-4.92, -1.76, 0.78))
m.solid((-5.55, -1.68, F), (-4.99, -1.15, 1.30))  # the chair
m.make()
CHAIR = (-5.27, -1.42)
game(2636, CHAIR[0], CHAIR[1], F, 90)                # its back away from the table
sets.cup(p, (-5.05, -1.90, 0.78))

# The cold drinks and the ice, on the wall to the workshop.
fridge = p.model(game(2443, -2.09, -1.36, F, -90))     # as our model: the game draws its own only from 50 m
p.explain('plain: %s has' % fridge.name, 'a copy of the fridge of the game: its plain parts are the ones the game has')


def cans(places):
    """Many cans of the game as one model."""
    name, archive = assets.models()[2601][:2]
    can = dff.read(assets.files().get(name + '.dff'))
    parts = []
    for q in can:
        for m in q.materials:
            if m['texture']:
                p.texture(m['texture'], like=(archive, m['texture']), plain=True)
        n = len(q.v)
        stack = lambda a: None if a is None else np.tile(a, (len(places),) + (1,) * (np.ndim(a) - 1))
        parts.append(dff.Part(np.vstack([q.v + np.asarray(c) for c in places]), np.vstack([np.asarray(q.t) + n * i for i in range(len(places))]),
                              np.tile(q.mat, len(places)), q.materials, stack(q.uv), stack(q.normal), stack(q.day), stack(q.night), q.name, q.extension, q.flags))
        parts[-1].render = q.render
    return p.make(parts, (0, 0, 0))


cans([(x, y, z + 0.10) for x in (-2.30, -2.16, -2.02) for y in (-1.65, -1.51, -1.37, -1.23, -1.09) for z in (0.675, 1.125, 1.615)])  # on the three shelves
m = Model()
m.box((-2.22, 2.05, F), (PART[0], 2.80, 0.95), 'gs_white', solid=True, faces='-x -y +y +z', top='gs_steel')
m.panel((-2.225, 2.68, 0.45), (0, -0.52, 0), (0, 0, 0.26), 'gs_ice')
m.make()

# The toilet.
game(2514, -4.73, 2.57, F, 0)
game(2518, X0 + 0.25, 2.55, 0.52, 90)

# ---------------------------------------------------------------- the workshop

m = Model(0.95)
# The bench under the tools.
m.box((-1.45, 2.22, 0.86), (1.15, Y_BACK, 0.92), 'gs_steel', faces='-x +x -y +z -z')
for x in (-1.42, -0.32, 1.06):
    m.box((x, 2.27, F), (x + 0.06, 2.33, 0.86), 'gs_dark', faces='-x +x -y +y')
m.box((-0.26, 2.30, 0.30), (1.06, Y_BACK, 0.86), 'gs_dark', south='tool_store2', faces='-x +x -y')
# A vice at the front edge: a foot, two jaws with a gap between them, the screw and its bar.
m.box((0.38, 2.30, 0.92), (0.54, 2.46, 0.97), 'gs_dark')
m.box((0.36, 2.36, 0.97), (0.56, 2.42, 1.09), 'gs_dark')         # the fixed jaw
m.box((0.36, 2.22, 0.97), (0.56, 2.28, 1.09), 'gs_dark')         # the moving jaw
m.box((0.435, 2.16, 0.995), (0.485, 2.36, 1.035), 'gs_steel')    # the screw
m.box((0.34, 2.14, 1.005), (0.58, 2.165, 1.025), 'gs_steel')     # the bar that turns it
m.box((-1.05, 2.42, 0.92), (-0.55, 2.68, 1.10), 'gs_red', south='tool_store2')
m.solid((-1.45, 2.22, F), (1.15, Y_BACK, 0.92))
# The red tool chest, against the back wall, right of the calendar.
m.box((2.45, 2.40, F + 0.08), (3.25, Y_BACK, 1.15), 'gs_red', south='tool_store', top='gs_dark', faces='-x +x -y +z')
for x in (2.52, 3.12):
    m.box((x, 2.48, F), (x + 0.06, 2.56, F + 0.08), 'gs_rubber', faces='-x +x -y +y')
m.solid((2.45, 2.40, F), (3.25, Y_BACK, 1.15))
# The lift in the second bay: two posts, and at the bottom of each two arms that reach under a car, with a rubber pad at the end.
def bar(start, end, half, z0, z1, texture):
    """A square bar that lies flat, from one point on the floor plan to another."""
    start, end = np.asarray(start, float), np.asarray(end, float)
    along = (end - start) / np.linalg.norm(end - start)
    side = np.array([-along[1], along[0]]) * half
    ring = [start - side, end - side, end + side, start + side]          # counter-clockwise seen from above
    low, high = [np.array([*q, z0]) for q in ring], [np.array([*q, z1]) for q in ring]
    m.quad(high, ((0, 1), (2, 1), (2, 0), (0, 0)), texture)
    for i in range(4):
        j = (i + 1) % 4
        m.quad((low[i], low[j], high[j], high[i]), ((0, 1), (2, 1), (2, 0), (0, 0)), texture)


for x, inward in ((1.62, 1), (4.62, -1)):
    m.box((x, -0.20, F), (x + 0.22, 0.04, 2.60), 'gs_liftpaint', solid=True, per=0.9, faces='-x +x -y +y +z')
    m.box((x - 0.10, -0.30, F), (x + 0.32, 0.14, F + 0.02), 'gs_steel')
    face = x + 0.22 if inward > 0 else x                                  # the side of the post that faces the car
    a, b = sorted((face, face + inward * 0.012))
    m.box((a, -0.13, 0.62), (b, -0.03, 2.45), 'gs_dark', faces='-x +x -y +y')       # the slot that the carriage runs in
    m.box((x - 0.03, -0.23, F + 0.05), (x + 0.25, 0.07, 0.62), 'gs_dark')           # the carriage
    for y, reach in ((-0.82, 0.72), (0.66, 0.86)):                                   # the front arms are the shorter ones
        root, tip = np.array([face, -0.08]), np.array([face + inward * reach, y])
        middle = root + (tip - root) * 0.62
        bar(root, middle, 0.055, F + 0.07, F + 0.17, 'gs_liftpaint')
        bar(middle, tip, 0.038, F + 0.085, F + 0.155, 'gs_steel')                    # the part that slides out
        m.box((tip[0] - 0.08, tip[1] - 0.08, F + 0.07), (tip[0] + 0.08, tip[1] + 0.08, F + 0.20), 'gs_rubber',
              faces='-x +x -y +y +z')
m.box((1.62, -0.16, 2.60), (4.84, 0.00, 2.70), 'gs_liftpaint', per=0.9, faces='-x +x -y +y +z -z')  # the beam between the posts
m.box((1.84, -0.11, 0.95), (1.87, -0.05, 2.60), 'gs_rubber', faces='-x +x -y +y')      # the hose
m.box((1.84, -0.24, 1.15), (1.96, -0.20, 1.45), 'gs_red')                              # the switch box
m.make()

# Tyres: a stack in the first bay behind its door, one wheel on the floor where the mechanic works, and two on a rack.
m = Model(0.95)
for i in range(3):
    m.ring((-1.00, -2.20, F + 0.11 + 0.22 * i), 2, 0.34, 0.20, 0.21)
m.solid((-1.34, -2.54, F), (-0.66, -1.86, F + 0.66))
m.ring((0.45, -1.62, F + 0.31), 1, 0.31, 0.18, 0.22)
m.box((0.34, -1.74, F + 0.20), (0.56, -1.72, F + 0.42), 'gs_steel', faces='-y')
m.box((0.34, -1.52, F + 0.20), (0.56, -1.50, F + 0.42), 'gs_steel', faces='+y')
m.solid((0.14, -1.74, F), (0.76, -1.50, F + 0.62))
m.box((0.82, -1.55, F), (1.12, -1.30, F + 0.14), 'gs_red', top='gs_steel')     # a tool box on the floor
for x in (3.55, 3.85, 4.15, 4.45):
    m.ring((x, 2.62, 1.95), 0, 0.30, 0.17, 0.2)
for x, y in ((4.45, 2.42), (3.70, 2.45), (4.47, 1.62)):   # the oil drums
    m.solid((x - 0.38, y - 0.37, F), (x + 0.38, y + 0.37, F + 1.15))
m.box((3.35, 2.36, 1.59), (4.70, Y_BACK, 1.65), 'gs_dark', faces='-x +x -y +z -z')
for x in (3.40, 4.62):  # the brackets of the rack
    m.box((x, 2.80, 1.25), (x + 0.03, Y_BACK, 1.60), 'gs_dark', faces='-x +x -y')
    m.box((x, 2.45, 1.55), (x + 0.03, Y_BACK, 1.60), 'gs_dark', faces='-x +x -y -z')
m.make()

game(2062, 4.45, 2.42, F)                             # oil drums in the back corner
game(2062, 3.70, 2.45, F)
game(2062, 4.47, 1.62, F)
game(1230, -1.08, 1.45, F, 12)                        # a box of parts beside the bench
game(2690, 1.68, Y_WORK + 0.14, 0.75, 180)            # fire extinguisher on the pier between the bays
game(1778, -1.25, 0.85, F, 90)                        # mop and bucket

# ---------------------------------------------------------------- the building

HOLES = [((FRONT_DOOR[0], -3.10, 0.004), (FRONT_DOOR[1], -2.85, FRONT_DOOR[2])),
         ((-6.30, SIDE_DOOR[0], 0.004), (-6.00, SIDE_DOOR[1], SIDE_DOOR[2]))]
parts = []
for q in building.parts:
    q = q.keep([i for i in range(len(q.t)) if q.texture(i) not in ('des_door2', 'des_wigwamdoor', 'des_roswin3', 'des_garagedoor1')])
    for low, high in HOLES:
        q = cut.part(q, low, high)
    parts.append(q)

# The building was one solid block. Now it has walls with openings, a floor and two roofs that people can stand on.
old = building.collision
blocks = [b for b in old.boxes if b[4] - b[1] > 4]
solid = col.Collision(old.name, old.model)
solid.boxes = [b for b in old.boxes if b not in blocks]
solid.spheres = list(old.spheres)
if len(old.t):
    solid.add(old.v, old.t, old.mat, old.light)


def block_of(x0, y0, z0, x1, y1, z1):
    solid.boxes.append((x0, y0, z0, x1, y1, z1) + tuple(blocks[0][6:]))


def run(axis, across, start, end, height, gaps):
    """A wall along x (axis 0) or y, `across` its two faces, with gaps (from, to, bottom, top)."""
    def box(a, b, z0, z1):
        if b - a > 0.001 and z1 - z0 > 0.001:
            if axis == 0:
                block_of(a, across[0], z0, b, across[1], z1)
            else:
                block_of(across[0], a, z0, across[1], b, z1)
    at = start
    for a, b, low, top in gaps:
        box(at, a, 0, height)
        box(a, b, 0, low)
        box(a, b, top, height)
        at = b
    box(at, end, 0, height)


SHOP_ROOF, WORK_ROOF = 2.95, 3.64
run(0, (-2.98, Y_SHOP), -6.18, PART[0], SHOP_ROOF, [(WINDOW_X[0], WINDOW_X[1], *WINDOW_Z), (FRONT_DOOR[0], FRONT_DOOR[1], 0, FRONT_DOOR[2])])
run(0, (-2.98, Y_WORK), PART[0], 5.01, WORK_ROOF, [(x0, x1, 0, BAY_TOP) for x0, x1 in (BAY_CLOSED, BAY_OPEN)])
run(1, (-6.18, X0), Y_SHOP, 3.02, SHOP_ROOF, [(Y_SHOP, WINDOW_Y[1], *WINDOW_Z), (SIDE_DOOR[0], SIDE_DOOR[1], 0, 2.25)])   # higher than the doorway, for someone on the step
run(0, (Y_BACK, 3.02), X0, PART[0], SHOP_ROOF, [])
run(0, (Y_BACK, 3.02), PART[0], 5.01, WORK_ROOF, [])
run(1, (X1, 5.01), Y_WORK, Y_BACK, WORK_ROOF, [])
block_of(-6.18, -2.98, C_SHOP + 0.01, PART[0], 3.02, SHOP_ROOF)
block_of(PART[0], -2.98, C_WORK + 0.01, 5.01, 3.02, WORK_ROOF)
p.change_building(parts, solid)

# ---------------------------------------------------------------- the doors

# The hinge of the side door is at the other end than the painted one: open, it would be in the way to the toilet.
front = p.door('shop_narrow', (FRONT_DOOR[1] + 0.03, -2.915, F), 180)
side = p.door('office', (-6.105, SIDE_DOOR[0] - 0.03, F), 90, (-90, 0))   # red-brown like the painted one, opens inward: the wall is close
inner = p.door('steel', ((PART[0] + PART[1]) / 2, INNER_DOOR[0] - 0.03, F), 90)
toilet = p.door('panel', (TOILET_DOOR[1] + 0.03, WC[1] + 0.03, F), 180)

# ---------------------------------------------------------------- the shop for the game

p.remove_door('X7_11S', -2231.709, -2558.156)

at = lambda x, y, z=F: p.world((x, y, z))[0]
corners = np.array([at(x, y) for x in (X0, X1) for y in (Y_WORK, Y_BACK)])
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*corners.min(0)[:2], GROUND - 0.5, *corners.max(0)[:2], GROUND + 3.5)


def heading(dx, dy):
    """The heading of the game for a direction in the frame of the building."""
    v = np.array((dx, dy, 0.0)) @ building.rows
    return round(math.degrees(math.atan2(-v[0], v[1]))) % 360


def spot(x, y, z):
    return '%.2f,%.2f,%.2f' % tuple(at(x, y, z))


CLERK = (-3.55, 1.62)
MECHANIC = (0.45, -0.98)
# model, place in the building, height of the person's middle over the ground, the way they look, animation
CROWD = [(159, CLERK, F + 1.0, (0, -1), 'INT_SHOP, shop_cashier'),
         (50, MECHANIC, F + 1.0, (0, -1), 'COP_AMBIENT, Copbrowse_loop'),             # at the wheel behind the shut bay door
         (32, CHAIR, F + 0.35, (0, -1), 'INT_OFFICE, OFF_Sit_Drink')]        # coffee at the corner window

# Customers from the street, through the front door. Nodes are in the frame of the building.
NODES = [(-2.95, -4.2), (-2.95, -2.4), (-3.25, -1.0), (-3.25, 0.25), (-4.75, 0.05), (-3.25, 0.2), (-5.0, 0.4), (-2.9, -1.7)]
LINKS = [(1, 2), (2, 8), (8, 3), (3, 4), (4, 6), (4, 5), (5, 7)]
SPOTS = [(5, (-1, 0)), (3, (-1, 0)), (8, (1, 0))]          # coffee, oil stand, cold drinks
PAY = (4, (0, 1))
EXITS = [(16.95, -2.1), (13.2, -9.45)]  # nobody in the shop sees these points


def customers():
    lines = ['[Shop.GasStationAngelPine]', 'Center=' + spot(-3.0, 0, 1.0), 'PickRadius=30', 'Max=2', 'Interval=15,40', 'Outside=1']
    lines += ['Exit%d=%s' % (i + 1, spot(*x, 1.0)) for i, x in enumerate(EXITS)]
    lines += ['Node%d=%s' % (i + 1, spot(*x, 1.0)) for i, x in enumerate(NODES)]
    lines += ['Links=' + ','.join('%d-%d' % x for x in LINKS)]
    lines += ['Spot%d=%d, %d' % (i + 1, n, heading(*d)) for i, (n, d) in enumerate(SPOTS)]
    lines += ['Pay=%d, %d' % (PAY[0], heading(*PAY[1]))]
    return '\n'.join(lines) + '\n'


p.ini = '''[Indoor.GasStationAngelPine]
Box=%s
NameText=Gas Station
Audio=seven11
Sky=4
Windows=1
Street=1

%s
[Crowd.GasStationAngelPine]
Center=%s
%s
''' % (box, customers(), spot(-1, 0, 1.0),
       '\n'.join('Ped%d=%d, %s, %d\nPed%dAnim=%s' % (i + 1, model, spot(*xy, z), heading(*look), i + 1, anim)
                 for i, (model, xy, z, look, anim) in enumerate(CROWD)))

# ---------------------------------------------------------------- what must work

p.street = at(-2.95, -5.0, 0.3)
p.opening((FRONT_DOOR[0], -2.98, -0.3), (FRONT_DOOR[1], Y_SHOP, FRONT_DOOR[2]))
p.opening((-6.18, SIDE_DOOR[0], -0.3), (X0, SIDE_DOOR[1], SIDE_DOOR[2]), axis=0)
p.opening((-6.18, -2.98, WINDOW_Z[0]), (WINDOW_X[1], Y_SHOP, WINDOW_Z[1]))   # the two windows meet at the corner
p.opening((-6.18, -2.98, WINDOW_Z[0]), (X0, WINDOW_Y[1], WINDOW_Z[1]), axis=0)
p.opening((BAY_CLOSED[0], -2.98, -0.3), (BAY_CLOSED[1], Y_WORK, BAY_TOP))
p.opening((BAY_OPEN[0], -2.98, -0.3), (BAY_OPEN[1], Y_WORK, BAY_TOP))
p.goals = {name: at(x, y, F + 0.3) for name, x, y in (
    ('inside the front door', -2.95, -1.9), ('in front of the till', -3.3, 0.25), ('the clerk', *CLERK), ('the coffee', -5.0, -0.45),
    ('the table at the window', -4.6, -2.3), ('the cold drinks', -3.0, -1.36), ('the toilet', -5.3, 1.9), ('outside the side door', -7.0, 0.55),
    ('the workshop', -0.6, -0.3), ('the workshop bench', 0.2, 1.7), ('in front of the open bay', 3.3, -4.0), ('the oil drums', 3.4, 1.6))}
EYES = [at(x, y, z) for x, y, z in ((-2.95, -1.9, 1.7), (-4.9, -0.6, 1.7), (-3.3, 0.25, 1.7), (-3.4, 1.8, 1.7), (-5.1, 0.55, 1.7), (-4.8, -2.4, 1.7),
                                    (-5.3, 1.75, 1.7), (-2.3, -0.3, 1.7), (-0.6, -0.3, 1.7), (0.0, -1.4, 1.7), (3.35, -1.6, 1.7), (3.3, 1.4, 1.7))]
DOORS = ()

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'GasStationAngelPine')


def view(eye, target, size=(800, 450), fov=75, things=None, **kw):
    return scene.picture(things or p.things(), at(*eye), at(*target), size, fov, **kw)


def save_sheet(path, views, size=(800, 450)):
    out = Image.new('RGB', (size[0] * 2, size[1] * ((len(views) + 1) // 2)))
    for i, v in enumerate(views):
        out.paste(v, (size[0] * (i % 2), size[1] * (i // 2)))
    out.save(path + '.tmp.png')
    os.replace(path + '.tmp.png', path)


def progress():
    os.makedirs(OUT, exist_ok=True)
    save_sheet(os.path.join(OUT, 'progress.png'), [
        view((-5.0, -12.0, 2.4), (-0.8, 0, 1.4), fov=65), view((-2.7, -2.5, 1.9), (-4.6, 1.2, 0.9), fov=90),
        view((-5.6, 0.9, 2.1), (-2.4, -1.6, 0.8), fov=90), view((4.4, -2.3, 2.2), (-0.2, 1.4, 0.9), fov=90)])


SHEETS = {
    'views': [((-5.0, -12.0, 2.4), (-0.8, 0, 1.4), 65), ((-13, -7, 2.4), (-3, -0.5, 1.4), 60), ((5.0, -10.0, 2.2), (1.5, -1.0, 1.3), 60),
              ((-11, 4.0, 2.2), (-5, 0, 1.3), 60), ((-2.7, -2.5, 1.9), (-4.6, 1.2, 0.9), 90), ((-5.6, 0.9, 2.1), (-2.4, -1.6, 0.8), 90),
              ((-3.3, -0.3, 1.8), (-3.4, 2.6, 0.9), 85), ((-2.2, 0.3, 1.8), (-5.8, -1.8, 1.0), 85), ((4.4, -2.3, 2.2), (-0.2, 1.4, 0.9), 90),
              ((-1.2, 0.3, 2.0), (3.6, 1.2, 0.9), 90), ((-1.2, 2.0, 2.0), (1.4, -2.6, 0.8), 90), ((3.3, -7.0, 1.9), (3.0, 0, 1.3), 60)],
    'close': [((-2.95, -4.2, 1.6), (-2.95, -2.8, 1.1), 70), ((-2.95, -1.5, 1.6), (-2.95, -2.9, 1.1), 70), ((-7.6, 0.55, 1.6), (-6.1, 0.55, 1.1), 70),
              ((-4.7, 0.3, 1.6), (-6.1, 0.6, 1.1), 70), ((-5.3, -4.4, 1.7), (-5.3, -2.5, 1.3), 70), ((-8.2, -2.0, 1.7), (-6.1, -1.9, 1.3), 70),
              ((-2.6, -0.3, 1.7), (-1.6, -0.3, 1.1), 80), ((-0.2, -0.3, 1.7), (-1.6, -0.3, 1.1), 80), ((-5.0, -0.2, 2.0), (-5.3, 1.4, 1.0), 75),
              ((-4.75, 1.55, 2.1), (-5.6, 2.7, 0.6), 100), ((3.35, -5.0, 1.7), (3.35, -2.7, 1.3), 75), ((0.0, -5.0, 1.7), (0.0, -2.7, 1.3), 75)],
}


def overhead(height, **kw):
    return view((-0.6, -0.4, 17), (-0.6, -0.3, 0), fov=45, cut=GROUND + height, **kw)


p.climb('outside the side door', side, 'a low wall of the map stands 40 cm before this door, as before. CJ climbs over it')

p.explain('ar_door_office at [-2226.9, -2557.3, 30.9]', 'a low wall stands 40 cm outside this side door. From inside, people use the front door, which opens to both sides')

if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'tmp'), exist_ok=True)
    if 'look' in sys.argv:
        for name, shots in SHEETS.items():
            save_sheet(os.path.join(OUT, 'tmp', name + '.png'), [view(e, t, fov=f) for e, t, f in shots])
        progress()
        sys.exit()
    # The checks draw in several threads. A texture that is not in the cache yet is written by all of them at once, which fails on
    # Windows, so each one is read here first.
    for t in p.things():
        for q in t.parts:
            for material in q.materials:
                if material['texture']:
                    txd.image(t.archive, material['texture'])
    problems = p.check(EYES, DOORS)
    print('\n'.join(problems) or 'every check passed')
    print(p.save())
    save_sheet(os.path.join(OUT, 'views.png'), [view(e, t, fov=f) for e, t, f in SHEETS['views']]
               + [overhead(2.5), overhead(1.3, collision=True), view((-0.6, -0.4, 17), (-0.6, -0.3, 0), fov=45), view((2.0, 12.0, 2.6), (-0.8, 1.0, 1.3))])
    progress()
