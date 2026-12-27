"""A wax museum that nobody visits any more, in an empty shop unit at the north end of the east wing of the Chinatown mall in Las
Venturas (chnatwnmll15_lvs). We use the unit behind the northern pair of painted shop doors.

In the frame of the building (the street is at -x, +y is north):

    lobby      behind the window: the ticket desk and a bench
    corridor   five scenes behind ropes: a barber of 1890, an astronaut, a cowboy, a queen, and one with only its card
    workshop   through a real door: heads, hands, eyes, wigs, the wax pot, and a kitchen table in the corner

The story, for those who look: the fifth scene has its card and the wallpaper of a kitchen, and nothing else. Its figure sits at a
table in the workshop, before the same wallpaper, across from an empty plate. In the evening the owner stands there and looks."""
import math
import os
import random
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import cut
import dff
import flat
import life
import moving
import pictures
import scene
import sets
import simple
import txd
from assets import chunks
from place import Place

p = Place('WaxWorksLV', 'chnatwnmll15_lvs', (2640.0, 1831.1), 100460)
B = p.building
assert np.allclose(B.rows, np.eye(3)), 'the building is turned now'
rng = random.Random(1956)

# ------------------------------------------------------------------------------------------------------------- the measures
F = -8.62                           # our floor, 3 cm above the pavement
OUT_FACE, XG = -0.93, -0.68         # the face of the building, and the plane of its recessed windows
Y0, Y1 = 49.38, 55.63               # the sides of the window, which are also the sides of the rooms
XW, XWB, XE = 7.66, 7.76, 11.80     # the two faces of the wall to the workshop, and the back wall
HC = F + 3.20                       # the ceiling
TOP = -5.02                         # the top of the painted window in the building
CY0, CY1 = 51.65, 53.35             # the corridor between the two ropes
BAYS = (1.35, 3.45, 5.55, XW)       # the scenes are between these, on both sides of the corridor
DOOR_Y = 52.5                       # the middle of both doors
DIM, LIT, WORK, DAY = (102, 84), (188, 162), (170, 140), (186, 110)

# ------------------------------------------------------------------------------------------------------------- textures
for name, archive, texture in (('wx_boards', 'cj_kitchen', 'cj_wood1'), ('wx_velvet', 'lee_strip2', 'strip_curtain'),
                               ('wx_ceil', 'rybath', 'mp_apt1_ceiling')):
    p.texture(name, like=(archive, texture))
sets.glass(p)
GLASS = sets.CLEAR_GLASS


def font(name, size):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, max(int(size), 8))


def text(d, at, words, face, size, fill, width):
    """Words centred on a point, made smaller until they fit the width."""
    f = font(face, size)
    while d.textlength(words, font=f) > width:
        size -= 2
        f = font(face, size)
    d.text(at, words, font=f, fill=fill, anchor='mm')


def grain(colour, seed, amount=8, size=(128, 128)):
    r = np.random.default_rng(seed)
    soft = np.asarray(Image.fromarray(r.integers(80, 176, (8, 8), np.uint8)).resize(size, Image.BICUBIC), float) - 128
    a = np.array(colour, float) + (r.normal(0, amount / 2, size[::-1]) + soft * amount / 60)[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


# The wallpaper of one kitchen: cream with small flowers. The empty scene and the corner of the table have it.
paper_ = grain((214, 200, 160), 3, 6)
d = ImageDraw.Draw(paper_)
for x0 in range(0, 128, 32):
    d.line((x0 + 16, 0, x0 + 16, 127), fill=(190, 172, 132), width=2)
for i, (x, y) in enumerate((x, y) for y in range(12, 128, 32) for x in range(0, 128, 32)):
    for k in range(5):
        a = k * 2 * math.pi / 5 + i
        d.ellipse((x + 5 * math.cos(a) - 3, y + 5 * math.sin(a) - 3, x + 5 * math.cos(a) + 3, y + 5 * math.sin(a) + 3), fill=(166, 74, 66))
    d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(226, 190, 90))
p.texture('wx_kitchen', paper_, plain=True)
stripes = grain((112, 122, 104), 5, 6)
d = ImageDraw.Draw(stripes)
for x in range(0, 128, 16):
    d.rectangle((x, 0, x + 5, 127), fill=(166, 160, 128))
p.texture('wx_stripe', stripes, plain=True)
p.texture('wx_dark', grain((62, 34, 40), 7, 10), plain=True)
p.texture('wx_concrete', grain((126, 122, 114), 9, 16), plain=True)
p.texture('wx_plaster', grain((158, 156, 136), 11, 14), plain=True)

# One palette for everything that only has a colour.
COLOURS = {'black': (22, 20, 22), 'white': (232, 230, 224), 'cream': (226, 212, 176), 'red': (160, 34, 32), 'wine': (96, 20, 30),
           'gold': (206, 166, 62), 'brass': (170, 132, 62), 'brown': (108, 70, 42), 'dark': (56, 38, 28), 'ply': (176, 142, 96),
           'steel': (146, 150, 156), 'wax': (232, 206, 176), 'blue': (44, 62, 110), 'green': (64, 100, 84), 'grey': (104, 102, 100),
           'alu': (192, 194, 196), 'bulb': (255, 244, 204), 'rock': (150, 148, 144), 'felt': (34, 76, 52), 'enamel': (214, 222, 214),
           'hairbrown': (78, 48, 28), 'hairblack': (30, 24, 24), 'hairgrey': (168, 164, 158), 'hairred': (140, 62, 28),
           'iris_blue': (80, 130, 180), 'iris_brown': (100, 62, 32), 'iris_green': (90, 130, 80), 'soup': (168, 92, 40),
           'bread': (182, 130, 66), 'flame': (90, 150, 255), 'fur': (240, 238, 230), 'leather': (120, 74, 40), 'skin': (188, 148, 128)}
