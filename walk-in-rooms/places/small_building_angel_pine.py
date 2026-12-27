"""The small building next to the Ammu-Nation of Angel Pine, which never had a room: a laundry with coin washers and dryers
and a counter where one person presses shirts and wraps parcels. Its customers are loggers, hikers and campers.

Every number here is in metres in the frame of the building: x to the right seen from the street, y away from the street."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import music
import pictures
import cut
import dff
import txd
from place import Place
import flat
import sets

p = Place('SmallBuildingAngelPine', 'cuntw_weebuild', (-2111, -2481), 12240)

F, H = 0.08, 2.95                                  # floor and ceiling of the room
X0, X1, Y0, Y1 = -5.33, 5.37, -4.96, 5.36          # inner faces of its walls
OUT_FRONT, OUT_WEST, ALCOVE = -5.49, -5.481, -5.10   # outer walls of the building, and the painted door in its recess
TOP = 2.22                                          # top of the openings in the room, just over the slab of the building
# Two glass doors of 0.95 x 2.10 m side by side, the size of the painted double door. The opening is 3 cm inside them.
DOOR = (0.59, 2.43, 0.075, 2.135)                  # x from, x to, z from, z to
FRONT_WINDOWS = ((-4.47, -0.59, 0.79, TOP), (3.24, 4.8, 0.79, TOP))
WEST_WINDOW = (-1.03, 1.05, 1.07, 1.89)            # y from, y to, z from, z to

# ---------------------------------------------------------------------------------------------------------------- textures
for name, archive in (('ws_stationfloor', 'dr_gsnew'), ('washapartwall1_256', 'dr_gsnew'), ('mp_diner_woodwall', 'dr_gsnew'),
                      ('mp_gs_kitchwall', 'dr_gsnew'), ('concpanel_la', 'dr_gsnew'), ('concretenewb256', 'dr_gsnew'),
                      ('la_kitch3', 'lasmall1int2'), ('washmchne_1', 'lasmall1int2'), ('lightbulb', 'lasmall1int2'),
                      ('metalic_64', 'sweetsmain'), ('cj_painting1', 'sweetsmain'), ('mp_motel_carpet1', 'dr_gsnew'),
                      ('mp_cloth_subwall', 'dr_gsnew'), ('cj_slatedwood', 'dr_gsnew')):
    p.texture(name, like=(archive, name))


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def paper(name, size, ground, lines, border=None):
    """A sign or poster. lines: (text, y as a share of the height, letter size, colour, font). Worn like the signs of the game."""
    w, h = size
    image = Image.new('RGB', size, ground)
    d = ImageDraw.Draw(image)
    if border:
        d.rectangle((3, 3, w - 4, h - 4), outline=border, width=max(2, w // 80))
    for text, y, letters, colour, face in lines:
        f = font(letters, face)
        while d.textlength(text, font=f) > w * .88 and f.size > 6:
            f = font(f.size - 1, face)
        left, top, right, bottom = d.textbbox((w / 2, y * h), text, font=f, anchor='mm')
        assert .05 * w <= left and right <= .95 * w and .05 * h <= top and bottom <= .95 * h, (name, text, 'leaves its sign')
        d.text((w / 2, y * h), text, font=f, fill=colour, anchor='mm')
    noise = np.random.default_rng(len(name)).normal(0, 7, (h, w, 1))
    a = np.asarray(image, float) + noise
    shade = 1 - 0.14 * np.linspace(0, 1, h)[:, None, None] ** 2
    p.texture(name, Image.fromarray(np.clip(a * shade, 0, 255).astype(np.uint8)))


RED, INK, BLUE, CREAM = (165, 30, 25), (35, 30, 30), (30, 55, 120), (232, 222, 190)
paper('ar_prices', (512, 256), CREAM, [
    ('ANGEL PINE LAUNDRY', .13, 44, RED, 'impact'), ('WASH ............ 75¢', .30, 28, INK, 'arialbd'),
    ('DRY, 10 MINUTES ..... 25¢', .43, 28, INK, 'arialbd'), ('SERVICE WASH ........ $4', .56, 28, INK, 'arialbd'),
    ('SHIRT, PRESSED ...... $1', .69, 28, INK, 'arialbd'), ('OPEN 7 AM TO 9 PM', .84, 22, BLUE, 'arialbd')], RED)
paper('ar_drop', (512, 64), (40, 62, 100), [('DROP-OFF  &  PICK-UP', .52, 44, (240, 232, 200), 'impact')], (240, 232, 200))
paper('ar_rules', (256, 256), (236, 232, 218), [
    ('PLEASE DO NOT WASH', .12, 24, RED, 'impact'), ('ENGINE PARTS', .32, 26, INK, 'arialbd'), ('SADDLE BLANKETS', .46, 26, INK, 'arialbd'),
    ('DYED JEANS', .60, 26, INK, 'arialbd'), ('PET BEDDING', .74, 26, INK, 'arialbd'), ('- The Management', .87, 20, BLUE, 'comic')], INK)
paper('ar_left', (512, 128), (228, 196, 40), [('NOT RESPONSIBLE FOR ITEMS LEFT OVERNIGHT', .33, 34, INK, 'impact'),
                                              ('PLEASE COLLECT THE SAME DAY', .72, 34, INK, 'impact')], INK)
paper('ar_soap', (128, 128), (215, 80, 35), [('SUDS', .36, 46, (255, 245, 200), 'impact'), ('MOUNTAIN', .68, 20, (255, 255, 255), 'arialbd'),
                                             ('FRESH', .83, 20, (255, 255, 255), 'arialbd')], (255, 225, 90))
paper('ar_sock', (128, 128), (235, 235, 225), [('FOUND', .18, 32, RED, 'impact'), ('A KEY RING', .45, 20, INK, 'arialbd'),
                                               ('ASK AT', .68, 17, INK, 'arialbd'), ('THE COUNTER', .84, 15, INK, 'arialbd')])
paper('ar_race', (128, 128), (120, 170, 205), [('MOUNT CHILIAD', .14, 18, INK, 'impact'), ('CHALLENGE', .31, 24, RED, 'impact'),
                                               ('BIKE RACE', .50, 18, INK, 'arialbd'), ('START: THE SUMMIT', .72, 12, INK, 'arialbd'),
                                               ('AUGUST 8, NOON', .86, 12, INK, 'arialbd')])
paper('ar_room', (128, 128), (238, 225, 150), [('ROOM', .22, 30, INK, 'impact'), ('FOR RENT', .45, 24, INK, 'impact'),
                                               ('NEAR THE SAWMILL', .70, 13, INK, 'arialbd'), ('ASK AT COUNTER', .86, 12, INK, 'arialbd')])
paper('ar_squatch', (128, 128), (220, 220, 215), [('HAVE YOU SEEN', .13, 16, INK, 'arialbd'), ('BIGFOOT?', .34, 30, RED, 'impact'),
                                                  ('HE HAS MY', .60, 16, INK, 'arialbd'), ('LAWN CHAIR', .76, 18, INK, 'arialbd')])
paper('ar_krose', (256, 64), (120, 40, 30), [('THIS RADIO PLAYS K-ROSE', .35, 20, CREAM, 'impact'), ('PLEASE DO NOT RETUNE', .73, 16, CREAM, 'arialbd')])
paper('ar_coin', (128, 64), (190, 190, 185), [('75¢', .35, 30, INK, 'impact'), ('QUARTERS ONLY', .75, 14, INK, 'arialbd')], INK)
paper('ar_dime', (128, 64), (190, 190, 185), [('25¢', .35, 30, INK, 'impact'), ('10 MINUTES', .75, 14, INK, 'arialbd')], INK)
for n in range(1, 8):
    paper('ar_no%d' % n, (32, 32), (225, 222, 205), [(str(n), .5, 26, INK, 'arialbd')])

# Flannel: the only cloth that the loggers own.
x, y = np.meshgrid(np.arange(64), np.arange(64))
band = lambda t: ((t // 8) % 2) * 1.0 + ((t % 32) == 3) * 1.4
weave = (band(x) + band(y))[..., None]
p.texture('ar_flannel', Image.fromarray(np.clip(np.array((215, 215, 215)) - weave * 52, 0, 255).astype(np.uint8)), plain=True)

def cloth(name, seed, pattern=None):
    """Washing that is not folded: a pale cloth with creases, a seam with stitches and buttons, to be tinted."""
    rng = np.random.default_rng(seed)
    image = Image.new('L', (128, 128), 205)
    d = ImageDraw.Draw(image)
    if pattern:
        pattern(d)
    for _ in range(16):
        x, y = rng.integers(0, 128, 2)
        u, v = rng.integers(-40, 41, 2)
        d.line((x, y, x + u, y + v), fill=int(rng.integers(120, 160)), width=int(rng.integers(3, 7)))
        d.line((x + 4, y + 4, x + u + 4, y + v + 4), fill=240, width=2)
    for y in range(4, 128, 9):
        d.line((58, y, 58, y + 4), fill=110, width=2)
        d.line((74, y, 74, y + 4), fill=110, width=2)
    for y in range(16, 128, 32):
        d.ellipse((62, y, 70, y + 8), fill=245, outline=90)
    p.texture(name, image.convert('RGB'), plain=True)


cloth('ar_shirt', 3)
cloth('ar_stripes', 4, lambda d: [d.rectangle((x, 0, x + 6, 127), fill=150) for x in range(0, 128, 18)])
cloth('ar_dots', 5, lambda d: [d.ellipse((x, y, x + 8, y + 8), fill=250) for x in range(2, 128, 22) for y in range(2, 128, 22)])
CLOTHS = ('ar_shirt', 'ar_stripes', 'ar_flannel', 'ar_dots')

# Brown paper for the parcels, with its creases.
rng = np.random.default_rng(9)
image = Image.new('RGB', (128, 128), (232, 226, 214))
d = ImageDraw.Draw(image)
for _ in range(22):
    x, y = rng.integers(0, 128, 2)
    u, v = rng.integers(-34, 35, 2)
    d.line((x, y, x + u, y + v), fill=(190, 182, 168), width=2)
    d.line((x + 2, y + 2, x + u + 2, y + v + 2), fill=(250, 246, 238), width=1)
p.texture('ar_kraft', Image.fromarray(np.clip(np.asarray(image) + rng.normal(0, 6, (128, 128, 1)), 0, 255).astype(np.uint8)), plain=True)

# A calendar of 1992 with a picture of Mount Chiliad, and the clock over the counter.
image = Image.new('RGB', (256, 512), (235, 230, 215))
d = ImageDraw.Draw(image)
# The photo takes long to render, so it is kept beside the models.
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'SmallBuildingAngelPine', 'chiliad.png')
if not os.path.exists(CACHE):
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    pictures.photo((-2040, -2250, 60), (-2300, -1650, 330), (472, 360), radius=900, fov=62, lod=True).save(CACHE)
mountain = Image.open(CACHE)
image.paste(mountain.crop((40, 0, 413, 360)).resize((232, 224), Image.LANCZOS), (12, 12))
d.text((128, 268), 'JUNE 1992', font=font(34), fill=RED, anchor='mm')
for i in range(30):
    d.text((28 + 34 * ((i + 1) % 7), 312 + 34 * ((i + 1) // 7)), str(i + 1), font=font(20), fill=INK, anchor='mm')
d.text((128, 484), 'PANOPTICON TIMBER CO.', font=font(17), fill=BLUE, anchor='mm')
p.texture('ar_calendar', image)
image = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
d = ImageDraw.Draw(image)
d.ellipse((2, 2, 125, 125), fill=(240, 236, 222, 255), outline=(40, 40, 40, 255), width=7)
for i in range(12):
    a = math.radians(30 * i)
    d.line((64 + 46 * math.sin(a), 64 - 46 * math.cos(a), 64 + 54 * math.sin(a), 64 - 54 * math.cos(a)), fill=(30, 30, 30, 255), width=4)
d.line((64, 64, 38, 50), fill=(20, 20, 20, 255), width=7)
d.line((64, 64, 82, 26), fill=(20, 20, 20, 255), width=4)
p.texture('ar_clock', image)


# ---------------------------------------------------------------------------------------------------------------- shapes
class Model:
    """Faces and collision of one model of ours, around its own origin."""

    def __init__(self, floor=F, corners=False):
        self.faces, self.floor, self.corners = [], floor, corners
        self.solid = col.Collision('new', 0)

    def shade(self, point, normal):
        """Light painted on the points: from above, darker near the floor and in the corners of the room."""
        light = 1.0 if normal[2] > 0.7 else 0.62 if normal[2] < -0.7 else 0.84 + 0.07 * abs(normal[1])
        light *= 1 - 0.22 * math.exp(-max(point[2] - self.floor, 0) / 0.3) * (normal[2] < 0.7)
        if self.corners:
            x, y, z = point
            near = [d for d, along in ((x - X0, 0), (X1 - x, 0), (y - Y0, 1), (Y1 - y, 1), (H - z, 2)) if abs(normal[along]) < 0.5]
            for d in near:
                light *= 1 - 0.16 * math.exp(-max(d, 0) / 0.35)
        return light

    def quad(self, points, texture, uv=((0, 1), (1, 1), (1, 0), (0, 0)), tint=(255, 255, 255), glow=False, solid=False):
        """points: bottom left, bottom right, top right, top left as someone sees them who looks at the face."""
        v = np.array(points, float)
        normal = np.cross(v[1] - v[0], v[2] - v[0])
        if np.linalg.norm(normal) < 1e-9:
            return
        normal /= np.linalg.norm(normal)
        self.faces.append((v, np.array(uv, float), texture, tuple(tint), normal, glow))
        if solid:
            self.solid.add_faces(v, [[0, 1, 2], [0, 2, 3]], 0)

    def plane(self, origin, right, up, width, height, texture, size=(1, 1), holes=(), cell=0.55, tint=(255, 255, 255), solid=False, fit=False):
        """A flat rectangle in cells, so that the light can change along it. size: metres that the texture covers.
        holes: (from, to, from, to) along right and up."""
        origin, right, up = (np.array(a, float) for a in (origin, right, up))

        def cuts(length, extra):
            values = {0.0, round(length, 4)} | {round(v, 4) for v in extra if 0 < v < length}
            values |= {v for v in np.arange(cell, length, cell) if all(abs(v - o) > 0.08 for o in values)}
            return sorted(values)
        along = cuts(width, [v for h in holes for v in h[:2]])
        high = cuts(height, [v for h in holes for v in h[2:]])
        for a, b in zip(along, along[1:]):
            for c, d in zip(high, high[1:]):
                if any(h[0] < (a + b) / 2 < h[1] and h[2] < (c + d) / 2 < h[3] for h in holes):
                    continue
                corners = ((a, c), (b, c), (b, d), (a, d))
                if fit:
                    uv = [(s / width, 1 - t / height) for s, t in corners]
                else:
                    uv = [(s / size[0], -t / size[1]) for s, t in corners]
                self.quad([origin + right * s + up * t for s, t in corners], texture, uv, tint, solid=solid)

    def box(self, low, high, texture, tint=(255, 255, 255), size=0.8, solid=False, skip='', faces={}):
        """A box. faces: other textures for some sides, by the letters x X y Y z Z (small: the low side), stretched over the side."""
        (a, b, c), (d, e, f) = low, high
        sides = {'y': ((a, b, c), (d, b, c), (d, b, f), (a, b, f)), 'Y': ((d, e, c), (a, e, c), (a, e, f), (d, e, f)),
                 'x': ((a, e, c), (a, b, c), (a, b, f), (a, e, f)), 'X': ((d, b, c), (d, e, c), (d, e, f), (d, b, f)),
                 'Z': ((a, b, f), (d, b, f), (d, e, f), (a, e, f)), 'z': ((a, e, c), (d, e, c), (d, b, c), (a, b, c))}
        for side, q in sides.items():
            if side in skip:
                continue
            if side == 'z' and texture in (WOOD, 'la_kitch3'):
                # The underside of wooden tops, shelves and beams is not varnished.
                self.quad(q, 'cj_slatedwood', tint=(215, 190, 165))
                continue
            if side in faces:
                self.quad(q, faces[side], tint=(255, 255, 255))
            else:
                w, h = np.linalg.norm(np.subtract(q[1], q[0])) / size, np.linalg.norm(np.subtract(q[2], q[1])) / size
                self.quad(q, texture, ((0, h), (w, h), (w, 0), (0, 0)), tint)
        if solid:
            self.solid.boxes.append((a, b, c, d, e, f, 0, 0, 187, 0))

    def rod(self, start, end, radius, texture, tint=(255, 255, 255), sides=8, caps=True):
        start, end = np.array(start, float), np.array(end, float)
        axis = (end - start) / np.linalg.norm(end - start)
        u = np.cross(axis, (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0))
        u /= np.linalg.norm(u)
        w = np.cross(axis, u)
        ring = [(u * math.cos(t) + w * math.sin(t)) * radius for t in np.linspace(0, 2 * math.pi, sides + 1)]
        for i in range(sides):
            self.quad([start + ring[i], start + ring[i + 1], end + ring[i + 1], end + ring[i]], texture, tint=tint)
        if caps:
            for centre, order in ((end, ring), (start, ring[::-1])):
                for i in range(sides):
                    self.quad([centre, centre + order[i], centre + order[i + 1], centre], texture, tint=tint)

    def heap(self, centre, radius, height, tint, seed):
        """Crumpled cloth."""
        texture = CLOTHS[seed % len(CLOTHS)]
        rng = np.random.default_rng(seed)
        c = np.array(centre, float)
        angles = np.linspace(0, 2 * math.pi, 8)[:-1]
        low = [c + (math.cos(a) * radius, math.sin(a) * radius, 0) for a in angles]
        mid = [c + (math.cos(a) * radius * .7, math.sin(a) * radius * .7, height * rng.uniform(.4, .9)) for a in angles]
        top = c + (rng.uniform(-.03, .03), rng.uniform(-.03, .03), height)
        for i in range(7):
            j = (i + 1) % 7
            self.quad([low[i], low[j], mid[j], mid[i]], texture, tint=tint)
            self.quad([mid[i], mid[j], top, top], texture, tint=tint)

    def parts(self):
        v, uv, t, mat, normal, day, night, materials, index = [], [], [], [], [], [], [], [], {}
        for points, coords, texture, tint, n, glow in self.faces:
            key = (texture, tint)
            if key not in index:
                index[key] = len(materials)
                materials.append(dff.material(texture, tint + (255,)))
            base = len(v)
            for q, c in zip(points, coords):
                light = 1.0 if glow else self.shade(q, n)
                v.append(q)
                uv.append(c)
                normal.append(n)
                day.append([min(255, int((255 if glow else 172) * light))] * 3 + [255])
                night.append([min(255, int(k * light)) for k in ((250, 245, 225) if glow else (148, 134, 110))] + [255])
            for tri in ((0, 1, 2), (0, 2, 3)):
                a, b, c = points[list(tri)]
                if np.linalg.norm(np.cross(b - a, c - a)) > 1e-7:
                    t.append([base + i for i in tri])
                    mat.append(index[key])
        return [dff.Part(np.array(v), t, mat, materials, np.array(uv), np.array(normal), np.array(day, np.uint8), np.array(night, np.uint8), 'ours')]


def make(model, at=(0, 0, 0), turn=0):
    """Put a model in the room at a point, turned counter-clockwise."""
    a = math.radians(turn)
    rows = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]]) @ p.building.rows
    return p.make(model.parts(), at, model.solid, rows)


def add(number, position, turn=0):
    thing = p.add(number, position)
    if turn:
        a = math.radians(turn)
        thing.rows = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]]) @ thing.rows
    return thing


WHITE, PLASTER, WOOD, DARK, STEEL = 'washapartwall1_256', 'washapartwall1_256', 'mp_diner_woodwall', 'washapartwall1_256', 'metalic_64'
PAINT, TRIM, BLACK, CHROME = (226, 216, 188), (112, 80, 52), (42, 42, 44), (215, 218, 222)

# ---------------------------------------------------------------------------------------------------------------- the room
s = Model(corners=True)
# Floor, with a concrete step in the doorway.
for x, w, y, d in ((X0, X1 - X0, Y0, Y1 - Y0),):
    s.plane((x, y, F), (1, 0, 0), (0, 1, 0), w, d, 'ws_stationfloor', (1.6, 1.6), solid=True)
s.plane((DOOR[0], OUT_FRONT, DOOR[2]), (1, 0, 0), (0, 1, 0), DOOR[1] - DOOR[0], Y0 - OUT_FRONT, 'concretenewb256', (1.5, 1.5), solid=True)
s.plane((X0, Y1, H), (1, 0, 0), (0, -1, 0), X1 - X0, Y1 - Y0, 'concpanel_la', (1.4, 1.4), tint=(228, 222, 205), solid=True)

# Walls: origin, the direction to the right for someone who looks at it, width, holes and the height of the lower covering.
front_holes = [(X1 - b, X1 - a, c - F, d - F) for a, b, c, d in FRONT_WINDOWS] + [(X1 - DOOR[1], X1 - DOOR[0], -1, DOOR[3] - F)]
west_holes = [(WEST_WINDOW[0] - Y0, WEST_WINDOW[1] - Y0, WEST_WINDOW[2] - F, WEST_WINDOW[3] - F)]
for origin, right, width, holes, lower, size, height, lower_tint in (
        ((X1, Y0), (-1, 0, 0), X1 - X0, front_holes, WOOD, (1.3, 1.3), 1.05, (235, 225, 210)),
        ((X0, Y1), (1, 0, 0), X1 - X0, [], WOOD, (1.3, 1.3), 1.05, (235, 225, 210)),
        ((X0, Y0), (0, 1, 0), Y1 - Y0, west_holes, WOOD, (1.3, 1.3), 1.05, (235, 225, 210)),
        ((X1, Y1), (0, -1, 0), Y1 - Y0, [], 'mp_gs_kitchwall', (0.9, 0.9), 1.6, (225, 230, 222))):
    low = [(a, b, c, min(d, height)) for a, b, c, d in holes if c < height]
    high = [(a, b, max(c - height, 0), d - height) for a, b, c, d in holes if d > height]
    s.plane((*origin, F), right, (0, 0, 1), width, height, lower, size, low, tint=lower_tint, solid=not holes)
    s.plane((*origin, F + height), right, (0, 0, 1), width, H - F - height, PLASTER, (2.2, 2.2), high, tint=PAINT, solid=not holes)
# Walls with holes get their collision in whole pieces.
for low, high in (((X0, Y0 - .04), (-4.47, Y0)), ((-0.59, Y0 - .04), (DOOR[0], Y0)), ((DOOR[1], Y0 - .04), (3.24, Y0)), ((4.8, Y0 - .04), (X1, Y0))):
    s.solid.boxes.append((*low, F - .05, *high, H, 0, 0, 187, 0))
for a, b, c, d in FRONT_WINDOWS:
    s.solid.boxes += [(a, Y0 - .04, F - .05, b, Y0, c, 0, 0, 187, 0), (a, Y0 - .04, d, b, Y0, H, 0, 0, 187, 0)]
s.solid.boxes.append((DOOR[0], Y0 - .04, DOOR[3], DOOR[1], Y0, H, 0, 0, 187, 0))
for y0, y1, z0, z1 in ((Y0, WEST_WINDOW[0], F, H), (WEST_WINDOW[1], Y1, F, H), (WEST_WINDOW[0], WEST_WINDOW[1], F, WEST_WINDOW[2]),
                       (WEST_WINDOW[0], WEST_WINDOW[1], WEST_WINDOW[3], H)):
    s.solid.boxes.append((X0 - .04, y0, z0, X0, y1, z1, 0, 0, 187, 0))


def reveal(a, b, c, d, out, inner, axis, sill=WOOD, side=PLASTER):
    """The four faces inside an opening. a..b along the wall, c..d in height, from the outer face to the inner face."""
    point = (lambda s_, depth, z: (s_, depth, z)) if axis == 1 else (lambda s_, depth, z: (depth, s_, z))
    near, far = (out, inner) if axis == 1 else (inner, out)
    for q, texture, tint in (
            ([point(a, near, c), point(a, far, c), point(a, far, d), point(a, near, d)], side, PAINT),
            ([point(b, far, c), point(b, near, c), point(b, near, d), point(b, far, d)], side, PAINT),
            ([point(a, far, d), point(b, far, d), point(b, near, d), point(a, near, d)], sill, (200, 185, 165)),
            ([point(a, near, c), point(b, near, c), point(b, far, c), point(a, far, c)], sill, (235, 225, 210))):
        v = np.array(q, float)
        middle = np.array(point((a + b) / 2, (out + inner) / 2, (c + d) / 2))
        if np.cross(v[1] - v[0], v[2] - v[0]) @ (middle - v.mean(0)) < 0:
            v = v[::-1]
        if c < F + .1 and q[0][2] == c and q[2][2] == c:
            continue  # the floor of the doorway is there already
        s.quad(v, texture, ((0, 0), (1, 0), (1, .4), (0, .4)), tint, solid=True)


for a, b, c, d in FRONT_WINDOWS:
    reveal(a, b, c, d, OUT_FRONT, Y0, 1)
reveal(DOOR[0], DOOR[1], DOOR[2], DOOR[3], ALCOVE, Y0, 1)
reveal(*WEST_WINDOW, OUT_WEST, X0, 0)


def trim(a, b, z0, z1, wall, depth=0.025, tint=TRIM):
    """A wooden strip along a wall, from a to b."""
    low, high = {'front': ((a, Y0, z0), (b, Y0 + depth, z1)), 'back': ((a, Y1 - depth, z0), (b, Y1, z1)),
                 'west': ((X0, a, z0), (X0 + depth, b, z1)), 'east': ((X1 - depth, a, z0), (X1, b, z1))}[wall]
    s.box(low, high, WOOD, tint)


for wall, a, b in (('front', X0, DOOR[0]), ('front', DOOR[1], X1), ('back', X0, X1), ('west', Y0, Y1)):
    trim(a, b, F, F + .09, wall)
trim(Y0, Y1, F, F + .09, 'east', tint=(120, 120, 115))
for wall, a, b in (('front', X0, -4.47), ('front', -0.59, DOOR[0]), ('front', DOOR[1], 3.24), ('front', 4.8, X1), ('back', X0, X1), ('west', Y0, Y1)):
    trim(a, b, F + 1.02, F + 1.09, wall, .035)
for a, b, c, d in FRONT_WINDOWS:
    trim(a - .06, b + .06, c - .05, c, 'front', .07)  # sill boards
    for x0, x1 in ((a - .07, a), (b, b + .07)):
        trim(x0, x1, c, d, 'front')
    trim(a - .07, b + .07, d, d + .08, 'front')
trim(DOOR[0] - .08, DOOR[0], F + .09, DOOR[3], 'front', .035)
trim(DOOR[1], DOOR[1] + .08, F + .09, DOOR[3], 'front', .035)
trim(DOOR[0] - .08, DOOR[1] + .08, DOOR[3], DOOR[3] + .09, 'front', .035)
a, b, c, d = WEST_WINDOW
trim(a - .06, b + .06, c - .05, c, 'west', .07)
trim(a - .07, a, c, d, 'west')
trim(b, b + .07, c, d, 'west')
trim(a - .07, b + .07, d, d + .08, 'west')

# Ceiling beams and fluorescent lamps between them.
for y in (-2.45, 0.25, 2.95):
    s.box((X0, y - .09, H - .16), (X1, y + .09, H), WOOD, (150, 115, 85), skip='Z')
for x in (-2.8, 2.4):
    for y in (-3.7, -1.1, 1.6, 4.1):
        s.box((x - .72, y - .16, H - .07), (x + .72, y + .16, H), STEEL, (200, 200, 195), skip='Z')
        for side in (-.07, .07):
            s.quad([(x - .66, y + side + .045, H - .072), (x + .66, y + side + .045, H - .072), (x + .66, y + side - .045, H - .072),
                    (x - .66, y + side - .045, H - .072)], 'lightbulb', glow=True)


def picture(texture, wall, along, z, width, height, out=0.012, tint=(255, 255, 255), frame=None):
    """A flat sign on a wall, centred at `along` and z, readable from the room."""
    if wall == 'front':
        o, r = (along + width / 2, Y0 + out, z - height / 2), (-1, 0, 0)
    elif wall == 'back':
        o, r = (along - width / 2, Y1 - out, z - height / 2), (1, 0, 0)
    elif wall == 'west':
        o, r = (X0 + out, along - width / 2, z - height / 2), (0, 1, 0)
    else:
        o, r = (X1 - out, along + width / 2, z - height / 2), (0, -1, 0)
    s.plane(o, r, (0, 0, 1), width, height, texture, cell=9, tint=tint, fit=True)
    if frame:
        for a, b, c, d in ((-.03, width + .03, -.03, 0), (-.03, width + .03, height, height + .03), (-.03, 0, 0, height), (width, width + .03, 0, height)):
            corners = [np.add(o, np.multiply(r, a)) + (0, 0, c), np.add(o, np.multiply(r, b)) + (0, 0, d)]
            low, high = np.minimum(*corners), np.maximum(*corners)
            normal = np.cross(r, (0, 0, 1))
            low, high = np.minimum(low, low - normal * (out - .002)), np.maximum(high, high + normal * .006)
            s.box(tuple(low), tuple(high), WOOD, frame)


picture('ar_prices', 'back', -1.25, 2.46, 1.7, 0.85, frame=TRIM)
picture('ar_clock', 'back', 0.6, 2.55, 0.42, 0.42)
picture('cj_painting1', 'back', 1.55, 2.3, 0.55, 0.55, frame=(160, 130, 70))  # the cat of the owner
picture('ar_calendar', 'back', -3.05, 2.3, 0.36, 0.72)
picture('ar_rules', 'east', -1.45, 2.3, 0.72, 0.72, frame=(70, 70, 70))
picture('ar_left', 'east', 0.45, 2.33, 1.9, 0.48)
picture('ar_krose', 'west', 2.2, 1.36, 0.72, 0.18)
# The notice board between the door and the small window.
s.box((2.36, Y0, 1.17), (3.12, Y0 + .02, 2.02), 'mp_motel_carpet1', (200, 160, 110))
for name, x, z, w in (('ar_race', 2.55, 1.81, .30), ('ar_sock', 2.91, 1.75, .28), ('ar_room', 2.53, 1.40, .27), ('ar_squatch', 2.89, 1.39, .31)):
    picture(name, 'front', x, z, w, w * 1.1, out=0.024)

# The pipe to the washers, and a shelf with soap over it.
s.rod((X1 - .05, -2.85, 1.45), (X1 - .05, 4.7, 1.45), .025, STEEL, (200, 130, 80))
for y in (-2.34, -1.62, -.9, -.18, .54, 1.26, 1.98):
    s.rod((X1 - .05, y, 1.45), (X1 - .05, y, 1.2), .018, STEEL, (200, 130, 80))
s.box((X1 - .24, -.55, 1.72), (X1, 1.65, 1.75), WOOD, (200, 170, 130))
for y in (-.45, .2, .85, 1.55):
    s.box((X1 - .2, y - .02, 1.60), (X1, y + .02, 1.72), STEEL, BLACK)
for i, y in enumerate((-.35, -.14, .07, .45, .66, 1.15, 1.37)):
    h = .26 + .04 * (i % 3 == 0)
    s.box((X1 - .2, y - .085, 1.75), (X1 - .07, y + .085, 1.75 + h), WHITE, (200, 110, 60), skip='z', faces={'x': 'ar_soap'})

# The rail for pressed clothes behind the counter.
for x in (-3.3, -1.2, .9):
    s.rod((x, 4.95, F), (x, 4.95, 1.86), .022, STEEL, CHROME)
    s.box((x - .04, 4.6, F), (x + .04, 5.3, F + .04), STEEL, (120, 120, 120))
s.rod((-3.4, 4.95, 1.84), (1.0, 4.95, 1.84), .018, STEEL, CHROME)
s.solid.boxes.append((-3.4, 4.7, F, 1.0, 5.2, 1.9, 0, 0, 187, 0))
# The mat inside the door.
s.box((DOOR[0] - .05, Y0 + .02, F), (DOOR[1] + .05, Y0 + .85, F + .012), 'mp_motel_carpet1', (120, 110, 90), skip='z')
make(s)

for number, x in zip((2374, 2704, 2377, 2390, 2705, 2378, 2689, 2374, 2391), (-3.0, -2.55, -2.12, -1.68, -.88, -.45, -.02, .36, .72)):
    add(number, (x, 4.95, 1.42), 90 if number in (2374, 2377, 2390, 2378, 2391) else 0)

# ---------------------------------------------------------------------------------------------------------------- the windows
# The painted windows become real ones: aluminium frames where the painting had them, and the glass of the game in between.
sets.glass(p)
FRAME = (178, 182, 186)
m = Model(floor=-10)
glass_model, glass_solid = Model(floor=-10), col.Collision('new', 0)


def window_panes(a, b, c, d, plane, mullions, axis):
    """a..b along the wall, c..d in height; plane: where the glass is; mullions: how many panes."""
    box = lambda s0, s1, z0, z1, d0, d1: ((s0, plane + d0, z0), (s1, plane + d1, z1)) if axis == 1 else ((plane + d0, s0, z0), (plane + d1, s1, z1))
    for k in range(mullions + 1):
        x = a + (b - a) * k / mullions
        m.box(*box(max(a, x - .04), min(b, x + .04), c, d, -.025, .025), STEEL, FRAME)
    for z0, z1 in ((c, c + .07), (d - .06, d)):
        m.box(*box(a, b, z0, z1, -.022, .022), STEEL, FRAME)
    point = lambda s_, z: (s_, plane, z) if axis == 1 else (plane, s_, z)
    left, right = (a, b) if axis == 1 else (b, a)
    glass_model.quad([point(left, c), point(right, c), point(right, d), point(left, d)], 'a51_glass', tint=(200, 200, 200))
    low, high = box(a, b, c, d, -.02, .02)
    glass_solid.boxes.append((*low, *high, 45, 0, 187, 0))  # 45: glass


for (a, b, c, d), count in zip(FRONT_WINDOWS, (3, 1)):
    window_panes(a, b, c, 2.2, -5.512, count, 1)
window_panes(*WEST_WINDOW, -5.51, 2, 0)
make(m)
glass_model.solid = glass_solid
panes = make(glass_model)
panes.flags = 0x200004  # seen from both sides, and drawn last

# ---------------------------------------------------------------------------------------------------------------- washers, dryers
WASHERS = (-2.34, -1.62, -.9, -.18, .54, 1.26, 1.98)
m = Model()
for n, y in enumerate(WASHERS, 1):
    a, b, front, back = y - .34, y + .34, X1 - .72, X1 - .09
    m.box((front - .03, a - .02, F), (back, b + .02, F + .1), 'concretenewb256', (170, 170, 165), skip='z')
    m.box((front, a, F + .1), (back, b, F + 1.02), WHITE, (228, 226, 214), skip='z')
    m.quad([(front - .003, b, F + .1), (front - .003, a, F + .1), (front - .003, a, F + 1.02), (front - .003, b, F + 1.02)], 'washmchne_1',
           ((.02, .99), (.98, .99), (.98, .01), (.02, .01)))
    m.box((back - .16, a, F + 1.02), (back, b, F + 1.14), WHITE, (215, 212, 198), skip='z')
    face = back - .163
    m.quad([(face, y + .06, F + 1.035), (face, y - .2, F + 1.035), (face, y - .2, F + 1.125), (face, y + .06, F + 1.125)], 'ar_coin')
    m.quad([(face, y + .25, F + 1.04), (face, y + .15, F + 1.04), (face, y + .15, F + 1.12), (face, y + .25, F + 1.12)], 'ar_no%d' % n)
    m.box((face - .03, y - .3, F + 1.055), (face, y - .24, F + 1.11), STEEL, CHROME)  # coin slot
m.solid.boxes.append((X1 - .75, WASHERS[0] - .36, F, X1, WASHERS[-1] + .36, F + 1.14, 0, 0, 187, 0))
# One lid is out of order and one has a sock on it.
m.box((X1 - .5, -.33, F + 1.022), (X1 - .32, -.03, F + 1.03), WHITE, (240, 232, 150))
m.heap((X1 - .45, 1.95, F + 1.02), .1, .07, (235, 90, 90), 3)
make(m).copy_name = 'the washers'  # so that a check names them


def circle(model, x, y, z, radius, texture, tint, sides=16, inner=0.0):
    """A disc or ring on a face that looks towards +x."""
    for i in range(sides):
        a, b = 2 * math.pi * i / sides, 2 * math.pi * (i + 1) / sides
        model.quad([(x, y + math.cos(a) * inner, z + math.sin(a) * inner), (x, y + math.cos(a) * radius, z + math.sin(a) * radius),
                    (x, y + math.cos(b) * radius, z + math.sin(b) * radius), (x, y + math.cos(b) * inner, z + math.sin(b) * inner)], texture, tint=tint)


DRYERS = (-4.42, -3.54, -2.66, -1.78)
m = Model()
front = X0 + .8
for n, y in enumerate(DRYERS):
    m.box((X0 + .02, y - .43, F), (front, y + .43, F + 2.02), STEEL, (188, 190, 192), size=1.2, skip='z')
    for k, z in enumerate((F + .55, F + 1.45)):
        circle(m, front + .004, y, z, .33, STEEL, (235, 238, 240), inner=.25)
        circle(m, front + .008, y, z, .25, WHITE, (44, 50, 60))
        circle(m, front + .012, y - .09, z + .09, .05, WHITE, (110, 125, 140), sides=8)  # light on the glass
        if (n + k) % 3 == 0:
            circle(m, front + .014, y + .03, z - .11, .12, 'ar_flannel', ((200, 70, 60), (80, 110, 190))[k], sides=7)
        m.box((front, y + .2, z - .09), (front + .04, y + .25, z + .09), STEEL, BLACK)  # handle
    m.quad([(front + .004, y - .2, F + .93), (front + .004, y + .06, F + .93), (front + .004, y + .06, F + 1.06), (front + .004, y - .2, F + 1.06)], 'ar_dime')
    m.box((front, y + .16, F + .95), (front + .03, y + .23, F + 1.04), STEEL, CHROME)
m.solid.boxes.append((X0, DRYERS[0] - .44, F, front + .02, DRYERS[-1] + .44, F + 2.03, 0, 0, 187, 0))
make(m)

def stack(model, x, y, z, colours, width=.34, depth=.28):
    """Folded towels or shirts."""
    for i, tint in enumerate(colours):
        shift = (.012 * (i % 2), -.009 * (i % 3))
        model.box((x - width / 2 + shift[0], y - depth / 2 + shift[1], z + .055 * i), (x + width / 2 + shift[0], y + depth / 2 + shift[1], z + .055 * i + .05),
                  'ar_flannel' if tint[0] > tint[2] else 'mp_cloth_subwall', tint, size=.22)


# ---------------------------------------------------------------------------------------------------------------- the counter
m = Model()
a, b, front, back, top = -3.4, 1.5, 2.62, 3.18, F + 1.0
m.box((a, front, F), (b, front + .12, top), WOOD, (215, 190, 160), size=1.2, skip='z')
# Towards the clerk it has open shelves, with ticket boxes, hangers and finished shirts.
for x in (a, -1.75, -.2, b - .05):
    m.box((x, front + .12, F), (x + .05, back - .05, top), WOOD, (190, 160, 130), skip='zy')
for z in (F, F + .46):
    m.box((a + .05, front + .12, z), (b - .05, back - .07, z + .035), WOOD, (185, 155, 125), skip='zy' if z == F else 'y')
stack(m, -3.0, back - .28, F + .495, [(225, 225, 225), (90, 110, 150), (225, 225, 225)])
stack(m, -2.3, back - .28, F + .035, [(180, 60, 50), (70, 90, 120)])
# Parcels in brown paper under the counter, tied with string and each with its ticket.
for x, z, w, h, tint in ((-1.55, .495, .42, .24, (176, 132, 86)), (-.95, .495, .3, .18, (188, 146, 100)), (-1.4, .035, .5, .3, (164, 122, 80)),
                         (.05, .495, .34, .2, (188, 146, 100)), (.55, .495, .3, .14, (164, 122, 80)), (.2, .035, .6, .28, (176, 132, 86))):
    low, high = (x, back - .45, F + z), (x + w, back - .1, F + z + h)
    m.box(low, high, 'ar_kraft', tint, size=.4, skip='z')
    m.box((x + w / 2 - .008, low[1] - .004, low[2]), (x + w / 2 + .008, high[1] + .004, high[2] + .004), WHITE, (232, 224, 200), skip='z')
    m.box((x - .004, low[1] + .16, low[2]), (x + w + .004, low[1] + .176, high[2] + .006), WHITE, (232, 224, 200), skip='z')
    m.box((x + w / 2 + .02, high[1] + .004, F + z + .03), (x + w / 2 + .11, high[1] + .008, F + z + .09), WHITE, (240, 232, 160), skip='y')
m.box((a - .05, front - .08, top), (b + .05, back, top + .06), 'la_kitch3', size=1.4)
m.box((a + .02, front - .012, F), (b - .02, front, F + .1), DARK, BLACK, skip='z')
m.quad([(-1.9, front - .006, F + .62), (.1, front - .006, F + .62), (.1, front - .006, F + .87), (-1.9, front - .006, F + .87)], 'ar_drop')
counter = top + .06
# bell, ticket spike, a book of tickets, a jar for tips and two parcels that wait
m.rod((-.35, 2.78, counter), (-.35, 2.78, counter + .015), .07, STEEL, BLACK)
m.rod((-.35, 2.78, counter + .015), (-.35, 2.78, counter + .055), .045, STEEL, CHROME)
m.rod((-.35, 2.78, counter + .055), (-.35, 2.78, counter + .075), .008, STEEL, CHROME)
m.box((.05, 2.72, counter), (.27, 2.98, counter + .025), WHITE, (240, 225, 140))
m.rod((-.7, 2.95, counter), (-.7, 2.95, counter + .15), .005, STEEL, BLACK)
m.box((-.76, 2.89, counter + .03), (-.64, 3.01, counter + .045), WHITE, (240, 190, 190))
for x, y, wx, wy, z, hz in ((-2.95, 2.68, .5, .36, 0, .14), (-2.9, 2.71, .4, .3, .14, .1), (-2.25, 2.74, .34, .3, 0, .09)):
    m.box((x, y, counter + z), (x + wx, y + wy, counter + z + hz), WHITE, (176, 132, 86))
    m.box((x + wx / 2 - .012, y - .004, counter + z), (x + wx / 2 + .012, y + wy + .004, counter + z + hz + .004), WHITE, (228, 220, 195))
m.solid.boxes.append((a - .05, front - .08, F, b + .05, back, counter, 0, 0, 187, 0))
make(m)
add(2369, (.95, 3.12, counter))
sets.cup(p, (-1.35, 3.05, counter))
add(1811, (-1.4, 3.75, F + .63), 90)

# ---------------------------------------------------------------------------------------------------------------- the folding table


def basket(model, x, y, z, seed, colours, solid=False):
    """A laundry basket of woven slats with clothes in it."""
    low, high = (.22, .15), (.29, .21)
    ring = lambda s_, h: [(x - s_[0], y - s_[1], z + h), (x + s_[0], y - s_[1], z + h), (x + s_[0], y + s_[1], z + h), (x - s_[0], y + s_[1], z + h)]
    a, b = ring(low, .01), ring(high, .3)
    for i in range(4):
        j = (i + 1) % 4
        for k in range(3):
            f, g = k * .34, k * .34 + .27
            mix = lambda u, t: tuple(np.add(u, np.subtract(t, u) * np.array(f)))
            q = [np.add(a[i], np.subtract(b[i], a[i]) * f), np.add(a[j], np.subtract(b[j], a[j]) * f),
                 np.add(a[j], np.subtract(b[j], a[j]) * g), np.add(a[i], np.subtract(b[i], a[i]) * g)]
            model.quad(q, WHITE, tint=(188, 206, 214))
            model.quad(q[::-1], WHITE, tint=(150, 168, 178))
        model.rod(b[i], b[j], .014, WHITE, (188, 206, 214), sides=5)
        model.rod(a[i], b[i], .011, WHITE, (188, 206, 214), sides=5, caps=False)
    model.quad(a, WHITE, tint=(150, 168, 178))
    for k, tint in enumerate(colours):
        model.heap((x + (k - 1) * .1, y + .02 * (-1) ** k, z + .12), .13, .25 + .03 * k, tint, seed + k)
    # A sleeve with its cuff hangs out over the front.
    over = [(x - .12, y - .1, z + .34), (x - .02, y - .1, z + .34), (x - .04, y - .222, z + .315), (x - .13, y - .222, z + .315)]
    down = [over[3], over[2], (x - .02, y - .235, z + .1), (x - .11, y - .235, z + .1)]
    for quad in (over, down):
        model.quad(quad, CLOTHS[seed % len(CLOTHS)], tint=colours[0])
        model.quad(quad[::-1], CLOTHS[seed % len(CLOTHS)], tint=colours[0])
    cuff = [(x - .112, y - .237, z + .1), (x - .018, y - .237, z + .1), (x - .018, y - .237, z + .14), (x - .112, y - .237, z + .14)]
    model.quad(cuff, WHITE, tint=(235, 232, 222))
    if solid:
        model.solid.boxes.append((x - .3, y - .22, z, x + .3, y + .22, z + .34, 0, 0, 187, 0))


m = Model()
tx, ty, top = -1.9, -.7, F + .9
m.box((tx - 1.15, ty - .5, top - .06), (tx + 1.15, ty + .5, top), 'la_kitch3', size=1.4)
for x in (tx - 1.05, tx + 1.05):
    for y in (ty - .4, ty + .4):
        m.box((x - .035, y - .035, F), (x + .035, y + .035, top - .06), STEEL, (120, 122, 128), skip='zZ')
m.box((tx - 1.05, ty - .4, F + .22), (tx + 1.05, ty + .4, F + .25), WOOD, (190, 165, 135))
stack(m, tx - .85, ty + .18, top, [(225, 225, 225)] * 2 + [(70, 130, 200)] * 3 + [(225, 225, 225)])
stack(m, tx - .42, ty + .2, top, [(190, 50, 45), (70, 70, 80), (190, 50, 45), (60, 110, 70)])
stack(m, tx + .02, ty + .22, top, [(235, 200, 80), (235, 200, 80)], .3, .24)
stack(m, tx - .65, ty - .24, top, [(90, 105, 140)], .5, .26)
basket(m, tx + .65, ty, top, 11, [(60, 90, 150), (200, 60, 50), (225, 225, 225)])
basket(m, tx - .45, ty, F + .25, 21, [(90, 90, 90), (80, 140, 90)])
m.solid.boxes.append((tx - 1.15, ty - .5, F, tx + 1.15, ty + .5, top, 0, 0, 187, 0))
make(m)

# A wire cart on wheels and two baskets that customers left on the floor.
m = Model()
cx, cy = 3.45, -1.9
for x in (cx - .32, cx + .32):
    for y in (cy - .24, cy + .24):
        m.rod((x, y - .02, F + .05), (x, y + .02, F + .05), .05, STEEL, BLACK)
        m.rod((x, y, F + .08), (x, y, F + .86), .012, STEEL, CHROME, sides=5, caps=False)
for z, r in ((F + .4, .007), (F + .52, .007), (F + .64, .007), (F + .86, .016)):
    for u, v in (((-.32, -.24), (.32, -.24)), ((.32, -.24), (.32, .24)), ((.32, .24), (-.32, .24)), ((-.32, .24), (-.32, -.24))):
        m.rod((cx + u[0], cy + u[1], z), (cx + v[0], cy + v[1], z), r, STEEL, CHROME, sides=5, caps=False)
for k in np.linspace(-.24, .24, 5):
    m.rod((cx + k, cy - .24, F + .4), (cx + k, cy - .24, F + .86), .005, STEEL, CHROME, sides=4, caps=False)
    m.rod((cx + k, cy + .24, F + .4), (cx + k, cy + .24, F + .86), .005, STEEL, CHROME, sides=4, caps=False)
    m.rod((cx + k, cy - .24, F + .4), (cx + k, cy + .24, F + .4), .006, STEEL, CHROME, sides=4, caps=False)
for k, tint in enumerate(((60, 80, 130), (200, 190, 170), (170, 60, 50))):
    m.heap((cx - .16 + .16 * k, cy, F + .41), .17, .34 + .05 * k, tint, 31 + k)
m.solid.boxes.append((cx - .34, cy - .26, F, cx + .34, cy + .26, F + .88, 0, 0, 187, 0))
basket(m, 4.2, .9, F, 41, [(225, 225, 225), (110, 80, 60)], solid=True)
make(m)

# ---------------------------------------------------------------------------------------------------------------- behind the counter


def sack(model, x, y, tint, seed):
    """A full canvas sack that has slumped, tied at the top."""
    rng = np.random.default_rng(seed)
    angles = np.linspace(0, 2 * math.pi, 11)
    rings = []
    for z, r, uneven in ((0, .21, .02), (.14, .29, .04), (.34, .25, .05), (.52, .15, .03), (.6, .05, .005), (.7, .1, .03)):
        radius = r + rng.uniform(-uneven, uneven, 10)
        ring = [(x + math.cos(a) * q, y + math.sin(a) * q, F + z + rng.uniform(-uneven, uneven) * (z > 0)) for a, q in zip(angles, radius)]
        rings.append(ring + ring[:1])
    for lower, upper in zip(rings, rings[1:]):
        for i in range(10):
            model.quad([lower[i], lower[i + 1], upper[i + 1], upper[i]], WHITE, tint=tint)
    for i in range(10):
        model.quad([rings[-1][i], rings[-1][i + 1], (x, y, F + .64), (x, y, F + .64)], WHITE, tint=tint)


m = Model()
# Shelves with finished parcels in brown paper, each with its ticket.
for x in (2.15, 3.95):
    m.box((x - .03, Y1 - .42, F), (x + .03, Y1 - .02, F + 1.9), WOOD, (180, 150, 115), skip='z')
rng = np.random.default_rng(5)
for z in (F + .15, F + .7, F + 1.25, F + 1.8):
    m.box((2.18, Y1 - .42, z), (3.92, Y1 - .02, z + .035), WOOD, (200, 170, 130))
    x = 2.24
    while z < F + 1.7 and x < 3.55:
        w, hz = rng.uniform(.24, .4), rng.uniform(.12, .34)
        m.box((x, Y1 - .36, z + .035), (x + w, Y1 - .06, z + .035 + hz), WHITE, (int(rng.uniform(160, 190)), 130, 88), skip='z')
        m.box((x + w / 2 - .008, Y1 - .363, z + .035), (x + w / 2 + .008, Y1 - .058, z + .039 + hz), WHITE, (228, 220, 195), skip='z')
        m.box((x + w / 2 - .04, Y1 - .37, z + .06), (x + w / 2 + .04, Y1 - .363, z + .11), WHITE, (240, 232, 160))
        x += w + rng.uniform(.04, .1)
m.solid.boxes.append((2.12, Y1 - .42, F, 3.98, Y1, F + 1.9, 0, 0, 187, 0))
# Ironing board with a shirt on it, and the iron.
bx, by, bz = 3.0, 3.85, F + .86
m.box((bx - .62, by - .19, bz), (bx + .5, by + .19, bz + .045), WHITE, (150, 175, 200))
nose = [(bx + .5, by - .19), (bx + .82, by - .04), (bx + .82, by + .04), (bx + .5, by + .19)]
m.quad([(x, y, bz + .045) for x, y in nose], WHITE, tint=(150, 175, 200))
m.quad([(x, y, bz) for x, y in nose[::-1]], WHITE, tint=(110, 130, 150))
for i in range(3):
    (x0, y0), (x1, y1) = nose[i], nose[i + 1]
    m.quad([(x0, y0, bz), (x1, y1, bz), (x1, y1, bz + .045), (x0, y0, bz + .045)], WHITE, tint=(130, 155, 180))
m.rod((bx - .35, by, F + .02), (bx + .3, by, bz), .016, STEEL, CHROME)
m.rod((bx + .35, by, F + .02), (bx - .3, by, bz), .016, STEEL, CHROME)
for x in (bx - .35, bx + .35):
    m.rod((x, by - .2, F + .02), (x, by + .2, F + .02), .018, STEEL, CHROME)
shirt = lambda corners: m.quad([(bx + u, by + v, bz + .048) for u, v in corners], 'ar_flannel', [(u / .25, v / .25) for u, v in corners], (200, 70, 55))
shirt(((-.22, -.18), (.28, -.15), (.28, .15), (-.22, .18)))     # body
shirt(((-.04, -.33), (.09, -.33), (.14, -.15), (-.02, -.15)))   # one sleeve hangs over the side
shirt(((.28, -.07), (.34, -.04), (.34, .04), (.28, .07)))       # collar
m.quad([(bx - .04, by - .33, bz - .09), (bx + .09, by - .33, bz - .09), (bx + .09, by - .33, bz + .048), (bx - .04, by - .33, bz + .048)],
       'ar_flannel', tint=(200, 70, 55))
m.box((bx - .56, by - .06, bz + .046), (bx - .34, by + .06, bz + .09), STEEL, (200, 205, 215))
m.box((bx - .54, by - .025, bz + .11), (bx - .37, by + .025, bz + .15), DARK, BLACK)
for x in (bx - .53, bx - .39):
    m.box((x, by - .02, bz + .09), (x + .02, by + .02, bz + .115), DARK, BLACK)
m.solid.boxes.append((bx - .62, by - .2, F, bx + .82, by + .2, bz + .05, 0, 0, 187, 0))
# The water heater in the corner, with its pipe to the washers.
hx, hy = 4.85, 4.75
m.rod((hx, hy, F), (hx, hy, F + .12), .3, STEEL, (110, 110, 110), sides=12)
m.rod((hx, hy, F + .12), (hx, hy, F + 1.68), .34, STEEL, (172, 160, 132), sides=16)
m.rod((hx, hy, F + 1.68), (hx, hy, F + 1.76), .27, STEEL, (120, 112, 96), sides=16)
for z in (F + .2, F + 1.58):
    m.rod((hx, hy, z), (hx, hy, z + .04), .352, STEEL, (105, 100, 90), sides=16, caps=False)
m.rod((hx - .1, hy - .32, F + .22), (hx - .1, hy - .41, F + .22), .022, STEEL, (200, 130, 80))
m.box((hx - .09, hy - .355, F + .95), (hx + .09, hy - .338, F + 1.12), WHITE, (235, 215, 90))
m.rod((hx, hy, F + 1.75), (hx, hy, H), .07, STEEL, (150, 150, 150))
m.rod((hx + .1, hy - .2, F + 1.75), (hx + .1, hy - .2, 1.95), .025, STEEL, (200, 130, 80))
m.rod((hx + .1, hy - .2, 1.95), (X1 - .05, 4.55, 1.45), .025, STEEL, (200, 130, 80))
m.box((hx - .1, hy - .385, F + .3), (hx + .1, hy - .35, F + .55), STEEL, (120, 100, 90))
m.solid.boxes.append((hx - .38, hy - .38, F, X1, Y1, F + 1.8, 0, 0, 187, 0))
# Canvas sacks of washing that still waits.
for x, y, tint, seed in ((-4.75, 4.0, (196, 176, 132), 51), (-4.25, 4.35, (172, 150, 112), 52), (-4.8, 3.4, (128, 132, 100), 53)):
    sack(m, x, y, tint, seed)
    m.solid.boxes.append((x - .22, y - .22, F, x + .22, y + .22, F + .65, 0, 0, 187, 0))
make(m)
add(1230, (-4.85, 4.9, F + .4))
add(1220, (-4.05, 4.95, F + .34))
add(1220, (-4.85, 4.9, F + 1.14))
add(1778, (4.15, 4.95, F), 0)

# ---------------------------------------------------------------------------------------------------------------- where people wait
m = Model()
# A low table with magazines, and a shelf high on the wall for the television.
tx, ty = X0 + .42, 1.95
m.box((tx - .3, ty - .4, F + .45), (tx + .3, ty + .4, F + .49), 'la_kitch3', size=1.2)
for x in (tx - .25, tx + .25):
    for y in (ty - .35, ty + .35):
        m.box((x - .025, y - .025, F), (x + .025, y + .025, F + .45), STEEL, BLACK, skip='zZ')
m.solid.boxes.append((tx - .3, ty - .4, F, tx + .3, ty + .4, F + .49, 0, 0, 187, 0))
radio = tx - .12
m.box((radio - .09, ty + .1, F + .49), (radio + .09, ty + .38, F + .66), WOOD, (120, 90, 70))
m.box((radio + .09, ty + .12, F + .51), (radio + .093, ty + .25, F + .64), STEEL, (110, 112, 116))  # speaker
m.box((radio + .09, ty + .27, F + .58), (radio + .095, ty + .36, F + .63), 'lightbulb', (245, 215, 140))  # dial
m.rod((radio - .05, ty + .35, F + .66), (radio - .05, ty + .42, F + 1.02), .004, STEEL, CHROME, sides=4)
music.add(p, 'radio', (radio + .1, ty + .24, F + .57), 'K-Rose', hours=(8, 20), volume=0.45, reach=12)  # as the paper on the wall says
m.box((X0, ty - .4, 1.98), (X0 + .58, ty + .4, 2.02), WOOD, (170, 140, 105))
for y in (ty - .34, ty + .34):
    m.rod((X0 + .02, y, 1.72), (X0 + .5, y, 1.98), .014, STEEL, BLACK)
make(m)
add(1518, (X0 + .32, ty, 2.02 + .282), 90)  # the origin of the set is in its middle
add(2855, (tx - .02, ty - .18, F + .49))
for y in (-.8, -.05, .7):
    add(1811, (X0 + .45, y, F + .63), 180)
# Young pines in pots, which the owner took from the woods.
p.texture('newtreeleaves128', like=('cw_tempstuffcs_t', 'newtreeleaves128'))
m = Model()
for x, y in ((-4.8, 2.9), (4.85, -4.45)):
    m.rod((x, y, F), (x, y, F + .36), .2, WHITE, (170, 90, 55), sides=10)
    m.rod((x, y, F + .36), (x, y, F + .4), .23, WHITE, (185, 100, 60), sides=10)
    m.rod((x, y, F + .4), (x, y, F + .9), .025, WOOD, (120, 90, 60), sides=6)
    for z, r, h in ((F + .55, .42, .55), (F + .85, .33, .5), (F + 1.12, .23, .46)):
        for k in range(4):
            a = math.pi * k / 4 + z
            u = (math.cos(a) * r, math.sin(a) * r)
            q = [(x - u[0], y - u[1], z), (x + u[0], y + u[1], z), (x + u[0], y + u[1], z + h), (x - u[0], y - u[1], z + h)]
            m.quad(q, 'newtreeleaves128', tint=(200, 220, 190))
            m.quad(q[::-1], 'newtreeleaves128', ((0, 0), (1, 0), (1, 1), (0, 1)), (200, 220, 190))
    m.solid.boxes.append((x - .22, y - .22, F, x + .22, y + .22, F + .9, 0, 0, 187, 0))
make(m)
# Something on the wide sills of the shop windows: a cactus, soap for sale.
add(2194, (-3.9, -5.15, .79 + .28))
add(2194, (-1.15, -5.2, .79 + .28))
m = Model(floor=0.79)
for i, x in enumerate((-2.9, -2.68, -2.46)):
    m.box((x - .085, -5.27, .792), (x + .085, -5.14, 1.07 + .03 * (i == 1)), WHITE, (200, 110, 60), faces={'y': 'ar_soap', 'Y': 'ar_soap'})
basket(m, 3.9, -5.2, .792, 61, [(225, 225, 225), (70, 120, 180)])
make(m)

# ---------------------------------------------------------------------------------------------------------------- the building
building = p.building
opened = [((DOOR[0], -5.6, 0.0), (DOOR[1], -5.0, 2.2))]
opened += [((a, -5.6, c), (b, Y0 + .1, min(d, 2.2))) for a, b, c, d in FRONT_WINDOWS]
opened += [((-5.7, WEST_WINDOW[0], WEST_WINDOW[2]), (X0, WEST_WINDOW[1], WEST_WINDOW[3]))]
bushes = ((DOOR[0] - .05, -7.6, -1), (DOOR[1] + .05, -5.45, 2.2))
parts = []
for q in building.parts:
    q = q.keep([i for i in range(len(q.t)) if q.texture(i) not in ('ws_controltowerwin1', 'des_metaldoor1')])
    if not len(q.t):
        continue
    for low, high in opened:
        q = cut.part(q, low, high)
    # A bush stood in front of the door.
    plants = [i for i in range(len(q.t)) if q.texture(i) in ('newtreeleaves128', 'sm_des_bush1')]
    if plants:
        green = cut.without_pieces(q.keep(plants), *bushes)
        q = q.keep([i for i in range(len(q.t)) if i not in set(plants)])
        parts.append(green)
    parts.append(q)
solid = building.collision
for low, high in (((X0 - .01, Y0 - .01, 0.04), (X1 + .01, Y1 + .01, H + .02)), ((0.51, -5.6, 0.04), (2.51, -4.9, 2.2)),
                  ((-4.47, -5.6, 0.79), (-0.59, -4.9, 2.2)), ((3.24, -5.6, 0.79), (4.8, -4.9, 2.2)),
                  ((-5.7, WEST_WINDOW[0], WEST_WINDOW[2]), (-5.2, WEST_WINDOW[1], WEST_WINDOW[3]))):
    solid = cut.collision(solid, low, high)


def wall(points):
    solid.add_faces(np.array(points, float), [[0, 1, 2], [0, 2, 3]], 0)


# The recess of the door: its two sides, and the strips of painted door beside the real one.
wall([(0.51, ALCOVE, 0), (0.51, OUT_FRONT, 0), (0.51, OUT_FRONT, 2.2), (0.51, ALCOVE, 2.2)])
wall([(2.51, OUT_FRONT, 0), (2.51, ALCOVE, 0), (2.51, ALCOVE, 2.2), (2.51, OUT_FRONT, 2.2)])
AROUND = ((0.495, DOOR[0], 0.0, 2.2), (DOOR[1], 2.525, 0.0, 2.2), (DOOR[0], DOOR[1], DOOR[3], 2.2))  # beside and over the doors
for a, b, c, d in AROUND:
    wall([(a, ALCOVE, c), (b, ALCOVE, c), (b, ALCOVE, d), (a, ALCOVE, d)])
jambs_v, jambs_t, jambs_uv = [], [], []
for a, b, c, d in AROUND:
    base = len(jambs_v)
    jambs_v += [(a, ALCOVE, c), (b, ALCOVE, c), (b, ALCOVE, d), (a, ALCOVE, d)]
    jambs_uv += [(a * .3, 1 - c * .3), (b * .3, 1 - c * .3), (b * .3, 1 - d * .3), (a * .3, 1 - d * .3)]
    jambs_t += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
brick = next(q for q in parts if any(m_['texture'] == 'bow_dryclean_bricks' for m_ in q.materials))
index = next(i for i, m_ in enumerate(brick.materials) if m_['texture'] == 'bow_dryclean_bricks')
near = [int(np.argmin(np.linalg.norm(brick.v - v, axis=1))) for v in jambs_v]
pick = lambda a_: None if a_ is None else a_[near]
jambs = dff.Part(np.array(jambs_v), jambs_t, np.full(len(jambs_t), 0), [brick.materials[index]], np.array(jambs_uv),
                 np.tile((0.0, -1.0, 0.0), (len(jambs_v), 1)), pick(brick.day), pick(brick.night), 'jambs', flags=brick.flags)
parts.append(jambs)
p.change_building(parts, solid)
p.door('shop_narrow', (DOOR[0] - .03, ALCOVE, DOOR[2] - .009), 0)
p.door('shop_narrow', (DOOR[1] + .03, ALCOVE, DOOR[2] - .009), 180)

# ---------------------------------------------------------------------------------------------------------------- the zone
centre = p.world((0.02, 0.01, 0))[0]
angle = math.degrees(math.atan2(p.building.rows[0, 1], p.building.rows[0, 0]))
p.ini = '''[Indoor.SmallBuildingAngelPine]
; a room that never had an enex; the box is turned with the building
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
Rotation=%.1f
NameText=Angel Pine Laundry
Sky=4
Windows=1
''' % (centre[0] - 5.5, centre[1] - 5.5, centre[2] - 1, centre[0] + 5.5, centre[1] + 5.5, centre[2] + 5.0, angle)

# ---------------------------------------------------------------------------------------------------------------- what must work
# The name of the business on the blue band over the windows, or nothing outside says that this is a laundry.
paper('ar_outside', (512, 128), CREAM, [('ANGEL PINE COIN LAUNDRY', .36, 40, RED, 'impact'), ('Wash . Dry . Fold', .72, 30, BLUE, 'arialbd')], RED)
front = flat.Model(p)
front.rect(1, -5.97, (-3.7, 2.47), (-1.2, 2.99), -1, 'ar_outside', fit=True)
front.make('ar_laundry_sign').outside = True

p.street = p.world((1.5, -8.0, 0.5))[0]
p.opening((DOOR[0], OUT_FRONT, DOOR[2]), (DOOR[1], Y0, DOOR[3]))
for a, b, c, d in FRONT_WINDOWS:
    p.opening((a, OUT_FRONT, c), (b, Y0, d))
p.opening((OUT_WEST, WEST_WINDOW[0], WEST_WINDOW[2]), (X0, WEST_WINDOW[1], WEST_WINDOW[3]), axis=0)
p.goals = {name: p.world((x, y, F + .1))[0] for name, x, y in (
    ('inside the door', 1.5, -4.2), ('at the washers', 4.0, -.2), ('at the dryers', -3.8, -3.0), ('at the chairs', -3.9, .2),
    ('at the folding table', -1.9, -1.7), ('in front of the counter', -.3, 2.0), ('behind the counter', .2, 4.1),
    ('at the ironing board', 2.6, 3.4))}
EYES = [p.world(q)[0] for q in ((1.5, -3.8, 1.7), (-2.5, -3.9, 1.7), (3.9, -3.8, 1.7), (-3.9, 0.0, 1.7), (.3, .8, 1.8), (0, 4.1, 1.7), (3.4, 2.4, 1.7))]
DOORS = ('ar_door_shop_narrow',)

# The people who are inside already when CJ arrives: (model, where they stand in the room, the way they look, animation).
# SEAT_idle holds the body half a metre behind the point of the person, so the one who waits stands that far before the chair.
PEOPLE = [(129, (-.4, 3.6), (0, -1), 'SHOP, SHP_Serve_Idle'),            # minds the counter
          (159, (X0 + .96, -.05), (1, 0), 'PED, SEAT_idle'),              # waits on the middle chair
          (131, (-1.9, -1.62), (0, 1), 'BD_FIRE, wash_up'),               # sorts clothes on the folding table
          (161, (4.2, -.9), (1, 0), 'COP_AMBIENT, Copbrowse_loop')]       # looks after a washer


def heading(dx, dy):
    """The way a person looks in the game, for a direction in the room."""
    x, y = (p.world((dx, dy, 0))[0] - p.world((0, 0, 0))[0])[:2]
    return round(math.degrees(math.atan2(-x, y))) % 360


p.ini += '\n[Crowd.SmallBuildingAngelPine]\nCenter=%.2f,%.2f,%.2f\n' % tuple(p.world((0, 0, F + 1.0))[0]) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %d\nPed%dAnim=%s\n' % (i + 1, model, *p.world((*at, F + 1.0))[0], heading(*look), i + 1, animation)
    for i, (model, at, look, animation) in enumerate(PEOPLE))
# A false alarm of the check of the outer wall: it finds nothing when the bushes are kept.
p.explain('near (-2106.26, -2482.12, 30.46)', 'a bush that stood in the doorway is removed, so one sees the new door where the bush was')
p.explain('clips: the washers ', 'the row of washers is 5.04 m long, so the check takes it for a wall and finds it in its own way; '
          'it ends 9 cm before the wall')

if __name__ == '__main__':
    problems = p.check(EYES, DOORS)
    print('\n'.join(problems) or 'every check passed')
    print(p.save())
