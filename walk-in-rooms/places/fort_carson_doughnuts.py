"""King Ring, the doughnut shop of Fort Carson, behind the door FDDONUT of Enterable Hidden Interiors.

The room is our own: the real size of the building, with the counter in front of the door, booths under the front windows, the
kitchen behind it and the painted double door to the alley. CJ buys doughnuts at the counter
of kit/donuts.py, with the shop script of the game.

The building is an animated model (the ring on the roof turns), so we change only its second mesh and keep everything else of the
file (see building_bytes). Everything in this file is in the frame of the building model: x runs east along the front, y north."""
import copy
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import col
import cut
import dff
import donuts
import music
import pictures
import scene
import sets
import txd
from place import Place

MODEL = 16781
# The kit reads only the objs and tobj lines of the item files, and this model is in an anim line.
assets.models()[MODEL] = ('cn2_ringking', 'des_stownstrip2', 150.0, 128, 'countn2.ide')

p = Place('DoughnutsFortCarson', 'cn2_ringking', (-144, 1224), 18880)

F = 0.06  # our floor, a step above the pavement
TILE, floor_light = 1.6, sets.UP
CEIL = 3.22  # the underside of the canopy of the building is at 3.30
SILL, HEAD, WALL_TOP = 0.77, 2.15, 2.5  # the windows of the texture of the building, and where its texture ends
WALL = 0.12
DIVIDER = (5.90, 6.02)  # the wall between the shop and the kitchen
KITCHEN = (-5.2, 8.0)
BACK_IN = 8.73

# The counter. The shop script puts the vendor at VENDOR, and CJ 2.5 m in front of him.
VENDOR = np.array((-0.4, 5.004))
COUNTER = (-3.3, 3.8, 3.75, 4.40)  # x from, x to, y from, y to
TOP = 1.06

FRONT_DOOR_Y, BACK_DOOR_X, BACK_DOOR_Y = -1.62, -2.745, 8.81
FRONT_HOLE, BACK_HOLE = (-0.72, 0.72, 2.39), (-3.66, -1.83, 2.07)
KITCHEN_DOOR = (5.45, 6.34, 2.07)
HATCH = (1.3, 3.3, 1.28, 2.02)

CORAL, CREAM, SAND, TEAL = (192, 92, 68), (240, 228, 198), (226, 200, 152), (112, 156, 146)
BACKWALL = (150, 180, 162)  # the wall behind the counter, a faded green


# ------------------------------------------------------------------------------------------------ the outline
# The outline of the ground floor from the north west corner, counter-clockwise, as in the building model.
OUTLINE = [(-10.57, 8.89), (-10.57, 2.40), (-10.57, -1.70), (-10.22, -2.55), (-9.62, -3.14), (-8.77, -3.49), (-1.39, -3.49),
           (-0.75, -3.49), (-0.75, -1.68), (0.75, -1.68), (0.75, -3.49), (1.40, -3.49), (8.64, -3.49), (9.49, -3.14),
           (10.09, -2.55), (10.44, -1.70), (10.44, 2.40), (10.44, 8.89)]
OUTLINE = np.array(OUTLINE, float)


def offset(points, by):
    """The outline moved inwards by `by` metres, with sharp corners."""
    out = []
    n = len(points)
    for i in range(n):
        lines = []
        for a, b in ((points[i - 1], points[i]), (points[i], points[(i + 1) % n])):
            d = (b - a) / np.linalg.norm(b - a)
            normal = np.array((-d[1], d[0]))
            lines.append((a + normal * by, d, normal))
        (a, d, n1), (b, e, n2) = lines
        det = d[0] * -e[1] + d[1] * e[0]
        if abs(det) < 1e-6:
            out.append(points[i] + n1 * by)
        else:
            t = ((b - a)[0] * -e[1] + (b - a)[1] * e[0]) / det
            out.append(a + d * t)
    return np.array(out)


INNER = offset(OUTLINE, WALL)
INNER[0][1] = INNER[-1][1] = BACK_IN


def edge(i):
    """Edge i of the outline: outer ends, inner ends, length."""
    j = (i + 1) % len(OUTLINE)
    return OUTLINE[i], OUTLINE[j], INNER[i], INNER[j], float(np.linalg.norm(OUTLINE[j] - OUTLINE[i]))


def find_edge(a):
    return int(np.argmin(np.linalg.norm(OUTLINE - a, axis=1)))


# Window panes of each edge: (from, to) in metres along the edge, as in the texture of the building. None is the end of the edge.
# Between two panes there is a mullion. The corners are one curved pane.
def panes_of(start, spans):
    i = find_edge(start)
    length = edge(i)[4]
    return i, [(0.0 if a is None else a, length if b is None else b) for a, b in spans]


PANES = dict([
    panes_of((-10.57, 2.40), [(0.08, edge(find_edge((-10.57, 2.40)))[4] - 0.06)]),
    panes_of((-10.57, -1.70), [(0.06, None)]),
    panes_of((-10.22, -2.55), [(None, None)]),
    panes_of((-9.62, -3.14), [(None, edge(find_edge((-9.62, -3.14)))[4] - 0.06)]),
    panes_of((-8.77, -3.49), [(0.06, 2.38), (2.50, 4.82), (4.94, 7.30)]),
    panes_of((1.40, -3.49), [(0.08, 2.39), (2.51, 4.78), (4.90, 7.18)]),
    panes_of((8.64, -3.49), [(0.06, None)]),
    panes_of((9.49, -3.14), [(None, None)]),
    panes_of((10.09, -2.55), [(None, edge(find_edge((10.09, -2.55)))[4] - 0.06)]),
    panes_of((10.44, -1.70), [(0.06, edge(find_edge((10.44, -1.70)))[4] - 0.08)]),
])


def pieces(length, panes):
    """The parts of an edge between the panes."""
    out, at = [], 0.0
    for a, b in panes:
        if a - at > 0.001:
            out.append((at, a))
        at = b
    if length - at > 0.001:
        out.append((at, length))
    return out


# ------------------------------------------------------------------------------------------------ pictures and textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def worn(picture, seed, amount=1.0):
    """Grain and faded patches, like the textures of the game."""
    rng = np.random.default_rng(seed)
    a = np.asarray(picture.convert('RGB'), float)
    h, w = a.shape[:2]
    stains = np.asarray(Image.fromarray(rng.integers(0, 255, (9, 9), np.uint8)).resize((w, h), Image.BICUBIC), float)
    a = a + (stains[..., None] - 128) * 0.12 * amount + rng.normal(0, 5 * amount, (h, w, 1))
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def centred(d, x, y, text, f, fill, widest):
    """Text around (x, y), made smaller until it is not wider than `widest`."""
    while d.textlength(text, font=f) > widest:
        f = ImageFont.truetype(f.path, f.size - 2)
    d.text((x, y), text, font=f, fill=fill, anchor='mm')


def doughnut_picture(box):
    """A doughnut from the posters of the doughnut shops of the game, without their name."""
    return pictures.crop('cj_don_sign', 'cj_don_post_3', box).convert('RGB')


def floor_texture():
    im = Image.new('RGB', (256, 256))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(3)
    for i in range(4):
        for j in range(4):
            base = np.array((186, 138, 106) if (i + j) % 2 else (210, 188, 150)) + rng.integers(-7, 7)
            d.rectangle((i * 64, j * 64, i * 64 + 63, j * 64 + 63), fill=tuple(int(v) for v in base))
            d.line((i * 64, j * 64, i * 64 + 63, j * 64), fill=(150, 128, 104))
            d.line((i * 64, j * 64, i * 64, j * 64 + 63), fill=(150, 128, 104))
    return worn(im, 4, 2.2)


DUST = {'kr_dust_front': ((-1.1, -1.55), (1.1, 0.65), False), 'kr_dust_back': ((-3.6, 7.55), (-1.9, 8.75), True)}


def dust_texture(low, high, door_north, seed):
    """Sand that came in with boots, painted on the floor tiles: thick at the door, gone at the edges of the patch."""
    rng = np.random.default_rng(seed)
    noise = lambda n: np.asarray(Image.fromarray(rng.integers(0, 255, (n, n), np.uint8)).resize((256, 256), Image.BICUBIC), float) / 255
    tiles = np.asarray(floor_texture(), float)
    x = low[0] + (high[0] - low[0]) * (np.arange(256) + 0.5) / 256
    y = high[1] - (high[1] - low[1]) * (np.arange(256) + 0.5) / 256
    under = tiles[((-y / TILE % 1) * 256).astype(int)][:, ((x / TILE % 1) * 256).astype(int)]
    far = np.linspace(0, 1, 256)[:, None] if door_north else np.linspace(1, 0, 256)[:, None]  # 0 at the door
    aside = np.abs(np.linspace(-1, 1, 256))[None, :]
    shape = np.clip(1.15 - far * 1.2 - aside ** 2 * (0.5 + far), 0, 1)
    alpha = np.clip(shape * (noise(14) * 0.9 + noise(48) * 0.9) * 1.1, 0, 1)[..., None] * 0.75
    sand = np.array((196, 164, 112)) + ((noise(96) - 0.5) * 50)[..., None]
    return Image.fromarray((under * (1 - alpha) + sand * alpha).clip(0, 255).astype(np.uint8))


def ceiling_texture():
    """Old painted plaster, yellowed by the fryer."""
    return worn(Image.new('RGB', (256, 256), (228, 218, 194)), 23, 0.45)


def counter_lettering():
    im = Image.new('RGB', (1024, 128), (240, 228, 198))
    d = ImageDraw.Draw(im)
    for y in (10, 117):
        d.line((0, y, 1023, y), fill=(176, 66, 44), width=8)
    # Drawn narrow: the face that shows it is wider than the picture.
    words = Image.new('RGB', (1900, 96), (240, 228, 198))
    centred(ImageDraw.Draw(words), 950, 50, 'FRESH DONUTS  -  HOT COFFEE  -  OPEN 5 TO 8', font(76, 'georgiab'), (176, 66, 44), 1860)
    im.paste(words.resize((960, 92), Image.LANCZOS), (32, 18))
    return worn(im, 24, 0.7)


