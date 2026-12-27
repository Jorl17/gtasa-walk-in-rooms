"""The house that the player can buy in Dillimore, as a house that people walk into.

A country home: a living room behind the porch, a dining room, a bedroom with a walk-in closet, a kitchen, a back hall with the
door to the deck, a bathroom and a den where CJ saves. The windows, doors and height are those of the outside of the building."""
import copy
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
import doors as door_models
import pictures
import saving
import scene
import txd
from place import Place
import sets

p = Place('HouseDillimore', 'sw_bigburbsave2d', (795, -507), 12340)
building = p.building

# All positions are in the frame of the building. The front door and the porch are at -y, the deck with the back door at -x.
FLOOR, CEILING = 0.70, 3.36
UP = np.array((0.0, 0.0, 1.0))
# Inner faces of the outer walls. The house is an L: a wide wing at the street and a deep wing on the right behind it.
FRONT, WEST, FRONT_NORTH = -4.70, -8.98, 2.04
REAR_WEST, EAST, NORTH = -1.68, 6.19, 12.04
# Inner walls, each 0.1 m thick from this value.
LIVING = -1.75      # between the living room and the dining room
DINING = 2.35       # between the dining room and the bedroom with its closet
CLOSET = -0.90      # between the bedroom and the walk-in closet
CHANGE = 3.65       # the wall of the changing corner in the closet
KITCHEN = 2.04      # between the front rooms and the kitchen
REAR = 6.90         # between the kitchen and the back hall with the den
DEN = 2.15          # between the back hall with the bathroom and the den
BATH = 9.25         # between the back hall and the bathroom
INNER_TOP = FLOOR + 2.07    # openings of the inner doors, 3 cm inside the doors on each side
WIDE_TOP = FLOOR + 2.30     # open passages without a door


# ---- textures
def game(archive, *names):
    for name in names:
        p.texture(name, like=(archive, name))


game('savesfmid', 'ah_pnwainscot', 'ah_flroortile8', 'csnewspaper', 'ah_wdpanel')
game('sweetsmain', 'ah_wpaper12', 'ah_walltile6', 'motel_curt1')
game('sweetshall', 'ah_wpaper13', 'ah_dirtywalls8bit2')
game('svlamid', 'ah_pnwainscot6', 'carpet4kb')
game('carlslounge', 'wallpapkb1', 'burg_curt_1')
game('svcunthoose', 'wall6', 'ah_carpet5kb', 'ah_curtains1')
game('carls_kit1', 'wall7')
game('carls_kit2', 'curtain_sinkb')
game('svvgmid', 'mp_diner_woodwall', 'ah_flroortile11', 'ah_carpet4kb')
game('rylounge', 'mp_apt1_roomfloor', 'mp_apt1_kitchfloor')
game('gf4', 'des_ghotwood1')
game('gb_rugs01', 'gb_livingrug02')

# The window texture of the building, with the glass made see-through. The frames stay as they are.
image = np.array(txd.image(building.archive, 'sw_wind10', 512))
image[..., 3] = 255
for x0, x1 in ((27, 84), (96, 153), (164, 221), (289, 346), (357, 414), (426, 483)):
    for y0, y1 in ((58, 175), (195, 315), (334, 455)):
        image[y0:y1, x0:x1, 3] = 55
p.texture('ar_wind', Image.fromarray(image, 'RGBA'), plain=True)


def font(name, size):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def aged(image, seed=1):
    noise = np.random.default_rng(seed).normal(0, 6, (image.size[1], image.size[0], 1))
    return Image.fromarray(np.clip(np.asarray(image) + noise, 0, 255).astype(np.uint8))


