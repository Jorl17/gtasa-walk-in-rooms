"""The Marina Courier: the printing house and newsroom of a small neighbourhood newspaper in Los Santos.

The building is the long two-storey wing of gaz11_law in Marina. Its painted front door, its painted back door and the painted
windows from the stone block to the fifth window of the upper row are real. The rest of the wing belongs to other tenants and
stays as it is. Downstairs are the press hall (west) and the front office with the counter for small ads (east), and a stair
along the east wall. Upstairs are the composing room, the newsroom and the glass box of the editor. People cannot go into the
dark room, which has a locked shutter. Shelves of paper stand on the walls of the store room and the archive.

Everything is in the frame of the building, which is not turned: +y is the street (north), +x is east."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import cut
import life
import moving
import music
import pictures
import scene
import sets
import stairs
from place import Place

p = Place('MarinaCourier', 'gaz11_law', (743, -1429), 100000)
B = p.building
TMP = os.path.join(HERE, '..', 'out', p.name, 'tmp')
os.makedirs(TMP, exist_ok=True)


def local(x, y, z):
    return p.world((x, y, z))[0]


# ---------------------------------------------------------------------------------------------------- the measures
F, C0, F1, C1 = -4.05, -0.70, -0.40, 2.25        # floor, ceiling, upper floor, upper ceiling. The pavement is at -4.2.
X0, X1 = -14.30, 4.05                            # inner faces of the west and east walls
YN, YS, YS1 = 10.20, -0.02, -2.06                # inner faces: street, back downstairs, back upstairs (it stands out)
OUT_N, OUT_S, OUT_S1 = 10.48, -0.30, -2.34       # the outer faces of the building
PRESS = -7.20                                    # the wall between the press hall and the office, and upstairs
T = 0.15
DOOR_HIGH = F + 2.07
PORCH = (-5.93, -2.33)                           # the recess of the painted doors
FRONT_Y, BACK_Y = 9.68, 0.23                     # the screens in the two recesses, 12 cm thick
FRONT_DOOR = (-5.05, -3.21)                      # the opening for the two leaves
BACK_DOOR = (-4.57, -3.68)
BACK_F = -3.83                                   # the step of the back door, 37 cm above the alley in two steps
CEIL_PORCH = -1.22

# The stair goes along the east wall, from its foot near the street up towards the back.
STEPS, TREAD = 22, 0.27
RISE = (F1 - F) / STEPS
SX0, SX1 = 2.93, X1
FOOT = 8.90
TOP = FOOT - (STEPS - 1) * TREAD
WELL = (SX0 - 0.09, TOP, 8.55)                   # x from here to the wall, y from the top to here

# The painted windows: middle x, and each kind (width, sill, height) in the frame of the building.
STORE_X, STORE_Y = -2.70, 2.45                   # the west and north faces of the store room behind the counter
DARK_Y = 2.20                                    # the north face of the wall of the dark room upstairs
ARCHIVE_Y = 0.30                                 # the north face of the wall of the archive upstairs

LOW_X, HIGH_X = (-12.075, -8.445, -1.195, 2.43), (-12.115, -8.53, -4.95, -1.375, 2.205)
LOW_W, LOW_Z = 1.51, (-2.52, -1.44)
HIGH_W, HIGH_Z = 1.87, (0.79, 1.90)

# ---------------------------------------------------------------------------------------------------- textures
for name, archive in (('whiteceil_int', 'svvgmid'), ('cj_wood5', 'cj_office')):
    p.texture(name, like=(archive, name))
for name in ('cj_white_wall2', 'ws_stationfloor', 'mp_apt1_woodpanel', 'mp_motel_carpet1', 'tiletop', 'cj_wood1',
             'metalic_64', 'gun_ceiling3'):
    p.texture(name, like=(sets.TEXTURES[name], name))

WHITE, WOOD, DARKWOOD, STEEL, CARPET = 'cj_white_wall2', 'cj_wood1', 'cj_wood5', 'metalic_64', 'mp_motel_carpet1'
INK, PAPER_C = (38, 36, 40), (226, 220, 204)


# ---- everything on paper is on two textures of 1024 x 1024: the front pages, and all the rest
FRONT, TOMORROW = (256, 336), (192, 264)     # the size of one page in its texture


class Pen:
    """Draw a page at twice its size from coordinates of the small size. We scale the large page down, so that it stays sharp."""

    def __init__(self, image):
        self.d = ImageDraw.Draw(image)

    def line(self, xy, fill, width=1):
        self.d.line([2 * v for v in xy], fill=fill, width=2 * width)

    def rectangle(self, xy, fill=None, outline=None, width=1):
        self.d.rectangle([2 * v for v in xy], fill=fill, outline=outline, width=2 * width)

    def textlength(self, text, font):
        return self.d.textlength(text, font=font)

    def text(self, xy, text, font, fill, anchor):
        self.d.text((2 * xy[0], 2 * xy[1]), text, font=font.font_variant(size=2 * font.size), fill=fill, anchor=anchor)


def font(size, bold=True, serif=True):
    name = {(True, True): 'timesbd.ttf', (False, True): 'times.ttf', (True, False): 'arialbd.ttf', (False, False): 'arial.ttf'}
    return ImageFont.truetype(name[(bold, serif)], size)


def fitted(d, x, y, text, width, size, fill=INK, serif=True, anchor='mm'):
    while d.textlength(text, font=font(size, True, serif)) > width:
        size -= 1
    d.text((x, y), text, font=font(size, True, serif), fill=fill, anchor=anchor)


def city_photo(name, eye, target):
    path = os.path.join(TMP, '%s_%d_%d_%d.png' % (name, *eye))    # one file for each point of view
    if not os.path.exists(path):
        pictures.photo(eye, target, (400, 250), radius=220, fov=60).save(path)
    im = Image.open(path).convert('L')
    return Image.fromarray(np.clip(np.asarray(im, float) * 1.05 + 8, 0, 255).astype(np.uint8)).convert('RGB')


NEWS = (  # one front page for each year: headline, second story, the photo from the city
    ('1984', 'PIER LIGHTS BACK ON', 'Seven years in the dark', ((250, -1880, 16), (370, -1960, 8))),
    ('1985', 'BUS DOG RIDES ALL SUMMER', 'He gets off at the beach', ((760, -1390, 22), (830, -1330, 14))),
    ('1986', 'MARKET HALL REOPENS', 'Fish stall is first in', ((950, -1350, 40), (1050, -1420, 14))),
    ('1987', 'HILL SLIDES ON TENNIS COURT', 'Nobody was playing', ((200, -1250, 90), (320, -1150, 70))),
    ('1988', 'SCHOOL BAND MARCHES IN RAIN', 'Parade goes on anyway', ((1180, -1180, 45), (1300, -1100, 30))),
    ('1989', 'CITY PLANTS 400 PALMS', 'Along five streets', ((250, -1700, 10), (330, -1780, 12))),
    ('1990', 'LIBRARY STAYS OPEN LATE', 'Lamp fund reaches $900', ((1420, -1650, 40), (1480, -1750, 20))),
    ('1991', 'RAMP WAITS FOR ITS ROAD', 'Work resumes in spring', ((1620, -1360, 32), (1620, -1440, 20))),
    ('1992', 'COUNCIL TO STUDY PARKING', 'Traders want spaces', ((640, -1340, 30), (730, -1430, 14))),
)


def front_page(number):
    year, head, second, view = NEWS[number]
    page = Image.new('RGB', (400, 540), PAPER_C)
    d = Pen(page)
    fitted(d, 100, 20, 'The Marina Courier', 188, 30)
    d.line((8, 37, 192, 37), fill=INK, width=2)
    d.text((8, 45), 'MARINA, LOS SANTOS', font=font(9), fill=INK, anchor='lm')
    d.text((192, 45), '%s  -  25c' % year, font=font(9), fill=INK, anchor='rm')
    d.line((8, 52, 192, 52), fill=INK, width=1)
    words = head.split()
    half = max(range(1, len(words)), key=lambda k: -abs(len(' '.join(words[:k])) - len(' '.join(words[k:]))))
    fitted(d, 100, 68, ' '.join(words[:half]), 186, 22, serif=False)
    fitted(d, 100, 90, ' '.join(words[half:]), 186, 22, serif=False)
    page.paste(city_photo('news%s' % year, *view).resize((368, 200), Image.LANCZOS), (16, 206))
    fitted(d, 8, 214, second, 118, 13, anchor='lm')
    for x0, x1, y0 in ((8, 96, 226), (104, 192, 226), (134, 192, 210)):
        for k, y in enumerate(range(y0, 262 if x0 != 134 else 224, 6)):
            d.line((x0, y, x1 - (19 if k % 5 == 4 else 0), y), fill=(130, 124, 112), width=2)
    return page


def tomorrow_page(title, number, empty=False):
    """A page of tomorrow as it is pinned up: ruled columns, a headline written in pencil, one of them still empty."""
    page = Image.new('RGB', (256, 352), (238, 235, 224))
    d = Pen(page)
    d.rectangle((0, 0, 127, 175), outline=(150, 145, 135), width=2)
    d.text((8, 10), 'PAGE %d' % number, font=font(12, serif=False), fill=(40, 60, 140), anchor='lm')
    if empty:
        for y in range(30, 165, 14):
            d.line((10, y, 118, y), fill=(196, 206, 222), width=1)
        d.text((64, 80), '?', font=ImageFont.truetype('segoepr.ttf', 64), fill=(180, 45, 40), anchor='mm')
        fitted(d, 64, 142, 'by 6 o\'clock!', 112, 18, fill=(180, 45, 40))
        return page
    fitted(d, 64, 30, title, 114, 18, serif=False)
    rng = np.random.default_rng(number)
    box = (8, 44, 120 if number % 2 else 72, 92)
    d.rectangle(box, fill=(176, 172, 162), outline=INK)
    d.line((box[0], box[1], box[2], box[3]), fill=INK)
    d.line((box[0], box[3], box[2], box[1]), fill=INK)
    for x0 in (8, 48, 88):
        for y in range(44 if x0 + 32 > box[2] and not number % 2 else 98, 168, 6):
            d.line((x0, y, x0 + 32 - int(rng.integers(0, 8)), y), fill=(120, 116, 110), width=2)
    return page


def draw_paper():
    art = Image.new('RGB', (1024, 1024), PAPER_C)
    d = ImageDraw.Draw(art)
    titles = ('CITY HALL', 'THE BEACH', 'SPORTS', 'POLICE LOG', 'SMALL ADS', 'WEATHER', 'THE PIER', '')
    for k, title in enumerate(titles):                   # 0..527 high: the pages of tomorrow
        art.paste(tomorrow_page(title, k + 1, empty=k == 6).resize(TOMORROW, Image.LANCZOS),
                  (TOMORROW[0] * (k % 5), TOMORROW[1] * (k // 5)))
    # 720..1023: the board of the small ads
    d.rectangle((0, 720, 399, 1023), fill=(34, 52, 44), outline=(150, 110, 70), width=8)
    fitted(d, 200, 752, 'SMALL ADS', 360, 40, fill=(240, 236, 220))
    for k, (what, price) in enumerate((('per word', '10c'), ('with a box around it', '$2'), ('lost dog or cat', 'FREE'),
                                       ('birthdays', '$3'), ('a photo of your car', '$5'))):
        y = 796 + 34 * k
        d.text((24, y), what, font=font(24, False), fill=(235, 232, 215), anchor='lm')
        d.text((376, y), price, font=font(24), fill=(240, 205, 110), anchor='rm')
    d.line((24, 968, 376, 968), fill=(235, 232, 215), width=1)
    fitted(d, 200, 992, 'In by noon, in print tomorrow', 350, 24, fill=(235, 232, 215))
    # signs of the house
    d.rectangle((400, 816, 655, 879), fill=(244, 240, 226), outline=INK, width=3)
    fitted(d, 528, 848, 'PRESS HALL - STAFF', 236, 26, serif=False)
    d.rectangle((656, 816, 911, 879), fill=(244, 240, 226), outline=INK, width=3)
    fitted(d, 784, 848, 'NEWSROOM UPSTAIRS', 236, 26, serif=False)
    d.rectangle((400, 884, 655, 947), fill=(244, 240, 226), outline=INK, width=3)
    fitted(d, 528, 916, 'EDITOR', 236, 34)
    note = (248, 224, 110)                               # a note by hand beside the computer
    d.rectangle((912, 816, 1023, 927), fill=note)
    for k, line in enumerate(('SAVE.', 'THEN SAVE', 'AGAIN.')):
        fitted(d, 968, 840 + 30 * k, line, 100, 20, serif=False)
    # a page of typewriting
    d.rectangle((656, 884, 783, 1023), fill=(244, 242, 232))
    for k, y in enumerate(range(900, 1010, 9)):
        d.line((668, y, 772 - (34 if k % 4 == 3 else 0), y), fill=(70, 66, 62), width=2)
    # a sheet of the small ads that people fill in
    d.rectangle((784, 884, 911, 1023), fill=(250, 214, 190))
    fitted(d, 848, 898, 'YOUR AD', 116, 18, serif=False)
    for k in range(5):
        for x in range(6):
            d.rectangle((792 + 19 * x, 914 + 20 * k, 807 + 19 * x, 929 + 20 * k), outline=(150, 70, 50))
    # plain paper for the edges of the stacks
    for y in range(932, 1024, 5):
        d.line((916, y, 1023, y), fill=(176, 170, 156), width=2)
    return art


p.texture('ar_mc_paper', draw_paper())


def draw_pages():
    art = Image.new('RGB', (1024, 1024), PAPER_C)
    for k in range(9):
        art.paste(front_page(k).resize(FRONT, Image.LANCZOS), (FRONT[0] * (k % 4), FRONT[1] * (k // 4)))
    return art


p.texture('ar_mc_pages', draw_pages())


# the name over the door has a texture of its own, for a board of 3.2 x 0.47 m
name_art = Image.new('RGB', (1024, 128), (30, 40, 62))
draw = ImageDraw.Draw(name_art)
draw.rectangle((0, 0, 1023, 127), outline=(196, 166, 100), width=8)
fitted(draw, 512, 64, 'THE MARINA COURIER', 980, 92, fill=(240, 232, 208))
p.texture('ar_mc_name', name_art)


class Region(list):
    """The corners of a picture in one of the textures, from the lower left in a ring."""

    texture = 'ar_mc_paper'


def uv(x0, y0, x1, y1, texture='ar_mc_paper'):
    region = Region((x / 1024, y / 1024) for x, y in ((x0, y1), (x1, y1), (x1, y0), (x0, y0)))
    region.texture = texture
    return region


FRONT_AT = [(FRONT[0] * (k % 4), FRONT[1] * (k // 4)) for k in range(9)]
FRONT_UV = [uv(x + 1, y + 1, x + FRONT[0] - 1, y + FRONT[1] - 1, 'ar_mc_pages') for x, y in FRONT_AT]
# only the photo of each front page
PHOTO_UV = [uv(x + 11, y + 128, x + FRONT[0] - 11, y + 251, 'ar_mc_pages') for x, y in FRONT_AT]
TOMORROW_UV = [uv(x, y, x + TOMORROW[0], y + TOMORROW[1]) for x, y in ((TOMORROW[0] * (k % 5), TOMORROW[1] * (k // 5)) for k in range(8))]
ADS_UV = uv(0, 720, 400, 1024)
NAME_UV = Region([(0, 1), (1, 1), (1, 0), (0, 0)])
NAME_UV.texture = 'ar_mc_name'
STAFF_UV, UP_UV, EDITOR_UV = uv(400, 816, 656, 880), uv(656, 816, 912, 880), uv(400, 884, 656, 948)
NOTE_UV, TYPED_UV, FORM_UV, EDGE_UV = uv(912, 816, 1024, 928), uv(656, 884, 784, 1024), uv(784, 884, 912, 1024), uv(916, 932, 1024, 1024)


def state_picture(low, high, size):
    path = os.path.join(TMP, 'state_%d_%d.png' % size)
    if not os.path.exists(path):
        pictures.state_map(low, high, size).save(path)
    return Image.open(path).convert('RGB')


p.texture('ar_mc_map', state_picture((60, -2300), (2940, -700), (1024, 569)).resize((1024, 512), Image.LANCZOS))


def coffee_stain():
    """A stain on the carpet in the form of the state: the land of the map of the game, in brown, with the dried rim of coffee."""
    whole = np.asarray(state_picture((-3000, -3000), (3000, 3000), (256, 256)), float)
    land = np.abs(whole - (115, 137, 172)).sum(2) > 30
    carpet = pictures.crop(sets.TEXTURES[CARPET], CARPET, size=(128, 128)).convert('RGB')
    ground = Image.new('RGB', (256, 256))
    for x in (0, 128):
        for y in (0, 128):
            ground.paste(carpet, (x, y))
    mask = Image.fromarray((land * 255).astype(np.uint8)).resize((216, 216), Image.LANCZOS)
    full = Image.new('L', (256, 256), 0)
    full.paste(mask, (20, 20))
    inside = np.asarray(full) > 110
    shrunk = inside.copy()
    for axis in (0, 1):
        for step in (-3, 3):
            shrunk &= np.roll(inside, step, axis)
    a = np.asarray(ground, float).copy()
    a[inside] = a[inside] * 0.62 + np.array((110, 66, 34)) * 0.38
    a[inside & ~shrunk] = a[inside & ~shrunk] * 0.35 + np.array((62, 32, 18)) * 0.65
    for x, y, r in ((232, 208, 7), (214, 232, 4), (30, 238, 5)):     # drops beside it
        yy, xx = np.mgrid[0:256, 0:256]
        a[(xx - x) ** 2 + (yy - y) ** 2 < r * r] = (120, 78, 44)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


p.texture('ar_mc_stain', coffee_stain(), plain=True)


def boards():
    """Floor boards without knots, 4 x 4 m: 25 rows of boards that differ a little in tone, with their ends at random places."""
    rng = np.random.default_rng(5)
    a = np.zeros((512, 512, 3))
    edges = np.linspace(0, 512, 26).astype(int)
    for x0, x1 in zip(edges, edges[1:]):
        y, shift = 0, int(rng.integers(512))
        while y < 512:
            long = min(int(rng.integers(120, 260)), 512 - y)
            rows = (np.arange(y, y + long) + shift) % 512
            a[rows, x0:x1] = np.array((150, 108, 74)) * rng.uniform(0.9, 1.08)
            a[rows[0], x0:x1] *= 0.7
            y += long
        a[:, x0] *= 0.7
    grain = np.repeat(rng.normal(0, 3, (32, 512, 1)), 16, axis=0)
    return Image.fromarray((a + grain).clip(0, 255).astype(np.uint8))


BOARDS = 'ar_mc_boards'
p.texture(BOARDS, boards())

# ---------------------------------------------------------------------------------------------------- the building
WINDOWS = []    # (middle x, inner face y, towards the room (+1 or -1), outer face y, width, z0, z1, floor)
for x in LOW_X:
    WINDOWS += [(x, YN, -1, OUT_N, LOW_W, *LOW_Z, F), (x, YS, 1, OUT_S, LOW_W, *LOW_Z, F)]
for x in HIGH_X:
    WINDOWS += [(x, YN, -1, OUT_N, HIGH_W, *HIGH_Z, F1), (x, YS1, 1, OUT_S1, HIGH_W, *HIGH_Z, F1)]

# What we take out of the building: the two rooms, the holes of the windows and the painted doors.
CUTS = [((X0, YS, -4.10), (X1, YN, -0.67)), ((X0, YS1, -0.65), (X1, YN, 2.28)),
        ((PORCH[0] - 0.002, 9.60, -4.25), (PORCH[1] + 0.002, 9.90, CEIL_PORCH - 0.01)),
        ((PORCH[0] + 0.01, 0.10, -4.10), (PORCH[1] - 0.01, 0.35, CEIL_PORCH - 0.01))]
HOLES = []
for x, inner, into, outer, w, z0, z1, _ in WINDOWS:
    a, b = sorted((inner, outer + (0.1 if into < 0 else -0.1)))
    HOLES.append(((x - w / 2, a - 0.02, z0), (x + w / 2, b + 0.02, z1)))
parts = []
for q in B.parts:
    for low, high in CUTS + HOLES:
        q = cut.part(q, low, high)
    parts.append(q)
solid = cut.collision(B.collision, (X0, YS, -4.30), (X1, YN, -0.67))
solid = cut.collision(solid, (X0, YS1, -0.69), (X1, YN, 2.28))
for low, high in HOLES:
    solid = cut.collision(solid, low, high)
solid = cut.collision(solid, (PORCH[0], 9.60, -4.15), (PORCH[1], 10.75, CEIL_PORCH - 0.05))
solid = cut.collision(solid, (PORCH[0], -0.75, -4.00), (PORCH[1], 0.50, CEIL_PORCH - 0.05))
p.change_building(parts, solid)

# ---------------------------------------------------------------------------------------------------- our shell
frame = sets.Set(p, 'shell', (0, 0, 0), -90, 1)   # facing -90: the frame of the set is the frame of the building


def model(m, name):
    return p.make([m.part()], (0, 0, 0), m.collision, rows=B.rows, name=name)


def rects(u0, u1, v0, v1, holes):
    """The rectangle without the holes, as rectangles."""
    us = sorted({u0, u1, *(min(max(q, u0), u1) for h in holes for q in h[:2])})
    vs = sorted({v0, v1, *(min(max(q, v0), v1) for h in holes for q in h[2:])})
    for a, b in zip(us, us[1:]):
        for c, d in zip(vs, vs[1:]):
            if not any(h[0] < (a + b) / 2 < h[1] and h[2] < (c + d) / 2 < h[3] for h in holes):
                yield a, b, c, d


def wall(m, axis, at, facing, u0, u1, z0, z1, texture, holes=(), tile=2.0, deep=0.12, colour=(255, 255, 255), v=None):
    """An upright wall face at `at` along `axis`, seen towards facing (+1 or -1), solid behind.
    v: (bottom, top) of one repeat of the texture, for walls with a skirting."""
    for a, b, c, d in rects(u0, u1, z0, z1, holes):
        ring = [(a, c), (b, c), (b, d), (a, d)]
        pts = [(at, u, z) if axis == 0 else (u, at, z) for u, z in ring]
        normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
        if v:
            right = facing if axis == 0 else -facing
            m.face(pts, normal, texture, colour, uv=[(right * u / tile, (v[1] - z) / (v[1] - v[0])) for u, z in ring])
        else:
            m.face(pts, normal, texture, colour, tile)
        lo, hi = sorted((at, at - facing * deep))
        if axis == 0:
            m.solid((lo, a, c), (hi, b, d))
        else:
            m.solid((a, lo, c), (b, hi, d))


def wall_back(m, axis, at, facing, u0, u1, z0, z1):
    """The other side of an inner wall, which people in the street see through the windows. `facing` is that of the wall."""
    a = at - facing * 0.02
    pts = [(a, u, z) if axis == 0 else (u, a, z) for u, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))]
    m.face(pts, (-facing, 0, 0) if axis == 0 else (0, -facing, 0), WHITE, (150, 138, 120), 2.6)


def flat(m, x0, x1, y0, y1, z, up, texture, tile=2.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, up), texture, colour, tile)


def floor(m, x0, x1, y0, y1, z, texture, tile=2.0, colour=(255, 255, 255), thick=0.25, holes=()):
    for a, b, c, d in rects(x0, x1, y0, y1, holes):
        flat(m, a, b, c, d, z, 1, texture, tile, colour)
        m.solid((a, c, z - thick), (b, d, z))


def picture(m, axis, at, facing, u0, u1, z0, z1, region, texture=None):
    """A flat picture on an upright face, seen from facing. u0 < u1 along the wall; it reads the right way."""
    left, right = (u0, u1) if (facing > 0) == (axis == 0) else (u1, u0)
    q = lambda u, z: (at, u, z) if axis == 0 else (u, at, z)
    m.face([q(left, z0), q(right, z0), q(right, z1), q(left, z1)], (facing, 0, 0) if axis == 0 else (0, facing, 0), texture or region.texture,
           uv=region, light=1.0)


def lying(m, x, y, z, w, h, region, turn=0.0):
    """A sheet that lies flat. turn 0: it reads from the south side; degrees counter-clockwise."""
    a = math.radians(turn)
    c, s = math.cos(a), math.sin(a)
    pts = [(x + c * u - s * v, y + s * u + c * v, z) for u, v in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    m.face(pts, (0, 0, 1), region.texture, uv=region)


def paper_edges():
    """The side of a pile of folded newspapers: sheets one on another, each with its own shade and a dark gap under it. The
    lines are thick, so that they stay when the game draws the pile small."""
    rng = np.random.default_rng(21)
    im = Image.new('RGB', (64, 256))
    d = ImageDraw.Draw(im)
    for y in range(0, 256, 16):
        shade = int(rng.integers(196, 236))
        d.rectangle((0, y, 63, y + 15), fill=(shade, shade - 6, shade - 22))
        d.rectangle((0, y + 12, 63, y + 15), fill=(112, 104, 90))
    return im


p.texture('ar_mc_edges', paper_edges(), plain=True)


def stack(t, u, v, z, high, w=0.3, d=0.4, top=None, turn=0.0, colour=(255, 255, 255)):
    """A stack of today's paper. Each pile shows its front page on top."""
    t.face([(u - w / 2, v - d / 2, z + high), (u + w / 2, v - d / 2, z + high), (u + w / 2, v + d / 2, z + high), (u - w / 2, v + d / 2, z + high)],
           (0, 0, 1), (top or FRONT_UV[8]).texture, uv=top or FRONT_UV[8])
    for pts, n in (([(u - w / 2, v - d / 2), (u + w / 2, v - d / 2)], (0, -1, 0)), ([(u + w / 2, v - d / 2), (u + w / 2, v + d / 2)], (1, 0, 0)),
                   ([(u + w / 2, v + d / 2), (u - w / 2, v + d / 2)], (0, 1, 0)), ([(u - w / 2, v + d / 2), (u - w / 2, v - d / 2)], (-1, 0, 0))):
        (ua, va), (ub, vb) = pts
        t.face([(ua, va, z), (ub, vb, z), (ub, vb, z + high), (ua, va, z + high)], n, 'ar_mc_edges', colour, tile=0.4)