def today_board():
    im = Image.new('RGB', (384, 512), (44, 56, 48))
    d = ImageDraw.Draw(im)
    centred(d, 192, 58, 'TODAY', font(70, 'segoeprb'), (244, 240, 220), 340)
    d.line((60, 105, 324, 105), fill=(244, 240, 220), width=4)
    for k, text in enumerate(('glazed', 'sugar ring', 'maple', 'pink', 'day old  10c')):
        centred(d, 192, 160 + k * 74, text, font(48, 'segoepr'), (240, 200, 190) if k % 2 else (244, 240, 220), 340)
    return worn(im, 25, 0.8)


def clock_face():
    im = Image.new('RGB', (256, 256), BACKWALL)
    d = ImageDraw.Draw(im)
    d.ellipse((4, 4, 251, 251), fill=(244, 240, 226), outline=(120, 120, 125), width=12)
    for k in range(12):
        a = math.radians(30 * k)
        x, y = math.sin(a), -math.cos(a)
        d.text((128 + 92 * x, 128 + 92 * y), str(k or 12), font=font(24), fill=(30, 30, 30), anchor='mm')
    d.line((128, 128, 128 - 48, 128 - 28), fill=(20, 20, 20), width=10)
    d.line((128, 128, 128 + 6, 128 - 82), fill=(20, 20, 20), width=6)
    d.ellipse((119, 119, 137, 137), fill=(176, 66, 44))
    return im


# Pictures of the doughnut tray of the game, seen from above.
TRAY = {'glazed': 'bagel_rb', 'sugar': 'donut2_rb', 'chocolate': 'donut3_rb', 'muffin': 'mufftop_rb'}


def tray_picture(kind):
    return Image.fromarray(np.asarray(txd.image('donut_tray', TRAY[kind]))[..., :3].astype(np.uint8)).resize((128, 128), Image.LANCZOS)


def round_picture(kind, size):
    """A doughnut or muffin without the ground of its picture, to paste on a sign."""
    mask = Image.new('L', (size, size), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse((size * 0.03, size * 0.03, size * 0.97, size * 0.97), fill=255)
    if kind != 'muffin':
        d.ellipse((size * 0.4, size * 0.4, size * 0.6, size * 0.6), fill=0)
    return tray_picture(kind).resize((size, size), Image.LANCZOS), mask


def menu_board():
    """The three meals of the shop script, with the names and prices that it asks."""
    im = Image.new('RGB', (1024, 384), (238, 226, 196))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1023, 86), fill=(176, 66, 44))
    centred(d, 512, 45, 'KING RING  DONUTS', font(68, 'georgiab'), (250, 236, 200), 940)
    rows = (('Coffee & Muffin', '$2', ('muffin',)), ('Coffee & Donut', '$5', ('chocolate',)),
            ('Donut Sampler', '$10', ('glazed', 'sugar', 'chocolate')))
    for k, (what, price, kinds) in enumerate(rows):
        y = 140 + k * 82
        for n, kind in enumerate(kinds):
            picture, mask = round_picture(kind, 72)
            im.paste(picture, (30 + n * 38, y - 36), mask)
        d.text((190, y), what, font=font(48, 'georgiab'), fill=(70, 40, 30), anchor='lm')
        d.text((980, y), price, font=font(54, 'georgiab'), fill=(176, 66, 44), anchor='rm')
        d.line((190, y + 38, 980, y + 38), fill=(196, 170, 130), width=3)
    return worn(im, 11, 0.6)


def mat_texture():
    """The runner from the door to the counter: ribbed rubber with a light border."""
    im = Image.new('RGB', (128, 512), (122, 62, 48))
    d = ImageDraw.Draw(im)
    for y in range(0, 512, 10):
        d.line((0, y, 127, y), fill=(98, 48, 38), width=4)
    d.rectangle((5, 5, 122, 506), outline=(226, 204, 160), width=5)
    return worn(im, 31, 1.2)


def wall_sign():
    im = Image.new('RGB', (512, 320), (240, 226, 190))
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, 503, 311), outline=(176, 66, 44), width=10)
    centred(d, 256, 58, 'KING RING', font(70, 'georgiab'), (176, 66, 44), 440)
    im.paste(doughnut_picture((0.10, 0.385, 0.90, 0.61)).resize((400, 116)), (56, 105))
    centred(d, 256, 252, 'Fried fresh from 5 a.m.', font(36, 'georgiai'), (60, 40, 30), 440)
    centred(d, 256, 289, 'FORT CARSON', font(30, 'georgiab'), (60, 100, 96), 440)
    return worn(im, 12, 0.8)


def note():
    im = Image.new('RGB', (256, 200), (246, 238, 170))
    d = ImageDraw.Draw(im)
    for k, text in enumerate(('REFILLS 10c', 'Yes, deputy,', 'you too.')):
        centred(d, 128, 46 + k * 52, text, font(40, 'segoepr'), (40, 40, 90), 230)
    d.ellipse((118, 4, 138, 24), fill=(180, 40, 40))
    return worn(im, 13, 0.4)


def staff_card():
    im = Image.new('RGB', (256, 96), (232, 230, 220))
    d = ImageDraw.Draw(im)
    d.rectangle((4, 4, 251, 91), outline=(150, 40, 30), width=5)
    centred(d, 128, 48, 'STAFF ONLY', font(36), (150, 40, 30), 225)
    return worn(im, 14, 0.5)


def texture(name, picture, **options):
    """The game needs sides that are powers of two. The face that shows the picture gives it its shape back."""
    size = tuple(1 << math.ceil(math.log2(n)) for n in picture.size)
    p.texture(name, picture if size == picture.size else picture.resize(size, Image.LANCZOS), **options)


def textures():
    texture('kr_floor', floor_texture(), plain=True)
    for seed, (name, (low, high, north)) in enumerate(DUST.items()):
        texture(name, dust_texture(low, high, north, seed + 8), plain=True)
    texture('kr_menu', menu_board())
    texture('kr_ceiling', ceiling_texture(), plain=True)
    texture('kr_letters', counter_lettering())
    texture('kr_today', today_board())
    texture('kr_clock', clock_face())
    texture('kr_sign', wall_sign())
    texture('kr_note', note())
    texture('kr_staff', staff_card())
    for kind in TRAY:
        texture('kr_' + kind, tray_picture(kind), plain=True)
    texture('kr_mat', mat_texture())
    old = pictures.photo((-190.0, 1185.0, 30.0), (-144.0, 1228.0, 24.0), (256, 192), old=True)
    texture('kr_photo', worn(old, 15, 0.5), plain=True)
    road = pictures.photo((-372.0, 1120.0, 27.0), (-200.0, 1180.0, 30.0), (256, 192), radius=300)
    texture('kr_road', worn(road, 16, 0.5), plain=True)
    pumps = pictures.photo((-60.0, 1150.0, 26.0), (-95.0, 1190.0, 20.0), (256, 192), radius=200)
    texture('kr_town', worn(pumps, 17, 0.5), plain=True)


# ------------------------------------------------------------------------------------------------ the building
def quad(rows, u0, u1, z0, z1, facet, out_normal):
    """One piece of the outer window wall, with the texture and light of the original facet."""
    a, b, length, ua, ub, day, night = facet
    q = [a + (b - a) * s / length for s in (u0, u1, u1, u0)]
    points = np.array([(q[0][0], q[0][1], z0), (q[1][0], q[1][1], z0), (q[2][0], q[2][1], z1), (q[3][0], q[3][1], z1)])
    uv = np.array([(ua + (ub - ua) * s / length, 1 - z / WALL_TOP) for s, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))])
    if np.cross(points[1] - points[0], points[2] - points[0]) @ out_normal < 0:
        points, uv = points[::-1], uv[::-1]
    rows.append((points, uv, out_normal, day, night))


def add_faces(part, quads, texture):
    """New quads for a part of the building, all with one texture that it has already."""
    material = next(i for i, m in enumerate(part.materials) if m['texture'] == texture)
    v, t, mat, uv, normal, day, night = [], [], [], [], [], [], []
    for points, q_uv, n, d, g in quads:
        start = len(part.v) + len(v)
        v += list(points)
        uv += list(q_uv)
        normal += [n] * 4
        day += [d] * 4
        night += [g] * 4
        t += [(start, start + 1, start + 2), (start, start + 2, start + 3)]
        mat += [material] * 2
    origin = p.building
    out = dff.Part(np.vstack([part.v, origin.local(origin.position + np.array(v) @ origin.rows)]), np.vstack([part.t, t]),
                   np.concatenate([part.mat, mat]), part.materials, np.vstack([part.uv, uv]), np.vstack([part.normal, normal]),
                   np.vstack([part.day, np.array(day, np.uint8)]), np.vstack([part.night, np.array(night, np.uint8)]),
                   part.name, part.extension, part.flags)
    out.render = part.render
    return out


