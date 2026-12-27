"""The float hall of an East Los Santos neighbourhood, where the floats of the yearly summer parade are built. It is the west end
of the long green warehouse las2lnew3_las2 behind the apartment blocks, which nobody could enter. The loading bay on the lane
has two wooden wings that swing open, in a wall of painted boards, and a small door is beside it. The painted gate on the street
side stays shut, and from inside it is the back of the same gate.

    floats      three flat trailers side by side: a sleeping cat, a paper moon with stairs, and in front of the gate this year's
                float, half finished: a swimming pool, because the city has shut the one of the neighbourhood
    west wall   racks of paper flowers, one colour in each crate
    south       the long table where the neighbours fold flowers, the big heads on their rack, the drums of the band,
                and above them one flag for each parade since 1975
    east wall   the work bench with the radio and the glue, a rack of paper rolls, the route of the parade on a map, the prizes and
                painted boards of old floats
    north west  the first float of 1975, a hand cart, under a sheet

Positions are in the frame of the building, which is not turned: +x is east and +y is north, the side of the lane."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import life
import music
import pictures
import scene
import sets
from place import Place

p = Place('ParadeFloats', 'las2lnew3_las2', (2264, -1953), 100620)
B = p.building
rng = random.Random(75)

# ------------------------------------------------------------------------------------------------------------- the measures
F = -3.10                                  # our floor. The lane outside is at -3.17
CL = F + 7.0                               # the ceiling; the roof is at 4.5
X0, X1 = -33.4, -16.2                      # inner faces of the two new walls
Y0, Y1 = -8.75, 8.55                       # inner faces of the two long walls of the building
OUT_S, OUT_N = -9.29, 9.06                 # their outer faces
BAY = 4.148                                # one bay of the painted front
BAYS = (-31.11, -26.96, -22.81, -18.66)    # the middles of the bays that our room has
LOW_W, SILL, HEAD = 3.08, F + 1.32, F + 3.52      # the large windows
TOP_W, TSILL, THEAD = 3.08, F + 5.86, F + 6.72    # the windows under the roof
GATE = (-20.58, -16.82)                    # the loading bay door of the model
GATE_TOP = 0.03
PAINT_Y = 9.45                             # the plane of the painted gate, on its frame
WINGS_X, WINGS_Y, WINGS_HALF = -18.7, 9.39, 1.17   # the two wings of the gate: middle, plane, half of the opening
DOOR = (-25.34, -24.45)                    # the small door, in the pier between two windows

# ------------------------------------------------------------------------------------------------------------- textures
for name, archive, texture in (('pf_conc', 'int_kbsgarage3', 'bow_abattoir_conc2'), ('pf_wall', 'genintwarehsint3', 'lightwallba256'),
                               ('pf_ceil', 'genintwarehsint3', 'sjmlawarwall5'), ('pf_wood', 'cj_kitchen', 'cj_wood1'),
                               ('pf_gate', 'vgsewrehse', 'loadingdoorclean')):
    p.texture(name, like=(archive, texture))
p.texture('pf_plain', Image.new('RGB', (8, 8), (236, 236, 236)), plain=True)


def font(size, name='ariblk'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def petals():
    """Rows of round petals of tissue paper, one over the other, in pale grey. The colour of each part comes from its points."""
    im = Image.new('RGB', (128, 128), (196, 196, 196))
    d = ImageDraw.Draw(im)
    r = random.Random(3)
    for row in range(9, -2, -1):
        for k in range(-1, 10):
            x = k * 16 + (8 if row % 2 else 0) + r.randint(-1, 1)
            y = row * 16 + r.randint(-1, 1)
            for dx in (0, 128):          # the picture repeats
                for dy in (-128, 0, 128):
                    s = r.randint(228, 255)
                    d.ellipse((x + dx - 10, y + dy - 8, x + dx + 10, y + dy + 13), fill=(s, s, s), outline=(170, 170, 170))
                    d.line((x + dx, y + dy - 2, x + dx, y + dy + 9), fill=(s - 40,) * 3)
    return im


def newsprint():
    """Torn strips of newspaper, pasted over one another: the first skin of a float."""
    im = Image.new('RGB', (128, 128), (196, 190, 174))
    r = random.Random(8)
    for _ in range(70):
        w, h = r.randint(34, 60), r.randint(12, 24)
        strip = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(strip)
        s = r.randint(176, 226)
        d.polygon([(1, 2), (w // 2, 0), (w - 1, 3), (w - 3, h - 2), (w // 3, h - 1), (0, h - 4)], fill=(s, s - 4, s - 20, 255))
        for y in range(5, h - 3, 4):
            x = 4
            while x < w - 6:
                n = r.randint(3, 9)
                d.line((x, y, min(x + n, w - 5), y), fill=(96, 92, 86, 255))
                x += n + 3
        strip = strip.rotate(r.uniform(-60, 60), expand=True)
        x, y = r.randrange(128), r.randrange(128)
        for dx in (-128, 0, 128):
            for dy in (-128, 0, 128):
                im.paste(strip, (x + dx - strip.width // 2, y + dy - strip.height // 2), strip)
    return im


def wire():
    """Chicken wire: a net of six-sided holes, see-through between the wires."""
    im = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    a = 256 / 12                                # the holes repeat
    h = 256 / 7
    for row in range(-1, 9):
        for k in range(-1, 9):
            x, y = k * 32 + (16 if row % 2 else 0), row * 256 / 8
            hexagon = [(x, y - 21), (x + 16, y - 11), (x + 16, y + 11), (x, y + 21), (x - 16, y + 11), (x - 16, y - 11), (x, y - 21)]
            d.line(hexagon, fill=(150, 156, 164, 255), width=3)
    return im


p.texture('pf_petal', petals(), plain=True)
p.texture('pf_news', newsprint(), plain=True)
p.texture('pf_wire', wire(), plain=True)
sets.glass(p)


def cloth():
    rng_ = np.random.default_rng(6)
    x, y = np.meshgrid(np.arange(128), np.arange(128))
    folds = 16 * np.sin((x + 7 * np.sin(y / 21)) * 2 * math.pi / 43) + 7 * np.sin((x - y * 0.4) * 2 * math.pi / 64)
    weave = 9 * ((x % 3 == 0) ^ (y % 3 == 0)) + rng_.normal(0, 4, (128, 128))
    return Image.fromarray(np.clip(222 + folds + weave, 0, 255).astype(np.uint8)).convert('RGB')


def painted_wood():
    rng_ = np.random.default_rng(7)
    grain = np.repeat(rng_.normal(0, 13, (128, 8)), 16, axis=1)
    x = np.arange(128)[None, :] + 3 * np.sin(np.arange(128)[:, None] / 17)
    grain = grain + 12 * np.sin(x * 2 * math.pi / 11) - 38 * (np.arange(128)[:, None] % 42 == 0)
    return Image.fromarray(np.clip(228 + grain, 0, 255).astype(np.uint8)).convert('RGB')


p.texture('pf_cloth', cloth(), plain=True)
p.texture('pf_paint', painted_wood(), plain=True)

INK, PAPER, RED, BLUE, CREAM, WHITE = (36, 32, 30), (236, 230, 212), (176, 40, 34), (30, 50, 120), (240, 232, 206), (255, 255, 255)

# All signs, notes and flags share two pictures. name -> (number of the picture, x, y, width, height)
sheets = [Image.new('RGB', (1024, 1024), CREAM) for _ in range(2)]
CELLS = {}


def cell(name, n, x, y, image):
    sheets[n].paste(image, (x, y))
    CELLS[name] = (n, x, y, image.width, image.height)


def card(w, h, ground, lines, border=None):
    """lines: (text, height of its middle, size of the letters, colour, font)."""
    im = Image.new('RGB', (w, h), ground)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, w // 90))
    for text, at, size, colour, face in lines:
        f = font(size, face)
        while d.textlength(text, font=f) > w * 0.9:
            f = font(f.size - 1, face)
        d.text((w / 2, at), text, font=f, fill=colour, anchor='mm')
    return im


cell('hall', 0, 0, 0, card(1024, 160, (38, 98, 96), [('EAST SIDE FLOAT HALL', 66, 72, CREAM, 'impact'),
                                                      ('SUMMER PARADE - EVERY YEAR SINCE 1975', 132, 30, (246, 196, 80), 'arialbd')], CREAM))
cell('pool', 0, 0, 164, card(1024, 176, (30, 120, 176), [('OPEN OUR POOL!', 92, 130, WHITE, 'impact')], WHITE))
cell('cat', 0, 0, 344, card(512, 160, CREAM, [('DO NOT WAKE', 52, 56, BLUE, 'Inkfree'), ('BEFORE SATURDAY', 112, 44, BLUE, 'Inkfree')], BLUE))
cell('moon', 0, 516, 344, card(508, 96, (40, 40, 92), [('GOODNIGHT, EAST SIDE', 50, 40, (246, 214, 110), 'impact')], (246, 214, 110)))
cell('note1', 0, 0, 508, card(248, 280, (248, 238, 160), [(t, 46 + 54 * k, 30, INK, 'Inkfree') for k, t in enumerate(
    ('A parade', 'is not a', 'protest.', '', '- Hector'))]))
cell('note2', 0, 252, 508, card(248, 280, (246, 214, 224), [(t, 40 + 50 * k, 28, BLUE, 'Inkfree') for k, t in enumerate(
    ('Our kids cool', 'off at a hydrant,', 'Hector. The pool', 'goes on the float.', '- Rosa'))]))
cell('cart', 0, 504, 508, card(320, 208, (226, 208, 170), [('1975. The first one.', 44, 30, INK, 'Inkfree'), ("Mrs. Ortega's cart.", 90, 30, INK, 'Inkfree'),
                                                        ('We were nine people.', 136, 26, INK, 'Inkfree'), ('DO NOT THROW AWAY', 180, 26, RED, 'ariblk')]))
cell('glue', 0, 828, 508, card(192, 128, (232, 228, 214), [('GLUE', 46, 52, RED, 'ariblk'), ('flour + water', 98, 24, INK, 'Inkfree')], INK))
cell('band', 0, 0, 792, card(232, 232, (236, 228, 204), [('EAST SIDE', 82, 38, RED, 'impact'), ('* * *', 118, 30, INK, 'ariblk'),
                                                     ('MARCHING BAND', 154, 30, BLUE, 'impact')]))
cell('jobs', 0, 236, 792, card(400, 232, PAPER, [('SATURDAY - ALL HANDS', 30, 30, RED, 'ariblk'), ('Pool: paper + paint  ALL', 76, 30, INK, 'Inkfree'),
                                             ('Cat: new whisker  Benny', 116, 30, INK, 'Inkfree'), ('Moon: tighten stairs  Lou', 156, 30, INK, 'Inkfree'),
                                             ('Coffee  Mrs. Tran', 196, 30, INK, 'Inkfree')], INK))

# The route of the parade on the map of the game.
MAP_LOW, MAP_HIGH, MAP = (2130, -2040), (2630, -1540), (512, 512)
chart = Image.blend(pictures.state_map(MAP_LOW, MAP_HIGH, MAP).convert('RGB'), Image.new('RGB', MAP, (236, 224, 190)), 0.3)
d = ImageDraw.Draw(chart)
route = [(2244, -1940), (2222, -1935), (2218, -1896), (2320, -1892), (2410, -1892), (2414, -1742), (2334, -1732), (2222, -1732), (2216, -1810), (2220, -1890)]
on = [pictures.on_map(x, y, MAP_LOW, MAP_HIGH, MAP) for x, y in route]
d.line(on, fill=(196, 30, 24), width=8, joint='curve')
for text, (x, y), colour in (('START', (2262, -1968), (30, 90, 40)), ('THE POOL', (2430, -1736), BLUE), ("MRS. O'S PORCH", (2330, -1868), (110, 40, 110)),
                             ('PARK', (2250, -1710), (30, 90, 40))):
    u, v = pictures.on_map(x, y, MAP_LOW, MAP_HIGH, MAP)
    f = font(26)
    w = d.textlength(text, font=f)
    u = min(max(u, w / 2 + 14), MAP[0] - w / 2 - 14)
    d.rectangle((u - w / 2 - 6, v - 18, u + w / 2 + 6, v + 18), fill=CREAM, outline=colour, width=3)
    d.text((u, v), text, font=f, fill=colour, anchor='mm')
d.rectangle((0, 0, 511, 54), fill=(38, 98, 96))
d.text((256, 28), 'THE ROUTE 1992', font=font(34, 'impact'), fill=CREAM, anchor='mm')
p.texture('pf_map', chart)

# One flag for each parade, 1975 to 1991. The one of 1992 is still on the table.
FLAGS = [((176, 44, 36), (240, 200, 60)), ((30, 90, 150), (236, 232, 214)), ((46, 128, 70), (246, 208, 80)), ((130, 50, 130), (244, 170, 190)),
         ((222, 112, 30), (250, 230, 170)), ((28, 120, 130), (250, 250, 236)), ((188, 40, 90), (246, 196, 70)), ((50, 58, 110), (150, 200, 240))]
for k, year in enumerate(range(1975, 1993)):
    back, front = FLAGS[k % len(FLAGS)]
    im = Image.new('RGB', (112, 176), back)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 111, 14), fill=front)
    kind = k % 4
    if kind == 0:
        d.ellipse((26, 30, 86, 90), fill=front)
    elif kind == 1:
        d.polygon([(56, 24), (90, 60), (56, 96), (22, 60)], fill=front)
    elif kind == 2:
        d.polygon([(56 + 36 * math.sin(i * math.pi / 5) * (1 if i % 2 == 0 else 0.45), 62 - 36 * math.cos(i * math.pi / 5) * (1 if i % 2 == 0 else 0.45))
                   for i in range(10)], fill=front)
    else:
        for y in (32, 56, 80):
            d.polygon([(8, y), (32, y + 12), (56, y), (80, y + 12), (104, y), (104, y + 12), (80, y + 24), (56, y + 12), (32, y + 24), (8, y + 12)], fill=front)
    d.text((56, 132), str(year), font=font(40, 'impact'), fill=WHITE, anchor='mm', stroke_width=2, stroke_fill=INK)
    cell('f%d' % year, 1, (k % 9) * 113, (k // 9) * 180, im)


def old_board(year, name, ground, draw):
    """A painted board that was on the side of a float of another year."""
    im = Image.new('RGB', (320, 240), ground)
    d = ImageDraw.Draw(im)
    draw(d)
    d.rectangle((0, 0, 319, 239), outline=CREAM, width=9)
    d.rectangle((0, 174, 319, 239), fill=CREAM)
    d.text((160, 194), name, font=font(30, 'impact'), fill=INK, anchor='mm')
    d.text((160, 222), str(year), font=font(22, 'impact'), fill=RED, anchor='mm')
    return im


def whale(d):
    d.ellipse((50, 60, 235, 160), fill=(120, 190, 226))
    d.polygon([(225, 110), (290, 58), (272, 112), (292, 156)], fill=(120, 190, 226))
    d.ellipse((86, 86, 102, 102), fill=INK)
    d.arc((66, 96, 140, 140), 20, 150, fill=INK, width=5)
    for x in (112, 138, 164):
        d.line((138, 60, x, 22), fill=WHITE, width=7)


def sunflower(d):
    d.line((160, 90, 160, 174), fill=(46, 128, 70), width=14)
    for i in range(12):
        a = i * math.pi / 6
        d.ellipse((160 + 52 * math.cos(a) - 24, 84 + 52 * math.sin(a) - 24, 160 + 52 * math.cos(a) + 24, 84 + 52 * math.sin(a) + 24), fill=(248, 200, 40))
    d.ellipse((116, 40, 204, 128), fill=(130, 76, 36))


def rocket(d):
    d.polygon([(160, 16), (196, 70), (196, 140), (124, 140), (124, 70)], fill=(236, 236, 228))
    d.polygon([(124, 104), (86, 156), (124, 140)], fill=RED)
    d.polygon([(196, 104), (234, 156), (196, 140)], fill=RED)
    d.ellipse((140, 64, 180, 104), fill=(70, 140, 200))
    d.polygon([(134, 142), (160, 172), (186, 142)], fill=(246, 150, 40))
    for x, y in ((40, 40), (66, 118), (262, 46), (280, 120), (236, 24)):
        d.ellipse((x, y, x + 8, y + 8), fill=CREAM)


for k, (year, name, ground, draw) in enumerate(((1978, 'THE WHALE', (30, 60, 110), whale), (1983, 'THE SUNFLOWER', (90, 160, 200), sunflower),
                                                (1987, 'TO THE MOON', (38, 34, 80), rocket))):
    cell('board%d' % k, 1, k * 324, 364, old_board(year, name, ground, draw))


def ribbons():
    """The ribbons that the hall has won, pinned on green felt."""
    im = Image.new('RGB', (256, 320), (48, 96, 72))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 255, 319), outline=(170, 130, 86), width=10)
    d.text((128, 36), 'PRIZES', font=font(32, 'impact'), fill=CREAM, anchor='mm')
    for k, (colour, place_, year) in enumerate((((40, 80, 180), '1st', 1979), ((190, 40, 40), '2nd', 1981), ((40, 80, 180), '1st', 1984),
                                                ((232, 190, 50), '3rd', 1986), ((190, 40, 40), '2nd', 1989), ((236, 236, 228), '4th', 1991))):
        x, y = 50 + (k % 3) * 78, 100 + (k // 3) * 116
        d.polygon([(x - 18, y), (x - 26, y + 66), (x - 12, y + 54), (x - 2, y + 66), (x, y)], fill=colour)
        d.polygon([(x, y), (x + 2, y + 66), (x + 12, y + 54), (x + 26, y + 66), (x + 18, y)], fill=colour)
        d.ellipse((x - 30, y - 30, x + 30, y + 30), fill=colour)
        d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=CREAM)
        d.text((x, y - 4), place_, font=font(17), fill=INK, anchor='mm')
        d.text((x, y + 44), str(year), font=font(15), fill=INK if k == 5 else WHITE, anchor='mm')
    return im


cell('ribbons', 1, 0, 608, ribbons())
cell('summers', 1, 0, 932, card(1024, 90, (176, 44, 36), [('SEVENTEEN SUMMERS ON THE STREET', 46, 52, CREAM, 'impact')], CREAM))
for n, im in enumerate(sheets):
    p.texture('pf_signs%d' % n, im)

# ------------------------------------------------------------------------------------------------------------- the building
# The gate, the small door and every window of our part go out of the building.
windows = [(bay - w / 2, bay + w / 2, z0, z1) for bays, w, z0, z1 in (((BAYS[0], BAYS[1], BAYS[2]), LOW_W, SILL, HEAD), (BAYS, TOP_W, TSILL, THEAD))
           for bay in bays]
north_holes = windows + [(GATE[0], GATE[1], F - 0.3, GATE_TOP), (DOOR[0], DOOR[1], F - 0.3, F + 2.07)]
south_holes = windows
parts, solid = list(B.parts), B.collision
for y0, y1, holes in ((8.3, 9.6, north_holes), (-9.6, -8.6, south_holes)):
    for a, b, z0, z1 in holes:
        parts = [cut.part(q, (a + 0.002, y0, z0 + 0.002), (b - 0.002, y1, z1 - 0.002)) for q in parts]
        solid = cut.collision(solid, (a, y0, max(z0, F - 0.01)), (b, y1, z1))
solid = cut.collision(solid, (X0, Y0, F - 0.01), (X1, Y1, CL))
p.change_building(parts, solid)
B = p.building

S = sets.Set(p, 'hall', (0, 0, 0), 270, 0)        # turned like this, a set has the coordinates of the building
m = S.mesh
GM = sets.Set(p, 'panes', (0, 0, 0), 270, 0)
g = GM.mesh
CLEAR = sets.CLEAR_GLASS
SUN = np.array((0.35, -0.45, 0.82))


def W(x, y, z):
    return p.world((x, y, z))[0]


def shade(colour, normal):
    n = np.asarray(normal, float)
    k = 0.74 + 0.3 * float(n @ SUN) / (np.linalg.norm(n) or 1)
    return tuple(min(255, int(c * min(k, 1.06))) for c in colour)


def face(points, normal, texture='pf_plain', colour=WHITE, tile=1.0, uv=None, fit=False, shaded=True, light=None):
    m.face(points, normal, texture, shade(colour, normal) if shaded else colour, tile=tile, uv=uv, fit=fit, light=light)


def collide(points):
    t = [(0, k, k + 1) for k in range(1, len(points) - 1)]
    pts = np.asarray(points, float)
    m.collision.add_faces(pts, t, 4)
    m.collision.add_faces(pts, [q[::-1] for q in t], 4)


def block(low, high):
    m.solid(tuple(low), tuple(high))


def box(low, high, texture='pf_plain', colour=WHITE, skip='', solid=False, tile=1.0):
    """A box with a little shade on each side. Its bottom is left out when nobody can see it."""
    if low[2] < F + 1.2 and 'z' not in skip:
        skip += 'z'
    for i, letter in enumerate('xXyYzZ'):
        if letter in skip:
            continue
        axis, side = divmod(i, 2)
        a, b = [k for k in range(3) if k != axis]
        c = np.tile(np.array(low, float), (4, 1))
        c[:, axis] = (low, high)[side][axis]
        c[:, a] = [low[a], high[a], high[a], low[a]]
        c[:, b] = [low[b], low[b], high[b], high[b]]
        n = np.zeros(3)
        n[axis] = 2 * side - 1
        face(c, n, texture, colour, tile)
    if solid:
        block(low, high)


def rod(a, b, radius, colour=WHITE, texture='pf_plain', sides=4, caps=None, end=None):
    """caps: whether both ends are closed. None closes the ends that are thick enough to see."""
    if caps is None:
        caps = 0.02 <= radius < 0.1 and texture != 'pf_wire'
    m.rod(a, b, radius, texture, colour, sides=sides, caps=caps, end_radius=end)


def wall(axis, at, a0, a1, z0, z1, facing, texture, holes=(), tile=2.5, colour=WHITE, solid=True):
    """An upright wall at `at` of axis 0 or 1, from a0 to a1 along the other axis, with holes (a0, a1, z0, z1)."""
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
            m.face(c, n, texture, colour, tile=tile)
            if solid:
                collide(c)


def flat(x0, x1, y0, y1, z, up, texture, tile=2.0, colour=WHITE, solid=False, step=4.4):
    for i in np.arange(x0, x1 - 1e-6, step):
        for j in np.arange(y0, y1 - 1e-6, step):
            q = [(i, j, z), (min(i + step, x1), j, z), (min(i + step, x1), min(j + step, y1), z), (i, min(j + step, y1), z)]
            m.face(q, (0, 0, up), texture, colour, tile=tile)
            if solid:
                collide(q)


def sign(name, centre, width, normal, height=None):
    """A sign or a paper that is read from the side that `normal` points to."""
    n, x, y, w, h = CELLS[name]
    height = height or width * h / w
    normal = np.asarray(normal, float)
    right = np.cross((0, 0, 1), normal)
    right /= np.linalg.norm(right)
    up = np.cross(normal, right)
    c = np.asarray(centre, float)
    q = [c + right * sx * width / 2 + up * sz * height / 2 for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    u0, v0, u1, v1 = (x + 0.5) / 1024, (y + 0.5) / 1024, (x + w - 0.5) / 1024, (y + h - 0.5) / 1024
    m.face(q, normal, 'pf_signs%d' % n, WHITE, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=1.0)


def ball(centre, radii, colour, texture='pf_petal', nu=10, nv=6, tile=0.7, stripes=None, low=0.0, turn=0.0):
    """An egg shape. stripes: (every how many rings around, colour). low: the share at the bottom that is left out."""
    c, r = np.asarray(centre, float), np.asarray(radii, float)
    a = math.radians(turn)
    rows = np.array(((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1)))
    lats = np.linspace(-math.pi / 2 + low * math.pi, math.pi / 2, nv + 1)
    lons = np.linspace(0, 2 * math.pi, nu + 1)
    point = lambda lon, lat: c + (r * (math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat))) @ rows
    around, down = 2 * math.pi * max(r[0], r[1]) / tile, math.pi * r.mean() / tile
    for j, (l0, l1) in enumerate(zip(lats, lats[1:])):
        for i, (o0, o1) in enumerate(zip(lons, lons[1:])):
            corners = [point(o0, l0), point(o1, l0), point(o1, l1), point(o0, l1)]
            uv = [(o / (2 * math.pi) * round(around), -(lat / math.pi) * down) for o, lat in ((o0, l0), (o1, l0), (o1, l1), (o0, l1))]
            if j == nv - 1:
                corners, uv = corners[:3], uv[:3]
            mid = (o0 + o1) / 2, (l0 + l1) / 2
            normal = ((math.cos(mid[1]) * math.cos(mid[0]), math.cos(mid[1]) * math.sin(mid[0]), math.sin(mid[1])) / r) @ rows
            here = stripes[1] if stripes and i % stripes[0] == 0 and j >= 2 else colour
            face(corners, normal, texture, here, uv=uv)


def tube(path, radii, colour, sides=7, texture='pf_petal', stripes=None):
    """A bent round shape through the points of a path, closed at both ends."""
    path = np.asarray(path, float)
    rings = []
    for k, (q, r) in enumerate(zip(path, radii)):
        along = path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)]
        along /= np.linalg.norm(along)
        side = np.cross(along, (0, 0, 1) if abs(along[2]) < 0.9 else (1, 0, 0))
        side /= np.linalg.norm(side)
        other = np.cross(side, along)
        rings.append([q + r * (math.cos(t) * side + math.sin(t) * other) for t in np.arange(sides) * 2 * math.pi / sides])
    length = 0.0
    for k in range(len(path) - 1):
        step = np.linalg.norm(path[k + 1] - path[k])
        for i in range(sides):
            j = (i + 1) % sides
            c = [rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]]
            out = sum(c) / 4 - (path[k] + path[k + 1]) / 2
            here = stripes if stripes and k % 2 else colour
            face(c, out, texture, here, uv=[(i / sides * 2, length), ((i + 1) / sides * 2, length), ((i + 1) / sides * 2, length + step / 0.7),
                                            (i / sides * 2, length + step / 0.7)])
        length += step / 0.7
    for ring, k, other in ((rings[0], 0, 1), (rings[-1], -1, -2)):
        face(ring, path[k] - path[other], texture, colour, 0.7)


def vessel(at, height, radius, level, colour, filling, sides):
    """An open pot or cup with paint, glue or coffee in it, up to `level` over its bottom."""
    m.vessel(at, height, radius, radius, level, colour, filling, 'pf_plain', sides=sides)


def circle(x, y, z, radius, sides=10):
    """The corners of an upright rod() at a height."""
    return [(x - radius * math.sin(a), y + radius * math.cos(a), z) for a in np.arange(sides) * 2 * math.pi / sides]


def flat_ring(x, y, z, inner, outer, colour, sides=10):
    """A flat ring that looks up."""
    points = [(q := circle(x, y, z, radius, sides)) + q[:1] for radius in (inner, outer)]
    for a, b, c, d_ in zip(points[0], points[1], points[1][1:], points[0][1:]):
        face([a, b, c, d_], (0, 0, 1), colour=colour, shaded=False)


def cone(base, tip, radius, colour, sides=4, texture='pf_plain', closed=False):
    base, tip = np.asarray(base, float), np.asarray(tip, float)
    axis = (tip - base) / np.linalg.norm(tip - base)
    u = np.cross(axis, (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(axis, u)
    ring = [base + radius * (math.cos(t) * u + math.sin(t) * v) for t in (np.arange(sides) + 0.5) * 2 * math.pi / sides]
    for i in range(sides):
        a, b = ring[i], ring[(i + 1) % sides]
        face([a, b, tip], (a + b) / 2 - base + axis * radius * 0.3, texture, colour, 0.5)
    if closed:
        face(ring, -axis, texture, colour, 0.5)


def prism(outline, x0, x1, colour, texture='pf_petal', rim=None, mid=None):
    """A flat shape in the plane of y and z, from x0 to x1. outline: (y, z) around. mid: a point from which one sees the whole outline,
    by default the mean of its corners."""
    mid = np.mean(outline, axis=0) if mid is None else np.asarray(mid, float)
    for x, facing in ((x0, -1), (x1, 1)):
        for a, b in zip(outline, outline[1:] + outline[:1]):
            face([(x, *mid), (x, *a), (x, *b)], (facing, 0, 0), texture, colour, 0.6)
    for a, b in zip(outline, outline[1:] + outline[:1]):
        out = np.array((0, (a[0] + b[0]) / 2 - mid[0], (a[1] + b[1]) / 2 - mid[1]))
        face([(x0, *a), (x1, *a), (x1, *b), (x0, *b)], out, texture, rim or colour, 0.6)


def star(centre, radius, colour, thick=0.08):
    x, y, z = centre
    outline = [(y + radius * (1 if i % 2 == 0 else 0.45) * math.sin(i * math.pi / 5), z + radius * (1 if i % 2 == 0 else 0.45) * math.cos(i * math.pi / 5))
               for i in range(10)]
    prism(outline, x - thick / 2, x + thick / 2, colour)


def flower(at, radius, colour):
    """A paper flower: a low round heap of petals."""
    x, y, z = at
    ring = [(x + radius * math.cos(a), y + radius * math.sin(a), z) for a in np.arange(5) * 2 * math.pi / 5 + rng.random()]
    top = (x, y, z + radius * 0.75)
    for a, b in zip(ring, ring[1:] + ring[:1]):
        normal = np.cross(np.subtract(b, a), np.subtract(top, a))
        face([a, b, top], normal, 'pf_petal', colour, uv=[(0.1, 0.6), (0.45, 0.6), (0.27, 0.3)])


# ------------------------------------------------------------------------------------------------------------- the shell
UPPER, DADO, FRAME = (226, 220, 204), (84, 138, 132), (60, 104, 80)
flat(X0, X1, Y0, Y1, F, 1, 'pf_conc', 4.0, (200, 196, 186), solid=True)
flat(X0, X1, Y0, Y1, CL, -1, 'pf_ceil', 3.0, (172, 170, 164))
for axis, at, a0, a1, facing, holes in ((1, Y0, X0, X1, 1, south_holes), (1, Y1, X0, X1, -1, north_holes),
                                        (0, X0, Y0, Y1, 1, ()), (0, X1, Y0, Y1, -1, ())):
    wall(axis, at, a0, a1, F, F + 1.25, facing, 'pf_plain', holes, tile=2.0, colour=DADO)
    wall(axis, at, a0, a1, F + 1.25, CL, facing, 'pf_wall', holes, tile=3.0, colour=UPPER)
# Steel girders under the roof, with their struts.
for y in (-4.4, 0.0, 4.2):
    box((X0, y - 0.07, CL - 0.16), (X1, y + 0.07, CL), 'pf_plain', (96, 100, 108), skip='Zx X')
    box((X0, y - 0.04, CL - 0.62), (X1, y + 0.04, CL - 0.54), 'pf_plain', (96, 100, 108), skip='x X')
    xs = np.linspace(X0, X1, 11)
    for k, (a, b) in enumerate(zip(xs, xs[1:])):
        rod((a, y, CL - (0.14 if k % 2 else 0.58)), (b, y, CL - (0.58 if k % 2 else 0.14)), 0.028, (110, 114, 122), sides=3)
# Strings of small paper flags across the hall.
for n, y in enumerate((-2.4, 2.6)):
    xs = np.linspace(X0 + 0.02, X1 - 0.02, 33)
    hang = lambda x: CL - 0.9 - 0.55 * math.sin((x - X0) / (X1 - X0) * math.pi)
    for k, (a, b) in enumerate(zip(xs, xs[1:])):
        za, zb, mid = hang(a), hang(b), (a + b) / 2
        colour = [(206, 52, 44), (236, 188, 48), (56, 140, 88), (44, 110, 180), (214, 108, 160)][(k + n) % 5]
        corners = [(a + 0.06, y, za), (b - 0.06, y, zb), (mid, y, (za + zb) / 2 - 0.3)]
        for facing in (1, -1):
            face(corners, (0, facing, 0), colour=colour)
    for a, b in zip(xs[::4], xs[4::4]):
        rod((a, y, hang(a) + 0.01), (b, y, hang(b) + 0.01), 0.008, (60, 56, 52), sides=3)

# ------------------------------------------------------------------------------------------------------------- the windows
for bay in BAYS[:3]:
    sets.window(p, (bay, Y1, F), 270, width=LOW_W - 0.006, sill=SILL - F, height=HEAD - SILL - 0.006, wall=OUT_N - Y1, panes=4, frame=FRAME,
                drapes=None, opening=False, seed=int(-bay))
    sets.window(p, (bay, Y0, F), 90, width=LOW_W - 0.006, sill=SILL - F, height=HEAD - SILL - 0.006, wall=Y0 - OUT_S, panes=4, frame=FRAME,
                drapes=None, opening=False, seed=int(-bay) + 1)
for y_in, y_out in ((Y1, OUT_N), (Y0, OUT_S)):
    way = 1 if y_out > y_in else -1
    for bay in BAYS:
        a, b = bay - TOP_W / 2, bay + TOP_W / 2
        for x, facing in ((a, 1), (b, -1)):
            wall(0, x, min(y_in, y_out), max(y_in, y_out), TSILL, THEAD, facing, 'pf_plain', colour=(188, 182, 168), solid=False)
        flat(a, b, min(y_in, y_out), max(y_in, y_out), TSILL, 1, 'pf_plain', 1.0, (200, 196, 184))
        flat(a, b, min(y_in, y_out), max(y_in, y_out), THEAD, -1, 'pf_plain', 1.0, (150, 146, 136))
        mid = y_in + way * 0.3
        for x in (a, a + TOP_W / 3, a + 2 * TOP_W / 3, b - 0.06):
            box((x, mid - 0.025, TSILL), (x + 0.06, mid + 0.025, THEAD), 'pf_plain', FRAME, skip='zZ')
        for z in (TSILL, THEAD - 0.06):
            box((a, mid - 0.025, z), (b, mid + 0.025, z + 0.06), 'pf_plain', FRAME, skip='xX')
        g.face([(a, mid, TSILL), (b, mid, TSILL), (b, mid, THEAD), (a, mid, THEAD)], (0, -way, 0), CLEAR, fit=True, light=1.0)
        g.solid((a, mid - 0.02, TSILL), (b, mid + 0.02, THEAD))
for y_in, y_out in ((Y1, OUT_N), (Y0, OUT_S)):
    for bay, z0, z1, w in [(b, SILL, HEAD, LOW_W) for b in BAYS[:3]] + [(b, TSILL, THEAD, TOP_W) for b in BAYS]:
        p.opening((bay - w / 2, min(y_in, y_out), z0), (bay + w / 2, max(y_in, y_out), z1), axis=1)

# ------------------------------------------------------------------------------------------------------------- the gates
STEEL, DARK = (150, 154, 162), (64, 66, 72)
# The gate: two wooden wings that swing both ways, in a wall of painted boards that fills the rest of the loading bay.
for x, facing in ((GATE[0], 1), (GATE[1], -1)):
    wall(0, x + 0.004 * facing, Y1, PAINT_Y, F - 0.07, GATE_TOP, facing, 'pf_conc', colour=(132, 130, 124))
BOARDS = (86, 132, 116)
for x in (GATE[0], GATE[1]):            # posts where the sides of the hole meet the wall
    box((x - 0.06, Y1 - 0.09, F), (x + 0.06, Y1 + 0.02, GATE_TOP + 0.08), 'pf_paint', BOARDS, skip='')
box((GATE[0] - 0.06, Y1 - 0.09, GATE_TOP - 0.02), (GATE[1] + 0.06, Y1 + 0.02, GATE_TOP + 0.08), 'pf_paint', BOARDS, skip='')
for low, high in (((GATE[0], WINGS_Y - 0.03, F), (WINGS_X - WINGS_HALF, WINGS_Y + 0.06, GATE_TOP)),
                  ((WINGS_X + WINGS_HALF, WINGS_Y - 0.03, F), (GATE[1], WINGS_Y + 0.06, GATE_TOP)),
                  ((WINGS_X - WINGS_HALF, WINGS_Y - 0.03, F + 2.16), (WINGS_X + WINGS_HALF, WINGS_Y + 0.06, GATE_TOP))):
    box(low, high, 'pf_paint', BOARDS, solid=True, tile=1.1, skip='')
flat(GATE[0], GATE[1], Y1, PAINT_Y, GATE_TOP, -1, 'pf_paint', 1.1, (70, 108, 96))
flat(GATE[0], GATE[1], Y1, PAINT_Y, F, 1, 'pf_conc', 1.5, (150, 148, 140), solid=True)
m.face([(GATE[0], PAINT_Y, F - 0.185), (GATE[1], PAINT_Y, F - 0.185), (GATE[1], PAINT_Y, F), (GATE[0], PAINT_Y, F)],
       (0, 1, 0), 'pf_conc', (120, 118, 112))
# The gate on the street side stays shut: from inside we see the back of the same shutter in its guides.
m.face([(GATE[0], Y0 + 0.012, F), (GATE[1], Y0 + 0.012, F), (GATE[1], Y0 + 0.012, GATE_TOP), (GATE[0], Y0 + 0.012, GATE_TOP)], (0, 1, 0),
       'pf_gate', (168, 170, 180), uv=[(1, 1), (0, 1), (0, 0), (1, 0)])
for x in (GATE[0] - 0.1, GATE[1]):
    box((x, Y0, F), (x + 0.1, Y0 + 0.09, GATE_TOP + 0.1), 'pf_plain', DARK, skip='y')
box((GATE[0] - 0.1, Y0, GATE_TOP), (GATE[1] + 0.1, Y0 + 0.12, GATE_TOP + 0.16), 'pf_plain', DARK, skip='y')
# The small door: the sides of its hole through the wall.
for x, facing in ((DOOR[0], 1), (DOOR[1], -1)):
    wall(0, x, Y1, OUT_N, F - 0.07, F + 2.07, facing, 'pf_conc', colour=(132, 130, 124))
flat(DOOR[0], DOOR[1], Y1, OUT_N, F + 2.07, -1, 'pf_plain', 1.0, (90, 92, 98))
flat(DOOR[0], DOOR[1], Y1, OUT_N + 0.02, F, 1, 'pf_conc', 1.0, (150, 148, 140), solid=True)
m.face([(DOOR[0], OUT_N + 0.02, F - 0.3), (DOOR[1], OUT_N + 0.02, F - 0.3), (DOOR[1], OUT_N + 0.02, F), (DOOR[0], OUT_N + 0.02, F)],
       (0, 1, 0), 'pf_conc', (120, 118, 112))
for low, high in (((DOOR[0] - 0.09, OUT_N, F - 0.03), (DOOR[0], OUT_N + 0.035, F + 2.16)), ((DOOR[1], OUT_N, F - 0.03), (DOOR[1] + 0.09, OUT_N + 0.035, F + 2.16)),
                  ((DOOR[0], OUT_N, F + 2.07), (DOOR[1], OUT_N + 0.035, F + 2.16))):
    box(low, high, 'pf_plain', FRAME, skip='y')
# ------------------------------------------------------------------------------------------------------------- the floats
def trailer(x, y0, y1, skirt, trim):
    """A flat trailer from y0 to y1, its draw bar to the north, with four wheels and a fringe of paper around it."""
    w, deck = 1.1, F + 0.78
    box((x - w, y0, F + 0.62), (x + w, y1, deck), 'pf_wood', (170, 138, 100), skip='', tile=1.2)
    for side in (-1, 1):
        for y in (y0 + 0.85, y1 - 0.85):
            rod((x + side * (w - 0.3), y, F + 0.33), (x + side * (w - 0.04), y, F + 0.33), 0.33, (34, 32, 32), sides=8, caps=True)
            face([(x + side * (w - 0.035) , y + 0.15 * math.cos(a), F + 0.33 + 0.15 * math.sin(a)) for a in np.arange(6) * math.pi / 3],
                 (side, 0, 0), colour=(170, 172, 176))
    for y in (y0 + 0.85, y1 - 0.85):
        rod((x - w + 0.2, y, F + 0.33), (x + w - 0.2, y, F + 0.33), 0.05, DARK)
    for a, b, out in (((x - w - 0.03, y0 - 0.03), (x + w + 0.03, y0 - 0.03), (0, -1, 0)), ((x + w + 0.03, y0 - 0.03), (x + w + 0.03, y1 + 0.03), (1, 0, 0)),
                      ((x + w + 0.03, y1 + 0.03), (x - w - 0.03, y1 + 0.03), (0, 1, 0)), ((x - w - 0.03, y1 + 0.03), (x - w - 0.03, y0 - 0.03), (-1, 0, 0))):
        a, b = np.array(a), np.array(b)
        n = max(1, round(np.linalg.norm(b - a) / 0.55))
        for k in range(n):
            q0, q1 = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
            mid = (q0 + q1) / 2
            colour = skirt if k % 2 else trim
            top, low = deck + 0.02, F + 0.36
            face([(*q0, top), (*q1, top), (*q1, low + 0.1), (*mid, low), (*q0, low + 0.1)], out, 'pf_petal', colour, 0.5)
            face([(*q0, top), (*q1, top), (*q1, low + 0.1), (*mid, low), (*q0, low + 0.1)], np.negative(out), 'pf_plain', (90, 84, 76))
    rod((x, y1, F + 0.66), (x, y1 + 1.0, F + 0.55), 0.05, DARK, sides=5)
    rod((x - 0.6, y1, F + 0.66), (x, y1 + 0.7, F + 0.58), 0.04, DARK)
    rod((x + 0.6, y1, F + 0.66), (x, y1 + 0.7, F + 0.58), 0.04, DARK)
    box((x - 0.12, y1 + 0.94, F + 0.48), (x + 0.12, y1 + 1.12, F + 0.58), 'pf_plain', DARK, skip='')
    block((x - w - 0.04, y0 - 0.04, F), (x + w + 0.04, y1 + 0.04, F + 1.45))
    block((x - 0.15, y1, F), (x + 0.15, y1 + 1.1, F + 0.75))
    return deck


# ---- the sleeping cat
CX = -29.3
Z = trailer(CX, -2.6, 2.4, (64, 70, 150), (236, 226, 190))
ORANGE, STRIPE, CREAMY, PINK = (236, 140, 44), (184, 88, 26), (248, 232, 196), (222, 108, 124)
ball((CX, -0.2, Z + 0.06), (1.06, 1.95, 0.18), (170, 40, 52), nu=12, nv=3, low=0.35)                  # its cushion
ball((CX, -0.45, Z + 0.72), (0.82, 1.2, 0.72), ORANGE, nu=12, nv=7, stripes=(3, STRIPE))
ball((CX, -1.15, Z + 0.62), (0.9, 0.8, 0.6), ORANGE, nu=10, nv=5, stripes=(3, STRIPE))              # the haunches
HY, HZ = 1.05, Z + 0.82
ball((CX, HY, HZ), (0.68, 0.6, 0.55), ORANGE, nu=12, nv=7)
for side in (-1, 1):
    cone((CX + side * 0.42, HY + 0.02, HZ + 0.34), (CX + side * 0.58, HY, HZ + 0.88), 0.25, ORANGE, 4, 'pf_petal')
    cone((CX + side * 0.43, HY + 0.13, HZ + 0.42), (CX + side * 0.55, HY + 0.05, HZ + 0.76), 0.12, PINK, 3)
    ball((CX + side * 0.17, HY + 0.53, HZ - 0.16), (0.2, 0.13, 0.15), CREAMY, nu=8, nv=4)           # the muzzle
    eye = [(CX + side * (0.29 + 0.14 * math.cos(a)), HY + 0.565 - 0.02 * abs(math.cos(a)), HZ + 0.12 - 0.07 * math.sin(a)) for a in np.linspace(0, math.pi, 5)]
    for a, b in zip(eye, eye[1:]):
        rod(a, b, 0.022, (60, 36, 24), sides=3)
    for k, dz in enumerate((0.03, -0.04, -0.11)):
        rod((CX + side * 0.26, HY + 0.62, HZ - 0.16 + dz * 0.6), (CX + side * (0.92 - 0.04 * k), HY + 0.55, HZ - 0.12 + dz * 1.8), 0.007, (250, 246, 232), sides=3)
    ball((CX + side * 0.36, HY + 0.55, Z + 0.22), (0.23, 0.42, 0.18), CREAMY, nu=8, nv=4)             # the paws under its chin
cone((CX, HY + 0.63, HZ - 0.06), (CX, HY + 0.71, HZ - 0.02), 0.08, PINK, 3)
tail = [(CX - 0.3, -1.75, Z + 0.55), (CX + 0.35, -2.1, Z + 0.34), (CX + 0.85, -1.6, Z + 0.3), (CX + 0.92, -0.6, Z + 0.28), (CX + 0.8, 0.3, Z + 0.3),
        (CX + 0.55, 0.85, Z + 0.34)]
tube(tail, (0.26, 0.24, 0.22, 0.2, 0.18, 0.13), ORANGE, sides=8, stripes=STRIPE)
for k, (s, x, y, z) in enumerate(((0.22, -0.1, 1.55, 1.75), (0.32, 0.2, 1.2, 2.15), (0.45, -0.05, 0.7, 2.62))):   # it snores
    for a, b in (((-s / 2, s / 2), (s / 2, s / 2)), ((s / 2, s / 2), (-s / 2, -s / 2)), ((-s / 2, -s / 2), (s / 2, -s / 2))):
        rod((CX + x + a[0], y, Z + z + a[1]), (CX + x + b[0], y, Z + z + b[1]), 0.035, (90, 140, 226), sides=4)
    rod((CX + x, y, Z + 0.95), (CX + x, y, Z + z - s / 2), 0.012, DARK, sides=3)      # the pole in its head
for side, x in ((1, CX + 1.16), (-1, CX - 1.16)):
    sign('cat', (x, -0.2, F + 0.62), 1.5, (side, 0, 0))
block((CX - 0.9, -2.2, Z), (CX + 0.9, 1.8, Z + 1.6))

# ---- the paper moon, with stairs up to its seat
MX = -24.5
Z = trailer(MX, -2.6, 2.4, (32, 40, 96), (110, 140, 214))
YELLOW, GOLD, CLOUD = (250, 214, 90), (232, 168, 44), (232, 236, 250)
moon_y, moon_z, R = 0.45, Z + 2.05, 1.85
angles = np.linspace(math.radians(70), math.radians(320), 13)        # open to the south and up
outer = [(moon_y + R * math.cos(a), moon_z + R * math.sin(a)) for a in angles]
ends = np.array(outer[0]), np.array(outer[-1])
mid_ends = (ends[0] + ends[1]) / 2
towards = mid_ends - (moon_y, moon_z)
centre2 = mid_ends - 0.45 * towards / np.linalg.norm(towards)         # both circles go through the two tips
a0, a1 = [math.atan2(*(e - centre2)[::-1]) for e in ends]
if a1 < a0:
    a1 += 2 * math.pi
r0, r1 = [np.linalg.norm(e - centre2) for e in ends]
inner = [tuple(centre2 + (r0 + (r1 - r0) * t) * np.array((math.cos(a0 + (a1 - a0) * t), math.sin(a0 + (a1 - a0) * t)))) for t in np.linspace(0, 1, 13)]
MOON_C, MOON_S = math.cos(math.radians(30)), math.sin(math.radians(30))


def turned(x, y, z=None):
    """A point of the moon, turned about its upright axis so that people coming in see its face."""
    dx, dy = x - MX, y - moon_y
    at = (MX - 0.07 + dx * MOON_C - dy * MOON_S, moon_y + dx * MOON_S + dy * MOON_C)
    return at if z is None else (*at, z)


def side_of(x, y, z=0.0):
    """A direction of the moon, turned with it."""
    return x * MOON_C - y * MOON_S, x * MOON_S + y * MOON_C, z


for k in range(12):
    a, b, c, d_ = outer[k], outer[k + 1], inner[k + 1], inner[k]
    for x, facing in ((MX - 0.3, -1), (MX + 0.3, 1)):
        corners = (a, b, d_) if k == 11 else (a, b, c, d_)         # at the lower tip the two curves meet in one point
        face([turned(x, *p_) for p_ in corners], side_of(facing, 0), 'pf_petal', YELLOW, 0.6)
    mid = np.add(a, b) / 2 - (moon_y, moon_z)
    face([turned(MX - 0.3, *a), turned(MX + 0.3, *a), turned(MX + 0.3, *b), turned(MX - 0.3, *b)], side_of(0, *mid), 'pf_petal', GOLD, 0.6)
    mid = centre2 - np.add(c, d_) / 2
    face([turned(MX - 0.3, *d_), turned(MX + 0.3, *d_), turned(MX + 0.3, *c), turned(MX - 0.3, *c)], side_of(0, *mid), 'pf_petal', GOLD, 0.6)
for x in (-0.14, 0.14):
    rod(turned(MX + x, moon_y + 0.1, Z), turned(MX + x, moon_y + 0.1, moon_z - R + 0.2), 0.07, (60, 62, 100))
# The stairs from the back of the trailer to the seat in the moon.
seat_y, seat_z = 0.15, Z + 1.2
steps = 6
for k in range(steps):
    y = -2.35 + k * 0.36
    z = Z + (seat_z - Z) * (k + 1) / steps
    box((MX - 0.45, y, z - 0.07), (MX + 0.45, y + 0.38, z), 'pf_petal', (226, 230, 250) if k % 2 else (150, 170, 232), tile=0.5)
for x in (-0.47, 0.47):
    rod((MX + x, -2.4, Z), (MX + x, -2.35 + steps * 0.36, seat_z - 0.05), 0.05, (112, 116, 176), 'pf_paint')
    rod((MX + x, -2.35, Z + 0.9), (MX + x, -0.2, seat_z + 0.9), 0.035, (246, 184, 60), 'pf_paint')
    for y, z in ((-2.35, Z), (-0.2, seat_z)):
        rod((MX + x, y, z), (MX + x, y, z + 0.92), 0.035, (246, 184, 60), 'pf_paint')
box((MX - 0.42, -0.2, seat_z - 0.3), (MX + 0.42, 0.45, seat_z + 0.08), 'pf_petal', (196, 52, 66), tile=0.5, skip='')
for x, y, z, r in ((0, 0.9, 0.22, 0.55), (0.55, 0.45, 0.14, 0.38), (-0.6, 0.55, 0.16, 0.4), (-0.35, 1.45, 0.14, 0.42), (0.5, 1.55, 0.16, 0.36),
                   (0.75, -1.1, 0.08, 0.28), (-0.78, -0.6, 0.08, 0.3)):
    ball((MX + x, y, Z + z), (r * 0.8, r, r * 0.6), CLOUD, nu=7, nv=3, low=0.2)
for x, y, z, r in ((-0.75, 1.9, 2.4, 0.26), (0.75, -1.55, 3.0, 0.3), (-0.8, -1.9, 1.9, 0.22), (0.8, 1.95, 3.4, 0.2), (-0.6, -0.6, 3.7, 0.24)):
    rod((MX + x, y, Z), (MX + x, y, Z + z), 0.018, (60, 62, 100), sides=3)
    star((MX + x, y, Z + z), r, (250, 236, 150))
for side in (-1, 1):
    sign('moon', (MX + side * 1.16, -0.1, F + 0.6), 1.7, (side, 0, 0))
block((MX - 0.5, -2.35, Z), (MX + 0.5, 0.6, seat_z))
for t in np.linspace(-1.1, 1.3, 5):             # the lower half of the moon stands aslant
    bx, by = turned(MX, moon_y + t)
    block((bx - 0.38, by - 0.38, Z), (bx + 0.38, by + 0.38, Z + 1.6))

# ---- this year's float, half finished: the swimming pool
PX = -19.3
Z = trailer(PX, -1.5, 3.3, (40, 130, 190), (230, 238, 244))
TIMBER, BLUEP = (196, 158, 108), (60, 156, 214)
PL, PR, PS, PN, PT = PX - 0.9, PX + 0.9, -0.55, 3.05, Z + 0.72   # the walls of the basin


def panel(a, b, z0, z1, out, stage):
    """One piece of the side of the basin. stage: 'wire', 'news' (the first paper) or 'petal' (ready)."""
    corners = [(*a, z0), (*b, z0), (*b, z1), (*a, z1)]
    long = np.linalg.norm(np.subtract(b, a))
    uv = [(0, (z1 - z0) / 0.6), (long / 0.6, (z1 - z0) / 0.6), (long / 0.6, 0), (0, 0)]
    for facing in (1, -1):
        normal = np.array(out, float) * facing
        if stage == 'wire':
            face(corners, normal, 'pf_wire', WHITE, uv=uv, shaded=False)
        elif stage == 'news':
            face(corners, normal, 'pf_news', WHITE, uv=uv)
        else:
            face(corners, normal, 'pf_petal' if facing > 0 else 'pf_news', BLUEP if facing > 0 else WHITE, uv=uv)


ys = np.linspace(PS, PN, 5)
for x, out, stages in ((PL, (-1, 0, 0), ('petal', 'petal', 'news', 'wire')), (PR, (1, 0, 0), ('petal', 'news', 'wire', 'wire'))):
    for (a, b), stage in zip(zip(ys, ys[1:]), stages):
        panel((x, a), (x, b), Z, PT, out, stage)
    for y in ys:
        box((x - 0.035, y - 0.035, Z), (x + 0.035, y + 0.035, PT + 0.05), 'pf_wood', TIMBER)
    box((x - 0.05, PS, PT - 0.01), (x + 0.05, PN, PT + 0.05), 'pf_wood', TIMBER)
for y, out, stages in ((PS, (0, -1, 0), ('news', 'wire')), (PN, (0, 1, 0), ('petal', 'petal'))):
    for (a, b), stage in zip(((PL, PX), (PX, PR)), stages):
        panel((a, y), (b, y), Z, PT, out, stage)
    box((PL, y - 0.05, PT - 0.01), (PR, y + 0.05, PT + 0.05), 'pf_wood', TIMBER)
# The water: waves of wire across the basin, the northern ones already papered and painted.
waves = np.linspace(PS + 0.05, PN - 0.05, 13)
for k, (a, b) in enumerate(zip(waves, waves[1:])):
    za, zb = PT - 0.18 + 0.11 * (k % 2), PT - 0.18 + 0.11 * ((k + 1) % 2)
    q = [(PL + 0.04, a, za), (PR - 0.04, a, za), (PR - 0.04, b, zb), (PL + 0.04, b, zb)]
    texture, colour = ('pf_wire', WHITE) if k < 6 else ('pf_news', WHITE) if k < 8 else ('pf_petal', BLUEP if k % 2 else (130, 200, 238))
    face(q, (0, za - zb, b - a), texture, colour, uv=[(0, a / 0.6), (3, a / 0.6), (3, b / 0.6), (0, b / 0.6)], shaded=texture != 'pf_wire')
for y in ys[1:4]:
    rod((PL, y, PT - 0.22), (PR, y, PT - 0.22), 0.025, TIMBER)
# A big fish that will jump out of the water: a frame of wire with paper on one side only.
for j, (l0, l1) in enumerate(zip(np.linspace(-1.2, 1.2, 5)[:-1], np.linspace(-1.2, 1.2, 5)[1:])):
    for i in range(8):
        o0, o1 = i * math.pi / 4, (i + 1) * math.pi / 4
        at = lambda o, l: np.array((PX + 0.25 * math.cos(l) * math.cos(o), 1.15 + 0.68 * math.sin(l), PT + 0.42 + 0.36 * math.sin(l) * 0.6 + 0.3 * math.cos(l) * math.sin(o)))
        q = [at(o0, l0), at(o1, l0), at(o1, l1), at(o0, l1)]
        n = sum(q) / 4 - np.array((PX, 1.15 + 0.68 * math.sin((l0 + l1) / 2), PT + 0.42 + 0.22 * math.sin((l0 + l1) / 2)))
        stage = 'wire' if i in (6, 7, 0, 1) and j > 0 else 'petal' if i == 4 and j > 1 else 'news'
        for facing in (1, -1):          # one sees into the fish through the wire, on its back with the paper
            face(q, n * facing, {'wire': 'pf_wire', 'news': 'pf_news', 'petal': 'pf_petal' if facing > 0 else 'pf_news'}[stage],
                 (240, 130, 40) if stage == 'petal' and facing > 0 else WHITE, uv=[(0, 0), (0.6, 0), (0.6, 0.6), (0, 0.6)], shaded=stage != 'wire')
tail_y, tail_z = 0.52, PT + 0.2
prism([(tail_y, tail_z), (tail_y - 0.38, tail_z + 0.34), (tail_y - 0.2, tail_z), (tail_y - 0.36, tail_z - 0.3)], PX - 0.03, PX + 0.03, WHITE, 'pf_news',
      mid=(tail_y - 0.1, tail_z))
ball((PX - 0.17, 1.6, PT + 0.66), (0.05, 0.07, 0.07), (30, 30, 30), 'pf_plain', nu=6, nv=3)
# The diving tower at the back, with its board and a ladder.
for x in (PX - 0.35, PX + 0.35):
    for y in (-1.35, -0.75):
        box((x - 0.04, y - 0.04, Z), (x + 0.04, y + 0.04, Z + 1.95), 'pf_wood', TIMBER)
    rod((x, -1.35, Z + 0.3), (x, -0.75, Z + 1.5), 0.025, TIMBER)
box((PX - 0.45, -1.45, Z + 1.95), (PX + 0.45, -0.65, Z + 2.03), 'pf_wood', TIMBER, skip='')
box((PX - 0.2, -1.2, Z + 2.03), (PX + 0.2, 0.55, Z + 2.09), 'pf_petal', (244, 244, 244), skip='', tile=0.5)
for x in (PX - 0.2, PX + 0.2):
    rod((x, -1.48, Z), (x, -1.42, Z + 2.5), 0.028, (206, 52, 44))
for k in range(1, 7):
    rod((PX - 0.2, -1.48 + 0.008 * k, Z + 0.28 * k), (PX + 0.2, -1.48 + 0.008 * k, Z + 0.28 * k), 0.02, (206, 52, 44))
# The banner over the front, read by all who look in at the gate.
for x in (PL - 0.1, PR + 0.1):
    rod((x, 3.2, Z), (x, 3.2, Z + 2.55), 0.035, TIMBER, sides=5)
box((PX - 1.0, 3.192, Z + 1.92), (PX + 1.0, 3.208, Z + 2.44), 'pf_plain', (30, 120, 176), skip='yY')
for facing in (1, -1):
    sign('pool', (PX, 3.2 + 0.012 * facing, Z + 2.18), 1.99, (0, facing, 0), 0.52)
block((PL - 0.05, PS, Z), (PR + 0.05, PN + 0.15, PT + 0.05))
block((PX - 0.45, -1.5, Z), (PX + 0.45, PS, Z + 2.0))
# Offcuts and a pot of blue on the floor beside it.
for x, y, colour in ((-17.55, 2.5, BLUEP), (-21.0, 0.3, BLUEP), (-20.9, 0.65, (240, 240, 240))):
    vessel((x, y, F), 0.26, 0.14, 0.215, (150, 152, 158), colour, 9)
    rod((x + 0.05, y, F + 0.2), (x + 0.24, y + 0.08, F + 0.46), 0.014, TIMBER, caps=True)
    block((x - 0.15, y - 0.15, F), (x + 0.15, y + 0.15, F + 0.27))

# ------------------------------------------------------------------------------------------------------------- the flowers
COLOURS = [(214, 40, 44), (240, 132, 32), (248, 208, 48), (60, 148, 74), (44, 112, 196), (146, 70, 164), (238, 126, 170), (244, 242, 236)]


def rack(y0, y1, first):
    """Shelves for crates of flowers against the west wall, one colour in each crate."""
    for y in (y0, y1):
        for x in (X0 + 0.04, X0 + 0.66):
            box((x, y - 0.03, F), (x + 0.04, y + 0.03, F + 2.15), 'pf_plain', (90, 94, 104))
    n = round((y1 - y0) / 0.78)
    w = (y1 - y0) / n
    for level, z in enumerate((F + 0.18, F + 0.93, F + 1.68)):
        box((X0, y0, z - 0.04), (X0 + 0.7, y1, z), 'pf_wood', (170, 140, 104), skip='x')
        for k in range(n):
            a, b = y0 + k * w + 0.07, y0 + (k + 1) * w - 0.07
            colour = COLOURS[(first + k + level * 3) % len(COLOURS)]
            box((X0 + 0.08, a, z), (X0 + 0.68, b, z + 0.2), 'pf_wood', (206, 176, 132), skip='xZ')
            face([(X0 + 0.08, a, z + 0.198), (X0 + 0.68, a, z + 0.198), (X0 + 0.68, b, z + 0.198), (X0 + 0.08, b, z + 0.198)], (0, 0, 1),
                 'pf_petal', colour, 0.35)
            for i, j in ((0.25, 0.3), (0.52, 0.5), (0.3, 0.74)):
                flower((X0 + i + rng.uniform(-.03, .03), a + (b - a) * j, z + 0.19 + rng.uniform(0, .04)), 0.15, colour)
    block((X0, y0 - 0.04, F), (X0 + 0.72, y1 + 0.04, F + 2.15))


rack(-7.2, -2.5, 0)
rack(-2.0, 2.7, 5)
sets.picture(p, (X0, -2.25, F), 0, image=card(512, 192, CREAM, [('ONE COLOUR, ONE CRATE.', 62, 40, INK, 'Inkfree'),
                                                               ('Count by tens. Sign the sheet.', 130, 34, BLUE, 'Inkfree')], INK),
             name='pf_crates', width=1.6, height=0.6, z=2.75)

# ------------------------------------------------------------------------------------------------------------- the folding table
TY, TX0, TX1 = -6.15, -30.4, -25.4
TOP = F + 0.74
box((TX0, TY - 0.45, TOP - 0.05), (TX1, TY + 0.45, TOP), 'pf_wood', (196, 160, 116), skip='', tile=1.4)
for x in (TX0 + 0.12, -27.9, TX1 - 0.18):
    for y in (TY - 0.36, TY + 0.3):
        box((x, y, F), (x + 0.06, y + 0.06, TOP - 0.05), 'pf_plain', (90, 94, 104))
block((TX0, TY - 0.36, F), (TX1, TY + 0.36, TOP))
CHAIRS = [(-27.9, -1), (-26.3, -1), (-27.9, 1), (-26.3, 1)]        # (x, side: -1 south)
for (x, side), colour in zip(CHAIRS, ((66, 122, 190), (206, 70, 52), (232, 182, 54), (70, 140, 92))):
    # A painted wooden chair, its back away from the table. Only the back is solid, so that people can get onto the seat.
    y = TY + side * 0.82
    box((x - 0.23, y - 0.23, F + 0.40), (x + 0.23, y + 0.23, F + 0.45), 'pf_paint', colour, skip='')
    for dx in (-0.2, 0.2):
        for dy, high in ((-side * 0.19, 0.40), (side * 0.2, 0.96)):          # the front legs, and the back legs that carry the back
            box((x + dx - 0.025, y + dy - 0.025, F), (x + dx + 0.025, y + dy + 0.025, F + high), 'pf_paint', colour)
    for z0, z1 in ((0.62, 0.70), (0.82, 0.96)):
        box((x - 0.22, y + side * 0.2 - 0.018, F + z0), (x + 0.22, y + side * 0.2 + 0.018, F + z1), 'pf_paint', colour, skip='')
    block((x - 0.23, y + side * 0.2 - 0.03, F), (x + 0.23, y + side * 0.2 + 0.03, F + 0.96))
    if side < 0:                                    # nobody sits here, so the seat is solid too
        block((x - 0.23, y - 0.23, F), (x + 0.23, y + 0.23, F + 0.45))
# Cups, stacks of tissue paper, loose flowers, scissors.
for x, dy, colour in ((-29.9, -0.24, (200, 60, 40)), (-29.0, 0.3, (60, 110, 170)), (-28.25, -0.27, (240, 236, 220)), (-27.45, 0.25, (70, 130, 80)),
                      (-26.7, -0.3, (232, 176, 40)), (-25.85, 0.28, (200, 60, 40))):
    y = TY + dy
    vessel((x, y, TOP), 0.09, 0.04, 0.074, colour, (96, 60, 36), 8)
    rod((x + 0.04, y, TOP + 0.07), (x + 0.075, y, TOP + 0.045), 0.008, colour)
    rod((x + 0.075, y, TOP + 0.045), (x + 0.04, y, TOP + 0.02), 0.008, colour)
for k, (x, dy) in enumerate(((-29.55, 0.06), (-28.65, -0.1), (-27.15, -0.04), (-26.05, 0.02))):
    colour = COLOURS[(k * 2) % len(COLOURS)]
    for n in range(3):
        box((x - 0.17 + 0.015 * n, TY + dy - 0.12, TOP + 0.018 * n), (x + 0.17 + 0.015 * n, TY + dy + 0.12, TOP + 0.018 * (n + 1)), 'pf_plain',
            COLOURS[(k * 2 + n) % len(COLOURS)])
for k in range(22):
    x, dy = rng.uniform(TX0 + 0.2, TX1 - 0.2), rng.uniform(-0.3, 0.32)
    flower((x, TY + dy, TOP + 0.001 + (0.055 if any(abs(x - q) < 0.22 for q in (-29.55, -28.65, -27.15, -26.05)) else 0)), 0.085, rng.choice(COLOURS))
for x, dy in ((-28.2, 0.15), (-26.4, -0.12)):
    for a in (-1, 1):
        rod((x - 0.1, TY + dy - a * 0.03, TOP + 0.008), (x + 0.1, TY + dy + a * 0.03, TOP + 0.008), 0.007, (170, 172, 180), sides=3)
# The flag of 1992 lies at the end of the table, not yet hemmed, with its paint pots.
n, fx, fy, fw, fh = CELLS['f1992']
u0, v0, u1, v1 = fx / 1024, fy / 1024, (fx + fw) / 1024, (fy + fh) / 1024
m.face([(-25.42, TY - 0.25, TOP + 0.066), (-25.42, TY + 0.25, TOP + 0.066), (-26.12, TY + 0.25, TOP + 0.066), (-26.12, TY - 0.25, TOP + 0.066)], (0, 0, 1),
       'pf_signs1', WHITE, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=1.0)

# ------------------------------------------------------------------------------------------------------------- the flags
for k, year in enumerate(range(1975, 1992)):
    x = X0 + 0.75 + k * 0.98
    top = F + 5.5 - (0.05 if k % 2 else 0)
    n, fx, fy, fw, fh = CELLS['f%d' % year]
    u0, v0, u1, v1 = (fx + .5) / 1024, (fy + .5) / 1024, (fx + fw - .5) / 1024, (fy + fh - .5) / 1024
    y = Y0 + 0.03
    m.face([(x - 0.36, y, top - 1.13), (x + 0.36, y, top - 1.13), (x + 0.36, y, top), (x - 0.36, y, top)], (0, 1, 0), 'pf_signs1', WHITE,
           uv=[(u1, v1), (u0, v1), (u0, v0), (u1, v0)], light=1.0)
    colour = FLAGS[k % len(FLAGS)][0]
    face([(x - 0.36, y, top - 1.13), (x + 0.36, y, top - 1.13), (x, y, top - 1.42)], (0, 1, 0), colour=colour, shaded=False)
    rod((x - 0.42, y + 0.02, top), (x + 0.42, y + 0.02, top), 0.018, TIMBER)

# ------------------------------------------------------------------------------------------------------------- the big heads
HX0, HX1, HY = -23.7, -20.95, Y0 + 0.55
for x in (HX0, (HX0 + HX1) / 2, HX1):
    for y in (Y0 + 0.06, Y0 + 1.0):
        box((x - 0.04, y - 0.04, F), (x + 0.04, y + 0.04, F + 0.95), 'pf_wood', (150, 120, 88))
box((HX0 - 0.1, Y0, F + 0.95), (HX1 + 0.1, Y0 + 1.05, F + 1.02), 'pf_wood', (176, 144, 108), skip='y')
box((HX0 - 0.1, Y0, F + 0.2), (HX1 + 0.1, Y0 + 1.05, F + 0.26), 'pf_wood', (150, 120, 88), skip='y')
block((HX0 - 0.1, Y0, F), (HX1 + 0.1, Y0 + 1.05, F + 1.02))
BZ = F + 1.02


def features(x, y, z, r, eyes=(40, 40, 46)):
    """Painted eyes with their white, and a mouth that smiles, on a round head that looks north."""
    for side in (-1, 1):
        ball((x + side * r * 0.34, y + r * 0.9, z + r * 0.18), (r * 0.17, r * 0.08, r * 0.2), (250, 250, 244), 'pf_plain', nu=7, nv=3)
        ball((x + side * r * 0.32, y + r * 0.98, z + r * 0.16), (r * 0.07, r * 0.04, r * 0.09), eyes, 'pf_plain', nu=6, nv=3)
    mouth = [(x + r * 0.45 * math.sin(a), y + r * (0.96 - 0.12 * math.sin(a) ** 2), z - r * 0.22 - r * 0.2 * math.cos(a)) for a in np.linspace(-1.2, 1.2, 6)]
    for a, b in zip(mouth, mouth[1:]):
        rod(a, b, r * 0.05, (150, 32, 30), sides=4)


# a sun
x, z, r = -23.15, BZ + 0.5, 0.42
for k in range(10):
    a = k * math.pi / 5
    cone((x + r * 0.9 * math.cos(a), HY, z + r * 0.9 * math.sin(a)), (x + r * 1.55 * math.cos(a), HY, z + r * 1.55 * math.sin(a)), r * 0.22, (240, 140, 30), 4, 'pf_petal')
ball((x, HY, z), (r, r * 0.75, r), (250, 204, 50), nu=12, nv=7)
features(x, HY - r * 0.22, z, r)
# a king with a crown
x = -22.05
ball((x, HY, BZ + 0.44), (0.4, 0.38, 0.46), (232, 164, 120), nu=10, nv=6)
features(x, HY - 0.02, BZ + 0.46, 0.4, (30, 70, 140))
cone((x, HY + 0.34, BZ + 0.46), (x, HY + 0.56, BZ + 0.36), 0.09, (220, 130, 96), 4)
for k in range(3):
    ball((x + (k - 1) * 0.19, HY + 0.28, BZ + 0.13 - 0.03 * (k == 1)), (0.16, 0.12, 0.15), (230, 230, 226), nu=7, nv=3)
rod((x, HY, BZ + 0.76), (x, HY, BZ + 0.93), 0.3, (240, 188, 44), sides=10, caps=True)
for k in range(5):
    a = k * 2 * math.pi / 5 + math.pi / 2
    cone((x + 0.27 * math.cos(a), HY + 0.27 * math.sin(a), BZ + 0.93), (x + 0.33 * math.cos(a), HY + 0.33 * math.sin(a), BZ + 1.16), 0.1, (240, 188, 44), 4, closed=True)
# a rooster
x = -21.2
ball((x, HY, BZ + 0.42), (0.34, 0.36, 0.44), (246, 242, 232), nu=10, nv=6)
for k, (dy, dz, r) in enumerate(((0.12, 0.88, 0.11), (-0.04, 0.93, 0.14), (-0.2, 0.86, 0.11))):
    ball((x, HY + dy, BZ + dz), (0.06, r, r), (210, 40, 36), nu=6, nv=4)
cone((x, HY + 0.3, BZ + 0.52), (x, HY + 0.68, BZ + 0.45), 0.13, (240, 170, 36), 4)
ball((x, HY + 0.33, BZ + 0.3), (0.07, 0.07, 0.15), (210, 40, 36), nu=6, nv=4)
for side in (-1, 1):
    ball((x + side * 0.19, HY + 0.28, BZ + 0.62), (0.08, 0.06, 0.09), (250, 204, 50), 'pf_plain', nu=7, nv=3)
    ball((x + side * 0.2, HY + 0.33, BZ + 0.62), (0.04, 0.03, 0.045), (30, 30, 30), 'pf_plain', nu=6, nv=3)
# Below on the rack: half a head with its first paper, and masks of the year before.
ball((-22.9, HY, F + 0.5), (0.34, 0.3, 0.24), WHITE, 'pf_news', nu=9, nv=5, tile=0.5)
ball((-21.6, HY, F + 0.48), (0.3, 0.28, 0.23), (90, 170, 100), nu=9, nv=5)

# ------------------------------------------------------------------------------------------------------------- the drums
SKIN, SHELL = (236, 230, 214), (176, 34, 40)


def drum(x, y, z, radius, height, colour=SHELL, stand=True):
    """A drum with a metal hoop at both ends. The skin lies inside the upper hoop."""
    metal, top, wide = (200, 204, 212), z + height, radius * 1.05
    rod((x, y, z), (x, y, top), radius, colour, sides=10)
    face(circle(x, y, top + 0.006, radius * 0.96), (0, 0, 1), colour=SKIN, shaded=False)
    m.rod((x, y, top - 0.03), (x, y, top + 0.006), wide, 'pf_plain', metal, sides=10, caps=False)
    flat_ring(x, y, top + 0.006, radius * 0.96, wide, metal)
    rod((x, y, z), (x, y, z + 0.035), wide, metal, sides=10)
    flat_ring(x, y, z + 0.035, radius, wide, metal)
    if stand:
        face(circle(x, y, z, wide), (0, 0, -1), colour=SKIN, shaded=False)
        for a in np.arange(3) * 2.1:
            rod((x + radius * 0.9 * math.cos(a), y + radius * 0.9 * math.sin(a), F), (x, y, z - 0.02), 0.016, DARK, sides=3)


# the big drum stands on its side, its skin to the north
BX, BYY, BR = -18.0, Y0 + 0.65, 0.52
rod((BX, BYY - 0.22, F + BR + 0.06), (BX, BYY + 0.22, F + BR + 0.06), BR, SHELL, sides=12, caps=True)
for y, facing in ((BYY + 0.223, 1), (BYY - 0.223, -1)):
    ring = [(BX + BR * 0.94 * math.cos(a), y, F + BR + 0.06 + BR * 0.94 * math.sin(a)) for a in np.arange(12) * math.pi / 6]
    face(ring, (0, facing, 0), colour=SKIN, shaded=False)
sign('band', (BX, BYY + 0.228, F + BR + 0.06), 0.66, (0, 1, 0))
for x in (BX - 0.3, BX + 0.3):
    box((x - 0.05, BYY - 0.3, F), (x + 0.05, BYY + 0.3, F + 0.14), 'pf_wood', (120, 90, 60))
block((BX - BR, Y0, F), (BX + BR, BYY + 0.3, F + 1.15))
for x, y in ((-19.25, -7.55), (-16.75, -7.6), (-17.15, -6.6)):
    drum(x, y, F + 0.62, 0.21, 0.2)
    block((x - 0.24, y - 0.24, F), (x + 0.24, y + 0.24, F + 0.82))
    rod((x - 0.14, y - 0.1, F + 0.838), (x + 0.18, y + 0.06, F + 0.838), 0.012, (214, 180, 128), caps=True)
drum(-16.75, -8.35, F, 0.24, 0.6, (40, 70, 140), stand=False)
block((-17.0, -8.6, F), (-16.5, -8.1, F + 0.62))
rod((-19.6, -8.3, F), (-19.6, -8.3, F + 1.15), 0.018, DARK)
rod((-19.6, -8.3, F + 1.15), (-19.6, -8.3, F + 1.19), 0.27, (222, 178, 70), sides=10, end=0.04, caps=True)
block((-19.9, -8.6, F), (-19.3, -8.0, F + 1.2))

# ------------------------------------------------------------------------------------------------------------- the east wall
# The work bench with the radio and the glue.
BW = (X1 - 0.68, X1)
box((BW[0], 3.5, F + 0.86), (BW[1], 6.8, F + 0.92), 'pf_wood', (170, 136, 98), skip='X', tile=1.2)
for y in (3.55, 5.1, 6.7):
    for x in (BW[0] + 0.04, BW[1] - 0.1):
        box((x, y, F), (x + 0.06, y + 0.06, F + 0.86), 'pf_wood', (120, 92, 66))
box((BW[0] + 0.06, 3.55, F + 0.3), (BW[1], 6.76, F + 0.34), 'pf_wood', (140, 110, 80), skip='X')
block((BW[0], 3.5, F), (BW[1], 6.8, F + 0.92))
BT = F + 0.92
# the radio: a dark case with a bright front, two loudspeakers, the scale between them, a row of keys, two knobs and a handle
RX = -16.62
box((RX, 4.0, BT), (RX + 0.2, 4.62, BT + 0.3), 'pf_plain', (52, 54, 62), skip='z')


def on_radio(y0, y1, z0, z1, colour, out=0.003):
    face([(RX - out, y0, BT + z0), (RX - out, y1, BT + z0), (RX - out, y1, BT + z1), (RX - out, y0, BT + z1)], (-1, 0, 0), colour=colour, shaded=False)


on_radio(4.02, 4.60, 0.02, 0.28, (172, 174, 180))
for y in (4.125, 4.495):
    for radius, out, colour in ((0.095, 0.006, (40, 40, 46)), (0.072, 0.009, (96, 98, 106)), (0.03, 0.012, (30, 30, 34))):
        face([(RX - out, y + radius * math.cos(a), BT + 0.13 + radius * math.sin(a)) for a in np.arange(10) * math.pi / 5], (-1, 0, 0), colour=colour, shaded=False)
on_radio(4.235, 4.385, 0.19, 0.26, (30, 30, 34), 0.005)
on_radio(4.245, 4.375, 0.2, 0.25, (240, 196, 96), 0.007)
on_radio(4.292, 4.297, 0.2, 0.25, (200, 40, 34), 0.009)
for k in range(4):
    box((RX - 0.014, 4.243 + 0.035 * k, BT + 0.05), (RX, 4.27 + 0.035 * k, BT + 0.075), 'pf_plain', (190, 44, 38) if k == 3 else (44, 44, 50), skip='X')
for y in (4.27, 4.35):
    rod((RX, y, BT + 0.13), (RX - 0.022, y, BT + 0.13), 0.021, (60, 62, 70), sides=8, caps=True)
for y in (4.1, 4.52):
    rod((RX + 0.1, y, BT + 0.3), (RX + 0.1, y, BT + 0.365), 0.01, (60, 62, 70))
rod((RX + 0.1, 4.09, BT + 0.365), (RX + 0.1, 4.53, BT + 0.365), 0.013, (60, 62, 70), caps=True)
rod((-16.5, 4.1, BT + 0.3), (-16.45, 3.72, BT + 0.66), 0.007, (200, 204, 212), sides=3)
for y in (5.2, 5.55, 5.9):
    vessel((-16.55, y, BT), 0.2, 0.12, 0.165, (176, 180, 188), (236, 232, 210), 9)
    rod((-16.55, y, BT + 0.14), (-16.74, y + 0.05, BT + 0.4), 0.013, TIMBER, caps=True)
sign('glue', (-16.674, 5.55, BT + 0.1), 0.16, (-1, 0, 0))
for k, (x, y, colour) in enumerate(((-16.7, 6.25, (206, 52, 44)), (-16.45, 6.45, (236, 188, 48)), (-16.72, 6.6, (56, 140, 88)))):
    rod((x, y, BT), (x, y, BT + 0.14), 0.07, colour, sides=8, caps=True)
for y, colour in ((3.85, (140, 144, 152)), (4.6, (150, 154, 160))):
    rod((-16.55, y, F + 0.5), (-16.55, y + 0.55, F + 0.5), 0.16, colour, 'pf_wire', sides=9)
    rod((-16.55, y, F + 0.5), (-16.55, y + 0.55, F + 0.5), 0.05, (90, 92, 98), sides=6, caps=True)
# The route on the map, the quarrel beside it, and the jobs of the week.
x = X1 - 0.012
box((X1 - 0.01, -2.0, F + 1.12), (X1, 0.56, F + 3.68), 'pf_wood', (120, 90, 60), skip='X')
m.face([(x, 0.48, F + 1.2), (x, -1.92, F + 1.2), (x, -1.92, F + 3.6), (x, 0.48, F + 3.6)], (-1, 0, 0), 'pf_map', WHITE,
       uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
sign('note1', (x - 0.004, 1.0, F + 2.15), 0.5, (-1, 0, 0))
sign('note2', (x - 0.004, 1.62, F + 1.98), 0.5, (-1, 0, 0))
sign('jobs', (x, 5.15, F + 1.85), 1.2, (-1, 0, 0))
# A step ladder that somebody has left by the pool.
for y in (-3.3, -2.75):
    rod((-17.35, y, F), (-16.85, y, F + 1.9), 0.03, TIMBER)
    rod((-16.3, y, F), (-16.85, y, F + 1.9), 0.025, TIMBER)
for k in range(1, 7):
    rod((-17.35 + 0.5 * k / 7, -3.3, F + 1.9 * k / 7), (-17.35 + 0.5 * k / 7, -2.75, F + 1.9 * k / 7), 0.022, TIMBER)
block((-17.4, -3.35, F), (-16.25, -2.7, F + 1.9))

# Painted boards from the floats of other years on the east wall, and a red banner above them.
for k, (y, z) in enumerate(((-7.2, 1.95), (-5.55, 2.1), (-3.95, 1.9))):
    box((X1 - 0.04, y - 0.68, F + z - 0.52), (X1, y + 0.68, F + z + 0.52), 'pf_wood', (130, 98, 70), skip='X')
    sign('board%d' % k, (X1 - 0.045, y, F + z), 1.28, (-1, 0, 0))
sign('summers', (X1 - 0.012, -5.55, F + 3.3), 4.6, (-1, 0, 0))
# The ribbons the hall has won, on the two piers between the windows of the south wall and beside the boards.
for x in (-29.03, -24.9):
    sign('ribbons', (x, Y0 + 0.02, F + 2.35), 0.92, (0, 1, 0))
sign('ribbons', (X1 - 0.012, -2.7, F + 2.6), 0.9, (-1, 0, 0))
# A rack with rolls of coloured paper on the east wall.
for y in (2.15, 3.3):
    box((X1 - 0.3, y, F), (X1 - 0.24, y + 0.06, F + 1.75), 'pf_wood', (120, 92, 66))
for level, z in enumerate((0.45, 0.85, 1.25, 1.65)):
    rod((X1 - 0.16, 2.05, F + z), (X1 - 0.16, 3.45, F + z), 0.13, COLOURS[(level * 2 + 1) % len(COLOURS)], 'pf_paint', sides=8, caps=True)
block((X1 - 0.32, 2.05, F), (X1, 3.45, F + 1.8))

# ------------------------------------------------------------------------------------------------------------- the north wall
# Timber and rolls of wire for the floats, between the small door and the old cart.
for k, (dz, dy, a, b) in enumerate(((0.0, 0.0, -29.8, -26.4), (0.0, 0.14, -29.6, -26.0), (0.07, 0.05, -29.9, -26.5), (0.14, 0.02, -29.4, -26.2), (0.07, 0.2, -29.7, -26.8))):
    box((a, Y1 - 0.42 + dy, F + dz), (b, Y1 - 0.3 + dy, F + dz + 0.065), 'pf_wood', (200 - 8 * k, 166 - 8 * k, 118 - 6 * k))
block((-29.9, Y1 - 0.45, F), (-26.0, Y1, F + 0.25))
for x in (-30.55, -26.05 + 0.4):
    rod((x, Y1 - 0.3, F), (x, Y1 - 0.3, F + 0.95), 0.2, (150, 154, 162), 'pf_wire', sides=10)
    rod((x, Y1 - 0.3, F), (x, Y1 - 0.3, F + 0.98), 0.05, (110, 100, 84), sides=6, caps=True)
    block((x - 0.22, Y1 - 0.52, F), (x + 0.22, Y1, F + 0.95))

# ---- the first float of all, a hand cart under a sheet, in the north west corner
CART_X, CART_Y = -32.15, 6.6
# the cart: a tray with high wheels, and a paper sun of which one edge shows
box((CART_X - 0.55, CART_Y - 0.85, F + 0.36), (CART_X + 0.55, CART_Y + 0.75, F + 0.55), 'pf_wood', (110, 150, 160), skip='')
for side in (-1, 1):
    x = CART_X + side * 0.62
    for k in range(10):
        a, b = k * math.pi / 5, (k + 1) * math.pi / 5
        rod((x, CART_Y - 0.55 + 0.3 * math.cos(a), F + 0.31 + 0.3 * math.sin(a)), (x, CART_Y - 0.55 + 0.3 * math.cos(b), F + 0.31 + 0.3 * math.sin(b)), 0.03, (150, 60, 44), sides=3)
    for k in range(4):
        a = k * math.pi / 4
        rod((x, CART_Y - 0.55 - 0.3 * math.cos(a), F + 0.31 - 0.3 * math.sin(a)), (x, CART_Y - 0.55 + 0.3 * math.cos(a), F + 0.31 + 0.3 * math.sin(a)), 0.018, (150, 60, 44), sides=3)
prism([(CART_Y - 0.72 + 0.34 * (1 if i % 2 == 0 else 0.6) * math.sin(i * math.pi / 8), F + 0.9 + 0.34 * (1 if i % 2 == 0 else 0.6) * math.cos(i * math.pi / 8))
       for i in range(16)], CART_X - 0.03, CART_X + 0.03, (224, 178, 80))
rod((CART_X, CART_Y - 0.72, F + 0.5), (CART_X, CART_Y - 0.72, F + 0.9), 0.02, TIMBER)
for x in (-0.35, 0.35):
    rod((CART_X + x, CART_Y - 0.85, F + 0.48), (CART_X + x, CART_Y - 1.3, F + 0.62), 0.028, TIMBER)
rod((CART_X - 0.35, CART_Y - 1.3, F + 0.62), (CART_X + 0.35, CART_Y - 1.3, F + 0.62), 0.028, TIMBER)
# the sheet: it lies over what stands behind the sun, and hangs down with folds
xs = np.linspace(-0.74, 0.74, 7)
ys = np.linspace(-0.42, 1.02, 7)
folds = random.Random(4)
height = {}
for i, x in enumerate(xs):
    for j, y in enumerate(ys):
        edge = i in (0, 6) or j == 6
        z = 0.1 if edge else 1.0 + 0.45 * math.exp(-((x + 0.1) ** 2 * 5 + (y - 0.4) ** 2 * 3)) + folds.uniform(-.06, .06)
        if j == 0 and not edge:
            z = 0.66 + folds.uniform(-.05, .05)
        height[i, j] = (CART_X + x * (1.06 if edge else 1.0) + folds.uniform(-.04, .04), CART_Y + y, F + z)
for i in range(6):
    for j in range(6):
        q = [height[i, j], height[i + 1, j], height[i + 1, j + 1], height[i, j + 1]]
        for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
            normal = np.cross(np.subtract(tri[1], tri[0]), np.subtract(tri[2], tri[0]))
            uv = [(i / 3, j / 3), ((i + 1) / 3, j / 3), ((i + 1) / 3, (j + 1) / 3), (i / 3, (j + 1) / 3)]
            uv = [uv[[k_ for k_ in range(4) if q[k_] is v][0]] for v in tri]
            face(tri, normal, 'pf_cloth', (222, 214, 194), uv=uv)
            face(tri, -normal, 'pf_cloth', (150, 144, 132), uv=uv, shaded=False)
box((CART_X - 0.22, CART_Y - 1.335, F + 0.4), (CART_X + 0.22, CART_Y - 1.325, F + 0.62), 'pf_wood', (170, 140, 100), skip='')
sign('cart', (CART_X, CART_Y - 1.34, F + 0.52), 0.42, (0, -1, 0))
block((CART_X - 0.76, CART_Y - 1.36, F), (CART_X + 0.76, CART_Y + 1.05, F + 1.3))

# The name of the hall on the lane, between the gate and the roof windows.
SG = sets.Set(p, 'name', (0, 0, 0), 270, 0)
n, fx, fy, fw, fh = CELLS['hall']
SG.mesh.box((-21.65, OUT_N, 0.9), (-15.95, OUT_N + 0.06, 1.89), 'pf_plain', (44, 60, 62), skip='y')
SG.mesh.face([(-16.0, OUT_N + 0.065, 0.95), (-21.6, OUT_N + 0.065, 0.95), (-21.6, OUT_N + 0.065, 1.83), (-16.0, OUT_N + 0.065, 1.83)], (0, 1, 0),
             'pf_signs0', WHITE, uv=[(0, (fy + fh) / 1024), (fw / 1024, (fy + fh) / 1024), (fw / 1024, 0), (0, 0)], light=1.0)
p.wall_sign([SG.mesh.part()], (0, 0, 0), name='ar_pf_name')

# ------------------------------------------------------------------------------------------------------------- models
m.make()
g.make(glass=True)
sets.ceiling_lamps(p, ((X0 + X1) / 2, 0.0, F), 270, CL - F - 0.62, rows=2, columns=3, spacing=(5.6, 8.4), style='shade', colour=(96, 150, 140))

LEFT_WING = p.door('barn', (WINGS_X - 1.2, WINGS_Y, F), 0)
RIGHT_WING = p.door('barn', (WINGS_X + 1.2, WINGS_Y, F), 180)
small_door = p.door('push', (DOOR[0] - 0.03, Y1 + 0.06, F), 0)
p.opening((DOOR[0], Y1, F), (DOOR[1], OUT_N, F + 2.07), axis=1)
p.opening((WINGS_X - WINGS_HALF, Y1, F), (WINGS_X + WINGS_HALF, PAINT_Y, F + 2.16), axis=1)

# The game hides what is behind a box that it has inside this building, and our room is in there.
p.map_lines.append('NoOccluder=2264.17, -1953.3, 10.9904')

# ------------------------------------------------------------------------------------------------------------- Open San Andreas
low, high = p.world((X0 - 0.2, Y0 - 0.3, F - 0.3))[0], p.world((X1 + 0.2, PAINT_Y, CL + 0.3))[0]
a, b = np.minimum(low, high), np.maximum(low, high)
p.ini = '''[Indoor.ParadeFloats]
; a warehouse that never had an enex
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
NameText=East Side Float Hall
Sky=4
Windows=1
''' % (*a, *b)

music.add(p, 'radio', (-16.66, 4.3, F + 1.05), 'Radio Los Santos', hours=(9, 22), volume=0.35, reach=18,
          doors=[(WINGS_X, WINGS_Y, F), ((DOOR[0] + DOOR[1]) / 2, 8.8, F)])

# ------------------------------------------------------------------------------------------------------------- the neighbours
h = life.Home(p)
for name, x, y in (('street', -24.9, 10.6), ('door', -24.9, 7.4), ('hall', -21.9, 5.2), ('south', -21.9, -3.6), ('table', -23.6, -5.0), ('beside one', -25.5, -5.4), ('beside two', -27.1, -5.4), ('by one', -25.5, -4.5), ('by two', -27.1, -4.5),
                   ('behind', -26.3, -4.55), ('around', -24.6, -4.7), ('west', -27.0, 4.6), ('gate', -18.6, 5.6), ('pool', -21.5, 2.2),
                   ('bench', -17.4, 5.9), ('map', -17.4, -0.4), ('eastside', -17.4, 3.4)):
    h.point(name, x, y, F)
h.link('street', 'door', 'hall', 'pool', 'south', 'table', 'around', 'behind')
h.link('behind', 'by one', 'beside one')
h.link('behind', 'by two', 'beside two')
h.link('door', 'west')
h.link('hall', 'gate', 'bench', 'eastside', 'map')
h.spot('fold one', 'beside one', (-26.3, TY + 0.82), (0, -1), 'at_table', F, up=0.08)
h.spot('fold two', 'beside two', (-27.9, TY + 0.82), (0, -1), 'at_table', F, up=0.08)
h.spot('paint the pool', 'pool', (-20.85, 1.9), (1, 0), 'wash', F)
h.spot('glue', 'bench', (-17.25, 5.55), (1, 0), 'wash', F)
h.spot('the map', 'map', (-17.3, -0.7), (1, 0), 'look', F)
h.spot('the cat', 'west', (-27.4, 3.2), (-0.6, -0.8), 'look', F)
h.spot('talk at the gate', 'gate', (-18.0, 5.0), (-1, 0.3), 'talk', F)
h.away(-38.5, 12.5, F - 0.06)
h.away(-8.0, 12.5, F - 0.06)
h.away_during('FINALEC')
h.person(56, 'woman', {9: 'fold one', 21: 'out'})          # Rosa
h.person(15, 'man', {10: 'paint the pool', 13: 'glue', 17: 'paint the pool', 22: 'out'})     # Benny
h.person(14, 'man', {11: 'the map', 14: 'talk at the gate', 18: 'the cat', 20: 'out'})       # Hector
h.person(10, 'woman', {9: 'out', 14: 'fold two', 16: 'the cat', 18: 'fold two', 20: 'out'})

# ------------------------------------------------------------------------------------------------------------- what must work
p.street = W(-24.9, 12.5, F + 0.3)
p.goals = {name: W(x, y, F + 0.1) for name, (x, y) in (
    ('inside the small door', (-24.9, 7.6)), ('under the gate', (-18.7, 8.0)), ('out of the gate', (-18.7, 11.0)), ('west of the cat', (-31.3, -0.5)),
    ('between cat and moon', (-26.9, -0.5)), ('between moon and pool', (-22.0, -0.5)), ('east of the pool', (-17.4, 1.2)), ('south of the floats', (-26.0, -3.8)),
    ('north of the floats', (-27.5, 4.6)), ('at the old cart', (-30.6, 6.6)), ('behind the table', (-28.0, -8.0)), ('at the heads', (-22.2, -6.9)),
    ('at the drums', (-18.6, -6.4)), ('at the bench', (-17.4, 5.0)))}
EYES = [W(x, y, F + 1.7) for x, y in ((-18.7, 7.6), (-24.9, 7.4), (-22.0, 0.0), (-17.3, 1.0), (-17.4, -5.0), (-21.0, -5.5), (-24.5, -4.0), (-28.0, -7.9),
                                      (-31.5, -5.0), (-31.6, 1.0), (-31.0, 5.0), (-27.0, 0.0), (-27.0, 6.5), (-21.9, 6.0), (-16.9, 7.8), (-32.8, 7.9))]

VIEWS = {   # name: (eye, target) in the frame of the building
    'gate': ((-17.0, 16.0, F + 2.2), (-22.0, 0.0, F + 1.6)),
    'street': ((-6.0, 26.0, F + 3.5), (-23.0, 9.0, F + 2.0)),
    'front': ((-10.0, -22.0, F + 2.2), (-25.0, -9.0, F + 2.5)),
    'door': ((-24.9, 8.3, F + 1.8), (-26.0, -3.0, F + 1.2)),
    'floats': ((-18.0, 7.9, F + 4.6), (-28.0, -2.5, F + 0.8)),
    'cat': ((-26.6, 5.0, F + 2.2), (-29.4, 0.0, F + 1.6)),
    'moon': ((-21.4, -4.6, F + 2.0), (-24.8, 0.3, F + 2.0)),
    'pool': ((-16.6, -3.6, F + 3.0), (-19.6, 1.5, F + 1.0)),
    'poolwest': ((-22.6, 4.8, F + 2.4), (-19.0, 0.6, F + 1.2)),
    'flowers': ((-29.9, -7.6, F + 2.4), (-33.2, -1.0, F + 0.9)),
    'table': ((-23.4, -3.6, F + 2.4), (-28.6, -7.0, F + 0.7)),
    'flags': ((-24.0, 4.0, F + 1.8), (-25.5, -8.7, F + 4.0)),
    'heads': ((-22.0, -5.0, F + 1.9), (-22.3, -8.4, F + 1.2)),
    'drums': ((-20.4, -4.9, F + 2.0), (-17.6, -8.0, F + 0.7)),
    'east': ((-20.4, 4.2, F + 2.3), (-16.2, 0.8, F + 1.8)),
    'bench': ((-18.3, 3.4, F + 2.0), (-16.3, 5.6, F + 1.0)),
    'cart': ((-29.8, 3.6, F + 2.0), (-32.3, 6.6, F + 0.6)),
    'tag': ((-31.9, 4.4, F + 1.3), (-32.15, 5.6, F + 0.55)),
    'wings': ((-18.4, 3.4, F + 1.8), (-18.8, 9.0, F + 1.4)),
    'boards': ((-21.6, -3.0, F + 2.2), (-16.2, -5.4, F + 2.0)),
    'ribbons': ((-27.0, -4.0, F + 2.2), (-27.0, -8.75, F + 2.2)),
    'rolls': ((-17.9, 0.8, F + 1.8), (-16.3, 2.8, F + 0.9)),
    'chairs': ((-27.1, -3.4, F + 2.6), (-27.1, -6.2, F + 0.5)),
    'above': ((-27.1, -6.15, F + 3.9), (-27.1, -6.149, F)),
}


def picture(name, size=(800, 500), fov=75, **options):
    options.setdefault('textures', 512)
    return scene.picture(p.things(), W(*VIEWS[name][0]), W(*VIEWS[name][1]), size, fov, **options)


def plan(size=(1700, 1700), swings=True):
    """The place from above, cut below the girders."""
    mid = (X0 + X1) / 2
    return scene.picture(p.things(), W(mid, 0.0, 29.0), W(mid - 0.001, 0.0, F), size, 45, cut=p.building.position[2] + F + 4.4,
                         swings=p if swings else None, textures=256)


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
        contact([picture(n) for n in ('gate', 'floats', 'door', 'pool', 'table', 'cat')]).save(os.path.join(folder, 'progress.png'))
        plan().save(os.path.join(folder, 'plan.png'))
    print(folder)
