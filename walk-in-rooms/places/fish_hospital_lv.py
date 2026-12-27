"""The fish hospital of the big hotels of Las Venturas, in a flat of the ground floor of the long apartment block `residnce01_lvs01`,
south of the Strip. A bellhop or a valet brings the patient in a bucket and waits for it with a number.

The room is one dim blue hall, and the light comes from the tanks. Three rows of tanks stand on the west, north and east walls, each with
a patient and its chart. In the middle a tall tank up to the ceiling has those who must learn to swim again, and they go round in it
(kit/moving.py). At the front are the buckets and the bench on the right, and the sink of the helper on the left. At the back right are
the operating table and the medicines.

The small story, for people who look: in the far left corner, behind the last tank, an old goldfish has a bowl of its own. Its card was
written at a fair in 1961.

In the frame of the building the street is at -y. The painted door becomes a real glass door, and the painted curtain window beside it
becomes a real window with its curtains half open. The other doors and windows of the block belong to the flats."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import col
import cut
import dff
import life
import moving
import scene
import sets
from place import Place

p = Place('FishHospitalLV', 'residnce01_lvs01', (1956, 681), 101020)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'FishHospitalLV')

GROUND = 9.82 - 14.08                                   # the pavement before the door
F = GROUND + 0.08                                       # the floor of the room
C = F + 3.20                                            # the ceiling, below the band of the upper floor
STREET = -60.0                                          # the painted front of the block
X0, X1, Y0, Y1 = 17.40, 25.60, -59.75, -51.70           # inner faces of the room
DOOR_X = (19.84, 21.28)                                 # the opening of the door, where the painted door is
DOOR_TOP = F + 2.39
WIN_X = (23.215, 25.075)                                # the opening of the window, where the painted curtains are
WIN_Z = (F + 0.01, F + 2.72)
TALL = (21.65, -55.35)                                  # the middle of the tall tank
POND = (23.15, -57.05)
TALL_R = 0.62
TABLE = (23.25, -53.45)                                 # the operating table
BENCH_X = 25.12                                         # the middle of the seats of the bench
UP = (0.0, 0.0, 1.0)

# ---- 1. The building: cut the painted door and window, and take the room out of the block.
CUTS = (((X0 - 0.02, Y0, F - 0.02), (X1 + 0.02, Y1 + 0.02, C + 0.05)),
        ((DOOR_X[0], STREET - 0.05, F - 0.02), (DOOR_X[1], Y0, DOOR_TOP)),
        ((WIN_X[0], STREET - 0.05, WIN_Z[0]), (WIN_X[1], Y0, WIN_Z[1])))
parts, solid = list(p.building.parts), p.building.collision
for low, high in CUTS:
    parts = [cut.part(q, low, high) for q in parts]
for low, high in (CUTS[0], CUTS[1], CUTS[2]):
    solid = cut.collision(solid, low, high)
p.change_building(parts, solid)


# ---- 2. Textures.
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def noise(width, height, colour, amount, seed, blur=0.6):
    rng = np.random.default_rng(seed)
    a = np.array(colour, float) + rng.normal(0, amount, (height, width, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))


def plaster():
    image = noise(128, 128, (206, 206, 206), 14, 1, 1.0)
    d = ImageDraw.Draw(image)
    rng = random.Random(2)
    for _ in range(14):
        x, y = rng.randrange(128), rng.randrange(128)
        d.line((x, y, x + rng.randrange(-5, 6), y + rng.randrange(2, 14)), fill=(188, 188, 188))
    return image


def floor_tiles():
    image = noise(128, 128, (188, 188, 188), 12, 3)
    d = ImageDraw.Draw(image)
    for i in range(2):
        for j in range(2):
            x, y = 64 * i, 64 * j
            shade = 186 if (i + j) % 2 else 170
            image.paste(noise(62, 62, (shade,) * 3, 10, 4 + i + 2 * j), (x + 1, y + 1))
            d.rectangle((x, y, x + 63, y + 63), outline=(92, 92, 92))
    return image


def wood():
    image = noise(128, 128, (196, 172, 140), 6, 9)
    d = ImageDraw.Draw(image)
    rng = random.Random(10)
    for y in range(0, 128, 5):
        points = [(x, y + 2 * math.sin(x / 19 + y)) for x in range(0, 129, 8)]
        d.line(points, fill=rng.choice(((170, 146, 112), (180, 156, 122), (214, 192, 160))), width=1)
    for y in (0, 64):
        d.line((0, y, 128, y), fill=(120, 98, 74), width=2)
    return image


def gravel():
    rng = random.Random(11)
    image = Image.new('RGB', (128, 128), (110, 92, 70))
    d = ImageDraw.Draw(image)
    for _ in range(900):
        x, y, r = rng.randrange(128), rng.randrange(128), rng.uniform(1.5, 4)
        d.ellipse((x - r, y - r, x + r, y + r), fill=rng.choice(((186, 166, 128), (150, 128, 100), (202, 194, 170), (120, 112, 104), (170, 120, 84))))
    return image


def curtain():
    """White cloth with the shadows of its folds, like the curtains that were painted on the front."""
    x = np.arange(64)
    a = 214 + 26 * np.sin(x / 64 * 2 * math.pi * 3) + np.random.default_rng(14).normal(0, 6, (64, 64))
    return Image.fromarray(np.clip(np.stack([a * 0.97, a, a * 1.02], 2), 0, 255).astype(np.uint8))


def deep_water():
    """What one sees behind the fish: lighter at the top, with shafts of light."""
    h = 128
    t = np.linspace(0, 1, h)[:, None, None]
    a = np.array((58, 138, 196), float) * (1 - t) + np.array((10, 30, 74), float) * t
    a = np.tile(a, (1, 128, 1))
    x, y = np.meshgrid(np.arange(128), np.arange(h))
    rays = np.maximum(0, np.sin((x + 0.35 * y) / 9.0) + np.sin((x + 0.35 * y) / 4.3) * 0.5) * np.clip(1 - y / 90, 0, 1)
    a += rays[..., None] * np.array((24, 40, 44))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


# The kinds of fish: body colour of the back and of the belly, and the marks.
KINDS = ('goldfish', 'carp', 'angel', 'neon', 'betta', 'discus', 'oscar', 'pleco')
BODY = {'goldfish': ((232, 92, 12), (255, 188, 60)), 'carp': ((236, 232, 220), (250, 248, 238)), 'angel': ((176, 188, 196), (236, 240, 232)),
        'neon': ((40, 76, 90), (222, 226, 224)), 'betta': ((96, 22, 112), (206, 36, 74)), 'discus': ((196, 62, 36), (232, 148, 60)),
        'oscar': ((30, 28, 30), (70, 56, 46)), 'pleco': ((86, 70, 46), (150, 128, 86))}


def fish_sheet():
    """One cell of 256 x 128 for each kind, the side of the fish with its head to the right."""
    sheet = Image.new('RGB', (512, 512))
    for k, kind in enumerate(KINDS):
        back, belly = BODY[kind]
        t = np.clip((np.linspace(0, 1, 128) - 0.3) * 2.2, 0, 1)[:, None, None]
        a = np.tile(np.array(back, float) * (1 - t) + np.array(belly, float) * t, (1, 256, 1))
        a += np.random.default_rng(20 + k).normal(0, 7, (128, 256, 1))
        image = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(image, 'RGBA')
        rng = random.Random(30 + k)
        for row in range(9):                                        # scales
            for col_ in range(17):
                x, y = 20 + col_ * 12 + (row % 2) * 6, 18 + row * 11
                d.arc((x - 7, y - 7, x + 7, y + 7), 100, 260, fill=(0, 0, 0, 40))
        if kind == 'carp':
            for cx, cy, rx, ry in ((70, 36, 38, 26), (150, 50, 30, 30), (214, 30, 26, 20), (118, 100, 20, 14)):
                d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(226, 84, 24, 235))
        if kind == 'angel':
            for x, w in ((62, 14), (128, 18), (196, 15)):
                d.polygon(((x, 0), (x + w, 0), (x + w - 8, 128), (x - 8, 128)), fill=(26, 28, 34, 230))
        if kind == 'neon':
            d.polygon(((0, 52), (256, 36), (256, 54), (0, 68)), fill=(60, 232, 255, 255))
            d.polygon(((0, 68), (170, 58), (150, 90), (0, 92)), fill=(236, 30, 36, 240))
        if kind == 'betta':
            for _ in range(60):
                x, y = rng.randrange(20, 200), rng.randrange(20, 110)
                d.ellipse((x, y, x + 9, y + 5), fill=(60, 90, 220, 90))
        if kind == 'discus':
            for j in range(8):
                d.line([(x, 14 + j * 15 + 6 * math.sin(x / 17 + j)) for x in range(0, 257, 8)], fill=(40, 200, 210, 220), width=4)
        if kind == 'oscar':
            for _ in range(22):
                x, y, r = rng.randrange(10, 190), rng.randrange(20, 110), rng.randrange(5, 15)
                d.ellipse((x - r, y - r * 0.7, x + r, y + r * 0.7), fill=(222, 108, 22, 215))
        if kind == 'pleco':
            for _ in range(150):
                x, y = rng.randrange(256), rng.randrange(128)
                d.ellipse((x, y, x + 6, y + 5), fill=(30, 22, 14, 210))
        d.arc((150, 16, 220, 112), 300, 60, fill=(0, 0, 0, 90), width=4)           # the gill
        d.line((236, 76, 256, 72), fill=(40, 20, 14, 230), width=4)                # the mouth
        d.ellipse((211, 40, 237, 66), fill=(250, 248, 224, 255))
        d.ellipse((218, 46, 233, 61), fill=(8, 8, 10, 255))
        d.ellipse((226, 48, 230, 52), fill=(255, 255, 255, 255))
        sheet.paste(image, ((k % 2) * 256, (k // 2) * 128))
    return sheet


FIN_COLOUR = {'goldfish': (255, 132, 24), 'carp': (240, 226, 204), 'angel': (190, 196, 200), 'neon': (190, 214, 220), 'betta': (190, 34, 110),
              'discus': (220, 100, 40), 'oscar': (60, 40, 34), 'pleco': (112, 92, 58)}
# cells of the sheet of fins and plants, in pixels of 512 x 512
TAIL = {k: ((i % 4) * 128, (i // 4) * 96) for i, k in enumerate(KINDS)}                  # 128 x 96, the root at the right
DORSAL = {k: ((i % 4) * 128, 192 + (i // 4) * 64) for i, k in enumerate(KINDS)}          # 128 x 64, the root at the bottom
PLANT = {'grass': (0, 320), 'leaf': (128, 320), 'red': (256, 320)}                       # 128 x 192
NET = (384, 320)                                                                         # 128 x 128


def fin_sheet():
    sheet = Image.new('RGBA', (512, 512), (0, 0, 0, 0))
    for k, kind in enumerate(KINDS):
        colour = FIN_COLOUR[kind]
        rng = random.Random(50 + k)
        image = Image.new('RGBA', (128, 96), colour + (0,))
        d = ImageDraw.Draw(image)
        fork = 40 if kind in ('neon', 'goldfish', 'carp') else 6
        d.polygon(((127, 38), (60, 10), (4, 2), (4 + fork, 48), (4, 93), (60, 86), (127, 58)), fill=colour + (235,))
        for y in range(6, 92, 7):
            d.line((126, 48, 8 + (fork if 30 < y < 66 else 0), y + rng.randrange(-2, 3)), fill=tuple(c * 2 // 3 for c in colour) + (255,), width=2)
        sheet.paste(image, TAIL[kind])
        image = Image.new('RGBA', (128, 64), colour + (0,))
        d = ImageDraw.Draw(image)
        d.polygon(((12, 63), (30, 22), (52, 4), (80, 12), (122, 63)), fill=colour + (225,))
        for x in range(22, 116, 10):
            d.line((x, 63, x - 14, 14), fill=tuple(c * 2 // 3 for c in colour) + (230,), width=2)
        clip = np.array(image)
        clip[..., 3] = np.minimum(clip[..., 3], np.array(ImageDraw_mask((128, 64), ((12, 63), (30, 22), (52, 4), (80, 12), (122, 63)))))
        sheet.paste(Image.fromarray(clip), DORSAL[kind])
    for name, colour in (('grass', (52, 150, 66)), ('leaf', (40, 128, 74)), ('red', (146, 58, 66))):
        image = Image.new('RGBA', (128, 192), colour + (0,))
        d = ImageDraw.Draw(image)
        rng = random.Random(len(name) * 7)
        if name == 'grass':
            for i in range(13):
                x, lean, high = 40 + i * 4, rng.randrange(-34, 35), rng.randrange(8, 90)
                d.polygon(((x - 5, 191), (x + 5, 191), (x + lean, high)), fill=tuple(int(c * rng.uniform(0.75, 1.4)) for c in colour) + (255,))
        else:
            for i in range(6):
                x, high = 64 + rng.randrange(-12, 13), 24 + i * 26
                d.line((64, 191, x, high), fill=tuple(c * 3 // 4 for c in colour) + (255,), width=4)
                for side in (-1, 1):
                    cx = x + side * rng.randrange(16, 30)
                    d.ellipse((cx - 20, high - 11, cx + 20, high + 11), fill=tuple(int(c * rng.uniform(0.8, 1.4)) for c in colour) + (255,))
        sheet.paste(image, PLANT[name])
    image = Image.new('RGBA', (128, 128), (200, 204, 190, 0))
    d = ImageDraw.Draw(image)
    for i in range(-128, 129, 12):
        d.line((i, 0, i + 128, 128), fill=(200, 204, 190, 255), width=2)
        d.line((i + 128, 0, i, 128), fill=(200, 204, 190, 255), width=2)
    sheet.paste(image, NET)
    return sheet


def ImageDraw_mask(size, polygon):
    mask = Image.new('L', size, 0)
    ImageDraw.Draw(mask).polygon(polygon, fill=255)
    return mask


def write(d, lines, x, y, width, fonts, ink, centre=True, gap=1.22):
    for text, f in zip(lines, fonts):
        w = d.textlength(text, font=f)
        assert w <= width * 0.94, 'too wide: ' + text
        d.text((x + ((width - w) / 2 if centre else width * 0.03), y), text, font=f, fill=ink)
        y += int(f.size * gap)
    return y


def chart(name, kind, hotel, age, notes):
    image = noise(384, 256, (232, 226, 204), 4, len(name) * 3)
    d = ImageDraw.Draw(image)
    d.rectangle((3, 3, 380, 252), outline=(52, 82, 110), width=3)
    d.ellipse((182, 8, 202, 28), outline=(120, 120, 126), width=4)              # the hole of the hook
    write(d, (name,), 0, 30, 384, (font(46 if len(name) < 11 else 34, 'georgiab'),), (26, 42, 78))
    write(d, ('%s, %s' % (kind, age), hotel), 0, 86, 384, (font(23, 'georgiai'), font(27, 'arialbd')), (50, 44, 40))
    d.line((24, 148, 360, 148), fill=(120, 130, 150), width=2)
    write(d, notes, 0, 158, 384, [font(29, 'segoepr')] * len(notes), (30, 40, 110), gap=1.3)
    assert len(notes) <= 2
    return image


def paper(size, lines, sizes, face='arialbd', colour=(230, 224, 202), ink=(34, 34, 40), border=True, seed=5, gap=1.25):
    image = noise(size[0], size[1], colour, 4, seed)
    d = ImageDraw.Draw(image)
    if border:
        d.rectangle((4, 4, size[0] - 5, size[1] - 5), outline=ink, width=4)
    fonts = [font(s, face) for s in sizes]
    high = sum(int(f.size * gap) for f in fonts)
    assert high <= size[1] - 8, 'too high: ' + lines[0]
    write(d, lines, 0, (size[1] - high) // 2 - 2, size[0], fonts, ink, gap=gap)
    return image


def clock():
    image = noise(128, 128, (232, 230, 218), 3, 18)
    d = ImageDraw.Draw(image)
    d.ellipse((4, 4, 123, 123), outline=(40, 40, 46), width=5)
    for k in range(12):
        a = math.radians(30 * k)
        d.line((64 + 46 * math.sin(a), 64 - 46 * math.cos(a), 64 + 54 * math.sin(a), 64 - 54 * math.cos(a)), fill=(40, 40, 46), width=4)
    d.line((64, 64, 40, 46), fill=(20, 20, 24), width=7)
    d.line((64, 64, 96, 40), fill=(20, 20, 24), width=4)
    d.ellipse((59, 59, 69, 69), fill=(150, 40, 40))
    return image


PAPERS = {
    'admiral': chart('ADMIRAL', 'oscar', 'The Visage, lobby', '9 years', ('Does not look', 'at anybody.')),
    'sisters': chart('TWELVE SISTERS', 'neon tetras', 'The Four Dragons', '1 year', ('One is sad.',)),
    'white': chart('MRS. WHITE', 'carp', 'The Emerald Isle', '17 years', ('A coin fell on her.', 'Plaster until Monday.')),
    'professor': chart('THE PROFESSOR', 'angelfish', 'Come-A-Lot', '6 years', ('Swims leaning', 'to the left.')),
    'rosie': chart('ROSIE', 'fighting fish', 'The Pink Swan', '2 years', ('Fought the mirror.', 'Mirror removed.')),
    'captain': chart('CAPTAIN', 'sucker fish', "Pirates in Men's Pants", '8 years', ('Swallowed a button.', 'Waiting for it.')),
    'duchess': chart('DUCHESS', 'discus', "The Camel's Toe", '4 years', ('Off her food since', 'the new curtains.')),
    'bruno': chart('BRUNO', 'goldfish', 'Royal Casino Hotel', '5 years', ('Wedding guests gave', 'him cake.')),
    'discharged': paper((384, 224), ('DISCHARGED', 'Mr. Pepper', 'went home Friday.'), (48, 40, 34), 'segoeprb', (236, 232, 214)),
    'tall': paper((448, 160), ('LEARNING TO SWIM AGAIN', 'Please do not tap on the glass.'), (26, 19), 'georgiab', (216, 204, 168)),
    'button': paper((384, 320), ('BUTTON', 'won at the county fair', 'June 1961', '"small, will not', 'live long"'), (52, 30, 30, 36, 36), 'comic',
                    (226, 208, 160), (60, 40, 120), False, 8, 1.3),
    'still': paper((320, 96), ('Still here.  31 years.',), (27,), 'segoepr', (240, 230, 150), (30, 36, 90), False, 9),
    'medicines': paper((512, 80), ('MEDICINES  -  COUNT THE DROPS',), (27,), 'arialbd', (210, 214, 206)),
    'quiet': paper((448, 224), ('QUIET', 'FISH HEAR EVERYTHING', 'No fried food', 'past this point.'), (56, 29, 25, 25), 'georgiab'),
    'ticket': paper((256, 96), ('TICKETS',), (46,), 'arialbd', (232, 226, 206)),
    **{'jar%d' % k: paper((128, 80), (word,), (22,), 'arialbd', (232, 228, 214)) for k, word in enumerate(('CRUMBS', 'PEAS', 'WORMS', 'SALT'))},
    'numbers': paper((384, 160), ('TAKE A NUMBER', 'Keep the lid on.', 'We call you.'), (40, 27, 27), 'arialbd', (232, 222, 170)),
    'feeding': paper((448, 352), ('FEEDING', 'Admiral  -  when not looked at', 'Sisters  -  crumbs, twice', 'Mrs. White  -  peas, shelled',
                                  'Professor  -  from the right', 'Rosie  -  one worm', 'Duchess  -  try again', 'Button  -  whatever he likes'),
                     (38, 24, 24, 24, 24, 24, 24, 24), 'segoepr', (34, 52, 50), (226, 232, 222), False, 12),
    'n14': paper((128, 128), ('14',), (80,), 'arialbd', (232, 228, 214)),
    'n15': paper((128, 128), ('15',), (80,), 'arialbd', (232, 228, 214)),
    'n16': paper((128, 128), ('16',), (80,), 'arialbd', (232, 228, 214)),
    'n17': paper((128, 128), ('17',), (80,), 'arialbd', (232, 228, 214)),
    'ward1': paper((256, 80), ('WARD 1',), (44,), 'georgiab', (214, 220, 208)),
    'ward2': paper((256, 80), ('WARD 2',), (44,), 'georgiab', (214, 220, 208)),
    'ward3': paper((256, 80), ('WARD 3',), (44,), 'georgiab', (214, 220, 208)),
    'home': paper((448, 336), ('WENT HOME', 'Mr. Pepper  -  Friday', 'The Colonel  -  Dec. 2', 'Lulu  -  Nov. 19',
                               'Big Sandy  -  Nov. 3', 'The three Smiths  -  Oct.', 'Gloria  -  Sept. 30'),
                  (40, 27, 27, 27, 27, 27, 27), 'segoepr', (232, 232, 222), (30, 40, 90), True, 17, 1.18),
    'clock': clock(),
    'filters': paper((256, 80), ('FILTERS',), (40,), 'arialbd', (206, 180, 130)),
    'salt': paper((256, 80), ('POND SALT',), (36,), 'arialbd', (226, 228, 220)),
    'pond': paper((256, 80), ('PONDS', 'Gentle hands.'), (36, 20), 'georgiab', (214, 220, 208)),
    'travel': paper((384, 128), ('NEW ARRIVALS', 'Same water as at home, please.'), (38, 21), 'arialbd', (214, 190, 140)),
}
OUTSIDE = paper((512, 256), ('FISH HOSPITAL', 'Hotel aquariums and ponds', 'Come in. Bring the fish.'), (56, 30, 30), 'georgiab', (22, 54, 84),
                (226, 232, 220), True, 13, 1.3)


def atlas(images, side=1024):
    sheets, rects, shelves = [], {}, []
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
        rects[name] = ('ar_fh_paper%d' % i, (x + 0.5) / side, (y + 0.5) / side, (x + image.width - 0.5) / side, (y + image.height - 0.5) / side)
        shelf[3] += image.width + 4
    return sheets, rects


SHEETS, RECTS = atlas(PAPERS)
for i, sheet in enumerate(SHEETS):
    p.texture('ar_fh_paper%d' % i, sheet)
p.texture('ar_fh_outside', OUTSIDE)
WHITE = p.texture('ar_fh_white', Image.new('RGB', (8, 8), (255, 255, 255)), plain=True)
PLASTER = p.texture('ar_fh_plaster', plaster(), plain=True)
TILES = p.texture('ar_fh_floor', floor_tiles(), plain=True)
WOOD = p.texture('ar_fh_wood', wood(), plain=True)
GRAVEL = p.texture('ar_fh_gravel', gravel(), plain=True)
DEEP = p.texture('ar_fh_deep', deep_water(), plain=True)
FISH = p.texture('ar_fh_fish', fish_sheet(), plain=True)
FINS = p.texture('ar_fh_fins', fin_sheet(), plain=True)
CLOTH = p.texture('ar_fh_cloth', curtain(), plain=True)
WATER = 'water'                                             # not a texture: clear blue


# ---- 3. Light. The room has no light of its own: a dim blue, and what comes out of the tanks and from the lamp of the table.
LIGHTS = []         # (point, colour of the light as factors, reach in metres)


def lit(q):
    total = np.array((0.17, 0.21, 0.34))
    for at, colour, reach in LIGHTS:
        d = np.linalg.norm(q - at)
        total = total + np.array(colour) / (1 + (d / reach) ** 2) ** 1.5
    return np.minimum(total, 1.08)


class Mesh:
    """Flat faces in the frame of the building with a colour on each point, and the collision."""

    def __init__(self):
        self.faces, self.solid = {}, col.Collision('new', 0)

    def face(self, points, normal, texture=WHITE, colour=(255, 255, 255), uv=None, glow=None, both=False, least=0.0):
        """uv: one pair for each point, or repeats per metre. glow: no light falls on it, it shines itself, by this factor. least: the
        light on it is not less than this, for papers."""
        points = np.asarray(points, float)
        normal = np.asarray(normal, float)
        normal = normal / np.linalg.norm(normal)
        if uv is None or np.isscalar(uv):
            k = uv or 0.5
            a, b = [i for i in range(3) if i != int(np.argmax(np.abs(normal)))]
            uv = np.stack([points[:, a] * k, -points[:, b] * k], 1)
        uv = np.asarray(uv, float)
        n = sum(np.cross(points[i], points[(i + 1) % len(points)]) for i in range(len(points)))
        if np.dot(n, normal) < 0:
            points, uv = points[::-1], uv[::-1]
        if glow is not None:
            colours = np.tile(np.asarray(colour, float) * glow, (len(points), 1))
        else:
            shade = 1.0 if normal[2] > 0.5 else 0.72 if normal[2] < -0.5 else 0.92 if abs(normal[1]) > 0.5 else 0.84
            colours = np.array([np.asarray(colour, float) * np.maximum(lit(q), least) * shade for q in points])
        self.faces.setdefault(texture, []).append((points, normal, uv, np.clip(colours, 0, 255)))
        if both:
            self.faces[texture].append((points[::-1], -normal, uv[::-1], np.clip(colours, 0, 255)[::-1]))

    def rect(self, axis, at, low, high, facing, step=None, **options):
        """A rectangle across `axis` at `at`, between two points of the other two axes, cut into pieces of `step` so that the light
        can change along it."""
        a, b = [i for i in range(3) if i != axis]
        na = max(1, math.ceil((high[0] - low[0]) / step - 1e-6)) if step else 1
        nb = max(1, math.ceil((high[1] - low[1]) / step - 1e-6)) if step else 1
        xs, ys = np.linspace(low[0], high[0], na + 1), np.linspace(low[1], high[1], nb + 1)
        normal = np.zeros(3)
        normal[axis] = facing
        for i in range(na):
            for j in range(nb):
                c = np.full((4, 3), at, float)
                c[:, a] = [xs[i], xs[i + 1], xs[i + 1], xs[i]]
                c[:, b] = [ys[j], ys[j], ys[j + 1], ys[j + 1]]
                self.face(c, normal, **options)

    def box(self, low, high, colour=(255, 255, 255), texture=WHITE, skip='', solid=False, **options):
        for i, letter in enumerate('xXyYzZ'):
            if letter in skip:
                continue
            axis, side = divmod(i, 2)
            a, b = [k for k in range(3) if k != axis]
            c = np.tile(np.asarray(low, float), (4, 1))
            c[:, axis] = (low, high)[side][axis]
            c[:, a] = [low[a], high[a], high[a], low[a]]
            c[:, b] = [low[b], low[b], high[b], high[b]]
            n = np.zeros(3)
            n[axis] = 2 * side - 1
            self.face(c, n, texture, colour, **options)
        if solid:
            self.stop(low, high)

    def stop(self, low, high):
        self.solid.boxes.append((*map(float, low), *map(float, high), 0, 0, 187, 0))

    def rod(self, a, b, radius, colour, sides=6, end=None, caps=True, inside=False, **options):
        a, b = np.asarray(a, float), np.asarray(b, float)
        way = (b - a) / np.linalg.norm(b - a)
        u = np.cross(way, (0, 0, 1) if abs(way[2]) < 0.9 else (1, 0, 0))
        u /= np.linalg.norm(u)
        v = np.cross(way, u)
        ring = [u * math.cos(t) + v * math.sin(t) for t in np.arange(sides + 1) * 2 * math.pi / sides]
        far = radius if end is None else end
        for q, r in zip(ring, ring[1:]):
            quad = [a + q * radius, a + r * radius, b + r * far, b + q * far]
            self.face(quad, q + r, WHITE, colour, **options)
            if inside:
                self.face(quad, -(q + r), WHITE, tuple(c * 0.75 for c in colour), **options)
        if caps:
            self.face([a + q * radius for q in ring[:-1]], -way, WHITE, colour, **options)
            self.face([b + q * far for q in ring[:-1]], way, WHITE, colour, **options)

    def paper(self, centre, normal, width, height, name, least=0.8, top=(0, 1, 0)):
        """A paper of the atlas. top: where its upper edge points when it lies flat."""
        n = np.asarray(normal, float)
        if abs(n[2]) < 0.5:
            right = np.cross((0, 0, 1), n)
            right /= np.linalg.norm(right)
            up = np.cross(n, right)
        else:
            up = np.asarray(top, float)
            right = np.cross(up, n)
        c = np.asarray(centre, float)
        corners = [c + right * width / 2 * i + up * height / 2 * j for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        texture, u0, v0, u1, v1 = RECTS[name]
        self.face(corners, n, texture, uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)], least=least)

    def parts(self):
        out = []
        for texture, group in self.faces.items():
            v, t, uvs, normals, day = [], [], [], [], []
            for points, normal, uv, colours in group:
                base = len(v)
                v += list(points)
                uvs += list(uv)
                normals += [normal] * len(points)
                day += [(*c, 255) for c in colours]
                t += [(base, base + k, base + k + 1) for k in range(1, len(points) - 1)]
            day = np.array(day)
            night = day * (0.9, 0.9, 0.92, 1)
            material = dff.material('', (60, 140, 225, 56)) if texture == WATER else dff.material(texture)
            out.append(dff.Part(np.array(v), t, np.zeros(len(t), int), [material], uvs, np.array(normals), day.astype(np.uint8),
                                night.astype(np.uint8)))
        return out

    def make(self, name, at=(0, 0, 0)):
        at = np.asarray(at, float)
        model = dff.merge(self.parts())
        model.v = model.v - at
        return p.make([model], tuple(at), self.solid if self.solid.boxes else None, name=name)


# ---- 4. The tanks: where each one is, so that its light falls on the room.
class Stand:
    """A tank against a wall: u along the wall, d out of it."""

    def __init__(self, wall, middle, width, depth=0.52):
        self.width, self.depth = width, depth
        self.n = np.array({'west': (1.0, 0, 0), 'east': (-1.0, 0, 0), 'north': (0, -1.0, 0)}[wall])
        self.a = np.cross(UP, self.n)                        # to the right of somebody who looks at the tank
        self.o = np.array({'west': (X0, middle, 0), 'east': (X1, middle, 0), 'north': (middle, Y1, 0)}[wall], float)

    def at(self, u, d, z):
        return self.o + self.a * u + self.n * d + (0, 0, F + z)

    def box(self, mesh, u0, u1, d0, d1, z0, z1, colour=(255, 255, 255), texture=WHITE, skip='', solid=False, **options):
        c = [self.at(u0, d0, z0), self.at(u1, d1, z1)]
        mesh.box(np.minimum(*c), np.maximum(*c), colour, texture, skip, solid, **options)

    def quad(self, mesh, corners, normal, *args, **options):
        mesh.face([self.at(*c) for c in corners], normal, *args, **options)


STANDS = {
    'admiral': Stand('west', -57.55, 1.18), 'sisters': Stand('west', -56.25, 1.18), 'white': Stand('west', -54.95, 1.18),
    'discharged': Stand('west', -53.65, 1.18),
    'professor': Stand('north', 18.85, 1.10), 'rosie': Stand('north', 20.05, 1.10),
    'captain': Stand('east', -55.35, 1.18), 'duchess': Stand('east', -54.05, 1.18), 'bruno': Stand('east', -52.75, 1.18),
}
for name, s in STANDS.items():
    LIGHTS.append((s.at(0, s.depth, 1.22), (0.04, 0.07, 0.10) if name == 'discharged' else (0.11, 0.27, 0.36), 0.85))
for z in (0.8, 1.6, 2.4):
    LIGHTS.append((np.array((*TALL, F + z)), (0.08, 0.20, 0.28), 1.1))
LAMP_AT = np.array((TABLE[0] - 0.12, TABLE[1] + 0.02, F + 1.42))
LIGHTS.append((LAMP_AT, (0.62, 0.50, 0.28), 0.62))

# ---- 5. The room.
shell = Mesh()
WALL, CEIL, FLOOR_C = (130, 164, 214), (84, 104, 148), (128, 146, 178)
for axis, at, span, facing, holes in (
        (0, X0, (Y0, Y1), 1, ()), (0, X1, (Y0, Y1), -1, ()), (1, Y1, (X0, X1), -1, ()),
        (1, Y0, (X0, X1), 1, ((DOOR_X[0], DOOR_X[1], F, DOOR_TOP), (WIN_X[0], WIN_X[1], WIN_Z[0], WIN_Z[1])))):
    side = 1 - axis
    along = sorted({*np.linspace(*span, int((span[1] - span[0]) / 0.75) + 1).tolist(), *[h[i] for h in holes for i in (0, 1)]})
    heights = sorted({F, F + 1.0, F + 1.08, C, F + 1.7, F + 2.45, *[h[i] for h in holes for i in (2, 3)]})
    for s0, s1 in zip(along, along[1:]):
        for z0, z1 in zip(heights, heights[1:]):
            if any(h[0] < (s0 + s1) / 2 < h[1] and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                continue
            c = np.full((4, 3), at, float)
            c[:, side] = [s0, s1, s1, s0]
            c[:, 2] = [z0, z0, z1, z1]
            normal = np.zeros(3)
            normal[axis] = facing
            # a darker oil paint up to the waist, with a rail above it
            tint = (76, 120, 158) if z1 <= F + 1.001 else (44, 60, 92) if z1 <= F + 1.081 else WALL
            shell.face(c, normal, PLASTER, tint, 0.55)
            shell.solid.add_faces(c, np.array([(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)]), 4)
shell.rect(2, F, (X0, Y0), (X1, Y1), 1, step=0.68, texture=TILES, colour=FLOOR_C, uv=1.1)
floor = np.array([(X0, Y0, F), (X1, Y0, F), (X1, Y1, F), (X0, Y1, F)])
shell.solid.add_faces(floor, np.array([(0, 1, 2), (0, 2, 3)]), 4)
shell.rect(2, C, (X0, Y0), (X1, Y1), -1, step=1.15, texture=PLASTER, colour=CEIL, uv=0.5)
# the sides of the doorway through the wall, and its step
for x, facing in ((DOOR_X[0], 1), (DOOR_X[1], -1)):
    shell.rect(0, x, (STREET, F), (Y0, DOOR_TOP), facing, texture=WHITE, colour=(150, 160, 170))
    shell.solid.boxes.append((x - (0.02 if facing > 0 else 0), STREET, F, x + (0 if facing > 0 else 0.02), Y0, DOOR_TOP, 0, 0, 187, 0))
shell.rect(2, DOOR_TOP, (DOOR_X[0], STREET), (DOOR_X[1], Y0), -1, texture=WHITE, colour=(150, 160, 170))
shell.rect(2, F, (DOOR_X[0], STREET), (DOOR_X[1], Y0), 1, texture=WHITE, colour=(120, 124, 130))
shell.rect(1, STREET, (DOOR_X[0], GROUND - 0.02), (DOOR_X[1], F), -1, texture=WHITE, colour=(120, 124, 130))
step = np.array([(DOOR_X[0], STREET, F), (DOOR_X[1], STREET, F), (DOOR_X[1], Y0, F), (DOOR_X[0], Y0, F)])
shell.solid.add_faces(step, np.array([(0, 1, 2), (0, 2, 3)]), 4)
# a drain in the floor, and the hose that helps to fill the tanks
shell.rect(2, F + 0.004, (19.75, -55.95), (20.05, -55.65), 1, texture=WHITE, colour=(60, 66, 74))
for k in range(4):
    shell.rect(2, F + 0.006, (19.78, -55.91 + 0.065 * k), (20.02, -55.885 + 0.065 * k), 1, texture=WHITE, colour=(14, 16, 20))

# ---- 6. Fish, plants and the tanks.
fish_mesh = Mesh()                  # fish, plants and what is in the tanks: it shines with the tank
tanks = Mesh()                      # cabinets, frames and lids
water = Mesh()
FISH_AT = []                        # (name, all its points)


def fish(mesh, at, heading, length, kind, high=0.36, tilt=0.0, sides=5, fins=True, shine=1.0):
    """A low fish. at: its middle. heading: degrees in the frame of the building, 0 is +x. high: its height as a part of its length."""
    a, b = math.radians(heading), math.radians(tilt)
    fwd = np.array((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)))
    side = np.array((-math.sin(a), math.cos(a), 0.0))
    up = np.cross(fwd, side)
    at = np.asarray(at, float)
    hh, hw = length * high / 2, length * (0.085 if kind != 'angel' else 0.05) * (1.5 if kind == 'pleco' else 1)
    k = KINDS.index(kind)
    cell = np.array(((k % 2) * 256, (k // 2) * 128))
    top = hh

    def skin(q):
        """The place of a point of the fish on its side picture."""
        x, z = np.dot(q - at, fwd), np.dot(q - at, up)
        u = np.clip((x / length + 0.34) / 0.84, 0.01, 0.99)
        v = np.clip(0.5 - z / (2 * top), 0.02, 0.98)
        return ((cell[0] + u * 256) / 512, (cell[1] + v * 128) / 512)

    def tri(points, out, light):
        mesh.face(points, out, FISH, uv=[skin(q) for q in points], glow=light * shine)

    nose, rear = at + fwd * length * 0.5 - up * hh * 0.1, at - fwd * length * 0.34
    stations = ((0.24, 0.74), (-0.06, 1.0)) if sides > 4 else ((0.12, 1.0),)
    rings = [[at + fwd * length * x + side * hw * f * math.sin(t) + up * hh * f * math.cos(t) for t in np.arange(sides) * 2 * math.pi / sides]
             for x, f in stations]
    if sides > 4:
        rings.append([at - fwd * length * 0.30 + side * hw * 0.25 * math.sin(t) + up * hh * 0.24 * math.cos(t)
                      for t in np.arange(sides) * 2 * math.pi / sides])
    else:
        rings.append([rear] * sides)

    def light_of(out):
        z = out[2] / (np.linalg.norm(out) + 1e-9)
        return 0.92 + 0.14 * z

    for i in range(sides):
        j = (i + 1) % sides
        out = rings[0][i] + rings[0][j] - 2 * at
        out = out - fwd * np.dot(out, fwd) + fwd * length * 0.2
        tri([nose, rings[0][i], rings[0][j]], out, light_of(out))
        for r0, r1 in zip(rings, rings[1:]):
            quad = [r0[i], r0[j], r1[j], r1[i]]
            out = sum(quad) / 4 - at
            out = out - fwd * np.dot(out, fwd)
            if np.allclose(r1[i], r1[j]):
                quad = quad[:3]
            tri(quad, out, light_of(out))
    if sides > 4:
        tri([rings[-1][i] for i in range(sides)], -fwd, 0.85)

    def card(corners, cell_, size):
        x, y = cell_
        w, h = size
        uv = [((x + 1) / 512, (y + 1) / 512), ((x + w - 1) / 512, (y + 1) / 512), ((x + w - 1) / 512, (y + h - 1) / 512),
              ((x + 1) / 512, (y + h - 1) / 512)]
        mesh.face(corners, side, FINS, uv=uv, glow=shine, both=True)

    big = 1.7 if kind == 'betta' else 1.35 if kind == 'goldfish' else 1.0
    root, tip = at - fwd * length * 0.27, at - fwd * length * (0.27 + 0.27 * big)
    card([tip + up * hh * 0.9 * big, root + up * hh * 0.9 * big, root - up * hh * 0.9 * big, tip - up * hh * 0.9 * big], TAIL[kind], (128, 96))
    if fins:
        tall = hh * (1.7 if kind == 'angel' else 1.3 if kind == 'betta' else 0.75)
        a0, a1 = at - fwd * length * 0.18 + up * hh * 0.82, at + fwd * length * 0.2 + up * hh * 0.82
        card([a0 + up * tall, a1 + up * tall, a1, a0], DORSAL[kind], (128, 64))
        if kind in ('angel', 'betta'):
            a0, a1 = a0 - up * hh * 1.64, a1 - up * hh * 1.64
            x, y = DORSAL[kind]
            uv = [((x + 1) / 512, (y + 1) / 512), ((x + 127) / 512, (y + 1) / 512), ((x + 127) / 512, (y + 63) / 512), ((x + 1) / 512, (y + 63) / 512)]
            mesh.face([a0 - up * tall, a1 - up * tall, a1, a0], side, FINS, uv=uv, glow=shine, both=True)


def plant(mesh, at, kind, width, height, turn=0.0, shine=0.95):
    """Two crossed cards with their foot at `at`."""
    x, y = PLANT[kind]
    uv = [((x + 1) / 512, (y + 1) / 512), ((x + 127) / 512, (y + 1) / 512), ((x + 127) / 512, (y + 191) / 512), ((x + 1) / 512, (y + 191) / 512)]
    at = np.asarray(at, float)
    for a in (turn, turn + 90):
        d = np.array((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)) * width / 2
        mesh.face([at - d + (0, 0, height), at + d + (0, 0, height), at + d, at - d], (-d[1], d[0], 0), FINS, uv=uv, glow=shine, both=True)


def swim(s, u, d, z, length, kind, to=1, tilt=0.0, turn=0.0, **options):
    """A fish of a row tank. to: 1 it swims to the right of who looks at it, -1 to the left. turn: degrees out of the plane of the glass."""
    base = math.degrees(math.atan2(s.a[1], s.a[0])) + (0 if to > 0 else 180)
    fish(fish_mesh, s.at(u, d, z), base + turn, length, kind, tilt=tilt, **options)


BOTTOM, TOP = 0.90, 1.52            # of the glass of a row tank, over the floor


def tank(name):
    s, w = STANDS[name], STANDS[name].width / 2
    d = s.depth
    # the cabinet: two doors with a knob each
    s.box(tanks, -w + 0.02, w - 0.02, 0.0, d - 0.03, 0.06, BOTTOM - 0.05, (150, 132, 112), WOOD, skip='z', solid=False, uv=0.9)
    s.box(tanks, -w + 0.06, w - 0.06, 0.0, d - 0.08, 0.0, 0.06, (30, 30, 34), skip='zZ')
    s.box(tanks, -w, w, 0.0, d, BOTTOM - 0.05, BOTTOM, (44, 50, 62))
    tanks.stop(np.minimum(s.at(-w, 0, 0), s.at(w, d, TOP + 0.1)), np.maximum(s.at(-w, 0, 0), s.at(w, d, TOP + 0.1)))
    # inside: the deep behind, two sides and the gravel
    dim = 0.35 if name == 'discharged' else 1.0
    s.quad(fish_mesh, [(-w + 0.02, 0.02, TOP), (w - 0.02, 0.02, TOP), (w - 0.02, 0.02, BOTTOM), (-w + 0.02, 0.02, BOTTOM)], s.n, DEEP,
           uv=[(0, 0.02), (s.width, 0.02), (s.width, 0.98), (0, 0.98)], glow=dim)
    for u, out in ((-w + 0.02, s.a), (w - 0.02, -s.a)):
        s.quad(fish_mesh, [(u, 0.02, TOP), (u, d - 0.01, TOP), (u, d - 0.01, BOTTOM), (u, 0.02, BOTTOM)], out, DEEP,
               uv=[(0.1, 0.02), (0.55, 0.02), (0.55, 0.98), (0.1, 0.98)], glow=dim * 0.8)
    s.quad(fish_mesh, [(-w + 0.02, 0.02, 0.93), (w - 0.02, 0.02, 0.93), (w - 0.02, d - 0.012, 0.93), (-w + 0.02, d - 0.012, 0.93)], UP, GRAVEL,
           uv=[(0, 0), (w * 5, 0), (w * 5, 2), (0, 2)], glow=dim * 0.6)
    s.quad(fish_mesh, [(-w + 0.02, d - 0.012, 0.93), (w - 0.02, d - 0.012, 0.93), (w - 0.02, d - 0.012, BOTTOM), (-w + 0.02, d - 0.012, BOTTOM)],
           s.n, GRAVEL, uv=[(0, 0), (w * 5, 0), (w * 5, 0.1), (0, 0.1)], glow=dim * 0.45)
    # the glass in front, its frame, and the lid with the lamp
    for u0, u1 in ((-w, -w + 0.022), (w - 0.022, w)):
        s.box(tanks, u0, u1, 0.0, d, BOTTOM, TOP, (20, 24, 32), skip='zZ')
    s.box(tanks, -w, w, 0.0, d + 0.012, TOP, TOP + 0.09, (32, 38, 50), skip='z')
    s.quad(fish_mesh, [(-w, 0, TOP), (w, 0, TOP), (w, d + 0.012, TOP), (-w, d + 0.012, TOP)], (0, 0, -1), colour=(170, 225, 255), glow=dim)
    s.quad(water, [(-w + 0.022, d - 0.008, TOP), (w - 0.022, d - 0.008, TOP), (w - 0.022, d - 0.008, 0.93), (-w + 0.022, d - 0.008, 0.93)],
           s.n, WATER, glow=1.0)
    # the chart on its board
    if name != 'discharged':
        s.box(tanks, -0.25, 0.25, d - 0.03, d - 0.018, 0.44, 0.80, (112, 90, 68))
        tanks.paper(s.at(0, d - 0.016, 0.62), s.n, 0.46, 0.307, name, least=0.7)


for name in STANDS:
    tank(name)


def plants(name, *list_):
    s = STANDS[name]
    for u, d, kind, width, height in list_:
        plant(fish_mesh, s.at(u, d, 0.93), kind, width, height, turn=37 * (u + d) * 10 % 90)


def stone(name, u, d, rx, rz, shade):
    s = STANDS[name]
    rng = random.Random(int(u * 100) + 7)
    base = [s.at(u + rx * rng.uniform(0.7, 1.1) * math.cos(t), d + rx * 0.7 * math.sin(t), 0.93) for t in np.arange(6) * math.pi / 3]
    crown = [s.at(u + rx * 0.5 * math.cos(t), d + rx * 0.35 * math.sin(t), 0.93 + rz * rng.uniform(0.6, 1.0)) for t in np.arange(6) * math.pi / 3]
    for i in range(6):
        j = (i + 1) % 6
        c = [base[i], base[j], crown[j], crown[i]]
        fish_mesh.face(c[:3], sum(c[:3]) / 3 - s.at(u, d, 0.93), GRAVEL, shade, uv=1.2, glow=rng.uniform(0.45, 0.7))
        fish_mesh.face([c[0], c[2], c[3]], sum(c) / 4 - s.at(u, d, 0.93), GRAVEL, shade, uv=1.2, glow=rng.uniform(0.45, 0.7))
    fish_mesh.face(crown, UP, GRAVEL, shade, uv=1.2, glow=0.75)


# Admiral looks at the back of his tank.
swim(STANDS['admiral'], 0.06, 0.24, 1.20, 0.44, 'oscar', turn=62, high=0.46)
plants('admiral', (-0.40, 0.18, 'leaf', 0.24, 0.42), (0.44, 0.16, 'grass', 0.2, 0.34))
stone('admiral', -0.18, 0.2, 0.12, 0.12, (110, 116, 130))
# Twelve sisters: eleven go together, one stays low in a corner.
rng = random.Random(4)
for i in range(11):
    swim(STANDS['sisters'], -0.34 + 0.14 * (i % 4) + 0.06 * (i // 4) + rng.uniform(-0.02, 0.02), 0.16 + 0.11 * (i // 4) + rng.uniform(-0.02, 0.02),
         1.17 + 0.085 * ((i * 2) % 3) + rng.uniform(-0.02, 0.02), 0.11, 'neon', to=1, sides=4, fins=False, high=0.36)
swim(STANDS['sisters'], 0.40, 0.33, 0.985, 0.11, 'neon', to=1, sides=4, fins=False, high=0.36, tilt=-8, shine=0.75)
plants('sisters', (-0.44, 0.17, 'grass', 0.22, 0.48), (0.46, 0.14, 'grass', 0.18, 0.3), (0.12, 0.10, 'red', 0.18, 0.28))
# Mrs. White, with a plaster.
swim(STANDS['white'], 0.0, 0.28, 1.18, 0.48, 'carp', to=-1, high=0.33, turn=6)
_s = STANDS['white']
for u0, u1, z0, z1, colour in ((-0.065, 0.055, 1.185, 1.228, (214, 162, 112)), (-0.026, 0.016, 1.189, 1.224, (238, 214, 176))):
    deep = 0.318 if colour[0] < 220 else 0.3195
    _s.quad(fish_mesh, [(u0, deep, z0 + 0.012), (u1, deep, z0), (u1, deep, z1), (u0, deep, z1 + 0.012)], _s.n, colour=colour, glow=1.0)
plants('white', (-0.42, 0.15, 'leaf', 0.24, 0.46), (0.42, 0.18, 'leaf', 0.2, 0.36))
stone('white', 0.22, 0.16, 0.14, 0.1, (126, 120, 112))
# Mr. Pepper is home: an empty tank with one plant.
plants('discharged', (-0.34, 0.2, 'grass', 0.2, 0.26))
stone('discharged', 0.28, 0.22, 0.1, 0.09, (80, 82, 90))
_s = STANDS['discharged']
_s.box(tanks, -0.19, 0.19, _s.depth - 0.004, _s.depth + 0.002, 1.09, 1.33, (190, 180, 150))
tanks.paper(_s.at(0, _s.depth + 0.004, 1.21), _s.n, 0.36, 0.22, 'discharged')
# the Professor leans, Rosie spreads her fins
swim(STANDS['professor'], 0.02, 0.27, 1.21, 0.27, 'angel', high=0.80, tilt=-14)
plants('professor', (-0.36, 0.16, 'grass', 0.22, 0.50), (0.38, 0.16, 'grass', 0.2, 0.44), (-0.18, 0.12, 'leaf', 0.18, 0.3))
swim(STANDS['rosie'], -0.04, 0.29, 1.23, 0.23, 'betta', to=-1, high=0.34)
plants('rosie', (0.36, 0.18, 'red', 0.22, 0.36), (-0.38, 0.16, 'red', 0.18, 0.28))
stone('rosie', 0.1, 0.18, 0.11, 0.1, (140, 110, 96))
# Captain on the glass of the side and a button that waits
swim(STANDS['captain'], -0.08, 0.36, 0.99, 0.38, 'pleco', high=0.24, turn=-4)
plants('captain', (-0.40, 0.14, 'leaf', 0.22, 0.4), (0.38, 0.12, 'grass', 0.2, 0.46))
stone('captain', 0.2, 0.18, 0.18, 0.2, (96, 100, 96))
swim(STANDS['duchess'], 0.05, 0.26, 1.20, 0.29, 'discus', to=-1, high=0.82)
plants('duchess', (-0.42, 0.18, 'grass', 0.2, 0.5), (0.4, 0.14, 'leaf', 0.22, 0.4))
swim(STANDS['bruno'], -0.02, 0.27, 1.17, 0.34, 'goldfish', high=0.55, tilt=9)
plants('bruno', (0.40, 0.16, 'grass', 0.2, 0.3), (-0.40, 0.16, 'red', 0.2, 0.34))
stone('bruno', -0.2, 0.17, 0.1, 0.08, (150, 130, 100))

# ---- the tall tank: eight sides, from a low foot to the ceiling.
cx, cy = TALL
RING = [np.array((cx + TALL_R * math.cos(t), cy + TALL_R * math.sin(t), 0)) for t in (np.arange(9) + 0.5) * math.pi / 4]
LOW, HIGH = F + 0.46, C - 0.16
for i in range(8):
    a, b = RING[i], RING[i + 1]
    out = (a + b) / 2 - (cx, cy, 0)
    at = lambda q, z: (q[0], q[1], z)
    big = lambda q, k: (cx + (q[0] - cx) * k, cy + (q[1] - cy) * k, 0)
    for z0, z1, k, colour in ((F, LOW - 0.05, 1.05, (58, 66, 84)), (LOW - 0.05, LOW, 1.11, (96, 108, 130)),
                              (HIGH, HIGH + 0.04, 1.11, (96, 108, 130)), (HIGH + 0.04, C, 1.05, (44, 50, 66))):
        tanks.face([at(big(a, k), z0), at(big(b, k), z0), at(big(b, k), z1), at(big(a, k), z1)], out, WHITE, colour)
    tanks.face([at(big(a, 1.11), LOW), at(big(b, 1.11), LOW), at(big(b, 0.98), LOW), at(big(a, 0.98), LOW)], UP, WHITE, (80, 92, 112))
    tanks.face([at(big(a, 1.11), HIGH), at(big(b, 1.11), HIGH), at(big(b, 0.98), HIGH), at(big(a, 0.98), HIGH)], (0, 0, -1), WHITE,
               (150, 215, 255), glow=1.0)
    # the post at each corner, and the glass between two posts
    tanks.rod((a[0], a[1], LOW), (a[0], a[1], HIGH), 0.012, (60, 70, 90), sides=4, caps=False)
    water.face([at(a, LOW + 0.05), at(b, LOW + 0.05), at(b, HIGH), at(a, HIGH)], out, WATER, glow=1.0)
    fish_mesh.face([(cx, cy, LOW + 0.05), at(a, LOW + 0.05), at(b, LOW + 0.05)], UP, GRAVEL, uv=0.0 + 2.5, glow=0.8)
    fish_mesh.face([at(a, LOW), at(b, LOW), at(b, LOW + 0.05), at(a, LOW + 0.05)], out, GRAVEL, uv=2.5, glow=0.6)        # its edge
tanks.stop((cx - TALL_R, cy - TALL_R, F), (cx + TALL_R, cy + TALL_R, C))
for dx, dy, kind, width, height in ((-0.2, 0.18, 'grass', 0.24, 1.0), (0.22, -0.02, 'leaf', 0.26, 0.6), (-0.05, -0.22, 'red', 0.26, 0.45),
                                    (0.06, 0.24, 'grass', 0.2, 0.7)):
    plant(fish_mesh, (cx + dx, cy + dy, LOW + 0.05), kind, width, height, turn=40 * (dx + 1))
# the sign on the foot, to the door and to the middle of the room
for angle in (270, 180):
    a = math.radians(angle)
    out = np.array((math.cos(a), math.sin(a), 0))
    at = np.array((cx, cy, F + 0.24)) + out * (TALL_R * 1.05 * math.cos(math.pi / 8) + 0.006)
    tanks.paper(at, out, 0.44, 0.157, 'tall')

# ---- Old Button, in the far left corner.
BUTTON = (17.76, -52.22)
bx, by = BUTTON
tanks.rod((bx, by, F), (bx, by, F + 0.04), 0.20, (70, 60, 54), sides=8)
tanks.rod((bx, by, F + 0.04), (bx, by, F + 0.70), 0.035, (90, 76, 66), sides=6, caps=False)
tanks.rod((bx, by, F + 0.70), (bx, by, F + 0.74), 0.24, (150, 126, 100), sides=10)
tanks.stop((bx - 0.24, by - 0.24, F), (bx + 0.24, by + 0.24, F + 0.75))
# a round glass bowl. All the inner faces come before the outer ones, so the far side is drawn first
GLOBE = ((0.095, 0.74), (0.155, 0.77), (0.19, 0.83), (0.198, 0.89), (0.182, 0.95), (0.148, 0.995), (0.132, 1.01), (0.14, 1.028))
SIDES = 16
around = lambda i, r, z: (bx + r * math.cos(i * 2 * math.pi / SIDES), by + r * math.sin(i * 2 * math.pi / SIDES), F + z)
for facing in (-1, 1):
    for i in range(SIDES):
        out = facing * np.array((math.cos((i + 0.5) * 2 * math.pi / SIDES), math.sin((i + 0.5) * 2 * math.pi / SIDES), 0))
        for (r0, z0), (r1, z1) in zip(GLOBE, GLOBE[1:]):
            water.face([around(i, r0, z0), around(i + 1, r0, z0), around(i + 1, r1, z1), around(i, r1, z1)], out, WATER, glow=1.0)
ring = [around(i, 0.175, 0.962) for i in range(SIDES)]
water.face(ring, UP, WATER, glow=1.0)
for i in range(SIDES):
    fish_mesh.face([(bx, by, F + 0.765), around(i, 0.135, 0.765), around(i + 1, 0.135, 0.765)], UP, GRAVEL, uv=3.0, glow=0.8)
    # the thick lip of the glass
    p0, p1 = np.array(around(i, 0.14, 1.028)), np.array(around(i + 1, 0.14, 1.028))
    over = (p1 - p0) * 0.04                                           # so that the pieces of the ring meet
    tanks.rod(p0 - over, p1 + over, 0.005, (150, 190, 224), sides=4, caps=False, glow=0.7)
fish(fish_mesh, (bx + 0.01, by - 0.02, F + 0.865), -20, 0.12, 'goldfish', high=0.48, shine=0.9)
plant(fish_mesh, (bx - 0.07, by + 0.07, F + 0.765), 'grass', 0.1, 0.18, turn=20)
# the card of the fair, and what somebody added
tanks.paper((bx + 0.02, Y1 - 0.008, F + 1.40), (0, -1, 0), 0.36, 0.30, 'button', least=0.85)
tanks.box((bx - 0.005, Y1 - 0.016, F + 1.535), (bx + 0.045, Y1 - 0.009, F + 1.565), (170, 40, 40))       # its pin
tanks.paper((bx + 0.01, Y1 - 0.008, F + 1.18), (0, -1, 0), 0.30, 0.09, 'still', least=0.8)

# ---- 7. The furniture.
furn = Mesh()
STEEL, DARK = (188, 200, 214), (40, 44, 54)

# the air pipes of the three rows, from two small pumps, with a tube down into each tank
PIPE = F + 1.80
for low, high in (((X0 + 0.04, -58.35), (X0 + 0.04, Y1 - 0.04)), ((X0 + 0.04, Y1 - 0.04), (20.5, Y1 - 0.04)),
                  ((X1 - 0.04, -55.8), (X1 - 0.04, -51.95))):
    furn.rod((*low, PIPE), (*high, PIPE), 0.02, (96, 110, 130), sides=5)
for x0, y in ((X0, -58.35), (X1 - 0.12, -51.95)):
    furn.box((x0, y - 0.14, PIPE - 0.09), (x0 + 0.12, y + 0.14, PIPE + 0.09), (70, 80, 98))
    face = x0 + 0.122 if x0 == X0 else x0 - 0.002
    furn.face([(face, y - 0.03, PIPE + 0.01), (face, y + 0.03, PIPE + 0.01), (face, y + 0.03, PIPE + 0.05), (face, y - 0.03, PIPE + 0.05)],
              (1 if x0 == X0 else -1, 0, 0), WHITE, (240, 80, 60), glow=1.0)
for s_ in STANDS.values():
    a_, b_ = s_.at(0.3, 0.04, 0), s_.at(0.3, 0.26, 0)
    furn.rod((a_[0], a_[1], PIPE), (b_[0], b_[1], PIPE - 0.04), 0.007, (168, 196, 210), sides=3, caps=False)
    furn.rod((b_[0], b_[1], PIPE - 0.04), (b_[0], b_[1], F + TOP + 0.09), 0.007, (168, 196, 210), sides=3, caps=False)

# the three wards, the list of those who went home, and a clock
furn.paper((X0 + 0.006, -55.6, F + 2.22), (1, 0, 0), 0.62, 0.194, 'ward1')
furn.paper((19.45, Y1 - 0.006, F + 2.22), (0, -1, 0), 0.62, 0.194, 'ward2')
furn.paper((X1 - 0.006, -52.95, F + 2.25), (-1, 0, 0), 0.62, 0.194, 'ward3')
furn.paper((X1 - 0.006, -55.0, F + 2.30), (-1, 0, 0), 0.84, 0.63, 'home')
furn.box((24.55, Y1 - 0.04, F + 2.05), (24.97, Y1, F + 2.47), (60, 66, 80))
furn.paper((24.76, Y1 - 0.043, F + 2.26), (0, -1, 0), 0.37, 0.37, 'clock')

def disc(x, y, z, radius, sides=10):
    """A flat ring of corners that meet those of an upright Mesh.rod with as many sides."""
    return [(x + radius * math.cos(t), y + radius * math.sin(t), z) for t in math.pi / 2 + np.arange(sides) * 2 * math.pi / sides]


def bucket(at, colour, lid=None, level=0.2, mesh=furn, top=(0, -1, 0)):
    """A bucket of 28 cm. lid: the number on its lid, or None for an open one with water in it."""
    x, y, z = at
    r0, r1, h = 0.11, 0.14, 0.28
    if lid:
        mesh.rod((x, y, z), (x, y, z + h), r0, colour, sides=10, end=r1, caps=False)
        mesh.rod((x, y, z + h), (x, y, z + h + 0.025), r1 + 0.008, tuple(c * 0.75 for c in colour), sides=10)
        mesh.paper((x, y, z + h + 0.027), UP, 0.17, 0.17, lid, least=0.75, top=top)
    else:
        mesh.rod((x, y, z), (x, y, z + h), r0, colour, sides=10, end=r1, caps=False, inside=True)
        mesh.face(disc(x, y, z + level, r0 + (r1 - r0) * level / h), UP, WHITE, (46, 110, 170), glow=0.75)
        mesh.face(disc(x, y, z + 0.004, r0), UP, WHITE, colour)
    # the handle, down on one side
    pts = [(x + (r1 + 0.012) * math.cos(t), y - 0.04 * math.sin(t), z + h - 0.02 - 0.10 * math.sin(t)) for t in np.linspace(0, math.pi, 5)]
    for a, b in zip(pts, pts[1:]):
        mesh.rod(a, b, 0.006, DARK, sides=3, caps=False)


def bench():
    x0, x1, y0, y1 = BENCH_X - 0.23, BENCH_X + 0.23, -58.85, -56.55
    for k in range(3):
        a = x0 + k * 0.155
        furn.box((a, y0, F + 0.42), (a + 0.145, y1, F + 0.46), (200, 170, 130), WOOD, uv=1.0)
    for z in (0.62, 0.80):
        furn.box((X1 - 0.05, y0, F + z), (X1 - 0.015, y1, F + z + 0.12), (200, 170, 130), WOOD, uv=1.0)
    for y in (y0 + 0.08, (y0 + y1) / 2, y1 - 0.08):
        furn.box((x0 + 0.03, y - 0.025, F), (x0 + 0.08, y + 0.025, F + 0.42), DARK, skip='z')
        furn.box((X1 - 0.06, y - 0.025, F), (X1 - 0.01, y + 0.025, F + 0.92), DARK, skip='z')
    furn.stop((x0, y0, F), (X1, y1, F + 0.46))


bench()
furn.paper((X1 - 0.006, -57.7, F + 1.55), (-1, 0, 0), 0.80, 0.40, 'quiet')
# the shelf of the buckets between the door and the window, and the dispenser of the numbers
for z in (0.04, 0.46):
    furn.box((21.66, Y0, F + z), (22.92, Y0 + 0.34, F + z + 0.035), (170, 146, 120), WOOD, uv=1.0)
for x in (21.68, 22.875):
    furn.box((x, Y0 + 0.02, F), (x + 0.025, Y0 + 0.32, F + 0.46), DARK, skip='z')
furn.stop((21.66, Y0, F), (22.92, Y0 + 0.34, F + 0.80))
bucket((21.86, Y0 + 0.17, F + 0.495), (90, 140, 190), 'n15')
bucket((22.28, Y0 + 0.17, F + 0.495), (196, 86, 70), 'n16')
bucket((22.71, Y0 + 0.17, F + 0.495), (210, 200, 180), 'n17')
bucket((21.95, Y0 + 0.17, F + 0.075), (170, 175, 180))
bucket((22.55, Y0 + 0.17, F + 0.075), (90, 150, 110))
furn.box((22.19, Y0, F + 1.02), (22.39, Y0 + 0.07, F + 1.24), (180, 60, 56))
furn.paper((22.29, Y0 + 0.072, F + 1.18), (0, 1, 0), 0.17, 0.064, 'ticket')
furn.box((22.255, Y0 + 0.07, F + 1.06), (22.325, Y0 + 0.078, F + 1.11), (232, 226, 206))
furn.paper((22.29, Y0 + 0.006, F + 1.52), (0, 1, 0), 0.58, 0.242, 'numbers')
# the bucket of who waits, beside his seat
bucket((BENCH_X - 0.05, -56.35, F), (90, 140, 190), 'n14', top=(1, 0, 0))
furn.stop((BENCH_X - 0.2, -56.5, F), (BENCH_X + 0.1, -56.2, F + 0.3))

# the sink of the helper, front left
furn.box((X0, Y0, F + 0.80), (19.35, Y0 + 0.55, F + 0.85), STEEL)
furn.box((X0, Y0, F + 0.08), (19.33, Y0 + 0.50, F + 0.80), (150, 160, 170), WOOD, skip='zZ', uv=0.9)
furn.box((X0, Y0, F), (19.30, Y0 + 0.46, F + 0.08), DARK, skip='zZ')
for x in (18.07, 18.70):
    furn.box((x - 0.004, Y0 + 0.50, F + 0.14), (x + 0.004, Y0 + 0.504, F + 0.74), DARK, skip='yzZ')
for x in (17.98, 18.16, 18.61, 18.79):
    furn.box((x - 0.012, Y0 + 0.50, F + 0.55), (x + 0.012, Y0 + 0.525, F + 0.60), STEEL, skip='y')
furn.stop((X0, Y0, F), (19.35, Y0 + 0.55, F + 0.86))
# the bowl of the sink is a rim on the top, and its tap
furn.box((18.33, Y0 + 0.09, F + 0.85), (18.93, Y0 + 0.47, F + 0.853), (30, 38, 52), skip='z')
furn.face([(18.38, Y0 + 0.15, F + 0.855), (18.88, Y0 + 0.15, F + 0.855), (18.88, Y0 + 0.43, F + 0.855), (18.38, Y0 + 0.43, F + 0.855)], UP,
          WHITE, (44, 110, 160), glow=0.6)
furn.box((19.02, Y0 + 0.33, F + 0.85), (19.28, Y0 + 0.565, F + 0.862), (190, 92, 70), skip='z')              # a towel over the edge
furn.box((19.02, Y0 + 0.552, F + 0.55), (19.28, Y0 + 0.565, F + 0.85), (190, 92, 70))
for low, high in (((18.30, 0.06), (18.96, 0.09)), ((18.30, 0.47), (18.96, 0.50)), ((18.30, 0.09), (18.33, 0.47)), ((18.93, 0.09), (18.96, 0.47))):
    furn.box((low[0], Y0 + low[1], F + 0.85), (high[0], Y0 + high[1], F + 0.875), STEEL, skip='z')
furn.rod((18.63, Y0 + 0.05, F + 0.85), (18.63, Y0 + 0.05, F + 1.10), 0.018, STEEL)
furn.rod((18.63, Y0 + 0.05, F + 1.10), (18.63, Y0 + 0.24, F + 1.06), 0.014, STEEL)
for x, colour in ((18.53, (190, 60, 50)), (18.73, (60, 90, 190))):
    furn.rod((x, Y0 + 0.05, F + 0.85), (x, Y0 + 0.05, F + 0.93), 0.012, STEEL)
    furn.rod((x, Y0 + 0.05, F + 0.93), (x, Y0 + 0.05, F + 0.955), 0.024, colour)
for k, (x, y, colour, high) in enumerate(((17.62, 0.18, (196, 150, 60), 0.20), (17.82, 0.14, (80, 140, 90), 0.16), (18.02, 0.20, (190, 90, 60), 0.12),
                                          (19.15, 0.16, (210, 208, 196), 0.18))):
    furn.rod((x, Y0 + y, F + 0.85), (x, Y0 + y, F + 0.85 + high), 0.055, colour, sides=8)
    furn.rod((x, Y0 + y, F + 0.85 + high), (x, Y0 + y, F + 0.875 + high), 0.058, DARK, sides=8)
    furn.paper((x, Y0 + y + 0.056, F + 0.85 + high * 0.55), (0, 1, 0), 0.08, 0.052, 'jar%d' % k)
# two landing nets and the feeding times over the sink
furn.paper((17.93, Y0 + 0.006, F + 1.62), (0, 1, 0), 0.62, 0.487, 'feeding', least=0.75)
for k, x in enumerate((18.75, 19.3)):
    z = F + 1.55 - 0.12 * k
    furn.rod((x, Y0 + 0.02, z), (x, Y0 + 0.02, z + 0.62), 0.012, (170, 140, 100), sides=5)
    ring = [(x + 0.14 * math.cos(t), Y0 + 0.022, z - 0.13 + 0.13 * math.sin(t)) for t in np.arange(9) * math.pi / 4]
    for a, b in zip(ring, ring[1:]):
        furn.rod(a, b, 0.008, STEEL, sides=3, caps=False)
    nx, ny = NET
    furn.face(ring[:-1], (0, 1, 0), FINS, uv=[((nx + 64 + 62 * math.cos(t)) / 512, (ny + 64 - 62 * math.sin(t)) / 512) for t in np.arange(8) * math.pi / 4],
              least=0.6)
    furn.box((x - 0.02, Y0, z + 0.60), (x + 0.02, Y0 + 0.04, z + 0.64), DARK)

# the operating table
tx, ty = TABLE
furn.box((tx - 0.60, ty - 0.31, F + 0.85), (tx + 0.60, ty + 0.31, F + 0.90), STEEL)
furn.box((tx - 0.54, ty - 0.25, F + 0.28), (tx + 0.54, ty + 0.25, F + 0.31), (130, 144, 162))
for dx in (-0.54, 0.54):
    for dy in (-0.25, 0.25):
        furn.rod((tx + dx, ty + dy, F), (tx + dx, ty + dy, F + 0.85), 0.022, (130, 144, 162), sides=6, caps=False)
furn.stop((tx - 0.60, ty - 0.31, F), (tx + 0.60, ty + 0.31, F + 0.91))
# a wet towel, the sponge on it, a tray of small tools and a bowl of water
furn.box((tx - 0.34, ty - 0.20, F + 0.90), (tx + 0.10, ty + 0.14, F + 0.912), (96, 146, 160), skip='z')
furn.face([(tx - 0.24, ty - 0.15, F + 0.913), (tx + 0.0, ty - 0.13, F + 0.913), (tx + 0.02, ty + 0.08, F + 0.913), (tx - 0.21, ty + 0.09, F + 0.913)],
          UP, WHITE, (44, 84, 110))
furn.box((tx - 0.19, ty - 0.085, F + 0.912), (tx - 0.04, ty + 0.035, F + 0.962), (226, 186, 72), skip='z')
rng = random.Random(8)
for i in range(9):                                                    # its holes
    x, y = tx - 0.175 + rng.uniform(0, 0.11), ty - 0.072 + rng.uniform(0, 0.085)
    furn.face([(x, y, F + 0.9635), (x + 0.014, y + 0.002, F + 0.9635), (x + 0.008, y + 0.014, F + 0.9635)], UP, WHITE, (140, 100, 36))
furn.box((tx + 0.18, ty - 0.22, F + 0.90), (tx + 0.50, ty + 0.02, F + 0.915), STEEL, skip='z')
for i, (long_, colour) in enumerate(((0.20, (230, 236, 240)), (0.16, (230, 236, 240)), (0.22, (80, 90, 104)))):
    furn.rod((tx + 0.22 + i * 0.09, ty - 0.20, F + 0.922), (tx + 0.22 + i * 0.09, ty - 0.20 + long_, F + 0.922), 0.007, colour, sides=4)
bx_, by_ = tx + 0.36, ty + 0.17
furn.rod((bx_, by_, F + 0.90), (bx_, by_, F + 0.98), 0.07, STEEL, sides=10, end=0.11, caps=False, inside=True)
furn.face(disc(bx_, by_, F + 0.955, 0.0975), UP, WHITE, (60, 130, 190), glow=0.8)
# the lamp: a clamp at the left end, a post, an arm, and a shade that looks down
lx, ly = tx - 0.55, ty + 0.22
furn.box((lx - 0.045, ly - 0.045, F + 0.90), (lx + 0.045, ly + 0.045, F + 0.94), DARK, skip='z')
furn.rod((lx, ly, F + 0.94), (lx + 0.06, ly, F + 1.52), 0.014, DARK)
furn.rod((lx + 0.06, ly, F + 1.52), (LAMP_AT[0], LAMP_AT[1], F + 1.55), 0.014, DARK)
furn.rod((LAMP_AT[0], LAMP_AT[1], F + 1.57), (LAMP_AT[0], LAMP_AT[1], F + 1.43), 0.045, (60, 120, 96), sides=10, end=0.13, caps=False,
         inside=True)
furn.face([(LAMP_AT[0] + 0.105 * math.cos(t), LAMP_AT[1] + 0.105 * math.sin(t), F + 1.45) for t in np.arange(10) * math.pi / 5], (0, 0, -1), WHITE,
          (255, 232, 170), glow=1.0)

# the pond patients of the hotel gardens: two koi in a low tub, with a net of string over one end
px, py = POND
for x0, y0, x1, y1 in ((-0.66, -0.43, 0.66, -0.37), (-0.66, 0.37, 0.66, 0.43), (-0.66, -0.37, -0.60, 0.37), (0.60, -0.37, 0.66, 0.37)):
    furn.box((px + x0, py + y0, F), (px + x1, py + y1, F + 0.46), (92, 120, 150), skip='z')
furn.face([(px - 0.60, py - 0.37, F + 0.06), (px + 0.60, py - 0.37, F + 0.06), (px + 0.60, py + 0.37, F + 0.06), (px - 0.60, py + 0.37, F + 0.06)], UP,
          WHITE, (28, 62, 92), glow=0.55)
for at, heading, length in (((-0.22, -0.10), 20, 0.46), ((0.16, 0.13), 205, 0.38)):
    fish(fish_mesh, (px + at[0], py + at[1], F + 0.23), heading, length, 'carp', high=0.33)
furn.face([(px - 0.60, py - 0.37, F + 0.36), (px + 0.60, py - 0.37, F + 0.36), (px + 0.60, py + 0.37, F + 0.36), (px - 0.60, py + 0.37, F + 0.36)], UP,
          WATER, (255, 255, 255), glow=1.0)
furn.paper((px, py - 0.433, F + 0.27), (0, -1, 0), 0.62, 0.194, 'pond')
furn.paper((px, py + 0.433, F + 0.27), (0, 1, 0), 0.62, 0.194, 'pond')
furn.stop((px - 0.66, py - 0.43, F), (px + 0.66, py + 0.43, F + 0.46))

# the shelf of medicines: very small bottles
SX0, SX1 = 22.05, 23.85
for x in (SX0, SX1 - 0.03):
    furn.box((x, Y1 - 0.20, F + 0.90), (x + 0.03, Y1, F + 2.14), (150, 126, 104), WOOD, uv=1.0)
for z in (0.90, 1.21, 1.52, 1.83):
    furn.box((SX0, Y1 - 0.20, F + z), (SX1, Y1, F + z + 0.028), (170, 146, 120), WOOD, uv=1.0)
furn.paper(((SX0 + SX1) / 2, Y1 - 0.205, F + 2.19), (0, -1, 0), 1.2, 0.1875, 'medicines')
furn.box((SX0, Y1 - 0.20, F + 2.09), (SX1, Y1, F + 2.30), (150, 126, 104), WOOD, uv=1.0)
rng = random.Random(16)
GLASSES = ((190, 120, 40), (70, 150, 90), (60, 100, 190), (200, 205, 210), (160, 60, 60), (130, 80, 160))
for z in (0.928, 1.238, 1.548, 1.858):
    x = SX0 + 0.09
    while x < SX1 - 0.09:
        r, high = rng.choice((0.018, 0.022, 0.027)), rng.uniform(0.055, 0.11)
        colour = rng.choice(GLASSES)
        y = Y1 - rng.uniform(0.09, 0.14)
        furn.rod((x, y, F + z), (x, y, F + z + high), r, colour, sides=6, glow=0.62)
        furn.rod((x, y, F + z + high), (x, y, F + z + high + 0.022), r * 0.55, (214, 196, 160), sides=5, glow=0.6)
        furn.face([(x - r * 0.8, y - r - 0.001, F + z + high * 0.25), (x + r * 0.8, y - r - 0.001, F + z + high * 0.25),
                   (x + r * 0.8, y - r - 0.001, F + z + high * 0.7), (x - r * 0.8, y - r - 0.001, F + z + high * 0.7)], (0, -1, 0), WHITE,
                  (226, 220, 196), glow=0.7)
        x += r * 2 + rng.uniform(0.045, 0.075)
# under the shelf, a box of spare filters and a bin of salt
furn.paper((22.5, Y1 - 0.342, F + 0.17), (0, -1, 0), 0.36, 0.1125, 'filters')
furn.paper((23.075, Y1 - 0.302, F + 0.27), (0, -1, 0), 0.28, 0.0875, 'salt')
furn.box((22.2, Y1 - 0.34, F), (22.8, Y1 - 0.02, F + 0.30), (170, 136, 92), WOOD, uv=1.0, skip='z')
furn.box((22.9, Y1 - 0.30, F), (23.25, Y1 - 0.02, F + 0.42), (96, 104, 118), skip='z')
furn.stop((SX0, Y1 - 0.34, F), (SX1, Y1, F + 2.3))

# the trolley of the new arrivals, in the middle of the floor on the left
kx, ky = 19.65, -54.45
furn.box((kx - 0.38, ky - 0.25, F + 0.30), (kx + 0.38, ky + 0.25, F + 0.34), STEEL)
furn.box((kx - 0.38, ky - 0.25, F + 0.72), (kx + 0.38, ky + 0.25, F + 0.75), STEEL)
for dx in (-0.35, 0.35):
    for dy in (-0.22, 0.22):
        furn.rod((kx + dx, ky + dy, F + 0.06), (kx + dx, ky + dy, F + 0.86 if dx < 0 else F + 0.75), 0.015, (130, 144, 162), caps=False)
        furn.rod((kx + dx, ky + dy - 0.025, F + 0.05), (kx + dx, ky + dy + 0.025, F + 0.05), 0.05, DARK, sides=8)
furn.rod((kx - 0.35, ky - 0.22, F + 0.86), (kx - 0.35, ky + 0.22, F + 0.86), 0.018, DARK)
furn.stop((kx - 0.40, ky - 0.27, F), (kx + 0.40, ky + 0.27, F + 0.9))
# on it a lidded travel box and two bags of water tied at the top
furn.box((kx - 0.27, ky - 0.18, F + 0.75), (kx + 0.12, ky + 0.18, F + 1.00), (80, 130, 176), skip='z')
furn.box((kx - 0.29, ky - 0.20, F + 1.00), (kx + 0.14, ky + 0.20, F + 1.03), (60, 100, 140))
furn.paper((kx - 0.075, ky - 0.182, F + 0.875), (0, -1, 0), 0.33, 0.11, 'travel')
for dx, dy in ((0.25, -0.1), (0.27, 0.12)):
    furn.rod((kx + dx, ky + dy, F + 0.75), (kx + dx, ky + dy, F + 0.86), 0.085, (110, 170, 210), sides=7, end=0.075, caps=False, glow=0.6)
    furn.rod((kx + dx, ky + dy, F + 0.86), (kx + dx, ky + dy, F + 0.95), 0.075, (130, 186, 220), sides=7, end=0.012, glow=0.6)
    furn.rod((kx + dx, ky + dy, F + 0.95), (kx + dx, ky + dy, F + 0.99), 0.012, (220, 80, 70), sides=5, end=0.026)
bucket((kx - 0.1, ky, F + 0.34), (170, 175, 180))
# a stool where the helper sits with the sad sister
furn.rod((18.30, -56.45, F + 0.44), (18.30, -56.45, F + 0.49), 0.17, (150, 126, 100), sides=10)
for k in range(3):
    a = k * 2 * math.pi / 3 + 0.4
    furn.rod((18.30 + 0.14 * math.cos(a), -56.45 + 0.14 * math.sin(a), F), (18.30 + 0.09 * math.cos(a), -56.45 + 0.09 * math.sin(a), F + 0.44),
             0.018, DARK, caps=False)
furn.stop((18.13, -56.62, F), (18.47, -56.28, F + 0.49))

# ---- 8. The models, the ones that turn, and the sign outside.
shell.make('ar_fh_shell')
tanks.make('ar_fh_tanks')
furn.make('ar_fh_things')
fish_mesh.make('ar_fh_fish')

wheel = Mesh()
for i, (kind, length, z) in enumerate((('goldfish', 0.30, 0.98), ('carp', 0.34, 1.78), ('discus', 0.24, 2.36), ('betta', 0.21, 1.38))):
    a = i * math.pi / 2
    fish(wheel, (cx + 0.34 * math.cos(a), cy + 0.34 * math.sin(a), F + z), math.degrees(a) + 90, length, kind,
         high=0.78 if kind == 'discus' else 0.42, tilt=(6, -4, 3, -7)[i])
# two small ones far out, so that the middle of the model is its axis
for i, kind in enumerate(('neon', 'neon', 'neon', 'neon')):
    a = i * math.pi / 2 + math.pi / 4
    fish(wheel, (cx + 0.40 * math.cos(a), cy + 0.40 * math.sin(a), F + 1.95 + 0.06 * (i % 2)), math.degrees(a) + 90, 0.09, kind, sides=4, fins=False)
turning = wheel.make('ar_fh_wheel', (cx, cy, F + 1.5))
moving.turn(p, turning, 'z', 14)

glass = water.make('ar_fh_water')
glass.flags = 0x4

sign = Mesh()
sign.box((19.74, STREET - 0.035, DOOR_TOP + 0.035), (21.38, STREET, F + 3.08), (40, 52, 66), skip='Y', glow=1.0)
sign.face([(19.77, STREET - 0.037, F + 3.055), (21.35, STREET - 0.037, F + 3.055), (21.35, STREET - 0.037, DOOR_TOP + 0.06),
           (19.77, STREET - 0.037, DOOR_TOP + 0.06)], (0, -1, 0), 'ar_fh_outside', uv=[(0, 0), (1, 0), (1, 1), (0, 1)], glow=0.82)
p.wall_sign([dff.merge(sign.parts())], (0, 0, 0), name='ar_fh_sign')

# ---- 9. The door and the window.
p.door('shop', (19.81, STREET + 0.13, F), 0)
p.opening((DOOR_X[0], STREET, F), (DOOR_X[1], Y0, DOOR_TOP))
sets.window(p, ((WIN_X[0] + WIN_X[1]) / 2, Y0, F), 90, width=WIN_X[1] - WIN_X[0], sill=WIN_Z[0] - F, height=WIN_Z[1] - WIN_Z[0], wall=Y0 - STREET,
            panes=2, frame=(226, 224, 214), drapes='half', cloth=CLOTH, cloth_colour=(196, 204, 214), full_length=True, seed=3)

# ---- 10. The people.
h = life.Home(p)
for name, x, y, z in (('street', 20.56, -61.4, GROUND), ('door', 20.56, -58.6, F), ('hall', 20.45, -57.3, F), ('sink', 18.6, -58.35, F),
                      ('left', 19.0, -57.0, F), ('row', 18.75, -55.4, F), ('mid', 20.55, -55.0, F), ('back', 20.5, -53.4, F),
                      ('corner', 18.6, -53.0, F), ('behind', 22.2, -52.6, F), ('table', 23.25, -52.6, F), ('east', 24.35, -53.4, F),
                      ('seats', 24.35, -57.75, F), ('front', 22.3, -58.2, F)):
    h.point(name, x, y, z)
h.link('street', 'door', 'hall', 'left', 'sink')
h.link('left', 'row', 'mid', 'back', 'corner')
h.link('hall', 'mid')
h.link('row', 'corner')
h.link('back', 'behind', 'table')
h.link('hall', 'front', 'seats', 'east')
h.spot('table', 'table', (23.2, -52.82), (0, -1), 'look', F)
h.spot('button', 'corner', (18.15, -52.75), (-0.6, 0.8), 'look', F)
h.spot('tall', 'mid', (20.6, -55.3), (1, 0), 'look', F)
h.spot('sink', 'sink', (18.63, -58.72), (0, -1), 'wash', F)
h.spot('row', 'row', (18.45, -55.0), (-1, 0), 'stand', F)
h.spot('east', 'east', (24.5, -54.05), (1, 0), 'stand', F)
h.spot('seat', 'seats', (BENCH_X - 0.03, -57.25), (-1, 0), 'sit', F, up=0.02)
h.spot('buckets', 'front', (22.45, -58.55), (0, -1), 'talk', F)
h.away(4.0, -61.8, GROUND)
h.away(38.0, -61.8, GROUND)
# the doctor, the helper, and the people of the hotels who wait with their buckets
h.person(70, 'man', {0: 'out', 7: 'row', 9: 'table', 12: 'tall', 13: 'table', 17: 'east', 20: 'button', 21: 'out'})
h.person(41, 'woman', {0: 'out', 8: 'sink', 10: 'east', 12: 'sink', 14: 'row', 17: 'sink', 19: 'tall', 22: 'out'})
h.person(189, 'man', {0: 'out', 9: 'seat', 13: 'out', 16: 'seat', 21: 'out'})
h.person(15, 'man', {0: 'out', 11: 'buckets', 17: 'out'})

# ---- what must work
p.street = p.world((20.56, -61.6, GROUND + 0.1))[0]
# An occluder of the game, 79 by 18 m, fills this wing of the block and would hide the room.
p.map_lines.append('NoOccluder=1917.53, 653.777, 0.770373')
spot = lambda x, y: p.world((x, y, F + 0.2))[0]
p.goals = {'inside the door': spot(20.5, -58.4), 'at the sink': spot(18.6, -58.6), 'at the west tanks': spot(18.4, -55.6),
           'at the north tanks': spot(19.4, -52.8), 'at Button': spot(18.3, -52.7), 'behind the table': spot(23.2, -52.65),
           'at the east tanks': spot(24.4, -54.0), 'at the bench': spot(24.3, -57.6), 'at the buckets': spot(22.3, -58.9)}
eye = lambda x, y: p.world((x, y, F + 1.65))[0]
EYES = [eye(*q) for q in ((20.56, -59.0), (20.5, -57.2), (18.4, -58.3), (18.6, -55.0), (18.5, -52.9), (20.6, -53.0), (23.0, -52.5),
                          (24.4, -54.5), (24.0, -57.5), (22.4, -58.2), (24.0, -58.9))]

VIEWS = {
    'outside': ((22.4, -68.0, GROUND + 1.8), (22.0, -60.0, GROUND + 1.6), 62),
    'outside_window': ((25.6, -62.4, GROUND + 1.6), (22.6, -56.0, F + 1.0), 75),
    'from_door': ((20.45, -59.2, F + 1.68), (21.0, -53.5, F + 1.05), 88),
    'west_row': ((20.9, -57.9, F + 1.6), (17.6, -54.6, F + 1.0), 72),
    'west_close': ((18.95, -56.9, F + 1.45), (17.5, -56.7, F + 0.95), 80),
    'north_row': ((20.2, -54.6, F + 1.55), (18.4, -51.9, F + 1.0), 72),
    'button': ((18.65, -53.15, F + 1.45), (17.6, -52.0, F + 1.05), 70),
    'tall': ((19.4, -57.3, F + 1.6), (21.9, -55.2, F + 1.45), 82),
    'table': ((21.9, -54.9, F + 1.75), (23.6, -52.6, F + 0.95), 72),
    'medicines': ((23.0, -53.0, F + 1.6), (22.95, -51.7, F + 1.45), 80),
    'east_row': ((22.9, -55.6, F + 1.55), (25.5, -53.7, F + 0.95), 78),
    'waiting': ((21.4, -56.4, F + 1.65), (25.2, -58.6, F + 0.75), 80),
    'buckets': ((22.1, -57.6, F + 1.55), (22.4, -59.75, F + 0.75), 72),
    'sink': ((19.3, -57.3, F + 1.65), (18.2, -59.7, F + 0.95), 80),
    'gap': ((21.65, -56.7, F + 1.5), (21.65, -55.6, F + 0.45), 50),
    'bowl': ((18.15, -52.65, F + 1.25), (17.76, -52.22, F + 0.9), 55),
    'open_buckets': ((22.25, -58.3, F + 0.95), (22.25, -59.6, F + 0.2), 62),
    'jars': ((18.4, -58.5, F + 1.3), (18.2, -59.6, F + 0.9), 80),
    'pond': ((21.9, -58.5, F + 1.55), (23.3, -56.9, F + 0.2), 72),
    'to_door': ((21.6, -53.0, F + 1.75), (20.3, -59.7, F + 0.9), 85),
}
PEOPLE = (('wmosci', (23.2, -52.82), (0, -1)), ('hfyst', (18.63, -58.72), (0, -1)), ('wmyva', (BENCH_X - 0.4, -57.25), (-1, 0)))


def shot(name, size=(1600, 1000), swings=None, people=False):
    import film
    eye_at, target, fov = VIEWS[name]
    extra = [film.person(model, p.world((*xy, F))[0], p.world((xy[0] + d[0], xy[1] + d[1], F + 1.0))[0]) for model, xy, d in PEOPLE] if people else []
    return scene.picture(p.things() + extra, p.world(eye_at)[0], p.world(target)[0], size, fov, swings=swings,
                         textures={'ar_fh_paper0': 1024, 'ar_fh_paper1': 1024, 'ar_fh_paper2': 1024, 'ar_fh_outside': 512, None: 256})


def progress():
    out = Image.new('RGB', (1600, 1500))
    for i, name in enumerate(('from_door', 'west_row', 'tall', 'table', 'waiting', 'outside')):
        out.paste(shot(name).resize((800, 500), Image.LANCZOS), (800 * (i % 2), 500 * (i // 2)))
    return out


def plan():
    z = p.building.position[2]
    return scene.picture(p.things(), p.world((21.5, -55.81, F + 14))[0], p.world((21.5, -55.8, F))[0], (1600, 1500), 48, cut=z + F + 2.3,
                         swings=p, textures=512)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if 'views' in sys.argv:
        for name in sys.argv[sys.argv.index('views') + 1:] or list(VIEWS):
            shot(name).save(os.path.join(OUT, 'view_%s.png' % name))
    elif 'plan' in sys.argv:
        p.save()
        plan().save(os.path.join(OUT, 'plan.png'))
    elif 'progress' in sys.argv:
        progress().save(os.path.join(OUT, 'progress.png'))
    else:
        problems = p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