def open_the_building():
    """Take the painted windows, doors and dark dummies out of the building, and put the walls back with real openings."""
    ring, shell = p.building.parts
    facets = {}
    for f in range(len(shell.t)):
        if shell.texture(f) != 'des_dinerwall':
            continue
        corners = shell.v[shell.t[f]]
        for i in PANES:
            a, b, _, _, length = edge(i)
            along = (b - a) / length
            d = corners[:, :2] - a
            if (np.abs(d @ (-along[1], along[0])) < 0.03).all() and (d @ along > -0.03).all() and (d @ along < length + 0.03).all():
                s = d @ along
                ua, ub = np.polyfit(s, shell.uv[shell.t[f]][:, 0], 1)[::-1]
                first, last = corners[np.argmin(s)][:2].astype(float), corners[np.argmax(s)][:2].astype(float)
                facets.setdefault(i, {}).update({tuple(first): (s.min(), first), tuple(last): (s.max(), last)})
                facets[i]['rest'] = (ua, ua + ub * length, shell.day[shell.t[f][0]], shell.night[shell.t[f][0]])
    assert len(facets) == len(PANES), 'the windows of the building are not where we expect them: %d of %d' % (len(facets), len(PANES))
    for i, found in facets.items():
        ua, ub, day, night = found.pop('rest')
        a, b = min(found.values(), key=lambda x: x[0])[1], max(found.values(), key=lambda x: x[0])[1]
        facets[i] = (a, b, float(np.linalg.norm(b - a)), ua, ub, day, night)
    walls = []
    for i, panes in PANES.items():
        a, b, length = facets[i][:3]
        along = (b - a) / length
        out_normal = np.array((along[1], -along[0], 0))
        quad(walls, 0, length, 0, SILL, facets[i], out_normal)
        quad(walls, 0, length, HEAD, WALL_TOP, facets[i], out_normal)
        for u0, u1 in pieces(length, panes):
            quad(walls, u0, u1, SILL, HEAD, facets[i], out_normal)
    gone = ('black32', 'des_door2', 'alleydoor3')
    steel_day, steel_night = np.array((100, 96, 90, 255), np.uint8), np.array((55, 55, 65, 255), np.uint8)
    door_day = shell.day[next(shell.t[f][0] for f in range(len(shell.t)) if shell.texture(f) == 'des_door2')]
    door_night = shell.night[next(shell.t[f][0] for f in range(len(shell.t)) if shell.texture(f) == 'des_door2')]
    keep = [f for f in range(len(shell.t)) if shell.texture(f) not in gone + ('des_dinerwall',)]
    keep_materials = shell.materials
    cut_shell = shell.keep(keep)
    # keep() drops materials without faces, and the new walls need them again.
    missing = [m for m in keep_materials if m['texture'] not in [n['texture'] for n in cut_shell.materials]]
    cut_shell.materials = cut_shell.materials + missing
    shell = cut.part(cut_shell, (BACK_HOLE[0], 8.3, F - 0.01), (BACK_HOLE[1], 9.3, BACK_HOLE[2]))
    shell = add_faces(shell, walls, 'des_dinerwall')

    def flat(x0, x1, z0, z1, y, u, v, day, night):
        points = np.array([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], float)
        normal = np.array((0, -1.0 if y < 0 else 1.0, 0))
        if np.cross(points[1] - points[0], points[2] - points[0]) @ normal < 0:
            points = points[::-1]
        return points, np.tile((u, v), (4, 1)) + np.array([(0, 0), (0.02, 0), (0.02, 0.02), (0, 0.02)]), normal, day, night

    # The frame around the front door, from the frame of the painted door.
    frame = [flat(x0, x1, z0, z1, -1.68, 0.015, 0.5, door_day, door_night)
             for x0, x1, z0, z1 in ((-0.75, FRONT_HOLE[0], 0, WALL_TOP), (FRONT_HOLE[1], 0.75, 0, WALL_TOP),
                                    (FRONT_HOLE[0], FRONT_HOLE[1], FRONT_HOLE[2], WALL_TOP))]
    shell = add_faces(shell, frame, 'des_door2')
    # The steel around the two back doors, where the painted double door was.
    steel = [flat(x0, x1, z0, z1, 8.89, 0.2, 0.25, steel_day, steel_night)
             for x0, x1, z0, z1 in ((-4.15, BACK_HOLE[0], 0, WALL_TOP), (BACK_HOLE[1], -1.34, 0, WALL_TOP),
                                    (BACK_HOLE[0], BACK_HOLE[1], BACK_HOLE[2], WALL_TOP))]
    shell = add_faces(shell, steel, 'alleydoor3')
    used = sorted(set(shell.mat.tolist()))
    shell.mat = np.array([used.index(m) for m in shell.mat])
    shell.materials = [shell.materials[m] for m in used]
    # All of the ground floor leaves the collision of the building. Our room brings its own walls.
    solid = cut.collision(p.building.collision, (-12, -7, 0.01), (12, 10, 3.29))
    solid.name, solid.model = p.building.collision.name, p.building.collision.model
    p.change_building(parts=[ring, shell], collision=solid)


def building_bytes(shell):
    """The model file of the game with our mesh for the building. The ring on the roof, the frames and everything else that the
    animation needs stay as they are. dff.write() would join both meshes into one, and the ring would stand still."""
    raw = assets.files().get('cn2_ringking.dff')
    clump_start, clump_end = next((s, e) for k, s, e, _ in assets.chunks(raw, 0, len(raw)) if k == dff.CLUMP)
    body = b''
    for kind, s, e, _ in assets.chunks(raw, clump_start, clump_end):
        chunk = raw[s - 12:e]
        if kind == dff.GEOMETRIES:
            inside, n = b'', 0
            for k2, s2, e2, _ in assets.chunks(raw, s, e):
                if k2 == dff.GEOMETRY:
                    n += 1
                    inside += dff._write_geometry(shell) if n == 2 else raw[s2 - 12:e2]
                else:
                    inside += raw[s2 - 12:e2]
            chunk = dff._chunk(kind, inside)
        body += chunk
    return dff._chunk(dff.CLUMP, body)


# ------------------------------------------------------------------------------------------------ the shell of the room
class Room:
    """Our walls, floor and furniture: one mesh with its collision."""

    def __init__(self):
        self.set = sets.Set(p, 'room', (0, 0, 0), -90, 0)  # its frame is the frame of the building
        self.m = self.set.mesh
        self.glass = sets.Set(p, 'glass', (0, 0, 0), -90, 0).mesh
        self.glass_quads = []

    def solid(self, points, mesh=None):
        points = np.asarray(points, float)
        (mesh or self.m).collision.add_faces(points, np.array([(0, k, k + 1) for k in range(1, len(points) - 1)]), 0)

    def wall(self, a, b, z0, z1, facing, texture, colour, tile=1.5, solid=False):
        """An upright face from the point a to b (x, y)."""
        points = [(*a, z0), (*b, z0), (*b, z1), (*a, z1)]
        normal = np.array((*facing, 0.0))
        self.m.face(points, normal, texture, colour, tile)
        if solid:
            q = np.array(points, float)
            if np.cross(q[1] - q[0], q[2] - q[0]) @ normal < 0:
                q = q[::-1]
            self.solid(q)

    def box(self, low, high, texture=sets.WHITE, colour=(255, 255, 255), solid=False, **options):
        self.m.box(low, high, texture, colour, solid=solid, **options)


def lerp(a, b, t):
    return a + (b - a) * t


def wainscot_and_wall(r, a, b, facing, holes=(), solid=True, plaster=SAND):
    """The inside of one wall from a to b: tiles up to the sills, a chrome rail and painted plaster. holes: (from, to, z0, z1) in
    metres along the wall."""
    length = np.linalg.norm(b - a)
    cuts = sorted({0.0, float(length), *[c for h in holes for c in h[:2]]})
    for s0, s1 in zip(cuts, cuts[1:]):
        here = [(z0, z1) for h0, h1, z0, z1 in holes if h0 <= s0 + 1e-6 and s1 <= h1 + 1e-6]
        bands = [(F, CEIL)]
        for z0, z1 in here:
            bands = [(lo, hi) for low, high in bands for lo, hi in ((low, min(high, z0)), (max(low, z1), high)) if hi - lo > 0.001]
        p0, p1 = lerp(a, b, s0 / length), lerp(a, b, s1 / length)
        for low, high in bands:
            if low < SILL - 0.04:
                r.wall(p0, p1, low, min(high, SILL - 0.04), facing, 'mp_gs_kitchwall', CORAL, 1.0, solid)
            if low < SILL and high > SILL - 0.04:
                r.wall(p0, p1, max(low, SILL - 0.04), min(high, SILL), facing, sets.STEEL, (255, 255, 255), 0.5, solid)
            # Painted plaster with a coral stripe above the windows.
            for z0, z1, colour in ((SILL, 2.42, plaster), (2.42, 2.5, CORAL), (2.5, CEIL, plaster)):
                if min(high, z1) - max(low, z0) > 0.001:
                    r.wall(p0, p1, max(low, z0), min(high, z1), facing, sets.WHITE, colour, 1.5, solid)


def walls(r):
    skip = {find_edge((-0.75, -1.68)), find_edge((10.44, 8.89))}  # the door wall and the back wall, see below
    for i in range(len(OUTLINE)):
        if i in skip:
            continue
        a, b, ia, ib, length = edge(i)
        along = (b - a) / length
        inward = np.array((-along[1], along[0]))
        panes = PANES.get(i, [])
        inner = np.linalg.norm(ib - ia)
        scale = inner / length
        wainscot_and_wall(r, ia, ib, inward, [(s0 * scale, s1 * scale, SILL, HEAD) for s0, s1 in panes])
        # The collision of the outer side, for people on the street.
        r.solid([(*b, 0), (*a, 0), (*a, CEIL), (*b, CEIL)])
        for k, (s0, s1) in enumerate(panes):
            o0, o1 = lerp(a, b, s0 / length), lerp(a, b, s1 / length)
            i0, i1 = lerp(ia, ib, s0 / length), lerp(ia, ib, s1 / length)
            # The sill board, the head and the two sides of the window.
            r.m.face([(*o0, SILL), (*o1, SILL), (*i1, SILL), (*i0, SILL)], (0, 0, 1), sets.WHITE, (236, 232, 222))
            r.m.face([(*o0, HEAD), (*o1, HEAD), (*i1, HEAD), (*i0, HEAD)], (0, 0, -1), sets.WHITE, (236, 232, 222))
            for s, o, q, towards in ((s0, o0, i0, along), (s1, o1, i1, -along)):
                joined = (s < 0.001 or s > length - 0.001)  # the curved corner goes on here
                if not joined:
                    r.m.face([(*o, SILL), (*q, SILL), (*q, HEAD), (*o, HEAD)], (*towards, 0), sets.WHITE, (236, 232, 222))
            g0, g1 = lerp(o0, i0, 0.5), lerp(o1, i1, 0.5)
            r.glass_quads.append([(*g0, SILL), (*g1, SILL), (*g1, HEAD), (*g0, HEAD)])
            origin = np.array((*a, 0.0))
            frame = np.array(((*along, 0), (*inward, 0), (0, 0, 1)))
            p.openings.append({'low': (s0, 0.0, SILL), 'high': (s1, WALL, HEAD), 'axis': 1, 'rows': frame @ p.building.rows,
                               'origin': p.world(origin)[0]})

    # The wall of the front door, in the recess.
    i = find_edge((-0.75, -1.68))
    ia, ib = INNER[i], INNER[i + 1]
    wainscot_and_wall(r, ia, ib, np.array((0, 1.0)),
                      [(FRONT_HOLE[0] - ia[0], FRONT_HOLE[1] - ia[0], F, FRONT_HOLE[2])])
    y = ia[1]
    for x0, x1, z0, z1 in ((-0.75, FRONT_HOLE[0], 0, CEIL), (FRONT_HOLE[1], 0.75, 0, CEIL), (FRONT_HOLE[0], FRONT_HOLE[1], FRONT_HOLE[2], CEIL)):
        r.solid([(x1, -1.68, z0), (x0, -1.68, z0), (x0, -1.68, z1), (x1, -1.68, z1)])
    reveal(r, FRONT_HOLE, -1.68, y)

    # The back wall.
    left, right = INNER[0], INNER[-1]
    wainscot_and_wall(r, right, left, np.array((0, -1.0)),
                      [(right[0] - BACK_HOLE[1], right[0] - BACK_HOLE[0], F, BACK_HOLE[2])])
    for x0, x1, z0 in ((-10.57, BACK_HOLE[0], 0), (BACK_HOLE[1], 10.44, 0), (BACK_HOLE[0], BACK_HOLE[1], BACK_HOLE[2])):
        r.solid([(x0, 8.89, z0), (x1, 8.89, z0), (x1, 8.89, CEIL), (x0, 8.89, CEIL)])
    reveal(r, BACK_HOLE, BACK_IN, 8.89)


