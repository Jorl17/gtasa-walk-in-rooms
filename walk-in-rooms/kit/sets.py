"""Reusable sets for walk-in rooms: counters, shelves, a bathroom, windows and more. SETS.md lists them.

Every set is a function of the same form: name(place, at, facing, options..., seed=0).

    at       a point on the floor in the frame of the building, in the middle of the back of the set, usually on a wall
    facing   the direction from `at` into the room, in degrees in the frame of the building: 0 is +x, 90 is +y
    seed     another number moves small things a little, so that two rooms with the same set differ

Inside a set, x goes to the right of someone who looks at the set, y goes towards the back and z goes up. The front of
the set is towards -y, as for the furniture of the game. With a set we add models, collision and furniture to the place,
and we note the floor that people need around it. Check a place with clashes(), which lists sets that are in the way of
each other.

What we build for all the sets of a place goes into one model, and the glass of all windows into a second one, so that
the game has few things to draw and the place uses few model numbers. The furniture of the game stays as it is. The first
'bulb' lamp of a call uses one more number."""
import functools
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

import assets
import col
import dff
import pictures
import scene
import txd

# Textures of the game for the sets: name -> archive.
TEXTURES = {
    'cj_wood1': 'contachou1_lae2', 'metalic_64': 'contachou1_lae2', 'cj_floral': 'contachou1_lae2', 'ab_rug': 'contachou1_lae2',
    'ah_bantisto': 'contachou1_lae2', 'kb_lightshade': 'contachou1_lae2', 'ah_whtcorn': 'contachou1_lae2',
    'cj_painting1': 'contachou1_lae2', 'cj_painting18': 'contachou1_lae2', 'mp_apt1_woodpanel': 'contachou1_lae2',
    'cj_white_wall2': 'genintint711_1', 'ws_stationfloor': 'genintint711_1', 'gun_ceiling3': 'genintint711_1',
    'mp_diner_woodwall': 'rybath', 'mp_apt1_bathfloor1': 'rybath', 'tiletop': 'rybath',
    'mp_cloth_subwall': 'dr_gsnew', 'mp_gs_kitchwall': 'dr_gsnew', 'washapartwall1_256': 'dr_gsnew', 'mp_motel_carpet1': 'dr_gsnew',
    'ah_fitlhskirting': 'svcunthoose', 'ah_pnwainscot12': 'svcunthoose', 'ah_curtains1': 'svcunthoose', 'mcstraps_wall2': 'svcunthoose',
    'sh_tins1': 'new_cabinets2', 'sh_tins2': 'new_cabinets2', 'cereal3': 'new_cabinets2', 'powder1_2': 'new_cabinets2',
    'jarsss1': 'new_cabinets3', 'jarsss2': 'new_cabinets3',
    'washmchne_1': 'lasmall1int2', 'cj_red_leather': 'break_s_bins', 'chrome_tube4': 'cuntcuts', 'chipboard_256128': 'templae2land',
    'ah_wpaper12': 'contachou1_lae2', 'ah_wpaper13': 'contachou1_lae2', 'wallpapkb1': 'contachou1_lae2',
    'ah_yelplnks': 'contachou1_lae2', 'ab_tile4': 'contachou1_lae2', 'cj_black_metal': 'contachou1_lae2',
    'ab_goldpipe': 'contachou1_lae2', 'ah_wrnplnks': 'svcunthoose', 'cj_slatedwood': 'dr_gsnew',
    'concretenewb256': 'dr_gsnew', 'mp_apt1_ceiling': 'rybath', 'whiteceil_int': 'contachou1_lae2',
    'cj_wood_dark': 'break_s_bins', 'marble1': 'break_s_bins', 'bow_bar_top': 'lasmall1int2',
    'des_brick1': 'countryn_gene', 'till1': 'shop_till',
}

# Goods for shelves: name -> (texture, height in metres, depth, width of one repeat of the texture or None for one box).
GOODS = {
    'tins': ('sh_tins1', 0.30, 0.24, 0.55),
    'cans': ('sh_tins2', 0.30, 0.24, 0.55),
    'jars': ('jarsss1', 0.26, 0.22, 0.60),
    'sauces': ('jarsss2', 0.26, 0.22, 0.60),
    'bottles': (None, 0.34, 0.09, 0.45),  # we build round bottles
    'cereal': ('cereal3', 0.32, 0.20, None),
    'soap': ('powder1_2', 0.27, 0.20, None),
    'parcels': ('chipboard_256128', 0.26, 0.30, None),
}
# Our own goods, without brands, all drawn on one sheet: a row for each kind and a picture for each label. A shop chooses its mix.
# name -> (width, height, depth, the shape that _product builds, the labels with their colour and the colour of their letters)
CREAM, BLACK = (245, 238, 215), (35, 30, 30)
OWN_GOODS = {
    'soup': (0.095, 0.12, 0.09, 'can', (('PEA SOUP', (70, 120, 60), CREAM), ('LENTILS', (150, 105, 60), CREAM), ('CORN', (225, 190, 60), BLACK),
             ('FISH', (50, 90, 140), CREAM), ('PEACHES', (230, 160, 90), BLACK), ('MILK', (220, 225, 230), (40, 70, 130)))),
    'preserves': (0.11, 0.16, 0.10, 'jar', (('PICKLES', (105, 135, 50), CREAM), ('HONEY', (200, 140, 30), BLACK), ('PLUM JAM', (85, 35, 80), CREAM),
                  ('OLIVES', (80, 90, 35), CREAM), ('BEETS', (110, 25, 55), CREAM), ('ONIONS', (205, 195, 160), BLACK))),
    'paper': (0.22, 0.22, 0.20, 'box', (('TOILET ROLL', (215, 230, 245), (40, 80, 150)), ('TOWELS', (240, 240, 235), (50, 120, 90)),
              ('TISSUES', (190, 215, 195), BLACK), ('NAPKINS', (240, 215, 225), (130, 50, 90)), ('PLATES', (235, 235, 225), (40, 70, 130)),
              ('CUPS', (200, 210, 235), BLACK))),
    'cleaning': (0.11, 0.28, 0.09, 'bottle', (('BLEACH', (235, 238, 240), (30, 70, 160)), ('GLASS', (80, 165, 200), CREAM),
                 ('FLOORS', (110, 160, 75), CREAM), ('DISHES', (210, 205, 70), BLACK), ('DRAINS', (55, 55, 65), CREAM),
                 ('SOFTENER', (165, 140, 200), BLACK))),
    'tools': (0.26, 0.16, 0.22, 'box', (('HAMMER', (60, 65, 75), (240, 200, 60)), ('PLIERS', (60, 65, 75), (240, 200, 60)),
              ('SAW', (170, 140, 100), BLACK), ('DRILL BITS', (45, 85, 70), CREAM), ('WRENCH', (45, 75, 110), CREAM),
              ('NAILS', (170, 140, 100), BLACK))),
    'paint': (0.18, 0.19, 0.17, 'can', (('WHITE', (240, 240, 232), BLACK), ('SKY BLUE', (110, 170, 215), BLACK), ('MOSS', (105, 125, 75), CREAM),
              ('PRIMER', (145, 145, 150), BLACK), ('VARNISH', (130, 85, 45), CREAM), ('BLACK', (40, 40, 45), CREAM))),
    'bread': (0.25, 0.15, 0.13, 'loaf', (('WHEAT', (200, 140, 70), (90, 50, 20)), ('RYE', (135, 90, 55), CREAM), ('WHITE', (225, 180, 110), (90, 50, 20)),
              ('ROLLS', (210, 155, 85), (90, 50, 20)), ('CORN', (230, 185, 80), (90, 50, 20)), ('RAISIN', (170, 110, 65), CREAM))),
    'sweets': (0.13, 0.17, 0.06, 'bag', (('MINTS', (150, 215, 195), BLACK), ('TOFFEE', (140, 90, 50), CREAM), ('DROPS', (200, 90, 160), CREAM),
               ('GUM', (90, 180, 220), BLACK), ('NOUGAT', (240, 225, 200), (130, 60, 40)), ('LIQUORICE', (45, 35, 45), (240, 200, 220)))),
}
SHEET, CELL = 'ar_goods', 64  # the texture with the pictures of OWN_GOODS, and the pixels of one picture each way
WOOD, STEEL, WHITE, DARK = 'cj_wood1', 'metalic_64', 'cj_white_wall2', (45, 45, 48)
LEATHER = 'ar_leather'  # a grey copy of the red leather of the game, which we can give any colour
RUG = 'ar_rug'  # the rug 'ab_rug' of the game without its fringe
TIN_CEIL = 'ar_tin_ceil'  # embossed pressed-metal ceiling square
CINDER = 'ar_cinder'  # painted concrete block (CMU) wall
CLAY = 'ar_clay'  # hand-troweled clay/adobe plaster wall
MOST_POINTS = 60000  # a model of the game can have 65535 points
# We give faces a brightness by their direction, so that people can see the edges.
UP, FRONT, SIDE, DOWN = 1.0, 0.93, 0.83, 0.68


def turn(degrees):
    """Rows that rotate points counter-clockwise."""
    a = math.radians(degrees)
    return np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])


@functools.lru_cache(None)
def _tin_ceil_image():
    """Seamless 128 x 128 pressed-metal tin ceiling tile: bevelled border, corner rosettes and central diamond motif."""
    n = 128
    y, x = np.mgrid[0:n, 0:n].astype(float)
    rng = np.random.default_rng(1992)
    h = np.zeros((n, n), float)
    # Outer square channel and raised border beading.
    edge = np.minimum(np.minimum(x, n - 1 - x), np.minimum(y, n - 1 - y))
    h += np.where(edge < 5, 0.35, 0.0)
    h += np.where((edge >= 8) & (edge < 13), 0.75, 0.0)
    h += np.where((edge >= 15) & (edge < 18), 0.45, 0.0)
    # Inner stepped frame.
    h += np.where((edge >= 26) & (edge < 30), 0.7, 0.0)
    # Central raised diamond and rosette boss.
    cx, cy = x - n / 2 + 0.5, y - n / 2 + 0.5
    manh, rad = np.abs(cx) + np.abs(cy), np.hypot(cx, cy)
    h += np.where((manh > 22) & (manh < 27), 0.8, 0.0)
    h += np.where((manh > 16) & (manh < 20), 0.45, 0.0)
    h += np.clip(1.0 - rad / 14.0, 0, 1) * 0.95
    h += np.where((rad > 10) & (rad < 13), 0.35, 0.0)
    # Corner rosettes inside the frame.
    for px in (19, n - 20):
        for py in (19, n - 20):
            r = np.hypot(x - px, y - py)
            h += np.clip(1.0 - r / 5.5, 0, 1) * 0.85
    # Directional emboss shading (top-left lit) + faint tarnished pewter patina.
    gx = np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)
    gy = np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)
    shade = 190 + 28 * h - 42 * (gx + gy)
    grain = rng.normal(0, 4.5, (n, n))
    patina = 10 * np.sin(2 * np.pi * x / n) * np.cos(2 * np.pi * y / n) - 6 * (edge < 7)
    r_ch = np.clip(shade + grain + patina + 4, 80, 240)
    g_ch = np.clip(shade + grain + patina + 1, 80, 238)
    b_ch = np.clip(shade + grain + patina - 7, 74, 228)
    return Image.fromarray(np.stack([r_ch, g_ch, b_ch], -1).astype(np.uint8))


@functools.lru_cache(None)
def _cinder_image():
    """Seamless 128 x 128 painted concrete blocks (4 running-bond courses, porous speckle and recessed mortar)."""
    n = 128
    y, x = np.mgrid[0:n, 0:n]
    rng = np.random.default_rng(1993)
    row_h, col_w = 32, 64
    row = y // row_h
    xs = (x + (row % 2) * (col_w // 2)) % n
    col = xs // col_w
    ry, rx = y % row_h, xs % col_w
    mortar = (ry < 2) | (ry >= row_h - 1) | (rx < 2) | (rx >= col_w - 1)
    bevel_hi = (ry == 2) | (rx == 2)
    bevel_lo = (ry == row_h - 2) | (rx == col_w - 2)
    # Per-block slight tone drift + coarse aggregate speckle and tiny air pits.
    block_tone = rng.uniform(-10, 10, (4, 2))[row, col]
    base = 196 + block_tone + rng.normal(0, 7.5, (n, n))
    pits = rng.random((n, n)) < 0.04
    base = np.where(pits, base - 26, base)
    base = np.where(bevel_hi & ~mortar, base + 14, base)
    base = np.where(bevel_lo & ~mortar, base - 16, base)
    base = np.where(mortar, 128 + rng.normal(0, 8, (n, n)), base)
    rgb = np.stack([base, base + 1, base - 2], -1)
    return Image.fromarray(np.clip(rgb, 60, 238).astype(np.uint8))


@functools.lru_cache(None)
def _clay_image():
    """Seamless 128 x 128 hand-troweled clay/adobe plaster with soft swirl waves and fine straw/sand flecks."""
    n = 128
    y, x = np.mgrid[0:n, 0:n].astype(float) / n * 2 * np.pi
    rng = np.random.default_rng(1994)
    wave = (7 * np.sin(x + 0.6 * np.cos(y)) + 6 * np.cos(2 * y - 0.5 * np.sin(2 * x))
            + 4.5 * np.sin(3 * x + 2 * y + 0.4) + 3.5 * np.cos(x - 3 * y))
    sand = rng.normal(0, 6.0, (n, n))
    lum = 200 + wave + sand
    # Occasional warm straw/grit flecks.
    fleck = rng.random((n, n))
    lum = np.where(fleck < 0.015, lum - 30, np.where(fleck > 0.99, lum + 18, lum))
    rgb = np.stack([lum + 8, lum - 3, lum - 18], -1)
    return Image.fromarray(np.clip(rgb, 80, 240).astype(np.uint8))


@functools.lru_cache(None)
def goods_sheet():
    """The pictures of OWN_GOODS. The corners of each one stay in the colour of the packet, which the other sides of the packet use."""
    sheet = Image.new('RGB', (8 * CELL, 8 * CELL), (128, 128, 128))
    for row, (name, (*_, labels)) in enumerate(OWN_GOODS.items()):
        for column, (label, ground, ink) in enumerate(labels):
            cell = Image.new('RGB', (CELL, CELL), ground)
            d = ImageDraw.Draw(cell)
            d.rectangle((4, 8, CELL - 5, 27), fill=tuple(ink))
            size = 14
            while d.textlength(label, font=ImageFont.truetype('arialbd.ttf', size)) > CELL - 12:
                size -= 1
            d.text((CELL / 2, 18), label, fill=ground, font=ImageFont.truetype('arialbd.ttf', size), anchor='mm')
            _drawing(d, name, column, ink)
            if OWN_GOODS[name][3] in ('can', 'jar', 'bottle'):
                pixels = np.asarray(cell, float)
                across = np.abs(np.linspace(-1, 1, CELL))[None, :, None]
                cell = Image.fromarray((pixels * (1 - 0.45 * across ** 3)).astype(np.uint8))
            else:
                # Packets in a row touch each other. A darker edge on both sides keeps them apart.
                pixels = np.array(cell, float)
                pixels[:, :2] *= 0.6
                pixels[:, -2:] *= 0.6
                cell = Image.fromarray(pixels.astype(np.uint8))
            sheet.paste(cell, (column * CELL, row * CELL))
    return sheet


def _drawing(d, kind, column, ink):
    """A small drawing under the label of a picture of goods_sheet()."""
    ink, light = tuple(ink), (250, 248, 238)
    if kind in ('soup', 'preserves', 'bread'):
        for k in range(3):
            x, y = 14 + 14 * k + column % 3, 40 + 8 * ((k + column) % 2)
            d.ellipse((x, y, x + 12 + column % 2 * 3, y + 11), fill=ink, outline=light)
    elif kind == 'paper':
        for x in (10, 36):
            d.ellipse((x, 34, x + 18, 58), fill=light, outline=ink, width=2)
            d.ellipse((x + 6, 42, x + 12, 50), fill=ink)
    elif kind == 'cleaning':
        for x, y, size in ((14, 36, 16), (34, 44, 12), (44, 34, 8)):
            d.ellipse((x, y, x + size, y + size), outline=light, width=2)
    elif kind == 'tools':
        d.line((14, 56, 44, 36), fill=ink, width=5)
        if column % 3 == 0:
            d.rectangle((36, 30, 54, 42), fill=light)
        elif column % 3 == 1:
            d.line((22, 34, 48, 58), fill=light, width=4)
        else:
            d.polygon([(30, 34), (54, 44), (50, 52)], fill=light)
    elif kind == 'paint':
        d.polygon([(8, 36), (56, 34), (52, 46), (44, 44), (40, 58), (34, 46), (22, 52), (10, 48)], fill=ink)
    else:  # sweets
        for k in range(5):
            x, y = 8 + 11 * k, 36 + 12 * ((k * 3 + column) % 2)
            d.ellipse((x, y, x + 9, y + 9), fill=(light, ink)[k % 2])


CLEAR_GLASS = 'a51_glass'  # the name of the glass of the game, which looks like cracked windows. Ours takes its place.


def glass(place, name=CLEAR_GLASS):
    """Put our clear glass into the archive of a place: a very light tint with a weak reflection. With the name 'a51_glass' it
    takes the place of the glass of the game in the models of the place."""
    y, x = np.mgrid[0:64, 0:64]
    across = (x + y) % 64
    shine = np.clip(1 - np.abs(across - 20) / 7, 0, 1) + 0.6 * np.clip(1 - np.abs(across - 38) / 3, 0, 1)
    picture = np.zeros((64, 64, 4))
    picture[..., :3] = np.array((180, 208, 214)) + shine[..., None] * (60, 40, 36)
    picture[..., 3] = 34 + 30 * shine
    return place.texture(name, Image.fromarray(np.clip(picture, 0, 255).astype(np.uint8)), plain=True)


def packet_colour(kind, label):
    """The texture point of SHEET that has the plain colour of a packet of OWN_GOODS."""
    cell = np.array((label, list(OWN_GOODS).index(kind))) * CELL
    return tuple((cell + (3, CELL / 2)) / (8 * CELL))


def lid_height(kind, scale=1.0):
    """How high the closed body of a packet of OWN_GOODS is: up to where its outline begins to narrow."""
    _, height, _, style, _ = OWN_GOODS[kind]
    return height * scale * {'jar': 0.82, 'loaf': 0.6, 'bag': 0.8, 'bottle': 0.68}.get(style, 1.0)


def _ring(axis, sides):
    """The corners of a round thing around `axis`, as unit vectors. The first one comes again at the end."""
    x = np.cross(axis, (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0))
    x /= np.linalg.norm(x)
    y = np.cross(axis, x)
    return [x * math.cos(k) + y * math.sin(k) for k in np.arange(sides + 1) * 2 * math.pi / sides]


class Mesh:
    """One model that we build from flat faces, with its collision. Textures read correctly on every face."""

    def __init__(self, set_):
        self.set, self.v, self.t, self.mat, self.uv, self.normal, self.light = set_, [], [], [], [], [], []
        self.materials, self.collision = [], col.Collision('new', 0)

    def material(self, texture):
        name = self.set.texture(texture)
        if name not in self.materials:
            self.materials.append(name)
        return self.materials.index(name)

    def face(self, points, normal, texture=WOOD, colour=(255, 255, 255), tile=1.0, fit=False, light=None, uv=None):
        """A flat face with three or more corners in a ring, seen from the side that `normal` points to.
        tile: the size of the texture in metres. fit=True stretches the whole texture over the face. uv: texture points for
        the corners, in place of both."""
        q, n = np.asarray(points, float), np.asarray(normal, float)
        n = n / np.linalg.norm(n)
        if np.cross(q[1] - q[0], q[2] - q[0]) @ n < 0:
            q = q[::-1]
        if uv is None:
            # The directions of the picture for someone who looks at the face: across to the right, and down.
            across = np.cross((0, 0, 1), n) if abs(n[2]) < 0.9 else np.array([1.0, 0, 0])
            across = across / np.linalg.norm(across)
            uv = np.stack([q @ across, q @ np.cross(across, n)], 1)
            uv = (uv - uv.min(0)) / np.ptp(uv, axis=0) if fit else uv / tile
        elif np.cross(np.asarray(points[1], float) - points[0], np.asarray(points[2], float) - points[0]) @ n < 0:
            uv = np.asarray(uv)[::-1]
        if light is None:
            light = UP if n[2] > 0.7 else DOWN if n[2] < -0.7 else FRONT if abs(n[1]) > 0.7 else SIDE
        start, m = len(self.v), self.material(texture)
        self.v += list(q)
        self.uv += list(uv)
        self.normal += [n] * len(q)
        self.light += [light * np.asarray(colour[:3], float) / 255] * len(q)
        for k in range(1, len(q) - 1):
            self.t.append((start, start + k, start + k + 1))
            self.mat.append(m)

    def box(self, low, high, texture=WOOD, colour=(255, 255, 255), tile=1.0, solid=False, skip='', faces=None, light=1.0,
            fit=False):
        """A box between two corners. skip: faces to leave out, of 'xXyYzZ' (small letter for the low side).
        faces: {letter: options for face()} to give a face another texture."""
        for i, letter in enumerate('xXyYzZ'):
            if letter in skip:
                continue
            axis, side = divmod(i, 2)
            a, b = [k for k in range(3) if k != axis]
            corners = np.tile(np.array(low, float), (4, 1))
            corners[:, axis] = (low, high)[side][axis]
            corners[:, a] = [low[a], high[a], high[a], low[a]]
            corners[:, b] = [low[b], low[b], high[b], high[b]]
            normal = np.zeros(3)
            normal[axis] = 2 * side - 1
            options = dict(texture=texture, colour=colour, tile=tile, fit=fit)
            options.update((faces or {}).get(letter, {}))
            shade = UP if letter == 'Z' else DOWN if letter == 'z' else FRONT if axis == 1 else SIDE
            self.face(corners, normal, light=shade * light, **options)
        if solid:
            self.solid(low, high)

    def rod(self, start, end, radius, texture=STEEL, colour=(255, 255, 255), sides=8, caps=True, end_radius=None, inside=False):
        """A round bar or a cone between two points. inside=True: an open one, like a lamp shade, also seen from inside."""
        a, b = np.asarray(start, float), np.asarray(end, float)
        axis = (b - a) / np.linalg.norm(b - a)
        ring = _ring(axis, sides)
        far = radius if end_radius is None else end_radius
        for p, q in zip(ring, ring[1:]):
            out = (p + q) / 2
            ring_ = [a + p * radius, a + q * radius, b + q * far, b + p * far]
            self.face(ring_, out, texture, colour, 0.5)
            if inside:
                self.face(ring_, -out, texture, colour, 0.5)
        if caps:
            self.face([a + p * radius for p in ring[:-1]], -axis, texture, colour, 0.5)
            self.face([b + p * far for p in ring[:-1]], axis, texture, colour, 0.5)

    def vessel(self, at, height, radius, rim, level, colour, filling, texture=STEEL, filling_texture=None, sides=10):
        """An open bowl, mug, pot or bucket with something in it, standing on the point `at`. radius and rim: its radius at
        the bottom and at the top. level: the height of the surface of the filling over `at`. The surface is as wide as the
        inner side at that height. Returns the radius of the surface. filling_texture: None is `texture`."""
        assert 0 < level < height, 'the filling is not inside the vessel'
        at = np.asarray(at, float)
        up = np.array((0.0, 0, 1))
        self.rod(at, at + up * height, radius, texture, colour, sides, caps=False, end_radius=rim, inside=True)
        inner = radius + (rim - radius) * level / height
        self.face([at + up * level + p * inner for p in _ring(up, sides)[:-1]], up, filling_texture or texture, filling, 0.5)
        return inner

    def product(self, kind, label, x, front, z, inward, scale=1.0, lid=True):
        """One packet of OWN_GOODS on a shelf at height z, closed for whoever sees it from the front, from above or from a side.
        x: its middle. front: y of its front. inward: the direction from the front to the back, 1 or -1. label: a picture of
        the row of its kind. lid=False: another packet stands on top. A row of packets that touch each other costs much less:
        see _own_row."""
        width, _, depth = OWN_GOODS[kind][:3]
        ys, zs = (front, front + inward * depth), (z, z + lid_height(kind, scale))
        self.packet_front(kind, label, x, front, z, inward, width, scale)
        for edge, normal in ((x - width / 2, -1), (x + width / 2, 1)):
            self.packet_side(kind, label, edge, ys, zs, normal)
        if lid:
            self.packet_lid(kind, label, (x - width / 2, x + width / 2), ys, zs[1])

    def packet_front(self, kind, label, x, front, z, inward, width, scale=1.0, both=False):
        """The picture of a packet of OWN_GOODS, `width` metres wide, in the outline of its kind. It can reach above the lid:
        the neck of a bottle or of a jar. both=True: that outline is there from behind too, in the colour of the packet."""
        _, height, _, style, _ = OWN_GOODS[kind]
        half, height = width / 2, height * scale
        cell = np.array((label, list(OWN_GOODS).index(kind))) * CELL

        def face(outline):
            """outline: the corners (dx, dz), in a ring from the lower left."""
            corners = [(x + inward * dx, front, z + dz) for dx, dz in outline]
            self.face(corners, (0, -inward, 0), SHEET,
                      uv=[tuple((cell + 1 + np.array((dx / width + 0.5, 1 - dz / height)) * (CELL - 2)) / (8 * CELL))
                          for dx, dz in outline])
            if both:
                self.face(corners, (0, inward, 0), SHEET, uv=[packet_colour(kind, label)] * len(corners))

        if style == 'bottle':
            shoulder, top = 0.68 * height, 0.84 * height
            face([(-half, 0), (half, 0), (half, shoulder), (0.35 * half, top), (-0.35 * half, top), (-half, shoulder)])
            face([(-0.35 * half, top), (0.35 * half, top), (0.35 * half, height), (-0.35 * half, height)])
            return
        # The share of the width that the top has, and the height where the sides begin to slope in.
        narrow, slope = {'jar': (0.7, 0.82), 'loaf': (0.6, 0.6), 'bag': (0.75, 0.8)}.get(style, (1.0, 1.0))
        if narrow < 1:
            face([(-half, 0), (half, 0), (half, slope * height), (narrow * half, height), (-narrow * half, height),
                  (-half, slope * height)])
        else:
            face([(-half, 0), (half, 0), (half, height), (-half, height)])

    def packet_lid(self, kind, label, xs, ys, z):
        """The top of one packet or of a row of equal ones, at height z, in the colour of the packet."""
        (x0, x1), (y0, y1) = xs, ys
        self.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1), SHEET, uv=[packet_colour(kind, label)] * 4)

    def packet_side(self, kind, label, x, ys, zs, normal):
        """The side of a packet or of the end of a row, in the colour of the packet. normal: -1 or 1, towards x."""
        (y0, y1), (z0, z1) = ys, zs
        self.face([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], (normal, 0, 0), SHEET,
                  uv=[packet_colour(kind, label)] * 4)

    def solid(self, low, high, material=0):
        self.collision.boxes.append((*map(float, low), *map(float, high), material, 0, 187, 0))

    def part(self):
        """The faces as one part, in the coordinates of the set."""
        light = np.asarray(self.light)
        alpha = np.full((len(self.v), 1), 255)
        day, night = (np.hstack([np.clip(light * k, 0, 255), alpha]).astype(np.uint8) for k in (185, 150))
        return dff.Part(np.array(self.v), self.t, self.mat, [dff.material(name) for name in self.materials], np.array(self.uv),
                        np.array(self.normal), day, night)

    def make(self, glass=False):
        """Add the faces and the collision to the model of the place for solid things, or to the one for glass."""
        solid = self.collision
        unknown = set(vars(solid)) - {'name', 'model', 'boxes', 'spheres', 'cover', 'v', 't', 'mat', 'light'}
        assert not unknown and not len(solid.cover), 'make() does not pass this part of the collision on: %s' % (unknown or 'cover')
        if not self.t:
            if not (solid.boxes or solid.spheres or len(solid.t)):
                return
            # Collision needs a model, so we give it one face under the floor, where nobody sees it.
            points = np.array([c for b in solid.boxes for c in (b[0:3], b[3:6])] + list(solid.v) + [e[:3] for e in solid.spheres], float)
            x, y, z = *(points.min(0) + points.max(0))[:2] / 2, points[:, 2].min() - 0.05
            self.face([(x - 0.01, y - 0.01, z), (x + 0.01, y - 0.01, z), (x + 0.01, y + 0.01, z)], (0, 0, 1), STEEL)
        s, place = self.set, self.set.place
        part = self.part()
        models = place.__dict__.setdefault('set_models', {})
        thing, origin = models.get(glass, (None, s.at))
        if thing is not None and len(thing.parts[0].v) + len(part.v) > MOST_POINTS:
            thing, origin = None, s.at
        # From the frame of the set to the frame of the building, around the origin of the model.
        spin, move = turn(s.yaw), s.at - origin
        part.v, part.normal = part.v @ spin + move, part.normal @ spin
        if thing is None:
            thing = place.make([part], origin, col.Collision('new', 0), rows=place.world(np.eye(3)) - place.world((0, 0, 0)))  # a place may be turned against its building
            if glass:
                thing.flags = 0x200004  # seen from both sides, and drawn last
            models[glass] = thing, origin
        else:
            thing.parts = [_joined(thing.parts[0], part)]
        if len(solid.t):
            thing.collision.add(solid.v @ spin + move, solid.t, solid.mat, solid.light)
        for sphere in solid.spheres:
            thing.collision.spheres.append((*(np.array(sphere[:3]) @ spin + move), *sphere[3:]))
        for box in solid.boxes:
            corners = np.array([[box[i], box[j], box[k]] for i in (0, 3) for j in (1, 4) for k in (2, 5)]) @ spin + move
            if s.facing % 90 == 0:
                thing.collision.boxes.append((*corners.min(0), *corners.max(0), *box[6:]))
            else:
                # A box of collision cannot be turned, so we add its six sides as faces.
                sides = ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))
                faces = [t for a, b, c, d in sides for t in ((a, b, c), (a, c, d))]
                thing.collision.add_faces(corners, np.array(faces), box[6])


