"""The "Belle Maitresse" barber shop and beauty salon of Angel Pine, with the room BARBERS of the game."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import dff
import music
import scene
import pictures
from place import Place, bend
import sets
import people as people_

p = Place('BarberAngelPine', 'wtown_bits2_05', (-2150, -2360), 12180, shared=True, after='SheriffAngelPine')

# 1. The room as it is in the game: interior 2, floor at 1000.8. Its entrance has a porch with stairs and a window bay that stick
#    out 1.1 m in front of the door wall. Neither fits behind the flat shop front: the porch goes and the bay is pushed flat,
#    so that its curtained window becomes a window in the door wall.
room = p.interior(411.6, -18, 1002, 16, 2)
FLOOR, WALL = 1000.8, -23.43  # the floor, and the inner face of the wall with the door
room = [t for t in room if t.name != 'int_barbera07']  # only the see-through mirror pane, replaced below


def flatten(v):
    v = np.array(v, float)
    bay = (v[:, 0] > 412.6) & (v[:, 1] < WALL)
    v[bay, 1] = WALL + (v[bay, 1] - WALL) * 0.03
    return v


def interior_frame(thing):
    return dict(rows=thing.rows.T, origin=-thing.position @ thing.rows.T)


for i, thing in enumerate(room):
    if thing.name in ('int_barbera12', 'int_barbera08'):
        if thing.name == 'int_barbera12':
            thing.parts = [q.keep([f for f in range(len(q.t)) if q.texture(f) != 'sw_door07']) for q in thing.parts]
        thing.parts = [cut.part(q, (400, -40, 990), (412.61, WALL - 0.01, 1010), **interior_frame(thing)) for q in thing.parts]
        thing.collision = thing.collision and cut.collision(thing.collision, (400, -40, FLOOR - 0.5), (412.61, WALL - 0.01, 1010), **interior_frame(thing))
        room[i] = bend(thing, flatten)


def inside(thing, part, test):
    """One boolean for each face: do all its corners pass the test? The test gets points of the interior."""
    return test(part.v @ thing.rows + thing.position)[part.t].all(1)


for thing in room:
    if thing.name != 'int_barbera12':
        continue
    for k, q in enumerate(thing.parts):
        # The curtained windows of the bay go: the front of the shop has a closed wall there. Plain wall closes the place below.
        q = thing.parts[k] = q.keep(np.where(~inside(thing, q, lambda v: (v[:, 0] > 412.55) & (v[:, 1] < WALL + 0.005)))[0])
        # The game lights the beauty corner far darker than the shop. It gets light of its own.
        dark = np.unique(q.t[inside(thing, q, lambda v: (v[:, 0] > 413.0) & (v[:, 1] > -13.8))])
        for colours, least in ((q.day, (125, 116, 100)), (q.night, (115, 105, 90))):
            colours[dark, :3] = np.maximum(colours[dark, :3], least).astype(colours.dtype)
# The new front wall leaves 2 cm of the first picture beside the till, which looks like a swallowed notice. We take it away.
for thing in room:
    thing.parts = [q.keep([f for f in range(len(q.t)) if q.texture(f) != 'barberspic1']) for q in thing.parts]
p.room = []

# 2. The painted gate of the shop front is in a recess of 0.5 m. The door of the room goes there, without a turn: the door wall of
#    the room is 0.33 m behind the back of the recess. The floor is level with the floor of the recess, 15 cm above the sidewalk.
DOOR_X, FLOOR_LOCAL, WALL_LOCAL = -18.1, -3.46, -23.74
moved = p.put(room, 0, (411.64, WALL, FLOOR), (DOOR_X, WALL_LOCAL, FLOOR_LOCAL))
shell = next(t for t in moved if t.name == 'int_barbera12')
SHELL_AND_PICTURES = [t for t in moved if t.name in ('int_barbera12', 'int_barbera08')]  # p.model renames them later
OFFSET = np.array((DOOR_X - 411.64, WALL_LOCAL - WALL, FLOOR_LOCAL - FLOOR))  # local = interior + OFFSET
L = lambda v: np.asarray(v, float) + OFFSET
F = FLOOR


def light_of(part, texture):
    faces = part.t[part.mat == [m['texture'] for m in part.materials].index(texture)]
    return tuple(tuple(np.median(a[faces.ravel()], axis=0).astype(np.uint8)) for a in (part.day, part.night))


day, night = light_of(next(t for t in moved if t.name == 'int_barbera01').parts[0], 'barbersfurn1')

# 3. Textures: copies from the room, and papers that we draw. The town, the phone number and the barber Reece are of the game.
LEATHER, TOWEL, DARK = 'barberschr6', 'barberschr3', 'cj_wood_dark'
for name in (LEATHER, TOWEL, DARK, 'barbersmir1'):
    p.texture(name, like=('genintintbarbera', name))


def plain(name, colour, bands=()):
    """A small texture of one colour with a little grain. bands: how light each upright band is, for shiny metal."""
    rng = np.random.default_rng(len(name))
    shade = np.interp(np.linspace(0, 1, 64), np.linspace(0, 1, len(bands)), bands) if bands else np.ones(64)
    a = np.array(colour, float) * shade[None, :, None] + rng.normal(0, 2.5, (64, 64, 1))
    p.texture(name, Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA'), plain=True)


def font(size, name='arialbd.ttf'):
    return ImageFont.truetype('C:/Windows/Fonts/' + name, size)


def paper(name, width, height, colour, lines):
    """A worn paper with centred lines of (text, size, colour, font file)."""
    rng = np.random.default_rng(len(name))
    stain = np.asarray(Image.fromarray(rng.integers(0, 255, (8, 8), np.uint8)).resize((width, height), Image.BICUBIC), float)
    a = np.array(colour, float) + ((stain - 128) * 0.12)[..., None] + rng.normal(0, 3, (height, width, 1))
    a[:3] *= 0.7
    a[-3:] *= 0.7
    a[:, :3] *= 0.7
    a[:, -3:] *= 0.7
    image = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(image)
    y = 8
    for text, size, ink, face in lines:
        f = font(size, face)
        assert d.textlength(text, font=f) <= 0.9 * width, 'does not fit on %s: %s' % (name, text)
        d.text(((width - d.textlength(text, font=f)) / 2, y), text, font=f, fill=ink)
        y += int(size * 1.25)
    for x in (10, width - 16):  # tape
        d.rectangle((x - 6, 0, x + 12, 10), fill=(196, 180, 130))
    p.texture(name, image.convert('RGBA'))


plain('bm_chrome', (170, 172, 176), (0.55, 1.0, 1.35, 0.8, 0.6, 1.05, 0.7))
plain('bm_plastic', (214, 196, 164), (0.85, 1.05, 1.1, 1.0, 0.9))
# The covers of two magazines of the game, without the spine beside them.
for name, cover, right in (('bm_mag1', 'gb_magazine01', 0.79), ('bm_mag2', 'gb_magazine02', 0.87)):
    p.texture(name, pictures.crop('gb_magazines01', cover, (0, 0, right, 1), (256, 256)))
RED, BLUE, INK = (140, 30, 30), (25, 60, 110), (35, 30, 28)
paper('bm_hours', 256, 256, (214, 222, 214), [
    ('OPENING HOURS', 26, BLUE, 'arialbd.ttf'), ('Monday .......... closed', 17, INK, 'arial.ttf'),
    ('Tuesday to Friday  9 - 6', 17, INK, 'arial.ttf'), ('Saturday  8 - 4', 17, INK, 'arial.ttf'), ('Sunday .......... church', 17, INK, 'arial.ttf'),
    ('No appointment needed', 17, RED, 'ariali.ttf')])
paper('bm_prices', 256, 256, (222, 210, 170), [
    ('BELLE MAITRESSE', 24, RED, 'arialbd.ttf'), ('Beauty Salon & Barber', 17, INK, 'ariali.ttf'),
    ('HAIRCUTS', 20, BLUE, 'arialbd.ttf'), ('Fade ......... ask in the chair', 14, INK, 'arial.ttf'),
    ('Flat top, Afro, Cornrows', 14, INK, 'arial.ttf'), ('Jheri curl', 14, INK, 'arial.ttf'),
    ('LADIES', 20, BLUE, 'arialbd.ttf'), ('Wash & set ............ $12', 14, INK, 'arial.ttf'), ('Perm ....................... $25', 14, INK, 'arial.ttf'),
    ('CASH ONLY', 13, RED, 'arialbd.ttf')])
paper('bm_notice', 256, 256, (232, 228, 214), [
    ('NOTICE', 30, RED, 'arialbd.ttf'), ('We do NOT repair', 20, INK, 'arialbd.ttf'), ('haircuts from Reece\'s', 20, INK, 'arialbd.ttf'),
    ('in Idlewood.', 20, INK, 'arialbd.ttf'), ('', 12, INK, 'arial.ttf'), ('No food or drink', 15, INK, 'arial.ttf'),
    ('in the chairs, please.', 15, INK, 'arial.ttf'), ('', 12, INK, 'arial.ttf'), ('- The Management', 17, BLUE, 'ariali.ttf')])
paper('bm_nails', 256, 256, (210, 226, 224), [
    ('NAILS', 44, (150, 40, 80), 'arialbd.ttf'), ('Manicure  $6', 24, (40, 40, 45), 'arialbd.ttf'),
    ('Pedicure  $9', 24, (40, 40, 45), 'arialbd.ttf'), ('Fridays and Saturdays', 18, (40, 40, 45), 'ariali.ttf')])
paper('bm_perm', 256, 256, (190, 90, 120), [
    ('THE BIG', 30, (250, 240, 200), 'impact.ttf'), ('PERM', 76, (250, 240, 200), 'impact.ttf'), ('OF 1992', 30, (250, 240, 200), 'impact.ttf'),
    ('Soft curls, big volume', 18, INK, 'arialbd.ttf'), ('Ask at the wash basin', 16, INK, 'ariali.ttf')])


# 4. Things that we make. Each shape is in the coordinates of the room of the game.
class Model:
    """Faces with a texture each, and boxes for collision. Becomes one model."""

    def __init__(self):
        self.faces, self.boxes = {}, []

    def quad(self, corners, texture, uv=(0, 0, 1, 1), tint=1.0):
        """Corners counter-clockwise as seen from the front: bottom left, bottom right, top right, top left."""
        v = L(corners)
        n = np.cross(v[1] - v[0], v[2] - v[0])
        if np.linalg.norm(n) < 1e-9:
            n = np.cross(v[2] - v[0], v[3] - v[0])
        u0, v0, u1, v1 = uv
        shade = lambda c: np.tile(np.r_[np.clip(np.array(c[:3], float) * tint, 0, 255), 255].astype(np.uint8), (4, 1))
        self.faces.setdefault(texture, []).append((v, [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], n / np.linalg.norm(n), shade(day), shade(night)))

    def box(self, low, high, texture, uv=(0, 0, 1, 1), tint=1.0, solid=False):
        (a, b, c), (d, e, f) = low, high
        for corners in (((a, b, c), (d, b, c), (d, b, f), (a, b, f)), ((d, e, c), (a, e, c), (a, e, f), (d, e, f)),
                        ((a, e, c), (a, b, c), (a, b, f), (a, e, f)), ((d, b, c), (d, e, c), (d, e, f), (d, b, f)),
                        ((a, b, f), (d, b, f), (d, e, f), (a, e, f)), ((a, e, c), (d, e, c), (d, b, c), (a, b, c))):
            self.quad(corners, texture, uv, tint)
        if solid:
            self.boxes.append((low, high))

    def turned(self, centre, profile, texture, sides=12, uv=(0, 0, 1, 1), tint=1.0, inside=False, arc=(0.0, 1.0)):
        """A round shape around an upright axis. profile: (radius, height) from the bottom up. arc: the part of the circle, from east, 0 to 1."""
        x, y = centre
        for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
            for i in range(sides):
                a, b = (2 * math.pi * (arc[0] + (arc[1] - arc[0]) * j / sides) for j in (i, i + 1))
                c = [(x + r0 * math.cos(a), y + r0 * math.sin(a), z0), (x + r0 * math.cos(b), y + r0 * math.sin(b), z0),
                     (x + r1 * math.cos(b), y + r1 * math.sin(b), z1), (x + r1 * math.cos(a), y + r1 * math.sin(a), z1)]
                self.quad(c, texture, uv, tint)
                if inside:
                    self.quad(c[::-1], texture, uv, tint * 0.45)

    def make(self):
        parts = []
        for texture, faces in self.faces.items():
            n = len(faces)
            t = np.vstack([np.array([(0, 1, 2), (0, 2, 3)]) + 4 * i for i in range(n)])
            parts.append(dff.Part(np.vstack([f[0] for f in faces]), t, np.zeros(len(t), int), [dff.material(texture)],
                                  np.vstack([f[1] for f in faces]), np.repeat([f[2] for f in faces], 4, 0),
                                  np.vstack([f[3] for f in faces]), np.vstack([f[4] for f in faces]), flags=shell.parts[0].flags))
            parts[-1].render = shell.parts[0].render
        c = col.Collision('new', 0)
        material = int(shell.collision.mat[0])
        for low, high in self.boxes:
            corners = L([[(low, high)[i][0], (low, high)[j][1], (low, high)[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)])
            for a, b, d, e in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
                c.add_faces(corners, [(a, b, d), (a, d, e)], material)
        return p.make(parts, (0, 0, 0), c)


chrome_uv, leather_uv, towel_uv = (0, 0, 1, 1), (0.05, 0.55, 0.45, 0.95), (0.35, 0.2, 0.65, 0.6)
corner = Model()


def dryer(y):
    """A chair with a hood dryer, its back against the east wall of the back corner."""
    corner.turned((415.05, y), ((0.27, F + 0.005), (0.25, F + 0.04), (0.05, F + 0.09), (0.05, F + 0.38)), 'bm_chrome', 10)
    corner.box((414.72, y - 0.28, F + 0.38), (415.30, y + 0.28, F + 0.50), LEATHER, leather_uv, solid=True)
    corner.box((415.26, y - 0.26, F + 0.50), (415.38, y + 0.26, F + 1.02), LEATHER, leather_uv, solid=True)
    for side in (-0.33, 0.28):
        corner.box((414.82, y + side, F + 0.66), (415.30, y + side + 0.05, F + 0.71), DARK)
        corner.box((414.86, y + side + 0.01, F + 0.45), (414.90, y + side + 0.04, F + 0.66), 'bm_chrome', chrome_uv)
    corner.box((415.40, y - 0.03, F + 0.45), (415.46, y + 0.03, F + 1.55), 'bm_chrome', chrome_uv)
    corner.box((415.20, y - 0.03, F + 1.55), (415.46, y + 0.03, F + 1.61), 'bm_chrome', chrome_uv)
    corner.turned((415.10, y), ((0.25, F + 1.28), (0.27, F + 1.40), (0.24, F + 1.52), (0.16, F + 1.61), (0.02, F + 1.64)),
                  'bm_plastic', 12, inside=True)
    corner.turned((415.10, y), ((0.255, F + 1.27), (0.262, F + 1.31)), 'bm_chrome', 12, tint=1.2)
    corner.box((415.38, y - 0.30, F), (415.54, y + 0.30, F + 0.02), DARK)


dryer(-11.55)
dryer(-10.55)
# The wash basin on its pedestal at the far end of the back corner, with a tap, and the chair in front of it.
corner.turned((414.30, -10.02), ((0.17, F + 0.005), (0.07, F + 0.10), (0.09, F + 0.72), (0.22, F + 0.82), (0.29, F + 1.00)), 'bm_plastic', 12, tint=1.25)
corner.turned((414.30, -10.02), ((0.05, F + 0.90), (0.22, F + 0.93), (0.29, F + 1.0)), 'bm_plastic', 12, tint=1.1, inside=True)
corner.box((414.27, -9.76, F + 0.98), (414.33, -9.70, F + 1.16), 'bm_chrome', chrome_uv)
corner.box((414.27, -9.92, F + 1.12), (414.33, -9.76, F + 1.16), 'bm_chrome', chrome_uv)
corner.boxes.append(((414.0, -10.32, F), (414.6, -9.72, F + 1.0)))
corner.box((414.02, -11.05, F + 0.42), (414.58, -10.45, F + 0.54), LEATHER, leather_uv, solid=True)
corner.box((414.02, -10.45, F + 0.50), (414.58, -10.33, F + 0.86), LEATHER, leather_uv, solid=True)
corner.turned((414.30, -10.75), ((0.22, F + 0.005), (0.05, F + 0.08), (0.05, F + 0.42)), 'bm_chrome', 10)
# Two shelves with folded towels beside the basin, on the end wall, and a laundry basket below them.
for z in (F + 1.35, F + 1.75):
    corner.box((414.80, -9.62, z), (415.50, -9.33, z + 0.035), DARK)
    for x, n in ((414.85, 3), (415.19, 2)):
        for k in range(n):
            corner.box((x, -9.60, z + 0.035 + k * 0.075), (x + 0.27, -9.36, z + 0.104 + k * 0.075), TOWEL, towel_uv, 1.15 - 0.1 * (k % 2))
corner.turned((415.25, -9.62), ((0.17, F + 0.005), (0.21, F + 0.45)), DARK, 9, (0, 0, 0.5, 0.5), 1.8, inside=True)
corner.turned((415.25, -9.62), ((0.19, F + 0.33), (0.08, F + 0.44), (0.01, F + 0.45)), TOWEL, 9, towel_uv)
corner.boxes.append(((415.05, -9.83, F), (415.46, -9.42, F + 0.45)))
corner.make()
# A small table with old magazines between the waiting chairs and the door.
table = Model()
table.box((410.68, -19.55, F + 0.50), (411.30, -18.75, F + 0.55), DARK, tint=1.8, solid=True)
for x in (410.72, 411.22):
    for y in (-19.51, -18.83):
        table.box((x, y, F), (x + 0.04, y + 0.04, F + 0.50), 'bm_chrome')
for name, x, y, a, z in (('bm_mag1', 410.95, -19.28, 0.3, 0.556), ('bm_mag2', 411.02, -19.02, -0.45, 0.562), ('bm_mag2', 410.92, -19.33, 1.2, 0.553)):
    u, v = np.array((math.cos(a), math.sin(a))) * 0.11, np.array((-math.sin(a), math.cos(a))) * 0.15
    table.quad([(*(np.array((x, y)) + q), F + z) for q in (-u - v, u - v, u + v, -u + v)], name, tint=1.2)
# A shelf on the wall above the table, for the radio.
SHELF = F + 1.36
table.box((410.63, -19.63, SHELF - 0.03), (410.90, -18.71, SHELF), DARK, tint=1.8, solid=True)
for y in (-19.5, -18.87):
    table.box((410.63, y, SHELF - 0.17), (410.66, y + 0.03, SHELF - 0.03), 'bm_chrome')
    table.box((410.63, y, SHELF - 0.06), (410.85, y + 0.03, SHELF - 0.03), 'bm_chrome')
# The plants of the game have no collision of their own.
for x, y in ((415.05, -13.45), (410.98, -15.0)):
    table.boxes.append(((x - 0.3, y - 0.3, F), (x + 0.3, y + 0.3, F + 1.0)))
table.make()

# Cut hair on the floor around the barber chairs, and the papers on the walls. No collision.
flat = Model()
rng = np.random.default_rng(7)
for cy, amount in ((-20.8, 50), (-18.75, 130), (-16.7, 30)):
    for _ in range(amount):
        x, y = rng.normal(413.25, 0.33), rng.normal(cy, 0.36)
        a, long, wide = rng.uniform(0, math.pi), rng.uniform(0.03, 0.09), rng.uniform(0.006, 0.016)
        d, e = np.array((math.cos(a), math.sin(a))) * long / 2, np.array((-math.sin(a), math.cos(a))) * wide / 2
        z = F + 0.004 + rng.uniform(0, 0.002)
        flat.quad([(*(np.array((x, y)) + s), z) for s in (-d - e, d - e, d + e, -d + e)], DARK, (0.1, 0.1, 0.4, 0.4), 0.5)
# West wall, between the door and the waiting chairs: seen from the room, left is south.
flat.quad([(410.645, -21.25, F + 1.25), (410.645, -20.45, F + 1.25), (410.645, -20.45, F + 2.05), (410.645, -21.25, F + 2.05)], 'bm_prices', tint=1.25)
# The door wall between the till and the door, where the windows of the bay were: seen from the room, left is east.
flat.quad([(414.3, WALL + 0.012, F + 1.3), (413.5, WALL + 0.012, F + 1.3), (413.5, WALL + 0.012, F + 2.1), (414.3, WALL + 0.012, F + 2.1)], 'bm_hours', tint=1.25)
# The end of the north part of the room, west of the back corner: seen from the south, left is west.
flat.quad([(411.25, -12.345, F + 1.35), (412.15, -12.345, F + 1.35), (412.15, -12.345, F + 2.25), (411.25, -12.345, F + 2.25)], 'bm_notice', tint=1.25)
# West wall of the beauty corner, which was bare: seen from the corner.
flat.quad([(413.115, -11.9, F + 1.35), (413.115, -11.0, F + 1.35), (413.115, -11.0, F + 2.25), (413.115, -11.9, F + 2.25)], 'bm_nails', tint=1.4)
# East wall of the back corner, between the two dryers: seen from the room, left is north.
flat.quad([(415.545, -10.68, F + 1.85), (415.545, -11.43, F + 1.85), (415.545, -11.43, F + 2.6), (415.545, -10.68, F + 2.6)], 'bm_perm', tint=1.25)
flat.make()

# 5. The mirrors: the openings of the east wall get a pane behind them, or the sky is visible. Open San Andreas draws the mirror.
pane = Model()
pane.quad([(415.66, -14.36, F + 0.02), (415.66, -22.52, F + 0.02), (415.66, -22.52, F + 2.65), (415.66, -14.36, F + 2.65)],
          'barbersmir1', (0, 0, 3, 1), 0.9)
# The texture of the mirror is see-through, so a solid face stands behind it.
pane.quad([(415.69, -14.36, F + 0.02), (415.69, -22.52, F + 0.02), (415.69, -22.52, F + 2.65), (415.69, -14.36, F + 2.65)],
          'bm_chrome', (0, 0, 1, 1), 0.7)
# A metal frame from the edge of each opening of the wall to the pane, so that no thin gap is left around it.
x0, x1, north, south, low_z, high_z = 415.636, 415.69, -14.479, -22.443, F + 0.968, F + 2.393
for side in ([(x0, north, low_z), (x1, north, low_z), (x1, north, high_z), (x0, north, high_z)],
             [(x1, south, low_z), (x0, south, low_z), (x0, south, high_z), (x1, south, high_z)],
             [(x0, south, low_z), (x1, south, low_z), (x1, north, low_z), (x0, north, low_z)],
             [(x0, north, high_z), (x1, north, high_z), (x1, south, high_z), (x0, south, high_z)]):
    pane.quad(side, 'bm_chrome', (0, 0, 1, 1), 0.7)
pane.make()


# 6. Things of the game that a shop like this has.
def stand(number, at, rows=None):
    """Put a model of the game with its lowest point, in the middle of its footprint, at an interior point."""
    thing = p.add(number, (0, 0, 0))
    thing.rows = thing.rows if rows is None else rows
    v = np.vstack([q.v for q in thing.parts]) @ thing.rows
    thing.position = p.world(L(at))[0] - ((v.min(0) + v.max(0)) / 2 * (1, 1, 0) + (0, 0, v[:, 2].min()))


stand(2241, (415.05, -13.45, F))  # a large plant in the corner behind the partition
stand(2241, (410.98, -15.0, F))
stand(2712, (410.95, -12.65, F))  # mop and bucket in the north corner
stand(2713, (411.35, -12.65, F))
# The radio of the barber, which looks into the room. People talk on his station all day.
stand(2102, (410.78, -19.17, SHELF), np.array(((0, 1, 0), (-1, 0, 0), (0, 0, 1.0))) @ p.building.rows)
music.add(p, 'radio', L((410.89, -19.17, SHELF + 0.13)), 'WCTR', hours=(8, 19), volume=0.4, reach=11)

# The door wall: the room has a doorway of 1.53 m, the new one is 1.44 m. Narrow strips close the difference.
DOOR_LOW, DOOR_HIGH = 410.92, 412.36
wood = ('barbers_wall2', lambda c: np.stack([c[:, 0] * 0.4 + c[:, 1] * 0.4, -c[:, 2] * 0.5], 1))
for x0, x1, z0, z1 in ((410.86, DOOR_LOW, F, F + 2.52), (DOOR_HIGH, 412.42, F, F + 2.52), (410.86, 412.42, F + 2.47, F + 2.53)):
    p.close_wall(shell, L((x0, 0, z0))[[0, 2]], L((x1, 0, z1))[[0, 2]], 1, WALL_LOCAL - 0.002, 1, wood)
# The wall in the place of the bay: wood below and under the ceiling, paper between, as on the rest of the door wall.
panel = ('barbers_wall2', lambda c: np.stack([-0.64 * (c[:, 0] - OFFSET[0]), 3.0 - (c[:, 2] - OFFSET[2] - F) / 0.97], 1))
cornice = ('barbers_wall2', lambda c: np.stack([-0.64 * (c[:, 0] - OFFSET[0]), 2.0 + (c[:, 2] - OFFSET[2] - 1004.4) / 0.68], 1))
paper_ = ('barbers_wall1', lambda c: np.stack([0.27 + 0.73 * (c[:, 2] - OFFSET[2] - 1001.77) / 2.63, -0.5 * (c[:, 0] - OFFSET[0])], 1))
for z0, z1, like in ((F, 1001.77, panel), (1001.77, 1004.4, paper_), (1004.4, 1005.08, cornice)):
    p.close_wall(shell, L((412.55, 0, z0))[[0, 2]], L((415.6, 0, z1))[[0, 2]], 1, WALL_LOCAL - 0.001, 1, like)    # a little over the old wall
for thing in moved:
    lamps = any(len(dff.effect_points(q)) for q in thing.parts)
    if lamps:
        for q in thing.parts:
            q.extension = dff.hide_glow_behind_walls(q)
    # Furniture that the game only shows from 20 or 30 m would appear late, seen through the door and the window.
    if lamps or thing.name in ('int_barbera12', 'int_barbera08', 'int_barbera05', 'int_barbera01', 'int_barbera02'):
        p.model(thing)

# 7. The shop window. The painted shutter of the front is beside the room, so the room gets a small bay there, where people wait at
#    the window. The shutter is half up: glass below, the painted shutter above.
BAY = (408.12, 410.62, -23.43, -21.45, F + 2.75)  # west, east, window wall, back wall, ceiling
WEST, EAST, FRONT, DEEP, TOP = BAY
for name in ('barbers_wall1', 'barbers_wall2', 'barbersflr1', 'ceilingtile1_128'):
    p.texture(name, like=('int_cutbar3', name))
WINDOW = ((-21.50, -24.16, -2.68), (-19.17, WALL_LOCAL, -0.80))  # building frame, from the painted front to the bay
opening_low, opening_high = L((410.55, FRONT + 0.01, F + 0.02)), L((410.68, DEEP, TOP))
for thing in SHELL_AND_PICTURES:
        thing.parts = [cut.part(q, opening_low, opening_high, **p.in_building(thing)) for q in thing.parts]
        thing.collision = thing.collision and cut.collision(thing.collision, opening_low, opening_high, **p.in_building(thing))
bay = Model()
hole = (WINDOW[0][0] - OFFSET[0], WINDOW[1][0] - OFFSET[0], WINDOW[0][2] - OFFSET[2], WINDOW[1][2] - OFFSET[2])


def wall(a, b, z0, z1):
    """A wall of the bay from point a to b, seen with a on the left, in the textures of the room."""
    long = math.dist(a, b)
    for low, high, texture, v in ((F, F + 0.97, 'barbers_wall2', lambda z: 3 - (z - F) / 0.97), (F + 0.97, TOP, 'barbers_wall1', lambda z: 3 - (z - F - 0.97) * 0.29)):
        c, d = max(low, z0), min(high, z1)
        c -= 0.006 if c == F else 0  # a little past the floor, so that no thin line of light is left at the foot of the wall
        if d - c > 1e-3:
            bay.quad([(*a, c), (*b, c), (*b, d), (*a, d)], texture, (0, v(d), long * 0.5, v(c)))


wall((WEST, FRONT), (WEST, DEEP), F, TOP)
wall((WEST, DEEP), (EAST, DEEP), F, TOP)
wall((EAST, DEEP), (EAST + 0.002, DEEP + 0.002), F, TOP)
wall((hole[0], FRONT), (WEST, FRONT), F, TOP)
wall((EAST + 0.04, FRONT - 0.002), (hole[1] - 0.015, FRONT - 0.002), F, TOP)
wall((hole[1], FRONT), (hole[0], FRONT), F, hole[2])
wall((hole[1], FRONT), (hole[0], FRONT), hole[3], TOP)
bay.quad([(WEST, FRONT, F - 0.002), (EAST + 0.05, FRONT, F - 0.002), (EAST + 0.05, DEEP, F - 0.002), (WEST, DEEP, F - 0.002)], 'barbersflr1',
         (0, 0, (EAST - WEST) * 0.58, (DEEP - FRONT) * 0.74))
bay.quad([(WEST, DEEP, TOP), (EAST + 0.01, DEEP, TOP), (EAST + 0.01, FRONT, TOP), (WEST, FRONT, TOP)], 'ceilingtile1_128',
         (0, 0, (EAST - WEST) * 0.81, (DEEP - FRONT) * 0.81))
# The edge of the opening in the west wall of the room.
bay.box((410.60, DEEP, F), (410.66, DEEP + 0.05, TOP), DARK, tint=1.6)
bay.box((410.60, FRONT, TOP), (410.66, DEEP + 0.05, TOP + 0.06), DARK, tint=1.6)
# The window frame, the sill inside, and two wigs on stands.
for x0, x1, z0, z1 in ((hole[0], hole[1], hole[2], hole[2] + 0.05), (hole[0], hole[1], hole[3] - 0.05, hole[3]),
                       (hole[0], hole[0] + 0.05, hole[2], hole[3]), (hole[1] - 0.05, hole[1], hole[2], hole[3]),
                       ((hole[0] + hole[1]) / 2 - 0.025, (hole[0] + hole[1]) / 2 + 0.025, hole[2], hole[3])):
    out = lambda v, edge, step: v + step if abs(v - edge) < 1e-6 else v  # into the wall, past the face that it touches
    bay.box((out(x0, hole[0], -0.02), FRONT - 0.34, out(z0, hole[2], -0.02)), (out(x1, hole[1], 0.02), FRONT - 0.28, out(z1, hole[3], 0.02)),
            'bm_chrome', tint=0.8)
sill = hole[2] + 0.02
bay.box((hole[0] - 0.05, FRONT - 0.02, sill - 0.05), (hole[1] + 0.05, FRONT + 0.26, sill), DARK, tint=2.0, solid=True)
for x, hair_colour in ((hole[0] + 0.45, (LEATHER, 1.6)), (hole[1] - 0.45, (DARK, 0.9))):
    at = (x, FRONT + 0.11)
    bay.turned(at, ((0.09, sill), (0.035, sill + 0.03), (0.035, sill + 0.11), (0.06, sill + 0.15), (0.08, sill + 0.24), (0.075, sill + 0.31),
                    (0.04, sill + 0.36), (0.004, sill + 0.37)), 'bm_plastic', 12, tint=1.15)
    cap = ((0.092, sill + 0.30), (0.10, sill + 0.34), (0.085, sill + 0.39), (0.05, sill + 0.42), (0.004, sill + 0.43))
    bay.turned(at, cap, hair_colour[0], 12, (0.1, 0.55, 0.4, 0.9), hair_colour[1], inside=True)
    # The hair falls to the shoulders at the sides and the back.
    bay.turned(at, ((0.12, sill + 0.11), (0.115, sill + 0.20), (0.092, sill + 0.30)), hair_colour[0], 12, (0.1, 0.55, 0.4, 0.9), hair_colour[1],
               inside=True, arc=(-0.12, 0.62))
# Collision: the walls, the floor and the glass.
for low, high in (((WEST - 0.08, FRONT, F), (WEST, DEEP + 0.08, TOP)), ((WEST, DEEP, F), (EAST, DEEP + 0.08, TOP)),
                  ((WEST, FRONT, F - 0.1), (EAST, DEEP, F)), ((WEST, FRONT - 0.34, F), (hole[1], FRONT - 0.28, TOP))):
    bay.boxes.append((low, high))
bay.make()
sets.glass(p)
pane = Model()
glass_y = FRONT - 0.315
pane.quad([(hole[0], glass_y, hole[2]), (hole[1], glass_y, hole[2]), (hole[1], glass_y, hole[3]), (hole[0], glass_y, hole[3])], 'a51_glass', tint=1.3)
pane.make().flags = 0x200004  # seen from both sides, and drawn last
stand(2120, (408.55, -21.9, F), next(t.rows for t in moved if t.number == 2120))
stand(2252, (408.6, -22.85, F))

# The door model reaches 3 cm past the inner face of the wall. It stands 2.5 cm farther out, inside its opening.
door = next(t for t in moved if t.name == 'gen_doorext05')
door.position = door.position + p.world((0, -0.025, 0))[0] - p.world((0, 0, 0))[0]

# 8. The building: the gate goes. A door and plain pink wall take its place, and the sign of the gate hangs beside the door.
building = p.building
GATE = (-18.885, -15.515)
RECESS_TOP, GROUND = -0.06, -3.59
back = lambda x: -24.1 + (x - GATE[0]) / (GATE[1] - GATE[0]) * 0.08  # the back of the recess is a little slanted
OPEN = ((DOOR_X - 0.72, -24.1, FLOOR_LOCAL - 0.02), (DOOR_X + 0.72, WALL_LOCAL, FLOOR_LOCAL + 2.47))
front = building.parts[0]
painted = next(m for m in front.materials if m['texture'] == 'shphr1hi')
day_out, night_out = light_of(front, 'shphr1hi')
parts = []
for q in building.parts:
    def gate(i, q=q):
        v = q.v[q.t[i]]
        behind = v[:, 1].min() > -24.2 and v[:, 1].max() < -23.9
        return q.texture(i) == 'shphr1hi' and behind and v[:, 0].max() < -15.0

    def ceiling_of_recess(i, q=q):  # it shows letters of the sign, so a plain one takes its place
        v = q.v[q.t[i]]
        return q.texture(i) == 'shphr1hi' and np.ptp(v[:, 2]) < 0.01 and abs(v[0, 2] - RECESS_TOP) < 0.01 and v[:, 0].max() < -15.0
    q2 = cut.part(q, (-21.6, -24.7, RECESS_TOP - 0.01), (-15.5, -23.8, RECESS_TOP + 0.01), only=ceiling_of_recess)
    q3 = cut.part(q2, (GATE[0] - 0.03, -24.7, -3.7), (GATE[1], -23.8, RECESS_TOP + 0.001), only=lambda i, q2=q2: gate(i, q2))

    def shutter(i, q3=q3):
        v = q3.v[q3.t[i]]
        return q3.texture(i) == 'shphr1hi' and v[:, 1].min() > -24.2 and v[:, 1].max() < -23.9 and v[:, 0].min() < -18.9

    parts.append(cut.part(q3, WINDOW[0], (WINDOW[1][0], -23.8, WINDOW[1][2]), only=shutter))
grey = lambda colour, n=4: np.tile(np.array(colour, np.uint8), (n, 1))


def facade(x0, x1, z0, z1, uv, forward=0.0):
    """A piece of the back of the recess. uv: (left, top, right, bottom) in the texture of the shop front."""
    v = [(x0, back(x0) - forward, z0), (x1, back(x1) - forward, z0), (x1, back(x1) - forward, z1), (x0, back(x0) - forward, z1)]
    u0, v0, u1, v1 = uv
    return dff.Part(v, [(0, 1, 2), (0, 2, 3)], [0, 0], [painted], [(u0, v1), (u1, v1), (u1, v0), (u0, v0)],
                    np.tile((0.0, -1.0, 0.0), (4, 1)), grey(day_out), grey(night_out), flags=front.flags)


def plaster(x0, x1, z0, z1):
    """Plain pink wall, in strips because only a low band of the texture is plain."""
    out = []
    for a in np.arange(z0, z1 - 1e-6, 0.7):
        b = min(a + 0.7, z1)
        u = 0.04 + (x0 - GATE[0]) / 8
        out.append(facade(x0, x1, a, b, (u, 0.975 - (b - a) / 5.9, u + (x1 - x0) / 8, 0.975)))
    return out


parts += plaster(GATE[0] - 0.035, OPEN[0][0], GROUND - 0.04, RECESS_TOP + 0.02) + plaster(OPEN[1][0], GATE[1], GROUND - 0.04, RECESS_TOP + 0.02)
parts += plaster(OPEN[0][0], OPEN[1][0], OPEN[1][2], RECESS_TOP + 0.02) + plaster(OPEN[0][0], OPEN[1][0], GROUND - 0.04, OPEN[0][2])
# It reaches a little past the faces around it, or a thin line of sky shows along its edges.
ceiling = [(-21.57, -24.12, RECESS_TOP), (-21.57, -24.659, RECESS_TOP), (GATE[1] + 0.03, -24.508, RECESS_TOP), (GATE[1] + 0.03, back(GATE[1]) + 0.04, RECESS_TOP)]
faces = [(0, 1, 2), (0, 2, 3)]
if np.cross(np.subtract(ceiling[1], ceiling[0]), np.subtract(ceiling[2], ceiling[0]))[2] > 0:
    faces = [(0, 2, 1), (0, 3, 2)]
parts.append(dff.Part(ceiling, faces, [0, 0], [painted], [(0.05, 0.93), (0.05, 0.97), (0.48, 0.97), (0.48, 0.93)],
                      np.tile((0.0, 0.0, -1.0), (4, 1)), grey(day_out), grey(night_out), flags=front.flags))
parts.append(facade(-17.12, -15.84, -2.33, -0.68, (0.531, 0.502, 0.688, 0.777), 0.012))  # "Thank you for your business"
frame = cut.frame(OPEN[0], OPEN[1], 1, 'shphr1hi')
frame.uv = np.tile([(0.08, 0.92), (0.11, 0.92), (0.11, 0.97), (0.08, 0.97)], (len(frame.v) // 4, 1))
frame.day, frame.night = grey(day_out, len(frame.v)), grey(night_out, len(frame.v))
parts.append(frame)
# The inside of the window hole, and the roll of the shutter above the glass.
inside = cut.frame(WINDOW[0], WINDOW[1], 1, 'shphr1hi')
inside.uv = np.tile([(0.08, 0.92), (0.11, 0.92), (0.11, 0.97), (0.08, 0.97)], (len(inside.v) // 4, 1))
inside.day, inside.night = grey(day_out, len(inside.v)), grey(night_out, len(inside.v))
outer = np.isclose(inside.v[:, 1], WINDOW[0][1])  # the back of the recess is slanted: the sides of the hole end on it
inside.v[outer, 1] = back(inside.v[outer, 0])
parts.append(inside)
for y, z0, z1, uv in ((-24.24, -0.90, -0.74, (0.19, 0.50, 0.48, 0.53)),):
    x0, x1 = WINDOW[0][0] - 0.02, WINDOW[1][0] + 0.02
    u0, v0, u1, v1 = uv
    for corners, normal in (([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], (0, -1, 0)),
                            ([(x0, -24.1, z0), (x1, -24.1, z0), (x1, y, z0), (x0, y, z0)], (0, 0, -1))):
        v = np.array(corners, float)
        faces = [(0, 1, 2), (0, 2, 3)]
        if np.cross(v[1] - v[0], v[2] - v[0]) @ normal < 0:
            faces = [(0, 2, 1), (0, 3, 2)]
        parts.append(dff.Part(v, faces, [0, 0], [painted], [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], np.tile(np.array(normal, float), (4, 1)),
                              grey(day_out), grey(night_out), flags=front.flags))
solid = building.collision
low, high = L((410.57, WALL, F + 0.04)), L((415.69, -9.27, F + 4.3))
for a, b in (((low[0], WALL_LOCAL - 0.02, low[2]), tuple(high)),
             ((OPEN[0][0] - 0.05, -24.3, FLOOR_LOCAL + 0.03), (OPEN[1][0] + 0.05, WALL_LOCAL + 0.05, OPEN[1][2])),
             (tuple(L((WEST - 0.05, FRONT - 0.02, F + 0.04))), tuple(L((EAST + 0.1, DEEP + 0.05, TOP)))),
             (WINDOW[0], (WINDOW[1][0], WALL_LOCAL + 0.05, WINDOW[1][2]))):
    solid = cut.collision(solid, a, b)
# The road ends below the front and the room starts behind the wall: the doorway needs a floor of its own.
under = [(OPEN[0][0] - 0.1, -24.3, FLOOR_LOCAL), (OPEN[1][0] + 0.1, -24.3, FLOOR_LOCAL), (OPEN[1][0] + 0.1, WALL_LOCAL + 0.05, FLOOR_LOCAL),
         (OPEN[0][0] - 0.1, WALL_LOCAL + 0.05, FLOOR_LOCAL)]
solid.add_faces(np.array(under), [(0, 1, 2), (0, 2, 3)], int(solid.mat[0]))
p.change_building(parts, solid)

# 9. Open San Andreas runs the barber. The building never had a teleport, so there is none to remove.
lo, hi = p.box()
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*(lo - (0, 0, 1)), *(hi + (0, 0, 1)))
mirror = [(415.62, -14.48, F + 0.97), (415.62, -22.45, F + 0.97), (415.62, -22.45, F + 2.40), (415.62, -14.48, F + 2.40)]
p.ini = '''[Zone.BarberAngelPine]
Interior=BARBERS
Area=2
Shop=BARBERS
Box=%s
%s
Virtual=BARB
Aware=INTMAN
Preview1=156, 414.273,-18.002,1000.86, 180
Preview1Anim=HAIRCUTS, BRB_LOOP

[Indoor.BarberAngelPine]
Box=%s
Name=BARBERS
Street=1
Sky=4
Windows=1
''' % (box, p.zone_numbers, box)
p.mirror('BarberAngelPine', p.move_point(mirror), 8.0)

# The people who are inside already: (model, point in the room of the game, direction of looking, animation).
PEOPLE = [(161, (411.10, -17.26), (1, 0), 'INT_OFFICE, OFF_Sit_Read'),  # waiting with a magazine
          (31, (415.00, -11.55), (-1, 0), 'INT_HOUSE, LOU_Loop'),  # a woman under a hood dryer
          (157, (408.60, -21.90), (1, 0), 'INT_OFFICE, OFF_Sit_Bored_Loop')]  # waiting at the window
p.ini += '''
[Crowd.BarberAngelPine]
Center=%.2f,%.2f,%.2f
''' % tuple(p.move_point((412.6, -18.47, F + 1.0)))
for n, (model, (x, y), (dx, dy), animation) in enumerate(PEOPLE, 1):
    at = np.array(p.move_point((x, y, F + 1.0)))
    ahead = np.array(p.move_point((x + dx, y + dy, F + 1.0))) - at
    p.ini += 'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (n, model, *at, math.degrees(math.atan2(-ahead[0], ahead[1])) % 360, n, animation)

# 10. What must work.
# The road below the shop front is a model whose origin is 60 m away, just outside what a Place loads. The walk check needs it.
p.context += [t for t in scene.around(*p.building.position[:2], 70) if t.name == 'cuntsrod10' and all(c.name != t.name for c in p.context)]
p.street = p.world((DOOR_X, -26.0, -3.0))[0]
p.opening(OPEN[0], OPEN[1])
p.opening((WINDOW[0][0], back(WINDOW[1][0]), WINDOW[0][2]), WINDOW[1])  # its outer end at the right edge
I = lambda x, y, z=1001.0: p.move_point((x, y, z))
p.goals = {'inside the door': I(411.7, -22.4), 'beside the chair of the script': I(412.6, -18.8), 'waiting chairs': I(412.0, -16.5),
           'north part': I(411.6, -13.0), 'beauty corner': I(413.6, -12.2), 'seats at the window': I(409.6, -22.4)}
EYES = [I(*q) for q in ((411.64, -22.2, 1002.5), (412.3, -18.0, 1002.5), (412.0, -15.2, 1002.5), (414.0, -21.5, 1002.5), (413.8, -12.8, 1002.5), (411.5, -13.3, 1002.5), (409.5, -22.3, 1002.3))]
DOORS = ('gen_doorext05',)
DOOR_WORLD = p.world((DOOR_X, -24.3, -2.5))[0]
p.icon(7, DOOR_WORLD)
p.script('AR Barber', people_.barber())  # one script for every barber shop that people walk into


def street():
    """The roads and buildings farther away, only for pictures."""
    near = {(t.name, tuple(t.position.round(1))) for t in p.context}
    return [t for t in scene.around(p.building.position[0], p.building.position[1], 140) if (t.name, tuple(t.position.round(1))) not in near
            and t.name != p.building.name]


def progress():
    a = scene.picture(p.things() + street(), p.world((-17.0, -31.5, -1.4))[0], p.world((-18.0, -24.0, -1.6))[0], (800, 900), 65)
    b = scene.picture(p.things(), I(411.2, -22.8, 1003.0), I(413.6, -17.0, 1001.5), (800, 450), 85)
    c = scene.picture(p.things(), I(413.0, -13.2, 1002.8), I(414.9, -10.2, 1001.5), (800, 450), 85)
    sheet = Image.new('RGB', (1600, 900))
    for image, at in ((a, (0, 0)), (b, (800, 0)), (c, (800, 450))):
        sheet.paste(image, at)
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name)
    os.makedirs(folder, exist_ok=True)
    sheet.save(os.path.join(folder, 'new-progress.png'))
    os.replace(os.path.join(folder, 'new-progress.png'), os.path.join(folder, 'progress.png'))


def views():
    W = lambda *q: p.world(q)[0]
    things, height = p.things() + street(), p.building.position[2]
    shots = [(W(-13.0, -34.0, -0.8), W(-18.5, -24.0, -1.6), {}), (W(-30.0, -36.0, 3.0), W(-17.0, -20.0, -1.0), {}),
             (I(411.6, -21.6, 1002.6), I(413.5, -14.0, 1001.5), {}), (I(414.0, -15.0, 1002.8), I(411.0, -22.8, 1001.6), {}),
             (I(413.0, -22.6, 1002.6), I(410.0, -15.0, 1001.6), {}), (I(413.0, -13.2, 1002.8), I(414.9, -10.2, 1001.5), {}),
             (W(-17.0, -17.0, 20.0), W(-17.0, -16.9, -3.0), {'cut': height - 1.0}),
             (W(-17.0, -17.0, 20.0), W(-17.0, -16.9, -3.0), {'cut': height - 2.3, 'collision': True})]
    sheet = Image.new('RGB', (1600, 2000))
    for i, (eye, target, more) in enumerate(shots):
        sheet.paste(scene.picture(things, eye, target, (800, 500), 70 if i < 6 else 50, **more), (800 * (i % 2), 500 * (i // 2)))
    sheet.save(os.path.join(p.save(), 'views.png'))
    # Every edge of each opening from close by, from outside and from inside.
    close = [(W(-18.9, -25.3, -1.6), W(-18.8, -24.0, -1.8)), (W(-17.2, -25.3, -1.6), W(-17.4, -24.0, -1.8)),
             (W(-18.1, -25.5, -1.6), W(-18.1, -24.0, -1.0)), (W(-18.1, -25.4, -2.0), W(-18.1, -24.0, -3.45)),
             (I(411.6, -22.2, 1002.6), I(410.9, -23.5, 1002.0)), (I(411.6, -22.2, 1002.6), I(412.4, -23.5, 1002.0)),
             (I(411.6, -22.2, 1002.6), I(411.6, -23.5, 1003.4)), (I(411.6, -22.0, 1002.4), I(411.6, -23.5, 1000.8)),
             (W(-22.3, -25.8, -1.4), W(-20.6, -24.1, -1.8)), (W(-18.6, -25.8, -1.4), W(-20.0, -24.1, -1.8)),
             (I(409.5, -22.0, 1002.4), I(408.4, -23.6, 1002.0)), (I(409.5, -22.0, 1002.4), I(410.6, -23.6, 1002.0))]
    sheet = Image.new('RGB', (1600, 2400))
    for i, (eye, target) in enumerate(close):
        sheet.paste(scene.picture(things, eye, target, (400, 400), 70), (400 * (i % 4), 400 * (i // 4)))
    sheet.crop((0, 0, 1600, 1200)).save(os.path.join(p.save(), 'doors.png'))



# The row of five portraits has one of the four faces twice. The second one of the two makes way for a sheet of new hairstyles.
styles = Image.new('RGBA', (128, 256), (222, 212, 184, 255))
pen = ImageDraw.Draw(styles)
pen.text((64, 24), 'NEW STYLES', font=font(19), fill=BLUE, anchor='mm')
styles.paste(pictures.crop('genintintbarbera', 'barberspic2', (0.03, 0.43, 0.52, 0.63), (116, 190)), (6, 46))
p.texture('bm_styles', styles)
twice = 0
for thing in p.things():
    for k, part in enumerate(thing.parts):
        names = [m['texture'] for m in part.materials]
        if 'barberspic3' not in names:
            continue
        where = p.building.local(thing.world(part.v))
        faces = [f for f in np.where(part.mat == names.index('barberspic3'))[0] if abs(where[part.t[f], 1].mean() + 19.56) < 0.2]
        if faces:
            thing.parts[k] = part.keep([f for f in range(len(part.t)) if f not in faces])
            twice += len(faces)
assert twice == 2, 'the second portrait of the pair was not found'
sheet = Model()
corners = np.array([(-19.08, -19.34, -1.31), (-19.08, -19.79, -1.31), (-19.08, -19.79, -0.69), (-19.08, -19.34, -0.69)]) - OFFSET
sheet.quad([tuple(c) for c in corners[[1, 0, 3, 2]]], 'bm_styles', (0, 0, 1, 1), 1.0)
sheet.make()

# A step of concrete under the street door, which otherwise ends well above the pavement.
plain('bm_step', (168, 160, 156))
step = Model()
low, high = np.array((DOOR_X - 0.75, -24.39, -3.66)) - OFFSET, np.array((DOOR_X + 0.75, -24.05, -3.51)) - OFFSET
step.box(tuple(low), tuple(high), 'bm_step', tint=1.0)
step.make().outside = True

if __name__ == '__main__':
    if 'look' in sys.argv:
        progress()
        sys.exit()
    if 'views' in sys.argv:
        views()
        sys.exit()
    problems = p.check(EYES, DOORS)
    print('\n'.join(problems) or 'every check passed')
    print(p.save(), 'zone:', p.zone_numbers.replace('\n', ' '))
    print('door', DOOR_WORLD.round(3), 'box', box)
    progress()