def reveal(r, hole, y0, y1):
    """The sides and the top of a doorway through a wall."""
    x0, x1, high = hole
    for x, towards in ((x0, 1), (x1, -1)):
        r.m.face([(x, y0, F), (x, y1, F), (x, y1, high), (x, y0, high)], (towards, 0, 0), sets.STEEL, (200, 200, 200))
    r.m.face([(x0, y0, high), (x1, y0, high), (x1, y1, high), (x0, y1, high)], (0, 0, -1), sets.STEEL, (200, 200, 200))
    r.m.face([(x0, y0, F), (x1, y0, F), (x1, y1, F), (x0, y1, F)], (0, 0, 1), sets.STEEL, (150, 150, 150))
    r.solid([(x0, y0, F), (x1, y0, F), (x1, y1, F), (x0, y1, F)])


def floor_and_ceiling(r):
    """In rectangles of up to 4 m, so that the light of the game is even, and triangles at the round corners."""
    corner = lambda x: INNER[find_edge(x)]
    front = corner((-8.77, -3.49))[1]
    shapes = []
    for x0, x1, y0, y1 in ((INNER[0][0], INNER[find_edge((-0.75, -3.49))][0], -1.56, BACK_IN),
                           (INNER[find_edge((0.75, -3.49))][0], INNER[-1][0], -1.56, BACK_IN),
                           (INNER[find_edge((-0.75, -3.49))][0], INNER[find_edge((0.75, -3.49))][0], -1.56, BACK_IN),
                           (corner((-8.77, -3.49))[0], INNER[find_edge((-0.75, -3.49))][0], front, -1.56),
                           (INNER[find_edge((0.75, -3.49))][0], corner((8.64, -3.49))[0], front, -1.56)):
        nx, ny = max(1, math.ceil((x1 - x0) / 4)), max(1, math.ceil((y1 - y0) / 4))
        for i in range(nx):
            for j in range(ny):
                a, b = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx
                c, d = y0 + (y1 - y0) * j / ny, y0 + (y1 - y0) * (j + 1) / ny
                shapes.append([(a, c), (b, c), (b, d), (a, d)])
    west = [corner(q) for q in ((-10.57, -1.70), (-10.22, -2.55), (-9.62, -3.14), (-8.77, -3.49))]
    east = [corner(q) for q in ((8.64, -3.49), (9.49, -3.14), (10.09, -2.55), (10.44, -1.70))]
    shapes.append([tuple(q) for q in west] + [(west[-1][0], -1.56), (west[0][0], -1.56)])
    shapes.append([tuple(q) for q in east] + [(east[-1][0], -1.56), (east[0][0], -1.56)])
    for shape in shapes:
        floor = [(x, y, F) for x, y in shape]
        r.m.face(floor, (0, 0, 1), 'kr_floor', tile=TILE, light=floor_light)
        q = np.array(floor)
        if np.cross(q[1] - q[0], q[2] - q[0])[2] < 0:
            q = q[::-1]
        r.solid(q)
        ceiling = [(x, y, CEIL) for x, y in shape]
        r.m.face(ceiling, (0, 0, -1), 'kr_ceiling', tile=2.4, light=0.92)
    for name, (low, high, _) in DUST.items():
        r.m.face([(low[0], low[1], F + 0.004), (high[0], low[1], F + 0.004), (high[0], high[1], F + 0.004), (low[0], high[1], F + 0.004)],
                 (0, 0, 1), name, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=floor_light)


def divider(r):
    """The wall between the shop and the kitchen, with the hatch and the door, and the two end walls of the kitchen."""
    y0, y1 = DIVIDER
    x0, x1 = INNER[0][0], INNER[-1][0]
    holes = lambda a: [(HATCH[0], HATCH[1], HATCH[2], HATCH[3]), (KITCHEN_DOOR[0], KITCHEN_DOOR[1], F, KITCHEN_DOOR[2])]
    for y, towards in ((y0, -1.0), (y1, 1.0)):
        if towards < 0:
            a, b = np.array((x0, y)), np.array((x1, y))
            wainscot_and_wall(r, a, b, np.array((0, towards)), [(h0 - x0, h1 - x0, z0, z1) for h0, h1, z0, z1 in holes(0)], plaster=BACKWALL)
        else:
            a, b = np.array((x1, y)), np.array((x0, y))
            wainscot_and_wall(r, a, b, np.array((0, towards)), [(x1 - h1, x1 - h0, z0, z1) for h0, h1, z0, z1 in holes(0)])
    for h0, h1, z0, z1 in (HATCH, (KITCHEN_DOOR[0], KITCHEN_DOOR[1], F, KITCHEN_DOOR[2])):
        for x, towards in ((h0, 1), (h1, -1)):
            r.m.face([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], (towards, 0, 0), sets.WHITE, CREAM)
        r.m.face([(h0, y0, z1), (h1, y0, z1), (h1, y1, z1), (h0, y1, z1)], (0, 0, -1), sets.WHITE, CREAM)
    r.box((HATCH[0] - 0.05, y0 - 0.1, HATCH[2] - 0.05), (HATCH[1] + 0.05, y1 + 0.1, HATCH[2]), sets.STEEL)
    for x, towards in zip(KITCHEN, (1, -1)):
        # The other side of the wall, towards the closed end of the building, so that no side of it is missing.
        r.wall((x, y1), (x, BACK_IN), F, CEIL, (-float(towards), 0), sets.WHITE, SAND)
        wainscot_and_wall(r, np.array((x, y1 if towards > 0 else BACK_IN)), np.array((x, BACK_IN if towards > 0 else y1)),
                          np.array((float(towards), 0)))


# ------------------------------------------------------------------------------------------------ furniture
# picture, tint
ICING = (('glazed', (255, 255, 255)), ('sugar', (255, 160, 178)), ('chocolate', (255, 255, 255)), ('sugar', (255, 255, 255)),
         ('sugar', (255, 228, 120)))


def doughnut(mesh, at, kind, size=0.068, sides=7, tilt=0):
    """A ring that lies flat, with a raised middle and a real hole. The picture of the game lies on it as seen from above."""
    picture, tint = ICING[kind % len(ICING)]
    centre = np.asarray(at, float)
    # From the hole outwards: the radius, the height and the radius in the picture.
    rings = ((0.3 * size, 0.008, 0.11), (0.66 * size, 0.036, 0.29), (size, 0.004, 0.47))
    turn = math.radians(tilt)  # tilt raises the far side (+y), so that people who stand before it see the ring
    lean_back = np.array(((1, 0, 0), (0, math.cos(turn), -math.sin(turn)), (0, math.sin(turn), math.cos(turn))))
    spokes = []
    for a in np.arange(sides + 1) * 2 * math.pi / sides:
        x, y = math.cos(a), math.sin(a)
        spokes.append([(centre + lean_back @ (radius * x, radius * y, high), (0.5 + u * x, 0.5 - u * y)) for radius, high, u in rings])
    for i, (one, two) in enumerate(zip(spokes, spokes[1:])):
        middle = (i + 0.5) * 2 * math.pi / sides
        out = np.array((math.cos(middle), math.sin(middle), 0))
        for k, lean in ((0, -0.7), (1, 0.7)):  # the slope to the hole and the slope to the rim
            corners = [one[k], one[k + 1], two[k + 1], two[k]]
            mesh.face([q for q, _ in corners], lean_back @ (out * lean + (0, 0, 1)), 'kr_' + picture, tint, uv=[t for _, t in corners], light=1.12)


