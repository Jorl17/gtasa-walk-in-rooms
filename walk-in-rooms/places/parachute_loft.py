"""A parachute loft in the east hangar of the four on the south side of the airport of San Fierro.

Nobody could ever enter these hangars. We take a corner of the eastmost one, 14 x 15 m and 8.8 m high, behind a small door in the
great sliding doors, and make the high strip of windows in that side wall real. Open canopies hang from the roof, two long packing
tables have canopies on them half folded, the packs wait on their numbered shelves, and a beginner practises in a hanging seat.
The loft has no radio: people count folds aloud here.

The room frame: u goes from the wall with the windows into the hangar, v from the great doors to the back, h is the height over our
floor. It is not turned against the frame of the building."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

import col
import cut
import dff
import film
import life
import pictures
import scene
import sets
import txd
from place import Place

p = Place('ParachuteLoft', 'hangar1_sfxref', (-1272.1, -660.3), 101040)
B = p.building

# ------------------------------------------------------------------------------------------------------------- the room frame
ORIGIN = np.array((-21.6, -24.45, -6.56))       # the floor corner at the windows and the great doors, in the building
W, D, H = 14.0, 15.25, 8.76
GROUND = -0.06                                  # the apron outside, under our floor
DOORS_OUT = -0.39                               # the outer face of the corrugated doors at our wicket
DOOR_U = 8.1                                    # the middle of the wicket door
HOLE_U = (DOOR_U - 0.445, DOOR_U + 0.445)
TUNNEL_U = (DOOR_U - 0.57, DOOR_U + 0.57)
LEAF_V, INNER_V = -0.33, -0.30                  # the door, and where the passage behind it gets wider
# The high windows of the hangar are behind this wall: their glass is 11 cm behind it, the outer face 48 cm.
PANE_U, OUT_U = -0.11, -0.48
WIN_V, WIN_H = (-0.123, 11.223), (7.37, 8.68)


def L(u, v, h=0.0):
    """A point of the room in the frame of the building."""
    return ORIGIN + (u, v, h)


def Wd(u, v, h=0.0):
    return p.world(L(u, v, h))[0]


def font(name, size):
    return ImageFont.truetype('C:/Windows/Fonts/' + name, size)


# ------------------------------------------------------------------------------------------------------------- textures
def cloth_picture():
    """A plain weave, nearly white, so that the colour of a face decides what it looks like."""
    rnd = np.random.default_rng(7)
    a = np.full((64, 64), 232.0)
    a += rnd.normal(0, 5, a.shape)
    a[::4] -= 9
    a[:, ::4] -= 7
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGB')


p.texture('pl_cloth', cloth_picture(), plain=True)
p.texture('pl_wall', like=('hangar1_sfxref', 'ws_whitewall2_top'))
# the inside of the great doors: the ridges of the building's sheet metal, pale, so that the paint of the walls gives the colour
ridges = np.asarray(txd.decode(txd.find('hangar1_sfxref', 'ws_corrugateddoor1')).convert('L')).astype(float)
pale = np.asarray(txd.decode(txd.find('hangar1_sfxref', 'ws_whitewall2_top')).convert('L')).mean()
ridges = np.clip(0.86 * pale + (ridges - ridges.mean()) * 16 / ridges.std(), 0, 255).astype(np.uint8)
p.texture('pl_door', Image.fromarray(ridges).convert('RGB'), plain=True)
p.texture('pl_roof', like=('hangar1_sfxref', 'ws_corrugated1'))
CLOTH, WALL, CORRUGATED, ROOF = 'pl_cloth', 'pl_wall', 'pl_door', 'pl_roof'
FLOOR, WOOD, STEEL = 'ws_stationfloor', sets.WOOD, sets.STEEL

# ---- the papers, all on one sheet
SW = SH = 1024
papers = Image.new('RGB', (SW, SH), (236, 230, 214))
draw = ImageDraw.Draw(papers)
SHEET = {}
INK, BLUE, RED = (34, 30, 30), (32, 46, 110), (150, 34, 30)


def area(name, box, back=(238, 232, 216)):
    SHEET[name] = box
    draw.rectangle((box[0], box[1], box[2] - 1, box[3] - 1), fill=back)
    return box


def write(box, text, face, size, y, fill=INK, x=None, anchor='mm'):
    f = font(face, size)
    wide = box[2] - box[0]
    while draw.textlength(text, font=f) > wide * 0.9:
        size -= 1
        f = font(face, size)
    draw.text((box[0] + (wide / 2 if x is None else x), box[1] + y), text, font=f, fill=fill, anchor=anchor)


# numbers of the packs, 56 cards of 64 x 40
for n in range(1, 57):
    x0, y0 = (n - 1) % 14 * 64, (n - 1) // 14 * 40
    b = area('n%d' % n, (x0, y0, x0 + 64, y0 + 40), (240, 236, 222))
    draw.rectangle((x0 + 2, y0 + 2, x0 + 61, y0 + 37), outline=(90, 84, 74))
    write(b, str(n), 'arialbd.ttf', 28, 21)

# the book of folds, open: two pages
b = area('book', (0, 170, 640, 620), (240, 234, 214))
draw.line((320, 176, 320, 614), fill=(150, 140, 120), width=3)
write((0, 170, 320, 620), 'BOOK OF FOLDS  1992', 'timesbd.ttf', 26, 26)
write((320, 170, 640, 620), 'WHOEVER SIGNS A FOLD', 'timesbd.ttf', 22, 18, RED)
write((320, 170, 640, 620), 'JUMPS WITH IT ONCE.', 'timesbd.ttf', 22, 44, RED)
for page, x in enumerate((0, 320)):
    top = 170 + 70
    for t, dx in (('pack', 40), ('folded by', 140), ('jumped', 260)):
        draw.text((x + dx, top), t, font=font('arialbd.ttf', 16), fill=INK, anchor='mm')
    for k in range(11):
        y = top + 16 + k * 31
        draw.line((x + 12, y, x + 308, y), fill=(160, 170, 190))
    for dx in (70, 210):
        draw.line((x + dx, top - 10, x + dx, top + 16 + 10 * 31), fill=(190, 140, 130))
rows = [(12, 'O. Marchbank', 'Jun 2  OM'), (31, 'T. Rask', 'Jun 2  TR'), (7, 'O. Marchbank', 'Jun 9  OM'), (44, 'T. Rask', 'Jun 9  TR'),
        (19, 'O. Marchbank', 'Jun 13 OM'), (3, 'T. Rask', 'Jun 20 TR'), (52, 'O. Marchbank', 'Jun 20 OM'), (26, 'T. Rask', 'Jun 27 TR'),
        (8, 'O. Marchbank', 'Jul 1  OM'), (31, 'T. Rask', 'Jul 4  TR'), (12, 'O. Marchbank', 'Jul 4  OM'), (40, 'T. Rask', 'Jul 11 TR'),
        (5, 'O. Marchbank', 'Jul 11 OM'), (17, 'T. Rask', 'Jul 18 TR'), (44, 'O. Marchbank', 'Jul 18 OM'), (23, 'T. Rask', 'Jul 25 TR')]
for i, (pack, who, when) in enumerate(rows + [(9, 'W. Pettibone', 'tomorrow'), (9, 'W. Pettibone', 'Saturday'), (9, 'W. Pettibone', 'not yet!')]):
    page, k = divmod(i, 10)
    x, y = page * 320, 170 + 70 + 16 + k * 31 + 15
    face = ('segoesc.ttf', 'Inkfree.ttf', 'segoepr.ttf')[0 if 'March' in who else 1 if 'Rask' in who else 2]
    draw.text((x + 40, y), str(pack), font=font(face, 19), fill=BLUE, anchor='mm')
    draw.text((x + 140, y), who, font=font(face, 17), fill=BLUE, anchor='mm')
    draw.text((x + 260, y), when, font=font(face, 16), fill=BLUE, anchor='mm')
    if i >= len(rows) and 'not' not in when:
        w_ = draw.textlength(when, font=font(face, 16))
        draw.line((x + 260 - w_ / 2, y, x + 260 + w_ / 2, y - 2), fill=BLUE, width=2)

# the story of pack number 1: a typed card
b = area('card1', (660, 170, 1020, 430), (232, 220, 190))
for y, t, size in ((34, 'PACK No. 1', 40), (86, 'One jump. September 1944.', 26), (124, 'It came back to us by post', 26),
                   (156, 'in 1946, folded by a stranger.', 26), (196, 'We opened it once.', 26), (232, 'This lay inside.', 26)):
    write(b, t, 'cour.ttf' if size < 30 else 'courbd.ttf', size, y)

# the pressed poppy and the note that lay with it
b = area('poppy', (660, 440, 1020, 720), (226, 214, 184))
draw.line([(756, 590), (764, 640), (778, 702)], fill=(112, 100, 50), width=5)
for k, (turn, reach) in enumerate(((20, 80), (200, 76), (112, 68), (292, 72))):      # four thin petals, two in front
    petal = []
    for t in np.linspace(-1, 1, 15):
        angle = math.radians(turn + 62 * t)
        far = reach * (1 - 0.22 * abs(t) ** 2) + 3 * math.sin(t * 17 + k)
        petal.append((754 + far * math.cos(angle), 550 + far * math.sin(angle)))
    draw.polygon([(754, 550)] + petal, fill=(152 + 9 * k, 44 + 4 * k, 34), outline=(112, 30, 26))
    for t in (-0.5, 0.0, 0.5):                                                        # creases from the press
        angle = math.radians(turn + 62 * t)
        draw.line((754, 550, 754 + reach * 0.7 * math.cos(angle), 550 + reach * 0.7 * math.sin(angle)), fill=(124, 32, 28), width=2)
draw.ellipse((738, 534, 770, 566), fill=(52, 30, 34))
for k in range(12):
    angle = k * math.pi / 6
    x, y = 754 + 21 * math.cos(angle), 550 + 21 * math.sin(angle)
    draw.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(40, 24, 30))
draw.rectangle((848, 600, 1008, 690), fill=(246, 242, 228))
draw.text((928, 645), 'Dzi\u0119kuj\u0119.', font=font('segoesc.ttf', 27), fill=BLUE, anchor='mm')

# captions of the photographs and the small cards
for name, x, text in (('c_wedding', 0, 'Palomino Creek, a wedding, June 1988'), ('c_pond', 256, 'The fountain, Pershing Square, 1990'),
                      ('c_yard', 512, 'City Hall, during a speech, 1991'), ('c_roof', 768, 'Somebody\'s roof, 1986')):
    b = area(name, (x, 730, x + 256, 772), (244, 240, 228))
    write(b, text, 'Inkfree.ttf', 24, 21, BLUE)
b = area('elsewhere', (0, 780, 500, 850), (60, 52, 44))
write(b, 'LANDED ELSEWHERE', 'georgiab.ttf', 40, 36, (232, 220, 190))
b = area('rules', (520, 780, 760, 1020), (240, 236, 222))
write(b, 'THIS WEEK', 'arialbd.ttf', 28, 26)
for k, t in enumerate(('Tower: nos. 14, 33', 'Sew: cell 6 of no. 22', 'Inspect: 41-48', 'Swing: W.P. daily', 'Saturday: the drop', 'Milk (Teo)')):
    write(b, t, 'Inkfree.ttf', 26, 68 + k * 30, BLUE)
b = area('quiet', (780, 780, 1020, 860), (240, 236, 222))
write(b, 'COUNT ALOUD.', 'arialbd.ttf', 28, 26, RED)
write(b, 'Do not interrupt a count.', 'arial.ttf', 19, 58)
b = area('packs_title', (0, 624, 640, 724), (222, 208, 170))
write(b, 'PACKS 1 - 56', 'georgiab.ttf', 50, 34)
write(b, 'Take your own number. Put it back.', 'georgia.ttf', 30, 78)
b = area('case_tag', (780, 870, 1020, 910), (240, 236, 222))
write(b, 'No. 1  -  not for use', 'cour.ttf', 24, 20)
b = area('plate', (0, 862, 500, 1022), (46, 66, 96))
draw.rectangle((8, 878, 491, 1011), outline=(225, 225, 215), width=4)
write(b, 'MARCHBANK', 'arialbd.ttf', 58, 44, (232, 232, 222))
write(b, 'PARACHUTE LOFT', 'arialbd.ttf', 38, 98, (232, 232, 222))
write(b, 'ring twice - we count', 'ariali.ttf', 30, 130, (214, 218, 226))
p.texture('pl_papers', papers)


# ---- the canopies, as faces; the photographs use them too
def canopy_faces(centre, radius, crown, colours, lean=(0.0, 0.0), phase=0.0, gores=16):
    """(corners, direction outwards, colour) of a dome with a vent at the top. centre: the middle of the rim."""
    c = np.asarray(centre, float)
    steps = (0.0, 0.3, 0.58, 0.81, 0.95)

    def point(k, t):
        a = phase + k * 2 * math.pi / gores
        r = radius * math.cos(t * math.pi / 2) ** 0.8
        z = crown * math.sin(t * math.pi / 2)
        return c + (r * math.cos(a) + lean[0] * z, r * math.sin(a) + lean[1] * z, z)

    out = []
    for k in range(gores):
        colour = colours[k % len(colours)]
        a = phase + (k + 0.5) * 2 * math.pi / gores
        for t0, t1 in zip(steps, steps[1:]):
            ring = [point(k, t0), point(k + 1, t0), point(k + 1, t1), point(k, t1)]
            n = np.cross(ring[1] - ring[0], ring[3] - ring[0])
            n /= np.linalg.norm(n)
            if n @ (math.cos(a), math.sin(a), 0.4) < 0:
                n = -n
            out.append((ring, n, colour))
    return out, [point(k, 0.0) for k in range(gores)], [point(k, steps[-1]) for k in range(gores)]


RED_, WHITE_, BLUE_, YELLOW = (196, 46, 40), (240, 236, 224), (44, 78, 150), (236, 192, 52)
GREEN, CREAM, ORANGE = (62, 124, 84), (232, 220, 178), (226, 112, 38)


# ---- the photographs of landings in wrong places: real pictures of the game, with a canopy where it came down
def photo_canopy(at, radius, colours, squash, tip=(0.0, 0.0), over=None):
    """A canopy that has come down, in the world. over: a function (x, y) -> height, to lay it over what is below."""
    faces, rim, _ = canopy_faces(np.asarray(at, float), radius, radius * squash, colours, tip)
    if over:
        faces = [([q + (0, 0, over(q[0], q[1]) - at[2]) for q in ring], n, colour) for ring, n, colour in faces]
    v, t, uv, normal, light = [], [], [], [], []
    for ring, n, colour in faces:
        for side in (n, -n):
            r = ring if np.cross(ring[1] - ring[0], ring[2] - ring[0]) @ side > 0 else ring[::-1]
            base = len(v)
            v += list(r)
            uv += [(0, 0), (1, 0), (1, 1), (0, 1)]
            normal += [side] * 4
            light += [(*(int(q * (0.95 if side[2] > 0 else 0.7)) for q in colour), 255)] * 4
            t += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
    light = np.array(light, np.uint8)
    part = dff.Part(np.array(v) - at, t, np.zeros(len(t), int), [dff.material(CLOTH)], np.array(uv, float), np.array(normal), light, light)
    return scene.Thing('photo_canopy', p.archive, at, parts=[part], collision=col.Collision('photo_canopy', 0))


def floor_at(x, y, high=80):
    found = [z for heights in scene.ground([(x, y)]).values() for _, z in heights if z < high]
    return max(found)


def shot(eye, target, extra, size=(512, 384), fov=48):
    things = [t for t in scene.around(*target[:2], 140) if t.parts and t.position[2] < target[2] + 60] + extra
    im = scene.picture(things, eye, target, (size[0] * 2, size[1] * 2), fov, textures=256).resize(size, Image.LANCZOS)
    a = np.asarray(im).astype(float)
    sky = (abs(a - (150, 185, 215)) <= 3).all(2)
    a = np.where(sky[..., None], (188, 206, 224), a)
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    return ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(1.25)).enhance(1.1)).enhance(0.85)


def someone(model, x, y, z, lx, ly):
    return film.person(model, (x, y, z), (lx, ly, z))


def wedding():
    x, y = 2233.0, -54.0
    z = floor_at(x, y, 35)
    extra = [photo_canopy((x + 2.0, y + 0.8, z + 0.5), 2.6, (ORANGE, WHITE_), 0.55, (-0.5, 0.2)),
             someone('wfyclot', x - 0.6, y - 1.0, z, x - 8, y - 6), someone('wmybu', x - 1.3, y - 0.4, z, x - 8, y - 6),
             someone('wfost', x - 1.0, y + 1.8, z, x + 3, y), someone('omost', x + 0.4, y - 2.6, z, x + 3, y)]
    return shot((x - 8.5, y - 6.0, z + 3.0), (x + 0.3, y, z + 0.9), extra)


def fountain():
    x, y = 1479.6, -1639.4
    z = floor_at(x, y - 16, 30)
    extra = [photo_canopy((x - 2.0, y - 7.0, z + 0.55), 4.2, (BLUE_, YELLOW), 0.35, (0.3, 0.1)), someone('wmyst', x + 3.4, y - 9.2, z - 0.4, x - 8, y - 30)]      # in the water up to the knees
    return shot((x - 8.0, y - 24.0, z + 6.0), (x - 0.8, y - 8.0, z + 0.8), extra)


def steps():
    x, y = 1541.0, -1675.0
    z = floor_at(x, y, 20)
    extra = [photo_canopy((x + 1.0, y + 0.6, z + 1.0), 2.6, (RED_, WHITE_), 0.45, (-0.4, 0.3)), someone('lapd1', x - 2.0, y - 1.6, z, x + 1, y + 1),
             someone('lapd1', x - 1.4, y + 2.4, z, x, y), someone('wmyst', x - 1.8, y + 0.2, z, x - 12, y)]
    return shot((x - 12.0, y - 2.0, z + 3.2), (x, y + 0.3, z + 1.2), extra)


def roof():
    x, y = 2496.0, -1695.0
    z = floor_at(x, y, 40)
    extra = [photo_canopy((x, y, z + 0.12), 3.2, (GREEN, CREAM), 0.22, over=lambda a, b: floor_at(a, b, 40)),
             someone('wmyst', x - 3.6, y - 2.0, floor_at(x - 3.6, y - 2.0, 40), x - 20, y - 14)]
    # from high up, so that the roof and the yards fill the picture
    return shot((x - 14.0, y - 13.0, z + 12.0), (x - 0.8, y - 0.5, z), extra)


photos = Image.new('RGB', (1024, 1024), (30, 28, 26))
for i, make in enumerate((wedding, fountain, steps, roof)):
    photos.paste(make(), (i % 2 * 512, i // 2 * 384))
p.texture('pl_photos', photos, plain=True)


# ------------------------------------------------------------------------------------------------------------- our meshes
class Model:
    """A mesh in the room frame."""

    def __init__(self):
        self.set = sets.Set(p, 'loft', L(0, 0, 0), -90, 0)
        self.m = self.set.mesh

    def paper(self, name, centre, width, facing, tilt=0.0, light=1.0, sheet='pl_papers', box=None, size=(SW, SH)):
        x0, y0, x1, y1 = box or SHEET[name]
        height = width * (y1 - y0) / (x1 - x0)
        n = np.asarray(facing, float)
        n /= np.linalg.norm(n)
        right = np.cross((0, 0, 1), n) if abs(n[2]) < 0.999 else np.array((1.0, 0, 0))
        right /= np.linalg.norm(right)
        above = np.cross(n, right)
        a = math.radians(tilt)
        right, above = right * math.cos(a) + above * math.sin(a), above * math.cos(a) - right * math.sin(a)
        c = np.asarray(centre, float)
        ring = [c + right * sx * width / 2 + above * sy * height / 2 for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        uv = [(x0 / size[0], y1 / size[1]), (x1 / size[0], y1 / size[1]), (x1 / size[0], y0 / size[1]), (x0 / size[0], y0 / size[1])]
        self.m.face(ring, n, sheet, uv=uv, light=light)

    def wall(self, axis, at, span, height, facing, texture, holes=(), tile=2.0, colour=(255, 255, 255), base=0.0, solid=True, light=None):
        side = 1 - axis
        along = sorted({span[0], span[1], *(min(max(q, span[0]), span[1]) for h in holes for q in h[:2])})
        up = sorted({base, height, *(min(max(q, base), height) for h in holes for q in h[2:])})
        for s0, s1 in zip(along, along[1:]):
            for z0, z1 in zip(up, up[1:]):
                if any(h[0] <= (s0 + s1) / 2 <= h[1] and h[2] <= (z0 + z1) / 2 <= h[3] for h in holes):
                    continue
                c = np.full((4, 3), at, float)
                c[:, side] = [s0, s1, s1, s0]
                c[:, 2] = [z0, z0, z1, z1]
                n = np.zeros(3)
                n[axis] = facing
                self.m.face(c, n, texture, colour, tile=tile, light=light or (0.95 if axis == 1 else 0.86))
                if solid:
                    low, high = c.min(0), c.max(0)
                    low[axis], high[axis] = sorted((at, at - facing * 0.08))
                    self.m.solid(low, high)

    def reveal(self, axis, hole, a, b, texture, colour=(255, 255, 255), floor=True, tile=1.0):
        side = 1 - axis
        s0, s1, z0, z1 = hole
        for s, f in ((s0, 1), (s1, -1)):
            c = np.zeros((4, 3))
            c[:, axis] = [a, b, b, a]
            c[:, side] = s
            c[:, 2] = [z0, z0, z1, z1]
            n = np.zeros(3)
            n[side] = f
            self.m.face(c, n, texture, colour, tile=tile, light=0.8)
        for z, f in ((z0, 1), (z1, -1)):
            if z == z0 and not floor:
                continue
            c = np.zeros((4, 3))
            c[:, axis] = [a, a, b, b]
            c[:, side] = [s0, s1, s1, s0]
            c[:, 2] = z
            self.m.face(c, (0, 0, f), texture, colour, tile=tile, light=1.0 if f > 0 else 0.7)

    def both(self, ring, normal, texture, colour, light=(1.0, 0.8), tile=1.0):
        n = np.asarray(normal, float)
        self.m.face(ring, n, texture, colour, tile=tile, light=light[0])
        self.m.face(ring, -n, texture, colour, tile=tile, light=light[1])

    def card(self, a, b, width, texture, colour, across=None):
        """A thin flat line from a to b, seen from both sides."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        side = np.cross(b - a, (0, 0, 1) if across is None else across)
        if np.linalg.norm(side) < 1e-6:
            side = np.cross(b - a, (1, 0, 0))
        side *= width / 2 / np.linalg.norm(side)
        n = np.cross(b - a, side)
        self.both([a - side, a + side, b + side, b - side], n / np.linalg.norm(n), texture, colour, (0.9, 0.9))

    def box(self, low, high, texture=WOOD, colour=(255, 255, 255), **options):
        self.m.box(low, high, texture, colour, **options)

    def rod(self, a, b, radius, texture=STEEL, colour=(255, 255, 255), sides=6, caps=False, **options):
        self.m.rod(a, b, radius, texture, colour, sides=sides, caps=caps, **options)


