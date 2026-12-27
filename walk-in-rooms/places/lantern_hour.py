"""The Lantern Hour: a pirate station in a lumber shed on a ridge, which has sent one radio play every Sunday since 1961.

Three voices told the plays. Two are left, Mags and Leland. Vernon's part is still typed every week, his script lies on his chair,
and at his lines the others wait.

One room: the studio with its round table under a hung carpet, egg trays on the walls, the home-made transmitter under the window
to the aerial, the tapes, a kitchen corner and the wall of letters. Everything is in the frame of the building, which is turned by
270 degrees: the front with the barn doors is at -y, the back window at +y, and +x is to the right of somebody who comes in.

The shed is on the map twice, so ours gets its own number and `Swap` puts it here. Urbanize sits a logger down inside the shed, at
(4.47, -1.56). The wall at x = 3.9 closes that end off, so nobody meets him in the studio."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import dff
import life
import pictures
import scene
import sets
import txd
from place import Place

p = Place('LanternHour', 'ce_loghut1', (-435.8, -63.5), 100860)
building = p.building
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'LanternHour')

F = 0.04                        # our floor
END = 3.90                      # the wall that closes the far end, seen from -x
TABLE = (-2.95, 0.10)
SEATS = {'vernon': 90, 'mags': 204, 'leland': 336}      # where each chair is, in degrees around the table
SEAT_OUT = 0.94
DOOR_X = (0.03, 0.92)           # the opening of our door
WINDOW = (1.45, 2.55, 1.05, 2.02)       # the front window: x from, x to, z from, z to
AERIAL_WINDOW = (-1.25, 0.15, 1.30, 2.18)
RED, BLUE, GREEN = (176, 44, 36), (38, 72, 150), (52, 118, 58)


def back_y(x):
    """Just inside the back wall of the shed, which is not quite flat."""
    return 1.85 - 0.019 * x

def front_y(x):
    return -1.62 - min(max((x + 4.8) / 4.6, 0), 1) * 0.18


def roof(x, y):
    """The underside of the roof. The ridge runs from front to back at x = 1.37."""
    t = (min(max(y, -1.8), 1.8) + 1.8) / 3.6
    ridge = 3.70 + 0.15 * t
    if x >= 1.37:
        return ridge + (x - 1.37) / 3.17 * (2.63 + 0.34 * t - ridge)
    return ridge + (1.37 - x) / 6.36 * (2.84 - 0.29 * t - ridge)


# ---------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def grain(image, seed=1, amount=5):
    noise = np.random.default_rng(seed).normal(0, amount, (image.size[1], image.size[0], 1))
    return Image.fromarray(np.clip(np.asarray(image.convert('RGB')) + noise, 0, 255).astype(np.uint8))


def egg_tray():
    """A tray for thirty eggs, lit from above: round hollows between blunt points."""
    n = 256
    y, x = np.mgrid[0:n, 0:n] / n
    hollow = np.cos(2 * math.pi * 5 * x) * np.cos(2 * math.pi * 5 * y)
    bumps = np.abs(hollow) ** 0.7 * np.sign(hollow)
    gy, gx = np.gradient(bumps)
    light = 205 + 34 * bumps - 420 * gy - 260 * gx
    edge = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))
    light = light * np.clip(0.55 + edge * 12, 0, 1)
    return grain(Image.fromarray(np.clip(light, 40, 250).astype(np.uint8)).convert('RGB'), 3, 11)


p.texture('rp_eggs', egg_tray(), plain=True)
p.texture('rp_barn', like=('ce_farmxref', 'sw_barnwood4'))

# Three carpets of the game on one texture, side by side.
carpets = Image.new('RGB', (1024, 512))
for i, (archive, name, box) in enumerate((('gb_rugs01', 'gb_livingrug02', (0.0, 0.0, 0.5, 1.0)), ('gb_bedrmrugs01', 'gb_rugbedroom02', (0.5, 0.0, 1.0, 1.0)),
                                          ('gb_bedrmrugs01', 'gb_rugbedroom03', (0.0, 0.0, 1.0, 1.0)))):
    carpets.paste(pictures.crop(archive, name, box, (256, 512)).convert('RGB'), (256 * i, 0))
p.texture('rp_rugs', carpets, plain=True)

SHEET = {}
sheet = Image.new('RGB', (1024, 1024), (228, 220, 196))
draw = ImageDraw.Draw(sheet)


def cell(name, left, top, width, height, ground=(234, 228, 206)):
    SHEET[name] = (left, top, width, height)
    draw.rectangle((left, top, left + width - 1, top + height - 1), fill=ground)
    return left, top, width, height


def centred(x, y, words, face, fill, width):
    assert draw.textlength(words, font=face) <= width * 0.92, (words, 'runs over its paper', draw.textlength(words, font=face), width)
    draw.text((x, y), words, font=face, fill=fill, anchor='mm')


def typed(x, y, words, size, fill, width, name='cour'):
    face = font(size, name)
    assert draw.textlength(words, font=face) <= width, (words, 'runs over its paper', draw.textlength(words, font=face), width)
    draw.text((x, y), words, font=face, fill=fill, anchor='lm')


def script_page(name, left, top, marked, who, note=None):
    """One page of the play, with the lines of one voice marked in their colour."""
    x, y, w, h = cell(name, left, top, 240, 320, (238, 234, 220))
    centred(x + w / 2, y + 24, 'THE MAN WHO SOLD FOG', font(16, 'courbd'), (40, 36, 32), w)
    centred(x + w / 2, y + 44, 'part 213', font(15, 'cour'), (40, 36, 32), w)
    soft = {RED: (236, 170, 160), BLUE: (170, 190, 232), GREEN: (176, 220, 170)}[marked]
    lines = (('LAMPLIGHTER', 'You sold her fog.'), ('MRS. QUILL', 'A whole jar of it.'), ('THE MAN', 'She asked for a jar.'),
             ('MRS. QUILL', 'Is it still in there?'), ('THE MAN', 'Never open one.'), ('LAMPLIGHTER', 'Somebody has.'),
             ('THE MAN', '...then run.'))
    mine = {RED: 'MRS. QUILL', BLUE: 'LAMPLIGHTER', GREEN: 'THE MAN'}[marked]
    for i, (voice, line) in enumerate(lines):
        yy = y + 72 + 30 * i
        if voice == mine:
            draw.rectangle((x + 10, yy - 10, x + w - 11, yy + 16), fill=soft)
        typed(x + 14, yy - 2, voice, 12, (30, 28, 26), w - 24, 'courbd')
        typed(x + 14, yy + 9, line, 13, (30, 28, 26), w - 24)
    centred(x + w / 2, y + h - 34, note or who, font(24 if note else 26, 'Inkfree'), marked, w)


script_page('red', 0, 0, RED, 'Mags')
script_page('blue', 240, 0, BLUE, 'Leland')
script_page('green', 480, 0, GREEN, 'Vernon', 'Vernon - we wait')

x, y, w, h = cell('station', 720, 0, 304, 200, (58, 36, 24))
draw.rectangle((x + 8, y + 8, x + w - 9, y + h - 9), outline=(222, 188, 112), width=4)
centred(x + w / 2, y + 50, 'THE LANTERN', font(34, 'georgiab'), (244, 214, 140), w)
centred(x + w / 2, y + 92, 'HOUR', font(34, 'georgiab'), (244, 214, 140), w)
centred(x + w / 2, y + 138, 'a play every Sunday', font(24, 'georgiai'), (236, 222, 190), w)
centred(x + w / 2, y + 170, 'since 1961', font(24, 'georgiai'), (236, 222, 190), w)

x, y, w, h = cell('joke', 720, 200, 304, 190, (236, 214, 120))
for i, line in enumerate(('If anybody from the', 'government asks,', 'we are a', 'BEEKEEPING CLUB.')):
    centred(x + w / 2, y + 34 + 40 * i, line, font(28, 'Inkfree'), (36, 30, 60), w)

x, y, w, h = cell('desk_note', 192, 784, 304, 230, (240, 236, 222))
for i, line in enumerate(('Sunday, part 213.', "Typed Vernon's pages", 'as usual.', 'Leave him the pauses.', '- M.')):
    centred(x + w / 2, y + 30 + 42 * i, line, font(26, 'Inkfree'), (30, 30, 70), w)

for i, (word, colour) in enumerate((('WAIT', (150, 30, 24)), ('SPEAK', (36, 104, 46)))):
    x, y, w, h = cell(word, 192 * i, 320, 192, 64, (232, 226, 200))
    centred(x + w / 2, y + 32, word, font(36), colour, w)

# The cards on the edges of the tape shelves.
TAPES = ('THE MAN WHO SOLD FOG  1-52', 'THE MAN WHO SOLD FOG  53-108', 'THE MAN WHO SOLD FOG  109-160', 'THE MAN WHO SOLD FOG  161-212',
         "THE WIDOW OF PIER NINE  '61-'66", "NIGHT BUS TO NOWHERE  '67-'74", "THE CLOCKWORK SHERIFF  '75-'83")
for i, words in enumerate(TAPES):
    x, y, w, h = cell('tape%d' % i, 0, 384 + 40 * i, 480, 40, (232, 224, 198) if i < 4 else (214, 222, 214))
    draw.rectangle((x, y, x + w - 1, y + h - 1), outline=(90, 70, 50), width=2)
    centred(x + w / 2, y + 20, words, font(23, 'courbd'), (40, 30, 24), w)

# Backs of the tape boxes: a strip with a number written by hand.
for i in range(8):
    x, y, w, h = cell('spine%d' % i, 480 + 30 * i, 384, 30, 160, ((176, 54, 44), (52, 90, 130), (196, 170, 118), (70, 106, 74))[i % 4])
    draw.rectangle((x + 4, y + 20, x + w - 5, y + 110), fill=(236, 230, 208))
    mark = ('FOG', 'FOG', 'FOG', 'FOG', 'W.9', 'BUS', 'SHF', '')[i]
    draw.text((x + w / 2, y + 40), mark, font=font(12, 'courbd'), fill=(30, 26, 20), anchor='mm')

# Letters from listeners.
HANDS = (('The Lantern Hour', 'c/o the log yard', 'Red County'), ('To the fog people', 'on the ridge', ''), ('Mrs. Quill', 'The Lantern Hour', 'by Dillimore'),
         ('DEAR VOICES', 'P.O. Box 6', 'Blueberry'), ('For Vernon', '', ''), ('The Sunday play', 'Fern Ridge way', ''))
for i, lines in enumerate(HANDS):
    left, top = 480 + 180 * (i % 3), 544 + 110 * (i // 3)
    x, y, w, h = cell('letter%d' % i, left, top, 180, 110, ((238, 232, 214), (214, 190, 146), (206, 220, 226))[i % 3])
    draw.rectangle((x + w - 40, y + 8, x + w - 10, y + 44), fill=((160, 40, 36), (36, 90, 130), (70, 120, 70))[i % 3], outline=(245, 242, 230), width=3)
    for k, line in enumerate(lines):
        centred(x + w / 2 - 8, y + 50 + 22 * k, line, font(17, 'Inkfree'), (32, 30, 56), w)

x, y, w, h = cell('dial', 0, 672, 224, 112, (214, 190, 130))
for k in range(13):
    draw.line((x + 16 + 16 * k, y + 22, x + 16 + 16 * k, y + 52 - 10 * (k % 2)), fill=(50, 36, 20), width=3)
draw.line((x + 128, y + 12, x + 128, y + 70), fill=(176, 30, 24), width=4)
centred(x + w / 2, y + 86, '54   8   11   14   16', font(20), (50, 36, 20), w)

x, y, w, h = cell('meter', 224, 672, 144, 112, (236, 232, 214))
for k in range(9):
    a = math.radians(150 - 15 * k)
    draw.line((x + 72 + 62 * math.cos(a), y + 100 - 62 * math.sin(a), x + 72 + 76 * math.cos(a), y + 100 - 76 * math.sin(a)), fill=(30, 30, 30), width=3)
draw.line((x + 72, y + 100, x + 104, y + 36), fill=(176, 30, 24), width=4)
centred(x + w / 2, y + 82, 'OUTPUT', font(18), (30, 30, 30), w)

x, y, w, h = cell('calendar', 0, 784, 192, 240, (236, 232, 220))
draw.rectangle((x, y, x + w - 1, y + 54), fill=(52, 76, 100))
centred(x + w / 2, y + 28, 'OCTOBER 1992', font(20), (244, 236, 218), w)
for k in range(31):
    cx, cy = x + 22 + 25 * ((k + 4) % 7), y + 80 + 28 * ((k + 4) // 7)
    draw.text((cx, cy), str(k + 1), font=font(15, 'arial'), fill=(40, 38, 36), anchor='mm')
    if (k + 4) % 7 == 0:        # the Sundays
        draw.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), outline=(176, 36, 30), width=3)
centred(x + w / 2, y + 228, '8 p.m. - on the air', font(20, 'Inkfree'), (40, 40, 80), w)
p.texture('rp_sheet', grain(sheet, 7, 3))

# The map of the state with the places where the letters come from.
MAP = 1024
state = pictures.state_map(size=(MAP, MAP))
d = ImageDraw.Draw(state)
PINS = ((-436, -64), (240, -150), (1300, 250), (-2000, -100), (-2400, 2300), (2200, -1700), (1600, 1500), (-800, 1600), (-2100, -2400), (300, 1100))
for i, (wx, wy) in enumerate(PINS):
    u, v = pictures.on_map(wx, wy, (-3000, -3000), (3000, 3000), (MAP, MAP))
    if i:
        d.line((u, v) + pictures.on_map(*PINS[0], (-3000, -3000), (3000, 3000), (MAP, MAP)), fill=(186, 40, 32), width=3)
    d.ellipse((u - 9, v - 9, u + 9, v + 9), fill=(196, 36, 28) if i else (250, 214, 60), outline=(40, 20, 10), width=3)
p.texture('rp_map', state)


# ---------------------------------------------------------------------------------------------- the building
def holed(thing, boxes):
    parts, solid = thing.parts, thing.collision
    for low, high in boxes:
        parts = [cut.part(q, low, high) for q in parts]
        solid = cut.collision(solid, low, high)
    return scene.Thing(thing.name, thing.archive, thing.position, thing.rows, parts, solid, thing.number, thing.quaternion)


ax0, ax1, az0, az1 = AERIAL_WINDOW
ours = holed(building, [((ax0, 1.55, az0), (ax1, 2.6, az1))])
p.model(ours, 'ar_lantern_shed')
p.context[p.context.index(building)] = p.building = ours
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (building.number, ours.number, *building.position))

# ---------------------------------------------------------------------------------------------- our own model
kit = sets.Set(p, 'station', (0, 0, 0), -90, 12)        # its frame is the frame of the building
m = kit.mesh
rnd = random.Random(61)
WOOD, STEEL, WHITE = sets.WOOD, sets.STEEL, sets.WHITE
for name in (WOOD, STEEL, WHITE):
    kit.texture(name)


def uv_of(name):
    x, y, w, h = SHEET[name]
    return ((x + 0.5) / 1024, (y + 0.5) / 1024, (x + w - 0.5) / 1024, (y + h - 0.5) / 1024)


def panel(name, middle, facing, width, height, lean=0.0, tilt=0.0):
    """A paper of the sheet, upright, seen from `facing` degrees (0 is +x). tilt: turned a little on its pin, in degrees."""
    a = math.radians(facing)
    out = np.array((math.cos(a), math.sin(a), 0.0))
    right = np.array((-out[1], out[0], 0.0))
    up = np.array((0.0, 0.0, 1.0))
    t = math.radians(tilt)
    right, up = right * math.cos(t) + up * math.sin(t), up * math.cos(t) - right * math.sin(t)
    middle = np.asarray(middle, float)
    u, v = right * width / 2, up * height / 2 - out * lean / 2
    u0, v0, u1, v1 = uv_of(name)
    m.face([middle - u - v, middle + u - v, middle + u + v, middle - u + v], out, 'rp_sheet', uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=1.05)


def flat(name, x, y, z, width, depth, turn=0.0):
    """A paper that lies flat. It is read by somebody who looks towards `turn` + 90 degrees."""
    a = math.radians(turn)
    right, up = np.array((math.cos(a), math.sin(a), 0)) * width / 2, np.array((-math.sin(a), math.cos(a), 0)) * depth / 2
    c = np.array((x, y, z), float)
    u0, v0, u1, v1 = uv_of(name)
    m.face([c - right - up, c + right - up, c + right + up, c - right + up], (0, 0, 1), 'rp_sheet', uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=1.05)


def box(low, high, texture=WOOD, colour=(255, 255, 255), solid=False, tile=1.0, **more):
    m.box(low, high, texture, colour, tile, solid, **more)


def disc(x, y, z, radius, colour, texture=None, sides=10, up=1, light=None):
    ring = [(x + radius * math.cos(k * 2 * math.pi / sides), y + radius * math.sin(k * 2 * math.pi / sides), z) for k in range(sides)]
    m.face(ring, (0, 0, up), texture or WHITE, colour, 0.5, light=light)


def wire(points, radius=0.008, colour=(36, 34, 32), sides=3):
    for a, b in zip(points, points[1:]):
        m.rod(a, b, radius, WHITE, colour, sides=sides, caps=False)


def mug(x, y, z, colour, facing=0.0, coffee=True):
    """A mug of 10 cm with its handle towards `facing`. Empty, we see its inner side and its bottom."""
    m.vessel((x, y, z), 0.095, 0.037, 0.042, 0.07 if coffee else 0.008, colour, (78, 46, 28) if coffee else colour, texture=WHITE, sides=9)
    a = math.radians(facing)
    out = np.array((math.cos(a), math.sin(a), 0))
    at = np.array((x, y, z))
    wire([at + out * 0.04 + (0, 0, 0.075), at + out * 0.07 + (0, 0, 0.068), at + out * 0.07 + (0, 0, 0.035), at + out * 0.04 + (0, 0, 0.025)], 0.007, colour, 4)


def tin(x, y, z, colour, radius=0.06, high=0.15, filling=None):
    """A tin with a lid, or an open one with something in it."""
    if filling:
        m.vessel((x, y, z), high, radius, radius, high * 0.55, colour, filling, texture=STEEL, filling_texture=WHITE, sides=9)
    else:
        m.rod((x, y, z), (x, y, z + high), radius, STEEL, colour, sides=9, caps=False)
        disc(x, y, z + high, radius, (170, 170, 172), STEEL, 9)
    m.rod((x, y, z + high * 0.28), (x, y, z + high * 0.7), radius + 0.003, WHITE, (232, 224, 200), sides=9, caps=False)


# ---- the floor, and the wall that closes the far end
FLOOR_CORNERS = [(-4.82, front_y(-4.8), F), (-0.2, -1.81, F), (END, -1.81, F), (END, back_y(END), F), (-4.82, 2.0, F)]
m.face(FLOOR_CORNERS, (0, 0, 1), WOOD, (176, 140, 106), 1.3)
m.solid((-4.8, -1.8, F - 0.1), (END, 1.9, F))
ends = [(END, -1.82, F), (END, back_y(END) + 0.02, F), (END, back_y(END) + 0.02, roof(END, 1.8) + 0.02), (END, -1.82, roof(END, -1.8) + 0.02)]
m.face(ends, (-1, 0, 0), 'rp_barn', (236, 224, 208), 1.6)
m.solid((END, -1.85, 0), (END + 0.1, 1.9, 3.0))

# ---- the front of the shed: the barn doors stay open as they were, and behind them there is a plank wall with a door and a window
WX0, WX1, WZ0, WZ1 = WINDOW
for x0, x1, z0, z1 in ((-0.2, DOOR_X[0], 0.0, 2.36), (DOOR_X[1], WX0, 0.0, 2.36), (WX1, 2.75, 0.0, 2.36),
                       (DOOR_X[0], DOOR_X[1], F + 2.07, 2.36), (WX0, WX1, 0.0, WZ0), (WX0, WX1, WZ1, 2.36)):
    box((x0, -1.975, z0), (x1, -1.80, z1), 'rp_barn', solid=True, tile=1.6, skip=('x' if x0 == -0.2 else '') + ('X' if x1 == 2.75 else ''),
        faces={'Y': {'colour': (236, 224, 208)}})
box((DOOR_X[0], -2.02, -0.04), (DOOR_X[1], -1.78, F + 0.004), WOOD, (112, 84, 60), solid=True, skip='z')
# the trim of the window, inside and outside
for y0, y1 in ((-2.005, -1.975), (-1.80, -1.765)):
    for x0, x1, z0, z1 in ((WX0 - 0.07, WX0, WZ0 - 0.07, WZ1 + 0.07), (WX1, WX1 + 0.07, WZ0 - 0.07, WZ1 + 0.07),
                           (WX0, WX1, WZ0 - 0.07, WZ0), (WX0, WX1, WZ1, WZ1 + 0.07)):
        box((x0, y0, z0), (x1, y1, z1), WOOD, (206, 196, 168))
box(((WX0 + WX1) / 2 - 0.02, -1.905, WZ0), ((WX0 + WX1) / 2 + 0.02, -1.865, WZ1), WOOD, (206, 196, 168))
# a tin box for letters, outside between the door and the window, where no leaf of the barn doors stands before it
box((1.06, -2.11, 1.02), (1.24, -1.975, 1.34), STEEL, (150, 46, 38), skip='Y')
box((1.08, -2.116, 1.24), (1.22, -2.11, 1.265), WHITE, (30, 28, 26), skip='Y')

# ---- the window to the aerial, in the back wall
for x0, x1, z0, z1 in ((ax0 - 0.08, ax0 + 0.04, az0 - 0.08, az1 + 0.08), (ax1 - 0.04, ax1 + 0.08, az0 - 0.08, az1 + 0.08),
                       (ax0 + 0.04, ax1 - 0.04, az0 - 0.08, az0 + 0.04), (ax0 + 0.04, ax1 - 0.04, az1 - 0.04, az1 + 0.08)):
    box((x0, back_y((x0 + x1) / 2) - 0.04, z0), (x1, 2.22, z1), WOOD, (206, 196, 168))
box(((ax0 + ax1) / 2 - 0.02, 2.0, az0), ((ax0 + ax1) / 2 + 0.02, 2.04, az1), WOOD, (206, 196, 168))


# ---- egg trays on the walls of the studio
TINTS = ((214, 200, 170), (178, 196, 170), (196, 176, 148), (168, 188, 200), (222, 190, 164), (206, 206, 196))


def trays(start, end, normal, rows, z0=0.62, size=0.58):
    """Columns of egg trays from `start` to `end` (x, y) on a wall, 4 cm thick."""
    start, end, normal = np.array((*start, 0.0)), np.array((*end, 0.0)), np.array((*normal, 0.0))
    length = np.linalg.norm(end - start)
    along = (end - start) / length
    count = int(length / size)
    step = length / count
    for i in range(count):
        for k in range(rows):
            a, b = start + along * (i * step + 0.008), start + along * ((i + 1) * step - 0.008)
            low, high = z0 + k * size + 0.008, z0 + (k + 1) * size - 0.008
            front = normal * (0.035 + 0.008 * ((i + k) % 2))
            tint = TINTS[rnd.randrange(len(TINTS))]
            quad = [a + front + (0, 0, low), b + front + (0, 0, low), b + front + (0, 0, high), a + front + (0, 0, high)]
            uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
            if (i + k) % 2:
                uv = uv[1:] + uv[:1]
            m.face(quad, normal, 'rp_eggs', tint, uv=uv, light=1.0)
            dim = tuple(int(c * 0.6) for c in tint)
            for p0, p1, out in ((quad[3], quad[2], (0, 0, 1)), (quad[0], quad[1], (0, 0, -1)), (quad[0], quad[3], -along), (quad[1], quad[2], along)):
                m.face([p0, p1, p1 - front, p0 - front], out, WHITE, dim)


trays((-4.83, -1.52), (-4.83, 1.9), (1, 0), 3)
trays((-4.72, back_y(-4.72) - 0.005), (-1.62, back_y(-1.62) - 0.005), (0, -1), 3)
trays((-4.72, front_y(-4.72) + 0.005), (-0.36, front_y(-0.36) + 0.005), (0, 1), 3)


def hung_rug(which, middle, normal, width, height, rod=True):
    """A carpet of the sheet of carpets on a wall, on a pole."""
    n = np.array((*normal, 0.0))
    right = np.array((-n[1], n[0], 0.0))
    c = np.array(middle, float)
    u0, u1 = which / 4 + 0.004, (which + 1) / 4 - 0.004
    corners = [c - right * width / 2 - (0, 0, height / 2), c + right * width / 2 - (0, 0, height / 2),
               c + right * width / 2 + (0, 0, height / 2), c - right * width / 2 + (0, 0, height / 2)]
    m.face(corners, n, 'rp_rugs', uv=[(u0, 1), (u1, 1), (u1, 0), (u0, 0)], light=1.0)
    if rod:
        top = c + (0, 0, height / 2 + 0.01)
        m.rod(top - right * (width / 2 + 0.08), top + right * (width / 2 + 0.08), 0.018, WOOD, (120, 90, 62), sides=5)


hung_rug(0, (-3.05, back_y(-3.05) - 0.085, 1.45), (0, -1), 1.35, 1.65)
hung_rug(1, (-1.0, front_y(-1.0) + 0.08, 1.42), (0, 1), 0.95, 1.75)
hung_rug(2, (-3.35, front_y(-3.35) + 0.085, 1.35), (0, 1), 1.2, 1.5)


def floor_rug(which, x0, y0, x1, y1, z):
    u0, u1 = which / 4 + 0.004, (which + 1) / 4 - 0.004
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1), 'rp_rugs', (214, 204, 196), uv=[(u0, 0), (u0, 1), (u1, 1), (u1, 0)])


floor_rug(0, -4.35, -1.15, -1.55, 1.45, F + 0.012)
floor_rug(2, -0.15, -1.55, 1.1, -0.55, F + 0.01)

# ---- the beams, and the carpet that hangs over the table so that the voices do not ring
for x in (-1.5, 1.37):
    box((x - 0.06, front_y(x), 2.62), (x + 0.06, back_y(x), 2.74), WOOD, (116, 88, 62))
CX0, CX1, CY0, CY1, CZ = -3.95, -1.95, -0.85, 1.1, 2.42
for up, light in ((-1, 0.9), (1, 0.8)):
    u0, u1 = 0.004, 1 / 4 - 0.004
    mid = (CY0 + CY1) / 2
    for a, b, za, zb, va, vb in ((CY0, mid, CZ, CZ - 0.12, 0, 0.5), (mid, CY1, CZ - 0.12, CZ, 0.5, 1)):    # it sags in the middle
        m.face([(CX0, a, za), (CX1, a, za), (CX1, b, zb), (CX0, b, zb)], (0, 0, up), 'rp_rugs', (200, 180, 170),
               uv=[(u0, va), (u1, va), (u1, vb), (u0, vb)], light=light)
for x in (CX0, CX1):
    for y in (CY0, CY1):
        wire([(x, y, CZ), (x, y, roof(x, y))], 0.006, (170, 144, 100))


def shade(x, y, z, colour=(214, 128, 66)):
    """A home-made lamp: a shade of tin on a cord, with a warm bulb."""
    wire([(x, y, z + 0.14), (x, y, roof(x, y))], 0.006)
    m.rod((x, y, z), (x, y, z + 0.14), 0.19, WHITE, colour, sides=10, caps=False, end_radius=0.05, inside=True)
    disc(x, y, z + 0.14, 0.05, colour, sides=10)
    m.rod((x, y, z + 0.02), (x, y, z + 0.09), 0.045, WHITE, (255, 236, 176), sides=6, end_radius=0.02)


shade(TABLE[0], TABLE[1], 1.93)
shade(1.75, -0.65, 2.15, (92, 128, 112))
shade(-0.55, 0.95, 2.25)

# ---- the round table with the microphone
TX, TY = TABLE
TOP = F + 0.74
m.rod((TX, TY, TOP - 0.045), (TX, TY, TOP), 0.50, WOOD, (168, 116, 74), sides=20)
m.rod((TX, TY, F + 0.05), (TX, TY, TOP - 0.045), 0.06, WOOD, (112, 78, 52), sides=8, caps=False)
for k in range(3):
    a = math.radians(30 + 120 * k)
    box_end = (TX + 0.3 * math.cos(a), TY + 0.3 * math.sin(a), F + 0.02)
    m.rod((TX, TY, F + 0.16), box_end, 0.035, WOOD, (112, 78, 52), sides=5)
disc(TX, TY, TOP + 0.002, 0.26, (60, 92, 70), sides=16)        # the green cloth that stops the knocks
m.solid((TX - 0.3, TY - 0.3, F), (TX + 0.3, TY + 0.3, TOP))
# the microphone: a heavy foot, a neck, and the ribbon head in its cage, which faces the room
m.rod((TX, TY, TOP), (TX, TY, TOP + 0.035), 0.085, STEEL, (60, 60, 64), sides=10)
m.rod((TX, TY, TOP + 0.035), (TX, TY, TOP + 0.2), 0.014, STEEL, sides=6, caps=False)
box((TX - 0.065, TY - 0.035, TOP + 0.2), (TX + 0.065, TY + 0.035, TOP + 0.37), STEEL, (188, 190, 196))
for k in range(5):
    for y in (TY - 0.038, TY + 0.035):
        box((TX - 0.055, y, TOP + 0.218 + 0.03 * k), (TX + 0.055, y + 0.003, TOP + 0.23 + 0.03 * k), STEEL, (50, 50, 56), skip='Y' if y < TY else 'y')
m.rod((TX, TY, TOP + 0.37), (TX, TY, TOP + 0.4), 0.04, STEEL, (188, 190, 196), sides=8)
wire([(TX, TY + 0.08, TOP + 0.008), (TX + 0.15, TY + 0.5, TOP + 0.008), (TX + 0.17, TY + 0.56, TOP - 0.02), (TX + 0.3, TY + 0.6, F + 0.015),
      (-1.7, 1.45, F + 0.015), (-1.36, 1.55, F + 0.015), (-1.3, 1.62, F + 0.76)])


def seat_at(who):
    a = math.radians(SEATS[who])
    return TX + SEAT_OUT * math.cos(a), TY + SEAT_OUT * math.sin(a)


# the scripts and mugs of the two who are left, before their chairs
for who, page, colour in (('mags', 'red', (190, 60, 50)), ('leland', 'blue', (58, 92, 150))):
    a = math.radians(SEATS[who])
    out, side = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
    q = np.array(TABLE) + out * 0.33
    flat(page, q[0], q[1], TOP + 0.006, 0.21, 0.29, SEATS[who] + 90)
    hand = 1 if who == 'mags' else -1         # Leland is left-handed, so the two mugs never cover a script
    r = q - side * 0.19 * hand - out * 0.06
    mug(r[0], r[1], TOP, colour, SEATS[who] - 60)
    s = q + side * 0.16 * hand
    wire([(s[0] - 0.07, s[1] + 0.02, TOP + 0.012), (s[0] + 0.05, s[1] - 0.03, TOP + 0.012)], 0.006,
         RED if who == 'mags' else BLUE, 5)       # the pencil for the marks
# Vernon's place: his mug is turned down, and his script lies on his chair
vx, vy = seat_at('vernon')
m.rod((TX + 0.17, TY + 0.36, TOP), (TX + 0.17, TY + 0.36, TOP + 0.095), 0.042, WHITE, (76, 132, 82), sides=9, caps=False, end_radius=0.037)
disc(TX + 0.17, TY + 0.36, TOP + 0.095, 0.037, (60, 108, 66), sides=9)
flat('green', vx, vy - 0.06, F + 0.618, 0.24, 0.32, 8)
for dx in (-0.04, 0.04):        # his reading glasses on it
    m.rod((vx + 0.03 + dx, vy - 0.12, F + 0.622), (vx + 0.03 + dx, vy - 0.12, F + 0.63), 0.028, STEEL, (60, 50, 40), sides=8, caps=False)
wire([(vx + 0.02, vy - 0.12, F + 0.627), (vx + 0.04, vy - 0.12, F + 0.627)], 0.004, (60, 50, 40))

# ---- the two lamps of the studio, on the wall that all three see
box((-4.81, -0.33, 1.84), (-4.72, 0.55, 2.2), WOOD, (96, 68, 46), skip='x')
for y, colour, word in ((-0.11, (255, 62, 44), 'WAIT'), (0.33, (64, 120, 70), 'SPEAK')):
    m.rod((-4.72, y, 2.07), (-4.68, y, 2.07), 0.075, STEEL, (110, 110, 112), sides=10, caps=False)
    m.rod((-4.72, y, 2.07), (-4.665, y, 2.07), 0.06, WHITE, colour, sides=10, end_radius=0.035)
    panel(word, (-4.716, y, 1.905), 0, 0.2, 0.068)
panel('station', (-4.77, 1.25, 1.75), 0, 0.62, 0.41, tilt=-2)

# ---- the transmitter on its bench, under the window to the aerial
BX0, BX1 = -1.4, 0.3
BY = 1.3
BENCH = F + 0.78
box((BX0, BY, BENCH - 0.05), (BX1, back_y(BX0) - 0.05, BENCH), WOOD, (150, 112, 76))
for x in (BX0 + 0.03, BX1 - 0.09):
    for y in (BY + 0.03, back_y(BX1) - 0.14):
        box((x, y, F), (x + 0.06, y + 0.06, BENCH - 0.05), WOOD, (112, 82, 56))
m.solid((BX0, BY, F), (BX1, 1.85, BENCH + 0.35))
# the chassis with its valves, and the front plate with the dials
box((-0.72, 1.45, BENCH), (0.2, 1.78, BENCH + 0.11), STEEL, (96, 110, 104))
box((-0.72, 1.43, BENCH), (0.2, 1.45, BENCH + 0.3), STEEL, (58, 62, 66))
panel('dial', (-0.44, 1.426, BENCH + 0.17), 270, 0.36, 0.18)
panel('meter', (-0.03, 1.426, BENCH + 0.18), 270, 0.21, 0.163)
for x in (-0.62, -0.47, -0.27, 0.1):
    m.rod((x, 1.43, BENCH + 0.045), (x, 1.40, BENCH + 0.045), 0.025, WHITE, (34, 30, 28), sides=8)
m.rod((0.14, 1.43, BENCH + 0.27), (0.14, 1.415, BENCH + 0.27), 0.018, WHITE, (255, 80, 40), sides=8)   # the pilot lamp
for i, (x, high, radius) in enumerate(((-0.6, 0.19, 0.04), (-0.46, 0.19, 0.04), (-0.3, 0.24, 0.052))):
    z = BENCH + 0.11
    m.rod((x, 1.64, z), (x, 1.64, z + 0.04), radius * 0.9, STEEL, (44, 40, 38), sides=8)
    m.rod((x, 1.64, z + 0.04), (x, 1.64, z + high), radius, WHITE, (178, 196, 200), sides=8, caps=False)
    m.rod((x, 1.64, z + high), (x, 1.64, z + high + 0.03), radius, WHITE, (196, 212, 216), sides=8, end_radius=radius * 0.4)
    box((x - 0.012, 1.64 - radius - 0.004, z + 0.07), (x + 0.012, 1.64 - radius - 0.001, z + high - 0.04), WHITE, (255, 150, 40), skip='YZzxX', light=1.38)   # the glowing filament
# the coil of copper wire on two china feet
for k in range(9):
    x = -0.12 + 0.028 * k
    ring = [(x, 1.64 + 0.075 * math.cos(t), BENCH + 0.2 + 0.075 * math.sin(t)) for t in np.arange(9) * math.pi / 4]
    wire(ring, 0.006, (206, 122, 62))
for x in (-0.12, 0.104):
    m.rod((x, 1.64, BENCH + 0.11), (x, 1.64, BENCH + 0.13), 0.02, WHITE, (238, 236, 230), sides=6)
# the tape machine with its two reels
box((-1.34, 1.38, BENCH), (-0.82, 1.78, BENCH + 0.17), STEEL, (122, 92, 70))
for x in (-1.215, -0.945):
    disc(x, 1.6, BENCH + 0.176, 0.12, (150, 152, 156), STEEL, 14)
    disc(x, 1.6, BENCH + 0.178, 0.085 if x < -1 else 0.06, (110, 68, 44), sides=14)
    disc(x, 1.6, BENCH + 0.18, 0.025, (200, 200, 204), STEEL, 8)
    for k in range(3):
        a = k * 2 * math.pi / 3 + x
        m.face([(x + r * math.cos(a + t), 1.6 + r * math.sin(a + t), BENCH + 0.1795) for r, t in ((0.035, -0.3), (0.105, -0.16), (0.105, 0.16), (0.035, 0.3))],
               (0, 0, 1), WHITE, (62, 60, 58))
for k in range(4):
    box((-1.24 + 0.09 * k, 1.392, BENCH + 0.17), (-1.18 + 0.09 * k, 1.43, BENCH + 0.19), WHITE, (226, 222, 206) if k else (176, 44, 36))
# headphones and the log book
for x in (0.1, 0.26):
    m.rod((x, 1.37, BENCH), (x, 1.37, BENCH + 0.045), 0.045, STEEL, (44, 42, 40), sides=10)
wire([(0.1, 1.37, BENCH + 0.045), (0.12, 1.45, BENCH + 0.06), (0.18, 1.49, BENCH + 0.065), (0.24, 1.45, BENCH + 0.06), (0.26, 1.37, BENCH + 0.045)], 0.008, (70, 66, 62), 5)
# the lead from the transmitter up through the frame of the window to the aerial
wire([(0.12, 1.72, BENCH + 0.11), (0.22, 1.86, 1.25), (0.24, back_y(0.24) - 0.05, 2.28), (0.02, back_y(0.02) - 0.05, 2.28), (0.02, 2.3, 2.3)], 0.01, (40, 36, 34), 4)
for z in (1.6, 2.28):
    m.rod((0.23, back_y(0.23) - 0.08, z), (0.23, back_y(0.23), z), 0.022, WHITE, (240, 238, 232), sides=6)
panel('joke', (-1.47, back_y(-1.47) - 0.09, 1.55), 270, 0.27, 0.17, tilt=4)

# ---- the tapes: shelves with boxes on edge, and a card on each board
SX0, SX1 = 0.5, 2.95
LEVELS = (F + 0.08, F + 0.48, F + 0.88, F + 1.28, F + 1.68)
for x in (SX0, (SX0 + SX1) / 2 - 0.02, SX1 - 0.04):
    box((x, back_y(SX1) - 0.3, F), (x + 0.04, back_y(x) - 0.005, F + 2.06), WOOD, (132, 96, 66))
for z in (*LEVELS, F + 2.08):
    box((SX0, back_y(SX1) - 0.3, z - 0.03), (SX1, back_y(SX1) - 0.01, z), WOOD, (150, 110, 76))
m.solid((SX0, back_y(SX1) - 0.3, F), (SX1, 1.9, F + 2.1))
FRONT_OF = back_y(SX1) - 0.27
for level, z in enumerate(LEVELS):
    for half in range(2):
        x = SX0 + 0.06 + half * 1.22
        end = x + 1.1
        while x < end - 0.05:
            wide = rnd.choice((0.045, 0.05, 0.062))
            tall = rnd.choice((0.27, 0.28, 0.28))
            if rnd.random() < 0.05 or x + wide > end:
                x += 0.09
                continue
            # FOG boxes on the left, one mark for each older play on the right, and no mark on the bottom board
            which = 7 if level == 0 else rnd.randrange(4) if half == 0 else 8 - level if level > 1 else 7
            u0, v0, u1, v1 = uv_of('spine%d' % which)
            m.face([(x, FRONT_OF, z), (x + wide - 0.006, FRONT_OF, z), (x + wide - 0.006, FRONT_OF, z + tall), (x, FRONT_OF, z + tall)], (0, -1, 0),
                   'rp_sheet', uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])
            dim = ((132, 40, 34), (40, 68, 98), (148, 128, 90), (52, 80, 56))[which % 4]
            m.face([(x, FRONT_OF, z + tall), (x + wide - 0.006, FRONT_OF, z + tall), (x + wide - 0.006, FRONT_OF + 0.22, z + tall), (x, FRONT_OF + 0.22, z + tall)],
                   (0, 0, 1), WHITE, dim)
            m.face([(x + wide - 0.006, FRONT_OF, z), (x + wide - 0.006, FRONT_OF + 0.22, z), (x + wide - 0.006, FRONT_OF + 0.22, z + tall),
                    (x + wide - 0.006, FRONT_OF, z + tall)], (1, 0, 0), WHITE, dim)
            x += wide
# one card under each row of boxes, on the edge of its board
CARD_Y = back_y(SX1) - 0.303
for i, (half, level) in enumerate(((0, 4), (0, 3), (0, 2), (0, 1), (1, 4), (1, 3), (1, 2))):
    panel('tape%d' % i, (SX0 + 0.62 + half * 1.22, CARD_Y, LEVELS[level] - 0.035), 270, 0.84, 0.07)
# reels that wait for their boxes, on the top board
for k, x in enumerate((0.85, 1.12, 2.3)):
    disc(x, 1.68, F + 2.085 + 0.004 * k, 0.11, (168, 170, 176), STEEL, 12)
    disc(x, 1.68, F + 2.087 + 0.004 * k, 0.05, (112, 70, 46), sides=10)

# ---- the kitchen corner, under the front window
KX0, KX1 = 1.2, 2.95
KY = -1.3
COUNTER = F + 0.86
box((KX0, -1.80, COUNTER - 0.04), (KX1, KY, COUNTER), WOOD, (196, 156, 112))
box((KX0 + 0.04, -1.79, F), (KX0 + 0.09, KY - 0.04, COUNTER - 0.04), WOOD, (128, 94, 66))
box((KX1 - 0.09, -1.79, F), (KX1 - 0.04, KY - 0.04, COUNTER - 0.04), WOOD, (128, 94, 66))
box((KX0 + 0.09, -1.79, F + 0.3), (KX1 - 0.09, KY - 0.1, F + 0.33), WOOD, (150, 112, 78))
m.solid((KX0, -1.8, F), (KX1, KY, COUNTER))
# a curtain of checked cloth on a wire hides the left half under the board
for k in range(7):
    x0, x1 = KX0 + 0.1 + 0.115 * k, KX0 + 0.1 + 0.115 * (k + 1)
    y0, y1 = KY - 0.05 - 0.025 * (k % 2), KY - 0.05 - 0.025 * ((k + 1) % 2)
    m.face([(x0, y0, F + 0.08), (x1, y1, F + 0.08), (x1, y1, COUNTER - 0.07), (x0, y0, COUNTER - 0.07)], (0, 1, 0), WHITE, (184, 70, 54) if k % 2 else (206, 98, 76))
wire([(KX0 + 0.09, KY - 0.05, COUNTER - 0.07), (KX0 + 0.92, KY - 0.05, COUNTER - 0.07)], 0.005)
# jam jars and a crate on the lower board, right
for k in range(3):
    tin(2.3 + 0.19 * k, -1.52, F + 0.33, ((150, 60, 50), (70, 100, 130), (200, 180, 120))[k], 0.075, 0.2)
# the hotplate with two rings, and the kettle
box((1.3, -1.72, COUNTER), (1.82, -1.4, COUNTER + 0.07), STEEL, (214, 212, 204))
for x in (1.44, 1.68):
    disc(x, -1.56, COUNTER + 0.072, 0.09, (40, 38, 38))
    disc(x, -1.56, COUNTER + 0.074, 0.05, (78, 72, 70))
    m.rod((x, -1.4, COUNTER + 0.035), (x, -1.38, COUNTER + 0.035), 0.018, WHITE, (40, 34, 30), sides=6)
KZ = COUNTER + 0.074
m.rod((1.44, -1.56, KZ), (1.44, -1.56, KZ + 0.13), 0.09, STEEL, (78, 120, 150), sides=10, caps=False, end_radius=0.075)
m.rod((1.44, -1.56, KZ + 0.13), (1.44, -1.56, KZ + 0.16), 0.075, STEEL, (78, 120, 150), sides=10, end_radius=0.02)
m.rod((1.5, -1.56, KZ + 0.05), (1.61, -1.56, KZ + 0.15), 0.018, STEEL, (78, 120, 150), sides=5)
wire([(1.37, -1.56, KZ + 0.12), (1.37, -1.56, KZ + 0.23), (1.51, -1.56, KZ + 0.23), (1.51, -1.56, KZ + 0.12)], 0.01, (40, 34, 30), 4)
# an enamel basin for washing up, a jug of water, mugs and an open tin of coffee
m.vessel((2.5, -1.54, COUNTER), 0.11, 0.14, 0.19, 0.055, (236, 236, 230), (150, 180, 190), texture=WHITE, filling_texture=WHITE, sides=12)
m.rod((2.5, -1.54, COUNTER + 0.11), (2.5, -1.54, COUNTER + 0.117), 0.192, WHITE, (48, 76, 140), sides=12, caps=False, inside=True)
m.vessel((2.82, -1.62, COUNTER), 0.24, 0.07, 0.058, 0.17, (228, 224, 212), (140, 176, 190), texture=WHITE, sides=10)
wire([(2.82, -1.555, COUNTER + 0.2), (2.82, -1.5, COUNTER + 0.18), (2.82, -1.5, COUNTER + 0.07), (2.82, -1.555, COUNTER + 0.05)], 0.012, (228, 224, 212), 4)
mug(1.98, -1.45, COUNTER, (226, 180, 70), 40, coffee=False)
mug(2.12, -1.58, COUNTER, (240, 236, 224), -20, coffee=False)
tin(2.02, -1.7, COUNTER, (146, 40, 34), 0.065, 0.14, filling=(70, 42, 26))
# a shelf with tins and a loaf, on the wall beside the window
box((2.68, -1.80, 1.52), (3.86, -1.58, 1.55), WOOD, (150, 112, 76))
for x in (2.74, 3.78):
    box((x, -1.80, 1.36), (x + 0.03, -1.62, 1.52), WOOD, (120, 90, 62))
for k, colour in enumerate(((52, 92, 70), (176, 140, 60), (150, 50, 40), (60, 80, 130))):
    tin(2.8 + 0.17 * k, -1.69, 1.55, colour, 0.065, 0.19 - 0.025 * (k % 2))
box((3.5, -1.77, 1.55), (3.82, -1.62, 1.66), WHITE, (176, 122, 70))
box((3.52, -1.75, 1.66), (3.8, -1.64, 1.685), WHITE, (196, 146, 88))
panel('calendar', (3.26, -1.79, 1.24), 90, 0.34, 0.43, tilt=2)     # under the shelf

# ---- the wall of letters, and the desk where the week's pages are typed
# The frame of the map, with the letters pinned around it and on it.
MZ, MY, MS = 1.66, 0.08, 1.42
box((END - 0.03, MY - MS / 2 - 0.05, MZ - MS / 2 - 0.05), (END, MY + MS / 2 + 0.05, MZ + MS / 2 + 0.05), WOOD, (104, 74, 50), skip='X')
m.face([(END - 0.033, MY + MS / 2, MZ - MS / 2), (END - 0.033, MY - MS / 2, MZ - MS / 2), (END - 0.033, MY - MS / 2, MZ + MS / 2),
        (END - 0.033, MY + MS / 2, MZ + MS / 2)], (-1, 0, 0), 'rp_map', uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.1)
LETTERS = [(0.98, 2.2), (1.02, 1.93), (0.96, 1.64), (1.0, 1.35), (-0.84, 2.14), (-0.9, 1.86), (-0.82, 1.58), (-0.88, 1.3), (-0.86, 2.42), (-0.45, 2.5),
           (0.55, 2.52), (1.05, 2.48), (0.45, 1.28), (-0.35, 2.05), (0.3, 1.9), (-1.15, 2.05), (1.3, 2.05), (-1.18, 1.55), (1.32, 1.6), (0.1, 2.53)]
for i, (y, z) in enumerate(LETTERS):
    deep = END - 0.038 - 0.002 * (i % 5)
    tilt = rnd.uniform(-14, 14)
    panel('letter%d' % (i % 6), (deep, y, z), 180, 0.23, 0.14, tilt=tilt)
    m.rod((deep, y, z + 0.052), (deep - 0.012, y, z + 0.052), 0.012, WHITE, ((190, 40, 34), (230, 190, 60), (60, 90, 150))[i % 3], sides=5)
# the desk: a board on two legs
DZ = F + 0.74
box((3.38, -0.42, DZ - 0.04), (END, 0.6, DZ), WOOD, (168, 124, 84))
for y in (-0.39, 0.52):
    box((3.47, y, F), (3.52, y + 0.05, DZ - 0.04), WOOD, (116, 84, 58))
m.solid((3.38, -0.42, F), (END, 0.6, DZ))
# the typewriter, its keys towards the chair
box((3.63, -0.06, DZ), (3.82, 0.34, DZ + 0.09), STEEL, (70, 110, 96))
box((3.53, -0.04, DZ), (3.63, 0.32, DZ + 0.04), STEEL, (58, 92, 80))
for row in range(3):
    for k in range(8):
        disc(3.545 + 0.032 * row, -0.01 + 0.043 * k, DZ + 0.045 + 0.012 * row, 0.012, (226, 222, 204), sides=6)
m.rod((3.76, -0.09, DZ + 0.12), (3.76, 0.37, DZ + 0.12), 0.028, STEEL, (38, 36, 36), sides=8)
flat('red', 3.79, 0.14, DZ + 0.151, 0.17, 0.1, -90)
m.face([(3.775, 0.05, DZ + 0.13), (3.775, 0.23, DZ + 0.13), (3.82, 0.23, DZ + 0.3), (3.82, 0.05, DZ + 0.3)], (-1, 0, 0), WHITE, (240, 236, 224))
m.face([(3.775, 0.05, DZ + 0.13), (3.775, 0.23, DZ + 0.13), (3.82, 0.23, DZ + 0.3), (3.82, 0.05, DZ + 0.3)], (1, 0, 0), WHITE, (214, 210, 198))
flat('desk_note', 3.58, -0.24, DZ + 0.006, 0.24, 0.18, -78)
for k in range(4):      # the finished pages
    box((3.62, 0.37 + 0.003 * k, DZ + 0.012 * k), (3.85, 0.57 - 0.002 * k, DZ + 0.012 * (k + 1)), WHITE, (236 - 8 * k, 232 - 8 * k, 220 - 8 * k))
flat('green', 3.735, 0.47, DZ + 0.05, 0.2, 0.19, -96)
mug(3.56, 0.48, DZ, (190, 60, 50), 200)
# the typist's stool: a round seat on three legs
DESK_CHAIR = (2.68, 0.12)
m.rod((DESK_CHAIR[0], DESK_CHAIR[1], F + 0.41), (DESK_CHAIR[0], DESK_CHAIR[1], F + 0.46), 0.18, WOOD, (158, 108, 68), sides=12)
disc(DESK_CHAIR[0], DESK_CHAIR[1], F + 0.463, 0.15, (150, 66, 52), sides=12)
for k in range(3):
    a = math.radians(60 + 120 * k)
    m.rod((DESK_CHAIR[0] + 0.19 * math.cos(a), DESK_CHAIR[1] + 0.19 * math.sin(a), F), (DESK_CHAIR[0] + 0.1 * math.cos(a), DESK_CHAIR[1] + 0.1 * math.sin(a), F + 0.42),
          0.022, WOOD, (112, 78, 52), sides=5, caps=False)
m.solid((DESK_CHAIR[0] - 0.1, DESK_CHAIR[1] - 0.1, F), (DESK_CHAIR[0] + 0.1, DESK_CHAIR[1] + 0.1, F + 0.46))
# a crate of letters that wait for an answer, in the corner
for x0, x1, y0, y1 in ((3.2, 3.82, 1.1, 1.12), (3.2, 3.82, 1.52, 1.54), (3.2, 3.22, 1.12, 1.52), (3.8, 3.82, 1.12, 1.52)):
    box((x0, y0, F), (x1, y1, F + 0.3), WOOD, (190, 152, 106))
box((3.22, 1.12, F), (3.8, 1.52, F + 0.2), WHITE, (214, 204, 176), skip='xXyYz')
for k in range(14):
    flat('letter%d' % (k % 6), 3.32 + rnd.random() * 0.38, 1.2 + rnd.random() * 0.24, F + 0.205 + 0.006 * k, 0.2, 0.125, rnd.uniform(-90, 90))
m.solid((3.2, 1.1, F), (3.82, 1.54, F + 0.32))

# ---- small things
# two pegs by the door, with Leland's hat on one
for x in (-0.28, -0.12):
    m.rod((x, front_y(x), 1.72), (x, front_y(x) + 0.1, 1.74), 0.012, WOOD, (110, 82, 56), sides=5)
m.rod((-0.28, -1.72, 1.72), (-0.28, -1.72, 1.84), 0.12, WHITE, (116, 96, 70), sides=10, end_radius=0.09)
m.rod((-0.28, -1.72, 1.72), (-0.28, -1.72, 1.735), 0.17, WHITE, (104, 84, 60), sides=10)
m.make()

# ---------------------------------------------------------------------------------------------- the glass of the two windows
panes = sets.Set(p, 'panes', (0, 0, 0), -90, 2)
g = panes.mesh
sets.glass(p)
for (x0, x1, z0, z1), y in (((WX0, WX1, WZ0, WZ1), -1.885), ((ax0 + 0.04, ax1 - 0.04, az0 + 0.04, az1 - 0.04), 2.02)):
    for way in (-1, 1):
        g.face([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], (0, way, 0), sets.CLEAR_GLASS)
    g.solid((x0, y - 0.02, z0), (x1, y + 0.02, z1))
g.make(glass=True)
p.opening((WX0, -2.05, WZ0), (WX1, -1.75, WZ1), axis=1)
p.opening((ax0 + 0.04, 1.84, az0 + 0.04), (ax1 - 0.04, 2.23, az1 - 0.04), axis=1)

# ---------------------------------------------------------------------------------------------- the door
p.door('dark', (DOOR_X[0] - 0.03, -1.89, F), 0)
p.opening((DOOR_X[0], -2.05, F), (DOOR_X[1], -1.75, F + 2.07), axis=1)

# ---------------------------------------------------------------------------------------------- the chairs
CHAIR = 2120            # a wooden dining chair with its front at -x


def chair(x, y, look):
    thing = kit.game(CHAIR, x, y, F, look - 180)
    kit.solid_game(thing, x, y)


for who, angle in SEATS.items():
    chair(*seat_at(who), angle + 180)

# ---------------------------------------------------------------------------------------------- the aerial on the slope behind
def pole_parts():
    """A mast of 11 m with two crossbars, its guy wires, and the box where the lead comes in."""
    s = sets.Set(p, 'mast', (0, 0, 0), -90, 3)
    s.note['solid'] = []
    a = s.mesh
    a.rod((0, 0, -0.8), (0, 0, 5.5), 0.09, STEEL, (150, 150, 150), sides=6)
    a.rod((0, 0, 5.5), (0, 0, 10.6), 0.055, STEEL, (170, 170, 170), sides=6)
    for k in range(6):
        a.rod((0, 0, 0.5 + 1.7 * k), (0, 0, 0.9 + 1.7 * k), 0.096 if k < 3 else 0.062, WHITE, (180, 52, 40), sides=6, caps=False)
    for z, half in ((10.3, 1.6), (9.5, 1.1)):
        a.rod((0, -half, z), (0, half, z), 0.025, STEEL, (190, 190, 190), sides=5)
        for y in (-half, half):
            a.rod((0, y, z - 0.08), (0, y, z + 0.08), 0.04, WHITE, (236, 232, 224), sides=6)
    a.rod((0, 0, 10.6), (0, 0, 10.75), 0.07, WHITE, (255, 50, 40), sides=6)
    for x, y in ((2.6, 0), (-1.3, 2.25), (-1.3, -2.25)):
        a.rod((x, y, -0.6), (0, 0, 7.4), 0.008, STEEL, (120, 120, 124), sides=3, caps=False)
        a.rod((x, y, -0.6), (x * 0.96, y * 0.96, 0.15), 0.035, WOOD, (110, 84, 60), sides=5)
    a.box((-0.22, -0.16, 1.15), (-0.09, 0.16, 1.55), STEEL, (120, 130, 110))
    a.box((-0.24, -0.18, 1.55), (-0.07, 0.18, 1.6), STEEL, (80, 86, 76))
    for set_note in (s.note,):
        p.sets.remove(set_note)
    part = a.part()
    c = col.Collision('new', 0)
    c.boxes.append((-0.1, -0.1, -0.8, 0.1, 0.1, 6.0, 0, 0, 187, 0))
    return [part], c


mast, mast_collision = pole_parts()
MAST = (-428.9, -62.9)
aerial = p.roadside_sign(mast, *MAST, collision=mast_collision, name='ar_lantern_mast')

# ---------------------------------------------------------------------------------------------- people
p.street = p.world((0.45, -6.0, 0.2))[0]
h = life.Home(p)
for name, x, y, z in (('street', 0.45, -6.0, 0.1), ('step', 0.45, -2.6, 0.04), ('inside', 0.45, -1.1, F), ('middle', 0.0, 0.0, F),
                      ('studio', -1.6, -1.15, F), ('table front', -2.9, -1.15, F), ('bench', -0.55, 0.75, F),
                      ('shelves', 1.5, 0.8, F), ('kitchen', 1.85, -0.75, F), ('way east', 1.85, 0.0, F), ('desk side', 2.2, 0.95, F),
                      ('by the desk', 2.82, 1.0, F)):
    h.point(name, x, y, z)
h.link('street', 'step', 'inside', 'middle', 'studio', 'table front')
h.link('middle', 'bench', 'shelves', 'desk side', 'by the desk')
h.link('desk side', 'way east', 'kitchen', 'inside')
h.link('middle', 'shelves')
h.link('middle', 'kitchen')


def spot(name, point, x, y, look, action, up=0.0):
    a = math.radians(look)
    h.spot(name, point, (x, y), (math.cos(a), math.sin(a)), action, F, up=up)


spot('mags chair', 'table front', *seat_at('mags'), SEATS['mags'] - 180, 'at_table', 0.08)
spot('leland chair', 'table front', *seat_at('leland'), SEATS['leland'] - 180, 'at_table', 0.08)
spot('typewriter', 'by the desk', *DESK_CHAIR, 0, 'at_table', 0.08)
spot('bench', 'bench', -0.45, 0.95, 90, 'stand')
spot('tapes', 'shelves', 1.45, 1.1, 90, 'look')
spot('stove', 'kitchen', 1.85, -0.95, 270, 'wash')
spot('letters', 'desk side', 2.75, 0.95, -25, 'look')
h.away(-2.0, -18.0, 0.5)
h.away(9.0, -15.0, 0.4)
h.person(232, 'woman', {8: 'stove', 9: 'typewriter', 12: 'stove', 13: 'letters', 15: 'out', 18: 'stove', 19: 'mags chair', 22: 'typewriter', 23: 'out'})
h.person(235, 'man', {10: 'bench', 13: 'tapes', 16: 'out', 19: 'leland chair', 22: 'bench', 0: 'out'})

p.goals = {'the studio': p.world((-1.2, -0.9, F + 1))[0], 'the transmitter': p.world((-0.5, 0.8, F + 1))[0],
           'the kitchen': p.world((1.9, -0.7, F + 1))[0], 'the letters': p.world((2.7, 0.8, F + 1))[0],
           'behind the table': p.world((-1.4, 0.9, F + 1))[0]}

EYES = [p.world((x, y, F + 1.65))[0] for x, y in ((0.45, -1.1), (0.45, -0.2), (-1.5, -0.9), (-4.3, -0.9), (-4.3, 1.2), (-1.6, 0.9), (-0.55, 0.7),
                                                  (1.9, -0.8), (2.8, 0.8), (1.6, 0.6))]

VIEWS = {
    'front': ((3.6, -8.5, 1.9), (0.2, -1.5, 1.5)),
    'door': ((-1.2, -5.0, 1.7), (0.9, -1.9, 1.2)),
    'from_door': ((0.5, -1.55, F + 1.7), (-2.6, 0.5, F + 0.95)),
    'from_door_right': ((0.3, -1.4, F + 1.7), (2.6, 0.9, F + 1.0)),
    'studio': ((-1.35, -1.35, F + 1.85), (-3.6, 0.6, F + 0.75)),
    'studio_back': ((-4.4, -1.1, F + 1.75), (-1.8, 0.7, F + 0.75)),
    'third_chair': ((-2.6, -0.2, F + 1.65), (-2.95, 0.95, F + 0.62)),
    'table': ((-2.95, -0.75, F + 1.65), (-2.95, 0.2, F + 0.75)),
    'lamps': ((-2.2, 0.0, F + 1.6), (-4.8, 0.45, F + 1.8)),
    'transmitter': ((-0.35, 0.1, F + 1.6), (-0.45, 1.7, F + 1.05)),
    'aerial': ((-0.2, -0.3, F + 1.65), (-0.75, 2.0, F + 1.8)),
    'tapes': ((1.7, -0.3, F + 1.6), (1.7, 1.8, F + 1.05)),
    'kitchen': ((0.75, 0.15, F + 1.7), (2.3, -1.6, F + 0.95)),
    'letters': ((1.5, -0.35, F + 1.65), (3.9, 0.15, F + 1.4)),
    'desk': ((3.0, -0.35, F + 1.5), (3.7, 0.15, F + 0.75)),
    'front_wall': ((-1.0, 1.3, F + 1.75), (-1.0, -1.8, F + 1.0)),
    'mast': ((-7.0, 9.0, 3.5), (-0.5, 4.0, 3.0)),
}


def draw_views(names=None, size=(1600, 1000), tag=''):
    things = [t for t in scene.around(*p.world((0, 0, 0))[0][:2], 90) if t.parts and t.name not in {t.name for t in p.context}]
    things = p.things() + [t for t in things if t.name != 'ce_loghut1' or np.linalg.norm(t.position - p.building.position) > 1] + [aerial]
    for name, (eye, target) in VIEWS.items():
        if names is None or name in names:
            scene.picture(things, p.world(eye)[0], p.world(target)[0], size, fov=80, swings=p if name in ('front', 'door') else None,
                          textures={'rp_sheet': 1024, 'rp_map': 1024, 'rp_eggs': 256, None: 256}).save(os.path.join(OUT, 'view_%s%s.png' % (name, tag)))


def plan(name='plan', cut_at=2.3):
    """The floor from above with the circle of the door."""
    eye, target = p.world((-0.4, 0.0, 30.0))[0], p.world((-0.4, 0.0, 0.0))[0]
    up = p.world((0, 1, 0))[0] - p.world((0, 0, 0))[0]
    scene.picture(p.things(), eye, target, (1600, 900), fov=21, cut=p.world((0, 0, cut_at))[0][2], up=up, swings=p, textures=256).save(os.path.join(OUT, name + '.png'))


def sheet_of_views():
    """The best views on one picture."""
    out = Image.new('RGB', (1600, 1500))
    for i, name in enumerate(('front', 'from_door', 'third_chair', 'transmitter', 'tapes', 'letters')):
        out.paste(Image.open(os.path.join(OUT, 'view_%s.png' % name)).resize((800, 500)), (800 * (i % 2), 500 * (i // 2)))
    out.save(os.path.join(OUT, 'progress.png'))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    problems = sets.clashes(p) + p.check(EYES)
    for problem in problems:
        print(problem)
    print('triangles', sum(len(q.t) for t in p.room for q in t.parts))
    p.save()
    print('every check passed' if not problems else '%d problems' % len(problems))
    if '--pictures' in sys.argv:
        only = [a for a in sys.argv[2:] if not a.startswith('-')]
        plan()
        draw_views(only or None)
        if not only:
            sheet_of_views()
