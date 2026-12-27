"""The lighthouse of Bayside, where its keeper lives.

Enterable Hidden Interiors has two teleports here, K_BALI: one at the foot and one on the gallery, which only bring CJ from one to the
other. We remove both and build the stair that they stood for. The tower of the game is 16 m high. From the foot up there are a round
room, a spiral stair along the wall with four small windows, and the lantern room with real glass, the turning lens and the door to
the gallery.

Everything is in the frame of the building, which is not turned: +x is the side of the gallery door, -x the side of the foot door.
Angles are in degrees, counter-clockwise from +x.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import checks
import col
import cut
import dff
import flat
import life
import moving
import pictures
import people
import scene
import stairs
import txd
from place import Place

p = Place('LighthouseBayside', 'lighhouse_sfn', (-2381.4, 2216.0), 19520)
B = p.building
ORIGIN = B.position
rng = np.random.default_rng(1992)


def world(x, y, z):
    return p.world((x, y, z))[0]


# ---------------------------------------------------------------------------------------------------- the measures of the tower
ANGLES = [-180, -151, -122, -92, -62, -31, 0, 31, 62, 92, 122, 151, 180]
# The radius of the corners of the outer wall at four heights, from 0 degrees to 180. Between these heights the wall is straight.
RINGS = {-7.88: (3.88, 3.9, 3.94, 4.0, 4.06, 4.11, 4.12), -4.38: (3.18, 3.2, 3.24, 3.3, 3.36, 3.4, 3.42),
         -1.08: (2.52, 2.54, 2.59, 2.64, 2.7, 2.74, 2.76), 4.44: (2.52, 2.54, 2.59, 2.64, 2.7, 2.74, 2.76)}
THICK = 0.14                        # between the outer face and our inner face
F = -7.815                          # the floor of the round room, a few centimetres above the pier
TOP = 0.0                           # the floor of the lantern room, level with the gallery
SILL, HEAD, ROOF = 0.9, 3.9, 4.42   # the glass of the lantern room, and its ceiling
NOTCH_X, NOTCH_Z = -2.30, -4.38     # the inner face of the wall of the foot door, which stands back in the tower
ENTRY_Y, ENTRY_HIGH = 0.92, F + 2.07
DOOR_X = 2.32                       # the wall of the gallery door
GALLERY_Y, GALLERY_HIGH = 0.445, TOP + 2.07

STEPS = 44
RISE = (TOP - F) / STEPS            # 0.179 m
FIRST = 242.0                       # where the first riser is
LANDING_AT, LANDING = 22, 1.15      # a flat piece after this many steps, this long
RAIL = 1.0
WIDE = 1.07                         # from the rail to the wall at the height of the shoulders
SHOULDER = 1.9


def polar(radius, degrees, z):
    a = math.radians(degrees)
    return np.array((radius * math.cos(a), radius * math.sin(a), z))


def corner(z, i, inset=THICK):
    """The corner i of the ring of the wall at the height z."""
    heights = sorted(RINGS)
    z = min(max(z, heights[0]), heights[-1])
    low, high = next((a, b) for a, b in zip(heights, heights[1:]) if a <= z <= b)
    f = (z - low) / (high - low)
    k = abs(i - 6)
    return RINGS[low][k] + (RINGS[high][k] - RINGS[low][k]) * f - inset


def wall_radius(degrees, z, inset=THICK):
    """How far the inner face of the wall is from the middle of the tower, in this direction and at this height."""
    degrees = (degrees + 180) % 360 - 180
    i = next(i for i in range(12) if ANGLES[i] <= degrees <= ANGLES[i + 1])
    a, b = ANGLES[i], ANGLES[i + 1]
    r1, r2 = corner(z, i, inset), corner(z, i + 1, inset)
    return r1 * r2 * math.sin(math.radians(b - a)) / (r1 * math.sin(math.radians(degrees - a)) + r2 * math.sin(math.radians(b - degrees)))


# ---- faces that are cut into pieces
def clip(polygon, direction, limit):
    """The part of a polygon where direction . point <= limit. polygon: points with their texture points, as (n,5)."""
    out = []
    for a, b in zip(polygon, np.roll(polygon, -1, axis=0)):
        da, db = a[:3] @ direction - limit, b[:3] @ direction - limit
        if da <= 1e-9:
            out.append(a)
        if da * db < -1e-12:
            out.append(a + (b - a) * (da / (da - db)))
    return np.array(out)


def without_window(polygon, across, u0, u1, z0, z1):
    """The pieces of a polygon around a window: from u0 to u1 along the direction `across`, and from z0 to z1."""
    across = np.asarray(across, float)
    up = np.array((0, 0, 1.0))
    pieces = [clip(polygon, across, u0), clip(polygon, -across, -u1)]
    middle = clip(polygon, -across, -u0)
    middle = clip(middle, across, u1) if len(middle) > 2 else middle
    if len(middle) > 2:
        pieces += [clip(middle, up, z0), clip(middle, -up, -z1)]
    return [q for q in pieces if len(q) > 2]


# The small windows of the stair and one of the round room: (direction, bottom). Each is in the middle of one face of the wall.
SMALL = [(15.5, F + 1.05), (-77.0, -5.1), (-15.5, -3.36), (77.0, -1.75)]
SMALL_WIDE, SMALL_HIGH = 0.5, 0.65


def window_of(degrees_from, degrees_to, z_from, z_to):
    """The small window that lies in this face of the wall, as arguments of without_window."""
    for at, z0 in SMALL:
        if degrees_from < at < degrees_to and z_from < z0 < z_to:
            across = np.array((-math.sin(math.radians(at)), math.cos(math.radians(at)), 0))
            return across, -SMALL_WIDE / 2, SMALL_WIDE / 2, z0, z0 + SMALL_HIGH
    return None


# ---------------------------------------------------------------------------------------------------- the textures
def lantern_glass():
    """The glass blocks of the lantern, but each block is clear. The joints stay."""
    picture = Image.fromarray(txd.image(B.archive, 'glassblock_law')).convert('RGBA').resize((256, 256), Image.LANCZOS)
    a = np.array(picture)
    a[..., 3] = 255
    for i in range(4):
        for j in range(6):
            x0, x1 = round(i * 64) + 9, round((i + 1) * 64) - 8
            y0, y1 = round(j * 42.67) + 6, round((j + 1) * 42.67) - 5
            a[y0:y1, x0:x1, 3] = 45
    return Image.fromarray(a, 'RGBA')


def font(size, hand=False):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % ('segoepr' if hand else 'timesbd'), size)


def log_page():
    """The open log book of the keeper."""
    im = Image.new('RGB', (512, 320), (214, 204, 174))
    d = ImageDraw.Draw(im)
    d.line((256, 0, 256, 320), fill=(120, 105, 85), width=5)
    for x in (16, 272):
        for y in range(62, 310, 36):
            d.line((x, y + 28, x + 224, y + 28), fill=(150, 165, 185), width=1)
    d.text((18, 14), 'LOG  -  BAYSIDE LIGHT', fill=(60, 40, 30), font=font(19))
    left = ('3 Nov  wind SW 5', 'lit 17.40', 'out 06.55', '4 Nov  fog', 'horn all night', 'no sleep', '5 Nov  calm')
    right = ('lens wiped', 'oil, 2 cans left', 'tanker passed 3.10', '6 Nov  gale', 'gull got in', 'gull still in', 'gull won')
    for x, lines in ((20, left), (276, right)):
        for k, text in enumerate(lines):
            y = 58 + 36 * k
            assert d.textlength(text, font=font(19, True)) < 215, text
            d.text((x, y), text, fill=(35, 35, 90), font=font(19, True))
    return im


def barometer_dial():
    im = Image.new('RGB', (256, 256), (150, 115, 55))
    d = ImageDraw.Draw(im)
    d.ellipse((6, 6, 249, 249), fill=(225, 218, 196), outline=(90, 65, 30), width=10)
    for k in range(49):
        a = math.radians(225 - k * 270 / 48)
        r = 96 if k % 4 else 88
        d.line((128 + r * math.cos(a), 128 - r * math.sin(a), 128 + 106 * math.cos(a), 128 - 106 * math.sin(a)), fill=(40, 35, 30), width=2)
    for text, x, y in (('STORMY', 68, 150), ('RAIN', 62, 92), ('CHANGE', 128, 52), ('FAIR', 192, 92), ('VERY DRY', 182, 150)):
        w = d.textlength(text, font=font(17))
        d.text((x - w / 2, y - 9), text, fill=(30, 25, 20), font=font(17))
    d.line((128, 128, 82, 78), fill=(20, 20, 20), width=6)
    d.line((128, 128, 170, 92), fill=(160, 120, 40), width=3)
    d.ellipse((116, 116, 140, 140), fill=(120, 90, 40))
    return im


def chart():
    """The sea chart on the wall: the north of the state from the map of the game."""
    im = Image.new('RGB', (512, 512), (222, 212, 180))
    im.paste(pictures.state_map((-3000, 1500), (-1500, 2850), (480, 432)).convert('RGB'), (16, 16))
    d = ImageDraw.Draw(im)
    d.rectangle((16, 16, 495, 447), outline=(60, 45, 30), width=3)
    text = 'BAYSIDE APPROACHES'
    assert d.textlength(text, font=font(34)) < 450
    d.text((256 - d.textlength(text, font=font(34)) / 2, 460), text, fill=(50, 40, 30), font=font(34))
    return im


def fresnel():
    """One face of the lens: rings of glass, one in another."""
    im = Image.new('RGBA', (256, 256), (190, 220, 215, 80))
    d = ImageDraw.Draw(im)
    for k, r in enumerate(range(176, 12, -17)):
        d.ellipse((128 - r, 128 - r, 128 + r, 128 + r), outline=(235, 250, 245, 190), width=6)
        d.ellipse((128 - r + 7, 128 - r + 7, 128 + r - 7, 128 + r - 7), outline=(90, 130, 130, 130), width=3)
    d.ellipse((100, 100, 156, 156), fill=(240, 250, 235, 170))
    d.rectangle((0, 0, 255, 255), outline=(168, 130, 60, 255), width=13)
    return im


p.texture('lh_concrete', like=(B.archive, 'stormdrain3_nt'))
# The white wall of the game has two grey lines across it, so we take the part between them.
p.texture('lh_plaster', Image.fromarray(txd.image('genintint711_1', 'cj_white_wall2')).convert('RGB').crop((0, 8, 128, 60)).resize((128, 128)), plain=True)
p.texture('lh_floor', like=('burg_1', 'mp_diner_wood'))
p.texture('lh_wood', like=('contachou1_lae2', 'cj_wood1'))
p.texture('lh_iron', like=('contachou1_lae2', 'metalic_64'))
p.texture('lh_rug', Image.fromarray(txd.image('contachou1_lae2', 'ab_rug')).convert('RGB'), plain=True)
p.texture('lh_glass', lantern_glass(), plain=True)
p.texture('lh_log', log_page().resize((512, 256), Image.LANCZOS), plain=True)
p.texture('lh_dial', barometer_dial(), plain=True)
p.texture('lh_lens', fresnel(), plain=True)
p.texture('lh_chart', chart(), plain=True)
p.texture('lh_block', like=(B.archive, 'glassblock_law'))


# ---------------------------------------------------------------------------------------------------- drawing
class Mesh(flat.Model):
    """flat.Model with faces of any shape, round bars and pictures that are tinted."""

    def poly(self, points, facing, texture, tint=(255, 255, 255), tile=1.6, solid=False, uv=None, shade=1.0):
        points, facing = np.asarray(points, float), np.asarray(facing, float) / np.linalg.norm(facing)
        if uv is None:
            across = np.cross((0, 0, 1), facing) if abs(facing[2]) < 0.9 else np.array((1.0, 0, 0))
            across /= np.linalg.norm(across)
            down = np.cross(across, facing)
            mapping = lambda q, a=across, d=down, t=tile: np.stack([q @ a / t, q @ d / t], 1)
        else:
            table = {tuple(np.round(q, 4)): t for q, t in zip(points, np.asarray(uv, float))}
            mapping = lambda q, table=table: np.array([table[tuple(np.round(x, 4))] for x in q])
        light = 1.0 if facing[2] < 0.7 else 1.08
        light *= (0.86 if facing[2] < -0.7 else 1.0) * shade
        self.face(points, facing, texture, mapping, (tint, light), False)
        if solid:
            self.collide(points)

    def block(self, centre, size, degrees, texture, tint=(255, 255, 255), solid=False, tile=1.0, faces=None):
        """A box that is turned by `degrees` around its middle. centre: the middle of its bottom face."""
        a = math.radians(degrees)
        x, y, z = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0)), np.array((0, 0, 1.0))
        c = np.asarray(centre, float) + z * size[2] / 2
        for axis, half in ((x, size[0] / 2), (y, size[1] / 2), (z, size[2] / 2)):
            others = [(v, s) for v, s in ((x, size[0] / 2), (y, size[1] / 2), (z, size[2] / 2)) if v is not axis]
            for side in (1, -1):
                if axis is z and side < 0 and centre[2] - F < 0.05:
                    continue
                q = [c + axis * half * side + others[0][0] * others[0][1] * i + others[1][0] * others[1][1] * j
                     for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                self.poly(q, axis * side, texture, tint, tile, solid)

    def rod(self, start, end, radius, texture='lh_concrete', tint=(255, 255, 255), sides=6, caps=True, end_radius=None):
        a, b = np.asarray(start, float), np.asarray(end, float)
        axis = (b - a) / np.linalg.norm(b - a)
        x = np.cross(axis, (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0))
        x /= np.linalg.norm(x)
        y = np.cross(axis, x)
        ring = [x * math.cos(k) + y * math.sin(k) for k in np.arange(sides + 1) * 2 * math.pi / sides]
        far = radius if end_radius is None else end_radius
        for m, n in zip(ring, ring[1:]):
            self.poly([a + m * radius, a + n * radius, b + n * far, b + m * far], m + n, texture, tint, 0.5)
        if caps:
            self.poly([a + m * radius for m in ring[:-1]], -axis, texture, tint, 0.5)
            self.poly([b + m * far for m in ring[:-1]], axis, texture, tint, 0.5)

    def cylinder_solid(self, radius, z0, z1, centre=(0, 0), sides=8):
        ring = [np.array((centre[0], centre[1], 0)) + polar(radius, 360 / sides * k, 0) for k in range(sides + 1)]
        up = lambda q, z: np.array((q[0], q[1], z))
        for a, b in zip(ring, ring[1:]):
            self.collide([up(a, z0), up(b, z0), up(b, z1), up(a, z1)])
        self.collide([up(a, z1) for a in ring[:-1]])

    def box_solid(self, centre, size, degrees):
        a = math.radians(degrees)
        x, y = np.array((math.cos(a), math.sin(a), 0)) * size[0] / 2, np.array((-math.sin(a), math.cos(a), 0)) * size[1] / 2
        c = np.asarray(centre, float)
        low = [c - x - y, c + x - y, c + x + y, c - x + y]
        high = [q + (0, 0, size[2]) for q in low]
        for i in range(4):
            self.collide([low[i], low[(i + 1) % 4], high[(i + 1) % 4], high[i]])
        self.collide(high)

    def parts(self):
        out = []
        for texture, group in self.faces.items():
            v, t, uvs, normals, day, night = [], [], [], [], [], []
            for points, facing, uv, (tint, shade) in group:
                base = len(v)
                v += list(points)
                uvs += list(uv(points))
                normals += [facing] * len(points)
                for colours, level, warm in ((day, 180, (1.0, 0.99, 0.96)), (night, 128, (1.0, 0.93, 0.82))):
                    colour = [min(int(level * shade * warm[k] * tint[k] / 255), 255) for k in range(3)] + [255]
                    colours += [colour] * len(points)
                t += [(base, base + k, base + k + 1) for k in range(1, len(points) - 1)]
            out.append(dff.Part(np.array(v), t, np.zeros(len(t), int), [dff.material(texture)], uvs, np.array(normals),
                                np.array(day, np.uint8), np.array(night, np.uint8)))
        return out

    def make(self, name, at=(0, 0, 0)):
        parts = self.parts()
        for q in parts:
            q.v = q.v - at
        self.solid.v = self.solid.v - at if len(self.solid.v) else self.solid.v
        return p.make([dff.merge(parts)], at, self.solid, name=name)


# ---------------------------------------------------------------------------------------------------- the building
# We take out the two painted doors and the glass of the lantern, and cut the small windows. The glass goes into a model of ours.
def triangles(part, faces):
    for i in faces:
        yield np.hstack([part.v[part.t[i]], part.uv[part.t[i]]])


def add_polygons(part, polygons, material, day, night):
    """New faces in a part of the building, with the material and the colours of the face that they come from."""
    v, t, uv, mat, normals, days, nights = [part.v], [part.t], [part.uv], [part.mat], [part.normal], [part.day], [part.night]
    count = len(part.v)
    for polygon, m, d, n, normal in zip(polygons, material, day, night, [None] * len(polygons)):
        size = len(polygon)
        v.append(polygon[:, :3])
        uv.append(polygon[:, 3:])
        face = np.cross(polygon[1, :3] - polygon[0, :3], polygon[2, :3] - polygon[0, :3])
        normals.append(np.tile(face / max(np.linalg.norm(face), 1e-9), (size, 1)) if part.normal is not None else None)
        days.append(None if part.day is None else np.tile(d, (size, 1)))
        nights.append(None if part.night is None else np.tile(n, (size, 1)))
        t.append(np.array([(count, count + k, count + k + 1) for k in range(1, size - 1)]))
        mat.append(np.full(size - 2, m))
        count += size
    join = lambda a: None if a[0] is None else np.concatenate(a)
    return dff.Part(np.concatenate(v), np.concatenate(t), np.concatenate(mat), part.materials, np.concatenate(uv), join(normals), join(days),
                    join(nights), part.name, part.extension, part.flags)


panes = []      # the glass of the lantern, as polygons with texture points
new_parts = []
for part in B.parts:
    gone, pieces, materials, days, nights = [], [], [], [], []
    for i in range(len(part.t)):
        q = next(triangles(part, [i]))
        texture = part.texture(i)
        middle = q[:, :3].mean(0)
        angle = math.degrees(math.atan2(middle[1], middle[0]))
        face = np.cross(q[1, :3] - q[0, :3], q[2, :3] - q[0, :3])
        upright = abs(face[2]) < 0.5 * np.linalg.norm(face)
        z_low, z_high = q[:, 2].min(), q[:, 2].max()
        kept = None
        if texture == 'alleydoor7' and z_high < -5:                  # the painted door at the foot
            above = clip(q, np.array((0, 0, -1.0)), -ENTRY_HIGH)
            kept = [above] if len(above) > 2 else []
        elif texture in ('alleydoor7', 'glassblock_law') and z_high < 4.5 and z_low > -0.1 and abs(angle) < 31:
            above = clip(q, np.array((0, 0, -1.0)), -HEAD)          # the glass blocks above the panes stay
            kept = [above] if len(above) > 2 else []                 # the bent painted door and the glass beside it go
        elif texture == 'glassblock_law':
            up = np.array((0, 0, 1.0))
            glass = clip(clip(q, up, HEAD), -up, -SILL)
            if len(glass) > 2:
                panes.append(glass)
            kept = [x for x in (clip(q, up, SILL), clip(q, -up, -HEAD)) if len(x) > 2]
        elif texture == 'stormdrain3_nt' and upright and z_low < -0.2:
            found = window_of(angle - 14, angle + 14, z_low - 0.01, z_high - SMALL_HIGH)
            if found:
                kept = without_window(q, *found)
        if kept is None:
            continue
        gone.append(i)
        for polygon in kept:
            pieces.append(polygon)
            materials.append(part.mat[i])
            days.append(None if part.day is None else part.day[part.t[i][0]])
            nights.append(None if part.night is None else part.night[part.t[i][0]])
    rest = part.keep([i for i in range(len(part.t)) if i not in gone])
    index = {m['texture']: k for k, m in enumerate(rest.materials)}
    names = [part.materials[m]['texture'] for m in materials]
    for name, m in zip(names, materials):
        if name not in index:
            index[name] = len(rest.materials)
            rest.materials.append(part.materials[m])
    new_parts.append(add_polygons(rest, pieces, [index[n] for n in names], days, nights))

solid = cut.collision(B.collision, (-2.75, -ENTRY_Y, -7.82), (-2.2, ENTRY_Y, ENTRY_HIGH))
solid = cut.collision(solid, (1.9, -1.33, 0.02), (2.8, 1.33, 2.3))
p.change_building(new_parts, solid)


# ---------------------------------------------------------------------------------------------------- the stair
def inner_radius(degrees, z):
    """The rail side of the stair. It is a smooth spiral, although the wall has corners."""
    around = [min(z + SHOULDER + d, ROOF) for d in np.linspace(-0.8, 0.8, 9)]     # without a bend where the wall bends
    wall = np.mean([corner(h, i) for h in around for i in range(12)])
    return float(wall) * math.cos(math.radians(15)) - WIDE + 0.04


def walk_radius(degrees, z):
    """The middle of the way on the stair."""
    return (inner_radius(degrees, z) + wall_radius(degrees, min(z + SHOULDER, ROOF))) / 2


risers = []                             # the direction of each riser
angle = FIRST
for k in range(1, STEPS + 1):
    risers.append(angle)
    angle += math.degrees((LANDING if k == LANDING_AT else 0.27) / walk_radius(angle, F + k * RISE))
ARRIVE = risers[-1]


def ramp(degrees):
    """The height of the smooth floor of the stair in this direction."""
    half = (risers[1] - risers[0]) / 2
    points = [(risers[0] - half, F)] + [(a, F + (k + 0.5) * RISE) for k, a in enumerate(risers[:LANDING_AT - 1])]
    flat_end = risers[LANDING_AT]
    points += [(risers[LANDING_AT - 1], F + (LANDING_AT - 0.0) * RISE), (flat_end - half, F + LANDING_AT * RISE)]
    points += [(a, F + (k + 0.5) * RISE) for k, a in enumerate(risers[:-1]) if k >= LANDING_AT]
    points += [(ARRIVE, TOP)]
    return float(np.interp(degrees, *zip(*points)))


def stair_angles(start, end, most=5.0):
    """Directions from start to end, with every corner of the wall between them."""
    corners = [a + 360 * turn for a in ANGLES[1:] for turn in (0, 1) if start < a + 360 * turn < end]
    out = sorted({start, end, *corners, *np.linspace(start, end, int((end - start) / most) + 2)})
    return out


shell, stair = Mesh(p), Mesh(p)
WOOD_TINT, IRON = (205, 170, 130), (62, 70, 76)

# Treads: the step that people see.
for k in range(STEPS - 1):
    a0, a1 = risers[k], risers[k + 1]
    z = F + (k + 1) * RISE
    angles = stair_angles(a0, a1, 12)
    for a, b in zip(angles, angles[1:]):
        outer = [polar(wall_radius(q, z), q, z) for q in (a, b)]
        inner = [polar(inner_radius(q, z), q, z) for q in (a, b)]
        stair.poly([inner[0], outer[0], outer[1], inner[1]], (0, 0, 1), 'lh_wood', WOOD_TINT, 0.9)
    ri, ro = inner_radius(a0, z), wall_radius(a0, z)
    front = polar(1, a0 - 90, 0)        # the riser is seen from below
    stair.poly([polar(ri, a0, z - RISE - 0.03), polar(ro, a0, z - RISE - 0.03), polar(ro, a0, z), polar(ri, a0, z)], front, 'lh_concrete', IRON, 0.7)
ri, ro = inner_radius(ARRIVE, TOP), wall_radius(ARRIVE, TOP)
stair.poly([polar(ri, ARRIVE, TOP - RISE - 0.03), polar(ro, ARRIVE, TOP - RISE - 0.03), polar(ro, ARRIVE, TOP), polar(ri, ARRIVE, TOP)],
           polar(1, ARRIVE - 90, 0), 'lh_concrete', IRON, 0.7)

# The smooth floor that people walk on, the plate under the steps, the strings at the side and the rail.
angles = stair_angles(risers[0] - (risers[1] - risers[0]) / 2, ARRIVE, 5.0)
under = lambda q: max(ramp(q) - 0.26, F)
for a, b in zip(angles, angles[1:]):
    za, zb = ramp(a), ramp(b)
    ia, ib = inner_radius(a, za), inner_radius(b, zb)
    oa, ob = wall_radius(a, za) + 0.06, wall_radius(b, zb) + 0.06
    stair.collide([polar(ia, a, za), polar(oa, a, za), polar(ob, b, zb)])
    stair.collide([polar(ia, a, za), polar(ob, b, zb), polar(ib, b, zb)])
    ua, ub = under(a), under(b)
    for tri in ([polar(ia, a, ua), polar(ob, b, ub), polar(oa, a, ua)], [polar(ia, a, ua), polar(ib, b, ub), polar(ob, b, ub)]):
        if max(ua, ub) > F:
            stair.poly(tri, (0, 0, -1), 'lh_wood', (120, 95, 75), 1.0)
            stair.collide(tri)
    inward = -polar(1, (a + b) / 2, 0)
    stair.poly([polar(ia, a, ua), polar(ib, b, ub), polar(ib, b, zb + 0.06), polar(ia, a, za + 0.06)], inward, 'lh_concrete', IRON, 0.8)
    stair.poly([polar(ia, a, ua), polar(ib, b, ub), polar(ib, b, zb + 0.06), polar(ia, a, za + 0.06)], -inward, 'lh_concrete', IRON, 0.8)
    # The rail. Where the floor of the lantern room is open, it also is the rail of that floor.
    high = lambda q, z: max(z + RAIL, TOP + RAIL) if z > TOP - 2.2 else z + RAIL
    ha, hb = high(a, za), high(b, zb)
    stair.collide([polar(ia, a, za - 0.2), polar(ib, b, zb - 0.2), polar(ib, b, hb), polar(ia, a, ha)], both=True)
    stair.rod(polar(ia, a, za + RAIL), polar(ib, b, zb + RAIL), 0.03, 'lh_wood', (120, 75, 45), 5)
    if ha > za + RAIL + 0.02:
        stair.rod(polar(ia, a, ha), polar(ib, b, hb), 0.03, 'lh_wood', (120, 75, 45), 5, False)
for k in range(0, STEPS, 2):
    a = risers[k]
    z = F + (k + 1) * RISE
    r = inner_radius(a + 0.5, ramp(a))
    top = ramp(a) + RAIL
    if ramp(a) > TOP - 2.2:
        top = max(top, TOP + RAIL)
    stair.rod(polar(r, a, ramp(a) - 0.05), polar(r, a, top), 0.018, 'lh_iron', IRON, 4, False)

# Where the stair is too low to walk under it, boards close the room below it.
closed = [a for a in angles if ramp(a) - 0.26 < F + 2.0]
for a, b in zip(closed, closed[1:]):
    ia, ib = inner_radius(a, ramp(a)) + 0.02, inner_radius(b, ramp(b)) + 0.02
    face = [polar(ia, a, F), polar(ib, b, F), polar(ib, b, under(b)), polar(ia, a, under(a))]
    if max(under(a), under(b)) > F + 0.02:
        stair.poly(face, -polar(1, (a + b) / 2, 0), 'lh_wood', (150, 120, 92), 1.1, solid=True)
        stair.poly(face, polar(1, (a + b) / 2, 0), 'lh_wood', (120, 95, 75), 1.1)
UNDER_END = closed[-1]
end = [polar(inner_radius(UNDER_END, ramp(UNDER_END)) + 0.02, UNDER_END, F), polar(wall_radius(UNDER_END, F), UNDER_END, F),
       polar(wall_radius(UNDER_END, under(UNDER_END)), UNDER_END, under(UNDER_END)),
       polar(inner_radius(UNDER_END, ramp(UNDER_END)) + 0.02, UNDER_END, under(UNDER_END))]
stair.poly(end, polar(1, UNDER_END + 90, 0), 'lh_wood', (135, 105, 80), 1.1, solid=True)
stair_thing = stair.make('ar_lh_stair')

# ---------------------------------------------------------------------------------------------------- walls and floors
WHITE, PANEL = (246, 240, 226), (120, 150, 142)
HEIGHTS = [F, F + 1.0, NOTCH_Z, -1.08, -0.12, TOP, SILL]


def wall_face(m, i, z0, z1, tint):
    """The face between the corners i and i + 1 of the inner wall, without its small window."""
    a, b = ANGLES[i], ANGLES[i + 1]
    q = [polar(corner(z0, i), a, z0), polar(corner(z0, i + 1), b, z0), polar(corner(z1, i + 1), b, z1), polar(corner(z1, i), a, z1)]
    if z0 < NOTCH_Z and i == 10:
        q[1], q[2] = recess(1, z0, i), recess(1, z1, i)
    if z0 < NOTCH_Z and i == 1:
        q[0], q[3] = recess(-1, z0, i), recess(-1, z1, i)
    inward = -polar(1, (a + b) / 2, 0)
    found = window_of(a, b, z0 - 0.7, z1)
    polygon = np.hstack([q, np.zeros((4, 2))])
    pieces = [polygon]
    if found:
        across, u0, u1, w0, w1 = found
        if w0 < z1 and w1 > z0:
            pieces = without_window(polygon, across, u0, u1, w0, w1)
    for piece in pieces:
        m.poly(piece[:, :3], inward, 'lh_plaster', tint, 1.8, solid=True)


def recess(s, z, i=None):
    """Where the inner side of the recess of the foot door is at this height: on the flat wall at NOTCH_X, or on the facet i."""
    a, b, c = np.array([(-2.44, 1.65 * s, -7.98), (-3.59, 2.0 * s, -7.88), (-2.98, 1.65 * s, -4.38)])
    n = np.cross(b - a, c - a)
    n *= np.sign(n[1]) * s / np.linalg.norm(n)     # away from the recess, into the tower
    inside = n @ a + THICK
    if i is None:
        y = (inside - n[0] * NOTCH_X - n[2] * z) / n[1]
        return np.array((NOTCH_X, s * max(abs(y), 1.71), z))     # not inside the doorway of the building, 1.65 to each side
    q0, q1 = polar(corner(z, i), ANGLES[i], z), polar(corner(z, i + 1), ANGLES[i + 1], z)
    return q0 + (q1 - q0) * (inside - n @ q0) / (n @ (q1 - q0))


for z0, z1 in zip(HEIGHTS, HEIGHTS[1:]):
    tint = PANEL if z1 <= F + 1.0 or z0 >= TOP else WHITE
    for i in range(12):
        behind_door = ANGLES[i] >= 151 or ANGLES[i + 1] <= -151
        if behind_door and z0 < NOTCH_Z:
            continue
        if z0 >= TOP and (ANGLES[i] >= -31 and ANGLES[i + 1] <= 31):
            continue
        wall_face(shell, i, z0, z1, tint)

# The wall of the foot door stands back: a flat wall, two sides back to the ring and a ledge above.
for z0, z1 in ((F, F + 1.0), (F + 1.0, NOTCH_Z)):
    tint = PANEL if z1 <= F + 1.0 else WHITE
    h0 = max(z0, ENTRY_HIGH)
    shell.poly([recess(-1, z0), (NOTCH_X, -ENTRY_Y, z0), (NOTCH_X, -ENTRY_Y, z1), recess(-1, z1)], (1, 0, 0), 'lh_plaster', tint, 1.8, True)
    shell.poly([(NOTCH_X, ENTRY_Y, z0), recess(1, z0), recess(1, z1), (NOTCH_X, ENTRY_Y, z1)], (1, 0, 0), 'lh_plaster', tint, 1.8, True)
    if z1 > h0:
        shell.poly([(NOTCH_X, -ENTRY_Y, h0), (NOTCH_X, ENTRY_Y, h0), (NOTCH_X, ENTRY_Y, z1), (NOTCH_X, -ENTRY_Y, z1)], (1, 0, 0),
                   'lh_plaster', tint, 1.8, True)
    for s_, i in ((1, 10), (-1, 1)):
        shell.poly([recess(s_, z0), recess(s_, z0, i), recess(s_, z1, i), recess(s_, z1)], (0, s_, 0), 'lh_plaster', tint, 1.8, True)
ledge = [recess(1, NOTCH_Z), recess(1, NOTCH_Z, 10), polar(corner(NOTCH_Z, 12), ANGLES[12], NOTCH_Z), recess(-1, NOTCH_Z, 1),
         recess(-1, NOTCH_Z)]
shell.poly(ledge, (0, 0, 1), 'lh_concrete', (210, 205, 196), 1.5, True)
# The depth of the doorway, between the two faces.
for y, facing in ((-ENTRY_Y, 1), (ENTRY_Y, -1)):
    shell.poly([(-2.44, y, F), (NOTCH_X, y, F), (NOTCH_X, y, ENTRY_HIGH), (-2.44, y, ENTRY_HIGH)], (0, facing, 0), 'lh_concrete', solid=True)
shell.poly([(-2.44, -ENTRY_Y, ENTRY_HIGH), (NOTCH_X, -ENTRY_Y, ENTRY_HIGH), (NOTCH_X, ENTRY_Y, ENTRY_HIGH), (-2.44, ENTRY_Y, ENTRY_HIGH)],
           (0, 0, -1), 'lh_concrete')
# Outside, beside the doors: plain concrete where the wider painted doors were.
for y0, y1 in ((-1.65, -ENTRY_Y), (ENTRY_Y, 1.65)):
    shell.poly([(-2.444, y0, F), (-2.444, y1, F), (-2.444, y1, ENTRY_HIGH), (-2.444, y0, ENTRY_HIGH)], (-1, 0, 0), 'lh_concrete',
               (205, 205, 205), 2.0)
for y, z0, z1 in ((-ENTRY_Y - 0.05, F, ENTRY_HIGH), (ENTRY_Y + 0.05, F, ENTRY_HIGH)):
    shell.block((-2.46, y, z0), (0.05, 0.1, z1 - z0), 0, 'lh_concrete', (90, 96, 100))
shell.block((-2.46, 0, ENTRY_HIGH - 0.03), (0.05, 2 * ENTRY_Y + 0.2, 0.09), 0, 'lh_concrete', (90, 96, 100))
shell.poly([(-2.44, -ENTRY_Y, F), (NOTCH_X, -ENTRY_Y, F), (NOTCH_X, ENTRY_Y, F), (-2.44, ENTRY_Y, F)], (0, 0, 1), 'lh_concrete', solid=True)

# The floor of the round room.
ring = [polar(corner(F, i) + 0.02, ANGLES[i], F) for i in range(2, 11)]
floor = [recess(-1, F), recess(-1, F, 1), *ring, recess(1, F, 10), recess(1, F)]
for a, b in zip(floor, floor[1:] + floor[:1]):
    shell.poly([(0, 0, F), a, b], (0, 0, 1), 'lh_floor', (228, 205, 170), 2.2, True)

# The floor of the lantern room, open over the end of the stair.
opening = next(a for a in np.arange(ARRIVE - 140, ARRIVE, 0.5) if ramp(a) > TOP - 2.32)
OPEN_FROM = float(opening) % 360
OPEN_TO = ARRIVE % 360


def floor_sector(a, b, r0, r1):
    q = [polar(r0(a), a, TOP), polar(r1(a), a, TOP), polar(r1(b), b, TOP), polar(r0(b), b, TOP)]
    if r0(a) < 1e-6:
        q = q[1:]
    shell.poly(q, (0, 0, 1), 'lh_floor', (200, 170, 135), 1.6, True)
    shell.poly([x + (0, 0, -0.12) for x in q], (0, 0, -1), 'lh_wood', (135, 110, 85), 1.0, True)


rail_r = lambda q: inner_radius(q, TOP)
full = lambda q: wall_radius(q, TOP) + 0.02
turn = sorted({OPEN_FROM, OPEN_TO, *[a % 360 for a in ANGLES[1:]], *range(0, 361, 20)})
for a, b in zip(turn, turn[1:]):
    floor_sector(a, b, lambda q: 0.0, rail_r)
    if not (OPEN_FROM <= (a + b) / 2 <= OPEN_TO):
        floor_sector(a, b, rail_r, full)
    else:      # the edge of the floor along the opening
        edge = [polar(rail_r(a), a, TOP - 0.12), polar(rail_r(b), b, TOP - 0.12), polar(rail_r(b), b, TOP), polar(rail_r(a), a, TOP)]
        shell.poly(edge, polar(1, (a + b) / 2, 0), 'lh_wood', (135, 110, 85), 1.0)
# A guard along the opening, where the rail of the stair is still below the floor of the lantern room. Without it people step off it.
guarded = [a for a in np.linspace(OPEN_FROM, OPEN_TO, 25) if ramp(a) < TOP - 0.3]
for a, b in zip(guarded, guarded[1:]):
    ends = [polar(rail_r(q), q, TOP) for q in (a, b)]
    shell.collide([ends[0], ends[1], ends[1] + (0, 0, RAIL), ends[0] + (0, 0, RAIL)], both=True)
    for z in (0.55, RAIL):
        shell.rod(ends[0] + (0, 0, z), ends[1] + (0, 0, z), 0.028, 'lh_wood', (120, 75, 45), 5, False)
for a in guarded[::4] + guarded[-1:]:
    foot = polar(rail_r(a), a, TOP)
    shell.rod(foot, foot + (0, 0, RAIL), 0.02, 'lh_iron', IRON, 4, False)

# The edge of the floor at the low end of the opening, with its rail.
a = OPEN_FROM
r0, r1 = rail_r(a), full(a)
shell.poly([polar(r0, a, TOP - 0.12), polar(r1, a, TOP - 0.12), polar(r1, a, TOP), polar(r0, a, TOP)], polar(1, a + 90, 0), 'lh_iron', IRON)
shell.collide([polar(r0, a, TOP - 0.12), polar(r1, a, TOP - 0.12), polar(r1, a, TOP + RAIL), polar(r0, a, TOP + RAIL)], both=True)
for z in (TOP + 0.55, TOP + RAIL):
    shell.rod(polar(r0, a, z), polar(r1, a, z), 0.028, 'lh_wood', (120, 75, 45), 5, False)
for f in (0.0, 0.5, 0.97):
    r = r0 + (r1 - r0) * f
    shell.rod(polar(r, a, TOP), polar(r, a, TOP + RAIL), 0.02, 'lh_iron', IRON, 4, False)

# The lantern room: the board on the low wall, the posts between the panes, the band above them and the ceiling.
for i in range(12):
    a, b = ANGLES[i], ANGLES[i + 1]
    door_side = a >= -31 and b <= 31
    inner = [corner(SILL, j) for j in (i, i + 1)]
    outer = [corner(SILL, j, 0.0) for j in (i, i + 1)]
    for z, up in (() if door_side else ((SILL, 1), (HEAD, -1))):
        shell.poly([polar(inner[0], a, z), polar(outer[0], a, z), polar(outer[1], b, z), polar(inner[1], b, z)], (0, 0, up), 'lh_wood', (170, 130, 95))
    wall_face(shell, i, HEAD, ROOF, PANEL)
    shell.poly([polar(inner[0], a, ROOF), polar(inner[1], b, ROOF), (0, 0, ROOF)], (0, 0, -1), 'lh_plaster', (225, 225, 215), 1.6, True)
    if a not in (0,) and not (door_side and a > -31):
        shell.rod(polar(inner[0] + 0.03, a, SILL), polar(inner[0] + 0.03, a, HEAD), 0.035, 'lh_iron', IRON, 5, False)

for i in (5, 7):
    a = ANGLES[i]
    shell.rod(polar(corner(SILL, i, 0.0) - 0.02, a, SILL), polar(corner(SILL, i, 0.0) - 0.02, a, HEAD), 0.05, 'lh_iron', IRON, 5, False)

# The wall of the gallery door: flat in the middle, and on both sides back to the ring. It is glass, as high as the other panes.
JAMB = GALLERY_Y + 0.07
ENDS = [(-1, polar(corner(TOP, 5, 0.0) + 0.03, ANGLES[5] - 1.5, 0)), (1, polar(corner(TOP, 7, 0.0) + 0.03, ANGLES[7] + 1.5, 0))]


def side_of_door(s, end, z0, z1):
    """A flat face from the post of the door to the next corner of the ring, and its direction."""
    q = np.array([(DOOR_X, JAMB * s, z0), (end[0], end[1], z0), (end[0], end[1], z1), (DOOR_X, JAMB * s, z1)])
    out = np.cross((end[0] - DOOR_X, end[1] - JAMB * s, 0), (0, 0, 1))
    return q, out / np.linalg.norm(out) * (1 if out[0] > 0 else -1)


for s, end in ENDS:
    for z0, z1 in ((TOP - 0.08, SILL),):
        q, out = side_of_door(s, end, z0, z1)
        shell.poly(q, out, 'lh_block', (170, 175, 172), solid=True, uv=[(0, z1 - z0), (1, z1 - z0), (1, 0), (0, 0)])
        # Inside, the plaster reaches from the post to the corner where the inner wall ends.
        near, far = (DOOR_X - 0.06, JAMB * s), polar(corner(TOP, 6 + s), ANGLES[6 + s], 0)
        inner = [(near[0], near[1], z0), (far[0], far[1], z0), (far[0], far[1], z1), (near[0], near[1], z1)]
        shell.poly(inner, -out, 'lh_plaster', PANEL, 1.6, True)
        cap = [inner[3], inner[2], (end[0], end[1], z1), (DOOR_X, JAMB * s, z1)]          # the sill on top of the low wall
        shell.poly(cap, (0, 0, 1), 'lh_wood', (170, 130, 95))
        inner = [(near[0], near[1], HEAD), (far[0], far[1], HEAD), (far[0], far[1], ROOF), (near[0], near[1], ROOF)]
        shell.poly(inner, -out, 'lh_plaster', PANEL, 1.6, True)
    shell.collide(side_of_door(s, end, SILL, HEAD)[0], both=True)
    q, out = side_of_door(s, end, SILL, SILL + 0.001)
    for z in (SILL, HEAD):
        shell.rod((DOOR_X - 0.04, JAMB * s, z), (end[0] - 0.04, end[1], z), 0.035, 'lh_concrete', IRON, 5)
    shell.block((DOOR_X + 0.04, (GALLERY_Y + 0.035) * s, TOP - 0.08), (0.2, 0.08, HEAD + 0.08), 0, 'lh_concrete', IRON)
shell.poly([(DOOR_X - 0.05, -GALLERY_Y, HEAD), (DOOR_X - 0.05, GALLERY_Y, HEAD), (DOOR_X - 0.05, GALLERY_Y, ROOF), (DOOR_X - 0.05, -GALLERY_Y, ROOF)],
           (-1, 0, 0), 'lh_plaster', PANEL, 1.6, True)
# The underside of the glass blocks of the building that stay above the door, seen from the gallery.
bent = [polar(corner(HEAD, 5, 0.0), ANGLES[5] - 0.4, HEAD), np.array((corner(HEAD, 6, 0.0), 0, HEAD)), polar(corner(HEAD, 7, 0.0), ANGLES[7] + 0.4, HEAD)]
under = [bent[0], bent[1], bent[2], np.array((DOOR_X - 0.05, JAMB, HEAD)), np.array((DOOR_X - 0.05, -JAMB, HEAD))]
shell.poly(under, (0, 0, -1), 'lh_concrete', IRON)
shell.rod((DOOR_X, -GALLERY_Y, GALLERY_HIGH + 0.04), (DOOR_X, GALLERY_Y, GALLERY_HIGH + 0.04), 0.045, 'lh_concrete', IRON, 4, False)
shell.collide(np.array([(DOOR_X, -GALLERY_Y, GALLERY_HIGH), (DOOR_X, GALLERY_Y, GALLERY_HIGH), (DOOR_X, GALLERY_Y, HEAD), (DOOR_X, -GALLERY_Y, HEAD)]), both=True)
# The floor between the room and the edge of the gallery, under this wall.
for s in (-1, 1):
    far = polar(corner(TOP, 6 + s, 0.0), ANGLES[6 + s], TOP)
    shell.poly([(DOOR_X - 0.2, 0, TOP + 0.02), (DOOR_X, 0, TOP + 0.02), (DOOR_X, JAMB * s, TOP + 0.02), far * (0.99, 0.99, 1) + (0, 0, 0.02)],
               (0, 0, 1), 'lh_floor', (200, 170, 135), 1.6, True)
    shell.poly([(DOOR_X, 0, TOP + 0.02), (2.52, 0, TOP + 0.02), (2.48, JAMB * s, TOP + 0.02), (DOOR_X, JAMB * s, TOP + 0.02)],
               (0, 0, 1), 'lh_concrete', (150, 150, 148), 1.6, True)
    outer = polar(corner(TOP, 6 + s, 0.0) + 0.03, ANGLES[6 + s] + 1.5 * s, TOP + 0.02)
    shell.poly([(DOOR_X, JAMB * s, TOP + 0.02), (2.48, JAMB * s, TOP + 0.02), outer, (outer[0] - 0.14, outer[1], TOP + 0.02)], (0, 0, 1),
               'lh_concrete', (150, 150, 148), 1.6, True)

# The small windows: the sides of the hole in the wall, a frame and a sill board.
window_boxes = []
for at_angle, z0 in SMALL:
    z1 = z0 + SMALL_HIGH
    across = polar(1, at_angle + 90, 0)
    out = polar(1, at_angle, 0)
    def depth(z, inset):
        i = next(i for i in range(12) if ANGLES[i] < (at_angle + 180) % 360 - 180 < ANGLES[i + 1])
        return wall_radius(at_angle, z, inset)
    def point(u, z, inset, more=0.0):
        return out * (depth(z, inset) + more) + across * u + (0, 0, z)
    half = SMALL_WIDE / 2
    for u, s in ((-half, 1), (half, -1)):
        shell.poly([point(u, z0, THICK), point(u, z0, -0.035), point(u, z1, -0.035), point(u, z1, THICK)], across * s, 'lh_plaster', WHITE, 1.0, True)
    for z, s in ((z0, 1), (z1, -1)):
        shell.poly([point(-half, z, THICK), point(half, z, THICK), point(half, z, -0.035), point(-half, z, -0.035)], (0, 0, s),
                   'lh_wood' if s > 0 else 'lh_plaster', (185, 150, 110) if s > 0 else WHITE, 0.8, True)
    for u, w in ((-half, 0.035), (-0.018, 0.035), (half - 0.035, 0.035)):
        a, b = point(u + w / 2, z0, 0.07), point(u + w / 2, z1, 0.07)
        shell.rod(a, b, 0.02, 'lh_wood', (235, 232, 220), 4, False)
    for z in (z0 + 0.02, z1 - 0.02):
        shell.rod(point(-half, z, 0.07), point(half, z, 0.07), 0.02, 'lh_wood', (235, 232, 220), 4, False)
    # The pane stops people, and the sill board stands a little out of the wall.
    shell.collide(np.array([point(-half, z0, 0.07), point(half, z0, 0.07), point(half, z1, 0.07), point(-half, z1, 0.07)]), both=True)
    board = [point(-half - 0.05, z0, THICK, -0.07), point(half + 0.05, z0, THICK, -0.07), point(half + 0.05, z0, THICK), point(-half - 0.05, z0, THICK)]
    shell.poly(board, (0, 0, 1), 'lh_wood', (185, 150, 110), 0.8)
    shell.poly([board[0], board[1], board[1] - (0, 0, 0.035), board[0] - (0, 0, 0.035)], -out, 'lh_wood', (160, 125, 90), 0.8)
    # A frame on the outer face.
    for u0, u1, a0, a1 in ((-half - 0.1, -half, z0 - 0.1, z1 + 0.1), (half, half + 0.1, z0 - 0.1, z1 + 0.1),
                           (-half, half, z1, z1 + 0.1), (-half, half, z0 - 0.1, z0)):
        shell.poly([point(u0, a0, 0, 0.012), point(u1, a0, 0, 0.012), point(u1, a1, 0, 0.012), point(u0, a1, 0, 0.012)], out,
                   'lh_concrete', (235, 232, 224), 1.0)
    window_boxes.append((at_angle, z0))
shell_thing = shell.make('ar_lh_shell')

# The glass of the lantern, from both sides.
glass = Mesh(p)
for polygon in panes:
    face = np.cross(polygon[1, :3] - polygon[0, :3], polygon[2, :3] - polygon[0, :3])
    face = face / np.linalg.norm(face)
    glass.poly(polygon[:, :3], face, 'lh_glass', uv=polygon[:, 3:])
    glass.poly(polygon[:, :3] - face * 0.001, -face, 'lh_glass', uv=polygon[:, 3:])
for side_, end in ENDS:
    q, out = side_of_door(side_, end, SILL, HEAD)
    uv = [(0, 1), (0.75, 1), (0.75, 0), (0, 0)]
    glass.poly(q, out, 'lh_glass', uv=uv)
    glass.poly(q - out * 0.001, -out, 'lh_glass', uv=uv)
over = np.array([(DOOR_X, -GALLERY_Y, GALLERY_HIGH), (DOOR_X, GALLERY_Y, GALLERY_HIGH), (DOOR_X, GALLERY_Y, HEAD), (DOOR_X, -GALLERY_Y, HEAD)])
for facing in (1, -1):
    glass.poly(over + (0.0005 * facing, 0, 0), (facing, 0, 0), 'lh_glass', uv=[(0, 0.667), (0.25, 0.667), (0.25, 0), (0, 0)])
glass_thing = glass.make('ar_lh_glass')
glass_thing.flags |= 0x4       # drawn last, because people look through it


# ---------------------------------------------------------------------------------------------------- things of the game
def baked(number, centre, degrees=0.0, scale=(1, 1, 1), only=None, tint=(255, 255, 255), name=None):
    """A model of the game as parts of one of our models: turned, scaled, its textures copied into our archive, with day and night
    colours. centre: where the middle of its footprint comes, at the bottom. only: the textures whose faces we keep."""
    model, archive = assets.models()[number][:2]
    parts = dff.read(assets.files().get(model + '.dff'))
    if only:
        parts = [q.keep([i for i in range(len(q.t)) if q.texture(i) in only]) for q in parts]
    every = np.vstack([q.v for q in parts])
    middle = np.array((*(every.min(0) + every.max(0))[:2] / 2, every.min(0)[2]))
    a = math.radians(degrees)
    spin = np.array(((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1)))
    for q in parts:
        q.v = ((q.v - middle) * scale) @ spin + centre
        q.normal = None if q.normal is None else q.normal @ spin
        materials = []
        for m in q.materials:
            fresh = dict(m)
            if m['texture']:
                p.texture('lh_' + m['texture'][:28], like=(archive, m['texture']))
                fresh['texture'] = 'lh_' + m['texture'][:28]
            fresh['mask'] = ''
            colour = m['colour']
            fresh['colour'] = tuple(int(colour[k] * tint[k] / 255) for k in range(3)) + (colour[3],)
            materials.append(fresh)
        q.materials = materials
        n = len(q.v)
        q.day = np.tile(np.array((172, 170, 166, 255), np.uint8), (n, 1))
        q.night = np.tile(np.array((122, 114, 102, 255), np.uint8), (n, 1))
        q.extension = b''
        if q.normal is None:
            q.normal = np.tile((0.0, 0.0, 1.0), (n, 1))
    return parts


def make_with(mesh, borrowed, name):
    """One model of our faces and of things of the game."""
    parts = mesh.parts()
    for q in borrowed:
        parts += q
    return p.make([dff.merge(parts)], (0, 0, 0), mesh.solid, name=name)


def against(degrees, gap, z=F):
    """A point near the wall in this direction, `gap` metres from it."""
    return polar(wall_radius(degrees, z) - gap, degrees, z)


def inward(degrees):
    return -polar(1, degrees, 0)


BRASS, BLACK_IRON, STEEL = (215, 170, 80), (52, 52, 55), (190, 195, 200)

# ---- the round room
home, borrowed = Mesh(p), []

# The bed, straight, in a round wall: only two corners touch.
BED_AT = 345.0
BED_LONG, BED_WIDE = 2.05, 1.08
half = math.degrees(math.asin(BED_LONG / 2 / (wall_radius(BED_AT, F) - 0.05)))
bed_far = (wall_radius(BED_AT, F) - 0.06) * math.cos(math.radians(half)) - 0.08
bed_centre = polar(bed_far - BED_WIDE / 2, BED_AT, F)
# The headboard of the model is at +y. We turn it so that the head is towards the side of the window.
borrowed.append(baked(2302, bed_centre, BED_AT + 180 - 180, (BED_WIDE / 1.94, BED_LONG / 2.78, 0.75)))
home.box_solid(bed_centre, (BED_WIDE, BED_LONG, 0.88), BED_AT)

# The stove, black iron, with its pipe up to the wall.
STOVE_AT = 42.0
s = against(STOVE_AT, 0.62)
for k in range(3):
    leg = s + polar(0.2, STOVE_AT + 60 + 120 * k, 0)
    home.rod(leg, leg + (0, 0, 0.16), 0.03, tint=BLACK_IRON)
home.rod(s + (0, 0, 0.16), s + (0, 0, 0.78), 0.27, tint=BLACK_IRON, sides=10)
home.rod(s + (0, 0, 0.78), s + (0, 0, 0.83), 0.31, tint=(78, 78, 82), sides=10)
front = s + inward(STOVE_AT) * 0.268
home.block(front + (0, 0, 0.28), (0.035, 0.24, 0.22), STOVE_AT, 'lh_iron', (105, 100, 95))
home.block(front + inward(STOVE_AT) * 0.022 + (0, 0, 0.33), (0.012, 0.15, 0.04), STOVE_AT, 'lh_plaster', (255, 140, 40))
home.block(front + inward(STOVE_AT) * 0.03 + (0, 0, 0.4), (0.025, 0.05, 0.025), STOVE_AT, 'lh_iron', BRASS)
pipe = s + polar(0.12, STOVE_AT, 0) + (0, 0, 0.83)
# The wall leans inwards towards the top, so the pipe rises only a little and then bends out through it.
BEND = F + 1.6
home.rod(pipe, (*pipe[:2], BEND + 0.06), 0.065, tint=BLACK_IRON, sides=8)
home.rod((*pipe[:2], BEND), against(STOVE_AT, -0.05, BEND), 0.065, tint=BLACK_IRON, sides=8)
home.rod(against(STOVE_AT, 0.05, BEND), against(STOVE_AT, -0.03, BEND), 0.135, tint=(96, 96, 100), sides=10)  # a collar
# A kettle on the plate.
k0 = s + inward(STOVE_AT) * 0.08 + polar(0.08, STOVE_AT + 90, 0) + (0, 0, 0.83)
home.rod(k0, k0 + (0, 0, 0.15), 0.105, tint=STEEL, sides=8, end_radius=0.075)
home.rod(k0 + (0, 0, 0.15), k0 + (0, 0, 0.175), 0.03, tint=BLACK_IRON)
home.rod(k0 + polar(0.09, STOVE_AT + 90, 0.06), k0 + polar(0.19, STOVE_AT + 90, 0.15), 0.016, tint=STEEL)
home.cylinder_solid(0.33, F, F + 0.95, (s[0], s[1]))

# The table with the log book, and its chair.
TABLE_AT = 92.0
TABLE_TOP = F + 0.74
t = against(TABLE_AT, 0.46)
home.block(t + (0, 0, 0.70), (0.66, 1.05, 0.04), TABLE_AT, 'lh_wood', (190, 145, 100))
for u in (-0.46, 0.46):
    for v in (-0.26, 0.26):
        leg = t + polar(u, TABLE_AT + 90, 0) + polar(v, TABLE_AT, 0)
        home.rod(leg, leg + (0, 0, 0.71), 0.028, 'lh_wood', (160, 120, 85), 5, False)
home.box_solid(t, (0.66, 1.05, 1.0), TABLE_AT)
# The open log book, read from the chair: its top is towards the wall.
u, v = polar(0.22, TABLE_AT - 90, 0), polar(0.14, TABLE_AT, 0)
book = t + inward(TABLE_AT) * 0.1 + (0, 0, 0.752)
page = [book - u + v, book + u + v, book + u - v, book - u - v]
home.poly(page, (0, 0, 1), 'lh_log', uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
pen = book + polar(0.31, TABLE_AT - 90, 0)
home.rod(pen - polar(0.07, TABLE_AT + 20, 0), pen + polar(0.07, TABLE_AT + 20, 0), 0.007, tint=BLACK_IRON, sides=4)
mug = t + polar(0.34, TABLE_AT + 90, 0) + inward(TABLE_AT) * 0.08 + (0, 0, 0.74)
home.rod(mug, mug + (0, 0, 0.095), 0.042, 'lh_plaster', (90, 130, 175), 8)
borrowed.append(baked(2726, t + polar(0.34, TABLE_AT - 90, 0.74) + polar(0.12, TABLE_AT, 0), 0, (0.62, 0.62, 0.62)))
# The chair. Its back is away from the table.
CHAIR = t + inward(TABLE_AT) * 0.56
home.block(CHAIR + (0, 0, 0.41), (0.42, 0.44, 0.045), TABLE_AT, 'lh_wood', (150, 105, 70))
for u in (-0.18, 0.18):
    for v, high in ((0.17, 0.41), (-0.18, 0.92)):
        leg = CHAIR + polar(u, TABLE_AT + 90, 0) + polar(v, TABLE_AT, 0)
        home.rod(leg, leg + (0, 0, high), 0.022, 'lh_wood', (130, 90, 60), 5)
for z in (0.66, 0.84):
    home.block(CHAIR + inward(TABLE_AT) * 0.18 + (0, 0, z), (0.035, 0.4, 0.08), TABLE_AT, 'lh_wood', (150, 105, 70))
home.box_solid(CHAIR, (0.4, 0.42, 0.92), TABLE_AT)
# The barometer on the wall above the table.
face_at = against(TABLE_AT, 0.07, F + 1.8) + (0, 0, -0.18)
u, n = polar(1, TABLE_AT - 90, 0), inward(TABLE_AT)
home.rod(face_at - n * 0.03, face_at + n * 0.015, 0.17, 'lh_wood', (125, 80, 50), 12)
q = [face_at + n * 0.02 + u * a + np.array((0, 0, b)) for a, b in ((-0.14, 0.14), (0.14, 0.14), (0.14, -0.14), (-0.14, -0.14))]
dial_uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
ring12 = [face_at + n * 0.022 + u * 0.14 * math.cos(math.radians(30 * i)) + (0, 0, 0.14 * math.sin(math.radians(30 * i))) for i in range(12)]
home.poly(ring12, n, 'lh_dial', uv=[(0.5 + 0.49 * math.cos(math.radians(30 * i)), 0.5 - 0.49 * math.sin(math.radians(30 * i))) for i in range(12)])

# Oilskins on pegs beside the door, and boots under them.
COATS_AT = 137.0
peg = against(COATS_AT, 0.02, F)
home.block(against(COATS_AT, 0.05, F + 1.75) + (0, 0, -0.03), (0.04, 0.95, 0.1), COATS_AT, 'lh_wood', (150, 105, 70))
# Two yellow oilskins on their pegs: the body widens downwards, with a hood above and two sleeves.
for k, tint in ((-0.24, (245, 195, 35)), (0.23, (225, 170, 30))):
    along = polar(1, COATS_AT + 90, 0)
    top = against(COATS_AT, 0.17, F + 1.72) + along * k
    foot = top + (0, 0, -0.98) + inward(COATS_AT) * 0.06
    home.rod(top + (0, 0, -0.16), foot, 0.13, 'lh_plaster', tint, 8, end_radius=0.2)
    home.rod(top + (0, 0, 0.02), top + (0, 0, -0.17), 0.04, 'lh_plaster', tint, 8, end_radius=0.13)      # the shoulders
    for side in (-1, 1):
        shoulder = top + along * 0.12 * side + (0, 0, -0.14)
        home.rod(shoulder, shoulder + along * 0.11 * side + (0, 0, -0.55), 0.06, 'lh_plaster', tint, 6, end_radius=0.05)
    home.rod(top + inward(COATS_AT) * 0.06 + (0, 0, -0.02), top + inward(COATS_AT) * 0.02 + (0, 0, 0.14), 0.1, 'lh_plaster', tint, 8,
             end_radius=0.05)                                                                            # the hood
    for h in (-0.35, -0.55, -0.75):                                                                      # the buttons
        home.block(top + inward(COATS_AT) * (0.19 - h * 0.02) + (0, 0, h), (0.02, 0.03, 0.03), COATS_AT, 'lh_iron', (50, 45, 35))
for k in (-0.33, -0.17, 0.1, 0.26):
    foot = against(COATS_AT, 0.3, F) + polar(k, COATS_AT + 90, 0)
    home.rod(foot, foot + (0, 0, 0.36), 0.06, 'lh_iron', (40, 60, 40), 7)
    home.block(foot + inward(COATS_AT) * 0.07, (0.2, 0.11, 0.09), COATS_AT, 'lh_iron', (40, 60, 40))

home.box_solid(against(COATS_AT, 0.2, F + 1.4) + (0, 0, -0.55), (0.3, 0.95, 0.95), COATS_AT)
# A rug in the middle.
rug = [(x, y, F + 0.012) for x, y in ((-1.0, -0.85), (1.0, -0.85), (1.0, 0.85), (-1.0, 0.85))]
home.poly(rug, (0, 0, 1), 'lh_rug', (215, 200, 185), uv=[(0.03, 0.97), (0.97, 0.97), (0.97, 0.03), (0.03, 0.03)])
# The sea chart above the bed, and a shelf with tins and jars by the stove.
CHART_AT = 350.0
u, n = polar(1, CHART_AT - 90, 0), inward(CHART_AT)
middle = against(CHART_AT, 0.12, F + 2.5) + (0, 0, -0.55)
for wide, high, depth, texture, tint in ((0.6, 0.6, 0.0, 'lh_wood', (120, 85, 55)), (0.55, 0.55, 0.012, 'lh_chart', (255, 255, 255))):
    q = [middle + n * depth + u * a * wide + np.array((0, 0, b * high)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    home.poly(q, n, texture, tint, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
SHELF_AT = 66.0
board = against(SHELF_AT, 0.14, F + 1.75) + (0, 0, -0.25)
home.block(board, (0.18, 0.8, 0.03), SHELF_AT, 'lh_wood', (185, 145, 105))
for k, (radius, high, tint) in enumerate(((0.055, 0.13, (170, 60, 45)), (0.055, 0.13, (70, 120, 80)), (0.07, 0.19, (230, 225, 205)),
                                          (0.045, 0.09, (90, 130, 175)), (0.045, 0.09, (90, 130, 175)))):
    at_ = board + polar(-0.3 + 0.15 * k, SHELF_AT + 90, 0.03)
    home.rod(at_, at_ + (0, 0, high), radius, 'lh_plaster', tint, 8)
    home.rod(at_ + (0, 0, high), at_ + (0, 0, high + 0.018), radius * 1.08, 'lh_iron', (190, 195, 200), 8, True)
# A bucket of coal beside the stove.
pail = against(24.0, 0.5)
home.rod(pail, pail + (0, 0, 0.3), 0.14, tint=(60, 64, 70), sides=10, caps=False, end_radius=0.18)
home.poly([pail + (0, 0, 0.297) + polar(0.181, 36 * k, 0) for k in range(10)], (0, 0, 1), 'lh_concrete', (32, 32, 34))     # full of coal
for k in range(5):
    lump = pail + polar(0.07 * (k > 0), 90 * k, 0.24 + 0.02 * (k == 0))
    home.rod(lump, lump + (0, 0, 0.07), 0.065, tint=(28, 28, 30), sides=5, end_radius=0.03)
home.cylinder_solid(0.19, F, F + 0.4, (pail[0], pail[1]))
home.rod(np.array((pail[0], pail[1], F + 0.2)), np.array((pail[0], pail[1], F + 0.3)), 0.14, 'lh_iron', (22, 22, 24), 8, True)     # coal
# A net on the wall with a lifebuoy, and barrels in front of the boards under the stair.
NET_AT = 318.0
borrowed.append(baked(2945, against(NET_AT, 0.2, F + 2.0) + (0, 0, -1.45), NET_AT + 90, (0.3, 1, 0.45)))
borrowed.append(baked(1461, against(NET_AT, 0.28, F + 1.9) + (0, 0, -0.9), NET_AT + 90, (1, 0.8, 1), only={'cj_s_pole'}))
home.box_solid(against(NET_AT, 0.2, F + 1.9) + (0, 0, -1.35), (0.2, 1.1, 1.4), NET_AT)
# Our own drums: the barrels of the game have rims with one side only, so that half of each rim was missing.
for a_, paint in ((261.0, (150, 52, 42)), (276.0, (72, 108, 140))):
    at_ = polar(inner_radius(a_, ramp(a_)) - 0.3, a_, F)
    at_ = np.array((at_[0], at_[1], F))
    home.cylinder_solid(0.28, F, F + 0.8, (at_[0], at_[1]))
    for low, high, r, tint in ((0.0, 0.78, 0.25, paint), (0.0, 0.035, 0.265, paint), (0.25, 0.28, 0.265, paint),
                               (0.51, 0.54, 0.265, paint), (0.765, 0.8, 0.265, (122, 122, 126)), (0.8, 0.802, 0.235, paint),
                               (0.355, 0.455, 0.253, (224, 214, 180))):
        home.rod(at_ + (0, 0, low), at_ + (0, 0, high), r, tint=tint, sides=10)
    home.rod(at_ + (0.12, 0.05, 0.802), at_ + (0.12, 0.05, 0.825), 0.035, tint=BLACK_IRON, sides=8)
# A pillow at the head of the bed, on the left of someone who gets up, and a folded blanket at its foot.
head = polar(1, BED_AT - 90, 0)
home.block(bed_centre + head * (BED_LONG / 2 - 0.33) + (0, 0, 0.52), (0.6, 0.36, 0.11), BED_AT, 'lh_plaster', (236, 232, 222))
home.block(bed_centre - head * (BED_LONG / 2 - 0.42) + (0, 0, 0.52), (BED_WIDE - 0.14, 0.45, 0.09), BED_AT, 'lh_plaster', (150, 48, 40))
# A wooden strip where the two colours of the wall meet.
for i in range(2, 10):
    a, b = (polar(corner(F + 1.0, j) - 0.015, ANGLES[j], F + 1.0) for j in (i, i + 1))
    home.rod(a, b, 0.028, 'lh_wood', (150, 105, 70), 4, False)
for s_, i, j in ((1, 10, 10), (-1, 1, 2)):      # on to the foot door, along the sides of its recess
    line = [polar(corner(F + 1.0, j) - 0.015, ANGLES[j], F + 1.0), recess(s_, F + 1.0, i), recess(s_, F + 1.0),
            np.array((NOTCH_X, (ENTRY_Y + 0.05) * s_, F + 1.0))]
    for a, b in zip(line, line[1:]):
        home.rod(a + (0.012, 0.012 * s_, 0), b + (0.012, 0.012 * s_, 0), 0.028, 'lh_wood', (150, 105, 70), 4, False)
# A lamp on a long chain from the floor of the lantern room.
home.rod((0, 0, F + 2.75), (0, 0, TOP - 0.12), 0.012, 'lh_iron', (40, 40, 42), 4, False)
home.rod((0, 0, F + 2.55), (0, 0, F + 2.75), 0.3, 'lh_iron', (45, 80, 62), 10, True, end_radius=0.06)
home.rod((0, 0, F + 2.49), (0, 0, F + 2.56), 0.11, 'lh_plaster', (255, 232, 170), 8, True)
# A coil of rope on a peg beside the door.
for radius, out_ in ((0.24, 0.07), (0.2, 0.11), (0.16, 0.08)):
    middle = against(222.0, out_, F + 1.55) + (0, 0, -0.1)
    ring = [middle + polar(radius * math.cos(q), 222.0 + 90, 0) + (0, 0, radius * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 13)]
    for a, b in zip(ring, ring[1:]):
        home.rod(a, b, 0.025, 'lh_wood', (215, 185, 125), 4, False)
home.rod(against(222.0, 0.0, F + 1.55) + (0, 0, 0.14), against(222.0, 0.2, F + 1.55) + (0, 0, 0.14), 0.022, 'lh_wood', (110, 75, 45), 5)
home_thing = make_with(home, borrowed, 'ar_lh_home')

# ---- what the sea has brought: three shelves along the stair
finds, borrowed = Mesh(p), []


def shelf(degrees, above=1.3, wide=0.7):
    z = ramp(degrees) + above
    at_ = polar(wall_radius(degrees, z) - 0.08, degrees, z)
    finds.block(at_, (0.16, wide, 0.03), degrees, 'lh_wood', (185, 145, 105))
    for u_ in (-wide / 2 + 0.08, wide / 2 - 0.08):
        b_ = at_ + polar(u_, degrees + 90, 0)
        finds.rod(b_ + polar(0.07, degrees, -0.16), b_ + polar(-0.05, degrees, 0.0), 0.012, tint=BLACK_IRON, sides=4)
    return at_ + (0, 0, 0.03), polar(1, degrees + 90, 0)


def float_ball(at_, radius, tint):
    """A glass float of a fishing net."""
    levels = [(math.cos(a) * radius, math.sin(a) * radius + radius) for a in np.linspace(-1.25, 1.25, 5)]
    for (r0, z0), (r1, z1) in zip(levels, levels[1:]):
        finds.rod(at_ + (0, 0, z0), at_ + (0, 0, z1), r0, 'lh_plaster', tint, 8, False, r1)
    finds.rod(at_ + (0, 0, levels[-1][1]), at_ + (0, 0, levels[-1][1] + 0.012), levels[-1][0], 'lh_plaster', tint, 8)


s0, along = shelf(300.0)
borrowed.append(baked(902, s0 - along * 0.2, 25, (0.065, 0.065, 0.065), tint=(255, 215, 180)))
float_ball(s0 + along * 0.02, 0.07, (70, 190, 150))
float_ball(s0 + along * 0.2, 0.05, (90, 150, 210))
s0, along = shelf(393.0)
neck = s0 - along * 0.3 + (0, 0, 0.05)
finds.rod(neck + along * 0.08, neck + along * 0.3, 0.05, 'lh_iron', (60, 140, 90), 8, True)         # a bottle that lies on its side
finds.rod(neck, neck + along * 0.08, 0.018, 'lh_iron', (60, 140, 90), 7, True, end_radius=0.04)
finds.rod(neck - along * 0.025, neck, 0.022, 'lh_wood', (190, 150, 100), 7, True)                   # the cork
finds.rod(neck + along * 0.13, neck + along * 0.25, 0.053, 'lh_plaster', (235, 215, 165), 8)        # the letter
float_ball(s0 + along * 0.14, 0.085, (120, 200, 120))
finds.rod(s0 + along * 0.3, s0 + along * 0.3 + (0, 0, 0.14), 0.035, 'lh_wood', (200, 165, 120), 7)
s0, along = shelf(455.0, 1.35)
borrowed.append(baked(2054, s0 - along * 0.17, 455 + 90, (1, 1, 1), tint=(90, 100, 140)))
borrowed.append(baked(1946, s0 + along * 0.17, 30, (0.55, 0.55, 0.55), tint=(230, 215, 190)))
finds_thing = make_with(finds, borrowed, 'ar_lh_finds')

# ---- the lantern room: the lamp on its foot, a chair, a box with the flask
lamp = Mesh(p)
for r0, r1, z0, z1, tint in ((0.36, 0.36, 0.0, 0.08, BLACK_IRON), (0.2, 0.17, 0.08, 0.86, (70, 95, 85)), (0.17, 0.33, 0.86, 1.0, BLACK_IRON),
                             (0.36, 0.36, 1.0, 1.08, BRASS)):
    lamp.rod((0, 0, z0), (0, 0, z1), r0, 'lh_iron' if tint == BRASS else 'lh_concrete', tint, 12, end_radius=r1)
for k in range(4):                  # posts that hold the crown, outside the turning lens
    lamp.rod(polar(0.34, 45 + 90 * k, 1.08), polar(0.34, 45 + 90 * k, 2.3), 0.018, tint=BRASS, texture='lh_iron', sides=5)
lamp.rod((0, 0, 2.3), (0, 0, 2.36), 0.37, tint=BRASS, texture='lh_iron', sides=12)
lamp.rod((0, 0, 2.36), (0, 0, 2.66), 0.3, tint=BRASS, texture='lh_iron', sides=12, end_radius=0.06)
lamp.rod((0, 0, 2.66), (0, 0, ROOF), 0.035, tint=BLACK_IRON)
# The plinth where the camera lies.
PICK_AT = 318.0
pick = polar(0.6, PICK_AT, 0.0)
for k in range(3):
    lamp.rod(pick + polar(0.15, 120 * k, 0), pick + polar(0.09, 120 * k, 0.43), 0.022, 'lh_wood', (140, 100, 70))
lamp.rod(pick + (0, 0, 0.43), pick + (0, 0, 0.47), 0.17, 'lh_wood', (175, 130, 90), 10)
lamp.cylinder_solid(0.36, 0.0, 2.4, sides=10)
lamp.box_solid(pick, (0.3, 0.3, 0.47), PICK_AT)
lamp_thing = lamp.make('ar_lh_lamp')

lens = Mesh(p)
Z0, Z1, R = 1.14, 2.24, 0.27
for k in range(8):
    a, b = 45 * k, 45 * (k + 1)
    q = [polar(R, a, Z0), polar(R, b, Z0), polar(R, b, Z1), polar(R, a, Z1)]
    out = polar(1, a + 22.5, 0)
    uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
    lens.poly(q, out, 'lh_lens', uv=uv, shade=1.35)
    lens.poly([v - out * 0.008 for v in q], -out, 'lh_lens', uv=uv, shade=1.35)
for z in (Z0, Z1):
    ring = [polar(R + 0.01, 45 * k, z) for k in range(9)]
    for a, b in zip(ring, ring[1:]):
        lens.rod(a, b, 0.018, 'lh_iron', BRASS, 4, False)
lens.rod((0, 0, 1.08), (0, 0, 1.5), 0.04, 'lh_iron', BRASS)
for (r0, z0), (r1, z1) in zip(((0.04, 1.5), (0.1, 1.57), (0.11, 1.68)), ((0.1, 1.57), (0.11, 1.68), (0.03, 1.8))):
    lens.rod((0, 0, z0), (0, 0, z1), r0, 'lh_plaster', (255, 250, 200), 8, False, r1)
lens_parts = lens.parts()
for q in lens_parts:
    q.v = q.v - (0, 0, 1.7)
    q.night = np.tile(np.array((255, 236, 180, 255), np.uint8), (len(q.v), 1))
lens_thing = p.make([dff.merge(lens_parts)], (0, 0, 1.7), None, name='ar_lh_lens')
lens_thing.flags |= 0x4 | 0x200000   # drawn last, from both sides
moving.turn(p, lens_thing, 'z', 36, hours=(0, 7, 18, 24))

top, borrowed = Mesh(p), []
# A rocking chair that looks out to the south, at the bay and the bridge.
SEAT_AT = 270.0
seat = polar(1.65, SEAT_AT, TOP)
borrowed.append(baked(2096, seat, SEAT_AT - 270, (1.05, 1.05, 1.0)))
top.box_solid(seat + (0, -0.05, 0), (0.56, 0.74, 0.95), 0)
# A box beside it with the flask and its cup.
crate = polar(2.02, 255.0, TOP)
top.block(crate, (0.36, 0.36, 0.46), 255, 'lh_wood', (175, 135, 90))
top.box_solid(crate, (0.36, 0.36, 0.46), 255)
flask = crate + (-0.05, 0.03, 0.46)
top.rod(flask, flask + (0, 0, 0.27), 0.055, 'lh_iron', (175, 50, 45), 10)
top.rod(flask + (0, 0, 0.27), flask + (0, 0, 0.34), 0.045, 'lh_iron', STEEL, 10)
cup = crate + (0.09, -0.05, 0.46)
top.rod(cup, cup + (0, 0, 0.085), 0.04, 'lh_iron', STEEL, 8)
top_thing = make_with(top, borrowed, 'ar_lh_top')

# ---------------------------------------------------------------------------------------------------- doors
# A double steel door at the foot, and a glass door to the gallery.
LEFT = p.door('steel', (NOTCH_X - 0.07, ENTRY_Y + 0.03, F), -90, (-85, 85))
RIGHT = p.door('steel', (NOTCH_X - 0.07, -ENTRY_Y - 0.03, F), 90, (-85, 85))
GALLERY = p.door('shop_narrow', (DOOR_X, -GALLERY_Y - 0.03, TOP), 90, (-85, 85))

p.remove_door('K_BALI', -2384.5, 2216.1)
p.remove_door('K_BALI', -2378.5, 2215.1)

# Something to find at the top: a camera, on the plinth of the lamp.
CAMERA = world(*(pick + (0, 0, 0.65)))
p.script('AR Lighthouse', people.pickups(b'ARLHSE', tuple(world(0, 0, TOP + 1.0)), [(367, 36, tuple(CAMERA))]))

# ---------------------------------------------------------------------------------------------------- Open San Andreas


def box(half_width, z0, z1):
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (ORIGIN[0] - half_width, ORIGIN[1] - half_width, ORIGIN[2] + z0,
                                               ORIGIN[0] + half_width, ORIGIN[1] + half_width, ORIGIN[2] + z1)


p.ini = '''[Indoor.LighthouseBayside]
Box=%s
Rotation=0.00
Name=SVCUNT
Sky=12
Windows=1

[Indoor.LighthouseBaysideTop]
Box=%s
Rotation=0.00
Name=SVCUNT
Sky=12
Windows=1
''' % (box(3.3, F - 0.2, -2.4), box(2.45, -2.4, ROOF + 0.1))

# ---------------------------------------------------------------------------------------------------- the keeper
h = life.Home(p)
STREET = (-4.6, 0.0)
h.point('street', *STREET, F)
h.point('door', -1.6, 0.0, F)
h.point('middle', -0.3, -0.2, F)
h.point('bedside', *(polar(bed_far - BED_WIDE - 0.45, BED_AT, 0)[:2]), F)
h.point('stove', *((s + inward(STOVE_AT) * 0.75)[:2]), F)
# The keeper writes standing: the add-on needs more room before a chair than there is between this one and the table.
LOG_AT = t + polar(0.8, TABLE_AT - 90, 0)
h.point('table', *((LOG_AT + inward(TABLE_AT) * 0.55)[:2]), F)
h.point('foot', *(polar(walk_radius(FIRST - 16, F), FIRST - 16, F)[:2]), F)
h.link('street', 'door', 'middle', 'bedside')
h.link('middle', 'stove')
h.link('middle', 'table')
h.link('middle', 'foot')
way = ['foot']
for k, a in enumerate(np.linspace(FIRST + 4, ARRIVE, 11)):
    r = walk_radius(a, ramp(a))
    h.point('stair%d' % k, *polar(r, a, 0)[:2], ramp(a))
    way.append('stair%d' % k)
h.link(*way)
h.point('landing', *polar(1.75, ARRIVE + 24, 0)[:2], TOP)
h.point('south', *polar(0.75, 268, 0)[:2], TOP)
h.point('east', *polar(1.15, 304, 0)[:2], TOP)
h.point('window', *polar(1.95, 300, 0)[:2], TOP)
h.link(way[-1], 'landing', 'south', 'east', 'window')
h.spot('bed', 'bedside', tuple(bed_centre[:2]), tuple(inward(BED_AT)[:2]), 'sleep_left', F, up=-0.17)
h.spot('cooking', 'stove', tuple((s + inward(STOVE_AT) * 0.66)[:2]), tuple(-inward(STOVE_AT)[:2]), 'stand', F)
h.spot('writing', 'table', tuple((LOG_AT + inward(TABLE_AT) * 0.5)[:2]), tuple(polar(1, TABLE_AT + 90, 0)[:2]), 'stand', F)
h.spot('watching', 'window', tuple(polar(1.75, 328, 0)[:2]), tuple(polar(1, 328, 0)[:2]), 'look', TOP)
h.spot('chair', 'window', tuple(seat[:2]), (0.0, -1.0), 'sit', TOP, up=0.08)
h.away(-22.0, -2.5, F)
h.away(-24.0, 2.5, F)
h.person(161, 'man', {7: 'bed', 17: 'cooking', 18: 'writing', 20: ('watching', 'chair'), 6: 'cooking'})

# ---------------------------------------------------------------------------------------------------- what must work
# The kit looks at stairs in straight pieces, so we give it the spiral in short ones.
pieces = [(0, 7), (7, 14), (14, LANDING_AT - 1), (LANDING_AT, 28), (28, 33), (33, 38), (38, STEPS - 2)]
for first, last in pieces:
    for a0, a1, k0, k1 in ((first, (first + last) // 2, first, (first + last) // 2), ((first + last) // 2, last, (first + last) // 2, last)):
        ends = [polar(inner_radius(risers[k], F + (k + 1) * RISE) + 0.47, risers[k], F + k * RISE) for k in (a0, a1)]
        stairs.add(p, ends[0], ends[1], 1.0, k1 - k0)

p.street = world(-5.0, 0.0, -7.6)
p.opening((-2.46, -ENTRY_Y, F), (NOTCH_X + 0.02, ENTRY_Y, ENTRY_HIGH), 0)
p.opening((DOOR_X - 0.07, -GALLERY_Y, TOP), (DOOR_X + 0.2, GALLERY_Y, GALLERY_HIGH), 0)
p.opening((DOOR_X - 0.07, -GALLERY_Y, GALLERY_HIGH), (DOOR_X + 0.2, GALLERY_Y, HEAD), 0)    # the pane above the door
for at_angle, z0 in SMALL:
    r = wall_radius(at_angle, z0 + SMALL_HIGH / 2)
    p.opening((r - 0.06, -SMALL_WIDE / 2 - 0.06, z0 - 0.08), (r + THICK + 0.02, SMALL_WIDE / 2 + 0.06, z0 + SMALL_HIGH + 0.08), 0, degrees=at_angle)
for i in range(12):
    a, b = ANGLES[i], ANGLES[i + 1]
    middle = (a + b) / 2
    r = wall_radius(middle, SILL)
    wide = corner(SILL, i, 0.0) * math.sin(math.radians((b - a) / 2)) + 0.05
    p.opening((r - 0.12, -wide, SILL), (r + THICK + 0.05, wide, HEAD), 0, degrees=middle)
p.explain('window: glassblock_law', 'the glass blocks below the sill and above the panes are the wall of the lantern room. The panes are real')
spot = lambda q: world(q[0], q[1], q[2] + 0.2)
p.goals = {
    'inside the door': spot((-1.6, 0.0, F)),
    'at the stove': spot(s + inward(STOVE_AT) * 0.75),
    'at the table': spot(CHAIR + inward(TABLE_AT) * 0.55),
    'beside the bed': spot(polar(bed_far - BED_WIDE - 0.45, BED_AT, F)),
    'at the top of the stair': spot(polar(1.75, ARRIVE + 14, TOP)),
    'at the lamp': spot(polar(1.0, PICK_AT, TOP)),
    'on the gallery': world(3.35, 0.0, 0.3),
    'round the gallery': world(-3.4, 0.0, 0.3),
}
eye = lambda x, y, z: world(x, y, z + 1.65)
EYES = [eye(-1.5, 0.0, F), eye(0.3, 0.3, F), eye(-1.0, -1.2, F), eye(1.4, -0.4, F), eye(-0.8, 1.6, F),
        eye(*polar(walk_radius(375, -3.4), 375, -3.4)), eye(*polar(walk_radius(455, -1.5), 455, -1.5)),
        eye(*polar(1.7, 215, TOP)), eye(*polar(1.7, 300, TOP)), eye(1.5, 0.2, TOP)]


def shot(eye_at, target, fov=85, size=(1600, 1000), cut_at=None, **options):
    return scene.picture(p.things(), world(*eye_at), world(*target), size, fov, cut=None if cut_at is None else ORIGIN[2] + cut_at,
                         **options)


VIEWS = {
    'outside': ((-13, -7, -4.5), (0, 0, -2), 70),
    'outside_top': ((9, -9, 4), (0, 0, 1), 55),
    'room': ((-1.9, -0.3, F + 1.9), (1.5, 0.6, F + 0.7), 95),
    'room_back': ((1.8, -0.6, F + 1.9), (-1.5, 0.6, F + 0.9), 95),
    'bed': ((-0.8, 1.2, F + 2.0), (2.6, -1.0, F + 0.3), 80),
    'table': ((0.9, 0.3, F + 1.7), (-0.2, 3.2, F + 0.9), 70),
    'coats': ((0.6, -0.6, F + 1.6), (-2.3, 2.2, F + 1.1), 75),
    'net': ((-0.5, 1.0, F + 1.6), (1.5, -2.6, F + 0.8), 80),
    'plan_room': ((0.01, 0.0, 6.0), (0, 0, F), 60, -5.7),
    'stair_up': ((-0.6, 0.3, F + 1.0), (0.8, 0.3, 0.0), 100),
    'on_stair': (tuple(polar(walk_radius(345, -4.3), 345, -4.3 + 1.6)), tuple(polar(1.9, 405, -2.2)), 85),
    'shelf': (tuple(polar(1.2, 370, -2.2)), tuple(polar(3.0, 393, -2.3)), 65),
    'lantern': ((*polar(1.9, 215, 0)[:2], 1.7), (0.3, 0.0, 1.0), 95),
    'lantern_chair': ((-0.3, 1.7, 1.7), (0.3, -1.8, 0.6), 80),
    'lantern_door': ((*polar(1.8, 245, 0)[:2], 1.6), (2.4, 0.2, 1.0), 85),
    'opening': ((*polar(1.6, 300, 0)[:2], 1.9), (*polar(1.8, 135, 0)[:2], -0.6), 85),
    'plan_top': ((0.01, 0.0, 9.0), (0, 0, 0), 45, 2.0),
    'gallery': ((3.1, -1.6, 1.6), (2.4, 0.5, 0.9), 85),
}


def view(name, size=(1600, 1000)):
    v = VIEWS[name]
    return shot(v[0], v[1], v[2], size, v[3] if len(v) > 3 else None, swings=p if name.startswith('plan') else None)


if __name__ == '__main__':
    if len(sys.argv) > 1:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name, 'tmp')
        for name in sys.argv[1:] if sys.argv[1] != 'all' else VIEWS:
            view(name).save(os.path.join(out, name + '.png'))
    else:
        problems = p.check(EYES) + checks.inside_out(p.building, p.original)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
        print('stair: from %.0f to %.0f degrees, opening %.0f..%.0f, closed below until %.0f' % (FIRST, ARRIVE, OPEN_FROM, OPEN_TO, UNDER_END))