def stationery_shelves(m, x0, y, z):
    """Open shelves with paper and ledgers, against a wall that looks north, from x0 to the east, 1.1 m wide."""
    x1, front = x0 + 1.1, y + 0.3
    m.face([(x0, y + 0.012, z), (x1, y + 0.012, z), (x1, y + 0.012, z + 1.9), (x0, y + 0.012, z + 1.9)], (0, 1, 0), DARKWOOD, (176, 160, 150))
    for x in (x0, x1 - 0.04):
        m.box((x, y, z), (x + 0.04, front, z + 1.9), WOOD, (196, 160, 116), skip='yz')
    for k in range(5):
        level = z + 0.06 + 0.46 * k
        m.box((x0 + 0.04, y, level - 0.03), (x1 - 0.04, front, level), WOOD, (196, 160, 116), skip='yxX')
    for k in range(4):      # reams with the front page on top, and ledgers that stand beside them
        level = z + 0.06 + 0.46 * k
        stack(m, x0 + (0.25 if k % 2 else 0.85), y + 0.16, level, 0.12 + 0.05 * (k % 3), w=0.34, d=0.24)
        for i, colour in enumerate(((120, 60, 50), (60, 72, 60), (64, 60, 90), (150, 120, 80))):
            a = x0 + (0.56 if k % 2 else 0.09) + 0.1 * i
            m.box((a, y + 0.04, level), (a + 0.085, front - 0.04, level + 0.28 + 0.03 * ((i + k) % 3)), WHITE, colour, skip='yzxX' if 0 < i < 3 else 'yz')
    m.solid((x0, y, z), (x1, front, z + 1.9))


def shutter(m, x0, y, z, words, name):
    """A steel shutter that is down and locked, with a sign, on a wall that looks north, from x0 over 1.02 m."""
    for k in range(12):
        low = z + 0.17 * k
        m.face([(x0 + 0.06, y + 0.02, low), (x0 + 0.96, y + 0.02, low), (x0 + 0.96, y + 0.045, low + 0.17), (x0 + 0.06, y + 0.045, low + 0.17)],
               (0, 1, 0), STEEL, (132, 136, 142) if k % 2 else (150, 154, 160))
    for a in (x0, x0 + 0.96):
        m.box((a, y, z), (a + 0.06, y + 0.06, z + 2.04), STEEL, (58, 60, 66), skip='yz')
    m.box((x0, y, z + 2.04), (x0 + 1.02, y + 0.09, z + 2.2), STEEL, (96, 100, 106), skip='y')
    m.box((x0 + 0.47, y + 0.045, z + 0.05), (x0 + 0.55, y + 0.09, z + 0.13), STEEL, (188, 150, 70), skip='y')     # the padlock
    board = Image.new('RGB', (256, 128), (236, 226, 196))
    d = ImageDraw.Draw(board)
    d.rectangle((3, 3, 252, 124), outline=(150, 30, 24), width=6)
    for line, height, size in zip(words, (44, 90), (38, 28)):
        fitted(d, 128, height, line, 232, size, (150, 30, 24) if size > 30 else INK, serif=False)
    p.texture(name, board)
    picture(m, 1, y + 0.055, 1, x0 + 0.15, x0 + 0.87, z + 1.2, z + 1.56, [(0, 1), (1, 1), (1, 0), (0, 0)], texture=name)


# ---- downstairs
g = sets.Mesh(frame)
floor(g, X0, PRESS, YS, YN, F, 'ws_stationfloor', 2.2, (150, 146, 140))
floor(g, PRESS, X1, YS, FRONT_Y, F, BOARDS, 4.0, (210, 190, 170))
floor(g, PRESS, PORCH[0], FRONT_Y, YN, F, BOARDS, 4.0, (210, 190, 170))
floor(g, PORCH[1], X1, FRONT_Y, YN, F, BOARDS, 4.0, (210, 190, 170))
# The ceiling, open where the stair goes up.
for a, b, c, d in rects(X0, X1, YS, YN, [(WELL[0], X1, WELL[1], WELL[2])]):
    flat(g, a, b, c, d, C0, -1, 'whiteceil_int', 2.0, (228, 222, 208))
front_holes = [(x - LOW_W / 2, x + LOW_W / 2, *LOW_Z) for x in LOW_X]
PANELS = 'mp_apt1_woodpanel'


def office_wall(axis, at, facing, u0, u1, holes=(), deep=0.12):
    """The walls of the front office: dark wooden panels up to 1.2 m, plaster in the colour of old paper above."""
    wall(g, axis, at, facing, u0, u1, F, F + 2.3, PANELS, holes, tile=2.3, deep=deep, v=(F, F + 2.3))
    wall(g, axis, at, facing, u0, u1, F + 2.3, C0, WHITE, holes, deep=deep, colour=(187, 168, 133))


def brick_wall(axis, at, facing, u0, u1, holes=(), deep=0.12):
    wall(g, axis, at, facing, u0, u1, F, F + 1.5, WHITE, holes, tile=1.6, deep=deep, colour=(112, 134, 120))
    wall(g, axis, at, facing, u0, u1, F + 1.5, C0, WHITE, holes, tile=1.6, deep=deep, colour=(206, 196, 168))


