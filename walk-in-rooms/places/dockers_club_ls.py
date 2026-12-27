"""The dockers' club on the quay of Ocean Docks: the street end of a white shed with two painted doors. Both doors and the
windows around them are real. Inside is one long room with a bar, a kitchen behind a hatch, a small stage for the accordion
evening, tables with dominoes and coffee, the members' cargo hooks with their name plates, the board of who is ill, and a glass
case with things that fell out of broken crates. The rest of the shed stays closed behind a wall.

The hook of A. Moreno has a polished plate and a clean cup below it. The caption of the strike photograph says who that was.

The shed is on the map 10 times. Only this one changes (`Swap`).

All positions are in the frame of the building, which is not turned: the street doors are at +y, and someone who comes in and
looks south has +x on the left."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import film
import flat
import life
import music
import pictures
import scene
import sets
from place import Place

p = Place('DockersClubLS', 'rdwarhus2', (2512, -2608), 100560)
building = p.building

G = -4.44                        # the quay
F = -3.76                        # our floor, at the foot of the painted doors
H = F + 3.55                     # ceiling
X0, X1 = -7.36, 7.36             # inner faces of the side walls
Y0, Y1 = 4.70, 13.80             # inner faces of the wall to the closed part and of the front wall
OUT_X, OUT_Y = 7.50, 13.94       # outer faces of the shed
DOORS_X = ((-1.785, -0.895), (-5.535, -4.645))                           # openings, 0.89 m, inside the painted doors
FRONT = ((0.93, 1.71), (1.96, 2.73), (4.68, 5.46), (5.71, 6.48), (-2.83, -2.05), (-6.58, -5.80))      # x of the painted panes
SILL, HEAD = F + 1.32, F + 2.19
SIDE = ((5.33, 8.63), (9.98, 13.27))                                     # y of the painted factory windows
SIDE_SILL, SIDE_HEAD = F + 1.08, F + 3.29
KX0, KX1, KY0, KY1 = 0.25, 3.35, 2.70, Y0 - 0.12                         # the kitchen
HATCH = (0.55, 2.05, F + 1.05, F + 2.05)
KDOOR = (2.30, 3.22, F - 0.005, F + 2.07)
STAGE_X, STAGE_Y, STAGE = 3.55, 6.85, 0.22                               # its west and north edge, and its height


# ---------------------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def worn(image, seed, amount=6, stains=2):
    rng = np.random.default_rng(seed)
    w, h = image.size
    a = np.asarray(image.convert('RGB'), float) + rng.normal(0, amount, (h, w, 1))
    for _ in range(stains):
        x, y, r = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(w / 30, w / 8)
        yy, xx = np.mgrid[0:h, 0:w]
        a *= 1 - 0.09 * np.clip(1 - np.hypot(xx - x, yy - y) / r, 0, 1)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def surfaces():
    rng = np.random.default_rng(3)
    # Painted bricks: 8 courses of 4 bricks on 1 m.
    a = np.full((256, 256, 3), (214, 204, 180), float)
    for row in range(8):
        for k in range(-1, 4):
            x = k * 64 + (32 if row % 2 else 0)
            a[row * 32 + 2:row * 32 + 31, max(x + 2, 0):max(x + 63, 0)] = np.array((222, 213, 190)) * rng.uniform(.93, 1.04)
    p.texture('dc_brick', worn(Image.fromarray(a.clip(0, 255).astype(np.uint8)), 1, 5, 4), plain=True)
    for name, colour, boards, seed in (('dc_floor', (142, 106, 72), 8, 2), ('dc_boards', (92, 108, 92), 6, 4),
                                       ('dc_ceil', (176, 150, 116), 6, 5), ('dc_wood', (156, 112, 74), 3, 6)):
        a = np.zeros((128, 128, 3))
        step = 128 // boards
        grain = np.random.default_rng(seed)
        for k in range(boards + 1):
            x0, x1 = k * step, min((k + 1) * step, 128)
            if x1 > x0:
                a[:, x0:x1] = np.array(colour) * grain.uniform(.86, 1.08)
                a[:, x0:x0 + 2] *= .6
                cut_at = int(grain.uniform(0, 120))
                a[cut_at:cut_at + 2, x0:x1] *= .7
        a *= 1 + grain.normal(0, .03, (1, 128, 1))
        p.texture(name, worn(Image.fromarray(a.clip(0, 255).astype(np.uint8)), seed, 5, 2), plain=True)
    p.texture('dc_paint', worn(Image.new('RGB', (64, 64), (232, 230, 224)), 9, 4, 2), plain=True)
    x = np.tile(np.arange(128), (128, 1))
    fold = (0.72 + 0.28 * np.sin(x / 128 * 8 * 2 * math.pi) ** 2)[..., None] * np.array((150, 34, 32))
    p.texture('dc_curtain', worn(Image.fromarray(fold.astype(np.uint8)), 11, 5, 0), plain=True)


surfaces()
sets.glass(p)

INK, RED, BLUE, CREAM, WHITE = (36, 32, 32), (150, 36, 28), (32, 54, 112), (234, 224, 194), (240, 238, 230)
ATLASES = []        # the pictures that all papers, plates and pennants share
CELLS = {}          # name -> (texture, u0, v0, u1, v1)
_shelf = [0, 0, 1024]  # the next free x and y on the last atlas, and the height of the row


def cell(name, image):
    """Put a paper, a plate or a pennant on one of the textures that they share."""
    w, h = image.size
    x, y, row = _shelf
    if x + w > 1024:
        x, y, row = 0, y + row + 4, 0
    if not ATLASES or y + h > 1024:
        ATLASES.append(Image.new('RGB', (1024, 1024), CREAM))
        x, y, row = 0, 0, 0
    ATLASES[-1].paste(image, (x, y))
    CELLS[name] = ('dc_papers%d' % len(ATLASES), (x + 1) / 1024, (y + 1) / 1024, (x + w - 1) / 1024, (y + h - 1) / 1024)
    _shelf[:] = [x + w + 4, y, max(row, h)]


def paper(name, size, ground, lines, border=None, seed=None, stains=1):
    """lines: (text, y as a share of the height, letter size, colour, font[, x share of a left edge])."""
    w, h = size
    image = Image.new('RGB', size, ground)
    d = ImageDraw.Draw(image)
    if border:
        d.rectangle((4, 4, w - 5, h - 5), outline=border, width=max(2, w // 100))
    for text, y, letters, colour, face, *left in lines:
        f = font(letters, face)
        room = w * (0.93 - left[0]) if left else w * 0.9
        while d.textlength(text, font=f) > room and f.size > 6:
            f = font(f.size - 1, face)
        d.text((left[0] * w if left else w / 2, y * h), text, font=f, fill=colour, anchor='lm' if left else 'mm')
    cell(name, worn(image, len(name) if seed is None else seed, 5, stains))


NAVY = (32, 46, 76)
paper('club', (768, 96), NAVY, [("DOCKERS' CLUB  -  LOCAL 38", .53, 56, CREAM, 'impact')], CREAM)
paper('knock', (384, 80), CREAM, [('MEMBERS, AND WHOEVER KNOCKS', .52, 26, NAVY, 'arialbd')], NAVY)
CHALK, SLATE = (226, 230, 220), (40, 56, 50)
paper('dish', (512, 192), SLATE, [('TODAY', .19, 44, (240, 220, 130), 'segoepr'), ('FISH STEW AND BREAD   $1.25', .53, 34, CHALK, 'segoepr'),
                                  ('COFFEE 25c   RICE PUDDING 40c', .80, 30, CHALK, 'segoepr')], (120, 90, 60), stains=2)
paper('bar', (512, 160), SLATE, [('NOTHING STRONG BEFORE SIX.', .30, 38, CHALK, 'segoepr'),
                                 ('Whoever puts the clock forward', .62, 30, (240, 190, 150), 'segoepr'),
                                 ('pays the round.', .84, 30, (240, 190, 150), 'segoepr')], (120, 90, 60))
paper('ill', (512, 80), WHITE, [('WHO IS ILL  -  WHO BRINGS SOUP', .52, 34, RED, 'impact')], RED)
for name, ground, lines in (
        ('slip1', (250, 244, 190), ('Big Joe - his back', 'Mon: Carmen', 'no pepper!')),
        ('slip2', (236, 240, 244), ('R. Ferris, new knee', 'Wed + Sat:', 'the Okwus')),
        ('slip3', (246, 226, 220), ('Lenny - flu', 'Friday: cook', 'leave it at the door')),
        ('slip4', (232, 244, 220), ('Mrs. Ngo (hip)', 'bread Tuesdays', '- Sal'))):
    paper(name, (240, 176), ground, [(t, .22 + .28 * i, 27, BLUE if i else INK, 'segoepr', .06) for i, t in enumerate(lines)])
paper('caption', (512, 112), CREAM, [('PIER 3, 1934.  THE NINTH WEEK OF THE STRIKE.', .28, 24, INK, 'timesbd'),
                                     ('Front, in the striped shirt:', .56, 22, INK, 'times'),
                                     ('A. Moreno, 16, who carried for every picket.', .80, 22, INK, 'times')])
paper('tea', (192, 128), (32, 92, 66), [('CEYLON', .24, 32, CREAM, 'timesbd'), ('FINEST TEA', .52, 22, CREAM, 'times'),
                                        ('CROP OF 1938', .80, 20, (240, 204, 110), 'timesbd')], (240, 204, 110))
paper('found', (384, 112), WHITE, [('FELL OUT OF BROKEN CRATES.', .30, 24, INK, 'courbd'), ('NEVER CLAIMED.', .58, 24, INK, 'courbd'),
                                   ('Do not wind the doll.', .84, 22, BLUE, 'segoepr')])
paper('fund', (256, 64), (196, 160, 90), [('SICK FUND', .52, 32, INK, 'timesbd')], INK)
paper('dance', (320, 432), (236, 214, 150), [
    ('ACCORDION', .12, 56, RED, 'impact'), ('EVENING', .25, 56, RED, 'impact'), ('every Saturday at eight', .40, 28, INK, 'timesbd'),
    ('Old Tibor plays', .55, 30, INK, 'times'), ('until his arms give out', .64, 26, INK, 'times'),
    ('BRING A CHAIR', .80, 32, NAVY, 'impact'), ('AND A PLATE', .90, 32, NAVY, 'impact')], RED, stains=3)
paper('dues', (256, 320), WHITE, [('DUES 1992', .08, 30, INK, 'courbd')]
      + [('%-8s %s' % (n, m), .20 + .085 * i, 22, BLUE, 'segoepr', .08) for i, (n, m) in enumerate(
          (('Okwu', 'paid'), ('Delgado', 'paid'), ('Park', 'June'), ('Ferris', 'paid'), ('Ibarra', 'paid'), ('Kozak', 'May!'),
           ('Sousa', 'paid'), ('Walker', 'paid'), ('Salonga', 'June')))])
for name, words in (('coffee', 'COFFEE'), ('sugar', 'SUGAR'), ('flour', 'FLOUR'), ('beans', 'BEANS'), ('potatoes', 'POTATOES'), ('rice', 'RICE')):
    paper(name, (256, 128), CREAM, [(words, .52, 56, INK, 'impact')], RED)
paper('washup', (320, 416), WHITE, [('WASHING UP', .09, 40, RED, 'impact')]
      + [(line, .24 + .13 * i, 28, BLUE, 'segoepr', .08) for i, line in enumerate(
          ('Mon  Okwu', 'Tue  Park', 'Wed  Kozak', 'Thu  Ibarra', 'Fri  whoever', '        ate most'))])
paper('recipe', (320, 416), (246, 236, 190), [('FISH STEW', .10, 44, NAVY, 'impact')]
      + [(line, .26 + .12 * i, 26, INK, 'segoepr', .08) for i, line in enumerate(
          ('two cod heads', 'onions, many', 'potatoes', 'one red pepper', 'salt, then wait', '- M. Sousa'))])
MEMBERS = ('M. OKWU', 'J. DELGADO', 'S. PARK', 'R. FERRIS', 'L. BRANNAGH', 'C. IBARRA', 'H. WALKER',
           'F. ABARA', 'A. MORENO', 'N. SALONGA', 'D. KOZAK', 'E. LINDQVIST', 'P. SOUSA', 'T. NGO')
MORENO = MEMBERS.index('A. MORENO')
for i, name in enumerate(MEMBERS):
    bright = i == MORENO
    paper('plate%d' % i, (192, 52), (250, 214, 120) if bright else (146, 118, 72),
          [(name, .53, 27, (40, 24, 10) if bright else (48, 36, 20), 'timesbd')], (255, 240, 180) if bright else (100, 80, 48),
          stains=0 if bright else 3)
SHIPS = (('NORTH STAR', (170, 40, 36)), ('LADY ROSA', (34, 62, 120)), ('CORMORANT', (30, 100, 70)), ('ELENA K.', (200, 150, 30)),
         ('PACIFIC QUEEN', (34, 62, 120)), ('MARLIN', (170, 40, 36)), ('KESTREL', (60, 60, 66)), ('GOLDEN COAST', (150, 84, 30)),
         ('JUNIPER', (30, 100, 70)), ('SEA HARE', (110, 40, 90)), ('BAYSIDE', (170, 40, 36)), ('ORION', (34, 62, 120)))
for name, colour in SHIPS:
    image = Image.new('RGB', (240, 96), colour)
    d = ImageDraw.Draw(image)
    d.rectangle((0, 0, 14, 96), fill=CREAM)
    f = font(30, 'impact')
    while d.textlength(name, font=f) > 122:
        f = font(f.size - 1, 'impact')
    d.text((24, 48), name, font=f, fill=CREAM, anchor='lm')
    cell(name, worn(image, len(name), 6, 1))
for n, atlas in enumerate(ATLASES):
    p.texture('dc_papers%d' % (n + 1), atlas)


def strike_photo():
    """Dockers in front of the doors of this shed, with their banner, and a boy with a coffee can at the front."""
    banner = Image.new('RGB', (512, 128), (222, 216, 196))
    ImageDraw.Draw(banner).text((256, 64), 'LOCAL 38 STAYS OUT', font=font(52, 'impact'), fill=(40, 30, 30), anchor='mm')
    p.texture('dc_banner', banner)
    front = building.position[1] + OUT_Y
    at = lambda x, y, z=G: (building.position[0] + x, front + y, building.position[2] + z)
    camera = at(-2.4, 6.9, G + 1.55)
    things = [t for t in scene.around(building.position[0], front, 90) if t.parts]
    for model, x, y in (('wmost', -4.7, 1.3), ('wmyst', -3.9, 1.4), ('bmobar', -3.1, 1.25), ('dnmolc1', -2.3, 1.4),
                        ('wmymech', -1.5, 1.3), ('hmost', -0.7, 1.45), ('cwmohb1', 0.1, 1.3),
                        ('omoboat', -4.1, 2.4), ('wmori', -0.6, 2.5)):
        things.append(film.person(model, at(x, y), (camera[0], camera[1], 0)))
    boy = film.person('wmyjg', at(-2.3, 3.1), (camera[0], camera[1], 0))
    boy.rows = boy.rows * 0.86
    boy.position = np.array(at(-2.3, 3.1, G + 0.86))
    things.append(boy)
    m = flat.Model(p)
    m.rect(1, OUT_Y + 0.9, (-4.0, G + 2.05), (-0.8, G + 2.65), 1, 'dc_banner', fit=True, solid=False)
    things.append(scene.Thing('banner', p.archive, building.position, building.rows, m.parts(), m.solid))
    image = scene.picture(things, camera, at(-2.4, 1.0, G + 1.35), (1152, 800), 55).resize((576, 400), Image.LANCZOS)
    grey = np.asarray(image.convert('L'), float)
    grey = (grey - np.percentile(grey, 2)) / (np.percentile(grey, 98) - np.percentile(grey, 2))
    brown = np.array((44, 30, 20)) + grey.clip(0, 1)[..., None] * np.array((196, 184, 150))
    p.texture('dc_photo', film._like_film(Image.fromarray(brown.astype(np.uint8)), np.random.default_rng(34)).resize((512, 512)))


strike_photo()

# ---------------------------------------------------------------------------------------------------------------- the shell
m = flat.Model(p)


def band(axis, at, span, facing, holes):
    """A wall in two parts: green boards up to the elbow, painted brick above."""
    m.wall(axis, at, span, F + 1.02, facing, 'dc_boards', holes, v=(F, F + 1.02), uv=1.0, base=F)
    m.wall(axis, at, span, H, facing, 'dc_brick', holes, uv=1.0, base=F + 1.02)


front_holes = [(a, b, F - 0.005, F + 2.07) for a, b in DOORS_X] + [(a, b, SILL, HEAD) for a, b in FRONT]
side_holes = [(a, b, SIDE_SILL, SIDE_HEAD) for a, b in SIDE]
band(1, Y1, (X0, X1), -1, front_holes)
band(0, X0, (Y0, Y1), 1, side_holes)
band(0, X1, (Y0, Y1), -1, side_holes)
band(1, Y0, (X0, X1), 1, [HATCH, KDOOR])
for a, b in DOORS_X:
    m.reveal(1, (a, b, F, F + 2.07), Y1, OUT_Y, 'dc_paint', floor='dc_wood')
for a, b in FRONT:
    m.reveal(1, (a, b, SILL, HEAD), Y1, OUT_Y, 'dc_paint')
for a, b in SIDE:
    m.reveal(0, (a, b, SIDE_SILL, SIDE_HEAD), X1, OUT_X, 'dc_paint')
    m.reveal(0, (a, b, SIDE_SILL, SIDE_HEAD), -OUT_X, X0, 'dc_paint')
m.reveal(1, HATCH, KY1, Y0, 'dc_wood')
m.reveal(1, (KDOOR[0], KDOOR[1], F, KDOOR[3]), KY1, Y0, 'dc_wood')
m.rect(2, F, (X0, Y0), (X1, Y1), 1, 'dc_floor', 0.7, (170, 122), solid=True)
m.rect(2, H, (X0, Y0), (X1, Y1), -1, 'dc_ceil', 0.6, (176, 126), solid=True)
# the kitchen
m.wall(1, KY1, (KX0, KX1), F + 2.55, -1, 'dc_brick', [HATCH, KDOOR], uv=1.0, base=F)
m.wall(1, KY0, (KX0, KX1), F + 2.55, 1, 'dc_brick', uv=1.0, base=F)
m.wall(0, KX0, (KY0, KY1), F + 2.55, 1, 'dc_brick', uv=1.0, base=F)
m.wall(0, KX1, (KY0, KY1), F + 2.55, -1, 'dc_brick', uv=1.0, base=F)
m.rect(2, F, (KX0, KY0), (KX1, KY1), 1, 'dc_floor', 0.7, (170, 122), solid=True)
m.rect(2, F + 2.55, (KX0, KY0), (KX1, KY1), -1, 'dc_paint', 1.0, (176, 126), solid=True)
m.rect(2, F, (KDOOR[0], KY1), (KDOOR[1], Y0), 1, 'dc_wood', 1.0, solid=True)
m.make('ar_dockers_room')

# ---------------------------------------------------------------------------------------------------------------- our things
s = sets.Set(p, 'room', (0, 0, 0), -90, 3)      # facing -90: the set has the axes of the building
q = s.mesh
PAINT, WOOD = 'dc_paint', 'dc_wood'
DARK, BLACK, CHROME, BRASS, STEEL = (62, 62, 64), (30, 30, 32), (206, 210, 214), (206, 164, 84), (140, 144, 150)
TRIM, TABLE, CHAIR = (176, 136, 104), (228, 190, 150), (150, 100, 70)


def box(x0, y0, z0, x1, y1, z1, texture=PAINT, colour=(255, 255, 255), skip='', tile=1.0, solid=False):
    q.box((x0, y0, F + z0), (x1, y1, F + z1), texture, colour, tile, False, skip)
    if solid:
        q.solid((x0, y0, F + z0), (x1, y1, F + z1))
        s.occupies((x0, y0, F + z0), (x1, y1, F + z1))


def rod(a, b, radius, colour=STEEL, sides=8, caps=True, end=None, inside=False):
    upright = a[0] == b[0] and a[1] == b[1] and b[2] > a[2]
    q.rod((a[0], a[1], F + a[2]), (b[0], b[1], F + b[2]), radius, PAINT, colour, sides, caps and not upright, end, inside)
    if caps and upright:     # only the top, because nobody sees an upright rod from below
        r = radius if end is None else end
        q.face([(a[0] + r * math.cos(k), a[1] + r * math.sin(k), F + b[2]) for k in np.arange(sides) * 2 * math.pi / sides], (0, 0, 1),
               PAINT, colour, light=0.5)


def sheet(name, wall, along, z, width, height, out=0.012, tilt=0.0):
    """A paper or a board on a wall, centred at `along` and z over the floor. wall: the direction into the room, and the
    coordinate of the wall."""
    facing, at = wall
    axis = 0 if facing[1] == 'x' else 1
    sign = 1 if facing[0] == '+' else -1
    normal = np.zeros(3)
    normal[axis] = sign
    right = np.cross((0, 0, 1), normal)
    up = np.array((0.0, 0, 1))
    c, s_ = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    right, up = right * c + up * s_, up * c - right * s_
    middle = np.zeros(3)
    middle[axis], middle[1 - axis], middle[2] = at + sign * out, along, F + z
    corners = [middle + right * i * width / 2 + up * j * height / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    texture, u0, v0, u1, v1 = CELLS.get(name, (name, 0, 0, 1, 1))     # a name without a cell is a texture of its own
    q.face(corners, normal, texture, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=1.0)


north, south = ('-y', Y1), ('+y', Y0)


def mug(x, y, z, colour, full=True):
    q.vessel((x, y, F + z), 0.09, 0.04, 0.04, 0.078 if full else 0.008, colour, (86, 56, 34) if full else colour, PAINT, sides=9)
    box(x + 0.038, y - 0.007, z + 0.018, x + 0.064, y + 0.007, z + 0.072, PAINT, colour)


def plate_of_food(x, y, z):
    rod((x, y, z), (x, y, z + 0.015), 0.125, WHITE, 12)
    rod((x, y, z + 0.015), (x, y, z + 0.02), 0.075, (186, 110, 60), 10)
    box(x + 0.135, y - 0.09, z, x + 0.155, y + 0.09, z + 0.006, PAINT, CHROME)


def chair(x, y, facing, colour=CHAIR, high=0.0):
    """A wooden chair. facing: where the person on it looks, '+x', '-x', '+y' or '-y'. high: the height of what it stands on."""
    axis = 0 if facing[1] == 'x' else 1
    sign = 1 if facing[0] == '+' else -1

    def part(u0, u1, v0, v1, z0, z1, skip=''):
        """u goes to the front of the chair, v across it."""
        a, b = sorted((sign * u0, sign * u1))
        low, high_ = [0, 0], [0, 0]
        low[axis], high_[axis] = a, b
        low[1 - axis], high_[1 - axis] = v0, v1
        box(x + low[0], y + low[1], high + z0, x + high_[0], y + high_[1], high + z1, WOOD, colour, skip)

    part(-0.21, 0.21, -0.21, 0.21, 0.42, 0.46)
    for u in (-0.20, 0.16):
        for v in (-0.20, 0.16):
            part(u, u + 0.04, v, v + 0.04, 0.0, 0.42, 'zZ')
    for v in (-0.20, 0.16):
        part(-0.21, -0.17, v, v + 0.04, 0.46, 0.92, 'z')
    part(-0.205, -0.175, -0.16, 0.16, 0.76, 0.90)
    part(-0.20, -0.18, -0.16, 0.16, 0.60, 0.66)
    q.solid((x - 0.21, y - 0.21, F + high), (x + 0.21, y + 0.21, F + high + 0.46))
    back = [[x - 0.21, y - 0.21, F + high + 0.46], [x + 0.21, y + 0.21, F + high + 0.92]]
    back[sign > 0][axis] = (x, y)[axis] - sign * 0.17      # only the back edge
    q.solid(*back)
    s.occupies((x - 0.21, y - 0.21, F + high), (x + 0.21, y + 0.21, F + high + 0.46))


def table(x, y, w, d, colour=TABLE, z=0.74):
    box(x - w / 2, y - d / 2, z - 0.04, x + w / 2, y + d / 2, z, WOOD, colour)
    for u in (x - w / 2 + 0.05, x + w / 2 - 0.11):
        for v in (y - d / 2 + 0.05, y + d / 2 - 0.11):
            box(u, v, 0.0, u + 0.06, v + 0.06, z - 0.04, WOOD, (130, 90, 66), 'zZ')
    box(x - w / 2 + 0.06, y - d / 2 + 0.06, z - 0.12, x + w / 2 - 0.06, y + d / 2 - 0.06, z - 0.04, WOOD, (140, 98, 72), 'zZ')
    q.solid((x - w / 2, y - d / 2, F), (x + w / 2, y + d / 2, F + z))
    s.occupies((x - w / 2, y - d / 2, F), (x + w / 2, y + d / 2, F + z))


def domino(x, y, z, turned=False, up=True):
    a, b = (0.027, 0.055) if not turned else (0.055, 0.027)
    box(x - a / 2, y - b / 2, z, x + a / 2, y + b / 2, z + 0.012, PAINT, (246, 240, 220), 'z')
    if not up:
        return
    top = z + 0.0125
    line = (a / 2 - 0.003, 0.0015) if not turned else (0.0015, b / 2 - 0.003)
    box(x - line[0], y - line[1], top - 0.002, x + line[0], y + line[1], top, PAINT, BLACK, 'zxXyY')
    for k in (-1, 1):
        dx, dy = (0, k * b / 4) if not turned else (k * a / 4, 0)
        box(x + dx - 0.004, y + dy - 0.004, top - 0.002, x + dx + 0.004, y + dy + 0.004, top, PAINT, BLACK, 'zxXyY')


# ---- beams under the ceiling
for x in (-3.45, 0.0, 3.45):
    box(x - 0.09, Y0, 3.37, x + 0.09, Y1, 3.55, WOOD, (128, 96, 76), 'ZyY')

# ---- the domino table, two players across from each other
table(-4.4, 9.7, 0.7, 0.7, (150, 188, 150))
chair(-5.3, 9.7, '+x')
chair(-3.5, 9.7, '-x')
for i, (dx, dy, turned) in enumerate(((0, 0, True), (0.058, 0, True), (0.116, 0, True), (0.158, 0.014, False), (-0.058, 0, True),
                                      (-0.099, -0.014, False), (-0.099, -0.072, False))):
    domino(-4.4 + dx, 9.7 + dy, 0.74, turned)
for k in range(5):
    domino(-4.70, 9.56 + 0.07 * k, 0.74, True, up=False)
    domino(-4.10, 9.57 + 0.07 * k, 0.74, True, up=False)
for k in range(4):      # the ones that nobody has drawn yet
    domino(-4.48 + 0.04 * k, 9.96 + 0.015 * (k % 2), 0.74, False, up=False)
mug(-4.66, 9.96, 0.74, (190, 60, 50))
mug(-4.14, 9.42, 0.74, (60, 90, 140))
box(-4.30, 9.88, 0.74, -4.08, 10.04, 0.752, PAINT, WHITE)     # the score on a pad
rod((-4.27, 9.86, 0.757), (-4.11, 9.89, 0.757), 0.006, BLUE, 5)

# ---- the table of the oldest member, at the window where he sees both doors
table(5.6, 11.6, 0.7, 0.7)
chair(6.72, 11.6, '-x')
chair(5.6, 12.27, '-y')
mug(5.95, 11.38, 0.74, WHITE)
for k in range(3):      # a folded newspaper
    box(5.55 + 0.01 * k, 11.62, 0.74 + 0.006 * k, 5.89 + 0.01 * k, 11.90, 0.746 + 0.006 * k, PAINT, (222, 216, 200), 'z')
for k in range(5):
    box(5.60, 11.65 + 0.045 * k, 0.758, 5.86, 11.66 + 0.045 * k, 0.759, PAINT, (90, 86, 80), 'z')
for x, y in ((5.52, 11.35), (5.6, 11.42)):      # his spectacles
    rod((x, y, 0.741), (x, y, 0.749), 0.032, DARK, 8)

# ---- the long table before the stage, and a square one near the doors
table(1.55, 8.65, 2.3, 0.9, (214, 176, 136))
for x in (0.85, 1.55, 2.25):
    chair(x, 7.98, '+y')
    chair(x, 9.32, '-y')
for x, y, colour in ((0.75, 8.55, WHITE), (1.45, 8.90, (60, 90, 140)), (2.35, 8.45, (190, 60, 50)), (2.05, 8.88, WHITE)):
    mug(x, y, 0.74, colour)
plate_of_food(1.55, 8.42, 0.74)
rod((1.95, 8.62, 0.74), (1.95, 8.62, 0.90), 0.09, (120, 150, 130), 12)          # the enamel coffee pot
rod((1.95, 8.62, 0.90), (1.95, 8.62, 0.935), 0.05, (120, 150, 130), 10, end=0.02)
rod((2.02, 8.62, 0.80), (2.12, 8.62, 0.89), 0.016, (120, 150, 130), 6)
table(1.85, 11.55, 0.9, 0.9)
chair(1.85, 12.27, '-y')
chair(1.85, 10.83, '+y')
chair(2.57, 11.55, '-x')
chair(1.13, 11.55, '+x')
mug(1.62, 11.78, 0.74, (60, 120, 80))
for k, (x, y) in enumerate(((1.95, 11.40), (2.02, 11.47), (1.90, 11.55), (2.08, 11.62))):       # a game of cards
    box(x, y, 0.741 + 0.001 * k, x + 0.064, y + 0.092, 0.742 + 0.001 * k, PAINT, WHITE, 'z')
    box(x + 0.022, y + 0.033, 0.7425 + 0.001 * k, x + 0.042, y + 0.059, 0.7426 + 0.001 * k, PAINT, RED if k % 2 else BLACK, 'z')

# ---- the stage, with its curtain, the accordion and a music stand
box(STAGE_X, Y0, 0.0, X1, STAGE_Y, STAGE, WOOD, (170, 126, 92), 'zyX', solid=True)
box(STAGE_X, STAGE_Y - 0.03, STAGE - 0.05, X1, STAGE_Y + 0.012, STAGE + 0.004, WOOD, (120, 84, 60))
for x0, x1 in ((STAGE_X, STAGE_X + 0.75), (X1 - 0.75, X1)):
    box(x0, Y0, STAGE, x1, Y0 + 0.14, 2.92, 'dc_curtain', skip='zy', tile=1.0)
box(STAGE_X + 0.75, Y0, STAGE, X1 - 0.75, Y0 + 0.05, 2.62, 'dc_curtain', (176, 160, 160), 'zyxX')
box(STAGE_X, Y0, 2.62, X1, Y0 + 0.20, 3.02, 'dc_curtain', skip='y')
box(STAGE_X, Y0 + 0.2, 2.60, X1, Y0 + 0.205, 2.66, PAINT, BRASS, 'y')
AX, AY = 4.95, 5.75     # the chair of the player
chair(AX, AY, '+y', (170, 60, 46), STAGE)
# the accordion on the seat: red ends, black bellows with their folds, keys on the player's right
z = STAGE + 0.46
box(AX - 0.25, AY - 0.10, z, AX - 0.13, AY + 0.12, z + 0.38, PAINT, (170, 36, 34))
box(AX + 0.11, AY - 0.10, z, AX + 0.23, AY + 0.12, z + 0.38, PAINT, (170, 36, 34))
for k in range(6):
    x = AX - 0.13 + 0.04 * k
    box(x, AY - 0.085, z + 0.015, x + 0.022, AY + 0.105, z + 0.365, PAINT, BLACK)
    box(x + 0.022, AY - 0.07, z + 0.03, x + 0.04, AY + 0.09, z + 0.35, PAINT, (70, 60, 60))
box(AX - 0.31, AY + 0.03, z + 0.03, AX - 0.25, AY + 0.11, z + 0.35, PAINT, WHITE)
for k in range(6):
    box(AX - 0.312, AY + 0.068, z + 0.06 + 0.048 * k, AX - 0.25, AY + 0.112, z + 0.082 + 0.048 * k, PAINT, BLACK)
for k in range(12):
    rod((AX + 0.145 + 0.03 * (k % 3), AY + 0.12, z + 0.08 + 0.065 * (k // 3)), (AX + 0.145 + 0.03 * (k % 3), AY + 0.135, z + 0.08 + 0.065 * (k // 3)),
        0.009, WHITE, 4)
q.solid((AX - 0.31, AY - 0.10, F + STAGE + 0.46), (AX + 0.23, AY + 0.13, F + STAGE + 0.85))
q.solid((4.12, 6.12, F + STAGE), (4.58, 6.18, F + STAGE + 1.28))       # the music stand
for x in (AX - 0.19, AX + 0.17):        # the straps
    rod((x, AY + 0.125, z + 0.04), (x, AY + 0.14, z + 0.34), 0.012, (60, 40, 30), 5)
# the music stand and a microphone
for dx, dy in ((0.2, 0.1), (-0.2, 0.1), (0.0, -0.22)):
    rod((4.35 + dx, 6.15 + dy, STAGE), (4.35, 6.15, STAGE + 0.14), 0.01, BLACK, 5)
rod((4.35, 6.15, STAGE + 0.1), (4.35, 6.15, STAGE + 1.02), 0.012, BLACK, 6)
box(4.12, 6.13, STAGE + 0.98, 4.58, 6.16, STAGE + 1.28, PAINT, BLACK)
box(4.18, 6.12, STAGE + 1.01, 4.52, 6.13, STAGE + 1.25, PAINT, CREAM)
for k in range(5):
    box(4.21, 6.117, STAGE + 1.05 + 0.04 * k, 4.49, 6.12, STAGE + 1.056 + 0.04 * k, PAINT, DARK, 'Y')
rod((6.0, 6.35, STAGE), (6.0, 6.35, STAGE + 0.03), 0.16, BLACK, 12)
rod((6.0, 6.35, STAGE + 0.03), (6.0, 6.35, STAGE + 1.42), 0.012, CHROME, 6)
rod((6.0, 6.35, STAGE + 1.42), (6.0, 6.35, STAGE + 1.55), 0.035, DARK, 10, end=0.045)
# a bass drum that waits for Saturday
rod((6.85, 5.25, STAGE + 0.34), (6.85, 5.55, STAGE + 0.34), 0.33, (150, 40, 36), 16, caps=False)
for y in (5.24, 5.55):
    rod((6.85, y, STAGE + 0.34), (6.85, y + 0.01, STAGE + 0.34), 0.33, CREAM, 16)
for y in (5.24, 5.55):
    rod((6.85, y, STAGE + 0.34), (6.85, y + 0.025, STAGE + 0.34), 0.336, CHROME, 16, caps=False)
q.solid((6.5, 5.2, F + STAGE), (7.2, 5.6, F + STAGE + 0.68))

# ---- benches along the east wall, for the accordion evening
y0, y1 = 7.15, 9.55
box(X1 - 0.42, y0, 0.40, X1, y1, 0.45, WOOD, TABLE, 'X')
for y in (y0 + 0.1, (y0 + y1) / 2 - 0.04, y1 - 0.18):
    box(X1 - 0.38, y, 0.0, X1 - 0.06, y + 0.08, 0.40, WOOD, (130, 90, 66), 'zZ')
q.solid((X1 - 0.42, y0, F), (X1, y1, F + 0.45))
s.occupies((X1 - 0.42, y0, F), (X1, y1, F + 0.45))
for y, colour in ((7.5, (150, 60, 52)), (8.15, (58, 100, 130))):
    box(X1 - 0.40, y, 0.45, X1 - 0.04, y + 0.45, 0.50, PAINT, colour, 'z')       # cushions

# ---- the bar
BX0, BX1, BY0, BY1 = -6.05, -2.15, 6.00, 6.55
box(BX0, BY0 + 0.05, 0.0, BX1, BY1 - 0.06, 1.06, WOOD, (150, 104, 76), 'z')
for x in np.arange(BX0 + 0.06, BX1 - 0.3, 0.485):
    box(x, BY1 - 0.06, 0.16, x + 0.40, BY1 - 0.045, 0.94, WOOD, (190, 140, 100), 'y')
box(BX0 - 0.06, BY0 - 0.04, 1.06, BX1 + 0.06, BY1 + 0.08, 1.11, WOOD, (120, 72, 50))
rod((BX0, BY1 + 0.07, 0.18), (BX1, BY1 + 0.07, 0.18), 0.022, BRASS, 8)
for x in (BX0 + 0.3, -4.1, BX1 - 0.3):
    rod((x, BY1 - 0.04, 0.18), (x, BY1 + 0.07, 0.18), 0.012, BRASS, 6)
q.solid((BX0, BY0, F), (BX1, BY1, F + 1.11))
s.occupies((BX0, BY0, F), (BX1, BY1 + 0.08, F + 1.11))
for x in (-5.55, -4.6, -3.65, -2.7):        # stools
    rod((x, 6.98, 0.0), (x, 6.98, 0.03), 0.17, DARK, 12)
    rod((x, 6.98, 0.03), (x, 6.98, 0.74), 0.028, CHROME, 8)
    rod((x, 6.98, 0.30), (x, 6.98, 0.33), 0.13, CHROME, 12, caps=False)
    rod((x, 6.98, 0.74), (x, 6.98, 0.82), 0.17, (130, 40, 36), 12)
    q.solid((x - 0.17, 6.81, F), (x + 0.17, 7.15, F + 0.82))
    s.occupies((x - 0.17, 6.81, F), (x + 0.17, 7.15, F + 0.82))
# on the counter: the savings box in the shape of a ship, cups, a jar, the till book
SX, SY = -2.75, 6.28
q.face([(SX - 0.30, SY - 0.07, F + 1.11), (SX + 0.20, SY - 0.07, F + 1.11), (SX + 0.33, SY, F + 1.11), (SX + 0.20, SY + 0.07, F + 1.11),
        (SX - 0.30, SY + 0.07, F + 1.11)], (0, 0, 1), PAINT, (60, 30, 28))
hull = ((SX - 0.30, SY - 0.07), (SX + 0.20, SY - 0.07), (SX + 0.33, SY), (SX + 0.20, SY + 0.07), (SX - 0.30, SY + 0.07))
for (ax, ay), (bx, by) in zip(hull, hull[1:] + hull[:1]):
    normal = (by - ay, ax - bx, 0)
    q.face([(ax, ay, F + 1.11), (bx, by, F + 1.11), (bx, by, F + 1.15), (ax, ay, F + 1.15)], normal, PAINT, (150, 44, 36))
    q.face([(ax, ay, F + 1.15), (bx, by, F + 1.15), (bx, by, F + 1.21), (ax, ay, F + 1.21)], normal, PAINT, (36, 42, 56))
q.face([(x, y, F + 1.21) for x, y in hull], (0, 0, 1), PAINT, (172, 134, 92))
box(SX - 0.24, SY - 0.045, 1.21, SX - 0.04, SY + 0.045, 1.29, PAINT, WHITE)
for k in range(3):
    box(SX - 0.21 + 0.055 * k, SY + 0.045, 1.235, SX - 0.18 + 0.055 * k, SY + 0.048, 1.265, PAINT, DARK, 'y')
rod((SX - 0.13, SY, 1.29), (SX - 0.13, SY, 1.39), 0.032, (170, 44, 34), 10)
rod((SX - 0.13, SY, 1.39), (SX - 0.13, SY, 1.41), 0.034, BLACK, 10)
rod((SX + 0.15, SY, 1.21), (SX + 0.15, SY, 1.42), 0.006, BRASS, 5)
box(SX + 0.02, SY - 0.008, 1.211, SX + 0.10, SY + 0.008, 1.2125, PAINT, BLACK, 'z')         # the slot
sheet('fund', ('+y', SY + 0.07), SX - 0.05, 1.18, 0.20, 0.05, out=0.003)
for k in range(3):
    for i in range(2):
        mug(-5.75 + 0.13 * k, 6.15 + 0.14 * i, 1.11, (WHITE, (190, 60, 50), (60, 90, 140))[(k + i) % 3], full=False)
rod((-4.95, 6.30, 1.11), (-4.95, 6.30, 1.32), 0.085, (196, 150, 90), 12)          # biscuits
rod((-4.95, 6.30, 1.32), (-4.95, 6.30, 1.35), 0.09, DARK, 12)
box(-4.35, 6.15, 1.11, -4.05, 6.42, 1.135, PAINT, (60, 80, 60), 'z')              # the tab book
box(-4.33, 6.17, 1.135, -4.07, 6.40, 1.14, PAINT, WHITE, 'z')
mug(-3.45, 6.45, 1.11, WHITE)
# behind the bar: the coffee urn and the back shelves with cups, soda and the radio
box(-5.95, Y0, 0.0, -2.25, Y0 + 0.42, 0.90, WOOD, (140, 100, 72), 'zy', solid=True)
box(-5.98, Y0, 0.90, -2.22, Y0 + 0.45, 0.93, WOOD, (110, 70, 50), 'y')
for x in np.arange(-5.88, -2.5, 0.60):
    box(x, Y0 + 0.42, 0.08, x + 0.52, Y0 + 0.432, 0.84, WOOD, (176, 130, 94), 'y')
    box(x + 0.22, Y0 + 0.432, 0.62, x + 0.30, Y0 + 0.445, 0.65, PAINT, BRASS, 'y')
rod((-5.55, Y0 + 0.22, 0.93), (-5.55, Y0 + 0.22, 1.45), 0.16, CHROME, 14)        # the urn
rod((-5.55, Y0 + 0.22, 1.45), (-5.55, Y0 + 0.22, 1.54), 0.14, CHROME, 14, end=0.04)
rod((-5.55, Y0 + 0.22, 1.54), (-5.55, Y0 + 0.22, 1.57), 0.03, BLACK, 8)
rod((-5.55, Y0 + 0.38, 1.02), (-5.55, Y0 + 0.44, 1.02), 0.018, BLACK, 6)
for x in (-5.73, -5.37):
    box(x - 0.01, Y0 + 0.20, 1.15, x + 0.01, Y0 + 0.24, 1.30, PAINT, BLACK)
for level in (1.42, 1.80):
    box(-5.20, Y0, level, -2.30, Y0 + 0.24, level + 0.035, WOOD, (120, 80, 56), 'y')
for x in np.arange(-5.05, -4.55, 0.13):
    mug(x, Y0 + 0.12, 1.455, WHITE, full=False)
for k, x in enumerate(np.arange(-3.45, -2.35, 0.11)):
    colour = ((170, 90, 40), (60, 110, 70), (120, 40, 40))[k // 4 % 3]
    rod((x, Y0 + 0.12, 1.455), (x, Y0 + 0.12, 1.64), 0.036, colour, 8)
    rod((x, Y0 + 0.12, 1.64), (x, Y0 + 0.12, 1.72), 0.036, colour, 8, end=0.012)
# the radio
box(-4.35, Y0 + 0.04, 1.455, -3.75, Y0 + 0.22, 1.72, WOOD, (130, 76, 50))
box(-4.31, Y0 + 0.22, 1.49, -4.02, Y0 + 0.226, 1.69, PAINT, (188, 166, 120), 'y')
for k in range(5):
    box(-4.31, Y0 + 0.226, 1.505 + 0.038 * k, -4.02, Y0 + 0.229, 1.515 + 0.038 * k, PAINT, (90, 70, 50), 'y')
box(-3.97, Y0 + 0.22, 1.60, -3.79, Y0 + 0.227, 1.69, PAINT, (246, 220, 140), 'y')
for x in (-3.93, -3.83):
    rod((x, Y0 + 0.22, 1.53), (x, Y0 + 0.25, 1.53), 0.025, CREAM, 10)
rod((-3.80, Y0 + 0.08, 1.72), (-3.50, Y0 + 0.08, 1.785), 0.005, CHROME, 4)     # the antenna stays under the shelf
# the chalk board and the clock
box(-5.05, Y0, 2.02, -3.45, Y0 + 0.02, 2.56, WOOD, (100, 66, 46), 'y')
sheet('bar', south, -4.25, 2.29, 1.52, 0.475, out=0.024)


def clock(x, y, z):
    rod((x, y, z), (x, y + 0.05, z), 0.20, DARK, 16)
    rod((x, y + 0.05, z), (x, y + 0.055, z), 0.175, WHITE, 16)
    for i in range(12):
        t = i * math.pi / 6
        u, w = x + 0.145 * math.sin(t), z + 0.145 * math.cos(t)
        box(u - 0.007, y + 0.055, w - 0.007, u + 0.007, y + 0.057, w + 0.007, PAINT, BLACK, 'y')
    rod((x, y + 0.062, z), (x + 0.02, y + 0.062, z - 0.11), 0.007, BLACK, 5)      # nearly six
    rod((x, y + 0.064, z), (x - 0.02, y + 0.064, z + 0.14), 0.005, BLACK, 5)


clock(-2.75, Y0, 2.29)

# ---- the hooks: one for each member, a brass name plate above each
HX0, HX1 = -1.95, 0.35
box(HX0, Y0, 0.98, HX1, Y0 + 0.035, 2.42, WOOD, (112, 76, 52), 'y')
box(HX0 - 0.04, Y0, 2.42, HX1 + 0.04, Y0 + 0.07, 2.48, WOOD, (90, 60, 42), 'y')


def cargo_hook(x, z, polished):
    """A docker's hand hook on a nail: a wooden grip, and the steel that curves down from its middle."""
    y = Y0 + 0.075
    steel = (206, 212, 220) if polished else (92, 88, 86)
    box(x - 0.012, Y0 + 0.035, z - 0.010, x + 0.012, y, z + 0.004, PAINT, DARK, 'y')
    rod((x - 0.065, y, z - 0.025), (x + 0.065, y, z - 0.025), 0.018, (150, 96, 56) if polished else (96, 66, 44), 6)
    points = [(x, z - 0.03), (x, z - 0.17), (x + 0.012, z - 0.215), (x + 0.045, z - 0.238), (x + 0.08, z - 0.222), (x + 0.092, z - 0.18)]
    for i, ((ax, az), (bx, bz)) in enumerate(zip(points, points[1:])):
        more = 0.006 / math.hypot(bx - ax, bz - az)      # each piece goes a little into the next one, so that the curve is closed
        rod((ax, y, az), (bx + (bx - ax) * more, y, bz + (bz - az) * more), 0.012, steel, 4, caps=False,
            end=0.002 if i == len(points) - 2 else 0.012)


