"""Lost Luggage: the shop where Las Venturas Airport sells the suitcases that nobody came back for.

It is in the south end of the terminal (airport02_lvs), where the ground floor was a wall of painted dark windows beside the pavement.
We cut two real windows and a glass door into it and build one room behind them, 12 x 9.5 m. In the frame of the building the street
is at +x. Inside:

    front      the door at the north end, the counter with the till and the telephone, the auction corner before the south window
    middle     the long table where the cases are opened and what was in them is sorted, a parachute hung above it
    back       high shelves with cases by the year they were lost, the clothes rail on the north side

The story, for those who look: in the far corner a small brown case sits on a chair of its own, with a duster over the back. It is
not for sale. Its owner telephones every June, and the call book by the telephone on the counter has a line for each year."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import life
import pictures
import scene
import sets
from place import Place

p = Place('LostLuggageLV', 'airport02_lvs', (1622.9, 1448.6), 100660)
B = p.building
assert np.allclose(B.rows, np.eye(3)), 'the building is turned now'
# The origin of the terminal is 130 m from the shop, so we add what stands around the shop ourselves.
here = {(t.name, *np.round(t.position, 1)) for t in p.context}
p.context += [t for t in scene.around(1712.0, 1356.0, 70) if (t.name, *np.round(t.position, 1)) not in here]
rng = random.Random(1992)

# ------------------------------------------------------------------------------------------------------------- the measures
F = -9.55                                   # our floor. The pavement before the windows is at -9.6
H = 3.2
CL = F + H
XF = 92.45                                  # the inner face of our front wall
XB = 80.7                                   # the back wall
YS, YN = -98.2, -88.7                       # the south and north wall
XC, YC = 91.8, -95.7                        # the south front corner is cut off, because the front of the terminal turns there


def face_x(y):
    """The outer face of the terminal where the shop front is."""
    return 92.8 - 0.1 * (y + 95.7) / 8.7


HINGE = -91.85                              # the door swings on this y, the handle is north of it
DOOR = (HINGE + 0.03, HINGE + 1.47)
DOOR_TOP = F + 2.43
WIN_S, WIN_N = (-95.35, -92.3), (-90.0, -89.0)
SILL, HIGH = 0.55, 1.95


def at(a, b, z=0.0):
    """A point of the room in the frame of the building. a: metres from the front wall into the room. b: metres from the south wall.
    z: height over the floor."""
    return (XF - a, YS + b, F + z)


def W(a, b, z=0.0):
    return p.world(at(a, b, z))[0]


# ------------------------------------------------------------------------------------------------------------- textures
for name, archive, texture in (
        ('ll_floor', 'int_kbsgarage3', 'bow_abattoir_conc2'), ('ll_brick', 'genintwarehsint3', 'lightwallba256'),
        ('ll_wall', 'genintint711_1', 'cj_white_wall2'), ('ll_wood', 'cj_kitchen', 'cj_wood1'),
        ('ll_dark', 'cj_kitchen', 'cj_wood5'), ('ll_steel', 'cj_office', 'chromepipe2_64hv'),
        ('ll_card', 'genintintgarage2', 'cardboxes_128'), ('ll_carpet', 'dr_gsnew', 'mp_motel_carpet1'),
        ('ll_tile', 'mp_policesf', 'mp_cop_ceilingtile'), ('ll_cork', 'mp_policesf', 'mp_cop_pinboard')):
    p.texture(name, like=(archive, texture))
p.texture('ll_plain', Image.new('RGB', (8, 8), (236, 236, 236)), plain=True)


def font(name, size):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def centred(d, xy, text, name, size, fill, width):
    """Text in the middle of a point, made smaller until it fits the width."""
    f = font(name, size)
    while d.textlength(text, font=f) > width:
        size -= 2
        f = font(name, size)
    d.text(xy, text, font=f, fill=fill, anchor='mm')


def sign(name, size, ground, lines, border=None):
    """lines: (text, y, height of the letters, colour, font)."""
    im = Image.new('RGB', size, ground)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((8, 8, size[0] - 9, size[1] - 9), outline=border, width=6)
    for text, y, high, colour, face in lines:
        centred(d, (size[0] / 2, y), text, face, high, colour, size[0] * 0.87)
    return p.texture(name, im)


INK, BLUE, PAPER, CREAM = (34, 30, 28), (30, 44, 110), (236, 230, 210), (240, 228, 196)
NAVY = (26, 40, 74)

# The case sheet: eight skins of 128 pixels, light grey, so that the colour of a face tints them.
skins = Image.new('RGB', (512, 256), (200, 200, 200))


def skin(k):
    im = Image.new('RGB', (128, 128), (215, 215, 215))
    return im, ImageDraw.Draw(im), ((k % 4) * 128, (k // 4) * 128)


noise = np.random.default_rng(3)


def speckled(im, amount=14):
    a = np.asarray(im).astype(float) + noise.normal(0, amount, (128, 128, 1))
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


for k in range(8):
    im, d, where = skin(k)
    if k == 0:      # leather front with two straps, corners and latches
        for x in (30, 88):
            d.rectangle((x, 0, x + 11, 127), fill=(120, 112, 100))
            d.rectangle((x - 2, 20, x + 13, 34), outline=(240, 230, 190), width=3)
        for x, y in ((0, 0), (108, 0), (0, 108), (108, 108)):
            d.rectangle((x, y, x + 19, y + 19), fill=(150, 140, 120))
        d.rectangle((2, 2, 125, 125), outline=(150, 150, 150), width=3)
    elif k == 1:    # plain leather with stitches
        for x in range(8, 124, 10):
            d.line((x, 8, x + 5, 8), fill=(150, 150, 150), width=2)
            d.line((x, 119, x + 5, 119), fill=(150, 150, 150), width=2)
    elif k == 2:    # canvas with a zip
        for y in range(0, 128, 5):
            d.line((0, y, 127, y), fill=(196, 196, 196))
        d.line((4, 26, 123, 26), fill=(90, 90, 90), width=5)
        d.rectangle((14, 58, 112, 108), outline=(130, 130, 130), width=3)
    elif k == 3:    # tartan
        for x in range(0, 128, 32):
            d.rectangle((x, 0, x + 12, 127), fill=(150, 150, 150))
            d.rectangle((0, x, 127, x + 12), fill=(165, 165, 165))
            d.line((x + 22, 0, x + 22, 127), fill=(250, 240, 180), width=2)
            d.line((0, x + 22, 127, x + 22), fill=(250, 240, 180), width=2)
    elif k == 4:    # hard shell with ribs
        for y in range(18, 120, 22):
            d.rectangle((6, y, 121, y + 9), fill=(185, 185, 185))
            d.line((6, y, 121, y), fill=(245, 245, 245), width=2)
    elif k == 5:    # a hat box with stripes
        for x in range(0, 128, 22):
            d.rectangle((x, 0, x + 9, 127), fill=(150, 150, 150))
    elif k == 6:    # a trunk: wooden ribs and brass nails
        for x in (6, 56, 108):
            d.rectangle((x, 0, x + 14, 127), fill=(150, 126, 90))
            for y in range(8, 128, 24):
                d.ellipse((x + 4, y, x + 9, y + 5), fill=(250, 225, 140))
        d.line((0, 40, 127, 40), fill=(110, 100, 90), width=5)
    else:           # a lid with stickers
        d.ellipse((12, 18, 54, 60), fill=(226, 170, 60))
        d.rectangle((68, 30, 116, 58), fill=(90, 150, 190))
        d.polygon([(40, 76), (86, 82), (80, 112), (36, 104)], fill=(200, 80, 60))
        for x, y, text in ((33, 39, 'LV'), (92, 44, 'SF'), (61, 94, 'LS')):
            d.text((x, y), text, font=font('ariblk', 17), fill=(248, 244, 230), anchor='mm')
    skins.paste(speckled(im, 9), where)
p.texture('ll_skins', skins.resize((512, 256)), plain=True)

# Paper tags. Every case gets its own place on the sheet, and we draw the sheet when all cases are there.
TAGS = []                                    # the year of each tag, in the order in which we hang them
year_now = ['1992']                          # the year of the shelf that we are filling; what is not on a shelf came in this year


def draw_tags():
    """The year of the shelf, then a number that runs on within that year, and the month."""
    sheet = Image.new('RGB', (1024, 1024), (228, 206, 150))
    d = ImageDraw.Draw(sheet)
    seen = {}
    for k, year in enumerate(TAGS):
        n = seen[year] = seen.get(year, -1) + 1
        yy = 81 + min(n // 4, 4) if year == 'OLDER' else int(year) % 100
        x, y = (k % 8) * 128, (k // 8) * 64
        d.rectangle((x + 2, y + 2, x + 125, y + 61), outline=(120, 90, 50), width=3)
        d.ellipse((x + 8, y + 26, x + 20, y + 38), fill=(70, 50, 30))
        d.text((x + 72, y + 22), '%d-%03d' % (yy, 12 + n * 17 + (n * 5) % 7), font=font('courbd', 22), fill=INK, anchor='mm')
        month = ('JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEPT', 'OCT', 'NOV', 'DEC')[min(n * 12 // 20, 11)]
        d.text((x + 72, y + 46), month, font=font('Inkfree', 20), fill=BLUE, anchor='mm')
    p.texture('ll_tags', sheet)


# The years over the shelves.
YEARS = ('1986', '1987', '1988', '1989', '1990', '1991', '1992', 'OLDER')
years = Image.new('RGB', (512, 256), PAPER)
d = ImageDraw.Draw(years)
for k, text in enumerate(YEARS):
    x, y = (k % 2) * 256, (k // 2) * 64
    d.rectangle((x + 3, y + 3, x + 252, y + 60), outline=INK, width=4)
    centred(d, (x + 128, y + 33), text, 'ariblk', 46, INK, 230)
p.texture('ll_years', years)

sign('ll_front', (1024, 256), NAVY, [('LOST LUGGAGE', 92, 128, CREAM, 'ariblk'), ('UNCLAIMED BAGGAGE OF LAS VENTURAS AIRPORT', 188, 46, (236, 190, 80), 'arialbd'),
                                    ('AUCTION FRIDAYS 3 P.M.', 228, 30, CREAM, 'arialbd')], CREAM)
board = Image.new('RGB', (512, 384), (34, 56, 44))
d = ImageDraw.Draw(board)
CHALK = (232, 236, 220)
centred(d, (256, 36), "FRIDAY'S LOTS", 'Inkfree', 52, CHALK, 470)
d.line((30, 68, 482, 68), fill=CHALK, width=3)
for k, line in enumerate(('14   Trunk, brass corners', '15   Six umbrellas, as one', '16   Golf clubs (five of them)', '17   Double bass, no bow',
                          '18   Stuffed penguin', '19   Snow globes, box of', '20   Parachute, packed once')):
    d.text((36, 98 + 41 * k), line, font=font('Inkfree', 32), fill=CHALK, anchor='lm')
p.texture('ll_board', board.resize((512, 512), Image.LANCZOS))
sign('ll_prices', (512, 512), PAPER, [('AS FOUND', 60, 68, (150, 40, 30), 'ariblk'), ('Suitcase, locked .... $8', 150, 40, INK, 'courbd'),
                                     ('Trunk .............. $15', 205, 40, INK, 'courbd'), ('Hat box ............. $4', 260, 40, INK, 'courbd'),
                                     ('Single shoe ......... $1', 315, 40, INK, 'courbd'), ('We do not have the key.', 400, 34, INK, 'arialbd'),
                                     ('All sales final.', 455, 34, INK, 'arialbd')], INK)
sign('ll_claims', (512, 128), PAPER, [('NO CLAIMS WITHOUT A BAGGAGE STUB', 64, 40, INK, 'arialbd')], INK)
sign('ll_shoes', (512, 128), (214, 190, 140), [('SINGLE SHOES  $1', 64, 62, INK, 'Inkfree')])
sign('ll_globes', (512, 128), (214, 190, 140), [('SNOW GLOBES', 64, 66, INK, 'Inkfree')])
sign('ll_rings', (512, 128), (214, 190, 140), [('RINGS. ASK RUTH.', 64, 60, BLUE, 'Inkfree')])
sign('ll_teeth', (512, 256), (244, 238, 214), [('Teeth, one set.', 70, 62, BLUE, 'Inkfree'), ('Claimant must show', 145, 52, BLUE, 'Inkfree'),
                                             ('where they go.', 208, 52, BLUE, 'Inkfree')])
sign('ll_keep', (512, 512), (246, 240, 216), [('NOT FOR SALE', 80, 64, (150, 30, 20), 'ariblk'), ('Lost 9 June 1986.', 200, 56, BLUE, 'segoeprb'),
                                            ('Mr. Ortega rings.', 315, 56, BLUE, 'segoeprb'), ('Dust it.  - Ruth', 430, 56, BLUE, 'segoeprb')])
calls = Image.new('RGB', (512, 512), (244, 240, 224))
d = ImageDraw.Draw(calls)


def fitted(text, size, width):
    """The handwriting, made smaller until the line is no wider than `width`."""
    while d.textlength(text, font=font('Inkfree', size)) > width:
        size -= 1
    return font('Inkfree', size)


d.text((256, 44), 'ORTEGA - brown case', font=fitted('ORTEGA - brown case', 46, 470), fill=BLUE, anchor='mm')
for k, line in enumerate(('9 June 86  came in', '9 June 87  rang', '9 June 88  rang', '10 June 89  rang', '9 June 90  rang. Cried?',
                          '9 June 91  rang', '9 June 92  rang. "Next year."')):
    y = 104 + 58 * k
    d.line((20, y + 24, 492, y + 24), fill=(150, 170, 200), width=2)
    d.text((28, y), line, font=fitted(line, 40, 456), fill=BLUE, anchor='lm', stroke_width=0)
p.texture('ll_calls', calls)
sign('ll_desk', (512, 128), (60, 40, 28), [('LOTS SOLD AS SEEN', 64, 46, CREAM, 'arialbd')])
# A photograph of the terminal in an earlier year, behind the counter.
p.texture('ll_photo', pictures.photo((1770.0, 1400.0, 32.0), (1680.0, 1420.0, 14.0), (512, 256), radius=190, old=True).convert('RGB'))
p.texture('ll_air', pictures.photo((1760.0, 1520.0, 60.0), (1500.0, 1450.0, 14.0), (512, 256), radius=330).convert('RGB'))

# ------------------------------------------------------------------------------------------------------------- the meshes
S = sets.Set(p, 'room', (0, 0, 0), 270, 0)          # its frame is that of the building
m = S.mesh
GM = sets.Set(p, 'globes', (0, 0, 0), 270, 0)
g = GM.mesh
sets.glass(p)
CLEAR = sets.CLEAR_GLASS


def collide(points):
    t = [(0, k, k + 1) for k in range(1, len(points) - 1)]
    pts = np.asarray(points, float)
    m.collision.add_faces(pts, t, 4)
    m.collision.add_faces(pts, [q[::-1] for q in t], 4)


def quad(points, normal, texture, colour=(255, 255, 255), tile=1.0, uv=None, solid=False, light=None):
    m.face(points, normal, texture, colour, tile=tile, uv=uv, light=light)
    if solid:
        collide(points)


def plane(axis, at_, a0, a1, z0, z1, facing, texture, holes=(), tile=2.0, colour=(255, 255, 255), solid=True):
    """An upright wall at `at_` of an axis (0 or 1) from a0 to a1 along the other axis, with holes (a0, a1, z0, z1)."""
    along = sorted({a0, a1} | {min(max(h[i], a0), a1) for h in holes for i in (0, 1)})
    up = sorted({z0, z1} | {min(max(h[i], z0), z1) for h in holes for i in (2, 3)})
    for s0, s1 in zip(along, along[1:]):
        for t0, t1 in zip(up, up[1:]):
            if any(h[0] < (s0 + s1) / 2 < h[1] and h[2] < (t0 + t1) / 2 < h[3] for h in holes):
                continue
            c = np.full((4, 3), at_, float)
            c[:, 1 - axis] = [s0, s1, s1, s0]
            c[:, 2] = [t0, t0, t1, t1]
            n = np.zeros(3)
            n[axis] = facing
            quad(c, n, texture, colour, tile, solid=solid)


def walls(axis, at_, a0, a1, facing, holes=()):
    """Painted brick to 1.2 m, pale paint above."""
    plane(axis, at_, a0, a1, F, F + 1.2, facing, 'll_brick', holes, 1.2, (118, 132, 140))
    plane(axis, at_, a0, a1, F + 1.2, CL, facing, 'll_wall', holes, 2.0, (222, 214, 190))


def box(low, high, texture='ll_wood', colour=(255, 255, 255), skip='', solid=False, **options):
    if F - 0.05 <= low[2] < F + 0.9:
        skip += 'z'
    m.box(low, high, texture, colour, skip=skip, solid=solid, **options)


def rbox(a0, b0, z0, a1, b1, z1, texture='ll_wood', colour=(255, 255, 255), **options):
    """A box from corners in the coordinates of the room."""
    low, high = at(a1, b0, z0), at(a0, b1, z1)
    box(low, high, texture, colour, **options)


def solid(a0, b0, a1, b1, z1, z0=0.0):
    m.solid(at(a1, b0, z0), at(a0, b1, z1))


def rod(a, b, radius, texture='ll_steel', colour=(255, 255, 255), sides=6, **options):
    m.rod(a, b, radius, texture, colour, sides=sides, **options)


def rrod(a, b, radius, texture='ll_steel', colour=(255, 255, 255), sides=6, **options):
    rod(at(*a), at(*b), radius, texture, colour, sides, **options)


def picture_on(axis, at_, centre, z, width, height, facing, name, uv=None, frame=None):
    """A flat picture on a wall, readable from the side that it faces."""
    c = np.full((4, 3), at_, float)
    right = {(1, -1): 1, (1, 1): -1, (0, -1): -1, (0, 1): 1}[axis, facing]
    a0, a1 = centre - width / 2, centre + width / 2
    left, rightmost = (a0, a1) if right > 0 else (a1, a0)
    c[:, 1 - axis] = [left, rightmost, rightmost, left]
    c[:, 2] = [z - height / 2, z - height / 2, z + height / 2, z + height / 2]
    u0, v0, u1, v1 = uv or (0, 0, 1, 1)
    n = np.zeros(3)
    n[axis] = facing
    m.face([tuple(q) for q in c], n, name, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=1.0)
    if frame:
        e = 0.025
        for x0, x1, t0, t1 in ((a0 - e, a1 + e, z + height / 2, z + height / 2 + e), (a0 - e, a1 + e, z - height / 2 - e, z - height / 2),
                               (a0 - e, a0, z - height / 2, z + height / 2), (a1, a1 + e, z - height / 2, z + height / 2)):
            low, high = [0, 0, t0], [0, 0, t1]
            low[1 - axis], high[1 - axis] = x0, x1
            low[axis], high[axis] = sorted((at_ - facing * 0.012, at_ + facing * 0.015))
            m.box(tuple(low), tuple(high), 'll_dark', frame)


def frame_of(a, b, z, yaw):
    """A function from the coordinates of a small thing to the building. The front of the thing is its -y, and yaw turns it
    counter-clockwise from above, in the frame of the building: 0 looks south, 90 looks to the street."""
    turn = sets.turn(yaw)
    origin = np.array(at(a, b, z))
    return lambda x, y, h: origin + np.array((x, y, h)) @ turn


def sheet_face(T, corners, cell, colour, normal, light=None):
    """A face with a skin of the case sheet. corners: four points of the thing, from the lower left, counter-clockwise."""
    u0, v0 = (cell % 4) / 4 + 0.004, (cell // 4) / 2 + 0.008
    u1, v1 = u0 + 0.242, v0 + 0.484
    pts = [T(*c) for c in corners]
    n = T(*normal) - T(0, 0, 0)
    if light is None:
        light = 1.0 if normal[2] > 0.5 else 0.78 if normal[2] < -0.5 else 0.92 if abs(n[1]) > 0.7 else 0.84
    m.face(pts, n, 'll_skins', colour, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=light)


def block(T, x0, y0, z0, x1, y1, z1, cells, colour, bottom=False):
    """A box of a thing with the skins (front and back, sides, top)."""
    front, side, top = cells
    sheet_face(T, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], front, colour, (0, -1, 0))
    sheet_face(T, [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], front, colour, (0, 1, 0))
    sheet_face(T, [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], side, colour, (1, 0, 0))
    sheet_face(T, [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], side, colour, (-1, 0, 0))
    sheet_face(T, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top, colour, (0, 0, 1))
    if bottom:
        sheet_face(T, [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], side, colour, (0, 0, -1))


DARK = (66, 48, 36)


def handle(T, z, half=0.07, depth=0.0):
    for x0, y0, z0, x1, y1, z1 in ((-half, -0.012, 0.028, half, 0.012, 0.048), (-half, -0.012, 0.0, -half + 0.022, 0.012, 0.028),
                                   (half - 0.022, -0.012, 0.0, half, 0.012, 0.028)):
        block(T, x0, y0 + depth, z + z0, x1, y1 + depth, z + z1, (1, 1, 1), DARK)


def tag_uv():
    """The corners on the sheet of the next tag, from the lower left, counter-clockwise."""
    k = len(TAGS)
    assert k < 128, 'the sheet of tags is full'
    TAGS.append(year_now[0])
    u0, v0 = (k % 8) / 8, (k // 8) / 16
    return [(u0, v0 + 1 / 16), (u0 + 1 / 8, v0 + 1 / 16), (u0 + 1 / 8, v0), (u0, v0)]


def tag(T, x, y, z):
    """A paper tag that hangs on a string, before the front of a case."""
    pts = [T(x - 0.055, y - 0.006, z - 0.062), T(x + 0.055, y - 0.012, z - 0.062), T(x + 0.055, y - 0.012, z), T(x - 0.055, y - 0.006, z)]
    m.face(pts, T(0, -1, 0) - T(0, 0, 0), 'll_tags', uv=tag_uv(), light=1.0)


# The five shapes. Each stands on its bottom, centred, with its front at -y.
def suitcase(T, w, d, h, colour, lid=7, k=0):
    block(T, -w / 2, -d / 2, 0, w / 2, d / 2, h, (0, 1, lid), colour)
    handle(T, h, min(0.08, w / 4))


def hard_case(T, w, d, h, colour, **_):
    block(T, -w / 2, -d / 2, 0, w / 2, d / 2, h, (4, 4, 1), colour)
    handle(T, h)


def trunk(T, w, d, h, colour, **_):
    body = h * 0.72
    block(T, -w / 2, -d / 2, 0, w / 2, d / 2, body, (6, 1, 1), colour)
    crown, inset = h, d * 0.22
    for side in (-1, 1):                                                                       # the domed lid
        y0, y1 = side * d / 2, side * (d / 2 - inset)
        sheet_face(T, [(-w / 2 * side * -1, y0, body), (w / 2 * side * -1, y0, body), (w / 2 * side * -1, y1, crown), (-w / 2 * side * -1, y1, crown)],
                   6, colour, (0, side * 0.7, 0.7), 0.95)
    sheet_face(T, [(-w / 2, -d / 2 + inset, crown), (w / 2, -d / 2 + inset, crown), (w / 2, d / 2 - inset, crown), (-w / 2, d / 2 - inset, crown)],
               6, colour, (0, 0, 1))
    for x in (-w / 2, w / 2):
        sheet_face(T, [(x, -d / 2, body), (x, d / 2, body), (x, d / 2 - inset, crown), (x, -d / 2 + inset, crown)], 1, colour, (1 if x > 0 else -1, 0, 0))
    block(T, -0.035, -d / 2 - 0.012, body - 0.06, 0.035, -d / 2, body + 0.02, (1, 1, 1), (214, 180, 100))


def duffel(T, w, d, h, colour, **_):
    """A canvas bag that lies on its side, with eight sides."""
    r = h / 2
    ring = [(min(d / 2, r * 1.15) * math.cos(a), r + r * math.sin(a)) for a in (np.arange(8) + 0.5) * math.pi / 4 - math.pi / 2]
    low = min(z for _, z in ring)
    ring = [(y, z - low) for y, z in ring]
    for (y0, z0), (y1, z1) in zip(ring, ring[1:] + ring[:1]):
        my, mz = (y0 + y1) / 2, (z0 + z1) / 2 - r + low
        length = math.hypot(my, mz)
        sheet_face(T, [(-w / 2, y0, z0), (w / 2, y0, z0), (w / 2, y1, z1), (-w / 2, y1, z1)], 2, colour, (0, my / length, mz / length))
    for side in (-1, 1):
        x = side * w / 2
        m.face([T(x, y, z) for y, z in ring], T(side, 0, 0) - T(0, 0, 0), 'll_skins', colour, uv=[(0.27 + y * 0.2, 0.75 + z * 0.2) for y, z in ring], light=0.8)
    top = max(z for _, z in ring)
    handle(T, top - 0.004, 0.09)


def hat_box(T, w, d, h, colour, **_):
    """A round box of painted card: the lid has a rim that stands out, and a ribbon goes over it and down the front."""
    r, sides = w / 2, 8
    ribbon = (240, 232, 214) if sum(colour) < 480 else (150, 52, 70)
    angles = [(k + 0.5) * 2 * math.pi / sides for k in range(sides + 1)]          # a flat side at the front
    lid = [(r * math.cos(a), r * math.sin(a)) for a in angles]
    body = [(x * 0.92, y * 0.92) for x, y in lid]
    rim = h - 0.055
    for k in range(sides):
        (x0, y0), (x1, y1), (u0, v0), (u1, v1) = body[k], body[k + 1], lid[k], lid[k + 1]
        normal = T((x0 + x1) / 2, (y0 + y1) / 2, 0) - T(0, 0, 0)
        out = normal / np.linalg.norm(normal)
        m.face([T(x0, y0, 0), T(x1, y1, 0), T(x1, y1, rim), T(x0, y0, rim)], out, 'll_plain', colour, light=0.86)
        m.face([T(u0, v0, rim), T(u1, v1, rim), T(u1, v1, h), T(u0, v0, h)], out, 'll_plain', tuple(int(c * 0.82) for c in colour), light=0.95)
        m.face([T(x0, y0, rim), T(x1, y1, rim), T(u1, v1, rim), T(u0, v0, rim)], (0, 0, -1), 'll_plain', tuple(int(c * 0.5) for c in colour), light=0.7)
    m.face([T(x, y, h) for x, y in lid[:-1]], (0, 0, 1), 'll_plain', colour, light=1.0)
    front, edge = -r * 0.92 * math.cos(math.pi / sides), -r * math.cos(math.pi / sides)
    for y, z0_, z1_ in ((front - 0.003, 0.0, rim), (edge - 0.003, rim, h)):                        # the ribbon down the front
        m.face([T(-0.022, y, z0_), T(0.022, y, z0_), T(0.022, y, z1_), T(-0.022, y, z1_)], T(0, -1, 0) - T(0, 0, 0), 'll_plain', ribbon, light=0.95)
    m.face([T(-0.022, edge, h + 0.002), T(0.022, edge, h + 0.002), T(0.022, -edge, h + 0.002), T(-0.022, -edge, h + 0.002)], (0, 0, 1),
           'll_plain', ribbon, light=1.0)
    for side in (-1, 1):                                                                            # the two loops of the bow
        m.face([T(0, 0, h + 0.004), T(side * 0.085, -0.045, h + 0.03), T(side * 0.085, 0.045, h + 0.03)], (0, 0, 1), 'll_plain', ribbon, light=1.0)
        m.face([T(0, 0, h + 0.004), T(side * 0.085, -0.045, h + 0.03), T(side * 0.085, 0.045, h + 0.03)], (0, 0, -1), 'll_plain', ribbon, light=0.7)


def vanity(T, w, d, h, colour, **_):
    block(T, -w / 2, -d / 2, 0, w / 2, d / 2, h, (1, 1, 1), colour)
    block(T, -0.03, -d / 2 - 0.008, h * 0.62, 0.03, -d / 2, h * 0.82, (1, 1, 1), (220, 196, 110))
    handle(T, h, 0.055)


COLOURS = [(150, 92, 52), (96, 60, 40), (178, 62, 48), (62, 100, 140), (70, 110, 76), (214, 186, 130), (60, 60, 66), (200, 140, 60),
           (132, 60, 96), (90, 150, 150), (206, 206, 196), (168, 132, 96)]
SHAPES = {   # name: (maker, width, depth, height)
    'suitcase': (suitcase, 0.62, 0.22, 0.42), 'hard': (hard_case, 0.56, 0.22, 0.4), 'trunk': (trunk, 0.82, 0.44, 0.48),
    'duffel': (duffel, 0.68, 0.34, 0.32), 'hat': (hat_box, 0.38, 0.38, 0.24), 'vanity': (vanity, 0.34, 0.22, 0.24)}
counted = [0]


def case(kind, a, b, z, yaw, colour=None, scale=1.0, tagged=True):
    """One case of a shape at (a, b) with its bottom z over the floor. Returns its top over the floor."""
    make, w, d, h = SHAPES[kind]
    w, d, h = w * scale, d * scale, h * scale
    T = frame_of(a, b, z, yaw)
    colour = colour or COLOURS[rng.randrange(len(COLOURS))]
    make(T, w, d, h, colour)
    counted[0] += 1
    if tagged:
        front = -d / 2 if kind != 'duffel' else -min(d / 2, h / 2 * 1.15)
        tag(T, rng.uniform(-w / 4, w / 4), front - 0.004, h * 0.7)
        rng.randrange(16)                        # keeps the cases where they were before each tag had its own number
    return z + h


# ------------------------------------------------------------------------------------------------------------- the building
# Holes through the painted front, and the space of the room out of the collision.
HOLES = [((XF - 0.05, DOOR[0], F - 0.02), (93.3, DOOR[1], DOOR_TOP))] + [
    ((XF - 0.05, a, F + SILL), (93.3, b, F + SILL + HIGH)) for a, b in (WIN_S, WIN_N)]
# The whole ground floor of this front goes, with its painted windows, and we build the front of the shop in its place.
BAND = ((XF - 0.15, -95.66, F - 0.15), (93.3, -86.99, F + 4.05))
p.texture('ll_outer', like=(B.archive, 'ws_airportwall1'))
parts = [cut.part(q, *BAND) for q in B.parts]
inside = cut.collision(B.collision, (XB, YS, F - 0.01), (XF, YN, CL))
inside = cut.collision(inside, *BAND)
for low, high in HOLES:
    inside = cut.collision(inside, (low[0], low[1], max(low[2], F - 0.01)), high)
p.change_building(parts, inside)
B = p.building

# ------------------------------------------------------------------------------------------------------------- the shell
# Floor and ceiling in pieces of at most 4 m, so that the light has points to work with.
xs = [XB, XB + 3.7, XB + 7.4, XC]
for x0, x1 in zip(xs, xs[1:]):
    for y0, y1 in ((YS, YC), (YC, -92.2), (-92.2, YN)):
        for z, up, texture, colour, tile in ((F, 1, 'll_floor', (196, 188, 176), 3.0), (CL, -1, 'll_tile', (226, 222, 210), 1.2)):
            q = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
            quad(q, (0, 0, up), texture, colour, tile, solid=up > 0)
for z, up, texture, colour, tile in ((F, 1, 'll_floor', (196, 188, 176), 3.0), (CL, -1, 'll_tile', (226, 222, 210), 1.2)):
    quad([(XC, YS, z), (XF, YC, z), (XF, YN, z), (XC, YN, z)], (0, 0, up), texture, colour, tile, solid=up > 0)

front_holes = [(DOOR[0], DOOR[1], F - 0.1, DOOR_TOP)] + [(a, b, F + SILL, F + SILL + HIGH) for a, b in (WIN_S, WIN_N)]
walls(0, XF, YC, YN, -1, front_holes)
walls(0, XB, YS, YN, 1)
walls(1, YS, XB, XC, 1)
walls(1, YN, XB, XF, -1)
# A wooden rail where the two colours meet. It also closes a hairline that one could see through at the joint.
for low, high in (((XB, YN - 0.015), (XF, YN)), ((XB, YS), (XC, YS + 0.015)), ((XB, YS), (XB + 0.015, YN))):
    m.box((*low, F + 1.18), (*high, F + 1.22), 'll_wood', (150, 118, 90))
# The cut corner.
slant = np.array((XF - XC, YC - YS))
normal = (-slant[1], slant[0], 0)
for z0, z1, texture, colour in ((F, F + 1.2, 'll_brick', (118, 132, 140)), (F + 1.2, CL, 'll_wall', (222, 214, 190))):
    quad([(XC, YS, z0), (XF, YC, z0), (XF, YC, z1), (XC, YS, z1)], normal, texture, colour, 1.2, solid=True)

# The front to the street, in the place of the painted one. It is a part of the building, so it goes into the model of the sign,
# which the add-on always draws.
SG = sets.Set(p, 'front', (0, 0, 0), 270, 0)
front = SG.mesh


def outer(points, normal, texture, colour=(255, 255, 255), light=0.9):
    front.face(points, normal, texture, colour, tile=3.0, light=light)
    collide(points)


Y0, Y1 = -95.71, -86.96            # a little past the cut on both sides, or a line of light stays at the corners
outer_holes = [(DOOR[0], DOOR[1], F - 1, DOOR_TOP)] + [(a, b, F + SILL, F + SILL + HIGH) for a, b in (WIN_S, WIN_N)]
along = sorted({Y0, Y1} | {h[i] for h in outer_holes for i in (0, 1)})
up = sorted({F - 0.15, F + 0.42, F + 4.05} | {h[i] for h in outer_holes for i in (2, 3) if h[i] > F - 0.15})
for y0, y1 in zip(along, along[1:]):
    for z0, z1 in zip(up, up[1:]):
        if any(h[0] < (y0 + y1) / 2 < h[1] and h[2] < (z0 + z1) / 2 < h[3] for h in outer_holes):
            continue
        low = z1 <= F + 0.43
        outer([(face_x(y0) + 0.008, y0, z0), (face_x(y1) + 0.008, y1, z0), (face_x(y1) + 0.008, y1, z1), (face_x(y0) + 0.008, y0, z1)], (1, 0, 0),
              'll_dark' if low else 'll_outer', (130, 120, 112) if low else (255, 255, 255))
# A post at each end of the new front.
for y in (-95.68, -86.97):
    front.box((face_x(y) - 0.2, y - 0.09, F - 0.15), (face_x(y) + 0.05, y + 0.09, F + 4.05), 'll_dark', (130, 120, 112), skip='z')
# The north side of the block, above the roof over the doors of the terminal.
outer([(XB, YN + 0.12, F + 2.9), (XF, YN + 0.12, F + 2.9), (XF, YN + 0.12, CL + 0.15), (XB, YN + 0.12, CL + 0.15)], (0, 1, 0), 'll_outer')
outer([(89.5, -86.97, F + 2.95), (face_x(-86.97), -86.97, F + 2.95), (face_x(-86.97), -86.97, F + 4.05), (89.5, -86.97, F + 4.05)], (0, 1, 0), 'll_outer',
      light=0.85)

front.box((face_x(HINGE) - 0.2, DOOR[0], F - 0.15), (face_x(HINGE) + 0.02, DOOR[1], F - 0.004), 'll_dark', (130, 120, 112), skip='z')

# The doorway through the front: its sides, head and floor.
for y, facing in ((DOOR[0], 1), (DOOR[1], -1)):
    plane(1, y, XF, face_x(y), F - 0.05, DOOR_TOP, facing, 'll_brick', tile=1.0, colour=(150, 150, 150))
x = face_x(HINGE + 0.75)
quad([(XF, DOOR[0], DOOR_TOP), (x, DOOR[0], DOOR_TOP), (x, DOOR[1], DOOR_TOP), (XF, DOOR[1], DOOR_TOP)], (0, 0, -1), 'll_brick', (150, 150, 150))
quad([(XF, DOOR[0], F), (x, DOOR[0], F), (x, DOOR[1], F), (XF, DOOR[1], F)], (0, 0, 1), 'll_dark', (150, 140, 130), 1.0, solid=True)
quad([(x, DOOR[0], F - 0.06), (x, DOOR[1], F - 0.06), (x, DOOR[1], F), (x, DOOR[0], F)], (1, 0, 0), 'll_dark', (120, 110, 100), 1.0)

# The sill of a window of the kit is open at its back, 1 cm of it over the lining of the hole. From the street one looks into it.
for a, b in (WIN_S, WIN_N):
    quad([(XF - 0.001, a, F + SILL + 0.035), (XF - 0.001, b, F + SILL + 0.035), (XF - 0.001, b, F + SILL + 0.045), (XF - 0.001, a, F + SILL + 0.045)],
         (1, 0, 0), 'll_plain', (120, 132, 150))
# The windows.
for a, b, panes, drapes in ((*WIN_S, 3, None), (*WIN_N, 1, 'blind')):
    y = (a + b) / 2
    sets.window(p, (XF, y, F), 180, width=b - a, sill=SILL, height=HIGH, wall=face_x(a) - XF + 0.02, panes=panes, frame=(96, 108, 124), drapes=drapes,
                seed=int(panes))

# ------------------------------------------------------------------------------------------------------------- the sign on the front
s0, s1, z0, z1 = -95.55, -89.0, F + 2.66, F + 3.96
SG.mesh.box((92.74, s0 - 0.06, z0 - 0.06), (92.9, s1 + 0.06, z1 + 0.06), 'll_dark', (90, 90, 96), skip='x')
SG.mesh.face([(92.905, s0, z0), (92.905, s1, z0), (92.905, s1, z1), (92.905, s0, z1)], (1, 0, 0), 'll_front', uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)

# ------------------------------------------------------------------------------------------------------------- the high shelves
LEVELS = (0.14, 0.8, 1.46, 2.12)
TOP = 2.62


def rack(a0, b0, b1, bays, along='b', labels=(), yaw=90, depth=0.6, back=True):
    """Shelves of steel posts and boards. along 'b': the rack runs across the room, its back at a0 + depth and its front at a0, towards
    the door. along 'a': it runs into the room on the south wall, from b0 to b1 of a, with the front to the north."""
    pos = (lambda u, v: (a0 + v, u)) if along == 'b' else (lambda u, v: (u, a0 - v))
    width = (b1 - b0) / bays

    def beam(u0, v0, z0_, u1, v1, z1_, colour=(96, 112, 120), texture='ll_steel'):
        (pa, pb), (qa, qb) = pos(u0, v0), pos(u1, v1)
        rbox(min(pa, qa), min(pb, qb), z0_, max(pa, qa), max(pb, qb), z1_, texture, colour)

    for i in range(bays + 1):
        u = b0 + i * width
        for v in (0.0, depth - 0.04):
            beam(u - 0.02, v, 0.0, u + 0.02, v + 0.04, TOP)
    for z in LEVELS:
        beam(b0, 0.0, z - 0.035, b1, depth, z, (170, 140, 104), 'll_wood')
    if back:
        beam(b0, depth - 0.012, 0.0, b1, depth, TOP, (150, 140, 120), 'll_card')
    (pa, pb), (qa, qb) = pos(b0, 0.0), pos(b1, depth)
    solid(min(pa, qa), min(pb, qb), max(pa, qa), max(pb, qb), TOP)
    for i in range(bays):
        for level, z in enumerate(LEVELS):
            u, end = b0 + i * width + 0.04, b0 + (i + 1) * width - 0.04
            year_now[0] = labels[i]
            room = (LEVELS[level + 1] - 0.035 - z) if level < 3 else 0.62
            while True:
                fit = [k for k, (_, w, d, h) in SHAPES.items() if w <= end - u and d <= depth and h + 0.06 <= room]
                if not fit or rng.random() < 0.06:
                    break
                kind = fit[rng.randrange(len(fit))]
                _, w, d, h = SHAPES[kind]
                (ca, cb) = pos(u + w / 2, min(depth / 2, d / 2 + 0.05))
                top = case(kind, ca, cb, z, yaw + rng.uniform(-5, 5))
                if kind in ('suitcase', 'hard', 'vanity') and top - z + 0.3 < room and rng.random() < 0.45:
                    case('vanity', ca, cb, top + 0.001, yaw + rng.uniform(-9, 9), tagged=False)
                u += w + rng.uniform(0.03, 0.09)
        year_now[0] = '1992'
        if i < len(labels):
            k = YEARS.index(labels[i])
            (ca, cb) = pos(b0 + (i + 0.5) * width, -0.022)
            u0, v0 = (k % 2) / 2, (k // 2) / 4
            c = at(ca, cb)
            if along == 'b':
                box((c[0] - 0.012, c[1] - 0.34, F + TOP), (c[0] - 0.002, c[1] + 0.34, F + TOP + 0.18), 'll_card', (150, 140, 120))
            else:
                box((c[0] - 0.34, c[1] - 0.012, F + TOP), (c[0] + 0.34, c[1] - 0.002, F + TOP + 0.18), 'll_card', (150, 140, 120))
            if along == 'b':
                picture_on(0, c[0], c[1], F + TOP + 0.09, 0.66, 0.17, 1, 'll_years', uv=(u0, v0, u0 + 0.5, v0 + 0.25))
                if not back:                                                  # the same year for who comes from behind
                    picture_on(0, c[0] - 0.014, c[1], F + TOP + 0.09, 0.66, 0.17, -1, 'll_years', uv=(u0, v0, u0 + 0.5, v0 + 0.25))
            else:
                picture_on(1, c[1], c[0], F + TOP + 0.09, 0.66, 0.17, 1, 'll_years', uv=(u0, v0, u0 + 0.5, v0 + 0.25))


# The back wall: a year for each bay, the oldest on the left of someone who comes in.
DEEP = XF - XB
rack(DEEP - 0.6, 0.06, 7.9, 6, labels=('1987', '1987', '1988', '1988', '1989', '1989'))
# The south wall behind the double bass: the oldest ones.
rack(0.56, 6.3, 10.9, 3, along='a', labels=('OLDER', 'OLDER', '1986'), yaw=180, depth=0.55)
# A rack that stands free in the back half, open on both sides, with room to walk around it.
FREE_A = 8.35
rack(FREE_A, 1.8, 5.6, 3, depth=0.55, yaw=90, back=False, labels=('1990', '1991', '1992'))

# ------------------------------------------------------------------------------------------------------------- the opening table
TA0, TA1, TB0, TB1, TH = 5.6, 6.6, 1.9, 5.7, 0.78
rbox(TA0, TB0, TH - 0.05, TA1, TB1, TH, 'll_wood', (188, 148, 108))
for a in (TA0 + 0.06, TA1 - 0.14):
    for b in (TB0 + 0.06, TB1 - 0.14):
        rbox(a, b, 0.0, a + 0.08, b + 0.08, TH - 0.05, 'll_dark', (150, 120, 96))
rbox(TA0 + 0.1, TB0 + 0.1, 0.22, TA1 - 0.1, TB1 - 0.1, 0.25, 'll_wood', (150, 120, 90))
solid(TA0, TB0, TA1, TB1, TH)
solid(TA0 + 0.45, TB0, TA1 - 0.45, TB1, TH)                       # the check walks into a box that has only its sides
for k, b in enumerate((2.4, 3.5, 4.8)):                       # cases that wait under the table
    case(('suitcase', 'duffel', 'hard')[k], (TA0 + TA1) / 2, b, 0.25, 90 + rng.uniform(-12, 12), tagged=False)


def card_on(a, b, z, width, height, name, tilt=0.3):
    """A small card that leans back, read from the door side."""
    y0, y1 = YS + b - width / 2, YS + b + width / 2
    x0, x1 = XF - a, XF - a - height * tilt
    corners = [(x0, y0, F + z), (x0, y1, F + z), (x1, y1, F + z + height), (x1, y0, F + z + height)]
    m.face(corners, (1, 0, tilt), name, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    m.face(corners, (-1, 0, -tilt), 'll_card', (190, 170, 130))


def open_crate(a, b, z, da, db, high, colour=(190, 160, 120)):
    """A cardboard box without a lid. da and db: its size."""
    t = 0.012
    a0, a1, b0, b1 = a - da / 2, a + da / 2, b - db / 2, b + db / 2
    for q in ((a0, b0, a0 + t, b1), (a1 - t, b0, a1, b1), (a0 + t, b0, a1 - t, b0 + t), (a0 + t, b1 - t, a1 - t, b1)):
        rbox(q[0], q[1], z, q[2], q[3], z + high, 'll_card', colour)
    quad([at(a1, b0, z + 0.015), at(a1, b1, z + 0.015), at(a0, b1, z + 0.015), at(a0, b0, z + 0.015)], (0, 0, 1), 'll_card', (120, 100, 76), 0.6)


def shoe(a, b, z, yaw, colour, tall=False):
    """A shoe or a boot with its toe towards +x of its own frame: the outline from the side, made thick."""
    T = frame_of(a, b, z, yaw)
    dark = tuple(int(c * 0.45) for c in colour)
    block(T, -0.14, -0.052, 0.0, 0.145, 0.052, 0.02, (1, 1, 1), dark)
    top = 0.23 if tall else 0.105
    line = [(-0.135, 0.02), (-0.14, top), (-0.05, top), (-0.035, 0.085), (0.06, 0.07), (0.12, 0.055), (0.14, 0.02)]
    wide = (0.04, 0.04, 0.042, 0.048, 0.06, 0.05, 0.022)          # half the width at each point of the outline
    for side in (-1, 1):
        m.face([T(x, side * w, h) for (x, h), w in zip(line, wide)], T(0, side, 0) - T(0, 0, 0), 'll_plain', colour, light=0.95)
    for (x0, z0_), (x1, z1_), w0, w1 in zip(line, line[1:], wide, wide[1:]):
        normal = T(z0_ - z1_, 0, x1 - x0) - T(0, 0, 0)
        hole = z0_ == z1_ == top
        m.face([T(x0, -w0, z0_), T(x1, -w1, z1_), T(x1, w1, z1_), T(x0, w0, z0_)], normal, 'll_plain', (36, 28, 24) if hole else colour,
               light=1.0)


# Single shoes, in a crate at the south end of the table. No two alike.
open_crate(6.1, 2.35, TH, 0.7, 0.8, 0.06)
for k, colour in enumerate(((60, 46, 40), (200, 46, 36), (236, 232, 222), (150, 92, 50), (46, 90, 180), (240, 190, 40), (34, 34, 38), (220, 100, 150))):
    shoe(5.93 + 0.33 * (k % 2), 2.08 + 0.18 * (k // 2) + 0.03 * (k % 2), TH + 0.018, 180 * (k % 2) + 28 + rng.uniform(-14, 14), colour, tall=k in (3, 6))
card_on(5.62, 2.35, TH + 0.012, 0.5, 0.125, 'll_shoes')


def globe(a, b, z, scene_colour):
    c = np.array(at(a, b, z))
    rod(c, c + (0, 0, 0.035), 0.05, 'll_dark', (170, 110, 80), 8)
    rod(c + (0, 0, 0.035), c + (0, 0, 0.075), 0.006, 'll_plain', (90, 70, 50), 4)
    rod(c + (0, 0, 0.055), c + (0, 0, 0.105), 0.028, 'll_plain', scene_colour, 5, end_radius=0.002)
    for z0_, z1_, r0, r1 in ((0.035, 0.07, 0.045, 0.056), (0.07, 0.11, 0.056, 0.045), (0.11, 0.132, 0.045, 0.014)):
        g.rod(c + (0, 0, z0_), c + (0, 0, z1_), r0, CLEAR, sides=8, caps=False, end_radius=r1)


for k, colour in enumerate(((40, 120, 60), (200, 60, 50), (240, 240, 250), (60, 90, 170), (220, 170, 60), (40, 120, 60))):
    globe(5.92 + 0.3 * (k % 2), 3.02 + 0.13 * (k // 2) + 0.05 * (k % 2), TH, colour)
card_on(5.62, 3.15, TH + 0.012, 0.36, 0.09, 'll_globes')

# The teeth in a glass.
c = np.array(at(5.86, 3.75, TH))
g.rod(c, c + (0, 0, 0.14), 0.05, CLEAR, sides=10, caps=False, end_radius=0.06)
for z, turn_ in ((0.035, 0), (0.065, 0)):
    for k in range(6):
        a_ = math.radians(-75 + 30 * k)
        q = c + (0.03 * math.cos(a_), 0.032 * math.sin(a_), z)
        m.box(tuple(q - (0.006, 0.007, 0.0)), tuple(q + (0.006, 0.007, 0.018)), 'll_plain', (246, 242, 222))
    m.box(tuple(c + (-0.012, -0.03, z - 0.01 if z < 0.05 else z + 0.018)), tuple(c + (0.028, 0.03, z if z < 0.05 else z + 0.028)), 'll_plain', (206, 100, 110))
card_on(5.63, 3.75, TH + 0.002, 0.24, 0.12, 'll_teeth')

# Wedding rings in an egg box, its lid open behind.
ea, eb = 5.98, 4.22
rbox(ea - 0.11, eb - 0.19, TH, ea + 0.11, eb + 0.19, TH + 0.035, 'll_plain', (170, 154, 122))
quad([at(ea + 0.11, eb - 0.19, TH + 0.035), at(ea + 0.11, eb + 0.19, TH + 0.035), at(ea + 0.19, eb + 0.19, TH + 0.2), at(ea + 0.19, eb - 0.19, TH + 0.2)],
     (1, 0, 0.45), 'll_plain', (182, 166, 134), 0.6)
quad([at(ea + 0.11, eb - 0.19, TH + 0.035), at(ea + 0.11, eb + 0.19, TH + 0.035), at(ea + 0.19, eb + 0.19, TH + 0.2), at(ea + 0.19, eb - 0.19, TH + 0.2)],
     (-1, 0, -0.45), 'll_plain', (156, 142, 114), 0.6)
for i in range(2):
    for j in range(5):
        c = np.array(at(ea - 0.05 + 0.1 * i, eb - 0.14 + 0.07 * j, TH + 0.036))
        quad([c + (dx, dy, 0) for dx, dy in ((0.028, 0), (0, 0.028), (-0.028, 0), (0, -0.028))], (0, 0, 1), 'll_plain', (100, 100, 96))
        if (i, j) != (1, 3):
            ring = [(0.02 * math.cos(q), 0.02 * math.sin(q)) for q in np.arange(7) * math.pi / 3]
            gold = (250, 204, 80) if (i + j) % 3 else (232, 232, 240)
            for (x0, y0), (x1, y1) in zip(ring, ring[1:]):
                quad([c + (x0, y0, 0.006), c + (x1, y1, 0.006), c + (x1 * 0.6, y1 * 0.6, 0.008), c + (x0 * 0.6, y0 * 0.6, 0.008)], (0, 0, 1), 'll_plain', gold)
for j in range(4):                                                                        # the points of an egg box between the cups
    c = np.array(at(ea, eb - 0.105 + 0.07 * j, TH + 0.036))
    base = [c + (dx, dy, 0) for dx, dy in ((-0.022, -0.022), (0.022, -0.022), (0.022, 0.022), (-0.022, 0.022))]
    for (x, y), c0, c1 in zip(((0, -1), (1, 0), (0, 1), (-1, 0)), base, base[1:] + base[:1]):
        m.face([c0, c1, c + (0, 0, 0.042)], (x, y, 0.5), 'll_plain', (158, 146, 120), light=0.9)
card_on(5.66, 4.22, TH + 0.002, 0.36, 0.09, 'll_rings')

# One case that is being opened, its lid up, with clothes in it.
oa, ob = 6.05, 5.1
T = frame_of(oa, ob, TH, 90)
block(T, -0.34, -0.23, 0.0, 0.34, 0.23, 0.12, (0, 1, 1), (96, 130, 110))
sheet_face(T, [(-0.34, 0.23, 0.12), (0.34, 0.23, 0.12), (0.34, 0.34, 0.55), (-0.34, 0.34, 0.55)], 1, (214, 200, 160), (0, -0.97, 0.25))
sheet_face(T, [(0.34, 0.255, 0.12), (-0.34, 0.255, 0.12), (-0.34, 0.365, 0.55), (0.34, 0.365, 0.55)], 7, (96, 130, 110), (0, 0.97, -0.25))
for x0, y0, x1, y1, z, colour in ((-0.3, -0.19, 0.02, 0.05, 0.155, (200, 60, 60)), (0.04, -0.2, 0.3, 0.14, 0.145, (232, 230, 220)),
                                  (-0.28, 0.03, 0.1, 0.19, 0.17, (60, 80, 130)), (-0.05, -0.12, 0.2, 0.02, 0.19, (230, 180, 60))):
    block(T, x0, y0, 0.12, x1, y1, z, (2, 2, 2), colour)
# A magnifying glass and the ledger.
rbox(5.66, 5.45, TH, 5.9, 5.66, TH + 0.03, 'll_dark', (90, 130, 90))
rrod((6.4, 5.5, TH + 0.012), (6.4, 5.62, TH + 0.012), 0.012, 'll_dark', (120, 90, 70))
ring = [at(6.4 + 0.05 * math.cos(q), 5.45 + 0.05 * math.sin(q), TH + 0.012) for q in np.arange(9) * math.pi / 4]
for q0, q1 in zip(ring, ring[1:]):
    rod(q0, q1, 0.006, 'll_steel', (210, 180, 110), 4, caps=False)


# ------------------------------------------------------------------------------------------------------------- umbrellas, the bass, the penguin
def umbrella(a, b, lean_a, lean_b, colour, high=0.95):
    foot, top = np.array(at(a, b, 0.04)), np.array(at(a + lean_a, b + lean_b, high))
    way = top - foot
    rod(foot, foot + way * 0.1, 0.008, 'll_steel', (180, 180, 180), 4)
    rod(foot + way * 0.1, foot + way * 0.3, 0.012, 'll_plain', colour, 6, end_radius=0.05, caps=False)
    rod(foot + way * 0.3, foot + way * 0.86, 0.05, 'll_plain', colour, 6, end_radius=0.012, caps=False)
    rod(foot + way * 0.86, top, 0.01, 'll_dark', (150, 100, 70), 4)
    rod(top, top + (0.06, 0, 0.03), 0.014, 'll_dark', (150, 100, 70), 4)
    rod(top + (0.06, 0, 0.03), top + (0.085, 0, -0.03), 0.014, 'll_dark', (150, 100, 70), 4)


# A stand at the north end of the table.
ua, ub = 6.1, 6.15
rod(at(ua, ub), at(ua, ub, 0.5), 0.17, 'll_steel', (120, 90, 70), 10, caps=False, end_radius=0.2, inside=True)
quad([at(ua + 0.12, ub - 0.12, 0.02), at(ua + 0.12, ub + 0.12, 0.02), at(ua - 0.12, ub + 0.12, 0.02), at(ua - 0.12, ub - 0.12, 0.02)], (0, 0, 1), 'll_dark', (80, 70, 60))
for k, colour in enumerate(((30, 30, 34), (190, 40, 40), (40, 70, 150), (30, 30, 34), (220, 190, 60), (60, 120, 80))):
    q = k * math.pi / 3
    umbrella(ua + 0.06 * math.cos(q), ub + 0.06 * math.sin(q), 0.11 * math.cos(q), 0.11 * math.sin(q), colour, 0.93 + 0.03 * (k % 3))
solid(ua - 0.2, ub - 0.2, ua + 0.2, ub + 0.2, 1.0)


def double_bass(a, b, yaw):
    """A double bass that leans a little back, its front at -y of its own frame."""
    base = frame_of(a, b, 0.0, yaw)
    T = lambda x, y, z: base(x, y + z * 0.09, z)
    half = [(0.0, 0.16), (0.2, 0.17), (0.32, 0.27), (0.34, 0.44), (0.29, 0.57), (0.19, 0.64), (0.17, 0.74), (0.19, 0.84), (0.27, 0.93),
            (0.265, 1.06), (0.19, 1.17), (0.07, 1.23), (0.0, 1.25)]
    wood, edge = (186, 100, 46), (110, 56, 28)
    for (x0, z0_), (x1, z1_) in zip(half, half[1:]):
        for s in (-1, 1):
            for y, ny in ((-0.1, -1), (0.1, 1)):
                corners = [(0, z0_), (s * x0, z0_), (s * x1, z1_), (0, z1_)]
                corners = [c for c, before in zip(corners, corners[-1:] + corners[:-1]) if c != before]   # a point twice gives a hole
                m.face([T(x, y, z) for x, z in corners], T(0, ny, 0) - T(0, 0, 0), 'll_wood', wood, tile=0.7,
                       light=1.0 if ny < 0 else 0.8)
            nx, nz = s * (z1_ - z0_), -(x1 - x0)
            m.face([T(s * x0, -0.1, z0_), T(s * x0, 0.1, z0_), T(s * x1, 0.1, z1_), T(s * x1, -0.1, z1_)], T(nx, 0, nz) - T(0, 0, 0), 'll_dark', edge, light=0.9)

    def strip(x0, z0_, x1, z1_, w0, w1, y0, y1, colour, texture='ll_plain'):
        m.face([T(x0 - w0, y0, z0_), T(x0 + w0, y0, z0_), T(x1 + w1, y1, z1_), T(x1 - w1, y1, z1_)], T(0, -1, 0) - T(0, 0, 0), texture, colour)

    strip(0, 0.74, 0, 1.52, 0.038, 0.03, -0.14, -0.13, (26, 22, 22))          # the finger board
    strip(0, 0.22, 0, 0.44, 0.022, 0.05, -0.108, -0.135, (30, 26, 26))        # the tail piece
    for s in (-1, 1):
        strip(s * 0.14, 0.42, s * 0.12, 0.66, 0.009, 0.009, -0.102, -0.102, (30, 18, 12))     # the sound holes
    strip(0, 0.555, 0, 0.6, 0.075, 0.06, -0.145, -0.145, (226, 190, 130))      # the bridge
    for x in (-0.024, -0.008, 0.008, 0.024):
        strip(x * 0.8, 0.44, x, 1.52, 0.0025, 0.0025, -0.16, -0.145, (222, 222, 210))
    for z0_, z1_, y0, y1, w in ((1.2, 1.55, -0.1, -0.1, 0.036), (1.55, 1.78, -0.1, -0.08, 0.03)):
        for s in (-1, 1):
            m.face([T(s * w, y0, z0_), T(s * w, y0 + 0.07, z0_), T(s * w, y1 + 0.07, z1_), T(s * w, y1, z1_)], T(s, 0, 0) - T(0, 0, 0), 'll_wood', edge)
        for y, ny in ((0.0, -1), (0.07, 1)):
            m.face([T(-w, y0 + y, z0_), T(w, y0 + y, z0_), T(w, y1 + y, z1_), T(-w, y1 + y, z1_)], T(0, ny, 0) - T(0, 0, 0), 'll_wood', edge)
    rod(T(-0.035, -0.06, 1.82), T(0.035, -0.06, 1.82), 0.06, 'll_wood', edge, 8)       # the scroll
    for z in (1.6, 1.68):
        rod(T(-0.11, -0.055, z), T(0.11, -0.055, z), 0.011, 'll_steel', (200, 200, 200), 5)
    rod(base(0, 0, 0.0), T(0, 0, 0.17), 0.012, 'll_steel', (190, 190, 190), 5)
    hook, iron = 1.45, (70, 70, 76)
    neck = T(0, 0.05, hook)
    wall = np.array((neck[0], YS, neck[2]))
    m.box((wall[0] - 0.09, YS, wall[2] - 0.07), (wall[0] + 0.09, YS + 0.025, wall[2] + 0.07), 'll_dark', (150, 118, 90))    # the plate
    rod(wall, neck, 0.018, 'll_steel', iron, 6)                                                                      # the arm
    rod(T(-0.062, 0.05, hook), T(0.062, 0.05, hook), 0.016, 'll_steel', iron, 5)                                        # the fork
    for side in (-1, 1):
        rod(T(side * 0.055, 0.06, hook), T(side * 0.055, -0.125, hook), 0.014, 'll_steel', iron, 5)


# The bass stands before the south wall, between the auction and the oldest shelves, turned a little to the door.
double_bass(5.3, 0.5, 148)
solid(4.95, 0.2, 5.65, 0.8, 1.8)


def penguin(a, b, z, yaw):
    T = frame_of(a, b, z, yaw)
    black, white, orange = (40, 44, 56), (240, 238, 228), (240, 150, 40)
    rings = ((0.02, 0.1), (0.1, 0.15), (0.24, 0.16), (0.36, 0.125), (0.44, 0.075), (0.49, 0.085), (0.56, 0.08), (0.61, 0.03))
    for (z0_, r0), (z1_, r1) in zip(rings, rings[1:]):
        for k in range(10):
            q0, q1 = (k - 0.5) * math.pi / 5 - math.pi / 2, (k + 0.5) * math.pi / 5 - math.pi / 2
            belly = k in (9, 0, 1) and z1_ <= 0.45
            pts = [T(r0 * math.cos(q0), r0 * math.sin(q0), z0_), T(r0 * math.cos(q1), r0 * math.sin(q1), z0_),
                   T(r1 * math.cos(q1), r1 * math.sin(q1), z1_), T(r1 * math.cos(q0), r1 * math.sin(q0), z1_)]
            mid = (q0 + q1) / 2
            m.face(pts, T(math.cos(mid), math.sin(mid), (r0 - r1) / (z1_ - z0_)) - T(0, 0, 0), 'll_plain', white if belly else black)
    m.face([T(0.03 * math.cos(q), 0.03 * math.sin(q), 0.61) for q in np.arange(10) * math.pi / 5], (0, 0, 1), 'll_plain', black)
    rod(T(0, -0.07, 0.515), T(0, -0.16, 0.5), 0.028, 'll_plain', orange, 6, end_radius=0.004)          # the beak
    for s in (-1, 1):
        rod(T(s * 0.035, -0.072, 0.555), T(s * 0.038, -0.086, 0.557), 0.016, 'll_plain', white, 6)     # eyes
        rod(T(s * 0.036, -0.086, 0.556), T(s * 0.037, -0.092, 0.556), 0.008, 'll_plain', (10, 10, 12), 5)
        rod(T(s * 0.14, 0, 0.34), T(s * 0.205, -0.02, 0.12), 0.035, 'll_plain', black, 5, end_radius=0.008)    # flippers
        block(T, s * 0.06 - 0.045, -0.19, 0.0, s * 0.06 + 0.045, -0.06, 0.025, (1, 1, 1), orange)
    pts = [T(-0.02, -0.156, 0.2), T(0.06, -0.156, 0.2), T(0.06, -0.15, 0.262), T(-0.02, -0.15, 0.262)]  # its tag, on the belly
    m.face(pts, T(0, -1, 0) - T(0, 0, 0), 'll_tags', uv=tag_uv(), light=1.0)
    for start, end in (((0.0, -0.076, 0.448), (0.01, -0.126, 0.36)), ((0.01, -0.126, 0.36), (0.02, -0.151, 0.262))):    # the string
        rod(T(*start), T(*end), 0.003, 'll_plain', (150, 60, 40), 4, caps=False)


# In the south window: two trunks, and the penguin on them, looking at the street.
case('trunk', 0.42, 3.55, 0.0, 90, (150, 92, 52))
case('hard', 0.4, 4.6, 0.0, 84, (62, 100, 140))
case('hat', 0.4, 5.3, 0.0, 90, (178, 62, 48), tagged=False)
top = case('suitcase', 0.42, 3.55, 0.485, 96, (214, 186, 130), tagged=False)
penguin(0.4, 4.6, 0.45, 128)
solid(0.12, 3.0, 0.7, 5.55, 1.0)

# ------------------------------------------------------------------------------------------------------------- the parachute
# It hangs open under the ceiling over the table, red and white, with its cords down to the pack.
pa, pb = 6.1, 3.8
hub = np.array(at(pa, pb, 3.13))
ring = [at(pa + 0.62 * math.cos(q), pb + 1.55 * math.sin(q), 2.78 + 0.06 * (k % 2)) for k, q in enumerate(np.arange(13) * math.pi / 6)]
mid = [at(pa + 0.45 * math.cos(q), pb + 1.1 * math.sin(q), 3.05) for q in np.arange(13) * math.pi / 6]
for k in range(12):
    colour = (220, 66, 44) if k % 2 else (240, 236, 224)
    for corners in ((ring[k], ring[k + 1], mid[k + 1], mid[k]), (mid[k], mid[k + 1], tuple(hub))):
        for up in (1, -1):
            m.face(corners, (0, 0, up), 'll_plain', colour, light=1.0 if up > 0 else 0.86)
    if k % 2 == 0:
        rod(ring[k], at(pa, pb, 2.42), 0.004, 'll_plain', (230, 228, 220), 3, caps=False)
for side in (-1, 1):                                                                       # the harness: two loops of webbing
    loop = [(0.0, 2.42), (0.11, 2.3), (0.11, 2.12), (0.02, 2.06), (0.02, 2.24), (0.0, 2.42)]
    for (b0, z0_), (b1, z1_) in zip(loop, loop[1:]):
        rod(at(pa, pb + side * b0, z0_), at(pa, pb + side * b1, z1_), 0.014, 'll_plain', (96, 112, 66), 4, caps=False)
tag(frame_of(pa - 0.03, pb, 2.26, 90), 0, 0, 0.04)

# ------------------------------------------------------------------------------------------------------------- the clothes rail
RA0, RA1, RB = 5.0, 7.9, 8.95
for a in (RA0, RA1):
    rrod((a, RB, 0.02), (a, RB, 1.72), 0.022, 'll_steel', (150, 150, 156))
    rrod((a, RB - 0.3, 0.02), (a, RB + 0.3, 0.02), 0.022, 'll_steel', (150, 150, 156))
rrod((RA0, RB, 1.72), (RA1, RB, 1.72), 0.018, 'll_steel', (170, 170, 176))
CLOTHES = ((150, 110, 70), (60, 70, 100), (180, 50, 50), (226, 222, 210), (70, 100, 70), (40, 40, 46), (220, 170, 70), (130, 80, 120), (100, 140, 170))
a = RA0 + 0.14
k = 0
while a < RA1 - 0.1:
    colour = CLOTHES[(k * 4) % 9]
    long_, half = (0.95, 0.24) if k % 3 else (0.7, 0.23)
    rrod((a, RB, 1.72), (a, RB, 1.62), 0.005, 'll_steel', (200, 200, 200), sides=3)
    for t in (-0.02, 0.02):
        face = [at(a + t, RB - 0.07, 1.62), at(a + t, RB - half, 1.52), at(a + t, RB - half + 0.04, 1.62 - long_), at(a + t, RB + half - 0.04, 1.62 - long_),
                at(a + t, RB + half, 1.52), at(a + t, RB + 0.07, 1.62)]
        m.face(face, (-math.copysign(1, t), 0, 0), 'll_plain', colour, light=0.95)
    dim = tuple(int(c * 0.72) for c in colour)
    for t, side in ((t, side) for t in (-0.023, 0.023) for side in (-1, 1)):
        arm = [at(a + t, RB + side * (half - 0.075), 1.52), at(a + t, RB + side * half, 1.51), at(a + t, RB + side * (half - 0.005), 0.98),
               at(a + t, RB + side * (half - 0.07), 0.98)]
        m.face(arm, (-math.copysign(1, t), 0, 0), 'll_plain', dim, light=0.95)
    edges = ((RB - 0.07, 1.62), (RB - half, 1.52), (RB - half + 0.04, 1.62 - long_), (RB + half - 0.04, 1.62 - long_), (RB + half, 1.52), (RB + 0.07, 1.62))
    for (b0, z0_), (b1, z1_) in zip(edges, edges[1:] + edges[:1]):
        nb, nz = -(z1_ - z0_), b1 - b0
        if nb * ((b0 + b1) / 2 - RB) + nz * ((z0_ + z1_) / 2 - 1.25) < 0:
            nb, nz = -nb, -nz
        m.face([at(a - 0.02, b0, z0_), at(a + 0.02, b0, z0_), at(a + 0.02, b1, z1_), at(a - 0.02, b1, z1_)], (0, nb, nz), 'll_plain', colour, light=0.8)
    a += rng.uniform(0.13, 0.19)
    k += 1
solid(RA0 - 0.05, RB - 0.3, RA1 + 0.05, RB + 0.3, 1.75)

# ------------------------------------------------------------------------------------------------------------- what came in this week
# A baggage cart from the airport with cases that nobody has opened yet, and a pile of hat boxes by the way in.
CAA, CAB = 9.4, 7.7                          # the middle of the cart
for a in (CAA - 0.35, CAA + 0.35):
    for b in (CAB - 0.6, CAB + 0.6):
        rrod((a - 0.045, b, 0.105), (a + 0.045, b, 0.105), 0.105, 'll_plain', (20, 20, 22), sides=9)
        rrod((a, b, 0.105), (a, b, 0.21), 0.03, 'll_steel', (150, 150, 156))
rbox(CAA - 0.42, CAB - 0.72, 0.2, CAA + 0.42, CAB + 0.72, 0.26, 'll_plain', (206, 160, 44))
for b in (CAB - 0.7, CAB + 0.7):
    for a in (CAA - 0.38, CAA + 0.38):
        rrod((a, b, 0.26), (a, b, 1.15), 0.018, 'll_steel', (206, 160, 44))
    rrod((CAA - 0.38, b, 1.15), (CAA + 0.38, b, 1.15), 0.018, 'll_steel', (206, 160, 44))
top = case('trunk', CAA - 0.02, CAB - 0.22, 0.26, 4, (96, 60, 40))
case('hat', CAA, CAB - 0.28, top + 0.001, 0, (214, 186, 130), tagged=False)
case('suitcase', CAA - 0.22, CAB + 0.42, 0.26, -92, (62, 100, 140))
case('hard', CAA + 0.06, CAB + 0.43, 0.26, -88, (178, 62, 48))
case('duffel', CAA + 0.29, CAB + 0.3, 0.26, 93, (70, 110, 76))
solid(CAA - 0.45, CAB - 0.76, CAA + 0.45, CAB + 0.76, 1.15)
solid(CAA - 0.05, CAB - 0.76, CAA + 0.05, CAB + 0.76, 1.15)
# The hat boxes, one on the other, in the corner south of the window, out of the way of who comes in.
top = 0.0
for k, (scale, colour) in enumerate(((1.45, (168, 92, 128)), (1.2, (110, 170, 166)), (1.0, (226, 220, 196)), (0.8, (188, 70, 56)))):
    top = case('hat', 0.82, 1.45 + 0.012 * k, top + (0.0 if not k else 0.004), 12 * k + 40, colour, scale=scale, tagged=False)
solid(0.54, 1.17, 1.1, 1.73, 1.0)

# ------------------------------------------------------------------------------------------------------------- the counter
CA, CB = 3.1, 8.3                           # the clerk's edge of the counter, along the north wall
sets.counter(p, at(CA, CB), 270, width=2.1, height=1.0, front='ll_dark', front_colour=(176, 130, 92), top_colour=(150, 116, 88), style='panels', till=True,
             items=(), seed=5)
# The telephone and the call book, at the far end of the counter, for the clerk.
def dial_telephone(a, b, z):
    """A black desk telephone, its dial towards the clerk."""
    T = frame_of(a, b, z, 180)
    black, cream = (14, 14, 18), (232, 226, 208)
    profile = [(-0.1, 0.002), (-0.1, 0.03), (0.025, 0.088), (0.095, 0.088), (0.1, 0.002)]              # seen from the side: y, height
    for side in (-1, 1):
        m.face([T(side * 0.1, y, h) for y, h in profile], T(side, 0, 0) - T(0, 0, 0), 'll_plain', black, light=0.8)
    for (y0, h0), (y1, h1) in zip(profile, profile[1:]):
        normal = T(0, h0 - h1, y1 - y0) - T(0, 0, 0)
        m.face([T(-0.1, y0, h0), T(0.1, y0, h0), T(0.1, y1, h1), T(-0.1, y1, h1)], normal, 'll_plain', black, light=1.0 if normal[2] > 0 else 0.75)
    slope = np.array((0.125, 0.058)) / math.hypot(0.125, 0.058)                                         # up the sloping front: y, height
    normal = np.array((0.0, -slope[1], slope[0]))

    def on_dial(u, v, lift):
        x, y, h = np.array((u, -0.04 + v * slope[0], 0.0578 + v * slope[1])) + normal * lift
        return T(x, y, h)

    def disc(u, v, radius, lift, colour, sides):
        m.face([on_dial(u + radius * math.cos(q), v + radius * math.sin(q), lift) for q in np.arange(sides) * 2 * math.pi / sides],
               T(*normal) - T(0, 0, 0), 'll_plain', colour, light=1.0)

    disc(0, 0, 0.056, 0.003, cream, 14)
    for k in range(10):                                                                                # the finger holes
        q = -0.3 + k * 0.52
        disc(0.038 * math.cos(q), 0.038 * math.sin(q), 0.0095, 0.005, black, 6)
    disc(0, 0, 0.019, 0.005, (190, 60, 50), 8)
    for x in (-0.05, 0.05):                                                                             # the two rests
        rod(T(x, 0.06, 0.088), T(x, 0.06, 0.114), 0.012, 'll_plain', black, 6)
    rod(T(-0.095, 0.06, 0.133), T(0.095, 0.06, 0.133), 0.017, 'll_plain', black, 7)                      # the receiver
    for side in (-1, 1):
        rod(T(side * 0.108, 0.06, 0.096), T(side * 0.104, 0.06, 0.142), 0.034, 'll_plain', black, 8, end_radius=0.024)
    cord = [(-0.112, 0.06, 0.098)] + [(-0.14 - 0.012 * (k % 2), 0.05 - 0.02 * k, max(0.008, 0.07 - 0.024 * k)) for k in range(6)] + [(-0.1, -0.075, 0.015)]
    for start, end in zip(cord, cord[1:]):
        rod(T(*start), T(*end), 0.005, 'll_plain', black, 3, caps=False)


dial_telephone(3.95, 8.0, 1.0)
T = frame_of(3.5, 8.02, 1.003, 180)          # read from the side of the clerk
m.face([T(-0.11, -0.13, 0.004), T(0.11, -0.13, 0.004), T(0.11, 0.11, 0.004), T(-0.11, 0.11, 0.004)], (0, 0, 1), 'll_calls',
       uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
rod(at(3.34, 7.88, 1.015), at(3.34, 8.08, 1.015), 0.008, 'll_plain', (200, 40, 30), 5)
# A bell and a jar of loose keys for the customers.
c = np.array(at(2.3, 7.82, 1.0))
rod(c, c + (0, 0, 0.015), 0.07, 'll_dark', (90, 80, 70), 10)
rod(c + (0, 0, 0.015), c + (0, 0, 0.065), 0.055, 'll_steel', (250, 220, 130), 10, end_radius=0.015)
c = np.array(at(2.72, 7.82, 1.0))
g.rod(c, c + (0, 0, 0.18), 0.075, CLEAR, sides=10, caps=False)
for k in range(14):
    q, z = k * 2.4, 0.01 + 0.006 * k
    rod(c + (0.04 * math.cos(q), 0.04 * math.sin(q), z), c + (-0.04 * math.cos(q + 0.7), -0.04 * math.sin(q + 0.7), z + 0.01), 0.006, 'll_steel',
        ((220, 180, 90), (210, 210, 220))[k % 2], 4)
# Behind the clerk, on the north wall: the notice, the prices, a photograph of the airport.
picture_on(1, YN - 0.012, XF - 3.4, F + 2.45, 1.9, 0.48, -1, 'll_claims', frame=(120, 90, 66))
picture_on(1, YN - 0.012, XF - 4.45, F + 1.72, 0.72, 0.72, -1, 'll_prices', frame=(120, 90, 66))
picture_on(1, YN - 0.012, XF - 3.1, F + 1.72, 1.05, 0.55, -1, 'll_photo', frame=(100, 72, 50))

# ------------------------------------------------------------------------------------------------------------- the case on its chair
KA, KB = 10.35, 8.85
case('suitcase', KA, KB + 0.02, 0.612, 0, (134, 80, 44), scale=0.9, tagged=False)
# Its card hangs on a string before the seat, large enough to read.
x, y = XF - KA, YS + KB - 0.245
m.face([(x - 0.15, y, F + 0.19), (x + 0.15, y, F + 0.19), (x + 0.15, y, F + 0.415), (x - 0.15, y, F + 0.415)], (0, -1, 0), 'll_keep',
       uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
# The feather duster, feathers down, with the end of its stick against the side of the seat.
end, head = np.array(at(KA - 0.255, KB - 0.12, 0.6)), np.array(at(KA - 0.47, KB - 0.2, 0.23))
way = (head - end) / np.linalg.norm(head - end)
rod(end, head, 0.014, 'll_wood', (210, 150, 90), 5)
rod(head - way * 0.03, head + way * 0.02, 0.024, 'll_plain', (190, 40, 36), 6)
across = np.cross(way, (0, 0, 1.0))
across /= np.linalg.norm(across)
other = np.cross(way, across)
for ring, (length, spread_, colour) in enumerate(((0.17, 0.11, (146, 104, 66)), (0.23, 0.07, (196, 160, 112)))):
    for k in range(7):
        q = 2 * math.pi * (k + ring / 2) / 7
        out = across * math.cos(q) + other * math.sin(q)
        side = np.cross(way, out)
        root, tip = head, head + way * length + out * spread_
        belly = head + way * length * 0.55 + out * spread_ * 0.95
        for up in (1, -1):
            m.face([root, belly + side * 0.028, tip, belly - side * 0.028], out * up, 'll_plain', colour, light=0.95 if up > 0 else 0.75)
m.solid(at(KA - 0.22, KB - 0.3, 0.0), at(KA - 0.62, KB - 0.05, 0.65))
picture_on(1, YN - 0.012, XF - KA, F + 1.75, 0.8, 0.4, -1, 'll_air', frame=(100, 72, 50))

# ------------------------------------------------------------------------------------------------------------- the auction corner
# A small desk with a hammer before the blackboard on the south wall, and two rows of folding chairs that look at it.
DA, DB = 2.55, 1.05                          # the middle of the desk
rbox(DA - 0.5, DB - 0.28, 0.0, DA + 0.5, DB + 0.28, 0.98, 'll_dark', (168, 122, 86))
rbox(DA - 0.55, DB - 0.32, 0.98, DA + 0.55, DB + 0.33, 1.02, 'll_wood', (180, 140, 100))
solid(DA - 0.55, DB - 0.32, DA + 0.55, DB + 0.33, 1.02)
picture_on(1, at(0, DB + 0.292)[1], XF - DA, F + 0.66, 0.8, 0.2, 1, 'll_desk')
rbox(DA + 0.12, DB - 0.02, 1.02, DA + 0.26, DB + 0.12, 1.035, 'll_dark', (90, 60, 40))          # the block
rrod((DA + 0.15, DB + 0.02, 1.065), (DA + 0.25, DB + 0.02, 1.065), 0.032, 'll_wood', (210, 150, 90), sides=8)    # the hammer
rrod((DA + 0.2, DB + 0.02, 1.065), (DA - 0.02, DB + 0.16, 1.035), 0.012, 'll_wood', (210, 150, 90), sides=5)
rbox(DA - 0.34, DB - 0.08, 1.02, DA - 0.08, DB + 0.16, 1.045, 'll_plain', (238, 232, 214))        # the list of lots
picture_on(1, YS + 0.012, XF - DA, F + 1.85, 1.5, 1.1, 1, 'll_board', frame=(150, 110, 76))
ROWS, SEATS = (2.3, 3.5), (1.7, 2.5, 3.3)
quad([at(3.75, 0.5, 0.006), at(1.25, 0.5, 0.006), at(1.25, 3.95, 0.006), at(3.75, 3.95, 0.006)], (0, 0, 1), 'll_carpet', (150, 90, 80), 1.6)

# ------------------------------------------------------------------------------------------------------------- the furniture of the game
R = sets.Set(p, 'furniture', (0, 0, F), 270, 0)          # its frame is that of the building, from our floor


def auction_chair(a, b, colour, back):
    """A wooden chair of our own with its front to the south, to the desk. back: how the back of it is made. No two chairs are alike, because
    they were lost and found too."""
    def part(a0, b0, z0, a1, b1, z1, skip=''):
        m.box(at(a1, b0, z0), at(a0, b1, z1), 'll_wood', colour, skip=skip)

    part(a - 0.22, b - 0.22, 0.40, a + 0.22, b + 0.22, 0.45)
    for da in (-0.19, 0.19):
        part(a + da - 0.022, b - 0.205, 0.0, a + da + 0.022, b - 0.161, 0.40, 'zZ')            # the front leg
        part(a + da - 0.022, b + 0.17, 0.0, a + da + 0.022, b + 0.214, 0.40, 'zZ')             # the back leg, and the post over the seat
        part(a + da - 0.022, b + 0.17, 0.45, a + da + 0.022, b + 0.214, 0.93, 'z')
    if back == 'slats':
        for z0, z1 in ((0.60, 0.68), (0.79, 0.91)):
            part(a - 0.168, b + 0.178, z0, a + 0.168, b + 0.206, z1)
    elif back == 'rail':
        part(a - 0.168, b + 0.178, 0.82, a + 0.168, b + 0.206, 0.93)
        for da in (-0.09, 0.0, 0.09):
            part(a + da - 0.018, b + 0.182, 0.45, a + da + 0.018, b + 0.202, 0.82, 'zZ')
    elif back == 'panel':
        part(a - 0.168, b + 0.178, 0.66, a + 0.168, b + 0.206, 0.89)
    elif back == 'splat':
        part(a - 0.168, b + 0.178, 0.83, a + 0.168, b + 0.206, 0.93)
        part(a - 0.055, b + 0.18, 0.45, a + 0.055, b + 0.204, 0.83, 'zZ')
    elif back == 'ladder':
        for z0 in (0.56, 0.70, 0.84):
            part(a - 0.168, b + 0.178, z0, a + 0.168, b + 0.206, z0 + 0.06)
    else:                                                                                      # 'crown': a wide top that stands out
        part(a - 0.235, b + 0.166, 0.84, a + 0.235, b + 0.218, 0.95)
        part(a - 0.168, b + 0.178, 0.64, a + 0.168, b + 0.206, 0.70)
    m.solid(at(a + 0.22, b - 0.22, 0.0), at(a - 0.22, b + 0.22, 0.45))
    m.solid(at(a + 0.22, b + 0.165, 0.45), at(a - 0.22, b + 0.22, 0.95))


CHAIRS = iter((((86, 132, 180), 'slats'), ((206, 84, 62), 'rail'), ((226, 188, 80), 'panel'),
               ((96, 150, 100), 'ladder'), ((214, 208, 190), 'crown'), ((140, 96, 70), 'splat')))
for b in ROWS:
    for a in SEATS:
        auction_chair(a, b, *next(CHAIRS))
keeper = R.game(2120, XF - KA, YS + KB, spin=90)             # its front to the south, into the room
m.solid(at(KA + 0.24, KB - 0.24, 0.0), at(KA - 0.24, KB + 0.24, 0.48))
m.solid(at(KA + 0.22, KB - 0.05, 0.48), at(KA - 0.22, KB + 0.27, 1.0))
draw_tags()
m.make()
g.make(glass=True)
p.wall_sign([front.part()], (0, 0, 0), name='ar_ll_front')

sets.ceiling_lamps(p, at(2.6, 4.75), 270, H, columns=2, rows=2, spacing=(2.6, 4.2), style='panel')
sets.ceiling_lamps(p, at(8.0, 4.75), 270, H, columns=2, rows=2, spacing=(3.2, 4.2), style='panel', seed=2)

# ------------------------------------------------------------------------------------------------------------- the door
p.door('shop', (face_x(HINGE) - 0.12, HINGE, F), 90)
p.opening((XF, DOOR[0], F), (face_x(HINGE) + 0.015, DOOR[1], DOOR_TOP - 0.04), axis=0)

# ------------------------------------------------------------------------------------------------------------- the zone
a, b = p.world((XB - 0.2, YS - 0.2, F - 1))[0], p.world((93.0, YN + 0.2, CL + 0.4))[0]
p.ini = '''[Indoor.LostLuggageLV]
; a part of the airport terminal that never had an enex
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
NameText=Lost Luggage
Sky=4
Windows=1
''' % (*a, *b)

p.explain('window: marinawindow1_256', 'the rest of the painted band is the other side of the corner, behind the fence of the airfield')

# ------------------------------------------------------------------------------------------------------------- the people
# Ruth runs the shop. Benny opens the cases. A collector sits in the auction corner, and a woman looks through the shelves.
h = life.Home(p)


def point(name, a, b):
    h.point(name, *at(a, b))


for name, a, b in (('street', -4.2, 7.05), ('step', -0.6, 7.05), ('in', 1.2, 7.05), ('hall', 4.8, 7.0), ('clerk_way', 4.55, 9.1),
                   ('desk_way', 4.4, 3.9), ('desk_side', 3.55, 0.42), ('table_way', 4.9, 7.2), ('table_back', 7.45, 6.6),
                   ('work', 7.45, 4.6), ('shelf_way', 10.45, 6.6), ('shelves', 10.4, 3.6), ('row', 4.25, 3.5)):
    point(name, a, b)
h.link('street', 'step', 'in', 'hall', 'clerk_way')
h.link('hall', 'desk_way', 'desk_side')
h.link('hall', 'table_back', 'work')
h.link('table_back', 'shelf_way', 'shelves')
h.link('desk_way', 'row')


def spot(name, way, a, b, look, action, **options):
    h.spot(name, way, at(a, b)[:2], look, action, F, **options)


spot('counter', 'clerk_way', 2.75, 8.8, (0, -1), 'stand')
spot('hammer', 'desk_side', DA - 0.1, 0.42, (0, 1), 'talk')
spot('table', 'work', 7.05, 4.6, (1, 0), 'wash')
spot('bidder', 'row', 3.3, 3.5, (0, -1), 'sit', up=0.08)
spot('browse', 'shelves', 10.4, 3.1, (-1, 0), 'look')
spot('rail', 'table_back', 6.4, 8.1, (0, 1), 'look')
h.away(*at(-4.2, -9.0))
h.away(*at(-3.2, -13.0))
h.person(151, 'woman', {9: 'counter', 15: 'hammer', 17: 'counter', 19: 'out'})
h.person(261, 'man', {10: 'table', 13: 'out', 14: 'table', 18: 'out'})
h.person(147, 'man', {12: 'browse', 13: 'out', 15: 'bidder', 17: 'out'})
h.person(150, 'woman', {11: 'rail', 14: 'browse', 15: 'out'})

# ------------------------------------------------------------------------------------------------------------- what must work
p.street = W(-4.2, 7.05, 0.3)
p.goals = {name: W(a, b, 0.1) for name, (a, b) in (
    ('inside the door', (1.0, 7.0)), ('at the counter', (2.6, 7.2)), ('behind the counter', (2.8, 9.05)), ('at the auction', (1.05, 2.35)),
    ('behind the desk', (2.55, 0.42)), ('at the blackboard', (4.1, 1.2)), ('at the table', (4.8, 3.8)), ('behind the table', (7.45, 3.6)),
    ('at the clothes', (6.4, 8.1)), ('at the last shelves', (10.4, 3.6)), ('at the oldest shelves', (8.3, 1.3)), ('at the kept case', (10.35, 7.8)),
    ('at the window', (1.05, 4.4)), ('at the cart', (9.4, 6.3)), ('behind the cart', (9.4, 8.95)))}
EYES = [W(a, b, 1.7) for a, b in ((1.0, 7.0), (1.3, 9.1), (1.0, 1.4), (1.0, 4.6), (4.3, 1.2), (4.6, 5.0), (4.4, 9.1), (2.8, 9.1), (7.4, 1.2),
                                  (7.4, 7.6), (10.2, 1.6), (10.2, 5.0), (10.3, 8.0), (2.9, 2.8))]

VIEWS = {   # name: (eye, target) in the coordinates of the room: a, b, height
    'street': ((-13.0, 2.0, 3.2), (0.0, 5.6, 1.7)),
    'front': ((-5.0, 8.5, 1.8), (0.0, 5.3, 1.4)),
    'door': ((0.5, 7.0, 1.75), (8.0, 4.0, 0.9)),
    'auction': ((4.6, 4.9, 2.2), (1.4, 1.0, 0.8)),
    'bidders': ((0.5, 5.8, 2.1), (3.6, 1.2, 0.7)),
    'table': ((3.7, 6.3, 2.0), (6.3, 3.2, 0.8)),
    'sorted': ((4.75, 3.35, 1.55), (6.1, 3.4, 0.8)),
    'openly': ((4.7, 5.2, 1.65), (6.2, 4.7, 0.85)),
    'bass': ((3.9, 2.6, 1.6), (5.3, 0.5, 1.0)),
    'back': ((7.3, 7.6, 2.0), (11.6, 3.2, 1.2)),
    'aisle': ((10.4, 7.0, 1.8), (9.2, 1.5, 1.2)),
    'oldest': ((7.6, 1.9, 1.7), (10.0, 0.2, 1.2)),
    'rail': ((4.2, 6.5, 1.8), (7.0, 9.1, 1.1)),
    'counter': ((0.9, 5.6, 1.75), (3.5, 9.0, 1.0)),
    'clerk': ((4.6, 9.15, 1.75), (2.4, 7.9, 0.9)),
    'kept': ((10.2, 6.9, 1.55), (10.4, 9.0, 0.8)),
    'window': ((2.6, 6.2, 1.8), (0.2, 3.8, 0.8)),
    'front_back': ((8.0, 7.6, 2.3), (0.0, 4.5, 1.0)),
}


def picture(name, size=(800, 500), fov=75, **options):
    return scene.picture(p.things(), W(*VIEWS[name][0]), W(*VIEWS[name][1]), size, fov, **options)


def plan(size=(1600, 1250), swings=True):
    """The place from above, cut below the ceiling."""
    return scene.picture(p.things(), W(5.6, 4.75, 15.5), W(5.601, 4.75, 0), size, 57, cut=p.building.position[2] + F + 2.45,
                         swings=p if swings else None, textures=256)


def seat_picture(a, b, size=(800, 800)):
    """One seat from straight above."""
    return scene.picture(p.things(), W(a, b, 3.0), W(a + 0.001, b, 0), size, 50, cut=p.building.position[2] + F + 1.9, textures=256)


def contact(images, columns=2):
    w_, h_ = images[0].size
    out = Image.new('RGB', (w_ * columns, h_ * ((len(images) + columns - 1) // columns)))
    for i, im in enumerate(images):
        out.paste(im, (w_ * (i % columns), h_ * (i // columns)))
    return out


if __name__ == '__main__':
    folder = p.save()
    tmp = os.path.join(folder, 'tmp')
    os.makedirs(tmp, exist_ok=True)
    wanted = [q for q in sys.argv[1:] if q in VIEWS or q in ('plan', 'seats')]
    if wanted:
        for name in wanted:
            if name == 'seats':
                seat_picture(2.8, 2.6).save(os.path.join(tmp, 'seats_auction.png'))
                seat_picture(KA, KB - 0.5).save(os.path.join(tmp, 'seats_kept.png'))
            else:
                (plan() if name == 'plan' else picture(name, (1600, 1000), textures=512)).save(os.path.join(tmp, name + '.png'))
    else:
        if 'pictures' not in sys.argv[1:]:
            problems = sets.clashes(p) + p.check(EYES)
            print('\n'.join(problems) or 'every check passed')
            print('%d cases' % counted[0])
            folder = p.save()
        contact([picture(n) for n in ('front', 'door', 'auction', 'table', 'back', 'counter')]).save(os.path.join(folder, 'progress.png'))
        plan().save(os.path.join(folder, 'plan.png'))
    print(folder)