def saved_picture(name, make):
    """A picture from the game, drawn once and kept, because it takes a while."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'HouseDillimore', name + '.png')
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        make().save(path)
    return Image.open(path).convert('RGB')


def county_map():
    """The part of the map of the game around Dillimore, on a sheet with the name of the county."""
    low, high = (250, -950), (1250, 50)
    sheet = Image.new('RGB', (512, 512), (226, 214, 184))
    part = pictures.state_map(low, high, (472, 420))
    sheet.paste(part, (20, 20))
    d = ImageDraw.Draw(sheet)
    x, y = pictures.on_map(700, -500, low, high, (472, 420))
    d.text((20 + x, 20 + y), 'DILLIMORE', font=font('arialbd', 26), fill=(30, 20, 10), anchor='mm', stroke_width=2, stroke_fill=(236, 226, 196))
    d.text((256, 476), 'RED COUNTY', font=font('timesbd', 40), fill=(60, 40, 24), anchor='mm')
    d.rectangle((20, 20, 491, 439), outline=(90, 70, 45), width=3)
    return sheet


def old_photo():
    card = Image.new('RGB', (512, 512), (232, 224, 204))
    card.paste(saved_picture('photo', lambda: pictures.photo((600, -640, 60), (760, -520, 14), (480, 440), radius=220, fov=62, old=True)), (16, 16))
    ImageDraw.Draw(card).text((256, 484), 'Dillimore', font=font('segoepr', 26), fill=(60, 40, 24), anchor='mm')
    return card


def fridge_note():
    sheet = Image.new('RGB', (256, 256), (236, 228, 150))
    d = ImageDraw.Draw(sheet)
    for i, line in enumerate(('If the sheriff', 'asks, I was', 'fishing.', 'All week.')):
        d.text((128, 52 + 52 * i), line, font=font('segoepr', 30), fill=(30, 40, 100), anchor='mm')
    d.rectangle((96, 0, 160, 22), fill=(205, 196, 170))  # the tape
    return aged(sheet)


p.texture('ar_dmap', aged(county_map(), 2))
p.texture('ar_dphoto', old_photo())


def fish_chart():
    """A chart of the fish of the county, for the den."""
    card = Image.new('RGB', (256, 256), (222, 212, 180))
    d = ImageDraw.Draw(card)
    font = ImageFont.truetype('C:/Windows/Fonts/georgiab.ttf', 22)
    d.text((128, 26), 'RED COUNTY FISH', font=font, fill=(50, 40, 30), anchor='mm')
    for i, (name, colour) in enumerate((('TROUT', (96, 120, 90)), ('BASS', (70, 96, 60)), ('PERCH', (170, 130, 50)), ('CATFISH', (100, 90, 84)))):
        y = 72 + 46 * i
        d.ellipse((34, y - 14, 148, y + 14), fill=colour)
        d.polygon([(140, y), (178, y - 18), (178, y + 18)], fill=colour)
        d.ellipse((50, y - 6, 58, y + 2), fill=(20, 18, 16))
        d.text((214, y), name, font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf', 15), fill=(50, 40, 30), anchor='mm')
    return card


p.texture('ar_dfish', fish_chart())
p.texture('ar_dnote', fridge_note())
p.texture('ar_dblack', aged(Image.new('RGB', (64, 64), (28, 26, 24))), plain=True)
p.texture('ar_dsteel', Image.new('RGB', (8, 8), (196, 200, 204)), plain=True)


# ---- flat faces
class Mesh:
    """Flat faces with textures, in the frame of the building, with collision when asked."""

    def __init__(self):
        self.v, self.t, self.uv, self.normal, self.day, self.night, self.mat, self.textures, self.solid = [], [], [], [], [], [], [], [], []

    def quad(self, corners, texture, uv, normal, solid=True, shade=1.0):
        """corners go around the rectangle. The face looks along `normal`."""
        c = np.asarray(corners, float)
        uv = np.asarray(uv, float)
        normal = np.asarray(normal, float)
        if abs(normal[2]) < 0.5:
            across = c @ np.cross(UP, normal)  # to the right of someone who looks at the face
            if (across - across.mean()) @ (uv[:, 0] - uv[:, 0].mean()) < -1e-6:
                uv = np.column_stack([uv[:, 0].min() + uv[:, 0].max() - uv[:, 0], uv[:, 1]])
        if np.cross(c[1] - c[0], c[2] - c[0]) @ normal < 0:
            c, uv = c[::-1], uv[::-1]
        if texture not in self.textures:
            self.textures.append(texture)
        base = len(self.v)
        for q, t in zip(c, uv):
            # Darker towards the floor and the ceiling, as in the rooms of the game.
            k = shade * (0.82 + 0.18 * min(1.0, max(0.0, min(q[2] - FLOOR, CEILING - q[2] + 0.25) / 0.6)))
            self.v.append(q)
            self.uv.append(t)
            self.normal.append(normal)
            self.day.append([min(255, x * k) for x in (92, 86, 77)] + [255])
            self.night.append([min(255, x * k) for x in (58, 50, 37)] + [255])
        self.t += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
        self.mat += [self.textures.index(texture)] * 2
        if solid:
            self.solid.append(c)

    def box(self, low, high, texture, solid=False, rate=1.0, faces='xXyYzZ', shade=1.0):
        low, high = np.asarray(low, float), np.asarray(high, float)
        for name in faces:
            axis, end = 'xyz'.index(name.lower()), name.isupper()
            a, b = [i for i in range(3) if i != axis]
            corners = []
            for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)):
                q = np.empty(3)
                q[axis] = (high if end else low)[axis]
                q[a], q[b] = (low, high)[i][a], (low, high)[j][b]
                corners.append(q)
            normal = np.zeros(3)
            normal[axis] = 1 if end else -1
            uv = [((q[a] - low[a]) * rate, (high[b] - q[b]) * rate) for q in corners]
            self.quad(corners, texture, uv, normal, solid, shade)

    def panel(self, centre, normal, width, height, texture):
        """A picture on a wall: all of the texture on one rectangle."""
        n = np.asarray(normal, float)
        along = np.cross(UP, n)
        c = [np.asarray(centre) + along * width / 2 * i + UP * height / 2 * j for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        self.quad(c, texture, [(0, 0), (1, 0), (1, 1), (0, 1)], n, False, 1.25)

    def framed(self, centre, normal, width, height, texture):
        """A picture in a wooden frame."""
        n = np.asarray(normal, float)
        along = np.abs(np.cross(UP, n))
        centre = np.asarray(centre, float)
        half = along * (width / 2 + 0.04) + UP * (height / 2 + 0.04)
        self.box(centre - half + np.minimum(n * 0.001, n * 0.025), centre + half + np.maximum(n * 0.001, n * 0.025), 'des_ghotwood1', shade=1.3)
        self.panel(centre + n * 0.028, normal, width, height, texture)

    def part(self):
        materials = [dff.material(t) for t in self.textures]
        return dff.Part(np.array(self.v), self.t, self.mat, materials, self.uv, np.array(self.normal), np.array(self.day, np.uint8),
                        np.array(self.night, np.uint8), 'house')

    def collision(self):
        c = col.Collision('new', 0)
        for q in self.solid:
            c.add_faces(q, [(0, 1, 2), (0, 2, 3)], 0)
        return c


# ---- the walls, floor and ceiling
shell = Mesh()
# style -> (the lower wall, its height, the upper wall). Every room has a wooden skirting board and a white moulding.
STYLES = {'living': ('ah_pnwainscot', 0.95, 'ah_wpaper12'), 'dining': ('ah_pnwainscot', 0.95, 'ah_wpaper13'),
          'bed': (None, 0, 'wallpapkb1'), 'closet': (None, 0, 'ah_wpaper13'), 'kitchen': ('ah_pnwainscot6', 0.95, 'ah_dirtywalls8bit2'),
          'hall': ('wall7', 1.1, 'wall6'), 'bath': ('ah_walltile6', 1.35, 'wall6'), 'den': ('mp_diner_woodwall', 1.0, 'mp_diner_woodwall')}


def band(a, b, normal, low, high, texture, rate_u, v_low, v_high):
    """A strip of wall from a to b (x, y) between two heights."""
    if high - low < 0.005:
        return
    a, b = np.array((*a, 0.0)), np.array((*b, 0.0))
    start = (a[0] + a[1]) * rate_u
    end = start + np.linalg.norm(b - a) * rate_u
    shell.quad([a + UP * low, b + UP * low, b + UP * high, a + UP * high], texture,
               [(start, v_low), (end, v_low), (end, v_high), (start, v_high)], (*normal, 0))


def layers(style):
    """(low, high, texture, repeats per metre along, v at low, v at high) from the floor to the ceiling."""
    lower, height, upper = STYLES[style]
    base, top = FLOOR + 0.12, CEILING - 0.09
    out = [(FLOOR, base, 'des_ghotwood1', 1.0, 0.15, 0.0)]
    if lower:
        rate = 1.6 if style == 'bath' else 1.0
        out.append((base, FLOOR + height, lower, rate, rate * height if style == 'bath' else 1.0, 0.0))
        out.append((FLOOR + height, FLOOR + height + 0.05, 'des_ghotwood1', 1.0, 0.06, 0.0))
        base = FLOOR + height + 0.05
    out.append((base, top, upper, 0.7, (top - base) * 0.7, 0.0))
    out.append((top, CEILING, 'wall6', 0.5, 0.1, 0.0))
    return out


def wall(a, b, normal, style, holes=()):
    """A wall face from a to b. holes: (from, to, low, high), from and to along the wall."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    axis = 0 if abs(b[0] - a[0]) > abs(b[1] - a[1]) else 1
    start, end = sorted((a[axis], b[axis]))
    point = lambda s: (s, a[1]) if axis == 0 else (a[0], s)
    stops = sorted({start, end} | {x for h in holes for x in h[:2] if start < x < end})
    for s, e in zip(stops, stops[1:]):
        hole = next((h for h in holes if h[0] < (s + e) / 2 < h[1]), None)
        for low, high, texture, rate, v0, v1 in layers(style):
            pieces = [(low, high)] if not hole else [(low, min(high, hole[2])), (max(low, hole[3]), high)]
            for z0, z1 in pieces:
                if z1 > z0:
                    v = lambda z: v0 + (v1 - v0) * (z - low) / (high - low)
                    band(point(s), point(e), normal, z0, z1, texture, rate, v(z0), v(z1))