HOOKS = {}
for i in range(len(MEMBERS)):
    row, col_ = divmod(i, 7)
    x, z = HX0 + 0.19 + 0.32 * col_, (2.12, 1.66)[row]
    HOOKS[i] = (x, z)
    sheet('plate%d' % i, ('+y', Y0 + 0.035), x, z + 0.10, 0.27, 0.073, out=0.004)
    cargo_hook(x, z, i == MORENO)
# below the polished plate: a little shelf with a clean cup on its saucer
mx, mz = HOOKS[MORENO]
box(mx - 0.13, Y0 + 0.035, mz - 0.36, mx + 0.13, Y0 + 0.19, mz - 0.33, WOOD, (170, 124, 86), 'y')
rod((mx, Y0 + 0.11, mz - 0.33), (mx, Y0 + 0.11, mz - 0.318), 0.075, WHITE, 14)
mug(mx, Y0 + 0.11, mz - 0.318, WHITE, full=False)
rod((mx, Y0 + 0.11, mz - 0.248), (mx, Y0 + 0.11, mz - 0.228), 0.0415, BLUE, 9, caps=False)

# ---- the hatch: its shelf, the board of the day above it, a bell
box(HATCH[0] - 0.08, Y0 - 0.135, 1.012, HATCH[1] + 0.08, Y0 + 0.20, 1.056, WOOD, (190, 140, 100))
for x0, x1, z0, z1 in ((HATCH[0] - 0.07, HATCH[0], 1.05, 2.12), (HATCH[1], HATCH[1] + 0.07, 1.05, 2.12), (HATCH[0], HATCH[1], 2.05, 2.12),
                       (KDOOR[0] - 0.07, KDOOR[0], 0.0, 2.14), (KDOOR[1], KDOOR[1] + 0.07, 0.0, 2.14), (KDOOR[0], KDOOR[1], 2.07, 2.14)):
    box(x0, Y0, z0, x1, Y0 + 0.02, z1, WOOD, TRIM, 'y')
