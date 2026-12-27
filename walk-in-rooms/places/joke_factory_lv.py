"""Holloway Novelty Works: a small factory for joke articles that takes its work very seriously.

It is one unit of the long warehouse behind the bike school in Las Venturas (vgsbikeschl04), at the painted door and window of the
middle bay. We cut a real window and a steel door into the east front and build one hall behind them, 16 x 12 m.

    front      parcels for serious addresses on the bench under the window, the office to the right of the door
    middle     the cushion line: cut, glue, finish. Beside it the testing chair with its chart
    left       false noses by size on the wall, moustaches drying on lines at the back
    right      a barrel of flies, itching powder under glass, the machine that puts springs into tins, the cigar boxes

The story, for those who look: the founder's desk has one plain pencil on it, and a card says that it is the only thing here that
works. There is no radio: the cushions are tested by ear.

Positions of the room are (a, b, z): metres from the front wall into the room, metres from the south wall (the right hand of someone
who comes in), and height over the floor."""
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
import scene
import sets
from place import Place

p = Place('JokeFactoryLV', 'vgsbikeschl04', (1057.6, 1260.6), 100880)
B = p.building
assert np.allclose(B.rows, np.eye(3)), 'the building is turned now'
rng = random.Random(1958)

# ------------------------------------------------------------------------------------------------------------- the measures
XF, XO = 18.8, 19.02                          # the inner and the outer face of the front wall
XB = XF - 16.0
YS, YN = -10.9, 1.1
F, H = -4.77, 4.2
CL = F + H
PAINTED_DOOR = (-3.91, -2.69, -2.45)          # from, to, top
WIN = (-9.4, -5.3, -3.65, -2.45)              # from, to, sill, head
HINGE = -3.75                                 # the door turns on this y
DOOR = (HINGE + 0.03, HINGE + 0.92)           # the opening, 3 cm inside the leaf on each side
DOOR_TOP = F + 2.07


def at(a, b, z=0.0):
    return (XF - a, YS + b, F + z)


def W(a, b, z=0.0):
    return p.world(at(a, b, z))[0]


# ------------------------------------------------------------------------------------------------------------- textures
for name, archive, texture in (('jf_floor', 'int_kbsgarage3', 'bow_abattoir_conc2'), ('jf_wall', 'genintint711_1', 'cj_white_wall2'), ('jf_wood', 'cj_kitchen', 'cj_wood1'),
                               ('jf_steel', 'cj_office', 'chromepipe2_64hv')):
    p.texture(name, like=(archive, texture))
p.texture('jf_plain', Image.new('RGB', (8, 8), (236, 236, 236)), plain=True)


def font(name, size):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


SHEET = Image.new('RGB', (1024, 1024), (236, 230, 212))
D = ImageDraw.Draw(SHEET)
CELLS = {}
INK, RED, BLUE, PAPER, KRAFT, CREAM = (32, 28, 26), (170, 38, 30), (30, 46, 112), (238, 232, 214), (178, 140, 96), (242, 230, 198)


def cell(name, x, y, w, h, ground, lines=(), border=None):
    """A printed thing on the one sheet. lines: (text, height of the middle, size of the letters, font, colour)."""
    CELLS[name] = (x, y, x + w, y + h)
    D.rectangle((x, y, x + w - 1, y + h - 1), fill=ground)
    if border:
        D.rectangle((x + 6, y + 6, x + w - 7, y + h - 7), outline=border, width=4)
    for text, yy, size, face, colour in lines:
        f = font(face, size)
        while D.textlength(text, font=f) > w * 0.86:
            size -= 1
            f = font(face, size)
        D.text((x + w / 2, y + yy), text, font=f, fill=colour, anchor='mm')


cell('front', 0, 0, 1024, 192, (34, 60, 52), [('HOLLOWAY NOVELTY WORKS', 76, 70, 'georgiab', CREAM),
                                              ('Est. 1958   -   Makers to the Trade', 146, 36, 'georgia', (214, 196, 140))], (214, 196, 140))
cell('chart', 0, 192, 320, 416, PAPER, [('CUSHION REPORT', 34, 34, 'arialbd', INK), ('Model 4', 70, 24, 'arial', INK)], INK)
for k, (word, colour, ticks) in enumerate((('TOO LONG', RED, 3), ('TOO SAD', BLUE, 5), ('GOOD', (30, 110, 50), 1))):
    y = 192 + 120 + 90 * k
    D.text((24, y), word, font=font('arialbd', 36), fill=colour, anchor='lm')
    for i in range(ticks):
        D.line((40 + 22 * i, y + 26, 52 + 22 * i, y + 56), fill=INK, width=5)
    D.line((20, y + 68, 300, y + 68), fill=(150, 150, 150), width=2)
cell('letter', 320, 192, 384, 416, (246, 242, 228))
for k, line in enumerate(('14 March 1987', '', 'Sirs,', '', 'I bought your Model 4', 'cushion.', '', 'It worked.', '', 'I wish to know what you',
                          'intend to do about it.', '', 'Yours faithfully,')):
    D.text((348, 218 + 25 * k), line, font=font('cour', 24), fill=INK)
D.text((370, 582), 'H. Pettigrew, J.P.', font=font('Inkfree', 30), fill=BLUE, anchor='lm')
for k, (head, sub, who) in enumerate((('CERTIFICATE OF MERIT', 'Loudest Exhibit', 'Novelty Trade Fair 1974'),
                                      ('SILVER MEDAL', 'Artificial Noses', 'Guild of Makers 1981'),
                                      ('DIPLOMA', 'For Thirty Years', 'of Steady Surprises'))):
    cell('award%d' % k, 704, 192 + 140 * k, 320, 136, CREAM, [(head, 34, 28, 'georgiab', INK), (sub, 72, 26, 'georgia', RED),
                                                            (who, 106, 20, 'georgia', INK)], (168, 128, 52))
for k, (one, two, three) in enumerate((('THE MANAGER', 'First Bank of Venturas', 'BY HAND'), ('THE PRINCIPAL', 'School for Judges', 'San Fierro'),
                                       ('THE SECRETARY', 'Institute of Actuaries', 'Los Santos'), ('THE DIRECTOR', 'Funeral Guild', 'Red County'))):
    cell('address%d' % k, k * 256, 608, 256, 144, PAPER, [(one, 34, 28, 'arialbd', INK), (two, 74, 24, 'arial', INK), (three, 112, 22, 'arial', INK)],
         (120, 100, 80))
cell('bang', 0, 752, 128, 80, (250, 246, 232), [('BANG', 40, 44, 'ariblk', RED)])
for k, text in enumerate(('1', '2', '3', '4', '5')):
    cell('size%d' % k, 128 + 64 * k, 752, 64, 40, PAPER, [(text, 20, 30, 'arialbd', INK)])
cell('noses', 448, 752, 384, 64, (60, 44, 34), [('NOSES  -  BY SIZE', 32, 40, 'georgiab', CREAM)])
cell('powder', 128, 792, 320, 64, PAPER, [('ITCHING POWDER', 32, 36, 'arialbd', INK)], INK)
cell('card', 832, 752, 192, 112, (250, 248, 238), [('the only thing', 34, 28, 'Inkfree', INK), ('here that works', 76, 28, 'Inkfree', INK)])
cell('cigars', 0, 864, 256, 80, (108, 48, 30), [('CIGARS', 30, 38, 'georgiab', (232, 196, 120)), ('presentation box', 62, 20, 'georgia', (232, 196, 120))],
     (232, 196, 120))
cell('tin', 256, 864, 96, 80, (176, 180, 190))                    # wraps round the front half of a tin: steel, then the label
D.rectangle((256, 878, 351, 930), fill=(226, 190, 60))
for text, y in (('SALTED', 893), ('NUTS', 916)):
    D.text((304, y), text, font=font('ariblk', 14), fill=(90, 40, 20), anchor='mm')
cell('board', 512, 864, 320, 160, (40, 56, 48))
D.text((672, 884), 'ORDERS THIS WEEK', font=font('Inkfree', 26), fill=(232, 232, 224), anchor='mm')
for k, line in enumerate(('Cushions ......... 240', 'Noses no. 3 ....... 85', 'Moustaches ........ 60', 'Flies (gross) ....... 4')):
    D.text((528, 918 + 27 * k), line, font=font('Inkfree', 24), fill=(232, 232, 224), anchor='lm')
cell('gauge', 832, 880, 96, 96, (132, 150, 142))                   # the corners have the colour of the machine
D.ellipse((836, 884, 924, 972), fill=(232, 232, 226), outline=INK, width=4)
for k in range(9):
    q = math.pi * (1.25 - k * 0.1875)
    D.line((880 + 32 * math.cos(q), 928 - 32 * math.sin(q), 880 + 40 * math.cos(q), 928 - 40 * math.sin(q)), fill=INK, width=3)
D.line((880, 928, 906, 906), fill=RED, width=5)
cell('clock', 928, 880, 96, 96, (244, 240, 226))
D.ellipse((930, 882, 1021, 973), outline=INK, width=5)
for k in range(12):
    q = k * math.pi / 6
    D.line((976 + 34 * math.cos(q), 928 + 34 * math.sin(q), 976 + 41 * math.cos(q), 928 + 41 * math.sin(q)), fill=INK, width=3)
D.line((976, 928, 976, 900), fill=INK, width=5)
D.line((976, 928, 956, 940), fill=INK, width=5)
RUBBER_SEEN, PRINT = (196, 121, 127), (92, 18, 28)     # the red rubber as the game's light shows it, and the print on it
cell('sit', 0, 944, 96, 80, RUBBER_SEEN, [('SIT', 40, 46, 'ariblk', PRINT)])
cell('grin', 96, 944, 96, 80, RUBBER_SEEN)
for x in (128, 160):
    D.ellipse((x - 6, 962, x + 6, 978), fill=PRINT)
D.arc((116, 958, 172, 1010), 25, 155, fill=PRINT, width=8)
cell('exit', 256, 944, 256, 64, (58, 74, 96), [('WORKS  ENTRANCE', 32, 28, 'arialbd', CREAM)])
p.texture('jf_sheet', SHEET)

# ------------------------------------------------------------------------------------------------------------- the meshes
S = sets.Set(p, 'room', (0, 0, 0), 270, 0)          # its frame is that of the building
m = S.mesh
GM = sets.Set(p, 'cabinet', (0, 0, 0), 270, 0)
g = GM.mesh
sets.glass(p)
CLEAR = sets.CLEAR_GLASS


def V(a, b, z=0.0):
    return np.array(at(a, b, z))


def box(a0, b0, z0, a1, b1, z1, texture='jf_wood', colour=(255, 255, 255), solid=False, skip='', tile=1.0):
    low, high = at(a1, b0, z0), at(a0, b1, z1)
    if z0 < 0.9 and 'z' not in skip:
        skip += 'z'
    m.box(low, high, texture, colour, skip=skip, tile=tile)
    if solid:
        m.solid(low, high)


def solid(a0, b0, a1, b1, z1, z0=0.0):
    m.solid(at(a1, b0, z0), at(a0, b1, z1))