def _joined(old, new):
    """One part with the faces of two, and one material for each texture."""
    names = [m['texture'] for m in old.materials]
    materials = list(old.materials)
    for m in new.materials:
        if m['texture'] not in names:
            names.append(m['texture'])
            materials.append(m)
    mat = np.array([names.index(m['texture']) for m in new.materials])[new.mat]
    stack = lambda a: np.vstack([getattr(old, a), getattr(new, a)])
    return dff.Part(stack('v'), np.vstack([old.t, new.t + len(old.v)]), np.concatenate([old.mat, mat]), materials, stack('uv'),
                    stack('normal'), stack('day'), stack('night'))


class Set:
    """The base of every set: its frame, its random numbers, and the floor that people need around it."""

    def __init__(self, place, label, at, facing, seed):
        self.place, self.at = place, np.asarray(at, float)
        self.yaw = facing + 90
        self.facing = facing
        self.rows = turn(self.yaw) @ place.building.rows
        self.random = random.Random(seed)
        self.mesh = Mesh(self)
        if not hasattr(place, 'sets'):
            place.sets = []
        self.note = {'label': '%s %d' % (label, len(place.sets) + 1), 'solid': [], 'free': [], 'seats': False, 'problems': []}
        place.sets.append(self.note)

    def point(self, u, v, z=0.0):
        """A point of the set in the frame of the building."""
        return self.at + np.array([u, v, z], float) @ turn(self.yaw)

    def world(self, u, v, z=0.0):
        return self.place.world(self.point(u, v, z))[0]

    def _box(self, low, high):
        corners = np.array([self.point(x, y, z) for x in (low[0], high[0]) for y in (low[1], high[1]) for z in (low[2], high[2])])
        return corners.min(0), corners.max(0)

    def occupies(self, low, high):
        self.note['solid'].append(self._box(low, high))

    def keeps_free(self, low, high):
        self.note['free'].append(self._box(low, high))

    def texture(self, name):
        """Copy a texture of TEXTURES into the archive of the place, once. Other names are textures that the place file added."""
        if name.lower() == CLEAR_GLASS:
            if not self.place.__dict__.get('set_glass'):
                glass(self.place)
                self.place.set_glass = True
            return CLEAR_GLASS
        if name.lower() == SHEET:
            if SHEET not in txd.own.get(self.place.archive, {}):
                self.place.texture(SHEET, goods_sheet())
            return SHEET
        if name.lower() == LEATHER:
            if LEATHER not in txd.own.get(self.place.archive, {}):
                red = pictures.crop(TEXTURES['cj_red_leather'], 'cj_red_leather').convert('L')
                grey = np.asarray(red, float)
                grey = Image.fromarray(np.clip(grey * 205 / grey.mean(), 0, 255).astype(np.uint8))
                self.place.texture(LEATHER, grey.convert('RGB'), plain=True)
            return LEATHER
        procedural = {TIN_CEIL: _tin_ceil_image, CINDER: _cinder_image, CLAY: _clay_image}
        if name.lower() in procedural:
            if name.lower() not in txd.own.get(self.place.archive, {}):
                self.place.texture(name.lower(), procedural[name.lower()](), plain=True)
            return name.lower()
        if name.lower() == 'ab_rug':
            # The rug of the game has a see-through fringe, which a check of floors reports. We cut the fringe off.
            if RUG not in txd.own.get(self.place.archive, {}):
                rug = txd.decode(txd.find(TEXTURES['ab_rug'], 'ab_rug'))
                self.place.texture(RUG, rug.crop((14, 14, 242, 242)).resize((256, 256)).convert('RGB'), plain=True)
            return RUG
        if name.lower() in TEXTURES:
            # Copying a texture can mean that we compress it again, which is too slow to do for every face.
            copied = self.place.__dict__.setdefault('set_textures', set())
            if name.lower() not in copied:
                self.place.texture(name.lower(), like=(TEXTURES[name.lower()], name.lower()))
                copied.add(name.lower())
            return name.lower()
        return name.lower()

    def game(self, number, u, v, z=0.0, spin=0, back=False, drop_first=False):
        """A model of the game with the middle of its footprint at (u, v) and its lowest point at z. spin: degrees
        counter-clockwise from front-to-the-room. back=True: v is where the back of the model ends.
        drop_first: the file of a vending machine also has the broken machine, which we leave out."""
        thing = self.place.add(number, self.at)
        if drop_first:
            thing.parts = thing.parts[1:]
        points = np.vstack([p.v for p in thing.parts]) @ turn(spin)
        low, high = points.min(0), points.max(0)
        middle = (low + high) / 2
        origin = self.point(u - middle[0], v - (high[1] if back else middle[1]), z - low[2])
        thing.position = self.place.world(origin)[0]
        thing.rows = turn(self.yaw + spin) @ self.place.building.rows
        thing.size = high - low
        return thing

    def solid_game(self, thing, u, v, height=None):
        """Note the floor of a model of the game that has its middle at (u, v), and add collision when it has none."""
        w, d, h = thing.size
        h = height or h
        self.occupies((u - w / 2, v - d / 2, 0), (u + w / 2, v + d / 2, h))
        if thing.collision is None or not (len(thing.collision.boxes) or len(thing.collision.t) or len(thing.collision.spheres)):
            self.mesh.solid((u - w / 2, v - d / 2, 0), (u + w / 2, v + d / 2, h))


def open_corners(place):
    """Changing corners with an end that nothing closes, so that CJ walks in beside the doorway."""
    import life
    out = []
    for s, w, behind in getattr(place, 'corners', []):
        walls = [t.solid() for t in place.things() if t not in place.doors + place.swapped]
        solid = np.vstack([t for t in walls if len(t)])
        for name, side in (('left', -1), ('right', 1)):
            for y in (-0.15, -behind / 2, 0.15 - behind):
                a, b = s.world(side * (w - 0.02), y, 1.0), s.world(side * (w + 0.45), y, 1.0)
                if not life._between(solid, a, b, np.linalg.norm(b - a) + 0.05):
                    out.append('sets: the %s end of the changing corner is open. Use end=%r, or let it reach the wall' % (name, name))
                    break
    return out


def clashes(place):
    """Sets that are in each other, or in the floor that another set must keep free, and what a set found wrong itself."""
    def meet(a, b):
        return bool((np.minimum(a[1], b[1]) - np.maximum(a[0], b[0]) > 0.02).all())
    out = ['sets: %s: %s' % (a['label'], problem) for a in getattr(place, 'sets', []) for problem in a['problems']]
    out += open_corners(place)
    for i, a in enumerate(getattr(place, 'sets', [])):
        for j, b in enumerate(place.sets):
            if i < j and any(meet(x, y) for x in a['solid'] for y in b['solid']):
                out.append('sets: %s and %s are in each other' % (a['label'], b['label']))
            elif i != j and not a['seats'] and any(meet(x, y) for x in a['solid'] for y in b['free']):
                out.append('sets: %s is in the free space of %s' % (a['label'], b['label']))
    return out


# ---- Shops, diners and offices

TILLS = ('pos', 'retro', 'brass', 'cash_box')
_NEW_COUNTERS = ('glass_case', 'bar', 'hatch', 'steel_kitchen', 'post_office', 'low_desk')


def counter(place, at, facing, width=2.4, height=1.04, front=WOOD, front_colour=(255, 255, 255), top=WOOD,
            top_colour=(175, 150, 125), style='panels', till=True, items=('bell', 'papers'), seed=0):
    """A shop counter. `at` is the middle of the edge where the clerk stands. Customers are on the far side of it, towards
    `facing`. The shelves and the keys of the till are on the side of the clerk.
    style: 'panels', 'slats', 'plain', 'glass_case', 'bar', 'hatch', 'steel_kitchen', 'post_office' or 'low_desk'.
    till: True (game model 2369), False/None, or a name of TILLS ('pos', 'retro', 'brass', 'cash_box').
    items: any of 'bell', 'papers', 'coffee', 'donuts', 'jar'."""
    if style in _NEW_COUNTERS:
        return _special_counter(place, at, facing, width, height, front, front_colour, top, top_colour, style, till, items, seed)
    s = Set(place, 'counter', at, facing, seed)
    m, w, deep = s.mesh, width / 2, 0.62
    paint = dict(texture=front, colour=front_colour)
    # The body: the front wall, the two ends and the shelves that are open to the clerk.
    m.box((-w, -deep, 0.06), (w, -0.34, height - 0.05), **paint)
    m.box((-w + 0.03, -deep + 0.05, 0), (w - 0.03, -0.34, 0.06), colour=DARK, texture=STEEL)
    for x in (-w, w - 0.05):
        m.box((x, -0.34, 0), (x + 0.05, -0.02, height - 0.05), **paint)
    for z in (0.06, 0.40, 0.72):
        m.box((-w + 0.05, -0.34, z), (w - 0.05, -0.03, z + 0.03), texture=front, colour=front_colour)
    m.box((-w - 0.05, -deep - 0.07, height - 0.05), (w + 0.05, 0.03, height), top, top_colour)
    m.solid((-w - 0.05, -deep - 0.07, 0), (w + 0.05, 0.03, height))
    if style == 'panels':
        count = max(1, round(width / 0.8))
        step = width / count
        for i in range(count):
            x0, x1 = -w + i * step + 0.08, -w + (i + 1) * step - 0.08
            darker = tuple(int(c * 0.72) for c in front_colour)
            m.box((x0, -deep - 0.02, 0.18), (x1, -deep, height - 0.2), front, darker, skip='Y')
            m.box((x0 + 0.06, -deep - 0.032, 0.24), (x1 - 0.06, -deep - 0.02, height - 0.26), skip='Y', light=1.1, **paint)
    elif style == 'slats':
        for x in np.arange(-w + 0.04, w - 0.08, 0.16):
            m.box((x, -deep - 0.02, 0.1), (x + 0.09, -deep, height - 0.09), skip='Y', light=1.12, **paint)
    # Things under the counter.
    for z in (0.43, 0.75):
        x = -w + 0.12
        while x < w - 0.4:
            size = s.random.uniform(0.18, 0.34)
            if s.random.random() < 0.6:
                high = s.random.uniform(0.08, 0.2)
                if s.random.random() < 0.6:  # a cardboard box with a strip of tape down its front and over its lid
                    m.box((x, -0.30, z), (x + size, -0.08, z + high), 'chipboard_256128', skip='z')
                    a, b = x + size / 2 - 0.025, x + size / 2 + 0.025
                    for corners, normal in (([(a, -0.301, z), (b, -0.301, z), (b, -0.301, z + high), (a, -0.301, z + high)], (0, -1, 0)),
                                            ([(a, -0.30, z + high + 0.001), (b, -0.30, z + high + 0.001), (b, -0.08, z + high + 0.001),
                                              (a, -0.08, z + high + 0.001)], (0, 0, 1))):
                        m.face(corners, normal, STEEL, (214, 190, 140))
                else:  # a stack of white things: napkins, bags or folded cloths
                    for k in range(3):
                        m.box((x, -0.29 + 0.006 * k, z + 0.035 * k), (x + size * 0.8, -0.09, z + 0.035 * k + 0.028), WHITE,
                              (238, 234, 222), skip='z')
            x += size + s.random.uniform(0.05, 0.2)
    free = [-w + 0.25, -w * 0.25, w * 0.3, w - 0.25]
    s.random.shuffle(free)
    if till:
        x = s.random.choice((-1, 1)) * (w - 0.42)
        if till is True:
            s.game(2369, x, -0.33, height)  # its keys are towards +y at spin 0
        else:
            _build_till(s, x, -0.33, height, till, spin=180)
        free = [p for p in free if abs(p - x) > 0.5]
    for item, x in zip(items, free):
        _counter_item(s, item, x, height)
    m.make()
    s.occupies((-w - 0.05, -deep - 0.07, 0), (w + 0.05, 0.03, height))
    s.keeps_free((-w, -deep - 1.07, 0), (w, -deep - 0.08, 2.0))
    s.keeps_free((-w, 0.04, 0), (w, 0.8, 2.0))
    return s