brick_wall(1, YN, -1, X0, PRESS, front_holes)
brick_wall(1, YS, 1, X0, PRESS, front_holes)
brick_wall(0, X0, 1, YS, YN)
office_wall(1, YN, -1, PRESS, PORCH[0], front_holes)
office_wall(1, YN, -1, PORCH[1], X1, front_holes)
office_wall(1, YS, 1, PRESS, PORCH[0], front_holes)
office_wall(1, YS, 1, PORCH[1], X1, front_holes)
office_wall(0, X1, -1, YS, YN)
# The wall between the press hall and the office: a window to watch the press, and an open doorway.
PEEP = (0.9, 2.9, F + 1.0, F + 2.35)
WAY = (7.0, 8.4, F, F + 2.4)
brick_wall(0, PRESS, -1, YS, YN, [PEEP, WAY], deep=0.07)
office_wall(0, PRESS + T, 1, YS, YN, [PEEP, WAY], deep=0.08)
for u0, u1, z0, z1 in (PEEP, WAY):
    for u, n in ((u0, 1), (u1, -1)):
        g.face([(PRESS, u, z0), (PRESS + T, u, z0), (PRESS + T, u, z1), (PRESS, u, z1)], (0, n, 0), DARKWOOD)
    g.face([(PRESS, u0, z1), (PRESS + T, u0, z1), (PRESS + T, u1, z1), (PRESS, u1, z1)], (0, 0, -1), DARKWOOD)
    if z0 > F:
        g.box((PRESS - 0.04, u0 - 0.04, z0 - 0.05), (PRESS + T + 0.04, u1 + 0.04, z0), DARKWOOD)
for y in (PEEP[0] + 0.66, PEEP[0] + 1.33):
    g.box((PRESS + 0.05, y - 0.02, PEEP[2]), (PRESS + 0.10, y + 0.02, PEEP[3]), DARKWOOD, skip='zZ')
g.solid((PRESS + 0.05, PEEP[0], PEEP[2]), (PRESS + 0.1, PEEP[1], PEEP[3]))

# ---- the two recesses with their doors
recess_parts = sets.Mesh(frame)     # what lies in the recesses, outside the doors, and the name over the door
for y0, faces, base in ((FRONT_Y, -1, F), (BACK_Y, 1, BACK_F)):
    y1 = y0 + 0.12
    inner = YN if faces < 0 else YS
    # the two returns of the wall into the room, seen from the room and from the recess
    lo, hi = min(inner, y0), max(inner, y1)
    thick = 0.16
    for x0, side in ((PORCH[0] - thick, 1), (PORCH[1], -1)):
        room, recess = (x0, x0 + thick) if side > 0 else (x0 + thick, x0)
        office_wall(0, room, -side, lo, hi, deep=0.02)
        # the side of the porch, just in front of the building's own, which has no face low down
        porch = (lo, OUT_N - 0.005) if faces < 0 else (OUT_S + 0.005, hi)
        top = CEIL_PORCH + 0.06
        recess_parts.face([(recess + side * 0.02, porch[0], -4.2), (recess + side * 0.02, porch[1], -4.2),
                (recess + side * 0.02, porch[1], top), (recess + side * 0.02, porch[0], top)], (side, 0, 0), WHITE, (205, 200, 190))
        end, out = (hi, 1) if faces > 0 else (lo, -1)
        office_wall(1, end, out, x0, x0 + thick, deep=0.02)
        g.solid((x0, lo, F), (x0 + thick, hi, C0))

# A sill under the back door.
g.box((BACK_DOOR[0], BACK_Y + 0.03, BACK_F), (BACK_DOOR[1], BACK_Y + 0.09, BACK_F + 0.022), STEEL, skip='z')

# The front screen: two glass leaves, a narrow window on each side and one above.
SIDELIGHTS = ((-5.81, -5.17), (-3.09, -2.45))
SIDE_Z, TRANSOM_Z = (F + 0.55, F + 2.07), (F + 2.19, F + 2.66)
screen_holes = [(*FRONT_DOOR, F, DOOR_HIGH), (*FRONT_DOOR, *TRANSOM_Z)] + [(*s, *SIDE_Z) for s in SIDELIGHTS]
FRAME_C = (214, 214, 206)
for a, b, c, d in rects(PORCH[0], PORCH[1], F, C0, screen_holes):
    ring = [(a, c), (b, c), (b, d), (a, d)]
    g.face([(u, FRONT_Y + 0.12, z) for u, z in ring], (0, 1, 0), WHITE, FRAME_C)
    g.face([(u, FRONT_Y, z) for u, z in ring], (0, -1, 0), WHITE, (150, 128, 100))
    g.solid((a, FRONT_Y, c), (b, FRONT_Y + 0.12, d))
for u0, u1, z0, z1 in screen_holes:
    for u, n in ((u0, 1), (u1, -1)):
        g.face([(u, FRONT_Y, z0), (u, FRONT_Y + 0.12, z0), (u, FRONT_Y + 0.12, z1), (u, FRONT_Y, z1)], (n, 0, 0), WHITE, FRAME_C)
    for z, n in ((z0, 1), (z1, -1)):
        if z > F:
            g.face([(u0, FRONT_Y, z), (u1, FRONT_Y, z), (u1, FRONT_Y + 0.12, z), (u0, FRONT_Y + 0.12, z)], (0, 0, n), WHITE, FRAME_C)
flat(g, FRONT_DOOR[0], FRONT_DOOR[1], FRONT_Y, FRONT_Y + 0.12, F, 1, STEEL)
g.solid((FRONT_DOOR[0], FRONT_Y, F - 0.25), (FRONT_DOOR[1], FRONT_Y + 0.12, F))
# the floor of the porch and the riser of the step into the house
recess_parts.face([(PORCH[0], FRONT_Y + 0.12, -4.2), (PORCH[1], FRONT_Y + 0.12, -4.2), (PORCH[1], FRONT_Y + 0.12, F), (PORCH[0], FRONT_Y + 0.12, F)],
       (0, 1, 0), 'tiletop', (170, 165, 160))
flat(recess_parts, PORCH[0], PORCH[1], FRONT_Y + 0.12, OUT_N + 0.02, -4.175, 1, 'tiletop', 1.2, (188, 182, 176))
g.solid((PORCH[0], FRONT_Y + 0.12, -4.4), (PORCH[1], OUT_N + 0.02, -4.19))
flat(recess_parts, PORCH[0], PORCH[1], FRONT_Y + 0.12, OUT_N, CEIL_PORCH - 0.02, -1, WHITE, 2.0, (200, 196, 186))
for x0, x1 in SIDELIGHTS:
    g.box(((x0 + x1) / 2 - 0.015, FRONT_Y + 0.04, SIDE_Z[0]), ((x0 + x1) / 2 + 0.015, FRONT_Y + 0.08, SIDE_Z[1]), WHITE, FRAME_C, skip='zZ')
    for z in (F + 1.06, F + 1.56):
        g.box((x0, FRONT_Y + 0.043, z - 0.015), (x1, FRONT_Y + 0.077, z + 0.015), WHITE, FRAME_C, skip='xX')
for x in (-4.59, -4.13, -3.67):
    g.box((x - 0.015, FRONT_Y + 0.04, TRANSOM_Z[0]), (x + 0.015, FRONT_Y + 0.08, TRANSOM_Z[1]), WHITE, FRAME_C, skip='zZ')

# The back screen: boards painted grey, with a steel door.
back_holes = [(*BACK_DOOR, BACK_F, BACK_F + 2.07)]
for a, b, c, d in rects(PORCH[0], PORCH[1], -4.2, C0, back_holes):
    ring = [(a, c), (b, c), (b, d), (a, d)]
    recess_parts.face([(u, BACK_Y, z) for u, z in ring], (0, -1, 0), WHITE, (118, 118, 114), 2.0)
    g.solid((a, BACK_Y, c), (b, BACK_Y + 0.12, d))
office_wall(1, BACK_Y + 0.12, 1, PORCH[0], PORCH[1], [(*BACK_DOOR, BACK_F, BACK_F + 2.07)], deep=0.02)
for u, n in ((BACK_DOOR[0], 1), (BACK_DOOR[1], -1)):
    g.face([(u, BACK_Y, BACK_F), (u, BACK_Y + 0.12, BACK_F), (u, BACK_Y + 0.12, BACK_F + 2.07), (u, BACK_Y, BACK_F + 2.07)], (n, 0, 0), DARKWOOD)
g.face([(BACK_DOOR[0], BACK_Y, BACK_F + 2.07), (BACK_DOOR[1], BACK_Y, BACK_F + 2.07), (BACK_DOOR[1], BACK_Y + 0.12, BACK_F + 2.07),
        (BACK_DOOR[0], BACK_Y + 0.12, BACK_F + 2.07)], (0, 0, -1), DARKWOOD)
flat(g, BACK_DOOR[0], BACK_DOOR[1], BACK_Y, BACK_Y + 0.12, BACK_F, 1, STEEL)
g.solid((BACK_DOOR[0], BACK_Y, F - 0.2), (BACK_DOOR[1], BACK_Y + 0.12, BACK_F))
# a step inside, half way down to the floor, and the two steps in the alley
g.box((-4.75, BACK_Y + 0.12, F), (-3.50, 0.66, -3.94), 'tiletop', (176, 170, 164), skip='z', solid=True)
for y0, y1, z in ((-0.62, -0.30, -4.02), (-0.30, BACK_Y, BACK_F)):
    g.solid((PORCH[0], y0, -4.2), (PORCH[1], y1, z))
flat(recess_parts, PORCH[0], PORCH[1], -0.03, BACK_Y, BACK_F, 1, 'tiletop', 1.2, (170, 165, 158))
flat(recess_parts, PORCH[0], PORCH[1], -0.30, BACK_Y, CEIL_PORCH - 0.02, -1, WHITE, 2.0, (200, 196, 186))
model(g, 'ar_mc_ground')

# ---- upstairs
u = sets.Mesh(frame)
well = [(WELL[0], X1, WELL[1], WELL[2])]
floor(u, X0, PRESS, YS1, YN, F1, BOARDS, 4.0, (196, 182, 170), thick=0.28)
floor(u, PRESS, X1, YS1, YN, F1, CARPET, 1.8, (205, 190, 180), thick=0.28, holes=well)
flat(u, X0, X1, YS1, YN, C1, -1, 'whiteceil_int', 2.0, (232, 230, 222))
u.solid((X0, YS1, C1), (X1, YN, C1 + 0.1))
high_holes = [(x - HIGH_W / 2, x + HIGH_W / 2, *HIGH_Z) for x in HIGH_X]
NEWSROOM, COMPOSE = (164, 182, 186), (208, 198, 170)
for x0, x1, colour in ((X0, PRESS, COMPOSE), (PRESS + T, X1, NEWSROOM)):
    wall(u, 1, YN, -1, x0, x1, F1, C1, WHITE, high_holes, colour=colour, tile=2.6)
    wall(u, 1, YS1, 1, x0, x1, F1, C1, WHITE, high_holes, colour=colour, tile=2.6)
wall(u, 0, X0, 1, YS1, YN, F1, C1, WHITE, colour=COMPOSE, tile=2.6)
wall(u, 0, X1, -1, YS1, YN, F1, C1, WHITE, colour=NEWSROOM, tile=2.6)
UPWAY = (6.9, 8.4, F1, F1 + 2.2)
wall(u, 0, PRESS, -1, YS1, YN, F1, C1, WHITE, [UPWAY], colour=COMPOSE, deep=0.07, tile=2.6)
wall(u, 0, PRESS + T, 1, YS1, YN, F1, C1, WHITE, [UPWAY], colour=NEWSROOM, deep=0.08, tile=2.6)
for y, n in ((UPWAY[0], 1), (UPWAY[1], -1)):
    u.face([(PRESS, y, F1), (PRESS + T, y, F1), (PRESS + T, y, UPWAY[3]), (PRESS, y, UPWAY[3])], (0, n, 0), DARKWOOD)
u.face([(PRESS, UPWAY[0], UPWAY[3]), (PRESS + T, UPWAY[0], UPWAY[3]), (PRESS + T, UPWAY[1], UPWAY[3]), (PRESS, UPWAY[1], UPWAY[3])],
       (0, 0, -1), DARKWOOD)
# The dark room takes the back third of the composing room, the archive a strip at the back of the newsroom.
for x0, x1, y, colour in ((X0, PRESS, DARK_Y, COMPOSE), (PRESS + T, -0.60, ARCHIVE_Y, NEWSROOM)):
    wall(u, 1, y, 1, x0, x1, F1, C1, WHITE, colour=colour, tile=2.6)
    wall_back(u, 1, y, 1, x0, x1, F1, C1)
shutter(u, -9.2, DARK_Y, F1, ('DARK ROOM', 'film is drying, keep out'), 'ar_mc_darkroom')
u.box((-8.82, DARK_Y, F1 + 2.24), (-8.58, DARK_Y + 0.07, F1 + 2.4), WHITE, (60, 30, 30), skip='y')
u.face([(-8.79, DARK_Y + 0.075, F1 + 2.27), (-8.61, DARK_Y + 0.075, F1 + 2.27), (-8.61, DARK_Y + 0.075, F1 + 2.37),
        (-8.79, DARK_Y + 0.075, F1 + 2.37)], (0, 1, 0), WHITE, (255, 40, 30), light=1.5)
stationery_shelves(u, -1.95, ARCHIVE_Y, F1)


def line_of_pages(m, x0, x1, y, z, region, pegs):
    """Pages that hang side by side from a line on a wall that looks north, as one flat strip with a peg at the top of each."""
    picture(m, 1, y + 0.025, 1, x0, x1, z, z + 0.5, region)
    m.rod((x0 - 0.15, y + 0.03, z + 0.5), (x1 + 0.15, y + 0.03, z + 0.5), 0.006, STEEL, sides=3, caps=False)
    for k in range(pegs):
        x = x0 + (k + 0.5) * (x1 - x0) / pegs
        m.face([(x - 0.02, y + 0.045, z + 0.46), (x + 0.02, y + 0.045, z + 0.46), (x + 0.02, y + 0.045, z + 0.55),
                (x - 0.02, y + 0.045, z + 0.55)], (0, 1, 0), WOOD, (214, 176, 120))


line_of_pages(u, -13.5, -11.7, DARK_Y, F1 + 1.35, uv(0, 0, 960, 264), 5)
line_of_pages(u, -3.75, -2.2, ARCHIVE_Y, F1 + 1.35, uv(0, 0, 1024, 336, 'ar_mc_pages'), 4)
# Two beams under the ceiling.
for y in (2.4, 6.6):
    u.box((X0, y - 0.09, C1 - 0.14), (X1, y + 0.09, C1), DARKWOOD, skip='Z')
model(u, 'ar_mc_upper')

# ---------------------------------------------------------------------------------------------------- the stair
s = sets.Mesh(frame)
for k in range(1, STEPS):
    y1, y0, top = FOOT - (k - 1) * TREAD, FOOT - k * TREAD, F + k * RISE
    flat(s, SX0, SX1, y0 - 0.025, y1, top, 1, DARKWOOD, 1.0, (235, 220, 205))
    s.face([(SX0, y1, top - RISE), (SX1, y1, top - RISE), (SX1, y1, top), (SX0, y1, top)], (0, 1, 0), WOOD, (190, 170, 150))