def counter(r):
    x0, x1, y0, y1 = COUNTER
    r.box((x0, y0 + 0.06, 0.12), (x1, y1 - 0.34, TOP - 0.05), sets.WOOD, (235, 215, 185))
    r.box((x0 + 0.03, y0 + 0.1, F), (x1 - 0.03, y1 - 0.36, 0.12), sets.STEEL, (90, 90, 95))
    # Coral panels with chrome strips on the side of the guests.
    for k in range(9):
        a = x0 + k * (x1 - x0) / 9
        r.box((a + 0.05, y0 + 0.035, 0.2), (a + (x1 - x0) / 9 - 0.05, y0 + 0.06, TOP - 0.18), sets.LEATHER, CORAL, skip='Y', fit=True)
    for z in (0.14, TOP - 0.13):
        r.box((x0, y0 + 0.02, z), (x1, y0 + 0.06, z + 0.04), sets.STEEL, skip='Y')
    r.box((x0 - 0.04, y0, TOP - 0.05), (x1 + 0.04, y1, TOP), sets.WHITE, (222, 208, 176))
    r.box((x0 - 0.045, y0 - 0.012, TOP - 0.052), (x1 + 0.045, y0, TOP + 0.004), sets.STEEL, skip='Y')
    r.m.solid((x0 - 0.04, y0, F), (x1 + 0.04, y1, TOP))
    r.set.occupies((x0, y0, 0), (x1, y1, TOP))
    r.set.game(2369, VENDOR[0] + 0.85, y1 - 0.22, TOP)  # the keys of the till are towards the vendor
    # Sugar, cups and plates for the guests at the counter.
    for x in (-2.6, -1.0):
        sugar_and_sauce(r, x, y0 + 0.2, TOP)
        cup(r, x + 0.35, y0 + 0.16, TOP)
    plate(r, -1.85, y0 + 0.22, 2, TOP)
    # The glass case.
    a, b = 1.2, 3.4
    for x in (a, b - 0.025, (a + b) / 2):
        for y in (y0 + 0.07, y1 - 0.09):
            r.box((x, y, TOP), (x + 0.025, y + 0.025, TOP + 0.52), sets.STEEL, skip='z')
    r.box((a - 0.01, y0 + 0.06, TOP + 0.52), (b + 0.01, y1 - 0.05, TOP + 0.55), sets.STEEL)
    r.m.solid((a, y0 + 0.06, TOP), (b, y1 - 0.05, TOP + 0.55))
    rng = np.random.default_rng(5)
    for level, z in enumerate((TOP + 0.012, TOP + 0.27)):
        r.box((a + 0.03, y0 + 0.1, z - 0.008), (b - 0.03, y1 - 0.1, z), sets.WHITE, (205, 205, 200))
        for tray in range(2):
            for k in range(5 - level):
                x = a + 0.17 + tray * 1.1 + k * 0.19 + level * 0.06
                doughnut(r.m, (x, y0 + 0.2 + 0.03 * rng.random(), z), level * 2 + tray)
    r.glass_quads.append([(a, y0 + 0.07, TOP), (b, y0 + 0.07, TOP), (b, y0 + 0.07, TOP + 0.52), (a, y0 + 0.07, TOP + 0.52)])
    for x in (a, b):
        r.glass_quads.append([(x, y0 + 0.07, TOP), (x, y1 - 0.07, TOP), (x, y1 - 0.07, TOP + 0.52), (x, y0 + 0.07, TOP + 0.52)])