shell, stuff, cloth, clear = Model(), Model(), Model(), Model()
m, s = shell.m, stuff
rnd = random.Random(61)
OAK, OAK_DARK, OAK_LIGHT = (176, 128, 84), (108, 76, 52), (222, 178, 122)
IRON, OLIVE, CANVAS, ROPE = (66, 70, 74), (88, 92, 54), (176, 160, 118), (214, 196, 150)

# ------------------------------------------------------------------------------------------------------------- the shell
m.face([(0, 0, 0), (W, 0, 0), (W, D, 0), (0, D, 0)], (0, 0, 1), FLOOR, (206, 200, 188), tile=3.0)
m.solid((0, 0, -0.16), (W, D, 0.0))
m.face([(0, 0, H), (W, 0, H), (W, D, H), (0, D, H)], (0, 0, -1), ROOF, (188, 184, 176), tile=3.0, light=0.95)
m.solid((0, 0, H), (W, D, H + 0.04))
DADO, DADO_H = (150, 170, 150), 2.5
window_hole = [(*WIN_V, *WIN_H)]
for axis, at, span, facing, holes in ((0, 0.0, (0, D), 1, window_hole), (0, W, (0, D), -1, ()), (1, D, (0, W), -1, ())):
    shell.wall(axis, at, span, DADO_H, facing, WALL, tile=3.0, colour=DADO)
    shell.wall(axis, at, span, H, facing, WALL, holes, tile=3.0, colour=(238, 232, 218), base=DADO_H)
    # the rail where the two paints meet
    low, high = [0, 0, DADO_H - 0.04], [W, D, DADO_H + 0.04]
    low[axis], high[axis] = sorted((at, at + facing * 0.03))
    m.box(tuple(low), tuple(high), WOOD, OAK_DARK)
