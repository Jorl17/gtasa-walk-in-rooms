"""The practice of a country vet in the lonely farm house (model conhoos5) beside the dirt road above Fallen Tree. The porch is the
entrance, the waiting room is behind it, the treatment room is at the road's north end, the overnight room is at the back, and the vet
lives in the south end. A holding stall stands under the porch roof.

The model stands 14 times on the map, so this one gets its own number and the others stay as they are."""
import copy
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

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

p = Place('CountryVet', 'conhoos5', (-393, -423), 100180)
building = p.building
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'CountryVet')

# All positions are in the frame of the building. The road is at +y, the entrance is in the porch and faces -x.
F, C = -1.78, 0.77                              # floor and ceiling
H = C - F
GROUND = -1.84
LEFT, RIGHT, BACK, FRONT = -5.38, 5.38, -3.94, 1.36         # inner faces of the outer walls of the house
PORCH_W, PORCH_E, PORCH_N = -2.08, 1.96, 4.08               # inner faces of the porch
T = 0.10                                                    # thickness of our partitions
PW, PE, PN = -2.38, 2.20, -1.45                             # low faces of the partitions: west, east, overnight room
DOOR = F + 2.07

# ---- textures
for archive, names in (('rylounge', ('mp_apt1_roomfloor', 'mp_apt1_ceiling', 'ah_rywood')), ('sfhsb3', ('ah_wpaper6',)),
                       ('svcunthoose', ('ah_pnwainscot12', 'mcstraps_wall2')), ('genintint711_1', ('cj_white_wall2',)),
                       ('genintint711_1', ('ws_stationfloor',)), ('lahss2bint2', ('hs3_wall7', 'hs2_floor1')),
                       ('contachou1_lae2', ('metalic_64', 'cj_wood1'))):
    for name in names:
        p.texture(name, like=(archive, name))

# Plain colours share one texture, so that everything painted is one material.
SWATCH = dict(white=(228, 228, 220), cream=(214, 204, 176), dark=(48, 44, 42), steel=(160, 165, 168), green=(92, 128, 104),
              red=(150, 52, 44), blue=(78, 104, 150), brown=(112, 76, 46), straw=(196, 162, 88), felt=(96, 72, 52),
              cone=(196, 208, 212), rubber=(38, 38, 40), mustard=(188, 146, 58), sage=(150, 164, 126), pink=(196, 140, 132),
              glow=(255, 250, 224), iron=(92, 98, 104))
NAMES = list(SWATCH)


def palette():
    image = np.zeros((256, 256, 3))
    for i, name in enumerate(NAMES):
        y, x = divmod(i, 4)
        image[y * 64:y * 64 + 64, x * 64:x * 64 + 64] = SWATCH[name]
    noise = np.random.default_rng(4).normal(0, 5, (256, 256, 1))
    return Image.fromarray(np.clip(image + noise, 0, 255).astype(np.uint8))


p.texture('ar_vet_paint', palette(), plain=True)


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def hand(size):
    return font(size, 'segoepr')


def paper(size, colour=(236, 232, 218), seed=1):
    noise = np.random.default_rng(seed).normal(0, 4, (size[1], size[0], 1))
    return Image.fromarray(np.clip(np.array(colour) + noise, 0, 255).astype(np.uint8).repeat(1, 2))


def write(image, lines, y, fonts, ink=(34, 30, 40), centre=True, x=14, gap=1.25):
    """Lines of text that stay inside the paper."""
    d = ImageDraw.Draw(image)
    for text, f in zip(lines, fonts):
        width = d.textlength(text, font=f)
        assert width <= image.width * 0.92, 'too wide: ' + text
        d.text(((image.width - width) / 2 if centre else x, y), text, font=f, fill=ink)
        y += int(f.size * gap)
    assert y <= image.height, 'too high: ' + lines[0]
    return image


def sign():
    image = paper((768, 256), (226, 220, 196))
    d = ImageDraw.Draw(image)
    d.rectangle((8, 8, 759, 247), outline=(52, 84, 62), width=10)
    write(image, ('COUNTY VETERINARY PRACTICE', 'Dr. R. Colby', 'FARM ANIMALS AND PETS   MON TO FRI 8 TO 6'), 26,
          (font(38), font(60, 'georgiab'), font(25)), (40, 66, 48), gap=1.4)
    return image


def leaflet(title, lines, colour):
    image = paper((160, 256), (238, 236, 228))
    d = ImageDraw.Draw(image)
    d.rectangle((0, 0, 159, 66), fill=colour)
    write(image, title, 6, [font(23)] * len(title), (250, 248, 240))
    write(image, lines, 80, [font(15, 'arial')] * len(lines), gap=1.6, centre=False, x=10)
    return image


def farm_photo(name, eye, target):
    """A photo taken in the game, kept in a file so that it is taken once."""
    saved = os.path.join(OUT, 'photo_%s.png' % name)
    if not os.path.exists(saved):
        os.makedirs(OUT, exist_ok=True)
        pictures.photo(eye, target, (256, 180), radius=220, fov=60, lod=True).save(saved)
    return Image.open(saved).convert('RGB')


def card(name, photo_at, lines, colour=(238, 234, 222)):
    """A thank-you card: a photo of the place where the animal lives, and a few words by hand."""
    image = paper((252, 252), colour)
    image.paste(farm_photo(name, *photo_at).resize((236, 166), Image.LANCZOS), (8, 8))
    return write(image, lines, 182, [hand(20)] * len(lines), (30, 40, 96), gap=1.2)


