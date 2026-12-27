"""The blasters' hut at Hunter Quarry: the long site hut at the top of the pit, with its painted door and its three painted windows
made real. Three rooms in a row, from the door end: the hat room (hard hats with names, lockers, the explosives cupboard), the
foreman's office (the pinned survey of the pit, the siren times, his dusty desk with one clean photograph) and the mess room (card
table, stove, lunch boxes, children's drawings and what came out of the rock).

The quarry missions and Explosive Situation (CASINO2) put cars, people and cameras around this hut, all of them outdoors. The hut
keeps its walls, and the only new opening to that side is the door where the painted door was.

All positions are in the frame of the building: the door is at -x, the three windows at +x, the hut runs along y."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

import cut
import flat
import life
import music
import people
import pictures
import scene
import sets
from place import Place

p = Place('QuarryBlasters', 'des_shed3_01', (821.4, 862.1), 19620)
building = p.building

F = 0.79                                    # our floor, 3 cm over the porch
X0, X1 = -2.29, 2.31                        # inner faces of the long walls
Y0, Y1 = -8.82, 8.78                        # inner faces of the end walls
E, R = F + 2.24, F + 2.35                   # the pitched ceiling: at the long walls and under the ridge
MID = (X0 + X1) / 2
OUT, OUT_EAST = -2.49, 2.51                 # outer faces of the long walls
P1, P2 = 4.50, -2.50                        # the walls between the rooms, each from here 10 cm towards +y
DOOR = (5.945, 6.835)                       # the street door, inside the painted one of 1.0 m
ARCH = (0.25, 1.35)                         # the open way from the hat room to the office
MESS_DOOR = (0.30, 1.19)
WINDOWS = ((2.24, 3.05), (-1.84, -1.02), (-6.41, -5.59))
SILL, HEAD = 1.23, 2.68


# ---------------------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, int(size))


def worn(image, seed, amount=7, stains=0):
    rng = np.random.default_rng(seed)
    w, h = image.size
    a = np.asarray(image.convert('RGB'), float) + rng.normal(0, amount, (h, w, 1))
    for _ in range(stains):
        x, y, r = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(w / 30, w / 8)
        yy, xx = np.mgrid[0:h, 0:w]
        d = np.hypot(xx - x, yy - y) / r
        a *= 1 - 0.09 * np.clip(1 - d, 0, 1)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def tex(name, image, **options):
    """Draw at any size: the texture has sides that are powers of two, and its face gives it the right shape."""
    p.texture(name, image.resize(tuple(2 ** round(math.log2(v)) for v in image.size), Image.LANCZOS), **options)


def grain(name, colour, seed, amount=6, stains=3, seams=0, rust=0):
    """A plain surface: noise, stains and, for plywood, seams with nail heads."""
    rng = np.random.default_rng(seed)
    a = np.ones((128, 128, 3)) * colour
    streak = np.repeat(rng.normal(0, 1, (128, 16)), 8, axis=1)
    a += (streak * amount * .7)[..., None]
    image = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(image)
    if seams:
        for x in range(0, 128, 128 // seams):
            d.line((x, 0, x, 127), fill=tuple(int(c * .62) for c in colour), width=2)
            for y in range(6, 128, 30):
                d.point((x + 5, y + 1), fill=tuple(int(c * .55) for c in colour))
    for _ in range(rust):
        x, y = rng.integers(8, 120), rng.integers(8, 120)
        d.ellipse((x - 3, y - 3, x + rng.integers(2, 9), y + rng.integers(2, 6)), fill=(128, 76, 46))
    tex(name, worn(image, seed, amount, stains), plain=True)


grain('qb_ply', (184, 148, 102), 1, 7, 5, seams=2)        # plywood, one sheet 1.2 m wide
grain('qb_dado', (116, 104, 76), 2, 7, 9)                 # the lower part, drab paint with scuffs
grain('qb_floor', (138, 124, 106), 3, 10, 14)             # concrete with the dust of the pit
grain('qb_wood', (126, 90, 58), 4, 10, 4)
grain('qb_paint', (226, 224, 214), 5, 4, 4)               # tinted on each face
grain('qb_steel', (132, 136, 138), 6, 6, 4)
grain('qb_rust', (122, 84, 62), 7, 12, 8, rust=30)
# corrugated roof sheets, seen from below
x = np.tile(np.arange(128), (128, 1))
a = np.array((150, 150, 144), float) * (1 + .16 * np.sin(x / 128 * 10 * 2 * math.pi))[..., None]
p.texture('qb_tin', worn(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 8, 6, 8), plain=True)
# a table top under a coat of pale dust, with rings and the trail of a finger
image = worn(Image.new('RGB', (256, 256), (170, 146, 118)), 9, 16, 14)
d = ImageDraw.Draw(image)
for cx, cy in ((60, 190), (196, 60)):
    d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), outline=(146, 120, 94), width=4)
d.line((120, 214, 214, 196), fill=(150, 122, 94), width=12)
p.texture('qb_dust', image, plain=True)
sets.glass(p)


def paper(name, size, ground, lines, border=None, seed=None, stains=2):
    """A sign or a paper. lines: (text, y as a share of the height, letter size, colour, font[, x share])."""
    w, h = size
    image = Image.new('RGB', size, ground)
    d = ImageDraw.Draw(image)
    if border:
        d.rectangle((4, 4, w - 5, h - 5), outline=border, width=max(2, w // 80))
    for text, y, letters, colour, face, *left in lines:
        f = font(letters, face)
        anchor, x_ = ('lm', left[0] * w) if left else ('mm', w / 2)
        while (x_ + d.textlength(text, font=f) if left else d.textlength(text, font=f) + .1 * w) > .93 * w and f.size > 6:
            f = font(f.size - 1, face)
        box = d.textbbox((x_, y * h), text, font=f, anchor=anchor)
        assert .03 * w <= box[0] and box[2] <= .97 * w and .02 * h <= box[1] and box[3] <= .98 * h, (name, text, 'leaves its sign')
        d.text((x_, y * h), text, font=f, fill=colour, anchor=anchor)
    tex(name, worn(image, len(name) if seed is None else seed, 6, stains))


INK, RED, BLUE, CREAM, WHITEP, YELLOWP = (34, 32, 34), (150, 34, 28), (30, 52, 112), (232, 222, 192), (238, 236, 228), (232, 196, 40)
paper('qb_office', (512, 256), (66, 62, 56), [('HUNTER QUARRY', .27, 62, CREAM, 'impact'), ('SITE OFFICE', .56, 54, YELLOWP, 'impact'),
                                               ('ALL VISITORS REPORT HERE', .82, 30, CREAM, 'arialbd')], CREAM)
paper('qb_siren', (384, 512), WHITEP, [
    ('BLAST SIRENS', .09, 46, RED, 'impact'),
    ('1 LONG', .22, 36, INK, 'arialbd', .07), ('clear the face', .29, 27, INK, 'arial', .07),
    ('3 SHORT', .41, 36, INK, 'arialbd', .07), ('firing in one minute', .48, 27, INK, 'arial', .07),
    ('2 LONG', .60, 36, INK, 'arialbd', .07), ('all clear', .67, 27, INK, 'arial', .07),
    ('SHOTS: 10:00   12:30   15:30', .81, 24, INK, 'courbd'), ('Count the bangs.', .91, 30, BLUE, 'segoepr')], INK)
paper('qb_locked', (512, 320), YELLOWP, [('DANGER', .19, 84, INK, 'impact'), ('EXPLOSIVES', .45, 66, RED, 'impact'),
                                          ('THIS CUPBOARD IS TO BE', .68, 34, INK, 'arialbd'), ('LOCKED AT ALL TIMES', .84, 38, INK, 'arialbd')], INK)
paper('qb_note', (128, 64), (170, 200, 160), [('100', .5, 36, (40, 80, 50), 'segoeprb'), ('- - - - - -', .86, 14, (40, 80, 50), 'segoeprb'), ('- - - - - -', .14, 14, (40, 80, 50), 'segoeprb')])
paper('qb_keytag', (128, 64), CREAM, [('KEY', .52, 44, INK, 'segoeprb')])
paper('qb_aid', (128, 128), WHITEP, [('FIRST AID', .80, 21, INK, 'arialbd')], seed=3)
paper('qb_clocknote', (256, 128), (250, 244, 190), [('Runs 4 min slow', .30, 28, BLUE, 'segoepr'), ('after every shot.', .68, 28, BLUE, 'segoepr')])
for n, name in enumerate(('DUTCH', 'BIG ED', 'PEPE', 'MOSS', 'LENNY', 'THE KID')):
    paper('qb_name%d' % n, (128, 48), (228, 222, 200), [(name, .52, 26, INK, 'arialbd')], seed=20 + n)
for name, lines in (('qb_boot', ('ONE BOOT', '18 m, east face')), ('qb_bone', ('BONE', 'cow? DUTCH SAYS NOT')),
                    ('qb_bottle', ('BOTTLE, FULL', 'do not open')), ('qb_bike', ('BICYCLE', '14 m down. No road.')),
                    ('qb_hat', ('TIN HAT', 'the old workings'))):
    paper(name, (256, 96), CREAM, [(lines[0], .30, 30, INK, 'courbd'), (lines[1], .72, 22, BLUE, 'segoepr')])
paper('qb_tally', (512, 256), (44, 62, 52), [
    ('SHOTS THIS WEEK', .14, 36, WHITEP, 'segoepr'),
    ('MON  |||          TUE  ||||', .40, 30, WHITEP, 'segoepr'), ('WED  ||           THU  ||||| |', .60, 30, WHITEP, 'segoepr'),
    ('DAYS SINCE A WINDOW BROKE:  2', .84, 28, (236, 214, 120), 'segoepr')], (120, 90, 60))
image = Image.new('RGB', (256, 384), (236, 232, 218))
d = ImageDraw.Draw(image)
image.paste(pictures.photo((650, 780, 45), (600, 880, -35), (232, 150)), (12, 12))
d.text((128, 190), 'JULY 1992', font=font(32), fill=RED, anchor='mm')
for i in range(31):
    cx, cy = 26 + 34 * ((i + 3) % 7), 226 + 28 * ((i + 3) // 7)
    d.text((cx, cy), str(i + 1), font=font(15), fill=INK, anchor='mm')
tex('qb_calendar', worn(image, 11))

# The survey: the pit seen from straight above, as the game has it.
image = pictures.photo((622, 871, 370), (623, 871, -40), (1024, 768), radius=330, fov=62)
image = ImageEnhance.Contrast(ImageEnhance.Brightness(image).enhance(1.25)).enhance(1.35)
image = Image.blend(image, Image.new('RGB', image.size, (232, 214, 170)), .18)
d = ImageDraw.Draw(image)
for k in range(1, 8):
    d.line((k * 128, 0, k * 128, 768), fill=(96, 84, 68), width=1)
for k in range(1, 6):
    d.line((0, k * 128, 1024, k * 128), fill=(96, 84, 68), width=1)


def label(text, at, size=34, colour=INK):
    box = d.textbbox(at, text, font=font(size), anchor='mm')
    d.rectangle((box[0] - 8, box[1] - 5, box[2] + 8, box[3] + 5), fill=(240, 232, 206), outline=colour, width=2)
    d.text(at, text, font=font(size), fill=colour, anchor='mm')


label('HUNTER QUARRY', (222, 56), 48)
label('SURVEY 1991', (170, 122), 34)
label('NORTH FACE', (640, 66), 40, RED)
label('OLD WORKINGS', (210, 640), 40)
label('CRUSHER', (520, 460), 38)
label('YOU ARE HERE', (860, 400), 36, BLUE)
for y_ in range(150, 660, 34):
    d.line((716, y_, 736, y_ + 18), fill=RED, width=5)
p.texture('qb_map', worn(image, 4, 4, 2).resize((1024, 1024), Image.LANCZOS))

# The one photograph without dust: a green hill, before there was a hole.
photo = pictures.photo((-560, -1600, 45), (-760, -1630, 60), (232, 168), radius=300)
image = Image.new('RGB', (256, 224), (248, 246, 238))
image.paste(photo, (12, 12))
ImageDraw.Draw(image).text((128, 202), 'our hill, 1968', font=font(28, 'segoepr'), fill=BLUE, anchor='mm')
tex('qb_photo', image)


def crayon(name, seed, draw):
    """A drawing by somebody of six: thick shaky lines on white paper."""
    rng = np.random.default_rng(seed)
    image = Image.new('RGB', (256, 192), (242, 240, 232))
    d = ImageDraw.Draw(image)

    def line(points, colour, width=6, close=False):
        pts = []
        for a, b in zip(points, points[1:] + (points[:1] if close else [])):
            for k in np.linspace(0, 1, 7):
                pts.append(tuple(np.array(a) * (1 - k) + np.array(b) * k + rng.normal(0, 1.6, 2)))
        d.line(pts, fill=colour, width=width, joint='curve')

    def ring(cx, cy, r, colour, width=6):
        line([(cx + r * math.cos(k), cy + r * math.sin(k)) for k in np.linspace(0, 2 * math.pi, 11)], colour, width)

    def words(text, at, size, colour):
        x_ = at[0]
        for ch in text:
            d.text((x_, at[1] + rng.normal(0, 2.5)), ch, font=font(size, 'comicbd'), fill=colour)
            x_ += d.textlength(ch, font=font(size, 'comicbd')) + 2

    draw(line, ring, words)
    tex(name, worn(image, seed, 8, 1))


BROWN, ORANGE, YEL, GREEN, SKY, PURPLE = (140, 90, 50), (228, 120, 30), (234, 196, 20), (60, 140, 60), (60, 120, 210), (120, 60, 140)
crayon('qb_draw1', 31, lambda line, ring, words: (
    line([(20, 170), (110, 50), (200, 170)], BROWN, 8), line([(20, 172), (236, 172)], GREEN, 9),
    [line([(112, 46), (112 + 46 * math.cos(k), 46 + 40 * math.sin(k))], (ORANGE, RED)[i % 2], 7) for i, k in enumerate(np.linspace(math.pi, 2 * math.pi, 7))],
    words('BOOM', (150, 30), 30, RED)))
crayon('qb_draw2', 32, lambda line, ring, words: (
    line([(30, 130), (30, 70), (150, 90), (150, 130)], YEL, 9, True), line([(152, 130), (152, 60), (206, 60), (214, 130)], YEL, 9, True),
    ring(64, 148, 20, INK, 9), ring(182, 148, 20, INK, 9), line([(168, 76), (196, 76)], SKY, 8), words('DADS TRUK', (44, 14), 26, BLUE)))
crayon('qb_draw3', 33, lambda line, ring, words: (
    ring(96, 70, 20, INK, 5), line([(72, 56), (80, 36), (112, 34), (122, 56)], ORANGE, 8, True), line([(96, 92), (96, 140)], INK, 6),
    line([(62, 104), (96, 108), (134, 90)], INK, 6), line([(96, 140), (74, 174)], INK, 6), line([(96, 140), (120, 174)], INK, 6),
    ring(212, 36, 18, YEL, 8), words('DAD', (168, 126), 34, PURPLE), line([(88, 78), (96, 82), (106, 77)], RED, 4)))
crayon('qb_draw4', 34, lambda line, ring, words: (
    line([(40, 160), (40, 96), (130, 96), (130, 160)], RED, 7, True), line([(30, 98), (86, 50), (142, 98)], BROWN, 8),
    line([(70, 160), (70, 124), (98, 124), (98, 160)], BLUE, 6), ring(196, 46, 20, YEL, 8), line([(10, 166), (246, 166)], GREEN, 9),
    line([(170, 165), (186, 128), (206, 165)], PURPLE, 7), words('by Rosie', (146, 68), 22, RED)))
for n, (suit, colour) in enumerate((('7 ♦', RED), ('K ♠', INK), ('3 ♥', RED), ('10 ♣', INK))):
    paper('qb_card%d' % n, (64, 96), WHITEP, [(suit, .5, 26, colour, 'seguisym')], seed=40 + n, stains=0)
image = Image.new('RGB', (64, 96), WHITEP)
d = ImageDraw.Draw(image)
d.rectangle((6, 6, 57, 89), fill=(128, 40, 36))
for k in range(-96, 96, 14):
    d.line((6, k + 6, 57, k + 57), fill=(190, 150, 110), width=2)
tex('qb_back', image)
image = Image.new('RGB', (256, 256), (240, 238, 228))
d = ImageDraw.Draw(image)
d.ellipse((6, 6, 249, 249), outline=INK, width=8)
for k in range(12):
    a_ = k * math.pi / 6
    d.text((128 + 96 * math.sin(a_), 128 - 96 * math.cos(a_)), str(k or 12), font=font(24), fill=INK, anchor='mm')
d.line((128, 128, 82, 96), fill=INK, width=9)
d.line((128, 128, 172, 62), fill=INK, width=6)
d.line((150, 16, 138, 60, 160, 92), fill=(120, 124, 130), width=2)        # the glass is cracked
d.ellipse((119, 119, 137, 137), fill=RED)
tex('qb_clock', worn(image, 5, 4, 1))

# ---------------------------------------------------------------------------------------------------------------- the shell
m = flat.Model(p)


def two_paints(axis, at, span, facing, holes=(), solid=True):
    m.wall(axis, at, span, F + 1.0, facing, 'qb_dado', holes, uv=1.0, base=F, solid=solid)
    m.wall(axis, at, span, E, facing, 'qb_ply', holes, uv=1 / 1.2, base=F + 1.0, solid=solid)


def gable(y, facing):
    """The triangle of an end wall under the pitched ceiling."""
    m.face([(X0, y, E), (X1, y, E), (MID, y, R)], (0, facing, 0), 'qb_ply', lambda q: np.stack([q[:, 0] / 1.2, -q[:, 2] / 1.2], 1))


door_hole = (*DOOR, F - 0.005, F + 2.07)
two_paints(0, X0, (Y0, P2), 1)
two_paints(0, X0, (P2 + 0.1, P1), 1)
two_paints(0, X0, (P1 + 0.1, Y1), 1, [door_hole])
windows = [(a, b, SILL, HEAD) for a, b in WINDOWS]
for span in ((Y0, P2), (P2 + 0.1, P1), (P1 + 0.1, Y1)):
    two_paints(0, X1, span, -1, windows)
two_paints(1, Y0, (X0, X1), 1)
two_paints(1, Y1, (X0, X1), -1)
gable(Y0, 1)
gable(Y1, -1)
for at, hole in ((P1, (*ARCH, F - 0.005, F + 2.12)), (P2, (*MESS_DOOR, F - 0.005, F + 2.07))):
    two_paints(1, at, (X0, X1), -1, [hole])
    two_paints(1, at + 0.1, (X0, X1), 1, [hole])
    gable(at, -1)
    gable(at + 0.1, 1)
    m.reveal(1, (hole[0], hole[1], F, hole[3]), at, at + 0.1, 'qb_wood', floor='qb_floor')
for y0, y1 in ((Y0, P2), (P2 + 0.1, P1), (P1 + 0.1, Y1)):
    m.rect(2, F, (X0, y0), (X1, y1), 1, 'qb_floor', 0.55, (170, 118), solid=True)
for a_, b_ in ((X0, MID), (MID, X1)):
    za, zb = (E, R) if a_ == X0 else (R, E)
    m.face([(a_, Y0, za), (b_, Y0, zb), (b_, Y1, zb), (a_, Y1, za)], (math.copysign(.3, zb - za), 0, -1), 'qb_tin',
           lambda q: np.stack([q[:, 1] / 1.3, q[:, 0] / 1.3], 1), (160, 112), solid=True)
m.reveal(0, (*DOOR, F, F + 2.07), OUT, X0, 'qb_steel', floor='qb_floor')
for a_, b_ in WINDOWS:
    m.reveal(0, (a_, b_, SILL, HEAD), X1, OUT_EAST, 'qb_wood')
m.make('ar_quarryhut_room')

# ---------------------------------------------------------------------------------------------------------------- our things
s = sets.Set(p, 'room', (0, 0, 0), -90, 7)      # facing -90: the set has the axes of the building
q = s.mesh
PAINT, WOOD, STEEL, RUST, DUST = 'qb_paint', 'qb_wood', 'qb_steel', 'qb_rust', 'qb_dust'
DARK, BLACK, CHROME, BRASS = (70, 70, 72), (36, 34, 34), (214, 218, 222), (214, 176, 96)
HARD = (236, 196, 40)


def box(x0, y0, z0, x1, y1, z1, texture=PAINT, colour=(255, 255, 255), solid=False, skip='', tile=1.0, faces=None):
    q.box((x0, y0, F + z0), (x1, y1, F + z1), texture, colour, tile, solid, skip, faces)


def rod(a, b, radius, texture=STEEL, colour=(255, 255, 255), sides=8, caps=True, end=None, inside=False):
    q.rod((a[0], a[1], F + a[2]), (b[0], b[1], F + b[2]), radius, texture, colour, sides, caps, end, inside)


def flat_(texture, points, normal, colour=(255, 255, 255), uv=None, light=1.0):
    q.face([(x_, y_, F + z_) for x_, y_, z_ in points], normal, texture, colour, uv=uv, fit=uv is None, light=light)


def sheet(texture, wall, along, z, width, height, out=0.012, tilt=0.0):
    """A paper or a board on a wall, centred at `along` and z over the floor, readable from the room. wall: the direction
    into the room, and the coordinate of the wall."""
    facing, at = wall
    axis = 0 if facing[1] == 'x' else 1
    sign = 1 if facing[0] == '+' else -1
    normal = np.zeros(3)
    normal[axis] = sign
    right = np.cross((0, 0, 1), normal)
    up = np.array((0.0, 0, 1))
    c, s_ = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    right, up = right * c + up * s_, up * c - right * s_
    middle = np.zeros(3)
    middle[axis], middle[1 - axis], middle[2] = at + sign * out, along, z - F
    corners = [middle + right * i * width / 2 + up * j * height / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    flat_(texture, corners, normal, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])


west, east, south_end, north_end = ('+x', X0), ('-x', X1), ('+y', Y0), ('-y', Y1)
hat_south, office_north, office_south, mess_north = ('+y', P1 + 0.1), ('-y', P1), ('+y', P2 + 0.1), ('-y', P2)


def disc(x_, y_, z0, z1, radius, colour, texture=PAINT, sides=12, end=None):
    rod((x_, y_, z0), (x_, y_, z1), radius, texture, colour, sides, end=end)


def hard_hat(x_, y_, z, colour=HARD, peak=(0, -1)):
    """z: the lower edge of its brim."""
    disc(x_, y_, z, z + 0.012, 0.145, colour)
    disc(x_, y_, z + 0.012, z + 0.075, 0.115, colour, end=0.098)
    disc(x_, y_, z + 0.075, z + 0.125, 0.098, colour, end=0.045)
    px, py = peak
    brim = [(x_ + px * far - py * side, y_ + py * far + px * side, z + 0.008) for far, side in ((0.19, 0.07), (0.19, -0.07), (0.10, -0.11), (0.10, 0.11))]
    for up in (1, -1):          # people see the peak of a hat on a hook from below
        flat_(PAINT, brim, (0, 0, up), colour, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])


def boot(x_, y_, z, colour=(92, 62, 40), turn=0.0):
    c, s_ = math.cos(turn), math.sin(turn)
    rod((x_, y_, z + 0.03), (x_, y_, z + 0.25), 0.062, PAINT, colour, 8, end=0.07)
    rod((x_, y_, z + 0.055), (x_ + 0.15 * c, y_ + 0.15 * s_, z + 0.05), 0.058, PAINT, colour, 8, end=0.048)
    rod((x_, y_, z), (x_, y_, z + 0.03), 0.072, PAINT, BLACK, 8)
    rod((x_ + 0.13 * c, y_ + 0.13 * s_, z), (x_ + 0.13 * c, y_ + 0.13 * s_, z + 0.028), 0.058, PAINT, BLACK, 8)


def lump(x_, y_, z, r, colour):
    """A broken stone of about the radius r, standing on z."""
    def ring(height, sizes, turn):
        return [(x_ + r * size * math.cos(turn + k * 2 * math.pi / 5), y_ + r * size * math.sin(turn + k * 2 * math.pi / 5), z + r * h)
                for k, (size, h) in enumerate(zip(sizes, height))]
    low = ring((0, 0, 0, 0, 0), (.8, .65, .85, .7, .75), 0.0)
    middle = ring((.55, .8, .5, .72, .62), (1.0, .85, 1.05, .9, .8), 0.35)
    high = ring((1.25, 1.05, 1.4, 1.1, 1.3), (.45, .6, .3, .55, .4), 0.1)
    centre = np.array((x_, y_, z + r * .6))
    for shade, a_, b_ in ((1.0, low, middle), (1.0, middle, high)):
        for k in range(5):
            for tri in ((a_[k], a_[(k + 1) % 5], b_[k]), (a_[(k + 1) % 5], b_[(k + 1) % 5], b_[k])):
                n = np.cross(np.subtract(tri[1], tri[0]), np.subtract(tri[2], tri[0]))
                n = n * np.sign(np.dot(n, np.mean(tri, axis=0) - centre)) / np.linalg.norm(n)
                flat_(RUST, list(tri), tuple(n), colour, uv=[(0, 0), (1, 0), (.5, 1)], light=0.75 + 0.25 * max(0.0, float(n[2])) + 0.1 * (k % 2))
    for k in range(1, 4):
        flat_(RUST, [high[0], high[k], high[k + 1]], (0, 0, 1), colour, uv=[(0, 0), (1, 0), (.5, 1)])


def mug(x_, y_, z, colour):
    rod((x_, y_, z), (x_, y_, z + 0.095), 0.04, PAINT, colour, 9, caps=False, inside=True)
    disc(x_, y_, z, z + 0.075, 0.037, (84, 56, 36), sides=9)
    box(x_ + 0.038, y_ - 0.008, z + 0.02, x_ + 0.062, y_ + 0.008, z + 0.075, PAINT, colour)


def lunch_box(x_, y_, z, colour, along=0):
    """A tin with a rounded lid and a handle. along: 0 its long side is along x, 1 along y."""
    w, d_ = (0.15, 0.08) if along == 0 else (0.08, 0.15)
    box(x_ - w, y_ - d_, z, x_ + w, y_ + d_, z + 0.12, PAINT, colour)
    a_ = (x_ - w, y_, z + 0.12) if along == 0 else (x_, y_ - d_, z + 0.12)
    b_ = (x_ + w, y_, z + 0.12) if along == 0 else (x_, y_ + d_, z + 0.12)
    rod(a_, b_, 0.078, PAINT, colour, 10)
    box(x_ - 0.05, y_ - 0.008, z + 0.20, x_ + 0.05, y_ + 0.008, z + 0.225, STEEL, DARK)
    box(x_ - 0.015, y_ - d_ - 0.006, z + 0.085, x_ + 0.015, y_ - d_, z + 0.13, STEEL, CHROME)


def chair(x_, y_, faces, colour=(196, 160, 120)):
    """A plain wooden chair with its middle at (x_, y_). faces: (dx, dy), where a person on it looks."""
    fx, fy = faces
    box(x_ - 0.22, y_ - 0.22, 0.42, x_ + 0.22, y_ + 0.22, 0.46, WOOD, colour)
    for dx in (-0.21, 0.16):
        for dy in (-0.21, 0.16):
            box(x_ + dx, y_ + dy, 0.0, x_ + dx + 0.05, y_ + dy + 0.05, 0.42, WOOD, colour, skip='zZ')
    for side in (-0.19, 0.14):
        px, py = x_ - fx * 0.195 + (side if fy else 0), y_ - fy * 0.195 + (side if fx else 0)
        box(px - (0.02 if fx else 0), py - (0.02 if fy else 0), 0.46, px + (0.02 if fx else 0.05), py + (0.02 if fy else 0.05), 0.92, WOOD, colour, skip='z')
    hx, hy = (0.022, 0.22) if fx else (0.22, 0.022)
    bx, by = x_ - fx * 0.195, y_ - fy * 0.195
    box(bx - hx, by - hy, 0.70, bx + hx, by + hy, 0.90, WOOD, colour)
    q.solid((x_ - 0.22, y_ - 0.22, F), (x_ + 0.22, y_ + 0.22, F + 0.46))
    q.solid((bx - hx - 0.01, by - hy - 0.01, F + 0.46), (bx + hx + 0.01, by + hy + 0.01, F + 0.92))


def table(x0, y0, x1, y1, top=0.74, texture=DUST, colour=(255, 255, 255)):
    box(x0, y0, top - 0.04, x1, y1, top, WOOD, (170, 130, 95), faces={'Z': dict(texture=texture, colour=colour, fit=True)})
    for x_ in (x0 + 0.05, x1 - 0.10):
        for y_ in (y0 + 0.05, y1 - 0.10):
            box(x_, y_, 0.0, x_ + 0.05, y_ + 0.05, top - 0.04, WOOD, (140, 105, 76), skip='zZ')
    q.solid((x0, y0, F), (x1, y1, F + top))


def lamp(y_):
    """An enamel shade on its flex from the ridge."""
    rod((MID, y_, 2.12), (MID, y_, R - F - 0.01), 0.008, PAINT, BLACK, 5, caps=False)
    rod((MID, y_, 1.99), (MID, y_, 2.13), 0.20, PAINT, (60, 96, 80), 10, caps=False, end=0.05, inside=True)
    q.rod((MID, y_, F + 1.98), (MID, y_, F + 2.05), 0.045, PAINT, (255, 240, 190), 8, True, 0.03)


# Roof: the tie beams under the sheets and the ridge beam.
for y_ in (-7.2, -4.0, -0.6, 2.9, 7.6):
    box(X0, y_ - 0.06, 2.14, X1, y_ + 0.06, 2.24, WOOD, (150, 112, 80), skip='xX')
box(MID - 0.05, Y0, 2.27, MID + 0.05, Y1, 2.33, WOOD, (130, 96, 68), skip='yYZ')
for y_ in (6.5, 1.6, -4.9):
    lamp(y_)

# ---- the hat room: a hook rail with the names, the bench and the boots
box(-2.05, Y1 - 0.035, 1.68, 1.95, Y1, 1.80, WOOD, (170, 125, 90), skip='Y')
for n, x_ in enumerate((-1.68, -1.01, -0.34, 0.33, 1.00, 1.67)):
    if n != 3:                  # MOSS is out on the face with his hat
        rod((x_, Y1 - 0.035, 1.76), (x_, Y1 - 0.15, 1.76), 0.012, STEEL, DARK, 6)
        hard_hat(x_, Y1 - 0.20, 1.735, (HARD, (222, 220, 210), HARD, HARD, (224, 116, 30), HARD)[n])
    else:
        rod((x_, Y1 - 0.035, 1.74), (x_, Y1 - 0.11, 1.74), 0.012, STEEL, DARK, 6)
    sheet('qb_name%d' % n, ('-y', Y1 - 0.035), x_, F + 1.62, 0.26, 0.095, out=0.004, tilt=(1.5, -2, 0, 2.5, -1, 3)[n])
    box(x_ - 0.14, Y1 - 0.03, 1.56, x_ + 0.14, Y1, 1.67, WOOD, (150, 112, 80), skip='Y')
box(-1.95, Y1 - 0.40, 0.42, 1.90, Y1 - 0.04, 0.47, WOOD, (186, 146, 104))
for x_ in (-1.9, -0.03, 1.82):
    box(x_, Y1 - 0.38, 0.0, x_ + 0.05, Y1 - 0.08, 0.42, STEEL, DARK, skip='z')
q.solid((-1.95, Y1 - 0.40, F), (1.90, Y1 - 0.04, F + 0.47))
for x_, turn in ((-1.55, -1.6), (-1.33, -1.7), (-0.5, -1.4), (-0.3, -1.55), (0.9, -1.9), (1.15, -1.5)):
    boot(x_, Y1 - 0.16, 0.0, (74, 48, 30) if x_ < 0 else (44, 38, 34), turn)
lunch_box(1.45, Y1 - 0.22, 0.47, (70, 100, 140))

# ---- the explosives cupboard, its sign and, beside it, its key
box(1.86, 6.35, 0.06, X1, 7.35, 1.50, PAINT, (168, 46, 36), skip='X', solid=True)
box(1.90, 6.38, 0.0, X1, 7.32, 0.06, STEEL, DARK, skip='zX')
box(1.852, 6.845, 0.12, 1.86, 6.855, 1.44, PAINT, BLACK, skip='X')                    # the gap between the two doors
for y_ in (6.79, 6.91):
    box(1.835, y_ - 0.012, 0.72, 1.86, y_ + 0.012, 0.92, STEEL, CHROME)
box(1.825, 6.815, 0.66, 1.85, 6.885, 0.73, STEEL, BRASS)                              # the padlock, shut
for y_ in (6.82, 6.87):
    box(1.832, y_, 0.73, 1.842, y_ + 0.008, 0.77, STEEL, CHROME)
box(1.832, 6.82, 0.765, 1.842, 6.878, 0.775, STEEL, CHROME)
sheet('qb_locked', east, 6.85, F + 1.82, 0.84, 0.52)
box(X1 - 0.018, 6.05, 0.90, X1, 6.19, 1.29, WOOD, (112, 80, 58), skip='X')
rod((X1 - 0.018, 6.12, 1.24), (X1 - 0.05, 6.12, 1.24), 0.007, STEEL, CHROME, 6)
for y0_, y1_, z0_, z1_ in ((-0.035, 0.035, 1.175, 1.19), (-0.035, 0.035, 1.23, 1.245), (-0.035, -0.02, 1.19, 1.23), (0.02, 0.035, 1.19, 1.23),
                           (-0.008, 0.008, 1.03, 1.175), (0.008, 0.045, 1.03, 1.046), (0.008, 0.035, 1.07, 1.086)):
    box(X1 - 0.05, 6.12 + y0_, z0_, X1 - 0.038, 6.12 + y1_, z1_, STEEL, (255, 206, 92))
sheet('qb_keytag', ('-x', X1 - 0.03), 6.12, F + 0.95, 0.15, 0.075, tilt=-8)
# first aid
box(X1 - 0.13, 5.10, 1.20, X1, 5.55, 1.62, PAINT, (238, 238, 232), skip='X')
sheet('qb_aid', ('-x', X1 - 0.13), 5.325, F + 1.41, 0.36, 0.34, out=0.003)
for y0_, y1_, z0_, z1_ in ((5.115, 5.535, 1.215, 1.222), (5.115, 5.535, 1.598, 1.605), (5.115, 5.122, 1.222, 1.598), (5.528, 5.535, 1.222, 1.598)):
    box(X1 - 0.135, y0_, z0_, X1 - 0.13, y1_, z1_, PAINT, (120, 122, 120), skip='X')    # the edge of its door
box(X1 - 0.16, 5.135, 1.36, X1 - 0.13, 5.155, 1.46, STEEL, CHROME, skip='X')            # the handle
for z_ in (1.26, 1.54):
    box(X1 - 0.145, 5.522, z_, X1 - 0.13, 5.538, z_ + 0.05, STEEL, DARK, skip='X')      # its hinges
for dy, dz in ((0.03, 0.09), (0.09, 0.03)):
    box(X1 - 0.137, 5.325 - dy, 1.46 - dz, X1 - 0.133, 5.325 + dy, 1.46 + dz, PAINT, (188, 36, 30), skip='X')
# three lockers, with dusty orange vests beside them
for i, x_ in enumerate((-2.25, -1.60, -0.95)):
    box(x_, P1 + 0.1, 0.0, x_ + 0.62, P1 + 0.55, 1.82, PAINT, ((112, 128, 120), (100, 116, 112), (120, 132, 118))[i], skip='zy', solid=True)
    box(x_ + 0.03, P1 + 0.55, 0.06, x_ + 0.59, P1 + 0.556, 1.77, PAINT, ((128, 146, 136), (116, 134, 128), (136, 150, 134))[i], skip='y')
    for k in range(3):
        box(x_ + 0.16, P1 + 0.556, 1.52 + 0.055 * k, x_ + 0.46, P1 + 0.559, 1.545 + 0.055 * k, PAINT, BLACK, skip='y')
    box(x_ + 0.49, P1 + 0.556, 0.95, x_ + 0.52, P1 + 0.58, 1.10, STEEL, CHROME)
hard_hat(-0.65, P1 + 0.30, 1.82, (222, 220, 210), (0, 1))

# ---- the office: the survey of the pit with its pins, over the chest for the plans
box(X1 - 0.03, -0.62, 0.86, X1, 1.82, 2.18, WOOD, (150, 112, 80), skip='X')
sheet('qb_map', ('-x', X1 - 0.03), 0.60, F + 1.52, 2.30, 1.24, out=0.004)
rng = np.random.default_rng(5)
PINS = ((196, 40, 34), (230, 190, 30), (40, 80, 170), (50, 130, 70), (236, 232, 222))


def on_map_wall(u, v):
    """u, v: shares of the survey from its left and its top."""
    return 0.60 + 1.15 - 2.30 * u, 2.14 - 1.24 * v


spots = [(0.45, 0.16), (0.52, 0.19), (0.57, 0.15), (0.41, 0.22), (0.62, 0.21), (0.30, 0.30), (0.27, 0.38), (0.33, 0.46), (0.25, 0.52),
         (0.69, 0.31), (0.72, 0.42), (0.70, 0.55), (0.73, 0.66), (0.66, 0.76), (0.55, 0.83), (0.44, 0.80), (0.36, 0.72), (0.48, 0.34),
         (0.58, 0.44), (0.40, 0.50), (0.52, 0.66), (0.61, 0.68), (0.14, 0.45), (0.86, 0.62), (0.47, 0.27), (0.54, 0.13), (0.31, 0.62)]
for i, (u, v) in enumerate(spots):
    y_, z = on_map_wall(u + rng.uniform(-.015, .015), v + rng.uniform(-.015, .015))
    colour = PINS[0 if v < 0.24 else int(rng.integers(0, 5))]
    rod((X1 - 0.034, y_, z), (X1 - 0.062, y_, z), 0.004, STEEL, CHROME, 4, caps=False)
    rod((X1 - 0.058, y_, z), (X1 - 0.078, y_, z), 0.017, PAINT, colour, 7)
for a_, b_ in zip(spots[0:5:2], spots[2:7:2]):          # a red thread round the next shot
    ya, za = on_map_wall(*a_)
    yb, zb = on_map_wall(*b_)
    rod((X1 - 0.05, ya, za), (X1 - 0.05, yb, zb), 0.003, PAINT, (196, 40, 34), 4, caps=False)
box(1.80, -0.55, 0.06, X1, 1.75, 0.80, WOOD, (168, 124, 86), skip='X', solid=True, faces={'Z': dict(texture=DUST, fit=True)})
box(1.84, -0.52, 0.0, X1, 1.72, 0.06, STEEL, DARK, skip='zX')
for k in range(4):
    z = 0.11 + 0.165 * k
    for y0_, y1_ in ((-0.50, 0.57), (0.63, 1.70)):
        box(1.792, y0_, z, 1.80, y1_, z + 0.145, WOOD, (188, 142, 100), skip='X')
        box(1.78, (y0_ + y1_) / 2 - 0.07, z + 0.06, 1.792, (y0_ + y1_) / 2 + 0.07, z + 0.085, STEEL, BRASS, skip='X')
for x_, y_, r_ in ((1.95, -0.1, 0.035), (2.04, 0.0, 0.04), (2.14, -0.05, 0.035)):
    rod((x_, y_ - 0.3, 0.80 + r_), (x_ + 0.02, y_ + 0.45, 0.80 + r_), r_, PAINT, (226, 220, 196), 8)
for k, colour in enumerate(PINS[:4]):                       # the tin tray with spare pins
    rod((2.0 + 0.05 * (k % 2), 1.35 + 0.05 * (k // 2), 0.805), (2.0 + 0.05 * (k % 2), 1.35 + 0.05 * (k // 2), 0.825), 0.017, PAINT, colour, 6)
box(1.94, 1.29, 0.80, 2.12, 1.47, 0.81, STEEL, DARK)

# the foreman's desk against the west wall, with the only thing that somebody dusts
table(X0 + 0.01, 0.78, -1.62, 2.42)
box(-2.25, 0.82, 0.42, -1.72, 1.22, 0.70, WOOD, (150, 112, 80))
box(-1.72, 0.93, 0.54, -1.705, 1.11, 0.57, STEEL, BRASS)
chair(-1.02, 1.60, (-1, 0))
# the photograph: a clean square, a polished frame, and it looks at the chair
box(-2.17, 1.95, 0.741, -1.93, 2.33, 0.743, WOOD, (210, 150, 96), skip='z')
box(-2.09, 1.99, 0.743, -2.065, 2.29, 0.995, STEEL, (255, 214, 120))
flat_('qb_photo', [(-2.062, 2.01, 0.763), (-2.062, 2.27, 0.763), (-2.062, 2.27, 0.975), (-2.062, 2.01, 0.975)], (1, 0, 0),
      uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.25)
for k in range(4):
    box(-1.97 - 0.006 * k, 1.42 + 0.008 * k, 0.741 + 0.004 * k, -1.66 - 0.006 * k, 1.66 + 0.008 * k, 0.744 + 0.004 * k, PAINT, (224, 218, 196))
rod((-1.74, 1.46, 0.762), (-1.70, 1.62, 0.762), 0.006, PAINT, BLUE, 5)
mug(-1.74, 1.86, 0.74, (60, 100, 150))
disc(-2.10, 1.45, 0.74, 0.765, 0.065, (90, 92, 96), STEEL)        # the ashtray

# the siren times, the calendar, the clock that hangs crooked, and the note under it
box(X0, 2.88, 1.08, X0 + 0.012, 3.56, 1.96, WOOD, (150, 112, 80), skip='x')
sheet('qb_siren', ('+x', X0 + 0.012), 3.22, F + 1.52, 0.60, 0.80, out=0.003)
sheet('qb_calendar', west, 0.30, F + 1.55, 0.42, 0.63, tilt=-2.0)
CLOCK = (1.55, 1.92)


def ring(x_, radius, n=16):
    return [(x_, CLOCK[0] + radius * math.cos(k), CLOCK[1] + radius * math.sin(k)) for k in np.arange(n) * 2 * math.pi / n]


rod((X0, CLOCK[0], CLOCK[1]), (X0 + 0.05, CLOCK[0], CLOCK[1]), 0.205, STEEL, DARK, 16)
tilt = math.radians(14)
face_uv = []
for _, y_, z in ring(0, 0.185):
    dy, dz = y_ - CLOCK[0], z - CLOCK[1]
    u, v = dy * math.cos(tilt) + dz * math.sin(tilt), -dy * math.sin(tilt) + dz * math.cos(tilt)
    face_uv.append((0.5 + u / 0.37, 0.5 - v / 0.37))        # seen from +x, +y is to the right
flat_('qb_clock', ring(X0 + 0.052, 0.185), (1, 0, 0), uv=face_uv)
sheet('qb_clocknote', west, 1.66, F + 1.55, 0.30, 0.15, tilt=5)

# the chalk board with the tally, the siren button under it
box(-2.12, P1 - 0.025, 1.05, -0.22, P1, 2.05, WOOD, (170, 125, 90), skip='Y')
sheet('qb_tally', ('-y', P1 - 0.025), -1.17, F + 1.55, 1.80, 0.90, out=0.004)
box(-1.90, P1 - 0.07, 1.00, -0.45, P1 - 0.025, 1.04, WOOD, (150, 112, 80))
for x_ in (-1.55, -1.38, -1.30):
    rod((x_, P1 - 0.055, 1.045), (x_ + 0.09, P1 - 0.055, 1.045), 0.008, PAINT, (240, 240, 232), 5)

# the old plunger, on its crate, and the reels of wire
for x_, y_, w, h_ in ((1.72, 3.55, 0.50, 0.42),):
    box(x_, y_, 0.0, x_ + w, y_ + w, h_, WOOD, (196, 156, 104), solid=True, faces={'Z': dict(texture=DUST, fit=True)})
    for k in (0.04, h_ - 0.08):
        box(x_ - 0.006, y_ - 0.006, k, x_ + w, y_ + w + 0.006, k + 0.035, WOOD, (150, 112, 80), skip='zZX')
box(1.85, 3.68, 0.42, 2.09, 3.92, 0.68, PAINT, (130, 60, 36), solid=True)
q.solid((1.84, 3.66, F + 0.68), (2.10, 3.94, F + 0.90))
rod((1.97, 3.80, 0.68), (1.97, 3.80, 0.86), 0.014, STEEL, CHROME, 8)
rod((1.97, 3.68, 0.86), (1.97, 3.92, 0.86), 0.022, WOOD, (110, 80, 54), 8)
for y_ in (3.73, 3.87):
    disc(1.91, y_, 0.68, 0.71, 0.014, BRASS, STEEL, 6)
for y_, colour in ((4.20, (190, 50, 36)), (4.36, (230, 190, 30))):
    rod((2.02, y_ - 0.06, 0.13), (2.02, y_ + 0.06, 0.13), 0.13, WOOD, (170, 130, 90), 12)
    rod((2.02, y_ - 0.045, 0.13), (2.02, y_ + 0.045, 0.13), 0.105, PAINT, colour, 12)
q.solid((1.86, 4.08, F), (2.17, 4.44, F + 0.26))

# two steel cabinets in the corner, with rolled plans and a hat on top
for y_ in (-2.36, -1.82):
    box(X0, y_, 0.0, -1.72, y_ + 0.50, 1.32, PAINT, (128, 134, 122), skip='zx', solid=True, faces={'Z': dict(texture=DUST, fit=True)})
    for k in range(4):
        box(-1.72, y_ + 0.03, 0.04 + 0.32 * k, -1.712, y_ + 0.47, 0.33 + 0.32 * k, PAINT, (146, 152, 138), skip='x')
        box(-1.712, y_ + 0.18, 0.22 + 0.32 * k, -1.69, y_ + 0.32, 0.245 + 0.32 * k, STEEL, CHROME, skip='x')
for dx, dz in ((0.12, 0.035), (0.22, 0.04), (0.17, 0.10)):
    rod((X0 + dx, -2.30, 1.32 + dz), (X0 + dx + 0.03, -1.45, 1.32 + dz), 0.037, PAINT, (90, 120, 170), 8)

# ---- the mess room: the card table with three chairs
TX, TY = -0.60, -5.15
table(TX - 0.40, TY - 0.40, TX + 0.40, TY + 0.40, texture=PAINT, colour=(96, 122, 84))
chair(TX - 0.82, TY, (1, 0))
chair(TX + 0.72, TY + 0.08, (-1, 0))
chair(TX, TY - 0.74, (0, 1))


def card(texture, x_, y_, angle, z=0.742):
    c, s_ = math.cos(angle), math.sin(angle)
    pts = [(x_ + dx * c - dy * s_, y_ + dx * s_ + dy * c, z) for dx, dy in ((-0.032, -0.046), (0.032, -0.046), (0.032, 0.046), (-0.032, 0.046))]
    flat_(texture, pts, (0, 0, 1), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])


for n in range(4):                      # a game of patience in front of the chair by the west wall
    card('qb_card%d' % n, TX - 0.20, TY - 0.14 + 0.085 * n, -math.pi / 2 + 0.05 * (n - 1.5))
for n in range(3):
    card('qb_back', TX - 0.31, TY - 0.10 + 0.09 * n, -math.pi / 2 - 0.08 * n)
for k in range(5):
    card('qb_back', TX + 0.02, TY + 0.02, 0.5 + 0.12 * k, 0.743 + 0.003 * k)
for x_, y_, n_ in ((TX + 0.12, TY + 0.12, 4), (TX + 0.17, TY + 0.06, 2), (TX + 0.06, TY - 0.14, 6)):
    disc(x_, y_, 0.74, 0.74 + 0.004 * n_, 0.014, BRASS, STEEL, 8)
lunch_box(TX + 0.05, TY + 0.29, 0.74, (164, 48, 40))
lunch_box(TX + 0.19, TY - 0.29, 0.74, (66, 110, 80))
mug(TX - 0.27, TY + 0.29, 0.74, (222, 216, 200))
mug(TX + 0.28, TY + 0.02, 0.74, (170, 90, 40))
disc(TX - 0.16, TY - 0.30, 0.74, 0.99, 0.045, (60, 80, 120), sides=10)        # the flask
disc(TX - 0.16, TY - 0.30, 0.99, 1.05, 0.03, CHROME, STEEL, 10)

# ---- the stove under the chimney of the roof, the kettle and the wood box
SX, SY = 1.42, -6.72
box(SX - 0.36, SY - 0.36, 0.0, SX + 0.36, SY + 0.36, 0.015, STEEL, DARK)
for dx in (-0.15, 0.11):
    for dy in (-0.15, 0.11):
        box(SX + dx, SY + dy, 0.015, SX + dx + 0.04, SY + dy + 0.04, 0.14, PAINT, BLACK, skip='zZ')
disc(SX, SY, 0.14, 0.72, 0.23, (52, 48, 46), RUST, 14)
disc(SX, SY, 0.72, 0.76, 0.26, BLACK, sides=14)
box(SX - 0.25, SY - 0.09, 0.30, SX - 0.22, SY + 0.09, 0.55, PAINT, BLACK)
box(SX - 0.262, SY - 0.06, 0.36, SX - 0.25, SY + 0.06, 0.40, PAINT, (240, 130, 30))
rod((SX, SY, 0.76), (SX, SY, 2.29), 0.065, STEEL, (80, 76, 74), 10, caps=False)
KX_, KY_ = SX - 0.125, SY - 0.125                                          # the kettle, beside the stovepipe
disc(KX_, KY_, 0.76, 0.90, 0.095, (150, 156, 160), STEEL, 12, end=0.075)
disc(KX_, KY_, 0.90, 0.93, 0.04, BLACK, sides=8)
rod((KX_ - 0.075, KY_ - 0.02, 0.81), (KX_ - 0.17, KY_ - 0.04, 0.91), 0.016, STEEL, (150, 156, 160), 7, end=0.009)
q.solid((SX - 0.28, SY - 0.28, F), (SX + 0.28, SY + 0.28, F + 0.95))
box(1.86, -7.65, 0.0, X1, -7.15, 0.36, WOOD, (170, 130, 90), skip='X', solid=True)
for k, (y_, z) in enumerate(((-7.55, 0.42), (-7.40, 0.43), (-7.26, 0.41), (-7.48, 0.52))):
    rod((1.88, y_, z), (2.28, y_ + 0.03, z), 0.06, WOOD, (150, 108, 72), 7)
# a board with mugs and tins by the door
box(X1 - 0.30, -4.55, 0.82, X1, -3.20, 0.86, WOOD, (180, 140, 100))
for y_ in (-4.45, -3.33):
    box(X1 - 0.25, y_, 0.0, X1 - 0.20, y_ + 0.04, 0.82, WOOD, (140, 105, 76), skip='zZ')
q.solid((X1 - 0.30, -4.55, F), (X1, -3.20, F + 0.86))
for k, colour in enumerate(((60, 100, 150), (222, 216, 200), (164, 48, 40), (230, 190, 30))):
    mug(X1 - 0.17, -4.35 + 0.16 * k, 0.86, colour)
disc(X1 - 0.16, -3.62, 0.86, 1.06, 0.075, (150, 40, 34))
disc(X1 - 0.16, -3.42, 0.86, 1.01, 0.065, (214, 200, 160))

# ---- the drawings of the children, and the lunch boxes under them
for n, (x_, z, t_) in enumerate(((-1.95, 1.56, 3.0), (-1.50, 1.38, -4.0), (-1.02, 1.62, 1.5), (-0.52, 1.42, -2.0))):
    sheet('qb_draw%d' % (n + 1), mess_north, x_, F + z, 0.40, 0.30, tilt=t_)
    box(x_ - 0.03, P2 - 0.017, z + 0.13, x_ + 0.03, P2 - 0.013, z + 0.175, PAINT, (228, 222, 170), skip='Y')
box(-2.20, P2 - 0.36, 0.42, -0.25, P2 - 0.03, 0.47, WOOD, (186, 146, 104))
for x_ in (-2.12, -0.38):
    box(x_, P2 - 0.33, 0.0, x_ + 0.05, P2 - 0.06, 0.42, STEEL, DARK, skip='zZ')
q.solid((-2.20, P2 - 0.36, F), (-0.25, P2 - 0.03, F + 0.47))
lunch_box(-1.85, P2 - 0.19, 0.47, (70, 100, 140))
lunch_box(-1.40, P2 - 0.20, 0.47, (214, 160, 40))
lunch_box(-0.62, P2 - 0.19, 0.47, (90, 92, 96))
hard_hat(-1.00, P2 - 0.20, 0.47, HARD, (0.4, -0.9))

# ---- what came out of the rock: two shelves on the west wall
for z in (0.95, 1.55):
    box(X0, -8.30, z - 0.04, X0 + 0.34, -6.10, z, WOOD, (168, 126, 88), skip='x', faces={'Z': dict(texture=DUST, fit=True)})
    for y_ in (-8.15, -7.2, -6.28):
        box(X0, y_, z - 0.18, X0 + 0.04, y_ + 0.04, z - 0.04, STEEL, DARK, skip='xZ')
        box(X0 + 0.04, y_, z - 0.07, X0 + 0.26, y_ + 0.04, z - 0.04, STEEL, DARK, skip='xZ')
boot(X0 + 0.16, -6.55, 0.95, (82, 62, 44), math.radians(-70))
# the bone: a shaft with two knobs at each end
rod((X0 + 0.17, -7.62, 1.0), (X0 + 0.19, -7.10, 1.0), 0.032, PAINT, (226, 214, 180), 8)
for y_ in (-7.63, -7.09):
    for dx in (-0.035, 0.035):
        disc(X0 + 0.18 + dx, y_, 0.95, 1.02, 0.043, (222, 208, 172), sides=8, end=0.03)
rod((X0 + 0.16, -6.55, 1.55 + 0.01), (X0 + 0.16, -6.55, 1.77), 0.052, PAINT, (58, 92, 58), 10)
rod((X0 + 0.16, -6.55, 1.77), (X0 + 0.16, -6.55, 1.84), 0.052, PAINT, (58, 92, 58), 10, end=0.018)
rod((X0 + 0.16, -6.55, 1.84), (X0 + 0.16, -6.55, 1.91), 0.018, PAINT, (58, 92, 58), 8)
disc(X0 + 0.16, -6.55, 1.91, 1.93, 0.022, (120, 80, 50), RUST, 8)
# the tin hat of an earlier crew: a round crown and a wide brim
disc(X0 + 0.19, -7.55, 1.55, 1.562, 0.17, (126, 128, 108), RUST, 14)
disc(X0 + 0.19, -7.55, 1.562, 1.615, 0.105, (138, 140, 118), RUST, 14, end=0.095)
disc(X0 + 0.19, -7.55, 1.615, 1.65, 0.095, (138, 140, 118), RUST, 14, end=0.06)
disc(X0 + 0.19, -7.55, 1.65, 1.665, 0.06, (138, 140, 118), RUST, 14, end=0.012)
# rocks that somebody found pretty
for y_, z, r_, colour in ((-7.95, 0.95, 0.10, (170, 140, 122)), (-8.12, 1.55, 0.075, (186, 172, 214)), (-6.95, 1.55, 0.065, (224, 190, 96))):
    lump(X0 + 0.18, y_, z, r_, colour)
for name, y_, z in (('qb_boot', -6.45, 0.95), ('qb_bone', -7.36, 0.95), ('qb_bottle', -6.55, 1.55), ('qb_hat', -7.55, 1.55)):
    sheet(name, ('+x', X0 + 0.34), y_, F + z - 0.085, 0.36, 0.135, out=0.004)


# the bicycle, on two pegs on the end wall
q.solid((-1.98, Y0, F + 0.86), (-0.14, Y0 + 0.2, F + 1.84))
q.solid((X0, -8.30, F + 0.91), (X0 + 0.34, -6.10, F + 1.90))
def wheel(cx, z, radius, y_):
    pts = [(cx + radius * math.cos(k), y_, z + radius * math.sin(k)) for k in np.arange(17) * math.pi / 8]
    for a_, b_ in zip(pts, pts[1:]):
        over = np.subtract(b_, a_) * 0.07
        rod(tuple(np.subtract(a_, over)), tuple(np.add(b_, over)), 0.022, RUST, (150, 120, 104), 6, caps=False)
    for k in range(0, 16, 2):
        rod((cx, y_, z), pts[k], 0.004, STEEL, (150, 140, 130), 3, caps=False)
    rod((cx, y_ - 0.04, z), (cx, y_ + 0.04, z), 0.03, RUST, (170, 130, 100), 7)


BY = Y0 + 0.11
rear, front, crank, saddle, head = (-1.62, 1.22), (-0.50, 1.22), (-1.16, 1.18), (-1.32, 1.66), (-0.70, 1.62)
wheel(*rear, 0.33, BY)
wheel(*front, 0.33, BY)
for a_, b_ in ((rear, crank), (crank, saddle), (saddle, head), (crank, head), (rear, saddle), (head, front)):
    rod((a_[0], BY, a_[1]), (b_[0], BY, b_[1]), 0.02, RUST, (178, 96, 70), 7)
rod((saddle[0], BY, saddle[1]), (saddle[0] - 0.02, BY, 1.76), 0.012, STEEL, DARK, 6)
box(-1.46, BY - 0.04, 1.76, -1.24, BY + 0.04, 1.80, PAINT, (70, 48, 36))
rod((head[0], BY, head[1]), (head[0] - 0.02, BY, 1.80), 0.014, STEEL, DARK, 6)
rod((head[0] - 0.02, BY - 0.02, 1.80), (head[0] + 0.10, BY + 0.20, 1.80), 0.012, STEEL, (150, 140, 130), 6)
rod((head[0] + 0.07, BY + 0.14, 1.80), (head[0] + 0.10, BY + 0.20, 1.80), 0.018, PAINT, BLACK, 7)
rod((crank[0], BY - 0.03, crank[1]), (crank[0], BY + 0.06, crank[1]), 0.05, RUST, (150, 100, 80), 10)
rod((crank[0], BY + 0.06, crank[1]), (crank[0] + 0.10, BY + 0.06, crank[1] - 0.13), 0.012, STEEL, DARK, 5)
box(crank[0] + 0.05, BY + 0.04, crank[1] - 0.16, crank[0] + 0.15, BY + 0.12, crank[1] - 0.13, STEEL, DARK)
for x_ in (-1.32, -0.74):
    rod((x_, Y0, 1.60), (x_, BY + 0.03, 1.60), 0.016, WOOD, (150, 112, 80), 6)
sheet('qb_bike', south_end, -1.06, F + 0.68, 0.48, 0.18)

# the crate with the hard hat full of money, at the end of the room
box(0.20, -7.62, 0.0, 0.70, -7.14, 0.45, WOOD, (196, 156, 104), solid=True)
for k in (0.04, 0.36):
    box(0.194, -7.626, k, 0.706, -7.134, k + 0.04, WOOD, (140, 105, 76), skip='zZ')
# the hat lies on its back: a shallow bowl of yellow plastic with a wide brim, and notes that stick out of it
rod((0.45, -7.38, 0.45), (0.45, -7.38, 0.485), 0.065, PAINT, HARD, 12, caps=False, end=0.11, inside=True)
disc(0.45, -7.38, 0.45, 0.456, 0.065, HARD)
rod((0.45, -7.38, 0.485), (0.45, -7.38, 0.53), 0.11, PAINT, HARD, 12, caps=False, end=0.125, inside=True)
for k in range(12):
    a_, b_ = k * math.pi / 6, (k + 1) * math.pi / 6
    ring = [(0.45 + r_ * math.cos(t), -7.38 + r_ * math.sin(t), 0.53) for r_, t in ((0.125, a_), (0.175, a_), (0.175, b_), (0.125, b_))]
    for up in (1, -1):
        flat_(PAINT, ring, (0, 0, up), HARD, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
for k, (dx, dy, yaw) in enumerate(((-0.02, 0.02, 0.3), (0.02, -0.03, 1.4), (0.0, 0.03, 2.5), (0.03, 0.01, -0.5), (-0.03, -0.01, 0.9))):
    c_, s_ = math.cos(yaw), math.sin(yaw)
    note = [(0.45 + dx + c_ * far - s_ * side, -7.38 + dy + s_ * far + c_ * side, 0.522 + 0.007 * k + far * 0.08)
            for far, side in ((-0.085, -0.04), (0.085, -0.04), (0.085, 0.04), (-0.085, 0.04))]
    flat_('qb_note', note, (0, 0, 1), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
q.make()

# ---------------------------------------------------------------------------------------------------------------- windows
for a_, b_ in WINDOWS:
    sets.window(p, (X1, (a_ + b_) / 2, F), 180, width=b_ - a_, sill=SILL - F, height=HEAD - SILL, wall=OUT_EAST - X1, panes=2,
                frame=(150, 146, 130), drapes=None, opening=False)

# ---------------------------------------------------------------------------------------------------------------- outside
o = sets.Set(p, 'outside', (0, 0, 0), -90, 5)
out = sets.Mesh(o)
# The frame of the door, over what is left of the painted door.
for y0_, y1_, z0_, z1_ in ((5.885, DOOR[0], F, F + 2.14), (DOOR[1], 6.895, F, F + 2.14), (DOOR[0], DOOR[1], F + 2.07, F + 2.14)):
    out.box((OUT - 0.025, y0_, z0_), (OUT + 0.02, y1_, z1_), STEEL, (120, 124, 126), skip='X')
# A board beside the door, on two battens.
out.box((OUT - 0.035, 7.55, 1.62), (OUT, 8.75, 2.28), WOOD, (120, 90, 64), skip='X')
out.face([(OUT - 0.039, 8.71, 1.66), (OUT - 0.039, 7.59, 1.66), (OUT - 0.039, 7.59, 2.24), (OUT - 0.039, 8.71, 2.24)], (-1, 0, 0), 'qb_office',
         uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
p.wall_sign([out.part()], (0, 0, 0), name='ar_quarryhut_sign')
p.sets.remove(o.note)

p.door('steel', (-2.37, DOOR[0] - 0.03, F), 90, (-95, 95))
p.door('worn', (MESS_DOOR[0] - 0.03, P2 + 0.05, F), 0, (-95, 95))

# ---------------------------------------------------------------------------------------------------------------- the hut
holes = [((OUT - 0.15, 5.89, 0.775), (X0 + 0.1, 6.89, 2.86))] + [((X1 - 0.1, a_, SILL), (OUT_EAST + 0.15, b_, HEAD)) for a_, b_ in WINDOWS]
parts = []
for part in building.parts:
    # The painted door goes, and all painted windows: those of the west wall face into the hut and nobody can see them from outside.
    part = part.keep([i for i in range(len(part.t)) if part.texture(i) not in ('comptdoor2', 'des_hooswin2')])
    for low, high in holes:
        part = cut.part(part, low, high)
    parts.append(part)
solid = building.collision
for low, high in [((X0, Y0, 0.02), (X1, Y1, 3.3)), ((OUT - 0.1, DOOR[0], F - 0.02), (X0 + 0.05, DOOR[1], F + 2.07))] \
        + [((X1 - 0.05, a_, SILL), (OUT_EAST + 0.1, b_, HEAD)) for a_, b_ in WINDOWS]:
    solid = cut.collision(solid, low, high)
p.change_building(parts, solid)

# ---------------------------------------------------------------------------------------------------------------- the zone
ANGLE = math.degrees(math.atan2(building.rows[0, 1], building.rows[0, 0]))
centre = p.world(((X0 + X1) / 2, (Y0 + Y1) / 2, 0))[0]
half_x, half_y = (X1 - X0) / 2 + 0.1, (Y1 - Y0) / 2 + 0.1
p.ini = '''[Indoor.QuarryBlasters]
; a hut that never had an enex; the box is turned with the hut
Box=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
Rotation=%.1f
NameText=Hunter Quarry Site Office
Sky=4
Windows=1
''' % (centre[0] - half_x, centre[1] - half_y, building.position[2] + F - 0.4, centre[0] + half_x, centre[1] + half_y,
       building.position[2] + R + 0.1, ANGLE)

music.add(p, 'radio', (-1.95, 2.0, F + 0.9), 'K-DST', hours=(6, 17), volume=0.3, reach=11)
sets.telephone(p, (-1.95, 0.96, F + 0.74), 0, colour=(60, 60, 62))
# the radio itself, on the desk beside the photograph
r = sets.Set(p, 'radio', (0, 0, 0), -90, 9)
r.mesh.box((-2.27, 2.36 - 0.44, F + 0.741), (-2.15, 1.92 + 0.02, F + 0.743), PAINT, (80, 60, 46))
p.sets.remove(r.note)

# ---------------------------------------------------------------------------------------------------------------- money
MONEY = (0.45, -7.38, F + 1.0)
p.script('AR QuarryBlasters', people.pickups(b'ARQRY', tuple(p.world((0, -4, F + 1.0))[0]), [], [(300, tuple(p.world(MONEY)[0]))]))

# ---------------------------------------------------------------------------------------------------------------- the people
h = life.Home(p)
for name, x_, y_, z in (('street', -3.25, 3.2, 0.02), ('porch', -3.25, 5.5, 0.76), ('door_o', -3.25, 6.39, 0.76), ('door_i', -1.3, 6.39, F),
                        ('arch_n', 0.8, 5.3, F), ('arch_s', 0.8, 3.9, F), ('mid', 0.8, 1.9, F), ('at_desk', -0.35, 0.45, F), ('desk_side', -0.9, 0.5, F), ('by_map', 1.0, 0.6, F),
                        ('low', 0.75, -1.3, F), ('mess_i', 0.75, -3.45, F), ('by_north', 0.1, -4.15, F), ('back', -1.75, -3.6, F),
                        ('west', -1.5, -4.2, F), ('kettle', 0.75, -6.3, F)):
    h.point(name, x_, y_, z)
h.link('street', 'porch', 'door_o', 'door_i', 'arch_n', 'arch_s', 'mid', 'by_map', 'low', 'mess_i', 'kettle')
h.link('mess_i', 'by_north')
h.link('mid', 'at_desk', 'desk_side')
h.link('mess_i', 'back', 'west')
for name, point, at, look, action in (
        ('desk', 'desk_side', (-1.02, 1.60), (-1, 0), 'at_table'),
        ('map', 'by_map', (1.25, 0.6), (1, 0), 'look'),
        ('door', 'door_o', (-3.4, 6.9), (-1, -0.3), 'stand'),
        ('coffee', 'by_north', (TX + 0.72, TY + 0.08), (-1, 0), 'at_table'),
        ('cards', 'west', (TX - 0.82, TY), (1, 0), 'eat'),
        ('kettle', 'kettle', (0.85, -6.55), (1, -0.2), 'stand')):
    h.spot(name, point, at, look, action, F if name != 'door' else 0.76, up=0.08 if action in ('at_table', 'eat') else 0.0)
h.away(-6.0, -20.0, 1.1)
h.away(-11.0, 1.0, -0.33)
h.away_during('CASINO2', 'QUARRY')
h.person(153, 'man', {6: 'kettle', 7: 'desk', 9: 'map', 10: 'door', 11: 'desk', 12: 'coffee', 13: 'map', 14: 'desk', 16: 'door', 17: 'out'})   # the foreman
h.person(27, 'man', {10: 'cards', 11: 'out', 12: 'cards', 13: 'kettle', 14: 'out', 15: 'cards', 16: 'out'})                        # a driver on his break

# ---------------------------------------------------------------------------------------------------------------- what must work
p.street = p.world((-3.25, 3.0, 0.5))[0]
p.opening((OUT, DOOR[0], F - 0.005), (X0, DOOR[1], F + 2.07), 0)
for a_, b_ in WINDOWS:
    p.opening((X1, a_, SILL), (OUT_EAST, b_, HEAD), 0)
spot = lambda x_, y_: p.world((x_, y_, F + 0.1))[0]
p.goals = {'inside the door': spot(-1.3, 6.4), 'at the hats': spot(0.0, 7.8), 'at the cupboard': spot(1.3, 6.6), 'at the lockers': spot(-1.3, 5.6),
           'at the survey': spot(1.3, 0.6), "at the foreman's chair": spot(-0.6, 1.6), 'at the siren times': spot(-1.4, 3.3),
           'at the plunger': spot(1.2, 3.8), 'at the cabinets': spot(-1.2, -1.8), 'at the card table': spot(0.45, -4.6),
           'at the shelves': spot(-1.5, -7.1), 'at the bicycle': spot(-0.9, -8.2), 'at the money': spot(0.45, -6.75), 'at the stove': spot(0.8, -6.6),
           'at the drawings': spot(-1.2, -3.2)}
eye = lambda x_, y_: p.world((x_, y_, F + 1.65))[0]
EYES = [eye(*v) for v in ((-1.3, 6.4), (0.2, 7.4), (0.8, 5.4), (0.8, 3.6), (-0.6, 2.8), (0.8, 0.0), (-1.0, -1.6), (0.75, -3.4), (-1.6, -6.0),
                          (0.6, -7.8), (1.4, -5.6), (1.6, 2.6))]

VIEWS = {  # name: (eye, target)
    'street': ((-11.0, -1.0, 2.6), (-2.5, 4.5, 1.6)),
    'porch': ((-6.0, 2.4, 2.4), (-2.3, 7.0, 1.6)),
    'windows': ((9.5, -9.0, 2.8), (2.5, -2.0, 1.9)),
    'entry': ((-1.9, 5.6, F + 1.65), (1.6, 7.7, F + 1.0)),
    'hats': ((0.3, 5.3, F + 1.65), (-0.3, 8.8, F + 1.2)),
    'lockers': ((1.0, 7.6, F + 1.65), (-1.6, 4.6, F + 0.9)),
    'office': ((0.8, 4.0, F + 1.75), (-0.6, -0.8, F + 0.9)),
    'survey': ((-1.1, -0.3, F + 1.65), (2.3, 1.2, F + 1.3)),
    'desk': ((0.0, 2.7, F + 1.6), (-2.2, 1.4, F + 1.0)),
    'photo': ((-1.35, 1.9, F + 1.3), (-2.1, 2.14, F + 0.85)),
    'north': ((0.9, 1.2, F + 1.7), (-0.6, 4.5, F + 1.1)),
    'mess': ((1.2, -3.0, F + 1.75), (-0.8, -6.6, F + 0.7)),
    'shelves': ((0.0, -6.2, F + 1.6), (-2.3, -7.4, F + 1.1)),
    'bicycle': ((-0.2, -6.6, F + 1.6), (-1.2, -8.8, F + 1.1)),
    'stove': ((-0.9, -7.6, F + 1.65), (1.8, -5.8, F + 0.9)),
    'drawings': ((-0.9, -4.3, F + 1.6), (-1.2, -2.5, F + 1.0)),
}
SEATS = {'desk': (-1.5, 1.6), 'cards': (TX, TY), 'door': (MESS_DOOR[0] + 0.4, P2), 'entry': (-1.6, 6.4)}


def shot(name, size=(1600, 1000), swings=None):
    e, t = VIEWS[name]
    return scene.picture(p.things(), p.world(e)[0], p.world(t)[0], size, 65 if name in ('street', 'porch', 'windows') else 75, swings=swings)


def above(x_, y_, high=2.0, size=(800, 800), fov=45, up=3.6, swings=None):
    return scene.picture(p.things(), p.world((x_, y_, F + up))[0], p.world((x_ + 0.01, y_, F))[0], size, fov, swings=swings,
                         cut=p.building.position[2] + F + high, up=tuple(p.world((1, 0, 0))[0] - p.world((0, 0, 0))[0]))


if __name__ == '__main__':
    folder = p.save()
    if 'pictures' not in sys.argv[1:]:
        problems = sets.clashes(p) + p.check(EYES) + h.check()
        print('\n'.join(problems) or 'every check passed')
        folder = p.save()
    print(folder)
    sheet_ = Image.new('RGB', (1600, 1000))
    for i, name in enumerate(('street', 'office', 'entry', 'mess')):
        sheet_.paste(shot(name, (800, 500)), ((i % 2) * 800, (i // 2) * 500))
    sheet_.save(os.path.join(folder, 'progress.png'))
    if 'views' in sys.argv[1:]:
        os.makedirs(os.path.join(folder, 'views'), exist_ok=True)
        for name in VIEWS:
            shot(name).save(os.path.join(folder, 'views', name + '.png'))
        # the whole hut from above, lying along the picture, with the swings of the doors
        scene.picture(p.things(), p.world((0, 0, F + 19))[0], p.world((0.01, 0, F))[0], (1600, 700), 56, swings=p,
                      cut=p.building.position[2] + F + 2.0, up=tuple(p.world((1, 0, 0))[0] - p.world((0, 0, 0))[0])).save(os.path.join(folder, 'views', 'plan.png'))
        seats = Image.new('RGB', (1600, 1600))
        for i, at in enumerate(SEATS.values()):
            seats.paste(above(*at, swings=p), ((i % 2) * 800, (i // 2) * 800))
        seats.save(os.path.join(folder, 'views', 'seats.png'))