s.face([(SX0, TOP, F1 - RISE), (SX1, TOP, F1 - RISE), (SX1, TOP, F1), (SX0, TOP, F1)], (0, 1, 0), WOOD, (190, 170, 150))
RAMP_LOW, RAMP_HIGH = FOOT + TREAD / 2, TOP + TREAD / 2


def ramp_z(y):
    return F + (F1 - F) * min(1.0, max(0.0, (RAMP_LOW - y) / (RAMP_LOW - RAMP_HIGH)))


ramp = np.array([(SX0, RAMP_LOW, F), (SX1, RAMP_LOW, F), (SX1, RAMP_HIGH, F1), (SX0, RAMP_HIGH, F1),
                 (SX1, TOP - 0.02, F1), (SX0, TOP - 0.02, F1)])
tri = []
for a, b, c, d in ((0, 1, 2, 3), (3, 2, 4, 5)):
    for t in ((a, b, c), (a, c, d)):
        normal = np.cross(ramp[t[1]] - ramp[t[0]], ramp[t[2]] - ramp[t[0]])
        tri.append(t if normal[2] > 0 else t[::-1])
s.collision.add_faces(ramp, np.array(tri), 0)


def two_sided(m, ring):
    """Collision for a flat shape that people meet from both sides."""
    v = np.array(ring, float)
    t = np.array([(0, i, i + 1) for i in range(1, len(v) - 1)])
    m.collision.add_faces(v, t, 0)
    m.collision.add_faces(v, t[:, ::-1], 0)


# The side towards the office is closed with boards, up to the slope. Under it is a cupboard for bundles.
side = [(RAMP_LOW, F), (RAMP_LOW, F + 0.06), (RAMP_HIGH, F1 + 0.04), (TOP - 0.02, F1 + 0.04), (TOP - 0.02, F)]
for x, n in ((SX0 - 0.06, -1), (SX0, 1)):
    s.face([(x, y, z) for y, z in side], (n, 0, 0), WOOD, (170, 140, 112), 1.2)
for (ya, za), (yb, zb) in zip(side[:3], side[1:4]):
    n = np.array((0.0, zb - za, ya - yb))
    n = n if n[2] > 0 or (n[2] == 0 and n[1] > 0) else -n
    s.face([(SX0 - 0.06, ya, za), (SX0, ya, za), (SX0, yb, zb), (SX0 - 0.06, yb, zb)], n, DARKWOOD)
for y in (4.0, 4.9):
    s.box((SX0 - 0.075, y - 0.42, F + 0.04), (SX0 - 0.06, y + 0.40, F + (1.0 if y < 4.5 else 0.8)), WOOD, (205, 175, 140), skip='X', light=1.1)
    s.box((SX0 - 0.09, y + 0.28, F + 0.55), (SX0 - 0.075, y + 0.33, F + 0.66), STEEL, skip='X')
two_sided(s, [(SX0 - 0.03, RAMP_LOW, F), (SX0 - 0.03, RAMP_LOW, F + 1.0), (SX0 - 0.03, RAMP_HIGH, F1 + 1.0), (SX0 - 0.03, RAMP_HIGH, F)])
two_sided(s, [(SX0 - 0.03, RAMP_HIGH, F), (SX0 - 0.03, RAMP_HIGH, F1), (SX0 - 0.03, TOP - 0.02, F1), (SX0 - 0.03, TOP - 0.02, F)])
s.face([(SX0 - 0.06, TOP - 0.02, F), (SX1, TOP - 0.02, F), (SX1, TOP - 0.02, C0), (SX0 - 0.06, TOP - 0.02, C0)], (0, -1, 0), WOOD, (170, 140, 112), 1.2)
s.solid((SX0 - 0.06, TOP - 0.04, F), (SX1, TOP - 0.02, C0))
# The handrail on the boards.
s.rod((SX0 - 0.03, RAMP_LOW, F + 0.96), (SX0 - 0.03, RAMP_HIGH, F1 + 0.96), 0.035, DARKWOOD, sides=8)
for y in np.arange(RAMP_LOW - 0.1, RAMP_HIGH, -0.3):
    s.rod((SX0 - 0.03, y, ramp_z(y)), (SX0 - 0.03, y, ramp_z(y) + 0.95), 0.014, STEEL, (80, 76, 72), sides=4, caps=False)
s.box((SX0 - 0.08, RAMP_LOW - 0.02, F), (SX0 + 0.02, RAMP_LOW + 0.08, F + 1.06), DARKWOOD)
# The edges of the opening in the ceiling.
for ring, n in (([(WELL[0], WELL[1]), (WELL[0], WELL[2])], (1, 0, 0)), ([(WELL[0], WELL[2]), (X1, WELL[2])], (0, -1, 0))):
    (xa, ya), (xb, yb) = ring
    s.face([(xa, ya, C0), (xb, yb, C0), (xb, yb, F1), (xa, ya, F1)], n, DARKWOOD)
s.face([(X1, TOP, C0), (X1, WELL[2], C0), (X1, WELL[2], F1), (X1, TOP, F1)], (-1, 0, 0), DARKWOOD)
s.face([(WELL[0], TOP, C0), (X1, TOP, C0), (X1, TOP, F1 - RISE), (WELL[0], TOP, F1 - RISE)], (0, 1, 0), DARKWOOD)
# The rail around the opening upstairs.
RX, RY = WELL[0] - 0.03, WELL[2] + 0.03
for y in np.arange(WELL[1] + 0.12, RY, 0.16):
    s.rod((RX, y, F1), (RX, y, F1 + 0.98), 0.014, STEEL, (80, 76, 72), sides=4, caps=False)
for x in np.arange(RX + 0.16, X1, 0.16):
    s.rod((x, RY, F1), (x, RY, F1 + 0.98), 0.014, STEEL, (80, 76, 72), sides=4, caps=False)
s.rod((RX, WELL[1], F1 + 1.0), (RX, RY, F1 + 1.0), 0.035, DARKWOOD)
s.rod((RX, RY, F1 + 1.0), (X1, RY, F1 + 1.0), 0.035, DARKWOOD)
for x, y in ((RX, WELL[1] + 0.03), (RX, RY)):
    s.box((x - 0.045, y - 0.045, F1), (x + 0.045, y + 0.045, F1 + 1.07), DARKWOOD)
s.solid((RX - 0.03, WELL[1], F1), (RX + 0.03, RY, F1 + 1.04))
s.solid((RX, RY - 0.03, F1), (X1, RY + 0.03, F1 + 1.04))
model(s, 'ar_mc_stair')
stairs.add(p, ((SX0 + SX1) / 2, FOOT, F), ((SX0 + SX1) / 2, TOP, F1), SX1 - SX0, STEPS)

# ---------------------------------------------------------------------------------------------------- the windows
for k, (x, inner, into, outer, w, z0, z1, base) in enumerate(WINDOWS):
    closed = into > 0 and x in ((-12.115, -8.53, -4.95, -1.375) if base == F1 else (-12.075, -1.195, 2.43))
    blind = 'blind' if closed or (into < 0 and x == 2.205) else None
    sets.window(p, (x, inner, base), 90 if into > 0 else 270, width=w, sill=z0 - base, height=z1 - z0, wall=abs(outer - inner),
                panes=1, frame=(228, 228, 220), drapes=blind, seed=k)

# ---------------------------------------------------------------------------------------------------- doors
front_a = p.door('shop_narrow', (FRONT_DOOR[0] - 0.03, FRONT_Y + 0.06, F), 0)
front_b = p.door('shop_narrow', (FRONT_DOOR[1] + 0.03, FRONT_Y + 0.06, F), 180)
back = p.door('steel', (BACK_DOOR[0] - 0.03, BACK_Y + 0.06, BACK_F), 0)


# ---------------------------------------------------------------------------------------------------- furniture
CHAIRS = (1806,)
LAST = sets.Mesh(frame)         # the radio, with the collision of the chairs


def put(number, x, y, z, faces, spin=0, solid=True, label=None):
    """A model of the game, its front turned towards `faces` (degrees in the building). spin=180 for a front at +y."""
    one = sets.Set(p, label or 'piece%d' % number, (x, y, z), faces, 1)
    thing = one.game(number, 0, 0, spin=spin)
    if solid:
        one.solid_game(thing, 0, 0)
        one.mesh.make()
    if number in CHAIRS:        # their own collision leaves the back open
        points = np.vstack([part.v for part in thing.parts]) @ thing.rows + thing.position
        low, high = (points.min(0) - p.world((0, 0, 0))[0]), (points.max(0) - p.world((0, 0, 0))[0])
        gap = np.array((0.08, 0.08, 0))
        LAST.solid(low + gap, high - gap)
    return thing


class Table:
    """A frame on the floor for one piece of our furniture: u to the right of its user's view, v away from the user."""

    def __init__(self, m, x, y, z, faces):
        """faces: the direction in which the user looks."""
        self.m, self.o = m, np.array((x, y, z), float)
        a = math.radians(faces - 90)
        self.r = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])

    def at(self, u, v, z):
        return self.o + np.array((u, v, z)) @ self.r

    def box(self, low, high, texture=WOOD, colour=(255, 255, 255), skip='', solid=False, tile=1.0):
        corners = np.array([self.at(x, y, z) for x in (low[0], high[0]) for y in (low[1], high[1]) for z in (low[2], high[2])])
        lo, hi = corners.min(0), corners.max(0)
        # the faces to skip are named in the frame of the table; turned tables skip only top and bottom
        self.m.box(lo, hi, texture, colour, tile, solid=solid, skip=''.join(c for c in skip if c in 'zZ'))

    def rod(self, a, b, r, texture=STEEL, colour=(255, 255, 255), sides=6, **kw):
        self.m.rod(self.at(*a), self.at(*b), r, texture, colour, sides=sides, **kw)

    def face(self, pts, normal, texture, colour=(255, 255, 255), uv=None, tile=1.0):
        self.m.face([self.at(*q) for q in pts], np.array(normal, float) @ self.r, texture, colour, tile, uv=uv)

    def sheet(self, u, v, z, w, h, region):
        self.face([(u - w / 2, v - h / 2, z), (u + w / 2, v - h / 2, z), (u + w / 2, v + h / 2, z), (u - w / 2, v + h / 2, z)],
                  (0, 0, 1), region.texture, uv=region)


def typewriter(t, u, v, z, colour):
    t.box((u - 0.2, v - 0.14, z), (u + 0.2, v + 0.14, z + 0.07), WHITE, colour, skip='z')
    t.box((u - 0.2, v + 0.03, z + 0.07), (u + 0.2, v + 0.13, z + 0.13), WHITE, colour, skip='z')
    for k in range(4):                       # rows of keys, lower towards the typist
        t.box((u - 0.15, v - 0.125 + 0.032 * k, z + 0.07), (u + 0.15, v - 0.105 + 0.032 * k, z + 0.078 + 0.007 * k), WHITE, (40, 38, 40), skip='z')
    t.rod((u - 0.25, v + 0.09, z + 0.15), (u + 0.25, v + 0.09, z + 0.15), 0.028, STEEL, (60, 60, 64), sides=8)
    t.face([(u - 0.11, v + 0.10, z + 0.16), (u + 0.11, v + 0.10, z + 0.16), (u + 0.11, v + 0.15, z + 0.38), (u - 0.11, v + 0.15, z + 0.38)],
           (0, -1, 0.2), 'ar_mc_paper', uv=TYPED_UV)
    t.face([(u - 0.11, v + 0.101, z + 0.16), (u + 0.11, v + 0.101, z + 0.16), (u + 0.11, v + 0.151, z + 0.38), (u - 0.11, v + 0.151, z + 0.38)],
           (0, 1, -0.2), WHITE, (238, 236, 228))


def desk_lamp(t, u, v, z, colour):
    t.rod((u, v, z), (u, v, z + 0.025), 0.08, WHITE, colour, sides=10)
    t.rod((u, v, z + 0.02), (u, v + 0.02, z + 0.33), 0.012, STEEL)
    t.rod((u, v + 0.02, z + 0.33), (u, v - 0.1, z + 0.4), 0.012, STEEL)
    t.rod((u, v - 0.1, z + 0.4), (u, v - 0.15, z + 0.32), 0.035, WHITE, colour, sides=10, end_radius=0.085, inside=True, caps=False)


def desk(m, x, y, z, faces, wide=1.4, deep=0.76, colour=(255, 255, 255), drawers=1):
    """A desk whose user looks towards `faces`. (x, y) is its middle. The drawers open towards the user."""
    t = Table(m, x, y, z, faces)
    w, d = wide / 2, deep / 2
    t.box((-w, -d, 0.71), (w, d, 0.75), WOOD, colour)
    t.box((-w + 0.02, d - 0.05, 0.25), (w - 0.02, d - 0.02, 0.71), DARKWOOD, skip='z')
    t.box((-w + 0.02, -d + 0.02, 0), (-w + 0.07, d - 0.02, 0.71), DARKWOOD, skip='zZ')
    side = drawers
    a, b = sorted((side * w - side * 0.02, side * w - side * 0.42))
    t.box((a, -d + 0.03, 0.06), (b, d - 0.05, 0.71), DARKWOOD)
    for k in range(3):
        c = (a + b) / 2
        t.box((a + 0.02, -d + 0.015, 0.10 + 0.2 * k), (b - 0.02, -d + 0.03, 0.28 + 0.2 * k), WOOD, (190, 160, 135))
        t.box((c - 0.06, -d, 0.2 + 0.2 * k), (c + 0.06, -d + 0.015, 0.22 + 0.2 * k), STEEL)
    corners = np.array([t.at(a_, b_, c_) for a_ in (-w, w) for b_ in (-d, d) for c_ in (0, 0.75)])
    m.solid(corners.min(0), corners.max(0) + (0, 0, 0.36))
    return t


def cup(t, u, v, z, colour):
    t.rod((u, v, z), (u, v, z + 0.095), 0.042, WHITE, colour, sides=8, caps=False, inside=True)
    t.face([(u + 0.042 * math.cos(a), v + 0.042 * math.sin(a), z + 0.078) for a in np.arange(8) * math.pi / 4], (0, 0, 1), WHITE, (92, 56, 34))


def bundle(t, u, v, z, high=0.22):
    """A bundle of papers for the paper boys, tied with a red string."""
    stack(t, u, v, z, high)
    t.box((u - 0.012, v - 0.202, z), (u + 0.012, v + 0.202, z + high + 0.004), WHITE, (176, 52, 44), skip='z')


# ---- the front office
CLERK = (-0.9, 4.3)
sets.counter(p, (*CLERK, F), 90, width=3.0, style='slats', front=DARKWOOD, front_colour=(255, 255, 255), top_colour=(150, 112, 84),
             items=('bell', 'papers'), seed=5)
o = sets.Mesh(frame)
on_counter = Table(o, CLERK[0], CLERK[1] + 0.35, F, 270)     # seen by customers, who look south
for du, high in ((-0.55, 0.14), (-0.15, 0.09)):
    stack(on_counter, du, -0.0, 1.04, high)
on_counter.sheet(0.45, -0.02, 1.042, 0.2, 0.22, FORM_UV)
# Behind the counter: a wall with the pigeonholes for the letters that answer an ad. A store room is behind it.
wall(o, 1, STORE_Y, 1, STORE_X, X1, F, F + 2.3, PANELS, tile=2.3, v=(F, F + 2.3))
wall(o, 1, STORE_Y, 1, STORE_X, X1, F + 2.3, C0, WHITE, colour=(187, 168, 133))
wall(o, 0, STORE_X, -1, YS, STORE_Y, F, F + 2.3, PANELS, tile=2.3, v=(F, F + 2.3))
wall(o, 0, STORE_X, -1, YS, STORE_Y, F + 2.3, C0, WHITE, colour=(187, 168, 133))
wall_back(o, 1, STORE_Y, 1, STORE_X, X1, F, C0)
wall_back(o, 0, STORE_X, -1, YS, STORE_Y, F, C0)
stationery_shelves(o, 2.6, STORE_Y, F)
o.box((-2.5, STORE_Y, F), (0.5, STORE_Y + 0.3, F + 0.85), DARKWOOD, skip='yz', solid=True)
for k in range(5):
    z = F + 0.85 + 0.33 * k
    o.box((-2.5, STORE_Y, z), (0.5, STORE_Y + 0.22, z + 0.03), WOOD, skip='yxX')