def doorway(axis, at, s, e, top):
    """The inside of an opening through an inner wall from `at` to at + 0.1, with a wooden frame on both sides."""
    swap = (lambda q: q) if axis == 0 else (lambda q: (q[1], q[0], q[2]))
    for value, facing in ((s, 1), (e, -1)):
        shell.quad([swap(q) for q in ((at, value, FLOOR), (at + 0.1, value, FLOOR), (at + 0.1, value, top), (at, value, top))],
                   'des_ghotwood1', [(0, 1), (0.1, 1), (0.1, 0), (0, 0)], swap((0, facing, 0)))
    shell.quad([swap(q) for q in ((at, s, top), (at + 0.1, s, top), (at + 0.1, e, top), (at, e, top))],
               'des_ghotwood1', [(0, 0), (0.1, 0), (0.1, 1), (0, 1)], (0, 0, -1), False)
    for x0, x1 in ((at - 0.015, at), (at + 0.1, at + 0.115)):
        for y0, y1, z0, z1 in ((s - 0.07, s, FLOOR, top + 0.07), (e, e + 0.07, FLOOR, top + 0.07), (s, e, top, top + 0.07)):
            shell.box(swap((x0, y0, z0)), swap((x1, y1, z1)), 'des_ghotwood1', shade=1.3)


# Openings of the doors to the outside, 3 cm inside the doors.
FRONT_DOOR = (-3.77, -2.33)
BACK_DOOR = (8.03, 8.92)
FRONT_TOP, BACK_TOP = 3.15, FLOOR + 2.06
# Openings inside: (from, to) along their wall.
ARCH = (-2.8, 0.5)           # living room - dining room
BED_DOOR = (-4.50, -3.61)
CLOSET_WAY = (5.05, 6.0)
CHANGE_WAY = (-0.08, 1.18)   # the changing scene of the game has its door here
KITCHEN_WAY = (-0.55, 1.45)  # dining room - kitchen
HALL_WAY = (-0.75, 0.25)     # kitchen - back hall
BATH_DOOR = (-0.15, 0.74)
DEN_DOOR = (7.30, 8.19)
CHANGE_TOP = FLOOR + 2.47
hole = lambda d, top=INNER_TOP: (*d, FLOOR - 1, top)

# The windows of the building: the axis through the wall, its outer and inner face, (from, to) along the wall, u of the
# texture at `from` and `to`, the walls of the room that end this wall, and the cloth of the drapes.
WIN_LOW, WIN_HIGH = 1.42, 2.66
WINDOWS = (('living_front', 1, -4.84, FRONT, (-7.44, -4.30), (0.0, 1.0), (WEST, LIVING), 'motel_curt1'),
           ('dining', 1, -4.84, FRONT, (-0.76, 1.22), (0.5, 1.0), (LIVING + 0.1, DINING), 'ah_curtains1'),
           ('bedroom_front', 1, -4.84, FRONT, (3.29, 5.27), (0.0, 0.5), (DINING + 0.1, EAST), 'burg_curt_1'),
           ('living_side', 0, -9.10, WEST, (-2.32, -0.34), (0.5, 1.0), (FRONT, FRONT_NORTH), 'motel_curt1'),
           ('kitchen_deck', 0, -1.80, REAR_WEST, (3.76, 5.74), (0.0, 0.5), (KITCHEN + 0.1, REAR), 'curtain_sinkb'),
           ('bathroom_deck', 0, -1.80, REAR_WEST, (9.45, 11.33), (0.0, 0.5), (BATH + 0.1, NORTH), 'curtain_sinkb'),
           ('bathroom_back', 1, 12.16, NORTH, (0.87, 1.72), (0.68, 0.96), (REAR_WEST, DEN), 'curtain_sinkb'),
           ('den_back', 1, 12.16, NORTH, (2.92, 3.77), (0.18, 0.46), (DEN + 0.1, EAST), 'ah_curtains1'),
           ('bedroom_side', 0, 6.31, EAST, (-3.23, -1.25), (0.5, 1.0), (FRONT, CLOSET), 'burg_curt_1'),
           ('kitchen_side', 0, 6.31, EAST, (5.25, 6.12), (0.04, 0.32), (KITCHEN + 0.1, REAR), 'curtain_sinkb'),
           ('den_side', 0, 6.31, EAST, (8.58, 10.56), (0.0, 0.5), (REAR + 0.1, NORTH), 'ah_curtains1'))


def window_hole(name):
    w = next(w for w in WINDOWS if w[0] == name)
    return (*w[4], WIN_LOW, WIN_HIGH)


# outer walls
wall((WEST, FRONT), (WEST, FRONT_NORTH), (1, 0), 'living', [window_hole('living_side')])
wall((WEST, FRONT), (LIVING, FRONT), (0, 1), 'living', [(*FRONT_DOOR, FLOOR - 1, FRONT_TOP), window_hole('living_front')])
wall((WEST, FRONT_NORTH), (LIVING, FRONT_NORTH), (0, -1), 'living')
wall((LIVING + 0.1, FRONT), (DINING, FRONT), (0, 1), 'dining', [window_hole('dining')])
wall((DINING + 0.1, FRONT), (EAST, FRONT), (0, 1), 'bed', [window_hole('bedroom_front')])
wall((EAST, FRONT), (EAST, CLOSET), (-1, 0), 'bed', [window_hole('bedroom_side')])
wall((EAST, CLOSET + 0.1), (EAST, KITCHEN), (-1, 0), 'closet')
wall((REAR_WEST, KITCHEN + 0.1), (REAR_WEST, REAR), (1, 0), 'kitchen', [window_hole('kitchen_deck')])
wall((EAST, KITCHEN + 0.1), (EAST, REAR), (-1, 0), 'kitchen', [window_hole('kitchen_side')])
wall((REAR_WEST, REAR + 0.1), (REAR_WEST, BATH), (1, 0), 'hall', [(*BACK_DOOR, FLOOR - 1, BACK_TOP)])
wall((REAR_WEST, BATH + 0.1), (REAR_WEST, NORTH), (1, 0), 'bath', [window_hole('bathroom_deck')])
wall((REAR_WEST, NORTH), (DEN, NORTH), (0, -1), 'bath', [window_hole('bathroom_back')])
wall((DEN + 0.1, NORTH), (EAST, NORTH), (0, -1), 'den', [window_hole('den_back')])
wall((EAST, REAR + 0.1), (EAST, NORTH), (-1, 0), 'den', [window_hole('den_side')])

