"""Tony's Furniture in Angel Pine: a furniture store behind the painted front, with a double door and two shop windows.

Everything inside is laid out in the frame F of the front wall: x goes along the front from its left end, y goes into the
shop, z is the height above the floor. The wall is turned 1.4 degrees against the frame of the building, so F is turned too.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import checks
import col
import cut
import dff
import pictures
import scene
from place import Place
import sets

p = Place('TonysFurniture', 'wtown_bits2_05', (-2150, -2360), 12220, shared=True, after='BarberAngelPine')

# The front wall with the sign, measured: it runs from (-6.852, -24.297) to (1.141, -24.102) in the frame of the building.
ORIGIN = np.array((-6.852, -24.297, -3.48))  # the floor, 12 cm above the pavement
TURN = np.arctan2(0.195, 7.993)


def turn(a):
    return np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]])


F = turn(TURN)  # rows: model_point = f @ F + ORIGIN
F_ROWS = F @ p.building.rows


def local(f):
    """From F to the frame of the building."""
    return np.asarray(f, float) @ F + ORIGIN


def world(f):
    return p.world(local(f))[0]


def heading_of(degrees):
    """A direction in F as a facing of kit/sets.py, which counts in the frame of the building."""
    x, y = (np.array((np.cos(np.radians(degrees)), np.sin(np.radians(degrees)), 0)) @ F)[:2]
    return float(np.degrees(np.arctan2(y, x)))


# Sizes of the room and of the openings, in F.
LEFT, RIGHT, FRONT, BACK, CEILING = 0.1, 7.9, 0.25, 11.0, 3.25
DOOR = ((2.44, 0.0), (5.38, 2.39))  # (x, z) low and high, 3 cm inside the two doors. The painted doorway is 2.50 to 5.31.
WINDOWS = (((0.55, 0.17), (1.99, 2.22)), ((5.76, 0.17), (7.2, 2.22)))  # the painted shop windows
TRANSOM = ((0.86, 2.55), (7.15, 3.11))  # the painted window above the door and the shop windows
PANES = [(WINDOWS[0], (1.41,)), (WINDOWS[1], (6.37,)), (TRANSOM, (2.42, 5.55))]  # each with its painted posts
GLASS_Y = 0.06

# ---------------------------------------------------------------------------------------------------------------- textures
for archive, name in (('templae2land', 'mp_furn_floor'), ('templae2land', 'ceiling_256'), ('templae2land', 'chipboard_256128'),
                      ('contachou1_lae2', 'mp_apt1_woodpanel'), ('contachou1_lae2', 'ah_whtcorn'), ('contachou1_lae2', 'cj_wood1'),
                      ('templae2land', 'comptwall10'), ('contachou1_lae2', 'metalic_64'), ('contachou1_lae2', 'ah_picture2'),
                      ('contachou1_lae2', 'cj_painting18'), ('contachou1_lae2', 'ab_rug'), ('contachou1_lae2', 'ah_bantisto'),
                      ('contachou1_lae2', 'cj_floral'), ('contachou1_lae2', 'kb_lightshade'), ('contachou1_lae2', 'cj_black_metal')):
    p.texture(name, like=(archive, name))
sets.glass(p)
p.texture('white', Image.new('RGB', (16, 16), (245, 245, 242)), plain=True)

INK, RED, BLUE, PAPER = (35, 30, 28), (170, 35, 30), (25, 45, 105), (232, 224, 200)


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def paper(size, colour=PAPER, seed=1):
    """A sheet of worn paper."""
    noise = np.random.default_rng(seed).normal(0, 5, (size[1], size[0], 1))
    return Image.fromarray(np.clip(np.array(colour, float) + noise, 0, 255).astype(np.uint8))


def lines(picture, box, rows):
    """rows: (text, size, colour, font), centred in the box, one under the other and spread over its height."""
    d = ImageDraw.Draw(picture)
    x0, y0, x1, y1 = box
    faces = [font(size, name) for _, size, _, name in rows]
    heights = [f.getbbox('Ag$')[3] for f in faces]
    gap = (y1 - y0 - sum(heights)) / (len(rows) + 1)
    assert gap >= 0, 'too many lines for the box: %s' % (rows,)
    y = y0 + gap
    for (text, size, colour, _), f, h in zip(rows, faces, heights):
        width = d.textlength(text, font=f)
        assert width <= 0.9 * (x1 - x0), 'wider than its sign: %s' % text
        d.text(((x0 + x1 - width) / 2, y), text, font=f, fill=colour)
        y += h + gap
    return picture


# Price cards, 4 by 4 in one picture.
PRICES = [('SOFA', '$249'), ('ARMCHAIR', '$89'), ('DINING SET', '$199'), ('BED', '$179'), ('TV UNIT', '$129'), ('WARDROBE', '$149'),
          ('TABLE', '$39'), ('LAMP', '$14'), ('RUG', '$45'), ('MATTRESS', '$59'), ('DRESSER', '$99'), ('CHAIR', '$19')]
cards = paper((1024, 1024))
for i, (what, price) in enumerate(PRICES):
    x, y = 256 * (i % 4), 256 * (i // 4)
    ImageDraw.Draw(cards).rectangle([x + 8, y + 8, x + 247, y + 247], outline=RED, width=8)
    lines(cards, (x, y, x + 256, y + 256), [(what, 36, INK, 'arialbd'), (price, 108, RED, 'impact')])
p.texture('tf_cards', cards)

# Signs and papers, one picture for each. One of them jokes, and one line of another.
sale = paper((512, 256), (238, 205, 60), 2)
lines(sale, (0, 0, 512, 256), [('SALE', 128, RED, 'impact'), ('ALL FLOOR MODELS', 40, INK, 'arialbd')])
p.texture('tf_sale', sale)
banner = paper((1024, 256), (228, 214, 178), 3)
lines(banner, (0, 0, 1024, 256), [("Tony's FURNITURE", 80, RED, 'georgiab'), ('Family owned since 1971', 52, BLUE, 'arialbd')])
p.texture('tf_banner', banner)
credit = paper((512, 512), PAPER, 4)
lines(credit, (0, 0, 512, 512), [('NEED CREDIT?', 70, RED, 'impact'), ('Small weekly', 52, INK, 'arialbd'), ('payments.', 52, INK, 'arialbd'),
                                 ('Ask at the counter.', 40, INK, 'arialbd')])
p.texture('tf_credit', credit)
prices = paper((512, 512), PAPER, 5)
lines(prices, (0, 0, 512, 512), [('DELIVERY', 76, BLUE, 'impact'), ('Angel Pine ...... $15', 34, INK, 'courbd'), ('Whetstone ....... $25', 34, INK, 'courbd'),
                                 ('Mount Chiliad ... $80', 34, INK, 'courbd'), ('Los Santos ....... NO', 34, INK, 'courbd')])
p.texture('tf_delivery', prices)
rules = paper((512, 256), (240, 238, 228), 6)
lines(rules, (0, 0, 512, 256), [('PLEASE DO NOT', 52, INK, 'impact'), ('SLEEP ON THE BEDS', 52, RED, 'impact'), ('Ask us to show you a mattress', 30, INK, 'arialbi')])
p.texture('tf_beds', rules)
krose = paper((512, 512), (170, 110, 55), 7)
lines(krose, (0, 0, 512, 512), [('K-ROSE', 132, (245, 230, 190), 'impact'), ('COUNTRY MUSIC', 48, INK, 'georgiab'), ('for country people', 44, INK, 'georgiab'),
                                ('Heard all day at Tony\'s', 34, (245, 230, 190), 'arialbd')])
p.texture('tf_krose', krose)
calendar = paper((256, 512), (238, 236, 226), 8)
d = ImageDraw.Draw(calendar)
# The photo takes 12 s to render, so it is kept. Delete the file to take it again.
PHOTO = os.path.join(os.path.dirname(__file__), '..', 'out', 'TonysFurniture', 'calendar.png')
if not os.path.exists(PHOTO):
    os.makedirs(os.path.dirname(PHOTO), exist_ok=True)
    pictures.photo((-2215, -2200, 75), (-2110, -2420, 30), (240, 165), radius=260).save(PHOTO)
calendar.paste(Image.open(PHOTO), (8, 8))
lines(calendar, (0, 190, 256, 260), [('JUNE 1992', 26, RED, 'arialbd')])
for i in range(30):
    d.text((18 + 32 * ((i + 1) % 7), 290 + 34 * ((i + 1) // 7)), str(i + 1), font=font(20, 'arialbd'), fill=INK)
p.texture('tf_calendar', calendar)

# ---------------------------------------------------------------------------------------------------------------- meshes


class Mesh:
    """Flat faces in F, each with a texture and a shade. `solid` faces also go into the collision."""

    def __init__(self):
        self.faces = []  # (four points, four texture points, texture, colour, light factors, solid)

    def quad(self, points, uv, texture, colour=(255, 255, 255), light=1.0, solid=False):
        """points go counter-clockwise as seen from the front."""
        self.faces.append((np.array(points, float), np.array(uv, float), texture, tuple(colour), np.broadcast_to(light, 4).astype(float), solid))

    def wall(self, corner, along, up, texture, uv=None, **kw):
        """A rectangle from `corner`, spanned by the edges `along` and `up`. Its front is along x up."""
        c, a, b = np.array(corner, float), np.array(along, float), np.array(up, float)
        if uv is None:
            u, v = np.linalg.norm(a), np.linalg.norm(b)
            uv = (0, 0, u, v)
        u0, v0, u1, v1 = uv
        self.quad([c, c + a, c + a + b, c + b], [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], texture, **kw)

    def box(self, centre, size, texture, yaw=0, scale=1.0, bottom=True, **kw):
        """A closed box, or one without its bottom when nobody can see that. size is along its own x, y, z. yaw turns it counter-clockwise, in degrees."""
        h = np.array(size, float) / 2
        r = turn(np.radians(yaw))
        for axis in range(3):
            for sign in (1, -1):
                n = np.zeros(3)
                n[axis] = sign
                if axis == 2 and sign < 0 and not bottom:
                    continue
                up = np.array((0, 0, 1.0)) if axis < 2 else np.array((0, 1.0, 0))
                right = np.cross(up, n)
                w, t = abs(right) @ h, abs(up) @ h
                c = n * h - right * w - up * t
                self.wall(c @ r + centre, 2 * w * right @ r, 2 * t * up @ r, texture, uv=(0, 0, 2 * w * scale, 2 * t * scale), **kw)

    def cylinder(self, start, end, radius, texture, sides=10, end_radius=None, caps=True, inside=False, **kw):
        start, end = np.array(start, float), np.array(end, float)
        axis = (end - start) / np.linalg.norm(end - start)
        x = np.cross(axis, (0, 0, 1.0) if abs(axis[2]) < 0.9 else (1.0, 0, 0))
        x /= np.linalg.norm(x)
        y = np.cross(axis, x)
        r1 = radius if end_radius is None else end_radius
        ring = [x * np.cos(a) + y * np.sin(a) for a in np.linspace(0, 2 * np.pi, sides + 1)]
        for i in range(sides):
            a, b = ring[i], ring[i + 1]
            points = [start + a * radius, start + b * radius, end + b * r1, end + a * r1]
            uv = [(i / sides * 2, 1), ((i + 1) / sides * 2, 1), ((i + 1) / sides * 2, 0), (i / sides * 2, 0)]
            self.quad(points, uv, texture, **kw)
            if inside:
                self.quad(points[::-1], uv[::-1], texture, **kw)
            if caps:
                for centre, rr, pts in ((start, radius, (b, a)), (end, r1, (a, b))):
                    self.quad([centre, centre + pts[0] * rr, centre + pts[1] * rr, centre], [(.5, .5), (0, 0), (1, 0), (.5, .5)], texture, **kw)

    def parts(self, day, night):
        v, t, mat, uv, normal, shade_day, shade_night, materials, keys = [], [], [], [], [], [], [], [], {}
        solid_v, solid_t = [], []
        for points, q_uv, texture, colour, light, solid in self.faces:
            key = (texture, colour)
            if key not in keys:
                keys[key] = len(materials)
                materials.append(dff.material(texture, colour=colour + (255,)))
            base = len(v)
            v += list(points)
            uv += list(q_uv)
            n = np.cross(points[1] - points[0], points[2] - points[0]) + np.cross(points[2] - points[0], points[3] - points[0])
            normal += [n / (np.linalg.norm(n) + 1e-12)] * 4
            for k in light:
                shade_day.append([min(255, day * k)] * 3 + [255])
                shade_night.append([min(255, night * k)] * 3 + [255])
            for tri in ((0, 1, 2), (0, 2, 3)):
                a, b, c = points[list(tri)]
                if np.linalg.norm(np.cross(b - a, c - a)) < 1e-6:
                    continue
                t.append([base + i for i in tri])
                mat.append(keys[key])
                if solid:
                    solid_t.append([len(solid_v) + i for i in range(3)])
                    solid_v += [a, b, c]
        part = dff.Part(v, t, mat, materials, uv, np.array(normal), np.array(shade_day, np.uint8), np.array(shade_night, np.uint8), 'tonys')
        c = None
        if solid_t:
            c = col.Collision('new', 0)
            surface = int(p.original.collision.mat[0]) if len(p.original.collision.mat) else 0
            c.add_faces(np.array(solid_v), np.array(solid_t), surface)
        return [part], c


def make(mesh, day=162, night=145):
    parts, collision = mesh.parts(day, night)
    thing = p.make(parts, ORIGIN, collision, rows=F_ROWS)
    return thing


# ---------------------------------------------------------------------------------------------------------------- the room
shell = Mesh()


def panel(a, b, z0, z1, place, facing_along):
    """A piece of wall between the heights z0 and z1: wooden panels up to 1 m, wallpaper above. place(s) is the point of the wall
    at s metres along it. It is darker close to the floor and in the upper corners."""
    cuts = [z for z in (0, 0.35, 1.0, 2.9, CEILING) if z0 < z < z1]
    zs = [z0] + cuts + [z1]
    shade = lambda z: float(np.interp(z, (0, 0.35, 1.0, 2.9, CEILING), (0.72, 0.95, 1.0, 1.0, 0.85)))
    v = lambda z: float(np.interp(z, (0, 1.0, CEILING), (0.99, 0.56, 0.02)))
    for low, high in zip(zs, zs[1:]):
        points = [place(a) + (0, 0, low), place(b) + (0, 0, low), place(b) + (0, 0, high), place(a) + (0, 0, high)]
        uv = [(a * facing_along, v(low)), (b * facing_along, v(low)), (b * facing_along, v(high)), (a * facing_along, v(high))]
        shell.quad(points, uv, 'mp_apt1_woodpanel', light=[shade(low), shade(low), shade(high), shade(high)], solid=True)


# Left, back, right and front wall. The front wall has the holes for the door and the two windows.
panel(FRONT, BACK, 0, CEILING, lambda s: np.array((LEFT, s, 0)), 0.625)
panel(LEFT, RIGHT, 0, CEILING, lambda s: np.array((s, BACK, 0)), 0.625)
panel(-BACK, -FRONT, 0, CEILING, lambda s: np.array((RIGHT, -s, 0)), 0.625)
HOLES = [DOOR] + [window for window, _ in PANES]
xs = sorted({LEFT, RIGHT} | {h[i][0] for h in HOLES for i in (0, 1)})
zs = sorted({0, CEILING} | {h[i][1] for h in HOLES for i in (0, 1)})
for x0, x1 in zip(xs, xs[1:]):
    for z0, z1 in zip(zs, zs[1:]):
        middle = ((x0 + x1) / 2, (z0 + z1) / 2)
        if not any(h[0][0] < middle[0] < h[1][0] and h[0][1] < middle[1] < h[1][1] for h in HOLES):
            panel(-x1, -x0, z0, z1, lambda s: np.array((-s, FRONT, 0)), 0.625)

# Floor and ceiling in squares, darker along the walls.
for x0, x1 in zip((LEFT, 0.7, 4.0, 7.3), (0.7, 4.0, 7.3, RIGHT)):
    for y0, y1 in zip((FRONT, 0.9, 5.6, 10.4), (0.9, 5.6, 10.4, BACK)):
        near = lambda x, y: 0.8 if x in (LEFT, RIGHT) or y in (FRONT, BACK) else 1.0
        corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        shell.quad([(x, y, 0) for x, y in corners], [(x / 2.2, y / 2.2) for x, y in corners], 'mp_furn_floor',
                   light=[near(x, y) for x, y in corners], solid=True)
        shell.quad([(x, y, CEILING) for x, y in corners[::-1]], [(x / 1.2, y / 1.2) for x, y in corners[::-1]], 'ceiling_256',
                   light=[near(x, y) for x, y in corners[::-1]], solid=True)

# The insides of the openings, from the outer face of the wall (y = 0) to the inner wall.
for (x0, z0), (x1, z1) in HOLES:
    height, width = z1 - z0, x1 - x0
    shell.wall((x0, 0, z0), (0, FRONT, 0), (0, 0, height), 'comptwall10', light=0.8, solid=True)
    shell.wall((x1, FRONT, z0), (0, -FRONT, 0), (0, 0, height), 'comptwall10', light=0.8, solid=True)
    shell.wall((x0, FRONT, z1), (width, 0, 0), (0, -FRONT, 0), 'comptwall10', light=0.75, solid=True)
    shell.wall((x0, 0, z0), (width, 0, 0), (0, FRONT, 0), 'cj_wood1', light=0.85, solid=True)

# A stone step under the doors, down to the pavement. Without it the bottom of the painted doorway stays under them.
shell.wall((DOOR[0][0], 0.022, -0.2), (DOOR[1][0] - DOOR[0][0], 0, 0), (0, 0, 0.2), 'comptwall10', light=0.6, solid=True)

# Wooden rail on top of the panels and a white moulding under the ceiling.
for centre, size in (((LEFT + 0.015, (FRONT + BACK) / 2, 0), (0.03, BACK - FRONT, 0)), ((RIGHT - 0.015, (FRONT + BACK) / 2, 0), (0.03, BACK - FRONT, 0)),
                     (((LEFT + RIGHT) / 2, BACK - 0.015, 0), (RIGHT - LEFT, 0.03, 0))):
    shell.box((centre[0], centre[1], 1.0), (size[0], size[1], 0.05), 'cj_wood1', light=0.75)
    shell.box((centre[0], centre[1], CEILING - 0.06), (size[0] + 0.05 * (size[0] < 1), size[1] + 0.05 * (size[1] < 1), 0.12), 'ah_whtcorn')
shell.box(((LEFT + RIGHT) / 2, FRONT + 0.025, CEILING - 0.06), (RIGHT - LEFT, 0.05, 0.12), 'ah_whtcorn')
# A wooden casing around the door and the windows, inside.
for (x0, z0), (x1, z1) in HOLES:
    for x in (x0 - 0.035, x1 + 0.035):
        shell.box((x, FRONT + 0.012, (z0 + z1) / 2), (0.07, 0.024, z1 - z0), 'cj_wood1', light=0.7)
    shell.box(((x0 + x1) / 2, FRONT + 0.012, z1 + 0.035), (x1 - x0 + 0.14, 0.024, 0.07), 'cj_wood1', light=0.7)
    if z0 > 0:
        shell.box(((x0 + x1) / 2, FRONT + 0.04, z0 - 0.02), (x1 - x0 + 0.14, 0.08, 0.04), 'cj_wood1', light=0.9)
make(shell)

# The glass of the windows with its thin metal frame. The pane is solid, so nobody walks through it.
glass = Mesh()
for ((x0, z0), (x1, z1)), posts in PANES:
    w, h = x1 - x0, z1 - z0
    glass.wall((x0, GLASS_Y, z0), (w, 0, 0), (0, 0, h), 'a51_glass', uv=(0, 0, 1, 1), colour=(200, 200, 200), solid=True)
    for x, width in [(x0 + 0.02, 0.04), (x1 - 0.02, 0.04)] + [(x, 0.035) for x in posts]:
        glass.box((x, GLASS_Y, (z0 + z1) / 2), (width, 0.045, h), 'metalic_64', light=0.8)
    for z in (z0 + 0.02, z1 - 0.02):
        glass.box(((x0 + x1) / 2, GLASS_Y, z), (w, 0.04, 0.04), 'metalic_64', light=0.8)
make(glass).flags = 0x200004  # seen from both sides, and drawn last

# ---------------------------------------------------------------------------------------------------------------- furniture
# Model numbers of the game. The large ones are only drawn from 30 m, so people would see them appear through the windows.
# They get a model of ours, which is drawn from 100 m.
TV_UNIT, BED_A, BED_B, COUNTER = 2296, 1701, 1794, 2368
LARGE = (TV_UNIT, BED_A, BED_B, COUNTER)
copies = {}
placed = []  # (what, low, high) in F, to find things that stand in each other


def furniture(number, x, y, yaw=0, z=0.0):
    """Put a model of the game with the middle of its footprint at (x, y) and its lowest point at height z. The models face -y
    at yaw 0."""
    name, archive = assets.models()[number][:2]
    thing = scene.Thing(name, archive, (0, 0, 0), number=number)
    v = np.vstack([q.v for q in thing.parts]) @ turn(np.radians(yaw))
    low, high = v.min(0), v.max(0)
    at = np.array((x - (low[0] + high[0]) / 2, y - (low[1] + high[1]) / 2, z - low[2]))
    thing.position, thing.rows = world(at), turn(np.radians(yaw)) @ F_ROWS
    if number in LARGE:
        if number in copies:
            first = copies[number]
            thing.number, thing.name, thing.flags, thing.collision = first.number, first.name, first.flags, first.collision
        else:
            copies[number] = p.model(thing)
    p.room.append(thing)
    placed.append((name, low + at, high + at))
    return high[2] - low[2]


# Window on the left: a living room, as people would have it at home.
furniture(2833, 1.75, 2.05, 90, 0.005)
furniture(1713, 0.66, 2.05, 90)  # black couch along the left wall
furniture(2346, 1.75, 2.05, 90)  # coffee table
furniture(1704, 1.55, 3.9, 0)  # armchair
# Window on the right: an armchair, a small table and a lamp.
furniture(1735, 6.95, 0.83, -20)
furniture(2331, 6.05, 0.7, 0)
# The counter beside the door, with the till and the seller's chair.
counter_top = furniture(COUNTER, 6.3, 2.85, 90)  # its shelves face the seller
furniture(2369, 6.33, 2.05, -90, counter_top)  # the keys face the seller
furniture(1714, 7.35, 2.7, -90)
# Dining room, left.
furniture(2834, 1.5, 5.65, 90, 0.005)
table_top = furniture(2747, 1.5, 5.65, 90)
# The front of this chair is -x, not -y like the rest.
for x, y, yaw in ((0.82, 5.3, 180), (0.82, 6.0, 180), (2.18, 5.3, 0), (2.18, 6.0, 0)):
    furniture(2120, x, y, yaw)
furniture(2244, 1.5, 5.65, 0, table_top)
# Television corner, right.
furniture(TV_UNIT, 7.48, 6.65, -90)
furniture(2835, 5.95, 6.5, 90, 0.005)
furniture(1708, 5.65, 6.5, 90)  # armchair that faces the television
# Bedroom, back left.
furniture(2817, 2.0, 8.35, 0, 0.005)
furniture(BED_A, 2.0, 9.72, 0)
for x in (0.55, 3.38):
    furniture(2328, x, 10.58, 0)
# Second bedroom, back middle and right.
furniture(BED_B, 5.0, 9.75, 0)

# ---------------------------------------------------------------------------------------------------------------- our own things
things = Mesh()


def card(number, x, y, z, yaw=0, size=0.2):
    """A folded price card that stands on something."""
    u, v = (number % 4) / 4, (number // 4) / 4
    r = turn(np.radians(yaw))
    w, h, lean = size / 2, size * 0.8, size * 0.22
    at = np.array((x, y, z))
    front = [np.array(q) @ r + at for q in ((-w, -lean, 0), (w, -lean, 0), (w, 0, h), (-w, 0, h))]
    back = [np.array(q) @ r + at for q in ((w, lean, 0), (-w, lean, 0), (-w, 0, h), (w, 0, h))]
    uv = [(u, v + 0.25), (u + 0.25, v + 0.25), (u + 0.25, v), (u, v)]
    things.quad(front, uv, 'tf_cards', light=1.05, solid=True)
    things.quad(back, uv, 'tf_cards', light=0.95, solid=True)


def stand(number, x, y, yaw=0):
    """A price card on a metal foot, on the floor."""
    things.box((x, y, 0.01), (0.2, 0.2, 0.02), 'cj_black_metal', yaw, solid=True)
    things.cylinder((x, y, 0.02), (x, y, 0.78), 0.012, 'metalic_64', 6, solid=True)
    things.box((x, y, 0.79), (0.26, 0.12, 0.02), 'cj_wood1', yaw, solid=True)
    card(number, x, y, 0.8, yaw, 0.24)


def paper_on_wall(texture, centre, width, height, facing, frame=True, uv=(0, 0, 1, 1)):
    """A sign or picture on a wall. facing: the direction it looks to, as 'x', '-x', 'y' or '-y'."""
    n = {'x': (1, 0, 0), '-x': (-1, 0, 0), 'y': (0, 1, 0), '-y': (0, -1, 0)}[facing]
    n = np.array(n, float)
    right = np.cross((0, 0, 1.0), n)
    centre = np.array(centre, float) + n * 0.03
    things.wall(centre - right * width / 2 - (0, 0, height / 2), right * width, (0, 0, height), texture, uv=uv, light=1.05)
    size = lambda along, deep, tall: tuple(abs(right) * along + abs(n) * deep + np.array((0, 0, tall)))
    if frame:
        for side in (-1, 1):
            things.box(centre + side * right * (width / 2 + 0.02) - n * 0.008, size(0.04, 0.03, height + 0.08), 'cj_wood1', light=0.6)
            things.box(centre + (0, 0, side * (height / 2 + 0.02)) - n * 0.008, size(width, 0.03, 0.04), 'cj_wood1', light=0.6)


def table_lamp(x, y, z):
    things.cylinder((x, y, z), (x, y, z + 0.03), 0.09, 'cj_black_metal', 8, solid=True)
    things.cylinder((x, y, z + 0.03), (x, y, z + 0.28), 0.028, 'cj_wood1', 8, solid=True)
    things.cylinder((x, y, z + 0.26), (x, y, z + 0.48), 0.17, 'kb_lightshade', 12, end_radius=0.1, caps=False, inside=True, light=1.3, solid=True)


def floor_lamp(x, y):
    things.cylinder((x, y, 0), (x, y, 0.03), 0.16, 'cj_black_metal', 10, solid=True)
    things.cylinder((x, y, 0.03), (x, y, 1.45), 0.018, 'metalic_64', 6, solid=True)
    things.cylinder((x, y, 1.38), (x, y, 1.7), 0.24, 'kb_lightshade', 12, end_radius=0.15, caps=False, inside=True, light=1.3, solid=True)


def ceiling_lamp(x, y):
    things.cylinder((x, y, CEILING - 0.03), (x, y, CEILING), 0.07, 'cj_black_metal', 8)
    things.cylinder((x, y, CEILING - 0.45), (x, y, CEILING - 0.02), 0.008, 'cj_black_metal', 4, caps=False)
    things.cylinder((x, y, CEILING - 0.66), (x, y, CEILING - 0.44), 0.27, 'kb_lightshade', 14, end_radius=0.08, caps=False, inside=True, light=1.3)
    things.cylinder((x, y, CEILING - 0.66), (x, y, CEILING - 0.56), 0.055, 'white', 8, colour=(255, 240, 190), light=1.5)


for x in (1.7, 6.1):
    for y in (2.0, 5.8, 9.4):
        ceiling_lamp(x, y)
floor_lamp(0.42, 0.62)
table_lamp(6.05, 0.7, 0.67)
for x in (0.55, 3.38):
    table_lamp(x, 10.6, 0.75)

# Price cards, on the things or beside them.
card(0, 0.75, 1.5, 0.47, 90)  # couch
card(6, 1.75, 2.35, 0.5, 20)  # coffee table
stand(1, 2.35, 3.6, 15)  # armchair
card(2, 1.5, 5.2, table_top, 0)  # dining set
stand(4, 6.8, 7.75, -30)  # television unit
stand(3, 3.2, 8.3, 10)  # bed
card(3, 5.0, 9.2, 0.72, -10)
stand(5, 0.98, 7.05, 30)  # wardrobe
card(7, 6.05, 0.5, 0.67, -10, 0.16)

# The window signs, on two thin chains behind the glass.
for x in (1.0, 6.75):
    z = 1.85
    for side, order in ((1, 1), (-1, -1)):
        things.wall((x - 0.33 * order, 0.14 + 0.004 * side, z - 0.17), (0.66 * order, 0, 0), (0, 0, 0.34), 'tf_sale', uv=(0, 0, 1, 1), light=1.1)
    for dx in (-0.28, 0.28):
        things.cylinder((x + dx, 0.14, z + 0.17), (x + dx, 0.14, 2.22), 0.005, 'metalic_64', 4, caps=False)

paper_on_wall('tf_banner', (3.9, BACK, 2.62), 3.4, 0.85, '-y')
paper_on_wall('tf_beds', (2.0, BACK, 1.55), 0.8, 0.4, '-y')
paper_on_wall('cj_painting18', (5.25, BACK, 1.75), 0.7, 0.7, '-y', False)
paper_on_wall('ah_picture2', (LEFT, 2.05, 1.85), 0.7, 0.7, 'x', False)
paper_on_wall('cj_painting18', (LEFT, 5.65, 1.85), 0.75, 0.75, 'x', False)
paper_on_wall('tf_krose', (LEFT, 4.0, 1.9), 0.65, 0.65, 'x')
paper_on_wall('tf_credit', (RIGHT, 2.25, 2.0), 0.9, 0.9, '-x')
paper_on_wall('tf_delivery', (RIGHT, 3.45, 1.85), 0.7, 0.7, '-x')
paper_on_wall('tf_calendar', (RIGHT, 4.45, 2.15), 0.34, 0.66, '-x', False)

# On the counter: a telephone with a cord, the order book and a mug.
sets.telephone(p, local((6.3, 3.1, counter_top)), heading_of(0))  # its keys are towards the seller
things.box((6.25, 3.6, counter_top + 0.015), (0.24, 0.32, 0.03), 'white', 8, colour=(235, 230, 205))
things.box((6.25, 3.6, counter_top + 0.033), (0.02, 0.3, 0.006), 'cj_black_metal', 30)
sets.cup(p, local((6.1, 2.65, counter_top)), heading_of(90), mug=True, colour=(60, 90, 150))


# A wardrobe with two doors against the left wall. The wardrobes of the game are plain blocks on every side.
def wardrobe(x, y, width=1.6, depth=0.58, height=2.1):
    front = x + depth / 2
    things.box((x, y, height / 2 + 0.04), (depth, width, height - 0.08), 'cj_wood1', light=0.85, solid=True, bottom=False)
    things.box((x + 0.02, y, height + 0.03), (depth + 0.06, width + 0.08, 0.06), 'cj_wood1', light=0.65, solid=True)
    things.box((x - 0.01, y, 0.04), (depth - 0.04, width - 0.04, 0.08), 'cj_wood1', light=0.5, solid=True, bottom=False)
    for side in (-1, 1):
        middle = y + side * width / 4
        things.box((front + 0.009, middle, height / 2 + 0.18), (0.018, width / 2 - 0.05, height - 0.55), 'cj_wood1', light=1.08, solid=True)
        things.box((front + 0.022, middle, height / 2 + 0.18), (0.008, width / 2 - 0.22, height - 0.75), 'cj_wood1', light=0.92)
        things.box((front + 0.035, y + side * 0.07, 1.15), (0.03, 0.03, 0.12), 'metalic_64')
    things.box((front + 0.009, y, 0.27), (0.018, width - 0.08, 0.26), 'cj_wood1', light=1.05, solid=True)
    for side in (-1, 1):
        things.box((front + 0.03, y + side * width / 4, 0.29), (0.024, 0.16, 0.025), 'metalic_64')


wardrobe(LEFT + 0.31, 7.95)

# Stock: mattresses in their covers, stacked against the right wall.
for i, (dx, dy, yaw) in enumerate(((0, 0, 0), (0.02, -0.03, 1.5), (-0.02, 0.02, -2), (0.01, 0.01, 0.5))):
    things.box((7.34 + dx, 9.25 + dy, 0.12 + 0.235 * i), (0.95, 1.95, 0.22), 'cj_floral', yaw, scale=1.6,
               colour=((255, 255, 255), (190, 205, 235), (255, 255, 255), (235, 215, 200))[i], solid=True, bottom=False)
    things.box((7.34 + dx, 9.25 + dy, 0.235 * (i + 1) - 0.002), (0.97, 1.97, 0.012), 'white', yaw, colour=(205, 195, 175), bottom=False)
card(9, 7.2, 8.6, 0.94, -20)
# Rolled rugs stand in a wooden rack in the back right corner.
things.box((7.45, 10.6, 0.04), (0.82, 0.7, 0.08), 'cj_wood1', light=0.7, solid=True, bottom=False)
for dx, dy in ((-0.4, -0.34), (0.4, -0.34), (-0.4, 0.34), (0.4, 0.34)):
    things.box((7.45 + dx, 10.6 + dy, 0.42), (0.05, 0.05, 0.84), 'cj_wood1', solid=True)
for dy in (-0.34, 0.34):
    things.box((7.45, 10.6 + dy, 0.82), (0.85, 0.05, 0.05), 'cj_wood1', solid=True)
for x, y, height, texture in ((7.22, 10.45, 1.75, 'ab_rug'), (7.47, 10.7, 1.95, 'ah_bantisto'), (7.68, 10.47, 1.6, 'ab_rug'),
                              (7.2, 10.78, 1.5, 'ah_bantisto'), (7.69, 10.77, 1.8, 'ab_rug')):
    things.cylinder((x, y, 0.08), (x, y, height), 0.12, texture, 10, solid=True)
    things.cylinder((x, y, height), (x, y, height + 0.004), 0.05, 'cj_black_metal', 8)
stand(8, 6.65, 10.55, -25)
# Boxes of flat-packed furniture that just came in.
for centre, size, yaw in (((0.45, 9.55, 0.26), (0.62, 0.5, 0.52), 4), ((0.47, 9.53, 0.68), (0.5, 0.42, 0.32), -9)):
    things.box(centre, size, 'chipboard_256128', yaw, colour=(215, 190, 150), solid=True)
    things.box((centre[0], centre[1], centre[2] + size[2] / 2 + 0.002), (size[0] + 0.004, 0.07, 0.006), 'white', yaw, colour=(165, 130, 80))
# A door mat.
things.box((3.91, 0.7, 0.008), (1.4, 0.7, 0.016), 'ab_rug', colour=(200, 185, 165), scale=1 / 1.4, bottom=False)
make(things)

# ---------------------------------------------------------------------------------------------------------------- the building
# Take the glass and the doorway out of the front. The painted frames around them stay.
building = p.building
holes = [((x0, -0.3, z0 if z0 else -0.3), (x1, 0.3, z1)) for (x0, z0), (x1, z1) in HOLES]
parts = []
for q in building.parts:
    for low, high in holes:
        front = lambda i, q=q: q.texture(i) == 'shpton256hi'
        q = cut.part(q, low, high, rows=F, origin=ORIGIN, only=front)
    parts.append(q)
# The collision: the doorway, a little wider so that the doors can swing, and the whole room behind the front.
solid = building.collision
doorway = ((DOOR[0][0] - 0.08, -0.3, 0.0), (DOOR[1][0] + 0.08, 0.35, DOOR[1][1] + 0.08))
for low, high in [doorway, ((LEFT, 0.03, -0.02), (RIGHT, BACK, CEILING))] + holes[1:]:
    solid = cut.collision(solid, low, high, rows=F, origin=ORIGIN)
p.change_building(parts, solid)

# Two glass shop doors, 1.50 m each, one hinged on each side. They cover 3 cm of the edge of the opening and meet in the middle.
for x, yaw in ((DOOR[0][0] - 0.03, 0), (DOOR[1][0] + 0.03, 180)):
    door = p.door('shop', local((x, 0.12, 0.0)))
    door.rows = turn(np.radians(yaw)) @ F_ROWS

# The counter and one bed are the game's own models, drawn from farther away. Parts of them have a colour and no texture.
for number in (COUNTER, BED_A):
    p.explain('plain: %s ' % copies[number].name, 'the faces are those of the model of the game, copied unchanged')

# ---------------------------------------------------------------------------------------------------------------- the ini and checks
corners = np.array([world((x, y, z)) for x in (LEFT, RIGHT) for y in (0.0, BACK) for z in (-0.5, CEILING + 0.4)])
low, high = corners.min(0), corners.max(0)
box3 = lambda a, b: '%.2f,%.2f,%.1f, %.2f,%.2f,%.1f' % (a[0], a[1], low[2], b[0], b[1], high[2])
# The room is turned against the map, so the box also covers pieces of the pavement. Take out the strips that are in front of the shop.
outs = []
STRIPS = 8
edges = np.linspace(low[0], high[0], STRIPS + 1)
a, b = world((-3.0, 0.0, 0)), world((11.0, 0.0, 0))
outward = world((0, -1, 0)) - world((0, 0, 0))
for x0, x1 in zip(edges, edges[1:]):
    # The front line over this strip. The part beyond it, on both ends of the strip, is outside.
    ys = [a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for x in (x0, x1)]
    if outward[1] > 0 and max(ys) < high[1]:
        outs.append(box3((x0, max(ys)), (x1, high[1])))
    elif outward[1] < 0 and min(ys) > low[1]:
        outs.append(box3((x0, low[1]), (x1, min(ys))))
p.ini = '''[Indoor.TonysFurniture]
Box=%s
%sName=CSCHP
Audio=STORE
Sky=4
Windows=1
''' % (box3(low, high), ''.join('Out%d=%s\n' % (i + 1, o) for i, o in enumerate(outs)))

# The people, there before CJ can see the shop: the seller behind the counter and two customers.
CROWD = [  # model, where in F, the direction they look, animation
    (17, (7.15, 3.45), (-1, 0), 'ped, IDLE_chat'),
    (157, (3.25, 5.3), (-1, 0), 'COP_AMBIENT, Coplook_think'),  # at the dining set
    (161, (4.3, 6.95), (1, 0), 'COP_AMBIENT, Coplook_loop'),  # at the television
]


def heading(dx, dy):
    x, y = (world((dx, dy, 0)) - world((0, 0, 0)))[:2]
    return round(float(np.degrees(np.arctan2(-x, y)))) % 360


p.ini += '\n[Crowd.TonysFurniture]\nCenter=%.2f,%.2f,%.2f\n' % tuple(world((3.9, 4.0, 1.0))) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *world((*at, 1.0)), heading(*look), i + 1, anim)
    for i, (model, at, look, anim) in enumerate(CROWD))

# The pavement and the road in front of this shop are too far from the middle of the building to be in the surroundings.
p.context += [t for t in scene.around(-2110, -2314, 5) if t.name == 'cuntsrod10']
p.street = world((3.9, -1.8, 0.5))
p.goals = {name: world(f) for name, f in {'inside the door': (3.9, 1.2, 0.5), 'middle of the shop': (3.9, 5.5, 0.5),
                                          'dining set': (3.0, 5.65, 0.5), 'bedrooms': (3.7, 8.0, 0.5), 'behind the counter': (7.2, 3.6, 0.5),
                                          'mattresses': (6.45, 9.3, 0.5), 'left window': (2.2, 0.9, 0.5)}.items()}
# The door and the windows, from the outer face of the front wall to the inner wall of the room.
for (x0, z0), (x1, z1) in HOLES:
    p.openings.append({'low': (x0, 0.0, z0), 'high': (x1, FRONT, z1), 'axis': 1, 'rows': F_ROWS, 'origin': world((0, 0, 0))})
EYES = [world(f) for f in ((3.9, 1.2, 1.7), (3.9, 4.6, 1.7), (3.9, 7.6, 1.7), (4.4, 10.2, 1.7), (1.9, 0.8, 1.7), (6.0, 1.3, 1.7), (7.2, 3.6, 1.7),
                          (2.9, 7.2, 1.7))]
DOORS = ('ar_door_shop',)


def through(low, high, point):
    return all(low[i] - 0.01 <= point[i] <= high[i] + 0.01 for i in (0, 2))


def own_checks():
    """What the kit cannot check for a wall that is turned against its building, and for furniture."""
    out = []
    faces = np.vstack([(q.v[q.t][[i for i in range(len(q.t)) if q.texture(i) == 'shpton256hi']].reshape(-1, 3) - ORIGIN) @ F.T
                       for q in p.original.parts]).reshape(-1, 3, 3)
    n = np.cross(faces[:, 1] - faces[:, 0], faces[:, 2] - faces[:, 0])
    upright = -n[:, 1] > 0.99 * np.linalg.norm(n, axis=1)
    wall = faces[upright & (np.abs(faces.mean(1)[:, 0] - 4) < 4.1) & (faces.mean(1)[:, 2] < 3.3)].reshape(-1, 3)
    if np.abs(wall[:, 1]).max() > 0.012:
        out.append('the front wall is %.1f cm from the outer end of the openings' % (100 * np.abs(wall[:, 1]).max()))
    # Every window must stop people: something solid at each part of it.
    tri = np.vstack([t.solid() for t in [p.building] + p.room if t.name not in DOORS])
    for window, _ in PANES:
        (x0, z0), (x1, z1) = window
        for x in np.linspace(x0 + 0.1, x1 - 0.1, 5):
            for z in np.linspace(z0 + 0.1, z1 - 0.1, 3):
                if not checks._hits(tri, world((x, -0.5, z)), world((x, 0.5, z)) - world((x, -0.5, z)), 1.0):
                    out.append('people can pass through the window at x %.1f, z %.1f' % (x, z))
    flat = {2833, 2834, 2835, 2817}
    rugs = {assets.models()[n][0] for n in flat}
    solid_things = [x for x in placed if x[0] not in rugs]
    for i, (name, lo, hi) in enumerate(solid_things):
        if lo[0] < LEFT - 0.02 or hi[0] > RIGHT + 0.02 or lo[1] < FRONT - 0.02 or hi[1] > BACK + 0.02 or hi[2] > CEILING:
            out.append('%s goes through a wall: %s to %s' % (name, lo.round(2), hi.round(2)))
        for other, lo2, hi2 in solid_things[i + 1:]:
            deep = np.minimum(hi, hi2) - np.maximum(lo, lo2)
            chair = 'din_chair' in name + other
            if (deep > (0.22 if chair else 0.04)).all():
                out.append('%s and %s stand %s m into each other at %s' % (name, other, deep.round(2), np.maximum(lo, lo2).round(2)))
    bare = rugs | {assets.models()[2369][0]}  # flat rugs, and the till on top of the counter
    for t in p.room:
        if t.name not in DOORS and t.name not in bare and (t.collision is None or not len(t.collision.triangles()) and not t.collision.spheres) and t not in p.new[:2]:
            out.append('%s has no collision, people walk through it' % t.name)
    # Nobody of the crowd stands in a thing.
    for model, (x, y), _, _ in CROWD:
        out += ['ped %d stands in %s' % (model, name) for name, lo, hi in solid_things
                if lo[2] < 1.7 and hi[2] > 0.1 and lo[0] - 0.25 < x < hi[0] + 0.25 and lo[1] - 0.25 < y < hi[1] + 0.25]
    return list(dict.fromkeys(out))


p.explain('a surface near (-2141.08, -2351.65, 31.5)', 'the dark core in the end of a rolled rug, seen from just below past the ragged top of the roll')

if __name__ == '__main__':
    problems = p.check(EYES, DOORS) + own_checks()
    print('\n'.join(problems) or 'every check passed')
    print(p.save())
