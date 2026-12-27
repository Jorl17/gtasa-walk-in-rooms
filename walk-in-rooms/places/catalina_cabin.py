"""Catalina's cabin near Fern Ridge, as a home that people walk into after she has left for Liberty City.

There is a front room, where she planned her robberies, and a back room with her bed and her closet. The place is dirty and
damaged, and half packed."""
import copy
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import assets
import col
import cut
import dff
import pictures
import scene
import txd
from place import Place
import people as people_

p = Place('CatalinaCabin', 'ce_catshack', (874, -23), 12440)
building = p.building
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'CatalinaCabin')
UP = np.array((0.0, 0.0, 1.0))

# All positions are in the frame of the building. The porch and the front door are at -y.
FLOOR, CEILING = -2.07, 0.45
LEFT, RIGHT, FRONT, BACK = -6.14, 1.50, -2.94, 4.80  # the inner faces of the outer walls
SPLIT, SPLIT_END = 2.40, 2.50  # the two faces of the wall between the front room and the back room
DOORWAY = (-1.75, -0.75)
DOORWAY_TOP = FLOOR + 2.07
FRONT_DOOR = (-3.05, -1.91, -2.055, 0.09)  # the opening in the building: from x, to x, bottom, top
# The windows of the building: the axis through the wall, the glass, the inner face of our wall, from and to along the wall,
# bottom, top, and the u of the window texture at `from` and at `to`.
WINDOWS = ((1, -3.02, FRONT, -5.21, -3.97, -1.04, 0.09, 0.5, 1.0),
           (1, -3.03, FRONT, -0.91, 0.45, -1.05, 0.09, 0.0, 0.5),
           (0, -6.22, LEFT, -0.51, 2.30, -1.04, 0.09, 0.0, 1.0),
           (0, 1.58, RIGHT, -0.55, 2.25, -1.04, 0.09, 0.0, 1.0))

# ---- textures
for name, archive in (('sw_woodflloor', 'sw_shack2'), ('trail_wall3', 'trailers'), ('ab_wallpaper01', 'newcrak'),
                      ('ab_wall2', 'newcrak'), ('gen_scaffold_wood_under', 'logcabincs_t'), ('ah_skirtscum', 'newcrak'),
                      ('ab_rug', 'newcrak'), ('carp23s', 'newcrak'), ('ws_corr_metal2', 'crack_intkb'), ('bluemetal', 'crack_intkb'),
                      ('satchelcharge', 'satchel'), ('knife2', 'knifecur'),
                      ('shovel', 'shovel'), ('gun_chrome_shot2', 'chromegun'), ('alum_bat', 'bat')):
    p.texture(name, like=(archive, name))
# CJ's green bandana is one of his clothes, which are in their own archive.
assets.files()._archive(assets.GAME + 'models/player.img')
p.texture('ar_bandana', txd.decode(txd.load('bandanagang')['bandanagang']), plain=True)


def noisy(colour, size=(64, 64), spread=9, seed=1):
    noise = np.random.default_rng(seed).normal(0, spread, (size[1], size[0], 1))
    return Image.fromarray(np.clip(np.array(colour, float) + noise, 0, 255).astype(np.uint8))


for name, colour in (('ar_rope', (150, 122, 78)), ('ar_blackleather', (30, 26, 24)), ('ar_wax', (205, 190, 150)),
                     ('ar_tin', (120, 112, 100)), ('ar_cloth', (104, 34, 30)), ('ar_linen', (150, 140, 120)),
                     ('ar_case', (78, 52, 34)), ('ar_char', (22, 18, 15)), ('ar_steel', (168, 172, 180))):
    p.texture(name, noisy(colour), plain=True)


def window_texture():
    """The window of the building with glass that people can see through. The curtain that is painted on it stays faint."""
    image = np.array(txd.image(building.archive, 'sw_cabwin01', 256))
    light = image[..., :3].mean(2)
    image[..., 3] = np.where(light > 85, np.clip(70 + (light - 150) * 0.9, 55, 190), 255).astype(np.uint8)
    return Image.fromarray(image, 'RGBA')


p.texture('ar_cabwin', window_texture(), plain=True)

def old_paper():
    """The wallpaper of the game, faded, with stripes and marks of water."""
    paper_ = Image.fromarray(np.asarray(txd.image(p.archive, 'ab_wallpaper01', 256))[..., :3])
    a = np.asarray(Image.blend(paper_, paper_.convert('L').convert('RGB'), 0.6), float) * 0.82
    y, x = np.mgrid[0:256, 0:256]
    a *= 1 - 0.13 * ((x % 32) < 9)[..., None]
    a *= 1 - 0.07 * ((x % 32 == 12) | (x % 32 == 29))[..., None]
    # Large soft patches of damp and dirt.
    patches = np.random.default_rng(6).normal(128, 90, (7, 7)).clip(0, 255).astype(np.uint8)
    patches = np.asarray(Image.fromarray(patches).resize((256, 256), Image.BICUBIC), float)
    a *= 1 - np.clip(patches - 120, 0, None)[..., None] / 420
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


p.texture('ar_oldpaper', old_paper(), plain=True)


def broken_mirror():
    glass = Image.new('RGB', (256, 256), (74, 84, 90))
    d = ImageDraw.Draw(glass)
    d.polygon([(40, 0), (110, 0), (30, 140), (0, 150), (0, 60)], fill=(104, 116, 122))
    rng = np.random.default_rng(3)
    centre = (168, 96)
    for a in np.linspace(0, 2 * math.pi, 11)[:-1]:
        points = [centre]
        for k in range(1, 6):
            turn = a + rng.uniform(-0.18, 0.18)
            points.append((centre[0] + math.cos(turn) * k * 46, centre[1] + math.sin(turn) * k * 46))
        d.line(points, fill=(190, 200, 204), width=2)
    d.polygon([(168, 96), (214, 74), (222, 118), (186, 138)], fill=(20, 16, 14))  # a piece that fell out
    return glass


p.texture('ar_mirror', broken_mirror())


def smashed_screen():
    screen = Image.new('RGB', (128, 128), (34, 40, 40))
    d = ImageDraw.Draw(screen)
    rng = np.random.default_rng(5)
    centre = (76, 52)
    for a in np.linspace(0, 2 * math.pi, 10)[:-1] + rng.uniform(-0.2, 0.2, 9):
        d.line([centre, (centre[0] + math.cos(a) * 90, centre[1] + math.sin(a) * 90)], fill=(160, 172, 174), width=1)
    d.polygon([(64, 44), (80, 34), (92, 50), (86, 70), (68, 64)], fill=(4, 4, 4))
    return screen


p.texture('ar_screen', smashed_screen(), plain=True)

# ---- the pictures: the four robberies, and Claude, with whom she left
JOBS = {  # name: where it happened, and where the photo is taken from
    'liquor': ((255.0, -68.0, 1.6), (222.0, -112.0, 22.0)),
    'bank': ((2303.0, -16.0, 27.0), (2350.0, -52.0, 46.0)),
    'tanker': ((-76.0, -1134.0, 2.0), (-48.0, -1180.0, 20.0)),
    'betting': ((1290.0, 270.0, 20.0), (1250.0, 235.0, 40.0)),
}
COUNTY = ((-500, -1400), (2600, 700))
RED = (168, 22, 14)


def cached(name, make):
    path = os.path.join(OUT, name + '.png')
    if not os.path.exists(path):
        os.makedirs(OUT, exist_ok=True)
        make().save(path)
    return Image.open(path).convert('RGB')


def texture_picture(name, picture):
    """A texture of the place from a picture of any size. We stretch it to sides that the game can use."""
    p.texture(name, picture.resize((512, 512), Image.LANCZOS))