rng = np.random.default_rng(9)
for k in range(9):
    x = -2.5 + k * (3.0 - 0.03) / 8
    o.box((x, STORE_Y, F + 0.88), (x + 0.03, STORE_Y + 0.22, F + 2.2), WOOD, skip='yzZ')
    for level in range(4):
        if k < 8 and rng.random() < 0.55:
            z = F + 0.88 + 0.33 * level
            high, lean = float(rng.uniform(0.1, 0.22)), float(rng.uniform(0.0, 0.06))
            o.face([(x + 0.06, STORE_Y + 0.14, z), (x + 0.33, STORE_Y + 0.14, z), (x + 0.33, STORE_Y + 0.14 - lean, z + high),
                    (x + 0.06, STORE_Y + 0.14 - lean, z + high)], (0, 1, 0), WHITE, (226, 214, 184))
o.solid((-2.5, STORE_Y, F + 0.85), (0.5, STORE_Y + 0.22, F + 2.2))
# The board with the prices.
o.box((0.69, STORE_Y, F + 1.0), (2.51, STORE_Y + 0.025, F + 2.32), DARKWOOD, skip='y')
picture(o, 1, STORE_Y + 0.028, 1, 0.74, 2.46, F + 1.05, F + 2.27, ADS_UV)
# Beside the counter: a low gate that stands open, and a rail from it to the stair.
for x in (0.62, 1.5, 2.86):
    o.box((x, 4.27, F), (x + 0.07, 4.34, F + 1.02), DARKWOOD, skip='z', solid=True)
for z in (0.55, 0.92):
    o.box((1.57, 4.29, F + z), (2.86, 4.32, F + z + 0.06), WOOD, solid=True)
    o.box((1.52, 3.48, F + z), (1.55, 4.27, F + z + 0.06), WOOD)
for y in (3.5, 3.85):
    o.box((1.52, y, F + 0.25), (1.55, y + 0.04, F + 0.92), DARKWOOD)
o.solid((1.5, 3.48, F), (1.57, 4.3, F + 1.0))
# A worn runner from the door to the counter.
for x0, x1, y0, y1 in ((-4.6, -3.66, 5.45, 9.6), (-3.66, 0.1, 5.45, 6.35)):
    flat(o, x0, x1, y0, y1, F + 0.02, 1, CARPET, 1.4, (168, 86, 70))
    flat(o, x0 + 0.22, x1 - 0.22, y0 + 0.22, y1 - 0.22, F + 0.04, 1, CARPET, 1.4, (188, 128, 108))
    o.solid((x0, y0, F), (x1, y1, F + 0.02))
# The front pages, one for each year, in thin frames on the wall to the press hall.
for k in range(9):
    row, col_ = (0, k) if k < 5 else (1, k - 5)
    y = 3.45 + 0.66 * (col_ + (0.5 if row else 0))
    z = F + (1.72 if row == 0 else 0.84)
    o.box((PRESS + T, y - 0.29, z - 0.02), (PRESS + T + 0.02, y + 0.29, z + 0.78), DARKWOOD, skip='x')
    picture(o, 0, PRESS + T + 0.023, 1, y - 0.265, y + 0.265, z + 0.015, z + 0.73, FRONT_UV[k])
picture(o, 0, PRESS + T + 0.012, 1, WAY[0] + 0.15, WAY[1] - 0.15, WAY[3] + 0.08, WAY[3] + 0.37, STAFF_UV)
# Two chairs for people who wait. They look at the counter.
for x in (-0.6, 0.25):
    chair = Table(o, x, 6.9, F, 270)
    chair.box((-0.23, -0.22, 0.42), (0.23, 0.22, 0.47), WOOD)
    for u_ in (-0.21, 0.17):
        chair.box((u_, -0.2, 0), (u_ + 0.04, -0.16, 0.92), DARKWOOD, skip='z')
        chair.box((u_, 0.16, 0), (u_ + 0.04, 0.2, 0.42), DARKWOOD, skip='zZ')
    chair.box((-0.17, -0.195, 0.66), (0.17, -0.165, 0.88), WOOD, skip='xX')     # between the posts, a little behind them
    o.solid((x - 0.23, 6.68, F), (x + 0.23, 7.12, F + 0.47))
    o.solid((x - 0.23, 7.05, F), (x + 0.23, 7.12, F + 0.92))
# A high desk where people write their ad, with a pencil on a string.
o.box((-6.95, 9.72, F + 1.05), (-6.25, 10.18, F + 1.09), WOOD, solid=True)
for x in (-6.93, -6.31):
    o.box((x, 10.08, F), (x + 0.04, 10.13, F + 1.05), DARKWOOD, skip='zZ')
    o.box((x, 9.78, F), (x + 0.04, 9.83, F + 1.05), DARKWOOD, skip='zZ')
o.solid((-6.95, 9.72, F), (-6.25, 10.18, F + 1.09))
for k, (x, turn_) in enumerate(((-6.75, 190), (-6.45, 170))):
    lying(o, x, 9.95, F + 1.092 + 0.001 * k, 0.2, 0.22, FORM_UV, turn_)
o.rod((-6.6, 9.9, F + 1.1), (-6.48, 9.82, F + 1.1), 0.006, WHITE, (220, 170, 40), sides=4)
# Today's paper, piled on a pallet by the door, and bundles for the paper boys beside the stair.
pile = Table(o, -1.45, 9.62, F, 90)
pile.box((-0.55, -0.34, 0), (0.55, 0.34, 0.08), WOOD, (170, 140, 110), skip='z', solid=False)
for du, dv, high in ((-0.33, -0.12, 0.62), (0.02, -0.1, 0.48), (0.36, -0.11, 0.7), (-0.3, 0.16, 0.66)):
    stack(pile, du, dv * 0.6, 0.08, high, d=0.38)
o.solid((-2.0, 9.28, F), (-0.9, 9.96, F + 0.85))
boys = Table(o, 1.95, 3.15, F, 180)
for k, (du, dv, high) in enumerate(((0.0, 0.0, 0.0), (0.0, 0.0, 0.23), (0.0, 0.45, 0.0), (0.0, -0.5, 0.0), (0.0, -0.5, 0.23), (0.0, -0.5, 0.46))):
    bundle(boys, du, dv, high)
o.solid((1.25, 2.9, F), (2.65, 3.4, F + 0.7))
def pallet(x0, y0, x1, y1, levels):
    """Bundles of papers in rows on a low pallet. levels: the height of each pile, row by row from the west."""
    o.box((x0, y0, F), (x1, y1, F + 0.1), WOOD, (170, 140, 110), skip='z')
    columns = round((x1 - x0) / 0.45)
    for k, high in enumerate(levels):
        x, y = x0 + (k % columns + 0.5) * (x1 - x0) / columns, y0 + 0.27 + 0.5 * (k // columns)
        o.box((x - 0.18, y - 0.22, F + 0.1), (x + 0.18, y + 0.22, F + 0.1 + high), WHITE, (212, 205, 186), skip='z')
        lying(o, x, y, F + 0.122 + high, 0.3, 0.38, FRONT_UV[k % 9], 4 * (k % 3) - 4)
        o.face([(x - 0.02, y - 0.222, F + 0.1), (x + 0.02, y - 0.222, F + 0.1), (x + 0.02, y - 0.222, F + 0.1 + high),
                (x - 0.02, y - 0.222, F + 0.1 + high)], (0, -1, 0), WHITE, (176, 60, 50))
    o.solid((x0, y0, F), (x1, y1, F + 0.1 + max(levels)))


pallet(-6.5, 2.95, -5.15, 4.5, (0.85, 0.7, 0.65, 0.7, 0.95, 0.6, 0.65, 0.75, 0.8))
pallet(1.6, 6.7, 2.9, 8.25, (0.65, 0.75, 0.9, 0.7, 0.6, 0.65, 0.95, 0.8, 0.7))
count = Table(o, -6.0, 1.5, F, 180)
count.box((-0.9, -0.45, 0.82), (0.9, 0.45, 0.88), WOOD)
for u_ in (-0.82, 0.74):
    for v_ in (-0.38, 0.3):
        count.box((u_, v_, 0), (u_ + 0.08, v_ + 0.08, 0.82), DARKWOOD, skip='zZ')
for du, dv, high in ((-0.6, 0.05, 0.28), (-0.22, -0.02, 0.16), (0.62, 0.05, 0.22)):
    stack(count, du, dv, 0.88, high)
bundle(count, 0.22, 0.0, 0.88, 0.18)
o.solid((-6.45, 0.6, F), (-5.55, 2.4, F + 1.2))
for x in (-3.3, -2.9):       # the hand truck with two bundles
    o.rod((x, 0.45, F + 0.06), (x, 0.12, F + 1.15), 0.016, STEEL, (150, 40, 36), sides=6)
    o.rod((x - 0.03, 0.42, F + 0.09), (x + 0.03, 0.42, F + 0.09), 0.09, STEEL, (40, 40, 44), sides=10)
o.box((-3.32, 0.42, F + 0.05), (-2.88, 0.78, F + 0.08), STEEL, (150, 40, 36))
truck = Table(o, -3.1, 0.6, F, 180)
for level in range(3):
    bundle(truck, 0, 0, 0.08 + 0.2 * level, 0.2)
o.solid((-3.35, 0.05, F), (-2.85, 0.82, F + 1.15))
model(o, 'ar_mc_office')

# ---- the press hall
m = sets.Mesh(frame)
GREEN, DARK, BRASS = (66, 112, 96), (46, 46, 50), (176, 146, 80)
PX, PY0, PY1 = -10.9, 2.7, 7.6                               # the middle of the press and its ends
# two side frames, higher where the printing units are
for x0 in (PX - 0.86, PX + 0.74):
    x1 = x0 + 0.12
    m.box((x0, PY0, F), (x1, PY1, F + 0.55), WHITE, GREEN, skip='z')
    for y0, y1, high in ((3.35, 4.45, 1.75), (5.1, 6.2, 1.95)):
        m.box((x0, y0, F + 0.55), (x1, y1, F + high), WHITE, GREEN, skip='z')
        m.box((x0 - 0.01, y0 + 0.08, F + high), (x1 + 0.01, y1 - 0.08, F + high + 0.09), WHITE, DARK)
    for y in (PY0 + 0.25, PY1 - 0.25):
        m.box((x0 - 0.04, y - 0.1, F), (x1 + 0.04, y + 0.1, F + 0.08), WHITE, DARK, skip='z')
m.box((PX - 0.74, PY0 + 0.1, F + 0.1), (PX + 0.74, PY1 - 0.1, F + 0.42), WHITE, DARK, skip='z')
m.solid((PX - 0.9, PY0, F), (PX + 0.9, PY1, F + 1.0))
for y0, y1, high in ((3.35, 4.45, 1.95), (5.1, 6.2, 2.0)):
    m.solid((PX - 0.9, y0, F + 1.0), (PX + 0.9, y1, F + high))
# rollers across, and the web of paper that runs over and under them
for y, z, r, colour in ((3.6, 0.95, 0.22, (200, 200, 204)), (3.9, 1.42, 0.2, DARK), (4.2, 0.95, 0.16, (168, 60, 50)), (5.35, 1.0, 0.24, (200, 200, 204)),
                        (5.65, 1.57, 0.22, DARK), (5.95, 1.0, 0.16, (50, 80, 140)), (6.75, 0.9, 0.09, BRASS), (2.95, 0.75, 0.08, BRASS)):
    m.rod((PX - 0.74, y, F + z), (PX + 0.74, y, F + z), r, STEEL, colour, sides=12)
web = [(2.95, 0.83), (3.6, 1.18), (3.9, 1.63), (4.6, 1.0), (5.35, 1.25), (5.65, 1.80), (6.75, 0.99), (7.15, 0.80)]
for (ya, za), (yb, zb) in zip(web, web[1:]):
    pts = [(PX - 0.5, ya, F + za), (PX + 0.5, ya, F + za), (PX + 0.5, yb, F + zb), (PX - 0.5, yb, F + zb)]
    n = np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[3], pts[0]))
    n = n if n[2] > 0 else -n
    m.face(pts, n, 'ar_mc_pages', uv=uv(0, 0, 2 * FRONT[0], FRONT[1], 'ar_mc_pages'))
    m.face(pts, -n, WHITE, (232, 228, 214))
# the roll of paper that feeds it, on its arms
m.rod((PX - 0.55, 2.25, F + 0.7), (PX + 0.55, 2.25, F + 0.7), 0.46, WHITE, (232, 228, 214), sides=16)
m.rod((PX - 0.66, 2.25, F + 0.7), (PX + 0.66, 2.25, F + 0.7), 0.07, STEEL, DARK, sides=8)
m.face([(PX - 0.5, 2.25, F + 1.16), (PX + 0.5, 2.25, F + 1.16), (PX + 0.5, 2.95, F + 0.83), (PX - 0.5, 2.95, F + 0.83)], (0, 0.4, 0.9), WHITE, (232, 228, 214))
for x0 in (PX - 0.68, PX + 0.58):
    m.box((x0, 2.12, F), (x0 + 0.1, 2.38, F + 0.74), WHITE, GREEN, skip='z')
    m.box((x0, 2.38, F + 0.1), (x0 + 0.1, PY0, F + 0.24), WHITE, GREEN)
m.solid((PX - 0.68, 1.8, F), (PX + 0.68, PY0, F + 1.16))
# the delivery: the folded papers come out on a table at the front end
m.box((PX - 0.65, PY1, F + 0.66), (PX + 0.65, PY1 + 0.75, F + 0.72), STEEL)
for x0 in (PX - 0.62, PX + 0.55):
    m.box((x0, PY1 + 0.66, F), (x0 + 0.07, PY1 + 0.73, F + 0.66), WHITE, DARK, skip='zZ')
m.solid((PX - 0.65, PY1, F), (PX + 0.65, PY1 + 0.75, F + 0.72))
delivery = Table(m, PX, PY1 + 0.38, F, 270)
for k in range(5):                                          # a fan of folded papers, and a finished pile
    delivery.sheet(-0.38 + 0.11 * k, 0.0, 0.73 + 0.006 * k, 0.3, 0.4, FRONT_UV[8])
stack(delivery, 0.42, 0.02, 0.72, 0.16)
# the control box, with its buttons, on the side towards the office
m.box((PX + 0.86, 6.45, F + 0.55), (PX + 1.02, 6.95, F + 1.25), WHITE, (170, 168, 160))
for k, colour in enumerate(((60, 140, 70), (190, 50, 40), (220, 180, 50))):
    m.rod((PX + 1.02, 6.56 + 0.14 * k, F + 1.08), (PX + 1.05, 6.56 + 0.14 * k, F + 1.08), 0.035, WHITE, colour, sides=8)
m.box((PX + 1.02, 6.55, F + 0.72), (PX + 1.03, 6.85, F + 0.9), WHITE, DARK)
# the ink: a trough and drums
for x, y, colour in ((-13.75, 0.45, DARK), (-13.75, 1.1, (150, 50, 40)), (-13.1, 0.45, (50, 70, 120))):
    m.rod((x, y, F), (x, y, F + 0.78), 0.28, STEEL, colour, sides=10)
    m.solid((x - 0.29, y - 0.29, F), (x + 0.29, y + 0.29, F + 0.78))