def rod(p0, p1, radius, colour, texture='jf_plain', sides=6, **options):
    """A round bar between two points of the room, (a, b, z). caps=False where nobody sees an end."""
    m.rod(V(*p0), V(*p1), radius, texture, colour, sides=sides, **options)


def disc(a, b, z, radius, colour, sides=10, texture='jf_plain', light=1.0):
    c = V(a, b, z)
    m.face([c + (radius * math.cos(q), radius * math.sin(q), 0) for q in np.arange(sides) * 2 * math.pi / sides], (0, 0, 1), texture, colour,
           light=light)


def quad(points, normal, texture, colour=(255, 255, 255), tile=1.0, solid=False, light=None):
    m.face(points, normal, texture, colour, tile=tile, light=light)
    if solid:
        t = [(0, 1, 2), (0, 2, 3)]
        pts = np.asarray(points, float)
        m.collision.add_faces(pts, t, 4)
        m.collision.add_faces(pts, [q[::-1] for q in t], 4)


# Where a printed thing looks to, as a direction of the building.
NORMALS = {'front': (1, 0, 0), 'back': (-1, 0, 0), 'left': (0, -1, 0), 'right': (0, 1, 0)}


def printed(name, a, b, z, width, height, facing, mesh=None, tilt=0.0, light=1.0):
    """A thing of the sheet with its middle at (a, b, z). facing: a word of NORMALS or a direction. tilt: it leans back, in radians."""
    x0, y0, x1, y1 = CELLS[name]
    u0, v0, u1, v1 = (x0 + 0.5) / 1024, (y0 + 0.5) / 1024, (x1 - 0.5) / 1024, (y1 - 0.5) / 1024
    n = np.array(NORMALS.get(facing, facing), float)
    n /= np.linalg.norm(n)
    across = np.cross((0, 0, 1.0), n)
    up = np.array((0, 0, 1.0)) * math.cos(tilt) - n * math.sin(tilt)
    normal = n * math.cos(tilt) + np.array((0, 0, 1.0)) * math.sin(tilt)
    c = V(a, b, z)
    w, h = across * width / 2, up * height / 2
    (mesh or m).face([c - w - h, c + w - h, c + w + h, c - w + h], normal, 'jf_sheet', uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=light)


# ------------------------------------------------------------------------------------------------------------- the building
# The painted window and door go, and the collision of the front where they were.
HOLES = [((18.6, PAINTED_DOOR[0], F - 0.02), (XO - 0.003, PAINTED_DOOR[1], PAINTED_DOOR[2])),
         ((18.6, WIN[0], WIN[2]), (19.0, WIN[1], WIN[3]))]
parts, solidity = list(B.parts), B.collision
for low, high in HOLES:
    parts = [cut.part(q, low, high) for q in parts]
    solidity = cut.collision(solidity, low, (19.1, high[1], high[2]))
# The hall itself has nothing of the building in it.
solidity = cut.collision(solidity, (XB, YS, F - 0.01), (XF, YN, CL))
p.change_building(parts, solidity)
B = p.building

# ------------------------------------------------------------------------------------------------------------- the shell
WALL_LOW, WALL_HIGH = (112, 134, 118), (216, 208, 188)


def plane(axis, at_, a0, a1, z0, z1, facing, texture, holes=(), tile=2.0, colour=(255, 255, 255)):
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
            quad(c, n, texture, colour, tile, solid=True)


def walls(axis, at_, a0, a1, facing, holes=()):
    plane(axis, at_, a0, a1, F, F + 1.3, facing, 'jf_wall', holes, 2.0, WALL_LOW)
    plane(axis, at_, a0, a1, F + 1.3, CL, facing, 'jf_wall', holes, 2.0, WALL_HIGH)


xs = [XB + 4 * k for k in range(5)]
for x0, x1 in zip(xs, xs[1:]):
    for y0, y1 in ((YS, YS + 4), (YS + 4, YS + 8), (YS + 8, YN)):
        quad([(x0, y0, F), (x1, y0, F), (x1, y1, F), (x0, y1, F)], (0, 0, 1), 'jf_floor', (190, 182, 170), 3.0, solid=True)
        quad([(x0, y0, CL), (x1, y0, CL), (x1, y1, CL), (x0, y1, CL)], (0, 0, -1), 'jf_wall', (160, 156, 148), 2.0)
front_holes = [(PAINTED_DOOR[0], PAINTED_DOOR[1], F - 0.1, PAINTED_DOOR[2]), (WIN[0], WIN[1], WIN[2], WIN[3])]
walls(0, XF, YS, YN, -1, front_holes)
walls(0, XB, YS, YN, 1)
walls(1, YS, XB, XF, 1)
walls(1, YN, XB, XF, -1)
# Steel beams under the ceiling, and one along the middle.
for a in (3.0, 8.4, 13.4):
    box(a - 0.07, 0.0, H - 0.26, a + 0.07, 12.0, H - 0.2, 'jf_plain', (96, 76, 66))
    box(a - 0.015, 0.0, H - 0.2, a + 0.015, 12.0, H, 'jf_plain', (80, 64, 56), skip='Z')

# The doorway: a frame of blue steel in the place of the wider painted door.
FRAME = (58, 72, 112)
for low, high in (((XF, PAINTED_DOOR[0], F - 0.02), (XO - 0.003, DOOR[0], PAINTED_DOOR[2])), ((XF, DOOR[1], F - 0.02), (XO - 0.003, PAINTED_DOOR[1], PAINTED_DOOR[2])),
                  ((XF, DOOR[0], DOOR_TOP), (XO - 0.003, DOOR[1], PAINTED_DOOR[2]))):
    m.box(low, high, 'jf_plain', FRAME, solid=True)
# The floor of the doorway, a step of 10 cm over the pavement.
quad([(XF, DOOR[0], F), (XO, DOOR[0], F), (XO, DOOR[1], F), (XF, DOOR[1], F)], (0, 0, 1), 'jf_steel', (150, 150, 150), 0.5, solid=True)
quad([(XO, DOOR[0], F - 0.1), (XO, DOOR[1], F - 0.1), (XO, DOOR[1], F), (XO, DOOR[0], F)], (1, 0, 0), 'jf_steel', (110, 110, 110), 0.5)

sets.window(p, (XF, (WIN[0] + WIN[1]) / 2, F), 180, width=WIN[1] - WIN[0], sill=WIN[2] - F, height=WIN[3] - WIN[2], wall=XO - XF, panes=5,
            frame=(74, 88, 126), drapes=None)

# ------------------------------------------------------------------------------------------------------------- outside
SG = sets.Set(p, 'front', (0, 0, 0), 270, 0)
fm = SG.mesh
y0, y1, z0, z1 = -9.6, -2.6, -1.95 - 0.2, -0.85 - 0.2 + 0.2
z1 = z0 + (y1 - y0) * 192 / 1024
fm.box((19.02, y0 - 0.07, z0 - 0.07), (19.21, y1 + 0.07, z1 + 0.07), 'jf_plain', (190, 172, 120), skip='x')
u = CELLS['front']
fm.face([(19.215, y0, z0), (19.215, y1, z0), (19.215, y1, z1), (19.215, y0, z1)], (1, 0, 0), 'jf_sheet',
        uv=[(0, u[3] / 1024), (1, u[3] / 1024), (1, 0), (0, 0)], light=1.0)
printed('exit', XF - 19.075, (DOOR[0] + DOOR[1]) / 2 - YS, 2.2, 0.8, 0.2, 'front', mesh=fm)

# ------------------------------------------------------------------------------------------------------------- the small things
STEEL_C, DARK, RUBBER, FLESH = (170, 172, 176), (52, 50, 54), (196, 70, 78), (222, 164, 128)


def bench(a0, b0, a1, b1, top=0.9, colour=(178, 140, 104), shelf=True):
    """A work table: a thick top on four steel legs, with a board below."""
    box(a0, b0, top - 0.06, a1, b1, top, 'jf_wood', colour)
    for a in (a0 + 0.05, a1 - 0.11):
        for b in (b0 + 0.05, b1 - 0.11):
            box(a, b, 0.0, a + 0.06, b + 0.06, top - 0.06, 'jf_steel', (120, 124, 130))
    if shelf:
        box(a0 + 0.06, b0 + 0.06, 0.22, a1 - 0.06, b1 - 0.06, 0.25, 'jf_wood', (130, 100, 76))
    solid(a0, b0, a1, b1, top)


def carton(a, b, z, da, db, dz, label=None, facing='back', colour=KRAFT, twine=True):
    """A parcel with its middle at (a, b) and its bottom at z. label: a thing of the sheet on the side `facing`."""
    box(a - da / 2, b - db / 2, z, a + da / 2, b + db / 2, z + dz, 'jf_plain', colour)
    if twine:
        box(a - 0.008, b - db / 2 - 0.002, z + 0.002, a + 0.008, b + db / 2 + 0.002, z + dz + 0.002, 'jf_plain', (110, 80, 50))
    if label:
        n = NORMALS[facing]
        side = db if n[0] else da
        w = min(side * 0.82, dz * 1.6)
        reach = (da if n[0] else db) / 2 + 0.006
        printed(label, a - n[0] * reach, b + n[1] * reach, z + dz / 2, w, w * 144 / 256, facing)


def cushion(a, b, z, colour=RUBBER, radius=0.14, turn=0.0, top=True, puff=1.0, print_=None):
    """A rubber cushion lying flat: a soft round bag, thicker in the middle, a seam all around and a wide wavy mouth."""
    dim = tuple(int(c * 0.72) for c in colour)
    seam, high = 0.015, 0.015 + 0.036 * puff
    rod((a, b, z), (a, b, z + seam), radius * 0.8, colour, sides=8, end_radius=radius * 1.08, caps=False)
    if not top:                                                  # under another one only its edge shows
        rod((a, b, z + seam), (a, b, z + 0.032), radius * 1.08, dim, sides=8, end_radius=radius * 0.8, caps=False)
        return
    rod((a, b, z + seam), (a, b, z + seam + 0.006), radius * 1.08, dim, sides=8, end_radius=radius * 0.95, caps=False)
    rod((a, b, z + seam + 0.006), (a, b, z + high), radius * 0.95, colour, sides=8, end_radius=radius * 0.6, caps=False)
    disc(a, b, z + high, radius * 0.6, colour, sides=8)
    c, s = math.cos(turn), math.sin(turn)
    k = radius / 0.14
    pts = [V(a + c * u * k - s * v * k, b + s * u * k + c * v * k, z + seam + 0.003) for u, v in
           ((0.13, -0.045), (0.215, -0.085), (0.19, -0.042), (0.222, 0.0), (0.19, 0.042), (0.215, 0.085), (0.13, 0.045))]
    m.face(pts, (0, 0, 1), 'jf_plain', dim, light=1.0)
    if print_:
        printed(print_, a, b, z + high + 0.002, 0.12 * k, 0.1 * k, 'front', tilt=math.pi / 2, light=1.0)