def aged(image, seed):
    """Stains and folds, as on paper that was handled with dirty hands."""
    rng = np.random.default_rng(seed)
    a = np.asarray(image.convert('RGB'), float) * (0.95, 0.9, 0.76)
    stains = Image.new('L', image.size, 0)
    d = ImageDraw.Draw(stains)
    for _ in range(9):
        x, y, r = rng.integers(0, image.width), rng.integers(0, image.height), rng.integers(8, 40)
        d.ellipse((x - r, y - r, x + r, y + r), outline=110, width=4)
    a *= 1 - np.asarray(stains.filter(ImageFilter.GaussianBlur(3)), float)[..., None] / 400
    for x in (image.width // 3, 2 * image.width // 3):
        a[:, x:x + 2] *= 0.75
    a[image.height // 2:image.height // 2 + 2] *= 0.75
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def ring(d, x, y, r, width=5):
    """A circle made by hand, two turns that do not quite meet."""
    d.ellipse((x - r, y - r, x + r, y + r), outline=RED, width=width)
    d.arc((x - r - 5, y - r + 3, x + r + 3, y + r + 6), 20, 300, fill=RED, width=width - 2)


def cross(d, x, y, r, width=5):
    d.line((x - r, y - r, x + r, y + r), fill=RED, width=width)
    d.line((x - r, y + r + 3, x + r - 2, y - r), fill=RED, width=width)


def job_sheet(job, seed):
    """A photo of the target taped above a part of the map of the game, with her marks."""
    target, eye = JOBS[job]
    photo = cached('photo_' + job, lambda: pictures.photo(eye, target, (440, 250), radius=200, fov=55, lod=True))
    low, high = (target[0] - 180, target[1] - 120), (target[0] + 180, target[1] + 120)
    chart = cached('map_' + job, lambda: pictures.state_map(low, high, (480, 320)))
    sheet = Image.new('RGB', (512, 640), (214, 201, 168))
    sheet.paste(chart, (16, 300))
    sheet.paste(photo, (36, 24))
    d = ImageDraw.Draw(sheet)
    for x, y in ((36, 24), (476, 24), (256, 24)):
        d.polygon([(x - 26, y - 10), (x + 24, y - 16), (x + 28, y + 12), (x - 22, y + 16)], fill=(196, 180, 134))
    x, y = pictures.on_map(*target[:2], low, high, (480, 320))
    ring(d, x + 16, y + 300, 44)
    # The way in and the way out.
    d.line([(30, 600), (150, 560), (x - 40, y + 360), (x + 4, y + 322)], fill=RED, width=5)
    for k in range(0, 200, 30):
        d.line((x + 40 + k, y + 318 + k // 2, x + 56 + k, y + 326 + k // 2), fill=(30, 36, 90), width=5)
    cross(d, 430, 250, 34, 8)  # done
    return aged(sheet, seed)


for i, job in enumerate(JOBS):
    texture_picture('ar_job_' + job, job_sheet(job, i + 3))


def county_map():
    chart = cached('map_county', lambda: pictures.state_map(*COUNTY, (930, 630)))
    sheet = Image.new('RGB', (962, 662), (214, 201, 168))
    sheet.paste(chart, (16, 16))
    d = ImageDraw.Draw(sheet)
    at = lambda q: tuple(v + 16 for v in pictures.on_map(q[0], q[1], *COUNTY, (930, 630)))
    home = at((874, -23))
    for target, _ in JOBS.values():
        x, y = at(target)
        d.line([home, (x, y)], fill=(110, 20, 14), width=3)
        ring(d, x, y, 24)
        cross(d, x, y, 12, 4)
    d.rectangle((home[0] - 9, home[1] - 9, home[0] + 9, home[1] + 9), fill=(20, 20, 20))
    ring(d, *home, 20, 4)
    return aged(sheet, 11)


texture_picture('ar_county', county_map())


def claude_picture():
    """A photo of Claude, on a card."""
    def make():
        parts = dff.read(assets.files().get('csclaude.dff'))
        model = scene.Thing('csclaude', 'csclaude', (0, 0, 0), None, parts, None)
        return scene.picture([model], (0.85, 0.12, 0.70), (0.0, 0.0, 0.66), (400, 440), 36, culling=False)
    face = cached('claude', make)
    card = Image.new('RGB', (448, 512), (226, 218, 198))
    card.paste(Image.blend(face, face.convert('L').convert('RGB'), 0.6), (24, 22))
    d = ImageDraw.Draw(card)
    d.line([(150, 478), (190, 468), (224, 492), (258, 468), (300, 478), (224, 508), (150, 478)], fill=RED, width=6)  # a heart
    return aged(card, 5)


texture_picture('ar_claude', claude_picture())


def burnt_picture():
    """A snapshot of the two of them at the lake, burnt at one side."""
    lake = cached('photo_lake', lambda: pictures.photo((-600, -500, 40), (-760, -700, 5), (440, 330), radius=350, old=True, lod=True))
    card = Image.new('RGB', (480, 380), (222, 214, 196))
    card.paste(lake, (20, 20))
    a = np.asarray(card, float)
    y, x = np.mgrid[0:380, 0:480]
    edge = x + 34 * np.sin(y / 23) + 18 * np.sin(y / 7)
    a = np.where((edge > 300)[..., None], a * 0.45 * (1.0, 0.7, 0.45), a)
    a = np.where((edge > 335)[..., None], (20, 15, 12), a)
    return Image.fromarray(a.astype(np.uint8))


texture_picture('ar_burnt', burnt_picture())


# ---- geometry
class Mesh:
    """Flat faces with textures, in the frame of the building, with collision when asked."""

    def __init__(self):
        self.v, self.t, self.uv, self.normal, self.day, self.night, self.mat, self.textures, self.solid = [], [], [], [], [], [], [], [], []

    def face(self, corners, texture, uv=None, normal=None, solid=False, shade=1.0):
        """A flat convex face. Without `uv`, the texture follows the two longer directions of the face, 1 repeat per metre."""
        c = np.asarray(corners, float)
        if normal is None:
            normal = np.cross(c[1] - c[0], c[2] - c[0])
        if np.linalg.norm(normal) < 1e-9:
            return  # a face without area
        normal = np.asarray(normal, float) / np.linalg.norm(normal)
        if uv is None:
            axis = int(np.argmax(abs(normal)))
            uv = c[:, [i for i in range(3) if i != axis]]
        uv = np.asarray(uv, float)
        if np.cross(c[1] - c[0], c[2] - c[0]) @ normal < 0:
            c, uv = c[::-1], uv[::-1]
        if texture not in self.textures:
            self.textures.append(texture)
        base = len(self.v)
        for q, t in zip(c, uv):
            # Darker towards the floor and the corners under the ceiling, where the dirt is.
            k = shade * (0.7 + 0.3 * min(1.0, max(0.0, min(q[2] - FLOOR, CEILING - q[2] + 0.2) / 0.8)))
            self.v.append(q)
            self.uv.append(t)
            self.normal.append(normal)
            self.day.append([min(255, x * k) for x in (104, 94, 80)] + [255])
            self.night.append([min(255, x * k) for x in (62, 50, 38)] + [255])
        for i in range(1, len(c) - 1):
            self.t.append((base, base + i, base + i + 1))
            self.mat.append(self.textures.index(texture))
        if solid:
            self.solid.append(c)

    def two_sided(self, corners, texture, uv=None, shade=1.0):
        c = np.asarray(corners, float)
        n = np.cross(c[1] - c[0], c[2] - c[0])
        self.face(c, texture, uv, n, shade=shade)
        self.face(c, texture, uv, -n, shade=shade)

    def box(self, low, high, texture, solid=False, faces='xXyYzZ', shade=1.0, turn=0.0):
        """A box with outer faces. turn: degrees around its upright middle line."""
        low, high = np.asarray(low, float), np.asarray(high, float)
        middle = (low + high) / 2
        a = math.radians(turn)
        spin = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        for name in faces:
            axis, end = 'xyz'.index(name.lower()), name.isupper()
            i, j = [k for k in range(3) if k != axis]
            corners = []
            for u, w in ((0, 0), (1, 0), (1, 1), (0, 1)):
                q = np.empty(3)
                q[axis] = (high if end else low)[axis]
                q[i], q[j] = (low, high)[u][i], (low, high)[w][j]
                corners.append(q)
            normal = np.zeros(3)
            normal[axis] = 1 if end else -1
            uv = [(q[i], q[j]) for q in corners]
            self.face([spin @ (q - middle) + middle for q in corners], texture, uv, spin @ normal, solid, shade)

    def rod(self, points, radius, texture, sides=6, shade=1.0):
        """A round bar, rope or pipe along points."""
        points = [np.asarray(q, float) for q in points]
        rings = []
        for k, q in enumerate(points):
            along = points[min(k + 1, len(points) - 1)] - points[max(k - 1, 0)]
            along /= np.linalg.norm(along)
            a = np.cross(along, (0, 0, 1) if abs(along[2]) < 0.9 else (1, 0, 0))
            a /= np.linalg.norm(a)
            b = np.cross(along, a)
            rings.append([q + radius * (a * math.cos(2 * math.pi * s / sides) + b * math.sin(2 * math.pi * s / sides)) for s in range(sides)])
        for k in range(len(points) - 1):
            for s in range(sides):
                c = [rings[k][s], rings[k][(s + 1) % sides], rings[k + 1][(s + 1) % sides], rings[k + 1][s]]
                middle = (points[k] + points[k + 1]) / 2
                self.face(c, texture, [(s / sides, k), ((s + 1) / sides, k), ((s + 1) / sides, k + 1), (s / sides, k + 1)],
                          np.mean(c, axis=0) - middle, shade=shade)
        for end, other in ((0, 1), (-1, -2)):
            self.face(rings[end], texture, normal=points[end] - points[other], shade=shade)

    def game_model(self, name, archive, at, turn=(0, 0, 0), texture=None):
        """The faces of a model of the game, without the flash of a gun, turned in degrees around x, then y, then z, with its
        middle at `at`."""
        rx, ry, rz = (math.radians(a) for a in turn)
        spin = (np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]])
                @ np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]])
                @ np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]]))
        faces = [(q, f, q.materials[q.mat[i]]['texture'].lower()) for q in dff.read(assets.files().get(name + '.dff'))
                 for i, f in enumerate(q.t)]
        faces = [x for x in faces if not x[2].startswith('muzzle')]
        v = np.array([q.v[i] for q, f, _ in faces for i in f]) @ spin.T
        shift = np.asarray(at, float) - (v.min(0) + v.max(0)) / 2
        for k, (q, f, own) in enumerate(faces):
            own = texture or own or 'ar_tin'
            if own not in txd.own[p.archive]:
                p.texture(own, like=(archive, own))
            c = v[3 * k:3 * k + 3] + shift
            if np.linalg.norm(np.cross(c[1] - c[0], c[2] - c[0])) > 1e-6:
                self.face(c, own, q.uv[f], shade=1.15)

    def part(self):
        return dff.Part(np.array(self.v), self.t, self.mat, [dff.material(t) for t in self.textures], self.uv, np.array(self.normal),
                        np.array(self.day, np.uint8), np.array(self.night, np.uint8), 'cabin')

    def collision(self):
        c = col.Collision('new', 0)
        for q in self.solid:
            c.add_faces(q, [(0, i, i + 1) for i in range(1, len(q) - 1)], 0)
        return c


shell, things = Mesh(), Mesh()


def wall_point(axis, at, s, z):
    """A point on a wall that goes along the other axis than `axis`."""
    return (at, s, z) if axis == 0 else (s, at, z)