def _counter_item(s, item, x, height, y_bell=-0.5):
    m = s.mesh
    if item == 'bell':
        m.rod((x, y_bell, height), (x, y_bell, height + 0.02), 0.08, colour=DARK, sides=12)
        m.rod((x, y_bell, height + 0.02), (x, y_bell, height + 0.075), 0.065, colour=(255, 225, 140), sides=12, end_radius=0.02)
        m.rod((x, y_bell, height + 0.075), (x, y_bell, height + 0.1), 0.012, colour=DARK)
    elif item == 'papers':
        for k in range(s.random.randint(2, 5)):
            dx, dy = s.random.uniform(-0.02, 0.02), s.random.uniform(-0.02, 0.02)
            m.box((x - 0.11 + dx, -0.45 + dy, height + 0.005 * k), (x + 0.11 + dx, -0.17 + dy, height + 0.005 * (k + 1)), WHITE, skip='z')
    elif item == 'coffee':
        s.game(2500, x, -0.3, height)
    elif item == 'donuts':
        s.game(2342, x, -0.42, height, spin=s.random.uniform(-40, 40))
    elif item == 'jar':
        m.rod((x, -0.45, height), (x, -0.45, height + 0.2), 0.08, 'jarsss1')
        m.rod((x, -0.45, height + 0.2), (x, -0.45, height + 0.24), 0.085, colour=(170, 40, 40))


def _build_till(s, u, v, z, kind, spin=0):
    """Add one of TILLS at (u, v, z) in the frame of set `s`. At spin=0 its keys or lock face -y (toward `facing`)."""
    assert kind in TILLS, 'unknown till %r (choose from %s)' % (kind, ', '.join(TILLS))
    if kind == 'pos':
        # Game model 2422 (cj_ff_till): keys face +y natively, so spin by 180 to face -y at spin=0.
        s.game(2422, u, v, z, spin=(spin + 180) % 360)
        return
    m = s.mesh
    rot = turn(spin)
    base = np.array([u, v, z], float)

    def pt(x, y, h):
        return tuple(base + np.array([x, y, h], float) @ rot)

    def box_t(lo, hi, tex=WOOD, colour=(255, 255, 255), tile=1.0, skip='', light=1.0):
        for i, letter in enumerate('xXyYzZ'):
            if letter in skip:
                continue
            axis, side = divmod(i, 2)
            a, b = [k for k in range(3) if k != axis]
            c = np.tile(np.array(lo, float), (4, 1))
            c[:, axis] = (lo, hi)[side][axis]
            c[:, a] = [lo[a], hi[a], hi[a], lo[a]]
            c[:, b] = [lo[b], lo[b], hi[b], hi[b]]
            n = np.zeros(3)
            n[axis] = 2 * side - 1
            pts = [tuple(base + q @ rot) for q in c]
            nr = tuple(n @ rot)
            shade = UP if letter == 'Z' else DOWN if letter == 'z' else FRONT if abs(nr[1]) > 0.7 else SIDE
            m.face(pts, nr, tex, colour, tile=tile, light=shade * light)

    def face_t(corners, normal, tex, colour=(255, 255, 255), uv=None, light=None):
        nr = tuple(np.asarray(normal, float) @ rot)
        m.face([pt(*q) for q in corners], nr, tex, colour, uv=uv, light=light)

    def rod_t(a, b, r, tex=STEEL, colour=(255, 255, 255), sides=6, caps=True, end_radius=None):
        m.rod(pt(*a), pt(*b), r, tex, colour, sides=sides, caps=caps, end_radius=end_radius)

    if kind == 'retro':
        # Compact 1980s/90s grocery register using the game's till1 texture with clean even lighting.
        cream, grey = (212, 208, 196), (112, 114, 118)
        # Drawer base.
        box_t((-0.24, -0.25, 0), (0.24, 0.25, 0.13), WHITE, grey, skip='z')
        face_t([(-0.24, -0.251, 0), (0.24, -0.251, 0), (0.24, -0.251, 0.13), (-0.24, -0.251, 0.13)],
               (0, -1, 0), 'till1', (225, 225, 220), uv=[(0.06, 0.99), (0.94, 0.99), (0.94, 0.88), (0.06, 0.88)], light=FRONT)
        # Main sloped body + upright display housing (kept behind the tilted LCD plane).
        box_t((-0.23, 0.01, 0.13), (0.23, 0.24, 0.36), WHITE, cream, skip='z')
        box_t((-0.23, -0.22, 0.13), (0.23, 0.01, 0.21), WHITE, cream, skip='zZ')
        # Sides of sloped wedge.
        for sx, nx in ((-0.23, -1), (0.23, 1)):
            face_t([(sx, -0.22, 0.13), (sx, -0.22, 0.21), (sx, -0.03, 0.32), (sx, 0.01, 0.42), (sx, 0.01, 0.13)], (nx, 0, 0), WHITE, cream)
        # Sloped keypad plane using the till1 key grid (front faces -y).
        face_t([(-0.22, -0.22, 0.21), (0.22, -0.22, 0.21), (0.22, -0.03, 0.32), (-0.22, -0.03, 0.32)],
               (0, -0.5, 0.866), 'till1', (240, 240, 236), uv=[(0.17, 0.81), (0.81, 0.81), (0.81, 0.56), (0.17, 0.56)], light=1.02)
        # Upper receipt & LCD screen strip.
        face_t([(-0.22, -0.03, 0.32), (0.22, -0.03, 0.32), (0.22, 0.01, 0.42), (-0.22, 0.01, 0.42)],
               (0, -0.92, 0.39), 'till1', (235, 235, 232), uv=[(0.17, 0.51), (0.81, 0.51), (0.81, 0.24), (0.17, 0.24)], light=1.02)
        box_t((-0.23, 0.01, 0.36), (0.23, 0.24, 0.42), WHITE, cream, skip='z')
        # Customer-side clean back seam lines so it does not look like a blank slab.
        face_t([(-0.22, 0.241, 0.14), (0.22, 0.241, 0.14), (0.22, 0.241, 0.35), (-0.22, 0.241, 0.35)],
               (0, 1, 0), WHITE, (186, 182, 170), light=FRONT)
        box_t((-0.14, 0.24, 0.27), (0.14, 0.246, 0.33), 'cj_black_metal', (52, 54, 58), skip='y')
        m.solid((u - 0.24, v - 0.25, z), (u + 0.24, v + 0.25, z + 0.42))
    elif kind == 'brass':
        # Antique brass mechanical crank register on a dark walnut cash drawer (matte brushed brass, no cylinder seam).
        brass, dark_brass, walnut = (218, 178, 92), (174, 138, 66), (205, 176, 148)
        box_t((-0.22, -0.20, 0), (0.22, 0.20, 0.11), 'cj_wood_dark', walnut, skip='z')
        box_t((-0.23, -0.21, 0.11), (0.23, 0.21, 0.13), STEEL, brass)
        # Drawer front handle & brass lock plate facing -y.
        box_t((-0.07, -0.22, 0.045), (0.07, -0.20, 0.068), STEEL, brass, skip='Y')
        box_t((-0.025, -0.208, 0.078), (0.025, -0.20, 0.098), 'cj_black_metal', skip='Y')
        # Stepped ornate brass body & curved hood.
        box_t((-0.19, -0.02, 0.13), (0.19, 0.17, 0.41), STEEL, brass, skip='z')
        box_t((-0.20, -0.03, 0.41), (0.20, 0.18, 0.44), STEEL, dark_brass)
        box_t((-0.17, -0.01, 0.44), (0.17, 0.15, 0.48), STEEL, brass)
        # Decorative brass front corner trim strips.
        for sx in (-0.192, 0.172):
            box_t((sx, -0.028, 0.13), (sx + 0.02, -0.016, 0.41), STEEL, dark_brass, skip='Y')
        # Display window with two cream price flags.
        box_t((-0.14, -0.035, 0.34), (0.14, -0.02, 0.40), 'cj_black_metal', (30, 32, 34), skip='Y')
        for fx in (-0.07, 0.05):
            box_t((fx - 0.035, -0.037, 0.355), (fx + 0.035, -0.033, 0.39), WHITE, (238, 228, 198), skip='Y')
        # Sloped front key deck.
        for sx, nx in ((-0.19, -1), (0.19, 1)):
            face_t([(sx, -0.17, 0.13), (sx, -0.17, 0.19), (sx, -0.02, 0.32), (sx, -0.02, 0.13)], (nx, 0, 0), STEEL, dark_brass)
        face_t([(-0.19, -0.17, 0.19), (0.19, -0.17, 0.19), (0.19, -0.02, 0.32), (-0.19, -0.02, 0.32)],
               (0, -0.65, 0.76), STEEL, dark_brass)
        # Three rows of raised vintage keys.
        for r in range(3):
            t_f = 0.2 + r * 0.3
            ky = -0.17 + 0.15 * t_f
            kz = 0.19 + 0.13 * t_f
            for c in range(5):
                kx = -0.12 + c * 0.06
                key_col = (240, 232, 208) if (r + c) % 2 else (58, 52, 46)
                box_t((kx - 0.016, ky - 0.012, kz + 0.004), (kx + 0.016, ky + 0.012, kz + 0.028), WHITE, key_col, skip='z')
        # Right-side hand crank with wooden knob.
        rod_t((0.19, 0.07, 0.26), (0.24, 0.07, 0.26), 0.012, STEEL, brass, sides=5)
        rod_t((0.23, 0.07, 0.26), (0.23, 0.01, 0.35), 0.01, STEEL, brass, sides=4)
        rod_t((0.23, 0.01, 0.35), (0.28, 0.01, 0.35), 0.016, 'cj_wood_dark', walnut, sides=6)
        m.solid((u - 0.24, v - 0.22, z), (u + 0.28, v + 0.21, z + 0.48))
    elif kind == 'cash_box':
        # Compact painted steel lockbox with hinged lid rim, flat handle and front cylinder lock.
        enamel, trim_c = (68, 98, 92), (48, 70, 66)
        box_t((-0.16, -0.11, 0), (0.16, 0.11, 0.088), STEEL, enamel, skip='z')
        box_t((-0.166, -0.116, 0.086), (0.166, 0.116, 0.118), STEEL, enamel)
        box_t((-0.168, -0.118, 0.082), (0.168, 0.118, 0.090), STEEL, trim_c, skip='zZ')
        # Front clasp & silver cylinder lock facing -y.
        box_t((-0.022, -0.124, 0.072), (0.022, -0.116, 0.104), 'chrome_tube4', (210, 214, 218), skip='Y')
        rod_t((0, -0.124, 0.056), (0, -0.11, 0.056), 0.012, 'chrome_tube4', (215, 218, 220), sides=6)
        box_t((-0.002, -0.126, 0.049), (0.002, -0.124, 0.063), 'cj_black_metal', skip='Y')
        # Hinges on back edge (+y).
        for hx in (-0.10, 0.10):
            rod_t((hx - 0.018, 0.116, 0.088), (hx + 0.018, 0.116, 0.088), 0.007, 'chrome_tube4', sides=5)
        # Recessed flat carrying handle lying on the lid.
        box_t((-0.06, -0.025, 0.118), (0.06, 0.025, 0.123), STEEL, trim_c, skip='z')
        for hx in (-0.045, 0.045):
            rod_t((hx, 0, 0.122), (hx, 0, 0.136), 0.007, 'chrome_tube4', sides=4)
        rod_t((-0.048, 0, 0.136), (0.048, 0, 0.136), 0.008, 'chrome_tube4', (215, 218, 222), sides=5)
        m.solid((u - 0.17, v - 0.12, z), (u + 0.17, v + 0.12, z + 0.14))


def till(place, at, facing, kind='pos', seed=0):
    """A till or cash box other than model 2369. `at` is the point under its middle; `facing` is where its keys (or lock) look.
    kind: a name of TILLS ('pos', 'retro', 'brass', 'cash_box')."""
    s = Set(place, 'till', at, facing, seed)
    _build_till(s, 0, 0, 0, kind, spin=0)
    s.mesh.make()
    return s