box(0.45, Y0, 2.18, 2.15, Y0 + 0.02, 2.82, WOOD, (100, 66, 46), 'y')
sheet('dish', south, 1.30, 2.50, 1.60, 0.60, out=0.024)
rod((1.85, Y0 + 0.08, 1.05), (1.85, Y0 + 0.08, 1.065), 0.06, DARK, 10)
rod((1.85, Y0 + 0.08, 1.065), (1.85, Y0 + 0.08, 1.11), 0.05, BRASS, 10, end=0.012)
for x in (0.75, 1.05):      # two bowls of stew that wait
    q.vessel((x, Y0 + 0.02, F + 1.05), 0.05, 0.06, 0.095, 0.035, WHITE, (176, 98, 52), PAINT, sides=12)

# ---- in the kitchen: the sink, pots on a shelf, a fridge and sacks
box(KX0, KY0, 0.0, KX0 + 0.55, KY0 + 0.95, 0.88, WOOD, (160, 176, 160), 'zxy', solid=True)
box(KX0, KY0, 0.88, KX0 + 0.58, KY0 + 0.98, 0.91, PAINT, STEEL, 'xy')
box(KX0 + 0.08, KY0 + 0.30, 0.911, KX0 + 0.48, KY0 + 0.80, 0.914, PAINT, (84, 90, 96), 'z')
rod((KX0 + 0.05, KY0 + 0.55, 0.91), (KX0 + 0.05, KY0 + 0.55, 1.14), 0.016, CHROME, 6)
rod((KX0 + 0.05, KY0 + 0.55, 1.14), (KX0 + 0.24, KY0 + 0.55, 1.12), 0.014, CHROME, 6)
box(1.05, KY0, 1.45, 2.25, KY0 + 0.28, 1.49, WOOD, (150, 108, 76), 'y')
for x, r, h, colour in ((1.22, 0.11, 0.20, CHROME), (1.55, 0.14, 0.24, (60, 90, 130)), (1.92, 0.09, 0.15, CHROME), (2.14, 0.07, 0.19, (176, 60, 44))):
    rod((x, KY0 + 0.14, 1.49), (x, KY0 + 0.14, 1.49 + h), r, colour, 12)