# The front is the inside of the great sliding doors.
shell.wall(1, 0.0, (0, W), DADO_H, 1, CORRUGATED, [(*HOLE_U, 0, 2.07)], tile=3.6, colour=DADO)
shell.wall(1, 0.0, (0, W), H, 1, CORRUGATED, [(*HOLE_U, 0, 2.07)], tile=3.6, colour=(238, 232, 218), base=DADO_H)
m.box((0.0, 0.0, DADO_H - 0.04), (W, 0.03, DADO_H + 0.04), WOOD, OAK_DARK)      # the rail goes on over the doors
for h in (2.6, 5.0, 7.4):                        # the girders that stiffen the doors
    m.box((0.0, 0.0, h), (W, 0.09, h + 0.14), CLOTH, (88, 54, 42))
for u in (3.5, 10.6):
    m.box((u, 0.0, 0.0), (u + 0.14, 0.11, 7.4), CLOTH, (88, 54, 42))
    m.solid((u, 0.0, 0.0), (u + 0.14, 0.11, 2.6))
# posts and trusses of the roof
for u in (0.0, W - 0.14):
    for v in (2.2, 6.9, 11.8):
        m.box((u, v - 0.09, 0.0), (u + 0.14, v + 0.09, H - 0.36), CLOTH, (88, 54, 42), skip='z')
        m.solid((u, v - 0.09, 0.0), (u + 0.14, v + 0.09, 2.6))
for v in (2.2, 6.9, 11.8):
    top, bottom = H - 0.02, H - 0.42
    for z in (bottom, top - 0.07):
        m.box((0.0, v - 0.05, z), (W, v + 0.05, z + 0.07), CLOTH, (88, 54, 42))
    for k in range(10):
        u0, u1 = k * W / 10, (k + 1) * W / 10
        shell.card((u0, v, bottom + 0.05 if k % 2 == 0 else top - 0.05), (u1, v, top - 0.05 if k % 2 == 0 else bottom + 0.05), 0.07, CLOTH,
                   (80, 50, 40), across=(0, 1, 0))

# the windows: reveals through the wall, steel bars and glass
shell.reveal(0, (*WIN_V, *WIN_H), 0.0, OUT_U - 0.004, WALL, (230, 224, 210))
FRAME = (86, 90, 92)
for h0, h1 in ((WIN_H[0], WIN_H[0] + 0.06), (WIN_H[1] - 0.06, WIN_H[1])):
    m.box((PANE_U - 0.03, WIN_V[0], h0), (PANE_U + 0.03, WIN_V[1], h1), STEEL, FRAME)
for i in range(9):
    v = WIN_V[0] + (WIN_V[1] - WIN_V[0] - 0.06) * i / 8
    m.box((PANE_U - 0.03, v, WIN_H[0] + 0.06), (PANE_U + 0.03, v + 0.06, WIN_H[1] - 0.06), STEEL, FRAME)
clear.m.face([(PANE_U, WIN_V[0], WIN_H[0]), (PANE_U, WIN_V[1], WIN_H[0]), (PANE_U, WIN_V[1], WIN_H[1]), (PANE_U, WIN_V[0], WIN_H[1])],
             (1, 0, 0), 'a51_glass', fit=True)
m.solid((PANE_U - 0.02, WIN_V[0], WIN_H[0]), (PANE_U + 0.02, WIN_V[1], WIN_H[1]))
p.opening(tuple(L(OUT_U, WIN_V[0], WIN_H[0])), tuple(L(0.0, WIN_V[1], WIN_H[1])), 0)

# the wicket in the great doors: a steel lining through the hollow behind them, and the door at its inner end
JAMB = (112, 116, 118)
shell.reveal(1, (*HOLE_U, 0.0, 2.07), LEAF_V, DOORS_OUT, STEEL, JAMB)
shell.reveal(1, (*TUNNEL_U, 0.0, 2.14), 0.0, INNER_V, STEEL, JAMB)
shell.wall(1, INNER_V, TUNNEL_U, 2.14, 1, STEEL, [(*HOLE_U, 0, 2.07)], colour=JAMB, solid=False, light=0.9)
shell.reveal(1, (*HOLE_U, 0.0, 2.07), INNER_V, LEAF_V, STEEL, JAMB)
for t0, t1 in ((TUNNEL_U[0] - 0.05, TUNNEL_U[0]), (TUNNEL_U[1], TUNNEL_U[1] + 0.05)):
    m.solid((t0, DOORS_OUT, 0.0), (t1, 0.0, 2.14))
m.solid((TUNNEL_U[0], DOORS_OUT, 2.14), (TUNNEL_U[1], 0.0, 2.2))
m.face([(TUNNEL_U[0], DOORS_OUT, 0), (TUNNEL_U[1], DOORS_OUT, 0), (TUNNEL_U[1], 0, 0), (TUNNEL_U[0], 0, 0)], (0, 0, 1), STEEL, (92, 94, 96))
m.solid((TUNNEL_U[0], DOORS_OUT, -0.16), (TUNNEL_U[1], 0.0, 0.0))
p.opening(tuple(L(HOLE_U[0], DOORS_OUT, 0)), tuple(L(HOLE_U[1], 0.0, 2.07)), 1)