def _special_counter(place, at, facing, width, height, front, front_colour, top, top_colour, style, till_opt, items, seed):
    """Six additional counter styles, each kept well under 900 triangles with solid collision."""
    s = Set(place, 'counter', at, facing, seed)
    m, w = s.mesh, width / 2
    deep = 0.62
    glass_mesh = None
    place_till_on = True
    till_h = height
    if style == 'glass_case':
        # Deli / bakery / pawn display showcase: painted wood base + clear glass upper box with two shelves.
        glass_mesh = Mesh(s)
        base_h = 0.46
        m.box((-w + 0.03, -deep + 0.05, 0), (w - 0.03, -0.04, 0.06), 'cj_black_metal', (55, 55, 58))
        m.box((-w, -deep, 0.06), (w, -0.03, base_h), front, front_colour)
        m.box((-w - 0.02, -deep - 0.02, base_h - 0.03), (w + 0.02, -0.01, base_h), STEEL, (185, 190, 194))
        # Steel corner posts & top rim frame around the glass showcase.
        post = 0.026
        for px in (-w, w - post):
            for py in (-deep, -0.03 - post):
                m.box((px, py, base_h), (px + post, py + post, height), 'chrome_tube4', (208, 212, 216))
        for py in (-deep, -0.03 - post):
            m.box((-w + post, py, height - post), (w - post, py + post, height), 'chrome_tube4', (208, 212, 216))
        for px in (-w, w - post):
            m.box((px, -deep + post, height - post), (px + post, -0.03 - post, height), 'chrome_tube4', (208, 212, 216))
        # Narrow wooden serving ledge along top back edge (clerk side) for till & items.
        m.box((-w, -0.26, height), (w, 0.02, height + 0.03), top, top_colour)
        # Interior glass shelves + neat display trays so the case feels alive.
        for sz in (base_h + 0.19, base_h + 0.38):
            if sz < height - 0.1:
                m.box((-w + 0.03, -deep + 0.05, sz), (w - 0.03, -0.07, sz + 0.012), STEEL, (175, 192, 196))
                step = (width - 0.16) / max(2, round(width / 0.55))
                tx = -w + 0.1
                while tx + step * 0.85 < w - 0.06:
                    m.box((tx, -deep + 0.12, sz + 0.012), (tx + step * 0.8, -0.15, sz + 0.032), WHITE, (230, 224, 210), skip='z')
                    c_item = s.random.choice(((195, 145, 78), (168, 96, 62), (218, 196, 128), (145, 112, 82)))
                    m.box((tx + 0.03, -deep + 0.15, sz + 0.032), (tx + step * 0.77, -0.18, sz + 0.088), WHITE, c_item, skip='z')
                    tx += step
        # Clear glass front, sides and top (drawn last).
        glass_mesh.face([(-w + post, -deep + 0.008, base_h), (w - post, -deep + 0.008, base_h),
                         (w - post, -deep + 0.008, height - post), (-w + post, -deep + 0.008, height - post)],
                        (0, -1, 0), CLEAR_GLASS, fit=True)
        for sx, nx in ((-w + 0.008, -1), (w - 0.008, 1)):
            glass_mesh.face([(sx, -deep + post, base_h), (sx, -0.03 - post, base_h),
                             (sx, -0.03 - post, height - post), (sx, -deep + post, height - post)],
                            (nx, 0, 0), CLEAR_GLASS, fit=True)
        glass_mesh.face([(-w + post, -deep + post, height - 0.008), (w - post, -deep + post, height - 0.008),
                         (w - post, -0.26, height - 0.008), (-w + post, -0.26, height - 0.008)],
                        (0, 0, 1), CLEAR_GLASS, fit=True)
        m.solid((-w - 0.02, -deep - 0.02, 0), (w + 0.02, 0.02, height + 0.03))
        till_h = height + 0.03
        s.occupies((-w - 0.02, -deep - 0.02, 0), (w + 0.02, 0.02, height + 0.03))
        s.keeps_free((-w, -deep - 1.02, 0), (w, -deep - 0.04, 2.0))
        s.keeps_free((-w, 0.03, 0), (w, 0.8, 2.0))
    elif style == 'bar':
        # Dark wood pub bar with recessed raised panels, deep bullnose top and brass footrail on brackets.
        deep = 0.66
        bar_h = 1.08 if height == 1.04 else height
        till_h = bar_h
        wood_f = 'bow_bar_top' if front == WOOD else front
        wood_t = 'cj_wood_dark' if top == WOOD else top
        dark_trim = tuple(int(c * 0.78) for c in front_colour)
        m.box((-w + 0.02, -deep + 0.04, 0), (w - 0.02, -0.34, 0.12), 'cj_black_metal', (52, 48, 44))
        m.box((-w, -deep, 0.12), (w, -0.34, bar_h - 0.06), wood_f, front_colour)
        # Raised pilasters and coffered front panels.
        n_bay = max(2, round(width / 0.75))
        step = width / n_bay
        for i in range(n_bay):
            x0, x1 = -w + i * step + 0.08, -w + (i + 1) * step - 0.08
            m.box((x0, -deep - 0.025, 0.22), (x1, -deep, bar_h - 0.16), wood_f, dark_trim, skip='Y')
            m.box((x0 + 0.05, -deep - 0.04, 0.28), (x1 - 0.05, -deep - 0.025, bar_h - 0.22), wood_f, front_colour, skip='Y', light=1.18)
        # Overhanging polished bar top with lip edge.
        m.box((-w - 0.06, -deep - 0.16, bar_h - 0.06), (w + 0.06, 0.04, bar_h), wood_t, (245, 224, 200))
        m.box((-w - 0.07, -deep - 0.175, bar_h - 0.055), (w + 0.07, -deep - 0.155, bar_h + 0.005), wood_f, dark_trim, skip='Y')
        # Clerk-side under-bar shelves & ends.
        for x in (-w, w - 0.05):
            m.box((x, -0.34, 0), (x + 0.05, -0.02, bar_h - 0.06), wood_f, front_colour)
        for z in (0.12, 0.44, 0.74):
            m.box((-w + 0.05, -0.34, z), (w - 0.05, -0.04, z + 0.03), wood_f, front_colour)
        # Signature brass footrail + brackets along customer side.
        ry, rz = -deep - 0.16, 0.18
        m.rod((-w + 0.06, ry, rz), (w - 0.06, ry, rz), 0.022, STEEL, (224, 186, 102), sides=8)
        for bx in np.linspace(-w + 0.22, w - 0.22, max(2, round(width / 0.85))):
            m.rod((bx, ry, rz), (bx, -deep, rz), 0.015, STEEL, (200, 164, 86), sides=5)
            m.rod((bx, ry, 0), (bx, ry, rz), 0.015, STEEL, (200, 164, 86), sides=5)
        m.solid((-w - 0.07, -deep - 0.19, 0), (w + 0.07, 0.04, bar_h))
        s.occupies((-w - 0.07, -deep - 0.19, 0), (w + 0.07, 0.04, bar_h))
        s.keeps_free((-w, -deep - 1.15, 0), (w, -deep - 0.2, 2.0))
        s.keeps_free((-w, 0.05, 0), (w, 0.8, 2.0))
    elif style == 'hatch':
        # Serving hatch built into a partition wall with wooden sill, frame and half-raised shutter.
        wall_h, thick = 2.68, 0.18
        y0, y1 = -thick, 0.0
        pier = max(0.36, min(0.55, width * 0.2))
        open_top = min(height + 0.96, wall_h - 0.32)
        wall_tex = 'whiteceil_int' if front == WOOD else front
        wall_col = (242, 236, 224) if front == WOOD and front_colour == (255, 255, 255) else front_colour
        # Solid lower wall, left/right piers, upper header.
        m.box((-w, y0, 0), (w, y1, height - 0.05), wall_tex, wall_col, tile=2.0, solid=True)
        m.box((-w, y0, height - 0.05), (-w + pier, y1, wall_h), wall_tex, wall_col, tile=2.0, solid=True)
        m.box((w - pier, y0, height - 0.05), (w, y1, wall_h), wall_tex, wall_col, tile=2.0, solid=True)
        m.box((-w + pier, y0, open_top), (w - pier, y1, wall_h), wall_tex, wall_col, tile=2.0, solid=True)
        # Wainscot kick panel under the customer side of the hatch.
        m.box((-w, y0 - 0.015, 0), (w, y0, 0.12), WOOD, (125, 102, 82), skip='Y')
        # Deep serving sill projecting on both sides.
        m.box((-w + pier - 0.08, y0 - 0.24, height - 0.05), (w - pier + 0.08, y1 + 0.22, height), top, top_colour, solid=True)
        # Wooden casing frame around the hatch opening.
        for lx, rx in ((-w + pier, -w + pier + 0.045), (w - pier - 0.045, w - pier)):
            m.box((lx, y0 - 0.025, height), (rx, y1 + 0.025, open_top), WOOD, (145, 118, 92))
        m.box((-w + pier, y0 - 0.025, open_top - 0.05), (w - pier, y1 + 0.025, open_top), WOOD, (145, 118, 92))
        # Half-raised horizontal slatted shutter tucked near the top of the opening.
        shutter_low = open_top - 0.24
        for sz in np.arange(shutter_low, open_top - 0.05, 0.055):
            m.box((-w + pier + 0.045, y0 + 0.06, sz), (w - pier - 0.045, y0 + 0.09, sz + 0.048), 'cj_wood_dark', (198, 178, 152))
        m.box((-w + pier + 0.045, y0 + 0.05, shutter_low - 0.025), (w - pier - 0.045, y0 + 0.10, shutter_low), 'cj_black_metal')
        place_till_on = False
        s.occupies((-w, y0 - 0.24, 0), (w, y1 + 0.22, wall_h))
        s.keeps_free((-w, y0 - 1.1, 0), (w, y0 - 0.25, 2.0))
        s.keeps_free((-w, y1 + 0.23, 0), (w, y1 + 0.9, 2.0))
        if 'bell' in items:
            _counter_item(s, 'bell', -w + pier + 0.22, height, y_bell=y0 - 0.10)
    elif style == 'steel_kitchen':
        # Commercial stainless-steel prep / pass counter on tubular legs with undershelf and drawer apron.
        deep = 0.66
        h_k = 0.94 if height == 1.04 else height
        till_h = h_k
        steel_c = (214, 220, 224)
        # Rolled-edge stainless worktop.
        m.box((-w, -deep, h_k - 0.045), (w, 0.0, h_k), STEEL, steel_c)
        # Recessed apron with drawer fronts on clerk side.
        m.box((-w + 0.04, -deep + 0.04, h_k - 0.19), (w - 0.04, -0.04, h_k - 0.045), STEEL, (168, 174, 178))
        n_dr = max(2, round(width / 0.72))
        step = (width - 0.12) / n_dr
        for i in range(n_dr):
            dx0, dx1 = -w + 0.07 + i * step, -w + 0.05 + (i + 1) * step
            m.box((dx0, -0.04, h_k - 0.17), (dx1, -0.025, h_k - 0.065), STEEL, steel_c, skip='y')
            cx = (dx0 + dx1) / 2
            m.rod((cx - 0.07, -0.01, h_k - 0.115), (cx + 0.07, -0.01, h_k - 0.115), 0.008, 'chrome_tube4', sides=4)
        # Tubular steel legs with dark rubber feet.
        leg_xs = np.linspace(-w + 0.06, w - 0.06, max(2, round(width / 1.4) + 1))
        for lx in leg_xs:
            for ly in (-deep + 0.06, -0.06):
                m.rod((lx, ly, 0), (lx, ly, 0.03), 0.026, 'cj_black_metal', (48, 48, 52), sides=6)
                m.rod((lx, ly, 0.03), (lx, ly, h_k - 0.18), 0.022, 'chrome_tube4', (212, 218, 222), sides=6)
        # Lower stainless undershelf + two metal prep pans/pots.
        m.box((-w + 0.04, -deep + 0.04, 0.20), (w - 0.04, -0.04, 0.23), STEEL, (186, 190, 194))
        for px in (-w * 0.45, w * 0.25):
            m.vessel((px, -deep * 0.5, 0.23), 0.14, 0.12, 0.14, 0.09, (195, 198, 204), (80, 72, 64), sides=8)
        m.solid((-w, -deep, 0), (w, 0.0, h_k))
        s.occupies((-w, -deep, 0), (w, 0.0, h_k))
        s.keeps_free((-w, -deep - 0.95, 0), (w, -deep - 0.02, 2.0))
        s.keeps_free((-w, 0.02, 0), (w, 0.85, 2.0))
    elif style == 'post_office':
        # Old wooden post-office / bank teller desk with an upper brass grille and pass-through arches.
        deep = 0.64
        wood_d = 'bow_bar_top' if front == WOOD else front
        brass = (220, 184, 102)
        m.box((-w + 0.02, -deep + 0.03, 0), (w - 0.02, -0.34, 0.09), 'cj_black_metal', (48, 44, 40))
        m.box((-w, -deep, 0.09), (w, -0.34, height - 0.05), wood_d, front_colour)
        for x in (-w, w - 0.05):
            m.box((x, -0.34, 0), (x + 0.05, -0.02, height - 0.05), wood_d, front_colour)
        for z in (0.09, 0.42, 0.72):
            m.box((-w + 0.05, -0.34, z), (w - 0.05, -0.03, z + 0.03), wood_d, front_colour)
        # Thick counter top ledge.
        m.box((-w - 0.05, -deep - 0.08, height - 0.05), (w + 0.05, 0.04, height), 'cj_wood_dark' if top == WOOD else top, (240, 222, 198))
        # Raised mouldings on front face.
        n_bay = max(2, round(width / 0.85))
        step = width / n_bay
        for i in range(n_bay):
            x0, x1 = -w + i * step + 0.08, -w + (i + 1) * step - 0.08
            m.box((x0, -deep - 0.02, 0.19), (x1, -deep, height - 0.15), wood_d, tuple(int(c * 0.82) for c in front_colour), skip='Y')
            m.box((x0 + 0.05, -deep - 0.032, 0.25), (x1 - 0.05, -deep - 0.02, height - 0.21), wood_d, front_colour, skip='Y', light=1.18)
        # Upper wooden frame + brass grille screen (y = -deep + 0.07).
        top_z = height + 0.86
        gy = -deep + 0.07
        for i in range(n_bay + 1):
            px = -w + i * step
            px0 = min(max(px - 0.04, -w), w - 0.08)
            m.box((px0, gy - 0.04, height), (px0 + 0.08, gy + 0.04, top_z), wood_d, front_colour)
        m.box((-w - 0.04, gy - 0.06, top_z), (w + 0.04, gy + 0.06, top_z + 0.09), wood_d, front_colour)
        # Horizontal brass tie bars & vertical grille bars with bottom pass-through slot in each bay.
        for i in range(n_bay):
            x0, x1 = -w + i * step + 0.04, -w + (i + 1) * step - 0.04
            mid_x = (x0 + x1) / 2
            m.rod((x0, gy, height + 0.30), (x1, gy, height + 0.30), 0.011, STEEL, brass, sides=4)
            m.rod((x0, gy, height + 0.62), (x1, gy, height + 0.62), 0.011, STEEL, brass, sides=4)
            bars = np.linspace(x0 + 0.08, x1 - 0.08, max(5, round((x1 - x0) / 0.11)))
            for bx in bars:
                z_lo = height + 0.30 if abs(bx - mid_x) < 0.20 else height
                m.rod((bx, gy, z_lo), (bx, gy, top_z), 0.009, STEEL, brass, sides=4)
        m.solid((-w - 0.05, -deep - 0.08, 0), (w + 0.05, 0.04, height))
        m.solid((-w, gy - 0.05, height), (w, gy + 0.05, top_z + 0.09))
        s.occupies((-w - 0.05, -deep - 0.08, 0), (w + 0.05, 0.04, top_z + 0.09))
        s.keeps_free((-w, -deep - 1.05, 0), (w, -deep - 0.1, 2.0))
        s.keeps_free((-w, 0.05, 0), (w, 0.85, 2.0))
    elif style == 'low_desk':
        # Low sit-down customer/service desk (0.76 m high by default) with open knee-space and side pedestals.
        deep = 0.72
        desk_h = 0.76 if height == 1.04 else height
        till_h = desk_h
        m.box((-w - 0.04, -deep - 0.04, desk_h - 0.04), (w + 0.04, 0.04, desk_h), top, top_colour)
        # Modesty panel across customer side with recessed trim framing.
        m.box((-w + 0.04, -deep + 0.04, 0.18), (w - 0.04, -deep + 0.07, desk_h - 0.04), front, tuple(int(c * 0.85) for c in front_colour))
        ped_w = min(0.46, width * 0.26)
        peds = [(-w + 0.04, -w + 0.04 + ped_w), (w - 0.04 - ped_w, w - 0.04)] if width >= 1.6 else [(w - 0.04 - ped_w, w - 0.04)]
        if width < 1.6:
            m.box((-w + 0.04, -deep + 0.04, 0), (-w + 0.09, -0.04, desk_h - 0.04), front, front_colour)
        for px0, px1 in peds:
            m.box((px0 + 0.02, -deep + 0.09, 0), (px1 - 0.02, -0.06, 0.05), 'cj_black_metal', (52, 50, 48))
            m.box((px0, -deep + 0.07, 0.05), (px1, -0.04, desk_h - 0.04), front, front_colour)
            m.box((px0 + 0.05, -deep + 0.055, 0.14), (px1 - 0.05, -deep + 0.07, desk_h - 0.12), front, front_colour, skip='Y', light=1.1)
            for dr in range(3):
                dz = 0.08 + dr * ((desk_h - 0.16) / 3)
                m.box((px0 + 0.02, -0.04, dz), (px1 - 0.02, -0.025, dz + 0.15), front, front_colour, skip='y', light=1.08)
                cx = (px0 + px1) / 2
                m.box((cx - 0.06, -0.025, dz + 0.07), (cx + 0.06, -0.01, dz + 0.088), 'chrome_tube4', skip='y')
        m.solid((-w - 0.04, -deep - 0.04, 0), (w + 0.04, 0.04, desk_h))
        s.occupies((-w - 0.04, -deep - 0.04, 0), (w + 0.04, 0.04, desk_h))
        s.keeps_free((-w, -deep - 0.95, 0), (w, -deep - 0.05, 2.0))
        s.keeps_free((-w, 0.05, 0), (w, 0.85, 2.0))
    free = [-w + 0.3, -w * 0.2, w * 0.25, w - 0.3]
    s.random.shuffle(free)
    if place_till_on and till_opt:
        tx = s.random.choice((-1, 1)) * max(0.0, w - 0.44)
        ty = -0.14 if style == 'glass_case' else -0.34
        if till_opt is True:
            if style != 'glass_case':
                s.game(2369, tx, ty, till_h)
            else:
                _build_till(s, tx, ty, till_h, 'cash_box', spin=180)
        else:
            _build_till(s, tx, ty, till_h, till_opt, spin=180)
        free = [p for p in free if abs(p - tx) > 0.5]
    if place_till_on:
        for item, ix in zip(items, free):
            if style == 'glass_case' and item in ('papers', 'donuts', 'coffee', 'jar'):
                continue
            _counter_item(s, item, ix, till_h, y_bell=-0.16 if style == 'glass_case' else -0.48)
    m.make()
    if glass_mesh is not None:
        glass_mesh.make(glass=True)
    return s


def front_desk(place, at, facing, width=2.4, wood=WOOD, colour=(255, 255, 255), panel=(90, 105, 120), chair=True,
               items=('screen', 'phone', 'papers'), seed=0):
    """A reception or office desk with a high front for visitors. `at` is the middle of the edge where the worker sits,
    visitors are towards `facing`. items: any of 'screen', 'phone', 'papers', 'tray'."""
    s = Set(place, 'front desk', at, facing, seed)
    m, w = s.mesh, width / 2
    paint = dict(texture=wood, colour=colour)
    m.box((-w, -0.82, 0), (w, -0.74, 1.08), **paint)
    m.box((-w + 0.08, -0.84, 0.14), (w - 0.08, -0.82, 0.9), WHITE, panel, skip='Y')
    m.box((-w - 0.04, -0.9, 1.08), (w + 0.04, -0.66, 1.12), wood, (170, 140, 115))
    for x in (-w, w - 0.06):
        m.box((x, -0.74, 0), (x + 0.06, -0.02, 0.73), **paint)
    m.box((-w, -0.74, 0.73), (w, 0.02, 0.77), wood, (190, 165, 140))
    side = s.random.choice((-1, 1))
    x0, x1 = sorted((side * (w - 0.06), side * (w - 0.54)))
    m.box((x0, -0.7, 0.05), (x1, -0.05, 0.73), **paint)
    for z in (0.3, 0.53):
        m.box((x0 + 0.03, -0.05, z), (x1 - 0.03, -0.035, z + 0.18), skip='y', light=1.1, **paint)
        m.box(((x0 + x1) / 2 - 0.07, -0.035, z + 0.1), ((x0 + x1) / 2 + 0.07, -0.01, z + 0.12), STEEL, skip='y')
    m.solid((-w - 0.04, -0.9, 0), (w + 0.04, -0.66, 1.12))
    m.solid((-w, -0.74, 0), (w, 0.02, 0.77))
    places = {'screen': -side * (w - 0.45), 'phone': side * 0.2, 'papers': -side * 0.2, 'tray': side * (w - 0.35)}
    for item in items:
        x = places[item] + s.random.uniform(-0.05, 0.05)
        if item == 'screen':
            # A screen of 1992: a deep beige case, with its glass towards the worker.
            beige = dict(texture=WHITE, colour=(210, 200, 175))
            m.box((x - 0.14, -0.52, 0.77), (x + 0.14, -0.28, 0.82), **beige)
            m.box((x - 0.2, -0.64, 0.82), (x + 0.2, -0.3, 1.04), **beige)
            m.box((x - 0.16, -0.3, 0.85), (x + 0.16, -0.296, 1.01), STEEL, (40, 70, 60), skip='y')
            m.box((x - 0.2, -0.22, 0.77), (x + 0.2, -0.07, 0.795), WHITE, (195, 188, 170), skip='z')
        elif item == 'phone':
            m.box((x - 0.09, -0.3, 0.77), (x + 0.09, -0.1, 0.82), STEEL, DARK, skip='z')
            m.box((x - 0.12, -0.23, 0.82), (x + 0.12, -0.17, 0.855), STEEL, DARK)
        elif item == 'papers':
            for k in range(s.random.randint(2, 4)):
                dx = s.random.uniform(-0.025, 0.025)
                m.box((x - 0.11 + dx, -0.36, 0.77 + 0.005 * k), (x + 0.11 + dx, -0.07, 0.775 + 0.005 * k), WHITE, skip='z')
        elif item == 'tray':
            for z in (0.77, 0.84):
                m.box((x - 0.15, -0.46, z), (x + 0.15, -0.16, z + 0.015), STEEL, DARK)
                m.box((x - 0.12, -0.43, z + 0.015), (x + 0.12, -0.19, z + 0.03), WHITE, skip='z')
    if chair:
        thing = s.game(2356, -side * 0.15, 0.38, spin=180 + s.random.uniform(-25, 25))
        s.solid_game(thing, -side * 0.15, 0.38)
    m.make()
    s.occupies((-w - 0.04, -0.9, 0), (w + 0.04, 0.02, 1.12))
    s.keeps_free((-w, -1.9, 0), (w, -0.91, 2.0))
    s.keeps_free((-w, 0.66, 0), (w, 0.95, 2.0))
    return s


def shelves(place, at, facing, units=2, levels=4, goods=('tins', 'jars', 'cans'), double=False, frame=STEEL,
            colour=(150, 155, 160), height=1.8, empty=0.12, seed=0):
    """Racks with goods, 1 m wide each, with their backs to the wall. double=True: goods on both sides, for an aisle, and
    `at` is then the middle of one side. goods: names of GOODS and OWN_GOODS. empty: the share of gaps."""
    s = Set(place, 'shelves', at, facing, seed)
    m, w, one = s.mesh, units / 2, 0.42
    deep = one * 2 if double else one
    paint = dict(texture=frame, colour=colour)
    for x in np.linspace(-w, w, units + 1):
        x0 = min(max(x - 0.015, -w), w - 0.03)
        m.box((x0, -deep, 0), (x0 + 0.03, -0.02, height), **paint)
    # The back panel ends a little before the outer faces of the end panels, so that it does not show on them.
    inner = w - 0.004
    m.box((-inner, -one - 0.012 if double else -0.032, 0.1), (inner, -one + 0.012 if double else -0.012, height), WHITE, (185, 188, 190))
    step = (height - 0.1) / levels
    sides = [(-deep, 1)] + ([(-0.02, -1)] if double else [])
    for level in range(levels + 1):
        z = 0.08 + level * step
        m.box((-w + 0.03, -deep, z), (w - 0.03, -0.03, z + 0.025), **paint)
        if level == levels:
            break
        for edge, inward in sides:
            x = -w + 0.05
            while x < w - 0.15:
                kind = s.random.choice(goods)
                if kind in OWN_GOODS:
                    x = _own_row(s, kind, x, min(w - 0.05, x + s.random.uniform(0.3, 0.6)), edge + inward * 0.03, z + 0.025,
                                 step - 0.05, inward, empty)
                    continue
                texture, tall, long, repeat = GOODS[kind]
                tall = min(tall, step - 0.06)
                wide = s.random.uniform(0.3, 0.6) if repeat else s.random.uniform(0.16, 0.3)
                wide = min(wide, w - 0.05 - x)
                if texture == 'chipboard_256128':
                    tall *= s.random.uniform(0.55, 1.0)
                filled = s.random.random() >= empty
                if filled and texture is None:
                    _bottles(s, x, x + wide, edge + inward * 0.09, z + 0.025, tall)
                elif filled:
                    y = edge + inward * s.random.uniform(0.02, 0.05)
                    y0, y1 = sorted((y, y + inward * long))
                    tint = s.random.choice(((255, 255, 255), (235, 230, 222), (220, 232, 240)))
                    if texture == 'chipboard_256128':
                        tint = s.random.choice(((255, 255, 255), (205, 185, 160), (240, 225, 185), (185, 170, 155)))
                    picture = dict(texture=texture, colour=tint, tile=1.0)
                    front = 'y' if inward > 0 else 'Y'
                    # A row of the same product, or one box with its picture on the front.
                    box = ((x, y0, z + 0.025), (x + wide, y1, z + 0.025 + tall))
                    if repeat:
                        picture = dict(texture=texture, colour=tint, fit=True)
                        count = max(1, round(wide / repeat))
                        for k in range(count):
                            a, b = x + wide * k / count, x + wide * (k + 1) / count
                            m.box((a, y0, box[0][2]), (b, y1, box[1][2]), STEEL, (105, 100, 95), skip='z' + front)
                            m.face([(a, y0 if inward > 0 else y1, box[0][2]), (b, y0 if inward > 0 else y1, box[0][2]),
                                    (b, y0 if inward > 0 else y1, box[1][2]), (a, y0 if inward > 0 else y1, box[1][2])], (0, -inward, 0), **picture)
                    else:
                        m.box(*box, 'chipboard_256128', skip='z', faces={front: dict(texture=texture, colour=tint, fit=True)})
                        if texture == 'chipboard_256128':
                            # A strip of tape, or a label with the address.
                            y_ = y0 - 0.002 if inward > 0 else y1 + 0.002
                            if s.random.random() < 0.5:
                                a, b, low, high, c = 0.42, 0.58, 0.0, 1.0, (150, 115, 75)
                            else:
                                a, b, low, high, c = 0.15, 0.7, 0.35, 0.75, (240, 238, 230)
                            ring = [(x + wide * a, z + 0.025 + tall * low), (x + wide * b, z + 0.025 + tall * low),
                                    (x + wide * b, z + 0.025 + tall * high), (x + wide * a, z + 0.025 + tall * high)]
                            m.face([(px, y_, pz) for px, pz in ring], (0, -inward, 0), WHITE, c)
                x += wide + s.random.uniform(0.02, 0.07)
    m.solid((-w, -deep, 0), (w, -0.012, height))
    m.make()
    s.occupies((-w, -deep, 0), (w, -0.012, height))
    s.keeps_free((-w, -deep - 0.9, 0), (w, -deep - 0.01, 2.0))
    if double:
        s.keeps_free((-w, 0.0, 0), (w, 0.9, 2.0))
    return s


def _own_row(s, kind, x0, x1, front, z, room, inward, empty, back=False):
    """A row of one packet of OWN_GOODS from x0 towards x1, in a level that is `room` metres high. Return where the next row
    starts. The packets touch each other, so the row has one lid and two ends. back=True closes it behind too, for a row
    that people can see from there."""
    width, height, depth = OWN_GOODS[kind][:3]
    label, scale = s.random.randrange(len(OWN_GOODS[kind][4])), min(1.0, room / height)
    pitch = width + 0.008
    count = max(1, int((x1 - x0 + 0.01) / pitch))
    end = x0 + count * pitch
    if end > x1 + 0.02:
        return x1 + 1.0  # no room for one more
    if s.random.random() >= empty:
        tiers = 2 if kind == 'soup' and 2 * height <= room else 1
        for k in range(count):
            for tier in range(tiers):
                above = back and lid_height(kind) < height  # a neck above the lid, which people see from behind
                s.mesh.packet_front(kind, label, x0 + (k + 0.5) * pitch, front, z + tier * height, inward, pitch, scale, above)
        ys = front, front + inward * depth
        zs = z, z + (tiers - 1) * height + lid_height(kind, scale)
        s.mesh.packet_lid(kind, label, (x0, end), ys, zs[1])
        for x, normal in ((x0, -1), (end, 1)):
            s.mesh.packet_side(kind, label, x, ys, zs, normal)
        if back:
            s.mesh.face([(x0, ys[1], zs[0]), (end, ys[1], zs[0]), (end, ys[1], zs[1]), (x0, ys[1], zs[1])], (0, inward, 0),
                        SHEET, uv=[packet_colour(kind, label)] * 4)
    return end + s.random.uniform(0.02, 0.06)