for name, x, r, h in (('coffee', 1.22, 0.11, 0.20), ('sugar', 1.55, 0.14, 0.24), ('flour', 1.92, 0.09, 0.15), ('beans', 2.14, 0.07, 0.19)):
    sheet(name, ('+y', KY0 + 0.14 + r), x, 1.49 + h / 2, 1.5 * r, 0.75 * r, out=0.004)
sheet('washup', ('+y', KY0), 0.66, 1.62, 0.40, 0.52, tilt=-1.5)
sheet('recipe', ('+y', KY0), 2.52, 1.62, 0.36, 0.47, tilt=2.0)
box(KX1 - 0.62, KY0, 0.0, KX1, KY0 + 0.62, 1.55, PAINT, (230, 226, 210), 'zyX', solid=True)
box(KX1 - 0.60, KY0 + 0.62, 1.06, KX1 - 0.02, KY0 + 0.64, 1.53, PAINT, (240, 236, 222), 'y')
box(KX1 - 0.60, KY0 + 0.62, 0.04, KX1 - 0.02, KY0 + 0.64, 1.02, PAINT, (240, 236, 222), 'y')
for z0, z1 in ((0.70, 0.96), (1.12, 1.34)):
    box(KX1 - 0.56, KY0 + 0.64, z0, KX1 - 0.53, KY0 + 0.67, z1, PAINT, CHROME)
