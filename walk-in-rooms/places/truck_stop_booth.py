"""The pay booth of the Xoomer truck stop east of Angel Pine: a small shop of our own, a back door and a toilet.

No 24/7 room of the game fits: the smallest is 22 x 14 m and the booth is 9 x 3.5 m. Open San Andreas has no shop script for
its 24/7 shops either, so the room is built here. The cashier and one customer are a [Crowd]: they are inside before CJ comes."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import col
import cut
import dff
import scene
import txd
import pictures
from place import Place
import sets

p = Place('TruckStopBooth', 'cw_fuelpay', (-1621, -2692), 12260)
building = p.building
GROUND = building.position[2]

# Everything below is in the frame of the building. The front with the shop window is at -y, the stone back with two doors at +y.
F, C = 0.06, 2.55                      # floor and ceiling of the room
X, Y = 4.3, 1.55                       # inner faces of the walls
FRONT_WINDOW = (-4.32, -1.72)          # x
SIDE_WINDOW = (-1.50, 0.84)            # y
GLASS = (0.72, 1.98)                   # z of the two painted windows
PUMPS = (-1.45, -0.20, 1.05, 1.98)     # y, y, z, z: a new pay window in the end wall, so that the cashier sees the pumps
FRONT_DOOR = (-1.455, -0.555, 2.10)    # x, x, top
BACK_DOOR = (-0.185, 0.705, 2.13)
TOILET_DOOR = (2.33, 3.22, 2.13)
WC_X, WC_Y = 1.95, -0.05               # the toilet is behind these two partition walls

random.seed(1992)

# ---------------------------------------------------------------- textures

FONTS = 'C:/Windows/Fonts/'


def font(size, name='arialbd.ttf'):
    return ImageFont.truetype(FONTS + name, size)


def sheet(w, h, colour):
    im = Image.new('RGB', (w, h), colour)
    return im, ImageDraw.Draw(im)


def centred(d, y, text, size, fill, width, name='arialbd.ttf'):
    f = font(size, name)
    while d.textlength(text, font=f) > width * 0.9:
        size -= 1
        f = font(size, name)
    d.text(((width - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)


def aged(im, amount=14):
    a = np.asarray(im).astype(float)
    noise = np.random.default_rng(len(a)).normal(0, amount / 2, a.shape[:2])
    small = np.asarray(Image.fromarray(np.random.default_rng(7).integers(0, 255, (8, 8)).astype(np.uint8)).resize(im.size, Image.BICUBIC)).astype(float)
    a += (noise + (small - 128) / 128 * amount)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


# Pictures of products, magazines and the map are those of the game. Only lines of text and frames are drawn here.

def magazines():
    """Three rows of magazines and newspapers on a wooden rack."""
    im, d = sheet(512, 512, (95, 68, 45))
    covers = [('cs_ry_props', 'gb_magazine07'), ('gb_books01', 'gb_magazine06'), ('cs_ry_props', 'gb_magazine01'),
              ('gb_books01', 'gb_magazine02'), ('gb_books01', 'gb_magazine05'), ('cs_ry_props', 'gb_magazine04')]
    for i, (archive, name) in enumerate(covers):
        im.paste(pictures.crop(archive, name, (0, 0, 0.87, 1), (148, 160)).convert('RGB'), (14 + (i % 3) * 168, 8 + (i // 3) * 168))
    for i, name in enumerate(('csnewspaper',) * 3):
        im.paste(pictures.crop('cuntcuts', name, size=(148, 160)).convert('RGB'), (14 + i * 168, 344))
    for y in (150, 318, 486):
        d.rectangle((0, y, 512, y + 18), fill=(130, 98, 66), outline=(60, 42, 28), width=2)
    return im


def road_map():
    """The road map that a station sells, from the map of the game."""
    im, d = sheet(1024, 1024, (232, 222, 188))
    centred(d, 12, 'STATE OF SAN ANDREAS', 72, (130, 30, 25), 1024)
    im.paste(pictures.state_map(size=(864, 840)), (80, 104))
    x, y = pictures.on_map(*building.position[:2], (-3000, -3000), (3000, 3000), (864, 840))
    x, y = x + 80, y + 104
    d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(220, 20, 20), outline=(255, 255, 255), width=4)
    d.text((x + 22, y - 26), 'YOU ARE HERE', font=font(40), fill=(255, 255, 255), stroke_width=5, stroke_fill=(150, 20, 20))
    centred(d, 958, 'ROAD MAPS $2  -  ASK AT THE TILL', 44, (40, 30, 20), 1024)
    return aged(im, 6)


def poster(lines, paper, size=(256, 256)):
    im, d = sheet(*size, paper)
    for y, text, height, colour in lines:
        centred(d, y, text, height, colour, size[0])
    d.rectangle((2, 2, size[0] - 3, size[1] - 3), outline=(60, 45, 35), width=3)
    return aged(im)


def flecked(base, fleck):
    """A painted or metal surface: soft flecks between two colours, without lines that would look like ribs."""
    mix = Image.fromarray(np.random.default_rng(1).integers(0, 150, (32, 32)).astype(np.uint8)).resize((64, 64), Image.BICUBIC)
    return Image.composite(Image.new('RGB', (64, 64), fleck), Image.new('RGB', (64, 64), base), mix)


def price_board():
    im, d = sheet(256, 128, (25, 30, 35))
    centred(d, 4, 'XOOMER', 30, (220, 40, 35), 256, 'impact.ttf')
    for i, (name, price) in enumerate((('REGULAR', '1.09'), ('PREMIUM', '1.29'), ('DIESEL', '1.17'))):
        d.text((24, 44 + 27 * i), name, font=font(20), fill=(235, 235, 220))
        d.text((170, 44 + 27 * i), '$' + price, font=font(20), fill=(255, 200, 60))
    return im


PLAIN = ('tb_red', 'tb_steel', 'tb_dark', 'tb_lamp', 'tb_white')
for name, picture in (
        ('tb_mags', magazines()), ('tb_map', road_map()), 
        ('tb_prices', price_board()),
        ('tb_smoke', poster([(30, 'NO SMOKING', 36, (170, 25, 20)), (100, 'STOP YOUR ENGINE', 30, (20, 20, 20)),
                             (160, 'AT THE PUMPS', 30, (20, 20, 20))], (240, 235, 215))),
        ('tb_lift', poster([(14, 'SHOPLIFTERS', 36, (20, 20, 20)), (70, 'WILL BE', 30, (20, 20, 20)), (118, 'INTRODUCED', 36, (170, 25, 20)),
                            (168, 'TO MY', 30, (20, 20, 20)), (208, 'SHOTGUN', 38, (20, 20, 20))], (245, 215, 70))),
        ('tb_coffee', poster([(6, 'FRESH COFFEE', 34, (250, 235, 200)), (50, '50c', 40, (255, 205, 80)), (100, 'CUPS AT THE TILL', 18, (230, 220, 200))],
                             (95, 55, 30), (256, 128))),
        ('tb_open', poster([(6, 'OPEN', 46, (250, 250, 240))], (190, 30, 30), (128, 64))),
        ('tb_closed', poster([(8, 'CLOSED', 34, (240, 240, 235))], (40, 45, 55), (128, 64))),
        ('tb_staff', poster([(4, 'BACK EXIT', 28, (240, 240, 235)), (36, 'STAFF ONLY', 20, (240, 240, 235))], (35, 100, 55), (256, 64))),
        ('tb_xoom', poster([(2, 'XOOMER', 26, (230, 40, 30)), (32, 'MOTOR OIL', 14, (240, 240, 230)), (60, '10W-40', 16, (250, 200, 50))],
                           (25, 25, 30), (128, 128))),
        ('tb_ice', poster([(8, 'FIREWOOD $3', 34, (30, 25, 20))], (200, 160, 100), (256, 64))),
        ('tb_red', flecked((175, 35, 30), (150, 28, 25))), ('tb_steel', flecked((150, 154, 158), (140, 144, 148))),
        ('tb_dark', flecked((48, 50, 54), (42, 44, 48))), ('tb_lamp', flecked((255, 255, 245), (250, 250, 238))),
        ('tb_white', flecked((226, 224, 214), (220, 218, 208))), ):
    p.texture(name, picture, plain=name in PLAIN)
for name, archive in (('slated', 'shopping'), ('ws_stationfloor', 'genintint711_1'), ('cj_white_wall2', 'genintint711_1'), ('cj_lightwood', 'shopping'),
                      ('sh_tins2', 'new_cabinets2'), ('cereal3', 'new_cabinets2'), ('powder1_2', 'new_cabinets2'), ('jarsss1', 'new_cabinets3'),
                      ('cj_sweets', 'cj_commercial'), ('sm_redwood_bark', 'gta_tree_boak'), ('a51_glass', 'a51_alpha')):
    p.texture(name, like=(archive, name), plain=name in ('sm_redwood_bark', 'slated', 'ws_stationfloor', 'cj_white_wall2', 'cj_lightwood'))
sets.glass(p)  # clear glass, not the wavy one of the game

# ---------------------------------------------------------------- shapes


class Model:
    """Faces and collision boxes of one model of ours, all in the frame of the building."""

    def __init__(self):
        self.faces, self.boxes = {}, []

    def panel(self, corner, right, up, texture, uv=(0, 0, 1, 1), light=1.0, glow=False):
        """A rectangle seen by someone for whom `right` goes to the right: texts are never mirrored.
        uv: how often the texture repeats, as (u0, v0, u1, v1) with v0 at the top."""
        c, r, u = (np.asarray(a, float) for a in (corner, right, up))
        u0, v0, u1, v1 = uv
        self.faces.setdefault(texture, []).append(((c, c + r, c + r + u, c + u), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)),
                                                   np.cross(r, u) / np.linalg.norm(np.cross(r, u)), light, glow))

    def box(self, low, high, texture, solid=False, per=None, light=1.0, faces='-x +x -y +y +z -z', glow=False, **special):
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
                    k = light * (0.86 + 0.14 * min(1, max(0, (c[2] - F) / (C - F))))
                    day.append(np.clip(np.array((182, 178, 168)) * k, 0, 255) if not glow else (255, 255, 250))
                    night.append(np.clip(np.array((160, 146, 122)) * k, 0, 255) if not glow else (250, 240, 205))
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


def game(number, x, y, z, yaw=0):
    """A model of the game with the middle of its outline at (x, y) and its lowest point at z, turned by yaw degrees."""
    thing = p.add(number, (0, 0, 0))
    a = math.radians(yaw)
    turn = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
    v = np.vstack([q.v for q in thing.parts]) @ turn
    middle = (v.min(0) + v.max(0)) / 2
    thing.rows = turn @ building.rows
    thing.position = p.world((x - middle[0], y - middle[1], z - v[:, 2].min()))[0]
    return thing


# ---------------------------------------------------------------- the shell of the room

shell = Model()
R, H = 2 * X, C - F
# Holes as (from, to, bottom, top), measured along the wall from the left of someone who looks at it.
front_holes = [(X - FRONT_WINDOW[1], X - FRONT_WINDOW[0], GLASS[0] - F, GLASS[1] - F), (X - FRONT_DOOR[1], X - FRONT_DOOR[0], -1, FRONT_DOOR[2] - F)]
back_holes = [(BACK_DOOR[0] + X, BACK_DOOR[1] + X, -1, BACK_DOOR[2] - F), (TOILET_DOOR[0] + X, TOILET_DOOR[1] + X, -1, TOILET_DOOR[2] - F)]
side_holes = [(SIDE_WINDOW[0] + Y, SIDE_WINDOW[1] + Y, GLASS[0] - F, GLASS[1] - F)]


def lined(corner, right, holes):
    """A wall seen from inside: planks below, a red rail, white above."""
    for low, high, texture, per in ((F, 0.66, 'slated', 1.1), (0.66, 0.72, 'tb_red', 1.0), (0.72, C, 'cj_white_wall2', 1.6)):
        part = [(a, b, c + F - low, d + F - low) for a, b, c, d in holes]
        shell.wall((corner[0], corner[1], low), right, (0, 0, high - low), texture, part, per)


lined((X, -Y), (-R, 0, 0), front_holes)         # front wall
lined((-X, Y), (R, 0, 0), back_holes)           # back wall
lined((-X, -Y), (0, 2 * Y, 0), side_holes)     # left wall
lined((X, Y), (0, -2 * Y, 0), [(Y - PUMPS[1], Y - PUMPS[0], PUMPS[2] - F, PUMPS[3] - F)])   # right wall, with the pay window
shell.wall((-X, -Y, F), (R, 0, 0), (0, 2 * Y, 0), 'ws_stationfloor', per=1.5, light=0.95)
shell.wall((-X, Y, C), (R, 0, 0), (0, -2 * Y, 0), 'cj_white_wall2', per=2.0, light=0.9)
shell.solid((-X, -Y, 0.0), (X, Y, F))
# The two walls of the toilet: a face on each side and the open end.
lined((WC_X, Y), (0, WC_Y - Y, 0), [])                          # seen from the shop, facing +x
lined((WC_X + 0.08, WC_Y + 0.08), (0, Y - WC_Y - 0.08, 0), [])  # seen from the toilet
lined((WC_X, WC_Y), (X - WC_X, 0, 0), [])                       # seen from behind the counter
lined((X, WC_Y + 0.08), (WC_X + 0.08 - X, 0, 0), [])            # seen from the toilet
shell.solid((WC_X, WC_Y, F), (WC_X + 0.08, Y, C))
shell.solid((WC_X, WC_Y, F), (X, WC_Y + 0.08, C))
# Two ceiling lamps with tubes, and one in the toilet.
for x, y, length in ((-2.7, 0.0, 1.3), (0.6, -0.1, 1.3), (3.2, -0.9, 0.9), (3.15, 0.75, 0.5)):
    shell.box((x - length / 2, y - 0.14, C - 0.07), (x + length / 2, y + 0.14, C), 'tb_steel', faces='-x +x -y +y')
    shell.box((x - length / 2 + 0.03, y - 0.11, C - 0.085), (x + length / 2 - 0.03, y + 0.11, C - 0.06), 'tb_lamp', faces='-z -x +x -y +y', glow=True)
# Frames around the doors. They close the few centimetres between the door and the opening of the painted door.
DOORWAYS = ((FRONT_DOOR, -1.75, -Y, -1.50, -0.51, 2.10), (BACK_DOOR, Y, 1.75, -0.215, 0.735, 2.40), (TOILET_DOOR, Y, 1.75, 2.295, 3.255, 2.40))
for (x0, x1, top), y0, y1, from_x, to_x, frame_top in DOORWAYS:
    out_y, facing = (y0, 1) if y0 < 0 else (y1, -1)
    for a, b, c, d in ((from_x, x0, F - 0.06, frame_top), (x1, to_x, F - 0.06, frame_top)):
        shell.panel((a, out_y, c) if facing > 0 else (b, out_y, c), ((b - a) * facing, 0, 0), (0, 0, d - c), 'tb_steel', light=0.8)

    if frame_top > top + 0.01:   # the head of the frame
        shell.panel((x0, out_y, top) if facing > 0 else (x1, out_y, top), ((x1 - x0) * facing, 0, 0), (0, 0, frame_top - top), 'tb_steel', light=0.8)
    # The step under the door, so that the wall is closed down to the ground.
    shell.panel((from_x, out_y, 0.0) if facing > 0 else (to_x, out_y, 0.0), ((to_x - from_x) * facing, 0, 0), (0, 0, F - 0.005), 'tb_steel', light=0.6)

# Window frames: they fill the thickness of the wall around each window.
WINDOWS = (((FRONT_WINDOW[0], -1.75, GLASS[0]), (FRONT_WINDOW[1], -Y, GLASS[1]), 1), ((-4.5, SIDE_WINDOW[0], GLASS[0]), (-X, SIDE_WINDOW[1], GLASS[1]), 0),
           ((X, PUMPS[0], PUMPS[2]), (4.5, PUMPS[1], PUMPS[3]), 0))
linings = [cut.frame(low, high, axis, 'tb_white') for low, high, axis in WINDOWS]
for (x0, x1, top), y0, y1, *_ in DOORWAYS:
    linings.append(cut.frame((x0, y0, F - 0.005), (x1, y1, top), 1, 'tb_steel'))
# Bars in the windows: two posts in front, one at the side, and the OPEN sign that the painted window had.
for x in (-3.45, -2.58):
    shell.box((x - 0.025, -1.69, GLASS[0]), (x + 0.025, -1.64, GLASS[1]), 'tb_steel')
shell.box((-4.48, -0.355, GLASS[0]), (-4.43, -0.305, GLASS[1]), 'tb_steel')
shell.panel((-2.45, -1.66, 1.62), (0.42, 0, 0), (0, 0, 0.21), 'tb_open', glow=False, light=1.3)          # from the street
shell.panel((-2.03, -1.655, 1.62), (-0.42, 0, 0), (0, 0, 0.21), 'tb_closed', light=0.9)                  # its other side
# A steel frame and a sill around the new pay window, outside.
for y0, y1, z0, z1, out in ((PUMPS[0] - 0.06, PUMPS[0], PUMPS[2], PUMPS[3], 4.53), (PUMPS[1], PUMPS[1] + 0.06, PUMPS[2], PUMPS[3], 4.53),
                            (PUMPS[0] - 0.06, PUMPS[1] + 0.06, PUMPS[3], PUMPS[3] + 0.06, 4.53), (PUMPS[0] - 0.1, PUMPS[1] + 0.1, PUMPS[2] - 0.07, PUMPS[2], 4.62)):
    shell.box((4.505, y0, z0), (out, y1, z1), 'tb_steel', faces='+x -y +y +z -z')
# Posters on the walls, 2 cm in front of them.
shell.panel((WC_X - 0.02, 1.25, 0.95), (0, -1.15, 0), (0, 0, 1.15), 'tb_map')                            # map, on the toilet wall
shell.panel((2.28, -Y + 0.02, 1.62), (-0.66, 0, 0), (0, 0, 0.33), 'tb_prices')                           # by the till
shell.panel((2.1, WC_Y - 0.02, 1.40), (0.72, 0, 0), (0, 0, 0.72), 'tb_lift')
shell.panel((0.55, -Y + 0.02, 1.62), (-0.62, 0, 0), (0, 0, 0.62), 'tb_smoke')
shell.panel((-1.9, Y - 0.02, 2.14), (0.5, 0, 0), (0, 0, 0.25), 'tb_coffee')
shell.panel((-0.10, Y - 0.02, 2.22), (0.72, 0, 0), (0, 0, 0.17), 'tb_staff')
# Mirror and towel box over the sink.
shell.box((2.55, WC_Y + 0.08, 1.35), (2.95, WC_Y + 0.11, 1.95), 'tb_dark', north='tb_steel', faces='-x +x +y +z -z')
shell.box((3.2, WC_Y + 0.08, 1.2), (3.45, WC_Y + 0.2, 1.55), 'tb_white', faces='-x +x +y +z -z')
shell_thing = shell.make()
shell_thing.parts += linings

# ---------------------------------------------------------------- the glass

glass = Model()
for x0, x1 in ((FRONT_WINDOW[0], FRONT_WINDOW[1]),):
    glass.panel((x0, -1.665, GLASS[0]), (x1 - x0, 0, 0), (0, 0, GLASS[1] - GLASS[0]), 'a51_glass', light=1.1)
glass.panel((-4.455, SIDE_WINDOW[1], GLASS[0]), (0, SIDE_WINDOW[0] - SIDE_WINDOW[1], 0), (0, 0, GLASS[1] - GLASS[0]), 'a51_glass', light=1.1)
glass.solid((FRONT_WINDOW[0], -1.69, GLASS[0]), (FRONT_WINDOW[1], -1.64, GLASS[1]))
glass.panel((4.455, PUMPS[0], PUMPS[2]), (0, PUMPS[1] - PUMPS[0], 0), (0, 0, PUMPS[3] - PUMPS[2]), 'a51_glass', light=1.1)
glass.solid((4.43, PUMPS[0], PUMPS[2]), (4.47, PUMPS[1], PUMPS[3]))
glass.solid((-4.47, SIDE_WINDOW[0], GLASS[0]), (-4.43, SIDE_WINDOW[1], GLASS[1]))
glass.make(0x200004)  # seen from both sides, and drawn last

# ---------------------------------------------------------------- furniture

# The cooler with two glass doors, on the back wall.
m = Model()
m.box((-4.28, 1.0, F), (-2.15, Y - 0.01, 2.2), 'tb_white', solid=True, faces='-x +x +z')
m.box((-4.28, 1.0, F), (-2.15, Y - 0.01, 0.28), 'tb_dark', faces='-y')
m.box((-4.28, 1.0, 1.98), (-2.15, Y - 0.01, 2.2), 'tb_red', faces='-y')
# Inside: a white back and sides, and four boards with bottles behind each door.
m.panel((-4.25, Y - 0.02, 0.28), (2.07, 0, 0), (0, 0, 1.7), 'tb_white', light=1.35)
m.panel((-4.25, 1.02, 0.28), (0, Y - 1.04, 0), (0, 0, 1.7), 'tb_white', light=1.2)
m.panel((-2.18, Y - 0.02, 0.28), (0, 1.04 - Y, 0), (0, 0, 1.7), 'tb_white', light=1.2)
for z in (0.28, 0.70, 1.12, 1.54):
    m.box((-4.25, 1.04, z), (-2.18, Y - 0.02, z + 0.015), 'tb_steel', faces='-y +z')
for x in (-3.73, -2.70):
    sets.drinks(p, (x, 1.10, 0), 270, 0.96, (0.295, 0.715, 1.135, 1.555), seed=int(-10 * x))
for x in (-4.25, -3.215, -2.18):
    m.box((x - 0.03, 0.985, 0.28), (x + 0.03, 1.02, 1.98), 'tb_steel', faces='-x +x -y')
for x in (-3.29, -3.14):
    m.box((x - 0.012, 0.95, 0.95), (x + 0.012, 0.975, 1.35), 'tb_dark')
m.make()


def goods(row, x0, x1, y_face, facing, z, kinds, room=0.3):
    """Rows of packets on a shelf from x0 to x1, with their fronts at y_face. facing: -1 for fronts towards -y."""
    x = x0
    for k in range(20):
        x = sets._own_row(row, kinds[k % len(kinds)], x, x1, y_face, z, room, -facing, 0.05, back=True)
        if x > x1:
            break


def closed_packet(kind, label, x, front, z, inward, scale=1.0):
    """A packet that is closed all round, for a shelf that people see from all sides: its picture on the front, its colour
    on the back, the sides and the top. It has the outline of its kind."""
    width, height, depth, style, _ = sets.OWN_GOODS[kind]
    half, height, back = width / 2, height * scale, front + inward * depth
    cell = np.array((label, list(sets.OWN_GOODS).index(kind))) * sets.CELL
    plain = tuple((cell + (3, sets.CELL / 2)) / (8 * sets.CELL))
    narrow, slope = {'jar': (0.7, 0.82), 'loaf': (0.6, 0.6), 'bag': (0.75, 0.8)}.get(style, (1.0, 1.0))
    low = 0.82 if style == 'bag' else 1.0
    if style == 'bottle':  # the body and the neck
        outlines = [[(-half, 0), (half, 0), (half, 0.68 * height), (0.35 * half, 0.84 * height), (-0.35 * half, 0.84 * height),
                     (-half, 0.68 * height)],
                    [(-0.35 * half, 0.84 * height), (0.35 * half, 0.84 * height), (0.35 * half, height), (-0.35 * half, height)]]
    elif narrow < 1:
        outlines = [[(-low * half, 0), (low * half, 0), (half, slope * height), (narrow * half, height), (-narrow * half, height),
                     (-half, slope * height)]]
    else:
        outlines = [[(-half, 0), (half, 0), (half, height), (-half, height)]]
    for outline in outlines:
        at = lambda y: [(x + inward * dx, y, z + dz) for dx, dz in outline]
        row.mesh.face(at(front), (0, -inward, 0), sets.SHEET,
                      uv=[tuple((cell + 1 + np.array((dx / width + 0.5, 1 - dz / height)) * (sets.CELL - 2)) / (8 * sets.CELL))
                          for dx, dz in outline])
        row.mesh.face(at(back), (0, inward, 0), sets.SHEET, uv=[plain] * len(outline))
        for k in range(1, len(outline)):  # every edge but the lower one, which stands on the board
            (ax, az), (bx, bz) = outline[k], outline[(k + 1) % len(outline)]
            row.mesh.face([(x + inward * ax, front, z + az), (x + inward * bx, front, z + bz),
                           (x + inward * bx, back, z + bz), (x + inward * ax, back, z + az)],
                          (inward * (bz - az), 0, ax - bx), sets.SHEET, uv=[plain] * 4)


def closed_goods(x0, x1, y_face, facing, z, kinds, room=0.3):
    """Like goods(), with packets that are closed all round. Tins are two high where there is room."""
    x = x0
    for k in range(20):
        kind = kinds[k % len(kinds)]
        width, height = sets.OWN_GOODS[kind][:2]
        label, scale = row.random.randrange(len(sets.OWN_GOODS[kind][4])), min(1.0, room / height)
        count = max(1, int((x1 - x0 + 0.01) / (width + 0.008))) if k == 0 and len(kinds) == 1 else 3
        for n in range(count):
            if x + width > x1:
                return
            closed_packet(kind, label, x + width / 2, y_face, z, -facing, scale)
            if kind == 'soup' and 2 * height <= room:
                closed_packet(kind, label, x + width / 2, y_face, z + height, -facing)
            x += width + 0.008
        x += 0.04


# A low double shelf in the middle, low enough to see over it.
m = Model()
m.box((-3.3, -0.12, F), (-1.9, -0.08, 1.38), 'tb_steel', faces='-x +x -y +y +z')
row = sets.Set(p, 'booth goods', (0, 0, 0), 270, 5)  # turned like this, a set has the coordinates of the building
for z, front, back in ((0.18, ('cleaning', 'paper'), ('preserves',)), (0.58, ('bread',), ('soup',)), (0.98, ('sweets',), ('preserves', 'sweets'))):
    m.box((-3.3, -0.36, z - 0.04), (-1.9, 0.16, z), 'tb_steel', faces='-x +x -y +y +z -z')
    closed_goods(-3.27, -1.93, -0.33, -1, z, front)
    closed_goods(-3.27, -1.93, 0.13, 1, z, back)
m.box((-3.3, -0.36, F), (-1.9, 0.16, 0.14), 'tb_dark')


def carton(x, kind, label):
    """A closed packet on top of the shelf, with its picture on both long sides."""
    cell = np.array((label, list(sets.OWN_GOODS).index(kind))) * sets.CELL
    plain = [tuple((cell + (3, sets.CELL / 2)) / (8 * sets.CELL))] * 4
    u0, v0 = (cell + 1) / (8 * sets.CELL)
    u1, v1 = (cell + sets.CELL - 1) / (8 * sets.CELL)
    x0, x1, y0, y1, z0, z1 = x, x + 0.13, -0.2, -0.02, 1.38, 1.55
    for y, a, b, out in ((y0, x0, x1, -1), (y1, x1, x0, 1)):
        row.mesh.face([(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)], (0, out, 0), sets.SHEET,
                      uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])
    for side, out in ((x0, -1), (x1, 1)):
        row.mesh.face([(side, y0, z0), (side, y1, z0), (side, y1, z1), (side, y0, z1)], (out, 0, 0), sets.SHEET, uv=plain)
    row.mesh.face([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1), sets.SHEET, uv=plain)


m.box((-3.3, -0.22, 1.34), (-1.9, 0.0, 1.38), 'tb_steel', faces='-x +x -y +y +z -z')  # the top of the shelf
for i, (kind, label) in enumerate((('soup', 1), ('sweets', 0), ('soup', 4))):
    for k in range(3):
        carton(-3.22 + 0.43 * i + 0.14 * k, kind, label)
m.solid((-3.3, -0.36, F), (-1.9, 0.16, 1.38))
m.make()

# Snacks and cans along the front wall, right of the door.
m = Model()
m.box((-0.2, -Y + 0.01, F), (1.6, -Y + 0.05, 0.98), 'tb_steel', faces='-x +x +y +z')
for z, kinds in ((0.14, ('sweets',)), (0.56, ('soup', 'preserves'))):
    m.box((-0.2, -Y + 0.01, z - 0.04), (1.6, -1.22, z), 'tb_steel', faces='-x +x +y +z -z')
    goods(row, -0.17, 1.57, -1.25, 1, z, kinds, 0.32)
m.box((-0.2, -Y + 0.01, F), (1.6, -1.22, 0.10), 'tb_dark')
m.solid((-0.2, -Y, F), (1.6, -1.22, 0.98))
m.make()

row.mesh.make()

# Coffee on the back wall, between the cooler and the back door.
m = Model()
m.box((-1.95, 1.07, F), (-0.45, Y - 0.01, 0.92), 'cj_lightwood', solid=True, per=1.0, faces='-x +x -y')
m.box((-1.98, 1.03, 0.92), (-0.42, Y - 0.01, 0.97), 'tb_dark')
for x in (-1.45, -0.95):
    m.box((x - 0.005, 1.055, F + 0.08), (x + 0.005, 1.07, 0.86), 'tb_dark', faces='-y')
for i, x in enumerate((-0.82, -0.72, -0.62)):
    sets.cup(p, (x, 1.23, 0.97), seed=i)
m.box((-1.15, 1.22, 0.97), (-1.02, 1.35, 1.2), 'tb_red', top='tb_white')     # sugar
m.make()

# Magazines and road maps.
m = Model()
m.box((0.86, 1.28, F), (1.86, Y - 0.01, 0.50), 'cj_lightwood', per=1.0, faces='-x +x -y +z')
m.box((0.86, 1.46, 0.50), (1.86, Y - 0.01, 1.5), 'cj_lightwood', per=1.0, faces='-x +x -y +z')
m.panel((0.89, 1.445, 0.52), (0.94, 0, 0), (0, 0, 0.96), 'tb_mags', light=1.1)
m.box((0.86, 1.34, 0.50), (1.86, 1.37, 0.56), 'tb_steel')
m.solid((0.86, 1.28, F), (1.86, Y, 1.5))
m.make()

# The counter with the till, and the cigarettes behind the cashier.
m = Model()
m.box((2.35, -Y + 0.01, F), (2.85, -0.94, 1.02), 'slated', per=0.9, faces='-x +x +y')
m.box((2.30, -Y + 0.01, 1.02), (2.88, -0.90, 1.08), 'tb_red', top='cj_lightwood')
m.panel((2.335, -1.02, 0.38), (0, -0.46, 0), (0, 0, 0.42), 'tb_xoom')
for i, texture in enumerate(('cj_sweets', 'powder1_2')):
    y = -1.12 - 0.2 * i
    m.box((2.38, y, 1.08), (2.56, y + 0.18, 1.20), texture)
m.box((2.55, -1.50, 1.08), (2.78, -1.32, 1.22), 'tb_dark')                    # a radio
m.box((2.60, -1.45, 1.22), (2.61, -1.44, 1.55), 'tb_steel')
m.solid((2.35, -Y, F), (2.85, -0.92, 1.08))
m.box((3.98, -1.45, F), (X - 0.01, -0.25, 0.95), 'slated', per=0.9, faces='-x -y +y +z', top='tb_red', solid=True)
for z in (1.08, 1.47, 1.86):
    m.panel((2.95, WC_Y - 0.04, z + 0.02), (1.3, 0, 0), (0, 0, 0.35), 'cj_sweets', (0, 0, 2, 1), light=1.5)
    m.box((2.95, WC_Y - 0.10, z - 0.01), (4.25, WC_Y - 0.04, z + 0.02), 'tb_steel', faces='-x +x -y +z -z')
m.box((2.92, WC_Y - 0.04, 1.04), (4.28, WC_Y - 0.01, 2.27), 'tb_dark', faces='-x +x +z -z')
m.make()

# Below the windows: motor oil at the side, firewood in front.
m = Model()
m.box((-X + 0.01, -1.15, F), (-4.0, 0.45, 0.16), 'tb_steel', faces='+x -y +y +z')
for level, count in enumerate((7, 5, 3)):
    for i in range(count):
        y = -1.10 + 0.22 * i + 0.22 * level
        m.box((-4.26, y, 0.16 + 0.17 * level), (-4.06, y + 0.17, 0.32 + 0.17 * level), 'tb_dark', east='tb_xoom', top='tb_steel')
m.solid((-X, -1.15, F), (-4.0, 0.45, 0.67))
for level, count in enumerate((5, 4)):
    for i in range(count):
        x = -3.55 + 0.25 * i + 0.12 * level
        m.box((x, -1.54, F + 0.2 * level), (x + 0.22, -1.32, F + 0.19 + 0.2 * level), 'sm_redwood_bark', south='cj_lightwood', north='cj_lightwood')
m.panel((-2.55, -1.31, 0.13), (-0.72, 0, 0), (0, 0, 0.18), 'tb_ice')
m.solid((-3.55, -1.54, F), (-2.3, -1.32, 0.45))
m.make()

game(2369, 2.6, -1.15, 1.08, -90)     # the till, its keys to the cashier
game(2500, -1.62, 1.3, 0.97)          # the coffee machine
game(2514, 4.0, 0.78, F, -90)         # the toilet
game(2518, 2.75, WC_Y + 0.33, 0.50, 180)   # the sink
game(1778, 3.65, 1.3, F, 180)         # mop and bucket

# ---------------------------------------------------------------- the building

FRONT_HOLE = ((FRONT_DOOR[0], -1.80, 0.02), (FRONT_DOOR[1], -1.60, FRONT_DOOR[2]))
HOLES = [((-0.212, 1.70, 0.004), (0.732, 1.80, 2.40)), ((2.298, 1.70, 0.004), (3.252, 1.80, 2.40)),
         ((FRONT_WINDOW[0], -1.80, GLASS[0]), (FRONT_WINDOW[1], -1.70, GLASS[1])), ((-4.6, SIDE_WINDOW[0], GLASS[0]), (-4.4, SIDE_WINDOW[1], GLASS[1])),
         ((4.4, PUMPS[0], PUMPS[2]), (4.6, PUMPS[1], PUMPS[3])),
         FRONT_HOLE]
parts = []
for q in building.parts:
    # The painted doors go, with the sides of the recess of the front door.
    gone = []
    for i, f in enumerate(q.t):
        v = q.v[f]
        recess = q.texture(i) == 'des_adobewall3' and v[:, 1].max() < -1.6 and v[:, 1].min() > -1.76 and np.ptp(v[:, 1]) > 0.05
        if q.texture(i) in ('sw_door17', 'alleydoor3') or recess:
            gone.append(i)
    q = q.keep([i for i in range(len(q.t)) if i not in gone])
    for low, high in HOLES:
        q = cut.part(q, low, high)
    parts.append(q)

# The booth was one solid block. Now it has walls with doors, a floor and a roof that people can stand on.
old = building.collision
block = next(b for b in old.boxes if abs(b[5] - 2.6) < 0.05)
solid = col.Collision(old.name, old.model)
solid.boxes = [b for b in old.boxes if b != block]
solid.spheres = list(old.spheres)
if len(old.t):
    solid.add(old.v, old.t, old.mat, old.light)


def block_of(x0, y0, z0, x1, y1, z1):
    solid.boxes.append((x0, y0, z0, x1, y1, z1) + tuple(block[6:]))


def run(y0, y1, gaps):
    """A wall along x with door gaps (from, to, top)."""
    at = -4.5
    for a, b, top in gaps:
        block_of(at, y0, 0, a, y1, 2.6)
        block_of(a, y0, top, b, y1, 2.6)
        at = b
    block_of(at, y0, 0, 4.5, y1, 2.6)


run(-1.75, -Y, [(-1.51, -0.50, 2.12)])
run(Y, 1.75, [BACK_DOOR, TOILET_DOOR])
block_of(-4.5, -Y, 0, -X, Y, 2.6)
block_of(X, -Y, 0, 4.5, Y, 2.6)
block_of(-4.5, -1.75, C, 4.5, 1.75, 2.6)
for q in building.parts:
    roof = [i for i in range(len(q.t)) if q.texture(i) == 'shingles5']
    if roof:
        solid.add_faces(q.v, q.t[roof], block[6])
p.change_building(parts, solid)

# Outside the two back doors, so that people know which one is the toilet.
p.texture('tb_wc', poster([(8, 'TOILET', 40, (240, 240, 235))], (35, 60, 120), (256, 64)))
outside = Model()
outside.panel((2.19, 1.775, 1.5), (-0.56, 0, 0), (0, 0, 0.14), 'tb_wc')
outside.panel((1.40, 1.775, 1.5), (-0.56, 0, 0), (0, 0, 0.14), 'tb_staff')
p.wall_sign(outside.parts(), (0, 0, 0), name='ar_tb_signs')

# The doors: glass with wire for the shop, steel for the back. All swing.
FRONT_AT, BACK_AT, TOILET_AT = (-1.505, -1.62, 0.02), (-0.215, 1.65, F), (2.30, 1.65, F)
p.add(15655, FRONT_AT)
steel = [p.door('steel', at_) for at_ in (BACK_AT, TOILET_AT)]

# ---------------------------------------------------------------- the shop

p.remove_door('X7_11S', -1623.594, -2693.349)

at = lambda x, y, z=F: p.world((x, y, z))[0]
corners = np.array([at(x, y) for x in (-X, X) for y in (-Y, Y)])
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*corners.min(0)[:2], GROUND - 0.5, *corners.max(0)[:2], GROUND + 3.2)


def heading(dx, dy):
    """The heading of the game for a direction in the frame of the building."""
    v = np.array((dx, dy, 0.0)) @ building.rows
    return round(math.degrees(math.atan2(-v[0], v[1]))) % 360


ped = lambda x, y: '%.2f,%.2f,%.2f' % tuple(at(x, y, F + 1.0))
CASHIER = (3.4, -0.98)
# Both are always there. model, place in the building, the way they look, animation
CROWD = [(161, CASHIER, (-1, 0), 'INT_SHOP, shop_cashier'),
         (202, (-2.6, 0.58), (0, -1), 'INT_SHOP, shop_lookA')]     # a driver who looks at the middle shelf
p.ini = '''[Indoor.TruckStopBooth]
Box=%s
NameText=Xoomer
Audio=seven11
Sky=4
Windows=1
Street=1

[Crowd.TruckStopBooth]
Center=%.1f,%.1f,%.1f
%s

[SwingDoors.TruckStopBooth]
Door1=15655, %.3f,%.3f,%.3f, -90,90
''' % ((box,) + tuple(at(0, 0, 1.0)) +
       ('\n'.join('Ped%d=%d, %s, %d\nPed%dAnim=%s' % (i + 1, model, ped(*spot), heading(*look), i + 1, anim)
                  for i, (model, spot, look, anim) in enumerate(CROWD)),) +
       tuple(at(*FRONT_AT)))

# ---------------------------------------------------------------- what must work

p.street = at(-1.0, -3.0, 0.3)
p.opening((FRONT_DOOR[0], -1.75, F - 0.005), (FRONT_DOOR[1], -Y, FRONT_DOOR[2]))
p.opening((BACK_DOOR[0], Y, F - 0.005), (BACK_DOOR[1], 1.75, BACK_DOOR[2]))
p.opening((TOILET_DOOR[0], Y, F - 0.005), (TOILET_DOOR[1], 1.75, TOILET_DOOR[2]))
p.opening(*WINDOWS[0][:2])
p.opening(*WINDOWS[1][:2], axis=0)
p.opening(*WINDOWS[2][:2], axis=0)
p.goals = {name: at(x, y, F + 0.3) for name, x, y in (
    ('inside the front door', -1.0, -0.8), ('in front of the till', 1.9, -0.98), ('the cashier', *CASHIER), ('the cooler', -3.2, 0.62),
    ('the far window', -3.6, -0.75), ('the coffee', -1.2, 0.65), ('the back door', 0.25, 0.9), ('the toilet', 2.9, 0.8),
    ('behind the booth', 0.25, 2.7), ('outside the toilet', 2.8, 2.7))}
EYES = [at(x, y, z) for x, y, z in ((-1.0, -0.7, 1.7), (-3.4, -0.8, 1.7), (-3.4, 0.6, 1.7), (-0.4, 0.3, 1.7), (1.4, -0.5, 1.7), (1.4, 0.8, 1.7),
                                    (3.4, -0.9, 1.7), (2.8, 0.8, 1.7), (0.25, 0.8, 1.7))]
DOORS = ('osa_bdp_door', 'osa_lspd_mdoor', steel[0].name)


def view(eye, target, size=(800, 450), fov=75, things=None, **kw):
    return scene.picture(things or p.things(), at(*eye), at(*target), size, fov, **kw)


def save_sheet(path, views, size):
    out = Image.new('RGB', (size[0] * 2, size[1] * ((len(views) + 1) // 2)))
    for i, v in enumerate(views):
        out.paste(v, (size[0] * (i % 2), size[1] * (i // 2)))
    out.save(path + '.tmp.png')
    os.replace(path + '.tmp.png', path)


OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'TruckStopBooth')


def progress():
    os.makedirs(OUT, exist_ok=True)
    save_sheet(os.path.join(OUT, 'progress.png'), [
        view((-6.5, -9.5, 2.4), (-0.8, 0, 1.3)), view((10.5, -5.5, 2.4), (3.5, -0.6, 1.3), fov=65),
        view((-1.0, -1.3, 1.85), (3.0, -0.5, 1.0), fov=90), view((0.6, -1.1, 2.0), (-3.2, 0.5, 0.8), fov=90)], (800, 450))


if __name__ == '__main__':
    if 'progress' in sys.argv:
        progress()
        sys.exit()
    problems = p.check(EYES, DOORS)
    print('\n'.join(problems) or 'every check passed')
    print(p.save())
    save_sheet(os.path.join(OUT, 'views.png'), [
        view((-6.5, -9.5, 2.4), (-0.8, 0, 1.3)), view((3.0, 9.0, 2.4), (0.5, 0, 1.2), fov=65),
        view((-1.0, -1.35, 1.75), (3.0, -0.4, 1.0), fov=90), view((0.6, -1.1, 2.0), (-3.2, 0.5, 0.8), fov=90),
        view((-3.8, -0.8, 1.8), (0.5, -0.2, 1.1), fov=90), view((-2.6, 0.7, 1.75), (-2.6, -2.0, 1.2), fov=90),
        view((1.2, 0.2, 1.7), (-0.2, -2.0, 1.1), fov=90), view((-0.8, -1.0, 1.7), (1.0, 1.8, 1.2), fov=90),
        view((2.2, 0.25, 2.3), (3.7, 1.3, 0.5), fov=100), view((2.0, -1.3, 2.1), (4.3, -0.6, 1.1), fov=90),
        view((0, -0.5, 17), (0, 0, 0), fov=50), view((0, -0.5, 17), (0, 0, 0), fov=50, cut=GROUND + 1.5, collision=True),
        view((0, -0.5, 17), (0, 0, 0), fov=50, cut=GROUND + 2.4), view((-9, -1, 2.0), (-4, -0.3, 1.2), fov=60),
        view((10.5, -4.5, 2.2), (4, -0.6, 1.2), fov=60), view((3.3, -1.05, 1.75), (14, -4.5, 1.2), fov=80),
        view((1.2, -0.7, 1.9), (3.6, -0.9, 0.9), fov=80), view((3.6, -0.75, 1.95), (1.0, -1.1, 0.8), fov=90)], (800, 450))
    progress()