def wall(axis, at, facing, start, end, style, holes=()):
    """A wall face from `start` to `end`. holes: (from, to, bottom, top). style: 'planks', 'paper' (torn paper over planks) or
    'plaster'."""
    normal = wall_point(axis, facing, 0, 0)
    stops = {start, end} | {x for h in holes for x in h[:2] if start < x < end}
    stops |= set(np.arange(start, end, 0.11))
    stops = sorted(stops)
    stops = [s for i, s in enumerate(stops) if i == 0 or s - stops[i - 1] > 0.004]
    rng = np.random.default_rng(int(abs(at * 100)) + axis)
    # The height of the lower edge of the torn paper at each stop: it goes up and down a little, with some long tears.
    height, torn = 0.9, []
    for _ in stops:
        height = float(np.clip(height + rng.normal(0, 0.09) + 0.12 * (0.85 - height), 0.02, 2.3))
        if rng.random() < 0.035:
            height = float(rng.choice((0.03, 1.9)))
        torn.append(FLOOR + height)
    for i, (s, e) in enumerate(zip(stops, stops[1:])):
        hole = next((h for h in holes if h[0] < (s + e) / 2 < h[1]), None)
        spans = [(FLOOR, CEILING)] if not hole else [(FLOOR, hole[2]), (hole[3], CEILING)]
        for low, high in spans:
            if high - low < 0.005:
                continue

            def piece(z0, z1, z2, z3, texture, rate):
                """From z0 to z3 at s, and from z1 to z2 at e."""
                c = [wall_point(axis, at, s, z0), wall_point(axis, at, e, z1), wall_point(axis, at, e, z2), wall_point(axis, at, s, z3)]
                uv = [(q * rate, -z * rate) for q, z in ((s, z0), (e, z1), (e, z2), (s, z3))]
                if facing * (1 if axis else -1) > 0:
                    uv = [(-u, v) for u, v in uv]
                shell.face(c, texture, uv, normal, solid=True)

            if style == 'plaster':
                piece(low, low, high, high, 'ab_wall2', 0.45)
            elif style == 'planks':
                piece(low, low, high, high, 'trail_wall3', 0.55)
            else:
                a, b = np.clip(torn[i], low, high), np.clip(torn[i + 1], low, high)
                if max(a, b) - low > 0.005:
                    piece(low, low, b, a, 'trail_wall3', 0.55)
                if high - min(a, b) > 0.005:
                    piece(a, b, high, high, 'ar_oldpaper', 0.6)


# The reveals of the windows are a little inside the openings of the building, so that no face of ours is in the plane of one of
# its faces. The glass is a little larger than the opening.
INSET = 0.018
window_hole = lambda w: (w[3] + INSET, w[4] - INSET, w[5] + INSET, w[6] - INSET)
door_hole = (FRONT_DOOR[0], FRONT_DOOR[1], FLOOR - 1, FRONT_DOOR[3])
# outer walls
wall(1, FRONT, 1, LEFT, RIGHT, 'paper', [window_hole(WINDOWS[0]), door_hole, window_hole(WINDOWS[1])])
wall(0, LEFT, 1, FRONT, SPLIT, 'planks', [window_hole(WINDOWS[2])])
wall(0, RIGHT, -1, FRONT, SPLIT, 'planks', [window_hole(WINDOWS[3])])
wall(0, LEFT, 1, SPLIT_END, BACK, 'plaster')
wall(0, RIGHT, -1, SPLIT_END, BACK, 'plaster')
wall(1, BACK, -1, LEFT, RIGHT, 'paper')

# the wall between the rooms, with its doorway
split_holes = [(DOORWAY[0], DOORWAY[1], FLOOR - 1, DOORWAY_TOP)]
wall(1, SPLIT, -1, LEFT, RIGHT, 'planks', split_holes)
wall(1, SPLIT_END, 1, LEFT, RIGHT, 'plaster', split_holes)

# the inside of the doorway, with a frame of dark boards
for x, facing in ((DOORWAY[0], 1), (DOORWAY[1], -1)):
    shell.face([(x, SPLIT, FLOOR), (x, SPLIT_END, FLOOR), (x, SPLIT_END, DOORWAY_TOP), (x, SPLIT, DOORWAY_TOP)], 'ah_skirtscum',
               normal=(facing, 0, 0), solid=True)
shell.face([(DOORWAY[0], SPLIT, DOORWAY_TOP), (DOORWAY[1], SPLIT, DOORWAY_TOP), (DOORWAY[1], SPLIT_END, DOORWAY_TOP),
            (DOORWAY[0], SPLIT_END, DOORWAY_TOP)], 'ah_skirtscum', normal=(0, 0, -1))
for y0, y1 in ((SPLIT - 0.02, SPLIT), (SPLIT_END, SPLIT_END + 0.02)):
    for x0, x1, z0, z1 in ((DOORWAY[0] - 0.08, DOORWAY[0], FLOOR, DOORWAY_TOP + 0.08), (DOORWAY[1], DOORWAY[1] + 0.08, FLOOR, DOORWAY_TOP + 0.08),
                           (DOORWAY[0], DOORWAY[1], DOORWAY_TOP, DOORWAY_TOP + 0.08)):
        shell.box((x0, y0, z0), (x1, y1, z1), 'ah_skirtscum')

# the reveals of the front door and of the windows, from the wall of the building to ours
x0, x1, z0, z1 = FRONT_DOOR
for x, facing in ((x0, 1), (x1, -1)):
    shell.face([(x, -3.02, FLOOR), (x, FRONT, FLOOR), (x, FRONT, z1), (x, -3.02, z1)], 'ah_skirtscum', normal=(facing, 0, 0), solid=True)
shell.face([(x0, -3.02, z1), (x1, -3.02, z1), (x1, FRONT, z1), (x0, FRONT, z1)], 'ah_skirtscum', normal=(0, 0, -1))
for w in WINDOWS:
    axis, glass, inner = w[:3]
    s, e, z0_, z1_ = window_hole(w)
    swap = lambda q, axis=axis: q if axis == 0 else (q[1], q[0], q[2])
    for value, side in ((s, 1), (e, -1)):
        shell.face([swap(q) for q in ((glass, value, z0_), (inner, value, z0_), (inner, value, z1_), (glass, value, z1_))],
                   'ah_skirtscum', normal=swap((0, side, 0)), solid=True)
    for z, side in ((z0_, 1), (z1_, -1)):
        shell.face([swap(q) for q in ((glass, s, z), (inner, s, z), (inner, e, z), (glass, e, z))], 'ah_skirtscum',
                   normal=(0, 0, side), solid=True)

# the floor, and the step in the front door
for x in np.arange(LEFT, RIGHT, 1.91):
    for y in np.arange(FRONT, BACK, 1.29):
        xe, ye = min(x + 1.91, RIGHT), min(y + 1.29, BACK)
        shell.face([(x, y, FLOOR), (xe, y, FLOOR), (xe, ye, FLOOR), (x, ye, FLOOR)], 'sw_woodflloor',
                   [(q[1] * 0.45, q[0] * 0.45) for q in ((x, y), (xe, y), (xe, ye), (x, ye))], (0, 0, 1), True)
shell.face([(x0, -3.10, FLOOR), (x1, -3.10, FLOOR), (x1, FRONT, FLOOR), (x0, FRONT, FLOOR)], 'ah_skirtscum', normal=(0, 0, 1), solid=True)
shell.face([(x0, -3.10, -2.31), (x1, -3.10, -2.31), (x1, -3.10, FLOOR), (x0, -3.10, FLOOR)], 'ah_skirtscum', normal=(0, -1, 0), solid=True)

# the ceiling of boards, with a place where one has broken away
BROKEN = (-1.75, -1.05, 3.45, 4.25)


def ceiling(x0_, y0_, x1_, y1_):
    for x in np.arange(x0_, x1_ - 1e-6, 1.6):
        for y in np.arange(y0_, y1_ - 1e-6, 1.6):
            c = [(x, y, CEILING), (min(x + 1.6, x1_), y, CEILING), (min(x + 1.6, x1_), min(y + 1.6, y1_), CEILING), (x, min(y + 1.6, y1_), CEILING)]
            shell.face(c, 'gen_scaffold_wood_under', [(q[0] * 0.5, q[1] * 0.5) for q in c], (0, 0, -1), True)


ceiling(LEFT, FRONT, RIGHT, SPLIT)
ceiling(LEFT, SPLIT_END, BROKEN[0], BACK)
ceiling(BROKEN[1], SPLIT_END, RIGHT, BACK)
ceiling(BROKEN[0], SPLIT_END, BROKEN[1], BROKEN[2])
ceiling(BROKEN[0], BROKEN[3], BROKEN[1], BACK)
bx0, bx1, by0, by1 = BROKEN
for c, n in (([(bx0, by0), (bx0, by1)], (1, 0, 0)), ([(bx1, by1), (bx1, by0)], (-1, 0, 0)),
             ([(bx1, by0), (bx0, by0)], (0, 1, 0)), ([(bx0, by1), (bx1, by1)], (0, -1, 0))):
    shell.face([(*c[0], CEILING), (*c[1], CEILING), (*c[1], CEILING + 0.3), (*c[0], CEILING + 0.3)], 'ar_char', normal=n, solid=True)
shell.face([(bx0, by0, CEILING + 0.3), (bx1, by0, CEILING + 0.3), (bx1, by1, CEILING + 0.3), (bx0, by1, CEILING + 0.3)], 'ar_char',
           normal=(0, 0, -1), solid=True)
# the broken board, which hangs by one end
board = np.array([(bx0 + 0.06, by0, CEILING), (bx0 + 0.24, by0, CEILING), (bx0 + 0.3, by0 + 0.55, CEILING - 0.52),
                  (bx0 + 0.12, by0 + 0.55, CEILING - 0.52)])
thick = np.cross(board[1] - board[0], board[3] - board[0])
thick *= 0.03 / np.linalg.norm(thick)
things.face(board, 'gen_scaffold_wood_under', normal=-thick)
things.face(board + thick, 'gen_scaffold_wood_under', normal=thick)
for i in range(4):
    a, b = board[i], board[(i + 1) % 4]
    things.face([a, b, b + thick, a + thick], 'ar_wax', normal=(a + b) / 2 - board.mean(0))
for y in (-0.9, 1.0):
    shell.box((LEFT, y, CEILING - 0.14), (RIGHT, y + 0.14, CEILING), 'ah_skirtscum', faces='yYz')

