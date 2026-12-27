"""The workshop of a map maker on the ground floor of the old fruit warehouse of Harry Plums in Easter Basin, on the road into
San Fierro from the south. Road maps of San Andreas are drawn at tables by the windows, pulled on a flatbed proof press
and sold folded at a counter. The only joke is the globe, which shows nothing but San Andreas.

The building gen_whouse03_sfse is on the map once. It is red brick with painted arched windows and two painted green
doors. The south and west doors become real ones, and the six painted windows of the room become real windows with the
same arches. The floors above stay as they are.

All numbers are in the frame of the building, which is turned like the world: +x is east, +y is north."""
import copy
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import dff
import pictures
import scene
import sets
import txd
from place import Place

p = Place('MapMakerSF', 'gen_whouse03_sfse', (-1817.45, -212.83), 101180)

GROUND = -4.04                  # the pavement at both doors
F = -3.96                       # our floor
CEIL = F + 3.36
XW, XE, YS, YN = -8.8, 7.6, -12.75, -4.5     # the inner faces of the walls
OUT_S, OUT_W, OUT_E = -13.15, -9.17, 7.93    # the outer faces of the walls with the windows
DOOR_TOP = -1.46
JAMB = 0.017                    # from the edge of what is cut out of the building to the side of a doorway
RISE = 0.564                    # how high the arch of a window is above where it starts
SILL, SPRING = -3.52, -2.657    # of the painted windows
DOOR_S, DOOR_W = (3.87, 6.41), (-11.53, -8.82)   # the painted green doors, along x and along y

INK, CREAM, PAPER = (40, 36, 46), (234, 224, 196), (244, 240, 226)
RED, GREEN, NAVY = (150, 52, 40), (44, 86, 66), (36, 54, 96)


