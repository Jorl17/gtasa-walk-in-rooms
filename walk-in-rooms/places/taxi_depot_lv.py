"""The depot of the Nightjar Cab Co., a small night company of Las Venturas, in the warehouse vgswrehse05 west of the Strip.

The building is 40 x 32.5 m and nobody could enter it. We use its west front only. Inside, in the frame of the building (the street
is at -x):

    garage          behind the south roller door, which stands open: a free bay for a car, and cab 4 on stands with its bonnet up
    hall            behind the glass door: the bench for people who wait, the drinks machine, the way to the other rooms
    office          behind glass, at the south window: the dispatcher, the map, the keys
    drivers' room   behind the north window: a sofa before the television, a card table, lockers, lost property

The story, for those who look: the key of cab 7 hangs under dust, the night list has a dash beside 7, and a note from Eddie under
the keys asks to keep 7 warm."""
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
import life
import music
import pictures
import scene
import sets
import txd
from place import Place

p = Place('TaxiDepotLV', 'vgswrehse05', (1727.7, 950.5), 100100)
B = p.building
assert np.allclose(B.rows, np.eye(3)), 'the building is turned now'
rng = random.Random(7)

# ------------------------------------------------------------------------------------------------------------- the measures
F = -3.32                                   # our floor. The yard outside is at -3.39
FRONT = -19.99                              # the outer face of the front wall
XI = -19.50                                 # the inner face of our front wall
XB, XG = -12.5, -10.2                       # the back wall of the rooms, and of the deeper garage
GS, GN = -15.2, -6.45                       # the south and north wall of the garage
OS, ON = -6.35, -2.45                       # the office
HS, HN = -2.31, 1.45                        # the hall
DS, DN = 1.55, 9.2                          # the drivers' room
OX = -15.6                                  # the back wall of the office
CL = F + 3.0                                # the ceiling of the rooms
CG = 2.65                                   # the ceiling of the garage, under the roof at 3.41
GATE = (-15.0, -6.54)                       # the south roller door, as the model has it
GATE_TOP = 2.01
DOOR = (-2.05, 1.24)                        # the painted glass door with its side panes
GLASS_TOP = -0.75
SILL, HIGH = -2.26 - F, 1.51                # the windows, from our floor
WIN_S, WIN_N = (-6.1, -2.58), (1.78, 5.24)
WIN_G = (-18.51, -10.24)                      # along x, in the south side of the building, for the garage
OUT_S = -16.23                               # the outer face of the south side
EDGE = 0.006                                 # a hole in the building is this much larger than what we build into it

# ------------------------------------------------------------------------------------------------------------- textures
for name, archive, texture in (
        ('td_conc', 'int_kbsgarage3', 'bow_abattoir_conc2'), ('td_block', 'genintwarehsint3', 'lightwallba256'),
        ('td_ceil', 'genintwarehsint3', 'sjmlawarwall5'), ('td_plate', 'genintwarehsint3', 'metpat64'),
        ('td_stripe', 'genintwarehsint3', 'ws_carparkwall2'), ('td_roller', 'int_kbsgarage3', 'gragedoorkb2'),
        ('td_locker', 'genintwarehsint3', 'metaldoor01_256'), ('td_check', 'genintwarehsint3', 'lastat97'),
        ('td_tyre', 'int_kbsgarage3', 'kb_tyre'), ('td_tool', 'genintintgarage2', 'tool_store'),
        ('td_box', 'genintintgarage2', 'cardboxes_128'), ('td_comp', 'genintintgarage2', 'compressor'),
        ('td_paint', 'genintint711_1', 'cj_white_wall2'), ('td_wood', 'cj_kitchen', 'cj_wood1'),
        ('td_dark', 'cj_kitchen', 'cj_wood5'), ('td_steel', 'cj_office', 'chromepipe2_64hv'),
        ('td_file', 'cj_office', 'cj_file'), ('td_carpet', 'dr_gsnew', 'mp_motel_carpet1'),
        ('td_panel', 'contachou1_lae2', 'mp_apt1_woodpanel'), ('td_tile', 'mp_policesf', 'mp_cop_ceilingtile'),
        ('td_lamp', 'int_policea03a', 'striplight1'), ('td_cork', 'mp_policesf', 'mp_cop_pinboard')):
    p.texture(name, like=(archive, texture))
fabric = np.asarray(txd.decode(txd.find('cj_office', 'blue_fabric')).convert('L'), float)
p.texture('td_cloth', Image.fromarray(np.clip(fabric * 190 / fabric.mean(), 0, 255).astype(np.uint8)).convert('RGB').resize((64, 64)), plain=True)
p.texture('td_plain', Image.new('RGB', (8, 8), (236, 236, 236)), plain=True)


def font(name, size):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def centred(d, at, text, f, fill, width):
    """Text in the middle of a point, made smaller until it fits the width."""
    size = f.size
    while d.textlength(text, font=f) > width:
        size -= 2
        f = ImageFont.truetype(f.path, size)
    d.text(at, text, font=f, fill=fill, anchor='mm')


def sign(name, size, ground, lines, border=None):
    """lines: (text, y, height of the letters, colour, font)."""
    im = Image.new('RGB', size, ground)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((8, 8, size[0] - 9, size[1] - 9), outline=border, width=6)
    for text, y, high, colour, face in lines:
        centred(d, (size[0] / 2, y), text, font(face, high), colour, size[0] * 0.88)
    return p.texture(name, im)


TEAL, CREAM, INK = (24, 92, 96), (240, 228, 196), (34, 30, 28)
PAPER, BLUE_INK = (236, 232, 214), (30, 44, 110)
sign('td_name', (1024, 256), TEAL, [('NIGHTJAR CAB CO.', 100, 130, CREAM, 'ariblk'), ('ALL NIGHT  -  EVERY NIGHT', 200, 56, (232, 196, 90), 'arialbd')], CREAM)
sign('td_fares', (512, 512), PAPER, [('FARES', 60, 70, TEAL, 'ariblk'), ('Flag drop ............ $1.50', 150, 40, INK, 'courbd'),
                                    ('Each mile ............ $1.20', 205, 40, INK, 'courbd'), ('Waiting, a minute .... $0.25', 260, 40, INK, 'courbd'),
                                    ('Airport .............. $12', 315, 40, INK, 'courbd'), ('Night rate, 10 to 6: add 20%', 400, 34, INK, 'arialbd'),
                                    ('No cheques.', 455, 34, (150, 30, 20), 'arialbd')], TEAL)
# The night list on the clipboard of the dispatcher and, large, on the wall of the office.
night = Image.new('RGB', (512, 512), PAPER)
d = ImageDraw.Draw(night)
centred(d, (256, 46), 'TONIGHT', font('ariblk', 54), INK, 470)
d.line((30, 88, 482, 88), fill=INK, width=4)
for k, (cab, who) in enumerate((('1', 'Ruby'), ('3', 'Otis  (airport 1:40)'), ('4', 'on the stands - Hector'), ('5', 'Marco'), ('6', 'Lou, until 2'), ('7', '- - - -'))):
    y = 130 + 62 * k
    d.text((40, y), cab, font=font('ariblk', 36), fill=INK, anchor='lm')
    d.text((110, y), who, font=font('Inkfree' if cab != '7' else 'ariblk', 40), fill=BLUE_INK, anchor='lm')
    d.line((30, y + 30, 482, y + 30), fill=(160, 160, 150), width=2)
p.texture('td_night', night)
# Tags above the keys.
tags = Image.new('RGB', (512, 128), (214, 204, 170))
d = ImageDraw.Draw(tags)
for k, n in enumerate('12345678'):
    d.text((32 + 64 * k, 64), n, font=font('ariblk', 76), fill=INK, anchor='mm')
p.texture('td_tags', tags)
sign('td_keys', (512, 128), (60, 44, 32), [('SIGN OUT YOUR KEY', 64, 52, CREAM, 'arialbd')])
note = Image.new('RGB', (512, 384), (246, 238, 208))
d = ImageDraw.Draw(note)
for k, line in enumerate(('The bridge is still up.', 'So am I, mostly.', 'Keep 7 warm for me.')):
    centred(d, (256, 80 + 78 * k), line, font('Inkfree', 50), BLUE_INK, 470)
d.text((470, 330), '- Eddie, 1988', font=font('Inkfree', 42), fill=BLUE_INK, anchor='rm')
p.texture('td_note', note.resize((512, 512), Image.LANCZOS))
p.texture('td_card', pictures.photo((-2960.0, 1330.0, 70.0), (-2680.0, 1700.0, 60.0), (256, 192), radius=600, old=False).convert('RGB').resize((256, 256)))
sign('td_envelope', (512, 256), (224, 206, 160), [('RING - back seat, cab 3', 90, 54, BLUE_INK, 'Inkfree'), ('4 Nov. Nobody rang.', 140, 54, BLUE_INK, 'Inkfree'),
                                                 ('- R.', 205, 50, BLUE_INK, 'Inkfree')])
sign('td_lost', (512, 128), PAPER, [('LOST PROPERTY - 90 DAYS', 64, 50, INK, 'arialbd')], INK)
sign('td_flam', (512, 256), (244, 240, 226), [('Paid his fare.', 80, 70, BLUE_INK, 'Inkfree'), ('No tip.', 180, 70, BLUE_INK, 'Inkfree')])
sign('td_party', (512, 512), (240, 232, 204), [('Christmas party', 130, 60, BLUE_INK, 'Inkfree'), ('Dec 19, after shift.', 250, 56, BLUE_INK, 'Inkfree'),
                                            ('Bring a chair.  - Dee', 380, 56, BLUE_INK, 'Inkfree')])