# spare rolls of paper, standing and one lying, along the west wall
for x, y, high in ((-13.65, 3.0, 1.2), (-13.65, 4.15, 1.2), (-13.65, 5.3, 0.85)):
    m.rod((x, y, F), (x, y, F + high), 0.5, WHITE, (228, 224, 208), sides=16, caps=False)
    m.face([(x + 0.5 * math.cos(a), y + 0.5 * math.sin(a), F + high) for a in np.arange(16) * math.pi / 8], (0, 0, 1), WHITE, (206, 200, 184))
    m.face([(x + 0.09 * math.cos(a), y + 0.09 * math.sin(a), F + high + 0.003) for a in np.arange(8) * math.pi / 4], (0, 0, 1), WHITE, (120, 96, 66))
    m.solid((x - 0.45, y - 0.45, F), (x + 0.45, y + 0.45, F + high))
# the folding table where the bundles are tied, with a stool under it
m.box((-13.9, 7.3, F + 0.86), (-12.9, 9.5, F + 0.92), WOOD)
for x in (-13.85, -13.02):
    for y in (7.35, 9.38):
        m.box((x, y, F), (x + 0.07, y + 0.07, F + 0.86), DARKWOOD, skip='zZ')
m.solid((-13.9, 7.3, F), (-12.9, 9.5, F + 0.92))
folding = Table(m, -13.4, 8.4, F, 180)
for du, dv, high in ((-0.68, 0.05, 0.3), (-0.3, -0.06, 0.12), (0.6, 0.0, 0.2)):
    stack(folding, du, dv, 0.92, high)
bundle(folding, 0.18, 0.02, 0.92)
folding.rod((0.95, 0.1, 0.92), (0.95, 0.1, 1.02), 0.06, WHITE, (176, 52, 44), sides=10)
for k, (x, y) in enumerate(((-8.0, 9.55), (-8.6, 9.6), (-8.05, 0.45))):
    t = Table(m, x, y, F, 90)
    for level in range(3 - k % 2):
        bundle(t, 0, 0, 0.23 * level)
    m.solid((x - 0.17, y - 0.22, F), (x + 0.17, y + 0.22, F + 0.6))
model(m, 'ar_mc_press')

# the flywheel of the press turns while it prints, at night for the morning paper and at noon for the late one
w = sets.Mesh(frame)
for a in range(12):
    t0, t1 = a * math.pi / 6, (a + 1) * math.pi / 6
    pt = lambda x, r, t: (x, r * math.cos(t), r * math.sin(t))
    for x, n in ((0.0, -1), (0.07, 1)):
        w.face([pt(x, 0.34, t0), pt(x, 0.34, t1), pt(x, 0.42, t1), pt(x, 0.42, t0)], (n, 0, 0), STEEL, DARK)
    w.face([pt(0, 0.42, t0), pt(0.07, 0.42, t0), pt(0.07, 0.42, t1), pt(0, 0.42, t1)], (0, math.cos((t0 + t1) / 2), math.sin((t0 + t1) / 2)), STEEL, BRASS)
for a in range(4):
    t = a * math.pi / 4
    w.rod((0.035, -0.35 * math.cos(t), -0.35 * math.sin(t)), (0.035, 0.35 * math.cos(t), 0.35 * math.sin(t)), 0.025, STEEL, BRASS, sides=5, caps=False)
w.rod((-0.04, 0, 0), (0.09, 0, 0), 0.08, STEEL, DARK, sides=10)
wheel = p.make([w.part()], (PX + 0.90, 3.9, F + 1.05), None, rows=B.rows, name='ar_mc_wheel')
moving.turn(p, wheel, 'x', 140, hours=(4, 8, 11, 13))

# ---- the composing room upstairs
c = sets.Mesh(frame)
# two sloped tables where the pages are pasted up, along the west wall
for y in (3.25, 5.2):
    t = Table(c, -13.75, y, F1, 180)                         # who works there looks west
    for u_ in (-0.7, 0.66):
        for v_ in (-0.36, 0.34):
            t.box((u_, v_, 0), (u_ + 0.04, v_ + 0.04, 0.92 if v_ < 0 else 1.12), STEEL, (90, 92, 96), skip='z')
    low_, high_ = 0.92, 1.14
    t.face([(-0.75, -0.42, low_), (0.75, -0.42, low_), (0.75, 0.42, high_), (-0.75, 0.42, high_)], (0, -0.25, 1), WHITE, (214, 222, 214))
    t.face([(-0.75, -0.42, low_ - 0.04), (0.75, -0.42, low_ - 0.04), (0.75, 0.42, high_ - 0.04), (-0.75, 0.42, high_ - 0.04)], (0, 0.25, -1), DARKWOOD)
    t.face([(-0.75, -0.42, low_ - 0.04), (0.75, -0.42, low_ - 0.04), (0.75, -0.42, low_), (-0.75, -0.42, low_)], (0, -1, 0), DARKWOOD)
    t.face([(-0.75, 0.42, high_ - 0.04), (0.75, 0.42, high_ - 0.04), (0.75, 0.42, high_), (-0.75, 0.42, high_)], (0, 1, 0), DARKWOOD)
    for side in (-0.75, 0.75):
        t.face([(side, -0.42, low_ - 0.04), (side, 0.42, high_ - 0.04), (side, 0.42, high_), (side, -0.42, low_)], (side, 0, 0), DARKWOOD)
    for u_, region in ((-0.34, TOMORROW_UV[1 if y < 4 else 3]), (0.22, TOMORROW_UV[5 if y < 4 else 2])):
        z = lambda v_: low_ + (v_ + 0.42) / 0.84 * (high_ - low_) + 0.006
        t.face([(u_ - 0.2, -0.3, z(-0.3)), (u_ + 0.2, -0.3, z(-0.3)), (u_ + 0.2, 0.25, z(0.25)), (u_ - 0.2, 0.25, z(0.25))], (0, -0.25, 1),
               'ar_mc_paper', uv=region)
    c.solid((-14.18, y - 0.76, F1), (-13.32, y + 0.76, F1 + 1.14))
# the light table
c.box((-11.5, 3.2, F1 + 0.78), (-10.2, 4.9, F1 + 0.92), WHITE, (150, 150, 156))
c.face([(-11.42, 3.28, F1 + 0.923), (-10.28, 3.28, F1 + 0.923), (-10.28, 4.82, F1 + 0.923), (-11.42, 4.82, F1 + 0.923)], (0, 0, 1),
       'gun_ceiling3', fit=True, light=1.38)
for x in (-11.45, -10.31):
    for y in (3.25, 4.79):
        c.box((x, y, F1), (x + 0.06, y + 0.06, F1 + 0.78), STEEL, (80, 82, 86), skip='zZ')
for x, y, k, turn_ in ((-11.05, 3.75, 0, 80), (-10.62, 4.4, 7, 100)):
    lying(c, x, y, F1 + 0.927, 0.32, 0.44, TOMORROW_UV[k], turn_)
c.solid((-11.5, 3.2, F1), (-10.2, 4.9, F1 + 0.92))


# the long bench in the middle, with the trays of type and a stool
c.box((-11.7, 6.7, F1 + 0.86), (-9.7, 7.7, F1 + 0.92), WOOD)
c.box((-11.65, 6.75, F1 + 0.3), (-9.75, 7.65, F1 + 0.34), DARKWOOD)
for x in (-11.65, -9.82):
    for y in (6.75, 7.58):
        c.box((x, y, F1), (x + 0.07, y + 0.07, F1 + 0.86), DARKWOOD, skip='zZ')
for x in (-11.55, -10.95, -10.35):
    c.box((x, 6.85, F1 + 0.92), (x + 0.5, 7.25, F1 + 0.96), DARKWOOD, skip='z')
    for k in range(3):
        c.face([(x + 0.05, 6.9 + 0.12 * k, F1 + 0.982), (x + 0.45, 6.9 + 0.12 * k, F1 + 0.982), (x + 0.45, 6.98 + 0.12 * k, F1 + 0.982),
                (x + 0.05, 6.98 + 0.12 * k, F1 + 0.982)], (0, 0, 1), STEEL, (90, 92, 100))
for k, x in enumerate((-11.4, -10.7, -10.05)):
    lying(c, x, 7.47, F1 + 0.945, 0.3, 0.4, TOMORROW_UV[(k + 1) % 5], 85 + 7 * k)
for x, high in ((-11.35, 0.3), (-10.8, 0.18), (-10.2, 0.4)):
    stack(c, x + 0.2, 7.2, F1 + 0.34, high, w=0.4, d=0.8, top=EDGE_UV)
c.solid((-11.7, 6.7, F1), (-9.7, 7.7, F1 + 1.0))
c.rod((-10.3, 8.15, F1), (-10.3, 8.15, F1 + 0.62), 0.03, STEEL, DARK, sides=6)
c.rod((-10.3, 8.15, F1 + 0.62), (-10.3, 8.15, F1 + 0.68), 0.17, WOOD, sides=10)
c.solid((-10.47, 7.98, F1), (-10.13, 8.32, F1 + 0.68))


# filing cabinets between the two back windows, and in the front corner
def cabinet(m, x, y, faces):
    t = Table(m, x, y, F1, faces + 180)                      # faces: where its drawers look
    t.box((-0.24, -0.31, 0), (0.24, 0.31, 1.1), WHITE, (128, 138, 130), skip='z')
    for k in range(3):
        t.box((-0.21, -0.325, 0.08 + 0.34 * k), (0.21, -0.31, 0.37 + 0.34 * k), WHITE, (150, 160, 150))
        t.box((-0.07, -0.345, 0.28 + 0.34 * k), (0.07, -0.325, 0.31 + 0.34 * k), STEEL)
        t.box((-0.05, -0.327, 0.17 + 0.34 * k), (0.05, -0.325, 0.23 + 0.34 * k), WHITE, (236, 230, 210))
    corners = np.array([t.at(a, b, c_) for a in (-0.24, 0.24) for b in (-0.31, 0.31) for c_ in (0, 1.1)])
    m.solid(corners.min(0), corners.max(0))


for x in (-10.82, -10.32, -9.82):
    cabinet(c, x, DARK_Y + 0.33, 90)
for x in (-10.6, -10.1):
    cabinet(c, x, YN - 0.32, 270)
# a long table for the photographs, with a paper cutter
ph = desk(c, -8.55, 9.3, F1, 90, wide=1.7, deep=0.8)
for k, (du, dv) in enumerate(((-0.55, 0.05), (-0.25, -0.12), (0.1, 0.12), (0.45, -0.05))):
    ph.sheet(du, dv, 0.753 + 0.001 * k, 0.26, 0.18, PHOTO_UV[k])
ph.box((0.5, 0.05, 0.75), (0.8, 0.35, 0.78), WOOD, (190, 160, 120))
ph.rod((0.51, 0.35, 0.79), (0.51, -0.02, 0.86), 0.012, STEEL, DARK)
for y0 in (6.5, 7.9):        # two cabinets with the shallow drawers of the old type
    c.box((X0, y0, F1), (X0 + 0.55, y0 + 1.2, F1 + 1.05), DARKWOOD, skip='xz', solid=True)
    c.box((X0, y0 - 0.02, F1 + 1.05), (X0 + 0.6, y0 + 1.22, F1 + 1.1), WOOD, skip='x')
    for k in range(6):
        z = F1 + 0.08 + 0.16 * k
        c.face([(X0 + 0.552, y0 + 0.06, z), (X0 + 0.552, y0 + 1.14, z), (X0 + 0.552, y0 + 1.14, z + 0.13), (X0 + 0.552, y0 + 0.06, z + 0.13)],
               (1, 0, 0), WOOD, (196, 168, 140))
        c.face([(X0 + 0.555, y0 + 0.52, z + 0.06), (X0 + 0.555, y0 + 0.68, z + 0.06), (X0 + 0.555, y0 + 0.68, z + 0.085),
                (X0 + 0.555, y0 + 0.52, z + 0.085)], (1, 0, 0), STEEL)
model(c, 'ar_mc_compose')

# ---- the newsroom
n = sets.Mesh(frame)
# four desks: two pairs, back to back. Each has a typewriter; the middle is the pile of everything.
DESKS = [(-3.9, 5.77, 270), (-2.4, 5.77, 270), (-3.9, 5.09, 90), (-2.4, 5.09, 90)]       # (x, y, where its user looks)
for k, (x, y, faces) in enumerate(DESKS):
    t = desk(n, x, y, F1, faces, wide=1.42, deep=0.66, colour=[(255, 255, 255), (225, 200, 175)][k % 2], drawers=1 if k % 2 else -1)
    typewriter(t, -0.02, -0.05, 0.75, [(120, 134, 124), (34, 34, 38), (70, 74, 90), (196, 184, 150)][k])
    desk_lamp(t, -0.55 if k % 2 == 0 else 0.55, 0.17, 0.75, [(60, 110, 90), (150, 26, 22), (200, 160, 60), (60, 80, 120)][k])
    cup(t, 0.34 if k % 2 == 0 else -0.34, -0.12, 0.75, [(214, 66, 52), (236, 232, 220), (60, 90, 140), (230, 190, 60)][k])
    for j in range(2 + k):
        t.sheet((0.5 if k % 2 == 0 else -0.5) + 0.008 * j, -0.1 + 0.006 * j, 0.752 + 0.003 * j, 0.21, 0.28, TYPED_UV)
    stack(t, 0.45 if k % 2 == 0 else -0.45, 0.17, 0.75, 0.02 + 0.03 * k, w=0.24, d=0.26)
# the computer on a table of its own by the back wall, with the note
pc = desk(n, -4.95, ARCHIVE_Y + 0.40, F1, 270, wide=1.3, deep=0.64, colour=(230, 215, 190))
pc.box((-0.2, -0.3, 0.75), (0.24, -0.14, 0.785), WHITE, (206, 200, 184), skip='z')        # the keyboard
for k in range(4):
    pc.box((-0.18, -0.29 + 0.036 * k, 0.785), (0.22, -0.265 + 0.036 * k, 0.792), WHITE, (150, 146, 136), skip='z')
pc.box((0.34, -0.24, 0.75), (0.41, -0.14, 0.78), WHITE, (206, 200, 184), skip='z')         # the mouse
pc.face([(0.44, -0.1, 0.753), (0.56, -0.1, 0.753), (0.56, 0.02, 0.753), (0.44, 0.02, 0.753)], (0, 0, 1), 'ar_mc_paper', uv=NOTE_UV)
pc.box((-0.6, -0.1, 0.75), (-0.38, 0.28, 1.12), WHITE, (200, 194, 176), skip='z')           # the box of the computer
pc.box((-0.56, -0.11, 0.96), (-0.42, -0.1, 1.0), WHITE, (60, 58, 56))
# the pages of tomorrow on the wall to the composing room, two rows of four
board_y0 = 1.0
n.box((PRESS + T, board_y0, F1 + 0.86), (PRESS + T + 0.02, board_y0 + 3.5, F1 + 2.06), WOOD, (196, 160, 116), skip='x')
for k in range(8):
    y = board_y0 + 0.46 + 0.86 * (k % 4)
    z = F1 + (1.49 if k < 4 else 0.91)
    picture(n, 0, PRESS + T + 0.024, 1, y - 0.2, y + 0.2, z, z + 0.53, TOMORROW_UV[k])
    n.rod((PRESS + T + 0.02, y, z + 0.5), (PRESS + T + 0.04, y, z + 0.5), 0.016, WHITE, (190, 50, 40), sides=6)
