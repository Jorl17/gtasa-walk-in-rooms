"""The white building at the foot of the television mast on Missionary Hill (model transmitbldg_sfs) as a small local television
station of 1992 that nobody watches. People enter by the glass doors on the north side, where the building has painted
airport doors. Behind them are a lobby with a costume corner, a studio, the control room behind glass and the transmitter room.

The building is 27 x 63 m, far larger than a station like this needs, so the rooms fill only the north end.

All positions are in the frame of the building: +x is east, +y is north. The building is not turned."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

import checks
import cut
import dff
import life
import moving
import pictures
import scene
import sets
from place import Place

p = Place('TVTowerSF', 'transmitbldg_sfs', (-2528, -672), 19560)
b = p.building
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'TVTowerSF')

FL, CZ = -7.67, -4.67                 # floor and ceiling; the pavement before the doors is at -7.69
X0, X1 = 1.6, 13.6
Y0, Y1 = 36.8, 46.45                  # the back wall, and the inner face of the front wall
FRONT = 46.6                          # the outer face of our front wall, in the recess of the painted doors
HALL = 43.08, 43.2                    # the wall between the lobby and the three rooms behind it
GLASS_W, TX_W = (7.5, 7.62), (10.9, 11.02)
DOOR_TOP = FL + 2.07
ROOM_DOORS = {'studio': 6.2, 'control': 9.75, 'transmitter': 11.6}   # x where each opening of 0.89 m starts
ENTRY = 4.85, 10.24                   # the recess of the painted doors
MID = (ENTRY[0] + ENTRY[1]) / 2
MAIN_HOLES = (MID - 0.04 - 1.44, MID - 0.04), (MID + 0.04, MID + 0.04 + 1.44)
MAIN_TOP = FL + 2.39
WINDOW = 38.9, 42.3, FL + 0.95, FL + 2.2   # the glass between studio and control room, along y


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def centred(d, box, text, size, fill, name='arialbd'):
    x0, y0, x1, y1 = box
    while d.textlength(text, font=font(size, name)) > (x1 - x0) * 0.9:
        size -= 1
    d.text(((x0 + x1) / 2, (y0 + y1) / 2), text, font=font(size, name), fill=fill, anchor='mm')


# ------------------------------------------------------------------------------------------------------------- textures
ATLAS = {}  # name -> (left, top, right, bottom) in pixels of ar_tvsigns
atlas = Image.new('RGB', (1024, 1024), (128, 128, 128))


def region(name, box, image):
    ATLAS[name] = box
    atlas.paste(image.resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS), box[:2])


def paper(size, ground=(232, 228, 214), grain=4, seed=1):
    noise = np.random.default_rng(seed).normal(0, grain, (size[1], size[0], 1))
    return Image.fromarray(np.clip(np.array(ground) + noise, 0, 255).astype(np.uint8))


def programme():
    im = paper((384, 512))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 383, 70), fill=(36, 62, 110))
    centred(d, (0, 0, 384, 44), 'CHANNEL 8 HILLTOP', 36, (240, 236, 220))
    centred(d, (0, 40, 384, 70), 'THE PROGRAMME OF TODAY', 22, (240, 210, 90))
    rows = (('10:00', 'ONE POT, ONE THING', 'Today: the onion'), ('11:00', 'THE WEATHER', 'Fog'),
            ('11:05', 'I SAW IT', 'A man from Foster Valley'), ('11:45', 'THE WEATHER', 'Fog'),
            ('12:00', 'ONE POT, ONE THING', 'The onion, again'), ('13:00', 'TEST CARD', 'until tomorrow'))
    for i, (hour, title, line) in enumerate(rows):
        y = 92 + 68 * i
        d.text((14, y), hour, font=font(24), fill=(150, 36, 30))
        d.text((98, y), title, font=font(23), fill=(25, 25, 30))
        d.text((98, y + 28), line, font=font(20, 'arial'), fill=(60, 60, 70))
        assert d.textlength(title, font=font(23)) < 270 and d.textlength(line, font=font(20, 'arial')) < 270
        d.line((14, y + 58, 370, y + 58), fill=(170, 164, 150), width=2)
    return im


def letter(lines, ground, ink, name='segoepr', seed=1):
    im = paper((256, 320), ground, 3, seed)
    d = ImageDraw.Draw(im)
    for i, text in enumerate(lines):
        size = 25
        while d.textlength(text, font=font(size, name)) > 232:
            size -= 1
        d.text((14, 18 + 36 * i), text, font=font(size, name), fill=ink)
    return im


def on_air():
    im = Image.new('RGB', (256, 96), (120, 14, 10))
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, 249, 89), fill=(214, 36, 24), outline=(250, 180, 150), width=3)
    centred(d, (0, 0, 256, 96), 'ON AIR', 62, (255, 246, 224))
    return im


def logo():
    im = Image.new('RGB', (512, 160), (34, 58, 104))
    d = ImageDraw.Draw(im)
    d.ellipse((18, 14, 150, 146), fill=(228, 176, 52))
    centred(d, (18, 14, 150, 146), '8', 112, (34, 58, 104))
    centred(d, (160, 10, 508, 92), 'HILLTOP', 74, (240, 236, 222))
    centred(d, (160, 94, 508, 146), 'TELEVISION', 40, (228, 176, 52))
    return im


def cabinet_front(seed):
    r = np.random.default_rng(seed)
    im = paper((160, 512), (118, 126, 122), 5, seed)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 159, 511), outline=(50, 54, 52), width=5)
    for k, y in enumerate((18, 118)):
        for x in (14, 86):
            d.rectangle((x, y, x + 60, y + 58), fill=(222, 214, 186), outline=(30, 30, 30), width=3)
            a = math.radians(r.uniform(205, 335))
            d.arc((x + 8, y + 14, x + 52, y + 58), 200, 340, fill=(30, 30, 30), width=2)
            d.line((x + 30, y + 46, x + 30 + 28 * math.cos(a), y + 46 + 28 * math.sin(a)), fill=(150, 30, 20), width=3)
    for i in range(6):
        x = 18 + 24 * i
        d.ellipse((x, 200, x + 13, 213), fill=[(230, 60, 40), (80, 210, 90), (240, 190, 40)][int(r.integers(3))])
    for i in range(3):
        x = 22 + 46 * i
        d.ellipse((x, 236, x + 32, 268), fill=(36, 36, 38))
        d.line((x + 16, 252, x + 16, 238), fill=(220, 220, 220), width=3)
    for y in range(312, 486, 13):
        d.line((18, y, 142, y), fill=(52, 56, 54), width=5)
    return im


def panel():
    """The top of the mixing desk: rows of sliders, knobs and keys."""
    r = np.random.default_rng(9)
    im = paper((512, 160), (70, 74, 80), 4, 9)
    d = ImageDraw.Draw(im)
    for i in range(16):
        x = 16 + 20 * i
        d.line((x, 66, x, 148), fill=(14, 14, 16), width=4)
        y = int(r.uniform(76, 130))
        d.rectangle((x - 7, y, x + 7, y + 13), fill=(218, 218, 210) if i < 12 else (200, 70, 50))
        d.ellipse((x - 7, 20, x + 7, 34), fill=(30, 30, 34), outline=(180, 180, 180))
        d.ellipse((x - 3, 46, x + 3, 52), fill=(90, 220, 100) if r.random() < 0.6 else (60, 60, 60))
    for i in range(5):
        for j in range(4):
            x, y = 356 + 30 * i, 26 + 32 * j
            d.rectangle((x, y, x + 22, y + 22), fill=[(226, 222, 200), (240, 180, 60), (200, 60, 50), (226, 222, 200)][j])
    return im


def weather_board():
    """The one joke: the weather map of the station, with the same word every day."""
    im = pictures.state_map(size=(512, 512))
    im = Image.blend(ImageEnhance.Color(im).enhance(0.6), Image.new('RGB', im.size, (205, 210, 214)), 0.35)
    fog = Image.new('L', im.size, 0)
    d = ImageDraw.Draw(fog)
    r = np.random.default_rng(4)
    words = ((110, 150), (300, 110), (170, 330), (380, 290), (300, 430))
    for x, y in words:
        for _ in range(7):
            dx, dy, s = r.uniform(-40, 40), r.uniform(-18, 18), r.uniform(30, 50)
            d.ellipse((x + dx - s, y + dy - s * 0.6, x + dx + s, y + dy + s * 0.6), fill=225)
    im = Image.composite(Image.new('RGB', im.size, (236, 238, 240)), im, fog.filter(ImageFilter.GaussianBlur(4)))
    d = ImageDraw.Draw(im)
    for x, y in words:
        d.text((x, y), 'FOG', font=font(40), fill=(52, 60, 70), anchor='mm')
    d.rectangle((0, 0, 511, 58), fill=(34, 58, 104))
    centred(d, (0, 0, 512, 58), 'THE WEATHER', 42, (240, 236, 222))
    return im


def door_plate(text):
    im = Image.new('RGB', (256, 64), (40, 42, 46))
    d = ImageDraw.Draw(im)
    d.rectangle((3, 3, 252, 60), outline=(200, 196, 180), width=3)
    centred(d, (0, 0, 256, 64), text, 34, (236, 232, 214))
    return im


def danger():
    im = Image.new('RGB', (256, 192), (232, 190, 30))
    d = ImageDraw.Draw(im)
    d.rectangle((5, 5, 250, 186), outline=(20, 20, 20), width=7)
    centred(d, (0, 14, 256, 74), 'DANGER', 50, (20, 20, 20))
    centred(d, (0, 80, 256, 124), 'HIGH VOLTAGE', 30, (20, 20, 20))
    centred(d, (0, 132, 256, 174), 'DO NOT OPEN', 24, (20, 20, 20))
    return im


def log_sheet():
    im = paper((192, 256))
    d = ImageDraw.Draw(im)
    centred(d, (0, 4, 192, 34), 'TRANSMITTER LOG', 18, (20, 20, 24))
    for i, row in enumerate(('MON  08:00  OK', 'TUE  08:10  OK', 'WED  08:00  OK', 'THU  09:30  hum', 'FRI  08:00  OK')):
        d.text((14, 48 + 34 * i), row, font=font(19, 'segoepr'), fill=(30, 36, 92))
        d.line((8, 76 + 34 * i, 184, 76 + 34 * i), fill=(150, 150, 160))
    return im


def tape_label():
    im = paper((128, 128), (176, 128, 80), 8, 3)
    d = ImageDraw.Draw(im)
    for i, x in enumerate(range(4, 124, 15)):
        d.rectangle((x, 6, x + 12, 121), fill=[(38, 38, 42), (60, 62, 70), (44, 40, 36)][i % 3])
        d.rectangle((x + 1, 20, x + 11, 66), fill=(220, 214, 196))
        d.line((x + 4, 26, x + 4, 60), fill=(60, 60, 60))
    return im


region('programme', (0, 0, 384, 512), programme())
region('weather', (384, 0, 896, 512), weather_board())
region('letter1', (0, 512, 256, 832), letter(('Dear Channel 8,', 'your onion show', 'was on when my', 'aerial worked. How', 'long do you boil', 'it, please?',
                                              '', 'Mrs. E. Pardoe'), (238, 236, 226), (30, 40, 110)))
region('letter2', (256, 512, 512, 832), letter(('To the weather man:', 'on Tuesday it was', 'not foggy at my', 'house for about ten', 'minutes. I thought',
                                                'you should know.', '', 'R. Dunmore'), (232, 224, 190), (40, 30, 30), 'comic', 2))
region('letter3', (512, 512, 768, 832), letter(('Dear Channel 8,', 'I have now boiled', 'the onion for two', 'hours. Is that', 'right?', '', 'Yours again,',
                                                'Mrs. E. Pardoe'), (214, 228, 232), (30, 40, 110), 'segoepr', 3))
region('cab1', (768, 512, 928, 1024), cabinet_front(1))
region('panel', (0, 832, 512, 992), panel())
region('log', (512, 832, 704, 1024), log_sheet())
region('tapes', (896, 0, 1024, 128), tape_label())
region('danger', (896, 128, 1024, 224), danger())
p.texture('ar_tvsigns', atlas)
second = Image.new('RGB', (512, 512), (128, 128, 128))
ATLAS2 = {}
for name, box, image in (('logo', (0, 0, 512, 160), logo()), ('STUDIO', (0, 160, 256, 224), door_plate('STUDIO')),
                         ('CONTROL', (256, 160, 512, 224), door_plate('CONTROL ROOM')), ('TX', (0, 224, 256, 288), door_plate('TRANSMITTER')),
                         ('onair', (256, 224, 448, 296), on_air()), ('cab2', (0, 300, 64, 512), cabinet_front(2)),
                         ('danger', (68, 320, 324, 512), danger())):
    ATLAS2[name] = box
    second.paste(image.resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS), box[:2])
p.texture('ar_tvplates', second)


def saved_photo(name, eye, target, size, radius=200, fov=60):
    path = os.path.join(OUT, 'photos', name + '.png')
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        # lod=True: some ground and large buildings far from the eye exist only as their low copies.
        pictures.photo(eye, target, size, radius=radius, fov=fov, lod=True).save(path)
    return Image.open(path).convert('RGB')


def backdrop():
    """The painted city: a view of the game, with the flat colours of a scene painter."""
    city = saved_photo('city', (-2290, 1000, 120), (-1900, 700, 40), (1024, 512), 450, 68)
    city = city.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(0.7))
    city = ImageEnhance.Color(city).enhance(1.5)
    d = ImageDraw.Draw(city)
    r = np.random.default_rng(8)
    for y in r.integers(0, 512, 260):  # strokes of the brush in the sky and the ground
        x = int(r.integers(0, 1024))
        tone = city.getpixel((x, int(y)))
        end = x + int(r.integers(14, 60)), int(y) + int(r.integers(-2, 3))
        other = city.getpixel((min(end[0], 1023), min(max(end[1], 0), 511)))
        if sum(abs(a - b) for a, b in zip(tone, other)) < 45:   # no stroke from a tower out into the sky
            d.line((x, int(y)) + end, fill=tone, width=4)
    return city


p.texture('ar_tvcity', backdrop())

SHOTS = (((-2400, -700, 180), (-2250, -500, 60)), ((-2050, 1000, 90), (-1800, 1300, 40)), ((-1600, 700, 60), (-1500, 900, 30)),
         ((2000, 1400, 60), (2100, 1600, 30)), ((1100, -1700, 80), (1500, -1600, 40)), ((-2300, -1600, 560), (-2400, -1700, 450)),
         ((-200, 800, 60), (-100, 1000, 20)), ((300, -1900, 30), (200, -1800, 8)), ((-2700, 1500, 90), (-2700, 1900, 30)),
         ((2200, 1100, 50), (2400, 1300, 20)), ((-2000, 200, 70), (-1900, 500, 35)), ((-1900, -1000, 90), (-2000, -800, 40)))


def screens():
    sheet = Image.new('RGB', (512, 512), (10, 10, 10))
    for i, (eye, target) in enumerate(SHOTS):
        shot = saved_photo('screen%d' % i, eye, target, (160, 128), 180, 65)
        if i == 5:  # one monitor shows the colour bars of the test card
            d = ImageDraw.Draw(shot)
            for k, c in enumerate(((235, 235, 235), (230, 220, 30), (30, 220, 220), (30, 210, 50), (220, 40, 200), (220, 40, 30), (40, 50, 220))):
                d.rectangle((k * 160 // 7, 0, (k + 1) * 160 // 7, 127), fill=c)
        sheet.paste(shot, ((i % 3) * 168 + 4, (i // 3) * 128))
    return sheet


p.texture('ar_tvscreens', screens())

# ------------------------------------------------------------------------------------------------------------- the meshes
# facing -90 makes the frame of a set the same as the frame of the building.
shell = sets.Set(p, 'walls', (0, 0, 0), -90, 1)
m = shell.mesh
WHITE, WOOD, STEEL, DARK = sets.WHITE, sets.WOOD, sets.STEEL, sets.DARK
CARPET, LINO, CEIL = 'mp_motel_carpet1', 'ws_stationfloor', 'gun_ceiling3'


def uv_of(table, name, size):
    x0, y0, x1, y1 = table[name]
    return [((x0 + 0.5) / size, (y0 + 0.5) / size), ((x1 - 0.5) / size, (y0 + 0.5) / size),
            ((x1 - 0.5) / size, (y1 - 0.5) / size), ((x0 + 0.5) / size, (y1 - 0.5) / size)]


def sign(mesh, name, centre, normal, width, height, light=1.0, tilt=0.0, sheet=1):
    """A part of a sheet of signs on an upright face that looks along `normal`. tilt: degrees, for a paper on a pin."""
    n = np.array(normal, float)
    n /= np.linalg.norm(n)
    right = np.cross((0, 0, 1), n)
    up = np.array((0, 0, 1.0))
    a = math.radians(tilt)
    right, up = right * math.cos(a) + up * math.sin(a), up * math.cos(a) - right * math.sin(a)
    c = np.asarray(centre, float)
    q = [c - right * width / 2 + up * height / 2, c + right * width / 2 + up * height / 2,
         c + right * width / 2 - up * height / 2, c - right * width / 2 - up * height / 2]
    texture, table, size = ('ar_tvsigns', ATLAS, 1024) if sheet == 1 else ('ar_tvplates', ATLAS2, 512)
    mesh.face(q, n, texture, uv=uv_of(table, name, size), light=light)


def wall(axis, at, span, facing, colour, holes=(), texture=WHITE, z0=FL, z1=CZ, solid=True, tile=2.5):
    """A wall face at `at` of the axis 0 or 1, that looks along `facing`. holes: (from, to, bottom, top) along the other axis."""
    other = 1 - axis
    stops = sorted({span[0], span[1]} | {v for h in holes for v in h[:2] if span[0] < v < span[1]})
    levels = sorted({z0, z1} | {v for h in holes for v in h[2:] if z0 < v < z1})
    for s0, s1 in zip(stops, stops[1:]):
        for low, high in zip(levels, levels[1:]):
            if any(h[0] - 1e-6 <= s0 and s1 <= h[1] + 1e-6 and h[2] - 1e-6 <= low and high <= h[3] + 1e-6 for h in holes):
                continue
            q = []
            for s, z in ((s0, low), (s1, low), (s1, high), (s0, high)):
                v = [0, 0, z]
                v[axis], v[other] = at, s
                q.append(v)
            n = [0, 0, 0]
            n[axis] = facing
            m.face(q, n, texture, colour, tile)
            if solid:
                a, c = [0, 0, low], [0, 0, high]
                a[axis], a[other] = at - (0.06 if facing > 0 else 0), s0
                c[axis], c[other] = at + (0 if facing > 0 else 0.06), s1
                m.solid(a, c)


def jambs(axis, a0, a1, hole, colour, bottom=False):
    """The faces inside an opening through a wall from a0 to a1 along `axis`."""
    other = 1 - axis
    s0, s1, z0, z1 = hole
    for s, f in ((s0, 1), (s1, -1)):
        q = []
        for a, z in ((a0, z0), (a1, z0), (a1, z1), (a0, z1)):
            v = [0, 0, z]
            v[axis], v[other] = a, s
            q.append(v)
        n = [0, 0, 0]
        n[other] = f
        m.face(q, n, WOOD, colour, 1.0)
    for z, f in ((z1, -1),) + (((z0, 1),) if bottom else ()):
        q = []
        for a, s in ((a0, s0), (a1, s0), (a1, s1), (a0, s1)):
            v = [0, 0, z]
            v[axis], v[other] = a, s
            q.append(v)
        m.face(q, (0, 0, f), WOOD, colour, 1.0)


def floor(x0, y0, x1, y1, texture, colour, tile):
    m.face([(x0, y0, FL), (x1, y0, FL), (x1, y1, FL), (x0, y1, FL)], (0, 0, 1), texture, colour, tile)
    m.solid((x0, y0, FL - 0.15), (x1, y1, FL))


CREAM, TEAL, GREY, BLUE, FOAM = (226, 214, 190), (126, 158, 156), (176, 178, 172), (96, 120, 160), (92, 88, 96)
# floors
floor(X0, HALL[0], X1, FRONT, LINO, (205, 196, 176), 1.6)
floor(X0, Y0, GLASS_W[1], HALL[0], CARPET, (120, 130, 170), 1.4)
floor(GLASS_W[1], Y0, TX_W[1], HALL[0], CARPET, (150, 140, 130), 1.4)
floor(TX_W[1], Y0, X1, HALL[0], LINO, (150, 152, 150), 1.6)
m.solid((ENTRY[0], FRONT, FL - 0.15), (ENTRY[1], 47.05, FL - 0.005))
# ceiling
for x0, x1, y0, y1 in ((X0, X1, HALL[1], Y1), (X0, GLASS_W[0], Y0, HALL[0]), (GLASS_W[1], TX_W[0], Y0, HALL[0]), (TX_W[1], X1, Y0, HALL[0])):
    m.face([(x0, y0, CZ), (x1, y0, CZ), (x1, y1, CZ), (x0, y1, CZ)], (0, 0, -1), CEIL, (235, 232, 222), 1.2)
m.solid((X0, Y0, CZ), (X1, Y1, CZ + 0.1))

# the front wall with the entrance: two doors, a window at each side and a strip of glass above
SIDES = (ENTRY[0] + 0.06, MAIN_HOLES[0][0] - 0.07), (MAIN_HOLES[1][1] + 0.07, ENTRY[1] - 0.06)
TRANSOM = MAIN_TOP + 0.06, FL + 2.62
entry_holes = [(a, c, FL, MAIN_TOP) for a, c in MAIN_HOLES] + [(a, c, FL + 0.1, MAIN_TOP) for a, c in SIDES] + [(SIDES[0][0], SIDES[1][1], *TRANSOM)]
wall(1, Y1, (X0, X1), -1, CREAM, entry_holes)
FRAME = (88, 90, 96)
wall(1, FRONT, ENTRY, 1, FRAME, entry_holes, STEEL, z1=FL + 2.66, solid=False)
for hole in entry_holes:
    a, c, low, high = hole
    for x0, x1, z0, z1 in ((a, a, low, high), (c, c, low, high)):
        q = [(x0, Y1, z0), (x0, FRONT, z0), (x0, FRONT, z1), (x0, Y1, z1)]
        m.face(q, (1 if x0 == a else -1, 0, 0), STEEL, FRAME, 0.5)
    m.face([(a, Y1, high), (c, Y1, high), (c, FRONT, high), (a, FRONT, high)], (0, 0, -1), STEEL, FRAME, 0.5)
    if low > FL:
        m.face([(a, Y1, low), (c, Y1, low), (c, FRONT, low), (a, FRONT, low)], (0, 0, 1), STEEL, FRAME, 0.5)
# the other walls
wall(0, X0, (HALL[1], Y1), 1, CREAM)
wall(0, X1, (HALL[1], Y1), -1, CREAM)
door_holes = {n: (x, x + 0.89, FL, DOOR_TOP) for n, x in ROOM_DOORS.items()}
wall(1, HALL[1], (X0, X1), 1, CREAM, list(door_holes.values()))
for name, x0, x1, colour in (('studio', X0, GLASS_W[0], FOAM), ('control', GLASS_W[1], TX_W[0], GREY), ('transmitter', TX_W[1], X1, TEAL)):
    wall(1, HALL[0], (x0, x1), -1, colour, [door_holes[name]])
    jambs(1, HALL[0], HALL[1], door_holes[name], (150, 120, 95))
    wall(1, Y0, (x0, x1), 1, colour)
# between the glass wall and the partition, the hall wall has no face of its own
for x0, x1 in (GLASS_W, TX_W):
    wall(1, HALL[0], (x0, x1), -1, GREY, solid=True)
window = (WINDOW[0], WINDOW[1], WINDOW[2], WINDOW[3])
wall(0, X0, (Y0, HALL[0]), 1, FOAM)
wall(0, GLASS_W[0], (Y0, HALL[0]), -1, FOAM, [window])
wall(0, GLASS_W[1], (Y0, HALL[0]), 1, GREY, [window])
jambs(0, GLASS_W[0], GLASS_W[1], window, (130, 110, 92), bottom=True)
wall(0, TX_W[0], (Y0, HALL[0]), -1, GREY)
wall(0, TX_W[1], (Y0, HALL[0]), 1, TEAL)
wall(0, X1, (Y0, HALL[0]), -1, TEAL)
# skirting
for axis, at, span, f in ((0, X0, (HALL[1], Y1), 1), (0, X1, (HALL[1], Y1), -1), (1, HALL[1], (X0, ROOM_DOORS['studio']), 1),
                          (1, HALL[1], (ROOM_DOORS['studio'] + 0.89, ROOM_DOORS['control']), 1),
                          (1, HALL[1], (ROOM_DOORS['transmitter'] + 0.89, X1), 1), (1, Y1, (X0, ENTRY[0]), -1), (1, Y1, (ENTRY[1], X1), -1)):
    low, high = [0, 0, FL], [0, 0, FL + 0.11]
    low[axis], high[axis] = sorted((at, at + 0.018 * f))
    low[1 - axis], high[1 - axis] = span
    m.box(low, high, WOOD, (120, 92, 70))


def rod(a, c, radius, colour, sides=6, caps=True, texture=STEEL, end=None, mesh=None):
    (mesh or m).rod(a, c, radius, texture, colour, sides, caps, end)


def box(x0, y0, z0, x1, y1, z1, texture=WOOD, colour=(255, 255, 255), solid=False, skip='', tile=1.0, mesh=None, light=1.0):
    (mesh or m).box((x0, y0, z0), (x1, y1, z1), texture, colour, tile, solid, skip, light=light)


# ---- lamps on the ceiling
for x, y in ((3.2, 44.8), (7.5, 44.8), (11.8, 44.8), (9.25, 39.9), (12.3, 40.0)):
    box(x - 0.45, y - 0.18, CZ - 0.06, x + 0.45, y + 0.18, CZ, STEEL, (170, 172, 175), skip='Z')
    m.face([(x - 0.41, y - 0.14, CZ - 0.062), (x + 0.41, y - 0.14, CZ - 0.062), (x + 0.41, y + 0.14, CZ - 0.062),
            (x - 0.41, y + 0.14, CZ - 0.062)], (0, 0, -1), WHITE, (255, 248, 220), light=1.38)

# ================================================================================================================ studio
DESK = 4.1, 38.68  # the middle of the desk
# the painted city on battens before the back wall
BX0, BX1 = 1.85, 6.35
m.face([(BX0, Y0 + 0.05, FL + 0.12), (BX1, Y0 + 0.05, FL + 0.12), (BX1, Y0 + 0.05, FL + 2.55), (BX0, Y0 + 0.05, FL + 2.55)], (0, 1, 0),
       'ar_tvcity', fit=True, light=1.05)
for x0, x1, z0, z1 in ((BX0 - 0.06, BX0, 0.0, 2.6), (BX1, BX1 + 0.06, 0.0, 2.6), (BX0, BX1, 2.55, 2.62), (BX0, BX1, 0.06, 0.12)):
    box(x0, Y0, FL + z0, x1, Y0 + 0.08, FL + z1, WOOD, (170, 140, 105), skip='y')
m.solid((BX0 - 0.06, Y0, FL), (BX1 + 0.06, Y0 + 0.08, FL + 2.6))
# the desk, with the sign of the station towards the cameras
dx, dy = DESK
box(dx - 0.9, dy - 0.33, FL + 0.70, dx + 0.9, dy + 0.35, FL + 0.75, WOOD, (168, 122, 82))
box(dx - 0.85, dy + 0.24, FL + 0.06, dx + 0.85, dy + 0.29, FL + 0.70, WOOD, (112, 80, 58))
for x in (dx - 0.85, dx + 0.8):
    box(x, dy - 0.28, FL, x + 0.05, dy + 0.24, FL + 0.70, WOOD, (112, 80, 58))
m.solid((dx - 0.9, dy - 0.33, FL), (dx + 0.9, dy + 0.35, FL + 0.75))
sign(m, 'logo', (dx, dy + 0.293, FL + 0.42), (0, 1, 0), 1.28, 0.40, sheet=2)
for x in (dx - 0.45, dx + 0.45):  # a microphone on a foot for each chair
    rod((x, dy, FL + 0.75), (x, dy, FL + 0.765), 0.065, DARK, 8)
    rod((x, dy, FL + 0.76), (x, dy - 0.05, FL + 0.98), 0.007, (150, 150, 155), 4, False)
    rod((x, dy - 0.04, FL + 0.95), (x, dy - 0.09, FL + 1.02), 0.028, DARK, 8)
box(dx - 0.14, dy - 0.2, FL + 0.75, dx + 0.12, dy + 0.02, FL + 0.758, WHITE, (236, 234, 224))
rod((dx + 0.72, dy - 0.05, FL + 0.75), (dx + 0.72, dy - 0.05, FL + 0.84), 0.04, (190, 60, 45), 10, texture=WHITE)
rod((dx - 0.72, dy, FL + 0.75), (dx - 0.72, dy, FL + 0.87), 0.035, (150, 190, 200), 8, texture=WHITE)
# the pot with its one ingredient, on a small table by the west wall
box(X0 + 0.12, 39.5, FL + 0.72, X0 + 0.75, 40.6, FL + 0.76, WOOD, (185, 150, 110))
for x in (X0 + 0.16, X0 + 0.66):
    for y in (39.54, 40.52):
        box(x, y, FL, x + 0.045, y + 0.045, FL + 0.72, WOOD, (120, 95, 70))
m.solid((X0 + 0.12, 39.5, FL), (X0 + 0.75, 40.6, FL + 0.76))
box(X0 + 0.22, 39.62, FL + 0.76, X0 + 0.58, 39.98, FL + 0.80, STEEL, (80, 80, 85))       # hot plate
rod((X0 + 0.40, 39.8, FL + 0.80), (X0 + 0.40, 39.8, FL + 1.0), 0.15, (200, 204, 210), 12)  # the pot
for side in (-1, 1):
    box(X0 + 0.37, 39.8 + side * 0.15 - 0.025, FL + 0.94, X0 + 0.43, 39.8 + side * 0.15 + 0.025, FL + 0.965, STEEL, DARK)


def onion(x, y, z, s=1.0):
    for (h0, r0), (h1, r1) in zip(((0, 0.015), (0.015, 0.042), (0.045, 0.045), (0.075, 0.025), (0.09, 0.006)),
                                  ((0.015, 0.042), (0.045, 0.045), (0.075, 0.025), (0.09, 0.006), (0.115, 0.004))):
        m.rod((x, y, z + h0 * s), (x, y, z + h1 * s), r0 * s, WHITE, (196, 132, 62), 8, False, r1 * s)


for x, y, s in ((X0 + 0.32, 40.25, 1.1), (X0 + 0.45, 40.33, 1.0), (X0 + 0.34, 40.42, 0.9)):
    onion(x, y, FL + 0.76, s)
# the weather board on an easel in the corner, turned to the cameras
board = sets.Set(p, 'easel', (6.75, 38.0, FL), 125, 2)
bm = board.mesh
box(-0.45, 0.0, 0.85, 0.45, 0.03, 1.78, WOOD, (90, 70, 52), mesh=bm)
sign(bm, 'weather', (0, -0.004, 1.315), (0, -1, 0), 0.84, 0.84)
for x in (-0.36, 0.36):
    rod((x, 0.0, 0.0), (x, 0.02, 1.0), 0.018, (150, 115, 80), 5, texture=WOOD, mesh=bm)
rod((0, 0.45, 0.0), (0, 0.03, 1.55), 0.018, (150, 115, 80), 5, texture=WOOD, mesh=bm)
bm.solid((-0.45, -0.02, 0.0), (0.45, 0.45, 1.78))


# three heavy cameras on rolling pedestals
def camera(x, y, number, colour):
    facing = math.degrees(math.atan2(dy - y, dx - x))
    s = sets.Set(p, 'camera', (x, y, FL), facing, number)
    c = s.mesh
    for k in range(3):
        a = math.radians(90 + 120 * k)
        foot = (0.34 * math.cos(a), 0.34 * math.sin(a))
        rod((0, 0, 0.17), (foot[0], foot[1], 0.11), 0.035, (60, 60, 66), 5, mesh=c)
        rod((foot[0] - 0.03, foot[1], 0.06), (foot[0] + 0.03, foot[1], 0.06), 0.06, DARK, 8, mesh=c)
    rod((0, 0, 0.14), (0, 0, 0.75), 0.075, (120, 122, 128), 8, mesh=c)
    rod((0, 0, 0.75), (0, 0, 1.18), 0.045, (190, 192, 196), 8, mesh=c)
    box(-0.11, -0.13, 1.17, 0.11, 0.13, 1.24, STEEL, DARK, mesh=c)
    box(-0.17, -0.30, 1.24, 0.17, 0.30, 1.60, STEEL, colour, mesh=c, tile=0.4)          # the body
    rod((0, -0.30, 1.42), (0, -0.50, 1.42), 0.085, (40, 40, 44), 10, mesh=c)             # the lens
    rod((0, -0.50, 1.42), (0, -0.60, 1.42), 0.11, (28, 28, 30), 10, mesh=c, end=0.14)
    m_ = [(-0.09, -0.601, 1.34), (0.09, -0.601, 1.34), (0.09, -0.601, 1.50), (-0.09, -0.601, 1.50)]
    c.face(m_, (0, -1, 0), STEEL, (70, 90, 130), 0.2)
    box(-0.09, 0.12, 1.60, 0.09, 0.40, 1.76, STEEL, (50, 50, 56), mesh=c)               # the viewfinder, for the operator
    c.face([(-0.065, 0.401, 1.625), (0.065, 0.401, 1.625), (0.065, 0.401, 1.735), (-0.065, 0.401, 1.735)], (0, 1, 0), WHITE, (120, 160, 150))
    box(-0.03, -0.24, 1.60, 0.03, -0.16, 1.66, WHITE, (220, 40, 30), mesh=c)             # the red lamp
    for side in (-1, 1):
        rod((side * 0.14, 0.2, 1.24), (side * 0.24, 0.50, 1.10), 0.015, (170, 172, 176), 5, mesh=c)
        rod((side * 0.24, 0.50, 1.10), (side * 0.25, 0.60, 1.09), 0.026, DARK, 6, mesh=c)
    sign(c, 'logo', (0.172, -0.02, 1.42), (1, 0, 0), 0.34, 0.11, sheet=2)
    sign(c, 'logo', (-0.172, -0.02, 1.42), (-1, 0, 0), 0.34, 0.11, sheet=2)
    c.solid((-0.3, -0.45, 0.0), (0.3, 0.45, 1.7))
    c.make()


CAMERAS = (3.05, 41.0), (4.3, 41.65), (5.5, 40.75)
for i, (x, y) in enumerate(CAMERAS):
    camera(x, y, i + 3, ((150, 156, 150), (170, 160, 135), (130, 140, 160))[i])
    rod((x, y, FL + 0.01), (X0 + 0.02 if i == 0 else x - 0.5, 42.9, FL + 0.01), 0.014, (30, 30, 32), 4, False)  # its cable
# studio lamps on a pipe under the ceiling, aimed at the desk
rod((X0, 40.3, CZ - 0.22), (GLASS_W[0], 40.3, CZ - 0.22), 0.025, (60, 60, 64), 6, False)
for x in (2.3, 3.5, 4.8, 6.0):
    top = np.array((x, 40.3, CZ - 0.25))
    aim = np.array((dx, dy, FL + 1.0)) - top
    aim /= np.linalg.norm(aim)
    rod(top, top + aim * 0.26, 0.085, (40, 40, 44), 8, True, end=0.12)
    face = top + aim * 0.262
    u = np.cross(aim, (0, 0, 1))
    u /= np.linalg.norm(u)
    v = np.cross(u, aim)
    m.face([face + (u * math.cos(a) + v * math.sin(a)) * 0.1 for a in np.arange(8) * math.pi / 4], aim, WHITE, (255, 236, 190), light=1.38)

# ============================================================================================================ control room
CX0, CX1 = GLASS_W[1], TX_W[0]
# the wall of small screens on the back wall
for row in range(4):
    for col_ in range(3):
        xc, zc = CX0 + 0.55 + 0.82 * (2 - col_), FL + 2.55 - 0.42 * row
        box(xc - 0.36, Y0, zc - 0.20, xc + 0.36, Y0 + 0.22, zc + 0.20, STEEL, (60, 60, 66), skip='y')
        k = row * 3 + col_
        px, py = (k % 3) * 168 + 4, (k // 3) * 128
        uv = [(px / 512, py / 512), ((px + 160) / 512, py / 512), ((px + 160) / 512, (py + 128) / 512), (px / 512, (py + 128) / 512)]
        y = Y0 + 0.222
        m.face([(xc + 0.27, y, zc + 0.17), (xc - 0.23, y, zc + 0.17), (xc - 0.23, y, zc - 0.17), (xc + 0.27, y, zc - 0.17)],
               (0, 1, 0), 'ar_tvscreens', uv=uv, light=1.3)
        rod((xc - 0.30, Y0 + 0.22, zc - 0.10), (xc - 0.30, Y0 + 0.235, zc - 0.10), 0.022, (200, 200, 195), 6)
# the desk with the sliders, below the screens
box(CX0 + 0.25, 37.2, FL + 0.70, CX1 - 0.2, 37.98, FL + 0.745, WOOD, (150, 112, 80))
for x in (CX0 + 0.3, CX1 - 0.31):
    box(x, 37.25, FL, x + 0.06, 37.92, FL + 0.70, STEEL, (80, 82, 88))
m.solid((CX0 + 0.25, 37.2, FL), (CX1 - 0.2, 37.78, FL + 0.745))  # the edge of the top overhangs, for the knees
x0, x1 = CX0 + 0.75, CX0 + 2.25
slope = [(x1, 37.92, FL + 0.77), (x0, 37.92, FL + 0.77), (x0, 37.42, FL + 0.90), (x1, 37.42, FL + 0.90)]
# seen by the technician, who looks to -y: their left is +x
m.face(slope, (0, 0.25, 0.97), 'ar_tvsigns', uv=[uv_of(ATLAS, 'panel', 1024)[k] for k in (3, 2, 1, 0)], light=1.05)
for x, n_ in ((x0, -1), (x1, 1)):
    m.face([(x, 37.92, FL + 0.745), (x, 37.92, FL + 0.77), (x, 37.42, FL + 0.90), (x, 37.42, FL + 0.745)], (n_, 0, 0), STEEL, (80, 82, 88), 0.5)
m.face([(x0, 37.92, FL + 0.745), (x1, 37.92, FL + 0.745), (x1, 37.92, FL + 0.77), (x0, 37.92, FL + 0.77)], (0, 1, 0), STEEL, (80, 82, 88), 0.5)
# a talkback microphone, a cup and a telephone
rod((CX0 + 0.5, 37.6, FL + 0.745), (CX0 + 0.55, 37.68, FL + 0.95), 0.008, DARK, 4, False)
rod((CX0 + 0.55, 37.68, FL + 0.95), (CX0 + 0.57, 37.72, FL + 0.98), 0.022, DARK, 6)
rod((CX1 - 0.75, 37.62, FL + 0.745), (CX1 - 0.75, 37.62, FL + 0.835), 0.04, (230, 225, 210), 10, texture=WHITE)
sets.telephone(p, (CX1 - 0.45, 37.55, FL + 0.745), 90, (170, 40, 35))
# the tape machine on a rack at the north wall, and shelves of tapes
RACK = 7.85, 8.65
box(RACK[0], 42.55, FL, RACK[1], HALL[0], FL + 1.05, STEEL, (90, 94, 100))
for z in (0.25, 0.55, 0.85):
    box(RACK[0] + 0.06, 42.535, FL + z - 0.09, RACK[1] - 0.06, 42.55, FL + z + 0.09, STEEL, (150, 152, 156), skip='Y')
    for x in (RACK[0] + 0.2, RACK[0] + 0.33, RACK[0] + 0.62):
        rod((x, 42.535, FL + z), (x, 42.515, FL + z), 0.028, DARK, 6)
box(RACK[0] + 0.02, 42.62, FL + 1.05, RACK[1] - 0.02, HALL[0], FL + 1.62, STEEL, (168, 168, 160))
box(RACK[0] + 0.32, 42.59, FL + 1.12, RACK[1] - 0.32, 42.62, FL + 1.2, STEEL, DARK, skip='Y')     # the head of the tape
for x0, x1 in ((RACK[0] + 0.07, RACK[0] + 0.25), (RACK[1] - 0.25, RACK[1] - 0.07)):                  # two meters of the level
    box(x0, 42.605, FL + 1.08, x1, 42.62, FL + 1.18, WHITE, (232, 222, 190), skip='Y')
    rod(((x0 + x1) / 2, 42.6, FL + 1.09), ((x0 + x1) / 2 + 0.04, 42.6, FL + 1.165), 0.004, (150, 30, 20), 4, False)
for side, x in ((-1, RACK[0] + 0.21), (1, RACK[1] - 0.21)):                                          # the tape, over two rollers
    low = (x - side * 0.06, 42.585, FL + 1.21)
    rod((low[0], 42.62, low[2]), (low[0], 42.575, low[2]), 0.018, (190, 192, 198), 8, texture=WHITE)
    rod((x + side * 0.08, 42.585, FL + 1.40), low, 0.005, (70, 48, 34), 4, False, texture=WHITE)
    rod(low, ((RACK[0] + RACK[1]) / 2, 42.585, FL + 1.19), 0.005, (70, 48, 34), 4, False, texture=WHITE)
REELS = [(RACK[0] + 0.21, 42.595, FL + 1.40), (RACK[1] - 0.21, 42.595, FL + 1.40)]
m.solid((RACK[0], 42.55, FL), (RACK[1], HALL[0], FL + 1.62))
# shelves of tapes on the wall of the transmitter room
for z in (1.35, 1.75, 2.15):
    box(CX1 - 0.24, 39.7, FL + z, CX1, 41.6, FL + z + 0.03, WOOD, (150, 115, 85), skip='X')
    for y0 in (39.75, 40.4, 41.0):
        sign(m, 'tapes', (CX1 - 0.2, y0 + 0.275, FL + z + 0.17), (-1, 0, 0), 0.55, 0.28)
        box(CX1 - 0.199, y0, FL + z + 0.03, CX1, y0 + 0.55, FL + z + 0.31, WOOD, (60, 52, 45), skip='xXz')

# ========================================================================================================== transmitter room
for i in range(4):
    y0 = 37.05 + 1.12 * i
    box(12.9, y0, FL, X1, y0 + 1.02, FL + 2.1, STEEL, (128, 138, 132), tile=0.8, skip='X')
    m.solid((12.9, y0, FL), (X1, y0 + 1.02, FL + 2.1))
    for k in range(2):
        a = y0 + 0.03 + 0.49 * k
        if (i + k) % 2:
            sign(m, 'cab2', (12.896, a + 0.235, FL + 1.04), (-1, 0, 0), 0.46, 1.92, sheet=2)
        else:
            sign(m, 'cab1', (12.896, a + 0.235, FL + 1.04), (-1, 0, 0), 0.46, 1.92, light=1.05)
    rod((13.2, y0 + 0.5, FL + 2.1), (13.2, y0 + 0.5, CZ), 0.05, (40, 40, 44), 6, False)
rod((12.75, Y0, FL + 2.45), (12.75, 41.6, FL + 2.45), 0.05, (50, 50, 55), 6)   # the thick cable to the mast
rod((12.75, 41.6, FL + 2.45), (12.75, 41.6, CZ), 0.05, (50, 50, 55), 6)
sign(m, 'danger', (TX_W[1] + 0.006, 40.6, FL + 1.65), (1, 0, 0), 0.44, 0.33, sheet=2)
sign(m, 'log', (TX_W[1] + 0.006, 41.7, FL + 1.45), (1, 0, 0), 0.24, 0.32)
# a fuse box, and a small bench with tools on the back wall
box(TX_W[1], 38.5, FL + 1.2, TX_W[1] + 0.14, 39.2, FL + 1.95, STEEL, (110, 112, 118), skip='x')
rod((TX_W[1] + 0.07, 38.85, FL + 1.95), (TX_W[1] + 0.07, 38.85, CZ), 0.025, (80, 80, 85), 5, False)
box(11.12, Y0, FL + 0.82, 12.35, Y0 + 0.55, FL + 0.87, WOOD, (140, 105, 75))
for x in (11.16, 12.26):
    box(x, Y0 + 0.02, FL, x + 0.05, Y0 + 0.5, FL + 0.82, STEEL, (90, 90, 95))
m.solid((11.12, Y0, FL), (12.35, Y0 + 0.55, FL + 0.87))
box(11.25, Y0 + 0.1, FL + 0.87, 11.7, Y0 + 0.36, FL + 1.02, STEEL, (165, 45, 35))   # tool box
box(11.3, Y0 + 0.2, FL + 1.02, 11.65, Y0 + 0.26, FL + 1.05, STEEL, DARK)
rod((11.9, Y0 + 0.2, FL + 0.87), (11.9, Y0 + 0.2, FL + 0.99), 0.05, (60, 120, 90), 8)
box(12.0, Y0 + 0.3, FL + 0.87, 12.28, Y0 + 0.36, FL + 0.89, STEEL, (190, 190, 195))

# ================================================================================================================= the lobby
# the pin board with the letters, on the wall beside the studio door
box(3.6, HALL[1], FL + 1.05, 5.55, HALL[1] + 0.025, FL + 2.05, WOOD, (176, 132, 90), skip='y', tile=0.5)
for x0, x1, z0, z1 in ((3.55, 5.6, 2.05, 2.1), (3.55, 5.6, 1.0, 1.05), (3.55, 3.6, 1.05, 2.05), (5.55, 5.6, 1.05, 2.05)):
    box(x0, HALL[1], FL + z0, x1, HALL[1] + 0.04, FL + z1, WOOD, (100, 72, 50), skip='y')
# for someone who looks at the board, the left is +x
for name, x, z, tilt in (('letter1', 5.18, 1.58, 3), ('letter2', 4.57, 1.52, -4), ('letter3', 3.96, 1.6, 2)):
    sign(m, name, (x, HALL[1] + 0.028, FL + z), (0, 1, 0), 0.40, 0.50, tilt=tilt)
    rod((x, HALL[1] + 0.027, FL + z + 0.22), (x, HALL[1] + 0.045, FL + z + 0.22), 0.012, (200, 40, 30), 6)
# the programme of today, between the studio door and the control room
box(7.95, HALL[1], FL + 0.98, 8.85, HALL[1] + 0.02, FL + 2.14, WOOD, (60, 46, 34), skip='y')
sign(m, 'programme', (8.4, HALL[1] + 0.022, FL + 1.56), (0, 1, 0), 0.82, 1.09)
# plates over the doors, and the red lamp over the studio
for name, key in (('studio', 'STUDIO'), ('control', 'CONTROL'), ('transmitter', 'TX')):
    sign(m, key, (ROOM_DOORS[name] + 0.445, HALL[1] + 0.008, DOOR_TOP + 0.19), (0, 1, 0), 0.62, 0.155, sheet=2)


def lamp_box(centre, normal, w=0.44, h=0.165):
    c, n = np.asarray(centre, float), np.asarray(normal, float)
    right = np.cross((0, 0, 1), n)
    lo = c - right * (w / 2 + 0.03) - (0, 0, h / 2 + 0.03)
    hi = c + right * (w / 2 + 0.03) + (0, 0, h / 2 + 0.03) + n * 0.07
    box(*np.minimum(lo, hi), *np.maximum(lo, hi), texture=STEEL, colour=DARK)
    sign(m, 'onair', c + n * 0.072, n, w, h, light=1.38, sheet=2)


lamp_box((ROOM_DOORS['studio'] + 0.445, HALL[1], DOOR_TOP + 0.45), (0, 1, 0))
lamp_box((GLASS_W[1], 40.6, FL + 2.42), (1, 0, 0))
lamp_box((GLASS_W[0], 40.6, FL + 2.42), (-1, 0, 0))
sign(m, 'logo', (3.1, Y1 - 0.008, FL + 1.95), (0, -1, 0), 1.6, 0.5, sheet=2)
# a low table before the couch, with a cup and papers
box(3.5, 44.3, FL + 0.38, 4.15, 45.3, FL + 0.42, WOOD, (130, 96, 68))
for x in (3.54, 4.06):
    for y in (44.34, 45.21):
        box(x, y, FL, x + 0.05, y + 0.05, FL + 0.38, WOOD, (90, 66, 48))
m.solid((3.5, 44.3, FL), (4.15, 45.3, FL + 0.42))
rod((3.65, 44.5, FL + 0.42), (3.65, 44.5, FL + 0.51), 0.04, (230, 225, 210), 10, texture=WHITE)
# the red folder lies on the white paper
for x, y, z, c in ((3.7, 44.75, 0.42, (228, 224, 208)), (3.76, 44.81, 0.43, (200, 90, 70))):
    box(x, y, FL + z, x + 0.26, y + 0.34, FL + z + 0.01, WHITE, c, skip='z')

# ---- the costume corner: a rail by the east wall, hats on a shelf and a make-up table with lamps
box(12.25, Y1 - 0.45, FL + 0.72, 13.35, Y1, FL + 0.76, WOOD, (190, 160, 125), skip='Y')
for x in (12.29, 13.27):
    box(x, Y1 - 0.42, FL, x + 0.04, Y1 - 0.02, FL + 0.72, WOOD, (120, 92, 70))
m.solid((12.25, Y1 - 0.45, FL), (13.35, Y1, FL + 0.76))
box(12.35, Y1 - 0.03, FL + 0.95, 13.15, Y1, FL + 1.85, WOOD, (100, 72, 50), skip='Y')
m.face([(12.4, Y1 - 0.031, FL + 1.0), (13.1, Y1 - 0.031, FL + 1.0), (13.1, Y1 - 0.031, FL + 1.8), (12.4, Y1 - 0.031, FL + 1.8)],
       (0, -1, 0), STEEL, (175, 200, 210), 3.0)
for x, z in [(12.3, z) for z in (1.05, 1.3, 1.55, 1.8)] + [(13.2, z) for z in (1.05, 1.3, 1.55, 1.8)]:
    rod((x, Y1 - 0.005, FL + z), (x, Y1 - 0.06, FL + z), 0.03, (255, 240, 190), 6, texture=WHITE)
for x, c in ((12.4, (200, 70, 80)), (12.52, (230, 200, 170)), (12.64, (90, 90, 120))):
    rod((x, Y1 - 0.2, FL + 0.76), (x, Y1 - 0.2, FL + 0.87), 0.028, c, 8, texture=WHITE)
# the shelf of hats over the rail
box(X1 - 0.3, 43.45, FL + 1.75, X1, 45.55, FL + 1.78, WOOD, (150, 115, 85), skip='X')


def hat(y, crown, brim, height, colour, band=None):
    z = FL + 1.78
    rod((X1 - 0.16, y, z), (X1 - 0.16, y, z + 0.015), brim, colour, 12, texture=WHITE)
    rod((X1 - 0.16, y, z + 0.015), (X1 - 0.16, y, z + height), crown, colour, 10, texture=WHITE, end=crown * 0.85)
    if band:
        rod((X1 - 0.16, y, z + 0.02), (X1 - 0.16, y, z + 0.055), crown + 0.004, band, 10, False, texture=WHITE)


hat(43.7, 0.09, 0.135, 0.24, (36, 34, 40), (150, 40, 40))       # a high black hat
hat(44.15, 0.1, 0.19, 0.13, (176, 132, 80), (80, 50, 30))       # a cowboy hat
hat(44.6, 0.09, 0.12, 0.1, (60, 110, 80))
hat(45.05, 0.09, 0.095, 0.2, (232, 232, 224))                   # the hat of a cook, with its soft top
rod((X1 - 0.16, 45.05, FL + 1.97), (X1 - 0.16, 45.05, FL + 2.09), 0.095, (240, 240, 232), 10, texture=WHITE, end=0.14)
hat(45.42, 0.08, 0.1, 0.09, (190, 50, 40))
# mats against the echo on the two walls of the studio that had nothing, a clock for the minutes on air
def mats(axis, at, facing, starts, z=FL + 1.0):
    for i, start in enumerate(starts):
        colour = (60, 56, 84) if i % 2 else (44, 42, 60)
        for k in range(5):   # ridges of foam, one beside the other, in two shades so that one sees them
            a = start + 0.16 * k
            d = 0.045 if k % 2 == 0 else 0.025
            shade = colour if k % 2 == 0 else tuple(c * 2 // 3 for c in colour)
            lo, hi = sorted((at, at + facing * d))
            if axis == 0:
                box(lo, a, z, hi, a + 0.16, z + 1.2, WHITE, shade, skip='x' if facing > 0 else 'X')
            else:
                box(a, lo, z, a + 0.16, hi, z + 1.2, WHITE, shade, skip='y' if facing > 0 else 'Y')


mats(0, X0, 1, (37.3, 38.35, 41.25))
mats(1, HALL[0], -1, (2.0, 3.05, 4.1))
CLOCK = (X0, 40.05, FL + 2.35)
rod(CLOCK, (X0 + 0.05, CLOCK[1], CLOCK[2]), 0.2, DARK, 14, texture=WHITE)
rod((X0 + 0.05, CLOCK[1], CLOCK[2]), (X0 + 0.056, CLOCK[1], CLOCK[2]), 0.175, (236, 234, 224), 14, texture=WHITE)
rod((X0 + 0.062, CLOCK[1], CLOCK[2]), (X0 + 0.062, CLOCK[1], CLOCK[2] + 0.14), 0.007, (20, 20, 20), 4, False, texture=WHITE)
rod((X0 + 0.062, CLOCK[1], CLOCK[2]), (X0 + 0.062, CLOCK[1] + 0.09, CLOCK[2] - 0.05), 0.01, (20, 20, 20), 4, False, texture=WHITE)
# the name of the station on the glass over the doors, so that people see from the road what is here
box(MID - 0.6, FRONT, MAIN_TOP + 0.01, MID + 0.6, FRONT + 0.04, FL + 2.66, STEEL, (110, 112, 118), skip='y')
sign(m, 'logo', (MID, FRONT + 0.045, (MAIN_TOP + 0.01 + FL + 2.66) / 2), (0, 1, 0), 0.88, 0.275, sheet=2)
SEATS = {'presenter': (3.65, 37.62), 'guest': (4.55, 37.62), 'technician': (CX0 + 1.5, 38.62), 'makeup': (12.65, 45.33)}
for x, y in SEATS.values():
    w = 0.22 if y == SEATS['technician'][1] else 0.27
    m.solid((x - w, y - w, FL), (x + w, y + w, FL + 1.02))
m.make()
board.mesh.make()

# ============================================================================================================ furniture of the game
b_rows = b.rows


def put(number, x, y, look=None, z=FL, front=None, collide=True):
    """A model of the game with the middle of its footprint at (x, y). look: where its front shall look. front: the front of the model."""
    thing = p.add(number, (x, y, z))
    angle = 0.0
    if look is not None:
        angle = math.degrees(math.atan2(look[1], look[0]) - math.atan2(front[1], front[0]))
    v = np.vstack([q.v for q in thing.parts])
    turned = v @ sets.turn(angle)
    low, high = turned.min(0), turned.max(0)
    mid = (low + high) / 2
    thing.position = p.world((x - mid[0], y - mid[1], z - low[2]))[0]
    thing.rows = sets.turn(angle) @ b_rows
    return thing


CHAIR_FRONT, COUCH_FRONT = (0, 1), (0, -1)
put(1806, *SEATS['presenter'], look=(0, 1), front=CHAIR_FRONT)
put(1806, *SEATS['guest'], look=(0, 1), front=CHAIR_FRONT)
put(1806, *SEATS['technician'], look=(0, -1), front=CHAIR_FRONT)
put(1806, *SEATS['makeup'], look=(0, 1), front=CHAIR_FRONT)
put(1766, X0 + 0.5, 44.85, look=(1, 0), front=COUCH_FRONT)
put(1808, 10.75, Y1 - 0.26)                      # the water cooler
# the rail with costumes
put(2372, X1 - 0.36, 44.3)
for i, (number, y) in enumerate(((2374, 43.65), (2704, 43.98), (2704, 44.35), (2705, 44.72), (2374, 45.02))):
    name = {2704: 'cj_hoodie_3', 2705: 'cj_hoodie_04'}.get(number)
    if number in (2704, 2705):
        put(number, X1 - 0.36, y, look=(-1, 0), front=(0, -1), z=FL + 0.28)
    else:
        put(number, X1 - 0.36, y, look=(0, 1), front=(0, -1), z=FL + 0.14)
put(2194, 4.5, Y1 - 0.22)          # a plant by the door

# the two reels of the tape machine
for i, (x, y, z) in enumerate(REELS):
    s = sets.Set(p, 'reel', (0, 0, 0), -90, 20 + i)
    reel = s.mesh
    for k in range(12):
        a0, a1 = 2 * math.pi * k / 12, 2 * math.pi * (k + 1) / 12
        for r0, r1, colour in ((0.035, 0.085, (70, 48, 34)), (0.085, 0.15, (190, 192, 198) if k % 4 < 2 else (52, 52, 58))):
            q = [(r0 * math.cos(a0), 0, r0 * math.sin(a0)), (r1 * math.cos(a0), 0, r1 * math.sin(a0)),
                 (r1 * math.cos(a1), 0, r1 * math.sin(a1)), (r0 * math.cos(a1), 0, r0 * math.sin(a1))]
            reel.face(q, (0, -1, 0), WHITE, colour, light=1.0)
    rod((0, 0, 0), (0, -0.02, 0), 0.035, (210, 212, 216), 8, mesh=reel)
    part = reel.part()
    thing = p.make([part], (x, y - 0.012, z))
    moving.turn(p, thing, 'y', 120 if i == 0 else 160, hours=(9, 18))

# ---------------------------------------------------------------------------------------------------------------- glass
pane = sets.Set(p, 'glass', (0, 0, 0), -90, 30)
g = pane.mesh
glass = sets.glass(p, 'ar_tvglass')
for a, c in SIDES:
    g.face([(a, 46.52, FL + 0.1), (c, 46.52, FL + 0.1), (c, 46.52, MAIN_TOP), (a, 46.52, MAIN_TOP)], (0, 1, 0), glass, fit=True)
    g.solid((a, 46.5, FL), (c, 46.54, MAIN_TOP))
g.face([(SIDES[0][0], 46.52, TRANSOM[0]), (SIDES[1][1], 46.52, TRANSOM[0]), (SIDES[1][1], 46.52, TRANSOM[1]),
        (SIDES[0][0], 46.52, TRANSOM[1])], (0, 1, 0), glass, fit=True)
g.solid((SIDES[0][0], 46.5, TRANSOM[0]), (SIDES[1][1], 46.54, TRANSOM[1]))
xg = (GLASS_W[0] + GLASS_W[1]) / 2
g.face([(xg, WINDOW[0], WINDOW[2]), (xg, WINDOW[1], WINDOW[2]), (xg, WINDOW[1], WINDOW[3]), (xg, WINDOW[0], WINDOW[3])], (1, 0, 0), glass, fit=True)
g.solid((xg - 0.02, WINDOW[0], WINDOW[2]), (xg + 0.02, WINDOW[1], WINDOW[3]))
g.make(glass=True)

# ---------------------------------------------------------------------------------------------------------------- doors
for x, degrees in ((MAIN_HOLES[0][0] - 0.03, 0), (MAIN_HOLES[1][1] + 0.03, 180)):
    p.door('shop', (x, (Y1 + FRONT) / 2, FL), degrees, (-90, 90))
# hinge at the start of each opening or at its end, so that the open leaf lies where nothing stands
p.door('office', (ROOM_DOORS['studio'] + 0.89 + 0.03, (HALL[0] + HALL[1]) / 2, FL), 180)
p.door('office', (ROOM_DOORS['control'] + 0.89 + 0.03, (HALL[0] + HALL[1]) / 2, FL), 180)
p.door('steel', (ROOM_DOORS['transmitter'] - 0.03, (HALL[0] + HALL[1]) / 2, FL), 0)

# ---------------------------------------------------------------------------------------------------------------- the building
# The painted doors go, and the solid block of collision where our rooms are.
parts = [q.keep(np.flatnonzero([q.materials[k]['texture'].lower() != 'ws_airportdoors1' for k in q.mat])) for q in b.parts]
solid = cut.collision(b.collision, (X0 - 0.15, Y0 - 0.15, FL - 0.25), (X1 + 0.15, 47.05, CZ + 0.25))
# The side walls of the building end where the hill covers them. We close them down to the floor, inside the hill, so that the
# kit can see that nobody looks into our rooms from the sides.
big = max(parts, key=lambda q: len(q.t))
white = next(k for k, mat in enumerate(big.materials) if mat['texture'].lower() == 'ws_white_wall1')
for x, side in ((13.775, 1), (-13.765, -1)):
    # a little over the edge of the wall, so that there is no seam
    skirt = np.array([(x, 47.0, -7.55), (x, 47.0, -7.75), (x, -16.0, -7.75), (x, -16.0, -1.09), (x, 15.4, -1.09)])
    if np.cross(skirt[1] - skirt[0], skirt[2] - skirt[0])[0] * side < 0:
        skirt = skirt[::-1]
    n = len(skirt)
    faces = [(0, k, k + 1) for k in range(1, n - 1)]
    parts.append(dff.Part(skirt, faces, [0] * len(faces), [big.materials[white]], np.stack([skirt[:, 1] / 15, -skirt[:, 2] / 15], 1),
                          np.tile((float(side), 0, 0), (n, 1)), np.tile(np.array([[120, 120, 116, 255]], np.uint8), (n, 1)),
                          np.tile(np.array([[8, 8, 8, 255]], np.uint8), (n, 1)), flags=big.flags))
p.change_building(parts, solid)
p.opening((MAIN_HOLES[0][0], Y1, FL - 0.03), (MAIN_HOLES[0][1], 47.02, MAIN_TOP))
p.opening((MAIN_HOLES[1][0], Y1, FL - 0.03), (MAIN_HOLES[1][1], 47.02, MAIN_TOP))
for a, c in SIDES:
    p.opening((a, Y1, FL + 0.1), (c, 47.02, MAIN_TOP))
p.opening((SIDES[0][0], Y1, TRANSOM[0]), (SIDES[1][1], 47.02, TRANSOM[1]))


# ---------------------------------------------------------------------------------------------------------------- people
def W(x, y, up=0.0):
    return p.world((x, y, FL + up))[0]


low, high = W(X0, Y0, -0.6), W(X1, FRONT, 3.3)
p.ini = '''[Indoor.TVTowerSF]
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
NameText=Channel 8 Hilltop Television
Sky=4
Windows=1
''' % (*low, *high)

h = life.Home(p)
POINTS = {'street': (6.8, 48.3), 'inside': (6.8, 45.3), 'hallway': (10.2, 44.4), 'west': (6.65, 44.4), 'waiting': (3.0, 46.0),
          'studio': (6.65, 42.0), 'left': (2.75, 39.65), 'behind_l': (2.75, 38.13), 'east': (6.3, 39.65),
          'behind_r': (5.45, 38.13), 'camera2': (5.0, 42.55), 'ctrl': (10.2, 42.0), 'chair': (10.15, 38.2), 'tx': (12.05, 44.4),
          'txin': (12.05, 42.0), 'meters': (12.0, 39.6), 'costume': (11.85, 45.75)}
for name, (x, y) in POINTS.items():
    h.point(name, x, y, FL)
h.link('street', 'inside', 'west', 'studio', 'east', 'behind_r')
h.link('studio', 'camera2')
h.link('east', 'left', 'behind_l')
h.link('inside', 'hallway', 'ctrl', 'chair')
h.link('inside', 'waiting')
h.link('hallway', 'tx', 'txin', 'meters')
h.link('hallway', 'costume')
UP = 0.13
h.spot('present', 'behind_l', SEATS['presenter'], (0, 1), 'at_table', FL, up=UP)
h.spot('interview', 'behind_r', SEATS['guest'], (0, 1), 'sit', FL, up=UP)
h.spot('mix', 'chair', SEATS['technician'], (0, -1), 'at_table', FL, up=UP)
h.spot('makeup', 'costume', SEATS['makeup'], (0, 1), 'sit', FL, up=UP)
h.spot('wait', 'waiting', (X0 + 0.62, 44.85), (1, 0), 'lounge', FL, up=-0.05)
h.spot('letters', 'west', (4.55, 43.75), (0, -1), 'look', FL)
h.spot('film', 'camera2', (CAMERAS[1][0], CAMERAS[1][1] + 0.86), (0, -1), 'stand', FL)
h.spot('meters', 'meters', (12.3, 39.4), (1, 0), 'look', FL)
h.spot('tape', 'ctrl', (8.3, 42.0), (0, 1), 'stand', FL)
h.away(-6.0, 50.5, -7.9)
h.away(27.0, 50.5, -7.9)
h.away_during('TRIA')     # the triathlon runs along the road, about 23 m from the door
h.person(150, 'woman', {8: 'makeup', 10: 'present', 11: 'letters', 12: 'present', 14: 'out'})   # the presenter
h.person(70, 'man', {8: 'meters', 9: 'mix', 12: 'tape', 13: 'mix', 17: 'meters', 18: 'mix', 22: 'out'})  # the technician
h.person(128, 'man', {9: 'wait', 11: 'interview', 12: 'wait', 16: 'out'})                        # the guest, who saw something
h.person(217, 'man', {10: 'film', 14: 'out'})                                                    # the camera man

# ---------------------------------------------------------------------------------------------------------------- checks and pictures
p.street = W(MID, 49.0, 1.0)
p.goals = {name: W(x, y, 0.5) for name, x, y in (
    ('inside the door', MID, 45.4), ('the couch', 3.0, 45.8), ('the pin board', 4.6, 44.0), ('the programme', 8.4, 44.0),
    ('the costume corner', 11.9, 45.2), ('the studio', 6.6, 41.0), ('behind the desk', 2.4, 37.4), ('the pot', 2.8, 40.2),
    ('the control desk', 10.2, 38.6), ('the tape machine', 8.3, 41.9), ('the cabinets', 12.0, 38.6))}
EYES = [W(x, y, 1.65) for x, y in ((MID, 45.4), (3.2, 45.9), (11.8, 44.6), (6.6, 42.2), (2.3, 42.3), (6.9, 39.0), (2.4, 37.6),
                                   (8.3, 41.6), (10.3, 38.8), (12.0, 42.0), (12.1, 39.0), (9.0, 44.3))]

VIEWS = {  # name: (eye, target, fov) in the frame of the building, z over the floor
    'street': ((10.5, 55.0, 2.0), (7.0, 46.5, 1.4), 65),
    'door': ((7.6, 49.6, 1.7), (7.3, 43.0, 1.2), 70),
    'lobby': ((11.0, 46.0, 1.9), (3.0, 43.4, 0.9), 85),
    'board': ((4.6, 45.3, 1.6), (4.6, 43.2, 1.45), 65),
    'couch': ((6.0, 43.7, 1.9), (2.0, 45.6, 0.6), 80),
    'costume': ((9.6, 43.7, 1.9), (13.2, 45.8, 0.9), 80),
    'studio': ((6.9, 42.6, 2.2), (3.0, 37.8, 0.7), 85),
    'desk': ((4.2, 40.6, 1.55), (4.0, 37.0, 1.1), 75),
    'cameras': ((2.0, 37.4, 2.1), (5.0, 41.5, 1.0), 85),
    'pot': ((4.2, 40.6, 1.7), (1.6, 39.9, 0.9), 70),
    'weather': ((5.0, 40.0, 1.5), (6.9, 37.9, 1.1), 70),
    'window': ((10.4, 40.6, 1.6), (4.0, 39.0, 1.0), 85),
    'control': ((10.4, 42.3, 2.0), (8.4, 37.0, 1.1), 80),
    'screens': ((9.2, 39.6, 1.6), (9.2, 36.8, 1.45), 70),
    'tape': ((9.8, 40.8, 1.6), (8.0, 43.0, 1.1), 70),
    'transmitter': ((11.4, 42.6, 1.9), (13.2, 38.0, 0.9), 85),
    'bench': ((12.4, 40.8, 1.8), (11.2, 37.0, 0.9), 80),
}


def shot(name, size=(1600, 1000), things=None):
    e, t, fov = VIEWS[name]
    return scene.picture(things or p.things(), W(e[0], e[1], e[2]), W(t[0], t[1], t[2]), size, fov)


def sheet(images, path, columns=2):
    w, hh = images[0].size
    out = Image.new('RGB', (w * columns, hh * ((len(images) + columns - 1) // columns)))
    for i, im in enumerate(images):
        out.paste(im, (w * (i % columns), hh * (i // columns)))
    out.save(path)


def plan(path):
    top = W(7.6, 41.6, 30)
    a = scene.picture(p.things(), top, W(7.6, 41.61, 0), (1400, 1100), 28, cut=W(0, 0, 2.45)[2])
    c = scene.picture(p.things(), top, W(7.6, 41.61, 0), (1400, 1100), 28, cut=W(0, 0, 1.2)[2], collision=True)
    sheet([a, c], path)


# The check reports sky through the four panes: a view can pass a pane and leave the recess beside the narrow hole that we
# declare for it. front_is_closed() looks again with the whole recess as one hole.
p.explain('slit: the wall is open near (-25', 'views through the glass of the front that leave the recess beside their own pane; '
          'the check of this place with the whole recess as one opening finds nothing')


def front_is_closed():
    whole = {'low': (ENTRY[0], Y1, FL - 0.03), 'high': (ENTRY[1], 47.02, FL + 2.66), 'axis': 1, 'rows': b.rows, 'origin': p.world((0, 0, 0))[0]}
    return checks.holes([p.building] + p.swapped + p.room + p.doors, EYES, p.openings + [whole])


if __name__ == '__main__':
    folder = p.save()
    if 'pictures' not in sys.argv[1:]:
        problems = sets.clashes(p) + p.check(EYES) + h.check() + front_is_closed()
        print('\n'.join(problems) or 'every check passed')
        folder = p.save()
    names = sys.argv[sys.argv.index('only') + 1:] if 'only' in sys.argv else list(VIEWS)
    os.makedirs(os.path.join(folder, 'tmp'), exist_ok=True)
    for name in names:
        shot(name).save(os.path.join(folder, 'tmp', 'v_%s.png' % name))
    sheet([shot(n, (800, 450)) for n in ('studio', 'control', 'lobby', 'door')], os.path.join(folder, 'progress.png'))
    plan(os.path.join(folder, 'plan.png'))