def _bottles(s, x0, x1, y, z, tall):
    colour = s.random.choice(((60, 110, 60), (140, 80, 30), (200, 215, 220), (150, 40, 40), (70, 60, 50)))
    label = s.random.choice(((235, 225, 195), (215, 190, 90), (225, 225, 225), (190, 60, 50)))
    for x in np.arange(x0 + 0.045, x1 - 0.04, 0.095):
        s.mesh.rod((x, y, z), (x, y, z + tall * 0.62), 0.04, STEEL, colour, sides=7)
        s.mesh.rod((x, y, z + tall * 0.18), (x, y, z + tall * 0.45), 0.042, WHITE, label, sides=7, caps=False)
        s.mesh.rod((x, y, z + tall * 0.62), (x, y, z + tall * 0.74), 0.04, STEEL, colour, sides=7, caps=False, end_radius=0.015)
        s.mesh.rod((x, y, z + tall * 0.74), (x, y, z + tall), 0.015, STEEL, colour, sides=7)


def _dryer_door(m, x, y, z):
    """The round door of the washing machine of the game, with a steel ring that stands out from the front."""
    ring = [(math.cos(a), math.sin(a)) for a in np.arange(20) * math.pi / 10]
    m.face([(x + 0.26 * c, y - 0.03, z + 0.26 * n) for c, n in ring], (0, -1, 0), 'washmchne_1', light=1.0,
           uv=[((128 + 88 * c) / 256, (232 - 88 * n) / 512) for c, n in ring])
    for (c, n), (d, o) in zip(ring, ring[1:] + ring[:1]):
        outer = [(x + 0.29 * c, y, z + 0.29 * n), (x + 0.29 * d, y, z + 0.29 * o)]
        inner = [(x + 0.26 * d, y - 0.03, z + 0.26 * o), (x + 0.26 * c, y - 0.03, z + 0.26 * n)]
        m.face(outer + inner, (c + d, -1.2, n + o), 'chrome_tube4', tile=0.3, light=1.1)


MACHINES = {'sprunk': 1775, 'snacks': 1776, 'soda': 1209}


def drinks_machine(place, at, facing, kinds=('sprunk',), gap=0.12, waste_bin=True, seed=0):
    """Vending machines side by side with their backs to the wall, and 1 m free before them. kinds: names of MACHINES."""
    s = Set(place, 'machines', at, facing, seed)
    m = s.mesh
    widths = [1.21 if k != 'soda' else 1.13 for k in kinds]
    total = sum(widths) + gap * (len(kinds) - 1)
    x, deepest = -total / 2, 0
    for kind, width in zip(kinds, widths):
        thing = s.game(MACHINES[kind], x + width / 2, -0.04, back=True, drop_first=True)
        deepest = max(deepest, thing.size[1])
        s.solid_game(thing, x + width / 2, -0.04 - thing.size[1] / 2)
        x += width + gap
    if waste_bin:
        side = s.random.choice((-1, 1))
        cx = side * (total / 2 + 0.25)
        m.vessel((cx, -0.24, 0), 0.62, 0.14, 0.18, 0.5, (95, 105, 110), (25, 25, 25))
        m.rod((cx, -0.24, 0.6), (cx, -0.24, 0.66), 0.185, colour=DARK, sides=10, caps=False, inside=True)
        m.solid((cx - 0.18, -0.42, 0), (cx + 0.18, -0.06, 0.66))
        s.occupies((cx - 0.18, -0.42, 0), (cx + 0.18, -0.06, 0.66))
    m.make()
    s.keeps_free((-total / 2, -deepest - 1.05, 0), (total / 2, -deepest - 0.06, 2.0))
    return s


def booth(place, at, facing, colour=None, table=(235, 232, 220), plates=1, seed=0):
    """A diner booth for four with the end of its table at the wall. colour=None: the booth of the game. With a colour we
    build the benches and the table, and `table` is the colour of the table top."""
    s = Set(place, 'booth', at, facing, seed)
    m, deep = s.mesh, 1.64
    mid = -0.04 - deep / 2
    if colour is None:
        s.game(2027, 0, -0.04, back=True)
        for side in (-1, 1):
            m.solid((min(side * 0.55, side * 1.23), -0.04 - deep, 0), (max(side * 0.55, side * 1.23), -0.04, 1.1))
        m.solid((-0.45, -0.04 - deep, 0), (0.45, -0.04, 0.82))
        top = 0.8
    else:
        leather = dict(texture=LEATHER, colour=colour, fit=True)
        for side in (-1, 1):
            a, b = sorted((side * 0.55, side * 1.12))
            back0, back1 = sorted((side * 1.02, side * 1.2))
            m.box((a + 0.03, -0.04 - deep + 0.03, 0), (b - 0.03, -0.07, 0.3), WOOD, (110, 85, 70))
            m.box((a + 0.02, -0.04 - deep + 0.01, 0.08), (b - 0.02, -0.05, 0.11), 'chrome_tube4')
            # Two seat cushions, and a back of four padded rolls, each with its own stitched edge.
            for k in range(2):
                y = -0.04 - deep + k * deep / 2
                m.box((a, y + 0.004, 0.3), (b, y + deep / 2 - 0.004, 0.47), **leather)
            m.box((back0 + 0.02, -0.04 - deep, 0.3), (back1, -0.04, 1.02), LEATHER, colour, fit=False, tile=4.0)
            for k in range(4):
                y = -0.04 - deep + k * deep / 4
                face = side * 1.02 - side * 0.035
                m.box((min(face, side * 1.04), y + 0.006, 0.5), (max(face, side * 1.04), y + deep / 4 - 0.006, 1.0),
                      skip='x' if side < 0 else 'X', light=1.1, **leather)
            m.box((back0 - 0.012, -0.05 - deep, 1.02), (back1 + 0.012, -0.03, 1.08), WOOD, (150, 120, 100))
            m.solid((min(a, back0), -0.04 - deep, 0), (max(b, back1), -0.04, 1.08))
        m.rod((0, mid, 0), (0, mid, 0.03), 0.22, sides=10)
        m.rod((0, mid, 0.03), (0, mid, 0.73), 0.05)
        m.box((-0.42, -0.04 - deep + 0.04, 0.73), (0.42, -0.04, 0.775), STEEL, (190, 192, 196))
        m.box((-0.39, -0.04 - deep + 0.07, 0.775), (0.39, -0.07, 0.778), WHITE, table, skip='z')
        m.solid((-0.42, -0.04 - deep + 0.04, 0), (0.42, -0.04, 0.775))
        top = 0.78
        for x, c in ((-0.09, (190, 35, 30)), (0.09, (225, 180, 30))):
            m.rod((x, -0.14, top), (x, -0.14, top + 0.14), 0.033, WHITE, c)
            m.rod((x, -0.14, top + 0.14), (x, -0.14, top + 0.18), 0.022, WHITE, c, end_radius=0.006)
        m.box((-0.045, -0.22, top), (0.045, -0.12, top + 0.11), STEEL, skip='z')
    # A plate with its mug is half a metre wide, so two fit on the table.
    spots = [(-0.14, mid - 0.45), (0.14, mid + 0.08)]
    s.random.shuffle(spots)
    for x, y in spots[:plates]:
        s.game(2829, x, y, top, spin=s.random.uniform(0, 360))
    m.make()
    s.occupies((-1.23, -0.04 - deep, 0), (1.23, -0.04, 1.1))
    s.keeps_free((-0.5, -deep - 1.04, 0), (0.5, -deep - 0.05, 2.0))
    return s


def stools(place, at, facing, count=4, spacing=0.82, colour=None, high=True, seed=0):
    """A row of stools before a counter. `at` is the middle of the customer face of the counter. colour=None: the stools of
    the game with red seats. With a colour we build steel stools. high=False: low stools for a low counter."""
    s = Set(place, 'stools', at, facing, seed)
    s.note['seats'] = True  # people sit in the space before a counter
    m = s.mesh
    seat = 0.74 if high else 0.52
    for i in range(count):
        x = (i - (count - 1) / 2) * spacing + s.random.uniform(-0.05, 0.05)
        y = -0.36 - s.random.uniform(0, 0.12)
        if colour is None:
            s.game(2350 if high else 1805, x, y, spin=s.random.uniform(0, 360))
        else:
            m.rod((x, y, 0), (x, y, 0.03), 0.2, sides=10)
            m.rod((x, y, 0.03), (x, y, seat - 0.07), 0.035)
            for k in range(8):
                a, b = (np.array((x + 0.15 * math.cos(j * math.pi / 4), y + 0.15 * math.sin(j * math.pi / 4), 0.25)) for j in (k, k + 1))
                m.rod(a, b, 0.014, colour=(120, 125, 130), sides=5, caps=False)
            m.rod((x - 0.15, y, 0.25), (x + 0.15, y, 0.25), 0.011, colour=(120, 125, 130), sides=5)
            m.rod((x, y, seat - 0.07), (x, y, seat - 0.05), 0.17, sides=12)
            m.rod((x, y, seat - 0.05), (x, y, seat), 0.165, 'mp_cloth_subwall', colour, sides=12)
        m.solid((x - 0.17, y - 0.17, 0), (x + 0.17, y + 0.17, seat))
        s.occupies((x - 0.17, y - 0.17, 0), (x + 0.17, y + 0.17, seat))
    m.make()
    return s


def washers(place, at, facing, count=4, dryers=False, colour=(255, 255, 255), baskets=1, seed=0):
    """A row of coin washing machines with their backs to the wall. dryers=True: steel dryers, two high, instead."""
    s = Set(place, 'washers', at, facing, seed)
    m, wide, deep = s.mesh, 0.72, 0.74
    w = count * wide / 2
    for i in range(count):
        x0, x1 = -w + i * wide + 0.02, -w + (i + 1) * wide - 0.02
        cx = (x0 + x1) / 2
        m.box((x0 + 0.02, -deep + 0.04, 0), (x1 - 0.02, -0.04, 0.1), STEEL, DARK)
        if dryers:
            m.box((x0, -deep, 0.1), (x1, -0.02, 1.9), STEEL, colour)
            for z in (0.56, 1.34):
                _dryer_door(m, cx, -deep, z)
                m.box((x0 + 0.06, -deep - 0.012, z + 0.34), (x1 - 0.06, -deep, z + 0.43), STEEL, (95, 98, 104), skip='Y')
                for k in range(2):
                    m.box((cx + 0.06 + k * 0.09, -deep - 0.02, z + 0.36), (cx + 0.11 + k * 0.09, -deep - 0.012, z + 0.41), WHITE,
                          (220, 215, 190), skip='Y')
        else:
            front = dict(texture='washmchne_1', colour=colour, fit=True)
            m.box((x0, -deep, 0.1), (x1, -0.02, 1.0), WHITE, colour, faces={'y': front})
            m.box((x0, -0.16, 1.0), (x1, -0.02, 1.14), WHITE, (215, 218, 222))
            for k in range(3):
                m.box((x0 + 0.08 + k * 0.1, -0.175, 1.05), (x0 + 0.13 + k * 0.1, -0.16, 1.09), STEEL, DARK, skip='Y')
            if s.random.random() < 0.3:  # a lid that somebody left open, seen as a dark slot
                m.box((x0 + 0.1, -deep + 0.12, 1.0), (x1 - 0.1, -0.22, 1.003), STEEL, (30, 30, 34), skip='z')
    height = 1.9 if dryers else 1.14
    m.solid((-w, -deep, 0), (w, -0.02, height))
    for i in s.random.sample(range(count), min(baskets, count)):
        x = -w + (i + 0.5) * wide + s.random.uniform(-0.08, 0.08)
        if dryers:
            continue
        for k, c in enumerate(((225, 225, 228), (120, 140, 190), (200, 120, 110))):
            z = 1.0 + 0.04 * k
            m.box((x - 0.2 + 0.03 * k, -deep + 0.08 + 0.02 * k, z), (x + 0.18 - 0.02 * k, -0.3, z + 0.04), 'mp_cloth_subwall', c, skip='z')
    m.make()
    s.occupies((-w, -deep, 0), (w, -0.02, height))
    s.keeps_free((-w, -deep - 1.05, 0), (w, -deep - 0.02, 2.0))
    return s


# ---- Homes
# Parts for the models of the game that lack them. `at` is a point of the building, and front is where the part looks to.

def tap(place, at, facing, reach=0.16, high=0.17, seed=0):
    """A chrome tap with two handles, for a sink or basin of the game that has none. `at` is the point on the rim behind the bowl
    where the tap stands. reach: how far the spout goes over the bowl."""
    s = Set(place, 'tap', at, facing, seed)
    m, chrome = s.mesh, 'chrome_tube4'
    m.rod((0, 0, 0), (0, 0, high), 0.018, chrome, sides=4)
    m.rod((0, 0, high), (0, -reach, high), 0.015, chrome, sides=4)
    m.rod((0, -reach, high), (0, -reach, high - 0.05), 0.013, chrome, sides=4)
    for x, colour in ((-0.09, (230, 120, 100)), (0.09, (110, 150, 235))):
        m.rod((x, 0, 0), (x, 0, 0.055), 0.014, chrome, sides=4)
        m.rod((x - 0.03, 0, 0.065), (x + 0.03, 0, 0.065), 0.012, chrome, sides=4)
        m.rod((x, 0, 0.074), (x, 0, 0.088), 0.014, STEEL, colour, sides=4)
    m.make()
    return s


def cooker(place, at, facing, colour=(232, 232, 228), splash=True, width=0.66, deep=0.62, seed=0):
    """A kitchen cooker with four rings, knobs and an oven door with a window. `at` is the floor point at the wall behind it.
    splash: a low back wall with the clock."""
    s = Set(place, 'cooker', at, facing, seed)
    m, w, chrome = s.mesh, width / 2, 'chrome_tube4'
    enamel = dict(texture=WHITE, colour=colour)
    m.box((-w + 0.03, -deep + 0.05, 0), (w - 0.03, -0.03, 0.07), STEEL, DARK, skip='z')
    m.box((-w, -deep, 0.07), (w, -0.02, 0.88), **enamel)
    m.box((-w, -deep - 0.015, 0.88), (w, -0.02, 0.91), STEEL, (185, 188, 192))  # the hob
    for k, x in enumerate((-0.23 * width / 0.66, 0.23 * width / 0.66)):
        for j, y in enumerate((-0.19, -0.45)):
            radius = 0.11 if (k + j) % 2 == 0 else 0.085
            for size, z, shade in ((radius, 0.916, (38, 38, 42)), (radius * 0.62, 0.919, (95, 95, 100)),
                                   (radius * 0.3, 0.922, (30, 30, 34))):
                ring = [(x + size * math.cos(a), y * deep / 0.62 + size * math.sin(a), z) for a in np.arange(8) * math.pi / 4]
                m.face(ring, (0, 0, 1), STEEL, shade)
    for k in range(4):
        x = -w + 0.09 + k * (width - 0.18) / 3
        m.rod((x, -deep, 0.82), (x, -deep - 0.035, 0.82), 0.024, STEEL, DARK, sides=4)
        m.box((x - 0.004, -deep - 0.038, 0.82), (x + 0.004, -deep - 0.035, 0.842), WHITE, skip='Y')
    m.box((-w + 0.035, -deep - 0.012, 0.22), (w - 0.035, -deep, 0.74), **enamel, skip='Y', light=1.08)  # the oven door
    m.box((-w + 0.11, -deep - 0.016, 0.33), (w - 0.11, -deep - 0.012, 0.6), STEEL, (42, 46, 52), skip='Y')
    m.rod((-w + 0.09, -deep - 0.045, 0.685), (w - 0.09, -deep - 0.045, 0.685), 0.016, chrome, sides=5, caps=False)
    for x in (-w + 0.11, w - 0.11):
        m.box((x - 0.012, -deep - 0.045, 0.675), (x + 0.012, -deep - 0.012, 0.695), chrome, skip='Y')
    m.box((-w + 0.035, -deep - 0.006, 0.09), (w - 0.035, -deep, 0.19), **enamel, skip='Y', light=0.9)  # the drawer
    if splash:
        m.box((-w, -0.1, 0.91), (w, -0.02, 1.12), **enamel)
        m.box((-0.07, -0.106, 0.98), (0.07, -0.1, 1.06), STEEL, (40, 70, 60), skip='Y')
    m.solid((-w, -deep, 0), (w, -0.02, 0.91))
    m.make()
    s.occupies((-w, -deep, 0), (w, -0.02, 0.91))
    return s


def telephone(place, at, facing, colour=(150, 40, 35), seed=0):
    """A desk telephone with keys, a handset and a cord. `at` is the point under its middle, the keys look to `facing`."""
    s = Set(place, 'telephone', at, facing, seed)
    m = s.mesh
    dark = tuple(int(c * 0.6) for c in colour)
    # The base is low in front and higher at the back, where the handset rests.
    m.box((-0.11, -0.1, 0), (0.11, 0.1, 0.03), WHITE, colour)
    m.box((-0.11, 0.02, 0.03), (0.11, 0.1, 0.065), WHITE, colour)
    for u in (-0.08, 0.08):
        m.box((u - 0.022, 0.035, 0.065), (u + 0.022, 0.095, 0.09), WHITE, dark)
    for u in (-0.03, 0.0, 0.03):
        for v in (-0.08, -0.055, -0.03, -0.005):
            m.face([(u - 0.01, v - 0.008, 0.031), (u + 0.01, v - 0.008, 0.031), (u + 0.01, v + 0.008, 0.031),
                    (u - 0.01, v + 0.008, 0.031)], (0, 0, 1), WHITE, (232, 228, 215))
    for u in (-0.082, 0.082):
        m.box((u - 0.032, 0.035, 0.09), (u + 0.032, 0.095, 0.12), WHITE, colour)
    m.box((-0.082, 0.047, 0.11), (0.082, 0.083, 0.135), WHITE, colour)
    points = [(-0.11, 0.06, 0.02)] + [(-0.135 - 0.012 * (k % 2), 0.05 - 0.022 * k, 0.008) for k in range(6)] + [(-0.11, -0.085, 0.015)]
    for a, b in zip(points, points[1:]):
        m.rod(a, b, 0.005, WHITE, dark, sides=3)
    m.solid((-0.11, -0.1, 0), (0.11, 0.1, 0.135))
    m.make()
    return s


def drinks(place, at, facing, width, levels, rows=2, seed=0):
    """Bottles for an empty cooler of the game. `at` is the floor point under the middle of the front row, the fronts look to
    `facing`. levels: the heights of the shelves over the floor. A bottle is only its front, so it costs 8 triangles."""
    s = Set(place, 'drinks', at, facing, seed)
    m = s.mesh
    colours = ((70, 130, 60), (150, 80, 30), (200, 60, 50), (60, 110, 170), (225, 170, 40))
    for z in levels:
        for row in range(rows):
            y = row * 0.11
            colour = s.random.choice(colours)
            for x in np.arange(-width / 2 + 0.045 + row * 0.047, width / 2 - 0.035, 0.095):
                for ring, paint in (([(-0.036, 0), (0.036, 0), (0.036, 0.15), (0.014, 0.2), (0.014, 0.26), (-0.014, 0.26),
                                      (-0.014, 0.2), (-0.036, 0.15)], colour),
                                    ([(-0.037, 0.04), (0.037, 0.04), (0.037, 0.11), (-0.037, 0.11)], (232, 225, 205))):
                    front = y - 0.002 * (paint != colour)
                    m.face([(x + dx, front, z + dz) for dx, dz in ring], (0, -1, 0), WHITE, paint)
    m.solid((-width / 2, -0.04, min(levels)), (width / 2, rows * 0.11 - 0.04, max(levels) + 0.26))  # the cooler around them is solid too
    m.make()
    return s


def cup(place, at, facing=0, colour=(214, 66, 52), mug=False, seed=0):
    """A paper cup of 10 cm with a lid, or a mug with a handle. `at` is the point under its middle."""
    s = Set(place, 'cup', at, facing, seed)
    m = s.mesh
    if mug:
        m.rod((0, 0, 0), (0, 0, 0.07), 0.04, WHITE, colour, sides=9, caps=False)
        m.rod((0, 0, 0.07), (0, 0, 0.095), 0.04, WHITE, colour, sides=9, caps=False, inside=True)  # people see the inner side above the coffee
        m.rod((0, 0, 0.05), (0, 0, 0.07), 0.03, STEEL, (70, 42, 25), sides=9, end_radius=0.04)  # the coffee, which meets the inner side
        for a, b in (((0.038, 0.078), (0.065, 0.072)), ((0.065, 0.072), (0.065, 0.035)), ((0.065, 0.035), (0.038, 0.026))):
            m.rod((a[0], 0, a[1]), (b[0], 0, b[1]), 0.007, WHITE, colour, sides=5, caps=False)
    else:
        m.rod((0, 0, 0), (0, 0, 0.1), 0.028, WHITE, (240, 238, 232), sides=9, end_radius=0.039)
        m.rod((0, 0, 0.032), (0, 0, 0.066), 0.033, WHITE, colour, sides=9, caps=False, end_radius=0.037)
        m.rod((0, 0, 0.1), (0, 0, 0.11), 0.042, WHITE, (250, 250, 250), sides=9, end_radius=0.036)
    m.solid((-0.045, -0.045, 0), (0.045, 0.045, 0.11))
    m.make()
    return s


