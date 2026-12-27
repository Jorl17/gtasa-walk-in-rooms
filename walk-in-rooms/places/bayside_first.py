"""The Gannet, the fish restaurant in the steel diner car on the beach of Bayside: the teleport REST2 of Enterable Hidden Interiors.

The room is our own. The room of the game does not fit a diner car of 6 by 17 metres, and other buildings still use it. The car
stands against a cliff, so the counter and the kitchen are along the back and the tables are at the windows towards the sea.

Coordinates are those of the building: x from the cliff to the sea, y along the car, z up. Heights in the room are measured
from its floor, FLOOR. The floor is 0.6 m higher than the sill of the street door, because the sand under the car rises to
that height at one corner, so both doors have a few steps behind them."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import cut
import dff
import music
import scene
import sets
import stairs
import visible
import txd
from place import Place

p = Place('GannetBayside', 'diner_sfw', (-2333.7, 2535.8), 18980)
# The model also stands in San Fierro, so we swap only this one for our own number.
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name)
os.makedirs(OUT, exist_ok=True)

FLOOR = -2.0
HIGH = 2.9                       # floor to ceiling
XB, XF = -2.92, 2.96             # inner faces of the back wall and of the sea wall
YS, YN = -8.30, 8.30             # inner faces of the two ends
CHAMFER = ((2.0, 8.30), (XF, 7.40))
FRONT_LOW, BACK_LOW = -0.60, -0.34   # the floors at the two doors
MOUTH = (-0.89, 0.62)            # the street door, and the painted back door, along x
SILL, HEAD = 0.59, 1.82          # the painted windows of the long side
ESILL, EHEAD = 0.64, 1.83        # and of the ends
END_WINDOWS = ((-2.40, -1.17), (1.36, 1.95))
LONG = ((0.86, 1.56), (1.89, 2.96), (3.33, 4.39), (4.80, 5.46), (5.90, 7.30))
LONG_WINDOWS = [(-b, -a) for a, b in LONG[::-1]] + list(LONG)
BACKDOOR = (-0.58, 0.31)         # the opening of the back door
DOOR_TOP = BACK_LOW + 2.07

pack_texture = p.texture
p.texture = lambda name, picture=None, like=None, plain=False: name.lower() if like and name.lower() in txd.own.get(p.archive, {}) \
    else pack_texture(name, picture, like, plain)
for name, archive in (('jettyfloor02', 'dkcargoshp_las2'), ('darkplanks1', 'cunte_house1'), ('ah_bathplanks', 'whorerooms'),
                      ('ws_decking1', 'gayclub_sfs'), ('csrope02', 'csrope'), ('cj_bulletbrass', 'light_fit_ext'),
                      ('starfish64', 'underwater'), ('sfe_diner3', 'ggatepark')):
    p.texture(name, like=(archive, name))


# ------------------------------------------------------------------------------------------------ pictures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def worn(picture, seed, amount=1.0):
    rng = np.random.default_rng(seed)
    a = np.asarray(picture.convert('RGB'), float)
    h, w = a.shape[:2]
    stains = np.asarray(Image.fromarray(rng.integers(0, 255, (9, 9), np.uint8)).resize((w, h), Image.BICUBIC), float)
    a = a * (1 - 0.14 * amount + 0.14 * amount * stains[..., None] / 255) + rng.normal(0, 4 * amount, (h, w, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')


def line(draw, x0, x1, y, words, size, colour, face):
    f = font(size, face)
    long = draw.textlength(words, font=f)
    assert long < (x1 - x0) * 0.9, 'the text does not fit: ' + words
    draw.text(((x0 + x1 - long) / 2, y), words, font=f, fill=colour)


def row(draw, x0, x1, y, left, right, size, colour, face='segoepr'):
    f = font(size, face)
    assert draw.textlength(left, font=f) + draw.textlength(right, font=f) < (x1 - x0) - 30, left
    draw.text((x0, y), left, font=f, fill=colour)
    draw.text((x1 - draw.textlength(right, font=f), y), right, font=f, fill=colour)


CHALK, YELLOW, SLATE = (228, 230, 222), (240, 214, 120), (36, 42, 44)


def menu_board():
    im = Image.new('RGB', (1024, 512), SLATE)
    d = ImageDraw.Draw(im)
    line(d, 0, 1024, 14, 'THE GANNET  -  off the boat today', 46, YELLOW, 'segoeprb')
    left = (('Fried rockfish', '4.50'), ('Crab roll', '3.75'), ('Chowder, a mug', '1.95'), ('Smoked mackerel', '3.00'))
    right = (('Oysters, six', '3.50'), ('Fries', '.90'), ('Beer', '1.25'), ('Coffee', '.50'))
    for x0, items in ((44, left), (540, right)):
        for i, (what, price) in enumerate(items):
            row(d, x0, x0 + 440, 112 + 82 * i, what, price, 32, CHALK)
    line(d, 0, 1024, 440, 'No boat, no rockfish. Ask first.', 34, (170, 205, 220), 'segoepr')
    return worn(im, 1, 0.7)


def tide_board():
    im = Image.new('RGB', (512, 512), SLATE)
    d = ImageDraw.Draw(im)
    line(d, 0, 512, 12, 'TIDES - BAYSIDE', 46, YELLOW, 'segoeprb')
    row(d, 40, 472, 84, 'day    high', 'low', 34, (170, 205, 220))
    for i, (day, high, low) in enumerate((('MON', '4:12', '10:31'), ('TUE', '5:03', '11:20'), ('WED', '5:55', '12:08'),
                                          ('THU', '6:44', '12:57'), ('FRI', '7:35', '1:49'), ('SAT', '8:27', '2:40'),
                                          ('SUN', '9:18', '3:33'))):
        row(d, 40, 472, 136 + 51 * i, '%s    %s' % (day, high), low, 34, CHALK)
    return worn(im, 2, 0.7)


def note(words, seed, paper=(240, 232, 200)):
    im = Image.new('RGB', (512, 256), paper)
    d = ImageDraw.Draw(im)
    size = 56
    while max(d.textlength(w, font=font(size, 'segoeprb')) for w in words) > 440:
        size -= 2
    for i, w in enumerate(words):
        line(d, 0, 512, 128 - len(words) * size * 0.65 + i * size * 1.3, w, size, (40, 44, 70), 'segoeprb')
    d.ellipse((244, 8, 268, 32), fill=(170, 40, 35))
    return worn(im, seed)


def name_board():
    im = Image.new('RGB', (1024, 256), (28, 44, 78))
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, 1013, 245), outline=(214, 176, 96), width=10)
    line(d, 0, 1024, 26, 'THE GANNET', 118, (236, 226, 196), 'georgiab')
    line(d, 0, 1024, 170, 'FISH  -  CHOWDER  -  COLD BEER', 44, (214, 176, 96), 'georgia')
    return worn(im, 3)


def net_picture():
    """A fishing net: thin tarred cords, knotted in uneven diamonds, with nothing between them."""
    big, step = 512, 64
    im = Image.new('RGBA', (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(3)
    count = big // step
    moved = rng.uniform(-11, 11, (count, 2 * count, 2))

    def knot(column, row):
        x, y = column * step + (row % 2) * step / 2, row * step / 2
        dx, dy = moved[column % count, row % (2 * count)]
        return x + dx, y + dy

    for row in range(-1, 2 * count + 1):
        for column in range(-1, count + 1):
            a = knot(column, row)
            for side in (-1, 0):
                b = knot(column + side + row % 2, row + 1)
                middle = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 5)
                d.line((a, middle, b), fill=(84, 72, 54, 255), width=7)
            d.ellipse((a[0] - 7, a[1] - 7, a[0] + 7, a[1] + 7), fill=(70, 58, 42, 255))
    return im.resize((128, 128), Image.LANCZOS)


BOATS = {'reefer': ((224, 228, 222), (44, 78, 126)), 'marquis': ((232, 230, 220), (40, 66, 104)),
         'tropic': ((230, 232, 228), (150, 52, 40)), 'speeder': ((226, 222, 206), (46, 108, 96))}


def boat(name, at, spin):
    """A boat of the game in its own paint, as a thing that a photo can show. The two key colours of vehicles become paint."""
    parts = dff.read(assets.files().get(name + '.dff'))
    white, stripe = BOATS[name]
    for part in parts:
        for m in part.materials:
            key = tuple(m['colour'][:3])
            paint = white if key == (60, 255, 0) else stripe if key == (255, 0, 175) else None
            if paint:
                m['colour'] = (*paint, 255)
    a = np.radians(spin)
    turn = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]])
    thing = scene.Thing(name, name, at, turn, parts, None, 0)
    thing.flags = 0x200000
    return thing


def photo(name, vessel, at, spin, eye, target, caption, seed, old=False):
    """A framed photo of a boat of the game on the water off Bayside, with the shore of the game behind it."""
    path = os.path.join(OUT, 'photo_%s.png' % name)
    if not os.path.exists(path):
        # The water of the game is in models/particle.txd, which the kit does not read by itself.
        txd.own.setdefault('ar_water', {}).update(txd.textures(open(assets.GAME + 'models/particle.txd', 'rb').read()))
        x, y = at[:2]
        sea = dff.Part(np.array([(x - 600, y - 600, 0), (x + 600, y - 600, 0), (x + 600, y + 600, 0), (x - 600, y + 600, 0)], float),
                       np.array([(0, 1, 2), (0, 2, 3)]), np.zeros(2, int), [dff.material('waterclear256', (105, 150, 165, 255))],
                       np.array([(0, 0), (60, 0), (60, 60), (0, 60)], float), np.tile((0, 0, 1.0), (4, 1)), None, None)
        plane = scene.Thing('sea', 'ar_water', (0, 0, 0), None, [sea], None, 0)
        things = [t for t in scene.around(x, y, 320, lod=False) if t.parts] + [plane, boat(vessel, at, spin)]
        im = scene.picture(things, eye, target, (928, 580), 46).resize((464, 290), Image.LANCZOS)
        a = np.asarray(im).astype(float)
        sky = (abs(a - (150, 185, 215)) <= 3).all(2)
        down = np.linspace(0, 1, 290)[:, None, None]
        a = np.where(sky[..., None], (105, 148, 200) * (1 - down * 1.6).clip(0, 1) + np.array((226, 232, 232)) * (down * 1.6).clip(0, 1), a)
        Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(path)
    im = Image.open(path).convert('RGB')
    if old:
        from PIL import ImageOps
        im = ImageOps.colorize(ImageOps.grayscale(im), (45, 30, 18), (244, 230, 196))
    card = Image.new('RGB', (512, 384), (232, 224, 200))
    card.paste(im, (24, 22))
    d = ImageDraw.Draw(card)
    line(d, 0, 512, 324, caption, 34, (50, 40, 34), 'segoeprb')
    return worn(card, seed, 0.6).resize((512, 512), Image.LANCZOS)


p.texture('gn_menu', menu_board())
p.texture('gn_tides', tide_board())
p.texture('gn_name', name_board())
p.texture('gn_boots', note(['WET BOOTS', 'on the mat, please.', 'Yes, yours, Earl.'], 4))
p.texture('gn_cash', note(['CASH ONLY', 'no IOUs'], 5, (232, 236, 236)))
p.texture('gn_net', net_picture(), plain=True)
p.texture('gn_boat1', photo('reefer', 'reefer', (-2218, 2462, 0.4), 30, (-2200, 2476, 5), (-2219, 2461, 2.0), 'The "Molly Jo", 1981', 6))
p.texture('gn_boat2', photo('marquis', 'marquis', (-2205, 2425, 0.5), 160, (-2170, 2440, 8), (-2206, 2424, 6.5), 'Regatta day', 7))
p.texture('gn_boat3', photo('tropic', 'tropic', (-2244, 2421, 0.6), 45, (-2226, 2436, 5), (-2245, 2420, 2.0), 'Our first season', 8, old=True))
p.texture('gn_boat4', photo('speeder', 'speeder', (-2232, 2432, 0.3), 120, (-2222, 2440, 3.5), (-2232, 2432, 0.8), 'Sunday run, 1987', 9, old=True))

# ------------------------------------------------------------------------------------------------ the shell
shell = sets.Set(p, 'shell', (0, 0, FLOOR), 270, 1)
m = shell.mesh
LOWER = dict(texture='darkplanks1', colour=(205, 190, 180), tile=1.3)
UPPER = dict(texture='ah_bathplanks', colour=(232, 236, 236), tile=1.6)
TILES = dict(texture='mp_gs_kitchwall', colour=(232, 236, 232), tile=1.2)
FLOORING = dict(texture='jettyfloor02', colour=(208, 192, 172), tile=1.7)
WET = dict(texture='jettyfloor02', colour=(128, 126, 130), tile=1.7)
BEAM = (150, 118, 92)
RAILWOOD = (196, 158, 118)


def solid(x0, x1, y0, y1, z0=0.0, z1=HIGH):
    m.solid((x0, y0, z0), (x1, y1, z1))


def quad(pts, normal, **look):
    m.face(pts, normal, **look)


def wall(axis, at, low, high, facing, holes=(), bottom=0.0, top=HIGH, looks=None):
    """An inner wall face in the plane axis = `at` (0: x, 1: y), from low to high on the other axis, seen towards `facing`.
    holes: (from, to, bottom, top). Boards: dark below the sills, driftwood above, with a rail between."""
    edges = sorted({low, high, *[e for h in holes for e in h[:2] if low < e < high]})
    for a, b in zip(edges, edges[1:]):
        inside = [h for h in holes if h[0] <= a + 1e-6 and h[1] >= b - 1e-6]
        spans, z = [], bottom
        for h in sorted(inside, key=lambda h: h[2]):
            if h[2] > z:
                spans.append((z, h[2]))
            z = max(z, h[3])
        if z < top:
            spans.append((z, top))
        for z0, z1 in spans:
            bands = [(z0, z1, looks)] if looks else [(z0, min(z1, SILL - 0.04), LOWER), (max(z0, SILL - 0.04), z1, UPPER)]
            for y0, y1, look in bands:
                if y1 - y0 > 0.005:
                    pts = [(a, y0), (b, y0), (b, y1), (a, y1)]
                    quad([(at, u, z) if axis == 0 else (u, at, z) for u, z in pts], (facing, 0, 0) if axis == 0 else (0, facing, 0), **look)
            if not looks and z0 < SILL - 0.06 and z1 > SILL - 0.02:
                p0, p1 = sorted((at, at + 0.022 * facing))
                if axis == 0:
                    m.box((p0, a, SILL - 0.07), (p1, b, SILL - 0.02), 'darkplanks1', RAILWOOD, skip='x' if facing > 0 else 'X')
                else:
                    m.box((a, p0, SILL - 0.07), (b, p1, SILL - 0.02), 'darkplanks1', RAILWOOD, skip='y' if facing > 0 else 'Y')


def reveal(pts_from, pts_to, normal, **look):
    quad([pts_from[0], pts_from[1], pts_to[1], pts_to[0]], normal, **look)


# The sea wall and the two ends, with their windows.
wall(0, XF, CHAMFER[1][1] * -1, CHAMFER[1][1], -1, [(a, b, SILL, HEAD) for a, b in LONG_WINDOWS])
wall(0, XB, YS, YN, 1)
# The far side of the back wall, so that nobody sees the room through it from inside the cliff.
# The car model is open there, so this face is all that closes it for the add-on, which must never hide it.
back_wall = sets.Mesh(shell)
back_wall.face([(XB - 0.015, -8.42, FRONT_LOW - 0.05), (XB - 0.015, 8.42, FRONT_LOW - 0.05), (XB - 0.015, 8.42, HIGH + 0.1), (XB - 0.015, -8.42, HIGH + 0.1)], (-1, 0, 0), 'metalic_64',
               (90, 90, 92))
face = back_wall.part()
spin = sets.turn(shell.yaw)
face.v, face.normal = face.v @ spin, face.normal @ spin
p.make([face], shell.at, rows=p.building.rows).group = visible.Group.ALWAYS
wall(1, YS, XB, CHAMFER[0][0], 1, [(a, b, ESILL, EHEAD) for a, b in END_WINDOWS] + [(*MOUTH, -1, -FLOOR - 0.05)])
wall(1, YN, XB, CHAMFER[0][0], -1, [(a, b, ESILL, EHEAD) for a, b in END_WINDOWS] + [(*MOUTH, -1, DOOR_TOP + 0.07)])
# The rounded corners towards the sea.
for s in (-1, 1):
    (x0, y0), (x1, y1) = CHAMFER
    a, b = np.array((x0, s * y0)), np.array((x1, s * y1))
    n = (-(y0 - y1), -s * (x1 - x0), 0)
    for z0, z1, look in ((0, SILL - 0.04, LOWER), (SILL - 0.04, HIGH, UPPER)):
        quad([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], n, **look)
    for k in range(4):
        cx, cy = a + (b - a) * (k + 0.5) / 4
        solid(cx - 0.12, cx + 0.14, min(s * (abs(cy) - 0.11), s * (abs(cy) + 0.14)), max(s * (abs(cy) - 0.11), s * (abs(cy) + 0.14)))
    # The floor and the ceiling in the corner.
for x0, x1, y0, y1 in ((XB - 0.1, XB, YS, YN), (XF, XF + 0.1, -7.4, 7.4)):
    solid(x0, x1, y0, y1)
for y0, y1 in ((YS - 0.1, YS), (YN, YN + 0.1)):
    solid(XB, MOUTH[0] - 0.02, y0, y1)
    solid(MOUTH[1] + 0.02, CHAMFER[0][0], y0, y1)
solid(*MOUTH, YS - 0.1, YS, -FLOOR - 0.05, HIGH)
solid(*MOUTH, YN, YN + 0.1, DOOR_TOP + 0.07, HIGH)


def ground(x0, x1, y0, y1, z=0.0, look=FLOORING):
    """A floor from x0 to x1 and y0 to y1. It ends at the rounded corners."""
    for s in (-1, 1):
        pass
    cx0, cy0, cx1, cy1 = *CHAMFER[0], *CHAMFER[1]
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    if x1 > cx0 + 0.01 and (y1 > cy1 or y0 < -cy1):
        s = 1 if y1 > cy1 else -1
        keep = []
        def out(q):
            return (q[0] - cx0) * (cy0 - cy1) + (s * q[1] - cy0) * (cx1 - cx0)
        for a, b in zip(pts, pts[1:] + pts[:1]):
            da, db = out(a), out(b)
            if da <= 1e-9:
                keep.append(a)
            if (da < -1e-9 and db > 1e-9) or (da > 1e-9 and db < -1e-9):
                keep.append(tuple(np.array(a) + (np.array(b) - a) * da / (da - db)))
        pts = keep
    quad([(x, y, z) for x, y in pts], (0, 0, 1), **look)
    m.solid((x0, y0, z - 0.2), (min(x1, XF), y1, z))


# The room floor, around the two stair wells.
WELL_S, WELL_N = -5.95, 6.90
ground(XB, XF, WELL_S, -5.0)
ground(XB, XF, -5.0, WELL_N)
ground(XB, MOUTH[0], YS, WELL_S)
ground(MOUTH[1], XF, YS, WELL_S)
ground(XB, MOUTH[0], WELL_N, YN)
ground(MOUTH[1], XF, WELL_N, YN)
quad([(XB, YS, HIGH), (CHAMFER[0][0], YS, HIGH), (XF, -CHAMFER[1][1], HIGH), (XF, CHAMFER[1][1], HIGH), (CHAMFER[0][0], YN, HIGH), (XB, YN, HIGH)],
     (0, 0, -1), texture='ws_decking1', colour=(236, 228, 206), tile=2.0, light=0.95)
m.solid((XB, YS, HIGH), (XF, YN, HIGH + 0.1))
for y in (-7.2, -4.8, -2.4, 0.0, 2.4, 4.8, 7.2):
    m.box((XB, y - 0.07, HIGH - 0.15), (XF, y + 0.07, HIGH), 'darkplanks1', BEAM, 1.3, skip='ZxX')

# The front door: its landing, three treads up, and the wet floor that people bring in.
x0, x1 = MOUTH
TREAD = 0.4
EDGE = -7.15
ground(x0, x1, -8.47, EDGE, FRONT_LOW, WET)
for i in range(1, 4):
    a, b = EDGE + TREAD * (i - 1), EDGE + TREAD * i
    ground(x0, x1, a, b, FRONT_LOW + 0.15 * i, WET if i < 3 else FLOORING)
for i in range(4):
    y = EDGE + TREAD * i
    z = FRONT_LOW + 0.15 * i
    quad([(x0, y, z), (x1, y, z), (x1, y, z + 0.15), (x0, y, z + 0.15)], (0, -1, 0), texture='darkplanks1', colour=(160, 130, 105), tile=1.0)
    m.box((x0, y - 0.02, z + 0.12), (x1, y, z + 0.155), 'metalic_64', (185, 170, 120), skip='Y')
# Puddles and a mat.
for k, (x, y, rx, ry) in enumerate(((-0.25, -5.4, 0.45, 0.36), (0.27, -4.55, 0.17, 0.24), (-0.2, -3.95, 0.12, 0.1))):
    ring = [(x + rx * (1 + 0.22 * np.sin(3 * a + k)) * np.cos(a), y + ry * (1 + 0.22 * np.cos(2 * a + k)) * np.sin(a))
            for a in np.arange(16) * np.pi / 8]
    quad([(u, v, 0.004 + 0.001 * k) for u, v in ring], (0, 0, 1), texture='jettyfloor02', colour=(104, 101, 100), tile=1.7)
m.box((-0.55, -8.15, FRONT_LOW), (0.3, -7.55, FRONT_LOW + 0.012), 'mp_motel_carpet1', (130, 110, 90), 0.8, skip='z')
# The inside of the well, and the jamb of the door up to the outer wall.
for x, n in ((x0, 1), (x1, -1)):
    quad([(x, YS, FRONT_LOW), (x, WELL_S, FRONT_LOW), (x, WELL_S, 0), (x, YS, 0)], (n, 0, 0), **LOWER)
    quad([(x, -8.47, FRONT_LOW), (x, YS, FRONT_LOW), (x, YS, -FLOOR - 0.05), (x, -8.47, -FLOOR - 0.05)], (n, 0, 0),
         texture='metalic_64', colour=(150, 154, 160), tile=0.8)
    solid(x - 0.07 if n > 0 else x, x if n > 0 else x + 0.07, -8.47, YS, FRONT_LOW, -FLOOR)
    solid(x - 0.07 if n > 0 else x, x if n > 0 else x + 0.07, YS, WELL_S, FRONT_LOW - 0.1, 0.0)
    # The half wall beside the steps, with its cap.
    a, b = (x - 0.07, x) if n > 0 else (x, x + 0.07)
    m.box((a, YS, 0), (b, -6.15, 0.92), solid=True, skip='z', **LOWER)
    m.box((a - 0.025, YS, 0.92), (b + 0.025, -6.12, 0.97), 'darkplanks1', RAILWOOD, solid=True)
quad([(x0, -8.47, -FLOOR - 0.05), (x1, -8.47, -FLOOR - 0.05), (x1, YS, -FLOOR - 0.05), (x0, YS, -FLOOR - 0.05)], (0, 0, -1),
     texture='metalic_64', colour=(150, 154, 160))
# A casing in the doorway, which the leaf covers.
for a, b, z0, z1 in ((x0, x0 + 0.035, FRONT_LOW, -FLOOR - 0.05), (x1 - 0.045, x1, FRONT_LOW, -FLOOR - 0.05),
                     (x0 + 0.035, x1 - 0.045, -FLOOR - 0.085, -FLOOR - 0.05)):
    m.box((a, -8.44, z0), (b, YS, z1), 'metalic_64', (132, 136, 144))
stairs.add(p, (-0.135, EDGE, FLOOR + FRONT_LOW), (-0.135, WELL_S, FLOOR), 1.51, 4)

# The back door: two steps down, and a frame of steel where the door was painted.
ground(x0, x1, 7.2, 8.47, BACK_LOW)
ground(x0, x1, WELL_N, 7.2, BACK_LOW / 2)
for y, z in ((7.2, BACK_LOW), (WELL_N, BACK_LOW / 2)):
    quad([(x0, y, z), (x1, y, z), (x1, y, z - BACK_LOW / 2), (x0, y, z - BACK_LOW / 2)], (0, 1, 0), texture='darkplanks1', colour=(160, 130, 105), tile=1.0)
for x, n in ((x0, 1), (x1, -1)):
    quad([(x, WELL_N, BACK_LOW), (x, YN, BACK_LOW), (x, YN, 0), (x, WELL_N, 0)], (n, 0, 0), **LOWER)
    solid(x - 0.07 if n > 0 else x, x if n > 0 else x + 0.07, WELL_N, YN, BACK_LOW - 0.1, 0.0)
m.box((x1, 7.15, 0), (x1 + 0.07, YN, 0.92), solid=True, skip='z', **LOWER)
m.box((x1 - 0.025, 7.12, 0.92), (x1 + 0.095, YN, 0.97), 'darkplanks1', RAILWOOD, solid=True)
stairs.add(p, (-0.135, 7.2, FLOOR + BACK_LOW + 0.004), (-0.135, WELL_N, FLOOR + 0.004), 1.51, 2)
STEEL_LOOK = dict(texture='metalic_64', colour=(152, 156, 162), tile=0.8)
PANEL = 8.384  # the frame that fills the painted door, behind the leaf
for a, b, z0, z1 in ((x0 - 0.02, BACKDOOR[0], BACK_LOW - 0.3, DOOR_TOP), (BACKDOOR[1], x1 + 0.02, BACK_LOW - 0.3, DOOR_TOP),
                     (x0 - 0.02, x1 + 0.02, DOOR_TOP, DOOR_TOP + 0.12), (*BACKDOOR, BACK_LOW - 0.3, BACK_LOW)):
    # The ribbed steel of the car itself: its upright post beside the door, and the band over the windows.
    u0, u1, v0, v1 = (0.05, 0.14, 0.23, 0.91) if z1 - z0 > 0.5 else (0.1, 0.9, 0.06, 0.2)
    m.face([(a, PANEL, z0), (b, PANEL, z0), (b, PANEL, z1), (a, PANEL, z1)], (0, 1, 0), 'sfe_diner3',
           uv=[(u1, v1), (u0, v1), (u0, v0), (u1, v0)], light=1.0)
for x, n in ((BACKDOOR[0], 1), (BACKDOOR[1], -1)):
    quad([(x, YN, BACK_LOW), (x, PANEL, BACK_LOW), (x, PANEL, DOOR_TOP), (x, YN, DOOR_TOP)], (n, 0, 0), **STEEL_LOOK)
    solid(x0 if n > 0 else x, x if n > 0 else x1, YN, PANEL, BACK_LOW, DOOR_TOP)
quad([(BACKDOOR[0], YN, DOOR_TOP), (BACKDOOR[1], YN, DOOR_TOP), (BACKDOOR[1], PANEL, DOOR_TOP), (BACKDOOR[0], PANEL, DOOR_TOP)], (0, 0, -1), **STEEL_LOOK)
# The sides of the shallow niche that the frame stands in, seen from outside.
NICHE = (x0, x1, BACK_LOW - 0.28, DOOR_TOP + 0.12)
SKIN = 8.49  # where the painted end of the car is
for x, n in ((NICHE[0], 1), (NICHE[1], -1)):
    quad([(x, PANEL, NICHE[2]), (x, SKIN, NICHE[2]), (x, SKIN, NICHE[3]), (x, PANEL, NICHE[3])], (n, 0, 0), **STEEL_LOOK)
for z, n in ((NICHE[2], 1), (NICHE[3], -1)):
    quad([(x0, PANEL, z), (x1, PANEL, z), (x1, SKIN, z), (x0, SKIN, z)], (0, 0, n), **STEEL_LOOK)
# The wall of the end beside the opening of the back door.
for a, b in ((x0, BACKDOOR[0]), (BACKDOOR[1], x1)):
    quad([(a, YN, BACK_LOW), (b, YN, BACK_LOW), (b, YN, DOOR_TOP + 0.07), (a, YN, DOOR_TOP + 0.07)], (0, -1, 0), **LOWER)
quad([(BACKDOOR[0], YN, DOOR_TOP), (BACKDOOR[1], YN, DOOR_TOP), (BACKDOOR[1], YN, DOOR_TOP + 0.07), (BACKDOOR[0], YN, DOOR_TOP + 0.07)], (0, -1, 0), **LOWER)

# The kitchen, behind a wall with a hatch for the plates.
KX, KY = -0.96, 4.20
HATCH = (4.75, 6.15, 1.05, 1.80)
KWAY = (-1.95, -1.00)
for at, facing in ((KX, -1), (KX + 0.07, 1)):
    wall(0, at, KY, YN, facing, [HATCH], bottom=0.0, looks=None if facing > 0 else TILES)
wall(1, KY, XB, KX + 0.07, -1, [(*KWAY, 0, 2.3)])
wall(1, KY + 0.07, XB, KX, 1, [(*KWAY, 0, 2.3)], looks=TILES)
wall(0, XB + 0.004, KY + 0.07, YN, 1, looks=TILES)
wall(1, YN - 0.004, XB, KX, -1, [(*END_WINDOWS[0], ESILL, EHEAD)], looks=TILES)
for x, n in ((KWAY[0], 1), (KWAY[1], -1)):
    quad([(x, KY, 0), (x, KY + 0.07, 0), (x, KY + 0.07, 2.3), (x, KY, 2.3)], (n, 0, 0), **LOWER)
quad([(KWAY[0], KY, 2.3), (KWAY[1], KY, 2.3), (KWAY[1], KY + 0.07, 2.3), (KWAY[0], KY + 0.07, 2.3)], (0, 0, -1), **LOWER)
for y, n in ((HATCH[0], 1), (HATCH[1], -1)):
    quad([(KX, y, HATCH[2]), (KX + 0.07, y, HATCH[2]), (KX + 0.07, y, HATCH[3]), (KX, y, HATCH[3])], (0, n, 0), **LOWER)
quad([(KX, HATCH[0], HATCH[3]), (KX + 0.07, HATCH[0], HATCH[3]), (KX + 0.07, HATCH[1], HATCH[3]), (KX, HATCH[1], HATCH[3])], (0, 0, -1), **LOWER)
m.box((KX - 0.1, HATCH[0] - 0.06, HATCH[2] - 0.05), (KX + 0.2, HATCH[1] + 0.06, HATCH[2] + 0.004), 'darkplanks1', RAILWOOD)
solid(XB, KWAY[0], KY, KY + 0.07)
solid(KWAY[1], KX + 0.07, KY, KY + 0.07)
solid(*KWAY, KY, KY + 0.07, 2.3, HIGH)
solid(KX, KX + 0.07, KY, HATCH[0])
solid(KX, KX + 0.07, HATCH[1], YN)
solid(KX, KX + 0.07, *HATCH[:2], 0, HATCH[2])
solid(KX, KX + 0.07, *HATCH[:2], HATCH[3], HIGH)
ground(XB, KX, KY + 0.07, YN, 0.003, dict(texture='mp_apt1_bathfloor1', colour=(215, 215, 210), tile=1.2))


# ------------------------------------------------------------------------------------------------ things on the walls
def panel(texture, axis, at, facing, along, z, width, tall, frame=(120, 90, 66), deep=0.025):
    a, b = sorted((at, at + deep * facing))
    u0, u1, t = along - width / 2, along + width / 2, at + (deep + 0.003) * facing
    edge = 0.035
    if axis == 0:
        m.box((a, u0 - edge, z - tall / 2 - edge), (b, u1 + edge, z + tall / 2 + edge), 'darkplanks1', frame, skip='x' if facing > 0 else 'X')
        ring = [(t, u0, z - tall / 2), (t, u1, z - tall / 2), (t, u1, z + tall / 2), (t, u0, z + tall / 2)]
        m.face(ring, (facing, 0, 0), texture, fit=True, light=1.0)
    else:
        m.box((u0 - edge, a, z - tall / 2 - edge), (u1 + edge, b, z + tall / 2 + edge), 'darkplanks1', frame, skip='y' if facing > 0 else 'Y')
        ring = [(u0, t, z - tall / 2), (u1, t, z - tall / 2), (u1, t, z + tall / 2), (u0, t, z + tall / 2)]
        m.face(ring, (0, facing, 0), texture, fit=True, light=1.0)


def ring_on_back(y, z, radius, thick, texture, colour, sides=12, x=XB + 0.05):
    pts = [np.array((x, y + radius * np.cos(a), z + radius * np.sin(a))) for a in np.arange(sides + 1) * 2 * np.pi / sides]
    for a, b in zip(pts, pts[1:]):
        m.rod(a, b, thick, texture, colour, sides=5, caps=False)


panel('gn_menu', 0, XB, 1, -1.7, 2.17, 2.1, 1.05)
panel('gn_tides', 0, XB, 1, 2.25, 1.95, 0.95, 0.95)
panel('gn_name', 0, XB, 1, 0.45, 2.45, 1.7, 0.43, (170, 140, 90))
panel('gn_boat1', 0, XB, 1, -4.35, 1.6, 0.9, 0.68)
panel('gn_boat2', 0, XB, 1, -5.55, 1.55, 0.78, 0.6)
panel('gn_boat3', 0, XB, 1, 3.55, 1.6, 0.6, 0.46)
panel('gn_boots', 1, YS, 1, -0.135, 2.3, 0.55, 0.28)
panel('gn_cash', 0, XB, 1, 3.55, 1.12, 0.36, 0.2)
panel('gn_boat4', 1, YN, -1, 2.55 - 0.9, 2.3, 0.6, 0.45)
# A ship's wheel between the photos.
ring_on_back(-6.85, 1.65, 0.34, 0.032, 'darkplanks1', RAILWOOD)
for k in range(8):
    a = k * np.pi / 4
    m.rod((XB + 0.05, -6.85, 1.65), (XB + 0.05, -6.85 + 0.45 * np.cos(a), 1.65 + 0.45 * np.sin(a)), 0.016, 'darkplanks1', RAILWOOD, sides=5)
m.rod((XB, -6.85, 1.65), (XB + 0.1, -6.85, 1.65), 0.075, 'cj_bulletbrass', sides=8)
# Starfish from the game, dried, on the boards.
for y, z, r, turn in ((4.0, 2.2, 0.17, 0.3), (-3.1, 1.25, 0.12, 1.4)):
    middle = (XB + 0.03, y, z)
    for arm in range(5):
        at = lambda angle, far: (XB + 0.012, y + far * np.cos(angle), z + far * np.sin(angle))
        a = turn + arm * 2 * np.pi / 5
        for side in (-1, 1):
            hollow = at(a + side * np.pi / 5, 0.38 * r)
            corners = [middle, hollow, at(a, r)] if side < 0 else [middle, at(a, r), hollow]
            m.face(corners, (1, 0, 0), 'starfish64', uv=[(0.5, 0.5), (0.3, 0.7), (0.7, 0.3)], light=1.0 if side < 0 else 0.8)

# The back bar: two shelves with mugs and bottles, and a low cupboard.
m.box((XB, -3.3, 0), (XB + 0.34, 3.3, 0.86), 'darkplanks1', (180, 160, 150), 1.0, skip='xz', solid=True)
m.box((XB, -3.34, 0.86), (XB + 0.38, 3.34, 0.9), 'darkplanks1', RAILWOOD, skip='x')


def around(y, z, radius):
    """The six corners of a round thing on the back bar. Two sides are at the back."""
    return [np.array((XB + 0.1 + radius * np.cos(a), y + radius * np.sin(a), z)) for a in np.arange(7) * np.pi / 3]


def on_shelf(y, z0, z1, r0, r1, colour, inside=False):
    """The sides of a round thing on the back bar that somebody in the room can see: not the two at the back, against the
    wall. inside=True: the inner side of an open mug, of which only the far part is seen."""
    low, high = around(y, z0, r0), around(y, z1, r1)
    for i in range(6):
        out = np.array((np.cos((i + 0.5) * np.pi / 3), np.sin((i + 0.5) * np.pi / 3), 0))
        if (out[0] > 0.6) if inside else (out[0] < -0.6):
            continue
        m.face([low[i], low[i + 1], high[i + 1], high[i]], -out if inside else out, 'cj_white_wall2', colour, 0.5)


rnd = np.random.default_rng(11)
for z in (1.22, 1.52):
    m.box((XB, -0.4, z - 0.035), (XB + 0.2, 3.0 if z < 1.3 else 1.4, z), 'darkplanks1', RAILWOOD, skip='x')
    y = -0.32
    while y < (2.9 if z < 1.3 else 1.25):
        if rnd.random() < 0.55:
            h, c = 0.19 + 0.07 * rnd.random(), ((34, 78, 40), (104, 56, 18), (150, 168, 158), (40, 52, 30))[rnd.integers(4)]
            # A bottle: the body with its label, the shoulder, the neck and the cap.
            on_shelf(y, z, z + h * 0.58, 0.038, 0.038, c)
            on_shelf(y, z + h * 0.58, z + h * 0.75, 0.038, 0.014, c)
            on_shelf(y, z + h * 0.75, z + h * 0.94, 0.014, 0.014, c)
            on_shelf(y, z + h * 0.94, z + h, 0.018, 0.018, (196, 190, 170))
            m.face(around(y, z + h, 0.018)[:-1], (0, 0, 1), 'cj_white_wall2', (196, 190, 170), 0.5)
            on_shelf(y, z + h * 0.15, z + h * 0.45, 0.0395, 0.0395, (226, 214, 178))
        else:
            # A mug with a blue band and a handle. The coffee stands well under the rim, inside the inner side.
            on_shelf(y, z, z + 0.06, 0.04, 0.04, (232, 228, 214))
            on_shelf(y, z + 0.06, z + 0.095, 0.04, 0.04, (60, 90, 140))
            on_shelf(y, z + 0.072, z + 0.095, 0.04, 0.04, (232, 228, 214), inside=True)
            m.face(around(y, z + 0.072, 0.04)[:-1], (0, 0, 1), 'cj_white_wall2', (96, 66, 44), light=1.0)
            for a, b in (((0.038, 0.08), (0.07, 0.05)), ((0.07, 0.05), (0.038, 0.02))):
                m.rod((XB + 0.1, y + a[0], z + a[1]), (XB + 0.1, y + b[0], z + b[1]), 0.008, 'cj_white_wall2', (232, 228, 214),
                      sides=3, caps=False)
        y += 0.13 + 0.05 * rnd.random()


def float_ball(at, radius, colour):
    """A glass float in its knot of rope."""
    at = np.array(at, float)
    levels = (-1.0, -0.62, 0.62, 1.0)
    for a, b in zip(levels, levels[1:]):
        r0, r1 = radius * np.sqrt(max(1 - a * a, 0.04)), radius * np.sqrt(max(1 - b * b, 0.04))
        m.rod(at + (0, 0, a * radius), at + (0, 0, b * radius), r0, 'cj_white_wall2', colour, sides=6, caps=False, end_radius=r1)
    m.rod(at + (0, 0, radius), at + (0, 0, radius + 0.05), 0.012, 'csrope02', sides=4)
    ring = [at + radius * 1.02 * np.array((0, np.cos(a), np.sin(a))) for a in np.arange(7) * np.pi / 3]
    for a, b in zip(ring, ring[1:]):
        m.rod(a, b, 0.006, 'csrope02', sides=3, caps=False)


GREEN, AMBER, BLUE = (70, 150, 110), (195, 130, 45), (60, 100, 160)
for y, z, r, c in ((-5.0, 2.45, 0.13, GREEN), (-4.72, 2.3, 0.1, AMBER), (-4.45, 2.42, 0.09, BLUE), (3.9, 2.52, 0.12, AMBER),
                   (4.0, 1.75, 0.08, GREEN), (-7.75, 2.3, 0.12, BLUE), (-7.55, 2.1, 0.09, GREEN)):
    float_ball((XB + r + 0.03, y, z), r, c)
    m.rod((XB + r + 0.03, y, z + r), (XB + r + 0.03, y, HIGH), 0.007, 'csrope02', sides=3, caps=False)

# The ship's bell over the end of the counter, on a chain from the ceiling.
m.rod((-0.98, 3.0, 2.12), (-0.98, 3.0, HIGH), 0.01, colour=(70, 70, 74), sides=4, caps=False)
m.rod((-0.98, 3.0, 2.02), (-0.98, 3.0, 2.12), 0.012, colour=(70, 70, 74), sides=5)
for z0, z1, r0, r1 in ((1.99, 2.03, 0.045, 0.07), (1.9, 1.99, 0.09, 0.07), (1.84, 1.9, 0.12, 0.09), (1.815, 1.84, 0.14, 0.12)):
    m.rod((-0.98, 3.0, z0), (-0.98, 3.0, z1), r0, 'cj_bulletbrass', sides=10, caps=z1 > 2, end_radius=r1)
m.face([(-0.98 + 0.14 * np.cos(a), 3.0 + 0.14 * np.sin(a), 1.815) for a in np.arange(10) * np.pi / 5], (0, 0, -1), 'cj_bulletbrass', (120, 100, 70))
m.rod((-0.98, 3.0, 1.72), (-0.98, 3.0, 1.82), 0.008, 'csrope02', sides=4)

# Coat pegs by the door with a yellow oilskin and its hat, and two barrels with a coil of rope.
m.box((0.98, YS, 1.55), (1.36, YS + 0.03, 1.65), 'darkplanks1', RAILWOOD, skip='y')
OILSKIN, SHADE = (208, 150, 16), (168, 116, 10)
X = 1.18
for x in (1.03, X):
    m.rod((x, YS + 0.03, 1.6), (x, YS + 0.11, 1.63), 0.012, 'cj_bulletbrass', sides=4)
m.box((X - 0.17, YS + 0.04, 0.82), (X + 0.17, YS + 0.12, 1.5), 'cj_white_wall2', OILSKIN)
m.rod((X - 0.02, YS + 0.08, 1.62), (X - 0.14, YS + 0.08, 1.42), 0.045, 'cj_white_wall2', OILSKIN, sides=4)
m.rod((X + 0.02, YS + 0.08, 1.62), (X + 0.14, YS + 0.08, 1.42), 0.045, 'cj_white_wall2', OILSKIN, sides=4)
for side in (-1, 1):
    m.rod((X + side * 0.17, YS + 0.08, 1.4), (X + side * 0.23, YS + 0.08, 0.95), 0.05, 'cj_white_wall2', SHADE, sides=6,
          end_radius=0.042)
m.box((X - 0.008, YS + 0.12, 0.82), (X + 0.008, YS + 0.123, 1.5), 'cj_white_wall2', SHADE, skip='y')
for z in (0.95, 1.1, 1.25, 1.38):
    m.box((X + 0.02, YS + 0.12, z), (X + 0.045, YS + 0.13, z + 0.025), 'metalic_64', (60, 56, 52), skip='y')
m.rod((1.03, YS + 0.1, 1.62), (1.03, YS + 0.1, 1.64), 0.11, 'cj_white_wall2', SHADE, sides=8)
m.rod((1.03, YS + 0.1, 1.64), (1.03, YS + 0.1, 1.72), 0.07, 'cj_white_wall2', OILSKIN, sides=8, end_radius=0.04)


def coil(x, y, z, radius=0.22, turns=2):
    for k in range(turns):
        r = radius - 0.045 * k
        pts = [np.array((x + r * np.cos(a), y + r * np.sin(a), z + 0.025 + 0.012 * k)) for a in np.arange(9) * np.pi / 4]
        for a, b in zip(pts, pts[1:]):
            m.rod(a, b, 0.024, 'csrope02', sides=3, caps=False)


def barrel(x, y, height=0.85, radius=0.3):
    for z0, z1, r0, r1 in ((0, 0.3, 0.86, 1.0), (0.3, 0.7, 1.0, 1.0), (0.7, 1.0, 1.0, 0.86)):
        m.rod((x, y, z0 * height), (x, y, z1 * height), r0 * radius, 'darkplanks1', (215, 185, 160), sides=10, caps=z0 > 0.5, end_radius=r1 * radius)
    for z, r in ((0.08, 0.91), (0.3, 1.02), (0.7, 1.02), (0.92, 0.91)):
        m.rod((x, y, z * height - 0.022), (x, y, z * height + 0.022), r * radius, 'metalic_64', (90, 80, 74), sides=10, caps=False)
    m.solid((x - radius, y - radius, 0), (x + radius, y + radius, height))


barrel(1.85, -7.75)
barrel(2.5, -7.15, 0.7, 0.27)
coil(1.85, -7.75, 0.85)


nets = sets.Mesh(shell)  # everything with a hole in it: made as one see-through mesh below


def pot(x, y, z, turned=False):
    """A lobster pot: a slatted box of thin laths over netting."""
    w, d, h = (0.28, 0.4, 0.34) if turned else (0.4, 0.28, 0.34)
    look = dict(texture='darkplanks1', colour=(200, 172, 140))
    for sx in (-w, w - 0.03):
        for sy in (-d, d - 0.03):
            m.box((x + sx, y + sy, z), (x + sx + 0.03, y + sy + 0.03, z + h), skip='zZ', **look)
    for zz in (0.0, h - 0.025):
        for sy in (-d, d - 0.025):
            m.box((x - w, y + sy, z + zz), (x + w, y + sy + 0.025, z + zz + 0.025), skip='xX', **look)
        for sx in (-w, w - 0.025):
            m.box((x + sx, y - d, z + zz), (x + sx + 0.025, y + d, z + zz + 0.025), skip='yY', **look)
    for k in (-0.5, 0.0, 0.5):
        m.box((x + k * w * 1.4 - 0.015, y - d, z + h), (x + k * w * 1.4 + 0.015, y + d, z + h + 0.015), skip='z', **look)
    # The netting inside the laths.
    corners = [(x - w + 0.02, y - d + 0.02), (x + w - 0.02, y - d + 0.02), (x + w - 0.02, y + d - 0.02), (x - w + 0.02, y + d - 0.02)]
    for (ax, ay), (bx, by), normal in zip(corners, corners[1:] + corners[:1], ((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))):
        nets.face([(ax, ay, z), (bx, by, z), (bx, by, z + h), (ax, ay, z + h)], normal, 'gn_net', tile=0.45, light=0.9)


for x, y, z, t in ((-2.45, -7.9, 0, False), (-2.45, -7.3, 0, False), (-2.45, -7.62, 0.355, False), (-2.55, -6.6, 0, True)):
    pot(x, y, z, t)
m.solid((-2.87, -8.2, 0), (-2.03, -6.2, 0.7))
coil(-2.45, -7.62, 0.72, 0.18, 2)

# Oars crossed over the passage to the kitchen.
for a, b in (((-2.3, KY - 0.04, 2.36), (-0.95, KY - 0.04, 2.82)), ((-0.95, KY - 0.07, 2.36), (-2.3, KY - 0.07, 2.82))):
    a, b = np.array(a), np.array(b)
    m.rod(a, b, 0.022, 'darkplanks1', RAILWOOD, sides=6)
    d = (b - a) / np.linalg.norm(b - a)
    m.rod(a - d * 0.02, a + d * 0.34, 0.068, 'darkplanks1', (225, 200, 170), sides=4, end_radius=0.05)
m.make()

# Nets: along the wall over the counter and in the two corners towards the sea, sagging between their pins.


def net(a, b, drop, hang, out):
    """A net pinned at a and b, hanging `drop` down with a sag, `out` away from the wall in the middle."""
    a, b, out = (np.array(v, float) for v in (a, b, out))
    steps = 6
    previous = None
    for i in range(steps + 1):
        t = i / steps
        sag = 4 * t * (1 - t)
        top = a + (b - a) * t + (0, 0, -0.16 * sag)
        bottom = top + (0, 0, -drop * (0.45 + 0.55 * sag)) + out * sag
        if previous:
            normal = np.cross(top - previous[0], previous[1] - previous[0])
            nets.face([previous[0], top, bottom, previous[1]], normal, 'gn_net', tile=0.7, light=0.9)
        previous = top, bottom


net((XB + 0.03, -6.1, 2.86), (XB + 0.03, -3.0, 2.86), 0.7, 0, (0.18, 0, 0))
net((XB + 0.03, 1.5, 2.88), (XB + 0.03, 4.1, 2.88), 0.42, 0, (0.16, 0, 0))
net((XB + 0.05, -6.6, 2.88), (-1.2, YS + 0.05, 2.88), 0.6, 0, (0.25, 0.25, 0))
net((2.93, 6.4, 2.86), (1.0, YN - 0.04, 2.86), 0.55, 0, (-0.2, -0.2, 0))
net((-0.9, KY - 0.05, 2.87), (-2.9, KY - 0.05, 2.87), 0.16, 0, (0, -0.1, 0))

# ------------------------------------------------------------------------------------------------ windows
# The glass of the game has lines that look like cracks, so the panes are our own clear glass.
p.texture('gn_glass', Image.new('RGBA', (16, 16), (170, 200, 205, 40)), plain=True)


def pane(corners, inward):
    nets.face(corners, inward, 'gn_glass', uv=[(0, 1), (1, 1), (1, 0), (0, 0)])


# The hole of a window is from a to b; the pane is inside its frame, in the middle of the sash.
for a, b in LONG_WINDOWS:
    x, a2, b2, low, high = XF + 0.105, a + 0.085, b - 0.085, FLOOR * 0 + SILL + 0.085, HEAD - 0.085
    pane([(x, a2, low), (x, b2, low), (x, b2, high), (x, a2, high)], (-1, 0, 0))
for y, out in ((YS, -1), (YN, 1)):
    for a, b in END_WINDOWS:
        v, a2, b2, low, high = y + out * 0.116, a + 0.085, b - 0.085, ESILL + 0.085, EHEAD - 0.085
        pane([(a2, v, low), (b2, v, low), (b2, v, high), (a2, v, high)], (0, -out, 0))
nets.make(glass=True)
for a, b in LONG_WINDOWS:
    sets.window(p, (XF, (a + b) / 2, FLOOR), 180, width=b - a, sill=SILL, height=HEAD - SILL, wall=0.15, panes=1,
                frame=(176, 182, 186), drapes=None, glass=False)
for y, facing in ((YS, 90), (YN, 270)):
    for a, b in END_WINDOWS:
        sets.window(p, ((a + b) / 2, y, FLOOR), facing, width=b - a, sill=ESILL, height=EHEAD - ESILL, wall=0.17, panes=1,
                    frame=(176, 182, 186), drapes=None, glass=False)

# ------------------------------------------------------------------------------------------------ counter, kitchen, tables
NAVY = (44, 62, 96)
sets.counter(p, (-1.78, 0.0, FLOOR), 0, width=6.4, front='darkplanks1', front_colour=(150, 160, 190), top='darkplanks1',
             top_colour=(214, 172, 126), style='slats', till=True, items=('coffee', 'jar', 'papers'), seed=4)
STOOLS_Y = (-2.5, -1.5, -0.5, 0.5, 1.5, 2.5)
sets.stools(p, (-1.09, 0.0, FLOOR), 0, count=6, spacing=1.0, colour=NAVY, seed=2)

sets.kitchen(p, (XB, 5.5, FLOOR), 0, units=('fridge', 'sink'), style='green', splash=None, wall_shelf=False,
             things=0, seed=5)

# The radio on the back bar.
radio = p.add(2103, (XB + 0.19, -0.85, FLOOR + 0.9))
low = np.vstack([q.v for q in radio.parts]).min(0)
radio.parts = list(radio.parts)
radio.rows = sets.turn(90) @ p.building.rows
points = np.vstack([q.v for q in radio.parts]) @ sets.turn(90)
radio.position = p.world((XB + 0.19 - (points.min(0) + points.max(0))[0] / 2, -0.85 - (points.min(0) + points.max(0))[1] / 2,
                          FLOOR + 0.9 - points.min(0)[2]))[0]
music.add(p, 'radio', (XB + 0.32, -0.85, FLOOR + 1.1), 'K-Rose', hours=(8, 22), volume=0.35, reach=13)

furniture = sets.Set(p, 'tables', (0, 0, FLOOR), 270, 9)
furniture.note['seats'] = True
f = furniture.mesh
WOODT, LEG = (206, 168, 124), (120, 96, 78)


def chair(x, y, towards):
    """A wooden chair with its seat at (x, y). towards: the direction that the sitter looks, a unit vector along x or y."""
    fx, fy = towards

    def at(a, b, z):
        """a: forward, b: across."""
        return np.array((x + fx * a - fy * b, y + fy * a + fx * b, z))

    def block(a0, a1, b0, b1, z0, z1, **look):
        q, r = at(a0, b0, z0), at(a1, b1, z1)
        f.box(np.minimum(q, r), np.maximum(q, r), **look)

    for a in (-0.18, 0.18):
        for b in (-0.18, 0.18):
            f.rod(at(a, b, 0), at(a, b, 0.43), 0.022, 'darkplanks1', LEG, sides=4, caps=False)
    block(-0.22, 0.22, -0.22, 0.22, 0.42, 0.47, texture='darkplanks1', colour=WOODT)
    for b in (-0.19, 0.19):
        f.rod(at(-0.19, b, 0.47), at(-0.23, b, 0.96), 0.022, 'darkplanks1', LEG, sides=4, caps=False)
    block(-0.245, -0.205, -0.2, 0.2, 0.72, 0.93, texture='darkplanks1', colour=WOODT)
    q, r = at(-0.2, -0.2, 0), at(0.2, 0.2, 0.47)
    f.solid(tuple(np.minimum(q, r)), tuple(np.maximum(q, r)))
    q, r = at(-0.26, -0.2, 0.47), at(-0.2, 0.2, 0.96)
    f.solid(tuple(np.minimum(q, r)), tuple(np.maximum(q, r)))


def lamp_jar(x, y):
    """A storm lamp on a table."""
    f.rod((x, y, 0.76), (x, y, 0.79), 0.05, 'cj_bulletbrass', sides=6)
    f.rod((x, y, 0.79), (x, y, 0.9), 0.032, 'cj_white_wall2', (255, 214, 140), sides=6, caps=False)
    f.rod((x, y, 0.9), (x, y, 0.93), 0.045, 'cj_bulletbrass', sides=6, end_radius=0.015)


def plate(x, y):
    f.face([(x + 0.14 * np.cos(a), y + 0.14 * np.sin(a), 0.767) for a in np.arange(10) * np.pi / 5], (0, 0, 1), 'cj_white_wall2',
           (240, 238, 228), light=1.0)
    f.face([(x + dx, y + dy, 0.774) for dx, dy in ((-0.09, -0.02), (-0.03, -0.06), (0.08, -0.01), (-0.02, 0.05))], (0, 0, 1),
           'cj_white_wall2', (196, 140, 70), light=1.0)


def mug(x, y):
    f.rod((x, y, 0.76), (x, y, 0.87), 0.04, 'cj_white_wall2', (232, 230, 218), sides=8, caps=False)
    f.face([(x + 0.04 * np.cos(a), y + 0.04 * np.sin(a), 0.85) for a in np.arange(8) * np.pi / 4], (0, 0, 1), 'darkplanks1', (130, 90, 60))


def table(x, y, wide=0.85, long=0.72):
    for sx in (-1, 1):
        for sy in (-1, 1):
            f.rod((x + sx * (wide / 2 - 0.08), y + sy * (long / 2 - 0.08), 0), (x + sx * (wide / 2 - 0.08), y + sy * (long / 2 - 0.08), 0.71),
                  0.032, 'darkplanks1', LEG, sides=5, caps=False)
    f.box((x - wide / 2, y - long / 2, 0.71), (x + wide / 2, y + long / 2, 0.76), 'darkplanks1', WOODT, 0.8)
    f.solid((x - wide / 2, y - long / 2, 0), (x + wide / 2, y + long / 2, 0.76))


TX = 2.28
TABLES = (-4.0, -1.35, 1.35, 4.0)
for k, y in enumerate(TABLES):
    table(TX, y)
    for s in (-1, 1):
        chair(TX, y + s * 0.62, (0, -s))
    lamp_jar(TX + 0.28, y)
    if k != 1:
        plate(TX - 0.08, y - 0.17 if k % 2 else y + 0.17)
        mug(TX - 0.3, y - 0.2 if k % 2 else y + 0.2)
    else:
        mug(TX - 0.1, y + 0.2)
# The big table in the corner towards the sea, and the small one by the end window at the front.
table(1.85, 6.35, 0.9, 0.9)
for at, towards in (((1.85, 5.65), (0, 1)), ((1.85, 7.05), (0, -1)), ((2.55, 6.35), (-1, 0))):
    chair(*at, towards)
lamp_jar(1.85, 6.35)
plate(1.85, 6.05)
mug(2.1, 6.6)
table(-1.95, -5.3, 0.72, 0.72)
chair(-2.57, -5.3, (1, 0))
chair(-1.33, -5.3, (-1, 0))
mug(-2.3, -5.2)
lamp_jar(-1.8, -5.55)
# The tap of the sink.
TAP = dict(texture='metalic_64', colour=(215, 218, 224), sides=5)
f.rod((XB + 0.1, 5.75, 0.9), (XB + 0.1, 5.75, 1.2), 0.018, **TAP)
f.rod((XB + 0.1, 5.75, 1.2), (XB + 0.34, 5.75, 1.2), 0.016, **TAP)
f.rod((XB + 0.34, 5.75, 1.21), (XB + 0.34, 5.75, 1.13), 0.016, **TAP)


def disc(x, y, z, radius, colour, sides=8):
    f.face([(x + radius * np.cos(a), y + radius * np.sin(a), z) for a in np.arange(sides) * 2 * np.pi / sides], (0, 0, 1),
           'metalic_64', colour, light=1.0)


# The cooker, with a frying pan and a deep pot with its basket for the fries.
IRON, STEELGREY = (50, 48, 48), (165, 168, 172)
CY = 7.08
f.box((XB, CY - 0.36, 0), (XB + 0.64, CY + 0.36, 0.9), 'metalic_64', STEELGREY, skip='xz', solid=True)
f.box((XB + 0.64, CY - 0.27, 0.22), (XB + 0.655, CY + 0.27, 0.66), 'metalic_64', IRON, skip='x')
f.rod((XB + 0.685, CY - 0.26, 0.72), (XB + 0.685, CY + 0.26, 0.72), 0.014, **TAP)
for k in range(4):
    f.rod((XB + 0.64, CY - 0.24 + 0.16 * k, 0.82), (XB + 0.67, CY - 0.24 + 0.16 * k, 0.82), 0.025, 'metalic_64', IRON, sides=4)
for x in (0.18, 0.47):
    for y in (-0.19, 0.19):
        disc(XB + x, CY + y, 0.903, 0.11, IRON, 6)
f.rod((XB + 0.47, CY - 0.19, 0.903), (XB + 0.47, CY - 0.19, 0.945), 0.13, 'metalic_64', IRON, sides=8, caps=False, inside=True)
disc(XB + 0.47, CY - 0.19, 0.918, 0.128, (78, 72, 66))
f.rod((XB + 0.56, CY - 0.28, 0.935), (XB + 0.74, CY - 0.42, 0.94), 0.016, 'darkplanks1', LEG, sides=4)
f.rod((XB + 0.22, CY + 0.19, 0.903), (XB + 0.22, CY + 0.19, 1.1), 0.15, 'metalic_64', STEELGREY, sides=8, caps=False, inside=True)
disc(XB + 0.22, CY + 0.19, 1.05, 0.148, (186, 138, 62), 8)
for y in (-0.07, 0.07):
    f.rod((XB + 0.33, CY + 0.19 + y, 1.08), (XB + 0.55, CY + 0.19 + y * 0.3, 1.2), 0.008, caps=False, **TAP)
f.rod((XB + 0.55, CY + 0.17, 1.2), (XB + 0.55, CY + 0.21, 1.2), 0.016, 'darkplanks1', LEG, sides=4)

f.make()
furniture.occupies((TX - 0.45, -4.9, 0), (TX + 0.45, 4.9, 1.0))
furniture.occupies((1.35, 5.4, 0), (2.8, 7.35, 1.0))

# Ship lanterns from the beams.
lamps = sets.Set(p, 'lanterns', (0, 0, FLOOR), 270, 3)
g = lamps.mesh
LANTERNS = [(TX, y) for y in (-4.8, -2.4, 0.0, 2.4, 4.8)] + [(-0.7, -2.4), (-0.7, 2.4), (-1.9, -4.8), (1.85, 7.2), (-1.9, 7.2), (0.0, -7.2)]
for x, y in LANTERNS:
    top = HIGH - 0.15
    g.rod((x, y, top - 0.22), (x, y, top), 0.007, colour=(45, 45, 48), sides=3, caps=False)
    g.rod((x, y, top - 0.28), (x, y, top - 0.22), 0.1, 'cj_bulletbrass', sides=8, end_radius=0.03)
    g.rod((x, y, top - 0.46), (x, y, top - 0.28), 0.072, 'cj_white_wall2', (255, 222, 150), sides=8, caps=False)
    g.face([(x + 0.072 * np.cos(a), y + 0.072 * np.sin(a), top - 0.459) for a in np.arange(8) * np.pi / 4], (0, 0, -1), 'cj_white_wall2',
           (255, 236, 180), light=1.38)
    for a in np.arange(4) * np.pi / 2:
        dx, dy = 0.078 * np.cos(a), 0.078 * np.sin(a)
        g.rod((x + dx, y + dy, top - 0.47), (x + dx, y + dy, top - 0.27), 0.006, 'cj_bulletbrass', sides=3, caps=False)
    g.rod((x, y, top - 0.49), (x, y, top - 0.46), 0.085, 'cj_bulletbrass', sides=8)
g.make()

# The mop and its pail by the wet floor.
mop = p.add(1778, (0.95, -5.75, FLOOR))
low, high = np.vstack([q.v for q in mop.parts]).min(0), np.vstack([q.v for q in mop.parts]).max(0)
mop.position = p.world((1.05 - (low + high)[0] / 2, -5.8 - (low + high)[1] / 2, FLOOR - low[2]))[0]

# ------------------------------------------------------------------------------------------------ the building
parts = []
for q in p.building.parts:
    for low, high in ([((2.85, a, FLOOR + SILL), (3.3, b, FLOOR + HEAD)) for a, b in LONG_WINDOWS]
                      + [((a, y0, FLOOR + ESILL), (b, y1, FLOOR + EHEAD)) for a, b in END_WINDOWS for y0, y1 in ((-8.7, -8.2), (8.2, 8.7))]
                      # The dark recess behind the street door.
                      + [((-0.93, -8.40, -2.75), (0.66, -5.9, -0.05)),
                         # The painted back door.
                         ((MOUTH[0], 8.2, FLOOR + BACK_LOW - 0.28), (MOUTH[1], 8.7, FLOOR + DOOR_TOP + 0.1)),
                         # A step under the back door that the sand covers. The kit would take it for a floor beyond the door,
                         # and so the door for one between two rooms.
                         ((-1.05, 8.53, -3.1), (0.8, 9.6, -2.55))]):
        q = cut.part(q, low, high)
    parts.append(q)
free = p.building.collision
for low, high in ([((-2.95, -8.40, -2.75), (3.04, 8.40, 0.95)),
                   ((MOUTH[0], -8.7, -2.6), (MOUTH[1], -8.3, -0.05)),
                   ((BACKDOOR[0], 8.2, FLOOR + BACK_LOW), (BACKDOOR[1], 8.8, FLOOR + DOOR_TOP))]
                  + [((2.9, a, FLOOR + SILL), (3.3, b, FLOOR + HEAD)) for a, b in LONG_WINDOWS]
                  + [((a, y0, FLOOR + ESILL), (b, y1, FLOOR + EHEAD)) for a, b in END_WINDOWS for y0, y1 in ((-8.8, -8.2), (8.2, 8.8))]):
    free = cut.collision(free, low, high)

# The model also stands in San Fierro. Only this one gets our number and name, and diner_sfw itself is not written.
car = p.building
ours = scene.Thing(car.name, car.archive, car.position, car.rows, parts, free, car.number, car.quaternion)
original = car.number
p.model(ours, 'ar_gannetcar')
p.context[p.context.index(car)] = p.building = ours
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (original, p.building.number, *p.building.position))

# The model of the car has no wall towards the cliff. Three flat models of Enterable Hidden Interiors close it, so for the check
# that nothing of the room sticks out, they belong to the building.
BACK = [t for t in p.context if t.name == 'cn2_savgardr2_' and np.linalg.norm(t.position - p.building.position) < 12]
assert len(BACK) == 3
whole = np.vstack([p.in_game.solid()] + [t.solid() for t in BACK])


class Whole:
    solid = staticmethod(lambda: whole)
    parts = p.in_game.parts  # kit/textures.py reads them


p.in_game_alone, p.in_game = p.in_game, Whole

# ------------------------------------------------------------------------------------------------ doors
front = p.swap_door('gen_doorext01', 'shop_tall')
front.limits = (-90, 90)
back = p.door('shop_narrow', (BACKDOOR[0] - 0.03, 8.41, FLOOR + BACK_LOW + 0.01), 0)

p.opening((MOUTH[0] + 0.035, -8.52, FLOOR + FRONT_LOW), (MOUTH[1] - 0.045, YS, -0.085), 1)
p.opening((BACKDOOR[0], YN, FLOOR + BACK_LOW), (BACKDOOR[1], 8.47, FLOOR + BACK_LOW + 2.07), 1)

# ------------------------------------------------------------------------------------------------ the zone and the people
p.remove_door('REST2', -2342.35, 2532.69)
p.date_door('REST2')
corners = p.world(np.array([(x, y, 0) for x in (XB - 0.15, 3.1) for y in (-8.45, 8.45)]))
base = p.building.position[2]
box = '%.2f,%.2f,%.1f, %.2f,%.2f,%.1f' % (*corners.min(0)[:2], base + FLOOR - 1, *corners.max(0)[:2], base + 1.4)


def W(x, y, z=0.0):
    """A point over the floor of the room, in the world."""
    return p.world((x, y, FLOOR + z))[0]


def heading(dx, dy):
    a, b = p.world((0, 0, 0))[0], p.world((dx, dy, 0))[0]
    return round(float(np.degrees(np.arctan2(-(b - a)[0], (b - a)[1])))) % 360


# (model, x, y, height over a standing person, direction, animation, what they do)
CROWD = [(129, -2.20, -1.0, 0.0, (1, 0), 'BAR, Barserve_loop', 'the landlady, behind the counter'),
         (168, -1.9, 7.15, 0.0, (-1, 0), 'INT_SHOP, shop_loop', 'the cook, at the cooker'),
         (210, -0.64, -0.47, 0.25, (-1, 0), 'INT_OFFICE, OFF_Sit_Drink', 'an old skipper with a drink on the third stool'),
         (159, TX, -4.0 + 0.62, 0.35, (0, -1), 'FOOD, FF_Sit_Eat1', 'a fisherman at his supper, first table'),
         (158, 1.85, 5.65, 0.35, (0, 1), 'FOOD, FF_Sit_Eat2', 'a fisherman at the big corner table'),
         (201, -2.57, -5.3, 0.35, (1, 0), 'FOOD, FF_Sit_Look', 'a visitor who waits and looks about'),
         (161, -0.95, -4.45, 0.0, (-1, 0), 'ped, IDLE_chat', 'a deckhand who studies the boat photos')]
p.ini = '''[Indoor.GannetBayside]
Box=%s
Name=REST2
Sky=4
Windows=1
''' % box
centre = W(0, 0, 1)
p.ini += '\n[Crowd.GannetBayside]\nCenter=%.2f,%.2f,%.2f\nRadius=45\n' % tuple(centre) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %d\nPed%dAnim=%s\n' % (i + 1, c[0], *W(c[1], c[2], 1 + c[3]), heading(*c[4]), i + 1, c[5])
    for i, c in enumerate(CROWD))


def outside(x, y):
    q = p.world((x, y, 0))[0]
    found = [z for v in scene.ground([tuple(q[:2])]).values() for _, z in v if z < 9]
    return np.array((q[0], q[1], max(found) + 1.0))


# Customers come along the beach from beyond the ends of the car, climb the step and go up to the counter or a table.
NODES = [outside(-0.13, -11.0), W(-0.13, -7.6, FRONT_LOW + 1), W(-0.13, -5.5, 1), W(0.6, -2.0, 1), W(0.6, 2.0, 1), W(0.6, 5.0, 1),
         W(-0.3, 0.0, 1), W(1.2, -2.65, 1)]
LINKS = '1-2,2-3,3-4,4-5,5-6,4-7,5-7,4-8,3-8'
SPOTS = [(7, (-1, 0)), (8, (1, 0)), (6, (1, 0))]  # the counter, a view from the window, the far window
EXITS = [outside(x, y) for x, y in ((-3.5, -16.0), (5.0, -12.0))]
p.ini += '''
[Shop.GannetBayside]
Center=%.2f,%.2f,%.2f
Radius=45
PickRadius=30
Max=2
Interval=20,50
Outside=1
%s
%s
Links=%s
%s
Pay=7, %d
''' % (*centre, '\n'.join('Exit%d=%.2f,%.2f,%.2f' % (i + 1, *q) for i, q in enumerate(EXITS)),
       '\n'.join('Node%d=%.2f,%.2f,%.2f' % (i + 1, *q) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %d' % (i + 1, n, heading(*d)) for i, (n, d) in enumerate(SPOTS)), heading(-1, 0))

# ------------------------------------------------------------------------------------------------ what must work
p.street = outside(-0.13, -12.0)
p.goals = {'inside the front door': W(-0.13, -7.6, FRONT_LOW + 0.6), 'the top of the steps': W(-0.13, -5.5, 0.6),
           'the counter': W(0.1, 0.0, 0.6), 'behind the counter': W(-2.2, 0.0, 0.6), 'the kitchen': W(-1.55, 5.6, 0.6),
           'the first table': W(1.3, -4.0, 0.6), 'the corner table': W(1.0, 6.0, 0.6), 'the barrels': W(1.15, -6.7, 0.6),
           'the small table': W(-1.33, -4.55, 0.6), 'the back door': W(-0.13, 7.7, BACK_LOW + 0.6)}
EYES = [W(*q) for q in ((-0.13, -5.6, 1.65), (-0.13, -7.3, FRONT_LOW + 1.65), (0.6, -2.5, 1.65), (0.6, 2.5, 1.65), (0.3, 5.2, 1.65),
                        (-0.13, 7.6, BACK_LOW + 1.65), (-2.2, 1.0, 1.65), (-1.55, 5.2, 1.65), (1.2, 7.4, 1.65), (1.2, -7.0, 1.65),
                        (-1.7, -6.3, 1.65))]

if __name__ == '__main__':
    import looks
    problems = sets.clashes(p) + p.check(EYES)
    for problem in problems:
        print(problem)
    if not problems:
        print('every check passed')
    p.save()