def hung_cushion(a, b, z, colour, print_=None):
    """A finished one on its peg, flat against the south wall with the mouth down."""
    dim = tuple(int(c * 0.72) for c in colour)
    rod((a, b, z), (a, b + 0.02, z), 0.15, colour, sides=8, end_radius=0.152, caps=False)
    rod((a, b + 0.02, z), (a, b + 0.028, z), 0.152, dim, sides=8, end_radius=0.133, caps=False)
    rod((a, b + 0.028, z), (a, b + 0.055, z), 0.133, colour, sides=8, end_radius=0.085, caps=False)
    m.face([V(a + 0.085 * math.cos(q), b + 0.055, z + 0.085 * math.sin(q)) for q in np.arange(8) * math.pi / 4], (0, 1, 0),
           'jf_plain', colour, light=1.0)
    m.face([V(a + u, b + 0.022, z - v) for u, v in ((-0.045, 0.13), (-0.085, 0.215), (-0.042, 0.19), (0.0, 0.222), (0.042, 0.19), (0.085, 0.215),
                                                     (0.045, 0.13))], (0, 1, 0), 'jf_plain', dim, light=1.0)
    if print_:
        printed(print_, a, b + 0.058, z, 0.12, 0.1, 'right', light=1.0)
    rod((a, 0.0, z + 0.17), (a, b + 0.05, z + 0.17), 0.012, (150, 100, 60), 'jf_wood', sides=5)


def stool(a, b, high=0.55):
    rod((a, b, high - 0.05), (a, b, high), 0.17, (150, 108, 74), 'jf_wood', sides=10)
    for k in range(3):
        q = k * 2 * math.pi / 3
        rod((a + 0.13 * math.cos(q), b + 0.13 * math.sin(q), 0), (a + 0.08 * math.cos(q), b + 0.08 * math.sin(q), high - 0.05), 0.016, DARK, sides=4, caps=False)
    solid(a - 0.16, b - 0.16, a + 0.16, b + 0.16, high)


# ---- the cushion line: cut at the back, glue in the middle, finished ones towards the door
LA0, LA1, LB0, LB1 = 3.4, 11.0, 3.5, 4.5
bench(LA0, LB0, 6.0, LB1)
bench(6.0, LB0, 8.6, LB1)
bench(8.6, LB0, LA1, LB1)
# Cutting: a sheet of rubber with round holes drawn on it, the cut pieces, shears, and the roll on two arms.
box(9.5, 3.58, 0.9, 10.85, 4.42, 0.906, 'jf_plain', RUBBER)
for i in range(3):
    for j in range(2):
        disc(9.75 + 0.4 * i, 3.8 + 0.36 * j, 0.9075, 0.15, (120, 40, 50))
for k in range(9):
    disc(9.1 + 0.006 * (k % 2), 3.85 + 0.008 * (k % 3), 0.904 + 0.008 * k, 0.15, (206, 80, 86) if k % 2 else (180, 58, 68))
for side in (-1, 1):
    rod((9.0, 4.27 + 0.03 * side, 0.912), (9.35, 4.27 - 0.03 * side, 0.912), 0.008, (130, 134, 140), sides=4)
    for k in range(6):
        q0, q1 = k * math.pi / 3, (k + 1) * math.pi / 3
        rod((8.95 + 0.045 * math.cos(q0), 4.27 + 0.045 * side + 0.035 * math.sin(q0), 0.912),
            (8.95 + 0.045 * math.cos(q1), 4.27 + 0.045 * side + 0.035 * math.sin(q1), 0.912), 0.007, DARK, sides=3, caps=False)
rod((11.3, 3.6, 0.75), (11.3, 4.4, 0.75), 0.2, RUBBER, sides=12)
for b in (3.55, 4.45):
    box(11.27, b - 0.02, 0.0, 11.33, b + 0.02, 0.78, 'jf_steel', (110, 112, 118))
solid(11.1, 3.5, 11.5, 4.5, 0.95)
quad([V(11.12, 3.62, 0.9), V(11.3, 3.62, 0.952), V(11.3, 4.38, 0.952), V(11.12, 4.38, 0.9)], (0.3, 0, 1), 'jf_plain', (188, 64, 72))
# Gluing: halves in two rows, the glue pot with its brush, and a press.
for k in range(4):
    disc(7.0 + 0.36 * k, 3.75, 0.903, 0.14, RUBBER)
    disc(7.0 + 0.36 * k, 3.75, 0.905, 0.11, (230, 214, 150))
    cushion(7.0 + 0.36 * k, 4.2, 0.9, turn=1.4 + 0.2 * k, print_=('grin', None, 'sit', None)[k])
m.vessel(V(6.65, 3.85, 0.9), 0.17, 0.09, 0.1, 0.13, (150, 150, 156), (214, 188, 90), texture='jf_steel', filling_texture='jf_plain')
rod((6.65, 3.85, 0.96), (6.5, 3.72, 1.2), 0.014, (150, 100, 60), 'jf_wood', sides=5)
box(6.15, 4.02, 0.9, 6.55, 4.42, 0.94, 'jf_steel', (100, 104, 112))
box(6.2, 4.07, 1.02, 6.5, 4.37, 1.06, 'jf_steel', (100, 104, 112))
cushion(6.35, 4.22, 0.94, radius=0.12, turn=2.6)
rod((6.35, 4.22, 1.06), (6.35, 4.22, 1.3), 0.02, STEEL_C, 'jf_steel')
rod((6.25, 4.22, 1.3), (6.45, 4.22, 1.3), 0.018, DARK)
# Finished: low piles by colour, and the tray of the rejected ones.
for i, (a, b, count, colour, print_) in enumerate(((5.6, 3.78, 3, RUBBER, 'sit'), (5.12, 3.8, 2, RUBBER, 'grin'), (4.65, 3.82, 3, (86, 112, 170), None),
                                                   (5.45, 4.24, 2, (86, 112, 170), None), (4.25, 3.82, 2, (96, 140, 90), None))):
    for k in range(count):
        cushion(a, b, 0.9 + 0.032 * k, colour, turn=1.7 + 0.35 * ((k + i) % 3), top=k == count - 1, print_=print_)
# Some hang on pegs.
box(2.05, 0.0, 1.66, 3.95, 0.025, 1.76, 'jf_wood', (150, 112, 80))
for k, (colour, print_) in enumerate(((RUBBER, 'sit'), ((86, 112, 170), None), (RUBBER, 'grin'))):
    hung_cushion(2.35 + 0.65 * k, 0.03, 1.54, colour, print_)
box(3.55, 3.65, 0.9, 4.0, 4.3, 0.92, 'jf_plain', (90, 90, 96))
cushion(3.78, 4.0, 0.92, (150, 140, 130), turn=0.6)
for a, b in ((8.0, 4.3), (8.35, 3.7)):
    cushion(a, b, 0.9, (212, 96, 100), turn=rng.uniform(0, 6))

# ---- the testing chair, the listening table and the chart
TA, TB = 5.4, 6.15
box(TA - 0.55, TB - 0.55, 0.0, TA + 0.55, TB + 0.55, 0.06, 'jf_wood', (120, 86, 60), solid=True)
CHAIR = (158, 100, 62)
for da in (-0.23, 0.17):
    for db in (-0.25, 0.19):
        box(TA + da, TB + db, 0.06, TA + da + 0.06, TB + db + 0.06, 0.48, 'jf_wood', CHAIR)
box(TA - 0.25, TB - 0.27, 0.48, TA + 0.25, TB + 0.27, 0.53, 'jf_wood', CHAIR)
for db in (-0.26, 0.2):                                   # the posts of the back, and the arms
    box(TA + 0.2, TB + db, 0.53, TA + 0.26, TB + db + 0.06, 1.18, 'jf_wood', CHAIR)
    box(TA - 0.24, TB + db, 0.72, TA + 0.2, TB + db + 0.07, 0.76, 'jf_wood', CHAIR)
    box(TA - 0.22, TB + db + 0.01, 0.53, TA - 0.18, TB + db + 0.05, 0.72, 'jf_wood', CHAIR)
for z in (0.82, 1.04):
    box(TA + 0.215, TB - 0.2, z, TA + 0.245, TB + 0.2, z + 0.11, 'jf_wood', CHAIR)
cushion(TA - 0.04, TB, 0.53, radius=0.17, turn=math.pi / 2, puff=2.6, print_='sit')
solid(TA - 0.25, TB - 0.27, TA + 0.2, TB + 0.27, 0.56)
solid(TA + 0.2, TB - 0.27, TA + 0.26, TB + 0.27, 1.2)
bench(4.0, 5.75, 4.55, 6.55, top=0.76, shelf=False)
box(4.12, 6.12, 0.76, 4.42, 6.38, 0.772, 'jf_plain', PAPER)          # the book of results
rod((4.15, 6.42, 0.78), (4.38, 6.46, 0.78), 0.007, (60, 90, 60))
rod((4.3, 5.95, 0.76), (4.3, 5.95, 0.78), 0.05, STEEL_C, 'jf_steel', sides=10)       # the stopwatch
disc(4.3, 5.95, 0.782, 0.04, (240, 238, 228))
box(4.296, 5.918, 0.783, 4.304, 5.955, 0.785, 'jf_plain', INK)
rod((4.3, 5.89, 0.77), (4.3, 5.875, 0.77), 0.014, STEEL_C, 'jf_steel')
# The chart on its easel, towards the door.
CA, CBb = 4.55, 5.1
for a, b, lean in ((CA, CBb - 0.34, 0.0), (CA, CBb + 0.34, 0.0), (CA + 0.45, CBb, 0.0)):
    rod((a, b, 0.0), (CA + 0.02, CBb + (b - CBb) * 0.6, 1.72), 0.022, (130, 96, 66), 'jf_wood', sides=4, caps=False)
box(CA - 0.02, CBb - 0.36, 0.78, CA + 0.04, CBb + 0.36, 0.82, 'jf_wood', (130, 96, 66))
box(CA - 0.012, CBb - 0.32, 0.82, CA + 0.008, CBb + 0.32, 1.66, 'jf_wood', (170, 140, 110))
printed('chart', CA - 0.018, CBb, 1.24, 0.6, 0.78, 'front')
solid(CA - 0.05, CBb - 0.36, CA + 0.45, CBb + 0.36, 1.7)

# ---- packing under the window
bench(0.12, 1.55, 0.95, 4.9, top=0.86, colour=(162, 128, 94))
carton(0.45, 2.0, 0.86, 0.4, 0.46, 0.22, 'address0')
carton(0.45, 2.55, 0.86, 0.34, 0.4, 0.2, 'address1')
carton(0.5, 3.45, 0.86, 0.42, 0.46, 0.12, None, twine=False)          # the open one, with cushions in straw
box(0.31, 3.24, 0.981, 0.69, 3.66, 0.985, 'jf_plain', (214, 188, 110))
cushion(0.43, 3.36, 0.985, turn=2.0)
cushion(0.56, 3.55, 0.985, turn=4.1)
rod((0.6, 4.25, 0.9), (0.6, 4.35, 0.9), 0.07, KRAFT, sides=12)          # paper tape
box(0.35, 4.55, 0.86, 0.75, 4.82, 0.875, 'jf_plain', PAPER)            # the order book
rod((0.4, 3.95, 0.875), (0.7, 3.98, 0.875), 0.01, (40, 40, 44))
# Parcels that wait for the postman, between the window and the door and in the corner.
carton(0.55, 6.1, 0.0, 0.7, 0.8, 0.5, 'address2')
carton(0.55, 6.08, 0.5, 0.6, 0.64, 0.36, 'address0', colour=(188, 152, 108))
carton(0.52, 6.14, 0.86, 0.4, 0.44, 0.22, 'address3', colour=(170, 132, 90))
solid(0.18, 5.68, 0.92, 6.52, 1.1)
carton(0.6, 0.7, 0.0, 0.85, 0.9, 0.55, 'address3', colour=(172, 134, 92))
carton(0.55, 0.62, 0.55, 0.7, 0.7, 0.42, 'address1')
carton(1.5, 0.55, 0.0, 0.75, 0.8, 0.45, 'address2', colour=(188, 152, 108))
solid(0.12, 0.1, 1.9, 1.2, 0.97)