def note(size, lines, fsize, colour=(238, 232, 190), ink=(30, 36, 92)):
    image = paper(size, colour)
    ImageDraw.Draw(image).rectangle((size[0] // 2 - 28, 0, size[0] // 2 + 28, 12), fill=(190, 176, 124))
    return write(image, lines, 20, [hand(fsize)] * len(lines), ink, gap=1.25)


def crayon(d, points, colour, width, rng, closed=False):
    points = list(points) + ([points[0]] if closed else [])
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        for _ in range(2):
            steps = np.linspace(0, 1, 9)
            wobble = rng.normal(0, 1.3, (9, 2))
            line = [(x0 + (x1 - x0) * s + w[0], y0 + (y1 - y0) * s + w[1]) for s, w in zip(steps, wobble)]
            d.line(line, fill=colour, width=width)


def oval(cx, cy, rx, ry, n=14):
    return [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def drawing(kind, title, seed):
    """A child's crayon drawing of an animal, as hung up in waiting rooms."""
    rng = np.random.default_rng(seed)
    image = paper((256, 200), (244, 242, 232), seed)
    d = ImageDraw.Draw(image)
    crayon(d, [(6, 160), (250, 164)], (70, 150, 60), 6, rng)
    crayon(d, oval(226, 30, 17, 17), (232, 186, 40), 5, rng, True)
    body = {'dog': (150, 100, 50), 'cow': (40, 36, 36), 'cat': (220, 130, 40), 'sheep': (120, 120, 140), 'horse': (130, 70, 40)}[kind]
    if kind == 'sheep':
        for x, y in oval(122, 100, 52, 28, 12):
            crayon(d, oval(x, y, 15, 13, 10), body, 3, rng, True)
    else:
        crayon(d, oval(122, 102, 56 if kind != 'cat' else 40, 30), body, 5, rng, True)
    for x in (88, 106, 140, 158):
        crayon(d, [(x, 128), (x + rng.integers(-3, 3), 162)], body, 5, rng)
    head = (188, 72) if kind != 'cat' else (172, 78)
    crayon(d, oval(*head, 24, 21), body, 5, rng, True)
    for dx in (-7, 8):
        d.ellipse((head[0] + dx - 3, head[1] - 6, head[0] + dx + 3, head[1]), fill=(20, 20, 30))
    crayon(d, [(head[0] - 8, head[1] + 8), (head[0], head[1] + 12), (head[0] + 9, head[1] + 7)], (190, 40, 50), 3, rng)
    if kind == 'cat':
        for dx in (-18, 6):
            crayon(d, [(head[0] + dx, head[1] - 15), (head[0] + dx + 4, head[1] - 36), (head[0] + dx + 14, head[1] - 19)], body, 4, rng)
        crayon(d, [(84, 96), (60, 80), (62, 46)], body, 6, rng)
    elif kind == 'cow':
        for x, y in ((100, 92), (134, 110), (146, 88)):
            for r in (11, 6, 2):
                crayon(d, oval(x, y, r, r * 0.7, 8), body, 5, rng, True)
        for dx in (-1, 1):
            crayon(d, [(head[0] + dx * 14, head[1] - 16), (head[0] + dx * 26, head[1] - 30)], (180, 140, 60), 5, rng)
        crayon(d, [(66, 92), (44, 126)], body, 4, rng)
    else:
        for dx in (-1, 1):
            crayon(d, [(head[0] + dx * 16, head[1] - 14), (head[0] + dx * 28, head[1] - 26 if kind == 'horse' else head[1] + 10)],
                   body, 7, rng)
        if kind == 'horse':
            crayon(d, [(166, 62), (150, 90)], (40, 30, 30), 8, rng)
        crayon(d, [(68, 92), (44, 66 if kind == 'dog' else 130)], body, 6, rng)
    write(image, (title,), 168, (font(21, 'comicbd'),), (60, 60, 160))
    return image


def xray():
    """The radiograph on the viewer: a dog from the side, with a spoon in its stomach."""
    image = Image.new('L', (512, 352), 14)
    soft = Image.new('L', image.size, 0)
    d = ImageDraw.Draw(soft)
    d.ellipse((120, 92, 392, 262), fill=52)        # chest and belly
    d.ellipse((60, 46, 170, 140), fill=44)         # head
    d.line((130, 110, 210, 140), fill=50, width=64)
    d.ellipse((340, 110, 448, 220), fill=46)       # hips
    for x, y, u, v in ((180, 220, 168, 340), (214, 232, 214, 340), (382, 190, 404, 340), (414, 184, 450, 336)):
        d.line((x, y, u, v), fill=40, width=26)
    d.line((440, 140, 504, 92), fill=36, width=16)
    image = Image.fromarray(np.maximum(np.array(image), np.array(soft.filter(ImageFilter.GaussianBlur(7)))))
    bone = Image.new('L', image.size, 0)
    d = ImageDraw.Draw(bone)
    spine = [(140, 104), (170, 120), (200, 122), (240, 114), (290, 112), (340, 122), (380, 134), (420, 138), (452, 128), (480, 110), (500, 96)]
    for (x0, y0), (x1, y1) in zip(spine, spine[1:]):
        for s in np.linspace(0, 1, 4)[:-1]:
            x, y = x0 + (x1 - x0) * s, y0 + (y1 - y0) * s
            r = 8 if x < 420 else 4
            d.ellipse((x - r + 1, y - r, x + r - 1, y + r), fill=170)
    for i, x in enumerate(range(192, 318, 14)):        # ribs
        deep = 92 - abs(i - 4) * 7
        d.arc((x - 34, 118 - deep * 0.3, x + 26, 118 + deep * 1.25), 350, 92, fill=132, width=4)
    d.polygon(((30, 98), (80, 82), (100, 60), (132, 58), (152, 82), (146, 108), (112, 108), (34, 112)), outline=185, width=6)  # skull
    d.line((34, 120, 138, 124), fill=170, width=7)      # jaw
    for x in range(40, 112, 9):
        d.line((x, 106, x + 2, 115), fill=215, width=3)
    d.ellipse((112, 76, 128, 90), outline=200, width=3)
    d.ellipse((136, 62, 166, 142), fill=78)             # a hanging ear
    d.line((198, 130, 168, 176), fill=130, width=12)    # shoulder blade
    for chain in (((168, 176), (192, 222), (172, 280), (168, 338)), ((222, 186), (206, 238), (214, 290), (214, 338)),
                  ((388, 148), (362, 208), (410, 262), (398, 338)), ((408, 150), (398, 212), (452, 266), (446, 336))):
        for a, b in zip(chain, chain[1:]):
            d.line((*a, *b), fill=150, width=9)
            d.ellipse((b[0] - 7, b[1] - 7, b[0] + 7, b[1] + 7), fill=165)
        x, y = chain[-1]
        d.line((x, y, x - 16, y + 4), fill=140, width=8)
    d.ellipse((372, 128, 420, 164), outline=150, width=8)
    image = Image.fromarray(np.maximum(np.array(image), np.array(bone.filter(ImageFilter.GaussianBlur(1.3)))))
    d = ImageDraw.Draw(image)                           # the spoon, much denser than bone
    d.line((262, 205, 344, 160), fill=250, width=8)    # the handle, wider at its end
    d.line((322, 172, 350, 157), fill=250, width=14)
    d.ellipse((344, 151, 358, 165), fill=250)
    bowl = [(36 * math.cos(a), 19 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
    c, sn = math.cos(-0.5), math.sin(-0.5)
    d.polygon([(238 + u * c - v * sn, 218 + u * sn + v * c) for u, v in bowl], fill=250, outline=255)
    d.ellipse((230, 210, 250, 224), fill=215)
    noise = np.random.default_rng(8).normal(0, 5, (352, 512))
    a = np.clip(np.array(image.filter(ImageFilter.GaussianBlur(0.8))) + noise, 0, 255)
    out = Image.fromarray(np.dstack([a * 0.86, a * 0.95, a]).astype(np.uint8))
    d = ImageDraw.Draw(out)
    d.text((12, 8), 'L   BISCUIT   11-92', font=font(17, 'consola'), fill=(190, 205, 215))
    return out


def booking():
    """The appointment book, open at this week's end."""
    image = paper((512, 320), (236, 232, 214))
    d = ImageDraw.Draw(image)
    d.line((256, 0, 256, 320), fill=(150, 130, 100), width=5)
    for x0, day, entries in ((0, 'THURSDAY', ('8.00  Hoyt, two calves', '10.30  cat, abscess', '1.00  farm round', '4.00  stitches out')),
                             (256, 'FRIDAY', ('8.30  Biscuit, X-ray', '11.00  ewes, Dunn farm', '2.00  rabbit, teeth', '3.00  DUKE  (Mr. P)'))):
        d.text((x0 + 16, 10), day, font=font(24), fill=(120, 40, 34))
        for i in range(8):
            y = 74 + 30 * i
            d.line((x0 + 12, y, x0 + 244, y), fill=(160, 170, 196), width=2)
        for i, text in enumerate(entries):
            assert d.textlength(text, font=hand(17)) < 232, text
            d.text((x0 + 14, 46 + 60 * i), text, font=hand(17), fill=(28, 34, 96))
    return image


def duke_card():
    image = paper((384, 256), (232, 218, 170))
    d = ImageDraw.Draw(image)
    d.text((16, 8), 'PATIENT:  DUKE     collie, 9 yrs', font=font(20), fill=(60, 50, 40))
    d.line((12, 40, 372, 40), fill=(150, 60, 50), width=3)
    write(image, ('Fridays, 3 o\'clock.', 'Nothing wrong with him.', 'Mr. Pruitt is on his own', 'since May. Look at the paws,',
                  'make the coffee. No charge.'), 48, [hand(23)] * 5, (30, 36, 92), gap=1.38, centre=False, x=18)
    return image


def calendar():
    image = paper((192, 256), (238, 236, 226))
    d = ImageDraw.Draw(image)
    d.rectangle((0, 0, 191, 110), fill=(96, 140, 180))
    d.rectangle((0, 70, 191, 110), fill=(96, 138, 72))
    d.polygon(((30, 80), (30, 56), (56, 38), (82, 56), (82, 80)), fill=(160, 56, 44))
    d.ellipse((140, 14, 170, 44), fill=(236, 200, 80))
    write(image, ('NOVEMBER 1992',), 116, (font(17),), (120, 40, 34))
    for i in range(30):
        d.text((12 + 25 * (i % 7), 146 + 21 * (i // 7)), str(i + 1), font=font(13, 'arial'), fill=(50, 50, 60))
    return image


def poster():
    image = paper((384, 256), (234, 230, 208))
    d = ImageDraw.Draw(image)
    d.rectangle((0, 0, 383, 62), fill=(52, 84, 62))
    write(image, ('AFTER EVERY WALK',), 10, (font(32),), (246, 244, 232))
    d.ellipse((34, 100, 124, 200), fill=(70, 48, 40))                      # a tick, much enlarged
    d.ellipse((60, 80, 98, 116), fill=(40, 28, 24))
    for i, y in enumerate((112, 138, 166, 190)):
        for side, x in ((-1, 42), (1, 116)):
            d.line((x, y, x + side * 22, y - 10, x + side * 30, y + 14 - 6 * i), fill=(40, 28, 24), width=5)
    for i, text in enumerate(('Check your dog', 'for TICKS.', 'Ears, neck', 'and between', 'the toes.')):
        d.text((164, 78 + 33 * i), text, font=font(23), fill=(40, 40, 46))
    return image


def labels(texts, size=(192, 64), colour=(240, 238, 226)):
    return [write(paper(size, colour), (t,), 8, (hand(28),), (30, 30, 70)) for t in texts]


def eye_of(dx, dy, x, y, z, up=14):
    return (x + dx, y + dy, z + up), (x, y, z)


PAPERS = {
    'sign': sign(),
    'leaf1': leaflet(('WORMING',), ('Dogs and cats:', 'every 3 months.', 'Calves: spring', 'and autumn.', 'Ask us the dose', 'by weight.'), (52, 104, 74)),
    'leaf2': leaflet(('RABIES', 'SHOTS'), ('Dogs from', '3 months old.', 'Once a year.', 'Bring the last', 'certificate.'), (150, 60, 44)),
    'leaf3': leaflet(('CALVING',), ('Ring us when', 'she has strained', 'for two hours', 'with nothing', 'to show.', 'Night calls too.'), (62, 84, 130)),
    'card1': card('field', eye_of(60, -50, -560, -180, 70, 30), ('Belle is back', 'on her feet. The Hoyts')),
    'card2': card('barns', eye_of(-70, -40, -70, 20, 4, 26), ('Twin calves!', 'Both doing well.')),
    'card3': card('hill', eye_of(-50, -60, -430, -80, 58, 24), ('Tibby ate today.', 'Thank you. Mrs. Dunn')),
    'card4': card('ranch', eye_of(50, 60, -393, -423, 16, 20), ('For the night you', 'sat up with Major.'), (226, 232, 216)),
    'kid1': drawing('dog', 'MOSS  by Amy, 6', 11), 'kid2': drawing('cow', 'DAISY  by Jed', 12), 'kid3': drawing('cat', 'GINGER', 13),
    'kid4': drawing('sheep', 'my lamb, Kay 5', 14), 'kid5': drawing('horse', 'RUSTY  by Ben, 7', 15),
    'xray': xray(), 'book': booking(), 'duke': duke_card(),
    'joke': note((320, 112), ('No husbands on', 'the scale, please.'), 28),
    'door': write(paper((256, 160), (226, 220, 196)), ('VET', 'Please walk in'), 18, (font(62, 'georgiab'), font(28)), (40, 66, 48), gap=1.3),
    'calendar': calendar(), 'poster': poster(),
    'calls': note((256, 160), ('Night calls:', 'ring the bell,', 'then ring again.'), 28),
    'fridge': note((192, 192), ('MILK', 'Coffee!!', '(for Fridays)'), 28),
    'feed': note((256, 160), ('Night feeds', '10 and 2.', 'Water fresh.'), 28, (236, 236, 226)),
    'duke_bowl': labels(('DUKE',), (160, 64))[0],
}
for key, text in zip(('cage1', 'cage2', 'cage3', 'cage4', 'cage5'), ('PEPPER', 'TIBBY', 'BISCUIT', 'spare', 'MAJOR')):
    PAPERS[key] = labels((text,))[0]
for key, text in zip(('size1', 'size2', 'size3', 'size4', 'size5'), ('cat', 'small', 'medium', 'large', 'huge')):
    PAPERS[key] = labels((text,), (128, 56))[0]


def atlas(images, side=1024):
    """All papers on a few textures, so that they are few materials. Returns the textures and name -> (texture, u0, v0, u1, v1)."""
    sheets, rects, shelves = [], {}, []  # a shelf: [sheet, top, height, width used]
    for name, image in sorted(images.items(), key=lambda q: -q[1].height):
        shelf = next((q for q in shelves if q[3] + image.width <= side and image.height <= q[2]), None)
        if not shelf:
            top = shelves[-1][1] + shelves[-1][2] + 4 if shelves else 0
            if not sheets or top + image.height > side:
                sheets.append(Image.new('RGB', (side, side), (128, 128, 128)))
                top = 0
            shelf = [len(sheets) - 1, top, image.height, 0]
            shelves.append(shelf)
        i, y, x = shelf[0], shelf[1], shelf[3]
        sheets[i].paste(image, (x, y))
        rects[name] = ('ar_vet_papers%d' % i, (x + 0.5) / side, (y + 0.5) / side, (x + image.width - 0.5) / side,
                       (y + image.height - 0.5) / side)
        shelf[3] += image.width + 4
    assert len(sheets) <= 3
    return sheets, rects


SHEETS, RECTS = atlas(PAPERS)
for i, sheet in enumerate(SHEETS):
    p.texture('ar_vet_papers%d' % i, sheet)


# ---- our own models
def turn(degrees):
    a = math.radians(degrees)
    return np.array(((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1)))


def light(n, shade):
    k = shade * (1.0 if n[2] > 0.5 else 0.7 if n[2] < -0.5 else 0.94 if abs(n[1]) > 0.5 else 0.84)
    return (min(255, 186 * k), min(255, 128 * k))


class Mesh(flat.Model):
    def quad(self, corners, normal, texture, uv, shade=1.0):
        self.face(corners, normal, texture, uv, light(np.asarray(normal, float) / np.linalg.norm(normal), shade))

    def paint(self, corners, normal, colour, shade=1.0):
        c = np.asarray(corners, float)
        axis = int(np.argmax(np.abs(normal)))
        a, b = [i for i in range(3) if i != axis]
        low, size = c.min(0), np.ptp(c, axis=0) + 1e-6
        y, x = divmod(NAMES.index(colour), 4)
        uv = lambda pts: np.stack([(x + 0.12 + 0.76 * (pts[:, a] - low[a]) / size[a]) / 4,
                                   (y + 0.12 + 0.76 * (pts[:, b] - low[b]) / size[b]) / 4], 1)
        self.quad(c, normal, 'ar_vet_paint', uv, shade)

    def block(self, low, high, colour, skip='', shade=1.0, solid=False, texture=None, rate=1.0):
        """A box. skip: faces to leave out, of 'xXyYzZ'. colour is a swatch, or texture a texture of its own."""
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
        """Collision only: a box that people cannot walk through."""
        self.solid.boxes.append((*map(float, low), *map(float, high), 0, 0, 187, 0))

    def rod(self, start, end, radius, colour, sides=6, end_radius=None, both=False, caps=True, shade=1.15):
        a, b = np.asarray(start, float), np.asarray(end, float)
        axis = (b - a) / np.linalg.norm(b - a)
        x = np.cross(axis, (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0))
        x /= np.linalg.norm(x)
        y = np.cross(axis, x)
        ring = [x * math.cos(k) + y * math.sin(k) for k in np.arange(sides + 1) * 2 * math.pi / sides]
        far = radius if end_radius is None else end_radius
        for q, r in zip(ring, ring[1:]):
            out = (q + r) / 2
            face = [a + q * radius, a + r * radius, b + r * far, b + q * far]
            self.paint(face, out, colour, shade)
            if both:
                self.paint(face, -out, colour, shade * 0.85)
        if caps:
            self.paint([a + q * radius for q in ring[:-1]], -axis, colour, shade)
            self.paint([b + q * far for q in ring[:-1]], axis, colour, shade)

    def panel(self, centre, normal, width, height, name, shade=1.3, roll=0.0):
        """A paper of the atlas on a wall, or lying flat with its head towards -up (normal up: `roll` turns it)."""
        n = np.asarray(normal, float)
        if abs(n[2]) < 0.5:
            right = np.cross((0, 0, 1), n)
            up = np.array((0.0, 0.0, 1.0))
        else:
            up = np.array((0.0, 1.0, 0.0)) @ turn(roll)
            right = np.cross(up, n)
        if roll and abs(n[2]) < 0.5:
            a = math.radians(roll)
            right, up = right * math.cos(a) + up * math.sin(a), up * math.cos(a) - right * math.sin(a)
        c = np.asarray(centre, float)
        corners = [c + right * width / 2 * i + up * height / 2 * j for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        texture, u0, v0, u1, v1 = RECTS[name]
        table = {tuple(q.round(4)): uv for q, uv in zip(corners, ((u0, v0), (u1, v0), (u1, v1), (u0, v1)))}
        self.quad(corners, n, texture, lambda q: np.array([table[tuple(v.round(4))] for v in q]), shade)


EAST, WEST, NORTH, SOUTH, UP = (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1)

# ---- walls, floors and ceiling
shell = flat.Model(p)
WAIT, TREAT, NIGHT, HOME = 'wait', 'treat', 'night', 'home'


def wall(axis, at, span, facing, style, holes=()):
    """A wall face with the surfaces of its room. holes: (from, to, z from, z to)."""
    look = lambda base, top, texture, uv=None, v=None, shade=(168, 118): shell.wall(
        axis, at, span, top, facing, texture, holes, uv, v, base, True, shade)
    if style == WAIT:
        look(F, F + 1.05, 'ah_pnwainscot12', 0.8, (F, F + 1.05))
        look(F + 1.05, C, 'mcstraps_wall2', 0.45)
    elif style == TREAT:
        look(F, C, 'hs3_wall7', 0.9, (F, C), (160, 112))
    elif style == NIGHT:
        look(F, C, 'cj_white_wall2', 0.5, shade=(132, 92))
    else:
        look(F, C, 'ah_wpaper6', 0.8, shade=(170, 118))


def door_hole(a):
    """An opening of 0.89 x 2.07 m that begins at a."""
    return (a, a + 0.89, F - 1, DOOR)


TREAT_DOOR, NIGHT_DOOR, HOME_DOOR, FRONT_DOOR = -0.45, -0.20, -2.75, 2.34
# name, the axis through the wall, the outer face, the inner face, (from, to) along the wall, (sill, top) over the floor
WINDOWS = (('night', 1, -4.06, BACK, (-2.16, -1.14), (0.87, 2.33)), ('treat back', 1, -4.06, BACK, (2.52, 3.75), (0.93, 2.19)),
           ('home', 0, -5.50, LEFT, (-3.33, -1.97), (0.87, 2.26)), ('treat north', 0, 5.50, RIGHT, (-1.62, -0.27), (0.87, 2.26)),
           ('treat front', 1, 1.49, FRONT, (3.06, 4.42), (0.87, 2.26)))


def hole(name):
    w = next(w for w in WINDOWS if w[0] == name)
    return (*w[4], F + w[5][0], F + w[5][1])


# the vet's room
wall(0, LEFT, (BACK, FRONT), 1, HOME, [hole('home')])
wall(1, BACK, (LEFT, PW), 1, HOME)
wall(1, FRONT, (LEFT, PW), -1, HOME)
wall(0, PW, (BACK, FRONT), -1, HOME, [door_hole(HOME_DOOR)])
# overnight room
wall(0, PW + T, (BACK, PN), 1, NIGHT, [door_hole(HOME_DOOR)])
wall(1, BACK, (PW + T, PE), 1, NIGHT, [hole('night')])
wall(0, PE, (BACK, PN), -1, NIGHT)
wall(1, PN, (PW + T, PE), -1, NIGHT, [door_hole(NIGHT_DOOR)])
# waiting room with the porch
wall(1, PN + T, (PW + T, PE), 1, WAIT, [door_hole(NIGHT_DOOR)])
wall(0, PW + T, (PN + T, FRONT), 1, WAIT)
wall(1, FRONT, (PW + T, PORCH_W), -1, WAIT)
wall(0, PORCH_W, (FRONT, PORCH_N), 1, WAIT, [door_hole(FRONT_DOOR)])
wall(1, PORCH_N, (PORCH_W, PORCH_E), -1, WAIT)
wall(0, PORCH_E, (FRONT, PORCH_N), -1, WAIT)
wall(1, FRONT, (PORCH_E, PE), -1, WAIT)
wall(0, PE, (PN + T, FRONT), -1, WAIT, [door_hole(TREAT_DOOR)])
# treatment room
wall(0, PE + T, (BACK, FRONT), 1, TREAT, [door_hole(TREAT_DOOR)])
wall(0, RIGHT, (BACK, FRONT), -1, TREAT, [hole('treat north')])
wall(1, BACK, (PE + T, RIGHT), 1, TREAT, [hole('treat back')])
wall(1, FRONT, (PE + T, RIGHT), -1, TREAT, [hole('treat front')])

FLOORS = (((LEFT, BACK, PW, FRONT), 'mp_apt1_roomfloor', 0.6), ((PW + T, BACK, PE, PN), 'ws_stationfloor', 0.6),
          ((PW + T, PN + T, PE, FRONT), 'ws_stationfloor', 0.6), ((PORCH_W, FRONT, PORCH_E, PORCH_N), 'ws_stationfloor', 0.6),
          ((PE + T, BACK, RIGHT, FRONT), 'hs2_floor1', 1.1))
for (x0, y0, x1, y1), texture, rate in FLOORS:
    for x in np.arange(x0, x1 - 1e-6, 1.6):
        for y in np.arange(y0, y1 - 1e-6, 1.6):
            a, b = (x, y), (min(x + 1.6, x1), min(y + 1.6, y1))
            shell.rect(2, F, a, b, 1, texture, rate, (176, 122), True)
            shell.rect(2, C, a, b, -1, 'mp_apt1_ceiling', 0.45, (150, 110))

# the floor and the three other sides of each doorway, and a wooden frame on both faces
trim = Mesh(p)
for axis, at, start in ((0, PW, HOME_DOOR), (1, PN, NIGHT_DOOR), (0, PE, TREAT_DOOR)):
    shell.reveal(axis, (start, start + 0.89, F, DOOR), at, at + T, 'ah_rywood')
    for face, d in ((at, -0.014), (at + T, 0.014)):
        for s0, s1, z0, z1 in ((start - 0.07, start, F, DOOR + 0.07), (start + 0.89, start + 0.96, F, DOOR + 0.07),
                               (start, start + 0.89, DOOR, DOOR + 0.07)):
            low, high = [0, 0, z0], [0, 0, z1]
            low[axis], high[axis] = sorted((face, face + d))
            low[1 - axis], high[1 - axis] = s0, s1
            trim.block(low, high, None, texture='ah_rywood')

# The front door is in the porch wall. Wood closes what the old door's recess leaves open around it.
for y0, y1, z0, z1 in ((2.19, FRONT_DOOR, F, 0.44), (FRONT_DOOR + 0.89, 3.38, F, 0.44), (FRONT_DOOR, FRONT_DOOR + 0.89, DOOR, 0.44)):
    trim.block((-2.22, y0, z0), (PORCH_W + 0.012, y1, z1), None, texture='ah_rywood', solid=True)
shell.rect(2, F, (-2.22, FRONT_DOOR), (PORCH_W, FRONT_DOOR + 0.89), 1, 'ah_rywood', 1.0, (168, 118), True)

# ---- windows
for name, axis, outer, inner, (s, e), (sill, top) in WINDOWS:
    facing = {(1, True): 90, (1, False): 270, (0, True): 0, (0, False): 180}[axis, outer < inner]
    at = ((s + e) / 2, inner, F) if axis == 1 else (inner, (s + e) / 2, F)
    drapes = {'home': 'open', 'treat back': 'blind', 'treat north': 'blind', 'treat front': 'blind', 'night': 'blind'}[name]
    sets.window(p, at, facing, width=e - s, sill=sill, height=top - sill, wall=abs(outer - inner), drapes=drapes,
                cloth_colour=(170, 190, 150))

# ---- the waiting room
things = Mesh(p)

# a bench on the porch wall, looking down the room towards the treatment room
BENCH = (-0.95, 0.55)
for x in (BENCH[0] + 0.05, BENCH[1] - 0.11):
    things.block((x, 3.62, F), (x + 0.06, 3.70, F + 0.40), None, texture='ah_rywood')
    things.block((x, 4.00, F), (x + 0.06, PORCH_N, F + 0.90), None, texture='ah_rywood')
for i in range(3):
    things.block((BENCH[0], 3.60 + i * 0.15, F + 0.40), (BENCH[1], 3.73 + i * 0.15, F + 0.45), None, texture='cj_wood1')
for z in (0.62, 0.80):
    things.block((BENCH[0], 4.01, F + z), (BENCH[1], 4.05, F + z + 0.12), None, texture='cj_wood1')
things.stop((BENCH[0], 3.6, F), (BENCH[1], PORCH_N, F + 0.5))

# the scale for large dogs, against the wall of the overnight room
things.block((1.02, -1.33, F), (2.04, -0.72, F + 0.08), 'steel', solid=True)
things.block((1.08, -1.28, F + 0.08), (1.98, -0.77, F + 0.095), 'rubber', skip='z')
things.block((2.05, -1.33, F), (2.14, -1.24, F + 1.15), 'steel')
things.block((1.93, -1.335, F + 1.15), (2.18, -1.23, F + 1.40), 'white')
things.rod((2.055, -1.23, F + 1.275), (2.055, -1.215, F + 1.275), 0.095, 'cream', 12, shade=1.4)
things.block((2.05, -1.215, F + 1.27), (2.06, -1.212, F + 1.35), 'red')
things.panel((1.52, PN + T + 0.005, F + 1.12), NORTH, 0.46, 0.161, 'joke', roll=-3)

# leaflets in a wire rack, and the night-call note under it
x = PORCH_E - 0.004
things.block((x - 0.03, 3.20, F + 1.12), (x, 4.0, F + 1.16), 'dark')
for i, name in enumerate(('leaf1', 'leaf2', 'leaf3')):
    y = 3.78 - i * 0.25
    things.panel((x - 0.022, y, F + 1.34), WEST, 0.2, 0.32, name)
    things.block((x - 0.045, y - 0.11, F + 1.16), (x - 0.028, y + 0.11, F + 1.22), 'dark')
things.panel((x - 0.004, 1.95, F + 1.55), WEST, 0.36, 0.225, 'calls', roll=2)

# the wall above the bench: a poster, a clock and the calendar
y = PORCH_N
things.block((-0.98, y - 0.02, F + 1.29), (0.02, y, F + 1.95), None, texture='cj_wood1', skip='Y')
things.panel((-0.48, y - 0.026, F + 1.62), SOUTH, 0.90, 0.60, 'poster')
things.rod((0.38, y - 0.04, F + 1.92), (0.38, y, F + 1.92), 0.16, 'dark', 16, shade=1.3)
things.rod((0.38, y - 0.045, F + 1.92), (0.38, y - 0.04, F + 1.92), 0.135, 'white', 16, shade=1.45)
things.block((0.372, y - 0.05, F + 1.915), (0.388, y - 0.046, F + 2.02), 'dark', skip='Y')
things.block((0.38, y - 0.05, F + 1.912), (0.455, y - 0.046, F + 1.928), 'dark', skip='Y')
things.panel((0.98, y - 0.006, F + 1.55), SOUTH, 0.33, 0.44, 'calendar')

# the board with thank-you cards above the chairs
x = PW + T
things.block((x, -1.05, F + 1.20), (x + 0.02, 0.85, F + 2.10), None, texture='cj_wood1', skip='x')
things.block((x + 0.02, -1.0, F + 1.25), (x + 0.028, 0.80, F + 2.05), 'felt', skip='x')
for i, (y, z, roll) in enumerate(((-0.72, 1.82, 4), (-0.28, 1.58, -3), (0.14, 1.84, -5), (0.55, 1.55, 3))):
    things.panel((x + 0.031 + i * 0.001, y, F + z), EAST, 0.40, 0.40, 'card%d' % (i + 1), roll=roll)
    things.block((x + 0.033, y - 0.012, F + z + 0.17), (x + 0.045, y + 0.012, F + z + 0.195), ('red', 'blue', 'green', 'mustard')[i])

# the row of children's drawings on the wall of the overnight room, over the string that holds them
y = PN + T
things.block((-2.2, y, F + 1.775), (-0.33, y + 0.004, F + 1.785), 'brown')
for i, name in enumerate(('kid1', 'kid2', 'kid3', 'kid4', 'kid5')):
    cx, roll = -2.04 + i * 0.38, (3, -4, 2, -2, 4)[i]
    things.panel((cx, y + 0.006 + i * 0.001, F + 1.62), NORTH, 0.34, 0.265, name, roll=roll)
    things.block((cx - 0.012, y + 0.006, F + 1.755), (cx + 0.012, y + 0.022, F + 1.80), 'mustard')

# a coat peg and umbrella beside the front door, and a mat before it
things.rod((-2.02, 3.62, F), (-2.02, 3.62, F + 1.75), 0.028, 'brown')
things.rod((-2.02, 3.62, F), (-2.02, 3.62, F + 0.04), 0.2, 'brown', 10)
for dx, dy in ((0.1, 0), (-0.04, 0.1), (-0.04, -0.1)):
    things.rod((-2.02, 3.62, F + 1.62), (-2.02 + dx, 3.62 + dy, F + 1.72), 0.012, 'brown')
# a rolled umbrella, hung by its handle
things.rod((-1.91, 3.62, F + 1.45), (-1.91, 3.62, F + 0.78), 0.055, 'green', 8, end_radius=0.015)
things.rod((-1.91, 3.62, F + 0.78), (-1.91, 3.62, F + 0.66), 0.008, 'dark', 5)
things.rod((-1.91, 3.62, F + 1.45), (-1.91, 3.62, F + 1.68), 0.013, 'brown')
things.stop((-2.08, 3.45, F), (-1.75, 3.8, F + 1.0))
things.block((-1.98, 2.36, F), (-1.38, 3.2, F + 0.012), 'felt', skip='z')


def hat(x, y, z):
    """A brown felt hat."""
    things.rod((x, y, z), (x, y, z + 0.015), 0.17, 'felt', 14, shade=1.3)
    things.rod((x, y, z + 0.015), (x, y, z + 0.12), 0.10, 'felt', 12, end_radius=0.082, shade=1.2)
    things.rod((x, y, z + 0.015), (x, y, z + 0.045), 0.104, 'dark', 12, end_radius=0.1)
    things.block((x - 0.07, y - 0.012, z + 0.12), (x + 0.07, y + 0.012, z + 0.126), 'dark', skip='z')


# the counter's papers: the appointment book and the card of the dog who comes on Fridays
TOP = F + 1.04
things.block((0.66, 1.88, TOP), (1.08, 2.54, TOP + 0.022), 'red', skip='z')
things.panel((0.87, 2.21, TOP + 0.024), UP, 0.62, 0.39, 'book', roll=90)
things.panel((0.87, 1.68, TOP + 0.005), UP, 0.27, 0.18, 'duke', roll=72)
things.rod((0.76, 2.60, TOP + 0.008), (0.90, 2.66, TOP + 0.008), 0.006, 'blue')
things.rod((1.0, 2.68, TOP), (1.0, 2.68, TOP + 0.1), 0.042, 'white', 10)  # the coffee mug
things.rod((1.0, 2.68, TOP + 0.1), (1.0, 2.68, TOP + 0.101), 0.035, 'felt', 10)

# Duke's water bowl, by the chairs
things.rod((-1.95, 1.08, F), (-1.95, 1.08, F + 0.075), 0.15, 'steel', 12, end_radius=0.11)
things.rod((-1.95, 1.08, F + 0.076), (-1.95, 1.08, F + 0.077), 0.095, 'blue', 12)
things.panel((-1.806, 1.08, F + 0.04), (1, 0, 0.25), 0.11, 0.044, 'duke_bowl')

# ---- the treatment room
TX, TY = 3.85, -1.45
# the steel table with a shelf below, its long side along y
things.block((TX - 0.34, TY - 0.66, F + 0.86), (TX + 0.34, TY + 0.66, F + 0.90), None, texture='metalic_64')
things.block((TX - 0.27, TY - 0.55, F + 0.30), (TX + 0.27, TY + 0.55, F + 0.33), None, texture='metalic_64')
for dx in (-0.29, 0.29):
    for dy in (-0.58, 0.58):
        things.rod((TX + dx, TY + dy, F), (TX + dx, TY + dy, F + 0.86), 0.022, 'steel')
for dy in (-0.66, 0.645):
    things.block((TX - 0.34, TY + dy, F + 0.90), (TX + 0.34, TY + dy + 0.015, F + 0.915), 'steel')
things.stop((TX - 0.34, TY - 0.66, F), (TX + 0.34, TY + 0.66, F + 0.92))
things.block((TX - 0.22, TY - 0.45, F + 0.33), (TX + 0.2, TY - 0.1, F + 0.43), 'green')      # folded towels
things.block((TX - 0.2, TY - 0.43, F + 0.43), (TX + 0.18, TY - 0.12, F + 0.50), 'white')
things.block((TX - 0.16, TY + 0.36, F + 0.902), (TX + 0.16, TY + 0.58, F + 0.915), 'steel')   # a tray with instruments
for i in range(3):
    things.block((TX - 0.12 + i * 0.09, TY + 0.39, F + 0.915), (TX - 0.105 + i * 0.09, TY + 0.55, F + 0.928), 'dark')
# the lamp over the table, on an arm from the ceiling
things.rod((TX, TY, C), (TX, TY, C - 0.34), 0.02, 'steel')
things.rod((TX, TY, C - 0.34), (TX, TY, C - 0.52), 0.09, 'white', 14, end_radius=0.27, both=True, caps=False, shade=1.3)
things.rod((TX, TY, C - 0.34), (TX, TY, C - 0.355), 0.09, 'white', 14)
things.rod((TX, TY, C - 0.49), (TX, TY, C - 0.50), 0.15, 'glow', 14, shade=2.0)

panes = []  # one for each cupboard


def cupboard(y0, y1, seed):
    """A white medicine cupboard with glass doors on the north wall, its front towards -x."""
    rng = np.random.default_rng(seed)
    glass = Mesh(p)
    panes.append(glass)
    x1, x0, z0, z1 = RIGHT, RIGHT - 0.40, F + 0.0, F + 1.95
    things.block((x0, y0, z0), (x1, y1, F + 0.85), 'white', skip='X')                          # closed base
    for y in (y0, y1 - 0.03):
        things.block((x0, y, F + 0.85), (x1, y + 0.03, z1), 'white', skip='Xz')
    things.block((x0, y0, z1), (x1, y1, z1 + 0.04), 'white', skip='X')
    things.block((x1 - 0.02, y0 + 0.03, F + 0.85), (x1 - 0.005, y1 - 0.03, z1), 'sage', skip='XyY')
    middle = (y0 + y1) / 2
    things.block((x0 - 0.006, middle - 0.006, F + 0.06), (x0, middle + 0.006, F + 0.80), 'steel', skip='X')
    for dy in (-0.07, 0.07):
        things.block((x0 - 0.025, middle + dy - 0.008, F + 0.62), (x0, middle + dy + 0.008, F + 0.72), 'steel')
    for shelf in (0.85, 1.22, 1.58):
        things.block((x0 + 0.03, y0 + 0.03, F + shelf), (x1 - 0.02, y1 - 0.03, F + shelf + 0.02), 'white', skip='Xz')
        y = y0 + 0.11
        while y < y1 - 0.12:
            r, high = rng.uniform(0.035, 0.06), rng.uniform(0.1, 0.24)
            colour = ('white', 'brown', 'brown', 'blue', 'green', 'cream')[rng.integers(6)]
            things.rod((x0 + 0.17, y, F + shelf + 0.02), (x0 + 0.17, y, F + shelf + 0.02 + high), r, colour, 7)
            things.rod((x0 + 0.17, y, F + shelf + 0.02 + high), (x0 + 0.17, y, F + shelf + 0.05 + high), r * 0.55, 'dark', 6)
            y += r + rng.uniform(0.075, 0.12)
    for a, b in ((y0 + 0.03, middle - 0.008), (middle + 0.008, y1 - 0.03)):
        for s0, s1, h0, h1 in ((a, a + 0.035, 0.87, 1.95), (b - 0.035, b, 0.87, 1.95), (a, b, 0.87, 0.905), (a, b, 1.915, 1.95)):
            things.block((x0 - 0.004, s0, F + h0), (x0 + 0.016, s1, F + h1), 'white')
        glass.quad([(x0 + 0.005, a, F + 0.87), (x0 + 0.005, b, F + 0.87), (x0 + 0.005, b, F + 1.95), (x0 + 0.005, a, F + 1.95)], WEST,
                   'a51_glass', lambda q: np.stack([q[:, 1], -q[:, 2]], 1), 1.4)
    things.stop((x0, y0, F), (x1, y1, z1))


cupboard(-3.72, -2.80, 3)
cupboard(-2.78, -1.74, 7)

# the worktop with the microscope, beside the basin
things.block((2.34, BACK, F + 0.80), (3.0, -3.36, F + 0.85), 'white')
things.block((2.36, BACK, F), (2.98, -3.40, F + 0.80), 'sage', skip='yz', solid=True)
things.block((2.58, -3.80, F + 0.85), (2.78, -3.55, F + 0.88), 'dark')                  # microscope
things.block((2.655, -3.80, F + 0.88), (2.705, -3.74, F + 1.14), 'dark')
things.rod((2.68, -3.63, F + 1.02), (2.68, -3.73, F + 1.19), 0.028, 'steel')
things.block((2.62, -3.68, F + 0.965), (2.74, -3.58, F + 0.98), 'dark')
for i, colour in enumerate(('blue', 'brown', 'white')):
    things.rod((2.42 + i * 0.01, -3.82 + i * 0.13, F + 0.85), (2.42 + i * 0.01, -3.82 + i * 0.13, F + 0.99), 0.038, colour, 7)
# soap and a towel by the basin
things.block((4.98, BACK, F + 1.15), (5.10, BACK + 0.07, F + 1.34), 'white')
things.block((4.25, BACK, F + 1.45), (4.75, BACK + 0.04, F + 1.48), 'steel')
things.block((4.32, BACK + 0.02, F + 1.08), (4.62, BACK + 0.06, F + 1.47), 'white')
# a pedal bin
things.rod((2.55, -2.95, F), (2.55, -2.95, F + 0.45), 0.17, 'steel', 12)
things.rod((2.55, -2.95, F + 0.45), (2.55, -2.95, F + 0.49), 0.18, 'dark', 12)
things.stop((2.38, -3.12, F), (2.72, -2.78, F + 0.5))

# the X-ray viewer on the wall beside the door, its light box and the film
x = PE + T
things.block((x, -2.87, F + 1.02), (x + 0.07, -1.73, F + 1.88), 'steel', skip='x')
things.block((x + 0.07, -2.82, F + 1.07), (x + 0.075, -1.78, F + 1.83), 'glow', skip='x', shade=1.8)
things.panel((x + 0.079, -2.30, F + 1.45), EAST, 0.96, 0.66, 'xray', shade=1.9)
for y in (-2.65, -1.95):
    things.block((x + 0.075, y - 0.025, F + 1.775), (x + 0.095, y + 0.025, F + 1.815), 'dark', skip='x')

# the cone collars on their hooks, from the cat to the calf
for i, (y, z, r, size) in enumerate(((0.02, 1.72, 0.085, 'size1'), (0.36, 1.72, 0.115, 'size2'), (0.82, 1.72, 0.15, 'size3'),
                                      (0.14, 1.17, 0.18, 'size4'), (0.80, 1.14, 0.23, 'size5'))):
    things.rod((RIGHT - 0.02, y, F + z), (RIGHT - 0.17, y, F + z), r * 0.45, 'cone', 12, end_radius=r, both=True, caps=False, shade=1.25)
    things.rod((RIGHT - 0.168, y, F + z), (RIGHT - 0.175, y, F + z), r * 1.02, 'blue', 12, end_radius=r * 1.02, caps=False, both=True)
    things.block((RIGHT - 0.04, y - 0.008, F + z + r * 0.45), (RIGHT, y + 0.008, F + z + r * 0.45 + 0.04), 'dark', skip='X')
    things.block((RIGHT - 0.155, y - 0.074, F + z - r - 0.09), (RIGHT - 0.14, y + 0.074, F + z - r - 0.02), 'white', skip='x')
    things.panel((RIGHT - 0.158, y, F + z - r - 0.055), WEST, 0.14, 0.062, size)

# a stool for the owner of the patient
things.rod((3.0, 0.75, F + 0.44), (3.0, 0.75, F + 0.49), 0.19, 'dark', 12)
for dx, dy in ((0.11, 0.11), (-0.11, 0.11), (0.11, -0.11), (-0.11, -0.11)):
    things.rod((3.0 + dx, 0.75 + dy, F), (3.0 + dx * 0.7, 0.75 + dy * 0.7, F + 0.44), 0.016, 'steel')
things.stop((2.82, 0.57, F), (3.18, 0.93, F + 0.49))

# ---- the overnight room
FRONT_OF_CAGE = -3.22


def bowl(x, y, z, fill):
    things.rod((x, y, z), (x, y, z + 0.055), 0.085, 'steel', 10, end_radius=0.065)
    things.rod((x, y, z + 0.056), (x, y, z + 0.057), 0.055, fill, 10)


def cage(x0, x1, z0, z1, blanket, card_name=None):
    """A steel cage with a barred door, against the back wall."""
    y0, y1 = BACK + 0.02, FRONT_OF_CAGE
    things.block((x0, y0, z0), (x1, y1, z0 + 0.025), 'steel')
    things.block((x0, y0, z1 - 0.025), (x1, y1, z1), 'steel')
    for x in (x0, x1 - 0.015):
        things.block((x, y0, z0 + 0.025), (x + 0.015, y1, z1 - 0.025), 'steel', skip='zZ')
    for x in np.arange(x0 + 0.085, x1 - 0.05, 0.085):
        things.block((x, y1 - 0.012, z0 + 0.025), (x + 0.009, y1, z1 - 0.025), 'iron', skip='zZ')
    things.block((x0, y1 - 0.016, (z0 + z1) / 2), (x1, y1 + 0.002, (z0 + z1) / 2 + 0.016), 'iron')
    things.block((x1 - 0.07, y1 - 0.02, (z0 + z1) / 2 - 0.03), (x1 - 0.045, y1 + 0.008, (z0 + z1) / 2 + 0.03), 'dark')
    things.block((x0 + 0.06, y0 + 0.04, z0 + 0.025), (x0 + (x1 - x0) * 0.62, y1 - 0.1, z0 + 0.075), blanket, skip='z')
    bowl(x1 - 0.16, y1 - 0.14, z0 + 0.025, 'blue')
    if card_name:
        things.panel(((x0 + x1) / 2, y1 + 0.006, z1 - 0.085), NORTH, 0.27, 0.09, card_name)


cage(-2.18, -1.10, F + 0.06, F + 0.82, 'mustard', 'cage5')        # the large one, below the window
for i, (name_low, name_high, a, b) in enumerate((('cage1', 'cage2', 'red', 'green'), (None, 'cage3', 'blue', 'mustard'), ('cage4', None, 'pink', 'blue'))):
    x0 = -1.06 + i * 0.90
    cage(x0, x0 + 0.88, F + 0.06, F + 0.74, a, name_low)
    cage(x0, x0 + 0.88, F + 0.78, F + 1.46, b, name_high)
things.stop((-2.2, BACK, F), (1.66, FRONT_OF_CAGE, F + 1.46))
for x0, x1 in ((-2.18, -1.10), (-1.06, 1.62)):
    things.block((x0, BACK + 0.02, F), (x1, FRONT_OF_CAGE - 0.05, F + 0.06), 'dark', skip='z')

# shelves with folded blankets and tins of food beside the cages
for z in (0.45, 0.95, 1.45):
    things.block((1.70, BACK, F + z), (PE, -3.45, F + z + 0.03), None, texture='cj_wood1')
for z, colour in ((0.48, 'red'), (0.56, 'mustard'), (0.98, 'green'), (1.06, 'cream'), (1.14, 'blue')):
    things.block((1.76, BACK + 0.04, F + z), (2.12, -3.50, F + z + 0.075), colour)
for i in range(4):
    for z in (1.48,):
        things.rod((1.78 + i * 0.11, -3.66, F + z), (1.78 + i * 0.11, -3.66, F + z + 0.13), 0.048, ('red', 'green')[i % 2], 8)
things.stop((1.70, BACK, F), (PE, -3.45, F + 1.6))
things.panel((PE - 0.006, -2.55, F + 1.35), WEST, 0.34, 0.21, 'feed', roll=-2)
# leads on hooks
x = PE - 0.004
things.block((x - 0.03, -2.2, F + 1.62), (x, -1.75, F + 1.68), None, texture='cj_wood1')
for i, (y, colour) in enumerate(((-2.12, 'red'), (-1.98, 'brown'), (-1.84, 'blue'))):
    for dy in (-0.028, 0.028):
        things.rod((x - 0.045, y, F + 1.63), (x - 0.045, y + dy, F + 1.05 - i * 0.06), 0.011, colour, 5)
    things.rod((x - 0.045, y - 0.028, F + 1.05 - i * 0.06), (x - 0.045, y + 0.028, F + 1.05 - i * 0.06), 0.011, colour, 5)

# sacks of feed against the wall, and the broom for the floor
for x0, high, colour in ((-1.75, 0.62, 'cream'), (-1.30, 0.55, 'sage')):
    things.block((x0, PN - 0.30, F), (x0 + 0.40, PN - 0.02, F + high), colour, skip='z', solid=True)
    things.block((x0 + 0.05, PN - 0.26, F + high), (x0 + 0.35, PN - 0.06, F + high + 0.08), colour, skip='z', shade=0.85)
    things.block((x0 + 0.06, PN - 0.303, F + high * 0.4), (x0 + 0.34, PN - 0.30, F + high * 0.7), 'brown', skip='Y')
things.rod((1.55, PN - 0.22, F + 0.1), (1.62, PN - 0.03, F + 1.45), 0.016, 'brown')
things.block((1.38, PN - 0.30, F), (1.72, PN - 0.14, F + 0.11), 'straw', skip='z')

# ---- the vet's room
x = PW


def flat_piece(points, thick, colour):
    """A piece that hangs before the wall: its outline in (y, height), and how far it stands out."""
    front = [(x - thick, y, F + z) for y, z in points]
    things.paint(front, WEST, colour, 1.15)
    for (y0, z0), (y1, z1) in zip(points, points[1:] + points[:1]):
        side = [(x - thick, y0, F + z0), (x - thick, y1, F + z1), (x - 0.01, y1, F + z1), (x - 0.01, y0, F + z0)]
        n = np.cross(np.subtract(side[1], side[0]), np.subtract(side[2], side[0]))
        middle = np.mean([(x, q, F + r) for q, r in points], axis=0)
        things.paint(side, n if np.dot(np.mean(side, axis=0) - middle, n) > 0 else -n, colour, 0.8)


# a waxed coat on a peg, and boots below
COAT = 0.28  # its middle, along the wall
things.block((x - 0.03, COAT - 0.33, F + 1.66), (x, COAT + 0.33, F + 1.74), None, texture='cj_wood1')
things.rod((x - 0.02, COAT, F + 1.70), (x - 0.11, COAT, F + 1.73), 0.012, 'dark')
flat_piece([(COAT - 0.07, 1.70), (COAT + 0.07, 1.70), (COAT + 0.21, 1.55), (COAT + 0.18, 1.12), (COAT + 0.24, 0.66), (COAT - 0.24, 0.66),
            (COAT - 0.18, 1.12), (COAT - 0.21, 1.55)], 0.11, 'brown')
for side in (-1, 1):
    things.rod((x - 0.10, COAT + side * 0.19, F + 1.52), (x - 0.10, COAT + side * 0.27, F + 0.88), 0.058, 'brown', 7, end_radius=0.042)
    flat_piece([(COAT, 1.50), (COAT + side * 0.11, 1.64), (COAT + side * 0.04, 1.70)], 0.125, 'felt')
for z in (1.38, 1.18, 0.98):
    things.block((x - 0.118, COAT - 0.012, F + z), (x - 0.11, COAT + 0.012, F + z + 0.024), 'dark', skip='X')
for y in (COAT - 0.13, COAT + 0.07):
    things.rod((x - 0.14, y, F), (x - 0.14, y, F + 0.34), 0.062, 'rubber', 8)
    things.block((x - 0.34, y - 0.062, F), (x - 0.14, y + 0.062, F + 0.11), 'rubber')
# the plate and the cup that wait on the draining board of the sink
DRAINER = F + 1.058
things.rod((-2.78, 0.96, DRAINER), (-2.78, 0.96, DRAINER + 0.013), 0.096, 'white', 14, end_radius=0.12)
things.block((-2.85, 0.91, DRAINER + 0.014), (-2.72, 1.0, DRAINER + 0.038), 'mustard', skip='z')
things.block((-2.85, 0.91, DRAINER + 0.038), (-2.72, 1.0, DRAINER + 0.053), 'brown', skip='z')
things.rod((-2.60, 1.06, DRAINER), (-2.60, 1.06, DRAINER + 0.09), 0.042, 'red', 10)
# a small table beside the armchair, with a mug and a journal
things.rod((-4.95, -0.02, F + 0.52), (-4.95, -0.02, F + 0.55), 0.22, 'brown', 14)
things.rod((-4.95, -0.02, F), (-4.95, -0.02, F + 0.52), 0.035, 'brown')
things.rod((-4.95, -0.02, F), (-4.95, -0.02, F + 0.03), 0.15, 'brown', 10)
things.rod((-4.88, 0.06, F + 0.55), (-4.88, 0.06, F + 0.65), 0.042, 'white', 10)
things.block((-5.11, -0.17, F + 0.55), (-4.91, 0.07, F + 0.565), 'cream', skip='z')
things.stop((-5.17, -0.24, F), (-4.73, 0.2, F + 0.55))
things.block((-4.25, -1.45, F), (-3.05, 0.05, F + 0.012), 'red', skip='z')            # a plain rug
things.block((-4.17, -1.37, F + 0.012), (-3.13, -0.03, F + 0.015), 'mustard', skip='z')
things.block((-4.07, -1.27, F + 0.015), (-3.23, -0.13, F + 0.017), 'red', skip='z')

# ---- outside: the sign on the road side, and the holding stall under the porch roof
outside = Mesh(p)
outside.block((-4.85, 1.49, F + 1.30), (-2.75, 1.52, F + 2.02), None, texture='cj_wood1', skip='y')
outside.panel((-3.8, 1.526, F + 1.66), NORTH, 1.98, 0.66, 'sign', shade=1.1)
# a small board beside the door, for people who come up from the yard
outside.block((-2.36, 1.55, F + 1.30), (-2.335, 2.17, F + 1.72), None, texture='cj_wood1', skip='X')
outside.panel((-2.366, 1.86, F + 1.51), WEST, 0.56, 0.35, 'door', shade=1.1)
stall = Mesh(p)
SX0, SX1, SY0, SY1 = -0.70, 2.10, 4.62, 6.80
G = GROUND


def boards(low, high):
    stall.block(low, high, None, texture='cj_wood1', solid=True, rate=0.9, shade=0.55)


for x, y in ((SX0, SY0), (SX1 - 0.1, SY0), (SX0, SY1 - 0.1), (SX1 - 0.1, SY1 - 0.1), (SX0, 5.40), (SX0, 6.30)):
    stall.block((x, y, G), (x + 0.1, y + 0.1, G + 1.38), None, texture='cj_wood1', solid=True, shade=0.45)
for z in (0.12, 0.45, 0.78, 1.08):
    boards((SX0 + 0.1, SY1 - 0.05, G + z), (SX1 - 0.1, SY1, G + z + 0.24))
    boards((SX1 - 0.05, SY0 + 0.1, G + z), (SX1, SY1 - 0.1, G + z + 0.24))
    boards((SX0, SY0 + 0.1, G + z), (SX0 + 0.05, 5.40, G + z + 0.24))
    boards((SX0, 6.40, G + z), (SX0 + 0.05, SY1 - 0.1, G + z + 0.24))
# the half door, shut, with its brace and latch
boards((SX0 + 0.005, 5.51, G + 0.08), (SX0 + 0.055, 6.29, G + 1.26))
for z in (0.25, 1.05):
    stall.block((SX0 - 0.012, 5.53, G + z), (SX0 + 0.005, 6.27, G + z + 0.09), 'dark', skip='X')
stall.block((SX0 - 0.03, 5.49, G + 0.98), (SX0, 5.61, G + 1.02), 'dark')
stall.block((SX0 + 0.05, SY0 + 0.02, G + 0.008), (SX1 - 0.05, SY1 - 0.05, G + 0.025), 'straw', skip='z', shade=0.55)
for i in range(70):
    rng = np.random.default_rng(100 + i)
    x, y, a = rng.uniform(SX0 + 0.25, SX1 - 0.25), rng.uniform(SY0 + 0.25, SY1 - 0.25), rng.uniform(0, math.pi)
    u, v = np.array((math.cos(a), math.sin(a), 0)) * 0.16, np.array((-math.sin(a), math.cos(a), 0)) * 0.012
    q = np.array((x, y, G + 0.05 + rng.uniform(0, 0.02)))
    stall.paint([q - u - v, q + u - v, q + u + v, q - u + v], UP, ('straw', 'straw', 'mustard')[i % 3], 0.75)
# a water trough and a hay rack
stall.block((SX1 - 0.45, SY0 + 0.3, G), (SX1 - 0.07, SY0 + 1.2, G + 0.38), 'steel', skip='Zz')
stall.block((SX1 - 0.42, SY0 + 0.33, G + 0.2), (SX1 - 0.1, SY0 + 1.17, G + 0.3), 'blue', skip='z')
for x, y, far_x, far_y, normal in ((SX1 - 0.45, SY0 + 0.3, SX1 - 0.45, SY0 + 1.2, (1, 0, 0)), (SX1 - 0.07, SY0 + 0.3, SX1 - 0.07, SY0 + 1.2, (-1, 0, 0)),
                                   (SX1 - 0.45, SY0 + 0.3, SX1 - 0.07, SY0 + 0.3, (0, 1, 0)), (SX1 - 0.45, SY0 + 1.2, SX1 - 0.07, SY0 + 1.2, (0, -1, 0))):
    stall.paint([(x, y, G + 0.2), (far_x, far_y, G + 0.2), (far_x, far_y, G + 0.38), (x, y, G + 0.38)], normal, 'steel', 0.7)  # the inside
for i in range(8):
    y = SY0 + 1.45 + i * 0.07
    stall.rod((SX1 - 0.08, y, G + 0.55), (SX1 - 0.3, y, G + 1.05), 0.012, 'dark', 4)
stall.block((SX1 - 0.24, SY0 + 1.42, G + 0.62), (SX1 - 0.06, SY0 + 1.98, G + 0.92), 'straw')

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


# three chairs that look at the door of the treatment room
CHAIRS = ((-1.95, -0.92), (-1.95, -0.24), (-1.95, 0.44))
for x, y in CHAIRS:
    chair = stand(1720, x, y, 90)
    things.stop(*outline(chair))
SEAT = 0.50  # the height of the seat of chair 1720
hat(CHAIRS[1][0] + 0.02, CHAIRS[1][1], F + SEAT)
stand(2523, 4.50, BACK + 0.30, 180)                       # the basin with its taps, beside the window

sets.counter(p, (1.28, 2.1, F), 180, width=1.2, style='slats', till=False, items=(), top_colour=(150, 120, 92))
# the vet's room: bed, armchair, bookshelf and the kitchen corner
sets.bed(p, (-4.45, BACK, F), 90, model=1796, stands=0, rug=None, seed=2)
sets.kitchen(p, (-3.56, FRONT, F), 270, units=('fridge', 'sink'), style='green', wall_shelf=False, things=0)
sets.cooker(p, (-5.05, FRONT - 0.02, F), 270)
armchair = stand(1735, -4.80, -0.90, 90)                # looks at the bookshelf
shelf = stand(1742, PW - 0.20, -0.98, -90)
things.stop(*outline(armchair))
things.panel((-4.42, 0.44 + 0.02, F + 1.30), SOUTH, 0.16, 0.16, 'fridge', roll=5)

# ---- our models
p.make([dff.merge(shell.parts())], (0, 0, 0), shell.solid, name='ar_vet_rooms')
bits = dff.merge(things.parts() + trim.parts())
things.solid.boxes += trim.solid.boxes
p.make([bits], (0, 0, 0), things.solid, name='ar_vet_bits')
road_sign = p.wall_sign([dff.merge(outside.parts())], (0, 0, 0), name='ar_vet_sign')
pen = p.make([dff.merge(stall.parts())], (0, 0, 0), stall.solid, name='ar_vet_stall')
pen.outside = True
sets.glass(p, 'a51_glass')
for i, glass in enumerate(panes):
    pane = p.make([dff.merge(glass.parts())], (0, 0, 0), name='ar_vet_glass%d' % i)
    pane.flags = 0x4

# ---- doors
p.door('glass', (-2.15, FRONT_DOOR - 0.03, F), 90, (-95, 95))
p.door('panel', (PE + 0.05, TREAT_DOOR - 0.03, F), 90, (-95, 95))
p.door('glass', (NIGHT_DOOR - 0.03, PN + 0.05, F), 0, (-95, 95))
p.door('panel', (PW + 0.05, HOME_DOOR - 0.03, F), 90, (-95, 95))

# ---- lamps: copies of the hanging lamp of the game, so that its glow does not shine through the roof
lamp = stand(2074, 0, 0, 0, 0)
p.room.remove(lamp)
for q in lamp.parts:
    q.extension = dff.hide_glow_behind_walls(q)
for i, (x, y) in enumerate(((-0.1, 0.9), (3.85, 0.3), (-0.1, -2.35), (-3.8, -0.9))):
    t = scene.Thing(lamp.name, lamp.archive, p.world((x, y, C - 0.245))[0], building.rows, lamp.parts, copy.copy(lamp.collision), lamp.number)
    p.model(t, 'ar_vet_lamp%d' % i)
    t.archive = lamp.archive
    p.room.append(t)

# Large furniture of the game is only drawn from 30 to 50 m, and people would see it appear behind the windows.
for i, t in enumerate(p.room):
    size = np.ptp(np.vstack([t.world(q.v) for q in t.parts]), axis=0).max()
    if t not in p.new and t not in p.doors and size > 1.9 and assets.models()[t.number][2] < 60:
        archive = t.archive
        t.collision = copy.copy(t.collision)
        p.model(t, 'ar_vet_far%d' % i)
        t.archive = archive

# ---- the building: its doorway and windows, and the space inside
PAINTED = ('des_hooswin2', 'des_door1')
INSIDE = [((LEFT - 0.012, BACK - 0.012, F - 0.1), (RIGHT + 0.012, FRONT + 0.012, C + 0.02)),
          ((PORCH_W - 0.012, FRONT - 0.1, F - 0.1), (PORCH_E + 0.012, PORCH_N + 0.012, C + 0.02))]
STREET = ((-2.40, FRONT_DOOR, F + 0.004), (PORCH_W, FRONT_DOOR + 0.89, DOOR))
HOLES = []
for name, axis, outer, inner, (s, e), (sill, top) in WINDOWS:
    a, b = sorted((inner, outer + 0.04 * (1 if outer > inner else -1)))
    low, high = (a, s, F + sill), (b, e, F + top)
    if axis == 1:
        low, high = (s, a, F + sill), (e, b, F + top)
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
p.model(ours, 'ar_vet_house')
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


p.ini = '''[Indoor.CountryVet]
Box=%(main)s
Rotation=%(angle).2f
Name=SVCUNT
Sky=12
Windows=1

[Indoor.CountryVetPorch]
Box=%(porch)s
Rotation=%(angle).2f
Name=SVCUNT
Sky=12
Windows=1
''' % {'main': turned_box(LEFT, BACK, RIGHT, FRONT), 'porch': turned_box(PORCH_W, FRONT - 0.1, PORCH_E, PORCH_N), 'angle': ANGLE % 180}

# ---- the people: the vet, the helper, and Mr. Pruitt, who waits
h = life.Home(p)
for name, x, y, z in (('street', -4.4, 3.4, GROUND), ('entrance', -1.45, 2.8, F), ('porch', -0.3, 2.5, F), ('behind bench', 0.9, 3.2, F),
                      ('clerk end', 1.63, 3.2, F), ('clerk', 1.63, 2.2, F), ('waiting', -0.4, 0.55, F), ('chairs', -1.3, 0.45, F), ('at treat', 1.6, 0.0, F),
                      ('treat door', 2.9, 0.0, F), ('treat', 3.0, -0.65, F), ('table side', 3.0, -1.5, F), ('far side', 4.55, -0.45, F),
                      ('at basin', 4.5, -2.9, F), ('at night', 0.25, -0.75, F), ('night', 0.25, -2.45, F), ('night west', -1.3, -2.3, F),
                      ('home door', -3.1, -2.3, F), ('home', -3.4, -0.6, F), ('kitchen', -3.2, -0.1, F), ('by bed', -3.35, -2.4, F)):
    h.point(name, x, y, z)
h.link('street', 'entrance', 'porch', 'waiting', 'chairs')
h.link('porch', 'behind bench', 'clerk end', 'clerk')
h.link('waiting', 'at treat', 'treat door', 'treat', 'table side')
h.link('treat', 'far side', 'at basin')
h.link('waiting', 'at night', 'night', 'night west', 'home door', 'home', 'kitchen')
h.link('home door', 'by bed')
h.spot('pruitt', 'chairs', CHAIRS[0], (1, 0), 'sit', F, up=SEAT - 0.37)
h.spot('desk', 'clerk', (1.63, 2.15), (-1, 0), 'stand', F)
h.spot('table', 'far side', (4.55, -1.45), (-1, 0), 'stand', F)
h.spot('basin', 'at basin', (4.5, -3.05), (0, -1), 'wash', F)
h.spot('cages', 'night', (0.25, -2.6), (0, -1), 'look', F)
h.spot('supper', 'kitchen', (-3.1, 0.15), (0, 1), 'stand', F)
h.spot('bed', 'by bed', (-4.45, -2.75), (1, 0), 'sleep_left', F)
h.away(-13, -6, GROUND)
h.away(-14, -4, GROUND)
h.person(70, 'man', {6: 'supper', 8: 'table', 12: 'supper', 13: 'table', 17: 'basin', 18: 'cages', 20: 'supper', 22: 'bed'})
h.person(157, 'woman', {8: 'desk', 12: 'cages', 13: 'desk', 18: 'out'})
h.person(160, 'man', {14: 'pruitt', 17: 'out'})

# ---- what must work
p.street = p.world((-4.4, 2.8, GROUND + 0.1))[0]
p.opening((-2.22, FRONT_DOOR, F), (PORCH_W, FRONT_DOOR + 0.89, DOOR), 0)
for name, at in (('waiting room', (-0.3, 0.4)), ('treatment room', (3.0, -0.6)), ('overnight room', (0.2, -2.4)),
                 ('vet room', (-3.6, -0.8)), ('behind the counter', (1.65, 2.5))):
    p.goals[name] = p.world((*at, F + 0.1))[0]

EYES = [p.world((x, y, F + 1.6))[0] for x, y in ((-1.2, 2.8), (-0.3, 0.3), (0.9, 3.5), (3.0, -0.6), (4.7, -2.6), (0.2, -2.3),
                                               (-1.7, -2.3), (-3.6, -0.6), (-4.6, -2.3))]


def views():
    shots = [('waiting', (-0.6, 3.6, 1.7), (0.4, -0.8, 0.9)), ('chairs', (1.4, -0.2, 1.7), (-2.2, -0.2, 1.1)),
             ('drawings', (0.0, 1.4, 1.6), (-1.0, -1.4, 1.2)), ('counter', (-1.4, 0.8, 1.7), (1.5, 2.6, 0.8)),
             ('bench', (1.2, 0.4, 1.7), (-0.8, 3.8, 0.7)), ('treatment', (2.5, 0.9, 1.75), (4.6, -2.4, 0.8)),
             ('treatment back', (5.0, 0.6, 1.75), (2.6, -2.8, 0.9)), ('cones', (2.9, -0.4, 1.55), (5.4, 0.45, 1.3)),
             ('overnight', (1.6, -1.7, 1.75), (-0.8, -3.7, 0.6)), ('overnight east', (-1.6, -1.7, 1.7), (2.0, -3.2, 1.0)),
             ('home kitchen', (-4.6, -1.6, 1.7), (-3.4, 1.2, 0.8)), ('home bed', (-2.8, 0.7, 1.75), (-4.9, -3.0, 0.6)),
             ('home shelf', (-5.0, -1.9, 1.6), (-2.6, -0.3, 1.0))]
    out = [(n, p.world((*e[:2], F + e[2]))[0], p.world((*t[:2], F + t[2]))[0]) for n, e, t in shots]
    far = [('from the road', (-7, 15, 2.4), (-0.5, 2, 1.2)), ('entrance', (-6.5, 4.2, 1.7), (-2, 2.6, 1.1)),
           ('stall', (-3.6, 8.6, 2.0), (0.8, 5.4, 0.6)), ('sign', (-3.8, 4.6, 1.7), (-3.8, 1.5, 1.5)),
           ('back', (-2, -13, 2.6), (0, -3, 1.0)), ('north end', (13, 1, 2.6), (4, -1, 1.0))]
    return out + [(n, p.world((*e[:2], F + e[2]))[0], p.world((*t[:2], F + t[2]))[0]) for n, e, t in far]


if __name__ == '__main__':
    problems = sets.clashes(p) + p.check(EYES)
    for problem in problems:
        print(problem)
    print('every check passed' if not problems else '%d problems' % len(problems))
    p.save()
