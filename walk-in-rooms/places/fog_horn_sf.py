"""The house of the fog horn, in a row of houses on the cliff of Battery Point, San Fierro, west of the Gant Bridge.

One room on the ground floor: the old compressor with its two flywheels behind the sealed garage door, two air tanks, the
clockwork that times the blasts, the bed of the keeper and the chess game at the window to the sea. A pipe goes through the
back wall to a red horn over the garden.

All places in this file are in F: u goes east, towards the street, v goes north, z goes up from the floor. (0, 0, 0) is
the south-west corner of the room."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import life
import moving
import pictures
import scene
import sets
import txd
from place import Place

p = Place('FogHornSF', 'sfw_boxwest11', (-2905.0, 1111.6), 100900)

ORIGIN_WORLD = np.array((-2911.72, 1109.98, 26.15))
W, D, H = 5.84, 6.96, 3.06        # inner size: to the street, to the north, up
WALL = 0.22                       # from the inner face of the back wall to its outside
FRONT = 6.02                      # u of the outer face of the recess in which the front door stands
FRONT_V = 1.65                    # the middle of both doors
WINDOW_V, WINDOW_W = 5.25, 1.63   # the painted tall window that becomes a real one
BACK_DOOR = (0.79, 2.45)          # the other painted tall window: a glass door with a pane on each side
HORN_V = 3.45

ORIGIN = p.building.local(ORIGIN_WORLD)
TURN = math.degrees(math.atan2(p.building.rows[1, 0], p.building.rows[0, 0]))


def L(u, v, z=0.0):
    """A point of F in the frame of the building."""
    return ORIGIN + np.array((u, v, z), float) @ sets.turn(TURN)


def world(u, v, z=0.0):
    return p.world(L(u, v, z))[0]


F_ROWS = sets.turn(TURN) @ p.building.rows     # F as rows in the world


def frame_set(label, seed=1):
    """A set whose own frame is F, so that we can build in F."""
    return sets.Set(p, label, L(0, 0, 0), TURN - 90, seed)


# ------------------------------------------------------------------------------------------------------------- the building
def clear(low, high, walls_only=False):
    """Take everything of the building out of a box of F."""
    frame = dict(rows=sets.turn(TURN), origin=ORIGIN)
    parts = p.building.parts if walls_only else [cut.part(q, low, high, **frame) for q in p.building.parts]
    p.change_building(parts, cut.collision(p.building.collision, low, high, **frame))


clear((-0.01, -0.01, -0.05), (W + 0.01, D + 0.01, H + 0.02))
DOOR_HOLE = (FRONT_V - 0.445, FRONT_V + 0.445)
clear((W - 0.01, DOOR_HOLE[0], -0.02), (FRONT + 0.06, DOOR_HOLE[1], 2.07))
clear((-WALL - 0.06, BACK_DOOR[0], -0.03), (0.01, BACK_DOOR[1], 2.9))
# The collision of the building is cruder than what one sees: flat across the recess of the front door, and slanted before
# the back wall. Open it where people walk through the two doors.
RECESS = (0.8, 2.5, 6.6)      # v from, v to, u of the facade
clear((W, RECESS[0], -0.03), (RECESS[2] + 0.25, RECESS[1], 2.75), walls_only=True)
clear((-1.3, BACK_DOOR[0], -0.03), (-WALL, BACK_DOOR[1], 2.9), walls_only=True)
clear((-WALL - 0.06, WINDOW_V - WINDOW_W / 2, 0.06), (0.01, WINDOW_V + WINDOW_W / 2, 2.9))

# ------------------------------------------------------------------------------------------------------------- our pictures
INK = (38, 32, 28)
PAPER = (232, 224, 202)


def font(name, size):
    return ImageFont.truetype(name, size)


def hand(size):
    return font('segoepr.ttf', size)


ATLAS = Image.new('RGB', (1024, 1024), PAPER)
BOXES = {}


def card(name, box, ground=PAPER):
    """A part of the atlas as its own picture: returns it and its draw object. Call paste() after drawing."""
    BOXES[name] = box
    image = Image.new('RGB', (box[2] - box[0], box[3] - box[1]), ground)
    return image, ImageDraw.Draw(image)


def paste(name, image):
    ATLAS.paste(image, BOXES[name][:2])


def write(d, xy, words, f, fill=INK, anchor='la'):
    d.text(xy, words, font=f, fill=fill, anchor=anchor)


# The open log. Every day has one word or a few, and each keeper writes in another way.
img, d = card('log', (0, 0, 640, 400), (226, 214, 184))
d.line((320, 0, 320, 400), fill=(150, 130, 100), width=5)
for x0, head, rows, face in (
        (14, 'NOVEMBER 1911', (('1', 'thick'), ('2', 'thick'), ('3', 'thicker'), ('4', 'thick'), ('5', 'clear, God help me'), ('6', 'thick'),
                               ('7', 'thicker'), ('8', 'thick'), ('9', 'could not find the log')), 'georgiai.ttf'),
        (334, 'DECEMBER 1992', (('16', 'thick'), ('17', 'thicker'), ('18', 'thick. Otto says so too'), ('19', 'thick. Told Otto twice'), ('20', 'clear. Suspicious'),
                                ('21', 'thick'), ('22', 'thicker'), ('23', 'thick'), ('24', 'could not find Otto')), 'Inkfree.ttf')):
    write(d, (x0 + 140, 12), head, font('georgiab.ttf', 24), anchor='ma')
    for i, (day, words) in enumerate(rows):
        y = 52 + 37 * i
        d.line((x0, y + 31, x0 + 290, y + 31), fill=(170, 160, 140))
        write(d, (x0, y + 2), day, font(face, 22))
        write(d, (x0 + 40, y + 2), words, font(face, 23), (25, 35, 75))
paste('log', img)

img, d = card('letter', (648, 0, 1024, 480), (240, 236, 220))
write(d, (24, 18), 'MV CORMORANT', font('georgiab.ttf', 26))
write(d, (352, 54), 'Nov. 8th, 1958', hand(21), anchor='ra')
for i, words in enumerate(('To the keeper of the horn.', '', 'On the night of the 3rd', 'we had no light, no radio', 'and fog to the masthead.',
                           'I steered by your horn', 'until morning.', 'Eleven men went home.', 'I wanted you to know', 'who was listening.', '',
                           '      Capt. R. Amaral')):
    write(d, (24, 90 + 31 * i), words, hand(21), (30, 40, 90))
paste('letter', img)

for name, box, lines, struck in (
        ('draft1', (0, 408, 210, 640), ('Dear Captain,', 'It was nothing.',), (1,)),
        ('draft2', (216, 408, 426, 640), ('Dear Captain Amaral,', 'I only did what', 'the clock said.'), (1, 2)),
        ('draft3', (432, 408, 642, 640), ('Dear Sir,', 'I was asleep for', 'some of it, and'), (1, 2))):
    img, d = card(name, box, (238, 232, 214))
    for y in range(52, 230, 30):
        d.line((10, y, 200, y), fill=(178, 190, 205))
    for i, words in enumerate(lines):
        write(d, (12, 20 + 30 * i), words, hand(18), (30, 40, 90))
        if i in struck:
            d.line((12, 36 + 30 * i, 180, 33 + 30 * i), fill=(30, 40, 90), width=2)
    paste(name, img)

img, d = card('quiet', (0, 648, 512, 808), (28, 58, 96))
d.rectangle((8, 8, 503, 151), outline=(236, 232, 214), width=5)
write(d, (256, 54), 'QUIET PLEASE', font('arialbd.ttf', 54), (240, 236, 218), 'mm')
write(d, (256, 114), 'KEEPER ASLEEP', font('arialbd.ttf', 40), (240, 236, 218), 'mm')
paste('quiet', img)

img, d = card('postcard', (520, 648, 776, 808), (236, 228, 204))
write(d, (12, 10), 'BAYSIDE HORN', font('georgiab.ttf', 18))
for i, words in enumerate(('Your letter of May came.', 'Bishop takes knight.', 'Fog here too.   Ida')):
    write(d, (12, 44 + 28 * i), words, hand(18), (30, 40, 90))
d.rectangle((204, 8, 244, 54), fill=(150, 60, 50))
d.ellipse((196, 30, 232, 66), outline=(90, 80, 80), width=2)
paste('postcard', img)

img, d = card('board', (784, 488, 1024, 728), (90, 60, 40))
for i in range(8):
    for j in range(8):
        d.rectangle((8 + 28 * i, 8 + 28 * j, 35 + 28 * i, 35 + 28 * j), fill=(226, 205, 165) if (i + j) % 2 == 0 else (110, 76, 50))
paste('board', img)


def dial(name, box, marks, label, needle, ground=(238, 232, 212)):
    img, d = card(name, box, (176, 140, 70))
    w = box[2] - box[0]
    c = w / 2
    d.ellipse((3, 3, w - 4, w - 4), fill=ground, outline=(120, 92, 40), width=5)
    for i in range(marks):
        a = math.radians(135 + 270 * i / (marks - 1))
        d.line((c + math.cos(a) * c * 0.66, c + math.sin(a) * c * 0.66, c + math.cos(a) * c * 0.82, c + math.sin(a) * c * 0.82), fill=INK, width=3)
    a = math.radians(135 + 270 * needle)
    d.line((c, c, c + math.cos(a) * c * 0.7, c + math.sin(a) * c * 0.7), fill=(150, 30, 25), width=5)
    d.ellipse((c - 7, c - 7, c + 7, c + 7), fill=INK)
    write(d, (c, c * 1.45), label, font('georgiab.ttf', 17), anchor='mm')
    paste(name, img)


dial('gauge1', (0, 816, 160, 976), 9, 'AIR  PSI', 0.68)
dial('gauge2', (168, 816, 328, 976), 9, 'OIL', 0.4)
dial('gauge3', (336, 816, 496, 976), 7, 'TEMP', 0.55)

img, d = card('clock', (504, 816, 704, 1016), (58, 40, 28))
d.ellipse((6, 6, 193, 193), fill=(240, 234, 214), outline=(176, 140, 70), width=8)
for i in range(1, 13):
    a = math.radians(30 * i - 90)
    write(d, (100 + 70 * math.cos(a), 100 + 70 * math.sin(a)), str(i), font('georgiab.ttf', 19), anchor='mm')
d.line((100, 100, 100 + 42 * math.cos(math.radians(150)), 100 + 42 * math.sin(math.radians(150))), fill=INK, width=7)
d.line((100, 100, 100 + 4, 100 - 66), fill=INK, width=4)
d.ellipse((93, 93, 107, 107), fill=(150, 30, 25))
paste('clock', img)

img, d = card('rule', (712, 816, 1024, 1016), (236, 228, 206))
d.rectangle((6, 6, 305, 193), outline=INK, width=3)
write(d, (156, 30), 'IN FOG', font('georgiab.ttf', 30), anchor='mm')
for i, words in enumerate(('One blast of 3 seconds', 'every 30 seconds.', 'If the engine stops,', 'work the horn by hand.')):
    write(d, (156, 68 + 30 * i), words, font('georgia.ttf', 22), anchor='mm')
paste('rule', img)

img, d = card('spines', (0, 984, 496, 1024), (90, 50, 36))
colours = ((92, 40, 34), (40, 62, 50), (44, 46, 70), (96, 66, 34), (70, 30, 40), (50, 50, 46))
for i, years in enumerate(('1911', '1919', '1927', '1936', '1944', '1951', '1958', '1966', '1973', '1981', '1987', '1992')):
    d.rectangle((i * 41, 0, i * 41 + 40, 40), fill=colours[i % 6])
    d.rectangle((i * 41 + 4, 10, i * 41 + 36, 30), fill=(214, 196, 150))
    write(d, (i * 41 + 20, 20), years, font('georgiab.ttf', 13), anchor='mm')
paste('spines', img)

p.texture('ar_fhpapers', ATLAS)
chart_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name, 'tmp', 'chart.png')
if not os.path.exists(chart_path):
    os.makedirs(os.path.dirname(chart_path), exist_ok=True)
    pictures.state_map((-3200, 300), (-1400, 2100), (512, 512)).convert('RGB').save(chart_path)
chart = np.asarray(Image.open(chart_path).convert('RGB'), float) * (0.96, 0.9, 0.74)
chart = Image.fromarray(chart.astype(np.uint8))
d = ImageDraw.Draw(chart)
d.rectangle((0, 0, 59, 511), fill=(110, 123, 127))          # the sea of the radar pictures on old paper        # the game's map ends here: more sea
d.rectangle((6, 6, 505, 505), outline=INK, width=4)
d.rectangle((14, 14, 326, 74), fill=PAPER, outline=INK, width=2)
write(d, (170, 32), 'FOG SIGNALS', font('georgiab.ttf', 30), anchor='mm')
write(d, (170, 60), 'one blast every 30 seconds', font('georgia.ttf', 18), anchor='mm')
HERE = ((-2911 + 3200) / 1800 * 512, (2100 - 1110) / 1800 * 512)
for r in (22, 40, 58):
    d.arc((HERE[0] - r, HERE[1] - r, HERE[0] + r, HERE[1] + r), 110, 250, fill=(160, 40, 30), width=4)
d.ellipse((HERE[0] - 7, HERE[1] - 7, HERE[0] + 7, HERE[1] + 7), fill=(160, 40, 30))
d.rectangle((14, HERE[1] + 62, 196, HERE[1] + 104), fill=PAPER, outline=(160, 40, 30), width=3)
d.line((HERE[0], HERE[1] + 8, HERE[0], HERE[1] + 62), fill=(160, 40, 30), width=4)
write(d, (105, HERE[1] + 83), 'OUR HORN', font('georgiab.ttf', 26), (160, 40, 30), anchor='mm')
p.texture('ar_fhchart', chart)


PAPERS, ATLAS = ATLAS, Image.new('RGB', (1024, 1024), PAPER)       # card() and paste() now fill the picture for the walls
KEEPERS = (('E. HALE', '1911-19'), ('M. SOUSA', '1919-27'), ('W. BRIGGS', '1927-36'), ('A. PETTY', '1936-44'), ('N. OAKES', '1944-51'),
           ('J. VANCE', '1951-'))
for i, (who, years) in enumerate(KEEPERS):
    img, d = card('keeper%d' % i, (170 * i, 0, 170 * i + 170, 224), (214, 196, 160))
    d.rectangle((14, 12, 155, 166), fill=(178 - 6 * i, 156 - 6 * i, 118 - 5 * i))
    coat, skin, dark = (66, 52, 38), (206, 178, 138), (60, 44, 30)
    d.pieslice((30, 112, 140, 222), 180, 360, fill=coat)
    d.rectangle((14, 167, 155, 223), fill=(214, 196, 160))
    d.ellipse((58, 52, 112, 122), fill=skin)
    for x in (72, 94):
        d.ellipse((x, 80, x + 5, 85), fill=dark)
    if i in (0, 2, 5):
        d.pieslice((60, 84, 110, 138), 0, 180, fill=(120, 110, 96) if i == 5 else dark)       # a beard
    if i in (1, 3, 5):
        d.line((70, 101, 85, 97, 100, 101), fill=dark, width=5)                                # a moustache
    else:
        d.line((76, 104, 95, 104), fill=dark, width=3)
    if i != 3:
        d.pieslice((54, 34, 116, 90), 180, 360, fill=coat)                                     # a cap
        d.rectangle((54, 60, 120 - 3 * i, 67), fill=dark)
    else:
        d.pieslice((56, 46, 114, 96), 180, 360, fill=dark)
    write(d, (85, 184), who, font('georgiab.ttf', 21), anchor='mm')
    write(d, (85, 209), years, font('georgia.ttf', 20), anchor='mm')
    paste('keeper%d' % i, img)

img, d = card('slate', (0, 232, 420, 552), (38, 44, 46))
d.rectangle((0, 0, 419, 319), outline=(140, 100, 62), width=16)
for i, words in enumerate(('Did you answer', 'the captain?', '      Not yet.', 'It is 34 years.', '      I know.', 'Send the third one.  O.')):
    write(d, (34, 28 + 45 * i), words, hand(29), (226, 228, 220))
paste('slate', img)

img, d = card('front', (432, 232, 942, 552), (30, 60, 92))
d.rectangle((10, 10, 499, 309), outline=(236, 232, 214), width=6)
write(d, (255, 66), 'FOG SIGNAL', font('arialbd.ttf', 62), (240, 236, 218), 'mm')
write(d, (255, 136), 'HOUSE', font('arialbd.ttf', 62), (240, 236, 218), 'mm')
write(d, (255, 216), 'engine, air tanks and horn', font('arial.ttf', 36), (240, 236, 218), 'mm')
write(d, (255, 268), 'sounding since 1911', font('arial.ttf', 36), (240, 236, 218), 'mm')
paste('front', img)

img, d = card('baro', (0, 560, 192, 752), (176, 140, 70))
d.ellipse((3, 3, 188, 188), fill=(238, 232, 212), outline=(120, 92, 40), width=6)
for i in range(13):
    a = math.radians(150 + 20 * i)
    d.line((96 + 66 * math.cos(a), 96 + 66 * math.sin(a), 96 + 82 * math.cos(a), 96 + 82 * math.sin(a)), fill=INK, width=3)
for words, xy in (('FAIR', (140, 106)), ('CHANGE', (96, 52)), ('RAIN', (50, 106))):
    write(d, xy, words, font('georgiab.ttf', 17), anchor='mm')
d.line((96, 96, 52, 62), fill=INK, width=6)
d.ellipse((88, 88, 104, 104), fill=(176, 140, 70))
paste('baro', img)

img, d = card('caption', (200, 560, 712, 624), (236, 228, 206))
write(d, (256, 32), 'days of fog in each year', hand(36), (60, 60, 66), 'mm')
paste('caption', img)
for i, year in enumerate(('1911', '1951', '1971', '1982', '1992')):
    img, d = card(year, (200 + 130 * i, 640, 320 + 130 * i, 692), (236, 228, 206))
    write(d, (60, 26), year, hand(32), (60, 60, 66), 'mm')
    paste(year, img)

img, d = card('rug', (0, 760, 320, 1016), (128, 52, 44))
d.rectangle((14, 14, 305, 241), outline=(214, 184, 120), width=9)
d.rectangle((34, 34, 285, 221), outline=(44, 58, 84), width=14)
for k in range(3):
    x = 92 + 68 * k
    d.polygon(((x, 78), (x + 30, 128), (x, 178), (x - 30, 128)), fill=(214, 184, 120))
    d.polygon(((x, 102), (x + 14, 128), (x, 154), (x - 14, 128)), fill=(44, 58, 84))
paste('rug', img)
p.texture('ar_fhwall', ATLAS)
ATLAS = PAPERS


def uv_of(name):
    x0, y0, x1, y1 = BOXES[name]
    a, b, c, e = (x0 + 1) / 1024, (y0 + 1) / 1024, (x1 - 1) / 1024, (y1 - 1) / 1024
    return [(a, e), (c, e), (c, b), (a, b)]       # lower left, lower right, upper right, upper left


def upright(m, name, centre, facing, width, high, roll=0.0, light=1.15, texture='ar_fhpapers'):
    """A paper on a wall. facing: '+u', '-u', '+v' or '-v', the side that it looks to."""
    n = np.array({'+u': (1, 0, 0), '-u': (-1, 0, 0), '+v': (0, 1, 0), '-v': (0, -1, 0)}[facing], float)
    across = np.cross((0, 0, 1), n)
    a, c = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    right, up = across * a + np.array((0, 0, 1.0)) * c, np.array((0, 0, 1.0)) * a - across * c
    q = [np.asarray(centre, float) + right * sx * width / 2 + up * sz * high / 2 for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.face(q, n, texture, uv=uv_of(name), light=light)


def lying(m, name, centre, width, high, spin=0.0, texture='ar_fhpapers'):
    """A paper on a table. spin: 0 reads for someone who looks to -v."""
    a, c = math.cos(math.radians(spin)), math.sin(math.radians(spin))
    right, up = np.array((-a, -c, 0)), np.array((c, -a, 0))
    q = [np.asarray(centre, float) + right * sx * width / 2 + up * sy * high / 2 for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.face(q, (0, 0, 1), texture, uv=uv_of(name), light=1.1)


# ------------------------------------------------------------------------------------------------------------- the room
PLASTER, BOARDS, TILE = 'cj_white_wall2', 'cj_wood1', 'ws_stationfloor'
CREAM = (232, 224, 200)
GREEN = (92, 122, 104)
BRASS = (196, 154, 76)
IRON = (62, 68, 66)
ENGINE = (54, 92, 74)
RED = (190, 48, 36)
BLUE = (78, 112, 148)
DADO = 1.05

room = frame_set('room')
m = room.mesh


def wall(axis, at, side, holes=()):
    """An upright wall of the room at `at` of axis 0 (u) or 1 (v), seen from `side`, with a green lower part."""
    other = 1 - axis
    end = (W, D)[other]
    along = sorted({0.0, end} | {e for h in holes for e in h[:2]})
    heights = sorted({0.0, DADO, H} | {e for h in holes for e in h[2:]})
    normal = [0.0, 0.0, 0.0]
    normal[axis] = side
    for a, b in zip(along, along[1:]):
        for z0, z1 in zip(heights, heights[1:]):
            if any(h[0] <= (a + b) / 2 <= h[1] and h[2] <= (z0 + z1) / 2 <= h[3] for h in holes):
                continue
            q = np.zeros((4, 3))
            q[:, axis] = at
            q[:, other] = (a, b, b, a)
            q[:, 2] = (z0, z0, z1, z1)
            m.face(q, normal, PLASTER, GREEN if z1 <= DADO + 0.01 else CREAM, tile=2.0, light=0.95 if axis else 0.88)
            low, high = np.zeros(3), np.zeros(3)
            low[axis], high[axis] = sorted((at, at - side * 0.06))
            low[other], high[other], low[2], high[2] = a, b, z0, z1
            m.solid(low, high)
    # A wooden rail where the two colours meet.
    spans = [(0.0, end)]
    for h in holes:
        if h[2] < DADO < h[3]:
            gap = 0.05 if h[3] > 2.5 else 0.0       # the blue frames are a little wider than their holes
            spans = [s for x, y in spans for s in ((x, min(y, h[0] - gap)), (max(x, h[1] + gap), y)) if s[1] - s[0] > 0.02]
    for a, b in spans:
        low, high = np.zeros(3), np.zeros(3)
        low[axis], high[axis] = sorted((at, at + side * 0.025))
        low[other], high[other], low[2], high[2] = a, b, DADO - 0.03, DADO + 0.03
        m.box(low, high, BOARDS, (150, 112, 76))


wall(0, 0.0, 1, ((BACK_DOOR[0], BACK_DOOR[1], 0, 2.9), (WINDOW_V - WINDOW_W / 2, WINDOW_V + WINDOW_W / 2, 0.06, 2.9)))
wall(0, W, -1, ((DOOR_HOLE[0], DOOR_HOLE[1], 0, 2.07),))
wall(1, 0.0, 1)
wall(1, D, -1)
m.face([(0, 0, 0), (W, 0, 0), (W, D, 0), (0, D, 0)], (0, 0, 1), TILE, (178, 140, 120), tile=1.6, light=0.92)
m.solid((-WALL, -0.06, -0.1), (FRONT, D + 0.06, 0.0))
m.face([(0, 0, H), (W, 0, H), (W, D, H), (0, D, H)], (0, 0, -1), PLASTER, (214, 208, 190), tile=2.0, light=1.05)
m.solid((0, 0, H), (W, D, H + 0.06))
for v in (1.75, 3.55, 5.35):       # beams
    m.box((0, v - 0.07, H - 0.13), (W, v + 0.07, H), BOARDS, (128, 96, 66), skip='Z')

# The front door: the passage through the two walls.
a, b = DOOR_HOLE
for low, high in (((W + 0.004, a - 0.03, 0), (FRONT - 0.01, a, 2.10)), ((W + 0.004, b, 0), (FRONT - 0.01, b + 0.03, 2.10)), ((W + 0.004, a, 2.07), (FRONT - 0.01, b, 2.10))):
    m.box(low, high, BOARDS, (120, 90, 62), solid=True)
m.face([(W, a, 0.001), (FRONT, a, 0.001), (FRONT, b, 0.001), (W, b, 0.001)], (0, 0, 1), BOARDS, (140, 108, 76))

for v in (RECESS[0] - 0.05, RECESS[1]):      # the sides of the recess
    m.solid((FRONT, v, 0), (RECESS[2], v + 0.05, 2.75))
m.solid((FRONT, RECESS[0], -0.16), (RECESS[2] + 0.1, RECESS[1], -0.06))     # the step before the front door
m.solid((-1.2, BACK_DOOR[0], -0.16), (-WALL, BACK_DOOR[1], -0.06))          # and the one outside the back door

# The back door, with a fixed pane on each side and one above, in a blue frame as the paint outside.
a, b = BACK_DOOR
x0, x1 = -WALL - 0.01, 0.015
DOOR2 = (FRONT_V - 0.445, FRONT_V + 0.445)
for low, high in (((x0, a, -0.03), (x1, a + 0.06, 2.9)), ((x0, b - 0.06, -0.03), (x1, b, 2.9)), ((x0, DOOR2[0] - 0.06, 0), (x1, DOOR2[0], 2.9)),
                  ((x0, DOOR2[1], 0), (x1, DOOR2[1] + 0.06, 2.9)), ((x0, a + 0.06, 2.84), (x1, b - 0.06, 2.9)),
                  ((x0, DOOR2[0], 2.07), (x1, DOOR2[1], 2.16))):
    m.box(low, high, PLASTER, BLUE, solid=True)
PANES = ((a + 0.06, DOOR2[0] - 0.06, 0.05, 2.84), (DOOR2[1] + 0.06, b - 0.06, 0.05, 2.84), (DOOR2[0], DOOR2[1], 2.16, 2.84))
for v0, v1, z0, z1 in PANES:
    if z0 < 1:
        m.box((x0, v0, -0.03), (x1, v1, z0), PLASTER, BLUE, solid=True)
    m.solid((-0.13, v0, z0), (-0.09, v1, z1), 45)
m.face([(-WALL, a, 0.001), (0, a, 0.001), (0, b, 0.001), (-WALL, b, 0.001)], (0, 0, 1), BOARDS, (140, 108, 76))
# Under and over the two tall openings, where the cut leaves a slot in the outer wall.
for v0, v1 in (BACK_DOOR, (WINDOW_V - WINDOW_W / 2, WINDOW_V + WINDOW_W / 2)):
    m.box((x0, v0, 2.89), (0.0, v1, 2.91), PLASTER, BLUE)
m.box((x0, WINDOW_V - WINDOW_W / 2, -0.03), (0.0, WINDOW_V + WINDOW_W / 2, 0.065), PLASTER, BLUE, solid=True)
m.make()

glass = frame_set('glass')
for v0, v1, z0, z1 in PANES:
    glass.mesh.face([(-0.11, v0, z0), (-0.11, v1, z0), (-0.11, v1, z1), (-0.11, v0, z1)], (1, 0, 0), 'a51_glass', fit=True)
glass.mesh.make(glass=True)
for low, high in (((-WALL, DOOR2[0], 0.0), (0.02, DOOR2[1], 2.07)),
                  ((-WALL, PANES[0][0], 0.05), (0.02, PANES[0][1], 2.84)),
                  ((-WALL, PANES[1][0], 0.05), (0.02, PANES[1][1], 2.84)),
                  ((-WALL, PANES[2][0], 2.16), (0.02, PANES[2][1], 2.84)),
                  ((-WALL, WINDOW_V - WINDOW_W / 2, 0.06), (0.02, WINDOW_V + WINDOW_W / 2, 2.9)),
                  ((W - 0.02, DOOR_HOLE[0], 0.0), (FRONT + 0.02, DOOR_HOLE[1], 2.07))):
    p.opening(low, high, 0, degrees=TURN, around=L(0, 0, 0))

window = sets.window(p, L(0, WINDOW_V, 0), TURN, width=WINDOW_W, sill=0.06, height=2.84, wall=WALL, panes=2, frame=BLUE, drapes=None,
                     opening=False, seed=5)

front_door = p.door('panel', L(FRONT - 0.09, DOOR_HOLE[0] - 0.025, 0), TURN + 90, (-90, 90))
back_door = p.door('shop_narrow', L(-0.11, DOOR2[0] - 0.025, 0), TURN + 90, (-90, 90))

# ------------------------------------------------------------------------------------------------------------- the engine
engine = frame_set('engine')
m = engine.mesh
CRANK = (4.62, (4.55, 5.75), 1.0)    # u of the flywheels, their v, the height of the axle
m.box((4.45, 3.95, 0), (W, 6.42, 0.18), TILE, (150, 146, 136), tile=1.0, solid=True)
m.box((4.85, 4.2, 0.18), (5.62, 6.12, 0.62), 'metalic_64', ENGINE, solid=True)          # the bed of the engine
for v in CRANK[1]:
    m.box((4.82, v - 0.16, 0.62), (5.1, v + 0.16, 1.12), 'metalic_64', ENGINE, solid=True)   # bearing
    m.rod((4.5, v, CRANK[2]), (4.86, v, CRANK[2]), 0.06, colour=(170, 174, 178))
    # A cylinder behind each wheel, with a brass head and a pipe to the common line.
    m.rod((5.36, v, 0.62), (5.36, v, 1.32), 0.2, colour=ENGINE, sides=12)
    for z in (0.82, 0.96, 1.10):
        m.rod((5.36, v, z), (5.36, v, z + 0.04), 0.235, colour=IRON, sides=12)
    m.rod((5.36, v, 1.32), (5.36, v, 1.42), 0.14, colour=BRASS, sides=12)
    m.rod((5.36, v, 1.42), (5.36, v, 1.62), 0.045, colour=BRASS)
m.rod((5.36, 4.55, 1.62), (5.36, 6.55, 1.62), 0.055, colour=BRASS)
m.rod((5.36, 6.55, 1.62), (3.6, 6.55, 1.62), 0.055, colour=BRASS)
m.solid((5.1, 4.3, 0.62), (5.62, 6.05, 1.45))
# The brass rail that keeps people away from the wheels.
for v in (3.98, 5.15, 6.36):
    m.rod((4.2, v, 0), (4.2, v, 0.95), 0.025, colour=BRASS)
    m.rod((4.2, v, 0.95), (4.2, v, 1.0), 0.04, colour=BRASS)
for z in (0.55, 0.93):
    m.rod((4.2, 3.98, z), (4.2, 6.36, z), 0.018, colour=BRASS)
m.solid((4.15, 3.95, 0), (4.25, 6.4, 1.0))
# The gauge board on the wall above the engine.
m.box((W - 0.05, 4.4, 1.78), (W, 5.9, 2.34), BOARDS, (150, 104, 66), skip='X')
for k, (name, v) in enumerate((('gauge1', 4.68), ('gauge2', 5.15), ('gauge3', 5.62))):
    ring = [(W - 0.08, v + 0.18 * math.cos(t), 2.06 + 0.18 * math.sin(t)) for t in np.arange(12) * math.pi / 6]
    for q, r in zip(ring, ring[1:] + ring[:1]):
        out = (np.array(q) + r) / 2 - (W - 0.08, v, 2.06)
        m.face([q, r, (W - 0.05, r[1], r[2]), (W - 0.05, q[1], q[2])], out, 'metalic_64', BRASS)
    x0_, y0_, x1_, y1_ = BOXES[name]
    uv = [(((x0_ + x1_) / 2 - (y - v) / 0.18 * (x1_ - x0_) / 2) / 1024, ((y0_ + y1_) / 2 - (z - 2.06) / 0.18 * (y1_ - y0_) / 2) / 1024)
          for _, y, z in ring]
    m.face(ring, (-1, 0, 0), 'ar_fhpapers', uv=uv, light=1.15)
    m.rod((W - 0.04, v, 1.62), (W - 0.04, v, 1.9), 0.012, colour=BRASS, sides=6)

# Two air tanks, taller than a man.
for u in (2.6, 3.55):
    v = 6.55
    for du, dv in ((-0.22, -0.2), (0.22, -0.2), (0.0, 0.24)):
        m.rod((u + du, v + dv, 0), (u + du, v + dv, 0.24), 0.04, colour=IRON, sides=6)
    m.rod((u, v, 0.2), (u, v, 2.1), 0.37, colour=(150, 64, 48), sides=12)
    m.rod((u, v, 2.1), (u, v, 2.28), 0.37, colour=(150, 64, 48), sides=12, end_radius=0.16)
    for z in (0.45, 1.15, 1.85):
        m.rod((u, v, z), (u, v, z + 0.05), 0.382, colour=IRON, sides=12, caps=False)
    m.rod((u, v, 2.28), (u, v, 2.62), 0.045, colour=BRASS)
    ring = [(u + 0.09 * math.cos(t), v - 0.41, 1.5 + 0.09 * math.sin(t)) for t in np.arange(10) * math.pi / 5]
    x0_, y0_, x1_, y1_ = BOXES['gauge1']
    uv = [(((x0_ + x1_) / 2 + (x - u) / 0.09 * (x1_ - x0_) / 2) / 1024, ((y0_ + y1_) / 2 - (z - 1.5) / 0.09 * (y1_ - y0_) / 2) / 1024) for x, _, z in ring]
    m.face(ring, (0, -1, 0), 'ar_fhpapers', uv=uv, light=1.15)
    m.rod((u, v - 0.41, 1.5), (u, v - 0.34, 1.5), 0.04, colour=BRASS, sides=8, caps=False)
    m.solid((u - 0.38, v - 0.38, 0), (u + 0.38, D, 2.3))
# The air line: from the tanks under the ceiling to the back wall, and out to the horn.
for a, b in (((3.55, 6.55, 2.62), (0.45, 6.55, 2.62)), ((0.45, 6.55, 2.62), (0.45, HORN_V, 2.62)), ((0.45, HORN_V, 2.62), (0.0, HORN_V, 2.62)),
             ((2.6, 6.55, 2.62), (2.6, 6.55, 2.3))):
    m.rod(a, b, 0.055, colour=BRASS)
for q in ((3.55, 6.55, 2.62), (2.6, 6.55, 2.62), (0.45, 6.55, 2.62), (0.45, HORN_V, 2.62)):
    m.box(np.array(q) - 0.075, np.array(q) + 0.075, 'metalic_64', BRASS)
for v in (4.4, 5.9):
    m.rod((0.45, v, 2.62), (0.45, v, H), 0.012, colour=IRON, sides=4, caps=False)
m.rod((0.0, HORN_V, 2.62), (0.03, HORN_V, 2.62), 0.12, colour=BRASS, sides=10)
# The valve for blasts by hand: a lever under the pipe, a chain and a wooden grip.
m.box((0.38, HORN_V - 0.09, 2.5), (0.52, HORN_V + 0.09, 2.6), 'metalic_64', RED)
m.rod((0.45, HORN_V - 0.3, 2.5), (0.45, HORN_V + 0.06, 2.55), 0.02, colour=RED, sides=6)
z = 2.49
for i in range(17):
    off = (0.014, 0) if i % 2 else (0, 0.014)
    m.box((0.45 - off[0] - 0.004, HORN_V - 0.3 - off[1] - 0.004, z - 0.066), (0.45 + off[0] + 0.004, HORN_V - 0.3 + off[1] + 0.004, z),
          'metalic_64', (150, 150, 155))
    z -= 0.058
m.rod((0.45, HORN_V - 0.3, z - 0.15), (0.45, HORN_V - 0.3, z + 0.01), 0.032, BOARDS, (176, 124, 76))
# The spare horn by hand: a box with a crank on a stand, with its own small brass mouth.
m.box((0.08, HORN_V + 0.05, 0), (0.52, HORN_V + 0.55, 0.06), BOARDS, (120, 88, 60))
for u, v in ((0.14, HORN_V + 0.12), (0.46, HORN_V + 0.12), (0.14, HORN_V + 0.48), (0.46, HORN_V + 0.48)):
    m.box((u - 0.025, v - 0.025, 0.06), (u + 0.025, v + 0.025, 0.66), BOARDS, (120, 88, 60))
m.box((0.08, HORN_V + 0.05, 0.66), (0.52, HORN_V + 0.55, 0.98), BOARDS, (168, 70, 50), solid=True)
m.rod((0.3, HORN_V + 0.3, 0.98), (0.3, HORN_V + 0.3, 1.16), 0.035, colour=BRASS)
m.rod((0.3, HORN_V + 0.3, 1.16), (0.66, HORN_V + 0.3, 1.24), 0.04, colour=BRASS, end_radius=0.14, caps=False, inside=True)
m.rod((0.52, HORN_V + 0.3, 0.82), (0.6, HORN_V + 0.3, 0.82), 0.03, colour=IRON)
m.rod((0.59, HORN_V + 0.3, 0.82), (0.59, HORN_V + 0.44, 0.72), 0.018, colour=IRON, sides=6)
m.rod((0.59, HORN_V + 0.44, 0.72), (0.69, HORN_V + 0.44, 0.72), 0.025, BOARDS, (176, 124, 76), sides=8)
m.solid((0.08, HORN_V + 0.05, 0), (0.56, HORN_V + 0.55, 0.66))

# The clockwork: a wooden case on the wall with the clock above and the open wheels below.
CV = 3.52     # its middle
m.box((W - 0.16, CV - 0.33, 0.95), (W, CV + 0.33, 1.05), BOARDS, (112, 76, 50), solid=True)
m.box((W - 0.16, CV - 0.33, 2.22), (W, CV + 0.33, 2.32), BOARDS, (112, 76, 50))
for v0 in (CV - 0.33, CV + 0.27):
    m.box((W - 0.16, v0, 1.05), (W, v0 + 0.06, 2.22), BOARDS, (112, 76, 50))
m.face([(W - 0.012, CV - 0.27, 1.05), (W - 0.012, CV + 0.27, 1.05), (W - 0.012, CV + 0.27, 2.22), (W - 0.012, CV - 0.27, 2.22)], (-1, 0, 0),
       BOARDS, (84, 56, 38))
upright(m, 'clock', (W - 0.1, CV, 1.96), '-u', 0.46, 0.46)
m.rod((W - 0.09, CV + 0.17, 1.05), (W - 0.09, CV + 0.17, 1.72), 0.007, colour=BRASS, sides=4)
m.rod((W - 0.11, CV + 0.17, 1.1), (W - 0.08, CV + 0.17, 1.1), 0.06, colour=BRASS, sides=10)
m.solid((W - 0.16, CV - 0.33, 0.95), (W, CV + 0.33, 2.32))
WIRE = ((W - 0.06, CV + 0.31, 2.32), (W - 0.06, CV + 0.31, 2.62), (W - 0.06, 4.27, 2.62), (W - 0.06, 4.27, 1.62),     # opens the valve
        (5.36, 4.55, 1.62))
for a, b in zip(WIRE, WIRE[1:]):
    m.rod(a, b, 0.012, colour=IRON, sides=6)
# The rule of the horn, framed, over the clockwork.
m.box((W - 0.025, CV - 0.29, 2.38), (W, CV + 0.29, 2.78), BOARDS, (60, 42, 30), skip='X')
upright(m, 'rule', (W - 0.028, CV, 2.58), '-u', 0.52, 0.34)

# Ear protectors on hooks, between the door and the clock.
m.box((W - 0.03, 2.22, 1.72), (W, 3.16, 1.8), BOARDS, (120, 88, 60), skip='X')
for v, tint in ((2.38, (200, 50, 40)), (2.69, (60, 62, 68)), (3.0, (224, 182, 44))):
    m.rod((W - 0.09, v, 1.76), (W - 0.02, v, 1.76), 0.012, colour=BRASS, sides=6)
    band = [(W - 0.07, v + 0.095 * math.cos(t), 1.66 + 0.1 * math.sin(t)) for t in np.linspace(0, math.pi, 7)]
    for q, r in zip(band, band[1:]):
        m.rod(q, r, 0.012, colour=(52, 52, 56), sides=5, caps=False)
    for s in (-1, 1):
        m.rod((W - 0.07, v + s * 0.06, 1.6), (W - 0.07, v + s * 0.125, 1.6), 0.068, colour=tint, sides=10)
m.make()

# The two flywheels turn. Each is a model of its own around its hub, without collision: the rail keeps people away.
wheel_set = sets.Set(p, 'wheel', L(0, 0, 0), TURN - 90, 3)
wm = sets.Mesh(wheel_set)
R = 0.62
ring = [(math.cos(t), math.sin(t)) for t in np.arange(19) * math.pi / 9]
for (y0, z0), (y1, z1) in zip(ring, ring[1:]):
    for side, nx in ((-0.05, -1), (0.05, 1)):
        wm.face([(side, y0 * R, z0 * R), (side, y1 * R, z1 * R), (side, y1 * (R - 0.1), z1 * (R - 0.1)), (side, y0 * (R - 0.1), z0 * (R - 0.1))],
                (nx, 0, 0), 'metalic_64', (66, 74, 72))
    n = (0, (y0 + y1) / 2, (z0 + z1) / 2)
    wm.face([(-0.05, y0 * R, z0 * R), (0.05, y0 * R, z0 * R), (0.05, y1 * R, z1 * R), (-0.05, y1 * R, z1 * R)], n, 'metalic_64', (176, 180, 182))
    wm.face([(-0.05, y0 * (R - 0.1), z0 * (R - 0.1)), (0.05, y0 * (R - 0.1), z0 * (R - 0.1)), (0.05, y1 * (R - 0.1), z1 * (R - 0.1)),
             (-0.05, y1 * (R - 0.1), z1 * (R - 0.1))], (0, -n[1], -n[2]), 'metalic_64', (66, 74, 72))
for t in np.arange(6) * math.pi / 3:
    y, z = math.cos(t), math.sin(t)
    wm.rod((0, y * 0.09, z * 0.09), (0, y * (R - 0.09), z * (R - 0.09)), 0.035, colour=RED, sides=6, caps=False)
wm.rod((-0.09, 0, 0), (0.09, 0, 0), 0.13, colour=RED, sides=12)
wm.rod((-0.11, 0, 0), (-0.09, 0, 0), 0.06, colour=BRASS, sides=10)
wheel = wm.part()
HOURS = (4, 9, 18, 23)      # the clockwork runs the engine in the morning and in the evening
for v in CRANK[1]:
    import copy
    turning = p.make([copy.deepcopy(wheel)], L(CRANK[0], v, CRANK[2]), col.Collision('new', 0), rows=F_ROWS)
    moving.turn(p, turning, 'x', 55, hours=HOURS)

# ------------------------------------------------------------------------------------------------------------- the horn outside
horn_set = sets.Set(p, 'horn', L(0, 0, 0), TURN - 90, 4)
hm = sets.Mesh(horn_set)
OUT_U = -WALL


def around_horn(u, v, z):
    return (u - OUT_U, v - HORN_V, z - 2.62)


hm.rod(around_horn(OUT_U - 0.02, HORN_V, 2.62), around_horn(OUT_U + 0.01, HORN_V, 2.62), 0.2, colour=IRON, sides=10)
hm.rod(around_horn(OUT_U, HORN_V, 2.62), around_horn(OUT_U - 0.45, HORN_V, 2.62), 0.1, colour=RED, sides=12)
hm.rod(around_horn(OUT_U - 0.4, HORN_V, 2.62), around_horn(OUT_U - 0.5, HORN_V, 2.62), 0.13, colour=BRASS, sides=12)
reach = [(0.45, 0.11), (0.85, 0.17), (1.15, 0.28), (1.34, 0.44), (1.42, 0.6)]
for (a, ra), (b, rb) in zip(reach, reach[1:]):
    hm.rod(around_horn(OUT_U - a, HORN_V, 2.62), around_horn(OUT_U - b, HORN_V, 2.62), ra, colour=RED, sides=14, caps=False, end_radius=rb, inside=True)
hm.rod(around_horn(OUT_U - 1.42, HORN_V, 2.62), around_horn(OUT_U - 1.46, HORN_V, 2.62), 0.6, colour=BRASS, sides=14, caps=False, inside=True,
       end_radius=0.625)      # starts on the edge of the red mouth
hm.face([around_horn(OUT_U - 0.85, HORN_V + 0.17 * math.cos(t), 2.62 + 0.17 * math.sin(t)) for t in np.arange(14) * math.pi / 7], (-1, 0, 0),
        'metalic_64', (30, 24, 22))
hm.rod(around_horn(OUT_U, HORN_V, 1.9), around_horn(OUT_U - 0.75, HORN_V, 2.5), 0.03, colour=IRON, sides=6)
horn = p.wall_sign([hm.part()], L(OUT_U, HORN_V, 2.62))
horn.rows = F_ROWS

# ------------------------------------------------------------------------------------------------------------- the log, the letter, the bed
things = frame_set('corner')
m = things.mesh
DESK = (1.05, 2.25)
m.box((DESK[0], 0, 0.71), (DESK[1], 0.66, 0.75), BOARDS, (140, 96, 60), solid=True)
for u in (DESK[0] + 0.04, DESK[1] - 0.1):
    for v in (0.04, 0.56):
        m.box((u, v, 0), (u + 0.06, v + 0.06, 0.71), BOARDS, (116, 80, 52))
m.box((DESK[0] + 0.05, 0.04, 0.58), (DESK[1] - 0.05, 0.6, 0.71), BOARDS, (128, 88, 56), skip='Z')
m.solid((DESK[0], 0, 0), (DESK[1], 0.6, 0.71))
lying(m, 'log', (1.62, 0.34, 0.778), 0.56, 0.35)
m.box((1.33, 0.155, 0.75), (1.91, 0.525, 0.774), 'metalic_64', (90, 40, 34), skip='z')
lying(m, 'draft1', (1.21, 0.33, 0.753), 0.17, 0.19, spin=14)
lying(m, 'draft2', (2.02, 0.42, 0.754), 0.17, 0.19, spin=-11)
lying(m, 'draft3', (2.1, 0.22, 0.756), 0.17, 0.19, spin=23)
m.rod((1.97, 0.55, 0.757), (2.13, 0.52, 0.757), 0.007, colour=(30, 30, 40), sides=5)
m.rod((1.18, 0.55, 0.75), (1.18, 0.55, 0.81), 0.035, colour=(36, 40, 60), sides=8)
# The wastebasket with more beginnings.
m.vessel((2.42, 0.3, 0.0), 0.3, 0.1, 0.13, 0.2, (150, 120, 80), (220, 214, 196), BOARDS, PLASTER)
for du, dv, r in ((-0.04, 0.02, 0.055), (0.05, -0.03, 0.05), (0.0, 0.05, 0.045)):
    m.rod((2.42 + du - 0.03, 0.3 + dv, 0.23), (2.42 + du + 0.04, 0.3 + dv + 0.02, 0.27), r, PLASTER, (228, 222, 204), sides=5)
m.rod((2.62, 0.45, 0.0), (2.66, 0.48, 0.07), 0.045, PLASTER, (228, 222, 204), sides=5)
# The letter of 1958, framed and yellow, over the desk, and the old logs on two boards.
m.box((1.44, 0, 1.095), (1.8, 0.02, 1.56), BOARDS, (70, 48, 32), skip='y')
upright(m, 'letter', (1.62, 0.023, 1.3275), '+v', 0.32, 0.43)
for z, first, count in ((1.6, 0, 12), (2.02, 3, 9)):
    m.box((DESK[0], 0, z - 0.035), (DESK[1], 0.26, z), BOARDS, (120, 84, 54))
    u = DESK[0] + 0.04
    for k in range(count):
        wide, tall = 0.075 + 0.01 * ((k * 5) % 3), 0.27 + 0.015 * ((k * 7) % 3)
        cell = (first + k) % 12
        x0_ = (cell * 41 + 1) / 1024
        uv = [(x0_, 1023 / 1024), (x0_ + 38 / 1024, 1023 / 1024), (x0_ + 38 / 1024, 985 / 1024), (x0_, 985 / 1024)]
        uv = [(uv[3][0], uv[3][1]), (uv[0][0], uv[0][1]), (uv[1][0], uv[1][1]), (uv[2][0], uv[2][1])]
        tint = ((92, 40, 34), (40, 62, 50), (44, 46, 70), (96, 66, 34))[(first + k) % 4]
        m.box((u, 0.03, z), (u + wide, 0.22, z + tall), 'metalic_64', tint, skip='Yz')
        m.face([(u + wide, 0.221, z), (u, 0.221, z), (u, 0.221, z + tall), (u + wide, 0.221, z + tall)], (0, 1, 0), 'ar_fhpapers', uv=uv, light=1.1)
        u += wide + 0.012
# Oil cans in a row on a board, with their long spouts.
m.box((2.72, 0, 1.2), (3.62, 0.22, 1.235), BOARDS, (120, 84, 54))
for k, tint in enumerate(((60, 96, 70), BRASS, (176, 56, 40), (150, 152, 156), BRASS, (60, 80, 120))):
    u = 2.82 + 0.14 * k
    tall = 0.13 + 0.02 * (k % 3)
    m.rod((u, 0.11, 1.235), (u, 0.11, 1.235 + tall), 0.052, colour=tint, sides=10)
    m.rod((u, 0.11, 1.235 + tall), (u, 0.11, 1.265 + tall), 0.052, colour=tint, sides=10, end_radius=0.018)
    m.rod((u, 0.11, 1.26 + tall), (u + 0.02, 0.2, 1.37 + tall), 0.007, colour=tint, sides=5)
# The bed, with the pillow that shuts out the horn.
BED = (3.75, 5.78, 0.04, 1.0)     # u from, u to, v from, v to
u0, u1, v0, v1 = BED
for u in (u0, u1 - 0.07):
    for v in (v0, v1 - 0.07):
        m.box((u, v, 0), (u + 0.07, v + 0.07, 0.62 if u == u0 else 1.56), BOARDS, (112, 76, 50))
m.box((u0, v0, 0.28), (u1, v1, 0.46), BOARDS, (124, 84, 54), solid=True)
m.box((u1 - 0.055, v0 + 0.06, 0.46), (u1 - 0.02, v1 - 0.06, 0.94), BOARDS, (124, 84, 54))
m.box((u0 + 0.02, v0 + 0.02, 0.46), (u1 - 0.06, v1 - 0.02, 0.6), PLASTER, (226, 220, 204))
m.box((u0 + 0.01, v0 + 0.01, 0.6), (u1 - 0.62, v1 - 0.0, 0.65), 'metalic_64', (110, 52, 48), skip='z')
m.box((u0 + 0.01, v1 - 0.005, 0.38), (u1 - 0.62, v1 + 0.012, 0.64), 'metalic_64', (110, 52, 48), skip='y')
m.box((u1 - 0.66, v0 + 0.02, 0.6), (u1 - 0.54, v1 - 0.02, 0.665), PLASTER, (236, 232, 220), skip='z')


def soft(low, high, colour, rise=0.0, steps=8):
    """A fat pillow between two corners, thick in the middle and thin at its seams. rise: how much higher its end at high u is."""
    (a0, b0, z0), (a1, b1, z1) = low, high

    def point(i, j, sign):
        x, y = i / steps * 2 - 1, j / steps * 2 - 1
        thick = ((1 - abs(x) ** 4) * (1 - abs(y) ** 4)) ** 0.45
        pinch = 1 - 0.07 * (1 - x * x) * y * y, 1 - 0.07 * (1 - y * y) * x * x
        u = (a0 + a1) / 2 + x * pinch[1] * (a1 - a0) / 2
        v = (b0 + b1) / 2 + y * pinch[0] * (b1 - b0) / 2
        return np.array((u, v, (z0 + z1) / 2 + rise * (x + 1) / 2 + sign * (0.02 + thick * (z1 - z0) / 2)))

    for sign, light in ((1, 1.06), (-1, 0.8)):
        for i in range(steps):
            for j in range(steps):
                q = [point(i, j, sign), point(i + 1, j, sign), point(i + 1, j + 1, sign), point(i, j + 1, sign)]
                n = np.cross(q[2] - q[0], q[3] - q[1])
                n = n / np.linalg.norm(n) * np.sign(n[2] * sign or 1)
                m.face(q, n, PLASTER, colour, light=light)
    for i in range(steps):       # the seam all around
        for p0, p1, n in (((i, 0), (i + 1, 0), (0, -1, 0)), ((i, steps), (i + 1, steps), (0, 1, 0)),
                          ((0, i), (0, i + 1), (-1, 0, 0)), ((steps, i), (steps, i + 1), (1, 0, 0))):
            m.face([point(*p0, -1), point(*p1, -1), point(*p1, 1), point(*p0, 1)], n, PLASTER, colour, light=0.9)
    return point


soft((u1 - 0.52, v0 + 0.08, 0.6), (u1 - 0.09, v1 - 0.08, 0.74), (232, 230, 222), steps=4)
roof = soft((u1 - 0.82, v0 - 0.03, 1.13), (u1 - 0.07, v1 + 0.04, 1.47), (240, 236, 226), rise=0.12)
TIE = (150, 52, 44)
for j in (2, 6):       # two straps around it, and cords to the posts
    for sign in (1, -1):
        for i in range(8):
            a, b = roof(i, j, sign) + (0, 0, sign * 0.008), roof(i + 1, j, sign) + (0, 0, sign * 0.008)
            m.face([a + (0, -0.03, 0), b + (0, -0.03, 0), b + (0, 0.03, 0), a + (0, 0.03, 0)], (0, 0, sign), PLASTER, TIE)
    post = v0 + 0.035 if j == 2 else v1 - 0.035
    end = roof(8, j, 1)
    for a, b in ((end, np.array((u1 - 0.04, post, 1.53))), (roof(2, j, 1), np.array((u1 - 0.06, post, 1.53)))):
        m.rod(a, b, 0.009, PLASTER, TIE, sides=5, caps=False)
    m.box((u1 - 0.085, post - 0.045, 1.49), (u1 + 0.015, post + 0.045, 1.54), PLASTER, TIE)
m.solid((u0, v0, 0), (u1, v1, 0.62))
m.solid((u1 - 0.8, v0, 1.15), (u1, v1, 1.58))       # the pillow overhead
# The one joke, an enamel sign over the bed.
upright(m, 'quiet', (4.75, 0.012, 1.62), '+v', 0.8, 0.25)

# The chess table at the window, with a game that goes by post.
T = (0.78, 5.2)
m.box((T[0] - 0.36, T[1] - 0.36, 0.70), (T[0] + 0.36, T[1] + 0.36, 0.74), BOARDS, (150, 104, 66), solid=True)
m.rod((T[0], T[1], 0.03), (T[0], T[1], 0.70), 0.05, BOARDS, (116, 80, 52))
m.box((T[0] - 0.24, T[1] - 0.24, 0), (T[0] + 0.24, T[1] + 0.24, 0.035), BOARDS, (116, 80, 52), solid=True)
BOARD = (T[0] - 0.06, T[1], 0.742)
lying(m, 'board', BOARD, 0.4, 0.4)
SQUARE = 0.4 * 28 / 240
for i, j, white, tall in ((0, 0, True, 0.05), (4, 0, True, 0.09), (5, 1, True, 0.04), (6, 1, True, 0.04), (3, 3, True, 0.06), (2, 4, True, 0.04),
                          (4, 7, False, 0.09), (7, 7, False, 0.05), (5, 6, False, 0.04), (6, 6, False, 0.04), (2, 5, False, 0.06), (3, 4, False, 0.04),
                          (5, 2, True, 0.07), (1, 6, False, 0.04)):
    q = (BOARD[0] + (i - 3.5) * SQUARE, BOARD[1] + (j - 3.5) * SQUARE, 0.743)
    tint = (236, 226, 200) if white else (48, 36, 30)
    m.rod(q, (q[0], q[1], q[2] + tall * 0.75), 0.017, PLASTER, tint, sides=6, caps=False, end_radius=0.009)
    m.rod((q[0], q[1], q[2] + tall * 0.7), (q[0], q[1], q[2] + tall), 0.012, PLASTER, tint, sides=6)
lying(m, 'postcard', (T[0] + 0.24, T[1] - 0.1, 0.743), 0.16, 0.1, spin=-95)
m.make()

stove = frame_set('stove')
m = stove.mesh
S = (0.4, 0.4)
for du, dv in ((-0.16, -0.16), (0.16, -0.16), (0.16, 0.16), (-0.16, 0.16)):
    m.rod((S[0] + du, S[1] + dv, 0.012), (S[0] + du * 0.8, S[1] + dv * 0.8, 0.14), 0.03, colour=(40, 40, 42), sides=6)
m.box((0.02, 0.02, 0), (0.76, 0.76, 0.012), 'metalic_64', (120, 118, 112))
m.rod((S[0], S[1], 0.13), (S[0], S[1], 0.68), 0.22, colour=(48, 46, 46), sides=12)
m.rod((S[0], S[1], 0.68), (S[0], S[1], 0.72), 0.27, colour=(70, 68, 68), sides=12)
m.box((S[0] + 0.2, S[1] - 0.08, 0.28), (S[0] + 0.232, S[1] + 0.08, 0.46), 'metalic_64', (255, 130, 50), light=1.3)
PIPE = (S[0] - 0.12, S[1] - 0.12)
m.rod((*PIPE, 0.72), (*PIPE, H), 0.065, colour=(56, 54, 54), sides=8, caps=False)
m.box((PIPE[0] - 0.17, PIPE[1] - 0.17, H - 0.02), (PIPE[0] + 0.17, PIPE[1] + 0.17, H), 'metalic_64', (120, 118, 112))
m.rod((*PIPE, H - 0.06), (*PIPE, H - 0.02), 0.11, colour=(90, 88, 86), sides=8)
# The kettle.
k = (S[0] + 0.07, S[1] + 0.06, 0.72)
m.rod(k, (k[0], k[1], 0.85), 0.1, colour=(60, 100, 130), sides=10)
m.rod((k[0], k[1], 0.85), (k[0], k[1], 0.9), 0.1, colour=(60, 100, 130), sides=10, end_radius=0.04)
m.rod((k[0] + 0.08, k[1], 0.79), (k[0] + 0.17, k[1], 0.89), 0.018, colour=(60, 100, 130), sides=6)
for a, b in (((-0.07, 0.87), (-0.05, 0.96)), ((-0.05, 0.96), (0.05, 0.96)), ((0.05, 0.96), (0.07, 0.87))):
    m.rod((k[0] + a[0], k[1], a[1]), (k[0] + b[0], k[1], b[1]), 0.01, colour=(30, 30, 32), sides=5, caps=False)
m.solid((0.02, 0.02, 0), (S[0] + 0.27, S[1] + 0.27, 0.72))


def sheet(m, points, colour, texture=PLASTER, light=1.0):
    """A thin thing that one sees from both sides: its four corners in turn."""
    q = np.array(points, float)
    n = np.cross(q[1] - q[0], q[2] - q[0])
    n /= np.linalg.norm(n)
    m.face(q, n, texture, colour, light=light)
    m.face(q[::-1], -n, texture, colour, light=light * 0.85)


# Wet towels dry on a line across the corner.
LINE = (np.array((0.02, 0.76, 1.78)), np.array((0.98, 0.02, 1.78)))
m.rod(LINE[0], LINE[1], 0.006, colour=(70, 60, 50), sides=4, caps=False)
for at, long, tint, stripe in ((0.3, 0.52, (222, 214, 196), (170, 60, 50)), (0.68, 0.44, (120, 150, 170), (230, 226, 214))):
    step = LINE[1] - LINE[0]
    out = np.array((step[1], -step[0], 0.0)) / np.linalg.norm(step) * 0.022
    out *= -1 if out.sum() < 0 else 1
    edge = [LINE[0] + step * (at - 0.11 + 0.055 * i) + out * (i % 2) for i in range(5)]
    for i, (a, b) in enumerate(zip(edge, edge[1:])):
        shade = 1.08 if i % 2 else 0.86
        sag = (0.0, 0.015, 0.03, 0.01, 0.025)
        for z0, z1, c, more in ((0.0, long - 0.14, tint, 0), (long - 0.14, long - 0.09, stripe, 0), (long - 0.09, long, tint, 1)):
            down0, down1 = np.array((0, 0, z0)), np.array((0, 0, z1))
            low_a, low_b = down1 + (0, 0, sag[i] * more), down1 + (0, 0, sag[i + 1] * more)
            sheet(m, (a - low_a, b - low_b, b - down0, a - down0), c, light=shade)
        sheet(m, (a - out - (0, 0, 0.14), b - out - (0, 0, 0.14), b, a), tint, light=shade)      # the end behind the line

# A chart of the sound on the north wall.
m.box((0.62, D - 0.025, 1.22), (1.66, D, 2.14), BOARDS, (70, 48, 32), skip='Y')
m.face([(0.65, D - 0.027, 1.25), (1.63, D - 0.027, 1.25), (1.63, D - 0.027, 2.11), (0.65, D - 0.027, 2.11)], (0, -1, 0), 'ar_fhchart', fit=True,
       light=1.1)
m.make()

walls = frame_set('walls')
m = walls.mesh
WALLS = 'ar_fhwall'
# A rug where the middle of the room is free.
q = [(1.25, 2.55, 0.008), (3.35, 2.55, 0.008), (3.35, 4.35, 0.008), (1.25, 4.35, 0.008)]
x0_, y0_, x1_, y1_ = BOXES['rug']
m.face(q, (0, 0, 1), WALLS, uv=[((x0_ + 1) / 1024, (y1_ - 1) / 1024), ((x1_ - 1) / 1024, (y1_ - 1) / 1024),
                                 ((x1_ - 1) / 1024, (y0_ + 1) / 1024), ((x0_ + 1) / 1024, (y0_ + 1) / 1024)], light=1.0)
# The six keepers.
for i in range(6):
    u = 4.05 - 0.29 * i      # the first keeper on the left
    m.box((u - 0.13, 0.0, 1.62), (u + 0.13, 0.018, 1.99), BOARDS, (70, 48, 32), skip='y')
    upright(m, 'keeper%d' % i, (u, 0.02, 1.805), '+v', 0.23, 0.33, texture=WALLS)
# The fog days of each year, one long pencil line around the walls.
rng = np.random.default_rng(1911)
year, days = 0, 0.5
for axis, at, side, start, end, count in ((1, 0.0, 1, 0.15, 5.7, 40), (0, W, -1, 0.12, 3.05, 21), (0, 0.0, 1, 2.55, 4.3, 10),
                                          (1, D, -1, 0.2, 2.15, 11)):
    points = []
    for along in np.linspace(start, end, count):
        days = float(np.clip(days + rng.uniform(-0.34, 0.34), 0.05, 0.95))
        q = np.zeros(3)
        q[axis], q[1 - axis], q[2] = at + side * 0.005, along, 2.38 + 0.26 * days
        points.append(q)
    normal = np.zeros(3)
    normal[axis] = side
    for a, b in zip(points, points[1:]):
        across = np.cross(b - a, normal)
        across *= 0.008 / np.linalg.norm(across)
        m.face([a - across, b - across, b + across, a + across], normal, PLASTER, (66, 68, 78), light=0.9)
    q = np.array(points[0])
    q[2] = 2.355
    r = np.array(points[-1])
    r[2] = 2.355
    m.face([q, r, r + (0, 0, 0.005), q + (0, 0, 0.005)], normal, PLASTER, (150, 146, 138))
for name, centre, facing in (('1911', (0.25, 0.006, 2.3), '+v'), ('1951', (W - 0.006, 0.3, 2.3), '-u'), ('1971', (0.006, 2.7, 2.3), '+u'),
                             ('1982', (0.35, D - 0.006, 2.3), '-v'), ('1992', (2.05, D - 0.006, 2.3), '-v')):
    upright(m, name, centre, facing, 0.2, 0.087, texture=WALLS)
upright(m, 'caption', (3.3, 0.006, 2.8), '+v', 0.9, 0.11, texture=WALLS)
# Old horns and whistles on a shelf.
m.box((W - 0.24, 0.1, 1.6), (W, 1.08, 1.63), BOARDS, (120, 84, 54))
for v in (0.18, 1.0):
    m.box((W - 0.18, v - 0.015, 1.46), (W, v + 0.015, 1.6), BOARDS, (100, 68, 44))
for v, long, mouth, tint in ((0.25, 0.34, 0.1, BRASS), (0.52, 0.26, 0.08, (150, 110, 60)), (0.73, 0.2, 0.06, (168, 70, 50))):
    a, b = np.array((W - 0.02, v, 1.65)), np.array((W - 0.02 - long, v, 1.63 + mouth))
    m.rod(a, a + (b - a) * 0.55, 0.014, colour=tint, sides=8, end_radius=0.028)
    m.rod(a + (b - a) * 0.55, b, 0.028, colour=tint, sides=10, end_radius=mouth, caps=False, inside=True)
for v, tall in ((0.9, 0.16), (1.01, 0.11)):
    m.rod((W - 0.11, v, 1.63), (W - 0.11, v, 1.66), 0.02, colour=BRASS, sides=8)
    m.rod((W - 0.11, v, 1.66), (W - 0.11, v, 1.66 + tall), 0.038, colour=BRASS, sides=10)
    m.box((W - 0.152, v - 0.022, 1.68), (W - 0.147, v + 0.022, 1.695), PLASTER, (40, 30, 20))
    m.rod((W - 0.11, v, 1.675), (W - 0.2, v, 1.65), 0.006, colour=IRON, sides=4)
    m.rod((W - 0.11, v, 1.66 + tall), (W - 0.11, v, 1.69 + tall), 0.038, colour=BRASS, sides=10, end_radius=0.008)
# Tools on a board over the engine.
m.box((W - 0.03, 4.55, 2.4), (W, 6.1, 2.92), BOARDS, (92, 64, 44), skip='X')
STEEL_GREY = (184, 188, 192)
x = W - 0.042
for i, long in enumerate((0.4, 0.35, 0.3, 0.25, 0.2)):
    v = 4.68 + 0.13 * i
    m.rod((x, v, 2.86), (x, v, 2.86 - long), 0.012 - i * 0.001, colour=STEEL_GREY, sides=6)
    for z, r in ((2.87, 0.034 - i * 0.003), (2.85 - long, 0.028 - i * 0.002)):
        m.rod((x - 0.008, v, z), (x + 0.006, v, z), r, colour=STEEL_GREY, sides=8)
m.rod((x, 5.45, 2.84), (x, 5.45, 2.48), 0.018, BOARDS, (186, 136, 82), sides=8)       # hammer
m.box((x - 0.022, 5.37, 2.81), (x + 0.012, 5.54, 2.87), 'metalic_64', (90, 94, 98))
m.rod((x, 5.68, 2.5), (x, 5.68, 2.76), 0.024, colour=(176, 56, 40), sides=8)            # pipe wrench
m.box((x - 0.016, 5.64, 2.76), (x + 0.012, 5.73, 2.86), 'metalic_64', STEEL_GREY)
m.box((x - 0.016, 5.69, 2.84), (x + 0.012, 5.8, 2.88), 'metalic_64', STEEL_GREY)
m.rod((x - 0.03, 5.95, 2.8), (x - 0.03, 5.95, 2.66), 0.085, colour=STEEL_GREY, sides=10, end_radius=0.018, caps=False, inside=True)
m.rod((x - 0.03, 5.95, 2.66), (x - 0.03, 5.95, 2.52), 0.018, colour=STEEL_GREY, sides=6)
# A coat and a sou'wester on their hooks.
OIL, OIL_DARK = (214, 172, 48), (176, 138, 36)
for v, z in ((2.78, 1.68), (2.78, 2.02)):
    m.rod((0.0, v, z), (0.09, v, z), 0.012, colour=BRASS, sides=6)
def slab(outline, near, far, colour):
    """A flat thing on the west wall: its outline as (v, z), from u=near to u=far."""
    front = [(far, v, z) for v, z in outline]
    m.face(front, (1, 0, 0), PLASTER, colour)
    for (v0, z0), (v1, z1) in zip(outline, outline[1:] + outline[:1]):
        m.face([(near, v0, z0), (near, v1, z1), (far, v1, z1), (far, v0, z0)], (0, z1 - z0, v0 - v1), PLASTER, colour, light=0.8)
slab([(2.6, 0.86), (2.96, 0.86), (2.9, 1.5), (2.85, 1.66), (2.71, 1.66), (2.66, 1.5)], 0.01, 0.11, OIL)
m.rod((0.08, 2.67, 1.56), (0.09, 2.55, 1.08), 0.055, PLASTER, OIL_DARK, sides=8)
m.rod((0.08, 2.89, 1.56), (0.09, 3.01, 1.08), 0.055, PLASTER, OIL_DARK, sides=8)
m.box((0.11, 2.774, 0.88), (0.114, 2.786, 1.6), PLASTER, (120, 92, 30))
for z in (1.02, 1.2, 1.38):
    m.rod((0.11, 2.81, z), (0.125, 2.81, z), 0.014, PLASTER, (50, 40, 26), sides=6)
slab([(2.54, 1.80), (3.02, 1.80), (2.93, 1.875), (2.63, 1.875)], 0.01, 0.17, OIL_DARK)       # the brim of the sou'wester
slab([(2.65, 1.875), (2.91, 1.875), (2.89, 1.95), (2.83, 2.01), (2.73, 2.01), (2.67, 1.95)], 0.01, 0.13, OIL)
slab([(2.66, 1.66), (2.71, 1.70), (2.78, 1.62)], 0.11, 0.125, OIL_DARK)                      # the collar of the coat
slab([(2.90, 1.66), (2.78, 1.62), (2.85, 1.70)], 0.11, 0.125, OIL_DARK)
# A barometer between the hand horn and the window.
m.box((0.0, 4.08, 1.33), (0.025, 4.34, 1.85), BOARDS, (80, 54, 36), skip='x')
ring = [(0.055, 4.21 + 0.115 * math.cos(t), 1.66 + 0.115 * math.sin(t)) for t in np.arange(12) * math.pi / 6]
for a, b in zip(ring, ring[1:] + ring[:1]):
    m.face([a, b, (0.025, b[1], b[2]), (0.025, a[1], a[2])], (0, (a[1] + b[1]) / 2 - 4.21, (a[2] + b[2]) / 2 - 1.66), 'metalic_64', BRASS)
x0_, y0_, x1_, y1_ = BOXES['baro']
m.face(ring, (1, 0, 0), WALLS, uv=[(((x0_ + x1_) / 2 + (v - 4.21) / 0.115 * 95) / 1024, ((y0_ + y1_) / 2 - (z - 1.66) / 0.115 * 95) / 1024)
                                     for _, v, z in ring], light=1.15)
m.rod((0.03, 4.21, 1.36), (0.03, 4.21, 1.5), 0.014, colour=(200, 210, 214), sides=6)
# Two coffee mugs and a lamp on the desk.
for u, v, tint in ((1.3, 0.55, (226, 222, 210)), (2.19, 0.57, (70, 110, 130))):
    m.vessel((u, v, 0.75), 0.1, 0.036, 0.042, 0.082, tint, (80, 50, 30), PLASTER)
    for a, b in (((0.04, 0.078), (0.065, 0.07)), ((0.065, 0.07), (0.065, 0.035)), ((0.065, 0.035), (0.038, 0.028))):
        m.rod((u + a[0], v, 0.75 + a[1]), (u + b[0], v, 0.75 + b[1]), 0.007, PLASTER, tint, sides=5)
LAMP = (1.16, 0.12)
m.rod((*LAMP, 0.75), (*LAMP, 0.775), 0.07, colour=BRASS, sides=10)
m.rod((*LAMP, 0.775), (*LAMP, 1.02), 0.011, colour=BRASS, sides=6)
m.rod((*LAMP, 1.11), (*LAMP, 1.0), 0.045, colour=(60, 130, 90), sides=12, end_radius=0.11, caps=False, inside=True)
m.rod((*LAMP, 1.11), (*LAMP, 1.12), 0.045, colour=BRASS, sides=12)
m.rod((*LAMP, 1.0), (*LAMP, 1.06), 0.03, PLASTER, (255, 240, 180), sides=8)
# The ear trumpet of the friend hangs on the rocking chair, the slate of the two lies on a stool beside it.
bend = ((1.55, 2.79, 0.83), (1.52, 2.76, 0.87), (1.52, 2.73, 0.84), (1.515, 2.72, 0.76))
m.rod((1.53, 2.82, 0.95), bend[1], 0.005, colour=(70, 40, 30), sides=4)
for a, b in zip(bend, bend[1:]):
    m.rod(a, b, 0.012, colour=BRASS, sides=8)
m.rod(bend[0], (1.565, 2.805, 0.815), 0.018, PLASTER, (232, 224, 196), sides=8)
m.rod((1.515, 2.72, 0.76), (1.48, 2.67, 0.63), 0.014, colour=BRASS, sides=12, end_radius=0.075, caps=False, inside=True)
STOOL = (1.32, 3.64)
m.box((STOOL[0] - 0.19, STOOL[1] - 0.19, 0.46), (STOOL[0] + 0.19, STOOL[1] + 0.19, 0.5), BOARDS, (150, 104, 66))
for du, dv in ((-0.14, -0.14), (0.14, -0.14), (0.14, 0.14), (-0.14, 0.14)):
    m.rod((STOOL[0] + du * 1.15, STOOL[1] + dv * 1.15, 0), (STOOL[0] + du, STOOL[1] + dv, 0.46), 0.022, BOARDS, (116, 80, 52), sides=6)
m.solid((STOOL[0] - 0.19, STOOL[1] - 0.19, 0), (STOOL[0] + 0.19, STOOL[1] + 0.19, 0.5))
lying(m, 'slate', (STOOL[0] - 0.01, STOOL[1], 0.504), 0.36, 0.274, spin=-90, texture=WALLS)
m.rod((1.47, 3.72, 0.508), (1.44, 3.8, 0.508), 0.008, PLASTER, (240, 240, 236), sides=6)
m.make()

# Outside: what is in the house, on the wall beside the front door, and a stone strip over the foot of the painted gate.
front = sets.Set(p, 'front', L(0, 0, 0), TURN - 90, 5)
fm = sets.Mesh(front)
FACADE = 6.563
x0_, y0_, x1_, y1_ = BOXES['front']
fm.box((FACADE - FRONT + 0.004, 2.66, 1.24), (FACADE - FRONT + 0.016, 3.38, 1.72), PLASTER, (222, 216, 200), skip='x')
fm.face([(FACADE - FRONT + 0.019, v, z) for v, z in ((2.68, 1.26), (3.36, 1.26), (3.36, 1.70), (2.68, 1.70))], (1, 0, 0), 'ar_fhwall',
        uv=[((x0_ + 1) / 1024, (y1_ - 1) / 1024), ((x1_ - 1) / 1024, (y1_ - 1) / 1024), ((x1_ - 1) / 1024, (y0_ + 1) / 1024),
            ((x0_ + 1) / 1024, (y0_ + 1) / 1024)], light=1.1)
signs = p.wall_sign([fm.part()], L(FRONT, 0, 0))
signs.rows = F_ROWS
fm = sets.Mesh(front)
for v0, v1 in ((RECESS[0] + 0.01, DOOR_HOLE[0] - 0.035), (DOOR_HOLE[1] + 0.035, RECESS[1] - 0.01)):
    fm.box((-0.004, v0, -0.14), (0.045, v1, 0.32), PLASTER, (120, 114, 104), skip='x')
    fm.box((-0.004, v0, 0.32), (0.06, v1, 0.36), PLASTER, (150, 144, 132), skip='x')
fm.box((-0.004, DOOR_HOLE[0] - 0.035, -0.14), (0.07, DOOR_HOLE[1] + 0.035, -0.004), PLASTER, (150, 144, 132), skip='x')
foot = p.wall_sign([fm.part()], L(FRONT, 0, 0))
foot.rows = F_ROWS

# Three wooden chairs of our own, so that people can walk in to their seats past the table. Only the back is solid.
CHAIRS = {'desk': ((1.62, 1.05), (0, -1)), 'north': ((T[0], T[1] + 0.73), (0, -1)), 'south': ((T[0], T[1] - 0.73), (0, 1))}
chairs = frame_set('chairs', 2)
m = chairs.mesh
for (u, v), (fu, fv) in CHAIRS.values():
    def at(side, ahead, z):
        return (u + fu * ahead + fv * side, v + fv * ahead - fu * side, z)

    def part(low, high, colour):
        q = np.array((at(*low), at(*high)))
        m.box(q.min(0), q.max(0), BOARDS, colour)

    for side in (-0.2, 0.16):
        part((side, 0.15, 0), (side + 0.04, 0.19, 0.44), (116, 80, 52))
        part((side, -0.2, 0), (side + 0.04, -0.16, 0.95), (116, 80, 52))
    part((-0.21, -0.19, 0.43), (0.21, 0.21, 0.47), (156, 108, 68))
    part((-0.17, -0.195, 0.78), (0.17, -0.165, 0.93), (156, 108, 68))
    part((-0.17, -0.19, 0.62), (0.17, -0.17, 0.68), (156, 108, 68))
    q = np.array((at(-0.2, -0.2, 0.3), at(0.2, -0.17, 0.95)))
    m.solid(q.min(0), q.max(0))
m.make()

seat = frame_set('seats', 2)
ROCKER = (1.75, 3.05)
thing = seat.game(2096, *ROCKER, spin=105)
seat.solid_game(thing, *ROCKER)
seat.mesh.make()

lamps = sets.ceiling_lamps(p, L(2.75, 3.0, 0), TURN - 90, H - 0.13, rows=2, columns=1, spacing=(1.0, 3.0), style='shade',
                           colour=(120, 150, 130), seed=6)

# ------------------------------------------------------------------------------------------------------------- people
GROUND_STREET = -0.85
h = life.Home(p)
for name, u, v, z in (('street', 14.0, FRONT_V, GROUND_STREET), ('step', 7.2, FRONT_V, -0.1), ('hall', 4.6, FRONT_V, 0),
                      ('middle', 3.55, 2.3, 0), ('deskside', 2.05, 0.85, 0), ('door', 1.45, FRONT_V, 0), ('engine', 3.5, 4.6, 0),
                      ('north', 1.9, 5.6, 0), ('by_north', 1.3, 5.95, 0), ('by_south', 0.85, 4.6, 0), ('rock', 2.35, 3.25, 0), ('by_chess', 1.75, 4.6, 0),
                      ('bedside', 4.5, 1.6, 0)):
    h.point(name, *L(u, v, z))
h.link('street', 'step', 'hall', 'middle', 'engine', 'north', 'by_north')
h.link('hall', 'bedside')
h.link('middle', 'deskside')
h.link('middle', 'rock')
h.link('north', 'by_chess', 'by_south')
h.link('middle', 'door')
FLOOR_L = float(ORIGIN[2])


def spot(name, point, u, v, look, action, up=0.0):
    direction = (np.array((*look, 0.0)) @ sets.turn(TURN))[:2]
    at = L(u, v, 0)
    h.spot(name, point, (at[0], at[1]), tuple(direction), action, FLOOR_L, up=up)


spot('log', 'deskside', *CHAIRS['desk'][0], (0, -1), 'at_table', up=0.1)
spot('chess_north', 'by_north', *CHAIRS['north'][0], (0, -1), 'at_table', up=0.1)
spot('chess_south', 'by_south', *CHAIRS['south'][0], (0, 1), 'at_table', up=0.1)
spot('rocker', 'rock', *ROCKER, (math.cos(math.radians(15)), math.sin(math.radians(15))), 'sit', up=0.08)
spot('gauges', 'engine', 3.8, 5.0, (1, 0), 'look')
spot('sea', 'door', 1.45, FRONT_V, (-1, 0), 'stand')
spot('bed', 'bedside', 4.75, 0.55, (0, 1), 'sleep_right', up=-0.06)
for x, y in ((-2894.0, 1096.0), (-2896.5, 1122.5)):
    q = p.building.local((x, y, 24.9))
    h.away(*q)
h.person(44, 'man', {0: 'gauges', 2: 'log', 5: 'gauges', 9: 'bed', 14: 'log', 16: 'chess_south', 19: 'gauges', 22: 'log'})
h.person(95, 'man', {0: 'out', 10: 'rocker', 13: 'sea', 16: 'chess_north', 19: 'rocker', 23: 'out'})

# ------------------------------------------------------------------------------------------------------------- zone, checks, pictures
corners = np.array([world(u, v) for u in (0, W) for v in (0, D)])
p.ini = '[Indoor.FogHornSF]\nBox=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f\nSky=4\nWindows=1\n' % (
    *corners[:, :2].min(0), corners[0, 2] - 0.6, *corners[:, :2].max(0), corners[0, 2] + H + 0.3)

p.street = world(8.5, FRONT_V, 0.9)
GOALS = {'inside the door': (4.9, FRONT_V), 'the desk': (2.7, 1.2), 'the back door': (0.7, FRONT_V), 'the bed': (4.6, 1.45),
         'the chess table': (1.6, 4.6), 'the engine': (3.7, 4.9), 'the tanks': (3.0, 5.7), 'the clockwork': (5.0, 3.4),
         'the garden': (-1.6, FRONT_V)}
p.goals = {name: world(u, v, 0.5) for name, (u, v) in GOALS.items()}
EYES = [world(u, v, 1.65) for u, v in ((5.2, FRONT_V), (3.0, 1.6), (0.7, 1.6), (1.6, 2.6), (3.6, 3.0), (3.4, 5.0), (1.7, 4.3), (1.7, 6.1),
                                       (4.8, 3.0))]


def views(folder):
    shown = p.things()
    tex = {'ar_fhpapers': 1024, 'ar_fhwall': 1024, 'ar_fhchart': 512, None: 256}

    def eye(e, t, size=(1600, 1000), fov=75, **kw):
        kw.setdefault('textures', tex)
        return scene.picture(shown, world(*e), world(*t), size, fov, **kw)

    shots = {'from_door': eye((5.6, FRONT_V, 1.65), (1.5, 4.0, 1.1), fov=95),
             'engine': eye((1.3, 2.6, 1.75), (5.4, 5.0, 1.0), fov=75),
             'tanks': eye((2.0, 2.6, 1.8), (3.0, 6.9, 1.3), fov=75),
             'clock': eye((2.8, 2.4, 1.65), (5.84, 3.2, 1.7), fov=65),
             'desk': eye((2.3, 2.6, 1.65), (1.6, 0.0, 1.15), fov=65),
             'letter': eye((1.65, 1.15, 1.5), (1.65, 0.0, 1.05), fov=70),
             'bed': eye((3.0, 2.8, 1.8), (4.8, 0.2, 0.85), fov=70),
             'window': eye((3.2, 3.2, 1.75), (0.0, 4.9, 0.95), fov=75),
             'chess': eye((1.9, 4.3, 1.6), (0.6, 5.3, 0.7), fov=65),
             'chain': eye((2.5, 2.3, 1.65), (0.2, 3.9, 1.5), fov=65),
             'back': eye((4.4, 3.0, 1.7), (0.0, 1.6, 1.2), fov=80),
             'door': eye((1.0, 2.6, 1.75), (5.84, 1.8, 1.1), fov=75),
             'street': eye((13.0, 1.6, 1.0), (5.0, 2.6, 1.3), fov=65),
             'street_close': eye((8.6, 0.6, 1.5), (5.9, 1.8, 1.1), fov=70),
             'garden': eye((-7.0, 0.2, 1.9), (0.0, 3.6, 1.8), fov=70),
             'horn': eye((-3.6, 5.6, 1.7), (-0.6, 3.3, 2.3), fov=60),
             'sea': eye((-14.0, 8.0, 6.0), (0.0, 3.5, 2.0), fov=55),
             'stove': eye((2.2, 2.3, 1.7), (0.2, 0.2, 1.0), fov=70),
            'keepers': eye((3.3, 2.2, 1.75), (3.3, 0.0, 1.85), fov=65),
            'pillow': eye((3.4, 2.2, 1.6), (5.4, 0.45, 1.15), fov=60),
            'horns': eye((3.9, 1.3, 1.8), (5.84, 0.55, 1.75), fov=60),
            'tools': eye((3.2, 4.4, 1.8), (5.84, 5.4, 2.45), fov=65),
            'coat': eye((1.9, 3.3, 1.65), (0.0, 3.3, 1.45), fov=75),
            'rocker': eye((2.3, 1.8, 1.6), (1.4, 3.3, 0.6), fov=60),
            'slate': eye((1.75, 3.64, 1.25), (1.25, 3.64, 0.5), fov=55),
            'lamp': eye((2.1, 1.35, 1.35), (1.55, 0.2, 0.85), fov=60),
            'sign': eye((8.3, 2.6, 1.5), (6.0, 2.3, 0.8), fov=65),
            'night': eye((4.6, 2.2, 2.2), (1.2, 5.0, 0.8), fov=90)}
    top = dict(fov=42, up=(0, 1, 0), cut=world(0, 0, 2.5)[2])
    shots['plan'] = scene.picture(shown, world(W / 2, D / 2 - 0.01, 12.5), world(W / 2, D / 2, 0), (1400, 1400), swings=p, textures=tex, **top)
    for name, shot in shots.items():
        shot.save(os.path.join(folder, name + '.png'))
    progress = Image.new('RGB', (1600, 900))
    for name, at in (('from_door', (0, 0)), ('engine', (800, 0)), ('window', (0, 450)), ('garden', (800, 450))):
        progress.paste(shots[name].resize((800, 500)).crop((0, 25, 800, 475)), at)
    progress.save(os.path.join(folder, 'progress.png'))


if __name__ == '__main__':
    for t in p.things():
        for part in t.parts:
            for material in part.materials:
                if material['texture']:
                    txd.image(t.archive, material['texture'])
    views(p.save())
    problems = sets.clashes(p) + p.check(EYES)
    print('\n'.join(problems) or 'every check passed')
    for name, s in h.spots.items():
        print('spot %-12s %s heading %.0f %s' % (name, np.round(s['at'], 2).tolist(), s['heading'], s['action']))
    for name, q in h.points.items():
        print('point %-10s %s' % (name, np.round(q, 2).tolist()))
    print('doors: front %s, back %s' % (np.round(front_door.position, 2).tolist(), np.round(back_door.position, 2).tolist()))