# the map of the city with its pins, on the east wall
MAP_Y, MAP_Z = (8.52, 10.14), (F1 + 0.95, F1 + 1.85)
n.box((PRESS + T, MAP_Y[0] - 0.05, MAP_Z[0] - 0.05), (PRESS + T + 0.02, MAP_Y[1] + 0.05, MAP_Z[1] + 0.05), DARKWOOD, skip='x')
picture(n, 0, PRESS + T + 0.023, 1, *MAP_Y, *MAP_Z, [(0, 1), (1, 1), (1, 0), (0, 0)], texture='ar_mc_map')
rng = np.random.default_rng(3)
for k in range(11):
    y, z = float(rng.uniform(MAP_Y[0] + 0.25, MAP_Y[1] - 0.25)), float(rng.uniform(MAP_Z[0] + 0.15, MAP_Z[1] - 0.15))
    colour = [(214, 52, 44), (236, 196, 48), (60, 100, 200), (80, 160, 80)][k % 4]
    n.rod((PRESS + T + 0.025, y, z), (PRESS + T + 0.05, y, z), 0.008, STEEL, sides=4, caps=False)
    n.rod((PRESS + T + 0.05, y, z), (PRESS + T + 0.07, y, z), 0.024, WHITE, colour, sides=6)
# the coffee corner against the archive, and what was spilled before it
n.box((-3.4, ARCHIVE_Y, F1), (-2.36, ARCHIVE_Y + 0.5, F1 + 0.86), DARKWOOD, skip='yz', solid=True)
n.box((-3.44, ARCHIVE_Y, F1 + 0.86), (-2.32, ARCHIVE_Y + 0.54, F1 + 0.9), WOOD, skip='yz')
n.box((-3.16, ARCHIVE_Y + 0.1, F1 + 0.9), (-2.9, ARCHIVE_Y + 0.38, F1 + 0.94), WHITE, DARK, skip='z')
n.box((-3.16, ARCHIVE_Y + 0.1, F1 + 0.94), (-2.9, ARCHIVE_Y + 0.18, F1 + 1.14), WHITE, DARK, skip='z')
n.box((-3.16, ARCHIVE_Y + 0.1, F1 + 1.14), (-2.9, ARCHIVE_Y + 0.38, F1 + 1.2), WHITE, DARK)
n.rod((-3.03, ARCHIVE_Y + 0.29, F1 + 0.945), (-3.03, ARCHIVE_Y + 0.29, F1 + 1.07), 0.065, STEEL, (90, 60, 40), sides=10)
n.solid((-3.44, ARCHIVE_Y, F1 + 0.86), (-2.32, ARCHIVE_Y + 0.54, F1 + 1.2))
corner = Table(n, -2.6, ARCHIVE_Y + 0.26, F1, 270)
for du, dv, colour in ((-0.08, -0.08, (236, 232, 220)), (0.06, 0.02, (214, 66, 52)), (-0.05, 0.12, (60, 90, 140))):
    cup(corner, du, dv, 0.9, colour)
n.face([(-3.2, 1.05, F1 + 0.02), (-2.45, 1.05, F1 + 0.02), (-2.45, 1.8, F1 + 0.02), (-3.2, 1.8, F1 + 0.02)], (0, 0, 1),
       'ar_mc_stain', uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
# old issues: heaps along the walls, and more on a low table near the windows
def heap(m, x, y, high, turn=0):
    w, d = (0.34, 0.44) if turn else (0.44, 0.34)
    stack(m, x, y, F1, high, w=w, d=d, top=FRONT_UV[int(high * 20) % 9], colour=(232, 222, 196))      # yellow with age
    m.solid((x - w / 2, y - d / 2, F1), (x + w / 2, y + d / 2, F1 + high))


for x, y, high, turn in ((-6.75, 9.95, 0.6, 0), (-6.25, 9.97, 0.35, 0), (-1.15, 9.95, 0.72, 0), (1.15, 9.95, 0.7, 0), (1.65, 9.97, 0.4, 0),
                         (-6.8, 0.55, 0.75, 1), (-6.8, 1.0, 0.45, 1), (-6.85, 4.75, 0.3, 1), (1.3, 2.1, 0.55, 0), (1.8, 2.08, 0.3, 0),
                         (-6.8, 8.6, 0.7, 1), (-6.75, 9.05, 0.95, 1), (-5.6, 9.95, 0.8, 0), (-5.15, 9.97, 0.3, 0),
                         (-6.8, 2.2, 0.6, 1), (-6.8, 2.66, 0.85, 1),
                         (-0.3, 0.55, 0.72, 0), (-6.8, 5.3, 0.65, 1)):
    heap(n, x, y, high, turn)
n.box((-3.5, 8.25, F1 + 0.62), (-1.7, 9.05, F1 + 0.68), WOOD, solid=True)
for x in (-3.45, -1.82):
    n.box((x, 8.3, F1), (x + 0.07, 9.0, F1 + 0.62), DARKWOOD, skip='zZ')
for k, (x, high) in enumerate(((-3.2, 0.2), (-2.72, 0.34), (-2.2, 0.12))):
    stack(n, x + 0.2, 8.65, F1 + 0.68, high, w=0.4, d=0.4, top=FRONT_UV[2 * k])
n.solid((-3.5, 8.25, F1), (-1.7, 9.05, F1 + 1.05))
# a table with the post of the week near the stair
n.box((1.2, 7.2, F1 + 0.72), (2.4, 9.0, F1 + 0.76), WOOD, solid=True)
for x in (1.25, 2.28):
    for y in (7.25, 8.88):
        n.box((x, y, F1), (x + 0.07, y + 0.07, F1 + 0.72), DARKWOOD, skip='zZ')
for k, (x, y, high) in enumerate(((1.55, 7.55, 0.18), (2.05, 7.75, 0.3), (1.5, 8.15, 0.08), (2.0, 8.6, 0.22))):
    stack(n, x, y, F1 + 0.76, high, w=0.36, d=0.44, top=FRONT_UV[(3 * k) % 9])
n.solid((1.2, 7.2, F1), (2.4, 9.0, F1 + 1.1))
# the cables of the desks, over the carpet to the walls
for x0, y0, x1, y1 in ((-3.17, 5.42, -3.13, 8.3), (-7.0, 5.41, -3.17, 5.45), (-3.13, 8.0, 0.3, 8.04), (0.26, 8.04, 0.3, 9.6),
                       (-4.62, 0.95, -4.58, 5.41)):
    flat(n, x0, x1, y0, y1, F1 + 0.02, 1, DARKWOOD, 1.0, (64, 64, 68))
# the teleprinter that brings the news of the world, between the two front windows
n.box((0.0, YN - 0.55, F1), (0.66, YN - 0.06, F1 + 0.74), WHITE, (90, 96, 92), skip='z', solid=True)
n.box((0.04, YN - 0.52, F1 + 0.74), (0.62, YN - 0.08, F1 + 0.94), WHITE, (170, 166, 150), skip='z')
n.solid((0.04, YN - 0.6, F1 + 0.74), (0.62, YN - 0.06, F1 + 1.05))
n.rod((0.08, YN - 0.18, F1 + 0.99), (0.58, YN - 0.18, F1 + 0.99), 0.05, WHITE, (236, 232, 218), sides=10)
strip = [(YN - 0.23, F1 + 1.0), (YN - 0.42, F1 + 0.945), (YN - 0.58, F1 + 0.93), (YN - 0.62, F1 + 0.3), (YN - 0.8, F1 + 0.012)]
for (ya, za), (yb, zb) in zip(strip, strip[1:]):
    pts = [(0.17, yb, zb), (0.49, yb, zb), (0.49, ya, za), (0.17, ya, za)]
    normal = np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[3], pts[0]))
    normal = normal if normal[1] < 0 or normal[2] > 0 else -normal
    n.face(pts, normal, 'ar_mc_paper', uv=TYPED_UV)
    n.face(pts, -normal, WHITE, (238, 236, 228))
# a waste basket full of first drafts beside the desks
for x, y in ((-4.9, 5.45), (-4.9, 4.8), (-4.3, 1.3)):
    n.rod((x, y, F1), (x, y, F1 + 0.34), 0.13, STEEL, (110, 112, 116), sides=10, caps=False, end_radius=0.16, inside=True)
    n.solid((x - 0.14, y - 0.14, F1), (x + 0.14, y + 0.14, F1 + 0.44))
    for dx, dy, dz, r in ((0.02, 0.01, 0.3, 0.07), (-0.05, -0.03, 0.32, 0.05), (0.21, 0.08, 0.0, 0.045)):
        n.rod((x + dx, y + dy, F1 + dz), (x + dx + 0.02, y + dy, F1 + dz + r * 1.4), r, WHITE, (234, 232, 224), sides=6, end_radius=r * 0.5)
# a long table for the meeting at five, with the clippings and last week's papers
meet = Table(n, 0.45, 5.0, F1, 0)
meet.box((-1.2, -0.5, 0.71), (1.2, 0.5, 0.75), WOOD)
for u_ in (-1.1, 1.02):
    for v_ in (-0.42, 0.34):
        meet.box((u_, v_, 0), (u_ + 0.08, v_ + 0.08, 0.71), DARKWOOD, skip='zZ')
n.solid((-0.05, 3.8, F1), (0.95, 6.2, F1 + 1.0))
for k, (du, dv, turn_) in enumerate(((-0.85, 0.12, 8), (-0.4, -0.2, -6), (0.15, 0.15, 3), (0.8, -0.14, -10))):
    meet.sheet(du, dv, 0.753 + 0.001 * k, 0.32, 0.42, FRONT_UV[(k * 2 + 1) % 9])
stack(meet, 0.55, 0.22, 0.75, 0.09, w=0.28, d=0.38, top=FRONT_UV[6])
stack(meet, -0.05, -0.18, 0.75, 0.05, w=0.24, d=0.3, top=EDGE_UV)
cup(meet, -0.62, -0.28, 0.75, (236, 232, 220))
cup(meet, 1.0, 0.25, 0.75, (214, 66, 52))
# cabinets of old photographs on the east wall, past the stair
for y in (9.0, 9.52, 9.88):
    cabinet(n, X1 - 0.33, y - 0.16, 180)
n.box((-4.0, YN - 0.3, F1), (-2.32, YN, F1 + 0.04), DARKWOOD, skip='Y')
for z in (0.38, 0.76, 1.14):
    n.box((-4.0, YN - 0.3, F1 + z), (-2.32, YN, F1 + z + 0.03), DARKWOOD, skip='Y')
for x in (-4.0, -2.35):
    n.box((x, YN - 0.3, F1), (x + 0.03, YN, F1 + 1.17), DARKWOOD, skip='Y')
rng = np.random.default_rng(11)
for level in range(3):
    x = -3.96
    while x < -2.55:
        wide, high = float(rng.uniform(0.17, 0.34)), float(rng.uniform(0.25, 0.33))
        colour = [(120, 60, 50), (60, 72, 60), (64, 60, 90), (150, 120, 80)][int(rng.integers(4))]
        n.box((x, YN - 0.27, F1 + 0.04 + 0.38 * level), (x + wide - 0.01, YN - 0.02, F1 + 0.04 + 0.38 * level + high), WHITE, colour, skip='zY')
        x += wide
n.solid((-4.0, YN - 0.3, F1), (-2.32, YN, F1 + 1.17))
model(n, 'ar_mc_news')
for k, (dx, dy, faces) in enumerate(((-0.82, -0.45, 0), (0.82, 0.55, 180))):
    put(1806, 0.45 + dx, 5.0 + dy, F1, faces, spin=180, label='meeting chair %d' % k)
for k, (x, y, faces) in enumerate(DESKS):
    d = -0.8 if faces == 90 else 0.8
    put(1806, x, y + d, F1, faces, spin=180, label='desk chair %d' % k)
put(1806, -4.95, ARCHIVE_Y + 1.32, F1, 270, spin=180, label='computer chair')
put(2190, -4.95, ARCHIVE_Y + 0.31, F1 + 0.75, 90, solid=False)      # the screen looks north, to who sits at the computer
for x, y, faces, colour in ((-3.48, 5.45, 0, (36, 36, 40)), (-2.53, 5.43, 180, (222, 212, 184))):
    sets.telephone(p, (x, y, F1 + 0.75), faces, colour=colour, seed=int(-x))

# ---- the glass box of the editor, in the back corner
BOX_X, BOX_Y = -0.60, 1.80
BOXDOOR = (-0.25, 0.64)
box = sets.Mesh(frame)
pane = sets.Mesh(frame)
TRIM = (70, 48, 36)


def glass_wall(axis, at, u0, u1):
    q = lambda d, a, z: (d, a, z) if axis == 0 else (a, d, z)
    def bar(a0, a1, z0, z1, half=0.035):
        lo, hi = np.minimum(q(at - half, a0, z0), q(at + half, a1, z1)), np.maximum(q(at - half, a0, z0), q(at + half, a1, z1))
        box.box(lo, hi, DARKWOOD)
    bar(u0, u1, F1, F1 + 0.95, 0.04)
    bar(u0, u1, F1 + 2.10, F1 + 2.17)
    count = max(1, round((u1 - u0) / 0.95))
    for i in range(count + 1):
        a = u0 + (u1 - u0) * i / count
        bar(min(max(a - 0.03, u0), u1 - 0.06), min(max(a + 0.03, u0 + 0.06), u1), F1 + 0.95, F1 + 2.10)
    ring = [q(at, a, z) for a, z in ((u0, F1 + 0.95), (u1, F1 + 0.95), (u1, F1 + 2.10), (u0, F1 + 2.10))]
    pane.face(ring, q(1, 0, 0), 'a51_glass', fit=True)
    lo, hi = np.minimum(q(at - 0.03, u0, F1), q(at + 0.03, u1, F1 + 2.17)), np.maximum(q(at - 0.03, u0, F1), q(at + 0.03, u1, F1 + 2.17))
    box.solid(lo, hi)


glass_wall(0, BOX_X, ARCHIVE_Y, BOX_Y)
wall(box, 0, BOX_X, 1, YS1, ARCHIVE_Y, F1, C1, WHITE, colour=NEWSROOM, tile=2.6)
wall_back(box, 0, BOX_X, 1, YS1, ARCHIVE_Y, F1, C1)
glass_wall(1, BOX_Y, BOX_X, BOXDOOR[0])
glass_wall(1, BOX_Y, BOXDOOR[1], X1)
box.box((BOXDOOR[0], BOX_Y - 0.04, F1 + 2.07), (BOXDOOR[1], BOX_Y + 0.04, F1 + 2.17), DARKWOOD)
box.solid((BOXDOOR[0], BOX_Y - 0.04, F1 + 2.07), (BOXDOOR[1], BOX_Y + 0.04, F1 + 2.17))
picture(box, 1, BOX_Y + 0.046, 1, 1.0, 1.9, F1 + 0.6, F1 + 0.83, EDITOR_UV)
# the editor's desk, the chair before it, and what fills the box
ed = desk(box, 1.55, 0.1, F1, 90, wide=1.6, deep=0.8, colour=(210, 180, 160))
typewriter(ed, -0.3, -0.07, 0.75, (60, 66, 62))
desk_lamp(ed, 0.6, 0.15, 0.75, (60, 110, 90))
cup(ed, 0.2, -0.2, 0.75, (236, 232, 220))
for j in range(6):
    ed.sheet(0.42 + 0.012 * (j % 3), -0.02 - 0.007 * j, 0.752 + 0.004 * j, 0.21, 0.3, TYPED_UV)
