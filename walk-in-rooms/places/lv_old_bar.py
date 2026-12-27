"""The Craw Bar on the old strip of Las Venturas, a bar for people who work at night: dark red walls, a mirror along the
counter, a stuffed crow over it, a table where casino dealers play cards after their shift, and two dead slot machines.

The model casinoshops1 is one long row of shop fronts. We change only the Craw Bar: its red brick front with the sign, the
awning, two windows and the door. The row has no depth of its own, so the room is behind the front, under the hotel tower.

Coordinates of the room, F: x goes along the front, to the right of someone who looks at it from the street, y goes into the
building and z is the height over the floor. F has the directions of the building, so F + ORIGIN is a point of the building.

The bar of the game (BAR2) stays as it is for the other buildings that use it. Our door leads back to it during a date."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import cut
import dff
import music
import pictures
import scene
import sets
import txd
from place import Place

p = Place('OldStripBarLV', 'casinoshops1', (2441, 2065), 19140)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name)
os.makedirs(os.path.join(OUT, 'photos'), exist_ok=True)

# The inner corner at the front left, on the floor, 2 cm over the pavement.
ORIGIN = np.array((2433.0, 2065.98, 9.84)) - p.building.position
WIDE, DEEP, HIGH = 14.9, 5.6, 2.65
FRONT_FACE = -0.44       # the outer face of the brick front
# The two painted windows of the front, (from x, to x), and their height.
WINDOWS = ((3.55, 5.23), (11.74, 13.38))
SILL, HEAD = 1.32, 2.46
# The opening is 3 cm inside the door on each side, so that there is no line of light.
DOOR = (7.41, 8.83)
DOOR_HIGH = 2.42
TOILET_X, TOILET_Y = 1.8, 3.6
TOILET_DOOR = (0.45, 1.34)
TOILET_DOOR_HIGH = 2.07


def local(f):
    """From F to the frame of the building."""
    return np.asarray(f, float) + ORIGIN


def world(f):
    return p.world(local(f))[0]


# ---------------------------------------------------------------------------------------------------------------- textures
def tinted(archive, name, dark, light, contrast=1.0):
    """A texture of the game in two colours of our own."""
    grey = np.asarray(txd.decode(txd.find(archive, name)).convert('L'), float)
    grey = np.clip((grey - grey.mean()) * contrast / 110 + 0.5, 0, 1)[..., None]
    return Image.fromarray((np.array(dark) * (1 - grey) + np.array(light) * grey).astype(np.uint8))


p.texture('ob_damask', tinted('laesmokecnthus', 'wallpaper_int_smoke', (62, 8, 14), (182, 44, 48), 1.5), plain=True)
p.texture('ob_carpet', tinted('lee_strip2', 'strip_carpet', (34, 10, 16), (132, 56, 52), 1.3), plain=True)
p.texture('ob_wood', tinted('contachou1_lae2', 'mp_apt1_woodpanel', (28, 13, 8), (124, 74, 46)), plain=True)
# The panel texture has plaster in its upper half, so it fits the wainscot only. Beams, frames and tops get plain grain.
p.texture('ob_grain', tinted('contachou1_lae2', 'cj_wood1', (30, 14, 8), (112, 68, 40)), plain=True)
p.texture('ob_ceiling', tinted('genintint711_1', 'cj_white_wall2', (46, 32, 28), (78, 58, 48)), plain=True)
# Dark red leather in the place of the pale leather of kit/sets.py, which a colour on the faces cannot darken enough.
p.texture(sets.LEATHER, tinted(sets.TEXTURES['cj_red_leather'], 'cj_red_leather', (44, 4, 8), (150, 36, 40), 1.4), plain=True)
p.texture('ob_shade', Image.new('RGB', (16, 16), (112, 16, 18)), plain=True)
p.texture('ob_white', Image.new('RGB', (16, 16), (240, 240, 236)), plain=True)
p.texture('ob_crow', like=('a_c_crow', 'crow_d'))
cards = txd.textures(open(assets.GAME + 'models/txd/LD_CARD.txd', 'rb').read())
CARDS = ('cd1s', 'cd13h', 'cd7d', 'cd11c', 'cd5s', 'cdback')
for name in CARDS:
    p.texture('ob_' + name, txd.decode(cards[name]).convert('RGB').resize((64, 128)), plain=True)


def font(size, name):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def centred(picture, y, text, size, colour, name='arialbd'):
    d = ImageDraw.Draw(picture)
    while d.textlength(text, font=font(size, name)) > picture.size[0] * 0.88:
        size -= 2
    d.text(((picture.size[0] - d.textlength(text, font=font(size, name))) / 2, y), text, font=font(size, name), fill=colour)


def paper(size, colour, seed, grain=5):
    noise = np.random.default_rng(seed).normal(0, grain, (size[1], size[0], 1))
    return Image.fromarray(np.clip(np.array(colour, float) + noise, 0, 255).astype(np.uint8))


def neon():
    """The neon sign of the house. The tubes of some letters are dead."""
    board = Image.new('RGB', (512, 128), (18, 10, 12))
    d = ImageDraw.Draw(board)
    text, dead = 'The Craw Bar', {6, 10}      # the a of Craw and the a of Bar are out
    size = 84
    while d.textlength(text, font=font(size, 'segoescb')) > 450:
        size -= 2
    face = font(size, 'segoescb')
    x = (512 - d.textlength(text, font=face)) / 2
    for i, letter in enumerate(text):
        if i in dead:
            d.text((x, 20), letter, font=face, fill=(58, 34, 38))
        else:
            for spread, colour in ((4, (96, 10, 30)), (2, (205, 30, 60))):
                d.text((x, 20), letter, font=face, fill=colour, stroke_width=spread, stroke_fill=colour)
            d.text((x, 20), letter, font=face, fill=(255, 168, 180))
        x += d.textlength(letter, font=face)
    d.rectangle((6, 6, 505, 121), outline=(70, 40, 40), width=3)
    return board


p.texture('ob_neon', neon())
clock = Image.new('RGB', (256, 256), (28, 14, 10))
d = ImageDraw.Draw(clock)
d.ellipse((6, 6, 249, 249), fill=(226, 216, 190), outline=(150, 112, 60), width=12)
for hour in range(1, 13):
    a = np.radians(hour * 30)
    at = (128 + 92 * np.sin(a), 128 - 92 * np.cos(a))
    d.text(at, str(hour), font=font(24, 'times'), fill=(30, 22, 18), anchor='mm')
d.line((128, 128, 128 + 34, 128 + 59), fill=(20, 14, 12), width=10)   # five o'clock
d.line((128, 128, 128, 50), fill=(20, 14, 12), width=6)
d.ellipse((119, 119, 137, 137), fill=(20, 14, 12))
p.texture('ob_clock', clock)
# The one joke of the house: the clock is stopped at the end of a night shift.
note = paper((256, 128), (236, 230, 208), 3)
centred(note, 14, "Don't fix it.", 40, (30, 40, 90), 'segoepr')
centred(note, 66, "Shift's over.", 40, (30, 40, 90), 'segoepr')
p.texture('ob_note', note)
toilet = paper((256, 128), (226, 214, 184), 5)
centred(toilet, 24, 'TOILET', 70, (110, 20, 24), 'georgiab')
p.texture('ob_toilet', toilet)
broken = paper((256, 128), (236, 234, 224), 8)
centred(broken, 12, 'OUT OF', 46, (40, 30, 30), 'comicbd')
centred(broken, 64, 'ORDER', 46, (40, 30, 30), 'comicbd')
p.texture('ob_broken', broken)
prices = paper((256, 512), (30, 26, 26), 9, 4)
centred(prices, 20, 'DRINKS', 52, (236, 226, 200), 'georgiab')
centred(prices, 476, 'eggs all night', 24, (240, 208, 120), 'segoepr')
for i, (drink, price) in enumerate((('Beer', '1.50'), ('Whiskey', '3.00'), ('Gin', '2.75'), ('Rum', '2.75'), ('Vodka', '2.50'),
                                    ('Coffee', '0.75'), ('Eggs', '2.00'))):
    ImageDraw.Draw(prices).text((22, 112 + 52 * i), drink, font=font(28, 'segoepr'), fill=(226, 224, 214))
    ImageDraw.Draw(prices).text((236, 112 + 52 * i), price, font=font(28, 'segoepr'), fill=(240, 208, 120), anchor='ra')
p.texture('ob_prices', prices)

# Old photographs of the strip, made from the game.
VIEWS = {'strip': ((2395, 2046, 17), (2465, 2064, 15)), 'pyramid': ((2150, 1180, 45), (2320, 1285, 40)),
         'dragons': ((2130, 960, 32), (2020, 1010, 28)), 'boulevard': ((2100, 1500, 40), (2050, 1400, 25))}


def photo(name):
    path = os.path.join(OUT, 'photos', name + '.png')
    if not os.path.exists(path):
        eye, target = VIEWS[name]
        pictures.photo(eye, target, (512, 384), radius=350, old=True, lod=True).save(path)
    return Image.open(path).convert('RGB')


for name in VIEWS:
    mount = Image.new('RGB', (256, 256), (208, 196, 168))
    mount.paste(photo(name).resize((232, 174), Image.LANCZOS), (12, 41))
    p.texture('ob_' + name, mount.crop((0, 29, 256, 227)).resize((256, 256), Image.LANCZOS))

# ---------------------------------------------------------------------------------------------------------------- meshes
# Small red shades that hang low: (x, y).
LAMPS = ((0.85, 1.4), (4.4, 0.85), (6.0, 4.05), (7.25, 4.05), (10.6, 4.05), (3.45, 4.75), (12.0, 0.85), (12.55, 3.45), (8.1, 1.5))
LAMP_Z = 2.12


def lamp_light(points):
    """Warm pools under the lamps, on a darker ground."""
    d = np.stack([np.linalg.norm((points - (x, y, LAMP_Z - 0.6)) * (1, 1, 0.55), axis=1) for x, y in LAMPS], 1)
    return np.clip(0.62 + 0.45 * np.exp(-(d / 1.5) ** 2).sum(1), 0.62, 1.16)


class Room:
    """One sets.Mesh in F, lit by the lamps."""

    def __init__(self, label):
        self.set = sets.Set(p, label, ORIGIN, 270, 1)
        self.m = self.set.mesh

    def make(self):
        m = self.m
        if m.v:
            glow = lamp_light(np.array(m.v))
            # Lamps and signs that glow have a light above 1, which the pools leave as it is.
            m.light = [c if c.max() > 1.05 else c * k for c, k in zip(m.light, glow)]
        m.make()


shell, wood, small = Room('shell'), Room('wood'), Room('small')


def cuts(a, b, step=1.0):
    n = max(1, int(np.ceil((b - a) / step - 1e-6)))
    return list(np.linspace(a, b, n + 1))


def wall(axis, at, span, facing, holes=(), solid=True):
    """A wall at the coordinate `at` of `axis`, between span along the other axis, with a wooden wainscot up to 1 m.
    holes: (from, to, z from, z to)."""
    other = 1 - axis
    along = sorted(set(cuts(*span)) | {h[i] for h in holes for i in (0, 1) if span[0] < h[i] < span[1]})
    up = sorted({0.0, 1.0, 1.85, HIGH} | {h[i] for h in holes for i in (2, 3) if 0 < h[i] < HIGH})
    normal = np.zeros(3)
    normal[axis] = facing
    for a0, a1 in zip(along, along[1:]):
        for z0, z1 in zip(up, up[1:]):
            if any(h[0] < (a0 + a1) / 2 < h[1] and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                continue
            q = np.zeros((4, 3))
            q[:, axis] = at
            q[:, other] = (a0, a1, a1, a0)
            q[:, 2] = (z0, z0, z1, z1)
            low = z1 <= 1.0
            shell.m.face(q, normal, 'ob_wood' if low else 'ob_damask', light=0.92 if low else (0.8 if z0 > 1.8 else 1.0),
                         tile=1.0 if low else 1.3)
            if solid:
                box = np.array((q.min(0), q.max(0)))
                box[:, axis] = sorted((at, at - facing * 0.08))
                shell.m.solid(*box)


front_holes = [(a, b, SILL, HEAD) for a, b in WINDOWS] + [(*DOOR, 0.0, DOOR_HIGH)]
wall(1, 0.0, (0, WIDE), 1, front_holes)
wall(1, DEEP, (0, WIDE), -1)
wall(0, 0.0, (0, DEEP), 1)
wall(0, WIDE, (0, DEEP), -1)
# The floor and the ceiling in squares, darker along the walls.
for x0, x1 in zip(cuts(0, WIDE), cuts(0, WIDE)[1:]):
    for y0, y1 in zip(cuts(0, DEEP), cuts(0, DEEP)[1:]):
        for z, normal, texture, tile in ((0.0, (0, 0, 1), 'ob_carpet', 1.9), (HIGH, (0, 0, -1), 'ob_ceiling', 1.5)):
            shell.m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], normal, texture, tile=tile,
                         light=1.0 if z == 0 else 0.85)
shell.m.solid((0, 0, -0.1), (WIDE, DEEP, 0.0))
shell.m.solid((0, 0, HIGH), (WIDE, DEEP, HIGH + 0.1))
# Dark beams across the low ceiling, and a rail on the wainscot.
for x in (2.5, 5.2, 7.9, 10.6, 13.3):
    shell.m.box((x - 0.08, 0, HIGH - 0.13), (x + 0.08, DEEP, HIGH), 'ob_grain', skip='yYZ', light=0.8)
for low, high in (((0, 0, 1.0), (DOOR[0] - 0.02, 0.035, 1.05)), ((DOOR[1] + 0.02, 0, 1.0), (WIDE, 0.035, 1.05)),
                  ((TOILET_X + 0.1, DEEP - 0.035, 1.0), (WIDE, DEEP, 1.05)), ((0, 0, 1.0), (0.035, TOILET_Y - 0.1, 1.05)),
                  ((WIDE - 0.035, 0, 1.0), (WIDE, DEEP, 1.05))):
    shell.m.box(low, high, 'ob_grain', light=1.25)
# The threshold and the sides of the doorway, out to the brick front.
shell.m.face([(DOOR[0], FRONT_FACE, 0), (DOOR[1], FRONT_FACE, 0), (DOOR[1], 0, 0), (DOOR[0], 0, 0)], (0, 0, 1), 'metalic_64',
             (120, 116, 110))
shell.m.solid((DOOR[0], FRONT_FACE, -0.1), (DOOR[1], 0, 0))
for x, side in ((DOOR[0] - 0.004, 1), (DOOR[1] + 0.004, -1)):
    shell.m.face([(x, -0.16, 0), (x, 0, 0), (x, 0, DOOR_HIGH), (x, -0.16, DOOR_HIGH)], (side, 0, 0), 'ob_grain')
shell.m.face([(DOOR[0], -0.16, DOOR_HIGH), (DOOR[1], -0.16, DOOR_HIGH), (DOOR[1], 0, DOOR_HIGH), (DOOR[0], 0, DOOR_HIGH)],
             (0, 0, -1), 'ob_grain')
for low, high in (((DOOR[0] - 0.08, 0, 0), (DOOR[0], 0.03, DOOR_HIGH + 0.08)), ((DOOR[1], 0, 0), (DOOR[1] + 0.08, 0.03, DOOR_HIGH + 0.08)),
                  ((DOOR[0], 0, DOOR_HIGH), (DOOR[1], 0.03, DOOR_HIGH + 0.08))):
    shell.m.box(low, high, 'ob_grain', skip='y')

# The toilet in the back left corner: two thin walls with a door.
wall(1, TOILET_Y - 0.05, (0, TOILET_X + 0.05), -1, [(*TOILET_DOOR, 0.0, TOILET_DOOR_HIGH)], solid=False)
wall(1, TOILET_Y + 0.05, (0, TOILET_X - 0.05), 1, [(*TOILET_DOOR, 0.0, TOILET_DOOR_HIGH)], solid=False)
wall(0, TOILET_X + 0.05, (TOILET_Y - 0.05, DEEP), 1, solid=False)
wall(0, TOILET_X - 0.05, (TOILET_Y + 0.05, DEEP), -1, solid=False)
for low, high in (((0, TOILET_Y - 0.05, 0), (TOILET_DOOR[0], TOILET_Y + 0.05, HIGH)),
                  ((TOILET_DOOR[1], TOILET_Y - 0.05, 0), (TOILET_X + 0.05, TOILET_Y + 0.05, HIGH)),
                  ((TOILET_DOOR[0], TOILET_Y - 0.05, TOILET_DOOR_HIGH), (TOILET_DOOR[1], TOILET_Y + 0.05, HIGH)),
                  ((TOILET_X - 0.05, TOILET_Y + 0.05, 0), (TOILET_X + 0.05, DEEP, HIGH))):
    shell.m.solid(low, high)
for x, side in ((TOILET_DOOR[0], 1), (TOILET_DOOR[1], -1)):
    shell.m.face([(x, TOILET_Y - 0.05, 0), (x, TOILET_Y + 0.05, 0), (x, TOILET_Y + 0.05, TOILET_DOOR_HIGH),
                  (x, TOILET_Y - 0.05, TOILET_DOOR_HIGH)], (side, 0, 0), 'ob_grain')
shell.m.face([(TOILET_DOOR[0], TOILET_Y - 0.05, TOILET_DOOR_HIGH), (TOILET_DOOR[1], TOILET_Y - 0.05, TOILET_DOOR_HIGH),
              (TOILET_DOOR[1], TOILET_Y + 0.05, TOILET_DOOR_HIGH), (TOILET_DOOR[0], TOILET_Y + 0.05, TOILET_DOOR_HIGH)],
             (0, 0, -1), 'ob_grain')
# Tiles on the floor of the toilet.
shell.m.face([(0, TOILET_Y + 0.05, 0.004), (TOILET_X - 0.05, TOILET_Y + 0.05, 0.004), (TOILET_X - 0.05, DEEP, 0.004), (0, DEEP, 0.004)],
             (0, 0, 1), 'mp_apt1_bathfloor1', (150, 140, 130), tile=1.2)
shell.make()

# ---------------------------------------------------------------------------------------------------------------- the windows
for i, (a, b) in enumerate(WINDOWS):
    sets.window(p, local(((a + b) / 2, 0, 0)), 90, width=b - a, sill=SILL, height=HEAD - SILL, wall=-FRONT_FACE, panes=4,
                frame=(52, 26, 18), drapes=None, seed=i)

# ---------------------------------------------------------------------------------------------------------------- the counter
CX0, CX1, CY0, CY1, TOP = 5.2, 11.4, 3.75, 4.3, 1.08
m = wood.m
LEATHER = dict(texture=sets.LEATHER, tile=0.5)
m.box((CX0, CY0, 0), (CX1, CY1, TOP - 0.06), 'ob_grain', skip='zZ')
for i in range(10):
    x = CX0 + 0.06 + i * (CX1 - CX0 - 0.12) / 10
    m.box((x + 0.03, CY0 - 0.035, 0.3), (x + (CX1 - CX0 - 0.12) / 10 - 0.03, CY0, 0.92), skip='Yz', **LEATHER)
m.box((CX0 - 0.06, CY0 - 0.12, TOP - 0.06), (CX1 + 0.06, CY1 + 0.04, TOP), 'ob_grain', light=1.3)
m.rod((CX0, CY0 - 0.13, 0.17), (CX1, CY0 - 0.13, 0.17), 0.022, 'metalic_64', (206, 168, 96))
m.solid((CX0, CY0 - 0.04, 0), (CX1, CY1, TOP))
# The back bar: a low cupboard with bottles, and the mirror over it.
m.box((CX0, DEEP - 0.34, 0), (CX1, DEEP, 0.92), 'ob_grain', skip='zY')
for i in range(8):
    x = CX0 + i * (CX1 - CX0) / 8
    m.box((x + 0.06, DEEP - 0.355, 0.1), (x + (CX1 - CX0) / 8 - 0.06, DEEP - 0.34, 0.82), 'ob_grain', skip='Y', light=1.25)
m.solid((CX0, DEEP - 0.34, 0), (CX1, DEEP, 0.92))
MX0, MX1, MZ0, MZ1 = CX0 + 0.3, CX1 - 0.3, 1.15, 2.08
small.m.face([(MX0, DEEP - 0.006, MZ0), (MX1, DEEP - 0.006, MZ0), (MX1, DEEP - 0.006, MZ1), (MX0, DEEP - 0.006, MZ1)],
             (0, -1, 0), 'ob_white', (72, 60, 66), fit=True)
p.mirror('OldStripBarLV', [world((x, DEEP - 0.028, z)) for x, z in ((MX0, MZ0), (MX1, MZ0), (MX1, MZ1), (MX0, MZ1))], deep=5.0)
GILT = (196, 150, 70)
for x in cuts(MX0, MX1, 1.4):
    small.m.box((x - 0.035, DEEP - 0.045, MZ0 - 0.035), (x + 0.035, DEEP, MZ1 + 0.035), 'metalic_64', GILT, skip='Y')
for z in (MZ0, MZ1):
    small.m.box((MX0 + 0.035, DEEP - 0.04, z - 0.035), (MX1 - 0.035, DEEP, z + 0.035), 'metalic_64', GILT, skip='Y')

# The crow of the house, stuffed, on a board over the mirror.
bird = dff.read(assets.files().get('a_c_crow.dff'))[0]
spin = np.array(((0.0, 1.0, 0.0), (-1.0, 0.0, 0.0), (0.0, 0.0, 1.0)))      # rows: from the head at -x to the head at -y
points = bird.v @ spin * 0.3 + (8.3, DEEP - 0.36, 2.55)
for tri in bird.t:
    q = points[tri]
    n = np.cross(q[1] - q[0], q[2] - q[0])
    if np.linalg.norm(n) > 1e-7:
        small.m.face(q, n, 'ob_crow', (255, 255, 255), uv=bird.uv[tri], light=1.02)
board = [(8.3 + 0.42 * np.cos(a), DEEP - 0.02, 2.36 + 0.24 * np.sin(a)) for a in np.arange(16) * np.pi / 8]
small.m.face(board, (0, -1, 0), 'ob_white', (172, 140, 96))
small.m.rod((8.3, DEEP - 0.36, 2.17), (8.3, DEEP - 0.02, 2.17), 0.02, 'ob_grain')


def sign(x, y, z, facing, wide, high, texture, frame=None, light=1.0, mesh=small):
    """A flat picture on a wall. (x, y) is on the wall, z the middle. facing: 'x', '-x', 'y' or '-y'."""
    n = np.array({'x': (1, 0, 0), '-x': (-1, 0, 0), 'y': (0, 1, 0), '-y': (0, -1, 0)}[facing], float)
    right = np.cross((0, 0, 1.0), n)
    c = np.array((x, y, z), float) + n * 0.03
    w, h = right * wide / 2, np.array((0, 0, high / 2))
    mesh.m.face([c - w - h, c + w - h, c + w + h, c - w + h], n, texture, fit=True, light=light)
    if frame:
        box = np.array((c - w - h - n * 0.03, c + w + h - n * 0.006))
        mesh.m.box(box.min(0) - 0.035 * (abs(n) == 0), box.max(0) + 0.035 * (abs(n) == 0), 'ob_grain', frame,
                   skip={'x': 'x', '-x': 'X', 'y': 'y', '-y': 'Y'}[facing])
    return c


# The neon over the right end, the clock that is stopped, and its card.
sign(13.4, DEEP, 1.98, '-y', 2.3, 0.57, 'ob_neon', light=1.5)
sign(11.75, DEEP, 1.98, '-y', 0.46, 0.46, 'ob_clock', light=1.05)
sign(11.75, DEEP, 1.52, '-y', 0.34, 0.17, 'ob_note', light=1.05)
sign((TOILET_DOOR[0] + TOILET_DOOR[1]) / 2, TOILET_Y - 0.05, 2.3, '-y', 0.42, 0.21, 'ob_toilet', frame=(255, 255, 255))
sign(2.55, DEEP, 1.72, '-y', 0.4, 0.8, 'ob_prices', frame=(255, 255, 255))
# The photographs of the strip, in wooden frames.
FRAME = (210, 170, 120)
sign(0.0, 0.85, 1.72, 'x', 0.62, 0.48, 'ob_strip', frame=FRAME)
sign(0.0, 1.85, 1.68, 'x', 0.62, 0.48, 'ob_pyramid', frame=FRAME)
for x, name, z in ((0.85, 'ob_dragons', 1.78), (1.85, 'ob_boulevard', 1.62), (2.75, 'ob_strip', 1.8), (6.4, 'ob_boulevard', 1.72),
                   (9.9, 'ob_dragons', 1.7), (10.75, 'ob_boulevard', 1.86), (14.15, 'ob_strip', 1.74)):
    sign(x, 0.0, z, 'y', 0.6, 0.46, name, frame=FRAME)
for x, name, z in ((3.45, 'ob_boulevard', 1.7), (4.25, 'ob_dragons', 1.86)):
    sign(x, DEEP, z, '-y', 0.56, 0.44, name, frame=FRAME)
sign(WIDE, 3.9, 1.75, '-x', 0.7, 0.54, 'ob_dragons', frame=FRAME)
# The mirror above the basin, in a steel frame.
WALL_X = TOILET_X - 0.05
small.m.box((WALL_X - 0.02, 4.72, 1.28), (WALL_X, 5.18, 1.88), 'metalic_64', (190, 192, 196), skip='X')
small.m.face([(WALL_X - 0.022, 4.75, 1.31), (WALL_X - 0.022, 5.15, 1.31), (WALL_X - 0.022, 5.15, 1.85), (WALL_X - 0.022, 4.75, 1.85)],
             (-1, 0, 0), 'ob_white', (128, 148, 158), light=1.1)

# ---------------------------------------------------------------------------------------------------------------- lamps
for x, y in LAMPS:
    small.m.rod((x, y, LAMP_Z + 0.12), (x, y, HIGH), 0.008, 'metalic_64', (90, 80, 70), sides=4, caps=False)
    small.m.rod((x, y, LAMP_Z + 0.14), (x, y, LAMP_Z - 0.02), 0.04, 'ob_shade', (255, 255, 255), sides=8, end_radius=0.15,
                caps=False, inside=True)
    ring = [(x + 0.075 * np.cos(a), y + 0.075 * np.sin(a), LAMP_Z + 0.015) for a in np.arange(8) * np.pi / 4]
    small.m.face(ring, (0, 0, -1), 'ob_white', (255, 214, 150), light=1.4)

# ---------------------------------------------------------------------------------------------------------------- the card table
TABLE, FELT = (12.55, 3.45), 0.76
tx, ty = TABLE
m.rod((tx, ty, 0), (tx, ty, 0.04), 0.27, 'ob_grain', sides=10)
m.rod((tx, ty, 0.04), (tx, ty, FELT - 0.05), 0.06, 'ob_grain')
m.rod((tx, ty, FELT - 0.05), (tx, ty, FELT), 0.52, 'ob_grain', sides=14)
felt = [(tx + 0.46 * np.cos(a), ty + 0.46 * np.sin(a), FELT + 0.004) for a in np.arange(14) * np.pi / 7]
small.m.face(felt, (0, 0, 1), 'ob_white', (36, 100, 62))
m.solid((tx - 0.4, ty - 0.4, 0), (tx + 0.4, ty + 0.4, FELT))


def card(x, y, z, degrees, name):
    a = np.radians(degrees)
    across, down = np.array((np.cos(a), np.sin(a), 0)) * 0.032, np.array((-np.sin(a), np.cos(a), 0)) * 0.048
    c = np.array((x, y, z))
    small.m.face([c - across - down, c + across - down, c + across + down, c - across + down], (0, 0, 1), 'ob_' + name,
                 uv=[(0, 1), (1, 1), (1, 0), (0, 0)])


for k, (dx, dy, spin_) in enumerate(((-0.27, -0.03, 80), (-0.28, 0.05, 96), (0.27, 0.02, 265), (0.28, -0.07, 282), (-0.05, 0.04, 8),
                                     (0.03, 0.05, -6), (0.11, 0.035, 4), (0.02, -0.22, 40))):
    card(tx + dx, ty + dy, FELT + 0.008 + 0.0006 * k, spin_, CARDS[5] if k in (2, 3, 7) else CARDS[k % 5])
for x, y, high, colour in ((-0.08, 0.27, 0.05, (190, 40, 40)), (0.02, 0.3, 0.08, (235, 235, 225)), (0.11, 0.24, 0.03, (40, 60, 160)),
                           (0.25, 0.22, 0.04, (190, 40, 40))):
    small.m.rod((tx + x, ty + y, FELT), (tx + x, ty + y, FELT + high), 0.032, 'ob_white', colour, sides=8)
wood.make()
small.make()


# ---------------------------------------------------------------------------------------------------------------- furniture
def stand(number, x, y, z=0.0, spin=0, solid=False):
    """A model of the game with the middle of its footprint over (x, y) and its lowest point at z. spin: degrees
    counter-clockwise from its own front, which is towards -y."""
    thing = p.add(number, local((0, 0, 0)))
    turn = sets.turn(spin)
    v = np.vstack([part.v for part in thing.parts]) @ turn
    low, high = v.min(0), v.max(0)
    move = np.array((x, y, z)) - ((low + high) / 2 * (1, 1, 0) + (0, 0, low[2]))
    thing.position = world(move)
    thing.rows = turn @ p.building.rows
    thing.box = low + move, high + move
    if solid and not len(getattr(thing.collision, 'boxes', [])) and not len(getattr(thing.collision, 't', [])):
        wood.m.solid(*thing.box)
    return thing


# Three booths in dark red leather: at the left wall, under each window, and at the back for the man who is alone.
BOOTH = (255, 255, 255)
sets.booth(p, local((0, 1.35, 0)), 0, colour=BOOTH, table=(70, 40, 28), plates=0, seed=2)
sets.booth(p, local((4.4, 0, 0)), 90, colour=BOOTH, table=(70, 40, 28), plates=0, seed=3)
sets.booth(p, local((12.15, 0, 0)), 90, colour=BOOTH, table=(70, 40, 28), plates=0, seed=4)
sets.booth(p, local((3.45, DEEP, 0)), 270, colour=BOOTH, table=(70, 40, 28), plates=0, seed=5)
STOOLS = (5.75, 6.7, 7.65, 8.6, 9.55, 10.5)
for x in STOOLS:
    stand(2350, x, 3.3)
    wood.set.occupies((x - 0.2, 3.1, 0), (x + 0.2, 3.5, 0.8))
# The chairs of the card table, turned to it.
for x, y, spin_ in ((tx - 0.78, ty, 180), (tx + 0.78, ty, 0), (tx, ty + 0.75, 90)):
    stand(2123, x, y, spin=spin_, solid=True)
# Bottles and glasses. The till stands at the right end of the counter, its keys towards the barman.
stand(2369, CX1 - 0.45, 4.03, TOP)


def spirit(x, y, z, glass, label):
    """A bottle of liquor: square shoulders, a thin neck, a cap and its label."""
    wood.m.rod((x, y, z), (x, y, z + 0.2), 0.044, 'ob_white', glass, sides=8, caps=False)
    wood.m.rod((x, y, z + 0.2), (x, y, z + 0.235), 0.044, 'ob_white', glass, sides=8, caps=False, end_radius=0.016)
    wood.m.rod((x, y, z + 0.235), (x, y, z + 0.305), 0.016, 'ob_white', glass, sides=6, caps=False)
    wood.m.rod((x, y, z + 0.305), (x, y, z + 0.33), 0.019, 'ob_white', (190, 160, 90), sides=6)
    wood.m.rod((x, y, z + 0.055), (x, y, z + 0.155), 0.0455, 'ob_white', label, sides=8, caps=False)


# Whiskey, gin, rum and vodka, as the board says, between the bottles of beer.
SPIRITS = (((150, 84, 24), (232, 220, 186)), ((96, 156, 132), (236, 236, 230)), ((74, 36, 20), (196, 52, 40)),
           ((196, 214, 224), (50, 80, 160)))
for i in range(15):
    x = CX0 + 0.35 + i * 0.39 + 0.02 * (i % 3)
    if i % 3 == 2:
        stand((1544, 1543)[(i // 3) % 2], x, DEEP - 0.16, 0.92)
    else:
        spirit(x, DEEP - 0.16, 0.92, *SPIRITS[(i - i // 3) % 4])
for x, y, number in ((3.3, 4.55, 1543), (3.55, 4.75, 1546), (3.4, 4.95, 1543), (3.62, 4.5, 1543), (0.55, 1.2, 1546), (4.3, 0.55, 1544),
                     (4.6, 0.8, 1546), (12.25, 0.6, 1546), (8.55, 3.95, 1546), (7.55, 4.1, 1543), (10.2, 3.95, 1546),
                     (tx - 0.2, ty - 0.3, 1544), (tx + 0.3, ty + 0.2, 1546)):
    z = TOP if CY0 - 0.2 < y < CY1 + 0.1 and CX0 < x < CX1 else (FELT + 0.004 if x > 12 and y > 2 else 0.778)
    stand(number, x, y, z)
for x, y, z in ((3.15, 4.7, 0.778), (6.6, 3.95, TOP)):
    wood.m.rod((x, y, z), (x, y, z + 0.025), 0.07, 'metalic_64', (150, 140, 130), sides=10)
wood.make()

# Two slot machines that are dead. They get numbers of our own, so the script of the casinos does not start on them.
for i, y in enumerate((1.05, 2.05)):
    machine = stand(1830, WIDE - 0.31, y, spin=-90)
    p.model(machine)
    wood.m.solid(*machine.box)
    # The card lies on the glass of the machine, which is set back behind its lip.
    points = np.vstack([machine.world(part.v) for part in machine.parts]) - p.building.position - ORIGIN
    sign_z = 0.66 + 0.05 * i
    front = points[abs(points[:, 2] - sign_z) < 0.2][:, 0].min()
    card_ = Room('card %d' % i)
    card_.m.box((front - 0.012, y - 0.17, sign_z - 0.085), (front + 0.004, y + 0.17, sign_z + 0.085), 'ob_white',
                faces={'x': dict(texture='ob_broken', fit=True)}, skip='X')
    card_.make()
wood.make()

# The jukebox, at the right wall under the neon.
JUKE = (WIDE - 0.31, 4.85)
jukebox = stand(1732, *JUKE, spin=-90)
wood.m.solid(*jukebox.box)
wood.make()

# The toilet.
stand(2525, 0.45, DEEP - 0.36, solid=True)
stand(2523, TOILET_X - 0.05 - 0.31, 4.95, spin=-90, solid=True)   # out of the swing of the door

# ---------------------------------------------------------------------------------------------------------------- doors
# The door of the map stays where it is, as a door with panes. A date still takes the girlfriend into the room of the game.
p.remove_door('BAR2', 2441.15, 2065.15)
p.date_door('BAR2')
front_door = p.swap_door('gen_doorext04', 'glazed')
p.door('panel', local((TOILET_DOOR[0] - 0.03, TOILET_Y, 0)), 0)

# ---------------------------------------------------------------------------------------------------------------- the building
room_cut = ((0, 0, -0.05), (WIDE, DEEP, HIGH))
holes = [((a, FRONT_FACE - 0.3, SILL), (b, 0.02, HEAD)) for a, b in WINDOWS]
holes.append(((DOOR[0], FRONT_FACE - 0.3, -0.05), (DOOR[1], 0.02, DOOR_HIGH)))
parts = []
for q in p.building.parts:
    for low, high in [room_cut] + holes:
        q = cut.part(q, tuple(local(low)), tuple(local(high)))
    parts.append(q)
solid = p.building.collision
doorway = ((DOOR[0] - 0.1, FRONT_FACE - 0.3, -0.05), (DOOR[1] + 0.1, 0.02, DOOR_HIGH + 0.05))
for low, high in holes[:2] + [doorway, room_cut]:
    solid = cut.collision(solid, tuple(local(low)), tuple(local(high)))
p.change_building(parts, solid)

# ---------------------------------------------------------------------------------------------------------------- people
# (model, (x, y), height over a standing person, look, animation, what they do)
CROWD = [(177, (7.9, 4.8), 0.0, (0, -1), 'BAR, BARman_idle', 'the barman, behind the counter'),
         (214, (9.55, 3.3), 0.25, (0, 1), 'INT_OFFICE, OFF_Sit_Drink', 'a waitress still in costume, on the fifth stool'),
         (212, (2.62, 4.78), 0.0, (1, 0), 'INT_OFFICE, OFF_Sit_Bored_Loop', 'a man who has lost everything, alone in the back booth'),
         (171, (tx - 0.78, ty), 0.0, (1, 0), 'INT_OFFICE, OFF_Sit_Idle_Loop', 'a dealer at the card table'),
         (172, (tx + 0.78, ty), 0.0, (-1, 0), 'MISC, Seat_talk_02', 'another dealer, across from the first')]


def heading(dx, dy):
    x, y = (world((dx, dy, 0)) - world((0, 0, 0)))[:2]
    return round(float(np.degrees(np.arctan2(-x, y)))) % 360


corners = np.array([world((x, y, z)) for x in (0, WIDE) for y in (FRONT_FACE, DEEP) for z in (-0.3, HIGH + 0.3)])
low, high = corners.min(0), corners.max(0)
p.ini = '''[Indoor.OldStripBarLV]
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
Name=BAR2
Sky=4
Windows=1
''' % (*low, *high)
p.ini += '\n[Crowd.OldStripBarLV]\nCenter=%.2f,%.2f,%.2f\n' % tuple(world((8.0, 3.0, 1.0))) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %d\nPed%dAnim=%s\n' % (i + 1, model, *world((*at, 1.0 + up)), heading(*look), i + 1, anim)
    for i, (model, at, up, look, anim, _) in enumerate(CROWD))

# Guests from the street. 1 is before the door.
MIDDLE = (DOOR[0] + DOOR[1]) / 2
NODES = ((MIDDLE, -1.5), (MIDDLE, 0.9), (MIDDLE, 2.5), (6.2, 2.6), (10.5, 2.5), (13.6, 2.2), (14.3, 2.7), (13.9, 3.9), (13.75, 4.8))
way = lambda q: '%.2f,%.2f,%.2f' % tuple(world((*q, 1.0)))
p.ini += '\n[Shop.OldStripBarLV]\nCenter=%s\nPickRadius=30\nMax=2\nInterval=25,70\nOutside=1\nExit1=%s\nExit2=%s\n' % (
    way((8.1, 2.5)), way((-12.0, -2.0)), way((28.0, -2.0)))
p.ini += ''.join('Node%d=%s\n' % (i + 1, way(q)) for i, q in enumerate(NODES))
p.ini += 'Links=1-2,2-3,3-4,3-5,5-6,6-7,7-8,8-9\nSpot1=4, %d\nSpot2=9, %d\nPay=5, %d\n' % (heading(0, 1), heading(1, 0), heading(0, 1))

JUKE_FRONT = (JUKE[0] - 0.33, JUKE[1], 1.15)
music.add(p, 'jukebox', local(JUKE_FRONT), 'Master Sounds 98.3', hours=(0, 6, 15, 24), volume=0.5, reach=14)

# ---------------------------------------------------------------------------------------------------------------- checks and pictures
p.street = world((MIDDLE, -2.0, 1.0))
p.goals = {name: world((*at, 0.5)) for name, at in {
    'inside the door': (MIDDLE, 0.9), 'at the counter': (7.2, 2.7), 'behind the counter': (8.3, 4.8), 'by the left booth': (2.4, 1.4),
    'at the back booth': (3.45, 3.3), 'at the card table': (12.0, 2.5), 'at the jukebox': (13.5, 4.85), 'at the slot machines': (13.6, 1.5),
    'the toilet': (0.95, 4.5)}.items()}
p.opening(tuple(local((DOOR[0], FRONT_FACE, 0.0))), tuple(local((DOOR[1], 0.0, DOOR_HIGH))))
EYES = [world((*f, 1.65)) for f in ((MIDDLE, 0.9), (MIDDLE, 2.6), (2.5, 2.9), (0.9, 3.0), (4.4, 2.5), (6.0, 2.6), (10.8, 2.5),
                                    (12.2, 2.0), (13.6, 1.5), (12.0, 4.8), (8.0, 4.8), (5.0, 4.6), (0.9, 4.4), (13.6, 4.4))]


def views():
    folder = p.save()
    things = p.things()

    def eye(e, t, size=(800, 500), fov=75, **kw):
        return scene.picture(things, world(e), world(t), size, fov, **kw)

    eye((5.6, 0.45, 2.05), (10.5, 5.2, 0.9), (1600, 900), 95).save(os.path.join(folder, 'progress.png'))
    shots = [eye((8.1, -11.0, 2.0), (8.1, 0, 2.0), fov=75), eye((0.0, -5.0, 1.7), (9.0, 0.0, 1.6)),
             eye((8.1, 0.4, 1.7), (3.0, 4.5, 0.9), fov=90), eye((8.1, 0.4, 1.7), (12.5, 4.5, 0.9), fov=90),
             eye((5.0, 2.6, 1.7), (0.0, 1.2, 1.1), fov=80), eye((5.2, 3.0, 1.7), (1.5, 5.6, 1.0), fov=85),
             eye((10.4, 1.4, 1.7), (14.9, 3.0, 1.0), fov=90), eye((10.8, 1.8, 1.8), (13.2, 5.6, 1.2), fov=85),
             eye((7.0, 1.6, 1.7), (8.6, 5.6, 1.6), fov=80), eye((8.6, 3.0, 1.6), (3.0, 0.0, 1.2), fov=90),
             eye((8.0, 3.0, 1.6), (13.0, 0.0, 1.2), fov=90), eye((11.8, 4.9, 1.7), (5.0, 3.6, 0.9), fov=85),
             eye((1.6, 3.8, 2.0), (0.3, 5.4, 0.6), fov=95), eye((14.3, 2.6, 1.8), (6.0, 2.0, 1.1), fov=85),
             eye((7.45, 2.8, 30), (7.45, 2.85, 0), fov=30, cut=world((0, 0, 2.4))[2]),
             eye((7.45, 2.8, 30), (7.45, 2.85, 0), fov=30, cut=world((0, 0, 1.2))[2], collision=True),
             eye((8.1, -2.2, 1.6), (8.1, 0.0, 1.3)), eye((6.6, -1.2, 1.7), (8.3, 0.0, 1.2)),
             eye((4.4, -2.4, 1.7), (4.4, 0.0, 1.8), fov=75), eye((12.55, -2.4, 1.7), (12.55, 0.0, 1.8), fov=75)]
    shots += [eye((7.6, 0.9, 1.5), (7.35, 0.0, 1.2), fov=70), eye((8.6, 0.9, 1.9), (8.9, 0.0, 2.3), fov=70),
              eye((13.2, 1.5, 1.4), (14.6, 1.6, 0.6), fov=70), eye((13.0, 4.0, 1.7), (14.9, 5.2, 1.0), fov=80)]
    sheet = Image.new('RGB', (1600, 500 * len(shots) // 2))
    for i, s in enumerate(shots):
        sheet.paste(s, (800 * (i % 2), 500 * (i // 2)))
    sheet.save(os.path.join(folder, 'views.png'))


# The row of shops is only a front, 3 m deep with its sign. The building behind it is the hotel block: the tower over the
# row reaches back to the fronts on the north side. For the check of points outside the building we give it the walls and the
# ceiling of that block: (from, to) in the world, along x from one end of the row to the other, along y from our brick front to
# the north front, and up to the underside of the tower.
BLOCK = ((2404.6, 2065.5, 9.0), (2490.7, 2123.2, 16.2))


def block_faces():
    out = []
    for axis, side in ((0, 0), (0, 1), (1, 0), (1, 1), (2, 1)):
        a, b = [i for i in range(3) if i != axis]
        q = np.full((4, 3), BLOCK[side][axis])
        q[:, a] = [BLOCK[i][a] for i in (0, 1, 1, 0)]
        q[:, b] = [BLOCK[i][b] for i in (0, 0, 1, 1)]
        out += [q[[0, 1, 2]], q[[0, 2, 3]]]
    return np.array(out).reshape(-1, 3, 3)


class Whole:
    parts = p.in_game.parts      # kit/textures.py reads them
    solid = staticmethod(block_faces)


p.in_game = Whole

if __name__ == '__main__':
    # The kit reads textures from several threads, which fails when two write the same new one. Read each once before.
    for t in p.things():
        for part in t.parts:
            for material in part.materials:
                if material['texture']:
                    txd.image(t.archive, material['texture'])
    views()
    problems = sets.clashes(p) + p.check(EYES)
    print('\n'.join(problems) or 'every check passed')
    print(p.save())
    print('music: jukebox at world %s' % np.round(world(JUKE_FRONT), 2).tolist())
    for model, at, up, look, anim, what in CROWD:
        print('ped %d %s at %s heading %d: %s' % (model, what, np.round(world((*at, 1.0 + up)), 2).tolist(), heading(*look), anim))
