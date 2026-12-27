"""Linden Station in Las Venturas: a waiting hall between the arcade on the street and the platform.

The station building is two long blocks with a passage between them. We open the north end of the south block, beside the
passage: the street doors are under the arcade, between two painted windows that are real now, and the other doors lead to the
platform. Inside are a ticket office with a clerk behind glass, a departure board, long wooden benches back to back, lockers,
a news and coffee kiosk, a telephone corner and lost property behind a grille.

The clerks (two shifts) and two travellers have a day plan (Room Life). The people who wait are a [Crowd].

The frame is the frame of the building: x grows towards the tracks, y to the north."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import life
import pictures
import scene
import sets
import txd
from place import Place

p = Place('LindenStation', 'vgstrainstation', (2842.6, 1290.8), 19540)
B = p.building
assert np.allclose(B.rows, np.eye(3)), 'the building is turned now'

F = -5.73                               # our floor, 2 cm above the floor of the arcade and of the platform
C = F + 3.9                             # our ceiling
OW, OE = -0.57, 13.23                   # outer faces of the block: street side and platform side
X0, X1 = -0.32, 12.98                   # inner faces of our walls
Y0, Y1 = -13.9, -4.87                   # inner faces; the passage is north of Y1
DY = -9.63                              # the middle of both double doors
DOOR = (DY - 0.92, DY + 0.92)
TOP = F + 2.07
SILL, HEAD = F + 1.53, F + 3.18
WEST_WINDOWS = ((-12.04, -10.78), (-8.48, -7.24))   # the painted windows of the building
EAST_WINDOW = (-7.60, -6.10)                        # a new window to the platform
BOOTH = (4.2, 8.4, -12.0)               # the ticket office: from x, to x, its front

FONTS = 'C:/Windows/Fonts/'
rng = random.Random(1992)

# ------------------------------------------------------------------------------------------------------------- textures


def font(size, name='arialbd.ttf'):
    return ImageFont.truetype(FONTS + name, size)


def worn(im, amount=8):
    a = np.asarray(im.convert('RGB'), float)
    noise = np.random.default_rng(a.shape[0] * 7 + a.shape[1]).normal(0, amount / 2, a.shape[:2])
    return Image.fromarray(np.clip(a + noise[..., None], 0, 255).astype(np.uint8))


def line(d, width, y, text, size, colour, face='arialbd.ttf', x=0):
    f = font(size, face)
    while d.textlength(text, font=f) > width * 0.9:
        size -= 1
        f = font(size, face)
    d.text((x + (width - d.textlength(text, font=f)) / 2, y), text, font=f, fill=colour)


def plate(size, ground, rows, frame=None):
    """rows: (y, text, size, colour[, font])."""
    im = Image.new('RGB', size, ground)
    d = ImageDraw.Draw(im)
    for y, text, height, colour, *face in rows:
        line(d, size[0], y, text, height, colour, *face)
    if frame:
        d.rectangle((4, 4, size[0] - 5, size[1] - 5), outline=frame, width=4)
    return worn(im).resize(tuple(2 ** math.ceil(math.log2(n)) for n in size), Image.LANCZOS)


def departures():
    """A black board with the trains of the day, in large letters that stay readable at 1024 x 384."""
    im = Image.new('RGB', (1024, 384), (22, 23, 25))
    d = ImageDraw.Draw(im)
    gold, white, red = (240, 196, 72), (236, 236, 226), (245, 112, 56)
    d.text((54, 14), 'DEPARTURES', font=font(52, 'impact.ttf'), fill=gold)
    title = font(34, 'arialbd.ttf')
    d.text((968 - d.textlength('BROWN STREAK', font=title), 24), 'BROWN STREAK', font=title, fill=white)
    rows = (('06:15', 'SAN FIERRO', 'ON TIME'), ('08:40', 'LOS SANTOS', 'ON TIME'), ('11:05', 'YELLOW BELL', 'DELAYED'),
            ('18:50', 'SAN FIERRO', 'DELAYED'), ('23:55', 'LOS SANTOS', 'LAST ONE'))
    letters = font(48, 'consolab.ttf')
    for i, (time, to, remark) in enumerate(rows):
        y = 74 + i * 61
        d.rectangle((10, y, 1014, y + 55), fill=(6, 6, 7))
        for x, text, colour in ((54, time, gold), (218, to, white), (736, remark, white if remark == 'ON TIME' else red)):
            d.text((x, y + 3), text, font=letters, fill=colour)
        d.line((10, y + 28, 1014, y + 28), fill=(22, 23, 25), width=2)     # the fold of the flaps
    return im.resize((1024, 512), Image.LANCZOS)


def magazines():
    """Five covers of the game side by side."""
    sheet = Image.new('RGB', (5 * 128, 160))
    for i, n in enumerate((1, 2, 5, 6, 7)):
        sheet.paste(pictures.crop('gb_books01', 'gb_magazine%02d' % n, size=(128, 160)).convert('RGB'), (i * 128, 0))
    return sheet.resize((512, 128), Image.LANCZOS)


def route_map():
    low, high = (-3000, -3000), (3000, 3000)
    im = pictures.state_map(low, high, size=(512, 512)).convert('RGB')
    d = ImageDraw.Draw(im)
    stops = {'UNITY': (1745, -1944), 'MARKET': (820, -1342), 'CRANBERRY': (-1945, 135), 'YELLOW BELL': (1433, 2632), 'LINDEN': (2864, 1291)}
    at = {k: pictures.on_map(*v, low, high, im.size) for k, v in stops.items()}
    loop = [at[k] for k in ('UNITY', 'MARKET', 'CRANBERRY', 'YELLOW BELL', 'LINDEN', 'UNITY')]
    d.line(loop, fill=(255, 255, 255), width=6)
    d.line(loop, fill=(150, 30, 30), width=3)
    for name, (u, v) in at.items():
        r = 8 if name == 'LINDEN' else 6
        d.ellipse((u - r, v - r, u + r, v + r), fill=(220, 30, 30) if name == 'LINDEN' else (255, 255, 255), outline=(20, 20, 20), width=2)
        f = font(17)
        width = d.textlength(name, font=f)
        d.text((min(max(u - width / 2, 6), 506 - width), v + 9), name, font=f, fill=(255, 255, 255), stroke_width=3, stroke_fill=(20, 20, 30))
    d.rectangle((0, 0, 512, 44), fill=(120, 28, 28))
    line(d, 512, 6, 'BROWN STREAK LINES', 30, (245, 235, 210), 'impact.ttf')
    return im


def clock_face():
    im = Image.new('RGB', (256, 256), (40, 36, 30))
    d = ImageDraw.Draw(im)
    d.ellipse((6, 6, 250, 250), fill=(240, 236, 220), outline=(30, 26, 20), width=8)
    for k in range(60):
        a = math.radians(k * 6)
        inner = 92 if k % 5 == 0 else 104
        d.line((128 + inner * math.sin(a), 128 - inner * math.cos(a), 128 + 112 * math.sin(a), 128 - 112 * math.cos(a)),
               fill=(25, 22, 18), width=7 if k % 5 == 0 else 2)
    for hours, length, width in ((10.15, 58, 11), (1.8, 92, 7)):
        a = math.radians(hours * 30)
        d.line((128 - 12 * math.sin(a), 128 + 12 * math.cos(a), 128 + length * math.sin(a), 128 - length * math.cos(a)), fill=(20, 18, 15), width=width)
    d.ellipse((119, 119, 137, 137), fill=(150, 30, 30))
    return worn(im, 5)


def lockers():
    """Six doors in two rows. The door of column 3 in the lower row is open, so its place is the dark inside."""
    im = Image.new('RGB', (768, 512), (70, 84, 80))
    d = ImageDraw.Draw(im)
    for c in range(6):
        for r in range(2):
            x, y = c * 128, r * 256
            d.rectangle((x + 5, y + 5, x + 122, y + 250), fill=(104, 126, 116), outline=(48, 58, 55), width=3)
            for k in range(4):
                d.line((x + 34, y + 30 + 12 * k, x + 94, y + 30 + 12 * k), fill=(44, 52, 50), width=4)
            d.rectangle((x + 46, y + 92, x + 82, y + 118), fill=(214, 206, 180), outline=(60, 50, 40), width=2)
            d.text((x + 52, y + 93), '%02d' % (r * 6 + c + 1), font=font(20), fill=(40, 30, 20))
            d.ellipse((x + 98, y + 132, x + 114, y + 148), fill=(196, 196, 190), outline=(40, 40, 40), width=2)
            d.line((x + 106, y + 135, x + 106, y + 145), fill=(30, 30, 30), width=3)
            d.rectangle((x + 40, y + 180, x + 88, y + 214), outline=(70, 86, 80), width=2)
            line(d, 48, y + 184, '25c', 20, (220, 220, 205), x=x + 40)
            for _ in range(6):
                u, v = x + rng.randrange(12, 110), y + rng.randrange(20, 240)
                d.line((u, v, u + rng.randrange(-14, 14), v + rng.randrange(-4, 4)), fill=(130, 148, 138), width=1)
    return worn(im, 10).resize((512, 256), Image.LANCZOS)


def flecked(base, fleck):
    """A painted or metal surface: soft flecks between two colours, without lines that would look like ribs."""
    mix = Image.fromarray(np.random.default_rng(1).integers(0, 150, (32, 32)).astype(np.uint8)).resize((64, 64), Image.BICUBIC)
    return worn(Image.composite(Image.new('RGB', (64, 64), fleck), Image.new('RGB', (64, 64), base), mix), 6)


for name, picture in (
        ('ls_board', departures()), ('ls_mags', magazines()), ('ls_map', route_map()), ('ls_clock', clock_face()), ('ls_lockers', lockers()),
        ('ls_name', plate((1024, 192), (36, 60, 46), ((22, 'LINDEN STATION', 120, (238, 228, 196), 'georgiab.ttf'),), (238, 228, 196))),
        ('ls_platform', plate((512, 128), (36, 60, 46), ((24, 'TO THE TRAINS', 66, (238, 228, 196), 'georgiab.ttf'),), (238, 228, 196))),
        ('ls_street', plate((512, 128), (36, 60, 46), ((24, 'WAY OUT', 62, (238, 228, 196), 'georgiab.ttf'),), (238, 228, 196))),
        ('ls_tickets', plate((512, 128), (120, 28, 28), ((18, 'TICKETS', 88, (245, 232, 200), 'impact.ttf'),), (245, 232, 200))),
        ('ls_fares', plate((256, 512), (232, 224, 200), ((18, 'ONE WAY', 46, (120, 28, 28), 'impact.ttf'), (90, 'YELLOW BELL   $3', 26, (35, 30, 28)),
                                                         (140, 'LOS SANTOS   $24', 26, (35, 30, 28)), (190, 'SAN FIERRO   $31', 26, (35, 30, 28)),
                                                         (262, 'RETURN', 46, (120, 28, 28), 'impact.ttf'), (330, 'DOUBLE, LESS $2', 24, (35, 30, 28)),
                                                         (408, 'CASH ONLY', 34, (35, 30, 28)), (452, 'NO CHECKS', 30, (120, 28, 28))), (90, 80, 60))),
        ('ls_lost', plate((512, 128), (232, 224, 200), ((24, 'LOST PROPERTY', 68, (60, 40, 30), 'georgiab.ttf'),), (60, 40, 30))),
        ('ls_ask', plate((256, 128), (232, 224, 200), ((14, 'ASK AT THE', 34, (35, 30, 28)), (56, 'TICKET WINDOW', 34, (35, 30, 28)),
                                                      (96, 'HELD 90 DAYS', 22, (120, 28, 28))), (90, 80, 60))),
        ('ls_phones', plate((512, 128), (30, 62, 120), ((24, 'TELEPHONES', 72, (245, 245, 240), 'impact.ttf'),), (245, 245, 240))),
        ('ls_news', plate((1024, 160), (150, 40, 30), ((24, 'PAPERS  ·  COFFEE  ·  CANDY', 88, (250, 236, 196), 'impact.ttf'),), (250, 236, 196))),
        ('ls_cup', plate((256, 256), (48, 30, 22), ((20, 'COFFEE', 56, (240, 214, 150), 'impact.ttf'), (100, 'SMALL   40c', 32, (240, 236, 220)),
                                                   (150, 'LARGE   60c', 32, (240, 236, 220)), (205, 'refill 15c', 34, (240, 214, 150), 'Inkfree.ttf')))),
        ('ls_note', plate((256, 192), (242, 236, 190), ((8, 'Dad,', 48, (24, 32, 84), 'Inkfree.ttf'), (68, 'I waited for', 44, (24, 32, 84), 'Inkfree.ttf'),
                                                       (126, 'the last train.', 44, (24, 32, 84), 'Inkfree.ttf')))),
        ('ls_tag', plate((256, 128), (214, 186, 128), ((8, 'UNCLAIMED', 40, (50, 30, 15), 'Inkfree.ttf'),
                                                      (62, 'since May 1989', 38, (50, 30, 15), 'Inkfree.ttf')))),
        ('ls_times', plate((512, 640), (232, 224, 200), ((20, 'TIMETABLE', 72, (120, 28, 28), 'impact.ttf'),
                                                         (116, 'FROM LINDEN STATION', 34, (35, 30, 28)),
                                                         (190, 'SAN FIERRO   06:15  18:50', 34, (35, 30, 28)),
                                                         (260, 'LOS SANTOS   08:40  23:55', 34, (35, 30, 28)),
                                                         (330, 'YELLOW BELL   11:05', 34, (35, 30, 28)),
                                                         (440, 'SUNDAYS AS SHOWN', 30, (120, 28, 28)),
                                                         (500, 'TICKETS AT THE WINDOW', 30, (35, 30, 28)),
                                                         (560, 'BROWN STREAK RAILROAD', 30, (35, 30, 28))), (90, 80, 60))),
        ('ls_smoke', plate((256, 128), (232, 224, 200), ((14, 'PLEASE', 34, (120, 28, 28)), (58, 'NO SMOKING', 30, (35, 30, 28)),
                                                        (92, 'IN THE HALL', 26, (35, 30, 28))), (90, 80, 60))),
        ('ls_mat', plate((256, 128), (86, 44, 34), ((30, 'WELCOME', 52, (206, 180, 130), 'georgiab.ttf'),), (206, 180, 130)))):
    p.texture(name, picture)

# Travel posters with real pictures of the game.
for name, title, eye, target in (('ls_bridge', 'SEE SAN FIERRO', (-2860, 1330, 90), (-2680, 1600, 60)),
                                 ('ls_beach', 'LOS SANTOS BY RAIL', (340, -1930, 14), (380, -1870, 9))):
    poster = Image.new('RGB', (256, 384), (228, 214, 180))
    poster.paste(pictures.photo(eye, target, size=(232, 292), radius=330, fov=70), (12, 12))
    d = ImageDraw.Draw(poster)
    line(d, 256, 312, title, 30, (120, 28, 28), 'impact.ttf')
    line(d, 256, 352, 'BROWN STREAK RAILROAD', 17, (40, 30, 20))
    p.texture(name, worn(poster, 6).resize((256, 512), Image.LANCZOS))

for name, picture in (('ls_cream', flecked((214, 202, 170), (209, 197, 165))), ('ls_green', flecked((46, 76, 60), (40, 68, 54))),
                      ('ls_dark', flecked((48, 40, 34), (38, 31, 26))), ('ls_brass', flecked((142, 112, 58), (116, 90, 46))),
                      ('ls_iron', flecked((62, 66, 70), (50, 54, 58))), ('ls_lamp', flecked((255, 248, 214), (250, 240, 200))),
                      ('ls_red', flecked((138, 46, 34), (122, 40, 30))), ('ls_tan', flecked((160, 112, 62), (140, 96, 52))),
                      ('ls_blue', flecked((46, 64, 96), (38, 54, 84))), ('ls_olive', flecked((104, 100, 58), (90, 86, 50))),
                      ('ls_white', flecked((236, 234, 226), (228, 226, 218)))):
    p.texture(name, picture, plain=True)
for name, archive in (('ws_stationfloor', 'genintint711_1'), ('mp_diner_woodwall', 'rybath'), ('cj_wood1', 'contachou1_lae2'),
                      ('gun_ceiling3', 'genintint711_1'), ('cj_sweets', 'cj_commercial')):
    p.texture(name, like=(archive, name), plain=True)
p.texture('ls_paper', like=('cuntcuts', 'csnewspaper'))
p.texture('ls_payphone', like=('papaerchaseoffice', 'ab_payphone1'))
sets.glass(p, 'ls_pane')

# ------------------------------------------------------------------------------------------------------------- shapes

own = sets.Set(p, 'station', (0, 0, 0), 270, 7)          # its frame is the frame of the building
m, glass, trim = own.mesh, sets.Mesh(own), sets.Mesh(own)
NX, PX, NY, PY, UPW, DOWNW = (-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1)


def panel(x0, z0, x1, z1, y, facing, texture, light=1.0, mesh=None):
    """An upright rectangle in the plane y with the whole texture once, seen from facing (NY or PY)."""
    (mesh or m).face([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], facing, texture, fit=True, light=light)


def side(y0, z0, y1, z1, x, facing, texture, light=1.0, mesh=None):
    """The same in the plane x, seen from facing (NX or PX)."""
    (mesh or m).face([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], facing, texture, fit=True, light=light)


def wall(axis, at, facing, a0, a1, z0, z1, texture, holes=(), tile=1.0, light=1.0):
    """A wall in the plane x (axis 0) or y (axis 1), with holes (from, to, bottom, top)."""
    xs = sorted({a0, a1} | {v for h in holes for v in h[:2] if a0 < v < a1})
    zs = sorted({z0, z1} | {v for h in holes for v in h[2:] if z0 < v < z1})
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            if any(h[0] < (a + b) / 2 < h[1] and h[2] < (c + d) / 2 < h[3] for h in holes):
                continue
            pts = [(at, a, c), (at, b, c), (at, b, d), (at, a, d)] if axis == 0 else [(a, at, c), (b, at, c), (b, at, d), (a, at, d)]
            m.face(pts, facing, texture, tile=tile, light=light)


def lined(axis, at, facing, a0, a1, holes=(), top=C):
    """A wall of the hall: wood up to 1.2 m, a green band, cream above."""
    for z0, z1, texture, tile in ((F, F + 1.20, 'mp_diner_woodwall', 1.2), (F + 1.20, F + 1.28, 'cj_wood1', 0.8),
                                  (F + 1.28, F + 1.36, 'ls_green', 1.0), (F + 1.36, top, 'ls_cream', 1.5)):
        wall(axis, at, facing, a0, a1, z0, z1, texture, holes, tile)


def box(low, high, texture='cj_wood1', solid=False, skip='', **kw):
    m.box(low, high, texture, skip=skip, solid=solid, **kw)


def solid(low, high):
    m.solid(low, high)


def rod(start, end, radius, texture='ls_iron', sides=8, **kw):
    m.rod(start, end, radius, texture, sides=sides, **kw)


# ------------------------------------------------------------------------------------------------------------- the hall
door_hole = (*DOOR, F - 0.1, TOP)
west_holes = [door_hole] + [(a, b, SILL, HEAD) for a, b in WEST_WINDOWS]
east_holes = [door_hole, (*EAST_WINDOW, SILL, HEAD)]
lined(0, X0, PX, Y0, Y1, west_holes)
lined(0, X1, NX, Y0, Y1, east_holes)
lined(1, Y0, PY, X0, X1)
lined(1, Y1, NY, X0, X1)
m.face([(X0, Y0, F), (X1, Y0, F), (X1, Y1, F), (X0, Y1, F)], UPW, 'ws_stationfloor', tile=2.0, light=0.95)
m.face([(X0, Y0, C), (X1, Y0, C), (X1, Y1, C), (X0, Y1, C)], DOWNW, 'gun_ceiling3', tile=1.8, light=0.82)
for x in (2.2, 4.9, 7.6, 10.3):
    box((x - 0.09, Y0, C - 0.22), (x + 0.09, Y1, C), 'cj_wood1', skip='Z', colour=(150, 120, 100))
# Collision of the floor and the walls.
solid((X0, Y0, F - 0.3), (X1, Y1, F))
for x0, x1, holes in ((OW, X0, west_holes), (X1, OE, east_holes)):
    lo = Y0
    for a, b, z0, z1 in sorted(holes):
        solid((x0, lo, F), (x1, a, C))
        if z0 > F:
            solid((x0, a, F), (x1, b, z0))
        solid((x0, a, z1), (x1, b, C))
        lo = b
    solid((x0, lo, F), (x1, Y1, C))
solid((X0, Y0 - 0.2, F), (X1, Y0, C))
solid((X0, Y1, F), (X1, Y1 + 0.2, C))

# The openings: the faces inside the thickness of the two walls.
for outer, inner in ((OW, X0), (OE, X1)):
    a, b = sorted((outer, inner))
    out = -1 if outer < inner else 1
    for y, facing in ((DOOR[0], PY), (DOOR[1], NY)):
        m.face([(a, y, F), (b, y, F), (b, y, TOP), (a, y, TOP)], facing, 'cj_wood1', colour=(170, 140, 115))
    m.face([(a, DOOR[0], TOP), (b, DOOR[0], TOP), (b, DOOR[1], TOP), (a, DOOR[1], TOP)], DOWNW, 'cj_wood1', colour=(170, 140, 115))
    m.face([(a, DOOR[0], F), (b, DOOR[0], F), (b, DOOR[1], F), (a, DOOR[1], F)], UPW, 'ls_brass', light=0.8)
    # The frame outside, which covers the cut edge of the bricks.
    for y0, y1, z0, z1 in ((DOOR[0] - 0.08, DOOR[0], F, TOP + 0.08), (DOOR[1], DOOR[1] + 0.08, F, TOP + 0.08),
                           (DOOR[0], DOOR[1], TOP, TOP + 0.08)):
        trim.box((min(outer, outer + out * 0.03), y0, z0), (max(outer, outer + out * 0.03), y1, z1), 'ls_green')


def window(outer, inner, a, b):
    """A sash window in the wall between outer and inner, over y from a to b."""
    low, high = sorted((outer, inner))
    out = -1 if outer < inner else 1
    for y, facing in ((a, PY), (b, NY)):
        m.face([(low, y, SILL), (high, y, SILL), (high, y, HEAD), (low, y, HEAD)], facing, 'ls_cream')
    for z, facing in ((SILL, UPW), (HEAD, DOWNW)):
        m.face([(low, a, z), (high, a, z), (high, b, z), (low, b, z)], facing, 'ls_cream')
    pane = outer - out * 0.11
    frame = (pane - 0.025, pane + 0.025)
    for y0, y1 in ((a, a + 0.07), (b - 0.07, b), ((a + b) / 2 - 0.025, (a + b) / 2 + 0.025)):
        box((frame[0], y0, SILL), (frame[1], y1, HEAD), 'ls_dark', skip='zZ')
    for z0, z1 in ((SILL, SILL + 0.07), (SILL + 1.1, SILL + 1.15), (HEAD - 0.07, HEAD)):
        box((frame[0], a + 0.07, z0), (frame[1], b - 0.07, z1), 'ls_dark', skip='yY')
    side(a + 0.07, SILL + 0.07, b - 0.07, HEAD - 0.07, pane, PX if out < 0 else NX, 'ls_pane', mesh=glass)
    glass.solid((pane - 0.02, a, SILL), (pane + 0.02, b, HEAD))
    # A stone sill and lintel outside, a wooden board and casing inside.
    trim.box((min(outer, outer + out * 0.07), a - 0.08, SILL - 0.09), (max(outer, outer + out * 0.07), b + 0.08, SILL), 'ls_cream')
    trim.box((min(outer, outer + out * 0.03), a - 0.06, HEAD), (max(outer, outer + out * 0.03), b + 0.06, HEAD + 0.1), 'ls_cream')
    box((min(inner, inner - out * 0.08), a - 0.08, SILL - 0.04), (max(inner, inner - out * 0.08), b + 0.08, SILL), 'cj_wood1')
    for y0, y1, z0, z1 in ((a - 0.07, a, SILL, HEAD + 0.07), (b, b + 0.07, SILL, HEAD + 0.07), (a, b, HEAD, HEAD + 0.07)):
        box((min(inner, inner - out * 0.025), y0, z0), (max(inner, inner - out * 0.025), y1, z1), 'cj_wood1')


for a, b in WEST_WINDOWS:
    window(OW, X0, a, b)
window(OE, X1, *EAST_WINDOW)

# Signs: the name of the station over both doors outside, and inside where each door leads.
side(DOOR[0] - 0.12, TOP + 0.13, DOOR[1] + 0.12, TOP + 0.53, OW - 0.035, NX, 'ls_name', mesh=trim)
side(DOOR[0] - 0.12, TOP + 0.13, DOOR[1] + 0.12, TOP + 0.53, OE + 0.035, PX, 'ls_name', mesh=trim)
side(DY - 0.75, TOP + 0.12, DY + 0.75, TOP + 0.50, X1 - 0.012, NX, 'ls_platform')
side(DY - 0.75, TOP + 0.12, DY + 0.75, TOP + 0.50, X0 + 0.012, PX, 'ls_street')

# ------------------------------------------------------------------------------------------------------------- the ticket office
BX0, BX1, BY = BOOTH
STAFF = (-13.81, -12.92)                # the staff door in the west side, as y
# The two sides, up to the ceiling.
for x, holes in ((BX0, [(*STAFF, F - 0.1, TOP)]), (BX1 - 0.1, [])):
    lined(0, x, NX, Y0, BY, holes)
    lined(0, x + 0.1, PX, Y0, BY, holes)
for y, facing in ((STAFF[0], PY), (STAFF[1], NY)):
    m.face([(BX0, y, F), (BX0 + 0.1, y, F), (BX0 + 0.1, y, TOP), (BX0, y, TOP)], facing, 'cj_wood1')
m.face([(BX0, STAFF[0], TOP), (BX0 + 0.1, STAFF[0], TOP), (BX0 + 0.1, STAFF[1], TOP), (BX0, STAFF[1], TOP)], DOWNW, 'cj_wood1')
for x in (BX0, BX1 - 0.1):                 # the ends of the two sides, beside the front
    lined(1, BY, PY, x, x + 0.1)
solid((BX0, Y0, F), (BX0 + 0.1, STAFF[0], C))
solid((BX0, STAFF[1], F), (BX0 + 0.1, BY, C))
solid((BX0, STAFF[0], TOP), (BX0 + 0.1, STAFF[1], C))
solid((BX1 - 0.1, Y0, F), (BX1, BY, C))
# The front: a counter of wood, glass with a slot and a speaking ring, and a header with the board.
W0, W1 = BX0 + 0.1, BX1 - 0.1
box((W0, BY - 0.12, F), (W1, BY, F + 1.04), 'mp_diner_woodwall', skip='z', tile=1.1)
box((W0, BY - 0.36, F + 1.04), (W1, BY + 0.14, F + 1.09), 'cj_wood1')
box((W0, BY, F), (W1, BY + 0.02, F + 0.12), 'ls_dark', skip='yz')
H1 = F + 2.12
posts = [W0, W0 + 0.95, W0 + 1.75, W0 + 2.45, W1 - 0.05]
for x in posts:
    box((x, BY - 0.075, F + 1.09), (x + 0.05, BY - 0.025, H1), 'ls_brass', skip='zZ')
box((W0, BY - 0.09, H1), (W1, BY - 0.01, H1 + 0.07), 'ls_brass')
for i, (a, b) in enumerate(zip(posts, posts[1:])):
    low = F + 1.20 if i == 1 else F + 1.09
    panel(a + 0.05, low, b, H1, BY - 0.05, PY, 'ls_pane', mesh=glass)
    if i == 1:
        box((a + 0.05, BY - 0.065, low - 0.02), (b, BY - 0.035, low), 'ls_brass')
        for k in range(12):
            u, w = k * math.pi / 6, (k + 1) * math.pi / 6
            centre = ((a + b) / 2 + 0.02, F + 1.55)
            ring = [(centre[0] + r * math.cos(t), BY - 0.046, centre[1] + r * math.sin(t)) for r, t in ((0.1, u), (0.1, w), (0.075, w), (0.075, u))]
            m.face(ring, PY, 'ls_brass')
            m.face(ring, NY, 'ls_brass')
glass.solid((W0, BY - 0.07, F + 1.09), (W1, BY - 0.03, H1))
solid((W0, BY - 0.36, F), (W1, BY + 0.14, F + 1.09))
lined(1, BY, PY, W0, W1, [(W0, W1, F - 0.1, H1 + 0.07)])
lined(1, BY - 0.1, NY, W0, W1, [(W0, W1, F - 0.1, H1 + 0.07)])
m.face([(W0, BY - 0.1, H1 + 0.07), (W1, BY - 0.1, H1 + 0.07), (W1, BY, H1 + 0.07), (W0, BY, H1 + 0.07)], DOWNW, 'cj_wood1')
solid((W0, BY - 0.1, H1), (W1, BY, C))
panel(5.6, H1 + 0.08, 7.0, H1 + 0.37, BY + 0.012, PY, 'ls_tickets')
# The board stays below the roof beams, so that they hide none of it from the floor.
panel(4.7, F + 2.54, 7.9, F + 3.62, BY + 0.03, PY, 'ls_board', light=1.15)
box((4.66, BY, F + 2.50), (7.94, BY + 0.028, F + 2.54), 'ls_dark')
box((4.66, BY, F + 3.62), (7.94, BY + 0.028, F + 3.66), 'ls_dark')
panel(BX1 + 0.05 - 0.6, F + 1.14, BX1 - 0.13, F + 2.06, BY - 0.03, PY, 'ls_fares')
panel(BX1 + 0.05 - 0.6, F + 1.14, BX1 - 0.13, F + 2.06, BY - 0.031, NY, 'ls_cream')
# Inside the office: a shelf with ledgers on the back wall, a stool, the till and tickets on the counter.
for z in (F + 1.35, F + 1.75):
    box((5.0, Y0, z), (7.6, Y0 + 0.24, z + 0.03), 'cj_wood1', skip='y')
    x = 5.05
    while x < 7.45:
        w, h = rng.uniform(0.04, 0.09), rng.uniform(0.2, 0.3)
        box((x, Y0 + 0.02, z + 0.03), (x + w, Y0 + 0.2, z + 0.03 + h), rng.choice(('ls_red', 'ls_blue', 'ls_tan', 'ls_green', 'ls_olive')), skip='yz')
        x += w + rng.choice((0.008, 0.008, 0.12))
till = own.game(2369, 5.55, BY - 0.19, F + 1.09, spin=180)
for i in range(5):
    box((6.85 + 0.1 * i, BY - 0.3, F + 1.09), (6.92 + 0.1 * i, BY - 0.18, F + 1.11 + 0.012 * (i % 3)), ('ls_red', 'ls_white', 'ls_tan')[i % 3], skip='z')
# Collision of the office, so that the door and the clerk fit.
p.door('office', (BX0 + 0.05, -13.84, F), 90)

# ------------------------------------------------------------------------------------------------------------- the benches


# The boards of a bench end inside the iron posts, so that wood and iron never lie in the same plane.
INSET = 0.008


def bench_side(x0, x1, yb, way):
    """One side of a bench along x: the back at yb, the seat towards way (-1 or 1)."""
    def y(d):
        return yb + way * d
    for d0, d1 in ((0.07, 0.19), (0.21, 0.33), (0.35, 0.47)):
        box((x0 + INSET, min(y(d0), y(d1)), F + 0.42), (x1 - INSET, max(y(d0), y(d1)), F + 0.46), 'cj_wood1', tile=0.9)
    for z0, z1, d in ((0.55, 0.67, 0.05), (0.71, 0.83, 0.035), (0.87, 0.99, 0.0)):
        box((x0 + INSET, min(y(d), y(d + 0.035)), F + z0), (x1 - INSET, max(y(d), y(d + 0.035)), F + z1), 'cj_wood1', tile=0.9)
    for x in np.linspace(x0, x1 - 0.06, max(2, round((x1 - x0) / 1.5) + 1)):
        for d0, d1, z1 in ((0.0, 0.06, 1.0), (0.40, 0.45, 0.62)):
            box((x, min(y(d0), y(d1)), F), (x + 0.06, max(y(d0), y(d1)), F + z1), 'ls_iron', skip='z')
        box((x, min(y(0.06), y(0.47)), F + 0.62), (x + 0.06, max(y(0.06), y(0.47)), F + 0.66), 'cj_wood1', colour=(170, 140, 115))
        box((x, min(y(0.06), y(0.45)), F + 0.38), (x + 0.06, max(y(0.06), y(0.45)), F + 0.42), 'ls_iron')
    solid((x0, min(y(0), y(0.47)), F), (x1, max(y(0), y(0.47)), F + 0.45))
    solid((x0, min(y(0), y(0.07)), F), (x1, max(y(0), y(0.07)), F + 1.0))


BENCH_Y = -7.05
for x0, x1 in ((3.7, 5.8), (6.6, 8.7)):          # two long benches, each with a back to back pair of seats
    bench_side(x0, x1, BENCH_Y, -1)              # looks at the board and the ticket window
    bench_side(x0, x1, BENCH_Y, 1)               # looks at the map of the lines
# The bench under the window to the platform. Its back is against the wall and it faces into the hall.
WB = (-8.25, -6.15, X1 - 0.005)               # from y, to y, the x of its back
def from_back(d0, d1, y0, y1, z0, z1, texture, **kw):
    box((WB[2] - d1, y0, F + z0), (WB[2] - d0, y1, F + z1), texture, **kw)
for d0, d1 in ((0.07, 0.19), (0.21, 0.33), (0.35, 0.47)):
    from_back(d0, d1, WB[0] + INSET, WB[1] - INSET, 0.42, 0.46, 'cj_wood1', tile=0.9)
for z0, z1, d in ((0.55, 0.67, 0.05), (0.71, 0.83, 0.035), (0.87, 0.99, 0.02)):
    from_back(d, d + 0.035, WB[0] + INSET, WB[1] - INSET, z0, z1, 'cj_wood1', tile=0.9)
for y in (WB[0], (WB[0] + WB[1]) / 2 - 0.03, WB[1] - 0.06):
    for d0, d1, z1 in ((0.0, 0.06, 1.0), (0.40, 0.45, 0.62)):
        from_back(d0, d1, y, y + 0.06, 0.0, z1, 'ls_iron', skip='z')
    from_back(0.06, 0.47, y, y + 0.06, 0.62, 0.66, 'cj_wood1', colour=(170, 140, 115))
solid((WB[2] - 0.47, WB[0], F), (WB[2], WB[1], F + 0.45))
solid((WB[2] - 0.07, WB[0], F), (WB[2], WB[1], F + 1.0))

# ------------------------------------------------------------------------------------------------------------- the north wall
# The map of the lines, which the north side of the long bench looks at.
box((4.55, Y1 - 0.03, F + 1.45), (7.85, Y1, F + 3.45), 'ls_dark', skip='Y')
panel(4.65, F + 1.5, 7.75, F + 3.4, Y1 - 0.035, NY, 'ls_map', light=1.05)
panel(8.15, F + 1.45, 8.95, F + 2.65, Y1 - 0.012, NY, 'ls_bridge')
# The lockers. Number 10 is open.
LX0, LW, LD = 9.3, 0.5, 0.46
front = Y1 - LD
box((LX0, front + 0.005, F), (LX0 + 6 * LW, Y1, F + 2.0), 'ls_green', skip='yYz')
for c in range(6):
    for r, (z0, z1) in enumerate(((F + 1.04, F + 1.98), (F + 0.08, F + 1.02))):
        x = LX0 + c * LW
        uv = [(c / 6, (r + 1) / 2), ((c + 1) / 6, (r + 1) / 2), ((c + 1) / 6, r / 2), (c / 6, r / 2)]
        if (r, c) != (1, 3):
            m.face([(x, front, z0), (x + LW, front, z0), (x + LW, front, z1), (x, front, z1)], NY, 'ls_lockers', uv=uv)
box((LX0, front, F), (LX0 + 6 * LW, front + 0.004, F + 0.08), 'ls_dark', skip='xXYzZ')
for z0, z1 in ((F + 1.02, F + 1.04), (F + 1.98, F + 2.0)):     # the frame between and above the doors
    wall(1, front, NY, LX0, LX0 + 6 * LW, z0, z1, 'ls_green')
OX = LX0 + 3 * LW                      # the open one
for x, facing in ((OX + 0.02, PX), (OX + LW - 0.02, NX)):
    side(front + 0.005, F + 0.08, Y1 - 0.02, F + 1.02, x, facing, 'ls_dark')
panel(OX + 0.02, F + 0.08, OX + LW - 0.02, F + 1.02, Y1 - 0.02, NY, 'ls_dark', light=0.8)
box((OX + 0.08, front + 0.05, F + 0.08), (OX + 0.42, front + 0.40, F + 0.30), 'ls_tan', skip='z')     # a small suitcase
box((OX + 0.11, front + 0.06, F + 0.30), (OX + 0.39, front + 0.28, F + 0.38), 'ls_red', skip='z')     # a folded red sweater
box((OX + 0.17, front + 0.07, F + 0.38), (OX + 0.33, front + 0.19, F + 0.50), 'ls_white', skip='z')   # a wrapped present
box((OX + 0.23, front + 0.068, F + 0.38), (OX + 0.27, front + 0.192, F + 0.502), 'ls_blue', skip='z')
# Its door, open towards the room.
a = math.radians(-105)
hinge = np.array((OX, front, 0.0))
tip = hinge + LW * np.array((math.cos(a), math.sin(a), 0))
ring = [hinge + (0, 0, F + 0.08), tip + (0, 0, F + 0.08), tip + (0, 0, F + 1.02), hinge + (0, 0, F + 1.02)]
normal = np.array((-(tip - hinge)[1], (tip - hinge)[0], 0.0))
m.face(ring, normal, 'ls_green')
m.face(ring, -normal, 'ls_green', light=0.8)
# The note, taped to the door above.
q = [(OX + 0.07, front - 0.008, F + 1.20), (OX + 0.43, front - 0.008, F + 1.22), (OX + 0.42, front - 0.008, F + 1.49), (OX + 0.06, front - 0.008, F + 1.47)]
m.face(q, NY, 'ls_note', uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.1)
solid((LX0, front, F), (LX0 + 6 * LW, Y1, F + 2.0))
# Old suitcases that somebody left on top.
for x, w, h, texture in ((9.5, 0.6, 0.24, 'ls_tan'), (11.35, 0.5, 0.34, 'ls_blue'), (11.42, 0.36, 0.16, 'ls_red')):
    z = F + 2.0 + (0.34 if texture == 'ls_red' else 0)
    box((x, front + 0.08, z), (x + w, front + 0.36, z + h), texture, skip='z')
    box((x + w * 0.4, front + 0.2, z + h), (x + w * 0.6, front + 0.24, z + h + 0.04), 'ls_dark', skip='z')

# ------------------------------------------------------------------------------------------------------------- the kiosk
KX0, KX1, KY0, KY1 = X0, 3.0, -6.5, -6.0
box((KX0, KY0 + 0.08, F), (KX1, KY1, F + 0.98), 'ls_green', skip='xz')
for i in range(4):
    x = KX0 + 0.2 + i * 0.78
    box((x, KY0 + 0.06, F + 0.16), (x + 0.6, KY0 + 0.08, F + 0.84), 'mp_diner_woodwall', skip='Y')
box((KX0, KY0 - 0.06, F + 0.98), (KX1 + 0.05, KY1 + 0.04, F + 1.03), 'cj_wood1', skip='x')
solid((KX0, KY0 - 0.06, F), (KX1 + 0.05, KY1 + 0.04, F + 1.03))
box((KX1 - 0.1, KY1, F), (KX1, Y1, F + 0.98), 'ls_green', skip='zyY')
box((KX1 - 0.12, KY1, F + 0.98), (KX1 + 0.05, Y1, F + 1.03), 'cj_wood1', skip='Y')
solid((KX1 - 0.12, KY1, F), (KX1 + 0.05, Y1, F + 1.03))
for x, y in ((KX0 + 0.02, KY0), (KX1 - 0.08, KY0)):
    box((x, y, F + 1.03), (x + 0.06, y + 0.06, F + 2.35), 'ls_green', skip='zZ')
box((KX0, KY0 - 0.02, F + 2.35), (KX1, KY0 + 0.1, F + 2.75), 'ls_green', skip='x')
panel(KX0 + 0.06, F + 2.37, KX1 - 0.06, F + 2.73, KY0 - 0.025, NY, 'ls_news', light=1.1)
# Papers in two stacks, magazines in a row, sweets in a box, an urn with paper cups.
for x, n in ((0.0, 9), (0.55, 6)):
    for k in range(n):
        dx, dy = rng.uniform(-0.012, 0.012), rng.uniform(-0.012, 0.012)
        box((x + dx, KY0 + dy, F + 1.03 + 0.012 * k), (x + 0.42 + dx, KY0 + 0.34 + dy, F + 1.042 + 0.012 * k), 'ls_white', skip='z')
    z = F + 1.03 + 0.012 * n + 0.001
    m.face([(x, KY0, z), (x + 0.42, KY0, z), (x + 0.42, KY0 + 0.34, z), (x, KY0 + 0.34, z)], UPW, 'ls_paper', uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
box((1.2, KY0 + 0.02, F + 1.03), (1.75, KY0 + 0.3, F + 1.11), 'ls_red', skip='z')
m.face([(1.22, KY0 + 0.04, F + 1.111), (1.73, KY0 + 0.04, F + 1.111), (1.73, KY0 + 0.28, F + 1.111), (1.22, KY0 + 0.28, F + 1.111)], UPW,
       'cj_sweets', fit=True)
rod((2.55, KY0 + 0.27, F + 1.03), (2.55, KY0 + 0.27, F + 1.45), 0.13, 'ls_brass', sides=12)
rod((2.55, KY0 + 0.27, F + 1.45), (2.55, KY0 + 0.27, F + 1.5), 0.135, 'ls_dark', sides=12)
box((2.53, KY0 + 0.1, F + 1.08), (2.57, KY0 + 0.15, F + 1.12), 'ls_dark')
for x, y in ((2.15, 0.1), (2.27, 0.18), (2.12, 0.26)):
    sets.cup(p, (x, KY0 + y, F + 1.03))
# The wall behind the seller: racks of magazines, the coffee prices.
for row, z in enumerate((F + 1.15, F + 1.65)):
    box((0.1, Y1 - 0.09, z - 0.03), (2.1, Y1, z), 'ls_iron', skip='Y')
    for i in range(6):
        x, k = 0.13 + i * 0.33, (i + row * 2) % 5
        y = Y1 - 0.05 - 0.002 * i
        m.face([(x, y, z), (x + 0.28, y, z), (x + 0.28, y, z + 0.4), (x, y, z + 0.4)], NY, 'ls_mags',
               uv=[(k / 5, 1), ((k + 1) / 5, 1), ((k + 1) / 5, 0), (k / 5, 0)])
panel(2.2, F + 1.55, 2.85, F + 2.2, Y1 - 0.012, NY, 'ls_cup')

# ------------------------------------------------------------------------------------------------------------- the telephones
for x in (0.25, 1.35, 2.45):
    box((x - 0.03, Y0, F + 0.75), (x + 0.03, Y0 + 0.55, F + 2.05), 'mp_diner_woodwall', skip='y')
    solid((x - 0.03, Y0, F), (x + 0.03, Y0 + 0.55, F + 2.05))
for x in (0.8, 1.9):
    m.face([(x - 0.52, Y0 + 0.008, F + 1.0), (x + 0.52, Y0 + 0.008, F + 1.0), (x + 0.52, Y0 + 0.008, F + 2.05), (x - 0.52, Y0 + 0.008, F + 2.05)],
           PY, 'mp_diner_woodwall', light=0.7, fit=True)
    box((x - 0.17, Y0, F + 1.12), (x + 0.17, Y0 + 0.14, F + 1.68), 'ls_iron', skip='yY')
    panel(x - 0.17, F + 1.12, x + 0.17, F + 1.68, Y0 + 0.142, PY, 'ls_payphone')
    box((x - 0.24, Y0 + 0.08, F + 1.28), (x - 0.19, Y0 + 0.15, F + 1.55), 'ls_dark')
    rod((x - 0.215, Y0 + 0.1, F + 1.28), (x - 0.1, Y0 + 0.12, F + 1.14), 0.008, 'ls_dark', sides=5)
    box((x - 0.3, Y0, F + 0.94), (x + 0.3, Y0 + 0.3, F + 0.97), 'cj_wood1', skip='y')
    solid((x - 0.17, Y0, F), (x + 0.17, Y0 + 0.16, F + 1.68))
box((0.22, Y0, F + 2.05), (2.48, Y0 + 0.57, F + 2.1), 'mp_diner_woodwall', skip='y')
panel(0.6, F + 2.2, 2.1, F + 2.58, Y0 + 0.012, PY, 'ls_phones')
# The posters on the walls of the hall.
side(-13.35, F + 1.45, -12.55, F + 2.65, X0 + 0.012, PX, 'ls_beach')
side(-11.75, F + 1.45, -10.95, F + 2.65, X1 - 0.012, NX, 'ls_bridge')

# ------------------------------------------------------------------------------------------------------------- lost property
GX, GY = 9.5, -12.25
for x in np.arange(GX, X1, 0.145):
    rod((x, GY, F + 0.06), (x, GY, F + 2.3), 0.011, sides=5, caps=False)
for y in np.arange(Y0 + 0.14, GY - 0.05, 0.145):
    rod((GX, y, F + 0.06), (GX, y, F + 2.3), 0.011, sides=5, caps=False)
for z in (F + 0.06, F + 1.0, F + 2.3):
    box((GX - 0.025, GY - 0.025, z), (X1, GY + 0.025, z + 0.05), 'ls_iron')
    box((GX - 0.025, Y0, z), (GX + 0.025, GY - 0.025, z + 0.05), 'ls_iron', skip='Y')
solid((GX - 0.03, GY - 0.03, F), (X1, GY + 0.03, C))
solid((GX - 0.03, Y0, F), (GX + 0.03, GY, C))
box((10.3, GY - 0.02, F + 2.35), (12.2, GY + 0.03, F + 2.83), 'ls_dark')
panel(10.32, F + 2.37, 12.18, F + 2.81, GY + 0.035, PY, 'ls_lost')
panel(9.75, F + 1.35, 10.35, F + 1.65, GY + 0.035, PY, 'ls_ask')
panel(9.75, F + 1.35, 10.35, F + 1.65, GY + 0.034, NY, 'ls_tan')
for z in (F + 0.45, F + 1.15, F + 1.8):
    box((10.0, Y0, z), (12.9, Y0 + 0.5, z + 0.04), 'cj_wood1', skip='y')
    x = 10.05
    while x < (12.1 if z < F + 1.5 else 12.6):
        w, h = rng.uniform(0.3, 0.62), rng.uniform(0.18, 0.42)
        x1 = min(x + w, 12.85)
        texture = rng.choice(('ls_red', 'ls_blue', 'ls_tan', 'ls_olive', 'ls_dark', 'ls_tan'))
        box((x, Y0 + 0.06, z + 0.04), (x1, Y0 + 0.44, z + 0.04 + h), texture, skip='yz')
        for u in (x + 0.08, x1 - 0.11):
            box((u, Y0 + 0.06, z + 0.04), (u + 0.03, Y0 + 0.445, z + 0.043 + h), 'ls_brass', skip='yz')
        mid = (x + x1) / 2
        box((mid - 0.07, Y0 + 0.445, z + 0.04 + h * 0.62), (mid + 0.07, Y0 + 0.475, z + 0.04 + h * 0.62 + 0.03), 'ls_dark', skip='y')
        x = x1 + rng.uniform(0.04, 0.12)
board = own.game(2406, 12.45, -13.3, F + 0.02)      # a surfboard, 200 miles from the sea
q = [(12.1, GY + 0.045, F + 0.82), (12.7, GY + 0.045, F + 0.79), (12.7, GY + 0.045, F + 1.09), (12.1, GY + 0.045, F + 1.12)]
m.face(q, PY, 'ls_tag', uv=[(1, 1), (0, 1), (0, 0), (1, 0)])

# ------------------------------------------------------------------------------------------------------------- small things
# The timetable on the side of the ticket office that people see from the street door, and a notice on the other side.
box((BX0 - 0.02, -12.82, F + 1.45), (BX0, -12.08, F + 2.37), 'ls_dark', skip='X')
side(-12.79, F + 1.48, -12.11, F + 2.34, BX0 - 0.025, NX, 'ls_times', light=1.05)
side(-13.0, F + 1.6, -12.45, F + 1.9, BX1 + 0.012, PX, 'ls_smoke')
# Two short rows of posts and a rope that keep the queue before the window.
for x in (4.75, 7.95):
    for y in (-11.8, -11.0):
        rod((x, y, F), (x, y, F + 0.03), 0.14, 'ls_brass', sides=10)
        rod((x, y, F), (x, y, F + 0.95), 0.025, 'ls_brass', sides=8)
        rod((x, y, F + 0.95), (x, y, F + 1.0), 0.045, 'ls_brass', sides=8)
        solid((x - 0.04, y - 0.04, F), (x + 0.04, y + 0.04, F + 1.0))
    rod((x, -11.8, F + 0.9), (x, -11.4, F + 0.78), 0.022, 'ls_red', sides=6, caps=False)
    rod((x, -11.4, F + 0.78), (x, -11.0, F + 0.9), 0.022, 'ls_red', sides=6, caps=False)
    solid((x - 0.02, -11.8, F + 0.6), (x + 0.02, -11.0, F + 0.95))
# A mat inside each door.
for x0, x1 in ((0.0, 0.85), (11.8, 12.65)):
    m.face([(x0, DY - 0.75, F + 0.012), (x1, DY - 0.75, F + 0.012), (x1, DY + 0.75, F + 0.012), (x0, DY + 0.75, F + 0.012)], UPW,
           'ls_mat', uv=[(1, 1), (1, 0), (0, 0), (0, 1)] if x0 < 6 else [(0, 0), (0, 1), (1, 1), (1, 0)])


def suitcase(x, y, z, w, d, h, texture):
    box((x, y, z), (x + w, y + d, z + h), texture, skip='z')
    for u in (x + w * 0.2, x + w * 0.74):
        box((u, y - 0.004, z), (u + w * 0.06, y + d + 0.004, z + h + 0.004), 'ls_brass', skip='z')
    box((x + w * 0.38, y + d * 0.4, z + h), (x + w * 0.62, y + d * 0.6, z + h + 0.05), 'ls_dark', skip='z')


# A porter's trolley with somebody's luggage, south of the way to the platform.
box((10.15, -11.5, F + 0.14), (11.35, -10.9, F + 0.2), 'cj_wood1')
for x in (10.22, 11.22):
    for y in (-11.48, -10.98):
        rod((x, y, F + 0.08), (x + 0.06, y, F + 0.08), 0.08, 'ls_dark', sides=8)
for y in (-11.48, -10.94):
    box((11.31, y, F + 0.2), (11.35, y + 0.04, F + 1.0), 'ls_iron', skip='z')
box((11.31, -11.48, F + 0.96), (11.35, -10.9, F + 1.0), 'ls_iron')
suitcase(10.22, -11.44, F + 0.2, 0.68, 0.46, 0.26, 'ls_tan')
suitcase(10.3, -11.38, F + 0.46, 0.5, 0.36, 0.2, 'ls_blue')
suitcase(10.95, -11.3, F + 0.2, 0.3, 0.3, 0.42, 'ls_red')
solid((10.15, -11.5, F), (11.35, -10.9, F + 1.0))
# The one who has just arrived has a suitcase. The one beside her has nothing left.
suitcase(12.5, -6.1, F, 0.45, 0.2, 0.42, 'ls_olive')
solid((12.48, -6.12, F), (12.97, -5.88, F + 0.45))
# The bag of the sleeper, and a paper that somebody left.
suitcase(8.25, BENCH_Y - 0.72, F, 0.36, 0.22, 0.3, 'ls_blue')
z = F + 0.463
m.face([(6.75, BENCH_Y - 0.46, z), (7.1, BENCH_Y - 0.42, z), (7.07, BENCH_Y - 0.17, z), (6.72, BENCH_Y - 0.21, z)], UPW, 'ls_paper',
       uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
# A palm of the game in two corners.
for x, y in ((0.1, -7.0), (8.9, -13.4)):
    own.game(2011, x, y, F)
    solid((x - 0.22, y - 0.22, F), (x + 0.22, y + 0.22, F + 1.2))

# A brass sill under each pair of doors, between the floor of the hall and the pavement outside.
for x0, x1 in ((OW - 0.02, X0 + 0.02), (X1 - 0.02, OE + 0.02)):
    box((x0, DOOR[0], F - 0.08), (x1, DOOR[1], F + 0.004), 'ls_brass', skip='z')

# ------------------------------------------------------------------------------------------------------------- lamps and clock
for x in (1.0, 3.55, 6.25, 8.95, 11.6):
    for y in (-7.0, -11.0):
        if (x, y) == (6.25, -11.0):          # this lamp would hang in front of the departure board
            continue
        rod((x, y, C), (x, y, C - 0.55), 0.012, 'ls_brass', sides=5, caps=False)
        rod((x, y, C - 0.55), (x, y, C - 0.7), 0.05, 'ls_brass', end_radius=0.17, caps=False)
        rod((x, y, C - 0.7), (x, y, C - 0.86), 0.17, 'ls_lamp', sides=10, end_radius=0.09)
CX = 3.4
rod((CX, DY, C), (CX, DY, F + 3.25), 0.025, 'ls_iron')
box((CX - 0.09, DY - 0.34, F + 2.6), (CX + 0.09, DY + 0.34, F + 3.28), 'ls_dark')
side(DY - 0.3, F + 2.64, DY + 0.3, F + 3.24, CX - 0.093, NX, 'ls_clock', light=1.15)
side(DY - 0.3, F + 2.64, DY + 0.3, F + 3.24, CX + 0.093, PX, 'ls_clock', light=1.15)
# A waste bin beside each door.
for x, y in ((0.0, -11.0), (12.65, -11.0)):
    rod((x, y, F), (x, y, F + 0.75), 0.2, 'ls_green', sides=10)
    rod((x, y, F + 0.75), (x, y, F + 0.8), 0.215, 'ls_brass', sides=10)
    solid((x - 0.2, y - 0.2, F), (x + 0.2, y + 0.2, F + 0.8))
m.make()
glass.make(glass=True)
p.wall_sign([trim.part()], (0, 0, 0))

# ------------------------------------------------------------------------------------------------------------- the doors
for x in (OW + 0.1, OE - 0.1):
    p.door('shop_narrow', (x, DY - 0.95, F), 90)
    p.door('shop_narrow', (x, DY + 0.95, F), 270)

# ------------------------------------------------------------------------------------------------------------- the building
holes = [(OW, *DOOR, F - 0.02, TOP), (OE, *DOOR, F - 0.02, TOP), (OE, *EAST_WINDOW, SILL, HEAD)] + [(OW, a, b, SILL, HEAD) for a, b in WEST_WINDOWS]
for at, a, b, z0, z1 in holes:
    low, high = np.array((at - 0.12, a, z0)), np.array((at + 0.12, b, z1))
    frame = p.in_building(p.building)
    p.change_building([cut.part(q, low, high, **frame) for q in p.building.parts], cut.collision(p.building.collision, low, high, **frame))

p.opening((OW, DOOR[0], F - 0.1), (X0, DOOR[1], TOP), axis=0)
p.opening((X1, DOOR[0], F - 0.1), (OE, DOOR[1], TOP), axis=0)
for a, b in WEST_WINDOWS:
    p.opening((OW, a, SILL), (X0, b, HEAD), axis=0)
p.opening((X1, EAST_WINDOW[0], SILL), (OE, EAST_WINDOW[1], HEAD), axis=0)

# ------------------------------------------------------------------------------------------------------------- people


def at(x, y, z=F):
    return p.world((x, y, z))[0]


def point(x, y, z=F + 1.0):
    return '%.2f,%.2f,%.2f' % tuple(at(x, y, z))


def heading(dx, dy):
    return round(math.degrees(math.atan2(-dx, dy))) % 360


# The clerks and two travellers have a day.
h = life.Home(p)
for name, x, y in (('street', -2.6, DY), ('door', 1.0, DY), ('mid', 3.4, DY), ('east', 9.6, DY), ('exit', 12.2, DY),
                   ('platform', 14.6, DY), ('staff', 3.3, -13.35), ('inside', 5.0, -13.35), ('till', 6.3, -12.95),
                   ('south', 3.4, -8.3), ('north', 3.4, -6.0), ('northe', 6.6, -5.6), ('phone', 1.9, -11.6), ('edge', 15.8, -5.5)):
    h.point(name, x, y, F)
h.link('street', 'door', 'mid', 'east', 'exit', 'platform', 'edge')
h.link('mid', 'staff', 'inside', 'till')
h.link('mid', 'south', 'north', 'northe')
h.link('mid', 'phone')
SEAT_UP = 0.46 - 0.37
h.spot('till', 'till', (6.3, -12.72), (0, 1), 'stand', F)
h.spot('bench', 'south', (4.2, BENCH_Y - 0.27), (0, -1), 'sit', F, up=SEAT_UP)
h.spot('map', 'northe', (7.2, BENCH_Y + 0.27), (0, 1), 'sit', F, up=SEAT_UP)
h.spot('phone', 'phone', (1.9, -13.2), (0, -1), 'talk', F)
h.spot('trains', 'edge', (16.6, -5.2), (1, 0), 'look', F)
h.spot('door', 'platform', (15.4, -11.0), (1, 0), 'stand', F)
h.away(-2.6, -34.0, F)
h.away(-2.6, -40.0, F)
h.away_during('TAXIODD', 'FREIGHT')
h.person(219, 'woman', {6: 'till', 14: 'out'})
h.person(57, 'man', {14: 'till', 22: 'out'})
h.person(14, 'man', {5: 'bench', 6: 'trains', 7: 'out', 10: 'phone', 11: 'door', 12: 'out', 17: 'bench', 18: 'trains', 19: 'out'})
h.person(56, 'woman', {8: 'map', 9: 'door', 10: 'out', 13: 'map', 15: 'trains', 16: 'out', 22: 'bench', 23: 'trains', 0: 'out'})
p.explain('life: the place still has a [Crowd.]', 'the [Crowd] holds other people: those who wait and the seller of the kiosk')

# Those who wait. (model, x, y, direction, animation, what they do)
SIT = F + 1.0
PEOPLE = [(32, 1.55, -5.55, (0, -1), 'INT_SHOP, shop_cashier', 'sells papers and coffee in the kiosk'),
          (234, WB[2] - 0.28, -7.75, (-1, 0), 'INT_OFFICE, OFF_Sit_Bored_Loop', 'lost everything at the tables and goes home'),
          (216, WB[2] - 0.28, -6.75, (-1, 0), 'INT_OFFICE, OFF_Sit_Drink', 'has just arrived, full of hope, beside him'),
          (58, 8.0, BENCH_Y - 0.27, (0, -1), 'INT_HOUSE, LOU_Loop', 'sleeps on the long bench'),
          (185, 5.25, BENCH_Y - 0.27, (0, -1), 'INT_OFFICE, OFF_Sit_Read', 'reads the paper under the board')]
p.ini = '''[Indoor.LindenStation]
Box=%.1f,%.1f,%.1f, %.1f,%.1f,%.1f
NameText=Linden Station
Sky=4
Windows=1
Street=1

[Crowd.LindenStation]
Center=%s
Radius=45
%s
''' % (*at(OW, Y0, F - 0.4), *at(OE, Y1, C + 0.3), point(6.3, DY),
       '\n'.join('Ped%d=%d, %s, %d\nPed%dAnim=%s' % (i + 1, model, point(x, y, SIT), heading(*look), i + 1, anim)
                 for i, (model, x, y, look, anim, _) in enumerate(PEOPLE)))
p.zone_numbers = 'Rotation=0.000'

# ------------------------------------------------------------------------------------------------------------- what must work
p.street = at(-3.0, DY, F + 0.3)
p.goals = {name: at(x, y, F + 0.3) for name, x, y in (
    ('inside the street door', 0.9, DY), ('at the ticket window', 6.3, -11.4), ('at the kiosk', 1.6, -7.1), ('the telephones', 1.9, -12.9),
    ('the lockers', 10.8, -5.9), ('the map', 6.0, -5.6), ('under the board', 5.0, -8.3), ('the lost property', 11.2, -11.7),
    ('the window bench', 11.9, -7.2), ('behind the ticket window', 6.3, -12.9))}
EYES = [at(x, y, F + 1.65) for x, y in ((0.6, DY), (3.0, -8.0), (6.0, -10.6), (9.0, -9.0), (12.3, DY), (10.6, -5.9), (6.0, -5.5), (1.8, -7.4),
                                        (1.5, -12.0), (3.2, -12.8), (6.3, -12.9), (5.0, -13.3), (10.8, -11.4), (9.0, -13.0), (10.6, -7.2),
                                        (1.0, -5.4))]

# ------------------------------------------------------------------------------------------------------------- pictures
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name)


def view(eye, target, size=(800, 450), fov=80, **kw):
    return scene.picture(p.things(), at(eye[0], eye[1], F + eye[2]), at(target[0], target[1], F + target[2]), size, fov, **kw)


def save_sheet(path, views, size=(800, 450), columns=2):
    out = Image.new('RGB', (size[0] * columns, size[1] * ((len(views) + columns - 1) // columns)))
    for i, v in enumerate(views):
        out.paste(v, (size[0] * (i % columns), size[1] * (i // columns)))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out.save(path + '.tmp.png')
    os.replace(path + '.tmp.png', path)


def overhead(height, x=6.3, y=-9.4, up=11.0, fov=72, size=(800, 450), **kw):
    return view((x, y - 0.01, up), (x, y, 0), size, fov, cut=at(0, 0, F + height)[2], **kw)


def progress():
    save_sheet(os.path.join(OUT, 'progress.png'), [
        view((-13.0, -18.0, 2.6), (0.0, -9.5, 1.7), fov=65), view((0.3, -10.4, 2.0), (9.0, -8.6, 1.0), fov=90),
        view((10.6, -8.7, 2.0), (3.0, -11.4, 1.3), fov=90), overhead(2.4)])


SHOTS = {
    'out': [((-13.0, -18.0, 2.6), (0.0, -9.5, 1.7), 65), ((-4.0, -9.6, 1.7), (0.0, -9.6, 1.6), 80), ((22.0, -16.0, 3.0), (13.0, -8.5, 1.5), 65),
            ((17.0, -9.6, 1.7), (13.0, -9.6, 1.6), 80)],
    'views': [((0.3, -10.4, 2.0), (9.0, -8.6, 1.0), 90), ((10.6, -8.7, 2.0), (3.0, -11.4, 1.3), 90), ((12.6, -10.2, 2.1), (4.0, -6.5, 0.9), 90),
              ((0.3, -8.8, 2.0), (4.0, -13.0, 1.0), 90)],
    'near': [((6.3, -9.6, 1.7), (6.3, -12.0, 1.8), 75), ((1.4, -8.6, 1.7), (1.4, -5.5, 1.2), 75), ((10.8, -7.6, 1.6), (10.8, -5.0, 1.0), 80),
             ((11.2, -10.0, 1.8), (11.2, -13.5, 1.1), 75)],
    'near2': [((1.6, -11.4, 1.7), (1.3, -13.8, 1.4), 80), ((6.0, -5.2, 1.7), (6.2, -7.1, 0.6), 90), ((9.0, -8.9, 1.7), (12.0, -6.9, 1.0), 80),
              ((5.0, -13.4, 1.7), (7.0, -11.8, 1.0), 95)],
}

if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'tmp'), exist_ok=True)
    if 'look' in sys.argv:
        for name, shots in SHOTS.items():
            if name in sys.argv or len(sys.argv) == 2:
                save_sheet(os.path.join(OUT, 'tmp', name + '.png'), [view(e, t, fov=f) for e, t, f in shots])
        progress()
        sys.exit()
    for t in p.things():  # read every texture once before the checks draw in several threads
        for q in t.parts:
            for material in q.materials:
                if material['texture']:
                    txd.image(t.archive, material['texture'])
    problems = sets.clashes(p) + p.check(EYES)
    print('\n'.join(problems) or 'every check passed')
    print(p.save())
    save_sheet(os.path.join(OUT, 'views.png'), [view(e, t, fov=f) for name in SHOTS for e, t, f in SHOTS[name]] + [overhead(2.4), overhead(3.0, swings=p)])
    progress()