ed.sheet(0.1, 0.17, 0.753, 0.3, 0.4, FRONT_UV[8])
# a coat stand by the door
CX, CY = -0.3, 0.3
box.rod((CX, CY, F1), (CX, CY, F1 + 1.75), 0.022, DARKWOOD, sides=8)
for a in range(4):
    dx, dy = math.cos(a * math.pi / 2), math.sin(a * math.pi / 2)
    box.rod((CX, CY, F1 + 0.03), (CX + 0.22 * dx, CY + 0.22 * dy, F1), 0.016, DARKWOOD, sides=4)
    box.rod((CX, CY, F1 + 1.6), (CX + 0.13 * dx, CY + 0.13 * dy, F1 + 1.72), 0.012, DARKWOOD, sides=4)
# A raincoat on one hook: wide at the shoulders and the hem, with two sleeves, lapels, a belt and buttons.
CLOTH, TAN, FOLD = 'cj_white_wall2', (150, 128, 96), (112, 94, 70)


def ring(height, deep, wide, out=0.11):
    """Eight points around the body of the coat: deep is half its size from front to back, wide half from side to side."""
    return [(CX + out + deep * math.cos(a * math.pi / 4), CY + wide * math.sin(a * math.pi / 4), F1 + height) for a in range(8)]


shape = [ring(1.64, 0.025, 0.045, 0.08), ring(1.52, 0.065, 0.19), ring(1.12, 0.055, 0.14), ring(0.66, 0.075, 0.21)]
for high, low in zip(shape, shape[1:]):
    for k in range(8):
        a = (k + 0.5) * math.pi / 4
        box.face([low[k], low[(k + 1) % 8], high[(k + 1) % 8], high[k]], (math.cos(a), math.sin(a), 0), CLOTH, TAN)
box.face(shape[-1], (0, 0, -1), CLOTH, FOLD)
for side in (-1, 1):
    box.rod((CX + 0.11, CY + side * 0.17, F1 + 1.5), (CX + 0.13, CY + side * 0.235, F1 + 0.9), 0.05, CLOTH, TAN, sides=6, end_radius=0.036)
    box.face([(CX + 0.155, CY, F1 + 1.34), (CX + 0.19, CY + side * 0.095, F1 + 1.5), (CX + 0.135, CY + side * 0.04, F1 + 1.63)],
             (1, 0, 0.15), CLOTH, FOLD)
box.rod((CX + 0.11, CY, F1 + 1.1), (CX + 0.11, CY, F1 + 1.15), 0.147, CLOTH, FOLD, sides=8, caps=False)
for z in (1.24, 0.98, 0.86):
    box.rod((CX + 0.16, CY + 0.02, F1 + z), (CX + 0.19, CY + 0.02, F1 + z), 0.014, STEEL, (60, 50, 40), sides=6)
box.solid((CX - 0.2, CY - 0.2, F1), (CX + 0.2, CY + 0.2, F1 + 1.75))
model(box, 'ar_mc_box')
pane.make(glass=True)
editor_door = p.door('office', (BOXDOOR[0] - 0.03, BOX_Y, F1), 0)
c2 = sets.Mesh(frame)
cabinet(c2, BOX_X + 0.38, -1.62, 0)
model(c2, 'ar_mc_boxfile')
put(1806, 1.55, -0.95, F1, 90, spin=180, label='editor chair')
put(1806, 1.7, 0.72, F1, 270, spin=180, label='visitor chair')
put(1702, 3.52, -0.35, F1, 180, label='sofa')

# ---- lamps
for x, y in ((-10.9, 2.0), (-10.9, 8.3), (-4.0, 7.6), (-0.6, 7.6), (-4.0, 2.2), (0.4, 3.6)):
    sets.ceiling_lamps(p, (x, y, F), 270, C0 - F, rows=1, columns=1, style='panel' if x > -7 else 'shade', seed=int(x * 3 + y))
for x, y in ((-10.9, 3.6), (-10.9, 8.0), (-3.75, 4.2), (-3.75, 8.6), (1.6, -0.1), (0.8, 6.0)):
    sets.ceiling_lamps(p, (x, y, F1), 270, C1 - F1, rows=1, columns=1, style='panel', seed=int(x * 5 + y))
# the green shade over the sign of the stair
q = sets.Mesh(frame)
picture(q, 1, YN - 0.012, -1, 2.98, 3.98, F + 2.77, F + 3.02, UP_UV)     # above the frame of the window
model(q, 'ar_mc_signs')

# ---- the name over the door
recess_parts.box((-5.8, 12.09, -1.22), (-2.46, 12.12, -0.66), DARKWOOD, skip='y')
picture(recess_parts, 1, 12.123, 1, -5.75, -2.51, -1.175, -0.705, NAME_UV)
p.wall_sign([recess_parts.part()], (0, 0, 0), name='ar_mc_outer')

# An occluder of the game inside the wing would hide the room. It is 41 m long and 4 m deep, along our two floors.
p.map_lines.append('NoOccluder=738.952, -1421.84, 11.1177')

# ---------------------------------------------------------------------------------------------------- the zone and the people
low, high = local(X0, YS1, F - 0.3), local(X1, YN, C1 + 0.2)
porch = (*local(PORCH[0], YN, F - 0.3), *local(PORCH[1], OUT_N, CEIL_PORCH))
p.ini = '''[Indoor.MarinaCourier]
Box=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
Out1=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
NameText=The Marina Courier
Sky=4
Windows=1
''' % (*low, *high, *porch)

# The editor stays too long, the clerk minds the counter, the reporter comes and goes, and somebody brings an ad.
h = life.Home(p)
for name_, x, y, z in (
        ('street', -4.13, 13.3, -4.2), ('porch', -4.13, 10.3, -4.2), ('door', -4.13, 9.0, F), ('lobby', -4.13, 6.6, F),
        ('till', -0.9, 6.0, F), ('chairs', -0.6, 6.25, F), ('west', -3.3, 6.0, F), ('pages', -6.0, 5.0, F), ('round', -3.3, 4.3, F), ('clerk', -1.6, 3.3, F),
        ('east', 0.95, 6.15, F), ('bench', 0.55, 8.9, F), ('by bench', 0.95, 8.0, F), ('foot', 3.5, 9.45, F), ('stair low', 3.5, FOOT, F),
        ('stair high', 3.5, TOP, F1), ('landing', 3.4, 2.5, F1), ('box door', 0.2, 2.5, F1), ('in box', 0.2, 1.2, F1),
        ('beside desk', 0.35, -1.0, F1), ('behind desk', 1.05, -0.6, F1), ('right of desk', 2.68, 1.3, F1), ('sofa', 2.68, -0.9, F1), ('mid', -1.0, 2.8, F1), ('north', -1.2, 6.0, F1),
        ('wire', 0.33, 8.6, F1), ('map', -5.8, 9.2, F1), ('east up', 0.5, 7.4, F1), ('west up', -5.9, 7.6, F1),
        ('boards', -6.2, 3.0, F1), ('south', -5.9, 2.0, F1), ('desks north', -2.2, 7.7, F1), ('desks south', -3.2, 3.0, F1), ('chair north', -3.15, 6.45, F1), ('behind the chairs', -3.15, 7.6, F1),
        ('pc', -5.55, 1.3, F1), ('coffee', -2.3, 1.95, F1), ('way', -6.6, 7.65, F1), ('compose', -8.6, 7.6, F1), ('light', -9.4, 4.0, F1)):
    h.point(name_, x, y, z)
h.link('street', 'porch', 'door', 'lobby', 'west', 'till')
h.link('lobby', 'pages')
h.link('west', 'round', 'clerk')
h.link('till', 'chairs')
h.link('till', 'east', 'by bench', 'bench', 'foot', 'stair low', 'stair high', 'landing', 'box door', 'in box', 'beside desk', 'behind desk')
h.link('in box', 'right of desk', 'sofa')
h.link('box door', 'mid', 'desks south', 'south', 'pc')
h.link('mid', 'north', 'desks north', 'west up', 'boards', 'south')
h.link('north', 'wire', 'east up', 'north')
h.link('west up', 'map')
h.link('desks south', 'coffee')
h.link('desks north', 'behind the chairs', 'chair north')
h.link('west up', 'way', 'compose', 'light')
h.spot('counter', 'clerk', (-0.9, 4.0), (0, 1), 'stand', F)
h.spot('holes', 'clerk', (-1.9, 3.15), (0, -1), 'look', F)
h.spot('pages', 'pages', (-6.35, 5.0), (-1, 0), 'look', F)
h.spot('customer', 'till', (-0.9, 5.5), (0, -1), 'talk', F)
h.spot('wait', 'chairs', (-0.6, 6.9), (0, -1), 'sit', F, up=0.1)
h.spot('ed desk', 'behind desk', (1.55, -0.95), (0, 1), 'at_table', F1, up=0.1)
h.spot('ed sofa', 'sofa', (3.5, -0.9), (-1, 0), 'sit', F1, up=0.12)
h.spot('ed boards', 'boards', (-6.3, 2.7), (-1, 0), 'look', F1)
h.spot('ed coffee', 'coffee', (-2.75, 1.4), (0, -1), 'stand', F1)
h.spot('my desk', 'chair north', (-3.9, 6.57), (0, -1), 'at_table', F1, up=0.1)
h.spot('computer', 'pc', (-4.95, 1.62), (0, -1), 'at_table', F1, up=0.1)
h.spot('map', 'map', (-6.35, 9.3), (-1, 0), 'look', F1)
h.spot('wire', 'wire', (0.33, 8.95), (0, 1), 'stand', F1)
h.spot('light', 'light', (-9.75, 4.0), (-1, 0), 'stand', F1)
h.away(12.0, 13.3, -4.2)
h.away(-20.0, 13.3, -4.2)
h.person(147, 'man', {0: 'ed desk', 1: 'ed sofa', 3: 'out', 8: 'ed desk', 10: 'ed boards', 11: 'ed desk', 14: 'ed coffee', 15: 'ed desk',
                      19: 'light', 21: 'ed desk'})
h.person(150, 'woman', {0: 'out', 8: 'counter', 12: 'holes', 13: 'counter', 18: 'out'})
h.person(170, 'man', {0: 'out', 9: 'my desk', 11: 'map', 12: 'out', 14: ('my desk', 'computer'), 17: 'wire', 18: 'my desk', 22: 'out'})
h.person(31, 'woman', {0: 'out', 10: 'customer', 12: 'out', 13: 'pages', 14: 'out', 16: 'wait', 17: 'customer', 18: 'out'})

# A radio on the filing cabinet of the editor brings the talk of the state into the newsroom.
music.add(p, 'radio', (BOX_X + 0.55, -1.62, F1 + 1.2), 'WCTR', hours=(8, 22), volume=0.35, reach=12, doors=[front_a, front_b, back])
r = LAST
r.box((BOX_X + 0.2, -1.78, F1 + 1.1), (BOX_X + 0.52, -1.42, F1 + 1.3), WHITE, (110, 80, 60), skip='z')
for y in (-1.71, -1.49):
    r.rod((BOX_X + 0.52, y, F1 + 1.19), (BOX_X + 0.535, y, F1 + 1.19), 0.06, WHITE, (40, 36, 34), sides=10)
r.box((BOX_X + 0.52, -1.63, F1 + 1.23), (BOX_X + 0.535, -1.57, F1 + 1.27), WHITE, (230, 220, 180))
r.rod((BOX_X + 0.3, -1.7, F1 + 1.3), (BOX_X + 0.25, -1.5, F1 + 1.62), 0.005, STEEL, sides=4)
model(r, 'ar_mc_radio')

# ---------------------------------------------------------------------------------------------------- what must work
p.street = local(-4.13, 13.3, -4.1)
p.opening((FRONT_DOOR[0], FRONT_Y, F), (FRONT_DOOR[1], FRONT_Y + 0.12, DOOR_HIGH), 1)
p.opening((BACK_DOOR[0], BACK_Y, BACK_F), (BACK_DOOR[1], BACK_Y + 0.12, BACK_F + 2.07), 1)
for x0, x1 in SIDELIGHTS:
    p.opening((x0, FRONT_Y, SIDE_Z[0]), (x1, FRONT_Y + 0.12, SIDE_Z[1]), 1)
p.opening((FRONT_DOOR[0], FRONT_Y, TRANSOM_Z[0]), (FRONT_DOOR[1], FRONT_Y + 0.12, TRANSOM_Z[1]), 1)
glass = sets.Mesh(sets.Set(p, 'porch glass', (0, 0, 0), -90, 2))
for x0, x1, z0, z1 in [(a, b, *SIDE_Z) for a, b in SIDELIGHTS] + [(*FRONT_DOOR, *TRANSOM_Z)]:
    glass.face([(x0, FRONT_Y + 0.06, z0), (x1, FRONT_Y + 0.06, z0), (x1, FRONT_Y + 0.06, z1), (x0, FRONT_Y + 0.06, z1)], (0, 1, 0),
               'a51_glass', fit=True)
    glass.solid((x0, FRONT_Y + 0.05, z0), (x1, FRONT_Y + 0.07, z1))
glass.make(glass=True)
p.opening((PRESS, PEEP[0], PEEP[2]), (PRESS + T, PEEP[1], PEEP[3]), 0)
p.opening((PRESS, WAY[0], F), (PRESS + T, WAY[1], WAY[3]), 0)
p.opening((PRESS, UPWAY[0], F1), (PRESS + T, UPWAY[1], UPWAY[3]), 0)
p.opening((BOXDOOR[0], BOX_Y - 0.04, F1), (BOXDOOR[1], BOX_Y + 0.04, F1 + 2.07), 1)

GROUND = {'inside the door': (-4.13, 8.9), 'at the counter': (-0.9, 6.0), 'behind the counter': (-0.9, 3.4), 'front pages': (-6.2, 5.0),
          'writing desk': (-6.4, 9.0), 'under the front window': (0.55, 9.0), 'foot of the stair': (3.5, 9.5), 'back door': (-4.13, 1.2),
          'press hall west': (-12.6, 6.5), 'press hall east': (-8.6, 5.0), 'folding table': (-12.3, 8.4),
          'behind the press': (-10.9, 1.0)}
UPPER = {'top of the stair': (3.5, 2.6), 'editor': (0.35, -0.9), 'sofa': (2.68, -0.9), 'computer': (-5.9, 1.4), 'desks': (-3.2, 7.5),
         'pages of tomorrow': (-6.3, 3.0), 'map': (-6.1, 9.3), 'wire': (0.33, 8.5), 'coffee': (-2.9, 1.8), 'light table': (-9.4, 4.0),
         'paste-up': (-12.7, 3.6), 'photo table': (-8.5, 8.4), 'west windows': (-12.3, 8.6), 'east windows': (1.8, 9.0)}
p.goals = {name_: local(x, y, F + 0.2) for name_, (x, y) in GROUND.items()}
p.goals.update({name_: local(x, y, F1 + 0.2) for name_, (x, y) in UPPER.items()})
EYES = [local(x, y, F + 1.6) for x, y in ((-4.13, 8.9), (-4.13, 1.5), (-0.9, 6.5), (-6.2, 6.0), (-0.9, 3.2), (2.6, 3.4), (1.6, 8.6),
                                          (-12.4, 6.6), (-8.6, 4.0), (-10.9, 9.0), (-12.3, 3.0), (-8.4, 8.6), (3.5, 9.5))] \
    + [local(x, y, F1 + 1.6) for x, y in ((3.3, 2.6), (0.2, -1.0), (2.4, 0.9), (-5.9, 1.8), (-3.2, 7.4), (-6.0, 3.0), (1.0, 8.4),
                                          (-3.0, 2.6), (-12.4, 8.2), (-8.6, 2.9), (-10.9, 6.6), (1.9, 3.6))] \


if __name__ == '__main__':
    problems = p.check(EYES)
    print('\n'.join(problems) or 'every check passed')
    p.save()
