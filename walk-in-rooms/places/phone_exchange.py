"""Exchange 6 of the Red County Telephone Co., the last telephone exchange that is worked by hand. It is the lone wooden house
beside the dirt road, south of the farm below Montgomery (a part of the model `cuntebigbarn`). The company has forgotten it, and
forty-one houses in the hills still turn a crank to call it.

The barn had two wide openings, at the road and at the back. Both stay, as porches, and the walls with the doors stand 1.2 m
inside them. From the road door: the switchboard with its flaps, lamps and cords, the two operator chairs, the forty-one name
plates, the message book under the window and the stove. Behind a partition the bed for the night shift, and the battery room
with its glass jars and the line man's belt.

The small story, for people who look: the plates of No. 9 and No. 27 both say not to connect them to each other. A red cord
still sits in their two jacks, and under the plates a card with a date and a pressed flower says that for once they were.

The building stands at an angle in the large model, so "local" means measured along the walls of the house: x to the road
(east), y to the north, z from the ground under the house."""
import copy
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

import col
import doors as door_models
import life
import pictures
import scene
import sets
import txd
import visible
from place import Place

ORIGIN = np.array((1550.0, -30.0, 20.29))       # the ground under the house
_A = math.radians(-0.11)
AXES = np.array([[math.cos(_A), math.sin(_A), 0], [-math.sin(_A), math.cos(_A), 0], [0, 0, 1]])  # world = local @ AXES + ORIGIN


class Measured:
    """Thing.local for a building that is measured along the walls of our house. A class, so that the checks can send it to
    other processes."""

    def __call__(self, v):
        return (np.asarray(v) - ORIGIN) @ AXES.T


class HousePlace(Place):
    """A place in one house of a large model that holds a whole farm: "local" is the frame of the house."""

    def world(self, v):
        return np.atleast_2d(np.asarray(v, float)) @ AXES + ORIGIN

    def make(self, parts, position, collision=None, rows=None, name=None):
        return super().make(parts, position, collision, AXES if rows is None else rows, name)

    def in_building(self, thing):
        return dict(rows=AXES @ thing.rows.T, origin=thing.local(ORIGIN))

    def opening(self, low, high, axis=1, degrees=0, around=(0, 0, 0)):
        self.openings.append({'low': low, 'high': high, 'axis': axis, 'rows': AXES, 'origin': ORIGIN})

    def door(self, style, hinge, degrees=0, limits=(-90, 90)):
        a = math.radians(degrees)
        turn = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
        t = door_models.thing(style, self.world(hinge)[0], turn @ AXES)
        t.limits = limits
        self.room.append(t)
        self.doors.append(t)
        return t

    def _box(self, low, high):
        x, y, _ = self.world((np.asarray(low) + high) / 2)[0]
        return [float(q) for q in (x, y, math.degrees(math.atan2(AXES[0, 1], AXES[0, 0])), (high[0] - low[0]) / 2,
                                   (high[1] - low[1]) / 2, ORIGIN[2] + low[2], ORIGIN[2] + high[2])]

    def space(self):
        v = np.vstack([self.building.local(t.world(q.v)) for t in self.new if not getattr(t, 'outside', False) for q in t.parts])
        low, high = v.min(0) - 0.4, v.max(0) + 0.4
        x, y, z0, z1 = *self.world((low + high) / 2)[0][:2], ORIGIN[2] + low[2] - 1, ORIGIN[2] + high[2]
        return [float(q) for q in (x, y, math.degrees(math.atan2(AXES[0, 1], AXES[0, 0])), (high[0] - low[0]) / 2,
                                   (high[1] - low[1]) / 2, z0, z1)]


p = HousePlace('PhoneExchange', 'cuntebigbarn', (1554, 0), 100940)
p.building.local = Measured()

# ---- the measures
F = 0.12                        # the floor of our boards
C = 3.00                        # the ceiling
XW, XE = -3.00, 3.00            # inner faces of the back wall and of the front wall
T = 0.10                        # thickness of our walls
S, N = -4.80, 5.40              # inner faces of the south and north walls
PY = (-0.70, -0.60)             # the partition between the board room and the rooms in the south
PX = (-0.50, -0.40)             # the wall between the battery room and the night room
PORCH = (0.17, 4.59)            # along y: the two wide openings of the barn
PORCH_TOP = 3.22
FRONT_DOOR = (1.40, 2.29)       # along y
BACK_DOOR = (3.40, 4.29)
WINDOW = (2.75, 4.25, F + 0.95, F + 2.15)
NIGHT_DOOR = (1.40, 2.29)       # along x
BATTERY_DOOR = (-1.95, -0.95)
DOOR_TOP = F + 2.07


# ---- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def grained(image, amount, seed=1):
    noise = np.random.default_rng(seed).normal(0, amount, (image.height, image.width, 1))
    return Image.fromarray(np.clip(np.asarray(image.convert('RGB')) + noise, 0, 255).astype(np.uint8))


def planks():
    """Pale upright boards, one metre to the picture. The colour of each wall comes from the tint of its points."""
    rng = np.random.default_rng(3)
    im = Image.new('RGB', (256, 256), (228, 224, 216))
    d = ImageDraw.Draw(im)
    for x in range(0, 256, 32):
        tone = int(rng.uniform(214, 238))
        d.rectangle((x, 0, x + 31, 255), fill=(tone, tone - 3, tone - 9))
        for _ in range(5):
            u, v = x + int(rng.integers(3, 29)), int(rng.integers(0, 256))
            d.line((u, v, u + int(rng.integers(-2, 3)), v + int(rng.integers(20, 90))), fill=(tone - 24, tone - 28, tone - 36))
        d.line((x, 0, x, 255), fill=(150, 146, 138), width=2)
    return grained(im, 4, 3)


p.texture('pe_plank', planks(), plain=True)
p.texture('pe_slats', like=('sw_smlfarm', 'des_woodslats1'))
p.texture('pe_floor', like=('jeffers4_lae', 'floorboard256128'))
p.texture('pe_cloth', grained(Image.new('RGB', (64, 64), (226, 224, 218)), 11, 4), plain=True)
# the only picture on the night room's wall: the hills that the lines run into, as an old brown photograph
p.texture('pe_photo', pictures.photo((1700, -120, 75), (1950, -320, 35), (256, 256), radius=350, old=True, lod=True), plain=True)


BRASS, BRASS_DARK, EBONY = (188, 152, 82), (110, 86, 44), (38, 30, 26)