def bathroom(place, at, facing, width=2.0, mirror='cabinet', basin=2523, tiles='mp_gs_kitchwall', tile_colour=(255, 255, 255),
             towel=(90, 140, 150), tub=False, seed=0):
    """A toilet and a basin with a mirror, backs to one wall, which is `at`. width: 1.8 at least, 3.4 with a tub.
    mirror: 'real' shows the player, 'cabinet' is a small steel cabinet. basin: 2523 with taps. 2739 has none.
    tiles: a texture for the wall up to 1.4 m, or None."""
    assert width >= (3.4 if tub else 1.8), 'too narrow for a bathroom'
    s = Set(place, 'bathroom', at, facing, seed)
    m, w = s.mesh, width / 2
    side = s.random.choice((-1, 1))
    if tiles:
        m.box((-w, -0.02, 0), (w, 0, 1.4), tiles, tile_colour, 1.2, skip='YxXz')
    tx = -side * (0.45 if not tub else 0.2)
    bx = side * (0.45 if not tub else 0.7)
    toilet = s.game(2514, tx, -0.03, back=True)
    s.solid_game(toilet, tx, -0.03 - toilet.size[1] / 2)
    sink = s.game(basin, bx, -0.03, back=True)
    s.solid_game(sink, bx, -0.03 - sink.size[1] / 2)
    if tub:
        # The bath runs along the side wall, with its taps at one end.
        x = -side * (w - 0.51)
        bath = s.game(2526, x, -0.04, back=True, spin=90 * side)
        s.solid_game(bath, x, -0.04 - bath.size[1] / 2)
    # Paper on a holder beside the toilet, and a towel beside the basin.
    px = tx - side * 0.34 if not tub else tx + side * 0.34
    m.box((px - 0.09, -0.05, 0.72), (px + 0.09, -0.02, 0.75), STEEL, skip='Y')
    m.rod((px - 0.055, -0.09, 0.69), (px + 0.055, -0.09, 0.69), 0.055, WHITE)
    hx = bx + side * 0.46
    if abs(hx) < w - 0.16:
        m.rod((hx - 0.2, -0.07, 1.18), (hx + 0.2, -0.07, 1.18), 0.012)
        m.box((hx - 0.15, -0.095, 0.7), (hx + 0.15, -0.085, 1.19), 'mp_cloth_subwall', towel)
        m.box((hx - 0.15, -0.055, 0.85), (hx + 0.15, -0.045, 1.19), 'mp_cloth_subwall', towel)
    frame = (bx - 0.3, bx + 0.3, 1.2, 1.85)
    x0, x1, z0, z1 = frame
    if mirror == 'cabinet':
        m.box((x0, -0.13, z0), (x1, -0.02, z1), WHITE, (225, 228, 230))
        m.box((x0 + 0.04, -0.135, z0 + 0.04), (x1 - 0.04, -0.13, z1 - 0.04), STEEL, (200, 225, 235), skip='Y', light=1.15)
    else:
        m.box((x0 - 0.035, -0.045, z0 - 0.035), (x1 + 0.035, -0.02, z0), WOOD)
        m.box((x0 - 0.035, -0.045, z1), (x1 + 0.035, -0.02, z1 + 0.035), WOOD)
        for a in (x0 - 0.035, x1):
            m.box((a, -0.045, z0), (a + 0.035, -0.02, z1), WOOD)
        m.box((x0, -0.024, z0), (x1, -0.022, z1), STEEL, (190, 205, 210), skip='YxXzZ')
    lamp = 1.98
    m.box((bx - 0.2, -0.07, lamp), (bx + 0.2, -0.02, lamp + 0.07), WHITE, (255, 250, 220), light=1.3)
    m.make()
    if mirror == 'real':
        corners = [s.world(*q) for q in ((x0, -0.04, z0), (x1, -0.04, z0), (x1, -0.04, z1), (x0, -0.04, z1))]
        place.mirror('%sBathroom%d' % (place.name, len(place.sets)), corners, deep=2.5)
    s.keeps_free((min(tx, bx) - 0.3, -1.45, 0), (max(tx, bx) + 0.3, -0.72, 2.0))
    return s


# Kitchen units of the game: style -> name of the unit -> (model, width)
KITCHENS = {
    'steel': {'fridge': (2147, 0.97), 'cooker': (2339, 1.0), 'sink': (2132, 2.0), 'unit': (2134, 1.0), 'tall': (2141, 1.0)},
    'green': {'fridge': (2147, 0.97), 'cooker': (2339, 1.0), 'sink': (2160, 1.37), 'unit': (2156, 1.37), 'washer': (2337, 1.0), 'small': (2335, 1.0)},
    'marble': {'fridge': (2147, 0.97), 'sink': (2136, 1.99), 'unit': (2139, 0.99), 'washer': (2303, 0.99)},
}


def kitchen(place, at, facing, units=('fridge', 'sink', 'unit', 'cooker'), style='steel', splash='mp_gs_kitchwall',
            splash_colour=(255, 255, 255), wall_shelf=True, things=2, seed=0):
    """Kitchen units in a row along a wall, from left to right. style: a name of KITCHENS. units: names of that style.
    splash: the texture of the wall behind the units, or None. things: how many things stand on the units."""
    s = Set(place, 'kitchen', at, facing, seed)
    m = s.mesh
    total = sum(KITCHENS[style][u][1] for u in units)
    x, tops = -total / 2, []
    for name in units:
        number, width = KITCHENS[style][name]
        thing = s.game(number, x + width / 2, -0.03, back=True)
        s.solid_game(thing, x + width / 2, -0.03 - thing.size[1] / 2)
        if name in ('unit', 'washer', 'small'):
            tops.append((x + width / 2, thing.size[2]))
        elif name == 'cooker':  # the cooker of the game looks like a cupboard: we give it rings on top and knobs in front
            middle, top, front = x + width / 2, thing.size[2] + 0.004, -0.03 - thing.size[1]
            for cx, cy in ((middle + dx, -0.03 - thing.size[1] / 2 + dy) for dx in (-0.21, 0.21) for dy in (-0.15, 0.15)):
                ring = [(cx + 0.11 * math.cos(k * math.pi / 4), cy + 0.11 * math.sin(k * math.pi / 4), top) for k in range(8)]
                m.face(ring, (0, 0, 1), WHITE, DARK)
            for k in range(4):
                kx = middle - 0.24 + k * 0.16
                ring = [(kx - 0.022, thing.size[2] - 0.13), (kx + 0.022, thing.size[2] - 0.13), (kx + 0.022, thing.size[2] - 0.085),
                        (kx - 0.022, thing.size[2] - 0.085)]
                m.face([(px, front - 0.012, pz) for px, pz in ring], (0, -1, 0), WHITE, DARK)
        x += width
    if splash:
        m.box((-total / 2, -0.02, 0.9), (total / 2, 0, 1.5), splash, splash_colour, 1.2, skip='YxX')
    if wall_shelf and tops:
        for cx, _ in tops:
            m.box((cx - 0.45, -0.28, 1.62), (cx + 0.45, -0.02, 1.65), WOOD)
            for k in range(s.random.randint(3, 6)):
                px = cx - 0.36 + k * 0.14
                m.rod((px, -0.15, 1.65), (px, -0.15, 1.65 + s.random.uniform(0.1, 0.19)), 0.055, WHITE,
                      s.random.choice(((230, 230, 225), (170, 60, 50), (70, 110, 150), (215, 185, 80))), sides=6)
    for (cx, high), number in zip(tops, s.random.sample([2831, 2829, 2821, 2500], 4)[:things]):
        s.game(number, cx, -0.3, high - 0.1 if high > 1.1 else high, spin=s.random.uniform(-20, 20))
    m.make()
    s.keeps_free((-total / 2, -1.85, 0), (total / 2, -0.86, 2.0))
    return s


RUGS = ('ab_rug', 'ah_bantisto', 'mp_motel_carpet1')


def bed(place, at, facing, model=1794, stands=1, lamp=True, rug='ab_rug', shade=(235, 205, 150), seed=0):
    """A bed with its head at the wall, night stands beside the head and a rug. model: 1794, 2302, 1745, 2299 or 1700.
    stands: 0, 1 or 2 night stands. rug: a name of RUGS or None."""
    s = Set(place, 'bed', at, facing, seed)
    m = s.mesh
    thing = s.game(model, 0, -0.03, back=True)
    wide, long, high = thing.size
    s.solid_game(thing, 0, -0.03 - long / 2)
    sides = [s.random.choice((-1, 1))]
    sides = [] if stands == 0 else sides if stands == 1 else [-1, 1]
    for side in sides:
        x = side * (wide / 2 + 0.4)
        stand = s.game(2328, x, -0.03, back=True)
        s.solid_game(stand, x, -0.03 - stand.size[1] / 2)
        top, y = stand.size[2], -0.03 - stand.size[1] / 2
        if lamp:
            m.rod((x, y, top), (x, y, top + 0.03), 0.08, colour=(150, 120, 80))
            m.rod((x, y, top + 0.03), (x, y, top + 0.25), 0.012, colour=(150, 120, 80))
            m.rod((x, y, top + 0.22), (x, y, top + 0.42), 0.15, 'kb_lightshade', shade, sides=10, caps=False, end_radius=0.09, inside=True)
    if rug:
        a, b = -wide / 2 - 0.55, wide / 2 + 0.55
        y0, y1 = -long - 0.45, -long * 0.45
        m.face([(a, y0, 0.018), (b, y0, 0.018), (b, y1, 0.018), (a, y1, 0.018)], (0, 0, 1), rug, fit=rug != 'mp_motel_carpet1')
    m.make()
    s.keeps_free((-wide / 2 - 0.1, -long - 0.75, 0), (wide / 2 + 0.1, -long - 0.06, 2.0))
    return s


# The changing scene of the game has the arrangement of the house of CJ, around the hinge of the door of its changing room.
_SCENE = '''
[Zone.%sWardrobe]
Interior=CHANGER
Area=14
Shop=
Box=%s
Rotation=%.3f
Anchor=257.403,-39.117,1002.212, %s
Sub1Box=256.2,-42.3, 257.2,-41.2
Sub1Anchor=256.4005,-42.1216,1002.128, %s
Virtual=WARROBE
Aware=INTMAN
SceneObject=2877
SceneHide1=15399, %s
'''


def changing_corner(place, at, facing, width=3.0, behind=1.2, height=2.6, wall='mp_apt1_woodpanel', colour=(255, 255, 255),
                    door_frame=WOOD, clothes=(2374, 2396), zone=True, floor=None, end=None, seed=0):
    """A changing corner with the wardrobe of the player. `at` is on the wall behind the corner, and a screen wall with a
    doorway stands `behind` metres before it. In the scene CJ walks behind the screen, where he needs 1.2 m.

    floor: (from x, to x, depth) of the free floor of this room before the screen, by default `width` wide and 3.2 m deep.
    The zone covers as much of it as an upright box can, and at most 0.25 m more, so that it reaches no other room.
    end: 'left' or 'right' closes that end of the corner with a wall of its own, where it does not touch a wall of the room.
    zone=True adds the wardrobe zone of Open San Andreas to the place. Returns the set, with .spot where the scene starts
    in the frame of the building, and .zone, the text of the zone. clashes() reports a corner that is too small."""
    assert width >= 2.6, 'the doorway and the clothes need 2.6 m'
    s = Set(place, 'changing corner', at, facing, seed)
    m, w = s.mesh, width / 2
    place.corners = getattr(place, 'corners', []) + [(s, w, behind)]
    room, back = -(behind + 0.1), -behind
    left, right, top = -0.674, 0.58, min(2.14, height - 0.1)
    paint = dict(texture=wall, colour=colour, tile=height)
    for low, high in (((-w, room, 0), (left, back, height)), ((right, room, 0), (w, back, height)),
                      ((left, room, top), (right, back, height))):
        m.box(low, high, solid=True, **paint)
    if end:
        x0, x1 = {'left': (-w - 0.1, -w), 'right': (w, w + 0.1)}[end]
        m.box((x0, room, 0), (x1, 0, height), solid=True, **paint)
    for x0, x1 in ((left - 0.07, left), (right, right + 0.07)):
        m.box((x0, room - 0.025, 0), (x1, room, top), door_frame, skip='Y')
    m.box((left - 0.07, room - 0.025, top), (right + 0.07, room, top + 0.07), door_frame, skip='Y')
    # Clothes on a rail at the right end of the corner. Nobody can walk into them.
    x = w - 0.3
    m.rod((x, back + 0.02, 1.43), (x, -0.02, 1.43), 0.016)
    step = (behind - 0.1) / max(len(clothes), 1)
    for i, number in enumerate(s.random.sample(list(clothes), len(clothes))):
        s.game(number, x, back + 0.05 + step * (i + 0.5), 0.48 + s.random.uniform(-0.03, 0.0))
    m.box((w - 0.56, back, 1.72), (w - 0.02, -0.02, 1.76), WOOD)
    m.solid((w - 0.58, back, 0), (w, 0, 1.95))
    m.make()
    if behind < 1.2:
        s.note['problems'].append('only %.2f m behind the door, and CJ needs 1.2 m in the scene' % behind)

    # The game starts the scene when CJ is within 1 m, in x and in y, of one point of its own room. The anchor of the zone,
    # the hinge of the door, puts that point 0.75 m along the screen from the hinge and 0.84 m before it.
    hinge_x, hinge_y = -0.8, room + 0.05
    spot_x, spot_y = hinge_x + 0.748, hinge_y - 0.841
    u0, u1, deep = floor or (-w, w, 3.2)
    low, high = _zone_box(s, (spot_x, spot_y), (u0 - 0.25, u1 + 0.25), (room - deep - 0.25, 0.0))
    ground = s.world(0, 0)[2]
    box = '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (*low, ground - 0.3, *high, ground + 2.8)
    hinge = '%.3f,%.3f,%.3f' % tuple(s.world(hinge_x, hinge_y, 1.177))
    camera = '%.3f,%.3f,%.3f' % tuple(s.world(hinge_x + 0.09, hinge_y - 2.47, 1.093))
    angle = math.degrees(math.atan2(place.building.rows[0, 1], place.building.rows[0, 0])) + facing
    s.zone = _SCENE % (place.name, box, (angle + 90) % 360, hinge, camera, hinge)
    s.spot = s.point(spot_x, spot_y, 0.02)
    if zone:
        place.ini += s.zone
    s.occupies((-w, room, 0), (left, 0, height))
    s.occupies((right, room, 0), (w, 0, height))
    s.keeps_free((u0, room - deep, 0), (u1, room - 0.03, 2.0))
    s.keeps_free((left, back, 0), (right, -0.02, 2.0))
    return s


def _zone_box(s, spot, across, along):
    """The largest upright box of the world, as (x, y) of two corners, that contains the square of 1 m around `spot` and
    stays in the rectangle of the set from across[0] to across[1] in x and along[0] to along[1] in y."""
    origin, rows = s.world(0, 0)[:2], (s.rows / np.linalg.norm(s.rows, axis=1)[:, None])[:2, :2]
    middle = s.world(*spot)[:2]
    corners = np.array([s.world(x, y)[:2] for x in across for y in along])
    # Each side of the rectangle as n . (point - origin) <= most.
    sides = [(rows[0], across[1]), (-rows[0], -across[0]), (rows[1], along[1]), (-rows[1], -along[0])]
    starts = np.append(np.arange(corners[:, 0].min(), middle[0] - 1, 0.05), middle[0] - 1)
    ends = np.append(middle[0] + 1, np.arange(middle[0] + 1, corners[:, 0].max(), 0.05))
    best = None
    for xa in starts:
        for xb in ends:
            ya, yb = -1e9, 1e9
            for n, most in sides:
                # The room that is left on this side for n[1] * y, at the worse of the two x.
                left = most - max(n[0] * (xa - origin[0]), n[0] * (xb - origin[0]))
                if n[1] > 1e-6:
                    yb = min(yb, origin[1] + left / n[1])
                elif n[1] < -1e-6:
                    ya = max(ya, origin[1] + left / n[1])
                elif left < -1e-6:
                    yb = -1e9
            if ya <= middle[1] - 1 and yb >= middle[1] + 1:
                area = (xb - xa) * (yb - ya)
                if best is None or area > best[0]:
                    best = area, (xa, ya), (xb, yb)
    assert best, 'no box for the wardrobe zone fits: the free floor before the screen is too small for this turn of the room'
    return best[1], best[2]


# ---- Walls, windows and ceilings

def window(place, at, facing, width=1.4, sill=0.95, height=1.25, wall=0.22, panes=2, frame=(235, 232, 222), drapes='open',
           cloth='ah_curtains1', cloth_colour=(255, 255, 255), full_length=False, glass=True, opening=True, seed=0):
    """A real window in a hole that the place file cuts: `width` x `height`, from `sill` metres over the floor. `at` is the
    floor point under the middle of the hole, on the face of the wall that the room sees, and `wall` is the distance from
    there to the outside of the building. drapes: 'open', 'half', 'closed', 'blind' or None.
    opening=True: we pass the hole to place.opening for the checks. `facing` must then be along an axis of the building."""
    s = Set(place, 'window', at, facing, seed)
    m, w, z0, z1 = s.mesh, width / 2, sill, sill + height
    paint = dict(texture=WHITE, colour=frame)
    lining = 0.035
    # The lining of the hole through the wall. It reaches 6 mm past `wall`, so that no slot is left where the outer face of the
    # building is a little farther out.
    out = wall + 0.006
    for low, high in (((-w, 0, z0), (-w + lining, out, z1)), ((w - lining, 0, z0), (w, out, z1)),
                      ((-w + lining, 0, z0), (w - lining, out, z0 + lining)), ((-w + lining, 0, z1 - lining), (w - lining, out, z1))):
        m.box(low, high, **paint)
    # The sash in the middle of the wall, with a bar between the panes.
    y0, y1 = wall * 0.55, wall * 0.55 + 0.045
    a, b, c, d = -w + lining, w - lining, z0 + lining, z1 - lining
    edge = 0.05
    for low, high in (((a, y0, c), (a + edge, y1, d)), ((b - edge, y0, c), (b, y1, d)),
                      ((a + edge, y0, c), (b - edge, y1, c + edge)), ((a + edge, y0, d - edge), (b - edge, y1, d))):
        m.box(low, high, **paint)
    for i in range(1, panes):
        x = a + (b - a) * i / panes
        m.box((x - 0.022, y0 + 0.004, c + edge), (x + 0.022, y1 - 0.004, d - edge), skip='zZ', **paint)
    # The casing on the wall of the room covers the edge of the hole, and the sill stands out from the casing.
    for low, high in (((-w - 0.06, -0.025, z0), (-w + 0.03, 0, z1 + 0.06)), ((w - 0.03, -0.025, z0), (w + 0.06, 0, z1 + 0.06)),
                      ((-w + 0.03, -0.025, z1 - 0.03), (w - 0.03, 0, z1 + 0.06))):
        m.box(low, high, skip='Y', **paint)
    m.box((-w - 0.09, -0.09, z0 - 0.015), (w + 0.09, 0, z0 + 0.045), skip='Y', **paint)
    # The sill is higher than the lining behind it, and people in the street see that part of its back.
    m.face([(a, 0, c), (b, 0, c), (b, 0, z0 + 0.045), (a, 0, z0 + 0.045)], (0, 1, 0), **paint)
    m.solid((-w, y0, z0), (w, y1, z1), 45)
    cover = 0.0
    if drapes == 'blind':
        low = z1 - height * s.random.uniform(0.3, 0.55)
        m.box((-w - 0.02, -0.075, z1 + 0.0), (w + 0.02, -0.03, z1 + 0.07), STEEL, (200, 200, 205))
        for z in np.arange(low, z1, 0.055):
            slat = [(-w + 0.01, -0.068, z), (w - 0.01, -0.068, z), (w - 0.01, -0.035, z + 0.04), (-w + 0.01, -0.035, z + 0.04)]
            m.face(slat, (0, -0.7, 0.7), WHITE, (228, 224, 208))
            m.face(slat, (0, 0.7, -0.7), WHITE, (228, 224, 208))  # people below the blind see the slats from behind
        cover = 0.08
    elif drapes:
        rail = z1 + 0.17
        out = w + 0.2
        m.rod((-out - 0.05, -0.12, rail), (out + 0.05, -0.12, rail), 0.018, WOOD)
        for side in (-1, 1):
            m.rod((side * out, -0.12, rail), (side * out, 0, rail), 0.012, WOOD, sides=6)
        share = {'open': 0.0, 'half': 0.22, 'closed': 0.5}[drapes]
        # Each drape hangs from beyond the frame to `share` of the window.
        inner = w - max(share * width, min(0.26, width * 0.2))
        inner = max(inner, 0.0)
        low = 0.03 if full_length else max(z0 - 0.28, 0.03)
        for side in (-1, 1):
            _drape(m, side * inner, side * out, low, rail - 0.01, cloth, cloth_colour)
        cover = 0.17
    m.make()
    if glass:
        pane = Mesh(s)
        y = (y0 + y1) / 2
        ring = [(a + edge, y, c + edge), (b - edge, y, c + edge), (b - edge, y, d - edge), (a + edge, y, d - edge)]
        pane.face(ring, (0, -1, 0), 'a51_glass', fit=True)
        pane.make(glass=True)
    if opening:
        assert facing % 90 == 0, 'give the opening with p.opening yourself'
        low, high = s._box((-w, 0, z0), (w, wall, z1))
        place.opening(tuple(low), tuple(high), 0 if facing % 180 == 0 else 1)
    # No furniture may stand before the window, or before its drapes.
    s.keeps_free((-w - 0.2, -max(cover, 0.1) - 0.05, z0), (w + 0.2, -0.002, z1))
    return s