# the big pot on the cooker
rod((2.05, KY0 + 0.33, 0.92), (2.05, KY0 + 0.33, 1.22), 0.17, (150, 156, 164), 14)
rod((2.05, KY0 + 0.33, 1.22), (2.05, KY0 + 0.33, 1.25), 0.175, CHROME, 14)
rod((2.05, KY0 + 0.33, 1.25), (2.05, KY0 + 0.33, 1.29), 0.025, BLACK, 6)

for y, r in ((3.80, 0.13), (4.12, 0.11), (4.40, 0.09)):      # pans on the west wall of the kitchen
    rod((KX0, y, 1.72), (KX0 + 0.03, y, 1.72), r, DARK, 12)
    box(KX0, y - 0.012, 1.72 + r - 0.01, KX0 + 0.025, y + 0.012, 1.72 + r + 0.16, PAINT, BLACK, 'x')
for y, colour in ((4.05, (176, 148, 104)), (4.38, (160, 132, 92))):       # sacks of potatoes and rice
    rod((KX1 - 0.22, y, 0.0), (KX1 - 0.22, y, 0.40), 0.16, colour, 9, end=0.14)
    rod((KX1 - 0.22, y, 0.40), (KX1 - 0.22, y, 0.52), 0.14, colour, 9, end=0.04)
q.solid((KX1 - 0.38, 3.89, F), (KX1 - 0.02, 4.54, F + 0.5))
for name, y in (('potatoes', 4.05), ('rice', 4.38)):
    sheet(name, ('-x', KX1 - 0.38), y, 0.22, 0.22, 0.11, out=0.004)

RX, RY = -2.65, 10.95     # a round table where people put their caps down
rod((RX, RY, 0.70), (RX, RY, 0.74), 0.42, (150, 104, 74), 16)
rod((RX, RY, 0.0), (RX, RY, 0.70), 0.045, DARK, 8, caps=False)
rod((RX, RY, 0.0), (RX, RY, 0.03), 0.24, DARK, 12)
q.solid((RX - 0.36, RY - 0.36, F), (RX + 0.36, RY + 0.36, F + 0.74))
s.occupies((RX - 0.42, RY - 0.42, F), (RX + 0.42, RY + 0.42, F + 0.74))
chair(RX, RY - 0.66, '+y')
chair(RX, RY + 0.66, '-y')
mug(RX + 0.18, RY - 0.12, 0.74, (60, 90, 140))
rod((RX - 0.12, RY + 0.08, 0.74), (RX - 0.12, RY + 0.08, 0.79), 0.11, (60, 66, 74), 12, end=0.08)      # a cap
box(RX - 0.17, RY - 0.08, 0.74, RX - 0.07, RY - 0.02, 0.755, PAINT, (60, 66, 74))