# ---- the windows: dirty glass, and torn drapes that are made for each window
panes = Mesh()
# The cabin has two states. `things` is always there. `before` is only there while she lives here, and `after` only when she has left
# for San Fierro, see [State.CatalinaCabin] below. The two never stand in each other, so nothing breaks if a game shows both.
before, after = Mesh(), Mesh()
for k, (axis, glass, inner, s, e, z0_, z1_, u0, u1) in enumerate(WINDOWS):
    swap = lambda q, axis=axis: q if axis == 0 else (q[1], q[0], q[2])
    facing = 1 if glass > inner else -1  # towards the street
    c = [swap((glass, s - 0.02, z0_ - 0.02)), swap((glass, e + 0.02, z0_ - 0.02)), swap((glass, e + 0.02, z1_ + 0.02)), swap((glass, s - 0.02, z1_ + 0.02))]
    for side in (1, -1):
        panes.face(c, 'ar_cabwin', [(u0, 0.999), (u1, 0.999), (u1, 0), (u0, 0)], swap((facing * side, 0, 0)), solid=side == 1)

    wide = 0.27 * (e - s) if e - s < 2 else 0.2 * (e - s)
    y = inner - facing * 0.045
    rng = np.random.default_rng(20 + k)
    for edge, way in ((s - 0.09, 1), (e + 0.09, -1)):
        if k == 0 and way == 1:
            continue  # this drape was torn down and lies on the floor
        steps = 6
        top = [swap((y - facing * 0.035 * (i % 2), edge + way * (wide + 0.09) * i / steps, z1_ + 0.07)) for i in range(steps + 1)]
        low = [swap((y - facing * 0.035 * (i % 2), edge + way * (wide + 0.09) * i / steps * 0.85,
                     z0_ - 0.1 - float(rng.uniform(0, 0.22)))) for i in range(steps + 1)]
        for i in range(steps):
            after.two_sided([low[i], low[i + 1], top[i + 1], top[i]], 'ar_cloth', shade=0.85 - 0.2 * (i % 2))
    # While she lives here the drapes are whole, and those at the front are drawn further. They hang in front of the torn ones.
    y = inner - facing * 0.11
    wide = 0.36 * (e - s) if axis == 1 else wide
    for edge, way in ((s - 0.09, 1), (e + 0.09, -1)):
        top, low = ([swap((y - facing * 0.03 * (i % 2), edge + way * (wide + 0.09) * i / 6, z)) for i in range(7)]
                    for z in (z1_ + 0.07, z0_ - 0.09))
        for i in range(6):
            before.two_sided([low[i], low[i + 1], top[i + 1], top[i]], 'ar_cloth', shade=0.85 - 0.2 * (i % 2))
    things.rod([swap((y, s - 0.16, z1_ + 0.085)), swap((y, e + 0.16, z1_ + 0.085))], 0.014, 'bluemetal')
# the torn drape on the floor, in one rumpled piece
rng = np.random.default_rng(31)
cloth = [[(-5.3 + 0.22 * i + float(rng.uniform(-0.04, 0.04)), -2.32 + 0.2 * j + float(rng.uniform(-0.04, 0.04)),
           FLOOR + 0.008 + float(rng.uniform(0.02, 0.19)) * (0 < i < 4) * (0 < j < 3)) for j in range(4)] for i in range(5)]
for i in range(4):
    for j in range(3):
        a, b, c, d = cloth[i][j], cloth[i + 1][j], cloth[i + 1][j + 1], cloth[i][j + 1]
        for triangle in ((a, b, c), (a, c, d)):
            lift = np.cross(np.subtract(triangle[1], triangle[0]), np.subtract(triangle[2], triangle[0]))
            after.face(triangle, 'ar_cloth', normal=(0, 0, 1), shade=0.9 + float(lift[0] / np.linalg.norm(lift)) * 0.7)


# ---- furniture and belongings
def stand(number, x, y, degrees=0, z=FLOOR, middle=True):
    """A model of the game, turned counter-clockwise. With middle, (x, y) is the middle of its outline and z its underside."""
    name, archive = assets.models()[number][:2]
    a = math.radians(degrees)
    turn = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
    thing = scene.Thing(name, archive, (0, 0, 0), turn @ building.rows, number=number)
    at = np.array((x, y, z), float)
    if middle:
        v = np.vstack([q.v for q in thing.parts]) @ turn
        at -= (*((v.min(0) + v.max(0))[:2] / 2), v.min(0)[2])
    thing.position = p.world(at)[0]
    p.room.append(thing)
    return thing


def seen_from_far(thing, name):
    """Give a large model of the game a copy of its own, which we draw from 100 m. The original is only drawn from a few tens of
    metres, so people would see it appear through the door and the windows."""
    thing.collision = copy.copy(thing.collision)
    archive = thing.archive
    p.model(thing, name)
    thing.archive = archive  # the textures stay those of the game


def paper(centre, normal, width, height, texture, tilt=0.0, mesh=None):
    """A picture on a wall, a little crooked."""
    n = np.asarray(normal, float)
    along = np.cross(UP, n)
    a = math.radians(tilt)
    right, up = along * math.cos(a) + UP * math.sin(a), UP * math.cos(a) - along * math.sin(a)
    c = [np.asarray(centre) + right * width / 2 * i + up * height / 2 * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    (mesh or things).face(c, texture, [(0, 1), (1, 1), (1, 0), (0, 0)], n, shade=1.35)


# the four robberies, pinned to the wall where she could see them from her table
for i, (job, tilt) in enumerate(zip(JOBS, (3, -2, 1.5, -4))):
    x = -5.55 + 0.72 * i
    paper((x, SPLIT - 0.006 - 0.001 * i, FLOOR + 1.45 + 0.06 * (i % 2)), (0, -1, 0), 0.6, 0.75, 'ar_job_' + job, tilt, after)
    after.box((x - 0.015, SPLIT - 0.03, FLOOR + 1.79 + 0.06 * (i % 2)), (x + 0.015, SPLIT - 0.006, FLOOR + 1.82 + 0.06 * (i % 2)), 'ar_cloth')

# her planning table: the map of the county, a satchel charge, a knife in the map, candles, bottles, an ashtray
TABLE = (-4.0, 0.55)
stand(1516, *TABLE, 8)
TOP = FLOOR + 0.70
things.face([(TABLE[0] - 0.55, TABLE[1] - 0.36, TOP + 0.006), (TABLE[0] + 0.5, TABLE[1] - 0.42, TOP + 0.006),
             (TABLE[0] + 0.55, TABLE[1] + 0.3, TOP + 0.006), (TABLE[0] - 0.5, TABLE[1] + 0.36, TOP + 0.006)], 'ar_county',
            [(0, 1), (1, 1), (1, 0), (0, 0)], (0, 0, 1), shade=1.3)


def footprint(x0_, y0_, x1_, y1_, tall=0.9):
    """Make people walk around a model that they would otherwise walk through."""
    ring_ = ((x0_, y0_), (x1_, y0_), (x1_, y1_), (x0_, y1_))
    for a, b in zip(ring_, ring_[1:] + ring_[:1]):
        things.solid.append(np.array([(*a, FLOOR), (*b, FLOOR), (*b, FLOOR + tall), (*a, FLOOR + tall)]))


footprint(TABLE[0] - 0.55, TABLE[1] - 0.55, TABLE[0] + 0.55, TABLE[1] + 0.55, 1.0)
footprint(-6.14, -2.8, -5.65, -2.2, 0.5)  # the firewood
footprint(0.0, SPLIT_END, 1.4, SPLIT_END + 0.56, 1.6)  # the closet


def candle(mesh, x, y, z, tall):
    mesh.rod([(x, y, z), (x, y, z + 0.012)], 0.05, 'ar_wax', 8)  # the wax that ran down
    mesh.rod([(x, y, z + 0.012), (x, y, z + tall)], 0.022, 'ar_wax', 7)
    mesh.rod([(x, y, z + tall), (x + 0.004, y, z + tall + 0.018)], 0.003, 'ar_char', 4)


candle(things, TABLE[0] + 0.45, TABLE[1] + 0.38, TOP, 0.13)
candle(things, TABLE[0] - 0.5, TABLE[1] - 0.35, TOP, 0.07)
things.game_model('knifecur', 'knifecur', (TABLE[0] + 0.16, TABLE[1] + 0.05, TOP + 0.10), (180, 12, 30))
things.game_model('satchel', 'satchel', (TABLE[0] - 0.3, TABLE[1] + 0.36, TOP + 0.1), (0, 90, 35))
stand(1654, TABLE[0] - 0.02, TABLE[1] + 0.45, 20, TOP)
stand(1486, TABLE[0] + 0.42, TABLE[1] - 0.18, z=TOP)
stand(1544, TABLE[0] + 0.52, TABLE[1] - 0.05, z=TOP)
stand(1665, TABLE[0] - 0.3, TABLE[1] - 0.4, z=TOP)
stand(1810, TABLE[0] + 0.15, TABLE[1] - 0.95, 185)
stand(1810, TABLE[0] - 1.05, TABLE[1] + 0.1, 85)
def knock_over(thing, x, y, turn):
    """Turn a model that stands upright by `turn` (rows in the frame of the building), and lay it on the floor at (x, y)."""
    thing.rows = np.asarray(turn, float) @ building.rows
    thing.position = np.zeros(3)
    v = np.vstack([thing.world(q.v) for q in thing.parts])
    thing.position = np.array((*(p.world((x, y, 0))[0][:2] - (v.min(0) + v.max(0))[:2] / 2), building.position[2] + FLOOR - v.min(0)[2]))


ON_ITS_BACK = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])
ON_ITS_SIDE = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]])
# the third chair: at the table while she lives here, and thrown across the room afterwards
ONLY = {}  # id of a model of the game -> the mesh of the one state that it is part of
chair = stand(1810, TABLE[0] - 0.1, TABLE[1] + 1.0, 5)
ONLY[id(chair)] = before
chair = stand(1810, -2.75, 1.35)
knock_over(chair, -2.75, 1.35, ON_ITS_BACK @ np.array([[0.5, 0.866, 0], [-0.866, 0.5, 0], [0, 0, 1]]))
ONLY[id(chair)] = after


def rug(x0_, y0_, x1_, y1_, z, texture):
    things.face([(x0_, y0_, z), (x1_, y0_, z), (x1_, y1_, z), (x0_, y1_, z)], texture, [(0, 0), (1, 0), (1, 1), (0, 1)], (0, 0, 1))


rug(-5.0, -0.5, -2.8, 1.75, FLOOR + 0.004, 'ab_rug')

# the stove, cold, with its pipe up to the stovepipe on the roof
STOVE = (-5.55, -1.3)