# ---- false noses on the south wall, by size
NOSE_A0, NOSE_A1 = 4.1, 8.7


def nose(a, b, z, size, colour):
    """A round false nose with its back at b, looking to +b: a bridge, a fat tip and two nostrils under it."""
    w, h, d = 0.043 * size, 0.135 * size, 0.085 * size
    # From the bridge down: (half width, depth, height at the front, height at the back)
    levels = ((0.28, 0.12, 0.5, 0.5), (0.45, 0.55, 0.08, 0.1), (1.0, 1.0, -0.16, -0.22), (0.72, 0.78, -0.3, -0.44))
    rings = []
    for wide, deep, front, back in levels:
        rings.append([V(a + u * wide * w, b + out * deep * d, z + h * (back + (front - back) * out))
                      for u, out in ((-1, 0), (-0.78, 0.68), (0, 1.0), (0.78, 0.68), (1, 0))])
    middle = V(a, b, z - 0.1 * h)
    dim = tuple(int(c * 0.9) for c in colour)

    def outward(points, c, light):
        n = np.cross(points[1] - points[0], points[2] - points[0])
        if n @ (sum(points) / len(points) - middle) < 0:
            n = -n
        m.face(points, n, 'jf_plain', c, light=light)

    for upper, lower in zip(rings, rings[1:]):
        for k in range(4):
            c, light = (colour, 1.0) if k in (1, 2) else (dim, 0.88)
            outward([upper[k], upper[k + 1], lower[k + 1]], c, light)
            outward([upper[k], lower[k + 1], lower[k]], c, light)
    under = rings[-1]
    n = np.cross(under[2] - under[0], under[4] - under[0])
    n = -n if n[2] > 0 else n
    m.face(under, n, 'jf_plain', dim, light=0.85)
    n = n / np.linalg.norm(n)
    for side in (-1, 1):
        c = V(a + side * 0.33 * w, b + 0.36 * d, z - h * 0.39) + n * 0.003
        x, y = np.array((0.2 * w, 0, 0)), V(a, b + 0.2 * d, z + h * 0.03) - V(a, b, z)
        m.face([c - x, c - y, c + x, c + y], n, 'jf_plain', (66, 28, 26), light=0.8)


box(NOSE_A0, 0.0, 0.98, NOSE_A1, 0.025, 2.5, 'jf_plain', (86, 116, 108))
printed('noses', (NOSE_A0 + NOSE_A1) / 2, 0.034, 2.68, 1.9, 0.317, 'right')
SKINS = ((226, 168, 132), (214, 150, 116), (232, 182, 150), (210, 140, 110))
step = (NOSE_A1 - NOSE_A0) / 5
RED_NOSE = (206, 66, 56)
# The smallest at the left of who looks, and in the middle the pride of the house.
for k, a in enumerate(NOSE_A1 - step * (np.arange(5) + 0.5)):
    if k == 2:
        box(a - 0.34, 0.025, 1.18, a + 0.34, 0.038, 2.28, 'jf_plain', (108, 34, 40))
        nose(a, 0.04, 1.76, 5.6, SKINS[0])
    else:
        rank = (0, 1, None, 2, 3)[k]
        size, rows = (0.75, 1.1, 1.6, 2.1)[rank], (3, 3, 2, 2)[rank]
        printed('size%d' % rank, a, 0.032, 2.36, 0.16, 0.1, 'right')
        for row in range(rows):
            for col_ in (-0.2, 0.2):
                z = 2.08 - (0.34 if rows == 3 else 0.46) * row
                red = (rank + row + (col_ > 0)) % 4 == 1
                nose(a + col_, 0.028, z, size, RED_NOSE if red else SKINS[(rank + row) % 4])
    if k:
        box(NOSE_A1 - step * k - 0.012, 0.025, 1.0, NOSE_A1 - step * k + 0.012, 0.04, 2.48, 'jf_wood', (86, 62, 46))
# The bench below, with the moulds and paint.
bench(NOSE_A0, 0.03, NOSE_A1, 0.7, top=0.86)
for k in range(6):
    a = 4.45 + 0.34 * k
    box(a - 0.12, 0.18, 0.86, a + 0.12, 0.46, 0.9, 'jf_plain', (228, 226, 218))
    rod((a, 0.32, 0.9), (a, 0.32, 0.95), 0.05, SKINS[k % 4], sides=5, end_radius=0.012)
for k, colour in enumerate(((190, 70, 60), (224, 168, 132), (240, 236, 226))):
    m.vessel(V(6.8 + 0.22 * k, 0.4, 0.86), 0.11, 0.06, 0.066, 0.08, (160, 160, 166), colour, texture='jf_steel', filling_texture='jf_plain')
m.vessel(V(7.7, 0.35, 0.86), 0.14, 0.05, 0.06, 0.03, (90, 120, 150), (70, 70, 76), texture='jf_plain')
for k in range(4):
    rod((7.7, 0.35, 0.9), (7.7 + 0.07 * math.cos(1.6 * k), 0.35 + 0.05 * math.sin(1.6 * k), 1.12), 0.008, (150, 100, 60), sides=3)
nose(8.25, 0.25, 0.93, 1.8, RED_NOSE)
stool(6.3, 1.15)

# ---- moustaches that dry on lines
def moustache(a, b, z, colour, half=0.12):
    """It hangs over its line: two wings, seen from the front and from behind."""
    # A handlebar, from the middle to the curled tip: how far out, the upper edge and the lower edge.
    shape = ((0.0, 0.012, -0.022), (0.38, 0.03, -0.05), (0.75, -0.002, -0.042), (1.0, -0.004, -0.026), (1.2, 0.045, 0.045))
    for side in (-1, 1):
        for facing in (1, -1):
            for (u0, top0, low0), (u1, top1, low1) in zip(shape, shape[1:]):
                corners = [(u0, low0), (u1, low1), (u1, top1), (u0, top0)]
                if top1 == low1:
                    corners = [corners[0], corners[1], corners[3]]
                m.face([V(a - facing * 0.0004, b + side * half * u, z + v) for u, v in corners], (facing, 0, 0), 'jf_plain', colour, light=0.95)


HAIR = ((60, 38, 24), (30, 26, 26), (110, 62, 28), (128, 124, 120), (150, 92, 36))
POSTS = (0.55, 5.6)
for b in POSTS:
    rod((13.3, b, 0.0), (13.3, b, 2.05), 0.035, (110, 112, 118), 'jf_steel')
    box(12.2, b - 0.025, 1.98, 14.6, b + 0.025, 2.04, 'jf_steel', (110, 112, 118))
    box(12.6, b - 0.05, 0.0, 14.0, b + 0.05, 0.05, 'jf_steel', (90, 92, 98))
    solid(13.22, b - 0.08, 13.38, b + 0.08, 2.0)
for row, (a, z) in enumerate(((12.3, 1.35), (13.3, 1.62), (14.4, 1.88))):
    rod((a, POSTS[0], z + 0.012), (a, POSTS[1], z + 0.012), 0.004, (226, 222, 210), sides=3, caps=False)
    for b in POSTS:
        rod((a, b, z + 0.012), (a, b, 2.0), 0.006, (110, 112, 118), sides=3, caps=False)
    b = 0.85 + 0.07 * row
    k = row
    while b < 5.4:
        moustache(a, b, z, HAIR[k % 5], half=0.1 + 0.018 * (k % 3))
        b += 0.37 + 0.05 * ((k * 3) % 4)
        k += 1
# The dye table under them.
bench(14.9, 1.2, 15.8, 3.6, top=0.85)
for k, colour in enumerate((HAIR[0], HAIR[1], HAIR[2])):
    m.vessel(V(15.35, 1.55 + 0.5 * k, 0.85), 0.16, 0.14, 0.17, 0.11, (150, 152, 158), colour, texture='jf_steel', filling_texture='jf_plain', sides=10)
for k in range(5):
    box(15.1, 2.85 + 0.14 * k, 0.85, 15.5, 2.93 + 0.14 * k, 0.87, 'jf_plain', HAIR[(k + 1) % 5])

# ---- the barrel of flies
FA, FB = 5.3, 11.35
top_, bottom = 0.86, 0.02
for z0_, z1_, r0, r1 in ((0.0, 0.43, 0.34, 0.4), (0.43, 0.86, 0.4, 0.35)):
    m.rod(V(FA, FB, z0_), V(FA, FB, z1_), r0, 'jf_wood', (150, 108, 72), sides=12, caps=False, end_radius=r1, inside=True)
for z, r in ((0.12, 0.362), (0.43, 0.405), (0.74, 0.372)):
    m.rod(V(FA, FB, z), V(FA, FB, z + 0.05), r, 'jf_steel', (90, 90, 96), sides=12, caps=False)
disc(FA, FB, 0.66, 0.375, (92, 74, 60), sides=12)


def fly(a, b, z, q):
    c, s = math.cos(q), math.sin(q)
    P = lambda u, v, h: V(a + 1.4 * (c * u - s * v), b + 1.4 * (s * u + c * v), z + h)
    m.face([P(0.03, 0, 0.008), P(0.004, 0.016, 0.016), P(-0.032, 0, 0.008), P(0.004, -0.016, 0.016)], (0, 0, 1), 'jf_plain', (14, 14, 18), light=1.0)
    for side in (-1, 1):
        m.face([P(0.004, 0.006 * side, 0.018), P(-0.018, 0.027 * side, 0.019), P(-0.03, 0.012 * side, 0.019)], (0, 0, 1), 'jf_plain', (122, 132, 140),
               light=1.0)


