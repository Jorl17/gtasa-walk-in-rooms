"""Sea Legs Bay Trips: the ticket office of Captain Lo's harbour launch, the Little Ida, on the Esplanade North in San Fierro.

It is one painted shop front of the brick row (fishwarf04) across the road from the piers, with two tall windows and a door between
them. The front room sells tickets; behind it is the workshop where the Captain has the launch's water pump in pieces, which is why
the noon and the two o'clock sailing are chalked off today.

Everything here is in the frame F of the shop front: x goes along the front, to the right of someone who looks at it from the street,
y goes into the building, z is the height over the floor. y = 0 is the plane of the painted windows.

The building stands on the map once. It had no teleport, pickup or mission point, so nothing is taken away."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import dff
import pictures
import scene
import sets
import txd
import visible
from place import Place

p = Place('SeaLegs', 'fishwarf04', (-1831, 1332), 19300)

# ---------------------------------------------------------------------------------------------------------------- the frame
NORMAL = np.array((math.cos(math.radians(112.5)), math.sin(math.radians(112.5)), 0.0))  # out of the front, in the building
ALONG = np.array((-NORMAL[1], NORMAL[0], 0.0))  # to the right of someone who looks at the front
F = np.array((ALONG, -NORMAL, (0.0, 0.0, 1.0)))  # rows: building = f @ F + ORIGIN
PAINTED_AT = 5.96  # how far the painted windows are along NORMAL from the middle of the building
ORIGIN = NORMAL * PAINTED_AT + (0.0, 0.0, -5.46)  # the floor is 2 cm over the pavement
TURN = math.degrees(math.atan2(ALONG[1], ALONG[0]))  # the direction of +x of F in the building


def local(f):
    return np.asarray(f, float) @ F + ORIGIN


def world(x, y, z=0.0):
    return p.world(local((x, y, z)))[0]


def heading(dx, dy):
    """The heading of the game for a direction in F."""
    d = np.array((dx, dy, 0.0)) @ F @ p.building.rows
    return round(math.degrees(math.atan2(-d[0], d[1]))) % 360


X0, X1 = -0.75, 7.0  # the side walls
WALL_Y, BACK_Y = 5.4, 8.3  # the wall to the workshop (12 cm), and the back wall of the workshop
CZ = 4.08
WCZ = 3.0  # the ceiling of the workshop
SILL, HEAD = 1.06, 4.04  # of the windows, as painted
DOOR_Y = 0.91  # the painted door stands back from the windows
HINGE_X = 2.38  # the door of 1.5 x 2.42 m, with its opening 3 cm inside it
OPEN_X0, OPEN_X1, OPEN_TOP = HINGE_X + 0.03, HINGE_X + 1.47, 2.39
# The line of the glass, and the inner face of the front wall below it, as points of x and y.
GLASS_LEFT = ((-0.22, 0.0), (1.68, 0.0), (2.32, 0.64))
GLASS_RIGHT = ((3.94, 0.64), (4.57, 0.0), (6.48, 0.0))
DEEP = 0.12
CREW_DOOR = (0.20, 1.09)  # the opening to the workshop

# ---------------------------------------------------------------------------------------------------------------- textures
for name, archive in (('boardwalk_la', 'des_ranch'), ('pierplanks02_128', 'contachou1_lae2'), ('wall6', 'contachou1_lae2'),
                      ('ah_whitpanelceil', 'contachou1_lae2'), ('cj_wood1', 'genintintfastd'), ('wall12', 'contachou1_lae2'),
                      ('metalic_64', 'contachou1_lae2'), ('newspaper1', 'cuntcuts'), ('cj_sheetmetal2', 'cj_ff_acc1'),
                      ('des_woodslats2', 'des_ranch')):
    p.texture(name, like=(archive, name))
sets.glass(p, 'tk_glass')
p.texture('tk_white', Image.new('RGB', (16, 16), (246, 246, 242)), plain=True)
coir = np.random.default_rng(12).normal(205, 34, (64, 64, 1))
p.texture('tk_coir', Image.fromarray(np.clip(np.tile(coir, 3), 0, 255).astype(np.uint8)), plain=True)


def font(size, name):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def centred(picture, y, text, size, colour, name='impact', left=0, width=None):
    d = ImageDraw.Draw(picture)
    width = width or picture.size[0]
    while d.textlength(text, font=font(size, name)) > width * 0.9:
        size -= 2
    d.text((left + (width - d.textlength(text, font=font(size, name))) / 2, y), text, font=font(size, name), fill=colour)


def paper(size, colour, seed, grain=4):
    noise = np.random.default_rng(seed).normal(0, grain, (size[1], size[0], 1))
    return Image.fromarray(np.clip(np.array(colour, float) + noise, 0, 255).astype(np.uint8))


NAVY, CREAM_INK, RED_INK, CHALK = (24, 44, 74), (236, 228, 204), (150, 40, 30), (228, 230, 220)

sign = paper((1024, 160), NAVY, 1)
d = ImageDraw.Draw(sign)
d.rectangle((8, 8, 1015, 151), outline=CREAM_INK, width=5)
centred(sign, 8, 'SEA LEGS BAY TRIPS', 84, CREAM_INK)
centred(sign, 100, "CAPTAIN LO'S LAUNCH  \u00b7  TICKETS INSIDE", 42, (232, 190, 96), 'arialbd')
p.texture('tk_sign', sign.resize((1024, 128), Image.LANCZOS))

board = paper((512, 384), (32, 40, 40), 2, 5)
d = ImageDraw.Draw(board)
centred(board, 8, 'TODAY', 52, CHALK, 'segoepr')
for i, (time, what, ink) in enumerate((('10:00', 'gone', CHALK), ('12:00', 'OFF - pump', (240, 150, 130)),
                                       (' 2:00', 'OFF', (240, 150, 130)), (' 4:00', 'we hope!', (240, 214, 120)))):
    d.text((50, 90 + 62 * i), time, font=font(40, 'segoepr'), fill=ink)
    d.text((220, 90 + 62 * i), what, font=font(40, 'segoepr'), fill=ink)
centred(board, 334, 'Grown ups $8   Kids $4', 30, CHALK, 'segoepr')
p.texture('tk_board', board.resize((512, 512), Image.LANCZOS))

tickets = paper((512, 128), (232, 222, 196), 3)
ImageDraw.Draw(tickets).rectangle((6, 6, 505, 121), outline=RED_INK, width=7)
centred(tickets, 18, 'TICKETS', 80, RED_INK)
p.texture('tk_tickets', tickets)

crew = paper((256, 64), (228, 228, 220), 4)
centred(crew, 12, 'CREW ONLY', 34, RED_INK, 'arialbd')
p.texture('tk_crew', crew)

# The one joke of the place, by hand on the front of the counter.
note = paper((256, 256), (240, 236, 220), 5)
for i, text in enumerate(('No refunds', 'for fog.', 'Fog is part', 'of the tour.')):
    centred(note, 40 + 48 * i, text, 36, (28, 44, 100), 'segoepr')
ImageDraw.Draw(note).rectangle((92, 0, 164, 24), fill=(200, 190, 150))
p.texture('tk_note', note)

prices = paper((256, 256), (232, 196, 90), 6, 6)
centred(prices, 14, 'PRIVATE', 46, NAVY)
centred(prices, 64, 'CHARTERS', 46, NAVY)
for i, text in enumerate(('birthdays', 'fishing parties', 'ashes scattered')):
    centred(prices, 134 + 36 * i, text, 28, (40, 34, 30), 'arialbd')
p.texture('tk_charter', prices)

window_card = paper((256, 128), (236, 232, 218), 7)
centred(window_card, 8, 'SEE THE BRIDGE', 40, NAVY)
centred(window_card, 62, 'FROM UNDERNEATH', 34, RED_INK)
p.texture('tk_card', window_card)
card_back = paper((256, 128), (178, 148, 104), 8, 6)
d = ImageDraw.Draw(card_back)
for x0, y0 in ((8, 8), (188, 8), (8, 96), (188, 96)):
    d.rectangle((x0, y0, x0 + 60, y0 + 22), fill=(214, 200, 160))
p.texture('tk_cardback', card_back)

clock = paper((128, 128), (236, 234, 226), 8, 2)
d = ImageDraw.Draw(clock)
d.ellipse((4, 4, 123, 123), outline=(120, 92, 40), width=9)
for k in range(12):
    a = math.radians(30 * k)
    d.line((64 + 44 * math.sin(a), 64 - 44 * math.cos(a), 64 + 52 * math.sin(a), 64 - 52 * math.cos(a)), fill=(40, 40, 40), width=3)
d.line((64, 64, 64, 28), fill=(20, 20, 20), width=4)
d.line((64, 64, 40, 70), fill=(20, 20, 20), width=6)
p.texture('tk_clock', clock)

board_ = paper((512, 128), (30, 62, 58), 9, 3)
d = ImageDraw.Draw(board_)
d.rectangle((8, 8, 503, 119), outline=(212, 172, 90), width=6)
centred(board_, 12, 'LITTLE IDA', 76, (232, 196, 110), 'timesbd')
p.texture('tk_name', board_)

PHOTOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name, 'photos')
os.makedirs(PHOTOS, exist_ok=True)

# The chart of the bay, from the map of the game, with the course of the Little Ida.
LOW, HIGH_ = (-2950, 900), (-1350, 2000)
chart_path = os.path.join(PHOTOS, 'chart.png')
if not os.path.exists(chart_path):
    pictures.state_map(LOW, HIGH_, (1024, 704)).convert('RGB').save(chart_path)
chart = Image.open(chart_path).convert('RGB')
d = ImageDraw.Draw(chart)
COURSE = ((-1830, 1420), (-1880, 1560), (-2150, 1660), (-2420, 1650), (-2660, 1600), (-2700, 1440), (-2450, 1500), (-2100, 1520),
          (-1880, 1490), (-1830, 1420))
points = [pictures.on_map(x, y, LOW, HIGH_, chart.size) for x, y in COURSE]
for a, b in zip(points, points[1:]):
    a, b = np.array(a), np.array(b)
    for t in np.arange(0, 1, 26 / max(np.linalg.norm(b - a), 26)):
        d.line([tuple(a + (b - a) * t), tuple(a + (b - a) * min(1, t + 13 / max(np.linalg.norm(b - a), 1)))], fill=(160, 30, 24), width=6)
x, y = points[0]
d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(160, 30, 24))
d.rectangle((0, 0, 1024, 86), fill=(232, 222, 196))
centred(chart, 6, "THE LITTLE IDA'S ROUND TRIP", 58, NAVY)
d.rectangle((0, 0, 1023, 703), outline=NAVY, width=12)
p.texture('tk_chart', chart.resize((1024, 1024), Image.LANCZOS))

# Photos of the bay, mounted with a white border: the bridge, and the city from the water.
for name, eye_, target in (('tk_photo1', (-2580, 1270, 30), (-2690, 1560, 50)), ('tk_photo2', (-1850, 1620, 25), (-1850, 1300, 40)),
                          ('tk_photo3', (-1450, 1300, 30), (-1700, 1400, 20))):
    path = os.path.join(PHOTOS, name + '.png')
    if not os.path.exists(path):
        pictures.photo(eye_, target, (512, 384), radius=450, lod=True).save(path)
    mount = Image.new('RGB', (512, 384), (238, 232, 216))
    mount.paste(Image.open(path).convert('RGB').resize((476, 348), Image.LANCZOS), (18, 18))
    p.texture(name, mount.resize((512, 512), Image.LANCZOS))

# ---------------------------------------------------------------------------------------------------------------- meshes
LAMPS = ((1.2, 2.2), (4.6, 2.2), (4.4, 4.9), (1.2, 6.9), (4.8, 6.9))


def lamp_light(q):
    d_ = min(math.hypot(q[0] - x, q[1] - y) for x, y in LAMPS)
    return 0.80 + 0.20 * math.exp(-(d_ / 2.2) ** 2) - 0.08 * max(0.0, 0.35 - q[2] / CZ)


class Mesh:
    """One model of ours from flat faces in F. Faces with `solid` and the boxes of stop() are its collision."""

    def __init__(self):
        self.v, self.t, self.mat, self.uv, self.normal, self.light = [], [], [], [], [], []
        self.textures, self.solid_v, self.solid_t = [], [], []

    def collide(self, q):
        for k in range(1, len(q) - 1):
            self.solid_t.append([len(self.solid_v) + i for i in range(3)])
            self.solid_v += [local(q[0]), local(q[k]), local(q[k + 1])]

    def face(self, points, normal, texture, colour=(255, 255, 255), tile=1.0, fit=False, uv=None, solid=False, light=1.0, glow=False):
        q, n = np.asarray(points, float), np.asarray(normal, float)
        n = n / np.linalg.norm(n)
        turned = sum(np.cross(q[i], q[(i + 1) % len(q)]) for i in range(len(q))) @ n < 0
        if uv is None:
            across = np.cross((0, 0, 1), n) if abs(n[2]) < 0.9 else np.array((1.0, 0, 0))
            across = across / np.linalg.norm(across)
            up = np.cross(across, n) if abs(n[2]) < 0.9 else np.array((0, -1.0, 0))
            # F is seen with y into the building, so the right of the viewer of a wall is n x up.
            if abs(n[2]) < 0.9:
                across = np.array((-n[1], n[0], 0.0)) / np.hypot(n[0], n[1])
                up = np.array((0, 0, -1.0))
            uv = np.stack([q @ across, q @ up], 1)
            uv = (uv - uv.min(0)) / np.ptp(uv, axis=0) if fit else uv / tile
        if turned:
            q, uv = q[::-1], np.asarray(uv, float)[::-1]
        if texture not in self.textures:
            self.textures.append(texture)
        start, m = len(self.v), self.textures.index(texture)
        side = 1.0 if n[2] > 0.7 else 0.82 if n[2] < -0.7 else 0.96 if abs(n[0]) > 0.7 else 0.9
        for c, t in zip(q, uv):
            self.v.append(local(c))
            self.uv.append(t)
            self.normal.append(n @ F)
            self.light.append(np.asarray(colour, float) / 255 * (1.25 if glow else lamp_light(c) * side * light))
        for k in range(1, len(q) - 1):
            self.t.append((start, start + k, start + k + 1))
            self.mat.append(m)
        if solid:
            self.collide(q)

    def stop(self, low, high):
        for i in range(6):
            axis, side = divmod(i, 2)
            a, b = [k for k in range(3) if k != axis]
            c = np.tile(np.array(low, float), (4, 1))
            c[:, axis] = (low, high)[side][axis]
            c[:, a] = [low[a], high[a], high[a], low[a]]
            c[:, b] = [low[b], low[b], high[b], high[b]]
            n = np.zeros(3)
            n[axis] = 2 * side - 1
            if sum(np.cross(c[j], c[(j + 1) % 4]) for j in range(4)) @ n < 0:
                c = c[::-1]
            self.collide(c)

    def box(self, low, high, texture, skip='', stop=False, **kw):
        """A box between two corners. skip: faces to leave out, of 'xXyYzZ' (small letter for the low side)."""
        for i, letter in enumerate('xXyYzZ'):
            if letter in skip:
                continue
            axis, side = divmod(i, 2)
            a, b = [k for k in range(3) if k != axis]
            c = np.tile(np.array(low, float), (4, 1))
            c[:, axis] = (low, high)[side][axis]
            c[:, a] = [low[a], high[a], high[a], low[a]]
            c[:, b] = [low[b], low[b], high[b], high[b]]
            n = np.zeros(3)
            n[axis] = 2 * side - 1
            self.face(c, n, texture, **kw)
        if stop:
            self.stop(low, high)

    def rod(self, start, end, radius, texture='tk_white', sides=6, end_radius=None, caps=True, **kw):
        a, b = np.asarray(start, float), np.asarray(end, float)
        axis = (b - a) / np.linalg.norm(b - a)
        x = np.cross(axis, (0, 0, 1.0) if abs(axis[2]) < 0.9 else (1.0, 0, 0))
        x /= np.linalg.norm(x)
        y = np.cross(axis, x)
        far = radius if end_radius is None else end_radius
        ring = [x * math.cos(k) + y * math.sin(k) for k in np.arange(sides + 1) * 2 * math.pi / sides]
        for i, (u, v) in enumerate(zip(ring, ring[1:])):
            self.face([a + u * radius, a + v * radius, b + v * far, b + u * far], u + v, texture,
                      uv=[(i / sides, 1), ((i + 1) / sides, 1), ((i + 1) / sides, 0), (i / sides, 0)], **kw)
        if caps:
            for centre, r, n in ((a, radius, -axis), (b, far, axis)):
                self.face([centre + u * r for u in ring[:-1]], n, texture, uv=[(0.5, 0.5)] * sides, **kw)

    def ring(self, centre, normal, outer, inner, deep, colours, parts=12, back=False):
        """A thick flat ring, for a lifebuoy, a coil of rope or a gasket. The colours go around it in turn."""
        c, n = np.asarray(centre, float), np.asarray(normal, float)
        x = np.cross(n, (0, 0, 1.0) if abs(n[2]) < 0.9 else (1.0, 0, 0))
        x /= np.linalg.norm(x)
        y = np.cross(n, x)
        for i in range(parts):
            u, v = (x * math.cos(k) + y * math.sin(k) for k in (2 * math.pi * i / parts, 2 * math.pi * (i + 1) / parts))
            colour = colours[i * len(colours) // parts % len(colours)] if len(colours) > 2 else colours[(i // 3) % len(colours)]
            top = [c + u * inner + n * deep, c + u * outer + n * deep, c + v * outer + n * deep, c + v * inner + n * deep]
            self.face(top, n, 'tk_white', colour)
            self.face([c + u * outer, c + v * outer, c + v * outer + n * deep, c + u * outer + n * deep], u + v, 'tk_white', colour)
            self.face([c + u * inner, c + v * inner, c + v * inner + n * deep, c + u * inner + n * deep], -(u + v), 'tk_white', colour)
            if back:  # for a ring that people see from behind
                self.face([c + u * inner, c + u * outer, c + v * outer, c + v * inner], -n, 'tk_white', colour)

    def make(self, flags=None):
        light = np.array(self.light)
        alpha = np.full((len(light), 1), 255)
        day, night = (np.hstack([np.clip(light * k, 0, 255), alpha]).astype(np.uint8) for k in (192, 160))
        part = dff.Part(np.array(self.v), self.t, self.mat, [dff.material(n) for n in self.textures], np.array(self.uv),
                        np.array(self.normal), day, night)
        c = col.Collision('new', 0)
        if self.solid_t:
            c.add_faces(np.array(self.solid_v), np.array(self.solid_t), 0)
        thing = p.make([part], (0, 0, 0), c)
        if flags:
            thing.flags = flags
        return thing


WHITE, PLASTER, TEAL = (255, 255, 255), (238, 232, 214), (74, 122, 128)
WOOD, DARK, BRASS = (255, 255, 255), (120, 96, 80), (214, 172, 90)
ORANGE, BUOY_WHITE, ROPE = (232, 92, 36), (240, 238, 228), (196, 168, 116)

# ---------------------------------------------------------------------------------------------------------------- the shell
shell = Mesh()
DADO = 1.06


def wall(a, b, low=0.0, high=CZ, holes=(), paint=PLASTER):
    """One side of a wall from point a to point b of x and y, seen from the left of the way from a to b (that is into the room for a
    wall that runs clockwise). Dark planks below, a wooden rail, paint above. holes: (from, to, bottom, top) in metres along it."""
    a, b = np.array(a, float), np.array(b, float)
    length = np.linalg.norm(b - a)
    u = (b - a) / length
    normal = (-u[1], u[0], 0.0)
    along = sorted({0.0, length, *(v for h in holes for v in h[:2] if 0 < v < length), *np.arange(0, length, 2.0)})
    for z0, z1, texture, colour, tile in ((0.0, DADO, 'pierplanks02_128', WHITE, 1.0), (DADO, DADO + 0.07, 'cj_wood1', WHITE, 0.6),
                                          (DADO + 0.07, CZ, 'wall6', paint, 1.6)):
        heights = sorted({max(z0, low), min(z1, high), *(v for h in holes for v in h[2:] if max(z0, low) < v < min(z1, high))})
        for s0, s1 in zip(along, along[1:]):
            for h0, h1 in zip(heights, heights[1:]):
                if h1 - h0 < 0.005 or h0 < low or h1 > high or \
                        any(q[0] < (s0 + s1) / 2 < q[1] and q[2] < (h0 + h1) / 2 < q[3] for q in holes):
                    continue
                q0, q1 = a + u * s0, a + u * s1
                shell.face([(*q0, h0), (*q1, h0), (*q1, h1), (*q0, h1)], normal, texture, colour, tile, solid=True)


def offset(q, dy=DEEP):
    return (q[0], q[1] + dy)


# The front wall. Below the windows it follows the line of the glass, 12 cm inside it. The room is towards +y.
JAMB_LEFT, JAMB_RIGHT = (OPEN_X0, DOOR_Y + 0.06), (OPEN_X1, DOOR_Y + 0.06)
inner_left = [offset(q) for q in GLASS_LEFT]
inner_right = [offset(q) for q in GLASS_RIGHT]
wall((X0, DEEP), inner_left[0])
for a, b in (*zip(inner_left, inner_left[1:]), *zip(inner_right, inner_right[1:])):
    wall(a, b, high=SILL)
wall(inner_right[-1], (X1, DEEP))
for a, b in ((inner_left[-1], JAMB_LEFT), (JAMB_RIGHT, inner_right[0])):  # the posts beside the door
    wall(a, b)
wall(JAMB_LEFT, JAMB_RIGHT, low=OPEN_TOP, high=OPEN_TOP + 0.1)  # the bar over the door, under the light over it
# The sides of the door opening, and its top.
for x, n in ((OPEN_X0, 1), (OPEN_X1, -1)):
    shell.face([(x, DOOR_Y - 0.02, 0), (x, DOOR_Y + 0.06, 0), (x, DOOR_Y + 0.06, OPEN_TOP), (x, DOOR_Y - 0.02, OPEN_TOP)], (n, 0, 0),
               'cj_wood1', DARK, 0.5, solid=True)
shell.face([(OPEN_X0, DOOR_Y - 0.02, OPEN_TOP), (OPEN_X1, DOOR_Y - 0.02, OPEN_TOP), (OPEN_X1, DOOR_Y + 0.06, OPEN_TOP),
            (OPEN_X0, DOOR_Y + 0.06, OPEN_TOP)], (0, 0, -1), 'cj_wood1', DARK, 0.5, solid=True)
# The sill board and the head of each pane, and the ends of the two rows of windows.
for line in (GLASS_LEFT, GLASS_RIGHT):
    for a, b in zip(line, line[1:]):
        for z, n, texture in ((SILL, 1, 'cj_wood1'), (HEAD, -1, 'tk_white')):
            shell.face([(*a, z), (*b, z), (*offset(b), z), (*offset(a), z)], (0, 0, n), texture, WHITE if n > 0 else PLASTER, 0.6, solid=True)
        shell.face([(*offset(a), HEAD), (*offset(b), HEAD), (*offset(b), CZ), (*offset(a), CZ)],
                   (-(b[1] - a[1]), b[0] - a[0], 0), 'wall6', PLASTER, 1.6, solid=True)
for q, n in ((GLASS_LEFT[0], 1), (GLASS_RIGHT[-1], -1)):
    shell.face([(q[0], 0, SILL), (q[0], DEEP, SILL), (q[0], DEEP, HEAD), (q[0], 0, HEAD)], (n, 0, 0), 'tk_white', PLASTER, solid=True)

# The side walls, the wall to the workshop with its doorway, and the back wall of the workshop.
wall((X0, WALL_Y), (X0, DEEP))
wall((X1, DEEP), (X1, WALL_Y))
crew_hole = (X1 - CREW_DOOR[1], X1 - CREW_DOOR[0], -1, 2.07)
wall((X1, WALL_Y), (X0, WALL_Y), holes=[crew_hole])
SAGE = (176, 190, 170)  # the old paint of the workshop
wall((X0, WALL_Y + 0.12), (X1, WALL_Y + 0.12), high=WCZ, holes=[(CREW_DOOR[0] - X0, CREW_DOOR[1] - X0, -1, 2.07)], paint=SAGE)
wall((X0, BACK_Y), (X0, WALL_Y + 0.12), high=WCZ, paint=SAGE)
wall((X1, WALL_Y + 0.12), (X1, BACK_Y), high=WCZ, paint=SAGE)
wall((X1, BACK_Y), (X0, BACK_Y), high=WCZ, paint=SAGE)
for x, n in ((CREW_DOOR[0], 1), (CREW_DOOR[1], -1)):
    shell.face([(x, WALL_Y, 0), (x, WALL_Y + 0.12, 0), (x, WALL_Y + 0.12, 2.07), (x, WALL_Y, 2.07)], (n, 0, 0), 'cj_wood1', tile=0.5,
               solid=True)
shell.face([(CREW_DOOR[0], WALL_Y, 2.07), (CREW_DOOR[1], WALL_Y, 2.07), (CREW_DOOR[1], WALL_Y + 0.12, 2.07),
            (CREW_DOOR[0], WALL_Y + 0.12, 2.07)], (0, 0, -1), 'cj_wood1', tile=0.5, solid=True)

# Floor and ceiling. In the front room they go to the line of the glass, in strips between its corners.
FRONT_LINE = ((X0, DEEP), (-0.22, DEEP), (-0.22, 0.0), *GLASS_LEFT[1:], (2.32, DOOR_Y - 0.02), (3.94, DOOR_Y - 0.02), *GLASS_RIGHT,
              (6.48, DEEP), (X1, DEEP))
for a, b in zip(FRONT_LINE, FRONT_LINE[1:]):
    if b[0] - a[0] < 0.01:
        continue
    for z, n, texture, colour, tile in ((0.0, 1, 'boardwalk_la', WHITE, 1.6), (CZ, -1, 'ah_whitpanelceil', WHITE, 1.2)):
        shell.face([(a[0], a[1], z), (b[0], b[1], z), (b[0], 2.8, z), (a[0], 2.8, z)], (0, 0, n), texture, colour, tile, solid=True)
for y0, y1 in ((2.8, WALL_Y),):
    for x0, x1 in zip(np.linspace(X0, X1, 4), np.linspace(X0, X1, 4)[1:]):
        shell.face([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], (0, 0, 1), 'boardwalk_la', tile=1.6, solid=True)
        shell.face([(x0, y0, CZ), (x1, y0, CZ), (x1, y1, CZ), (x0, y1, CZ)], (0, 0, -1), 'ah_whitpanelceil', tile=1.2, solid=True)
shell.face([(CREW_DOOR[0], WALL_Y, 0.001), (CREW_DOOR[1], WALL_Y, 0.001), (CREW_DOOR[1], WALL_Y + 0.12, 0.001),
            (CREW_DOOR[0], WALL_Y + 0.12, 0.001)], (0, 0, 1), 'cj_wood1', tile=0.6, solid=True)
for x0, x1 in zip(np.linspace(X0, X1, 4), np.linspace(X0, X1, 4)[1:]):
    y0, y1 = WALL_Y + 0.12, BACK_Y
    shell.face([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], (0, 0, 1), 'des_woodslats2', (210, 204, 196), 1.4, solid=True)
    shell.face([(x0, y0, WCZ), (x1, y0, WCZ), (x1, y1, WCZ), (x0, y1, WCZ)], (0, 0, -1), 'ah_whitpanelceil', (204, 202, 194), 1.2, solid=True)
shell_name = shell.make().name

# ---------------------------------------------------------------------------------------------------------------- the windows
frames, glass = Mesh(), Mesh()


def pane(a, b, z0, z1, bars=(), rail=None):
    """A sheet of glass from point a to point b with a painted wooden frame. bars: upright bars at shares of its width."""
    a, b = np.array((*a, 0.0)), np.array((*b, 0.0))
    u = (b - a) / np.linalg.norm(b - a)
    n = np.array((-u[1], u[0], 0.0))
    for side in (1, -1):
        glass.face([a + (0, 0, z0), b + (0, 0, z0), b + (0, 0, z1), a + (0, 0, z1)], n * side, 'tk_glass', (232, 240, 240),
                   uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
    foot = 0.0 if z0 == SILL else z0  # below a window the collision goes down to the ground
    glass.collide([a + (0, 0, foot), b + (0, 0, foot), b + (0, 0, z1), a + (0, 0, z1)])
    glass.collide([a + (0, 0, foot), a + (0, 0, z1), b + (0, 0, z1), b + (0, 0, foot)])
    length = np.linalg.norm(b - a)

    def stick(s0, s1, h0, h1):
        q = [a + u * s + n * d_ for s, d_ in ((s0, -0.025), (s1, -0.025), (s1, 0.03), (s0, 0.03))]
        for i in range(4):
            c, e = q[i], q[(i + 1) % 4]
            out = np.cross(e - c, (0, 0, 1.0))
            frames.face([c + (0, 0, h0), e + (0, 0, h0), e + (0, 0, h1), c + (0, 0, h1)], out, 'tk_white', (120, 134, 100))
        for h, up in ((h0, -1), (h1, 1)):
            frames.face([c + (0, 0, h) for c in q], (0, 0, up), 'tk_white', (120, 134, 100))

    stick(0, 0.05, z0, z1)
    stick(length - 0.05, length, z0, z1)
    stick(0.05, length - 0.05, z0, z0 + 0.06)
    stick(0.05, length - 0.05, z1 - 0.06, z1)
    for share in bars:
        stick(share * length - 0.025, share * length + 0.025, z0 + 0.06, z1 - 0.06)
    if rail:
        stick(0.05, length - 0.05, rail, rail + 0.06)


# The bar in each window is where the painting has it, on the side of the door.
pane(GLASS_LEFT[0], GLASS_LEFT[1], SILL, HEAD, bars=(0.76,))
pane(GLASS_LEFT[1], GLASS_LEFT[2], SILL, HEAD)
pane(GLASS_RIGHT[0], GLASS_RIGHT[1], SILL, HEAD)
pane(GLASS_RIGHT[1], GLASS_RIGHT[2], SILL, HEAD, bars=(0.24,))
pane((OPEN_X0, DOOR_Y), (OPEN_X1, DOOR_Y), OPEN_TOP + 0.1, HEAD, rail=2.95)
frames.box((OPEN_X0, DOOR_Y - 0.02, HEAD - 0.02), (OPEN_X1, DOOR_Y + 0.06, CZ), 'tk_white', skip='xX', colour=(120, 134, 100))
# The posts of the door. On the street side they stay thin, so that the open leaf does not hit them.
for x0, x1, thin in ((2.30, OPEN_X0, (2.27, 2.30)), (OPEN_X1, 3.96, (3.96, 3.99))):
    frames.box((x0, DOOR_Y - 0.04, 0), (x1, DOOR_Y + 0.07, CZ), 'tk_white', skip='z', colour=(120, 134, 100), stop=True)
    frames.box((thin[0], 0.63, 0), (thin[1], DOOR_Y - 0.04, CZ), 'tk_white', skip='z', colour=(120, 134, 100), stop=True)
frames.box((OPEN_X0, DOOR_Y - 0.04, OPEN_TOP), (OPEN_X1, DOOR_Y + 0.02, OPEN_TOP + 0.1), 'tk_white', skip='xX', colour=(120, 134, 100))
# A card in each window, towards the street, low in the corner.
frames.face([(0.1, 0.035, SILL + 0.12), (0.7, 0.035, SILL + 0.12), (0.7, 0.035, SILL + 0.42), (0.1, 0.035, SILL + 0.42)], (0, -1, 0),
            'tk_card', fit=True)
frames.face([(0.1, 0.037, SILL + 0.12), (0.7, 0.037, SILL + 0.12), (0.7, 0.037, SILL + 0.42), (0.1, 0.037, SILL + 0.42)], (0, 1, 0),
            'tk_cardback', fit=True)
frames.face([(5.75, 0.035, SILL + 0.12), (6.25, 0.035, SILL + 0.12), (6.25, 0.035, SILL + 0.62), (5.75, 0.035, SILL + 0.62)], (0, -1, 0),
            'tk_charter', fit=True)
frames.face([(5.75, 0.037, SILL + 0.12), (6.25, 0.037, SILL + 0.12), (6.25, 0.037, SILL + 0.62), (5.75, 0.037, SILL + 0.62)], (0, 1, 0),
            'tk_cardback', fit=True)


def on_wall(mesh, at, facing, wide, high, z, texture, frame=True, lift=0.014):
    """A picture on a wall. at: (x, y) on the wall under its middle. facing: (dx, dy) out of the wall."""
    f = np.array((*facing, 0.0))
    right = np.array((-f[1], f[0], 0.0))  # to the right of someone who looks at it
    c = np.array((*at, z), float) + f * lift
    corners = [c - right * wide / 2 - (0, 0, high / 2), c + right * wide / 2 - (0, 0, high / 2),
               c + right * wide / 2 + (0, 0, high / 2), c - right * wide / 2 + (0, 0, high / 2)]
    mesh.face(corners, f, texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
    if frame:
        for dx, dz, w, h in ((0, high / 2 + 0.018, wide + 0.072, 0.036), (0, -high / 2 - 0.018, wide + 0.072, 0.036),
                             (-wide / 2 - 0.018, 0, 0.036, high), (wide / 2 + 0.018, 0, 0.036, high)):
            q = np.array((*at, z + dz), float) + right * dx
            a_, b_ = q - right * w / 2 - (0, 0, h / 2), q + right * w / 2 + f * 0.028 + (0, 0, h / 2)
            mesh.box(np.minimum(a_, b_), np.maximum(a_, b_), 'cj_wood1', tile=0.5, colour=DARK)


# ---------------------------------------------------------------------------------------------------------------- the front room
front = Mesh()
# The ticket counter: planks, a thick top, a brass foot rail. The clerk stands behind it.
CX0, CX1, CY0, CY1, TOP = 2.9, 5.9, 3.55, 4.15, 1.04
front.box((CX0, CY0 + 0.05, 0), (CX1, CY1 - 0.05, TOP - 0.05), 'pierplanks02_128', skip='z', colour=(220, 226, 236), tile=1.0)
front.box((CX0 - 0.06, CY0 - 0.04, TOP - 0.05), (CX1 + 0.06, CY1 + 0.02, TOP), 'cj_wood1', tile=0.8)
front.stop((CX0, CY0, 0), (CX1, CY1, TOP))
for x in (CX0 + 0.1, (CX0 + CX1) / 2, CX1 - 0.1):
    front.rod((x, CY0 + 0.05, 0.18), (x, CY0 - 0.07, 0.18), 0.012, sides=4, colour=BRASS)
front.rod((CX0 + 0.02, CY0 - 0.07, 0.18), (CX1 - 0.02, CY0 - 0.07, 0.18), 0.022, colour=BRASS)
on_wall(front, (3.45, CY0 + 0.05), (0, -1), 0.34, 0.34, 0.62, 'tk_note', frame=False)
# A wooden hood over the counter with the word TICKETS, on two posts.
for x in (CX0 + 0.02, CX1 - 0.1):
    front.box((x, CY1 - 0.14, TOP), (x + 0.08, CY1 - 0.06, 2.3), 'cj_wood1', skip='z', colour=DARK, tile=0.5)
front.box((CX0 - 0.04, CY1 - 0.18, 2.3), (CX1 + 0.04, CY1 - 0.02, 2.68), 'cj_wood1', colour=DARK, tile=0.8)
on_wall(front, ((CX0 + CX1) / 2, CY1 - 0.18), (0, -1), 1.4, 0.34, 2.49, 'tk_tickets', frame=False)
# On the counter: a roll of tickets on a spindle, a brass bell, a jar of pencils and a stack of leaflets.
front.ring((4.96, 3.85, TOP + 0.1), (1, 0, 0), 0.09, 0.025, 0.06, ((214, 70, 60), (214, 70, 60)), 12, back=True)
front.box((4.955, 3.83, TOP), (4.96, 3.87, TOP + 0.1), 'cj_wood1', colour=DARK)
front.box((5.02, 3.83, TOP), (5.025, 3.87, TOP + 0.1), 'cj_wood1', colour=DARK)
for k in range(4):  # the loose end of the roll, with its tickets
    front.face([(4.96, 3.76 - 0.06 * k, TOP + 0.004), (5.02, 3.76 - 0.06 * k, TOP + 0.004), (5.02, 3.71 - 0.06 * k, TOP + 0.004),
                (4.96, 3.71 - 0.06 * k, TOP + 0.004)], (0, 0, 1), 'tk_white', (232, 120, 100))
front.rod((5.5, 3.75, TOP), (5.5, 3.75, TOP + 0.012), 0.07, sides=10, colour=(60, 44, 36))
front.rod((5.5, 3.75, TOP + 0.012), (5.5, 3.75, TOP + 0.045), 0.055, end_radius=0.045, sides=10, caps=False, colour=BRASS)
front.rod((5.5, 3.75, TOP + 0.045), (5.5, 3.75, TOP + 0.066), 0.045, end_radius=0.012, sides=10, colour=BRASS)
front.rod((5.5, 3.75, TOP + 0.066), (5.5, 3.75, TOP + 0.088), 0.009, sides=6, colour=(220, 220, 224))
front.rod((3.1, 4.0, TOP), (3.1, 4.0, TOP + 0.11), 0.04, sides=8, colour=(150, 190, 200))
for k, (dx, dy) in enumerate(((-0.01, 0.01), (0.015, -0.005), (0.0, -0.018))):
    front.rod((3.1 + dx / 2, 4.0 + dy / 2, TOP + 0.02), (3.1 + dx * 2, 4.0 + dy * 2, TOP + 0.19), 0.005, sides=4,
              colour=((232, 180, 40), (170, 46, 38), (60, 90, 150))[k])
for k, colour in enumerate(((60, 110, 160), (232, 190, 90), (170, 60, 44))):
    x = 3.35 + 0.19 * k
    high = TOP + 0.03 + 0.008 * k
    # A folder: white pages between two covers, with a label on top.
    front.box((x + 0.008, 3.61, TOP), (x + 0.114, 3.79, high), 'tk_white', skip='z', colour=(240, 236, 224))
    front.box((x, 3.6, high), (x + 0.12, 3.8, high + 0.006), 'tk_white', colour=colour)
    front.box((x, 3.6, TOP), (x + 0.01, 3.8, high), 'tk_white', skip='zZ', colour=colour)
    front.box((x + 0.025, 3.65, high + 0.006), (x + 0.095, 3.69, high + 0.008), 'tk_white', skip='z', colour=(246, 242, 228))

# The bench for those who wait, along the left wall, with its back on the wall.
BX0 = X0 + 0.02
for i in range(3):
    front.box((BX0 + 0.1 + 0.14 * i, 1.0, 0.42), (BX0 + 0.22 + 0.14 * i, 3.2, 0.46), 'cj_wood1', tile=0.7)
for z in (0.62, 0.8):
    front.box((BX0, 1.0, z), (BX0 + 0.045, 3.2, z + 0.12), 'cj_wood1', skip='x', tile=0.7)
for y in (1.05, 2.07, 3.09):
    front.box((BX0, y, 0), (BX0 + 0.06, y + 0.06, 0.94), 'tk_white', skip='xz', colour=(40, 44, 46))
    front.box((BX0 + 0.42, y, 0), (BX0 + 0.48, y + 0.06, 0.42), 'tk_white', skip='z', colour=(40, 44, 46))
    front.box((BX0 + 0.06, y, 0.36), (BX0 + 0.42, y + 0.06, 0.42), 'tk_white', colour=(40, 44, 46))
front.stop((X0, 1.0, 0), (BX0 + 0.52, 3.2, 0.46))
# A leaflet left on the bench.
front.face([(BX0 + 0.14, 2.7, 0.462), (BX0 + 0.44, 2.7, 0.462), (BX0 + 0.44, 2.92, 0.462), (BX0 + 0.14, 2.92, 0.462)], (0, 0, 1),
           'tk_card', fit=True)
# Over the bench: the two photos, and an oar on two pegs above them.
on_wall(front, (X0, 1.55), (1, 0), 0.8, 0.6, 1.75, 'tk_photo1')
on_wall(front, (X0, 2.65), (1, 0), 0.8, 0.6, 1.75, 'tk_photo2')
front.rod((X0 + 0.06, 0.8, 2.45), (X0 + 0.06, 3.0, 2.45), 0.025, 'cj_wood1', sides=6)
front.box((X0 + 0.035, 3.0, 2.36), (X0 + 0.075, 3.6, 2.54), 'cj_wood1', tile=0.5)
front.box((X0 + 0.076, 3.3, 2.36), (X0 + 0.078, 3.5, 2.54), 'tk_white', skip='x', colour=(170, 46, 38))
for y in (1.2, 2.7):
    front.box((X0, y, 2.4), (X0 + 0.09, y + 0.05, 2.43), 'cj_wood1', skip='x', colour=DARK)

# A dresser with the model of the Little Ida in a case, beyond the bench.
DY0, DY1 = 3.6, 4.85
front.box((X0, DY0, 0), (X0 + 0.5, DY1, 0.86), 'cj_wood1', skip='xz', colour=DARK, tile=0.9)
front.box((X0, DY0 - 0.02, 0.86), (X0 + 0.53, DY1 + 0.02, 0.9), 'cj_wood1', skip='x', tile=0.8)
front.stop((X0, DY0, 0), (X0 + 0.53, DY1, 1.4))
for y in (DY0 + 0.32, DY0 + 0.93):
    front.rod((X0 + 0.5, y, 0.62), (X0 + 0.53, y, 0.62), 0.022, sides=6, colour=BRASS)


def boat(mesh, x, y0, y1, z):
    """The model: a white launch with a red bottom, lying along y, on two blocks."""
    mid = x
    outline = ((0.0, y0), (0.11, y0 + 0.22), (0.125, y1 - 0.12), (0.09, y1), (-0.09, y1), (-0.125, y1 - 0.12), (-0.11, y0 + 0.22))
    for (ax, ay), (bx, by) in zip(outline, outline[1:] + outline[:1]):
        out = (by - ay, -(bx - ax), 0)
        if out[0] * ax + out[1] * (ay - (y0 + y1) / 2) < 0:
            out = (-out[0], -out[1], 0)
        for low, high, colour in ((z + 0.05, z + 0.1, (170, 46, 38)), (z + 0.1, z + 0.17, (242, 240, 230))):
            mesh.face([(mid + ax, ay, low), (mid + bx, by, low), (mid + bx, by, high), (mid + ax, ay, high)], out, 'tk_white', colour)
    mesh.face([(mid + ax, ay, z + 0.17) for ax, ay in outline], (0, 0, 1), 'cj_wood1', tile=0.3)
    mesh.face([(mid + ax, ay, z + 0.05) for ax, ay in outline], (0, 0, -1), 'tk_white', (170, 46, 38))   # the keel stands on two blocks
    mesh.box((mid - 0.07, y0 + 0.36, z + 0.17), (mid + 0.07, y1 - 0.18, z + 0.25), 'tk_white', skip='z', colour=(242, 240, 230))
    mesh.box((mid - 0.08, y0 + 0.34, z + 0.25), (mid + 0.08, y1 - 0.16, z + 0.265), 'tk_white', colour=(40, 70, 110))
    for x_ in (mid - 0.0705, mid + 0.0705):
        for k in range(4):
            yy = y0 + 0.42 + 0.11 * k
            mesh.face([(x_, yy, z + 0.19), (x_, yy + 0.06, z + 0.19), (x_, yy + 0.06, z + 0.23), (x_, yy, z + 0.23)],
                      (1 if x_ > mid else -1, 0, 0), 'tk_white', (40, 56, 76))
    mesh.rod((mid, y1 - 0.34, z + 0.265), (mid, y1 - 0.34, z + 0.38), 0.035, sides=8, colour=(170, 46, 38))
    mesh.rod((mid, y0 + 0.28, z + 0.17), (mid, y0 + 0.28, z + 0.46), 0.006, sides=4, colour=BRASS)
    for yy in (y0 + 0.3, y1 - 0.2):
        mesh.box((mid - 0.08, yy, z), (mid + 0.08, yy + 0.05, z + 0.06), 'cj_wood1', skip='z', tile=0.3)


boat(front, X0 + 0.27, DY0 + 0.14, DY1 - 0.14, 0.9)
for y in (DY0 + 0.06, DY1 - 0.06):  # the posts and the top of its case
    for x in (X0 + 0.06, X0 + 0.48):
        front.rod((x, y, 0.9), (x, y, 1.4), 0.008, sides=4, colour=BRASS)
for x in (X0 + 0.06, X0 + 0.48):
    front.rod((x, DY0 + 0.06, 1.4), (x, DY1 - 0.06, 1.4), 0.008, sides=4, colour=BRASS)
for y in (DY0 + 0.06, DY1 - 0.06):
    front.rod((X0 + 0.06, y, 1.4), (X0 + 0.48, y, 1.4), 0.008, sides=4, colour=BRASS)
for x, n in ((X0 + 0.48, 1),):
    glass.face([(x, DY0 + 0.06, 0.9), (x, DY1 - 0.06, 0.9), (x, DY1 - 0.06, 1.4), (x, DY0 + 0.06, 1.4)], (n, 0, 0), 'tk_glass',
               uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
glass.face([(X0 + 0.06, DY0 + 0.06, 1.4), (X0 + 0.48, DY0 + 0.06, 1.4), (X0 + 0.48, DY1 - 0.06, 1.4), (X0 + 0.06, DY1 - 0.06, 1.4)],
           (0, 0, 1), 'tk_glass', uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
# Over the dresser a lifebuoy with its rope.
front.ring((X0 + 0.01, 4.25, 2.05), (1, 0, 0), 0.34, 0.2, 0.09, (ORANGE, BUOY_WHITE))

# The chart of the bay on the right wall, opposite the bench.
on_wall(front, (X1, 2.05), (-1, 0), 1.9, 1.35, 1.95, 'tk_chart')
on_wall(front, (X1, 3.65), (-1, 0), 0.5, 0.5, 1.95, 'tk_charter', frame=False)
# A rack of postcards and leaflets against the right wall.
RY0, RY1 = 4.1, 4.95
for y in (RY0, RY1 - 0.04):
    front.box((X1 - 0.26, y, 0), (X1, y + 0.04, 1.62), 'cj_wood1', skip='Xz', colour=DARK, tile=0.6)
front.box((X1 - 0.03, RY0 + 0.04, 0.3), (X1, RY1 - 0.04, 1.62), 'cj_wood1', skip='XyY', colour=DARK, tile=0.6)
for row, z in enumerate((0.42, 0.72, 1.02, 1.32)):
    front.box((X1 - 0.26, RY0 + 0.04, z), (X1 - 0.03, RY1 - 0.04, z + 0.025), 'cj_wood1', skip='yY', tile=0.6)
    front.box((X1 - 0.26, RY0 + 0.04, z + 0.025), (X1 - 0.245, RY1 - 0.04, z + 0.055), 'cj_wood1', skip='yYz', tile=0.6)
    for k in range(4):
        y = RY0 + 0.07 + 0.19 * k
        front.face([(X1 - 0.19, y, z + 0.03), (X1 - 0.19, y + 0.16, z + 0.03), (X1 - 0.09, y + 0.16, z + 0.24), (X1 - 0.09, y, z + 0.24)],
                   (-1, 0, 0.4), ('tk_photo1', 'tk_card', 'tk_photo2', 'tk_charter')[(k + row) % 4],
                   uv=[(1, 1), (0, 1), (0, 0), (1, 0)])
front.stop((X1 - 0.28, RY0, 0), (X1, RY1, 1.62))

# On the wall behind the clerk: the sailings, a tide clock, and the key of the boat on a hook.
on_wall(front, (3.75, WALL_Y), (0, -1), 1.24, 0.93, 1.72, 'tk_board')
turns = np.arange(16) * math.pi / 8
front.face([(5.2 + 0.21 * math.cos(a), WALL_Y - 0.03, 1.95 + 0.21 * math.sin(a)) for a in turns], (0, -1, 0), 'tk_clock',
           uv=[(0.5 + 0.47 * math.cos(a), 0.5 - 0.47 * math.sin(a)) for a in turns])
front.ring((5.2, WALL_Y, 1.95), (0, -1, 0), 0.25, 0.205, 0.05, (BRASS, BRASS))
front.ring((6.25, WALL_Y - 0.01, 1.85), (0, -1, 0), 0.34, 0.2, 0.09, (ORANGE, BUOY_WHITE))
on_wall(front, ((CREW_DOOR[0] + CREW_DOOR[1]) / 2, WALL_Y), (0, -1), 0.56, 0.14, 2.3, 'tk_crew', frame=False)
# A shelf with a coil of line and a brass lantern.
front.box((1.35, WALL_Y - 0.28, 1.5), (2.55, WALL_Y, 1.535), 'cj_wood1', skip='Y', tile=0.6)
front.ring((1.7, WALL_Y - 0.14, 1.535), (0, 0, 1), 0.13, 0.07, 0.07, (ROPE, ROPE))
front.ring((1.71, WALL_Y - 0.135, 1.605), (0, 0, 1), 0.115, 0.065, 0.05, ((176, 148, 98), (176, 148, 98)))
front.rod((2.25, WALL_Y - 0.14, 1.535), (2.25, WALL_Y - 0.14, 1.57), 0.08, sides=8, colour=BRASS)
front.rod((2.25, WALL_Y - 0.14, 1.57), (2.25, WALL_Y - 0.14, 1.75), 0.06, sides=8, colour=(250, 232, 170))
front.rod((2.25, WALL_Y - 0.14, 1.75), (2.25, WALL_Y - 0.14, 1.82), 0.085, end_radius=0.02, sides=8, colour=BRASS)
for k in range(4):
    x_, y_ = 2.25 + 0.066 * math.cos(k * math.pi / 2 + 0.4), WALL_Y - 0.14 + 0.066 * math.sin(k * math.pi / 2 + 0.4)
    front.rod((x_, y_, 1.55), (x_, y_, 1.76), 0.007, sides=4, caps=False, colour=(90, 70, 40))
front.ring((2.25, WALL_Y - 0.14, 1.87), (0, -1, 0), 0.05, 0.038, 0.012, (BRASS, BRASS), 8)
# A tall coat stand beside the door, with the Captain's spare oilskin.
front.rod((0.55, 0.55, 0), (0.55, 0.55, 0.03), 0.2, sides=10, colour=(50, 40, 34))
front.rod((0.55, 0.55, 0.03), (0.55, 0.55, 1.78), 0.025, 'cj_wood1', sides=6)
for a in range(4):
    end = (0.55 + 0.12 * math.cos(a * math.pi / 2), 0.55 + 0.12 * math.sin(a * math.pi / 2), 1.78)
    front.rod((0.55, 0.55, 1.68), end, 0.012, sides=4, colour=BRASS)
OILSKIN, SEAM = (236, 186, 34), (186, 140, 24)
# The coat hangs from the hook on the side of the door: shoulders, a skirt that widens, two sleeves and the sou'wester.
for z0, z1, w0, w1 in ((1.56, 1.66, 0.2, 0.09), (0.92, 1.56, 0.25, 0.2)):
    for side in (-1, 1):
        front.face([(0.68 + side * 0.055, 0.55 - w0, z0), (0.68 + side * 0.055, 0.55 + w0, z0), (0.68 + side * 0.045, 0.55 + w1, z1),
                    (0.68 + side * 0.045, 0.55 - w1, z1)], (side, 0, 0), 'tk_white', OILSKIN)
        edge = 0.55 + side
        front.face([(0.625, 0.55 + side * w0, z0), (0.735, 0.55 + side * w0, z0), (0.725, 0.55 + side * w1, z1),
                    (0.635, 0.55 + side * w1, z1)], (0, side, 0), 'tk_white', SEAM)
front.face([(0.625, 0.46, 1.66), (0.735, 0.46, 1.66), (0.725, 0.64, 1.66), (0.635, 0.64, 1.66)], (0, 0, 1), 'tk_white', SEAM)  # over the shoulders
for side in (-1, 1):
    front.rod((0.68, 0.55 + side * 0.19, 1.57), (0.69, 0.55 + side * 0.3, 1.04), 0.055, end_radius=0.045, sides=6, colour=OILSKIN)
front.box((0.736, 0.548, 0.92), (0.74, 0.556, 1.6), 'tk_white', colour=SEAM)
for k in range(3):
    front.box((0.736, 0.575, 1.1 + 0.18 * k), (0.744, 0.6, 1.125 + 0.18 * k), 'tk_white', colour=(50, 40, 34))
front.rod((0.55, 0.55, 1.77), (0.55, 0.55, 1.8), 0.17, sides=10, colour=OILSKIN)
front.rod((0.55, 0.55, 1.8), (0.55, 0.55, 1.9), 0.1, end_radius=0.055, sides=10, colour=OILSKIN)
front.stop((0.35, 0.35, 0), (0.84, 0.75, 1.8))
# A mat inside the door.
for low, high, colour in ((2.45, 3.82, (70, 52, 36)), (2.53, 3.74, (138, 108, 70))):
    lift = 0.008 if low < 2.5 else 0.012
    front.face([(low, 1.02 + lift * 6, lift), (high, 1.02 + lift * 6, lift), (high, 1.78 - lift * 6, lift), (low, 1.78 - lift * 6, lift)],
               (0, 0, 1), 'tk_coir', colour, 0.5)

on_wall(front, (1.3, WALL_Y), (0, -1), 1.5, 0.4, 2.75, 'tk_name')
# A string of signal flags from wall to wall, over the heads.
FLAGS = ((206, 52, 40), (240, 200, 50), (46, 86, 160), (238, 236, 228))
line = [np.array((X0 + (X1 - X0) * t, 2.9, 3.62 - 0.34 * 4 * t * (1 - t))) for t in np.linspace(0, 1, 27)]
for k, (a, b) in enumerate(zip(line, line[1:])):
    front.rod(a, b, 0.006, sides=3, caps=False, colour=(60, 50, 40))
    if k % 2 == 0:
        q = [a + (b - a) * 0.1, b - (b - a) * 0.1, (a + b) / 2 - (0, 0, 0.26)]
        for side in (-1, 1):
            front.face(q, (0, side, 0), 'tk_white', FLAGS[(k // 2) % 4])

# ---------------------------------------------------------------------------------------------------------------- the workshop
work = Mesh()
W0 = WALL_Y + 0.12
# The bench with the pump of the Little Ida in pieces on newspaper.
WX0, WX1, WY0, WT = 1.6, 4.3, BACK_Y - 0.72, 0.9
work.box((WX0, WY0, WT - 0.07), (WX1, BACK_Y, WT), 'cj_wood1', skip='Y', colour=(214, 196, 176), tile=0.9)
for x in (WX0 + 0.05, WX1 - 0.13):
    for y in (WY0 + 0.05, BACK_Y - 0.1):
        work.box((x, y, 0), (x + 0.08, y + 0.08, WT - 0.07), 'cj_wood1', skip='zZ', colour=DARK, tile=0.5)
work.box((WX0 + 0.1, WY0 + 0.1, 0.3), (WX1 - 0.1, BACK_Y - 0.05, 0.34), 'cj_wood1', colour=DARK, tile=0.8)
work.stop((WX0, WY0, 0), (WX1, BACK_Y, WT))
for x in (2.35, 2.8):
    work.face([(x, WY0 + 0.06, WT + 0.003), (x + 0.52, WY0 + 0.1, WT + 0.003 + (x > 2.5) * 0.002),
               (x + 0.48, WY0 + 0.52, WT + 0.003 + (x > 2.5) * 0.002), (x - 0.04, WY0 + 0.48, WT + 0.003)], (0, 0, 1), 'newspaper1',
              uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
IRON, RUSTY = (110, 112, 116), (150, 96, 62)
work.rod((2.5, WY0 + 0.3, WT + 0.01), (2.5, WY0 + 0.3, WT + 0.13), 0.13, 'metalic_64', sides=10, colour=IRON)  # the housing
work.ring((2.5, WY0 + 0.3, WT + 0.13), (0, 0, 1), 0.13, 0.095, 0.025, (IRON, IRON))
work.rod((2.63, WY0 + 0.3, WT + 0.07), (2.76, WY0 + 0.3, WT + 0.07), 0.038, 'metalic_64', colour=IRON)  # its spout
work.rod((2.98, WY0 + 0.24, WT + 0.01), (2.98, WY0 + 0.24, WT + 0.05), 0.03, sides=8, colour=(40, 40, 40))  # the torn impeller
for a in range(6):
    u = a * math.pi / 3 + (0.5 if a == 2 else 0)
    r = 0.045 if a == 4 else 0.085
    work.rod((2.98, WY0 + 0.24, WT + 0.03), (2.98 + r * math.cos(u), WY0 + 0.24 + r * math.sin(u), WT + 0.03), 0.012, sides=4, colour=(40, 40, 40))
work.ring((3.22, WY0 + 0.4, WT + 0.006), (0, 0, 1), 0.11, 0.085, 0.006, (RUSTY, RUSTY))  # the old gasket
work.rod((3.05, WY0 + 0.45, WT + 0.02), (3.2, WY0 + 0.2, WT + 0.02), 0.014, 'metalic_64', sides=5, colour=(190, 190, 195))  # the shaft
for k in range(6):
    x, y = 2.7 + 0.045 * k, WY0 + 0.08 + 0.015 * (k % 2)
    work.rod((x, y, WT + 0.005), (x, y, WT + 0.022), 0.012, sides=6, colour=IRON)
# A vice at the left end, a tin of grease, a rag, and a mug of cold coffee.
work.box((WX0 + 0.12, WY0 - 0.04, WT), (WX0 + 0.32, WY0 + 0.2, WT + 0.06), 'metalic_64', skip='z', colour=(70, 90, 110))
for y in (WY0 - 0.04, WY0 + 0.07):
    work.box((WX0 + 0.14, y, WT + 0.06), (WX0 + 0.3, y + 0.05, WT + 0.17), 'metalic_64', colour=(70, 90, 110))
work.rod((WX0 + 0.05, WY0 - 0.02, WT + 0.05), (WX0 + 0.4, WY0 - 0.06, WT + 0.05), 0.009, sides=4, colour=(180, 180, 186))
work.rod((3.55, WY0 + 0.45, WT), (3.55, WY0 + 0.45, WT + 0.08), 0.06, sides=10, colour=(170, 46, 38))
work.rod((3.8, WY0 + 0.22, WT), (3.8, WY0 + 0.22, WT + 0.09), 0.042, sides=10, colour=(226, 222, 208))
work.ring((3.85, WY0 + 0.22, WT + 0.045), (0, -1, 0), 0.03, 0.017, 0.012, ((226, 222, 208), (226, 222, 208)), 8)
for k, (dx, dy) in enumerate(((0, 0), (0.06, 0.03))):
    work.rod((4.02 + dx, WY0 + 0.3 + dy, WT), (4.02 + dx, WY0 + 0.3 + dy, WT + 0.045 - 0.01 * k), 0.09 - 0.02 * k, end_radius=0.03, sides=6,
             colour=(120, 70, 60))
# The tool board over the bench.
work.box((1.8, BACK_Y - 0.03, 1.25), (4.1, BACK_Y, 2.25), 'wall12', skip='Y', tile=0.8)
TOOL = (188, 190, 196)
for k in range(5):  # spanners, from small to large
    x, h = 1.98 + 0.13 * k, 0.24 + 0.06 * k
    work.box((x, BACK_Y - 0.045, 2.1 - h), (x + 0.028, BACK_Y - 0.03, 2.1), 'metalic_64', skip='Y', colour=TOOL)
    for z in (2.1 - h - 0.01, 2.1):
        work.ring((x + 0.014, BACK_Y - 0.03, z), (0, -1, 0), 0.036, 0.016, 0.015, (TOOL, TOOL), 8)
work.box((2.85, BACK_Y - 0.06, 1.6), (2.9, BACK_Y - 0.03, 2.05), 'cj_wood1', skip='Y', tile=0.4)  # a hammer
work.box((2.77, BACK_Y - 0.08, 2.0), (2.99, BACK_Y - 0.03, 2.09), 'metalic_64', skip='Y', colour=IRON)
work.face([(3.15, BACK_Y - 0.035, 1.65), (3.75, BACK_Y - 0.035, 1.78), (3.75, BACK_Y - 0.035, 1.93), (3.15, BACK_Y - 0.035, 1.93)],
          (0, -1, 0), 'metalic_64', TOOL)  # a saw
work.box((3.75, BACK_Y - 0.06, 1.7), (3.95, BACK_Y - 0.03, 1.96), 'cj_wood1', skip='Y', colour=DARK, tile=0.4)
# Life jackets on pegs along the left wall.
for k, y in enumerate((5.95, 6.45, 6.95, 7.45)):
    work.rod((X0, y + 0.18, 1.85), (X0 + 0.14, y + 0.18, 1.85), 0.014, sides=4, colour=DARK)
    for y0 in (y, y + 0.21):
        work.box((X0 + 0.04, y0, 1.22), (X0 + 0.17, y0 + 0.17, 1.72), 'tk_white', colour=ORANGE)
    work.box((X0 + 0.04, y + 0.1, 1.72), (X0 + 0.13, y + 0.28, 1.82), 'tk_white', colour=ORANGE)
    work.box((X0 + 0.171, y, 1.38), (X0 + 0.178, y + 0.38, 1.43), 'tk_white', colour=(40, 40, 44))
work.stop((X0, 5.95, 0), (X0 + 0.2, 7.85, 1.85))
# A spare outboard motor on its stand in the right corner.
OX, OY = 6.55, 7.85
for x in (OX - 0.3, OX + 0.24):
    work.box((x, OY - 0.3, 0), (x + 0.06, OY + 0.3, 0.06), 'cj_wood1', skip='z', colour=DARK)
    work.box((x, OY + 0.05, 0.06), (x + 0.06, OY + 0.11, 0.95), 'cj_wood1', skip='z', colour=DARK)
work.box((OX - 0.3, OY + 0.05, 0.85), (OX + 0.3, OY + 0.11, 0.95), 'cj_wood1', colour=DARK)
# the round cowl over the engine, with a light stripe, and the tiller that steers it
for z0, z1, r0, r1, colour in ((0.9, 1.0, 0.11, 0.17, (60, 84, 130)), (1.0, 1.2, 0.17, 0.17, (60, 84, 130)),
                               (1.2, 1.25, 0.175, 0.175, (200, 200, 204)), (1.25, 1.38, 0.17, 0.08, (60, 84, 130))):
    work.rod((OX, OY - 0.1, z0), (OX, OY - 0.1, z1), r0, 'metalic_64', sides=10, end_radius=r1, colour=colour)
work.rod((OX, OY - 0.25, 1.05), (OX - 0.02, OY - 0.55, 1.1), 0.02, 'metalic_64', sides=6, colour=(40, 40, 44))
work.rod((OX, OY - 0.04, 0.9), (OX, OY - 0.04, 0.22), 0.055, 'metalic_64', colour=(90, 92, 98))
work.rod((OX, OY - 0.14, 0.2), (OX, OY + 0.12, 0.2), 0.07, 'metalic_64', end_radius=0.02, colour=(90, 92, 98))
for a in range(3):
    u = a * 2 * math.pi / 3
    work.face([(OX, OY + 0.1, 0.2), (OX + 0.14 * math.cos(u - 0.35), OY + 0.12, 0.2 + 0.14 * math.sin(u - 0.35)),
               (OX + 0.14 * math.cos(u + 0.35), OY + 0.08, 0.2 + 0.14 * math.sin(u + 0.35))], (0, -1, 0), 'metalic_64', BRASS)
work.stop((OX - 0.35, OY - 0.35, 0), (OX + 0.35, OY + 0.35, 1.38))
# Coils of line, crates and a fuel drum.
for k, (x, y) in enumerate(((4.85, 7.9), (0.35, 7.9))):
    for i in range(3 - k):
        work.ring((x + 0.01 * i, y, 0.005 + 0.07 * i), (0, 0, 1), 0.28 - 0.015 * i, 0.13, 0.07,
                  (((196, 168, 116),) * 2) if i % 2 == 0 else (((174, 146, 98),) * 2))
    work.stop((x - 0.3, y - 0.3, 0), (x + 0.3, y + 0.3, 0.25))
work.rod((5.55, 7.9, 0), (5.55, 7.9, 0.88), 0.29, 'metalic_64', sides=12, colour=(170, 60, 44))
for z in (0.25, 0.62):
    work.ring((5.55, 7.9, z), (0, 0, 1), 0.305, 0.28, 0.03, (IRON, IRON))
work.stop((5.25, 7.6, 0), (5.85, 8.2, 0.9))
# The Captain's desk by the right wall: the ledger, the telephone and the bills. His chair stands before it.
TY0, TY1 = 5.9, 7.1
work.box((X1 - 0.65, TY0, 0.7), (X1, TY1, 0.75), 'cj_wood1', skip='X', tile=0.8)
for y in (TY0 + 0.02, TY1 - 0.34):
    work.box((X1 - 0.6, y, 0), (X1 - 0.02, y + 0.32, 0.7), 'cj_wood1', skip='Xz', colour=DARK, tile=0.7)
    for z in (0.2, 0.45):
        work.box((X1 - 0.62, y + 0.1, z), (X1 - 0.6, y + 0.22, z + 0.025), 'tk_white', skip='X', colour=BRASS)
work.stop((X1 - 0.65, TY0, 0), (X1, TY1, 0.75))
LX, LY = X1 - 0.45, 6.5
for dy, shade in ((-0.19, (232, 226, 206)), (0.0, (224, 218, 196))):
    work.box((LX - 0.13, LY + dy, 0.75), (LX + 0.13, LY + dy + 0.18, 0.775), 'tk_white', skip='z', colour=shade)
    for k in range(6):
        work.face([(LX - 0.1 + 0.035 * k, LY + dy + 0.02, 0.776), (LX - 0.092 + 0.035 * k, LY + dy + 0.02, 0.776),
                   (LX - 0.092 + 0.035 * k, LY + dy + 0.16, 0.776), (LX - 0.1 + 0.035 * k, LY + dy + 0.16, 0.776)], (0, 0, 1), 'tk_white', (70, 80, 110))
work.box((X1 - 0.28, 6.0, 0.75), (X1 - 0.08, 6.24, 0.82), 'tk_white', skip='z', colour=(60, 60, 64))
work.rod((X1 - 0.18, 6.0, 0.855), (X1 - 0.18, 6.24, 0.855), 0.025, colour=(30, 30, 32))
for y in (6.01, 6.19):
    work.box((X1 - 0.21, y, 0.82), (X1 - 0.15, y + 0.04, 0.86), 'tk_white', colour=(30, 30, 32))
for k in range(3):
    work.box((X1 - 0.34, 6.82 + 0.015 * k, 0.75 + 0.006 * k), (X1 - 0.1, 7.02 + 0.015 * k, 0.756 + 0.006 * k), 'tk_white', skip='z',
             colour=((236, 232, 214), (232, 190, 180), (240, 236, 220))[k])
on_wall(work, (X1, 6.5), (-1, 0), 0.9, 0.68, 1.6, 'tk_photo3')
# A shelf with a kettle and tins beside the door.
work.box((1.5, W0, 1.45), (3.1, W0 + 0.26, 1.485), 'cj_wood1', skip='y', tile=0.6)
work.rod((1.75, W0 + 0.13, 1.485), (1.75, W0 + 0.13, 1.66), 0.09, 'metalic_64', end_radius=0.065, sides=10, colour=(210, 212, 216))
work.rod((1.83, W0 + 0.13, 1.56), (1.94, W0 + 0.13, 1.65), 0.015, 'metalic_64', sides=5)
work.ring((1.75, W0 + 0.13, 1.66), (0, 1, 0), 0.075, 0.055, 0.02, ((30, 30, 32),) * 2, 10)
for k, x in enumerate((2.15, 2.35, 2.57, 2.82)):
    work.rod((x, W0 + 0.13, 1.485), (x, W0 + 0.13, 1.64 + 0.04 * (k % 2)), 0.07, sides=8,
             colour=((170, 46, 38), (60, 100, 140), (206, 188, 150), (80, 120, 80))[k])
    # A paper label around each tin, and its metal lid.
    top = 1.64 + 0.04 * (k % 2)
    work.rod((x, W0 + 0.13, 1.515), (x, W0 + 0.13, 1.59), 0.072, sides=8, caps=False, colour=(240, 232, 206))
    work.rod((x, W0 + 0.13, top), (x, W0 + 0.13, top + 0.012), 0.072, 'metalic_64', sides=8, colour=(200, 202, 206))

# A spare propeller and a coil of hose hang beside the tool board.
PX, PZ = 4.95, 1.85
work.rod((PX, BACK_Y, PZ), (PX, BACK_Y - 0.1, PZ), 0.06, 'metalic_64', sides=8, colour=BRASS)
for a in range(3):
    u = a * 2 * math.pi / 3 + 0.5
    blade = [(PX + r * math.cos(u + du), BACK_Y - y, PZ + r * math.sin(u + du))
             for r, du, y in ((0.05, -0.9, 0.05), (0.24, -0.72, 0.03), (0.34, -0.2, 0.05), (0.33, 0.3, 0.08), (0.2, 0.75, 0.08), (0.05, 0.9, 0.06))]
    work.face(blade, (0, -1, 0), 'metalic_64', BRASS)
work.ring((5.95, BACK_Y - 0.06, 1.75), (0, -1, 0), 0.27, 0.19, 0.05, ((40, 66, 60),) * 2, 14)
work.rod((5.95, BACK_Y, 2.01), (5.95, BACK_Y - 0.14, 2.01), 0.02, sides=5, colour=DARK)
# Shelves with tins and spare parts on the back wall, left of the tool board.
for z in (1.35, 1.75, 2.15):
    work.box((-0.1, BACK_Y - 0.26, z), (1.5, BACK_Y, z + 0.035), 'cj_wood1', skip='Y', tile=0.6)
    x_ = -0.02
    for k in range(6):
        kind = (k + int(z * 5)) % 3
        if kind == 0:
            work.rod((x_ + 0.08, BACK_Y - 0.13, z + 0.035), (x_ + 0.08, BACK_Y - 0.13, z + 0.2), 0.075, sides=8,
                     colour=((170, 46, 38), (60, 100, 140), (206, 188, 150), (80, 120, 80))[(k + int(z * 3)) % 4])
        elif kind == 1:
            work.box((x_, BACK_Y - 0.22, z + 0.035), (x_ + 0.19, BACK_Y - 0.03, z + 0.17), 'tk_white', skip='z', colour=(176, 140, 96))
        else:
            work.ring((x_ + 0.09, BACK_Y - 0.14, z + 0.035), (0, 0, 1), 0.085, 0.04, 0.06, ((60, 60, 64),) * 2, 10)
        x_ += 0.24
for x_ in (-0.1, 1.46):
    work.box((x_, BACK_Y - 0.26, 0), (x_ + 0.04, BACK_Y, 2.2), 'cj_wood1', skip='Yz', colour=DARK, tile=0.5)
work.stop((-0.1, BACK_Y - 0.28, 0), (1.5, BACK_Y, 2.2))
on_wall(work, (3.95, W0), (0, 1), 0.7, 0.53, 1.75, 'tk_photo2')

# ---------------------------------------------------------------------------------------------------------------- the lamps
lamps = Mesh()
for x, y in LAMPS:
    low, top = (3.08, CZ) if y < WALL_Y else (2.45, WCZ)
    lamps.rod((x, y, low + 0.22), (x, y, top), 0.012, sides=4, caps=False, colour=(40, 40, 40))
    lamps.rod((x, y, low), (x, y, low + 0.22), 0.24, end_radius=0.07, sides=10, caps=False, colour=(46, 98, 90))
    ring_ = [(x + 0.23 * math.cos(a), y + 0.23 * math.sin(a), low + 0.005) for a in np.arange(10) * math.pi / 5]
    lamps.face(ring_, (0, 0, -1), 'tk_white', (255, 240, 196), glow=True)
    lamps.face(ring_, (0, 0, 1), 'tk_white', (40, 70, 66))

# ---------------------------------------------------------------------------------------------------------------- the sign outside
outside = Mesh()
outside.box((0.0, -0.69, 4.2), (6.2, -0.64, 5.17), 'tk_white', skip='Y', colour=(34, 50, 80))
outside.face([(0.02, -0.694, 4.22), (6.18, -0.694, 4.22), (6.18, -0.694, 5.15), (0.02, -0.694, 5.15)], (0, -1, 0), 'tk_sign',
             uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.2)
made = outside.make()
made.outside, made.group = True, visible.Group.ALWAYS

front.make()
work.make()
lamps.make()
frames.make()
glass.make(flags=0x200004)

# ---------------------------------------------------------------------------------------------------------------- things of the game


def turn(degrees):
    a = math.radians(degrees)
    return np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])


def stand(number, x, y, z=0.0, yaw=0):
    """A model of the game, turned by `yaw` degrees in F, with the middle of its box over (x, y) and its lowest point at z."""
    thing = p.add(number, (0, 0, 0))
    thing.rows = turn(TURN + yaw) @ p.building.rows
    q = p.building.local(np.vstack([thing.world(part.v) for part in thing.parts]))
    q = (q - ORIGIN) @ F.T
    move = np.array((x, y, z)) - ((q.min(0) + q.max(0)) / 2 * (1, 1, 0) + (0, 0, q[:, 2].min()))
    at_ = (p.building.local(thing.position)[0] - ORIGIN) @ F.T + move
    thing.position = world(*at_)
    return thing


# A small table with two chairs by the right window. cj_donut_chair (2636) has its back towards +x.
TABLE = (5.55, 1.55)
stand(2635, *TABLE)
stand(2636, TABLE[0] - 0.72, TABLE[1], yaw=180)
stand(2636, TABLE[0] + 0.72, TABLE[1], yaw=0)
# The till of the clerk, with its keys towards him (they are on its +y side).
stand(2369, 4.35, 3.85, TOP, yaw=0)
# The Captain's chair before his desk, looking at it (+x).
stand(2636, X1 - 1.0, 6.5, yaw=180)

small = Mesh()
for dx in (-0.72, 0.72):
    small.stop((TABLE[0] + dx - 0.27, TABLE[1] - 0.27, 0), (TABLE[0] + dx + 0.27, TABLE[1] + 0.27, 0.5))
    small.stop((TABLE[0] + dx * 1.33 - 0.06, TABLE[1] - 0.27, 0.5), (TABLE[0] + dx * 1.33 + 0.06, TABLE[1] + 0.27, 1.2))
small.stop((X1 - 1.27, 6.23, 0), (X1 - 0.73, 6.77, 0.5))
small.stop((X1 - 1.33, 6.23, 0.5), (X1 - 1.19, 6.77, 1.2))
# Two paper cups and a leaflet on the table.
for dx, dy in ((-0.17, 0.1), (0.15, -0.12)):
    small.rod((TABLE[0] + dx, TABLE[1] + dy, 0.82), (TABLE[0] + dx, TABLE[1] + dy, 0.91), 0.032, end_radius=0.04, sides=8, colour=(236, 226, 206))
small.face([(TABLE[0] - 0.08, TABLE[1] - 0.05, 0.822), (TABLE[0] + 0.12, TABLE[1] + 0.02, 0.822), (TABLE[0] + 0.07, TABLE[1] + 0.16, 0.822),
            (TABLE[0] - 0.13, TABLE[1] + 0.09, 0.822)], (0, 0, 1), 'tk_card', uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
small.make()

# ---------------------------------------------------------------------------------------------------------------- doors
p.door('shop', local((HINGE_X, DOOR_Y, 0)), TURN, (-82, 90))
p.door('steel', local((CREW_DOOR[0] - 0.03, WALL_Y + 0.06, 0)), TURN, (-90, 90))

# ---------------------------------------------------------------------------------------------------------------- the building
# The painted panes and the painted door go, with everything of the building inside the rooms.
ROOM = ((X0 - 0.02, 0.3, -0.1), (X1 + 0.02, BACK_Y + 0.05, CZ + 0.02))
WINDOW_CUT = ((-0.21, -0.05, SILL - 0.004), (6.47, 1.2, HEAD - 0.004))
DOOR_CUT = ((2.33, 0.6, 0.02), (3.93, 1.2, HEAD - 0.01))  # its floor stays
parts = p.building.parts
for low, high in (WINDOW_CUT, DOOR_CUT):
    parts = [cut.part(q, low, high, F, ORIGIN) for q in parts]
solid = p.building.collision
for low, high in (((X0 - 0.02, 0.3, 0.02), ROOM[1]), ((-0.19, -0.35, 0.02), (6.45, 1.2, HEAD))):  # the floor of the recess stays
    solid = cut.collision(solid, low, high, F, ORIGIN)
p.change_building(parts, solid)
# A thin occluder of the game runs along the middle of the block, which is through our rooms. It would hide things behind it.
p.map_lines.append('NoOccluder=-1831.99, 1331.84, -51.1648')

AROUND = local((0, 0, 0))
for line in (GLASS_LEFT, GLASS_RIGHT):
    for a, b in zip(line, line[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        p.opening((-0.02, -0.04, SILL), (math.hypot(dx, dy) + 0.02, DEEP + 0.01, HEAD), axis=1,
                  degrees=TURN + math.degrees(math.atan2(dy, dx)), around=local((a[0], a[1], 0)))
p.opening((OPEN_X0, DOOR_Y - 0.04, -0.02), (OPEN_X1, DOOR_Y + 0.06, OPEN_TOP), axis=1, degrees=TURN, around=AROUND)
p.opening((OPEN_X0, DOOR_Y - 0.04, OPEN_TOP + 0.1), (OPEN_X1, DOOR_Y + 0.06, HEAD), axis=1, degrees=TURN, around=AROUND)

# ---------------------------------------------------------------------------------------------------------------- people
CLERK = (4.4, 4.62)  # Captain Lo, behind the counter, selling what he can
# (model, (x, y), height over a standing person, direction of the look, animation, what they do)
CROWD = [(188, (X0 + 0.34, 1.75), 0.36, (1, 0), 'INT_OFFICE, OFF_Sit_Read', 'a visitor on the bench, reading a leaflet, facing the chart'),
         (56, (TABLE[0] - 0.72, TABLE[1]), 0.35, (1, 0), 'INT_OFFICE, OFF_Sit_Drink', 'a woman at the table with her coffee, waiting for the four o\'clock')]
way = lambda q: '%.2f,%.2f,%.2f' % tuple(world(q[0], q[1], 1.0))
NODES = ((3.13, -1.5), (3.13, 1.4), (3.2, 2.8), (4.4, 3.0), (1.4, 3.0), (1.1, 4.2), (5.9, 2.9), (6.2, 3.7))
EXITS = ((-14.0, -1.8), (20.0, -1.8))
corners = np.array([world(x, y) for x in (X0, X1) for y in (0.2, BACK_Y)])
p.ini = '''[Indoor.SeaLegs]
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
Sky=4
Windows=1
''' % (*corners[:, :2].min(0), corners[0, 2] - 0.6, *corners[:, :2].max(0), corners[0, 2] + CZ + 0.3)
p.ini += '\n[Crowd.SeaLegs]\nCenter=%s\nRadius=45\n' % way((3.13, 3.0)) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %d\nPed%dAnim=%s\n' % (i + 1, model, *world(*at_, 1.0 + up), heading(*look), i + 1, anim)
    for i, (model, at_, up, look, anim, _) in enumerate(CROWD))
p.ini += '\n[Shop.SeaLegs]\nCenter=%s\nRadius=45\nPickRadius=30\nMax=2\nInterval=20,50\nClerk=210, %s, %d\nOutside=1\n' % (
    way((3.13, 3.0)), way(CLERK), heading(0, -1))
p.ini += ''.join('Exit%d=%s\n' % (i + 1, way(q)) for i, q in enumerate(EXITS))
p.ini += ''.join('Node%d=%s\n' % (i + 1, way(q)) for i, q in enumerate(NODES))
p.ini += 'Links=1-2,2-3,3-4,3-5,5-6,4-7,7-8\nSpot1=6, %d\nSpot2=7, %d\nSpot3=8, %d\nPay=4, %d\n' % (
    heading(-1, 0.2), heading(1, -0.4), heading(1, 0.6), heading(0, 1))

# ---------------------------------------------------------------------------------------------------------------- checks and pictures
p.street = world(3.13, -2.0, 1.0)
GOALS = {'inside the door': (3.13, 1.6), 'the counter': (4.4, 3.0), 'behind the counter': (4.4, 4.75), 'the bench': (0.4, 2.0),
         'the table': (5.55, 2.6), 'the model boat': (0.4, 4.2), 'the postcards': (6.2, 4.4), 'the workshop door': (0.65, 6.3),
         'the bench of the pump': (2.9, 7.0), 'the desk': (5.0, 6.5)}
p.goals = {name: world(*at_, 0.5) for name, at_ in GOALS.items()}
EYES = [world(x, y, 1.65) for x, y in ((3.13, 1.5), (3.13, 2.9), (1.0, 1.0), (1.2, 2.8), (1.3, 4.6), (5.6, 2.6), (6.0, 0.8), (4.4, 4.75),
                                       (2.3, 4.6), (6.4, 4.7), (0.65, 6.2), (3.0, 6.6), (5.0, 6.6), (6.0, 7.3), (1.0, 7.3))]


def views():
    folder = p.save()
    things = p.things()

    def eye(e, t, size=(1600, 1000), fov=75, **kw):
        return scene.picture(things, world(*e), world(*t), size, fov, **kw)

    shots = {'from_door': eye((3.13, 1.3, 1.65), (3.4, 5.0, 1.3), fov=95),
             'to_left': eye((5.6, 3.0, 1.9), (-0.7, 2.3, 1.0), fov=85),
             'to_right': eye((0.6, 3.0, 1.9), (7.0, 2.3, 1.0), fov=85),
             'to_street': eye((4.6, 4.9, 2.0), (2.2, 0.3, 1.2), fov=90),
             'counter': eye((2.0, 2.0, 1.9), (4.8, 4.6, 1.1), fov=70),
             'clerk': eye((6.6, 5.1, 2.1), (3.2, 3.6, 0.9), fov=85),
             'workshop': eye((-0.4, 5.8, 2.2), (5.0, 8.2, 0.8), fov=90),
             'desk': eye((2.5, 6.0, 2.0), (7.0, 7.2, 0.8), fov=80),
             'pump': eye((2.9, 6.9, 1.8), (2.9, 8.2, 0.95), fov=65),
             'street': eye((3.13, -10.0, 2.2), (3.13, 0.0, 2.4), fov=70),
             'street_left': eye((-6.0, -6.0, 2.2), (3.5, 0.5, 2.0), fov=70),
             'street_close': eye((4.8, -2.6, 1.8), (1.8, 1.5, 1.3), fov=80),
             'plan': eye((3.13, 4.2, 23.0), (3.13, 4.22, 0.0), fov=42, cut=world(0, 0, 2.9)[2]),
             'plan_solid': eye((3.13, 4.2, 23.0), (3.13, 4.22, 0.0), fov=42, cut=world(0, 0, 1.3)[2], collision=True)}
    for name, shot in shots.items():
        shot.save(os.path.join(folder, name + '.png'))
    progress = Image.new('RGB', (1600, 900))
    progress.paste(shots['street'].resize((800, 500)), (0, 0))
    progress.paste(shots['from_door'].resize((800, 500)), (800, 0))
    progress.paste(shots['plan'].resize((640, 400)), (0, 500))
    progress.paste(shots['to_left'].resize((640, 400)), (640, 500))
    progress.paste(shots['workshop'].resize((320, 200)), (1280, 500))
    progress.paste(shots['to_right'].resize((320, 200)), (1280, 700))
    progress.save(os.path.join(folder, 'progress.png'))


if __name__ == '__main__':
    for t in p.things():
        for part in t.parts:
            for m in part.materials:
                if m['texture']:
                    txd.image(t.archive, m['texture'])
    views()
    p.explain('sf_windos_11wall is still painted glass', 'the back of the whole block, behind the closed part of the building, not a wall of our rooms')
    problems = p.check(EYES)
    print('\n'.join(problems) or 'every check passed')
    print('clerk at world %s heading %d' % (way(CLERK), heading(0, -1)))
    for model, at_, up, look, anim, what in CROWD:
        print('ped %d %s at %s heading %d: %s' % (model, what, np.round(world(*at_, 1.0 + up), 2).tolist(), heading(*look), anim))
    for i, q in enumerate(NODES):
        print('node %d %s' % (i + 1, way(q)))
    for i, q in enumerate(EXITS):
        print('exit %d %s' % (i + 1, way(q)))
