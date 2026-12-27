"""The photo lab of Charles Zuily in Angel Pine: a counter, a wall of photographs, a studio corner and a darkroom.

The building model is the block with Tony's furniture store, so this place continues from his. The painted shutter
becomes a glass door with a fixed pane beside it, and the painted window becomes a real one.

Everything inside is laid out in the frame F of the front wall: x goes along the front from its left end, y goes into
the shop, z is the height above the floor. The wall is turned 1.6 degrees against the frame of the building.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

import assets
import checks
import col
import cut
import dff
import scene
import txd
from assets import chunks
from place import Place
import sets

p = Place('PhotoLabAngelPine', 'wtown_bits2_05', (-2150, -2360), 12480, shared=True, after='TonysFurniture')

# The front wall with the sign "PHOTO LAB", in the frame of the building: from its left end to its right end.
FRONT_TEXTURE = 'shpcam2561hi'
ORIGIN = np.array((-23.36, 7.844, -3.48))  # the floor, 13 cm above the pavement
ALONG = np.array((0.249, -8.961, 0.0))
ALONG /= np.linalg.norm(ALONG)
F = np.array((ALONG, (-ALONG[1], ALONG[0], 0), (0, 0, 1)))  # rows: model_point = f @ F + ORIGIN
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


def turn(degrees):
    a = np.radians(degrees)
    return np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]])


# Sizes of the room and of the openings, in F.
# The side wall of the building is not square to the front, so the left wall of the room stays 35 cm from the front corner.
LEFT, RIGHT, FRONT, BACK, CEILING = 0.35, 8.8, 0.25, 9.2, 3.35
ENTRANCE = ((0.90, 0.0), (2.92, 2.39))  # (x, z) low and high: the lower part of the painted shutter
DOOR_END, PANE_START = 2.34, 2.44  # the door covers x 0.87 to 2.37, then an aluminium post and a fixed pane
WINDOW = ((3.76, 0.80), (6.80, 3.04))  # inside the painted frame, below its painted strip of text
HOLES = (((0.90, 0.0), (DOOR_END, 2.39)), ((PANE_START, 0.0), (2.92, 2.39)), WINDOW)
GLASS_Y = 0.07
# The darkroom is the back right corner. Its two walls are 10 cm thick.
DARK_X, DARK_Y, THICK = 5.40, 5.60, 0.10
DARK_DOOR = (6.55, 7.44)  # y of the opening in the wall at DARK_X

# ---------------------------------------------------------------------------------------------------------------- photographs
# Real views of the game, taken once and kept. Delete the folder to take them again.
PHOTOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name, 'photos')


def car(name, at, yaw, paint):
    """A car of the game with all its parts and wheels, as a thing for a picture."""
    b = assets.files().get(name + '.dff')
    clump = next((s, e) for k, s, e, _ in chunks(b, 0, len(b)) if k == 0x10)
    frames, names, geometry, atomics = [], [], [], []
    for kind, s, e, _ in chunks(b, *clump):
        if kind == 0xE:
            inside = list(chunks(b, s, e))
            count = struct.unpack_from('<I', b, inside[0][1])[0]
            frames = [struct.unpack_from('<12fiI', b, inside[0][1] + 4 + 56 * i) for i in range(count)]
            names = [next((b[s3:e3].decode('latin1') for k3, s3, e3, _ in chunks(b, s2, e2) if k3 == 0x253F2FE), '') for _, s2, e2, _ in inside[1:]]
        elif kind == 0x1A:
            geometry = [dff._geometry(b, s2, e2) for k2, s2, e2, _ in chunks(b, s, e) if k2 == 0xF]
        elif kind == 0x14:
            atomics.append(struct.unpack_from('<2I', b, list(chunks(b, s, e))[0][1]))

    def chain(i, v):
        while i > 0:
            f = frames[i]
            v = v @ np.array(f[:9]).reshape(3, 3) + f[9:12]
            i = f[12]
        return v
    parts = []
    paints = {(60, 255, 0): paint, (255, 0, 175): (225, 220, 205), (255, 175, 0): (235, 235, 225), (185, 255, 0): (235, 235, 225),
              (0, 255, 200): (235, 235, 225), (255, 60, 0): (235, 235, 225)}

    def add(q, v):
        materials = [dict(m, colour=(*paints[m['colour'][:3]], 255)) if m['colour'][:3] in paints else m for m in q.materials]
        parts.append(dff.Part(v, q.t, q.mat, materials, q.uv))
    for frame, index in atomics:
        what, q = names[frame], geometry[index]
        if what.endswith(('_dam', '_vlo')) or what.startswith(('ug_', 'extra')):
            continue
        if what == 'wheel':
            for i, other in enumerate(names):
                if other.startswith('wheel_') and other.endswith('_dummy'):
                    add(q, chain(i, q.v * (-1, -1, 1) if '_l' in other else q.v))
        else:
            add(q, chain(frame, q.v))
    txd.own['ar_photocar_' + name] = {**txd.textures(open(assets.GAME + 'models/generic/vehicle.txd', 'rb').read()), **txd.load(name)}
    return scene.Thing(name, 'ar_photocar_' + name, at, turn(yaw), parts, col.Collision(name))


def sea(middle):
    """Water at sea level. The pictures of the kit have none."""
    noise = Image.fromarray((np.random.default_rng(5).random((16, 16)) * 255).astype(np.uint8)).resize((64, 64), Image.BICUBIC)
    a = np.array((62, 100, 122)) + np.asarray(noise, float)[..., None] / 255 * (28, 30, 34)
    txd.own['ar_photosea'] = {'ar_sea': txd.encode('ar_sea', Image.fromarray(a.astype(np.uint8)))}
    v, t, uv = [], [], []
    for i in range(-20, 20):
        for j in range(-20, 20):
            k = len(v)
            for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
                v.append(((i + a) * 100, (j + b) * 100, 0))
                uv.append(((i + a) * 3, (j + b) * 3))
            t += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    part = dff.Part(np.array(v, float), t, np.zeros(len(t), int), [dff.material('ar_sea')], np.array(uv, float))
    return scene.Thing('sea', 'ar_photosea', (*middle[:2], -0.2), np.eye(3), [part], col.Collision('sea'))


def ground(x, y):
    """The height of the ground at a point of the map."""
    tri = np.vstack([t.solid() for t in scene.around(x, y, 150) if len(t.solid())])
    near = (tri[..., 0].min(1) <= x) & (tri[..., 0].max(1) >= x) & (tri[..., 1].min(1) <= y) & (tri[..., 1].max(1) >= y)
    for z in np.arange(120, 0, -0.5):
        if checks._hits(tri[near], (x, y, z), (0, 0, -1), 0.6):
            return z - 0.3
    raise ValueError('no ground at %s %s' % (x, y))


def take(eye, target, size, near=300, far=0, water=False, extra=(), fov=60):
    """A view of the game. far: also the simple models of the distance, up to this far."""
    eye, target = np.array(eye, float), np.array(target, float)
    middle = (eye + target) / 2
    things = [t for t in scene.around(middle[0], middle[1], near) if t.parts and 'wire' not in t.name]
    if far:
        things += [t for t in scene.around(middle[0], middle[1], far, lod=True)
                   if t.parts and 'lod' in t.name and np.hypot(*(t.position[:2] - middle[:2])) > near * 0.9]
    things += list(extra) + ([sea(middle)] if water else [])
    w, h = size
    normal = txd.image
    txd.image = lambda archive, texture, size=256: normal(archive, texture, 256)  # sharper than the pictures of the checks
    try:
        im = scene.picture(things, eye, target, (w * 2, h * 2), fov).resize(size, Image.LANCZOS)
    finally:
        txd.image = normal
    a = np.asarray(im).astype(float)
    sky = (abs(a - (150, 185, 215)) <= 3).all(2)
    down = np.linspace(0, 1, h)[:, None, None]
    a = np.where(sky[..., None], (95, 140, 195) * (1 - down) + np.array((225, 230, 232)) * down, a)
    return ImageEnhance.Contrast(ImageEnhance.Brightness(Image.fromarray(a.clip(0, 255).astype(np.uint8))).enhance(1.14)).enhance(1.1)


def car_photo(name, at, yaw, paint, eye, size):
    z = ground(*at)
    return take((at[0] + eye[0], at[1] + eye[1], z + eye[2]), (at[0], at[1], z + 0.8), size, fov=52, extra=[car(name, (at[0], at[1], z + 0.95), yaw, paint)])


BIG, SMALL = (1024, 768), (480, 352)
SHOTS = {
    'bridge': lambda: take((-3050, 1350, 70), (-2680, 1650, 55), BIG, 350, 1500, True),
    'chiliad': lambda: take((-1600, -1500, 200), (-2320, -1636, 300), BIG, 250, 1800),
    'lighthouse': lambda: take((60, -1990, 15), (154, -1945, 15), SMALL, 300, 0, True),
    'sadler': lambda: car_photo('sadler', (-2250, -2250), 120, (60, 110, 150), (-5.5, 4, 1.4), SMALL),
    'bobcat': lambda: car_photo('bobcat', (-2100, -2350), 40, (150, 40, 30), (5.5, -3.5, 1.5), SMALL),
    'savanna': lambda: car_photo('savanna', (-2165, -2392), 110, (230, 190, 60), (-5.4, -6.4, 1.7), SMALL),
    'city': lambda: take((-1300, 800, 45), (-1900, 850, 60), SMALL, 350, 1500, True),
    'vinewood': lambda: take((1420, -950, 75), (1415, -805, 85), SMALL, 300, 1500),
    'dam': lambda: take((-700, 1900, 70), (-900, 2050, 30), SMALL, 250, 1500, True),
    'farm': lambda: take((-30, -30, 35), (-110, 30, 8), SMALL, 300),
    'dillimore': lambda: take((560, -600, 40), (660, -550, 18), SMALL, 300),
    'forest_peak': lambda: take((-2250, -2450, 70), (-2320, -1650, 250), SMALL, 250, 1800),
    'town': lambda: take((-2300, -2250, 120), (-2140, -2420, 28), SMALL, 300),
}


def photo(name):
    path = os.path.join(PHOTOS, name + '.png')
    if not os.path.exists(path):
        os.makedirs(PHOTOS, exist_ok=True)
        SHOTS[name]().save(path)
    return Image.open(path).convert('RGB')


# ---------------------------------------------------------------------------------------------------------------- textures
for archive, name in (('templae2land', 'mp_furn_floor'), ('templae2land', 'ceiling_256'), ('contachou1_lae2', 'mp_apt1_woodpanel'),
                      ('contachou1_lae2', 'cj_wood1'), ('templae2land', 'comptwall10'), ('contachou1_lae2', 'metalic_64'),
                      ('contachou1_lae2', 'cj_black_metal'), ('contachou1_lae2', 'kb_lightshade')):
    p.texture(name, like=(archive, name))
sets.glass(p)
p.texture('white', Image.new('RGB', (16, 16), (245, 245, 242)), plain=True)

INK, RED, BLUE, PAPER = (35, 30, 28), (160, 40, 35), (30, 50, 100), (232, 224, 200)


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def paper(size, colour=PAPER, seed=1, grain=5):
    noise = np.random.default_rng(seed).normal(0, grain, (size[1], size[0], 1))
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


# Floor tiles of 40 cm in two tones; the picture is 0.8 m. Plaster for the walls.
grid = np.indices((256, 256))
tiles = np.where(((grid[0] // 128 + grid[1] // 128) % 2)[..., None], (168, 156, 132), (112, 100, 86)).astype(float)
tiles += np.random.default_rng(21).normal(0, 6, (256, 256))[..., None]
tiles[(grid[0] % 128 < 2) | (grid[1] % 128 < 2)] -= 30
p.texture('pl_floor', Image.fromarray(np.clip(tiles, 0, 255).astype(np.uint8)), plain=True)
mottle = Image.fromarray((np.random.default_rng(3).random((32, 32)) * 255).astype(np.uint8)).resize((256, 256), Image.BICUBIC)
plaster = np.array((232, 232, 232.)) + (np.asarray(mottle, float)[..., None] - 128) * 0.07 + np.random.default_rng(4).normal(0, 3, (256, 256))[..., None]
p.texture('pl_plaster', Image.fromarray(np.clip(plaster, 0, 255).astype(np.uint8)), plain=True)
# The painted cloth behind people who have their portrait taken.
cloud = sum(np.asarray(Image.fromarray((np.random.default_rng(30 + n).random((n, n)) * 255).astype(np.uint8)).resize((256, 256), Image.BICUBIC), float) * w
            for n, w in ((5, 0.6), (13, 0.3), (48, 0.1))) / 255
cloth = np.array((48, 62, 84.)) + (cloud[..., None] - 0.3) * (95, 105, 120)
p.texture('pl_cloth', Image.fromarray(np.clip(cloth, 0, 255).astype(np.uint8)), plain=True)


def print_of(name, size):
    """A print: the photograph with a white border, as large as size."""
    im = Image.new('RGB', size, (240, 238, 232))
    edge = size[0] // 28
    im.paste(photo(name).resize((size[0] - 2 * edge, size[1] - 2 * edge), Image.LANCZOS), (edge, edge))
    return im


# The two large prints have a texture of their own. The others are four to a texture.
for name in ('bridge', 'chiliad'):
    sheet = Image.new('RGB', (1024, 1024), (240, 238, 232))
    sheet.paste(print_of(name, (1024, 768)), (0, 0))
    p.texture('pl_' + name, sheet)
PRINTS = {'bridge': ('pl_bridge', (0, 0, 1, 0.75)), 'chiliad': ('pl_chiliad', (0, 0, 1, 0.75))}
small = [n for n in SHOTS if n not in PRINTS]
for k in range(0, len(small), 4):
    sheet = Image.new('RGB', (1024, 1024), (240, 238, 232))
    for i, name in enumerate(small[k:k + 4]):
        x, y = 512 * (i % 2), 512 * (i // 2)
        sheet.paste(print_of(name, (512, 384)), (x, y))
        PRINTS[name] = ('pl_prints%d' % (k // 4), (x / 1024, y / 1024, (x + 512) / 1024, (y + 384) / 1024))
    p.texture('pl_prints%d' % (k // 4), sheet)

# The signs and papers.
name_sign = paper((1024, 256), (226, 214, 180), 2)
lines(name_sign, (0, 0, 1024, 256), [('CHARLES ZUILY  PHOTO LAB', 54, RED, 'georgiab'), ('Developing and printing in Angel Pine', 44, INK, 'georgia')])
p.texture('pl_name', name_sign)
prices = paper((512, 512), PAPER, 5)
lines(prices, (0, 0, 512, 512), [('PRICES', 64, RED, 'impact'), ('12 pictures ....... $4.00', 30, INK, 'courbd'), ('24 pictures ....... $6.50', 30, INK, 'courbd'),
                                 ('36 pictures ....... $9.00', 30, INK, 'courbd'), ('Enlargement ....... $3.00', 30, INK, 'courbd'),
                                 ('Ready in two days', 34, BLUE, 'arialbd')])
p.texture('pl_prices', prices)
passport = paper((512, 256), (236, 232, 220), 6)
lines(passport, (0, 0, 512, 256), [('PASSPORT PHOTOS', 48, BLUE, 'impact'), ('4 for $5', 62, RED, 'impact'), ('Ask at the counter', 30, INK, 'arialbd')])
p.texture('pl_passport', passport)
dark_sign = paper((256, 128), (225, 220, 205), 7)
lines(dark_sign, (0, 0, 256, 128), [('DARKROOM', 38, RED, 'impact'), ('Please knock', 26, INK, 'arialbd')])
p.texture('pl_darksign', dark_sign)
note = paper((256, 256), (244, 230, 140), 8)
lines(note, (0, 14, 256, 256), [('Thumbs in the', 28, BLUE, 'segoepr'), ('picture are', 28, BLUE, 'segoepr'), ('charged like', 28, BLUE, 'segoepr'),
                                ('anything else.', 28, BLUE, 'segoepr'), ('- Charles', 26, BLUE, 'segoepr')])
p.texture('pl_note', note)
card = paper((512, 256), (240, 236, 222), 9)
lines(card, (0, 0, 512, 256), [('FILM DEVELOPED', 54, INK, 'impact'), ('Cameras - Films - Frames', 34, RED, 'arialbd')])
p.texture('pl_card', card)
names = paper((256, 256), (240, 236, 222), 10)
for i, text in enumerate(('A - K', 'L - Z')):
    lines(names, (0, 128 * i, 256, 128 * i + 128), [(text, 66, INK, 'arialbd')])
p.texture('pl_names', names)
# Labels of film boxes and of the paper envelopes, four of each in one picture.
labels = Image.new('RGB', (512, 512))
for i, (ground_, ink, top, bottom) in enumerate((((214, 170, 40), INK, 'COLOR', '200'), ((45, 110, 70), PAPER, 'COLOR', '400'),
                                                 ((150, 40, 35), PAPER, 'SLIDE', '100'), ((40, 60, 110), PAPER, 'B&W', '125'))):
    x, y = 256 * (i % 2), 256 * (i // 2)
    d = ImageDraw.Draw(labels)
    d.rectangle((x, y, x + 255, y + 255), fill=ground_)
    d.rectangle((x, y + 100, x + 255, y + 112), fill=(235, 230, 215))
    lines(labels, (x, y + 4, x + 256, y + 100), [(top, 64, ink, 'impact')])
    lines(labels, (x, y + 112, x + 256, y + 254), [(bottom, 100, ink, 'impact')])
p.texture('pl_films', labels)

# ---------------------------------------------------------------------------------------------------------------- meshes


class Mesh:
    """Flat faces in F, each with a texture and a shade. `solid` faces also go into the collision."""

    def __init__(self):
        self.faces = []  # (four points, four texture points, texture, colour, light factors, solid)
        self.boxes = []  # (low, high) of boxes that stop people. They cost the game less than faces.

    def stop(self, low, high):
        self.boxes.append((tuple(map(float, low)), tuple(map(float, high))))

    def quad(self, points, uv, texture, colour=(255, 255, 255), light=1.0, solid=False):
        """points go counter-clockwise as seen from the front."""
        self.faces.append((np.array(points, float), np.array(uv, float), texture, tuple(colour), np.broadcast_to(light, 4).astype(float), solid))

    def wall(self, corner, along, up, texture, uv=None, **kw):
        """A rectangle from `corner`, spanned by the edges `along` and `up`. Its front is along x up."""
        c, a, b = np.array(corner, float), np.array(along, float), np.array(up, float)
        if uv is None:
            uv = (0, 0, np.linalg.norm(a), np.linalg.norm(b))
        u0, v0, u1, v1 = uv
        self.quad([c, c + a, c + a + b, c + b], [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], texture, **kw)

    def box(self, centre, size, texture, yaw=0, scale=1.0, bottom=True, **kw):
        """A closed box, or one without its bottom when nobody can see that. yaw turns it counter-clockwise, in degrees."""
        h = np.array(size, float) / 2
        r = turn(yaw)
        if yaw == 0 and kw.pop('solid', False):
            self.stop(np.array(centre) - h, np.array(centre) + h)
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
        if kw.pop('solid', False):
            self.stop(np.minimum(start, end) - (radius, radius, 0), np.maximum(start, end) + (radius, radius, 0))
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

    def make(self, day=162, night=145):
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
            centre = points.mean(0)
            if centre[0] > DARK_X + 0.04 and centre[1] > DARK_Y + 0.04:  # only the red lamp lights the darkroom
                light = light * np.clip(1.05 - 0.2 * np.linalg.norm(points - SAFELIGHT, axis=1), 0.38, 0.9)
            if key[1] == (255, 70, 40):
                light = np.full(4, 1.6)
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
        part = dff.Part(v, t, mat, materials, uv, np.array(normal), np.array(shade_day, np.uint8), np.array(shade_night, np.uint8), 'photolab')
        collision = None
        surface = int(p.original.collision.mat[0]) if len(p.original.collision.mat) else 0
        if solid_t or self.boxes:
            collision = col.Collision('new', 0)
            collision.boxes = [(*low, *high, surface, 0, 0, 0) for low, high in self.boxes]
        if solid_t:
            collision.add_faces(np.array(solid_v), np.array(solid_t), surface)
        return p.make([part], ORIGIN, collision, rows=F_ROWS)


# ---------------------------------------------------------------------------------------------------------------- the room
CREAM, TEAL, RED_WALL, RED_FLOOR = (228, 212, 172), (112, 150, 142), (190, 48, 40), (140, 48, 40)
SAFELIGHT = np.array((8.6, 7.15, 2.2))
shell = Mesh()


def panel(a, b, z0, z1, at, colour, dado=True):
    """A piece of wall between the heights z0 and z1: wood up to 1 m, painted plaster above. at(s) is the point of the wall at s
    metres along it, and the front of the wall is to the right of the walking direction of s. Darker close to floor and ceiling."""
    zs = [z0] + [z for z in (0.35, 1.0, 2.9) if z0 < z < z1] + [z1]
    shade = lambda z: float(np.interp(z, (0, 0.35, 1.0, 2.9, CEILING), (0.72, 0.95, 1.0, 1.0, 0.85)))
    for low, high in zip(zs, zs[1:]):
        points = [at(a) + (0, 0, low), at(b) + (0, 0, low), at(b) + (0, 0, high), at(a) + (0, 0, high)]
        light = [shade(low), shade(low), shade(high), shade(high)]
        if dado and high <= 1.0:
            v = lambda z: 0.99 - 0.43 * z
            shell.quad(points, [(a * 0.625, v(low)), (b * 0.625, v(low)), (b * 0.625, v(high)), (a * 0.625, v(high))], 'mp_apt1_woodpanel', light=light, solid=True)
        else:
            shell.quad(points, [(a / 2, -low / 2), (b / 2, -low / 2), (b / 2, -high / 2), (a / 2, -high / 2)], 'pl_plaster', colour=colour, light=light, solid=True)


# The outer walls of the room. The back wall and the right wall change colour inside the darkroom.
panel(FRONT, BACK, 0, CEILING, lambda s: np.array((LEFT, s, 0)), TEAL)
panel(LEFT, DARK_X, 0, CEILING, lambda s: np.array((s, BACK, 0)), CREAM)
panel(DARK_X, RIGHT, 0, CEILING, lambda s: np.array((s, BACK, 0)), RED_WALL, False)
panel(-BACK, -DARK_Y, 0, CEILING, lambda s: np.array((RIGHT, -s, 0)), RED_WALL, False)
panel(-DARK_Y, -FRONT, 0, CEILING, lambda s: np.array((RIGHT, -s, 0)), CREAM)
# The inner side of the front wall, around the entrance and the window.
xs = sorted({LEFT, RIGHT} | {h[i][0] for h in (ENTRANCE, WINDOW) for i in (0, 1)})
zs = sorted({0, CEILING} | {h[i][1] for h in (ENTRANCE, WINDOW) for i in (0, 1)})
for x0, x1 in zip(xs, xs[1:]):
    for z0, z1 in zip(zs, zs[1:]):
        middle = ((x0 + x1) / 2, (z0 + z1) / 2)
        if not any(h[0][0] < middle[0] < h[1][0] and h[0][1] < middle[1] < h[1][1] for h in (ENTRANCE, WINDOW)):
            panel(-x1, -x0, z0, z1, lambda s: np.array((-s, FRONT, 0)), CREAM)
# The two walls of the darkroom: the side with its door, and the side behind the counter.
for y0, y1, z0 in ((DARK_Y, DARK_DOOR[0], 0), (DARK_DOOR[1], BACK, 0), (DARK_DOOR[0], DARK_DOOR[1], 2.07)):
    panel(-y1, -y0, z0, CEILING, lambda s: np.array((DARK_X, -s, 0)), CREAM)
    panel(y0, y1, z0, CEILING, lambda s: np.array((DARK_X + THICK, s, 0)), RED_WALL, False)
panel(DARK_X, RIGHT, 0, CEILING, lambda s: np.array((s, DARK_Y, 0)), CREAM)
panel(-RIGHT, -DARK_X - THICK, 0, CEILING, lambda s: np.array((-s, DARK_Y + THICK, 0)), RED_WALL, False)
# The frame of the darkroom door.
for y, sign in ((DARK_DOOR[0], -1), (DARK_DOOR[1], 1)):
    shell.wall((DARK_X, y, 0) if sign > 0 else (DARK_X + THICK, y, 0), (sign * THICK, 0, 0), (0, 0, 2.07), 'cj_wood1', light=0.7, solid=True)
shell.wall((DARK_X, DARK_DOOR[0], 2.07), (0, DARK_DOOR[1] - DARK_DOOR[0], 0), (THICK, 0, 0), 'cj_wood1', light=0.65, solid=True)
shell.wall((DARK_X, DARK_DOOR[0], 0), (THICK, 0, 0), (0, DARK_DOOR[1] - DARK_DOOR[0], 0), 'cj_wood1', light=0.8, solid=True)


# Floor and ceiling in squares, darker along the walls. The darkroom is red.
def floor_and_ceiling(x_cuts, y_cuts, skip, floor_colour, ceiling_colour):
    for x0, x1 in zip(x_cuts, x_cuts[1:]):
        for y0, y1 in zip(y_cuts, y_cuts[1:]):
            if skip((x0 + x1) / 2, (y0 + y1) / 2):
                continue
            near = lambda x, y: 0.8 if x in (LEFT, RIGHT) or y in (FRONT, BACK) else 1.0
            corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
            shell.quad([(x, y, 0) for x, y in corners], [(x / 0.8, y / 0.8) for x, y in corners], 'pl_floor',
                       colour=floor_colour, light=[near(x, y) for x, y in corners], solid=True)
            shell.quad([(x, y, CEILING) for x, y in corners[::-1]], [(x / 1.2, y / 1.2) for x, y in corners[::-1]], 'ceiling_256',
                       colour=ceiling_colour, light=[near(x, y) for x, y in corners[::-1]], solid=True)


in_dark = lambda x, y: x > DARK_X + THICK / 2 and y > DARK_Y + THICK / 2
floor_and_ceiling((LEFT, 0.9, 3.0, 4.9, DARK_X + THICK / 2), (FRONT, 0.9, 3.4, DARK_Y + THICK / 2, 7.4, BACK), lambda x, y: False, (255, 255, 255), (255, 255, 255))
floor_and_ceiling((DARK_X + THICK / 2, 7.0, RIGHT), (FRONT, 0.9, 3.4, DARK_Y + THICK / 2), lambda x, y: False, (255, 255, 255), (255, 255, 255))
floor_and_ceiling((DARK_X + THICK / 2, 7.0, RIGHT), (DARK_Y + THICK / 2, 7.4, BACK), lambda x, y: False, RED_FLOOR, RED_WALL)

# The insides of the openings, from the outer face of the wall (y = 0) to the inner wall.
for (x0, z0), (x1, z1) in (ENTRANCE, WINDOW):
    height, width = z1 - z0, x1 - x0
    shell.wall((x0, 0, z0), (0, FRONT, 0), (0, 0, height), 'comptwall10', light=0.8, solid=True)
    shell.wall((x1, FRONT, z0), (0, -FRONT, 0), (0, 0, height), 'comptwall10', light=0.8, solid=True)
    shell.wall((x0, FRONT, z1), (width, 0, 0), (0, -FRONT, 0), 'comptwall10', light=0.75, solid=True)
    if z0 > 0:
        shell.wall((x0, 0, z0), (width, 0, 0), (0, FRONT, 0), 'cj_wood1', light=0.85, solid=True)
# A stone step under the door, down to the pavement. It stands 2 cm out of the wall, so that nobody looks under it.
shell.box(((ENTRANCE[0][0] + ENTRANCE[1][0]) / 2, 0.115, -0.1), (ENTRANCE[1][0] - ENTRANCE[0][0], 0.27, 0.2), 'comptwall10', light=0.7,
          solid=True, bottom=False)
# The sides of the doorway below the floor, so that nobody looks under the step from the side.
shell.wall((ENTRANCE[0][0], 0, -0.2), (0, FRONT, 0), (0, 0, 0.2), 'comptwall10', light=0.7, solid=True)
shell.wall((ENTRANCE[1][0], FRONT, -0.2), (0, -FRONT, 0), (0, 0, 0.2), 'comptwall10', light=0.7, solid=True)
# The post between the door and the pane. The door swings past it, so only its part beside the pane stops people.
shell.box(((DOOR_END + PANE_START) / 2, 0.125, ENTRANCE[1][1] / 2), (PANE_START - DOOR_END, 0.25, ENTRANCE[1][1]), 'metalic_64', light=0.8, bottom=False)
shell.box((PANE_START - 0.01, GLASS_Y, ENTRANCE[1][1] / 2), (0.02, 0.06, ENTRANCE[1][1]), 'metalic_64', light=0.8, solid=True, bottom=False)

# A wooden rail above the panels, a moulding under the ceiling, and casings around the openings.
for centre, size, z_rail in (((LEFT + 0.015, (FRONT + BACK) / 2), (0.03, BACK - FRONT), True), ((RIGHT - 0.015, (FRONT + DARK_Y) / 2), (0.03, DARK_Y - FRONT), True),
                             (((LEFT + DARK_X) / 2, BACK - 0.015), (DARK_X - LEFT, 0.03), True)):
    shell.box((*centre, 1.0), (*size, 0.05), 'cj_wood1', light=0.75)
    shell.box((*centre, CEILING - 0.05), (size[0] + 0.03 * (size[0] < 1), size[1] + 0.03 * (size[1] < 1), 0.10), 'white', colour=(225, 220, 205))
for (x0, z0), (x1, z1) in (ENTRANCE, WINDOW):
    for x in (x0 - 0.035, x1 + 0.035):
        shell.box((x, FRONT + 0.012, (z0 + z1) / 2), (0.07, 0.024, z1 - z0), 'cj_wood1', light=0.7)
    shell.box(((x0 + x1) / 2, FRONT + 0.012, z1 + 0.035), (x1 - x0 + 0.14, 0.024, 0.07), 'cj_wood1', light=0.7)
    if z0 > 0:
        shell.box(((x0 + x1) / 2, FRONT + 0.04, z0 - 0.02), (x1 - x0 + 0.14, 0.08, 0.04), 'cj_wood1', light=0.9)
shell.make()

# The glass of the window and of the pane beside the door, with thin metal frames. The panes are solid.
glass = Mesh()
PANES = ((WINDOW, (5.28,)), (HOLES[1], ()))
for ((x0, z0), (x1, z1)), posts in PANES:
    w, h = x1 - x0, z1 - z0
    glass.wall((x0, GLASS_Y, z0), (w, 0, 0), (0, 0, h), 'a51_glass', uv=(0, 0, 1, 1), colour=(200, 200, 200), solid=True)
    for x, width in [(x0 + 0.025, 0.05), (x1 - 0.025, 0.05)] + [(x, 0.035) for x in posts]:
        glass.box((x, GLASS_Y, (z0 + z1) / 2), (width, 0.045, h), 'metalic_64', light=0.8)
    for z in (z0 + 0.03, z1 - 0.025):
        glass.box(((x0 + x1) / 2, GLASS_Y, z), (w, 0.04, 0.05), 'metalic_64', light=0.8)
glass.make().flags = 0x200004  # seen from both sides, and drawn last

# ---------------------------------------------------------------------------------------------------------------- things
solid_boxes = []  # (what, low, high) in F, to find people who stand in a thing


def block(mesh, what, centre, size, texture, **kw):
    """A solid box that people must not stand in."""
    kw.setdefault('bottom', False)
    mesh.box(centre, size, texture, solid=True, **kw)
    h = np.array(size) / 2
    solid_boxes.append((what, np.array(centre) - h, np.array(centre) + h))


def hanging(mesh, texture, centre, width, height, facing, uv=(0, 0, 1, 1), frame=(70, 48, 34), light=1.1):
    """A picture or sign on a wall, with a frame. centre is on the wall. facing: 'x', '-x', 'y' or '-y'."""
    n = np.array({'x': (1, 0, 0), '-x': (-1, 0, 0), 'y': (0, 1, 0), '-y': (0, -1, 0)}[facing], float)
    right = np.cross((0, 0, 1.0), n)
    centre = np.array(centre, float) + n * 0.03
    mesh.wall(centre - right * width / 2 - (0, 0, height / 2), right * width, (0, 0, height), texture, uv=uv, light=light)
    if frame:
        size = lambda along, deep, tall: tuple(abs(right) * along + abs(n) * deep + np.array((0, 0, tall)))
        for side in (-1, 1):
            mesh.box(centre + side * right * (width / 2 + 0.015) - n * 0.012, size(0.03, 0.03, height + 0.06), 'white', colour=frame)
            mesh.box(centre + (0, 0, side * (height / 2 + 0.015)) - n * 0.012, size(width, 0.03, 0.03), 'white', colour=frame)


def framed(mesh, name, centre, width, facing, **kw):
    texture, uv = PRINTS[name]
    hanging(mesh, texture, centre, width, width * 0.75, facing, uv=uv, **kw)


BLACK, CHROME, LEATHER = (38, 36, 36), (190, 190, 186), (60, 44, 34)


def camera(mesh, x, y, z, yaw=0, body=BLACK):
    """A small camera of the seventies, standing with its lens towards yaw (0 is -y)."""
    r = turn(yaw)
    at = lambda dx, dy, dz: np.array((x, y, z)) + np.array((dx, dy, 0)) @ r + (0, 0, dz)
    mesh.box(at(0, 0, 0.032), (0.135, 0.05, 0.064), 'white', yaw, colour=body)
    mesh.box(at(0, 0, 0.074), (0.137, 0.052, 0.02), 'metalic_64', yaw, light=1.2)
    mesh.box(at(0, 0, 0.095), (0.045, 0.045, 0.024), 'white', yaw, colour=BLACK)
    mesh.cylinder(at(0.01, -0.024, 0.038), at(0.01, -0.06, 0.038), 0.03, 'white', 10, colour=BLACK)
    mesh.cylinder(at(0.01, -0.058, 0.038), at(0.01, -0.066, 0.038), 0.032, 'metalic_64', 10)
    mesh.cylinder(at(0.01, -0.0665, 0.038), at(0.01, -0.067, 0.038), 0.022, 'white', 10, colour=(50, 70, 100))


def film(mesh, x, y, z, kind, facing='-y'):
    """A box of film with its label to the front."""
    u, v = (kind % 2) / 2, (kind // 2) / 2
    mesh.box((x, y, z + 0.055), (0.085, 0.06, 0.11) if facing[1] == 'y' else (0.06, 0.085, 0.11), 'white',
             colour=((214, 170, 40), (45, 110, 70), (150, 40, 35), (40, 60, 110))[kind], bottom=False)
    n = np.array((0, -1, 0) if facing == '-y' else (-1, 0, 0), float)
    right = np.cross((0, 0, 1.0), n)
    face = np.array((x, y, z)) + n * 0.031
    mesh.wall(face - right * 0.0415, right * 0.083, (0, 0, 0.108), 'pl_films', uv=(u, v, u + 0.5, v + 0.5), light=1.15)


def ceiling_light(mesh, x, y):
    """A long fluorescent lamp."""
    mesh.box((x, y, CEILING - 0.035), (0.24, 1.25, 0.07), 'white', colour=(190, 190, 180))
    mesh.box((x, y, CEILING - 0.085), (0.16, 1.18, 0.03), 'white', colour=(255, 250, 225), light=1.6)


fixtures, gallery, lamps = Mesh(), Mesh(), Mesh()
for x, y in ((2.2, 2.2), (2.2, 5.0), (6.4, 2.2), (6.4, 4.6), (2.6, 7.3)):
    ceiling_light(lamps, x, y)

# The wall of photographs: the left wall, with the bridge in the middle. Frames of 56 cm in two rows beside it.
framed(gallery, 'bridge', (LEFT, 3.35, 1.85), 1.64, 'x')
for y, names in ((1.11, ('sadler', 'lighthouse')), (1.95, ('farm', 'city')), (4.75, ('forest_peak', 'bobcat')), (5.59, ('vinewood', 'dam'))):
    for name, z in zip(names, (2.20, 1.54)):
        framed(gallery, name, (LEFT, y, z), 0.74, 'x')
# The right wall: the mountain, and two prints under each other.
framed(gallery, 'chiliad', (RIGHT, 2.35, 2.02), 1.44, '-x')
framed(gallery, 'savanna', (RIGHT, 3.66, 2.3), 0.62, '-x')
framed(gallery, 'dillimore', (RIGHT, 3.66, 1.63), 0.62, '-x')
hanging(gallery, 'pl_prices', (RIGHT, 4.75, 1.85), 0.72, 0.72, '-x')

# Behind the counter, on the wall of the darkroom: the sign, and shelves with films, envelopes and cameras.
hanging(fixtures, 'pl_name', (7.1, DARK_Y, 2.68), 2.6, 0.65, '-y')
for z in (1.18, 1.62, 2.06):
    fixtures.box((7.1, DARK_Y - 0.14, z), (2.7, 0.28, 0.035), 'cj_wood1', light=0.85)
    for x in (5.78, 8.42):
        fixtures.box((x, DARK_Y - 0.11, z - 0.07), (0.03, 0.2, 0.1), 'cj_black_metal')
for i in range(12):
    film(fixtures, 5.92 + i * 0.096, DARK_Y - 0.17, 2.078, i // 3)
    if i < 9:
        film(fixtures, 7.55 + i * 0.096, DARK_Y - 0.17, 1.638, (i // 3 + 2) % 4)
for i, x in enumerate((7.35, 7.7, 8.05, 8.3)):
    camera(fixtures, x, DARK_Y - 0.15, 2.078, (-12, 8, -5, 14)[i], (BLACK, LEATHER)[i % 2])
# Envelopes with finished pictures stand in two card boxes.
for x0 in (5.95, 6.65):
    fixtures.box((x0 + 0.25, DARK_Y - 0.14, 1.68), (0.55, 0.24, 0.09), 'white', colour=(150, 115, 75))
    fixtures.wall((x0 + 0.15, DARK_Y - 0.2606, 1.645), (0.2, 0, 0), (0, 0, 0.07), 'pl_names', uv=(0, (x0 > 6) / 2, 1, (x0 > 6) / 2 + 0.5), light=1.1)
    for i in range(16):
        fixtures.box((x0 + 0.03 + i * 0.029, DARK_Y - 0.14, 1.75 + 0.006 * ((i * 7) % 3)), (0.008, 0.2, 0.17), 'white',
                     colour=((214, 186, 130), (196, 166, 112), (228, 204, 150))[i % 3])
# Frames for sale, and a row of albums.
for i, x in enumerate((6.0, 6.4, 6.8)):
    fixtures.box((x, DARK_Y - 0.12, 1.345), (0.25, 0.03, 0.22), 'white', colour=((150, 120, 60), (60, 45, 35), (170, 170, 165))[i])
    texture, uv = PRINTS[('lighthouse', 'vinewood', 'farm')[i]]
    fixtures.wall((x - 0.1, DARK_Y - 0.1356, 1.27), (0.2, 0, 0), (0, 0, 0.15), texture, uv=uv, light=1.1)
for i in range(14):
    h = 0.27 + 0.025 * ((i * 5) % 3)
    fixtures.box((7.35 + i * 0.072, DARK_Y - 0.13, 1.198 + h / 2), (0.062, 0.2, h), 'white',
                 colour=((120, 40, 35), (35, 60, 45), (40, 45, 80), (100, 75, 45))[i % 4])

# The counter. Its closed front faces the door; the seller sees the shelf under the top.
block(fixtures, 'counter top', (6.45, 4.08, 1.03), (2.95, 0.62, 0.05), 'cj_wood1', bottom=True, light=1.05)
block(fixtures, 'counter front', (6.45, 3.84, 0.50), (2.85, 0.06, 1.0), 'mp_apt1_woodpanel', scale=0.9, light=0.95)
for x in (5.05, 7.85):
    block(fixtures, 'counter side', (x, 4.11, 0.50), (0.05, 0.50, 1.0), 'cj_wood1', light=0.8)
fixtures.box((6.45, 4.11, 0.55), (2.75, 0.48, 0.03), 'cj_wood1', light=0.55)
TOP = 1.055
# On the counter: a till with its keys to the seller, a telephone with a cord, envelopes, a bell and the note.
# The unnamed till of the game, with its lowest point on the counter.
till = p.add(2369, (0, 0, 0))
till.rows = F_ROWS
points = np.vstack([q.v for q in till.parts])
middle = (points.min(0) + points.max(0)) / 2
till.position = world((7.4 - middle[0], 4.1 - middle[1], TOP - points[:, 2].min()))
sets.telephone(p, local((5.38, 4.12, TOP)), heading_of(90))  # its keys are towards the seller
for i in range(3):
    fixtures.box((5.98 + 0.012 * i, 4.0 + 0.01 * i, TOP + 0.006 + 0.012 * i), (0.19, 0.13, 0.012), 'white', yaw=8 - 9 * i, colour=(206, 176, 120))
fixtures.cylinder((6.55, 3.97, TOP), (6.55, 3.97, TOP + 0.045), 0.055, 'metalic_64', 10, end_radius=0.015)
# The note leans on a small stand beside the till, towards the customer.
fixtures.box((6.98, 3.97, TOP + 0.09), (0.19, 0.012, 0.18), 'cj_wood1', light=0.7)
fixtures.wall((6.895, 3.963, TOP + 0.005), (0.17, 0, 0), (0, 0, 0.17), 'pl_note', uv=(0, 0, 1, 1), light=1.15)
hanging(fixtures, 'pl_passport', (4.7, BACK, 1.65), 0.9, 0.45, '-y')

# A low glass case with cameras along the right wall, under the large print.
block(fixtures, 'camera case', (8.55, 2.35, 0.36), (0.46, 1.9, 0.72), 'cj_wood1', light=0.8)
fixtures.box((8.55, 2.35, 0.725), (0.42, 1.86, 0.012), 'white', colour=(120, 40, 45))
for i, y in enumerate((1.6, 1.9, 2.2, 2.5, 2.8, 3.1)):
    camera(fixtures, 8.52, y, 0.732, -90 + (8, -10, 4, -6, 12, -4)[i], (BLACK, LEATHER, CHROME)[i % 3])
for y in (1.41, 3.29):
    for x in (8.33, 8.77):
        fixtures.box((x, y, 0.83), (0.02, 0.02, 0.22), 'metalic_64')
for x in (8.33, 8.77):
    fixtures.box((x, 2.35, 0.945), (0.02, 1.9, 0.02), 'metalic_64')
for y in (1.41, 2.35, 3.29):
    fixtures.box((8.55, y, 0.945), (0.44, 0.02, 0.02), 'metalic_64')

GLASS_UV = (0.02, 0.02, 0.14, 0.14)  # a part of the glass picture without its streaks
case_glass = Mesh()
case_glass.wall((8.32, 3.3, 0.72), (0, -1.9, 0), (0, 0, 0.22), 'a51_glass', uv=GLASS_UV, colour=(200, 200, 200))
case_glass.wall((8.32, 3.3, 0.945), (0, -1.9, 0), (0.45, 0, 0), 'a51_glass', uv=GLASS_UV, colour=(200, 200, 200))
for y, a, b in ((1.4, 8.32, 8.77), (3.3, 8.77, 8.32)):
    case_glass.wall((a, y, 0.72), (b - a, 0, 0), (0, 0, 0.22), 'a51_glass', uv=GLASS_UV, colour=(200, 200, 200))

# The window display: a low stand behind the glass with cameras, films and a small white rack, as the painted window had.
block(fixtures, 'window stand', (5.28, 0.62, 0.36), (2.8, 0.56, 0.72), 'cj_wood1', light=0.75)
fixtures.box((5.28, 0.62, 0.728), (2.78, 0.54, 0.014), 'white', colour=(120, 40, 45))
for z in (1.02, 1.30):
    fixtures.box((5.28, 0.68, z), (0.9, 0.3, 0.025), 'white', colour=(235, 232, 222))
for x in (4.85, 5.71):
    for y in (0.55, 0.81):
        fixtures.box((x, y, 1.02), (0.025, 0.025, 0.57), 'white', colour=(235, 232, 222))
for i, x in enumerate((5.02, 5.56)):
    camera(fixtures, x, 0.66, 1.033, (10, -10)[i], (LEATHER, CHROME)[i])
    for k in range(2):
        film(fixtures, x - 0.05 + 0.095 * k, 0.66, 1.313, (i + k) % 4)
for i, x in enumerate((5.48, 5.76)):
    camera(fixtures, x, 0.48, 0.735, (14, -14)[i], (BLACK, LEATHER)[i])


def easel(mesh, name, x, y, z, width):
    """A print in a frame that leans on a small foot, turned to the street."""
    framed(mesh, name, (x, y + 0.03, z + width * 0.375 + 0.035), width, '-y')
    mesh.box((x, y + 0.08, z + width * 0.2), (0.06, 0.1, width * 0.4), 'cj_wood1', light=0.6)
    mesh.wall((x + width / 2 + 0.02, y + 0.031, z + 0.02), (-width - 0.04, 0, 0), (0, 0, width * 0.75 + 0.03), 'cj_wood1', light=0.6)


easel(gallery, 'town', 4.25, 0.56, 0.735, 0.56)
easel(gallery, 'dam', 6.3, 0.56, 0.735, 0.56)
fixtures.box((4.97, 0.42, 0.80), (0.46, 0.02, 0.13), 'white', colour=(240, 236, 222))
fixtures.wall((4.75, 0.409, 0.736), (0.44, 0, 0), (0, 0, 0.13), 'pl_card', light=1.15, uv=(0, 0, 1, 1))

# A rack with postcards that turns, between the door and the counter.
RACK = (3.55, 2.35)
fixtures.cylinder((*RACK, 0), (*RACK, 0.03), 0.22, 'cj_black_metal', 10, solid=True)
fixtures.cylinder((*RACK, 0.03), (*RACK, 1.68), 0.018, 'metalic_64', 6, solid=True)
solid_boxes.append(('postcard rack', np.array((*RACK, 0)) - (0.2, 0.2, 0), np.array((*RACK, 1.6)) + (0.2, 0.2, 0)))
cards = ('chiliad', 'bridge', 'lighthouse', 'farm', 'city', 'vinewood', 'town', 'forest_peak', 'dam', 'dillimore', 'bobcat', 'sadler')
for row, z in enumerate((0.78, 1.08, 1.38)):
    for side in range(4):
        r = turn(side * 90 + 20)
        middle = np.array((*RACK, z)) + np.array((0, -0.15, 0)) @ r
        texture, (u0, v0, u1, v1) = PRINTS[cards[row * 4 + side]]
        right = np.array((0.24, 0, 0)) @ r
        gallery.wall(middle - right / 2, right, (0, 0, 0.18), texture, uv=(u0, v0, u1, v1), light=1.1)
        gallery.wall(middle + right / 2 + np.array((0, 0.006, 0)) @ r, -right, (0, 0, 0.18), 'white', colour=(225, 220, 205))
        fixtures.box(np.array((*RACK, z - 0.012)) + np.array((0, -0.15, 0)) @ r, (0.27, 0.03, 0.022), 'metalic_64', side * 90 + 20)
        fixtures.cylinder((*RACK, z), np.array((*RACK, z)) + np.array((0, -0.14, 0)) @ r, 0.006, 'metalic_64', 4, caps=False)

fixtures.cylinder((*RACK, 1.66), (*RACK, 1.70), 0.03, 'metalic_64', 8, end_radius=0.012)

# A chair to wait on, beside the window, and a door mat.
for dx, dy in ((-0.19, -0.19), (0.19, -0.19), (-0.19, 0.19), (0.19, 0.19)):
    fixtures.box((7.55 + dx, 0.62 + dy, 0.23), (0.04, 0.04, 0.46), 'cj_wood1', light=0.6, solid=True)
block(fixtures, 'chair', (7.55, 0.62, 0.48), (0.46, 0.46, 0.05), 'cj_wood1', bottom=True, light=0.95)
for dx in (-0.19, 0.19):
    fixtures.box((7.55 + dx, 0.41, 0.72), (0.04, 0.04, 0.48), 'cj_wood1', light=0.7, solid=True)
fixtures.box((7.55, 0.41, 0.88), (0.42, 0.035, 0.16), 'cj_wood1', light=0.9, solid=True)
lamps.box((1.62, 0.7, 0.006), (1.3, 0.7, 0.012), 'white', colour=(70, 45, 35), bottom=False)
lamps.box((1.62, 0.7, 0.008), (1.18, 0.58, 0.016), 'white', colour=(112, 82, 58), bottom=False)

# ---------------------------------------------------------------------------------------------------------------- the studio
studio = Mesh()
# The cloth hangs from a pole on two stands, and runs forward over the floor.
CLOTH_X = (0.75, 3.45)
width = CLOTH_X[1] - CLOTH_X[0]
studio.cylinder((CLOTH_X[0] - 0.1, BACK - 0.12, 2.7), (CLOTH_X[1] + 0.1, BACK - 0.12, 2.7), 0.04, 'metalic_64', 8)
for x in (CLOTH_X[0] - 0.08, CLOTH_X[1] + 0.08):
    studio.cylinder((x, BACK - 0.12, 0), (x, BACK - 0.12, 2.7), 0.018, 'cj_black_metal', 6, solid=True)
curve = [(BACK - 0.09, 2.7), (BACK - 0.09, 0.6), (BACK - 0.16, 0.25), (BACK - 0.34, 0.06), (BACK - 0.6, 0.012), (BACK - 1.35, 0.01)]
length = 0
for (y0, z0), (y1, z1) in zip(curve, curve[1:]):
    step = np.hypot(y1 - y0, z1 - z0)
    studio.quad([(CLOTH_X[0], y1, z1), (CLOTH_X[1], y1, z1), (CLOTH_X[1], y0, z0), (CLOTH_X[0], y0, z0)],
                [(0, (length + step) / 2.9), (1, (length + step) / 2.9), (1, length / 2.9), (0, length / 2.9)], 'pl_cloth', light=1.0 + 0.1 * (z1 < 0.3))
    length += step
# The camera on its tripod, turned to the cloth.
TRIPOD = (2.15, 6.55)
for a in (90, 210, 330):
    foot = (TRIPOD[0] + 0.36 * np.cos(np.radians(a)), TRIPOD[1] + 0.36 * np.sin(np.radians(a)), 0.02)
    studio.cylinder(foot, (*TRIPOD, 1.18), 0.016, 'cj_black_metal', 6, solid=True)
studio.cylinder((*TRIPOD, 1.15), (*TRIPOD, 1.36), 0.022, 'metalic_64', 8, solid=True)
tx, ty = TRIPOD
studio.box((tx, ty, 1.38), (0.2, 0.46, 0.04), 'cj_wood1', light=0.9, solid=True)  # the bed of the camera
studio.box((tx, ty - 0.17, 1.53), (0.27, 0.08, 0.26), 'cj_wood1', light=0.75, solid=True)  # the back
studio.box((tx, ty - 0.215, 1.53), (0.19, 0.012, 0.18), 'white', colour=(75, 88, 98))  # its ground glass
for i in range(7):  # the bellows, narrower towards the lens
    size = 0.23 - 0.014 * i - 0.02 * (i % 2)
    studio.box((tx, ty - 0.11 + 0.035 * i, 1.53), (size, 0.035, size), 'white', colour=(120, 40, 35) if i % 2 else (90, 30, 28))
studio.box((tx, ty + 0.15, 1.53), (0.17, 0.04, 0.19), 'cj_wood1', light=0.9, solid=True)  # the front
studio.cylinder((tx, ty + 0.17, 1.53), (tx, ty + 0.25, 1.53), 0.05, 'metalic_64', 12)
studio.cylinder((tx, ty + 0.251, 1.53), (tx, ty + 0.252, 1.53), 0.035, 'white', 12, colour=(50, 70, 100))
studio.cylinder((tx - 0.1, ty, 1.38), (tx - 0.16, ty, 1.38), 0.025, 'metalic_64', 8)  # the knob that moves the front
solid_boxes.append(('tripod', np.array((*TRIPOD, 0)) - (0.3, 0.3, 0), np.array((*TRIPOD, 1.6)) + (0.3, 0.3, 0)))


def studio_lamp(x, y, yaw):
    """A lamp with a square diffuser on a stand. yaw 0 looks to -y."""
    r = turn(yaw)
    for a in (30, 150, 270):
        studio.cylinder((x + 0.3 * np.cos(np.radians(a)), y + 0.3 * np.sin(np.radians(a)), 0.02), (x, y, 0.35), 0.014, 'cj_black_metal', 5, solid=True)
    studio.cylinder((x, y, 0.3), (x, y, 1.75), 0.018, 'metalic_64', 6, solid=True)
    centre = np.array((x, y, 1.98))
    studio.box(centre, (0.55, 0.16, 0.55), 'white', yaw, colour=BLACK, solid=True)
    studio.cylinder(centre + np.array((0, 0.08, 0)) @ r, centre + np.array((0, 0.24, 0)) @ r, 0.22, 'white', 4, end_radius=0.07, colour=(70, 70, 72))
    face = centre + np.array((0, -0.082, 0)) @ r
    right = np.array((0.49, 0, 0)) @ r
    studio.wall(face - right / 2 - (0, 0, 0.245), right, (0, 0, 0.49), 'white', colour=(255, 250, 230), light=1.6)
    solid_boxes.append(('studio lamp', np.array((x - 0.25, y - 0.25, 0)), np.array((x + 0.25, y + 0.25, 2.2))))


studio_lamp(0.6, 7.25, 135)  # both look at the person in front of the cloth
studio_lamp(3.95, 7.2, 225)
# A stool for the sitter, and a small table with a comb and hair spray to tidy up before the picture.
STOOL = (TRIPOD[0], 8.35)  # on the line that the camera looks along
for dx, dy in ((-0.13, -0.13), (0.13, -0.13), (-0.13, 0.13), (0.13, 0.13)):
    studio.cylinder((STOOL[0] + dx * 1.3, STOOL[1] + dy * 1.3, 0.02), (STOOL[0] + dx * 0.7, STOOL[1] + dy * 0.7, 0.55), 0.017, 'cj_wood1', 5, solid=True)
block(studio, 'stool', (*STOOL, 0.575), (0.32, 0.32, 0.05), 'cj_wood1', bottom=True)
block(studio, 'dressing table', (4.75, 8.9, 0.74), (0.8, 0.45, 0.04), 'cj_wood1', bottom=True)
for x in (4.4, 5.1):
    for y in (8.72, 9.08):
        studio.box((x, y, 0.36), (0.04, 0.04, 0.72), 'cj_wood1', light=0.6, solid=True)
studio.box((4.62, 8.85, 0.768), (0.17, 0.035, 0.012), 'white', yaw=12, colour=BLACK)
studio.box((4.93, 8.95, 0.83), (0.07, 0.07, 0.14), 'white', colour=(150, 60, 90))

# ---------------------------------------------------------------------------------------------------------------- the darkroom
dark = Mesh()
RED_DARK, RED_METAL = (185, 55, 45), (215, 120, 105)
# The bench with three trays along the right wall, with bottles on a shelf above.
block(dark, 'bench', (8.47, 7.15, 0.86), (0.66, 2.3, 0.05), 'cj_wood1', bottom=True, colour=RED_METAL)
for y in (6.05, 8.25):
    for x in (8.2, 8.74):
        dark.box((x, y, 0.42), (0.05, 0.05, 0.84), 'cj_wood1', colour=RED_DARK, solid=True)
dark.box((8.47, 7.15, 0.3), (0.6, 2.24, 0.03), 'cj_wood1', colour=RED_DARK)
for y, liquid in ((6.45, (130, 40, 30)), (7.15, (170, 90, 60)), (7.85, (120, 70, 80))):
    for dx, dy, sx, sy in ((-0.2, 0, 0.02, 0.54), (0.2, 0, 0.02, 0.54), (0, -0.26, 0.38, 0.02), (0, 0.26, 0.38, 0.02)):
        dark.box((8.45 + dx, y + dy, 0.915), (sx, sy, 0.06), 'white', colour=(230, 190, 180))
    dark.box((8.45, y, 0.895), (0.38, 0.5, 0.012), 'white', colour=liquid)
    dark.box((8.46, y + 0.04, 0.903), (0.2, 0.26, 0.002), 'white', yaw=9, colour=(245, 180, 170))
dark.box((8.66, 7.15, 1.55), (0.24, 2.0, 0.03), 'cj_wood1', colour=RED_DARK)
for i, y in enumerate((6.3, 6.5, 6.7, 7.5, 7.72)):
    dark.cylinder((8.66, y, 1.565), (8.66, y, 1.83), 0.06, 'white', 8, colour=((95, 45, 30), (60, 30, 30), (150, 80, 60))[i % 3])
    dark.cylinder((8.66, y, 1.83), (8.66, y, 1.88), 0.022, 'white', 8, colour=(200, 150, 140))
# The enlarger on its own table in the back corner.
block(dark, 'enlarger table', (6.35, 8.84, 0.76), (1.1, 0.62, 0.05), 'cj_wood1', bottom=True, colour=RED_METAL)
for x in (5.86, 6.84):
    for y in (8.6, 9.08):
        dark.box((x, y, 0.37), (0.05, 0.05, 0.74), 'cj_wood1', colour=RED_DARK, solid=True)
dark.box((6.2, 8.88, 0.81), (0.42, 0.44, 0.04), 'white', colour=(150, 110, 100))
dark.cylinder((6.2, 9.04, 0.82), (6.2, 9.04, 1.75), 0.022, 'metalic_64', 8, colour=RED_METAL)
dark.box((6.2, 8.9, 1.55), (0.22, 0.24, 0.24), 'white', colour=(110, 60, 55))
dark.cylinder((6.2, 8.9, 1.43), (6.2, 8.9, 1.33), 0.055, 'white', 10, colour=(60, 35, 35))
dark.cylinder((6.2, 8.9, 1.67), (6.2, 8.9, 1.79), 0.08, 'white', 10, colour=(120, 70, 60))
dark.box((6.62, 8.85, 0.86), (0.2, 0.3, 0.14), 'white', colour=(60, 40, 40))  # a box of paper
# Wet prints on a line across the room, and the red lamp above the bench.
dark.cylinder((5.5, 8.15, 2.28), (8.8, 8.15, 2.28), 0.006, 'white', 4, caps=False, colour=(210, 170, 160))
for i, (x, name) in enumerate(((5.95, 'sadler'), (6.45, 'farm'), (6.95, 'bobcat'), (7.45, 'lighthouse'), (7.95, 'town'))):
    texture, uv = PRINTS[name]
    low = 1.97 - 0.015 * (i % 2)
    dark.wall((x - 0.19, 8.15, low), (0.38, 0, 0), (0, 0, 0.29), texture, uv=uv, colour=(255, 150, 135))
    dark.wall((x + 0.19, 8.156, low), (-0.38, 0, 0), (0, 0, 0.29), 'white', colour=(115, 45, 40))
    for dx in (-0.14, 0.14):
        dark.box((x + dx, 8.153, low + 0.3), (0.025, 0.018, 0.055), 'cj_wood1', colour=RED_METAL)
dark.box((8.74, 7.15, 2.25), (0.12, 0.36, 0.2), 'white', colour=(90, 30, 25))
dark.wall((8.677, 7.3, 2.18), (0, -0.3, 0), (0, 0, 0.14), 'white', colour=(255, 70, 40), light=1.6)
dark.box((5.53, 8.4, 1.95), (0.04, 0.3, 0.3), 'white', colour=(230, 190, 180))  # a clock
dark.cylinder((5.55, 8.4, 1.95), (5.56, 8.4, 1.95), 0.12, 'white', 12, colour=(250, 215, 205))
for end in ((0, 0.0, 0.09), (0, 0.06, -0.02)):
    dark.cylinder((5.565, 8.4, 1.95), np.array((5.565, 8.4, 1.95)) + end, 0.006, 'white', 4, colour=(40, 20, 20))
hanging(fixtures, 'pl_darksign', (DARK_X, 6.1, 1.65), 0.44, 0.22, '-x')

# What stops people, as boxes: the counter with what stands on it, the shelves behind it, the case, the window display, the rack
# and the chair.
for low, high in (((5.0, 3.76, 0), (7.93, 4.40, 1.30)), ((5.75, DARK_Y - 0.29, 1.0), (8.45, DARK_Y, 2.2)), ((8.32, 1.38, 0), (8.8, 3.32, 0.96)),
                  ((3.86, 0.33, 0), (6.70, 0.92, 1.44)), ((RACK[0] - 0.2, RACK[1] - 0.2, 0), (RACK[0] + 0.2, RACK[1] + 0.2, 1.7)),
                  ((7.32, 0.39, 0), (7.78, 0.86, 0.96))):
    fixtures.stop(low, high)
fixtures.make()
case_glass.make().flags = 0x200004
lamps.make()
gallery.make()
studio.make()
dark.make()

# The door of the darkroom, hinged at the back, so that it opens away from the counter side.
dark_door = p.door('dark', local((DARK_X + THICK / 2, DARK_DOOR[1] + 0.03, 0.0)))
dark_door.rows = turn(-90) @ F_ROWS
# The glass door of the shop.
door = p.door('shop', local((ENTRANCE[0][0] - 0.03, 0.12, 0.0)))
door.rows = F_ROWS

# ---------------------------------------------------------------------------------------------------------------- the building
building = p.building
holes = [((x0, -0.3, z0 if z0 else -0.3), (x1, 0.3, z1)) for (x0, z0), (x1, z1) in (ENTRANCE, WINDOW)]
parts = []
for q in building.parts:
    for low, high in holes:
        front = lambda i, q=q: q.texture(i) == FRONT_TEXTURE
        q = cut.part(q, low, high, rows=F, origin=ORIGIN, only=front)
    parts.append(q)
# The collision: the doorway, a little wider so that the door can swing, the window, and the whole room behind the front.
solid = building.collision
doorway = ((ENTRANCE[0][0] - 0.08, -0.3, 0.0), (DOOR_END + 0.08, 0.35, ENTRANCE[1][1] + 0.08))
for low, high in [doorway, ((LEFT, 0.03, -0.02), (RIGHT, BACK, CEILING))] + holes[1:]:
    solid = cut.collision(solid, low, high, rows=F, origin=ORIGIN)
p.change_building(parts, solid)

# ---------------------------------------------------------------------------------------------------------------- the people
# They are inside already when CJ arrives: Charles behind the counter, a customer, somebody who looks at the photographs,
# and somebody who waits in front of the cloth for a portrait.
CROWD = [  # model, where in F, the direction they look, animation, what they do
    (57, (6.3, 4.75), (0, -1), 'ped, IDLE_chat', 'Charles, behind the counter'),
    (89, (6.25, 3.3), (0, 1), 'GANGS, prtial_gngtlkA', 'customer at the counter'),
    (161, (1.2, 3.4), (-1, 0), 'COP_AMBIENT, Coplook_think', 'looks at the photographs'),
    (198, (1.75, 8.3), (0.15, -1), 'DEALER, DEALER_IDLE', 'waits for a portrait'),
]


def heading(dx, dy):
    x, y = (world((dx, dy, 0)) - world((0, 0, 0)))[:2]
    return round(float(np.degrees(np.arctan2(-x, y)))) % 360


corners = np.array([world((x, y, z)) for x in (LEFT, RIGHT) for y in (0.0, BACK) for z in (-0.5, CEILING + 0.4)])
low, high = corners.min(0), corners.max(0)
box3 = lambda a, b: '%.2f,%.2f,%.1f, %.2f,%.2f,%.1f' % (a[0], a[1], low[2], b[0], b[1], high[2])
# The room is turned against the map, so the box also covers pieces of the pavement. Take out the strips in front of the shop.
outs = []
edges = np.linspace(low[0], high[0], 9)
a, b = world((-3.0, 0.0, 0)), world((12.0, 0.0, 0))
outward = world((0, -1, 0)) - world((0, 0, 0))
for x0, x1 in zip(edges, edges[1:]):
    ys = [a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for x in (x0, x1)]
    if outward[1] > 0 and max(ys) < high[1]:
        outs.append(box3((x0, max(max(ys), low[1])), (x1, high[1])))
    elif outward[1] < 0 and min(ys) > low[1]:
        outs.append(box3((x0, low[1]), (x1, min(min(ys), high[1]))))
p.ini = '''[Indoor.PhotoLabAngelPine]
Box=%s
%sName=CSCHP
Audio=STORE
Sky=4
Windows=1
''' % (box3(low, high), ''.join('Out%d=%s\n' % (i + 1, o) for i, o in enumerate(outs)))
p.ini += '\n[Crowd.PhotoLabAngelPine]\nCenter=%.2f,%.2f,%.2f\n' % tuple(world((4.4, 4.0, 1.0))) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *world((*at, 1.0)), heading(*look), i + 1, anim)
    for i, (model, at, look, anim, _) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------------------- the checks
p.street = world((1.6, -1.8, 0.5))
p.goals = {name: world(f) for name, f in {'inside the door': (1.6, 1.0, 0.5), 'middle of the shop': (2.6, 3.0, 0.5),
                                          'at the counter': (5.6, 3.2, 0.5), 'behind the counter': (7.2, 4.8, 0.5), 'studio': (3.0, 6.1, 0.5),
                                          'on the cloth': (1.3, 8.4, 0.5), 'darkroom': (7.2, 7.0, 0.5), 'camera case': (7.8, 2.3, 0.5)}.items()}
for (x0, z0), (x1, z1) in HOLES:
    p.openings.append({'low': (x0, 0.0, z0), 'high': (x1, FRONT, z1), 'axis': 1, 'rows': F_ROWS, 'origin': world((0, 0, 0))})
EYES = [world(f) for f in ((1.6, 1.0, 1.7), (2.5, 3.0, 1.7), (4.4, 2.0, 1.7), (7.4, 1.4, 1.7), (7.0, 4.8, 1.7), (2.2, 6.0, 1.7), (4.6, 7.8, 1.7),
                          (7.0, 7.2, 1.7), (6.0, 6.0, 1.7), (1.5, 8.4, 1.7))]
DOORS = ('ar_door_shop', 'ar_door_panel')
def own_checks():
    """What the kit cannot check for a wall that is turned against its building, and for our own furniture."""
    out = []
    faces = np.vstack([(q.v[q.t][[i for i in range(len(q.t)) if q.texture(i) == FRONT_TEXTURE]].reshape(-1, 3) - ORIGIN) @ F.T
                       for q in p.original.parts]).reshape(-1, 3, 3)
    if np.abs(faces[..., 1]).max() > 0.012:
        out.append('the front wall is %.1f cm from the outer end of the openings' % (100 * np.abs(faces[..., 1]).max()))
    # Every pane must stop people.
    tri = np.vstack([t.solid() for t in [p.building] + p.room if t.name not in DOORS])
    for ((x0, z0), (x1, z1)), _ in PANES:
        for x in np.linspace(x0 + 0.1, x1 - 0.1, 5):
            for z in np.linspace(z0 + 0.15, z1 - 0.1, 4):
                if not checks._hits(tri, world((x, -0.5, z)), world((x, 0.5, z)) - world((x, -0.5, z)), 1.0):
                    out.append('people can pass through the glass at x %.1f, z %.1f' % (x, z))
    for model, (x, y), _, _, _ in CROWD:
        out += ['ped %d stands in %s' % (model, name) for name, lo, hi in solid_boxes
                if lo[2] < 1.7 and hi[2] > 0.1 and lo[0] - 0.22 < x < hi[0] + 0.22 and lo[1] - 0.22 < y < hi[1] + 0.22]
    return list(dict.fromkeys(out))


def views():
    """out/PhotoLabAngelPine: progress.png, and a sheet of views."""
    folder = p.save()
    things = p.things()
    eye = lambda e, t, size, fov=75, **kw: scene.picture(kw.pop('things', things), world(e), world(t), size, fov, **kw)
    eye((0.6, 0.55, 2.0), (6.0, 5.6, 1.1), (1600, 900), 88).save(os.path.join(folder, 'progress.png'))
    no_doors = [t for t in things if t.name not in DOORS]
    shots = [eye((3.0, -7.5, 2.0), (3.8, 0, 1.6), (800, 500)), eye((8.0, -3.2, 1.7), (3.5, 2.5, 1.2), (800, 500)),
             eye((0.6, 0.55, 2.0), (6.0, 5.6, 1.1), (800, 500), 88), eye((7.9, 0.9, 1.9), (0.5, 4.3, 1.3), (800, 500), 85),
             eye((2.6, 2.6, 1.7), (8.8, 2.4, 1.4), (800, 500), 85), eye((4.5, 2.0, 1.65), (7.2, 5.6, 1.4), (800, 500)),
             eye((7.5, 5.1, 1.75), (4.0, 1.0, 1.0), (800, 500), 85), eye((4.9, 5.6, 1.9), (1.5, 9.2, 1.0), (800, 500), 85),
             eye((5.65, 6.35, 1.8), (8.4, 8.6, 1.0), (800, 500), 90), eye((8.4, 8.6, 1.8), (5.5, 6.2, 1.0), (800, 500), 90),
             eye((0.5, 9.0, 2.0), (4.5, 5.5, 1.0), (800, 500), 85), eye((1.6, 3.0, 1.6), (1.6, 0, 1.3), (800, 500), 80),
             eye((4.4, 4.6, 26), (4.4, 4.7, 0), (800, 500), 40, cut=world((0, 0, 2.5))[2]),
             eye((4.4, 4.6, 26), (4.4, 4.7, 0), (800, 500), 40, cut=world((0, 0, 1.3))[2], collision=True),
             eye((2.6, -1.6, 1.6), (1.6, 0.2, 1.3), (800, 500)), eye((5.4, -2.6, 1.75), (5.2, 0.3, 1.7), (800, 500))]
    sheet = Image.new('RGB', (1600, 500 * len(shots) // 2))
    for i, v in enumerate(shots):
        sheet.paste(v, (800 * (i % 2), 500 * (i // 2)))
    sheet.save(os.path.join(folder, 'views.png'))


if __name__ == '__main__':
    # The kit reads textures from several threads, which fails when two write the same new one. Read each once before.
    for t in p.things():
        for part in t.parts:
            for m in part.materials:
                if m['texture']:
                    txd.image(t.archive, m['texture'])
    problems = p.check(EYES, DOORS) + own_checks()
    print('\n'.join(problems) or 'every check passed')
    views()
    print(p.save())
