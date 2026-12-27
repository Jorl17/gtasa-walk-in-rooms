"""The observatory on Verdant Bluffs. The front doors open into the hall with the clockwork solar system. A short passage with a
stair leads to the great dome: the telescope, the planets in the floor, and a gallery round the wall.

The building (griffithoblas) stands on the map once. The wings stay closed behind the walls of the hall. Everything is in the
frame of the building, which is not turned: +x is the front (east), +y is north.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import checks
import col
import cut
import dff
import life
import moving
import pictures
import scene
import stairs
import txd
from place import Place

p = Place('ObservatoryLS', 'griffithoblas', (1146, -2037), 19660)
B = p.building
ORIGIN = B.position


def local(x, y, z):
    return p.world((x, y, z))[0]


# ---- the measures
F = 3.40                                   # floor, at the height of the porch
CZ = 7.834                                 # top of the walls, under the flat roof of the building
GZ = F + 2.22                              # the gallery
HALL_W, HALL_E, HALL_Y = -36.1, -24.2, 5.8
FACE = -23.9                               # the painted front door
DOOR_HALF, DOOR_HIGH = 1.77, F + 3.17  # two 'great' leaves of 1.80 x 3.21 m cover it
PANEL = 2.17                               # half the width of the painted great door
CX, CY, R = -51.55, -0.15, 9.0             # the great dome
PASS_HALF = 3.5                            # the passage from the hall to the dome
PS, PN = CY - PASS_HALF, CY + PASS_HALF
ARC = math.degrees(math.asin(PASS_HALF / R))
RING_IN = 7.3                              # inner edge of the gallery
STAIR_FOOT, STAIR_TOP, STAIR_S, STEPS = -38.62, -42.82, 2.0, 14
STAIR_N = PN - 0.08
ORRERY = (-30.0, 0.0)
EDGE = [-ARC + 2 * ARC * k / 6 for k in range(6)]                           # angles of the arch
ANGLES = EDGE + [ARC + (360 - 2 * ARC) * k / 40 for k in range(41)]         # from -ARC round to 360-ARC


def polar(r, deg, z=0.0):
    a = math.radians(deg)
    return (CX + r * math.cos(a), CY + r * math.sin(a), z)


# ---- textures
def noise(size, colour, strength, seed, blur=1):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, strength, (size[1] // blur, size[0] // blur))
    n = np.asarray(Image.fromarray(n.astype(np.float32)).resize(size, Image.BILINEAR))
    return Image.fromarray((np.array(colour, float) + n[..., None]).clip(0, 255).astype(np.uint8))


def font(name, size):
    return ImageFont.truetype(name, size)


SWATCHES = {'brass': (184, 146, 70), 'brassd': (122, 94, 44), 'steel': (158, 164, 170), 'steeld': (84, 88, 96),
            'wood': (128, 84, 48), 'woodd': (74, 46, 30), 'red': (128, 32, 36), 'cream': (216, 206, 178),
            'slate': (58, 68, 92), 'black': (24, 24, 26), 'white': (236, 232, 220), 'rock': (82, 66, 54),
            'granite': (134, 130, 124), 'glow': (255, 238, 188), 'blue': (44, 84, 164), 'teal': (116, 190, 190),
            'tan': (204, 164, 104), 'rust': (178, 82, 46), 'green': (72, 112, 82), 'stain': (96, 80, 60),
            'water': (56, 84, 104), 'grey': (128, 122, 116), 'ochre': (206, 170, 110), 'leather': (96, 56, 40), 'sky': (30, 36, 62)}
NAMES = list(SWATCHES)


def atlas():
    out = Image.new('RGB', (512, 512))
    for i, name in enumerate(NAMES):
        out.paste(noise((64, 64), SWATCHES[name], 7, i + 3, 2), (64 * (i % 8), 64 * (i // 8)))
    return out


def plaster(colour, seed):
    return noise((128, 128), colour, 6, seed, 2)


def panels(colour, seed):
    """Dark wood panels with a moulding, one repeat is one panel."""
    out = noise((128, 128), colour, 7, seed, 2)
    d = ImageDraw.Draw(out)
    for y in range(3, 128, 9):
        d.line((0, y, 128, y), fill=tuple(c - 8 for c in colour))
    d.rectangle((12, 14, 116, 114), outline=tuple(c - 30 for c in colour), width=4)
    d.rectangle((17, 19, 111, 109), outline=tuple(min(255, c + 28) for c in colour), width=2)
    return out


def marble():
    out = Image.new('RGB', (256, 256))
    for i in range(2):
        for j in range(2):
            out.paste(noise((128, 128), (188, 178, 156) if (i + j) % 2 else (62, 58, 58), 11, 20 + i * 2 + j, 4), (128 * i, 128 * j))
    d = ImageDraw.Draw(out)
    for v in (0, 128, 255):
        d.line((v, 0, v, 255), fill=(110, 100, 86), width=2)
        d.line((0, v, 255, v), fill=(110, 100, 86), width=2)
    return out


def dome_panel():
    out = noise((128, 128), (74, 86, 112), 6, 31, 2)
    d = ImageDraw.Draw(out)
    d.line((0, 0, 128, 0), fill=(40, 46, 62), width=4)
    d.line((0, 0, 0, 128), fill=(40, 46, 62), width=4)
    for k in range(10, 128, 20):
        for x, y in ((k, 6), (6, k)):
            d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(128, 132, 146))
    return out


def planks():
    out = noise((128, 128), (132, 90, 54), 9, 41, 2)
    d = ImageDraw.Draw(out)
    for k in range(0, 128, 32):
        d.line((0, k, 128, k), fill=(66, 44, 26), width=3)
        d.line((48 + k % 64, k, 48 + k % 64, k + 32), fill=(66, 44, 26), width=2)
    return out


def mosaic():
    """The sun and the nine planets on their ways, laid in small stones that follow the circles."""
    size, per, big = 1024, 1024 / 18.0, 2  # drawn twice as large and made smaller, so no edge is jagged
    rng = random.Random(7)
    out = Image.new('RGB', (size * big, size * big), (30, 34, 50))
    d = ImageDraw.Draw(out)
    mid = size * big / 2
    orbit = [1.95 + 0.62 * i for i in range(9)]
    edges = sorted({*np.arange(0, 9.3, 0.155).round(3), *(round(o + s, 3) for o in orbit for s in (-0.03, 0.03)),
                    1.55, 7.55, 7.9, 8.5})
    edges = [e for i, e in enumerate(edges) if i == 0 or e - edges[i - 1] > 0.02]
    for r0, r1 in zip(edges, edges[1:]):
        r = (r0 + r1) / 2
        base = (36, 50, 90)
        if r > 7.55:
            base = (176, 156, 112) if r < 7.9 else (90, 54, 42) if r < 8.5 else (180, 168, 140)
        if any(abs(r - o) < 0.035 for o in orbit):
            base = (178, 160, 118)
        count = max(8, int(2 * math.pi * r / 0.16))
        turn = rng.random()
        for k in range(count):
            a0, a1 = 2 * math.pi * (k + turn) / count, 2 * math.pi * (k + turn + 0.93) / count
            colour = base
            if r < 1.55:
                colour = (208, 150, 52) if int(math.degrees(a0) // 15) % 2 else (230, 188, 74)
            shade = rng.uniform(-6, 6)
            q = [(mid + rr * per * big * math.cos(a), mid + rr * per * big * math.sin(a))
                 for rr, a in ((r0, a0), (r0, a1), (r1, a1), (r1, a0))]
            d.polygon(q, fill=tuple(int(max(0, min(255, c + shade))) for c in colour))
    out = out.resize((size, size), Image.LANCZOS)
    d = ImageDraw.Draw(out)
    mid = size / 2
    planets = [(0.16, (170, 166, 160)), (0.23, (226, 206, 150)), (0.25, (70, 130, 190)), (0.2, (184, 86, 52)), (0.52, (204, 158, 108)),
               (0.44, (216, 190, 122)), (0.33, (130, 196, 196)), (0.32, (70, 102, 190)), (0.13, (150, 140, 134))]
    for i, ((radius, colour), angle) in enumerate(zip(planets, (20, 145, 265, 75, 205, 325, 120, 240, 0))):
        a = math.radians(angle)
        x, y = mid + orbit[i] * per * math.cos(a), mid - orbit[i] * per * math.sin(a)
        rr = radius * per * 1.45
        disc = Image.new('RGB', (int(rr * 4) + 8, int(rr * 4) + 8))  # twice as large, then made smaller
        dd = ImageDraw.Draw(disc)
        c, big = disc.width / 2, 2 * rr
        dd.ellipse((c - big - 3, c - big - 3, c + big + 3, c + big + 3), fill=(30, 34, 50))
        step = big / max(2, round(big / 9))
        for n in range(round(big / step)):
            r0, r1 = n * step, (n + 1) * step
            count = max(1, int(math.pi * (r0 + r1) / 11))
            for k in range(count):
                a0, a1 = 2 * math.pi * k / count, 2 * math.pi * (k + (0.92 if count > 1 else 1)) / count
                q = [(c + q_r * math.cos(t), c + q_r * math.sin(t)) for q_r, t in
                     [(r1, a0 + (a1 - a0) * j / 8) for j in range(9)] + [(r0 + 1, a0 + (a1 - a0) * j / 8) for j in range(8, -1, -1)]]
                band = 20 if i == 4 and n % 2 else 0
                shade = rng.uniform(-9, 9) - band - (26 if math.cos(a0) > 0.4 and r0 > big * 0.4 else 0)
                dd.polygon(q, fill=tuple(int(max(0, min(255, v + shade))) for v in colour))
        disc = disc.resize((disc.width // 2, disc.height // 2), Image.LANCZOS)
        round_mask = Image.new('L', (disc.width * 4, disc.height * 4))
        m = disc.width * 2
        ImageDraw.Draw(round_mask).ellipse((m - rr * 4, m - rr * 4, m + rr * 4, m + rr * 4), fill=255)
        out.paste(disc, (int(x - disc.width / 2), int(y - disc.height / 2)), round_mask.resize(disc.size, Image.LANCZOS))
        if i == 5:
            d.ellipse((x - rr * 1.9, y - rr * 0.6, x + rr * 1.9, y + rr * 0.6), outline=(236, 214, 150), width=6)
    return out


def chart(seed, title, groups):
    """An old star chart: paper, the circle of the sky, lines between the bright stars."""
    out = noise((512, 512), (214, 196, 154), 8, seed, 4)
    d = ImageDraw.Draw(out)
    ink = (52, 38, 30)
    d.rectangle((8, 8, 503, 503), outline=ink, width=4)
    for r in (206, 196):
        d.ellipse((256 - r, 276 - r, 256 + r, 276 + r), outline=ink, width=2)
    for k in range(12):
        a = math.radians(k * 30)
        d.line((256, 276, 256 + 196 * math.cos(a), 276 + 196 * math.sin(a)), fill=(168, 146, 110), width=1)
    rng = random.Random(seed)
    for _ in range(170):
        a, r = rng.uniform(0, 6.283), 190 * math.sqrt(rng.random())
        x, y = 256 + r * math.cos(a), 276 + r * math.sin(a)
        d.ellipse((x - 1.5, y - 1.5, x + 1.5, y + 1.5), fill=ink)
    f = font('georgiai.ttf', 20)
    for name, stars, links, at in groups:
        for a, b in links:
            d.line((*stars[a], *stars[b]), fill=(122, 46, 34), width=2)
        for x, y in stars:
            d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=ink)
        d.text(at, name, font=f, fill=(122, 46, 34), anchor='mm')
    d.text((256, 40), title, font=font('georgiab.ttf', 30), fill=ink, anchor='mm')
    return out


def card(size, lines, paper=(230, 220, 192), ink=(40, 32, 26), border=True):
    """A printed card. lines: (text, font file, size, y)."""
    out = noise(size, paper, 5, sum(map(ord, lines[0][0])), 2)
    d = ImageDraw.Draw(out)
    if border:
        d.rectangle((5, 5, size[0] - 6, size[1] - 6), outline=ink, width=3)
    for text, face, high, y in lines:
        f = font(face, high)
        assert d.textlength(text, font=f) <= size[0] * 0.9, 'text too wide: ' + text
        d.text((size[0] / 2, y), text, font=f, fill=ink, anchor='mm')
    return out


def moon():
    import assets
    stored = txd.textures(open(assets.GAME + 'models/particle.txd', 'rb').read())
    picture = txd.decode(stored['coronamoon']).convert('RGB').resize((232, 232), Image.LANCZOS)
    out = Image.new('RGB', (256, 256), (6, 8, 18))
    mask = Image.new('L', (232, 232), 0)
    ImageDraw.Draw(mask).ellipse((2, 2, 229, 229), fill=255)
    out.paste(picture, (12, 12), mask)
    return out


DIPPER = ('URSA MAJOR', [(120, 190), (150, 178), (178, 190), (206, 208), (210, 238), (254, 244), (262, 212)],
          [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3)], (170, 152))
ORION = ('ORION', [(300, 300), (368, 312), (322, 356), (334, 358), (346, 360), (304, 420), (372, 412)],
         [(0, 1), (0, 2), (1, 4), (2, 3), (3, 4), (2, 5), (4, 6), (5, 6)], (338, 444))
CASSIOPEIA = ('CASSIOPEIA', [(310, 140), (338, 172), (360, 150), (390, 180), (414, 158)], [(0, 1), (1, 2), (2, 3), (3, 4)], (352, 112))
LEO = ('LEO', [(110, 340), (148, 318), (190, 322), (196, 352), (150, 366), (206, 298), (188, 278)],
       [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (2, 5), (5, 6)], (150, 398))
LYRA = ('LYRA', [(232, 96), (250, 122), (268, 118), (276, 144), (258, 148)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 1)], (214, 80))

p.texture('ob_atlas', atlas(), plain=True)
p.texture('ob_plaster', plaster((206, 194, 164), 11), plain=True)
p.texture('ob_blue', plaster((96, 108, 134), 12), plain=True)
p.texture('ob_wainscot', panels((94, 60, 38), 13), plain=True)
p.texture('ob_marble', marble(), plain=True)
p.texture('ob_dome', dome_panel(), plain=True)
p.texture('ob_planks', planks(), plain=True)
p.texture('ob_mosaic', mosaic(), plain=True)
p.texture('ob_moon', moon(), plain=True)
p.texture('ob_chart1', chart(3, 'THE NORTHERN SKY', (DIPPER, CASSIOPEIA, LYRA)))
p.texture('ob_chart2', chart(8, 'THE SKY IN WINTER', (ORION, LEO)))
p.texture('ob_concrete', noise((256, 256), (140, 137, 130), 9, 11, 2), plain=True)
p.texture('ob_greatdoor', like=('griffobs_las', 'lasbevcit7'))
p.texture('ob_city', pictures.photo((1125, -2000, 108), (1470, -1420, 60), (512, 320), radius=330, fov=62, old=True).resize((512, 256)), plain=True)


def old_photo(eye, target, caption):
    """A brown photograph of the building, with its caption on the paper under it."""
    out = Image.new('RGB', (512, 256), (236, 228, 206))
    out.paste(pictures.photo(eye, target, (492, 204), radius=160, fov=55, old=True), (10, 10))
    d = ImageDraw.Draw(out)
    d.text((256, 236), caption, font=ImageFont.truetype('georgiai.ttf', 24), fill=(60, 42, 28), anchor='mm')
    return out


for name, eye, target, caption in (
        ('ob_photo1', (1062, -2066, 92), (1096, -2037, 74), 'The great dome, finished 1935'),
        ('ob_photo2', (1064, -2002, 80), (1097, -2037, 74), 'The dome from the north side'),
        ('ob_photo3', (1178, -2037, 84), (1118, -2037, 71), 'The front, the day it opened'),
        ('ob_photo4', (1140, -1985, 96), (1108, -2037, 70), 'The hill and the roofs, 1935')):
    p.texture(name, old_photo(eye, target, caption))
p.texture('ob_then', card((512, 256), [('THE SKY FROM THIS HILL', 'georgiab.ttf', 30, 46), ('stars counted on a clear night', 'georgiai.ttf', 24, 86),
                                        ('1935 .... 2,600', 'georgia.ttf', 46, 142), ('1992 ......... 11', 'georgia.ttf', 46, 204)]))
p.texture('ob_orrery', card((512, 128), [('THE SOLAR SYSTEM', 'georgiab.ttf', 40, 44), ('nine planets, turned by clockwork', 'georgiai.ttf', 28, 92)],
                            (184, 146, 70), (48, 34, 14)))
p.texture('ob_coin', card((256, 128), [('THE MOON', 'arialbd.ttf', 34, 36), ('EXPLAINED', 'arialbd.ttf', 34, 74), ('insert 25 cents', 'arial.ttf', 20, 108)],
                          (232, 206, 120)))
p.texture('ob_meteor', card((256, 128), [('METEORITE', 'georgiab.ttf', 30, 42), ('iron, 31 kg. Fell in Bone County', 'georgia.ttf', 15, 88)]))
p.texture('ob_note', card((256, 128), [('Not a sample from Mars.', 'comic.ttf', 19, 42), ('Please leave the bucket.', 'comic.ttf', 19, 88)],
                          (238, 236, 224), (30, 40, 90), border=False))
p.texture('ob_roof', card((256, 128), [('THE ROOF FUND', 'georgiab.ttf', 22, 40), ('for the dome, built 1935', 'georgiai.ttf', 19, 92)]))
p.texture('ob_title', card((1024, 128), [('VERDANT BLUFFS OBSERVATORY', 'georgiab.ttf', 44, 66)], (60, 40, 28), (214, 178, 96)))


# ---- faces
class Mesh:
    """Faces in the frame of the building, or around `origin`, gathered for one model."""

    def __init__(self, origin=(0, 0, 0)):
        self.origin, self.faces, self.solid = np.array(origin, float), {}, col.Collision('new', 0)

    def face(self, points, facing, texture='ob_atlas', uv=None, light=(178, 126), solid=False, shade=True):
        points, facing = np.asarray(points, float), np.asarray(facing, float)
        n = sum(np.cross(points[i], points[(i + 1) % len(points)]) for i in range(len(points)))
        if np.dot(n, facing) < 0:
            points = points[::-1]
            if uv is not None:
                uv = uv[::-1]
        facing = facing / np.linalg.norm(facing)
        k = 0.74 + 0.26 * max(0.0, float(facing @ (0.45, 0.3, 0.84))) if shade else 1.0
        self.faces.setdefault(texture, []).append((points - self.origin, facing, np.asarray(uv, float), (light[0] * k, light[1] * k)))
        if solid:
            self.collide(points)

    def collide(self, points, both=False):
        points = np.asarray(points, float) - self.origin
        t = np.array([(0, k, k + 1) for k in range(1, len(points) - 1)])
        self.solid.add_faces(points, t, 4)
        if both:
            self.solid.add_faces(points, t[:, ::-1], 4)

    def tone(self, points, facing, colour, light=(178, 126), solid=False, shade=True):
        """A face in one of the colours of the atlas."""
        i = NAMES.index(colour)
        corner = np.array([(i % 8) / 8, (i // 8) / 8])
        pts = np.asarray(points, float)
        a, b = sorted(np.argsort(np.ptp(pts, axis=0))[1:])
        span = np.maximum(np.ptp(pts, axis=0), 1e-6)
        uv = corner + 0.015 + 0.095 * np.stack([(pts[:, a] - pts[:, a].min()) / span[a], (pts[:, b] - pts[:, b].min()) / span[b]], 1)
        if colour == 'glow':
            light, shade = (255, 250), False
        self.face(pts, facing, 'ob_atlas', uv, light, solid, shade)

    def tiled(self, points, facing, texture, per=(1.0, 1.0), light=(178, 126), solid=False, shade=True):
        """A face with a texture that repeats every `per` metres."""
        points = np.asarray(points, float)
        facing = np.asarray(facing, float)
        if abs(facing[2]) > 0.7:
            uv = np.stack([points[:, 0] / per[0], points[:, 1] / per[1]], 1)
        else:
            side = np.cross((0, 0, 1), facing)
            side /= np.linalg.norm(side)
            uv = np.stack([points @ side / per[0], -(points[:, 2] - F) / per[1]], 1)
        self.face(points, facing, texture, uv, light, solid, shade)

    def board(self, middle, facing, width, high, texture, light=(200, 150)):
        """A sign or a picture that fills its face once, upright, readable from the side that it faces."""
        middle, facing = np.array(middle, float), np.array(facing, float) / np.linalg.norm(facing)
        right = np.cross((0, 0, 1), facing)
        right /= np.linalg.norm(right)
        up = np.cross(facing, right)
        points = [middle + right * u * width / 2 + up * v * high / 2 for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.face(points, facing, texture, [(0, 1), (1, 1), (1, 0), (0, 0)], light, shade=False)

    def framed(self, middle, facing, width, high, texture, frame='woodd'):
        middle, facing = np.array(middle, float), np.array(facing, float) / np.linalg.norm(facing)
        right = np.cross((0, 0, 1), facing)
        right /= np.linalg.norm(right)
        self.block(middle + facing * 0.015, (right * (width + 0.1) / 2, facing * 0.015, (0, 0, (high + 0.1) / 2)), frame)
        self.board(middle + facing * 0.034, facing, width, high, texture)

    def block(self, middle, axes, colour, solid=False, light=(178, 126), skip=()):
        """A box with any direction: axes are its three half sides."""
        middle = np.array(middle, float)
        axes = [np.array(a, float) for a in axes]
        for k in range(3):
            a, b = [axes[i] for i in range(3) if i != k]
            for side in (-1, 1):
                if (k, side) in skip:
                    continue
                c = middle + axes[k] * side
                self.tone([c - a - b, c + a - b, c + a + b, c - a + b], axes[k] * side, colour, light, solid)

    def box(self, low, high, colour, solid=False, light=(178, 126), skip=()):
        low, high = np.array(low, float), np.array(high, float)
        h = (high - low) / 2
        self.block((low + high) / 2, ((h[0], 0, 0), (0, h[1], 0), (0, 0, h[2])), colour, solid, light, skip)

    def hull(self, low, high):
        """Collision of a box, without faces."""
        x0, y0, z0 = low
        x1, y1, z1 = high
        for q in ([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], [(x1, y1, z0), (x1, y0, z0), (x1, y0, z1), (x1, y1, z1)],
                  [(x1, y0, z0), (x0, y0, z0), (x0, y0, z1), (x1, y0, z1)], [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)],
                  [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]):
            self.collide(q, both=True)

    def tube(self, a, b, r0, r1, colour, n=10, caps=(True, True), light=(178, 126)):
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        u = np.cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0))
        u /= np.linalg.norm(u)
        v = np.cross(d, u)
        ring = [math.cos(2 * math.pi * k / n) * u + math.sin(2 * math.pi * k / n) * v for k in range(n)]
        for k in range(n):
            s, t = ring[k], ring[(k + 1) % n]
            q = [a + s * r0, a + t * r0, b + t * r1, b + s * r1]
            if r1 < 1e-4:
                q = q[:3]
            self.tone(q, s + t, colour, light)
        if caps[0] and r0 > 1e-4:
            self.tone([a + s * r0 for s in ring], -d, colour, light)
        if caps[1] and r1 > 1e-4:
            self.tone([b + s * r1 for s in ring], d, colour, light)

    def ball(self, middle, radius, colour, n=10, rows=6, light=(178, 126), squash=(1, 1, 1), rough=0.0, seed=1):
        rng = random.Random(seed)
        bump = [[1 + rng.uniform(-rough, rough) for _ in range(n)] for _ in range(rows + 1)]
        middle, squash = np.array(middle, float), np.array(squash, float)

        def at(i, j):
            lat, lon = math.pi * i / rows - math.pi / 2, 2 * math.pi * j / n
            k = 1 if i in (0, rows) else bump[i][j % n]
            return middle + squash * radius * k * np.array([math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat)])

        for i in range(rows):
            for j in range(n):
                q = [at(i, j), at(i, j + 1), at(i + 1, j + 1), at(i + 1, j)]
                if i == 0:
                    q = [q[0], q[2], q[3]]
                elif i == rows - 1:
                    q = q[:3]
                self.tone(q, sum(q) / len(q) - middle, colour, light)

    def hoop(self, middle, r0, r1, colour, n=24, high=0.04, axis=(0, 0, 1), light=(178, 126)):
        """A flat ring with thickness around an axis."""
        middle, d = np.array(middle, float), np.array(axis, float) / np.linalg.norm(axis)
        u = np.cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0))
        u /= np.linalg.norm(u)
        v = np.cross(d, u)
        for k in range(n):
            s, t = (math.cos(2 * math.pi * i / n) * u + math.sin(2 * math.pi * i / n) * v for i in (k, k + 1))
            top, bottom = middle + d * high / 2, middle - d * high / 2
            self.tone([top + s * r0, top + s * r1, top + t * r1, top + t * r0], d, colour, light)
            self.tone([bottom + s * r0, bottom + s * r1, bottom + t * r1, bottom + t * r0], -d, colour, light)
            self.tone([bottom + s * r1, bottom + t * r1, top + t * r1, top + s * r1], s + t, colour, light)
            self.tone([bottom + s * r0, bottom + t * r0, top + t * r0, top + s * r0], -(s + t), colour, light)

    def parts(self):
        out = []
        for texture, group in self.faces.items():
            v, t, uvs, normals, day, night = [], [], [], [], [], []
            for points, facing, uv, light in group:
                base = len(v)
                v += list(points)
                uvs += list(uv)
                normals += [facing] * len(points)
                day += [(min(255, light[0]), min(255, light[0] * 0.98), min(255, light[0] * 0.95), 255)] * len(points)
                night += [(min(255, light[1]), min(255, light[1] * 0.93), min(255, light[1] * 0.84), 255)] * len(points)
                t += [(base, base + k, base + k + 1) for k in range(1, len(points) - 1)]
            material = dff.material('', (160, 190, 200, 48)) if texture == 'glass' else dff.material(texture)
            out.append(dff.Part(np.array(v), t, np.zeros(len(t), int), [material], uvs, np.array(normals),
                                np.array(day, np.uint8), np.array(night, np.uint8)))
        return out

    def make(self, name, position=None):
        at = self.origin if position is None else position
        parts = self.parts()
        return p.make([dff.merge(parts)], tuple(at), self.solid, name=name)


# ---- open the building: the front door, and the space of the rooms
def round_boxes():
    """Twelve turned boxes that fill the circle under the dome. Their corners lie on the circle, so none of them
    reaches into the wall of the drum around it."""
    r, t = R + 0.09, math.radians(7.5)
    for k in range(12):
        a = k * 2 * t
        rows = np.array([(math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1)])
        yield (-r * math.cos(t), -r * math.sin(t)), (r * math.cos(t), r * math.sin(t)), dict(rows=rows, origin=np.array((CX, CY, 0.0)))


parts = B.parts
low, high = (FACE - 0.4, -DOOR_HALF, F - 0.01), (FACE + 0.02, DOOR_HALF, DOOR_HIGH)
parts = [cut.part(q, low, high) for q in parts]
for a, b, frame in round_boxes():
    parts = [cut.part(q, (*a, F - 0.05), (*b, 16.0), **frame) for q in parts]
solid = B.collision
for low, high in [((HALL_E - 0.1, -DOOR_HALF - 0.03, F - 0.01), (-22.6, DOOR_HALF + 0.03, DOOR_HIGH + 0.05)),
                  ((HALL_W - 0.1, -HALL_Y, F - 0.01), (HALL_E, HALL_Y, CZ + 0.05)),
                  ((CX + 7.5, PS, F - 0.3), (HALL_W, PN, CZ + 0.05))]:
    solid = cut.collision(solid, low, high)
for a, b, frame in round_boxes():
    solid = cut.collision(solid, (*a, F - 0.3), (*b, 16.0), **frame)
p.change_building(parts, solid)

# The rim of the dome of the map (grifftop2) hangs 40 cm under the flat roof, into the passage. Cut off what is under the roof.
TOP = next(t for t in p.context if t.name == 'grifftop2')
low, high = np.array((CX - 11.0, CY - 11.0, F)), np.array((CX + 11.0, CY + 11.0, CZ + 0.02))
frame = dict(rows=B.rows @ TOP.rows.T, origin=TOP.local(ORIGIN[None])[0])
dome_top = scene.Thing(TOP.name, TOP.archive, TOP.position, TOP.rows, [cut.part(q, low, high, **frame) for q in TOP.parts],
                       cut.collision(TOP.collision, low, high, **frame), TOP.number, TOP.quaternion)
p.context[p.context.index(TOP)] = dome_top
# The inside of that dome is inside the building, which the checks only know from griffithoblas.
p.in_game = scene.Thing(B.name, B.archive, B.position, B.rows, B.parts, col.Collision(B.name, B.number), B.number)
p.in_game.solid = lambda shell=p.original: np.concatenate([shell.solid(), np.concatenate([TOP.world(q.v)[q.t] for q in TOP.parts])])

# ---- the walls, floors and ceilings
room = Mesh()


def wall(a, b, facing, bottom=F, top=CZ, upper='ob_plaster', light=(182, 132), wainscot=True):
    """An upright wall from a to b (x, y), with wood below and plaster above."""
    a, b = np.array(a, float), np.array(b, float)
    pieces = [(bottom, min(top, F + 1.1), 'ob_wainscot', (1.1, 1.1)), (max(bottom, F + 1.1), top, upper, (2.0, 2.0))] if wainscot \
        else [(bottom, top, upper, (2.0, 2.0))]
    for z0, z1, texture, per in pieces:
        if z1 - z0 > 0.01:
            q = [(*a, z0), (*b, z0), (*b, z1), (*a, z1)]
            room.tiled(q, (*facing, 0), texture, per, light)
            room.collide(q, both=True)


def rail_line(a, b, facing, z, colour='woodd', deep=0.05, high=0.07):
    """A moulding along a wall."""
    a, b, n = np.array((*a, z), float), np.array((*b, z), float), np.array((*facing, 0), float)
    along = b - a
    room.block((a + b) / 2 + n * deep / 2, (along / 2, n * deep / 2, (0, 0, high / 2)), colour, skip=((1, -1),))


# the hall
room.tiled([(HALL_W, -HALL_Y, F), (HALL_E, -HALL_Y, F), (HALL_E, HALL_Y, F), (HALL_W, HALL_Y, F)], (0, 0, 1), 'ob_marble', (1.6, 1.6),
           (188, 138), solid=True)
room.tiled([(HALL_W, -HALL_Y, CZ), (HALL_E, -HALL_Y, CZ), (HALL_E, HALL_Y, CZ), (HALL_W, HALL_Y, CZ)], (0, 0, -1), 'ob_plaster', (2, 2),
           (205, 146), solid=True)
for x in (-33.2, -30.2, -27.2):  # beams of the ceiling
    room.box((x - 0.12, -HALL_Y, CZ - 0.22), (x + 0.12, HALL_Y, CZ), 'woodd', skip=((2, 1),))
room.box((HALL_W, -0.12, CZ - 0.18), (HALL_E, 0.12, CZ - 0.01), 'woodd', skip=((2, 1),))
for a, b, facing in (((HALL_E, -HALL_Y), (HALL_E, -PANEL), (-1, 0)), ((HALL_E, PANEL), (HALL_E, HALL_Y), (-1, 0)),
                     ((HALL_W, -HALL_Y), (HALL_W, PS), (1, 0)), ((HALL_W, PN), (HALL_W, HALL_Y), (1, 0)),
                     ((HALL_W, HALL_Y), (HALL_E, HALL_Y), (0, -1)), ((HALL_W, -HALL_Y), (HALL_E, -HALL_Y), (0, 1))):
    wall(a, b, facing)
    for z, high in ((F + 1.1, 0.08), (F + 0.06, 0.12), (CZ - 0.1, 0.2)):
        rail_line(a, b, facing, z, high=high)
# the same dark wood inside: the picture of the painted door around and over the two leaves
for y0, y1, z0 in ((-PANEL, -DOOR_HALF, F), (DOOR_HALF, PANEL, F), (-DOOR_HALF, DOOR_HALF, DOOR_HIGH)):
    q = [(HALL_E, y0, z0), (HALL_E, y1, z0), (HALL_E, y1, CZ), (HALL_E, y0, CZ)]
    room.face(q, (-1, 0, 0), 'ob_greatdoor', [((y + 2.16) / 4.33, -(z - 3.3) / 4.9) for _, y, z in q], (160, 110), solid=True, shade=False)
rail_line((HALL_E, -PANEL), (HALL_E, PANEL), (-1, 0), CZ - 0.1, high=0.2)
# the front door: the sides of the hole, and a step under it
for y, n in ((-DOOR_HALF, 1), (DOOR_HALF, -1)):
    q = [(HALL_E, y, F), (FACE + 0.003, y, F), (FACE + 0.003, y, DOOR_HIGH), (HALL_E, y, DOOR_HIGH)]
    room.tiled(q, (0, n, 0), 'ob_greatdoor', (4.33, 4.9))
    room.collide(q, both=True)
room.tiled([(HALL_E, -DOOR_HALF, DOOR_HIGH), (FACE + 0.003, -DOOR_HALF, DOOR_HIGH), (FACE + 0.003, DOOR_HALF, DOOR_HIGH), (HALL_E, DOOR_HALF, DOOR_HIGH)],
           (0, 0, -1), 'ob_greatdoor', (4.33, 4.9))
for x0, x1, texture in ((HALL_E, FACE - 0.11, 'ob_marble'), (FACE - 0.11, FACE + 0.01, 'ob_concrete')):  # a stone sill outside the leaves
    room.tiled([(x0, -DOOR_HALF, F), (x1, -DOOR_HALF, F), (x1, DOOR_HALF, F), (x0, DOOR_HALF, F)], (0, 0, 1), texture, (1.6, 1.6), solid=True)

# the passage
arch = [polar(R, a) for a in EDGE + [ARC]]
for z, facing, texture, light in ((F, 1, 'ob_marble', (188, 138)), (CZ, -1, 'ob_plaster', (200, 140))):
    for (x0, y0, _), (x1, y1, _) in zip(arch, arch[1:]):
        room.tiled([(x0, y0, z), (HALL_W, y0, z), (HALL_W, y1, z), (x1, y1, z)], (0, 0, facing), texture, (1.6, 1.6), light, solid=True)
for y, facing in ((PS, 1), (PN, -1)):
    a, b = (polar(R, -ARC if facing > 0 else ARC)[0], y), (HALL_W, y)
    wall(a, b, (0, facing))
    for z, high in ((F + 1.1, 0.08), (CZ - 0.1, 0.2)):
        rail_line(a, b, (0, facing), z, high=high)
for y in (PS, PN - 0.3):  # posts of the arch to the hall
    room.box((HALL_W - 0.3, y, F), (HALL_W + 0.06, y + 0.3, CZ), 'woodd', solid=True)

# the drum under the dome
for a0, a1 in zip(ANGLES, ANGLES[1:]):
    if a0 < ARC - 0.01:
        continue
    mid = math.radians((a0 + a1) / 2)
    wall(polar(R, a0)[:2], polar(R, a1)[:2], (-math.cos(mid), -math.sin(mid)), upper='ob_blue', light=(162, 122))
    rail_line(polar(R, a0)[:2], polar(R, a1)[:2], (-math.cos(mid), -math.sin(mid)), F + 1.1)
for a0, a1 in zip(ANGLES, ANGLES[1:]):  # the ring of brass where the dome begins, all the way round
    mid = math.radians((a0 + a1) / 2)
    a, b, n = np.array(polar(R, a0, CZ - 0.04)), np.array(polar(R, a1, CZ - 0.04)), np.array((-math.cos(mid), -math.sin(mid), 0))
    room.block((a + b) / 2 + n * 0.035, ((b - a) / 2, n * 0.035, (0, 0, 0.07)), 'brassd', skip=() if a0 < ARC - 0.01 else ((1, -1),))
# the planets in the floor
for a0, a1 in zip(ANGLES, ANGLES[1:]):
    q = [(CX, CY, F), polar(R, a0, F), polar(R, a1, F)]
    uv = [(0.5 + (x - CX) / 18.0, 0.5 - (y - CY) / 18.0) for x, y, _ in q]
    room.face(q, (0, 0, 1), 'ob_mosaic', uv, (188, 140), solid=True, shade=False)

# the stair to the gallery
run, rise = (STAIR_FOOT - STAIR_TOP) / STEPS, (GZ - F) / STEPS
for i in range(STEPS):
    x1, x0, z = STAIR_FOOT - i * run, STAIR_FOOT - (i + 1) * run, F + (i + 1) * rise
    room.tiled([(x0, STAIR_S, z), (x1, STAIR_S, z), (x1, STAIR_N, z), (x0, STAIR_N, z)], (0, 0, 1), 'ob_planks', (1.3, 1.3), solid=True)
    q = [(x1, STAIR_S, z - rise), (x1, STAIR_N, z - rise), (x1, STAIR_N, z), (x1, STAIR_S, z)]
    room.tiled(q, (1, 0, 0), 'ob_wainscot', (1.3, rise), solid=True)
    q = [(x0, STAIR_S, F), (x1, STAIR_S, F), (x1, STAIR_S, z), (x0, STAIR_S, z)]
    room.tiled(q, (0, -1, 0), 'ob_wainscot', (1.1, 1.1))
    room.collide(q, both=True)
    q = [(x0, STAIR_N, F), (x1, STAIR_N, F), (x1, STAIR_N, z), (x0, STAIR_N, z)]
    room.tiled(q, (0, 1, 0), 'ob_wainscot', (1.1, 1.1))
    room.box((x0, STAIR_S, z - 0.03), (x1 + 0.03, STAIR_S + 0.06, z + 0.012), 'brass')
    if i % 2 == 0:
        room.tube((x1 - run / 2, STAIR_S + 0.05, z), (x1 - run / 2, STAIR_S + 0.05, z + 0.93), 0.022, 0.022, 'brassd', 5, (False, True))
room.tube((STAIR_FOOT + 0.05, STAIR_S + 0.05, F + 0.95), (STAIR_TOP, STAIR_S + 0.05, GZ + 0.95), 0.038, 0.038, 'brass', 7)
room.tube((STAIR_FOOT + 0.05, STAIR_S + 0.05, F), (STAIR_FOOT + 0.05, STAIR_S + 0.05, F + 1.0), 0.05, 0.05, 'brass', 7)
room.collide([(STAIR_FOOT, STAIR_S + 0.03, F), (STAIR_TOP, STAIR_S + 0.03, GZ), (STAIR_TOP, STAIR_S + 0.03, GZ + 1.0),
              (STAIR_FOOT, STAIR_S + 0.03, F + 1.0)], both=True)
q = [(STAIR_TOP, STAIR_S, F), (STAIR_TOP, STAIR_N, F), (STAIR_TOP, STAIR_N, GZ - 0.15), (STAIR_TOP, STAIR_S, GZ - 0.15)]
room.tiled(q, (-1, 0, 0), 'ob_wainscot', (1.1, 1.1))
room.collide(q, both=True)

# the landing at the top of the stair, up to the edge of the gallery
corners = [polar(R, math.degrees(math.asin((y - CY) / R)))[:2] for y in (STAIR_S, 2.7, PN)]
land = [(STAIR_TOP, STAIR_S), (STAIR_TOP, PN)] + corners[::-1]
for z, n, solid_ in ((GZ, 1, True), (GZ - 0.15, -1, False)):
    room.tiled([(x, y, z) for x, y in land], (0, 0, n), 'ob_planks', (1.3, 1.3), solid=solid_)


def lintel(x, y0, y1, z0, texture='ob_plaster'):
    """A wall above a way through, seen from both sides."""
    for dx, n in ((0.0, 1), (-0.14, -1)):
        room.tiled([(x + dx, y0, z0), (x + dx, y1, z0), (x + dx, y1, CZ), (x + dx, y0, CZ)], (n, 0, 0), texture, (2, 2), (182, 132), solid=True)
    room.tiled([(x - 0.14, y0, z0), (x, y0, z0), (x, y1, z0), (x - 0.14, y1, z0)], (0, 0, -1), 'ob_wainscot', (1.1, 1.1))
    for y, n in ((y0, -1), (y1, 1)):  # its ends
        room.tiled([(x - 0.14, y, z0), (x, y, z0), (x, y, CZ), (x - 0.14, y, CZ)], (0, n, 0), texture, (2, 2), (182, 132))
    room.box((x - 0.16, y0, z0 - 0.005), (x + 0.02, y1, z0 + 0.12), 'woodd')


lintel(HALL_W, PS, PN, F + 3.15)


# the gallery
def rail(points, high=1.0, closed=False):
    """A brass rail on posts along these points on the floor, solid."""
    for a, b in zip(points, points[1:]):
        a, b = np.array(a, float), np.array(b, float)
        up = np.array((0, 0, high))
        room.tube(a + up, b + up, 0.035, 0.035, 'brass', 6, (False, False))
        room.tube(a + up * 0.5, b + up * 0.5, 0.014, 0.014, 'brassd', 4, (False, False))
        room.collide([a, b, b + up, a + up], both=True)
        room.tube(a, a + up, 0.025, 0.025, 'brassd', 5, (False, True))
        room.tube((a + b) / 2, (a + b) / 2 + up, 0.012, 0.012, 'brassd', 4, (False, True))
    a = np.array(points[-1], float)
    room.tube(a, a + (0, 0, high), 0.025, 0.025, 'brassd', 5, (False, True))


for a0, a1 in zip(ANGLES, ANGLES[1:]):
    top = [polar(RING_IN, a0, GZ), polar(R, a0, GZ), polar(R, a1, GZ), polar(RING_IN, a1, GZ)]
    room.tiled(top, (0, 0, 1), 'ob_planks', (1.3, 1.3), (175, 128), solid=True)
    room.tiled([(x, y, GZ - 0.15) for x, y, _ in top], (0, 0, -1), 'ob_wainscot', (1.1, 1.1), (170, 130))
    mid = math.radians((a0 + a1) / 2)
    q = [polar(RING_IN, a0, GZ - 0.17), polar(RING_IN, a1, GZ - 0.17), polar(RING_IN, a1, GZ), polar(RING_IN, a0, GZ)]
    room.tone(q, (-math.cos(mid), -math.sin(mid), 0), 'brassd')
    room.tone(q, (math.cos(mid), math.sin(mid), 0), 'brassd')
for a0, a1 in zip(EDGE + [ARC], (EDGE + [ARC])[1:]):
    q = [polar(R, a0, GZ - 0.15), polar(R, a1, GZ - 0.15), polar(R, a1, GZ), polar(R, a0, GZ)]
    room.tone(q, (1, 0, 0), 'brassd')
rail([polar(RING_IN + 0.08, a, GZ) for a in range(0, 361, 10)])
STAIR_ANGLE = math.degrees(math.asin((STAIR_S - 0.05 - CY) / R))
rail([polar(R - 0.06, a, GZ) for a in np.linspace(-ARC, STAIR_ANGLE, 5)])
POSTS = range(30, 331, 30)
for a in POSTS:  # columns under the gallery, each with a lamp that looks to the wall
    x, y, _ = polar(RING_IN + 0.12, a)
    room.tube((x, y, F), (x, y, F + 0.12), 0.14, 0.14, 'brassd', 8, (False, True))
    room.tube((x, y, F + 0.12), (x, y, GZ - 0.3), 0.075, 0.065, 'steeld', 8, (False, False))
    room.tube((x, y, GZ - 0.3), (x, y, GZ - 0.15), 0.07, 0.15, 'brass', 8, (False, False))
    room.hull((x - 0.09, y - 0.09, F), (x + 0.09, y + 0.09, GZ - 0.15))
room_thing = room.make('ob_shell')

# ---- the dome from inside
dome = Mesh()
PROFILE = [(R, CZ), (8.75, 8.884), (8.0, 10.484), (6.9, 12.284), (5.4, 13.684), (3.6, 14.884), (0.0, 15.584)]
for a0, a1 in zip(ANGLES, ANGLES[1:]):
    mid = (a0 + a1) / 2 % 360
    for row, ((r0, z0), (r1, z1)) in enumerate(zip(PROFILE, PROFILE[1:])):
        q = [polar(r0, a0, z0), polar(r0, a1, z0), polar(r1, a1, z1)] + ([polar(r1, a0, z1)] if r1 else [])
        inward = np.array((CX, CY, 7.0)) - sum(np.array(v) for v in q) / len(q)
        shutter = abs(mid - 180) < 9 and row >= 1
        stain = 128 < mid < 145 and row in (2, 3)
        uv = [(a0 / 14, row * 1.0), (a1 / 14, row * 1.0), (a1 / 14, row + 1.0)] + ([(a0 / 14, row + 1.0)] if r1 else [])
        if shutter:
            dome.tone(q, inward, 'sky', (170, 140), solid=True)
        elif stain:
            dome.tone(q, inward, 'stain', (140, 108), solid=True)
        else:
            dome.face(q, inward, 'ob_dome', uv, (150 + row * 4, 112 + row * 3), solid=True)
for a in range(15, 360, 30):  # the ribs
    if abs(a - 180) < 20:
        continue
    for (r0, z0), (r1, z1) in zip(PROFILE, PROFILE[1:-1]):
        dome.tube(polar(r0 - 0.09, a, z0), polar(r1 - 0.09, a, z1), 0.07, 0.07, 'brassd', 4, (True, False), (150, 116))
for a in (171, 189):  # the rails of the shutter, and the chain that opens it
    for (r0, z0), (r1, z1) in zip(PROFILE, PROFILE[1:-1]):
        dome.tube(polar(r0 - 0.1, a, z0), polar(r1 - 0.1, a, z1), 0.09, 0.09, 'steel', 5, (True, False), (170, 130))
dome.tube(polar(8.62, 169, CZ + 1.3), polar(8.86, 169, F + 1.2), 0.012, 0.012, 'steeld', 4)
end = np.array(polar(8.86, 169, F + 1.2))
for k in range(3):  # the hand wheel of the chain
    a = k * math.pi / 3
    arm = 0.17 * np.array((-math.sin(math.radians(169)) * math.cos(a), math.cos(math.radians(169)) * math.cos(a), math.sin(a)))
    dome.tube(end - arm, end + arm, 0.02, 0.02, 'brass', 5)
rim = []
for k in range(9):
    a = k * math.pi / 4
    rim.append(end + 0.17 * np.array((-math.sin(math.radians(169)) * math.cos(a), math.cos(math.radians(169)) * math.cos(a), math.sin(a))))
for a, b in zip(rim, rim[1:]):
    dome.tube(a, b, 0.022, 0.022, 'brass', 5, (True, True))
dome_thing = dome.make('ob_dome_in')

# ---- the telescope
tel = Mesh()
C = np.array((CX, CY, F))
ELEVATION = math.radians(50)
AXIS = np.array((-math.cos(ELEVATION), 0, math.sin(ELEVATION)))  # from the eyepiece to the sky, through the shutter
PIVOT = C + (0, 0, 4.74)  # puts the eyepiece 0.7 m above the seat, the eye height of who sits there


def stone(z0, z1, r0, r1, n=12):
    """A round piece of the foot of concrete, with its flat top."""
    ring = [np.array((math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n), 0)) for k in range(n)]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        tel.tiled([C + a * r0 + (0, 0, z0), C + b * r0 + (0, 0, z0), C + b * r1 + (0, 0, z1), C + a * r1 + (0, 0, z1)], a + b, 'ob_concrete',
                  (1.5, 1.5))
    tel.tiled([C + a * r1 + (0, 0, z1) for a in ring], (0, 0, 1), 'ob_concrete', (1.5, 1.5))


stone(0, 0.25, 1.35, 1.35)
stone(0.25, 2.3, 0.95, 0.62)
tel.hoop(C + (0, 0, 2.36), 0.0, 0.76, 'brass', 16, 0.14)
tel.tube(C + (0, 0, 2.4), C + (0, 0, 3.64), 0.42, 0.34, 'steeld', 10)
tel.box(C + (-0.45, -0.95, 3.54), C + (0.45, 0.95, 3.84), 'steeld')
for y in (-0.82, 0.82):  # the fork that holds the tube
    tel.block(PIVOT + (0, y, -0.45), ((0.24, 0, 0), (0, 0.12, 0), (0, 0, 0.7)), 'steeld')
    tel.tube(PIVOT + (0, y - 0.17, 0), PIVOT + (0, y + 0.17, 0), 0.27, 0.27, 'brass', 12)
    tel.tube(PIVOT + (0, y * 1.21, 0), PIVOT + (0, y * 1.32, 0), 0.09, 0.09, 'brassd', 8)
tel.tube(PIVOT + (0, -0.75, 0), PIVOT + (0, 0.75, 0), 0.13, 0.13, 'steel', 8)
LOW_END, HIGH_END = PIVOT - AXIS * 3.2, PIVOT + AXIS * 3.2
tel.tube(LOW_END, HIGH_END, 0.46, 0.46, 'brass', 16, (True, False))
for t, r, colour, long in ((-3.2, 0.54, 'steel', 0.3), (-1.7, 0.51, 'brassd', 0.14), (-0.28, 0.55, 'steeld', 0.56), (1.6, 0.51, 'brassd', 0.14),
                           (3.0, 0.55, 'steel', 0.6)):
    tel.tube(PIVOT + AXIS * t, PIVOT + AXIS * (t + long), r, r, colour, 16, (True, True))
tel.tube(PIVOT + AXIS * 3.58, PIVOT + AXIS * 3.615, 0.42, 0.42, 'sky', 16)  # the glass at the front
side = np.cross(AXIS, (0, 1, 0))
side *= np.sign(side[2])  # the upper side of the tube
finder = side * 0.68
tel.tube(PIVOT - AXIS * 2.6 + finder, PIVOT - AXIS * 0.9 + finder, 0.11, 0.11, 'steel', 8)
for t in (-2.4, -1.1):
    tel.tube(PIVOT + AXIS * t + side * 0.45, PIVOT + AXIS * t + finder, 0.035, 0.035, 'brassd', 5)
# the eyepiece: a tube out of the lower end, bent to the seat
e0 = LOW_END - AXIS * 0.3
tel.tube(LOW_END, e0, 0.11, 0.09, 'steeld', 8)
e1 = e0 + (0.3, 0, -0.04)
tel.tube(e0, e1, 0.07, 0.055, 'brass', 8)
tel.tube(e1, e1 + (0.09, 0, -0.01), 0.05, 0.05, 'black', 8)
# wheels to move it by hand, and the rods that go to them
for y in (-1.22, 1.22):
    hub = C + (0.55, y, 2.75)
    tel.hoop(hub, 0.3, 0.36, 'brass', 16, 0.05, (0, 1, 0))
    for k in range(4):
        a = math.pi * k / 4
        tel.tube(hub + (0.31 * math.cos(a), 0, 0.31 * math.sin(a)), hub - (0.31 * math.cos(a), 0, 0.31 * math.sin(a)), 0.016, 0.016, 'brassd', 4)
    tel.tube(hub, C + (0.05, y * 0.6, 2.95), 0.035, 0.035, 'steel', 6)
tel.hoop(PIVOT + (0, 1.0, 0), 0.46, 0.62, 'brass', 24, 0.07, (0, 1, 0))
for k in range(24):  # the teeth of the great wheel
    a = 2 * math.pi * k / 24
    tel.block(PIVOT + (0.65 * math.cos(a), 1.0, 0.65 * math.sin(a)), ((0.035, 0, 0), (0, 0.03, 0), (0, 0, 0.035)), 'brassd')
tel.tube(PIVOT + (0, -0.9, 0), PIVOT + (0, -1.55, -0.6), 0.06, 0.06, 'steel', 8)  # the counterweight
tel.tube(PIVOT + (0, -1.5, -0.55), PIVOT + (0, -1.75, -0.78), 0.28, 0.28, 'steeld', 12)
tel.hull(C + (-1.0, -1.35, 0), C + (1.0, 1.35, 2.5))

# the observing ladder with the small seat at the eyepiece
EYE = e1
for i in range(4):  # steps from the outer end up to the platform
    z, x = 0.2 * (i + 1), 3.75 - 0.27 * i
    tel.box(C + (x - 0.27, -0.42, z - 0.05), C + (x, 0.42, z), 'wood')
for y in (-0.46, 0.46):
    tel.tube(C + (3.82, y, 0.1), C + (2.85, y, 0.86), 0.035, 0.035, 'steel', 6)
    for x in (2.3, 2.9):
        tel.tube(C + (x, y, 0.1), C + (x, y, 0.75), 0.03, 0.03, 'steel', 6)
    tel.tube(C + (2.85, y, 0.85), C + (2.85, y, 1.8), 0.022, 0.022, 'brassd', 5)
    tel.tube(C + (2.85, y, 1.8), C + (3.78, y, 1.05), 0.028, 0.028, 'brass', 6)
    tel.tube(C + (3.78, y, 0.12), C + (3.78, y, 1.06), 0.022, 0.022, 'brassd', 5)
    for x in (2.3, 3.6):
        tel.tube(C + (x, y - 0.04, 0.09), C + (x, y + 0.04, 0.09), 0.09, 0.09, 'black', 10)
tel.box(C + (2.2, -0.46, 0.75), C + (3.04, 0.46, 0.83), 'wood')
SEAT = C + (2.8, 0, 0)
tel.tube(SEAT + (0, 0, 0.83), SEAT + (0, 0, 1.22), 0.05, 0.05, 'brass', 8)
tel.tube(SEAT + (0, 0, 1.22), SEAT + (0, 0, 1.3), 0.23, 0.21, 'red', 14)
tel.hoop(SEAT + (0, 0, 0.98), 0.17, 0.2, 'brassd', 12, 0.03)
tel.hull(C + (2.15, -0.5, 0), C + (3.85, 0.5, 1.5))
tel_thing = tel.make('ob_telescope')

# ---- the clockwork solar system in the hall
base = Mesh()
O = np.array((*ORRERY, F))
base.tube(O, O + (0, 0, 0.12), 0.75, 0.7, 'woodd', 12, (False, True))
base.tube(O + (0, 0, 0.12), O + (0, 0, 0.82), 0.3, 0.22, 'wood', 12, (False, False))
base.tube(O + (0, 0, 0.82), O + (0, 0, 0.92), 1.95, 1.95, 'woodd', 24)
base.hoop(O + (0, 0, 0.925), 1.84, 1.93, 'brass', 24, 0.03)
for r in (0.45, 0.65, 0.85, 1.05, 1.3, 1.52, 1.72):
    base.hoop(O + (0, 0, 0.921), r, r + 0.012, 'brassd', 28, 0.008)
for k in range(6):  # turned legs under the round table
    a = math.radians(k * 60)
    base.tube(O + (1.5 * math.cos(a), 1.5 * math.sin(a), 0), O + (1.6 * math.cos(a), 1.6 * math.sin(a), 0.82), 0.04, 0.065, 'woodd', 6)
base.tube(O + (0, 0, 0.92), O + (0, 0, 1.62), 0.05, 0.04, 'brass', 10)
base.ball(O + (0, 0, 1.8), 0.21, 'glow', 12, 7)
for k in range(12):  # wheels of the clockwork, seen under the arms
    a = math.radians(k * 30)
    base.block(O + (0.27 * math.cos(a), 0.27 * math.sin(a), 0.98), ((0.04, 0, 0), (0, 0.04, 0), (0, 0, 0.035)), 'brass')
base.hoop(O + (0, 0, 0.98), 0.06, 0.25, 'brassd', 16, 0.05)
for x, facing in ((1.952, (1, 0, 0)), (-1.952, (-1, 0, 0))):
    base.board(O + (x, 0, 0.87), facing, 0.4, 0.1, 'ob_orrery')
for k in range(24):
    a0, a1 = 2 * math.pi * k / 24, 2 * math.pi * (k + 1) / 24
    q = [O + (1.95 * math.cos(a), 1.95 * math.sin(a), z) for a, z in ((a0, 0), (a1, 0), (a1, 0.95), (a0, 0.95))]
    base.collide(q, both=True)
base.collide([O + (1.95 * math.cos(2 * math.pi * k / 24), 1.95 * math.sin(2 * math.pi * k / 24), 0.92) for k in range(24)])
base_thing = base.make('ob_orrery')


def arms(name, height, speed, planets):
    """A wheel of the clockwork: each planet on its arm. It turns around the middle of the orrery."""
    at = O + (0, 0, height)
    m = Mesh(at)
    m.hoop(at, 0.05, 0.11, 'brass', 12, 0.05)
    for distance, size, colour, angle, extra in planets:
        a = math.radians(angle)
        d = np.array((math.cos(a), math.sin(a), 0))
        m.tube(at + d * 0.09, at + d * distance, 0.011, 0.011, 'brass', 5)
        top = at + d * distance + (0, 0, 0.2)
        m.tube(at + d * distance, top, 0.009, 0.009, 'brass', 5)
        m.ball(top + (0, 0, size), size, colour, 9, 6, (200, 150))
        if extra == 'ring':
            m.hoop(top + (0, 0, size), size * 1.35, size * 2.0, 'ochre', 20, 0.008, (0.3, 0.1, 0.95))
        elif extra == 'moon':
            m.tube(top + (0, 0, size), top + d * 0.14 + (0, 0, size + 0.04), 0.004, 0.004, 'brassd', 4)
            m.ball(top + d * 0.14 + (0, 0, size + 0.04), 0.022, 'white', 8, 5)
        elif extra == 'land':
            m.ball(top + (0, 0, size), size * 1.01, 'green', 6, 4, squash=(0.75, 0.75, 1), rough=0.02)
    reach = max(q[0] + q[1] * 2 for q in planets)
    m.hoop(at, reach - 0.001, reach, 'brassd', 36, 0.002)  # a thin wire at the rim, which also centres the model
    thing = p.make([dff.merge(m.parts())], tuple(at), col.Collision('new', 0), name=name)
    moving.turn(p, thing, 'z', speed)
    return thing


arms('ob_inner', 1.02, 22, [(0.45, 0.035, 'grey', 10, ''), (0.65, 0.055, 'ochre', 140, ''), (0.85, 0.062, 'blue', 250, 'moon'), (1.05, 0.047, 'rust', 60, '')])
arms('ob_middle', 1.00, 7, [(1.3, 0.14, 'tan', 320, ''), (1.52, 0.11, 'ochre', 110, 'ring')])
arms('ob_outer', 0.975, 3, [(1.66, 0.075, 'teal', 35, ''), (1.74, 0.072, 'blue', 200, ''), (1.82, 0.028, 'grey', 290, '')])

# ---- the things for people to look at
things = Mesh()
glass = Mesh()


def case(middle, facing, width=1.3, deep=0.7, inside=None, label=None):
    """A wooden table with a box of glass on it. facing: toward the person who looks."""
    middle, n = np.array(middle, float), np.array(facing, float) / np.linalg.norm(facing)
    right = np.cross((0, 0, 1), n)
    right /= np.linalg.norm(right)

    def at(u, v, z):
        return middle + right * u + n * v + (0, 0, z)

    half = (right * width / 2, n * deep / 2)
    for u in (-1, 1):
        for v in (-1, 1):
            things.block(at(u * (width / 2 - 0.06), v * (deep / 2 - 0.06), 0.37), (right * 0.04, n * 0.04, (0, 0, 0.37)), 'woodd')
    things.block(at(0, 0, 0.8), (*half, (0, 0, 0.07)), 'wood')
    things.block(at(0, 0, 0.877), (right * (width / 2 - 0.05), n * (deep / 2 - 0.05), (0, 0, 0.007)), 'red')
    top = 1.24
    for u in (-1, 1):
        for v in (-1, 1):
            things.tube(at(u * width / 2, v * deep / 2, 0.87), at(u * width / 2, v * deep / 2, top), 0.012, 0.012, 'brass', 4, (False, True))
    for v in (-1, 1):
        things.tube(at(-width / 2, v * deep / 2, top), at(width / 2, v * deep / 2, top), 0.012, 0.012, 'brass', 4, (False, False))
        glass.face([at(-width / 2, v * deep / 2, 0.87), at(width / 2, v * deep / 2, 0.87), at(width / 2, v * deep / 2, top),
                    at(-width / 2, v * deep / 2, top)], n * v, 'glass', np.zeros((4, 2)), (220, 180), shade=False)
    for u in (-1, 1):
        things.tube(at(u * width / 2, -deep / 2, top), at(u * width / 2, deep / 2, top), 0.012, 0.012, 'brass', 4, (False, False))
        glass.face([at(u * width / 2, -deep / 2, 0.87), at(u * width / 2, deep / 2, 0.87), at(u * width / 2, deep / 2, top),
                    at(u * width / 2, -deep / 2, top)], right * u, 'glass', np.zeros((4, 2)), (220, 180), shade=False)
    glass.face([at(-width / 2, -deep / 2, top), at(width / 2, -deep / 2, top), at(width / 2, deep / 2, top), at(-width / 2, deep / 2, top)],
               (0, 0, 1), 'glass', np.zeros((4, 2)), (220, 180), shade=False)
    if inside:
        inside(at)
    if label:
        things.board(at(0, deep / 2 + 0.012, 0.8), n, 0.34, 0.13, label)
    corners = np.array([at(u * width / 2, v * deep / 2, z) for u in (-1, 1) for v in (-1, 1) for z in (0, top)])
    things.hull(corners.min(0), corners.max(0))


def meteorite(at):
    things.ball(at(0, 0, 1.03), 0.17, 'rock', 9, 6, (190, 140), (1.3, 1, 0.85), 0.28, 5)


def flat_chart(name):
    def put(at):
        q = [at(-0.3, 0.27, 0.887), at(0.3, 0.27, 0.887), at(0.3, -0.27, 0.887), at(-0.3, -0.27, 0.887)]
        things.face(q, (0, 0, 1), name, [(0, 1), (1, 1), (1, 0), (0, 0)], (200, 150), shade=False)
        for u in (-0.45, 0.45):
            things.tube(at(u, 0.15, 0.9), at(u, -0.2, 0.9), 0.012, 0.012, 'brassd', 6)
    return put


def astrolabe(at):
    middle = at(0, 0, 1.07)
    things.tube(at(0, 0, 0.885), at(0, 0, 0.92), 0.09, 0.07, 'woodd', 10)
    for axis in ((1, 0, 0), (0, 1, 0), (0.4, 0.4, 0.8)):
        things.hoop(middle, 0.125, 0.145, 'brass', 18, 0.012, axis)
    things.ball(middle, 0.035, 'blue', 8, 5)
    for u in (-0.42, 0.42):
        things.tube(at(u - 0.14, 0, 0.93), at(u + 0.14, 0, 0.93), 0.035, 0.02, 'brass', 8)


# under the gallery: the meteorite, a chart under glass, the machine about the moon
a = math.radians(95)
case(polar(8.25, 95, F), (-math.cos(a), -math.sin(a), 0), inside=meteorite, label='ob_meteor')
a = math.radians(262)
case(polar(8.25, 262, F), (-math.cos(a), -math.sin(a), 0), inside=flat_chart('ob_chart1'))
# the hall: brass instruments along the south wall, the winter sky along the north
case((-31.6, -5.2, F), (0, 1, 0), inside=astrolabe)
case((-31.6, 5.2, F), (0, -1, 0), inside=flat_chart('ob_chart2'))


def machine(middle, facing):
    """A tall wooden box with a round window on the moon, a slot for the coin and a brass knob."""
    middle, n = np.array(middle, float), np.array(facing, float) / np.linalg.norm(facing)
    right = np.cross((0, 0, 1), n)
    right /= np.linalg.norm(right)

    def at(u, v, z):
        return middle + right * u + n * v + (0, 0, z)

    def part(u, v, z, w, d, h, colour):
        things.block(at(u, v, z), (right * w / 2, n * d / 2, (0, 0, h / 2)), colour)

    part(0, 0, 0.45, 0.85, 0.55, 0.9, 'woodd')
    part(0, 0, 1.45, 0.95, 0.5, 1.1, 'wood')
    part(0, 0, 2.03, 1.02, 0.58, 0.06, 'brass')
    things.board(at(0, 0.257, 1.6), n, 0.62, 0.62, 'ob_moon', (255, 235))
    things.hoop(at(0, 0.27, 1.6), 0.3, 0.37, 'brass', 24, 0.04, n)
    things.board(at(0, 0.257, 1.08), n, 0.56, 0.28, 'ob_coin')
    part(0.25, 0.28, 0.74, 0.14, 0.02, 0.18, 'brass')
    part(0.25, 0.292, 0.76, 0.012, 0.006, 0.08, 'black')
    things.tube(at(-0.22, 0.27, 0.72), at(-0.22, 0.34, 0.72), 0.045, 0.045, 'brass', 10)
    corners = np.array([at(u, v, z) for u in (-0.5, 0.5) for v in (-0.29, 0.29) for z in (0, 2.05)])
    things.hull(corners.min(0), corners.max(0))


a = math.radians(225)
machine(polar(8.55, 225, F), (-math.cos(a), -math.sin(a), 0))

# the bucket under the leak
BUCKET = np.array(polar(5.6, 137, F))
things.tube(BUCKET, BUCKET + (0, 0, 0.36), 0.15, 0.2, 'steel', 14, (True, False))
things.hoop(BUCKET + (0, 0, 0.36), 0.19, 0.215, 'steeld', 14, 0.025)
things.tube(BUCKET + (0, 0, 0.27), BUCKET + (0, 0, 0.275), 0.181, 0.181, 'water', 14)
for k in range(14):  # the inner side of the bucket over the water
    s, t = (np.array((math.cos(math.tau * i / 14), math.sin(math.tau * i / 14), 0)) for i in (k, k + 1))
    things.tone([BUCKET + s * 0.1875 + (0, 0, 0.27), BUCKET + t * 0.1875 + (0, 0, 0.27), BUCKET + t * 0.2 + (0, 0, 0.36),
                 BUCKET + s * 0.2 + (0, 0, 0.36)], -(s + t), 'steeld')
for k in range(6):
    a0, a1 = math.pi * k / 6, math.pi * (k + 1) / 6
    things.tube(BUCKET + (0.205 * math.cos(a0), 0, 0.33 + 0.2 * math.sin(a0)), BUCKET + (0.205 * math.cos(a1), 0, 0.33 + 0.2 * math.sin(a1)),
                0.008, 0.008, 'steeld', 4)
things.tube(BUCKET + (0.3, -0.18, 0.0), BUCKET + (0.3, -0.18, 0.004), 0.09, 0.09, 'water', 12)
things.hull(BUCKET + (-0.2, -0.2, 0), BUCKET + (0.2, 0.2, 0.38))
toward = np.array((0.75, -0.66, 0.0))
toward /= np.linalg.norm(toward)
things.board(BUCKET + toward * 0.214 + (0, 0, 0.18), toward + (0, 0, 0.12), 0.34, 0.17, 'ob_note')


def bench(middle, facing, wide=1.6):
    middle, n = np.array(middle, float), np.array(facing, float) / np.linalg.norm(facing)
    right = np.cross((0, 0, 1), n)
    right /= np.linalg.norm(right)
    for u in (-wide / 2 + 0.1, wide / 2 - 0.1):
        things.block(middle + right * u + (0, 0, 0.2), (right * 0.04, n * 0.2, (0, 0, 0.2)), 'steeld')
    things.block(middle + (0, 0, 0.425), (right * wide / 2, n * 0.23, (0, 0, 0.028)), 'leather')
    things.block(middle - n * 0.25 + (0, 0, 0.75), (right * wide / 2, n * 0.035, (0, 0, 0.16)), 'leather')
    for u in (-wide / 2 + 0.1, wide / 2 - 0.1):
        things.block(middle + right * u - n * 0.25 + (0, 0, 0.5), (right * 0.03, n * 0.03, (0, 0, 0.14)), 'steeld')
    corners = np.array([middle + right * u + n * v + (0, 0, z) for u in (-wide / 2, wide / 2) for v in (-0.28, 0.23) for z in (0, 0.45)])
    things.hull(corners.min(0), corners.max(0))
    back = np.array([middle + right * u + n * v + (0, 0, z) for u in (-wide / 2, wide / 2) for v in (-0.29, -0.22) for z in (0.45, 0.95)])
    things.hull(back.min(0), back.max(0))


bench(polar(8.35, 180, F), (1, 0, 0))
BENCH = polar(8.35, 180)
# the roof fund beside the door of the hall
x, y = HALL_E - 0.45, 3.0
things.box((x - 0.2, y - 0.25, F), (x + 0.2, y + 0.25, F + 0.95), 'woodd')
things.box((x - 0.23, y - 0.28, F + 0.95), (x + 0.23, y + 0.28, F + 1.0), 'brass')
things.box((x - 0.03, y - 0.09, F + 1.0), (x + 0.03, y + 0.09, F + 1.006), 'black')
things.board((x - 0.205, y, F + 0.62), (-1, 0, 0), 0.4, 0.2, 'ob_roof')
things.hull((x - 0.23, y - 0.28, F), (x + 0.23, y + 0.28, F + 1.0))

# a globe of the moon in the hall
gx, gy = -26.0, -4.7
things.tube((gx, gy, F), (gx, gy, F + 0.06), 0.3, 0.28, 'woodd', 14)
things.tube((gx, gy, F + 0.06), (gx, gy, F + 0.85), 0.06, 0.05, 'brass', 10)
things.ball((gx, gy, F + 1.22), 0.34, 'grey', 14, 9, (185, 135), rough=0.015, seed=9)
for u, v, w in ((0.5, 0.6, 0.6), (-0.7, 0.5, 0.2), (0.1, 0.9, -0.3), (-0.2, 0.7, 0.65), (0.8, 0.3, -0.2), (-0.4, -0.8, 0.4), (0.6, -0.7, 0.1)):
    n = np.array((u, v, w)) / np.linalg.norm((u, v, w))
    things.tube(np.array((gx, gy, F + 1.22)) + n * 0.325, np.array((gx, gy, F + 1.22)) + n * 0.345, 0.05 + 0.05 * abs(u), 0.04, 'steeld', 9, (False, True))
things.hoop((gx, gy, F + 1.22), 0.37, 0.39, 'brass', 24, 0.025, (0.5, -0.85, 0))
things.hull((gx - 0.36, gy - 0.36, F), (gx + 0.36, gy + 0.36, F + 1.6))
# a bench in the hall, turned to the clockwork
bench((-27.6, 5.4, F), (0, -1, 0), 1.5)

# pictures on the walls of the hall
things.framed((HALL_W + 0.01, -4.75, F + 1.9), (1, 0, 0), 1.6, 1.0, 'ob_city')
things.framed((HALL_W + 0.01, 4.7, F + 1.9), (1, 0, 0), 1.5, 0.75, 'ob_then')
things.framed((-28.5, -HALL_Y + 0.01, F + 2.1), (0, 1, 0), 1.3, 1.3, 'ob_chart1')
things.framed((-33.8, -HALL_Y + 0.01, F + 2.1), (0, 1, 0), 1.3, 1.3, 'ob_chart2')
things.framed((-33.8, HALL_Y - 0.01, F + 2.1), (0, -1, 0), 1.2, 1.2, 'ob_moon', 'brassd')
for y, texture in ((-4.65, 'ob_photo1'), (-2.95, 'ob_photo2'), (2.95, 'ob_photo3'), (4.65, 'ob_photo4')):
    things.framed((HALL_E - 0.01, y, F + 1.95), (-1, 0, 0), 1.4, 0.7, texture)
things.board((HALL_W + 0.07, -0.15, CZ - 0.55), (1, 0, 0), 4.0, 0.5, 'ob_title')

# the gallery: charts on the wall, a desk with the log, a small telescope
for angle, texture in ((60, 'ob_chart1'), (110, 'ob_city'), (150, 'ob_chart2'), (210, 'ob_chart1'), (255, 'ob_moon'), (300, 'ob_chart2')):
    a = math.radians(angle)
    wide = 1.4 if texture == 'ob_city' else 0.95
    things.framed(polar(R - 0.06, angle, GZ + 1.15), (-math.cos(a), -math.sin(a), 0), wide, 0.9 if texture == 'ob_city' else 0.95, texture)
x, y, _ = polar(8.55, 180)
things.box((x - 0.28, y - 0.55, GZ), (x - 0.22, y - 0.5, GZ + 0.74), 'woodd')
things.box((x - 0.28, y + 0.5, GZ), (x - 0.22, y + 0.55, GZ + 0.74), 'woodd')
things.box((x + 0.2, y - 0.55, GZ), (x + 0.26, y - 0.5, GZ + 0.74), 'woodd')
things.box((x + 0.2, y + 0.5, GZ), (x + 0.26, y + 0.55, GZ + 0.74), 'woodd')
things.box((x - 0.34, y - 0.6, GZ + 0.74), (x + 0.3, y + 0.6, GZ + 0.79), 'wood')
for u in (-0.2, 0.01):  # the open log book
    things.box((x - 0.12, y + u, GZ + 0.79), (x + 0.14, y + u + 0.19, GZ + 0.81), 'white')
things.box((x - 0.14, y - 0.01, GZ + 0.79), (x + 0.16, y + 0.005, GZ + 0.815), 'leather')
things.tube((x - 0.05, y + 0.3, GZ + 0.795), (x + 0.1, y + 0.36, GZ + 0.795), 0.008, 0.008, 'black', 5)
things.tube((x - 0.2, y + 0.45, GZ + 0.79), (x - 0.2, y + 0.45, GZ + 0.83), 0.07, 0.06, 'brass', 10)
things.tube((x - 0.2, y + 0.45, GZ + 0.83), (x - 0.2, y + 0.45, GZ + 1.12), 0.012, 0.012, 'brass', 5)
things.tube((x - 0.2, y + 0.45, GZ + 1.08), (x - 0.2, y + 0.45, GZ + 1.2), 0.15, 0.05, 'green', 12)
things.hull((x - 0.34, y - 0.6, GZ), (x + 0.3, y + 0.6, GZ + 0.8))
sx, sy, _ = polar(8.25, 130)
top = np.array((sx, sy, GZ + 1.15))
for k in range(3):
    a = math.radians(k * 120 + 20)
    things.tube((sx + 0.35 * math.cos(a), sy + 0.35 * math.sin(a), GZ), top, 0.02, 0.02, 'woodd', 6)
aim = np.array((math.cos(math.radians(150)), math.sin(math.radians(150)), 0.45))
aim /= np.linalg.norm(aim)
things.tube(top - aim * 0.45, top + aim * 0.6, 0.055, 0.075, 'brass', 12)
things.tube(top - aim * 0.56, top - aim * 0.45, 0.025, 0.025, 'black', 8)
things.hull((sx - 0.3, sy - 0.3, GZ), (sx + 0.3, sy + 0.3, GZ + 1.3))


# lamps
def lamp(at, facing):
    """A brass cup on the wall with a glass that gives light."""
    at, n = np.array(at, float), np.array(facing, float) / np.linalg.norm(facing)
    things.tube(at, at + n * 0.05, 0.09, 0.09, 'brassd', 10)
    things.tube(at + n * 0.04, at + n * 0.14 + (0, 0, -0.02), 0.022, 0.022, 'brass', 6)
    head = at + n * 0.16
    things.tube(head + (0, 0, -0.07), head + (0, 0, 0.03), 0.05, 0.11, 'brass', 12, (True, False))
    things.ball(head + (0, 0, 0.06), 0.085, 'glow', 7, 4)


for x in (-34.7, -28.7, -25.4):
    lamp((x + (0.0 if x != -28.7 else -1.3), HALL_Y - 0.02, F + 2.7), (0, -1, 0))
    lamp((x + (0.0 if x != -28.7 else -2.5), -HALL_Y + 0.02, F + 2.7), (0, 1, 0))
for y in (-2.4, 2.4):
    lamp((HALL_E - 0.02, y, F + 2.75), (-1, 0, 0))
for angle in (45, 112, 165, 195, 245, 315):
    a = math.radians(angle)
    lamp(polar(R - 0.02, angle, F + 1.75), (-math.cos(a), -math.sin(a), 0))
lamp((-39.5, PS + 0.02, F + 2.3), (0, 1, 0))
for x, y in ((-33.2, -3.0), (-33.2, 3.0), (-27.2, -3.0), (-27.2, 3.0)):  # lamps that hang in the hall
    things.tube((x, y, CZ - 0.9), (x, y, CZ), 0.012, 0.012, 'brassd', 5)
    things.tube((x, y, CZ - 1.15), (x, y, CZ - 0.9), 0.3, 0.08, 'green', 12, (True, True))
    things.ball((x, y, CZ - 1.16), 0.13, 'glow', 8, 4, squash=(1, 1, 0.7))
things_thing = things.make('ob_things')
glass_thing = glass.make('ob_glass')

# ---- the doors
left = p.door('great', (FACE - 0.11, -1.8, F), 90)
right = p.door('great', (FACE - 0.11, 1.8, F), 270)


p.explain('at [ 1106.6 -2037.7] (floor 2)', 'the open air of the passage beside the stair, at the height of the gallery: it has its own floor '
          '2.2 m below, and the handrail of the stair guards that side')

# ---- the stair and the floors for the checks
stairs.add(p, (STAIR_FOOT + 0.02, (STAIR_S + STAIR_N) / 2, F), (STAIR_TOP, (STAIR_S + STAIR_N) / 2, GZ), STAIR_N - STAIR_S, STEPS)

# ---- the zone
low = local(CX - R, CY - R, F - 0.2)
high = local(CX + R, CY + R, 15.6)
hall_low, hall_high = local(CX + R, -HALL_Y, F - 0.2), local(HALL_E, HALL_Y, CZ)
p.ini = '''[Indoor.ObservatoryLS]
Box=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
Box2=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
NameText=Verdant Bluffs Observatory
Sky=12
Windows=1
''' % (*low, *high, *hall_low, *hall_high)

# ---- the people: the guide, two visitors, and the night watchman who looks at the city
GROUND = 2.49
h = life.Home(p)
for name, x, y, z in (('street', -15.5, 0.0, GROUND), ('porch', -22.0, 0.0, F), ('door', -25.6, 0.0, F), ('north', -27.6, 3.6, F),
                      ('north west', -33.6, 3.4, F), ('south', -27.0, -3.2, F), ('south west', -33.6, -3.4, F), ('passage', -37.5, -0.6, F),
                      ('arch', -43.6, -0.8, F), ('dome south', -49.5, -5.2, F), ('dome west', -56.3, -3.0, F), ('dome north', -49.5, 4.9, F),
                      ('lookout', -21.0, 1.6, F)):
    h.point(name, x, y, z)
h.link('street', 'porch', 'door', 'north', 'north west', 'passage', 'arch', 'dome south', 'dome west')
h.link('door', 'south', 'south west', 'passage')
h.link('arch', 'dome north')
h.link('porch', 'lookout')
h.spot('clockwork', 'south', (-28.4, -2.6), (-0.5, 0.86), 'talk', F)
h.spot('clockwork north', 'north', (-29.0, 2.7), (-0.35, -0.94), 'look', F)
h.spot('instruments', 'south west', (-31.6, -4.3), (0, -1), 'stand', F)
h.spot('winter sky', 'north west', (-31.6, 4.3), (0, 1), 'stand', F)
h.spot('ladder', 'dome south', (CX + 3.3, CY - 1.7), (-0.5, 0.86), 'talk', F)
h.spot('bench', 'dome west', (BENCH[0], BENCH[1] - 0.3), (1, 0), 'sit', F, up=0.08)
a = math.radians(95)
h.spot('meteorite', 'dome north', polar(7.25, 95)[:2], (math.cos(a), math.sin(a)), 'look', F)
a = math.radians(225)
h.spot('moon machine', 'dome south', polar(7.15, 225)[:2], (math.cos(a), math.sin(a)), 'look', F)
h.spot('old city', 'south west', (-35.1, -4.6), (-1, 0), 'stand', F)
h.spot('city', 'lookout', (-20.6, 3.3), (0.55, 0.83), 'look', F)
h.away(-10.0, 19.0, GROUND)
h.away(-10.0, -19.0, GROUND)
h.person(57, 'man', {0: 'out', 9: ('clockwork', 'instruments'), 12: 'bench', 13: ('ladder', 'winter sky'), 17: ('clockwork', 'ladder'), 23: 'out'})
h.person(91, 'woman', {0: 'out', 10: 'meteorite', 11: 'clockwork north', 13: 'out', 19: ('meteorite', 'clockwork north'), 22: 'out'})
h.person(20, 'man', {0: 'out', 11: 'moon machine', 13: 'old city', 14: 'out', 20: ('moon machine', 'old city'), 22: 'out'})
h.person(71, 'man', {0: 'city', 6: 'out', 20: 'city'})

# ---- the checks and the pictures
p.street = local(-21.0, 0.0, F + 0.1)
p.opening((HALL_E, -DOOR_HALF, F), (FACE, DOOR_HALF, DOOR_HIGH), 0)
GOALS = {'hall': (-26, 0, F), 'clockwork south': (-30, -4, F), 'clockwork north': (-30, 4, F), 'passage': (-39, -1, F),
         'telescope': (CX + 3, CY - 2.2, F), 'behind the telescope': (CX - 4, CY, F), 'bucket': (CX - 3.2, CY + 3.0, F),
         'foot of the stair': (-38.2, 2.7, F), 'gallery top': (*polar(8.2, 15)[:2], GZ), 'gallery south': (*polar(8.2, 270)[:2], GZ),
         'gallery north': (*polar(8.2, 90)[:2], GZ), 'gallery west': (*polar(8.0, 165)[:2], GZ)}
p.goals = {n: local(x, y, z + 0.2) for n, (x, y, z) in GOALS.items()}
EYES = [local(x, y, F + 1.6) for x, y in ((-25.5, 0), (-25.0, -4.5), (-25.0, 4.5), (-34.5, -4.0), (-34.5, 4.0), (-38.0, -1.0), (-44.0, -1.0),
                                          (CX, CY - 5.0), (CX, CY + 5.0), (CX - 6.0, CY), (CX + 5.0, CY - 3.0))]
EYES += [local(*polar(8.0, a)[:2], GZ + 1.6) for a in (20, 90, 180, 270)]


def shot(eye_at, target, fov=85, size=(800, 500), cut_at=None, swings=None):
    return scene.picture(p.things(), p.world(eye_at)[0], p.world(target)[0], size, fov, cut=None if cut_at is None else ORIGIN[2] + cut_at,
                         swings=swings)


def rel(x, y, z):
    return (CX + x, CY + y, F + z)


VIEWS = {
    'hall from the door': (((-24.8, -1.2, F + 2.0), (-33, 0.5, F + 1.0), 92), {}),
    'hall to the door': (((-35.4, 2.2, F + 2.2), (-27, -1.0, F + 1.0), 92), {}),
    'clockwork': (((-27.6, -2.6, F + 2.3), (-30, 0, F + 1.0), 70), {}),
    'passage and stair': (((-35.0, -2.6, F + 1.7), (-44, 1.0, F + 2.0), 88), {}),
    'dome from the arch': ((rel(8.2, -1.0, 1.7), rel(0, 0, 3.0), 95), {}),
    'dome from the south west': ((rel(-4.6, -5.2, 1.8), rel(2.0, 1.0, 2.8), 95), {}),
    'eyepiece and seat': ((rel(5.2, -2.6, 2.2), rel(1.8, 0, 1.4), 65), {}),
    'bucket and bench': ((rel(-2.6, 0.8, 1.7), rel(-6.0, 3.0, 0.3), 80), {}),
    'under the gallery': ((rel(-2.0, 6.0, 1.7), rel(3.0, 8.0, 0.8), 90), {}),
    'moon machine': ((rel(-3.0, -3.6, 1.7), rel(-6.0, -6.0, 1.1), 70), {}),
    'from the gallery': ((polar(8.3, 300, GZ + 1.65), rel(-1.0, 1.0, 1.0), 95), {}),
    'the gallery': ((polar(8.2, 215, GZ + 1.65), polar(8.0, 165, GZ + 0.8), 90), {}),
    'plan of the floor': (((-46, -0.15, 42.0), (-46, -0.14, F), 52), {'cut_at': GZ - 0.2}),
    'plan of the gallery': (((-46, -0.15, 42.0), (-46, -0.14, F), 52), {'cut_at': CZ - 0.1}),
    'front': (((-9.0, -5.0, 5.0), (-24, 0, 4.6), 60), {}),
    'door from inside': (((-28.5, -1.0, F + 1.7), (-24, 0, F + 1.4), 70), {}),
}


if __name__ == '__main__':
    if 'views' in sys.argv or 'progress' in sys.argv:
        txd._Pictures.__call__.__defaults__ = (512,)  # the preview reads textures at 128 pixels, the game in full size
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name)
    os.makedirs(os.path.join(out, 'tmp'), exist_ok=True)
    if 'views' in sys.argv:
        for name, (args, more) in VIEWS.items():
            if len(sys.argv) > 2 and not any(w in name for w in sys.argv[2:]):
                continue
            shot(*args, size=(1600, 1000), **more).save(os.path.join(out, 'tmp', 'v_%s.png' % name.replace(' ', '_')))
    elif 'progress' in sys.argv:
        p.changed[dome_top.name] = dome_top
        sheet = Image.new('RGB', (1600, 900))
        for i, name in enumerate(('hall from the door', 'dome from the south west', 'from the gallery', 'front')):
            args, more = VIEWS[name]
            sheet.paste(shot(*args, size=(800, 450), **more), (i % 2 * 800, i // 2 * 450))
        sheet.save(os.path.join(p.save(), 'progress.png'))
    else:
        problems = p.check(EYES) + checks.inside_out(p.building, p.original)
        print('\n'.join(problems) or 'every check passed')
        p.changed[dome_top.name] = dome_top     # after the checks, which expect a changed model to have collision
        print(p.save())
        print(p.ini)