def back_bar(r):
    """The low cupboard behind the vendor with the coffee, and the racks and the menu above it."""
    y = DIVIDER[0]
    x0, x1 = -3.3, 3.8
    r.box((x0, y - 0.42, F), (x1, y, 0.9), sets.WOOD, (215, 195, 165))
    for k in range(10):
        a = x0 + k * 0.71
        r.box((a + 0.04, y - 0.435, 0.1), (a + 0.67, y - 0.42, 0.8), sets.WOOD, (245, 228, 196), skip='Y')
        r.box((a + 0.3, y - 0.45, 0.68), (a + 0.42, y - 0.435, 0.7), sets.STEEL, skip='Y')
    r.box((x0 - 0.02, y - 0.46, 0.9), (x1 + 0.02, y, 0.94), sets.STEEL)
    r.m.solid((x0, y - 0.46, F), (x1, y, 0.94))
    r.set.occupies((x0, y - 0.46, 0), (x1, y, 0.94))
    for x in (-1.55, -1.05):
        r.set.game(2500, x, y - 0.22, 0.94, spin=0)
    rng = np.random.default_rng(9)
    for k, x in enumerate((-0.55, -0.4, -0.25, 0.75, 0.9)):
        r.m.rod((x, y - 0.25, 0.94), (x, y - 0.25, 1.05 + 0.02 * (k % 2)), 0.045, sets.WHITE, (240, 238, 228), sides=6)
    r.box((3.0, y - 0.36, 0.94), (3.55, y - 0.08, 1.02), sets.WHITE, (230, 120, 150))  # a stack of pink boxes
    r.box((3.02, y - 0.34, 1.02), (3.52, y - 0.1, 1.1), sets.WHITE, (240, 135, 165))
    r.box((3.0, y - 0.36, 1.1), (3.55, y - 0.08, 1.18), sets.WHITE, (228, 115, 145))
    radio(r, (-2.55, y - 0.3, 0.94))
    # Slanted wire racks with doughnuts, left of the hatch: the back rail is higher than the front rail.
    for z in (1.34, 1.66, 1.98):
        for dy, up in ((-0.21, 0.0), (-0.03, 0.105)):
            r.box((-3.2, y + dy, z + up - 0.012), (-1.45, y + dy + 0.014, z + up), sets.STEEL)
        for x in (-3.2, -1.46):
            r.m.rod((x + 0.006, y - 0.2, z - 0.006), (x + 0.006, y - 0.02, z + 0.1), 0.007, sets.STEEL, sides=4)
            r.box((x, y - 0.03, z + 0.093), (x + 0.012, y, z + 0.105), sets.STEEL)
        for k in range(7):
            if (z > 1.9 and k in (2, 3, 6)) or (1.5 < z < 1.9 and k == 5):
                continue  # sold already
            doughnut(r.m, (-3.06 + k * 0.25, y - 0.115, z + 0.047), k // 2 + int(z * 3), 0.078, tilt=38)
    # The menu above the counter.
    r.box((-1.2, y - 0.03, 1.52), (1.08, y, 2.4), sets.WOOD, (150, 110, 80))
    r.m.face([(-1.16, y - 0.033, 1.56), (1.04, y - 0.033, 1.56), (1.04, y - 0.033, 2.36), (-1.16, y - 0.033, 2.36)], (0, -1, 0),
             'kr_menu', fit=True)
    card(r, 'kr_letters', (0.0, y - 0.002, 2.72), (0, -1), 6.4, 0.4)
    card(r, 'kr_note', (3.62, y - 0.006, 1.55), (0, -1), 0.3, 0.235, tilt=4)


def card(r, texture, at, facing, width, height, tilt=0, frame=None):
    """A sign or picture flat on a wall. at: its middle, on the face of the wall."""
    n = np.array((facing[0], facing[1], 0.0))
    across = np.cross((0, 0, 1), n)
    a = math.radians(tilt)
    right = across * math.cos(a) + np.array((0, 0, 1)) * math.sin(a)
    up = np.array((0, 0, 1)) * math.cos(a) - across * math.sin(a)
    at = np.array(at, float)
    corners = lambda w, h, out: [at + n * out + right * x * w / 2 + up * z * h / 2 for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    if frame:
        r.m.face(corners(width + 0.08, height + 0.08, 0.008), n, sets.WOOD, frame)
    r.m.face(corners(width, height, 0.014), n, texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])


def radio(r, at):
    """A small kitchen radio with its loudspeaker, its dial and its aerial."""
    x, y, z = at
    r.box((x - 0.19, y - 0.08, z), (x + 0.19, y + 0.08, z + 0.22), sets.WOOD, (165, 105, 70))
    r.box((x - 0.17, y - 0.086, z + 0.025), (x + 0.02, y - 0.08, z + 0.195), sets.STEEL, (95, 90, 85), skip='Y')
    for k in range(6):
        r.box((x - 0.165, y - 0.09, z + 0.04 + k * 0.026), (x + 0.015, y - 0.086, z + 0.05 + k * 0.026), sets.STEEL, skip='Y')
    r.box((x + 0.045, y - 0.086, z + 0.11), (x + 0.175, y - 0.08, z + 0.185), sets.WHITE, (240, 220, 160), skip='Y')
    r.box((x + 0.1, y - 0.089, z + 0.11), (x + 0.106, y - 0.086, z + 0.185), sets.WHITE, (190, 50, 40), skip='Y')
    for k in (0.07, 0.15):
        r.m.rod((x + k, y - 0.08, z + 0.055), (x + k, y - 0.11, z + 0.055), 0.022, sets.STEEL, (60, 60, 60), sides=8)
    r.m.rod((x - 0.15, y + 0.05, z + 0.22), (x + 0.12, y + 0.05, z + 0.55), 0.006, sets.STEEL, sides=5)


def stool(r, x, y):
    seat = 0.74
    r.m.rod((x, y, F), (x, y, 0.05), 0.19, sides=8)
    r.m.rod((x, y, 0.05), (x, y, seat - 0.07), 0.035, sides=8, caps=False)
    r.m.rod((x, y, seat - 0.07), (x, y, seat - 0.045), 0.175, sides=10)
    r.m.rod((x, y, seat - 0.045), (x, y, seat), 0.165, sets.LEATHER, CORAL, sides=10)
    r.m.solid((x - 0.17, y - 0.17, F), (x + 0.17, y + 0.17, seat))


def bench(r, x, side, y0, y1, double):
    """A booth bench. Its back is at x, the seat on the side `side` (+1 or -1). The back is thinner than a mullion of the windows."""
    back = (x - 0.05, x + 0.05) if double else tuple(sorted((x, x + side * 0.09)))
    if side > 0 or not double:
        r.box((back[0], y0, 0.3), (back[1], y1, 1.08), sets.LEATHER, CORAL, fit=True)
        r.box((back[0] - 0.006, y0 - 0.006, 1.08), (back[1] + 0.006, y1 + 0.006, 1.11), sets.STEEL)
        r.box((back[0], y0, F), (back[1], y1, 0.3), sets.WOOD, (120, 90, 70))
        r.m.solid((back[0], y0, F), (back[1], y1, 1.1))
    edge_ = x + side * (0.05 if double else 0.09)
    a, b = sorted((edge_, edge_ + side * 0.45))
    r.box((a, y0 + 0.04, F), (b, y1 - 0.04, 0.34), sets.WOOD, (120, 90, 70))
    r.box((a, y0, 0.34), (b, y1, 0.47), sets.LEATHER, CORAL, fit=True)
    r.m.solid((a, y0, F), (b, y1, 0.47))


def table(r, x, y, wide, deep):
    r.m.rod((x, y, F), (x, y, 0.04), 0.22, sides=8)
    r.m.rod((x, y, 0.04), (x, y, 0.72), 0.045, sides=8, caps=False)
    r.box((x - wide / 2, y - deep / 2, 0.72), (x + wide / 2, y + deep / 2, 0.76), sets.WHITE, (232, 220, 190))
    for x0, x1, y0, y1 in ((-wide / 2 - 0.012, wide / 2 + 0.012, -deep / 2 - 0.012, -deep / 2), (-wide / 2 - 0.012, wide / 2 + 0.012, deep / 2, deep / 2 + 0.012),
                           (-wide / 2 - 0.012, -wide / 2, -deep / 2, deep / 2), (wide / 2, wide / 2 + 0.012, -deep / 2, deep / 2)):
        r.box((x + x0, y + y0, 0.715), (x + x1, y + y1, 0.765), sets.STEEL)
    r.m.solid((x - wide / 2, y - deep / 2, F), (x + wide / 2, y + deep / 2, 0.76))
    r.m.solid((x - 0.1, y - 0.1, F), (x + 0.1, y + 0.1, 0.72))


def sugar_and_sauce(r, x, y, z=0.76):
    r.m.rod((x, y, z), (x, y, z + 0.11), 0.035, sets.WHITE, (238, 238, 232), sides=8)
    r.m.rod((x, y, z + 0.11), (x, y, z + 0.135), 0.037, sets.STEEL, sides=8)
    r.box((x + 0.07, y - 0.05, z), (x + 0.15, y + 0.05, z + 0.11), sets.STEEL)


def cup(r, x, y, z=0.76, colour=(236, 232, 220)):
    """A white mug of coffee with its handle."""
    r.m.rod((x, y, z), (x, y, z + 0.095), 0.04, sets.WHITE, colour, sides=9, caps=False)
    r.m.face([(x + 0.0398 * math.cos(a), y + 0.0398 * math.sin(a), z + 0.0945) for a in np.arange(9) * 2 * math.pi / 9], (0, 0, 1), sets.STEEL, (70, 42, 25))      # coffee to the rim
    for (a, low), (b, high) in (((0.038, 0.078), (0.065, 0.072)), ((0.065, 0.072), (0.065, 0.035)), ((0.065, 0.035), (0.038, 0.026))):
        r.m.rod((x + a, y, z + low), (x + b, y, z + high), 0.007, sets.WHITE, colour, sides=4, caps=False)


def plate(r, x, y, number=2, z=0.76):
    r.m.rod((x, y, z), (x, y, z + 0.012), 0.12, sets.WHITE, (240, 240, 235), sides=8)
    for k in range(number):
        doughnut(r.m, (x - 0.065 + 0.13 * k if number > 1 else x, y, z + 0.012), k + int(x * 7), 0.06, 6)


FRONT_IN = INNER[find_edge((-8.77, -3.49))][1]
# The backs of the booths stand at the mullions and the posts of the front windows.
BOOTHS = ((-8.71, -6.33, -3.89, -1.45), (1.48, 3.85, 6.24, 8.6))


def booths(r):
    y0, y1 = FRONT_IN, FRONT_IN + 1.5
    rng = np.random.default_rng(21)
    for side, row in enumerate(BOOTHS):
        for k, (a, b) in enumerate(zip(row, row[1:])):
            bench(r, a, 1, y0, y1, 0 < k)
            bench(r, b, -1, y0, y1, k < len(row) - 2)
            x, y = (a + b) / 2, y0 + 0.78
            table(r, x, y, 0.72, 1.2)
            r.set.occupies((a, y0, 0), (b, y1, 1.1))
            sugar_and_sauce(r, x - 0.1, y0 + 0.3)
            if rng.random() < 0.75 or (side, k) == (0, 1):
                plate(r, x + 0.08, y + 0.25, 1 + k % 2)
                cup(r, x - 0.2, y + 0.3)


def chair(r, x, y, towards):
    """A cafe chair of bent steel. towards: the direction in which the person on it looks, as a unit step along x or y."""
    fx, fy = towards
    for dx in (-0.17, 0.17):
        for dy in (-0.17, 0.17):
            r.box((x + dx - 0.014, y + dy - 0.014, F), (x + dx + 0.014, y + dy + 0.014, 0.44), sets.STEEL, skip='zZ')
    r.box((x - 0.2, y - 0.2, 0.44), (x + 0.2, y + 0.2, 0.48), sets.LEATHER, TEAL, fit=True)
    bx, by = x - fx * 0.19, y - fy * 0.19
    wide, thin = (0.19, 0.015) if fy else (0.015, 0.19)
    for side in (-1, 1):
        px, py = bx + side * 0.17 * abs(fy), by + side * 0.17 * abs(fx)
        r.box((px - 0.014, py - 0.014, 0.44), (px + 0.014, py + 0.014, 0.86), sets.STEEL, skip='z')
    r.box((bx - wide, by - thin, 0.66), (bx + wide, by + thin, 0.88), sets.LEATHER, TEAL, fit=True)
    r.m.solid((x - 0.2, y - 0.2, F), (x + 0.2, y + 0.2, 0.48))
    r.m.solid((bx - wide, by - thin, 0.48), (bx + wide, by + thin, 0.88))


# Tables for two, each with a chair west and east of it. They stand near the booths and near the counter.
SMALL_TABLES = ((-7.9, -0.45), (-4.8, -0.45), (5.1, -0.45), (8.0, -0.45), (8.0, 1.75))
LONG_TABLE = (-6.6, 3.95)  # the table of the drivers, with three chairs on each long side


def tables(r):
    for k, (x, y) in enumerate(SMALL_TABLES):
        table(r, x, y, 0.75, 0.75)
        chair(r, x - 0.6, y, (1, 0))
        chair(r, x + 0.6, y, (-1, 0))
        sugar_and_sauce(r, x - 0.1, y + 0.2)
        if k % 2 == 0:
            plate(r, x + 0.12, y - 0.12, 1)
        r.set.occupies((x - 0.84, y - 0.4, 0), (x + 0.84, y + 0.4, 0.9))
    x, y = LONG_TABLE
    table(r, x, y, 2.3, 0.9)
    for dx in (-0.75, 0.0, 0.75):
        chair(r, x + dx, y - 0.68, (0, 1))
        chair(r, x + dx, y + 0.68, (0, -1))
    sugar_and_sauce(r, x - 0.15, y)
    for dx, dy, number in ((-0.75, -0.2, 2), (0.75, 0.2, 1), (0.6, -0.2, 1)):
        plate(r, x + dx, y + dy, number)
        cup(r, x + dx - 0.25, y + dy)
    r.set.occupies((x - 1.15, y - 0.9, 0), (x + 1.15, y + 0.9, 0.9))


def high_table(r, x, y):
    """A round table to stand at, with two tall stools."""
    r.m.rod((x, y, F), (x, y, 0.05), 0.26, sides=10)
    r.m.rod((x, y, 0.05), (x, y, 1.08), 0.045, sides=8, caps=False)
    r.m.rod((x, y, 1.08), (x, y, 1.11), 0.4, sets.STEEL, sides=12)
    r.m.rod((x, y, 1.11), (x, y, 1.125), 0.385, sets.WHITE, (232, 220, 190), sides=12)
    r.m.solid((x - 0.28, y - 0.28, F), (x + 0.28, y + 0.28, 1.12))
    for dx in (-0.62, 0.62):
        stool(r, x + dx, y)
    plate(r, x - 0.15, y + 0.08, 2, 1.125)
    cup(r, x + 0.2, y - 0.1, 1.125)
    r.set.occupies((x - 0.8, y - 0.4, 0), (x + 0.8, y + 0.4, 1.2))


def coat_rack(r, x, y):
    """A wooden stand with pegs, a driver's jacket and two hats."""
    wood = (130, 90, 62)
    r.m.rod((x, y, F), (x, y, 1.82), 0.032, sets.WOOD, wood, sides=8)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        out = np.array((math.cos(a), math.sin(a), 0))
        r.m.rod(np.array((x, y, 0.22)), np.array((x, y, F)) + out * 0.27, 0.022, sets.WOOD, wood, sides=5)
        r.m.rod(np.array((x, y, 1.66)), np.array((x, y, 1.76)) + out * 0.17, 0.014, sets.WOOD, wood, sides=5)
    # The jacket hangs from a peg: collar, sloping shoulders, a body that widens downwards and two sleeves.
    def cloth(outline, near, far, colour):
        """A flat piece of clothing from its outline of (x, z), between two depths."""
        front = [(x + dx, y + far, z) for dx, z in outline]
        back = [(x + dx, y + near, z) for dx, z in outline]
        middle = np.mean(front + back, axis=0)
        r.m.face(front, (0, 1, 0), sets.LEATHER, colour)
        r.m.face(back, (0, -1, 0), sets.LEATHER, colour)
        for i in range(len(outline)):
            side = [back[i - 1], back[i], front[i], front[i - 1]]
            r.m.face(side, np.mean(side, axis=0) - middle, sets.LEATHER, colour)

    cloth(((-0.17, 0.95), (0.17, 0.95), (0.15, 1.3), (0.19, 1.54), (0.06, 1.66), (-0.06, 1.66), (-0.19, 1.54), (-0.15, 1.3)),
          0.04, 0.13, (84, 108, 134))
    for side in (-1, 1):
        cloth(((side * 0.15, 1.56), (side * 0.22, 1.5), (side * 0.29, 0.98), (side * 0.21, 0.96)), 0.06, 0.115, (68, 90, 116))
    cloth(((-0.07, 1.67), (0.0, 1.5), (0.07, 1.67)), 0.125, 0.14, (206, 190, 160))  # the lining of the collar
    r.box((x - 0.004, y + 0.13, 0.97), (x + 0.004, y + 0.134, 1.5), sets.STEEL, skip='y')  # the zip
    for dx, z, colour in ((0.0, 1.82, (190, 150, 96)), (-0.14, 1.72, (110, 80, 56))):
        r.m.rod((x + dx, y - 0.06, z), (x + dx, y - 0.06, z + 0.02), 0.17, sets.LEATHER, colour, sides=10)
        r.m.rod((x + dx, y - 0.06, z + 0.02), (x + dx, y - 0.06, z + 0.11), 0.09, sets.LEATHER, colour, sides=8, end_radius=0.07)
    r.m.solid((x - 0.27, y - 0.27, F), (x + 0.27, y + 0.27, 1.9))
    r.set.occupies((x - 0.3, y - 0.3, 0), (x + 0.3, y + 0.3, 1.9))


def middle(r):
    high_table(r, 5.7, 3.9)
    coat_rack(r, 1.45, -1.15)
    # Two newspaper stands of the street, moved in beside the door.
    for x in (-1.3, -1.8):
        r.set.game(1288 if x > -1.5 else 1289, x, -1.28, F)
    r.m.solid((-2.05, -1.55, F), (-1.05, -1.0, F + 1.1))
    r.set.occupies((-2.05, -1.55, 0), (-1.05, -1.0, 1.16))
    # The runner from the door to the counter.
    r.m.face([(-0.65, -1.5, F + 0.006), (0.65, -1.5, F + 0.006), (0.65, 3.2, F + 0.006), (-0.65, 3.2, F + 0.006)], (0, 0, 1),
             'kr_mat', uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=floor_light)


def window_bars(r):
    """A ledge under each side window, level with its sill, with stools: the places of the drivers who watch their trucks."""
    for x, side in ((INNER[find_edge((-10.57, 2.40))][0], 1), (INNER[find_edge((10.44, -1.70))][0], -1)):
        a, b = sorted((x, x + side * 0.38))
        r.box((a, -1.5, SILL - 0.05), (b, 2.2, SILL - 0.002), sets.WOOD, (205, 170, 125), solid=True)
        for y in (-1.2, 0.35, 1.9):
            r.box((min(x, x + side * 0.28), y - 0.02, SILL - 0.3), (max(x, x + side * 0.28), y + 0.02, SILL - 0.05), sets.STEEL)
        for y in (-0.85, 0.35, 1.55):
            sx = x + side * 0.62
            r.m.rod((sx, y, F), (sx, y, 0.05), 0.17, sides=10)
            r.m.rod((sx, y, 0.05), (sx, y, 0.46), 0.032, sides=8, caps=False)
            r.m.rod((sx, y, 0.46), (sx, y, 0.52), 0.16, sets.LEATHER, TEAL, sides=12)
            r.m.solid((sx - 0.16, y - 0.16, F), (sx + 0.16, y + 0.16, 0.52))
        plate(r, x + side * 0.2, -0.3 if side > 0 else 1.1, 1, SILL)
        cup(r, x + side * 0.22, 0.75, SILL)


def decoration(r):
    y = DIVIDER[0]
    card(r, 'kr_sign', (-6.7, y, 1.9), (0, -1), 1.6, 1.0, frame=(120, 85, 60))
    card(r, 'kr_photo', (-8.7, y, 1.7), (0, -1), 0.8, 0.6, frame=(90, 65, 45))
    card(r, 'kr_road', (-4.6, y, 1.7), (0, -1), 0.8, 0.6, frame=(90, 65, 45))
    card(r, 'kr_staff', (5.9, y, 2.32), (0, -1), 0.5, 0.19)
    card(r, 'kr_today', (4.6, y, 1.98), (0, -1), 0.72, 0.96, frame=(120, 85, 60))
    card(r, 'kr_clock', (7.0, y, 2.35), (0, -1), 0.46, 0.46)
    card(r, 'kr_sign', (8.6, y, 1.75), (0, -1), 1.3, 0.82, frame=(120, 85, 60))
    card(r, 'kr_town', (INNER[find_edge((-10.57, 8.89))][0], 4.1, 1.75), (1, 0), 1.1, 0.8, frame=(90, 65, 45))
    card(r, 'kr_photo', (INNER[find_edge((10.44, 2.40))][0], 3.40, 1.75), (-1, 0), 0.8, 0.6, frame=(90, 65, 45))
    # A third photograph on the east wall. No two that meet in a corner show the same.
    card(r, 'kr_town', (INNER[find_edge((10.44, 2.40))][0], 2.64, 1.75), (-1, 0), 0.52, 0.39, tilt=-2, frame=(90, 65, 45))
    # Wooden beams under the ceiling.
    for x in (-3.9, 3.9):
        r.box((x - 0.11, -1.56, CEIL - 0.14), (x + 0.11, DIVIDER[0], CEIL), sets.WOOD, (150, 110, 78), skip='Z')
    # A shelf with a hat rack and pegs for the hats of guests.
    west = INNER[find_edge((-10.57, 8.89))][0]
    r.box((west, 2.55, 1.62), (west + 0.03, 3.45, 1.76), sets.WOOD, (150, 110, 80))
    for hy in (2.72, 3.0, 3.28):
        r.m.rod((west + 0.03, hy, 1.69), (west + 0.13, hy, 1.73), 0.016, sets.STEEL, sides=6)
    # Plants that stand the heat.
    r.set.game(2010, -8.9, 5.4, F)
    r.set.game(2011, 9.75, 2.85, F)
    for x, py in ((-8.9, 5.4), (9.75, 2.85)):
        r.m.solid((x - 0.25, py - 0.25, F), (x + 0.25, py + 0.25, 1.0))
    # Two ceiling fans and the lamps.
    for x in (-5.8, 5.8):
        r.set.game(1661, x, 1.0, CEIL - 0.49)
        # The model of the game has only the blades and a thin rod: the motor that holds them is ours.
        r.m.rod((x, 1.0, CEIL - 0.50), (x, 1.0, CEIL - 0.45), 0.13, sets.STEEL, (52, 44, 40), sides=10, end_radius=0.19)
        r.m.rod((x, 1.0, CEIL - 0.45), (x, 1.0, CEIL - 0.27), 0.19, sets.STEEL, (52, 44, 40), sides=10, end_radius=0.12)
        r.m.rod((x, 1.0, CEIL - 0.27), (x, 1.0, CEIL), 0.025, sets.STEEL, (52, 44, 40), sides=6)
    r.set.game(2718, 9.5, y - 0.1, 2.45)
    for x in (-7.4, -2.6, 2.6, 7.4):
        for yy in (-1.0, 3.4):
            r.box((x - 0.55, yy - 0.16, CEIL - 0.07), (x + 0.55, yy + 0.16, CEIL), sets.STEEL, (215, 215, 210), skip='Zz')
            r.m.face([(x - 0.52, yy - 0.13, CEIL - 0.07), (x + 0.52, yy - 0.13, CEIL - 0.07), (x + 0.52, yy + 0.13, CEIL - 0.07),
                      (x - 0.52, yy + 0.13, CEIL - 0.07)], (0, 0, -1), sets.WHITE, (255, 250, 225), light=1.3)


def kitchen_things(r):
    """A steel table for the dough and the fryer, in the middle of the kitchen."""
    y0, y1 = 7.15, 7.75
    r.box((0.0, y0, 0.84), (2.3, y1, 0.9), sets.STEEL)
    for x in (0.02, 2.22):
        for y in (y0 + 0.02, y1 - 0.08):
            r.box((x, y, F), (x + 0.06, y + 0.06, 0.84), sets.STEEL, skip='zZ')
    r.box((0.05, y0 + 0.05, 0.28), (2.25, y1 - 0.05, 0.31), sets.STEEL)
    r.m.solid((0.0, y0, F), (2.3, y1, 0.9))
    r.set.occupies((0, y0, 0), (2.3, y1, 0.9))
    for x0 in (0.12, 0.72):
        r.box((x0, y0 + 0.07, 0.9), (x0 + 0.52, y1 - 0.07, 0.915), sets.STEEL, (150, 150, 155))
        for i in range(2):
            for j in range(2):
                doughnut(r.m, (x0 + 0.14 + 0.24 * i, y0 + 0.2 + 0.2 * j, 0.915), 3 if x0 < 0.5 else 0, 0.068, 6)
    # The fryer with its oil.
    r.box((1.45, y0 + 0.05, 0.9), (2.2, y1 - 0.05, 1.04), sets.STEEL, (190, 190, 195), skip='Z')
    r.m.face([(1.45, y0 + 0.05, 1.035), (2.2, y0 + 0.05, 1.035), (2.2, y1 - 0.05, 1.035), (1.45, y1 - 0.05, 1.035)], (0, 0, 1),
             sets.WHITE, (200, 150, 50))
    for x, yy in ((1.65, 7.35), (1.9, 7.55), (2.02, 7.3)):
        doughnut(r.m, (x, yy, 1.03), 0, 0.068, 6)
    # A mop and a pail, and sacks of flour.
    r.set.game(1778, 7.45, 6.45, F)
    r.m.solid((7.1, 6.3, F), (7.85, 6.6, 1.1))
    for x, z, turn in ((-4.75, F, 10), (-4.2, F, -15), (-4.5, F + 0.4, 80)):
        r.box((x - 0.24, 6.12, z), (x + 0.24, 6.52, z + 0.4), sets.WHITE, (222, 208, 176))
        r.box((x - 0.15, 6.52, z + 0.14), (x + 0.15, 6.525, z + 0.27), sets.WHITE, (176, 90, 70), skip='y')
    r.m.solid((-5.0, 6.1, F), (-3.95, 6.55, 0.82))
    card(r, 'kr_note', (-3.2, DIVIDER[1], 1.6), (0, 1), 0.34, 0.265, tilt=-5)
    # A hood over the fryer.
    r.box((1.35, y0 - 0.05, 2.05), (2.3, y1 + 0.05, 2.3), sets.STEEL, (210, 210, 215))
    r.box((1.65, 7.3, 2.3), (2.0, 7.6, CEIL), sets.STEEL, (190, 190, 195), skip='zZ')


def glass(r):
    for q in r.glass_quads:
        q = np.array(q, float)
        normal = np.cross(q[1] - q[0], q[3] - q[0])
        r.glass.face(q, normal, 'a51_glass', (205, 225, 225), 2.0)


# ------------------------------------------------------------------------------------------------ build
textures()
open_the_building()
r = Room()
for name in ('mp_gs_kitchwall',):
    r.set.texture(name)
walls(r)
floor_and_ceiling(r)
divider(r)
counter(r)
back_bar(r)
for x in (-3.0, -2.2, -1.4):
    stool(r, x, COUNTER[2] - 0.34)
booths(r)
tables(r)
middle(r)
window_bars(r)
decoration(r)
kitchen_things(r)
glass(r)
r.glass.make(glass=True)
r.m.make()
sets.kitchen(p, (5.0, BACK_IN, F), 270, units=('fridge', 'unit', 'sink', 'cooker'), style='steel', wall_shelf=True, things=0, seed=3)
sets.shelves(p, (KITCHEN[0], 7.35, F), 0, units=1, levels=4, goods=('parcels',), seed=4)
sets.drinks_machine(p, (INNER[find_edge((10.44, 2.40))][0], 4.45, F), 180, kinds=('sprunk',), waste_bin=True, seed=2)

p.door('shop', (0.75, FRONT_DOOR_Y, F), degrees=180, limits=(-90, 90))
# The doorway reaches into the recess, so that the checks look at it from the street and not from inside the booths.
p.opening((FRONT_HOLE[0], -2.2, F), (FRONT_HOLE[1], -1.56, FRONT_HOLE[2]))
p.door('steel', (BACK_DOOR_X - 0.945, BACK_DOOR_Y, F), degrees=0, limits=(-90, 90))
p.door('steel', (BACK_DOOR_X + 0.945, BACK_DOOR_Y, F), degrees=180, limits=(-90, 90))
p.opening((BACK_HOLE[0], BACK_IN, F), (BACK_HOLE[1], 8.89, BACK_HOLE[2]))
p.door('kitchen', ((KITCHEN_DOOR[0] + KITCHEN_DOOR[1]) / 2 - 0.475, sum(DIVIDER) / 2, F), degrees=0, limits=(-90, 90))

p.remove_door('FDDONUT', -144.0, 1224.5)
counter_script = donuts.Counter(p, VENDOR, (0, -1), F)


# ------------------------------------------------------------------------------------------------ people and music
def at(x, y, z=F + 1.0):
    q = p.world((x, y, z))[0]
    return '%.2f,%.2f,%.2f' % tuple(q)


def heading(x, y):
    d = p.world((x, y, 0))[0] - p.world((0, 0, 0))[0]
    return round(math.degrees(math.atan2(-d[0], d[1])) % 360)


def booth_seat(side, k, which):
    """The seat of bench `which` (0 west, 1 east) of a booth."""
    a, b = BOOTHS[side][k], BOOTHS[side][k + 1]
    return (a + 0.36 if which == 0 else b - 0.36)


# (model, x, y, height over a standing person, way they look, animation, what they do)
CROWD = [(283, -2.2, COUNTER[2] - 0.36, 0.25, (0, 1), 'INT_OFFICE, OFF_Sit_Drink', "a sheriff's man drinks coffee on the middle stool"),
         (282, -3.75, 3.15, 0.0, (1, 0.2), 'PED, IDLE_chat', 'his partner stands and talks to him'),
         (133, booth_seat(0, 1, 0), FRONT_IN + 0.92, 0.35, (1, 0), 'FOOD, FF_Sit_Eat1', 'a truck driver eats in the second booth on the west side'),
         (161, booth_seat(1, 1, 1), FRONT_IN + 0.92, 0.35, (-1, 0), 'FOOD, FF_Sit_Look', 'a guest looks around in the second booth on the east side'),
         (168, 1.0, 8.2, 0.0, (0, -1), 'INT_SHOP, shop_loop', 'the baker, at the dough table')]
p.ini = counter_script.ini + '''[Indoor.DoughnutsFortCarson]
Box=%s, %s
Out1=%s, %s
Sky=4
Windows=1
''' % (at(-10.57, -3.49, -0.5), at(10.44, 8.89, 3.4), at(-0.75, -3.49, -0.5), at(0.75, -1.68, 3.4))
p.ini += '\n[Crowd.DoughnutsFortCarson]\nCenter=%s\nRadius=45\n' % at(0, 2.0) + ''.join(
    'Ped%d=%d, %s, %d\nPed%dAnim=%s\n' % (i + 1, c[0], at(c[1], c[2], F + 1 + c[3]), heading(*c[4]), i + 1, c[5]) for i, c in enumerate(CROWD))

# Guests from the street. They come from behind the building, which nobody in the room sees, around the west corner and in at the
# front. Node 1 is the corner: from there each exit is one straight walk.
NODES = [(-13.0, -5.0), (0.0, -4.6), (0.0, -2.4), (0.0, 0.2), (-0.4, 2.3), (1.0, 3.0), (-6.45, 2.3), (6.0, 2.3), (-6.45, -0.6),
         (2.3, 0.2), (2.3, 3.0)]
LINKS = '1-2,2-3,3-4,4-5,5-6,5-7,4-10,10-11,11-8,7-9'
SPOTS = [(11, (0, 1)), (7, (0, -1)), (8, (0, -1))]  # before the glass case, and at a free place on each side
EXITS = [(-13.0, 9.6), (-12.9, 8.0)]
p.ini += '''
[Shop.DoughnutsFortCarson]
Center=%s
Radius=40
PickRadius=30
Max=2
Interval=25,55
Outside=1
%s
%s
Links=%s
%s
Pay=6, %d
''' % (at(0, 2.0), '\n'.join('Exit%d=%s' % (i + 1, at(*q, z=1.0)) for i, q in enumerate(EXITS)),
       '\n'.join('Node%d=%s' % (i + 1, at(*q, z=1.0 if i < 2 else F + 1.0)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %d' % (i + 1, n, heading(*d)) for i, (n, d) in enumerate(SPOTS)), heading(0, 1))

RADIO = (-2.55, DIVIDER[0] - 0.39, 1.05)
music.add(p, 'radio', RADIO, 'K-Rose', hours=(6, 20), volume=0.4, reach=14)


# ------------------------------------------------------------------------------------------------ what must work
floor = F + 0.6
p.street = p.world((0.0, -5.0, floor))[0]
p.goals = {name: p.world((*q, floor))[0] for name, q in {
    'inside the door': (0, -0.6), 'at the counter': counter_script.customer[:2], 'the west wing': (-5.8, 2.4), 'the east wing': (6.0, 2.4),
    'the west window bar': (-9.3, 0.9), 'the east window bar': (9.2, 0.9), 'behind the counter': tuple(VENDOR),
    'the kitchen': (3.8, 7.0), 'the alley': (BACK_DOOR_X, 9.6)}.items()}
EYES = [p.world((x, y, F + 1.65))[0] for x, y in ((0, -0.7), (-0.4, 3.0), (-5.0, -0.6), (-9.3, 0.6), (-8.0, 3.8), (-3.0, 2.0),
                                                  (3.5, 2.0), (6.0, -0.6), (9.2, 0.6), (8.0, 3.8), (-1.0, 5.0), (4.6, 4.8),
                                                  (3.8, 7.0), (-2.7, 8.0), (-4.3, 6.6), (7.2, 6.6))]


def save():
    folder = p.save()
    # The kit writes the building as one mesh. Ours keeps the two meshes and the frames of the animated model.
    open(os.path.join(folder, 'cn2_ringking.dff'), 'wb').write(building_bytes(p.building.parts[1]))
    return folder


def look(eye, target, size=(800, 500), fov=75, **kw):
    return scene.picture(kw.pop('things', p.things()), p.world(eye)[0], p.world(target)[0], size, fov, **kw)


def views():
    folder = save()
    look((-7.6, -0.6, 2.35), (1.0, 4.6, 0.8), (1600, 900), 90).save(os.path.join(folder, 'progress.png'))
    shots = [look((0, -13, 2.6), (0, 0, 2.2)), look((-17, -10, 3.0), (-5, 0, 1.6)), look((0, -6.0, 1.7), (0, 0, 1.2)),
             look((-4.0, 14, 2.2), (-2.7, 8.9, 1.2)), look((0, -1.1, 1.7), (0, 5, 1.0), fov=90),
             look((-0.4, 3.1, 1.65), (-0.4, 5.0, 1.45), fov=70), look((2.6, 2.4, 1.6), (1.6, 4.3, 1.1)),
             look((-3.5, 2.2, 1.7), (-7.5, -3.0, 0.7), fov=85), look((5.0, 2.0, 1.7), (9.6, -1.8, 0.8), fov=85),
             look((-4.0, 4.6, 1.8), (-9.8, 0.2, 0.9), fov=85), look((8.0, 1.4, 1.7), (9.6, 5.8, 1.1), fov=85),
             look((-6.0, 1.0, 1.65), (-6.7, 5.9, 1.6)), look((7.6, 6.5, 2.0), (0.5, 8.2, 0.9), fov=90),
             look((-4.9, 6.4, 2.0), (1.0, 8.6, 1.0), fov=90), look((0.5, 2.0, 1.7), (-0.2, -1.6, 1.1), fov=85),
             look((8.0, 4.8, 2.9), (-4.0, -1.0, 0.3), fov=90),
             look((0, 2.0, 27), (0, 2.05, 0), fov=45, cut=p.world((0, 0, 3.0))[0][2]),
             look((0, 2.0, 27), (0, 2.05, 0), fov=45, cut=p.world((0, 0, 1.3))[0][2], collision=True),
             # What the two cameras of the shop script show.
             *(look(eye, target, fov=70) for eye, target in counter_script.cameras)]
    sheet = Image.new('RGB', (1600, 500 * len(shots) // 2))
    for i, v in enumerate(shots):
        sheet.paste(v, (800 * (i % 2), 500 * (i // 2)))
    sheet.save(os.path.join(folder, 'views.png'))
    # By night the game shows the night colours of the models.
    dark = [at_night(t) for t in p.things()]
    night = Image.new('RGB', (1600, 1000))
    for i, (eye, to) in enumerate((((-6, -16, 3.0), (-1, 0, 1.5)), ((17, -11, 2.4), (5, 0, 1.4)), ((0, -1.1, 1.7), (0, 5, 1.0)),
                                  ((-7.6, -0.6, 2.35), (1.0, 4.6, 0.8)))):
        night.paste(look(eye, to, things=dark, fov=80), (800 * (i % 2), 500 * (i // 2)))
    night.save(os.path.join(folder, 'night.png'))


def at_night(thing):
    other = copy.copy(thing)
    other.parts = [copy.copy(part) for part in thing.parts]
    for part in other.parts:
        if part.night is not None:
            part.day = part.night
    return other


if __name__ == '__main__':
    # The kit reads textures from several threads, which fails when two write the same new one. Read each once before.
    for t in p.things():
        for part in t.parts:
            for m in part.materials:
                if m['texture']:
                    txd.image(t.archive, m['texture'])
    problems = sets.clashes(p) + p.check(EYES)
    print('\n'.join(problems) or 'every check passed')
    print('radio at world %s' % np.round(p.world(RADIO)[0], 2).tolist())
    for model, x, y, up, towards, anim, what in CROWD:
        print('ped %d at %s heading %d, %s: %s' % (model, at(x, y, F + 1 + up), heading(*towards), anim, what))
    print('vendor of the script at %s heading 180, CJ buys at %s heading 0' % (at(*VENDOR), at(*counter_script.customer[:2])))
    views()
    print(save())
