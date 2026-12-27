"""The snake farm of Dr. E. Harte, in the lonely clapboard house (model conhoos5) west of the drive-in, beside the road. The doctor keeps
rattlesnakes and a few others behind glass for the antivenin that the hospitals of the state use. The porch has the boots, the donation box
and the dog. The hall behind it has two rows of lit cases and the milking table. The laboratory at the north end has the refrigerator and
the list of the people who were saved.

The model stands several times on the map, so this one gets its own number and the others stay as they are."""
import copy
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import col
import cut
import dff
import flat
import life
import pictures
import scene
import sets
from place import Place

p = Place('SnakeFarm', 'conhoos5', (-155, 884), 100700)
building = p.building
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'SnakeFarm')

# All positions are in the frame of the building. The road is at +x, the dirt track and the door of the porch are at -x, and the porch is at +y.
F, C = -1.50, 0.95                                      # floor and ceiling. The land rises to -1.55 under the west end.
PC = 0.79                                               # the ceiling of the porch, below its tin roof
GROUND = -1.63                                          # the land before the door
LEFT, RIGHT, BACK, FRONT = -5.38, 5.38, -3.94, 1.36     # inner faces of the outer walls of the house
PORCH_W, PORCH_E, PORCH_N = -2.08, 1.96, 4.08           # inner faces of the porch
T = 0.10                                                # thickness of our partitions
LAB_WALL = 2.40                                         # the low face of the partition between the hall and the laboratory
FRONT_DOOR = 2.34                                       # where the door of the porch begins
ARCH = (-0.70, 0.90)                                    # the open way from the porch into the hall
LAB_DOOR = (-1.85, -0.85)                               # the open way into the laboratory
EAST, WEST, NORTH, SOUTH, UP, DOWN = (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)

# ---- textures
for archive, names in (('svcunthoose', ('ws_terratiles', 'wall6', 'oakbark64', 'fakestone1_la', 'btdeck256')),
                       ('sfhsb3', ('ah_plnks1', 'mp_diner_woodwall', 'whiteceil_int', 'ah_rywood')),
                       ('lahss2bint2', ('hs2_wall6',))):
    for name in names:
        p.texture(name, like=(archive, name))

SWATCH = dict(white=(228, 228, 220), cream=(214, 204, 176), dark=(44, 40, 38), steel=(158, 163, 166), green=(70, 104, 82),
              red=(150, 52, 44), blue=(78, 104, 150), brown=(104, 70, 44), leather=(176, 128, 72), rubber=(46, 50, 44),
              glow=(255, 222, 150), amber=(214, 164, 46), egg=(232, 226, 204), stone=(128, 112, 96), dogtan=(170, 122, 72),
              dogdark=(96, 66, 42))
NAMES = list(SWATCH)


def noise(shape, spread, seed):
    return np.random.default_rng(seed).normal(0, spread, shape)


def palette():
    image = np.zeros((256, 256, 3))
    for i, name in enumerate(NAMES):
        y, x = divmod(i, 4)
        image[y * 64:y * 64 + 64, x * 64:x * 64 + 64] = SWATCH[name]
    return Image.fromarray(np.clip(image + noise((256, 256, 1), 5, 4), 0, 255).astype(np.uint8))


# The skins of the snakes: one band of 32 pixels for each kind. u runs along the body, v around it, the back in the middle of the band.
BANDS = ('diamond', 'mojave', 'sidewinder', 'gopher', 'king', 'blacktail', 'rattle', 'shed')