def _drape(m, inner, outer, low, high, cloth, colour):
    """A curtain with folds from x=inner to x=outer, visible from both sides."""
    a, b = sorted((inner, outer))
    folds = max(3, round((b - a) / 0.09))
    xs = np.linspace(a, b, folds * 2 + 1)
    ys = [-0.14 if i % 2 else -0.093 for i in range(len(xs))]  # the sill reaches to -0.09
    for i in range(len(xs) - 1):
        p, q = (xs[i], ys[i]), (xs[i + 1], ys[i + 1])
        normal = np.array((q[1] - p[1], p[0] - q[0], 0.0))
        ring = [(*p, low), (*q, low), (*q, high), (*p, high)]
        shade = 1.05 if i % 2 else 0.85
        for n in (normal, -normal):
            uv = None
            if cloth == 'ah_curtains1':
                # This cloth has a border along its lower edge, so it runs once from the rail to the hem. The margin keeps
                # the border from bleeding in at the top.
                across = np.cross((0, 0, 1.0), n / np.linalg.norm(n))
                uv = [(np.dot(c, across) / 0.9, 0.99 if c[2] == low else 0.01) for c in ring]
            m.face(ring, n, cloth, colour, tile=0.9, light=shade, uv=uv)
    m.solid((a, -0.14, low), (b, -0.085, high))


def picture(place, at, facing, image=None, game=None, name=None, width=0.7, height=0.55, z=1.65, frame=(120, 90, 65),
            border=0.04, mount=0.0, seed=0):
    """A framed picture on a wall. `at` is the floor point under its middle, on the wall. Give image (a PIL image, for
    example from pictures.photo or pictures.crop) or game, the name of a texture of TEXTURES. mount: a white border
    inside the frame, in metres."""
    s = Set(place, 'picture', at, facing, seed)
    m, w, h = s.mesh, width / 2, height / 2
    assert (image is None) != (game is None), 'give an image or a texture of the game'
    if image is not None:
        # Cut the picture to the form of the frame. In the game, the sides of a texture must be powers of two.
        image = ImageOps.fit(image.convert('RGB'), (round(400 * (width - 2 * mount)), round(400 * (height - 2 * mount))))
        image = image.resize(tuple(2 ** min(9, max(6, round(math.log2(side)))) for side in image.size), Image.LANCZOS)
        texture = place.texture(name or '%s_pic%d' % (place.name.lower()[:10], len(place.sets)), image)
    else:
        texture = game
    tilt = z + s.random.uniform(-0.015, 0.015)
    for low, high in (((-w - border, -0.04, tilt - h - border), (w + border, 0, tilt - h)),
                      ((-w - border, -0.04, tilt + h), (w + border, 0, tilt + h + border)),
                      ((-w - border, -0.04, tilt - h), (-w, 0, tilt + h)), ((w, -0.04, tilt - h), (w + border, 0, tilt + h))):
        m.box(low, high, WOOD, frame, skip='Y')
    if mount:
        ring = [(-w, -0.016, tilt - h), (w, -0.016, tilt - h), (w, -0.016, tilt + h), (-w, -0.016, tilt + h)]
        m.face(ring, (0, -1, 0), WHITE, (240, 236, 225))
    a, b = w - mount, h - mount
    y = -0.033 if mount else -0.018
    m.face([(-a, y, tilt - b), (a, y, tilt - b), (a, y, tilt + b), (-a, y, tilt + b)], (0, -1, 0), texture, fit=True, light=1.0)
    m.make()
    return s


def trim(place, at, facing, width, depth, height=2.7, skirting=True, cornice=True, wainscot=None, gaps=(), colour=(255, 255, 255),
         seed=0):
    """Skirting, cornice and wainscot around a rectangular room. `at` is the middle of the back wall on the floor, facing
    goes into the room, which is `width` wide and `depth` deep. gaps: (wall, from, to, up to which height) for doors and
    other openings, wall one of 'back', 'front', 'left', 'right'; from and to are x for back and front, and the distance
    from the back wall for left and right. wainscot: a texture for the wall up to 1 m."""
    s = Set(place, 'trim', at, facing, seed)
    m, w = s.mesh, width / 2
    walls = {'back': (-w, w, lambda a, t: (a, -t), (0, -1)), 'front': (-w, w, lambda a, t: (a, -depth + t), (0, 1)),
             'left': (0, depth, lambda a, t: (-w + t, -a), (1, 0)), 'right': (0, depth, lambda a, t: (w - t, -a), (-1, 0))}
    bands = []
    if skirting:
        bands.append((0.0, 0.12, 0.028, 'ah_fitlhskirting', (255, 255, 255)))
    if wainscot:
        bands.append((0.12 if skirting else 0.0, 1.0, 0.016, wainscot, colour))
        bands.append((1.0, 1.05, 0.032, WOOD, (170, 140, 115)))
    if cornice:
        bands.append((height - 0.12, height, 0.045, 'ah_whtcorn', colour))
    for wall_name, (start, end, at_, inward) in walls.items():
        for z0, z1, thick, texture, tint in bands:
            cuts = sorted((a, b) for name, a, b, top in gaps if name == wall_name and z0 < top)
            x = start
            for a, b in cuts + [(end, end)]:
                if a - x > 0.02:
                    p, q = at_(x, 0), at_(a, 0)
                    p1, q1 = at_(x, thick), at_(a, thick)
                    across = q1[0] - p1[0], q1[1] - p1[1]
                    normal = (*inward, 0)
                    tile = 1.0 if texture == wainscot else 0.6  # one panel over the height of the wainscot
                    m.face([(*p1, z0), (*q1, z0), (*q1, z1), (*p1, z1)], normal, texture, tint, tile)
                    up = 1 if z1 < height else -1
                    zt = z1 if up > 0 else z0
                    m.face([(*p, zt), (*q, zt), (*q1, zt), (*p1, zt)], (0, 0, up), texture, tint, 0.6)
                    for end_point, inner, sign in ((p, p1, -1), (q, q1, 1)):
                        side = np.array((across[0], across[1], 0.0)) * sign
                        m.face([(*end_point, z0), (*inner, z0), (*inner, z1), (*end_point, z1)], side, texture, tint, 0.6)
                x = max(x, b)
    m.make()
    return s


def _sphere(m, center, radius, texture=WHITE, colour=(255, 245, 225), rings=5, segs=10, light=1.35):
    """A compact glowing ball (opal globe, bulb) with subtle vertical shading so it reads round."""
    cx, cy, cz = center
    lats = np.linspace(-math.pi / 2, math.pi / 2, rings + 1)
    lons = np.linspace(0, 2 * math.pi, segs + 1)
    for i in range(rings):
        z0, r0 = cz + radius * math.sin(lats[i]), radius * math.cos(lats[i])
        z1, r1 = cz + radius * math.sin(lats[i + 1]), radius * math.cos(lats[i + 1])
        shade = light * (0.86 + 0.14 * (1 - abs(math.sin((lats[i] + lats[i + 1]) / 2))))
        for j in range(segs):
            c0, s0 = math.cos(lons[j]), math.sin(lons[j])
            c1, s1 = math.cos(lons[j + 1]), math.sin(lons[j + 1])
            p00 = (cx + r0 * c0, cy + r0 * s0, z0)
            p01 = (cx + r0 * c1, cy + r0 * s1, z0)
            p11 = (cx + r1 * c1, cy + r1 * s1, z1)
            p10 = (cx + r1 * c0, cy + r1 * s0, z1)
            n = ((c0 + c1) / 2 * math.cos((lats[i] + lats[i + 1]) / 2),
                 (s0 + s1) / 2 * math.cos((lats[i] + lats[i + 1]) / 2),
                 math.sin((lats[i] + lats[i + 1]) / 2))
            if i == 0:
                m.face([p00, p11, p10], n, texture, colour, 0.5, light=shade)
            elif i == rings - 1:
                m.face([p00, p01, p10], n, texture, colour, 0.5, light=shade)
            else:
                m.face([p00, p01, p11, p10], n, texture, colour, 0.5, light=shade)


def ceiling_lamps(place, at, facing, ceiling=2.7, rows=1, columns=2, spacing=(2.2, 2.2), style='panel', colour=(255, 240, 200),
                  seed=0):
    """Lamps in a grid below a solid ceiling. `at` is the floor point under the middle of the grid. columns go across,
    rows go towards the back. style: 'panel', 'shade', 'bulb', 'globe', 'tube', 'dish', 'dome', 'cage' or 'lantern'."""
    s = Set(place, 'lamps', at, facing, seed)
    m = s.mesh
    first = None
    for i in range(columns):
        for j in range(rows):
            x, y = (i - (columns - 1) / 2) * spacing[0], (j - (rows - 1) / 2) * spacing[1]
            if style == 'panel':
                m.box((x - 0.34, y - 0.34, ceiling - 0.03), (x + 0.34, y + 0.34, ceiling), STEEL, (170, 172, 175), skip='Z')
                m.face([(x - 0.3, y - 0.3, ceiling - 0.032), (x + 0.3, y - 0.3, ceiling - 0.032), (x + 0.3, y + 0.3, ceiling - 0.032),
                        (x - 0.3, y + 0.3, ceiling - 0.032)], (0, 0, -1), 'gun_ceiling3', colour, fit=True, light=1.38)
            elif style == 'shade':
                drop = s.random.uniform(0.32, 0.45)
                m.rod((x, y, ceiling - drop), (x, y, ceiling), 0.008, colour=DARK, sides=4)
                m.rod((x, y, ceiling - drop - 0.18), (x, y, ceiling - drop), 0.22, 'kb_lightshade', colour, sides=12, caps=False, end_radius=0.08, inside=True)
                m.face([(x + 0.19 * math.cos(a), y + 0.19 * math.sin(a), ceiling - drop - 0.15) for a in np.arange(12) * math.pi / 6],
                       (0, 0, -1), WHITE, (255, 245, 205), light=1.38)
            elif style == 'globe':
                drop = s.random.uniform(0.36, 0.42)
                m.rod((x, y, ceiling - 0.035), (x, y, ceiling), 0.075, STEEL, (196, 162, 92), sides=8, end_radius=0.095)
                m.rod((x, y, ceiling - drop), (x, y, ceiling - 0.035), 0.014, STEEL, (196, 162, 92), sides=6)
                m.rod((x, y, ceiling - drop - 0.035), (x, y, ceiling - drop + 0.015), 0.055, STEEL, (196, 162, 92), sides=8)
                _sphere(m, (x, y, ceiling - drop - 0.16), 0.145, WHITE, (242, 232, 208) if colour == (255, 240, 200) else colour, rings=6, segs=12, light=1.16)
            elif style == 'tube':
                m.box((x - 0.62, y - 0.065, ceiling - 0.055), (x + 0.62, y + 0.065, ceiling), WHITE, (212, 214, 208), skip='Z')
                for sx in (-0.61, 0.58):
                    m.box((x + sx, y - 0.06, ceiling - 0.105), (x + sx + 0.03, y + 0.06, ceiling - 0.055), WHITE, (148, 152, 148), skip='Z')
                tube_c = (242, 250, 238) if colour == (255, 240, 200) else colour
                for ty in (-0.03, 0.03):
                    m.rod((x - 0.58, y + ty, ceiling - 0.088), (x + 0.58, y + ty, ceiling - 0.088), 0.018, WHITE, tube_c, sides=7, caps=False)
                m.rod((x + 0.42, y - 0.05, ceiling - 0.03), (x + 0.42, y - 0.072, ceiling - 0.03), 0.01, WHITE, (220, 220, 215), sides=5)
            elif style == 'dish':
                drop = s.random.uniform(0.36, 0.44)
                enamel = (62, 82, 68) if colour == (255, 240, 200) else tuple(int(c * 0.45) for c in colour)
                m.rod((x, y, ceiling - 0.03), (x, y, ceiling), 0.055, 'cj_black_metal', (52, 52, 56), sides=8)
                m.rod((x, y, ceiling - drop + 0.06), (x, y, ceiling - 0.03), 0.011, 'cj_black_metal', (52, 52, 56), sides=5)
                m.rod((x, y, ceiling - drop), (x, y, ceiling - drop + 0.07), 0.052, 'cj_black_metal', (62, 64, 68), sides=8, end_radius=0.038)
                m.rod((x, y, ceiling - drop - 0.13), (x, y, ceiling - drop), 0.28, STEEL, enamel, sides=12, caps=False, end_radius=0.068, inside=True)
                m.face([(x + 0.255 * math.cos(a), y + 0.255 * math.sin(a), ceiling - drop - 0.115) for a in np.arange(12) * math.pi / 6],
                       (0, 0, -1), WHITE, (242, 238, 220), light=1.22)
                _sphere(m, (x, y, ceiling - drop - 0.095), 0.052, WHITE, (255, 246, 210), rings=3, segs=6, light=1.45)
            elif style == 'dome':
                # Flush round frosted-glass ceiling dome with brass bezel and finial nut.
                m.rod((x, y, ceiling - 0.032), (x, y, ceiling), 0.185, 'ab_goldpipe', (205, 185, 134), sides=12)
                m.rod((x, y, ceiling - 0.088), (x, y, ceiling - 0.032), 0.145, WHITE, colour, sides=12, caps=False, end_radius=0.17)
                m.rod((x, y, ceiling - 0.112), (x, y, ceiling - 0.088), 0.09, WHITE, colour, sides=12, caps=False, end_radius=0.145)
                m.face([(x + 0.09 * math.cos(a), y + 0.09 * math.sin(a), ceiling - 0.112) for a in np.arange(12) * math.pi / 6],
                       (0, 0, -1), WHITE, colour, light=1.38)
                m.rod((x, y, ceiling - 0.135), (x, y, ceiling - 0.11), 0.018, 'ab_goldpipe', (205, 185, 134), sides=6)
            elif style == 'cage':
                # Exposed industrial bulb inside a wire guard cage.
                m.rod((x, y, ceiling - 0.04), (x, y, ceiling), 0.07, 'cj_black_metal', (58, 58, 62), sides=8)
                m.rod((x, y, ceiling - 0.11), (x, y, ceiling - 0.04), 0.035, 'cj_black_metal', (68, 68, 72), sides=6)
                _sphere(m, (x, y, ceiling - 0.18), 0.046, WHITE, colour, rings=4, segs=8, light=1.45)
                # Horizontal wire rings + 4 guard ribs meeting at a small bottom cap.
                for rz, rr in ((ceiling - 0.135, 0.078), (ceiling - 0.215, 0.072)):
                    ring_pts = [(x + rr * math.cos(a), y + rr * math.sin(a), rz) for a in np.arange(8) * math.pi / 4]
                    for p, q in zip(ring_pts, ring_pts[1:] + ring_pts[:1]):
                        m.rod(p, q, 0.0045, 'cj_black_metal', (48, 48, 52), sides=3, caps=False)
                for a in np.arange(4) * math.pi / 2 + math.pi / 4:
                    ca, sa = math.cos(a), math.sin(a)
                    m.rod((x + 0.048 * ca, y + 0.048 * sa, ceiling - 0.095), (x + 0.078 * ca, y + 0.078 * sa, ceiling - 0.135), 0.0045, 'cj_black_metal', sides=3, caps=False)
                    m.rod((x + 0.078 * ca, y + 0.078 * sa, ceiling - 0.135), (x + 0.072 * ca, y + 0.072 * sa, ceiling - 0.215), 0.0045, 'cj_black_metal', sides=3, caps=False)
                    m.rod((x + 0.072 * ca, y + 0.072 * sa, ceiling - 0.215), (x, y, ceiling - 0.265), 0.0045, 'cj_black_metal', sides=3, caps=False)
            elif style == 'lantern':
                drop = s.random.uniform(0.28, 0.34)
                top = ceiling - drop
                m.rod((x, y, ceiling - 0.03), (x, y, ceiling), 0.065, 'cj_black_metal', (48, 48, 52), sides=6)
                m.rod((x, y, top + 0.06), (x, y, ceiling - 0.03), 0.011, 'cj_black_metal', (48, 48, 52), sides=4)
                _lantern_body(m, x, y, top, colour)
            elif style != 'bulb':
                raise ValueError('unknown lamp style %r' % style)
            elif first is None:
                bulb = s.game(2074, x, y, ceiling - 0.48)
                part = bulb.parts[-1]
                part.extension = dff.hide_glow_behind_walls(part)
                first = place.model(bulb), s.world(x, y)
            else:
                bulb, origin = first
                position = bulb.position + s.world(x, y) - origin
                again = scene.Thing(bulb.name, bulb.archive, position, bulb.rows, bulb.parts, bulb.collision, bulb.number)
                again.flags = bulb.flags
                place.room.append(again)
    m.make()
    return s


def _lantern_body(m, x, y, top, colour=(255, 222, 160)):
    """Four-sided tapered iron and glowing glass lantern hanging downward from z=`top`."""
    iron = (44, 44, 48)
    m.rod((x, y, top + 0.04), (x, y, top + 0.075), 0.014, 'cj_black_metal', iron, sides=4)
    m.rod((x, y, top - 0.03), (x, y, top + 0.045), 0.14, 'cj_black_metal', iron, sides=4, end_radius=0.035)
    # Four corner iron frame ribs & bottom cap pyramid.
    r_top, r_bot, h = 0.11, 0.08, 0.25
    bot = top - 0.03 - h
    for k in range(4):
        a = (k + 0.5) * math.pi / 2
        c, s_ = math.cos(a), math.sin(a)
        m.rod((x + r_top * c, y + r_top * s_, top - 0.03), (x + r_bot * c, y + r_bot * s_, bot), 0.011, 'cj_black_metal', iron, sides=4)
        a2 = (k + 1.5) * math.pi / 2
        c2, s2 = math.cos(a2), math.sin(a2)
        m.rod((x + r_top * c, y + r_top * s_, top - 0.03), (x + r_top * c2, y + r_top * s2, top - 0.03), 0.01, 'cj_black_metal', iron, sides=4)
        m.rod((x + r_bot * c, y + r_bot * s_, bot), (x + r_bot * c2, y + r_bot * s2, bot), 0.01, 'cj_black_metal', iron, sides=4)
        # Inset glowing glass pane.
        gi = 0.88
        n = ((c + c2) / 2, (s_ + s2) / 2, 0.1)
        m.face([(x + r_bot * gi * c, y + r_bot * gi * s_, bot + 0.01), (x + r_bot * gi * c2, y + r_bot * gi * s2, bot + 0.01),
                (x + r_top * gi * c2, y + r_top * gi * s2, top - 0.035), (x + r_top * gi * c, y + r_top * gi * s_, top - 0.035)],
               n, WHITE, (242, 206, 142) if colour == (255, 222, 160) else colour, light=1.18)
    m.rod((x, y, bot - 0.05), (x, y, bot), 0.015, 'cj_black_metal', iron, sides=4, end_radius=0.08)


def wall_lamp(place, at, facing, z=1.85, style='sconce', colour=(255, 232, 185), seed=0):
    """A lamp mounted on a wall. `at` is the floor point under it on the wall; `facing` points into the room.
    style: 'sconce' (brass bracket with fabric shade), 'bulkhead' (caged oval iron fixture), 'lantern' (iron bracket lantern)."""
    s = Set(place, 'wall lamp', at, facing, seed)
    m = s.mesh
    if style == 'sconce':
        m.rod((0, -0.025, z), (0, 0, z), 0.07, 'ab_goldpipe', (208, 188, 134), sides=8)
        m.rod((0, -0.025, z), (0, -0.15, z - 0.02), 0.012, 'ab_goldpipe', (208, 188, 134), sides=5)
        m.rod((0, -0.15, z - 0.02), (0, -0.15, z + 0.06), 0.012, 'ab_goldpipe', (208, 188, 134), sides=5)
        m.rod((0, -0.15, z + 0.04), (0, -0.15, z + 0.21), 0.11, 'kb_lightshade', colour, sides=10, caps=False, end_radius=0.065, inside=True)
        m.face([(0.095 * math.cos(a), -0.15 + 0.095 * math.sin(a), z + 0.07) for a in np.arange(10) * math.pi / 5],
               (0, 0, -1), WHITE, (255, 244, 200), light=1.38)
    elif style == 'bulkhead':
        iron = (50, 52, 56)
        m.box((-0.095, -0.05, z - 0.13), (0.095, 0, z + 0.13), 'cj_black_metal', iron, skip='Y')
        m.box((-0.072, -0.095, z - 0.105), (0.072, -0.05, z + 0.105), WHITE, (240, 218, 172) if colour == (255, 232, 185) else colour, skip='Y', light=1.18)
        # Protective cage bars across front face.
        for rz in (z - 0.055, z, z + 0.055):
            m.rod((-0.088, -0.104, rz), (0.088, -0.104, rz), 0.006, 'cj_black_metal', iron, sides=4)
        for rx in (-0.078, 0.0, 0.078):
            m.rod((rx, -0.108, z - 0.118), (rx, -0.108, z + 0.118), 0.006, 'cj_black_metal', iron, sides=4)
    elif style == 'lantern':
        iron = (44, 44, 48)
        m.box((-0.04, -0.025, z - 0.16), (0.04, 0, z + 0.18), 'cj_black_metal', iron, skip='Y')
        m.rod((0, -0.02, z + 0.12), (0, -0.24, z + 0.12), 0.011, 'cj_black_metal', iron, sides=4)
        m.rod((0, -0.02, z - 0.08), (0, -0.18, z + 0.12), 0.009, 'cj_black_metal', iron, sides=4)
        _lantern_body(m, 0, -0.24, z + 0.05, colour)
    else:
        raise ValueError('unknown wall_lamp style %r' % style)
    m.make()
    return s


