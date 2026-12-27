"""The old barn of the hay farm in Flint County (model sjmoldbarn04), as a working barn where the country dances on Saturdays.

In the frame of the building the lean-to porch is at +y. The building already has stone walls, a hayloft floor and a plank ceiling
inside. We lay a level floor over its sloping one, cut a double door under the porch and open its two painted windows. The big
hatch in the side wall and the hay doors of the loft stay painted: both are loading hatches high above the ground.

Ground floor: the stage and the dance floor under the open roof, the bar, two long tables and a stall under the loft.
A stair along the east wall goes up to the hayloft."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps

import checks
import col
import assets
import cut
import dff
import film
import life
import music
import pictures
import scene
import sets
import stairs
import txd
from place import Place

p = Place('BarnDance', 'sjmoldbarn04', (-570.7, -1490.3), 100140)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'BarnDance')
UP = np.array((0.0, 0.0, 1.0))

FLOOR = -5.52
LOFT, LOFT_UNDER, CEILING = -1.73, -2.08, 2.24  # the hayloft floor of the building, its underside, and the plank ceiling
F = FLOOR
EDGE = -1.27            # where the hayloft ends
STAGE = F + 0.34
DOOR_Y, DOOR_HALF, DOOR_TOP = 6.50, 1.17, F + 2.16
STAIR_X0, STAIR_X1, STAIR_FOOT, STEPS = 3.30, 4.36, -6.75, 22
WINDOW = dict(width=1.68, sill=1.15, height=1.65)
# x of the inner face, y of the middle, the direction into the room, the depth of the wall
WINDOWS = ((4.53, 4.815, 180, 0.425), (-4.35, 4.94, 0, 0.44))


# ---- the building: brighter inside, a door under the porch, two real windows
def inside_of(v):
    return (abs(v[:, 0]) < 4.62) & (v[:, 1] > -8.8) & (v[:, 1] < 6.4) & (v[:, 2] < 2.3)


parts = []
for part in p.building.parts:
    q = dff.Part(part.v, part.t, part.mat, part.materials, part.uv, part.normal,
                 None if part.day is None else part.day.copy(), None if part.night is None else part.night.copy(),
                 part.name, part.extension, part.flags)
    q.render = part.render
    here = inside_of(q.v)
    if q.day is not None:
        q.day[here, :3] = (140, 128, 112)
    if q.night is not None:
        q.night[here, :3] = (112, 90, 62)
    parts.append(q)
solid = p.building.collision
holes = [((-DOOR_HALF, 5.9, F), (DOOR_HALF, 7.0, DOOR_TOP))]
for x, y, _, _ in WINDOWS:
    a, b = sorted((x - math.copysign(0.25, x), x + math.copysign(0.75, x)))
    holes.append(((a, y - WINDOW['width'] / 2, F + WINDOW['sill']), (b, y + WINDOW['width'] / 2, F + WINDOW['sill'] + WINDOW['height'])))
for low, high in holes:
    parts = [cut.part(q, low, high) for q in parts]
    solid = cut.collision(solid, low, high)
p.change_building(parts, solid)


# ---- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


for name, archive in (('sw_barnfloor1', 'sw_farm1'), ('sw_barnwood4', 'sw_farm1'), ('cj_darkwood', 'break_farm'),
                      ('forestfloorbranch256', 'ce_farmxref'), ('cj_speaker_s', 'cj_hi_fi')):
    p.texture(name, like=(archive, name))
p.texture('ar_white', Image.new('RGB', (16, 16), (255, 255, 255)), plain=True)


def gingham():
    a = np.full((128, 128, 3), 232.0)
    for axis in (0, 1):
        band = (np.arange(128) // 16) % 2 == 0
        a[(band, slice(None)) if axis == 0 else (slice(None), band)] *= np.array((0.86, 0.42, 0.40))
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def quilt():
    rng = np.random.default_rng(11)
    image = Image.new('RGB', (256, 256), (226, 214, 186))
    d = ImageDraw.Draw(image)
    colours = ((150, 48, 40), (52, 78, 120), (196, 148, 52), (80, 112, 68), (128, 82, 108))
    for i in range(5):
        for j in range(5):
            x, y = 18 + i * 44, 18 + j * 44
            a, b = (colours[k] for k in rng.choice(len(colours), 2, replace=False))
            d.rectangle((x, y, x + 43, y + 43), fill=(226, 214, 186))
            for tri in (((x, y), (x + 22, y), (x + 22, y + 22)), ((x + 43, y), (x + 43, y + 22), (x + 22, y + 22)),
                        ((x + 43, y + 43), (x + 22, y + 43), (x + 22, y + 22)), ((x, y + 43), (x, y + 22), (x + 22, y + 22))):
                d.polygon(tri, fill=a)
            d.polygon(((x + 22, y + 11), (x + 33, y + 22), (x + 22, y + 33), (x + 11, y + 22)), fill=b)
            d.rectangle((x, y, x + 43, y + 43), outline=(245, 238, 216))
    d.rectangle((6, 6, 249, 249), outline=(120, 40, 34), width=12)
    return image


def centred(d, box, text, f, fill):
    x0, y0, x1, y1 = box
    w = d.textlength(text, font=f)
    assert w <= (x1 - x0) * 0.94, text
    d.text((x0 + (x1 - x0 - w) / 2, y0), text, font=f, fill=fill)


# One sheet of 512 x 512 with every paper and sign: name -> (left, top, right, bottom) in pixels.
SIGNS = {'rule': (0, 0, 256, 128), 'prices': (256, 0, 512, 192), 'title': (0, 192, 512, 256), 'names': (0, 256, 512, 352),
         'card': (0, 352, 160, 512), 'ribbon': (160, 352, 288, 512), 'stall': (288, 352, 512, 416), 'punch': (288, 416, 512, 480)}


def signs():
    image = Image.new('RGB', (512, 512), (90, 62, 40))
    d = ImageDraw.Draw(image)
    d.rectangle((0, 0, 255, 127), fill=(226, 214, 184))
    for text, y, size in (('NO BOOTS ON', 14, 30), ('THE TABLES.', 48, 30), ('THAT MEANS YOU, EARL', 92, 17)):
        centred(d, (0, y, 256, 128), text, font(size), (60, 34, 24))
    d.rectangle((256, 0, 511, 191), fill=(36, 44, 36))
    for i, (what, price) in enumerate((('PUNCH', '50c'), ('BEER', '$1'), ('PIE', '$1'), ('COFFEE', '25c'))):
        d.text((284, 16 + 42 * i), what, font=font(30), fill=(232, 230, 214))
        d.text((484 - d.textlength(price, font=font(30)), 16 + 42 * i), price, font=font(30), fill=(232, 230, 214))
    d.rectangle((0, 192, 511, 255), fill=(226, 214, 184))
    centred(d, (0, 204, 512, 256), 'THE LAST DANCE OF THE YEAR', font(27, 'georgiab'), (80, 30, 24))
    # names scratched into a beam
    wood = pictures.crop(p.building.archive, 'sjmbigold2', size=(512, 512)).convert('RGB').crop((0, 96, 512, 192))  # one plank, without a gap
    image.paste(ImageEnhance.Brightness(wood).enhance(1.25), (0, 256))
    for text, y, size in (('DARLENE + WES', 262, 46), ('JUNE 14 1958', 314, 28)):
        centred(d, (0, y + 2, 512, 352), text, font(size, 'segoepr'), (30, 18, 8))
        centred(d, (0, y, 512, 352), text, font(size, 'segoepr'), (228, 194, 140))
    d.rectangle((0, 352, 159, 511), fill=(238, 230, 206))
    centred(d, (0, 358, 160, 512), 'SATURDAY DANCE', font(13, 'georgiab'), (90, 30, 30))
    centred(d, (0, 377, 160, 512), 'June 14, 1958', font(12, 'georgia'), (60, 40, 30))
    for i in range(8):
        d.text((10, 396 + 14 * i), '%d.' % (i + 1), font=font(11, 'georgia'), fill=(60, 40, 30))
        d.line((28, 408 + 14 * i, 150, 408 + 14 * i), fill=(150, 130, 100))
    d.rectangle((160, 352, 287, 511), fill=(226, 214, 186))
    d.polygon(((200, 420), (184, 506), (204, 492), (224, 504), (222, 420)), fill=(36, 60, 128))
    d.ellipse((172, 360, 276, 464), fill=(36, 60, 128))
    d.ellipse((188, 376, 260, 448), fill=(232, 206, 110))
    for text, y, size in (('FIRST', 390, 18), ('PRIZE', 410, 18), ('1971', 430, 14)):
        centred(d, (188, y, 260, 512), text, font(size), (40, 30, 20))
    d.rectangle((288, 352, 511, 415), fill=(196, 170, 120))
    centred(d, (288, 362, 512, 416), 'BUTTERCUP', font(30, 'segoepr'), (50, 30, 16))
    d.rectangle((288, 416, 511, 479), fill=(236, 228, 200))
    centred(d, (288, 424, 512, 480), 'CASH BOX', font(30), (50, 30, 16))
    return image


p.texture('ar_cloth', gingham(), plain=True)
p.texture('ar_quilt', quilt(), plain=True)
p.texture('ar_signs', signs())


# ---- our own faces
def triangles(c, facing):
    """Cut a flat shape into triangles, also one with dents in its outline. The corners go counter-clockwise seen from `facing`."""
    left = list(range(len(c)))
    turn = lambda a, b, d: float(np.cross(c[b] - c[a], c[d] - c[a]) @ facing)
    cut = []
    while len(left) > 3:
        for k, b in enumerate(left):
            a, d = left[k - 1], left[(k + 1) % len(left)]
            inside = lambda q: min(turn(a, b, q), turn(b, d, q), turn(d, a, q)) > 0
            if turn(a, b, d) > 0 and not any(inside(q) for q in left if q not in (a, b, d)):
                cut.append((a, b, d))
                left.pop(k)
                break
        else:
            break  # corners in one line: the rest is cut as a fan
    return cut + [(left[0], left[i], left[i + 1]) for i in range(1, len(left) - 1)]


class Mesh:
    """Faces with textures in the frame of the building, gathered for one model. colour tints a face, glow makes it shine."""

    def __init__(self):
        self.faces, self.solid = {}, col.Collision('new', 0)

    def face(self, points, facing, texture='ar_white', uv=None, colour=(255, 255, 255), glow=False, both=False):
        c = np.asarray(points, float)
        facing = np.asarray(facing, float)
        facing = facing / (np.linalg.norm(facing) + 1e-12)
        if uv is None:
            axis = int(np.argmax(abs(facing)))
            a, b = [i for i in range(3) if i != axis]
            uv = np.stack([c[:, a], -c[:, b]], 1) * 0.7
        uv = np.asarray(uv, float)
        n = sum(np.cross(c[i], c[(i + 1) % len(c)]) for i in range(len(c)))
        if np.dot(n, facing) < 0:
            c, uv = c[::-1], uv[::-1]
        colours = np.broadcast_to(np.asarray(colour, float), (len(c), 3)) if np.ndim(colour) == 1 else np.asarray(colour, float)
        self.faces.setdefault(texture, []).append((c, facing, uv, colours, glow))
        if both:
            self.faces[texture].append((c[::-1], -facing, uv[::-1], colours[::-1], glow))

    def box(self, low, high, texture='ar_white', colour=(255, 255, 255), solid=False, faces='xXyYzZ', rate=0.7, glow=False, turn=0, shift=(0, 0)):
        """turn: degrees around the upright axis through the middle of the box."""
        low, high = np.asarray(low, float), np.asarray(high, float)
        middle = (low + high) / 2
        a = math.radians(turn)
        R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        spin = lambda q: (np.asarray(q) - middle) @ R.T + middle
        for name in faces:
            axis, end = 'xyz'.index(name.lower()), name.isupper()
            i, j = [k for k in range(3) if k != axis]
            c = []
            for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)):
                q = np.empty(3)
                q[axis] = (high if end else low)[axis]
                q[i], q[j] = (low, high)[u][i], (low, high)[v][j]
                c.append(q)
            normal = np.zeros(3)
            normal[axis] = 1 if end else -1
            uv = np.array([(q[i] * rate + shift[0], -q[j] * rate + shift[1]) for q in c])
            self.face(spin(c) if turn else c, normal @ R.T if turn else normal, texture, uv, colour, glow)
        if solid:
            self.collide(low, high, turn)

    def collide(self, low, high, turn=0):
        low, high = np.asarray(low, float), np.asarray(high, float)
        a = math.radians(turn)
        middle = (low + high) / 2
        R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        if not turn:
            self.solid.boxes.append((*low, *high, 0, 0, 0, 0))
            return
        c = np.array([[(low, high)[i][0], (low, high)[j][1], (low, high)[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)])
        c = (c - middle) @ R.T + middle
        for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
            self.solid.add_faces(c[list(q)], [(0, 1, 2), (0, 2, 3)], 4)

    def rod(self, a, b, radius, texture='ar_white', colour=(255, 255, 255), sides=5, glow=False, ends=False, radius_b=None):
        a, b = np.asarray(a, float), np.asarray(b, float)
        axis = (b - a) / np.linalg.norm(b - a)
        u = np.cross(axis, (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0))
        u /= np.linalg.norm(u)
        v = np.cross(axis, u)
        r1 = radius if radius_b is None else radius_b
        ring = [u * math.cos(2 * math.pi * i / sides) + v * math.sin(2 * math.pi * i / sides) for i in range(sides)]
        for i in range(sides):
            m, n = ring[i], ring[(i + 1) % sides]
            self.face([a + m * radius, a + n * radius, b + n * r1, b + m * r1], m + n, texture,
                      [(i / sides, 0), ((i + 1) / sides, 0), ((i + 1) / sides, 1), (i / sides, 1)], colour, glow)
        if ends:
            for q, r, f in ((a, radius, -axis), (b, r1, axis)):
                c = [q + m * r for m in ring]
                self.face(c, f, texture, [(0.5 + 0.5 * m @ u, 0.5 + 0.5 * m @ v) for m in ring], colour, glow)

    def loop(self, centre, normal, rx, rz, thick, colour, texture='ar_white', sides=10, start=0, end=360):
        """A ring or a part of it in an upright plane that looks along `normal`."""
        n = np.asarray(normal, float)
        across = np.cross(UP, n)
        q = [np.asarray(centre) + across * rx * math.cos(a) + UP * rz * math.sin(a)
             for a in np.radians(np.linspace(start, end, sides + 1))]
        for a, b in zip(q, q[1:]):
            self.rod(a, b, thick, texture, colour, 4, ends=thick > 0.02)     # thick ones would show their open joints

    def outline(self, points, at, right, forward, depth, colour, texture='ar_white', rim=None):
        """A flat shape with thickness: points (x, z) in its own plane, around it clockwise or not."""
        right, forward = np.asarray(right, float), np.asarray(forward, float)
        up = np.cross(right, forward)
        front = [np.asarray(at) + right * x + up * z + forward * depth / 2 for x, z in points]
        back = [q - forward * depth for q in front]
        uv = [(x * 1.3, -z * 1.3) for x, z in points]
        self.face(front, forward, texture, uv, colour)
        self.face(back, -forward, texture, uv, colour)
        area = sum(x0 * z1 - x1 * z0 for (x0, z0), (x1, z1) in zip(points, points[1:] + points[:1]))
        for i in range(len(points)):
            a, b = i, (i + 1) % len(points)
            dx, dz = points[b][0] - points[a][0], points[b][1] - points[a][1]
            n = (right * dz - up * dx) * np.sign(area)  # out of the shape
            self.face([front[a], front[b], back[b], back[a]], n, texture, [(0, 0), (1, 0), (1, 0.2), (0, 0.2)], rim or colour)

    def sign(self, name, centre, normal, width, height, up=None):
        """A part of the sheet of signs, on an upright face, or lying when the normal is up (then `up` is the far edge)."""
        n = np.asarray(normal, float)
        top = UP if up is None else np.asarray(up, float)
        right = np.cross(top, n)
        c = [np.asarray(centre) + right * width / 2 * i + top * height / 2 * j for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        x0, y0, x1, y1 = [v / 512 for v in SIGNS[name]]
        self.face(c, n, 'ar_signs', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (255, 255, 255))

    def make(self, name, wall=False):
        out = []
        for texture, group in self.faces.items():
            v, t, uvs, normals, day, night = [], [], [], [], [], []
            flat = 0.8 if texture == 'ar_white' else 1.0  # plain colours look pale beside the textures
            for c, facing, uv, colours, glow in group:
                base = len(v)
                v += list(c)
                uvs += list(uv)
                normals += [facing] * len(c)
                for q, colour in zip(c, colours):
                    # Darker close to a floor, as in the rooms of the game.
                    low = min(abs(q[2] - F), abs(q[2] - LOFT))
                    k = 1.0 if glow else 0.84 + 0.16 * min(1.0, low / 0.7)
                    # Faces that look up are lighter than the sides, so that shapes are readable.
                    k *= 1.0 if glow else 0.9 + 0.12 * facing[2] + 0.04 * facing[1]
                    d, n = ((1.0, 1.0, 1.0), (1.0, 1.0, 1.0)) if glow else ((0.66, 0.61, 0.54), (0.53, 0.43, 0.30))
                    f = 1.0 if glow else flat * k
                    day.append([min(255, colour[i] * d[i] * f) for i in range(3)] + [255])
                    night.append([min(255, colour[i] * n[i] * f) for i in range(3)] + [255])
                t += [tuple(base + i for i in corners) for corners in triangles(c, facing)]
            out.append(dff.Part(np.array(v), t, np.zeros(len(t), int), [dff.material(texture)], uvs, np.array(normals),
                                np.array(day, np.uint8), np.array(night, np.uint8)))
        if wall:
            return p.wall_sign([dff.merge(out)], (0, 0, 0), name=name)
        return p.make([dff.merge(out)], (0, 0, 0), self.solid, name=name)


rng = np.random.default_rng(7)
WOOD, DARK, IRON, ROPE = (215, 190, 160), (150, 130, 112), (70, 68, 66), (190, 160, 105)

# ---- floor, door frame, stair, rail and beams
shell = Mesh()
# The dance floor is worn smooth and light in the middle.
DANCE = (-0.2, -3.9)
xs = np.linspace(-4.56, 4.56, 15)
ys = np.linspace(-8.75, 6.3, 25)
worn = lambda x, y: 1.0 + 0.42 * max(0.0, 1 - math.hypot((x - DANCE[0]) / 2.9, (y - DANCE[1]) / 3.1))
for x0, x1 in zip(xs, xs[1:]):
    for y0, y1 in zip(ys, ys[1:]):
        c = [(x0, y0, F), (x1, y0, F), (x1, y1, F), (x0, y1, F)]
        shade = [[min(255, v * worn(x, y)) for v in (176, 168, 160)] for x, y, _ in c]
        shell.face(c, UP, 'sw_barnfloor1', [(x * 0.45, y * 0.3) for x, y, _ in c], shade)
for q in ([(-4.56, -8.75), (4.56, -8.75), (4.56, 6.3), (-4.56, 6.3)], [(-DOOR_HALF, 6.3), (DOOR_HALF, 6.3), (DOOR_HALF, 6.76), (-DOOR_HALF, 6.76)]):
    shell.solid.add_faces(np.array([(x, y, F) for x, y in q]), [(0, 1, 2), (0, 2, 3)], 4)
c = [(-DOOR_HALF, 6.3, F), (DOOR_HALF, 6.3, F), (DOOR_HALF, 6.76, F), (-DOOR_HALF, 6.76, F)]
shell.face(c, UP, 'cj_darkwood')
shell.face([(-DOOR_HALF, 6.76, F), (DOOR_HALF, 6.76, F), (DOOR_HALF, 6.76, F - 0.25), (-DOOR_HALF, 6.76, F - 0.25)], (0, 1, 0), 'cj_darkwood')

# the frame of the front door through the wall
for s in (-1, 1):
    a, b = sorted((s * DOOR_HALF, s * (DOOR_HALF + 0.13)))
    shell.box((a, 6.17, F), (b, 6.76, DOOR_TOP + 0.14), 'cj_darkwood', solid=True, faces='xXyY')
shell.box((-DOOR_HALF, 6.17, DOOR_TOP), (DOOR_HALF, 6.76, DOOR_TOP + 0.14), 'cj_darkwood', solid=True, faces='yYz')

# the stair along the east wall, with boards down to the floor on its open side
RISE, RUN = (LOFT - F) / STEPS, (EDGE - STAIR_FOOT) / STEPS
for i in range(STEPS):
    y0, z = STAIR_FOOT + RUN * i, F + RISE * (i + 1)
    shell.box((STAIR_X0, y0 - 0.02, z - 0.05), (STAIR_X1, y0 + RUN, z), 'sw_barnwood4', (215, 185, 145), faces='xyzZ', rate=1.0)
    shell.box((STAIR_X0 + 0.05, y0 + 0.01, z - RISE), (STAIR_X1, y0 + 0.03, z - 0.05), 'cj_darkwood', faces='y')
    shell.box((STAIR_X0 - 0.035, y0, F), (STAIR_X0 + 0.01, y0 + RUN, z - 0.05), 'sw_barnwood4', DARK, faces='xyY', rate=0.8)
ramp = np.array([(STAIR_X0, STAIR_FOOT - 0.12, F), (4.5, STAIR_FOOT - 0.12, F), (4.5, EDGE, LOFT), (STAIR_X0, EDGE, LOFT)])
shell.solid.add_faces(ramp, [(0, 1, 2), (0, 2, 3)], 4)
side = np.array([(STAIR_X0, STAIR_FOOT, F), (STAIR_X0, EDGE, LOFT), (STAIR_X0, EDGE, F)])
shell.solid.add_faces(side, [(0, 1, 2), (0, 2, 1)], 4)
back = np.array([(STAIR_X0, EDGE, F), (4.5, EDGE, F), (4.5, EDGE, LOFT), (STAIR_X0, EDGE, LOFT)])
shell.solid.add_faces(back, [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)], 4)
shell.face(back, (0, 1, 0), 'sw_barnwood4', colour=DARK, both=False)
# handrail of the stair and rail of the hayloft
for i in range(0, STEPS + 1, 4):
    y, z = STAIR_FOOT + RUN * i + 0.04, F + RISE * i
    shell.box((STAIR_X0 - 0.03, y - 0.04, z - 0.1 if i else z), (STAIR_X0 + 0.04, y + 0.04, z + 0.95), 'cj_darkwood')
shell.rod((STAIR_X0, STAIR_FOOT, F + 0.95), (STAIR_X0, EDGE + 0.1, LOFT + 0.97), 0.04, 'cj_darkwood', sides=6)
shell.solid.add_faces(np.array([(STAIR_X0, STAIR_FOOT, F), (STAIR_X0, EDGE, LOFT), (STAIR_X0, EDGE, LOFT + 1.0), (STAIR_X0, STAIR_FOOT, F + 1.0)]),
                      [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)], 4)
for x in np.linspace(-4.34, STAIR_X0, 8):
    shell.box((x - 0.045, EDGE + 0.02, LOFT), (x + 0.045, EDGE + 0.11, LOFT + 1.15), 'cj_darkwood')
for z in (0.62, 1.12):
    shell.box((-4.4, EDGE + 0.03, LOFT + z), (STAIR_X0, EDGE + 0.1, LOFT + z + 0.08), 'cj_darkwood', faces='yYzZxX')
shell.collide((-4.4, EDGE + 0.02, LOFT), (STAIR_X0, EDGE + 0.11, LOFT + 1.3))
# joists under the hayloft, tie beams over the dance floor, a beam in the loft
for y in (0.2, 1.9, 3.3, 5.9):
    shell.box((-4.42, y - 0.08, LOFT_UNDER - 0.14), (4.42, y + 0.08, LOFT_UNDER), 'cj_darkwood', faces='yYz')
TIE = F + 4.55
for y in (-6.9, -4.2):
    shell.box((-4.42, y - 0.1, TIE), (4.42, y + 0.1, TIE + 0.2), 'cj_darkwood', faces='yYzZ')
NAMES_Y, NAMES_Z = 2.6, LOFT + 2.15
shell.box((-4.38, NAMES_Y - 0.11, NAMES_Z), (4.38, NAMES_Y + 0.11, NAMES_Z + 0.26), 'cj_darkwood', faces='yYzZ')
# the board with the two names, thicker than the beam it is part of
shell.box((-2.15, NAMES_Y - 0.111, NAMES_Z - 0.03), (-0.45, NAMES_Y + 0.111, NAMES_Z + 0.29), 'cj_darkwood', faces='xXyYzZ')
shell.sign('names', (-1.3, NAMES_Y - 0.116, NAMES_Z + 0.13), (0, -1, 0), 1.7, 0.32)
for x in (-3.0, 0.9):
    shell.box((x - 0.09, NAMES_Y - 0.09, LOFT), (x + 0.09, NAMES_Y + 0.09, NAMES_Z), 'cj_darkwood', solid=True, faces='xXyY')
# a frame around the hay doors, wide enough to cover the slots beside their recess
for x in (-2.42, 2.45):
    shell.box((x - 0.14, 6.18, LOFT), (x + 0.14, 6.27, LOFT + 3.45), 'cj_darkwood', solid=True, faces='xXy')
shell.box((-2.28, 6.18, LOFT + 3.3), (2.31, 6.27, LOFT + 3.55), 'cj_darkwood', faces='yzZ')
shell.make('ar_barn_shell')

# ---- the stage, the instruments, the speakers
stage = Mesh()
SX0, SX1, SY0, SY1 = -2.6, 2.6, -8.55, -6.55
for i in range(4):
    for j in range(2):
        x0, y0 = SX0 + i * 1.3 + 0.01, SY0 + j * 1.0 + 0.01
        for z in (F, F + 0.17):
            for k in range(3):
                stage.box((x0 + k * 0.59, y0, z), (x0 + k * 0.59 + 0.1, y0 + 0.97, z + 0.13), 'cj_darkwood', faces='xXyYZ')
            for k in range(6):
                stage.box((x0, y0 + k * 0.166, z + 0.13), (x0 + 1.27, y0 + k * 0.166 + 0.14, z + 0.17), 'sw_barnwood4',
                          (235, 205, 160) if (i + j + k) % 3 else (215, 185, 145), faces='yYZ' if k not in (0, 5) else 'xXyYZ',
                          rate=1.0, shift=(k * 0.3 + i, 0))
stage.collide((SX0, SY0, F), (SX1, SY1, STAGE))
S = STAGE


def drum(x, y, z, radius, deep, along=2, shell_colour=(150, 16, 14)):
    """A drum around an upright axis (along 2) or around the y axis (along 1)."""
    a, b = np.array((x, y, z), float), np.array((x, y, z), float)
    b[along] += deep
    stage.rod(a, b, radius, colour=shell_colour, sides=14)
    for q, f in ((a, -1), (b, 1)):
        n = np.zeros(3)
        n[along] = f
        i, j = [k for k in range(3) if k != along]
        rim, head = [], []
        for k in range(14):
            t = 2 * math.pi * k / 14
            for ring, r, push in ((rim, radius * 1.04, 0.004), (head, radius * 0.9, 0.012)):
                v = q.copy()
                v[i] += r * math.cos(t)
                v[j] += r * math.sin(t)
                v[along] += f * push
                ring.append(v)
        stage.face(rim, n, colour=(200, 200, 205))
        stage.face(head, n, colour=(240, 236, 222))


def cymbal(x, y, z):
    stage.rod((x, y, S), (x, y, z), 0.012, colour=(180, 180, 185))
    for t in np.linspace(0, 2 * math.pi, 4)[:3]:
        stage.rod((x, y, S + 0.25), (x + 0.22 * math.cos(t), y + 0.22 * math.sin(t), S), 0.01, colour=(180, 180, 185), sides=4)
    stage.rod((x, y, z), (x, y, z + 0.035), 0.2, colour=(216, 176, 70), sides=12, radius_b=0.001)
    stage.face([(x + 0.2 * math.cos(t), y + 0.2 * math.sin(t), z) for t in np.linspace(0, 2 * math.pi, 13)[:12]], (0, 0, -1), colour=(170, 135, 55))


KX, KY = 1.25, -7.65
drum(KX, KY, S + 0.33, 0.31, 0.34, along=1)
for x in (KX - 0.3, KX + 0.3):
    stage.rod((x, KY + 0.28, S + 0.2), (x + (x - KX) * 0.5, KY + 0.34, S), 0.012, colour=(190, 190, 195))
for dx in (-0.17, 0.17):
    drum(KX + dx, KY + 0.1, S + 0.68, 0.13, 0.17)
    stage.rod((KX + dx * 0.4, KY + 0.17, S + 0.6), (KX + dx, KY + 0.1, S + 0.7), 0.012, colour=(190, 190, 195), sides=4)
for x, y, z, r, deep in ((KX - 0.52, KY - 0.05, S + 0.5, 0.17, 0.13), (KX + 0.55, KY - 0.15, S + 0.22, 0.2, 0.36)):
    drum(x, y, z, r, deep)
    for t in (0.5, 2.6, 4.7):
        stage.rod((x + r * math.cos(t), y + r * math.sin(t), z + 0.04), (x + r * 1.25 * math.cos(t), y + r * 1.25 * math.sin(t), S), 0.01,
                  colour=(190, 190, 195), sides=4)
cymbal(KX - 0.62, KY + 0.28, S + 0.95)
cymbal(KX + 0.58, KY + 0.22, S + 1.05)
stage.rod((KX, KY - 0.55, S), (KX, KY - 0.55, S + 0.45), 0.025, colour=IRON)
stage.rod((KX, KY - 0.55, S + 0.45), (KX, KY - 0.55, S + 0.52), 0.16, colour=(40, 36, 34), sides=12, ends=True)
stage.collide((KX - 0.75, KY - 0.4, S), (KX + 0.75, KY + 0.45, S + 0.75))


def body(width, height, waist):
    """The outline of a violin or a double bass, (x, z) with the bottom at z=0."""
    half = [(0.0, 0.0), (0.30, 0.02), (0.47, 0.11), (0.5, 0.22), (0.45, 0.35), (waist, 0.45), (waist * 0.92, 0.55), (waist, 0.62),
            (0.38, 0.68), (0.40, 0.80), (0.33, 0.92), (0.16, 0.99), (0.0, 1.0)]
    pts = [(x * width, z * height) for x, z in half]
    return pts + [(-x, z) for x, z in pts[-2:0:-1]]


# the double bass on its stand, with its front to the dance floor
BX, BY = -1.55, -7.7
right, forward = np.array((1.0, 0, 0)), np.array((0, 1.0, 0))  # their cross product is up
stage.outline(body(0.68, 1.1, 0.29), (BX, BY, S + 0.14), right, forward, 0.2, (205, 112, 48), rim=(140, 70, 32))
front = BY + 0.103
for s in (-1, 1):
    stage.box((BX + s * 0.17 - 0.012, front, S + 0.52), (BX + s * 0.17 + 0.012, front + 0.004, S + 0.82), colour=(30, 18, 12), faces='Y')
stage.box((BX - 0.045, front, S + 0.72), (BX + 0.045, front + 0.06, S + 1.55), colour=(28, 24, 22))
stage.box((BX - 0.05, BY, S + 1.2), (BX + 0.05, front + 0.03, S + 1.78), colour=(165, 90, 40))
stage.box((BX - 0.09, front, S + 0.60), (BX + 0.09, front + 0.07, S + 0.635), colour=(205, 165, 105))  # bridge
stage.box((BX - 0.05, front, S + 0.22), (BX + 0.05, front + 0.05, S + 0.50), colour=(28, 24, 22))      # tailpiece
stage.loop((BX, BY + 0.03, S + 1.83), (1, 0, 0), 0.055, 0.06, 0.028, (165, 90, 40), sides=8, start=-90, end=240)
for z in (1.68, 1.75):
    stage.rod((BX - 0.1, BY + 0.03, S + z), (BX + 0.1, BY + 0.03, S + z), 0.014, colour=(200, 200, 205))
for k in range(4):
    x = BX - 0.03 + 0.02 * k
    stage.rod((x, front + 0.075, S + 0.50), (x, front + 0.068, S + 1.7), 0.0025, colour=(220, 220, 215), sides=4)
stage.rod((BX, BY, S), (BX, BY, S + 0.16), 0.015, colour=(190, 190, 195))
stage.rod((BX, BY - 0.45, S), (BX, BY - 0.1, S + 0.85), 0.018, colour=IRON)
stage.collide((BX - 0.35, BY - 0.15, S), (BX + 0.35, BY + 0.18, S + 1.85))

# the fiddle case, upright beside the double bass so that we see its shape from the floor
FX, FY = -0.62, -7.9
case = [(-0.085, 0.0), (0.085, 0.0), (0.13, 0.07), (0.13, 0.27), (0.08, 0.36), (0.11, 0.47), (0.085, 0.55), (0.06, 0.82),
        (-0.06, 0.82), (-0.085, 0.55), (-0.11, 0.47), (-0.08, 0.36), (-0.13, 0.27), (-0.13, 0.07)]
stage.outline(case, (FX, FY, S), (1, 0, 0), (0, 1, 0), 0.13, (46, 34, 30), rim=(92, 62, 44))
stage.loop((FX + 0.13, FY, S + 0.47), (0, 1, 0), 0.035, 0.09, 0.012, (120, 86, 54), sides=6, start=-90, end=90)
for z in (0.14, 0.42, 0.66):
    stage.box((FX - 0.03, FY + 0.066, S + z), (FX + 0.03, FY + 0.074, S + z + 0.035), colour=(222, 186, 96), faces='Y')
stage.collide((FX - 0.15, FY - 0.08, S), (FX + 0.15, FY + 0.08, S + 0.85))

# one microphone
MX, MY = 0.0, -6.85
stage.rod((MX, MY, S), (MX, MY, S + 0.03), 0.17, colour=(40, 38, 36), sides=12, ends=True)
stage.rod((MX, MY, S + 0.03), (MX, MY, S + 1.45), 0.013, colour=(200, 202, 208))
stage.rod((MX, MY, S + 1.45), (MX, MY + 0.07, S + 1.52), 0.017, colour=(60, 60, 62))
stage.rod((MX, MY + 0.05, S + 1.50), (MX, MY + 0.14, S + 1.59), 0.034, colour=(190, 192, 198), sides=8, ends=True)
stage.collide((MX - 0.12, MY - 0.12, S), (MX + 0.12, MY + 0.12, S + 1.55))
stage.make('ar_barn_stage')
# loudspeakers on crates at both ends, a model of their own because the older photos are taken without them
loudspeakers = Mesh()
SPEAKERS = [(-2.28, -7.15), (2.28, -7.15)]
for x, y in SPEAKERS:
    loudspeakers.box((x - 0.27, y - 0.24, S), (x + 0.27, y + 0.24, S + 0.42), 'sw_barnwood4', WOOD, solid=True)
    loudspeakers.box((x - 0.22, y - 0.2, S + 0.42), (x + 0.22, y + 0.2, S + 0.97), 'cj_darkwood', (120, 115, 110), solid=True)
    c = [(x - 0.2, y + 0.202, S + 0.47), (x + 0.2, y + 0.202, S + 0.47), (x + 0.2, y + 0.202, S + 0.92), (x - 0.2, y + 0.202, S + 0.92)]
    loudspeakers.face(c, (0, 1, 0), 'cj_speaker_s', [(1, 1), (0, 1), (0, 0), (1, 0)])
SPEAKER_MODEL = loudspeakers.make('ar_barn_speakers')

# ---- hay: bales as seats along the dance floor, the hay store beside the stage, the hayloft
hay = Mesh()


STRAW = 'forestfloorbranch256'


def bale(x, y, z, turn=0, solid=True, long=1.0, wide=0.52, high=0.45):
    """A square bale. Its long side is along y before the turn."""
    low, up = (x - wide / 2, y - long / 2, z), (x + wide / 2, y + long / 2, z + high)
    tint = rng.integers(-18, 14)
    colour = tuple(np.clip((255 + tint, 232 + tint, 168 + tint), 0, 255))
    hay.box(low, up, STRAW, colour, faces='xXyYZ', rate=1.1, turn=turn, shift=(rng.random(), rng.random()))
    for k in (-0.24, 0.24):  # twine
        a = math.radians(turn)
        cx, cy = x - math.sin(a) * k, y + math.cos(a) * k
        hay.box((cx - wide / 2 - 0.004, cy - 0.008, z), (cx + wide / 2 + 0.004, cy + 0.008, z + high + 0.004), colour=(150, 112, 66),
                faces='xXZ', turn=turn)
    if solid:
        hay.collide(low, up, turn)


# Seats: (x, y) of each bale with its front towards the dance floor.
WEST_BALES = [(-4.1, -5.55), (-4.1, -4.35), (-4.1, -3.15), (-4.1, -1.95)]
EAST_BALES = [(2.98, -4.55), (2.98, -3.15), (2.98, -1.9)]
for x, y in WEST_BALES + EAST_BALES:
    bale(x + rng.uniform(-0.03, 0.03), y, F, rng.uniform(-3, 3))
# the hay store in the west corner beside the stage
for x, y, z, turn in ((-4.1, -8.05, 0, 0), (-3.52, -8.0, 0, 4), (-4.1, -6.95, 0, -2), (-4.1, -7.9, 0.45, 3), (-3.55, -7.85, 0.45, -5),
                      (-4.1, -6.95, 0.45, 2), (-4.05, -7.55, 0.9, 88), (-2.98, -8.0, 0, 2)):
    bale(x, y, F + z, turn, solid=z == 0)
hay.collide((-4.45, -8.5, F + 0.45), (-3.25, -6.45, F + 1.35))
# the hayloft: stacks along both walls, one bale open
for x in (-3.95, -3.35):
    for y in (3.6, 4.7, 5.75):
        for level in range(2 if x < -3.5 else 1):
            bale(x + rng.uniform(-0.04, 0.04), y, LOFT + 0.45 * level, rng.uniform(-5, 5), solid=level == 0)
for y in (1.1, 3.7, 4.8, 5.8):
    bale(3.95, y, LOFT, rng.uniform(-4, 4))
    if y > 3:
        bale(3.95, y - 0.1, LOFT + 0.45, rng.uniform(-6, 6), solid=False)
for x in (-1.6, -0.5, 1.7, 2.8):
    bale(x, 5.85, LOFT, 90 + rng.uniform(-4, 4))
bale(-0.5, 5.85, LOFT + 0.45, 95, solid=False)
bale(-3.85, 1.0, LOFT, 6)
bale(1.9, 0.9, LOFT, 74)
# the winter's feed, stacked in the middle of the loft
for level, spots in enumerate((((0.0, -0.1), (0.95, -0.1), (0.0, 0.5), (0.95, 0.5)), ((0.1, 0.0), (0.9, 0.1), (0.5, 0.55)), ((0.5, 0.2),))):
    for x, y in spots:
        bale(x, y, LOFT + 0.45 * level, 90 + rng.uniform(-5, 5), solid=level < 2)


def trestles(x, y):
    """The tables and benches for the last dance of the year, stacked: planks on top of each other with blocks between."""
    for k in range(5):
        z = LOFT + 0.09 + k * 0.13
        hay.box((x - 0.9 + 0.02 * (k % 2), y - 0.36, z), (x + 0.9 + 0.02 * (k % 2), y + 0.36, z + 0.05), 'cj_darkwood', (215, 185, 150))
        for dx in (-0.65, 0.65):
            hay.box((x + dx - 0.05, y - 0.34, z - 0.08), (x + dx + 0.05, y + 0.34, z), 'cj_darkwood', (150, 125, 100), faces='xXyY')
    hay.collide((x - 0.92, y - 0.36, LOFT), (x + 0.92, y + 0.36, LOFT + 0.7))


def sack(x, y, z, turn):
    """A full feed sack that stands, narrower at its tied neck."""
    for low, high, a, b in ((0.0, 0.42, 0.21, 0.24), (0.42, 0.56, 0.24, 0.1), (0.56, 0.66, 0.06, 0.11)):
        hay.rod((x, y, z + low), (x, y, z + high), a, STRAW, (176, 160, 140), sides=8, radius_b=b, ends=True)


trestles(-2.6, 4.5)
for x, y in ((2.75, 4.0), (3.2, 4.15), (2.95, 3.6), (3.45, 3.7)):
    sack(x, y, LOFT, 0)
    hay.collide((x - 0.22, y - 0.22, LOFT), (x + 0.22, y + 0.22, LOFT + 0.65))
# loose straw, stalk by stalk
for x, y, r in ((-3.3, 2.2, 0.55), (3.0, 2.2, 0.5), (2.3, 4.9, 0.6), (-3.4, -0.2, 0.45), (0.6, 5.2, 0.4)):
    for k in range(34):
        middle = np.array((x, y, LOFT + 0.012 + k * 0.0006)) + (*rng.normal(0, r / 2.4, 2), 0)
        t = rng.uniform(0, math.pi)
        along = np.array((math.cos(t), math.sin(t), 0)) * rng.uniform(0.07, 0.17)
        side = np.array((-math.sin(t), math.cos(t), 0)) * 0.008
        hay.face([middle - along - side, middle + along - side, middle + along + side, middle - along + side], UP, STRAW,
                 colour=(255, 232, 160))
# a trunk under the names, with the dance card on it and a ribbon
TX, TY = -2.1, 2.55
hay.box((TX - 0.42, TY - 0.25, LOFT), (TX + 0.42, TY + 0.25, LOFT + 0.46), 'cj_darkwood', (190, 165, 140), solid=True)
for x in (-0.3, 0.3):
    hay.box((TX + x - 0.025, TY - 0.256, LOFT), (TX + x + 0.025, TY + 0.256, LOFT + 0.466), colour=IRON, faces='yYZ')
hay.sign('card', (TX + 0.08, TY - 0.05, LOFT + 0.472), UP, 0.2, 0.2, up=(0.25, 0.97, 0))
# its little pencil, on a red cord
hay.rod((TX - 0.14, TY - 0.14, LOFT + 0.478), (TX - 0.06, TY + 0.02, LOFT + 0.478), 0.008, colour=(226, 176, 60), sides=5, ends=True)
for a, b in (((-0.14, -0.14), (-0.18, -0.19)), ((-0.18, -0.19), (-0.08, -0.2)), ((-0.08, -0.2), (0.0, -0.14))):
    hay.rod((TX + a[0], TY + a[1], LOFT + 0.468), (TX + b[0], TY + b[1], LOFT + 0.468), 0.004, colour=(168, 48, 60), sides=3)
hay.make('ar_barn_hay')

# ---- the bar on barrels, the tables, the stall, the tack and the hay wagon
goods = Mesh()


def barrel(x, y, z=F, radius=0.3, high=0.94):
    rings = ((0.0, 0.86), (0.25, 1.0), (0.75, 1.0), (1.0, 0.86))
    for (h0, r0), (h1, r1) in zip(rings, rings[1:]):
        goods.rod((x, y, z + h0 * high), (x, y, z + h1 * high), radius * r0, 'cj_darkwood', (230, 190, 150), sides=12, radius_b=radius * r1)
    goods.face([(x + radius * 0.86 * math.cos(t), y + radius * 0.86 * math.sin(t), z + high) for t in np.linspace(0, 2 * math.pi, 13)[:12]],
               UP, 'cj_darkwood', colour=(190, 160, 130))
    for h in (0.1, 0.3, 0.7, 0.9):
        r = radius * (0.86 + 0.56 * min(h, 1 - h, 0.25)) + 0.004
        goods.rod((x, y, z + h * high - 0.02), (x, y, z + h * high + 0.02), r, colour=IRON, sides=12)


def mug(x, y, z, colour=(236, 232, 220)):
    goods.rod((x, y, z), (x, y, z + 0.11), 0.042, colour=colour, sides=7, ends=True)
    goods.loop((x + 0.045, y, z + 0.06), (0, 1, 0), 0.028, 0.032, 0.007, colour, sides=4, start=-90, end=90)


def bottle(x, y, z, colour):
    goods.rod((x, y, z), (x, y, z + 0.19), 0.037, colour=colour, sides=7, ends=True)
    goods.rod((x, y, z + 0.19), (x, y, z + 0.29), 0.033, colour=colour, sides=7, radius_b=0.013)
    goods.rod((x - 0.001, y, z + 0.05), (x - 0.001, y, z + 0.13), 0.0385, colour=(222, 208, 170), sides=7)


# The front of the bar is to the east. The woman who runs the barn stands behind it, at the west wall.
BAR_X0, BAR_X1, BAR_Y0, BAR_Y1, TOP = -3.2, -2.68, -0.2, 2.4, F + 1.03
for y in (0.12, 1.1, 2.08):
    barrel(-2.94, y)
for k in range(3):
    goods.box((BAR_X0 - 0.03 + k * 0.19, BAR_Y0, F + 0.94), (BAR_X0 + 0.15 + k * 0.19, BAR_Y1, TOP), 'sw_barnwood4', (245, 210, 160),
              rate=1.0, shift=(k * 0.37, 0))
goods.collide((BAR_X0, BAR_Y0, F), (BAR_X1, BAR_Y1, TOP))
# the cash box, with its latch and label to the keeper
goods.box((-3.08, 0.02, TOP), (-2.82, 0.42, TOP + 0.13), colour=(62, 96, 74))
goods.box((-3.09, 0.01, TOP + 0.13), (-2.81, 0.43, TOP + 0.16), colour=(74, 112, 86))
goods.sign('punch', (-3.092, 0.22, TOP + 0.065), (-1, 0, 0), 0.24, 0.068)
goods.loop((-2.95, 0.22, TOP + 0.16), (1, 0, 0), 0.07, 0.04, 0.008, (190, 192, 196), sides=5, start=0, end=180)
# the punch bowl with its ladle, cups and pies
goods.rod((-2.94, 0.95, TOP), (-2.94, 0.95, TOP + 0.05), 0.09, colour=(225, 232, 235), sides=12, radius_b=0.06)
goods.rod((-2.94, 0.95, TOP + 0.05), (-2.94, 0.95, TOP + 0.2), 0.08, colour=(215, 228, 232), sides=14, radius_b=0.19)
goods.face([(-2.94 + 0.168 * math.cos(t), 0.95 + 0.168 * math.sin(t), TOP + 0.185) for t in np.linspace(0, 2 * math.pi, 15)[:14]], UP,
           colour=(170, 36, 60))
goods.rod((-2.91, 0.99, TOP + 0.19), (-2.76, 1.12, TOP + 0.34), 0.011, colour=(200, 202, 208))
for x, y in ((-3.02, 1.35), (-3.14, 1.45), (-3.27, 1.33), (-2.81, 1.52)):
    mug(x, y, TOP)
for y in (1.85, 2.2):
    goods.rod((-2.94, y, TOP), (-2.94, y, TOP + 0.015), 0.15, colour=(224, 224, 220), sides=12, ends=True)
    goods.rod((-2.94, y, TOP + 0.015), (-2.94, y, TOP + 0.06), 0.13, colour=(208, 146, 72), sides=12, radius_b=0.115, ends=True)
# shelves with bottles on the west wall, the rule and the prices above
for z in (1.05, 1.45):
    goods.box((-4.44, 0.0, F + z), (-4.2, 2.3, F + z + 0.035), 'cj_darkwood', solid=z == 1.05)
    for y in (0.0, 1.15, 2.3):
        goods.box((-4.44, y - 0.015, F + z - 0.16), (-4.36, y + 0.015, F + z), 'cj_darkwood', faces='yYXz')
for i in range(10):
    bottle(-4.3, 0.15 + i * 0.22, F + 1.085, ((60, 96, 52), (120, 66, 28), (170, 182, 176))[i % 3])
for i in range(6):
    mug(-4.3, 0.2 + i * 0.3, F + 1.485, ((236, 232, 220), (120, 150, 170))[i % 2])
# the radio of the game, at the end of the upper shelf
radio = p.add(2102, (-4.31, 2.06, F + 1.485))
radio.rows = np.array([[0.0, 1, 0], [-1, 0, 0], [0, 0, 1]]) @ p.building.rows
goods.box((-4.42, 0.12, F + 1.87), (-4.355, 1.02, F + 2.37), 'cj_darkwood', faces='XyYzZ')
goods.sign('prices', (-4.35, 0.57, F + 2.12), (1, 0, 0), 0.84, 0.45)
goods.sign('rule', (-4.35, 1.75, F + 2.1), (1, 0, 0), 0.8, 0.4)
barrel(-4.05, -0.65, radius=0.33, high=0.9)
goods.collide((-4.38, -0.98, F), (-3.72, -0.32, F + 0.9))


def long_table(x0, y0, x1, y1, along):
    """A table of planks with a check cloth, and a bench at each long side. along: 0 along x, 1 along y."""
    z = F + 0.74
    across = 1 - along
    low, high = np.array((x0, y0, z - 0.04)), np.array((x1, y1, z))
    goods.box(low, high, 'ar_cloth', rate=2.0, faces='Z')
    for axis, value, sign in ((0, x0, -1), (0, x1, 1), (1, y0, -1), (1, y1, 1)):
        other = 1 - axis
        span = (low[other], high[other])
        c = np.zeros((4, 3))
        c[:, axis] = value + sign * 0.004
        c[:, other] = [span[0], span[1], span[1], span[0]]
        c[:, 2] = [z - 0.22, z - 0.22, z, z]
        n = np.zeros(3)
        n[axis] = sign
        goods.face(c, n, 'ar_cloth', [(c_[other] * 2.0, -c_[2] * 2.0) for c_ in c], both=True)
    goods.collide((x0, y0, F), (x1, y1, z))
    for u in ((x0, x1) if along == 0 else (y0, y1)):
        inward = 0.18 if u == (x0 if along == 0 else y0) else -0.18
        for v in ((y0 + 0.09, y1 - 0.15) if along == 0 else (x0 + 0.09, x1 - 0.15)):
            at = np.array((0.0, 0.0, F))
            at[along], at[across] = u + inward - 0.03, v
            size = np.zeros(3)
            size[along], size[across], size[2] = 0.06, 0.06, 0.70
            goods.box(at, at + size, 'cj_darkwood', faces='xXyY')
    benches = []
    for side in (-1, 1):
        edge = (low, high)[side > 0][across]
        b0, b1 = np.array(low), np.array(high)
        b0[along], b1[along] = low[along] + 0.05, high[along] - 0.05
        b0[across], b1[across] = sorted((edge + side * 0.16, edge + side * 0.44))
        b0[2], b1[2] = F + 0.40, F + 0.45
        goods.box(b0, b1, 'sw_barnwood4', (230, 195, 150), rate=1.0)
        for k in (0.14, 0.86):
            leg0, leg1 = np.array(b0), np.array(b1)
            mid = b0[along] + (b1[along] - b0[along]) * k
            leg0[along], leg1[along] = mid - 0.03, mid + 0.03
            leg0[2], leg1[2] = F, F + 0.40
            goods.box(leg0, leg1, 'cj_darkwood', faces='xXyY')
        goods.collide((b0[0], b0[1], F), (b1[0], b1[1], F + 0.45))
        benches.append((b0, b1))
    return benches


long_table(-3.75, 3.9, -1.75, 4.65, 0)
long_table(0.6, 0.25, 1.35, 2.3, 1)
for x, y in ((-3.3, 4.12), (-2.75, 4.45), (-2.1, 4.1), (0.8, 0.6), (1.15, 1.5), (0.82, 2.1)):
    mug(x, y, F + 0.745)
for x, y in ((-2.55, 4.27), (0.97, 1.12)):  # a lamp of coloured glass
    goods.rod((x, y, F + 0.745), (x, y, F + 0.86), 0.055, colour=(236, 150, 60), sides=8, glow=True, ends=True)
    goods.rod((x, y, F + 0.86), (x, y, F + 0.89), 0.06, colour=IRON, sides=8, ends=True)
for x, y in ((-3.0, 4.35), (1.0, 1.8)):
    goods.rod((x, y, F + 0.745), (x, y, F + 0.757), 0.125, colour=(230, 228, 220), sides=12, ends=True)

# the stall under the loft, with its gate and straw
ST_X, ST_Y0, ST_Y1 = 2.75, 0.05, 2.95


def board_wall(axis, at, a, b, high=1.3):
    """A wall of upright boards at `at` of `axis`, from a to b along the other axis."""
    n = max(1, round((b - a) / 0.19))
    for i in range(n):
        u0, u1 = a + (b - a) * i / n + 0.006, a + (b - a) * (i + 1) / n - 0.006
        low, up = np.array((0.0, 0.0, F + 0.04)), np.array((0.0, 0.0, F + high - 0.02 * (i % 2)))
        low[axis], up[axis] = at - 0.022, at + 0.022
        low[1 - axis], up[1 - axis] = u0, u1
        goods.box(low, up, 'sw_barnwood4', (225, 190, 150), rate=1.0, shift=(i * 0.23, 0), faces='xXyYZ')
    for z in (0.3, high - 0.2):
        low, up = np.array((0.0, 0.0, F + z)), np.array((0.0, 0.0, F + z + 0.09))
        low[axis], up[axis] = at - 0.04, at + 0.04
        low[1 - axis], up[1 - axis] = a, b
        goods.box(low, up, 'cj_darkwood')
    low, up = np.array((0.0, 0.0, F)), np.array((0.0, 0.0, F + high))
    low[axis], up[axis] = at - 0.04, at + 0.04
    low[1 - axis], up[1 - axis] = a, b
    goods.collide(low, up)


board_wall(1, ST_Y0, ST_X, 4.45)
board_wall(1, ST_Y1, ST_X, 4.45)
board_wall(0, ST_X, ST_Y0, 1.0)
board_wall(0, ST_X, 1.0, 2.1, 1.18)
board_wall(0, ST_X, 2.1, ST_Y1)
goods.rod((ST_X - 0.05, 1.05, F + 0.32), (ST_X - 0.05, 2.05, F + 0.98), 0.03, 'cj_darkwood', sides=4)  # the brace of the gate
for y in (ST_Y0, 1.0, 2.1, ST_Y1):
    goods.box((ST_X - 0.07, y - 0.07, F), (ST_X + 0.07, y + 0.07, F + 1.45), 'cj_darkwood', solid=True)
for y in (1.05,):
    for z in (0.35, 1.0):
        goods.box((ST_X - 0.055, y, F + z), (ST_X - 0.04, y + 0.3, F + z + 0.04), colour=IRON)
goods.sign('stall', (ST_X - 0.048, 1.55, F + 0.92), (-1, 0, 0), 0.6, 0.17)
goods.face([(ST_X + 0.04, ST_Y0 + 0.04, F + 0.012), (4.48, ST_Y0 + 0.04, F + 0.012), (4.48, ST_Y1 - 0.04, F + 0.012),
            (ST_X + 0.04, ST_Y1 - 0.04, F + 0.012)], UP, STRAW, colour=(230, 200, 130))
# a hay rack and a bucket in the stall
for i in range(8):
    y = 0.5 + i * 0.2
    goods.rod((4.42, y, F + 0.85), (4.12, y, F + 1.4), 0.014, colour=IRON, sides=4)
goods.rod((4.12, 0.45, F + 1.4), (4.12, 1.95, F + 1.4), 0.02, colour=IRON, sides=4)
for y, z in ((0.7, 1.1), (1.15, 1.05), (1.6, 1.12)):
    goods.box((4.24, y - 0.2, F + z - 0.1), (4.4, y + 0.2, F + z + 0.18), STRAW, (240, 214, 140), turn=12, rate=2.0)
goods.rod((3.2, 2.55, F), (3.2, 2.55, F + 0.3), 0.14, colour=(130, 140, 148), sides=12, radius_b=0.18)
goods.face([(3.2 + 0.165 * math.cos(t), 2.55 + 0.165 * math.sin(t), F + 0.25) for t in np.linspace(0, 2 * math.pi, 13)[:12]], UP,
           colour=(70, 96, 110))


def on_hook(y, z):
    goods.rod((4.51, y, z), (4.33, y, z + 0.02), 0.018, colour=IRON, sides=4)


# tack on the wall above the stall: a horse collar, two bridles, a coil of rope, and a saddle on the partition
goods.box((4.43, 0.15, F + 1.98), (4.52, 2.85, F + 2.08), 'cj_darkwood', faces='xyYzZ')
on_hook(0.5, F + 2.02)
goods.loop((4.31, 0.5, F + 1.68), (-1, 0, 0), 0.19, 0.31, 0.055, (96, 62, 40), sides=12)
goods.loop((4.26, 0.5, F + 1.68), (-1, 0, 0), 0.19, 0.31, 0.018, (200, 170, 90), sides=12)
for y in (1.15, 1.6):
    on_hook(y, F + 2.02)
    goods.loop((4.32, y, F + 1.78), (-1, 0, 0), 0.09, 0.24, 0.012, (74, 46, 30), sides=10)
    goods.loop((4.31, y, F + 1.62), (-1, 0, 0), 0.11, 0.05, 0.012, (74, 46, 30), sides=8)
    for dy in (-0.1, 0.1):
        goods.loop((4.3, y + dy, F + 1.57), (-1, 0, 0), 0.03, 0.035, 0.007, (190, 192, 196), sides=6)
    goods.loop((4.33, y, F + 1.35), (-1, 0, 0), 0.08, 0.22, 0.01, (74, 46, 30), sides=8, start=180, end=360)
for k, r in enumerate((0.21, 0.185, 0.16)):
    on_hook(2.3, F + 2.02)
    goods.loop((4.34 - 0.02 * k, 2.3, F + 1.99 - r), (-1, 0, 0), r * 0.85, r, 0.016, ROPE, sides=12)
# the saddle: its seat, seen from the side, with the horn in front and the high back
seat = [(-0.27, 0.0), (-0.3, 0.13), (-0.25, 0.25), (-0.19, 0.24), (-0.1, 0.12), (0.04, 0.1), (0.15, 0.15), (0.19, 0.24),
        (0.23, 0.25), (0.26, 0.13), (0.3, 0.0), (0.12, 0.035), (-0.1, 0.035)]
goods.outline(seat, (3.45, ST_Y1, F + 1.31), (1, 0, 0), (0, 1, 0), 0.24, (205, 120, 70), 'cj_darkwood', rim=(150, 82, 46))
goods.rod((3.67, ST_Y1, F + 1.55), (3.67, ST_Y1, F + 1.63), 0.022, 'cj_darkwood', (150, 82, 46), ends=True)
goods.rod((3.67, ST_Y1, F + 1.63), (3.67, ST_Y1, F + 1.655), 0.045, 'cj_darkwood', (205, 120, 70), ends=True)
flap = [(-0.17, 0.33), (0.19, 0.33), (0.22, 0.18), (0.14, 0.05), (-0.02, 0.0), (-0.15, 0.08)]
for y in (ST_Y1 - 0.135, ST_Y1 + 0.135):
    goods.outline(flap, (3.44, y, F + 1.01), (1, 0, 0), (0, 1, 0), 0.025, (165, 95, 55), 'cj_darkwood', rim=(110, 62, 34))
for y in (ST_Y1 - 0.16, ST_Y1 + 0.16):
    goods.loop((3.44, y + (y - ST_Y1) * 0.15, F + 0.82), (0, 1, 0), 0.06, 0.085, 0.01, (190, 192, 196), sides=8)
    goods.rod((3.44, y, F + 1.03), (3.44, y, F + 0.9), 0.012, colour=(96, 54, 28), sides=4)

# the hay wagon, pushed into the corner beside the door
WX0, WX1, WY0, WY1 = 1.95, 4.05, 4.3, 5.55
goods.box((WX0, WY0, F + 0.52), (WX1, WY1, F + 0.62), 'sw_barnwood4', (190, 150, 110), rate=1.0)
for y in (WY0 + 0.03, WY1 - 0.03):
    for x in (WX0 + 0.05, (WX0 + WX1) / 2, WX1 - 0.05):
        goods.box((x - 0.035, y - 0.03, F + 0.62), (x + 0.035, y + 0.03, F + 1.02), 'cj_darkwood', faces='xXyYZ')
    goods.box((WX0, y - 0.022, F + 0.88), (WX1, y + 0.022, F + 0.98), 'sw_barnwood4', (190, 60, 45))
for x in (WX0 + 0.4, WX1 - 0.4):
    for y, out in ((WY0 - 0.07, -1), (WY1 + 0.07, 1)):
        goods.loop((x, y, F + 0.38), (0, 1, 0), 0.35, 0.35, 0.032, (255, 215, 180), 'cj_darkwood', sides=14)
        for t in np.linspace(0, math.pi, 5)[:4]:
            d = np.array((math.cos(t), 0, math.sin(t))) * 0.33
            goods.rod(np.array((x, y, F + 0.38)) - d, np.array((x, y, F + 0.38)) + d, 0.017, colour=(128, 34, 24), sides=4)
        goods.rod((x, y - 0.05, F + 0.38), (x, y + 0.05, F + 0.38), 0.06, colour=IRON, sides=8, ends=True)
    goods.rod((x, WY0, F + 0.38), (x, WY1, F + 0.38), 0.03, colour=IRON)
goods.rod((WX0, 4.93, F + 0.5), (WX0 - 0.5, 4.93, F + 0.06), 0.035, 'cj_darkwood', sides=4)
goods.collide((WX0 - 0.5, WY0 - 0.11, F), (WX1, WY1 + 0.11, F + 1.02))
for x, turn in ((2.5, 90), (3.5, 94)):
    low, up = (x - 0.24, 4.93 - 0.47, F + 0.62), (x + 0.24, 4.93 + 0.47, F + 1.02)
    goods.box(low, up, STRAW, (250, 226, 158), faces='xXyYZ', rate=1.1, turn=turn)

# churns and forks in the east corner beside the stage
for x, y in ((4.02, -8.25), (3.6, -8.3)):
    goods.rod((x, y, F), (x, y, F + 0.45), 0.16, colour=(112, 120, 126), sides=12)
    goods.rod((x, y, F + 0.45), (x, y, F + 0.56), 0.16, colour=(112, 120, 126), sides=12, radius_b=0.09)
    goods.rod((x, y, F + 0.56), (x, y, F + 0.66), 0.09, colour=(112, 120, 126), sides=12)
    goods.rod((x, y, F + 0.66), (x, y, F + 0.69), 0.12, colour=(84, 90, 96), sides=12, ends=True)
goods.collide((3.42, -8.48, F), (4.2, -8.08, F + 0.7))
for y, lean in ((-7.55, 0.0), (-7.2, 0.05)):  # a fork and a rake
    goods.rod((4.12, y, F + 0.02), (4.42, y + lean, F + 1.55), 0.018, 'cj_darkwood', (230, 200, 160), sides=5)
for dy in (-0.09, 0, 0.09):
    goods.rod((4.12, -7.55 + dy, F + 0.27), (4.07, -7.55 + dy, F + 0.01), 0.01, colour=IRON, sides=4)
goods.rod((4.12, -7.64, F + 0.27), (4.12, -7.46, F + 0.27), 0.012, colour=IRON, sides=4)
goods.rod((4.12, -7.37, F + 0.06), (4.12, -7.03, F + 0.06), 0.02, colour=IRON, sides=4)
for i in range(6):
    goods.rod((4.12, -7.34 + 0.056 * i, F + 0.06), (4.08, -7.34 + 0.056 * i, F), 0.008, colour=IRON, sides=4)

# horseshoes over the door, inside and outside, with the open end up
def horseshoe(goods, y, n):
    z = DOOR_TOP + 0.33
    goods.loop((0, y, z), (0, n, 0), 0.12, 0.14, 0.024, (178, 180, 186), sides=10, start=130, end=410)
    for x in (-0.077, 0.077):
        goods.rod((x, y, z + 0.107), (x * 1.35, y, z + 0.135), 0.026, colour=(178, 180, 186), sides=4, ends=True)
    for t in (170, 215, 325, 370):
        a = math.radians(t)
        goods.rod((0.12 * math.cos(a), y + n * 0.024, z + 0.14 * math.sin(a)), (0.12 * math.cos(a), y + n * 0.03, z + 0.14 * math.sin(a)),
                  0.009, colour=(40, 38, 36), sides=4, ends=True)


horseshoe(goods, 6.15, -1)
outer_shoe = Mesh()
horseshoe(outer_shoe, 6.69, 1)
outer_shoe.make('ar_barn_shoe', wall=True)

# the prize quilt on its rod, with its ribbon
QX, QZ0, QZ1, QY = 2.75, F + 1.35, F + 3.0, 6.17
goods.face([(QX - 0.82, QY, QZ0), (QX + 0.82, QY, QZ0), (QX + 0.82, QY, QZ1), (QX - 0.82, QY, QZ1)], (0, -1, 0), 'ar_quilt',
           [(0, 1), (1, 1), (1, 0), (0, 0)])
goods.rod((QX - 0.92, QY - 0.02, QZ1 + 0.02), (QX + 0.92, QY - 0.02, QZ1 + 0.02), 0.025, 'cj_darkwood', sides=6, ends=True)
goods.sign('ribbon', (QX + 0.66, QY - 0.012, QZ0 + 0.3), (0, -1, 0), 0.2, 0.25)
goods.make('ar_barn_goods')

# ---- strings of coloured bulbs
lights = Mesh()
BULBS = ((255, 70, 56), (255, 208, 64), (86, 214, 92), (80, 150, 255), (255, 140, 40), (255, 244, 214))


def string(mesh, a, b, sag, count, first=0):
    a, b = np.asarray(a, float), np.asarray(b, float)
    at = lambda t: a + (b - a) * t - UP * sag * 4 * t * (1 - t)
    for i in range(10):
        mesh.rod(at(i / 10), at((i + 1) / 10), 0.006, colour=(34, 32, 30), sides=3)
    for i in range(count):
        q = at((i + 0.5) / count)
        colour = BULBS[(i + first) % len(BULBS)]
        mesh.rod(q - UP * 0.012, q - UP * 0.045, 0.017, colour=(40, 38, 36), sides=4)
        top, bottom, m = q - UP * 0.04, q - UP * 0.13, q - UP * 0.094
        ring = [m + np.array((math.cos(t), math.sin(t), 0)) * 0.041 for t in np.linspace(0, 2 * math.pi, 7)[:6]]
        for k in range(6):
            r, s = ring[k], ring[(k + 1) % 6]
            for tip, up in ((top, 1), (bottom, -1)):
                n = (r + s) / 2 - m + UP * 0.02 * up
                mesh.face([tip, r, s], n, colour=colour, glow=True)


# over the dance floor and the stage, from wall to wall under the tie beams
for i, y in enumerate((-6.9, -4.2)):
    string(lights, (-4.36, y, TIE), (4.36, y, TIE), 0.75, 17, i)
string(lights, (-4.36, -6.9, TIE), (4.36, -4.2, TIE), 0.7, 18, 2)
string(lights, (-4.36, -4.2, TIE), (4.36, -1.6, TIE - 0.3), 0.6, 17, 4)
string(lights, (4.36, -4.2, TIE), (-4.36, -1.6, TIE - 0.3), 0.6, 17, 1)
# under the hayloft
for i, y in enumerate((0.2, 3.3)):
    string(lights, (-4.34, y, LOFT_UNDER - 0.14), (4.34, y, LOFT_UNDER - 0.14), 0.3, 16, i + 3)
string(lights, (-4.34, 1.9, LOFT_UNDER - 0.14), (4.34, 1.9, LOFT_UNDER - 0.14), 0.3, 15, 5)
# one short string in the hayloft, on the beam with the names
string(lights, (-3.0, NAMES_Y - 0.14, NAMES_Z), (0.9, NAMES_Y - 0.14, NAMES_Z), 0.12, 6, 1)
lights.make('ar_barn_lights')

# ---- the two windows
for x, y, facing, deep in WINDOWS:
    sets.window(p, (x, y, F), facing, wall=deep, drapes='half', frame=(196, 184, 160), cloth='ar_cloth', seed=int(x > 0), **WINDOW)

# ---- the front doors
LEFT_DOOR = p.door('barn', (-1.2, DOOR_Y, F), 0)
RIGHT_DOOR = p.door('barn', (1.2, DOOR_Y, F), 180)
p.opening((-DOOR_HALF, 6.1, F), (DOOR_HALF, 6.8, DOOR_TOP))

# ---- the photos of the last dances: pictures of this barn and its land, taken in the game, one for each year
YEARS = list(range(1953, 1993))


def arms_down(thing, model):
    """Let the arms of a person hang. In the model files the arms stand out from the body."""
    b = assets.files().get(model + '.dff')
    clump = next((s, e) for k, s, e, _ in dff.chunks(b, 0, len(b)) if k == dff.CLUMP)
    frames = next((s, e) for k, s, e, _ in dff.chunks(b, *clump) if k == dff.FRAMES)
    bones = dff._bones(b, list(dff.chunks(b, *frames)))
    for part in thing.parts:
        if part.bone is None:
            continue
        part.v = part.v.copy()
        for side, first in ((1, 32), (-1, 22)):                             # upper arm, forearm, hand and fingers
            upper = part.v[part.bone == bones[first]]
            hand = part.v[np.isin(part.bone, [bones[first + k] for k in (2, 3, 4) if first + k in bones])]
            if not len(upper) or not len(hand):
                continue
            shoulder = upper[np.argsort(side * upper[:, 1])[:max(3, len(upper) // 4)]].mean(0)
            reach = hand.mean(0) - shoulder
            turn = max(0.0, math.atan2(side * reach[1], -reach[2]) - math.radians(11))
            arm = np.isin(part.bone, [bones[first + k] for k in range(5) if first + k in bones])
            y, z = part.v[arm, 1] - shoulder[1], part.v[arm, 2] - shoulder[2]
            c, n = math.cos(turn), math.sin(turn) * side
            part.v[arm, 1], part.v[arm, 2] = shoulder[1] + c * y + n * z, shoulder[2] - n * y + c * z
    return thing


def dancers(*couples, watching=()):
    """People for a photo. couples: (x, y, degrees, man, woman), two who face each other across the point (x, y). watching: (x, y,
    model, x and y of what that one looks at)."""
    out = []
    for x, y, turn, man, woman in couples:
        d = np.array((math.cos(math.radians(turn)), math.sin(math.radians(turn)), 0)) * 0.27
        here = np.array((x, y, F))
        for model, at, other in ((man, here - d, here + d), (woman, here + d, here - d)):
            out.append(arms_down(film.person(model, p.world(at)[0], p.world(other)[0], arms_down=False), model))
    for x, y, model, tx, ty in watching:
        out.append(arms_down(film.person(model, p.world((x, y, F))[0], p.world((tx, ty, F))[0], arms_down=False), model))
    return out


# Each shot: the eye and the target, both as (x, y, height above the floor), the field of view, and who is in it. The first six are
# for the years before the barn had loudspeakers.
OLD_SHOTS = (
    ((0.3, -1.0, 1.75), (-0.2, -5.0, 0.95), 62, dancers((-1.1, -3.9, 20, 'cwmofr', 'cwfofr'), (0.8, -4.6, 160, 'cwmyhb1', 'cwfyfr2'),
                                                        (0.1, -5.8, 0, 'swmori', 'swfori'), watching=((2.2, -5.4, 'cwmohb1', 0, -4),))),
    ((-2.2, -2.2, 1.65), (0.6, -5.2, 0.95), 58, dancers((-0.3, -3.8, 100, 'cwmyfr', 'cwfyhb'), (1.5, -4.9, 40, 'cwmyhb2', 'swfyri'),
                                                        watching=((0.2, -6.2, 'cwfohb', -1, -3), (1.0, -6.3, 'cwmohb2', -1, -3),
                                                                  (-1.9, -5.9, 'swmost', 0, -3)))),
    ((0.0, -2.6, 1.55), (0.0, -6.0, 1.05), 66, dancers(watching=((-1.7, -5.7, 'cwfofr', 0, -2.6), (-1.05, -5.95, 'cwmofr', 0, -2.6),
                                                                 (-0.4, -5.75, 'cwfyfr1', 0, -2.6), (0.3, -5.95, 'cwmyhb1', 0, -2.6),
                                                                 (0.95, -5.7, 'swfost', 0, -2.6), (1.65, -5.9, 'cwmohb1', 0, -2.6)))),
    ((2.3, -1.4, 1.7), (-0.9, -5.0, 0.9), 55, dancers((-0.6, -4.3, 60, 'cwmohb2', 'cwfohb'), (-1.6, -5.6, 150, 'swmocd', 'cwfyfr1'),
                                                      (0.9, -3.2, 10, 'cwmyhb2', 'cwfyhb'))),
    ((-0.6, -6.3, 1.9), (0.3, -2.0, 0.9), 70, dancers((-0.7, -4.0, 80, 'swmyri', 'swfyst'), (1.3, -3.6, 140, 'cwmofr', 'cwfofr'),
                                                      (-0.2, -2.2, 30, 'cwmyfr', 'cwfyfr2'), watching=((2.2, -1.9, 'cwmohb1', 0, -4),))),
    ((-1.6, -2.6, 1.6), (0.8, -4.4, 1.0), 52, dancers((0.3, -3.9, 45, 'cwmohb1', 'swfori'), (1.5, -4.9, 120, 'swmori', 'cwfohb'),
                                                      watching=((1.9, -3.0, 'cwfyhb', 0, -4),))),
)
NEW_SHOTS = (
    ((0.2, -0.8, 1.8), (0.0, -5.6, 0.9), 60, dancers((-1.2, -3.8, 30, 'cwmyhb2', 'cwfyfr1'), (1.0, -3.4, 120, 'cwmofr', 'cwfofr'),
                                                     (-0.1, -5.2, 0, 'cwmyfr', 'swfyst'))),
    ((-2.3, -3.0, 1.7), (1.0, -5.8, 0.95), 62, dancers((0.0, -4.6, 135, 'swmost', 'swfost'), (1.4, -5.5, 45, 'cwmohb2', 'cwfyhb'),
                                                       watching=((-1.2, -6.1, 'cwfohb', 1, -3), (0.2, -6.2, 'cwmyhb1', 1, -3)))),
    ((1.8, -2.0, 1.65), (-1.2, -5.6, 0.95), 60, dancers((-0.4, -4.2, 50, 'cwmyhb1', 'swfyri'), watching=(
        (-1.6, -5.9, 'cwmofr', 1, -3), (-0.9, -6.2, 'cwfofr', 1, -3), (0.3, -6.1, 'cwfyfr2', 0, -3), (-2.0, -4.9, 'swmocd', 0, -4)))),
    ((0.1, -2.2, 1.6), (0.0, -5.8, 1.0), 68, dancers((-1.3, -4.4, 0, 'cwmohb1', 'cwfofr'), (1.3, -4.4, 180, 'cwmyfr', 'cwfyfr1'),
                                                     watching=((-0.3, -6.1, 'swmyri', 0, -2), (0.35, -6.1, 'swfori', 0, -2)))),
    ((-1.9, -0.9, 1.9), (0.5, -5.0, 0.8), 58, dancers((-0.6, -3.0, 70, 'swmori', 'cwfyhb'), (0.9, -4.3, 10, 'cwmyhb2', 'cwfyfr2'),
                                                      (-0.5, -5.4, 110, 'cwmofr', 'cwfohb'))),
    ((2.2, -4.2, 1.7), (-1.4, -5.0, 0.9), 62, dancers((-0.5, -4.4, 20, 'swmocd', 'swfyst'), (0.6, -5.6, 100, 'cwmyfr', 'cwfyhb'),
                                                      (-1.6, -3.4, 0, 'cwmohb2', 'swfost'))),
)
# June 1958: Darlene and Wes are the young couple in front
SHOT_1958 = ((0.1, -1.0, 1.65), (-0.1, -4.6, 0.95), 52, dancers((0.0, -3.9, 0, 'cwmyfr', 'cwfyfr1'), (-1.3, -5.3, 40, 'cwmofr', 'cwfofr'),
                                                               (1.2, -5.5, 140, 'cwmohb1', 'cwfohb')))


def shot_of(shot, speakers):
    eye, target, fov, people = shot
    left_out = [p.doors, [] if speakers else [SPEAKER_MODEL, radio]]
    things = [t for t in p.things() if not any(t is q for some in left_out for q in some)]
    at = lambda q: p.world((q[0], q[1], F + q[2]))[0]
    return scene.picture(things + people, at(eye), at(target), (480, 375), fov).resize((240, 188), Image.LANCZOS)


def photo_board():
    """Forty small prints in rows of eight. The last frame is empty, for this year."""
    board = Image.new('RGB', (1024, 1024), (92, 66, 44))  # the frame shows its upper 640 rows
    d = ImageDraw.Draw(board)
    taken = {}
    for i, year in enumerate(YEARS):
        x, y = 4 + (i % 8) * 127, 4 + (i // 8) * 127
        d.rectangle((x, y, x + 121, y + 121), fill=(232, 224, 204))
        if year < 1992:
            if year == 1958:
                shot, speakers = SHOT_1958, False
            else:
                shot, speakers = (OLD_SHOTS[i % 6], False) if year < 1975 else (NEW_SHOTS[i % 6], True)
            if id(shot) not in taken:  # the same shot is printed for several years
                taken[id(shot)] = shot_of(shot, speakers)
            image = taken[id(shot)]
            if (i // 6) % 2 and year != 1958:
                image = ImageOps.mirror(image)
            w, h = image.size
            z = 0.03 * ((i * 7) % 3)  # not every print shows the same cut
            image = image.crop((int(w * z * ((i % 3) / 2)), int(h * z / 2), int(w * (1 - z * (1 - (i % 3) / 2))), int(h * (1 - z / 2))))
            image = ImageEnhance.Contrast(ImageEnhance.Brightness(image.resize((114, 90), Image.LANCZOS)).enhance(1.2)).enhance(1.1)
            grey = ImageOps.grayscale(image)
            if year < 1970:
                image = ImageOps.colorize(grey, (52, 32, 18), (244, 222, 180))
            elif year < 1983:
                image = Image.blend(image, ImageOps.colorize(grey, (60, 30, 20), (255, 225, 170)), 0.4)
            board.paste(image, (x + 4, y + 4))
        centred(d, (x, y + 92, x + 122, y + 116), str(year), font(20, 'segoepr'), (44, 34, 28))
    return board


p.texture('ar_photos', photo_board())
wall_of_photos = Mesh()
PX, PZ, PW, PH = -2.82, F + 1.78, 2.56, 1.60
PY = 6.245
c = [(PX - PW / 2, PY, PZ - PH / 2), (PX + PW / 2, PY, PZ - PH / 2), (PX + PW / 2, PY, PZ + PH / 2), (PX - PW / 2, PY, PZ + PH / 2)]
wall_of_photos.face(c, (0, -1, 0), 'ar_photos', [(0, 0.625), (1, 0.625), (1, 0), (0, 0)], (255, 255, 255))
wall_of_photos.box((PX - PW / 2 - 0.05, PY, PZ - PH / 2 - 0.05), (PX + PW / 2 + 0.05, 6.33, PZ + PH / 2 + 0.05), 'cj_darkwood', faces='xXzZ')
wall_of_photos.sign('title', (PX, PY, PZ + PH / 2 + 0.21), (0, -1, 0), 2.1, 0.26)
wall_of_photos.make('ar_barn_photos')

# ---- outside: the painted board and a string of bulbs on the edge of the porch roof, which faces the road
def painted_board():
    image = pictures.crop(p.building.archive, 'sjmbigold2', size=(512, 512)).convert('RGB').crop((0, 0, 512, 128))
    image = Image.blend(image, Image.new('RGB', image.size, (236, 224, 190)), 0.76)  # limewash, with the planks showing through
    d = ImageDraw.Draw(image)
    paint = np.random.default_rng(4)
    for text, y, size, colour in (('DANCE SATURDAY', 4, 50, (138, 26, 20)), ('7 PM', 62, 54, (30, 40, 70))):
        f = font(size, 'comicbd')
        while d.textlength(text, font=f) > 0.92 * 512:
            f = font(f.size - 2, 'comicbd')
        x = 256 - d.textlength(text, font=f) / 2
        for letter in text:  # each letter a little higher or lower, as by hand
            d.text((x, y + paint.integers(-2, 3)), letter, font=f, fill=colour)
            x += d.textlength(letter, font=f)
    return image


p.texture('ar_board', painted_board())
porch = Mesh()
EAVE_Y, EAVE_TOP = 9.7, -1.73  # the front edge of the porch roof
W, Z0, Z1 = 1.9, EAVE_TOP - 0.1, EAVE_TOP + 0.85
porch.face([(W, EAVE_Y + 0.05, Z0), (-W, EAVE_Y + 0.05, Z0), (-W, EAVE_Y + 0.05, Z1), (W, EAVE_Y + 0.05, Z1)], (0, 1, 0), 'ar_board',
           [(0, 1), (1, 1), (1, 0), (0, 0)])
porch.box((-W - 0.05, EAVE_Y, Z0 - 0.04), (W + 0.05, EAVE_Y + 0.045, Z1 + 0.04), 'cj_darkwood', faces='xXyzZ')
for i, (a, b) in enumerate(((-4.7, -1.6), (-1.6, 1.7), (1.7, 4.95))):
    string(porch, (a, EAVE_Y + 0.03, EAVE_TOP - 0.34), (b, EAVE_Y + 0.03, EAVE_TOP - 0.34), 0.16, 6, 2 * i)
porch.make('ar_barn_porch', wall=True)

# ---- the zone of Open San Andreas
ANGLE = math.degrees(math.atan2(p.building.rows[0, 1], p.building.rows[0, 0]))


def turned_box(x0, y0, x1, y1):
    c = p.world(((x0 + x1) / 2, (y0 + y1) / 2, 0))[0]
    z = p.building.position[2]
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (c[0] - (x1 - x0) / 2, c[1] - (y1 - y0) / 2, z + F - 0.3, c[0] + (x1 - x0) / 2,
                                               c[1] + (y1 - y0) / 2, z + CEILING + 0.2)


p.ini = '''[Indoor.BarnDance]
Box=%s
Rotation=%.2f
NameText=Saturday Barn
Sky=4
Windows=1
''' % (turned_box(-4.6, -8.8, 4.6, 6.4), ANGLE % 180)

stairs.add(p, ((STAIR_X0 + STAIR_X1) / 2, STAIR_FOOT, F), ((STAIR_X0 + STAIR_X1) / 2, EDGE, LOFT), STAIR_X1 - STAIR_X0, STEPS)

# ---- the people: the woman who runs it, the man who sweeps, two guests in the evening
h = life.Home(p)
for name, x, y in (('street', 0.0, 9.9), ('door', 0.0, 5.6), ('hall', -0.3, 3.0), ('tables', -0.4, 1.9), ('floor', -0.4, -2.6),
                   ('front', -0.2, -5.7), ('barend', -3.6, 3.0), ('bar', -3.65, 1.2), 
                   ('west', -3.0, -4.3)):
    h.point(name, x, y, F)
h.link('street', 'door', 'hall', 'tables', 'floor', 'front')
h.link('hall', 'barend', 'bar')
h.link('floor', 'west')
h.spot('serve', 'bar', (-3.65, 0.95), (1, 0), 'stand', F)
h.spot('count', 'bar', (-3.65, 0.3), (1, 0), 'look', F)
h.spot('sweep', 'floor', (0.9, -3.2), (-0.6, -0.8), 'look', F)
h.spot('sweep2', 'front', (-1.0, -5.6), (1, 0), 'stand', F)
h.spot('bale', 'west', (-4.05, -4.35), (1, 0), 'sit', F, up=0.08)
h.spot('watch', 'floor', (1.3, -1.9), (-0.4, -1), 'talk', F)
h.spot('at_bar', 'tables', (-2.2, 1.3), (-1, 0), 'look', F)
h.away(*(9.0, 17.0, -5.0))
h.away(*(-9.0, 18.0, -4.8))
h.person(196, 'woman', {10: 'count', 17: 'serve', 1: 'out'})
h.person(158, 'man', {8: 'sweep', 11: 'sweep2', 14: 'sweep', 17: 'out', 19: 'bale', 1: 'out'})
h.person(197, 'woman', {19: 'watch', 0: 'out'})
h.person(160, 'man', {19: 'at_bar', 23: 'out'})
h.away_during()

music.add(p, 'radio', (-4.25, 2.06, F + 1.65), 'K-Rose', hours=(18, 1), volume=0.55, reach=20,
          speakers=[(x, y + 0.2, STAGE + 0.7) for x, y in SPEAKERS])

# ---- what must work
# The hall is open to the roof over the dance floor. In the check of the upper floor, the plan is filled from the hayloft down the
# stair, so this open space is reported as floor. The rail at the edge of the loft is solid, and we test that in over_the_edge().
for words in ('without a visible floor at [ -569.8', 'without a visible floor at [ -571.4', 'without a visible floor at [ -569. ',
              'without a visible floor at [ -568.5', 'without a visible floor at [ -566.1', 'without a visible floor at [ -569.3',
              'without a visible floor at [ -566.4', 'without a visible floor at [ -566.3', 'without a visible floor at [ -567.2',
              'people fall through a hole of 56.', 'walk through ar_barn_shell, 6.1 x', 'walk through ar_barn_shell, 6.0 x',
              'walk through ar_barn_hay, 2.1 x', 'walk through ar_barn_hay, 1.2 x', 'walk through ar_barn_lights, 1.1 x'):
    p.explain(words, 'the open space over the dance floor, seen from the hayloft, which has a rail')


def over_the_edge():
    """Places at the height of the hayloft that people can reach beyond its edge, apart from the stair."""
    doors = [t.name for t in p.doors]
    low, high = p.box(4.0)
    space = checks.Space([t for t in p.things() if t.name not in doors], low, high)
    reached = space.walk(space.floor(p.street))
    cells = np.argwhere(reached) * checks.CELL + space.low + checks.CELL / 2
    q = p.building.local(cells)
    out = (abs(q[:, 2] - LOFT) < 0.4) & (q[:, 1] < EDGE - 0.15) & (q[:, 0] < STAIR_X0 - 0.1) & (abs(q[:, 0]) < 4.5) & (q[:, 1] > -8.7)
    return ['the hayloft: people reach %d places beyond its edge, for example %s' % (out.sum(), q[out][0].round(2))] if out.any() else []

p.street = p.world((0.0, 10.4, F + 0.3))[0]
spot = lambda x, y, z=F: p.world((x, y, z + 0.1))[0]
p.goals = {'inside the doors': spot(0.0, 5.2), 'on the dance floor': spot(-0.2, -3.8), 'before the stage': spot(0.0, -5.9),
           'behind the bar': spot(-3.75, 1.2), 'at the first table': spot(-2.6, 3.0), 'at the photos': spot(-2.6, 5.6),
           'at the quilt': spot(1.3, 5.6), 'at the stall gate': spot(2.1, 1.5), 'at the churns': spot(3.0, -7.6),
           'foot of the stair': spot(3.8, -7.2), 'up in the loft': spot(2.8, -0.4, LOFT), 'under the names': spot(-1.6, 1.7, LOFT),
           'at the hay doors': spot(0.5, 4.6, LOFT)}
eye = lambda x, y, z=F: p.world((x, y, z + 1.65))[0]
EYES = [eye(*q) for q in ((0.0, 5.3), (-0.3, 3.0), (-0.3, -0.5), (-0.3, -3.8), (0.0, -5.9), (-3.9, 1.3), (2.0, 3.6), (-3.0, 5.4),
                          (2.0, -7.0))] + [eye(x, y, LOFT) for x, y in ((3.6, -0.5), (0.0, 1.0), (0.0, 4.8), (-3.0, 0.0))]

# name: (eye, target, field of view) in the frame of the building
VIEWS = {
    'outside': ((3.0, 27.0, -3.2), (0.0, 9.0, -2.4), 52),  # from the road
    'door': ((0.6, 11.0, F + 1.9), (-0.2, 0.0, F + 1.4), 75),
    'entry': ((0.2, 5.6, F + 2.2), (-0.3, -4.0, F + 1.0), 95),
    'hall': ((0.6, -0.4, F + 2.7), (-0.4, -7.6, F + 0.9), 90),
    'stage': ((-0.4, -3.9, F + 1.8), (0.1, -7.8, F + 0.8), 75),
    'from_stage': ((-0.5, -8.0, F + 2.6), (0.2, 0.0, F + 0.8), 95),
    'west': ((2.4, -1.6, F + 2.0), (-4.3, -5.6, F + 0.6), 90),
    'east': ((-3.4, -2.0, F + 2.1), (4.0, -5.0, F + 1.2), 90),
    'bar': ((0.2, 3.0, F + 1.9), (-4.2, 0.6, F + 1.1), 75),
    'photos': ((-1.5, 3.2, F + 1.9), (-2.9, 6.2, F + 1.7), 72),
    'quilt': ((0.2, 2.6, F + 2.0), (3.0, 5.8, F + 1.4), 75),
    'stall': ((-0.2, 3.4, F + 2.1), (4.2, 0.8, F + 1.2), 80),
    'tables': ((1.6, 5.4, F + 2.3), (-1.4, 1.0, F + 0.5), 90),
    'stair': ((0.4, -7.6, F + 2.2), (4.2, -2.5, F + 1.8), 90),
    'loft': ((3.7, -0.6, LOFT + 1.8), (-2.2, 4.0, LOFT + 0.6), 90),
    'names': ((-0.9, 0.4, LOFT + 1.7), (-1.4, 2.5, LOFT + 2.2), 65),
    'from_loft': ((-1.0, -0.6, LOFT + 1.7), (0.3, -6.5, F + 0.8), 90),
    'loft_back': ((-1.5, 5.3, LOFT + 1.8), (1.0, -4.0, LOFT + 0.2), 95),
    'window': ((-1.0, 3.4, F + 1.8), (-4.6, 5.0, F + 1.9), 70),
    'saddle': ((3.2, 4.0, F + 2.0), (3.45, 2.9, F + 1.4), 60),
    'card': ((-1.9, 2.05, LOFT + 1.15), (-2.08, 2.55, LOFT + 0.47), 55),
}


def shot(name, size=(1600, 1000), swings=None):
    e, t, fov = VIEWS[name]
    return scene.picture(p.things(), p.world(e)[0], p.world(t)[0], size, fov, swings=swings)


def sheet(names, size=(800, 500), columns=2):
    out = Image.new('RGB', (columns * size[0], (len(names) + columns - 1) // columns * size[1]))
    for i, n in enumerate(names):
        out.paste(shot(n, size), (size[0] * (i % columns), size[1] * (i // columns)))
    return out


def progress():
    """Four views, and below them the sheet of photos at the size the game gets it."""
    views = sheet(('outside', 'entry', 'hall', 'from_stage'), (800, 450))
    photos = photo_board().crop((0, 0, 1024, 640)).resize((1600, 1000), Image.LANCZOS)
    out = Image.new('RGB', (1600, views.size[1] + photos.size[1]))
    out.paste(views, (0, 0))
    out.paste(photos, (0, views.size[1]))
    return out


def plans():
    """Each floor straight from above, with the circles of the doors."""
    z = p.building.position[2]
    out = Image.new('RGB', (2000, 1100))
    for i, (cut_at, look) in enumerate(((LOFT_UNDER - 0.2, F), (CEILING - 0.3, LOFT))):
        eye_ = p.world((0, -0.3, look + 24))[0]
        image = scene.picture(p.things(), eye_, p.world((0, -0.29, look))[0], (1000, 1100), 40, cut=z + cut_at, swings=p)
        out.paste(image, (1000 * i, 0))
    return out


if __name__ == '__main__':
    folder = p.save()
    if 'views' in sys.argv:
        for name in sys.argv[sys.argv.index('views') + 1:] or list(VIEWS):
            shot(name).save(os.path.join(OUT, 'view_%s.png' % name))
    elif 'plan' in sys.argv:
        plans().save(os.path.join(OUT, 'plan.png'))
    elif 'progress' in sys.argv:
        progress().save(os.path.join(OUT, 'progress.png'))
    else:
        problems = sets.clashes(p) + p.check(EYES) + checks.inside_out(p.building, p.original) + over_the_edge()
        print('\n'.join(problems) or 'every check passed')
        p.save()
    print(folder)