# inner walls
wall((LIVING, FRONT), (LIVING, FRONT_NORTH), (-1, 0), 'living', [hole(ARCH, WIDE_TOP)])
wall((LIVING + 0.1, FRONT), (LIVING + 0.1, KITCHEN), (1, 0), 'dining', [hole(ARCH, WIDE_TOP)])
doorway(0, LIVING, *ARCH, WIDE_TOP)
# The wall between the living room and the deep wing has a strip above the kitchen.
wall((LIVING, FRONT_NORTH), (LIVING + 0.1, FRONT_NORTH), (0, -1), 'living')
wall((DINING, FRONT), (DINING, KITCHEN), (-1, 0), 'dining', [hole(BED_DOOR)])
wall((DINING + 0.1, FRONT), (DINING + 0.1, CLOSET), (1, 0), 'bed', [hole(BED_DOOR)])
wall((DINING + 0.1, CLOSET + 0.1), (DINING + 0.1, KITCHEN), (1, 0), 'closet')
doorway(0, DINING, *BED_DOOR, INNER_TOP)
wall((DINING + 0.1, CLOSET), (EAST, CLOSET), (0, -1), 'bed', [hole(CLOSET_WAY)])
wall((DINING + 0.1, CLOSET + 0.1), (EAST, CLOSET + 0.1), (0, 1), 'closet', [hole(CLOSET_WAY)])
doorway(1, CLOSET, *CLOSET_WAY, INNER_TOP)
wall((CHANGE, CLOSET + 0.1), (CHANGE, KITCHEN), (-1, 0), 'closet', [hole(CHANGE_WAY, CHANGE_TOP)])
wall((CHANGE + 0.1, CLOSET + 0.1), (CHANGE + 0.1, KITCHEN), (1, 0), 'closet', [hole(CHANGE_WAY, CHANGE_TOP)])
doorway(0, CHANGE, *CHANGE_WAY, CHANGE_TOP)
wall((LIVING + 0.1, KITCHEN), (DINING, KITCHEN), (0, -1), 'dining', [hole(KITCHEN_WAY, WIDE_TOP)])
wall((DINING + 0.1, KITCHEN), (EAST, KITCHEN), (0, -1), 'closet')
wall((REAR_WEST, KITCHEN + 0.1), (EAST, KITCHEN + 0.1), (0, 1), 'kitchen', [hole(KITCHEN_WAY, WIDE_TOP)])
doorway(1, KITCHEN, *KITCHEN_WAY, WIDE_TOP)
wall((REAR_WEST, REAR), (EAST, REAR), (0, -1), 'kitchen', [hole(HALL_WAY)])
wall((REAR_WEST, REAR + 0.1), (DEN, REAR + 0.1), (0, 1), 'hall', [hole(HALL_WAY)])
wall((DEN + 0.1, REAR + 0.1), (EAST, REAR + 0.1), (0, 1), 'den')
doorway(1, REAR, *HALL_WAY, INNER_TOP)
wall((DEN, REAR + 0.1), (DEN, BATH), (-1, 0), 'hall', [hole(DEN_DOOR)])
wall((DEN, BATH + 0.1), (DEN, NORTH), (-1, 0), 'bath')
wall((DEN + 0.1, REAR + 0.1), (DEN + 0.1, NORTH), (1, 0), 'den', [hole(DEN_DOOR)])
doorway(0, DEN, *DEN_DOOR, INNER_TOP)
wall((REAR_WEST, BATH), (DEN, BATH), (0, -1), 'hall', [hole(BATH_DOOR)])
wall((REAR_WEST, BATH + 0.1), (DEN, BATH + 0.1), (0, 1), 'bath', [hole(BATH_DOOR)])
doorway(1, BATH, *BATH_DOOR, INNER_TOP)


def plane(x0, y0, x1, y1, z, texture, rate, normal, step=1.5):
    for x in np.arange(x0, x1 - 1e-6, step):
        for y in np.arange(y0, y1 - 1e-6, step):
            c = [(x, y, z), (min(x + step, x1), y, z), (min(x + step, x1), min(y + step, y1), z), (x, min(y + step, y1), z)]
            shell.quad(c, texture, [(q[0] * rate, q[1] * rate) for q in c], (0, 0, normal))


# The floors. Each reaches to the middle of the inner walls around it.
for x0, y0, x1, y1, texture, rate in (
        (WEST, FRONT, LIVING + 0.05, FRONT_NORTH, 'mp_apt1_roomfloor', 0.5),
        (LIVING + 0.05, FRONT, DINING + 0.05, KITCHEN + 0.05, 'mp_apt1_roomfloor', 0.5),
        (DINING + 0.05, FRONT, EAST, CLOSET + 0.05, 'ah_carpet5kb', 0.6),
        (DINING + 0.05, CLOSET + 0.05, EAST, KITCHEN + 0.05, 'carpet4kb', 0.8),
        (REAR_WEST, KITCHEN + 0.05, EAST, REAR + 0.05, 'ah_flroortile8', 1.6),
        (REAR_WEST, REAR + 0.05, DEN + 0.05, BATH + 0.05, 'mp_apt1_kitchfloor', 0.7),
        (REAR_WEST, BATH + 0.05, DEN + 0.05, NORTH, 'ah_flroortile11', 1.6),
        (DEN + 0.05, REAR + 0.05, EAST, NORTH, 'ah_carpet4kb', 0.8)):
    plane(x0, y0, x1, y1, FLOOR, texture, rate, 1)
AREAS = ((WEST, FRONT, LIVING + 0.1, FRONT_NORTH), (LIVING + 0.1, FRONT, EAST, KITCHEN), (REAR_WEST, KITCHEN, EAST, NORTH))
for area in AREAS:
    plane(*area, CEILING, 'wall6', 0.4, -1)

# ---- the windows: the frame through the wall and the pane, where the outside of the building has them
panes = Mesh()


def swapped(axis):
    """From (through the wall, along the wall, height) to (x, y, z)."""
    return (lambda q: q) if axis == 0 else (lambda q: (q[1], q[0], q[2]))


for name, axis, outer, inner, (s, e), (u0, u1), _, _ in WINDOWS:
    swap = swapped(axis)
    facing = 1 if outer > inner else -1  # towards the street
    glass = outer - facing * 0.02
    a, b = np.array(swap((glass, s - 0.01, 0.0))), np.array(swap((glass, e + 0.01, 0.0)))
    corners = [a + UP * (WIN_LOW - 0.01), b + UP * (WIN_LOW - 0.01), b + UP * (WIN_HIGH + 0.01), a + UP * (WIN_HIGH + 0.01)]
    normal = np.array(swap((facing, 0, 0)), float)
    panes.quad(corners, 'ar_wind', [(u0, -1.01), (u1, -1.01), (u1, -1.99), (u0, -1.99)], normal, True)
    # The second face has the same picture, so that the frame is in the same place from both sides.
    first = len(panes.v) - 4
    for values in (panes.v, panes.uv, panes.day, panes.night):
        values.extend(values[first:first + 4])
    panes.normal.extend(-q for q in panes.normal[first:first + 4])
    panes.t += [tuple(i + 4 for i in q[::-1]) for q in panes.t[-2:]]
    panes.mat += panes.mat[-2:]
    panes.solid.append(panes.solid[-1][::-1])
    for value, side in ((s, 1), (e, -1)):
        shell.quad([swap(q) for q in ((inner, value, WIN_LOW), (glass, value, WIN_LOW), (glass, value, WIN_HIGH), (inner, value, WIN_HIGH))],
                   'des_ghotwood1', [(0, 1), (0.15, 1), (0.15, 0), (0, 0)], swap((0, side, 0)), True, 1.3)
    for z, side in ((WIN_LOW, 1), (WIN_HIGH, -1)):
        shell.quad([swap(q) for q in ((inner, s, z), (glass, s, z), (glass, e, z), (inner, e, z))], 'des_ghotwood1',
                   [(0, 0), (0.15, 0), (0.15, 1), (0, 1)], (0, 0, side), True, 1.3)
    # a sill board that sticks out into the room
    low, high = sorted((inner, inner - facing * 0.05))
    shell.box(swap((low, s - 0.05, WIN_LOW - 0.04)), swap((high, e + 0.05, WIN_LOW)), 'des_ghotwood1', shade=1.4)

# ---- drapes: each pair is made for its own window
drapes = Mesh()