def big_fly(a, b, z, q, size=1.0):
    """One of the large ones: a fat black body, a head with two red eyes, two pale wings and six legs."""
    c, s = math.cos(q), math.sin(q)
    P = lambda u, v, h: (a + size * (c * u - s * v), b + size * (s * u + c * v), z + size * h)
    body = (16, 16, 20)
    rod(P(-0.075, 0, 0.026), P(-0.022, 0, 0.032), 0.006 * size, body, sides=6, end_radius=0.033 * size, caps=False)
    rod(P(-0.022, 0, 0.032), P(0.024, 0, 0.03), 0.033 * size, (34, 40, 48), sides=6, end_radius=0.014 * size, caps=False)
    rod(P(0.024, 0, 0.03), P(0.05, 0, 0.028), 0.022 * size, body, sides=5, end_radius=0.008 * size)
    for side in (-1, 1):
        m.face([V(*P(u, v * side, 0.05)) for u, v in ((0.047, 0.006), (0.056, 0.019), (0.038, 0.023), (0.031, 0.009))], (0, 0, 1), 'jf_plain',
               (190, 36, 30), light=1.0)
        m.face([V(*P(u, v * side, h)) for u, v, h in ((0.006, 0.012, 0.064), (-0.03, 0.062, 0.07), (-0.078, 0.08, 0.07), (-0.108, 0.062, 0.068),
                                                      (-0.09, 0.028, 0.066))], (0, 0, 1), 'jf_plain', (206, 220, 232), light=1.0)
        for u, reach in ((0.02, 0.055), (-0.012, -0.01), (-0.038, -0.08)):
            m.face([V(*P(u - 0.005, side * 0.02, 0.022)), V(*P(u + 0.005, side * 0.02, 0.022)), V(*P(reach, side * 0.075, 0.004))], (0, 0, 1),
                   'jf_plain', body, light=1.0)


for k in range(20):
    r, q = 0.32 * math.sqrt((k + 0.5) / 20), k * 2.4
    fly(FA + r * math.cos(q), FB + r * math.sin(q), 0.662 + 0.002 * (k % 3), rng.uniform(0, 6.3))
for a, b, z, q in ((-0.13, -0.11, 0.668, 0.6), (0.17, -0.04, 0.672, 2.5), (-0.05, 0.16, 0.67, 4.4), (0.04, -0.02, 0.695, 3.4)):
    big_fly(FA + a, FB + b, z, q, 1.3)
big_fly(FA - 0.38, FB - 0.05, 0.875, 1.4)                            # one has walked to the rim, one to the floor
big_fly(5.85, 10.9, 0.0, 2.0, 1.5)
rod((5.62, 11.35, 0.66), (5.85, 11.35, 1.12), 0.018, (150, 108, 72), 'jf_wood', sides=5)          # the scoop
solid(FA - 0.4, FB - 0.4, FA + 0.4, FB + 0.4, 0.88)

# ---- itching powder under glass, watched by a skull with glasses
IA, IB = 6.65, 11.66
box(IA - 0.55, IB - 0.3, 0.0, IA + 0.55, IB + 0.34, 0.9, 'jf_wood', (100, 72, 52), solid=True)
box(IA - 0.55, IB + 0.3, 0.9, IA + 0.55, IB + 0.34, 1.9, 'jf_wood', (100, 72, 52))
box(IA - 0.55, IB - 0.3, 1.9, IA + 0.55, IB + 0.34, 1.95, 'jf_wood', (100, 72, 52))
for a in (IA - 0.55, IA + 0.51):
    box(a, IB - 0.3, 0.9, a + 0.04, IB - 0.26, 1.9, 'jf_wood', (100, 72, 52))
box(IA - 0.51, IB - 0.26, 1.36, IA + 0.51, IB + 0.3, 1.38, 'jf_wood', (150, 118, 90))
solid(IA - 0.55, IB - 0.3, IA + 0.55, IB + 0.34, 1.95, 0.9)
g.face([V(IA - 0.51, IB - 0.285, 0.9), V(IA + 0.51, IB - 0.285, 0.9), V(IA + 0.51, IB - 0.285, 1.9), V(IA - 0.51, IB - 0.285, 1.9)], (0, -1, 0), CLEAR)
for a, side in ((IA - 0.53, 1), (IA + 0.53, -1)):
    for n_ in (side, -side):
        g.face([V(a, IB - 0.26, 0.9), V(a, IB + 0.3, 0.9), V(a, IB + 0.3, 1.9), V(a, IB - 0.26, 1.9)], (n_, 0, 0), CLEAR)
printed('powder', IA, IB - 0.306, 0.74, 0.8, 0.16, 'left')
for k, a in enumerate((IA - 0.34, IA - 0.11, IA + 0.12, IA + 0.35)):
    rod((a, IB, 0.9), (a, IB, 1.1), 0.075, (228, 220, 190), sides=7)
    rod((a, IB, 1.1), (a, IB, 1.13), 0.055, (150, 50, 40), sides=7)


def skull(a, b, z):
    """It faces the room, to -b."""
    bone = (232, 222, 192)
    rings = ((0.0, 0.052), (0.04, 0.066), (0.075, 0.105), (0.135, 0.12), (0.19, 0.098), (0.222, 0.05))
    for (z0_, r0), (z1_, r1) in zip(rings, rings[1:]):
        rod((a, b, z + z0_), (a, b, z + z1_), r0, bone, sides=8, end_radius=r1, caps=False)
    disc(a, b, z + 0.222, 0.05, bone, sides=8)

    def front(u, v, w, h, colour, r=0.118):
        m.face([V(a + u + w * math.cos(q), b - r - 0.004, z + v + h * math.sin(q)) for q in np.arange(8) * math.pi / 4], (0, -1, 0), 'jf_plain',
               colour, light=1.0)

    for side in (-1, 1):
        front(side * 0.046, 0.13, 0.03, 0.028, (30, 24, 22))
    front(0, 0.088, 0.012, 0.018, (50, 38, 32), 0.112)
    for k in range(-2, 3):
        front(0.016 * k, 0.04, 0.0065, 0.016, (250, 246, 226), 0.07)
    wire = (30, 26, 24)
    for side in (-1, 1):
        cu = side * 0.047
        for k in range(8):
            q0, q1 = k * math.pi / 4, (k + 1) * math.pi / 4
            rod((a + cu + 0.04 * math.cos(q0), b - 0.133, z + 0.13 + 0.038 * math.sin(q0)),
                (a + cu + 0.04 * math.cos(q1), b - 0.133, z + 0.13 + 0.038 * math.sin(q1)), 0.005, wire, sides=3, caps=False)
        rod((a + side * 0.087, b - 0.133, z + 0.135), (a + side * 0.118, b - 0.02, z + 0.14), 0.005, wire, sides=3, caps=False)
    rod((a - 0.008, b - 0.133, z + 0.14), (a + 0.008, b - 0.133, z + 0.14), 0.005, wire, sides=3, caps=False)


skull(IA, IB - 0.03, 1.38)
for k, a in enumerate((IA - 0.36, IA + 0.36)):
    rod((a, IB, 1.38), (a, IB, 1.56), 0.08, (228, 220, 190), sides=7)
    rod((a, IB, 1.56), (a, IB, 1.59), 0.06, (150, 50, 40), sides=7)

# ---- the machine that puts springs into tins
MA, MB = 8.9, 11.2
GREEN = (92, 128, 112)


def tin(a, b, z, spring=False, label=True):
    """An open tin of six sides. The three towards the room carry the label on their own faces."""
    at_, up = V(a, b, z), np.array((0.0, 0, 0.17))
    ring = [np.array((0.065 * math.cos(k * math.pi / 3), 0.065 * math.sin(k * math.pi / 3), 0)) for k in range(7)]
    x0, y0, x1, y1 = CELLS['tin']
    for k, (p0, p1) in enumerate(zip(ring, ring[1:])):
        side, out = [at_ + p0, at_ + p1, at_ + p1 + up, at_ + p0 + up], (p0 + p1) / 2
        if label and k >= 3:
            u0, u1 = ((x0 + 0.5 + (x1 - x0 - 1) * (k - 3 + d) / 3) / 1024 for d in (0, 1))
            m.face(side, out, 'jf_sheet', uv=[(u0, (y1 - 0.5) / 1024), (u1, (y1 - 0.5) / 1024), (u1, (y0 + 0.5) / 1024), (u0, (y0 + 0.5) / 1024)])
        else:
            m.face(side, out, 'jf_steel', (150, 156, 170), 0.5)
        m.face(side, -out, 'jf_steel', (150, 156, 170), 0.5)
    m.face([at_ + p0 + (0, 0, 0.025) for p0 in ring[:-1]], (0, 0, 1), 'jf_plain', (96, 98, 104), 0.5)


def spring(a, b, z0, z1, radius, turns=3, steps=5, colour=(240, 244, 250), thick=0.012):
    pts = [(a + radius * math.cos(k * 2 * math.pi / steps), b + radius * math.sin(k * 2 * math.pi / steps), z0 + (z1 - z0) * k / (turns * steps))
           for k in range(turns * steps + 1)]
    for q0, q1 in zip(pts, pts[1:]):
        rod(q0, q1, thick, colour, 'jf_steel', sides=3, caps=False)


# The conveyor in front.
box(MA - 1.45, 10.45, 0.72, MA + 1.45, 10.85, 0.78, 'jf_plain', DARK)
for b in (10.43, 10.85):
    box(MA - 1.5, b, 0.7, MA + 1.5, b + 0.025, 0.81, 'jf_steel', (150, 152, 158))
for a in (MA - 1.4, MA - 0.5, MA + 0.45, MA + 1.34):
    for b in (10.45, 10.81):
        box(a, b, 0.0, a + 0.06, b + 0.04, 0.72, 'jf_steel', (110, 112, 118))
solid(MA - 1.5, 10.43, MA + 1.5, 10.88, 0.8)
for k, a in enumerate((MA - 1.2, MA - 0.82, MA - 0.44, MA, MA + 0.44, MA + 0.85, MA + 1.22)):
    tin(a, 10.65, 0.78, label=k >= 3)
    if 1 <= k <= 2:
        spring(a, 10.65, 0.83, 1.2, 0.045)
# The tall body behind it, the arm over the belt with the plunger, and the hopper on top.
box(MA - 0.6, 11.05, 0.0, MA + 0.6, 11.85, 2.0, 'jf_plain', GREEN, solid=True)
box(MA - 0.66, 11.0, 0.0, MA + 0.66, 11.9, 0.12, 'jf_steel', (90, 92, 98))
box(MA - 0.62, 11.02, 2.0, MA + 0.62, 11.88, 2.08, 'jf_steel', (120, 124, 130))
box(MA - 0.14, 10.52, 1.72, MA + 0.14, 11.08, 1.98, 'jf_plain', (76, 108, 94))
rod((MA, 10.65, 1.72), (MA, 10.65, 1.34), 0.045, STEEL_C, 'jf_steel', sides=8)
rod((MA, 10.65, 1.34), (MA, 10.65, 1.29), 0.06, (170, 60, 50), sides=10)
spring(MA, 10.65, 0.98, 1.28, 0.045)
m.rod(V(MA, 11.42, 2.08), V(MA, 11.42, 2.62), 0.14, 'jf_steel', (170, 172, 180), sides=12, caps=False, end_radius=0.42, inside=True)
for k in range(3):
    spring(MA + 0.18 * math.cos(1.3 * k), 11.42 + 0.18 * math.sin(1.3 * k), 2.36 + 0.02 * k, 2.56 + 0.02 * k, 0.05, turns=2)