# ---- who is ill, and who brings soup: cork on the west wall between the windows
box(X0, 8.70, 1.10, X0 + 0.025, 9.92, 2.06, WOOD, (214, 170, 118), 'x')
for y0, y1, z0, z1 in ((8.66, 8.70, 1.06, 2.10), (9.92, 9.96, 1.06, 2.10), (8.70, 9.92, 1.06, 1.10), (8.70, 9.92, 2.06, 2.10)):
    box(X0, y0, z0, X0 + 0.04, y1, z1, WOOD, (110, 74, 50), 'x')
wall = ('+x', X0 + 0.025)
sheet('ill', wall, 9.31, 1.96, 1.12, 0.175, out=0.004)
for name, y, z, tilt in (('slip1', 9.02, 1.68, 3), ('slip2', 9.58, 1.66, -4), ('slip3', 9.04, 1.31, -2), ('slip4', 9.60, 1.29, 5)):
    sheet(name, wall, y, z, 0.46, 0.34, out=0.006, tilt=tilt)
    rod((X0 + 0.031, y, z + 0.14), (X0 + 0.045, y, z + 0.14), 0.014, RED, 6)

# ---- the glass case with the things from the crates, on the front wall
CX0, CX1, CY = -4.30, -3.10, Y1 - 0.42
box(CX0, CY, 0.0, CX1, Y1, 0.72, WOOD, (130, 86, 60), 'zY', solid=True)
box(CX0 - 0.02, CY - 0.02, 0.72, CX1 + 0.02, Y1, 0.75, WOOD, (100, 66, 46), 'Y')
box(CX0 + 0.02, Y1 - 0.02, 0.75, CX1 - 0.02, Y1, 1.80, PAINT, (74, 100, 90), 'Y')
for x in (CX0, CX1 - 0.04):
    for y in (CY, Y1 - 0.04):
        box(x, y, 0.75, x + 0.04, y + 0.04, 1.80, WOOD, (100, 66, 46), 'zZ')
box(CX0 - 0.02, CY - 0.02, 1.80, CX1 + 0.02, Y1, 1.86, WOOD, (100, 66, 46), 'Y')
box(CX0 + 0.02, CY + 0.03, 1.27, CX1 - 0.02, Y1 - 0.02, 1.29, PAINT, (196, 214, 212))
q.solid((CX0, CY, F + 0.72), (CX1, Y1, F + 1.86))
s.occupies((CX0, CY, F), (CX1, Y1, F + 1.86))
sheet('found', ('-y', CY), (CX0 + CX1) / 2, 0.50, 0.62, 0.18, out=0.004)
# a doll with a blue dress, who sits on the upper shelf
dx, dy = -4.02, Y1 - 0.20
rod((dx, dy, 1.29), (dx, dy, 1.46), 0.085, (70, 100, 160), 12, end=0.035)
rod((dx, dy, 1.46), (dx, dy, 1.49), 0.022, (236, 196, 170), 8)
rod((dx, dy, 1.49), (dx, dy, 1.53), 0.035, (240, 204, 178), 10, end=0.052)
rod((dx, dy, 1.53), (dx, dy, 1.57), 0.052, (240, 204, 178), 10, end=0.035)
rod((dx, dy + 0.012, 1.555), (dx, dy + 0.012, 1.60), 0.056, (176, 120, 50), 10, end=0.02)
for x in (dx - 0.018, dx + 0.018):
    box(x - 0.006, dy - 0.053, 1.525, x + 0.006, dy - 0.048, 1.537, PAINT, (40, 40, 70))
    far = x + (x - dx) * 2.6
    rod((x, dy - 0.04, 1.31), (far, dy - 0.14, 1.31), 0.016, (240, 204, 178), 6)
    box(far - 0.016, dy - 0.162, 1.29, far + 0.016, dy - 0.134, 1.335, PAINT, (60, 34, 30))
for side in (-1, 1):
    rod((dx + 0.04 * side, dy, 1.43), (dx + 0.11 * side, dy - 0.03, 1.35), 0.014, (240, 204, 178), 6)
# the trumpet
tx, ty, tz = -3.60, Y1 - 0.22, 1.36
rod((tx - 0.20, ty, tz + 0.03), (tx + 0.12, ty, tz + 0.03), 0.012, BRASS, 8)
rod((tx + 0.12, ty, tz + 0.03), (tx + 0.24, ty, tz + 0.03), 0.014, BRASS, 12, caps=False, end=0.068, inside=True)
rod((tx - 0.22, ty, tz + 0.03), (tx - 0.20, ty, tz + 0.03), 0.018, CHROME, 8)
rod((tx - 0.12, ty, tz - 0.035), (tx + 0.10, ty, tz - 0.035), 0.011, BRASS, 8)
for x in (tx - 0.12, tx + 0.10):
    rod((x, ty, tz - 0.035), (x, ty, tz + 0.03), 0.011, BRASS, 8)
for x in (tx - 0.04, tx, tx + 0.04):
    rod((x, ty, tz - 0.05), (x, ty, tz + 0.07), 0.015, BRASS, 8)
    rod((x, ty, tz + 0.07), (x, ty, tz + 0.085), 0.012, WHITE, 8)
for x in (tx - 0.15, tx + 0.14):
    box(x - 0.012, ty - 0.012, 1.29, x + 0.012, ty + 0.012, tz - 0.035, PAINT, DARK, 'z')
# the tin of tea, a ship in a globe of glass and a single red shoe
box(-4.14, Y1 - 0.27, 0.75, -3.92, Y1 - 0.11, 1.03, PAINT, (32, 92, 66), 'z')
sheet('tea', ('-y', Y1 - 0.27), -4.03, 0.89, 0.19, 0.13, out=0.003)
rod((-4.03, Y1 - 0.19, 1.03), (-4.03, Y1 - 0.19, 1.05), 0.07, BRASS, 10)
box(-3.70, Y1 - 0.26, 0.75, -3.56, Y1 - 0.16, 0.79, PAINT, (176, 36, 34), 'z')
rod((-3.56, Y1 - 0.21, 0.75), (-3.56, Y1 - 0.21, 0.785), 0.05, (176, 36, 34), 10)
box(-3.70, Y1 - 0.26, 0.79, -3.62, Y1 - 0.16, 0.85, PAINT, (176, 36, 34), 'z')
rod((-3.33, Y1 - 0.2, 0.75), (-3.33, Y1 - 0.2, 0.79), 0.09, (110, 74, 50), 12)
box(-3.39, Y1 - 0.22, 0.79, -3.27, Y1 - 0.18, 0.83, PAINT, (40, 50, 80))
rod((-3.33, Y1 - 0.2, 0.83), (-3.33, Y1 - 0.2, 0.96), 0.004, DARK, 4)
q.face([(-3.33, Y1 - 0.2, F + 0.955), (-3.33, Y1 - 0.2, F + 0.845), (-3.265, Y1 - 0.2, F + 0.845)], (0, -1, 0), PAINT, WHITE)
q.face([(-3.33, Y1 - 0.2, F + 0.94), (-3.385, Y1 - 0.2, F + 0.845), (-3.33, Y1 - 0.2, F + 0.845)], (0, -1, 0), PAINT, CREAM)

# ---- the strike photograph between the door and the window, with its caption
box(-0.66, Y1 - 0.03, 1.27, 0.76, Y1, 2.33, WOOD, (70, 46, 34), 'Y')
sheet('dc_photo', ('-y', Y1 - 0.03), 0.05, 1.80, 1.30, 0.94, out=0.004)
sheet('caption', north, 0.05, 1.12, 0.86, 0.19, out=0.006)

# ---- the announcement and the dues list
sheet('dance', north, 3.70, 1.62, 0.58, 0.78, tilt=1.5)
sheet('dues', north, -6.98, 1.52, 0.40, 0.50, tilt=-1.0)

# ---- the stove in the corner by the second door, its pipe and the coal
px_, py_ = -6.78, 12.95
for dx_, dy_ in ((-0.18, -0.18), (0.18, -0.18), (-0.18, 0.18), (0.18, 0.18)):
    rod((px_ + dx_, py_ + dy_, 0.0), (px_ + dx_ * .7, py_ + dy_ * .7, 0.16), 0.025, BLACK, 6)
rod((px_, py_, 0.14), (px_, py_, 0.30), 0.18, BLACK, 14, end=0.27)
rod((px_, py_, 0.30), (px_, py_, 0.68), 0.27, BLACK, 14, end=0.24)
rod((px_, py_, 0.68), (px_, py_, 0.80), 0.24, BLACK, 14, end=0.13)
rod((px_, py_, 0.80), (px_, py_, 0.83), 0.19, DARK, 14)
rod((px_, py_, 0.83), (px_, py_, 3.55), 0.075, BLACK, 10, caps=False)
box(px_ + 0.262, py_ - 0.09, 0.36, px_ + 0.28, py_ + 0.09, 0.54, PAINT, (60, 46, 40))
box(px_ + 0.28, py_ - 0.06, 0.40, px_ + 0.284, py_ + 0.06, 0.43, PAINT, (250, 150, 60))
rod((px_ + 0.13, py_ - 0.06, 0.83), (px_ + 0.13, py_ - 0.06, 0.96), 0.075, (176, 180, 186), 10, end=0.055)      # the kettle on it
rod((px_ + 0.19, py_ - 0.06, 0.88), (px_ + 0.25, py_ - 0.06, 0.95), 0.014, (176, 180, 186), 5)
box(px_ + 0.08, py_ - 0.07, 0.99, px_ + 0.18, py_ - 0.05, 1.01, PAINT, BLACK)
q.solid((px_ - 0.3, py_ - 0.3, F), (px_ + 0.3, py_ + 0.3, F + 0.9))
s.occupies((px_ - 0.3, py_ - 0.3, F), (px_ + 0.3, py_ + 0.3, F + 0.9))
rod((-6.95, 12.25, 0.0), (-6.95, 12.25, 0.32), 0.16, (70, 74, 80), 10, end=0.2)
for x, y, z in ((-7.0, 12.22, 0.32), (-6.9, 12.29, 0.33), (-6.93, 12.18, 0.34)):
    box(x - 0.05, y - 0.05, z - 0.04, x + 0.05, y + 0.05, z + 0.02, PAINT, BLACK)
q.solid((-7.15, 12.05, F), (-6.75, 12.45, F + 0.34))
# a bench under the west windows, with a work jacket somebody left
box(X0, 10.25, 0.40, X0 + 0.40, 11.95, 0.45, WOOD, TABLE, 'x')
for y in (10.35, 11.77):
    box(X0 + 0.04, y, 0.0, X0 + 0.36, y + 0.08, 0.40, WOOD, (130, 90, 66), 'zZ')
