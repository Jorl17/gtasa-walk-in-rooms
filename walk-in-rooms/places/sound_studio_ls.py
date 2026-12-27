"""The Second Foot, a tiny studio on the hill road above Vinewood where two people make the noises for films by hand. It is the upper
floor of the blue building `tcehillhse02`, reached by its outside stair.

In the front, by the big windows, is the waiting corner with posters of films that nobody made. Behind it is the dark stage: a screen
with a silent picture, and the floor before it cut into squares of gravel, sand, boards, tiles, leaves and tin, with a tub of water.
Behind a window sits the engineer with the desk, the tape machines and the tapes. A door in a frame stands on the stage and leads
nowhere. It is furniture and no door of the game.

The small story, for people who look: one tape on the shelf is crossed with red. It is Walt's whistling, who taught them both, and
nobody may record over it. In the shoe rack his pair is still in its own place.

In the frame of the building the front door is at +y and the street at -y. The back of the floor is closed with a wall, and the
windows behind it stay painted: a sound stage has no windows there."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

import col
import cut
import dff
import film
import life
import scene
import sets
import stairs
import txd
from place import Place

p = Place('SoundStudioLS', 'tcehillhse02', (617, -1089), 100640)

GROUND = -8.48                              # the street at the foot of the building
F, C = 3.67, 6.82                           # floor and ceiling of the studio
X0, X1 = -7.80, 5.00                        # the inner faces of the end walls
BACK, Y1 = -3.90, 4.30                      # the wall that closes the back, and the front wall
PART = (1.18, 1.30)                         # the wall between the stage and the front room
CTRL = (1.74, 1.86)                         # the wall between the stage and the control room
NOOK = (2.18, 2.30)                         # the wall between the control room and the corner where they eat
GLASS_Y, GLASS_X = 4.55, 5.10               # where the big windows of the building are
WIN_TOP = 6.59
WIN_W, WIN_E, RECESS = (-7.65, -3.23), (-1.10, 4.34), (-3.23, -1.10)
EAST_WIN = (-2.31, 2.11)
DOOR_Y = 4.56
FRONT_DOOR = (-2.61, -1.72)
STAGE_DOOR = (-0.30, 0.59)
CTRL_DOOR = (-0.20, 0.69)
CTRL_WIN = (-3.25, -0.85, F + 0.95, F + 2.15)
SCREEN_Y, SCREEN_Z, SCREEN_W, SCREEN_H = -1.30, F + 1.75, 3.2, 1.6

# ---- 1. The building: cut out the painted windows and the painted door, and take the room out of its collision.
building = p.building
CUTS = [((WIN_W[0] + 0.01, 4.45, F - 0.01), (WIN_W[1] - 0.01, 4.65, WIN_TOP - 0.01)),
        ((WIN_E[0] + 0.01, 4.45, F - 0.01), (WIN_E[1] - 0.01, 4.65, WIN_TOP - 0.01)),
        ((RECESS[0] - 0.02, 4.25, F - 0.01), (RECESS[1] + 0.02, 4.54, WIN_TOP - 0.01)),
        ((5.04, EAST_WIN[0] + 0.01, F - 0.01), (5.20, EAST_WIN[1] - 0.01, WIN_TOP - 0.01))]
parts = list(building.parts)
for low, high in CUTS:
    parts = [cut.part(q, low, high) for q in parts]
solid = building.collision
for low, high in (((X0 - 0.01, BACK, F - 0.02), (X1, Y1, C + 0.05)),
                  ((WIN_W[0], 4.20, F - 0.02), (WIN_E[1], GLASS_Y + 0.01, WIN_TOP)),
                  ((RECESS[0], 4.20, F - 0.02), (RECESS[1], 4.90, WIN_TOP)),
                  ((4.95, EAST_WIN[0], F - 0.02), (GLASS_X + 0.01, EAST_WIN[1], WIN_TOP))):
    solid = cut.collision(solid, low, high)
# The outside stair begins with a step of 24 cm above its landing. A short slope in the collision, so that people walk up smoothly.
ramp = np.array([(5.4, -10.4, -5.69), (8.0, -10.4, -5.69), (8.0, -9.0, -5.20), (5.4, -9.0, -5.20)])
solid.add_faces(ramp, np.array([(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)]), 4)
p.change_building(parts, solid)


# ---- 2. Textures.
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def game_picture(archive, texture, size):
    return txd.decode(txd.load(archive)[texture]).convert('RGBA').resize(size, Image.LANCZOS)


PAL = {}
_colours = [
    ('wood', (122, 82, 50)), ('darkwood', (70, 46, 30)), ('lightwood', (176, 132, 84)), ('brass', (196, 160, 78)),
    ('steel', (132, 136, 142)), ('black', (26, 24, 26)), ('white', (232, 228, 216)), ('cream', (222, 206, 170)),
    ('red', (160, 36, 32)), ('crimson', (110, 24, 40)), ('blue', (52, 76, 132)), ('navy', (30, 40, 74)),
    ('green', (60, 112, 62)), ('olive', (108, 106, 62)), ('yellow', (214, 172, 58)), ('orange', (192, 108, 44)),
    ('brown', (104, 66, 40)), ('tan', (182, 148, 104)), ('grey', (112, 112, 116)), ('lightgrey', (178, 178, 180)),
    ('silver', (200, 206, 214)), ('leaf', (112, 152, 66)), ('pink', (206, 128, 142)), ('celery', (164, 190, 100)),
    ('husk', (112, 82, 48)), ('copper', (184, 114, 70)), ('lamp', (255, 228, 170)), ('redlamp', (255, 60, 40))]
_sheet = Image.new('RGB', (128, 64))
for i, (name, colour) in enumerate(_colours):
    x, y = i % 8 * 16, i // 8 * 16
    ImageDraw.Draw(_sheet).rectangle((x, y, x + 15, y + 15), fill=colour)
    PAL[name] = ((x + 8) / 128, (y + 8) / 64)
p.texture('ar_sspal', _sheet, plain=True)


def noise(size, base, spread, seed):
    a = np.random.default_rng(seed).integers(-spread, spread + 1, (size // 4, size // 4))
    return Image.fromarray(np.clip(base + a, 0, 255).astype(np.uint8)).resize((size, size), Image.BILINEAR).convert('RGB')


PLASTER = p.texture('ar_ssplaster', noise(128, 232, 6, 3), plain=True)


def acoustic():
    """Squares of cloth-covered felt, turned by turns, as studios had them."""
    im = noise(128, 200, 14, 5)
    d = ImageDraw.Draw(im)
    for i in range(2):
        for j in range(2):
            x, y = i * 64, j * 64
            for k in range(6, 62, 9):
                line = (x + 4, y + k, x + 60, y + k) if (i + j) % 2 else (x + k, y + 4, x + k, y + 60)
                d.line(line, fill=(140, 140, 140), width=4)
            d.rectangle((x, y, x + 63, y + 63), outline=(90, 90, 90), width=2)
    return im


FOAM = p.texture('ar_ssfoam', acoustic(), plain=True)
BOARDS = p.texture('ar_ssboards', like=('jeffers4_lae', 'floorboard256128'))
CARPET = p.texture('ar_sscarpet', like=('estate2', 'carpet5kb'))
BRICK = p.texture('ar_ssbrick', like=('contachou1_lae2', 'brick'))

# The six squares of the floor and the water, on one sheet.
PIT = {}


def pit_sheet():
    im = Image.new('RGB', (1024, 512))
    leaves = game_picture('jeffers4_lae', 'floorboard256128', (256, 256)).point(lambda v: int(v * 0.6))
    leaf = game_picture('gtatreesh', 'oakleaf1', (256, 256)).crop((60, 0, 256, 150)).resize((150, 115))
    rng = random.Random(11)
    for _ in range(60):
        one = leaf.rotate(rng.randint(0, 359), expand=True)
        tint = rng.choice(((1.5, 1.0, 0.5), (1.3, 0.8, 0.4), (1.1, 1.1, 0.6), (1.6, 1.2, 0.5)))
        bands = one.split()
        one = Image.merge('RGBA', [bands[k].point(lambda v, t=tint[k]: min(255, int(v * t))) for k in range(3)] + [bands[3]])
        leaves.paste(one, (rng.randint(-60, 216), rng.randint(-60, 216)), one)
    cells = [('gravel', game_picture('railtunn1_law2', 'ws_traingravel', (256, 256))), ('sand', game_picture('beach_las', 'sandnew_law', (256, 256))),
             ('boards', game_picture('jeffers4_lae', 'floorboard256128', (256, 256))), ('tiles', game_picture('ballys02', 'ws_floortiles4', (256, 256))),
             ('leaves', leaves), ('tin', game_picture('des_boneyard', 'ws_corr_2_plain', (256, 256))),
             ('water', game_picture('rczero_track', 'waterclear256', (256, 256)))]
    for n, (name, picture) in enumerate(cells):
        x, y = n % 4 * 256, n // 4 * 256
        im.paste(picture.convert('RGB'), (x, y))
        PIT[name] = (x, y, x + 256, y + 256)
    return im


p.texture('ar_sspits', pit_sheet(), plain=True)

# The fronts of the machines, from the recording studio of the game.
GEAR = {}
_gear = Image.new('RGB', (512, 512))
for n, t in enumerate(('rec_mix5', 'rec_mix5b', 'reel01', 'speaker04')):
    x, y = n % 2 * 256, n // 2 * 256
    _gear.paste(game_picture('dr_gsstudio', t, (256, 256)).convert('RGB'), (x, y))
    GEAR[t] = (x, y, x + 256, y + 256)
p.texture('ar_ssgear', _gear, plain=True)

# Signs, labels, posters and papers, on one sheet of 1024 x 1024.
SIGN = {}
_signs = Image.new('RGB', (1024, 1024), (40, 32, 28))


def panel(name, box, ground, lines, border=None, lift=0, sheet=_signs):
    """lines: (text, size, font, colour). The text is centred and shrunk until it fits. lift: how many pixels it is above the middle,
    for a font with more space over its letters than under them."""
    x0, y0, x1, y1 = box
    im = Image.new('RGB', (x1 - x0, y1 - y0), ground)
    d = ImageDraw.Draw(im)
    w, h = im.size
    if border:
        d.rectangle((3, 3, w - 4, h - 4), outline=border, width=3)
    sized = []
    for text, size, face, colour in lines:
        f = font(size, face)
        while d.textlength(text, font=f) > w * 0.9:
            size -= 1
            f = font(size, face)
        sized.append((text, f, size, colour))
    total = sum(s * 1.25 for _, _, s, _ in sized)
    y = (h - total) / 2 - lift
    for text, f, size, colour in sized:
        d.text(((w - d.textlength(text, font=f)) / 2, y), text, font=f, fill=colour)
        y += size * 1.25
    sheet.paste(im, (x0, y0))
    SIGN[name] = box


INK, PEN, PAPER, CARD = (40, 32, 30), (30, 42, 112), (232, 226, 208), (214, 190, 144)
# The tape boxes: 4 x 3 of 128.
TAPES = [('RAIN,', 'polite'), ('DOOR,', 'guilty'), ('STEPS,', 'married'), ('THUNDER,', 'far off'), ('WINGS,', 'tired pigeon'), ('KISS', 'no. 4'),
         ('HORSE,', 'uphill'), ('SILENCE,', 'hotel'), ('CROWD,', 'nervous'), ('FIRE,', 'small'), ('GLASS,', 'expensive')]
for i, (a, b) in enumerate(TAPES):
    x, y = i % 4 * 128, i // 4 * 128
    panel('tape%d' % i, (x, y, x + 128, y + 128), CARD, [(a, 30, 'arialbd', INK), (b, 28, 'segoepr', PEN)], border=(110, 88, 60))
panel('walt', (384, 256, 512, 384), CARD, [('WALT', 34, 'arialbd', INK), ('whistling, 1979', 18, 'segoepr', PEN), ('NEVER record', 19, 'segoepr', (170, 24, 24)),
                                            ('over this one', 19, 'segoepr', (170, 24, 24))], border=(170, 24, 24))
# Cards of the shoe rack.
SHOES = ['SHERIFF', 'BRIDE', 'BUTLER', 'VILLAIN', 'NURSE', 'GIANT', 'CHILD', 'SAILOR', 'DETECTIVE', 'DANCER', 'MONSTER', 'WALT']
for i, who in enumerate(SHOES):
    x, y = 512 + i % 3 * 168, i // 3 * 48
    panel('shoe%d' % i, (x, y, x + 168, y + 48), PAPER, [(who, 30, 'arialbd', INK)] if who != 'WALT' else [('Walt\'s.', 15, 'segoepr', PEN), ('Leave them.', 15, 'segoepr', PEN)],
          lift=6 if who == 'WALT' else 0)
panel('celery', (512, 192, 768, 352), (240, 232, 150), [('The celery is', 30, 'segoepr', INK), ('an ACTOR.', 34, 'segoepr', INK), ('Do not eat the actors.', 25, 'segoepr', INK)])
panel('quiet', (768, 192, 1024, 256), (120, 20, 16), [('QUIET - TAPE RUNS', 30, 'arialbd', (255, 224, 210))])
panel('punch', (768, 256, 1024, 320), PAPER, [('BODY FALLS & PUNCHES', 24, 'arialbd', INK)])
panel('cue', (768, 320, 1024, 576), PAPER,
      [('CUE SHEET - REEL 2', 24, 'courbd', INK), ('0.14  boots, gravel', 20, 'cour', INK), ('0.31  gate, rusty', 20, 'cour', INK), ('0.52  three knocks', 20, 'cour', INK),
       ('1.05  she does not', 20, 'cour', INK), ('answer (cloth)', 20, 'cour', INK), ('1.40  rain begins', 20, 'cour', INK)])
# The sheets of the two reels before it hang in the control room, with their own marks.
_cues = Image.new('RGB', (512, 256), PAPER)
panel('cue1', (0, 0, 256, 256), PAPER,
      [('CUE SHEET - REEL 1', 24, 'courbd', INK), ('0.08  clock, cheap', 20, 'cour', INK), ('0.27  shoes, wet', 20, 'cour', INK), ('0.49  stairs, up', 20, 'cour', INK),
       ('1.12  key, wrong one', 20, 'cour', INK), ('1.33  stairs, down', 20, 'cour', INK), ('done - 3 takes', 20, 'segoepr', PEN)], sheet=_cues)
panel('cue3', (256, 0, 512, 256), (238, 230, 190),
      [('CUE SHEET - REEL 3', 24, 'courbd', INK), ('0.05  tea poured', 20, 'cour', INK), ('0.22  cup put down', 20, 'cour', INK), ('0.58  wind, chimney', 20, 'cour', INK),
       ('1.17  lamp blown out', 20, 'cour', INK), ('Wednesday!', 24, 'segoepr', (160, 30, 30))], sheet=_cues)
p.texture('ar_sscues', _cues)
panel('week', (0, 384, 384, 576), (236, 232, 222),
      [('THIS WEEK', 34, 'arialbd', INK), ('Mon - "Lodger", reels 1-3', 25, 'segoepr', PEN), ('Wed - horses (both of them)', 25, 'segoepr', PEN),
       ('Thu - Vinewood Pix, one scream', 25, 'segoepr', PEN), ('Fri - buy celery', 25, 'segoepr', (160, 30, 30))])
panel('name', (0, 576, 768, 672), (30, 44, 66), [('THE SECOND FOOT', 56, 'georgiab', (232, 206, 140)), ('FOOTSTEPS, DOORS & WEATHER FOR MOTION PICTURES', 23, 'georgia', (230, 224, 206))],
      border=(232, 206, 140))
panel('up', (768, 576, 1024, 672), (30, 44, 66), [('THE SECOND FOOT', 26, 'georgiab', (232, 206, 140)), ('sound studio - up the stairs', 19, 'georgia', (230, 224, 206))],
      border=(232, 206, 140))
panel('calendar', (768, 672, 960, 928), (238, 234, 222),
      [('NOVEMBER 1992', 22, 'arialbd', (160, 30, 30)), ('Mo Tu We Th Fr', 19, 'cour', INK), (' 2  3  4  5  6', 19, 'cour', INK), (' 9 10 11 12 13', 19, 'cour', INK),
       ('16 17 18 19 20', 19, 'cour', INK), ('23 24 25 26 27', 19, 'cour', INK), ('30', 19, 'cour', INK)])
panel('news', (512, 352, 768, 544), (214, 210, 198), [('THE LOS SANTOS', 24, 'timesbd', INK), ('TALKIES AT THE SIDE DOOR', 18, 'timesbd', INK)] +
      [('— — — — — — — — — — —', 16, 'times', (90, 90, 90))] * 5)


# ---- 3. The film on the screen, and the posters. Our own pictures: we build a small set and film it with people of the game.
class Mesh:
    """Flat faces with a light of their own on every corner."""

    def __init__(self, light=None):
        self.faces, self.solid, self.light = {}, col.Collision('new', 0), light

    def face(self, points, uvs, texture, colour=(255, 255, 255), glow=False, toward=None):
        q = np.asarray(points, float)
        n = sum(np.cross(q[i], q[(i + 1) % len(q)]) for i in range(len(q)))
        if np.linalg.norm(n) < 1e-9:
            return
        n = n / np.linalg.norm(n)
        uvs = list(uvs)
        if toward is not None and n @ np.asarray(toward, float) < 0:
            q, n, uvs = q[::-1], -n, uvs[::-1]
        shade = 1.0 if n[2] > 0.6 else 0.7 if n[2] < -0.6 else 0.93 if abs(n[1]) > 0.7 else 0.82
        colour = np.asarray(colour, float)
        day, night = [], []
        for corner in q:
            if glow or self.light is None:
                day.append(np.clip(colour * (1 if glow else shade), 0, 255))
                night.append(np.clip(colour * (1 if glow else shade), 0, 255))
            else:
                d, e = self.light(corner + n * 0.12)
                day.append(np.clip(colour * shade * d, 0, 255))
                night.append(np.clip(colour * shade * e, 0, 255))
        self.faces.setdefault(texture, []).append((q, n, uvs, day, night))

    def quad(self, pts, texture, uvs=None, toward=None, colour=(255, 255, 255), glow=False, tile=1.0):
        q = np.asarray(pts, float)
        if uvs is None:
            n = np.cross(q[1] - q[0], q[2] - q[0])
            axis = int(np.argmax(np.abs(n)))
            a, b = [i for i in range(3) if i != axis]
            uvs = [(v[a] / tile, -v[b] / tile) for v in q]
        self.face(q, uvs, texture, colour, glow, toward)

    def plane(self, axis, at, a_span, b_span, facing, texture, tint, tile=1.0, step=0.9, holes=(), solid=True):
        """A wall, floor or ceiling in squares, so that pools of light show on it. a and b: the two other axes. holes: (a0, a1, b0, b1)."""
        a, b = [i for i in range(3) if i != axis]

        def cuts(span, pairs):
            marks = {span[0], span[1]} | {min(max(v, span[0]), span[1]) for pair in pairs for v in pair}
            out = []
            marks = sorted(marks)
            for s, e in zip(marks, marks[1:]):
                out += list(np.linspace(s, e, max(1, int(math.ceil((e - s) / step - 1e-6))) + 1)[:-1])
            return out + [marks[-1]]

        normal = np.zeros(3)
        normal[axis] = facing
        xs, ys = cuts(a_span, [h[:2] for h in holes]), cuts(b_span, [h[2:] for h in holes])
        for s0, s1 in zip(xs, xs[1:]):
            for t0, t1 in zip(ys, ys[1:]):
                if any(h[0] < (s0 + s1) / 2 < h[1] and h[2] < (t0 + t1) / 2 < h[3] for h in holes):
                    continue
                c = np.full((4, 3), at, float)
                c[:, a] = [s0, s1, s1, s0]
                c[:, b] = [t0, t0, t1, t1]
                self.quad(c, texture, toward=normal, colour=tint, tile=tile)
        if solid:  # large faces for the collision
            for s0, s1 in zip(sorted({a_span[0], a_span[1]} | {h[i] for h in holes for i in (0, 1) if a_span[0] < h[i] < a_span[1]}),
                              sorted({a_span[0], a_span[1]} | {h[i] for h in holes for i in (0, 1) if a_span[0] < h[i] < a_span[1]})[1:]):
                marks = sorted({b_span[0], b_span[1]} | {h[i] for h in holes for i in (2, 3) if b_span[0] < h[i] < b_span[1]})
                for t0, t1 in zip(marks, marks[1:]):
                    if any(h[0] < (s0 + s1) / 2 < h[1] and h[2] < (t0 + t1) / 2 < h[3] for h in holes):
                        continue
                    c = np.full((4, 3), at, float)
                    c[:, a] = [s0, s1, s1, s0]
                    c[:, b] = [t0, t0, t1, t1]
                    self.wall_solid(c)

    def wall_solid(self, c):
        self.solid.add_faces(np.asarray(c, float), np.array([(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)]), 4)

    def picture(self, sheet, size, box, corners, toward, glow=False, colour=(255, 255, 255)):
        """A part of a sheet on a face. corners: bottom left, bottom right, top right, top left for who looks at it."""
        x0, y0, x1, y1 = box
        u0, v0, u1, v1 = x0 / size[0], y0 / size[1], x1 / size[0], y1 / size[1]
        uvs = [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]
        q = np.asarray(corners, float)
        n = np.cross(q[1] - q[0], q[3] - q[0])
        assert n @ np.asarray(toward, float) > 0, 'the corners of a picture are not in order'
        self.face(q, uvs, sheet, colour, glow)

    def upright(self, sheet, size, box, centre, facing, width, height, glow=False):
        c, n = np.asarray(centre, float), np.asarray(facing, float) / np.linalg.norm(facing)
        right = np.cross((0, 0, 1), n)
        right /= np.linalg.norm(right)
        up = np.cross(n, right)
        r, u = right * width / 2, up * height / 2
        self.picture(sheet, size, box, [c - r - u, c + r - u, c + r + u, c - r + u], n, glow)

    def sign(self, name, centre, facing, width, height):
        self.upright('ar_sssigns', (1024, 1024), SIGN[name], centre, facing, width, height)

    def box(self, low, high, paint='wood', solid=False, skip='', tile=1.0, tint=(255, 255, 255), glow=False):
        texture = paint if paint.startswith('ar_') else 'ar_sspal'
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
            uvs = None if paint.startswith('ar_') else [PAL[paint]] * 4
            self.quad(c, texture, uvs, toward=n, colour=tint, glow=glow, tile=tile)
        if solid:
            self.block(low, high)

    def block(self, low, high):
        self.solid.boxes.append((*map(float, low), *map(float, high), 0, 0, 187, 0))

    def flat(self, points, paint, toward, glow=False):
        self.face(points, [PAL[paint]] * len(points), 'ar_sspal', (255, 255, 255), glow, toward)

    def lathe(self, at, profile, paint, sides=8, glow=False, caps=''):
        """A round thing. profile: (radius, height) from the bottom up. caps: 'b' closes the bottom, 't' the top."""
        at = np.asarray(at, float)
        a = np.arange(sides + 1) * 2 * math.pi / sides
        ring = lambda r, z, k: at + (r * math.cos(a[k]), r * math.sin(a[k]), z)
        for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
            for k in range(sides):
                pts = [ring(r0, z0, k), ring(r0, z0, k + 1), ring(r1, z1, k + 1), ring(r1, z1, k)]
                mid = sum(pts) / 4
                out = mid - (at + (0, 0, mid[2] - at[2]))
                if abs(z1 - z0) < 1e-6:
                    out = np.array((0, 0, 1.0 if r1 < r0 else -1.0))
                elif z1 < z0:       # a profile that goes down again is the inside of a tub or a shell
                    out = -out
                pts = [q for i, q in enumerate(pts) if np.linalg.norm(q - pts[i - 1]) > 1e-5]
                if len(pts) > 2:
                    self.flat(pts, paint, out, glow)
        for letter, (r, z), n in (('b', profile[0], -1), ('t', profile[-1], 1)):
            if letter in caps:
                self.flat([ring(r, z, k) for k in range(sides)], paint, (0, 0, n), glow)

    def rod(self, start, end, radius, paint, sides=4, end_radius=None, caps=False):
        a, b = np.asarray(start, float), np.asarray(end, float)
        axis = (b - a) / np.linalg.norm(b - a)
        x = np.cross(axis, (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0))
        x /= np.linalg.norm(x)
        y = np.cross(axis, x)
        ring = [x * math.cos(k) + y * math.sin(k) for k in np.arange(sides + 1) * 2 * math.pi / sides]
        far = radius if end_radius is None else end_radius
        for u, v in zip(ring, ring[1:]):
            self.flat([a + u * radius, a + v * radius, b + v * far, b + u * far], paint, u + v)
        if caps:
            self.flat([a + u * radius for u in ring[:-1]], paint, -axis)
            self.flat([b + u * far for u in ring[:-1]], paint, axis)

    def mug(self, at, paint, inside='cream', filled=False):
        """A mug with an inner side and a handle, 9 cm high, empty or with coffee."""
        x, y, z = at
        self.lathe(at, [(0.036, 0), (0.042, 0.095), (0.038, 0.095)], paint, caps='b')
        level = 0.07 if filled else 0.012
        low = 0.032 + 0.006 * (level - 0.012) / 0.083
        self.lathe(at, [(0.038, 0.095), (low, level)], inside)
        self.lathe(at, [(low, level)], 'husk' if filled else inside, caps='t')
        for a, b in (((0.039, 0.078), (0.066, 0.068)), ((0.066, 0.068), (0.062, 0.032)), ((0.062, 0.032), (0.036, 0.022))):
            self.rod((x, y + a[0], z + a[1]), (x, y + b[0], z + b[1]), 0.006, paint)

    def part(self):
        v, t, mat, uv, normal, day, night, materials = [], [], [], [], [], [], [], []
        for texture, group in self.faces.items():
            m = len(materials)
            materials.append(dff.material('', (170, 196, 200, 46)) if texture == 'glass' else dff.material(texture))
            for q, n, uvs, d, e in group:
                base = len(v)
                v += list(q)
                uv += uvs
                normal += [n] * len(q)
                day += [(*c, 255) for c in d]
                night += [(*c, 255) for c in e]
                for k in range(1, len(q) - 1):
                    t.append((base, base + k, base + k + 1))
                    mat.append(m)
        return dff.Part(np.array(v), t, np.array(mat), materials, np.array(uv), np.array(normal), np.array(day, np.uint8), np.array(night, np.uint8))

    def make(self, name, glass=False):
        thing = p.make([self.part()], (0, 0, 0), self.solid, name=name)
        if glass:
            thing.flags = 0x200004
        return thing


def film_set():
    """A night street with a lodging house, only for the camera of the film."""
    m = Mesh()
    m.quad([(-8, -8, 0), (8, -8, 0), (8, 0, 0), (-8, 0, 0)], BOARDS, toward=(0, 0, 1), colour=(130, 130, 130), tile=2.0)
    m.plane(1, 0.0, (-8, 8), (0, 6), -1, BRICK, (200, 200, 200), tile=1.4, step=8, solid=False)
    m.box((0.55, -0.12, 0), (1.65, 0.0, 2.35), 'darkwood')
    m.box((0.66, -0.14, 0), (1.54, -0.1, 2.22), 'wood')
    for z in (0.35, 1.3):
        m.box((0.8, -0.16, z), (1.4, -0.14, z + 0.65), 'brown')
    m.box((1.36, -0.2, 1.05), (1.43, -0.16, 1.12), 'brass')
    m.box((-2.1, -0.08, 1.0), (-0.7, 0.0, 2.2), 'darkwood')
    m.box((-2.0, -0.1, 1.1), (-0.8, -0.08, 2.1), 'lamp', glow=True)
    for x in (-1.4,):
        m.box((x - 0.03, -0.12, 1.1), (x + 0.03, -0.1, 2.1), 'darkwood')
    m.box((-2.0, -0.12, 1.57), (-0.8, -0.1, 1.63), 'darkwood')
    m.rod((2.7, -0.8, 0), (2.7, -0.8, 2.8), 0.05, 'black')
    m.box((2.55, -0.95, 2.8), (2.85, -0.65, 3.1), 'lamp', glow=True)
    thing = scene.Thing('ss_filmset', p.archive, (0, 0, 0), parts=[m.part()], collision=col.Collision('new', 0))
    s = film.Set.__new__(film.Set)
    s.things = [thing]
    return s


STREET = film_set()
MAN, WOMAN = 'omori', 'hfyri'
LAMPS = (film.Lamp((2.7, -1.0, 2.9), (255, 200, 130), reach=2.4, glow=0.1), film.Lamp((-1.4, -0.8, 1.6), (255, 180, 100), reach=1.4))


def still(eye, target, people, seed, size=(512, 256), fov=55):
    things = [film.person(model, at, looks) for model, at, looks in people]
    return STREET.still(eye, target, LAMPS, things, size=size, fov=fov, moon=1.6, seed=seed)


def silver(picture):
    """An old black and white print."""
    return ImageOps.colorize(ImageOps.grayscale(picture), (12, 12, 14), (228, 224, 208), (112, 108, 100)).convert('RGB')


def card(lines):
    """A title card of a silent film."""
    im = Image.new('RGB', (512, 256), (14, 13, 12))
    d = ImageDraw.Draw(im)
    d.rectangle((14, 12, 497, 243), outline=(200, 190, 160), width=3)
    d.rectangle((22, 20, 489, 235), outline=(200, 190, 160), width=1)
    y = 128 - sum(s * 1.3 for _, s, _ in lines) / 2
    for text, size, face in lines:
        f = font(size, face)
        assert d.textlength(text, font=f) < 450, text
        d.text(((512 - d.textlength(text, font=f)) / 2, y), text, font=f, fill=(228, 220, 196))
        y += size * 1.3
    return im


FILM = [(card([('THE LODGER', 52, 'georgiab'), ('AT NUMBER NINE', 40, 'georgiab'), ('a picture in five reels', 22, 'georgiai')]), 6),
        (silver(still((-0.6, -6.2, 1.5), (0.2, 0, 1.3), [(MAN, (-1.6, -2.4, 0), (1.1, -0.5, 0))], 1)), 7),
        (silver(still((-0.2, -4.6, 1.6), (0.7, 0, 1.3), [(MAN, (0.9, -0.75, 0), (1.1, 0, 0))], 2)), 6),
        (card([('"Who walks so late?"', 36, 'georgiai')]), 5),
        (silver(still((1.9, -3.4, 1.6), (0.3, -0.4, 1.3), [(WOMAN, (0.9, -0.6, 0), (1.9, -3.4, 0)), (MAN, (-0.6, -1.4, 0), (0.9, -0.6, 0))], 3)), 8),
        (card([('"Only the rain,', 36, 'georgiai'), ('madam."', 36, 'georgiai')]), 5)]

POSTERS = (('lodger', 'THE LODGER', 'AT NUMBER NINE', (118, 26, 24), (240, 224, 190), [(MAN, (1.1, -0.7, 0), (0.6, -3, 0))], (0.6, -3.6, 1.2), (1.0, 0, 1.3)),
           ('window', 'ONE LAMP', 'STILL BURNING', (30, 62, 78), (240, 206, 120), [(WOMAN, (-1.4, -0.9, 0), (-0.6, -3, 0))], (-0.7, -3.8, 1.3), (-1.4, 0, 1.5)),
           ('steps', 'FOOTSTEPS', 'AFTER MIDNIGHT', (44, 36, 60), (226, 220, 200), [(MAN, (2.2, -1.6, 0), (-2, -1.6, 0))], (0.6, -5.4, 2.4), (1.4, -0.6, 0.8)),
           ('gentle', 'THE GENTLE', 'THUNDERCLAP', (164, 112, 36), (40, 26, 18), [(WOMAN, (0.2, -1.2, 0), (0.2, -3, 0)), (MAN, (-0.5, -1.0, 0), (0.2, -1.2, 0))],
            (0.0, -3.9, 1.0), (-0.1, -0.8, 1.35)))
for i, (name, a, b, ground, ink, people, eye, target) in enumerate(POSTERS):
    x, y = i * 192, 672
    sheet = Image.new('RGB', (192, 288), ground)
    art = still(eye, target, people, 4 + i, size=(176, 200), fov=50)
    sheet.paste(ImageOps.colorize(ImageOps.grayscale(art).point(lambda v: min(255, int(v * 1.25))), tuple(c // 4 for c in ground), ink if sum(ink) > 300 else (250, 214, 140)), (8, 8))
    d = ImageDraw.Draw(sheet)
    for text, size, at in ((a, 27, 214), (b, 22, 246), ('a Vinewood picture', 13, 270)):
        f = font(size, 'georgiab')
        while d.textlength(text, font=f) > 176:
            size -= 1
            f = font(size, 'georgiab')
        d.text(((192 - d.textlength(text, font=f)) / 2, at), text, font=f, fill=ink)
    _signs.paste(sheet, (x, y))
    SIGN[name] = (x, y, x + 192, y + 288)
p.texture('ar_sssigns', _signs)


# ---- 4. The light: daylight in the front, a few lamps in the dark.
def pool(q, at, radius):
    return max(0.0, 1 - math.dist(q[:2], at) / radius)


def front_light(q):
    day = 0.60 + 0.30 * min(1, max(0, (q[1] - 1.3) / 3.0))
    night = 0.42 + 0.35 * max(pool(q, (-5.8, 2.6), 2.6), pool(q, (-1.6, 2.6), 2.6), pool(q, (3.4, 3.3), 2.2))
    return np.array((day, day, day * 0.97)), np.array((night, night * 0.94, night * 0.80))


def control_light(q):
    day = 0.34 + 0.34 * min(1, max(0, (q[0] - 1.9) / 3.0)) + 0.3 * pool(q, (2.4, -2.0), 1.7)
    night = 0.24 + 0.55 * pool(q, (2.4, -2.0), 2.2) + 0.25 * pool(q, (3.8, 1.2), 2.0)
    return np.array((day, day * 0.95, day * 0.86)), np.array((night, night * 0.88, night * 0.72))


def stage_light(q):
    warm = 0.62 * max(pool(q, (-4.9, -1.3), 2.8), 0.9 * pool(q, (-2.7, 0.3), 2.2), 0.9 * pool(q, (-3.0, -3.2), 2.2), 0.7 * pool(q, (0.4, -1.8), 2.2))
    cool = 0.40 * pool(q, (-7.4, SCREEN_Y), 2.6)
    base = 0.24
    rgb = np.array((base + warm + cool * 0.8, base + warm * 0.9 + cool * 0.9, base + warm * 0.74 + cool * 1.1))
    return rgb, rgb * 0.94


def light(q):
    x, y = q[0], q[1]
    if y > PART[1] - 0.01 and (x < CTRL[1] or y > NOOK[1] - 0.01):
        return front_light(q)
    return control_light(q) if x > CTRL[0] + 0.01 else stage_light(q)


shell, front, stage, control, pits, panes = (Mesh(light) for _ in range(6))

# ---- 5. The shell.
# Floors: boards in the front room, carpet on the stage and in the control room.
shell.plane(2, F, (X0, CTRL[1]), (PART[1] - 0.06, Y1), 1, BOARDS, (240, 224, 200), tile=2.0)
shell.plane(2, F, (CTRL[1], X1), (NOOK[1] - 0.06, Y1), 1, BOARDS, (240, 224, 200), tile=2.0)
shell.plane(2, F, (X0, CTRL[0] + 0.06), (BACK, PART[1] - 0.06), 1, CARPET, (200, 190, 185), tile=1.6)
shell.plane(2, F, (CTRL[0] + 0.06, X1), (BACK, NOOK[1] - 0.06), 1, CARPET, (255, 236, 220), tile=1.6)
# The floor of the window bays and of the doorway, out to the glass.
shell.plane(2, F, (WIN_W[0], WIN_E[1]), (Y1, GLASS_Y + 0.02), 1, BOARDS, (200, 182, 160), tile=2.0, step=3)
shell.plane(2, F, (X1, GLASS_X + 0.02), EAST_WIN, 1, BOARDS, (200, 182, 160), tile=2.0, step=3, solid=True)
shell.plane(2, C, (X0, CTRL[0] + 0.06), (BACK, PART[1] + 0.02), -1, FOAM, (130, 126, 132), tile=1.2)
shell.plane(2, C, (CTRL[0] + 0.06, X1), (BACK, NOOK[1] + 0.02), -1, PLASTER, (226, 218, 200), tile=2.4, step=1.2)
shell.plane(2, C, (X0, CTRL[0] + 0.06), (PART[1] + 0.02, Y1), -1, PLASTER, (232, 226, 210), tile=2.4, step=1.2)
shell.plane(2, C, (CTRL[0] + 0.06, X1), (NOOK[1] + 0.02, Y1), -1, PLASTER, (232, 226, 210), tile=2.4, step=1.2)

FRONT_PAINT, STAGE_PAINT, CTRL_PAINT = (206, 196, 164), (112, 98, 118), (190, 150, 122)
# West wall: front room and stage.
shell.plane(0, X0, (PART[1], Y1), (F, C), 1, PLASTER, FRONT_PAINT, tile=2.4)
shell.plane(0, X0, (BACK, PART[0]), (F, C), 1, FOAM, STAGE_PAINT, tile=1.2)
# Back wall.
shell.plane(1, BACK, (X0, CTRL[0]), (F, C), 1, FOAM, STAGE_PAINT, tile=1.2)
shell.plane(1, BACK, (CTRL[1], X1), (F, C), 1, PLASTER, CTRL_PAINT, tile=2.4)
# The front wall around the windows and the door.
shell.plane(1, Y1, (X0, X1), (F, C), -1, PLASTER, FRONT_PAINT, tile=2.4, holes=[(WIN_W[0], WIN_E[1], F - 1, WIN_TOP - 0.012)])
# East wall: the control room with its window, and the eating corner.
shell.plane(0, X1, (BACK, NOOK[0]), (F, C), -1, PLASTER, CTRL_PAINT, tile=2.4, holes=[(*EAST_WIN, F - 1, WIN_TOP - 0.012)])
shell.plane(0, X1, (NOOK[1], Y1), (F, C), -1, PLASTER, FRONT_PAINT, tile=2.4)
# The wall between the stage and the front room, with the door of the stage.
HOLE_STAGE = [(*STAGE_DOOR, F - 1, F + 2.07)]
shell.plane(1, PART[0], (X0, CTRL[0]), (F, C), -1, FOAM, STAGE_PAINT, tile=1.2, holes=HOLE_STAGE)
shell.plane(1, PART[1], (X0, CTRL[0]), (F, C), 1, PLASTER, FRONT_PAINT, tile=2.4, holes=HOLE_STAGE)
# The wall of the control room, with its door and its window onto the stage.
HOLE_CTRL = [(*CTRL_DOOR, F - 1, F + 2.07), CTRL_WIN]
shell.plane(0, CTRL[0], (BACK, PART[0]), (F, C), -1, FOAM, STAGE_PAINT, tile=1.2, holes=HOLE_CTRL)
shell.plane(0, CTRL[1], (BACK, NOOK[0]), (F, C), 1, PLASTER, CTRL_PAINT, tile=2.4, holes=HOLE_CTRL)
shell.plane(0, CTRL[0], (PART[0], PART[1]), (F, C), -1, PLASTER, FRONT_PAINT, tile=2.4)
shell.plane(0, CTRL[0], (PART[1], NOOK[1]), (F, C), -1, PLASTER, FRONT_PAINT, tile=2.4)
shell.plane(0, CTRL[1], (NOOK[0], NOOK[1]), (F, C), 1, PLASTER, FRONT_PAINT, tile=2.4)
shell.plane(1, NOOK[0], (CTRL[1], X1), (F, C), -1, PLASTER, CTRL_PAINT, tile=2.4)
shell.plane(1, NOOK[1], (CTRL[0], X1), (F, C), 1, PLASTER, FRONT_PAINT, tile=2.4)


def reveal(mesh, axis, hole, near, far, paint='darkwood'):
    """The four sides of an opening through a wall: hole is (from, to, z from, z to) along the other axis."""
    s0, s1, z0, z1 = hole
    side = 1 - axis
    for s, n in ((s0, 1), (s1, -1)):
        c = np.zeros((4, 3))
        c[:, axis] = [near, far, far, near]
        c[:, side] = s
        c[:, 2] = [z0, z0, z1, z1]
        normal = np.zeros(3)
        normal[side] = n
        mesh.flat(c, paint, normal)
        mesh.wall_solid(c)
    for z, n in ((z0, 1), (z1, -1)):
        if z < F + 0.05:
            continue
        c = np.zeros((4, 3))
        c[:, axis] = [near, near, far, far]
        c[:, side] = [s0, s1, s1, s0]
        c[:, 2] = z
        mesh.flat(c, paint, (0, 0, n))
        mesh.wall_solid(c)


reveal(shell, 1, (*STAGE_DOOR, F, F + 2.07), PART[0], PART[1])
reveal(shell, 0, (*CTRL_DOOR, F, F + 2.07), CTRL[0], CTRL[1])
reveal(shell, 0, CTRL_WIN, CTRL[0], CTRL[1])
reveal(shell, 1, (WIN_W[0], WIN_E[1], F, WIN_TOP - 0.012), Y1, GLASS_Y + 0.02, 'cream')
reveal(shell, 0, (*EAST_WIN, F, WIN_TOP - 0.012), X1, GLASS_X + 0.02, 'cream')


def pane(axis, at, span, z0, z1, step=0.62, frame='white', t=0.022):
    """A window of small panes in a steel frame, as the building had painted."""
    side = 1 - axis
    c = np.full((4, 3), at, float)
    c[:, side] = [span[0], span[1], span[1], span[0]]
    c[:, 2] = [z0, z0, z1, z1]
    n = np.zeros(3)
    n[axis] = 1
    panes.quad(c, 'glass', [(0, 0)] * 4, toward=n)
    shell.wall_solid(c)

    def bar(s0, s1, b0, b1, d=0.025):
        low, high = [0, 0, b0], [0, 0, b1]
        low[axis], high[axis] = at - d, at + d
        low[side], high[side] = s0, s1
        shell.box(low, high, frame)

    count = max(1, round((span[1] - span[0]) / step))
    for i, s in enumerate(np.linspace(span[0], span[1], count + 1)):
        w = 0.035 if i in (0, count) else t / 2 + 0.004
        s = min(max(s, span[0] + w), span[1] - w)
        bar(s - w, s + w, z0, z1)
    rows = max(1, round((z1 - z0) / step))
    for i, z in enumerate(np.linspace(z0, z1, rows + 1)):
        w = 0.035 if i in (0, rows) else t / 2 + 0.004
        z = min(max(z, z0 + w), z1 - w)
        bar(span[0], span[1], z - w, z + w, 0.02)


SILL = F + 0.16                             # a low board under the big windows
shell.box((WIN_W[0], GLASS_Y - 0.1, F - 0.04), (WIN_W[1], GLASS_Y + 0.045, SILL), 'darkwood', solid=True)
shell.box((WIN_E[0], GLASS_Y - 0.1, F - 0.04), (WIN_E[1], GLASS_Y + 0.045, SILL), 'darkwood', solid=True)
shell.box((GLASS_X - 0.1, EAST_WIN[0], F - 0.04), (GLASS_X + 0.045, EAST_WIN[1], SILL), 'darkwood', solid=True)
for span in ((RECESS[0], FRONT_DOOR[0] - 0.01), (FRONT_DOOR[1] + 0.01, RECESS[1])):      # the same board beside the door
    shell.box((span[0], DOOR_Y - 0.045, F - 0.04), (span[1], DOOR_Y + 0.045, SILL), 'white', solid=True)
pane(1, GLASS_Y, (WIN_W[0], WIN_W[1]), F, WIN_TOP)
pane(1, GLASS_Y, (WIN_E[0], WIN_E[1]), F, WIN_TOP)
pane(0, GLASS_X, EAST_WIN, F, WIN_TOP)
pane(0, (CTRL[0] + CTRL[1]) / 2, CTRL_WIN[:2], CTRL_WIN[2], CTRL_WIN[3], step=2.4, frame='darkwood')
# The doorway: glass beside the door and above it, in one line with the windows.
pane(1, DOOR_Y, (RECESS[0], FRONT_DOOR[0] - 0.01), F, F + 2.14, step=0.7)
pane(1, DOOR_Y, (FRONT_DOOR[1] + 0.01, RECESS[1]), F, F + 2.14, step=0.7)
pane(1, DOOR_Y, RECESS, F + 2.14, WIN_TOP)
shell.box((RECESS[0], DOOR_Y - 0.03, F + 2.11), (RECESS[1], DOOR_Y + 0.03, F + 2.17), 'white')

p.door('shop_narrow', (FRONT_DOOR[0] - 0.03, DOOR_Y, F), 0)
p.door('dark', (STAGE_DOOR[0] - 0.03, (PART[0] + PART[1]) / 2, F), 0)
p.door('dark', ((CTRL[0] + CTRL[1]) / 2, CTRL_DOOR[0] - 0.03, F), 90)

# Door frames of wood around the two inner doors.
for axis, faces, hole in ((1, (PART[0] - 0.018, PART[1] + 0.018), STAGE_DOOR), (0, (CTRL[0] - 0.018, CTRL[1] + 0.018), CTRL_DOOR)):
    for at in faces:
        for s0, s1, z0, z1 in ((hole[0] - 0.08, hole[0], F, F + 2.15), (hole[1], hole[1] + 0.08, F, F + 2.15), (hole[0], hole[1], F + 2.07, F + 2.15)):
            low, high = [0, 0, z0], [0, 0, z1]
            low[axis], high[axis] = at - 0.014, at + 0.014
            low[1 - axis], high[1 - axis] = s0, s1
            shell.box(low, high, 'darkwood')
# Skirting in the front room.
shell.box((X0, PART[1], F), (STAGE_DOOR[0] - 0.08, PART[1] + 0.018, F + 0.09), 'darkwood')
shell.box((X0, PART[1], F), (X0 + 0.018, Y1, F + 0.09), 'darkwood')
shell.box((X1 - 0.018, NOOK[1], F), (X1, Y1, F + 0.09), 'darkwood')


def lamp(mesh, at, drop=0.45, shade='green', radius=0.2):
    x, y = at
    mesh.rod((x, y, C), (x, y, C - drop), 0.008, 'black', sides=3)
    mesh.lathe((x, y, C - drop - 0.14), [(radius, 0), (radius * 0.35, 0.14)], shade, sides=8)
    mesh.flat([(x + radius * math.cos(k * math.pi / 4), y + radius * math.sin(k * math.pi / 4), C - drop - 0.139) for k in range(8)],
              'lamp', (0, 0, -1), glow=True)


for at in ((-5.8, 2.7), (-1.6, 2.6), (3.3, 3.3)):
    lamp(front, at, 0.4, 'cream', 0.24)
for at in ((-4.9, -1.3), (-2.7, 0.2), (-3.0, -3.1), (0.4, -1.8)):
    lamp(stage, at, 0.55, 'black', 0.2)
lamp(control, (3.4, -0.6), 0.45, 'orange', 0.2)

# ---- 6. The stage.
# The screen: a black border on the west wall. The picture itself is a model of its own.
sy0, sy1 = SCREEN_Y - SCREEN_W / 2, SCREEN_Y + SCREEN_W / 2
sz0, sz1 = SCREEN_Z - SCREEN_H / 2, SCREEN_Z + SCREEN_H / 2
for y0, y1, z0, z1 in ((sy0 - 0.1, sy1 + 0.1, sz0 - 0.1, sz0), (sy0 - 0.1, sy1 + 0.1, sz1, sz1 + 0.1), (sy0 - 0.1, sy0, sz0, sz1), (sy1, sy1 + 0.1, sz0, sz1)):
    stage.box((X0, y0, z0), (X0 + 0.05, y1, z1), 'black')
stage.box((X0, sy0 - 0.1, sz0 - 0.18), (X0 + 0.09, sy1 + 0.1, sz0 - 0.1), 'darkwood')

# The squares of the floor, each in a frame of battens.
SQUARES = [('gravel', -6.05, -2.75), ('sand', -5.05, -2.75), ('boards', -6.05, -1.75), ('tiles', -5.05, -1.75), ('leaves', -6.05, -0.75), ('tin', -5.05, -0.75)]
SIDE, TOP = 0.95, 0.06
for name, x, y in SQUARES:
    for x0, y0, x1, y1 in ((x, y, x + SIDE, y + 0.04), (x, y + SIDE - 0.04, x + SIDE, y + SIDE), (x, y + 0.04, x + 0.04, y + SIDE - 0.04),
                           (x + SIDE - 0.04, y + 0.04, x + SIDE, y + SIDE - 0.04)):
        pits.box((x0, y0, F), (x1, y1, F + TOP), 'lightwood', skip='z')
    z = F + (0.04 if name not in ('boards', 'tiles') else 0.052)
    pits.picture('ar_sspits', (1024, 512), PIT[name], [(x + 0.04, y + 0.04, z), (x + SIDE - 0.04, y + 0.04, z), (x + SIDE - 0.04, y + SIDE - 0.04, z),
                                                       (x + 0.04, y + SIDE - 0.04, z)], (0, 0, 1))
    pits.block((x, y, F), (x + SIDE, y + SIDE, F + TOP))
rng = random.Random(3)
for _ in range(26):  # loose stones and leaves, also beside their square
    x, y = -6.05 + rng.uniform(0.1, 0.85), -2.75 + rng.uniform(0.1, 0.85)
    r = rng.uniform(0.012, 0.03)
    pits.lathe((x, y, F + 0.035), [(r, 0), (r * 0.5, r)], rng.choice(('grey', 'lightgrey', 'tan')), sides=4, caps='t')
for _ in range(16):
    x, y = -6.05 + rng.uniform(0.05, 1.2), -0.75 + rng.uniform(0.05, 0.9)
    a, r = rng.uniform(0, 6.28), rng.uniform(0.04, 0.065)
    z = F + rng.uniform(0.064, 0.078)
    pts = [(x + r * math.cos(a), y + r * math.sin(a), z), (x + r * 0.5 * math.cos(a + 1.57), y + r * 0.5 * math.sin(a + 1.57), z + 0.01),
           (x - r * math.cos(a), y - r * math.sin(a), z), (x + r * 0.5 * math.cos(a - 1.57), y + r * 0.5 * math.sin(a - 1.57), z + 0.01)]
    pits.flat(pts, rng.choice(('orange', 'brown', 'yellow', 'olive')), (0, 0, 1))
# The tub of water.
TUB = (-5.55, 0.68)
pits.lathe((*TUB, F), [(0.31, 0), (0.38, 0.40), (0.40, 0.42), (0.34, 0.42), (0.33, 0.32)], 'steel', sides=10)
for z in (0.06, 0.34):
    pits.lathe((*TUB, F + z), [(0.325 + z * 0.17, 0), (0.33 + z * 0.17, 0.03)], 'grey', sides=10)
ring = [(TUB[0] + 0.335 * math.cos(k * math.pi / 5), TUB[1] + 0.335 * math.sin(k * math.pi / 5), F + 0.36) for k in range(10)]
x0, y0, x1, y1 = PIT['water']
pits.face(ring, [((x0 + x1) / 2 / 1024 + (q[0] - TUB[0]) / 0.7 * 0.24, (y0 + y1) / 2 / 512 - (q[1] - TUB[1]) / 0.7 * 0.48) for q in ring], 'ar_sspits', toward=(0, 0, 1))
pits.block((TUB[0] - 0.33, TUB[1] - 0.33, F), (TUB[0] + 0.33, TUB[1] + 0.33, F + 0.42))

# Two microphones low over the squares.
for x, y, to in ((-6.42, -2.45, (-5.75, -2.1)), (-6.42, -0.15, (-5.75, -0.55))):
    for k in range(3):
        a = k * 2.09 + 0.5
        stage.rod((x, y, F + 0.12), (x + 0.2 * math.cos(a), y + 0.2 * math.sin(a), F + 0.02), 0.012, 'black')
    stage.rod((x, y, F + 0.1), (x, y, F + 1.0), 0.014, 'steel')
    stage.rod((x, y, F + 1.0), (to[0], to[1], F + 0.55), 0.01, 'black')
    stage.rod((to[0], to[1], F + 0.55), (to[0] + 0.09, to[1] + (to[1] - y) * 0.12, F + 0.5), 0.035, 'silver', sides=6, caps=True)
    stage.block((x - 0.08, y - 0.08, F), (x + 0.08, y + 0.08, F + 1.0))
    for k in range(1, 4):       # the arm that reaches out over the square
        px, py = x + (to[0] - x) * k / 3, y + (to[1] - y) * k / 3
        stage.block((px - 0.08, py - 0.08, F + 0.45), (px + 0.08, py + 0.08, F + 1.02 - 0.15 * k))


# Shoes. toe: the direction of the toe, 1 to +x.
def shoe(mesh, x, y, z, toe, size, paint, kind='shoe', sole='black'):
    L, W = 0.27 * size, 0.1 * size
    at = lambda a: x + toe * (a - 0.5) * L

    def block(a0, a1, z0, z1, paint_, w=W):
        mesh.box((min(at(a0), at(a1)), y - w / 2, z + z0 * size), (max(at(a0), at(a1)), y + w / 2, z + z1 * size), paint_)

    heel = 0.05 if kind == 'heel' else 0.025
    block(0.0, 0.22 if kind == 'heel' else 0.3, 0.0, heel, sole)
    block(0.22 if kind == 'heel' else 0.3, 1.0, 0.0 if kind != 'heel' else 0.01, 0.022 if kind != 'heel' else 0.025, sole)
    block(0.0, 0.38, heel, heel + (0.035 if kind == 'heel' else 0.06), paint, W * 0.96)
    top = heel + (0.035 if kind == 'heel' else 0.06)
    if kind == 'boot':
        block(0.02, 0.36, top, top + 0.17, paint, W * 0.88)
    xs = [(at(0.38), 0.065 if kind != 'heel' else 0.045), (at(0.75), 0.048 if kind != 'heel' else 0.035), (at(0.97), 0.028 if kind != 'heel' else 0.024)]
    base = 0.022 if kind != 'heel' else 0.025
    for (a, h0), (b, h1) in zip(xs, xs[1:]):  # the slope of the front
        lo0, lo1 = z + base * size, z + base * size
        hi0, hi1 = z + (base + h0 - 0.01) * size, z + (base + h1 - 0.01) * size
        for s in (-1, 1):
            mesh.flat([(a, y + s * W * 0.46, lo0), (b, y + s * W * 0.4, lo1), (b, y + s * W * 0.4, hi1), (a, y + s * W * 0.46, hi0)], paint, (0, s, 0))
        mesh.flat([(a, y - W * 0.46, hi0), (b, y - W * 0.4, hi1), (b, y + W * 0.4, hi1), (a, y + W * 0.46, hi0)], paint, (0, 0, 1))
    b, h = xs[-1]
    mesh.flat([(b, y - W * 0.4, z + base * size), (b, y + W * 0.4, z + base * size), (b, y + W * 0.4, z + (base + h - 0.01) * size),
               (b, y - W * 0.4, z + (base + h - 0.01) * size)], paint, (toe, 0, 0))


# The rack of shoes on the wall of the front room, four wide and three high.
RACK = (-4.30, -1.18, PART[0] - 0.36, PART[0])
rx0, rx1, ry0, ry1 = RACK
for x in np.linspace(rx0, rx1, 5):
    stage.box((x - 0.018, ry0, F), (x + 0.018, ry1, F + 1.78), 'wood')
for z in (0.12, 0.67, 1.22, 1.76):
    stage.box((rx0, ry0, F + z - 0.025), (rx1, ry1, F + z), 'wood')
stage.block((rx0, ry0, F), (rx1, ry1, F + 1.78))
PAIRS = [('brown', 'boot', 1.1), ('white', 'heel', 0.9), ('black', 'shoe', 1.0), ('black', 'boot', 1.15), ('white', 'shoe', 0.9), ('brown', 'boot', 1.3),
         ('red', 'shoe', 0.65), ('navy', 'boot', 1.05), ('tan', 'shoe', 1.05), ('pink', 'heel', 0.82), ('green', 'boot', 1.3), ('copper', 'shoe', 1.0)]
for n, (paint, kind, size) in enumerate(PAIRS):
    column, row = n % 4, 2 - n // 4
    cx = rx0 + (column + 0.5) * (rx1 - rx0) / 4
    z = F + (0.12, 0.67, 1.22)[row]
    for k, dx in enumerate((-0.17, 0.17)):
        shoe(stage, cx + dx, ry0 + 0.1 + 0.03 * k, z, -1, size, paint, kind)
    stage.sign('shoe%d' % n, (cx, ry0 - 0.004, z - 0.043 if row else z - 0.06), (0, -1, 0), 0.34, 0.09)
for x, paint in ((-3.9, 'brown'), (-3.55, 'black')):  # a pair that was not put back
    shoe(stage, x, ry0 - 0.16, F, 1, 1.0, paint, 'shoe')

# The locks and bells on the back wall.
stage.box((-6.0, BACK, F + 0.95), (-4.4, BACK + 0.04, F + 2.05), 'lightwood')
face = BACK + 0.04
for i, x in enumerate((-5.8, -5.45, -5.1, -4.75)):  # bolts and latches
    z = F + 1.78 + 0.06 * (i % 2)
    stage.box((x - 0.11, face, z - 0.03), (x + 0.11, face + 0.02, z + 0.03), 'steel')
    stage.rod((x - 0.14 + 0.05 * i, face + 0.035, z), (x + 0.06 + 0.05 * i, face + 0.035, z), 0.014, 'brass' if i % 2 else 'silver')
for i, x in enumerate((-5.8, -5.5, -5.2, -4.9, -4.6)):  # padlocks on hooks
    z, s = F + 1.45, 0.8 + 0.12 * (i % 3)
    stage.box((x - 0.05 * s, face, z - 0.09 * s), (x + 0.05 * s, face + 0.035, z), 'brass' if i % 2 else 'steel')
    for dx in (-0.03 * s, 0.03 * s):
        stage.rod((x + dx, face + 0.018, z), (x + dx, face + 0.018, z + 0.06 * s), 0.008, 'silver')
    stage.rod((x - 0.03 * s, face + 0.018, z + 0.06 * s), (x + 0.03 * s, face + 0.018, z + 0.06 * s), 0.008, 'silver')
for i, (x, r) in enumerate(((-5.75, 0.09), (-5.4, 0.07), (-5.1, 0.055), (-4.82, 0.045), (-4.58, 0.035))):  # bells in a row, large to small
    z = F + 1.1
    stage.rod((x, face, z + r * 1.6 + 0.04), (x, face + 0.1, z + r * 1.6 + 0.04), 0.008, 'black')
    stage.lathe((x, face + 0.1, z), [(r, 0), (r * 0.72, r * 0.5), (r * 0.55, r * 1.3), (r * 0.15, r * 1.6)], 'brass', sides=8, caps='t')
    stage.rod((x, face + 0.1, z + r * 1.6), (x, face + 0.1, z + r * 1.6 + 0.045), 0.006, 'black', sides=3)
stage.box((-6.0, BACK, F + 0.52), (-4.4, BACK + 0.34, F + 0.57), 'wood')
for x in (-5.95, -4.45):
    stage.box((x - 0.025, BACK + 0.28, F), (x + 0.025, BACK + 0.33, F + 0.52), 'darkwood')
for i, x in enumerate((-5.75, -5.3, -4.8)):  # a bicycle bell, a chain, a hand bell
    if i == 1:
        for k in range(9):
            stage.lathe((x - 0.16 + 0.04 * k, BACK + 0.18 + 0.03 * math.sin(k * 1.9), F + 0.57), [(0.028, 0), (0.028, 0.014)], 'steel', sides=6)
    else:
        stage.lathe((x, BACK + 0.18, F + 0.57), [(0.07, 0), (0.055, 0.03), (0.025, 0.1)], 'silver' if i == 0 else 'brass', sides=8, caps='t')
        stage.rod((x, BACK + 0.18, F + 0.66), (x, BACK + 0.18, F + 0.76), 0.014, 'darkwood')
stage.block((-6.0, BACK, F), (-4.4, BACK + 0.34, F + 0.57))

# The sheet for thunder, hung in a frame.
for x in (-7.62, -6.32):
    stage.rod((x, BACK + 0.2, F), (x, BACK + 0.2, F + 2.6), 0.035, 'darkwood')
    stage.box((x - 0.05, BACK + 0.02, F), (x + 0.05, BACK + 0.42, F + 0.05), 'darkwood')
stage.rod((-7.62, BACK + 0.2, F + 2.58), (-6.32, BACK + 0.2, F + 2.58), 0.035, 'darkwood')
for x in (-7.45, -6.49):
    stage.rod((x, BACK + 0.2, F + 2.58), (x, BACK + 0.2, F + 2.34), 0.006, 'black', sides=3)
for k in range(8):
    x0, x1 = -7.5 + k * 0.135, -7.5 + (k + 1) * 0.135
    d0, d1 = 0.2 + 0.035 * math.sin(k * 1.7), 0.2 + 0.035 * math.sin((k + 1) * 1.7)
    paint = 'silver' if k % 2 else 'lightgrey'
    stage.flat([(x0, BACK + d0, F + 0.45), (x1, BACK + d1, F + 0.45), (x1, BACK + d1, F + 2.34), (x0, BACK + d0, F + 2.34)], paint, (0, 1, 0))
stage.block((-7.66, BACK, F), (-6.28, BACK + 0.42, F + 2.6))

# The table of the kitchen noises: celery, a board, a knife and coconut shells.
TABLE = (-3.75, -2.35, BACK + 0.02, BACK + 0.66)
tx0, tx1, ty0, ty1 = TABLE
top = F + 0.80
stage.box((tx0, ty0, top - 0.05), (tx1, ty1, top), 'lightwood')
for x in (tx0 + 0.05, tx1 - 0.05):
    for y in (ty0 + 0.05, ty1 - 0.05):
        stage.box((x - 0.03, y - 0.03, F), (x + 0.03, y + 0.03, top - 0.05), 'darkwood')
stage.block((tx0, ty0, F), (tx1, ty1, top))
stage.box((-3.55, ty0 + 0.16, top), (-3.05, ty1 - 0.06, top + 0.025), 'wood')
for k in range(5):  # a bunch of celery
    y = ty0 + 0.27 + 0.045 * k
    stage.rod((-3.5, y, top + 0.05), (-3.18, y + 0.012 * (k - 2), top + 0.06), 0.018, 'celery', sides=5, caps=True)
    stage.lathe((-3.14, y + 0.02 * (k - 2), top + 0.035), [(0.02, 0), (0.05, 0.035), (0.01, 0.07)], 'leaf', sides=5)
stage.box((-3.44, ty0 + 0.17, top + 0.03), (-3.24, ty0 + 0.2, top + 0.035), 'silver')
stage.box((-3.24, ty0 + 0.17, top + 0.025), (-3.13, ty0 + 0.2, top + 0.045), 'black')
for x, y, up in ((-2.85, ty1 - 0.14, True), (-2.63, ty1 - 0.17, True), (-2.75, ty0 + 0.17, False), (-2.52, ty0 + 0.24, False)):  # coconut halves
    if up:  # the hollow side up
        stage.lathe((x, y, top), [(0.035, 0), (0.07, 0.025), (0.085, 0.075)], 'husk', sides=8, caps='b')
        stage.lathe((x, y, top), [(0.085, 0.075), (0.073, 0.075), (0.06, 0.035), (0.02, 0.02)], 'white', sides=8, caps='t')
    else:
        stage.lathe((x, y, top), [(0.085, 0), (0.07, 0.05), (0.035, 0.078)], 'husk', sides=8, caps='t')
stage.sign('celery', (-3.3, ty0 + 0.0, F + 1.28), (0, 1, 0), 0.4, 0.25)

# An umbrella for the wings of birds, open in its stand, and a pair of leather gloves.
ux, uy = -2.0, BACK + 0.42
stage.lathe((ux, uy, F), [(0.14, 0), (0.1, 0.34), (0.11, 0.36), (0.1, 0.36), (0.09, 0.34), (0.12, 0.04)], 'copper', sides=8, caps='bt')
stage.rod((ux, uy, F + 0.1), (ux + 0.08, uy + 0.04, F + 1.35), 0.012, 'darkwood')
hub = np.array((ux + 0.085, uy + 0.043, F + 1.4))
tips = [hub + (0.36 * math.cos(k * math.pi / 4), 0.36 * math.sin(k * math.pi / 4), -0.18) for k in range(9)]
for a, b in zip(tips, tips[1:]):
    stage.flat([hub, a, b], 'black', (0, 0, 1))
    stage.flat([hub + (0, 0, -0.008), b, a], 'navy', (0, 0, -1))
    stage.rod(hub + (0, 0, -0.026), hub + (a - hub) * 0.96 - (0, 0, 0.012), 0.004, 'steel', sides=3)     # the rib is under the cloth
stage.block((ux - 0.14, uy - 0.14, F), (ux + 0.14, uy + 0.14, F + 0.4))
stage.block((ux - 0.27, uy - 0.27, F + 1.15), (ux + 0.42, uy + 0.34, F + 1.42))

# A rail of cloth, for skirts and coats that rustle.
for x in (-1.45, -0.05):
    stage.rod((x, BACK + 0.35, F), (x, BACK + 0.35, F + 1.62), 0.022, 'steel')
    stage.box((x - 0.04, BACK + 0.12, F), (x + 0.04, BACK + 0.58, F + 0.04), 'black')
stage.rod((-1.45, BACK + 0.35, F + 1.62), (-0.05, BACK + 0.35, F + 1.62), 0.016, 'steel')
TRIMS = {'crimson': 'black', 'cream': 'tan', 'navy': 'silver', 'olive': 'brown', 'white': 'lightgrey', 'brown': 'tan', 'pink': 'white'}
for i, paint in enumerate(('crimson', 'cream', 'navy', 'olive', 'white', 'brown', 'pink')):
    x = -1.34 + i * 0.19
    long = 0.75 + 0.35 * (i % 3) / 2
    neck = np.array((x + 0.07, BACK + 0.35, F + 1.53))
    along = np.array((0.34, 0.94, 0.0))                 # hung a little turned, so that one sees each piece
    at_ = lambda side, down: neck + along * side - (0, 0, down)
    stage.rod(neck, (neck[0], neck[1], F + 1.62), 0.006, 'steel', sides=3)
    for turned in (1, -1):
        face_ = np.array((0.94, -0.34, 0.0)) * turned
        stage.flat([at_(-0.04, 0), at_(0.04, 0), at_(0.21, 0.09), at_(-0.21, 0.09)], paint, face_)
        stage.flat([at_(-0.21, 0.09), at_(0.21, 0.09), at_(0.14, 0.32), at_(-0.14, 0.32)], paint, face_)
        stage.flat([at_(-0.14, 0.32), at_(0.14, 0.32), at_(0.2, long), at_(-0.2, long)], paint, face_)
        lie = face_ * 0.004                                  # collars, cuffs and belts lie on the cloth
        for s in (-1, 1):                                    # the sleeves begin at the edge of the piece
            stage.flat([at_(s * 0.15, 0.287), at_(s * 0.21, 0.09), at_(s * 0.27, 0.5), at_(s * 0.19, 0.51)], paint, face_)
            stage.flat([at_(s * 0.186, 0.487) + lie, at_(s * 0.2665, 0.476) + lie, at_(s * 0.27, 0.5) + lie, at_(s * 0.19, 0.51) + lie], TRIMS[paint], face_)
        stage.flat([at_(-0.045, 0.002) + lie, at_(0.045, 0.002) + lie, at_(0, 0.13) + lie], TRIMS[paint], face_)     # the collar
        if turned > 0 and i % 2 == 0:                        # the row of buttons, or a belt
            stage.flat([at_(-0.012, 0.12) + lie, at_(0.012, 0.12) + lie, at_(0.012, long - 0.02) + lie, at_(-0.012, long - 0.02) + lie], TRIMS[paint], face_)
        elif i % 2:
            stage.flat([at_(-0.142, 0.31) + lie, at_(0.142, 0.31) + lie, at_(0.146, 0.345) + lie, at_(-0.146, 0.345) + lie], TRIMS[paint], face_)
stage.block((-1.5, BACK, F), (0.0, BACK + 0.58, F + 1.65))

# The crate for punches and falls: a sack and cabbages.
stage.box((0.55, BACK + 0.05, F), (1.55, BACK + 0.65, F + 0.42), 'wood', solid=True)
for z in (0.08, 0.3):
    stage.box((0.53, BACK + 0.65, F + z), (1.57, BACK + 0.665, F + z + 0.05), 'darkwood')
for x, y, r in ((0.78, BACK + 0.3, 0.14), (1.02, BACK + 0.45, 0.11)):
    stage.lathe((x, y, F + 0.42), [(r * 0.6, 0), (r, r * 0.6), (r * 0.7, r * 1.4), (r * 0.15, r * 1.6)], 'leaf', sides=7, caps='t')
    stage.rod((x, y, F + 0.42 + r * 1.58), (x + 0.012, y + 0.01, F + 0.45 + r * 1.6), 0.008, 'husk', caps=True)     # the stalk
stage.lathe((1.3, BACK + 0.32, F + 0.42), [(0.18, 0), (0.2, 0.12), (0.12, 0.3), (0.05, 0.33), (0.09, 0.4)], 'tan', sides=7, caps='t')
stage.sign('punch', (1.05, BACK + 0.669, F + 0.2), (0, 1, 0), 0.6, 0.15)

# The door that leads nowhere: a frame on two feet in the middle of the floor, its door a little open. It is furniture.
dx, d0, d1 = -1.75, -1.75, -0.73
for y in (d0, d1):
    stage.box((dx - 0.05, y - 0.05, F), (dx + 0.05, y + 0.05, F + 2.14), 'white')
    stage.box((dx - 0.32, y - 0.04, F), (dx + 0.32, y + 0.04, F + 0.05), 'darkwood')
    for s in (-1, 1):
        stage.rod((dx + s * 0.3, y, F + 0.04), (dx + s * 0.04, y, F + 0.6), 0.018, 'darkwood')
stage.box((dx - 0.05, d0 - 0.05, F + 2.14), (dx + 0.05, d1 + 0.05, F + 2.22), 'white')
stage.box((dx - 0.025, d0 + 0.05, F + 0.03), (dx + 0.025, d1 - 0.05, F + 2.12), 'green')
for s in (-1, 1):
    face = dx + s * 0.026
    for z0, z1 in ((0.2, 0.9), (1.2, 1.95)):
        stage.box((face - 0.004, d0 + 0.17, F + z0), (face + 0.004, d1 - 0.17, F + z1), 'olive')
    knob = (dx + s * 0.075, d1 - 0.14, F + 1.04)                  # a ball on a short neck, with a plate behind it
    stage.rod((face, *knob[1:]), knob, 0.011, 'brass', sides=6)
    stage.rod((face, *knob[1:]), (face + s * 0.008, *knob[1:]), 0.032, 'brass', sides=8, caps=True)
    stage.lathe(knob, [(0.03 * math.cos(a), 0.03 * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 6)], 'brass', sides=8)
    stage.box((face - 0.008, d1 - 0.2, F + 0.82), (face + 0.008, d1 - 0.09, F + 0.94), 'brass')  # a lock
stage.box((dx + 0.03, -1.3, F + 1.5), (dx + 0.06, -1.18, F + 1.66), 'brass')  # a knocker
stage.block((dx - 0.06, d0 - 0.05, F), (dx + 0.06, d1 + 0.05, F + 2.2))
for y in (d0, d1):
    stage.block((dx - 0.3, y - 0.04, F), (dx + 0.3, y + 0.04, F + 0.3))

# Three steps that go nowhere either.
for k in range(3):
    x = -0.55 + 0.3 * k
    stage.box((x, -3.0 + 0.0, F), (x + 0.3, -2.1, F + 0.18 * (k + 1)), 'wood', solid=True, skip='z')
    stage.box((x, -3.0, F + 0.18 * (k + 1)), (x + 0.3, -2.1, F + 0.18 * (k + 1) + 0.012), 'darkwood' if k % 2 else 'lightwood')

# A stand with the cue sheet, and a high stool.
stage.rod((-3.6, -2.55, F), (-3.6, -2.55, F + 1.05), 0.015, 'black')
for k in range(3):
    stage.rod((-3.6, -2.55, F + 0.14), (-3.6 + 0.2 * math.cos(k * 2.09), -2.55 + 0.2 * math.sin(k * 2.09), F + 0.02), 0.012, 'black')
stage.box((-3.66, -2.74, F + 1.05), (-3.6, -2.36, F + 1.4), 'black')
stage.sign('cue', (-3.665, -2.55, F + 1.225), (-1, 0, 0), 0.34, 0.33)
stage.block((-3.7, -2.75, F), (-3.55, -2.35, F + 1.4))
stage.lathe((1.35, -2.4, F + 0.66), [(0.17, 0), (0.17, 0.05)], 'crimson', sides=8, caps='bt')
for k in range(4):
    a = k * math.pi / 2 + 0.78
    stage.rod((1.35 + 0.19 * math.cos(a), -2.4 + 0.19 * math.sin(a), F), (1.35 + 0.11 * math.cos(a), -2.4 + 0.11 * math.sin(a), F + 0.66), 0.016, 'darkwood')
stage.block((1.18, -2.57, F), (1.52, -2.23, F + 0.7))

# ---- 7. The control room.
DESK = (CTRL[1], 2.24, -3.05, -0.95)
x0, x1, y0, y1 = DESK
control.box((x0, y0, F + 0.66), (x1, y1, F + 0.74), 'darkwood')
control.box((x0, y0, F), (x1 - 0.12, y0 + 0.06, F + 0.66), 'wood')
control.box((x0, y1 - 0.06, F), (x1 - 0.12, y1, F + 0.66), 'wood')
control.box((x0 + 0.02, y0 + 0.06, F + 0.1), (x0 + 0.06, y1 - 0.06, F + 0.66), 'wood')
# The sloped face of the mixing desk, two boards side by side, and the arm rest.
zb, zf = F + 0.93, F + 0.77
for a, b, sheet in ((y0 + 0.04, (y0 + y1) / 2, 'rec_mix5'), ((y0 + y1) / 2, y1 - 0.04, 'rec_mix5')):
    x0s, y0s, x1s, y1s = GEAR[sheet]
    control.picture('ar_ssgear', (512, 512), (x0s, y0s + 60, x1s, y1s - 10),
                    [(x1 - 0.1, a, zf), (x1 - 0.1, b, zf), (x0 + 0.08, b, zb), (x0 + 0.08, a, zb)], (0, 0, 1))
control.box((x0, y0, F + 0.74), (x0 + 0.08, y1, zb), 'black')
for y, n in ((y0 + 0.02, -1), (y1 - 0.02, 1)):
    control.flat([(x0 + 0.08, y, F + 0.74), (x1 - 0.1, y, F + 0.74), (x1 - 0.1, y, zf), (x0 + 0.08, y, zb)], 'darkwood', (0, n, 0))
control.box((x1 - 0.1, y0, F + 0.74), (x1, y1, F + 0.78), 'black')
control.block((x0, y0, F), (x1, y1, F + 0.93))
# Loudspeakers high at both sides of the window.
for y in (-3.62, -0.5):
    control.box((CTRL[1], y - 0.17, F + 1.75), (CTRL[1] + 0.26, y + 0.17, F + 2.25), 'black')
    control.picture('ar_ssgear', (512, 512), GEAR['speaker04'], [(CTRL[1] + 0.262, y - 0.15, F + 1.77), (CTRL[1] + 0.262, y + 0.15, F + 1.77),
                                                                 (CTRL[1] + 0.262, y + 0.15, F + 2.23), (CTRL[1] + 0.262, y - 0.15, F + 2.23)], (1, 0, 0))
# A lamp with a jointed arm on the desk.
control.lathe((2.0, -3.0, F + 0.93), [(0.07, 0), (0.03, 0.03)], 'black', sides=6, caps='t')
control.rod((2.0, -3.0, F + 0.95), (1.98, -2.88, F + 1.22), 0.01, 'black')
control.rod((1.98, -2.88, F + 1.22), (2.13, -2.78, F + 1.3), 0.01, 'black')
control.lathe((2.17, -2.75, F + 1.22), [(0.08, 0), (0.035, 0.09)], 'green', sides=8, caps='t')
control.flat([(2.17 + 0.06 * math.cos(k * 1.047), -2.75 + 0.06 * math.sin(k * 1.047), F + 1.235) for k in range(6)], 'lamp', (0, 0, -1), glow=True)


def tape_machine(mesh, low, high, facing):
    """A tape machine on its stand. facing: (1, 0) for a front to +x, (0, 1) to +y, (-1, 0) to -x."""
    (x0, y0), (x1, y1) = low, high
    mesh.box((x0, y0, F + 0.72), (x1, y1, F + 1.42), 'steel')
    for x in (x0 + 0.03, x1 - 0.03):
        for y in (y0 + 0.03, y1 - 0.03):
            mesh.rod((x, y, F), (x, y, F + 0.72), 0.022, 'black')
    mesh.box((x0, y0, F + 0.3), (x1, y1, F + 0.33), 'black')
    z0, z1, e = F + 0.74, F + 1.40, 0.003
    if facing == (0, 1):
        corners = [(x1 - 0.02, y1 + e, z0), (x0 + 0.02, y1 + e, z0), (x0 + 0.02, y1 + e, z1), (x1 - 0.02, y1 + e, z1)]
    else:
        corners = [(x0 - e, y1 - 0.02, z0), (x0 - e, y0 + 0.02, z0), (x0 - e, y0 + 0.02, z1), (x0 - e, y1 - 0.02, z1)]
    mesh.picture('ar_ssgear', (512, 512), GEAR['reel01'], corners, (*facing, 0))
    mesh.block((x0, y0, F), (x1, y1, F + 1.42))


tape_machine(control, (2.05, BACK + 0.02), (2.70, BACK + 0.45), (0, 1))
tape_machine(control, (2.90, BACK + 0.02), (3.55, BACK + 0.45), (0, 1))
tape_machine(control, (X1 - 0.45, -3.30), (X1 - 0.02, -2.62), (-1, 0))
# The rack of boxes with lights beside the door.
control.box((CTRL[1], 0.95, F), (CTRL[1] + 0.42, 1.65, F + 1.1), 'black', solid=True)
for k in range(2):
    z = F + 0.12 + k * 0.48
    control.picture('ar_ssgear', (512, 512), GEAR['rec_mix5b'], [(CTRL[1] + 0.423, 0.98, z), (CTRL[1] + 0.423, 1.62, z), (CTRL[1] + 0.423, 1.62, z + 0.45),
                                                                 (CTRL[1] + 0.423, 0.98, z + 0.45)], (1, 0, 0))
# The shelf of tapes, on the wall of the eating corner: every box stands face out.
SHELF = (2.45, 4.80, NOOK[0] - 0.14, NOOK[0])
x0, x1, y0, y1 = SHELF
LEVELS = (0.55, 0.98, 1.41, 1.84)
for x in (x0, x1):
    control.box((x - 0.02, y0, F), (x + 0.02, y1, F + 2.2), 'darkwood')
for z in (0.1, *LEVELS):
    control.box((x0, y0, F + z - 0.03), (x1, y1, F + z), 'darkwood')
control.block((x0, y0, F), (x1, y1, F + 2.2))
slots = [(x0 + 0.31 + 0.565 * i, z) for z in LEVELS[2:0:-1] for i in range(4)] + [(x0 + 0.31 + 0.565 * i, LEVELS[0]) for i in range(4)]
order = [0, 1, 2, 3, 4, 5, 'walt', 6, 7, 8, 9, 10]
for (x, z), n in zip(slots, order):
    control.box((x - 0.16, y0 + 0.02, F + z), (x + 0.16, y0 + 0.08, F + z + 0.32), 'tan' if n != 'walt' else 'red')
    name = 'walt' if n == 'walt' else 'tape%d' % n
    control.sign(name, (x, y0 + 0.017, F + z + 0.16), (0, -1, 0), 0.30 if n != 'walt' else 0.28, 0.30 if n != 'walt' else 0.28)
for i in range(14):  # plain boxes on the lowest and the highest board
    x = x0 + 0.12 + i * 0.09
    control.box((x - 0.03, y0 + 0.02, F + 0.1), (x + 0.03, y1 - 0.01, F + 0.4), ('grey', 'tan', 'cream', 'blue')[i % 4])
    if i % 5 != 4:
        control.box((x - 0.035, y0 + 0.02, F + 1.84), (x + 0.035, y1 - 0.01, F + 2.12), ('cream', 'tan', 'grey')[i % 3])

# ---- 8. The front room.
# The waiting corner: a low table with a newspaper before the sofa.
front.box((-6.55, 2.55, F + 0.36), (-5.55, 3.05, F + 0.42), 'darkwood')
for x in (-6.48, -5.62):
    for y in (2.61, 2.99):
        front.box((x - 0.025, y - 0.025, F), (x + 0.025, y + 0.025, F + 0.36), 'darkwood')
front.block((-6.55, 2.55, F), (-5.55, 3.05, F + 0.42))
front.picture('ar_sssigns', (1024, 1024), SIGN['news'], [(-6.4, 2.62, F + 0.423), (-5.98, 2.65, F + 0.423), (-6.0, 2.96, F + 0.423), (-6.42, 2.93, F + 0.423)], (0, 0, 1))
front.mug((-5.75, 2.78, F + 0.42), 'white', filled=True)
# A rug under it.
front.quad([(-7.1, 1.95, F + 0.008), (-4.9, 1.95, F + 0.008), (-4.9, 3.65, F + 0.008), (-7.1, 3.65, F + 0.008)], 'ar_sspal', [PAL['crimson']] * 4, toward=(0, 0, 1))
front.quad([(-6.9, 2.15, F + 0.011), (-5.1, 2.15, F + 0.011), (-5.1, 3.45, F + 0.011), (-6.9, 3.45, F + 0.011)], 'ar_sspal', [PAL['olive']] * 4, toward=(0, 0, 1))
# Posters in frames.
for name, centre, facing in (('lodger', (X0 + 0.02, 2.2, F + 1.65), (1, 0, 0)), ('window', (X0 + 0.02, 3.35, F + 1.65), (1, 0, 0)),
                             ('steps', (-6.6, PART[1] + 0.02, F + 1.68), (0, 1, 0)), ('gentle', (-5.55, PART[1] + 0.02, F + 1.68), (0, 1, 0))):
    w, h = 0.66, 0.99
    axis = 0 if facing[0] else 1
    low, high = [c - w / 2 - 0.035 for c in centre], [c + w / 2 + 0.035 for c in centre]
    low[axis], high[axis] = centre[axis] - 0.02, centre[axis] - 0.003
    low[2], high[2] = centre[2] - h / 2 - 0.035, centre[2] + h / 2 + 0.035
    front.box(low, high, 'black')
    front.sign(name, centre, facing, w, h)
# The board of the week, the sign of the stage and its red lamp.
front.box((-3.85, PART[1], F + 1.2), (-2.55, PART[1] + 0.02, F + 1.9), 'wood')
front.sign('week', (-3.2, PART[1] + 0.022, F + 1.55), (0, 1, 0), 1.2, 0.6)
front.sign('quiet', (0.15, PART[1] + 0.02, F + 2.33), (0, 1, 0), 0.76, 0.19)
front.lathe((0.15, PART[1] + 0.06, F + 2.46), [(0.05, 0), (0.05, 0.04), (0.02, 0.09)], 'redlamp', sides=8, glow=True, caps='bt')
# A shelf of film cans beside the door of the stage.
for x in (0.82, 1.70):
    front.box((x - 0.02, PART[1], F), (x + 0.02, PART[1] + 0.36, F + 1.7), 'steel')
for z in (0.12, 0.62, 1.12, 1.62):
    front.box((0.82, PART[1], F + z - 0.02), (1.70, PART[1] + 0.36, F + z), 'steel')
rng = random.Random(9)
for z in (0.12, 0.62, 1.12):
    for x in (1.05, 1.47):
        for k in range(rng.randint(2, 5)):
            front.lathe((x + rng.uniform(-0.015, 0.015), PART[1] + 0.19, F + z + k * 0.055), [(0.16, 0), (0.16, 0.048)], ('grey', 'steel', 'black')[k % 3],
                        sides=8, caps='t')
for z in (0.12, 0.62, 1.12):
    for x in (1.05, 1.47):
        front.box((x - 0.08, PART[1] + 0.35, F + z + 0.012), (x + 0.08, PART[1] + 0.358, F + z + 0.084), 'cream')
front.block((0.80, PART[1], F), (1.72, PART[1] + 0.36, F + 1.7))
# A coat stand by the door.
front.rod((-0.75, 1.62, F), (-0.75, 1.62, F + 1.8), 0.025, 'darkwood', sides=6)
for k in range(4):
    a = k * math.pi / 2
    front.rod((-0.75, 1.62, F + 0.16), (-0.75 + 0.24 * math.cos(a), 1.62 + 0.24 * math.sin(a), F + 0.02), 0.02, 'darkwood')
    front.rod((-0.75, 1.62, F + 1.66), (-0.75 + 0.14 * math.cos(a), 1.62 + 0.14 * math.sin(a), F + 1.76), 0.012, 'darkwood')
front.lathe((-0.6, 1.62, F + 0.75), [(0.16, 0), (0.12, 0.6), (0.17, 0.85), (0.06, 0.98)], 'tan', sides=8, caps='b')
front.lathe((-0.75, 1.62, F + 1.8), [(0.15, 0), (0.15, 0.015), (0.08, 0.02), (0.07, 0.12)], 'brown', sides=8, caps='bt')
front.block((-0.9, 1.45, F), (-0.45, 1.8, F + 1.8))
front.box((-2.65, 3.55, F), (-1.68, 4.15, F + 0.012), 'darkwood', skip='z')   # the mat
# The corner where they eat: a counter with the kettle, a table and two chairs.
front.box((3.95, NOOK[1], F), (4.96, NOOK[1] + 0.52, F + 0.88), 'green', solid=True)
front.box((3.92, NOOK[1], F + 0.88), (X1, NOOK[1] + 0.56, F + 0.92), 'cream')
for x in (4.2, 4.7):
    front.box((x - 0.06, NOOK[1] + 0.52, F + 0.66), (x + 0.06, NOOK[1] + 0.545, F + 0.69), 'brass')
front.box((4.45, NOOK[1] + 0.515, F + 0.05), (4.465, NOOK[1] + 0.522, F + 0.84), 'darkwood')
front.lathe((4.6, NOOK[1] + 0.26, F + 0.92), [(0.1, 0), (0.11, 0.12), (0.07, 0.2), (0.02, 0.23)], 'silver', sides=8, caps='t')
front.lathe((4.6, NOOK[1] + 0.26, F + 1.15), [(0.01, 0), (0.018, 0.012), (0.012, 0.028)], 'black', sides=6, caps='t')      # the knob of the lid
front.rod((4.7, NOOK[1] + 0.26, F + 1.02), (4.8, NOOK[1] + 0.26, F + 1.12), 0.02, 'silver', sides=6, end_radius=0.012, caps=True)
arch = [(-0.085, 0.16), (-0.08, 0.26), (-0.04, 0.3), (0.04, 0.3), (0.08, 0.26), (0.085, 0.16)]      # the handle over the lid
for (a, za), (b, zb) in zip(arch, arch[1:]):
    front.rod((4.6 + a, NOOK[1] + 0.26, F + 0.92 + za), (4.6 + b, NOOK[1] + 0.26, F + 0.92 + zb), 0.009, 'black')
for x, paint in ((4.1, 'red'), (4.25, 'blue'), (4.17, 'white')):
    front.mug((x, NOOK[1] + (0.2 if paint != 'white' else 0.36), F + 0.92), paint, inside='white')
NT = (3.1, 3.3)
front.box((NT[0] - 0.32, NT[1] - 0.23, F + 0.70), (NT[0] + 0.32, NT[1] + 0.23, F + 0.74), 'lightwood')
front.rod((*NT, F), (*NT, F + 0.70), 0.04, 'black', sides=6)
front.lathe((*NT, F), [(0.22, 0), (0.05, 0.05)], 'black', sides=8)
front.block((NT[0] - 0.3, NT[1] - 0.18, F), (NT[0] + 0.3, NT[1] + 0.18, F + 0.74))
for dx_ in (-0.7, 0.7):
    front.block((NT[0] + dx_ * 1.06 - 0.23, NT[1] - 0.24, F), (NT[0] + dx_ * 1.06 + 0.23, NT[1] + 0.24, F + 1.0))
for dx_ in (-0.17, 0.17):
    front.lathe((NT[0] + dx_, NT[1], F + 0.74), [(0.08, 0), (0.11, 0.015), (0.075, 0.005)], 'white', sides=10, caps='bt')
    for k, (paint, out, z0, z1) in enumerate((('cream', 0, 0, 0.014), ('leaf', 0.005, 0.014, 0.019), ('red', 0.001, 0.019, 0.025), ('cream', 0, 0.025, 0.039))):
        for half in (-1, 1):                                   # cut into two triangles, with a gap between them
            corners = [(half * (0.006 - 0.05 - out), half * (-0.05 - out)), (half * (0.05 + out), half * (-0.05 - out)), (half * (0.05 + out), half * (0.044 + out))]
            ring = [np.array((NT[0] + dx_ + a, NT[1] + b, F + 0.749)) for a, b in corners]
            for q, w in zip(ring, ring[1:] + ring[:1]):
                front.flat([q + (0, 0, z0), w + (0, 0, z0), w + (0, 0, z1), q + (0, 0, z1)], 'copper' if paint == 'cream' else paint, (q + w) / 2 - sum(ring) / 3)
            front.flat([q + (0, 0, z1) for q in ring], paint, (0, 0, 1))

# The signs outside: over the door, and at the foot of the stair.
outside = Mesh()
outside.box((-3.75, 4.76, F + 3.14), (-0.58, 4.80, F + 3.72), 'navy')
outside.sign('name', (-2.165, 4.803, F + 3.43), (0, 1, 0), 3.1, 0.5)
foot = Mesh()
foot.box((2.6, -12.27, -7.75), (4.2, -12.23, -7.11), 'navy')
foot.sign('up', (3.4, -12.273, -7.43), (0, -1, 0), 1.52, 0.57)

control.block((3.05, -2.3, F), (3.45, -1.8, F + 1.1))     # the chair of the engineer has no collision of its own

front.sign('calendar', (X1 - 0.012, 2.75, F + 1.6), (-1, 0, 0), 0.36, 0.48)
clock = np.array((X1 - 0.02, 3.8, F + 1.95))
ring = [clock + (0, 0.17 * math.cos(k * math.pi / 6), 0.17 * math.sin(k * math.pi / 6)) for k in range(12)]
front.flat(ring, 'darkwood', (-1, 0, 0))
front.flat([clock + (q - clock) * 0.85 - (0.004, 0, 0) for q in ring], 'cream', (-1, 0, 0))
for dy, dz in ((0.0, 0.12), (-0.08, -0.03)):     # the hands
    front.rod(clock - (0.012, 0, 0), clock + (-0.012, dy, dz), 0.006, 'black', sides=3)

# A cork board with the cue sheets, above the tape machines.
control.box((2.35, BACK, F + 1.45), (4.05, BACK + 0.02, F + 2.15), 'tan')
control.sign('cue', (3.22, BACK + 0.023, F + 1.79), (0, 1, 0), 0.42, 0.42)
for name, x, z in (('cue1', 3.72, F + 1.82), ('cue3', 2.72, F + 1.81)):       # reel 1 is on the left for who looks at the board
    control.upright('ar_sscues', _cues.size, SIGN[name], (x, BACK + 0.023, z), (0, 1, 0), 0.42, 0.42)

# ---- 9. The models.
shell.make('ar_ss_shell')
front.make('ar_ss_front')
stage.make('ar_ss_stage')
control.make('ar_ss_ctrl')
pits.make('ar_ss_pits')
panes.make('ar_ss_glass', glass=True)
for mesh, name in ((outside, 'ar_ss_name'), (foot, 'ar_ss_up')):
    p.wall_sign([mesh.part()], (0, 0, 0), name=name)

first = p.texture('ar_ssfilm', FILM[1][0], plain=True)
q = np.array([(X0 + 0.06, sy0, sz0), (X0 + 0.06, sy1, sz0), (X0 + 0.06, sy1, sz1), (X0 + 0.06, sy0, sz1)], float)
screen_part = dff.Part(q, [(0, 1, 2), (0, 2, 3)], np.zeros(2, int), [dff.material(first)], np.array([(0, 1), (1, 1), (1, 0), (0, 0)], float),
                       np.tile((1.0, 0, 0), (4, 1)), np.tile(np.array((235, 235, 235, 255), np.uint8), (4, 1)), np.tile(np.array((235, 235, 235, 255), np.uint8), (4, 1)))
screen = p.make([screen_part], (0, 0, 0), name='ar_ss_screen')
film.show(p, screen, FILM, light=(-6.4, SCREEN_Y, F + 1.6), reach=7)


# Furniture of the game.
def furniture(number, x, y, turn, z=F):
    """turn: degrees counter-clockwise from the model as it is. It stands on the floor with its lowest point."""
    t = p.add(number, (x, y, z))
    a = math.radians(turn)
    t.rows = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]]) @ p.building.rows
    v = np.vstack([p.building.local(t.world(q.v)) for q in t.parts])
    middle = (v.min(0) + v.max(0)) / 2
    t.position = t.position + p.world((x - middle[0], y - middle[1], z - v[:, 2].min()))[0] - p.world((0, 0, 0))[0]
    return t


furniture(1712, -6.05, 1.82, 180)           # the sofa of the waiting corner, its front to the windows
furniture(1714, 3.15, -2.05, 270)           # the chair of the engineer, to the desk and the window
furniture(1705, 4.35, -0.15, 270)           # the armchair behind the glass
furniture(2310, NT[0] - 0.7, NT[1], 180)   # the two chairs at the table
furniture(2310, NT[0] + 0.7, NT[1], 0)

# ---- 10. The two who work here.
h = life.Home(p)
for name, x, y, z in (('street', -0.6, -12.5, GROUND), ('stair foot', 0.5, -10.7, GROUND), ('landing', 6.7, -9.7, -5.48), ('stair top', 6.7, 5.6, 3.65), ('terrace', -2.17, 6.2, 3.65),
                      ('door', -2.17, 3.4, F), ('front', -1.6, 2.4, F), ('stage door', 0.15, 2.0, F), ('stage', 0.15, 0.2, F), ('aisle', -0.9, -0.3, F),
                      ('middle', -3.1, -0.5, F), ('at the squares', -3.6, -1.3, F), ('at the rack', -2.75, 0.3, F), ('at the table', -3.05, -2.6, F),
                      ('control door', 1.25, 0.25, F), ('control', 2.65, 0.25, F), ('at the desk', 2.58, -1.25, F), ('behind the chair', 4.0, -1.2, F), ('at the machines', 4.0, -2.75, F),
                      ('armchair', 3.3, -0.15, F), ('by the table', 1.2, 3.1, F), ('seats', 2.8, 2.55, F), ('behind the table', 2.1, 3.95, F), ('far seat', 3.3, 3.95, F)):
    h.point(name, x, y, z)
h.link('street', 'stair foot', 'landing', 'stair top', 'terrace', 'door', 'front', 'stage door', 'stage', 'aisle', 'middle', 'at the squares')
h.link('middle', 'at the rack')
h.link('middle', 'at the table')
h.link('stage', 'control door', 'control', 'armchair')
h.link('control', 'at the desk')
h.link('control', 'behind the chair', 'at the machines')
h.link('front', 'by the table', 'seats')
h.link('by the table', 'behind the table', 'far seat')
h.spot('squares', 'at the squares', (-4.55, -1.25), (-1, 0), 'stand', F + 0.06)
h.spot('rack', 'at the rack', (-2.75, 0.4), (0, 1), 'look', F)
h.spot('celery', 'at the table', (-3.05, -2.9), (0, -1), 'stand', F)
h.spot('desk', 'at the desk', (3.12, -2.05), (-1, 0), 'at_table', F, up=0.13)
h.spot('machine', 'at the machines', (3.2, -3.05), (0, -1), 'stand', F)
h.spot('armchair', 'armchair', (4.3, -0.15), (-1, 0), 'sit', F, up=0.06)
h.spot('lunch left', 'seats', (NT[0] - 0.7, NT[1]), (1, 0), 'eat', F, up=0.08)
h.spot('lunch right', 'far seat', (NT[0] + 0.7, NT[1]), (-1, 0), 'eat', F, up=0.08)
h.away(-14.0, -13.0, GROUND)
h.away(-8.0, -20.0, GROUND)
h.away_during('CPRACE')     # a street race has a check point on the road below
# The noise maker and the engineer. While one works, the other sits behind the glass.
h.person(40, 'woman', {9: 'rack', 10: 'squares', 13: 'lunch left', 14: 'armchair', 16: 'celery', 17: 'squares', 19: 'out'})
h.person(57, 'man', {9: 'desk', 13: 'lunch right', 14: 'machine', 16: 'desk', 19: 'out'})

# ---- what must work
p.street = p.world((-0.6, -12.8, GROUND + 0.1))[0]
# The front is one wall of glass with the door in it. Each opening reaches to the outer face of the building at y 4.78.
p.opening((FRONT_DOOR[0], Y1, F), (FRONT_DOOR[1], 4.78, F + 2.07))
p.opening((WIN_W[0], Y1, SILL), (FRONT_DOOR[0] - 0.07, 4.78, F + 2.14))
p.opening((FRONT_DOOR[1] + 0.07, Y1, SILL), (WIN_E[1], 4.75, F + 2.14))
p.opening((WIN_W[0], Y1, F + 2.14), (WIN_E[1], 4.78, WIN_TOP))
p.opening((X1, EAST_WIN[0], SILL), (5.45, EAST_WIN[1], WIN_TOP), axis=0)
spot = lambda x, y: p.world((x, y, F + 0.2))[0]
p.goals = {'inside the front door': spot(-2.2, 3.4), 'waiting corner': spot(-4.6, 2.7), 'at the sofa': spot(-7.3, 2.8), 'eating corner': spot(2.0, 2.7),
           'on the squares': spot(-4.6, -1.3), 'at the shoe rack': spot(-2.75, 0.3), 'at the chopping table': spot(-3.05, -2.7),
           'behind the door to nowhere': spot(-2.5, -1.25), 'at the thunder sheet': spot(-7.0, -2.9), 'at the desk': spot(2.62, -1.25),
           'at the tape machines': spot(3.5, -2.8), 'at the shelf of tapes': spot(3.6, 1.6), 'on the terrace': p.world((-2.17, 7.5, 3.9))[0]}
eye = lambda x, y: p.world((x, y, F + 1.65))[0]
EYES = [eye(*q) for q in ((-2.2, 3.7), (-5.0, 3.2), (-7.0, 2.2), (0.5, 3.4), (3.6, 2.9), (0.2, 0.3), (-4.6, -1.3), (-2.8, -2.4), (-7.0, -2.9),
                          (0.9, -3.0), (3.6, -1.5), (3.5, 1.2))]

VIEWS = {
    'outside_terrace': ((2.5, 11.0, 5.6), (-3.0, 4.0, 4.8), 80),
    'outside_street': ((-1.0, -19.0, -6.6), (3.2, -12.0, -5.8), 75),
    'from_door': ((-2.2, 3.9, F + 1.7), (-5.6, 1.8, F + 1.0), 90),
    'waiting': ((-3.6, 3.9, F + 1.7), (-7.4, 1.8, F + 1.0), 85),
    'front_east': ((-2.6, 3.8, F + 1.7), (2.0, 1.6, F + 1.0), 85),
    'eating': ((1.6, 3.9, F + 1.75), (4.4, 2.5, F + 0.8), 80),
    'stage': ((0.9, 0.7, F + 1.7), (-4.8, -1.8, F + 0.8), 85),
    'screen': ((-3.3, -1.3, F + 1.65), (-7.8, -1.3, F + 1.3), 80),
    'squares': ((-3.5, -0.2, F + 1.9), (-5.7, -1.4, F + 0.0), 80),
    'rack': ((-2.8, -1.2, F + 1.6), (-2.75, 1.1, F + 0.9), 80),
    'locks': ((-4.9, -1.9, F + 1.6), (-5.6, -3.9, F + 1.0), 80),
    'foley_table': ((-2.6, -1.9, F + 1.65), (-3.0, -3.8, F + 0.8), 75),
    'rail_crate': ((-0.8, -1.3, F + 1.7), (-0.2, -3.9, F + 0.7), 85),
    'nowhere_door': ((0.9, -0.2, F + 1.65), (-2.2, -1.5, F + 1.0), 75),
    'from_screen': ((-7.3, -1.0, F + 1.8), (0.0, -1.4, F + 0.9), 90),
    'control': ((4.6, 0.9, F + 1.75), (2.0, -2.6, F + 0.8), 85),
    'control_back': ((2.4, 0.6, F + 1.75), (4.4, -3.6, F + 0.8), 85),
    'through_glass': ((3.6, -2.05, F + 1.35), (-5.0, -1.8, F + 1.0), 75),
    'tapes': ((3.55, 0.3, F + 1.45), (3.6, 2.2, F + 1.05), 75),
}
PEOPLE = (('hfyri', (-4.55, -1.25), (-1, 0)), ('omori', (3.4, -1.3), (-1, -0.6)))


def shot(name, size=(1600, 1000), swings=None, people=False):
    eye_at, target, fov = VIEWS[name]
    extra = [film.person(model, p.world((*xy, F))[0], p.world((xy[0] + d[0], xy[1] + d[1], F + 1.0))[0]) for model, xy, d in PEOPLE] if people else []
    return scene.picture(p.things() + extra, p.world(eye_at)[0], p.world(target)[0], size, fov, swings=swings, textures=512)


def progress():
    out = Image.new('RGB', (1600, 1500))
    for i, name in enumerate(('outside_terrace', 'from_door', 'stage', 'squares', 'control', 'tapes')):
        out.paste(shot(name, people=name in ('stage', 'control')).resize((800, 500), Image.LANCZOS), (800 * (i % 2), 500 * (i // 2)))
    return out


def plan():
    z = p.building.position[2]
    image = scene.picture(p.things(), p.world((-1.4, 0.19, F + 14))[0], p.world((-1.4, 0.2, F))[0], (2000, 1300), 62, cut=z + F + 2.3, swings=p, textures=512)
    return image


p.explain('new at (1.05, -3.55) looks at a wall', 'this is the crate with the sack and the cabbages on it, and nobody sits there')
p.explain('window: inwindow1 is still painted glass', 'the other windows of the building are behind the wall of the sound stage or below the floor; a stage has no windows there')

if __name__ == '__main__':
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name)
    os.makedirs(out, exist_ok=True)
    if 'views' in sys.argv:
        for name in sys.argv[sys.argv.index('views') + 1:] or list(VIEWS):
            shot(name).save(os.path.join(out, 'view_%s.png' % name))
    elif 'plan' in sys.argv:
        p.save()
        plan().save(os.path.join(out, 'plan.png'))
    elif 'progress' in sys.argv:
        progress().save(os.path.join(out, 'progress.png'))
    elif 'film' in sys.argv:
        sheet = Image.new('RGB', (1536, 512))
        for i, (picture, _) in enumerate(FILM):
            sheet.paste(picture, (i % 3 * 512, i // 3 * 256))
        sheet.save(os.path.join(out, 'tmp', 'film.png'))
        _signs.save(os.path.join(out, 'tmp', 'signs.png'))
    else:
        problems = p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
        print(p.save(), 'zone:', getattr(p, 'zone_numbers', 'none'))
