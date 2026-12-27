"""The house that the player can buy in the west of Las Venturas (property 9), as a house that people walk into. Ronnie dealt
blackjack and danced in a casino show, saved for years for this house, and left in a hurry in the autumn of 1992.

A hall behind the front door, a long lounge with a home bar and a card table for practising, a kitchen, a bathroom, the bedroom
where CJ saves and a dressing room where he changes. The model of the building holds more than one house, so this one gets a
copy with its own number, and Open San Andreas swaps it."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import col
import cut
import dff
import music
import pictures
import saving
import scene
import sets
from place import Place

p = Place('HouseVenturasWest', 'vegasnotxrefhse1', (1408, 1897), 19160)
building = p.building

# The frame of the house: metres from the south west corner of its outer walls, heights over our floor. The model of the building
# is not turned. The front door is in the west, and the garage of the game is in the north.
CORNER = np.array((1406.18, 1886.38, 10.48))  # in the world
X0, Y0, F = CORNER - building.position
H = 2.64


def local(x, y, z=0.0):
    return np.array((X0 + x, Y0 + y, F + z), float)


def world(x, y, z=0.0):
    return p.world(local(x, y, z))[0]


# The inner faces of the outer walls, and the lines of the walls inside, which are 12 cm thick.
WEST, SOUTH, EAST = 0.2, 0.2, 15.68
NORTH = 9.13                 # the north wall of the lounge and the bedroom
HALL_W, HALL_N = 2.54, 11.40  # the hall behind the front door
BATH_N = 13.07               # the north wall of the bathroom and of the dressing room, beside the garage
HALL_E = 5.95                # the wall between the bathroom and hall, and the dressing room
LOUNGE_E = 7.6               # the wall between the lounge, and the kitchen and bedroom
MIDDLE = 5.2                 # the wall between the kitchen and the bedroom
DRESS_E = 12.85              # the wall between the dressing room and the alcove of the bed
ALCOVE_N = 10.70
DOOR = 2.07                  # the openings of the inner doors
KITCHEN_WAY = (0.6, 2.4)     # an opening without a door, along y
BED_DOOR = (6.90, 7.79)      # along y
DRESS_DOOR = (10.20, 11.09)  # along x
BATH_DOOR = (4.95, 5.84)     # along x
# The front door of the map, as a door that swings, and the hole for it in the wall of the room.
FRONT = p.swap_door('adam_v_door', 'glazed')
_v = np.vstack([FRONT.world(q.v) for q in FRONT.parts]) - CORNER
FRONT_HOLE = (float(_v[:, 1].min()) + 0.03, float(_v[:, 1].max()) - 0.03)  # along y
FRONT_TOP = float(_v[:, 2].max()) - 0.03
# The windows where the building has painted ones, without their painted shutters: (from, to) along the wall, sill, head.
WEST_WINDOWS = ((2.45, 4.13), (5.15, 6.38))  # the second one ends before the air conditioner of the wall
SOUTH_WINDOWS = ((2.19, 3.60), (4.49, 5.94), (10.19, 11.57), (12.42, 13.82))
EAST_WINDOWS = ((2.95, 4.87), (6.06, 8.03))
TALL = (1.01, 2.47)
FRONT_YARD_WINDOW = (0.66, 1.69)   # in the north wall of the lounge
BATH_WINDOW = (11.96, 12.72)       # in the west wall of the bathroom
SMALL = (1.11, 2.40)


# ---- our textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def grain(image, seed=1, amount=6):
    noise = np.random.default_rng(seed).normal(0, amount, (image.size[1], image.size[0], 1))
    return Image.fromarray(np.clip(np.asarray(image) + noise, 0, 255).astype(np.uint8))


def centred(d, x, width, y, text, face, fill):
    assert d.textlength(text, font=face) <= width * 0.92, text
    d.text((x + (width - d.textlength(text, font=face)) / 2, y), text, font=face, fill=fill)


def shag(base, seed):
    """A carpet with long threads."""
    rnd = random.Random(seed)
    image = Image.new('RGB', (256, 256), base)
    d = ImageDraw.Draw(image)
    for _ in range(5200):
        x, y, a = rnd.uniform(0, 256), rnd.uniform(0, 256), rnd.uniform(0, 2 * math.pi)
        k = rnd.uniform(0.68, 1.3)
        colour = tuple(min(255, int(c * k)) for c in base)
        for dx in (-256, 0, 256):
            for dy in (-256, 0, 256):
                d.line((x + dx, y + dy, x + dx + 8 * math.cos(a), y + dy + 8 * math.sin(a)), fill=colour, width=2)
    return image


def wallpaper(ground, line, motif, seed):
    image = Image.new('RGB', (256, 256), ground)
    d = ImageDraw.Draw(image)
    if motif == 'stripes':
        for x in range(0, 256, 64):
            d.rectangle((x + 4, 0, x + 26, 256), fill=tuple(int(c * 0.93) for c in ground))
            d.line((x + 1, 0, x + 1, 256), fill=line, width=3)
            d.line((x + 30, 0, x + 30, 256), fill=line, width=1)
    elif motif == 'diamonds':
        for i in range(5):
            for j in range(5):
                x, y = 64 * i + 32 * (j % 2), 64 * j
                d.polygon([(x, y - 13), (x + 9, y), (x, y + 13), (x - 9, y)], outline=line, width=2)
                d.ellipse((x + 29, y + 29, x + 35, y + 35), fill=line)
    else:  # small stars
        for i in range(5):
            for j in range(5):
                x, y = 64 * i + 32 * (j % 2), 64 * j + 10
                for a in range(4):
                    u, v = math.cos(a * math.pi / 4), math.sin(a * math.pi / 4)
                    long = 11 if a % 2 == 0 else 7
                    d.line((x - long * u, y - long * v, x + long * u, y + long * v), fill=line, width=2)
    return grain(image, seed, 5)


def checker(a, b, seed):
    image = Image.new('RGB', (128, 128), a)
    d = ImageDraw.Draw(image)
    d.rectangle((0, 0, 63, 63), fill=b)
    d.rectangle((64, 64, 127, 127), fill=b)
    return grain(image, seed, 7)


def mosaic(a, b, seed):
    """Small square tiles in two colours, with a grey joint around each one."""
    odd = (np.indices((128, 128)) // 16).sum(0) % 2
    pixels = np.where(odd[..., None] == 1, np.array(b), np.array(a)).astype(np.uint8)
    pixels[::16] = pixels[:, ::16] = (168, 170, 168)
    return grain(Image.fromarray(pixels), seed, 4)


def tufted(colour, seed):
    """Padded vinyl with buttons, for the front of the bar and the headboard."""
    yy, xx = np.mgrid[0:128, 0:128]
    u, v = ((xx + yy) % 64) / 64.0, ((xx - yy) % 64) / 64.0
    puff = 0.72 + 0.36 * np.sin(np.pi * u) * np.sin(np.pi * v)
    image = Image.fromarray(np.clip(np.array(colour, float) * puff[..., None], 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(image)
    for x, y in ((0, 0), (64, 0), (32, 32), (96, 32), (0, 64), (64, 64), (32, 96), (96, 96), (128, 0), (128, 64), (0, 128), (64, 128)):
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(215, 180, 90))
    return grain(image, seed, 4)


p.texture('ar_coral', wallpaper((226, 140, 116), (222, 184, 96), 'stripes', 1), plain=True)
p.texture('ar_lilac', wallpaper((168, 128, 178), (232, 206, 130), 'diamonds', 2), plain=True)
p.texture('ar_mint', wallpaper((166, 214, 190), (214, 110, 96), 'stars', 3), plain=True)
p.texture('ar_teal', wallpaper((62, 128, 132), (206, 176, 96), 'diamonds', 4), plain=True)
p.texture('ar_pink', grain(checker((232, 166, 170), (240, 192, 190), 5), 6, 3), plain=True)
p.texture('ar_mosaic', mosaic((236, 240, 236), (70, 168, 170), 16), plain=True)
p.texture('ar_shag', shag((36, 150, 146), 7), plain=True)
p.texture('ar_plum', shag((140, 52, 106), 8), plain=True)
p.texture('ar_lino', checker((232, 222, 200), (192, 62, 66), 9), plain=True)
p.texture('ar_hallfloor', checker((224, 214, 192), (44, 44, 50), 10), plain=True)
p.texture('ar_rug', grain(Image.new('RGB', (128, 128), (236, 232, 224)), 17, 14), plain=True)
p.texture('ar_ceiling', grain(Image.new('RGB', (128, 128), (226, 216, 196)), 11, 11), plain=True)
p.texture('ar_red', tufted((170, 34, 54), 12), plain=True)
p.texture('ar_rose', tufted((226, 96, 142), 13), plain=True)
p.texture('ar_felt', grain(Image.new('RGB', (128, 128), (30, 118, 70)), 14, 9), plain=True)

# Everything that is a picture or a paper is on one sheet, so that it costs one draw call.
atlas = Image.new('RGB', (1024, 1024), (128, 128, 128))
REGIONS = {}


def region(name, box, image):
    atlas.paste(image.resize((box[2], box[3]), Image.LANCZOS).convert('RGB'), box[:2])
    REGIONS[name] = box


def sheet_of(size, ground, draw, seed=1):
    image = Image.new('RGB', size, ground)
    draw(ImageDraw.Draw(image))
    return grain(image, seed, 4)


def bill(company, stamp, amount, ink):
    def draw(d):
        d.rectangle((0, 0, 191, 40), fill=ink)
        centred(d, 0, 192, 10, company, font(15), (245, 240, 230))
        for k, width in enumerate((150, 120, 140, 96)):
            d.line((18, 62 + 18 * k, 18 + width, 62 + 18 * k), fill=(120, 120, 120), width=3)
        centred(d, 0, 192, 142, amount, font(34), (30, 30, 30))
        d.rectangle((18, 188, 174, 228), outline=(184, 30, 36), width=5)
        centred(d, 0, 192, 197, stamp, font(18), (184, 30, 36))
    return sheet_of((192, 256), (236, 232, 218), draw, len(company))


def note(lines, ground=(238, 224, 130), size=26):
    def draw(d):
        for i, text in enumerate(lines):
            centred(d, 0, 256, 18 + 40 * i, text, font(size, 'segoepr'), (34, 34, 88))
    return sheet_of((256, 256), ground, draw, len(lines[0]))


def calendar(d):
    d.rectangle((0, 0, 255, 96), fill=(196, 58, 108))
    centred(d, 0, 256, 12, 'LUCKY YEAR', font(34), (252, 232, 150))
    centred(d, 0, 256, 56, '1992', font(30), (252, 232, 150))
    centred(d, 0, 256, 104, 'OCTOBER', font(26), (30, 30, 30))
    for i in range(31):
        x, y = 18 + 33 * ((i + 4) % 7), 140 + 22 * ((i + 4) // 7)
        d.text((x, y), str(i + 1), font=font(15, 'arial'), fill=(40, 40, 40))
        if i == 16:
            d.ellipse((x - 6, y - 4, x + 23, y + 20), outline=(180, 20, 30), width=3)


def card(rank, suit):
    """A playing card, or the back of one with no rank."""
    def draw(d):
        if rank is None:
            d.rectangle((4, 4, 59, 91), fill=(172, 36, 48))
            for k in range(-100, 100, 12):
                d.line((4, 4 + k, 59, 59 + k), fill=(226, 190, 120))
            d.rectangle((0, 0, 63, 95), outline=(240, 236, 224), width=5)
            return
        colour = (188, 24, 36) if suit in 'hd' else (24, 24, 30)
        d.text((5, 1), rank, font=font(24), fill=colour)
        x, y = 32, 58
        if suit == 'h':
            d.ellipse((x - 17, y - 16, x, y + 2), fill=colour)
            d.ellipse((x, y - 16, x + 17, y + 2), fill=colour)
            d.polygon([(x - 16, y - 3), (x + 16, y - 3), (x, y + 22)], fill=colour)
        elif suit == 'd':
            d.polygon([(x, y - 20), (x + 15, y), (x, y + 20), (x - 15, y)], fill=colour)
        else:
            d.polygon([(x, y - 20), (x + 17, y + 6), (x - 17, y + 6)], fill=colour)
            d.ellipse((x - 18, y - 4, x, y + 14), fill=colour)
            d.ellipse((x, y - 4, x + 18, y + 14), fill=colour)
            d.polygon([(x - 7, y + 24), (x + 7, y + 24), (x, y + 6)], fill=colour)
    return sheet_of((64, 96), (240, 236, 224), draw)


def vest(colour):
    """The front of a waistcoat of a dealer over a white shirt."""
    def draw(d):
        d.polygon([(34, 0), (94, 0), (64, 120)], fill=(236, 236, 232))
        d.polygon([(46, 2), (64, 14), (46, 28)], fill=(26, 26, 30))
        d.polygon([(82, 2), (64, 14), (82, 28)], fill=(26, 26, 30))
        d.line((34, 0, 64, 122), fill=(214, 176, 80), width=5)
        d.line((94, 0, 64, 122), fill=(214, 176, 80), width=5)
        d.line((64, 122, 64, 200), fill=tuple(int(c * 0.6) for c in colour), width=3)
        for y in (132, 152, 172, 192):
            d.ellipse((68, y - 5, 78, y + 5), fill=(222, 186, 84))
        d.rectangle((86, 80, 116, 96), fill=(214, 176, 80))
        d.text((89, 81), 'RONNIE', font=font(7), fill=(30, 20, 10))
        d.line((16, 154, 46, 154), fill=(214, 176, 80), width=3)
    return sheet_of((128, 210), colour, draw)


def sequins(colour, seed):
    rnd = random.Random(seed)

    def draw(d):
        for y in range(0, 210, 6):
            for x in range(0, 128, 6):
                k = rnd.choice((0.7, 0.85, 1.0, 1.1, 1.25, 1.9))
                d.ellipse((x + (y % 12) // 2, y, x + 5 + (y % 12) // 2, y + 5), fill=tuple(min(255, int(c * k)) for c in colour))
    return sheet_of((128, 210), tuple(int(c * 0.6) for c in colour), draw, seed)


def show_poster(d):
    d.rectangle((0, 0, 255, 383), outline=(222, 186, 84), width=10)
    for k in range(17):
        a = math.pi + k * math.pi / 16
        d.line((128, 238, 128 + 116 * math.cos(a), 238 + 116 * math.sin(a)), fill=(236, 100, 148), width=7)
    d.ellipse((92, 202, 164, 274), fill=(252, 214, 110))
    centred(d, 0, 256, 24, 'THE', font(30, 'georgiab'), (252, 214, 110))
    centred(d, 0, 256, 60, 'PINK PLUMES', font(27, 'georgiab'), (252, 214, 110))
    centred(d, 0, 256, 288, 'NIGHTLY 9 & 11', font(25, 'georgiab'), (245, 240, 230))
    centred(d, 0, 256, 326, 'LAS VENTURAS', font(25, 'georgiab'), (245, 240, 230))


def cardboard(d):
    d.rectangle((0, 52, 127, 76), fill=(196, 166, 112))
    d.text((12, 90), 'KITCHEN', font=font(20, 'segoepr'), fill=(30, 26, 26))


def odds(d):
    centred(d, 0, 256, 16, 'BLACKJACK', font(34), (246, 232, 180))
    for k, text in enumerate(('DEALER STANDS ON 17', 'PAYS 3 TO 2', 'SMILE. COUNT. SMILE.')):
        centred(d, 0, 256, 80 + 46 * k, text, font(19), (246, 232, 180))


region('water', (0, 0, 192, 256), bill('LAS VENTURAS WATER', 'PAST DUE', '$ 86.40', (44, 84, 140)))
region('phone', (192, 0, 192, 256), bill('SAN ANDREAS PHONE', '2ND NOTICE', '$ 212.15', (70, 70, 78)))
region('power', (384, 0, 192, 256), bill('CITY POWER CO.', 'FINAL NOTICE', '$ 139.00', (168, 104, 30)))
region('note', (576, 0, 256, 256), note(('Bev -', 'took the bus.', 'Your tips are', 'in the', 'pineapple. R.'), size=30))
region('list', (832, 0, 192, 192), note(('CALL AGENCY', 'sell the bed?', 'bus 6:40 !!'), (232, 234, 238), 26))
region('calendar', (0, 256, 256, 256), sheet_of((256, 256), (236, 232, 218), calendar, 3))
region('poster', (256, 256, 256, 384), sheet_of((256, 384), (66, 24, 82), show_poster, 4))
region('odds', (512, 256, 256, 256), sheet_of((256, 256), (24, 92, 58), odds, 5))
region('box', (768, 256, 128, 128), sheet_of((128, 128), (160, 122, 76), cardboard, 6))
region('letters', (896, 256, 128, 128), note(('Ms. R. Vale', 'REDSANDS W.', 'LAS VENTURAS'), (236, 228, 206), 15))
for k, q in enumerate((('A', 's'), ('K', 'h'), ('7', 'd'), ('10', 's'), ('Q', 'd'), ('5', 'h'), (None, None))):
    region('card%d' % k, (512 + 64 * k, 528, 64, 96), card(*q))
region('vest_red', (0, 640, 128, 210), vest((126, 26, 48)))
region('vest_black', (128, 640, 128, 210), vest((34, 32, 40)))
region('vest_green', (256, 640, 128, 210), vest((28, 92, 66)))
region('seq_gold', (384, 640, 128, 210), sequins((206, 160, 56), 1))
region('seq_blue', (512, 640, 128, 210), sequins((34, 150, 190), 2))
region('seq_pink', (640, 640, 128, 210), sequins((214, 56, 126), 3))


def photo(name, eye_at, target):
    saved = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'HouseVenturasWest', name + '.png')
    if not os.path.exists(saved):
        os.makedirs(os.path.dirname(saved), exist_ok=True)
        # lod: some ground and large buildings of the Strip exist only as far copies, without which the ground is white
        pictures.photo(eye_at, target, (384, 288), radius=260, fov=62, lod=True).save(saved)
    return Image.open(saved).convert('RGB')


region('strip', (768, 640, 256, 192), photo('strip', (2036, 1005, 30), (2170, 1100, 24)))
region('city', (768, 832, 256, 192), photo('city', (1480, 1700, 60), (2000, 1400, 20)))
p.texture('ar_sheet', atlas)

# ---- our things, in the frame of the house
things = sets.Set(p, 'things', (X0, Y0, F), -90, 9)
m = things.mesh
WHITE, WOOD, STEEL = sets.WHITE, sets.WOOD, sets.STEEL
GOLD, BLACK, CREAM = (255, 206, 100), (38, 36, 40), (250, 240, 214)
UP = (0, 0, 1)


def pic(name):
    """The corners of a region of the sheet, for a face that goes bottom left, bottom right, top right, top left."""
    x, y, w, h = REGIONS[name]
    u0, u1, v0, v1 = (x + 0.5) / 1024, (x + w - 0.5) / 1024, (y + 0.5) / 1024, (y + h - 0.5) / 1024
    return [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]


def board(centre, normal, width, height, name, tilt=0.0, light=1.1):
    """An upright paper or picture that faces `normal`."""
    n = np.asarray(normal, float)
    along, up, c = np.cross(UP, n), np.array(UP, float), np.asarray(centre, float)
    a = math.radians(tilt)
    along, up = along * math.cos(a) + up * math.sin(a), up * math.cos(a) - along * math.sin(a)
    q = [c + along * width / 2 * i + up * height / 2 * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.face(q, n, 'ar_sheet', uv=pic(name), light=light)


def lying(x, y, z, width, height, name, turned=0.0):
    """A paper or a card that lies flat. turned: the direction of its top, in degrees."""
    a = math.radians(turned - 90)
    u, v = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
    q = [np.array((x, y, z)) + u * width / 2 * i + v * height / 2 * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.face(q, UP, 'ar_sheet', uv=pic(name), light=1.1)


def solid(x0, y0, z0, x1, y1, z1):
    m.solid((x0, y0, z0), (x1, y1, z1))


def turned_box(centre, look, low, high, texture=WHITE, colour=(255, 255, 255), tile=1.0, ends=True):
    """A box in the frame of something that looks in the direction `look`: (across, forward, up) from low to high."""
    a = math.radians(look)
    fwd, c = np.array((math.cos(a), math.sin(a), 0)), np.array(centre, float)
    across = np.array((math.sin(a), -math.cos(a), 0))
    at = lambda u, v, z: c + across * u + fwd * v + np.array((0, 0, z))
    (u0, v0, z0), (u1, v1, z1) = low, high
    for points, normal, light in (
            ([at(u0, v0, z1), at(u1, v0, z1), at(u1, v1, z1), at(u0, v1, z1)], np.array(UP, float), 1.0),
            ([at(u0, v0, z0), at(u1, v0, z0), at(u1, v1, z0), at(u0, v1, z0)], -np.array(UP, float), 0.68),
            ([at(u0, v1, z0), at(u1, v1, z0), at(u1, v1, z1), at(u0, v1, z1)], fwd, 0.93),
            ([at(u0, v0, z0), at(u1, v0, z0), at(u1, v0, z1), at(u0, v0, z1)], -fwd, 0.9),
            ([at(u1, v0, z0), at(u1, v1, z0), at(u1, v1, z1), at(u1, v0, z1)], across, 0.82),
            ([at(u0, v0, z0), at(u0, v1, z0), at(u0, v1, z1), at(u0, v0, z1)], -across, 0.82)):
        if (ends or not normal[2]) and (normal[2] >= 0 or c[2] + z0 > 0.02):  # nobody sees the underside of a thing on the floor
            m.face(points, normal, texture, colour, tile, light=light)




def rod(start, end, radius, texture=STEEL, colour=(255, 255, 255), sides=8, caps=True, **more):
    """A rod with no more sides than its thickness needs. A thin one gets no end caps, which nobody could see."""
    most = 3 if radius < 0.02 else 4 if radius < 0.05 else 6 if radius < 0.1 else 8
    m.rod(start, end, radius, texture, colour, min(sides, most), caps and radius >= 0.03, **more)


SEATS = []  # (x, y, direction that the sitter looks, what they look at): drawn from above to check every seat


def chair(x, y, at, seat='ar_red', frame=GOLD):
    """A chair with a metal frame and a padded seat and back, that looks at the point `at`."""
    look = math.degrees(math.atan2(at[1] - y, at[0] - x))
    SEATS.append((x, y, look, at))
    c = (x, y, 0)
    for u in (-0.19, 0.19):
        for v in (-0.19, 0.19):
            turned_box(c, look, (u - 0.018, v - 0.018, 0), (u + 0.018, v + 0.018, 0.43), STEEL, frame, ends=False)
        turned_box(c, look, (u - 0.018, -0.208, 0.43), (u + 0.018, -0.172, 0.9), STEEL, frame)
    turned_box(c, look, (-0.22, -0.2, 0.43), (0.22, 0.22, 0.5), seat, tile=0.45)
    turned_box(c, look, (-0.2, -0.215, 0.62), (0.2, -0.165, 0.95), seat, tile=0.45)
    solid(x - 0.22, y - 0.22, 0, x + 0.22, y + 0.22, 0.95)


def cylinder(x, y, z0, z1, radius, texture=WHITE, colour=(255, 255, 255), sides=8, top=None, top_colour=None, tile=1.0):
    ring = [(x + radius * math.cos(k * 2 * math.pi / sides), y + radius * math.sin(k * 2 * math.pi / sides)) for k in range(sides)]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        out = ((a[0] + b[0]) / 2 - x, (a[1] + b[1]) / 2 - y, 0)
        m.face([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], out, texture, colour, tile, light=0.82 + 0.12 * abs(out[1]) / radius)
    m.face([(*q, z1) for q in ring], UP, top or texture, top_colour or colour, tile)


# ---- walls, floors and the ceiling
def wall(axis, at, s0, s1, facing, texture, holes=(), skirt=True):
    """One face of a wall that runs along the other axis than `axis`, at the coordinate `at`, seen from the side `facing`.
    holes: (from, to, low, high)."""
    point = lambda s, z: (at, s, z) if axis == 0 else (s, at, z)
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    stops = sorted({s0, s1} | {v for h in holes for v in h[:2] if s0 < v < s1})
    heights = sorted({0.0, H} | {v for h in holes for v in h[2:] if 0 < v < H})
    for a, b in zip(stops, stops[1:]):
        for z0, z1 in zip(heights, heights[1:]):
            if not any(h[0] < (a + b) / 2 < h[1] and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                m.face([point(a, z0), point(b, z0), point(b, z1), point(a, z1)], normal, texture,
                       tile=1.25, light=0.98 if axis == 1 else 0.9)
    if skirt:
        out = at + 0.012 * facing
        low = lambda s, z: (out, s, z) if axis == 0 else (s, out, z)
        cuts = sorted(h[:2] for h in holes if h[2] <= 0 and h[1] > s0 and h[0] < s1)
        x = s0
        for a, b in cuts + [(s1, s1)]:
            if a - x > 0.03:
                m.face([low(x, 0), low(a, 0), low(a, 0.1), low(x, 0.1)], normal, WHITE, (108, 66, 52), light=1.0)
                m.face([point(x, 0.1), point(a, 0.1), low(a, 0.1), low(x, 0.1)], UP, WHITE, (108, 66, 52))
            x = max(x, b)


def blocks(axis, low, high, s0, s1, holes=()):
    """The collision of a wall from `low` to `high` across and s0 to s1 along, without its holes."""
    stops = sorted({s0, s1} | {v for h in holes for v in h[:2] if s0 < v < s1})
    heights = sorted({0.0, H} | {v for h in holes for v in h[2:] if 0 < v < H})
    for a, b in zip(stops, stops[1:]):
        for z0, z1 in zip(heights, heights[1:]):
            if not any(h[0] < (a + b) / 2 < h[1] and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                solid(*((low, a, z0, high, b, z1) if axis == 0 else (a, low, z0, b, high, z1)))


def partition(axis, at, s0, s1, sides, holes=(), doorways=()):
    """A wall between two rooms from `at` to at + 0.12. sides: (texture seen from below `at`, from above). doorways: (from, to, height),
    with a wooden frame."""
    every = tuple(holes) + tuple((a, b, -1, top) for a, b, top in doorways)
    for value, facing, texture in ((at, -1, sides[0]), (at + 0.12, 1, sides[1])):
        if texture:
            wall(axis, value, s0, s1, facing, texture, every)
    blocks(axis, at, at + 0.12, s0, s1, every)
    for a, b, top in doorways:
        frame(axis, at, at + 0.12, a, b, top)


def frame(axis, t0, t1, a, b, top):
    """The wooden faces inside a doorway, from t0 to t1 through the wall, with a casing on both sides."""
    point = lambda t, s, z: (t, s, z) if axis == 0 else (s, t, z)
    for s, facing in ((a, 1), (b, -1)):
        m.face([point(t0, s, 0), point(t1, s, 0), point(t1, s, top), point(t0, s, top)],
               (0, facing, 0) if axis == 0 else (facing, 0, 0), WOOD, (170, 120, 90))
    m.face([point(t0, a, top), point(t1, a, top), point(t1, b, top), point(t0, b, top)], (0, 0, -1), WOOD, (170, 120, 90))
    for t, out in ((t0, -0.018), (t1, 0.018)):
        for s_0, s_1, z0, z1 in ((a - 0.06, a, 0, top + 0.06), (b, b + 0.06, 0, top + 0.06), (a, b, top, top + 0.06)):
            low, high = sorted((t, t + out))
            corners = (point(low, s_0, z0), point(high, s_1, z1))
            m.box(np.minimum(*corners), np.maximum(*corners), WOOD, (190, 140, 100))


def window_holes(spans, heights):
    return [(a, b, *heights) for a, b in spans]


front_hole = (*FRONT_HOLE, -1, FRONT_TOP)
# The lounge.
wall(0, WEST, SOUTH, NORTH, 1, 'ar_coral', window_holes(WEST_WINDOWS, TALL))
wall(1, SOUTH, WEST, LOUNGE_E, 1, 'ar_coral', window_holes(SOUTH_WINDOWS[:2], TALL))
wall(1, NORTH, WEST, HALL_W, -1, 'ar_coral', window_holes((FRONT_YARD_WINDOW,), SMALL))
# The hall: its west wall has the front door.
wall(0, HALL_W, NORTH, HALL_N, 1, 'ar_coral', [front_hole], skirt=True)
# The wall between the lounge and the kitchen and bedroom.
partition(0, LOUNGE_E, SOUTH, NORTH, ('ar_coral', None), doorways=((*KITCHEN_WAY, 2.25), (*BED_DOOR, DOOR)))
wall(0, LOUNGE_E + 0.12, SOUTH, MIDDLE, 1, 'ar_mint', [(*KITCHEN_WAY, -1, 2.25)])
wall(0, LOUNGE_E + 0.12, MIDDLE + 0.12, NORTH, 1, 'ar_lilac', [(*BED_DOOR, -1, DOOR)])
# The kitchen.
wall(1, SOUTH, LOUNGE_E + 0.12, EAST, 1, 'ar_mint', window_holes(SOUTH_WINDOWS[2:], TALL))
wall(0, EAST, SOUTH, MIDDLE, -1, 'ar_mint', window_holes(EAST_WINDOWS[:1], TALL))
partition(1, MIDDLE, LOUNGE_E + 0.12, EAST, ('ar_mint', 'ar_lilac'))
# The bedroom with the alcove of the bed.
wall(0, EAST, MIDDLE + 0.12, ALCOVE_N, -1, 'ar_lilac', window_holes(EAST_WINDOWS[1:], TALL))
wall(1, ALCOVE_N, DRESS_E + 0.12, EAST, -1, 'ar_lilac')
partition(1, NORTH, LOUNGE_E, DRESS_E + 0.12, (None, 'ar_teal'), doorways=((*DRESS_DOOR, DOOR),))
wall(1, NORTH, LOUNGE_E + 0.12, DRESS_E + 0.12, -1, 'ar_lilac', [(*DRESS_DOOR, -1, DOOR)])
partition(0, DRESS_E, NORTH + 0.12, ALCOVE_N + 0.12, ('ar_teal', 'ar_lilac'))
wall(0, DRESS_E + 0.12, NORTH, NORTH + 0.12, 1, 'ar_lilac', skirt=False)
# The wall between the lounge and the dressing room.
wall(1, NORTH, HALL_E, LOUNGE_E + 0.001, -1, 'ar_coral')
wall(1, NORTH + 0.12, HALL_E + 0.12, LOUNGE_E, 1, 'ar_teal')
blocks(1, NORTH, NORTH + 0.12, HALL_E, LOUNGE_E)
# The dressing room.
partition(0, HALL_E, NORTH, BATH_N, ('ar_coral', None))
wall(0, HALL_E + 0.12, NORTH + 0.12, BATH_N, 1, 'ar_teal')
wall(0, DRESS_E, ALCOVE_N + 0.12, BATH_N, -1, 'ar_teal')
wall(1, BATH_N, HALL_E + 0.12, DRESS_E, -1, 'ar_teal')
# The bathroom, north of the hall.
partition(1, HALL_N, HALL_W, HALL_E, ('ar_coral', 'ar_pink'), doorways=((*BATH_DOOR, DOOR),))
wall(0, HALL_W, HALL_N + 0.12, BATH_N, 1, 'ar_pink', window_holes((BATH_WINDOW,), SMALL))
wall(0, HALL_E, HALL_N + 0.12, BATH_N, -1, 'ar_pink')
wall(1, BATH_N, HALL_W, HALL_E, -1, 'ar_pink')
# The collision of the outer walls. The building loses its own there.
blocks(0, 0.0, WEST, 0.0, NORTH + 0.2, window_holes(WEST_WINDOWS, TALL))
blocks(1, 0.0, SOUTH, WEST, EAST, window_holes(SOUTH_WINDOWS, TALL))
blocks(0, EAST, EAST + 0.2, 0.0, MIDDLE, window_holes(EAST_WINDOWS[:1], TALL))
blocks(0, EAST, EAST + 0.2, MIDDLE, ALCOVE_N + 0.17, window_holes(EAST_WINDOWS[1:], TALL))
blocks(1, NORTH, NORTH + 0.2, 0.0, HALL_W, window_holes((FRONT_YARD_WINDOW,), SMALL))
blocks(0, HALL_W - 0.2, HALL_W, NORTH + 0.2, HALL_N, [front_hole])
blocks(0, HALL_W - 0.2, HALL_W, HALL_N, BATH_N + 0.1, window_holes((BATH_WINDOW,), SMALL))
blocks(1, BATH_N, BATH_N + 0.1, HALL_W, DRESS_E)
blocks(1, ALCOVE_N, ALCOVE_N + 0.17, DRESS_E, EAST + 0.2)

# The front door: the faces of its opening from just behind the door to the wall of the room.
p.texture('ar_outwall', grain(Image.new('RGB', (128, 128), (200, 198, 192)), 18, 7), plain=True)
solid(2.0, FRONT_HOLE[0] - 0.06, -0.15, HALL_W, FRONT_HOLE[1] + 0.06, -0.01)
for a, b, z0, z1 in ((9.89, FRONT_HOLE[0], -0.05, FRONT_TOP), (FRONT_HOLE[1], 11.40, -0.05, FRONT_TOP)):
    m.face([(2.342, a, z0), (2.342, b, z0), (2.342, b, z1), (2.342, a, z1)], (-1, 0, 0), 'ar_outwall', (84, 84, 84), 2.0, light=0.75)
for s, facing in ((FRONT_HOLE[0], 1), (FRONT_HOLE[1], -1)):
    m.face([(2.342, s, 0), (HALL_W, s, 0), (HALL_W, s, FRONT_TOP), (2.342, s, FRONT_TOP)], (0, facing, 0), WOOD, (150, 110, 90))
m.face([(2.342, FRONT_HOLE[0], FRONT_TOP), (HALL_W, FRONT_HOLE[0], FRONT_TOP), (HALL_W, FRONT_HOLE[1], FRONT_TOP),
        (2.342, FRONT_HOLE[1], FRONT_TOP)], (0, 0, -1), WOOD, (150, 110, 90))
m.face([(2.30, FRONT_HOLE[0] - 0.02, 0.004), (HALL_W, FRONT_HOLE[0] - 0.02, 0.004), (HALL_W, FRONT_HOLE[1] + 0.02, 0.004),
        (2.30, FRONT_HOLE[1] + 0.02, 0.004)], UP, WOOD, (120, 90, 70))
for s in (FRONT_HOLE[0] - 0.07, FRONT_HOLE[1]):
    m.box((HALL_W - 0.001, s, 0), (HALL_W + 0.018, s + 0.07, FRONT_TOP + 0.07), WOOD, (190, 140, 100), skip='x')
m.box((HALL_W - 0.001, FRONT_HOLE[0], FRONT_TOP), (HALL_W + 0.018, FRONT_HOLE[1], FRONT_TOP + 0.07), WOOD, (190, 140, 100), skip='x')


def floor(x0, y0, x1, y1, texture, tile):
    for x in np.arange(x0, x1 - 1e-6, 2.0):
        for y in np.arange(y0, y1 - 1e-6, 2.0):
            a, b = min(x + 2.0, x1), min(y + 2.0, y1)
            m.face([(x, y, 0), (a, y, 0), (a, b, 0), (x, b, 0)], UP, texture, tile=tile)
            m.face([(x, y, H), (a, y, H), (a, b, H), (x, b, H)], (0, 0, -1), 'ar_ceiling', tile=1.6, light=1.05)
    solid(x0, y0, -0.1, x1, y1, 0.0)
    solid(x0, y0, H, x1, y1, H + 0.1)


floor(WEST, SOUTH, LOUNGE_E + 0.06, NORTH, 'ar_shag', 1.1)
floor(LOUNGE_E + 0.06, SOUTH, EAST, MIDDLE + 0.06, 'ar_lino', 0.8)
floor(LOUNGE_E + 0.06, MIDDLE + 0.06, EAST, NORTH + 0.06, 'ar_plum', 1.1)
floor(DRESS_E + 0.06, NORTH + 0.06, EAST, ALCOVE_N, 'ar_plum', 1.1)
floor(HALL_E + 0.06, NORTH + 0.06, DRESS_E + 0.06, BATH_N, WOOD, 1.4)
floor(HALL_W, NORTH, HALL_E + 0.06, HALL_N + 0.06, 'ar_hallfloor', 0.7)
floor(HALL_W, HALL_N + 0.06, HALL_E + 0.06, BATH_N, 'ar_pink', 0.6)


# ---- the home bar, with its mirror on the wall
BAR0, BAR1 = 2.85, 6.05  # along y
# the counter: padded front, a wooden top with a gold rail, open at its north end
m.box((5.75, BAR0, 0.0), (6.12, BAR1, 1.02), WOOD, (120, 70, 60), skip='xz')
m.face([(5.745, BAR0, 0.1), (5.745, BAR1, 0.1), (5.745, BAR1, 1.02), (5.745, BAR0, 1.02)], (-1, 0, 0), 'ar_red', tile=0.55)
m.box((5.61, BAR0 - 0.08, 1.02), (6.23, BAR1 + 0.08, 1.09), WOOD, (170, 100, 70))
rod((5.59, BAR0 - 0.08, 1.055), (5.59, BAR1 + 0.08, 1.055), 0.022, STEEL, GOLD, sides=6)
rod((5.62, BAR0, 0.2), (5.62, BAR1, 0.2), 0.025, STEEL, GOLD, sides=6)
for y in (BAR0 + 0.2, (BAR0 + BAR1) / 2, BAR1 - 0.2):
    rod((5.62, y, 0.2), (5.75, y, 0.2), 0.012, STEEL, GOLD, sides=4)
m.box((6.12, BAR0, 0.72), (6.27, BAR1, 0.75), WOOD, (150, 100, 70))
solid(5.61, BAR0 - 0.08, 0, 6.23, BAR1 + 0.08, 1.09)
# the cabinet below the mirror
m.box((7.2, BAR0, 0.0), (LOUNGE_E, BAR1, 0.9), WOOD, (120, 70, 60), skip='Xz')
m.box((7.16, BAR0 - 0.03, 0.9), (LOUNGE_E, BAR1 + 0.03, 0.95), WOOD, (170, 100, 70), skip='X')
for y in np.arange(BAR0 + 0.4, BAR1, 0.8):
    m.box((7.19, y - 0.006, 0.08), (7.2, y + 0.006, 0.84), WHITE, BLACK, skip='X')
    for d in (0.07,):
        rod((7.19, y + d, 0.55), (7.17, y + d, 0.55), 0.018, STEEL, GOLD, sides=5)
solid(7.18, BAR0, 0, LOUNGE_E, BAR1, 0.95)
# the mirror, in a gold frame
MIRROR = (BAR0 + 0.2, BAR1 - 0.2, 1.05, 2.12)
y0, y1, z0, z1 = MIRROR
m.face([(LOUNGE_E - 0.004, y0, z0), (LOUNGE_E - 0.004, y1, z0), (LOUNGE_E - 0.004, y1, z1), (LOUNGE_E - 0.004, y0, z1)], (-1, 0, 0),
       STEEL, (170, 200, 205))
for low, high in (((y0 - 0.06, z0 - 0.06), (y1 + 0.06, z0)), ((y0 - 0.06, z1), (y1 + 0.06, z1 + 0.06)),
                  ((y0 - 0.06, z0), (y0, z1)), ((y1, z0), (y1 + 0.06, z1))):
    m.box((LOUNGE_E - 0.05, low[0], low[1]), (LOUNGE_E, high[0], high[1]), STEEL, GOLD, skip='X')
p.mirror('HouseVenturasWestBar', [world(LOUNGE_E - 0.025, *q) for q in ((y1, z0), (y0, z0), (y0, z1), (y1, z1))], deep=3.5)


def bottle(x, y, z, colour, tall):
    rod((x, y, z), (x, y, z + tall), 0.038, STEEL, colour, sides=7)
    rod((x, y, z + tall), (x, y, z + tall + 0.035), 0.038, STEEL, colour, sides=7, caps=False, end_radius=0.014)
    rod((x, y, z + tall + 0.035), (x, y, z + tall + 0.09), 0.014, STEEL, (230, 190, 90), sides=5)


def glass(x, y, z, colour=(200, 235, 240)):
    rod((x, y, z), (x, y, z + 0.006), 0.032, STEEL, colour, sides=7)
    rod((x, y, z), (x, y, z + 0.07), 0.005, STEEL, colour, sides=4, caps=False)
    rod((x, y, z + 0.07), (x, y, z + 0.14), 0.006, STEEL, colour, sides=7, caps=False, end_radius=0.045)
    m.face([(x, y, z + 0.14) + 0.045 * c for c in sets._ring(np.array((0.0, 0, 1)), 6)[:-1]], (0, 0, 1), STEEL, colour)      # the drink


rnd = random.Random(21)
BOTTLES = ((60, 130, 80), (170, 90, 40), (200, 210, 225), (190, 40, 60), (70, 110, 190), (215, 160, 60), (120, 60, 130))
y = BAR0 + 0.2
while y < BAR1 - 0.15:
    bottle(7.38, y, 0.95, rnd.choice(BOTTLES), rnd.uniform(0.17, 0.27))
    y += rnd.uniform(0.22, 0.52)
for k, y in enumerate((3.35, 3.5, 5.2, 5.32, 5.44)):
    glass(7.3, y, 0.95)
for y, colour in ((3.2, (240, 120, 160)), (4.7, (120, 220, 200))):
    glass(5.87, y, 1.09, colour)
bottle(5.97, 4.95, 1.09, (215, 160, 60), 0.2)
rod((5.92, 3.9, 1.09), (5.92, 3.9, 1.31), 0.07, STEEL, (230, 232, 236), sides=10, end_radius=0.085)  # the shaker
rod((5.92, 3.9, 1.31), (5.92, 3.9, 1.37), 0.085, STEEL, GOLD, sides=10, end_radius=0.04)
# a neon glass over the mirror
NEON = lambda a, b, colour: rod((LOUNGE_E - 0.05, *a), (LOUNGE_E - 0.05, *b), 0.022, WHITE, colour, sides=5, caps=False)
C = (BAR0 + BAR1) / 2
for a, b in (((C - 0.36, 2.56), (C + 0.36, 2.56)), ((C - 0.36, 2.56), (C, 2.33)), ((C + 0.36, 2.56), (C, 2.33)),
             ((C, 2.33), (C, 2.22)), ((C - 0.18, 2.22), (C + 0.18, 2.22))):
    NEON(a, b, (255, 80, 170))
NEON((C - 0.02, 2.47), (C + 0.44, 2.61), (90, 255, 210))
rod((LOUNGE_E - 0.075, C - 0.02, 2.47), (LOUNGE_E - 0.04, C - 0.02, 2.47), 0.065, WHITE, (140, 255, 120), sides=8)

# ---- the card table where Ronnie practised
TABLE = (2.05, 7.5)
cylinder(*TABLE, 0.0, 0.04, 0.34, WOOD, (120, 80, 60), 12)
cylinder(*TABLE, 0.04, 0.72, 0.09, WOOD, (120, 80, 60), 8)
cylinder(*TABLE, 0.72, 0.775, 0.68, WOOD, (170, 100, 70), 14)
cylinder(*TABLE, 0.775, 0.781, 0.59, 'ar_felt', sides=14, tile=0.5)
solid(TABLE[0] - 0.64, TABLE[1] - 0.64, 0, TABLE[0] + 0.64, TABLE[1] + 0.64, 0.92)
for angle in (90, 215, 325):
    a = math.radians(angle)
    chair(TABLE[0] + 0.93 * math.cos(a), TABLE[1] + 0.93 * math.sin(a), TABLE)
    for k, side in enumerate((-0.04, 0.04)):
        lying(TABLE[0] + 0.4 * math.cos(a) - side * math.sin(a), TABLE[1] + 0.4 * math.sin(a) + side * math.cos(a), 0.783 + 0.001 * k,
              0.07, 0.105, 'card%d' % ((angle + k) % 6), angle + 180 + 10 * k)
for k in range(5):  # the row of the dealer
    lying(TABLE[0] - 0.18 + 0.09 * k, TABLE[1] - 0.02, 0.783, 0.07, 0.105, 'card6' if k == 4 else 'card%d' % k, 90)
for dx, dy, colour, high in ((0.3, 0.12, (220, 40, 50), 6), (0.36, 0.02, (40, 90, 200), 4), (0.29, -0.09, (40, 160, 80), 7),
                             ):
    for k in range(high // 2):
        rod((TABLE[0] + dx, TABLE[1] + dy, 0.781 + 0.026 * k), (TABLE[0] + dx, TABLE[1] + dy, 0.803 + 0.026 * k), 0.032, STEEL,
            colour if k % 2 == 0 else (240, 236, 224))


# ---- the lamp like a pineapple
def pineapple(x, y, z):
    profile = ((0.0, 0.08), (0.05, 0.13), (0.14, 0.155), (0.23, 0.145), (0.31, 0.11), (0.36, 0.06))
    for (z0, r0), (z1, r1) in zip(profile, profile[1:]):
        rod((x, y, z + z0), (x, y, z + z1), r0, 'ar_pineapple', sides=12, caps=False, end_radius=r1)
    m.face([(x, y, z + 0.36) + 0.06 * c for c in sets._ring(np.array((0.0, 0, 1)), 12)[:-1]], (0, 0, 1), 'ar_pineapple')      # the top
    for k in range(9):
        a = k * 2 * math.pi / 9
        base = lambda s: (x + 0.05 * math.cos(a + s), y + 0.05 * math.sin(a + s), z + 0.36)
        tip = (x + 0.17 * math.cos(a), y + 0.17 * math.sin(a), z + 0.45 + 0.07 * (k % 3))
        for normal in (1, -1):
            m.face([base(-0.6), base(0.6), tip], (math.cos(a) * normal, math.sin(a) * normal, 0.6 * normal), WHITE, (80, 170, 70))
    rod((x, y, z + 0.36), (x, y, z + 0.66), 0.012, STEEL, GOLD, sides=5)
    rod((x, y, z + 0.6), (x, y, z + 0.86), 0.24, 'kb_lightshade', (255, 214, 140), sides=14, caps=False, end_radius=0.13, inside=True)
    m.face([(x + 0.2 * math.cos(a), y + 0.2 * math.sin(a), z + 0.63) for a in np.arange(12) * math.pi / 6], (0, 0, -1), WHITE,
           (255, 240, 190), light=1.38)


def pineapple_skin():
    image = Image.new('RGB', (128, 128), (232, 170, 40))
    d = ImageDraw.Draw(image)
    for k in range(-128, 256, 26):
        d.line((k, 0, k + 128, 128), fill=(150, 90, 24), width=4)
        d.line((k, 128, k + 128, 0), fill=(150, 90, 24), width=4)
    for i in range(11):
        for j in range(11):
            d.ellipse((13 * i - 3, 13 * j - 3, 13 * i + 3, 13 * j + 3), fill=(120, 110, 30) if (i + j) % 2 == 0 else (250, 200, 70))
    return grain(image, 4, 8)


p.texture('ar_pineapple', pineapple_skin(), plain=True)
things.texture('kb_lightshade')
SIDE = (3.0, 6.3)
cylinder(*SIDE, 0.0, 0.03, 0.2, STEEL, GOLD, 10)
cylinder(*SIDE, 0.03, 0.5, 0.025, STEEL, GOLD, 6)
cylinder(*SIDE, 0.5, 0.535, 0.28, WOOD, (170, 100, 70), 14)
solid(SIDE[0] - 0.27, SIDE[1] - 0.27, 0, SIDE[0] + 0.27, SIDE[1] + 0.27, 1.4)
pineapple(*SIDE, 0.535)

# ---- the rest of the lounge: the table of the television, a coffee table and the sofa's cushions
m.box((WEST, 4.14, 0.08), (0.72, 5.14, 0.46), WOOD, (150, 100, 70), skip='x')
for y in (4.2, 5.05):
    m.box((0.26, y - 0.02, 0.0), (0.66, y + 0.02, 0.08), STEEL, GOLD, skip='zZ')
m.box((0.721, 4.2, 0.14), (0.724, 4.62, 0.4), WHITE, (90, 60, 50), skip='x')
solid(WEST, 4.14, 0, 0.72, 5.14, 0.46)
# coffee table with a glass top and gold legs
for x in (1.42, 1.98):
    for y in (4.2, 5.1):
        rod((x, y, 0), (x, y, 0.4), 0.022, STEEL, GOLD, sides=6)
m.box((1.36, 4.12, 0.4), (2.04, 5.18, 0.43), STEEL, (170, 210, 215))
solid(1.36, 4.12, 0, 2.04, 5.18, 0.43)
glass(1.65, 4.35, 0.43, (240, 150, 190))
lying(1.7, 4.8, 0.432, 0.19, 0.19, 'list', 160)
lying(1.55, 4.62, 0.433, 0.07, 0.105, 'card0', 20)
lying(1.62, 4.57, 0.434, 0.07, 0.105, 'card1', 45)


# ---- pictures on the walls of the lounge
def framed(centre, normal, width, height, name, colour=GOLD):
    n, c = np.asarray(normal, float), np.asarray(centre, float)
    along = np.abs(np.cross(UP, n))
    w, h = width / 2, height / 2
    for a0, a1, z0, z1 in ((-w - 0.04, w + 0.04, h, h + 0.04), (-w - 0.04, w + 0.04, -h - 0.04, -h), (-w - 0.04, -w, -h, h),
                           (w, w + 0.04, -h, h)):
        q = (c + along * a0 + (0, 0, z0), c + along * a1 + (0, 0, z1) + n * 0.03)
        m.box(np.minimum(*q), np.maximum(*q), STEEL, colour)
    board(c + n * 0.008, n, width, height, name)


framed((HALL_E - 0.001, 10.3, 1.55), (-1, 0, 0), 0.72, 1.08, 'poster')
framed((LOUNGE_E - 0.001, 8.55, 1.6), (-1, 0, 0), 0.7, 0.53, 'city')
framed((WEST + 0.001, 8.0, 1.6), (1, 0, 0), 1.0, 0.75, 'strip')
framed((4.05, SOUTH + 0.001, 1.75), (0, 1, 0), 0.5, 0.5, 'odds')

# ---- the hall: coat hooks, a shelf with the mail and a mat
m.box((2.9, HALL_N - 0.03, 1.62), (4.3, HALL_N, 1.74), WOOD, (150, 100, 70), skip='Y')
for x in (3.05, 3.45, 3.85):
    rod((x, HALL_N - 0.03, 1.66), (x, HALL_N - 0.11, 1.69), 0.012, STEEL, GOLD, sides=5)
solid(2.86, HALL_N - 0.13, 0.9, 3.96, HALL_N, 1.75)
# a jacket with sequins and a long scarf that were left behind
q = [(2.9, HALL_N - 0.09, 0.95), (3.22, HALL_N - 0.09, 0.95), (3.19, HALL_N - 0.09, 1.56), (3.11, HALL_N - 0.09, 1.66), (2.99, HALL_N - 0.09, 1.66),
     (2.92, HALL_N - 0.09, 1.56)]
x, y_, w, h = REGIONS['seq_pink']
m.face(q, (0, -1, 0), 'ar_sheet', uv=[((x + 8 + (c[0] - 2.9) * 300) / 1024, (y_ + 200 - (c[2] - 0.95) * 260) / 1024) for c in q])
m.box((3.83, HALL_N - 0.11, 0.95), (3.92, HALL_N - 0.09, 1.68), WHITE, (60, 200, 190), skip='')
m.box((4.45, HALL_N - 0.26, 0.82), (4.82, HALL_N, 0.86), WOOD, (150, 100, 70), skip='Y')
solid(4.45, HALL_N - 0.26, 0.72, 4.82, HALL_N, 0.9)
for x in (4.5, 4.77):
    m.box((x - 0.015, HALL_N - 0.2, 0.72), (x + 0.015, HALL_N, 0.82), STEEL, GOLD, skip='Y')
for k, turned in enumerate((80, 104, 93)):
    lying(4.63, HALL_N - 0.13, 0.861 + 0.002 * k, 0.17, 0.17, 'letters' if k == 2 else ('water' if k else 'phone'), turned)
m.face([(2.7, 10.05, 0.006), (3.45, 10.05, 0.006), (3.45, 11.15, 0.006), (2.7, 11.15, 0.006)], UP, WHITE, (140, 90, 60), light=0.8)

# ---- the kitchen: a calendar, a list, a round table with two chairs, boxes that were never taken
board((14.15, MIDDLE - 0.006, 1.6), (0, -1, 0), 0.42, 0.42, 'calendar', tilt=-2)
board((14.62, MIDDLE - 0.007, 1.45), (0, -1, 0), 0.24, 0.24, 'list', tilt=5)
DINE = (12.0, 2.35)
cylinder(*DINE, 0.0, 0.03, 0.3, STEEL, (200, 205, 210), 12)
cylinder(*DINE, 0.03, 0.72, 0.045, STEEL, (220, 225, 230), 8)
cylinder(*DINE, 0.72, 0.76, 0.52, STEEL, (215, 220, 225), 12, top=WHITE, top_colour=(245, 150, 160))
solid(DINE[0] - 0.45, DINE[1] - 0.45, 0, DINE[0] + 0.45, DINE[1] + 0.45, 0.9)
chair(DINE[0] - 0.77, DINE[1], DINE, seat=WHITE, frame=(225, 230, 235))
chair(DINE[0] + 0.77, DINE[1], DINE, seat=WHITE, frame=(225, 230, 235))
lying(12.2, 2.45, 0.763, 0.21, 0.28, 'power', 100)
lying(11.8, 2.2, 0.764, 0.21, 0.21, 'letters', 250)


def packing_box(x, y, z, wide, deep, high, look=90):
    turned_box((x, y, z), look, (-wide / 2, -deep / 2, 0), (wide / 2, deep / 2, high), WHITE, (176, 134, 84))
    a = math.radians(look)
    n = np.array((math.cos(a), math.sin(a), 0))
    board(np.array((x, y, z + high / 2)) + n * (deep / 2 + 0.003), n, min(wide, high) * 0.8, min(wide, high) * 0.8, 'box')
    solid(x - wide / 2, y - deep / 2, z, x + wide / 2, y + deep / 2, z + high)


packing_box(15.25, 0.62, 0.0, 0.62, 0.55, 0.46, 180)
packing_box(15.28, 0.66, 0.46, 0.5, 0.44, 0.38, 168)
packing_box(14.45, 0.55, 0.0, 0.55, 0.5, 0.42, 90)

# ---- the bedroom: a round bed with a padded head, a dresser, an open suitcase
BED = (14.35, 9.45)
cylinder(*BED, 0.0, 0.3, 0.96, STEEL, GOLD, 16)
cylinder(*BED, 0.3, 0.56, 1.05, 'ar_rose', sides=16, tile=0.9)
for k in range(9):  # the padded head of the bed, along its north side
    a = math.radians(30 + 15 * k)
    c = (BED[0] + 1.14 * math.cos(a), BED[1] + 1.14 * math.sin(a), 0)
    top = 1.15 + 0.3 * math.sin(math.radians(k * 22.5))
    turned_box(c, math.degrees(a) + 180, (-0.155, -0.06, 0.2), (0.155, 0.05, top), 'ar_rose', tile=0.55)
for dx, turn_ in ((-0.34, -10), (0.34, 12)):
    turned_box((BED[0] + dx, BED[1] + 0.6, 0.56), 270 + turn_, (-0.27, -0.16, 0), (0.27, 0.16, 0.12), WHITE, (250, 226, 232))
# the cover, thrown back
m.face([(13.6, 8.85, 0.565), (14.65, 8.55, 0.57), (15.0, 9.3, 0.6), (13.85, 9.55, 0.565)], UP, 'ar_plum', (255, 210, 230), 0.8)
solid(BED[0] - 0.95, BED[1] - 0.95, 0, BED[0] + 0.95, BED[1] + 0.95, 0.56)
solid(BED[0] - 1.15, BED[1] + 0.55, 0, BED[0] + 1.15, BED[1] + 1.22, 1.5)


def dresser(x0, x1, y0, high):
    """A chest of drawers with its back to the south."""
    m.box((x0, y0, 0.06), (x1, y0 + 0.5, high), WHITE, CREAM, skip='y')
    m.box((x0 - 0.02, y0, high), (x1 + 0.02, y0 + 0.52, high + 0.035), STEEL, GOLD, skip='y')
    for z in np.arange(0.12, high - 0.1, 0.23):
        m.box((x0 + 0.06, y0 + 0.5, z), (x1 - 0.06, y0 + 0.508, z + 0.19), WHITE, (232, 190, 196), skip='y')
        for x in (x0 + 0.3, x1 - 0.3):
            rod((x, y0 + 0.508, z + 0.1), (x, y0 + 0.535, z + 0.1), 0.022, STEEL, GOLD, sides=6)
    for x in (x0 + 0.05, x1 - 0.05):
        for y in (y0 + 0.05, y0 + 0.45):
            rod((x, y, 0), (x, y, 0.06), 0.028, STEEL, GOLD, sides=5)
    solid(x0, y0, 0, x1, y0 + 0.52, high + 0.04)


SB = MIDDLE + 0.12
dresser(9.2, 10.8, SB, 0.86)
for x, colour, tall in ((9.45, (240, 130, 170), 0.1), (9.58, (120, 200, 220), 0.14), (9.72, (220, 180, 80), 0.08)):
    bottle(x, SB + 0.2, 0.895, colour, tall)
m.box((10.25, SB + 0.1, 0.895), (10.62, SB + 0.36, 1.0), WHITE, (120, 40, 70))  # a jewellery box, open and empty
m.box((10.25, SB + 0.08, 1.0), (10.62, SB + 0.11, 1.24), WHITE, (120, 40, 70))
framed((10.0, SB + 0.001, 1.65), (0, 1, 0), 0.62, 0.46, 'strip')
# the suitcase that did not fit on the bus, open on the floor
CASE = (12.05, 6.2)
turned_box((*CASE, 0), 80, (-0.42, -0.28, 0), (0.42, 0.28, 0.16), WHITE, (170, 60, 80))
turned_box((*CASE, 0), 80, (-0.4, 0.28, 0.02), (0.4, 0.33, 0.6), WHITE, (170, 60, 80))
for u, v, colour, high in ((-0.2, 0.0, (60, 190, 180), 0.05), (0.14, 0.06, (240, 220, 120), 0.08), (0.05, -0.16, (240, 240, 240), 0.04),
                           (0.3, -0.12, (60, 50, 90), 0.06)):
    turned_box((*CASE, 0.16), 80, (u - 0.13, v - 0.1, 0), (u + 0.13, v + 0.1, high), WHITE, colour)
x, y_, w, h = REGIONS['seq_gold']
spin = math.radians(55)
for outline in (((-0.1, 0.55), (0.1, 0.55), (0.13, 0.28), (0.09, 0.03), (-0.09, 0.03), (-0.13, 0.28)),
                ((-0.09, 0.03), (0.09, 0.03), (0.19, -0.62), (-0.19, -0.62))):
    m.face([(12.55 + u * math.cos(spin) - v * math.sin(spin), 6.8 + u * math.sin(spin) + v * math.cos(spin), 0.012) for u, v in outline], UP,
           'ar_sheet', uv=[((x + w / 2 + u / 0.2 * (w / 2 - 1)) / 1024, (y_ + 1 + (0.55 - v) / 1.17 * (h - 2)) / 1024) for u, v in outline])
solid(CASE[0] - 0.45, CASE[1] - 0.45, 0, CASE[0] + 0.45, CASE[1] + 0.45, 0.6)



def rug(x, y, rx, ry, colour, rim, z=0.006):
    """A round rug with a rim of another colour."""
    for part, c, dz in ((1.0, rim, 0.0), (0.84, colour, 0.002)):
        m.face([(x + rx * part * math.cos(a), y + ry * part * math.sin(a), z + dz) for a in np.arange(12) * math.pi / 6], UP,
               'ar_rug', c, light=1.0)


# the empty wardrobe of the bedroom stands open: what hung there went on the bus
WX, WY0, WY1 = LOUNGE_E + 0.12, 5.4, 6.7
m.box((WX, WY0, 0.0), (WX + 0.56, WY0 + 0.04, 2.0), WHITE, CREAM, skip='x')
m.box((WX, WY1 - 0.04, 0.0), (WX + 0.56, WY1, 2.0), WHITE, CREAM, skip='x')
m.box((WX, WY0 + 0.04, 1.96), (WX + 0.56, WY1 - 0.04, 2.0), WHITE, CREAM, skip='xyY')
m.box((WX, WY0 + 0.04, 0.06), (WX + 0.56, WY1 - 0.04, 0.12), WHITE, CREAM, skip='xyY')
m.face([(WX + 0.004, WY0, 0), (WX + 0.004, WY1, 0), (WX + 0.004, WY1, 2.0), (WX + 0.004, WY0, 2.0)], (1, 0, 0), 'ar_rug', (196, 150, 160))
rod((WX + 0.28, WY0 + 0.04, 1.75), (WX + 0.28, WY1 - 0.04, 1.75), 0.014, STEEL, GOLD, sides=5)
for y in (5.65, 5.98, 6.42):
    for a, b in (((-0.17, 1.64), (0.0, 1.71)), ((0.17, 1.64), (0.0, 1.71)), ((-0.17, 1.64), (0.17, 1.64)), ((0.0, 1.71), (0.0, 1.76))):
        rod((WX + 0.28 + a[0], y, a[1]), (WX + 0.28 + b[0], y, b[1]), 0.012, WOOD, (210, 150, 100), sides=4, caps=False)
packing_box(WX + 0.3, 5.75, 0.12, 0.4, 0.4, 0.3, 0)
solid(WX, WY0, 0, WX + 0.56, WY1, 2.0)
rug(12.2, 7.9, 1.0, 1.0, (244, 232, 214), (232, 190, 90))
# the listening corner of the lounge, before the stereo: a rug, two round cushions and the records that were left out
rug(4.3, 1.75, 1.7, 1.25, (236, 140, 170), (244, 232, 214))
for x, y in ((3.45, 1.5), (4.2, 2.45)):
    cylinder(x, y, 0.0, 0.34, 0.32, 'ar_red', (255, 255, 255), 12, top='ar_red')
    solid(x - 0.26, y - 0.26, 0, x + 0.26, y + 0.26, 0.34)
for k, (x, y, turned, colour) in enumerate(((4.75, 1.45, 15, (60, 90, 170)), (5.02, 1.7, -30, (230, 180, 50)), (4.55, 1.05, 50, (60, 150, 110)))):
    a, z = math.radians(turned), 0.012 + 0.003 * k
    m.face([(x + 0.22 * math.cos(a + q), y + 0.22 * math.sin(a + q), z) for q in np.arange(4) * math.pi / 2], UP, WHITE, colour)
    m.face([(x + 0.06 * math.cos(q), y + 0.06 * math.sin(q), z + 0.001) for q in np.arange(8) * math.pi / 4], UP, WHITE, (32, 30, 34))
# a night table with a small lamp beside the bed
cylinder(13.2, 10.35, 0.0, 0.52, 0.22, WHITE, CREAM, 12, top=STEEL, top_colour=GOLD)
rod((13.2, 10.35, 0.52), (13.2, 10.35, 0.8), 0.015, STEEL, GOLD, sides=5)
rod((13.2, 10.35, 0.74), (13.2, 10.35, 0.92), 0.14, 'kb_lightshade', (255, 170, 190), sides=12, caps=False, end_radius=0.08, inside=True)
solid(12.98, 10.13, 0, 13.42, 10.57, 0.53)
framed((8.95, NORTH - 0.001, 1.55), (0, -1, 0), 0.72, 1.08, 'poster')
packing_box(9.75, 8.82, 0.0, 0.55, 0.5, 0.42, 270)
packing_box(8.25, 8.8, 0.0, 0.6, 0.5, 0.5, 262)

# ---- more of the kitchen: open shelves with the plates and jars, and a rag rug before the sink
KX = LOUNGE_E + 0.12
for z in (0.06, 0.55, 1.05, 1.55):
    m.box((KX, 3.0, z), (KX + 0.34, 4.5, z + 0.035), WHITE, (240, 200, 90), skip='x')
for y in (3.0, 4.46):
    m.box((KX, y, 0.0), (KX + 0.34, y + 0.04, 1.75), WHITE, (240, 200, 90), skip='x')
solid(KX, 3.0, 0, KX + 0.34, 4.5, 1.75)
for y, z, colour, high, radius in ((3.2, 0.585, (90, 190, 200), 0.24, 0.08), 
                                   (4.25, 0.585, (232, 226, 210), 0.3, 0.09), (3.3, 1.085, (232, 226, 210), 0.07, 0.13),
                                   (3.68, 1.085, (240, 130, 150), 0.1, 0.11), (4.15, 1.085, (90, 190, 200), 0.2, 0.065),
                                   (4.34, 1.085, (90, 190, 200), 0.2, 0.065), (3.25, 1.585, (196, 120, 60), 0.2, 0.07),
                                   (4.2, 0.095, (196, 120, 60), 0.3, 0.13)):
    cylinder(KX + 0.17, y, z, z + high, radius, WHITE, colour, 6)
pineapple_at = (KX + 0.17, 3.85, 1.585)
for k, (dy, colour) in enumerate(((0.0, (240, 150, 40)), (0.09, (240, 190, 40)), (0.045, (200, 50, 60)))):  # fruit
    rod((pineapple_at[0], pineapple_at[1] + dy, 1.585 + 0.06 * (k == 2)), (pineapple_at[0], pineapple_at[1] + dy, 1.665 + 0.06 * (k == 2)),
          0.045, WHITE, colour, sides=8)
rug(10.9, 4.15, 0.85, 0.3, (90, 190, 200), (240, 130, 150))

# ---- the dressing room: the uniforms, a dressing table with lamps, a plume on a stand
RAIL = BATH_N - 0.3


def garment(x, y, name, dress):
    """A piece of clothing on a hanger, seen from the front and the back."""
    if dress:
        pieces = (((-0.1, 1.72), (0.1, 1.72), (0.13, 1.45), (0.09, 1.2), (-0.09, 1.2), (-0.13, 1.45)),
                  ((-0.09, 1.2), (0.09, 1.2), (0.19, 0.55), (-0.19, 0.55)))
    else:
        pieces = (((-0.07, 1.74), (0.07, 1.74), (0.17, 1.66), (0.15, 1.05), (0.0, 0.98), (-0.15, 1.05), (-0.17, 1.66)),)
    x0, y0, w, h = REGIONS[name]
    heights = [q[1] for outline in pieces for q in outline]
    low, high = min(heights), max(heights)
    for outline, normal, dy in [(o, n, d) for o in pieces for n, d in ((-1, -0.001), (1, 0.001))]:
        m.face([(x + u, y + dy, z) for u, z in outline], (0, normal, 0), 'ar_sheet',
               uv=[((x0 + w / 2 - normal * u / 0.2 * (w / 2 - 1)) / 1024, (y0 + 1 + (high - z) / (high - low) * (h - 2)) / 1024)
                   for u, z in outline])
    for a, b in (((-0.14, 1.72), (0.0, 1.79)), ((0.14, 1.72), (0.0, 1.79)), ((0.0, 1.79), (0.0, 1.86))):
        rod((x + a[0], y, a[1]), (x + b[0], y, b[1]), 0.008, STEEL, sides=4, caps=False)
    if not dress:  # the sleeves of the shirt
        for side in (-1, 1):
            arm = [(x + side * u, y, z) for u, z in ((0.1, 1.68), (0.17, 1.65), (0.235, 1.1), (0.175, 1.09))]
            for normal in (-1, 1):
                m.face(arm, (0, normal, 0), WHITE, (236, 236, 232), light=0.95)


rod((6.4, RAIL, 1.86), (10.0, RAIL, 1.86), 0.018, STEEL, GOLD, sides=6)
for x in (6.4, 10.0):
    rod((x, RAIL, 0), (x, RAIL, 1.88), 0.022, STEEL, GOLD, sides=6)
    rod((x, RAIL - 0.22, 0.02), (x, RAIL + 0.22, 0.02), 0.018, STEEL, GOLD, sides=5)
for k, (name, dress) in enumerate((('vest_red', False), ('vest_red', False), ('vest_black', False), ('vest_green', False),
                                   ('seq_gold', True), ('seq_blue', True), ('seq_pink', True))):
    garment(6.72 + 0.47 * k, RAIL + 0.02 * (k % 2), name, dress)
solid(6.35, RAIL - 0.2, 0, 10.05, BATH_N, 1.9)
m.box((6.5, BATH_N - 0.34, 2.02), (10.0, BATH_N, 2.05), WOOD, (170, 120, 90), skip='Y')
for x, colour in ((6.9, (240, 130, 170)), (7.7, CREAM), (8.9, (90, 190, 200)), (9.6, (170, 120, 80))):
    cylinder(x, BATH_N - 0.17, 2.05, 2.21, 0.15, WHITE, colour, 12)  # hat boxes
# shoes under the rail: black ones for the tables, and two pairs with high heels for the show


def shoe(x, y, colour, heel):
    side = lambda u: [(x + u, y - 0.14, 0.0), (x + u, y - 0.14, 0.04), (x + u, y - 0.06, 0.07), (x + u, y + 0.1, heel + 0.07),
                      (x + u, y + 0.1, heel), (x + u, y - 0.04, 0.0)]
    left, right = side(-0.04), side(0.04)
    m.face(left, (-1, 0, 0), WHITE, colour, light=0.85)
    m.face(right, (1, 0, 0), WHITE, colour, light=0.85)
    for i in range(6):
        j = (i + 1) % 6
        m.face([left[i], right[i], right[j], left[j]], (0, -0.3, 1) if 1 <= i <= 3 else (0, 0, -1), WHITE, colour, light=1.0)
    if heel:
        rod((x, y + 0.085, 0), (x, y + 0.085, heel + 0.02), 0.012, WHITE, colour, sides=5)


for x, colour, heel in ((6.9, BLACK, 0.0), (7.45, (70, 44, 30), 0.0), (8.4, (214, 170, 60), 0.09), (9.0, (210, 40, 80), 0.09)):
    for d in (-0.07, 0.07):
        shoe(x + d, RAIL - 0.1, colour, heel)
# the dressing table against the south wall, with its mirror and lamps
DS = NORTH + 0.12
m.box((7.25, DS, 0.72), (8.75, DS + 0.48, 0.78), WHITE, (240, 170, 185), skip='y')
for x in (7.3, 8.7):
    rod((x, DS + 0.43, 0), (x, DS + 0.43, 0.72), 0.025, STEEL, GOLD, sides=6)
m.box((7.55, DS, 0.95), (8.45, DS + 0.03, 1.8), STEEL, GOLD, skip='y')
m.box((7.6, DS + 0.03, 1.0), (8.4, DS + 0.034, 1.75), STEEL, (180, 208, 214), skip='y')
for x, z in [(7.5, 1.0 + 0.24 * k) for k in range(4)] + [(8.5, 1.0 + 0.24 * k) for k in range(4)] + [(7.7 + 0.3 * k, 1.87) for k in range(3)]:
    m.box((x - 0.028, DS, z - 0.028), (x + 0.028, DS + 0.05, z + 0.028), WHITE, (255, 244, 190), skip='y', light=1.3)
solid(7.25, DS, 0, 8.75, DS + 0.48, 0.78)
for x, colour in ((7.4, (230, 70, 110)), (7.52, (60, 60, 70)), (8.45, (140, 210, 220)), (8.6, (250, 220, 120))):
    bottle(x, DS + 0.3, 0.78, colour, 0.07)
lying(8.1, DS + 0.3, 0.782, 0.2, 0.2, 'note', 270)
STOOL = (8.0, DS + 0.82)
cylinder(*STOOL, 0.0, 0.03, 0.18, STEEL, GOLD, 10)
cylinder(*STOOL, 0.03, 0.42, 0.028, STEEL, GOLD, 6)
cylinder(*STOOL, 0.42, 0.5, 0.21, 'ar_rose', sides=12, tile=0.5)
solid(STOOL[0] - 0.18, STOOL[1] - 0.18, 0, STOOL[0] + 0.18, STOOL[1] + 0.18, 0.5)
SEATS.append((*STOOL, 270.0, (STOOL[0], DS)))


def plume(x, y):
    """A head dress of the show on a stand."""
    cylinder(x, y, 0.0, 0.03, 0.22, STEEL, GOLD, 10)
    cylinder(x, y, 0.03, 1.35, 0.025, STEEL, GOLD, 6)
    rod((x, y, 1.35), (x, y, 1.47), 0.1, STEEL, GOLD, sides=12, end_radius=0.085)
    for k in range(13):
        a = math.radians(-78 + 13 * k)
        base = np.array((x + 0.07 * math.sin(a), y, 1.45))
        tip = base + np.array((math.sin(a) * 0.52, 0.02 * (k % 2), math.cos(a) * 0.55 + 0.06))
        side = np.array((math.cos(a), 0, -math.sin(a))) * 0.075
        middle = base + (tip - base) * 0.65
        for normal in (-1, 1):
            m.face([base, middle + side, tip, middle - side], (0, normal, 0), WHITE, (250, 80, 160) if k % 2 else (255, 170, 205))
    solid(x - 0.2, y - 0.2, 0, x + 0.2, y + 0.2, 1.5)


plume(10.75, BATH_N - 0.4)
rug(9.3, 11.05, 1.0, 0.75, (226, 96, 142), (250, 220, 150))
framed((HALL_E + 0.121, 11.1, 1.55), (1, 0, 0), 0.72, 1.08, 'poster')

# ---- curtains of the windows, lamps and furniture of the game
extra_before = m


def stand(number, x, y, front, z=0.0, box=True):
    """A model of the game with the middle of its outline at (x, y), its underside z over the floor and its front towards `front`."""
    name, archive = assets.models()[number][:2]
    spin = sets.turn(front - 270)
    thing = scene.Thing(name, archive, (0, 0, 0), spin @ building.rows, number=number)
    v = np.vstack([q.v for q in thing.parts]) @ spin
    low, high = v.min(0), v.max(0)
    thing.position = p.world(local(x, y, z) - np.array((*((low + high)[:2] / 2), low[2])))[0]
    p.room.append(thing)
    if box:
        w, d, h = high - low
        solid(x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + h)
    return thing


def seat(number, x, y, at):
    """A sofa or armchair of the game that looks at the point `at`, straight along an axis."""
    look = round(math.degrees(math.atan2(at[1] - y, at[0] - x)) / 90) * 90 % 360
    SEATS.append((x, y, look, at))
    return stand(number, x, y, look)


seat(1706, 3.1, 4.65, (0.45, 4.65))          # the sofa looks at the television
seat(1754, 1.7, 2.45, (1.7, 4.65))           # the armchair at the coffee table
stand(1749, 0.47, 4.64, 0, 0.46, box=False)  # the television
stand(2099, 6.75, SOUTH + 0.29, 90)          # the stereo
stand(2350, 5.25, 3.35, 0)
stand(2350, 5.25, 4.45, 0)
stand(2350, 5.25, 5.55, 0)


def cushion(x, y, z, colour, half=0.22, thick=0.08, lean=0.07):
    """A soft square that leans against the back of the sofa, which is east of it."""
    corners = [np.array((x + lean * (dz > 0), y + dy * half, z + (dz + 1) * half)) for dy, dz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    middle = np.mean(corners, axis=0)
    for side in (-1, 1):
        for a, b in zip(corners, corners[1:] + corners[:1]):
            m.face([a, b, middle + (side * thick, 0, 0)], (side, 0, 0.3), 'ar_felt' if colour is None else WHITE,
                   colour or WHITE, light=0.85 + 0.2 * abs(a[2] - b[2] < 0.01))


cushion(3.25, 3.98, 0.44, (250, 110, 150))
cushion(3.25, 5.34, 0.44, (250, 190, 70))

kitchen = sets.kitchen(p, local(11.0, MIDDLE), 270, units=('fridge', 'sink', 'unit', 'cooker'), style='steel', splash='mp_gs_kitchwall',
                       wall_shelf=False, things=0, seed=5)
# The cooker of the game looks like the cupboard beside it even with rings on top: it gets a dark oven window and a pan.
cooker = next(t for t in p.room if t.number == 2339)
v = np.vstack([building.local(cooker.world(q.v)) for q in cooker.parts]) - (X0, Y0, F)
COOKER_X, front, top = float((v[:, 0].min() + v[:, 0].max()) / 2), float(v[:, 1].min()), float(v[:, 2].max())
m.box((COOKER_X - 0.36, front - 0.012, 0.2), (COOKER_X + 0.36, front + 0.03, 0.68), STEEL, (105, 105, 110), skip='Y')
m.box((COOKER_X - 0.29, front - 0.015, 0.26), (COOKER_X + 0.29, front - 0.012, 0.58), WHITE, (28, 26, 30), skip='Y')
rod((COOKER_X - 0.28, front - 0.045, 0.63), (COOKER_X + 0.28, front - 0.045, 0.63), 0.014, STEEL)
pan = (COOKER_X - 0.21, float(v[:, 1].max()) - 0.55)
cylinder(*pan, top + 0.006, top + 0.11, 0.12, WHITE, (190, 45, 50), 10, top=WHITE, top_colour=(60, 30, 30))
rod((pan[0] - 0.11, pan[1] - 0.04, top + 0.09), (pan[0] - 0.3, pan[1] - 0.12, top + 0.09), 0.015, WHITE, (30, 28, 28))
fridge = next(t for t in p.room if t.number == 2147)
v = np.vstack([building.local(fridge.world(q.v)) for q in fridge.parts]) - (X0, Y0, F)
FRIDGE_FRONT, FRIDGE_X = float(v[:, 1].min()), float((v[:, 0].min() + v[:, 0].max()) / 2)
for name, dx, z, w, h, tilt in (('power', -0.2, 1.38, 0.21, 0.28, 4), ('phone', 0.08, 1.3, 0.21, 0.28, -6), ('water', -0.12, 1.02, 0.2, 0.26, -3),
                                ('note', 0.2, 1.6, 0.22, 0.22, 7)):
    board((FRIDGE_X + dx, FRIDGE_FRONT - 0.006, z), (0, -1, 0), w, h, name, tilt)
    m.rod((FRIDGE_X + dx, FRIDGE_FRONT - 0.006, z + h / 2 - 0.02), (FRIDGE_X + dx, FRIDGE_FRONT - 0.028, z + h / 2 - 0.02), 0.022, WHITE,
          (240, 200, 60), sides=7)

sets.bathroom(p, local(4.45, BATH_N), 270, width=2.1, mirror='cabinet', tiles='ar_mosaic',
              towel=(60, 170, 170), seed=2)
m.face([(3.5, 11.9, 0.008), (4.5, 11.9, 0.008), (4.5, 12.3, 0.008), (3.5, 12.3, 0.008)], UP, 'ar_shag', (255, 190, 220), 0.6)

# The bath under the window, along the west wall, with its taps and the hand shower at the north end.
BATH = (HALL_W + 0.01, HALL_N + 0.13, HALL_W + 0.76, BATH_N - 0.01)
TUB = (246, 244, 236)
x0, y0, x1, y1 = BATH
m.box((x0, y0, 0.0), (x1, y1, 0.14), WHITE, (228, 190, 200))
for low, high in (((x0, y0), (x0 + 0.08, y1)), ((x1 - 0.08, y0), (x1, y1)), ((x0 + 0.08, y0), (x1 - 0.08, y0 + 0.08)),
                  ((x0 + 0.08, y1 - 0.08), (x1 - 0.08, y1))):
    m.box((*low, 0.14), (*high, 0.56), WHITE, TUB)
m.face([(x0 + 0.08, y0 + 0.08, 0.42), (x1 - 0.08, y0 + 0.08, 0.42), (x1 - 0.08, y1 - 0.08, 0.42), (x0 + 0.08, y1 - 0.08, 0.42)], UP, WHITE,
       (150, 210, 225))
solid(x0, y0, 0.0, x1, y1, 0.56)
middle = (x0 + x1) / 2
rod((middle, y1 - 0.04, 0.56), (middle, y1 - 0.04, 0.70), 0.016, STEEL)
rod((middle, y1 - 0.04, 0.70), (middle, y1 - 0.18, 0.70), 0.016, STEEL)
for dx in (-0.12, 0.12):
    rod((middle + dx, y1 - 0.04, 0.56), (middle + dx, y1 - 0.04, 0.63), 0.028, STEEL)

corner = sets.changing_corner(p, local(DRESS_E, (NORTH + 0.12 + BATH_N) / 2), 180, width=BATH_N - NORTH - 0.12, behind=1.2, height=H,
                              wall='ar_teal', door_frame=WOOD, zone=False, floor=(-1.85, 1.85, 3.2), seed=3)

# windows: (middle of the hole on the face of the wall of the room, direction into the room, width, heights, drapes, colour)
for at, facing, span, heights, depth, drapes, colour in (
        ((WEST, 3.29), 0, WEST_WINDOWS[0], TALL, 0.2, 'open', (240, 110, 150)), ((WEST, 5.765), 0, WEST_WINDOWS[1], TALL, 0.2, 'open', (240, 110, 150)),
        ((2.895, SOUTH), 90, SOUTH_WINDOWS[0], TALL, 0.2, 'open', (255, 200, 90)), ((5.215, SOUTH), 90, SOUTH_WINDOWS[1], TALL, 0.2, 'open', (255, 200, 90)),
        ((10.88, SOUTH), 90, SOUTH_WINDOWS[2], TALL, 0.2, 'blind', None), ((13.12, SOUTH), 90, SOUTH_WINDOWS[3], TALL, 0.2, 'blind', None),
        ((EAST, 3.91), 180, EAST_WINDOWS[0], TALL, 0.2, 'blind', None), ((EAST, 7.045), 180, EAST_WINDOWS[1], TALL, 0.2, 'half', (190, 90, 170)),
        ((1.175, NORTH), 270, FRONT_YARD_WINDOW, SMALL, 0.2, 'blind', None), ((HALL_W, 12.34), 0, BATH_WINDOW, SMALL, 0.2, 'blind', None)):
    sets.window(p, local(*at), facing, width=span[1] - span[0], sill=heights[0], height=heights[1] - heights[0], wall=depth,
                drapes=drapes, cloth_colour=colour or (255, 255, 255), seed=int(at[0] * 3 + at[1] * 7))

for x, y, colour in ((3.6, 3.4, (255, 170, 120)), (2.05, 7.5, (120, 220, 190)), (5.2, 8.0, (255, 214, 150)), (4.25, 10.3, (255, 190, 160)),
                     (11.7, 2.7, (255, 230, 140)), (11.3, 7.2, (240, 150, 200)), (9.4, 11.2, (255, 220, 170)), (4.2, 12.25, (255, 200, 200))):
    sets.ceiling_lamps(p, local(x, y), -90, ceiling=H, columns=1, style='shade', colour=colour, seed=int(x * 7 + y) % 50)

# ---- the doors inside
p.door('panel', local(BATH_DOOR[1] + 0.03, HALL_N + 0.06), 180, (-88, 88))
p.door('panel', local(LOUNGE_E + 0.06, BED_DOOR[1] + 0.03), 270, (-88, 88))
p.door('panel', local(DRESS_DOOR[0] - 0.03, NORTH + 0.06), 0, (-88, 88))

music.add(p, 'stereo', local(6.75, SOUTH + 0.62, 0.9), 'CSR 103.9', hours=(0, 0), volume=0.4, reach=12)

# ---- our models
m.make()

# ---- the building: the door, the windows and the space inside
LOW = -0.16


def box(x0, y0, z0, x1, y1, z1):
    return tuple(local(x0, y0, z0)), tuple(local(x1, y1, z1))


INSIDE = [box(0.03, 0.03, LOW, 15.85, NORTH + 0.17, H + 0.03),
          box(HALL_W - 0.19, NORTH - 0.1, LOW, DRESS_E + 0.02, BATH_N + 0.08, H + 0.03),
          box(DRESS_E - 0.1, NORTH - 0.1, LOW, 15.85, ALCOVE_N + 0.14, H + 0.03)]
# The porch of the building was 3.6 m deep behind the door. Its walls go.
PORCH = box(2.36, 9.50, LOW, 6.0, 11.45, H + 0.03)
DOORWAY = box(2.36, FRONT_HOLE[0], -0.03, HALL_W + 0.05, FRONT_HOLE[1], FRONT_TOP)
HOLES = [box(-0.05, a, TALL[0], WEST + 0.02, b, TALL[1]) for a, b in WEST_WINDOWS]
HOLES += [box(a, -0.05, TALL[0], b, SOUTH + 0.02, TALL[1]) for a, b in SOUTH_WINDOWS]
HOLES += [box(EAST - 0.02, a, TALL[0], EAST + 0.25, b, TALL[1]) for a, b in EAST_WINDOWS]
HOLES += [box(FRONT_YARD_WINDOW[0], NORTH - 0.02, SMALL[0], FRONT_YARD_WINDOW[1], NORTH + 0.25, SMALL[1]),
          box(2.29, BATH_WINDOW[0], SMALL[0], HALL_W + 0.02, BATH_WINDOW[1], SMALL[1])]
ROOMS = [box(WEST, SOUTH, -0.1, EAST, NORTH, H), box(HALL_W, NORTH - 0.1, -0.1, DRESS_E, BATH_N, H),
         box(DRESS_E - 0.1, NORTH - 0.1, -0.1, EAST, ALCOVE_N, H)]
parts = []
for q in building.parts:
    for low, high in ROOMS + [PORCH, DOORWAY] + HOLES:
        q = cut.part(q, low, high)
    parts.append(q)
solid_building = building.collision
wide = box(2.0, FRONT_HOLE[0] - 0.06, -0.05, HALL_W + 0.1, FRONT_HOLE[1] + 0.06, FRONT_TOP)
for low, high in INSIDE + [wide] + HOLES:
    solid_building = cut.collision(solid_building, low, high)
ours = scene.Thing(building.name, building.archive, building.position, building.rows, parts, solid_building, building.number,
                   building.quaternion)
p.model(ours, 'ar_venw_shell')
p.context[p.context.index(building)] = p.building = ours
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (building.number, ours.number, *building.position))

# ---- Open San Andreas: the teleport goes, the save point, the wardrobe, the locks and the garage come
p.remove_door('SVLAMD', 1408.0, 1897.1)
xyz = lambda q: '%.3f,%.3f,%.3f' % tuple(q)


def upright(x0, y0, x1, y1, z0=-0.3, z1=H + 0.3):
    a, b = world(x0, y0, z0), world(x1, y1, z1)
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (*a, *b)


SAVE_PICKUP, SAVE_POINT = (13.15, 7.0, 0.9), (10.55, 7.0, 0.02)
# The faces of the walls of the bedroom that CJ can stand before from elsewhere: the kitchen, the lounge, the dressing room and outside.
bedroom_walls = [((LOUNGE_E, MIDDLE), (15.88, MIDDLE)), ((LOUNGE_E, MIDDLE), (LOUNGE_E, NORTH)),
                 ((LOUNGE_E, NORTH + 0.12), (DRESS_E, NORTH + 0.12)), ((15.88, MIDDLE), (15.88, ALCOVE_N)),
                 ((DRESS_E, ALCOVE_N + 0.19), (15.88, ALCOVE_N + 0.19))]
door_corners = [(v.min(0), v.max(0)) for v in (np.vstack([building.local(t.world(q.v)) for q in t.parts]) - (X0, Y0, F)
                                               for t in p.doors + [FRONT])]
saving.check(SAVE_PICKUP, SAVE_POINT, bedroom_walls, door_corners)
away = np.subtract(SAVE_POINT[:2], SAVE_PICKUP[:2])
HEADING = math.degrees(math.atan2(-away[0], away[1])) % 360  # CJ looks away from the icon
DOOR_LINE = 'Door1=%d, %s' % (FRONT.number, xyz(FRONT.position))
p.ini += '''
[Indoor.HouseVenturasWest]
Box=%(south)s
Rotation=0
Name=SVLAMD
Sky=12
Windows=1

[Indoor.HouseVenturasWestBack]
Box=%(north)s
Rotation=0
Name=SVLAMD
Sky=12
Windows=1

[SavePoint.HouseVenturasWest]
Slot=3
Pickup=%(pickup)s
Point=%(point)s,%(heading).1f
Vanilla=2367.192,-1121.518,1050.382,2367.072,-1123.715,1049.875,183.259
Radius=60

; shut until the house is bought (property 9: $Property_Bought_Flags[9] = 1, at byte 2912 + 4 * 9)
[LockedDoors.HouseVenturasWest]
Bit=2948,0
%(door)s

[SwingDoors.HouseVenturasWest]
%(door)s, -88,84
''' % {'south': upright(0.0, 0.0, 15.88, NORTH), 'north': upright(HALL_W - 0.2, NORTH, DRESS_E + 0.12, BATH_N + 0.05),
       'pickup': xyz(world(*SAVE_PICKUP)), 'point': xyz(world(*SAVE_POINT)), 'heading': HEADING, 'door': DOOR_LINE}
p.ini += corner.zone
# The garage of the game beside the rooms opens for a person on foot within 3.5 m, also through a wall.
for i, b in enumerate((upright(0.0, 0.0, 15.88, NORTH + 0.2), upright(HALL_W - 0.1, NORTH + 0.2, DRESS_E + 0.12, BATH_N + 0.04))):
    p.ini += '\n[Garage.HouseVenturasWest%d]\nName=blob6\nMode=Away\nBox=%s\n' % (i + 1, b)

# ---- what must work
# The check looks at the front door from a point that is inside our lounge, west of the hall, where nobody outside can be.
p.explain('slit: the wall is open near (1408.86, 1895.96', 'seen from a point inside the lounge, beside the front door')
p.street = world(1.2, (FRONT_HOLE[0] + FRONT_HOLE[1]) / 2, 0.0)
p.opening(*box(2.34, FRONT_HOLE[0], -0.02, HALL_W, FRONT_HOLE[1], FRONT_TOP), axis=0)
spot = lambda x, y: world(x, y, 0.2)
p.goals = {'inside the front door': spot(3.3, 10.6), 'lounge': spot(4.2, 6.6), 'behind the bar': spot(6.75, 4.5),
           'card table': spot(3.5, 7.6), 'sofa': spot(2.3, 6.0), 'stereo': spot(6.75, 1.2), 'kitchen': spot(10.0, 2.5),
           'fridge': spot(FRIDGE_X, FRIDGE_FRONT - 0.6), 'bedroom': spot(10.0, 7.0), 'bed': spot(12.7, 8.5),
           'dressing room': spot(9.0, 11.0), 'wardrobe': p.world(corner.spot)[0], 'bathroom': spot(4.4, 12.1),
           'save point': spot(*SAVE_POINT[:2]), 'save icon': spot(*SAVE_PICKUP[:2])}
eye = lambda x, y: world(x, y, 1.65)
EYES = [eye(*q) for q in ((3.1, 10.6), (4.0, 8.0), (1.2, 6.0), (1.2, 1.2), (5.2, 1.5), (6.8, 6.4), (8.8, 1.2), (13.0, 1.4), (14.9, 4.2),
                          (8.5, 7.6), (14.8, 6.6), (7.0, 10.4), (10.6, 11.6), (4.5, 12.0))]


def shot(eye_at, target, fov=85, size=(1600, 1000), cut_at=None):
    return scene.picture(p.things(), world(*eye_at), world(*target), size, fov,
                         cut=None if cut_at is None else CORNER[2] + cut_at)


VIEWS = {
    'hall': ((3.0, 10.6, 1.65), (6.0, 6.5, 0.9), 90),
    'bar': ((2.8, 7.0, 1.75), (7.6, 2.8, 0.9), 85),
    'card': ((5.3, 8.7, 1.9), (0.8, 5.8, 0.4), 85),
    'tv': ((6.3, 7.6, 1.8), (0.8, 2.6, 0.4), 85),
    'south': ((1.0, 7.6, 1.8), (5.8, 0.6, 0.6), 80),
    'back': ((0.7, 0.8, 1.8), (6.0, 7.5, 0.6), 85),
    'kitchen': ((8.2, 0.7, 1.9), (13.0, 5.0, 0.7), 90),
    'cooker': ((12.6, 3.0, 2.1), (12.6, 5.0, 0.8), 75),
    'listen': ((2.0, 4.0, 2.0), (5.2, 1.0, 0.2), 80),
    'dining': ((15.2, 4.6, 1.85), (8.8, 0.5, 0.5), 90),
    'bed': ((8.3, 6.0, 1.85), (15.0, 9.8, 0.5), 85),
    'bed2': ((15.2, 8.0, 1.85), (8.5, 5.6, 0.5), 90),
    'dressing': ((11.0, 9.6, 1.85), (6.8, 12.9, 0.8), 90),
    'vanity': ((6.4, 12.3, 1.85), (10.0, 9.2, 0.6), 90),
    'corner': ((6.6, 10.2, 1.7), (12.8, 11.4, 1.0), 80),
    'bath': ((5.6, 11.7, 1.95), (3.0, 13.0, 0.4), 95),
    'entry': ((5.6, 9.7, 1.75), (2.4, 11.0, 0.8), 90),
    'front': ((-9.0, 14.0, 2.2), (2.5, 8.0, 1.2), 75),
    'southout': ((7.5, -13.0, 2.0), (7.8, 0.0, 1.4), 70),
    'eastout': ((26.0, 3.0, 2.6), (15.8, 5.5, 1.2), 70),
    'door': ((-2.5, 10.6, 1.6), (2.4, 10.6, 1.2), 75),
}
PLAN = ((8.0, 6.6, 17.5), (8.0, 6.62, 0.0), 62)

if __name__ == '__main__':
    # With names of views we only draw them, so that each run stays short.
    wanted = [a for a in sys.argv[1:]]
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'HouseVenturasWest')
    if wanted:
        os.makedirs(os.path.join(folder, 'tmp'), exist_ok=True)
        for name in wanted:
            if name == 'progress':
                image = Image.new('RGB', (1600, 900), (30, 30, 30))
                for i, v in enumerate(('hall', 'bar', 'card', 'kitchen', 'bed', 'dressing')):
                    image.paste(shot(*VIEWS[v], size=(400, 300)), (400 * (i % 2), 300 * (i // 2)))
                image.paste(shot(PLAN[0], PLAN[1], PLAN[2], (800, 660), H - 0.02), (800, 0))
                image.paste(shot(*VIEWS['front'], size=(400, 240)), (800, 660))
                image.paste(shot(*VIEWS['southout'], size=(400, 240)), (1200, 660))
                image.save(os.path.join(folder, 'progress.png'))
            elif name == 'plan':
                shot(PLAN[0], PLAN[1], PLAN[2], (1600, 1300), H - 0.02).save(os.path.join(folder, 'tmp', 'plan.png'))
            else:
                shot(*VIEWS[name]).save(os.path.join(folder, 'tmp', name + '.png'))
    else:
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
        print(p.ini)