rod((MA - 0.14, 11.3, 2.25), (MA - 0.14, 10.65, 1.99), 0.035, (170, 172, 180), 'jf_steel', sides=6)
printed('gauge', MA - 0.32, 11.044, 1.62, 0.22, 0.22, 'left')
printed('gauge', MA + 0.02, 11.044, 1.45, 0.16, 0.16, 'left')
for k, colour in enumerate(((190, 50, 40), (60, 130, 70), (210, 170, 50))):
    rod((MA - 0.4 + 0.14 * k, 11.05, 1.22), (MA - 0.4 + 0.14 * k, 11.02, 1.22), 0.035, colour, sides=8)
box(MA - 0.45, 11.035, 0.4, MA + 0.15, 11.05, 0.95, 'jf_steel', (110, 130, 118))
rod((MA - 0.68, 11.35, 1.0), (MA - 0.62, 11.35, 1.0), 0.05, DARK, 'jf_steel')
rod((MA - 0.68, 11.35, 1.0), (MA - 0.8, 11.35, 1.55), 0.022, STEEL_C, 'jf_steel')
rod((MA - 0.8, 11.3, 1.55), (MA - 0.8, 11.4, 1.55), 0.045, (170, 60, 50), sides=8)
# Full tins at the end, stacked three, two, one.
bench(10.55, 10.95, 11.15, 11.75, top=0.8, shelf=False)
for k, (b, z) in enumerate(((11.1, 0.8), (11.26, 0.8), (11.42, 0.8), (11.18, 0.97), (11.34, 0.97), (11.26, 1.14))):
    tin(10.85, b, z)

# ---- the cigars that only say BANG
CGA = 12.6
bench(CGA - 0.75, 11.05, CGA + 0.75, 11.8, top=0.82, colour=(150, 112, 82))


def cigar_box(a, b, z, fired):
    """An open box with its lid up. When it has gone off, one cigar stands up with its flag."""
    box(a - 0.19, b - 0.12, z, a + 0.19, b + 0.12, z + 0.012, 'jf_wood', (150, 90, 58))
    for low, high in (((a - 0.19, b - 0.12), (a + 0.19, b - 0.105)), ((a - 0.19, b + 0.105), (a + 0.19, b + 0.12)),
                      ((a - 0.19, b - 0.105), (a - 0.175, b + 0.105)), ((a + 0.175, b - 0.105), (a + 0.19, b + 0.105))):
        box(*low, z + 0.012, *high, z + 0.07, 'jf_wood', (150, 90, 58))
    box(a - 0.19, b + 0.12, z + 0.02, a + 0.19, b + 0.135, z + 0.25, 'jf_wood', (150, 90, 58))
    printed('cigars', a, b + 0.112, z + 0.15, 0.32, 0.1, 'left')
    for k in range(6):
        ca = a - 0.14 + 0.056 * k
        if fired and k == 2:
            continue
        rod((ca, b - 0.09, z + 0.035), (ca, b + 0.085, z + 0.035), 0.023, (86, 50, 28), sides=6)
        box(ca - 0.022, b - 0.022, z + 0.035, ca + 0.022, b - 0.004, z + 0.06, 'jf_plain', (214, 178, 80))
    if fired:
        ca = a - 0.14 + 0.112
        rod((ca, b - 0.02, z + 0.03), (ca, b - 0.02, z + 0.2), 0.023, (86, 50, 28), sides=6)
        rod((ca, b - 0.02, z + 0.2), (ca, b - 0.02, z + 0.34), 0.004, (226, 222, 210), sides=3, caps=False)
        for facing, shift in (('left', -0.003), ('right', 0.003)):
            printed('bang', ca + 0.065, b - 0.02 + shift, z + 0.3, 0.12, 0.075, facing)
        for k in range(7):                                  # shreds of the end
            q = k * 0.9
            rod((ca, b - 0.02, z + 0.2), (ca + 0.05 * math.cos(q), b - 0.02 + 0.03 * math.sin(q), z + 0.23), 0.005, (146, 100, 64), sides=3, caps=False)


cigar_box(CGA - 0.48, 11.35, 0.82, False)
cigar_box(CGA, 11.3, 0.82, True)
cigar_box(CGA + 0.48, 11.38, 0.82, False)
for k in range(4):                                         # closed boxes under the bench
    box(CGA - 0.55 + 0.3 * k, 11.15, 0.25, CGA - 0.29 + 0.3 * k, 11.6, 0.34 + 0.09 * (k % 2), 'jf_wood', (138, 84, 56))
for z in (1.45, 1.95):                                      # a shelf of boxes over the bench
    box(CGA - 0.75, 11.72, z, CGA + 0.75, 12.0, z + 0.035, 'jf_wood', (130, 100, 76))
    k, a = 0, CGA - 0.72
    while a < CGA + 0.5:
        w = 0.3 if k % 3 else 0.24
        for level in range(2 if (k + int(z * 2)) % 2 else 3):
            box(a, 11.76, z + 0.035 + 0.085 * level, a + w, 11.98, z + 0.115 + 0.085 * level, 'jf_wood', (146, 88, 56) if level % 2 else (126, 74, 46))
        printed('cigars', a + w / 2, 11.754, z + 0.075, w * 0.85, 0.07, 'left')
        a += w + 0.03
        k += 1


# ---- the back: the store of finished stock, and material
def rack(b0, b1):
    """Steel shelves on the back wall, with cartons."""
    for b in np.linspace(b0, b1, 3):
        for a in (15.35, 15.95):
            box(a, b - 0.025, 0.0, a + 0.04, b + 0.025, 2.5, 'jf_steel', (96, 112, 128))
    for level, z in enumerate((0.15, 0.85, 1.55, 2.25)):
        box(15.35, b0, z, 15.99, b1, z + 0.035, 'jf_steel', (120, 134, 148))
        if level == 3:
            continue
        b, k = b0 + 0.06, level
        while b < b1 - 0.4:
            w, h = (0.55, 0.42, 0.34)[k % 3], (0.45, 0.3, 0.52, 0.36)[(k * 5) % 4]
            if b + w > b1 - 0.04:
                break
            carton(15.66, b + w / 2, z + 0.035, 0.5, w, h, None, twine=False, colour=((178, 140, 96), (188, 152, 108), (164, 126, 86))[k % 3])
            quad([V(15.405, b + w * 0.25, z + 0.035 + h * 0.3), V(15.405, b + w * 0.75, z + 0.035 + h * 0.3), V(15.405, b + w * 0.75, z + 0.035 + h * 0.65),
                  V(15.405, b + w * 0.25, z + 0.035 + h * 0.65)], (1, 0, 0), 'jf_plain', PAPER, light=0.95)
            b += w + 0.07
            k += 1
    solid(15.35, b0 - 0.03, 16.0, b1 + 0.03, 2.55)


rack(4.6, 7.8)
rack(8.0, 11.2)
# A trolley of cushions that dry, between the chair and the machine.
for a in (7.9, 9.1):
    for b in (6.15, 6.85):
        box(a - 0.025, b - 0.025, 0.08, a + 0.025, b + 0.025, 1.45, 'jf_steel', (96, 112, 128))
        rod((a - 0.03, b, 0.06), (a + 0.03, b, 0.06), 0.06, DARK, sides=8)
for level, z in enumerate((0.35, 0.85, 1.35)):
    box(7.88, 6.13, z, 9.12, 6.87, z + 0.03, 'jf_wood', (150, 118, 90))
    for k in range(2):
        cushion(8.22 + 0.52 * k, 6.47 + 0.06 * ((k + level) % 2), z + 0.03, (RUBBER, (86, 112, 170), (96, 140, 90))[(level + k) % 3],
                turn=1.3 + 0.9 * k + level)
solid(7.86, 6.1, 9.14, 6.9, 1.45)
# Parcels on a pallet that wait for the van.
box(11.7, 8.9, 0.0, 12.9, 9.9, 0.12, 'jf_wood', (170, 134, 96))
carton(12.0, 9.15, 0.12, 0.55, 0.45, 0.4, 'address2', 'front')
carton(12.6, 9.2, 0.12, 0.5, 0.55, 0.34, 'address1', 'front', colour=(188, 152, 108))
carton(12.1, 9.65, 0.12, 0.6, 0.42, 0.34, None)
carton(12.05, 9.2, 0.52, 0.4, 0.4, 0.26, 'address3', 'front', colour=(170, 132, 90))
solid(11.7, 8.9, 12.9, 9.9, 0.8)
# Rolls of rubber that wait to be cut, and sacks of glue powder.
for k, (b, z, colour) in enumerate(((7.3, 0.22, RUBBER), (7.78, 0.22, (86, 112, 170)), (7.54, 0.62, (96, 140, 90)))):
    rod((12.4, b, z), (13.9, b, z), 0.22, colour, sides=12)
    rod((12.38, b, z), (13.92, b, z), 0.05, KRAFT, sides=8)
for a in (12.55, 13.75):
    box(a - 0.04, 7.02, 0.0, a + 0.04, 8.06, 0.06, 'jf_wood', (120, 92, 66))
for a in (12.5, 13.8):
    for b, z in ((7.02, 0.55), (8.06, 0.55)):
        box(a - 0.03, b - 0.03, 0.0, a + 0.03, b + 0.03, z, 'jf_steel', (96, 112, 128))
solid(12.35, 7.0, 13.95, 8.1, 0.85)
# Crates of empty tins.
for i, (a, b, z) in enumerate(((11.4, 7.6, 0.0), (11.4, 8.2, 0.0), (11.42, 7.62, 0.33))):
    box(a - 0.27, b - 0.27, z, a + 0.27, b + 0.27, z + 0.03, 'jf_wood', (176, 138, 98))
    for low, high in (((-0.27, -0.27), (0.27, -0.24)), ((-0.27, 0.24), (0.27, 0.27)), ((-0.27, -0.24), (-0.24, 0.24)), ((0.24, -0.24), (0.27, 0.24))):
        box(a + low[0], b + low[1], z + 0.03, a + high[0], b + high[1], z + 0.24, 'jf_wood', (176, 138, 98))
    if i:
        for da in (-0.11, 0.11):
            for db in (-0.11, 0.11):
                tin(a + da, b + db, z + 0.03, label=False)
    solid(a - 0.27, b - 0.27, a + 0.27, b + 0.27, z + 0.3)
printed('board', 10.3, 0.018, 1.75, 1.7, 0.85, 'right')
for da, dz, w_, h_ in ((0, 0.45, 1.8, 0.05), (0, -0.45, 1.8, 0.05), (-0.875, 0, 0.05, 0.85), (0.875, 0, 0.05, 0.85)):
    box(10.3 + da - w_ / 2, 0.0, 1.75 + dz - h_ / 2, 10.3 + da + w_ / 2, 0.035, 1.75 + dz + h_ / 2, 'jf_wood', (150, 112, 80))
rod((15.99, 6.4, 3.2), (15.95, 6.4, 3.2), 0.25, DARK, sides=14)
# The dial is as round as its case.
turns = np.arange(12) * math.pi / 6
x0, y0 = CELLS['clock'][:2]
m.face([V(15.94, 6.4 + 0.22 * math.cos(q), 3.2 + 0.22 * math.sin(q)) for q in turns], (1, 0, 0), 'jf_sheet',
       uv=[((x0 + 48 + 46 * math.cos(q)) / 1024, (y0 + 48 - 46 * math.sin(q)) / 1024) for q in turns])