NAMES = list(COLOURS)
swatches = Image.new('RGB', (256, 256))
for k, colour in enumerate(COLOURS.values()):
    swatches.paste(colour, ((k % 8) * 32, (k // 8) * 32, (k % 8) * 32 + 32, (k // 8) * 32 + 32))
p.texture('wx_palette', swatches, plain=True)

# Every card and notice, on one atlas. name -> its rectangle in pixels.
CARDS = {'barber': (0, 0, 512, 256), 'moon': (512, 0, 1024, 256), 'cowboy': (0, 256, 512, 512), 'queen': (512, 256, 1024, 512),
         'odette': (0, 512, 512, 768), 'price': (512, 512, 768, 896), 'private': (768, 512, 1024, 640), 'dignity': (768, 640, 1024, 896),
         'please': (0, 768, 512, 896), 'sunday': (0, 896, 256, 1024), 'closed': (256, 896, 512, 1024)}
CREAM, INK, RED, BLUE_INK = (232, 222, 190), (40, 32, 26), (150, 36, 30), (34, 46, 104)
cards = Image.new('RGB', (1024, 1024), CREAM)


def card_picture(name, draw, ground=CREAM):
    x0, y0, x1, y1 = CARDS[name]
    im = Image.new('RGB', (x1 - x0, y1 - y0), ground)
    draw(ImageDraw.Draw(im), x1 - x0, y1 - y0)
    cards.paste(im, (x0, y0))


def scene_card(number, title, first, second):
    def draw(d, w, h):
        d.rectangle((8, 8, w - 9, h - 9), outline=(150, 120, 60), width=6)
        text(d, (w / 2, 42), 'SCENE %s' % number, 'timesbd', 34, RED, w - 60)
        text(d, (w / 2, 104), title, 'timesbd', 58, INK, w - 40)
        text(d, (w / 2, 170), first, 'timesi', 38, INK, w - 40)
        text(d, (w / 2, 218), second, 'times', 34, INK, w - 40)
    return draw


card_picture('barber', scene_card('ONE', 'THE BARBER', 'Mr. Cornelius Pettibone, 1890.', 'A shave and a haircut, ten cents.'))
card_picture('moon', scene_card('TWO', 'ON THE MOON', 'Commander Ray Halloran.', 'His first night shift up there.'))
card_picture('cowboy', scene_card('THREE', 'THE LAST HAND', 'Dusty Abel Crane, 1878.', 'He lost it all on two pairs.'))
card_picture('queen', scene_card('FOUR', 'HER MAJESTY', 'Ottilie II of Vessaria.', 'Vessaria is no longer on the maps.'))
card_picture('odette', scene_card('FIVE', 'ODETTE AT SUPPER', 'A kitchen in Las Venturas, 1968.', 'Not on display.'))


def price(d, w, h):
    d.rectangle((8, 8, w - 9, h - 9), outline=RED, width=5)
    text(d, (w / 2, 54), 'ADMISSION', 'timesbd', 44, RED, w - 30)
    for k, (what, cost) in enumerate((('Adults', '$2.00'), ('Children', '$1.00'), ('Seniors', '$1.50'))):
        d.text((24, 128 + 52 * k), what, font=font('times', 34), fill=INK, anchor='lm')
        d.text((w - 24, 128 + 52 * k), cost, font=font('timesbd', 34), fill=INK, anchor='rm')
    text(d, (w / 2, 304), 'Open ten to eight', 'timesi', 30, INK, w - 30)
    text(d, (w / 2, 348), 'Since 1956', 'times', 28, INK, w - 30)


card_picture('price', price)
card_picture('private', lambda d, w, h: (d.rectangle((6, 6, w - 7, h - 7), outline=INK, width=5),
                                         text(d, (w / 2, 46), 'WORKSHOP', 'arialbd', 40, INK, w - 30), text(d, (w / 2, 94), 'PRIVATE', 'arialbd', 30, RED, w - 30)))


def dignity(d, w, h):
    for k, words in enumerate(('Above the red line', 'they lose their', 'dignity.')):
        text(d, (w / 2, 60 + 62 * k), words, 'Inkfree', 40, BLUE_INK, w - 24)


card_picture('dignity', dignity, (240, 232, 150))
card_picture('please', lambda d, w, h: (text(d, (w / 2, 44), 'PLEASE DO NOT TOUCH THE FIGURES', 'timesbd', 34, INK, w - 30),
                                        text(d, (w / 2, 92), 'Thank you.', 'timesi', 34, INK, w - 30)))
card_picture('sunday', lambda d, w, h: (text(d, (w / 2, 44), 'Sunday: soup.', 'Inkfree', 36, BLUE_INK, w - 20),
                                        text(d, (w / 2, 90), 'Get the good bread.', 'Inkfree', 28, BLUE_INK, w - 20)), (244, 240, 226))
card_picture('closed', lambda d, w, h: (text(d, (w / 2, 42), 'RING THE BELL', 'arialbd', 32, RED, w - 20),
                                        text(d, (w / 2, 90), 'We are here.', 'timesi', 32, INK, w - 20)))
p.texture('wx_cards', cards)

sign = grain((66, 22, 30), 13, 6, (1024, 256))
d = ImageDraw.Draw(sign)
d.rectangle((20, 20, 1003, 235), outline=(206, 166, 62), width=7)
text(d, (512, 104), "PELL'S WAX MUSEUM", 'georgiab', 92, CREAM, 940)
text(d, (512, 190), 'HISTORY, AS LARGE AS LIFE  -  SINCE 1956', 'georgia', 40, (214, 170, 70), 900)
p.texture('wx_sign', sign)


def backdrop(eye, target, old=False, moon=False):
    """A photo of the desert, as the painted back of a scene."""
    if not moon:
        return pictures.photo(eye, target, (256, 256), radius=300, old=old)
    middle = (np.asarray(eye, float) + target) / 2
    land = [t for t in scene.around(middle[0], middle[1], 600) if t.parts]
    a = np.asarray(scene.picture(land, eye, target, (512, 512), 60).resize((256, 256), Image.LANCZOS)).astype(float)
    sky = (abs(a - (150, 185, 215)) <= 30).all(2)                # the one colour that the renderer gives the sky
    grey = a @ (0.3, 0.55, 0.15)
    out = np.repeat(grey[..., None], 3, 2) * 1.05
    out *= 0.72
    out[sky] = (10, 10, 20)
    stars = np.random.default_rng(17)
    for x, y in stars.integers(1, 254, (90, 2)):
        if sky[y, x]:
            out[y:y + 2, x:x + 2] = stars.integers(150, 255)
    im = Image.fromarray(out.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    d.ellipse((128, 6, 162, 40), fill=(70, 110, 170))           # the Earth, in the open sky over the arches
    d.pieslice((128, 6, 162, 40), 100, 280, fill=(22, 30, 60))
    return im


views = Image.new('RGB', (512, 256))
views.paste(backdrop((110, 2110, 45), (-60, 2180, 35), moon=True), (0, 0))
views.paste(backdrop((-700, 1450, 24), (-800, 1560, 22), old=True), (256, 0))
p.texture('wx_views', views)


# ------------------------------------------------------------------------------------------------------------- the people of wax
HEAD_BONES, HAND_BONES, RIGHT_HAND, LEFT_HAND = (5, 6, 7, 8), (24, 25, 26, 34, 35, 36), (24, 25, 26), (34, 35, 36)


def _turn(x, y, z):
    """A matrix for row vectors: about +x, then +y, then +z, counter-clockwise."""
    out = np.eye(3)
    for axis, degrees in enumerate((x, y, z)):
        a = math.radians(degrees)
        c, s = math.cos(a), math.sin(a)
        i, j = (axis + 1) % 3, (axis + 2) % 3
        r = np.eye(3)
        r[i, i] = r[j, j] = c
        r[i, j], r[j, i] = s, -s
        out = out @ r
    return out


class Ped:
    """A person of the game as a mesh with its skeleton, standing with +x in front and the feet at z 0."""

    def __init__(self, model):
        b = assets.files().get(model + '.dff')
        nodes, skin = [], None

        def walk(start, end):
            nonlocal skin
            for kind, s, e, _ in chunks(b, start, end):
                if kind == dff.BONES and struct.unpack_from('<3i', b, s)[2]:
                    nodes.extend(struct.unpack_from('<3i', b, s + 20 + 12 * i) for i in range(struct.unpack_from('<3i', b, s)[2]))
                elif kind == dff.SKIN:
                    skin = s
                elif kind in (dff.CLUMP, dff.FRAMES, dff.GEOMETRIES, dff.GEOMETRY, dff.EXTENSION):
                    walk(s, e)
        walk(0, len(b))
        part = dff.read(b)[0]
        raw = next(dff._geometry(b, s2, e2) for k, s, e, _ in chunks(b, 12, len(b)) if k == dff.GEOMETRIES
                   for k2, s2, e2, _ in chunks(b, s, e) if k2 == dff.GEOMETRY)
        count, used, points = b[skin], b[skin + 1], len(raw.v)
        at = skin + 4 + used
        self.bones = np.frombuffer(b, np.uint8, 4 * points, at).reshape(-1, 4).astype(int)
        self.weights = np.frombuffer(b, '<f4', 4 * points, at + 4 * points).reshape(-1, 4).astype(float)
        inverse = np.frombuffer(b, '<f4', 16 * count, at + 20 * points).reshape(-1, 4, 4).astype(float)
        joints = np.array([-m[3, :3] @ np.linalg.inv(m[:3, :3]) for m in inverse])
        # dff.read turns the mesh upright, and the joints need the same turn.
        fit = np.linalg.lstsq(np.c_[raw.v, np.ones(points)], part.v, rcond=None)[0]
        floor = part.v[:, 2].min()
        self.v = part.v - (0, 0, floor)
        self.joints = np.c_[joints, np.ones(count)] @ fit - (0, 0, floor)
        self.normal, self.t, self.uv, self.texture, self.model = part.normal, part.t, part.uv, part.materials[0]['texture'], model
        self.index = {bone: i for bone, i, _ in nodes}
        self.parent, stack, current = {}, [], -1
        for _, i, flags in nodes:
            self.parent[i] = current
            if flags & 2:
                stack.append(current)
            current = i
            if flags & 1:
                current = stack.pop() if stack else -1
        self.main = self.bones[np.arange(points), self.weights.argmax(1)]

    def faces_of(self, bones):
        """The faces whose three points belong mostly to these bones."""
        mine = np.isin(self.main, [self.index[q] for q in bones if q in self.index])
        return mine[self.t].all(1)

    def posed(self, pose):
        """(points, normals, joints by bone) with the joints turned. pose: bone -> (degrees about x, y, z) in the frame of the person.
        Each turn moves the whole limb behind the joint."""
        turns = {self.index[q]: _turn(*a) for q, a in pose.items()}
        done = {}

        def matrix(i):
            if i not in done:
                m = turns.get(i, np.eye(3))
                t = self.joints[i] - self.joints[i] @ m
                if self.parent[i] >= 0:
                    pm, pt = matrix(self.parent[i])
                    m, t = m @ pm, t @ pm + pt
                done[i] = m, t
            return done[i]
        v, n = np.zeros_like(self.v), np.zeros_like(self.v)
        for i in range(len(self.joints)):
            w = (self.weights * (self.bones == i)).sum(1)
            if w.any():
                m, t = matrix(i)
                v += w[:, None] * (self.v @ m + t)
                n += w[:, None] * (self.normal @ m)
        n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
        return v, n, {bone: self.joints[i] @ matrix(i)[0] + matrix(i)[1] for bone, i in self.index.items()}


PEDS = {name: Ped(name) for name in ('wmosci', 'wmymech', 'cwmyfr', 'cwfofr', 'wfost', 'swmori', 'omost', 'sofori', 'bfori')}


def skin_texture(ped, pale=True, cloth=None):
    """The texture of a person as wax: paler and washed out. cloth: a colour for everything except the head and the hands."""
    name = 'wx_%s%s' % (ped.model, '' if pale else '_w')
    image = txd.decode(txd.find(ped.model, ped.texture)).convert('RGB')
    a = np.asarray(image).astype(float)
    if cloth:
        mask = Image.new('L', image.size)
        d = ImageDraw.Draw(mask)
        bare = ped.faces_of((4,) + HEAD_BONES) | ped.faces_of(HAND_BONES)
        for wanted, value in ((~bare, 255), (bare, 0)):
            for face in ped.t[wanted]:
                d.polygon([tuple(q) for q in (ped.uv[face] % 1.0001) * image.size], fill=value)
        light = (a @ (0.3, 0.55, 0.15))[..., None]
        dyed = np.array(cloth) * (0.45 + light / 150)
        a = np.where(np.asarray(mask)[..., None] > 0, dyed, a)
    if pale:
        light = (a @ (0.3, 0.55, 0.15))[..., None]
        a = (a * 0.68 + light * 0.32) * 0.82 + np.array((240, 222, 200)) * 0.18
    p.texture(name, Image.fromarray(a.clip(0, 255).astype(np.uint8)), plain=True)
    return name


def shine(normal, level, warm=False):
    """Colours of the points of a figure: light from above and from the front left, with the gloss of wax on what faces it."""
    towards = np.array((-0.45, 0.25, 0.86))
    towards /= np.linalg.norm(towards)
    facing = np.clip(normal @ towards, 0, 1)
    value = level[0] * (0.62 + 0.38 * facing) + (0 if warm else 85) * facing ** 8
    tint = np.array((1.04, 0.98, 0.88)) if warm else np.array((1.0, 0.99, 0.96))
    day = np.clip(value[:, None] * tint, 0, 255)
    night = day * level[1] / level[0]
    four = lambda c: np.c_[c, np.full(len(c), 255)].astype(np.uint8)
    return four(day), four(night)


wax_parts = []


def flesh(ped, v, normal, faces, texture, level, warm=False, rough=0.0):
    """Some faces of a person, already in the frame of the building. rough: metres by which we may miss the surface, to save
    triangles on a small piece."""
    day, night = shine(normal, level, warm)
    part = dff.Part(v, ped.t, np.zeros(len(ped.t), int), [dff.material(texture)], ped.uv, normal, day, night).keep(np.flatnonzero(faces))
    if rough:
        few = simple.simpler(part, rough)
        part = dff.Part(part.v, few[:, :3], few[:, 3], part.materials, part.uv, part.normal, part.day, part.night)
        part = part.keep(np.arange(len(part.t)))
    wax_parts.append(part)


def figure(name, at, yaw, pose, texture, level=LIT, warm=False, seat=None, skip=(), rough=0.0):
    """A whole person in a pose. at: (x, y) of the middle of the body. yaw: degrees, 0 looks to +x. seat: the height of the seat over the
    floor, or None for a person who stands. Returns the joints in the frame of the building."""
    ped = PEDS[name]
    v, normal, joints = ped.posed(pose)
    turn = _turn(0, 0, yaw)
    hips = (joints[41] + joints[51]) / 2
    low = v[:, 2].min()
    offset = np.array((at[0], at[1], F - low)) - np.array((hips[0], hips[1], 0)) @ turn
    if seat is not None:
        offset[2] = F + seat + 0.09 - hips[2]
    v, normal = v @ turn + offset, normal @ turn
    faces = np.ones(len(ped.t), bool)
    for bones in skip:
        faces &= ~ped.faces_of(bones)
    flesh(ped, v, normal, faces, texture, level, warm, rough=0.0 if warm else max(rough, 0.012))
    out = {bone: q @ turn + offset for bone, q in joints.items()}
    out['top'] = v[ped.main == ped.index[5]][:, 2].max()
    return out


def head(name, at, yaw, texture, level=WORK, tilt=0):
    """A head alone, with the cut of its neck at the point `at`."""
    ped = PEDS[name]
    v, normal, _ = ped.posed({5: (tilt, 0, 0)})
    faces = ped.faces_of((4,) + HEAD_BONES)
    mine = v[np.unique(ped.t[faces])]
    middle = (mine.min(0) + mine.max(0)) / 2
    turn = _turn(0, 0, yaw)
    flesh(ped, (v - (middle[0], middle[1], mine[:, 2].min())) @ turn + at, normal @ turn, faces, texture, level, rough=0.022)


def hand(name, bones, at, yaw, texture, roll=0):
    """A hand alone that lies flat, with its wrist at `at` and its fingers to `yaw`."""
    ped = PEDS[name]
    v, normal, joints = ped.posed({})
    faces = ped.faces_of(bones)
    wrist = joints[bones[0]]
    lay = _turn(roll, -90, 0) @ _turn(0, 0, yaw)
    w = (v - wrist) @ lay
    w[:, 2] -= w[np.unique(ped.t[faces]), 2].min()
    flesh(ped, w + at, normal @ lay, faces, texture, WORK, rough=0.007)
    # The wrist is closed with wax. Without it people look into the hand and see nothing.
    part = wax_parts[-1]
    at_point = [tuple(np.round(q, 4)) for q in part.v]
    edges = {(at_point[t[i]], at_point[t[(i + 1) % 3]]) for t in part.t for i in range(3)}
    cut = [(a, b) for a, b in edges if (b, a) not in edges and a != b]
    middle = np.mean([a for a, _ in cut], axis=0)
    outward = middle - part.v.mean(0)
    for a, b in cut:
        paint(things, [b, a, middle], outward, 'wax', WORK)


# ------------------------------------------------------------------------------------------------------------- the mesh
shell, things, glass, outside = flat.Model(p), flat.Model(p), flat.Model(p), flat.Model(p)


def paint(m, points, normal, colour, light, solid=False):
    k = NAMES.index(colour)
    at = ((k % 8) + 0.5) / 8, ((k // 8) + 0.5) / 8
    m.face(points, normal, 'wx_palette', lambda q: np.tile(at, (len(q), 1)), light, solid)


def block(m, low, high, colour, light, solid=False, skip=''):
    """A box in one colour. skip: faces to leave out, of 'xXyYzZ' for the low and high end of each axis."""
    for axis in range(3):
        a, b = [i for i in range(3) if i != axis]
        for value, side, code in ((low[axis], -1, 'xyz'[axis]), (high[axis], 1, 'XYZ'[axis])):
            if code in skip or code == 'z' and value < F + 1.1:
                continue
            q = np.full((4, 3), value, float)
            q[:, a] = [low[a], high[a], high[a], low[a]]
            q[:, b] = [low[b], low[b], high[b], high[b]]
            n = np.zeros(3)
            n[axis] = side
            paint(m, q, n, colour, light, solid)


def rod(m, a, b, radius, colour, light, sides=4, caps=True):
    """A round or square bar from a to b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    along = (b - a) / np.linalg.norm(b - a)
    u = np.cross(along, (0, 0, 1) if abs(along[2]) < 0.9 else (1, 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(along, u)
    ring = [radius * (u * math.cos(t) + v * math.sin(t)) for t in (np.arange(sides) + 0.5) * 2 * math.pi / sides]
    for k in range(sides):
        s, t = ring[k], ring[(k + 1) % sides]
        paint(m, [a + s, a + t, b + t, b + s], s + t, colour, light)
    if caps and radius > 0.015:
        paint(m, [a + s for s in ring], -along, colour, light)
        paint(m, [b + s for s in ring], along, colour, light)


def lathe(m, centre, profile, colour, light, sides=6, squash=(1, 1)):
    """A round thing from rings. profile: (radius, height over `centre`) from the bottom to the top."""
    c = np.asarray(centre, float)
    around = [np.array((squash[0] * math.cos(t), squash[1] * math.sin(t), 0)) for t in np.arange(sides) * 2 * math.pi / sides]
    for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
        for k in range(sides):
            a, b = around[k], around[(k + 1) % sides]
            q = [c + a * r0 + (0, 0, z0), c + b * r0 + (0, 0, z0), c + b * r1 + (0, 0, z1), c + a * r1 + (0, 0, z1)]
            if r0 < 1e-4:
                q = q[1:]
            elif r1 < 1e-4:
                q = q[:3]
            out = (a + b) / 2 * (z1 - z0) + (0, 0, r0 - r1)
            paint(m, q, out, colour, light)


def disc(m, centre, radius, colour, light, sides=8, up=1):
    c = np.asarray(centre, float)
    paint(m, [c + (radius * math.cos(t), radius * math.sin(t), 0) for t in np.arange(sides) * 2 * math.pi / sides], (0, 0, up), colour, light)


def box_solid(m, low, high):
    """Collision without faces: what people walk into."""
    (x0, y0, z0), (x1, y1, z1) = low, high
    for q in ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)],
              [(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)],
              [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]):
        m.collide(q, both=True)


def picture(m, centre, normal, wide, high, texture, rect=(0, 0, 1, 1), light=DIM, turned=0):
    """A flat picture that faces `normal` (level), with the part `rect` of the texture, never mirrored. turned: degrees, for a note that
    hangs a little askew."""
    n = np.asarray(normal, float)
    right = np.cross(-n, (0, 0, 1.0))
    up = np.array((0, 0, 1.0))
    a = math.radians(turned)
    right, up = right * math.cos(a) + up * math.sin(a), up * math.cos(a) - right * math.sin(a)
    c = np.asarray(centre, float)
    half_r, half_u = right * wide / 2, up * high / 2
    q = [c - half_r - half_u, c + half_r - half_u, c + half_r + half_u, c - half_r + half_u]
    u0, v0, u1, v1 = rect
    table = {tuple(np.round(v, 4)): t for v, t in zip(q, [(u0, v1), (u1, v1), (u1, v0), (u0, v0)])}
    m.face(q, n, texture, lambda pts: np.array([table[tuple(np.round(v, 4))] for v in pts]), light)


def notice(m, centre, normal, wide, high, name, light=DIM, turned=0):
    x0, y0, x1, y1 = CARDS[name]
    picture(m, centre, normal, wide, high, 'wx_cards', ((x0 + 1) / 1024, (y0 + 1) / 1024, (x1 - 1) / 1024, (y1 - 1) / 1024), light, turned)


def surface(m, axis, at, a0, a1, z0, z1, facing, texture, light, repeat=1.0, holes=(), solid=True):
    """An upright wall in pieces of at most 2.2 m, so that its light has points to work with."""
    cuts = list(np.linspace(a0, a1, max(int(math.ceil((a1 - a0) / 2.2)), 1) + 1))
    for s0, s1 in zip(cuts, cuts[1:]):
        m.wall(axis, at, (s0, s1), z1, facing, texture, holes, uv=repeat, base=z0, solid=solid, light=light)


def level(m, x0, x1, y0, y1, z, up, texture, light, repeat=0.5):
    for a, b in zip(np.linspace(x0, x1, 4), np.linspace(x0, x1, 4)[1:]):
        for c, e in zip(np.linspace(y0, y1, 3), np.linspace(y0, y1, 3)[1:]):
            m.rect(2, z, (a, c), (b, e), up, texture, repeat, light, up > 0)


# ---------------------------------------------------------------------------------------------------- floors, walls, ceilings
level(shell, XG, BAYS[0], Y0, Y1, F, 1, 'wx_boards', DIM, 0.7)
level(shell, BAYS[0], XW, CY0, CY1, F, 1, 'wx_boards', DIM, 0.7)
for x0, x1 in zip(BAYS, BAYS[1:]):
    for y0, y1 in ((Y0, CY0), (CY1, Y1)):
        level(shell, x0, x1, y0, y1, F, 1, 'wx_boards', (150, 130), 0.7)
level(shell, XW, XE, Y0, Y1, F, 1, 'wx_concrete', WORK, 0.45)
level(shell, XG, XW, Y0, Y1, HC, -1, 'wx_ceil', (64, 52))
level(shell, XW, XE, Y0, Y1, HC, -1, 'wx_ceil', (130, 108))
door_hole = [(DOOR_Y - 0.445, DOOR_Y + 0.445, F, F + 2.07)]

# The lobby
surface(shell, 1, Y0, XG, BAYS[1], F, HC, 1, 'wx_dark', (112, 94), 0.9)
surface(shell, 1, Y1, XG, BAYS[0], F, HC, -1, 'wx_dark', (112, 94), 0.9)
# The five scenes, each with its own back: the barber, the moon and the kitchen on the north side, the cowboy and the queen south.
surface(shell, 1, Y1, BAYS[0], BAYS[1], F, HC, -1, 'wx_stripe', LIT, 0.9)
surface(shell, 1, Y1, BAYS[1], BAYS[2], F, HC, -1, 'wx_dark', (70, 60), 0.9)
surface(shell, 1, Y1, BAYS[2], XW, F, HC, -1, 'wx_kitchen', (150, 128), 1.6)
surface(shell, 1, Y0, BAYS[1], BAYS[2], F, HC, 1, 'wx_dark', (100, 84), 0.9)
surface(shell, 1, Y0, BAYS[2], XW, F, HC, 1, 'wx_velvet', (150, 128), 0.8)
picture(shell, ((BAYS[1] + BAYS[2]) / 2, Y1 - 0.01, F + 1.25), (0, -1, 0), 1.96, 2.45, 'wx_views', (0.002, 0.002, 0.498, 0.998), (170, 150))
picture(shell, ((BAYS[1] + BAYS[2]) / 2, Y0 + 0.01, F + 1.25), (0, 1, 0), 1.96, 2.45, 'wx_views', (0.502, 0.002, 0.998, 0.998), (170, 150))
# The walls between the scenes, with a dark post at the corridor.
for x in BAYS[1:3]:
    for y0, y1 in ((Y0, CY0), (CY1, Y1)):
        for face, side in ((x - 0.04, -1), (x + 0.04, 1)):
            surface(shell, 0, face, y0, y1, F, HC, side, 'wx_dark', (130, 110), 0.9)
    for y in (CY0, CY1):
        block(shell, (x - 0.05, y - 0.02, F), (x + 0.05, y + 0.02, HC), 'dark', DIM)
surface(shell, 0, BAYS[0] + 0.04, CY1, Y1, F, HC, 1, 'wx_dark', (130, 110), 0.9)
surface(shell, 0, BAYS[0] - 0.04, CY1, Y1, F, HC, -1, 'wx_dark', (112, 94), 0.9)
block(shell, (BAYS[0] - 0.05, CY1 - 0.02, F), (BAYS[0] + 0.05, CY1 + 0.02, HC), 'dark', DIM)
# A rail with a red valance over the front of each scene.
for y, side in ((CY0, 1), (CY1, -1)):
    for x0, x1 in zip(BAYS, BAYS[1:]):
        if y == CY0 and x0 == BAYS[0]:
            continue
        picture(shell, ((x0 + x1) / 2, y, HC - 0.2), (0, side, 0), x1 - x0, 0.4, 'wx_velvet', (0, 0, 2, 0.5), (120, 100))

# The wall to the workshop and the workshop
surface(shell, 0, XW, Y0, Y1, F, HC, -1, 'wx_dark', (112, 94), 0.9, door_hole)
surface(shell, 0, XWB, Y0, Y1, F, HC, 1, 'wx_plaster', WORK, 0.6, door_hole)
shell.reveal(0, (DOOR_Y - 0.445, DOOR_Y + 0.445, F, F + 2.07), XW, XWB, 'wx_boards', floor='wx_boards')
surface(shell, 1, Y0, XWB, XE, F, HC, 1, 'wx_plaster', WORK, 0.6)
surface(shell, 1, Y1, XWB, 9.3, F, HC, -1, 'wx_plaster', WORK, 0.6)
surface(shell, 1, Y1, 9.3, XE, F, HC, -1, 'wx_kitchen', (180, 148), 1.6)
surface(shell, 0, XE, Y0, 53.3, F, HC, -1, 'wx_plaster', WORK, 0.6)
surface(shell, 0, XE, 53.3, Y1, F, HC, -1, 'wx_kitchen', (180, 148), 1.6)

# The units beside ours are empty shells. From there, the outer side of our walls must be a wall as well.
for y, side in ((Y0 - 0.01, -1), (Y1 + 0.01, 1)):
    surface(shell, 1, y, XG, XE, F, HC, side, 'wx_plaster', DIM, 0.6, solid=False)
surface(shell, 0, XE + 0.01, Y0, Y1, F, HC, 1, 'wx_plaster', DIM, 0.6, solid=False)

# ---------------------------------------------------------------------------------------------------- the front to the street


def frame(low, high):
    block(things, (XG - 0.035, low[0], low[1]), (XG + 0.035, high[0], high[1]), 'alu', DAY, solid=True)


def pane(y0, y1, z0, z1):
    for side in (1, -1):
        glass.rect(0, XG, (y0, z0), (y1, z1), side, GLASS, light=(200, 120), fit=True)
    glass.collide([(XG, y0, z0), (XG, y1, z0), (XG, y1, z1), (XG, y0, z1)], both=True)


GL, GR, HEAD = DOOR_Y - 0.445, DOOR_Y + 0.445, F + 2.45
for y0, y1 in ((Y0, Y0 + 0.07), (GL - 0.07, GL), (GR, GR + 0.07), (Y1 - 0.07, Y1)):
    frame((y0, F), (y1, HEAD))
for y0, y1 in ((Y0 + 0.07, GL - 0.07), (GR + 0.07, Y1 - 0.07)):
    frame((y0, F), (y1, F + 0.34))
    mid = (y0 + y1) / 2
    frame((mid - 0.025, F + 0.34), (mid + 0.025, HEAD))
    pane(y0, mid - 0.025, F + 0.34, HEAD)
    pane(mid + 0.025, y1, F + 0.34, HEAD)
frame((GL, F + 2.07), (GR, F + 2.15))
pane(GL, GR, F + 2.15, HEAD)
block(things, (XG - 0.035, Y0, HEAD), (XG + 0.035, Y1, TOP), 'dark', DAY, solid=True)
picture(things, (XG - 0.037, DOOR_Y, (HEAD + TOP) / 2), (-1, 0, 0), 3.9, 0.95, 'wx_sign', light=DAY)
# A card in the door glass and the prices beside it.
for side in (-1, 1):
    notice(things, (XG + 0.006 * side, DOOR_Y, F + 2.26), (side, 0, 0), 0.4, 0.2, 'closed', DAY)
    notice(things, (XG + 0.006 * side, GR + 0.6, F + 1.35), (side, 0, 0), 0.36, 0.54, 'price', DAY)

# The name on the red band of the building.
BAND = -2.93
block(outside, (BAND - 0.05, DOOR_Y - 2.65, -3.62), (BAND, DOOR_Y + 2.65, -2.22), 'dark', DAY, skip='X')
picture(outside, (BAND - 0.056, DOOR_Y, -2.92), (-1, 0, 0), 5.2, 1.3, 'wx_sign', light=(235, 225))

# ---------------------------------------------------------------------------------------------------- the lobby


def shade(x, y, z, radius, colour, light):
    """A lamp shade with its rim at z, and the light that one sees from below."""
    lathe(things, (x, y, z), [(radius, 0), (radius * 0.35, radius * 0.75), (0, radius * 0.8)], colour, light)
    disc(things, (x, y, z + 0.004), radius * 1.02, 'bulb', (255, 255), up=-1)


# The ticket desk, with its front to the corridor. The owner stands behind it.
DX0, DX1, DY = 1.55, 3.15, 50.55
block(things, (DX0, DY, F), (DX1, DY + 0.45, F + 1.0), 'wine', (130, 110), solid=True, skip='Z')
block(things, (DX0 - 0.05, DY - 0.05, F + 1.0), (DX1 + 0.05, DY + 0.5, F + 1.05), 'dark', (160, 138), solid=True)
for x in (DX0 + 0.1, DX1 - 0.14):
    block(things, (x, DY + 0.45, F + 0.1), (x + 0.04, DY + 0.462, F + 0.92), 'gold', DIM)
notice(things, ((DX0 + DX1) / 2, DY + 0.465, F + 0.6), (0, 1, 0), 0.72, 0.18, 'please', (150, 130))
block(things, (1.75, DY + 0.05, F + 1.05), (2.05, DY + 0.3, F + 1.17), 'green', DIM)                      # the cash box
block(things, (1.77, DY + 0.07, F + 1.17), (2.03, DY + 0.28, F + 1.19), 'steel', (150, 130))
lathe(things, (2.75, DY + 0.25, F + 1.05), [(0.055, 0), (0.05, 0.03), (0.012, 0.055), (0, 0.06)], 'brass', (170, 150))    # the bell
block(things, (2.25, DY + 0.08, F + 1.05), (2.55, DY + 0.38, F + 1.065), 'leather', (150, 130))           # the guest book
block(things, (2.265, DY + 0.095, F + 1.065), (2.535, DY + 0.365, F + 1.072), 'cream', (150, 130))
# A lamp with a green shade lights the desk.
rod(things, (3.0, DY + 0.12, F + 1.05), (3.0, DY + 0.12, F + 1.36), 0.012, 'brass', DIM)
shade(3.0, DY + 0.12, F + 1.32, 0.12, 'green', (230, 220))
notice(things, (2.35, Y0 + 0.012, F + 1.65), (0, 1, 0), 0.5, 0.75, 'price', (150, 130))
# A bench for tired visitors, and a rubber plant that nobody waters.
block(things, (-0.45, Y1 - 0.48, F + 0.40), (1.15, Y1 - 0.08, F + 0.47), 'wine', (130, 110), solid=True)
for x in (-0.38, 1.02):
    block(things, (x, Y1 - 0.42, F), (x + 0.06, Y1 - 0.14, F + 0.40), 'dark', DIM)
lathe(things, (-0.38, Y0 + 0.34, F), [(0.14, 0), (0.2, 0.36), (0.21, 0.38), (0.17, 0.38), (0, 0.36)], 'leather', (140, 120))
box_solid(things, (-0.6, Y0 + 0.12, F), (-0.16, Y0 + 0.56, F + 0.9))
for k in range(9):
    a = k * 2.4
    z = F + 0.5 + 0.09 * k
    tip = np.array((-0.38 + 0.22 * math.cos(a), Y0 + 0.34 + 0.22 * math.sin(a), z + 0.06))
    side = np.array((-math.sin(a), math.cos(a), 0)) * 0.075
    stem = np.array((-0.38, Y0 + 0.34, z - 0.04))
    mid = (stem + tip) / 2 + (0, 0, 0.03)
    for n_ in (1, -1):
        paint(things, [stem, mid + side, tip, mid - side], (0, 0, n_), 'green', (120, 100))
rod(things, (-0.38, Y0 + 0.34, F + 0.34), (-0.38, Y0 + 0.34, F + 1.25), 0.012, 'brown', DIM)
# The notice on the door of the workshop.
notice(things, (XW - 0.012, GR + 0.3, F + 1.55), (-1, 0, 0), 0.36, 0.18, 'private', (130, 110))

# Posts and red ropes before the scenes.
for y in (CY0 + 0.07, CY1 - 0.07):
    for i, (x0, x1) in enumerate(zip(BAYS, BAYS[1:])):
        if y < DOOR_Y and i == 0:
            continue
        ends = (x0 + 0.14, x1 - 0.14)
        for x in ends:
            lathe(things, (x, y, F), [(0.11, 0), (0.09, 0.03), (0.022, 0.05), (0.022, 0.93), (0.045, 0.96), (0, 1.0)], 'brass', (150, 128), 6)
        xs = np.linspace(*ends, 4)
        points = [(x, y, F + 0.93 - 0.12 * (1 - (2 * k / 3 - 1) ** 2)) for k, x in enumerate(xs)]
        for a, b in zip(points, points[1:]):
            rod(things, a, b, 0.022, 'red', (150, 128), caps=False)
        box_solid(things, (x0 + 0.04, y - 0.04, F), (x1 - 0.04, y + 0.04, F + 0.95))

# The card of each scene, on a slant at the rope.


def stand_card(name, x, side):
    """A card on a low stand beside its scene. side: 1 for a scene north of the corridor, -1 south."""
    y = DOOR_Y + side * 0.74
    q = [(x - 0.22, y - side * 0.02, F + 0.86), (x + 0.22, y - side * 0.02, F + 0.86),
         (x + 0.22, y + side * 0.09, F + 1.03), (x - 0.22, y + side * 0.09, F + 1.03)]
    x0, y0, x1, y1 = CARDS[name]
    us = [(x0, y1), (x1, y1), (x1, y0), (x0, y0)] if side > 0 else [(x1, y1), (x0, y1), (x0, y0), (x1, y0)]
    uv = {tuple(np.round(v, 4)): t for v, t in zip(q, us)}
    things.face(q, (0, -side, 1), 'wx_cards', lambda pts, uv=uv: np.array([uv[tuple(np.round(v, 4))] for v in pts]) / 1024, (205, 185))
    rod(things, (x, y + side * 0.03, F), (x, y + side * 0.03, F + 0.92), 0.012, 'brass', DIM)


middles = [(a + b) / 2 for a, b in zip(BAYS, BAYS[1:])]
stand_card('barber', middles[0] - 0.62, 1)
stand_card('moon', middles[1] - 0.62, 1)
stand_card('odette', middles[2] + 0.55, 1)
stand_card('cowboy', middles[1] + 0.62, -1)
stand_card('queen', middles[2] + 0.55, -1)

# A shaded lamp over each scene.
for x, y in [(m, 54.3) for m in middles] + [(m, 50.7) for m in middles[1:]]:
    rod(things, (x, y, HC - 0.28), (x, y, HC), 0.008, 'black', DIM)
    shade(x, y, HC - 0.4, 0.17, 'green', (170, 150))

# ---------------------------------------------------------------------------------------------------- scene one: the barber
whites = skin_texture(PEDS['wmosci'])
towel = skin_texture(PEDS['swmori'])
CHAIR = (2.55, 54.45)
# The chair, with its front to the corridor.
lathe(things, (*CHAIR, F), [(0.3, 0), (0.26, 0.05), (0.07, 0.08), (0.07, 0.36), (0.16, 0.38)], 'steel', (170, 150))
block(things, (CHAIR[0] - 0.29, CHAIR[1] - 0.26, F + 0.38), (CHAIR[0] + 0.29, CHAIR[1] + 0.3, F + 0.52), 'leather', (175, 150))
block(things, (CHAIR[0] - 0.27, CHAIR[1] + 0.3, F + 0.5), (CHAIR[0] + 0.27, CHAIR[1] + 0.42, F + 1.12), 'leather', (175, 150))
for x in (CHAIR[0] - 0.34, CHAIR[0] + 0.27):
    block(things, (x, CHAIR[1] - 0.2, F + 0.68), (x + 0.07, CHAIR[1] + 0.34, F + 0.73), 'brown', (175, 150))
    rod(things, (x + 0.035, CHAIR[1] - 0.16, F + 0.5), (x + 0.035, CHAIR[1] - 0.16, F + 0.69), 0.02, 'steel', DIM)
box_solid(things, (CHAIR[0] - 0.34, CHAIR[1] - 0.3, F), (CHAIR[0] + 0.34, CHAIR[1] + 0.42, F + 1.1))
# The customer is a head on a white sheet.
lathe(things, (CHAIR[0], CHAIR[1] + 0.05, F + 0.5), [(0.36, 0), (0.29, 0.28), (0.24, 0.55), (0.1, 0.68), (0.06, 0.7)], 'white', (195, 170), 8, (1, 0.82))
head('swmori', (CHAIR[0], CHAIR[1] + 0.07, F + 1.17), -90, towel, LIT, tilt=4)
lathe(things, (CHAIR[0], CHAIR[1] + 0.09, F + 1.15), [(0.058, 0), (0.052, 0.11)], 'skin', (185, 165), 8)        # the neck
j = figure('wmosci', (3.12, 54.62), -122, {22: (16, -48, 0), 23: (0, -62, 0), 32: (-14, -20, 0), 33: (0, -50, 0), 5: (0, 14, 0)}, whites)
# The razor: the black handle comes down out of the fingers, and the open blade lies along the cheek.
q = j[25]
heel = q + (-0.035, -0.02, -0.075)
tip = heel + (-0.055, 0.035, 0.012)
rod(things, q, heel, 0.009, 'black', (200, 180), caps=False)
for side in (1, -1):
    face = [heel, tip, tip + (0, 0, 0.026), heel + (0, 0, 0.026)]
    paint(things, face, np.cross(tip - heel, (0, 0, 1)) * side, 'alu', (215, 190))
# A shelf with the bottles of the trade, on the back wall.
block(things, (1.45, Y1 - 0.2, F + 1.18), (2.15, Y1, F + 1.22), 'brown', (170, 150))
for k, colour in enumerate(('blue', 'red', 'green', 'cream', 'blue')):
    x = 1.53 + 0.135 * k
    lathe(things, (x, Y1 - 0.11, F + 1.22), [(0.04, 0), (0.04, 0.12), (0.014, 0.16), (0.014, 0.2), (0, 0.205)], colour, (185, 165), 8)
rod(things, (1.47, Y1 - 0.02, F + 1.75), (1.47, Y1 - 0.02, F + 1.05), 0.03, 'leather', (150, 130))        # the strop

# ---------------------------------------------------------------------------------------------------- scene two: the moon
suit = skin_texture(PEDS['wmymech'], cloth=(178, 180, 184))
MX = middles[1]
# Grey ground with a boulder for a seat.
for x, y, r, h in ((MX - 0.62, 54.0, 0.2, 0.09), (MX + 0.66, 53.95, 0.26, 0.12), (MX + 0.45, 55.1, 0.34, 0.2), (MX - 0.6, 55.2, 0.26, 0.3)):
    lathe(things, (x, y, F), [(r, 0), (r * 0.8, h * 0.7), (r * 0.35, h), (0, h * 1.02)], 'rock', (150, 134), 7)
level_y = (CY1 + 0.16, Y1 - 0.02)
paint(things, [(BAYS[1] + 0.05, level_y[0], F + 0.012), (BAYS[2] - 0.05, level_y[0], F + 0.012), (BAYS[2] - 0.05, level_y[1], F + 0.012),
               (BAYS[1] + 0.05, level_y[1], F + 0.012)], (0, 0, 1), 'grey', (170, 150))
lathe(things, (MX, 54.62, F), [(0.42, 0), (0.38, 0.22), (0.28, 0.40), (0, 0.44)], 'rock', (175, 155), 7, (1, 0.8))
box_solid(things, (MX - 0.42, 54.3, F), (MX + 0.42, 54.95, F + 0.45))
j = figure('wmymech', (MX, 54.5), -90, {41: (0, -84, 4), 51: (0, -84, -4), 42: (0, 84, 0), 52: (0, 84, 0), 2: (0, 10, 0), 5: (0, 22, 0),
                                         22: (14, -26, 0), 23: (0, -52, 14), 32: (-14, -26, 0), 33: (0, -52, -14)}, suit, seat=0.44)
lap = (j[24] + j[34]) / 2
helmet = np.array((MX, lap[1] - 0.05, lap[2] - 0.14))
lathe(things, helmet, [(0.07, 0), (0.15, 0.06), (0.17, 0.15), (0.14, 0.25), (0.08, 0.30), (0, 0.32)], 'white', (205, 185), 8)
lathe(things, helmet + (0, -0.06, 0.07), [(0.06, 0), (0.125, 0.07), (0.1, 0.14), (0, 0.17)], 'gold', (225, 200), 8, (1, 1.05))
block(things, j[3] + (-0.16, 0.1, -0.22), j[3] + (0.16, 0.3, 0.2), 'alu', (170, 150))                     # the pack on the back
lathe(things, j[4] + (0, -0.01, -0.07), [(0.14, 0), (0.12, 0.045)], 'alu', (200, 180), 8, (1, 0.85))
chest = j[3] + (0, -0.17, -0.06)
block(things, chest + (-0.11, -0.04, -0.07), chest + (0.11, 0.03, 0.06), 'alu', (200, 180))
for k, colour in enumerate(('red', 'gold', 'blue')):
    block(things, chest + (-0.085 + 0.065 * k, -0.048, -0.01), chest + (-0.045 + 0.065 * k, -0.04, 0.03), colour, (220, 200))

# ---------------------------------------------------------------------------------------------------- scene three: the last hand
cowboy = skin_texture(PEDS['cwmyfr'])
CX = middles[1]
TABLE = (CX - 0.12, 50.55)
lathe(things, (*TABLE, F), [(0.22, 0), (0.05, 0.04), (0.05, 0.71), (0.36, 0.72), (0.36, 0.75)], 'brown', (170, 150), 10)
disc(things, (*TABLE, F + 0.752), 0.36, 'felt', (170, 150), 10)
box_solid(things, (TABLE[0] - 0.06, TABLE[1] - 0.06, F), (TABLE[0] + 0.06, TABLE[1] + 0.06, F + 0.7))
box_solid(things, (TABLE[0] - 0.3, TABLE[1] - 0.3, F + 0.7), (TABLE[0] + 0.3, TABLE[1] + 0.3, F + 0.76))


def chair(m, at, yaw, light):
    """A plain wooden chair, seat 45 cm high. yaw: where the person on it looks."""
    turn = _turn(0, 0, yaw)
    spot = lambda x, y, z: np.array((x, y, 0)) @ turn + (at[0], at[1], F + z)
    for x, y, top in ((-0.19, -0.19, 0.92), (-0.19, 0.19, 0.92), (0.19, -0.19, 0.44), (0.19, 0.19, 0.44)):
        rod(m, spot(x, y, 0), spot(x, y, top), 0.022, 'brown', light)
    seat = [spot(-0.22, -0.22, 0.45), spot(0.22, -0.22, 0.45), spot(0.22, 0.22, 0.45), spot(-0.22, 0.22, 0.45)]
    paint(m, seat, (0, 0, 1), 'ply', light)
    for a, b in zip(seat, seat[1:] + seat[:1]):
        out = (a + b) / 2 - spot(0, 0, 0.45)
        paint(m, [a, b, b - (0, 0, 0.045), a - (0, 0, 0.045)], out, 'brown', light)
    for z in (0.68, 0.86):
        rod(m, spot(-0.19, -0.2, z), spot(-0.19, 0.2, z), 0.03, 'ply', light)
    box_solid(m, spot(0, 0, 0) - (0.24, 0.24, 0), spot(0, 0, 0) + (0.24, 0.24, 0.9))


chair(things, (TABLE[0] + 0.62, TABLE[1]), 180, (160, 140))
j = figure('cwmyfr', (TABLE[0] + 0.60, TABLE[1]), 180, {41: (0, -90, 6), 51: (0, -90, -6), 42: (0, 90, 0), 52: (0, 90, 0), 2: (0, 14, 0),
                                                         5: (0, 24, 0), 22: (17, -30, 0), 23: (0, -55, 0), 32: (-17, -30, 0), 33: (0, -55, 0)},
           cowboy, seat=0.45)
for k in range(5):                                                                                       # the hand that he lost
    a = math.radians(-28 + 14 * k)
    c = np.array((TABLE[0] + 0.16 - 0.03 * math.cos(a), TABLE[1] + 0.12 * math.sin(a) * 2, F + 0.757 + 0.001 * k))
    r, u = np.array((math.sin(a), math.cos(a), 0)) * 0.032, np.array((math.cos(a), -math.sin(a), 0)) * 0.048
    paint(things, [c - r - u, c + r - u, c + r + u, c - r + u], (0, 0, 1), 'white', (185, 165))
    paint(things, [c + (0, -0.01, 0.001), c + (0.012, 0, 0.001), c + (0, 0.01, 0.001), c + (-0.012, 0, 0.001)], (0, 0, 1), 'red' if k % 2 else 'black', (185, 165))
for k in range(4):                                                                                       # what the winner left of the deck
    block(things, (TABLE[0] - 0.22 + 0.004 * k, TABLE[1] + 0.05, F + 0.753 + 0.006 * k), (TABLE[0] - 0.15 + 0.004 * k, TABLE[1] + 0.15, F + 0.759 + 0.006 * k),
          'cream', (175, 155))
lathe(things, (TABLE[0] - 0.12, TABLE[1] - 0.18, F + 0.752), [(0.035, 0), (0.035, 0.09), (0.03, 0.09)], 'steel', (200, 180), 8)

# ---------------------------------------------------------------------------------------------------- scene four: the queen
royal = skin_texture(PEDS['cwfofr'], cloth=(112, 24, 70))
QX = middles[2]
block(things, (QX - 0.75, Y0 + 0.02, F), (QX + 0.3, Y0 + 1.15, F + 0.14), 'wine', (170, 150), solid=True, skip='Z')
paint(things, [(QX - 0.75, Y0 + 0.02, F + 0.14), (QX + 0.3, Y0 + 0.02, F + 0.14), (QX + 0.3, Y0 + 1.15, F + 0.14), (QX - 0.75, Y0 + 1.15, F + 0.14)],
      (0, 0, 1), 'red', (180, 160))
F_, F = F, F + 0.14                                                                                      # she stands on the step
j = figure('cwfofr', (QX - 0.25, 50.1), 90, {22: (19, -16, 0), 23: (0, -44, 34), 32: (-19, -16, 0), 33: (0, -44, -34), 5: (0, -9, 0)}, royal)
F = F_
top = np.array((j[5][0], j[5][1] + 0.01, j['top'] - 0.035))
lathe(things, top, [(0.085, 0), (0.09, 0.045)], 'gold', (225, 200), 8)
for k in range(8):
    a = k * math.pi / 4
    foot = top + (0.09 * math.cos(a), 0.09 * math.sin(a), 0.045)
    side = np.array((-math.sin(a), math.cos(a), 0)) * 0.03
    for n_ in (1, -1):
        paint(things, [foot - side, foot + side, foot + (0, 0, 0.065)], (math.cos(a) * n_, math.sin(a) * n_, 0), 'gold', (235, 210))
collar = j[4] + (0, 0.02, -0.11)
lathe(things, collar, [(0.21, -0.07), (0.17, 0.03), (0.08, 0.09)], 'fur', (200, 180), 8, (1, 0.72))
for k in range(5):
    a = math.radians(30 + 30 * k)
    q = collar + (0.192 * math.cos(a), 0.192 * 0.72 * math.sin(a), -0.025)
    block(things, q - (0.012, 0.012, 0.012), q + (0.012, 0.012, 0.016), 'black', DIM)
# The trunk of somebody who had to leave.
TX = QX + 0.62
block(things, (TX - 0.3, 49.62, F), (TX + 0.3, 50.02, F + 0.42), 'leather', (165, 145), solid=True)
for x in (TX - 0.18, TX + 0.14):
    block(things, (x, 49.61, F), (x + 0.04, 50.03, F + 0.43), 'dark', (150, 130))
for x, z, colour in ((TX - 0.04, 0.24, 'cream'), (TX + 0.23, 0.3, 'blue'), (TX - 0.26, 0.12, 'green')):
    block(things, (x - 0.04, 50.02, F + z - 0.03), (x + 0.04, 50.024, F + z + 0.03), colour, (175, 155))

# ---------------------------------------------------------------------------------------------------- scene five: nobody
EX = middles[2]
for half_x, half_y, z, colour in ((0.78, 0.6, 0.010, 'wine'), (0.66, 0.48, 0.013, 'cream'), (0.6, 0.42, 0.016, 'wine')):    # her rug
    paint(things, [(EX - half_x, 54.55 - half_y, F + z), (EX + half_x, 54.55 - half_y, F + z), (EX + half_x, 54.55 + half_y, F + z),
                   (EX - half_x, 54.55 + half_y, F + z)], (0, 0, 1), colour, (170, 150))
for dx, dy in ((-0.46, -0.2), (-0.46, 0.2), (-0.08, -0.2), (-0.08, 0.2)):                                 # where her chair stood
    disc(things, (EX + dx, 54.55 + dy, F + 0.019), 0.04, 'black', (120, 100), 6)
paint(things, [(EX + 0.22, Y1 - 0.006, F + 1.45), (EX + 0.68, Y1 - 0.006, F + 1.45), (EX + 0.68, Y1 - 0.006, F + 1.88),
               (EX + 0.22, Y1 - 0.006, F + 1.88)], (0, -1, 0), 'cream', (168, 140))                        # where her picture hung
rod(things, (EX + 0.45, Y1 - 0.01, F + 1.9), (EX + 0.45, Y1 - 0.01, F + 1.93), 0.02, 'black', LIT)      # a nail without its picture

# ---------------------------------------------------------------------------------------------------- the workshop
grandma = skin_texture(PEDS['wfost'], pale=False)
# The kitchen table in the corner, with the best figure of the house.
KT = (10.55, 54.7)
block(things, (KT[0] - 0.45, KT[1] - 0.4, F + 0.70), (KT[0] + 0.45, KT[1] + 0.4, F + 0.74), 'ply', (200, 168), solid=True)
for x in (KT[0] - 0.41, KT[0] + 0.36):
    for y in (KT[1] - 0.36, KT[1] + 0.31):
        block(things, (x, y, F), (x + 0.05, y + 0.05, F + 0.70), 'brown', WORK)
chair(things, (KT[0] + 0.66, KT[1]), 180, (180, 150))
chair(things, (KT[0] - 0.80, KT[1]), 0, (180, 150))
figure('wfost', (KT[0] + 0.62, KT[1]), 180, {41: (0, -90, 3), 51: (0, -90, -3), 42: (0, 90, 0), 52: (0, 90, 0), 2: (0, 4, 0), 5: (-6, 8, 0),
                                             22: (20, -24, 0), 23: (0, -66, 16), 32: (-20, -24, 0), 33: (0, -66, -16)},
       grandma, level=(215, 178), warm=True, seat=0.45)
T = F + 0.74


def plate(x, y, soup):
    lathe(things, (x, y, T), [(0.085, 0), (0.125, 0.018)], 'white', (215, 185), 10)
    disc(things, (x, y, T + 0.006), 0.085, 'soup' if soup else 'enamel', (215, 185), 10)


def cutlery(x, y):
    block(things, (x - 0.085, y - 0.008, T), (x + 0.085, y + 0.008, T + 0.006), 'steel', (220, 190))


box_solid(things, (KT[0] - 0.12, KT[1] + 0.06, F + 0.74), (KT[0] + 0.12, KT[1] + 0.3, F + 1.12))
plate(KT[0] + 0.23, KT[1], True)
plate(KT[0] - 0.24, KT[1], False)                                                                        # nobody has used this one
for x, side in ((KT[0] - 0.24, -1), (KT[0] + 0.23, 1)):
    cutlery(x, KT[1] - 0.17)
    cutlery(x, KT[1] + 0.17)
block(things, (KT[0] - 0.36, KT[1] - 0.34, T), (KT[0] - 0.23, KT[1] - 0.21, T + 0.004), 'red', (200, 170))   # his napkin, folded
lathe(things, (KT[0], KT[1] + 0.18, T), [(0.035, 0), (0.06, 0.07), (0.035, 0.17), (0.045, 0.2), (0.033, 0.16), (0, 0.16)], 'blue', (210, 180))       # a jug
for k in range(5):
    a = k * 1.3
    tip = (KT[0] + 0.07 * math.cos(a), KT[1] + 0.18 + 0.07 * math.sin(a), T + 0.33 + 0.02 * (k % 2))
    rod(things, (KT[0], KT[1] + 0.18, T + 0.18), tip, 0.004, 'green', (180, 150), caps=False)
    lathe(things, tip, [(0.01, -0.012), (0.028, 0), (0, 0.016)], 'cream' if k % 2 else 'red', (215, 185), 6)
lathe(things, (KT[0], KT[1] - 0.28, T), [(0.07, 0), (0.065, 0.04), (0.03, 0.065), (0, 0.07)], 'bread', (200, 170), 8, (1.3, 0.8))
# A lamp of her own, lower than any other.
rod(things, (KT[0], KT[1], F + 1.85), (KT[0], KT[1], HC), 0.006, 'black', WORK)
shade(KT[0], KT[1], F + 1.72, 0.24, 'red', (210, 185))
notice(things, (9.75, Y1 - 0.012, F + 1.38), (0, -1, 0), 0.26, 0.13, 'sunday', (190, 160), turned=-6)

# The heads on two shelves of the back wall.
heads = {name: skin_texture(PEDS[name]) for name in ('omost', 'sofori', 'bfori')}
skins = {**heads, 'swmori': towel, 'wmosci': whites, 'cwmyfr': cowboy, 'cwfofr': royal, 'wmymech': suit}
for z, row in ((1.40, ('omost', 'bfori', 'wmymech', 'sofori', 'cwfofr')), (1.94, ('cwmyfr', 'swmori', 'wmosci'))):
    block(things, (XE - 0.28, 49.55, F + z - 0.04), (XE, 53.05, F + z), 'brown', WORK, solid=True)
    box_solid(things, (XE - 0.26, 49.6, F + z), (XE, 53.0, F + z + 0.3))
    for k, name in enumerate(row):
        y = 49.85 + k * (2.9 / (len(row) - 1))
        lathe(things, (XE - 0.14, y, F + z), [(0.06, 0), (0.05, 0.03), (0.02, 0.05)], 'ply', WORK, 8)
        head(name, (XE - 0.14, y, F + z + 0.035), 180 + rng.uniform(-16, 16), skins[name])
# The workbench, with the drawer of hands open and the trays of eyes.
block(things, (11.15, 50.1, F + 0.86), (XE, 52.7, F + 0.92), 'ply', (185, 155), solid=True)
for y in (50.14, 52.62):
    block(things, (11.2, y, F), (11.26, y + 0.04, F + 0.86), 'dark', WORK)
box_solid(things, (11.15, 50.1, F), (XE, 52.7, F + 0.92))
block(things, (11.22, 50.16, F + 0.62), (XE, 52.66, F + 0.86), 'brown', WORK, skip='z')
DY0, DY1 = 51.55, 52.55                                                                                   # the open drawer
block(things, (10.78, DY0, F + 0.66), (11.22, DY1, F + 0.675), 'ply', (185, 155))
box_solid(things, (10.76, DY0, F + 0.6), (11.15, DY1, F + 0.82))
for low, high in (((10.76, DY0, 0.66), (10.79, DY1, 0.80)), ((10.78, DY0, 0.66), (11.22, DY0 + 0.025, 0.77)), ((10.78, DY1 - 0.025, 0.66), (11.22, DY1, 0.77))):
    block(things, (low[0], low[1], F + low[2]), (high[0], high[1], F + high[2]), 'brown', WORK)
    paint(things, [(low[0], low[1], F + high[2]), (high[0], low[1], F + high[2]), (high[0], high[1], F + high[2]), (low[0], high[1], F + high[2])],
          (0, 0, 1), 'ply', WORK)
rod(things, (10.75, 51.9, F + 0.73), (10.75, 52.2, F + 0.73), 0.012, 'brass', WORK)
for k, (name, side) in enumerate((('omost', RIGHT_HAND), ('omost', LEFT_HAND), ('bfori', RIGHT_HAND), ('sofori', LEFT_HAND), ('wmosci', RIGHT_HAND))):
    hand(name, side, (11.14, DY0 + 0.13 + 0.185 * k, F + 0.68), 180 + rng.uniform(-10, 10), skins[name], roll=90)
for k, (name, side) in enumerate((('sofori', RIGHT_HAND), ('bfori', LEFT_HAND))):
    hand(name, side, (11.55, 52.2 + 0.22 * k, F + 0.922), 160 + 40 * k, skins[name], roll=90)
for tray, (y, iris) in enumerate(((50.28, 'iris_blue'), (50.75, 'iris_brown'), (51.22, 'iris_green'))):
    block(things, (11.28, y, F + 0.92), (11.62, y + 0.4, F + 0.94), 'felt', (180, 150))
    for i in range(3):
        for k in range(3):
            c = np.array((11.34 + 0.11 * i, y + 0.08 + 0.12 * k, F + 0.94))
            lathe(things, c, [(0.028, 0.004), (0.02, 0.03)], 'white', (185, 165), 6)
            disc(things, c + (0, 0, 0.0305), 0.02, iris, (210, 185), 6)
            disc(things, c + (0, 0, 0.0315), 0.008, 'black', (210, 185), 4)
rod(things, (11.45, 52.0, F + 0.93), (11.68, 51.9, F + 0.93), 0.012, 'steel', (190, 160))                  # tools
rod(things, (11.5, 52.12, F + 0.93), (11.72, 52.14, F + 0.93), 0.008, 'brown', (190, 160))
rod(things, (11.62, 50.2, F + 0.92), (11.62, 50.2, F + 1.2), 0.01, 'steel', WORK)

# Wigs on their blocks, on a shelf of the south wall.
block(things, (9.35, Y0, F + 1.62), (10.85, Y0 + 0.28, F + 1.66), 'brown', WORK, solid=True)
for k, colour in enumerate(('hairbrown', 'hairgrey', 'hairred', 'hairblack')):
    c = np.array((9.55 + 0.37 * k, Y0 + 0.14, F + 1.66))
    lathe(things, c, [(0.055, 0), (0.035, 0.05), (0.04, 0.07), (0.075, 0.13), (0.08, 0.19), (0.05, 0.245), (0, 0.255)], 'ply', WORK, 8)
    long = 0.02 if k % 2 else 0.09
    lathe(things, c + (0, -0.012, 0.0), [(0.105, long), (0.11, 0.17), (0.09, 0.235), (0.045, 0.27), (0, 0.278)], colour, (180, 150), 10, (1, 0.85))
    lathe(things, c + (0, 0.052, 0.05), [(0.03, 0), (0.064, 0.05), (0.062, 0.11), (0.025, 0.155)], 'wax', (190, 160), 8, (1, 0.85))
# The pot of wax on its ring, with the gas bottle.
PX, PY = 8.45, Y0 + 0.36
block(things, (PX - 0.3, Y0 + 0.08, F + 0.68), (PX + 0.3, Y0 + 0.66, F + 0.72), 'steel', (160, 134), solid=True)
for x in (PX - 0.27, PX + 0.23):
    for y in (Y0 + 0.11, Y0 + 0.59):
        block(things, (x, y, F), (x + 0.04, y + 0.04, F + 0.68), 'black', WORK)
box_solid(things, (PX - 0.3, Y0 + 0.08, F), (PX + 0.3, Y0 + 0.66, F + 1.15))
lathe(things, (PX, PY, F + 0.72), [(0.14, 0), (0.15, 0.025), (0.12, 0.035)], 'black', WORK)
for k in range(8):
    a = k * math.pi / 4
    q = np.array((PX + 0.11 * math.cos(a), PY + 0.11 * math.sin(a), F + 0.75))
    lathe(things, q, [(0.012, 0), (0, 0.045)], 'flame', (255, 255), 4)
lathe(things, (PX, PY, F + 0.79), [(0.14, 0), (0.175, 0.02), (0.175, 0.22), (0.185, 0.235), (0.16, 0.235), (0.16, 0.2)], 'enamel', (185, 160), 12)
disc(things, (PX, PY, F + 0.99), 0.16, 'wax', (220, 195), 12)
rod(things, (PX + 0.02, PY + 0.02, F + 0.95), (PX + 0.22, PY + 0.2, F + 1.16), 0.011, 'brown', WORK)
lathe(things, (PX + 0.47, Y0 + 0.2, F), [(0.14, 0), (0.15, 0.04), (0.15, 0.42), (0.08, 0.5), (0.03, 0.52), (0.03, 0.58), (0, 0.58)], 'red', (160, 134))
rod(things, (PX + 0.46, Y0 + 0.2, F + 0.57), (PX + 0.14, PY, F + 0.74), 0.009, 'black', WORK)
# The body without a head, on its stand.
body = skin_texture(PEDS['omost'])
BX, BY = 9.6, Y0 + 0.62
lathe(things, (BX, BY, F), [(0.3, 0), (0.3, 0.06), (0.26, 0.08), (0.0, 0.085)], 'brown', (170, 145), 12)
F = F_ + 0.08
j = figure('omost', (BX, BY), 100, {22: (14, 0, 0), 32: (-14, 0, 0)}, body, level=WORK, skip=((4,) + HEAD_BONES,), rough=0.025)
F = F_
neck = j[4]
lathe(things, neck + (0, 0, -0.07), [(0.075, 0), (0.07, 0.075), (0.03, 0.09), (0.03, 0.14), (0, 0.15)], 'ply', (190, 160), 8)
rod(things, (BX, BY - 0.2, F), (BX, BY - 0.2, j[3][2]), 0.018, 'steel', WORK)
box_solid(things, (BX - 0.3, BY - 0.3, F), (BX + 0.3, BY + 0.3, F + 1.7))
# The ice box against the heat.
IX = 10.35
block(things, (IX, Y0 + 0.02, F + 0.06), (IX + 0.62, Y0 + 0.62, F + 1.42), 'enamel', (170, 145), solid=True)
block(things, (IX + 0.02, Y0 + 0.62, F + 1.0), (IX + 0.6, Y0 + 0.645, F + 1.4), 'white', (180, 155))
block(things, (IX + 0.02, Y0 + 0.62, F + 0.1), (IX + 0.6, Y0 + 0.645, F + 0.96), 'white', (180, 155))
for z in (1.08, 0.66):
    rod(things, (IX + 0.53, Y0 + 0.675, F + z), (IX + 0.53, Y0 + 0.675, F + z + 0.24), 0.014, 'steel', (200, 175))
# The thermometer beside the door, with its red line and the note.
TY = 53.55
block(things, (XWB, TY - 0.06, F + 1.25), (XWB + 0.015, TY + 0.06, F + 1.85), 'white', (200, 170))
rod(things, (XWB + 0.025, TY, F + 1.33), (XWB + 0.025, TY, F + 1.78), 0.009, 'steel', (210, 180))
rod(things, (XWB + 0.03, TY, F + 1.32), (XWB + 0.03, TY, F + 1.62), 0.01, 'red', (220, 190))
lathe(things, (XWB + 0.03, TY, F + 1.29), [(0, 0), (0.022, 0.022), (0, 0.044)], 'red', (220, 190), 8)
for k in range(9):
    block(things, (XWB + 0.015, TY + 0.02, F + 1.36 + 0.05 * k), (XWB + 0.018, TY + 0.052, F + 1.367 + 0.05 * k), 'black', WORK)
block(things, (XWB + 0.015, TY - 0.06, F + 1.645), (XWB + 0.036, TY + 0.06, F + 1.66), 'red', (230, 200))
notice(things, (XWB + 0.012, TY + 0.25, F + 1.6), (1, 0, 0), 0.24, 0.24, 'dignity', (190, 160), turned=7)
# A stool for the fan, which faces the table.
FAN = np.array((8.35, 54.9, F + 1.12))
block(things, (8.15, 54.7, F + 0.62), (8.55, 55.1, F + 0.66), 'brown', WORK, solid=True)
for x in (8.17, 8.5):
    for y in (54.72, 55.05):
        block(things, (x, y, F), (x + 0.04, y + 0.04, F + 0.62), 'dark', WORK)
box_solid(things, (8.15, 54.65, F), (8.55, 55.15, F + 1.4))
lathe(things, (FAN[0] - 0.08, FAN[1], F + 0.66), [(0.15, 0), (0.13, 0.04), (0.025, 0.06), (0.025, 0.4), (0, 0.41)], 'green', WORK)
rod(things, FAN + (-0.14, 0, 0), FAN + (-0.02, 0, 0), 0.07, 'green', (180, 150), 8)
ring = [FAN + (0.06, 0.24 * math.cos(t), 0.24 * math.sin(t)) for t in np.arange(13) * math.pi / 6]
for a, b in zip(ring, ring[1:]):
    rod(things, a, b, 0.006, 'steel', (200, 170), caps=False)
for a in ring[0:12:2]:
    rod(things, FAN + (0.075, 0, 0), a, 0.004, 'steel', (200, 170), caps=False)
# Lamps of the workshop.
for x, y in ((8.8, 51.4), (10.7, 51.4)):
    rod(things, (x, y, HC - 0.3), (x, y, HC), 0.008, 'black', WORK)
    shade(x, y, HC - 0.42, 0.2, 'enamel', (190, 160))

# ---------------------------------------------------------------------------------------------------- the models
shell.make('ar_waxshell')
things.make('ar_waxthings')
glass.make('ar_waxglass')
p.wall_sign([dff.merge(outside.parts())], (0, 0, 0), name='ar_waxsign')
p.make([dff.merge(wax_parts)], (0, 0, 0), name='ar_waxfigures')

blades = flat.Model(p)
for k in range(4):
    a = k * math.pi / 2
    r, s = np.array((0, math.cos(a), math.sin(a))), np.array((0, -math.sin(a), math.cos(a)))
    quad = [r * 0.03 - s * 0.02, r * 0.2 - s * 0.07, r * 0.21 + s * 0.04, r * 0.04 + s * 0.025]
    for side in (1, -1):
        paint(blades, quad, (side, 0, 0), 'alu', (190, 160))
fan = p.make([dff.merge(blades.parts())], FAN + (0.02, 0, 0), name='ar_waxfan')
moving.turn(p, fan, 'x', 420)

# ---------------------------------------------------------------------------------------------------- the building
# The northern painted shop front goes, and the space behind it is taken out of the collision.
parts = []
for q in B.parts:
    v = q.v[q.t]
    painted = np.array([q.texture(i) == 'ctmall16_128' for i in range(len(q.t))])
    ours = (abs(v[:, :, 0] - XG) < 0.05).all(1) & (v[:, :, 1].min(1) > Y0 - 0.1) & (v[:, :, 1].max(1) < Y1 + 0.1)
    assert (painted & ours).sum() == 2, 'the painted window has another form now'
    parts.append(q.keep(np.flatnonzero(~(painted & ours))))
solid = cut.collision(B.collision, (OUT_FACE - 0.02, Y0, -8.66), (XE + 0.05, Y1, TOP - 0.01))
p.change_building(parts, solid)

p.door('shop_narrow', (XG, DOOR_Y - 0.475, F), 90)
p.door('steel', ((XW + XWB) / 2, DOOR_Y - 0.475, F), 90)

# ---------------------------------------------------------------------------------------------------- what must work
p.street = p.world((-4.5, DOOR_Y, F + 0.6))[0]
for low, high in (((GL, F), (GR, F + 2.07)), ((GL, F + 2.15), (GR, HEAD)), ((Y0 + 0.07, F + 0.34), (GL - 0.07, HEAD)), ((GR + 0.07, F + 0.34), (Y1 - 0.07, HEAD))):
    p.opening((XG - 0.04, *low), (XG + 0.04, *high), axis=0)
p.goals = {'the ticket desk': p.world((2.35, 51.9, F + 0.6))[0], 'before the barber': p.world((middles[0], DOOR_Y, F + 0.6))[0],
           'before the empty scene': p.world((middles[2], DOOR_Y, F + 0.6))[0], 'in the workshop': p.world((9.0, 52.5, F + 0.6))[0],
           'at the table': p.world((9.6, 53.9, F + 0.6))[0], 'at the workbench': p.world((10.4, 51.4, F + 0.6))[0]}
EYES = [p.world(q)[0] for q in ((0.3, 52.5, F + 1.65), (2.4, 52.5, F + 1.65), (4.5, 52.5, F + 1.65), (6.6, 52.5, F + 1.65),
                                (0.2, 50.2, F + 1.65), (8.6, 52.5, F + 1.65), (10.0, 51.8, F + 1.65), (9.4, 53.8, F + 1.65))]

# ---------------------------------------------------------------------------------------------------- the people
h = life.Home(p)
for name, x, y in (('street', -2.2, DOOR_Y), ('door', 0.3, DOOR_Y), ('desk_side', 1.2, 51.9), ('behind', 1.2, 49.9), ('queen', 6.25, 52.45),
                   ('cowboy', middles[1], 52.55), ('workshop_door', 7.1, DOOR_Y), ('inside', 8.5, DOOR_Y), ('bench', 10.3, 51.4),
                   ('table', 9.3, 53.4)):
    h.point(name, x, y, F)
h.link('street', 'door', 'desk_side', 'behind')
h.link('door', 'cowboy', 'queen', 'workshop_door', 'inside', 'bench')
h.link('desk_side', 'cowboy')
h.link('inside', 'table')
h.spot('desk', 'behind', (2.35, 50.15), (0, 1), 'stand', F)
h.spot('bench', 'bench', (10.55, 51.3), (1, 0), 'wash', F)
h.spot('evening', 'table', (9.3, 53.75), (0.8, 0.55), 'look', F)
h.spot('at_queen', 'queen', (6.25, 52.3), (0, -1), 'look', F)
h.spot('at_cowboy', 'cowboy', (middles[1], 52.55), (0, -1), 'look', F)
h.away(-14, 37, -8.65)
h.away(-14, 66, -8.65)
h.away_during('INTRO2')
h.person(57, 'man', {10: 'desk', 13: 'bench', 15: 'desk', 19: 'evening', 21: 'out'})
h.person(31, 'woman', {11: 'at_queen', 13: 'out', 15: 'at_cowboy', 18: 'out'})
p.ini = '''[Indoor.WaxWorksLV]
Box=%.1f,%.1f,%.1f, %.1f,%.1f,%.1f
Sky=4
''' % (*p.world((OUT_FACE, Y0, F - 1))[0], *p.world((XE, Y1, TOP))[0])


# An occluder of the game covers this wing of the mall, and behind it the room would not be drawn.
p.map_lines.append('NoOccluder=2646.64, 1779.63, 0.770373')

p.explain('seats: new at (4.50, 54.62)', 'the boulder of the astronaut, in his scene behind the rope')
for seat in ('(11.21, 54.70)', '(5.00, 50.55)'):
    p.explain('seats: new at %s has no room for knees' % seat, 'a figure of wax sits there, and what fills the space under the table is its knees')


if __name__ == '__main__':
    problems = p.check(EYES)
    print('\n'.join(problems) or 'every check passed')
    print(p.save())