def hang(axis, inner, facing, s, e, z0, z1, cloth, solid=True):
    """A panel of cloth in folds, from s to e along the wall."""
    swap = swapped(axis)
    folds = max(3, int(round((e - s) / 0.07)))
    at = np.linspace(s, e, folds + 1)
    depth = [0.035 if i % 2 == 0 else 0.085 for i in range(folds + 1)]
    for i in range(folds):
        a = np.array(swap((inner + facing * depth[i], at[i], 0.0)))
        b = np.array(swap((inner + facing * depth[i + 1], at[i + 1], 0.0)))
        along = b - a
        n = np.cross(along, UP)
        n /= np.linalg.norm(n)
        if n @ np.array(swap((facing, 0, 0))) < 0:
            n = -n
        uv = [(i / folds, 1.0), ((i + 1) / folds, 1.0), ((i + 1) / folds, 0.02), (i / folds, 0.02)]
        for normal, shade in ((n, 1.35 if i % 2 else 1.05), (-n, 0.9)):
            drapes.quad([a + UP * z0, b + UP * z0, b + UP * z1, a + UP * z1], cloth, uv, normal, False, shade)
    flat = [np.array(swap((inner + facing * 0.06, v, 0.0))) for v in (s, e)]
    if solid:
        drapes.solid.append(np.array([flat[0] + UP * z0, flat[1] + UP * z0, flat[1] + UP * z1, flat[0] + UP * z1]))


for name, axis, outer, inner, (s, e), _, (wall0, wall1), cloth in WINDOWS:
    facing = -1 if outer > inner else 1  # into the room
    small = cloth == 'curtain_sinkb'  # the cloth of the kitchen and the bathroom
    width = min(0.40, max(0.34 if small else 0.24, 0.24 * (e - s)))
    cover = 0.06
    left = (max(s + cover - width, wall0 + 0.02), s + cover)
    right = (e - cover, min(e - cover + width, wall1 - 0.02))
    for a, b in (left, right):
        hang(axis, inner, facing, a, b, WIN_LOW - 0.28, WIN_HIGH + 0.07, cloth)
    if small:  # and a short strip of the same cloth across the top, so that the narrow sides read as a curtain
        hang(axis, inner + facing * 0.012, facing, left[1], right[0], WIN_HIGH - 0.17, WIN_HIGH + 0.07, cloth, solid=False)
    swap = swapped(axis)
    low, high = sorted((inner + facing * 0.05, inner + facing * 0.075))
    shell.box(swap((low, left[0] - 0.015, WIN_HIGH + 0.06)), swap((high, right[1] + 0.015, WIN_HIGH + 0.085)), 'ar_dblack')

# ---- small things of our own
things = Mesh()
# The living room: the map of the county above the television, the old photo, a newspaper on the low table.
things.framed((-7.9, FRONT_NORTH, FLOOR + 1.6), (0, -1, 0), 0.8, 0.8, 'ar_dmap')
things.framed((WEST, 0.95, FLOOR + 1.45), (1, 0, 0), 0.55, 0.55, 'ar_dphoto')
paper = [(-6.45, -0.45), (-6.05, -0.52), (-5.98, -0.02), (-6.38, 0.05)]
things.quad([(x, y, FLOOR + 0.512) for x, y in paper], 'csnewspaper', [(0, 1), (1, 1), (1, 0), (0, 0)], (0, 0, 1), False, 1.2)
# The kitchen: the note on the fridge. (The fridge is placed below, at x 0.25 to 1.25.)
things.panel((0.71, REAR - 0.955, FLOOR + 1.35), (0, -1, 0), 0.22, 0.22, 'ar_dnote')
# the back hall: a board with hooks and a shelf for boots
things.box((DEN - 0.04, 8.4, FLOOR + 1.6), (DEN, 9.2, FLOOR + 1.72), 'des_ghotwood1', faces='xyYzZ', shade=1.4)
for y in (8.55, 8.8, 9.05):
    things.box((DEN - 0.12, y - 0.015, FLOOR + 1.63), (DEN - 0.04, y + 0.015, FLOOR + 1.67), 'ar_dblack', faces='xyYzZ')
# the bathroom: the plain pane behind the mirror, and a towel on its rail above the end of the tub
things.box((-0.99, BATH + 0.1, FLOOR + 1.24), (-0.41, BATH + 0.12, FLOOR + 1.86), 'des_ghotwood1', faces='xXyzZY', shade=1.4)
things.quad([(x, BATH + 0.122, z) for x, z in ((-0.95, FLOOR + 1.28), (-0.45, FLOOR + 1.28), (-0.45, FLOOR + 1.82), (-0.95, FLOOR + 1.82))],
            'ar_dsteel', [(0, 1), (1, 1), (1, 0), (0, 0)], (0, 1, 0), False, 1.6)  # behind the real mirror
things.box((DEN - 0.08, 10.25, FLOOR + 1.3), (DEN - 0.06, 10.75, FLOOR + 1.32), 'ar_dblack')
things.box((DEN - 0.09, 10.32, FLOOR + 0.82), (DEN - 0.035, 10.68, FLOOR + 1.32), 'burg_curt_1', faces='xXyYZ', shade=1.4)
# the closet: a shelf with a rail below it along the far wall of both parts
for x0, x1 in ((DINING + 0.1, CHANGE), (CHANGE + 0.6, EAST)):
    things.box((x0, KITCHEN - 0.52, FLOOR + 1.9), (x1, KITCHEN, FLOOR + 1.94), 'des_ghotwood1', faces='xXyzZ')
    things.box((x0, KITCHEN - 0.3, FLOOR + 1.77), (x1, KITCHEN - 0.27, FLOOR + 1.8), 'ar_dblack', faces='yYzZ')
# the den: a photo over the desk
things.framed((4.75, REAR + 0.1, FLOOR + 1.6), (0, 1, 0), 0.6, 0.6, 'ar_dfish')
# mats inside both doors to the outside
for x0, y0, x1, y1 in ((-3.55, FRONT + 0.15, -2.55, FRONT + 0.75), (REAR_WEST + 0.12, 8.1, REAR_WEST + 0.72, 8.85)):
    things.quad([(x0, y0, FLOOR + 0.012), (x1, y0, FLOOR + 0.012), (x1, y1, FLOOR + 0.012), (x0, y1, FLOOR + 0.012)],
                'ah_carpet4kb', [(0, 1), (1, 1), (1, 0), (0, 0)], (0, 0, 1), False, 0.8)
# a large rug between the couch and the television
rug = [(-7.8, -1.35), (-4.6, -1.35), (-4.6, 0.85), (-7.8, 0.85)]
things.quad([(x, y, FLOOR + 0.008) for x, y in rug], 'gb_livingrug02', [(0, 0), (0, 1), (0.5, 1), (0.5, 0)], (0, 0, 1), False, 1.1)
# thresholds of the doors to the outside
for x0, y0, x1, y1 in ((FRONT_DOOR[0], -4.84, FRONT_DOOR[1], FRONT), (-1.80, BACK_DOOR[0], REAR_WEST, BACK_DOOR[1])):
    c = [(x0, y0, FLOOR), (x1, y0, FLOOR), (x1, y1, FLOOR), (x0, y1, FLOOR)]
    shell.quad(c, 'des_ghotwood1', [(q[0], q[1]) for q in c], (0, 0, 1))

