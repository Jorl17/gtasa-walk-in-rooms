"""A public swimming pool of 1954 that the city closed in 1979, in the west of Las Venturas. The young people of the quarter use the
drained pool as their skate hall.

The building is a plain warehouse block of 35 x 57 m with one floor of 6.5 m. Only its north end is ours: its painted double door
becomes two doors that open. Inside, in the frame of the building:

    the lobby      y 12 to 16.85, on the ground: the ticket booth behind its window, the board of records, and the stair
    the pool hall  y -4.2 to 12, on a deck 1.6 m above the ground, so that the pool has a real depth without a hole in the land
    the pool       9 x 11.4 m with round corners, 0.9 m deep at the stair end and 1.6 m at the diving board

The small story: one name on the board of records is the grandmother of one of the skaters. She comes at noon with sandwiches."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import cut
import dff
import life
import music
import scene
import sets
import stairs
from place import Place

p = Place('DrainedPoolLV', 'vgnhseing43', (1127, 2019), 100260)
B = p.building
assert np.allclose(B.rows, np.eye(3)), 'the building is turned now'
W = lambda x, y, z: p.world((x, y, z))[0]
# The street and its pavement have their origin far away, and the checks need them.
here = {(t.name, *t.position.round(1)) for t in p.context}
p.context += [t for t in scene.ground([W(x, y, 0) for x in (-4, 17.8, 40) for y in (22, 28, 34)]) if (t.name, *t.position.round(1)) not in here]

# ------------------------------------------------------------------------------------------------------------- the measures
F = -3.5                                     # our lowest floor. The yard outside is at -3.58
D = F + 1.6                                  # the deck around the pool
C = F + 6.0                                  # the ceiling of the hall. The roof of the building is at 2.97
HX0, HX1, HY0, HY1 = 8.8, 26.8, -4.2, 12.0   # the hall
VX0, VX1, VY1 = 14.8, 20.8, 16.85            # the lobby, from the hall to the north wall
VC = F + 4.0                                 # its ceiling
PX0, PX1, PY0, PY1 = 13.3, 22.3, -1.8, 9.6   # the pool
MID = (PX0 + PX1) / 2                        # 17.8, also the middle of the door of the building
ROUND, COVE = 1.3, 0.45                      # the radius of its corners and of the curve from floor to wall
COPING = 0.3
SHALLOW = F + 0.72
STEP = (D - SHALLOW) / 5                     # the steps out of the pool
BREAKS = (PY0, 2.0, 5.6, PY1)                # deep and flat, the slope, shallow and flat
STAIR_X, STAIR_FOOT_Y = (16.6, 19.0), HY1 + 2.4
RISE = (D - F) / 9                           # the steps to the deck
STEPS_X, STEPS_Y = (14.65, 16.15), (PY1 - 1.2, PY1)     # the steps out of the pool
DOOR_X, DOOR_TOP = (MID - 1.472, MID + 1.472), F + 2.39
PAINTED_DOOR = (15.76, 19.82, -0.26)         # the painted double door of the building, and its top
FACE_Y = 17.05                               # where the building has that painting


def floor_of_pool(y):
    return float(np.interp(y, BREAKS, (F, F, SHALLOW, SHALLOW)))


# ------------------------------------------------------------------------------------------------------------- textures
for name, archive, texture in (
        ('dp_plaster', 'genintint711_1', 'cj_white_wall2'), ('dp_concrete', 'int_kbsgarage3', 'bow_abattoir_conc2'),
        ('dp_ply', 'cj_kitchen', 'cj_wood1'), ('dp_dark', 'cj_kitchen', 'cj_wood5'), ('dp_steel', 'cj_office', 'chromepipe2_64hv'),
        ('dp_roof', 'genintwarehsint3', 'sjmlawarwall5'),
        ('dp_lamp', 'int_policea03a', 'striplight1')):
    p.texture(name, like=(archive, texture))


def tiles(name, count, base, grout, spread, seed):
    r = random.Random(seed)
    im = Image.new('RGB', (256, 256), grout)
    d = ImageDraw.Draw(im)
    size = 256 / count
    for i in range(count):
        for j in range(count):
            k = r.uniform(-spread, spread)
            colour = tuple(int(max(0, min(255, c + k))) for c in base)
            d.rectangle((i * size + 1.5, j * size + 1.5, (i + 1) * size - 1.5, (j + 1) * size - 1.5), fill=colour)
    return p.texture(name, im, plain=True)


tiles('dp_blue', 8, (232, 238, 240), (150, 158, 160), 12, 3)    # white, so that each face can tint it
tiles('dp_deck', 4, (212, 204, 188), (128, 120, 108), 14, 5)


def font(name, size):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def centred(d, at, text, f, fill, width):
    size = f.size
    while d.textlength(text, font=f) > width:
        size -= 2
        f = ImageFont.truetype(f.path, size)
    d.text(at, text, font=f, fill=fill, anchor='mm')


def aged(im, seed, stains=14):
    """Paper or enamel that has hung in a damp hall for years."""
    r = random.Random(seed)
    w, h = im.size
    shade = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(shade)
    for _ in range(stains):
        x, y, s = r.randrange(w), r.randrange(h), r.randrange(w // 20, w // 6)
        d.ellipse((x - s, y - s, x + s, y + s), fill=r.randrange(14, 40))
    shade = shade.filter(ImageFilter.GaussianBlur(w // 40))
    return Image.composite(Image.new('RGB', (w, h), (122, 96, 60)), im.convert('RGB'), shade)


# The prices of 1961, black letters on enamel.
im = Image.new('RGB', (512, 384), (228, 222, 204))
d = ImageDraw.Draw(im)
d.rectangle((8, 8, 503, 375), outline=(36, 58, 96), width=8)
centred(d, (256, 52), 'ADMISSION  1961', font('arialbd', 50), (36, 58, 96), 460)
for i, (what, price) in enumerate((('ADULTS', '35¢'), ('CHILDREN UNDER 12', '15¢'), ('TOWEL', '10¢'), ('LOCKER', '5¢'), ('BATHING CAP', '25¢'))):
    y = 126 + 48 * i
    d.text((40, y), what, font=font('arialbd', 32), fill=(30, 30, 32), anchor='lm')
    d.text((472, y), price, font=font('arialbd', 36), fill=(30, 30, 32), anchor='rm')
p.texture('dp_prices', aged(im, 11).resize((512, 512), Image.LANCZOS))

# The board of records, gold letters on dark wood, as a sign painter made it.
im = Image.new('RGB', (1024, 768), (44, 32, 24))
d = ImageDraw.Draw(im)
gold, pale = (222, 184, 98), (232, 222, 196)
d.rectangle((14, 14, 1009, 753), outline=gold, width=8)
centred(d, (512, 78), 'CLUB RECORDS', font('georgiab', 96), gold, 920)
rows = (('FREESTYLE', 'R. OKAFOR', '24.8', '1963'), ('BACKSTROKE', 'D. VEGA', '1:07.4', '1957'),
        ('BREASTSTROKE', 'M. ODELL', '1:16.0', '1971'), ('HIGH DIVE', 'S. KOWALCZYK', '141', '1959'))
for i, (event, name, time, year) in enumerate(rows):
    y = 150 + 149 * i
    d.line((40, y, 984, y), fill=(120, 96, 56), width=4)
    d.text((48, y + 36), event, font=font('georgiab', 52), fill=pale, anchor='lm')
    d.text((976, y + 36), year, font=font('georgiab', 52), fill=pale, anchor='rm')
    d.text((48, y + 104), name, font=font('georgiab', 86 if len(name) < 10 else 72), fill=gold, anchor='lm')
    d.text((976, y + 104), time, font=font('georgiab', 80), fill=gold, anchor='rm')
p.texture('dp_records', im.resize((1024, 1024), Image.LANCZOS))

# The note that one of the skaters taped under the board.
im = Image.new('RGB', (256, 160), (246, 240, 180))
d = ImageDraw.Draw(im)
for i, line in enumerate(('1957 BACKSTROKE =', 'MY GRAN!!', 'she brings the sandwiches.', 'be nice.  - Roxy')):
    centred(d, (128, 28 + 34 * i), line, font('comicbd', 30 if i < 2 else 22), (34, 46, 120), 230)
p.texture('dp_note', im.resize((256, 256), Image.LANCZOS))

# The order of the city, printed, on the wall beside the door.
im = Image.new('RGB', (256, 320), (236, 232, 218))
d = ImageDraw.Draw(im)
centred(d, (128, 30), 'CITY OF LAS VENTURAS', font('timesbd', 24), (20, 20, 20), 236)
centred(d, (128, 62), 'PARKS DEPARTMENT', font('times', 20), (20, 20, 20), 236)
d.line((20, 82, 236, 82), fill=(20, 20, 20), width=2)
centred(d, (128, 120), 'CLOSED', font('arialbd', 56), (150, 24, 20), 220)
for i, line in enumerate(('This pool is closed to the public', 'until further notice.', 'No water supply. No attendant.', '', 'June 4, 1979')):
    centred(d, (128, 172 + 26 * i), line, font('times', 19), (20, 20, 20), 226)
p.texture('dp_closed', aged(im, 7).resize((256, 256), Image.LANCZOS))

im = Image.new('RGB', (64, 64), (205, 205, 205))
p.texture('dp_iron', aged(im, 9), plain=True)

# The name over the clock and over the door, painted in 1954.
im = Image.new('RGB', (1024, 128), (36, 70, 102))
d = ImageDraw.Draw(im)
d.rectangle((8, 8, 1015, 119), outline=(232, 222, 190), width=5)
centred(d, (512, 66), 'WHITEWOOD MUNICIPAL PLUNGE  ·  1954', font('georgiab', 58), (240, 232, 204), 950)
p.texture('dp_name', aged(im, 5, 40))

# The clock stopped at ten to five.
im = Image.new('RGB', (256, 256), (236, 232, 214))
d = ImageDraw.Draw(im)
d.ellipse((4, 4, 251, 251), outline=(40, 40, 44), width=8)
for k in range(12):
    a = math.radians(30 * k)
    s, c = math.sin(a), -math.cos(a)
    d.text((128 + 92 * s, 128 + 92 * c), str(k or 12), font=font('arialbd', 26), fill=(30, 30, 34), anchor='mm')
for angle, long, wide in ((145, 58, 11), (300, 98, 7)):
    a = math.radians(angle)
    d.line((128, 128, 128 + long * math.sin(a), 128 - long * math.cos(a)), fill=(20, 20, 22), width=wide)
d.ellipse((119, 119, 137, 137), fill=(150, 30, 24))
p.texture('dp_clock', im)

# The warning on the diving board, with what somebody wrote under it.
im = Image.new('RGB', (512, 256), (232, 196, 48))
d = ImageDraw.Draw(im)
d.rectangle((6, 6, 505, 249), outline=(30, 28, 24), width=8)
centred(d, (256, 58), 'WARNING', font('arialbd', 62), (30, 28, 24), 440)
centred(d, (256, 126), 'CHECK DEPTH BEFORE DIVING', font('arialbd', 36), (30, 28, 24), 460)
centred(d, (262, 196), "we checked. it's ZERO.", font('comicbd', 40), (170, 30, 24), 440)
p.texture('dp_warn', im.resize((512, 512), Image.LANCZOS))


def lettering(name, text, size, face, colour, ground=None, plain=False):
    """Paint on a wall with nothing around the letters."""
    im = Image.new('RGBA', size, (*(ground or colour), 0))
    d = ImageDraw.Draw(im)
    f = font(face, int(size[1] * 0.72))
    while d.textlength(text, font=f) > size[0] * 0.9:
        f = ImageFont.truetype(f.path, f.size - 2)
    d.text((size[0] / 2, size[1] / 2), text, font=f, fill=(*colour, 255), anchor='mm')
    return p.texture(name, im, plain=plain)


for name, text in (('dp_3ft', '3 FT'), ('dp_5ft', '5 FT'), ('dp_nodive', 'NO DIVING')):
    lettering(name, text, (256, 128) if len(text) < 5 else (1024, 128), 'arialbd', (244, 244, 236))


def sprayed(name, words, fill, edge, size=(512, 256), seed=0, extra=None, slant=0):
    """A piece of spray paint: soft mist around fat letters with an outline."""
    r = random.Random(seed)
    w, h = size
    im = Image.new('RGBA', size, (*fill, 0))
    mist = Image.new('L', size, 0)
    md = ImageDraw.Draw(mist)
    d = ImageDraw.Draw(im)
    tall = int(h * (0.62 if len(words) == 1 else 0.4))
    for i, word in enumerate(words):
        f = font('impact', tall)
        while d.textlength(word, font=f) > w * 0.86:
            f = ImageFont.truetype(f.path, f.size - 2)
        y = h * (i + 1) / (len(words) + 1)
        md.text((w / 2, y), word, font=f, fill=120, anchor='mm', stroke_width=16)
        d.text((w / 2 + 6, y + 6), word, font=f, fill=(30, 28, 34, 230), anchor='mm', stroke_width=7, stroke_fill=(30, 28, 34, 230))
        d.text((w / 2, y), word, font=f, fill=(*fill, 255), anchor='mm', stroke_width=6, stroke_fill=(*edge, 255))
    cloud = Image.new('RGBA', size, (*edge, 0))
    cloud.putalpha(mist.filter(ImageFilter.GaussianBlur(9)))
    out = Image.alpha_composite(cloud, im)
    d = ImageDraw.Draw(out)
    if extra:
        extra(d, w, h)
    for _ in range(9):                          # runs of paint
        x, y = r.randrange(w // 8, w * 7 // 8), r.randrange(h // 2, h * 3 // 4)
        if out.getpixel((x, y))[3] > 200:
            d.line((x, y, x, y + r.randrange(18, 50)), fill=out.getpixel((x, y)), width=3)
    return p.texture(name, out.rotate(slant, resample=Image.BICUBIC))


def crown(d, w, h):
    d.line([(w * 0.42, h * 0.13), (w * 0.43, h * 0.03), (w * 0.47, h * 0.09), (w * 0.5, h * 0.02), (w * 0.53, h * 0.09),
            (w * 0.57, h * 0.03), (w * 0.58, h * 0.13), (w * 0.42, h * 0.13)], fill=(250, 214, 60, 255), width=7)


sprayed('dp_tag1', ('DEEP END', 'CREW'), (250, 214, 60), (190, 50, 40), seed=1, extra=crown, slant=5)
sprayed('dp_tag2', ('ZOOKA',), (90, 210, 190), (30, 60, 130), seed=2, slant=-9)
sprayed('dp_tag3', ('SINK OR SKATE',), (240, 236, 226), (150, 60, 160), (1024, 256), seed=3, slant=2)
sprayed('dp_tag4', ('KRAV 92',), (240, 120, 40), (60, 24, 30), seed=4, slant=8)
sprayed('dp_tag5', ('ROXY', 'WUZ HERE'), (232, 110, 160), (44, 30, 70), seed=5, slant=-6)

# The marks of wheels: pairs of long thin curves where the boards run up the round corners and come down again.
r = random.Random(23)
marks = Image.new('L', (1024, 256), 0)
d = ImageDraw.Draw(marks)
for _ in range(17):
    x, wide, high = r.uniform(-80, 900), r.uniform(170, 430), r.uniform(70, 215)
    tone, lean = r.randrange(45, 120), r.uniform(0.7, 1.4)
    for shift in (0, 11):                      # the two wheels of one side
        points = [(x + wide * t + shift, 258 - (high - shift) * math.sin(math.pi * t ** lean)) for t in np.linspace(0, 1, 40)]
        d.line(points, fill=tone, width=3, joint='curve')
black = Image.new('RGBA', marks.size, (44, 40, 38, 0))
black.putalpha(marks.filter(ImageFilter.GaussianBlur(1.0)))
p.texture('dp_wheels', black, plain=True)

# ------------------------------------------------------------------------------------------------------------- the meshes
S = sets.Set(p, 'pool', (0, 0, 0), 270, 0)       # its frame is the frame of the building
m = S.mesh
PS = sets.Set(p, 'paint', (0, 0, 0), 270, 0)     # paint and marks, which are partly see-through
g = PS.mesh

WHITE = (255, 255, 255)
BLUE, NAVY, DADO, CREAM = (168, 216, 232), (44, 74, 130), (150, 190, 178), (236, 228, 204)
BRASS, CHROME, IRON, PLY = (196, 160, 90), (206, 212, 218), (128, 122, 118), (232, 200, 148)


def collide(points):
    t = [(0, k, k + 1) for k in range(1, len(points) - 1)]
    pts = np.asarray(points, float)
    m.collision.add_faces(pts, t, 4)
    m.collision.add_faces(pts, [q[::-1] for q in t], 4)


def quad(points, normal, texture, colour=WHITE, tile=1.0, fit=False, uv=None, solid=False, light=None, mesh=None):
    (mesh or m).face(points, normal, texture, colour, tile=tile, fit=fit, uv=uv, light=light)
    if solid:
        collide(points)


def box(low, high, texture, colour=WHITE, skip='', solid=False, tile=1.0, **options):
    m.box(low, high, texture, colour, tile=tile, skip=skip, **options)
    if solid:
        m.solid(low, high)


def plane(axis, at, a0, a1, z0, z1, facing, texture, holes=(), tile=1.0, colour=WHITE, solid=True, light=None):
    """An upright wall at `at` of axis 0 or 1, from a0 to a1 along the other one, with holes (a0, a1, z0, z1)."""
    along = sorted({a0, a1} | {min(max(h[i], a0), a1) for h in holes for i in (0, 1)})
    along = [v for s0, s1 in zip(along, along[1:]) for v in np.linspace(s0, s1, max(1, math.ceil((s1 - s0) / 5)) + 1)[:-1]] + [a1]
    up = sorted({z0, z1} | {min(max(h[i], z0), z1) for h in holes for i in (2, 3)})
    for s0, s1 in zip(along, along[1:]):
        for t0, t1 in zip(up, up[1:]):
            if any(h[0] < (s0 + s1) / 2 < h[1] and h[2] < (t0 + t1) / 2 < h[3] for h in holes):
                continue
            c = np.full((4, 3), at, float)
            c[:, 1 - axis] = [s0, s1, s1, s0]
            c[:, 2] = [t0, t0, t1, t1]
            n = np.zeros(3)
            n[axis] = facing
            quad(c, n, texture, colour, tile, solid=solid, light=light)


def flat(x0, x1, y0, y1, z, texture, up=1, tile=1.0, colour=WHITE, solid=True, light=None):
    """A floor or a ceiling, in pieces of at most 5 m, so that the light of the game has points to work with."""
    xs = np.linspace(x0, x1, max(1, math.ceil((x1 - x0) / 5)) + 1)
    ys = np.linspace(y0, y1, max(1, math.ceil((y1 - y0) / 5)) + 1)
    for a, b in zip(xs, xs[1:]):
        for c, e in zip(ys, ys[1:]):
            quad([(a, c, z), (b, c, z), (b, e, z), (a, e, z)], (0, 0, up), texture, colour, tile, solid=solid, light=light)


rod = m.rod


def picture_on(axis, at, centre, z, width, height, facing, name, frame=None, mesh=None):
    """A flat picture on a wall, readable from the side that it faces. at: the wall."""
    mesh = mesh or m
    at = at + facing * 0.012
    a0, a1 = centre - width / 2, centre + width / 2
    c = np.full((4, 3), at, float)
    right = {(1, -1): 1, (1, 1): -1, (0, -1): -1, (0, 1): 1}[axis, facing]
    left, rightmost = (a0, a1) if right > 0 else (a1, a0)
    c[:, 1 - axis] = [left, rightmost, rightmost, left]
    c[:, 2] = [z - height / 2, z - height / 2, z + height / 2, z + height / 2]
    n = np.zeros(3)
    n[axis] = facing
    mesh.face([tuple(q) for q in c], n, name, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    if frame:
        d_ = 0.04
        for x0, x1, t0, t1 in ((a0 - d_, a1 + d_, z + height / 2, z + height / 2 + d_), (a0 - d_, a1 + d_, z - height / 2 - d_, z - height / 2),
                               (a0 - d_, a0, z - height / 2, z + height / 2), (a1, a1 + d_, z - height / 2, z + height / 2)):
            low, high = [0, 0, t0], [0, 0, t1]
            low[1 - axis], high[1 - axis] = x0, x1
            low[axis], high[axis] = sorted((at - facing * 0.012, at + facing * 0.02))
            box(tuple(low), tuple(high), 'dp_dark', frame)


# ------------------------------------------------------------------------------------------------------------- the building
# The painted double door goes where our two doors are. What is left of it around them is the frame of the doors.
parts = [cut.part(q, (DOOR_X[0], FACE_Y - 0.1, F - 0.3), (DOOR_X[1], FACE_Y + 0.1, DOOR_TOP), only=lambda i, q=q: q.texture(i) == 'alleydoor2')
         for q in B.parts]
solid = cut.collision(B.collision, (HX0, HY0, F - 0.01), (HX1, VY1, C))
solid = cut.collision(solid, (DOOR_X[0], VY1 - 0.01, F - 0.01), (DOOR_X[1], 17.7, DOOR_TOP))
solid = cut.collision(solid, (PAINTED_DOOR[0], FACE_Y + 0.02, F - 0.3), (PAINTED_DOOR[1], 17.7, PAINTED_DOOR[2]))
for side in (cut.frame((DOOR_X[0] - 0.11, VY1, F - 0.02), (DOOR_X[1] + 0.11, FACE_Y, DOOR_TOP + 0.08), 1, 'alleydoor2'),):
    solid.add_faces(side.v, side.t, 4)
parts.append(cut.frame((DOOR_X[0], VY1, F - 0.02), (DOOR_X[1], FACE_Y, DOOR_TOP), 1, 'vgnwrehse8_256', uv=0.2))
p.change_building(parts, solid)
B = p.building
# Two see-through shop doors of the kit, 1.5 m wide each, which meet in the middle of the opening.
FRONT_DOORS = [p.door('shop', (MID - 1.5, FACE_Y - 0.1, F), 0), p.door('shop', (MID + 1.5, FACE_Y - 0.1, F), 180)]

# ------------------------------------------------------------------------------------------------------------- the lobby
quad([(DOOR_X[0], VY1, F - 0.004), (DOOR_X[1], VY1, F - 0.004), (DOOR_X[1], 17.62, F - 0.004), (DOOR_X[0], 17.62, F - 0.004)], (0, 0, 1),
     'dp_concrete', tile=1.5, solid=True)
flat(VX0, VX1, HY1, VY1, F + 0.001, 'dp_deck', tile=1.2)
flat(VX0, VX1, HY1, VY1, VC, 'dp_plaster', up=-1, colour=(214, 208, 190), solid=True)
DOOR_HOLE = (DOOR_X[0], DOOR_X[1], F - 1, DOOR_TOP)
plane(1, VY1, VX0, VX1, F, F + 1.3, -1, 'dp_blue', (DOOR_HOLE,), colour=DADO)
plane(1, VY1, VX0, VX1, F + 1.3, VC, -1, 'dp_plaster', (DOOR_HOLE,), tile=2.0, colour=CREAM)
# The west wall, with the board of records.
plane(0, VX0, HY1, VY1, F, F + 1.3, 1, 'dp_blue', colour=DADO)
plane(0, VX0, HY1, VY1, F + 1.3, VC, 1, 'dp_plaster', tile=2.0, colour=CREAM)
picture_on(0, VX0, 14.7, F + 1.9, 2.3, 1.5, 1, 'dp_records', frame=BRASS)
picture_on(0, VX0, 14.05, F + 0.92, 0.5, 0.36, 1, 'dp_note')
box((VX0, 13.55, F + 2.73), (VX0 + 0.12, 15.85, F + 2.77), 'dp_dark')       # a shelf with the cups
for y, high in ((13.9, 0.26), (14.5, 0.36), (15.0, 0.22), (15.45, 0.3)):
    rod((VX0 + 0.07, y, F + 2.77), (VX0 + 0.07, y, F + 2.80), 0.05, 'dp_dark', sides=6)
    rod((VX0 + 0.07, y, F + 2.80), (VX0 + 0.07, y, F + 2.77 + high * 0.55), 0.012, 'dp_steel', (222, 184, 80), sides=4)
    rod((VX0 + 0.07, y, F + 2.77 + high * 0.55), (VX0 + 0.07, y, F + 2.77 + high), 0.025, 'dp_steel', (228, 190, 84), sides=8,
        end_radius=0.085, inside=True)
    for side in (-1, 1):
        a, b, c = (F + 2.77 + high * k for k in (0.95, 0.75, 0.6))
        rod((VX0 + 0.07, y + 0.07 * side, a), (VX0 + 0.07, y + 0.12 * side, b), 0.009, 'dp_steel', (222, 184, 80), sides=4)
        rod((VX0 + 0.07, y + 0.12 * side, b), (VX0 + 0.07, y + 0.03 * side, c), 0.009, 'dp_steel', (222, 184, 80), sides=4)
# The east wall with the ticket window, and the booth behind it.
WINDOW = (13.75, 15.55, F + 1.05, F + 2.1)
plane(0, VX1, HY1, VY1, F, F + 1.3, -1, 'dp_blue', (WINDOW,), colour=DADO)
plane(0, VX1, HY1, VY1, F + 1.3, VC, -1, 'dp_plaster', (WINDOW,), tile=2.0, colour=CREAM)
BX = 22.2
flat(VX1, BX, 13.3, 16.0, F + 0.001, 'dp_ply', solid=False)
flat(VX1, BX, 13.3, 16.0, F + 2.5, 'dp_plaster', up=-1, colour=(180, 172, 156), solid=False)
plane(0, BX, 13.3, 16.0, F, F + 2.5, -1, 'dp_plaster', tile=2.0, colour=(196, 186, 160), solid=False)
plane(1, 13.3, VX1, BX, F, F + 2.5, 1, 'dp_plaster', tile=2.0, colour=(176, 166, 142), solid=False)
plane(1, 16.0, VX1, BX, F, F + 2.5, -1, 'dp_plaster', tile=2.0, colour=(176, 166, 142), solid=False)
box((VX1 - 0.1, WINDOW[0] - 0.06, F + 1.0), (VX1 + 0.25, WINDOW[1] + 0.06, F + 1.06), 'dp_dark', (220, 190, 150), solid=True)
for y in (WINDOW[0], 14.35, 14.95, WINDOW[1]):                                  # the brass bars
    rod((VX1 - 0.02, y, F + 1.06), (VX1 - 0.02, y, F + 2.1), 0.016, 'dp_steel', BRASS, sides=6, caps=False)
for z in (F + 1.34, F + 2.1):
    rod((VX1 - 0.02, WINDOW[0], z), (VX1 - 0.02, WINDOW[1], z), 0.016, 'dp_steel', BRASS, sides=6, caps=False)
m.collision.boxes.append((VX1 - 0.04, WINDOW[0], F, VX1 + 0.06, WINDOW[1], F + 2.1, 0, 0, 187, 0))
picture_on(0, BX, 14.65, F + 1.72, 1.35, 1.0, -1, 'dp_prices', frame=(110, 80, 50))
lettering('dp_tickets', 'TICKETS', (512, 128), 'georgiab', (40, 70, 100))
picture_on(0, VX1, 14.65, F + 2.35, 1.2, 0.3, -1, 'dp_tickets', mesh=g)
box((21.55, 13.5, F), (BX, 14.4, F + 0.95), 'dp_dark', (210, 180, 140))       # the desk of the cashier
box((21.7, 13.65, F + 0.95), (21.98, 13.95, F + 1.07), 'dp_steel', (90, 100, 96))  # the cash box
for k in range(4):                                                             # rolls of tickets and a stack of towels
    box((21.6, 15.2, F + 0.7 + 0.09 * k), (22.1, 15.75, F + 0.78 + 0.09 * k), 'dp_plaster', ((214, 220, 222), (190, 208, 214))[k % 2])
box((21.55, 15.15, F), (BX, 15.8, F + 0.7), 'dp_dark', (190, 160, 120))
picture_on(1, VY1, 20.05, F + 1.65, 0.42, 0.52, -1, 'dp_closed')
picture_on(1, VY1, 15.55, F + 1.85, 0.95, 0.48, -1, 'dp_tag5', mesh=g)
# A bench under the records, and a mat at the door.
for x0, x1 in ((VX0 + 0.05, VX0 + 0.42),):
    box((x0, 13.6, F + 0.4), (x1, 15.6, F + 0.45), 'dp_ply', PLY)
    for y in (13.75, 15.4):
        box((x0 + 0.04, y, F), (x1 - 0.04, y + 0.06, F + 0.4), 'dp_iron', IRON)
    m.solid((x0, 13.6, F), (x1, 15.6, F + 0.45))
flat(16.7, 18.9, 15.9, 16.7, F + 0.012, 'dp_concrete', colour=(96, 70, 56), solid=False)

# The stair to the deck, with a brass rail on both sides.
for i in range(1, 9):
    y1 = STAIR_FOOT_Y - 0.3 * (i - 1)
    y0, z = y1 - 0.3, F + RISE * i
    quad([(STAIR_X[0], y0, z), (STAIR_X[1], y0, z), (STAIR_X[1], y1, z), (STAIR_X[0], y1, z)], (0, 0, 1), 'dp_deck', tile=1.2)
    quad([(STAIR_X[0], y1, z - RISE), (STAIR_X[1], y1, z - RISE), (STAIR_X[1], y1, z), (STAIR_X[0], y1, z)], (0, 1, 0), 'dp_blue',
         NAVY if i % 2 else BLUE, tile=1.0)
    for x, n in ((STAIR_X[0], -1), (STAIR_X[1], 1)):
        quad([(x, y0, F), (x, y1, F), (x, y1, z), (x, y0, z)], (n, 0, 0), 'dp_concrete', tile=2.0)
quad([(STAIR_X[0], HY1, D - RISE), (STAIR_X[1], HY1, D - RISE), (STAIR_X[1], HY1, D), (STAIR_X[0], HY1, D)], (0, 1, 0), 'dp_blue', NAVY)
for i in range(1, 9):
    y1 = STAIR_FOOT_Y - 0.3 * (i - 1)
    m.solid((STAIR_X[0], y1 - 0.3, F - 0.05), (STAIR_X[1], y1, F + RISE * i))
for x in STAIR_X:
    rod((x, STAIR_FOOT_Y + 0.15, F + 1.0), (x, HY1, D + 0.95), 0.03, 'dp_steel', BRASS)
    for y in (STAIR_FOOT_Y + 0.15, (STAIR_FOOT_Y + HY1) / 2, HY1 + 0.02):
        z = float(np.interp(y, (HY1, STAIR_FOOT_Y + 0.3), (D, F)))
        rod((x, y, z), (x, y, z + 0.97), 0.022, 'dp_steel', BRASS, sides=6, caps=False)
    m.collision.add_faces(np.array([(x, STAIR_FOOT_Y + 0.15, F), (x, HY1, D), (x, HY1, D + 0.95), (x, STAIR_FOOT_Y + 0.15, F + 1.0)]),
                          [(0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)], 4)
# The front of the deck beside the stair, with a rail on top.
for x0, x1 in ((VX0, STAIR_X[0]), (STAIR_X[1], VX1)):
    plane(1, HY1, x0, x1, F, D - 0.12, 1, 'dp_blue', colour=DADO)
    plane(1, HY1, x0, x1, D - 0.12, D, 1, 'dp_concrete')
    for z in (D + 0.55, D + 1.0):
        rod((x0, HY1 - 0.03, z), (x1, HY1 - 0.03, z), 0.028, 'dp_steel', BRASS)
    for x in np.linspace(x0 + 0.04, x1 - 0.04, 3):
        rod((x, HY1 - 0.03, D), (x, HY1 - 0.03, D + 1.0), 0.022, 'dp_steel', BRASS, sides=6, caps=False)
    m.collision.boxes.append((x0, HY1 - 0.06, D, x1, HY1, D + 1.0, 0, 0, 187, 0))

# ------------------------------------------------------------------------------------------------------------- the hall
# The walls: a band of green tiles and cream plaster above it.
OPEN = (VX0, VX1, D - 1, VC)
for axis, at, a0, a1, facing, holes in ((1, HY0, HX0, HX1, 1, ()), (1, HY1, HX0, HX1, -1, (OPEN,)),
                                         (0, HX0, HY0, HY1, 1, ()), (0, HX1, HY0, HY1, -1, ())):
    plane(axis, at, a0, a1, D, D + 1.5, facing, 'dp_blue', holes, colour=DADO)
    plane(axis, at, a0, a1, D + 1.5, D + 1.62, facing, 'dp_blue', holes, colour=NAVY, solid=True)
    plane(axis, at, a0, a1, D + 1.62, C, facing, 'dp_plaster', holes, tile=2.5, colour=CREAM)
flat(HX0, HX1, HY0, HY1, C, 'dp_roof', up=-1, tile=3.0, colour=(186, 180, 170))
# Steel trusses under the roof, and the lamps that hang from them.
for y in (-1.6, 2.6, 6.8, 10.4):
    box((HX0, y - 0.06, C - 0.14), (HX1, y + 0.06, C - 0.03), 'dp_iron', IRON, tile=1.0)
    box((HX0, y - 0.05, C - 0.6), (HX1, y + 0.05, C - 0.52), 'dp_iron', IRON, tile=1.0)
    for k, x in enumerate(np.arange(HX0, HX1 - 0.1, 1.5)):
        rod((x, y, C - 0.56), (x + 0.75, y, C - 0.1), 0.02, 'dp_iron', IRON, sides=3, caps=False)
        rod((x + 0.75, y, C - 0.1), (x + 1.5, y, C - 0.56), 0.02, 'dp_iron', IRON, sides=3, caps=False)


def lamp(x, y, drop=1.35):
    top, z = C - 0.56, C - drop
    rod((x, y, z + 0.28), (x, y, top), 0.012, 'dp_iron', (70, 70, 74), sides=3, caps=False)
    rod((x, y, z + 0.28), (x, y, z), 0.09, 'dp_iron', (84, 128, 104), sides=10, end_radius=0.32, inside=True, caps=False)
    m.face([(x + 0.22 * math.cos(a), y + 0.22 * math.sin(a), z + 0.06) for a in np.arange(8) * math.pi / 4], (0, 0, -1),
           'dp_lamp', light=1.5)


for x in (11.0, 13.9, 21.7, 24.6):
    for y in (-1.6, 6.8):
        lamp(x, y)

# ------------------------------------------------------------------------------------------------------------- the pool


def outline(out, per_corner=6):
    """The rim of the pool moved `out` metres outwards, counter-clockwise: points and their outward normals."""
    radius = ROUND + out
    points = []
    for (cx, cy), start in (((PX1 - ROUND, PY0 + ROUND), 270), ((PX1 - ROUND, PY1 - ROUND), 0),
                            ((PX0 + ROUND, PY1 - ROUND), 90), ((PX0 + ROUND, PY0 + ROUND), 180)):
        for k in range(per_corner + 1):
            a = math.radians(start + 90 * k / per_corner)
            points.append((np.array((cx + radius * math.cos(a), cy + radius * math.sin(a))), np.array((math.cos(a), math.sin(a)))))
    # Cut the long sides where the floor changes its slope, and into short pieces.
    out_ = []
    for i, (a, na) in enumerate(points):
        b, nb = points[(i + 1) % len(points)]
        out_.append((a, na))
        if np.allclose(na, nb):
            stops = [y for y in BREAKS[1:-1] if min(a[1], b[1]) < y < max(a[1], b[1])]
            along = sorted({(y - a[1]) / (b[1] - a[1]) for y in stops}) if stops else []
            if not stops and np.linalg.norm(b - a) > 4:
                along = [0.5]
            out_ += [(a + (b - a) * t, na) for t in along]
    return out_


def clip(poly, axis, value, below):
    """The part of a convex polygon (n,2) below or above a value of one axis."""
    out = []
    for i, a in enumerate(poly):
        b = poly[(i + 1) % len(poly)]
        da, db = (value - a[axis], value - b[axis]) if below else (a[axis] - value, b[axis] - value)
        if da >= 0:
            out.append(a)
        if da * db < 0:
            out.append(a + (b - a) * da / (da - db))
    return out


# The floor: a strip for each lane, and the dark lane lines between them, split where the slope begins and ends.
LINES = [PX0 + 2.25 * k for k in (1, 2, 3)]
XS = [PX0] + [v for x in LINES for v in (x - 0.11, x + 0.11)] + [PX1]
inner = [q for q, _ in outline(-COVE, 6)]
for i, (x0, x1) in enumerate(zip(XS, XS[1:])):
    for y0, y1 in zip(BREAKS, BREAKS[1:]):
        poly = clip(clip(clip(clip(inner, 0, x0, False), 0, x1, True), 1, y0, False), 1, y1, True)
        if len(poly) < 3:
            continue
        points = [(q[0], q[1], floor_of_pool(q[1])) for q in poly]
        flatness = (floor_of_pool(y1) - floor_of_pool(y0)) / (y1 - y0)
        quad(points, (0, -flatness, 1), 'dp_blue', NAVY if i % 2 else BLUE, tile=1.0, solid=True)

# The walls, the curve at their foot, and the band of dark tiles at the top.
rim, travelled = outline(0.0), 0.0
for i, (a, na) in enumerate(rim):
    b, nb = rim[(i + 1) % len(rim)]
    length = float(np.linalg.norm(b - a))
    if length < 0.01:
        continue
    za, zb = floor_of_pool(a[1]), floor_of_pool(b[1])
    inward = -(na + nb) / np.linalg.norm(na + nb)
    u0, u1 = travelled, travelled + length
    travelled = u1
    for low_a, low_b, high_a, high_b, colour in ((za + COVE, zb + COVE, D - 0.32, D - 0.32, BLUE), (D - 0.32, D - 0.32, D, D, NAVY)):
        quad([(*a, low_a), (*b, low_b), (*b, high_b), (*a, high_a)], (*inward, 0), 'dp_blue', colour,
             uv=[(u0, -low_a), (u1, -low_b), (u1, -high_b), (u0, -high_a)])
    collide([(*a, za), (*b, zb), (*b, D), (*a, D)])
    collide([(*(a - na * 0.32), za), (*(b - nb * 0.32), zb), (*b, zb + 0.32), (*a, za + 0.32)])
    for k in range(3):
        t0, t1 = (math.pi / 2 * j / 3 for j in (k, k + 1))
        ring = []
        for q, n, z, t in ((a, na, za, t0), (b, nb, zb, t0), (b, nb, zb, t1), (a, na, za, t1)):
            ring.append((*(q - n * COVE * (1 - math.sin(t))), z + COVE * (1 - math.cos(t))))
        tm = (t0 + t1) / 2
        quad(ring, (*(inward * math.cos(tm)), math.sin(tm)), 'dp_blue', BLUE, uv=[(u0, -k * 0.2), (u1, -k * 0.2), (u1, -(k + 1) * 0.2), (u0, -(k + 1) * 0.2)], solid=True)

# The white coping, and the deck around it.
edge, grip = outline(0.0), outline(COPING)
for i, (a, na) in enumerate(edge):
    b, nb = edge[(i + 1) % len(edge)]
    c, e = grip[(i + 1) % len(grip)][0], grip[i][0]
    if np.linalg.norm(b - a) < 0.01:
        continue
    quad([(*a, D), (*b, D), (*c, D), (*e, D)], (0, 0, 1), 'dp_blue', (246, 244, 232), tile=0.8, solid=True)
OX0, OX1, OY0, OY1 = PX0 - COPING, PX1 + COPING, PY0 - COPING, PY1 + COPING
for x0, x1, y0, y1 in ((HX0, OX0, HY0, HY1), (OX1, HX1, HY0, HY1), (OX0, OX1, HY0, OY0), (OX0, OX1, OY1, HY1)):
    flat(x0, x1, y0, y1, D, 'dp_deck', tile=1.2)
grip_points = [q for q, _ in grip]
for corner in ((OX0, OY0), (OX1, OY0), (OX1, OY1), (OX0, OY1)):
    corner = np.array(corner)
    arc = [q for q in grip_points if np.linalg.norm(q - corner) < ROUND + COPING + 0.01]
    arc.sort(key=lambda q: math.atan2(q[1] - corner[1], q[0] - corner[0]))
    for a, b in zip(arc, arc[1:]):
        if np.linalg.norm(b - a) > 0.01:
            quad([(*corner, D), (*a, D), (*b, D)], (0, 0, 1), 'dp_deck', uv=[(corner[0] / 1.2, -corner[1] / 1.2), (a[0] / 1.2, -a[1] / 1.2),
                 (b[0] / 1.2, -b[1] / 1.2)], solid=True)

# Depth marks in white on the band of dark tiles, each read from the other side.
for y, mark in ((0.6, 'dp_5ft'), (7.0, 'dp_3ft')):
    for x, facing in ((PX0, 1), (PX1, -1)):
        picture_on(0, x, y, D - 0.16, 0.56, 0.28, facing, mark, mesh=g)
picture_on(1, PY0, MID, D - 0.16, 0.56, 0.28, 1, 'dp_5ft', mesh=g)
picture_on(1, PY1, 19.3, D - 0.16, 2.2, 0.275, -1, 'dp_nodive', mesh=g)

# The marks of the wheels on the round corners and along the long walls of the deep end.
wheels = outline(0.0)
run = 0.0
for i, (a, na) in enumerate(wheels):
    b, nb = wheels[(i + 1) % len(wheels)]
    length = float(np.linalg.norm(b - a))
    if length < 0.01 or max(a[1], b[1]) > 3.2:
        continue
    za, zb = floor_of_pool(a[1]), floor_of_pool(b[1])
    u0, u1 = run / 4.0, (run + length) / 4.0
    run += length
    ia, ib = a - na * 0.012, b - nb * 0.012
    inward = -(na + nb) / np.linalg.norm(na + nb)
    quad([(*ia, za + COVE), (*ib, zb + COVE), (*ib, zb + 1.3), (*ia, za + 1.3)], (*inward, 0), 'dp_wheels',
         uv=[(u0, 0.62), (u1, 0.62), (u1, 0.0), (u0, 0.0)], mesh=g, light=1.0)
    for k in (1, 2):
        t0, t1 = (math.pi / 2 * j / 3 for j in (k, k + 1))
        ring = [(*(q - n * (COVE * (1 - math.sin(t)) + 0.012 * math.sin(t))), z + COVE * (1 - math.cos(t)) + 0.012 * math.cos(t))
                for q, n, z, t in ((a, na, za, t0), (b, nb, zb, t0), (b, nb, zb, t1), (a, na, za, t1))]
        tm = (t0 + t1) / 2
        v0, v1 = 1.0 - 0.127 * k, 1.0 - 0.127 * (k + 1)
        quad(ring, (*(inward * math.cos(tm)), math.sin(tm)), 'dp_wheels', uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)], mesh=g, light=1.0)

# The drain in the deepest part.
flat(MID - 0.3, MID + 0.3, 0.0, 0.6, F + 0.008, 'dp_iron', tile=0.6, colour=(70, 70, 72), solid=False)
for k in range(6):
    flat(MID - 0.26, MID + 0.26, 0.05 + 0.092 * k, 0.09 + 0.092 * k, F + 0.014, 'dp_steel', colour=(170, 176, 180), solid=False)

# The steps out of the shallow end, with a chrome rail.
for i in range(1, 5):
    y0, z = STEPS_Y[0] + 0.3 * (i - 1), SHALLOW + STEP * i
    m.solid((STEPS_X[0], y0, SHALLOW - 0.05), (STEPS_X[1], y0 + 0.3, z))
    quad([(STEPS_X[0], y0, z), (STEPS_X[1], y0, z), (STEPS_X[1], y0 + 0.3, z), (STEPS_X[0], y0 + 0.3, z)], (0, 0, 1), 'dp_blue', (240, 242, 236))
    quad([(STEPS_X[0], y0, z - STEP), (STEPS_X[1], y0, z - STEP), (STEPS_X[1], y0, z), (STEPS_X[0], y0, z)], (0, -1, 0), 'dp_blue', NAVY)
    for x, n in ((STEPS_X[0], -1), (STEPS_X[1], 1)):
        quad([(x, y0, SHALLOW), (x, y0 + 0.3, SHALLOW), (x, y0 + 0.3, z), (x, y0, z)], (n, 0, 0), 'dp_blue', BLUE)
quad([(STEPS_X[0], PY1, D - STEP), (STEPS_X[1], PY1, D - STEP), (STEPS_X[1], PY1, D), (STEPS_X[0], PY1, D)], (0, -1, 0), 'dp_blue', NAVY)
for x in STEPS_X:
    points = ((x, STEPS_Y[0], SHALLOW), (x, STEPS_Y[0], SHALLOW + 0.95), (x, PY1 + 0.12, D + 0.85), (x, PY1 + 0.45, D + 0.85), (x, PY1 + 0.45, D))
    for a, b in zip(points, points[1:]):
        rod(a, b, 0.025, 'dp_steel', CHROME, sides=6, caps=False)
    collide([(x, STEPS_Y[0], SHALLOW), (x, STEPS_Y[0], SHALLOW + 0.95), (x, PY1 + 0.12, D + 0.85), (x, PY1 + 0.45, D + 0.85), (x, PY1 + 0.45, D)])

# The ladder of the deep end.
for x in (PX0,):
    for y in (0.95, 1.45):
        points = ((x + 0.1, y, F + 0.5), (x + 0.1, y, D + 0.75), (x - 0.12, y, D + 0.9), (x - 0.42, y, D + 0.75), (x - 0.42, y, D))
        for a, b in zip(points, points[1:]):
            rod(a, b, 0.025, 'dp_steel', CHROME, sides=6, caps=False)
        m.solid((x - 0.44, y - 0.025, D), (x - 0.1, y + 0.025, D + 0.85))
    for k in range(4):
        box((x + 0.02, 0.95, F + 0.55 + 0.27 * k), (x + 0.12, 1.45, F + 0.58 + 0.27 * k), 'dp_steel', CHROME)

# Three starting blocks at the shallow end, with their numbers.
for number, x in enumerate((17.6, 19.3, 21.0), 1):
    y0 = PY1 + 0.02
    box((x - 0.18, y0 + 0.12, D), (x + 0.18, y0 + 0.44, D + 0.34), 'dp_concrete', (228, 224, 212))
    box((x - 0.27, y0, D + 0.34), (x + 0.27, y0 + 0.55, D + 0.42), 'dp_blue', NAVY, tile=0.6)
    lettering('dp_n%d' % number, str(number), (128, 128), 'arialbd', (26, 40, 84))
    picture_on(1, y0 + 0.44, x, D + 0.18, 0.24, 0.24, 1, 'dp_n%d' % number, mesh=g)
    m.solid((x - 0.27, y0, D), (x + 0.27, y0 + 0.55, D + 0.42))

# The diving board over the deep end, with the warning on its stand.
box((MID - 0.45, -3.5, D), (MID + 0.45, -2.55, D + 0.52), 'dp_concrete', (206, 202, 190), solid=True)
box((MID - 0.25, -3.75, D + 0.52), (MID + 0.25, -0.55, D + 0.59), 'dp_ply', (210, 224, 230), solid=True)
box((MID - 0.25, -1.4, D + 0.591), (MID + 0.25, -0.55, D + 0.597), 'dp_concrete', (90, 100, 110))
rod((MID - 0.3, -2.3, D), (MID - 0.3, -2.3, D + 0.52), 0.05, 'dp_steel', CHROME, sides=6)
rod((MID + 0.3, -2.3, D), (MID + 0.3, -2.3, D + 0.52), 0.05, 'dp_steel', CHROME, sides=6)
rod((MID - 0.33, -2.3, D + 0.5), (MID + 0.33, -2.3, D + 0.5), 0.07, 'dp_steel', CHROME)
for x in (MID - 0.27, MID + 0.27):
    rod((x, -3.7, D + 0.55), (x, -3.7, D + 1.35), 0.022, 'dp_steel', CHROME, sides=6, caps=False)
    rod((x, -3.7, D + 1.35), (x, -2.7, D + 1.35), 0.022, 'dp_steel', CHROME, sides=6)
    rod((x, -2.7, D + 1.35), (x, -2.7, D + 0.59), 0.022, 'dp_steel', CHROME, sides=6, caps=False)
    m.solid((x - 0.03, -3.73, D + 0.59), (x + 0.03, -2.67, D + 1.38))
# The warning stands on two posts beside the board, where one reads it from the deck and from the stair.
for x in (19.0, 20.0):
    rod((x, -2.75, D), (x, -2.75, D + 0.75), 0.03, 'dp_steel', CHROME, sides=6)
box((18.9, -2.79, D + 0.6), (20.1, -2.76, D + 1.2), 'dp_iron', IRON)
picture_on(1, -2.76, 19.5, D + 0.9, 1.18, 0.59, 1, 'dp_warn')
m.solid((18.9, -2.82, D), (20.1, -2.72, D + 1.2))

# The name over the door, on the street side.
picture_on(1, 17.62, MID, 0.45, 5.6, 0.7, 1, 'dp_name')

# The name of the pool and the stopped clock on the far wall.
picture_on(1, HY0, MID, D + 3.75, 6.4, 0.8, 1, 'dp_name')
CZ, CR = D + 2.55, 0.62
ring = [(MID - CR * math.sin(a), HY0 + 0.07, CZ + CR * math.cos(a)) for a in np.arange(20) * math.pi / 10]
m.face(ring, (0, 1, 0), 'dp_clock', uv=[(0.5 + 0.5 * math.sin(a), 0.5 - 0.5 * math.cos(a)) for a in np.arange(20) * math.pi / 10], light=1.0)
for a, b in zip(ring, ring[1:] + ring[:1]):
    a, b = np.array(a, float), np.array(b, float)
    over = (b - a) * 0.1                # the pieces overlap, so that the joints are closed
    rod(a - over, b + over, 0.05, 'dp_dark', (110, 80, 56), sides=5, caps=False)

# ------------------------------------------------------------------------------------------------------------- paint on the walls
picture_on(0, HX0, 8.4, D + 2.75, 4.4, 2.2, 1, 'dp_tag1', mesh=g)
picture_on(0, HX0, -0.6, D + 2.4, 3.2, 1.6, 1, 'dp_tag2', mesh=g)
picture_on(1, HY0, 11.6, D + 2.2, 3.6, 1.8, 1, 'dp_tag4', mesh=g)
picture_on(1, HY0, 23.6, D + 2.6, 4.8, 1.2, 1, 'dp_tag3', mesh=g)
picture_on(0, HX1, 4.0, D + 3.2, 3.6, 1.8, -1, 'dp_tag5', mesh=g)
picture_on(1, HY1, 23.8, D + 2.4, 3.0, 1.5, -1, 'dp_tag2', mesh=g)

# ------------------------------------------------------------------------------------------------------------- the changing cabins
TEAL, RED = (96, 168, 160), (206, 92, 78)
CAB_X, CAB_Y, CAB_W = HX1 - 1.35, 1.2, 1.12
for i in range(6):                                   # the walls between them, on short legs
    y = CAB_Y + CAB_W * i
    box((CAB_X, y - 0.025, D + 0.15), (HX1, y + 0.025, D + 2.0), 'dp_plaster', TEAL)
    rod((CAB_X + 0.02, y, D), (CAB_X + 0.02, y, D + 2.1), 0.03, 'dp_steel', CHROME, sides=6)
    m.solid((CAB_X, y - 0.04, D), (HX1, y + 0.04, D + 2.0))
rod((CAB_X + 0.02, CAB_Y, D + 2.1), (CAB_X + 0.02, CAB_Y + 5 * CAB_W, D + 2.1), 0.025, 'dp_steel', CHROME, sides=6)
for i in range(5):
    y0 = CAB_Y + CAB_W * i + 0.06
    y1 = y0 + CAB_W - 0.12
    box((HX1 - 0.4, y0, D + 0.4), (HX1, y1, D + 0.45), 'dp_ply', PLY)        # a bench in each
    rod((HX1 - 0.03, (y0 + y1) / 2, D + 1.6), (HX1 - 0.1, (y0 + y1) / 2, D + 1.57), 0.015, 'dp_steel', CHROME, sides=4)
    lettering('dp_c%d' % i, str(i + 1), (128, 128), 'georgiab', (250, 244, 224))
    if i == 1:                                       # one stands open
        box((CAB_X - 0.82, y0 - 0.02, D + 0.45), (CAB_X - 0.02, y0 + 0.02, D + 1.45), 'dp_ply', RED)
        picture_on(1, y0 + 0.02, CAB_X - 0.42, D + 1.15, 0.34, 0.34, 1, 'dp_c%d' % i, mesh=g)
        m.solid((CAB_X - 0.82, y0 - 0.02, D + 0.45), (CAB_X - 0.02, y0 + 0.02, D + 1.45))
    else:
        box((CAB_X - 0.02, y0, D + 0.45), (CAB_X + 0.02, y1, D + 1.45), 'dp_ply', RED)
        picture_on(0, CAB_X - 0.02, (y0 + y1) / 2, D + 1.15, 0.34, 0.34, -1, 'dp_c%d' % i, mesh=g)
        rod((CAB_X - 0.02, y0 + 0.1, D + 0.95), (CAB_X - 0.08, y0 + 0.1, D + 0.95), 0.03, 'dp_steel', CHROME, sides=6)
        for z in (D + 0.55, D + 1.35):
            box((CAB_X - 0.03, y1 - 0.14, z - 0.025), (CAB_X - 0.02, y1, z + 0.025), 'dp_iron', (60, 60, 60))
        m.solid((CAB_X - 0.03, y0, D + 0.45), (CAB_X + 0.03, y1, D + 1.45))
# Towels over the rail of the cabins: a hanging part in folds, the roll over the rail and a short part inside.
r = random.Random(7)
towel = Image.new('RGB', (64, 64))
towel.putdata([(v, v, v) for v in (r.randint(232, 250) for _ in range(64 * 64))])
p.texture('dp_towel', towel, plain=True)
for y, colour in ((CAB_Y + 2 * CAB_W, (232, 220, 120)), (CAB_Y + 4 * CAB_W, (220, 100, 90))):
    z = D + 2.103
    ys = [y - 0.3 + 0.064 * k for k in range(6)]
    xs = [CAB_X - (0.066 if k % 2 else 0.044) for k in range(6)]
    drop = (0.34, 0.37, 0.355, 0.385, 0.36, 0.39)
    pale = tuple(min(255, int(c * 1.12)) for c in colour)
    for k in range(5):
        shade = tuple(int(c * (1.0 if k % 2 else 0.84)) for c in colour)
        at = lambda i, d: (xs[i], ys[i], z - d)
        for top, low, cloth in ((0.0, 0.25, shade), (0.25, 0.28, pale), (0.28, None, shade)):
            for way in (-1, 1):                                             # seen from inside the cabin as well
                quad([at(k, low or drop[k]), at(k + 1, low or drop[k + 1]), at(k + 1, top), at(k, top)], (way, 0, 0), 'dp_towel', cloth, tile=0.25)
        roll = ((xs[k], 0.0), (CAB_X - 0.022, 0.024), (CAB_X + 0.022, 0.024), (CAB_X + 0.042, -0.002), (CAB_X + 0.042, -0.14))
        other = ((xs[k + 1], 0.0),) + roll[1:]
        for i in range(len(roll) - 1):
            (x0, z0), (x1, z1) = roll[i], roll[i + 1]
            (x2, z2), (x3, z3) = other[i], other[i + 1]
            out = (0, 0, 1) if i < 3 else (1, 0, 0)
            for way in (-1, 1):
                quad([(x0, ys[k], z + z0), (x1, ys[k], z + z1), (x3, ys[k + 1], z + z3), (x2, ys[k + 1], z + z2)], tuple(way * v for v in out),
                     'dp_towel', shade, tile=0.25)

# ------------------------------------------------------------------------------------------------------------- the showers
plane(0, HX1 - 0.02, -3.9, 0.3, D, D + 2.35, -1, 'dp_blue', colour=WHITE, solid=False, tile=0.6)
flat(HX1 - 0.9, HX1 - 0.04, -3.9, 0.3, D + 0.008, 'dp_blue', colour=(160, 176, 186), tile=0.6, solid=False)
flat(HX1 - 1.0, HX1 - 0.9, -3.9, 0.3, D + 0.012, 'dp_iron', colour=(90, 90, 92), solid=False)
for i, y in enumerate((-3.3, -2.25, -1.2, -0.15)):
    rod((HX1 - 0.05, y, D + 0.9), (HX1 - 0.05, y, D + 2.15), 0.022, 'dp_steel', CHROME, sides=6, caps=False)
    rod((HX1 - 0.05, y, D + 2.15), (HX1 - 0.32, y, D + 2.12), 0.022, 'dp_steel', CHROME, sides=6, caps=False)
    rod((HX1 - 0.32, y, D + 2.12), (HX1 - 0.36, y, D + 2.02), 0.02, 'dp_steel', CHROME, sides=8, end_radius=0.08)
    rod((HX1 - 0.03, y, D + 1.15), (HX1 - 0.12, y, D + 1.15), 0.05, 'dp_steel', CHROME, sides=8)
    box((HX1 - 0.16, y - 0.07, D + 1.14), (HX1 - 0.11, y + 0.07, D + 1.165), 'dp_steel', (200, 60, 50) if i % 2 else (60, 90, 190))
    if i < 3:
        box((HX1 - 0.75, y + 0.5, D + 0.1), (HX1 - 0.03, y + 0.55, D + 1.9), 'dp_blue', DADO, tile=0.6)
        m.solid((HX1 - 0.75, y + 0.5, D), (HX1 - 0.03, y + 0.55, D + 1.9))

def bag(x, y, z, colour):
    """A sports bag of 0.52 m that lies along x, its bottom at z."""
    rod((x - 0.26, y, z + 0.13), (x + 0.26, y, z + 0.13), 0.13, 'dp_plaster', colour, sides=10)
    m.solid((x - 0.26, y - 0.13, z), (x + 0.26, y + 0.13, z + 0.26))
    strap = [(x - 0.14, y, z + 0.25), (x - 0.08, y, z + 0.37), (x + 0.08, y, z + 0.37), (x + 0.14, y, z + 0.25)]
    for start, end in zip(strap, strap[1:]):
        rod(start, end, 0.012, 'dp_plaster', (40, 38, 36), sides=4)


# A long bench on the north deck, east of the stair, with bags and boards.
box((22.6, 11.45, D + 0.42), (25.2, 11.85, D + 0.47), 'dp_ply', PLY)
for x in (22.75, 23.9, 24.98):
    box((x, 11.5, D), (x + 0.07, 11.8, D + 0.42), 'dp_iron', IRON)
m.solid((22.6, 11.45, D), (25.2, 11.85, D + 0.47))


def skateboard(x, y, z, along, colour, lean=None):
    """A board of 80 cm with four wheels. lean: the wall it leans on, as y; else it lies flat."""
    if lean is None:
        hx, hy = (0.4, 0.1) if along == 0 else (0.1, 0.4)
        box((x - hx, y - hy, z + 0.07), (x + hx, y + hy, z + 0.09), 'dp_ply', colour)
        flat(x - hx + 0.03, x + hx - 0.03, y - hy + 0.01, y + hy - 0.01, z + 0.093, 'dp_iron', colour=(48, 46, 46), solid=False)
        for i in (-1, 1):
            for j in (-1, 1):
                dx, dy = (0.27 * i, 0.08 * j) if along == 0 else (0.08 * j, 0.27 * i)
                axle = (0, 0.035, 0) if along == 0 else (0.035, 0, 0)
                rod((x + dx - axle[0] / 2, y + dy - axle[1] / 2, z + 0.03), (x + dx + axle[0] / 2, y + dy + axle[1] / 2, z + 0.03),
                    0.03, 'dp_plaster', (240, 236, 220), sides=6)
    else:
        top, bottom = np.array((x, lean - 0.05, z + 0.76)), np.array((x, lean - 0.24, z + 0.02))
        side = np.array((0.1, 0, 0))
        corners = [bottom - side, bottom + side, top + side, top - side]
        quad(corners, (0, -1, 0.3), 'dp_dark', colour)
        quad(corners, (0, 1, -0.3), 'dp_ply', PLY)
        for t in (0.18, 0.82):
            mid = bottom + (top - bottom) * t + (0, -0.045, 0.012)
            for i in (-1, 1):
                rod(mid + (0.05 * i, 0, 0), mid + (0.1 * i, 0, 0), 0.03, 'dp_plaster', (240, 236, 220), sides=6)


m.solid((21.55, HY1 - 0.3, D), (22.25, HY1, D + 0.76))
skateboard(21.7, 0, D, 0, (206, 90, 60), lean=HY1)
skateboard(22.1, 0, D, 0, (80, 140, 190), lean=HY1)
skateboard(16.4, 0.9, floor_of_pool(0.9), 1, (232, 196, 70))
for x, colour in ((23.2, (70, 96, 60)), (24.6, (150, 60, 50))):                # two bags on the bench
    bag(x, 11.65, D + 0.47, colour)

# ------------------------------------------------------------------------------------------------------------- broken tiles
# Single tiles that broke or fell out, each with its own shape and angle: (x, y, size, degrees).
def broken(x, y, size, degrees, height):
    shape = ((-0.5, -0.45), (0.5, -0.3), (0.2, 0.15), (0.3, 0.5), (-0.35, 0.3))
    turn = math.radians(degrees)
    c, s_ = math.cos(turn), math.sin(turn)
    points = [(x + size * (c * u - s_ * v), y + size * (s_ * u + c * v)) for u, v in shape[:3 if degrees % 3 == 0 else 5]]
    quad([(u, v, height(v) + 0.004) for u, v in points], (0, 0, 1), 'dp_concrete', (150, 142, 128), tile=0.4)


for x, y, size, degrees in ((10.6, 7.9, 0.26, 20), (9.6, 2.1, 0.17, 135), (13.4, -2.3, 0.3, 250), (15.4, -3.4, 0.14, 75),
                            (22.9, -2.2, 0.22, 190), (24.4, 3.1, 0.13, 310), (23.0, 10.4, 0.28, 48), (14.0, 10.9, 0.18, 165),
                            (25.6, 7.6, 0.2, 100)):
    broken(x, y, size, degrees, lambda v: D)
for x, y, size, degrees in ((14.6, 0.7, 0.24, 30), (21.2, -0.4, 0.3, 205), (19.4, 1.3, 0.13, 96), (16.6, 6.9, 0.2, 285),
                            (21.0, 7.8, 0.16, 12), (14.3, 3.4, 0.15, 222)):
    broken(x, y, size, degrees, floor_of_pool)

# ------------------------------------------------------------------------------------------------------------- left in the north corners
# The drum with the lane rope, its floats in three colours.
for i in range(8):
    x = 9.75 + 0.09 * i
    rod((x, 11.45, D + 0.48), (x + 0.09, 11.45, D + 0.48), 0.3 if i % 2 else 0.28, 'dp_plaster',
        ((236, 236, 228), (58, 92, 160), (236, 236, 228), (190, 60, 50))[i % 4], sides=12)
for x in (9.71, 10.47):
    rod((x, 11.45, D + 0.48), (x + 0.04, 11.45, D + 0.48), 0.43, 'dp_ply', PLY, sides=14)
    for y in (11.15, 11.75):
        rod((x + 0.02, y, D), (x + 0.02, 11.45, D + 0.48), 0.028, 'dp_iron', IRON, sides=5)
rod((10.4, 11.2, D + 0.5), (10.9, 10.95, D + 0.02), 0.05, 'dp_plaster', (58, 92, 160), sides=8)     # its loose end
m.solid((9.7, 11.02, D), (10.52, 11.9, D + 0.92))
# A stack of kickboards, and one that fell off.
for i in range(7):
    x, y = 11.45 + (0.0, 0.03, -0.02, 0.01, -0.03, 0.02, 0.0)[i], 11.38 + (0.0, -0.02, 0.02, 0.03, 0.0, -0.03, 0.01)[i]
    box((x, y, D + 0.055 * i), (x + 0.34, y + 0.5, D + 0.055 * i + 0.048), 'dp_plaster', ((64, 124, 190), (232, 188, 60), (214, 84, 64))[i % 3])
quad([(11.95, 11.3, D + 0.012), (12.27, 11.22, D + 0.012), (12.39, 11.68, D + 0.012), (12.07, 11.76, D + 0.012)], (0, 0, 1), 'dp_plaster',
     (232, 188, 60))
m.solid((11.42, 11.35, D), (11.82, 11.91, D + 0.39))
# The mop in its bucket, against the wall.
rod((12.95, 11.7, D + 0.005), (12.95, 11.7, D + 0.02), 0.14, 'dp_iron', (120, 130, 140), sides=12)
rod((12.95, 11.7, D + 0.01), (12.95, 11.7, D + 0.3), 0.14, 'dp_iron', (150, 164, 176), sides=12, end_radius=0.18, inside=True, caps=False)
rod((12.95, 11.7, D + 0.08), (13.2, 11.98, D + 1.35), 0.018, 'dp_ply', PLY, sides=6)
for i in range(10):
    angle = math.radians(36 * i)
    rod((12.96, 11.71, D + 0.34), (12.95 + 0.17 * math.cos(angle), 11.7 + 0.17 * math.sin(angle), D + 0.24), 0.02, 'dp_plaster',
        (170, 166, 152), sides=4)
m.solid((12.77, 11.52, D), (13.13, 11.88, D + 0.34))
# The first aid box on the wall.
box((13.55, HY1 - 0.14, D + 1.15), (14.05, HY1, D + 1.55), 'dp_plaster', (240, 240, 232))
for half_x, half_z in ((0.11, 0.035), (0.035, 0.11)):
    y = HY1 - 0.141 - half_x * 0.01
    quad([(13.8 - half_x, y, D + 1.35 - half_z), (13.8 + half_x, y, D + 1.35 - half_z), (13.8 + half_x, y, D + 1.35 + half_z),
          (13.8 - half_x, y, D + 1.35 + half_z)], (0, -1, 0), 'dp_plaster', (196, 40, 36))


bag(26.3, 11.55, D, (52, 64, 110))
bag(26.25, 10.85, D, (178, 140, 60))

# ------------------------------------------------------------------------------------------------------------- the lifeguard's chair
LGX, LGY, SEAT = 23.45, 8.0, D + 1.4
for dx in (-1, 1):
    for dy in (-1, 1):
        rod((LGX + 0.46 * dx, LGY + 0.4 * dy, D), (LGX + 0.26 * dx, LGY + 0.26 * dy, SEAT), 0.035, 'dp_ply', (244, 240, 226), sides=6)
    rod((LGX + 0.4 * dx, LGY - 0.36, D + 0.45), (LGX + 0.4 * dx, LGY + 0.36, D + 0.45), 0.025, 'dp_ply', (244, 240, 226), sides=5)
box((LGX - 0.3, LGY - 0.3, SEAT - 0.05), (LGX + 0.26, LGY + 0.3, SEAT), 'dp_ply', (214, 74, 60))
box((LGX + 0.24, LGY - 0.3, SEAT), (LGX + 0.3, LGY + 0.3, SEAT + 0.6), 'dp_ply', (214, 74, 60))
for k in range(4):                                    # the rungs on the side away from the pool
    t = 0.2 + 0.2 * k
    x, half = LGX + 0.46 - 0.2 * t, 0.4 - 0.14 * t
    rod((x, LGY - half, D + 1.4 * t), (x, LGY + half, D + 1.4 * t), 0.022, 'dp_ply', (244, 240, 226), sides=5)
for dy in (-1, 1):                                    # arms
    box((LGX - 0.28, LGY + 0.3 * dy - 0.05, SEAT + 0.24), (LGX + 0.28, LGY + 0.3 * dy + 0.05, SEAT + 0.28), 'dp_ply', (244, 240, 226))
    rod((LGX - 0.24, LGY + 0.28 * dy, SEAT), (LGX - 0.24, LGY + 0.3 * dy, SEAT + 0.24), 0.022, 'dp_ply', (244, 240, 226), sides=5)
box((LGX - 0.14, LGY + 0.3, SEAT + 0.12), (LGX + 0.14, LGY + 0.84, SEAT + 0.15), 'dp_dark', (190, 160, 120))  # the shelf of the radio
m.solid((LGX - 0.4, LGY - 0.35, D), (LGX + 0.4, LGY + 0.35, SEAT))
radio = p.add(2102, (LGX, LGY + 0.66, SEAT + 0.15))
radio.rows = sets.turn(-90) @ B.rows

# ------------------------------------------------------------------------------------------------------------- the west deck
# The sofa that somebody dragged in. It looks east at the pool.
sofa = p.add(1728, (10.75, 3.0, D))
sofa.rows = sets.turn(90) @ B.rows
flat(9.6, 13.0, 2.2, 6.0, D + 0.008, 'dp_concrete', colour=(150, 84, 66), tile=1.5, solid=False)
flat(9.85, 12.75, 2.45, 5.75, D + 0.014, 'dp_concrete', colour=(176, 124, 92), tile=1.5, solid=False)
# A crate before it, with cans.
box((11.75, 3.5, D), (12.25, 4.5, D + 0.36), 'dp_ply', (190, 150, 104), solid=True, tile=0.5)
for x, y in ((11.88, 3.7), (12.08, 3.82), (11.95, 4.3)):
    p.add(2601, (x, y, D + 0.46))
box((11.86, 3.98, D + 0.36), (12.14, 4.22, D + 0.372), 'dp_plaster', (236, 230, 210))     # a comic face down

# The table with the drinks, the sandwiches and the honesty box, against the west wall.
TX0, TX1, TY0, TY1, TZ = HX0 + 0.04, HX0 + 0.9, 8.9, 10.9, D + 0.76
box((TX0, TY0, TZ - 0.04), (TX1, TY1, TZ), 'dp_ply', PLY)
for x in (TX0 + 0.06, TX1 - 0.1):
    for y in (TY0 + 0.06, TY1 - 0.1):
        box((x, y, D), (x + 0.05, y + 0.05, TZ - 0.04), 'dp_steel', (120, 124, 130))
m.solid((TX0, TY0, D), (TX1, TY1, TZ))
m.solid((TX0 + 0.1, TY0 + 0.1, TZ), (TX0 + 0.66, TY0 + 0.66, TZ + 0.29))
for k, (x, y) in enumerate(((0.2, 0.2), (0.34, 0.26), (0.18, 0.4), (0.33, 0.46), (0.22, 0.6), (0.42, 0.58))):
    rod((TX0 + x, TY0 + y, TZ), (TX0 + x, TY0 + y, TZ + 0.12), 0.033, 'dp_steel',
        ((200, 70, 56), (90, 150, 80), (230, 180, 60))[k % 3], sides=8)
for x, y in ((0.55, 0.35), (0.6, 0.55)):                 # bottles
    rod((TX0 + x, TY0 + y, TZ), (TX0 + x, TY0 + y, TZ + 0.19), 0.038, 'dp_steel', (90, 130, 90), sides=8)
    rod((TX0 + x, TY0 + y, TZ + 0.19), (TX0 + x, TY0 + y, TZ + 0.29), 0.038, 'dp_steel', (90, 130, 90), sides=8, end_radius=0.014)
box((TX0 + 0.14, TY0 + 1.05, TZ), (TX0 + 0.72, TY0 + 1.6, TZ + 0.015), 'dp_steel', (170, 176, 182))       # a tray
for k in range(6):                                                                                    # sandwiches in wax paper
    x, y = TX0 + 0.19 + 0.18 * (k % 3), TY0 + 1.1 + 0.25 * (k // 3)
    corners = [(x, y, TZ + 0.015), (x + 0.15, y, TZ + 0.015), (x, y + 0.2, TZ + 0.015)]
    top = [(a, b, TZ + 0.075) for a, b, _ in corners]
    quad(top, (0, 0, 1), 'dp_plaster', (240, 236, 218))
    for i in range(3):
        a, b = corners[i], corners[(i + 1) % 3]
        c, e = top[(i + 1) % 3], top[i]
        normal = np.cross(np.subtract(b, a), (0, 0, 1))
        quad([a, b, c, e], normal, 'dp_plaster', ((214, 170, 100), (196, 150, 84), (222, 184, 116))[i])
rod((TX0 + 0.3, TY1 - 0.2, TZ), (TX0 + 0.3, TY1 - 0.2, TZ + 0.17), 0.085, 'dp_steel', (150, 60, 52), sides=10)   # the tin
box((TX0 + 0.27, TY1 - 0.245, TZ + 0.171), (TX0 + 0.33, TY1 - 0.155, TZ + 0.175), 'dp_iron', (30, 28, 26))        # its slot
im = Image.new('RGB', (256, 192), (222, 196, 146))
d = ImageDraw.Draw(im)
for i, (line, size) in enumerate((('DRINKS 50¢', 46), ('SANDWICHES FREE', 26), ('honesty box. be honest.', 22))):
    centred(d, (128, 44 + 54 * i), line, font('comicbd', size), (30, 26, 22), 236)
p.texture('dp_honesty', im.resize((256, 256), Image.LANCZOS))
picture_on(0, HX0, TY0 + 1.0, TZ + 0.5, 0.7, 0.52, 1, 'dp_honesty')

# Ramps of plywood: a curved one against the far wall, and a low kicker on the west deck.
QX0, QX1, QR, QH = 9.4, 12.4, 1.5, 0.85
top_angle = math.acos(1 - QH / QR)
foot = HY0 + 0.45 + QR * math.sin(top_angle)
curve = [(foot - QR * math.sin(t), D + QR * (1 - math.cos(t))) for t in np.linspace(0, top_angle, 6)]
for (ya, za), (yb, zb) in zip(curve, curve[1:]):
    quad([(QX0, ya, za + 0.008), (QX1, ya, za + 0.008), (QX1, yb, zb + 0.008), (QX0, yb, zb + 0.008)], (0, zb - za, ya - yb), 'dp_ply', PLY,
         tile=1.2, solid=True)
    for x, n in ((QX0, -1), (QX1, 1)):
        quad([(x, ya, D), (x, yb, D), (x, yb, zb + 0.008), (x, ya, za + 0.008)], (n, 0, 0), 'dp_ply', (170, 134, 92), tile=1.2, solid=True)
flat(QX0, QX1, HY0, HY0 + 0.45, D + QH + 0.008, 'dp_ply', colour=(214, 180, 130), tile=1.2)
for x, n in ((QX0, -1), (QX1, 1)):
    plane(0, x, HY0, HY0 + 0.45, D, D + QH + 0.008, n, 'dp_ply', colour=(170, 134, 92))
rod((QX0, HY0 + 0.47, D + QH + 0.01), (QX1, HY0 + 0.47, D + QH + 0.01), 0.03, 'dp_steel', CHROME, sides=8)
KX0, KX1 = 10.0, 11.3
quad([(KX0, -0.3, D + 0.008), (KX1, -0.3, D + 0.008), (KX1, 0.9, D + 0.36), (KX0, 0.9, D + 0.36)], (0, -0.29, 1), 'dp_ply', PLY, solid=True)
quad([(KX0, 0.9, D), (KX1, 0.9, D), (KX1, 0.9, D + 0.36), (KX0, 0.9, D + 0.36)], (0, 1, 0), 'dp_ply', (150, 118, 80), solid=True)
for x, n in ((KX0, -1), (KX1, 1)):
    quad([(x, -0.3, D), (x, 0.9, D), (x, 0.9, D + 0.36)], (n, 0, 0), 'dp_ply', (170, 134, 92), solid=True)

S.mesh.make()
PS.mesh.make(glass=True)

# ------------------------------------------------------------------------------------------------------------- the zone, music, people
a, b = W(HX0 - 0.2, HY0 - 0.2, F - 1), W(HX1 + 0.2, VY1 + 0.15, C + 0.4)
p.ini = '''[Indoor.DrainedPoolLV]
; a warehouse block that never had an enex
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
NameText=Whitewood Plunge
Sky=4
''' % (*a, *b)

# An occluder of the game stands in the hall and would hide the room.
p.map_lines.append('NoOccluder=1144.47, 2008.06, -0.199102')
music.add(p, 'radio', (LGX - 0.15, LGY + 0.66, SEAT + 0.3), 'Playback FM', hours=(11, 23), volume=0.35, reach=18,
          doors=[(MID, 16.9, F)])
p.opening((DOOR_X[0], VY1, F), (DOOR_X[1], 17.7, DOOR_TOP))

h = life.Home(p)
for name, x, y, z in (
        ('street', MID, 27.0, F - 0.05), ('yard', MID, 21.0, F - 0.05), ('door', MID, 17.9, F - 0.02), ('lobby', MID, 15.6, F), ('foot', MID, STAIR_FOOT_Y + 0.45, F),
        ('top', MID, HY1 - 0.35, D), ('nwest', 12.0, 10.9, D), ('west', 12.4, 7.2, D), ('steps_top', 15.4, 10.5, D),
        ('steps_foot', 15.4, 7.8, SHALLOW), ('shallow', 14.9, 6.4, SHALLOW), ('sofa_n', 12.75, 5.6, D), ('east', 23.9, 10.3, D),
        ('chair', 22.75, 9.2, D)):
    h.point(name, x, y, z)
h.link('street', 'yard', 'door', 'lobby', 'foot', 'top', 'steps_top', 'nwest', 'west', 'sofa_n')
h.link('steps_top', 'steps_foot', 'shallow')
h.link('top', 'east', 'chair')
SOFA_SEAT = 0.45
h.spot('rim', 'shallow', (PX0 + 0.04, 6.4), (1, 0), 'sit', SHALLOW, up=D - SHALLOW - 0.34)
h.spot('rim_eat', 'shallow', (PX0 + 0.04, 6.4), (1, 0), 'eat', SHALLOW, up=D - SHALLOW - 0.34)
h.spot('sofa', 'sofa_n', (11.05, 4.55), (1, 0), 'lounge', D, up=SOFA_SEAT - 0.50)
h.spot('lifeguard', 'chair', (LGX - 0.02, LGY), (-1, 0), 'at_table', D, up=SEAT - D - 0.37)
h.spot('gran', 'west', (12.5, 7.6), (0.6, -1), 'talk', D)
h.spot('at_tins', 'nwest', (10.35, 9.9), (-1, 0), 'stand', D)
h.spot('look_down', 'sofa_n', (12.85, 6.9), (1, -0.4), 'look', D)
h.away(MID - 14.0, 27.0, F - 0.05)
h.away(MID + 14.0, 27.0, F - 0.05)
h.away_during('INTRO2')
h.person(41, 'woman', {11: 'rim_eat', 14: 'rim', 22: 'out'})
h.person(99, 'man', {10: 'sofa', 16: 'look_down', 19: 'sofa', 23: 'out'})
h.person(19, 'man', {11: 'lifeguard', 23: 'out'})
h.person(39, 'woman', {11: 'at_tins', 12: 'gran', 15: 'out'})

# ------------------------------------------------------------------------------------------------------------- what must work
p.street = W(MID, 19.0, F + 0.2)
stairs.add(p, (MID, STAIR_FOOT_Y + 0.3, F), (MID, HY1, D), STAIR_X[1] - STAIR_X[0], 9)
stairs.add(p, ((STEPS_X[0] + STEPS_X[1]) / 2, STEPS_Y[0] - 0.3, SHALLOW), ((STEPS_X[0] + STEPS_X[1]) / 2, PY1, D), STEPS_X[1] - STEPS_X[0], 5)
p.goals = {name: W(x, y, z + 0.1) for name, (x, y, z) in {
    'inside the door': (MID, 16.0, F), 'at the records': (15.6, 14.6, F), 'at the ticket window': (20.2, 14.65, F),
    'top of the stair': (MID, 11.3, D), 'at the drinks': (10.4, 9.9, D), 'at the sofa': (12.6, 4.0, D), 'at the far ramp': (11.0, -1.8, D),
    'behind the diving board': (15.8, -3.2, D), 'at the showers': (25.2, -2.0, D), 'at the cabins': (24.5, 3.6, D),
    'at the lifeguard chair': (22.8, 9.2, D), 'at the bench': (23.8, 10.9, D), 'shallow end': (19.0, 7.5, SHALLOW),
    'deep end': (MID, 0.3, F), 'foot of the pool steps': (15.4, 7.9, SHALLOW)}.items()}
EYES = [W(x, y, z + 1.65) for x, y, z in (
    (MID, 16.2, F), (15.8, 13.2, F), (20.0, 13.5, F), (MID, 11.2, D), (11.0, 10.8, D), (10.5, 6.0, D), (11.0, -2.0, D), (16.0, -3.3, D),
    (21.0, -3.3, D), (25.0, -2.0, D), (23.8, 4.0, D), (25.5, 10.0, D), (MID, 0.3, F), (15.0, 7.0, SHALLOW), (20.5, 4.0, F + 0.4))]
DOORS = ('ar_door_shop',)

VIEWS = {   # name: (eye, target) in the frame of the building
    'street': ((MID + 7, 33.0, F + 3.4), (MID - 1, 17.0, F + 1.8)),
    'door': ((MID, 19.6, F + 1.7), (MID, 12.0, F + 1.9)),
    'lobby': ((19.8, 16.4, F + 1.7), (14.8, 13.8, F + 1.6)),
    'tickets': ((16.2, 16.2, F + 1.7), (22.0, 14.3, F + 1.4)),
    'arrive': ((MID, 11.6, D + 1.7), (MID, 0.0, D - 0.2)),
    'from_sw': ((9.4, -1.0, D + 2.9), (20.0, 7.0, D - 0.9)),
    'from_ne': ((26.0, 11.2, D + 2.7), (14.0, 1.0, D - 0.9)),
    'deep': ((20.0, 6.5, D + 1.5), (15.0, -1.0, F + 0.2)),
    'in_pool': ((19.5, 0.0, F + 1.6), (15.0, 9.0, F + 1.0)),
    'west': ((15.5, -1.5, D + 2.0), (9.4, 6.5, D + 0.4)),
    'sofa': ((9.4, 7.8, D + 1.9), (12.5, 3.5, D + 0.3)),
    'drinks': ((11.6, 8.3, D + 1.7), (9.0, 10.4, D + 0.7)),
    'east': ((19.0, -2.0, D + 2.2), (26.5, 5.0, D + 0.8)),
    'showers': ((22.8, 1.4, D + 1.8), (26.8, -2.6, D + 1.1)),
    'chair': ((19.8, 6.0, D + 1.6), (23.6, 8.2, D + 1.2)),
    'south': ((MID + 2.0, 8.0, D + 2.2), (MID, -4.0, D + 1.8)),
    'north': ((MID - 2.0, -1.0, D + 2.2), (MID + 1.0, 12.0, D + 1.0)),
    'ramp': ((13.5, 0.6, D + 1.7), (10.0, -3.6, D + 0.3)),
}


def floor_everywhere():
    """Every point of the plan has a floor that we see and one that carries. kit/looks.py looks for the floor at the height of the deck
    only, so it cannot do this for the pool and the lobby."""
    xs, ys = np.arange(HX0 + 0.05, HX1, 0.1), np.arange(HY0 + 0.05, 17.6, 0.1)
    grid = np.stack(np.meshgrid(xs, ys, indexing='ij'), -1)
    inside = (grid[..., 1] < HY1) | ((grid[..., 0] > VX0) & (grid[..., 0] < VX1) & (grid[..., 1] < VY1)) \
        | ((grid[..., 0] > DOOR_X[0]) & (grid[..., 0] < DOOR_X[1]))
    things = [t for t in p.room if t not in FRONT_DOORS]
    out = []
    for what, triangles in (('carries', [t.solid() for t in things]), ('is visible', [t.world(q.v)[q.t] for t in things for q in t.parts])):
        tri = np.vstack([x for x in triangles if len(x)]) - B.position
        covered = np.zeros(grid.shape[:2], bool)
        for a, b, c in tri[(tri[:, :, 2].min(1) > F - 0.1) & (tri[:, :, 2].max(1) < D + 1.6)]:
            e1, e2 = b[:2] - a[:2], c[:2] - a[:2]
            det = e1[0] * e2[1] - e1[1] * e2[0]
            if abs(det) < 1e-9:
                continue
            i0, i1 = np.searchsorted(xs, (min(a[0], b[0], c[0]) - 0.01, max(a[0], b[0], c[0]) + 0.01))
            j0, j1 = np.searchsorted(ys, (min(a[1], b[1], c[1]) - 0.01, max(a[1], b[1], c[1]) + 0.01))
            r = grid[i0:i1, j0:j1] - a[:2]
            u, v = (r[..., 0] * e2[1] - r[..., 1] * e2[0]) / det, (e1[0] * r[..., 1] - e1[1] * r[..., 0]) / det
            covered[i0:i1, j0:j1] |= (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
        missing = inside & ~covered
        if missing.any():
            out.append('floor: %.2f m2 without a floor that %s, for example at %s' % (missing.sum() * 0.01, what, grid[missing][0].round(2)))
    return out


HOLES = ('the floor there is below the deck: the drained pool or the lobby. floor_everywhere() of this file finds a floor at every '
         'point of the plan')
for words in ('floor: a hole of', 'floor: people fall through a hole of', 'sill: no floor or ground is visible'):
    p.explain(words, HOLES)


def picture(name, size=(800, 500)):
    return scene.picture(p.things(), W(*VIEWS[name][0]), W(*VIEWS[name][1]), size, 80)


def contact(images, columns=2):
    w_, h_ = images[0].size
    out = Image.new('RGB', (w_ * columns, h_ * ((len(images) + columns - 1) // columns)))
    for i, im in enumerate(images):
        out.paste(im, (w_ * (i % columns), h_ * (i // columns)))
    return out


def plans(folder):
    """Each floor from straight above, with the way of the doors."""
    images = [scene.picture(p.things(), W(MID, 6.3, D + 30), W(MID, 6.35, D), (1600, 1600), 42, cut=W(0, 0, D + 2.05)[2], swings=p)]
    images.append(scene.picture(p.things(), W(MID, 14.6, F + 9), W(MID, 14.61, F), (1600, 900), 50, cut=W(0, 0, F + 1.55)[2], swings=p))
    sheet = Image.new('RGB', (1600, 2500))
    sheet.paste(images[0], (0, 0))
    sheet.paste(images[1], (0, 1600))
    sheet.save(os.path.join(folder, 'plan.png'))


if __name__ == '__main__':
    wanted = [a for a in sys.argv[1:] if a in VIEWS]
    if wanted or 'plan' in sys.argv[1:]:
        tmp = os.path.join(p.save(), 'tmp')
        os.makedirs(tmp, exist_ok=True)
        for name in wanted:
            picture(name, (1600, 1000)).save(os.path.join(tmp, name + '.png'))
        if 'plan' in sys.argv[1:]:
            plans(p.save())
    else:
        problems = sets.clashes(p) + p.check(EYES, DOORS) + floor_everywhere()
        print('\n'.join(problems) or 'every check passed')
        folder = p.save()
        print(folder, 'models used:', p.used)
        contact([picture(n) for n in ('arrive', 'from_sw', 'from_ne', 'lobby', 'deep', 'street')]).save(os.path.join(folder, 'progress.png'))
        plans(folder)
