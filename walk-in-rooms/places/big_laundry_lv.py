"""Billow Linen Service: the laundry that washes the sheets of the big hotels of Las Venturas, day and night, in the flat white
warehouse vgsewrehse02 in the industrial south-east of the city.

The building is 40 x 32.5 m and nobody could ever enter it. We use the front of it. Inside, in the frame of the building (the
front with the two gates is at +x, world south):

    goods in        behind the gate that is rolled half up: the scale and the carts of dirty bags, which leave on the overhead rail
    washers         four drum washers along the back wall; one turns. Steam pipes above, floor drains before them
    ironer          the long roller iron in the middle, with a sheet on its way through
    towels          four mountains, one colour for each hotel
    folding         the table with four stools
    canteen, office the two windows at the front. The office looks over the hall through glass
    boiler room     behind the washers, with a double door to the yard

The story, for those who look: among the things found in pockets is a winning sweepstake ticket. Each shift has pinned a note
under it, nobody cashes it, and on the calendar the last day to claim it comes closer."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import life
import moving
import music
import pictures
import scene
import sets
import txd
from place import Place

p = Place('BigLaundryLV', 'vgsewrehse02', (2814, 994), 100400)
B = p.building
rng = random.Random(1992)

# ------------------------------------------------------------------------------------------------------------- the measures
F = -3.32                                   # our floor. The yard outside is at -3.39
FRONT, XI = 19.99, 19.45                    # the outer face of the front wall, and our face of it
XB = 8.0                                    # the back wall of the hall
YS, YN = -15.40, 15.70                      # the two side walls inside
OUT_S, OUT_N = -16.23, 16.25
CL = F + 5.5                                # the ceiling of the hall; the roof is at 3.4
BX, BY, BC = -0.4, -9.0, F + 3.2            # the boiler room: from BX to XB, from YS to BY, its ceiling
SILL, HIGH = -2.266 - F, 1.508               # the windows, from our floor
GATE_IN = (-14.523, -5.75)                  # the gate that stands open
GATE_SHUT = (6.547, 15.008)
OPEN_TOP = F + 3.4                          # it is rolled up to here
DOOR = (-1.234, 2.062)                      # the painted glass door with its side panes
DOOR_TOP = -0.758
WIN_S, WIN_N = (-5.234, -1.766), (2.594, 6.109)
RIBBON = (9.0, 18.516)                        # the part of the long side window that is real
BACK_DOOR = (1.27, 3.11)                    # the two leaves of the door of the boiler room
PAINTED_BACK = (0.0, 4.43)                  # the painted double door that they replace
GATE_X = 19.66                              # the plane of the painted gates and windows

# ------------------------------------------------------------------------------------------------------------- textures
for name, archive, texture in (
        ('bl_conc', 'int_kbsgarage3', 'bow_abattoir_conc2'), ('bl_wall', 'genintwarehsint3', 'lightwallba256'),
        ('bl_ceil', 'genintwarehsint3', 'sjmlawarwall5'), ('bl_plate', 'genintwarehsint3', 'metpat64'),
        ('bl_steel', 'cj_office', 'chromepipe2_64hv'), ('bl_wood', 'cj_kitchen', 'cj_wood1'),
        ('bl_gate', 'vgsewrehse', 'loadingdoorclean'), ('bl_lamp', 'int_policea03a', 'striplight1'),
        ('bl_paint', 'genintint711_1', 'cj_white_wall2')):
    p.texture(name, like=(archive, texture))
p.texture('bl_plain', Image.new('RGB', (8, 8), (236, 236, 236)), plain=True)
fabric = np.asarray(txd.decode(txd.find('cj_office', 'blue_fabric')).convert('L'), float)
p.texture('bl_cloth', Image.fromarray(np.clip(fabric * 215 / fabric.mean(), 0, 255).astype(np.uint8)).convert('RGB').resize((64, 64)), plain=True)
# A pile of folded towels from the side: one fold after the other, to colour with the colour of its hotel.
folds = Image.new('RGB', (64, 64), (228, 228, 228))
d = ImageDraw.Draw(folds)
for y in range(0, 64, 13):
    d.rectangle((0, y, 63, y + 2), fill=(150, 150, 150))
    d.rectangle((0, y + 3, 63, y + 5), fill=(250, 250, 250))
for x in range(0, 64, 3):
    for y in range(6, 64, 13):
        d.point((x, y + rng.randrange(5)), fill=(196, 196, 196))
p.texture('bl_folds', folds, plain=True)
# The dial of the gauge at the boiler, in pounds, with the red part at the top of its range.
dial = Image.new('RGB', (128, 128), (238, 236, 226))
d = ImageDraw.Draw(dial)
d.arc((14, 14, 114, 114), -15, 45, (200, 40, 30), 9)
for i in range(21):
    a = math.radians(135 + 13.5 * i)
    inner = 38 if i % 5 == 0 else 44
    d.line((64 + inner * math.cos(a), 64 + inner * math.sin(a), 64 + 50 * math.cos(a), 64 + 50 * math.sin(a)), (30, 30, 30), 3 if i % 5 == 0 else 1)
for i, number in enumerate(('0', '50', '100', '150', '200')):
    a = math.radians(135 + 67.5 * i)
    d.text((64 + 26 * math.cos(a), 64 + 26 * math.sin(a)), number, (20, 20, 20), ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 14), 'mm')
d.text((64, 100), 'PSI', (20, 20, 20), ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 15), 'mm')
p.texture('bl_dial', dial, plain=True)

INK, PAPER, BLUE_INK = (34, 30, 28), (238, 234, 216), (30, 44, 110)
NAVY, CREAM = (30, 52, 92), (240, 232, 208)
HOTELS = (('SILVER HERON', (92, 146, 206)), ('PALM REGENT', (78, 156, 100)), ('THE ROSEWATER', (222, 124, 146)),
          ('DUNES ROYALE', (226, 170, 58)))


def font(name, size):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def centred(d, at, text, face, size, fill, width):
    f = font(face, size)
    while d.textlength(text, font=f) > width:
        size -= 2
        f = font(face, size)
    d.text(at, text, font=f, fill=fill, anchor='mm')


# All signs and papers share two pictures of 1024 x 1024, so that they cost two draw calls. Each is drawn large and then made
# smaller into its place. name -> its texture and its place in it.
sheets = [Image.new('RGB', (1024, 1024), PAPER) for _ in range(2)]
PLACES = {'name': (0, 0, 0, 1024, 224), 'ticket': (0, 0, 224, 480, 240), 'note_a': (0, 480, 224, 176, 220), 'note_b': (0, 656, 224, 176, 220),
          'note_c': (0, 832, 224, 176, 220), 'cal': (0, 0, 464, 384, 384), 'clock': (0, 384, 464, 384, 384), 'shifts': (0, 768, 464, 256, 224),
          'photo': (1, 0, 0, 1024, 512), 'board': (1, 0, 512, 384, 384), 'teeth': (1, 384, 512, 320, 136), 'found': (1, 384, 648, 512, 64),
          'rail': (1, 704, 512, 256, 64), 'steam': (1, 704, 576, 256, 64), 'office': (1, 384, 712, 256, 64), 'hotel0': (1, 0, 896, 256, 64),
          'hotel1': (1, 256, 896, 256, 64), 'hotel2': (1, 512, 896, 256, 64), 'hotel3': (1, 768, 896, 256, 64),
          'staff': (0, 768, 704, 256, 64)}
BOXES = {name: (x / 1024, y / 1024, (x + w) / 1024, (y + h) / 1024) for name, (_, x, y, w, h) in PLACES.items()}
TEXTURE = {name: 'bl_signs%d' % n for name, (n, *_) in PLACES.items()}


def put(name, im):
    n, x, y, w, h = PLACES[name]
    sheets[n].paste(im.resize((w, h), Image.LANCZOS), (x, y))


def area(name, w, h, ground):
    im = Image.new('RGB', (w, h), ground)
    return im, ImageDraw.Draw(im), lambda: put(name, im)


def card(name, w, h, ground, lines, border=None):
    """lines: (text, height of its middle, size of the letters, colour, font)."""
    im, d, done = area(name, w, h, ground)
    if border:
        d.rectangle((6, 6, w - 7, h - 7), outline=border, width=6)
    for text, at, size, colour, face in lines:
        centred(d, (w / 2, at), text, face, size, colour, w * 0.9)
    done()


card('name', 2048, 448, NAVY, [('BILLOW LINEN SERVICE', 170, 210, CREAM, 'ariblk'),
                                     ('HOTEL LAUNDRY  -  DAY AND NIGHT  -  SINCE 1968', 350, 88, (232, 196, 90), 'arialbd')], CREAM)
for k, (hotel, colour) in enumerate(HOTELS):
    card('hotel%d' % k, 512, 128, colour, [(hotel, 64, 62, (255, 255, 255), 'ariblk')], (255, 255, 255))
card('found', 1024, 128, PAPER, [('FOUND IN POCKETS AND PILLOWCASES', 64, 60, INK, 'ariblk')], INK)
card('shifts', 512, 448, PAPER, [('SHIFTS', 60, 66, NAVY, 'ariblk'), ('Dot ........ 6 - 18', 160, 48, INK, 'courbd'),
                                            ('Lupe ...... 14 - 2', 225, 48, INK, 'courbd'), ('Augie .... 22 - 10', 290, 48, INK, 'courbd'),
                                            ('The radio stays on.', 385, 52, BLUE_INK, 'Inkfree')], NAVY)
card('rail', 512, 128, (240, 196, 40), [('DO NOT STAND UNDER THE BAGS', 64, 44, INK, 'arialbd')], INK)
card('steam', 512, 128, (170, 40, 30), [('DANGER  -  STEAM', 64, 56, (255, 255, 255), 'ariblk')], (255, 255, 255))
card('staff', 512, 128, (232, 232, 226), [('STAFF ONLY', 64, 64, INK, 'ariblk')], INK)
card('office', 512, 128, NAVY, [('OFFICE', 64, 72, CREAM, 'ariblk')], CREAM)
# The sweepstake ticket, and the notes of the three shifts under it.
im, d, done = area('ticket', 640, 320, (232, 214, 150))
d.rectangle((10, 10, 629, 309), outline=(120, 40, 30), width=8)
centred(d, (320, 62), 'SAN ANDREAS SWEEPSTAKE', 'ariblk', 48, (120, 40, 30), 590)
centred(d, (320, 140), 'No. 0 4 7 1 9 2', 'courbd', 62, INK, 590)
centred(d, (320, 208), 'DRAWN 2 MAY 1992', 'arialbd', 36, INK, 590)
centred(d, (320, 262), 'Claim within 180 days', 'arial', 32, INK, 590)
d.ellipse((440, 96, 610, 186), outline=(200, 30, 20), width=7)
done()
NOTES = (('note_a', ('Grey suit trousers.', 'Heron, room 1412.', 'IT WON. $250,000.', '- Augie')),
         ('note_b', ('Not ours.', 'He will come back', 'for it. - Dot', '')),
         ('note_c', ('He came back.', 'For the tie.', 'Never asked. - L.', '')))
for name, lines in NOTES:
    card(name, 256, 320, (246, 236, 170) if name != 'note_b' else (232, 240, 250),
         [(t, 56 + 68 * k, 36, BLUE_INK, 'Inkfree') for k, t in enumerate(lines) if t])
card('teeth', 448, 192, PAPER, [('Third set from the Heron', 52, 42, BLUE_INK, 'Inkfree'), ('this month. Is nobody', 104, 42, BLUE_INK, 'Inkfree'),
                                            ('eating over there?', 156, 42, BLUE_INK, 'Inkfree')])
# The calendar of the found wall: October 1992, and the last day to claim is ringed.
im, d, done = area('cal', 448, 448, (242, 238, 224))
d.rectangle((0, 0, 447, 90), fill=(150, 40, 34))
centred(d, (224, 46), 'OCTOBER 1992', 'ariblk', 46, (255, 255, 255), 420)
for k in range(31):
    cx, cy = 34 + ((k + 4) % 7) * 62, 130 + ((k + 4) // 7) * 66
    d.text((cx, cy), str(k + 1), font=font('arialbd', 30), fill=INK, anchor='mm')
    if k + 1 < 23:
        d.line((cx - 20, cy + 18, cx + 20, cy - 18), fill=(90, 90, 100), width=3)
    if k + 1 == 29:
        d.ellipse((cx - 30, cy - 28, cx + 30, cy + 28), outline=(200, 30, 20), width=7)
done()
# The clock of the three shifts: a dial of 24 hours with a colour for each shift of eight hours.
im, d, done = area('clock', 512, 512, (242, 240, 230))
for colour, a, b in (((244, 208, 90), 6, 14), ((226, 130, 70), 14, 22), ((90, 108, 168), 22, 30)):
    d.pieslice((20, 20, 492, 492), a * 15 + 90, b * 15 + 90, fill=colour, outline=INK, width=4)
d.ellipse((92, 92, 420, 420), fill=(246, 244, 234), outline=INK, width=4)
for h in range(0, 24, 2):
    a = math.radians(h * 15 + 90)
    d.text((256 + 200 * math.cos(a), 256 + 200 * math.sin(a)), str(h or 24), font=font('ariblk', 30), fill=INK, anchor='mm')
for name, x, y in (('DAY', 176, 200), ('LATE', 290, 160), ('NIGHT', 256, 370)):
    d.text((x, y), name, font=font('arialbd', 28), fill=(90, 90, 90), anchor='mm')
done()
card('board', 448, 448, (214, 204, 170), [('TODAY', 46, 48, INK, 'ariblk'), ('Heron      620 sheets', 130, 34, BLUE_INK, 'Inkfree'),
                                                     ('Regent     410 sheets', 190, 34, BLUE_INK, 'Inkfree'),
                                                     ('Rosewater  380 sheets', 250, 34, BLUE_INK, 'Inkfree'),
                                                     ('Dunes      505 sheets', 310, 34, BLUE_INK, 'Inkfree'),
                                                     ('Truck at six. Sharp.', 390, 38, (150, 30, 20), 'Inkfree')])
put('photo', pictures.photo((1990.0, 1250.0, 45.0), (2190.0, 1420.0, 30.0), (1024, 512), radius=300).convert('RGB'))
for n, im in enumerate(sheets):
    p.texture('bl_signs%d' % n, im)

# ------------------------------------------------------------------------------------------------------------- the mesh
S = sets.Set(p, 'laundry', (0, 0, 0), 270, 0)          # turned like this, a set has the coordinates of the building
m = S.mesh
GM = sets.Set(p, 'panes', (0, 0, 0), 270, 0)
g = GM.mesh
sets.glass(p)
CLEAR = sets.CLEAR_GLASS


def W(x, y, z):
    return p.world((x, y, z))[0]


def collide(points):
    t = [(0, k, k + 1) for k in range(1, len(points) - 1)]
    pts = np.asarray(points, float)
    m.collision.add_faces(pts, t, 4)
    m.collision.add_faces(pts, [q[::-1] for q in t], 4)


def quad(points, normal, texture, colour=(255, 255, 255), tile=1.0, fit=False, uv=None, solid=False, light=None):
    m.face(points, normal, texture, colour, tile=tile, fit=fit, uv=uv, light=light)
    if solid:
        collide(points)


def plane(axis, at, a0, a1, z0, z1, facing, texture, holes=(), tile=2.0, colour=(255, 255, 255), solid=True):
    """An upright wall at `at` of an axis (0 or 1) from a0 to a1 along the other axis, with holes (a0, a1, z0, z1)."""
    along = sorted({a0, a1} | {min(max(h[i], a0), a1) for h in holes for i in (0, 1)})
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
            quad(c, n, texture, colour, tile, solid=solid)


def flat(x0, x1, y0, y1, z, up, texture, tile=2.0, colour=(255, 255, 255), solid=False, step=4.0):
    """A floor (up 1) or a ceiling (up -1), in pieces of at most `step` metres, so that the light has points to work with."""
    for i in np.arange(x0, x1 - 1e-6, step):
        for j in np.arange(y0, y1 - 1e-6, step):
            q = [(i, j, z), (min(i + step, x1), j, z), (min(i + step, x1), min(j + step, y1), z), (i, min(j + step, y1), z)]
            quad(q, (0, 0, up), texture, colour, tile)
            if solid:
                collide(q)


def box(low, high, texture='bl_plain', colour=(255, 255, 255), skip='', solid=False, **options):
    """A box. Its bottom is left out when nobody can see it, because it is close above the floor."""
    if F - 0.05 <= low[2] < F + 1.0 and 'z' not in skip:
        skip += 'z'
    m.box(low, high, texture, colour, skip=skip, solid=solid, **options)


def rod(a, b, radius, texture='bl_steel', colour=(255, 255, 255), sides=6, **options):
    m.rod(a, b, radius, texture, colour, sides=sides, **options)


def block(low, high):
    m.solid(tuple(low), tuple(high))


def sign(axis, at, centre, z, width, height, facing, name, frame=None):
    """A sign or a paper on a wall, readable from the side that it faces."""
    a0, a1 = centre - width / 2, centre + width / 2
    c = np.full((4, 3), at, float)
    right = {(1, -1): 1, (1, 1): -1, (0, -1): -1, (0, 1): 1}[axis, facing]
    left, rightmost = (a0, a1) if right > 0 else (a1, a0)
    c[:, 1 - axis] = [left, rightmost, rightmost, left]
    c[:, 2] = [z - height / 2, z - height / 2, z + height / 2, z + height / 2]
    u0, v0, u1, v1 = BOXES[name]
    n = np.zeros(3)
    n[axis] = facing
    m.face([tuple(q) for q in c], n, TEXTURE[name], uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=1.0)
    if frame:
        e = 0.03
        for x0, x1, t0, t1 in ((a0 - e, a1 + e, z + height / 2, z + height / 2 + e), (a0 - e, a1 + e, z - height / 2 - e, z - height / 2),
                               (a0 - e, a0, z - height / 2, z + height / 2), (a1, a1 + e, z - height / 2, z + height / 2)):
            low, high = [0, 0, t0], [0, 0, t1]
            low[1 - axis], high[1 - axis] = x0, x1
            low[axis], high[axis] = sorted((at - facing * 0.012, at + facing * 0.018))
            m.box(tuple(low), tuple(high), 'bl_plain', frame)


# ------------------------------------------------------------------------------------------------------------- the building
# The open gate, the glass door, the two windows, a part of the long window and the painted double door of the back go.
HOLES = [((XI, GATE_IN[0], F - 0.2), (20.2, GATE_IN[1], OPEN_TOP)),
         ((XI, DOOR[0], F - 0.2), (20.2, DOOR[1], DOOR_TOP))] + [
         ((XI, a, F + SILL), (20.2, b, F + SILL + HIGH)) for a, b in (WIN_S, WIN_N)]
NORTH_HOLE = ((RIBBON[0], YN, F + SILL), (RIBBON[1], 16.4, F + SILL + HIGH))
SOUTH_HOLE = ((PAINTED_BACK[0], -16.4, F - 0.2), (PAINTED_BACK[1], YS, DOOR_TOP))
parts = list(B.parts)
for low, high in HOLES + [NORTH_HOLE, SOUTH_HOLE]:
    # 2 mm inside the edges, so that the building keeps its own faces around each hole.
    parts = [cut.part(q, np.add(low, 0.002), np.subtract(high, 0.002)) for q in parts]
solid = B.collision
for low, high in HOLES + [NORTH_HOLE, SOUTH_HOLE]:
    solid = cut.collision(solid, (low[0], low[1], max(low[2], F - 0.01)), high)
for low, high in (((XB, YS, F - 0.01), (XI, YN, CL)), ((BX, YS, F - 0.01), (XB, BY, BC))):
    solid = cut.collision(solid, low, high)
p.change_building(parts, solid)
B = p.building

# ------------------------------------------------------------------------------------------------------------- the shell
PALE, DADO = (222, 224, 216), (74, 124, 128)
front_holes = [(GATE_IN[0], GATE_IN[1], F - 0.1, OPEN_TOP), (DOOR[0], DOOR[1], F - 0.1, DOOR_TOP),
               (WIN_S[0], WIN_S[1], F + SILL, F + SILL + HIGH), (WIN_N[0], WIN_N[1], F + SILL, F + SILL + HIGH)]
boiler_door = (-15.0, -14.11, F, F + 2.07)


def walls(axis, at, a0, a1, facing, holes=(), top=CL, dado=1.3):
    """A painted wall with a darker lower part that takes the splashes."""
    plane(axis, at, a0, a1, F, F + dado, facing, 'bl_paint', holes, tile=2.0, colour=DADO)
    plane(axis, at, a0, a1, F + dado, top, facing, 'bl_wall', holes, tile=2.5, colour=PALE)


flat(XB, XI, YS, YN, F, 1, 'bl_conc', 5.0, (205, 202, 194), solid=True)
flat(XB, XI, YS, YN, CL, -1, 'bl_ceil', 3.0, (158, 156, 150))
walls(0, XI, YS, YN, -1, front_holes)
walls(0, XB, YS, YN, 1, [boiler_door])
walls(1, YS, XB, XI, 1)
walls(1, YN, XB, XI, -1, [(RIBBON[0], RIBBON[1], F + SILL, F + SILL + HIGH)])
# Steel beams under the ceiling.
for y in (-10.5, -3.4, 4.0, 11.0):
    box((XB, y - 0.1, CL - 0.3), (XI, y + 0.1, CL), 'bl_steel', (110, 112, 118), skip='Zx X')
# The sides of the open gate and of the door, through the two walls, and their floors.
for (a, b), top, floor in ((GATE_IN, OPEN_TOP, 'bl_plate'), (DOOR, DOOR_TOP, 'bl_plate')):
    for y, facing in ((a, 1), (b, -1)):
        plane(1, y, XI, GATE_X, F - 0.07, top, facing, 'bl_wall', tile=1.0, colour=(196, 186, 178))
    flat(XI, GATE_X, a, b, top, -1, 'bl_wall', 1.0, (160, 152, 146))
    flat(XI, FRONT + 0.02, a, b, F, 1, floor, 1.0, (150, 150, 150), solid=True)
    quad([(FRONT + 0.02, a, F - 0.072), (FRONT + 0.02, b, F - 0.072), (FRONT + 0.02, b, F), (FRONT + 0.02, a, F)], (1, 0, 0), floor, (120, 120, 120))
# The painted shutter above the open gate, seen from inside, rolled on its drum.
plane(0, GATE_X - 0.02, GATE_IN[0], GATE_IN[1], OPEN_TOP, F + 5.39, -1, 'bl_gate', tile=4.0, colour=(190, 190, 200), solid=False)
rod((XI - 0.3, GATE_IN[0] - 0.1, OPEN_TOP + 0.33), (XI - 0.3, GATE_IN[1] + 0.1, OPEN_TOP + 0.33), 0.27, 'bl_steel', (150, 140, 170), sides=10)
for y in (GATE_IN[0] - 0.1, GATE_IN[1] + 0.02):
    box((XI - 0.09, y, F), (XI, y + 0.08, OPEN_TOP + 0.1), 'bl_steel', (100, 102, 108), solid=True)
    box((XI - 0.62, y, OPEN_TOP), (XI, y + 0.08, OPEN_TOP + 0.66), 'bl_steel', (90, 92, 98), skip='X')
box((XI - 0.02, GATE_IN[0], OPEN_TOP - 0.02), (XI + 0.09, GATE_IN[1], OPEN_TOP + 0.1), 'bl_plain', (60, 60, 66))
# The back of the shut gate.
quad([(XI - 0.012, GATE_SHUT[0], F), (XI - 0.012, GATE_SHUT[1], F), (XI - 0.012, GATE_SHUT[1], F + 5.39), (XI - 0.012, GATE_SHUT[0], F + 5.39)],
     (-1, 0, 0), 'bl_gate', (185, 185, 195), uv=[(0, 2), (3, 2), (3, 0), (0, 0)])
for y in (GATE_SHUT[0] - 0.08, GATE_SHUT[1]):
    box((XI - 0.09, y, F), (XI, y + 0.08, F + 5.39), 'bl_steel', (100, 102, 108))

# The windows.
for (a, b), seed in ((WIN_S, 3), (WIN_N, 5)):
    sets.window(p, (XI, (a + b) / 2, F), 180, width=b - a - 0.006, sill=SILL, height=HIGH - 0.006, wall=GATE_X - XI, panes=3, frame=(150, 154, 150),
                drapes=None, seed=seed)
sets.window(p, ((RIBBON[0] + RIBBON[1]) / 2, YN, F), 270, width=RIBBON[1] - RIBBON[0] - 0.006, sill=SILL, height=HIGH - 0.006, wall=15.96 - YN,
            panes=8, frame=(150, 154, 150), drapes=None, seed=7)

# The entrance: a glass door, a fixed pane at each side of it and one above.
DOOR_X = 19.56
HINGE = (DOOR[0] + DOOR[1]) / 2 - 0.75
ALU = (150, 156, 160)
jambs = (DOOR[0], HINGE + 0.03, HINGE + 1.47, DOOR[1])
for y0, y1 in ((jambs[0], jambs[1]), (jambs[2], jambs[3])):
    g.face([(DOOR_X, y0, F), (DOOR_X, y1, F), (DOOR_X, y1, DOOR_TOP), (DOOR_X, y0, DOOR_TOP)], (1, 0, 0), CLEAR, fit=True, light=1.0)
    g.solid((DOOR_X - 0.02, y0, F), (DOOR_X + 0.02, y1, DOOR_TOP))
    for y in (y0, y1 - 0.05):
        box((DOOR_X - 0.03, y, F), (DOOR_X + 0.03, y + 0.05, DOOR_TOP), 'bl_steel', ALU)
    box((DOOR_X - 0.025, y0, F), (DOOR_X + 0.025, y1, F + 0.4), 'bl_plain', NAVY)
box((DOOR_X - 0.03, jambs[1] - 0.05, F + 2.43), (DOOR_X + 0.03, jambs[2] + 0.05, F + 2.47), 'bl_steel', ALU)
box((DOOR_X - 0.03, DOOR[0], DOOR_TOP - 0.05), (DOOR_X + 0.03, DOOR[1], DOOR_TOP), 'bl_steel', ALU)
g.face([(DOOR_X, jambs[1], F + 2.47), (DOOR_X, jambs[2], F + 2.47), (DOOR_X, jambs[2], DOOR_TOP - 0.05), (DOOR_X, jambs[1], DOOR_TOP - 0.05)],
       (1, 0, 0), CLEAR, fit=True, light=1.0)
g.solid((DOOR_X - 0.02, jambs[1], F + 2.45), (DOOR_X + 0.02, jambs[2], DOOR_TOP))

# The boiler room.
flat(BX, XB, YS, BY, F, 1, 'bl_conc', 3.0, (150, 146, 140), solid=True)
flat(BX, XB, YS, BY, BC, -1, 'bl_ceil', 3.0, (120, 116, 110))
back_holes = [(BACK_DOOR[0], BACK_DOOR[1], F, F + 2.07)]
walls(1, YS, BX, XB, 1, back_holes, BC)
walls(1, BY, BX, XB, -1, (), BC)
walls(0, BX, YS, BY, 1, (), BC)
walls(0, XB - 0.12, YS, BY, -1, [boiler_door], BC)
for y, facing in ((boiler_door[0], 1), (boiler_door[1], -1)):
    plane(1, y, XB - 0.12, XB, F, F + 2.07, facing, 'bl_plain', tile=1.0, colour=(70, 74, 80))
flat(XB - 0.12, XB, boiler_door[0], boiler_door[1], F + 2.07, -1, 'bl_plain', 1.0, (70, 74, 80))
flat(XB - 0.12, XB, boiler_door[0], boiler_door[1], F, 1, 'bl_plate', 1.0, solid=True)
# The wall to the yard: our two leaves, between panels of grey steel in the place of the painted double door.
OUTER = -15.62
for x, facing in ((BACK_DOOR[0], 1), (BACK_DOOR[1], -1)):
    plane(0, x, OUTER, YS, F, F + 2.07, facing, 'bl_plain', tile=1.0, colour=(90, 96, 104))
flat(BACK_DOOR[0], BACK_DOOR[1], OUTER, YS, F + 2.07, -1, 'bl_plain', 1.0, (90, 96, 104))
flat(BACK_DOOR[0], BACK_DOOR[1], OUT_S - 0.02, YS, F, 1, 'bl_plate', 1.0, solid=True)
quad([(BACK_DOOR[0], OUT_S - 0.02, F - 0.072), (BACK_DOOR[1], OUT_S - 0.02, F - 0.072), (BACK_DOOR[1], OUT_S - 0.02, F),
      (BACK_DOOR[0], OUT_S - 0.02, F)], (0, -1, 0), 'bl_plate', (120, 120, 120))
for x0, x1, z0, z1 in ((PAINTED_BACK[0], BACK_DOOR[0], F, DOOR_TOP), (BACK_DOOR[1], PAINTED_BACK[1], F, DOOR_TOP),
                       (BACK_DOOR[0], BACK_DOOR[1], F + 2.07, DOOR_TOP)):
    plane(1, OUTER, x0, x1, z0, z1, -1, 'bl_plain', tile=1.0, colour=(72, 84, 98))
for x0, x1 in ((PAINTED_BACK[0], BACK_DOOR[0]), (BACK_DOOR[1], PAINTED_BACK[1])):
    flat(x0, x1, OUT_S, OUTER, F, 1, 'bl_conc', 2.0, (130, 126, 120), solid=True)

sign(1, OUTER - 0.012, BACK_DOOR[1] + 0.55, F + 1.55, 0.7, 0.175, -1, 'staff')

# The sign over the door, outside.
SG = sets.Set(p, 'sign', (0, 0, 0), 270, 0)
SG.mesh.box((FRONT + 0.004, -3.95, -0.25), (FRONT + 0.06, 4.75, 1.65), 'bl_plain', (70, 70, 76), skip='x')
u0, v0, u1, v1 = BOXES['name']
SG.mesh.face([(FRONT + 0.064, -3.85, -0.17), (FRONT + 0.064, 4.65, -0.17), (FRONT + 0.064, 4.65, 1.57), (FRONT + 0.064, -3.85, 1.57)],
             (1, 0, 0), TEXTURE['name'], uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=1.0)

# ------------------------------------------------------------------------------------------------------------- shared shapes
LINEN = (240, 238, 228)
SACKS = [colour for _, colour in HOTELS]


def heap(x, y, z, rx, ry, high, colour, sides=6):
    """A soft heap of washing: an uneven edge, a belly with folds and loose pieces on top."""
    ring = [(x + rx * math.cos(a) * rng.uniform(0.82, 1.05), y + ry * math.sin(a) * rng.uniform(0.82, 1.05), z)
            for a in np.arange(sides) * 2 * math.pi / sides]
    top = [(x + 0.5 * (q[0] - x), y + 0.5 * (q[1] - y), z + high * rng.uniform(0.6, 1.0)) for q in ring]
    own = random.Random(int(1000 * (x * 31 + y)))
    shaded = lambda low=0.9, up=1.04: tuple(min(255, int(c * k)) for k in (own.uniform(low, up),) for c in colour)
    # twice as many points around: between two corners the washing sags or bulges
    halves = lambda loop, push: [q for a, b in zip(loop, loop[1:] + loop[:1]) for q in (a, tuple(
        np.add(np.add(a, b) / 2, ((a[0] + b[0] - 2 * x) * push, (a[1] + b[1] - 2 * y) * push, 0))))]
    low = halves(ring, own.uniform(-0.02, 0.06))
    high_ = halves(top, own.uniform(0.02, 0.1))
    belly = [(x + (q[0] - x) * own.uniform(0.86, 1.02), y + (q[1] - y) * own.uniform(0.86, 1.02), z + (t[2] - z) * own.uniform(0.4, 0.66))
             for q, t in zip(low, high_)]
    n = len(low)
    crown = (x + own.uniform(-0.15, 0.15) * rx, y + own.uniform(-0.15, 0.15) * ry, z + high * own.uniform(0.92, 1.08))
    for k in range(n):
        j = (k + 1) % n
        out = (low[k][0] + low[j][0] - 2 * x, low[k][1] + low[j][1] - 2 * y, 0.4)
        for quadrant, lift in (((low[k], low[j], belly[j], belly[k]), 0.0), ((belly[k], belly[j], high_[j], high_[k]), 1.0)):
            m.face(quadrant[:3], (out[0], out[1], 0.4 + lift), 'bl_cloth', shaded(), tile=0.6)
            m.face((quadrant[0], quadrant[2], quadrant[3]), (out[0], out[1], 0.4 + lift), 'bl_cloth', shaded(), tile=0.6)
        m.face([high_[k], high_[j], crown], (out[0] * 0.2, out[1] * 0.2, 1.0), 'bl_cloth', shaded(0.86, 1.1), tile=0.6)
    for _ in range(3):  # pieces that lie loose on the heap, with a corner that hangs down
        a = own.uniform(0, 2 * math.pi)
        u, v = np.array((math.cos(a) * rx, math.sin(a) * ry, 0.0)), np.array((-math.sin(a) * rx, math.cos(a) * ry, 0.0))
        start = np.array((x, y, crown[2] + 0.012)) + u * own.uniform(0, 0.2)
        end = np.array((x, y, z + high * own.uniform(0.34, 0.5))) + u * own.uniform(0.84, 0.9)
        half = v * own.uniform(0.14, 0.24)
        m.face([start - half * 0.6, start + half * 0.6, end + half, end - half * 0.4], u + (0, 0, 0.9), 'bl_cloth', shaded(1.06, 1.16), tile=0.3)


def cart(x, y, along_x, colour, load=None, high=0.42):
    """A laundry cart of canvas on four wheels, 1.15 x 0.75 m."""
    hx, hy = (0.57, 0.37) if along_x else (0.37, 0.57)
    z0, z1 = F + 0.18, F + 0.82
    for x0, x1, y0, y1 in ((x - hx, x + hx, y - hy, y - hy + 0.03), (x - hx, x + hx, y + hy - 0.03, y + hy),
                           (x - hx, x - hx + 0.03, y - hy + 0.03, y + hy - 0.03), (x + hx - 0.03, x + hx, y - hy + 0.03, y + hy - 0.03)):
        m.box((x0, y0, z0), (x1, y1, z1), 'bl_cloth', colour, skip='z')
    m.box((x - hx, y - hy, z0 - 0.03), (x + hx, y + hy, z0), 'bl_steel', (80, 82, 88), skip='Z')
    for dx in (-hx + 0.1, hx - 0.1):
        for dy in (-hy + 0.08, hy - 0.08):
            m.box((x + dx - 0.065, y + dy - 0.03, F), (x + dx + 0.065, y + dy + 0.03, F + 0.15), 'bl_plain', (40, 40, 44), skip='zZ')
    if load:
        heap(x, y, z1 - 0.12, hx - 0.08, hy - 0.08, high, load)
    else:
        m.face([(x - hx, y - hy, z0 + 0.01), (x + hx, y - hy, z0 + 0.01), (x + hx, y + hy, z0 + 0.01), (x - hx, y + hy, z0 + 0.01)],
               (0, 0, 1), 'bl_cloth', (150, 150, 140))
    block((x - hx, y - hy, F), (x + hx, y + hy, z1 + (high * 0.7 if load else 0)))


def sack(x, y, top, colour):
    """A full bag of washing that hangs from the rail: its neck, its belly and its bottom."""
    rod((x, y, top), (x, y, top - 0.22), 0.012, 'bl_steel', sides=3, caps=False)
    rod((x, y, top - 0.2), (x, y, top - 0.4), 0.06, 'bl_cloth', colour, sides=6, end_radius=0.3, caps=False)
    rod((x, y, top - 0.4), (x, y, top - 0.9), 0.3, 'bl_cloth', colour, sides=6, end_radius=0.34, caps=False)
    rod((x, y, top - 0.9), (x, y, top - 1.08), 0.34, 'bl_cloth', colour, sides=6, end_radius=0.14)


def stool(x, y):
    rod((x, y, F + 0.44), (x, y, F + 0.49), 0.19, 'bl_wood', (170, 124, 84), sides=7)
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        rod((x + 0.14 * dx, y + 0.14 * dy, F), (x + 0.09 * dx, y + 0.09 * dy, F + 0.44), 0.018, 'bl_steel', (90, 92, 98), sides=4, caps=False)
    block((x - 0.18, y - 0.18, F), (x + 0.18, y + 0.18, F + 0.47))


def chair(x, y, facing):
    """A wooden chair. facing: the direction in which its sitter looks, in degrees, 90 is +y."""
    a = sets.turn(facing - 270)

    def part(x0, y0, z0, x1, y1, z1, colour=(150, 106, 74)):
        c = np.array([[u, v, 0] for u in (x0, x1) for v in (y0, y1)]) @ a + (x, y, 0)
        box((*c[:, :2].min(0).round(4), F + z0), (*c[:, :2].max(0).round(4), F + z1), 'bl_wood', colour)
    part(-0.22, -0.22, 0.42, 0.22, 0.2, 0.47, (120, 60, 50))
    for u in (-0.21, 0.17):
        part(u, -0.21, 0.0, u + 0.04, -0.17, 0.42)
        part(u, 0.17, 0.0, u + 0.04, 0.21, 0.95)
    part(-0.17, 0.175, 0.72, 0.17, 0.205, 0.93)
    seat = np.array([[u, v, 0] for u in (-0.22, 0.22) for v in (-0.22, 0.21)]) @ a + (x, y, 0)
    block((*seat[:, :2].min(0), F), (*seat[:, :2].max(0), F + 0.47))
    back = np.array([[u, v, 0] for u in (-0.21, 0.21) for v in (0.17, 0.21)]) @ a + (x, y, 0)
    block((*back[:, :2].min(0), F + 0.47), (*back[:, :2].max(0), F + 0.95))


# ------------------------------------------------------------------------------------------------------------- the washers
STEEL_W, TRIM = (196, 202, 208), (110, 116, 126)
WASHERS = (-12.2, -9.8, -7.4, -5.0)         # the middle of each, along y
FACE = XB + 1.9                             # the front of the washers
AXIS = F + 1.35                             # the height of the middle of a drum
TURNING = 2                                 # this one runs


def drum_front(y, colours, mesh=None, origin=(0, 0, 0)):
    """What one sees in the round window: the dark drum and the washing in it, as seen around its axis."""
    into = mesh or m
    o = np.asarray(origin, float)
    at = lambda a, r, dx: tuple(np.array((FACE + dx, y + r * math.cos(a), AXIS + r * math.sin(a))) - o)
    n = 14
    for k in range(n):
        a, b = k * 2 * math.pi / n, (k + 1) * 2 * math.pi / n
        into.face([at(a, 0.0, 0.012), at(a, 0.62, 0.012), at(b, 0.62, 0.012)], (1, 0, 0), 'bl_steel', (70, 76, 84))
    for k, colour in enumerate(colours):
        a = k * 2 * math.pi / len(colours) + 0.3
        r0, r1 = 0.05 + 0.04 * (k % 3), 0.55 - 0.06 * ((k * 2) % 3)
        ring = [at(a, r0, 0.022 + 0.002 * k), at(a - 0.15, r1, 0.022 + 0.002 * k), at(a + 0.35, r1 + 0.05, 0.022 + 0.002 * k),
                at(a + 0.85, r1 - 0.12, 0.022 + 0.002 * k)]
        into.face(ring, (1, 0, 0), 'bl_cloth', colour, tile=0.5)


for i, y in enumerate(WASHERS):
    box((XB + 0.12, y - 1.08, F), (FACE - 0.05, y + 1.08, F + 0.22), 'bl_plain', (70, 72, 78))
    box((XB + 0.1, y - 1.05, F + 0.22), (FACE, y + 1.05, F + 2.45), 'bl_steel', STEEL_W, tile=1.2)
    block((XB, y - 1.08, F), (FACE, y + 1.08, F + 2.45))
    # The control box, three lamps and a gauge, above the window.
    box((FACE, y - 0.95, F + 2.14), (FACE + 0.06, y + 0.95, F + 2.4), 'bl_plain', TRIM, skip='x')
    for k, colour in enumerate(((90, 220, 90) if i == TURNING else (70, 90, 70), (240, 180, 40), (200, 60, 40))):
        box((FACE + 0.06, y - 0.79 + 0.2 * k, F + 2.23), (FACE + 0.085, y - 0.71 + 0.2 * k, F + 2.31), 'bl_plain', colour, skip='x')
    rod((FACE + 0.05, y + 0.62, F + 2.27), (FACE + 0.08, y + 0.62, F + 2.27), 0.1, 'bl_plain', (240, 238, 228), sides=10)
    box((FACE + 0.081, y + 0.615, F + 2.27), (FACE + 0.084, y + 0.625, F + 2.35), 'bl_plain', (30, 30, 30), skip='x')
    # The ring of the door, its hinge and its lever.
    n = 14
    for k in range(n):
        a, b = k * 2 * math.pi / n, (k + 1) * 2 * math.pi / n
        at = lambda a, r, dx: (FACE + dx, y + r * math.cos(a), AXIS + r * math.sin(a))
        m.face([at(a, 0.6, 0.11), at(b, 0.6, 0.11), at(b, 0.74, 0.11), at(a, 0.74, 0.11)], (1, 0, 0), 'bl_steel', (232, 236, 240))
        m.face([at(a, 0.74, 0), at(b, 0.74, 0), at(b, 0.74, 0.11), at(a, 0.74, 0.11)], (0, math.cos(a), math.sin(a)), 'bl_steel', (170, 176, 184))
        m.face([at(a, 0.6, 0), at(b, 0.6, 0), at(b, 0.6, 0.11), at(a, 0.6, 0.11)], (0, -math.cos(a), -math.sin(a)), 'bl_steel', (120, 126, 134))
    box((FACE + 0.02, y - 0.86, AXIS - 0.18), (FACE + 0.14, y - 0.72, AXIS + 0.18), 'bl_plain', TRIM)
    box((FACE + 0.11, y + 0.62, AXIS - 0.05), (FACE + 0.19, y + 0.86, AXIS + 0.05), 'bl_plain', (40, 40, 44))
    if i != TURNING:
        drum_front(y, [(SACKS[(i + k) % 4] if k % 2 else LINEN) for k in range(3 + i % 2)])
    # The soap box on top and the pipes down from the steam line.
    box((XB + 0.5, y - 0.75, F + 2.45), (XB + 1.2, y - 0.2, F + 2.75), 'bl_plain', TRIM)
    rod((XB + 0.55, y + 0.45, F + 2.45), (XB + 0.55, y + 0.45, F + 4.35), 0.07, 'bl_steel', (190, 150, 110), sides=6)
    rod((XB + 0.55, y + 0.45, F + 2.9), (XB + 0.75, y + 0.45, F + 2.9), 0.1, 'bl_plain', (190, 50, 40), sides=8)

# Two steam pipes and a water pipe along the back wall, on brackets.
for z, x, r, colour in ((4.35, 0.55, 0.13, (214, 210, 200)), (4.72, 0.25, 0.09, (170, 80, 60)), (5.0, 0.22, 0.06, (80, 130, 180))):
    rod((XB + x, -14.0, F + z), (XB + x, 6.2, F + z), r, 'bl_plain', colour, sides=8)
    for y in (-13.0, -8.6, -3.8, 1.6, 6.0):
        box((XB, y - 0.03, F + z - r - 0.05), (XB + x, y + 0.03, F + z - r), 'bl_steel', (90, 92, 98), skip='x')
    for end in (-14.0, 6.2):                                                             # both ends go into the wall
        rod((XB + x, end, F + z), (XB - 0.02, end, F + z), r, 'bl_plain', colour, sides=8, caps=False)
sign(0, XB + 0.012, -2.75, F + 2.45, 0.9, 0.23, 1, 'steam')

# Floor drains: a long grate before the washers, and two more where water runs.
for x0, x1, y0, y1 in ((FACE + 0.35, FACE + 0.65, -13.3, -3.9), (12.0, 12.6, -8.6, -8.0), (13.8, 14.4, 11.0, 11.6)):
    flat(x0, x1, y0, y1, F + 0.006, 1, 'bl_plate', 0.35, (70, 72, 78))

# ------------------------------------------------------------------------------------------------------------- the rail of the bags
RAIL = F + 3.95
RX = 11.3
for (ax, ay), (bx, by) in (((17.6, -10.2), (RX, -10.2)), ((RX, -13.0), (RX, -3.9))):
    box((min(ax, bx) - 0.05, min(ay, by) - 0.05, RAIL), (max(ax, bx) + 0.05, max(ay, by) + 0.05, RAIL + 0.14), 'bl_steel', (230, 180, 40))
for x, y in ((17.4, -10.2), (14.4, -10.2), (RX, -13.0), (RX, -10.2), (RX, -7.0), (RX, -3.9)):
    rod((x, y, RAIL + 0.14), (x, y, CL), 0.025, 'bl_steel', (100, 102, 108), sides=4, caps=False)
for k, x in enumerate((16.9, 15.7, 14.2, 13.3)):
    sack(x, -10.2, RAIL, SACKS[k % 4])
for k, y in enumerate((-12.4, -8.7, -7.8, -5.6, -4.4)):
    sack(RX, y, RAIL, SACKS[(k + 2) % 4])
sign(0, XI - 0.02, -4.5, F + 3.05, 1.0, 0.25, -1, 'rail')

# ------------------------------------------------------------------------------------------------------------- goods in
# The floor scale with its post and dial, the carts, and a heap that did not fit in any.
box((17.2, -7.9, F), (18.4, -6.7, F + 0.09), 'bl_plate', (150, 150, 150), solid=True)
box((18.45, -7.35, F), (18.57, -7.23, F + 1.35), 'bl_steel', (90, 92, 98), solid=True)
rod((18.46, -7.29, F + 1.55), (18.56, -7.29, F + 1.55), 0.24, 'bl_plain', (110, 114, 122), sides=12)
rod((18.44, -7.29, F + 1.55), (18.46, -7.29, F + 1.55), 0.2, 'bl_plain', (240, 238, 228), sides=12)
box((18.43, -7.296, F + 1.55), (18.44, -7.284, F + 1.72), 'bl_plain', (20, 20, 20), skip='X')
CANVAS = (150, 140, 116)
cart(15.7, -11.0, False, CANVAS, SACKS[1], 0.3)
cart(17.8, -12.8, True, CANVAS, SACKS[0])
cart(16.2, -13.6, False, CANVAS, SACKS[1], 0.5)
cart(14.5, -13.3, True, (120, 130, 150), LINEN, 0.55)
cart(17.6, -7.3, True, CANVAS, SACKS[2], 0.3)
cart(12.7, -11.8, False, (120, 130, 150), SACKS[3], 0.35)
heap(12.6, -13.9, F, 0.95, 0.8, 0.7, SACKS[2], 9)
heap(13.4, -14.4, F, 0.7, 0.55, 0.55, LINEN)
block((11.8, -14.9, F), (13.9, -13.3, F + 0.6))
for k, (x, y) in enumerate(((18.6, -14.6), (18.0, -14.8), (10.9, -14.6), (11.7, -15.0))):       # full bags that wait on the floor
    rod((x, y, F), (x, y, F + 0.45), 0.32, 'bl_cloth', SACKS[k], sides=8, end_radius=0.36, caps=False)
    rod((x, y, F + 0.45), (x, y, F + 0.75), 0.36, 'bl_cloth', SACKS[k], sides=8, end_radius=0.07)
    rod((x, y, F + 0.75), (x, y, F + 0.86), 0.07, 'bl_cloth', SACKS[k], sides=6, end_radius=0.11)
    block((x - 0.33, y - 0.33, F), (x + 0.33, y + 0.33, F + 0.75))

# ------------------------------------------------------------------------------------------------------------- the roller iron
IY0, IY1 = -1.5, 2.5                         # its two side frames
GREEN = (108, 140, 122)
for y0, y1 in ((IY0, IY0 + 0.3), (IY1 - 0.3, IY1)):
    box((10.45, y0, F), (12.85, y1, F + 1.45), 'bl_plain', GREEN)
    box((10.7, y0, F + 1.45), (12.6, y1, F + 1.62), 'bl_plain', (80, 104, 92), skip='z')
    block((10.45, y0, F), (12.85, y1, F + 1.62))
for x in (10.9, 11.65, 12.4):
    rod((x, IY0 + 0.3, F + 1.05), (x, IY1 - 0.3, F + 1.05), 0.33, 'bl_steel', (200, 204, 210), sides=12)
    rod((x, IY0 - 0.04, F + 1.05), (x, IY0, F + 1.05), 0.14, 'bl_steel', (60, 62, 68), sides=10)
    rod((x, IY1, F + 1.05), (x, IY1 + 0.04, F + 1.05), 0.14, 'bl_steel', (60, 62, 68), sides=10)
box((10.55, IY0 + 0.3, F + 0.35), (12.75, IY1 - 0.3, F + 0.6), 'bl_plain', (80, 104, 92))
block((10.45, IY0 + 0.3, F), (12.85, IY1 - 0.3, F + 1.4))
# The feed table behind, and the sheet: from the table, over the three rollers, down to the folds at the front.
box((9.35, IY0 + 0.4, F + 0.86), (10.45, IY1 - 0.4, F + 0.9), 'bl_steel', (170, 174, 180))
for y in (IY0 + 0.45, IY1 - 0.51):
    box((9.4, y, F), (9.46, y + 0.06, F + 0.86), 'bl_steel', (90, 92, 98))
block((9.35, IY0 + 0.4, F), (10.45, IY1 - 0.4, F + 0.9))
SHEET_PATH = [(9.4, 0.91), (10.38, 0.93), (10.62, 1.3), (10.9, 1.395), (11.18, 1.3), (11.28, 1.22), (11.4, 1.3), (11.65, 1.395),
              (11.93, 1.3), (12.03, 1.22), (12.15, 1.3), (12.4, 1.395), (12.68, 1.3), (12.9, 1.0), (13.05, 0.62), (13.35, 0.45)]
sy0, sy1 = IY0 + 0.5, IY1 - 0.5
for (ax, az), (bx, bz) in zip(SHEET_PATH, SHEET_PATH[1:]):
    n = (-(bz - az), 0, bx - ax)
    q = [(ax, sy0, F + az), (bx, sy0, F + bz), (bx, sy1, F + bz), (ax, sy1, F + az)]
    m.face(q, n, 'bl_cloth', (250, 250, 244), tile=1.2)
    if ax >= 12.6:                                                                  # the free end is seen from behind too
        m.face(q, (-n[0], 0, -n[2]), 'bl_cloth', (206, 208, 214), tile=1.2)
box((13.15, sy0, F), (13.95, sy1, F + 0.36), 'bl_plain', (100, 80, 60))             # a low platform with the folded sheets
for k in range(3):
    box((13.18 + 0.02 * k, sy0 + 0.04, F + 0.36 + 0.06 * k), (13.88 - 0.015 * k, sy1 - 0.05 - 0.03 * k, F + 0.42 + 0.06 * k), 'bl_cloth', (248, 248, 242) if k % 2 else (226, 230, 236))
block((13.15, sy0, F), (13.95, sy1, F + 0.54))

# ------------------------------------------------------------------------------------------------------------- the folding table
TX0, TX1, TY0, TY1 = 13.2, 14.4, -5.6, -3.2
box((TX0, TY0, F + 0.71), (TX1, TY1, F + 0.76), 'bl_wood', (200, 166, 120))
for x in (TX0 + 0.06, TX1 - 0.12):
    for y in (TY0 + 0.06, TY1 - 0.12):
        box((x, y, F), (x + 0.06, y + 0.06, F + 0.71), 'bl_steel', (90, 92, 98))
block((TX0, TY0, F), (TX1, TY1, F + 0.76))
STOOLS = [(x, y) for x in (TX0 - 0.7, TX1 + 0.45) for y in (-5.0, -3.8)]
for x, y in STOOLS:
    stool(x, y)
for k, (x, y, colour, high) in enumerate(((13.55, -5.25, LINEN, 0.26), (13.6, -4.6, SACKS[0], 0.18), (14.05, -3.55, LINEN, 0.34), (13.55, -3.6, SACKS[2], 0.12))):
    box((x - 0.24, y - 0.18, F + 0.76), (x + 0.24, y + 0.18, F + 0.76 + high), 'bl_folds', colour, tile=0.3, faces={'Z': {'texture': 'bl_cloth'}})
quad([(13.7, -4.55, F + 0.765), (14.35, -4.65, F + 0.765), (14.38, -4.05, F + 0.765), (13.75, -3.98, F + 0.765)], (0, 0, 1), 'bl_cloth', LINEN)
block((13.3, -5.45, F + 0.76), (14.3, -3.37, F + 1.05))
# The radio on the table, at its far end.
RADIO = (13.55, -4.15)
box((RADIO[0] - 0.09, RADIO[1] - 0.22, F + 0.76), (RADIO[0] + 0.09, RADIO[1] + 0.22, F + 1.0), 'bl_plain', (60, 62, 70))
for dy in (-0.13, 0.13):
    rod((RADIO[0] + 0.09, RADIO[1] + dy, F + 0.87), (RADIO[0] + 0.1, RADIO[1] + dy, F + 0.87), 0.07, 'bl_plain', (24, 24, 28), sides=10)
box((RADIO[0] + 0.09, RADIO[1] - 0.05, F + 0.93), (RADIO[0] + 0.096, RADIO[1] + 0.05, F + 0.97), 'bl_plain', (240, 190, 80), skip='x')
rod((RADIO[0] - 0.02, RADIO[1] + 0.18, F + 1.0), (RADIO[0] - 0.02, RADIO[1] + 0.42, F + 1.45), 0.006, 'bl_steel', sides=3)

# ------------------------------------------------------------------------------------------------------------- the wall of found things
FY0, FY1 = 3.4, 6.3                          # on the back wall
WF = XB + 0.012
box((XB, FY0, F + 0.75), (XB + 0.008, FY1, F + 2.55), 'bl_wood', (190, 156, 112), skip='x')
sign(0, XB + 0.02, (FY0 + FY1) / 2, F + 2.74, 2.6, 0.32, 1, 'found', frame=(100, 72, 50))
# The ticket and the notes. A person before the wall looks to -x, so their right is +y.
sign(0, XB + 0.03, 4.02, F + 2.18, 0.64, 0.32, 1, 'ticket', frame=(150, 120, 60))
for k, name in enumerate(('note_a', 'note_b', 'note_c')):
    sign(0, XB + 0.026 + 0.002 * k, 3.69 + 0.36 * k, F + 1.72 - 0.02 * (k % 2), 0.33, 0.41, 1, name)
    rod((XB + 0.02, 3.69 + 0.36 * k, F + 1.9), (XB + 0.05, 3.69 + 0.36 * k, F + 1.9), 0.014, 'bl_plain', (200, 40, 30), sides=5)
sign(0, XB + 0.028, 5.75, F + 2.1, 0.55, 0.55, 1, 'cal', frame=(90, 90, 96))
# Two shelves with what else was found.
for z, y0, y1 in ((1.05, FY0 + 0.1, FY1 - 0.1), (1.5, 4.6, FY1 - 0.1)):
    box((XB, y0, F + z), (XB + 0.24, y1, F + z + 0.03), 'bl_wood', (130, 96, 66), skip='x')
SX = XB + 0.12
Z = F + 1.08
for k in range(7):                                                                  # rings on a strip of red velvet
    y = 3.68 + 0.13 * k
    a = [(SX + 0.022 * math.cos(t), y + 0.022 * math.sin(t), Z + 0.012) for t in np.arange(5) * math.pi / 2]
    for q, r in zip(a, a[1:]):
        rod(q, r, 0.006, 'bl_plain', (246, 200, 70) if k % 3 else (220, 224, 232), sides=3, caps=False)
    if k % 4 == 0:
        box((SX + 0.012, y - 0.012, Z + 0.012), (SX + 0.036, y + 0.012, Z + 0.034), 'bl_plain', (150, 220, 250))
box((SX - 0.06, 3.58, Z - 0.02), (SX + 0.06, 4.56, Z + 0.004), 'bl_cloth', (130, 30, 40))


def teeth(x, y, z):
    """A set of false teeth: two pink arches with teeth."""
    for dz, up in ((0.0, 1), (0.05, -1)):
        arc = [(x + 0.055 * math.cos(t), y + 0.065 * math.sin(t), z + dz) for t in np.linspace(-1.45, 1.45, 4)]
        for q, r in zip(arc, arc[1:]):
            rod(q, r, 0.016, 'bl_plain', (222, 120, 130), sides=4, caps=False)
        for q in arc:
            box((q[0] - 0.008, q[1] - 0.012, q[2] + (0.008 if up > 0 else -0.028)), (q[0] + 0.014, q[1] + 0.012, q[2] + (0.028 if up > 0 else -0.008)),
                'bl_plain', (246, 242, 222), skip='x')


teeth(SX, 4.82, Z + 0.01)
teeth(SX, 5.1, Z + 0.01)
teeth(SX, 5.38, Z + 0.01)
sign(0, XB + 0.245, 5.1, F + 0.93, 0.5, 0.215, 1, 'teeth')
for k in range(5):                                                                  # keys on a ring, coins
    rod((SX, 5.65 + 0.02 * k, Z + 0.008), (SX + 0.09, 5.62 + 0.05 * k, Z + 0.008), 0.006, 'bl_plain', (190, 170, 110), sides=3)
for k in range(6):
    y = 5.9 + 0.035 * (k % 3)
    rod((SX - 0.03 + 0.03 * k % 0.1, y, Z + 0.006 * k - 0.028), (SX - 0.03 + 0.03 * k % 0.1, y, Z + 0.006 * k - 0.022), 0.022, 'bl_plain', (230, 190, 80), sides=7)
Z = F + 1.53
rod((SX, 4.82, Z), (SX, 4.82, Z + 0.09), 0.09, 'bl_plain', (60, 42, 30), sides=9, end_radius=0.03)      # a toupee
for k, colour in enumerate(((180, 30, 60), (30, 30, 36))):                                             # lipsticks
    rod((SX, 5.15 + 0.08 * k, Z), (SX, 5.15 + 0.08 * k, Z + 0.09), 0.022, 'bl_steel', (230, 200, 120), sides=6)
    rod((SX, 5.15 + 0.08 * k, Z + 0.09), (SX, 5.15 + 0.08 * k, Z + 0.13), 0.016, 'bl_plain', colour, sides=6)
for dy in (-0.05, 0.05):                                                                               # a pair of spectacles
    ring = [(SX, 5.52 + dy + 0.04 * math.cos(t), Z + 0.035 + 0.03 * math.sin(t)) for t in np.arange(9) * math.pi / 4]
    for q, r in zip(ring, ring[1:]):
        rod(q, r, 0.005, 'bl_plain', (40, 40, 44), sides=3, caps=False)
rod((SX, 5.85, Z), (SX, 5.85, Z + 0.16), 0.055, 'bl_plain', (120, 190, 200), sides=8, end_radius=0.04)    # a snow globe's base
for z0, z1, r0, r1 in ((0.16, 0.19, 0.05, 0.085), (0.19, 0.25, 0.085, 0.085), (0.25, 0.29, 0.085, 0.035)):    # and its globe
    rod((SX, 5.85, Z + z0), (SX, 5.85, Z + z1), r0, 'bl_plain', (214, 236, 250), sides=9, end_radius=r1)

# ------------------------------------------------------------------------------------------------------------- the clock of the shifts
CY, CZ = 0.5, F + 3.55
n = 16
for k in range(n):
    a, b = k * 2 * math.pi / n, (k + 1) * 2 * math.pi / n
    at = lambda a, r, dx: (XB + dx, CY + r * math.cos(a), CZ + r * math.sin(a))
    m.face([at(a, 0.6, 0.06), at(b, 0.6, 0.06), at(b, 0.66, 0.06), at(a, 0.66, 0.06)], (1, 0, 0), 'bl_plain', (50, 52, 60))
    m.face([at(a, 0.66, 0), at(b, 0.66, 0), at(b, 0.66, 0.06), at(a, 0.66, 0.06)], (0, math.cos(a), math.sin(a)), 'bl_plain', (50, 52, 60))
    u0, v0, u1, v1 = BOXES['clock']
    cu, cv, ru, rv = (u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2 * 0.94, (v1 - v0) / 2 * 0.94
    # The viewer looks to -x, so +y is at their right.
    m.face([at(0, 0, 0.035), at(a, 0.61, 0.035), at(b, 0.61, 0.035)], (1, 0, 0), TEXTURE['clock'],
           uv=[(cu, cv), (cu + ru * math.cos(a), cv - rv * math.sin(a)), (cu + ru * math.cos(b), cv - rv * math.sin(b))], light=1.0)
for degrees, long, wide in ((-60, 0.32, 0.03), (90, 0.48, 0.018)):
    a = math.radians(degrees)
    rod((XB + 0.055, CY, CZ), (XB + 0.055, CY + long * math.cos(a), CZ + long * math.sin(a)), wide, 'bl_plain', (20, 20, 24), sides=4)
sign(0, XB + 0.02, -1.0, F + 2.0, 0.8, 0.7, 1, 'shifts', frame=(90, 90, 96))

# ------------------------------------------------------------------------------------------------------------- the mountains of towels
# A rack of four bays on the back wall, and before each bay a mountain in the colour of one hotel.
BAYS = (7.6, 9.7, 11.8, 13.9)
for y in [b - 1.05 for b in BAYS] + [BAYS[-1] + 1.05]:
    box((XB, y - 0.03, F), (XB + 0.6, y + 0.03, F + 2.5), 'bl_steel', (100, 104, 112), skip='x')
for z in (0.5, 1.3, 2.1):
    box((XB, BAYS[0] - 1.05, F + z), (XB + 0.6, BAYS[-1] + 1.05, F + z + 0.04), 'bl_steel', (130, 134, 142), skip='x')
block((XB, BAYS[0] - 1.08, F), (XB + 0.6, BAYS[-1] + 1.08, F + 2.5))
for k, (y, (hotel, colour)) in enumerate(zip(BAYS, HOTELS)):
    sign(0, XB + 0.62, y, F + 2.72, 1.6, 0.4, 1, 'hotel%d' % k)
    box((XB + 0.55, y - 0.82, F + 2.5), (XB + 0.6, y + 0.82, F + 2.52), 'bl_steel', (100, 104, 112))
    for z in (0.0, 0.54, 1.34, 2.14):
        for j in range(3):
            high = rng.uniform(0.3, 0.7 if z else 0.45) if z < 2 else rng.uniform(0.15, 0.3)
            yy = y - 0.66 + 0.66 * j
            box((XB + 0.08, yy - 0.27, F + z), (XB + 0.55, yy + 0.27, F + z + high), 'bl_folds', colour, tile=0.3, skip='xz',
                faces={'Z': {'texture': 'bl_cloth'}})
    # The mountain: piles of different height side by side, the highest in the middle of its back.
    for i in range(4):
        for j in range(4):
            x, yy = 9.25 + 0.46 * i, y - 0.69 + 0.46 * j
            high = 1.75 - 0.3 * i - 0.28 * abs(j - 1.5) + rng.uniform(-0.18, 0.14)
            if (i == 3 and j in (0, 3)) or high < 0.2:
                continue
            tint = tuple(int(min(255, c * rng.uniform(0.9, 1.08))) for c in colour)
            dx, dy = rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03)
            box((x - 0.21 + dx, yy - 0.21 + dy, F), (x + 0.21 + dx, yy + 0.21 + dy, F + high), 'bl_folds', tint, tile=0.34, skip='z',
                faces={'Z': {'texture': 'bl_cloth'}})
    block((9.0, y - 0.92, F), (10.9, y + 0.92, F + 1.0))
    heap(11.15, y + rng.uniform(-0.4, 0.4), F, 0.32, 0.4, 0.2, colour, 7)

# ------------------------------------------------------------------------------------------------------------- clean linen, ready to go
def cage(x, y, colour, seed):
    """A rolling cage with folded sheets and towels, 0.9 x 0.7 m."""
    r = random.Random(seed)
    for dx in (-0.45, 0.42):
        for dy in (-0.35, 0.32):
            box((x + dx, y + dy, F + 0.1), (x + dx + 0.03, y + dy + 0.03, F + 1.7), 'bl_steel', (150, 156, 164), skip='z')
    for z in (0.18, 0.68, 1.18):
        box((x - 0.45, y - 0.35, F + z), (x + 0.45, y + 0.35, F + z + 0.025), 'bl_plain', (150, 156, 164), skip='z')
        high = r.uniform(0.2, 0.42)
        box((x - 0.4, y - 0.3, F + z + 0.025), (x + 0.4, y + 0.3, F + z + high), 'bl_folds', colour if z < 1 else LINEN, tile=0.3, skip='z',
            faces={'Z': {'texture': 'bl_cloth'}})
    for dx in (-0.38, 0.38):
        for dy in (-0.28, 0.28):
            m.box((x + dx - 0.055, y + dy - 0.03, F), (x + dx + 0.055, y + dy + 0.03, F + 0.11), 'bl_plain', (40, 40, 44), skip='z')
    block((x - 0.45, y - 0.35, F), (x + 0.45, y + 0.35, F + 1.7))


for k, (x, y) in enumerate(((18.6, 8.0), (18.6, 9.2), (18.6, 10.4), (18.6, 12.2), (18.6, 13.4), (17.3, 8.0), (17.3, 9.2))):
    cage(x, y, SACKS[k % 4], 30 + k)
# The sorting table of the clean side, with sheets, and pallets of wrapped bundles.
box((15.0, 12.2, F + 0.82), (17.2, 13.3, F + 0.87), 'bl_steel', (186, 190, 196))
for x in (15.05, 17.09):
    for y in (12.25, 13.19):
        box((x, y, F), (x + 0.06, y + 0.06, F + 0.82), 'bl_steel', (90, 92, 98))
block((15.0, 12.2, F), (17.2, 13.3, F + 0.87))
for k, x in enumerate((15.35, 15.95, 16.55)):
    box((x, 12.4, F + 0.87), (x + 0.45, 13.05, F + 0.87 + 0.14 + 0.08 * k), 'bl_folds', LINEN, tile=0.3, faces={'Z': {'texture': 'bl_cloth'}})
for x, y in ((14.0, 14.4), (16.0, 14.6)):
    for k in range(3):
        box((x - 0.6 + 0.42 * k, y - 0.45, F), (x - 0.42 + 0.42 * k, y + 0.45, F + 0.1), 'bl_wood', (170, 136, 96))
    box((x - 0.62, y - 0.47, F + 0.1), (x + 0.62, y + 0.47, F + 0.13), 'bl_wood', (190, 156, 112))
    for i in range(2):
        for j in range(2):
            box((x - 0.56 + 0.58 * i, y - 0.43 + 0.45 * j, F + 0.13), (x - 0.04 + 0.58 * i, y - 0.02 + 0.45 * j, F + 0.42 + 0.14 * ((i + j) % 2)),
                'bl_cloth', (226, 230, 238))
    block((x - 0.62, y - 0.47, F), (x + 0.62, y + 0.47, F + 0.5))
cart(13.0, 10.3, False, CANVAS, LINEN, 0.3)
for k, (x, y) in enumerate(((15.9, 8.0), (15.9, 9.4))):              # a line of clean cages that waits for the truck
    cage(x, y, SACKS[(k + 1) % 4], 50 + k)
cart(14.5, 4.9, True, CANVAS, LINEN, 0.35)                                         # one more on its way, between two heaps that wait
heap(11.6, 6.3, F, 0.5, 0.42, 0.45, LINEN)
heap(14.4, 6.9, F, 0.45, 0.55, 0.4, SACKS[3])
block((11.15, 5.95, F), (12.05, 6.65, F + 0.4))
block((14.0, 6.45, F), (14.8, 7.35, F + 0.35))
# Yellow lines on the floor mark the lane of the carts to the clean side.
for x0, x1, y0, y1 in ((13.9, 13.98, 2.9, 4.2), (13.9, 13.98, 5.7, 11.2), (15.2, 15.28, 6.8, 11.2), (14.0, 14.08, -10.4, -7.4)):
    flat(x0, x1, y0, y1, F + 0.008, 1, 'bl_plain', 1.0, (232, 188, 40))
cart(12.3, 14.7, True, (120, 130, 150))

# ------------------------------------------------------------------------------------------------------------- the canteen
CN0, CN1 = 16.0, XI                          # along x
CY0 = -5.75                                  # the low wall to the goods
box((CN0, CY0, F), (CN1, CY0 + 0.1, F + 1.25), 'bl_paint', (210, 190, 150), solid=True)
box((CN0 - 0.02, CY0 - 0.02, F + 1.25), (CN1, CY0 + 0.12, F + 1.29), 'bl_wood', (120, 86, 60))
K0 = CY0 + 0.1
box((16.75, K0, F), (18.5, K0 + 0.56, F + 0.87), 'bl_wood', (172, 128, 88), solid=True)
box((16.73, K0, F + 0.87), (18.52, K0 + 0.6, F + 0.91), 'bl_plain', (90, 92, 100))
for x in (17.33, 17.92):
    box((x, K0 + 0.56, F + 0.08), (x + 0.012, K0 + 0.565, F + 0.82), 'bl_plain', (70, 48, 32))
for x in (17.2, 17.42, 17.8, 18.0):
    box((x, K0 + 0.565, F + 0.55), (x + 0.04, K0 + 0.59, F + 0.7), 'bl_steel', (200, 200, 208))
CT = F + 0.91
box((16.9, K0 + 0.08, CT), (17.4, K0 + 0.48, CT + 0.012), 'bl_steel', (200, 204, 210))                      # the sink and its tap
box((16.96, K0 + 0.16, CT + 0.012), (17.34, K0 + 0.44, CT + 0.016), 'bl_plain', (80, 84, 92))
rod((17.15, K0 + 0.07, CT), (17.15, K0 + 0.07, CT + 0.24), 0.016, 'bl_steel', sides=6)
rod((17.15, K0 + 0.07, CT + 0.24), (17.15, K0 + 0.24, CT + 0.22), 0.014, 'bl_steel', sides=6)
rod((17.75, K0 + 0.28, CT), (17.75, K0 + 0.28, CT + 0.2), 0.1, 'bl_steel', (220, 222, 228), sides=10, end_radius=0.08)     # the kettle
rod((17.75, K0 + 0.34, CT + 0.11), (17.75, K0 + 0.45, CT + 0.19), 0.02, 'bl_steel', sides=5)
rod((17.75, K0 + 0.22, CT + 0.2), (17.75, K0 + 0.34, CT + 0.2), 0.016, 'bl_plain', (30, 30, 34), sides=5)
for k, colour in enumerate(((200, 60, 40), (240, 236, 220), (60, 110, 90))):
    rod((18.1 + 0.14 * k, K0 + 0.2 + 0.1 * (k % 2), CT), (18.1 + 0.14 * k, K0 + 0.2 + 0.1 * (k % 2), CT + 0.095), 0.04, 'bl_plain', colour, sides=6)
box((16.05, K0 + 0.02, F), (16.67, K0 + 0.62, F + 1.55), 'bl_plain', (232, 230, 218), solid=True)          # the fridge
box((16.05, K0 + 0.62, F + 1.05), (16.67, K0 + 0.624, F + 1.07), 'bl_plain', (110, 110, 110))
for z0, z1 in ((0.62, 0.95), (1.15, 1.42)):
    box((16.56, K0 + 0.62, F + z0), (16.6, K0 + 0.66, F + z1), 'bl_steel', (180, 182, 190))
TAB = (17.7, -3.3)
rod((TAB[0], TAB[1], F + 0.71), (TAB[0], TAB[1], F + 0.75), 0.45, 'bl_plain', (214, 208, 190), sides=14)
rod((TAB[0], TAB[1], F), (TAB[0], TAB[1], F + 0.71), 0.05, 'bl_steel', (90, 92, 98))
rod((TAB[0], TAB[1], F), (TAB[0], TAB[1], F + 0.03), 0.28, 'bl_steel', (90, 92, 98), sides=10)
block((TAB[0] - 0.42, TAB[1] - 0.42, F), (TAB[0] + 0.42, TAB[1] + 0.42, F + 0.75))
chair(TAB[0] - 1.05, TAB[1], 0)
chair(TAB[0] + 1.05, TAB[1], 180)
sets.cup(p, (TAB[0] - 0.2, TAB[1] + 0.1, F + 0.75), 30, (60, 100, 170), mug=True)
rod((TAB[0] - 0.2, TAB[1] + 0.1, F + 0.75), (TAB[0] - 0.2, TAB[1] + 0.1, F + 0.845), 0.038, 'bl_plain', (60, 100, 170), sides=9,
    caps=False, inside=True)                                                             # the inner side of the mug
rod((TAB[0] + 0.15, TAB[1] - 0.12, F + 0.75), (TAB[0] + 0.15, TAB[1] - 0.12, F + 0.765), 0.13, 'bl_plain', (240, 240, 236), sides=12)
box((TAB[0] + 0.07, TAB[1] - 0.17, F + 0.765), (TAB[0] + 0.23, TAB[1] - 0.07, F + 0.8), 'bl_plain', (206, 150, 80))

# ------------------------------------------------------------------------------------------------------------- the office
OX, OY0, OY1, OH = 15.7, 2.35, 6.45, F + 2.7
ODOOR = (2.65, 3.54)                         # along y, in the wall to the hall
OFF = (214, 196, 160)
# The wall to the hall: low wall, window and door. The wall to the entrance: low wall and window. The far wall is closed.
plane(0, OX, OY0, OY1, F, OH, -1, 'bl_paint', [(ODOOR[0], ODOOR[1], F - 0.1, F + 2.07), (3.8, 6.2, F + 1.0, F + 2.3)], colour=OFF)
plane(0, OX + 0.1, OY0 + 0.1, OY1 - 0.1, F, OH, 1, 'bl_paint', [(ODOOR[0], ODOOR[1], F - 0.1, F + 2.07), (3.8, 6.2, F + 1.0, F + 2.3)], colour=OFF)
plane(1, OY0, OX, XI, F, OH, -1, 'bl_paint', [(16.2, 18.9, F + 1.0, F + 2.3)], colour=OFF)
plane(1, OY0 + 0.1, OX + 0.1, XI, F, OH, 1, 'bl_paint', [(16.2, 18.9, F + 1.0, F + 2.3)], colour=OFF)
plane(1, OY1, OX, XI, F, OH, 1, 'bl_paint', colour=OFF)
plane(1, OY1 - 0.1, OX + 0.1, XI, F, OH, -1, 'bl_paint', colour=OFF)
flat(OX, XI, OY0, OY1, OH, 1, 'bl_ceil', 2.0, (120, 118, 112))
flat(OX + 0.1, XI, OY0 + 0.1, OY1 - 0.1, OH - 0.04, -1, 'bl_ceil', 1.5, (230, 224, 210))
flat(OX + 0.1, XI, OY0 + 0.1, OY1 - 0.1, F + 0.005, 1, 'bl_cloth', 1.0, (130, 96, 84))
for y, facing in ((ODOOR[0], 1), (ODOOR[1], -1)):
    plane(1, y, OX, OX + 0.1, F, F + 2.07, facing, 'bl_wood', tile=1.0, colour=(120, 90, 66))
flat(OX, OX + 0.1, ODOOR[0], ODOOR[1], F + 2.07, -1, 'bl_wood', 1.0, (120, 90, 66))
for x0, x1, y0, y1 in ((OX - 0.02, OX + 0.12, 3.8, 6.2), (16.2, 18.9, OY0 - 0.02, OY0 + 0.12)):
    box((x0, y0, F + 0.95), (x1, y1, F + 1.01), 'bl_wood', (130, 96, 68))
    along_x = x1 - x0 > 1
    length = x1 - x0 if along_x else y1 - y0
    for k in range(3):                                                              # the frame and one bar
        at = (x0 if along_x else y0) + (length - 0.05) * k / 2
        low = (at, OY0, F + 1.0) if along_x else (OX, at, F + 1.0)
        high = (at + 0.05, OY0 + 0.1, F + 2.3) if along_x else (OX + 0.1, at + 0.05, F + 2.3)
        box(low, high, 'bl_wood', (130, 96, 68))
    box((x0, y0, F + 2.3), (x1, y1, F + 2.34), 'bl_wood', (130, 96, 68))
    y_, x_ = OY0 + 0.05, OX + 0.05
    pane = [(x0, y_, F + 1.0), (x1, y_, F + 1.0), (x1, y_, F + 2.3), (x0, y_, F + 2.3)] if along_x else \
        [(x_, y0, F + 1.0), (x_, y1, F + 1.0), (x_, y1, F + 2.3), (x_, y0, F + 2.3)]
    g.face(pane, (0, -1, 0) if along_x else (-1, 0, 0), CLEAR, fit=True, light=1.0)
    g.solid((x0, y_ - 0.02, F + 1.0) if along_x else (x_ - 0.02, y0, F + 1.0), (x1, y_ + 0.02, F + 2.3) if along_x else (x_ + 0.02, y1, F + 2.3))
sign(0, OX - 0.012, 3.1, F + 2.35, 0.8, 0.2, -1, 'office')
# The desk along the far wall, under the lists, with the chair before it.
DY = OY1 - 0.1
box((16.4, DY - 0.75, F + 0.72), (18.3, DY - 0.02, F + 0.76), 'bl_wood', (160, 112, 76))
box((16.44, DY - 0.71, F), (16.9, DY - 0.04, F + 0.72), 'bl_wood', (130, 92, 62))
box((18.22, DY - 0.71, F), (18.26, DY - 0.04, F + 0.72), 'bl_wood', (130, 92, 62))
block((16.4, DY - 0.75, F), (18.3, DY, F + 0.76))
block((17.85, DY - 0.5, F + 0.76), (18.15, DY - 0.2, F + 1.15))
DESK = (17.55, DY - 1.0)
chair(DESK[0], DESK[1], 90)
box((16.63, DY - 0.42, F + 0.76), (16.87, DY - 0.2, F + 0.82), 'bl_plain', (40, 40, 44), skip='z')      # a black telephone
box((16.61, DY - 0.36, F + 0.84), (16.89, DY - 0.3, F + 0.88), 'bl_plain', (40, 40, 44))
box((17.3, DY - 0.55, F + 0.76), (17.75, DY - 0.2, F + 0.772), 'bl_plain', (60, 100, 70))              # the ledger
box((17.33, DY - 0.52, F + 0.772), (17.72, DY - 0.23, F + 0.776), 'bl_plain', (240, 236, 214))
rod((18.05, DY - 0.3, F + 0.76), (18.05, DY - 0.3, F + 1.05), 0.012, 'bl_steel', sides=5)               # a lamp
rod((18.05, DY - 0.3, F + 1.02), (17.9, DY - 0.42, F + 1.1), 0.09, 'bl_plain', (46, 90, 70), sides=8, end_radius=0.03)
sign(1, DY - 0.012, 17.0, F + 1.55, 0.75, 0.75, -1, 'board', frame=(100, 72, 50))
sign(1, DY - 0.012, 18.35, F + 1.6, 0.9, 0.45, -1, 'photo', frame=(100, 72, 50))
box((18.8, DY - 0.62, F), (19.35, DY - 0.02, F + 1.3), 'bl_plain', (130, 140, 130), solid=True)       # the filing cabinet
for z in (0.3, 0.72, 1.12):
    box((18.95, DY - 0.645, F + z), (19.2, DY - 0.62, F + z + 0.04), 'bl_steel', (200, 200, 208))

# ------------------------------------------------------------------------------------------------------------- the boiler room
BY_C = -10.9
rod((1.4, BY_C, F + 1.25), (5.4, BY_C, F + 1.25), 0.95, 'bl_plain', (96, 56, 44), sides=14)
for x in (1.9, 3.4, 4.9):
    rod((x, BY_C, F + 1.25), (x + 0.12, BY_C, F + 1.25), 0.98, 'bl_steel', (90, 92, 98), sides=14)
# Rows of rivets beside the bands and around the front plate, and the seams along the belly.
def rivet(x, y, z, colour=(176, 170, 160)):
    box((x - 0.018, y - 0.018, z - 0.018), (x + 0.018, y + 0.018, z + 0.018), 'bl_steel', colour)


for k in range(14):
    a = 2 * math.pi * (k + 0.5) / 14
    for x in (1.82, 3.32, 4.82, 5.29):
        rivet(x, BY_C + 0.925 * math.cos(a), F + 1.25 + 0.925 * math.sin(a))
    rivet(5.41, BY_C + 0.82 * math.cos(a), F + 1.25 + 0.82 * math.sin(a))
for a in (math.radians(38), math.radians(142)):
    y, z = BY_C + 0.955 * math.cos(a), F + 1.25 + 0.955 * math.sin(a)
    for x0, x1 in ((1.45, 1.9), (2.02, 3.4), (3.52, 4.9), (5.02, 5.38)):
        rod((x0, y, z), (x1, y, z), 0.014, 'bl_steel', (110, 104, 100), sides=4)
for x in (2.0, 4.5):
    box((x, BY_C - 0.75, F), (x + 0.3, BY_C + 0.75, F + 0.5), 'bl_plain', (60, 60, 66))
block((1.4, BY_C - 0.95, F), (5.4, BY_C + 0.95, F + 2.2))
box((5.4, BY_C - 0.35, F + 0.6), (5.75, BY_C + 0.35, F + 1.2), 'bl_plain', (50, 52, 60))               # the burner
block((5.4, BY_C - 0.4, F), (5.8, BY_C + 0.4, F + 1.3))
box((5.75, BY_C - 0.12, F + 0.82), (5.76, BY_C + 0.12, F + 0.98), 'bl_plain', (250, 150, 40), skip='x', light=1.4)
# One gauge with its needle in the red, and a level glass beside it.
rod((5.4, BY_C - 0.3, F + 1.75), (5.5, BY_C - 0.3, F + 1.75), 0.2, 'bl_steel', (150, 140, 110), sides=12)
ring = [(math.cos(2 * math.pi * k / 12), math.sin(2 * math.pi * k / 12)) for k in range(12)]
m.face([(5.506, BY_C - 0.3 + 0.18 * u, F + 1.75 + 0.18 * v) for u, v in ring], (1, 0, 0), 'bl_dial',
       uv=[(0.5 + 0.5 * u, 0.5 - 0.5 * v) for u, v in ring])
rod((5.515, BY_C - 0.3, F + 1.75), (5.515, BY_C - 0.17, F + 1.80), 0.007, 'bl_plain', (30, 30, 30), sides=3)
box((5.4, BY_C + 0.3, F + 1.35), (5.47, BY_C + 0.36, F + 1.95), 'bl_plain', (200, 224, 236))
for z in (1.33, 1.93):
    box((5.38, BY_C + 0.27, F + z), (5.49, BY_C + 0.39, F + z + 0.05), 'bl_steel', (90, 92, 98))
rod((3.4, BY_C, F + 2.15), (3.4, BY_C, F + 2.75), 0.14, 'bl_plain', (214, 210, 200), sides=8)
# Through the wall and up to the steam line of the washers.
rod((3.4, BY_C, F + 2.75), (XB + 0.55, BY_C, F + 2.75), 0.13, 'bl_plain', (214, 210, 200), sides=8)
rod((XB + 0.55, BY_C, F + 2.75), (XB + 0.55, BY_C, F + 4.35), 0.13, 'bl_plain', (214, 210, 200), sides=8)
rod((2.4, BY_C, F + 2.15), (2.4, BY_C, BC), 0.2, 'bl_steel', (90, 90, 96), sides=8, caps=False)          # the flue
box((0.0, BY - 0.5, F), (1.1, BY - 0.04, F + 0.9), 'bl_wood', (140, 104, 72), solid=True)                # a bench with tools
# A red toolbox: the box, its lid, two latches and a handle.
box((0.13, BY - 0.40, F + 0.9), (0.57, BY - 0.18, F + 1.03), 'bl_plain', (170, 50, 40))
box((0.11, BY - 0.42, F + 1.03), (0.59, BY - 0.16, F + 1.08), 'bl_plain', (132, 34, 28))
for x in (0.21, 0.45):
    box((x, BY - 0.433, F + 0.99), (x + 0.04, BY - 0.42, F + 1.055), 'bl_steel', (200, 200, 206))
for a, b in (((0.25, 1.08), (0.28, 1.14)), ((0.28, 1.14), (0.42, 1.14)), ((0.42, 1.14), (0.45, 1.08))):
    rod((a[0], BY - 0.29, F + a[1]), (b[0], BY - 0.29, F + b[1]), 0.014, 'bl_steel', (60, 62, 68), sides=4)
box((0.66, BY - 0.245, F + 0.9), (0.72, BY - 0.135, F + 0.97), 'bl_steel', (90, 92, 98))       # the head of a hammer
rod((0.69, BY - 0.24, F + 0.925), (0.69, BY - 0.48, F + 0.925), 0.018, 'bl_wood', sides=5)
rod((0.75, BY - 0.3, F + 0.92), (1.0, BY - 0.2, F + 0.92), 0.025, 'bl_steel', sides=5)
rod((6.9, BY - 0.35, F), (6.9, BY - 0.35, F + 0.3), 0.16, 'bl_plain', (240, 196, 40), sides=10, end_radius=0.2)    # mop and bucket
rod((6.9, BY - 0.35, F + 0.15), (7.25, BY - 0.04, F + 1.45), 0.018, 'bl_wood', sides=5)
block((6.7, BY - 0.55, F), (7.1, BY - 0.15, F + 0.35))
sign(1, BY - 0.012, 4.0, F + 2.45, 1.0, 0.25, -1, 'steam')


def lamp(x, y, z, long=1.6, hang=None):
    """A strip light, along y."""
    m.box((x - 0.14, y - long / 2, z), (x + 0.14, y + long / 2, z + 0.09), 'bl_steel', (150, 154, 158), skip='z')
    m.face([(x - 0.14, y - long / 2, z), (x + 0.14, y - long / 2, z), (x + 0.14, y + long / 2, z), (x - 0.14, y + long / 2, z)], (0, 0, -1),
           'bl_lamp', uv=[(0, 0), (1, 0), (1, 1), (0, 1)], light=1.5)
    if hang:
        for dy in (-long / 2 + 0.15, long / 2 - 0.15):
            rod((x, y + dy, z + 0.09), (x, y + dy, hang), 0.01, 'bl_steel', (80, 82, 88), sides=3, caps=False)


for x in (10.6, 15.6):
    for y in (-12.2, -6.6, 0.4, 7.6, 12.6):
        if not (x > 15 and 2 < y < 7):
            lamp(x, y, F + 4.55, 1.8, CL)
lamp(17.6, 4.4, OH - 0.14, 1.4)
lamp(3.0, -13.0, BC - 0.09, 1.2)
m.make()
g.make(glass=True)
p.wall_sign([SG.mesh.part()], (0, 0, 0), name='ar_bl_sign')

# The washing in the drum that turns: a model of its own, with its origin in the axis.
D = sets.Set(p, 'drum', (0, 0, 0), 270, 0)
drum_origin = (FACE + 0.02, WASHERS[TURNING], AXIS)
drum_front(WASHERS[TURNING], [SACKS[0], LINEN, SACKS[2], LINEN, SACKS[3], SACKS[1]], D.mesh, drum_origin)
drum = p.make([D.mesh.part()], drum_origin, name='ar_bl_drum')
moving.turn(p, drum, 'x', 130)

# ------------------------------------------------------------------------------------------------------------- the doors
p.door('shop', (DOOR_X, HINGE, F), 90)
p.door('office', (OX + 0.05, ODOOR[0] - 0.03, F), 90)
p.door('steel', (XB - 0.06, boiler_door[0] - 0.03, F), 90)
p.door('push', (BACK_DOOR[0] - 0.03, -15.52, F), 0)
p.door('push', (BACK_DOOR[1] + 0.03, -15.52, F), 180)

p.opening((XI, GATE_IN[0], F), (GATE_X, GATE_IN[1], OPEN_TOP), axis=0)
p.opening((XI, jambs[1], F), (GATE_X, jambs[2], F + 2.39), axis=0)
p.opening((XI, jambs[0], F), (GATE_X, HINGE - 0.02, DOOR_TOP), axis=0)
p.opening((XI, HINGE + 1.52, F), (GATE_X, jambs[3], DOOR_TOP), axis=0)
p.opening((XI, jambs[1], F + 2.48), (GATE_X, jambs[2], DOOR_TOP), axis=0)
p.opening((BACK_DOOR[0], OUT_S, F), (BACK_DOOR[1], YS, F + 2.07), axis=1)

# ------------------------------------------------------------------------------------------------------------- the zone and the sound
a, b = W(BX - 0.2, YS - 0.2, F - 1), W(FRONT + 0.1, YN + 0.2, CL + 0.4)
low, high = np.minimum(a, b), np.maximum(a, b)
p.ini = '''[Indoor.BigLaundryLV]
; a warehouse that never had an enex
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
NameText=Billow Linen Service
Sky=4
Windows=1
''' % (*low, *high)

music.add(p, 'radio', (RADIO[0] + 0.12, RADIO[1], F + 0.9), 'Radio Los Santos', hours=(0, 24), volume=0.35, reach=18,
          doors=[(19.6, (DOOR[0] + DOOR[1]) / 2, F), (19.6, (GATE_IN[0] + GATE_IN[1]) / 2, F)])

# ------------------------------------------------------------------------------------------------------------- the people and their shifts
# Three people. Dot sings with the radio whenever it plays: the animation at the table is "talk".
h = life.Home(p)
for name, x, y in (('street', 22.5, 0.4), ('step', 20.6, 0.4), ('in', 18.4, 0.4), ('lane', 15.0, 0.4), ('cross', 15.6, -2.4),
                   ('gap', 12.4, -2.6), ('ironer_end', 14.6, 0.5), ('washers', 11.0, -2.6), ('wash_front', 11.0, -7.4),
                   ('feed_way', 8.9, -2.4), ('canteen', 15.6, -2.6), ('chair_way', 17.0, -2.2), ('south', 15.45, -6.7), ('scale', 16.6, -7.3),
                   ('clean', 14.8, 1.8), ('clean2', 13.2, 7.4), ('towels', 11.9, 8.6), ('sorting', 15.2, 11.2), ('found', 9.6, 4.8),
                   ('found_way', 12.4, 4.8), ('west', 12.7, -2.5)):
    h.point(name, x, y, F)
h.link('street', 'step', 'in', 'lane', 'cross', 'gap', 'washers', 'wash_front')
h.link('washers', 'feed_way')
h.link('gap', 'west')
h.link('cross', 'canteen', 'chair_way')
h.link('cross', 'south', 'scale')
h.link('lane', 'ironer_end')
h.link('lane', 'clean', 'found_way', 'found')
h.link('found_way', 'clean2', 'towels')
h.link('clean2', 'sorting')
h.spot('washer', 'wash_front', (FACE + 0.95, WASHERS[TURNING]), (-1, 0), 'look', F)
h.spot('feed', 'feed_way', (8.85, 0.5), (1, 0), 'wash', F)
h.spot('folds', 'ironer_end', (14.45, 0.5), (-1, 0), 'look', F)
h.spot('sorting', 'sorting', (16.1, 11.65), (0, 1), 'stand', F)
h.spot('stool_w', 'west', STOOLS[1], (1, 0), 'at_table', F, up=0.12)
h.spot('sing', 'cross', (15.75, -4.4), (-1, 0), 'talk', F)
h.spot('canteen', 'chair_way', (TAB[0] - 1.05, TAB[1]), (1, 0), 'eat', F, up=0.08)
h.spot('scale', 'scale', (16.6, -7.3), (1, 0), 'stand', F)
h.spot('found', 'found', (9.3, 4.6), (-1, 0), 'look', F)
h.away(22.5, -22.0, F)
h.away(22.5, 23.0, F)
h.person(12, 'woman', {6: 'feed', 9: 'sing', 11: 'washer', 12: 'canteen', 13: 'sing', 16: 'folds', 18: 'out'})   # Dot, who sings
h.person(40, 'woman', {2: 'out', 14: 'sorting', 17: 'found', 18: 'feed', 20: 'stool_w', 22: 'folds'})   # Lupe
h.person(161, 'man', {10: 'out', 22: 'scale', 23: 'washer', 1: 'canteen', 2: 'sorting', 4: 'feed', 6: 'stool_w'})   # Augie

p.explain('courthsewin_128 is still painted glass', 'the long side window goes on behind the back wall of the hall, where the store of the '
          'building is closed. Our part of it, and both front windows, are real')

# ------------------------------------------------------------------------------------------------------------- what must work
p.street = W(23.0, 0.4, F + 0.3)
p.goals = {name: W(x, y, F + 0.1) for name, (x, y) in (
    ('inside the front door', (18.4, 0.4)), ('at the gate', (18.6, -9.0)), ('at the washers', (11.0, -7.4)), ('behind the iron', (8.8, -2.3)),
    ('at the found wall', (9.4, 4.8)), ('at the towels', (12.0, 10.6)), ('at the cages', (16.2, 10.6)), ('at the folding table', (15.4, -4.4)),
    ('at the canteen', (16.6, -2.4)), ('at the desk', (17.0, 4.2)), ('in the boiler room', (6.6, -13.0)), ('at the tools', (0.7, -10.2)),
    ('outside the back door', (2.2, -19.0)))}
EYES = [W(x, y, F + 1.7) for x, y in ((18.4, 0.4), (15.0, 0.4), (15.0, -2.5), (16.0, -9.0), (18.5, -10.5), (11.0, -7.0), (11.0, -13.6), (8.7, -2.6),
                                      (9.4, 4.8), (12.5, 9.0), (16.0, 10.8), (12.0, 14.8), (17.5, 4.0), (17.2, -2.4), (6.8, -13.5), (0.8, -13.0),
                                      (15.0, 14.5))]

VIEWS = {   # name: (eye, target) in the frame of the building
    'street': ((38.0, -9.0, F + 4.0), (20.0, -1.0, F + 1.8)),
    'door': ((19.2, 0.4, F + 1.9), (9.0, 0.4, F + 1.4)),
    'gate': ((25.0, -10.0, F + 1.8), (12.0, -10.0, F + 1.4)),
    'washers': ((14.8, -2.6, F + 2.3), (8.5, -10.0, F + 1.3)),
    'ironer': ((15.6, -2.2, F + 2.5), (10.8, 1.4, F + 0.9)),
    'feed': ((8.5, -3.2, F + 1.9), (11.6, 1.6, F + 0.9)),
    'found': ((11.2, 4.8, F + 1.75), (8.0, 4.8, F + 1.7)),
    'ticket': ((9.3, 4.1, F + 1.8), (8.0, 4.1, F + 1.75)),
    'towels': ((15.0, 6.9, F + 2.6), (8.5, 11.8, F + 1.0)),
    'clean': ((12.4, 7.0, F + 2.6), (18.6, 12.0, F + 0.8)),
    'folding': ((16.4, -1.2, F + 2.1), (13.4, -4.8, F + 0.8)),
    'canteen': ((15.2, -1.2, F + 2.0), (18.2, -5.0, F + 0.9)),
    'office_glass': ((13.0, 0.6, F + 1.8), (18.0, 5.0, F + 1.2)),
    'office': ((16.0, 2.7, F + 2.1), (18.0, 6.3, F + 1.0)),
    'boiler': ((7.6, -14.7, F + 2.2), (2.0, -10.0, F + 0.9)),
    'backdoor': ((6.0, -23.0, F + 2.0), (2.0, -15.6, F + 1.2)),
    'window': ((24.0, 7.5, F + 1.8), (17.0, 3.0, F + 1.2)),
    'ribbon': ((13.0, 22.0, F + 1.8), (13.0, 14.0, F + 1.2)),
}


def picture(name, size=(800, 500), fov=75, **options):
    return scene.picture(p.things(), W(*VIEWS[name][0]), W(*VIEWS[name][1]), size, fov, **options)


def plan(size=(1700, 1700), swings=True):
    """The place from above, cut below the ceilings."""
    return scene.picture(p.things(), W(9.8, 0.0, 34.0), W(9.799, 0.0, F), size, 58, cut=p.building.position[2] + F + 2.4,
                         swings=p if swings else None)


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
    wanted = [q for q in sys.argv[1:] if q in VIEWS or q == 'plan']
    if wanted:
        for name in wanted:
            (plan() if name == 'plan' else picture(name, (1600, 1000))).save(os.path.join(tmp, name + '.png'))
    else:
        if 'pictures' not in sys.argv[1:]:
            problems = sets.clashes(p) + p.check(EYES)
            print('\n'.join(problems) or 'every check passed')
            folder = p.save()
        contact([picture(n) for n in ('door', 'washers', 'ironer', 'towels', 'found', 'street')]).save(os.path.join(folder, 'progress.png'))
        plan().save(os.path.join(folder, 'plan.png'))
    print(folder)
