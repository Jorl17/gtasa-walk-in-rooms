"""The post office of Las Payasadas: the narrow white shop with a false front on the main street (the western third of the model
des_westrn2_), one window wide. The same woman has run it for thirty years and sleeps behind the counter.

The lobby is at the street: the wall of numbered boxes, the writing island with its pens on chains, the bench and the notice board,
and the corner of the giant chicken. The counter with the brass grille crosses the room, with a way past its right end. Behind it are
the pigeon holes, the sorting table and the parcels that nobody comes for. On the sorting table lies an envelope that has come back
forty times. The back room has the bed, the cooker, the table and the mail bicycle, and the back door.

All positions are in the frame of the building, which is not turned: -y is the street, +x goes to the middle block. Heights are
measured from the floor."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import checks
import cut
import flat
import life
import music
import pictures
import scene
import sets
import txd
from place import Place

p = Place('PostOfficeDesert', 'des_westrn2_', (-227.45, 2716.35), 100200)
building = p.building
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', p.name)

FLOOR = -0.45                                  # 3 cm over the street
HIGH = 2.90
W, E, S, N = -19.78, -14.02, -4.93, 6.73       # inner faces: west, east, front and back
# The front wall follows the painted front: the window, the angled pane, the door set back, and the corner beside it.
OUTLINE = ((W, S), (-16.68, S), (-15.96, -3.93), (-14.82, -3.93), (-14.82, S), (E, S), (E, N), (W, N))
PARTITION = (2.79, 2.91)
WAY = (-16.45, -15.30)                         # the doorway to the back room, along x
DOOR_X, BACK_DOOR_X = -15.405, -17.595         # the middles of the two doors
DOOR_Y, BACK_DOOR_Y = -3.99, 6.79
OPEN_W, OPEN_H = 0.89, 2.07
SIDE_WINDOWS = ((-3.46, -2.41), (-1.49, -0.45), (4.48, 5.52))  # along y, in the west wall
BACK_WINDOW = (-15.70, -14.66)                 # along x
COUNTER = (-0.20, 0.35, -15.05)                # front and back along y, and the right end
TOP = 1.00


# ------------------------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def grain(image, amount, seed):
    a = np.asarray(image.convert('RGB'), float)
    noise = np.random.default_rng(seed).normal(0, amount, a.shape[:2])
    return Image.fromarray(np.clip(a + noise[..., None], 0, 255).astype(np.uint8))


def planks():
    rng = np.random.default_rng(3)
    image = Image.new('RGB', (256, 256))
    d = ImageDraw.Draw(image)
    for i in range(8):
        base = np.array((148, 108, 72)) * rng.uniform(0.85, 1.1)
        d.rectangle((i * 32, 0, i * 32 + 31, 255), fill=tuple(int(c) for c in base))
        for _ in range(7):
            x = i * 32 + rng.integers(3, 29)
            d.line((x, 0, x + rng.integers(-3, 4), 255), fill=tuple(int(c * 0.86) for c in base))
        d.line((i * 32, 0, i * 32, 255), fill=(78, 56, 40), width=2)
        y = int(rng.integers(20, 236))
        d.line((i * 32, y, i * 32 + 31, y), fill=(84, 60, 44), width=2)
    return grain(image, 6, 4)


def beadboard():
    image = Image.new('RGB', (128, 128), (232, 232, 228))
    d = ImageDraw.Draw(image)
    for x in range(0, 128, 16):
        d.line((x, 0, x, 127), fill=(150, 150, 146), width=2)
        d.line((x + 3, 0, x + 3, 127), fill=(252, 252, 248), width=1)
    return grain(image, 4, 5)


def plaster():
    rng = np.random.default_rng(8)
    a = np.full((256, 256), 232.0)
    for cells, strength in ((5, 9), (17, 6), (64, 4)):
        noise = rng.integers(0, 255, (cells, cells), np.uint8)
        a += (np.asarray(Image.fromarray(np.tile(noise, (3, 3))).resize((768, 768), Image.BICUBIC), float)[256:512, 256:512] - 128) / 128 * strength
    return Image.fromarray(np.clip(a + rng.normal(0, 2, a.shape), 0, 255).astype(np.uint8)).convert('RGB')


def kraft():
    rng = np.random.default_rng(21)
    a = 228 + (np.asarray(Image.fromarray(rng.integers(0, 255, (9, 9), np.uint8)).resize((128, 128), Image.BICUBIC), float) - 128) * 0.12
    a += rng.normal(0, 7, a.shape)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGB')


INK, PAPER, RED, BLUE = (36, 30, 28), (232, 224, 200), (156, 36, 30), (32, 52, 110)


def lines(d, box, rows):
    """Centred lines of text in a box. rows: (text, size, colour, font file, distance of its top from the top of the box).
    A line that is too wide gets smaller letters."""
    x, y, w, h = box
    for text, size, ink, name, top in rows:
        while d.textlength(text, font=font(size, name)) > 0.9 * w:
            size -= 1
        face = font(size, name)
        d.text((x + (w - d.textlength(text, font=face)) / 2, y + top), text, font=face, fill=ink)


ATLAS = Image.new('RGB', (1024, 1024), PAPER)
CARDS = {}


def card(name, box, colour, rows, border=None):
    d = ImageDraw.Draw(ATLAS)
    x, y, w, h = box
    d.rectangle((x, y, x + w - 1, y + h - 1), fill=colour)
    if border:
        d.rectangle((x + 6, y + 6, x + w - 7, y + h - 7), outline=border, width=4)
    lines(d, box, rows)
    CARDS[name] = box


card('counter', (0, 0, 1024, 96), (44, 70, 56), [('STAMPS  ·  MONEY ORDERS  ·  PARCELS', 52, (232, 204, 130), 'georgiab', 16)])
card('hours', (0, 96, 256, 192), PAPER, [('OFFICE HOURS', 26, INK, 'arialbd', 18), ('Mon - Fri   9 to 5', 24, INK, 'arial', 68),
                                       ('Saturday   9 to 12', 24, INK, 'arial', 102), ('Sunday   closed', 24, INK, 'arial', 136)], BLUE)
card('rates', (256, 96, 256, 320), PAPER, [('POSTAL RATES', 28, BLUE, 'arialbd', 16), ('from February 1991', 18, INK, 'arial', 50)] +
     [(t, 22, INK, 'arial', 88 + 34 * i) for i, t in enumerate(('Letter, 1 oz ........ 29¢', 'Each extra oz ..... 23¢', 'Post card ............ 19¢',
                                                              'Priority, 2 lb ..... $2.90', 'Money order ....... 75¢',
                                                              'Box, per half year  $9'))], BLUE)
card('lost', (512, 96, 256, 192), (240, 232, 180), [('LOST DOG', 36, INK, 'segoeprb', 10), ('brown, one white ear', 22, BLUE, 'segoepr', 66),
                                                  ('answers to Biscuit', 22, BLUE, 'segoepr', 100), ('tell the Dunlaps', 22, BLUE, 'segoepr', 136)])
card('ride', (768, 96, 256, 192), (224, 236, 240), [('RIDE TO VENTURAS', 26, RED, 'segoeprb', 12), ('Fridays, 7 in the morning', 20, INK, 'segoepr', 66),
                                                  ('split the gas', 22, INK, 'segoepr', 100), ('ask Loretta here', 22, INK, 'segoepr', 136)])
card('cat', (512, 288, 256, 128), (244, 244, 236), [('MISSING since May', 24, INK, 'segoeprb', 10), ('grey cat, "Pepper"', 22, BLUE, 'segoepr', 46),
                                                  ('not friendly', 22, BLUE, 'segoepr', 80)])
card('hay', (768, 288, 256, 128), (232, 214, 190), [('FOR SALE', 30, INK, 'segoeprb', 8), ('chest freezer, works', 22, INK, 'segoepr', 50),
                                                  ('$40, you carry it', 22, INK, 'segoepr', 82)])

# The envelope that has come back forty times. The address is in the handwriting of an old man, the stamps of the returns over it.
card('envelope', (0, 416, 512, 320), (222, 208, 172), [])
d = ImageDraw.Draw(ATLAS)
d.text((18, 430), 'R. Amsel\nBox 17, Las Payasadas', font=font(20, 'segoepr'), fill=BLUE, spacing=2)
d.rectangle((420, 432, 492, 516), fill=(120, 40, 36), outline=(240, 236, 224), width=5)
lines(d, (420, 432, 72, 84), [('29¢', 22, (240, 236, 224), 'georgiab', 28)])
d.text((26, 510), 'Miss June Harlow\n27 Alder Walk\nSan Fierro', font=font(30, 'segoepr'), fill=BLUE, spacing=2)
for k, (x, y, angle) in enumerate(((214, 438, 9), (298, 548, -11), (296, 650, 4))):
    stamp = Image.new('RGBA', (270, 62), (0, 0, 0, 0))
    s = ImageDraw.Draw(stamp)
    s.rectangle((2, 2, 267, 59), outline=(170, 40, 36, 230), width=4)
    lines(s, (0, 0, 270, 62), [('RETURN TO SENDER', 24, (170, 40, 36, 255), 'arialbd', 6), ('NO SUCH PERSON', 22, (170, 40, 36, 255), 'arialbd', 32)])
    stamp = stamp.resize((200, 48), Image.LANCZOS).rotate(angle, Image.BICUBIC, expand=True)
    ATLAS.paste(stamp, (x, y), stamp)
for i in range(40):  # one stroke of the pencil for every time it came back, in fives
    x = 24 + (i // 5) * 34 + (i % 5) * 6
    d.line((x, 696, x + 2, 722), fill=(70, 66, 64), width=2)
    if i % 5 == 4:
        d.line((x - 26, 718, x + 6, 700), fill=(70, 66, 64), width=2)
card('again', (512, 416, 256, 192), (240, 226, 130), [('Amsel letter', 30, INK, 'segoeprb', 14), ('send it again', 30, INK, 'segoepr', 66),
                                                    ('in April.  - L.', 30, INK, 'segoepr', 120)])
card('slot', (768, 416, 256, 192), (176, 140, 70), [('LETTERS', 44, (44, 30, 16), 'georgiab', 22), ('local  ·  out of town', 24, (44, 30, 16), 'georgia', 84)],
     (100, 76, 36))
d.rectangle((808, 546, 984, 566), fill=(26, 20, 14))
card('chicken', (512, 608, 512, 128), (240, 226, 190), [('SEE THE BIG BIRD', 52, RED, 'georgiab', 10), ('postcards 25¢  ·  our chicken $2', 30, INK, 'georgia', 78)], RED)
LABELS = (('Capt. B. Ollander', 'Third Pier, Upper Dry Lake'), ('THE OCCUPANT', 'behind the second windmill'),
          ('Dr. Ines Quill', '1/2 Zero Street, Whetstone'), ('Mr. & Mr. Pomeroy', 'c/o the tall cactus'), ('KEEP WARM', 'FRAGILE - do not sit on it'),
          ('Hold until called for', 'arrived June 1978'))
for i, (who, where) in enumerate(LABELS):
    card('label%d' % i, (256 * (i % 4), 736 + 128 * (i // 4), 256, 128), (238, 232, 214),
         [(who, 28, RED if i == 4 else INK, 'segoeprb', 20), (where, 22, BLUE, 'segoepr', 74)], (90, 80, 70))
card('envelope_plain', (0, 864, 256, 160), (226, 218, 196), [])
d.rectangle((204, 874, 240, 918), fill=(60, 90, 130))
for i, width in enumerate((110, 90, 100)):
    d.line((70, 946 + 24 * i, 70 + width, 946 + 24 * i), fill=(70, 70, 110), width=4)
card('envelope_blue', (256, 864, 256, 160), (178, 196, 214), [])
d.rectangle((460, 874, 496, 918), fill=(150, 60, 50))
for i, width in enumerate((100, 120, 80)):
    d.line((326, 946 + 24 * i, 326 + width, 946 + 24 * i), fill=(50, 50, 80), width=4)
card('spring', (512, 864, 256, 96), (236, 228, 200), [('SEND AGAIN', 34, RED, 'segoeprb', 10)])
card('staff', (768, 864, 256, 96), (44, 70, 56), [('PLEASE WAIT HERE', 26, (232, 204, 130), 'georgiab', 30)])
p.texture('ar_popapers', ATLAS)
SHEETS = {'ar_popapers': ATLAS}


def place_photo(name, eye, target, fov):
    path = os.path.join(OUT, 'tmp', 'photo_' + name + '.png')
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        pictures.photo(eye, target, (512, 384), radius=250, fov=fov, lod=True).save(path)
    return Image.open(path).convert('RGB')


CHICKEN_EAST = place_photo('chicken', (-224, 2632, 70), (-237, 2662, 70.5), 50)
CHICKEN_WEST = place_photo('chicken2', (-262, 2650, 66), (-237, 2662, 70), 55)
TOWN = place_photo('town', (-170, 2600, 110), (-250, 2700, 62), 60)
DAM = place_photo('dam', (-700, 1900, 110), (-800, 2100, 50), 60)
EAR = place_photo('ear2', (-330, 1380, 70), (-320, 1540, 85), 70)
BRIDGE = place_photo('bridge', (-2900, 1350, 90), (-2680, 1600, 90), 60)
CHILIAD = place_photo('chiliad', (-1500, -1100, 200), (-2330, -1640, 350), 55)
BRUJAS = place_photo('brujas', (-640, 2760, 85), (-690, 2700, 62), 65)

PHOTOS = Image.new('RGB', (1024, 1024), (236, 230, 214))
# postcards, each 512 x 340
for i, (photo, words) in enumerate(((CHICKEN_WEST, 'GREETINGS FROM LAS PAYASADAS'), (CHICKEN_EAST, 'HOME OF THE BIG BIRD'),
                                    (TOWN, 'LAS PAYASADAS, S.A.'), (DAM, 'THE SHERMAN DAM'))):
    x, y = 512 * (i % 2), 340 * (i // 2)
    PHOTOS.paste(photo.resize((480, 270), Image.LANCZOS), (x + 16, y + 16))
    lines(ImageDraw.Draw(PHOTOS), (x, y, 512, 340), [(words, 34, RED, 'georgiab', 294)])
    CARDS['postcard%d' % i] = (x, y, 512, 340)
# the poster of the new stamps
poster = Image.new('RGB', (512, 344), (30, 52, 86))
d = ImageDraw.Draw(poster)
lines(d, (0, 0, 512, 60), [('NEW STAMPS  -  SPIRIT OF THE STATE', 28, (240, 224, 170), 'georgiab', 12)])
for i, (photo, words) in enumerate(((CHICKEN_EAST, 'THE BIG BIRD'), (DAM, 'SHERMAN DAM'), (EAR, 'THE BIG EAR'), (BRIDGE, 'GANT BRIDGE'),
                                    (CHILIAD, 'MT. CHILIAD'), (BRUJAS, 'LAS BRUJAS'))):
    x, y = 14 + 166 * (i % 3), 62 + 140 * (i // 3)
    for k in range(13):  # the holes of the perforation
        for q in ((x + k * 12, y), (x + k * 12, y + 130)):
            d.ellipse((q[0] - 4, q[1] - 4, q[0] + 4, q[1] + 4), fill=(236, 230, 214))
    d.rectangle((x, y, x + 150, y + 130), fill=(236, 230, 214))
    crop = photo.crop((96, 20, 416, 250)) if i == 0 else photo
    poster.paste(crop.resize((134, 96), Image.LANCZOS), (x + 8, y + 8))
    lines(d, (x, y, 150, 130), [(words + '  29¢', 13, INK, 'arialbd', 108)])
PHOTOS.paste(poster, (0, 680))
CARDS['poster'] = (0, 680, 512, 344)
calendar = Image.new('RGB', (320, 344), (240, 232, 208))
d = ImageDraw.Draw(calendar)
calendar.paste(TOWN.resize((296, 130), Image.LANCZOS), (12, 10))
lines(d, (0, 0, 320, 344), [('APRIL 1992', 30, RED, 'timesbd', 148)])
for k, day in enumerate('SMTWTFS'):
    lines(d, (14 + 42 * k, 188, 42, 20), [(day, 16, INK, 'arialbd', 0)])
for n in range(30):  # 1 April 1992 was a Wednesday
    week, column = divmod(n + 3, 7)
    lines(d, (14 + 42 * column, 212 + 26 * week, 42, 24), [(str(n + 1), 18, RED if column == 0 else INK, 'arial', 0)])
d.ellipse((14 + 42 * 2 - 2, 208 + 26 * 2, 14 + 42 * 3 + 2, 236 + 26 * 2), outline=(40, 60, 150), width=4)  # the day for the letter
PHOTOS.paste(calendar, (528, 680))
CARDS['calendar'] = (528, 680, 320, 344)
p.texture('ar_pophotos', PHOTOS)
SHEETS['ar_pophotos'] = PHOTOS

# The doors of the boxes: 11 columns and 7 rows of brass doors with a little window, a number and a lock.
COLUMNS, ROWS = 11, 7
OPEN_BOXES = {(1, 4): 'letters', (5, 2): 'letters', (8, 5): 'empty', (3, 1): 'stuffed'}  # (column, row from the top)
boxes = Image.new('RGB', (1024, 512), (86, 62, 34))
d = ImageDraw.Draw(boxes)
rng = np.random.default_rng(17)
CELL_W, CELL_H = 1024 // COLUMNS, 512 // ROWS
for i in range(COLUMNS):
    for j in range(ROWS):
        x, y = i * CELL_W, j * CELL_H
        shade = rng.uniform(0.86, 1.08)
        brass = tuple(int(min(c * shade, 255)) for c in (186, 148, 74))
        d.rectangle((x + 4, y + 3, x + CELL_W - 5, y + CELL_H - 4), fill=brass, outline=(112, 86, 42), width=3)
        if (i, j) in OPEN_BOXES:
            d.rectangle((x + 8, y + 7, x + CELL_W - 9, y + CELL_H - 8), fill=(30, 22, 16))
            continue
        d.rectangle((x + 16, y + 10, x + CELL_W - 18, y + 36), fill=(44, 40, 38), outline=(226, 194, 120), width=2)
        if rng.random() < 0.45:  # mail behind the little window
            dy = int(rng.integers(14, 24))
            d.polygon([(x + 19, y + 34), (x + 19, y + dy + 8), (x + CELL_W - 22, y + dy), (x + CELL_W - 22, y + 34)], fill=(208, 200, 178))
        lines(d, (x, y, CELL_W - 18, CELL_H), [(str(1 + j * COLUMNS + i), 20, (50, 34, 14), 'georgiab', 41)])
        d.ellipse((x + CELL_W - 24, y + 44, x + CELL_W - 12, y + 56), fill=(120, 94, 48), outline=(60, 44, 20))
        d.line((x + CELL_W - 18, y + 46, x + CELL_W - 18, y + 54), fill=(30, 20, 8), width=2)
SHEETS['ar_poboxes'] = grain(boxes, 5, 18)
p.texture('ar_poboxes', SHEETS['ar_poboxes'])

sign = Image.new('RGB', (1024, 256), (40, 58, 92))
d = ImageDraw.Draw(sign)
d.rectangle((12, 12, 1011, 243), outline=(226, 210, 160), width=8)
lines(d, (0, 0, 1024, 256), [('POST OFFICE', 130, (240, 232, 204), 'georgiab', 20), ('LAS PAYASADAS', 58, (226, 210, 160), 'georgiab', 168)])
p.texture('ar_posign', grain(sign, 7, 6))
mailbox = Image.new('RGB', (256, 128), (44, 66, 116))
d = ImageDraw.Draw(mailbox)
lines(d, (0, 0, 256, 128), [('S.A. MAIL', 42, (236, 236, 228), 'arialbd', 14), ('last pickup 4:30', 24, (236, 236, 228), 'arial', 78)])
p.texture('ar_pomailbox', grain(mailbox, 5, 7))

p.texture('ar_pofloor', planks(), plain=True)
p.texture('ar_pobead', beadboard(), plain=True)
p.texture('ar_poplaster', plaster(), plain=True)
p.texture('ar_pokraft', kraft(), plain=True)


def see_through(name, holes, scale):
    """A painted window of the building with its panes cut out, so that our glass is in them. holes: in pixels of a picture that is
    `scale` times as large as the texture."""
    source = txd.image(building.archive, name)
    a = np.dstack([source[..., :3], np.full(source.shape[:2], 255, np.uint8)])
    big = Image.fromarray(a.astype(np.uint8), 'RGBA').resize((source.shape[1] * scale, source.shape[0] * scale), Image.NEAREST)
    d = ImageDraw.Draw(big)
    for box in holes:
        d.rectangle(box, fill=(0, 0, 0, 0))
    return big.resize((256, 256), Image.LANCZOS)


# the boxes in a picture of 512 x 512
p.texture('ar_pofront', see_through('des_creamshopwin', [(x0, y0, x1, y1) for x0, x1 in ((48, 122), (130, 205), (214, 288), (297, 372), (381, 450))
                                                      for y0, y1 in ((30, 71), (80, 120))] + [(82, 170, 418, 412)], 4), plain=True)
p.texture('ar_powin', see_through('des_ntwnwin3', [(x0, y0, x1, y1) for x0, x1 in ((78, 186), (206, 314), (332, 438))
                                                  for y0, y1 in ((54, 148), (160, 252), (280, 368), (382, 470))], 4), plain=True)
PLANKS, BEAD, PLASTER, KRAFT, PAPERS = 'ar_pofloor', 'ar_pobead', 'ar_poplaster', 'ar_pokraft', 'ar_popapers'
WHITE, WOOD, STEEL, DARK = sets.WHITE, sets.WOOD, sets.STEEL, sets.DARK
BRASS = (236, 192, 104)
GREEN, CREAM, OCHRE = (108, 146, 118), (255, 240, 206), (250, 214, 150)


def uv_of(name, atlas=1024):
    x, y, w, h = CARDS[name]
    return (x + 1) / atlas, (y + 1) / atlas, (x + w - 1) / atlas, (y + h - 1) / atlas


shell = sets.Set(p, 'shell', (0, 0, FLOOR), -90, 1)
m = shell.mesh


def paper(centre, facing, width, name, texture=PAPERS, turn=0.0, height=None, light=1.15):
    """A card flat on a wall. facing: the side it looks to, '+x', '-x', '+y' or '-y'. turn: degrees, for notes that hang askew."""
    x, y, w, h = CARDS[name]
    high = height or width * h / w
    n = np.array({'+x': (1, 0, 0), '-x': (-1, 0, 0), '+y': (0, 1, 0), '-y': (0, -1, 0)}[facing], float)
    across = np.cross((0, 0, 1), n)
    a, c = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    right, up = across * a + np.array((0, 0, 1)) * c, np.array((0, 0, 1)) * a - across * c
    q = [np.asarray(centre, float) + right * sx * width / 2 + up * sz * high / 2 for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    u0, v0, u1, v1 = uv_of(name)
    m.face(q, n, texture, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=light)


def lying(centre, width, name, turn=0.0, height=None):
    """A card that lies on a table. turn: degrees; 0 means that its top is at +y."""
    x, y, w, h = CARDS[name]
    high = height or width * h / w
    a, c = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    right, up = np.array((a, c, 0)), np.array((-c, a, 0))
    q = [np.asarray(centre, float) + right * sx * width / 2 + up * sy * high / 2 for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    u0, v0, u1, v1 = uv_of(name)
    m.face(q, (0, 0, 1), PAPERS, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=1.1)


# ----------------------------------------------------------------------------------------------- walls, floor and ceiling
# Holes per side of OUTLINE: (from, to, low, high, depth to the window or the outer face), measured along the side.
HOLES = {
    0: [(-18.86 - W, -16.68 - W, 0.45, 2.56, 0.12)],
    1: [(0.0, 1.232, 0.45, 2.56, 0.12)],
    2: [(DOOR_X - OPEN_W / 2 + 15.96, DOOR_X + OPEN_W / 2 + 15.96, 0.0, OPEN_H, 0.12),
        (DOOR_X - OPEN_W / 2 + 15.96, DOOR_X + OPEN_W / 2 + 15.96, 2.11, 2.54, 0.12)],
    6: [(E - (BACK_WINDOW[1] - 0.08), E - (BACK_WINDOW[0] + 0.08), 0.92, 2.50, 0.13),
        (E - (BACK_DOOR_X + OPEN_W / 2), E - (BACK_DOOR_X - OPEN_W / 2), 0.0, OPEN_H, 0.13)],
    7: [(N - (b - 0.06), N - (a + 0.06), 0.92, 2.50, 0.12) for a, b in SIDE_WINDOWS],
}


def layers(y):
    """Bottom, top, texture and colour of a wall: a painted dado and plaster, in the colours of the room."""
    front = y < PARTITION[0]
    return ((0.0, 0.10, WOOD, (170, 130, 100)), (0.10, 1.00, BEAD, GREEN if front else (190, 160, 130)), (1.00, 1.07, WOOD, (190, 150, 115)),
            (1.07, HIGH, PLASTER, CREAM if front else OCHRE))


for side, (a, b) in enumerate(zip(OUTLINE, OUTLINE[1:] + OUTLINE[:1])):
    a, b = np.array(a, float), np.array(b, float)
    length = np.linalg.norm(b - a)
    along = (b - a) / length
    inward = np.array((-along[1], along[0]))
    holes = HOLES.get(side, [])
    stops = {0.0, length} | {s for h in holes for s in h[:2]}
    if abs(along[1]) > 0.9 and min(a[1], b[1]) < PARTITION[0] < max(a[1], b[1]):
        stops.add(abs(PARTITION[0] - a[1]))
    stops = sorted(stops)
    at = lambda s, z, deep=0.0: (*(a + along * s - inward * deep), z)
    for s, e in zip(stops, stops[1:]):
        here = [h for h in holes if h[0] - 1e-6 <= (s + e) / 2 <= h[1] + 1e-6]
        y = (a + along * (s + e) / 2)[1]
        for low, high, texture, colour in layers(y):
            spans = [(low, high)]
            for h in here:
                spans = [q for z0, z1 in spans for q in ((z0, min(z1, h[2])), (max(z0, h[3]), z1)) if q[1] - q[0] > 0.002]
            for z0, z1 in spans:
                m.face([at(s, z0), at(e, z0), at(e, z1), at(s, z1)], (*inward, 0), texture, colour, tile=1.6 if texture == PLASTER else 0.8,
                       light=1.0 if abs(inward[1]) > 0.5 else 0.93)
        if min(abs(along[0]), abs(along[1])) < 0.01:  # collision, except in the doorways
            floor_to = OPEN_H if any(h[2] == 0.0 for h in here) else 0.0
            q0, q1 = np.array(at(s, floor_to)), np.array(at(e, HIGH, 0.05))
            m.solid(np.minimum(q0, q1), np.maximum(q0, q1))
    for s, e, z0, z1, deep in holes if side > 1 else ():  # the four sides of each hole, up to the window or the outer face
        paint = dict(texture=WOOD, colour=(208, 176, 140))
        m.face([at(s, z0), at(s, z0, deep), at(s, z1, deep), at(s, z1)], (*along, 0), **paint)
        m.face([at(e, z0), at(e, z0, deep), at(e, z1, deep), at(e, z1)], (*-along, 0), **paint)
        m.face([at(s, z1), at(e, z1), at(e, z1, deep), at(s, z1, deep)], (0, 0, -1), **paint)
        m.face([at(s, z0), at(e, z0), at(e, z0, deep), at(s, z0, deep)], (0, 0, 1), **paint)
        if z0:  # a sill board
            m.face([at(s, z0 + 0.004, -0.04), at(e, z0 + 0.004, -0.04), at(e, z0 + 0.004), at(s, z0 + 0.004)], (0, 0, 1), **paint)
            m.face([at(s, z0 - 0.016, -0.04), at(e, z0 - 0.016, -0.04), at(e, z0 - 0.016), at(s, z0 - 0.016)], (0, 0, -1), **paint)
            m.face([at(s, z0 - 0.016, -0.04), at(e, z0 - 0.016, -0.04), at(e, z0 + 0.004, -0.04), at(s, z0 + 0.004, -0.04)], (*inward, 0), **paint)
            m.face([at(s, z0 - 0.03, -0.04), at(e, z0 - 0.03, -0.04), at(e, z0 + 0.004, -0.04), at(s, z0 + 0.004, -0.04)], (*inward, 0), **paint)

# The bay window has two panes at an angle, so its sill and its head go from the wall of the room to the painted front.
INNER = ((-18.86, S), (-16.68, S), (-15.96, -3.93))
OUTER = ((-18.86, -5.05), (-16.63, -5.05), (-15.91, -4.05))
paint = dict(texture=WOOD, colour=(208, 176, 140))
for i in range(2):
    for z, up in ((0.45, 1), (2.56, -1)):
        m.face([(*INNER[i], z), (*INNER[i + 1], z), (*OUTER[i + 1], z), (*OUTER[i], z)], (0, 0, up), **paint)
for i, normal in ((0, (1, 0, 0)), (2, (-1, -0.2, 0))):
    m.face([(*INNER[i], 0.45), (*OUTER[i], 0.45), (*OUTER[i], 2.56), (*INNER[i], 2.56)], normal, **paint)

# floor and ceiling in convex pieces, with the two thresholds
PIECES = [((W, -3.93), (E, -3.93), (E, N), (W, N)), ((W, S), (-16.68, S), (-15.96, -3.93), (W, -3.93)),
          ((-14.82, S), (E, S), (E, -3.93), (-14.82, -3.93))]
for piece in PIECES:
    m.face([(x, y, 0) for x, y in piece], (0, 0, 1), PLANKS, (255, 244, 230), tile=1.5)
    m.face([(x, y, HIGH) for x, y in piece], (0, 0, -1), BEAD, (246, 236, 214), tile=1.0, light=1.0)
for x, y0, y1 in ((DOOR_X, DOOR_Y - 0.06, -3.93), (BACK_DOOR_X, N, BACK_DOOR_Y + 0.07)):
    m.face([(x - OPEN_W / 2, y0, 0.001), (x + OPEN_W / 2, y0, 0.001), (x + OPEN_W / 2, y1, 0.001), (x - OPEN_W / 2, y1, 0.001)], (0, 0, 1), WOOD)
    m.solid((x - OPEN_W / 2, y0, -0.12), (x + OPEN_W / 2, y1, 0.0))
m.solid((W, S, -0.15), (E, N, 0.0))

# the partition with its doorway, and a curtain that is pushed to one side
for y, normal in ((PARTITION[0], -1), (PARTITION[1], 1)):
    for x0, x1, z_from in ((W, WAY[0], 0.0), (WAY[1], E, 0.0), (WAY[0], WAY[1], 2.20)):
        for low, high, texture, colour in layers(PARTITION[0] - 1 if normal < 0 else PARTITION[1] + 1):
            z0 = max(low, z_from)
            if high - z0 > 0.002:
                m.face([(x0, y, z0), (x1, y, z0), (x1, y, high), (x0, y, high)], (0, normal, 0), texture, colour, tile=1.6 if texture == PLASTER else 0.8)
for x, normal in ((WAY[0], 1), (WAY[1], -1)):
    m.face([(x, PARTITION[0], 0), (x, PARTITION[1], 0), (x, PARTITION[1], 2.20), (x, PARTITION[0], 2.20)], (normal, 0, 0), WOOD, (190, 150, 115))
m.face([(WAY[0], PARTITION[0], 2.20), (WAY[1], PARTITION[0], 2.20), (WAY[1], PARTITION[1], 2.20), (WAY[0], PARTITION[1], 2.20)], (0, 0, -1), WOOD)
m.solid((W, PARTITION[0], 0), (WAY[0], PARTITION[1], HIGH))
m.solid((WAY[1], PARTITION[0], 0), (E, PARTITION[1], HIGH))
m.solid((WAY[0], PARTITION[0], 2.20), (WAY[1], PARTITION[1], HIGH))
m.rod((WAY[0] - 0.08, PARTITION[0] - 0.05, 2.18), (WAY[1] + 0.08, PARTITION[0] - 0.05, 2.18), 0.016, STEEL, BRASS, sides=6)
for k in range(7):  # the folds of the curtain at the left
    x0, x1 = WAY[0] - 0.02 + k * 0.035, WAY[0] - 0.02 + (k + 1) * 0.035
    y0, y1 = (PARTITION[0] - 0.03, PARTITION[0] - 0.075) if k % 2 else (PARTITION[0] - 0.075, PARTITION[0] - 0.03)
    for normal in ((0, -1, 0), (0, 1, 0)):
        m.face([(x0, y0, 0.06), (x1, y1, 0.06), (x1, y1, 2.16), (x0, y0, 2.16)], normal, PLASTER, (150, 56, 48), light=1.0 if k % 2 else 0.8)

# ------------------------------------------------------------------------------------------------------------------ the counter
CF, CB, CX = COUNTER
m.box((W, CF + 0.04, 0.10), (CX, CB, TOP - 0.05), BEAD, GREEN, skip='xz', tile=0.8)
m.box((W, CF + 0.08, 0.0), (CX - 0.04, CB - 0.04, 0.10), WOOD, (90, 66, 50), skip='xzZ')
m.box((W, CF - 0.03, TOP - 0.05), (CX + 0.03, CB + 0.03, TOP), WOOD, (236, 196, 150), skip='x', tile=1.2)
for x in np.arange(W + 0.02, CX, 0.94):
    m.box((x, CF + 0.02, 0.10), (min(x + 0.07, CX), CF + 0.04, TOP - 0.05), WOOD, (170, 126, 92), skip='Y')
m.solid((W, CF, 0), (CX, CB, 1.98))
paper((-16.2, CF + 0.015, 0.62), '-y', 0.55, 'staff')
# the grille: thin brass bars, a window where mail goes over, and the board over it
GY = CF + 0.06
WICKET = (-16.50, -15.90, 1.44)  # from, to, height of its top
for x in np.arange(W + 0.10, CX - 0.02, 0.10):
    low = WICKET[2] if WICKET[0] < x < WICKET[1] else TOP
    m.rod((x, GY, low), (x, GY, 1.96), 0.008, STEEL, BRASS, sides=4, caps=False)
for x0, x1, z in ((W, CX, 1.78), (W, WICKET[0], 1.30), (WICKET[1], CX, 1.30), (WICKET[0], WICKET[1], WICKET[2])):
    m.box((x0, GY - 0.012, z - 0.012), (x1, GY + 0.012, z + 0.012), STEEL, BRASS)
for x in (WICKET[0], WICKET[1]):
    m.box((x - 0.018, GY - 0.018, TOP), (x + 0.018, GY + 0.018, WICKET[2]), STEEL, BRASS)
for x in (W + 0.035, CX - 0.035):
    m.box((x - 0.035, GY - 0.035, TOP), (x + 0.035, GY + 0.035, 2.20), WOOD, (170, 126, 92))
m.box((W, GY - 0.04, 1.96), (CX, GY + 0.04, 2.20), WOOD, (170, 126, 92), skip='x')
paper((-17.4, GY - 0.043, 2.08), '-y', 2.35, 'counter', height=0.21)
paper((-18.75, GY - 0.02, 1.54), '-y', 0.34, 'hours')
paper((-17.75, GY - 0.02, 1.50), '-y', 0.34, 'rates')
for x, z, high in ((-18.75, 1.54, 0.255), (-17.75, 1.50, 0.425)):  # their cardboard, as she sees it
    m.face([(x - 0.17, GY - 0.018, z - high / 2), (x + 0.17, GY - 0.018, z - high / 2), (x + 0.17, GY - 0.018, z + high / 2),
            (x - 0.17, GY - 0.018, z + high / 2)], (0, 1, 0), KRAFT, (190, 150, 110))
# the flap of the counter stands open against its end
m.box((CX - 0.01, CF + 0.02, TOP), (CX + 0.025, CB - 0.02, TOP + 0.78), WOOD, (236, 196, 150))


def cylinder(x, y, z, radius, high, texture=STEEL, colour=(255, 255, 255), sides=8, end=None):
    m.rod((x, y, z), (x, y, z + high), radius, texture, colour, sides=sides, end_radius=end)


# the letter scales: a beam on a post with two pans, and brass weights
SX = -17.05
m.box((SX - 0.20, 0.03, TOP), (SX + 0.20, 0.23, TOP + 0.035), WOOD, (150, 100, 70))
cylinder(SX, 0.13, TOP + 0.035, 0.014, 0.27, colour=BRASS)
m.box((SX - 0.19, 0.122, TOP + 0.296), (SX + 0.19, 0.138, TOP + 0.310), STEEL, BRASS)
for dx, z in ((-0.18, 0.13), (0.18, 0.17)):
    for dy in (-0.05, 0.05):
        m.rod((SX + dx, 0.13, TOP + 0.30), (SX + dx, 0.13 + dy, TOP + z), 0.003, STEEL, BRASS, sides=3, caps=False)
    cylinder(SX + dx, 0.13, TOP + z - 0.015, 0.07, 0.015, colour=BRASS, sides=10, end=0.085)
for k, r in enumerate((0.026, 0.021, 0.016)):
    cylinder(SX - 0.07 + k * 0.065, 0.02, TOP + 0.035, r, r * 1.6, colour=BRASS)
lying((SX - 0.18, 0.13, TOP + 0.134), 0.12, 'envelope_plain', 20)
# rubber stamps on a round rack, the ink pad and a bell
RX = -18.45
cylinder(RX, 0.14, TOP, 0.11, 0.02, WOOD, (140, 96, 66), 10)
cylinder(RX, 0.14, TOP + 0.02, 0.012, 0.16, WOOD, (170, 120, 85))
cylinder(RX, 0.14, TOP + 0.17, 0.085, 0.012, WOOD, (170, 120, 85), 10)
for k in range(6):
    a = k * math.pi / 3
    x, y = RX + 0.066 * math.cos(a), 0.14 + 0.066 * math.sin(a)
    cylinder(x, y, TOP + 0.10, 0.022, 0.035, STEEL, (60, 50, 50), 6)
    cylinder(x, y, TOP + 0.135, 0.009, 0.075, WOOD, (210, 150, 100), 6)
    cylinder(x, y, TOP + 0.21, 0.017, 0.022, WOOD, (210, 150, 100), 6, end=0.008)
m.box((-18.20, 0.06, TOP), (-18.02, 0.18, TOP + 0.022), STEEL, (120, 120, 130))
m.box((-18.185, 0.072, TOP + 0.022), (-18.035, 0.168, TOP + 0.025), WHITE, (110, 40, 120))
cylinder(-16.75, -0.08, TOP, 0.055, 0.035, STEEL, BRASS, 10, end=0.02)
cylinder(-16.75, -0.08, TOP + 0.035, 0.008, 0.02, STEEL, (60, 60, 60), 6)
for k in range(3):  # letters that wait at the window
    lying((-16.2 + 0.01 * k, 0.12, TOP + 0.004 + 0.006 * k), 0.22, 'envelope_plain' if k != 1 else 'envelope_blue', 8 - 11 * k)


# ------------------------------------------------------------------------------------------------------- the wall of the boxes
BY0, BY1, BZ0, BZ1, BD = -3.20, -0.45, 0.58, 1.98, 0.16
BX = E - BD
CW, CH = (BY1 - BY0) / COLUMNS, (BZ1 - BZ0) / ROWS
m.box((BX, BY0 - 0.06, BZ0 - 0.06), (E, BY1 + 0.06, BZ0), WOOD, (170, 126, 92), skip='X')
m.box((BX - 0.02, BY0 - 0.06, BZ1), (E, BY1 + 0.06, BZ1 + 0.08), WOOD, (170, 126, 92), skip='X')
for y0, y1 in ((BY0 - 0.06, BY0), (BY1, BY1 + 0.06)):
    m.box((BX, y0, BZ0), (E, y1, BZ1), WOOD, (170, 126, 92), skip='XzZ')
# seen from the room, the columns count from the left, which is +y
m.face([(BX, BY1, BZ0), (BX, BY0, BZ0), (BX, BY0, BZ1), (BX, BY1, BZ1)], (-1, 0, 0), 'ar_poboxes',
       uv=[(0, CELL_H * ROWS / 512), (CELL_W * COLUMNS / 1024, CELL_H * ROWS / 512), (CELL_W * COLUMNS / 1024, 0), (0, 0)], light=1.1)
m.solid((BX - 0.02, BY0 - 0.06, BZ0 - 0.06), (E, BY1 + 0.06, BZ1 + 0.08))
m.box((BX, BY0 - 0.06, 0.10), (E, BY1 + 0.06, BZ0 - 0.06), BEAD, GREEN, skip='XzZ')
m.solid((BX, BY0 - 0.06, 0), (E, BY1 + 0.06, BZ0 - 0.06))
rng = np.random.default_rng(31)
for (column, row), what in OPEN_BOXES.items():
    y1 = BY1 - column * CW  # the left edge as the room sees it
    y0, z0, z1 = y1 - CW, BZ1 - (row + 1) * CH, BZ1 - row * CH
    # the little door, swung out on its hinge at the left
    a = math.radians(70)
    tip = np.array((BX - math.sin(a) * (CW - 0.03), y1 - 0.015 - math.cos(a) * (CW - 0.03)))
    q = [(BX - 0.004, y1 - 0.015, z0 + 0.015), (tip[0], tip[1], z0 + 0.015), (tip[0], tip[1], z1 - 0.015), (BX - 0.004, y1 - 0.015, z1 - 0.015)]
    for normal in ((-math.cos(a), math.sin(a), 0), (math.cos(a), -math.sin(a), 0)):
        m.face(q, normal, STEEL, BRASS, light=1.1)
    count = {'letters': 3, 'empty': 0, 'stuffed': 11}[what]
    for k in range(count):
        long = 0.05 + (0.09 if what == 'stuffed' else 0.04) * rng.random()
        z = z0 + 0.025 + k * (z1 - z0 - 0.05) / max(count, 1)
        yc, lean = (y0 + y1) / 2 + rng.uniform(-0.02, 0.02), rng.uniform(-0.03, 0.03)
        u0, v0, u1, v1 = uv_of('envelope_plain' if k % 3 else 'envelope_blue')
        q = [(BX, yc - 0.085, z), (BX - long, yc - 0.085 + lean, z - 0.012), (BX - long, yc + 0.085 + lean, z - 0.004), (BX, yc + 0.085, z + 0.008)]
        m.face(q, (0, 0, 1), PAPERS, uv=[(u1, v0), (u1, v1), (u0, v1), (u0, v0)], light=1.15)
        m.face(q, (0, 0, -1), WHITE, (214, 208, 190))
paper((E - 0.012, -3.55, 1.55), '-x', 0.40, 'slot')
paper((E - 0.012, 0.0, 1.45), '-x', 0.34, 'lost', turn=-3)


# ---------------------------------------------------------------------------------------------- the writing island of the lobby
IX, IY = -17.25, -2.35
for x in (IX - 0.56, IX + 0.50):
    for y in (IY - 0.27, IY + 0.21):
        m.box((x, y, 0), (x + 0.06, y + 0.06, 1.0), WOOD, (170, 126, 92), skip='zZ')
m.box((IX - 0.60, IY - 0.32, 1.00), (IX + 0.60, IY + 0.32, 1.05), WOOD, (236, 196, 150))
m.box((IX - 0.54, IY - 0.26, 0.30), (IX + 0.54, IY + 0.26, 0.33), WOOD, (210, 170, 130))
m.box((IX - 0.55, IY - 0.015, 1.05), (IX + 0.55, IY + 0.015, 1.22), WOOD, (170, 126, 92))  # the rail in the middle with the forms
m.solid((IX - 0.60, IY - 0.32, 0), (IX + 0.60, IY + 0.32, 1.06))
for side in (-1, 1):
    for dx in (-0.30, 0.30):
        m.box((IX + dx - 0.13, IY + side * 0.06 - 0.02, 1.05), (IX + dx + 0.13, IY + side * 0.06 + 0.02, 1.053), WHITE, (60, 80, 60))  # blotter
        lying((IX + dx - 0.05, IY + side * 0.18, 1.056), 0.17, 'envelope_plain' if dx < 0 else 'envelope_blue', 180 * (side > 0) + 9 * side)
        # a pen and its chain to the rail
        a, b = np.array((IX + dx + 0.07, IY + side * 0.22, 1.064)), np.array((IX + dx + 0.19, IY + side * 0.17, 1.064))
        m.rod(a, b, 0.008, STEEL, (50, 50, 60), sides=5)
        hang = [b, np.array((IX + dx + 0.21, IY + side * 0.11, 1.056)), np.array((IX + dx + 0.16, IY + side * 0.06, 1.058)),
                np.array((IX + dx + 0.14, IY + side * 0.015, 1.14))]
        for q, r in zip(hang, hang[1:]):
            m.rod(q, r, 0.0035, STEEL, (200, 200, 205), sides=3, caps=False)
    for dx in (-0.06, 0.03):  # blank forms that stand against the rail
        m.box((IX + dx - 0.04, IY + side * 0.02 - 0.012, 1.05), (IX + dx + 0.045, IY + side * 0.02 + 0.012, 1.17), WHITE,
              (244, 236, 200) if dx < 0 else (200, 216, 232), skip='z')
# the waste paper basket
cylinder(IX + 0.70, IY + 0.18, 0, 0.09, 0.30, STEEL, (110, 100, 80), 10, end=0.12)
m.solid((IX + 0.60, IY + 0.08, 0), (IX + 0.80, IY + 0.28, 0.30))


# ------------------------------------------------------------------------------------- the bench and the notice board, west wall
def bench(y0, y1):
    for y in (y0 + 0.02, y1 - 0.09):
        m.box((W + 0.02, y, 0), (W + 0.09, y + 0.07, 0.85), WOOD, (150, 108, 78), skip='z')
        m.box((W + 0.38, y, 0), (W + 0.45, y + 0.07, 0.43), WOOD, (150, 108, 78), skip='z')
    for k in range(4):
        m.box((W + 0.06 + k * 0.103, y0, 0.43), (W + 0.15 + k * 0.103, y1, 0.465), WOOD, (222, 180, 132))
    for z in (0.60, 0.74):
        m.box((W + 0.03, y0, z), (W + 0.06, y1, z + 0.10), WOOD, (222, 180, 132))
    m.solid((W, y0, 0), (W + 0.46, y1, 0.46))
    m.solid((W, y0, 0.46), (W + 0.10, y1, 0.85))


bench(-3.50, -2.35)
# the board of cork between the windows
m.box((W, -2.36, 1.04), (W + 0.025, -1.54, 2.08), WOOD, (150, 108, 78), skip='x')
m.box((W + 0.025, -2.32, 1.08), (W + 0.03, -1.58, 2.04), KRAFT, (200, 150, 100), skip='x')
for name, y, z, wide, turn in (('ride', -2.11, 1.86, 0.34, 4), ('cat', -1.77, 1.90, 0.27, -5), ('hay', -2.12, 1.55, 0.31, -4),
                               ('lost', -1.77, 1.56, 0.30, 3), ('postcard2', -1.95, 1.26, 0.36, -2)):
    paper((W + 0.034, y, z), '+x', wide, name, turn=turn, texture='ar_pophotos' if 'postcard' in name else PAPERS)
    m.rod((W + 0.03, y, z + 0.075), (W + 0.05, y, z + 0.075), 0.011, STEEL, (200, 60, 50), sides=6)


# ------------------------------------------------------------------------------------------------- the corner of the big bird
def chicken_parts():
    """The giant chicken of the town without its stone base, as a model of this place with its textures."""
    thing = next(t for t in scene.around(-237, 2662.8, 3) if t.name == 'des_cockbody')
    out = []
    for q in thing.parts:
        q = q.keep([i for i in range(len(q.t)) if not q.texture(i).startswith('vgs_')])
        out.append((q.v, q.t, q.uv, q.mat, [m_['texture'] for m_ in q.materials]))
    for name in {n for q in out for n in q[4]}:
        p.texture(name, like=(thing.archive, name))
    return out


BIRD = chicken_parts()
LOW_BIRD = min(v[:, 2].min() for v, *_ in BIRD)
TALL = max(v[:, 2].max() for v, *_ in BIRD) - LOW_BIRD


def chicken(at, high, turn):
    """A souvenir chicken. at: the middle of its foot. turn: degrees; 0 looks as the big one does."""
    a = math.radians(turn)
    rows = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
    k = high / TALL
    for v, t, uv, mat, names in BIRD:
        q = (v - (0, 0, LOW_BIRD)) * k @ rows + at
        for tri, which in zip(t, mat):
            n = np.cross(q[tri[1]] - q[tri[0]], q[tri[2]] - q[tri[0]])
            if np.linalg.norm(n) > 1e-9:
                m.face(q[tri], n, names[which], uv=uv[tri], light=1.1)


# shelves of souvenirs on the west wall, in the corner by the window
m.box((W, -4.88, 0.0), (W + 0.34, -3.62, 0.75), BEAD, (190, 80, 60), skip='xz')
m.box((W, -4.90, 0.75), (W + 0.36, -3.60, 0.79), WOOD, (222, 180, 132), skip='x')
for z in (1.17, 1.52):
    m.box((W, -4.86, z), (W + 0.22, -3.64, z + 0.03), WOOD, (222, 180, 132), skip='x')
m.solid((W, -4.90, 0), (W + 0.36, -3.60, 0.79))
chicken((W + 0.20, -4.25, 0.82), 0.36, 90)
m.box((W + 0.08, -4.38, 0.79), (W + 0.32, -4.12, 0.82), WOOD, (150, 108, 78))
for y in (-4.68, -4.46, -4.02, -3.80):
    m.box((W + 0.05, y - 0.055, 1.20), (W + 0.17, y + 0.055, 1.215), WOOD, (150, 108, 78))
    chicken((W + 0.11, y, 1.215), 0.17, 90)
for k, y in enumerate((-4.62, -4.25, -3.88)):
    paper((W + 0.05, y, 1.67), '+x', 0.28, 'postcard%d' % (k % 3), texture='ar_pophotos')
for k, (dy, colour) in enumerate(((-4.72, (180, 60, 50)), (-4.55, (70, 120, 170)), (-3.95, (190, 150, 60)), (-3.78, (180, 60, 50)))):
    cylinder(W + 0.17, dy, 0.79, 0.04, 0.095, WHITE, colour, 10)  # mugs
paper((W + 0.012, -4.25, 2.02), '+x', 0.92, 'chicken')
# The spinner with postcards in the nook beside the door.
PX, PY = -14.42, -4.55
cylinder(PX, PY, 0, 0.16, 0.03, STEEL, DARK, 10)
cylinder(PX, PY, 0.03, 0.015, 1.55, STEEL, (170, 170, 175))
for level, z in enumerate((0.72, 1.00, 1.28, 1.56)):
    cylinder(PX, PY, z - 0.10, 0.12, 0.012, STEEL, (170, 170, 175), 8)
    for k in range(4):
        a = math.radians(90 * k + 20)
        n = np.array((math.cos(a), math.sin(a), 0))
        across = np.cross((0, 0, 1), n)
        c = np.array((PX, PY, z)) + n * 0.125
        u0, v0, u1, v1 = uv_of('postcard%d' % ((k + level) % 4))
        m.face([c - across * 0.09 - (0, 0, 0.065), c + across * 0.09 - (0, 0, 0.065), c + across * 0.09 + (0, 0, 0.065),
                c - across * 0.09 + (0, 0, 0.065)], n, 'ar_pophotos', uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=1.15)
m.solid((PX - 0.2, PY - 0.2, 0), (PX + 0.2, PY + 0.2, 1.65))
# the poster of the new stamps on the front wall beside it
paper((-14.42, S + 0.012, 2.12), '+y', 0.72, 'poster', texture='ar_pophotos')


# ---------------------------------------------------------------------------------------------------- sacks and floor scale
def sack(x, y, high=0.62, radius=0.21, colour=(176, 152, 108), lean=(0.0, 0.0)):
    """A canvas sack with a tied neck."""
    top = np.array((x + lean[0], y + lean[1], high))
    m.rod((x, y, 0), (x, y, high * 0.3), radius * 0.86, PLASTER, colour, sides=9, end_radius=radius)
    m.rod((x, y, high * 0.3), tuple(top - (0, 0, high * 0.22)), radius, PLASTER, colour, sides=9, end_radius=radius * 0.72)
    m.rod(tuple(top - (0, 0, high * 0.22)), tuple(top), radius * 0.72, PLASTER, colour, sides=9, end_radius=0.05)
    m.rod(tuple(top), tuple(top + (0, 0, 0.03)), 0.05, WOOD, (120, 90, 60), sides=7)
    m.rod(tuple(top + (0, 0, 0.03)), tuple(top + (0, 0, 0.10)), 0.045, PLASTER, colour, sides=7, caps=False, end_radius=0.085, inside=True)
    m.solid((x - radius, y - radius, 0), (x + radius, y + radius, high))


sack(W + 0.30, -0.55, 0.66)
sack(W + 0.72, -0.52, 0.50, 0.18, (150, 140, 112))
# a scale for parcels: a platform and a post with a dial
m.box((-18.45, -0.75, 0.0), (-17.95, -0.28, 0.09), STEEL, (96, 120, 104))
m.box((-18.40, -0.70, 0.09), (-18.00, -0.34, 0.10), STEEL, (150, 150, 155))
m.box((-18.06, -0.34, 0.09), (-18.00, -0.28, 1.05), STEEL, (96, 120, 104))
m.rod((-18.03, -0.36, 1.10), (-18.03, -0.29, 1.10), 0.11, STEEL, (96, 120, 104), sides=12)
ring = [(-18.03 + 0.088 * math.cos(a), -0.362, 1.10 + 0.088 * math.sin(a)) for a in np.arange(12) * math.pi / 6]
m.face(ring, (0, -1, 0), WHITE, (246, 242, 228), light=1.1)
m.rod((-18.03, -0.366, 1.10), (-17.98, -0.366, 1.155), 0.004, STEEL, (160, 30, 30), sides=3)
m.solid((-18.45, -0.75, 0), (-17.95, -0.28, 0.10))


# ------------------------------------------------------------------------------------------------ parcels, and behind the counter
def label(centre, facing, width, number):
    paper(centre, facing, width, 'label%d' % number)


def parcel(x0, y0, z0, dx, dy, dz, colour=(214, 176, 128), string=True):
    m.box((x0, y0, z0), (x0 + dx, y0 + dy, z0 + dz), KRAFT, colour, tile=0.6)
    if string:
        for low, high in (((x0 - 0.004, y0 + dy / 2 - 0.006, z0 + 0.001), (x0 + dx + 0.004, y0 + dy / 2 + 0.006, z0 + dz + 0.004)),
                          ((x0 + dx / 2 - 0.006, y0 - 0.004, z0 + 0.001), (x0 + dx / 2 + 0.006, y0 + dy + 0.004, z0 + dz + 0.004))):
            m.box(low, high, WHITE, (170, 140, 100), skip='z')


# the rack of parcels on the east wall behind the counter
RY0, RY1 = 0.98, 2.62
for y in (RY0, (RY0 + RY1) / 2, RY1 - 0.04):
    for x in (E - 0.50, E - 0.05):
        m.box((x, y, 0), (x + 0.04, y + 0.04, 2.05), STEEL, (110, 114, 110), skip='z')
for z in (0.18, 0.78, 1.38, 2.0):
    m.box((E - 0.50, RY0, z), (E - 0.01, RY1, z + 0.025), WOOD, (190, 150, 115))
m.solid((E - 0.50, RY0, 0), (E, RY1, 2.05))
PX0 = E - 0.47
parcel(PX0, 1.04, 0.205, 0.42, 0.34, 0.34)
parcel(PX0 + 0.04, 1.44, 0.205, 0.38, 0.22, 0.46, (190, 160, 120))
parcel(PX0, 1.72, 0.205, 0.40, 0.72, 0.22, (222, 186, 140))

parcel(PX0, 1.72, 1.405, 0.40, 0.34, 0.30, (188, 150, 110))
parcel(PX0 + 0.05, 2.16, 1.405, 0.30, 0.34, 0.14)
label((PX0 - 0.006, 1.21, 0.36), '-x', 0.24, 0)
label((PX0 + 0.04 - 0.006, 1.55, 0.45), '-x', 0.20, 5)
# a tube, a cone, a thing with three sides and a ball
m.rod((E - 0.30, 1.02, 1.49), (E - 0.22, 1.66, 1.49), 0.075, KRAFT, (206, 168, 122), sides=10)
m.rod((E - 0.27, 1.55, 0.805), (E - 0.27, 1.55, 1.32), 0.17, KRAFT, (224, 190, 146), sides=10, end_radius=0.015)
label((E - 0.445, 1.55, 0.98), '-x', 0.17, 2)
for y0 in (1.90,):
    a, b, c = (E - 0.44, y0, 0.805), (E - 0.08, y0, 0.805), (E - 0.26, y0, 1.17)
    d_, e_, f_ = [(q[0], y0 + 0.55, q[2]) for q in (a, b, c)]
    for quad, normal in (((a, d_, f_, c), (-1, 0, 0.5)), ((b, e_, f_, c), (1, 0, 0.5))):
        m.face(quad, normal, KRAFT, (200, 160, 110), tile=0.6)
    m.face((a, b, c), (0, -1, 0), KRAFT, (200, 160, 110), tile=0.6)
    m.face((d_, e_, f_), (0, 1, 0), KRAFT, (200, 160, 110), tile=0.6)
label((E - 0.455, 2.18, 0.94), '-x', 0.20, 3)
for z0, z1, r0, r1 in ((0.0, 0.07, 0.08, 0.17), (0.07, 0.20, 0.17, 0.17), (0.20, 0.27, 0.17, 0.08)):
    m.rod((E - 0.27, 1.17, 0.805 + z0), (E - 0.27, 1.17, 0.805 + z1), r0, KRAFT, (196, 150, 104), sides=10, caps=r1 < r0, end_radius=r1)  # the top part closes the ball
# the long parcel stands beside the rack, and the egg waits in a crate under a blanket
m.box((E - 0.16, 2.66, 0.0), (E - 0.06, 2.77, 2.30), KRAFT, (214, 180, 136), tile=0.6)
label((E - 0.165, 2.715, 1.25), '-x', 0.10, 1)
for z in (0.5, 1.6):
    m.box((E - 0.164, 2.656, z), (E - 0.056, 2.774, z + 0.012), WHITE, (170, 140, 100))
m.solid((E - 0.17, 2.65, 0), (E - 0.05, 2.78, 2.3))
EX, EY = -18.95, 2.38
m.box((EX - 0.30, EY - 0.28, 0), (EX + 0.30, EY + 0.28, 0.26), WOOD, (200, 160, 120))
m.box((EX - 0.27, EY - 0.25, 0.26), (EX + 0.27, EY + 0.25, 0.30), PLASTER, (170, 70, 60))
for (z0, r0), (z1, r1) in zip(((0.28, 0.13), (0.36, 0.215), (0.50, 0.225), (0.64, 0.17), (0.73, 0.095)),
                              ((0.36, 0.215), (0.50, 0.225), (0.64, 0.17), (0.73, 0.095), (0.775, 0.012))):
    m.rod((EX, EY, z0), (EX, EY, z1), r0, KRAFT, (236, 214, 180), sides=12, caps=False, end_radius=r1)
paper((EX + 0.305, EY, 0.14), '+x', 0.40, 'label4')
m.solid((EX - 0.30, EY - 0.28, 0), (EX + 0.30, EY + 0.28, 0.78))

# the pigeon holes on the west wall, over a narrow shelf
HY0, HY1, HZ0, HZ1 = 0.50, 2.05, 0.92, 2.06
m.box((W, HY0, 0.86), (W + 0.42, HY1, HZ0), WOOD, (222, 180, 132), skip='x')
m.box((W, HY0, HZ0), (W + 0.01, HY1, HZ1), WOOD, (120, 86, 60), skip='x')
m.box((W, HY0 + 0.02, 0.0), (W + 0.36, HY1 - 0.02, 0.86), BEAD, (150, 116, 90), skip='xzZ')
rng = np.random.default_rng(9)
NY, NZ = 7, 5
for i in range(NY + 1):
    y = HY0 + i * (HY1 - HY0 - 0.02) / NY
    m.box((W + 0.01, y, HZ0), (W + 0.30, y + 0.02, HZ1), WOOD, (190, 146, 106), skip='xz')
for j in range(NZ + 1):
    z = HZ0 + j * (HZ1 - HZ0 - 0.02) / NZ
    m.box((W + 0.01, HY0, z), (W + 0.30, HY1, z + 0.02), WOOD, (190, 146, 106), skip='x')
for i in range(NY):
    for j in range(NZ):
        y = HY0 + i * (HY1 - HY0 - 0.02) / NY + 0.025
        z = HZ0 + j * (HZ1 - HZ0 - 0.02) / NZ + 0.022
        for k in range(int(rng.integers(0, 5))):
            x, long = W + 0.27 + 0.05 * rng.random(), 0.12 + 0.05 * rng.random()
            colour = ((236, 230, 210), (190, 205, 225), (230, 206, 160))[int(rng.integers(0, 3))]
            m.box((W + 0.02, y + 0.012 + 0.022 * k, z), (x, y + 0.028 + 0.022 * k, z + long), WHITE, colour, skip='xz')
m.solid((W, HY0, 0), (W + 0.42, HY1, HZ1))
paper((W + 0.304, HY0 + 1.30, 1.955), '+x', 0.16, 'spring')
paper((W + 0.012, 2.38, 1.55), '+x', 0.40, 'calendar', texture='ar_pophotos')

# the sorting table, with the envelope that has come back forty times
TX0, TX1, TY0, TY1, TZ = -18.25, -16.70, 1.30, 2.10, 0.90
m.box((TX0, TY0, TZ - 0.05), (TX1, TY1, TZ), WOOD, (222, 180, 132), tile=1.2)
for x in (TX0 + 0.04, TX1 - 0.11):
    for y in (TY0 + 0.04, TY1 - 0.11):
        m.box((x, y, 0), (x + 0.07, y + 0.07, TZ - 0.05), WOOD, (150, 108, 78), skip='zZ')
m.box((TX0 + 0.08, TY0 + 0.08, 0.22), (TX1 - 0.08, TY1 - 0.08, 0.245), WOOD, (190, 150, 115))
m.solid((TX0, TY0, 0), (TX1, TY1, TZ))
lying((-17.02, 1.52, TZ + 0.012), 0.34, 'envelope', 6)
lying((-16.84, 1.80, TZ + 0.008), 0.15, 'again', -8)
for x, y, count, turn in ((-17.95, 1.55, 9, 5), (-17.62, 1.86, 6, -12), (-17.50, 1.45, 3, 25)):
    for k in range(count):
        lying((x + 0.006 * (k % 3), y - 0.004 * (k % 2), TZ + 0.004 + 0.007 * k), 0.22,
              'envelope_blue' if k % 4 == 2 else 'envelope_plain', turn + 4 * (k % 3))
cylinder(-18.08, 1.90, TZ, 0.05, 0.11, STEEL, (90, 110, 130), 10)  # the jar of pencils
for k in range(4):
    m.rod((-18.08 + 0.01 * k - 0.015, 1.90, TZ + 0.08), (-18.11 + 0.03 * k, 1.88 + 0.015 * (k % 2), TZ + 0.21), 0.005, WHITE, (232, 186, 40), sides=4)
parcel(-18.18, 1.33, TZ, 0.0001 + 0.20, 0.14, 0.09)
cylinder(-17.20, 1.93, TZ, 0.04, 0.10, WHITE, (228, 220, 200), 10)  # her mug
for a in np.arange(4) * math.pi / 2 + 0.6:  # the stool
    m.rod((-18.55 + 0.17 * math.cos(a), 1.02 + 0.17 * math.sin(a), 0), (-18.55 + 0.09 * math.cos(a), 1.02 + 0.09 * math.sin(a), 0.60), 0.022, WOOD,
          (150, 108, 78), sides=5)
for z, r_ in ((0.22, 0.142),):
    for a in np.arange(4) * math.pi / 2 + 0.6:
        m.rod((-18.55 + r_ * math.cos(a), 1.02 + r_ * math.sin(a), z), (-18.55 + r_ * math.cos(a + math.pi / 2), 1.02 + r_ * math.sin(a + math.pi / 2), z),
              0.012, WOOD, (150, 108, 78), sides=4, caps=False)
cylinder(-18.55, 1.02, 0.60, 0.17, 0.05, WOOD, (150, 108, 78), 12)
m.solid((-18.72, 0.85, 0), (-18.38, 1.19, 0.65))
sack(-16.80, 2.52, 0.70)
sack(-17.24, 2.56, 0.55, 0.19, (150, 140, 112))
m.box((-19.72, 2.60, 1.55), (-19.0, 2.79, 1.58), WOOD, (190, 150, 115))
parcel(-19.66, 2.62, 1.58, 0.26, 0.15, 0.17)
parcel(-19.32, 2.63, 1.58, 0.22, 0.14, 0.10, (188, 150, 110))


# ------------------------------------------------------------------------------------------------------------- the back room
def chair(x, y, towards):
    """A kitchen chair. towards: the direction in which its person looks, (dx, dy)."""
    u = np.array((towards[0], towards[1], 0.0))
    v = np.array((-towards[1], towards[0], 0.0))
    c = np.array((x, y, 0.0))

    def block(a0, a1, b0, b1, z0, z1, colour=(178, 130, 90)):
        corners = [c + u * a + v * b for a in (a0, a1) for b in (b0, b1)]
        low, high = np.min(corners, 0), np.max(corners, 0)
        m.box((low[0], low[1], z0), (high[0], high[1], z1), WOOD, colour)

    block(-0.21, 0.21, -0.21, 0.21, 0.42, 0.46, (222, 180, 132))
    for b in (-0.20, 0.16):
        block(0.15, 0.19, b, b + 0.04, 0, 0.42)
        block(-0.21, -0.17, b, b + 0.04, 0, 0.95)
    for z in (0.66, 0.84):
        block(-0.205, -0.18, -0.16, 0.16, z, z + 0.09)
    m.solid((x - 0.21, y - 0.21, 0), (x + 0.21, y + 0.21, 0.46))


# her wardrobe and her armchair against the wall to the office
m.box((-18.55, 2.91, 0.0), (-17.60, 3.46, 1.95), WOOD, (168, 124, 92), skip='y')
m.box((-18.60, 2.91, 1.95), (-17.55, 3.50, 2.02), WOOD, (140, 100, 74), skip='y')
m.box((-18.085, 3.46, 0.10), (-18.065, 3.466, 1.88), STEEL, DARK, skip='y')
for x in (-18.14, -18.03):
    m.rod((x, 3.47, 0.95), (x, 3.47, 1.10), 0.012, STEEL, BRASS, sides=5)
m.solid((-18.60, 2.91, 0), (-17.55, 3.50, 2.02))
ROSE, ROSE_DARK = (178, 108, 104), (150, 88, 86)
m.box((-17.30, 2.99, 0.12), (-16.70, 3.55, 0.42), PLASTER, ROSE)
m.box((-17.30, 2.91, 0.12), (-16.70, 3.04, 0.98), PLASTER, ROSE_DARK)
for x in (-17.40, -16.70):
    m.box((x, 2.95, 0.12), (x + 0.10, 3.55, 0.60), PLASTER, ROSE_DARK)
for x in (-17.36, -16.68):
    for y in (2.98, 3.48):
        m.box((x, y, 0.0), (x + 0.05, y + 0.05, 0.12), WOOD, (120, 90, 60), skip='zZ')
m.box((-17.16, 3.04, 0.42), (-16.86, 3.15, 0.66), WHITE, (232, 214, 150))  # a cushion
m.solid((-17.40, 2.91, 0), (-16.60, 3.55, 0.60))
# the map of her round over the bicycle, and two cards over the head of the bed
m.box((E - 0.015, 3.30, 1.28), (E, 4.62, 2.14), WOOD, (150, 108, 78), skip='X')
paper((E - 0.018, 3.96, 1.71), '-x', 1.22, 'postcard2', texture='ar_pophotos', height=0.76)
for y, name in ((5.42, 'postcard3'), (6.06, 'postcard1')):
    m.box((E - 0.015, y - 0.25, 1.36), (E, y + 0.25, 1.74), WOOD, (150, 108, 78), skip='X')
    paper((E - 0.018, y, 1.55), '-x', 0.44, name, texture='ar_pophotos', height=0.32)

# the table under the west window, and its chair
m.box((W + 0.05, 4.62, 0.71), (W + 0.62, 5.40, 0.75), WOOD, (222, 180, 132))
for x in (W + 0.09, W + 0.53):
    for y in (4.66, 5.31):
        m.box((x, y, 0), (x + 0.05, y + 0.05, 0.71), WOOD, (150, 108, 78), skip='zZ')
m.solid((W + 0.05, 4.62, 0), (W + 0.62, 5.40, 0.75))
TABLE_CHAIR = (W + 1.10, 5.01)
chair(*TABLE_CHAIR, (-1, 0))
cylinder(W + 0.42, 5.02, 0.75, 0.125, 0.012, WHITE, (236, 232, 222), 12)
cylinder(W + 0.42, 5.02, 0.762, 0.07, 0.025, WHITE, (190, 140, 80), 10)
cylinder(W + 0.50, 4.76, 0.75, 0.04, 0.09, WHITE, (200, 90, 60), 10)
cylinder(W + 0.22, 5.20, 0.75, 0.065, 0.17, STEEL, (150, 160, 175), 10, end=0.05)  # the coffee pot
lying((W + 0.34, 4.80, 0.754), 0.24, 'envelope_blue', 75)
# the sink, and the shelf with the radio over it
m.box((W, 2.98, 0.0), (W + 0.56, 3.72, 0.86), BEAD, (170, 186, 170), skip='x')
m.box((W, 2.96, 0.86), (W + 0.58, 3.74, 0.90), STEEL, (185, 188, 192), skip='x')
m.box((W + 0.12, 3.10, 0.901), (W + 0.48, 3.60, 0.903), STEEL, (90, 94, 100), skip='z')
m.solid((W, 2.96, 0), (W + 0.58, 3.74, 0.90))
m.box((W, 2.94, 1.50), (W + 0.30, 3.88, 1.53), WOOD, (190, 150, 115), skip='x')
for y in (3.02, 3.80):
    m.rod((W + 0.01, y, 1.32), (W + 0.24, y, 1.50), 0.011, STEEL, DARK, sides=4)
for k, colour in enumerate(((70, 120, 80), (180, 60, 40), (210, 170, 60))):
    cylinder(W + 0.17, 3.96 + 0.14 * k, 1.53, 0.05, 0.13, STEEL, colour, 10)
m.box((W, 3.88, 1.50), (W + 0.30, 4.34, 1.53), WOOD, (190, 150, 115), skip='x')
# the narrow iron bed with its head at the east wall, under a wool blanket
BED_X0, BED_X1, BED_Y0, BED_Y1 = -16.02, -14.06, 5.30, 6.24
for x, high in ((BED_X1 - 0.04, 1.05), (BED_X0, 0.75)):
    for y in (BED_Y0, BED_Y1 - 0.04):
        m.rod((x + 0.02, y + 0.02, 0), (x + 0.02, y + 0.02, high), 0.022, STEEL, DARK, sides=6)
    for z in (high - 0.02, high - 0.26):
        m.rod((x + 0.02, BED_Y0, z), (x + 0.02, BED_Y1, z), 0.016, STEEL, DARK, sides=5)
    for y in np.arange(BED_Y0 + 0.17, BED_Y1 - 0.1, 0.15):
        m.rod((x + 0.02, y, 0.35), (x + 0.02, y, high - 0.02), 0.009, STEEL, DARK, sides=4, caps=False)
m.box((BED_X0 + 0.06, BED_Y0 + 0.02, 0.34), (BED_X1 - 0.04, BED_Y1 - 0.02, 0.52), WHITE, (220, 214, 200))
m.box((BED_X0 + 0.04, BED_Y0, 0.30), (BED_X1 - 0.55, BED_Y1, 0.56), PLASTER, (140, 66, 52), tile=0.5)
m.box((BED_X1 - 0.62, BED_Y0 + 0.005, 0.52), (BED_X1 - 0.50, BED_Y1 - 0.005, 0.57), WHITE, (240, 236, 224))
m.box((BED_X1 - 0.44, BED_Y0 + 0.16, 0.52), (BED_X1 - 0.10, BED_Y1 - 0.16, 0.62), WHITE, (246, 242, 232))
m.solid((BED_X0, BED_Y0, 0), (BED_X1, BED_Y1, 0.56))
m.face([(-18.0, 4.0, 0.012), (-16.3, 4.0, 0.012), (-16.3, 5.3, 0.012), (-18.0, 5.3, 0.012)], (0, 0, 1), PLASTER, (150, 90, 70), tile=0.5)
m.face([(-17.9, 4.1, 0.014), (-16.4, 4.1, 0.014), (-16.4, 5.2, 0.014), (-17.9, 5.2, 0.014)], (0, 0, 1), PLASTER, (206, 168, 120), tile=0.5)
# a night stand with the alarm clock and the photo
m.box((E - 0.42, 6.30, 0.0), (E - 0.02, 6.70, 0.58), WOOD, (170, 126, 92))
m.solid((E - 0.42, 6.30, 0), (E - 0.02, 6.70, 0.58))
m.rod((E - 0.24, 6.46, 0.645), (E - 0.19, 6.46, 0.645), 0.065, STEEL, (180, 60, 50), sides=12)
m.face([(E - 0.242, 6.46 + 0.05 * math.cos(a), 0.645 + 0.05 * math.sin(a)) for a in np.arange(12) * math.pi / 6], (-1, 0, 0), WHITE, (246, 242, 228))


# the mail bicycle leans beside the doorway, with a sack on its carrier
def wheel(x, y, z, r):
    pts = [(x, y + r * math.cos(a), z + r * math.sin(a)) for a in np.arange(17) * math.pi / 8]
    for a, b in zip(pts, pts[1:]):
        m.rod(a, b, 0.022, WHITE, (40, 40, 44), sides=5, caps=False)
    for k in range(5):
        a = k * math.pi / 5
        m.rod((x, y - r * math.cos(a), z - r * math.sin(a)), (x, y + r * math.cos(a), z + r * math.sin(a)), 0.004, STEEL, (190, 190, 196), sides=3,
              caps=False)
    m.rod((x - 0.04, y, z), (x + 0.04, y, z), 0.028, STEEL, (190, 190, 196), sides=6)


KX, KY = E - 0.22, 3.95
R = 0.32
wheel(KX, KY - 0.55, R + 0.022, R)
wheel(KX, KY + 0.55, R + 0.022, R)
RED_PAINT = (190, 46, 40)
crank, seat, head, rear, front = (KX, KY - 0.08, 0.30), (KX, KY - 0.22, 0.82), (KX, KY + 0.34, 0.82), (KX, KY - 0.55, 0.342), (KX, KY + 0.55, 0.342)
for a, b in ((rear, crank), (crank, seat), (seat, head), (crank, head), (rear, seat), (head, front)):
    m.rod(a, b, 0.018, WHITE, RED_PAINT, sides=6)
m.rod(seat, (KX, KY - 0.25, 0.92), 0.012, STEEL, sides=5)
m.box((KX - 0.05, KY - 0.36, 0.92), (KX + 0.05, KY - 0.14, 0.955), WHITE, (90, 60, 40))
m.rod(head, (KX, KY + 0.31, 1.02), 0.015, STEEL, sides=5)
m.rod((KX - 0.20, KY + 0.31, 1.02), (KX + 0.16, KY + 0.31, 1.02), 0.013, STEEL, sides=6)
for x in (KX - 0.20, KX + 0.12):
    m.rod((x, KY + 0.31, 1.02), (x + 0.07, KY + 0.31, 1.02), 0.022, WHITE, (40, 40, 44), sides=6)
m.rod((KX - 0.11, KY - 0.08, 0.30), (KX + 0.11, KY - 0.08, 0.30), 0.010, STEEL, sides=5)
m.box((KX - 0.17, KY - 0.14, 0.215), (KX - 0.09, KY - 0.02, 0.235), STEEL, DARK)
m.rod((KX - 0.11, KY - 0.08, 0.30), (KX - 0.11, KY - 0.08, 0.232), 0.012, STEEL, sides=5)  # the arm of the pedal
# carriers: a basket in front with letters, a canvas bag behind
BASKET = (170, 120, 70)
m.box((KX - 0.15, KY + 0.48, 0.72), (KX + 0.15, KY + 0.80, 0.74), KRAFT, BASKET, tile=0.3)
for x0, y0, x1, y1 in ((-0.15, 0.48, -0.132, 0.80), (0.132, 0.48, 0.15, 0.80), (-0.132, 0.48, 0.132, 0.498), (-0.132, 0.782, 0.132, 0.80)):
    m.box((KX + x0, KY + y0, 0.74), (KX + x1, KY + y1, 0.90), KRAFT, BASKET, tile=0.3, skip='z')
for k in range(5):
    m.box((KX - 0.12, KY + 0.52 + 0.05 * k, 0.741), (KX + 0.11, KY + 0.532 + 0.05 * k, 0.98), WHITE, (232, 226, 206) if k % 2 else (188, 204, 224))
m.box((KX - 0.16, KY - 0.82, 0.68), (KX + 0.16, KY - 0.40, 0.70), STEEL, DARK)
m.rod((KX, KY - 0.60, 0.70), (KX, KY - 0.60, 1.00), 0.15, PLASTER, (186, 170, 140), sides=9, end_radius=0.07)
m.rod((KX, KY - 0.55, 0.342), (KX, KY - 0.75, 0.69), 0.010, STEEL, sides=4)
m.solid((KX - 0.24, KY - 0.90, 0), (E, KY + 0.90, 1.05))
# pegs with her mail bag and her jacket, on the wall beside the back door
m.box((-17.02, N - 0.03, 1.66), (-16.14, N, 1.75), WOOD, (170, 126, 92), skip='Y')
for x in (-16.85, -16.35):
    m.rod((x, N - 0.03, 1.70), (x, N - 0.11, 1.73), 0.012, WOOD, sides=6)
JACKET, JX, JF = (70, 86, 120), -16.82, N - 0.095  # its cloth, its middle along the wall, and its front
for outline in (((-0.16, 0.98), (0.16, 0.98), (0.14, 1.40), (-0.14, 1.40)),
                ((-0.14, 1.40), (0.14, 1.40), (0.20, 1.58), (0.07, 1.68), (-0.07, 1.68), (-0.20, 1.58))):
    m.face([(JX + dx, JF, z) for dx, z in outline], (0, -1, 0), PLASTER, JACKET, tile=0.5)
    for (ax, az), (bx, bz) in zip(outline, outline[1:] + outline[:1]):
        if az != 1.40 or bz != 1.40:
            m.face([(JX + ax, JF, az), (JX + bx, JF, bz), (JX + bx, N - 0.035, bz), (JX + ax, N - 0.035, az)], (bz - az, 0, ax - bx),
                   PLASTER, JACKET, tile=0.5)
for side in (-1, 1):
    m.rod((JX + side * 0.165, N - 0.085, 1.56), (JX + side * 0.19, N - 0.085, 1.04), 0.048, PLASTER, JACKET, sides=7, end_radius=0.036)
    m.face([(JX, JF - 0.004, 1.52), (JX + side * 0.10, JF - 0.004, 1.63), (JX + side * 0.05, JF - 0.004, 1.68)], (0, -1, 0), PLASTER,
           (44, 56, 84), tile=0.5)
m.box((JX - 0.004, JF - 0.003, 0.98), (JX + 0.004, JF, 1.52), PLASTER, (44, 56, 84), skip='Y')
for z in (1.10, 1.26, 1.42):
    m.box((JX + 0.012, JF - 0.008, z), (JX + 0.034, JF, z + 0.022), STEEL, BRASS, skip='Y')
m.box((-16.52, N - 0.13, 1.02), (-16.18, N - 0.035, 1.36), KRAFT, (150, 100, 62), tile=0.3)
for x in (-16.50, -16.22):
    m.rod((x, N - 0.08, 1.36), (-16.35, N - 0.09, 1.70), 0.012, WHITE, (90, 60, 40), sides=4, caps=False)
paper((-18.55, N - 0.012, 1.55), '-y', 0.50, 'postcard0', texture='ar_pophotos')
paper((-19.25, N - 0.012, 1.52), '-y', 0.40, 'calendar', texture='ar_pophotos')

# ------------------------------------------------------------------------------------------------------------------- the lamps
LAMPS = ((-17.6, -2.6), (-16.2, -0.85), (-17.45, 1.55), (-16.9, 4.7))
for x, y in LAMPS:
    m.rod((x, y, 2.52), (x, y, HIGH), 0.006, STEEL, DARK, sides=4, caps=False)
    m.rod((x, y, 2.37), (x, y, 2.53), 0.19, STEEL, (70, 110, 90), sides=12, caps=False, end_radius=0.05, inside=True)
    m.rod((x, y, 2.37), (x, y, 2.45), 0.035, WHITE, (255, 236, 180), sides=8)
m.make()

# ---------------------------------------------------------------------------------------------------------------- the windows
win = flat.Model(p)
FRONT_DAY, FRONT_NIGHT, IN_DAY, IN_NIGHT = 128, 46, 178, 120
glass = sets.glass(p)
panes = flat.Model(p)


def window(outer, normal, texture, uv, hole, depth=0.002):
    """A painted window of the building, made see-through: its frame as the street and as the room see it, and glass.
    outer: four corners as the building has them. hole: four corners of the glass, on the same plane."""
    normal = np.asarray(normal, float)
    table = {tuple(np.round(q, 4)): t for q, t in zip(outer, uv)}
    mapping = lambda pts, shift, table=table: np.array([table[tuple(np.round(q + shift, 4))] for q in pts])
    out = np.asarray(outer, float)
    win.face(out, normal, texture, lambda pts: mapping(pts, np.zeros(3)), light=(FRONT_DAY, FRONT_NIGHT))
    win.face(out - normal * depth, -normal, texture, lambda pts: mapping(pts, normal * depth), light=(IN_DAY, IN_NIGHT))
    q = np.asarray(hole, float) - normal * depth / 2
    panes.face(q, normal, glass, lambda pts: np.zeros((len(pts), 2)), light=(150, 90))


def quad(a, b, z0, z1):
    return [(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)]


def uvs(u0, u1, v0, v1):
    """Texture points for quad(a, b, z0, z1): u from a to b, v0 at the top."""
    return [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]


# the front: the flat part, the angled pane, and the transom over the door
window(quad((-18.9, -5.05), (-16.63, -5.05), -0.49, 2.13), (0, -1, 0), 'ar_pofront', uvs(-1.003, 0.979, 0.052, 1.008),
       quad((-18.82, -5.05), (-16.70, -5.05), 0.02, 2.10))
ANGLED = ((-16.63, -5.05), (-15.91, -4.05))
slant = np.array((1.0, -0.72, 0.0)) / math.hypot(1.0, 0.72)
window(quad(*ANGLED, -0.49, 2.13), slant, 'ar_pofront', uvs(0.979, 1.962, 0.052, 1.008), quad((-16.59, -4.995), (-15.95, -4.105), 0.02, 2.10))
window(quad((-15.91, -4.05), (-14.9, -4.05), 1.61, 2.13), (0, -1, 0), 'ar_pofront', uvs(1.067, 1.962, 0.052, 0.251),
       quad((-15.85, -4.05), (-14.96, -4.05), 1.66, 2.10))
for a, b in SIDE_WINDOWS:  # for someone in the street, +y is on the left
    window(quad((-19.92, b), (-19.92, a), 0.41, 2.11), (-1, 0, 0), 'ar_powin', uvs(0.0, 0.999, 0.0, 0.999),
           quad((-19.92, b - 0.11), (-19.92, a + 0.11), 0.52, 1.98))
a, b = BACK_WINDOW
window(quad((b, 6.88), (a, 6.88), 0.41, 2.11), (0, 1, 0), 'ar_powin', uvs(0.0, 0.999, 0.0, 0.999), quad((b - 0.11, 6.88), (a + 0.11, 6.88), 0.52, 1.98))
p.make(win.parts(), (0, 0, 0), name='ar_powindows')
p.make(panes.parts(), (0, 0, 0), name='ar_poglass').flags = 0x200004  # seen from both sides, and drawn last

# ------------------------------------------------------------------------------- the building: its doorways and its windows
CUT = ('des_creamshopwin', 'des_ntwnwin3', 'des_adobedoor1', 'des_door1')
HOLE_TOP = 2.13
parts = []
for q in building.parts:
    q = q.keep([i for i in range(len(q.t)) if not (q.texture(i) in CUT and q.v[q.t[i], 0].max() < -12.5)])
    for a, b in SIDE_WINDOWS:  # the wall behind each window of the west side
        q = cut.part(q, (-19.95, a + 0.07, FLOOR + 0.92), (-19.8, b - 0.07, FLOOR + 2.45))
    q = cut.part(q, (BACK_WINDOW[0] + 0.08, 6.75, FLOOR + 0.92), (BACK_WINDOW[1] - 0.08, 6.95, FLOOR + 2.45))
    q = cut.part(q, (BACK_DOOR_X - OPEN_W / 2, 6.75, FLOOR + 0.01), (BACK_DOOR_X + OPEN_W / 2, 6.95, FLOOR + OPEN_H))  # and the back door
    parts.append(q)
solid = building.collision
for x, y0, y1 in ((DOOR_X, -4.3, -3.8), (BACK_DOOR_X, 6.6, 7.0)):
    solid = cut.collision(solid, (x - OPEN_W / 2, y0, FLOOR + 0.02), (x + OPEN_W / 2, y1, FLOOR + OPEN_H))
p.change_building(parts, solid)

# The back door of the painted wall was 5 cm wider on each side than ours. A white frame covers the rest.
trim = sets.Set(p, 'trim', (0, 0, FLOOR), -90, 4)
t = trim.mesh
for x0, x1, z0, z1 in ((-18.12, -18.035, 0, 2.06), (-17.155, -17.07, 0, 2.06), (-18.035, -17.155, OPEN_H - 0.008, 2.07)):
    t.box((x0, 6.80, z0), (x1, 6.875, z1), WHITE, (176, 178, 176), skip='y')
# the same at the front door, between the frame of the door and the painted front
for x0, x1, z0, z1 in ((-15.91, -15.845, 0, 2.06), (-14.965, -14.9, 0, 2.06), (-15.845, -14.965, OPEN_H - 0.008, 2.07)):
    t.box((x0, -4.065, z0), (x1, -3.95, z1), WHITE, (214, 190, 170))
# the sign on the false front, and the blue box for letters beside the window
t.box((-19.05, -5.23, 3.62), (-14.75, -5.155, 4.72), WOOD, (120, 96, 80), skip='Y')
t.face([(-19.0, -5.232, 3.66), (-14.8, -5.232, 3.66), (-14.8, -5.232, 4.68), (-19.0, -5.232, 4.68)], (0, -1, 0), 'ar_posign', uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
MX = -19.40
for x in (MX - 0.19, MX + 0.14):
    for y in (-5.52, -5.27):
        t.box((x, y, -0.03), (x + 0.05, y + 0.05, 0.42), WHITE, (40, 60, 118), skip='Z')
t.box((MX - 0.22, -5.55, 0.42), (MX + 0.22, -5.19, 1.12), WHITE, (44, 70, 140))
t.rod((MX - 0.22, -5.37, 1.12), (MX + 0.22, -5.37, 1.12), 0.18, WHITE, (44, 70, 140), sides=12)
t.face([(MX - 0.19, -5.552, 0.70), (MX + 0.19, -5.552, 0.70), (MX + 0.19, -5.552, 0.90), (MX - 0.19, -5.552, 0.90)], (0, -1, 0), 'ar_pomailbox',
       uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
t.box((MX - 0.14, -5.565, 1.02), (MX + 0.14, -5.55, 1.06), STEEL, DARK)
t.solid((MX - 0.23, -5.56, -0.03), (MX + 0.23, -5.19, 1.30))
p.wall_sign([t.part()], (0, 0, FLOOR), name='ar_pofrontage').collision = t.collision

# ---------------------------------------------------------------------------------------------------------- things of the game
till = p.add(2369, (-15.55, 0.37, FLOOR + TOP))         # its keys look to +y, to her
items = sets.Set(p, 'things', (0, 0, FLOOR), -90, 2)
items.game(2226, W + 0.17, 3.42, 1.53, 90)
items.game(2244, -16.60, -4.45, 0.0, 0)                 # a plant in the sun of the window
items.solid_game(p.room[-1], -16.60, -4.45)
items.game(1220, -19.35, 6.30, 0.0, 12)
sets.cooker(p, (W, 4.12, FLOOR), 0, seed=3)
sets.tap(p, (W + 0.06, 3.35, FLOOR + 0.90), 0, seed=4)

# ---------------------------------------------------------------------------------------------------------------- doors, sound
front_door = p.door('shop_narrow', (DOOR_X + 0.475, DOOR_Y, FLOOR), 180, (-95, 95))
back_door = p.door('worn', (BACK_DOOR_X - 0.475, BACK_DOOR_Y, FLOOR), 0, (-95, 95))
music.add(p, 'radio', (W + 0.34, 3.42, FLOOR + 1.68), 'K-Rose', hours=(8, 18), volume=0.3, reach=9)


# ----------------------------------------------------------------------------------------------------------- Open San Andreas
def turned_box(x0, y0, x1, y1):
    c = p.world(((x0 + x1) / 2, (y0 + y1) / 2, 0))[0]
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (c[0] - (x1 - x0) / 2, c[1] - (y1 - y0) / 2, building.position[2] + FLOOR - 0.2,
                                               c[0] + (x1 - x0) / 2, c[1] + (y1 - y0) / 2, building.position[2] + FLOOR + HIGH)


p.ini = '''[Indoor.PostOfficeDesert]
Box=%s
Rotation=0.00
Name=SVCUNT
Sky=12
Windows=1
''' % turned_box(W, S, E, N)


# ---------------------------------------------------------------------------------------------------------------------- people
def ground(x, y):
    """The height of the ground at a local point."""
    at = p.world((x, y, 0))[0]
    return max(z - building.position[2] for t_ in p.context if t_ is not p.building for _, z in scene.heights(t_, np.array([at[:2]])) if z < at[2] + 1)


h = life.Home(p)
F = FLOOR
for name, x, y in (('door', DOOR_X, -3.55), ('lobby', -15.6, -2.9), ('boxes', -14.75, -1.8), ('passage', -14.65, -0.75), ('behind', -14.8, 0.65),
                   ('counter', -16.2, 0.85), ('sorting', -17.4, 0.88), ('way', -15.85, 2.4), ('back', -15.9, 3.7), ('cooker', -18.75, 4.2),
                   ('middle', -16.9, 4.6), ('chair', -18.7, 5.8), ('bedside', -15.3, 4.85), ('wicket', -16.2, -0.85), ('island', -17.25, -3.15),
                   ('bench', -18.85, -2.95), ('chicken', -18.75, -4.2), ('south', -16.9, -3.3)):
    h.point(name, x, y, F)
for name, x, y in (('step', DOOR_X, -4.6), ('street', DOOR_X, -7.3)):
    h.point(name, x, y, F if name == 'step' else ground(x, y))
h.link('street', 'step', 'door', 'lobby', 'boxes', 'passage', 'behind', 'counter', 'sorting')
h.link('lobby', 'wicket', 'boxes')
h.link('lobby', 'south', 'island', 'bench', 'chicken', 'south')
h.link('behind', 'way', 'counter')
h.link('way', 'back', 'middle', 'cooker')
h.link('middle', 'bedside')
h.link('middle', 'chair')
h.link('back', 'bedside', 'middle')

h.spot('at the window', 'counter', (-16.2, 0.72), (0, -1), 'talk', F)
h.spot('sorting', 'sorting', (-17.35, 1.02), (0, 1), 'look', F)
h.spot('at her stool', 'sorting', (-17.9, 0.95), (0.4, 1), 'stand', F)
h.spot('tea', 'chair', TABLE_CHAIR, (-1, 0), 'at_table', F, up=0.09)
h.spot('cooking', 'cooker', (-18.8, 4.12), (-1, 0), 'stand', F)
h.spot('asleep', 'bedside', ((BED_X0 + BED_X1) / 2, (BED_Y0 + BED_Y1) / 2), (0, -1), 'sleep_left', F, up=-0.15)
h.spot('at the boxes', 'boxes', (-14.72, -1.75), (1, 0), 'look', F)
h.spot('at the counter', 'wicket', (-16.2, -0.62), (0, 1), 'talk', F)
h.spot('waiting', 'bench', (W + 0.27, -2.93), (1, 0), 'sit', F, up=0.09)
h.spot('writing', 'island', (-17.55, -2.92), (0, 1), 'look', F)
h.spot('postcards', 'chicken', (-18.95, -4.25), (-1, 0), 'look', F)
h.away(0.0, -7.3, ground(0.0, -7.3))  # along the porch of the middle block
h.away(3.0, -7.4, ground(3.0, -7.4))
h.away_during('CPRACE')
# Loretta lives here. She opens at nine, and at five she is at home, three steps from her counter.
h.person(196, 'woman', {0: 'asleep', 7: 'cooking', 9: ('at the window', 'sorting'), 12: 'tea', 13: ('at the window', 'at her stool'),
                        15: 'sorting', 17: ('at the window', 'at her stool'), 18: ('cooking', 'tea'), 22: 'asleep'})
# An old man asks for his mail every morning and sits down to read it.
h.person(160, 'man', {0: 'out', 9: 'at the boxes', 10: 'waiting', 11: 'at the counter', 12: 'out', 15: ('waiting', 'postcards'), 17: 'out'})
h.person(198, 'woman', {0: 'out', 10: ('writing', 'postcards'), 11: 'out', 13: 'writing', 14: 'at the boxes', 15: 'out', 16: 'at the counter', 17: 'out'})

# -------------------------------------------------------------------------------------------------------------- what must work
p.street = p.world((DOOR_X, -7.3, ground(DOOR_X, -7.3) + 0.2))[0]
p.opening((DOOR_X - OPEN_W / 2, -4.05, FLOOR), (DOOR_X + OPEN_W / 2, -3.93, FLOOR + OPEN_H), 1)
p.opening((DOOR_X - OPEN_W / 2, -4.06, 1.66), (DOOR_X + OPEN_W / 2, -3.93, 2.09), 1)
p.opening((BACK_DOOR_X - OPEN_W / 2, N, FLOOR), (BACK_DOOR_X + OPEN_W / 2, 6.86, FLOOR + OPEN_H), 1)
p.opening((-18.86, -5.06, 0.0), (-16.68, -4.93, 2.11), 1)
turn = math.degrees(math.atan2(1.0, 0.72))
p.opening((0.0, -0.001, 0.0), (1.232, 0.13, 2.11), 1, degrees=turn, around=(*ANGLED[0], 0))
for a, b in SIDE_WINDOWS:
    p.opening((-19.92, a, FLOOR + 0.92), (W, b, FLOOR + 2.50), 0)
p.opening((BACK_WINDOW[0] + 0.08, N, FLOOR + 0.92), (BACK_WINDOW[1] - 0.08, 6.88, FLOOR + 2.50), 1)

spot = lambda x, y: p.world((x, y, FLOOR + 0.2))[0]
p.goals = {'inside the door': spot(DOOR_X, -3.4), 'at the boxes': spot(-14.75, -1.8), 'at the counter': spot(-16.2, -0.85),
           'at the writing island': spot(-17.25, -3.1), 'at the souvenirs': spot(-18.9, -4.2), 'behind the counter': spot(-16.2, 0.85),
           'before the parcels': spot(-14.9, 1.7), 'in the back room': spot(-16.6, 4.0), 'at the back door': spot(BACK_DOOR_X, 6.2),
           'at the cooker': spot(-18.8, 4.1)}
eye = lambda x, y: p.world((x, y, FLOOR + 1.65))[0]
EYES = [eye(*q) for q in ((DOOR_X, -3.4), (-18.6, -3.2), (-16.2, -1.0), (-14.8, -2.2), (-17.8, -4.3), (-14.5, 0.8), (-17.4, 0.8), (-16.0, 2.3),
                          (BACK_DOOR_X, 5.9), (-18.6, 4.0), (-15.5, 4.5))]


def shot(eye_at, target, fov=85, size=(800, 500), cut_at=None, swings=False):
    return scene.picture(p.things(), p.world(eye_at)[0], p.world(target)[0], size=size, fov=fov,
                         cut=None if cut_at is None else building.position[2] + cut_at, swings=p if swings else None)


VIEWS = {
    'outside_front': ((-13.0, -13.0, 2.0), (-17.2, -4.5, 1.2), 60),
    'outside_window': ((-18.4, -7.6, 1.2), (-16.8, -3.0, 0.7), 70),
    'outside_west': ((-27.0, -5.0, 1.7), (-19.0, 0.5, 0.9), 65),
    'outside_back': ((-18.5, 13.0, 1.6), (-16.5, 6.5, 0.8), 65),
    'from_door': ((-15.45, -3.7, 1.20), (-17.7, -0.2, 0.55), 92),
    'boxes': ((-18.0, -2.0, 1.15), (-14.0, -1.6, 0.6), 80),
    'lobby_back': ((-15.2, -0.8, 1.45), (-18.6, -4.4, 0.2), 90),
    'counter': ((-16.6, -2.0, 1.15), (-16.7, 0.3, 0.75), 80),
    'bench': ((-16.6, -3.3, 1.1), (-19.8, -2.2, 0.55), 80),
    'behind': ((-14.6, 0.6, 1.35), (-18.6, 2.0, 0.3), 92),
    'parcels': ((-17.0, 0.7, 1.3), (-14.2, 2.1, 0.4), 80),
    'envelope': ((-17.02, 1.22, 1.00), (-17.0, 1.58, 0.45), 55),
    'back_room': ((-15.6, 3.2, 1.40), (-18.6, 5.8, 0.2), 95),
    'back_room_bed': ((-18.1, 3.9, 1.50), (-14.8, 5.4, 0.2), 90),
    'bike': ((-17.0, 3.2, 1.2), (-14.2, 4.2, 0.2), 80),
    'chicken': ((-17.4, -3.6, 1.15), (-19.8, -4.3, 0.75), 70),
    'nook': ((-14.5, -2.9, 1.25), (-14.42, -4.7, 0.5), 70),
}


if __name__ == '__main__':
    out = os.path.join(OUT, 'tmp')
    os.makedirs(out, exist_ok=True)
    if 'sheets' in sys.argv:
        for name, image in SHEETS.items():
            image.save(os.path.join(out, name + '.png'))
    elif 'views' in sys.argv:
        for name, (a, b, fov) in VIEWS.items():
            if len(sys.argv) == 2 or name in sys.argv:
                shot(a, b, fov, (1600, 1000)).save(os.path.join(out, name + '.png'))
    elif 'top' in sys.argv:
        shot((-16.9, 0.9, 16.0), (-16.9, 0.901, FLOOR), 46, (1000, 1600), cut_at=1.9, swings=True).save(os.path.join(out, 'top.png'))
    else:
        problems = p.check(EYES) + sets.clashes(p) + checks.inside_out(p.building, p.original)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
        print(p.zone_text())