# ---- our models
p.make([shell.part()], (0, 0, 0), shell.collision(), name='ar_dill_house')
p.make([drapes.part()], (0, 0, 0), drapes.collision(), name='ar_dill_drapes')
bits_solid = things.collision()
# Nobody walks into the clothes, or through the back of the desk chair in the den, which has no collision of its own.
bits_solid.boxes = [(4.5, REAR + 1.5, FLOOR, 5.0, REAR + 1.75, FLOOR + 1.0, 0, 0, 0, 0),
                    (DINING + 0.1, KITCHEN - 0.55, FLOOR, CHANGE, KITCHEN, FLOOR + 1.9, 0, 0, 0, 0),
                    (CHANGE + 0.6, KITCHEN - 0.55, FLOOR, EAST, KITCHEN, FLOOR + 1.9, 0, 0, 0, 0)]
def chrome(low, high):
    """A piece of a tap: bright on top, darker on the sides, so that it does not read as flat grey."""
    for faces, shade in (('Z', 1.5), ('xX', 1.05), ('yY', 0.8), ('z', 0.55)):
        things.box(low, high, 'ar_dsteel', faces=faces, shade=shade)


# A tap behind the two basins of the kitchen sink. It is part of this model: one more model would leave the merging of
# the furniture one model number short, and the place would pass its limit of draw calls.
for low, high in (((3.765, -0.115, 0.875), (3.795, -0.085, 1.075)), ((3.766, -0.32, 1.055), (3.794, -0.115, 1.08)),
                  ((3.768, -0.32, 1.01), (3.792, -0.296, 1.055)), ((3.69, -0.11, 0.875), (3.715, -0.09, 0.945)),
                  ((3.845, -0.11, 0.875), (3.87, -0.09, 0.945))):
    chrome(np.add(low, (0, REAR, FLOOR)), np.add(high, (0, REAR, FLOOR)))
# The tap of the basin in the bathroom, which the basin of the game does not have.
for low, high in (((-0.715, 9.405, 1.63), (-0.685, 9.435, 1.77)), ((-0.714, 9.435, 1.75), (-0.686, 9.56, 1.775)),
                  ((-0.712, 9.536, 1.715), (-0.688, 9.56, 1.75)), ((-0.8, 9.41, 1.63), (-0.775, 9.43, 1.69)),
                  ((-0.625, 9.41, 1.63), (-0.6, 9.43, 1.69))):
    chrome(low, high)
p.make([things.part()], (0, 0, 0), bits_solid, name='ar_dill_bits')


# ---- furniture and doors of the game
def turn(degrees):
    a = math.radians(degrees)
    return np.array(((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1)))


def stand(number, x, y, degrees=0, z=FLOOR):
    """A model of the game, turned counter-clockwise, with the middle of its outline at (x, y) and its underside at z.
    Sofas and cupboards of the game have their front at -y, but not all chairs: see SETS.md."""
    name, archive = assets.models()[number][:2]
    thing = scene.Thing(name, archive, (0, 0, 0), turn(degrees) @ building.rows, number=number)
    v = np.vstack([q.v for q in thing.parts]) @ turn(degrees)
    at = np.array((x, y, z), float) - (*((v.min(0) + v.max(0))[:2] / 2), v.min(0)[2])
    thing.position = p.world(at)[0]
    p.room.append(thing)
    return thing


front_door = p.swap_door('gen_doorext04', 'glazed')
back_door = p.door('dark', (-1.74, BACK_DOOR[0] - 0.03, FLOOR), 90)
p.door('panel', (DINING + 0.05, BED_DOOR[0] - 0.03, FLOOR), 90)
p.door('panel', (BATH_DOOR[1] + 0.03, BATH + 0.05, FLOOR), 180)
p.door('panel', (DEN + 0.05, DEN_DOOR[0] - 0.03, FLOOR), 90)

# living room: the couch faces the television
stand(2313, -6.2, 1.5)                                # television stand against the north wall
stand(1747, -6.2, 1.55, 0, FLOOR + 0.5)
stand(1712, -6.2, -1.75, 180)                         # couch
stand(2346, -6.2, -0.25)                              # low table
stand(1735, -8.2, 0.75, 90)                            # armchair with flowers
stand(2096, -4.2, 0.6, -90)                           # rocking chair
stand(1711, -3.9, -1.0, -90)                          # second armchair
stand(2021, -2.1, -3.4, -90)                         # chest of drawers by the front door
stand(2247, -2.1, -3.4, 0, FLOOR + 0.86)             # with a vase
stand(1742, -4.6, 1.8)                                # bookshelf
stand(2010, -8.35, -4.07)                             # plant in the corner
stand(1736, -3.0, FRONT_NORTH - 0.31, 0, FLOOR + 1.45)  # stag head

# dining room
stand(2112, 0.35, -1.55)
for x, y, d in ((-0.55, -1.55, 180), (1.25, -1.55, 0), (0.35, -0.65, 90), (0.35, -2.45, -90)):  # the front of this chair is at its -x
    stand(2120, x, y, d)
stand(2084, DINING - 0.41, 0.65, -90)                 # open sideboard
stand(2832, DINING - 0.41, 0.65, -90, FLOOR + 0.9)    # with crockery on it
stand(2247, 0.35, -1.55, 0, FLOOR + 0.8)              # vase

# bedroom: the head of the bed is at the west wall
stand(2302, 3.79, -2.0, 90)
stand(2331, 2.80, -3.25, 90)
stand(2196, 2.85, -3.05, 0, FLOOR + 0.63)             # reading lamp
stand(2021, EAST - 0.3, -4.12, -90)                   # chest of drawers
stand(2842, 3.9, -3.55, 0, FLOOR - 0.008)

# walk-in closet: clothes in the corner behind the changing wall and on the rail in front of it
for number, x in ((2374, 2.75), (2396, 3.25)):
    stand(number, x, KITCHEN - 0.29, 0, FLOOR + 0.82)
for number, x in ((2399, 4.55), (2374, 5.1), (2396, 5.65)):
    stand(number, x, KITCHEN - 0.29, 0, FLOOR + 0.82)
stand(2384, 4.7, KITCHEN - 0.28, 0, FLOOR + 1.94)     # folded clothes on the shelf
stand(2386, 5.6, KITCHEN - 0.28, 0, FLOOR + 1.94)

# kitchen: the counters stand against the wall to the back rooms
for number, x in ((2147, 0.75), (2014, 1.75), (2013, 3.25), (2017, 4.75)):
    # The cooker 2017 reaches 15 cm below the other units, so it goes that much into the floor to line up with them.
    stand(number, x, REAR - 0.5 if number != 2147 else REAR - 0.45, 0, FLOOR - (0.15 if number == 2017 else 0))
stand(2018, EAST - 0.5, 3.0, -90)                     # washing machine
stand(2014, EAST - 0.5, 4.0, -90)                     # and a counter beside it
stand(2109, 3.2, 3.75)                                # round table beside the way from the dining room to the back hall
stand(2120, 3.2, 2.75, -90)
stand(2120, 4.2, 3.75, 0)
stand(2822, 3.15, 3.8, 0, FLOOR + 0.8)                 # a plate

# back hall
stand(2331, 1.75, 8.85, 0)                            # stool for putting on boots

# bathroom
stand(2526, DEN - 0.52, 10.55, -90)                    # bath tub
stand(2738, -0.15, NORTH - 0.47)                      # toilet
stand(2739, -0.70, BATH + 0.36, 180)                  # basin under the mirror cabinet
stand(2817, 0.4, 10.6, 90, FLOOR - 0.008)