# ------------------------------------------------------------------------------------------------ textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def words(d, x, y, text, size, fill, widest, face='arialbd', halo=None):
    f = font(size, face)
    while d.textlength(text, font=f) > widest:
        f = font(f.size - 1, face)
    d.text((x, y), text, font=f, fill=fill, anchor='mm', stroke_width=max(1, size // 10) if halo else 0, stroke_fill=halo)


def worn(picture, seed, amount=1.0):
    rng = np.random.default_rng(seed)
    a = np.asarray(picture.convert('RGB'), float)
    h, w = a.shape[:2]
    stains = np.asarray(Image.fromarray(rng.integers(0, 255, (9, 9), np.uint8)).resize((w, h), Image.BICUBIC), float)
    a = a + (stains[..., None] - 128) * 0.08 * amount + rng.normal(0, 3 * amount, (h, w, 1))
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


# The colours of the radar pictures of the game, and the colours of a printed road map for them.
RADAR = np.array([(0, 0, 0), (255, 255, 255), (156, 156, 156), (56, 105, 41), (115, 138, 173), (82, 24, 8), (123, 113, 90)], float)
PRINTED = np.array([(160, 54, 36), (186, 148, 112), (226, 208, 170), (184, 200, 142), (146, 184, 206), (80, 70, 62), (214, 190, 146)], np.uint8)
DRAWN = np.array([(38, 34, 44), (168, 160, 148), (234, 228, 212), (226, 230, 214), (196, 212, 222), (120, 110, 100), (236, 228, 208)], np.uint8)


def recoloured(low, high, size, table):
    a = np.asarray(pictures.state_map(low, high, size).convert('RGB'), float)
    nearest = ((a[:, :, None, :] - RADAR[None, None]) ** 2).sum(3).argmin(2)
    return Image.fromarray(table[nearest])


def wall_map():
    """The large map behind the counter: the whole state, from the radar pictures of the game."""
    n = 1024
    low, high = (-3000, -3000), (3000, 3000)
    im = Image.new('RGB', (n, n), PAPER)
    inner = recoloured(low, high, (944, 900), PRINTED)
    im.paste(inner, (40, 96))
    d = ImageDraw.Draw(im)
    d.rectangle((38, 94, 985, 997), outline=INK, width=4)
    words(d, 512, 48, 'SAN ANDREAS', 66, RED, 940, 'georgiab')
    for name, x, y, size in (('LOS SANTOS', 1750, -1500, 40), ('SAN FIERRO', -2150, 450, 40), ('LAS VENTURAS', 1900, 1900, 40),
                             ('Mount Chiliad', -2300, -1650, 28), ('Red County', 800, 100, 28), ('Flint County', -600, -1150, 28),
                             ('Bone County', 200, 1150, 28), ('Tierra Robada', -1600, 1900, 28)):
        u, v = pictures.on_map(x, y, low, high, (944, 900))
        words(d, 40 + u, 96 + v, name, size, INK, 300, 'arialbd' if size > 30 else 'georgiai', halo=PAPER)
    words(d, 512, 1011, "THE MOTORIST'S ROAD MAP  \u00b7  MERIDIAN MAP CO.", 22, INK, 940)
    return worn(im, 2, 0.6)


def city_sheet(title, low, high, table=PRINTED, seed=3):
    im = Image.new('RGB', (512, 512), PAPER)
    im.paste(recoloured(low, high, (464, 420), table), (24, 68))
    d = ImageDraw.Draw(im)
    d.rectangle((22, 66, 489, 489), outline=INK, width=3)
    words(d, 256, 36, title, 44, INK if table is DRAWN else NAVY, 460, 'georgiab')
    for x in range(1, 6):  # the grid of a street index
        d.line((24 + x * 77, 68, 24 + x * 77, 488), fill=(110, 100, 90), width=1)
        d.line((24, 68 + x * 70, 488, 68 + x * 70), fill=(110, 100, 90), width=1)
    return worn(im, seed, 0.8)


CITY = {'SF': ((-2900, -500), (-1300, 950)), 'LS': ((800, -2400), (2900, -500)), 'LV': ((900, 600), (2950, 2450))}


def covers():
    """Eight folded maps, four in each row of 128 x 256 pixels."""
    sheet = Image.new('RGB', (512, 512))
    for k, (title, small, area, ground) in enumerate((
            ('SAN FIERRO', 'STREETS', CITY['SF'], RED), ('LOS SANTOS', 'STREETS', CITY['LS'], NAVY),
            ('LAS VENTURAS', 'STREETS', CITY['LV'], GREEN), ('SAN ANDREAS', 'ROAD MAP', ((-3000, -3000), (3000, 3000)), (176, 120, 30)),
            ('RED COUNTY', 'ROADS', ((-200, -700), (2900, 700)), (110, 60, 90)), ('BONE COUNTY', 'ROADS', ((-1000, 600), (900, 2500)), (130, 80, 40)),
            ('FLINT', 'COUNTY', ((-1900, -2000), (-100, -200)), (40, 100, 110)), ('CHILIAD', 'TRAILS', ((-2900, -2200), (-1700, -900)), (70, 90, 50)))):
        im = Image.new('RGB', (128, 256), ground)
        d = ImageDraw.Draw(im)
        words(d, 64, 26, title, 26, CREAM, 120)
        words(d, 64, 54, small, 20, CREAM, 116)
        im.paste(recoloured(*area, (116, 150), PRINTED), (6, 72))
        words(d, 64, 240, 'MERIDIAN  $1', 16, CREAM, 120)
        d.line((64, 70, 64, 255), fill=tuple(int(v * 0.8) for v in ground))  # the fold
        sheet.paste(im, ((k % 4) * 128, (k // 4) * 256))
    return sheet


def globe_picture():
    """The globe of the joke: the sea, the lines of a globe, and one state on it."""
    im = Image.new('RGB', (512, 256), (146, 184, 206))
    im.paste(recoloured((-3000, -3000), (3000, 3000), (190, 170), PRINTED), (161, 43))
    d = ImageDraw.Draw(im)
    for x in range(0, 512, 64):
        d.line((x, 0, x, 255), fill=(96, 130, 156))
    for y in range(32, 256, 48):
        d.line((0, y, 511, y), fill=(96, 130, 156))
    words(d, 440, 128, 'THE WORLD', 22, NAVY, 130, 'georgiai')
    return im


def card(size, lines, ground=PAPER, border=None, seed=1, amount=0.6):
    im = Image.new('RGB', size, ground)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((6, 6, size[0] - 7, size[1] - 7), outline=border, width=5)
    for y, text, points, face, colour in lines:
        words(d, size[0] / 2, y, text, points, colour, size[0] * 0.9, face)
    return worn(im, seed, amount)


def texture(name, picture, **options):
    size = tuple(1 << math.ceil(math.log2(n)) for n in picture.size)
    p.texture(name, picture if size == picture.size else picture.resize(size, Image.LANCZOS), **options)


texture('mm_state', wall_map())
texture('mm_sf', city_sheet('SAN FIERRO', *CITY['SF']))
texture('mm_lv', city_sheet('LAS VENTURAS', *CITY['LV'], seed=4))
texture('mm_draft', city_sheet('LOS SANTOS', *CITY['LS'], table=DRAWN, seed=5))
texture('mm_covers', covers())
texture('mm_globe', globe_picture())
texture('mm_sign', card((1024, 128), [(46, 'MERIDIAN MAP CO.', 74, 'georgiab', CREAM),
                                      (104, "ROAD MAPS DRAWN AND PRINTED HERE", 30, 'arialbd', CREAM)], GREEN, CREAM, 6, 1.2))
texture('mm_prices', card((256, 256), [(34, 'PRICES', 40, 'georgiab', RED), (86, 'City street map   $1', 22, 'arialbd', INK),
                                       (120, 'State road map   $2', 22, 'arialbd', INK), (154, 'Wall map   $12', 22, 'arialbd', INK),
                                       (188, 'Mounted on cloth   $20', 22, 'arialbd', INK), (228, 'Old maps bought', 22, 'georgiai', INK)],
                          border=INK, seed=7))
txd.own.setdefault(p.archive, {})
p.texture('mm_brick', like=('genwhse_sfse', 'ws_oldwarehouse1'))
p.texture('mm_green', like=('genwhse_sfse', 'ws_whousedoor1'))


# ------------------------------------------------------------------------------------------------ openings
def arch(s0, s1, sill=SILL, spring=SPRING, rise=RISE):
    """The outline of an arched window, (along, z), in a ring."""
    c, r = (s0 + s1) / 2, (s1 - s0) / 2
    return [(s0, sill), (s1, sill)] + [(c + r * math.cos(a), spring + rise * math.sin(a)) for a in np.linspace(0, math.pi, 9)]


def rectangle(s0, s1, z0, z1):
    return [(s0, z0), (s1, z0), (s1, z1), (s0, z1)]


def cut_away(poly, hole, side):
    """The pieces of a polygon (rows of attributes, x y z first) outside a convex hole in the plane (side axis, z)."""
    out, rest = [], poly
    middle = np.mean(hole, 0)
    for a, b in zip(hole, hole[1:] + hole[:1]):
        a, b = np.array(a), np.array(b)
        n = np.array((b[1] - a[1], a[0] - b[0]))
        if n @ (a - middle) < 0:
            n = -n
        d = rest[:, (side, 2)] @ n - a @ n
        if (d <= 1e-7).all():
            continue
        inside, outside = [], []
        for i in range(len(rest)):
            j = (i + 1) % len(rest)
            if d[i] <= 1e-7:
                inside.append(rest[i])
            if d[i] >= -1e-7:
                outside.append(rest[i])
            if (d[i] > 1e-7 and d[j] < -1e-7) or (d[i] < -1e-7 and d[j] > 1e-7):
                q = rest[i] + (rest[j] - rest[i]) * d[i] / (d[i] - d[j])
                inside.append(q)
                outside.append(q)
        if len(outside) >= 3:
            out.append(np.array(outside))
        rest = np.array(inside)
        if len(rest) < 3:
            break
    return out


def pierce(part, axis, low, high, hole):
    """A copy of a part of the building without what is in the hole, among the faces between low and high along `axis`."""
    side = 1 - axis
    columns = [part.v, part.uv] + [np.asarray(a, float) for a in (part.normal, part.day, part.night) if a is not None]
    table = np.hstack(columns)
    v, t, mat = [], [], []
    for f, m in zip(part.t, part.mat):
        poly = table[f]
        near = poly[:, axis].min() >= low and poly[:, axis].max() <= high
        for piece in cut_away(poly, hole, side) if near else [poly]:
            base = len(v)
            v.extend(piece)
            for k in range(1, len(piece) - 1):
                t.append((base, base + k, base + k + 1))
                mat.append(m)
    v, index = np.unique(np.round(np.array(v), 5), axis=0, return_inverse=True)
    t = index.reshape(-1)[np.array(t)]
    area = np.linalg.norm(np.cross(v[t[:, 1], :3] - v[t[:, 0], :3], v[t[:, 2], :3] - v[t[:, 0], :3]), axis=1)
    t, mat = t[area > 1e-6], np.array(mat)[area > 1e-6]
    o, out = 5, []
    for extra, width in ((part.normal, 3), (part.day, 4), (part.night, 4)):
        out.append(None if extra is None else v[:, o:o + width])
        o += width * (extra is not None)
    byte = lambda a: None if a is None else np.clip(np.round(a), 0, 255).astype(np.uint8)
    new = dff.Part(v[:, :3], t, mat, part.materials, v[:, 3:5], out[0], byte(out[1]), byte(out[2]), part.name, cut._effects(part.extension), part.flags)
    new.render = part.render
    return new


def painted_window(axis, at, span, along):
    """Where the painted windows of one panel of the building are, from the texture coordinates of its faces.
    span: the range of the panel along the wall. Returns the two windows (from, to)."""
    part = p.building.parts[0]
    side = 1 - axis
    names = [m['texture'] for m in part.materials]
    for f, m in zip(part.t, part.mat):
        v = part.v[f]
        if names[m] == 'ws_oldwarehouse10' and np.ptp(v[:, axis]) < 0.02 and abs(v[0, axis] - at) < 0.05 \
                and v[:, side].min() >= span[0] - 0.1 and v[:, side].max() <= span[1] + 0.1 and np.ptp(v[:, side]) > 1:
            u = part.uv[f][:, 0]
            k, b = np.polyfit(v[:, side], u, 1)
            return [tuple(sorted(((u0 - b) / k, (u1 - b) / k))) for u0, u1 in ((0.1685, 0.3945), (0.6225, 0.8485))]
    raise AssertionError('no painted window at %s %s' % (axis, at))


# Every window: (wall, from, to along the wall).
south_a, south_b = painted_window(1, -13.15, (-8.17, -1.43), 0), painted_window(1, -13.15, (-0.1, 6.94), 0)
south = sorted(south_a) + [min(south_b)]
east = sorted(painted_window(0, 7.93, (-12.09, -4.65), 1))
west = [w for w in painted_window(0, -9.17, (-12.09, -4.66), 1) if w[0] > DOOR_W[1] + 0.2]
WINDOWS = [('S', *w) for w in south] + [('E', *w) for w in east] + [('W', *w) for w in west]
assert len(WINDOWS) == 6, WINDOWS
WALL = {'S': (1, OUT_S, YS), 'E': (0, OUT_E, XE), 'W': (0, OUT_W, XW)}  # axis, outer face, inner face
DOORS_CUT = {'S': rectangle(*DOOR_S, -4.3, DOOR_TOP), 'W': rectangle(*DOOR_W, -4.3, DOOR_TOP)}


def holes(wall, inset=0.0):
    """The openings of a wall. inset: how much narrower the doorway is than what is cut out of the building."""
    door = [rectangle(DOORS_CUT[wall][0][0] + inset, DOORS_CUT[wall][1][0] - inset, -4.3, DOOR_TOP)] if wall in DOORS_CUT else []
    return [arch(a, b) for w, a, b in WINDOWS if w == wall] + door


def open_the_building():
    parts = list(p.building.parts)
    solid = cut.collision(p.building.collision, (XW + 0.02, YS + 0.02, F - 0.3), (XE - 0.02, YN - 0.02, CEIL))
    for wall, (axis, outer, inner) in WALL.items():
        for hole in holes(wall):
            lo, hi = sorted((outer - 0.6 * np.sign(inner - outer), inner + 0.15 * np.sign(inner - outer)))
            parts = [pierce(q, axis, lo, hi, hole) for q in parts]
            s, z = np.array(hole).T
            low, high = [0, 0, z.min()], [0, 0, z.max()]
            low[axis], high[axis] = lo, hi
            low[1 - axis], high[1 - axis] = s.min(), s.max()
            solid = cut.collision(solid, low, high)
    solid.name, solid.model = p.building.collision.name, p.building.collision.model
    p.change_building(parts=parts, collision=solid)


open_the_building()

# ------------------------------------------------------------------------------------------------ the shell of the room
base = sets.Set(p, 'room', (0, 0, 0), -90, 0)  # its frame is the frame of the building
m = base.mesh
glass = sets.Set(p, 'glass', (0, 0, 0), -90, 0).mesh
WHITE, STEEL, WOOD, LEATHER = sets.WHITE, sets.STEEL, sets.WOOD, sets.LEATHER
base.texture('mp_apt1_woodpanel')
base.texture('mp_diner_woodwall')


def box(low, high, texture=WHITE, colour=(255, 255, 255), solid=False, **options):
    m.box(low, high, texture, colour, solid=solid, **options)


def rod(a, b, radius, texture=STEEL, colour=(255, 255, 255), **options):
    m.rod(a, b, radius, texture, colour, **options)


def picture(name, at, facing, width, height, frame=None, uv=(0, 0, 1, 1), tilt=0):
    """A sheet or sign flat on a wall. at: its middle, on the face of the wall."""
    n = np.array((facing[0], facing[1], 0.0))
    across = np.cross((0, 0, 1), n)
    a = math.radians(tilt)
    right = across * math.cos(a) + np.array((0, 0, 1)) * math.sin(a)
    up = np.array((0, 0, 1)) * math.cos(a) - across * math.sin(a)
    at = np.array(at, float)
    corners = lambda w, h, out: [at + n * out + right * x * w / 2 + up * z * h / 2 for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    if frame:
        m.face(corners(width + 0.09, height + 0.09, 0.008), n, WOOD, frame)
    u0, v0, u1, v1 = uv
    m.face(corners(width, height, 0.016), n, name, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])


def flat(name, x, y, z, width, depth, turned=0, uv=(0, 0, 1, 1)):
    """A paper that lies flat. It reads upright for someone who stands south of it; turned: degrees counter-clockwise from that."""
    a = math.radians(turned)
    right, far = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
    at = np.array((x, y, z), float)
    corners = [at + right * i * width / 2 + far * j * depth / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    u0, v0, u1, v1 = uv
    m.face(corners, (0, 0, 1), name, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=1.05)


def point(wall, s, z, depth):
    """A point of a wall with windows. depth: metres from the outer face towards the room."""
    axis, outer, inner = WALL[wall]
    q = [0.0, 0.0, z]
    q[axis] = outer + depth * np.sign(inner - outer)
    q[1 - axis] = s
    return np.array(q)


def inward(wall):
    axis, outer, inner = WALL[wall]
    n = np.zeros(3)
    n[axis] = np.sign(inner - outer)
    return n


def pieces_of(span, z0, z1, cut_holes):
    """A rectangle of a wall (along, z) without its holes, as polygons (rows of x = along, 0, z)."""
    polys = [np.array([(span[0], 0, z0), (span[1], 0, z0), (span[1], 0, z1), (span[0], 0, z1)], float)]
    for hole in cut_holes:
        polys = [q for poly in polys for q in cut_away(poly, hole, 0)]
    return polys


def walls():
    dado = F + 1.05
    # The three walls with windows: bare brick above a painted wooden dado.
    for wall, (axis, outer, inner) in WALL.items():
        span = (XW, XE) if wall == 'S' else (YS, YN)
        depth = abs(inner - outer)
        for z0, z1 in ((F, dado), (dado, CEIL)):
            for poly in pieces_of(span, z0, z1, holes(wall, JAMB)):
                q = [point(wall, s, z, depth) for s, _, z in poly]
                if z0 == F:
                    m.face(q, inward(wall), WOOD, (132, 158, 140), 1.3)
                else:
                    m.face(q, inward(wall), 'mm_brick', (255, 244, 230),
                           uv=[(s / 6.0, 0.22 + 0.68 * (CEIL - z) / (CEIL - dado)) for s, _, z in poly])
        for a, b in free(span, holes(wall, JAMB), dado - 0.02):
            lo, hi = point(wall, a, dado - 0.02, depth), point(wall, b, dado + 0.03, depth + 0.03)
            box(np.minimum(lo, hi), np.maximum(lo, hi), WOOD, (150, 112, 80))
    # The back wall and the sides beside it: plaster over wooden panels.
    for a, b in zip(np.linspace(XW, XE, 9)[:-1], np.linspace(XW, XE, 9)[1:]):
        m.face([(a, YN, F), (b, YN, F), (b, YN, F + 1.2), (a, YN, F + 1.2)], (0, -1, 0), 'mp_apt1_woodpanel',
               uv=[(a / 1.65, 1.0), (b / 1.65, 1.0), (b / 1.65, 0.48), (a / 1.65, 0.48)])
        m.face([(a, YN, F + 1.2), (b, YN, F + 1.2), (b, YN, CEIL), (a, YN, CEIL)], (0, -1, 0), WHITE, (232, 222, 196), 2.0)
    m.solid((XW, YN, F), (XE, YN + 0.1, CEIL))


def free(span, cut_holes, z):
    """The stretches of a wall at height z without an opening."""
    taken = sorted((min(s for s, _ in h), max(s for s, _ in h)) for h in cut_holes if min(q for _, q in h) < z < max(q for _, q in h))
    out, at = [], span[0]
    for a, b in taken:
        if a > at + 0.02:
            out.append((at, a))
        at = max(at, b)
    return out + ([(at, span[1])] if span[1] > at + 0.02 else [])


def wall_collision():
    for wall, (axis, outer, inner) in WALL.items():
        span = (XW, XE) if wall == 'S' else (YS, YN)
        depth = abs(inner - outer)

        def solid(a, b, z0, z1):
            if b - a > 0.01 and z1 - z0 > 0.01:
                lo, hi = point(wall, a, z0, 0.02), point(wall, b, z1, depth)
                m.solid(np.minimum(lo, hi), np.maximum(lo, hi))
        bounds = sorted((min(s for s, _ in h), max(s for s, _ in h), min(z for _, z in h), max(z for _, z in h)) for h in holes(wall))
        at = span[0]
        for a, b, z0, z1 in bounds:
            solid(at, a, F, CEIL)
            solid(a, b, F, z0)
            solid(a, b, z1, CEIL)
            at = b
        solid(at, span[1], F, CEIL)


def windows():
    red = (150, 74, 56)
    for wall, s0, s1 in WINDOWS:
        outline = arch(s0, s1)
        axis, outer, inner = WALL[wall]
        depth, n = abs(inner - outer), inward(wall)
        along = np.zeros(3)
        along[1 - axis] = 1
        up = np.array((0, 0, 1.0))
        c, middle = (s0 + s1) / 2, (SILL + SPRING + 0.2) / 2
        # The sides of the hole.
        for a, b in zip(outline, outline[1:] + outline[:1]):
            towards = (c - (a[0] + b[0]) / 2) * along + (middle - (a[1] + b[1]) / 2) * up
            m.face([point(wall, *a, 0), point(wall, *b, 0), point(wall, *b, depth), point(wall, *a, depth)], towards, WHITE, (208, 196, 172))
        # The wooden frame, seen from both sides.
        small = [(c + (s - c) * (1 - 0.16 / (s1 - s0)), middle + (z - middle) * (1 - 0.16 / (SPRING + RISE - SILL))) for s, z in outline]
        for k in range(len(outline)):
            j = (k + 1) % len(outline)
            for d, way in ((0.13, -1), (0.21, 1)):
                m.face([point(wall, *outline[k], d), point(wall, *outline[j], d), point(wall, *small[j], d), point(wall, *small[k], d)],
                       n * way, WOOD, red)
            towards = (c - small[k][0]) * along + (middle - small[k][1]) * up
            m.face([point(wall, *small[k], 0.13), point(wall, *small[j], 0.13), point(wall, *small[j], 0.21), point(wall, *small[k], 0.21)],
                   towards, WOOD, red)

        def bar(a, b, z0, z1):
            lo, hi = point(wall, a, z0, 0.14), point(wall, b, z1, 0.20)
            box(np.minimum(lo, hi), np.maximum(lo, hi), WOOD, red)
        r = (s1 - s0) / 2
        top = lambda s: SPRING + RISE * math.sqrt(max(0, 1 - ((s - c) / r) ** 2))
        bar(c - 0.035, c + 0.035, SILL + 0.06, SPRING + RISE - 0.06)
        for s in (c - r / 2, c + r / 2):
            bar(s - 0.012, s + 0.012, SILL + 0.06, top(s) - 0.05)
        bar(s0 + 0.06, s1 - 0.06, SPRING - 0.035, SPRING + 0.035)
        bar(s0 + 0.06, s1 - 0.06, SILL + 0.45, SILL + 0.474)
        glass.face([point(wall, s, z, 0.17) for s, z in outline], -n, 'a51_glass', (205, 225, 225), 2.0)
        lo, hi = point(wall, s0, SILL, 0.14), point(wall, s1, SPRING + RISE, 0.2)
        m.solid(np.minimum(lo, hi), np.maximum(lo, hi))
        p.opening(np.minimum(point(wall, s0, SILL, 0), point(wall, s1, SILL, depth)) * (1, 1, 1),
                  np.maximum(point(wall, s0, SPRING + RISE, 0), point(wall, s1, SPRING + RISE, depth)), axis=axis)


def planks(wall, a, b, z0, z1, depth=0.26):
    """A fixed piece of the old green doors beside and above a new door. It reaches the inner face of the wall."""
    axis, outer, inner = WALL[wall]
    thick = abs(inner - outer) - depth
    opening = DOOR_S if wall == 'S' else DOOR_W
    # Its ends go 3 cm into the brick, where nobody sees them, so that no slit stays.
    a = a - 0.03 if a <= opening[0] else a
    b = b + 0.03 if b >= opening[1] else b
    z1 = z1 + 0.03 if z1 >= DOOR_TOP else z1
    lo, hi = point(wall, a, z0, depth), point(wall, b, z1, depth + thick)
    low, high = np.minimum(lo, hi), np.maximum(lo, hi)
    for d, way in ((depth, -1), (depth + thick, 1)):
        m.face([point(wall, a, z0, d), point(wall, b, z0, d), point(wall, b, z1, d), point(wall, a, z1, d)], inward(wall) * way, 'mm_green',
               uv=[(0.1, 0.92), (0.1 + (b - a) / 2.4, 0.92), (0.1 + (b - a) / 2.4, 0.92 - (z1 - z0) / 4.0), (0.1, 0.92 - (z1 - z0) / 4.0)])
    box(low, high, WOOD, (70, 104, 88), skip='yY' if WALL[wall][0] == 1 else 'xX')
    m.solid(low, high)


def doorways():
    for wall, (a, b) in (('S', DOOR_S), ('W', DOOR_W)):
        axis, outer, inner = WALL[wall]
        depth = abs(inner - outer)
        # The floor of the doorway, a step above the pavement, and its sides and top.
        m.face([point(wall, a, F, 0), point(wall, b, F, 0), point(wall, b, F, depth), point(wall, a, F, depth)], (0, 0, 1), STEEL, (150, 146, 138))
        m.face([point(wall, a, GROUND - 0.02, 0), point(wall, b, GROUND - 0.02, 0), point(wall, b, F, 0), point(wall, a, F, 0)], -inward(wall), STEEL, (110, 108, 104))
        along = np.zeros(3)
        along[1 - axis] = 1
        for edge, way in ((a, 1), (b, -1)):
            # The side stands clear of the faces that the building keeps at the edge of the cut. A narrow front closes the step.
            q = edge + way * JAMB
            m.face([point(wall, q, F, 0), point(wall, q, F, depth), point(wall, q, DOOR_TOP, depth), point(wall, q, DOOR_TOP, 0)],
                   along * way, WOOD, (70, 104, 88))
            over = edge - way * 0.004
            m.face([point(wall, over, F, 0.002), point(wall, q, F, 0.002), point(wall, q, DOOR_TOP, 0.002), point(wall, over, DOOR_TOP, 0.002)],
                   -inward(wall), WOOD, (70, 104, 88))
        m.face([point(wall, a, DOOR_TOP, 0), point(wall, b, DOOR_TOP, 0), point(wall, b, DOOR_TOP, depth),
                point(wall, a, DOOR_TOP, depth)],
               (0, 0, -1), WOOD, (70, 104, 88))
    # A wooden frame on the wall around each doorway.
    for wall, (a, b) in (('S', DOOR_S), ('W', DOOR_W)):
        depth = abs(WALL[wall][2] - WALL[wall][1])
        for s0, s1, z0, z1 in ((a - 0.07, a + JAMB, F, DOOR_TOP + 0.09), (b - JAMB, b + 0.07, F, DOOR_TOP + 0.09), (a + JAMB, b - JAMB, DOOR_TOP, DOOR_TOP + 0.09)):
            lo, hi = point(wall, s0, z0, depth - 0.01), point(wall, s1, z1, depth + 0.03)
            box(np.minimum(lo, hi), np.maximum(lo, hi), WOOD, (150, 112, 80))
    # South: a glass door at the east end, a fixed pane beside it.
    top = F + 2.39
    planks('S', DOOR_S[0], 3.95, F, DOOR_TOP)
    planks('S', 4.84, 4.90, F, DOOR_TOP)
    planks('S', 6.34, DOOR_S[1], F, DOOR_TOP)
    planks('S', 4.90, 6.34, top, DOOR_TOP)
    planks('S', 3.95, 4.84, top, DOOR_TOP)
    planks('S', 3.95, 4.84, F, F + 0.3)
    glass.face([point('S', s, z, 0.3) for s, z in rectangle(3.95, 4.84, F + 0.3, top)], -inward('S'), 'a51_glass', (205, 225, 225), 2.0)
    m.solid((3.95, -12.87, F + 0.3), (4.84, -12.83, top))
    p.door('shop', (6.37, OUT_S + 0.30, F), degrees=180, limits=(-90, 90))
    p.opening((4.90, OUT_S, F), (6.34, YS, top))
    p.opening((DOOR_S[0] + JAMB, OUT_S, F + 0.3), (4.84, YS, top))  # from the jamb: one sees in at a slant past the set-back frame
    # West: the goods door, two leaves.
    middle = -10.13
    planks('W', DOOR_W[0], middle - 0.92, F, DOOR_TOP, 0.22)
    planks('W', middle + 0.92, DOOR_W[1], F, DOOR_TOP, 0.22)
    planks('W', middle - 0.92, middle + 0.92, F + 2.07, DOOR_TOP, 0.22)
    p.door('dark', (OUT_W + 0.26, middle - 0.949, F), degrees=90, limits=(-90, 90))
    p.door('dark', (OUT_W + 0.26, middle + 0.949, F), degrees=270, limits=(-90, 90))
    p.opening((OUT_W, middle - 0.92, F), (XW, middle + 0.92, F + 2.07), axis=0)


def floor_and_ceiling():
    xs, ys = np.linspace(XW, XE, 7), np.linspace(YS, YN, 4)
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(ys, ys[1:]):
            m.face([(a, c, F), (b, c, F), (b, d, F), (a, d, F)], (0, 0, 1), 'mp_diner_woodwall', (206, 190, 170), 1.7)
            m.face([(a, c, CEIL), (b, c, CEIL), (b, d, CEIL), (a, d, CEIL)], (0, 0, -1), WHITE, (206, 198, 178), 2.0)
    m.solid((XW, YS, F - 0.1), (XE, YN, F))
    m.solid((XW, YS, CEIL), (XE, YN, CEIL + 0.05))
    for x in (-5.0, -0.9, 3.4):  # the timber beams of the warehouse
        box((x - 0.11, YS, CEIL - 0.22), (x + 0.11, YN, CEIL), WOOD, (112, 82, 58), skip='Z')


# ------------------------------------------------------------------------------------------------ the drawing office
def chair(x, y, towards, colour=GREEN):
    """A chair. towards: the direction in which the person on it looks, a unit step along x or y."""
    fx, fy = towards
    for dx in (-0.18, 0.18):
        for dy in (-0.18, 0.18):
            box((x + dx - 0.022, y + dy - 0.022, F), (x + dx + 0.022, y + dy + 0.022, F + 0.43), WOOD, (150, 112, 80), skip='zZ')
    box((x - 0.22, y - 0.22, F + 0.43), (x + 0.22, y + 0.22, F + 0.48), LEATHER, colour, fit=True)
    bx, by = x - fx * 0.2, y - fy * 0.2
    wide, thin = (0.21, 0.022) if fy else (0.022, 0.21)
    for side in (-1, 1):
        px, py = bx + side * 0.19 * abs(fy), by + side * 0.19 * abs(fx)
        box((px - 0.022, py - 0.022, F + 0.48), (px + 0.022, py + 0.022, F + 0.92), WOOD, (150, 112, 80), skip='z')
    box((bx - wide * 0.85, by - thin * 0.8 if fy else by - thin * 0.85, F + 0.72),
        (bx + wide * 0.85, by + thin * 0.8 if fy else by + thin * 0.85, F + 0.9), LEATHER, colour, fit=True)
    m.solid((x - 0.22, y - 0.22, F), (x + 0.22, y + 0.22, F + 0.48))
    m.solid((bx - wide, by - thin, F + 0.48), (bx + wide, by + thin, F + 0.92))


def lamp_arm(x, y, z, over):
    """A jointed drawing lamp clamped at (x, y, z), its shade over the point `over`."""
    iron = (40, 70, 58)
    elbow = np.array((x + 0.05, y + 0.02, z + 0.45))
    head = np.array((over[0], over[1], z + 0.42))
    rod((x, y, z - 0.03), (x, y, z + 0.04), 0.035, STEEL, iron, sides=6)
    rod((x, y, z), elbow, 0.012, STEEL, iron, sides=5, caps=False)
    rod(elbow, head, 0.012, STEEL, iron, sides=5, caps=False)
    rod(head + (0, 0, 0.04), head - (0, 0, 0.09), 0.04, STEEL, iron, sides=8, end_radius=0.11, caps=False, inside=True)
    rod(head - (0, 0, 0.045), head - (0, 0, 0.075), 0.035, WHITE, (255, 250, 214), sides=6)


def drawing_table(x, y, sheet):
    """A drawing board on two trestles. The drafter sits north of it and looks south; the board rises away from the drafter."""
    w, d = 0.72, 0.44
    near, far = F + 0.80, F + 1.06
    iron = (70, 74, 80)
    for sx in (-w + 0.09, w - 0.09):
        for sy, top in ((d - 0.1, near), (-d + 0.1, far)):
            box((x + sx - 0.03, y + sy - 0.03, F), (x + sx + 0.03, y + sy + 0.03, top - 0.06), WOOD, (120, 90, 64), skip='zZ')
        box((x + sx - 0.02, y - d + 0.1, F + 0.28), (x + sx + 0.02, y + d - 0.1, F + 0.33), WOOD, (120, 90, 64))
    corners = lambda lift: [(x - w, y + d, near + lift), (x + w, y + d, near + lift), (x + w, y - d, far + lift), (x - w, y - d, far + lift)]
    slope = np.array((0, far - near, 2 * d))
    m.face(corners(0), slope, WOOD, (222, 190, 140))
    m.face(corners(-0.035), -slope, WOOD, (150, 116, 80))
    top, under = corners(0), corners(-0.035)
    for k, way in ((0, (0, 1, 0)), (1, (1, 0, 0)), (2, (0, -1, 0)), (3, (-1, 0, 0))):
        j = (k + 1) % 4
        m.face([under[k], under[j], top[j], top[k]], way, WOOD, (170, 132, 92))
    height = lambda dy, lift: near + (far - near) * (d - dy) / (2 * d) + lift

    def on_board(dx0, dx1, dy0, dy1, lift, texture, colour=(255, 255, 255), uv=None):
        q = [(x + dx0, y + dy1, height(dy1, lift)), (x + dx1, y + dy1, height(dy1, lift)),
             (x + dx1, y + dy0, height(dy0, lift)), (x + dx0, y + dy0, height(dy0, lift))]
        if uv:  # upright for the drafter, who looks south: the far edge is the top
            u0, v0, u1, v1 = uv
            m.face(q, slope, texture, colour, uv=[(u1, v1), (u0, v1), (u0, v0), (u1, v0)], light=1.05)
        else:
            m.face(q, slope, texture, colour, light=1.05)
    on_board(-0.45, 0.35, -0.37, 0.31, 0.004, sheet, uv=(0, 0, 1, 1))
    on_board(-0.68, 0.6, 0.12, 0.165, 0.009, WOOD, (120, 70, 40))  # the T-square
    on_board(-0.7, -0.62, 0.0, 0.3, 0.012, WOOD, (120, 70, 40))
    box((x - w, y + d, near - 0.05), (x + w, y + d + 0.05, near - 0.015), WOOD, (150, 112, 80))  # the ledge for pencils
    for k, colour in enumerate(((190, 50, 40), (40, 70, 150), (30, 30, 34), (60, 120, 70))):
        rod((x + 0.3 + 0.02 * k, y + d + 0.018 + 0.006 * k, near - 0.006), (x + 0.46 + 0.02 * k, y + d + 0.026 + 0.006 * k, near - 0.006), 0.006,
            WHITE, colour, sides=4)
    rod((x + 0.56, y - 0.2, height(-0.2, 0)), (x + 0.56, y - 0.2, height(-0.2, 0.09)), 0.032, WHITE, (40, 60, 110), sides=8)  # ink
    lamp_arm(x - w + 0.08, y - d + 0.05, far, (x - 0.3, y - 0.12))
    m.solid((x - w, y - d, F), (x + w, y + d + 0.05, far))
    base.occupies((x - w, y - d, 0), (x + w, y + d, far))


TABLES = ((-6.27, -11.45), (-3.21, -11.45), (-4.3, -8.55))


def drawing_office():
    for (x, y), sheet in zip(TABLES, ('mm_draft', 'mm_sf', 'mm_lv')):
        drawing_table(x, y, sheet)
        chair(x, y + 0.82, (0, -1))


def press():
    """The flatbed proof press: the type bed, the cylinder that is rolled over it by the wheel, and the piles of sheets. The
    printer stands south of it."""
    x0, x1, y0, y1 = -8.0, -5.7, -6.35, -5.5
    iron, steel = (48, 50, 56), (168, 170, 176)
    for x in (x0 + 0.1, x1 - 0.22):
        box((x, y0 + 0.05, F), (x + 0.12, y1 - 0.05, F + 0.1), STEEL, iron)
        box((x + 0.02, y0 + 0.12, F + 0.1), (x + 0.1, y1 - 0.12, F + 0.72), STEEL, iron)
    box((x0 + 0.2, y0 + 0.2, F + 0.3), (x1 - 0.2, y1 - 0.2, F + 0.36), STEEL, iron)
    box((x0, y0, F + 0.72), (x1, y1, F + 0.86), STEEL, iron)
    for y in (y0, y1 - 0.06):  # the rails on which the cylinder runs
        box((x0, y, F + 0.86), (x1, y + 0.06, F + 0.92), STEEL, steel)
    box((x0 + 0.95, y0 + 0.12, F + 0.86), (x1 - 0.12, y1 - 0.12, F + 0.885), STEEL, (96, 92, 100))  # the plate
    flat('mm_draft', x0 + 1.37, (y0 + y1) / 2, F + 0.888, 0.55, 0.55)
    cx, cz = x0 + 0.62, F + 1.11
    rod((cx, y0 + 0.08, cz), (cx, y1 - 0.08, cz), 0.19, WHITE, (108, 100, 112), sides=14)
    for y in (y0 + 0.02, y1 - 0.08):
        box((cx - 0.07, y, F + 0.92), (cx + 0.07, y + 0.06, cz + 0.07), STEEL, (130, 44, 36))
    # The wheel with its crank, on the side of the printer.
    ring = [np.array((cx + 0.27 * math.cos(a), y0 - 0.07, cz + 0.27 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 13)]
    for a, b in zip(ring, ring[1:]):
        rod(a, b, 0.018, STEEL, (130, 44, 36), sides=5, caps=False)
    for k in (0, 2, 4):
        rod(ring[k], ring[k + 6], 0.012, STEEL, iron, sides=4, caps=False)
    rod((cx, y0 - 0.09, cz), (cx, y0 + 0.08, cz), 0.03, STEEL, (196, 156, 80), sides=8)
    rod(ring[2], ring[2] - (0, 0.1, 0), 0.02, WOOD, (150, 100, 64), sides=6)
    box((x1 - 0.55, y0 + 0.1, F + 0.885), (x1 - 0.12, y1 - 0.1, F + 0.93), WHITE, PAPER)
    flat('mm_sf', x1 - 0.335, (y0 + y1) / 2, F + 0.933, 0.4, 0.55, 4)
    m.solid((x0, y0 - 0.1, F), (x1, y1, F + 1.32))
    base.occupies((x0, y0 - 0.1, 0), (x1, y1, F + 1.3))


def ink_bench():
    """West of the press, against the back wall: the slab, the roller and the tins of ink."""
    x0, x1, y0, y1 = XW + 0.05, -8.2, -5.9, YN
    top = F + 0.9
    box((x0, y0, top - 0.06), (x1, y1, top), WOOD, (150, 116, 80))
    for x in (x0 + 0.02, x1 - 0.08):
        for y in (y0 + 0.02, y1 - 0.08):
            box((x, y, F), (x + 0.06, y + 0.06, top - 0.06), WOOD, (110, 82, 58), skip='zZ')
    box((x0 + 0.08, y0 + 0.12, top), (x1 - 0.06, y0 + 0.55, top + 0.025), STEEL, (60, 60, 68))
    rod((x0 + 0.18, y0 + 0.3, top + 0.075), (x1 - 0.16, y0 + 0.3, top + 0.075), 0.05, WHITE, (36, 32, 40), sides=10)
    rod((x0 + 0.33, y0 + 0.3, top + 0.075), (x0 + 0.33, y0 + 0.14, top + 0.14), 0.012, WOOD, (150, 100, 64), sides=5)
    for k, colour in enumerate(((30, 30, 34), (160, 54, 36), (40, 80, 150), (60, 120, 70), (200, 160, 60))):
        x, y = x0 + 0.12 + (k % 3) * 0.19, y1 - 0.14 - (k // 3) * 0.19
        rod((x, y, top), (x, y, top + 0.13), 0.072, WHITE, colour, sides=8)
        rod((x, y, top + 0.13), (x, y, top + 0.147), 0.075, STEEL, (190, 190, 194), sides=8)
    m.solid((x0, y0, F), (x1, y1, top + 0.15))
    base.occupies((x0, y0, 0), (x1, y1, top))


def paper_rack():
    """Reams of paper on a steel rack against the back wall."""
    x0, x1, y0, y1 = -5.45, -3.55, -5.1, YN
    rng = np.random.default_rng(12)
    for x in (x0, x1 - 0.04):
        for y in (y0, y1 - 0.04):
            box((x, y, F), (x + 0.04, y + 0.04, F + 2.1), STEEL, (96, 104, 112))
    for level, z in enumerate((0.12, 0.62, 1.12, 1.62, 2.07)):
        box((x0, y0, F + z), (x1, y1, F + z + 0.03), STEEL, (120, 128, 136))
        if level == 4:
            break
        x = x0 + 0.08
        while x < x1 - 0.4:
            for k in range(int(rng.integers(1, 4))):
                colour = (PAPER, (232, 224, 204), (214, 190, 150))[int(rng.integers(3))]
                box((x, y0 + 0.05, F + z + 0.03 + 0.12 * k), (x + 0.34, y1 - 0.07, F + z + 0.14 + 0.12 * k), WHITE, colour)
            x += 0.4 + 0.08 * rng.random()
    m.solid((x0, y0, F), (x1, y1, F + 2.1))
    base.occupies((x0, y0, 0), (x1, y1, F + 2.1))


def plan_chest():
    """Wide flat drawers for the finished drawings, rolled maps on top, proofs pinned above."""
    x0, x1, y0, y1 = -3.15, -1.45, -5.45, YN
    top = F + 0.98
    box((x0, y0, F + 0.08), (x1, y1, top - 0.04), WOOD, (156, 112, 76))
    box((x0 + 0.05, y0 + 0.05, F), (x1 - 0.05, y1, F + 0.08), WOOD, (90, 66, 48))
    box((x0 - 0.03, y0 - 0.03, top - 0.04), (x1 + 0.03, y1, top), WOOD, (188, 146, 100))
    for k in range(7):
        z = F + 0.11 + k * 0.118
        box((x0 + 0.05, y0 - 0.014, z), (x1 - 0.05, y0, z + 0.1), WOOD, (192, 148, 102), skip='Y')
        for x in (x0 + 0.42, x1 - 0.54):
            box((x, y0 - 0.032, z + 0.035), (x + 0.12, y0 - 0.014, z + 0.062), STEEL, (208, 170, 96), skip='Y')
    for k, (y, z, r, a, b) in enumerate(((-4.72, 0.045, 0.045, -3.05, -2.0), (-4.84, 0.035, 0.035, -2.95, -1.8), (-4.73, 0.12, 0.035, -2.8, -1.9))):
        rod((a, y, top + z), (b, y, top + z), r, WHITE, ((238, 232, 214), (214, 196, 160), (228, 220, 200))[k], sides=8)
    flat('mm_draft', -1.85, -5.15, top + 0.004, 0.55, 0.5, -8)
    m.solid((x0 - 0.03, y0 - 0.03, F), (x1 + 0.03, y1, top + 0.1))
    base.occupies((x0, y0, 0), (x1, y1, top))
    for k, (x, z, name, tilt) in enumerate(((-2.85, 1.85, 'mm_lv', 3), (-2.02, 1.75, 'mm_sf', -4), (-1.2, 1.92, 'mm_draft', 2))):
        picture(name, (x, YN, F + z), (0, -1), 0.66, 0.66, tilt=tilt)
        for dx in (-0.28, 0.28):
            rod((x + dx, YN - 0.018, F + z + 0.29), (x + dx, YN - 0.03, F + z + 0.29), 0.015, WHITE, RED, sides=6)


def roll_bin():
    """A basket of rolled sheets beside the plan chest."""
    x, y = -0.85, -4.85
    rod((x, y, F), (x, y, F + 0.55), 0.2, WOOD, (170, 126, 82), sides=10, end_radius=0.24, caps=False, inside=True)
    rng = np.random.default_rng(21)
    for k in range(7):
        a = k * 0.9
        dx, dy = 0.11 * math.cos(a) * (k > 0), 0.11 * math.sin(a) * (k > 0)
        rod((x + dx * 0.6, y + dy * 0.6, F + 0.05), (x + dx * 1.4, y + dy * 1.4, F + 0.85 + 0.25 * rng.random()), 0.035, WHITE,
            (PAPER, (214, 196, 160), (232, 226, 210))[k % 3], sides=7)
    m.solid((x - 0.24, y - 0.24, F), (x + 0.24, y + 0.24, F + 0.6))
    base.occupies((x - 0.24, y - 0.24, 0), (x + 0.24, y + 0.24, F + 0.6))


def surveying_gear():
    """The tripod with its level, and the measuring wheel with which the roads are measured."""
    x, y = -8.25, -8.35
    for a in (0.3, 2.4, 4.5):
        rod((x + 0.3 * math.cos(a), y + 0.3 * math.sin(a), F), (x + 0.04 * math.cos(a), y + 0.04 * math.sin(a), F + 1.3), 0.022, WOOD,
            (214, 160, 70), sides=5)
    rod((x, y, F + 1.29), (x, y, F + 1.34), 0.09, STEEL, (70, 74, 78), sides=10)
    box((x - 0.07, y - 0.06, F + 1.34), (x + 0.07, y + 0.06, F + 1.48), STEEL, (70, 110, 80))
    rod((x - 0.17, y, F + 1.45), (x + 0.17, y, F + 1.45), 0.038, STEEL, (50, 52, 58), sides=10)
    m.solid((x - 0.3, y - 0.3, F), (x + 0.3, y + 0.3, F + 1.5))
    base.occupies((x - 0.3, y - 0.3, 0), (x + 0.3, y + 0.3, F + 1.5))
    wx, wy, r = 0.05, YN - 0.07, 0.24
    ring = [np.array((wx + r * math.cos(a), wy, F + r + r * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 13)]
    for a, b in zip(ring, ring[1:]):
        rod(a, b, 0.022, WHITE, (40, 40, 44), sides=5, caps=False)
    for k in range(3):
        rod(ring[k * 2], ring[k * 2 + 6], 0.01, STEEL, (190, 192, 196), sides=4, caps=False)
    rod((wx, wy - 0.04, F + r), (wx + 0.42, wy, F + 1.05), 0.018, STEEL, (200, 60, 40), sides=6)
    rod((wx + 0.34, wy, F + 1.05), (wx + 0.5, wy, F + 1.05), 0.022, WHITE, (40, 40, 44), sides=6)
    m.solid((wx - r, wy - 0.05, F), (wx + 0.5, YN, F + 1.1))
    base.occupies((wx - r, wy - 0.05, 0), (wx + 0.5, YN, F + 1.1))


def layout_table():
    """The large table between the office and the shop, on which the sheets of a new map are checked."""
    x0, x1, y0, y1 = -1.9, -0.3, -8.9, -7.85
    top = F + 0.86
    for x in (x0 + 0.08, x1 - 0.16):
        for y in (y0 + 0.08, y1 - 0.16):
            box((x, y, F), (x + 0.08, y + 0.08, top - 0.05), WOOD, (120, 90, 64), skip='zZ')
    box((x0 + 0.1, y0 + 0.1, F + 0.2), (x1 - 0.1, y1 - 0.1, F + 0.23), WOOD, (150, 112, 80))
    box((x0, y0, top - 0.05), (x1, y1, top), WOOD, (188, 146, 100))
    flat('mm_state', -1.2, -8.38, top + 0.003, 0.92, 0.92, 2)
    flat('mm_draft', -0.55, -8.55, top + 0.006, 0.4, 0.4, -12)
    flat('mm_sf', -0.58, -8.12, top + 0.004, 0.42, 0.42, 7)
    # A magnifying glass, a ruler and a pair of dividers.
    ring = [np.array((-0.98 + 0.07 * math.cos(a), -8.62 + 0.07 * math.sin(a), top + 0.022)) for a in np.linspace(0, 2 * math.pi, 11)]
    for a, b in zip(ring, ring[1:]):
        rod(a, b, 0.008, STEEL, (206, 166, 84), sides=4, caps=False)
    rod((-0.91, -8.64, top + 0.022), (-0.79, -8.69, top + 0.022), 0.014, WOOD, (110, 70, 44), sides=6)
    box((-1.75, -8.02, top + 0.004), (-1.15, -7.965, top + 0.014), WOOD, (228, 196, 130))
    for end in ((-1.72, -8.55), (-1.6, -8.6)):
        rod((-1.7, -8.4, top + 0.03), (*end, top + 0.008), 0.006, STEEL, (190, 192, 196), sides=4)
    for k, y in enumerate((-8.72, -8.62)):
        rod((-1.82 + 0.04 * k, y + 0.34, top + 0.04), (-1.82 + 0.04 * k, y + 0.82, top + 0.04), 0.037, WHITE, ((238, 232, 214), (214, 196, 160))[k], sides=8)
    m.solid((x0, y0, F), (x1, y1, top))
    base.occupies((x0, y0, 0), (x1, y1, top))


# ------------------------------------------------------------------------------------------------ the shop
COUNTER = (1.35, 4.15, -8.45, -7.85)
TOP = F + 0.98


def counter():
    x0, x1, y0, y1 = COUNTER
    box((x0, y0 + 0.08, F + 0.08), (x1, y0 + 0.2, TOP - 0.05), WOOD, (148, 104, 70))
    box((x0 + 0.03, y0 + 0.12, F), (x1 - 0.03, y1 - 0.3, F + 0.08), STEEL, (70, 70, 74))
    for x in (x0, x1 - 0.05):
        box((x, y0 + 0.2, F), (x + 0.05, y1 - 0.02, TOP - 0.05), WOOD, (148, 104, 70))
    box((x0 + 0.05, y0 + 0.2, F + 0.48), (x1 - 0.05, y1 - 0.04, F + 0.51), WOOD, (170, 126, 84))
    # The front shows three city sheets between wooden posts.
    for k in range(4):
        x = x0 + k * (x1 - x0 - 0.08) / 3
        box((x, y0 + 0.05, F + 0.08), (x + 0.08, y0 + 0.08, TOP - 0.05), WOOD, (176, 130, 88), skip='Y')
    for k in range(3):
        a = x0 + 0.1 + k * (x1 - x0 - 0.08) / 3
        picture(('mm_sf', 'mm_draft', 'mm_lv')[k], (a + 0.39, y0 + 0.08, F + 0.53), (0, -1), 0.72, 0.62, uv=(0.08, 0.2, 0.92, 0.9))
    for k, x in enumerate((1.6, 2.1, 3.2)):
        box((x, y1 - 0.3, F + 0.51), (x + 0.3, y1 - 0.08, F + 0.6 + 0.06 * (k % 2)), WHITE, (214, 190, 150))
    box((x0 - 0.05, y0, TOP - 0.05), (x1 + 0.05, y1, TOP), WOOD, (214, 170, 118))
    m.solid((x0 - 0.05, y0, F), (x1 + 0.05, y1, TOP))
    base.occupies((x0, y0, 0), (x1, y1, TOP))
    base.game(2369, 3.55, -8.12, TOP)  # the keys of the till are towards the clerk
    for k in range(4):  # maps laid out on the counter, readable for the customer
        cover = ((k % 4) / 4, 0.0, (k % 4 + 1) / 4, 0.5)
        flat('mm_covers', 1.65 + 0.24 * k, -8.24, TOP + 0.003 + 0.001 * k, 0.17, 0.34, (-6, 3, -2, 7)[k], uv=cover)
    rod((2.85, -8.3, TOP), (2.85, -8.3, TOP + 0.05), 0.065, WHITE, (226, 188, 92), sides=10, end_radius=0.03)  # a bell
    rod((2.85, -8.3, TOP + 0.05), (2.85, -8.3, TOP + 0.075), 0.011, WHITE, (240, 240, 236), sides=6)


def state_map_wall():
    x, z = 2.75, F + 1.98
    picture('mm_state', (x, YN, z), (0, -1), 2.45, 2.45, frame=(104, 72, 48))


def covers_on(k):
    return ((k % 4) / 4, (k // 4) / 2, (k % 4 + 1) / 4, (k // 4 + 1) / 2)


def wall_rack(wall_at, facing, centre, width, levels, seed):
    """Sloping shelves of folded maps. wall_at: the coordinate of the wall. facing: the direction into the room."""
    n = np.array((facing[0], facing[1], 0.0))
    across = np.cross((0, 0, 1), n)
    origin = np.array((centre if facing[1] else wall_at, wall_at if facing[1] else centre, F))
    at = lambda s, out, z: origin + across * s + n * out + (0, 0, z)

    def block(s0, s1, o0, o1, z0, z1, colour):
        a, b = at(s0, o0, z0), at(s1, o1, z1)
        box(np.minimum(a, b), np.maximum(a, b), WOOD, colour)
    block(-width / 2 - 0.05, -width / 2, 0, 0.16, 0.35, 0.45 + 0.38 * levels, (140, 100, 68))
    block(width / 2, width / 2 + 0.05, 0, 0.16, 0.35, 0.45 + 0.38 * levels, (140, 100, 68))
    count = int(width / 0.19)
    rng = np.random.default_rng(seed)
    for level in range(levels):
        z = 0.45 + 0.38 * level
        block(-width / 2, width / 2, 0, 0.15, z - 0.03, z, (168, 124, 82))
        block(-width / 2, width / 2, 0.135, 0.15, z, z + 0.035, (188, 144, 100))
        kind = int(rng.integers(8))
        for k in range(count):
            if k % 2 == 0:
                kind = (kind + 1 + int(rng.integers(3))) % 8
            s = -width / 2 + (k + 0.5) * width / count
            u0, v0, u1, v1 = covers_on(kind)
            m.face([at(s - 0.08, 0.11, z), at(s + 0.08, 0.11, z), at(s + 0.08, 0.035, z + 0.31), at(s - 0.08, 0.035, z + 0.31)],
                   n + (0, 0, 0.25), 'mm_covers', uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])
    lo, hi = at(-width / 2 - 0.05, 0, 0), at(width / 2 + 0.05, 0.16, 0.45 + 0.38 * levels)
    m.solid(np.minimum(lo, hi), np.maximum(lo, hi))
    base.occupies(np.minimum(lo, hi) - (0, 0, F), np.maximum(lo, hi) - (0, 0, F))


def spinner(x, y, seed):
    """A turning stand of folded maps."""
    rod((x, y, F), (x, y, F + 0.04), 0.24, STEEL, (60, 60, 66), sides=12)
    rod((x, y, F + 0.04), (x, y, F + 1.66), 0.022, STEEL, (150, 152, 158), sides=6, caps=False)
    rng = np.random.default_rng(seed)
    for face in range(4):
        n = np.array(((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0))[face], float)
        across = np.cross((0, 0, 1), n)
        for level in range(3):
            z = F + 0.55 + 0.37 * level
            u0, v0, u1, v1 = covers_on(int(rng.integers(8)))
            a = lambda s, out, dz: np.array((x, y, z + dz)) + across * s + n * out
            m.face([a(-0.08, 0.2, 0), a(0.08, 0.2, 0), a(0.08, 0.15, 0.31), a(-0.08, 0.15, 0.31)], n, 'mm_covers',
                   uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])
            m.face([a(-0.08, 0.198, 0), a(0.08, 0.198, 0), a(0.08, 0.148, 0.31), a(-0.08, 0.148, 0.31)], -n, WHITE, (120, 108, 90))
            for s in (-0.09, 0.09):
                rod(a(s, 0.02, 0), a(s, 0.21, 0), 0.006, STEEL, (150, 152, 158), sides=4, caps=False)
            rod(a(-0.09, 0.21, 0), a(0.09, 0.21, 0), 0.006, STEEL, (150, 152, 158), sides=4, caps=False)
    m.solid((x - 0.23, y - 0.23, F), (x + 0.23, y + 0.23, F + 1.66))
    base.occupies((x - 0.23, y - 0.23, 0), (x + 0.23, y + 0.23, F + 1.66))


def globe(x, y):
    """The globe on its wooden stand."""
    r, z = 0.27, F + 1.06
    lats, lons = np.linspace(-math.pi / 2, math.pi / 2, 9), np.linspace(-math.pi, math.pi, 17)
    # The middle of the picture, with the state on it, looks south-east, towards the door.
    at = lambda la, lo: np.array((x + r * math.cos(la) * math.cos(lo - 0.9), y + r * math.cos(la) * math.sin(lo - 0.9), z + r * math.sin(la)))
    for la0, la1 in zip(lats, lats[1:]):
        for lo0, lo1 in zip(lons, lons[1:]):
            q = [at(la0, lo0), at(la0, lo1), at(la1, lo1), at(la1, lo0)]
            uv = [((lo + math.pi) / (2 * math.pi), 0.5 - la / math.pi) for la, lo in ((la0, lo0), (la0, lo1), (la1, lo1), (la1, lo0))]
            keep = [k for k in range(4) if all(np.linalg.norm(q[k] - q[j]) > 1e-4 for j in range(k))]
            m.face([q[k] for k in keep], sum(q) / 4 - (x, y, z), 'mm_globe', uv=[uv[k] for k in keep], light=1.0)
    brass = (206, 166, 84)
    meridian = [np.array((x - (r + 0.025) * math.cos(a) * 0.62, y + (r + 0.025) * math.cos(a) * 0.78, z + (r + 0.025) * math.sin(a)))
                for a in np.linspace(-math.pi / 2, math.pi / 2, 9)]
    for a, b in zip(meridian, meridian[1:]):
        rod(a, b, 0.012, STEEL, brass, sides=5, caps=False)
    rod((x, y, F + 0.03), (x, y, z - r - 0.01), 0.045, WOOD, (130, 90, 60), sides=8)
    rod((x, y, z - r - 0.04), (x, y, z - r), 0.07, STEEL, brass, sides=8)
    for a in (0.5, 2.6, 4.7):
        rod((x, y, F + 0.16), (x + 0.27 * math.cos(a), y + 0.27 * math.sin(a), F + 0.02), 0.028, WOOD, (130, 90, 60), sides=6)
    m.solid((x - 0.29, y - 0.29, F), (x + 0.29, y + 0.29, z + r))
    base.occupies((x - 0.29, y - 0.29, 0), (x + 0.29, y + 0.29, z + r))


def print_bin(x, y):
    """A low crate with flat wall maps in card sleeves, to leaf through."""
    for dx in (-0.36, 0.33):
        box((x + dx, y - 0.25, F), (x + dx + 0.03, y + 0.25, F + 0.72), WOOD, (150, 112, 80))
    box((x - 0.33, y - 0.25, F + 0.3), (x + 0.33, y + 0.25, F + 0.34), WOOD, (150, 112, 80))
    for yy in (y - 0.25, y + 0.22):
        box((x - 0.33, yy, F + 0.34), (x + 0.33, yy + 0.03, F + 0.58), WOOD, (176, 130, 88))
    for k in range(5):
        yy = y - 0.19 + 0.09 * k
        m.face([(x - 0.3, yy, F + 0.34), (x + 0.3, yy, F + 0.34), (x + 0.3, yy + 0.04, F + 0.95), (x - 0.3, yy + 0.04, F + 0.95)],
               (0, -1, 0.07), ('mm_sf', 'mm_lv', 'mm_state')[k % 3])
        m.face([(x - 0.3, yy + 0.008, F + 0.34), (x + 0.3, yy + 0.008, F + 0.34), (x + 0.3, yy + 0.048, F + 0.95), (x - 0.3, yy + 0.048, F + 0.95)],
               (0, 1, -0.07), WHITE, (160, 124, 84))
    m.solid((x - 0.36, y - 0.25, F), (x + 0.36, y + 0.25, F + 0.95))
    base.occupies((x - 0.36, y - 0.25, 0), (x + 0.36, y + 0.25, F + 0.95))


def framed():
    for wall_y, x, name, w in ((YS, 0.0, 'mm_sf', 1.2), (YS, 3.28, 'mm_lv', 0.74), (YS, -4.75, 'mm_lv', 0.78)):
        picture(name, (x, wall_y, F + 2.05), (0, 1), w, w, frame=(96, 68, 46))
    picture('mm_prices', (XE, -5.1, F + 1.75), (-1, 0), 0.6, 0.6, frame=(96, 68, 46))
    picture('mm_sf', (XE, -12.0, F + 1.9), (-1, 0), 1.0, 1.0, frame=(96, 68, 46))
    picture('mm_state', (XW, -5.25, F + 2.3), (1, 0), 0.8, 0.8, frame=(96, 68, 46))
    # A clock over the plan chest.
    x, z = -0.55, F + 2.75
    rod((x, YN, z), (x, YN - 0.05, z), 0.24, WOOD, (110, 76, 50), sides=14)
    rod((x, YN - 0.05, z), (x, YN - 0.056, z), 0.2, WHITE, (244, 240, 226), sides=14)
    for dx, dz in ((0.085, 0.05), (-0.01, -0.16)):
        rod((x, YN - 0.062, z), (x + dx, YN - 0.062, z + dz), 0.01, WHITE, (20, 20, 20), sides=4)
    # The sign outside, above the door and the window beside it.
    box((0.75, OUT_S - 0.07, -1.22), (6.55, OUT_S - 0.005, -0.42), WOOD, (90, 66, 48), skip='Y')
    m.face([(0.8, OUT_S - 0.075, -1.18), (6.5, OUT_S - 0.075, -1.18), (6.5, OUT_S - 0.075, -0.46), (0.8, OUT_S - 0.075, -0.46)], (0, -1, 0),
           'mm_sign', fit=True)


def pendant(x, y):
    z = F + 2.55
    rod((x, y, z + 0.2), (x, y, CEIL), 0.008, STEEL, (60, 60, 64), sides=4, caps=False)
    rod((x, y, z + 0.2), (x, y, z), 0.07, STEEL, (52, 96, 76), sides=10, end_radius=0.25, caps=False, inside=True)
    rod((x, y, z + 0.1), (x, y, z + 0.015), 0.07, WHITE, (255, 250, 222), sides=8, end_radius=0.05)


walls()
wall_collision()
windows()
doorways()
floor_and_ceiling()
for x, y in ((-6.2, -10.6), (-3.2, -10.6), (-4.3, -7.6), (-6.9, -6.9), (-1.1, -8.35), (2.75, -9.3), (2.75, -5.9), (6.0, -10.4), (6.0, -6.5)):
    pendant(x, y)
drawing_office()
layout_table()
press()
ink_bench()
paper_rack()
plan_chest()
roll_bin()
surveying_gear()
counter()
state_map_wall()
wall_rack(YN, (0, -1), 5.95, 2.4, 4, 5)
wall_rack(XE, (-1, 0), -8.3, 1.3, 3, 9)
spinner(0.95, -9.6, 14)
globe(0.1, -11.9)
print_bin(3.25, -12.3)
framed()
glass.make(glass=True)
m.make()

# ------------------------------------------------------------------------------------------------ people
def world(x, y, z):
    return '%.2f,%.2f,%.2f' % tuple(p.world((x, y, z))[0])


def heading(x, y):
    d = p.world((x, y, 0))[0] - p.world((0, 0, 0))[0]
    return round(math.degrees(math.atan2(-d[0], d[1])) % 360)


# (model, x, y, height over a standing person, way they look, animation, what they do)
CROWD = [(93, 2.75, -7.3, 0.0, (0, -1), 'ped, IDLE_chat', 'the clerk behind the counter'),
         (57, TABLES[0][0], TABLES[0][1] + 0.82, 0.35, (0, -1), 'INT_OFFICE, OFF_Sit_Read', 'the draughtsman, over his sheet'),
         (95, -6.6, -7.0, 0.0, (0, 1), 'DEALER, DEALER_IDLE', 'the printer, at the wheel of the press'),
         (101, 5.9, -5.35, 0.0, (0, 1), 'COP_AMBIENT, Coplook_loop', 'a motorist, at the rack of folded maps')]
p.ini = '''[Indoor.MapMakerSF]
Box=%s, %s
Sky=4
Windows=1
''' % (world(XW, YS, F - 0.5), world(XE, YN, CEIL + 0.1))
p.ini += '\n[Crowd.MapMakerSF]\nCenter=%s\n' % world(0.0, -8.5, F + 1) + ''.join(
    'Ped%d=%d, %s, %d\nPed%dAnim=%s\n' % (i + 1, c[0], world(c[1], c[2], F + 1 + c[3]), heading(*c[4]), i + 1, c[5]) for i, c in enumerate(CROWD))

# ------------------------------------------------------------------------------------------------ what must work
floor = F + 0.6
p.street = p.world((5.6, -15.2, floor))[0]
GOALS = {'inside the door': (5.6, -11.8), 'at the counter': (2.75, -9.0), 'behind the counter': (2.75, -7.3),
         'the rack of maps': (5.9, -5.35), 'the east rack': (6.8, -8.3), 'the globe': (0.1, -11.0), 'the first drawing table': (-6.27, -9.9),
         'the second drawing table': (-3.21, -9.9), 'the third drawing table': (-4.3, -7.0), 'the press': (-6.6, -7.0),
         'the layout table': (-1.1, -9.5),
         'the plan chest': (-2.3, -6.1), 'the goods door': (-7.7, -10.2), 'outside the goods door': (-10.4, -10.2)}
p.goals = {name: p.world((*q, floor))[0] for name, q in GOALS.items()}
EYES = [p.world((x, y, F + 1.65))[0] for x, y in ((5.6, -11.8), (2.75, -9.6), (2.75, -7.2), (6.6, -7.0), (0.5, -10.5), (-1.5, -12.0),
                                                  (-4.8, -10.0), (-7.6, -10.2), (-7.4, -12.2), (-6.6, -7.2), (-2.3, -6.3), (6.6, -5.2),
                                                  (-1.0, -6.0))]
p.explain('painted window', 'the floors above and the rooms behind the back wall keep their painted windows; the room has real ones')
p.explain('the opening at -11.1 ends', 'the painted goods door of the building is in a recess, and our doorway runs through that recess')
p.explain('slit: the wall is open near (-1826.62, -221.65', 'a slanting look past the jamb of the open goods doorway, whose doors are set back 26 cm')
p.explain('seats: new at (1.87, -12.94)', 'that is the sill of a window, 44 cm above the floor as the painted window has it, and not a seat')
p.explain('seats: new at (7.76, -6.63)', 'that is the sill of a window in the east wall, and not a seat')


def look(eye, target, size=(1600, 1000), fov=75, **kw):
    kw.setdefault('textures', 256)
    return scene.picture(kw.pop('things', p.things()), p.world(eye)[0], p.world(target)[0], size, fov, **kw)


def at_night(thing):
    other = copy.copy(thing)
    other.parts = [copy.copy(part) for part in thing.parts]
    for part in other.parts:
        if part.night is not None:
            part.day = part.night
    return other


VIEWS = {'street': ((3.0, -27.0, -2.0), (0.0, -13.0, -2.2), 70),
         'street_close': ((7.6, -17.0, F + 1.7), (1.0, -12.0, F + 1.3), 75),
         'west_door': ((-17.0, -13.5, F + 1.9), (-9.0, -9.0, F + 1.3), 70),
         'east_side': ((17.0, -13.0, F + 1.7), (8.0, -8.0, F + 0.9), 65),
         'entry': ((5.9, -12.3, F + 1.75), (-0.5, -7.3, F + 0.9), 90),
         'shop': ((0.4, -11.2, F + 1.8), (5.2, -5.5, F + 1.0), 85),
         'counter': ((3.6, -11.2, F + 1.7), (2.4, -6.0, F + 1.2), 70),
         'counter_back': ((0.9, -5.4, F + 1.9), (4.6, -10.6, F + 0.8), 80),
         'drawing': ((-0.8, -8.6, F + 2.0), (-6.0, -11.6, F + 0.8), 75),
         'drawing_west': ((-8.0, -8.7, F + 1.9), (-2.6, -11.6, F + 0.7), 80),
         'press': ((-4.6, -8.3, F + 1.9), (-7.4, -5.6, F + 0.8), 70),
         'back': ((-1.4, -9.4, F + 1.8), (-3.0, -4.6, F + 1.2), 75),
         'from_back': ((-8.4, -4.9, F + 2.6), (1.0, -10.5, F + 0.6), 90),
         'front_wall': ((0.0, -5.2, F + 2.2), (-1.0, -12.7, F + 1.2), 95)}


def views():
    folder = p.save()
    for name, (eye, target, fov) in VIEWS.items():
        look(eye, target, fov=fov).save(os.path.join(folder, 'view_%s.png' % name))
    cutting = p.world((0, 0, F + 2.3))[0][2]
    look((-0.6, -8.66, F + 13.0), (-0.6, -8.65, F), fov=68, cut=cutting).save(os.path.join(folder, 'plan.png'))
    look((-0.6, -8.66, F + 13.0), (-0.6, -8.65, F), fov=68, cut=cutting, swings=p).save(os.path.join(folder, 'plan_doors.png'))
    sheet = Image.new('RGB', (1600, 1000))
    for i, name in enumerate(('street_close', 'entry', 'shop', 'drawing')):
        sheet.paste(Image.open(os.path.join(folder, 'view_%s.png' % name)).resize((800, 500), Image.LANCZOS), (800 * (i % 2), 500 * (i // 2)))
    sheet.save(os.path.join(folder, 'progress.png'))
    dark = [at_night(t) for t in p.things()]
    night = Image.new('RGB', (1600, 500))
    night.paste(look(*VIEWS['street_close'][:2], (800, 500), 75, things=dark), (0, 0))
    night.paste(look(*VIEWS['entry'][:2], (800, 500), 90, things=dark), (800, 0))
    night.save(os.path.join(folder, 'night.png'))


if __name__ == '__main__':
    problems = sets.clashes(p) + p.check(EYES)
    print('\n'.join(problems) or 'every check passed')
    for model, x, y, up, towards, anim, what in CROWD:
        print('ped %d at %s heading %d, %s: %s' % (model, world(x, y, F + 1 + up), heading(*towards), anim, what))
    if '--noviews' not in sys.argv:
        views()
    print(p.save())