def stove(x, y):
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        things.rod([(x + 0.19 * i, y + 0.19 * j, FLOOR), (x + 0.16 * i, y + 0.16 * j, FLOOR + 0.16)], 0.025, 'bluemetal')
    things.rod([(x, y, FLOOR + 0.14), (x, y, FLOOR + 0.2)], 0.3, 'bluemetal', 10, 0.4)
    things.rod([(x, y, FLOOR + 0.2), (x, y, FLOOR + 0.62)], 0.265, 'bluemetal', 10, 0.55)
    things.rod([(x, y, FLOOR + 0.62), (x, y, FLOOR + 0.67)], 0.3, 'bluemetal', 10, 0.4)
    things.rod([(x, y, FLOOR + 0.67), (x, y, CEILING)], 0.075, 'bluemetal', 8, 0.45)
    things.box((x + 0.255, y - 0.12, FLOOR + 0.28), (x + 0.285, y + 0.12, FLOOR + 0.5), 'ar_char')  # the door of the fire box
    things.box((x + 0.285, y - 0.09, FLOOR + 0.38), (x + 0.3, y - 0.04, FLOOR + 0.4), 'ar_tin')
    things.rod([(x, y - 0.02, FLOOR + 0.67), (x, y - 0.02, FLOOR + 0.76)], 0.13, 'ar_tin', 9)  # a pot
    around = ((x - 0.3, y - 0.3), (x + 0.3, y - 0.3), (x + 0.3, y + 0.3), (x - 0.3, y + 0.3))
    for a, b in zip(around, around[1:] + around[:1]):
        things.solid.append(np.array([(*a, FLOOR), (*b, FLOOR), (*b, FLOOR + 0.9), (*a, FLOOR + 0.9)]))


stove(*STOVE)
rng = np.random.default_rng(8)
for row, count in enumerate((4, 3, 2)):  # firewood
    for i in range(count):
        y = -2.72 + 0.15 * i + 0.075 * row
        things.rod([(-6.1, y, FLOOR + 0.07 + 0.125 * row), (-5.68 + float(rng.uniform(-0.05, 0.05)), y, FLOOR + 0.07 + 0.125 * row)], 0.07, 'gen_scaffold_wood_under', 7)

# the kitchen shelf under the window: a plank top on two crates. It is low enough that the dishes on it end below the sill.
things.box((-5.3, FRONT, FLOOR + 0.66), (-3.5, FRONT + 0.52, FLOOR + 0.72), 'sw_woodflloor', True)
for x in (-5.25, -3.95):
    things.box((x, FRONT + 0.03, FLOOR), (x + 0.4, FRONT + 0.45, FLOOR + 0.66), 'gen_scaffold_wood_under', True)
stand(2831, -4.75, FRONT + 0.27, 10, FLOOR + 0.72)
stand(2832, -3.95, FRONT + 0.28, 190, FLOOR + 0.72)
stand(1950, -3.62, FRONT + 0.2, z=FLOOR + 0.72)  # beside the window, which it would cross
stand(2821, -4.3, FRONT + 0.22, 30, FLOOR)

# her guns on the right wall: two shotguns, a shovel, and boxes of shells on a crate
for z, name, turn in ((FLOOR + 1.55, 'chromegun', (0, 0, 90)), (FLOOR + 1.2, 'bat', (90, 0, 0))):
    things.game_model(name, name, (RIGHT - 0.08, -1.55, z), turn)
    for y in (-1.75, -1.35):
        things.rod([(RIGHT, y, z - 0.05), (RIGHT - 0.12, y, z - 0.05)], 0.012, 'bluemetal')
things.game_model('shovel', 'shovel', (RIGHT - 0.13, -2.55, FLOOR + 0.6), (0, 8, 0))
stand(2358, 1.08, -1.55, 92)
stand(2041, 1.1, -1.55, 0, FLOOR + 0.24)
stand(1264, 1.0, -2.45, 20)
footprint(0.65, -2.8, 1.35, -2.1, 0.7)

# half packed, and left so: an open suitcase, a box, a bag
CASE = (-0.35, 1.45)


def suitcase(x, y):
    after.box((x - 0.4, y - 0.27, FLOOR), (x + 0.4, y + 0.27, FLOOR + 0.03), 'ar_case', True)
    for a, b in (((-0.4, -0.27), (-0.37, 0.27)), ((0.37, -0.27), (0.4, 0.27)), ((-0.37, -0.27), (0.37, -0.24)), ((-0.37, 0.24), (0.37, 0.27))):
        after.box((x + a[0], y + a[1], FLOOR + 0.03), (x + b[0], y + b[1], FLOOR + 0.2), 'ar_case', True)
    after.box((x - 0.4, y + 0.29, FLOOR), (x + 0.4, y + 0.34, FLOOR + 0.52), 'ar_case', True)  # the lid, open
    for dx in (-0.25, 0.25):  # straps and catches
        after.box((x + dx - 0.025, y + 0.28, FLOOR + 0.03), (x + dx + 0.025, y + 0.29, FLOOR + 0.5), 'ar_blackleather')
        after.box((x + dx - 0.02, y - 0.283, FLOOR + 0.13), (x + dx + 0.02, y - 0.27, FLOOR + 0.18), 'ar_tin', shade=1.4)
    after.rod([(x - 0.08, y - 0.27, FLOOR + 0.16), (x - 0.07, y - 0.31, FLOOR + 0.14), (x + 0.07, y - 0.31, FLOOR + 0.14),
                (x + 0.08, y - 0.27, FLOOR + 0.16)], 0.012, 'ar_blackleather')
    after.box((x - 0.34, y - 0.22, FLOOR + 0.03), (x + 0.02, y + 0.2, FLOOR + 0.12), 'ar_linen', turn=4)
    after.box((x + 0.04, y - 0.2, FLOOR + 0.03), (x + 0.35, y + 0.16, FLOOR + 0.16), 'ar_cloth', turn=-7)
    after.box((x - 0.3, y - 0.18, FLOOR + 0.125), (x - 0.02, y + 0.12, FLOOR + 0.17), 'ar_blackleather', turn=16)
    after.two_sided([(x + 0.2, y - 0.27, FLOOR + 0.201), (x + 0.33, y - 0.27, FLOOR + 0.201), (x + 0.36, y - 0.46, FLOOR + 0.01),
                      (x + 0.19, y - 0.44, FLOOR + 0.01)], 'ar_linen')  # a shirt over the edge


suitcase(*CASE)
ONLY[id(stand(1220, 0.95, 1.9, 14))] = after
after.box((-0.1, 2.02, FLOOR), (0.35, 2.36, FLOOR + 0.3), 'gen_scaffold_wood_under', True, turn=9)
# the television: she kicked it over before she left