q.solid((X0, 10.25, F), (X0 + 0.40, 11.95, F + 0.45))
s.occupies((X0, 10.25, F), (X0 + 0.40, 11.95, F + 0.45))
box(X0 + 0.06, 11.3, 0.45, X0 + 0.38, 11.8, 0.53, PAINT, (206, 116, 44))
box(X0 + 0.08, 11.3, 0.53, X0 + 0.36, 11.8, 0.54, PAINT, (226, 224, 190))
# the corner by the stage end of the bar: barrel and crates of soda bottles
rod((-6.82, 5.25, 0.0), (-6.82, 5.25, 0.46), 0.33, (146, 100, 66), 14, end=0.39, caps=False)
rod((-6.82, 5.25, 0.46), (-6.82, 5.25, 0.92), 0.39, (146, 100, 66), 14, end=0.33)
for z, r in ((0.12, 0.355), (0.44, 0.40), (0.78, 0.36)):
    rod((-6.82, 5.25, z), (-6.82, 5.25, z + 0.04), r, DARK, 14, caps=False)
q.solid((-7.21, 4.86, F), (-6.43, 5.64, F + 0.92))
s.occupies((-7.21, 4.86, F), (-6.43, 5.64, F + 0.92))
for level in range(3):
    z0 = 0.30 * level
    x0, y0 = X0 + 0.06 + 0.03 * (level % 2), 6.05
    box(x0, y0, z0, x0 + 0.46, y0 + 0.62, z0 + 0.04, WOOD, (196, 160, 110))
    for x in (x0, x0 + 0.43):
        box(x, y0, z0 + 0.04, x + 0.03, y0 + 0.62, z0 + 0.22, WOOD, (196, 160, 110), 'z')
    for y in (y0, y0 + 0.59):
        box(x0 + 0.03, y, z0 + 0.04, x0 + 0.43, y + 0.03, z0 + 0.22, WOOD, (176, 140, 96), 'z')
    for i in range(3 if level == 2 else 0):      # only the bottles on top can be seen
        for j in range(4):
            rod((x0 + 0.11 + 0.12 * i, y0 + 0.11 + 0.13 * j, z0 + 0.04), (x0 + 0.11 + 0.12 * i, y0 + 0.11 + 0.13 * j, z0 + 0.28),
                0.033, (60, 110, 70), 5, end=0.014)
q.solid((X0, 6.05, F), (X0 + 0.55, 6.67, F + 0.9))
s.occupies((X0, 6.05, F), (X0 + 0.55, 6.67, F + 0.9))


# ---- coats and caps on pegs in the corner by the first window
def coat(x, colour, cap=None):
    """On the front wall: shoulders, the body and two sleeves."""
    y = Y1
    rod((x, y, 1.76), (x, y - 0.11, 1.76), 0.012, CHROME, 6)
    for z0, z1, half in ((1.52, 1.74, 0.09), (0.98, 1.52, 0.13)):
        box(x - half, y - 0.11, z0, x + half, y - 0.02, z1, PAINT, colour, 'Y')
    for side in (-1, 1):
        rod((x + 0.11 * side, y - 0.08, 1.50), (x + 0.17 * side, y - 0.08, 0.96), 0.038, tuple(int(c * 0.75) for c in colour), 8)
    box(x - 0.07, y - 0.118, 1.64, x + 0.07, y - 0.11, 1.74, PAINT, tuple(int(c * 0.6) for c in colour), 'Y')
    box(x - 0.006, y - 0.114, 1.0, x + 0.006, y - 0.11, 1.52, PAINT, DARK, 'Y')
    if cap:
        rod((x, y - 0.09, 1.76), (x, y - 0.09, 1.86), 0.095, cap, 12, end=0.05)


box(6.62, Y1 - 0.025, 1.70, 7.34, Y1, 1.80, WOOD, TRIM, 'Y')
coat(6.80, (52, 66, 96), (60, 60, 64))
coat(7.17, (206, 116, 44))
# mats inside the two doors
for a, b in DOORS_X:
    box(a - 0.02, Y1 - 0.62, 0.0, b + 0.02, Y1 - 0.02, 0.012, PAINT, (96, 82, 66), 'z')

# ---- pennants of the ships that they unloaded, on a cord along two walls


def pennant(name, wall_y, inward, x, z):
    """A pennant with its wide end on the left of who looks at it."""
    y = wall_y + 0.012 * inward
    right = -inward          # the viewer's right along x
    left = x - right * 0.33
    texture, u0, v0, u1, v1 = CELLS[name]
    q.face([(left, y, F + z), (left + right * 0.66, y, F + z - 0.15), (left, y, F + z - 0.30)], (0, inward, 0), texture,
           uv=[(u0, v0), (u1, (v0 + v1) / 2), (u0, v1)], light=1.0)


for x, (name, _) in zip((-5.6, -4.75, -3.9, -3.05, -2.2, -1.35, -0.5, 0.35), SHIPS[:8]):
    pennant(name, Y0, 1, x, 3.18)
for x, (name, _) in zip((-3.2, -2.3, 1.4, 2.6, 4.4, 5.6), SHIPS[6:]):
    pennant(name, Y1, -1, x, 3.12)
for y, x0, x1, z in ((Y0 + 0.012, -6.1, 0.75, 3.19), (Y1 - 0.012, -3.7, 6.1, 3.13)):
    rod((x0, y, z), (x1, y, z), 0.005, DARK, 4)
q.make()

sets.cooker(p, (2.05, KY0, F), 90, splash=False)
sets.ceiling_lamps(p, (0.0, 9.25, F), 90, ceiling=3.55, columns=4, rows=2, spacing=(3.45, 4.2), style='shade')
sets.ceiling_lamps(p, (1.8, 3.65, F), 0, ceiling=2.55, columns=1, style='panel')

# ---------------------------------------------------------------------------------------------------------------- the windows
w = sets.Set(p, 'sashes', (0, 0, 0), -90, 4)
sash, pane = w.mesh, sets.Mesh(w)


def window(axis, a, b, z0, z1, at, columns, rows, frame, bar):
    """A window in a wall that goes along the other axis. at: the depth of the glass. columns, rows: the panes."""
    def box_(s0, s1, low_z, high_z, d=0.022):
        low, high = [0, 0, low_z], [0, 0, high_z]
        low[axis], high[axis] = at - d, at + d
        low[1 - axis], high[1 - axis] = s0, s1
        sash.box(tuple(low), tuple(high), PAINT, frame)

    box_(a, a + bar, z0, z1)
    box_(b - bar, b, z0, z1)
    box_(a + bar, b - bar, z0, z0 + bar)
    box_(a + bar, b - bar, z1 - bar, z1)
    for k in range(1, columns):
        x = a + (b - a) * k / columns
        box_(x - 0.009, x + 0.009, z0 + bar, z1 - bar, 0.014)
    for k in range(1, rows):
        z = z0 + (z1 - z0) * k / rows
        box_(a + bar, b - bar, z - 0.009, z + 0.009, 0.012)
    ring = [[0, 0, 0] for _ in range(4)]
    for point, (s_, z) in zip(ring, ((a, z0), (b, z0), (b, z1), (a, z1))):
        point[axis], point[1 - axis], point[2] = at, s_, z
    normal = [0, 0, 0]
    normal[axis] = 1
    pane.face(ring, normal, 'a51_glass', fit=True)
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = at - 0.02, at + 0.02
    low[1 - axis], high[1 - axis] = a, b
    sash.solid(low, high, 45)


for a, b in FRONT:
    window(1, a, b, SILL, HEAD, 13.89, 3, 2, (226, 228, 220), 0.045)
    sash.box((a - 0.05, Y1 - 0.09, SILL - 0.045), (b + 0.05, Y1, SILL), WOOD, (196, 150, 110))
for a, b in SIDE:
    for at, inner, sill_to in ((7.44, X1, X1 - 0.08), (-7.44, X0, X0 + 0.08)):
        window(0, a, b, SIDE_SILL, SIDE_HEAD, at, 8, 5, (58, 62, 68), 0.05)
        sash.box((min(inner, sill_to), a - 0.05, SIDE_SILL - 0.045), (max(inner, sill_to), b + 0.05, SIDE_SILL), WOOD, (196, 150, 110))
sash.make()
pane.make(glass=True)
# The glass of the case is in a model of its own, because it is not a window of the building.
g = sets.Set(p, 'casepane', (0, 0, 0), -90, 6)
case = sets.Mesh(g)
case.face([(CX0, CY, F + 0.75), (CX1, CY, F + 0.75), (CX1, CY, F + 1.80), (CX0, CY, F + 1.80)], (0, -1, 0), 'a51_glass', fit=True)
for x, side in ((CX0, -1), (CX1, 1)):
    case.face([(x, CY, F + 0.75), (x, Y1, F + 0.75), (x, Y1, F + 1.80), (x, CY, F + 1.80)], (side, 0, 0), 'a51_glass', fit=True)
case.make(glass=True)

# ---------------------------------------------------------------------------------------------------------------- outside
# A concrete stoop with two steps before both doors, casings over what is left of the painted doors, and the signs.
o = sets.Set(p, 'outside', (0, 0, 0), -90, 5)
out = sets.Mesh(o)
for y0, y1, top in ((OUT_Y, 14.95, F), (14.95, 15.30, F - 0.23), (15.30, 15.65, F - 0.45)):
    out.box((-6.3, y0, G - 0.05), (-0.2, y1, top), PAINT, (170, 168, 160), 1.5, skip='zy' if y0 > OUT_Y else 'z')
    out.solid((-6.3, y0, G - 0.05), (-0.2, y1, top))
for (a, b), painted in zip(DOORS_X, ((-1.89, -0.79), (-5.64, -4.54))):
    for x0, x1, z0, z1 in ((painted[0], a, F, F + 2.46), (b, painted[1], F, F + 2.46), (a, b, F + 2.07, F + 2.46)):
        out.box((x0, OUT_Y, z0), (x1, OUT_Y + 0.028, z1), PAINT, (200, 204, 200), skip='y')


def board(name, x, z, width, height):
    """A sign on the outer front wall, readable from the quay."""
    out.box((x - width / 2 - 0.03, OUT_Y, z - 0.03), (x + width / 2 + 0.03, OUT_Y + 0.035, z + height + 0.03), PAINT, (52, 52, 56), skip='y')
    texture, u0, v0, u1, v1 = CELLS[name]
    y = OUT_Y + 0.039
    out.face([(x + width / 2, y, z), (x - width / 2, y, z), (x - width / 2, y, z + height), (x + width / 2, y, z + height)], (0, 1, 0),
             texture, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=1.0)


board('club', -3.2, F + 2.60, 3.6, 0.45)
board('knock', -1.34, F + 2.19, 1.20, 0.25)
sign = p.wall_sign([out.part()], (0, 0, 0), name='ar_dockers_stoop')
sign.collision.boxes += out.collision.boxes
p.sets.remove(o.note)

for a, b in DOORS_X:
    p.door('worn', (a - 0.03, 13.885, F), 0, (-95, 95))