def standard_lamp(place, at, facing=0, style='shade', colour=(240, 218, 170), seed=0):
    """A floor-standing lamp. `at` is the floor point under its base.
    style: 'shade' (classic fabric shade on turned brass pole) or 'uplight' (tall frosted bowl torchere)."""
    s = Set(place, 'standard lamp', at, facing, seed)
    m = s.mesh
    if style == 'shade':
        m.rod((0, 0, 0), (0, 0, 0.045), 0.18, 'cj_wood_dark', (155, 130, 108), sides=10, end_radius=0.14)
        m.rod((0, 0, 0.045), (0, 0, 0.09), 0.055, 'ab_goldpipe', (205, 185, 132), sides=8, end_radius=0.025)
        m.rod((0, 0, 0.09), (0, 0, 1.46), 0.017, 'ab_goldpipe', (205, 185, 132), sides=6)
        m.rod((0, 0, 0.72), (0, 0, 0.86), 0.032, 'cj_wood_dark', (155, 130, 108), sides=8)
        m.rod((0, 0, 1.38), (0, 0, 1.66), 0.24, 'kb_lightshade', colour, sides=12, caps=False, end_radius=0.145, inside=True)
        m.face([(0.20 * math.cos(a), 0.20 * math.sin(a), 1.42) for a in np.arange(12) * math.pi / 6],
               (0, 0, -1), WHITE, (255, 245, 200), light=1.38)
        m.rod((0, 0, 1.66), (0, 0, 1.71), 0.015, 'ab_goldpipe', (205, 185, 132), sides=5)
        r, top = 0.24, 1.71
    elif style == 'uplight':
        iron = (50, 52, 56)
        m.rod((0, 0, 0), (0, 0, 0.04), 0.165, 'cj_black_metal', iron, sides=10, end_radius=0.13)
        m.rod((0, 0, 0.04), (0, 0, 1.64), 0.016, 'cj_black_metal', iron, sides=6)
        m.rod((0, 0, 1.05), (0, 0, 1.09), 0.032, 'ab_goldpipe', (208, 188, 134), sides=8)
        m.rod((0, 0, 1.60), (0, 0, 1.65), 0.045, 'ab_goldpipe', (208, 188, 134), sides=8)
        m.rod((0, 0, 1.64), (0, 0, 1.78), 0.052, WHITE, colour, sides=12, caps=False, end_radius=0.205, inside=True)
        m.face([(0.17 * math.cos(a), 0.17 * math.sin(a), 1.73) for a in np.arange(12) * math.pi / 6],
               (0, 0, 1), WHITE, (255, 246, 210), light=1.4)
        m.rod((0, 0, 1.775), (0, 0, 1.792), 0.21, 'cj_black_metal', iron, sides=12, caps=False, end_radius=0.21, inside=True)
        r, top = 0.21, 1.79
    else:
        raise ValueError('unknown standard_lamp style %r' % style)
    m.solid((-0.18, -0.18, 0), (0.18, 0.18, top))
    m.make()
    s.occupies((-r, -r, 0), (r, r, top))
    return s


def ceiling(place, low, high, z, style='plaster', colour=(255, 255, 255), seed=0):
    """A ceiling over the rectangle between `low` and `high` (in the frame of the building) at height `z`.
    style: 'boards', 'beams', 'tin', 'trusses', 'concrete' or 'plaster'."""
    x0, x1 = sorted((float(low[0]), float(high[0])))
    y0, y1 = sorted((float(low[1]), float(high[1])))
    s = Set(place, 'ceiling', (0, 0, 0), 270, seed)  # yaw=0 -> local coords == building coords
    m = s.mesh
    w, d = x1 - x0, y1 - y0
    along_x = w >= d
    if style == 'boards':
        # Timber plank ceiling with perimeter trim and cross-battens.
        if along_x:
            m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, -1), 'ah_yelplnks', colour, tile=1.6)
        else:
            uv = [(y0 / 1.6, x0 / 1.6), (y0 / 1.6, x1 / 1.6), (y1 / 1.6, x1 / 1.6), (y1 / 1.6, x0 / 1.6)]
            m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, -1), 'ah_yelplnks', colour, uv=uv)
        trim_c = (158, 134, 108)
        for bx0, by0, bx1, by1 in ((x0, y0, x1, y0 + 0.08), (x0, y1 - 0.08, x1, y1), (x0, y0, x0 + 0.08, y1), (x1 - 0.08, y0, x1, y1)):
            m.box((bx0, by0, z - 0.035), (bx1, by1, z), WOOD, trim_c, skip='Z')
        if along_x:
            for bx in np.linspace(x0 + 1.6, x1 - 1.6, max(1, int(w / 1.8) - 1)):
                m.box((bx - 0.04, y0 + 0.08, z - 0.03), (bx + 0.04, y1 - 0.08, z), WOOD, trim_c, skip='Z')
        else:
            for by in np.linspace(y0 + 1.6, y1 - 1.6, max(1, int(d / 1.8) - 1)):
                m.box((x0 + 0.08, by - 0.04, z - 0.03), (x1 - 0.08, by + 0.04, z), WOOD, trim_c, skip='Z')
        m.solid((x0, y0, z), (x1, y1, z + 0.1))
    elif style == 'beams':
        # Clean aged cream plaster ceiling with warm dark exposed timber beams spanning the shorter direction.
        plaster_c = (244, 238, 224) if colour == (255, 255, 255) else colour
        m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, -1), 'whiteceil_int', plaster_c, tile=2.0)
        beam_c = (158, 130, 102)
        if along_x:
            count = max(2, round(w / 1.5))
            for bx in np.linspace(x0 + 0.35, x1 - 0.35, count):
                m.box((bx - 0.09, y0, z - 0.22), (bx + 0.09, y1, z), WOOD, beam_c, skip='Z')
                for cy in (y0, y1 - 0.18):
                    m.box((bx - 0.10, cy, z - 0.30), (bx + 0.10, cy + 0.18, z - 0.22), WOOD, beam_c, skip='Z')
        else:
            count = max(2, round(d / 1.5))
            for by in np.linspace(y0 + 0.35, y1 - 0.35, count):
                m.box((x0, by - 0.09, z - 0.22), (x1, by + 0.09, z), WOOD, beam_c, skip='Z')
                for cx in (x0, x1 - 0.18):
                    m.box((cx, by - 0.10, z - 0.30), (cx + 0.18, by + 0.10, z - 0.22), WOOD, beam_c, skip='Z')
        m.solid((x0, y0, z), (x1, y1, z + 0.1))
    elif style == 'tin':
        # Embossed pressed-metal square ceiling with stepped perimeter border frieze.
        tint = (224, 218, 206) if colour == (255, 255, 255) else colour
        m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, -1), TIN_CEIL, tint, tile=0.6)
        frieze = tuple(int(c * 0.86) for c in tint)
        for bx0, by0, bx1, by1 in ((x0, y0, x1, y0 + 0.16), (x0, y1 - 0.16, x1, y1), (x0, y0, x0 + 0.16, y1), (x1 - 0.16, y0, x1, y1)):
            m.box((bx0, by0, z - 0.06), (bx1, by1, z), TIN_CEIL, frieze, tile=0.32, skip='Z')
        m.solid((x0, y0, z), (x1, y1, z + 0.1))
    elif style == 'trusses':
        # Open pitched timber roof with king-post trusses, ridge beam and purlins rising above z.
        span = d if along_x else w
        rise = min(1.5, max(0.75, span * 0.26))
        peak_z = z + rise
        wood_deck, timber = (205, 190, 168), (156, 128, 100)
        mid_y, mid_x = (y0 + y1) / 2, (x0 + x1) / 2
        if along_x:
            # Sloped timber plank roof planes & gable triangles.
            m.face([(x0, y0, z), (x1, y0, z), (x1, mid_y, peak_z), (x0, mid_y, peak_z)], (0, 1, -1), 'ah_yelplnks', wood_deck, tile=1.8)
            m.face([(x0, mid_y, peak_z), (x1, mid_y, peak_z), (x1, y1, z), (x0, y1, z)], (0, -1, -1), 'ah_yelplnks', wood_deck, tile=1.8)
            for gx, gn in ((x0 + 0.008, (1, 0, 0)), (x1 - 0.008, (-1, 0, 0))):
                m.face([(gx, y0, z), (gx, y1, z), (gx, mid_y, peak_z)], gn, 'ah_yelplnks', wood_deck, tile=1.8)
            m.box((x0, mid_y - 0.07, peak_z - 0.16), (x1, mid_y + 0.07, peak_z), WOOD, timber)
            for frac in (0.35, 0.7):
                py_off = (span / 2) * (1 - frac)
                pz = z + rise * frac
                for sy in (mid_y - py_off, mid_y + py_off):
                    m.box((x0, sy - 0.045, pz - 0.09), (x1, sy + 0.045, pz), WOOD, timber)
            count = max(2, round(w / 1.9))
            for tx in np.linspace(x0 + 0.5, x1 - 0.5, count):
                _truss_x(m, tx, y0, y1, mid_y, z, peak_z, timber)
            m.solid((x0, y0, peak_z), (x1, y1, peak_z + 0.1))
        else:
            m.face([(x0, y0, z), (mid_x, y0, peak_z), (mid_x, y1, peak_z), (x0, y1, z)], (1, 0, -1), 'ah_yelplnks', wood_deck, tile=1.8)
            m.face([(mid_x, y0, peak_z), (x1, y0, z), (x1, y1, z), (mid_x, y1, peak_z)], (-1, 0, -1), 'ah_yelplnks', wood_deck, tile=1.8)
            for gy, gn in ((y0 + 0.008, (0, 1, 0)), (y1 - 0.008, (0, -1, 0))):
                m.face([(x0, gy, z), (x1, gy, z), (mid_x, gy, peak_z)], gn, 'ah_yelplnks', wood_deck, tile=1.8)
            m.box((mid_x - 0.07, y0, peak_z - 0.16), (mid_x + 0.07, y1, peak_z), WOOD, timber)
            for frac in (0.35, 0.7):
                px_off = (span / 2) * (1 - frac)
                pz = z + rise * frac
                for sx in (mid_x - px_off, mid_x + px_off):
                    m.box((sx - 0.045, y0, pz - 0.09), (sx + 0.045, y1, pz), WOOD, timber)
            count = max(2, round(d / 1.9))
            for ty in np.linspace(y0 + 0.5, y1 - 0.5, count):
                _truss_y(m, ty, x0, x1, mid_x, z, peak_z, timber)
            m.solid((x0, y0, peak_z), (x1, y1, peak_z + 0.1))
    elif style == 'concrete':
        # Bare poured concrete with shallow ribs, galvanized ventilation duct and parallel steel utility pipes.
        m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, -1), 'concretenewb256', colour, tile=2.4)
        rib_c = tuple(int(c * 0.86) for c in colour)
        duct_c = (182, 188, 192)
        if along_x:
            for rx in np.linspace(x0 + 1.4, x1 - 1.4, max(1, int(w / 2.2))):
                m.box((rx - 0.11, y0, z - 0.14), (rx + 0.11, y1, z), 'concretenewb256', rib_c, tile=1.8, skip='Z')
            dy = y1 - min(0.85, d * 0.25)
            m.box((x0, dy - 0.22, z - 0.34), (x1, dy + 0.22, z - 0.10), STEEL, duct_c)
            for jx in np.linspace(x0 + 0.6, x1 - 0.6, max(2, int(w / 1.4))):
                m.box((jx - 0.025, dy - 0.24, z - 0.36), (jx + 0.025, dy + 0.24, z - 0.08), STEEL, (132, 136, 140))
                for hy in (dy - 0.22, dy + 0.22):
                    m.box((jx - 0.015, hy - 0.01, z - 0.12), (jx + 0.015, hy + 0.01, z), 'cj_black_metal', skip='Z')
            for py, pr in ((y0 + min(0.65, d * 0.2), 0.042), (y0 + min(0.9, d * 0.28), 0.028)):
                m.rod((x0, py, z - 0.20), (x1, py, z - 0.20), pr, 'chrome_tube4', (130, 134, 138), sides=7)
        else:
            for ry in np.linspace(y0 + 1.4, y1 - 1.4, max(1, int(d / 2.2))):
                m.box((x0, ry - 0.11, z - 0.14), (x1, ry + 0.11, z), 'concretenewb256', rib_c, tile=1.8, skip='Z')
            dx = x1 - min(0.85, w * 0.25)
            m.box((dx - 0.22, y0, z - 0.34), (dx + 0.22, y1, z - 0.10), STEEL, duct_c)
            for jy in np.linspace(y0 + 0.6, y1 - 0.6, max(2, int(d / 1.4))):
                m.box((dx - 0.24, jy - 0.025, z - 0.36), (dx + 0.24, jy + 0.025, z - 0.08), STEEL, (132, 136, 140))
                for hx in (dx - 0.22, dx + 0.22):
                    m.box((hx - 0.01, jy - 0.015, z - 0.12), (hx + 0.01, jy + 0.015, z), 'cj_black_metal', skip='Z')
            for px, pr in ((x0 + min(0.65, w * 0.2), 0.042), (x0 + min(0.9, w * 0.28), 0.028)):
                m.rod((px, y0, z - 0.20), (px, y1, z - 0.20), pr, 'chrome_tube4', (130, 134, 138), sides=7)
        m.solid((x0, y0, z), (x1, y1, z + 0.1))
    elif style == 'plaster':
        # Clean aged cream plaster ceiling with perimeter moulding, inner picture beading and central rose.
        tint = (246, 240, 228) if colour == (255, 255, 255) else colour
        m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, -1), 'whiteceil_int', tint, tile=2.0)
        for bx0, by0, bx1, by1 in ((x0, y0, x1, y0 + 0.12), (x0, y1 - 0.12, x1, y1), (x0, y0, x0 + 0.12, y1), (x1 - 0.12, y0, x1, y1)):
            m.box((bx0, by0, z - 0.12), (bx1, by1, z), 'ah_whtcorn', tint, tile=0.7, skip='Z')
        # Inset shallow ceiling panel beading.
        ins = min(0.45, min(w, d) * 0.16)
        for bx0, by0, bx1, by1 in ((x0 + ins, y0 + ins, x1 - ins, y0 + ins + 0.045),
                                   (x0 + ins, y1 - ins - 0.045, x1 - ins, y1 - ins),
                                   (x0 + ins, y0 + ins, x0 + ins + 0.045, y1 - ins),
                                   (x1 - ins - 0.045, y0 + ins, x1 - ins, y1 - ins)):
            m.box((bx0, by0, z - 0.032), (bx1, by1, z), WHITE, tint, skip='Z')
        # Ornamental stepped ceiling rose at the center.
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        for rad, drop, end_r, sides in ((0.42, 0.028, 0.36, 16), (0.30, 0.055, 0.24, 12), (0.14, 0.08, 0.08, 12)):
            m.rod((cx, cy, z - drop), (cx, cy, z), end_r, WHITE, tint, sides=sides, end_radius=rad)
        m.solid((x0, y0, z), (x1, y1, z + 0.1))
    else:
        raise ValueError('unknown ceiling style %r' % style)
    m.make()
    return s


def _truss_x(m, tx, y0, y1, mid_y, z, peak_z, colour):
    """A timber king-post truss spanning y0..y1 at x=tx."""
    m.box((tx - 0.075, y0, z - 0.08), (tx + 0.075, y1, z + 0.10), WOOD, colour)
    m.box((tx - 0.065, mid_y - 0.065, z + 0.10), (tx + 0.065, mid_y + 0.065, peak_z - 0.10), WOOD, colour)
    m.rod((tx, y0 + 0.02, z + 0.02), (tx, mid_y, peak_z - 0.08), 0.075, WOOD, colour, sides=4)
    m.rod((tx, y1 - 0.02, z + 0.02), (tx, mid_y, peak_z - 0.08), 0.075, WOOD, colour, sides=4)
    for sy in (mid_y - (mid_y - y0) * 0.48, mid_y + (y1 - mid_y) * 0.48):
        m.rod((tx, mid_y, z + 0.14), (tx, sy, (z + peak_z) / 2 - 0.04), 0.048, WOOD, colour, sides=4)
    m.box((tx - 0.09, mid_y - 0.12, z - 0.04), (tx + 0.09, mid_y + 0.12, z + 0.16), 'cj_black_metal', (52, 52, 56))


def _truss_y(m, ty, x0, x1, mid_x, z, peak_z, colour):
    """A timber king-post truss spanning x0..x1 at y=ty."""
    m.box((x0, ty - 0.075, z - 0.08), (x1, ty + 0.075, z + 0.10), WOOD, colour)
    m.box((mid_x - 0.065, ty - 0.065, z + 0.10), (mid_x + 0.065, ty + 0.065, peak_z - 0.10), WOOD, colour)
    m.rod((x0 + 0.02, ty, z + 0.02), (mid_x, ty, peak_z - 0.08), 0.075, WOOD, colour, sides=4)
    m.rod((x1 - 0.02, ty, z + 0.02), (mid_x, ty, peak_z - 0.08), 0.075, WOOD, colour, sides=4)
    for sx in (mid_x - (mid_x - x0) * 0.48, mid_x + (x1 - mid_x) * 0.48):
        m.rod((mid_x, ty, z + 0.14), (sx, ty, (z + peak_z) / 2 - 0.04), 0.048, WOOD, colour, sides=4)
    m.box((mid_x - 0.12, ty - 0.09, z - 0.04), (mid_x + 0.12, ty + 0.09, z + 0.16), 'cj_black_metal', (52, 52, 56))


WALL_PAPERS = {'damask': 'ah_wpaper12', 'stripe': 'ah_wpaper13', 'floral': 'cj_floral'}


def wall_finish(place, at, facing, width, height=2.7, style='paper', pattern=None, upright=False, colour=(255, 255, 255),
                z0=0.0, texture=None, seed=0):
    """Wall cladding from floor (or `z0`) to `height`. `at` is the middle of the wall on the floor; `facing` points into the room.
    style: 'paper' (pattern: 'damask', 'stripe' or 'floral'), 'brick', 'boards' (upright=True/False), 'tiles', 'block' or 'clay'."""
    s = Set(place, 'wall finish', at, facing, seed)
    m, w = s.mesh, width / 2
    thick = 0.016
    if style == 'paper':
        pat = pattern or ('damask', 'stripe', 'floral')[seed % 3]
        assert pat in WALL_PAPERS, 'unknown paper pattern %r' % pat
        tex, tile, tint = texture or WALL_PAPERS[pat], 1.4, colour
    elif style == 'brick':
        tex, tile, tint = texture or 'des_brick1', 1.6, colour
    elif style == 'boards':
        tex, tile, tint = texture or 'ah_yelplnks', 1.5, colour
    elif style == 'tiles':
        tex, tile, tint = texture or 'ab_tile4', 1.2, colour
    elif style == 'block':
        tex, tile = texture or CINDER, 0.8
        tint = (218, 224, 214) if colour == (255, 255, 255) else colour
    elif style == 'clay':
        tex, tile = texture or CLAY, 1.8
        tint = (224, 190, 152) if colour == (255, 255, 255) else colour
    else:
        raise ValueError('unknown wall_finish style %r' % style)
    if style == 'boards' and upright:
        # Rotate plank UVs by 90 degrees so horizontal board textures run vertically.
        uv = [(z0 / tile, -w / tile), (z0 / tile, w / tile), (height / tile, w / tile), (height / tile, -w / tile)]
        m.face([(-w, -thick, z0), (w, -thick, z0), (w, -thick, height), (-w, -thick, height)], (0, -1, 0), tex, tint, uv=uv, light=FRONT)
        for sx, nx in ((-w, -1), (w, 1)):
            m.face([(sx, -thick, z0), (sx, 0, z0), (sx, 0, height), (sx, -thick, height)], (nx, 0, 0), tex, tint, tile=tile, light=SIDE)
    else:
        m.box((-w, -thick, z0), (w, 0, height), tex, tint, tile=tile, skip='Yz')
    m.solid((-w, -thick, z0), (w, 0, height))
    m.make()
    return s