def television(x, y, degrees):
    """A television that she kicked over: it lies on its side, with a hole in the screen. degrees: where the screen faces."""
    after.box((x - 0.25, y - 0.24, FLOOR), (x + 0.25, y + 0.2, FLOOR + 0.56), 'ar_case', True, turn=degrees + 90)
    a = math.radians(degrees)
    out, along = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
    centre = np.array((x, y, FLOOR)) + out * 0.242 + np.array((0, 0, 0.32))
    corners = [centre + along * i * 0.19 + UP * j * 0.2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    after.face(corners, 'ar_screen', [(1, 0), (1, 1), (0, 1), (0, 0)], out, shade=1.3)
    for z in (0.07, 0.1):  # the buttons, at the side that is now down
        after.rod([centre + along * 0.1 + UP * (z - 0.32), centre + along * 0.1 + UP * (z - 0.32) + out * 0.015], 0.012, 'ar_tin', 6)


television(0.78, 0.4, 195)


def television_on(x, y, degrees):
    """A television that runs, on a crate. degrees: where the screen faces."""
    top = FLOOR + 0.42
    before.box((x - 0.22, y - 0.22, FLOOR), (x + 0.22, y + 0.22, top), 'gen_scaffold_wood_under', True)
    before.box((x - 0.2, y - 0.25, top), (x + 0.2, y + 0.25, top + 0.4), 'ar_case', True, turn=degrees)
    a = math.radians(degrees)
    out, along = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
    centre = np.array((x, y, top + 0.22)) + out * 0.202
    corners = [centre + along * i * 0.19 + UP * j * 0.14 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    before.face(corners, 'ar_screen_on', [(0, 1), (1, 1), (1, 0), (0, 0)], out, shade=2.4)


# a programme: the sky, the desert, a road, and the lines of the screen
show = Image.new('RGB', (256, 256), (130, 170, 200))
draw = ImageDraw.Draw(show)
draw.rectangle((0, 140, 256, 256), fill=(176, 140, 96))
draw.polygon(((110, 140), (146, 140), (230, 256), (30, 256)), fill=(70, 66, 64))
draw.polygon(((0, 140), (60, 92), (120, 140)), fill=(140, 96, 76))
draw.ellipse((180, 36, 216, 72), fill=(245, 230, 170))
for row in range(0, 256, 8):
    draw.line((0, row, 256, row), fill=(60, 70, 80), width=2)
p.texture('ar_screen_on', show, plain=True)
television_on(1.14, 1.06, 215)

# rubbish and empty bottles
for number, x, y, turn, z in ((2672, -1.0, 0.1, 30, FLOOR + 0.02), (2674, -3.0, -1.6, 80, FLOOR + 0.02), (2670, 0.0, -0.7, 0, FLOOR + 0.02)):
    litter = stand(number, x, y, turn, z - 0.015)
    if number != 2674:
        seen_from_far(litter, 'ar_catcabin_litter%d' % number)
for x, y in ((-5.75, 1.85), (-5.6, 2.05), (-5.45, 1.8), (0.25, -2.7), (-1.55, 2.2)):
    stand(1950, x, y)


def lying_bottle(x, y, degrees):
    a = math.radians(degrees)
    d = np.array((math.cos(a), math.sin(a), 0))
    base = np.array((x, y, FLOOR + 0.04))
    things.rod([base, base + d * 0.19], 0.038, 'ar_char', 7, 1.6)
    things.rod([base + d * 0.19, base + d * 0.3], 0.014, 'ar_char', 6, 1.6)


for x, y, turn in ((-5.0, 1.95, 200), (-2.4, -0.4, 40), (-0.6, -0.2, 300), (-3.3, 4.1, 120), (-2.0, 3.0, 10)):
    lying_bottle(x, y, turn)
# broken plates where they hit the wall
rng = np.random.default_rng(12)
for _ in range(16):
    x, y = float(rng.uniform(-3.0, -2.0)), float(rng.uniform(1.85, 2.3))
    a = rng.uniform(0, 6.3)
    things.face([(x + math.cos(a + k) * r, y + math.sin(a + k) * r, FLOOR + 0.006) for k, r in ((0, 0.08), (2.3, 0.05), (4.1, 0.06))], 'ar_linen',
                normal=(0, 0, 1), shade=1.3)
# two boards that are nailed to the wall between the rooms
things.box((-0.62, SPLIT - 0.035, FLOOR + 0.9), (0.72, SPLIT - 0.002, FLOOR + 1.06), 'gen_scaffold_wood_under')
things.box((-0.55, SPLIT - 0.066, FLOOR + 1.2), (0.6, SPLIT - 0.036, FLOOR + 1.36), 'sw_woodflloor')
for x, z in ((-0.55, 0.98), (0.64, 0.98), (-0.48, 1.28), (0.52, 1.28)):
    things.rod([(x, SPLIT - 0.035, FLOOR + z), (x, SPLIT - 0.08, FLOOR + z)], 0.012, 'bluemetal', 5)
# a patch of roofing metal nailed to the left wall
paper((LEFT + 0.008, -2.0, FLOOR + 1.6), (1, 0, 0), 0.7, 0.9, 'ws_corr_metal2', 7)

# ---- the back room
stand(1800, -5.0, 4.12, 90)
footprint(-6.14, 3.5, -3.8, 4.75, 1.25)
BED_TOP = FLOOR + 0.77
for x, y, w, h, turn in ((-5.75, 4.15, 0.45, 0.7, 6), (-4.7, 3.95, 0.9, 0.75, -14)):  # a pillow and a blanket thrown back
    things.box((x - w / 2, y - h / 2, BED_TOP), (x + w / 2, y + h / 2, BED_TOP + 0.09), 'ar_linen' if w < 0.6 else 'carp23s', turn=turn)
edge = 4.12 - 0.64  # the side of the bed towards the room
things.two_sided([(-5.05, edge, BED_TOP + 0.085), (-4.35, edge - 0.02, BED_TOP + 0.085), (-4.45, edge - 0.06, FLOOR + 0.2),
                  (-4.95, edge - 0.05, FLOOR + 0.08)], 'carp23s')
rug(-4.9, 2.8, -3.2, 3.3, FLOOR + 0.004, 'carp23s')

# the chest of drawers with her mirror, which is broken
DRESSER = (-3.0, -2.0)


def dresser(x0_, x1_):
    y = BACK - 0.45
    things.box((x0_, y, FLOOR), (x1_, BACK, FLOOR + 0.8), 'gen_scaffold_wood_under', True)
    for k, z in enumerate((0.08, 0.32, 0.56)):
        out = 0.14 if k == 1 else 0.015  # one drawer hangs out
        things.box((x0_ + 0.05, y - out, FLOOR + z), (x1_ - 0.05, y, FLOOR + z + 0.19), 'ah_skirtscum')
        things.box(((x0_ + x1_) / 2 - 0.05, y - out - 0.02, FLOOR + z + 0.08), ((x0_ + x1_) / 2 + 0.05, y - out, FLOOR + z + 0.11), 'ar_tin')
    things.box((x0_ + 0.12, y - 0.12, FLOOR + 0.505), (x0_ + 0.42, y - 0.02, FLOOR + 0.53), 'ar_cloth')  # cloth out of the drawer
    paper(((x0_ + x1_) / 2, BACK - 0.006, FLOOR + 1.28), (0, -1, 0), 0.62, 0.72, 'ar_mirror', 2)
    for dx, dz, w, h in ((0, 0.37, 0.7, 0.05), (0, -0.37, 0.7, 0.05), (-0.33, 0, 0.05, 0.69), (0.33, 0, 0.05, 0.69)):
        c = ((x0_ + x1_) / 2 + dx, FLOOR + 1.28 + dz)
        things.box((c[0] - w / 2, BACK - 0.03, c[1] - h / 2), (c[0] + w / 2, BACK, c[1] + h / 2), 'ah_skirtscum')


dresser(*DRESSER)
candle(things, -2.85, BACK - 0.28, FLOOR + 0.8, 0.16)
candle(things, -2.14, BACK - 0.3, FLOOR + 0.8, 0.09)
stand(1484, -2.55, BACK - 0.15, 0, FLOOR + 0.8 + 0.14)
# Claude, over the head of her bed, with a candle
paper((LEFT + 0.008, 4.05, FLOOR + 1.45), (1, 0, 0), 0.42, 0.48, 'ar_claude', -3, after)
things.box((LEFT, 3.45, FLOOR + 0.98), (LEFT + 0.16, 3.85, FLOOR + 1.01), 'sw_woodflloor')
candle(things, LEFT + 0.09, 3.65, FLOOR + 1.01, 0.11)
# what she kept of CJ: his green bandana on a nail by the bed. And the photo of the two of them, burnt, with the knife.
paper((-4.35, BACK - 0.012, FLOOR + 1.35), (0, -1, 0), 0.3, 0.3, 'ar_bandana', 45, after)
after.rod([(-4.35, BACK - 0.01, FLOOR + 1.53), (-4.35, BACK - 0.06, FLOOR + 1.53)], 0.01, 'bluemetal', 5)
paper((-3.6, BACK - 0.006, FLOOR + 1.4), (0, -1, 0), 0.36, 0.285, 'ar_burnt', -9, after)
after.game_model('knifecur', 'knifecur', (-3.55, BACK - 0.09, FLOOR + 1.42), (90, 0, 0))
# what she threw away: a green shirt of his, on the floor among the rubbish
SHIRT = ((-0.12, 0.34), (-0.3, 0.3), (-0.48, 0.08), (-0.36, -0.03), (-0.24, 0.08), (-0.26, -0.36), (0.0, -0.33), (0.25, -0.38),
         (0.23, 0.1), (0.3, 0.02), (0.36, -0.16), (0.5, -0.1), (0.42, 0.2), (0.28, 0.32), (0.11, 0.34), (0.06, 0.27), (-0.06, 0.27))
rng = np.random.default_rng(9)
turn = np.array(((math.cos(0.5), -math.sin(0.5)), (math.sin(0.5), math.cos(0.5))))
CENTRE = np.array((-0.75, 4.2))
hem = [(*(CENTRE + turn @ q), FLOOR + 0.012 + float(rng.uniform(0, 0.02))) for q in SHIRT]
heart = (*CENTRE, FLOOR + 0.07)
for k, (a, b) in enumerate(zip(hem, hem[1:] + hem[:1])):
    after.face([a, b, heart], 'ar_bandana', normal=(0, 0, 1), shade=1.45 - 0.35 * (k % 3 == 0))

# the bucket under the broken board, and the wet boards around it
stand(2713, -1.4, 3.85, 30)
stand(1264, 0.95, 4.35, 0)
footprint(0.6, 4.0, 1.3, 4.7, 0.7)
stand(2674, -2.6, 3.6, 10, FLOOR + 0.01)

# ---- her closet, against the wall between the rooms, so that people see into it only when they turn around
CX0, CX1, CY0, CY1, CTOP = 0.0, 1.40, SPLIT_END, SPLIT_END + 0.55, FLOOR + 2.0
wood = 'gen_scaffold_wood_under'
things.box((CX0, CY0, FLOOR), (CX0 + 0.04, CY1, CTOP), wood, True)
things.box((CX1 - 0.04, CY0, FLOOR), (CX1, CY1, CTOP), wood, True)
things.box((CX0 + 0.04, CY0, FLOOR), (CX1 - 0.04, CY0 + 0.03, CTOP), wood, faces='Y')
things.box((CX0 + 0.04, CY0, CTOP - 0.04), (CX1 - 0.04, CY1, CTOP), wood, True, 'yYzZ')
things.box((CX0 + 0.04, CY0 + 0.03, FLOOR), (CX1 - 0.04, CY1, FLOOR + 0.08), wood, True, 'YZ')
SHELF = FLOOR + 1.62
things.box((CX0 + 0.04, CY0 + 0.03, SHELF - 0.035), (CX1 - 0.04, CY1 - 0.04, SHELF), 'sw_woodflloor', faces='yYzZ')
# Both doors stand open, and the padlock hangs from the right one.
DOOR_WIDE = (CX1 - CX0) / 2 - 0.04


def closet_door(hinge_x, degrees):
    """An open door. degrees: the direction from the hinge to the free edge."""
    a = math.radians(degrees)
    x, y = hinge_x + math.cos(a) * DOOR_WIDE / 2, CY1 + 0.012 + math.sin(a) * DOOR_WIDE / 2
    things.box((x - DOOR_WIDE / 2, y - 0.015, FLOOR + 0.08), (x + DOOR_WIDE / 2, y + 0.015, CTOP - 0.04), wood, True, turn=degrees)


closet_door(CX0 + 0.02, 118)
closet_door(CX1 - 0.02, 72)


def padlock(x, y, z, degrees):
    """A padlock of brass, with its underside at z. degrees: the direction of its width."""
    a = math.radians(degrees)
    along, out = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
    base = np.array((x, y, z))
    things.box((x - 0.085, y - 0.03, z), (x + 0.085, y + 0.03, z + 0.18), 'ar_padlock', turn=degrees, faces='xXzZ')
    for side in (-1, 1):
        c = [base + out * 0.03 * side + along * 0.085 * i + UP * h for i, h in ((-1, 0), (1, 0), (1, 0.18), (-1, 0.18))]
        things.face(c, 'ar_padlock', [(0, 1), (1, 1), (1, 0), (0, 0)], out * side, shade=1.5)
    things.rod([base + along * i + UP * h for i, h in ((-0.055, 0.18), (-0.055, 0.29), (0, 0.34), (0.055, 0.29), (0.055, 0.18))],
               0.014, 'ar_steel', 4, 1.4)


brass = Image.new('RGB', (64, 64), (150, 118, 52))
draw = ImageDraw.Draw(brass)
draw.rectangle((0, 0, 63, 63), outline=(70, 52, 24), width=4)
for x, y in ((11, 11), (52, 11), (11, 52), (52, 52)):
    draw.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(200, 170, 96), outline=(70, 52, 24))
draw.ellipse((24, 22, 40, 38), fill=(24, 18, 12))
draw.polygon(((29, 34), (35, 34), (38, 50), (26, 50)), fill=(24, 18, 12))
p.texture('ar_padlock', brass, plain=True)
padlock(CX1 - 0.02 + math.cos(math.radians(72)) * DOOR_WIDE - 0.13, CY1 + math.sin(math.radians(72)) * DOOR_WIDE - 0.06, FLOOR + 0.79, 72)
# a rail with a leather jacket, a belt and a riding crop
RAIL = SHELF - 0.13
things.rod([(CX0 + 0.04, CY0 + 0.25, RAIL), (CX1 - 0.04, CY0 + 0.25, RAIL)], 0.012, 'ar_tin')


def jacket(x, y, top):
    """A leather jacket on a hanger, with its front towards +y."""
    after.rod([(x - 0.19, y, top - 0.1), (x, y, top - 0.02), (x + 0.19, y, top - 0.1)], 0.011, wood)
    after.rod([(x, y, top - 0.02), (x, y, top + 0.02)], 0.005, 'ar_tin', 4)
    front, back = y + 0.055, y - 0.045
    outline = [(-0.07, -0.03), (-0.23, -0.11), (-0.31, -0.62), (-0.23, -0.66), (-0.17, -0.3), (-0.19, -0.78), (0.19, -0.78), (0.17, -0.3),
               (0.23, -0.66), (0.31, -0.62), (0.23, -0.11), (0.07, -0.03)]
    uv = lambda u, w: ((u + 0.31) / 0.62, (-w - 0.02) / 0.76)
    for quad in ((0, 1, 4, 11), (11, 4, 7, 10), (4, 5, 6, 7), (1, 2, 3, 4), (7, 8, 9, 10)):
        for yy, n in ((front, 1), (back, -1)):
            after.face([(x + outline[i][0], yy, top + outline[i][1]) for i in quad], 'ar_jacket_front' if n > 0 else 'ar_jacket_back',
                        [uv(*outline[i]) for i in quad], (0, n, 0), shade=1.3)
    for i in range(len(outline)):
        (u0_, w0), (u1_, w1) = outline[i], outline[(i + 1) % len(outline)]
        n = (-(w1 - w0), 0, u1_ - u0_)
        if np.dot(n, ((u0_ + u1_) / 2, 0, (w0 + w1) / 2 + 0.3)) < 0:
            n = tuple(-v for v in n)
        after.face([(x + u0_, back, top + w0), (x + u1_, back, top + w1), (x + u1_, front, top + w1), (x + u0_, front, top + w0)], 'ar_blackleather', normal=n)
    after.box((x - 0.006, front, top - 0.74), (x + 0.006, front + 0.004, top - 0.12), 'ar_tin')  # the zip


leather = pictures.crop('csclaude', 'claude')
for name, box in (('ar_jacket_front', (0.56, 0.45, 0.99, 0.97)), ('ar_jacket_back', (0.0, 0.0, 0.38, 0.36))):
    size = leather.size
    p.texture(name, leather.crop([round(c * size[i % 2]) for i, c in enumerate(box)]).resize((256, 256)).convert('RGB'), plain=True)
jacket(0.42, CY0 + 0.25, RAIL)
# a belt, folded over the rail
for k, (x, end) in enumerate(((0.84, RAIL - 0.72), (0.91, RAIL - 0.55))):
    things.box((x, CY0 + 0.27 + 0.02 * k, end), (x + 0.045, CY0 + 0.282 + 0.02 * k, RAIL + 0.015), 'ar_blackleather', shade=1.3)
for x0_, x1_, z0_, z1_ in ((0.825, 0.84, -0.8, -0.71), (0.885, 0.9, -0.8, -0.71), (0.84, 0.885, -0.8, -0.785), (0.84, 0.885, -0.725, -0.71)):
    things.box((x0_, CY0 + 0.265, RAIL + z0_), (x1_, CY0 + 0.29, RAIL + z1_), 'ar_steel', shade=1.4)
things.rod([(1.08, CY0 + 0.3, RAIL), (1.1, CY0 + 0.34, FLOOR + 0.62)], 0.011, 'ar_blackleather', 6, 1.4)  # a riding crop
things.box((1.07, CY0 + 0.32, FLOOR + 0.52), (1.13, CY0 + 0.36, FLOOR + 0.63), 'ar_blackleather', shade=1.4)
# coils of rope on the floor and on a nail of the open side, and two pairs of handcuffs on the rail
for cx, cy, z0_, r in ((0.35, CY0 + 0.3, FLOOR + 0.1, 0.17),):
    for k in range(4):
        pts = [(cx + (r - 0.006 * k) * math.cos(t), cy + (r - 0.006 * k) * math.sin(t), z0_ + 0.033 * k) for t in np.linspace(0, 2 * math.pi, 13)]
        things.rod(pts, 0.018, 'ar_rope', 5, 1.3)
for k in range(4):  # a second coil, on a nail at the side
    r = 0.13 - 0.007 * k
    things.rod([(CX1 - 0.07 - 0.022 * k, CY0 + 0.3 + r * math.sin(t), SHELF - 0.62 + 0.02 * k + 1.3 * r * math.cos(t))
                for t in np.linspace(0, 2 * math.pi, 13)], 0.016, 'ar_rope', 5, 1.1)
things.rod([(CX1 - 0.04, CY0 + 0.3, SHELF - 0.43), (CX1 - 0.13, CY0 + 0.3, SHELF - 0.43)], 0.01, 'bluemetal', 5)


def handcuffs(x, y, z):
    """A pair of handcuffs that hangs over the rail by one of its two rings."""
    for dx, dz in ((0, -0.04), (0.035, -0.17)):
        pts = [(x + dx + 0.042 * math.cos(t), y + dx * 0.3, z + dz + 0.048 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 11)]
        things.rod(pts, 0.009, 'ar_steel', 5, 1.5)
    things.rod([(x, y, z - 0.088), (x + 0.02, y + 0.008, z - 0.105), (x + 0.035, y + 0.01, z - 0.122)], 0.006, 'ar_steel', 4, 1.3)


handcuffs(0.67, CY0 + 0.27, RAIL)
handcuffs(1.2, CY0 + 0.27, RAIL)
# boxes and a tin on the shelf. The pickup of weapon 10 goes between them.
things.box((0.12, CY0 + 0.08, SHELF), (0.45, CY0 + 0.4, SHELF + 0.17), 'ar_case', turn=6)
things.rod([(1.18, CY0 + 0.22, SHELF), (1.18, CY0 + 0.22, SHELF + 0.16)], 0.07, 'ar_tin', 10)
WEAPON_10 = (0.78, CY1 - 0.06, SHELF + 0.12)
# A reward for someone who looks behind the rubbish bags in the back corner.
MONEY = (0.15, 4.5, FLOOR + 0.4)

# ---- the models


def made(mesh, name):
    """Add a mesh as one new model. Its points are in the frame of the building."""
    return p.make([mesh.part()], (0, 0, 0), mesh.collision(), name=name)


made(shell, 'ar_catcabin_shell')
def pieces(part, faces):
    """The faces of a model, grouped into the pieces that hang together."""
    group = {}

    def root(point):
        while group.setdefault(point, point) != point:
            point = group[point]
        return point

    corners = [[tuple(part.v[i].round(3)) for i in part.t[k]] for k in faces]
    for c in corners:
        for other in c[1:]:
            group[root(other)] = root(c[0])
    out = {}
    for k, c in zip(faces, corners):
        out.setdefault(root(c[0]), []).append(k)
    return out.values()


def simple_piece(mesh, points, texture, glass):
    """A glass or a piece of cutlery as a plain round bar, of the size of the piece of the game."""
    low, high = points.min(0), points.max(0)
    middle = (low + high) / 2
    if glass:
        mesh.rod([(*middle[:2], low[2]), (*middle[:2], high[2])], (high[0] - low[0]) / 2, texture, 8)
        return
    spread = points - points.mean(0)
    axis = np.linalg.svd(spread, full_matrices=False)[2][0]
    ends = [points.mean(0) + axis * k for k in ((spread @ axis).min(), (spread @ axis).max())]
    mesh.rod(ends, 0.006, texture, 4, 1.2)
    bowl = min(ends, key=lambda q: q[2])
    mesh.box(bowl - (0.022, 0.022, 0.003), bowl + (0.022, 0.022, 0.004), texture, shade=1.2)


def light_like_the_room(mesh):
    """Move the faces of the models of the game that have no colours of their own, or very bright ones, into `mesh`, which has the
    light of the room by day and by night. Without this they glow."""
    origin, back = p.world((0, 0, 0))[0], np.linalg.inv(building.rows)
    for thing in list(p.room):
        if id(thing) not in ONLY and all(q.day is not None and q.day[:, :3].mean() < 130 for q in thing.parts):
            continue
        # a model of one state goes into the mesh of that state, also when its colours are fine
        target = ONLY.get(id(thing), mesh)
        for q in thing.parts:
            v = (thing.world(q.v) - origin) @ back
            plain = [k for k, m in enumerate(q.mat)
                     if thing.name.startswith('gb_') and q.materials[m]['texture'].lower() in ('metalic128', 'gb_drkglass01psd')]
            simplified = {k: piece for piece in pieces(q, plain) for k in piece}
            for k, (f, m) in enumerate(zip(q.t, q.mat)):
                texture = q.materials[m]['texture'].lower()
                if texture not in txd.own[p.archive] and not txd.find(thing.archive, texture):
                    texture = 'ar_tin'  # the game has no such texture
                if thing.name.startswith('gb_') and texture != 'ar_tin':
                    # White crockery and the cereal box stand out in the dim room, so they get dirty, darker copies of their textures.
                    dirty = np.asarray(txd.image(thing.archive, texture))[..., :3] * (0.6, 0.53, 0.42)
                    texture = 'ar_' + texture[:28]
                    p.texture(texture, Image.fromarray(dirty.astype(np.uint8)), plain=True)
                elif texture not in txd.own[p.archive]:
                    p.texture(texture, like=(thing.archive, texture))
                if k not in simplified:
                    target.face(v[f], texture, q.uv[f], shade=1.0)
                elif k == simplified[k][0]:
                    simple_piece(target, v[q.t[simplified[k]].ravel()], texture, texture == 'ar_tin')
        target.solid += list((thing.solid() - origin) @ back)
        p.room.remove(thing)


light_like_the_room(things)
made(things, 'ar_catcabin_things')
made(before, 'ar_catcabin_before')
made(after, 'ar_catcabin_after')
glass = made(panes, 'ar_catcabin_glass')
glass.flags = 0x4  # drawn after everything else
for q in glass.parts:
    q.day[:], q.night[:] = (190, 185, 170, 255), (96, 80, 58, 255)

# ---- the building: the painted windows and the black space behind the door go, and the inside becomes hollow
parts = []
for q in building.parts:
    gone = [i for i, material in enumerate(q.materials) if material['texture'] in ('sw_cabwin01', 'black16')]
    parts.append(q.keep(np.flatnonzero(~np.isin(q.mat, gone))) if gone else q)
solid = cut.collision(building.collision, (LEFT, FRONT, FLOOR - 0.2), (RIGHT, BACK, CEILING + 0.05))
solid = cut.collision(solid, (FRONT_DOOR[0], -3.2, FLOOR), (FRONT_DOOR[1], FRONT, FRONT_DOOR[3]))
p.change_building(parts, solid)

# A fence of the original map goes through the house. We keep the part of it that is outside, as a copy of the model.


def move_away(number):
    """Move the object of the original map at this building far under the ground, and return it."""
    thing = min((t for t in p.context if t.number == number), key=lambda t: np.linalg.norm(t.position - building.position))
    p.map_lines.append('Move=%d, %.4f,%.4f,%.4f, %.4f,%.4f,%.4f, %.8f,%.8f,%.8f,%.8f' % (
        (number, *thing.position, *thing.position[:2], -100.0) + tuple(scene.quaternion(thing.rows))))
    p.context.remove(thing)
    return thing


fence = move_away(3276)
# The door that cannot open. Our door with the same look takes its place.
move_away(13360)
box = ((LEFT - 0.19, FRONT - 0.18, -3.5), (RIGHT + 0.18, BACK + 0.09, 1.0))
outside = scene.Thing(fence.name, fence.archive, fence.position, fence.rows,
                      [cut.part(q, *box, **p.in_building(fence)) for q in fence.parts],
                      cut.collision(fence.collision, *box, **p.in_building(fence)), fence.number)
p.model(outside, 'ar_catcabin_fence')
# The copy stands outdoors, so for the checks it is a thing around the room. save() writes the things of the room, so we add it there
# just before.
p.context.append(outside)


def save():
    p.context.remove(outside)
    p.room.append(outside)
    folder = p.save()
    p.room.remove(outside)
    p.context.append(outside)
    return folder

# ---- the front door: the barn door of the building, on a hinge
HINGE = (-3.08, -3.045, -2.06)


p.door('barn', HINGE, 0, (-100, 100))

# ---- Open San Andreas
# She is gone for good when the player has passed "Are you going to San Fierro?": the global $491 of main.scm is then 2.
# $491 is 0 or 1 before that, so its bit 1 is set from that mission on.
FLAG_BYTE, FLAG_BIT = 491 * 4, 1
angle = math.degrees(math.atan2(building.rows[0, 1], building.rows[0, 0]))


def turned_box(x0_, y0_, x1_, y1_):
    """A box for [Indoor.]: straight sides around its middle, then turned by Rotation."""
    c = p.world(((x0_ + x1_) / 2, (y0_ + y1_) / 2, 0))[0]
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (c[0] - (x1_ - x0_) / 2, c[1] - (y1_ - y0_) / 2, building.position[2] + FLOOR - 0.3,
                                               c[0] + (x1_ - x0_) / 2, c[1] + (y1_ - y0_) / 2, building.position[2] + CEILING + 0.4)


door = p.doors[0]
p.ini = '''[Indoor.CatalinaCabin]
Box=%s
Rotation=%.2f
Name=SVCUNT
Audio=svcunt
Sky=12
Windows=1

; shut until she has left: "Are you going to San Fierro?" is passed
[LockedDoors.CatalinaCabin]
Bit=%d,%d
Door1=%d, %.3f,%.3f,%.3f

; the same counter: what tells of the end is only there once she has left, and what she used until then is gone
[State.CatalinaCabin]
Global=%d,2
Box=%.1f,%.1f,%.1f, %.1f,%.1f,%.1f
Off1=ar_catcabin_before
On1=ar_catcabin_after
''' % (turned_box(LEFT, FRONT, RIGHT, BACK), angle % 180, FLAG_BYTE, FLAG_BIT, door.number, *door.position,
       FLAG_BYTE, *(building.position - (10, 10, 5)), *(building.position + (10, 10, 5)))

p.explain('game: main.scm uses a point', 'the missions walk her to the door on the porch, in front of the wall of the building')

# ---- what must work
p.street = p.world((-2.5, -7.5, -2.8))[0]
p.opening((FRONT_DOOR[0], -3.12, FLOOR), (FRONT_DOOR[1], FRONT, FRONT_DOOR[3]))
for axis, glass, inner, s, e, z0_, z1_, *_u in WINDOWS:
    low, high = sorted((glass + (0.1 if glass > inner else -0.1), inner))
    lo, hi = [low, s, z0_], [high, e, z1_]
    if axis == 1:
        lo, hi = [s, low, z0_], [e, high, z1_]
    p.opening(tuple(lo), tuple(hi), axis)
spot = lambda x, y: p.world((x, y, FLOOR + 0.2))[0]
p.goals = {'inside the front door': spot(-2.45, -2.1), 'planning table': spot(-2.9, 0.4), 'stove': spot(-4.8, -1.3),
           'guns': spot(0.4, -1.5), 'suitcase': spot(-0.9, 0.8), 'back room': spot(-1.25, 3.0), 'bed': spot(-4.0, 3.1),
           'chest of drawers': spot(-2.6, 3.8), 'closet': spot(0.55, 3.95)}
eye = lambda x, y: p.world((x, y, FLOOR + 1.65))[0]
EYES = [eye(*q) for q in ((-2.45, -2.0), (-3.0, 0.0), (-4.8, 1.5), (0.2, 0.0), (0.4, -1.8), (-1.25, 3.2), (-3.6, 3.3), (0.0, 4.2))]


def shot(eye_at, target, fov=85, size=(800, 450), cut_at=None):
    return scene.picture(p.things(), p.world(eye_at)[0], p.world(target)[0], size, fov, cut=None if cut_at is None else building.position[2] + cut_at)


def sheet(shots, size=(800, 450)):
    image = Image.new('RGB', (2 * size[0], (len(shots) + 1) // 2 * size[1]))
    for i, s in enumerate(shots):
        image.paste(shot(s[0], s[1], s[2] if len(s) > 2 else 85, size, *s[3:]), (size[0] * (i % 2), size[1] * (i // 2)))
    return image


VIEWS = {
    'views': (((-2.45, -2.6, -0.5), (-3.6, 1.0, -1.5), 95), ((-2.0, -2.0, -0.4), (0.8, 1.2, -1.6), 95),
              ((-5.6, 1.9, -0.3), (-1.0, -1.8, -1.5), 95), ((1.0, -0.2, -0.3), (-4.5, 0.6, -1.5), 90),
              ((-1.25, 2.6, -0.4), (-4.2, 4.6, -1.5), 95), ((-4.4, 3.1, -0.4), (0.8, 3.4, -1.3), 95),
              ((0.55, 4.35, -0.35), (0.7, 2.8, -1.2), 70), ((-2.5, 0.9, 12.0), (-2.5, 0.95, -2), 50, CEILING - 0.1)),
    'windows': (((-4.6, 0.0, -0.45), (-4.6, -3.0, -0.55), 55), ((-5.9, -1.4, -0.45), (-4.5, -3.0, -0.55), 60),
                ((-0.2, 0.0, -0.45), (-0.2, -3.0, -0.55), 55), ((1.2, -1.5, -0.45), (-0.3, -3.0, -0.55), 60),
                ((-3.0, 0.9, -0.45), (-6.2, 0.9, -0.55), 75), ((-5.5, -1.8, -0.3), (-6.2, 1.2, -0.6), 65),
                ((-2.0, 0.85, -0.45), (1.5, 0.85, -0.55), 75), ((0.5, -1.9, -0.3), (1.5, 1.2, -0.6), 65)),
    'outside': (((-2.5, -9.0, -0.8), (-2.5, -3.0, -1.0), 70), ((-5.6, -5.2, -0.6), (-4.0, -3.0, -0.8), 65),
                ((-12.0, 1.0, -0.5), (-6.3, 1.0, -0.8), 60), ((8.0, -1.0, -0.5), (1.6, 0.8, -0.8), 60),
                ((-3.0, 14.0, 0.0), (-2.5, 4.9, -1.0), 65), ((-3.0, -12.0, 9.0), (-2.5, 0.5, -0.5), 65)),
}

# Things to find: the weapon on the shelf of the closet, and money in the corner of the back room. The door is locked until she has left.
p.script('AR Catalina', people_.pickups(b'ARCAT', (870, -23, 64), [(321, 1, (875.862, -20.298, 64.772))], [(250, (875.861, -18.662, 63.432))]))

if __name__ == '__main__':
    # With an argument we only draw pictures, so that each run stays short.
    wanted = sys.argv[1] if len(sys.argv) > 1 else 'check'
    if wanted == 'progress':
        save()
        shot((-2.3, -2.55, -0.35), (-3.6, 1.2, -1.55), 98, (1600, 900)).save(os.path.join(OUT, 'progress.png'))
    elif wanted in VIEWS:
        save()
        sheet(VIEWS[wanted]).save(os.path.join(OUT, wanted + '.png'))
    else:
        problems = p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
        print(save())
        print(p.ini)
        print('pickup of weapon 10 at %.3f, %.3f, %.3f' % tuple(p.world(WEAPON_10)[0]))
        print('money pickup at %.3f, %.3f, %.3f' % tuple(p.world(MONEY)[0]))