def board_picture():
    """The face of the switchboard, 3.2 x 1.08 m in the upper 348 rows: 41 drop flaps, a row of lamps and the jacks."""
    im = Image.new('RGB', (1024, 512), (74, 46, 28))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(5)
    for y in range(0, 348, 3):
        tone = int(rng.uniform(-9, 9))
        d.line((0, y, 1023, y), fill=(84 + tone, 52 + tone, 32 + tone // 2), width=2)
    for x in (4, 345, 686, 1018):       # the frames of the three panels
        d.rectangle((x - 4, 0, x + 4, 347), fill=(52, 30, 18))
    number = 1
    small = font(15)
    for row, y in enumerate((20, 66, 112)):
        for i in range(14):
            x = 34 + i * 70 + (i * 3 // 14) * 6
            d.rectangle((x, y, x + 44, y + 36), fill=EBONY)
            d.rectangle((x + 3, y + 3, x + 41, y + 33), fill=BRASS)
            d.rectangle((x + 3, y + 3, x + 41, y + 7), fill=(224, 196, 126))
            word = str(number) if number <= 41 else '-'
            d.text((x + 22 - d.textlength(word, font=small) / 2, y + 11), word, font=small, fill=EBONY)
            number += 1
    number = 1
    for row, y in enumerate((190, 232, 274)):
        d.rectangle((20, y - 14, 1004, y + 24), fill=(34, 26, 22))
        for i in range(14):
            x = 56 + i * 70 + (i * 3 // 14) * 6
            d.ellipse((x - 10, y - 9, x + 10, y + 11), fill=BRASS_DARK, outline=(232, 204, 140), width=2)
            d.ellipse((x - 4, y - 3, x + 4, y + 5), fill=(6, 4, 4))
            if number <= 41:
                d.text((x + 13, y + 2), str(number), font=font(13), fill=(236, 228, 204))
            number += 1
    for i in range(14):                 # the lamps over the jacks
        x = 56 + i * 70 + (i * 3 // 14) * 6
        d.ellipse((x - 7, 156, x + 7, 170), fill=(206, 196, 170), outline=EBONY, width=2)
    for x, words in ((172, 'HILL ROAD'), (512, 'CREEK AND MILL'), (850, 'RIDGE FARMS')):
        d.rectangle((x - 80, 308, x + 80, 336), fill=(232, 224, 198), outline=BRASS_DARK, width=2)
        d.text((x - d.textlength(words, font=font(18)) / 2, 312), words, font=font(18), fill=(50, 36, 26))
    return grained(im, 5, 5)


p.texture('pe_board', board_picture(), plain=False)


def flap_at(n):
    """Where jack number n is on the board: (metres along from the south end, height)."""
    row, i = divmod(n - 1, 14)
    x = 56 + i * 70 + (i * 3 // 14) * 6
    y = (190, 232, 274)[row] + 1
    return x / 1024 * 3.2, F + 0.77 + (348 - y) / 348 * 1.08


# ---- the forty-one plates, five in a row of the picture
PLATES = [
    ('ASHBY', 'speaks loud'), ('BELL, Mrs.', 'two longs'), ('CALLOWAY', 'never before nine'), ('CRANE', 'ask about the knee'),
    ('DOLLAR', 'pays in eggs'), ('DUNBAR', 'parrot answers. wait'), ('EASTON', 'deaf left ear'), ('ELLIS', 'new baby, ring soft'),
    ('FAIRWEATHER', 'not to No. 27'), ('FENN', 'milks at five'), ('GANT', 'lets it ring'), ('GRIMES', 'no bad news by phone'),
    ('HATCH', 'call the dog first'), ('HOLLOWAY', 'on Sunday, hymns'), ('IVES', 'wants the time'), ('JARVIS', 'out back till dusk'),
    ('KEANE', 'two of them. ask which'), ('LACEY', 'writes it down'), ('LOMAX', 'sleeps after lunch'), ('MARSH', 'the far pump house'),
    ('MEEKS', 'say who you are twice'), ('NASH', 'crank is stiff'), ('OAKES', 'weather report daily'), ('PETTY', 'do not say Gerald'),
    ('PRIOR', 'the vet. any hour'), ('QUARLES', 'nurse, Fridays'), ('KOLB, Mr.', 'not to No. 9'), ('RAINEY', 'cries, be patient'),
    ('REDD', 'whole family listens'), ('SAYLE', 'bring the doctor'), ('SHAW', 'wood man, spring'), ('SIMMS', 'owes us a pie'),
    ('STOKES', 'line by the oak'), ('TATE', 'twins. good luck'), ('THORNE', 'very polite'), ('UPTON', 'gate code is his wife'),
    ('VANCE', 'knows everything'), ('WADE', 'moved in 1985. keep'), ('WEBB', 'sings if you wait'), ('YATES', 'long pauses'),
    ('ZUBER', 'last on the line'),
]
assert len(PLATES) == 41


def plates_picture():
    im = Image.new('RGB', (1024, 1024), (60, 44, 30))
    d = ImageDraw.Draw(im)
    for i, (name, note) in enumerate(PLATES):
        x, y = (i % 5) * 204, (i // 5) * 100
        d.rectangle((x + 3, y + 3, x + 200, y + 96), fill=(222, 208, 170), outline=(120, 92, 48), width=4)
        for u in (x + 12, x + 191):
            d.ellipse((u - 4, y + 10, u + 4, y + 18), fill=(150, 118, 60))
        word = '%d  %s' % (i + 1, name)
        size = 27
        while d.textlength(word, font=font(size, 'georgiab')) > 164:
            size -= 1
        d.text((x + 102 - d.textlength(word, font=font(size, 'georgiab')) / 2, y + 17), word, font=font(size, 'georgiab'), fill=(46, 30, 18))
        size = 23
        while d.textlength(note, font=font(size, 'segoepr')) > 188:
            size -= 1
        d.text((x + 102 - d.textlength(note, font=font(size, 'segoepr')) / 2, y + 52), note, font=font(size, 'segoepr'), fill=(30, 36, 96))
    return grained(im, 4, 7)


p.texture('pe_plates', plates_picture())

# ---- papers and signs, on one picture
paper_sheet = Image.new('RGB', (1024, 1024), (226, 218, 196))
pen = ImageDraw.Draw(paper_sheet)
PAPERS = {}


def paper(key, box, lines, colour=(228, 220, 196), ink=(44, 34, 28), face='segoepr', size=26, border=False, centre=False):
    x0, y0, x1, y1 = box
    pen.rectangle((x0, y0, x1 - 1, y1 - 1), fill=colour)
    if border:
        pen.rectangle((x0 + 7, y0 + 7, x1 - 8, y1 - 8), outline=ink, width=4)
    f, step = font(size, face), int(size * 1.38)
    y = y0 + (y1 - y0 - step * len(lines)) / 2
    for line in lines:
        wide = pen.textlength(line, font=f)
        assert wide <= (x1 - x0) * 0.92, 'the text does not fit: %s (%d of %d)' % (line, wide, x1 - x0)
        pen.text((x0 + (x1 - x0 - wide) / 2 if centre else x0 + (x1 - x0) * 0.05, y), line, font=f, fill=ink)
        y += step
    PAPERS[key] = box


paper('company', (0, 0, 640, 160), ['RED COUNTY TELEPHONE CO.', 'EXCHANGE  6'], (44, 62, 50), (232, 214, 150), 'georgiab', 34,
      border=True, centre=True)
paper('sign', (0, 160, 512, 420), ['RED COUNTY', 'TELEPHONE CO.', 'PUBLIC EXCHANGE', 'Walk in.'], (226, 222, 210), (34, 56, 96),
      'georgiab', 42, border=True, centre=True)
paper('left', (0, 420, 440, 900), ['Messages left for others', '', 'Mrs. Ames from R.:', 'eggs are on your step.', '',
                                   'For Lacey: the goat is', 'here. Again.', '', 'For whoever calls Yates:', 'wait. He is coming.'],
      (236, 228, 204), (30, 36, 80), size=28)
paper('right', (440, 420, 880, 900), ['Sept. 30', 'Tell Crane the nurse', 'comes Friday. And ask', 'about the knee.', '', 'Oct. 3',
                                      '9 asked for 27.', '', 'Oct. 4', '27 asked for 9.'], (236, 228, 204), (30, 36, 80), size=28)
paper('wrong', (640, 0, 1024, 200), ['WRONG NUMBERS', 'one coin for each', 'since May 1961'], (236, 230, 210), size=32,
      border=True, centre=True)
paper('rule', (512, 160, 1024, 420), ['Answer:', '"Exchange. Number, please."', 'Do not listen.', 'If you listened,', 'do not say so.'],
      face='cour', size=28)
paper('batteries', (0, 900, 440, 1024), ['TOP UP ON MONDAYS', 'rain water only'], size=30, centre=True)
paper('story', (440, 900, 1024, 1024), ['3 Oct. 1991, 9.15 at night.', '9 to 27. First time in', 'thirty years. 41 minutes.'],
      (240, 236, 220), (60, 30, 24), size=23)
# the calendar: October 1992, which began on a Thursday
PAPERS['calendar'] = (880, 420, 1024, 620)
pen.rectangle((880, 420, 1023, 619), fill=(238, 236, 228))
pen.rectangle((880, 420, 1023, 468), fill=(150, 36, 30))
for words, y, size in (('OCTOBER', 424, 20), ('1992', 448, 15)):
    pen.text((952 - pen.textlength(words, font=font(size, 'georgiab')) / 2, y), words, font=font(size, 'georgiab'), fill=(244, 238, 224))
for k, word in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S', *[''] * 4, *map(str, range(1, 32))]):
    row, column = divmod(k, 7)
    f = font(12 if row else 13, 'arialbd')
    pen.text((896 + column * 18.7 - pen.textlength(word, font=f) / 2, 478 + row * 22), word, font=f,
             fill=(150, 36, 30) if column == 0 or row == 0 else (40, 36, 34))
# the pressed sprig on the card, from the flowers of the game, faded and browned
_sprig = txd.decode(txd.find('gta_procflowers', 'starflower1')).convert('RGBA').crop((110, 20, 236, 250))
_alpha = _sprig.split()[3].point(lambda v: 255 if v > 110 else 0)
_old = ImageOps.colorize(ImageOps.grayscale(_sprig), (66, 40, 32), (190, 150, 140), (132, 84, 110))
paper_sheet.paste(_old.resize((66, 120)), (952, 902), _alpha.resize((66, 120)))
p.texture('pe_paper', paper_sheet)


def coat_picture():
    """Grey cloth with folds, a front edge and buttons, half a metre wide and a metre high. The colour comes from the tint."""
    u, v = np.meshgrid(np.arange(128), np.arange(256))
    tone = np.full(u.shape, 214.0)
    for at, wide, depth, lean in ((30, 5, 46, 0.03), (47, 4, 24, -0.02), (83, 4, 30, 0.02), (97, 6, 44, -0.04), (14, 3, 30, 0), (114, 3, 30, 0)):
        d = (u - at - lean * v) / wide
        tone += depth * (np.exp(-(d - 1) ** 2) * 0.5 - np.exp(-d ** 2)) * np.clip((v - 40) / 90, 0.25, 1)
    tone += np.random.default_rng(12).normal(0, 7, u.shape)
    im = Image.fromarray(np.clip(tone, 0, 255).astype(np.uint8)).convert('RGB')
    d = ImageDraw.Draw(im)
    d.line((67, 40, 67, 255), fill=(96, 96, 96), width=2)
    for y in (84, 118, 152, 186):
        d.ellipse((58, y, 65, y + 7), fill=(70, 66, 60))
    for x in (34, 80):
        d.line((x, 164, x + 18, 166), fill=(110, 110, 110), width=3)
    return im


p.texture('pe_coat', coat_picture(), plain=True)

# ---- the one set that holds our mesh
s = sets.Set(p, 'exchange', (0, 0, 0), -90, 7)      # facing -90 gives a yaw of 0: the frame of the set is the frame of the house
m = s.mesh
glass = sets.Set(p, 'panes', (0, 0, 0), -90, 8)
g = glass.mesh
rng = random.Random(11)

WOODT, STEELT, PLANK, SLATS = sets.WOOD, sets.STEEL, 'pe_plank', 'pe_slats'
CLOTH = 'pe_cloth'
OAK, DARKOAK, GREEN, CREAM, IRON, BLACKISH = (170, 128, 84), (120, 82, 52), (116, 140, 116), (236, 224, 192), (92, 92, 96), (48, 46, 46)


def rect(axis, at, lo, hi, facing, texture, colour=(255, 255, 255), tile=1.0, solid=False, mesh=m):
    """A rectangle in the plane `axis` = at, from lo to hi in the two other axes, seen from the side `facing`."""
    a, b = [k for k in range(3) if k != axis]
    q = np.full((4, 3), at, float)
    q[:, a] = [lo[0], hi[0], hi[0], lo[0]]
    q[:, b] = [lo[1], lo[1], hi[1], hi[1]]
    n = np.zeros(3)
    n[axis] = facing
    mesh.face(q, n, texture, colour, tile)
    if solid:
        v = np.array(q)
        mesh.collision.add_faces(v, np.array([(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)]), 4)


def wall(axis, at, span, top, facing, colour, holes=(), texture=PLANK, base=F, split=None, lower=None):
    """A wall with rectangular holes (from, to, z from, z to), and a darker lower part below `split`."""
    other = 1 - axis
    along = sorted({*span, *(min(max(h[i], span[0]), span[1]) for h in holes for i in (0, 1))})
    up = sorted({base, top, *([split] if split else []), *(min(max(h[i], base), top) for h in holes for i in (2, 3))})
    for a0, a1 in zip(along, along[1:]):
        for z0, z1 in zip(up, up[1:]):
            if any(h[0] < (a0 + a1) / 2 < h[1] and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                continue
            paint = lower if split and (z0 + z1) / 2 < split else colour
            rect(axis, at, (a0, z0), (a1, z1), facing, texture, paint, 1.0, True)


def jambs(axis, at0, at1, hole, colour=DARKOAK, floor=True):
    """The inner sides of a hole (from, to, z from, z to) through a wall from at0 to at1 along `axis`."""
    other = 1 - axis
    s0, s1, z0, z1 = hole
    for value, facing in ((s0, 1), (s1, -1)):
        rect(other, value, (at0, z0), (at1, z1), facing, WOODT, colour, 0.8, True)
    for z, facing in ((z1, -1), *(((z0, 1),) if z0 > F + 0.01 else ())):
        lo, hi = ((at0, s0), (at1, s1)) if axis == 0 else ((s0, at0), (s1, at1))
        rect(2, z, lo, hi, facing, WOODT, colour, 0.8, z0 > F + 0.01 and facing > 0)


def box(low, high, colour=OAK, texture=WOODT, solid=False, skip='', tile=1.0, light=1.0):
    m.box(low, high, texture, colour, tile, solid, skip, light=light)


def rod(a, b, r, colour, sides=6, texture=STEELT, caps=False, end=None):
    m.rod(a, b, r, texture, colour, sides, caps, end)


def picture(sheet, size, pix, centre, facing, width, height, turn=0.0, light=None):
    """A part (x0, y0, x1, y1) of a sheet, upright or lying, turned so that it reads from the side that it faces."""
    c, n = np.asarray(centre, float), np.asarray(facing, float) / np.linalg.norm(facing)
    if abs(n[2]) > 0.9:
        right = np.array((math.cos(turn), math.sin(turn), 0))
        up = np.cross(n, right)
    else:
        right = np.cross((0, 0, 1), n)
        right /= np.linalg.norm(right)
        up = np.cross(n, right)
        if turn:
            right, up = right * math.cos(turn) + up * math.sin(turn), up * math.cos(turn) - right * math.sin(turn)
    r, u = right * width / 2, up * height / 2
    x0, y0, x1, y1 = pix
    u0, v0, u1, v1 = x0 / size[0], y0 / size[1], x1 / size[0], y1 / size[1]
    m.face([c - r - u, c + r - u, c + r + u, c - r + u], n, sheet, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=light)


def note(key, centre, facing, width, height, turn=0.0):
    picture('pe_paper', (1024, 1024), PAPERS[key], centre, facing, width, height, turn)


# ---- 1. the shell
UPPER, LOWER, SPLIT = CREAM, GREEN, F + 1.0
# the front wall and the back wall, inner faces
wall(0, XE, (PY[1], N), C, -1, UPPER, [(*FRONT_DOOR, F, DOOR_TOP), WINDOW], split=SPLIT, lower=LOWER)
wall(0, XE, (S, PY[0]), C, -1, (222, 214, 196), split=SPLIT, lower=(150, 112, 84))
wall(0, XW, (PY[1], N), C, 1, UPPER, [(*BACK_DOOR, F, DOOR_TOP)], split=SPLIT, lower=LOWER)
wall(0, XW, (S, PY[0]), C, 1, (206, 204, 196))
# their sides towards the porches, boards like the outside of the barn
wall(0, XE + T, (PORCH[0], PORCH[1]), PORCH_TOP, 1, (255, 255, 255), [(*FRONT_DOOR, F, DOOR_TOP), WINDOW], SLATS, base=0.0)
wall(0, XW - T, (PORCH[0], PORCH[1]), PORCH_TOP, -1, (255, 255, 255), [(*BACK_DOOR, F, DOOR_TOP)], SLATS, base=0.0)
jambs(0, XE, XE + T, (*FRONT_DOOR, F, DOOR_TOP))
jambs(0, XE, XE + T, WINDOW)
jambs(0, XW - T, XW, (*BACK_DOOR, F, DOOR_TOP))
# the porches: the two wide openings of the barn stay open to the weather


for x0, x1 in ((XE + T, 4.20), (-4.40, XW - T)):
    rect(1, PORCH[0], (x0, 0.0), (x1, PORCH_TOP), 1, SLATS, tile=1.9, solid=True)
    rect(1, PORCH[1], (x0, 0.0), (x1, PORCH_TOP), -1, SLATS, tile=1.9, solid=True)
for x0, x1 in ((XE + T, 4.40), (-4.60, XW - T)):
    rect(2, F, (x0, PORCH[0]), (x1, PORCH[1]), 1, 'pe_floor', (170, 156, 140), 1.6, True)
    rect(2, PORCH_TOP, (x0, PORCH[0]), (x1, PORCH[1]), -1, PLANK, (116, 96, 76))
for x, f in ((4.19, 1), (-4.39, -1)):
    rect(0, x, (PORCH[0], PORCH_TOP), (PORCH[1], PORCH_TOP + 0.16), f, PLANK, (96, 78, 62))
for x, f in ((4.40, 1), (-4.60, -1)):       # the edge of the porch floor, down to the ground
    rect(0, x, (PORCH[0], 0.0), (PORCH[1], F), f, WOODT, DARKOAK)

# the floors and ceilings of the three rooms
for x0, y0, x1, y1 in ((XW, PY[1], XE, N), (PX[1], S, XE, PY[0]), (XW, S, PX[0], PY[0])):
    rect(2, F, (x0, y0), (x1, y1), 1, 'pe_floor', (214, 196, 170), 1.6, True)
    rect(2, C, (x0, y0), (x1, y1), -1, PLANK, (176, 160, 136), 1.0)
rect(2, F, (BATTERY_DOOR[0], PY[0]), (BATTERY_DOOR[1], PY[1]), 1, 'pe_floor', (214, 196, 170), 1.6, True)
rect(2, F, (NIGHT_DOOR[0], PY[0]), (NIGHT_DOOR[1], PY[1]), 1, 'pe_floor', (214, 196, 170), 1.6, True)
rect(2, F, (XE, FRONT_DOOR[0]), (XE + T, FRONT_DOOR[1]), 1, WOODT, DARKOAK, 0.8, True)
rect(2, F, (XW - T, BACK_DOOR[0]), (XW, BACK_DOOR[1]), 1, WOODT, DARKOAK, 0.8, True)
# the partitions and the end walls
wall(1, PY[1], (XW, XE), C, 1, UPPER, [(*BATTERY_DOOR, F, DOOR_TOP), (*NIGHT_DOOR, F, DOOR_TOP)], split=SPLIT, lower=LOWER)
wall(1, PY[0], (PX[1], XE), C, -1, (222, 214, 196), [(*NIGHT_DOOR, F, DOOR_TOP)], split=SPLIT, lower=(150, 112, 84))
wall(1, PY[0], (XW, PX[0]), C, -1, (206, 204, 196), [(*BATTERY_DOOR, F, DOOR_TOP)])
jambs(1, PY[0], PY[1], (*BATTERY_DOOR, F, DOOR_TOP))
jambs(1, PY[0], PY[1], (*NIGHT_DOOR, F, DOOR_TOP))
wall(0, PX[0], (S, PY[0]), C, -1, (206, 204, 196))
wall(0, PX[1], (S, PY[0]), C, 1, (222, 214, 196), split=SPLIT, lower=(150, 112, 84))
wall(1, N, (XW, XE), C, -1, UPPER, split=SPLIT, lower=LOWER)
wall(1, S, (PX[1], XE), C, 1, (222, 214, 196), split=SPLIT, lower=(150, 112, 84))
wall(1, S, (XW, PX[0]), C, 1, (206, 204, 196))
# rails where the paint changes, skirting and beams
for y0, y1 in ((PY[1], FRONT_DOOR[0] - 0.05), (FRONT_DOOR[1] + 0.05, N)):
    box((XE - 0.02, y0, SPLIT - 0.02), (XE, y1, SPLIT + 0.03), DARKOAK, skip='X')
for y0, y1 in ((PY[1], BACK_DOOR[0] - 0.05), (BACK_DOOR[1] + 0.05, N)):
    box((XW, y0, SPLIT - 0.02), (XW + 0.02, y1, SPLIT + 0.03), DARKOAK, skip='x')
box((XW, N - 0.02, SPLIT - 0.02), (XE, N, SPLIT + 0.03), DARKOAK, skip='Y')
for y in (-3.4, -2.0, 0.9, 2.4, 3.9):
    box((XW, y - 0.06, C - 0.12), (XE if y > PY[1] else XE, y + 0.06, C), DARKOAK, skip='Z')
# a frame and a cross bar for the window, and its pane
y0, y1, z0, z1 = WINDOW
for y in (y0 + 0.03, (y0 + y1) / 2, y1 - 0.03):
    box((XE + 0.02, y - 0.025, z0), (XE + 0.08, y + 0.025, z1), CREAM)
for z in (z0 + 0.03, (z0 + z1) / 2, z1 - 0.03):
    box((XE + 0.025, y0, z - 0.025), (XE + 0.075, y1, z + 0.025), CREAM)
box((XE - 0.07, y0 - 0.05, z0 - 0.05), (XE + 0.02, y1 + 0.05, z0), OAK)
for x, f in ((XE + 0.048, -1), (XE + 0.052, 1)):
    rect(0, x, (y0, z0), (y1, z1), f, sets.CLEAR_GLASS, mesh=g)
g.collision.add_faces(np.array([(XE + 0.05, y0, z0), (XE + 0.05, y1, z0), (XE + 0.05, y1, z1), (XE + 0.05, y0, z1)], float),
                      np.array([(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)]), 4)

# ---- 2. the switchboard, against the back wall
BY0, BY1 = -0.20, 3.00
FACE = XW + 0.34            # the face with the jacks
SHELF = XW + 0.66           # the front edge of the key shelf
ST = F + 0.74               # the top of the key shelf
box((XW, BY0, ST - 0.02), (FACE, BY1, F + 1.85), DARKOAK, skip='xX')
m.collision.boxes.append((XW, BY0, ST, FACE, BY1, F + 2.36, 0, 0, 187, 0))
picture('pe_board', (1024, 512), (0, 0, 1024, 348), (FACE + 0.001, (BY0 + BY1) / 2, F + 0.77 + 0.54), (1, 0, 0), 3.2, 1.08)
box((XW, BY0 - 0.04, F + 1.85), (FACE + 0.05, BY1 + 0.04, F + 1.93), OAK)
box((XW, BY0 + 0.7, F + 1.93), (FACE, BY1 - 0.7, F + 2.36), DARKOAK, skip='x')
note('company', (FACE + 0.002, (BY0 + BY1) / 2, F + 2.145), (1, 0, 0), 1.56, 0.39)
box((XW, BY0, ST - 0.07), (SHELF, BY1, ST), OAK, solid=True)
box((SHELF, BY0, ST - 0.05), (SHELF + 0.015, BY1, ST + 0.012), BRASS, STEELT)
for y in (BY0, 1.37, BY1 - 0.06):
    box((XW, y, F), (FACE + 0.1, y + 0.06, ST - 0.07), DARKOAK, solid=True, skip='z')
box((XW, BY0 + 0.06, F), (XW + 0.06, BY1 - 0.06, ST - 0.07), (84, 58, 40), skip='zxyY')
box((XW + 0.06, BY0 + 0.06, F + 0.12), (XW + 0.3, BY1 - 0.06, F + 0.17), OAK, skip='z')     # a foot rest


def plug(y, x, standing=True):
    z = ST
    rod((x, y, z), (x, y, z + 0.035), 0.016, BRASS, 5)
    rod((x, y, z + 0.035), (x, y, z + 0.085), 0.011, (150, 60, 52) if int(y * 37) % 2 else BLACKISH, 5)
    rod((x, y, z + 0.085), (x, y, z + 0.105), 0.005, BRASS, 4)


for middle in (0.65, 2.20):         # the two positions: two rows of plugs and a row of keys
    for k in range(8):
        for row, x in enumerate((XW + 0.45, XW + 0.51)):
            plug(middle - 0.35 + 0.1 * k, x)
    for k in range(8):
        y = middle - 0.35 + 0.1 * k
        rod((XW + 0.57, y, ST), (XW + 0.60, y, ST + 0.05), 0.008, IRON, 4)
        rod((XW + 0.60, y, ST + 0.05), (XW + 0.605, y, ST + 0.065), 0.013, (206, 190, 150), 5, caps=True)
    for k in range(4):              # small round lamps over the keys
        y = middle - 0.24 + 0.16 * k
        rod((XW + 0.63, y, ST), (XW + 0.63, y, ST + 0.012), 0.014, (240, 200, 120) if k == 1 else (210, 200, 180), 6, caps=True)


def cord(a, b, colour, out=0.16, sag=0.28, steps=9, radius=0.008):
    """A cord that hangs between two points and bows out from the board."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    last = a
    for k in range(1, steps + 1):
        t = k / steps
        q = a + (b - a) * t
        bow = 4 * t * (1 - t)
        q = q + (out * bow, 0, -sag * bow)
        rod(last, q, radius, colour, 4)
        last = q


def jack(n):
    along, z = flap_at(n)
    return np.array((FACE + 0.002, BY0 + along, z))


def seat_plug(at):
    rod(at, at + (0.045, 0, 0), 0.015, BRASS, 6)
    rod(at + (0.045, 0, 0), at + (0.085, 0, -0.008), 0.011, BLACKISH, 5)
    return at + (0.085, 0, -0.008)


# patched calls: from a plug on the shelf up into a jack, and the old red cord between 9 and 27
for n, y, colour in ((3, 0.35, BLACKISH), (18, 0.75, (70, 90, 70)), (33, 1.95, BLACKISH), (38, 2.45, (90, 70, 40))):
    cord((XW + 0.45, y, ST + 0.02), seat_plug(jack(n)), colour, 0.2, 0.1)
cord(seat_plug(jack(9)), seat_plug(jack(27)), (176, 40, 34), 0.1, 0.2, 11, 0.01)
# little flaps that have dropped, and lit lamps
for n in (3, 18, 33, 38, 12):
    row, i = divmod(n - 1, 14)
    y = BY0 + (34 + i * 70 + (i * 3 // 14) * 6 + 22) / 1024 * 3.2
    z = F + 0.77 + (348 - (20, 66, 112)[row] - 36) / 348 * 1.08
    m.face([(FACE + 0.004, y - 0.062, z), (FACE + 0.004, y + 0.062, z), (FACE + 0.085, y + 0.062, z - 0.05), (FACE + 0.085, y - 0.062, z - 0.05)],
           (0.5, 0, 0.8), STEELT, BRASS, 0.3)
    m.face([(FACE + 0.004, y - 0.062, z), (FACE + 0.004, y + 0.062, z), (FACE + 0.085, y + 0.062, z - 0.05), (FACE + 0.085, y - 0.062, z - 0.05)],
           (-0.5, 0, -0.8), STEELT, BRASS_DARK, 0.3)
for i in (2, 5, 10, 12):
    y = BY0 + (56 + i * 70 + (i * 3 // 14) * 6) / 1024 * 3.2
    z = F + 0.77 + (348 - 163) / 348 * 1.08
    m.box((FACE, y - 0.017, z - 0.017), (FACE + 0.022, y + 0.017, z + 0.017), CLOTH, (255, 196, 70), skip='x', light=1.9)


def headset(at, lying):
    """A head band with one black earpiece and a pad, on a hook or lying on the shelf."""
    x, y, z = at
    points = []
    for k in range(7):
        a = math.pi * k / 6
        points.append((x, y + 0.085 * math.cos(a), z + 0.085 * math.sin(a)) if not lying else (x + 0.085 * math.sin(a), y + 0.085 * math.cos(a), z + 0.012))
    for a, b in zip(points, points[1:]):
        rod(a, b, 0.006, IRON, 4)
    for q, r in ((points[0], 0.038), (points[-1], 0.022)):
        q = np.array(q)
        d = np.array((0.0, -0.03, 0)) if not lying else np.array((0.0, 0, 0.028))
        rod(q - d / 2, q + d / 2, r, BLACKISH, 8, caps=True)


headset((FACE + 0.06, BY1 - 0.14, F + 1.22), False)
rod((FACE, BY1 - 0.14, F + 1.32), (FACE + 0.07, BY1 - 0.14, F + 1.32), 0.008, BRASS, 5)
cord((FACE + 0.06, BY1 - 0.055, F + 1.21), (XW + 0.6, BY1 - 0.08, ST), BLACKISH, 0.05, 0.1, 6, 0.005)
headset((XW + 0.54, 1.42, ST), True)

# ---- 3. the two operator chairs, which look at the board
CHAIRS = [(-1.72, 0.65), (-1.72, 2.20)]


def operator_chair(x, y):
    """A wooden swivel chair that looks towards -x."""
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        rod((x, y, F + 0.13), (x + 0.25 * math.cos(a), y + 0.25 * math.sin(a), F + 0.02), 0.022, DARKOAK, 4, WOODT)
    rod((x, y, F + 0.11), (x, y, F + 0.42), 0.03, IRON, 8)
    rod((x, y, F + 0.41), (x, y, F + 0.45), 0.21, OAK, 12, WOODT, caps=True)
    for dy in (-0.15, 0.15):
        rod((x + 0.14, y + dy, F + 0.43), (x + 0.23, y + dy, F + 0.86), 0.014, DARKOAK, 5, WOODT)
    box((x + 0.205, y - 0.19, F + 0.73), (x + 0.245, y + 0.19, F + 0.88), OAK)
    rod((x + 0.19, y, F + 0.45), (x + 0.22, y, F + 0.73), 0.01, DARKOAK, 4, WOODT)
    m.collision.boxes.append((x - 0.2, y - 0.2, F, x + 0.25, y + 0.2, F + 0.45, 0, 0, 187, 0))
    m.collision.boxes.append((x + 0.18, y - 0.19, F + 0.45, x + 0.25, y + 0.19, F + 0.88, 0, 0, 187, 0))


for x, y in CHAIRS:
    operator_chair(x, y)

# ---- 4. the wall of the forty-one, on the north wall
PW, PH = 0.42, 0.206
for i in range(41):
    row, column = divmod(i, 9)
    x = -2.55 + column * 0.47 + (0 if row < 4 else 0.47 * 2)
    z = F + 2.22 - row * 0.265
    px, py = (i % 5) * 204, (i // 5) * 100
    box((x - PW / 2, N - 0.022, z - PH / 2), (x + PW / 2, N - 0.004, z + PH / 2), (120, 92, 56), skip='yY')
    picture('pe_plates', (1024, 1024), (px + 3, py + 3, px + 201, py + 97), (x, N - 0.023, z), (0, -1, 0), PW, PH)
# the card of 9 and 27 under their plates: plate 9 is in the first row, plate 27 in the third
_x = -2.55 + 8 * 0.47
note('story', (_x - 0.1, N - 0.012, F + 1.17), (0, -1, 0), 0.66, 0.14, 0.03)
_thread = [(_x + 0.21, F + 2.22), (_x + 0.30, F + 2.02), (_x + 0.29, F + 1.88), (_x + 0.21, F + 1.69)]
for (x0, z0), (x1, z1) in zip(_thread, _thread[1:]):
    rod((x0, N - 0.028, z0), (x1, N - 0.028, z1), 0.007, (184, 36, 30), 4, CLOTH)
# under the plates, a long bench for people who come to make a call, and the old books of the numbers
box((-2.3, N - 0.42, F + 0.42), (0.45, N - 0.04, F + 0.47), OAK)
for x in (-2.25, -0.95, 0.34):
    box((x, N - 0.38, F), (x + 0.07, N - 0.07, F + 0.42), DARKOAK, skip='zZ')
m.collision.boxes.append((-2.3, N - 0.42, F, 0.45, N, F + 0.47, 0, 0, 187, 0))
box((-2.2, N - 0.37, F + 0.47), (-1.25, N - 0.08, F + 0.52), (150, 70, 56), CLOTH, skip='z')
_z = F + 0.47
for dx, colour in ((0.0, (96, 110, 84)), (0.02, (140, 60, 50)), (-0.01, (70, 80, 110)), (0.015, (170, 140, 90))):
    box((-0.1 + dx, N - 0.36, _z), (0.22 + dx, N - 0.12, _z + 0.045), colour, CLOTH, skip='z')
    _z += 0.045
note('rule', (2.62, N - 0.012, F + 1.55), (0, -1, 0), 0.44, 0.22, -0.02)

# ---- 5. the message book on a desk under the window, the jar of wrong numbers
DX0, DY0, DY1 = 2.38, 2.78, 4.22
box((DX0, DY0, F + 0.72), (XE - 0.02, DY1, F + 0.76), OAK, solid=True)
for x in (DX0 + 0.04, XE - 0.09):
    for y in (DY0 + 0.04, DY1 - 0.09):
        box((x, y, F), (x + 0.05, y + 0.05, F + 0.72), DARKOAK, skip='zZ')
box((DX0 + 0.06, DY0 + 0.06, F + 0.62), (XE - 0.04, DY1 - 0.06, F + 0.72), DARKOAK, skip='Z')
m.collision.boxes.append((DX0, DY0, F, XE, DY1, F + 0.76, 0, 0, 187, 0))
BZ = F + 0.76
box((2.50, 3.04, BZ), (2.90, 3.62, BZ + 0.02), (108, 50, 40))
for key, y in (('right', 3.19), ('left', 3.47)):          # the reader looks to +x, so the left page is to the north
    picture('pe_paper', (1024, 1024), PAPERS[key], (2.70, y, BZ + 0.024), (0, 0, 1), 0.27, 0.36, -math.pi / 2)
rod((2.52, 2.90, BZ + 0.012), (2.68, 2.98, BZ + 0.012), 0.008, BLACKISH, 5)
note('wrong', (DX0 - 0.003, 3.95, F + 0.655), (-1, 0, 0), 0.24, 0.125, 0.04)
JAR = np.array((2.62, 3.96, BZ))
for k in range(70):
    a, r = rng.random() * 6.28, 0.085 * math.sqrt(rng.random())
    z = 0.006 + 0.16 * (k / 70) + rng.random() * 0.004
    c = JAR + (r * math.cos(a), r * math.sin(a), z)
    colour = rng.choice(((206, 140, 92), (184, 184, 190), (214, 172, 90)))
    m.face([c + (0.017 * math.cos(b), 0.017 * math.sin(b), rng.random() * 0.004) for b in np.arange(5) * 1.2566], (0, 0, 1), STEELT, colour, 0.2)
for k in range(10):
    a, b = k * math.pi / 5, (k + 1) * math.pi / 5
    for r0, z0, r1, z1 in ((0.105, 0.0, 0.11, 0.24), (0.11, 0.24, 0.085, 0.27)):
        q = [JAR + (r * math.cos(t), r * math.sin(t), z) for t, r, z in ((a, r0, z0), (b, r0, z0), (b, r1, z1), (a, r1, z1))]
        out = (math.cos((a + b) / 2), math.sin((a + b) / 2), 0)
        g.face(q, out, sets.CLEAR_GLASS, uv=[(0, 0), (0.2, 0), (0.2, 0.6), (0, 0.6)])
        g.face(q, tuple(-v for v in out), sets.CLEAR_GLASS, uv=[(0, 0), (0.2, 0), (0.2, 0.6), (0, 0.6)])
    rod(JAR + (0.088 * math.cos(a), 0.088 * math.sin(a), 0.27), JAR + (0.088 * math.cos(b), 0.088 * math.sin(b), 0.27), 0.007, IRON, 4)

# ---- 6. the middle table with two chairs, cups, the lamp over it
TX, TY = 0.45, 2.55


def table(x, y, half_x, half_y, height=0.74):
    box((x - half_x, y - half_y, F + height - 0.035), (x + half_x, y + half_y, F + height), OAK)
    for dx in (-half_x + 0.04, half_x - 0.09):
        for dy in (-half_y + 0.04, half_y - 0.09):
            box((x + dx, y + dy, F), (x + dx + 0.05, y + dy + 0.05, F + height - 0.035), DARKOAK, skip='zZ')
    m.collision.boxes.append((x - half_x, y - half_y, F, x + half_x, y + half_y, F + height, 0, 0, 187, 0))


def chair(x, y, dx, dy):
    """A plain kitchen chair whose sitter looks towards (dx, dy), one of the four directions."""
    for ux in (-0.19, 0.15):
        for uy in (-0.19, 0.15):
            box((x + ux, y + uy, F), (x + ux + 0.04, y + uy + 0.04, F + 0.43), DARKOAK, skip='zZ')
    box((x - 0.21, y - 0.21, F + 0.43), (x + 0.21, y + 0.21, F + 0.47), OAK)
    bx, by = x - dx * 0.19, y - dy * 0.19           # the back stands behind the sitter
    for side in (-0.17, 0.17):
        px, py = bx + abs(dy) * side, by + abs(dx) * side
        box((px - 0.02, py - 0.02, F + 0.47), (px + 0.02, py + 0.02, F + 0.92), DARKOAK, skip='z')
    for z in (0.66, 0.82):
        box((bx - abs(dy) * 0.18 - abs(dx) * 0.012, by - abs(dx) * 0.18 - abs(dy) * 0.012, F + z),
            (bx + abs(dy) * 0.18 + abs(dx) * 0.012, by + abs(dx) * 0.18 + abs(dy) * 0.012, F + z + 0.09), OAK)
    m.collision.boxes.append((x - 0.21, y - 0.21, F, x + 0.21, y + 0.21, F + 0.47, 0, 0, 187, 0))


def mug(x, y, z, colour):
    m.vessel((x, y, z), 0.09, 0.035, 0.042, 0.07, colour, (110, 76, 56), STEELT)
    for a, b in (((0.04, 0.07), (0.065, 0.06)), ((0.065, 0.06), (0.065, 0.035)), ((0.065, 0.035), (0.038, 0.022))):
        rod((x, y + a[0], z + a[1]), (x, y + b[0], z + b[1]), 0.006, colour, 4)


table(TX, TY, 0.28, 0.42)
chair(TX - 0.92, TY, 1, 0)
chair(TX + 0.92, TY, -1, 0)
mug(TX - 0.15, TY + 0.24, F + 0.74, (196, 82, 66))
mug(TX + 0.15, TY - 0.26, F + 0.74, (92, 130, 150))
m.vessel((TX + 0.02, TY + 0.08, F + 0.74), 0.07, 0.07, 0.11, 0.045, (232, 228, 214), (188, 130, 70), STEELT)      # a bowl of soup
note('calendar', (XW + 0.012, 3.2, F + 1.6), (1, 0, 0), 0.24, 0.34, 0.02)


def hanging_lamp(x, y, z, colour=(84, 130, 100)):
    rod((x, y, z + 0.13), (x, y, C), 0.008, BLACKISH, 4)
    m.rod((x, y, z + 0.13), (x, y, z), 0.04, STEELT, colour, 10, False, 0.2, True)
    m.box((x - 0.04, y - 0.04, z - 0.01), (x + 0.04, y + 0.04, z + 0.07), STEELT, (255, 236, 180), light=1.45)


hanging_lamp(TX, TY, F + 2.0)
for y in (0.65, 2.2):               # one lamp over each position, high enough to leave the board free
    hanging_lamp(-2.25, y, F + 2.35, (70, 110, 90))
hanging_lamp(1.2, 4.6, F + 2.45)
hanging_lamp(1.3, -2.7, F + 2.2, (190, 120, 90))
hanging_lamp(-1.7, -2.7, F + 2.3, (120, 120, 124))

# ---- 7. the stove with its kettle, the crank telephone, the distribution frame
SX, SY = 2.50, 4.88
box((SX - 0.38, SY - 0.38, F), (SX + 0.38, SY + 0.38, F + 0.015), (120, 116, 110), STEELT, skip='z')
for k in range(4):
    a = k * math.pi / 2 + math.pi / 4
    rod((SX + 0.17 * math.cos(a), SY + 0.17 * math.sin(a), F), (SX + 0.14 * math.cos(a), SY + 0.14 * math.sin(a), F + 0.14), 0.025, BLACKISH, 5)
for r0, z0, r1, z1 in ((0.17, 0.14, 0.23, 0.32), (0.23, 0.32, 0.22, 0.55), (0.22, 0.55, 0.19, 0.66)):
    m.rod((SX, SY, F + z0), (SX, SY, F + z1), r0, STEELT, (60, 56, 54), 12, False, r1)
rod((SX, SY, F + 0.65), (SX, SY, F + 0.69), 0.235, BLACKISH, 12, caps=True)
box((SX - 0.245, SY - 0.09, F + 0.3), (SX - 0.17, SY + 0.09, F + 0.48), IRON, STEELT)
box((SX - 0.249, SY - 0.05, F + 0.35), (SX - 0.244, SY + 0.05, F + 0.40), (255, 140, 50), STEELT, light=1.4)
rod((SX + 0.08, SY + 0.1, F + 0.68), (SX + 0.08, SY + 0.1, C), 0.065, (80, 74, 70), 8)
m.rod((SX - 0.07, SY - 0.07, F + 0.69), (SX - 0.07, SY - 0.07, F + 0.82), 0.1, STEELT, (190, 196, 204), 10, True, 0.075)
rod((SX - 0.14, SY - 0.07, F + 0.73), (SX - 0.21, SY - 0.07, F + 0.83), 0.016, (190, 196, 204), 5, caps=True)
for a, b in (((-0.07, 0.82), (-0.07, 0.9)), ((-0.07, 0.9), (0.03, 0.9)), ((0.03, 0.9), (0.01, 0.82))):
    rod((SX + a[0], SY - 0.07, F + a[1]), (SX + b[0], SY - 0.07, F + b[1]), 0.008, BLACKISH, 4)
m.collision.boxes.append((SX - 0.25, SY - 0.25, F, SX + 0.25, SY + 0.25, F + 0.9, 0, 0, 187, 0))

# the crank telephone on the partition, beside the night door
CX = 2.70
box((CX - 0.15, PY[1], F + 1.15), (CX + 0.15, PY[1] + 0.12, F + 1.62), DARKOAK, skip='y')
for dx in (-0.055, 0.055):
    rod((CX + dx, PY[1] + 0.12, F + 1.53), (CX + dx, PY[1] + 0.15, F + 1.53), 0.042, BRASS, 8, caps=True)
rod((CX, PY[1] + 0.12, F + 1.36), (CX, PY[1] + 0.20, F + 1.36), 0.022, BLACKISH, 6, caps=True, end=0.038)
rod((CX + 0.15, PY[1] + 0.06, F + 1.3), (CX + 0.21, PY[1] + 0.06, F + 1.3), 0.009, IRON, 4)
rod((CX + 0.21, PY[1] + 0.06, F + 1.3), (CX + 0.21, PY[1] + 0.06, F + 1.22), 0.009, IRON, 4)
rod((CX + 0.21, PY[1] + 0.06, F + 1.22), (CX + 0.25, PY[1] + 0.06, F + 1.22), 0.014, DARKOAK, 6, WOODT, caps=True)
rod((CX - 0.19, PY[1] + 0.07, F + 1.42), (CX - 0.19, PY[1] + 0.07, F + 1.22), 0.022, BLACKISH, 6, caps=True, end=0.035)

# the frame where the forty-one pairs come in: iron uprights, strips of terminals and coloured wire up into the ceiling
for x in (-0.55, 0.20, 0.95):
    box((x, PY[1], F), (x + 0.045, PY[1] + 0.16, F + 2.3), (62, 62, 66), CLOTH, skip='z')
for z in (0.55, 0.95, 1.35, 1.75, 2.15):
    box((-0.55, PY[1] + 0.02, F + z), (1.0, PY[1] + 0.06, F + z + 0.035), (62, 62, 66), CLOTH)
    for k in range(14):
        x = -0.47 + k * 0.103 + (0.04 if k > 6 else 0)
        box((x + 0.008, PY[1] + 0.06, F + z - 0.012), (x + 0.032, PY[1] + 0.09, F + z + 0.047), (190, 180, 150), STEELT, skip='y')
for k, colour in enumerate(((170, 70, 60), (90, 120, 90), (80, 90, 130), (190, 160, 90), (60, 60, 60), (200, 200, 190))):
    x0, x1 = -0.42 + 0.25 * k, -0.30 + 0.17 * k
    z = (0.6, 1.0, 1.4, 1.8)[k % 4]
    for a, b in (((x0, 0.11, z), (x1, 0.17, z + 0.45)), ((x1, 0.17, z + 0.45), (0.0 + 0.04 * k, 0.12, 2.35)),
                 ((0.0 + 0.04 * k, 0.12, 2.35), (0.0 + 0.04 * k, 0.08, C - F))):
        rod((a[0], PY[1] + a[1], F + a[2]), (b[0], PY[1] + b[1], F + b[2]), 0.007, colour, 3)
m.collision.boxes.append((-0.55, PY[1], F, 1.0, PY[1] + 0.22, F + 2.3, 0, 0, 187, 0))

# a coat rack with a coat by the front door, a bench with a cushion by the window wall
rod((2.95, 0.05, F + 1.7), (2.95, 1.05, F + 1.7), 0.015, DARKOAK, 5, WOODT)
def coat(y, colour):
    """A coat on a flat wooden hanger under the rail: sloping shoulders, two sleeves, a hem that is wider than the chest."""
    def piece(x, points, tint=colour):
        m.face([(x, y + u, F + z) for u, z in points], (-1, 0, 0), 'pe_coat', tint,
               uv=[((u + 0.25) / 0.5, (1.70 - z) / 1.0) for u, z in points])
    piece(2.905, [(-0.05, 1.65), (0.05, 1.65), (0.185, 1.55), (-0.185, 1.55)])
    piece(2.905, [(-0.185, 1.55), (0.185, 1.55), (0.135, 1.36), (-0.135, 1.36)])
    piece(2.905, [(-0.135, 1.36), (0.135, 1.36), (0.19, 0.74), (-0.19, 0.74)])
    dark = tuple(int(c * 0.82) for c in colour)
    for side in (-1, 1):
        piece(2.89, [(side * u, z) for u, z in ((0.14, 1.57), (0.19, 1.54), (0.23, 0.99), (0.165, 0.98))], dark)
        piece(2.886, [(side * u, z) for u, z in ((0.032, 1.46), (0.05, 1.655), (0.095, 1.55))], dark)        # the collar
    edge = [(-0.05, 1.65), (-0.185, 1.55), (-0.23, 0.99), (-0.165, 0.98), (-0.142, 1.29), (-0.19, 0.74), (0.19, 0.74), (0.142, 1.29),
            (0.165, 0.98), (0.23, 0.99), (0.185, 1.55), (0.05, 1.65)]
    for (u0, z0), (u1, z1) in zip(edge, edge[1:] + edge[:1]):
        normal = np.array((0.0, z0 - z1, u1 - u0))
        m.face([(2.905, y + u0, F + z0), (2.905, y + u1, F + z1), (2.975, y + u1, F + z1), (2.975, y + u0, F + z0)],
               normal / np.linalg.norm(normal), CLOTH, dark, 0.5)
    for side in (-1, 1):                                          # the shoulders of the hanger and its hook
        rod((2.93, y, F + 1.685), (2.93, y + side * 0.17, F + 1.585), 0.012, OAK, 5, WOODT, True)
    rod((2.93, y, F + 1.685), (2.945, y, F + 1.715), 0.004, IRON, 4)


coat(0.30, (86, 102, 134))
coat(0.82, (150, 108, 72))
# a shelf over the rail, and on it a hat
box((2.84, 0.05, F + 1.735), (XE, 1.05, F + 1.755), OAK)
for y in (0.08, 0.98):
    box((2.92, y, F + 1.66), (XE, y + 0.025, F + 1.735), DARKOAK)
rod((2.87, 0.56, F + 1.755), (2.87, 0.56, F + 1.768), 0.125, (84, 70, 52), 10, CLOTH, True)
rod((2.87, 0.56, F + 1.768), (2.87, 0.56, F + 1.855), 0.08, (84, 70, 52), 10, CLOTH, True, end=0.066)
rod((2.87, 0.56, F + 1.768), (2.87, 0.56, F + 1.788), 0.083, (44, 34, 28), 10, CLOTH)

# ---- 8. the night room: a bed, a wash stand, a night table
BED = (1.95, -4.22)
bx0, bx1, by0, by1 = 0.90, 2.98, -4.78, -3.72
for x in (bx0, bx1 - 0.06):
    for y in (by0, by1 - 0.06):
        box((x, y, F), (x + 0.06, y + 0.06, F + (0.95 if x > 2 else 0.68)), DARKOAK, skip='z')
box((bx0, by0, F + 0.26), (bx1, by1, F + 0.38), OAK)
box((bx1 - 0.05, by0 + 0.06, F + 0.55), (bx1 - 0.02, by1 - 0.06, F + 0.88), OAK)
box((bx0 + 0.02, by0 + 0.06, F + 0.55), (bx0 + 0.05, by1 - 0.06, F + 0.62), OAK)
box((bx0 + 0.07, by0 + 0.04, F + 0.38), (bx1 - 0.07, by1 - 0.04, F + 0.54), (232, 226, 210), CLOTH)
box((bx0 + 0.07, by0 + 0.02, F + 0.54), (bx1 - 0.62, by1 - 0.02, F + 0.575), (158, 64, 52), CLOTH)
for y in (by0 + 0.02, by1 - 0.02):
    box((bx0 + 0.07, y - 0.012, F + 0.36), (bx1 - 0.62, y + 0.012, F + 0.54), (158, 64, 52), CLOTH, skip='Z')
box((bx0 + 0.45, by0 + 0.02, F + 0.576), (bx0 + 0.6, by1 - 0.02, F + 0.582), (222, 196, 140), CLOTH, skip='z')
box((bx1 - 0.52, by0 + 0.14, F + 0.54), (bx1 - 0.12, by1 - 0.14, F + 0.66), (240, 238, 228), CLOTH)
m.collision.boxes.append((bx0, by0, F, bx1, by1, F + 0.56, 0, 0, 187, 0))
# the night table with a lamp and an alarm clock
table(0.56, -4.55, 0.22, 0.22, 0.6)
m.rod((0.5, -4.6, F + 0.6), (0.5, -4.6, F + 0.78), 0.07, STEELT, BRASS, 8, True, 0.02)
m.rod((0.5, -4.6, F + 0.76), (0.5, -4.6, F + 0.9), 0.13, STEELT, (240, 210, 150), 10, False, 0.07, True)
rod((0.66, -4.5, F + 0.66), (0.66, -4.44, F + 0.66), 0.055, (180, 60, 46), 10, caps=True)
rod((0.66, -4.439, F + 0.66), (0.66, -4.436, F + 0.66), 0.045, (240, 236, 222), 10, caps=True)
# the wash stand with a jug and a basin, a towel on its rail and a small mirror of tin
table(0.0, -2.45, 0.28, 0.36, 0.78)
m.vessel((0.02, -2.34, F + 0.78), 0.09, 0.09, 0.17, 0.035, (236, 234, 224), (150, 186, 204), STEELT)
m.vessel((-0.02, -2.68, F + 0.78), 0.24, 0.075, 0.055, 0.19, (236, 234, 224), (150, 186, 204), STEELT)
for a_, b_ in (((0.062, 0.2), (0.125, 0.18)), ((0.125, 0.18), (0.125, 0.09)), ((0.125, 0.09), (0.07, 0.05))):     # the jug's handle
    rod((-0.02, -2.68 - a_[0], F + 0.78 + a_[1]), (-0.02, -2.68 - b_[0], F + 0.78 + b_[1]), 0.012, (236, 234, 224), 5, caps=True)
rod((-0.02, -2.63, F + 0.98), (-0.02, -2.59, F + 1.025), 0.022, (236, 234, 224), 5, caps=True, end=0.012)          # and its lip
rod((0.28, -2.75, F + 0.62), (0.28, -2.15, F + 0.62), 0.012, DARKOAK, 4, WOODT)
box((0.29, -2.62, F + 0.3), (0.3, -2.34, F + 0.63), (210, 186, 150), CLOTH)
box((PX[1], -2.6, F + 1.3), (PX[1] + 0.03, -2.3, F + 1.7), DARKOAK, skip='x')
box((PX[1] + 0.03, -2.57, F + 1.33), (PX[1] + 0.033, -2.33, F + 1.67), (138, 160, 170), STEELT, skip='x')
# a chest of drawers for the spare blankets, against the front wall
box((2.50, -2.60, F), (XE, -1.50, F + 0.86), OAK, solid=True, skip='zX')
for z in (0.08, 0.34, 0.60):
    box((2.485, -2.54, F + z), (2.50, -1.56, F + z + 0.2), DARKOAK, skip='X')
    for y in (-2.25, -1.85):
        rod((2.485, y, F + z + 0.1), (2.46, y, F + z + 0.1), 0.02, BRASS, 6, caps=True)
for z, colour in ((0.86, (120, 130, 90)), (0.94, (170, 92, 60))):
    box((2.55, -2.45, F + z), (2.95, -1.9, F + z + 0.08), colour, CLOTH)
# a rag rug beside the bed
for k, colour in enumerate(((150, 76, 56), (200, 170, 110), (96, 116, 120))):
    d = 0.13 * k
    rect(2, F + 0.004 + 0.002 * k, (1.15 + d, -3.55 + d), (2.55 - d, -2.6 - d), 1, CLOTH, colour, 0.5)
box((1.56, S, F + 1.29), (2.24, S + 0.02, F + 1.83), DARKOAK, skip='y')
picture('pe_photo', (256, 256), (0, 32, 256, 224), (1.9, S + 0.022, F + 1.56), (0, 1, 0), 0.6, 0.45)

# ---- 9. the battery room: two racks of glass jars, the work bench, the line man's belt and irons
def jar(x, y, z):
    """One wet cell: a glass jar with acid, two plates that stand out of it, and a label band."""
    for k in range(8):
        a, b = (k + 0.5) * math.pi / 4, (k + 1.5) * math.pi / 4
        q = [(x + 0.085 * math.cos(t), y + 0.085 * math.sin(t), z + h) for t, h in ((a, 0), (b, 0), (b, 0.23), (a, 0.23))]
        out = (math.cos((a + b) / 2), math.sin((a + b) / 2), 0)
        g.face(q, out, sets.CLEAR_GLASS, uv=[(0, 0), (0.2, 0), (0.2, 0.6), (0, 0.6)])
        g.face(q, tuple(-v for v in out), sets.CLEAR_GLASS, uv=[(0, 0), (0.2, 0), (0.2, 0.6), (0, 0.6)])
    m.rod((x, y, z + 0.004), (x, y, z + 0.17), 0.079, STEELT, (112, 150, 140), 8, True)
    for dy, colour in ((-0.04, (150, 70, 50)), (0.04, (120, 122, 126))):
        box((x - 0.035, y + dy - 0.012, z + 0.15), (x + 0.035, y + dy + 0.012, z + 0.28), colour, STEELT, skip='z')


JY = [-4.25 + 0.27 * k for k in range(9)]
for z in (0.35, 0.95, 1.55):
    box((XW, -4.45, F + z - 0.035), (XW + 0.34, -1.85, F + z), OAK)
    for k, y in enumerate(JY):
        jar(XW + 0.17, y, F + z)
        if k:
            rod((XW + 0.17, JY[k - 1] + 0.04, F + z + 0.28), (XW + 0.17, y - 0.04, F + z + 0.28), 0.007, (170, 80, 50), 3)
for y in (-4.45, -3.15, -1.89):
    box((XW, y, F), (XW + 0.34, y + 0.04, F + 1.9), DARKOAK, skip='z')
m.collision.boxes.append((XW, -4.45, F, XW + 0.36, -1.85, F + 1.9, 0, 0, 187, 0))
note('batteries', (XW + 0.012, -3.1, F + 2.12), (1, 0, 0), 0.6, 0.17, 0.02)
# the bench on the south wall
box((-2.55, S, F + 0.82), (PX[0] - 0.05, S + 0.55, F + 0.88), OAK)
for x in (-2.5, PX[0] - 0.16):
    box((x, S + 0.04, F), (x + 0.07, S + 0.5, F + 0.82), DARKOAK, skip='zZ')
box((-2.43, S + 0.1, F + 0.25), (PX[0] - 0.16, S + 0.45, F + 0.29), DARKOAK)
m.collision.boxes.append((-2.55, S, F, PX[0] - 0.05, S + 0.55, F + 0.88, 0, 0, 187, 0))
# on it: a test set in a leather case with a handset, a vice, pliers, a coil of wire
box((-2.3, S + 0.12, F + 0.88), (-1.98, S + 0.36, F + 1.06), (112, 72, 46), PLANK)
rod((-2.25, S + 0.24, F + 1.09), (-2.03, S + 0.24, F + 1.09), 0.022, BLACKISH, 6, caps=True)
for x in (-2.25, -2.03):
    rod((x, S + 0.24, F + 1.06), (x, S + 0.24, F + 1.11), 0.034, BLACKISH, 8, caps=True)
box((-0.92, S + 0.36, F + 0.88), (-0.72, S + 0.55, F + 0.98), IRON, STEELT)
rod((-0.82, S + 0.45, F + 0.98), (-0.82, S + 0.45, F + 1.04), 0.04, IRON, 8, caps=True)
for dx in (0.0, 0.06):
    rod((-1.45 + dx, S + 0.2, F + 0.89), (-1.3 - dx, S + 0.42, F + 0.89), 0.008, (170, 60, 46), 4)


def coil(at, radius, axis, colour, turns=3):
    """A coil of wire as a few rings."""
    c = np.array(at, float)
    a, b = [k for k in range(3) if k != axis]
    for n in range(turns):
        last = None
        for k in range(11):
            t = k * math.pi / 5
            q = c.copy()
            q[a] += (radius - 0.012 * n) * math.cos(t)
            q[b] += (radius - 0.012 * n) * math.sin(t)
            q[axis] += 0.016 * n
            if last is not None:
                rod(last, q, 0.008, colour, 3)
            last = q


coil((-1.72, S + 0.3, F + 0.89), 0.13, 2, (170, 100, 60))
coil((-1.15, S + 0.04, F + 1.6), 0.2, 1, (60, 60, 62))
# tools on the wall over the bench: a board with what a tester needs
box((-2.45, S, F + 1.25), (-1.5, S + 0.025, F + 1.85), OAK, skip='y')
_y = S + 0.04
rod((-2.34, _y, F + 1.36), (-2.34, _y, F + 1.62), 0.016, DARKOAK, 6, WOODT, True)          # a hammer
box((-2.41, S + 0.025, F + 1.62), (-2.27, S + 0.065, F + 1.69), IRON, STEELT)
for a_, b_, colour in (((-2.14, 1.38), (-2.04, 1.62), (170, 60, 46)), ((-2.02, 1.38), (-2.12, 1.62), (170, 60, 46)),
                       ((-2.04, 1.62), (-2.10, 1.74), IRON), ((-2.12, 1.62), (-2.06, 1.74), IRON)):    # pliers
    rod((a_[0], _y, F + a_[1]), (b_[0], _y, F + b_[1]), 0.012, colour, 5, caps=True)
for x, colour in ((-1.88, (190, 150, 60)), (-1.74, (90, 120, 90))):                               # two screwdrivers
    rod((x, _y, F + 1.56), (x, _y, F + 1.72), 0.022, colour, 6, caps=True)
    rod((x, _y, F + 1.34), (x, _y, F + 1.56), 0.007, IRON, 5, caps=True)
coil((-1.6, S + 0.04, F + 1.56), 0.07, 1, (170, 100, 60), 2)

# the belt and the climbing irons on the wall to the night room
WX0 = PX[0]
rod((WX0, -3.1, F + 1.735), (WX0 - 0.09, -3.1, F + 1.735), 0.016, IRON, 5, caps=True)
for k in range(10):                 # the wide leather belt hangs as a loop
    t0, t1 = k * math.pi / 5, (k + 1) * math.pi / 5
    q = [np.array((WX0 - 0.06, -3.1 + 0.36 * math.cos(t), F + 1.47 + 0.27 * math.sin(t))) for t in (t0, t1)]
    w = np.array((0.0, 0, 0.09))
    for n in (-1, 1):
        m.face([q[0], q[1], q[1] - w, q[0] - w], (n, 0, 0), PLANK, (132, 84, 48), 0.4)
for y, colour in ((-3.3, IRON), (-3.14, (170, 60, 46)), (-2.98, IRON)):
    box((WX0 - 0.1, y - 0.04, F + 0.98), (WX0 - 0.07, y + 0.04, F + 1.2), (112, 72, 46), PLANK)
    rod((WX0 - 0.085, y, F + 1.18), (WX0 - 0.085, y, F + 1.32), 0.012, colour, 5)
for y in (-2.1, -1.8):             # climbing irons: a bar along the leg, a stirrup, a spike and two straps
    rod((WX0 - 0.05, y, F + 0.95), (WX0 - 0.05, y, F + 1.62), 0.018, IRON, 5)
    rod((WX0 - 0.05, y, F + 0.95), (WX0 - 0.17, y, F + 0.93), 0.018, IRON, 5, caps=True)
    rod((WX0 - 0.05, y, F + 1.05), (WX0 - 0.16, y, F + 0.83), 0.016, IRON, 5, end=0.002)
    for z in (1.12, 1.55):
        box((WX0 - 0.09, y - 0.07, F + z), (WX0 - 0.02, y + 0.07, F + z + 0.05), (132, 84, 48), PLANK)
    rod((WX0, y, F + 1.66), (WX0 - 0.05, y, F + 1.6), 0.01, IRON, 4)

m.make()
g.make(glass=True)

# The barn's two wide openings go right through the house, and our walls with the doors close it. The check that nothing of ours is
# outside the building gets these two walls added to the barn as it is in the game, and nothing else.
_gables = []
for x in (XW - T / 2, XE + T / 2):
    q = p.world([(x, PORCH[0], 0), (x, PORCH[1], 0), (x, PORCH[1], PORCH_TOP), (x, PORCH[0], PORCH_TOP)])
    _gables += [q[[0, 1, 2]], q[[0, 2, 3]]]
_before, _closed = p.in_game, copy.copy(p.in_game)
_closed.solid = lambda: np.vstack([_before.solid(), np.array(_gables)])
p.in_game = _closed

# ---- 11. outside: the pole beside the road and its wires to the gable
out = sets.Set(p, 'pole', (0, 0, 0), -90, 9)
o = out.mesh
POLE = (5.70, -4.30)
o.rod((*POLE, -0.3), (*POLE, 6.4), 0.12, WOODT, (116, 92, 70), 8, True, 0.09)
for z in (6.2, 5.85):
    o.box((POLE[0] - 0.05, POLE[1] - 0.55, z), (POLE[0] + 0.05, POLE[1] + 0.55, z + 0.09), WOODT, (116, 92, 70))
    for dy in (-0.45, -0.15, 0.15, 0.45):
        o.rod((POLE[0], POLE[1] + dy, z + 0.09), (POLE[0], POLE[1] + dy, z + 0.17), 0.03, STEELT, (130, 180, 170), 6, True)
o.box((4.40, -1.55, 4.05), (4.50, -0.65, 4.13), WOODT, (116, 92, 70))
for dy, dz in ((-0.4, 0), (0.0, 0), (0.4, 0)):
    a = np.array((POLE[0], POLE[1] + dy, 6.3 + dz))
    b = np.array((4.48, -1.1 + dy, 4.17))
    last = a
    for k in range(1, 7):
        t = k / 6
        q = a + (b - a) * t - (0, 0, 0.25 * 4 * t * (1 - t))
        o.rod(last, q, 0.008, STEELT, BLACKISH, 3, False)
        last = q
    o.rod((4.45, -1.1 + dy, 4.13), (4.45, -1.1 + dy, 4.2), 0.03, STEELT, (130, 180, 170), 6, True)
o.collision.boxes.append((POLE[0] - 0.1, POLE[1] - 0.1, -0.3, POLE[0] + 0.1, POLE[1] + 0.1, 3.0, 0, 0, 187, 0))
# the sign of the company, on the outer wall south of the door, where the road sees it
o.box((4.41, -1.3, 1.25), (4.43, -0.2, 1.87), WOODT, DARKOAK, skip='x')
o.face([(4.432, -1.25, 1.29), (4.432, -0.25, 1.29), (4.432, -0.25, 1.83), (4.432, -1.25, 1.83)], (1, 0, 0), 'pe_paper',
       uv=[(0, 420 / 1024), (0.5, 420 / 1024), (0.5, 160 / 1024), (0, 160 / 1024)])
o.box((XE + T + 0.02, 2.6, F + 0.4), (XE + T + 0.34, 4.45, F + 0.45), WOODT, OAK)        # a bench under the window
for y in (2.66, 4.33):
    o.box((XE + T + 0.05, y, F), (XE + T + 0.31, y + 0.06, F + 0.4), WOODT, DARKOAK, skip='zZ')
o.collision.boxes.append((XE + T, 2.6, F, XE + T + 0.34, 4.45, F + 0.45, 0, 0, 187, 0))
for x in (-3.55, -4.05):            # a spare ladder against the north side of the back porch
    o.rod((x, 4.2, F), (x, 4.55, F + 2.7), 0.025, WOODT, OAK, 5)
for k in range(1, 9):
    y, z = 4.2 + 0.35 * k / 9, F + 2.7 * k / 9
    o.rod((-4.05, y, z), (-3.55, y, z), 0.016, WOODT, DARKOAK, 4, False)
o.collision.boxes.append((-4.1, 4.2, F, -3.5, 4.55, F + 2.0, 0, 0, 187, 0))
for z in (0.02, 0.62):              # a drum of new wire
    o.rod((-3.6, 0.65, F + z), (-3.6, 0.65, F + z + 0.05), 0.36, WOODT, OAK, 12, True)
o.rod((-3.6, 0.65, F + 0.07), (-3.6, 0.65, F + 0.62), 0.24, STEELT, (92, 92, 96), 12, False)
o.collision.boxes.append((-3.96, 0.29, F, -3.24, 1.01, F + 0.67, 0, 0, 187, 0))
# the pole is its own model, so it goes outside the room
_models = p.__dict__.pop('set_models')
o.make()
p.set_models[False][0].outside, p.set_models[False][0].group = True, visible.Group.ALWAYS
p.set_models = _models
p.sets = [n for n in p.sets if not n['label'].startswith('pole')]

# ---- doors
p.door('glass', (XE + T / 2, FRONT_DOOR[0] - 0.03, F + 0.005), 90)
p.door('panel', (XW - T / 2, BACK_DOOR[0] - 0.03, F + 0.005), 90)
p.door('panel', (NIGHT_DOOR[0] - 0.03, sum(PY) / 2, F + 0.005), 0)

# ---- Open San Andreas
ANGLE = math.degrees(math.atan2(AXES[0, 1], AXES[0, 0]))


def turned_box(x0, y0, x1, y1, top):
    c = p.world(((x0 + x1) / 2, (y0 + y1) / 2, 0))[0]
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (c[0] - (x1 - x0) / 2, c[1] - (y1 - y0) / 2, ORIGIN[2] + F - 0.2,
                                               c[0] + (x1 - x0) / 2, c[1] + (y1 - y0) / 2, ORIGIN[2] + top)


p.ini = '''[Indoor.PhoneExchange]
Box=%s
Rotation=%.2f
Name=SVCUNT
Sky=12
Windows=1
''' % (turned_box(XW - 0.05, S - 0.05, XE + 0.05, N + 0.05, C + 0.1), ANGLE % 180)

# ---- the people: two operators who take turns, and the line man
h = life.Home(p)
for name, x, y in (('street', 6.6, 1.85), ('porch', 3.75, 1.85), ('door', 2.35, 1.85), ('middle', 1.55, 1.3), ('west of table', -0.95, 1.4), ('behind one', -0.95, -0.3),
                   ('seat one', -2.0, -0.3), ('seat two', -2.0, 3.1), ('behind two', -0.95, 3.05), ('by the desk', 1.75, 3.5), ('north', 0.6, 3.65),
                   ('east chair', 2.1, 2.0), ('stove', 1.75, 4.55), ('at the night door', 1.85, 0.1), ('night', 1.85, -1.35),
                   ('by the bed', 1.55, -3.0), ('wash', 0.85, -2.45), ('at the battery door', -1.45, 0.05), ('batteries', -1.45, -1.4),
                   ('jars', -1.75, -2.9), ('bench', -1.5, -3.7)):
    h.point(name, x, y, F)
h.link('street', 'porch', 'door', 'middle', 'west of table', 'behind one', 'seat one')
h.point('left of table', TX - 0.52, TY - 0.95, F)
h.point('right of table', TX + 0.52, TY - 0.95, F)
h.link('west of table', 'left of table')
h.link('middle', 'right of table')
h.link('west of table', 'behind two', 'seat two')
h.link('behind two', 'north', 'stove')
h.link('middle', 'east chair', 'by the desk', 'north')
h.link('middle', 'at the night door', 'night', 'by the bed')
h.link('night', 'wash')
h.link('behind one', 'at the battery door', 'batteries', 'jars', 'bench')
h.spot('board one', 'seat one', CHAIRS[0], (-1, 0), 'at_table', F, up=0.08)
h.spot('board two', 'seat two', CHAIRS[1], (-1, 0), 'at_table', F, up=0.08)
h.spot('lunch', 'left of table', (TX - 0.92, TY), (1, 0), 'eat', F, up=0.1)
h.spot('supper', 'right of table', (TX + 0.92, TY), (-1, 0), 'eat', F, up=0.1)
h.spot('book', 'by the desk', (1.95, 3.35), (1, 0), 'look', F)
h.spot('stove', 'stove', (1.95, 4.75), (1, 0), 'stand', F)
h.spot('bed', 'by the bed', (BED[0], -4.22), (0, 1), 'sleep_left', F, up=-0.15)
h.spot('wash', 'wash', (0.55, -2.45), (-1, 0), 'wash', F)
h.spot('jars', 'jars', (-2.2, -2.9), (-1, 0), 'look', F)
h.spot('bench', 'bench', (-1.5, -3.95), (0, -1), 'stand', F)
h.away(8.0, -22.0, 0.05)
h.away(12.0, -16.0, 0.05)
h.away_during('WUZI5')    # a race starts at the farm, 29 m north of the porch
h.person(196, 'woman', {5: 'board one', 12: 'lunch', 13: 'board one', 18: 'book', 19: 'out'})
h.person(129, 'woman', {6: 'wash', 7: 'bed', 14: 'supper', 15: 'stove', 16: 'out', 18: 'board two'})
h.person(161, 'man', {7: 'bench', 9: 'out', 12: 'supper', 13: 'jars', 15: 'bench', 17: 'book', 18: 'out'})

# ---- what must work
p.street = p.world((8.0, 1.9, 0.3))[0]
p.opening((XE, FRONT_DOOR[0], F), (4.40, FRONT_DOOR[1], DOOR_TOP), 0)
p.opening((XE, WINDOW[0], WINDOW[2]), (4.40, WINDOW[1], WINDOW[3]), 0)
p.opening((-4.60, BACK_DOOR[0], F), (XW, BACK_DOOR[1], DOOR_TOP), 0)
p.opening((4.20, PORCH[0], F), (4.40, PORCH[1], PORCH_TOP), 0)      # the mouths of the two porches
p.opening((-4.60, PORCH[0], F), (-4.40, PORCH[1], PORCH_TOP), 0)
spot = lambda x, y: p.world((x, y, F + 0.2))[0]
p.goals = {'inside the front door': spot(2.3, 1.85), 'behind the operators': spot(-1.2, 1.4), 'at the name plates': spot(-0.5, 4.7),
           'at the message book': spot(1.9, 3.5), 'at the stove': spot(1.8, 4.6), 'by the crank telephone': spot(2.6, 0.1),
           'in the night room': spot(1.7, -2.9), 'at the wash stand': spot(0.75, -2.45), 'at the jars': spot(-2.0, -2.9),
           'at the bench': spot(-1.5, -3.9), 'on the back porch': p.world((-3.8, 2.6, F + 0.2))[0]}
eye = lambda x, y: p.world((x, y, F + 1.65))[0]
EYES = [eye(*q) for q in ((2.3, 1.85), (-1.1, 1.4), (-0.5, 4.5), (1.8, 3.4), (2.2, 0.3), (-2.4, 4.3), (1.8, -1.3), (1.2, -3.0),
                          (-1.5, -1.3), (-1.8, -3.6), (2.6, 3.6), (-2.6, 3.8), (0.3, 1.0))]


def shot(eye_at, target, fov=85, size=(1600, 1000), cut_at=None, textures=1024):
    return scene.picture(p.things(), p.world(eye_at)[0], p.world(target)[0], size, fov,
                         cut=None if cut_at is None else ORIGIN[2] + cut_at, textures=textures)


VIEWS = {
    'road': ((13.0, -5.0, 3.0), (2.0, 0.6, 1.8), 65),
    'porch': ((7.6, 2.6, 1.8), (3.0, 2.0, 1.4), 70),
    'entry': ((2.8, 1.85, 1.75), (-3.0, 1.6, 1.1), 92),
    'board': ((-0.3, 0.2, 1.85), (-2.9, 1.7, 1.1), 80),
    'board_close': ((-1.55, 1.45, 1.6), (-2.9, 1.45, 1.15), 80),
    'plates': ((-0.3, 2.3, 1.7), (-0.3, 5.4, 1.45), 80),
    'story': ((1.15, 4.1, 1.65), (1.2, 5.4, 1.6), 75),
    'desk': ((1.55, 2.9, 1.75), (2.8, 3.55, 0.8), 70),
    'window_wall': ((-1.2, 3.6, 1.75), (3.0, 2.6, 1.0), 85),
    'stove': ((0.4, 3.0, 1.75), (2.6, 4.9, 0.8), 70),
    'frame': ((0.2, 2.0, 1.75), (1.0, -0.6, 1.25), 80),
    'table': ((1.9, 0.7, 2.0), (0.2, 2.7, 0.7), 75),
    'night': ((2.6, -1.1, 1.9), (0.9, -4.2, 0.6), 88),
    'night_back': ((0.1, -4.3, 1.8), (2.4, -1.6, 0.9), 88),
    'wash': ((1.6, -2.0, 1.6), (-0.3, -2.6, 0.95), 70),
    'batteries': ((-0.7, -0.95, 1.85), (-2.6, -3.6, 0.9), 88),
    'belt': ((-2.45, -2.0, 1.65), (-0.5, -2.8, 1.25), 80),
    'bench': ((-1.4, -2.4, 1.75), (-1.5, -4.8, 1.0), 75),
    'back': ((-8.6, 2.6, 1.9), (-3.0, 2.4, 1.3), 65),
    'back_porch': ((-4.5, 4.4, 1.9), (-3.3, 1.2, 0.7), 88),
    'window_out': ((5.6, 3.5, 1.7), (2.0, 3.2, 1.2), 65),
}
SEATS = {'seat_board': (-2.0, 1.45), 'seat_table': (TX, TY), 'seat_night': (1.7, -3.6)}


def plan():
    return scene.picture(p.things(), p.world((0.0, 0.2, 16.0))[0], p.world((0.0, 0.21, F))[0], (1600, 1200), 50,
                         cut=ORIGIN[2] + F + 2.3, swings=p, textures=256)


if __name__ == '__main__':
    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name)
    os.makedirs(os.path.join(out_dir, 'tmp'), exist_ok=True)
    if 'views' in sys.argv:
        for name in sys.argv[2:] or [*VIEWS, *SEATS]:
            if name in SEATS:
                x, y = SEATS[name]
                shot((x, y, F + 5.0), (x, y + 0.01, F), 40, (1000, 1000), F + 2.0).save(os.path.join(out_dir, 'tmp', name + '.png'))
            else:
                shot(*VIEWS[name]).save(os.path.join(out_dir, 'tmp', name + '.png'))
    elif 'plan' in sys.argv:
        plan().save(os.path.join(out_dir, 'plan.png'))
    elif 'progress' in sys.argv:
        image = Image.new('RGB', (1604, 902))
        for i, name in enumerate(('road', 'entry', 'window_wall', 'plates', 'night', 'batteries')):
            image.paste(shot(*VIEWS[name], size=(533, 450)), ((i % 3) * 535, (i // 3) * 452))
        image.save(os.path.join(out_dir, 'progress.png'))
    else:
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
        print(p.ini)