# ------------------------------------------------------------------------------------------------------------- the canopies
def canopy(u, v, rim_h, colours, phase, lean):
    """An open canopy that hangs from the roof, with its lines down to a harness above the heads."""
    faces, rim, vent = canopy_faces((u, v, rim_h), 2.25, 1.7, colours, lean, phase)
    for ring, n, colour in faces:
        cloth.m.face(ring, n, CLOTH, colour, tile=0.8, light=0.98)
        cloth.m.face(ring, -n, CLOTH, colour, tile=0.8, light=0.86)        # the light comes through the cloth
    top = np.array((u + lean[0] * 2.3, v + lean[1] * 2.3, rim_h + 2.25))
    for k in range(0, 16, 2):
        cloth.card(vent[k], top, 0.014, CLOTH, ROPE)
    cloth.rod(top, (top[0], top[1], H - 0.02), 0.016, CLOTH, ROPE, sides=4)
    risers = [np.array((u - 0.2, v, 2.95)), np.array((u + 0.2, v, 2.95))]
    for q in rim:
        cloth.card(q, risers[int(q[0] > u)], 0.016, CLOTH, (236, 232, 220))
    for i, r in enumerate(risers):
        side = -1 if i == 0 else 1
        shoulder = np.array((u + side * 0.2, v, 2.62))
        cloth.card(r, shoulder, 0.06, CLOTH, OLIVE, across=(0, 1, 0))
        # a strap round a leg and back up
        for a, b in ((shoulder, (u + side * 0.23, v, 2.3)), ((u + side * 0.23, v, 2.3), (u + side * 0.06, v, 2.34)),
                     ((u + side * 0.06, v, 2.34), shoulder)):
            cloth.card(a, b, 0.05, CLOTH, OLIVE, across=(0, 1, 0))
        cloth.box((r[0] - 0.04, v - 0.015, 2.92), (r[0] + 0.04, v + 0.015, 2.98), STEEL, (190, 190, 186))
    cloth.card((u - 0.2, v, 2.62), (u + 0.2, v, 2.62), 0.05, CLOTH, OLIVE, across=(0, 1, 0))


CANOPIES = ((3.6, 3.9, 4.7, (RED_, WHITE_), 0.0, (0.05, -0.03)), (10.5, 4.2, 5.35, (BLUE_, YELLOW), 0.2, (-0.04, 0.02)),
            (4.3, 9.3, 5.45, (GREEN, CREAM), 0.1, (-0.03, -0.05)), (10.1, 9.7, 4.45, (ORANGE, WHITE_), 0.3, (0.05, 0.04)))
for u, v, rim_h, colours, phase, lean in CANOPIES:
    canopy(u, v, rim_h, colours, phase, lean)

# ------------------------------------------------------------------------------------------------------------- the packing tables
TABLE_H = 0.86
TABLES = ((4.6, 5.7), (8.5, 9.6))
V0, V1 = 3.0, 11.0


def table(u0, u1):
    s.box((u0, V0, TABLE_H - 0.07), (u1, V1, TABLE_H), WOOD, OAK_LIGHT, tile=1.6)
    for v in (V0 + 0.1, (V0 + V1) / 2 - 0.05, V1 - 0.2):
        for u in (u0 + 0.06, u1 - 0.16):
            s.box((u, v, 0), (u + 0.1, v + 0.1, TABLE_H - 0.07), WOOD, OAK_DARK, skip='zZ')
        s.box((u0 + 0.16, v + 0.03, 0.22), (u1 - 0.16, v + 0.07, 0.3), WOOD, OAK_DARK)
    s.box(((u0 + u1) / 2 - 0.04, V0 + 0.2, 0.22), ((u0 + u1) / 2 + 0.04, V1 - 0.2, 0.3), WOOD, OAK_DARK)
    s.m.solid((u0, V0, 0), (u1, V1, TABLE_H))