# ------------------------------------------------------------------------------------------------------------- the office
OB, OA = 8.9, 4.2                                   # its south partition and its back partition
ODOOR = (2.9, 3.9)
OH = 2.55
PANEL = (116, 90, 66)


def partition(a0, b0, a1, b1, glazed):
    """A low wall of boards with panes over it."""
    box(a0, b0, 0.0, a1, b1, 1.1, 'jf_wood', PANEL, solid=True)
    along_a = a1 - a0 > b1 - b0
    length = (a1 - a0) if along_a else (b1 - b0)
    count = max(1, round(length / 0.95))
    for k in range(count + 1):
        u = min(k * length / count, length - 0.05)
        if along_a:
            box(a0 + u, b0, 1.1, a0 + u + 0.05, b1, OH, 'jf_wood', PANEL)
        else:
            box(a0, b0 + u, 1.1, a1, b0 + u + 0.05, OH, 'jf_wood', PANEL)
    box(a0, b0, OH, a1, b1, OH + 0.08, 'jf_wood', PANEL)
    mid_b, mid_a = (b0 + b1) / 2, (a0 + a1) / 2
    for side in (-1, 1):
        if along_a:
            g.face([V(a0, mid_b, 1.1), V(a1, mid_b, 1.1), V(a1, mid_b, OH), V(a0, mid_b, OH)], (0, side, 0), CLEAR)
        else:
            g.face([V(mid_a, b0, 1.1), V(mid_a, b1, 1.1), V(mid_a, b1, OH), V(mid_a, b0, OH)], (side, 0, 0), CLEAR)
    solid(a0, b0, a1, b1, OH, 1.1)


partition(0.0, OB, ODOOR[0], OB + 0.1, True)
partition(ODOOR[1], OB, OA + 0.1, OB + 0.1, True)
partition(OA, OB + 0.1, OA + 0.1, 12.0, True)
box(ODOOR[0], OB, OH, ODOOR[1], OB + 0.1, OH + 0.08, 'jf_wood', PANEL)
quad([V(0.02, OB + 0.1, 0.006), V(OA, OB + 0.1, 0.006), V(OA, 11.98, 0.006), V(0.02, 11.98, 0.006)], (0, 0, 1), 'jf_wood', (150, 100, 76))

# A carpet with a border.
for inset, z, colour in ((0.45, 0.009, (176, 138, 84)), (0.55, 0.011, (122, 40, 40))):
    a0, b0, a1, b1 = inset, OB + 0.1 + inset - 0.2, OA - inset - 0.3, 12.0 - inset + 0.2
    quad([V(a0, b0, z), V(a1, b0, z), V(a1, b1, z), V(a0, b1, z)], (0, 0, 1), 'jf_floor', colour, tile=0.5)
# The books of orders in a low case on the back partition, and the telephone on it.
CASE = (96, 60, 40)
for b in (9.25, 10.75):
    box(3.88, b, 0.0, 4.18, b + 0.04, 1.02, 'jf_wood', CASE)
for z in (0.06, 0.52, 1.02):
    box(3.88, 9.25, z, 4.18, 10.79, z + 0.04, 'jf_wood', CASE)
for z in (0.1, 0.56):
    b = 9.31
    for k in range(11):
        wide, tall = 0.085 + 0.02 * ((k * 3) % 3), 0.34 + 0.02 * ((k * 5 + int(z)) % 4)
        if b + wide > 10.73:
            break
        colour = ((120, 40, 36), (40, 66, 52), (44, 50, 84), (110, 80, 50))[(k + int(z * 7)) % 4]
        quad([V(3.92, b, z), V(3.92, b + wide, z), V(3.92, b + wide, z + tall), V(3.92, b, z + tall)], (1, 0, 0), 'jf_plain', colour)
        quad([V(3.917, b + 0.01, z + 0.24), V(3.917, b + wide - 0.01, z + 0.24), V(3.917, b + wide - 0.01, z + 0.29), V(3.917, b + 0.01, z + 0.29)],
             (1, 0, 0), 'jf_plain', (216, 190, 120))
        b += wide + 0.012
solid(3.88, 9.25, 4.18, 10.79, 1.06)
PHONE = (34, 32, 34)
box(3.9, 9.85, 1.06, 4.14, 10.11, 1.1, 'jf_plain', PHONE)
box(3.94, 9.89, 1.1, 4.1, 10.07, 1.135, 'jf_plain', PHONE)
disc(3.985, 9.98, 1.137, 0.05, (232, 228, 214), sides=8)
disc(3.985, 9.98, 1.139, 0.018, PHONE, sides=6)
for b in (9.87, 10.09):
    rod((4.08, b, 1.13), (4.08, b, 1.175), 0.018, PHONE, sides=6)
    rod((4.08, b, 1.175), (4.08, b, 1.19), 0.032, PHONE, sides=8)
rod((4.08, 9.87, 1.195), (4.08, 10.09, 1.195), 0.016, PHONE, sides=6)
# A hat stand with a hat and an umbrella.
HA, HB = 0.34, 9.3
rod((HA, HB, 0.0), (HA, HB, 0.04), 0.17, CASE, 'jf_wood', sides=8)
rod((HA, HB, 0.04), (HA, HB, 1.75), 0.022, CASE, 'jf_wood', sides=6)
for k in range(4):
    q = 0.8 + k * math.pi / 2
    rod((HA, HB, 1.58), (HA + 0.14 * math.cos(q), HB + 0.14 * math.sin(q), 1.68), 0.012, CASE, 'jf_wood', sides=4)
rod((HA, HB, 1.75), (HA, HB, 1.765), 0.15, (70, 66, 62), sides=10)
rod((HA, HB, 1.765), (HA, HB, 1.87), 0.085, (70, 66, 62), sides=10, end_radius=0.07)
rod((HA + 0.13, HB + 0.1, 1.66), (HA + 0.11, HB + 0.09, 0.95), 0.012, (30, 32, 40), sides=6, end_radius=0.035)
rod((HA + 0.11, HB + 0.09, 0.95), (HA + 0.1, HB + 0.08, 0.5), 0.035, (30, 32, 40), sides=6, end_radius=0.006)
solid(HA - 0.17, HB - 0.17, HA + 0.17, HB + 0.17, 1.8)
# A blind, half down, on the panes towards the hall.
for k in range(9):
    z = 2.46 - 0.085 * k
    quad([V(0.06, OB + 0.12, z), V(2.84, OB + 0.12, z), V(2.84, OB + 0.17, z - 0.055), V(0.06, OB + 0.17, z - 0.055)], (0, 1, 0.8), 'jf_plain',
         (214, 204, 176))
    quad([V(0.06, OB + 0.12, z), V(2.84, OB + 0.12, z), V(2.84, OB + 0.17, z - 0.055), V(0.06, OB + 0.17, z - 0.055)], (0, -1, -0.8), 'jf_plain',
         (196, 186, 160))
box(0.04, OB + 0.1, 2.47, 2.86, OB + 0.19, 2.54, 'jf_wood', CASE)
rod((2.7, OB + 0.18, 2.47), (2.7, OB + 0.18, 1.35), 0.006, (150, 140, 120), sides=3)

# The founder's desk: bare, with one pencil and its card.
DKA, DKB, DT = 1.7, 10.65, 0.76
WOOD = (120, 76, 48)
box(DKA - 0.8, DKB - 0.38, DT - 0.05, DKA + 0.8, DKB + 0.38, DT, 'jf_wood', WOOD)
for a in (DKA - 0.74, DKA + 0.42):
    box(a, DKB - 0.32, 0.0, a + 0.32, DKB + 0.32, DT - 0.05, 'jf_wood', (100, 62, 40))
    for z in (0.2, 0.45):
        rod((a + 0.1, DKB + 0.33, z), (a + 0.22, DKB + 0.33, z), 0.012, (214, 180, 90), sides=4)
box(DKA - 0.42, DKB - 0.3, 0.2, DKA + 0.42, DKB - 0.27, DT - 0.05, 'jf_wood', (100, 62, 40))
solid(DKA - 0.8, DKB - 0.38, DKA + 0.8, DKB + 0.38, DT)
rod((DKA - 0.1, DKB - 0.02, DT + 0.006), (DKA + 0.075, DKB - 0.02, DT + 0.006), 0.006, (206, 164, 110), sides=6)       # the pencil
rod((DKA + 0.075, DKB - 0.02, DT + 0.006), (DKA + 0.1, DKB - 0.02, DT + 0.006), 0.006, (230, 196, 150), sides=6, end_radius=0.001, caps=False)
rod((DKA + 0.092, DKB - 0.02, DT + 0.006), (DKA + 0.101, DKB - 0.02, DT + 0.006), 0.0025, (40, 40, 44), sides=4)
printed('card', DKA - 0.02, DKB - 0.19, DT + 0.052, 0.17, 0.1, 'left', tilt=0.3)
printed('card', DKA - 0.02, DKB - 0.15, DT + 0.052, 0.17, 0.1, 'right', tilt=0.3)

# The complaint, framed in gold, and the awards.
GOLD = (222, 178, 66)


def framed(name, a, b, z, w, h, facing, colour=GOLD, edge=0.05):
    n = NORMALS[facing]
    da, db = -n[0] * 0.02, n[1] * 0.02
    printed(name, a + da * 1.1, b + db * 1.1, z, w, h, facing)
    for du, dz, sw, sh in ((0, h / 2 + edge / 2, w + 2 * edge, edge), (0, -h / 2 - edge / 2, w + 2 * edge, edge),
                           (-w / 2 - edge / 2, 0, edge, h), (w / 2 + edge / 2, 0, edge, h)):
        if n[0]:
            box(a - 0.02, b + du - sw / 2, z + dz - sh / 2, a + 0.02, b + du + sw / 2, z + dz + sh / 2, 'jf_plain', colour)
        else:
            box(a + du - sw / 2, b - 0.02, z + dz - sh / 2, a + du + sw / 2, b + 0.02, z + dz + sh / 2, 'jf_plain', colour)


framed('letter', 1.7, 11.98, 1.72, 0.62, 0.67, 'left', edge=0.08)
framed('award0', 0.6, 11.98, 1.9, 0.52, 0.22, 'left', (90, 60, 40), 0.035)
framed('award1', 0.6, 11.98, 1.5, 0.52, 0.22, 'left', (90, 60, 40), 0.035)
framed('award2', 2.8, 11.98, 1.75, 0.52, 0.22, 'left', (90, 60, 40), 0.035)
# Cups on a shelf on the front wall.
box(0.0, 9.5, 1.3, 0.28, 11.3, 1.34, 'jf_wood', WOOD)
for k, (b, size) in enumerate(((9.75, 1.0), (10.15, 1.35), (10.65, 0.8), (11.05, 1.1))):
    c = (GOLD, (214, 216, 222), GOLD, (196, 124, 70))[k]
    rod((0.14, b, 1.34), (0.14, b, 1.34 + 0.04 * size), 0.06 * size, (60, 40, 30), sides=8)
    rod((0.14, b, 1.34 + 0.04 * size), (0.14, b, 1.34 + 0.13 * size), 0.014, c, sides=6, caps=False)
    m.vessel(V(0.14, b, 1.34 + 0.13 * size), 0.13 * size, 0.022 * size, 0.075 * size, 0.008, tuple(c), tuple(int(v * 0.6) for v in c),
             texture='jf_plain', sides=8)

