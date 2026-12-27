"""The club room of the model railroaders of Bone County, in one rented unit of the storage row in the freight depot of Las
Venturas (model hseing05_lvs, west side, third unit from the south end of the north half). The roller door stays shut: the
club uses the man door beside it. Inside is a large layout with four trains that run, a workbench, shelves of rolling stock, a
coffee corner and a sofa.

All positions are (u, v, h): u metres into the room from the door wall, v metres to the right of someone who comes in, h metres
above the floor."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import dff
import life
import looks
import moving
import music
import pictures
import scene
import sets
import swings
import txd
from place import Place

p = Place('RailClubLV', 'hseing05_lvs', (1418, 1152), 19400)
B = p.building
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'RailClubLV')

WALL_X = -12.03                       # the painted wall of the building, in its frame
X0, Y0, F = -11.91, -0.15, -3.66      # the inner face of our door wall, of our left wall, and the floor
D, W, H = 6.4, 7.75, 3.1              # depth, width and height of the room
GROUND = -3.73
PAINTED_V, PAINTED_TOP = (0.58, 1.86), -0.94      # the painted man door of the building
ROLLER_V = (2.46, 6.79)
DOOR_V = (0.775, 1.665)
TRANSOM = (2.20, 2.66)
LAYOUT = (3.4, 4.9)                   # the middle of the layout
TOP = 0.90                            # the height of its top
STOOL = 2.75                          # the stool of the man at the controls


def L(u, v, h=0.0):
    return (X0 + u, Y0 - v, F + h)


def W_(u, v, h=0.0):
    return p.world(L(u, v, h))[0]


# ------------------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def paint(colour, size=(128, 128), grain=8, draw=None, seed=1):
    image = Image.new('RGB', size, colour)
    if draw:
        draw(ImageDraw.Draw(image))
    noise = np.random.default_rng(seed).normal(0, grain, (size[1], size[0], 1))
    return Image.fromarray(np.clip(np.asarray(image) + noise, 0, 255).astype(np.uint8))


def centred(d, width, y, text, size, fill, name='arialbd'):
    w = d.textlength(text, font=font(size, name))
    assert w <= width * 0.9, 'the text does not fit: ' + text
    d.text(((width - w) / 2, y), text, font=font(size, name), fill=fill)


def lines(image, rows, name='segoepr', ink=(30, 36, 92), x=12):
    d = ImageDraw.Draw(image)
    for text, y, size in rows:
        assert x + d.textlength(text, font=font(size, name)) <= image.width * 0.95, 'the text does not fit: ' + text
        d.text((x, y), text, font=font(size, name), fill=ink)
    return image


def club_board():
    image = paint((60, 82, 58), (512, 64), 5)
    d = ImageDraw.Draw(image)
    d.rectangle((3, 3, 508, 60), outline=(214, 196, 130), width=3)
    centred(d, 512, 15, 'BONE COUNTY MODEL RAILROADERS', 22, (236, 224, 180), 'georgiab')
    return image


def door_sign():
    image = paint((228, 222, 204), (256, 128), 6)
    d = ImageDraw.Draw(image)
    d.rectangle((3, 3, 252, 124), outline=(60, 82, 58), width=4)
    centred(d, 256, 10, 'BONE COUNTY', 27, (50, 68, 48), 'georgiab')
    centred(d, 256, 46, 'MODEL RAILROADERS', 17, (50, 68, 48), 'georgiab')
    centred(d, 256, 78, 'UNIT 5  -  FRIDAYS 6 PM', 17, (130, 40, 30))
    centred(d, 256, 100, 'VISITORS WELCOME', 14, (40, 40, 40))
    return image


def christmas():
    image = paint((236, 230, 212), (256, 384), 4)
    d = ImageDraw.Draw(image)
    d.rectangle((0, 0, 255, 70), fill=(130, 40, 30))
    centred(d, 256, 8, 'CHRISTMAS', 33, (240, 232, 200), 'georgiab')
    centred(d, 256, 44, 'OPEN RUNNING', 22, (240, 232, 200), 'georgiab')
    for text, y, size in (('SATURDAY', 92, 28), ('DECEMBER 19', 128, 30), ('10 AM - 4 PM', 174, 24), ('Kids drive the trains', 214, 20),
                          ('Coffee & cake', 244, 20)):
        centred(d, 256, y, text, size, (40, 36, 32))
    for text, y in (('THANK YOU ALL!', 292), ('$41 for heating', 328)):
        centred(d, 256, y, text, 25, (30, 36, 120), 'segoeprb')
    return image


def rota():
    image = paint((232, 228, 214), (256, 320), 4)
    d = ImageDraw.Draw(image)
    centred(d, 256, 10, 'FRIDAY RUNNING', 24, (30, 30, 30))
    for i, (job, name) in enumerate((('Signals', 'Walt'), ('Yard', 'Harold'), ('Freight', 'June'), ('Coffee', 'Harold'), ('Sweeping', ''))):
        y = 56 + 42 * i
        d.line((12, y + 32, 244, y + 32), fill=(120, 120, 120))
        d.text((16, y + 6), job, font=font(19, 'arial'), fill=(30, 30, 30))
        if name:
            d.text((138, y), name, font=font(22, 'segoepr'), fill=(30, 36, 110))
    d.line((136, 240, 210, 234), fill=(170, 30, 30), width=3)
    d.text((138, 266), 'WALT!!', font=font(22, 'segoeprb'), fill=(170, 30, 30))
    return image


def joke():
    image = paint((236, 224, 130), (256, 192), 4)
    return lines(image, (('Whoever ran the 3:10', 14, 18), ('into the water tower:', 52, 18), ('that was NOT a', 96, 18), ('"load test".', 134, 18)))


def wanted():
    image = paint((228, 232, 236), (256, 192), 4)
    return lines(image, (('WANTED', 8, 30), ('2 couplers, HO', 58, 23), ('1 caboose, red', 94, 23), ('ask June', 140, 23)))


def touch():
    image = paint((244, 222, 196), (256, 192), 4)
    return lines(image, (('LOOK ALL', 20, 30), ('YOU LIKE.', 60, 30), ('Hands off the', 112, 23), ('mountain. It is wet.', 148, 21)))


def panel_face():
    image = paint((150, 156, 150), (512, 128), 5)
    d = ImageDraw.Draw(image)
    d.rounded_rectangle((110, 14, 400, 100), 40, outline=(30, 30, 30), width=5)
    d.rounded_rectangle((150, 34, 360, 80), 22, outline=(30, 30, 30), width=5)
    d.line((200, 100, 240, 80), fill=(30, 30, 30), width=5)
    for x in (130, 200, 256, 312, 380):
        d.ellipse((x - 6, 8, x + 6, 20), fill=(180, 40, 30))
    for x, text in ((55, 'OUTER'), (457, 'INNER')):
        d.ellipse((x - 30, 30, x + 30, 90), fill=(30, 30, 32))
        d.line((x, 60, x + 16, 38), fill=(230, 230, 220), width=6)
        d.text((x - d.textlength(text, font=font(18)) / 2, 98), text, font=font(18), fill=(20, 20, 20))
    return image


def clock():
    image = paint((226, 222, 208), (128, 128), 3)
    d = ImageDraw.Draw(image)
    d.ellipse((2, 2, 125, 125), outline=(30, 30, 30), width=8)
    for i in range(12):
        a = math.radians(30 * i)
        d.line((64 + 46 * math.sin(a), 64 - 46 * math.cos(a), 64 + 54 * math.sin(a), 64 - 54 * math.cos(a)), fill=(30, 30, 30), width=4)
    d.line((64, 64, 40, 50), fill=(20, 20, 20), width=6)
    d.line((64, 64, 72, 24), fill=(20, 20, 20), width=4)
    return image


def photo():
    saved = os.path.join(OUT, 'linden.png')
    if not os.path.exists(saved):
        os.makedirs(OUT, exist_ok=True)
        pictures.photo((2885, 1240, 18), (2850, 1300, 12), (480, 320), radius=160, fov=60).save(saved)
    return Image.open(saved).convert('RGB')


def roller():
    """The inside of the painted roller door of the building: its ribs from the texture of the building."""
    a = Image.fromarray(np.asarray(txd.image(B.archive, 'vgnwrehse1_256', 512))).convert('RGB').resize((512, 512))
    return a.crop((172, 250, 438, 498)).resize((256, 256))


for name, image in (('rc_board', club_board()), ('rc_doorsign', door_sign()), ('rc_xmas', christmas()), ('rc_rota', rota()), ('rc_joke', joke()),
                    ('rc_wanted', wanted()), ('rc_touch', touch()), ('rc_photo', photo())):
    p.texture(name, image.resize(tuple(2 ** round(math.log2(side)) if side not in (320, 384, 192) else {320: 256, 384: 512, 192: 256}[side] for side in image.size), Image.LANCZOS))
p.texture('rc_panel', panel_face())
p.texture('rc_clock', clock())
p.texture('rc_roller', roller(), plain=True)
p.texture('rc_grain', paint((232, 232, 232), grain=16, seed=4), plain=True)  # grass, rock, ballast and felt, each with its colour
p.texture('rc_cork', paint((176, 132, 88), grain=18, seed=5), plain=True)
p.texture('rc_blue', paint((140, 156, 168), grain=4), plain=True)  # the paint of the man door
for name, archive in (('ws_stationfloor', None), ('mp_apt1_woodpanel', None), ('gun_ceiling3', None), ('cj_white_wall2', None), ('cj_wood1', None),
                      ('metalic_64', None)):
    p.texture(name, like=(sets.TEXTURES[name], name))
sets.glass(p)

# ------------------------------------------------------------------------------------------------------------- our faces
s = sets.Set(p, 'club', (0, 0, 0), -90, 0)  # its frame is the frame of the building
m = s.mesh
glassmesh = sets.Mesh(s)
PLAIN, GRAIN, WOOD, STEEL = 'cj_white_wall2', 'rc_grain', 'cj_wood1', 'metalic_64'
UP_, DOWN_ = (0, 0, 1), (0, 0, -1)
# the directions in the room
INTO, BACKWARDS, RIGHTWARDS, LEFTWARDS = (1, 0, 0), (-1, 0, 0), (0, -1, 0), (0, 1, 0)


def box(a, b, colour=(255, 255, 255), texture=PLAIN, mesh=None, solid=False, tile=1.0, skip='', light=1.0):
    """A box from (u, v, h) to (u, v, h)."""
    (x0, y0, z0), (x1, y1, z1) = L(*a), L(*b)
    (mesh or m).box((min(x0, x1), min(y0, y1), min(z0, z1)), (max(x0, x1), max(y0, y1), max(z0, z1)), texture, colour, tile,
                    solid=solid, skip=skip, light=light)


def flat(points, normal, texture=PLAIN, colour=(255, 255, 255), tile=1.0, fit=False, light=None, mesh=None):
    (mesh or m).face([L(*q) for q in points], normal, texture, colour, tile, fit, light)


def poster(u, v, h, facing, width, height, texture, light=1.05, lean=0.0):
    """A paper or picture flat on a wall. (u, v, h) is its middle, facing the direction into the room."""
    n = np.array(facing, float)
    right = np.cross((0, 0, 1), n)
    centre = np.array(L(u, v, h)) + n * 0.012
    up = np.array((0, 0, 1.0))
    a = math.radians(lean)
    right, up = right * math.cos(a) + up * math.sin(a), up * math.cos(a) - right * math.sin(a)
    c = [centre + right * width / 2 * i + up * height / 2 * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.face(c, facing, texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=light)


def cylinder(centre, radius, low, high, colour, texture=PLAIN, sides=8, top=None, mesh=None):
    u, v = centre
    (mesh or m).rod(L(u, v, low), L(u, v, high), radius, texture, colour, sides=sides, end_radius=top)


# ---- the floor, the ceiling and the walls
for i in range(4):
    for j in range(4):
        a, b, c, d = D * i / 4, D * (i + 1) / 4, W * j / 4, W * (j + 1) / 4
        flat([(a, c, 0), (b, c, 0), (b, d, 0), (a, d, 0)], UP_, 'ws_stationfloor', (196, 188, 172), 1.6)
        flat([(a, c, H), (b, c, H), (b, d, H), (a, d, H)], DOWN_, 'gun_ceiling3', (186, 184, 176), 1.6, light=0.8)
m.solid((X0 - 0.12, Y0 - W, F - 0.1), (X0 + D, Y0, F))
CREAM, PANEL = (232, 222, 196), (206, 170, 130)
LAYERS = ((0, 0.1, STEEL, (70, 60, 50)), (0.1, 1.05, 'mp_apt1_woodpanel', PANEL), (1.05, 1.11, WOOD, (130, 96, 64)), (1.11, H, PLAIN, CREAM))


def wall(a, b, normal, holes=()):
    """A wall face along the floor from a to b (u, v). holes: (from, to, low, high), from and to along the wall."""
    axis = 0 if a[1] == b[1] else 1
    start, end = sorted((a[axis], b[axis]))
    stops = sorted({start, end} | {x for hole in holes for x in hole[:2] if start < x < end})
    for low, high, texture, colour in LAYERS:
        heights = sorted({low, high} | {z for hole in holes for z in hole[2:] if low < z < high})
        for s0, s1 in zip(stops, stops[1:]):
            for z0, z1 in zip(heights, heights[1:]):
                if any(h_[0] <= (s0 + s1) / 2 <= h_[1] and h_[2] <= (z0 + z1) / 2 <= h_[3] for h_ in holes):
                    continue
                point = (lambda q, z: (q, a[1], z)) if axis == 0 else (lambda q, z: (a[0], q, z))
                flat([point(s0, z0), point(s1, z0), point(s1, z1), point(s0, z1)], normal, texture, colour, 1.2)


wall((0, 0), (0, W), INTO, [(*DOOR_V, 0, 2.07), (*DOOR_V, *TRANSOM), (*ROLLER_V, 0, H)])
wall((D, 0), (D, W), BACKWARDS)
wall((0, 0), (D, 0), RIGHTWARDS)
wall((0, W), (D, W), LEFTWARDS)
for low, high in (((-0.12, -0.1, 0), (0, DOOR_V[0], H)), ((-0.12, DOOR_V[1], 0), (0, W + 0.1, H)), ((-0.12, DOOR_V[0], 2.07), (0, DOOR_V[1], 2.2)),
                  ((-0.12, DOOR_V[0], 2.66), (0, DOOR_V[1], H)), ((D, -0.1, 0), (D + 0.1, W + 0.1, H)), ((0, -0.1, 0), (D, 0, H)), ((0, W, 0), (D, W + 0.1, H))):
    (x0, y0, z0), (x1, y1, z1) = L(*low), L(*high)
    m.solid((min(x0, x1), min(y0, y1), z0), (max(x0, x1), max(y0, y1), z1))

# the inside of the roller door, with its guides, drum, bottom bar and the chain of the hoist
flat([(0.0, ROLLER_V[0], 0), (0.0, ROLLER_V[1], 0), (0.0, ROLLER_V[1], H), (0.0, ROLLER_V[0], H)], INTO, 'rc_roller', (214, 214, 214), 1.45)
for v in ROLLER_V:
    box((0, v - 0.05, 0), (0.07, v + 0.05, H), (120, 122, 126), STEEL)
box((0, ROLLER_V[0] - 0.05, H - 0.34), (0.3, ROLLER_V[1] + 0.05, H), (150, 152, 154), STEEL, skip='Z')
box((0, ROLLER_V[0] + 0.05, 0), (0.05, ROLLER_V[1] - 0.05, 0.09), (90, 92, 96), STEEL)
for v in (ROLLER_V[0] + 0.16, ROLLER_V[0] + 0.24):
    box((0.09, v, 0.9), (0.1, v + 0.012, H - 0.3), (80, 80, 84), STEEL)
box((0.09, ROLLER_V[0] + 0.16, 0.9), (0.1, ROLLER_V[0] + 0.252, 0.912), (80, 80, 84), STEEL)

# ---- the frame in the painted man door: jambs, a head, and a window above the door
XF = WALL_X - 0.006          # the frame stands a little proud of the wall and covers the edges of the cut


def frame(low_v, high_v, z0, z1):
    m.box((XF, Y0 - high_v, z0), (X0 - 0.004, Y0 - low_v, z1), 'rc_blue', (255, 255, 255), 1.0, solid=True)


frame(PAINTED_V[0] - 0.015, DOOR_V[0], GROUND, PAINTED_TOP + 0.015)
frame(DOOR_V[1], PAINTED_V[1] + 0.015, GROUND, PAINTED_TOP + 0.015)
frame(DOOR_V[0], DOOR_V[1], F + 2.07, F + TRANSOM[0])
frame(DOOR_V[0], DOOR_V[1], F + TRANSOM[1], PAINTED_TOP + 0.015)
# the sill and the step
m.face([(XF, Y0 - DOOR_V[1], F), (X0, Y0 - DOOR_V[1], F), (X0, Y0 - DOOR_V[0], F), (XF, Y0 - DOOR_V[0], F)], UP_, STEEL, (120, 118, 112))
m.face([(XF, Y0 - DOOR_V[1], GROUND), (XF, Y0 - DOOR_V[0], GROUND), (XF, Y0 - DOOR_V[0], F), (XF, Y0 - DOOR_V[1], F)], (-1, 0, 0), STEEL, (120, 118, 112))
m.solid((XF, Y0 - DOOR_V[1], GROUND), (X0, Y0 - DOOR_V[0], F))
gx = X0 - 0.06
pane = [(gx, Y0 - DOOR_V[1], F + TRANSOM[0]), (gx, Y0 - DOOR_V[0], F + TRANSOM[0]), (gx, Y0 - DOOR_V[0], F + TRANSOM[1]), (gx, Y0 - DOOR_V[1], F + TRANSOM[1])]
glassmesh.face(pane, (-1, 0, 0), sets.CLEAR_GLASS, fit=True)
glassmesh.solid((gx - 0.01, Y0 - DOOR_V[1], F + TRANSOM[0]), (gx + 0.01, Y0 - DOOR_V[0], F + TRANSOM[1]))
box((-0.075, 1.21, TRANSOM[0]), (-0.045, 1.23, TRANSOM[1]), (90, 96, 104), STEEL)

door = p.door('worn', (X0 - 0.06, Y0 - (DOOR_V[0] - 0.03), F), -90)
for z0, z1 in ((0.0, 2.07), TRANSOM):
    p.opening((WALL_X, Y0 - DOOR_V[1], F + z0), (X0, Y0 - DOOR_V[0], F + z1), axis=0)

# the building loses its painted man door, and the collision the space of the room
low, high = (WALL_X - 0.2, Y0 - PAINTED_V[1], GROUND - 0.05), (WALL_X + 0.1, Y0 - PAINTED_V[0], PAINTED_TOP)
parts = [cut.part(q, low, high) for q in B.parts]
solid = cut.collision(B.collision, (WALL_X - 0.6, Y0 - W - 0.02, GROUND - 0.03), (X0 + D + 0.02, Y0 + 0.02, F + H + 0.05))
p.change_building(parts, solid)

# ---- the sign of the club, outside above the door
sign = sets.Mesh(s)
v0, v1 = 0.62, 1.82
sign.face([(WALL_X - 0.02, Y0 - v0, F + 2.82), (WALL_X - 0.02, Y0 - v1, F + 2.82), (WALL_X - 0.02, Y0 - v1, F + 3.42), (WALL_X - 0.02, Y0 - v0, F + 3.42)],
          (-1, 0, 0), 'rc_doorsign', uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.2)
p.wall_sign([sign.part()], (0, 0, 0))

# ------------------------------------------------------------------------------------------------------------- the layout
CU, CV = LAYOUT
HALF_U, HALF_V = 1.45, 1.45
GREEN, FELT, DIRT, ROCK, BALLAST = (96, 128, 50), (48, 70, 46), (168, 130, 90), (182, 118, 80), (138, 128, 116)
flat([(CU - HALF_U, CV - HALF_V, TOP), (CU + HALF_U, CV - HALF_V, TOP), (CU + HALF_U, CV + HALF_V, TOP), (CU - HALF_U, CV + HALF_V, TOP)],
     UP_, GRAIN, GREEN, 0.8)
box((CU - HALF_U, CV - HALF_V, 0.66), (CU + HALF_U, CV + HALF_V, TOP - 0.001), FELT, GRAIN, skip='Zz')
for du in (-1.3, 0, 1.3):
    for dv in (-1.3, 1.3):
        box((CU + du - 0.04, CV + dv - 0.04, 0), (CU + du + 0.04, CV + dv + 0.04, 0.66), (150, 110, 70), WOOD)
m.solid((X0 + CU - HALF_U, Y0 - CV - HALF_V, F), (X0 + CU + HALF_U, Y0 - CV + HALF_V, F + TOP + 0.06))


def around(radius, angle, h=0.0):
    """A point of the layout: angle in degrees, 0 is away from the door, 90 to the right."""
    a = math.radians(angle)
    return CU + radius * math.cos(a), CV + radius * math.sin(a), h


def ring(r0, r1, h, colour, texture=GRAIN, pieces=36, start=0, end=360):
    for i in range(pieces):
        a, b = start + (end - start) * i / pieces, start + (end - start) * (i + 1) / pieces
        flat([around(r0, a, h), around(r1, a, h), around(r1, b, h), around(r0, b, h)], UP_, texture, colour, 0.3)


OUTER, INNER = 1.18, 0.78
for r in (OUTER, INNER):
    ring(r - 0.07, r + 0.07, TOP + 0.003, BALLAST)
    for k in range(0, 360, 6):  # sleepers
        a, b = k, k + 2.2
        flat([around(r - 0.055, a, TOP + 0.006), around(r + 0.055, a, TOP + 0.006), around(r + 0.055, b, TOP + 0.006), around(r - 0.055, b, TOP + 0.006)],
             UP_, GRAIN, (84, 62, 44), 0.3)
    for side in (-0.033, 0.033):
        ring(r + side - 0.006, r + side + 0.006, TOP + 0.012, (196, 200, 204), PLAIN, 36)
# a dirt road across the middle, a pond, and the corner where the scenery is not finished yet
ring(0.40, 0.56, TOP + 0.004, DIRT, pieces=12, start=100, end=260)
flat([around(1.55, 312 + 0, TOP + 0.004), (CU + 1.4, CV - 1.4, TOP + 0.004), (CU + 0.85, CV - 1.4, TOP + 0.004), (CU + 1.4, CV - 0.85, TOP + 0.004)][1:], UP_,
     PLAIN, (232, 230, 220), 0.5)
for i, colour in enumerate(((176, 110, 60), (110, 130, 70), (90, 120, 150))):
    cylinder((CU + 1.3 - 0.11 * i, CV - 1.34 + 0.02 * i), 0.033, TOP, TOP + 0.075, colour, STEEL)
box((CU + 0.99, CV - 1.33, TOP + 0.006), (CU + 1.11, CV - 1.30, TOP + 0.02), (150, 110, 70), WOOD)  # the brush
box((CU + 0.92, CV - 1.335, TOP + 0.006), (CU + 0.99, CV - 1.295, TOP + 0.016), (50, 40, 30))


def house(u, v, w, d, h, wall_colour, roof_colour, h0=TOP):
    box((u - w / 2, v - d / 2, h0), (u + w / 2, v + d / 2, h0 + h), wall_colour)
    for side in (-1, 1):
        flat([(u - w / 2 - 0.012, v + side * (d / 2 + 0.012), h0 + h), (u + w / 2 + 0.012, v + side * (d / 2 + 0.012), h0 + h),
              (u + w / 2 + 0.012, v, h0 + h + d * 0.45), (u - w / 2 - 0.012, v, h0 + h + d * 0.45)], (0, -side, 0.8), GRAIN, roof_colour)
    for end in (-1, 1):
        x = u + end * w / 2
        flat([(x, v - d / 2, h0 + h), (x, v + d / 2, h0 + h), (x, v, h0 + h + d * 0.45)], (end, 0, 0), PLAIN, wall_colour)
    dark = (66, 58, 50)
    for end in (-1, 1):  # a door and windows on the two long sides
        y = v + end * (d / 2 + 0.002)
        for k, x in enumerate((u - w * 0.28, u + w * 0.02, u + w * 0.3)):
            low = h0 + (0.0 if k == 1 else h * 0.35)
            flat([(x - 0.016, y, low), (x + 0.016, y, low), (x + 0.016, y, h0 + h * 0.75), (x - 0.016, y, h0 + h * 0.75)], (0, -end, 0), PLAIN, dark)


# the depot in the middle with its platform, and the little town
box((CU - 0.32, CV - 0.17, TOP), (CU + 0.32, CV - 0.02, TOP + 0.022), (190, 184, 170), GRAIN)
house(CU, CV + 0.06, 0.34, 0.15, 0.11, (214, 182, 120), (130, 60, 40))
for u, v, w, colour, roof in ((-0.38, 0.22, 0.17, (228, 226, 214), (70, 80, 90)), (-0.14, 0.40, 0.14, (150, 190, 200), (130, 60, 40)),
                              (0.30, 0.32, 0.2, (190, 90, 70), (60, 60, 64)), (0.40, -0.32, 0.13, (232, 208, 130), (90, 100, 70)),
                              (-0.20, -0.42, 0.22, (200, 196, 180), (60, 60, 64))):
    house(CU + u, CV + v, w, 0.11, 0.085, colour, roof)
# the water tower
for du in (-0.05, 0.05):
    for dv in (-0.05, 0.05):
        box((CU - 0.44 + du - 0.007, CV - 0.12 + dv - 0.007, TOP), (CU - 0.44 + du + 0.007, CV - 0.12 + dv + 0.007, TOP + 0.19), (110, 82, 56), WOOD)
cylinder((CU - 0.44, CV - 0.12), 0.085, TOP + 0.19, TOP + 0.31, (160, 110, 72), WOOD, 10)
cylinder((CU - 0.44, CV - 0.12), 0.095, TOP + 0.31, TOP + 0.37, (90, 60, 40), PLAIN, 10, top=0.004)


def tree(u, v, size, colour=(62, 100, 54)):
    cylinder((u, v), 0.01, TOP, TOP + size * 0.3, (100, 70, 45), PLAIN, 4)
    cylinder((u, v), size * 0.36, TOP + size * 0.25, TOP + size, colour, GRAIN, 6, top=0.004)


def cactus(u, v, size):
    green = (86, 130, 76)
    cylinder((u, v), 0.014, TOP, TOP + size, green, PLAIN, 6)
    for side, h in ((-1, 0.45), (1, 0.6)):
        box((u - 0.008, v + side * 0.008, TOP + size * h), (u + 0.008, v + side * 0.045, TOP + size * h + 0.016), green)
        box((u - 0.008, v + side * 0.03, TOP + size * h), (u + 0.008, v + side * 0.048, TOP + size * (h + 0.28)), green)


for du, dv, size in ((-1.32, -1.30, 0.22), (-1.18, -1.36, 0.16), (-1.34, -1.08, 0.18), (-1.30, 1.30, 0.2), (-1.12, 1.36, 0.14), (0.14, 0.14, 0.13),
                     (-0.02, -0.33, 0.12), (0.5, 0.06, 0.15), (-0.5, -0.3, 0.12), (1.36, 0.45, 0.15), (1.34, 0.65, 0.2)):
    tree(CU + du, CV + dv, size)
for du, dv, size in ((-1.34, 0.3, 0.14), (-1.36, -0.45, 0.11), (0.1, 1.38, 0.12), (-0.5, 1.36, 0.15), (0.6, -1.36, 0.13), (-0.3, -1.36, 0.1)):
    cactus(CU + du, CV + dv, size)


def mesa(u, v, radius, height, turns=0.0):
    """A table mountain of rock in three steps."""
    sides = 9
    levels = ((1.0, 0.0), (0.8, 0.45), (0.66, 0.5), (0.55, 1.0))
    wobble = [1 + 0.1 * math.sin(3.1 * i + turns) for i in range(sides)]
    rings = [[(u + radius * k * wobble[i] * math.cos(2 * math.pi * i / sides), v + radius * k * wobble[i] * math.sin(2 * math.pi * i / sides),
               TOP + height * z) for i in range(sides)] for k, z in levels]
    for n, (low, high) in enumerate(zip(rings, rings[1:])):
        for i in range(sides):
            j = (i + 1) % sides
            a = 2 * math.pi * (i + 0.5) / sides
            flat([low[i], low[j], high[j], high[i]], (math.cos(a), -math.sin(a), 0.6), GRAIN, ROCK if n % 2 == 0 else (204, 150, 104), 0.4)
    flat(rings[-1], UP_, GRAIN, (196, 140, 96), 0.4)


mesa(CU + 1.12, CV + 1.14, 0.27, 0.42)
mesa(CU + 0.86, CV + 1.32, 0.15, 0.22, 2.0)

# the tunnel: a ridge of rock over the outer line, on the right and far from the door
PROFILE = ((-0.20, 0.0), (-0.17, 0.19), (-0.06, 0.29), (0.08, 0.27), (0.18, 0.19), (0.23, 0.0))
BORE = ((-0.09, 0.0), (-0.09, 0.17), (0.09, 0.17), (0.09, 0.0))
START, END, PIECES = 72, 138, 7


def on_ridge(angle, point, k):
    d, h = point
    swell = 1 + (0.18 * abs(math.sin(7 * k)) if 0 < k < PIECES else 0)
    return around(OUTER + d, angle, TOP + h * swell)


for k in range(PIECES):
    a, b = START + (END - START) * k / PIECES, START + (END - START) * (k + 1) / PIECES
    middle = math.radians((a + b) / 2)
    out = (math.cos(middle), -math.sin(middle), 0)
    for i, (first, second) in enumerate(zip(PROFILE, PROFILE[1:])):
        lean = -1.0 if i < 2 else 1.0 if i > 2 else 0.0
        flat([on_ridge(a, first, k), on_ridge(a, second, k), on_ridge(b, second, k + 1), on_ridge(b, first, k + 1)],
             (out[0] * lean, out[1] * lean, 0.7), GRAIN, ROCK if (i + k) % 3 else (204, 150, 104), 0.4)
    inner = math.radians((a + b) / 2)
    for i, (first, second) in enumerate(zip(BORE, BORE[1:])):  # the dark walls in the tunnel
        towards = (math.cos(inner), -math.sin(inner), 0) if i == 0 else (0, 0, -1) if i == 1 else (-math.cos(inner), math.sin(inner), 0)
        flat([around(OUTER + first[0], a, TOP + first[1]), around(OUTER + second[0], a, TOP + second[1]), around(OUTER + second[0], b, TOP + second[1]),
              around(OUTER + first[0], b, TOP + first[1])], towards, PLAIN, (40, 32, 28))
for angle, sense in ((START, -1), (END, 1)):  # the portals of stone
    a = math.radians(angle)
    normal = (-math.sin(a) * sense, -math.cos(a) * sense, 0)
    P = lambda d, h: around(OUTER + d, angle, TOP + h)
    for quad in ([P(-0.20, 0), P(-0.09, 0), P(-0.09, 0.17), P(-0.17, 0.19)], [P(-0.17, 0.19), P(-0.09, 0.17), P(0.09, 0.17), P(-0.06, 0.29)],
                 [P(-0.06, 0.29), P(0.09, 0.17), P(0.08, 0.27)], [P(0.09, 0.17), P(0.18, 0.19), P(0.08, 0.27)], [P(0.09, 0.0), P(0.23, 0), P(0.18, 0.19), P(0.09, 0.17)]):
        flat(quad, normal, GRAIN, (170, 156, 140), 0.25)

# the control panel on the side towards the door end of the room, with its two knobs and the joke of the club beside it
EDGE = CV - HALF_V
pu = CU
box((pu - 0.34, EDGE - 0.2, 0.72), (pu + 0.34, EDGE, 0.82), (60, 62, 66), STEEL, skip='Z')
m.face([L(pu - 0.34, EDGE - 0.2, 0.82), L(pu + 0.34, EDGE - 0.2, 0.82), L(pu + 0.34, EDGE, 0.9), L(pu - 0.34, EDGE, 0.9)], (0, 0.37, 0.93),
       'rc_panel', uv=[(1, 1), (0, 1), (0, 0), (1, 0)], light=1.1)
for side in (-0.34, 0.34):
    flat([(pu + side, EDGE - 0.2, 0.82), (pu + side, EDGE, 0.82), (pu + side, EDGE, 0.9)], (1 if side > 0 else -1, 0, 0), STEEL, (60, 62, 66))
for du in (-0.268, 0.268):
    cylinder((pu + du, EDGE - 0.095), 0.028, 0.84, 0.885, (30, 30, 32), STEEL, 8)
poster(CU + 0.66, EDGE, 0.765, (0, 1, 0), 0.2, 0.15, 'rc_joke', 1.15, lean=-4)
poster(CU - 0.8, EDGE, 0.77, (0, 1, 0), 0.2, 0.15, 'rc_touch', 1.15, lean=3)


# ---- the trains
def car(mesh, radius, angle, kind, colour, forward):
    """One engine or wagon on the track, in the frame of the moving model. forward: 1 when its front is towards larger angles."""
    a = math.radians(angle)
    along = np.array((-math.sin(a), -math.cos(a), 0.0)) * forward
    out = np.array((math.cos(a), -math.sin(a), 0.0))
    at = out * radius

    def block(a0, a1, half, h0, h1, tint, texture=PLAIN):
        c = {(i, j, k): at + along * (a0, a1)[i] + out * half * (-1, 1)[j] + np.array((0, 0, (h0, h1)[k])) for i in (0, 1) for j in (0, 1) for k in (0, 1)}
        for n, keys in ((along, ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1))), (-along, ((0, 0, 0), (0, 1, 0), (0, 1, 1), (0, 0, 1))),
                        (out, ((0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1))), (-out, ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1))),
                        (np.array((0, 0, 1.0)), ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)))):
            mesh.face([c[k] for k in keys], n, texture, tint, 0.3)

    dark = (34, 34, 38)
    block(-0.085, -0.04, 0.034, 0.0, 0.022, dark)
    block(0.04, 0.085, 0.034, 0.0, 0.022, dark)
    if kind == 'engine':
        block(-0.11, 0.11, 0.036, 0.018, 0.038, dark)
        block(-0.11, -0.045, 0.04, 0.038, 0.12, colour)
        block(-0.118, -0.037, 0.046, 0.12, 0.132, dark)
        block(-0.045, 0.095, 0.028, 0.038, 0.085, colour)
        block(0.05, 0.072, 0.012, 0.085, 0.125, dark)
        block(0.105, 0.12, 0.034, 0.018, 0.05, (214, 170, 60))
    elif kind == 'box':
        block(-0.11, 0.11, 0.038, 0.022, 0.095, colour)
        block(-0.112, 0.112, 0.04, 0.095, 0.104, (90, 90, 94))
        block(-0.03, 0.03, 0.04, 0.026, 0.09, tuple(int(x * 0.65) for x in colour))
    elif kind == 'tank':
        block(-0.11, 0.11, 0.034, 0.022, 0.036, dark)
        mesh.rod(at - along * 0.095 + (0, 0, 0.068), at + along * 0.095 + (0, 0, 0.068), 0.033, PLAIN, colour, sides=8)
        block(-0.015, 0.015, 0.012, 0.095, 0.11, dark)
    else:  # a coach
        block(-0.12, 0.12, 0.036, 0.022, 0.092, colour)
        block(-0.122, 0.122, 0.03, 0.092, 0.104, (200, 196, 180))
        block(-0.1, 0.1, 0.0368, 0.056, 0.078, (60, 70, 84))


RED, YELLOW, BLUE, BROWN, GREEN2, SILVER = (168, 48, 36), (214, 170, 56), (54, 84, 140), (128, 84, 52), (60, 110, 76), (190, 192, 196)
centre = L(CU, CV, TOP + 0.014)
for name, radius, speed, trains in (('rc_outer', OUTER, 15, ((('engine', (44, 46, 52)), ('box', BROWN), ('tank', SILVER), ('box', RED)),
                                                             (('engine', RED), ('coach', GREEN2), ('coach', GREEN2), ('coach', GREEN2)))),
                                    ('rc_inner', INNER, -22, ((('engine', BLUE), ('box', YELLOW), ('box', GREEN2)),
                                                              (('engine', YELLOW), ('tank', (60, 62, 66)), ('box', BROWN))))):
    mesh = sets.Mesh(s)
    forward = 1 if speed > 0 else -1
    step = math.degrees(0.262 / radius)
    for n, train in enumerate(trains):
        for i, (kind, colour) in enumerate(train):
            car(mesh, radius, n * 180 - forward * step * i, kind, colour, forward)
    thing = p.make([mesh.part()], centre, name=name)
    moving.turn(p, thing, 'z', speed, hours=(10, 23))

# ------------------------------------------------------------------------------------------------------------- furniture
def game(number, u, v, facing, h=0.0, base=270):
    """A model of the game with the middle of its footprint at (u, v). facing: the direction of its front in the building, 0 is +x.
    base: the direction of the front in the file of the model."""
    thing = p.add(number, (0, 0, 0))
    a = math.radians(facing - base)
    rows = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
    v_ = np.vstack([q.v for q in thing.parts]) @ rows
    lo, hi = v_.min(0), v_.max(0)
    at = np.array(L(u, v, h)) - ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2])
    thing.position, thing.rows = p.world(at)[0], rows @ p.building.rows
    return thing


def solid_box(a, b):
    (x0, y0, z0), (x1, y1, z1) = L(*a), L(*b)
    m.solid((min(x0, x1), min(y0, y1), z0), (max(x0, x1), max(y0, y1), z1))


# the workbench along the back wall, on the left
BU = D - 0.66
box((BU, 0.16, 0.71), (D, 3.1, 0.76), (210, 170, 120), WOOD, solid=True)
for u in (BU + 0.03, D - 0.09):
    for v in (0.2, 1.6, 3.0):
        box((u, v, 0), (u + 0.06, v + 0.06, 0.71), (70, 72, 76), STEEL)
box((D - 0.03, 0.2, 1.0), (D, 3.06, 2.05), (176, 132, 88), 'rc_cork')  # the tool board
dark, chrome, handle = (50, 50, 54), (190, 192, 196), (170, 60, 40)
for i, v in enumerate((0.35, 0.5, 0.65, 0.8)):  # screwdrivers
    box((D - 0.06, v, 1.62 - 0.02 * i), (D - 0.035, v + 0.035, 1.73 - 0.02 * i), (handle, (50, 90, 140), (200, 160, 50), handle)[i])
    box((D - 0.055, v + 0.012, 1.45 - 0.02 * i), (D - 0.04, v + 0.023, 1.62 - 0.02 * i), chrome, STEEL)
box((D - 0.06, 1.05, 1.42), (D - 0.035, 1.085, 1.78), (150, 110, 70), WOOD)  # a hammer
box((D - 0.07, 0.99, 1.74), (D - 0.035, 1.15, 1.8), dark, STEEL)
for v in (1.3, 1.45):  # pliers
    m.rod(L(D - 0.045, v, 1.45), L(D - 0.045, v + 0.05, 1.66), 0.012, PLAIN, handle, sides=4)
    m.rod(L(D - 0.045, v + 0.07, 1.45), L(D - 0.045, v + 0.02, 1.66), 0.012, PLAIN, handle, sides=4)
    box((D - 0.055, v + 0.015, 1.64), (D - 0.035, v + 0.055, 1.74), chrome, STEEL)
for k in range(3):  # coils of wire
    for a in range(12):
        a0, a1 = math.radians(30 * a), math.radians(30 * a + 30)
        r = 0.09
        m.rod(L(D - 0.05, 1.85 + 0.26 * k + r * math.cos(a0), 1.6 + r * math.sin(a0)), L(D - 0.05, 1.85 + 0.26 * k + r * math.cos(a1), 1.6 + r * math.sin(a1)),
              0.012, PLAIN, ((180, 50, 40), (50, 90, 160), (220, 180, 40))[k], sides=4, caps=False)
# a saw, rolls of tape, spare lengths of track and a cabinet of small drawers
box((D - 0.045, 2.66, 1.55), (D - 0.035, 3.0, 1.68), chrome, STEEL)
box((D - 0.06, 2.62, 1.55), (D - 0.035, 2.72, 1.74), (150, 110, 70), WOOD)
for k in range(5):
    for side in (0, 0.035):
        box((D - 0.045, 0.45 + 0.16 * k + side, 1.08), (D - 0.035, 0.458 + 0.16 * k + side, 1.34), (150, 150, 156), STEEL)
    for z in np.arange(1.1, 1.34, 0.04):
        box((D - 0.05, 0.445 + 0.16 * k, z), (D - 0.045, 0.498 + 0.16 * k, z + 0.012), (84, 62, 44))
box((D - 0.2, 2.2, 1.14), (D - 0.035, 2.98, 1.46), (90, 96, 104), STEEL)
for i in range(4):
    for j in range(3):
        v_, h_ = 2.225 + 0.187 * i, 1.165 + 0.095 * j
        box((D - 0.212, v_, h_), (D - 0.2, v_ + 0.165, h_ + 0.078), (196, 200, 204))
        box((D - 0.222, v_ + 0.06, h_ + 0.03), (D - 0.212, v_ + 0.105, h_ + 0.048), (40, 40, 44))
T = 0.76
box((BU + 0.14, 0.62, T), (BU + 0.46, 1.18, T + 0.006), (70, 110, 80))  # a cutting mat in front of the first chair
box((BU + 0.24, 0.76, T + 0.006), (BU + 0.32, 1.03, T + 0.03), dark)  # an engine that is being repaired
box((BU + 0.23, 0.76, T + 0.03), (BU + 0.33, 0.83, T + 0.11), (168, 48, 36))
m.rod(L(BU + 0.28, 0.83, T + 0.052), L(BU + 0.28, 1.0, T + 0.052), 0.028, PLAIN, (168, 48, 36), sides=8)
m.rod(L(BU + 0.2, 1.08, T + 0.012), L(BU + 0.36, 1.16, T + 0.012), 0.005, STEEL, chrome, sides=4)  # tweezers
m.rod(L(BU + 0.14, 0.44, T + 0.012), L(BU + 0.34, 0.54, T + 0.03), 0.009, PLAIN, (40, 60, 120), sides=6)  # the soldering iron
m.rod(L(BU + 0.34, 0.54, T + 0.03), L(BU + 0.42, 0.58, T + 0.036), 0.003, STEEL, chrome, sides=4)
box((BU + 0.34, 0.5, T), (BU + 0.44, 0.62, T + 0.025), (90, 92, 96), STEEL)
for i in range(7):  # pots of paint
    cylinder((D - 0.14 - 0.02 * (i % 2), 1.5 + 0.085 * i), 0.025, T, T + 0.055,
             ((168, 48, 36), (54, 84, 140), (214, 170, 56), (60, 110, 76), (230, 228, 220), (40, 40, 44), (150, 90, 50))[i], STEEL, 7)
for k in range(4):  # trays of small parts
    box((BU + 0.2, 1.78 + 0.0 * k + 0.0, T), (BU + 0.48, 1.79, T + 0.01), (90, 90, 94))
box((BU + 0.18, 2.55, T), (BU + 0.44, 2.95, T + 0.05), (214, 206, 186))  # a box of a kit, open
box((BU + 0.20, 2.57, T + 0.05), (BU + 0.42, 2.93, T + 0.056), (110, 130, 150))
for i in range(6):
    box((BU + 0.23 + 0.03 * (i % 3), 2.62 + 0.05 * i, T + 0.056), (BU + 0.37, 2.635 + 0.05 * i, T + 0.066), (170, 150, 120))
for v, u in ((2.0, BU + 0.34), (0.3, BU + 0.3)):
    sets.cup(p, L(u, v, T), 180, (60, 100, 150) if v > 1 else (190, 70, 50), mug=True)
for v in (0.34, 2.36):
    lamp = game(2196, D - 0.2, v, 180, T)
for v in (0.9, 2.3):  # low stools, pushed back from the bench as people leave them
    stool_ = game(1805, BU - 0.42, v, 0)
    stool_.collision = col.Collision(stool_.name, stool_.number)
    solid_box((BU - 0.65, v - 0.22, 0), (BU - 0.19, v + 0.22, 0.32))  # low, so that the sitter can step in front of it
# the radio on a small shelf above the tool board
box((D - 0.24, 1.3, 2.2), (D, 2.1, 2.235), (150, 110, 70), WOOD)
box((D - 0.19, 1.45, 2.235), (D - 0.05, 1.9, 2.47), (120, 82, 50), WOOD)
for v in (1.54, 1.81):
    m.rod(L(D - 0.19, v, 2.34), L(D - 0.198, v, 2.34), 0.065, STEEL, (60, 60, 64), sides=10)
box((D - 0.196, 1.62, 2.38), (D - 0.19, 1.73, 2.43), (220, 200, 140))
m.rod(L(D - 0.1, 1.86, 2.47), L(D - 0.1, 2.02, 2.8), 0.004, STEEL, chrome, sides=4)
music.add(p, 'radio', L(D - 0.22, 1.68, 2.35), 'K-Rose', hours=(14, 22), volume=0.3, reach=10)

# the coffee corner on the back wall, on the right
sets.kitchen(p, L(D, 5.55), 180, units=('fridge', 'sink', 'unit'), splash='mp_gs_kitchwall', wall_shelf=True, things=0)
game(2500, D - 0.3, 6.75, 180, 1.05)
for i, colour in enumerate(((190, 70, 50), (60, 100, 150), (70, 120, 80))):
    sets.cup(p, L(D - 0.42, 4.68 + 0.15 * i, 1.05), 150 + 30 * i, colour, mug=True)
box((D - 0.47, 7.05, 1.05), (D - 0.17, 7.37, 1.09), (232, 200, 180))  # a box of doughnuts from last week, open
for i, (u, v) in enumerate(((0.39, 7.14), (0.25, 7.28))):
    for a in range(8):
        a0, a1 = math.radians(45 * a), math.radians(45 * a + 45)
        m.rod(L(D - u + 0.033 * math.cos(a0), v + 0.033 * math.sin(a0), 1.11), L(D - u + 0.033 * math.cos(a1), v + 0.033 * math.sin(a1), 1.11),
              0.018, PLAIN, ((190, 130, 70), (120, 70, 45))[i], sides=5, caps=False)

# the sofa on the left wall, and a low table with magazines
game(1760, 3.45, 0.5, -90)
solid_box((1.99, 0.0, 0), (4.91, 0.98, 0.5))
solid_box((1.99, 0.0, 0.5), (4.91, 0.3, 1.0))
box((2.9, 1.3, 0.4), (3.9, 1.78, 0.45), (170, 120, 76), WOOD, solid=True)
for u in (2.94, 3.82):
    for v in (1.34, 1.70):
        box((u, v, 0), (u + 0.04, v + 0.04, 0.4), (90, 64, 42), WOOD)
p.texture('rc_paper', like=('cuntcuts', 'newspaper1'))
flat([(3.0, 1.38, 0.453), (3.34, 1.36, 0.453), (3.36, 1.68, 0.453), (3.02, 1.70, 0.453)], UP_, 'rc_paper', fit=True)
box((3.45, 1.4, 0.45), (3.66, 1.69, 0.462), (120, 46, 40))
box((3.47, 1.42, 0.462), (3.68, 1.67, 0.47), (60, 90, 110))
sets.cup(p, L(3.76, 1.5, 0.45), 100, (214, 170, 56), mug=True)

# the stool of the man at the controls, and two chairs for those who watch
stool = game(1805, CU, STOOL, 90)
stool.collision = col.Collision(stool.name, stool.number)
solid_box((CU - 0.2, STOOL - 0.2, 0), (CU + 0.2, STOOL + 0.2, 0.32))
for v in (4.15, 5.55):
    game(1810, 0.72, v, 0)
    solid_box((0.48, v - 0.23, 0), (0.96, v + 0.23, 0.45))

# ---- shelves of rolling stock on the right wall
def parked(u, h, kind, colour):
    """An engine or wagon that stands on a shelf, along the wall."""
    mesh = m
    at = np.array(L(u, W - 0.1, h))     # the track lies on the shelf, so that nobody looks under it
    along, out = np.array((1.0, 0, 0)), np.array((0, -1.0, 0))

    def block(a0, a1, half, h0, h1, tint):
        lo = at + along * a0 - out * half + (0, 0, h0)
        hi = at + along * a1 + out * half + (0, 0, h1)
        mesh.box(np.minimum(lo, hi), np.maximum(lo, hi), PLAIN, tint, skip='' if h0 == 0.018 else 'z')  # a wagon on its wheels has a floor

    block(-0.1, 0.1, 0.008, -0.012, 0.0, (150, 150, 154))  # its piece of track
    if kind == 'engine':
        block(-0.1, 0.1, 0.032, 0.0, 0.03, (34, 34, 38))
        block(-0.1, -0.035, 0.036, 0.03, 0.11, colour)
        block(-0.035, 0.085, 0.024, 0.03, 0.078, colour)
        block(0.045, 0.065, 0.01, 0.078, 0.115, (34, 34, 38))
    else:
        block(-0.085, -0.04, 0.03, 0.0, 0.018, (34, 34, 38))
        block(0.04, 0.085, 0.03, 0.0, 0.018, (34, 34, 38))
        block(-0.1, 0.1, 0.034, 0.018, 0.085, colour)
        block(-0.102, 0.102, 0.036, 0.085, 0.094, (90, 90, 94))


COLOURS = (RED, YELLOW, BLUE, BROWN, GREEN2, SILVER, (44, 46, 52), (214, 206, 186))
for row, h in enumerate((1.0, 1.4, 1.8)):
    box((0.55, W - 0.2, h - 0.03), (4.75, W, h - 0.012), (180, 134, 90), WOOD)
    for u in (0.6, 2.63, 4.66):
        box((u, W - 0.16, h - 0.13), (u + 0.03, W, h - 0.03), (70, 72, 76), STEEL)
    u, i = 0.72, row * 3
    while u < 4.55:
        if row == 2 and 2.5 < u < 3.9 or row == 0 and u < 1.6:
            width, tall = 0.24, 0.1 + 0.04 * (i % 3)
            box((u - 0.11, W - 0.17, h - 0.012), (u + 0.11, W - 0.03, h - 0.012 + tall), COLOURS[(i * 3) % 8])  # boxed sets
            box((u - 0.07, W - 0.173, h + 0.01), (u + 0.07, W - 0.17, h + tall - 0.045), (236, 230, 212))
        else:
            parked(u, h, 'engine' if i % 4 == 0 else 'box', COLOURS[(i * 5 + row) % 8])
        u, i = u + 0.245, i + 1
m.solid((X0 + 0.55, Y0 - W, F + 0.96), (X0 + 4.75, Y0 - W + 0.2, F + 1.9))

# ------------------------------------------------------------------------------------------------------------- the walls
poster(1.45, 0, 1.65, (0, -1, 0), 0.44, 0.55, 'rc_rota', lean=2)
box((2.35, 0, 1.28), (3.75, 0.02, 2.18), (110, 78, 50), WOOD)
poster(3.05, 0.02, 1.73, (0, -1, 0), 1.3, 0.82, 'rc_cork', 1.0)
poster(3.05, 0.03, 1.74, (0, -1, 0), 0.9, 0.6, 'rc_photo', 1.1, lean=0)
poster(2.5, 0.03, 1.5, (0, -1, 0), 0.16, 0.2, 'rc_wanted', 1.0, lean=-6)
ring_ = [(4.35 + 0.19 * math.cos(a), 1.75 + 0.19 * math.sin(a)) for a in np.arange(20) * math.pi / 10]
m.face([L(u_, 0.03, h_) for u_, h_ in ring_], (0, -1, 0), 'rc_clock', uv=[(0.5 + (u_ - 4.35) / 0.38, 0.5 - (h_ - 1.75) / 0.38) for u_, h_ in ring_], light=1.15)
for (u0_, h0_), (u1_, h1_) in zip(ring_, ring_[1:] + ring_[:1]):
    m.rod(L(u0_, 0.035, h0_), L(u1_, 0.035, h1_), 0.016, STEEL, (50, 50, 54), sides=5, caps=False)
poster(0.0, 4.2, 1.72, (1, 0, 0), 0.5, 0.75, 'rc_xmas', 1.15, lean=-3)
box((D - 0.035, 2.55 + 1.0, 2.34), (D, 2.55 + 3.6, 2.7), (90, 64, 42), WOOD)
poster(D - 0.035, 4.85, 2.52, (-1, 0, 0), 2.5, 0.3125, 'rc_board', 1.15)
# a fire extinguisher by the door, on its bracket
m.rod(L(0.14, 0.16, 0.55), L(0.14, 0.16, 1.02), 0.075, PLAIN, (150, 14, 10), sides=10)
m.rod(L(0.14, 0.16, 1.02), L(0.14, 0.16, 1.09), 0.03, STEEL, (60, 60, 64), sides=6)
box((0.05, 0.0, 0.8), (0.23, 0.08, 0.83), (60, 60, 64), STEEL)
m.rod(L(0.14, 0.16, 0.72), L(0.14, 0.16, 0.9), 0.078, PLAIN, (232, 228, 214), sides=10, caps=False)  # its label
for a, b in (((0.14, 0.16, 1.07), (0.14, 0.25, 1.05)), ((0.14, 0.25, 1.05), (0.14, 0.27, 0.8)), ((0.14, 0.27, 0.8), (0.14, 0.245, 0.62))):
    m.rod(L(*a), L(*b), 0.014, PLAIN, (26, 26, 28), sides=6)  # the hose
m.rod(L(0.14, 0.16, 1.09), L(0.22, 0.16, 1.13), 0.012, STEEL, (60, 60, 64), sides=5)  # the handle
# beams of steel under the ceiling, the lamps, and one large shade over the layout
for u in (1.7, 4.9):
    box((u - 0.07, 0, H - 0.14), (u + 0.07, W, H), (110, 62, 48), STEEL, skip='Z')
sets.ceiling_lamps(p, L(3.3, 2.0), 180, ceiling=H, rows=1, columns=1)
sets.ceiling_lamps(p, L(5.7, 1.6), 180, ceiling=H, rows=1, columns=1)
sets.ceiling_lamps(p, L(0.9, 5.4), 180, ceiling=H, rows=1, columns=1)
for dv in (-0.6, 0.6):
    u, v = CU, CV + dv
    m.rod(L(u, v, 2.36), L(u, v, H), 0.008, STEEL, (50, 50, 54), sides=4)
    m.rod(L(u, v, 2.2), L(u, v, 2.36), 0.24, STEEL, (60, 90, 70), sides=12, caps=False, end_radius=0.07, inside=True)
    flat([(u + 0.2 * math.cos(a), v + 0.2 * math.sin(a), 2.22) for a in np.arange(10) * math.pi / 5], DOWN_, PLAIN, (255, 244, 200), light=1.38)

m.make()
glassmesh.make(glass=True)

# ------------------------------------------------------------------------------------------------------------- settings
corner, far = W_(0, 0), W_(D, W)
p.ini = '''[Indoor.RailClubLV]
; a unit of the storage row that never had an enex
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
NameText=Bone County Model Railroaders
Sky=4
Windows=1
''' % (min(corner[0], far[0]) - 0.1, min(corner[1], far[1]) - 0.1, corner[2] - 1, max(corner[0], far[0]) + 0.1, max(corner[1], far[1]) + 0.1, corner[2] + H + 0.3)

# ------------------------------------------------------------------------------------------------------------- the people
h = life.Home(p)


def point(name, u, v):
    h.point(name, X0 + u, Y0 - v, F if u > -0.1 else GROUND)


def spot(name, via, u, v, look, action, up=0.0):
    """look: the direction of the person as (u, v)."""
    h.spot(name, via, (X0 + u, Y0 - v), (look[0], -look[1]), action, F, up=up)


for name, u, v in (('street', -2.6, 1.22), ('door', -0.7, 1.22), ('in', 1.3, 1.25), ('mid', 2.2, 2.35), ('far', 4.6, 2.3), ('benches', 4.6, 1.5),
                   ('panelside', 2.35, 3.0), ('left', 1.45, 3.0), ('watching', 1.5, 6.5), ('back', 5.3, 3.3), ('coffee', 5.3, 5.6)):
    point(name, u, v)
h.link('street', 'door', 'in', 'mid', 'far', 'benches')
h.link('mid', 'panelside', 'left', 'in')
h.link('left', 'watching')
h.link('far', 'back', 'coffee')
spot('bench_one', 'benches', BU - 0.42, 0.9, (1, 0), 'at_table', 0.13)
spot('bench_two', 'far', BU - 0.42, 2.3, (1, 0), 'at_table', 0.13)
spot('controls', 'panelside', CU, STOOL, (0, 1), 'sit', 0.13)
spot('sofa', 'mid', 2.6, 0.55, (0, 1), 'lounge')
spot('watch', 'watching', 1.45, 5.6, (1, -0.3), 'look')
spot('admire', 'left', 1.45, 3.45, (1, 0.7), 'talk')
spot('coffee', 'coffee', 5.35, 6.1, (1, 0), 'stand')
h.away(X0 - 2.6, Y0 + 14.0, GROUND)
h.away(X0 - 2.6, Y0 - 16.0, GROUND)
h.person(95, 'man', {10: 'bench_one', 13: 'coffee', 14: 'bench_one', 17: 'controls', 22: 'out'})                # Walt, who built it
h.person(235, 'man', {14: 'bench_two', 17: 'watch', 19: 'sofa', 21: 'watch', 23: 'out'})                        # Harold, who paints
h.person(31, 'woman', {11: 'admire', 12: 'out', 18: 'admire', 20: 'coffee', 21: 'out'})                         # June, on some days

# ------------------------------------------------------------------------------------------------------------- what must work
p.street = W_(-3.0, 1.22, -0.07)
p.goals = {name: W_(u, v, 0.05) for name, u, v in (('inside the door', 1.2, 1.2), ('at the controls', 2.5, 2.9), ('at the workbench', 4.9, 1.6),
                                                  ('at the coffee', 5.3, 5.6), ('behind the layout', 3.4, 7.0), ('at the chairs', 1.45, 4.9))}
EYES = [W_(u, v, q) for u, v, q in ((1.0, 1.2, 1.7), (1.5, 3.0, 1.7), (4.9, 1.6, 1.7), (5.2, 5.0, 1.7), (1.5, 5.0, 1.7), (3.4, 7.0, 1.7))]

# ------------------------------------------------------------------------------------------------------------- pictures
VIEWS = {  # name: (eye, target) as (u, v, h)
    'yard': ((-7.5, -1.5, 1.8), (0.0, 2.6, 1.6)),
    'door': ((-2.2, 1.6, 1.65), (3.0, 1.9, 0.9)),
    'from_door': ((0.5, 0.9, 1.75), (4.0, 5.0, 0.8)),
    'layout': ((1.2, 2.3, 2.3), (4.0, 5.6, 0.8)),
    'bench': ((3.3, 3.0, 1.8), (6.4, 1.3, 0.9)),
    'sofa': ((5.2, 3.0, 1.7), (2.6, 0.2, 0.9)),
    'coffee': ((3.0, 7.0, 1.9), (6.4, 5.0, 0.9)),
    'shelves': ((5.2, 5.0, 1.7), (2.0, 7.75, 1.2)),
    'roller': ((5.9, 6.9, 2.2), (0.0, 3.4, 0.9)),
    'controls': ((3.4, 1.7, 1.9), (3.4, 4.4, 0.7)),
    'trains': ((5.3, 3.2, 1.75), (3.4, 5.3, 0.9)),
    'door_in': ((3.2, 2.6, 1.7), (0.0, 1.0, 1.3)),
}


def pictures_of(names, size=(800, 500), swing=False):
    return [scene.picture(p.things(), W_(*VIEWS[n][0]), W_(*VIEWS[n][1]), size, 80, swings=p if swing else None) for n in names]


def above(size=(1000, 1000)):
    top = W_(D / 2, W / 2, 14.0)
    return scene.picture(p.things(), top, W_(D / 2 + 0.01, W / 2, 0), size, 40, cut=F + B.position[2] + 2.15, up=(1, 0, 0), swings=p)


def contact(images, columns=2):
    w, h_ = images[0].size
    out = Image.new('RGB', (w * columns, h_ * ((len(images) + columns - 1) // columns)))
    for i, im in enumerate(images):
        out.paste(im, (w * (i % columns), h_ * (i // columns)))
    return out


if __name__ == '__main__':
    folder = p.save()
    if 'pictures' not in sys.argv[1:]:
        problems = sets.clashes(p) + p.check(EYES) + swings.check(p)
        print('\n'.join(problems) or 'every check passed')
        folder = p.save()
    contact(pictures_of(('door', 'layout', 'bench', 'roller'))).save(os.path.join(folder, 'progress.png'))
    for n, im in zip(VIEWS, pictures_of(list(VIEWS), (1600, 1000))):
        im.save(os.path.join(folder, 'tmp', n + '.png'))
    above().save(os.path.join(folder, 'tmp', 'above.png'))