def folded(u0, u1, v0, v1, colours, wide=0.94, narrow=0.34):
    """A canopy on a table, half folded: long pleats that come together towards the lines."""
    mid, pleats = (u0 + u1) / 2, 10
    stations = [(v0, wide), (v0 + (v1 - v0) * 0.35, wide * 0.82), (v0 + (v1 - v0) * 0.7, (wide + narrow) / 2.3), (v1, narrow)]
    rows = []
    for i, (v, w) in enumerate(stations):
        rows.append([np.array((mid - w / 2 + w * k / pleats, v + (0.14 * abs(k - pleats / 2) / pleats if i == 0 else 0),
                               TABLE_H + 0.012 + (k % 2) * (0.17 - 0.042 * i) + 0.012 * (k % 3))) for k in range(pleats + 1)])
    for a, b in zip(rows, rows[1:]):
        for k in range(pleats):
            ring = [a[k], a[k + 1], b[k + 1], b[k]]
            n = np.cross(ring[1] - ring[0], ring[3] - ring[0])
            n /= np.linalg.norm(n)
            cloth.m.face(ring, n if n[2] > 0 else -n, CLOTH, colours[(k // 2) % 2], tile=0.6, light=1.0 if k % 2 else 0.84)
    for k in range(pleats):                        # the hem at the open end, down to the table
        a, b = rows[0][k], rows[0][k + 1]
        cloth.m.face([(a[0], a[1], TABLE_H + 0.002), (b[0], b[1], TABLE_H + 0.002), b, a], (0, -1, 0), CLOTH, colours[(k // 2) % 2], light=0.7)


def weight(u, v, h=TABLE_H + 0.13):
    s.box((u - 0.09, v - 0.055, h - 0.03), (u + 0.09, v + 0.055, h + 0.045), CLOTH, (128, 76, 46), tile=0.3)
    s.rod((u - 0.04, v, h + 0.045), (u + 0.04, v, h + 0.085), 0.008, STEEL, (60, 60, 62), sides=4)


def flag(u, v, colour, h=TABLE_H + 0.1):
    s.rod((u, v, h), (u, v, h + 0.26), 0.006, STEEL, (220, 220, 214), sides=4)
    cloth.both([(u, v, h + 0.26), (u + 0.14, v + 0.02, h + 0.215), (u, v, h + 0.17)], (0, -1, 0), CLOTH, colour, (1.0, 0.9))


def lines(u, v0, v1, spread):
    for k in range(8):
        d = (k - 3.5) / 3.5
        s.card((u + d * 0.15, v0, TABLE_H + 0.02), (u + d * spread * 0.4 + 0.03 * (k % 3 - 1), (v0 + v1) / 2, TABLE_H + 0.012), 0.012, CLOTH, (240, 236, 224))
        s.card((u + d * spread * 0.4 + 0.03 * (k % 3 - 1), (v0 + v1) / 2, TABLE_H + 0.012), (u + d * 0.1, v1, TABLE_H + 0.04), 0.012, CLOTH, (240, 236, 224))


# the front of a pack, grey so that the colour of the pack tints it: a flap, two straps with buckles, a sewn edge
face = Image.new('RGB', (128, 128), (232, 232, 232))
pen = ImageDraw.Draw(face)
for y in range(0, 128, 3):
    pen.line((0, y, 127, y), fill=(222, 222, 222))
pen.polygon([(0, 0), (128, 0), (128, 40), (96, 54), (32, 54), (0, 40)], fill=(248, 248, 248))
pen.line([(0, 42), (32, 56), (96, 56), (128, 42)], fill=(150, 150, 150), width=4)
pen.rectangle((5, 5, 122, 122), outline=(176, 176, 176), width=2)
for x in (24, 90):
    pen.rectangle((x, 0, x + 13, 127), fill=(118, 118, 118))
    pen.line((x + 3, 0, x + 3, 127), fill=(150, 150, 150))
    pen.rectangle((x - 3, 74, x + 16, 90), outline=(250, 250, 250), width=4)
p.texture('pl_pack', face, plain=True)

# the outline of a pack seen from the front, as parts of its width and height: square, round shouldered, and sagging
SHAPES = (((-0.5, 0), (-0.5, 0.82), (0, 1), (0.5, 0.82), (0.5, 0)),
          ((-0.46, 0), (-0.5, 0.62), (-0.3, 0.94), (0.3, 0.94), (0.5, 0.62), (0.46, 0)),
          ((-0.5, 0), (-0.52, 0.34), (-0.4, 0.86), (0.08, 0.98), (0.42, 0.74), (0.5, 0)))


def pack(u, v, h, colour, wide=0.42, deep=0.34, high=0.3, front=-1, shape=0, model=None):
    """A packed parachute, its flap and straps on the side `front` of u."""
    t = model or s
    x0, x1 = u - deep / 2, u + deep / 2
    ring = [(v + a * wide, h + b * high) for a, b in SHAPES[shape]]
    for (y0, z0), (y1, z1) in zip(ring, ring[1:]):
        t.m.face([(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], (0, z0 - z1, y1 - y0), CLOTH, colour, tile=0.4)
    for x, n in ((x0, -1), (x1, 1)):
        t.m.face([(x, y, z) for y, z in ring], (n, 0, 0), 'pl_pack' if n == front else CLOTH, colour, tile=0.4, fit=n == front, light=0.9)
    x = x0 if front < 0 else x1
    t.box((x - 0.012, v - 0.02, h + high * 0.3), (x + 0.012, v + 0.11, h + high * 0.42), CLOTH, (214, 40, 34), tile=0.3)


for u0, u1 in TABLES:
    table(u0, u1)
for (u0, u1), v0, v1, colours in ((TABLES[0], 3.25, 9.1, (RED_, YELLOW)), (TABLES[1], 4.3, 9.9, (BLUE_, WHITE_))):
    mid = (u0 + u1) / 2
    folded(u0, u1, v0, v1, colours)
    lines(mid, v1, v1 + 0.8, 0.6)
    pack(mid, v1 + 0.86, TABLE_H, OLIVE, 0.46, 0.4, 0.12)
    for f, du in ((0.12, -0.22), (0.3, 0.2), (0.55, -0.12), (0.78, 0.08)):
        weight(mid + du, v0 + (v1 - v0) * f)
    flag(mid - 0.36, v0 + 0.5, (210, 40, 36))
    flag(mid + 0.3, v0 + (v1 - v0) * 0.66, (236, 190, 40))
# on the free end of the second table: a folded stack, the shears and a mug
for i, colour in enumerate((GREEN, CREAM, ORANGE)):
    s.box((8.75 + 0.02 * i, 3.25, TABLE_H + 0.05 * i), (9.35 - 0.02 * i, 3.8, TABLE_H + 0.05 * (i + 1)), CLOTH, colour, tile=0.5)
for du in (-0.04, 0.04):
    s.card((8.9 - du, 4.0, TABLE_H + 0.006), (8.9 + du, 4.24, TABLE_H + 0.006), 0.02, STEEL, (140, 144, 150))
s.m.vessel((9.35, 4.05, TABLE_H), 0.1, 0.038, 0.04, 0.07, (196, 70, 52), (96, 62, 36), sides=8)

# ------------------------------------------------------------------------------------------------------------- the wall of packs
COLOURS = (OLIVE, (84, 96, 122), (150, 52, 44), CANVAS, (66, 92, 70), (190, 104, 44))
PV0, PW, LEVELS = 1.9, 0.62, (0.22, 0.9, 1.58, 2.26)
PV1 = PV0 + 14 * PW
for k in range(15):
    v = PV0 + k * PW
    s.box((W - 0.5, v - 0.02, 0.0), (W - 0.02, v + 0.02, LEVELS[-1] + 0.5), WOOD, OAK_DARK, skip='Xz')
for h in (*LEVELS, LEVELS[-1] + 0.52):
    s.box((W - 0.52, PV0 - 0.02, h - 0.05), (W - 0.02, PV1 + 0.02, h), WOOD, OAK)
# the back panel, in front of the posts of the hall
s.m.face([(W - 0.145, PV0, 0), (W - 0.145, PV1, 0), (W - 0.145, PV1, LEVELS[-1] + 0.5), (W - 0.145, PV0, LEVELS[-1] + 0.5)], (-1, 0, 0),
         WOOD, OAK_DARK)
s.m.solid((W - 0.52, PV0 - 0.02, 0), (W, PV1 + 0.02, 2.8))
for n in range(1, 57):
    level, k = (n - 1) // 14, (n - 1) % 14
    h, v = LEVELS[3 - level], PV1 - (k + 0.5) * PW
    stuff.paper('n%d' % n, (W - 0.525, v, h - 0.062), 0.13, (-1, 0, 0))
    if n not in (1, 9, 14, 22, 33, 41):            # number 1 is in its case, 14 and 33 are in the tower, others are out
        pack(W - 0.32, v + rnd.uniform(-0.03, 0.03), h, COLOURS[(n * 5 + n // 3) % 6], 0.46 + rnd.uniform(-0.04, 0.05), 0.33,
             0.42 + rnd.uniform(-0.05, 0.08), shape=(n * 7 + n // 5) % 3)
# the title over the shelves is on a painted board
s.box((W - 0.05, 7.4, 3.05), (W - 0.02, 10.4, 3.58), WOOD, OAK_DARK)
stuff.paper('packs_title', (W - 0.055, 8.9, 3.315), 2.86, (-1, 0, 0))

# between the packs and the tables: a low bench with packs that are ready for Saturday, and kit bags
s.box((11.35, 3.4, 0.36), (12.05, 6.4, 0.43), WOOD, OAK)
for v in (3.5, 4.85, 6.22):
    s.box((11.4, v, 0), (12.0, v + 0.08, 0.36), WOOD, OAK_DARK, skip='zZ')
s.m.solid((11.35, 3.4, 0), (12.05, 6.4, 0.9))
for i, v in enumerate((3.75, 4.35, 5.55)):
    pack(11.7, v, 0.43, COLOURS[(2, 0, 1)[i]], 0.46, 0.46, 0.4)


def bag(u, v, colour, high=0.75, radius=0.19):
    s.rod((u, v, 0), (u, v, high), radius, CLOTH, colour, sides=9, caps=True)
    s.rod((u, v, high), (u + 0.05, v, high + 0.16), radius, CLOTH, colour, sides=9, end_radius=0.05, caps=True)
    s.rod((u + 0.05, v, high + 0.15), (u + 0.08, v, high + 0.21), 0.04, CLOTH, ROPE, sides=6, caps=True)
    s.m.solid((u - radius, v - radius, 0), (u + radius, v + radius, high + 0.2))


for u, v, colour, high in ((11.5, 8.0, OLIVE, 0.78), (11.9, 8.35, CANVAS, 0.66), (11.45, 8.5, (150, 120, 70), 0.6), (11.85, 7.85, OLIVE, 0.5)):
    bag(u, v, colour, high)

# ------------------------------------------------------------------------------------------------------------- the sewing machines
SEW_V = (4.0, 6.3, 8.6)
BLACK = (42, 40, 44)


def chair(u, v, face, colour):
    """A painted wooden chair that faces `face`, a step along u or v. Only its back is solid, so that people can get onto the seat."""
    ahead, side = np.array(face, float), np.array((face[1], -face[0]), float)

    def part(a0, b0, z0, a1, b1, z1, skip=''):
        """A box from the side a0 to a1 and from b0 to b1 towards the front."""
        ends = [np.array((u, v)) + side * a + ahead * b for a, b in ((a0, b0), (a1, b1))]
        s.box((*np.minimum(*ends), z0), (*np.maximum(*ends), z1), CLOTH, colour, tile=0.6, skip=skip)

    part(-0.22, -0.22, 0.40, 0.22, 0.22, 0.45)
    for a in (-0.19, 0.19):
        part(a - 0.022, 0.16, 0.0, a + 0.022, 0.204, 0.40, 'zZ')             # the front leg
        part(a - 0.022, -0.214, 0.0, a + 0.022, -0.17, 0.93, 'z')            # the back leg, up to the top of the back
    for z0, z1 in ((0.62, 0.70), (0.79, 0.91)):
        part(-0.168, -0.206, z0, 0.168, -0.178, z1)
    ends = [np.array((u, v)) + side * a + ahead * b for a, b in ((-0.22, -0.22), (0.22, -0.165))]
    s.m.solid((*np.minimum(*ends), 0.45), (*np.maximum(*ends), 0.95))
    s.set.occupies((u - 0.22, v - 0.22, 0), (u + 0.22, v + 0.22, 0.95))


def sewing(v, colour):
    s.box((0.16, v - 0.6, 0.71), (0.86, v + 0.6, 0.75), WOOD, OAK_LIGHT)
    for dv in (-0.55, 0.49):
        for u in (0.2, 0.76):
            s.box((u, v + dv, 0), (u + 0.06, v + dv + 0.06, 0.71), STEEL, IRON, skip='zZ')
    s.m.solid((0.16, v - 0.6, 0), (0.86, v + 0.6, 0.75))
    s.box((0.38, v - 0.22, 0.75), (0.6, v + 0.26, 0.79), STEEL, BLACK)                  # the bed
    s.box((0.42, v + 0.12, 0.79), (0.56, v + 0.24, 0.98), STEEL, BLACK)                  # the column
    s.box((0.43, v - 0.18, 0.93), (0.55, v + 0.14, 1.02), STEEL, BLACK)                  # the arm
    s.box((0.43, v - 0.2, 0.86), (0.55, v - 0.12, 0.93), STEEL, BLACK)                   # the head
    s.rod((0.49, v - 0.16, 0.86), (0.49, v - 0.16, 0.795), 0.006, STEEL, (200, 200, 204), sides=4)
    s.rod((0.49, v + 0.24, 0.94), (0.49, v + 0.29, 0.94), 0.075, STEEL, (172, 168, 160), sides=10, caps=True)
    s.rod((0.49, v + 0.0, 1.02), (0.49, v + 0.0, 1.11), 0.035, CLOTH, colour, sides=8, caps=True)
    s.box((0.555, v - 0.16, 0.955), (0.558, v + 0.08, 0.995), STEEL, (206, 170, 84))      # the gold lettering
    # the piece of canopy that is being mended lies under the foot and hangs over the edge
    pts = [(0.3, v - 0.55, 0.756), (0.9, v - 0.5, 0.758), (0.9, v - 0.14, 0.758), (0.3, v - 0.1, 0.756)]
    cloth.m.face(pts, (0, 0, 1), CLOTH, colour, tile=0.5)
    cloth.both([(0.9, v - 0.5, 0.758), (0.9, v - 0.14, 0.758), (0.93, v - 0.2, 0.3), (0.93, v - 0.44, 0.38)], (1, 0, 0), CLOTH, colour, (0.9, 0.7))
    chair(1.35, v, (-1, 0), {SEW_V[0]: (66, 122, 190), SEW_V[1]: (206, 84, 62), SEW_V[2]: (226, 182, 66)}[v])


for v, colour in zip(SEW_V, (GREEN, (222, 214, 190), ORANGE)):
    sewing(v, colour)
# a board with thread spools and shears over the machines
s.box((0.0, 5.2, 1.35), (0.03, 7.4, 2.1), WOOD, OAK)
for i in range(6):
    for j in range(3):
        u_, v_, h_ = 0.03, 5.4 + i * 0.22, 1.48 + j * 0.2
        s.rod((u_, v_, h_), (u_ + 0.09, v_, h_), 0.04, CLOTH, (RED_, BLUE_, YELLOW, GREEN, CREAM, ORANGE)[(i + 2 * j) % 6], sides=7, caps=True)
for dv in (7.11, 7.3):                             # both beside the post of the hall
    s.card((0.035, dv - 0.06, 1.55), (0.035, dv + 0.06, 1.95), 0.03, STEEL, (150, 152, 158), across=(1, 0, 0))
    s.card((0.035, dv + 0.06, 1.55), (0.035, dv - 0.06, 1.95), 0.03, STEEL, (150, 152, 158), across=(1, 0, 0))

# rolls of cloth on a rack in the corner by the doors
for u in (0.25, 2.55):
    s.box((u, 0.14, 0), (u + 0.08, 0.6, 1.95), WOOD, OAK_DARK, skip='z')
for i, h in enumerate((0.25, 0.75, 1.25, 1.75)):
    for j, v in enumerate((0.25, 0.48)):
        colour = (RED_, WHITE_, BLUE_, YELLOW, GREEN, CREAM, ORANGE, OLIVE)[(i * 3 + j * 5) % 8]
        s.rod((0.12 + 0.06 * (i % 2), v, h), (2.75 - 0.08 * ((i + j) % 3), v, h), 0.105, CLOTH, colour, sides=9, caps=True)
s.m.solid((0.1, 0.12, 0), (2.8, 0.62, 1.9))

# ------------------------------------------------------------------------------------------------------------- the front right: lockers
LOCK = (104, 128, 134)
for k in range(5):
    u = 10.9 + k * 0.55
    s.box((u, 0.12, 0.05), (u + 0.54, 0.58, 1.8), CLOTH, LOCK if k != 3 else (128, 148, 150), tile=0.8)
    for h in (1.55, 1.62, 1.69):
        s.box((u + 0.14, 0.58, h), (u + 0.4, 0.584, h + 0.022), STEEL, (44, 52, 56))
    s.box((u + 0.43, 0.58, 0.95), (u + 0.47, 0.6, 1.08), STEEL, (200, 200, 196))
s.m.solid((10.9, 0.12, 0), (13.65, 0.6, 1.8))


def helmet(u, v, h, colour):
    rings = ((0.15, 0.0), (0.145, 0.07), (0.11, 0.13), (0.05, 0.16))
    for (r0, z0), (r1, z1) in zip(rings, rings[1:]):
        s.rod((u, v, h + z0), (u, v, h + z1), r0, STEEL, colour, sides=10, end_radius=r1, caps=False)
    s.m.face([(u + 0.05 * math.cos(a), v + 0.05 * math.sin(a), h + 0.16) for a in np.arange(10) * math.pi / 5], (0, 0, 1), STEEL, colour)


for u, colour in ((11.2, (232, 228, 216)), (12.3, (188, 52, 42)), (13.3, (52, 84, 150))):
    helmet(u, 0.36, 1.8, colour)
s.box((11.2, 1.0, 0.42), (13.3, 1.34, 0.48), WOOD, OAK)
for u in (11.3, 13.12):
    s.box((u, 1.03, 0), (u + 0.08, 1.31, 0.42), WOOD, OAK_DARK, skip='zZ')
s.m.solid((11.2, 1.0, 0), (13.3, 1.34, 0.48))
for u in (11.55, 11.8, 12.75, 13.0):               # two pairs of boots under the bench
    s.box((u, 1.06, 0), (u + 0.14, 1.34, 0.11), STEEL, (64, 44, 34))
    s.box((u, 1.06, 0.11), (u + 0.14, 1.2, 0.3), STEEL, (64, 44, 34))

# ------------------------------------------------------------------------------------------------------------- the book of folds
BU, BV = 6.2, 1.7
s.box((BU - 0.06, BV - 0.06, 0), (BU + 0.06, BV + 0.06, 0.98), WOOD, OAK_DARK, skip='z')
s.box((BU - 0.3, BV - 0.24, 0), (BU + 0.3, BV + 0.24, 0.05), WOOD, OAK_DARK)
# the sloping board, low side towards the door
board = [(BU - 0.42, BV - 0.29, 0.99), (BU + 0.42, BV - 0.29, 0.99), (BU + 0.42, BV + 0.29, 1.2), (BU - 0.42, BV + 0.29, 1.2)]
up_ = np.cross(np.subtract(board[1], board[0]), np.subtract(board[3], board[0]))
up_ /= np.linalg.norm(up_)
s.m.face(board, up_, WOOD, OAK)
s.m.face([(BU - 0.42, BV - 0.29, 0.96), (BU + 0.42, BV - 0.29, 0.96), board[1], board[0]], (0, -1, 0), WOOD, OAK_DARK)
for du, out in ((-0.42, -1), (0.42, 1)):               # the sides of the board, closed
    s.m.face([(BU + du, BV - 0.29, 0.96), (BU + du, BV - 0.29, 0.99), (BU + du, BV + 0.29, 1.2), (BU + du, BV + 0.29, 0.96)], (out, 0, 0), WOOD, OAK_DARK)
s.m.face([(BU - 0.42, BV + 0.29, 0.96), (BU + 0.42, BV + 0.29, 0.96), board[2], board[3]], (0, 1, 0), WOOD, OAK_DARK)
s.m.face([(BU - 0.42, BV - 0.29, 0.96), (BU + 0.42, BV - 0.29, 0.96), (BU + 0.42, BV + 0.29, 0.96), (BU - 0.42, BV + 0.29, 0.96)], (0, 0, -1), WOOD, OAK_DARK)
stuff.paper('book', np.array((BU, BV + 0.005, 1.096)) + up_ * 0.012, 0.74, up_)
s.card((BU + 0.39, BV - 0.2, 1.04), (BU + 0.4, BV + 0.02, 1.12), 0.012, CLOTH, (40, 40, 90))           # a pen beside the page
s.rod((BU + 0.42, BV - 0.29, 0.99), (BU + 0.43, BV - 0.3, 0.76), 0.004, CLOTH, ROPE, sides=4)      # the pencil hangs on a string
s.rod((BU + 0.43, BV - 0.3, 0.76), (BU + 0.43, BV - 0.3, 0.62), 0.009, WOOD, (230, 180, 40), sides=6, caps=True)
s.m.solid((BU - 0.42, BV - 0.29, 0), (BU + 0.42, BV + 0.29, 1.2))
# the card about counting, and the week's board, on the doors beside the wicket
s.box((9.05, 0.09, 1.15), (10.05, 0.115, 2.2), WOOD, (172, 126, 82))
stuff.paper('rules', (9.55, 0.118, 1.68), 0.72, (0, 1, 0), tilt=1.5)
for u in (9.12, 9.96):
    s.box((u, 0.0, 1.3), (u + 0.04, 0.09, 1.36), STEEL, IRON)
stuff.paper('quiet', (7.0, 0.012, 1.95), 0.62, (0, 1, 0))

# ------------------------------------------------------------------------------------------------------------- the drying tower
T0, T1, TV0, TV1, TH = 0.55, 2.75, 12.3, 14.75, 8.05
for u in (T0, T1):
    for v in (TV0, TV1):
        s.box((u - 0.06, v - 0.06, 0), (u + 0.06, v + 0.06, TH), WOOD, OAK_DARK, skip='z')
for h in (2.9, 5.5, TH):
    for v in (TV0, TV1):
        s.box((T0, v - 0.04, h - 0.1), (T1, v + 0.04, h), WOOD, OAK)
    for u in (T0, T1):
        s.box((u - 0.04, TV0, h - 0.1), (u + 0.04, TV1, h), WOOD, OAK)
for v in (TV0, TV1):
    s.card((T0, v, 2.9), (T1, v, 5.4), 0.08, WOOD, OAK_DARK, across=(0, 1, 0))
    s.card((T1, v, 5.5), (T0, v, 7.95), 0.08, WOOD, OAK_DARK, across=(0, 1, 0))


def drape(u, v0, v1, top, bottom, colours, folds=9):
    """A canopy that hangs by its crown to dry: a long bundle of folds, seen from both sides."""
    def row(h, spread, depth):
        return [np.array((u + depth * (1 if k % 2 else -1), (v0 + v1) / 2 + (k / folds - 0.5) * (v1 - v0) * spread, h + 0.06 * (k % 3))) for k in range(folds + 1)]
    rows = [row(top, 0.08, 0.02), row(top - (top - bottom) * 0.3, 0.55, 0.11), row(top - (top - bottom) * 0.65, 0.85, 0.16), row(bottom, 1.0, 0.2)]
    for a, b in zip(rows, rows[1:]):
        for k in range(folds):
            ring = [a[k], a[k + 1], b[k + 1], b[k]]
            n = np.cross(ring[1] - ring[0], ring[3] - ring[0])
            n /= np.linalg.norm(n)
            if n[0] < 0:
                n = -n
            cloth.both(ring, n, CLOTH, colours[(k // 2) % 2], (1.0 if k % 2 else 0.85, 0.75), tile=0.7)


drape(1.15, TV0 + 0.2, TV1 - 0.2, 7.75, 1.0, (WHITE_, ORANGE))
drape(2.15, TV0 + 0.25, TV1 - 0.25, 7.75, 1.7, (CREAM, BLUE_))
for u, bottom in ((1.15, 1.0), (2.15, 1.7)):
    v = (TV0 + TV1) / 2
    s.rod((u, v - 0.03, TH - 0.2), (u, v + 0.03, TH - 0.2), 0.14, WOOD, OAK_DARK, sides=10, caps=True)   # the pulley
    s.rod((u, v, TH - 0.06), (u, v, H - 0.4), 0.02, STEEL, IRON, sides=4)
    s.rod((u, v, TH - 0.2), (u, v, 7.75), 0.012, CLOTH, ROPE, sides=4)
    s.rod((u, v - 0.14, TH - 0.2), (T1 + 0.08, TV0, 1.15), 0.012, CLOTH, ROPE, sides=4)
s.box((T1 + 0.05, TV0 - 0.14, 1.12), (T1 + 0.12, TV0 + 0.14, 1.18), STEEL, IRON)             # the cleat
for i in range(10):                                  # the rest of the rope, coiled
    a, b = i * math.pi / 5, (i + 1) * math.pi / 5
    s.rod((T1 + 0.35 + 0.18 * math.cos(a), TV0 + 0.18 * math.sin(a), 0.03), (T1 + 0.35 + 0.18 * math.cos(b), TV0 + 0.18 * math.sin(b), 0.03),
          0.022, CLOTH, ROPE, sides=4)
# a ladder against the front of the tower
for u in (0.8, 1.3):
    s.rod((u, TV0 - 0.75, 0), (u, TV0 - 0.08, 2.85), 0.025, WOOD, OAK_LIGHT, sides=5)
for k in range(1, 10):
    f = k / 10
    s.rod((0.8, TV0 - 0.75 + 0.67 * f, 2.85 * f), (1.3, TV0 - 0.75 + 0.67 * f, 2.85 * f), 0.018, WOOD, OAK_LIGHT, sides=4)
s.m.solid((T0 - 0.08, TV0 - 0.75, 0), (T1 + 0.08, TV1 + 0.08, 2.4))

# ------------------------------------------------------------------------------------------------------------- the hanging seat
SU, SV = 7.0, 13.25
for u in (SU - 1.15, SU + 1.15):
    for v in (SV - 0.75, SV + 0.75):
        s.rod((u, v, 0), (u, SV, 3.1), 0.055, CLOTH, (222, 172, 40), sides=6)
    s.m.solid((u - 0.08, SV - 0.75, 0), (u + 0.08, SV + 0.75, 1.9))
s.rod((SU - 1.3, SV, 3.1), (SU + 1.3, SV, 3.1), 0.065, CLOTH, (222, 172, 40), sides=8, caps=True)
SEAT_H = 0.52
for du in (-0.3, 0.3):
    # the two risers, wide apart over the shoulders, down to the sides of the seat
    s.card((SU + du * 0.45, SV, 3.06), (SU + du, SV + 0.14, 1.75), 0.05, CLOTH, OLIVE, across=(0, 1, 0))
    s.card((SU + du, SV + 0.14, 1.75), (SU + du * 0.9, SV + 0.08, SEAT_H), 0.05, CLOTH, OLIVE, across=(0, 1, 0))
    s.card((SU + du, SV + 0.14, 1.75), (SU + du * 0.9, SV - 0.14, SEAT_H), 0.035, CLOTH, OLIVE, across=(1, 0, 0))
    s.box((SU + du - 0.035, SV + 0.12, 1.72), (SU + du + 0.035, SV + 0.16, 1.8), STEEL, (196, 196, 190))
s.box((SU - 0.29, SV - 0.18, SEAT_H - 0.05), (SU + 0.29, SV + 0.12, SEAT_H), CLOTH, (150, 130, 84), tile=0.3)
s.m.solid((SU - 0.29, SV + 0.10, 0.0), (SU + 0.29, SV + 0.34, 1.3))
s.rod((SU - 0.36, SV + 0.12, 1.77), (SU + 0.36, SV + 0.12, 1.77), 0.028, STEEL, (196, 196, 190), sides=6, caps=True)
ring = [(SU + a * 0.46, SEAT_H - 0.02 + b * 0.74) for a, b in SHAPES[1]]           # the pack on the sitter's back
for (a0, z0), (a1, z1) in zip(ring, ring[1:] + ring[:1]):
    s.m.face([(a0, SV + 0.12, z0), (a0, SV + 0.3, z0), (a1, SV + 0.3, z1), (a1, SV + 0.12, z1)], (z0 - z1, 0, a1 - a0), CLOTH, (104, 108, 70), tile=0.4)
for v, n, picture in ((SV + 0.12, -1, CLOTH), (SV + 0.3, 1, 'pl_pack')):
    s.m.face([(a, v, z) for a, z in ring], (0, n, 0), picture, (104, 108, 70), tile=0.4, fit=picture == 'pl_pack')
s.box((SU - 0.06, SV + 0.3, SEAT_H + 0.3), (SU + 0.06, SV + 0.32, SEAT_H + 0.4), CLOTH, (214, 40, 34))
for du in (-1, 1):
    # from the top of the pack to the buckles of the harness, and from its sides to the seat
    s.card((SU + du * 0.14, SV + 0.21, SEAT_H + 0.66), (SU + du * 0.3, SV + 0.14, 1.74), 0.05, CLOTH, OLIVE, across=(0, 1, 0))
    s.card((SU + du * 0.21, SV + 0.21, SEAT_H + 0.2), (SU + du * 0.28, SV + 0.08, SEAT_H), 0.05, CLOTH, OLIVE, across=(0, 1, 0))
# a thick mat under it
s.box((SU - 1.0, SV - 1.05, 0.0), (SU + 1.0, SV + 0.95, 0.05), CLOTH, (70, 96, 128), tile=0.6, skip='z')

# ------------------------------------------------------------------------------------------------------------- the tea corner
TU, TV = 11.55, 13.45
s.box((TU - 0.4, TV - 0.4, 0.70), (TU + 0.4, TV + 0.4, 0.74), WOOD, OAK)
for du in (-0.35, 0.29):
    for dv in (-0.35, 0.29):
        s.box((TU + du, TV + dv, 0), (TU + du + 0.06, TV + dv + 0.06, 0.70), WOOD, OAK_DARK, skip='zZ')
s.m.solid((TU - 0.4, TV - 0.4, 0), (TU + 0.4, TV + 0.4, 0.74))
chair(TU, TV + 0.83, (0, -1), (86, 146, 104))
chair(TU + 0.83, TV, (-1, 0), (214, 206, 186))
for u, v, colour in ((TU - 0.05, TV + 0.24, (60, 92, 150)), (TU + 0.25, TV - 0.05, (196, 70, 52))):
    s.m.vessel((u, v, 0.74), 0.1, 0.038, 0.042, 0.075, colour, (150, 96, 52), sides=8)
s.m.vessel((TU - 0.22, TV - 0.14, 0.74), 0.09, 0.09, 0.11, 0.05, (222, 214, 196), (206, 160, 92), sides=10)     # biscuits
# a small cupboard with the kettle on a ring
s.box((13.25, 14.3, 0), (13.86, 15.2, 0.85), WOOD, (150, 170, 150), skip='z')
s.box((13.245, 14.74, 0.08), (13.25, 14.76, 0.78), STEEL, IRON)
s.m.solid((13.25, 14.3, 0), (13.86, 15.2, 0.85))
s.box((13.36, 14.5, 0.85), (13.68, 14.82, 0.885), STEEL, (60, 60, 64))
s.rod((13.52, 14.66, 0.885), (13.52, 14.66, 1.03), 0.11, STEEL, (196, 200, 204), sides=10, end_radius=0.085, caps=True)
s.rod((13.43, 14.66, 0.97), (13.33, 14.66, 1.04), 0.018, STEEL, (196, 200, 204), sides=5, caps=True)
s.rod((13.46, 14.66, 1.08), (13.58, 14.66, 1.08), 0.014, STEEL, BLACK, sides=5, caps=True)
for u in (13.46, 13.58):
    s.rod((u, 14.66, 1.03), (u, 14.66, 1.08), 0.008, STEEL, BLACK, sides=4)
for i, colour in enumerate(((60, 120, 90), (222, 214, 196))):
    s.m.vessel((13.45 + 0.2 * i, 15.02, 0.85), 0.1, 0.038, 0.042, 0.012, colour, (150, 96, 52), sides=8)

# ---- the photographs on the back wall, over the tea corner and beside the seat
PHOTO_BOX = lambda i: (i % 2 * 512, i // 2 * 384, i % 2 * 512 + 512, i // 2 * 384 + 384)
for i, (u, h, caption) in enumerate(((8.75, 1.82, 'c_wedding'), (9.95, 1.64, 'c_pond'), (11.15, 1.86, 'c_yard'), (12.35, 1.66, 'c_roof'))):
    s.box((u - 0.57, D - 0.02, h - 0.54), (u + 0.57, D - 0.004, h + 0.44), WOOD, OAK_DARK)
    s.box((u - 0.53, D - 0.028, h - 0.50), (u + 0.53, D - 0.02, h + 0.40), CLOTH, (238, 234, 222))
    stuff.paper(None, (u, D - 0.031, h), 1.0, (0, -1, 0), sheet='pl_photos', box=PHOTO_BOX(i), size=(1024, 1024))
    stuff.paper(caption, (u, D - 0.032, h - 0.44), 0.78, (0, -1, 0))
stuff.paper('elsewhere', (10.55, D - 0.012, 2.95), 2.4, (0, -1, 0))

# ---- pack number 1, on a stand under glass, at the end of the shelves
CU, CV = 13.45, 11.25
s.box((CU - 0.27, CV - 0.33, 0), (CU + 0.27, CV + 0.33, 0.82), WOOD, OAK_DARK, skip='z')
s.box((CU - 0.3, CV - 0.36, 0.82), (CU + 0.3, CV + 0.36, 0.86), WOOD, OAK)
s.m.solid((CU - 0.3, CV - 0.36, 0), (CU + 0.3, CV + 0.36, 1.3))
pack(CU + 0.02, CV, 0.875, (142, 134, 96), 0.44, 0.34, 0.22)
s.m.face([(CU - 0.23, CV - 0.29, 0.862), (CU + 0.23, CV - 0.29, 0.862), (CU + 0.23, CV + 0.29, 0.862), (CU - 0.23, CV + 0.29, 0.862)], (0, 0, 1),
         CLOTH, (110, 36, 40))
for du in (-0.27, 0.25):
    for dv in (-0.33, 0.31):
        s.box((CU + du, CV + dv, 0.86), (CU + du + 0.02, CV + dv + 0.02, 1.22), WOOD, OAK_DARK, skip='z')
for dv in (-0.33, 0.31):
    s.box((CU - 0.27, CV + dv, 1.2), (CU + 0.27, CV + dv + 0.02, 1.22), WOOD, OAK_DARK)
for du in (-0.27, 0.25):
    s.box((CU + du, CV - 0.33, 1.2), (CU + du + 0.02, CV + 0.33, 1.22), WOOD, OAK_DARK)
x0, x1, y0, y1, z0, z1 = CU - 0.26, CU + 0.26, CV - 0.32, CV + 0.32, 0.87, 1.21
for ring, n in (([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], (-1, 0, 0)), ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0)),
                ([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0)), ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1))):
    clear.m.face(ring, n, 'a51_glass', fit=True)
stuff.paper('case_tag', (CU - 0.274, CV, 0.72), 0.34, (-1, 0, 0))
s.box((W - 0.03, CV - 0.66, 1.33), (W - 0.015, CV + 0.44, 2.0), WOOD, OAK_DARK)
stuff.paper('card1', (W - 0.033, CV + 0.13, 1.68), 0.5, (-1, 0, 0), tilt=-1.0)
stuff.paper('poppy', (W - 0.034, CV - 0.39, 1.62), 0.44, (-1, 0, 0), tilt=2.5)

# ------------------------------------------------------------------------------------------------------------- lamps


def lamp(u, v, h, radius=0.3):
    s.rod((u, v, h + 0.2), (u, v, H - 0.02), 0.01, STEEL, (50, 50, 54), sides=4)
    s.rod((u, v, h + 0.22), (u, v, h), 0.08, STEEL, (60, 104, 84), sides=10, end_radius=radius, inside=True)
    ring = [(u + math.cos(a) * radius * 0.6, v + math.sin(a) * radius * 0.6, h + 0.08) for a in np.arange(8) * math.pi / 4]
    s.m.face(ring, (0, 0, -1), CLOTH, (255, 240, 196), light=1.35)


for u, v, h in ((7.1, 5.6, 3.8), (7.1, 10.8, 3.8), (0.85, 6.3, 2.3), (TU, TV, 2.2)):
    lamp(u, v, h, 0.3 if u > 1 else 0.22)

shell.m.make()
stuff.m.make()
cloth.m.make()
clear.m.make(glass=True)

# ---- the name on the great doors, beside the wicket

x0, y0, x1, y1 = SHEET['plate']
height = 1.7 * (y1 - y0) / (x1 - x0)
centre = L(10.0, DOORS_OUT - 0.03, 1.85)
ring = np.array([(-0.85, 0, -height / 2), (0.85, 0, -height / 2), (0.85, 0, height / 2), (-0.85, 0, height / 2)])
uv = np.array([(x0 / SW, y1 / SH), (x1 / SW, y1 / SH), (x1 / SW, y0 / SH), (x0 / SW, y0 / SH)])
light = np.tile(np.array((190, 190, 186, 255), np.uint8), (4, 1))
plate = dff.Part(ring, [(0, 1, 2), (0, 2, 3)], np.zeros(2, int), [dff.material('pl_papers')], uv, np.tile((0.0, -1, 0), (4, 1)), light,
                 (light * (0.55, 0.55, 0.6, 1)).astype(np.uint8))
p.wall_sign([plate], tuple(centre))

# ------------------------------------------------------------------------------------------------------------- the building
# The hangar is one model for all six on the airport. Ours gets its own number, without the doors and windows where our room is.
a, b = L(OUT_U - 0.05, 0.0, WIN_H[0]), L(0.06, WIN_V[1], WIN_H[1])
holes = [((a[0], a[1] + WIN_V[0], a[2]), tuple(b)), (tuple(L(HOLE_U[0], DOORS_OUT - 0.1, -0.2)), tuple(L(HOLE_U[1], 0.02, 2.07)))]
parts = []
for q in B.parts:
    for low, high in holes:
        q = cut.part(q, low, high)
    parts.append(q)
solid = B.collision
for low, high in ((L(-0.02, -0.02, -0.3), L(W + 0.02, D + 0.02, H + 0.04)), (L(TUNNEL_U[0], DOORS_OUT - 0.1, -0.3), L(TUNNEL_U[1], 0.0, 2.14)),
                  (L(OUT_U - 0.05, WIN_V[0], WIN_H[0]), L(0.0, WIN_V[1], WIN_H[1]))):
    solid = cut.collision(solid, low, high)
ours = scene.Thing(B.name, B.archive, B.position, B.rows, parts, solid, B.number, B.quaternion)
p.model(ours, 'ar_loft_hangar')
p.context[p.context.index(B)] = p.building = ours
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (B.number, ours.number, *B.position))

# ------------------------------------------------------------------------------------------------------------- the door
p.door('steel', tuple(L(HOLE_U[0] - 0.03, LEAF_V, 0)), 0, (-90, 90))

# ------------------------------------------------------------------------------------------------------------- settings and people
low, high = Wd(-0.2, -0.2, -1.0), Wd(W + 0.2, D + 0.2, H + 0.2)
low, high = np.minimum(low, high), np.maximum(low, high)
low[2], high[2] = Wd(0, 0, -1.0)[2], Wd(0, 0, H + 0.2)[2]
p.ini = '''[Indoor.ParachuteLoft]
; the parachute loft in a hangar of the airport, which never had an enex
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
NameText=Marchbank Parachute Loft
Sky=4
Windows=1
''' % (*low, *high)

h = life.Home(p)
for name, u, v, z in (('street', DOOR_U, -1.7, GROUND), ('inside', DOOR_U, 1.0, 0), ('front', 7.1, 2.4, 0), ('mid', 7.1, 6.0, 0), ('far', 7.1, 8.4, 0),
                      ('back', 7.3, 11.6, 0), ('swing', 7.0, 11.9, 0), ('tea', 10.2, 12.3, 0), ('tea_side', 12.67, 12.25, 0),
                      ('left', 3.7, 11.1, 0), ('sew', 2.3, 6.3, 0), ('cross', 10.6, 11.5, 0), ('packs', 12.7, 9.2, 0), ('book', 6.4, 0.85, 0), ('behind', 10.95, 14.37, 0), ('sew_in', 1.44, 7.15, 0)):
    h.point(name, *L(u, v, z))
h.link('street', 'inside', 'front', 'mid', 'far', 'back', 'swing')
h.link('inside', 'book')
h.link('back', 'tea', 'tea_side')
h.link('back', 'left', 'sew', 'sew_in')
h.link('tea', 'behind')
h.link('tea', 'cross', 'packs')


def spot(name, point, u, v, look, action, up=0.0):
    hu, hv, hz = L(u, v, 0)
    h.spot(name, point, (hu, hv), look, action, hz, up)


spot('fold', 'mid', 6.05, 5.6, (-1, 0), 'wash')
spot('check', 'far', 8.15, 8.4, (1, 0), 'look')
spot('machine', 'sew_in', 1.35, SEW_V[1], (-1, 0), 'at_table')
spot('number', 'packs', 12.75, 8.95, (1, -0.2), 'stand')
spot('tea_back', 'behind', TU, TV + 0.83, (0, -1), 'at_table', 0.05)
spot('tea_side', 'tea_side', TU + 0.83, TV, (-1, 0), 'sit', 0.05)
spot('swing', 'swing', SU, SV, (0, -1), 'sit', SEAT_H - 0.37)
spot('sign', 'book', BU, 1.07, (0, 1), 'talk')
h.away(*L(-8.0, -4.0, GROUND))
h.away(*L(24.0, -4.0, GROUND))
h.person(89, 'woman', {8: 'fold', 11: 'machine', 12: 'tea_side', 13: 'machine', 15: 'fold', 18: 'out'})       # Odile Marchbank
h.person(43, 'man', {8: 'check', 11: 'number', 12: 'out', 13: 'check', 16: 'number', 17: 'check', 19: 'out'})      # Teo Rask
h.person(101, 'man', {9: 'swing', 11: 'tea_back', 13: 'swing', 15: 'sign', 16: 'swing', 17: 'tea_back', 18: 'out'})  # Wendell Pettibone

# ------------------------------------------------------------------------------------------------------------- what must work
p.street = Wd(DOOR_U, -1.7, 0.2)
p.goals = {name: Wd(u, v, 0.1) for name, u, v in (
    ('inside the door', DOOR_U, 1.0), ('at the book', 6.2, 0.9), ('at the first table', 6.2, 5.0), ('at the second table', 8.0, 8.0),
    ('at the sewing machines', 2.4, 5.2), ('at the rack of cloth', 1.5, 1.4), ('at the drying tower', 3.4, 11.8), ('at the seat', 7.0, 11.8),
    ('at the tea table', 10.3, 13.2), ('at the photographs', 8.9, 14.5), ('at pack number 1', 12.6, 11.25), ('at the packs', 12.8, 6.0),
    ('at the lockers', 10.4, 1.3))}
EYES = [Wd(u, v, q) for u, v, q in ((DOOR_U, 1.2, 1.65), (3.0, 3.0, 1.65), (7.0, 7.0, 1.65), (12.6, 4.0, 1.65), (2.5, 10.5, 1.65),
                                    (10.0, 12.2, 1.65), (7.0, 11.6, 1.65), (12.8, 10.0, 1.65), (DOOR_U + 0.2, 0.5, 1.6))]

# ------------------------------------------------------------------------------------------------------------- pictures
VIEWS = {  # name: (eye, target) in the room frame
    'from_door': ((8.2, 0.7, 1.7), (5.8, 9.0, 3.3)),
    'look_up': ((7.0, 2.0, 1.7), (6.6, 8.0, 5.5)),
    'tables': ((7.1, 2.0, 2.3), (6.6, 9.0, 0.8)),
    'table_close': ((6.6, 3.0, 1.9), (4.9, 6.0, 0.9)),
    'packs': ((9.9, 2.2, 1.8), (14.0, 8.0, 1.3)),
    'sewing': ((3.3, 3.0, 1.8), (0.4, 7.2, 1.0)),
    'tower': ((5.2, 9.6, 1.7), (1.2, 14.0, 3.0)),
    'swing': ((8.3, 10.2, 1.6), (6.7, 13.5, 1.2)),
    'tea': ((9.4, 11.2, 1.7), (12.6, 14.6, 1.0)),
    'photos': ((10.6, 12.6, 1.7), (10.6, 15.2, 1.85)),
    'case': ((11.9, 11.2, 1.6), (14.0, 11.25, 1.3)),
    'book': ((6.2, 0.95, 1.65), (6.2, 1.8, 1.05)),
    'doors': ((5.0, 7.0, 1.8), (9.8, 0.0, 1.7)),
    'lockers': ((9.8, 3.2, 1.7), (12.6, 0.4, 0.9)),
    'cloth': ((3.6, 2.9, 1.7), (1.0, 0.3, 1.0)),
    'back_to_front': ((12.0, 14.2, 3.4), (4.0, 3.0, 2.2)),
    'window': ((8.5, 8.0, 1.7), (0.0, 5.0, 7.0)),
    'outside': ((2.0, -16.0, 3.0), (8.0, 0.0, 3.5)),
    'door_out': ((8.4, -4.0, 1.7), (8.3, 0.0, 1.4)),
    'side_out': ((-16.0, -5.0, 3.0), (0.0, 6.0, 6.0)),
}
WHO = (('fold', 'wfost', (6.05, 5.6), (5.0, 5.6)), ('check', 'hmori', (8.15, 8.4), (9.2, 8.4)), ('sign', 'wmyst', (BU, 1.07), (BU, 3.0)))


def people():
    return [film.person(model, Wd(u, v, 0), Wd(lu, lv, 0)) for _, model, (u, v), (lu, lv) in WHO]


TEXTURE_SIZES = {'pl_papers': 1024, 'pl_photos': 1024, None: 256}


def picture(name, size=(1600, 1000), things=None):
    eye, target = VIEWS[name]
    return scene.picture(things or p.things(), Wd(*eye), Wd(*target), size, 78, textures=TEXTURE_SIZES)


def contact(images, columns=2):
    w, h_ = images[0].size
    out = Image.new('RGB', (w * columns, h_ * ((len(images) + columns - 1) // columns)))
    for i, im in enumerate(images):
        out.paste(im, (w * (i % columns), h_ * (i // columns)))
    return out


def plan(cut_h, swings=True):
    return scene.picture(p.things() + people(), Wd(W / 2, D / 2, 21), Wd(W / 2, D / 2 + 0.01, 0), (1100, 1100), 46,
                         cut=Wd(0, 0, cut_h)[2], swings=p if swings else None)


def draw_pictures(folder):
    """Every view in full size into tmp/, the sheet of the best ones and the plan."""
    os.makedirs(os.path.join(folder, 'tmp'), exist_ok=True)
    things = p.things() + people()
    bare = p.things()
    names = [a for a in sys.argv[1:] if a in VIEWS] or list(VIEWS)
    for name in names:
        picture(name, things=bare if name == 'book' else things).save(os.path.join(folder, 'tmp', name + '.png'))
    if not [a for a in sys.argv[1:] if a in VIEWS]:
        contact([picture(n, (800, 450), things) for n in ('from_door', 'back_to_front', 'tables', 'packs', 'tower', 'tea')]).save(
            os.path.join(folder, 'progress.png'))
    plan(2.1).save(os.path.join(folder, 'plan.png'))


if __name__ == '__main__':
    folder = p.save()
    if 'pictures' in sys.argv[1:]:
        draw_pictures(folder)
    else:
        problems = sets.clashes(p) + p.check(EYES) + h.check()
        print('\n'.join(problems) or 'every check passed')
        p.save()