cal = Image.new('RGB', (256, 256), (238, 232, 214))
d = ImageDraw.Draw(cal)
d.rectangle((0, 0, 255, 60), fill=TEAL)
centred(d, (128, 30), 'NOVEMBER 1992', font('arialbd', 30), CREAM, 236)
for k in range(30):
    x, y = 14 + (k % 7) * 33, 78 + (k // 7) * 34
    d.text((x + 14, y + 10), str(k + 1), font=font('arial', 18), fill=INK, anchor='mm')
    if k == 13:
        d.ellipse((x, y - 4, x + 29, y + 25), outline=(200, 30, 20), width=3)
p.texture('td_cal', cal)
# The map of the city from the radar pictures of the game.
LOW_XY, HIGH_XY = (850, 620), (2950, 2950)
city = pictures.state_map(LOW_XY, HIGH_XY, (512, 560))
full = Image.new('RGB', (512, 640), (232, 226, 205))
full.paste(city, (0, 60))
d = ImageDraw.Draw(full)
centred(d, (256, 30), 'LAS VENTURAS  -  CAB ZONES', font('arialbd', 30), INK, 480)
for x, y, text in ((1680, 1450, 'AIRPORT'), (2180, 1500, 'THE STRIP'), (1800, 2250, 'NORTH'), (2500, 1000, 'EAST')):
    u, v = pictures.on_map(x, y, LOW_XY, HIGH_XY, (512, 560))
    w = d.textlength(text, font=font('arialbd', 24)) / 2 + 5
    d.rectangle((u - w, v + 60 - 16, u + w, v + 60 + 16), fill=(245, 240, 225), outline=INK, width=2)
    d.text((u, v + 60), text, font=font('arialbd', 24), fill=INK, anchor='mm')
p.texture('td_map', full.resize((512, 512), Image.LANCZOS))
# Two photographs of the crew's world: the depot years ago, and the city at dusk.
photos = Image.new('RGB', (512, 512))
photos.paste(pictures.photo(p.world((-48.0, -18.0, 4.0))[0], p.world((-14.0, -2.0, -2.0))[0], (512, 256), radius=120, old=True).convert('RGB'), (0, 0))
photos.paste(pictures.photo((2040.0, 1180.0, 40.0), (2190.0, 1290.0, 22.0), (512, 256), radius=180).convert('RGB'), (0, 256))
p.texture('td_photos', photos)

# ------------------------------------------------------------------------------------------------------------- the mesh
S = sets.Set(p, 'depot', (0, 0, 0), 270, 0)
m = S.mesh
GM = sets.Set(p, 'panes', (0, 0, 0), 270, 0)
g = GM.mesh
sets.glass(p)
CLEAR = sets.CLEAR_GLASS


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


def walls(axis, at, a0, a1, facing, holes, colour, dado=None, dado_colour=None, top=CL, texture='td_paint', dado_texture=None):
    """A wall with a lower part of another colour."""
    if dado is None:
        plane(axis, at, a0, a1, F, top, facing, texture, holes, colour=colour)
        return
    plane(axis, at, a0, a1, F, F + dado, facing, dado_texture or texture, holes, tile=1.2, colour=dado_colour)
    plane(axis, at, a0, a1, F + dado, top, facing, texture, holes, colour=colour)


def flat(x0, x1, y0, y1, z, up, texture, tile=2.0, colour=(255, 255, 255), solid=False):
    """A floor (up 1) or a ceiling (up -1), in pieces of at most 4 m, so that the light has points to work with."""
    for i in np.arange(x0, x1 - 1e-6, 4.0):
        for j in np.arange(y0, y1 - 1e-6, 4.0):
            q = [(i, j, z), (min(i + 4, x1), j, z), (min(i + 4, x1), min(j + 4, y1), z), (i, min(j + 4, y1), z)]
            quad(q, (0, 0, up), texture, colour, tile)
            if solid:
                collide(q)


def box(low, high, texture='td_wood', colour=(255, 255, 255), skip='', solid=False, **options):
    """A box. Its bottom is left out when nobody can see it, because it is close above the floor."""
    if F - 0.05 <= low[2] < F + 1.0:
        skip += 'z'
    m.box(low, high, texture, colour, skip=skip, solid=solid, **options)


def rod(a, b, radius, texture='td_steel', colour=(255, 255, 255), sides=6, **options):
    m.rod(a, b, radius, texture, colour, sides=sides, **options)


def picture_on(axis, at, centre, z, width, height, facing, name, uv=None, frame=None):
    """A flat picture on a wall, readable from the side that it faces."""
    a0, a1 = centre - width / 2, centre + width / 2
    c = np.full((4, 3), at, float)
    right = {(1, -1): 1, (1, 1): -1, (0, -1): -1, (0, 1): 1}[axis, facing]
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
            low[axis], high[axis] = sorted((at - facing * 0.01, at + facing * 0.015))
            m.box(tuple(low), tuple(high), 'td_dark', frame)


def card_on_top(x, y, z, w, h, name, degrees=0, uv=None):
    """A paper that lies on a table. Its top edge looks to `degrees`, 90 is +y."""
    a = sets.turn(degrees - 90)
    pts = [np.array([x, y, z]) + np.array([u, v, 0]) @ a for u, v in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    u0, v0, u1, v1 = uv or (0, 0, 1, 1)
    m.face(pts, (0, 0, 1), name, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=1.0)


# ------------------------------------------------------------------------------------------------------------- the building
# The south roller door goes, and the painted windows and the painted glass door. The back of the building stays solid.
HOLES = [((-20.2, GATE[0] - EDGE, F - 0.2), (XI, GATE[1] + EDGE, GATE_TOP + 0.005)),
         ((-20.2, DOOR[0] - EDGE, F - 0.2), (XI, DOOR[1] + EDGE, GLASS_TOP + 0.005))] + [
         ((-20.2, a - 0.01, F + SILL - 0.005), (XI, b + 0.01, F + SILL + HIGH + 0.005)) for a, b in (WIN_S, WIN_N)]
SIDE_HOLE = ((WIN_G[0] - 0.01, -16.4, F + SILL - 0.005), (-9.985, GS, F + SILL + HIGH + 0.005))
parts = list(B.parts)
for low, high in HOLES + [SIDE_HOLE]:
    parts = [cut.part(q, low, high) for q in parts]
solid = B.collision
for low, high in ((( XI, GS, F - 0.01), (XG, GN, CG)), ((XI, GN, F - 0.01), (XB, DN, CL))):
    solid = cut.collision(solid, low, high)
for low, high in HOLES:
    solid = cut.collision(solid, (low[0], low[1], max(low[2], F - 0.01)), (XI + 0.01, high[1], high[2]))
solid = cut.collision(solid, SIDE_HOLE[0], (SIDE_HOLE[1][0], GS + 0.01, SIDE_HOLE[1][2]))
p.change_building(parts, solid)
B = p.building

# ------------------------------------------------------------------------------------------------------------- the openings
# The sides and the head of the gate and of the door, from the outer face to our wall, and their floors.
for (a, b), top, floor in (((GATE[0] - EDGE, GATE[1] + EDGE), GATE_TOP + 0.004, 'td_stripe'),
                           ((DOOR[0] - EDGE, DOOR[1] + EDGE), GLASS_TOP + 0.004, 'td_plate')):
    for y, facing in ((a, 1), (b, -1)):
        plane(1, y, FRONT, XI, F - 0.07, top, facing, 'td_block', tile=1.0, colour=(176, 170, 160))
    flat(FRONT, XI, a, b, top, -1, 'td_block', 1.0, colour=(150, 146, 138))
    lip = FRONT - 0.03 if floor == 'td_stripe' else FRONT
    flat(lip, XI, a, b, F, 1, floor, 1.0, solid=True)
    quad([(lip, a, F - 0.072), (lip, b, F - 0.072), (lip, b, F), (lip, a, F)], (-1, 0, 0), floor, tile=1.0)

# The front wall from inside.
front_holes = [(GATE[0] - EDGE, GATE[1] + EDGE, F - 0.1, GATE_TOP + 0.004)]
walls(0, XI, GS, GN, 1, front_holes, (214, 210, 198), 1.4, TEAL, CG, 'td_block')
walls(0, XI, OS, ON, 1, [(WIN_S[0], WIN_S[1], F + SILL, F + SILL + HIGH)], (206, 196, 168))
walls(0, XI, HS, HN, 1, [(DOOR[0] - EDGE, DOOR[1] + EDGE, F - 0.1, GLASS_TOP + 0.004)], CREAM, 1.1, TEAL)
walls(0, XI, DS, DN, 1, [(WIN_N[0], WIN_N[1], F + SILL, F + SILL + HIGH)], (222, 204, 160), 1.0, (210, 190, 170), dado_texture='td_panel')
# The strips between two rooms, where the walls between them meet the front.
for a, b in ((GN, OS), (ON, HS), (HN, DS)):
    plane(0, XI, a, b, F, CL, 1, 'td_paint', colour=CREAM)

# The windows.
for (a, b), drapes, panes in ((WIN_S, 'blind', 3), (WIN_N, 'open', 3)):
    sets.window(p, (XI, (a + b) / 2, F), 0, width=b - a, sill=SILL, height=HIGH, wall=XI - FRONT, panes=panes, frame=(150, 154, 150),
                drapes=drapes, cloth_colour=(170, 120, 80), seed=int(a * 10) & 7)

sets.window(p, ((WIN_G[0] + WIN_G[1]) / 2, GS, F), 90, width=WIN_G[1] - WIN_G[0], sill=SILL, height=HIGH, wall=GS - OUT_S, panes=6,
            frame=(150, 154, 150), drapes=None, seed=3)

# A pier closes what is left of the painted strip, behind the corner of the garage.
plane(1, -15.95, WIN_G[1], -9.985, F + SILL - 0.01, F + SILL + HIGH + 0.01, -1, 'td_block', tile=1.0, colour=(150, 154, 150))

# The entrance: a glass door, a fixed pane at each side of it and one above.
DOOR_X = -19.66
HINGE = -0.45
ALU = (140, 144, 148)
jambs = (DOOR[0], HINGE + 0.03, HINGE + 1.47, DOOR[1])
for y0, y1 in ((jambs[0], jambs[1]), (jambs[2], jambs[3])):
    g.face([(DOOR_X, y0, F), (DOOR_X, y1, F), (DOOR_X, y1, GLASS_TOP), (DOOR_X, y0, GLASS_TOP)], (-1, 0, 0), CLEAR, fit=True, light=1.0)
    g.solid((DOOR_X - 0.02, y0, F), (DOOR_X + 0.02, y1, GLASS_TOP))
    for y in (y0, y1 - 0.05):
        box((DOOR_X - 0.03, y, F), (DOOR_X + 0.03, y + 0.05, GLASS_TOP), 'td_steel', ALU)
    box((DOOR_X - 0.025, y0, F), (DOOR_X + 0.025, y1, F + 0.47), 'td_plain', TEAL)
box((DOOR_X - 0.03, jambs[1] - 0.05, F + 2.43), (DOOR_X + 0.03, jambs[2] + 0.05, F + 2.47), 'td_steel', ALU)
box((DOOR_X - 0.03, DOOR[0], GLASS_TOP - 0.06), (DOOR_X + 0.03, DOOR[1], GLASS_TOP), 'td_steel', ALU)
g.face([(DOOR_X, jambs[1], F + 2.47), (DOOR_X, jambs[2], F + 2.47), (DOOR_X, jambs[2], GLASS_TOP), (DOOR_X, jambs[1], GLASS_TOP)], (-1, 0, 0),
       CLEAR, fit=True, light=1.0)
g.solid((DOOR_X - 0.02, jambs[1], F + 2.45), (DOOR_X + 0.02, jambs[2], GLASS_TOP))

# The name of the company over the door, outside.
SG = sets.Set(p, 'sign', (0, 0, 0), 270, 0)
SG.mesh.box((FRONT - 0.05, -1.95, GLASS_TOP + 0.16), (FRONT - 0.004, 1.15, GLASS_TOP + 0.96), 'td_dark', (90, 90, 90), skip='X')
SG.mesh.face([(FRONT - 0.052, 1.11, GLASS_TOP + 0.2), (FRONT - 0.052, -1.91, GLASS_TOP + 0.2), (FRONT - 0.052, -1.91, GLASS_TOP + 0.92),
              (FRONT - 0.052, 1.11, GLASS_TOP + 0.92)], (-1, 0, 0), 'td_name', uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)

# ------------------------------------------------------------------------------------------------------------- shells of the rooms
OFFICE_DOOR = (-4.0, -3.11)                  # along y, in the back wall of the office
GARAGE_DOOR = (-14.5, -13.61)                # along x, in the north wall of the garage
ROOM_DOOR = (-14.6, -13.71)                  # along x, in the south wall of the drivers' room


def doorway(axis, a, b, at0, at1, floor='td_plate'):
    """The sides, the head and the floor of an inner doorway from a to b, through a wall from at0 to at1."""
    for y, facing in ((a, 1), (b, -1)):
        plane(1 - axis, y, at0, at1, F, F + 2.07, facing, 'td_dark', tile=1.0)
    x0, x1, y0, y1 = (at0, at1, a, b) if axis == 0 else (a, b, at0, at1)
    flat(x0, x1, y0, y1, F + 2.07, -1, 'td_dark', 1.0)
    flat(x0, x1, y0, y1, F, 1, floor, 1.0, solid=True)


# Garage.
flat(XI, XG, GS, GN, F, 1, 'td_conc', 4.0, solid=True, colour=(215, 210, 200))
flat(XI, XG, GS, GN, CG, -1, 'td_ceil', 3.0, colour=(150, 146, 138))
walls(1, GS, XI, XG, 1, [(WIN_G[0], WIN_G[1], F + SILL, F + SILL + HIGH)], (214, 210, 198), 1.4, TEAL, CG, 'td_block')
walls(1, GN, XI, XG, -1, [(GARAGE_DOOR[0], GARAGE_DOOR[1], F, F + 2.07)], (214, 210, 198), 1.4, TEAL, CG, 'td_block')
walls(0, XG, GS, GN, -1, (), (214, 210, 198), 1.4, TEAL, CG, 'td_block')
doorway(1, GARAGE_DOOR[0], GARAGE_DOOR[1], GN, OS)
for x in (-17.4, -14.8, -12.4):                                                                   # steel beams
    box((x - 0.08, GS, CG - 0.3), (x + 0.08, GN, CG), 'td_steel', (130, 70, 60))

# Office.
flat(XI, OX, OS, ON, F, 1, 'td_carpet', 1.5, solid=True, colour=(170, 180, 170))
flat(XI, OX, OS, ON, CL, -1, 'td_tile', 1.2)
walls(1, OS, XI, OX, 1, (), (206, 196, 168))
walls(0, OX - 0.05, OS, ON, -1, [(OFFICE_DOOR[0], OFFICE_DOOR[1], F, F + 2.07)], (206, 196, 168))
walls(0, OX + 0.05, OS, ON, 1, [(OFFICE_DOOR[0], OFFICE_DOOR[1], F, F + 2.07)], CREAM, 1.1, TEAL)
doorway(0, OFFICE_DOOR[0], OFFICE_DOOR[1], OX - 0.05, OX + 0.05)

# The glass wall between the office and the hall, along y from ON to HS.
box((XI, ON, F), (OX + 0.05, HS, F + 1.0), 'td_panel', (200, 170, 140), solid=True)
box((XI, ON - 0.03, F + 1.0), (OX + 0.05, HS + 0.03, F + 1.05), 'td_dark', (170, 130, 100))
box((XI, ON, F + 2.3), (OX + 0.05, HS, CL), 'td_paint', CREAM, solid=True)
MID = (ON + HS) / 2
for x0, x1, y0, y1 in ((XI, XI + 0.06, 0.04, 0.04), (-18.23, -18.17, 0.04, 0.04), (-16.93, -16.87, 0.04, 0.04), (OX - 0.05, OX + 0.05, 0.0, 0.0)):
    box((x0, ON + y0, F + 1.05), (x1, HS - y1, F + 2.3), 'td_dark', (170, 130, 100), solid=True)
for x0, x1 in ((XI + 0.06, -18.23), (-18.17, -16.93), (-16.87, OX - 0.05)):
    g.face([(x0, MID, F + 1.05), (x1, MID, F + 1.05), (x1, MID, F + 2.3), (x0, MID, F + 2.3)], (0, 1, 0), CLEAR, fit=True, light=1.0)
    g.solid((x0, MID - 0.02, F + 1.05), (x1, MID + 0.02, F + 2.3))
rod((-17.55, MID - 0.008, F + 1.17), (-17.55, MID + 0.008, F + 1.17), 0.12, 'td_steel', (190, 192, 198), sides=12)     # to speak through
for k in range(7):
    a = k * math.pi / 3
    q = 0.065 if k else 0.0
    x, z = -17.55 + q * math.cos(a), F + 1.17 + q * math.sin(a)
    rod((x, MID - 0.01, z), (x, MID + 0.01, z), 0.016, 'td_plain', (40, 40, 44), sides=6)
picture_on(1, HS + 0.012, -16.25, F + 2.48, 1.2, 0.22, 1, 'td_name')

# Hall, and the passage behind the office.
flat(XI, XB, HS, HN, F, 1, 'td_check', 1.2, solid=True)
flat(OX + 0.05, XB, OS, HS, F, 1, 'td_check', 1.2, solid=True)
flat(XI, XB, HS, HN, CL, -1, 'td_tile', 1.2)
flat(OX + 0.05, XB, OS, HS, CL, -1, 'td_tile', 1.2)
walls(1, HN, XI, XB, -1, [(ROOM_DOOR[0], ROOM_DOOR[1], F, F + 2.07)], CREAM, 1.1, TEAL)
walls(1, OS, OX + 0.05, XB, 1, [(GARAGE_DOOR[0], GARAGE_DOOR[1], F, F + 2.07)], CREAM, 1.1, TEAL)
walls(0, XB, OS, HN, -1, (), CREAM, 1.1, TEAL)
doorway(1, ROOM_DOOR[0], ROOM_DOOR[1], HN, DS)
# The wall between the garage and the passage, above the garage ceiling nothing is seen.

# Drivers' room.
flat(XI, XB, DS, DN, F, 1, 'td_carpet', 1.6, solid=True, colour=(200, 160, 130))
flat(XI, XB, DS, DN, CL, -1, 'td_tile', 1.2, colour=(230, 222, 200))
walls(1, DS, XI, XB, 1, [(ROOM_DOOR[0], ROOM_DOOR[1], F, F + 2.07)], (222, 204, 160), 1.0, (210, 190, 170), dado_texture='td_panel')
walls(1, DN, XI, XB, -1, (), (222, 204, 160), 1.0, (210, 190, 170), dado_texture='td_panel')
walls(0, XB, DS, DN, -1, (), (222, 204, 160), 1.0, (210, 190, 170), dado_texture='td_panel')


def lamp(x, y, ceiling, along, long=1.3):
    """A strip light under the ceiling."""
    hx, hy = (long / 2, 0.13) if along == 0 else (0.13, long / 2)
    z = ceiling - 0.09
    m.box((x - hx, y - hy, z), (x + hx, y + hy, ceiling), 'td_steel', (150, 154, 158), skip='zZ')
    m.face([(x - hx, y - hy, z), (x + hx, y - hy, z), (x + hx, y + hy, z), (x - hx, y + hy, z)], (0, 0, -1), 'td_lamp',
           uv=[(0, 0), (1, 0), (1, 1), (0, 1)], light=1.4)


for x, y in ((-16.6, -12.8), (-12.6, -12.8), (-16.6, -8.6), (-12.6, -8.6)):
    lamp(x, y, CG - 0.3, 0, 1.6)
lamp(-17.6, -4.4, CL, 0)
lamp(-17.4, -0.4, CL, 0)
lamp(-14.0, -3.0, CL, 1)
lamp(-17.3, 5.4, CL, 0)
lamp(-14.4, 5.4, CL, 1)

# ------------------------------------------------------------------------------------------------------------- the gate
# Rolled up inside above the opening, with a guide at each side.
rod((XI + 0.24, GATE[0] - 0.08, GATE_TOP + 0.3), (XI + 0.24, GATE[1] + 0.03, GATE_TOP + 0.3), 0.22, 'td_roller', (190, 186, 200), sides=10)
for y in (GATE[0] - 0.05, GATE[1] + 0.045):
    box((XI + 0.001, y - 0.045, F), (XI + 0.08, y + 0.045, GATE_TOP + 0.05), 'td_steel', (110, 112, 118), solid=True)
    box((XI + 0.001, y - 0.04, GATE_TOP + 0.02), (XI + 0.5, y + 0.04, CG - 0.02), 'td_steel', (90, 92, 98))
box((XI + 0.001, GATE[0], GATE_TOP), (XI + 0.06, GATE[1], GATE_TOP + 0.1), 'td_roller', (170, 166, 180))     # the foot of the curtain

# ------------------------------------------------------------------------------------------------------------- cab 4, on stands
TEAL_PAINT, CREAM_PAINT = (30, 118, 122), (232, 222, 190)
CAB_X, CAB_Y = -13.95, -12.75                # its middle. It looks to the gate, -x


def cab():
    """The taxi of the game as a static model in the colours of the company: the body, the doors, the bumpers, the bonnet open, and
    three wheels. The front left one lies on the floor."""
    atomics = dff.read(assets.files().get('taxi.dff'))
    wheel = atomics[0]
    centre = (wheel.v.max(0) + wheel.v.min(0)) / 2
    placed = [(atomics[i], np.eye(3), np.zeros(3)) for i in (17, 3, 5, 19, 21, 10, 13, 8, 15, 16)]
    # The bonnet turns up around its back edge.
    hood = atomics[7]
    pivot = np.array([0, hood.v[:, 1].min(), hood.v[hood.v[:, 1] < hood.v[:, 1].min() + 0.1, 2].max()])
    a = math.radians(52)
    lift = np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]])     # v @ lift: the front goes up
    placed.append((hood, lift, pivot - pivot @ lift))
    for x, y in ((0.92, 1.63), (0.92, -1.7), (-0.92, -1.7)):          # the right front and both rear wheels
        spin = np.eye(3) if x > 0 else sets.turn(180)
        placed.append((wheel, spin, np.array([x, y, -0.35]) - centre @ spin))
    wanted = {'vehiclegeneric256': 'vehicle', 'vehiclegrunge256': 'vehicle', 'vehiclelights128': 'vehicle', 'vehicletyres128': 'vehicle',
              'vehicledash32': 'vehicle', 'vehiclesteering128': 'vehicle', 'taxi92interior128': 'taxi', 'taxi92wheel64': 'taxi',
              'taxi92sign64': 'taxi'}
    for name, archive in wanted.items():
        p.texture(name, like=(archive, name))
    out = {}
    for part, spin, move in placed:
        for mi, material in enumerate(part.materials):
            tex = material['texture']
            faces = np.flatnonzero(part.mat == mi)
            if tex not in wanted or not len(faces):
                continue
            r, gr, bl, alpha = material['colour']
            colour = {(60, 255, 0): TEAL_PAINT, (255, 0, 175): CREAM_PAINT}.get((r, gr, bl), (r, gr, bl))
            if tex == 'vehiclelights128':
                colour = (255, 255, 255)
            if tex == 'vehiclegeneric256' and alpha < 200:
                colour = (70, 88, 100)                                   # the windows, dark
            tri = part.t[faces].reshape(-1)
            v = part.v[tri] @ spin + move
            normal = part.normal[tri] @ spin
            shade = 0.72 + 0.28 * np.clip(normal[:, 2], 0, 1) + 0.08 * np.abs(normal[:, 0])
            day = np.clip(np.array(colour)[None] * shade[:, None] * 0.82, 0, 255)
            entry = out.setdefault(tex, [[], [], [], []])
            entry[0].append(v), entry[1].append(part.uv[tri]), entry[2].append(normal), entry[3].append(day)
    parts = []
    for tex, lists in out.items():
        v, uv, normal, day = (np.vstack(q) for q in lists)
        rgba = np.hstack([day, np.full((len(day), 1), 255)]).astype(np.uint8)
        night_ = rgba.copy()
        night_[:, :3] = (rgba[:, :3] * 0.8).astype(np.uint8)
        key = np.hstack([v.round(4), uv.round(4), normal.round(3), rgba])
        _, first, index = np.unique(key, axis=0, return_index=True, return_inverse=True)
        parts.append(dff.Part(v[first], index.reshape(-1, 3), np.zeros(len(v) // 3, int), [dff.material(tex)], uv[first], normal[first],
                              rgba[first], night_[first]))
    return parts


car = cab()
# The model looks to +y. It turns to -x, towards the gate, and its nose is a little higher than its tail.
turned = sets.turn(90)
RISE = math.radians(2.5)
tilt = np.array([[math.cos(RISE), 0, math.sin(RISE)], [0, 1, 0], [-math.sin(RISE), 0, math.cos(RISE)]])   # +x goes up
nose_up = np.array([[math.cos(-RISE), 0, math.sin(-RISE)], [0, 1, 0], [-math.sin(-RISE), 0, math.cos(-RISE)]])  # -x goes up
for part in car:
    part.v, part.normal = part.v @ turned @ nose_up, part.normal @ turned @ nose_up
CAB_Z = F + 0.70 + 1.7 * math.sin(RISE)
car_solid = col.Collision('new', 0)
car_solid.boxes += [(-2.95, -1.12, -0.55, 2.8, 1.12, 0.3, 4, 0, 187, 0), (-0.8, -0.95, 0.3, 1.5, 0.95, 1.05, 4, 0, 187, 0)]
p.make(car, (CAB_X, CAB_Y, CAB_Z), car_solid, name='ar_td_cab').flags |= 0x200000

# Under the bonnet: the engine, the battery and the radiator. The nose is at -x.
nx = CAB_X - 1.75
box((nx - 0.45, CAB_Y - 0.6, CAB_Z - 0.1), (nx + 0.55, CAB_Y + 0.6, CAB_Z + 0.02), 'td_dark', (50, 50, 54))
box((nx - 0.2, CAB_Y - 0.28, CAB_Z + 0.02), (nx + 0.4, CAB_Y + 0.28, CAB_Z + 0.2), 'td_steel', (120, 122, 128))
rod((nx + 0.1, CAB_Y, CAB_Z + 0.2), (nx + 0.1, CAB_Y, CAB_Z + 0.3), 0.2, 'td_steel', (60, 62, 68), sides=10)
box((nx + 0.15, CAB_Y + 0.34, CAB_Z + 0.02), (nx + 0.45, CAB_Y + 0.55, CAB_Z + 0.2), 'td_plain', (40, 40, 44))
for dy, colour in ((0.39, (190, 40, 30)), (0.49, (30, 30, 34))):
    rod((nx + 0.3, CAB_Y + dy, CAB_Z + 0.2), (nx + 0.3, CAB_Y + dy, CAB_Z + 0.25), 0.02, 'td_plain', colour, sides=5)
    rod((nx + 0.3, CAB_Y + dy, CAB_Z + 0.25), (nx + 0.05, CAB_Y + 0.15, CAB_Z + 0.22), 0.015, 'td_plain', colour, sides=4, caps=False)
rod((nx - 0.35, CAB_Y - 0.5, CAB_Z + 0.05), (nx - 0.35, CAB_Y + 0.5, CAB_Z + 0.05), 0.07, 'td_steel', (90, 92, 96), sides=8)
rod((nx + 0.6, CAB_Y - 0.75, CAB_Z + 0.02), (nx - 0.15, CAB_Y - 0.78, CAB_Z + 0.78), 0.012, 'td_steel', (170, 170, 176), sides=4)   # the prop
# Two stands under the nose, the floor jack, and the wheel that came off.
for y in (CAB_Y - 0.65, CAB_Y + 0.65):
    x = CAB_X - 1.25
    for dx, dy in ((-0.17, -0.17), (0.17, -0.17), (-0.17, 0.17), (0.17, 0.17)):
        rod((x + dx, y + dy, F), (x, y, F + 0.3), 0.018, 'td_plain', (196, 60, 40), sides=4, caps=False)
    rod((x, y, F + 0.25), (x, y, CAB_Z - 0.52), 0.035, 'td_plain', (196, 60, 40), sides=6)
    box((x - 0.07, y - 0.07, CAB_Z - 0.54), (x + 0.07, y + 0.07, CAB_Z - 0.5), 'td_steel', (90, 90, 96))
box((CAB_X - 2.35, CAB_Y + 0.75, F + 0.04), (CAB_X - 1.75, CAB_Y + 1.02, F + 0.16), 'td_plain', (190, 44, 34))
for x in (CAB_X - 2.28, CAB_X - 1.82):
    rod((x, CAB_Y + 0.73, F + 0.05), (x, CAB_Y + 1.04, F + 0.05), 0.05, 'td_steel', (50, 50, 54), sides=8)
rod((CAB_X - 2.3, CAB_Y + 0.89, F + 0.14), (CAB_X - 2.95, CAB_Y + 0.89, F + 0.62), 0.018, 'td_steel', (60, 60, 66))


def tyre(x, y, z, radius=0.34, thick=0.22, rim=True, sides=12):
    """A tyre that lies flat: tread, two walls and a hole."""
    ring = [(math.cos(a), math.sin(a)) for a in np.arange(sides + 1) * 2 * math.pi / sides]
    inner = radius * 0.6
    for (c0, s0), (c1, s1) in zip(ring, ring[1:]):
        o0, o1 = (x + radius * c0, y + radius * s0), (x + radius * c1, y + radius * s1)
        i0, i1 = (x + inner * c0, y + inner * s0), (x + inner * c1, y + inner * s1)
        quad([(*o0, z), (*o1, z), (*o1, z + thick), (*o0, z + thick)], (c0 + c1, s0 + s1, 0), 'td_tyre', (110, 108, 108), tile=0.3)
        quad([(*i0, z), (*i1, z), (*i1, z + thick), (*i0, z + thick)], (-c0 - c1, -s0 - s1, 0), 'td_tyre', (50, 50, 50), tile=0.3)
        quad([(*o0, z + thick), (*o1, z + thick), (*i1, z + thick), (*i0, z + thick)], (0, 0, 1), 'td_tyre', (130, 126, 124), tile=0.3)
        if rim:
            quad([(x, y, z + thick * 0.6), (*i0, z + thick * 0.6), (*i1, z + thick * 0.6)], (0, 0, 1), 'td_steel', (170, 172, 178))


tyre(CAB_X - 2.2, CAB_Y - 0.95, F, rim=True)
for (x, y), n in (((-10.65, -14.75), 5), ((-11.4, -14.75), 4), ((-10.65, -14.0), 3)):
    for k in range(n):
        tyre(x + rng.uniform(-0.03, 0.03), y + rng.uniform(-0.03, 0.03), F + 0.215 * k, rim=False, sides=10)
    m.solid((x - 0.34, y - 0.34, F), (x + 0.34, y + 0.34, F + 0.215 * n))


def stain(x, y, rx, ry, colour, lift):
    """An oil stain on the concrete."""
    ring = [(x + rx * math.cos(a) * rng.uniform(0.7, 1.25), y + ry * math.sin(a) * rng.uniform(0.7, 1.25), F + lift) for a in np.arange(9) * 2 * math.pi / 9]
    quad(ring, (0, 0, 1), 'td_conc', colour, tile=4.0, light=0.8)


for k, (x, y, rx, ry, shade) in enumerate(((-15.8, -12.8, 0.55, 0.4, 80), (-15.2, -13.3, 0.22, 0.18, 50), (-14.9, -8.9, 0.6, 0.45, 100),
                                           (-14.3, -8.6, 0.2, 0.15, 60), (-17.8, -9.3, 0.35, 0.3, 105), (-12.0, -11.1, 0.3, 0.25, 90),
                                           (-16.9, -14.3, 0.18, 0.14, 70), (-13.0, -9.6, 0.12, 0.1, 60))):
    stain(x, y, rx, ry, (shade, shade - 6, shade - 14), 0.003 + 0.0006 * k)
# The yellow lines of the free bay.
for y in (-10.95, -6.75):
    flat(XI + 0.1, -13.4, y, y + 0.09, F + 0.006, 1, 'td_plain', colour=(226, 182, 44))
flat(-13.4, -13.31, -10.95, -6.66, F + 0.006, 1, 'td_plain', colour=(226, 182, 44))

# The work bench along the back wall, the board with the tools above it, the red tool chest.
box((XG - 0.65, -11.6, F + 0.86), (XG - 0.02, -8.4, F + 0.93), 'td_wood', (170, 130, 96))
for y in (-11.55, -10.0, -8.5):
    for x in (XG - 0.6, XG - 0.1):
        box((x, y, F), (x + 0.06, y + 0.06, F + 0.86), 'td_steel', (80, 82, 88))
box((XG - 0.6, -11.55, F + 0.25), (XG - 0.04, -8.45, F + 0.29), 'td_steel', (90, 92, 98))
m.solid((XG - 0.65, -11.6, F), (XG, -8.4, F + 0.93))
box((XG - 0.04, -11.5, F + 1.15), (XG - 0.003, -8.5, F + 2.25), 'td_wood', (196, 164, 118), skip='X')
BOARD = XG - 0.055


def bar(y0, z0, y1, z1, r=0.018, colour=(70, 72, 78)):
    rod((BOARD, y0, F + z0), (BOARD, y1, F + z1), r, 'td_steel', colour, sides=4)


for k in range(7):                                                                            # spanners, large to small
    y, long = -11.3 + 0.13 * k, 0.52 - 0.045 * k
    bar(y, 2.05 - long, y, 2.05, 0.014, (176, 180, 186))
    for z in (2.05 - long, 2.05):
        rod((BOARD - 0.012, y, F + z), (BOARD + 0.012, y, F + z), 0.035 - 0.003 * k, 'td_steel', (176, 180, 186), sides=6)
for y in (-10.2, -9.95):                                                                      # hammers
    bar(y, 1.45, y, 1.95, 0.018, (196, 150, 100))
    box((BOARD - 0.03, y - 0.09, F + 1.95), (BOARD + 0.03, y + 0.09, F + 2.03), 'td_steel', (60, 62, 68))
box((BOARD - 0.008, -9.75, F + 1.75), (BOARD, -9.2, F + 2.02), 'td_steel', (200, 204, 210))       # the saw
box((BOARD - 0.02, -9.2, F + 1.8), (BOARD, -9.06, F + 2.02), 'td_wood', (180, 120, 80))
for k in range(5):                                                                            # screwdrivers
    y = -9.6 + 0.16 * k
    bar(y, 1.45, y, 1.6, 0.008, (180, 184, 190))
    bar(y, 1.3, y, 1.45, 0.02, ((200, 40, 30), (230, 180, 40))[k % 2])
for a in np.arange(10):                                                                      # a coil of cable
    q0, q1 = a * math.pi / 5, (a + 1) * math.pi / 5
    bar(-8.75 + 0.18 * math.cos(q0), 1.65 + 0.18 * math.sin(q0), -8.75 + 0.18 * math.cos(q1), 1.65 + 0.18 * math.sin(q1), 0.022, (200, 110, 40))
# On the bench: a vice, a carburettor in bits, tins and a rag.
box((XG - 0.45, -11.4, F + 0.93), (XG - 0.2, -11.15, F + 1.05), 'td_plain', (40, 70, 110))
box((XG - 0.5, -11.35, F + 1.05), (XG - 0.3, -11.2, F + 1.13), 'td_steel', (90, 92, 96))
for k, (dx, dy, r, h, colour) in enumerate(((0.35, -10.6, 0.07, 0.14, (180, 40, 34)), (0.2, -10.4, 0.05, 0.2, (226, 190, 60)), (0.42, -9.3, 0.09, 0.08, (140, 144, 150)),
                                           (0.28, -9.05, 0.05, 0.05, (150, 150, 156)), (0.45, -8.9, 0.03, 0.09, (60, 60, 66)))):
    rod((XG - dx, dy, F + 0.93), (XG - dx, dy, F + 0.93 + h), r, 'td_plain', colour, sides=8)
box((XG - 0.55, -10.05, F + 0.93), (XG - 0.2, -9.72, F + 0.95), 'td_cloth', (170, 60, 50))
box((XG - 0.55, -11.5, F + 0.29), (XG - 0.1, -10.9, F + 0.62), 'td_box', fit=True)
box((XG - 0.55, -9.3, F + 0.29), (XG - 0.1, -8.6, F + 0.55), 'td_box', fit=True)
box((XG - 0.55, -8.15, F), (XG - 0.02, -7.25, F + 1.05), 'td_tool', fit=True, solid=True, faces={'x': {'texture': 'td_tool', 'fit': True}, 'y': {'colour': (170, 30, 26)}, 'Y': {'colour': (170, 30, 26)}, 'Z': {'colour': (60, 60, 66)}})
# The compressor and its tank by the south wall, and two drums.
rod((-18.65, GS + 0.35, F + 0.38), (-17.55, GS + 0.35, F + 0.38), 0.25, 'td_plain', (50, 90, 160), sides=10)
box((-18.5, GS + 0.15, F), (-18.4, GS + 0.55, F + 0.16), 'td_steel', (60, 60, 66))
box((-17.8, GS + 0.15, F), (-17.7, GS + 0.55, F + 0.16), 'td_steel', (60, 60, 66))
box((-18.45, GS + 0.18, F + 0.62), (-17.85, GS + 0.52, F + 0.92), 'td_comp', fit=True)
m.solid((-18.65, GS, F), (-17.55, GS + 0.62, F + 0.92))
last = [(-17.55, GS + 0.35, F + 0.4), (-17.1, GS + 0.3, F + 0.05), (-16.3, GS + 0.45, F + 0.035), (-15.4, GS + 0.25, F + 0.035)]
for a, b in zip(last, last[1:]):
    rod(a, b, 0.022, 'td_plain', (40, 40, 44), sides=4, caps=False)
for x, colour in ((-11.25, (40, 100, 60)), (-10.6, (190, 60, 40))):
    rod((x, GN - 0.36, F), (x, GN - 0.36, F + 0.88), 0.29, 'td_plain', colour, sides=10)
    for z in (0.28, 0.6):
        rod((x, GN - 0.36, F + z), (x, GN - 0.36, F + z + 0.035), 0.305, 'td_plain', colour, sides=10, caps=False)
    for z0, z1 in ((0.0, 0.035), (0.85, 0.895)):  # the rims at the foot and at the lid
        rod((x, GN - 0.36, F + z0), (x, GN - 0.36, F + z1), 0.302, 'td_steel', (150, 152, 158), sides=10, caps=False)
    rod((x, GN - 0.36, F + 0.39), (x, GN - 0.36, F + 0.55), 0.294, 'td_plain', (226, 216, 180), sides=10, caps=False)  # its label
    rod((x, GN - 0.36, F + 0.44), (x, GN - 0.36, F + 0.5), 0.296, 'td_plain', (30, 30, 34), sides=10, caps=False)
    rod((x + 0.14, GN - 0.42, F + 0.88), (x + 0.14, GN - 0.42, F + 0.905), 0.04, 'td_steel', (60, 60, 66), sides=8)
    m.solid((x - 0.3, GN - 0.66, F), (x + 0.3, GN - 0.06, F + 0.9))
# Hubcaps, fan belts and an exhaust on the north wall.
for x in (-18.4, -17.8, -17.2):
    rod((x, GN, F + 1.95), (x, GN - 0.05, F + 1.95), 0.2, 'td_steel', (196, 200, 208), sides=12)
    rod((x, GN - 0.05, F + 1.95), (x, GN - 0.08, F + 1.95), 0.09, 'td_steel', (120, 124, 132), sides=10, end_radius=0.05)
for x, radius in ((-16.65, 0.2), (-16.5, 0.15)):
    ring = [(x + radius * math.cos(a), F + 2.0 - radius * 1.5 * math.sin(a)) for a in np.arange(11) * math.pi / 5]
    for (x0, z0), (x1, z1) in zip(ring, ring[1:]):
        rod((x0, GN - 0.04, z0), (x1, GN - 0.04, z1), 0.014, 'td_plain', (30, 30, 32), sides=4, caps=False)
rod((-12.3, GN - 0.09, F + 2.1), (-10.6, GN - 0.09, F + 2.25), 0.045, 'td_steel', (130, 100, 80))
rod((-11.8, GN - 0.09, F + 2.145), (-11.1, GN - 0.09, F + 2.207), 0.11, 'td_steel', (130, 100, 80), sides=8)
# An extinguisher by the door to the hall, and the calendar.
rod((-15.0, GN - 0.14, F + 0.9), (-15.0, GN - 0.14, F + 1.35), 0.085, 'td_plain', (180, 32, 26), sides=8)
rod((-15.0, GN - 0.14, F + 1.35), (-15.0, GN - 0.14, F + 1.43), 0.028, 'td_steel', (40, 40, 44), sides=5)
picture_on(1, GN - 0.012, -12.8, F + 1.75, 0.55, 0.55, -1, 'td_cal', frame=(90, 66, 46))
picture_on(1, GS + 0.012, -14.6, F + 3.25, 3.6, 0.9, 1, 'td_name')

# ------------------------------------------------------------------------------------------------------------- the office of the dispatcher
T = F + 0.76
DX0, DX1, DY0, DY1 = -18.7, -16.5, ON - 0.58, ON - 0.02
box((DX0, DY0, T - 0.04), (DX1, DY1, T), 'td_wood', (170, 122, 82))
for x0, x1 in ((DX0 + 0.04, DX0 + 0.5), (DX1 - 0.08, DX1 - 0.04)):
    box((x0, DY0 + 0.06, F), (x1, DY1 - 0.02, T - 0.04), 'td_dark', (170, 130, 100))
box((DX0 + 0.5, DY1 - 0.05, F + 0.1), (DX1 - 0.08, DY1 - 0.02, T - 0.04), 'td_dark', (150, 112, 86))
for z in (0.2, 0.45):
    box((DX0 + 0.16, DY0 + 0.045, F + z), (DX0 + 0.38, DY0 + 0.06, F + z + 0.03), 'td_steel', (190, 170, 110))
m.solid((DX0, DY0, F), (DX1, DY1, T))
# The radio set, the microphone, the telephone, the ashtray, the night list, a mug.
box((-18.55, ON - 0.34, T), (-18.0, ON - 0.08, T + 0.24), 'td_dark', (90, 92, 96))
for k in range(4):
    rod((-18.45 + 0.12 * k, ON - 0.34, T + 0.07), (-18.45 + 0.12 * k, ON - 0.365, T + 0.07), 0.026, 'td_steel', (40, 40, 44), sides=7)
box((-18.47, ON - 0.342, T + 0.14), (-18.1, ON - 0.34, T + 0.2), 'td_plain', (240, 190, 80), skip='YxXzZ')
rod((-18.4, ON - 0.2, T + 0.24), (-18.48, ON - 0.2, T + 0.52), 0.006, 'td_steel', sides=4)
rod((-17.7, ON - 0.36, T), (-17.7, ON - 0.36, T + 0.03), 0.085, 'td_steel', (40, 40, 44), sides=10)
rod((-17.7, ON - 0.36, T + 0.03), (-17.7, ON - 0.44, T + 0.27), 0.012, 'td_steel', (90, 90, 96), sides=5)
rod((-17.7, ON - 0.43, T + 0.265), (-17.7, ON - 0.5, T + 0.29), 0.038, 'td_steel', (50, 50, 56), sides=8)
sets.telephone(p, (-17.05, ON - 0.28, T), 270, (40, 40, 44))
rod((-16.72, ON - 0.45, T), (-16.72, ON - 0.45, T + 0.03), 0.085, 'td_plain', (120, 90, 60), sides=10, end_radius=0.095)
rod((-16.72, ON - 0.45, T + 0.031), (-16.72, ON - 0.45, T + 0.033), 0.07, 'td_plain', (70, 68, 66), sides=10)
for dx, dy in ((0.02, 0.0), (-0.03, 0.03), (0.0, -0.04)):
    rod((-16.72 + dx, ON - 0.45 + dy, T + 0.04), (-16.72 + dx + 0.07, ON - 0.45 + dy + 0.02, T + 0.05), 0.008, 'td_plain', (240, 232, 214), sides=4)
box((-17.55, DY0 + 0.05, T), (-17.15, DY0 + 0.47, T + 0.006), 'td_dark', (170, 130, 100))
card_on_top(-17.35, DY0 + 0.24, T + 0.008, 0.34, 0.36, 'td_night', 90)
sets.cup(p, (-16.95, DY0 + 0.12, T), 0, (60, 100, 170), mug=True)
# The map of the city with pins, on the south wall, behind the chair.
MAP_X, MAP_Z = -17.55, F + 1.75
picture_on(1, OS + 0.012, MAP_X, MAP_Z, 1.9, 1.9, 1, 'td_map', frame=(100, 72, 50))
for k in range(16):
    x, z = MAP_X + rng.uniform(-0.75, 0.75), MAP_Z + rng.uniform(-0.75, 0.6)
    colour = ((200, 40, 30), (240, 190, 40), (40, 90, 180))[k % 3]
    rod((x, OS + 0.012, z), (x, OS + 0.04, z), 0.005, 'td_steel', sides=3, caps=False)
    rod((x, OS + 0.035, z), (x, OS + 0.06, z), 0.022, 'td_plain', colour, sides=6)
# The night list, large, and the filing cabinet in the corner.
picture_on(1, OS + 0.012, -16.1, F + 1.7, 0.62, 0.62, 1, 'td_night', frame=(100, 72, 50))
box((XI + 0.02, OS + 0.02, F), (XI + 0.52, OS + 0.62, F + 1.3), 'td_file', (170, 176, 170), solid=True,
    faces={'X': {'texture': 'td_file', 'fit': True, 'colour': (180, 186, 180)}})
box((XI + 0.08, OS + 0.1, F + 1.3), (XI + 0.42, OS + 0.45, F + 1.52), 'td_box', fit=True)
# The wall of keys, beside the door on the back wall. Eight hooks. 3 and 5 are out, and 7 wears its dust.
KX = OX - 0.055
box((KX - 0.03, -6.05, F + 0.95), (KX, -4.35, F + 1.95), 'td_dark', (150, 108, 76), skip='X')
picture_on(0, KX - 0.035, -5.2, F + 1.86, 0.8, 0.18, -1, 'td_keys')
for k, n in enumerate(range(1, 9)):
    y = -4.55 - 0.4 * (k % 4)
    z = F + (1.62 if k < 4 else 1.24)
    picture_on(0, KX - 0.035, y, z + 0.1, 0.11, 0.11, -1, 'td_tags', uv=(k / 8 + 0.004, 0.02, (k + 1) / 8 - 0.004, 0.98))
    rod((KX - 0.03, y, z), (KX - 0.07, y, z), 0.008, 'td_steel', (200, 180, 120), sides=4)
    if n in (3, 5, 6):
        continue
    dusty = n == 7
    metal = (150, 140, 122) if dusty else (214, 186, 110)
    rod((KX - 0.055, y, z - 0.035), (KX - 0.04, y, z - 0.035), 0.028, 'td_plain', metal, sides=8)
    box((KX - 0.052, y - 0.008, z - 0.14), (KX - 0.044, y + 0.008, z - 0.055), 'td_plain', metal)
    box((KX - 0.052, y + 0.008, z - 0.14), (KX - 0.044, y + 0.025, z - 0.125), 'td_plain', metal)
    box((KX - 0.06, y - 0.075, z - 0.13), (KX - 0.052, y - 0.025, z - 0.05), 'td_plain', (170, 164, 150) if dusty else TEAL_PAINT)
    if dusty:                                                                                 # a cobweb to the board
        for dy, dz in ((0.13, -0.02), (0.12, -0.16), (-0.11, -0.19)):
            rod((KX - 0.05, y, z - 0.06), (KX - 0.031, y + dy, z + dz), 0.0018, 'td_plain', (232, 232, 232), sides=3, caps=False)
# The postcard and the note that came with it, pinned under the board.
picture_on(0, KX - 0.012, -5.55, F + 0.74, 0.28, 0.2, -1, 'td_card')
picture_on(0, KX - 0.012, -5.13, F + 0.73, 0.34, 0.25, -1, 'td_note')
for y in (-5.55, -5.13):
    rod((KX - 0.012, y, F + 0.86), (KX - 0.035, y, F + 0.86), 0.012, 'td_plain', (200, 40, 30), sides=5)
# A coat on a hook beside the window, and a heater.
rod((XI + 0.05, OS + 1.0, F + 1.75), (XI, OS + 1.0, F + 1.75), 0.012, 'td_steel')
for k in range(7):                                                                              # a radiator
    box((-16.3 + 0.09 * k, ON - 0.12, F + 0.12), (-16.24 + 0.09 * k, ON - 0.02, F + 0.78), 'td_plain', (214, 210, 196))
for z in (0.2, 0.72):
    rod((-16.32, ON - 0.07, F + z), (-15.68, ON - 0.07, F + z), 0.025, 'td_plain', (214, 210, 196))
m.solid((-16.3, ON - 0.12, F), (-15.7, ON, F + 0.78))

# ------------------------------------------------------------------------------------------------------------- the hall
# The bench for people who wait, under the list of fares.
BX0, BX1 = -18.6, -16.6
box((BX0, HN - 0.46, F + 0.4), (BX1, HN - 0.04, F + 0.46), 'td_wood', (180, 132, 90))
box((BX0, HN - 0.07, F + 0.62), (BX1, HN - 0.02, F + 0.92), 'td_wood', (180, 132, 90))
for x in (BX0 + 0.08, BX1 - 0.14):
    box((x, HN - 0.43, F), (x + 0.06, HN - 0.07, F + 0.4), 'td_steel', (60, 62, 68))
    box((x, HN - 0.07, F + 0.4), (x + 0.06, HN - 0.04, F + 0.62), 'td_steel', (60, 62, 68))
m.solid((BX0, HN - 0.46, F), (BX1, HN, F + 0.46))
picture_on(1, HN - 0.012, -17.6, F + 1.65, 0.9, 0.9, -1, 'td_fares', frame=(100, 72, 50))
picture_on(0, XB - 0.012, -0.45, F + 2.2, 2.8, 0.7, -1, 'td_name', frame=(150, 120, 70))
picture_on(0, XB - 0.012, -0.45, F + 1.35, 1.0, 0.5, -1, 'td_photos', uv=(0, 0, 1, 0.5), frame=(100, 72, 50))
rod((XB - 0.002, -2.85, F + 2.3), (XB - 0.03, -2.85, F + 2.3), 0.215, 'td_plain', (40, 40, 44), sides=14)
rod((XB - 0.002, -2.85, F + 2.3), (XB - 0.04, -2.85, F + 2.3), 0.19, 'td_plain', (240, 238, 228), sides=14)
box((XB - 0.047, -2.858, F + 2.3), (XB - 0.042, -2.842, F + 2.44), 'td_plain', (30, 30, 30))
box((XB - 0.047, -2.95, F + 2.292), (XB - 0.042, -2.85, F + 2.308), 'td_plain', (30, 30, 30))
# A rubber mat at the door, a pot with a tired plant, an umbrella stand.
flat(XI + 0.12, XI + 1.0, HINGE + 0.15, HINGE + 1.35, F + 0.008, 1, 'td_tyre', 0.4, colour=(90, 90, 90))
px, py = XB - 0.35, HN - 0.35
rod((px, py, F), (px, py, F + 0.38), 0.15, 'td_plain', (170, 90, 60), sides=10, end_radius=0.21)
for k in range(9):
    a, high = k * 0.7, 0.45 + 0.09 * (k % 4)
    rod((px, py, F + 0.36), (px + 0.2 * math.cos(a), py + 0.2 * math.sin(a), F + 0.38 + high), 0.022, 'td_plain', (78, 110 + 6 * k, 56), sides=3, end_radius=0.004, caps=False)
m.solid((px - 0.2, py - 0.2, F), (px + 0.2, py + 0.2, F + 0.6))

# ------------------------------------------------------------------------------------------------------------- the drivers' room
# The counter with the coffee machine, on the wall to the hall.
box((-18.3, DS + 0.02, F + 0.86), (-16.3, DS + 0.58, F + 0.91), 'td_dark', (120, 90, 70))
box((-18.28, DS + 0.02, F), (-16.32, DS + 0.54, F + 0.86), 'td_wood', (150, 112, 80), solid=True)
for x in (-17.79, -17.3, -16.81):
    box((x - 0.006, DS + 0.54, F + 0.08), (x + 0.006, DS + 0.545, F + 0.8), 'td_dark', (60, 40, 30))
for x in (-17.9, -17.45, -16.95, -16.7):
    box((x, DS + 0.545, F + 0.55), (x + 0.04, DS + 0.565, F + 0.7), 'td_steel', (190, 190, 196))
CT = F + 0.91
box((-18.1, DS + 0.08, CT), (-17.75, DS + 0.42, CT + 0.06), 'td_plain', (40, 40, 44))                    # the coffee machine
box((-18.1, DS + 0.08, CT + 0.06), (-17.75, DS + 0.2, CT + 0.36), 'td_plain', (40, 40, 44))
box((-18.1, DS + 0.08, CT + 0.3), (-17.75, DS + 0.42, CT + 0.42), 'td_plain', (56, 56, 60))
rod((-17.92, DS + 0.31, CT + 0.06), (-17.92, DS + 0.31, CT + 0.2), 0.075, 'td_plain', (96, 60, 34), sides=10, end_radius=0.065)
rod((-17.92, DS + 0.31, CT + 0.2), (-17.92, DS + 0.31, CT + 0.23), 0.068, 'td_plain', (40, 40, 44), sides=10)
for k, colour in enumerate(((200, 60, 40), (230, 226, 210), (60, 110, 90), (226, 180, 60))):
    sets.cup(p, (-17.45 + 0.17 * k, DS + 0.2 + 0.1 * (k % 2), CT), 40 * k, colour, mug=True)
rod((-16.55, DS + 0.28, CT), (-16.55, DS + 0.28, CT + 0.2), 0.09, 'td_plain', (232, 228, 210), sides=10)
picture_on(1, DS + 0.012, -17.3, F + 1.75, 1.1, 0.55, 1, 'td_photos', uv=(0, 0.5, 1, 1), frame=(100, 72, 50))

# The television on a low cupboard at the far wall, the table before the sofa, and a rug.
SOFA_X, SOFA_Y, TV_Y = -17.4, 6.5, DN - 0.35
box((SOFA_X - 0.6, TV_Y - 0.28, F), (SOFA_X + 0.6, TV_Y + 0.3, F + 0.5), 'td_dark', (150, 108, 76), solid=True)
box((SOFA_X - 0.02, TV_Y - 0.286, F + 0.06), (SOFA_X + 0.0, TV_Y - 0.28, F + 0.44), 'td_dark', (60, 40, 30))
flat(SOFA_X - 1.5, SOFA_X + 1.5, SOFA_Y - 0.1, TV_Y - 0.45, F + 0.007, 1, 'td_carpet', 3.0, colour=(150, 70, 60))
box((SOFA_X - 0.55, 7.35, F + 0.36), (SOFA_X + 0.55, 7.85, F + 0.42), 'td_wood', (150, 108, 74))
for x in (SOFA_X - 0.5, SOFA_X + 0.44):
    for y in (7.4, 7.74):
        box((x, y, F), (x + 0.06, y + 0.06, F + 0.36), 'td_wood', (130, 92, 62))
m.solid((SOFA_X - 0.55, 7.35, F), (SOFA_X + 0.55, 7.85, F + 0.42))
rod((SOFA_X - 0.25, 7.58, F + 0.42), (SOFA_X - 0.25, 7.58, F + 0.45), 0.08, 'td_steel', (150, 150, 158), sides=10, end_radius=0.092)     # an ashtray
rod((SOFA_X - 0.25, 7.58, F + 0.451), (SOFA_X - 0.25, 7.58, F + 0.453), 0.066, 'td_plain', (60, 58, 56), sides=10)
box((SOFA_X + 0.2, 7.5, F + 0.42), (SOFA_X + 0.38, 7.56, F + 0.445), 'td_plain', (30, 30, 34))
sets.cup(p, (SOFA_X + 0.35, 7.72, F + 0.42), 0, (200, 60, 40), mug=True)

# The card table with three chairs.
TAB_X, TAB_Y = -14.9, 4.5
HALF = 0.38                                 # half the side of the card table
box((TAB_X - HALF, TAB_Y - HALF, F + 0.70), (TAB_X + HALF, TAB_Y + HALF, F + 0.74), 'td_dark', (120, 90, 70))
quad([(TAB_X - 0.33, TAB_Y - 0.33, F + 0.741), (TAB_X + 0.33, TAB_Y - 0.33, F + 0.741), (TAB_X + 0.33, TAB_Y + 0.33, F + 0.741),
      (TAB_X - 0.33, TAB_Y + 0.33, F + 0.741)], (0, 0, 1), 'td_cloth', (44, 120, 76))
for dx in (-HALF + 0.04, HALF - 0.1):
    for dy in (-HALF + 0.04, HALF - 0.1):
        box((TAB_X + dx, TAB_Y + dy, F), (TAB_X + dx + 0.06, TAB_Y + dy + 0.06, F + 0.7), 'td_dark', (100, 72, 54))
m.solid((TAB_X - HALF, TAB_Y - HALF, F), (TAB_X + HALF, TAB_Y + HALF, F + 0.74))


def chair(x, y, facing):
    """A wooden chair. facing: the direction in which its sitter looks, in degrees, 90 is +y."""
    a = sets.turn(facing - 270)

    def part(x0, y0, z0, x1, y1, z1, colour=(150, 106, 74), solid=False):
        """A box in the frame of the chair, whose front is -y."""
        c = np.array([[u, v, 0] for u in (x0, x1) for v in (y0, y1)]) @ a + (x, y, 0)
        low, high = (*c[:, :2].min(0).round(4), F + z0), (*c[:, :2].max(0).round(4), F + z1)
        box(low, high, 'td_wood', colour, solid=solid)
    part(-0.22, -0.22, 0.42, 0.22, 0.2, 0.47, (110, 60, 50), solid=True)
    for u in (-0.21, 0.17):
        for v in (-0.21, 0.16):
            part(u, v, 0.0, u + 0.04, v + 0.04, 0.42)
        part(u, 0.17, 0.47, u + 0.04, 0.21, 0.95)
    part(-0.21, 0.17, 0.72, 0.21, 0.205, 0.93)
    part(-0.21, 0.17, 0.57, 0.21, 0.2, 0.63)
    back = np.array([[u, v, 0] for u in (-0.21, 0.21) for v in (0.17, 0.21)]) @ a + (x, y, 0)
    m.solid((*back[:, :2].min(0), F + 0.47), (*back[:, :2].max(0), F + 0.95))


SEAT_AWAY = 0.95                            # from the middle of the table to the middle of a chair
chair(TAB_X - SEAT_AWAY, TAB_Y, 0)
chair(TAB_X + SEAT_AWAY, TAB_Y, 180)
chair(TAB_X, TAB_Y + SEAT_AWAY, 270)


def playing_card(x, y, turn_, face=True):
    a = sets.turn(turn_)
    c = [tuple(np.array([x, y, F + 0.744 + rng.random() * 0.002]) + np.array([u, v, 0]) @ a) for u, v in ((-0.032, -0.046), (0.032, -0.046), (0.032, 0.046), (-0.032, 0.046))]
    quad(c, (0, 0, 1), 'td_plain', (250, 248, 240) if face else (170, 40, 40))


for k in range(5):
    playing_card(TAB_X - 0.24 + 0.012 * k, TAB_Y - 0.12 + 0.055 * k, 80 + 8 * k, False)
    playing_card(TAB_X + 0.25 - 0.01 * k, TAB_Y - 0.1 + 0.055 * k, 280 - 8 * k, False)
for k in range(4):
    playing_card(TAB_X - 0.11 + 0.074 * k, TAB_Y + rng.uniform(-0.015, 0.015), rng.uniform(-9, 9), True)
for dx, dy in ((0.17, 0.23), (-0.12, -0.25)):
    for k in range(4):
        rod((TAB_X + dx, TAB_Y + dy, F + 0.741 + 0.008 * k), (TAB_X + dx, TAB_Y + dy, F + 0.748 + 0.008 * k), 0.022, 'td_plain',
            ((200, 40, 30), (230, 230, 220))[k % 2], sides=7)

# Lockers along the back wall, with a name on each.
names = Image.new('RGB', (512, 256), (232, 226, 205))
d = ImageDraw.Draw(names)
for k, name in enumerate(('RUBY', 'OTIS', 'MARCO', 'LOU', 'HECTOR', 'DEE', 'EDDIE', 'SPARE')):
    x, y = (k % 4) * 128, (k // 4) * 128
    centred(d, (x + 64, y + 64), name, font('Inkfree', 40), BLUE_INK, 116)
p.texture('td_who', names)
for k in range(8):
    y = 4.85 + 0.5 * k
    box((XB - 0.5, y, F), (XB - 0.02, y + 0.49, F + 1.85), 'td_steel', (110, 134, 138), solid=True,
        faces={'x': {'texture': 'td_locker', 'fit': True, 'colour': (140, 168, 172)}})
    picture_on(0, XB - 0.506, y + 0.245, F + 1.6, 0.26, 0.13, -1, 'td_who', uv=((k % 4) / 4 + 0.01, (k // 4) / 2 + 0.12, (k % 4) / 4 + 0.24, (k // 4) / 2 + 0.38))
box((XB - 0.45, 5.0, F + 1.85), (XB - 0.1, 5.6, F + 2.1), 'td_box', fit=True)
box((XB - 0.45, 7.1, F + 1.85), (XB - 0.1, 7.5, F + 2.02), 'td_cloth', (90, 80, 110))

# Lost property: shelves on the back wall near the door.
LX = XB - 0.02
for z in (0.55, 1.05, 1.55):
    box((LX - 0.42, 2.0, F + z), (LX, 4.3, F + z + 0.04), 'td_wood', (170, 128, 90))
for y in (2.0, 4.26):
    box((LX - 0.42, y, F), (LX, y + 0.04, F + 1.95), 'td_wood', (140, 104, 74))
m.solid((LX - 0.42, 2.0, F), (LX, 4.3, F + 1.95))
picture_on(0, LX - 0.03, 3.15, F + 2.12, 1.2, 0.28, -1, 'td_lost')
# The flamingo, on the top shelf: two thin legs, a round body, a neck like an S and a bent beak.
PINK = (238, 130, 150)
fy, z = 2.45, F + 1.59
rod((LX - 0.2, fy, z), (LX - 0.2, fy, z + 0.03), 0.11, 'td_plain', (90, 130, 80), sides=10)
for dy in (-0.03, 0.03):
    rod((LX - 0.2, fy + dy, z + 0.03), (LX - 0.2, fy + dy, z + 0.3), 0.008, 'td_plain', (230, 150, 60), sides=4, caps=False)
rod((LX - 0.2, fy + 0.15, z + 0.34), (LX - 0.2, fy, z + 0.37), 0.02, 'td_plain', PINK, sides=8, end_radius=0.09)
rod((LX - 0.2, fy, z + 0.37), (LX - 0.2, fy - 0.11, z + 0.36), 0.09, 'td_plain', PINK, sides=8, end_radius=0.05)
neck = [(fy - 0.09, 0.39), (fy - 0.17, 0.45), (fy - 0.16, 0.53), (fy - 0.09, 0.57), (fy - 0.1, 0.63), (fy - 0.15, 0.65)]
for (y0, z0), (y1, z1) in zip(neck, neck[1:]):
    stretch = 0.012 / math.hypot(y1 - y0, z1 - z0)
    rod((LX - 0.2, y0 - (y1 - y0) * stretch, z + z0 - (z1 - z0) * stretch), (LX - 0.2, y1 + (y1 - y0) * stretch, z + z1 + (z1 - z0) * stretch), 0.022, 'td_plain', PINK, sides=6, caps=False)
rod((LX - 0.2, fy - 0.14, z + 0.65), (LX - 0.2, fy - 0.2, z + 0.645), 0.03, 'td_plain', PINK, sides=6)
rod((LX - 0.2, fy - 0.2, z + 0.645), (LX - 0.2, fy - 0.26, z + 0.6), 0.016, 'td_plain', (40, 36, 36), sides=5, end_radius=0.004)
picture_on(0, LX - 0.425, 2.75, F + 1.5, 0.24, 0.12, -1, 'td_flam')
# One shoe, the envelope with the ring, an umbrella, a case, a bear without an eye, a hat.
SHOE = (116, 62, 34)
box((LX - 0.3, 3.2, F + 1.59), (LX - 0.18, 3.48, F + 1.61), 'td_plain', (36, 28, 22))                         # sole
rod((LX - 0.24, 3.24, F + 1.64), (LX - 0.24, 3.34, F + 1.645), 0.05, 'td_plain', SHOE, sides=8, end_radius=0.052)   # heel
rod((LX - 0.24, 3.34, F + 1.645), (LX - 0.24, 3.48, F + 1.63), 0.052, 'td_plain', SHOE, sides=8, end_radius=0.028)  # toe
rod((LX - 0.24, 3.29, F + 1.67), (LX - 0.24, 3.29, F + 1.71), 0.048, 'td_plain', SHOE, sides=8, end_radius=0.044)
rod((LX - 0.24, 3.29, F + 1.71), (LX - 0.24, 3.29, F + 1.712), 0.036, 'td_plain', (40, 28, 20), sides=8)
quad([(LX - 0.39, 3.75, F + 1.6), (LX - 0.39, 4.1, F + 1.6), (LX - 0.25, 4.1, F + 1.8), (LX - 0.25, 3.75, F + 1.8)], (-0.8, 0, 0.6), 'td_envelope',
     uv=[(1, 1), (0, 1), (0, 0), (1, 0)], light=1.0)
for k in range(10):
    a0, a1 = k * math.pi / 5, (k + 1) * math.pi / 5
    rod((LX - 0.34 + 0.022 * math.cos(a0), 3.66 + 0.022 * math.sin(a0), F + 1.6), (LX - 0.34 + 0.022 * math.cos(a1), 3.66 + 0.022 * math.sin(a1), F + 1.6),
        0.006, 'td_plain', (232, 190, 70), sides=4, caps=False)
box((LX - 0.36, 2.15, F + 1.09), (LX - 0.06, 2.75, F + 1.42), 'td_cloth', (130, 90, 56))                     # a case
for y in (2.3, 2.6):
    box((LX - 0.362, y - 0.015, F + 1.09), (LX - 0.36, y + 0.015, F + 1.42), 'td_plain', (60, 40, 28))
FUR, MUZZLE = (176, 122, 70), (214, 176, 126)
rod((LX - 0.2, 3.25, F + 1.1), (LX - 0.2, 3.25, F + 1.25), 0.085, 'td_cloth', FUR, sides=8, end_radius=0.055)        # the bear: body
rod((LX - 0.2, 3.25, F + 1.25), (LX - 0.2, 3.25, F + 1.3), 0.055, 'td_cloth', FUR, sides=8, end_radius=0.08)         # head
rod((LX - 0.2, 3.25, F + 1.3), (LX - 0.2, 3.25, F + 1.38), 0.08, 'td_cloth', FUR, sides=8, end_radius=0.045)
for dy in (-1, 1):
    rod((LX - 0.19, 3.25 + 0.058 * dy, F + 1.39), (LX - 0.22, 3.25 + 0.058 * dy, F + 1.39), 0.03, 'td_cloth', FUR, sides=8)
    rod((LX - 0.22, 3.25 + 0.06 * dy, F + 1.2), (LX - 0.3, 3.25 + 0.1 * dy, F + 1.15), 0.028, 'td_cloth', FUR, sides=6)    # arm
    rod((LX - 0.22, 3.25 + 0.05 * dy, F + 1.12), (LX - 0.37, 3.25 + 0.08 * dy, F + 1.12), 0.033, 'td_cloth', FUR, sides=6)  # leg
rod((LX - 0.26, 3.25, F + 1.31), (LX - 0.3, 3.25, F + 1.305), 0.035, 'td_cloth', MUZZLE, sides=7, end_radius=0.018)
rod((LX - 0.3, 3.25, F + 1.31), (LX - 0.31, 3.25, F + 1.31), 0.011, 'td_plain', (20, 20, 20), sides=5)
rod((LX - 0.27, 3.22, F + 1.345), (LX - 0.285, 3.22, F + 1.345), 0.01, 'td_plain', (20, 20, 20), sides=5)          # one eye
rod((LX - 0.2, 3.9, F + 1.09), (LX - 0.2, 3.9, F + 1.11), 0.17, 'td_plain', (60, 56, 60), sides=12)          # a hat
rod((LX - 0.2, 3.9, F + 1.11), (LX - 0.2, 3.9, F + 1.22), 0.095, 'td_plain', (60, 56, 60), sides=10, end_radius=0.08)
box((LX - 0.34, 2.2, F + 0.59), (LX - 0.04, 2.55, F + 0.85), 'td_box', fit=True)
rod((LX - 0.3, 2.75, F + 0.64), (LX - 0.2, 3.7, F + 0.66), 0.032, 'td_plain', (40, 50, 110), sides=6, end_radius=0.012)   # an umbrella
rod((LX - 0.3, 2.75, F + 0.64), (LX - 0.32, 2.62, F + 0.72), 0.012, 'td_wood', sides=4)
# The crutch leans beside the shelves.
for dy in (-0.05, 0.05):
    rod((LX - 0.3, 4.45 + dy * 0.3, F + 0.02), (LX - 0.02, 4.45 + dy * 1.6, F + 1.3), 0.016, 'td_steel', (200, 202, 208), sides=5)
rod((LX - 0.02, 4.34, F + 1.3), (LX - 0.02, 4.56, F + 1.3), 0.032, 'td_plain', (60, 56, 60), sides=6)
rod((LX - 0.15, 4.4, F + 0.7), (LX - 0.15, 4.5, F + 0.7), 0.022, 'td_plain', (60, 56, 60), sides=5)

# A notice board and the calendar of the drivers, on the far wall beside the television.
picture_on(1, DN - 0.012, -14.6, F + 1.6, 1.2, 0.8, -1, 'td_cork', frame=(120, 90, 60))
picture_on(1, DN - 0.03, -14.9, F + 1.65, 0.45, 0.45, -1, 'td_cal')
picture_on(1, DN - 0.028, -14.28, F + 1.5, 0.4, 0.3, -1, 'td_party')

# ------------------------------------------------------------------------------------------------------------- the furniture of the game
R = sets.Set(p, 'furniture', (0, 0, F), 270, 0)          # its frame is that of the building, from our floor
chair_ = R.game(1663, -17.55, -3.78, spin=180)            # the chair of the dispatcher looks north
m.solid((-17.82, -4.05, F), (-17.28, -3.51, F + 0.5))
sofa = R.game(1764, SOFA_X, SOFA_Y, spin=180)             # its front to the north, to the television
tv = R.game(1748, SOFA_X, TV_Y, z=0.5, spin=0)
m.make()
g.make(glass=True)
# The sign outside is a model of its own, so that it is drawn from the street.
sign_part = SG.mesh.part()
p.wall_sign([sign_part], (0, 0, 0), name='ar_td_sign')

sets.drinks_machine(p, (XB, -4.9, F), 180, kinds=('sprunk',), waste_bin=False)

# ------------------------------------------------------------------------------------------------------------- the doors
p.door('shop', (DOOR_X, HINGE, F), 90)
p.door('office', (OX, OFFICE_DOOR[0] - 0.03, F), 90)
p.door('steel', (GARAGE_DOOR[0] - 0.03, (GN + OS) / 2, F), 0)
p.door('panel', (ROOM_DOOR[0] - 0.03, (HN + DS) / 2, F), 0)

p.opening((FRONT, GATE[0], F), (XI, GATE[1], GATE_TOP), axis=0)
p.opening((FRONT, jambs[1], F), (XI, jambs[2], F + 2.39), axis=0)
p.opening((FRONT, jambs[0], F), (XI, HINGE - 0.02, GLASS_TOP), axis=0)
p.opening((FRONT, HINGE + 1.52, F), (XI, jambs[3], GLASS_TOP), axis=0)
p.opening((FRONT, jambs[1], F + 2.48), (XI, jambs[2], GLASS_TOP), axis=0)


def W(x, y, z):
    return p.world((x, y, z))[0]


# ------------------------------------------------------------------------------------------------------------- the zone and the sound
a, b = W(FRONT - 0.1, GS - 0.2, F - 1), W(XG + 0.2, DN + 0.2, CG + 0.4)
p.ini = '''[Indoor.TaxiDepotLV]
; a warehouse that never had an enex
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
NameText=Nightjar Cab Co.
Sky=4
Windows=1
''' % (*a, *b)

music.add(p, 'radio', (-18.28, ON - 0.37, T + 0.12), 'K-Jah West', hours=(0, 7, 18, 24), volume=0.3, reach=12,
          doors=[(-19.7, HINGE + 0.75, F), (-19.7, (GATE[0] + GATE[1]) / 2, F)])

# ------------------------------------------------------------------------------------------------------------- the people and their night
h = life.Home(p)
for name, x, y in (('street', -22.0, 0.3), ('step', -20.6, 0.3), ('in', -18.6, 0.3), ('hall', -14.15, -0.4), ('passage', -14.05, -3.55),
                   ('office', -15.0, -3.55), ('seat_way', -16.5, -3.27), ('garage_in', -14.05, -5.4), ('garage', -14.05, -7.6),
                   ('bay', -14.6, -9.9), ('nose', -17.9, -10.2), ('bonnet', -17.6, -12.6), ('bench', -11.45, -9.7),
                   ('room_in', -14.15, 0.8), ('room', -14.15, 2.6), ('middle', -16.9, 3.6), ('sofa_way', -15.9, 7.6), ('cards_way', TAB_X - 0.81, TAB_Y + 1.14),
                   ('cards_far', TAB_X - 1.14, TAB_Y + 0.81)):
    h.point(name, x, y, F)
h.link('street', 'step', 'in', 'hall', 'passage', 'office', 'seat_way')
h.link('passage', 'garage_in', 'garage', 'bay', 'nose', 'bonnet')
h.link('bay', 'bench')
h.link('hall', 'room_in', 'room', 'middle', 'cards_far', 'cards_way')
h.link('cards_way', 'sofa_way')
h.spot('desk', 'seat_way', (-17.55, -3.78), (0, 1), 'at_table', F, up=0.08)
h.spot('engine', 'bonnet', (CAB_X - 3.2, CAB_Y + 0.15), (1, 0), 'look', F)
h.spot('workbench', 'bench', (XG - 0.95, -9.7), (1, 0), 'wash', F)
h.spot('sofa', 'sofa_way', (SOFA_X + 0.45, SOFA_Y + 0.05), (0, 1), 'sit', F, up=0.07)
h.spot('cards_a', 'cards_way', (TAB_X - SEAT_AWAY, TAB_Y), (1, 0), 'at_table', F, up=0.08)
h.spot('cards_b', 'cards_far', (TAB_X, TAB_Y + SEAT_AWAY), (0, -1), 'at_table', F, up=0.08)
h.away(-23.0, -27.0, F)
h.away(-23.0, 27.0, F)
h.away_during('TAXIODD')
h.person(89, 'woman', {7: 'out', 17: 'desk'})
h.person(261, 'man', {3: 'out', 19: 'sofa', 22: 'out', 23: 'cards_a', 1: 'sofa'})
h.person(262, 'man', {0: 'cards_b', 2: 'out', 20: 'cards_b', 22: 'out'})
h.person(50, 'man', {8: 'engine', 12: 'cards_a', 13: 'workbench', 15: 'engine', 18: 'out'})

# ------------------------------------------------------------------------------------------------------------- what must work
p.street = W(-23.0, 0.3, F + 0.3)
p.goals = {name: W(x, y, F + 0.1) for name, (x, y) in (
    ('inside the front door', (-18.4, 0.3)), ('in the hall', (-13.6, -0.4)), ('at the bench', (-17.6, 0.4)), ('at the drinks machine', (-13.8, -4.9)),
    ('at the keys', (-16.4, -5.0)), ('at the map', (-17.55, -5.4)), ('behind the gate', (-18.6, -10.0)), ('in the free bay', (-14.6, -8.6)),
    ('at the bonnet', (-17.6, -12.9)), ('at the work bench', (-11.5, -9.6)), ('at the drums', (-11.0, -7.7)), ('at the sofa', (-15.6, 6.4)),
    ('at the card table', (-16.6, 4.0)), ('at the lockers', (-13.6, 7.5)), ('at lost property', (-13.6, 3.1)), ('at the coffee', (-17.3, 2.7)),
    ('at the television', (-15.8, 8.4)))}
EYES = [W(x, y, F + 1.7) for x, y in ((-18.6, 0.3), (-14.0, -0.4), (-14.0, -5.0), (-16.3, -4.6), (-18.6, -5.4), (-18.8, -10.0), (-14.5, -9.0),
                                      (-17.5, -14.0), (-11.0, -12.0), (-14.0, 2.4), (-18.5, 4.0), (-14.0, 8.4), (-18.8, 8.4), (-18.9, 0.9))]

VIEWS = {   # name: (eye, target) in the frame of the building
    'street': ((-36.0, -5.0, F + 3.4), (-20.0, -4.0, F + 1.9)),
    'gate': ((-26.0, -9.6, F + 1.8), (-15.0, -11.4, F + 1.1)),
    'garage': ((-19.0, -7.2, F + 2.3), (-12.5, -13.4, F + 0.7)),
    'bench': ((-15.0, -7.4, F + 2.0), (-10.4, -11.0, F + 1.1)),
    'garage_back': ((-11.0, -7.3, F + 2.3), (-17.5, -13.5, F + 0.8)),
    'bonnet': ((-18.8, -10.9, F + 1.9), (-16.0, -13.2, F + 0.8)),
    'door': ((-22.8, 0.0, F + 1.7), (-14.0, -1.0, F + 1.4)),
    'hall': ((-19.1, -1.6, F + 1.9), (-13.0, 0.3, F + 1.2)),
    'hall_back': ((-13.0, 0.9, F + 1.9), (-18.2, -2.2, F + 1.1)),
    'office_glass': ((-16.0, 0.9, F + 1.75), (-18.0, -4.0, F + 1.1)),
    'office': ((-16.1, -3.1, F + 2.1), (-18.3, -6.0, F + 1.1)),
    'desk': ((-16.3, -4.7, F + 1.9), (-17.9, -2.6, F + 0.8)),
    'keys': ((-17.4, -4.9, F + 1.6), (-15.6, -5.2, F + 1.25)),
    'room': ((-13.0, 2.1, F + 2.3), (-18.0, 7.0, F + 0.7)),
    'sofa': ((-18.9, 4.4, F + 2.0), (-16.9, 9.0, F + 0.7)),
    'cards': ((-17.0, 3.0, F + 2.0), (-14.6, 4.8, F + 0.7)),
    'lost': ((-14.9, 3.0, F + 1.7), (-12.5, 3.3, F + 1.25)),
    'lockers': ((-16.2, 4.2, F + 2.0), (-12.6, 7.4, F + 1.0)),
    'coffee': ((-15.6, 3.9, F + 1.8), (-17.6, 1.6, F + 1.1)),
    'window': ((-24.0, 5.0, F + 1.7), (-18.0, 3.0, F + 1.1)),
}


def picture(name, size=(800, 500), fov=75, **options):
    return scene.picture(p.things(), W(*VIEWS[name][0]), W(*VIEWS[name][1]), size, fov, **options)


def plan(size=(1700, 1100), swings=True):
    """The place from above, cut below the ceilings."""
    return scene.picture(p.things(), W(-15.0, -3.0, 26.0), W(-14.999, -3.0, F), size, 57, cut=p.building.position[2] + F + 2.4,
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
        contact([picture(n) for n in ('gate', 'garage', 'office_glass', 'room')] + [picture('lost'), picture('street')]).save(os.path.join(folder, 'progress.png'))
    print(folder)