# den, where CJ saves
stand(2117, 4.75, REAR + 0.65)                        # desk with books
stand(1806, 4.75, REAR + 1.45, 180)                   # its chair, with the front at its +y
stand(2196, 5.4, REAR + 0.6, 180, FLOOR + 0.8)        # lamp on the desk
stand(1742, 4.7, 11.78)
stand(1711, 2.95, 10.7, 90)                           # armchair

# the glass is drawn last
glass = p.make([panes.part()], (0, 0, 0), panes.collision(), name='ar_dill_glass')
glass.flags = 0x4
for q in glass.parts:
    q.day[:], q.night[:] = (200, 200, 200, 255), (105, 100, 90, 255)

# lamps: copies of the hanging lamp of the game, so that their glow does not shine through the roof
lamp = stand(2074, 0, 0, 0, 0)
p.room.remove(lamp)
for q in lamp.parts:
    q.extension = dff.hide_glow_behind_walls(q)
LAMPS = ((-5.6, -1.0), (0.35, -1.55), (4.2, -2.6), (4.8, 0.4), (2.2, 4.4), (0.2, 8.1), (0.2, 10.7), (4.2, 9.5))
for i, (x, y) in enumerate(LAMPS):
    t = scene.Thing(lamp.name, lamp.archive, p.world((x, y, CEILING - 0.245))[0], building.rows, lamp.parts, copy.copy(lamp.collision), lamp.number)
    p.model(t, 'ar_dill_lamp%d' % i)
    t.archive = lamp.archive
    p.room.append(t)

# Large furniture of the game is only drawn from 30 to 50 m, and people would see it appear behind the windows. Our copies are
# drawn from 100 m. Two places of the same furniture share one copy.
far = {}
for i, t in enumerate(list(p.room)):
    size = np.ptp(np.vstack([t.world(q.v) for q in t.parts]), axis=0).max()
    if t not in p.new and t not in p.doors and size > 2 and assets.models()[t.number][2] < 60:
        archive = t.archive
        t.collision = copy.copy(t.collision)
        p.model(t, 'ar_dill_far%d' % len(far))
        far[t.number] = t
        t.archive = archive

# ---- the building: its doorways and windows, the painted door and windows, and the space inside
SILL = FLOOR - 0.04
INSIDE = [((WEST - 0.01, FRONT - 0.01, FLOOR - 0.12), (LIVING + 0.1, FRONT_NORTH + 0.01, CEILING + 0.02)),
          ((LIVING + 0.05, FRONT - 0.01, FLOOR - 0.12), (EAST + 0.01, KITCHEN + 0.1, CEILING + 0.02)),
          ((REAR_WEST - 0.01, KITCHEN, FLOOR - 0.12), (EAST + 0.01, NORTH + 0.01, CEILING + 0.02))]
STREET = ((FRONT_DOOR[0], -4.84, SILL), (FRONT_DOOR[1], FRONT + 0.06, FRONT_TOP))
DECK = ((-1.83, BACK_DOOR[0], SILL), (REAR_WEST + 0.06, BACK_DOOR[1], BACK_TOP))
HOLES = []
for name, axis, outer, inner, (s, e), *_ in WINDOWS:
    low, high = sorted((inner - 0.02 if outer > inner else inner + 0.02, outer + (0.05 if outer > inner else -0.05)))
    HOLES.append(((low, s, WIN_LOW), (high, e, WIN_HIGH)) if axis == 0 else ((s, low, WIN_LOW), (e, high, WIN_HIGH)))


def painted(q, i):
    """The painted windows, the painted back door and the dark space behind the front door. The garage keeps its own."""
    name = q.texture(i)
    if name in ('black_128', 'sw_wind10'):
        return True
    return name == 'sw_door13' and building.local(building.world(q.v[q.t[i]]))[:, 0].min() > -3


parts = []
for q in building.parts:
    q = q.keep([i for i in range(len(q.t)) if not painted(q, i)])
    for low, high in INSIDE + HOLES + [STREET, DECK]:
        q = cut.part(q, low, high)
    parts.append(q)
extra = Mesh()
# The painted back door was wider and lower than the real one: boards close the two strips beside it.
for y0, y1 in ((7.92, BACK_DOOR[0]), (BACK_DOOR[1], 8.98)):
    extra.box((-1.81, y0, 0.66), (-1.74, y1, BACK_TOP), 'des_ghotwood1', faces='xyY', shade=1.3)
parts.append(extra.part())
parts.append(cut.frame((FRONT_DOOR[0], -4.83, SILL), (FRONT_DOOR[1], FRONT, FRONT_TOP), 1, 'des_ghotwood1'))
parts.append(cut.frame((-1.80, BACK_DOOR[0], SILL), (REAR_WEST, BACK_DOOR[1], BACK_TOP), 0, 'des_ghotwood1'))
solid = building.collision
for low, high in INSIDE + HOLES + [((FRONT_DOOR[0] - 0.08, -4.84, SILL), (FRONT_DOOR[1] + 0.08, FRONT + 0.06, FRONT_TOP)),
                                   ((-1.86, BACK_DOOR[0] - 0.08, SILL), (REAR_WEST + 0.06, BACK_DOOR[1] + 0.08, BACK_TOP))]:
    solid = cut.collision(solid, low, high)
p.change_building(parts, solid)

# ---- Open San Andreas: the teleport goes, the save point, the wardrobe and the locks come
p.remove_door('SVCUNT', 795.25, -506.70)
ANGLE = math.degrees(math.atan2(building.rows[0, 1], building.rows[0, 0]))
xyz = lambda q: '%.3f,%.3f,%.3f' % tuple(q)
at = lambda x, y, z: xyz(p.world((x, y, z))[0])


def upright_box(x0, y0, x1, y1, z0, z1):
    """A box with straight sides around the middle of this rectangle of the building. The house is not turned."""
    c = p.world(((x0 + x1) / 2, (y0 + y1) / 2, 0))[0]
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (c[0] - (x1 - x0) / 2, c[1] - (y1 - y0) / 2, building.position[2] + z0,
                                               c[0] + (x1 - x0) / 2, c[1] + (y1 - y0) / 2, building.position[2] + z1)


# The changing scene of the game has the arrangement of CJ's house, around the hinge of its door. CJ stands 0.8 m east of the
# hinge and walks west behind the door, into the corner with the clothes. The camera looks from the east.
HINGE = (CHANGE + 0.05, -0.20, FLOOR + 1.177)
CAMERA = (HINGE[0] + 2.30, HINGE[1] + 0.09, HINGE[2] - 0.084)
# It covers the whole closet, so that it holds 1 m around the spot where the scene starts, and reaches into no other room.
WARDROBE = (DINING + 0.12, CLOSET + 0.15, EAST - 0.07, KITCHEN - 0.07)
# The save point of the room SVCUNT is slot 5 of the save script, the same for every house with that room.
SAVE_PICKUP, SAVE_POINT = (4.7, 10.55, FLOOR + 0.9), (3.6, 8.1, FLOOR + 0.02)
# The faces of the den walls that CJ can stand before from elsewhere: the yard to the east and north, the back hall and the kitchen.
east, north = EAST + 0.12, NORTH + 0.12
den_walls = [((east, REAR), (east, north)), ((DEN, north), (east, north)), ((DEN, REAR), (DEN, north)), ((DEN, REAR), (east, REAR))]
door_corners = [(v.min(0), v.max(0)) for v in (np.vstack([building.local(t.world(q.v)) for q in t.parts]) for t in p.doors + [front_door])]
saving.check(SAVE_PICKUP, SAVE_POINT, den_walls, door_corners)
away = p.world(SAVE_POINT)[0] - p.world(SAVE_PICKUP)[0]
HEADING = math.degrees(math.atan2(-away[0], away[1])) % 360  # CJ looks away from the icon
DOOR_LINES = ['Door%d=%d, %s' % (n + 1, t.number, xyz(t.position)) for n, t in enumerate((front_door, back_door))]
INDOOR = '''[Indoor.HouseDillimore%s]
Box=%s
Rotation=%.2f
Name=SVCUNT
Audio=svcunt
Sky=12
Windows=1
'''
boxes = [upright_box(x0, y0, x1, y1, FLOOR - 0.3, CEILING + 0.1) for x0, y0, x1, y1 in
         ((WEST, FRONT, EAST, KITCHEN), (REAR_WEST, KITCHEN, EAST, NORTH))]