def skins():
    rng = np.random.default_rng(11)
    image = Image.new('RGB', (256, 256))
    base = dict(diamond=(168, 134, 92), mojave=(132, 138, 98), sidewinder=(206, 172, 132), gopher=(212, 172, 84),
                king=(34, 30, 30), blacktail=(116, 112, 100), rattle=(196, 170, 120), shed=(214, 206, 180))
    for i, kind in enumerate(BANDS):
        band = Image.new('RGB', (256, 32), base[kind])
        d = ImageDraw.Draw(band)
        if kind in ('diamond', 'mojave'):
            dark, pale = ((76, 52, 34), (226, 210, 170)) if kind == 'diamond' else ((66, 76, 50), (206, 206, 160))
            for x in range(16, 272, 32):
                d.polygon(((x - 16, 16), (x, 2), (x + 16, 16), (x, 30)), fill=pale)
                d.polygon(((x - 11, 16), (x, 6), (x + 11, 16), (x, 26)), fill=dark)
        elif kind == 'sidewinder':
            for x in range(8, 256, 24):
                d.ellipse((x - 7, 10, x + 7, 22), fill=(150, 106, 72))
                d.ellipse((x + 6, 2, x + 12, 8), fill=(160, 122, 88))
                d.ellipse((x + 6, 24, x + 12, 30), fill=(160, 122, 88))
        elif kind == 'gopher':
            for x in range(10, 256, 22):
                d.rounded_rectangle((x - 7, 8, x + 6, 24), 5, fill=(92, 54, 30))
                d.ellipse((x + 5, 1, x + 12, 7), fill=(120, 80, 42))
                d.ellipse((x + 5, 25, x + 12, 31), fill=(120, 80, 42))
        elif kind == 'king':
            for x in range(14, 256, 32):
                d.rectangle((x, 0, x + 8, 31), fill=(232, 224, 200))
        elif kind == 'blacktail':
            for x in range(12, 256, 28):
                d.polygon(((x - 10, 16), (x - 4, 5), (x + 8, 9), (x + 11, 16), (x + 8, 23), (x - 4, 27)), fill=(52, 48, 40))
        elif kind == 'rattle':
            for x in range(0, 256, 16):
                d.rectangle((x, 0, x + 5, 31), fill=(128, 104, 70))
        else:
            for x in range(0, 256, 10):
                d.arc((x - 8, -8, x + 8, 40), 300, 60, fill=(178, 166, 138), width=1)
        a = np.array(band, float)
        yy, xx = np.mgrid[0:32, 0:256]
        scales = (((xx + (yy // 4 % 2) * 3) % 6 == 0) | (yy % 4 == 0)) * -16.0
        belly = np.clip((abs(yy - 16) - 11) / 5, 0, 1)[..., None]
        a = a + scales[..., None] + rng.normal(0, 7, (32, 256, 1))
        if kind not in ('king', 'rattle', 'shed'):
            a = a * (1 - belly * 0.5) + np.array((226, 214, 180)) * belly * 0.5
        image.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (0, i * 32))
    return image


def grain(colour, spread, seed, specks=()):
    a = np.array(colour, float) + noise((128, 128, 1), spread, seed)
    rng = np.random.default_rng(seed + 1)
    for tone, count in specks:
        ys, xs = rng.integers(0, 127, count), rng.integers(0, 127, count)
        for dy, dx in ((0, 0), (0, 1), (1, 0)):
            a[ys + dy, xs + dx] = tone
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


p.texture('ar_snake_paint', palette(), plain=True)
p.texture('ar_snake_skins', skins(), plain=True)
p.texture('ar_snake_sand', grain((204, 170, 122), 11, 21, (((150, 118, 84), 90), ((236, 214, 170), 70))), plain=True)
p.texture('ar_snake_fur', grain((170, 122, 74), 15, 31, (((110, 76, 48), 260), ((202, 160, 108), 260))), plain=True)


# ---- papers
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def hand(size):
    return font(size, 'segoepr')


def typed(size):
    return font(size, 'courbd')


def paper(size, colour=(236, 232, 218), seed=1):
    return Image.fromarray(np.clip(np.array(colour) + noise((size[1], size[0], 1), 4, seed), 0, 255).astype(np.uint8))


def write(image, lines, y, fonts, ink=(34, 30, 40), centre=True, x=14, gap=1.25):
    """Lines of text that stay inside the paper."""
    d = ImageDraw.Draw(image)
    for text, f in zip(lines, fonts):
        width = d.textlength(text, font=f)
        assert width <= image.width * 0.93, 'too wide: ' + text
        d.text(((image.width - width) / 2 if centre else x, y), text, font=f, fill=ink)
        y += int(f.size * gap)
    assert y <= image.height + 6, 'too high: ' + lines[0]
    return image


def case_card(name, kind, age, mood, note=None):
    image = paper((320, 208), (232, 222, 190))
    d = ImageDraw.Draw(image)
    d.rectangle((4, 4, 315, 203), outline=(96, 66, 40), width=4)
    write(image, (name,), 8, (font(48 if len(name) < 8 else 36, 'georgiab'),), (110, 40, 30))
    write(image, (kind,), 66, (font(25, 'georgiai'),), (50, 40, 30))
    d.line((24, 102, 296, 102), fill=(96, 66, 40), width=2)
    write(image, ('Age: %s' % age, 'Mood: %s' % mood) + ((note,) if note else ()), 112,
          (typed(24), typed(24), hand(19)), (30, 30, 40), centre=False, x=20, gap=1.2)
    return image


def empty_card():
    image = paper((448, 296), (232, 222, 190))
    d = ImageDraw.Draw(image)
    d.rectangle((4, 4, 443, 291), outline=(96, 66, 40), width=4)
    write(image, ('MABEL',), 8, (font(46, 'georgiab'),), (110, 40, 30))
    write(image, ('Western diamondback, 1968 - 1992', 'Milked 391 times. Never struck at me', 'unless I deserved it.',
                  'The lid stays up, so that nobody', 'taps on the glass to wake her.'), 70,
          (font(21, 'georgiai'), hand(20), hand(20), hand(20), hand(20)), (30, 36, 90), gap=1.38)
    return image


def saved_list():
    """The people for whom the antivenin came in time. The first name is the doctor's own."""
    image = paper((640, 800), (238, 234, 220))
    d = ImageDraw.Draw(image)
    d.rectangle((8, 8, 631, 791), outline=(60, 50, 40), width=4)
    write(image, ('CAME HOME',), 26, (font(56, 'georgiab'),), (60, 36, 26))
    write(image, ('Bitten, treated with antivenin from this house',), 98, (font(23, 'georgiai'),), (60, 50, 40))
    d.line((30, 138, 610, 138), fill=(110, 80, 50), width=3)
    rows = (('1958', 'E. Harte, 8 yrs', 'Fort Carson'), ('1959', 'J. Ortega', 'El Quebrados'), ('1961', 'Mrs. P. Lowe', 'Las Payasadas'),
            ('1964', 'T. Begay', 'Las Barrancas'), ('1967', 'R. Kowalski', 'Bone County'), ('1970', 'a boy, 5', 'Las Venturas'),
            ('1973', 'D. Whitlock', 'Tierra Robada'), ('1976', 'S. Ibarra', 'Bayside'), ('1979', 'H. & M. Pruett', 'Red County'),
            ('1983', 'Sgt. A. Boyd', 'Bone County'), ('1986', 'C. Nakamura', 'Angel Pine'), ('1989', 'L. Dufresne', 'Dillimore'),
            ('1991', 'a lineman', 'Las Brujas'), ('1992', 'K. Ruiz, 6 yrs', 'Blueberry'))
    y = 154
    for i, (year, who, where) in enumerate(rows):
        ink = (26, 32, 86) if i % 3 else (30, 30, 34)
        for x, text, f in ((34, year, typed(27)), (138, who, hand(25)), (404, where, hand(25))):
            assert x + d.textlength(text, font=f) < 620, text
            d.text((x, y - (0 if x == 34 else 7)), text, font=f, fill=ink)
        y += 43
        d.line((30, y - 5, 610, y - 5), fill=(188, 176, 150), width=1)
    write(image, ('and 311 more in the ledger',), 758, (hand(20),), (60, 50, 40))
    return image


def wall_board():
    image = paper((768, 256), (216, 200, 160))
    d = ImageDraw.Draw(image)
    d.rectangle((8, 8, 759, 247), outline=(84, 52, 30), width=10)
    write(image, ('HARTE SERPENTARIUM', 'Venom for antivenin. This is not a show.', 'Visitors 9 to 5. Walk softly.'), 30,
          (font(52, 'georgiab'), font(31, 'georgiai'), font(31)), (60, 36, 22), gap=1.55)
    return image


def road_sign(arrow):
    """arrow: +1 to the right, -1 to the left."""
    image = paper((512, 320), (222, 204, 150))
    d = ImageDraw.Draw(image)
    d.rectangle((6, 6, 505, 313), outline=(110, 44, 28), width=12)
    write(image, ('SNAKE FARM',), 30, (font(68, 'impact'),), (130, 40, 24))
    write(image, ('antivenin laboratory',), 126, (font(36, 'georgiai'),), (60, 40, 26))
    tip, tail = (410, 102) if arrow > 0 else (102, 410)
    d.line((tail, 236, tip - 40 * arrow, 236), fill=(130, 40, 24), width=34)
    d.polygon(((tip, 236), (tip - 70 * arrow, 192), (tip - 70 * arrow, 280)), fill=(130, 40, 24))
    return image


def note(size, lines, fsize, colour=(238, 232, 190), ink=(30, 36, 92)):
    image = paper(size, colour)
    ImageDraw.Draw(image).rectangle((size[0] // 2 - 28, 0, size[0] // 2 + 28, 10), fill=(190, 176, 124))
    return write(image, lines, 18, [hand(fsize)] * len(lines), ink, gap=1.28)


def printed(size, title, lines, tsize, lsize, colour=(236, 232, 218), ink=(40, 30, 30)):
    image = paper(size, colour)
    ImageDraw.Draw(image).rectangle((3, 3, size[0] - 4, size[1] - 4), outline=ink, width=3)
    write(image, (title,), 10, (font(tsize, 'georgiab'),), ink)
    if lines:
        write(image, lines, 16 + int(tsize * 1.3), [font(lsize)] * len(lines), ink, gap=1.3)
    return image


def ledger():
    image = paper((448, 288), (232, 228, 206))
    d = ImageDraw.Draw(image)
    d.line((224, 0, 224, 288), fill=(140, 120, 90), width=5)
    for x0, title, rows in ((0, 'YIELD  Dec.', ('Warden   410 mg', 'Iris     180 mg', 'Pearl     95 mg', 'Clyde    260 mg', 'Dusty     40 mg')),
                            (224, 'SENT', ('All Saints  12', 'San Fierro   8', 'Venturas    10', 'Fort Carson  4', 'Red County   4'))):
        d.text((x0 + 14, 10), title, font=font(23), fill=(120, 40, 34))
        for i, text in enumerate(rows):
            y = 56 + 44 * i
            d.line((x0 + 10, y + 34, x0 + 214, y + 34), fill=(160, 170, 196), width=2)
            assert d.textlength(text, font=typed(20)) < 204, text
            d.text((x0 + 14, y + 8), text, font=typed(20), fill=(28, 34, 96))
    return image


def old_photo():
    saved = os.path.join(OUT, 'photo_1958.png')
    if not os.path.exists(saved):
        os.makedirs(OUT, exist_ok=True)
        eye, at = p.world(((-13.0, 9.0, 1.2), (0.0, 0.5, -0.4)))
        pictures.photo(tuple(eye), tuple(at), (320, 216), radius=220, fov=55, lod=True, old=True).save(saved)
    image = paper((352, 288), (232, 224, 200))
    image.paste(Image.open(saved).convert('RGB'), (16, 16))
    return write(image, ('Dad\'s place, summer of 1958',), 240, (hand(19),), (60, 40, 30))


PAPERS = {
    'warden': case_card('THE WARDEN', 'Western diamondback', '19', 'patient'),
    'pearl': case_card('PEARL', 'Speckled rattlesnake', '6', 'curious'),
    'dusty': case_card('DUSTY', 'Sidewinder', '4', 'shy'),
    'iris': case_card('IRIS', 'Mojave rattlesnake', '11', 'short-tempered', 'Do not lean in.'),
    'clyde': case_card('CLYDE', 'Blacktail rattlesnake', '9', 'sleepy'),
    'june': case_card('JUNE', 'Common kingsnake', '5', 'hungry', 'Mother of the eggs.'),
    'oscar': case_card('OSCAR', 'Gopher snake. Harmless.', '7', 'very fierce', 'No rattle. He tries.'),
    'mabel': empty_card(),
    'saved': saved_list(),
    'photo': old_photo(),
    'board': wall_board(),
    'road_r': road_sign(1).resize((448, 280), Image.LANCZOS),
    'road_l': road_sign(-1).resize((448, 280), Image.LANCZOS),
    'donate': printed((320, 176), 'THANK YOU', ('Antivenin goes to the', 'hospitals at cost.', 'Mice and heat do not.'), 36, 24),
    'boots': note((384, 128), ('Boots to borrow.', 'Wear them out back.'), 30),
    'hatch': note((288, 176), ('Kingsnake eggs, 29°C', 'Rattlers need no box:', 'their young come', 'out alive.'), 24, (236, 236, 226)),
    'ledger': ledger(),
    'crate': printed((320, 192), 'ANTIVENIN', ('KEEP COLD  -  GLASS', 'All Saints General', 'Los Santos'), 40, 25, (200, 164, 110)),
    'bite': printed((288, 352), 'IF BITTEN', ('Sit down. Stay still.', 'Take off your ring', 'and your watch.', 'No cutting.', 'No sucking.',
                                             'No ice.', 'Telephone, then drive', 'to a hospital.'), 40, 24),
    'shed1': note((160, 56), ('11 in',), 28), 'shed2': note((160, 56), ('2 ft 1 in',), 28), 'shed3': note((160, 56), ('3 ft 8 in',), 28),
    'shed4': note((160, 56), ('5 ft 3 in',), 28),
    'sheds': printed((448, 56), 'SHED SKINS, BY LENGTH', (), 30, 20),
    'door': printed((288, 208), 'PLEASE COME IN', ('Shut the door.', 'The snakes like it warm.'), 27, 21, (216, 200, 160)),
    'feed': note((256, 176), ('Mon: mice', 'Fri: water, all', 'Never both gloves', 'off.'), 25),
    'how': printed((448, 320), 'HOW IT IS MADE', ('1. We take the venom.', '2. We dry it.', '3. A horse gets very little of it.',
                                                  '4. The horse makes the cure.', '5. We drive it to the hospital.'), 34, 25),
    'mice': note((160, 56), ('MICE',), 30),
    'boxdog': note((160, 56), ('BUSTER',), 30),
    'rattles': printed((448, 112), 'ONE RING FOR EACH SKIN', ('not one for each year',), 28, 24),
}


def atlas(images, side=1024):
    sheets, rects, shelves = [], {}, []  # a shelf: [sheet, top, height, width used]
    for name, image in sorted(images.items(), key=lambda q: -q[1].height):
        shelf = next((q for q in shelves if q[3] + image.width <= side and image.height <= q[2]), None)
        if not shelf:
            last = shelves[-1] if shelves else None
            top = last[1] + last[2] + 4 if last else 0
            if not sheets or top + image.height > side:
                sheets.append(Image.new('RGB', (side, side), (128, 128, 128)))
                top = 0
            shelf = [len(sheets) - 1, top, image.height, 0]
            shelves.append(shelf)
        i, y, x = shelf[0], shelf[1], shelf[3]
        sheets[i].paste(image, (x, y))
        rects[name] = ('ar_snake_paper%d' % i, (x + 0.5) / side, (y + 0.5) / side, (x + image.width - 0.5) / side,
                       (y + image.height - 0.5) / side)
        shelf[3] += image.width + 4
    assert len(sheets) <= 4
    return sheets, rects


SHEETS, RECTS = atlas(PAPERS)
for i, sheet in enumerate(SHEETS):
    p.texture('ar_snake_paper%d' % i, sheet)


# ---- our own shapes
def turn(degrees):
    a = math.radians(degrees)
    return np.array(((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1)))


def light(n, shade, lit=False):
    k = shade * (1.0 if n[2] > 0.5 else 0.68 if n[2] < -0.5 else 0.93 if abs(n[1]) > 0.5 else 0.83)
    return (min(255, 186 * k), min(255, (186 if lit else 128) * k))


class Mesh(flat.Model):
    lit = False     # inside a case: as bright at night as by day, because the lamp of the case is on

    def quad(self, corners, normal, texture, uv, shade=1.0):
        self.face(corners, normal, texture, uv, light(np.asarray(normal, float) / np.linalg.norm(normal), shade, self.lit))

    def mapped(self, corners, normal, texture, uvs, shade=1.0):
        table = {tuple(np.round(q, 4)): uv for q, uv in zip(corners, uvs)}
        self.quad(corners, normal, texture, lambda q: np.array([table[tuple(np.round(v, 4))] for v in q]), shade)

    def paint(self, corners, normal, colour, shade=1.0):
        c = np.asarray(corners, float)
        axis = int(np.argmax(np.abs(normal)))
        a, b = [i for i in range(3) if i != axis]
        low, size = c.min(0), np.ptp(c, axis=0) + 1e-6
        y, x = divmod(NAMES.index(colour), 4)
        uv = lambda pts: np.stack([(x + 0.12 + 0.76 * (pts[:, a] - low[a]) / size[a]) / 4,
                                   (y + 0.12 + 0.76 * (pts[:, b] - low[b]) / size[b]) / 4], 1)
        self.quad(c, normal, 'ar_snake_paint', uv, shade)

    def block(self, low, high, colour, skip='', shade=1.0, solid=False, texture=None, rate=1.0):
        low, high = np.asarray(low, float), np.asarray(high, float)
        for i, letter in enumerate('xXyYzZ'):
            if letter in skip:
                continue
            axis, side = divmod(i, 2)
            a, b = [k for k in range(3) if k != axis]
            c = np.tile(low, (4, 1))
            c[:, axis] = (low, high)[side][axis]
            c[:, a] = [low[a], high[a], high[a], low[a]]
            c[:, b] = [low[b], low[b], high[b], high[b]]
            n = np.zeros(3)
            n[axis] = 2 * side - 1
            if texture:
                self.quad(c, n, texture, lambda q, a=a, b=b: np.stack([q[:, a] * rate, -q[:, b] * rate], 1), shade)
            else:
                self.paint(c, n, colour, shade)
        if solid:
            self.stop(low, high)

    def stop(self, low, high):
        self.solid.boxes.append((*map(float, low), *map(float, high), 0, 0, 187, 0))

    def loft(self, path, radii, colour=None, sides=5, texture=None, band=0, rate=1.0, flatten=1.0, shade=1.1, ends=True):
        """A round body along a path. band: the band of the skins texture, u along the body and v around it. flatten: its height as a
        part of its width."""
        path = np.asarray(path, float)
        along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
        rings, side = [], None
        for i, (q, r) in enumerate(zip(path, radii)):
            t = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
            t = t / np.linalg.norm(t)
            s = np.cross(t, UP)
            if np.linalg.norm(s) < 0.2:
                s = side if side is not None else np.cross(t, EAST)
            s = s / np.linalg.norm(s)
            side = s
            u = np.cross(s, t)
            # The back is at the top, in the middle of the band.
            angles = [-math.pi / 2 + 2 * math.pi * k / sides for k in range(sides + 1)]
            rings.append([q + s * math.cos(a) * r + u * math.sin(a) * r * flatten for a in angles])
        for i in range(len(path) - 1):
            for k in range(sides):
                c = [rings[i][k], rings[i][k + 1], rings[i + 1][k + 1], rings[i + 1][k]]
                out = np.mean(c, axis=0) - (path[i] + path[i + 1]) / 2
                out = out / (np.linalg.norm(out) + 1e-9)
                if texture:
                    # v = 0.5 of the band is at the top of the body, so half a turn from the first point, which is below.
                    v0, v1 = [(band * 32 + 1 + 30 * j / sides) / 256 if texture == 'ar_snake_skins' else j / sides for j in (k, k + 1)]
                    u0, u1 = along[i] * rate, along[i + 1] * rate
                    self.mapped(c, out, texture, [(u0, v0), (u0, v1), (u1, v1), (u1, v0)], shade)
                else:
                    self.paint(c, out, colour, shade)
        if ends:
            for i, way in ((0, path[0] - path[1]), (len(path) - 1, path[-1] - path[-2])):
                ring = rings[i][:-1]
                if radii[i] < 0.008:
                    continue
                if texture:
                    v = (band * 32 + 16) / 256 if texture == 'ar_snake_skins' else 0.5
                    self.mapped(ring, way, texture, [(0.02 + 0.01 * k, v) for k in range(len(ring))], shade)
                else:
                    self.paint(ring, way / np.linalg.norm(way), colour, shade)

    def rod(self, start, end, radius, colour=None, sides=6, end_radius=None, shade=1.15, **options):
        self.loft([start, end], [radius, radius if end_radius is None else end_radius], colour, sides, shade=shade, **options)

    def panel(self, centre, normal, width, height, name, shade=1.3, roll=0.0):
        """A paper of the atlas on a wall, or lying flat (normal up: `roll` turns it)."""
        n = np.asarray(normal, float)
        n = n / np.linalg.norm(n)
        if abs(n[2]) < 0.5:
            right = np.cross((0, 0, 1), n)
            right = right / np.linalg.norm(right)
            up = np.cross(n, right)
            a = math.radians(roll)
            right, up = right * math.cos(a) + up * math.sin(a), up * math.cos(a) - right * math.sin(a)
        else:
            up = np.array((0.0, 1.0, 0.0)) @ turn(roll)
            right = np.cross(up, n)
        c = np.asarray(centre, float)
        corners = [c + right * width / 2 * i + up * height / 2 * j for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        texture, u0, v0, u1, v1 = RECTS[name]
        self.mapped(corners, n, texture, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], shade)


# ---- walls, floors and ceiling
shell = flat.Model(p)
DOOR = F + 2.07


def wall(axis, at, span, facing, style, holes=()):
    ceiling = PC if style == 'porch' else C

    def look(base, top, texture, uv=None, v=None, shade=(172, 122)):
        shell.wall(axis, at, span, top, facing, texture, holes, uv, v, base, True, shade)
    if style == 'hall':
        look(F, F + 0.92, 'mp_diner_woodwall', 0.9, (F, F + 0.92))
        look(F + 0.92, C, 'wall6', 0.45, shade=(160, 116))
    elif style == 'lab':
        look(F, F + 1.20, 'hs2_wall6', 1.1, (F, F + 1.20), (160, 118))
        look(F + 1.20, C, 'wall6', 0.5, shade=(168, 122))
    else:
        look(F, ceiling, 'mp_diner_woodwall', 0.75, (F, ceiling), (176, 122))


def hole(name):
    w = next(w for w in WINDOWS if w[0] == name)
    return (*w[4], *w[5])


# name, the axis through the wall, the outer face, the inner face, (from, to) along the wall, (sill, top) in the building, as painted
WINDOWS = (('hall back', 1, -4.06, BACK, (-2.16, -1.14), (-0.91, 0.55)), ('lab back', 1, -4.06, BACK, (2.52, 3.75), (-0.85, 0.41)),
           ('hall end', 0, -5.50, LEFT, (-3.33, -1.97), (-0.91, 0.48)), ('lab end', 0, 5.50, RIGHT, (-1.62, -0.27), (-0.91, 0.48)),
           ('lab front', 1, 1.49, FRONT, (3.06, 4.42), (-0.91, 0.48)))
ARCH_HOLE = (*ARCH, F - 1, F + 2.22)
LAB_HOLE = (*LAB_DOOR, F - 1, F + 2.14)
FRONT_HOLE = (FRONT_DOOR, FRONT_DOOR + 0.89, F - 1, DOOR)

# the hall
wall(0, LEFT, (BACK, FRONT), 1, 'hall', [hole('hall end')])
wall(1, BACK, (LEFT, LAB_WALL), 1, 'hall', [hole('hall back')])
wall(1, FRONT, (LEFT, PORCH_W), -1, 'hall')
wall(1, FRONT, (PORCH_W, LAB_WALL), -1, 'hall', [ARCH_HOLE])
wall(0, LAB_WALL, (BACK, FRONT), -1, 'hall', [LAB_HOLE])
# the laboratory
wall(0, LAB_WALL + T, (BACK, FRONT), 1, 'lab', [LAB_HOLE])
wall(1, BACK, (LAB_WALL + T, RIGHT), 1, 'lab', [hole('lab back')])
wall(0, RIGHT, (BACK, FRONT), -1, 'lab', [hole('lab end')])
wall(1, FRONT, (LAB_WALL + T, RIGHT), -1, 'lab', [hole('lab front')])
# the porch
wall(1, FRONT + T, (PORCH_W, PORCH_E), 1, 'porch', [ARCH_HOLE])
wall(0, PORCH_W, (FRONT + T, PORCH_N), 1, 'porch', [FRONT_HOLE])
wall(1, PORCH_N, (PORCH_W, PORCH_E), -1, 'porch')
wall(0, PORCH_E, (FRONT + T, PORCH_N), -1, 'porch')

FLOORS = (((LEFT, BACK, LAB_WALL, FRONT), 'ws_terratiles', 0.7), ((LAB_WALL + T, BACK, RIGHT, FRONT), 'ws_terratiles', 0.7),
          ((PORCH_W, FRONT + T, PORCH_E, PORCH_N), 'btdeck256', 0.55))
for (x0, y0, x1, y1), texture, rate in FLOORS:
    for x in np.arange(x0, x1 - 1e-6, 1.6):
        for y in np.arange(y0, y1 - 1e-6, 1.6):
            a, b = (x, y), (min(x + 1.6, x1), min(y + 1.6, y1))
            shell.rect(2, F, a, b, 1, texture, rate, (160, 112), True)
            top = PC if texture == 'btdeck256' else C
            shell.rect(2, top, a, b, -1, 'whiteceil_int', 0.45, (128, 96))
shell.reveal(1, (*ARCH, F, F + 2.22), FRONT, FRONT + T, 'ah_rywood', floor='ws_terratiles')
shell.reveal(0, (*LAB_DOOR, F, F + 2.14), LAB_WALL, LAB_WALL + T, 'ah_rywood', floor='ws_terratiles')

trim = Mesh(p)
for axis, at, (s, e), top in ((1, FRONT, ARCH, F + 2.22), (0, LAB_WALL, LAB_DOOR, F + 2.14)):
    for face, d in ((at, -0.016), (at + T, 0.016)):
        for s0, s1, z0, z1 in ((s - 0.08, s, F, top + 0.08), (e, e + 0.08, F, top + 0.08), (s, e, top, top + 0.08)):
            low, high = [0, 0, z0], [0, 0, z1]
            low[axis], high[axis] = sorted((face, face + d))
            low[1 - axis], high[1 - axis] = s0, s1
            trim.block(low, high, None, texture='ah_rywood')
# Wood closes what the recess of the old door leaves open around the new one.
for y0, y1, z0, z1 in ((2.19, FRONT_DOOR, F, DOOR + 0.03), (FRONT_DOOR + 0.89, 3.38, F, DOOR + 0.03), (2.19, 3.38, DOOR, DOOR + 0.06),
                       (2.19, 3.38, F - 0.40, F - 0.004)):                                 # the last one is the step
    trim.block((-2.22, y0, z0), (PORCH_W + 0.012, y1, z1), None, texture='ah_rywood', solid=True)
shell.rect(2, F, (-2.22, FRONT_DOOR), (PORCH_W, FRONT_DOOR + 0.89), 1, 'ah_rywood', 1.0, (168, 118), True)

# ---- windows
for name, axis, outer, inner, (s, e), (sill, top) in WINDOWS:
    facing = {(1, True): 90, (1, False): 270, (0, True): 0, (0, False): 180}[axis, outer < inner]
    at = ((s + e) / 2, inner, F) if axis == 1 else (inner, (s + e) / 2, F)
    sets.window(p, at, facing, width=e - s, sill=sill - F, height=top - sill, wall=abs(outer - inner),
                drapes='blind' if name in ('hall end', 'hall back') else None, frame=(122, 96, 66), seed=7)

# ---- the snakes
things = Mesh(p)
inside = Mesh(p)        # what is in the cases and in the box of the eggs
inside.lit = True
glass = Mesh(p)


def head(mesh, at, way, band, size=1.0):
    """The flat triangular head of a rattlesnake, with its two eyes."""
    at, way = np.asarray(at, float), np.asarray(way, float) / np.linalg.norm(way)
    side = np.cross(way, UP)
    side /= np.linalg.norm(side)
    points = [at - way * 0.008 * size, at + way * 0.022 * size, at + way * 0.05 * size, at + way * 0.072 * size]
    mesh.loft(points, [0.019 * size, 0.034 * size, 0.022 * size, 0.008 * size], texture='ar_snake_skins', band=band, rate=2.0,
              sides=6, flatten=0.55, shade=1.2)
    up = np.cross(side, way)

    def skin(i, degrees):
        """A corner of the head: of the ring i, `degrees` from the side toward the top."""
        a = math.radians(degrees)
        return points[i] + (side * math.cos(a) + up * math.sin(a) * 0.55) * (0.034, 0.022)[i - 1] * size

    for low, high in ((30, 90), (150, 90)):       # an eye lies flat on each upper flank of the head
        def on(along, across):
            return (skin(1, low) * (1 - across) + skin(1, high) * across) * (1 - along) + (
                skin(2, low) * (1 - across) + skin(2, high) * across) * along

        corners = [on(0.12, 0.08), on(0.12, 0.48), on(0.52, 0.48), on(0.52, 0.08)]
        out = np.cross(corners[1] - corners[0], corners[2] - corners[0])
        out = out / np.linalg.norm(out) * (1 if np.dot(out, up) > 0 else -1)
        mesh.paint([c + out * 0.0012 for c in corners], out, 'dark', 0.8)


def snake(mesh, form, x, y, z, kind, size=1.0, angle=0.0, rattle=True):
    """A snake that lies on the floor at height z, its head turned to `angle` degrees from +y."""
    before = {texture: len(faces) for texture, faces in mesh.faces.items()}
    size = size * 1.3
    band, r = BANDS.index(kind), 0.029 * size
    rot = turn(angle)
    place = lambda q: np.array((x, y, z)) + np.asarray(q, float) @ rot
    if form in ('coil', 'heap'):
        turns, n = (1.9, 13) if form == 'coil' else (2.2, 14)
        path = []
        for i in range(n):
            t = i / (n - 1)
            a = math.radians(90) - 2 * math.pi * turns * (1 - t)        # it ends at the head, at +y
            rr = (0.055 + 0.085 * t) * size if form == 'coil' else (0.10 - 0.035 * t) * size
            up = r * 0.85 + (0.0 if form == 'coil' else 2.0 * r * t ** 1.3)
            path.append((rr * math.cos(a), rr * math.sin(a), up))
        last = np.array(path[-1])
        neck = [last + (-0.055 * size, 0.01 * size, 0.035 * size), last + (-0.085 * size, 0.04 * size, 0.07 * size)]
        if form == 'heap':
            neck = [last + (-0.06 * size, 0.0, 0.004), last + (-0.10 * size, 0.035 * size, -0.004)]
        path = [place(q) for q in path + neck]
        radii = [r * min(1.0, 0.25 + i * 0.2) for i in range(len(path) - 2)] + [r * 0.8, r * 0.65]
        mesh.loft(path, radii, texture='ar_snake_skins', band=band, rate=2.4 / size, sides=5)
        head(mesh, path[-1], path[-1] - path[-2] - (0, 0, (path[-1] - path[-2])[2]), band, size)
    else:                                                              # 'run': stretched out in an S
        path = []
        for i in range(10):
            t = i / 9
            path.append((0.085 * size * math.sin(t * 2.3 * math.pi), (-0.27 + 0.52 * t) * size, r * 0.85 + (0.035 * size if i > 7 else 0)))
        path = [place(q) for q in path]
        radii = [r * min(1.0, 0.25 + i * 0.3) for i in range(8)] + [r * 0.8, r * 0.65]
        mesh.loft(path, radii, texture='ar_snake_skins', band=band, rate=2.4 / size, sides=5)
        head(mesh, path[-1], (path[-1] - path[-2]) * (1, 1, 0), band, size)
    if rattle:
        way = path[0] - path[1]
        way = way / np.linalg.norm(way)
        base = path[0] + (0, 0, 0.004)
        mesh.loft([base, base + way * 0.016 * size + (0, 0, 0.012), base + way * 0.03 * size + (0, 0, 0.03),
                   base + way * 0.036 * size + (0, 0, 0.05)], [0.009 * size, 0.011 * size, 0.008 * size, 0.004],
                  texture='ar_snake_skins', band=BANDS.index('rattle'), rate=6.0, sides=4)
    SNAKES.append((kind, np.vstack([face[0] for texture, faces in mesh.faces.items() for face in faces[before.get(texture, 0):]])))


SNAKES = []     # (kind, all its points)


def stone(mesh, x, y, z, rx, ry, rz, seed, colour='stone'):
    rng = np.random.default_rng(seed)
    n = 6
    base = [np.array((x + rx * math.cos(a), y + ry * math.sin(a), z)) for a in np.arange(n) * 2 * math.pi / n]
    top = [np.array((x, y, z)) + (b - (x, y, z)) * rng.uniform(0.45, 0.75) + (0, 0, rz * rng.uniform(0.7, 1.0)) for b in base]
    for i in range(n):
        j = (i + 1) % n
        c = [base[i], base[j], top[j], top[i]]
        out = np.mean(c, axis=0) - (x, y, z - rz)
        mesh.paint(c[:3], out, colour, 1.0 + 0.04 * i)
        mesh.paint([c[0], c[2], c[3]], out, colour, 1.0 + 0.04 * i)
    mesh.paint(top, UP, colour, 1.2)


def branch(mesh, a, b, seed):
    """A dry branch from a to b, with one twig."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    rng = np.random.default_rng(seed)
    mid = (a + b) / 2 + rng.uniform(-0.04, 0.04, 3)
    mesh.loft([a, mid, b], [0.028, 0.021, 0.012], 'brown', 5)
    mesh.loft([mid, mid + (rng.uniform(-0.1, 0.1), rng.uniform(-0.06, 0.06), 0.11)], [0.012, 0.005], 'brown', 4)


def dish(mesh, x, y, z, water=True):
    mesh.rod((x, y, z), (x, y, z + 0.028), 0.055, 'brown', 8, end_radius=0.065)
    mesh.rod((x, y, z + 0.029), (x, y, z + 0.030), 0.048, 'blue' if water else 'stone', 8)


BED = 0.86      # the top of the sand over the floor
DEPTH = 0.60


def case(x0, x1, front, name, seed, open_case=False, contents=None):
    """A lit case on a wooden stand, its back on a wall of the hall. front: +1 when it looks to +y, -1 when to -y."""
    wall_y = BACK if front > 0 else FRONT
    Y = lambda d: wall_y + front * d              # d: metres from the wall
    box = lambda m, x_low, x_high, d0, d1, z0, z1, colour=None, **o: m.block(
        (x_low, min(Y(d0), Y(d1)), F + z0), (x_high, max(Y(d0), Y(d1)), F + z1), colour, **o)
    wood = dict(texture='mp_diner_woodwall', rate=1.1)
    back_skip, face = ('y', 'Y') if front > 0 else ('Y', 'y')
    # the stand, with the lines of two doors and their knobs
    box(things, x0, x1, 0.0, DEPTH, 0.08, BED - 0.06, skip=back_skip + 'z', shade=0.8, **wood)
    box(things, x0 + 0.04, x1 - 0.04, 0.0, DEPTH - 0.06, 0.0, 0.08, 'dark', skip='zZ' + back_skip)
    middle = (x0 + x1) / 2
    box(things, middle - 0.006, middle + 0.006, DEPTH, DEPTH + 0.006, 0.13, 0.55, 'dark', skip=back_skip)
    for dx in (-0.07, 0.07):
        things.rod((middle + dx, Y(DEPTH), F + 0.46), (middle + dx, Y(DEPTH + 0.028), F + 0.46), 0.014, 'steel', 6)
    # the floor of the case and its sand
    box(things, x0, x1, 0.0, DEPTH, BED - 0.06, BED - 0.015, skip=back_skip, shade=1.1, **wood)
    box(inside, x0 + 0.03, x1 - 0.03, 0.02, DEPTH - 0.035, BED - 0.015, BED, None, skip='xXyYz', texture='ar_snake_sand', rate=2.0, shade=1.12)
    box(things, x0, x1, DEPTH - 0.035, DEPTH, BED - 0.015, BED + 0.012, skip='z', **wood)
    # back and sides
    inside.quad([(x0 + 0.03, Y(0.015), F + BED), (x1 - 0.03, Y(0.015), F + BED), (x1 - 0.03, Y(0.015), F + 1.42),
                 (x0 + 0.03, Y(0.015), F + 1.42)], (0, front, 0), 'fakestone1_la',
                lambda q: np.stack([q[:, 0] * 1.4, -q[:, 2] * 1.4], 1), 0.92)
    for x_low, x_high in ((x0, x0 + 0.03), (x1 - 0.03, x1)):
        box(things, x_low, x_high, 0.0, DEPTH, BED - 0.015, 1.42, skip=back_skip + 'z', **wood)
    for x, way in ((x0 + 0.031, 1), (x1 - 0.031, -1)):
        inside.quad([(x, Y(0.015), F + BED), (x, Y(DEPTH - 0.035), F + BED), (x, Y(DEPTH - 0.035), F + 1.42), (x, Y(0.015), F + 1.42)],
                    (way, 0, 0), 'ah_rywood', lambda q: np.stack([q[:, 1] * 1.3, -q[:, 2] * 1.3], 1), 0.9)
    if open_case:
        # the lid stands up against the wall on its stick
        foot, tip = np.array((x0, Y(0.03), F + 1.42)), np.array((x0, Y(0.22), F + 1.96))
        across = np.array((x1 - x0, 0.0, 0.0))
        for u in (0.02, 0.98):
            things.rod(foot + across * u, tip + across * u, 0.022, 'brown', 4)
        for k in (0.0, 1.0):
            things.rod(foot + (tip - foot) * k, foot + (tip - foot) * k + across, 0.022, 'brown', 4)
        for i in range(1, 9):
            things.rod(foot + across * i / 9, tip + across * i / 9, 0.003, 'steel', 3, ends=False)
        for k in (0.25, 0.5, 0.75):
            things.rod(foot + (tip - foot) * k, foot + (tip - foot) * k + across, 0.003, 'steel', 3, ends=False)
        things.rod((x1 - 0.08, Y(0.30), F + BED), (x1 - 0.08, Y(0.15), F + 1.78), 0.012, 'brown', 5)
    else:
        box(things, x0, x1, 0.0, DEPTH, 1.42, 1.54, skip=back_skip, **wood)
        box(inside, x0 + 0.12, x1 - 0.12, DEPTH - 0.20, DEPTH - 0.08, 1.395, 1.42, 'glow', skip='Z', shade=1.9)
        for x_low in (x0 + 0.03, x1 - 0.045):
            box(things, x_low, x_low + 0.015, DEPTH - 0.03, DEPTH - 0.008, BED + 0.04, 1.42, 'dark', skip='zZ')
        pane = [(x0 + 0.03, Y(DEPTH - 0.018), F + BED + 0.04), (x1 - 0.03, Y(DEPTH - 0.018), F + BED + 0.04),
                (x1 - 0.03, Y(DEPTH - 0.018), F + 1.42), (x0 + 0.03, Y(DEPTH - 0.018), F + 1.42)]
        glass.quad(pane, (0, front, 0), 'a51_glass', lambda q: np.stack([q[:, 0], -q[:, 2]], 1), 1.4)
    things.stop((x0, min(wall_y, Y(DEPTH)), F), (x1, max(wall_y, Y(DEPTH)), F + 1.54))
    # the card, on the front of the stand
    wide, high = (0.42, 0.28) if name == 'mabel' else (0.37, 0.24)
    box(things, middle - wide / 2 - 0.012, middle + wide / 2 + 0.012, DEPTH + 0.006, DEPTH + 0.012, 0.66 - high / 2 - 0.012,
        0.66 + high / 2 + 0.012, 'dark', skip=back_skip)
    things.panel((middle, Y(DEPTH + 0.0135), F + 0.66), (0, front, 0), wide, high, name, shade=1.4)
    if contents:
        first = len(SNAKES)
        contents(x0 + 0.03, x1 - 0.03, Y, F + BED)
        for kind, points in SNAKES[first:]:
            # the room that is free around it: from the sides, from the wall and the pane, from the sand and the lamp
            depth = (points[:, 1] - wall_y) * front
            air = (points[:, 0].min() - (x0 + 0.03), x1 - 0.03 - points[:, 0].max(), depth.min() - 0.015, DEPTH - 0.018 - depth.max(),
                   F + 1.39 - points[:, 2].max())
            print('%s in %s: air %s cm' % (kind, name, ' '.join('%.0f' % (100 * a) for a in air)))
            assert min(air) >= 0.025 and points[:, 2].min() >= F + BED - 0.012, (name, air)


# the back row, seen first from the porch
def c_warden(x0, x1, Y, z):
    cx = (x0 + x1) / 2
    stone(inside, x0 + 0.24, Y(0.18), z, 0.19, 0.13, 0.16, 1)
    stone(inside, x0 + 0.46, Y(0.13), z, 0.12, 0.09, 0.09, 2)
    branch(inside, (cx + 0.1, Y(0.10), z + 0.02), (x1 - 0.05, Y(0.32), z + 0.30), 3)
    snake(inside, 'coil', cx + 0.02, Y(0.29), z, 'diamond', 1.3, angle=80)
    dish(inside, x1 - 0.2, Y(0.42), z)


def c_pearl(x0, x1, Y, z):
    branch(inside, (x0 + 0.08, Y(0.12), z), (x1 - 0.14, Y(0.16), z + 0.32), 5)
    snake(inside, 'heap', x0 + 0.42, Y(0.32), z, 'sidewinder', 1.05, angle=25)
    stone(inside, x1 - 0.18, Y(0.16), z, 0.12, 0.10, 0.11, 6)


def c_dusty(x0, x1, Y, z):
    snake(inside, 'run', (x0 + x1) / 2 - 0.04, Y(0.31), z, 'sidewinder', 1.0, angle=-78)
    stone(inside, x0 + 0.16, Y(0.14), z, 0.11, 0.09, 0.08, 8)
    branch(inside, (x1 - 0.34, Y(0.12), z), (x1 - 0.06, Y(0.12), z + 0.24), 9)
    for i in range(7):        # the track that a sidewinder leaves
        inside.block((x0 + 0.12 + i * 0.07, Y(0.48) - 0.006, z), (x0 + 0.17 + i * 0.07, Y(0.48) + 0.006, z + 0.002), 'stone', skip='z', shade=1.3)


def c_iris(x0, x1, Y, z):
    stone(inside, x1 - 0.22, Y(0.17), z, 0.18, 0.12, 0.13, 11)
    snake(inside, 'coil', x0 + 0.45, Y(0.31), z, 'mojave', 1.15, angle=80)
    branch(inside, (x0 + 0.06, Y(0.10), z + 0.01), (x0 + 0.5, Y(0.08), z + 0.28), 12)
    dish(inside, x1 - 0.14, Y(0.44), z)


case(-4.90, -3.10, 1, 'warden', 1, contents=c_warden)
case(-1.06, 0.08, 1, 'pearl', 2, contents=c_pearl)
case(0.11, 1.22, 1, 'dusty', 3, contents=c_dusty)
case(1.25, 2.37, 1, 'iris', 4, contents=c_iris)


# the front row, on the other side of the hall
def c_clyde(x0, x1, Y, z):
    branch(inside, (x0 + 0.05, Y(0.14), z + 0.02), (x1 - 0.10, Y(0.14), z + 0.26), 14)
    snake(inside, 'heap', (x0 + x1) / 2, Y(0.28), z, 'blacktail', 1.15, angle=100)
    stone(inside, x0 + 0.15, Y(0.36), z, 0.10, 0.09, 0.07, 15)
    dish(inside, x1 - 0.14, Y(0.42), z)


def c_oscar(x0, x1, Y, z):
    branch(inside, (x0 + 0.08, Y(0.30), z), (x1 - 0.08, Y(0.12), z + 0.34), 17)
    snake(inside, 'run', (x0 + x1) / 2 + 0.035, Y(0.31), z, 'gopher', 1.25, angle=95, rattle=False)
    stone(inside, x1 - 0.16, Y(0.14), z, 0.12, 0.09, 0.10, 18)


def c_june(x0, x1, Y, z):
    # half a hollow log to hide in, and the king snake before it
    for k in range(5):
        a0, a1 = math.pi * k / 5, math.pi * (k + 1) / 5
        xc, d = x0 + 0.26, 0.16
        c = [(xc + 0.13 * math.cos(a0), Y(0.04), z + 0.11 * math.sin(a0)), (xc + 0.13 * math.cos(a1), Y(0.04), z + 0.11 * math.sin(a1)),
             (xc + 0.13 * math.cos(a1), Y(0.04 + d), z + 0.11 * math.sin(a1)), (xc + 0.13 * math.cos(a0), Y(0.04 + d), z + 0.11 * math.sin(a0))]
        out = np.array((math.cos((a0 + a1) / 2), 0, math.sin((a0 + a1) / 2)))
        for n, s in ((out, 1.1), (-out, 0.55)):
            inside.mapped(c, n, 'oakbark64', [(k * 0.4, 0), ((k + 1) * 0.4, 0), ((k + 1) * 0.4, 0.8), (k * 0.4, 0.8)], s)
    snake(inside, 'coil', x1 - 0.34, Y(0.32), z, 'king', 1.0, angle=30, rattle=False)
    dish(inside, x1 - 0.10, Y(0.45), z)


def c_mabel(x0, x1, Y, z):
    branch(inside, (x0 + 0.10, Y(0.18), z + 0.02), (x1 - 0.16, Y(0.14), z + 0.22), 20)
    stone(inside, x0 + 0.22, Y(0.36), z, 0.13, 0.11, 0.08, 21)
    dish(inside, x1 - 0.18, Y(0.40), z, water=False)


case(-5.30, -4.18, -1, 'clyde', 5, contents=c_clyde)
case(-4.15, -3.03, -1, 'oscar', 6, contents=c_oscar)
case(-3.00, -1.88, -1, 'mabel', 7, open_case=True, contents=c_mabel)
case(-1.85, -0.85, -1, 'june', 8, contents=c_june)

# ---- the milking table, in the middle of the hall
TX, TY, TOP = -1.45, -1.55, F + 0.90
things.block((TX - 0.72, TY - 0.36, TOP - 0.04), (TX + 0.72, TY + 0.36, TOP), 'steel', shade=1.15)
things.block((TX - 0.66, TY - 0.02, F + 0.19), (TX + 0.66, TY + 0.30, F + 0.22), None, texture='ah_rywood')
for dx in (-0.66, 0.66):
    for dy in (-0.30, 0.30):
        things.block((TX + dx - 0.025, TY + dy - 0.025, F), (TX + dx + 0.025, TY + dy + 0.025, TOP - 0.04), 'dark', skip='zZ')
things.stop((TX - 0.72, TY - 0.36, F), (TX + 0.72, TY + 0.36, TOP))
# the collecting jar: a thin film over its mouth, and the yellow venom at the bottom
jx, jy = TX - 0.08, TY + 0.06
things.rod((jx, jy, TOP), (jx, jy, TOP + 0.014), 0.075, 'brown', 10)
things.rod((jx, jy, TOP + 0.014), (jx, jy, TOP + 0.042), 0.043, 'amber', 10, shade=1.4)
for k in range(10):
    a, b = 2 * math.pi * k / 10, 2 * math.pi * (k + 1) / 10
    c = [(jx + 0.045 * math.cos(a), jy + 0.045 * math.sin(a), TOP + 0.014), (jx + 0.045 * math.cos(b), jy + 0.045 * math.sin(b), TOP + 0.014),
         (jx + 0.045 * math.cos(b), jy + 0.045 * math.sin(b), TOP + 0.13), (jx + 0.045 * math.cos(a), jy + 0.045 * math.sin(a), TOP + 0.13)]
    glass.quad(c, (math.cos((a + b) / 2), math.sin((a + b) / 2), 0), 'a51_glass', lambda q: np.stack([q[:, 0] * 3, -q[:, 2] * 3], 1), 1.5)
for k in range(6):
    a = 2 * math.pi * k / 6
    things.rod((jx + 0.047 * math.cos(a), jy + 0.047 * math.sin(a), TOP + 0.014), (jx + 0.047 * math.cos(a), jy + 0.047 * math.sin(a), TOP + 0.125),
               0.0025, 'white', 3, ends=False, shade=1.3)
things.rod((jx, jy, TOP + 0.125), (jx, jy, TOP + 0.145), 0.05, 'cream', 10, shade=1.35)


def gauntlet(x, y, angle):
    """A long leather glove that lies flat."""
    rot = turn(angle)
    at = lambda u, v, w: tuple(np.array((x, y, TOP + w)) + np.array((u, v, 0)) @ rot)
    for points, z, colour in (([(-0.065, -0.21), (0.065, -0.21), (0.042, -0.02), (-0.042, -0.02)], 0.022, 'leather'),
                              ([(-0.042, -0.02), (0.042, -0.02), (0.052, 0.09), (-0.052, 0.09)], 0.028, 'leather'),
                              ([(-0.069, -0.21), (0.069, -0.21), (0.063, -0.16), (-0.063, -0.16)], 0.026, 'brown')):
        things.paint([at(u, v, z) for u, v in points], UP, colour, 1.3)
    for u in (-0.038, -0.013, 0.013, 0.038):
        things.rod(at(u, 0.08, 0.018), at(u * 1.15, 0.165 - abs(u) * 0.6, 0.016), 0.012, 'leather', 5)
    things.rod(at(0.045, 0.0, 0.018), at(0.095, 0.07, 0.016), 0.014, 'leather', 5)


gauntlet(TX - 0.50, TY + 0.03, -14)
gauntlet(TX - 0.33, TY + 0.06, 8)


def hook(mesh, a, b):
    """A snake hook: a long handle with a bent steel end."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way = (b - a) / np.linalg.norm(b - a)
    side = np.cross(way, UP)
    side = side / np.linalg.norm(side) if np.linalg.norm(side) > 0.2 else np.array((0.0, 1.0, 0.0))
    mesh.rod(a, a + way * np.linalg.norm(b - a) * 0.25, 0.019, 'leather', 6)
    mesh.rod(a + way * np.linalg.norm(b - a) * 0.25, b, 0.009, 'steel', 5)
    q = b
    for d in (way * 0.04 + side * 0.035, side * 0.06 - way * 0.01, side * 0.02 - way * 0.05):
        mesh.rod(q, q + d, 0.008, 'steel', 5)
        q = q + d


hook(things, (TX + 0.05, TY + 0.26, TOP + 0.022), (TX + 0.58, TY + 0.14, TOP + 0.012))
things.block((TX + 0.24, TY - 0.24, TOP), (TX + 0.58, TY - 0.02, TOP + 0.02), 'white')                 # a tray with three capped tubes
for i in range(3):
    things.rod((TX + 0.29, TY - 0.20 + i * 0.07, TOP + 0.033), (TX + 0.49, TY - 0.20 + i * 0.07, TOP + 0.033), 0.013, 'cream', 6)
    things.rod((TX + 0.49, TY - 0.20 + i * 0.07, TOP + 0.033), (TX + 0.53, TY - 0.20 + i * 0.07, TOP + 0.033), 0.015, 'red', 6)
# a lidded bin against the back wall, for the snake that waits its turn
BIN = (-1.66, BACK + 0.30)
things.rod((*BIN, F), (*BIN, F + 0.50), 0.20, 'steel', 12, end_radius=0.23)
things.rod((*BIN, F + 0.50), (*BIN, F + 0.54), 0.25, 'green', 12)
things.rod((*BIN, F + 0.54), (*BIN, F + 0.575), 0.04, 'dark', 8)
things.stop((BIN[0] - 0.25, BIN[1] - 0.25, F), (BIN[0] + 0.25, BIN[1] + 0.25, F + 0.58))

# a rubber mat where the doctor stands
things.block((TX - 0.85, TY - 0.95, F), (TX + 0.85, TY + 0.40, F + 0.012), 'rubber', skip='z')

# ---- a low table with the rattles by age, for visitors who ask
RX, RY_ = -3.85, -1.55
things.block((RX - 0.55, RY_ - 0.34, F + 0.66), (RX + 0.55, RY_ + 0.34, F + 0.71), None, texture='mp_diner_woodwall')
for dx in (-0.50, 0.46):
    for dy in (-0.30, 0.26):
        things.block((RX + dx, RY_ + dy, F), (RX + dx + 0.045, RY_ + dy + 0.045, F + 0.66), 'dark', skip='zZ')
things.stop((RX - 0.55, RY_ - 0.34, F), (RX + 0.55, RY_ + 0.34, F + 0.72))
things.block((RX - 0.46, RY_ - 0.20, F + 0.71), (RX + 0.46, RY_ + 0.14, F + 0.722), 'green', skip='z')
for i, rings in enumerate((2, 3, 5, 7, 9)):
    x = RX - 0.34 + i * 0.17
    path, radii = [], []                        # one body with a waist between the rings
    for k in range(rings):
        r_ = 0.020 + 0.012 * k / max(rings - 1, 1)
        y0 = RY_ - 0.15 + k * 0.030
        path += [(x, y0, F + 0.745), (x, y0 + 0.015, F + 0.745)]
        radii += [r_ * 0.65, r_]
    path.append((x, RY_ - 0.15 + rings * 0.030, F + 0.745))
    radii.append(0.020 * 0.65)
    things.loft(path, radii, texture='ar_snake_skins', band=BANDS.index('rattle'), rate=8.0, sides=5, flatten=0.7)
things.panel((RX, RY_ + 0.245, F + 0.714), UP, 0.56, 0.14, 'rattles', roll=180)

# ---- the left end wall: the box of the eggs under the window, and the shed skins
HX, HY = LEFT + 0.28, -0.95
for dy in (-0.42, 0.38):
    for dx in (-0.22, 0.18):
        things.block((HX + dx, HY + dy, F), (HX + dx + 0.04, HY + dy + 0.04, F + 0.56), None, texture='ah_rywood', skip='zZ')
for low, high in (((-0.25, -0.46, 0.56), (0.25, 0.46, 0.60)), ((-0.25, -0.46, 0.60), (-0.22, 0.46, 0.78)), ((0.22, -0.46, 0.60), (0.25, 0.46, 0.78)),
                  ((-0.22, -0.46, 0.60), (0.22, -0.43, 0.78)), ((-0.22, 0.43, 0.60), (0.22, 0.46, 0.78))):
    things.block((HX + low[0], HY + low[1], F + low[2]), (HX + high[0], HY + high[1], F + high[2]), None, texture='ah_rywood', rate=1.5)
inside.block((HX - 0.22, HY - 0.43, F + 0.70), (HX + 0.22, HY + 0.43, F + 0.73), None, skip='xXyYz', texture='ar_snake_sand', rate=3.0, shade=0.9)
for i, (dx, dy, a) in enumerate(((-0.04, -0.14, 20), (0.05, -0.07, -35), (-0.05, -0.01, 80), (0.06, 0.05, 10), (-0.02, 0.10, -60),
                                 (0.04, 0.17, 45), (-0.08, 0.19, 0))):
    way = np.array((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
    c = np.array((HX + dx, HY + dy, F + 0.752))
    inside.loft([c - way * 0.038, c - way * 0.022, c + way * 0.022, c + way * 0.038], [0.008, 0.023, 0.023, 0.008], 'egg', 6,
                shade=1.2 if i % 3 else 1.05)
# a small lamp on a bent arm over the box
things.rod((HX - 0.22, HY + 0.34, F + 0.78), (HX - 0.22, HY + 0.34, F + 1.00), 0.01, 'dark', 5)
things.rod((HX - 0.22, HY + 0.34, F + 1.00), (HX - 0.04, HY + 0.22, F + 0.98), 0.01, 'dark', 5)
things.rod((HX - 0.04, HY + 0.22, F + 0.99), (HX - 0.01, HY + 0.19, F + 0.93), 0.03, 'green', 8, end_radius=0.085)
things.rod((HX - 0.012, HY + 0.192, F + 0.932), (HX - 0.011, HY + 0.191, F + 0.928), 0.065, 'glow', 8, shade=2.0)
things.panel((HX + 0.256, HY - 0.08, F + 0.665), EAST, 0.30, 0.183, 'hatch', shade=1.4)
things.stop((LEFT, HY - 0.48, F), (HX + 0.26, HY + 0.48, F + 0.80))

# the board with the shed skins, the shortest at the top
x = LEFT + 0.022
things.block((LEFT, -1.83, F + 0.95), (x, 0.63, F + 2.03), None, texture='mp_diner_woodwall', skip='x')
things.panel((x + 0.004, -0.60, F + 2.13), EAST, 1.02, 0.182, 'sheds')
for i, (length, label) in enumerate(((0.28, 'shed1'), (0.63, 'shed2'), (1.12, 'shed3'), (1.60, 'shed4'))):
    z = F + 1.87 - i * 0.255
    y0 = -1.72
    n = max(4, int(length / 0.14))
    points = [np.array((x + 0.016, y0 + length * k / n, z + 0.022 * math.sin(k * 1.7 + i))) for k in range(n + 1)]
    widths = [0.012 + (0.022 + i * 0.006) * math.sin(math.pi * min(1, (k + 0.6) / (n + 0.6))) ** 0.6 for k in range(n + 1)]
    for k in range(n):
        a, b, wa, wb = points[k], points[k + 1], widths[k], widths[k + 1]
        c = [a + (0, 0, wa), b + (0, 0, wb), b - (0, 0, wb), a - (0, 0, wa)]
        u0, u1 = (a[1] - y0) * 2.0, (b[1] - y0) * 2.0
        row = BANDS.index('shed')
        things.mapped(c, EAST, 'ar_snake_skins', [(u0, (row * 32 + 1) / 256), (u1, (row * 32 + 1) / 256),
                                                  (u1, (row * 32 + 31) / 256), (u0, (row * 32 + 31) / 256)], 1.25)
    for k in (0, n):
        things.block((x + 0.016, points[k][1] - 0.008, points[k][2] - 0.008), (x + 0.028, points[k][1] + 0.008, points[k][2] + 0.008), 'red', skip='x')
    things.panel((x + 0.012, min(y0 + length + 0.23, 0.42), z), EAST, 0.30, 0.105, label, roll=(2, -3, 1, -2)[i])

# ---- the hall's other walls
# the notice for a bite, hooks and a spare pair of gloves beside the way into the laboratory
x = LAB_WALL - 0.004
things.panel((x, 0.62, F + 1.58), WEST, 0.50, 0.61, 'bite')
things.block((x - 0.03, -0.55, F + 1.62), (x + 0.004, 0.14, F + 1.68), None, texture='ah_rywood')
for i, y in enumerate((-0.42, -0.21, 0.02)):
    hook(things, (x - 0.04, y, F + 1.68), (x - 0.04, y, F + 0.62 + 0.07 * i))
# a bench for visitors, its back to the front wall, looking across at the cases
for bx in (1.12, 2.16):
    things.block((bx, 0.96, F), (bx + 0.06, 1.30, F + 0.40), 'dark', skip='z')
    things.block((bx, 1.29, F + 0.40), (bx + 0.06, 1.34, F + 0.92), 'dark', skip='z')
for i in range(3):
    things.block((1.08, 0.90 + i * 0.14, F + 0.40), (2.26, 1.02 + i * 0.14, F + 0.45), None, texture='mp_diner_woodwall')
for z in (0.62, 0.80):
    things.block((1.08, 1.27, F + z), (2.26, 1.30, F + z + 0.12), None, texture='mp_diner_woodwall')
things.stop((1.08, 0.90, F), (2.26, 1.36, F + 0.46))
# sacks and a broom in the corner behind the big case
for sx, high, colour in ((-2.86, 0.55, 'cream'), (-2.50, 0.44, 'leather')):
    things.loft([(sx, BACK + 0.22, F), (sx, BACK + 0.22, F + 0.10), (sx + 0.01, BACK + 0.21, F + high * 0.7), (sx, BACK + 0.2, F + high),
                 (sx - 0.01, BACK + 0.2, F + high + 0.09)], [0.13, 0.17, 0.14, 0.05, 0.085], colour, 9)
    things.stop((sx - 0.16, BACK + 0.04, F), (sx + 0.16, BACK + 0.38, F + high))
things.rod((-2.30, BACK + 0.24, F + 0.08), (-2.28, BACK + 0.04, F + 1.35), 0.015, 'brown', 6)
things.block((-2.44, BACK + 0.16, F), (-2.18, BACK + 0.32, F + 0.11), 'leather', skip='z')

# ---- the laboratory
# the counter with the sink, along the partition
L0 = LAB_WALL + T
BASIN = (L0 + 0.12, -3.15), (L0 + 0.46, -2.65)
(bx0, by0), (bx1, by1) = BASIN
for low, high in (((L0, BACK + 0.02), (bx0, -2.05)), ((bx1, BACK + 0.02), (L0 + 0.58, -2.05)), ((bx0, BACK + 0.02), (bx1, by0)),
                  ((bx0, by1), (bx1, -2.05))):
    things.block((*low, F + 0.84), (*high, F + 0.89), 'steel', shade=1.15)
for corners, inward, shade in (([(bx0, by0), (bx0, by1)], EAST, 0.75), ([(bx1, by0), (bx1, by1)], WEST, 1.0),
                               ([(bx0, by0), (bx1, by0)], NORTH, 0.9), ([(bx0, by1), (bx1, by1)], SOUTH, 0.65)):
    a, b = corners
    things.paint([(*a, F + 0.74), (*b, F + 0.74), (*b, F + 0.84), (*a, F + 0.84)], inward, 'steel', shade)
things.paint([(bx0, by0, F + 0.74), (bx1, by0, F + 0.74), (bx1, by1, F + 0.74), (bx0, by1, F + 0.74)], UP, 'steel', 0.85)
things.rod(((bx0 + bx1) / 2, -2.90, F + 0.741), ((bx0 + bx1) / 2, -2.90, F + 0.745), 0.028, 'dark', 8)
things.block((L0, BACK + 0.04, F), (L0 + 0.53, -2.07, F + 0.84), 'green', skip='xzZ', solid=True)
for y in (-3.30, -2.68):
    things.block((L0 + 0.53, y - 0.006, F + 0.08), (L0 + 0.537, y + 0.006, F + 0.80), 'dark', skip='x')
    for dy in (-0.07, 0.07):
        things.block((L0 + 0.53, y + dy - 0.012, F + 0.62), (L0 + 0.55, y + dy + 0.012, F + 0.72), 'steel', skip='x')
sets.tap(p, (L0 + 0.10, -2.90, F + 0.89), 0)
for i in range(3):
    y = -2.45 + i * 0.12
    things.rod((L0 + 0.20, y, F + 0.89), (L0 + 0.20, y, F + 1.04 - i * 0.02), 0.042, 'cream', 8)
    things.rod((L0 + 0.20, y, F + 1.04 - i * 0.02), (L0 + 0.20, y, F + 1.07 - i * 0.02), 0.03, 'steel', 8)

# the refrigerator with a glass door, and the small bottles in it
RX0, RX1, RY = 3.98, 4.70, BACK + 0.60
things.block((RX0, BACK, F), (RX1, RY, F + 0.45), 'white', skip='y', shade=1.05)
for low, high in (((RX0, BACK, 0.45), (RX0 + 0.05, RY, 1.62)), ((RX1 - 0.05, BACK, 0.45), (RX1, RY, 1.62)), ((RX0, BACK, 1.62), (RX1, RY, 1.78))):
    things.block((low[0], low[1], F + low[2]), (high[0], high[1], F + high[2]), 'white', skip='y', shade=1.05)
for i in range(4):
    things.block((RX0 + 0.14, RY - 0.001, F + 0.10 + i * 0.07), (RX1 - 0.14, RY + 0.003, F + 0.125 + i * 0.07), 'dark', skip='y')
inside.block((RX0 + 0.05, BACK + 0.02, F + 0.45), (RX1 - 0.05, BACK + 0.03, F + 1.62), 'white', skip='xXyzZ', shade=1.25)
for level, z in enumerate((0.45, 0.74, 1.03, 1.32)):
    inside.block((RX0 + 0.05, BACK + 0.03, F + z), (RX1 - 0.05, RY - 0.06, F + z + 0.018), 'steel', skip='y', shade=1.2)
    for row, depth in enumerate((0.40, 0.24)):
        for i in range(7):
            vx = RX0 + 0.11 + i * 0.083 + row * 0.02
            vz = F + z + 0.018
            inside.rod((vx, BACK + depth, vz), (vx, BACK + depth, vz + 0.10), 0.024, 'amber' if (level + i // 3) % 2 else 'cream', 6, shade=1.3)
            inside.rod((vx, BACK + depth, vz + 0.10), (vx, BACK + depth, vz + 0.128), 0.015, 'red' if level % 2 else 'blue', 5, ends=True)
things.block((RX0 + 0.06, RY - 0.01, F + 0.47), (RX0 + 0.08, RY + 0.004, F + 1.60), 'steel', skip='y')
things.block((RX1 - 0.12, RY + 0.002, F + 0.80), (RX1 - 0.08, RY + 0.04, F + 1.30), 'steel', skip='y')
glass.quad([(RX0 + 0.05, RY - 0.012, F + 0.45), (RX1 - 0.05, RY - 0.012, F + 0.45), (RX1 - 0.05, RY - 0.012, F + 1.62),
            (RX0 + 0.05, RY - 0.012, F + 1.62)], NORTH, 'a51_glass', lambda q: np.stack([q[:, 0], -q[:, 2]], 1), 1.4)
things.stop((RX0, BACK, F), (RX1, RY + 0.04, F + 1.78))

# the list of the saved on the end wall beside the refrigerator, and the old photograph
x = RIGHT - 0.006
things.block((RIGHT - 0.012, -3.66, F + 0.99), (RIGHT, -2.74, F + 2.09), 'brown', skip='X')
things.panel((RIGHT - 0.016, -3.20, F + 1.54), WEST, 0.84, 1.05, 'saved', shade=1.35)
things.block((RIGHT - 0.012, -2.42, F + 1.34), (RIGHT, -1.92, F + 1.76), 'dark', skip='X')
things.panel((RIGHT - 0.016, -2.17, F + 1.55), WEST, 0.46, 0.376, 'photo', roll=-2, shade=1.3)

# the desk under the end window: the ledger, a telephone, a lamp
DX, DY = RIGHT - 0.36, 1.36     # DY: its end at the front wall
things.block((DX - 0.34, DY - 1.48, F + 0.70), (RIGHT - 0.02, DY - 0.04, F + 0.74), None, texture='ah_rywood', rate=1.2)
things.block((DX - 0.30, DY - 0.48, F), (RIGHT - 0.04, DY - 0.08, F + 0.70), None, texture='ah_rywood', skip='zZ')
for dx in (-0.31, 0.29):
    things.block((DX + dx - 0.02, DY - 1.44, F), (DX + dx + 0.02, DY - 1.40, F + 0.70), 'dark', skip='zZ')
for z in (0.25, 0.48):
    things.block((DX - 0.306, DY - 0.36, F + z), (DX - 0.30, DY - 0.22, F + z + 0.025), 'steel', skip='X')
things.stop((DX - 0.34, DY - 1.48, F), (RIGHT, DY, F + 0.74))
things.block((DX - 0.20, DY - 1.02, F + 0.74), (DX + 0.10, DY - 0.56, F + 0.765), 'brown', skip='z')
things.panel((DX - 0.05, DY - 0.79, F + 0.767), UP, 0.46, 0.296, 'ledger', roll=-90)
sets.telephone(p, (DX + 0.14, DY - 0.28, F + 0.74), 180, (60, 56, 50))
things.rod((DX + 0.18, DY - 1.30, F + 0.74), (DX + 0.18, DY - 1.30, F + 0.76), 0.08, 'green', 10)
things.rod((DX + 0.18, DY - 1.30, F + 0.76), (DX + 0.11, DY - 1.265, F + 1.075), 0.012, 'steel', 6)
things.rod((DX + 0.10, DY - 1.26, F + 1.07), (DX + 0.02, DY - 1.19, F + 0.99), 0.035, 'green', 8, end_radius=0.085)
cup = np.array((DX - 0.20, DY - 0.44, F + 0.74))
ring = [np.array((math.cos(a), math.sin(a), 0.0)) for a in np.arange(11) * 2 * math.pi / 10]
for a, b in zip(ring, ring[1:]):
    out, high = (a + b) / 2, np.array((0, 0, 0.095))
    things.paint([cup + a * 0.042, cup + b * 0.042, cup + b * 0.042 + high, cup + a * 0.042 + high], out, 'white', 1.1)
    things.paint([cup + a * 0.035 + (0, 0, 0.01), cup + b * 0.035 + (0, 0, 0.01), cup + b * 0.035 + high, cup + a * 0.035 + high], -out, 'white', 0.85)
    things.paint([cup + a * 0.035 + high, cup + b * 0.035 + high, cup + b * 0.042 + high, cup + a * 0.042 + high], UP, 'white', 1.2)
things.paint([cup + a * 0.035 + (0, 0, 0.068) for a in ring[:-1]], UP, 'brown', 0.7)
handle = [cup + (0.0, -y, z) for y, z in ((0.040, 0.075), (0.068, 0.062), (0.068, 0.038), (0.040, 0.024))]
for a, b in zip(handle, handle[1:]):
    things.rod(a, b, 0.008, 'white', 5)

# under the front window: two crates for the hospitals, packed and labelled
for cx, cz, turned in ((3.12, 0.0, 0), (3.80, 0.0, 0)):
    things.block((cx, 0.90, F + cz), (cx + 0.60, FRONT - 0.04, F + cz + 0.36), None, texture='btdeck256', rate=1.4, shade=1.3)
    for dx in (0.03, 0.54):
        things.block((cx + dx, 0.892, F + cz), (cx + dx + 0.03, 0.90, F + cz + 0.36), 'brown', skip='Y')
    if cx > 3.4:
        things.panel((cx + 0.30, 0.888, F + cz + 0.18), SOUTH, 0.42, 0.252, 'crate')
things.stop((3.12, 0.90, F), (4.40, FRONT, F + 0.38))
# on the partition: a coat on its peg, and the week on a note
x = L0
things.block((x, 0.02, F + 1.70), (x + 0.03, 0.62, F + 1.76), None, texture='ah_rywood')


def hanging(points, thick, shade):
    """A piece that hangs on the partition: its outline in (y, height), and how far it stands out."""
    things.paint([(x + thick, y, F + z) for y, z in points], EAST, 'white', shade)
    middle = np.mean([(x, y, F + z) for y, z in points], axis=0)
    for (y0, z0), (y1, z1) in zip(points, points[1:] + points[:1]):
        side = [(x + thick, y0, F + z0), (x + thick, y1, F + z1), (x, y1, F + z1), (x, y0, F + z0)]
        n = np.array((0.0, z1 - z0, y0 - y1))
        if np.dot(n, np.mean(side, axis=0) - middle) < 0:
            n = -n
        things.paint(side, n / np.linalg.norm(n), 'white', shade * 0.8)


hanging([(0.26, 1.70), (0.38, 1.70), (0.52, 1.60), (0.48, 1.20), (0.53, 0.74), (0.11, 0.74), (0.16, 1.20), (0.12, 1.60)], 0.07, 1.1)
for side in (-1, 1):
    things.loft([(x + 0.085, 0.32 + side * 0.17, F + 1.58), (x + 0.085, 0.32 + side * 0.235, F + 1.20),
                 (x + 0.085, 0.32 + side * 0.25, F + 0.95)], [0.055, 0.045, 0.036], 'white', 7, shade=1.0)
    hanging([(0.32, 1.52), (0.32 + side * 0.10, 1.66), (0.32 + side * 0.035, 1.72)], 0.09, 0.9)
for z in (1.36, 1.16, 0.96):
    things.block((x + 0.071, 0.31, F + z), (x + 0.078, 0.33, F + z + 0.02), 'dark', skip='x')
things.panel((x + 0.006, -0.42, F + 1.55), EAST, 0.30, 0.206, 'feed', roll=3)
# the freezer of the mice, a chest against the partition
things.block((x, 0.72, F), (x + 0.52, 1.32, F + 0.76), 'white', skip='xz', solid=True)
things.block((x, 0.70, F + 0.76), (x + 0.54, 1.34, F + 0.83), 'white', skip='x', shade=1.1)
things.block((x + 0.54, 0.94, F + 0.76), (x + 0.57, 1.10, F + 0.80), 'steel', skip='x')
things.panel((x + 0.526, 1.02, F + 0.52), EAST, 0.30, 0.105, 'mice', roll=-3)

# how the antivenin is made, on the partition between the last case and the laboratory door
things.panel((LAB_WALL - T / 2 - 0.006, -2.55, F + 1.40), WEST, 0.70, 0.50, 'how')

# ---- the porch
# boots to borrow, under their note: three pairs on the boards, and the shelf with a hat
for i, (bx, colour) in enumerate(((-1.20, 'rubber'), (-0.62, 'brown'), (-0.04, 'leather'))):
    for dx in (0.0, 0.17):
        x0 = bx + dx
        things.rod((x0, 3.93, F + 0.02), (x0, 3.93, F + 0.40 - i * 0.02), 0.062, colour, 8, end_radius=0.07)
        things.block((x0 - 0.058, 3.68, F), (x0 + 0.058, 3.95, F + 0.095), colour, skip='z')
        things.rod((x0, 3.93, F + 0.401 - i * 0.02), (x0, 3.93, F + 0.403 - i * 0.02), 0.058, 'dark', 8)
things.stop((-1.30, 3.66, F), (0.22, PORCH_N, F + 0.42))
things.panel((-0.52, PORCH_N - 0.006, F + 1.40), SOUTH, 0.72, 0.24, 'boots', roll=2)
things.block((-1.2, PORCH_N - 0.22, F + 1.75), (0.18, PORCH_N, F + 1.79), None, texture='ah_rywood')
things.rod((-0.9, 3.95, F + 1.79), (-0.9, 3.95, F + 1.805), 0.17, 'leather', 12)
things.rod((-0.9, 3.95, F + 1.805), (-0.9, 3.95, F + 1.91), 0.095, 'leather', 12, end_radius=0.078)
things.rod((-0.9, 3.95, F + 1.806), (-0.9, 3.95, F + 1.832), 0.098, 'dark', 12, end_radius=0.095)
# a bench to pull them on
for by in (1.74, 2.58):
    things.block((1.58, by, F), (1.94, by + 0.06, F + 0.41), 'dark', skip='z')
things.block((1.54, 1.68, F + 0.41), (PORCH_E, 2.70, F + 0.46), None, texture='btdeck256', shade=1.3, solid=True)
# the donation box on the wall beside the way in, with its slot and its card
x0, y0 = 1.22, FRONT + T
things.block((x0 - 0.16, y0, F + 0.98), (x0 + 0.16, y0 + 0.17, F + 1.28), 'red', skip='y', shade=1.15)
things.block((x0 - 0.07, y0 + 0.07, F + 1.281), (x0 + 0.07, y0 + 0.09, F + 1.283), 'dark', skip='xXyYz')
things.block((x0 - 0.025, y0 + 0.17, F + 1.02), (x0 + 0.025, y0 + 0.18, F + 1.06), 'steel', skip='y')
things.panel((x0, y0 + 0.006, F + 1.55), NORTH, 0.40, 0.22, 'donate')
# the dog: curled up asleep on a folded blanket, as far from the snakes as the house allows
DOGX, DOGY = 1.38, 3.50
things.block((DOGX - 0.48, DOGY - 0.44, F), (DOGX + 0.48, DOGY + 0.46, F + 0.035), 'blue', skip='z')
things.block((DOGX - 0.42, DOGY - 0.38, F + 0.035), (DOGX + 0.42, DOGY + 0.40, F + 0.045), 'red', skip='z')
FUR = 'ar_snake_fur'


def dog_at(u, v, w):
    return (DOGX + u, DOGY + v, F + 0.045 + w)


# The body is a short curve from the chest over the back to the hips, so thick that it closes around the middle.
body = [dog_at(*q) for q in ((-0.19, 0.0, 0.09), (-0.14, 0.11, 0.12), (-0.02, 0.16, 0.14), (0.11, 0.13, 0.145), (0.18, 0.02, 0.14),
                             (0.14, -0.09, 0.11))]
things.loft(body, [0.085, 0.135, 0.155, 0.15, 0.145, 0.085], texture=FUR, rate=2.0, sides=8, flatten=0.85, shade=1.2)
things.loft([dog_at(-0.10, 0.02, 0.05), dog_at(0.0, 0.03, 0.09), dog_at(0.10, 0.0, 0.05)], [0.07, 0.11, 0.07], texture=FUR, rate=2.0,
            sides=8, flatten=0.8, shade=1.1)
things.loft([dog_at(0.02, -0.06, 0.06), dog_at(0.10, -0.12, 0.075), dog_at(0.19, -0.10, 0.05)], [0.045, 0.082, 0.05], texture=FUR,
            rate=2.0, sides=7, flatten=0.8, shade=1.0)                                    # the thigh
for a, b in (((-0.12, -0.04, 0.03), (-0.05, -0.23, 0.026)), ((-0.23, -0.06, 0.03), (-0.21, -0.23, 0.026))):      # front legs
    things.rod(dog_at(*a), dog_at(*b), 0.036, None, 6, texture=FUR, rate=2.0, end_radius=0.03)
    things.rod(dog_at(*b), dog_at(b[0] + 0.01, b[1] - 0.06, 0.02), 0.032, 'cream', 6, end_radius=0.022)
skull = [dog_at(-0.215, -0.02, 0.10), dog_at(-0.20, -0.09, 0.10), dog_at(-0.16, -0.155, 0.085), dog_at(-0.13, -0.20, 0.072)]
things.loft(skull, [0.07, 0.085, 0.058, 0.036], texture=FUR, rate=2.0, sides=8, flatten=0.82, shade=1.3)
things.loft([skull[-1], dog_at(-0.095, -0.255, 0.062)], [0.036, 0.024], texture=FUR, rate=2.0, sides=8, shade=1.2)
things.rod(dog_at(-0.095, -0.255, 0.066), dog_at(-0.083, -0.273, 0.064), 0.022, 'dark', 6, end_radius=0.012)
for s in (-1, 1):
    eye = np.array(dog_at(-0.165 + s * 0.036, -0.162 + s * 0.022, 0.132))
    things.block(eye - (0.015, 0.006, 0.004), eye + (0.015, 0.006, 0.0), 'dark', skip='z')    # shut
    ear = [dog_at(-0.21 + s * 0.052, -0.055 + s * 0.03, 0.168), dog_at(-0.205 + s * 0.105, -0.085 + s * 0.06, 0.12),
           dog_at(-0.19 + s * 0.12, -0.12 + s * 0.068, 0.055)]
    things.loft(ear, [0.022, 0.044, 0.016], 'dogdark', 6, flatten=0.45, shade=1.2)
tail = [dog_at(0.17, -0.05, 0.08), dog_at(0.22, -0.17, 0.045), dog_at(0.14, -0.27, 0.035), dog_at(0.04, -0.29, 0.03)]
things.loft(tail, [0.05, 0.04, 0.028, 0.012], texture=FUR, rate=2.0, sides=6, shade=1.1)
# his bowl, with his name
things.rod((0.62, 3.88, F), (0.62, 3.88, F + 0.07), 0.13, 'red', 12, end_radius=0.10)
things.rod((0.62, 3.88, F + 0.071), (0.62, 3.88, F + 0.072), 0.085, 'brown', 12)
things.panel((0.62, 3.748, F + 0.038), SOUTH, 0.12, 0.042, 'boxdog')
things.stop((DOGX - 0.36, DOGY - 0.34, F), (DOGX + 0.36, DOGY + 0.34, F + 0.3))
# the note on the way in
things.panel((-0.98 - 0.02, FRONT + T + 0.006, F + 1.55), NORTH, 0.40, 0.29, 'door', roll=-2)

# ---- outside: the board on the house, and the sign at the road
outside = Mesh(p)
outside.block((-4.90, 1.49, F + 1.34), (-2.70, 1.52, F + 2.10), None, texture='mp_diner_woodwall', skip='y')
outside.panel((-3.8, 1.526, F + 1.72), NORTH, 2.10, 0.70, 'board', shade=1.1)


def road_board():
    board = Mesh(p)
    for x in (-1.15, 1.05):
        board.block((x, -0.06, -0.4), (x + 0.10, 0.04, 2.75), None, texture='btdeck256', solid=True)
    board.block((-1.35, -0.09, 1.20), (1.35, -0.06, 2.90), None, texture='btdeck256', skip='')
    board.panel((0, -0.094, 2.05), SOUTH, 2.60, 1.625, 'road_r', shade=1.15)
    board.panel((0, -0.056, 2.05), NORTH, 2.60, 1.625, 'road_l', shade=1.15)
    return board


# ---- furniture of the game
def stand(number, x, y, degrees=0, z=F):
    """A model of the game, turned counter-clockwise, with the middle of its outline at (x, y) and its underside at z."""
    name, archive = assets.models()[number][:2]
    thing = scene.Thing(name, archive, (0, 0, 0), turn(degrees) @ building.rows, number=number)
    v = np.vstack([q.v for q in thing.parts]) @ turn(degrees)
    at = np.array((x, y, z), float) - (*((v.min(0) + v.max(0))[:2] / 2), v.min(0)[2])
    thing.position = p.world(at)[0]
    p.room.append(thing)
    return thing


def outline(thing):
    v = building.local(np.vstack([thing.world(q.v) for q in thing.parts]))
    return v.min(0), v.max(0)


DESK_CHAIR = (DX - 0.56, DY - 0.80)
chair = stand(1720, *DESK_CHAIR, 90)       # it looks at the desk, +x
# the chair has a collision of its own
# Nobody can sit down at the desk: the animation of the game starts half a metre in front of the seat, which is in the desk.
STOOL = (TX - 0.66, TY - 0.64)
things.rod((*STOOL, F + 0.46), (*STOOL, F + 0.52), 0.18, 'dark', 12)
for dx, dy in ((0.11, 0.11), (-0.11, 0.11), (0.11, -0.11), (-0.11, -0.11)):
    things.rod((STOOL[0] + dx, STOOL[1] + dy, F), (STOOL[0] + dx * 0.7, STOOL[1] + dy * 0.7, F + 0.46), 0.016, 'steel', 6)

things.stop((STOOL[0] - 0.18, STOOL[1] - 0.18, F), (STOOL[0] + 0.18, STOOL[1] + 0.18, F + 0.52))

# ---- our models
p.make([dff.merge(shell.parts())], (0, 0, 0), shell.solid, name='ar_snake_rooms')
things.solid.boxes += trim.solid.boxes
p.make([dff.merge(things.parts() + trim.parts())], (0, 0, 0), things.solid, name='ar_snake_bits')
p.make([dff.merge(inside.parts())], (0, 0, 0), name='ar_snake_cases')
sets.glass(p, 'a51_glass')
pane = p.make([dff.merge(glass.parts())], (0, 0, 0), name='ar_snake_glass')
pane.flags = 0x4
p.wall_sign([dff.merge(outside.parts())], (0, 0, 0), name='ar_snake_board')
road = road_board()
ROAD = (-196.0, 884.0)
p.roadside_sign([dff.merge(road.parts())], *ROAD, 0, road.solid, name='ar_snake_road')

# ---- the door
p.door('shop_narrow', (-2.15, FRONT_DOOR - 0.03, F), 90, (-95, 95))

# ---- lamps: copies of the hanging lamp of the game, so that its glow does not shine through the roof
lamp = stand(2074, 0, 0, 0, 0)
p.room.remove(lamp)
for q in lamp.parts:
    q.extension = dff.hide_glow_behind_walls(q)
for i, (x, y) in enumerate(((-3.4, -1.3), (0.5, -1.3), (3.8, -1.3), (-0.1, 2.75))):
    t = scene.Thing(lamp.name, lamp.archive, p.world((x, y, (PC if y > FRONT else C) - 0.245))[0], building.rows, lamp.parts, copy.copy(lamp.collision), lamp.number)
    p.model(t, 'ar_snake_lamp%d' % i)
    t.archive = lamp.archive
    p.room.append(t)

# ---- the building: its doorway and windows, and the space inside
PAINTED = ('des_hooswin2', 'des_door1')
INSIDE = [((LEFT - 0.012, BACK - 0.012, F - 0.1), (RIGHT + 0.012, FRONT + 0.012, C + 0.02)),
          ((PORCH_W - 0.012, FRONT - 0.1, F - 0.1), (PORCH_E + 0.012, PORCH_N + 0.012, PC + 0.02))]
STREET = ((-2.40, FRONT_DOOR, F + 0.004), (PORCH_W, FRONT_DOOR + 0.89, DOOR))
HOLES = []
for name, axis, outer, inner, (s, e), (sill, top) in WINDOWS:
    a, b = sorted((inner, outer + 0.04 * (1 if outer > inner else -1)))
    low, high = (a, s, sill), (b, e, top)
    if axis == 1:
        low, high = (s, a, sill), (e, b, top)
    HOLES.append((low, high))
parts = []
for q in building.parts:
    q = q.keep([i for i in range(len(q.t)) if q.texture(i) not in PAINTED])
    for low, high in INSIDE + HOLES + [STREET]:
        q = cut.part(q, low, high)
    parts.append(q)
solid = building.collision
for low, high in INSIDE + HOLES + [STREET]:
    solid = cut.collision(solid, low, high)
ours = scene.Thing(building.name, building.archive, building.position, building.rows, parts, solid, building.number, building.quaternion)
p.model(ours, 'ar_snake_house')
p.context[p.context.index(building)] = p.building = ours
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (building.number, ours.number, *building.position))
# We enter the map data of the original under the number of the copy, for its draw distance.
assets.models()[ours.number] = (ours.name, ours.archive) + tuple(assets.models()[building.number][2:])

# ---- Open San Andreas
ANGLE = math.degrees(math.atan2(building.rows[0, 1], building.rows[0, 0]))


def turned_box(x0, y0, x1, y1):
    c = p.world(((x0 + x1) / 2, (y0 + y1) / 2, 0))[0]
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (c[0] - (x1 - x0) / 2, c[1] - (y1 - y0) / 2, building.position[2] + F - 0.2,
                                               c[0] + (x1 - x0) / 2, c[1] + (y1 - y0) / 2, building.position[2] + C + 0.2)


p.ini = '''[Indoor.SnakeFarm]
Box=%(main)s
Rotation=%(angle).2f
Name=SVCUNT
Sky=12
Windows=1

[Indoor.SnakeFarmPorch]
Box=%(porch)s
Rotation=%(angle).2f
Name=SVCUNT
Sky=12
Windows=1
''' % {'main': turned_box(LEFT, BACK, RIGHT, FRONT), 'porch': turned_box(PORCH_W, FRONT - 0.1, PORCH_E, PORCH_N), 'angle': ANGLE % 180}

# ---- the people: the doctor and the helper
h = life.Home(p)
for name, x, y, z in (('street', -6.2, 2.8, GROUND), ('entrance', -1.55, 2.8, F), ('porch', 0.1, 2.5, F), ('arch', 0.1, 0.7, F),
                      ('aisle', 0.1, -0.45, F), ('east', 0.3, -2.0, F), ('at dusty', 0.65, -2.8, F), ('west', -2.9, -0.45, F),
                      ('far west', -2.85, -2.35, F), ('at warden', -3.9, -2.75, F), ('at eggs', -4.5, -0.75, F), ('at mabel', -2.45, 0.25, F),
                      ('milk side', -1.4, -2.55, F), ('lab way', 1.9, -1.35, F), ('lab', 3.55, -1.35, F), ('at sink', 3.55, -2.9, F),
                      ('at fridge', 4.3, -2.75, F), ('at list', 4.55, -2.9, F), ('desk side', 4.20, -0.45, F), ('bench front', 1.65, 0.3, F)):
    h.point(name, x, y, z)
h.link('street', 'entrance', 'porch', 'arch', 'aisle', 'west', 'far west', 'at warden')
h.link('west', 'at eggs')
h.link('aisle', 'east', 'at dusty')
h.link('east', 'milk side')
h.link('west', 'at mabel')
h.link('aisle', 'lab way', 'lab', 'desk side')
h.link('lab', 'at sink')
h.link('lab', 'at fridge', 'at list')
h.link('arch', 'bench front')
h.spot('milk', 'milk side', (-1.45, -2.20), (0, 1), 'stand', F)
h.spot('desk', 'desk side', (4.30, -0.30), (1, 1), 'look', F)
h.spot('fridge', 'at fridge', (4.3, -2.80), (0, -1), 'look', F)
h.spot('sink', 'at sink', (3.30, -2.90), (-1, 0), 'wash', F)
h.spot('cases', 'at dusty', (0.65, -2.95), (0, -1), 'look', F)
h.spot('eggs', 'at eggs', (-4.55, -0.85), (-1, 0), 'look', F)
h.spot('bench', 'bench front', (1.65, 1.05), (0, -1), 'sit', F, up=0.45 - 0.37)
h.spot('mabel', 'at mabel', (-2.45, 0.35), (0, 1), 'stand', F)
h.away(-13, -6, GROUND)
h.away(-14, -4, GROUND)
h.person(70, 'man', {6: 'mabel', 7: 'milk', 11: 'desk', 13: 'out', 14: 'milk', 16: 'fridge', 17: 'desk', 20: 'eggs', 21: 'out'})
h.person(198, 'woman', {8: 'sink', 9: 'cases', 11: 'eggs', 13: 'bench', 14: 'cases', 16: 'mabel', 17: 'out'})

# ---- what must work
p.street = p.world((-4.4, 2.8, GROUND + 0.1))[0]
p.opening((-2.22, FRONT_DOOR, F), (PORCH_W, FRONT_DOOR + 0.89, DOOR), 0)
for name, at in (('porch', (0.0, 2.6)), ('hall', (0.1, -0.5)), ('west end', (-3.9, -1.2)), ('big case', (-4.0, -2.8)),
                 ('milking table', (-1.4, -2.55)), ('laboratory', (3.4, -1.3)), ('refrigerator', (4.35, -2.75))):
    p.goals[name] = p.world((*at, F + 0.1))[0]

EYES = [p.world((x, y, F + 1.6))[0] for x, y in ((-1.3, 2.8), (0.1, 2.0), (0.1, -0.3), (-3.6, -0.8), (-4.2, -2.6), (-1.4, -2.6),
                                               (1.6, -2.4), (1.7, 0.2), (3.3, -1.3), (4.4, -2.5), (3.4, 0.3))]


def views():
    shots = [('from the door', (-1.75, 2.75, 1.65), (0.4, 0.6, 1.0)), ('from the arch', (0.2, 1.7, 1.7), (-0.6, -2.6, 0.85)),
             ('how it is made', (0.9, -2.0, 1.6), (2.4, -2.55, 1.35)), ('back row', (-0.4, 0.3, 1.65), (0.9, -3.6, 0.9)), ('big case', (-2.7, -1.5, 1.6), (-4.3, -3.6, 0.95)),
             ('front row', (-2.2, -2.3, 1.65), (-3.3, 1.2, 0.85)), ('empty case', (-2.3, -0.55, 1.5), (-2.45, 1.2, 0.85)),
             ('milking', (-0.2, -0.1, 1.7), (-1.7, -1.7, 0.8)), ('skins', (-2.9, -0.5, 1.6), (-5.4, -0.9, 1.35)),
             ('eggs', (-4.0, -1.7, 1.55), (-5.3, -2.75, 0.7)), ('hall east', (-3.0, -1.0, 1.7), (2.4, 0.0, 0.9)),
             ('lab', (2.75, -0.2, 1.75), (4.6, -3.4, 0.9)), ('refrigerator', (4.0, -1.8, 1.55), (4.6, -3.7, 1.1)),
             ('list', (4.15, -3.0, 1.55), (5.4, -3.0, 1.5)), ('desk', (2.9, -2.2, 1.7), (5.2, -0.6, 0.8)),
             ('lab front', (4.6, -2.0, 1.7), (3.0, 1.2, 0.7)), ('porch', (-1.6, 1.8, 1.7), (1.0, 3.8, 0.4)),
             ('boots', (0.3, 2.0, 1.6), (-0.8, 4.0, 0.7)), ('dog', (0.2, 2.6, 1.3), (1.4, 3.5, 0.1)),
             ('donation', (0.2, 3.3, 1.6), (1.4, 1.5, 1.1))]
    out = [(n, p.world((*e[:2], F + e[2]))[0], p.world((*t[:2], F + t[2]))[0]) for n, e, t in shots]
    far = [('from the track', (-11, 8, 2.6), (-1, 1, 1.2)), ('entrance', (-5.8, 3.6, 1.7), (-2, 2.8, 1.1)),
           ('board', (-4.6, 7.4, 1.7), (-3.4, 1.5, 1.4)), ('road side', (13, 7, 2.8), (2, 0, 1.2)),
           ('back', (-2, -12, 2.4), (0, -3, 1.0)), ('window in', (-1.65, -6.0, 1.65), (-1.65, 0.0, 1.0))]
    return out + [(n, p.world((*e[:2], F + e[2]))[0], p.world((*t[:2], F + t[2]))[0]) for n, e, t in far]


if __name__ == '__main__':
    problems = sets.clashes(p) + p.check(EYES)
    for problem in problems:
        print(problem)
    print('every check passed' if not problems else '%d problems' % len(problems))
    p.save()