# ------------------------------------------------------------------------------------------------------------- the lamps
for a in (3.0, 8.4, 13.4):
    for b in (2.6, 6.6, 10.6):
        rod((a, b, H - 0.6), (a, b, H - 0.24), 0.01, DARK, sides=3, caps=False)
        m.rod(V(a, b, H - 0.78), V(a, b, H - 0.58), 0.27, 'jf_steel', (70, 104, 90), sides=10, caps=False, end_radius=0.07, inside=True)
        m.face([V(a + 0.2 * math.cos(q), b + 0.2 * math.sin(q), H - 0.73) for q in np.arange(10) * math.pi / 5], (0, 0, -1), 'jf_plain',
               (255, 244, 200), light=1.38)

# ------------------------------------------------------------------------------------------------------------- the furniture of the game
R = sets.Set(p, 'furniture', (0, 0, F), 270, 0)          # its frame is that of the building, from our floor
founder = R.game(2309, XF - DKA, YS + 11.35, spin=180)  # it looks over the desk into the office
solid(DKA - 0.3, 11.1, DKA + 0.3, 11.6, 0.5)
R.game(2007, XF - 3.55, YS + 11.62, spin=0)             # the filing cabinet

m.make()
g.make(glass=True)
p.wall_sign([fm.part()], (0, 0, 0), name='ar_jf_front')

# The wheel on the side of the machine turns while they work.
WM = sets.Set(p, 'wheel', (0, 0, 0), 270, 0)
w = WM.mesh
for k in range(12):
    q0, q1 = k * math.pi / 6, (k + 1) * math.pi / 6
    w.rod((0.24 * math.cos(q0), 0, 0.24 * math.sin(q0)), (0.24 * math.cos(q1), 0, 0.24 * math.sin(q1)), 0.03, 'jf_steel', (190, 60, 48), sides=4, caps=False)
for k in range(4):
    q = k * math.pi / 2
    w.rod((0, 0, 0), (0.24 * math.cos(q), 0, 0.24 * math.sin(q)), 0.018, 'jf_steel', (190, 60, 48), sides=4, caps=False)
w.rod((0, -0.03, 0), (0, 0.05, 0), 0.06, 'jf_steel', (120, 124, 130), sides=8)
wheel = p.make([w.part()], at(MA + 0.36, 10.98, 1.35), name='ar_jf_wheel')
moving.turn(p, wheel, 'y', 40, hours=(8, 12, 13, 17))

# ------------------------------------------------------------------------------------------------------------- the door
p.door('steel', (18.9, HINGE, F), 90)
p.opening((XF, DOOR[0], F), (XO + 0.01, DOOR[1], DOOR_TOP), axis=0)

# ------------------------------------------------------------------------------------------------------------- the zone
a_, b_ = p.world((XB - 0.2, YS - 0.2, F - 1))[0], p.world((XO + 0.05, YN + 0.2, CL + 0.4))[0]
p.ini = '''[Indoor.JokeFactoryLV]
; a unit of the warehouse behind the bike school, which never had an enex
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
NameText=Holloway Novelty Works
Sky=4
Windows=1
''' % (*a_, *b_)

# ------------------------------------------------------------------------------------------------------------- the people
# Three workers. Vernon cuts and tests, Dot glues and paints, Lyle runs the machine and packs.
h = life.Home(p)
h.away_during('MANSIO1', 'MUSIC2')
for name, a, b in (('street', -4.0, 7.6), ('step', -0.8, 7.6), ('in', 1.3, 7.6), ('aisle', 3.0, 7.7), ('mid', 6.8, 8.2), ('far', 10.2, 9.2),
                   ('pack', 1.7, 5.9), ('pack2', 1.6, 3.2), ('chair_way', 3.0, 6.9), ('chair_side', 5.2, 7.2), ('line_end', 3.0, 5.2),
                   ('line_front', 3.0, 2.6), ('work', 7.8, 2.6), ('cut', 9.9, 2.6), ('nose', 6.9, 1.6), ('machine', 9.4, 9.9),
                   ('flies', 5.6, 10.1), ('lines', 11.6, 2.6), ('office_door', 3.4, 8.4), ('office', 3.4, 9.7)):
    h.point(name, *at(a, b))
h.link('street', 'step', 'in', 'aisle', 'mid', 'far', 'machine')
h.link('in', 'pack', 'pack2')
h.link('aisle', 'chair_way', 'chair_side')
h.link('chair_way', 'line_end', 'line_front', 'nose', 'work', 'cut', 'lines')
h.link('line_front', 'work')
h.link('mid', 'flies')
h.link('aisle', 'office_door', 'office')


def spot(name, way, a, b, look, action, **options):
    h.spot(name, way, at(a, b)[:2], look, action, F, **options)


spot('cut', 'cut', 9.9, 3.1, (0, 1), 'wash')                 # works at the table
spot('glue', 'work', 7.4, 3.1, (0, 1), 'stand')
spot('test', 'chair_side', TA - 0.05, TB, (1, 0), 'sit', up=0.11)
spot('pack', 'pack2', 1.4, 3.1, (1, 0), 'stand')
spot('machine', 'machine', 9.3, 9.9, (0, 1), 'look')
spot('noses', 'nose', 7.4, 1.15, (0, -1), 'look')
spot('lines', 'lines', 11.75, 2.6, (-1, 0), 'look')
h.away(*at(-4.0, 24.0))
h.away(*at(-4.0, -12.0))
h.person(50, 'man', {8: 'cut', 10: 'test', 11: 'cut', 12: 'out', 13: 'lines', 14: 'cut', 16: 'test', 17: 'out'})
h.person(157, 'woman', {8: 'glue', 12: 'out', 13: 'glue', 15: 'noses', 16: 'glue', 17: 'out'})
h.person(161, 'man', {8: 'machine', 10: 'pack', 12: 'out', 13: 'machine', 15: 'pack', 18: 'out'})

# ------------------------------------------------------------------------------------------------------------- what must work
p.street = W(-4.0, 7.6, 0.3)
p.goals = {name: W(a, b, 0.1) for name, (a, b) in (
    ('inside the door', (1.0, 7.6)), ('at the parcels', (1.5, 3.2)), ('at the testing chair', (5.3, 7.3)), ('at the line', (5.0, 2.9)),
    ('at the cutting table', (9.9, 2.9)), ('at the noses', (6.5, 1.2)), ('at the lines', (11.7, 3.0)), ('at the dye table', (14.4, 2.4)),
    ('at the stock', (14.7, 6.4)), ('at the machine', (9.0, 9.8)), ('at the flies', (5.3, 10.4)), ('at the powder', (6.7, 10.7)),
    ('at the cigars', (12.6, 10.4)), ('in the office', (3.4, 10.0)), ('behind the desk', (3.0, 11.3)))}
EYES = [W(a, b, 1.7) for a, b in ((1.0, 7.6), (1.5, 2.6), (3.0, 7.8), (5.0, 2.6), (8.0, 2.0), (11.8, 2.0), (14.4, 3.0), (14.5, 9.0), (11.0, 9.6),
                                  (7.6, 9.6), (5.5, 9.6), (3.4, 9.8), (1.0, 10.0), (9.5, 6.3), (13.0, 5.8))]

VIEWS = {   # name: (eye, target) in the coordinates of the room: a, b, height
    'street': ((-11.0, 10.0, 2.4), (0.0, 5.6, 1.9)),
    'front': ((-4.5, 3.6, 1.8), (0.0, 5.8, 1.6)),
    'door': ((0.5, 7.6, 1.75), (9.0, 5.4, 0.8)),
    'line': ((2.2, 1.7, 2.3), (8.0, 4.4, 0.7)),
    'testing': ((2.2, 7.9, 1.8), (5.3, 5.6, 0.85)),
    'cushions': ((5.6, 2.4, 1.85), (7.4, 4.1, 0.85)),
    'cutting': ((8.4, 2.3, 1.85), (10.2, 4.1, 0.8)),
    'noses': ((5.9, 3.0, 1.75), (6.4, 0.0, 1.55)),
    'moustaches': ((10.4, 3.9, 1.8), (13.4, 2.6, 1.5)),
    'flies': ((4.7, 9.6, 1.7), (5.7, 11.5, 0.65)),
    'powder': ((6.3, 9.9, 1.6), (6.65, 11.7, 1.25)),
    'machine': ((7.2, 8.4, 1.9), (9.2, 11.1, 1.25)),
    'cigars': ((12.1, 9.9, 1.75), (12.7, 11.6, 1.1)),
    'stock': ((10.4, 5.8, 2.1), (16.0, 6.6, 1.3)),
    'back': ((14.6, 9.6, 2.3), (7.0, 4.0, 0.8)),
    'parcels': ((2.6, 5.0, 1.8), (0.3, 2.6, 0.8)),
    'post': ((2.6, 7.0, 1.6), (0.3, 5.6, 0.7)),
    'office': ((3.6, 9.2, 1.85), (0.8, 11.6, 1.0)),
    'desk': ((1.7, 9.8, 1.4), (1.7, 11.0, 0.9)),
    'cups': ((3.0, 10.2, 1.7), (0.0, 10.5, 1.3)),
}


def picture(name, size=(800, 500), fov=75, **options):
    return scene.picture(p.things(), W(*VIEWS[name][0]), W(*VIEWS[name][1]), size, fov, **options)


def plan(size=(1600, 1250), swings=True):
    """The place from above, cut below the ceiling."""
    return scene.picture(p.things(), W(8.0, 6.0, 22.0), W(8.001, 6.0, 0), size, 57, cut=p.building.position[2] + F + 2.4,
                         swings=p if swings else None, textures=256)


def seat_picture(a, b, size=(800, 800)):
    """One seat from straight above."""
    return scene.picture(p.things(), W(a, b, 3.4), W(a + 0.001, b, 0), size, 50, cut=p.building.position[2] + F + 2.3, textures=256)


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
                seat_picture(4.8, 6.15).save(os.path.join(tmp, 'seat_test.png'))
                seat_picture(DKA, 11.0).save(os.path.join(tmp, 'seat_desk.png'))
            else:
                (plan() if name == 'plan' else picture(name, (1600, 1000), textures=1024)).save(os.path.join(tmp, name + '.png'))
    else:
        if 'pictures' not in sys.argv[1:]:
            problems = sets.clashes(p) + p.check(EYES)
            print('\n'.join(problems) or 'every check passed')
            folder = p.save()
        contact([picture(n, textures=512) for n in ('front', 'door', 'line', 'testing', 'machine', 'office')]).save(os.path.join(folder, 'progress.png'))
        plan().save(os.path.join(folder, 'plan.png'))
    print(folder)