p.ini = INDOOR % ('', boxes[0], ANGLE % 180) + '\n' + INDOOR % ('Wing', boxes[1], ANGLE % 180) + '''
[Zone.HouseDillimoreWardrobe]
Interior=CHANGER
Area=14
Shop=
Box=%(wardrobe)s
Rotation=%(rotation).3f
Anchor=257.403,-39.117,1002.212, %(hinge)s
Sub1Box=256.2,-42.3, 257.2,-41.2
Sub1Anchor=256.4005,-42.1216,1002.128, %(camera)s
Virtual=WARROBE
Aware=INTMAN
SceneObject=2877
SceneHide1=15399, %(hinge)s

[SavePoint.HouseDillimore]
Slot=5
Pickup=%(pickup)s
Point=%(point)s,%(heading).1f
Vanilla=2342.873,-1063.939,1048.523,2339.254,-1063.86,1048.023,90.773
Radius=60

; shut until the house is bought (property 25: $Property_Bought_Flags[25] = 1)
[LockedDoors.HouseDillimore]
Bit=3012,0
%(doors)s

[SwingDoors.HouseDillimore]
%(swing)s
''' % {'wardrobe': upright_box(*WARDROBE, FLOOR - 0.3, CEILING), 'rotation': (ANGLE + 90) % 360, 'hinge': at(*HINGE),
       'camera': at(*CAMERA), 'pickup': at(*SAVE_PICKUP), 'point': at(*SAVE_POINT), 'heading': HEADING,
       'doors': '\n'.join(DOOR_LINES), 'swing': '\n'.join(line + ', -88,88' for line in DOOR_LINES)}

# A real mirror over the basin, just in front of its plain pane.
p.mirror('HouseDillimore', [p.world((x, BATH + 0.14, z))[0] for x, z in ((-0.45, FLOOR + 1.28), (-0.95, FLOOR + 1.28),
                                                                       (-0.95, FLOOR + 1.82), (-0.45, FLOOR + 1.82))], deep=2.6)

# ---- what must work
p.street = p.world((-3.0, -7.0, 0.9))[0]  # on the porch: the checks only look 4 m around the room
p.opening((FRONT_DOOR[0], -4.83, SILL), (FRONT_DOOR[1], FRONT, FRONT_TOP))
p.opening((-1.80, BACK_DOOR[0], SILL), (REAR_WEST, BACK_DOOR[1], BACK_TOP), 0)
for (name, axis, outer, inner, *_), (low, high) in zip(WINDOWS, HOLES):
    low, high = list(low), list(high)
    low[axis], high[axis] = sorted((inner, outer))
    p.opening(tuple(low), tuple(high), axis)
spot = lambda x, y: p.world((x, y, FLOOR + 0.2))[0]
p.goals = {'inside the front door': spot(-3.0, -3.6), 'living room': spot(-7.2, 0.9), 'dining room': spot(1.0, 0.8),
           'bedroom': spot(5.6, -2.0), 'closet': spot(4.4, 0.3), 'changing corner': spot(2.8, 0.4), 'kitchen': spot(3.0, 5.0),
           'back hall': spot(0.2, 8.0), 'bathroom': spot(0.2, 10.4), 'den': spot(4.8, 9.6), 'save point': spot(*SAVE_POINT[:2]),
           'save icon': spot(*SAVE_PICKUP[:2]), 'deck behind the back door': p.world((-2.9, 8.5, 0.9))[0]}
eye = lambda x, y: p.world((x, y, FLOOR + 1.65))[0]
EYES = [eye(*q) for q in ((-3.0, -3.4), (-7.0, -0.8), (0.3, -3.2), (3.5, -4.0), (5.2, 0.4), (1.5, 4.0), (0.0, 8.0), (-0.4, 10.5),
                          (4.5, 9.5), (-0.5, 8.4))]
DOORS = ()


def shot(eye_at, target, fov=85, size=(800, 500), cut_at=None):
    return scene.picture(p.things(), p.world(eye_at)[0], p.world(target)[0], size, fov, cut=None if cut_at is None else building.position[2] + cut_at)


def sheet(shots, size=(800, 500)):
    image = Image.new('RGB', (2 * size[0], (len(shots) + 1) // 2 * size[1]))
    for i, s in enumerate(shots):
        image.paste(shot(s[0], s[1], s[2] if len(s) > 2 else 85, size, *s[3:]), (size[0] * (i % 2), size[1] * (i // 2)))
    return image


VIEWS = (((-3.2, -12.5, 2.6), (-2.6, -4, 1.9), 80), ((-12, 9, 4.5), (-1.8, 8, 1.6), 70),
         ((-2.2, -3.9, 2.3), (-7.5, 0.8, 1.4)), ((-7.6, -3.6, 2.3), (-2.8, 0.2, 1.3)),
         ((-1.3, 1.6, 2.3), (1.6, -3.5, 1.4)), ((5.8, -1.2, 2.4), (3.0, -3.8, 1.2)),
         ((2.8, -1.3, 2.4), (5.6, -3.2, 1.3)), ((5.9, -0.5, 2.3), (2.9, 1.2, 1.5)),
         ((-1.2, 2.6, 2.4), (3.5, 6.2, 1.2)), ((5.6, 2.6, 2.4), (-1.0, 5.4, 1.3)),
         ((1.6, 7.3, 2.3), (-1.7, 8.8, 1.5)), ((-1.3, 9.6, 2.4), (1.2, 11.6, 1.0)),
         ((2.6, 7.4, 2.4), (5.4, 11.2, 1.2)), ((5.8, 11.6, 2.4), (3.0, 7.6, 1.2)),
         ((-1.0, 2.0, 24.0), (-1.0, 2.2, 0.0), 58, CEILING - 0.1), ((-18, -18, 12), (-3, 1, 2), 55))

if __name__ == '__main__':
    # With the argument "views" we only draw the sheet of views, so that each run stays short.
    if 'views' in sys.argv:
        sheet(VIEWS).save(os.path.join(p.save(), 'views.png'))
    elif 'progress' in sys.argv:
        shot((-11.5, 3.6, 30), (-0.5, 3.6, 0), 56, (1600, 900), CEILING - 0.1).save(os.path.join(p.save(), 'progress.png'))
    else:
        problems = p.check(EYES, DOORS)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
        print(p.ini)
