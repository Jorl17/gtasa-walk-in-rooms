"""Billy's Records, the record shop of Angel Pine: bins of records, a wall of sleeves, a listening corner, and Billy's counter.

The building model is the block with the photo lab, so this place continues from it. The front of the shop is one of the three
painted bays of "BILLY'S RECORDS": the one beside the photo lab. The rooms of the barber and of Tony's store are behind the
other two bays, so their painted doors stay painted.

Everything inside is laid out in the frame F of the front wall: x goes along the front from its left end, y goes into the shop,
z is the height above the floor. The wall is turned 0.7 degrees against the frame of the building.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

import assets
import checks
import col
import cut
import dff
import music
import pictures
import scene
import txd
from place import Place
import sets

p = Place('RecordsAngelPine', 'wtown_bits2_05', (-2150, -2360), 12720, shared=True, after='PhotoLabAngelPine')

FRONT_TEXTURE = 'shpbill256hi'
ORIGIN = np.array((-23.109, -1.117, -3.48))  # the floor, 13 cm above the pavement, as in the photo lab
ALONG = np.array((0.273, -23.563, 0.0))
ALONG /= np.linalg.norm(ALONG)
F = np.array((ALONG, (-ALONG[1], ALONG[0], 0), (0, 0, 1)))  # rows: model_point = f @ F + ORIGIN
F_ROWS = F @ p.building.rows


def local(f):
    """From F to the frame of the building."""
    return np.asarray(f, float) @ F + ORIGIN


def world(f):
    return p.world(local(f))[0]


def turn(degrees):
    a = np.radians(degrees)
    return np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]])


# Sizes of the room and of the openings, in F. One painted bay is 7.86 m wide.
LEFT, RIGHT, FRONT, BACK, CEILING = 0.15, 7.75, 0.25, 8.4, 3.2
DOORWAY = ((0.79, 0.0), (2.06, 2.20))  # the painted door with its frame
DOOR_HOLE = (0.955, 1.845, 2.07)  # the opening that the door covers
WINDOWS = (((3.77, 0.94), (5.07, 2.13)), ((5.72, 0.94), (7.015, 2.13)))  # the two painted windows with their frames
HOLES = (DOORWAY,) + WINDOWS
GLASS_Y = 0.07

# ---------------------------------------------------------------------------------------------------------------- pictures
PHOTOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name, 'photos')


def game_file(path, name):
    return txd.decode(txd.textures(open(assets.GAME + path, 'rb').read())[name]).convert('RGB')


def texture_of(archive, name):
    return txd.decode(txd.load(archive)[name]).convert('RGB')


def loading_art(number, box):
    """A part of a loading screen of the game, without its logo."""
    im = game_file('models/txd/loadsc%d.txd' % number, 'loadsc%d' % number)
    return im.crop(tuple(round(v * im.size[k % 2]) for k, v in enumerate(box)))


VIEWS = {
    'mountain': ((-2000, -1420, 160), (-2320, -1640, 340)),
    'lighthouse': ((95, -1975, 12), (154, -1945, 14)),
    'farm': ((-25, -20, 14), (-90, 30, 7)),
    'vinewood': ((1420, -950, 75), (1415, -805, 85)),
    'desert': ((-380, 1500, 45), (-800, 1600, 45)),
    'dam': ((-640, 1870, 60), (-900, 2050, 45)),
    'forest': ((-800, -1900, 60), (-1100, -2300, 50)),
    'town': ((-2330, -2230, 110), (-2150, -2410, 30)),
}


def view_of(name):
    path = os.path.join(PHOTOS, name + '.png')
    if not os.path.exists(path):
        os.makedirs(PHOTOS, exist_ok=True)
        eye, target = VIEWS[name]
        pictures.photo(eye, target, (384, 384), radius=300).save(path)
    return Image.open(path).convert('RGB')


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


INK, RED, BLUE, CREAM, YELLOW, BLACK_ = (35, 28, 24), (165, 40, 30), (30, 45, 100), (238, 228, 200), (245, 224, 120), (20, 18, 18)


def fit(draw, text, name, size, width):
    """The largest font up to `size` with which the text is no wider than `width`."""
    while draw.textlength(text, font=font(size, name)) > width:
        size -= 2
    return font(size, name)


def centred(picture, y, text, size, colour, name, box=None, shadow=None):
    d = ImageDraw.Draw(picture)
    x0, x1 = box or (0, picture.size[0])
    f = fit(d, text, name, size, (x1 - x0) * 0.9)
    x = (x0 + x1 - d.textlength(text, font=f)) / 2
    if shadow:
        d.text((x + 3, y + 3), text, font=f, fill=shadow)
    d.text((x, y), text, font=f, fill=colour)


def paper(size, colour=CREAM, seed=1, grain=5):
    noise = np.random.default_rng(seed).normal(0, grain, (size[1], size[0], 1))
    return Image.fromarray(np.clip(np.array(colour, float) + noise, 0, 255).astype(np.uint8))


# The sleeves: band, title, picture, font of the band, colour of the letters.
SLEEVES = [
    ('WHETSTONE RAMBLERS', 'Up the Mountain', lambda: view_of('mountain'), 'georgiab', CREAM),
    ('FLINT COUNTY', 'Porch Light', lambda: view_of('farm'), 'rockb', YELLOW),
    ('THE DUSTY MILES', 'Nowhere in Particular', lambda: view_of('desert'), 'impact', CREAM),
    ('THE HILL SET', 'Up in Lights', lambda: view_of('vinewood'), 'georgiab', CREAM),
    ('BEACON', 'Night Shift', lambda: view_of('lighthouse'), 'bahnschrift', CREAM),
    ('TALL TIMBER', 'Sawdust & Gravel', lambda: view_of('forest'), 'rockb', CREAM),
    ('SHERMAN SOUND', 'Spillway', lambda: view_of('dam'), 'impact', YELLOW),
    ('PINE HOLLOW', 'Home by Dark', lambda: view_of('town'), 'coopbl', CREAM),
    ('RED COUNTY CHOIR', 'Sunday Evening', lambda: texture_of('bdupsnew', 'bdup2_poster'), 'georgiab', CREAM),
    ('MISS LORETTA', 'Company at Home', lambda: texture_of('mp3', 'mp_apt1_pic3'), 'coopbl', INK),
    ('STILL POND', 'Gone Fishing', lambda: texture_of('mp3', 'mp_apt1_pic7'), 'georgiab', CREAM),
    ('OLD STONES', 'Ruin Me Twice', lambda: texture_of('mp3', 'mp_apt1_pic8'), 'impact', CREAM),
    ('THE GURNING CHIMPS', 'Face Ache', lambda: texture_of('bdupsnew', 'bdup2_mask'), 'impact', YELLOW),
    ('BASE 5', 'Wear It In', lambda: texture_of('mp3', 'gb_rapposter05'), None, None),
    ('BASE 5', 'Dog Days', lambda: texture_of('mp3', 'gb_rapposter02'), None, None),
    ('THE TRUTH TELLERS', 'They Are Listening', lambda: loading_art(4, (0.24, 0.02, 0.82, 0.55)), 'coopbl', INK),
    ('LOWRIDER', 'Sunday Cruise', lambda: loading_art(2, (0.30, 0.02, 0.82, 0.50)), 'impact', INK),
    ('PRETTY PENNY', 'Call Me Sometime', lambda: loading_art(6, (0.33, 0.02, 0.87, 0.52)), 'georgiab', INK),
    ('SLIM GRAVY', 'Gold Chain Blues', lambda: loading_art(11, (0.30, 0.03, 0.82, 0.51)), 'bahnschrift', INK),
    ('BIG EARL', 'Point Taken', lambda: loading_art(14, (0.34, 0.02, 0.86, 0.50)), 'rockb', INK),
    ('PEDAL POWER', 'Downhill', lambda: loading_art(5, (0.42, 0.02, 0.92, 0.48)), 'impact', INK),
    ('MADAME CHIC', 'Sunglasses at Night', lambda: loading_art(8, (0.38, 0.0, 0.90, 0.48)), 'coopbl', INK),
    ('THE CATS OF DILLIMORE', 'Nine Lives', lambda: texture_of('mp3', 'mp_apt1_pic4'), 'georgiab', INK),
    ('MORNING FOG', 'Back o\' Beyond', lambda: texture_of('mp3', 'mp_apt1_pic6'), 'georgiab', CREAM),
]
# The rest has only lettering, as many records did: (band, title, ground, letters, stripe)
PLAIN = [
    ('JUKE JOINT', 'greatest sides', (150, 40, 32), CREAM, (230, 180, 60)), ('SOUL KITCHEN', 'volume two', (222, 170, 40), INK, (150, 40, 32)),
    ('THE WIRE', 'live at the Panopticon', (28, 28, 34), YELLOW, (90, 140, 160)), ('BACK ROAD', '14 country favourites', (60, 90, 62), CREAM, (222, 170, 40)),
    ('DUB HARVEST', 'roots & culture', (40, 100, 60), YELLOW, (170, 40, 30)), ('MIDNIGHT LINE', 'slow songs', (40, 40, 90), CREAM, (200, 120, 150)),
    ('THE OVERDUE', 'rent party', (225, 215, 190), RED, (40, 40, 40)), ('NEON VALLEY', 'the remixes', (120, 40, 100), CREAM, (60, 180, 180)),
]


def sleeve(k):
    """One sleeve, 256 x 256."""
    if k < len(SLEEVES):
        band, title, picture, face, colour = SLEEVES[k]
        im = ImageEnhance.Contrast(picture().resize((256, 256), Image.LANCZOS)).enhance(1.05)
        if colour == INK:  # light sleeves: the portrait between two bands of card, so that no letters lie on a face
            card = paper((256, 256), (236, 228, 208), k)
            card.paste(im.resize((172, 172), Image.LANCZOS), (42, 46))
            im = card
        if face:  # pictures of rap posters carry their own lettering
            dark = colour != INK
            if dark:
                shade = Image.new('RGB', (256, 256), BLACK_)
                mask = np.zeros((256, 256), np.uint8)
                mask[:70] = np.linspace(170, 0, 70).astype(np.uint8)[:, None]
                mask[210:] = np.linspace(0, 190, 46).astype(np.uint8)[:, None]
                im = Image.composite(shade, im, Image.fromarray(mask))
            centred(im, 8, band, 34, colour, face, shadow=BLACK_ if dark else (235, 230, 215))
            centred(im, 222, title, 22, colour, 'georgiai', shadow=BLACK_ if dark else (235, 230, 215))
    else:
        band, title, ground, letters, stripe = PLAIN[k - len(SLEEVES)]
        im = paper((256, 256), ground, k)
        d = ImageDraw.Draw(im)
        d.ellipse((58, 92, 198, 232), outline=stripe, width=16)
        d.ellipse((112, 146, 144, 178), fill=stripe)
        centred(im, 18, band, 46, letters, 'impact')
        centred(im, 72, title, 20, letters, 'georgiai')
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 255, 255), outline=tuple(int(v * 0.5) for v in im.getpixel((2, 128))), width=2)
    return im


SLEEVE_COUNT = len(SLEEVES) + len(PLAIN)
assert SLEEVE_COUNT == 32
for sheet_number in range(2):
    sheet = Image.new('RGB', (1024, 1024))
    for i in range(16):
        sheet.paste(sleeve(16 * sheet_number + i), (256 * (i % 4), 256 * (i // 4)))
    p.texture('br_sleeves%d' % sheet_number, sheet)


def sleeve_uv(k):
    k %= SLEEVE_COUNT
    x, y = (k % 16) % 4, (k % 16) // 4
    return 'br_sleeves%d' % (k // 16), (x / 4, y / 4, (x + 1) / 4, (y + 1) / 4)


# Radio posters: the signs of the stations of the game on black card, four to a texture.
STATIONS = ('krose', 'kdst', 'mastersounds', 'radiox', 'csr', 'bounce', 'kjah', 'sfur')
for n in range(2):
    sheet = Image.new('RGB', (1024, 1024), (8, 8, 8))
    for i, name in enumerate(STATIONS[4 * n:4 * n + 4]):
        logo = game_file('models/fronten1.txd', 'radio_' + name).resize((448, 448), Image.BICUBIC)
        x, y = 512 * (i % 2), 512 * (i // 2)
        sheet.paste(logo, (x + 32, y + 32))
        ImageDraw.Draw(sheet).rectangle((x + 10, y + 10, x + 501, y + 501), outline=(190, 180, 150), width=5)
    p.texture('br_radio%d' % n, sheet)


def station_uv(name):
    k = STATIONS.index(name)
    x, y = (k % 4) % 2, (k % 4) // 2
    return 'br_radio%d' % (k // 4), (x / 2, y / 2, (x + 1) / 2, (y + 1) / 2)


def gig_poster(art, top, bottom, ground, letters):
    im = paper((512, 768), ground, len(top))
    im.paste(art.resize((464, 540), Image.LANCZOS), (24, 112))
    centred(im, 14, top, 84, letters, 'impact')
    centred(im, 668, bottom[0], 46, letters, 'impact')
    centred(im, 726, bottom[1], 28, letters, 'arialbd')
    return im.resize((512, 1024), Image.LANCZOS)  # a texture needs sides of a power of two; the poster on the wall is 2 x 3


p.texture('br_gig1', gig_poster(loading_art(4, (0.30, 0.0, 0.86, 0.66)), 'TRUTH TELLERS', ('ONE NIGHT ONLY', 'Angel Pine  -  Saturday  -  $4'), (224, 190, 90), INK))
p.texture('br_gig2', gig_poster(loading_art(14, (0.40, 0.0, 0.94, 0.64)), 'BIG EARL', ('AND HIS BAND', 'Every Friday in Blueberry'), (150, 46, 34), CREAM))
p.texture('br_gig4', gig_poster(texture_of('bdupsnew', 'bdup2_mask'), 'THE GURNING CHIMPS', ('FACE ACHE TOUR', 'Out now on record and tape'), (32, 30, 34), YELLOW))
p.texture('br_gig3', gig_poster(loading_art(6, (0.40, 0.0, 0.92, 0.62)), 'PRETTY PENNY', ('THE NEW ALBUM', 'Records - Tapes - Compact Discs'), (40, 66, 84), CREAM))
rap = texture_of('mp3', 'gb_rapposter02')
p.texture('br_base5', rap)
p.texture('br_gold', like=('dr_gsstudio', 'golddisc_128'))

# Signs painted or printed for the shop.
board = paper((1024, 256), (58, 40, 30), 3, 6)
ImageDraw.Draw(board).rectangle((12, 12, 1011, 243), outline=(220, 170, 70), width=8)
centred(board, 34, 'WE BUY  SELL  TRADE', 108, (236, 200, 110), 'coopbl')
centred(board, 176, 'used records and tapes  -  cash or store credit', 40, CREAM, 'georgiai')
p.texture('br_board', board)
listen = paper((512, 256), CREAM, 4)
centred(listen, 26, 'LISTENING CORNER', 60, RED, 'impact')
centred(listen, 124, 'Ask Billy for the record.', 36, INK, 'georgia')
centred(listen, 180, 'One side per customer.', 36, INK, 'georgia')
p.texture('br_listen', listen)
picks = paper((1024, 128), (228, 208, 160), 5)
centred(picks, 8, "BILLY'S PICKS", 92, RED, 'coopbl')
p.texture('br_picks', picks)
cdsign = paper((512, 256), (26, 26, 40), 6, 3)
centred(cdsign, 30, 'COMPACT DISCS', 64, (200, 220, 240), 'impact')
centred(cdsign, 130, 'from $14.99', 58, YELLOW, 'bahnschrift')
p.texture('br_cdsign', cdsign)
prices = paper((512, 512), (236, 232, 214), 7)
centred(prices, 18, 'PRICES', 66, RED, 'impact')
for i, text in enumerate(('New records .......... $7.99', 'New tapes .............. $8.99', 'Used records .......... $2.50',
                          'Singles ...................... 99c', 'Needles ................... $6.00')):
    ImageDraw.Draw(prices).text((34, 130 + 68 * i), text, font=font(28, 'courbd'), fill=INK)
p.texture('br_prices', prices)


def note(rows, seed, colour=(246, 232, 140)):
    """A note in Billy's hand, held by a strip of tape."""
    im = paper((256, 256), colour, seed)
    for i, text in enumerate(rows):
        centred(im, 46 + 44 * i + (210 - 44 * len(rows)) // 2 - 20, text, 34, BLUE, 'segoepr')
    ImageDraw.Draw(im).rectangle((88, 0, 168, 30), fill=(214, 204, 170))
    return im


NOTES = [('Side B is', 'the good one.', "- B."), ('Bought this', 'one twice.', 'No regrets.'), ('Played on', 'K-Rose to death.', 'Still good.'),
         ('Best of 1991.', 'Argue with', 'me. - B.'), ('Yes, we sell', 'CDs. No, they', 'are not warmer.'), ('Needles and', 'sleeves. Ask', 'me. - B.')]
notes = Image.new('RGB', (1024, 512))
for i, rows in enumerate(NOTES):
    notes.paste(note(rows, 20 + i, ((246, 232, 140), (240, 236, 222), (240, 200, 190))[i % 3]), (256 * (i % 4), 256 * (i // 4)))
p.texture('br_notes', notes)

# The back of a sleeve: the list of the songs, as lines of small print.
back = paper((256, 256), (206, 188, 150), 30)
d = ImageDraw.Draw(back)
d.rectangle((0, 0, 255, 255), outline=(120, 100, 76), width=3)
d.rectangle((24, 22, 170, 38), fill=(80, 62, 48))
for column, x in enumerate((24, 138)):
    for i, length in enumerate((90, 72, 96, 60, 84, 78)):
        d.rectangle((x, 66 + 22 * i, x + length - 8 * column, 72 + 22 * i), fill=(120, 100, 80))
d.rectangle((182, 214, 232, 236), fill=(90, 74, 60))
p.texture('br_back', back)

# Cards that stand up between the records, eight to a texture.
GENRES = ('COUNTRY', 'ROCK', 'SOUL', 'RAP', 'NEW IN', 'REGGAE', 'OLDIES', 'FUNK')
cards = paper((512, 512), (232, 222, 196), 8)
for i, text in enumerate(GENRES):
    centred(cards, 128 * (i // 2) + 36, text, 46, INK, 'impact', box=(256 * (i % 2), 256 * (i % 2) + 256))
p.texture('br_cards', cards)
dollar = paper((512, 128), (246, 226, 90), 9)
centred(dollar, 8, '$1 BIN', 92, RED, 'impact')
p.texture('br_dollar', dollar)

# Walls, floor and the rest.
p.texture('br_floor', like=('pirateship01', 'floorboard256128'))
p.texture('br_boards', like=('cunte_house1', 'darkplanks1'))
p.texture('br_crate', like=('ufo_bar', 'woodboards1'))
p.texture('br_rug', like=('bdupsnew', 'bdup2_rug'))
p.texture('br_spines', like=('dr_gsnew', 'cd_tex1'))
p.texture('br_speaker', like=('bdupshifi', 'bdup2_speakers'))
p.texture('br_record', like=('record1', 'record1'))
for archive, name in (('templae2land', 'comptwall10'), ('contachou1_lae2', 'cj_wood1'), ('contachou1_lae2', 'metalic_64'),
                      ('contachou1_lae2', 'cj_black_metal'), ('cj_hi_fi', 'cj_hi_fi'), ('cj_hi_fi', 'cj_lightwood')):
    p.texture(name, like=(archive, name))
sets.glass(p)
p.texture('white', Image.new('RGB', (16, 16), (245, 245, 242)), plain=True)
mottle = Image.fromarray((np.random.default_rng(13).random((32, 32)) * 255).astype(np.uint8)).resize((256, 256), Image.BICUBIC)
plaster = np.array((232, 232, 232.)) + (np.asarray(mottle, float)[..., None] - 128) * 0.10 + np.random.default_rng(14).normal(0, 3, (256, 256))[..., None]
p.texture('br_plaster', Image.fromarray(np.clip(plaster, 0, 255).astype(np.uint8)), plain=True)

# ---------------------------------------------------------------------------------------------------------------- meshes
LAMPS = [(1.55, 2.6), (3.85, 3.4), (6.2, 2.6), (2.6, 6.9), (6.2, 6.6)]
LAMP_Z = 2.80


def lamp_light(points):
    """Warm pools under the hanging lamps, on a darker ground."""
    points = np.atleast_2d(points)
    d = np.stack([np.linalg.norm((points - (x, y, LAMP_Z)) * (1, 1, 0.7), axis=1) for x, y in LAMPS], 1)
    return np.clip(0.72 + 0.34 * np.exp(-(d / 1.9) ** 2).sum(1), 0.72, 1.18)


class Mesh:
    """Flat faces in F, each with a texture and a shade. `solid` faces also go into the collision."""

    def __init__(self):
        self.faces = []  # (four points, four texture points, texture, colour, light factors, solid)
        self.boxes = []  # (low, high) of boxes that stop people

    def stop(self, low, high):
        self.boxes.append((tuple(map(float, low)), tuple(map(float, high))))

    def quad(self, points, uv, texture, colour=(255, 255, 255), light=1.0, solid=False, glow=False):
        """points go counter-clockwise as seen from the front. glow: a lamp, which the lamps do not light."""
        points = np.array(points, float)
        light = np.broadcast_to(light, 4).astype(float)
        if not glow:
            light = light * lamp_light(points)
        self.faces.append((points, np.array(uv, float), texture, tuple(colour), light, solid))

    def wall(self, corner, along, up, texture, uv=None, **kw):
        """A rectangle from `corner`, spanned by the edges `along` and `up`. Its front is along x up."""
        c, a, b = np.array(corner, float), np.array(along, float), np.array(up, float)
        if uv is None:
            uv = (0, 0, np.linalg.norm(a), np.linalg.norm(b))
        u0, v0, u1, v1 = uv
        self.quad([c, c + a, c + a + b, c + b], [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], texture, **kw)

    def box(self, centre, size, texture, yaw=0, scale=1.0, bottom=True, **kw):
        """A closed box, or one without its bottom when nobody can see that. yaw turns it counter-clockwise, in degrees."""
        h = np.array(size, float) / 2
        r = turn(yaw)
        if kw.pop('solid', False):
            reach = np.abs(r).T @ h
            self.stop(np.array(centre) - reach, np.array(centre) + reach)
        for axis in range(3):
            for sign in (1, -1):
                n = np.zeros(3)
                n[axis] = sign
                if axis == 2 and sign < 0 and not bottom:
                    continue
                up = np.array((0, 0, 1.0)) if axis < 2 else np.array((0, 1.0, 0))
                right = np.cross(up, n)
                w, t = abs(right) @ h, abs(up) @ h
                c = n * h - right * w - up * t
                self.wall(c @ r + centre, 2 * w * right @ r, 2 * t * up @ r, texture, uv=(0, 0, 2 * w * scale, 2 * t * scale), **kw)

    def cylinder(self, start, end, radius, texture, sides=10, end_radius=None, caps=True, inside=False, **kw):
        start, end = np.array(start, float), np.array(end, float)
        if kw.pop('solid', False):
            self.stop(np.minimum(start, end) - (radius, radius, 0), np.maximum(start, end) + (radius, radius, 0))
        axis = (end - start) / np.linalg.norm(end - start)
        x = np.cross(axis, (0, 0, 1.0) if abs(axis[2]) < 0.9 else (1.0, 0, 0))
        x /= np.linalg.norm(x)
        y = np.cross(axis, x)
        r1 = radius if end_radius is None else end_radius
        ring = [x * np.cos(a) + y * np.sin(a) for a in np.linspace(0, 2 * np.pi, sides + 1)]
        for i in range(sides):
            a, b = ring[i], ring[i + 1]
            points = [start + a * radius, start + b * radius, end + b * r1, end + a * r1]
            uv = [(i / sides * 2, 1), ((i + 1) / sides * 2, 1), ((i + 1) / sides * 2, 0), (i / sides * 2, 0)]
            self.quad(points, uv, texture, **kw)
            if inside:
                self.quad(points[::-1], uv[::-1], texture, **kw)
            if caps:
                for centre, rr, pts in ((start, radius, (b, a)), (end, r1, (a, b))):
                    self.quad([centre, centre + pts[0] * rr, centre + pts[1] * rr, centre], [(.5, .5), (0, 0), (1, 0), (.5, .5)], texture, **kw)

    def make(self, day=164, night=142):
        v, t, mat, uv, normal, shade_day, shade_night, materials, keys = [], [], [], [], [], [], [], [], {}
        solid_v, solid_t = [], []
        warm = np.array((1.0, 0.91, 0.77))
        for points, q_uv, texture, colour, light, solid in self.faces:
            key = (texture, colour)
            if key not in keys:
                keys[key] = len(materials)
                materials.append(dff.material(texture, colour=colour + (255,)))
            base = len(v)
            v += list(points)
            uv += list(q_uv)
            n = np.cross(points[1] - points[0], points[2] - points[0]) + np.cross(points[2] - points[0], points[3] - points[0])
            normal += [n / (np.linalg.norm(n) + 1e-12)] * 4
            for k in light:
                shade_day.append([int(min(255, day * k * w)) for w in warm] + [255])
                shade_night.append([int(min(255, night * k * w)) for w in warm] + [255])
            for tri in ((0, 1, 2), (0, 2, 3)):
                a, b, c = points[list(tri)]
                if np.linalg.norm(np.cross(b - a, c - a)) < 1e-6:
                    continue
                t.append([base + i for i in tri])
                mat.append(keys[key])
                if solid:
                    solid_t.append([len(solid_v) + i for i in range(3)])
                    solid_v += [a, b, c]
        part = dff.Part(v, t, mat, materials, uv, np.array(normal), np.array(shade_day, np.uint8), np.array(shade_night, np.uint8), 'records')
        collision = None
        surface = int(p.original.collision.mat[0]) if len(p.original.collision.mat) else 0
        if solid_t or self.boxes:
            collision = col.Collision('new', 0)
            collision.boxes = [(*low, *high, surface, 0, 0, 0) for low, high in self.boxes]
        if solid_t:
            collision.add_faces(np.array(solid_v), np.array(solid_t), surface)
        return p.make([part], ORIGIN, collision, rows=F_ROWS)


# ---------------------------------------------------------------------------------------------------------------- the room
OXBLOOD, BOARDS, DARK, WOOD = (150, 62, 48), (178, 150, 128), (105, 80, 62), (190, 160, 130)
shell = Mesh()


def pieces(a, b, step=1.0):
    n = max(1, int(np.ceil((b - a) / step - 1e-6)))
    return list(np.linspace(a, b, n + 1))


def panel(a, b, z0, z1, at, kind):
    """A piece of wall between the heights z0 and z1. at(s) is the point of the wall at s metres along it, and the front of the
    wall is to the right of the walking direction of s. kind: 'boards' (standing planks) or 'paint' (red paint over planks
    up to 0.9 m)."""
    zs = sorted({z0, z1} | {z for z in (0.3, 0.9, 1.8, 2.6) if z0 < z < z1})
    shade = lambda z: float(np.interp(z, (0, 0.3, 2.6, CEILING), (0.72, 0.96, 1.0, 0.8)))
    s = pieces(a, b)
    for a0, a1 in zip(s, s[1:]):
        for low, high in zip(zs, zs[1:]):
            points = [at(a0) + (0, 0, low), at(a1) + (0, 0, low), at(a1) + (0, 0, high), at(a0) + (0, 0, high)]
            light = [shade(low), shade(low), shade(high), shade(high)]
            boards = kind == 'boards' or high <= 0.9
            scale = 1 / 1.2 if boards else 1 / 2
            uv = [(a0 * scale, -low * scale), (a1 * scale, -low * scale), (a1 * scale, -high * scale), (a0 * scale, -high * scale)]
            shell.quad(points, uv, 'br_boards' if boards else 'br_plaster', colour=BOARDS if boards else OXBLOOD, light=light, solid=True)


panel(FRONT, BACK, 0, CEILING, lambda s: np.array((LEFT, s, 0)), 'paint')
panel(LEFT, RIGHT, 0, CEILING, lambda s: np.array((s, BACK, 0)), 'boards')
panel(-BACK, -FRONT, 0, CEILING, lambda s: np.array((RIGHT, -s, 0)), 'paint')
# The inner side of the front wall, around the doorway and the windows.
INNER = (((DOOR_HOLE[0], 0.0), (DOOR_HOLE[1], DOOR_HOLE[2])),) + WINDOWS
xs = sorted({LEFT, RIGHT} | {h[i][0] for h in INNER for i in (0, 1)})
zs = sorted({0, CEILING} | {h[i][1] for h in INNER for i in (0, 1)})
for x0, x1 in zip(xs, xs[1:]):
    for z0, z1 in zip(zs, zs[1:]):
        middle = ((x0 + x1) / 2, (z0 + z1) / 2)
        if not any(h[0][0] < middle[0] < h[1][0] and h[0][1] < middle[1] < h[1][1] for h in INNER):
            panel(-x1, -x0, z0, z1, lambda s: np.array((-s, FRONT, 0)), 'paint')
# Floor and ceiling in squares, darker along the walls.
for x0, x1 in zip(pieces(LEFT, RIGHT), pieces(LEFT, RIGHT)[1:]):
    for y0, y1 in zip(pieces(FRONT, BACK), pieces(FRONT, BACK)[1:]):
        near = lambda x, y: 0.78 if x in (LEFT, RIGHT) or y in (FRONT, BACK) else 1.0
        corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        shell.quad([(x, y, 0) for x, y in corners], [(x / 1.6, y / 1.6) for x, y in corners], 'br_floor',
                   colour=(205, 180, 160), light=[near(x, y) for x, y in corners], solid=True)
        shell.quad([(x, y, CEILING) for x, y in corners[::-1]], [(x / 1.4, y / 1.4) for x, y in corners[::-1]], 'br_boards',
                   colour=DARK, light=[near(x, y) for x, y in corners[::-1]], solid=True)
# Two beams under the ceiling.
for y in (1.6, 4.7):
    shell.box(((LEFT + RIGHT) / 2, y, CEILING - 0.07), (RIGHT - LEFT, 0.16, 0.14), 'cj_wood1', light=0.55)
# The insides of the openings, from the outer face of the wall (y = 0) to the inner wall.
for (x0, z0), (x1, z1) in INNER:
    shell.wall((x0, 0, z0), (0, FRONT, 0), (0, 0, z1 - z0), 'comptwall10', light=0.8, solid=True)
    shell.wall((x1, FRONT, z0), (0, -FRONT, 0), (0, 0, z1 - z0), 'comptwall10', light=0.8, solid=True)
    shell.wall((x0, FRONT, z1), (x1 - x0, 0, 0), (0, -FRONT, 0), 'comptwall10', light=0.75, solid=True)
    shell.wall((x0, 0, z0), (x1 - x0, 0, 0), (0, FRONT, 0), 'cj_wood1', light=0.9, solid=True)
# A stone step under the door, down to the pavement, and the aluminium frame that fills the painted doorway around the door.
shell.box(((DOORWAY[0][0] + DOORWAY[1][0]) / 2, 0.115, -0.1), (DOORWAY[1][0] - DOORWAY[0][0], 0.27, 0.2), 'comptwall10', light=0.7,
          solid=True, bottom=False)
for x in (DOORWAY[0][0], DOORWAY[1][0]):
    shell.wall((x, 0 if x == DOORWAY[0][0] else FRONT, -0.2), (0, FRONT if x == DOORWAY[0][0] else -FRONT, 0), (0, 0, 0.2),
               'comptwall10', light=0.7, solid=True)
ALU = (185, 190, 190)
for x0, x1 in ((DOORWAY[0][0], DOOR_HOLE[0]), (DOOR_HOLE[1], DOORWAY[1][0])):
    shell.box(((x0 + x1) / 2, 0.06, DOORWAY[1][1] / 2), (x1 - x0, 0.07, DOORWAY[1][1]), 'metalic_64', colour=ALU, bottom=False, solid=True)
shell.box(((DOOR_HOLE[0] + DOOR_HOLE[1]) / 2, 0.06, (DOOR_HOLE[2] + DOORWAY[1][1]) / 2), (DOOR_HOLE[1] - DOOR_HOLE[0], 0.07, DOORWAY[1][1] - DOOR_HOLE[2]),
          'metalic_64', colour=ALU, solid=True)
# The frame stands 2.5 cm back in the wall, where its face does not flicker with the face of the building. These close the step.
(left, _), (right, top) = DOORWAY
shell.wall((left, -0.004, 0), (0, 0.029, 0), (0, 0, top), 'metalic_64', colour=ALU, solid=True)
shell.wall((right, 0.025, 0), (0, -0.029, 0), (0, 0, top), 'metalic_64', colour=ALU, solid=True)
shell.wall((left, 0.025, top), (right - left, 0, 0), (0, -0.029, 0), 'metalic_64', colour=ALU, solid=True)
# Casings around the openings.
for (x0, z0), (x1, z1) in INNER:
    for x in (x0 - 0.035, x1 + 0.035):
        shell.box((x, FRONT + 0.012, (z0 + z1) / 2), (0.07, 0.024, z1 - z0), 'cj_wood1', light=0.7)
    shell.box(((x0 + x1) / 2, FRONT + 0.012, z1 + 0.035), (x1 - x0 + 0.14, 0.024, 0.07), 'cj_wood1', light=0.7)
    if z0 > 0:
        shell.box(((x0 + x1) / 2, FRONT + 0.05, z0 - 0.02), (x1 - x0 + 0.14, 0.10, 0.04), 'cj_wood1', light=0.9)
shell.make()

# The windows as they are painted: white wood, two sashes, small panes in the upper one.
glass, frames = Mesh(), Mesh()
WHITE = (228, 224, 212)
for (x0, z0), (x1, z1) in WINDOWS:
    w, h, cx = x1 - x0, z1 - z0, (x0 + x1) / 2
    glass.wall((x0, GLASS_Y, z0), (w, 0, 0), (0, 0, h), 'a51_glass', uv=(0.02, 0.02, 0.14, 0.14), colour=(200, 200, 200), solid=True)
    for x in (x0 + 0.04, x1 - 0.04):
        frames.box((x, GLASS_Y, (z0 + z1) / 2), (0.08, 0.06, h), 'white', colour=WHITE)
    for z, deep in ((z0 + 0.045, 0.09), (z1 - 0.04, 0.08), (z0 + h * 0.52, 0.06)):
        frames.box((cx, GLASS_Y, z), (w - 0.16, 0.05, deep), 'white', colour=WHITE)
    for i in (1, 2, 3):
        frames.box((x0 + 0.08 + (w - 0.16) * i / 4, GLASS_Y, z0 + h * 0.76), (0.022, 0.03, h * 0.44), 'white', colour=WHITE)
    frames.box((cx, GLASS_Y, z0 + h * 0.75), (w - 0.16, 0.03, 0.022), 'white', colour=WHITE)
glass.make().flags = 0x200004  # seen from both sides, and drawn last
frames.make()

# ---------------------------------------------------------------------------------------------------------------- things
solid_boxes = []  # (what, low, high) in F, to find people who stand in a thing


def solid_thing(mesh, what, low, high):
    mesh.stop(low, high)
    solid_boxes.append((what, np.array(low, float), np.array(high, float)))


FACING = {'x': (1, 0, 0), '-x': (-1, 0, 0), 'y': (0, 1, 0), '-y': (0, -1, 0)}


def hanging(mesh, texture, centre, width, height, facing, uv=(0, 0, 1, 1), frame=(58, 40, 28), light=1.05, out=0.03):
    """A picture or sign on a wall. centre is on the wall."""
    n = np.array(FACING[facing], float)
    right = np.cross((0, 0, 1.0), n)
    centre = np.array(centre, float) + n * out
    mesh.wall(centre - right * width / 2 - (0, 0, height / 2), right * width, (0, 0, height), texture, uv=uv, light=light)
    if frame:
        size = lambda along, deep, tall: tuple(abs(right) * along + abs(n) * deep + np.array((0, 0, tall)))
        for side in (-1, 1):
            mesh.box(centre + side * right * (width / 2 + 0.012) - n * 0.012, size(0.024, 0.024, height + 0.048), 'white', colour=frame)
            mesh.box(centre + (0, 0, side * (height / 2 + 0.012)) - n * 0.012, size(width, 0.024, 0.024), 'white', colour=frame)


def note_on(mesh, number, centre, facing, width=0.2, tilt=0.0):
    n = np.array(FACING[facing], float)
    right = np.cross((0, 0, 1.0), n)
    up = np.array((0, 0, 1.0))
    a = np.radians(tilt)
    right, up = right * np.cos(a) + up * np.sin(a), up * np.cos(a) - right * np.sin(a)
    c = np.array(centre, float) + n * 0.045
    u, v = (number % 4) / 4, (number // 4) / 2
    mesh.wall(c - right * width / 2 - up * width / 2, right * width, up * width, 'br_notes', uv=(u, v, u + 0.25, v + 0.5), light=1.15)


SIZE = 0.31  # a record sleeve


def record(mesh, k, base, right, back, lean):
    """A sleeve that stands on its lower edge. base: the middle of that edge. right: along the edge, as seen from the front.
    back: away from the person. lean: the angle in degrees by which its top tips away."""
    a = np.radians(lean)
    up = np.array((0, 0, 1.0)) * np.cos(a) + np.asarray(back, float) * np.sin(a)
    right = np.asarray(right, float)
    texture, uv = sleeve_uv(k)
    corner = np.asarray(base, float) - right * SIZE / 2
    mesh.wall(corner, right * SIZE, up * SIZE, texture, uv=uv, light=1.1)
    behind = np.asarray(back, float) * 0.004
    mesh.wall(corner + right * SIZE + behind, -right * SIZE, up * SIZE, 'br_back', uv=(0, 0, 1, 1), light=0.95)


rng = np.random.default_rng(12720)


def compartment(mesh, front, away, right, floor, first, deep=0.34):
    """The records of one compartment. front: the middle of its front wall, inside, at the height 0. The person stands before
    it and looks along `away`. Some records are flipped towards them, so that one sleeve shows fully."""
    front, away = np.array(front, float), np.array(away, float)
    count = 11
    split = int(rng.integers(1, 5))
    for i in range(count):
        if i < split:
            at, lean = 0.035 + 0.014 * i, -13 + 1.2 * i
        else:
            at, lean = deep - 0.022 * (count - i) - 0.03, 11 + 0.5 * (i - split)
        record(mesh, first + i * 7, front + away * at + (0, 0, floor + 0.002 * (i % 3)), right, away, lean)


def record_table(mesh, x, y0, count, faces, first, card_first):
    """A table of bins along y. faces: ('x', '-x') sides that people use, x is its middle."""
    wide, deep = 0.355, 0.38
    length = count * wide
    double = len(faces) == 2
    half = deep if double else deep / 2
    y1 = y0 + length
    solid_thing(mesh, 'record bin', (x - half - 0.02, y0 - 0.02, 0), (x + half + 0.02, y1 + 0.02, 1.0))
    mesh.box((x, (y0 + y1) / 2, 0.62), (2 * half + 0.03, length + 0.03, 0.03), 'br_crate', colour=WOOD)
    for dx in (-half, half):
        mesh.box((x + dx, (y0 + y1) / 2, 0.73), (0.022, length, 0.20), 'br_crate', colour=WOOD, scale=1.3)
    if double:
        mesh.box((x, (y0 + y1) / 2, 0.73), (0.02, length, 0.20), 'br_crate', colour=WOOD)
    for i in range(count + 1):
        mesh.box((x, y0 + i * wide, 0.725), (2 * half - 0.022, 0.016, 0.19), 'br_crate', colour=WOOD)
    for dx in (-half + 0.04, half - 0.04):
        for y in (y0 + 0.05, (y0 + y1) / 2, y1 - 0.05):
            mesh.box((x + dx, y, 0.305), (0.06, 0.06, 0.61), 'cj_wood1', light=0.6, bottom=False)
    # A low shelf with crates of singles under the table.
    mesh.box((x, (y0 + y1) / 2, 0.14), (2 * half - 0.06, length - 0.08, 0.03), 'br_crate', colour=WOOD, light=0.8)
    for i in range(int(length / 0.55)):
        y = y0 + 0.3 + i * 0.55
        mesh.box((x, y, 0.27), (2 * half - 0.14, 0.42, 0.23), 'br_crate', colour=((150, 118, 92), (120, 96, 80), (168, 130, 96))[i % 3], light=0.8)
        for j in range(9):
            mesh.box((x, y - 0.16 + 0.04 * j, 0.40), (2 * half - 0.2, 0.014, 0.06), 'white',
                     colour=((140, 50, 40), (50, 70, 100), (200, 170, 90), (60, 90, 60), (210, 200, 180))[(i + j) % 5])
    for side, face in enumerate(faces):
        out = 1 if face == 'x' else -1
        away = (-out, 0, 0)
        right = np.cross((0, 0, 1.0), (out, 0, 0))
        for i in range(count):
            yc = y0 + (i + 0.5) * wide
            compartment(mesh, (x + out * (half - 0.012), yc, 0), away, right, 0.645, first + side * 13 + i * 3)
            if i % 2 == 0:  # a card with the kind of music, standing behind the records
                k = (card_first + side * 3 + i // 2) % len(GENRES)
                u, v = (k % 2) / 2, (k // 2) / 4
                at = np.array((x + out * 0.05 if double else x + out * (half - deep + 0.04), yc, 0.90))
                mesh.wall(at - right * 0.13 + (0, 0, 0), right * 0.26, (0, 0, 0.13), 'br_cards', uv=(u, v, u + 0.5, v + 0.25), light=1.15)
                mesh.wall(at + right * 0.13 - np.array((out, 0, 0)) * 0.004, -right * 0.26, (0, 0, 0.13), 'white', uv=(0, 0, 1, 1), colour=(214, 204, 178))


bins_a, bins_b, fixtures, walls, counter, lamps, glass2 = (Mesh() for _ in range(7))
ISLAND_Y, ISLAND_N = 1.9, 8
record_table(bins_a, 2.85, ISLAND_Y, ISLAND_N, ('x', '-x'), 0, 0)
record_table(bins_b, 5.05, ISLAND_Y, ISLAND_N, ('x', '-x'), 11, 4)
record_table(bins_b, RIGHT - 0.24, 1.3, 12, ('-x',), 5, 2)

# The wall of sleeves above the bins at the right: three rows on thin ledges, with Billy's notes.
for row, z in enumerate((1.30, 1.72, 2.14)):
    walls.box((RIGHT - 0.022, 3.43, z - 0.012), (0.044, 4.30, 0.024), 'cj_wood1', light=0.9)
    for i in range(11):
        y = 1.48 + i * 0.39
        record(walls, row * 11 + i + 3 * row, (RIGHT - 0.038, y, z), (0, -1, 0), (1, 0, 0), 4)
hanging(walls, 'br_picks', (RIGHT, 3.43, 2.74), 2.2, 0.28, '-x')
for k, y, z, tilt in ((0, 2.07, 1.63, 6), (2, 3.63, 2.05, -5), (3, 4.8, 1.62, 4)):
    note_on(walls, k, (RIGHT - 0.03, y, z), '-x', 0.19, tilt)
# Posters on the right wall, past the sleeves.
hanging(walls, 'br_gig3', (RIGHT, 6.55, 1.75), 0.8, 1.2, '-x')
hanging(walls, 'br_base5', (RIGHT, 7.65, 1.9), 0.75, 0.75, '-x')

# ---------------------------------------------------------------------------------------------------------------- left wall: listening
# A narrow shelf with two hi-fi sets, headphones on hooks, and two stools.
SHELF_Y = (2.2, 4.6)
solid_thing(fixtures, 'listening shelf', (LEFT, SHELF_Y[0], 0), (LEFT + 0.46, SHELF_Y[1], 1.02))
fixtures.box((LEFT + 0.23, sum(SHELF_Y) / 2, 1.0), (0.46, SHELF_Y[1] - SHELF_Y[0], 0.045), 'cj_wood1', light=1.0)
for y in (SHELF_Y[0] + 0.04, sum(SHELF_Y) / 2, SHELF_Y[1] - 0.04):
    fixtures.box((LEFT + 0.21, y, 0.49), (0.40, 0.05, 0.98), 'br_crate', colour=WOOD, bottom=False)
fixtures.box((LEFT + 0.2, sum(SHELF_Y) / 2, 0.45), (0.38, SHELF_Y[1] - SHELF_Y[0] - 0.1, 0.03), 'br_crate', colour=WOOD)
for i in range(40):  # spare records on the lower shelf
    y = SHELF_Y[0] + 0.12 + i * 0.026 + (0.9 if i >= 20 else 0)
    fixtures.box((LEFT + 0.2, y, 0.62), (0.31, 0.012, 0.31), 'white', colour=((150, 50, 40), (50, 70, 100), (200, 170, 90), (50, 90, 70), (200, 190, 170), (40, 36, 36))[(i * 5) % 6])
for y in (2.75, 4.05):
    # an amplifier with its knobs to the room
    fixtures.box((LEFT + 0.2, y, 1.10), (0.32, 0.44, 0.15), 'white', colour=(40, 38, 40))
    fixtures.wall((LEFT + 0.362, y - 0.22, 1.03), (0, 0.44, 0), (0, 0, 0.14), 'cj_hi_fi', uv=(0, 0.45, 1, 0.75), light=1.2)
    # and a record player on it
    fixtures.box((LEFT + 0.2, y, 1.20), (0.34, 0.40, 0.05), 'cj_wood1', light=0.85)
    fixtures.cylinder((LEFT + 0.19, y - 0.03, 1.225), (LEFT + 0.19, y - 0.03, 1.236), 0.152, 'white', 20, colour=(34, 30, 30))
    fixtures.cylinder((LEFT + 0.19, y - 0.03, 1.236), (LEFT + 0.19, y - 0.03, 1.238), 0.052, 'white', 14, colour=(160, 60, 50) if y < 3 else (70, 80, 140))
    fixtures.cylinder((LEFT + 0.07, y + 0.15, 1.225), (LEFT + 0.07, y + 0.15, 1.268), 0.022, 'metalic_64', 8)
    fixtures.cylinder((LEFT + 0.07, y + 0.15, 1.265), (LEFT + 0.2, y + 0.07, 1.248), 0.006, 'metalic_64', 6)


def headphones(mesh, x, y, z):
    """Headphones that hang on a hook on the left wall."""
    mesh.box((x + 0.03, y, z + 0.005), (0.08, 0.02, 0.02), 'metalic_64')
    arc = [np.array((x + 0.07, y + 0.095 * np.cos(a), z - 0.095 + 0.095 * np.sin(a))) for a in np.linspace(0, np.pi, 9)]
    for a, b in zip(arc, arc[1:]):
        mesh.cylinder(a, b, 0.014, 'white', 6, caps=False, colour=(34, 30, 30))
    for side in (-1, 1):
        c = np.array((x + 0.07, y + side * 0.095, z - 0.13))
        mesh.cylinder(c - (0, side * 0.025, 0), c + (0, side * 0.028, 0), 0.05, 'white', 12, colour=(38, 34, 34))
        mesh.cylinder(c + (0, side * 0.028, 0), c + (0, side * 0.034, 0), 0.032, 'metalic_64', 12, colour=(150, 150, 150))
    mesh.cylinder((x + 0.07, y + 0.095, z - 0.17), (x + 0.02, y + 0.12, z - 0.42), 0.005, 'white', 4, caps=False, colour=(30, 28, 28))


for y in (2.45, 3.75):
    headphones(walls, LEFT, y, 1.52)


def stool(mesh, what, x, y):
    for dx, dy in ((-0.11, -0.11), (0.11, -0.11), (-0.11, 0.11), (0.11, 0.11)):
        mesh.cylinder((x + dx * 1.35, y + dy * 1.35, 0.0), (x + dx * 0.75, y + dy * 0.75, 0.62), 0.017, 'cj_wood1', 5)
    mesh.cylinder((x, y, 0.62), (x, y, 0.68), 0.17, 'white', 12, colour=(150, 46, 34))
    mesh.cylinder((x, y, 0.22), (x, y, 0.235), 0.15, 'metalic_64', 8, caps=False)
    solid_thing(mesh, what, (x - 0.17, y - 0.17, 0), (x + 0.17, y + 0.17, 0.68))


stool(fixtures, 'stool', 0.85, 2.45)
stool(fixtures, 'stool', 0.85, 4.45)
hanging(walls, 'br_listen', (LEFT, 3.1, 1.62), 0.72, 0.36, 'x')
# The stations in a row above the listening corner.
for i, name in enumerate(('krose', 'kdst', 'mastersounds', 'radiox', 'csr', 'bounce')):
    texture, uv = station_uv(name)
    hanging(walls, texture, (LEFT, 2.0 + 0.6 * i, 2.28), 0.5, 0.5, 'x', uv=uv, frame=None)
# Gig posters further back, and by the door.
hanging(walls, 'br_gig1', (LEFT, 5.55, 1.72), 0.8, 1.2, 'x', frame=None)
hanging(walls, 'br_gig2', (LEFT, 6.65, 1.82), 0.72, 1.08, 'x', frame=None, out=0.035)
hanging(walls, 'br_prices', (LEFT, 1.25, 1.62), 0.6, 0.6, 'x')
for i, name in enumerate(('kjah', 'sfur')):
    texture, uv = station_uv(name)
    hanging(walls, texture, (2.45 + 0.62 * i, FRONT, 1.95), 0.52, 0.52, 'y', uv=uv, frame=None)
hanging(walls, 'br_gig4', (2.76, FRONT, 1.15), 0.56, 0.84, 'y', frame=None)

# ---------------------------------------------------------------------------------------------------------------- the back wall
# Left of the counter wall: shelves of tapes. Each shelf is a row of spines, with some boxes pulled out.
def tape_shelf(mesh, x0, x1, z, seed):
    mesh.box(((x0 + x1) / 2, BACK - 0.09, z - 0.015), (x1 - x0, 0.18, 0.03), 'cj_wood1', light=0.85)
    mesh.wall((x0 + 0.03, BACK - 0.11, z), (x1 - x0 - 0.06, 0, 0), (0, 0, 0.11), 'br_spines', uv=(seed * 0.31, 0, seed * 0.31 + (x1 - x0) / 0.62, 1), light=1.15)
    mesh.wall((x0 + 0.03, BACK - 0.11, z + 0.11), (x1 - x0 - 0.06, 0, 0), (0, 0.08, 0), 'white', colour=(46, 40, 38))
    for x in (x0 + 0.03, x1 - 0.03):
        mesh.box((x, BACK - 0.08, z + 0.055), (0.012, 0.1, 0.11), 'white', colour=(46, 40, 38))


for i, z in enumerate((1.16, 1.42, 1.68)):
    tape_shelf(walls, 0.3, 1.75, z, i + 1)
    tape_shelf(walls, 5.35, 7.6, z, i + 4)
# CDs stand above the tapes on the right, their fronts showing.
walls.box((6.47, BACK - 0.045, 1.95), (2.25, 0.09, 0.025), 'cj_wood1', light=0.85)
for i in range(13):
    texture, uv = sleeve_uv(i * 5 + 2)
    x = 5.45 + i * 0.165
    walls.box((x + 0.0, BACK - 0.05, 2.035), (0.14, 0.018, 0.142), 'white', colour=(190, 196, 200))
    walls.wall((x - 0.062, BACK - 0.061, 1.972), (0.126, 0, 0), (0, 0, 0.126), texture, uv=uv, light=1.15)
hanging(walls, 'br_cdsign', (6.47, BACK, 2.45), 1.1, 0.55, '-y')
note_on(walls, 4, (7.38, BACK, 2.46), '-y', 0.27, -7)
hanging(walls, 'br_board', (2.55, BACK, 2.62), 2.4, 0.6, '-y')
hanging(walls, 'br_gold', (4.55, BACK, 1.74), 0.46, 0.46, '-y', frame=None)


def guitar(mesh, x, z):
    """An acoustic guitar that hangs on the back wall by its head. z: its lower end."""
    y = BACK - 0.11
    outline = [(0.0, 0.02), (0.012, 0.10), (0.04, 0.15), (0.09, 0.185), (0.14, 0.19), (0.19, 0.17), (0.24, 0.135), (0.28, 0.122),
               (0.32, 0.13), (0.37, 0.142), (0.42, 0.135), (0.46, 0.10), (0.48, 0.03)]
    for (h0, w0), (h1, w1) in zip(outline, outline[1:]):
        face = [(x - w0, y - 0.05, z + h0), (x + w0, y - 0.05, z + h0), (x + w1, y - 0.05, z + h1), (x - w1, y - 0.05, z + h1)]
        mesh.quad(face, [(0.5 - w0, h0), (0.5 + w0, h0), (0.5 + w1, h1), (0.5 - w1, h1)], 'cj_lightwood', colour=(255, 214, 160), light=1.15)
        mesh.quad([(x + w0, y - 0.05, z + h0), (x + w0, y + 0.05, z + h0), (x + w1, y + 0.05, z + h1), (x + w1, y - 0.05, z + h1)],
                  [(0, 0), (1, 0), (1, 1), (0, 1)], 'cj_wood1', light=0.85)
        mesh.quad([(x - w0, y + 0.05, z + h0), (x - w0, y - 0.05, z + h0), (x - w1, y - 0.05, z + h1), (x - w1, y + 0.05, z + h1)],
                  [(0, 0), (1, 0), (1, 1), (0, 1)], 'cj_wood1', light=0.85)
    mesh.quad([(x - 0.02, y + 0.05, z), (x + 0.02, y + 0.05, z), (x + 0.02, y - 0.05, z), (x - 0.02, y - 0.05, z)], [(0, 0), (1, 0), (1, 1), (0, 1)], 'cj_wood1')
    f = y - 0.051
    mesh.cylinder((x, f, z + 0.30), (x, f - 0.002, z + 0.30), 0.058, 'white', 16, colour=(120, 66, 30))
    mesh.cylinder((x, f - 0.001, z + 0.30), (x, f - 0.004, z + 0.30), 0.046, 'white', 16, colour=(22, 14, 10))
    mesh.box((x, f - 0.006, z + 0.13), (0.13, 0.012, 0.028), 'white', colour=(46, 28, 18))
    mesh.box((x, y - 0.045, z + 0.66), (0.052, 0.035, 0.42), 'cj_wood1', light=0.8)
    for i in range(9):
        mesh.box((x, y - 0.0635, z + 0.50 + 0.036 * i + 0.001 * i * i), (0.052, 0.003, 0.004), 'metalic_64', light=1.3)
    mesh.box((x, y - 0.045, z + 0.945), (0.085, 0.025, 0.15), 'cj_wood1', light=0.6)
    for i in range(3):
        for side in (-1, 1):
            mesh.cylinder((x + side * 0.042, y - 0.045, z + 0.90 + 0.04 * i), (x + side * 0.068, y - 0.045, z + 0.90 + 0.04 * i), 0.009, 'metalic_64', 6)
    for i in range(6):
        dx = -0.02 + 0.008 * i
        mesh.wall((x + dx - 0.0009, y - 0.069, z + 0.13), (0.0018, 0, 0), (0, 0, 0.74), 'white', colour=(214, 210, 196), light=1.3)
    mesh.box((x, BACK - 0.05, z + 1.03), (0.05, 0.1, 0.03), 'cj_black_metal')


guitar(walls, 3.75, 1.2)


def speaker(mesh, x, facing_yaw):
    """A wooden loudspeaker on a bracket high on the back wall, turned a little into the shop."""
    centre = np.array((x, BACK - 0.21, 2.34))
    r = turn(facing_yaw)
    mesh.box(centre, (0.36, 0.26, 0.6), 'cj_wood1', facing_yaw, light=0.75)
    face = centre + np.array((0, -0.132, 0)) @ r
    right = np.array((0.33, 0, 0)) @ r
    mesh.wall(face - right / 2 - (0, 0, 0.28), right, (0, 0, 0.56), 'br_speaker', uv=(0, 0, 1, 1), light=1.2)
    mesh.box((x, BACK - 0.08, 2.0), (0.04, 0.16, 0.03), 'cj_black_metal')


SPEAKERS = (0.55, 4.55)
speaker(walls, SPEAKERS[0], 20)
speaker(walls, SPEAKERS[1] + 0.02, -20)

# ---------------------------------------------------------------------------------------------------------------- the counter
CX0, CX1, CY0, CY1, TOP = 1.3, 4.5, 6.45, 7.05, 1.07
solid_thing(counter, 'counter', (CX0 - 0.04, CY0 - 0.04, 0), (CX1 + 0.04, CY1 + 0.04, TOP))
counter.box(((CX0 + CX1) / 2, (CY0 + CY1) / 2, TOP - 0.025), (CX1 - CX0 + 0.08, CY1 - CY0 + 0.08, 0.05), 'cj_wood1', light=1.1)
counter.box(((CX0 + CX1) / 2, CY0 + 0.03, 0.5), (CX1 - CX0, 0.05, 1.0), 'br_plaster', colour=(70, 112, 88), scale=0.8, bottom=False)
for z in (0.06, 0.93):
    counter.box(((CX0 + CX1) / 2, CY0 - 0.006, z), (CX1 - CX0, 0.022, 0.08), 'cj_wood1', light=1.0)
for x in (CX0 + 0.025, CX1 - 0.025):
    counter.box((x, (CY0 + CY1) / 2 + 0.01, 0.5), (0.05, CY1 - CY0 - 0.02, 1.0), 'br_boards', colour=(190, 160, 138), bottom=False)
counter.box(((CX0 + CX1) / 2, (CY0 + CY1) / 2 + 0.05, 0.55), (CX1 - CX0 - 0.1, CY1 - CY0 - 0.12, 0.03), 'cj_wood1', light=0.55)
# Stickers of the stations and a gig paper on its front.
for i, (name, x, z) in enumerate((('krose', 1.7, 0.62), ('radiox', 2.08, 0.40), ('kdst', 3.55, 0.55), ('mastersounds', 3.95, 0.72), ('csr', 4.22, 0.33))):
    texture, uv = station_uv(name)
    a = np.radians((8, -12, 5, -6, 11)[i])
    right, up = np.array((np.cos(a), 0, np.sin(a))) * 0.24, np.array((-np.sin(a), 0, np.cos(a))) * 0.24
    counter.wall(np.array((x, CY0 - 0.001 - 0.0008 * i, z)) - right / 2 - up / 2, right, up, texture, uv=uv, light=1.1)
counter.wall((2.55, CY0 - 0.004, 0.45), (0.45, 0, 0), (0, 0, 0.45), 'br_base5', uv=(0, 0, 1, 1), light=1.05)

# The record player: a wooden base, the platter with a record, the arm, and the open lid behind it, towards the customer.
PX, PY = 2.55, 6.76
counter.box((PX, PY, TOP + 0.05), (0.50, 0.40, 0.10), 'cj_wood1', light=0.8)
counter.box((PX, PY, TOP + 0.103), (0.46, 0.36, 0.006), 'metalic_64', colour=(150, 150, 150))
DISC = (PX - 0.05, PY, TOP + 0.122)
counter.cylinder((DISC[0], DISC[1], TOP + 0.106), (DISC[0], DISC[1], TOP + 0.12), 0.158, 'white', 24, colour=(30, 28, 28))
ring = [(np.cos(a), np.sin(a)) for a in np.linspace(0, 2 * np.pi, 25)]
for (c0, s0), (c1, s1) in zip(ring, ring[1:]):
    r = 0.152
    counter.quad([(DISC[0], DISC[1], DISC[2]), (DISC[0] + r * c0, DISC[1] + r * s0, DISC[2]), (DISC[0] + r * c1, DISC[1] + r * s1, DISC[2]), (DISC[0], DISC[1], DISC[2])],
                 [(0.5, 0.5), (0.5 + 0.48 * c0, 0.5 - 0.48 * s0), (0.5 + 0.48 * c1, 0.5 - 0.48 * s1), (0.5, 0.5)], 'br_record', light=1.3)
counter.cylinder((DISC[0], DISC[1], TOP + 0.122), (DISC[0], DISC[1], TOP + 0.145), 0.006, 'metalic_64', 6)
counter.cylinder((PX + 0.17, PY - 0.13, TOP + 0.1), (PX + 0.17, PY - 0.13, TOP + 0.165), 0.025, 'metalic_64', 10)
counter.cylinder((PX + 0.17, PY - 0.13, TOP + 0.16), (PX + 0.11, PY + 0.04, TOP + 0.14), 0.006, 'metalic_64', 6)
counter.box((PX + 0.105, PY + 0.053, TOP + 0.134), (0.03, 0.04, 0.018), 'white', 20, colour=(30, 28, 28))
for i in range(2):
    counter.cylinder((PX + 0.19, PY + 0.07 + 0.07 * i, TOP + 0.106), (PX + 0.19, PY + 0.07 + 0.07 * i, TOP + 0.13), 0.018, 'white', 8, colour=(40, 36, 36))
# The sleeve of what is playing leans against the base, towards the customer.
record(counter, 0, (PX - 0.55, PY - 0.14, TOP), (1, 0, 0), (0, 1, 0), 14)
# A box of singles, a till with its keys to Billy, a bell, and a note.
counter.box((3.35, 6.66, TOP + 0.06), (0.36, 0.22, 0.12), 'br_crate', colour=WOOD)
for i in range(16):
    counter.box((3.19 + 0.0213 * i, 6.66, TOP + 0.135 + 0.008 * ((i * 5) % 3)), (0.007, 0.18, 0.14), 'white',
                colour=((200, 60, 50), (60, 90, 130), (225, 190, 90), (230, 225, 210), (70, 110, 80))[(i * 3) % 5])
TILL = (168, 150, 118)
counter.box((4.05, 6.74, TOP + 0.08), (0.40, 0.34, 0.16), 'white', colour=TILL)
counter.box((4.05, 6.65, TOP + 0.21), (0.32, 0.12, 0.10), 'white', colour=TILL)
counter.box((4.05, 6.586, TOP + 0.215), (0.14, 0.006, 0.055), 'white', colour=(40, 80, 55))  # the price for the customer
counter.box((4.05, 6.566, TOP + 0.075), (0.34, 0.012, 0.09), 'white', colour=(128, 112, 86))
counter.box((4.05, 6.557, TOP + 0.075), (0.09, 0.008, 0.02), 'metalic_64')
counter.box((4.05, 6.916, TOP + 0.06), (0.36, 0.012, 0.07), 'white', colour=(128, 112, 86))
counter.box((4.05, 6.928, TOP + 0.06), (0.09, 0.012, 0.02), 'metalic_64')
for x in (3.845, 4.255):
    counter.box((x, 6.74, TOP + 0.09), (0.012, 0.3, 0.1), 'metalic_64', light=0.9)
for i in range(4):
    for j in range(3):
        counter.box((3.93 + i * 0.075, 6.74 + j * 0.055, TOP + 0.168), (0.05, 0.035, 0.016), 'white', colour=(50, 40, 36) if i == 3 else (232, 226, 208))
counter.cylinder((1.55, 6.62, TOP), (1.55, 6.62, TOP + 0.045), 0.055, 'metalic_64', 10, end_radius=0.015)
sets.telephone(p, local((1.55, 6.86, TOP)), float(np.degrees(np.arctan2(F[1][1], F[1][0]))), colour=(34, 30, 30))  # its keys towards Billy
counter.box((3.0, 6.55, TOP + 0.09), (0.19, 0.012, 0.18), 'cj_wood1', light=0.7)
note_on(counter, 5, (3.0, 6.585, TOP + 0.092), '-y', 0.17)
# A stool for Billy.
stool(counter, "Billy's stool", 3.7, 7.6)

# The glass case of compact discs, right of the counter, with its front to the shop.
DX0, DX1, DY0, DY1 = 5.45, 7.35, 7.55, 8.05
solid_thing(counter, 'CD case', (DX0, DY0, 0), (DX1, DY1, 1.0))
counter.box(((DX0 + DX1) / 2, (DY0 + DY1) / 2, 0.36), (DX1 - DX0, DY1 - DY0, 0.72), 'br_boards', colour=(200, 170, 145), scale=0.8, bottom=False)
counter.box(((DX0 + DX1) / 2, (DY0 + DY1) / 2, 0.728), (DX1 - DX0 - 0.06, DY1 - DY0 - 0.06, 0.012), 'white', colour=(96, 30, 36))
for i in range(11):
    for j in range(2):
        texture, uv = sleeve_uv(i * 3 + j * 11 + 1)
        x, y = DX0 + 0.14 + i * 0.163, DY0 + 0.12 + j * 0.22
        counter.wall((x - 0.062, y - 0.062, 0.737), (0.125, 0, 0), (0, 0.125, 0), texture, uv=uv, light=1.15)
for x in (DX0 + 0.012, DX1 - 0.012):
    for y in (DY0 + 0.012, DY1 - 0.012):
        counter.box((x, y, 0.85), (0.022, 0.022, 0.26), 'metalic_64')
for y in (DY0 + 0.012, DY1 - 0.012):
    counter.box(((DX0 + DX1) / 2, y, 0.975), (DX1 - DX0, 0.022, 0.022), 'metalic_64')
for x in (DX0 + 0.012, DX1 - 0.012):
    counter.box((x, (DY0 + DY1) / 2, 0.975), (0.022, DY1 - DY0, 0.022), 'metalic_64')
UV_GLASS = (0.02, 0.02, 0.14, 0.14)
glass2.wall((DX0, DY0, 0.73), (DX1 - DX0, 0, 0), (0, 0, 0.245), 'a51_glass', uv=UV_GLASS, colour=(200, 200, 200))
glass2.wall((DX0, DY0, 0.985), (DX1 - DX0, 0, 0), (0, DY1 - DY0, 0), 'a51_glass', uv=UV_GLASS, colour=(200, 200, 200))

# ---------------------------------------------------------------------------------------------------------------- the front
# The bargain bin: two low crates of records under the windows. They end below the sills.
for n, x0 in enumerate((3.85, 5.75)):
    solid_thing(fixtures, 'bargain crate', (x0, FRONT + 0.12, 0), (x0 + 1.15, FRONT + 0.62, 0.9))
    for dx in (0.04, 1.11):
        for dy in (0.16, 0.58):
            fixtures.box((x0 + dx, FRONT + dy, 0.17), (0.05, 0.05, 0.34), 'cj_wood1', light=0.6, bottom=False)
    fixtures.box((x0 + 0.575, FRONT + 0.37, 0.35), (1.15, 0.48, 0.03), 'br_crate', colour=WOOD)
    for dy in (0.135, 0.605):
        fixtures.box((x0 + 0.575, FRONT + dy, 0.45), (1.15, 0.02, 0.17), 'br_crate', colour=WOOD, scale=1.3)
    for dx in (0.01, 0.385, 0.765, 1.14):
        fixtures.box((x0 + dx, FRONT + 0.37, 0.45), (0.018, 0.46, 0.17), 'br_crate', colour=WOOD)
    for i in range(3):
        compartment(fixtures, (x0 + 0.195 + 0.38 * i, FRONT + 0.59, 0), (0, -1, 0), (-1, 0, 0), 0.37, 9 * i + 17 * n, deep=0.44)
    fixtures.wall((x0 + 0.78, FRONT + 0.617, 0.385), (-0.4, 0, 0), (0, 0, 0.125), 'br_dollar', uv=(0, 0, 1, 1), light=1.15)
# A rug inside the door.
lamps.wall((0.9, 0.5, 0.008), (1.0, 0, 0), (0, 1.3, 0), 'br_rug', uv=(0, 0, 1, 1))
lamps.wall((3.45, 2.2, 0.008), (1.0, 0, 0), (0, 1.9, 0), 'br_rug', uv=(0, 0, 1, 1))  # the whole pattern, as on the other rug

# Hanging lamps with enamel shades.
for x, y in LAMPS:
    lamps.cylinder((x, y, LAMP_Z + 0.16), (x, y, CEILING - 0.02), 0.006, 'white', 4, caps=False, colour=(30, 26, 24))
    lamps.cylinder((x, y, LAMP_Z + 0.17), (x, y, LAMP_Z - 0.02), 0.045, 'white', 12, end_radius=0.2, caps=False, colour=(56, 96, 72))
    lamps.cylinder((x, y, LAMP_Z + 0.168), (x, y, LAMP_Z - 0.018), 0.04, 'white', 12, end_radius=0.195, caps=False, inside=False, colour=(56, 96, 72))
    ring = [(np.cos(a), np.sin(a)) for a in np.linspace(0, 2 * np.pi, 13)]
    for (c0, s0), (c1, s1) in zip(ring, ring[1:]):  # the bright inner side of the shade, seen from below
        lamps.quad([(x + 0.197 * c0, y + 0.197 * s0, LAMP_Z - 0.02), (x + 0.045 * c0, y + 0.045 * s0, LAMP_Z + 0.14),
                    (x + 0.045 * c1, y + 0.045 * s1, LAMP_Z + 0.14), (x + 0.197 * c1, y + 0.197 * s1, LAMP_Z - 0.02)],
                   [(0, 0), (0, 1), (1, 1), (1, 0)], 'white', colour=(255, 222, 160), light=1.5, glow=True)
    lamps.cylinder((x, y, LAMP_Z + 0.02), (x, y, LAMP_Z + 0.1), 0.04, 'white', 8, colour=(255, 240, 200), light=1.7, glow=True)

for mesh in (bins_a, bins_b, fixtures, walls, counter, lamps):
    mesh.make()
glass2.make().flags = 0x200004

# The door of the shop, hinged at the right as it is painted.
door = p.door('shop_narrow', local((DOOR_HOLE[1] + 0.03, 0.12, 0.0)))
door.rows = turn(180) @ F_ROWS

# ---------------------------------------------------------------------------------------------------------------- the building
building = p.building
cuts = [((x0, -0.3, z0 if z0 else -0.3), (x1, 0.3, z1)) for (x0, z0), (x1, z1) in HOLES]
parts = []
for q in building.parts:
    for low, high in cuts:
        front = lambda i, q=q: q.texture(i) == FRONT_TEXTURE
        q = cut.part(q, low, high, rows=F, origin=ORIGIN, only=front)
    parts.append(q)
# The collision: the doorway, a little wider so that the door can swing, the windows, and the room behind the front.
solid = building.collision
doorway = ((DOOR_HOLE[0] - 0.06, -0.3, 0.0), (DOOR_HOLE[1] + 0.06, 0.35, DOOR_HOLE[2] + 0.08))
for low, high in [doorway, ((LEFT, 0.03, -0.02), (RIGHT, BACK, CEILING))] + cuts[1:]:
    solid = cut.collision(solid, low, high, rows=F, origin=ORIGIN)
p.change_building(parts, solid)

# ---------------------------------------------------------------------------------------------------------------- the people
CROWD = [  # model, where in F, the direction they look, animation, what they do
    (72, (2.55, 7.45), (0, -1), 'BAR, BARman_idle', 'Billy, behind the counter'),
    (151, (3.83, 3.1), (-1, 0), 'COP_AMBIENT, Copbrowse_loop', 'flips through the middle bins'),
    (234, (6.75, 4.1), (1, 0), 'INT_SHOP, shop_lookA', 'looks at the wall of sleeves'),
    (101, (0.95, 3.45), (-1, 0), 'ON_LOOKERS, lkaround_loop', 'at the listening corner'),
]


def heading(dx, dy):
    x, y = (world((dx, dy, 0)) - world((0, 0, 0)))[:2]
    return round(float(np.degrees(np.arctan2(-x, y)))) % 360


corners = np.array([world((x, y, z)) for x in (LEFT, RIGHT) for y in (0.0, BACK) for z in (-0.5, CEILING + 0.4)])
low, high = corners.min(0), corners.max(0)
box3 = lambda a, b: '%.2f,%.2f,%.1f, %.2f,%.2f,%.1f' % (a[0], a[1], low[2], b[0], b[1], high[2])
# The room is turned against the map, so the box also covers pieces of the pavement. Take out the strips in front of the shop.
outs = []
edges = np.linspace(low[0], high[0], 9)
a, b = world((-3.0, 0.0, 0)), world((11.0, 0.0, 0))
outward = world((0, -1, 0)) - world((0, 0, 0))
for x0, x1 in zip(edges, edges[1:]):
    ys = [a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for x in (x0, x1)]
    if outward[1] > 0 and max(ys) < high[1]:
        outs.append(box3((x0, max(max(ys), low[1])), (x1, high[1])))
    elif outward[1] < 0 and min(ys) > low[1]:
        outs.append(box3((x0, low[1]), (x1, min(min(ys), high[1]))))
p.ini = '''[Indoor.RecordsAngelPine]
Box=%s
%sName=CSCHP
Sky=4
Windows=1
''' % (box3(low, high), ''.join('Out%d=%s\n' % (i + 1, o) for i, o in enumerate(outs)))
p.ini += '\n[Crowd.RecordsAngelPine]\nCenter=%.2f,%.2f,%.2f\nRadius=60\n' % tuple(world((3.9, 4.0, 1.0))) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *world((*at, 1.0)), heading(*look), i + 1, anim)
    for i, (model, at, look, anim, _) in enumerate(CROWD))

# Customers from the street, between the bins: (x, y) in F. Point 1 is before the door.
WAY = ((1.4, -1.3), (1.4, 1.0), (1.6, 2.4), (1.75, 4.6), (2.9, 5.85), (5.3, 5.9), (3.9, 1.2), (6.2, 2.4), (6.2, 1.2))
way_point = lambda q: '%.2f,%.2f,%.2f' % tuple(world((*q, 1.0)))
p.ini += '\n[Shop.RecordsAngelPine]\nCenter=%s\nRadius=45\nPickRadius=30\nMax=2\nInterval=25,60\nOutside=1\nExit1=%s\nExit2=%s\n' % (
    way_point((3.9, 4.0)), way_point((-9.0, -1.3)), way_point((14.0, -1.3)))
p.ini += ''.join('Node%d=%s\n' % (i + 1, way_point(q)) for i, q in enumerate(WAY))
p.ini += 'Links=1-2,2-3,3-4,4-5,5-6,2-7,7-9,9-8\nSpot1=3, %d\nSpot2=8, %d\nPay=5, %d\n' % (heading(1, 0), heading(1, 0), heading(0, 1))

# The record player on the counter plays through the two loudspeakers. The headphones at the listening corner have their own stations.
MUSIC = {'record player': (PX, PY, TOP + 0.12), 'left speaker': (SPEAKERS[0], BACK - 0.34, 2.34), 'right speaker': (SPEAKERS[1], BACK - 0.34, 2.34)}
music.add(p, 'record player', local(MUSIC['record player']), 'Radio X', hours=(10, 18), volume=0.5, reach=14,
          speakers=[local(MUSIC['left speaker']), local(MUSIC['right speaker'])])
for y, station in ((2.75, 'K-Jah West'), (4.05, 'SF-UR')):
    music.add(p, 'headphones', local((LEFT + 0.36, y, 1.15)), station, hours=(10, 18), volume=0.6)

# ---------------------------------------------------------------------------------------------------------------- the checks
p.street = world((1.4, -1.8, 0.5))
p.goals = {name: world(f) for name, f in {'inside the door': (1.4, 1.0, 0.5), 'left aisle': (1.6, 3.4, 0.5), 'middle aisle': (3.9, 3.4, 0.5),
                                          'right aisle': (6.4, 3.4, 0.5), 'at the counter': (2.8, 5.8, 0.5), 'behind the counter': (2.6, 7.7, 0.5),
                                          'CD case': (6.4, 6.9, 0.5), 'bargain bin': (5.4, 1.3, 0.5)}.items()}
for (x0, z0), (x1, z1) in (((DOOR_HOLE[0], 0.0), (DOOR_HOLE[1], DOOR_HOLE[2])),) + WINDOWS:
    p.openings.append({'low': (x0, 0.0, z0), 'high': (x1, FRONT, z1), 'axis': 1, 'rows': F_ROWS, 'origin': world((0, 0, 0))})
EYES = [world(f) for f in ((1.4, 1.0, 1.7), (1.6, 3.4, 1.7), (3.9, 3.0, 1.7), (3.9, 5.6, 1.7), (6.4, 1.4, 1.7), (6.4, 5.4, 1.7),
                          (1.0, 6.2, 1.7), (2.6, 7.7, 1.7), (6.0, 7.0, 1.7), (4.4, 1.2, 1.7))]


def own_checks():
    """What the kit cannot check for a wall that is turned against its building, and for our own furniture."""
    out = []
    faces = np.vstack([(q.v[q.t][[i for i in range(len(q.t)) if q.texture(i) == FRONT_TEXTURE]].reshape(-1, 3) - ORIGIN) @ F.T
                       for q in p.original.parts]).reshape(-1, 3, 3)
    if np.abs(faces[..., 1]).max() > 0.012:
        out.append('the front wall is %.1f cm from the outer end of the openings' % (100 * np.abs(faces[..., 1]).max()))
    tri = np.vstack([t.solid() for t in [p.building] + p.room if not t.name.startswith('ar_door') and len(t.solid())])
    for (x0, z0), (x1, z1) in WINDOWS:
        for x in np.linspace(x0 + 0.1, x1 - 0.1, 5):
            for z in np.linspace(z0 + 0.15, z1 - 0.1, 4):
                if not checks._hits(tri, world((x, -0.5, z)), world((x, 0.5, z)) - world((x, -0.5, z)), 1.0):
                    out.append('people can pass through the glass at x %.1f, z %.1f' % (x, z))
    for model, (x, y), _, _, _ in CROWD:
        out += ['ped %d stands in %s' % (model, name) for name, lo, hi in solid_boxes
                if lo[2] < 1.7 and hi[2] > 0.1 and lo[0] - 0.22 < x < hi[0] + 0.22 and lo[1] - 0.22 < y < hi[1] + 0.22]
    return list(dict.fromkeys(out))


def views():
    """out/RecordsAngelPine: progress.png, and a sheet of views."""
    folder = p.save()
    things = p.things()
    eye = lambda e, t, size, fov=75, **kw: scene.picture(kw.pop('things', things), world(e), world(t), size, fov, **kw)
    eye((0.6, 0.6, 2.05), (5.2, 5.6, 0.9), (1600, 900), 88).save(os.path.join(folder, 'progress.png'))
    shots = [eye((3.0, -7.5, 2.0), (3.9, 0, 1.6), (800, 500)), eye((-1.6, -2.6, 1.7), (3.5, 1.5, 1.2), (800, 500)),
             eye((1.4, 0.8, 1.7), (3.6, 6.0, 1.0), (800, 500), 85), eye((7.2, 0.7, 1.9), (1.6, 5.0, 1.0), (800, 500), 85),
             eye((3.9, 1.0, 1.65), (7.6, 4.0, 1.4), (800, 500)), eye((2.6, 2.6, 1.65), (0.2, 3.9, 1.3), (800, 500), 80),
             eye((3.2, 4.9, 1.65), (2.8, 8.4, 1.4), (800, 500), 80), eye((5.4, 5.7, 1.65), (6.7, 8.4, 1.3), (800, 500), 75),
             eye((6.6, 7.8, 1.75), (2.0, 2.0, 1.0), (800, 500), 85), eye((3.9, 2.0, 1.6), (2.9, 3.4, 0.7), (800, 500), 75),
             eye((5.4, 3.0, 1.6), (5.4, 0.2, 1.1), (800, 500), 85), eye((1.4, 3.0, 1.6), (1.6, 0, 1.3), (800, 500), 80),
             eye((3.9, 4.2, 24), (3.9, 4.3, 0), (800, 500), 40, cut=world((0, 0, 2.4))[2]),
             eye((3.9, 4.2, 24), (3.9, 4.3, 0), (800, 500), 40, cut=world((0, 0, 1.3))[2], collision=True),
             eye((1.6, 6.1, 1.6), (2.8, 6.8, 1.15), (800, 500), 65), eye((1.4, -1.5, 1.6), (1.4, 0.2, 1.2), (800, 500))]
    sheet = Image.new('RGB', (1600, 500 * len(shots) // 2))
    for i, v in enumerate(shots):
        sheet.paste(v, (800 * (i % 2), 500 * (i // 2)))
    sheet.save(os.path.join(folder, 'views.png'))


if __name__ == '__main__':
    # The kit reads textures from several threads, which fails when two write the same new one. Read each once before.
    for t in p.things():
        for part in t.parts:
            for m in part.materials:
                if m['texture']:
                    txd.image(t.archive, m['texture'])
    problems = p.check(EYES) + own_checks()
    print('\n'.join(problems) or 'every check passed')
    # The photo lab's doors and windows are open in the building we continue with, so the rays of the check `inside` can leave
    # through them. The same check against the building as the game has it shows whether the room really sticks out.
    game = next(t for t in scene.around(-2150, -2360, 60) if t.name == p.building.name)
    shell = [t for t in p.room if t in p.new]
    print('check inside, against the building of the game: %s' % (checks.inside(shell, [game], p.openings) or 'passed'))
    print('\n'.join('music: %s at world %s' % (k, np.round(world(v), 2).tolist()) for k, v in MUSIC.items()))
    for model, at, look, anim, what in CROWD:
        print('ped %d %s at %s heading %d: %s' % (model, what, np.round(world((*at, 1.0)), 2).tolist(), heading(*look), anim))
    views()
    print(p.save())