# ---------------------------------------------------------------------------------------------------------------- the shed
holes = [((a, OUT_Y - 0.19, F - 0.005), (b, OUT_Y + 0.2, F + 2.07)) for a, b in DOORS_X]
holes += [((a, OUT_Y - 0.19, SILL), (b, OUT_Y + 0.2, HEAD)) for a, b in FRONT]
holes += [((x - 0.2, a, SIDE_SILL), (x + 0.2, b, SIDE_HEAD)) for a, b in SIDE for x in (-OUT_X, OUT_X)]
parts = []
for part in building.parts:
    for low, high in holes:
        part = cut.part(part, low, high)
    parts.append(part)
solid = building.collision
rooms = [((-OUT_X + 0.03, Y0 - 0.02, F - 0.02), (OUT_X - 0.03, OUT_Y - 0.03, H + 0.02)), ((KX0, KY0, F - 0.02), (KX1, Y0, F + 2.55))]
for low, high in rooms + holes:
    solid = cut.collision(solid, low, high)
ours = scene.Thing(building.name, building.archive, building.position, building.rows, parts, solid, building.number, building.quaternion)
p.model(ours, 'ar_dockers_shed')
p.context[p.context.index(building)] = p.building = ours
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (building.number, ours.number, *building.position))

# ---------------------------------------------------------------------------------------------------------------- the zone
corner = lambda x, y, z: p.world((x, y, z))[0]
p.ini = '''[Indoor.DockersClubLS]
; the end of a shed that never had an enex
Box=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
NameText=Dockers' Club
Sky=4
Windows=1
''' % (*corner(X0 - 0.1, KY0 - 0.1, F - 0.4), *corner(X1 + 0.1, Y1 + 0.1, H + 0.2))

p.explain('ar_dockers_shed has', 'the untextured faces under the small roof on the ridge are those of the original shed')

# the radio on the shelf behind the bar
music.add(p, 'radio', (-4.05, Y0 + 0.25, F + 1.6), 'Master Sounds 98.3', hours=(9, 23), volume=0.4, reach=13)

# ---------------------------------------------------------------------------------------------------------------- the people
h = life.Home(p)
for name, x, y, z in (('street', -1.34, 16.3, G), ('stoop', -1.34, 14.5, F), ('inside', -1.34, 13.0, F), ('mid', -1.34, 11.0, F),
                      ('middle', -0.9, 10.0, F), ('cross', -0.9, 7.55, F), ('hooks', -0.8, 5.75, F),
                      ('west', -2.8, 8.3, F), ('dom_w', -5.28, 8.7, F), ('dom_e', -3.52, 8.7, F), ('stools', -3.65, 7.6, F),
                      ('barflap', -1.65, 6.6, F), ('hatchfront', 0.4, 5.7, F), ('kdoor', 2.76, 5.5, F), ('kitchen', 2.76, 3.85, F),
                      ('cooking', 2.05, 3.75, F), ('sinkside', 1.3, 3.3, F), ('serving', 1.3, 4.1, F),
                      ('east', 3.6, 7.55, F), ('window', 4.0, 10.2, F), ('old', 5.75, 10.55, F)):
    h.point(name, x, y, z)
h.link('street', 'stoop', 'inside', 'mid', 'middle', 'cross', 'hooks')
h.link('cross', 'west', 'stools')
h.link('west', 'dom_e')
h.link('west', 'dom_w')
h.link('cross', 'barflap', 'hatchfront', 'kdoor', 'kitchen', 'cooking', 'sinkside')
h.link('cooking', 'serving')
h.link('cross', 'east', 'window', 'old')
SPOTS = (
    ('own_chair', 'old', (6.72, 11.6), (-1, 0), 'at_table'),
    ('hook_wall', 'hooks', (mx, 5.55), (0, -1), 'stand'),
    ('photo', 'mid', (0.0, 12.6), (0, 1), 'look'),
    ('stove', 'cooking', (2.05, 3.55), (0, -1), 'wash'),
    ('sink', 'sinkside', (1.15, 3.25), (-1, 0), 'wash'),
    ('hatch', 'serving', (1.3, 4.3), (0, 1), 'talk'),
    ('dom_west', 'dom_w', (-5.3, 9.7), (1, 0), 'at_table'),
    ('dom_east', 'dom_e', (-3.5, 9.7), (-1, 0), 'at_table'),
    ('stool', 'stools', (-3.65, 7.45), (0, -1), 'talk'),
    ('case', 'inside', (-2.9, 12.7), (-0.6, 0.8), 'look'),
)
for name, point, at, look, action in SPOTS:
    h.spot(name, point, at, look, action, F, up=0.08 if action == 'at_table' else 0.0)
h.link('mid', 'inside')
h.away(-19.0, 18.0, G)
h.away(10.0, 19.0, G)
h.person(95, 'man', {7: 'own_chair', 10: 'hook_wall', 11: 'own_chair', 15: 'photo', 16: 'own_chair', 22: 'out'})      # the oldest member
h.person(53, 'woman', {9: 'stove', 11: 'hatch', 14: 'sink', 16: 'stove', 18: 'hatch', 22: 'out'})                  # the cook
h.person(156, 'man', {13: 'dom_west', 23: 'out'})                                                                  # the dominoes
h.person(210, 'man', {14: 'dom_east', 17: 'stool', 18: 'dom_east', 23: 'out'})

# ---------------------------------------------------------------------------------------------------------------- what must work
p.street = p.world((-1.34, 17.5, G + 0.4))[0]
for a, b in DOORS_X:
    p.opening((a, Y1, F - 0.005), (b, OUT_Y, F + 2.07))
for a, b in FRONT:
    p.opening((a, Y1, SILL), (b, OUT_Y, HEAD))
for a, b in SIDE:
    p.opening((X1, a, SIDE_SILL), (OUT_X, b, SIDE_HEAD), 0)
    p.opening((-OUT_X, a, SIDE_SILL), (X0, b, SIDE_HEAD), 0)
spot = lambda x, y: p.world((x, y, F + 0.1))[0]
p.goals = {'inside the first door': spot(-1.34, 12.9), 'inside the second door': spot(-5.09, 12.8), 'at the bar': spot(-4.1, 7.55),
           'behind the bar': spot(-4.1, 5.5), 'at the hooks': spot(-0.8, 5.6), 'at the hatch': spot(1.3, 5.5), 'in the kitchen': spot(2.3, 3.8),
           'on the dance floor': spot(4.6, 8.0), 'at the old table': spot(4.9, 11.0), 'at the sick board': spot(-6.6, 9.3),
           'at the glass case': spot(-3.7, 12.8), 'at the photograph': spot(0.1, 12.8)}
eye = lambda x, y: p.world((x, y, F + 1.65))[0]
EYES = [eye(*v) for v in ((-1.34, 12.6), (-5.09, 12.6), (-0.9, 7.6), (-4.2, 7.6), (-6.3, 9.3), (4.6, 8.0), (5.2, 10.0), (1.8, 10.2),
                          (-4.5, 5.4), (2.2, 3.8), (6.3, 12.9), (-6.3, 11.4))]

VIEWS = {  # name: (eye, target, field of view)
    'quay': ((-10.5, 21.5, G + 2.4), (-2.0, 13.9, F + 1.2), 60),
    'doors': ((-3.2, 20.0, G + 1.7), (-3.2, 13.9, F + 1.3), 60),
    'entry': ((-1.3, 13.3, F + 1.7), (-1.0, 5.0, F + 1.0), 80),
    'second': ((-5.1, 13.3, F + 1.7), (-3.0, 6.0, F + 1.0), 80),
    'room_east': ((-6.6, 12.6, F + 2.3), (3.5, 6.5, F + 0.6), 80),
    'room_west': ((6.6, 12.8, F + 2.3), (-4.0, 6.5, F + 0.6), 80),
    'bar': ((-2.2, 9.0, F + 1.7), (-4.3, 5.0, F + 1.3), 70),
    'hooks': ((-0.8, 6.9, F + 1.65), (-0.8, 4.7, F + 1.6), 70),
    'moreno': ((-0.9, 5.7, F + 1.6), (HOOKS[MORENO][0], 4.75, F + 1.45), 55),
    'hatch': ((0.2, 7.3, F + 1.65), (1.9, 4.5, F + 1.4), 70),
    'kitchen': ((2.9, 4.45, F + 1.75), (0.6, 2.9, F + 0.9), 80),
    'stage': ((2.4, 9.6, F + 1.7), (5.6, 5.4, F + 1.0), 70),
    'domino': ((-4.4, 11.3, F + 1.9), (-4.4, 9.4, F + 0.7), 65),
    'sick': ((-5.4, 9.3, F + 1.65), (-7.4, 9.3, F + 1.55), 70),
    'case': ((-3.7, 11.9, F + 1.55), (-3.7, 13.7, F + 1.1), 60),
    'photo': ((0.05, 11.9, F + 1.7), (0.05, 13.8, F + 1.6), 60),
    'old': ((3.0, 9.9, F + 1.75), (6.6, 12.4, F + 0.9), 70),
    'stove': ((-4.6, 11.0, F + 1.7), (-7.0, 13.0, F + 0.9), 70),
    'corner': ((-4.6, 7.8, F + 1.7), (-7.2, 5.4, F + 0.6), 70),
}
SEATS = {'domino': (-4.4, 9.7), 'old': (6.1, 11.6), 'long': (1.55, 8.65), 'cards': (1.85, 11.55)}


def shot(name, size=(1600, 1000)):
    e, t, fov = VIEWS[name]
    return scene.picture(p.things(), p.world(e)[0], p.world(t)[0], size, fov, swings=p if name in ('quay', 'doors') else None)


def above(at):
    x, y = at
    return scene.picture(p.things(), p.world((x, y, F + 3.3))[0], p.world((x, y + 0.01, F))[0], (800, 800), 50,
                         cut=p.building.position[2] + F + 2.0)


if __name__ == '__main__':
    if 'pictures' not in sys.argv[1:]:
        problems = sets.clashes(p) + p.check(EYES) + h.check()
        print('\n'.join(problems) or 'every check passed')
    folder = p.save()
    print(folder)
    sheet_ = Image.new('RGB', (1600, 900))
    for i, name in enumerate(('quay', 'room_east', 'room_west', 'hooks')):
        sheet_.paste(shot(name, (800, 450)), ((i % 2) * 800, (i // 2) * 450))
    sheet_.save(os.path.join(folder, 'progress.png'))
    os.makedirs(os.path.join(folder, 'views'), exist_ok=True)
    for name in [a for a in sys.argv[1:] if a in VIEWS] or (VIEWS if 'views' in sys.argv[1:] else ()):
        shot(name).save(os.path.join(folder, 'views', name + '.png'))
    if 'views' in sys.argv[1:]:
        plan = scene.picture(p.things(), p.world((0, 9.3, F + 30))[0], p.world((0, 9.31, F))[0], (1600, 1100), 30,
                             cut=p.building.position[2] + H - 0.2, swings=p)
        plan.save(os.path.join(folder, 'plan.png'))
        seats = Image.new('RGB', (1600, 1600))
        for i, at in enumerate(SEATS.values()):
            seats.paste(above(at), ((i % 2) * 800, (i // 2) * 800))
        seats.save(os.path.join(folder, 'views', 'seats.png'))
