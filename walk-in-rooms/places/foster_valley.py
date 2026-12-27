"""Mossbyte Systems, a computer firm of 1992 on the ground floor of one round tower in Foster Valley.

The tower stands five times on the map, so only the middle one gets a model of its own ([Map] Swap). Its ground floor is a
drum of 18 flat sides. We open six of them, from the painted south doors to the east front, and close the rest with walls:
a ring between the glass and a core with the lifts and the stair door.

Everything is laid out in segment frames. In the frame of the side at angle a, v is the distance from the middle of the
tower towards the glass, u goes to the right of someone who looks out, and z is the height over our floor. From one side
to the next, from the south round to the east: kitchen, reception, waiting corner, show case, founders, meeting room."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps

import assets
import checks
import col
import dff
import life
import pictures
import scene
import sets
from place import Place

p = Place('FosterValley', 'silicon04_sfs', (-2082, -860), 19360)
B = p.building
assert np.allclose(B.rows, np.eye(3)) and abs(B.position[1] + 860) < 1, 'not the middle tower'

RADIUS = 14.1                           # to the corners of the drum
T = math.tan(math.radians(10))
A = RADIUS * math.cos(math.radians(10))  # to the middle of a side
CORE = 8.0                              # to the face of the core wall
FLOOR = -17.33                          # 2 cm over the plaza
CEIL = 2.93                             # where the outer wall above the drum begins
SIDES = (-100, -80, -60, -40, -20, 0)   # the open sides, by the angle of their middle
KITCHEN, DESK, WAIT, SHOW, FOUNDERS, MEET = SIDES
DOOR_SIDES = (KITCHEN, DESK)            # where the drum has painted doors
FIRST, LAST = KITCHEN - 10, MEET + 10
PARTITION = -10

W = 'cj_white_wall2'
WOOD, STEEL = sets.WOOD, sets.STEEL
BLACK, FRAME, DARK = (32, 33, 36), (46, 47, 52), (60, 60, 64)
WALL = (228, 222, 208)

# ---------------------------------------------------------------------------------------------------------------- textures
PHOTOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name, 'photos')


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sheet(size, colour, seed=1, grain=4):
    noise = np.random.default_rng(seed).normal(0, grain, (size[1], size[0], 1))
    return Image.fromarray(np.clip(np.array(colour, float) + noise, 0, 255).astype(np.uint8))


def centred(picture, y, text, size, colour, name='arialbd', margin=0.07):
    d = ImageDraw.Draw(picture)
    wide = picture.size[0] * (1 - 2 * margin)
    while d.textlength(text, font=font(size, name)) > wide:
        size -= 1
    d.text((picture.size[0] / 2, y), text, font=font(size, name), fill=colour, anchor='mm')


sign = sheet((1024, 256), (36, 44, 58), 2, 3)
centred(sign, 100, 'MOSSBYTE SYSTEMS', 100, (232, 222, 190), 'bahnschrift')
ImageDraw.Draw(sign).rectangle((150, 160, 874, 165), fill=(120, 160, 110))
centred(sign, 208, "Tomorrow's software, by Friday.", 46, (170, 196, 160), 'georgiai')
p.texture('fv_sign', sign)

outside = Image.new('RGB', (1024, 128), (34, 35, 38))
centred(outside, 66, 'MOSSBYTE SYSTEMS', 84, (214, 214, 206), 'bahnschrift')
p.texture('fv_outside', outside)

plan = sheet((384, 512), (226, 224, 214), 3)
d = ImageDraw.Draw(plan)
d.rectangle((0, 0, 384, 86), fill=(36, 44, 58))
centred(plan, 44, 'FLOOR PLAN', 46, (232, 222, 190), 'bahnschrift')
for i, (n, what) in enumerate((('5', 'Management'), ('4', 'Accounts'), ('3', 'Hardware lab'), ('2', 'Software'), ('1', 'Sales'),
                               ('G', 'Reception, meetings'))):
    y = 130 + 62 * i
    d.text((46, y), n, font=font(40), fill=(150, 40, 35) if n == 'G' else (30, 30, 34), anchor='mm')
    d.text((86, y), what, font=font(27, 'arial'), fill=(30, 30, 34), anchor='lm')
    d.line((30, y + 31, 354, y + 31), fill=(150, 148, 140), width=2)
p.texture('fv_plan', plan.resize((256, 512), Image.LANCZOS))

stairs_sign = Image.new('RGB', (256, 128), (225, 225, 218))
centred(stairs_sign, 44, 'STAIRS', 54, (30, 30, 34))
centred(stairs_sign, 96, 'STAFF ONLY', 32, (160, 35, 30))
p.texture('fv_stairs', stairs_sign)

indicator = Image.new('RGB', (256, 64), (18, 18, 20))
d = ImageDraw.Draw(indicator)
for i, n in enumerate(('G', '1', '2', '3', '4', '5')):
    d.text((28 + 40 * i, 33), n, font=font(34, 'consolab'), fill=(255, 140, 40) if n in ('3',) else (84, 62, 46), anchor='mm')
p.texture('fv_lift3', indicator)
indicator = indicator.copy()
d = ImageDraw.Draw(indicator)
d.rectangle((0, 0, 256, 64), fill=(18, 18, 20))
for i, n in enumerate(('G', '1', '2', '3', '4', '5')):
    d.text((28 + 40 * i, 33), n, font=font(34, 'consolab'), fill=(255, 140, 40) if n == '5' else (84, 62, 46), anchor='mm')
p.texture('fv_lift5', indicator)

# The flip chart of the meeting. The one joke of the office is on it.
flip = sheet((512, 768), (240, 238, 230), 4, 3)
d = ImageDraw.Draw(flip)
centred(flip, 66, 'NEW PRODUCT!', 66, (170, 35, 30), 'segoeprb')
centred(flip, 150, 'E-mail by hand', 56, (25, 45, 110), 'segoeprb')
for i, text in enumerate(('1. You type a letter', '2. We print it', '3. Gary drives it over')):
    d.text((48, 260 + 92 * i), text, font=font(40, 'segoepr'), fill=(30, 30, 40), anchor='lm')
d.line((48, 540, 464, 536), fill=(30, 30, 40), width=4)
d.text((48, 600), 'Price: 40 cents', font=font(46, 'segoeprb'), fill=(25, 110, 55), anchor='lm')
d.text((48, 686), 'Cost: Gary', font=font(46, 'segoeprb'), fill=(170, 35, 30), anchor='lm')
p.texture('fv_flip', flip.resize((512, 512), Image.LANCZOS))

for name, seed, colour, ink, rows in (
        ('fv_note1', 5, (244, 226, 120), (30, 40, 90), ('Last cup?', 'Then YOU make', 'the next pot.')),
        ('fv_note2', 6, (238, 236, 228), (150, 30, 30), ('I drink TEA.', "Don't look", 'at me.  - R.')),
        ('fv_note3', 7, (196, 222, 236), (25, 25, 30), ('Then who buys', 'tea out of', 'petty cash, R.?'))):
    note = sheet((256, 256), colour, seed)
    for i, text in enumerate(rows):
        centred(note, 84 + 52 * i, text, 38, ink, 'segoeprb')
    ImageDraw.Draw(note).rectangle((88, 0, 168, 30), fill=(206, 194, 150))
    p.texture(name, note)

term = Image.new('RGB', (128, 128), (10, 26, 16))
d = ImageDraw.Draw(term)
for i, text in enumerate(('MB-1 BASIC 1.0', '64K  OK', '', 'READY.', '_')):
    d.text((10, 14 + 20 * i), text, font=font(13, 'consolab'), fill=(90, 240, 130))
p.texture('fv_term', term)

plate = Image.new('RGB', (512, 128), (188, 156, 92))
centred(plate, 44, 'MOSSBYTE MB-1', 50, (40, 30, 16), 'bahnschrift')
centred(plate, 98, 'Our first machine, 1983', 34, (40, 30, 16), 'georgia')
p.texture('fv_plate', plate)

for name, text in (('fv_cap1', 'THE GARAGE, 1983'), ('fv_cap2', 'FIRST ORDER'), ('fv_cap3', 'FIRST EMPLOYEE')):
    cap = Image.new('RGB', (512, 64), (188, 156, 92))
    centred(cap, 33, text, 40, (40, 30, 16), 'georgiab')
    p.texture(name, cap)

reception = Image.new('RGB', (512, 128), (188, 156, 92))
centred(reception, 66, 'RECEPTION', 74, (40, 30, 16), 'bahnschrift')
p.texture('fv_reception', reception)

p.texture('fv_green', Image.new('RGB', (16, 16), (40, 66, 52)), plain=True)
for name, texture in (('fv_mag1', 'gb_magazine01'), ('fv_mag2', 'gb_magazine02')):
    p.texture(name, pictures.crop('gb_magazines01', texture, (0.0, 0.0, 0.8, 1.0), (128, 128)).convert('RGB'))


# The founders, as figures of the game in front of a garage door of the game.
def figure(number, name, x, y, z, turned=0):
    """A person of the game at a world point, standing as in their model but with the arms down. turned: degrees from facing -y."""
    parts = dff.read(assets.files().get(name + '.dff'))
    for q in parts:  # in the models the arms stand out from the body, so we turn them down around the shoulders
        v = q.v       # x is the front of the person, y the side and z the height
        weight = np.clip((abs(v[:, 1]) - 0.17) / 0.1, 0, 1) * ((v[:, 2] > -0.3) & (v[:, 2] < 0.55))
        shoulder = np.stack([0.19 * np.sign(v[:, 1]), np.full(len(v), 0.45)], 1)
        angle = -np.radians(17) * np.sign(v[:, 1]) * weight
        d = v[:, 1:] - shoulder
        v[:, 1:] = shoulder + np.stack([d[:, 0] * np.cos(angle) - d[:, 1] * np.sin(angle), d[:, 0] * np.sin(angle) + d[:, 1] * np.cos(angle)], 1)
    feet = min(q.v[:, 2].min() for q in parts)
    to_the_front = np.array(((0, -1, 0), (1, 0, 0), (0, 0, 1)), float)
    return scene.Thing(name, name, (x, y, z - feet), to_the_front @ sets.turn(turned), parts, None, number)


def snapshot(name, things, eye, target, fov, size):
    """An old photograph of these things. We keep it in PHOTOS, so delete the file there after you change the scene."""
    path = os.path.join(PHOTOS, name + '.png')
    if not os.path.exists(path):
        os.makedirs(PHOTOS, exist_ok=True)
        picture = scene.picture(things, eye, target, (size[0] * 2, size[1] * 2), fov, culling=False).resize(size, Image.LANCZOS)
        picture = ImageEnhance.Contrast(ImageEnhance.Brightness(picture).enhance(1.2)).enhance(1.1)
        # A colour print that has turned warm and pale.
        grey = ImageOps.colorize(ImageOps.grayscale(picture), (40, 28, 20), (250, 232, 196))
        Image.blend(picture, grey, 0.62).save(path)
    return Image.open(path).convert('RGB')


def founders():
    door = np.array((-79.75, -1174.6))         # the middle of a roll-up door of a garage in the country
    out = np.array((-0.93, 0.37))              # the direction away from the door
    along = np.array((0.37, 0.93))             # along the door, to the right in the pictures
    ground = lambda x, y: max(z for found in scene.ground([(x, y)]).values() for _, z in found if z < 8)
    around = [t for t in scene.around(*door, 60) if t.parts]
    z = ground(*(door + 4 * out))
    turned = math.degrees(math.atan2(out[1], out[0])) + 90

    def spot_(away, side, high=0.0):
        x, y = door + away * out + side * along
        return (x, y, z + high)

    def stand(number, name, away, side, spin=0):
        return figure(number, name, *spot_(away, side), turned + spin)

    def crate(away, side):
        """A box with the computer on it."""
        rows = scene.quaternion(sets.turn(turned))
        return [scene.place(1271, spot_(away, side, 0.34), rows), scene.place(2190, spot_(away, side, 0.69), rows)]

    team = [stand(60, 'OMYST', 1.6, -1.0, 8), stand(70, 'WMOsci', 1.4, 0.0), stand(141, 'SOFYBU', 1.7, 0.95, -10)]
    one = snapshot('garage', around + team + crate(2.2, -1.9), spot_(6.8, -0.3, 1.6), spot_(1.5, -0.35, 0.95), 50, (768, 384))
    two = snapshot('order', around + [stand(70, 'WMOsci', 1.6, -0.35, 12)] + crate(2.0, 0.45), spot_(5.2, 0.1, 1.45), spot_(1.8, 0.05, 0.95), 36,
                   (384, 384))
    three = snapshot('employee', around + [stand(188, 'SWMYST', 1.6, 0.1, -8)], spot_(4.0, 0.0, 1.55), spot_(1.6, 0.1, 1.25), 36, (384, 384))
    return one, two, three


for name, picture, size in zip(('fv_photo1', 'fv_photo2', 'fv_photo3'), founders(), ((512, 256), (256, 256), (256, 256))):
    p.texture(name, picture.resize(size, Image.LANCZOS))

# ---------------------------------------------------------------------------------------------------------------- the tower
# Only the middle tower changes: its painted ground windows go on our six sides, and their collision.


def in_sector(q):
    angle = math.degrees(math.atan2(q[1], q[0]))
    return FIRST < angle < LAST and math.hypot(q[0], q[1]) < RADIUS + 0.1


parts = []
for part in B.parts:
    keep = []
    for i, triangle in enumerate(part.t):
        v = part.v[triangle]
        painted = part.materials[part.mat[i]]['texture'] in ('ws_airportwin2', 'ws_airportdoors1')
        if not (painted and v[:, 2].max() < -14 and in_sector(v.mean(0))):
            keep.append(i)
    parts.append(part.keep(keep))
assert sum(len(q.t) for q in B.parts) - sum(len(q.t) for q in parts) == 2 * len(SIDES), 'the drum has other faces than we think'
# The dark band over the glass, up to the top of the painted windows. It is part of the tower, so there is no gap above it. It
# stands 6 cm before the line of the glass and has an underside, so that the frames of the room end behind it.
band = []
for a in SIDES:
    ends = [np.array((math.cos(math.radians(a + d)), math.sin(math.radians(a + d)))) for d in (-10, 10)]
    (low, high), (low_in, high_in) = ([r * e for e in ends] for r in (RADIUS + 0.06, RADIUS - 0.03))
    band += [(*low, FLOOR + 2.42), (*high, FLOOR + 2.42), (*high, FLOOR + 2.932), (*low, FLOOR + 2.932),
             (*low_in, FLOOR + 2.42), (*high_in, FLOOR + 2.42), (*high, FLOOR + 2.42), (*low, FLOOR + 2.42),
             (*low, FLOOR + 2.932), (*high, FLOOR + 2.932), (*high_in, FLOOR + 2.932), (*low_in, FLOOR + 2.932),
             (*high_in, FLOOR + 2.42), (*low_in, FLOOR + 2.42), (*low_in, FLOOR + 2.932), (*high_in, FLOOR + 2.932)]
faces = [(n + i, n + j, n + k) for n in range(0, len(band), 4) for i, j, k in ((0, 1, 2), (0, 2, 3))]
dark = dict(parts[0].materials[0], texture='ws_oldpainted', mask='', colour=(96, 98, 104, 255))
uv = [(0, 1), (2, 1), (2, 0.8), (0, 0.8)] * (4 * len(SIDES))
colours = lambda shade: np.tile(np.array((shade, shade, shade, 255), np.uint8), (len(band), 1))
parts.append(scene.dff.Part(band, faces, [0] * len(faces), [dark], uv=uv, day=colours(255), night=colours(110), name=parts[0].name,
                            flags=parts[0].flags))
parts[-1].render = parts[0].render
old = B.collision
solid = col.Collision('new', 0)
solid.boxes, solid.spheres = list(old.boxes), list(old.spheres)
corners = old.v[old.t]
gone = np.array([v[:, 2].max() < -14.3 and v[:, 2].min() < -17 and in_sector(v.mean(0)) for v in corners])
assert gone.sum() == 2 * len(SIDES), 'the collision of the drum has other faces than we think: %d' % gone.sum()
solid.add(old.v, old.t[~gone], old.mat[~gone], old.light[~gone])
solid.add(np.array(band, float), np.array(faces), np.full(len(faces), old.mat[gone][0]), np.full(len(faces), old.light[gone][0]))
ours = scene.Thing(B.name, B.archive, B.position, B.rows, parts, solid, B.number, B.quaternion)
p.model(ours, 'ar_foster_tower')
p.context[p.context.index(B)] = p.building = ours
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (B.number, ours.number, *B.position))

# ---------------------------------------------------------------------------------------------------------------- frames
FRAMES, GLASS = {}, {}


def frame(a):
    """The set of the side or the radial line at angle a, for solid things."""
    if a not in FRAMES:
        FRAMES[a] = sets.Set(p, 'side', (0, 0, FLOOR), a - 180, a % 17)
    return FRAMES[a]


def glass_frame(a):
    if a not in GLASS:
        GLASS[a] = sets.Set(p, 'glass', (0, 0, FLOOR), a - 180, 1)
    return GLASS[a]


def at(a, u, v, z=0.0):
    """A point in the frame of the building."""
    return tuple(frame(a).point(u, v, z))


def box(a, low, high, texture=WOOD, colour=(255, 255, 255), solid=False, **kw):
    m = frame(a).mesh
    m.box(low, high, texture, colour, **kw)
    if solid:
        m.solid(low, high)


def card(a, u, v, z, wide, high, texture, toward='-v', light=1.0):
    """A flat picture with its middle at (u, v, z), seen from the direction `toward`."""
    m = frame(a).mesh
    w, h = wide / 2, high / 2
    n = {'-v': (0, -1, 0), '+v': (0, 1, 0), '-u': (-1, 0, 0), '+u': (1, 0, 0)}[toward]
    right = np.cross((0, 0, 1), n)
    middle = np.array((u, v, z), float)
    corners = [middle + right * s * w + np.array((0, 0, t * h)) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.face(corners, n, texture, fit=True, light=light)


def collide(a, points):
    """One flat rectangle that is solid from both sides."""
    m = frame(a).mesh
    for q in (points, points[::-1]):
        m.collision.add_faces(np.array(q, float), np.array([(0, 1, 2), (0, 2, 3)]), 0)


# ---------------------------------------------------------------------------------------------------------------- the shell
for a in SIDES:
    s, m = frame(a), frame(a).mesh
    floor = [(-CORE * T, CORE), (CORE * T, CORE), (A * T, A), (-A * T, A)]
    carpet = a == MEET
    m.face([(u, v, 0) for u, v in floor], (0, 0, 1), 'mp_motel_carpet1' if carpet else 'ws_stationfloor',
           (170, 185, 175) if carpet else (215, 210, 200), tile=1.6 if carpet else 2.4)
    m.face([(u, min(v, A - 0.08), CEIL) for u, v in floor], (0, 0, -1), W, (220, 217, 210), tile=2.4, light=1.0)
    collide(a, [(u, v, 0) for u, v in floor])
    collide(a, [(u, v, CEIL) for u, v in floor])
    # The wall of the core.
    wood = a == DESK
    m.face([(-CORE * T, CORE, 0), (CORE * T, CORE, 0), (CORE * T, CORE, CEIL), (-CORE * T, CORE, CEIL)], (0, 1, 0),
           WOOD if wood else W, (112, 84, 64) if wood else WALL, tile=1.2 if wood else 2.0)
    collide(a, [(-CORE * T, CORE, 0), (CORE * T, CORE, 0), (CORE * T, CORE, CEIL), (-CORE * T, CORE, CEIL)])
    box(a, (-CORE * T + 0.01, CORE, 0), (CORE * T - 0.01, CORE + 0.012, 0.1), STEEL, DARK, skip='yxX')
    # A lamp in the ceiling.
    box(a, (-0.6, 10.9, CEIL - 0.04), (0.6, 11.3, CEIL), STEEL, (150, 150, 150), skip='Zz')
    m.face([(-0.6, 10.9, CEIL - 0.04), (0.6, 10.9, CEIL - 0.04), (0.6, 11.3, CEIL - 0.04), (-0.6, 11.3, CEIL - 0.04)], (0, 0, -1), W,
           (255, 250, 232), light=1.45)

# The two end walls.
for a, side in ((FIRST, -1), (LAST, 1)):
    m = frame(a).mesh
    q = [(0, CORE / math.cos(math.radians(10)), 0), (0, RADIUS - 0.09, 0), (0, RADIUS - 0.09, CEIL), (0, CORE / math.cos(math.radians(10)), CEIL)]
    m.face(q, (side, 0, 0), W, WALL, tile=2.0)
    collide(a, q)

# ---------------------------------------------------------------------------------------------------------------- the glass front
V0, V1 = A - 0.11, A + 0.008   # the inner and the outer face of the frames
PLINTH, HEAD = 0.27, 2.45
HINGE = 0.95                   # from the middle of a door side to the hinges
POST = 0.92                    # the edge of the door opening
EDGE = A * T                   # half of the width of a side


def bar(a, u0, u1, z0, z1, colour=BLACK, solid=True, outer=V1):
    """A piece of the frames. One that stands on the floor reaches 4 cm below it, as far down as the painted windows."""
    box(a, (u0, V0, z0 - 0.04 if z0 == 0 else z0), (u1, outer, z1), STEEL, colour, solid=solid)


def pane(a, u0, u1, z0, z1):
    g = glass_frame(a).mesh
    v = A - 0.06
    q = [(u0, v, z0), (u1, v, z0), (u1, v, z1), (u0, v, z1)]
    g.face(q, (0, -1, 0), 'a51_glass', (215, 225, 225), uv=[(0.05, 0.95), (0.95, 0.95), (0.95, 0.05), (0.05, 0.05)], light=1.0)
    for points in (q, q[::-1]):
        g.collision.add_faces(np.array(points, float), np.array([(0, 1, 2), (0, 2, 3)]), 0)


def opening(a, u0, u1, z0, z1):
    p.opening((u0, A - 0.092, FLOOR + z0), (u1, A + 0.01, FLOOR + z1), axis=1, degrees=a - 90)


for a in SIDES:
    bar(a, -EDGE, -EDGE + 0.07, 0, HEAD)
    bar(a, EDGE - 0.07, EDGE, 0, HEAD)
    # The inside of the dark band. Further out, the check of the kit counts its corners as outside the building.
    bar(a, -EDGE, EDGE, HEAD, CEIL, outer=A - 0.06)
    if a in DOOR_SIDES:
        for s in (-1, 1):
            u0, u1 = sorted((s * POST, s * (POST + 0.09)))
            bar(a, u0, u1, 0, HEAD)
            u0, u1 = sorted((s * (POST + 0.09), s * (EDGE - 0.07)))
            bar(a, u0, u1, 0, PLINTH)
            pane(a, u0, u1, PLINTH, HEAD)
            opening(a, u0, u1, PLINTH, HEAD)
        bar(a, -POST, POST, 2.07, 2.15)
        pane(a, -POST, POST, 2.15, HEAD)
        opening(a, -POST, POST, 0, 2.07)
        opening(a, -POST, POST, 2.15, HEAD)
        p.door('portal', at(a, -HINGE, A - 0.06), a - 90, (-90, 90))
        p.door('portal', at(a, HINGE, A - 0.06), a + 90, (-90, 90))
        box(a, (-0.8, A - 1.5, 0), (0.8, A - 0.35, 0.012), 'mp_motel_carpet1', (105, 100, 95), skip='z')  # the door mat
    else:
        bar(a, -EDGE + 0.07, EDGE - 0.07, 0, PLINTH)
        for u in (-EDGE / 2, 0, EDGE / 2):
            bar(a, u - 0.025, u + 0.025, PLINTH, HEAD)
        pane(a, -EDGE + 0.07, EDGE - 0.07, PLINTH, HEAD)
        opening(a, -EDGE + 0.06, EDGE - 0.06, PLINTH, HEAD)
# The name over the entrance, on the dark band.
card(DESK, 0, A + 0.095, 2.69, 3.2, 0.4, 'fv_outside', '+v')

# ---------------------------------------------------------------------------------------------------------------- furniture
# The directions in which the fronts of the chairs and seats of the game look, before we turn them.
BASE = {1671: (0, -1), 1721: (0, 1), 1727: (0, -1), 1726: (0, -1)}


def seat(a, number, u, v, look, z=0.0):
    """A chair or sofa at (u, v) whose sitter looks in the direction `look` of the side."""
    spin = math.degrees(math.atan2(look[1], look[0]) - math.atan2(BASE[number][1], BASE[number][0]))
    s = frame(a)
    thing = s.game(number, u, v, z, spin=spin)
    w, d, _ = thing.size
    if number != 1726:  # a chair is solid only around its middle, so that people can get to their seat
        w, d = 0.36, 0.36
    s.mesh.solid((u - w / 2, v - d / 2, 0), (u + w / 2, v + d / 2, 0.9))
    return thing


def cup(a, u, v, z, colour=(235, 232, 225)):
    frame(a).mesh.rod((u, v, z), (u, v, z + 0.09), 0.033, W, colour, sides=8, end_radius=0.04)


def legs(a, u0, u1, v0, v1, high, colour=DARK, inset=0.06):
    for u in (u0 + inset, u1 - inset):
        for v in (v0 + inset, v1 - inset):
            frame(a).mesh.rod((u, v, 0), (u, v, high), 0.025, STEEL, colour, sides=6, caps=False)


def table(a, u0, u1, v0, v1, high, top=(150, 105, 75)):
    box(a, (u0, v0, high - 0.045), (u1, v1, high), WOOD, top)
    legs(a, u0, u1, v0, v1, high - 0.045)
    frame(a).mesh.solid((u0, v0, 0), (u1, v1, high))


def plant(a, number, u, v):
    s = frame(a)
    s.solid_game(s.game(number, u, v, 0), u, v)


# ---- reception: the desk faces the entrance, the screen and the switchboard face the receptionist
DU0, DU1, DV0, DV1 = -1.15, 0.75, 10.0, 10.8
box(DESK, (DU0, DV1 - 0.07, 0), (DU1, DV1, 1.06), WOOD, (165, 118, 84))                       # the front for visitors
box(DESK, (DU0 + 0.1, DV1, 0.16), (DU1 - 0.1, DV1 + 0.015, 0.92), 'fv_green', skip='y')
card(DESK, (DU0 + DU1) / 2, DV1 + 0.02, 0.6, 0.62, 0.155, 'fv_reception', '+v')
box(DESK, (DU0 - 0.04, DV1 - 0.16, 1.06), (DU1 + 0.04, DV1 + 0.07, 1.1), WOOD, (120, 84, 62))  # the ledge
box(DESK, (DU0, DV0, 0.70), (DU1, DV1 - 0.07, 0.74), WOOD, (196, 166, 132))                   # the worktop
for u in (DU0, DU1 - 0.05):
    box(DESK, (u, DV0, 0), (u + 0.05, DV1 - 0.07, 0.70), WOOD, (165, 118, 84))
box(DESK, (DU0 + 0.05, DV0 + 0.03, 0.08), (DU0 + 0.45, DV1 - 0.1, 0.70), WOOD, (165, 118, 84))  # drawers
for z in (0.3, 0.52):
    box(DESK, (DU0 + 0.17, DV0 + 0.012, z), (DU0 + 0.33, DV0 + 0.03, z + 0.02), STEEL, DARK)
frame(DESK).mesh.solid((DU0 - 0.04, DV0, 0), (DU1 + 0.04, DV1 + 0.07, 1.1))
frame(DESK).game(2190, 0.36, 10.34, 0.74, spin=0)
# The switchboard: a sloped board with rows of buttons and lamps, and a handset with its cord.
m = frame(DESK).mesh
box(DESK, (-0.82, 10.15, 0.74), (-0.36, 10.49, 0.80), W, (202, 196, 178))
m.face([(-0.82, 10.15, 0.80), (-0.36, 10.15, 0.80), (-0.36, 10.49, 0.90), (-0.82, 10.49, 0.90)], (0, -0.3, 1), W, (190, 184, 166))
m.face([(-0.82, 10.49, 0.74), (-0.36, 10.49, 0.74), (-0.36, 10.49, 0.90), (-0.82, 10.49, 0.90)], (0, 1, 0), W, (170, 164, 148))
for u, n in ((-0.82, -1), (-0.36, 1)):
    m.face([(u, 10.15, 0.80), (u, 10.49, 0.80), (u, 10.49, 0.90)], (n, 0, 0), W, (170, 164, 148))
for row in range(3):
    for k in range(7):
        v = 10.2 + 0.085 * row
        z = 0.80 + (v - 10.15) * 0.294
        u = -0.79 + 0.058 * k
        colour = (190, 60, 45) if (row, k) in ((2, 1), (2, 4)) else (228, 172, 60) if (row, k) == (2, 5) else (50, 50, 54)
        box(DESK, (u, v, z - 0.004), (u + 0.036, v + 0.04, z + 0.016), W, colour, skip='z')
box(DESK, (-1.04, 10.19, 0.74), (-0.94, 10.41, 0.775), STEEL, BLACK)
box(DESK, (-1.015, 10.17, 0.775), (-0.965, 10.43, 0.80), STEEL, BLACK)
for q0, q1 in (((-0.99, 10.41, 0.76), (-0.91, 10.47, 0.745)), ((-0.91, 10.47, 0.745), (-0.82, 10.41, 0.76))):
    m.rod(q0, q1, 0.006, STEEL, BLACK, sides=4)
box(DESK, (-0.14, 10.09, 0.74), (0.08, 10.39, 0.748), W, (238, 236, 225))        # the visitors' list
box(DESK, (-0.12, 10.7, 1.1), (0.14, 10.86, 1.108), W, (240, 238, 228))
cup(DESK, 0.62, 10.11, 0.74, (60, 95, 130))
seat(DESK, 1671, -0.22, 9.3, (0, 1))
# The name on the wall behind.
box(DESK, (-1.27, CORE, 1.58), (1.27, CORE + 0.03, 2.42), STEEL, (150, 126, 80), skip='y')
card(DESK, 0, CORE + 0.034, 2.0, 2.46, 0.76, 'fv_sign', '+v')

# ---- kitchen corner: units on the end wall, a table for two
kitchen = sets.kitchen(p, at(FIRST, 0, 11.0), FIRST + 90, units=('fridge', 'sink', 'unit'), splash='mp_gs_kitchwall', wall_shelf=False,
                       things=0, seed=3)
top = 1.055  # the worktop of the units of the game
k = kitchen.mesh
# The coffee machine: a cream body, a hot plate with its red switch and a glass pot that is nearly empty.
X = 1.42
CREAM = (222, 214, 190)
k.box((X - 0.14, -0.3, top), (X + 0.14, -0.06, top + 0.05), STEEL, BLACK)
k.box((X - 0.14, -0.16, top + 0.05), (X + 0.14, -0.06, top + 0.34), W, CREAM)
k.box((X - 0.14, -0.3, top + 0.27), (X + 0.14, -0.16, top + 0.36), W, CREAM)
k.box((X + 0.07, -0.306, top + 0.012), (X + 0.11, -0.3, top + 0.038), W, (210, 50, 40))
for a, b in (((X - 0.06, -0.24, top + 0.19), (X - 0.12, -0.27, top + 0.17)), ((X - 0.12, -0.27, top + 0.17), (X - 0.065, -0.25, top + 0.09))):
    k.rod(a, b, 0.009, STEEL, BLACK, sides=4)
k.rod((X, -0.23, top + 0.05), (X, -0.23, top + 0.06), 0.07, STEEL, (170, 170, 174), sides=10)
k.rod((X, -0.23, top + 0.06), (X, -0.23, top + 0.09), 0.062, W, (70, 40, 24), sides=10)
k.rod((X, -0.23, top + 0.09), (X, -0.23, top + 0.19), 0.064, W, (150, 176, 182), sides=10, caps=False, inside=True)
k.rod((X, -0.23, top + 0.19), (X, -0.23, top + 0.21), 0.066, STEEL, BLACK, sides=10)
for x, colour in ((X + 0.23, (228, 226, 220)), (X + 0.32, (170, 60, 45))):
    k.rod((x, -0.3, top), (x, -0.3, top + 0.09), 0.035, W, colour, sides=8)
for name, x, z, lean in (('fv_note1', 0.75, 1.72, 0.03), ('fv_note2', 1.2, 1.82, -0.025), ('fv_note3', 1.66, 1.68, 0.02)):
    w = 0.17
    corners = [(x - w, -0.026, z - w - lean), (x + w, -0.026, z - w + lean), (x + w, -0.026, z + w + lean), (x - w, -0.026, z + w - lean)]
    k.face(corners, (0, -1, 0), name, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
k.make()
table(KITCHEN, -1.45, -0.75, 10.2, 11.0, 0.74, (200, 180, 150))
seat(KITCHEN, 1721, -1.8, 10.6, (1, 0))
seat(KITCHEN, 1721, -0.4, 10.6, (-1, 0))
cup(KITCHEN, -1.26, 10.45, 0.74, (170, 60, 45))
box(KITCHEN, (-1.08, 10.62, 0.74), (-0.84, 10.92, 0.748), W, (222, 218, 205))

# ---- waiting corner: the sofa under the window looks at the lifts
seat(WAIT, 1726, 0.0, A - 0.11 - 0.53, (0, -1))
table(WAIT, -0.6, 0.6, 11.3, 11.9, 0.45)
for u, v, name in ((-0.32, 11.57, 'fv_mag1'), (0.18, 11.65, 'fv_mag2'), (0.26, 11.53, 'fv_mag1')):
    z = 0.453 if u != 0.26 else 0.456
    frame(WAIT).mesh.face([(u - 0.11, v - 0.14, z), (u + 0.11, v - 0.14, z), (u + 0.11, v + 0.14, z), (u - 0.11, v + 0.14, z)], (0, 0, 1),
                          name, fit=True)
plant(WAIT, 2001, -1.73, 12.45)

# The two lifts, shut.
for u, floors in ((-0.69, 'fv_lift3'), (0.69, 'fv_lift5')):
    box(WAIT, (u - 0.57, CORE, 0), (u - 0.49, CORE + 0.05, 2.2), STEEL, (110, 112, 118), skip='y')
    box(WAIT, (u + 0.49, CORE, 0), (u + 0.57, CORE + 0.05, 2.2), STEEL, (110, 112, 118), skip='y')
    box(WAIT, (u - 0.49, CORE, 2.12), (u + 0.49, CORE + 0.05, 2.2), STEEL, (110, 112, 118), skip='y')
    for u0, u1 in ((u - 0.49, u - 0.004), (u + 0.004, u + 0.49)):
        box(WAIT, (u0, CORE, 0), (u1, CORE + 0.022, 2.12), STEEL, (188, 190, 194), skip='yz')
    box(WAIT, (u - 0.004, CORE, 0), (u + 0.004, CORE + 0.012, 2.12), STEEL, BLACK, skip='y')
    card(WAIT, u, CORE + 0.01, 2.36, 0.72, 0.18, floors, '+v')
box(WAIT, (-0.055, CORE, 0.98), (0.055, CORE + 0.02, 1.22), STEEL, (170, 150, 100), skip='y')
for z in (1.05, 1.13):
    box(WAIT, (-0.018, CORE + 0.02, z), (0.018, CORE + 0.03, z + 0.036), W, (245, 232, 190), skip='y')

# ---- show case: the first machine in a glass case, and the stair door and the plan of floors on the core
SV = 11.45
box(SHOW, (-0.55, SV - 0.36, 0), (0.55, SV + 0.36, 0.82), WOOD, (120, 80, 58))
box(SHOW, (-0.58, SV - 0.39, 0.82), (0.58, SV + 0.39, 0.86), WOOD, (90, 62, 46))
frame(SHOW).mesh.solid((-0.58, SV - 0.39, 0), (0.58, SV + 0.39, 1.47))
BEIGE, BEIGE2 = (214, 202, 170), (190, 178, 148)
# The machine looks to +u, where people come from.
box(SHOW, (-0.26, SV - 0.24, 0.86), (0.08, SV + 0.24, 0.97), W, BEIGE)
box(SHOW, (-0.22, SV - 0.18, 0.97), (0.05, SV + 0.18, 1.29), W, BEIGE)
box(SHOW, (-0.3, SV - 0.12, 1.0), (-0.22, SV + 0.12, 1.22), W, BEIGE2)
card(SHOW, 0.052, SV, 1.14, 0.28, 0.23, 'fv_term', '+u', light=1.2)
for v in (-0.14, 0.04):
    box(SHOW, (0.08, SV + v, 0.91), (0.083, SV + v + 0.1, 0.924), STEEL, BLACK, skip='x')
box(SHOW, (0.16, SV - 0.22, 0.86), (0.36, SV + 0.22, 0.885), W, BEIGE)
for row in range(4):
    for n in range(10):
        v = SV - 0.195 + 0.04 * n
        u = 0.18 + 0.042 * row
        box(SHOW, (u, v, 0.885), (u + 0.03, v + 0.03, 0.896), W, (110, 100, 84), skip='z')
# The name plate on the plinth, to the side from which people come.
card(SHOW, 0.553, SV, 0.62, 0.62, 0.155, 'fv_plate', '+u')
g = glass_frame(SHOW).mesh
for u, n in ((-0.53, -1), (0.53, 1)):
    g.face([(u, SV - 0.34, 0.86), (u, SV + 0.34, 0.86), (u, SV + 0.34, 1.45), (u, SV - 0.34, 1.45)], (n, 0, 0), 'a51_glass', (220, 230, 230))
for v, n in ((SV - 0.34, -1), (SV + 0.34, 1)):
    g.face([(-0.53, v, 0.86), (0.53, v, 0.86), (0.53, v, 1.45), (-0.53, v, 1.45)], (0, n, 0), 'a51_glass', (220, 230, 230))
g.face([(-0.53, SV - 0.34, 1.45), (0.53, SV - 0.34, 1.45), (0.53, SV + 0.34, 1.45), (-0.53, SV + 0.34, 1.45)], (0, 0, 1), 'a51_glass', (220, 230, 230))
for u in (-0.54, 0.52):
    for v in (SV - 0.35, SV + 0.33):
        box(SHOW, (u, v, 0.86), (u + 0.02, v + 0.02, 1.47), STEEL, (170, 150, 100))
for low, high in (((-0.54, SV - 0.35, 1.45), (0.54, SV - 0.33, 1.47)), ((-0.54, SV + 0.33, 1.45), (0.54, SV + 0.35, 1.47)),
                  ((-0.54, SV - 0.33, 1.45), (-0.52, SV + 0.33, 1.47)), ((0.52, SV - 0.33, 1.45), (0.54, SV + 0.33, 1.47))):
    box(SHOW, low, high, STEEL, (170, 150, 100))
# The stair door: a flat steel door that stays shut.
SU = 0.55
for u0, u1, z0, z1 in ((SU - 0.53, SU - 0.47, 0, 2.13), (SU + 0.47, SU + 0.53, 0, 2.13), (SU - 0.47, SU + 0.47, 2.07, 2.13)):
    box(SHOW, (u0, CORE, z0), (u1, CORE + 0.05, z1), STEEL, (90, 94, 100), skip='y')
box(SHOW, (SU - 0.47, CORE, 0), (SU + 0.47, CORE + 0.025, 2.07), W, (132, 142, 150), skip='yz')
box(SHOW, (SU - 0.4, CORE + 0.025, 0.98), (SU - 0.34, CORE + 0.075, 1.06), STEEL, (200, 200, 204))  # the handle
box(SHOW, (SU - 0.4, CORE + 0.06, 0.995), (SU - 0.24, CORE + 0.08, 1.025), STEEL, (200, 200, 204))
box(SHOW, (SU - 0.38, CORE + 0.025, 0.88), (SU - 0.35, CORE + 0.03, 0.91), STEEL, BLACK, skip='y')  # the keyhole
for z in (0.25, 1.05, 1.85):
    box(SHOW, (SU + 0.45, CORE + 0.025, z), (SU + 0.475, CORE + 0.04, z + 0.12), STEEL, (80, 80, 84), skip='y')
card(SHOW, SU, CORE + 0.028, 1.6, 0.42, 0.21, 'fv_stairs', '+v')
box(SHOW, (-1.12, CORE, 0.98), (-0.3, CORE + 0.02, 2.1), STEEL, (150, 150, 155), skip='y')
card(SHOW, -0.71, CORE + 0.023, 1.54, 0.76, 1.02, 'fv_plan', '+v')

# ---- founders: three pictures on the core, seen from the middle of the floor


def photograph(a, u, z, wide, high, texture, caption):
    box(a, (u - wide / 2 - 0.05, CORE, z - high / 2 - 0.05), (u + wide / 2 + 0.05, CORE + 0.025, z + high / 2 + 0.05), WOOD, (80, 52, 36), skip='y')
    card(a, u, CORE + 0.028, z, wide, high, texture, '+v')
    card(a, u, CORE + 0.006, z - high / 2 - 0.13, min(wide, 0.62), 0.08, caption, '+v')


photograph(FOUNDERS, 0.0, 1.98, 1.28, 0.66, 'fv_photo1', 'fv_cap1')
photograph(FOUNDERS, 0.6, 1.08, 0.52, 0.5, 'fv_photo2', 'fv_cap2')
photograph(FOUNDERS, -0.3, 1.08, 0.52, 0.5, 'fv_photo3', 'fv_cap3')
plant(FOUNDERS, 2010, 0.0, 13.05)

# ---- meeting room: a glass wall with a door, a long table, the flip chart at its inner end
R0 = CORE / math.cos(math.radians(10))  # where the line of the glass wall meets the core
HV = 8.2                                # the hinge of its door
m, g = frame(PARTITION).mesh, glass_frame(PARTITION).mesh


def post(v0, v1, z0, z1):
    box(PARTITION, (-0.035, v0, z0), (0.035, v1, z1), STEEL, BLACK, solid=True)


post(R0 - 0.06, HV + 0.03, 0, 2.45)
post(HV + 0.92, HV + 1.0, 0, 2.45)
post(HV + 0.03, HV + 0.92, 2.07, 2.15)
END = RADIUS - 0.12
post(END - 0.08, END + 0.06, 0, 2.45)
post(HV + 1.0, END - 0.08, 0, 0.09)
box(PARTITION, (-0.045, R0 - 0.06, 2.45), (0.045, END + 0.08, CEIL), W, WALL, solid=True)
V = list(np.linspace(HV + 1.0, END - 0.08, 4))
for v in V[1:-1]:
    post(v - 0.02, v + 0.02, 0.09, 2.45)
for v0, v1, z0 in [(a_, b_, 0.09) for a_, b_ in zip(V, V[1:])] + [(HV + 0.03, HV + 0.92, 2.15)]:
    q = [(0, v0, z0), (0, v1, z0), (0, v1, 2.45), (0, v0, 2.45)]
    g.face(q, (1, 0, 0), 'a51_glass', (215, 225, 225), uv=[(0.05, 0.95), (0.95, 0.95), (0.95, 0.05), (0.05, 0.05)])
    for points in (q, q[::-1]):
        g.collision.add_faces(np.array(points, float), np.array([(0, 1, 2), (0, 2, 3)]), 0)
meeting_door = p.door('portal', at(PARTITION, 0, HV), PARTITION, (-95, 95))

table(MEET, -0.55, 0.55, 10.05, 12.1, 0.74)
CHAIRS = [(-0.92, 10.6, (1, 0)), (-0.92, 11.65, (1, 0)), (0.92, 10.6, (-1, 0)), (0.92, 11.65, (-1, 0)), (0.0, 12.78, (0, -1))]
for u, v, look in CHAIRS:
    seat(MEET, 1721, u, v, look)
for u, v in ((-0.3, 10.55), (0.3, 11.65), (-0.28, 11.6), (0.02, 11.9)):
    box(MEET, (u - 0.11, v - 0.15, 0.74), (u + 0.11, v + 0.15, 0.747), W, (236, 234, 224))
cup(MEET, -0.38, 10.95, 0.74)
cup(MEET, 0.4, 11.55, 0.74, (60, 95, 130))
cup(MEET, 0.24, 11.95, 0.74, (170, 60, 45))
box(MEET, (-0.13, 11.2, 0.74), (0.13, 11.46, 0.79), STEEL, BLACK)     # the telephone for calls of the whole room
box(MEET, (-0.07, 11.27, 0.79), (0.07, 11.39, 0.81), STEEL, DARK)
# The flip chart on its easel.
FU, FV = -0.45, 8.62
box(MEET, (FU - 0.38, FV - 0.025, 0.86), (FU + 0.38, FV, 1.98), W, (200, 196, 188))
card(MEET, FU, FV + 0.004, 1.42, 0.7, 1.05, 'fv_flip', '+v')
box(MEET, (FU - 0.39, FV - 0.03, 1.97), (FU + 0.39, FV + 0.02, 2.01), STEEL, (120, 120, 126))
box(MEET, (FU - 0.34, FV, 0.86), (FU + 0.34, FV + 0.07, 0.885), STEEL, (120, 120, 126))
for u, colour in ((-0.14, (170, 35, 30)), (-0.02, (25, 45, 110))):
    frame(MEET).mesh.rod((FU + u, FV + 0.04, 0.897), (FU + u + 0.11, FV + 0.04, 0.897), 0.011, W, colour, sides=6)
for u0, u1 in ((FU - 0.36, FU - 0.44), (FU + 0.36, FU + 0.44)):
    frame(MEET).mesh.rod((u1, FV + 0.14, 0), (u0, FV - 0.03, 1.98), 0.015, STEEL, (120, 120, 126), sides=6)
frame(MEET).mesh.rod((FU, FV - 0.3, 0), (FU, FV - 0.04, 1.9), 0.015, STEEL, (120, 120, 126), sides=6)
frame(MEET).mesh.solid((FU - 0.44, FV - 0.3, 0), (FU + 0.44, FV + 0.14, 2.0))
plant(MEET, 2001, -1.75, 13.1)

frame(KITCHEN).note['seats'] = True  # the chairs may be in the space that the kitchen units keep free for people
for s in list(FRAMES.values()):
    s.mesh.make()
for s in list(GLASS.values()):
    s.mesh.make(glass=True)

# ---------------------------------------------------------------------------------------------------------------- people
h = life.Home(p)


def point(name, a, u, v):
    h.point(name, *at(a, u, v))


point('street', DESK, 0.0, A + 2.6)
point('entry', DESK, 0.0, 12.2)
point('east', DESK, -1.65, 11.2)     # past the desk towards the lifts
point('behind', DESK, 1.35, 11.3)
point('back', DESK, 1.35, 9.0)
point('west', KITCHEN, 0.55, 12.0)
point('counter', KITCHEN, 0.3, 9.9)
point('lifts', WAIT, -0.3, 9.6)
point('sofa', WAIT, 1.05, 12.35)
point('showcase', SHOW, 0.9, 9.6)
point('gallery', FOUNDERS, 0.3, 9.4)
point('meet out', PARTITION, 0.85, HV + 0.48)
point('meet in', PARTITION, -0.75, HV + 0.48)
point('meet table', MEET, -1.45, 10.0)
point('meet end', MEET, -1.45, 12.7)
h.link('street', 'entry', 'east', 'lifts', 'showcase', 'gallery', 'meet out', 'meet in', 'meet table', 'meet end')
h.link('entry', 'behind', 'back')
h.link('behind', 'west', 'counter')
h.link('east', 'sofa')


def spot(name, where, a, u, v, look, action, up=0.0):
    d = frame(a).point(look[0], look[1], 0) - frame(a).point(0, 0, 0)
    h.spot(name, where, at(a, u, v)[:2], tuple(d[:2]), action, FLOOR, up=up)


spot('desk', 'back', DESK, -0.22, 9.3, (0, 1), 'at_table', up=0.12)
spot('night', 'back', DESK, -0.22, 9.3, (0, 1), 'sit', up=0.12)
spot('sofa', 'sofa', WAIT, 0.5, A - 0.11 - 0.62, (0, -1), 'sit', up=0.08)
spot('coffee', 'counter', KITCHEN, 0.36, 9.45, (1, 0), 'stand')
spot('meeting', 'meet end', MEET, 0.0, 12.78, (0, -1), 'at_table', up=0.08)
spot('showcase', 'showcase', SHOW, 0.95, 11.3, (-1, 0), 'look')
spot('photos', 'gallery', FOUNDERS, 0.2, 9.1, (0, -1), 'look')
h.away(*at(DESK, -7.0, A + 9.0))
h.away(*at(DESK, 8.0, A + 8.0))
h.person(150, 'woman', {8: 'desk', 18: 'out'})                                   # the receptionist
h.person(71, 'man', {7: 'out', 19: 'night', 23: 'showcase', 1: 'night'})           # the guard of the night
h.person(170, 'man', {9: 'sofa', 12: 'out', 14: 'sofa', 16: 'out'})              # waits for an interview
h.person(187, 'man', {8: 'coffee', 10: 'meeting', 13: 'photos', 14: 'coffee', 15: 'meeting', 18: 'out'})

# ---------------------------------------------------------------------------------------------------------------- the zone
middle = -50                         # the box of the zone is turned to the middle of the arc
pts = np.array([at(a, u, v)[:2] for a in SIDES for u, v in ((-EDGE, A), (EDGE, A), (-CORE * T, CORE), (CORE * T, CORE))])
pts = pts @ sets.turn(middle - 90)[:2, :2].T   # as (u, v) of the side at that angle
low, high = pts.min(0) - 0.05, pts.max(0) + 0.05
centre = p.world(at(middle, *((low + high) / 2)))[0]
size = high - low
p.ini = '''[Indoor.FosterValley]
Box=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
Rotation=%.2f
Name=SVCUNT
Sky=12
Windows=1
''' % (centre[0] - size[0] / 2, centre[1] - size[1] / 2, B.position[2] + FLOOR - 0.2,
       centre[0] + size[0] / 2, centre[1] + size[1] / 2, B.position[2] + FLOOR + CEIL + 0.2, (middle - 90) % 180)

# ---------------------------------------------------------------------------------------------------------------- what must work
world = lambda a, u, v, z=0.0: p.world(at(a, u, v, z))[0]
p.street = world(DESK, 0.0, A + 2.0, 0.1)
p.goals = {name: world(a, u, v, 0.2) for name, a, u, v in (
    ('before the desk', DESK, 0.0, 11.6), ('behind the desk', DESK, 0.4, 9.2), ('at the coffee machine', KITCHEN, 0.35, 9.6),
    ('at the kitchen table', KITCHEN, 0.3, 11.4), ('at the lifts', WAIT, 0.0, 9.0), ('in front of the sofa', WAIT, 0.95, 12.0),
    ('at the show case', SHOW, 1.0, 11.45), ('at the stair door', SHOW, 0.55, 8.7), ('at the pictures', FOUNDERS, 0.0, 9.0),
    ('in the meeting room', MEET, -1.3, 10.0), ('at the far side of the table', MEET, 1.3, 9.8), ('inside the second door', KITCHEN, 0.0, 12.6))}
EYES = [world(a, u, v, 1.65) for a, u, v in ((DESK, 0, 12.6), (KITCHEN, 0, 12.4), (KITCHEN, 0, 9.3), (DESK, 0, 8.8), (WAIT, -1.2, 10.4),
                                             (SHOW, 0.8, 9.4), (FOUNDERS, 0.2, 10.4), (MEET, -1.0, 9.6), (MEET, 0.9, 13.0),
                                             (FOUNDERS, 0.0, 12.9), (WAIT, 1.2, 13.0), (SHOW, 0.0, 13.0))]


# ---------------------------------------------------------------------------------------------------------------- pictures
def shot(eye, target, fov=85, size=(1600, 1000), **kw):
    """eye and target: (side, u, v, z)."""
    return scene.picture(p.things(), world(*eye), world(*target), size, fov, **kw)


VIEWS = {
    'outside_east': ((SHOW, 0, 33, 1.8), (SHOW, 0, 13, 2.0), 62),
    'outside_doors': ((DESK, 1.0, 23, 1.7), (DESK, 0, 13, 1.4), 70),
    'entrance': ((DESK, 0.3, 13.4, 1.65), (DESK, -0.1, 9.0, 1.1), 90),
    'receptionist': ((DESK, 0.9, 8.3, 1.75), (DESK, -0.6, 10.4, 0.8), 90),
    'kitchen': ((DESK, 1.2, 10.8, 1.75), (KITCHEN, 1.0, 10.8, 1.0), 85),
    'notes': ((KITCHEN, -0.2, 10.6, 1.6), (KITCHEN, 2.0, 10.0, 1.4), 78),
    'waiting': ((WAIT, -0.5, 8.4, 1.8), (WAIT, 0.2, 13.0, 0.8), 85),
    'lifts': ((WAIT, 0.3, 12.3, 1.55), (WAIT, 0.0, 8.0, 1.2), 85),
    'showcase': ((WAIT, -0.6, 10.3, 1.6), (SHOW, 0.0, 11.4, 1.0), 70),
    'stair': ((SHOW, -0.2, 10.7, 1.6), (SHOW, -0.1, 8.0, 1.3), 80),
    'founders': ((FOUNDERS, 0.1, 10.4, 1.6), (FOUNDERS, 0.0, 8.0, 1.45), 80),
    'meeting_door': ((SHOW, -0.5, 10.6, 1.65), (MEET, 0.0, 9.6, 1.0), 80),
    'meeting': ((MEET, 0.9, 13.4, 2.1), (MEET, -0.3, 9.0, 0.9), 90),
    'meeting_in': ((MEET, -1.2, 8.7, 1.9), (MEET, 0.4, 12.6, 0.7), 90),
    'along': ((FOUNDERS, -0.6, 12.6, 1.8), (KITCHEN, 0.0, 11.0, 1.0), 90),
}

if __name__ == '__main__':
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name)
    if 'views' in sys.argv:
        for name, (eye, target, fov) in VIEWS.items():
            if len(sys.argv) < 3 or name in sys.argv:
                shot(eye, target, fov).save(os.path.join(out, 'tmp', name + '.png'))
    elif 'plan' in sys.argv:
        cut = B.position[2] + FLOOR + 2.0
        for name, a, v, high, fov, size in (('plan', -50, 11.0, 24, 62, (1600, 1600)), ('plan_meet', MEET, 10.9, 6.5, 62, (1200, 1400)),
                                            ('plan_desk', -90, 11.0, 8.5, 70, (1600, 1100))):
            target = world(a, 0, v, 0)
            scene.picture(p.things(), target + (0, 0, high), target, size, fov, swings=p, cut=cut, up=(0, 1, 0)).save(
                os.path.join(out, 'tmp', name + '.png'))
    elif 'progress' in sys.argv:
        shot((DESK, 0.6, 13.3, 1.75), (WAIT, -0.3, 10.0, 1.0), 95, (1600, 900)).save(os.path.join(out, 'progress.png'))
    else:
        problems = p.check(EYES) + checks.inside_out(p.building, p.original)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
        print(p.ini)
