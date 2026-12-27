"""The sawmill of Angel Pine: one hall of the long building, with the saw line and the office of the foreman.

The building model is 140 m long and hollow, and nobody could ever enter it. We open the roller door in the wall towards the
yard, make its upper windows real and wall off a hall of 14 x 20 m behind them. The walls of the building are at 45 degrees
to its own axes, so everything here is in the "hall frame":

    u  through the hall, towards the yard       (the outer wall is at u 4.66 to 5.06)
    v  along the outer wall
    h  height above our floor

The roller door is at v -8.47 to -2.47, the windows at v 0 to 9.65, the office in the far corner at the end of the windows."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import col
import cut
import dff
import life
import moving
import music
import scene
import sets
import txd
from place import Place

p = Place('SawmillAngelPine', 'sawmill', (-2001, -2388), 18180)
B = p.building
assert np.allclose(B.rows, np.eye(3)), 'the building is turned now, and the hall frame has to follow'

# ------------------------------------------------------------------------------------------------------------- the hall frame
TURN = 45
R = sets.turn(TURN)
FLOOR_Z = 29.70                                   # the yard is at 29.62
ORIGIN = np.array([B.position[0], B.position[1], FLOOR_Z])
U0, U1, V0, V1, H = -9.5, 4.66, -9.9, 9.73, 4.85   # inner faces of the hall, and its ceiling
OUT_U = 5.17                                      # the outer face of the roller door
DOOR_V, DOOR_H = (-8.43, -2.43), 2.88
WINDOWS_V, WINDOW_H = ((0.02, 4.70), (4.90, 9.65)), (2.31, 4.66)
WINDOW_U = 5.03                                    # the outer face of the painted windows; our panes are at 4.9
OFFICE_U, OFFICE_V, OFFICE_H = -5.0, 4.6, 2.65    # the two walls of the office that stand in the hall, and their height
OFFICE_DOOR = (-6.6, -5.71)                       # opening along u, in the wall at OFFICE_V
OFFICE_WINDOW = (5.5, 8.8, 1.0, 2.15)             # along v and h, in the wall at OFFICE_U


def L(u, v, h=0.0):
    """A point of the hall in the frame of the building."""
    return np.array([u, v, 0.0]) @ R + (0, 0, FLOOR_Z + h - B.position[2])


def W(u, v, h=0.0):
    return p.world(L(u, v, h))[0]


def cut_frame(thing):
    """For cut.py: a box in the hall frame, for the parts of a thing."""
    return dict(rows=R @ thing.rows.T, origin=thing.local(ORIGIN))


# ------------------------------------------------------------------------------------------------------------- textures
def font(name, size):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def game(archive, name, size=256):
    return txd.decode(txd.find(archive, name)).convert('RGB').resize((size, size), Image.LANCZOS)


rng = random.Random(1992)


def tinted(im, colour, share=1.0):
    a = np.asarray(im.convert('RGB'), float)
    a = a * (1 - share) + a.mean(2, keepdims=True) / a.mean() * np.array(colour) * share
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


# Upright boards, made of the plank texture of the game. In the second one, daylight comes through some of the gaps.
boards = tinted(game('rc_warhoose', 'planks01').rotate(90), (132, 104, 74), 0.8)
p.texture('sm_boards', boards, plain=True)
slits = boards.copy()
d = ImageDraw.Draw(slits)
for x in (21, 128, 190):
    y = rng.randint(0, 120)
    while y < 256:
        long = rng.randint(90, 200)
        d.line((x + 1, y, x + 1, y + long), fill=(60, 42, 28), width=5)
        d.line((x + 1, y + 3, x + 1, y + long - 3), fill=(255, 244, 205), width=2)
        y += long + rng.randint(90, 160)
p.texture('sm_gap', slits, plain=True)

# The side of a stack of sawn boards: courses of boards with dark gaps and small joints. The other one shows their ends.
wood = game('scaff_sfw', 'timber_gz').rotate(90)
side = tinted(wood, (196, 156, 102), 0.85)
ends = tinted(wood, (182, 138, 86), 0.85)
ds, de = ImageDraw.Draw(side), ImageDraw.Draw(ends)
for y in range(0, 256, 32):
    ds.line((0, y, 256, y), fill=(74, 52, 30), width=4)
    de.line((0, y, 256, y), fill=(74, 52, 30), width=4)
    x = rng.randint(10, 200)
    ds.line((x, y, x, y + 32), fill=(96, 68, 40), width=2)
    for k in range(0, 256, 43):
        de.line((k + rng.randint(-3, 3), y, k, y + 32), fill=(74, 52, 30), width=3)
        for r in (7, 12, 18, 25):
            de.arc((k + 12 - r, y + 30 - r, k + 12 + r, y + 30 + r), 190, 350, fill=(140, 98, 58))
p.texture('sm_side', side, plain=True)
p.texture('sm_ends', ends, plain=True)


def speckles(size, base, spread, count, grain):
    im = Image.new('RGBA', (size, size), (*base, 255))
    d = ImageDraw.Draw(im)
    for _ in range(count):
        x, y, k = rng.randrange(size), rng.randrange(size), rng.uniform(-spread, spread)
        c = tuple(int(np.clip(v + k, 0, 255)) for v in base)
        d.ellipse((x, y, x + rng.uniform(1, grain), y + rng.uniform(1, grain * 0.6)), fill=(*c, 255))
    return im


dust = speckles(128, (176, 142, 96), 40, 2600, 4)
p.texture('sm_saw', dust.convert('RGB'), plain=True)
p.texture('sm_leather', speckles(64, (158, 104, 54), 22, 500, 2).convert('RGB'), plain=True)
yy, xx = np.mgrid[0:128, 0:128]
def blur_noise(cells, seed):
    small = Image.fromarray((np.random.default_rng(seed).random((cells, cells)) * 255).astype(np.uint8))
    return np.asarray(small.resize((128, 128), Image.BICUBIC), float) / 255


# A ragged patch: the edge goes in and out, and the middle has bare places.
fade = np.clip(1.1 - np.hypot(xx - 64, yy - 64) / 52 - (blur_noise(6, 4) - 0.5) * 1.6, 0, 0.8)
noise = np.random.default_rng(3).random((128, 128)) * 0.75 + blur_noise(14, 5) * 0.35
a = np.array(dust)
a[..., 3] = (np.clip(fade * 1.6 - noise, 0, 1) * 255).astype(np.uint8)
DUST = Image.fromarray(a, 'RGBA')                  # painted into the floor further down

window = np.array(txd.decode(txd.find('sawmillcs_t', 'inwindow3')).convert('RGBA'))
window[window[..., :3].mean(2) < 186, 3] = 60     # the panes become glass, the white bars stay
p.texture('sm_win', Image.fromarray(window, 'RGBA'), plain=True)

p.texture('sm_bark', tinted(game('sawmillcs_t', 'gen_log'), (122, 88, 62), 0.8), plain=True)
for name, archive in (('corrroof_64hv', 'sawmillcs_t'), ('concretebuild64', 'sawmillcs_t'), ('gen_log_end', 'sawmillcs_t'),
                      ('keepout_64', 'sawmillcs_t'), ('electricity_64', 'sawmillcs_t'), ('mp_sawmill', 'sawmillcs_t'), ('metalic_64', 'contachou1_lae2'),
                      ('chainnet', 'properf_int'), ('a51_glass', 'a51_alpha'), ('clock64', 'dynamite'), ('cj_white_wall2', 'genintint711_1')):
    p.texture(name, like=(archive, name))
sets.glass(p)  # clear glass, not the wavy one of the game

# All papers and signs are on one sheet of 1024 x 1024. SHEET: name -> (left, top, right, bottom) in pixels.
sheet = Image.new('RGB', (1024, 1024), (128, 128, 128))
SHEET = {}


def paper(name, box, back, lines, border=None):
    """lines: (text, font, size, colour, y from the top of the box). Text that is too wide gets a smaller size."""
    x0, y0, x1, y1 = SHEET[name] = box
    d = ImageDraw.Draw(sheet)
    d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=back)
    if border:
        d.rectangle((x0 + 6, y0 + 6, x1 - 7, y1 - 7), outline=border, width=5)
    for text, face, size, colour, y in lines:
        while d.textlength(text, font=font(face, size)) > (x1 - x0) * 0.86:
            size -= 2
        d.text(((x0 + x1) / 2, y0 + y), text, font=font(face, size), fill=colour, anchor='mm')
    return d


paper('ears', (0, 0, 512, 256), (232, 196, 40), [('WEAR EAR', 'impact', 90, (20, 20, 20), 75), ('PROTECTION', 'impact', 90, (20, 20, 20), 180)], (20, 20, 20))
paper('blade', (512, 0, 1024, 256), (226, 222, 210), [('DANGER', 'impact', 92, (172, 30, 24), 68), ('KEEP HANDS CLEAR', 'arialbd', 48, (20, 20, 20), 154),
                                                     ('OF THE BLADE', 'arialbd', 48, (20, 20, 20), 210)], (172, 30, 24))
paper('smoke', (0, 256, 512, 448), (170, 34, 28), [('NO SMOKING', 'impact', 78, (240, 236, 224), 68), ('SAWDUST BURNS', 'arialbd', 40, (240, 236, 224), 144)], (240, 236, 224))
# The one joke: a chalk board.
d = paper('days', (512, 256, 1024, 576), (32, 50, 40), [('DAYS SINCE WE LOST', 'segoepr', 46, (220, 224, 214), 62), ('A FINGER', 'segoepr', 46, (220, 224, 214), 122),
                                                       ('12', 'segoepr', 120, (250, 250, 240), 228)])
d.line((585, 456, 660, 456), fill=(150, 160, 150), width=2)
d = paper('orders', (0, 448, 512, 768), (150, 112, 74), [])
notes = [('2x4 x 8ft  -  60', 'Dillimore'), ('1x6 fence  -  200', 'Blueberry'), ('4x4 posts  -  24', 'Palomino Creek'), ('beams  -  6', 'Flint farm'),
         ('pallets  -  40', 'Easter Basin'), ('planks  -  90', 'Montgomery')]
for i, (what, where) in enumerate(notes):
    x, y = 22 + (i % 3) * 160 + rng.randint(-4, 4), 466 + (i // 3) * 148 + rng.randint(-4, 4)
    d.rectangle((x, y, x + 146, y + 126), fill=(236, 232, 214) if i % 2 else (240, 214, 208))
    d.ellipse((x + 68, y + 5, x + 78, y + 15), fill=(160, 40, 30))
    for k, (text, size) in enumerate((('ORDER', 24), (what, 19), (where, 19))):
        while d.textlength(text, font=font('segoepr', size)) > 132:
            size -= 1
        d.text((x + 73, y + 36 + k * 33), text, font=font('segoepr', size), fill=(36, 40, 90), anchor='mm')
d = paper('cards', (512, 576, 768, 1024), (92, 100, 108), [('TIME CARDS', 'arialbd', 30, (236, 236, 230), 26)])
names = ('HANK', 'EARL', 'DWAYNE', 'BO', 'LUTHER', 'JEB', 'ROY', 'CLEM', 'DEL', 'WADE')
for i, name in enumerate(names):
    x, y = 528 + (i % 2) * 118, 628 + (i // 2) * 78
    d.rectangle((x + 8, y, x + 98, y + 58), fill=(228, 214, 172))
    d.text((x + 53, y + 16), name, font=font('cour', 20), fill=(30, 30, 30), anchor='mm')
    for k in range(3):
        d.line((x + 16, y + 30 + k * 8, x + 90, y + 30 + k * 8), fill=(150, 130, 100))
    d.rectangle((x, y + 40, x + 106, y + 68), fill=(62, 70, 78), outline=(30, 34, 40))
d = paper('calendar', (768, 576, 1024, 896), (238, 236, 228), [('OCTOBER 1992', 'arialbd', 30, (150, 30, 24), 110)])
photo = tinted(game('gta_tree_pine', 'sm_pinetreebit', 128), (60, 96, 50))
d.rectangle((792, 590, 1000, 668), fill=(120, 150, 170))
for x in (800, 850, 900, 950):
    sheet.paste(photo.crop((0, 0, 50, 78)), (x, 590))
for i in range(31):
    d.text((796 + (i + 4) % 7 * 34, 716 + (i + 4) // 7 * 34), str(i + 1), font=font('arial', 20), fill=(30, 30, 30), anchor='mm')
paper('office', (0, 768, 512, 896), (206, 196, 166), [('OFFICE', 'impact', 80, (50, 36, 24), 64)], (50, 36, 24))
paper('coffee', (0, 896, 512, 1024), (240, 236, 222), [('Coffee 25c - pay the jar', 'segoepr', 44, (30, 40, 90), 52), ('wash your own mug', 'segoepr', 34, (30, 40, 90), 100)])
p.texture('sm_papers', sheet)


# ------------------------------------------------------------------------------------------------------------- our meshes
class Model:
    """A mesh in the hall frame, made into one model of the place."""

    def __init__(self):
        self.set = sets.Set(p, 'hall', L(0, 0, 0), TURN - 90, 0)
        self.m = self.set.mesh

    def rect(self, axis, at, low, high, facing, texture, tile=2.0, **kw):
        """A rectangle across `axis` (0 u, 1 v, 2 h). low and high: on the other two axes, in their order."""
        a, b = [i for i in range(3) if i != axis]
        c = np.full((4, 3), at, float)
        c[:, a] = [low[0], high[0], high[0], low[0]]
        c[:, b] = [low[1], low[1], high[1], high[1]]
        n = np.zeros(3)
        n[axis] = facing
        self.m.face(c, n, texture, tile=tile, **kw)

    def paper(self, name, axis, at, middle, h, width, height, facing):
        """A paper or sign of the sheet on a wall across `axis`, readable from the side `facing`."""
        x0, y0, x1, y1 = SHEET[name]
        n = np.zeros(3)
        n[axis] = facing
        right = np.cross((0, 0, 1), n)
        c = np.zeros(3)
        c[axis], c[1 - axis], c[2] = at, middle, h
        up = np.array((0, 0, height / 2))
        ring = [c - right * width / 2 - up, c + right * width / 2 - up, c + right * width / 2 + up, c - right * width / 2 + up]
        uv = [(x0 / 1024, y1 / 1024), (x1 / 1024, y1 / 1024), (x1 / 1024, y0 / 1024), (x0 / 1024, y0 / 1024)]
        self.m.face(ring, n, 'sm_papers', uv=uv, light=1.0)

    def make(self, glass=False, night=0.62, at=(0, 0, 0)):
        part = self.m.part()
        part.night = part.night.copy()
        part.night[:, :3] = (part.day[:, :3] * night).astype(np.uint8)
        thing = p.make([part], L(*at), self.m.collision, rows=R @ B.rows)
        thing.collision.name, thing.collision.model = thing.name, thing.number
        if glass:
            thing.flags = 0x200004
        return thing


shell, stuff, clear = Model(), Model(), Model()

# ------------------------------------------------------------------------------------------------------------- the shell
m = shell.m
CONCRETE = dict(texture='concretebuild64', colour=(196, 188, 176), tile=4.0)
# The floor of the hall is one picture, 512 x 1024, so that the sawdust can be painted into the concrete.
q = [(U0, V0, 0.0), (U1, V0, 0.0), (U1, V1, 0.0), (U0, V1, 0.0)]
m.face(q, (0, 0, 1), 'sm_floor', CONCRETE['colour'], uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
shell.rect(2, 0.0, (U1, DOOR_V[0]), (OUT_U, DOOR_V[1]), 1, **CONCRETE)
for u0, u1, v0, v1 in ((U0, U1, V0, V1), (U1, OUT_U, *DOOR_V)):
    m.solid((u0, v0, -0.15), (u1, v1, 0.0), 4)
shell.rect(0, OUT_U, (DOOR_V[0], -0.1), (DOOR_V[1], 0.0), 1, **CONCRETE)
shell.rect(2, H, (U0, V0), (U1, V1), -1, 'corrroof_64hv', tile=2.5, colour=(150, 146, 140))

# The wall to the yard: boards with gaps below the windows and beside the door, plain ones above.
BOARDS = dict(texture='sm_boards', tile=2.0)


def yard_wall(v0, v1, h0, h1, texture):
    shell.rect(0, U1, (v0, h0), (v1, h1), -1, texture, tile=2.0, light=0.9)
    m.solid((U1, v0, h0), (U1 + 0.05, v1, h1))


yard_wall(V0, DOOR_V[0], 0, H, 'sm_gap')
yard_wall(*DOOR_V, DOOR_H, H, 'sm_boards')
yard_wall(DOOR_V[1], WINDOWS_V[0][0], 0, H, 'sm_gap')
yard_wall(WINDOWS_V[0][0], WINDOWS_V[1][1], 0, WINDOW_H[0], 'sm_gap')
yard_wall(WINDOWS_V[0][0], WINDOWS_V[1][1], WINDOW_H[1], H, 'sm_boards')
yard_wall(WINDOWS_V[0][1], WINDOWS_V[1][0], *WINDOW_H, 'sm_boards')
yard_wall(WINDOWS_V[1][1], V1, 0, H, 'sm_gap')
# The other three walls are the partitions to the rest of the mill.
for axis, at, span, facing in ((0, U0, (V0, V1), 1), (1, V0, (U0, U1), 1), (1, V1, (U0, U1), -1)):
    shell.rect(axis, at, (span[0], 0), (span[1], H), facing, **BOARDS)
    low, high = [U0, V0, 0], [U1, V1, H]
    low[axis], high[axis] = (at - 0.1, at) if facing > 0 else (at, at + 0.1)
    m.solid(low, high)


def reveal(v0, v1, h0, h1, u1, texture='sm_boards'):
    """The inner faces of a hole in the yard wall, from the face that the hall sees to u1."""
    shell.rect(1, v0, (U1, h0), (u1, h1), 1, texture)
    shell.rect(1, v1, (U1, h0), (u1, h1), -1, texture)
    shell.rect(2, h1, (U1, v0), (u1, v1), -1, texture)


reveal(*DOOR_V, 0, DOOR_H, OUT_U)
for v0, v1 in WINDOWS_V:
    reveal(v0, v1, *WINDOW_H, WINDOW_U)
    shell.rect(2, WINDOW_H[0], (U1, v0), (WINDOW_U, v1), 1, **BOARDS)
# The rolled up door and its guides.
STEEL = 'metalic_64'
m.rod((4.42, DOOR_V[0] - 0.15, 3.12), (4.42, DOOR_V[1] + 0.15, 3.12), 0.2, 'corrroof_64hv', (120, 120, 126), sides=10)
for v0, v1 in ((DOOR_V[0], DOOR_V[0] + 0.07), (DOOR_V[1] - 0.07, DOOR_V[1])):
    m.box((4.56, v0, 0), (5.14, v1, DOOR_H), 'concretebuild64', (146, 140, 132))
# Posts and beams of the roof, and a steel rail for the hoist.
BEAM = dict(texture='sm_boards', colour=(180, 150, 120), tile=2.0)
for v in (-9.72, -1.3, 4.815):
    m.box((U1 - 0.18, v - 0.09, 0), (U1 - 0.004, v + 0.09, H), solid=True, **BEAM)
    m.box((U0 + 0.004, v - 0.09, OFFICE_H + 0.1 if v > OFFICE_V else 0), (U0 + 0.18, v + 0.09, H), **BEAM)
    m.box((U0, v - 0.09, H - 0.3), (U1, v + 0.09, H - 0.004), **BEAM)
RAIL_V, RAIL_H = -3.6, 4.0
m.box((U0, RAIL_V - 0.07, RAIL_H), (U1, RAIL_V + 0.07, RAIL_H + 0.03), STEEL, (150, 90, 50))
m.box((U0, RAIL_V - 0.02, RAIL_H + 0.03), (U1, RAIL_V + 0.02, RAIL_H + 0.17), STEEL, (150, 90, 50))
m.box((U0, RAIL_V - 0.07, RAIL_H + 0.17), (U1, RAIL_V + 0.07, RAIL_H + 0.2), STEEL, (150, 90, 50))
for u in (-7.5, -2.0, 2.6):
    m.box((u - 0.04, RAIL_V - 0.03, RAIL_H + 0.2), (u + 0.04, RAIL_V + 0.03, H), STEEL, (90, 90, 95), skip='zZ')

# The office: a hut of boards, cream inside.
INSIDE = dict(texture='cj_white_wall2', colour=(226, 214, 182), tile=2.0)
T = 0.1


def hut_wall(axis, at, a0, a1, h0, h1):
    """A piece of the office wall across `axis` whose outer face is at `at`. The office is towards +axis for v, -axis for u."""
    inner = at - T if axis == 0 else at + T
    out = 1 if axis == 0 else -1
    shell.rect(axis, at, (a0, h0), (a1, h1), out, **BOARDS)
    shell.rect(axis, inner, (a0, h0), (a1, h1), -out, **INSIDE)
    low, high = [a0, a0, h0], [a1, a1, h1]
    low[axis], high[axis] = sorted((at, inner))
    m.solid(low, high)


wv0, wv1, wh0, wh1 = OFFICE_WINDOW
hut_wall(0, OFFICE_U, OFFICE_V, wv0, 0, OFFICE_H)
hut_wall(0, OFFICE_U, wv1, V1, 0, OFFICE_H)
hut_wall(0, OFFICE_U, wv0, wv1, 0, wh0)
hut_wall(0, OFFICE_U, wv0, wv1, wh1, OFFICE_H)
hut_wall(1, OFFICE_V, U0, OFFICE_DOOR[0], 0, OFFICE_H)
hut_wall(1, OFFICE_V, OFFICE_DOOR[1], OFFICE_U, 0, OFFICE_H)
hut_wall(1, OFFICE_V, *OFFICE_DOOR, 2.07, OFFICE_H)
# Corner post, the faces inside the two holes, frames and the flat roof.
m.box((OFFICE_U - T - 0.01, OFFICE_V - 0.012, 0), (OFFICE_U + 0.012, OFFICE_V + T + 0.01, OFFICE_H), skip='z', **BEAM)
PAINT = dict(texture=STEEL, colour=(70, 104, 84))
for v, facing in ((wv0, 1), (wv1, -1)):
    shell.rect(1, v, (OFFICE_U - T, wh0), (OFFICE_U, wh1), facing, **PAINT)
for h, facing in ((wh0, 1), (wh1, -1)):
    shell.rect(2, h, (OFFICE_U - T, wv0), (OFFICE_U, wv1), facing, **PAINT)
for u, facing in ((OFFICE_DOOR[0], 1), (OFFICE_DOOR[1], -1)):
    shell.rect(0, u, (OFFICE_V, 0), (OFFICE_V + T, 2.07), facing, **PAINT)
shell.rect(2, 2.07, (OFFICE_DOOR[0], OFFICE_V), (OFFICE_DOOR[1], OFFICE_V + T), -1, **PAINT)
for low, high in (((OFFICE_U, wv0 - 0.06, wh0 - 0.07), (OFFICE_U + 0.04, wv1 + 0.06, wh0)), ((OFFICE_U, wv0 - 0.06, wh1), (OFFICE_U + 0.03, wv1 + 0.06, wh1 + 0.06)),
                  ((OFFICE_U, wv0 - 0.06, wh0), (OFFICE_U + 0.03, wv0, wh1)), ((OFFICE_U, wv1, wh0), (OFFICE_U + 0.03, wv1 + 0.06, wh1)),
                  ((OFFICE_U - 0.07, (wv0 + wv1) / 2 - 0.025, wh0), (OFFICE_U - 0.03, (wv0 + wv1) / 2 + 0.025, wh1))):
    m.box(low, high, **PAINT)
shell.rect(2, OFFICE_H, (U0, OFFICE_V), (OFFICE_U + 0.03, V1), 1, **BOARDS)
shell.rect(2, OFFICE_H - 0.02, (U0, OFFICE_V + T), (OFFICE_U - T, V1 - 0.004), -1, **INSIDE)
m.box((OFFICE_U, OFFICE_V, OFFICE_H - 0.09), (OFFICE_U + 0.03, V1, OFFICE_H + 0.02), skip='x', **BEAM)
m.box((U0, OFFICE_V - 0.03, OFFICE_H - 0.09), (OFFICE_U + 0.03, OFFICE_V, OFFICE_H + 0.02), skip='Y', **BEAM)
# Inside, the back and end walls of the office are cream too.
shell.rect(0, U0 + 0.006, (OFFICE_V + T, 0), (V1 - 0.004, OFFICE_H - 0.02), 1, **INSIDE)
shell.rect(1, V1 - 0.006, (U0 + 0.006, 0), (OFFICE_U - T, OFFICE_H - 0.02), -1, **INSIDE)


# Lamps: cones on rods, with a bright disc. Without glows, which would show through the walls.
def lamp(u, v, h, top, radius=0.3):
    m.rod((u, v, h + 0.18), (u, v, top), 0.015, STEEL, (50, 50, 54), sides=4, caps=False)
    m.rod((u, v, h + 0.2), (u, v, h), 0.09, STEEL, (60, 100, 80), sides=10, end_radius=radius, caps=False, inside=True)
    ring = [(u + math.cos(a) * radius * 0.55, v + math.sin(a) * radius * 0.55, h + 0.07) for a in np.arange(8) * math.pi / 4]
    m.face(ring, (0, 0, -1), 'cj_white_wall2', (255, 240, 190), light=1.35)


for u in (-6.0, 1.2):
    for v in (-6.0, 1.0):
        lamp(u, v, 3.55, H)
lamp(1.2, 7.2, 3.55, H)
# Boards to the height of the desk, and the folders on a shelf.
shell.rect(0, U0 + 0.012, (OFFICE_V + T, 0), (V1 - 0.004, 0.95), 1, **BOARDS)
shell.rect(1, V1 - 0.012, (U0 + 0.012, 0), (OFFICE_U - T, 0.95), -1, **BOARDS)
m.box((U0 + 0.006, 5.0, 1.75), (U0 + 0.26, 6.5, 1.79), **BEAM)
for i, colour in enumerate(((150, 60, 48), (60, 84, 120), (60, 84, 120), (78, 108, 72), (150, 60, 48), (170, 150, 110), (60, 84, 120), (78, 108, 72))):
    m.box((U0 + 0.02, 5.08 + i * 0.1, 1.79), (U0 + 0.22, 5.165 + i * 0.1, 2.06 + 0.03 * (i % 3)), 'sm_side', colour)
# Nobody climbs through a ceiling: the top of the office and the roof of the hall are solid.
m.solid((U0, OFFICE_V, OFFICE_H - 0.02), (OFFICE_U, V1, OFFICE_H + 0.02))
m.solid((U0, V0, H), (U1, V1, H + 0.1))
lamp(-7.3, 7.2, 2.3, OFFICE_H - 0.02, 0.2)

# ------------------------------------------------------------------------------------------------------------- the saw line
m = stuff.m
SAW_U = -3.6
GREEN, DARK, YELLOW = (78, 112, 82), (58, 58, 62), (236, 186, 40)


def block(low, high):
    """Collision for a large thing. Slices inside it as well, because a turned box has only its sides for the checks."""
    m.solid(low, high)
    for axis in (0, 1):
        for at in np.arange(low[axis] + 0.3, high[axis] - 0.05, 0.3):
            a, b = list(low), list(high)
            a[axis], b[axis] = at, at + 0.02
            m.solid(a, b)


def legs(u0, u1, v0, v1, h, colour=DARK):
    for u in (u0, u1 - 0.07):
        for v in (v0, v1 - 0.07):
            m.box((u, v, 0), (u + 0.07, v + 0.07, h), STEEL, colour, skip='zZ')


def log(start, end, radius):
    m.rod(start, end, radius, 'sm_bark', sides=10, caps=False)
    a, b = np.asarray(start, float), np.asarray(end, float)
    axis = (b - a) / np.linalg.norm(b - a)
    x = np.cross(axis, (0, 0, 1))
    x /= np.linalg.norm(x)
    y = np.cross(axis, x)
    for centre, n in ((a, -axis), (b, axis)):
        angles = np.arange(10) * math.pi / 5
        m.face([centre + (x * math.cos(k) + y * math.sin(k)) * radius for k in angles], n, 'gen_log_end',
               uv=[(0.5 + 0.48 * math.cos(k), 0.5 + 0.48 * math.sin(k)) for k in angles])


# Infeed: a roller conveyor with a log on it.
for u in (SAW_U - 0.45, SAW_U + 0.39):
    m.box((u, -6.4, 0.66), (u + 0.06, -1.4, 0.8), STEEL, GREEN)
for v in np.arange(-6.2, -1.45, 0.45):
    m.rod((SAW_U - 0.4, v, 0.76), (SAW_U + 0.4, v, 0.76), 0.065, STEEL, (190, 190, 196), sides=8, caps=False)
for v0 in (-6.4, -4.0, -1.62):
    legs(SAW_U - 0.45, SAW_U + 0.45, v0, v0 + 0.14, 0.66, GREEN)
log((SAW_U, -5.2, 1.08), (SAW_U, -1.55, 1.08), 0.25)
block((SAW_U - 0.46, -6.45, 0), (SAW_U + 0.46, -1.4, 1.3))
# The saw bench: a green cabinet, a steel table with a slot and the fence along which the wood slides.
m.box((SAW_U - 0.5, -1.4, 0), (SAW_U + 0.5, 3.0, 0.8), STEEL, GREEN, skip='z')
for u0, u1 in ((SAW_U - 0.55, SAW_U - 0.03), (SAW_U + 0.03, SAW_U + 0.55)):
    m.box((u0, -1.4, 0.8), (u1, 3.0, 0.87), STEEL, (176, 178, 186))
m.box((SAW_U + 0.36, -1.3, 0.87), (SAW_U + 0.42, 2.9, 0.99), STEEL, (130, 132, 140), skip='z')
block((SAW_U - 0.55, -1.4, 0), (SAW_U + 0.55, 3.0, 1.0))
for v in (-1.1, 0.1, 1.5, 2.4):                   # vents and hatches on the side of the sawyer
    m.box((SAW_U - 0.515, v, 0.18), (SAW_U - 0.5, v + 0.5, 0.6), STEEL, DARK, skip='X')
# The blade: a disc with teeth, half above the table. It is a model of its own around its axis, because it turns during the work.
blade = Model()
BV, BH, BR = 0.8, 0.82, 0.78
ring = []
for k in range(36):
    a0 = k * math.pi / 18
    for a, r in ((a0, BR * 0.9), (a0 + 0.05, BR), (a0 + 0.13, BR * 0.92)):
        ring.append((0.0, r * math.cos(a), r * math.sin(a)))
for i, q in enumerate(ring):
    w = ring[(i + 1) % len(ring)]
    for n in ((1, 0, 0), (-1, 0, 0)):
        blade.m.face([(0, 0, 0), q, w], n, STEEL, (196, 200, 212), tile=1.5, light=0.95)
for k in range(5):  # the slots in the steel, which also show that it turns
    a = k * math.pi * 0.4
    along, across = np.array((0, math.cos(a), math.sin(a))), np.array((0, -math.sin(a), math.cos(a))) * 0.012
    for side in (-1, 1):
        at = np.array((side * 0.004, 0, 0))
        blade.m.face([at + along * 0.45 - across, at + along * 0.66 - across, at + along * 0.66 + across, at + along * 0.45 + across], (side, 0, 0), STEEL, (44, 46, 52), light=0.9)
m.rod((SAW_U - 0.04, BV, 0.95), (SAW_U + 0.04, BV, 0.95), 0.16, STEEL, DARK, sides=10)
# The guard: a yellow hood over the teeth, held by an arm from a post behind the fence.
arc = np.linspace(math.radians(18), math.radians(162), 9)
for a0, a1 in zip(arc, arc[1:]):
    q = [(BV + r * math.cos(a), BH + r * math.sin(a)) for r in (0.84, 0.98) for a in (a0, a1)]
    for u, n in ((SAW_U - 0.11, -1), (SAW_U + 0.11, 1)):
        m.face([(u, *q[0]), (u, *q[1]), (u, *q[3]), (u, *q[2])], (n, 0, 0), STEEL, YELLOW, tile=1.0)
    mid = (a0 + a1) / 2
    for i, j, s in ((2, 3, 1), (0, 1, -1)):
        m.face([(SAW_U - 0.11, *q[i]), (SAW_U + 0.11, *q[i]), (SAW_U + 0.11, *q[j]), (SAW_U - 0.11, *q[j])], (0, s * math.cos(mid), s * math.sin(mid)), STEEL, YELLOW, tile=1.0)
m.box((SAW_U + 0.42, BV - 0.06, 0.87), (SAW_U + 0.54, BV + 0.06, 1.92), STEEL, YELLOW, skip='z')
m.box((SAW_U + 0.1, BV - 0.04, 1.8), (SAW_U + 0.42, BV + 0.04, 1.88), STEEL, YELLOW, skip='X')
# Motor and belt on the side away from the sawyer.
m.rod((SAW_U + 0.55, 1.9, 0.35), (SAW_U + 0.95, 1.9, 0.35), 0.24, STEEL, (60, 90, 120), sides=10)
m.rod((SAW_U + 0.56, BV, 0.55), (SAW_U + 0.66, BV, 0.55), 0.2, STEEL, DARK, sides=10)
for h0, h1 in ((0.75, 0.59), (0.35, 0.11)):
    m.face([(SAW_U + 0.61, BV, h0), (SAW_U + 0.61, 1.9, h1), (SAW_U + 0.61, 1.9, h1 + 0.05), (SAW_U + 0.61, BV, h0 + 0.05)], (1, 0, 0), STEEL, (30, 30, 32))
block((SAW_U + 0.55, 0.55, 0), (SAW_U + 1.0, 2.2, 0.8))
# The control desk of the sawyer, beside the bench and before the blade.
CU = SAW_U - 0.95
m.box((CU - 0.14, -0.55, 0), (CU + 0.14, -0.25, 0.95), STEEL, GREEN, skip='z', solid=True)
m.box((CU - 0.2, -0.65, 0.95), (CU + 0.2, -0.15, 1.05), STEEL, DARK)
m.rod((CU, -0.5, 1.05), (CU - 0.1, -0.5, 1.33), 0.018, STEEL, sides=6)
m.rod((CU - 0.1, -0.5, 1.31), (CU - 0.11, -0.5, 1.39), 0.035, STEEL, (30, 30, 30), sides=8)
m.rod((CU, -0.27, 1.05), (CU, -0.27, 1.1), 0.05, STEEL, (200, 30, 26), sides=10)
# Outfeed: a belt with sawn boards.
for u in (SAW_U - 0.46, SAW_U + 0.4):
    m.box((u, 3.0, 0.68), (u + 0.06, 6.6, 0.84), STEEL, GREEN)
m.box((SAW_U - 0.4, 3.0, 0.76), (SAW_U + 0.4, 6.6, 0.8), STEEL, (34, 34, 36))
for v in (3.0, 6.6):
    m.rod((SAW_U - 0.4, v, 0.78), (SAW_U + 0.4, v, 0.78), 0.07, STEEL, DARK, sides=8)
for v0 in (4.3, 6.4):
    legs(SAW_U - 0.46, SAW_U + 0.46, v0, v0 + 0.14, 0.68, GREEN)
WOODEN = dict(texture='sm_side', tile=1.0, faces={'y': {'texture': 'sm_ends'}, 'Y': {'texture': 'sm_ends'}})
m.box((SAW_U - 0.3, 3.3, 0.8), (SAW_U - 0.06, 6.3, 0.88), **WOODEN)
m.box((SAW_U + 0.04, 3.9, 0.8), (SAW_U + 0.28, 6.5, 0.88), **WOODEN)
block((SAW_U - 0.46, 3.0, 0), (SAW_U + 0.46, 6.65, 0.95))


# ------------------------------------------------------------------------------------------------------------- wood
def stack(u0, v0, u1, v1, layers, along='v'):
    """Sawn boards in layers, with small sticks between the layers."""
    tall = 0.19
    for i in range(layers):
        h = 0.1 + i * (tall + 0.035)
        j = 0.0 if i == 0 else rng.uniform(-0.06, 0.06)
        if along == 'v':
            faces = {'y': {'texture': 'sm_ends'}, 'Y': {'texture': 'sm_ends'}}
            low, high = (u0, v0 + j, h), (u1, v1 + j, h + tall)
        else:
            faces = {'x': {'texture': 'sm_ends'}, 'X': {'texture': 'sm_ends'}}
            low, high = (u0 + j, v0, h), (u1 + j, v1, h + tall)
        m.box(low, high, 'sm_side', tile=1.0, faces=faces, skip='z' if i == 0 else '')
    for t in (0.12, 0.5, 0.88):                    # the sticks, the lowest ones on the floor
        for i in range(layers):
            h = i * (tall + 0.035) + 0.1
            h0 = 0 if i == 0 else h - 0.035
            if along == 'v':
                v = v0 + (v1 - v0) * t
                m.box((u0 + 0.01, v - 0.05, h0), (u1 - 0.01, v + 0.05, h), 'sm_boards', (150, 120, 90), skip='zZ')
            else:
                u = u0 + (u1 - u0) * t
                m.box((u - 0.05, v0 + 0.01, h0), (u + 0.05, v1 - 0.01, h), 'sm_boards', (150, 120, 90), skip='zZ')
    block((u0, v0, 0), (u1, v1, 0.1 + layers * 0.225))


stack(-9.3, -5.3, -8.1, -2.3, 6)
stack(-9.3, -1.6, -8.1, 1.4, 4)
stack(-9.35, 1.9, -8.15, 4.3, 7)
stack(-3.4, -9.75, -0.4, -8.95, 5, along='u')
stack(0.2, -9.75, 2.9, -8.95, 3, along='u')
stack(-2.35, 3.4, -1.35, 6.0, 3)
stack(1.7, -0.3, 2.8, 2.5, 3)
# The log deck: logs on two skids, ready for the infeed.
for v in (-8.7, -6.0):
    m.box((-7.5, v - 0.1, 0), (-4.9, v + 0.1, 0.18), STEEL, (130, 80, 46), skip='z')
for u, r in ((-7.1, 0.3), (-6.46, 0.34), (-5.78, 0.3), (-5.2, 0.27)):
    log((u, -9.4 + rng.uniform(0, 0.3), 0.18 + r), (u, -5.3 + rng.uniform(-0.3, 0.3), 0.18 + r), r)
for u, r in ((-6.75, 0.27), (-6.1, 0.29)):
    log((u, -9.1, 0.98), (u, -5.6, 0.98), r)
m.box((-4.92, -8.7, 0.18), (-4.86, -8.6, 0.55), STEEL, (130, 80, 46))
m.box((-4.92, -6.1, 0.18), (-4.86, -6.0, 0.55), STEEL, (130, 80, 46))
block((-7.5, -9.6, 0), (-4.85, -5.1, 1.25))


# ------------------------------------------------------------------------------------------------------------- on the walls
def nail(v, h):
    m.box((U1 - 0.05, v - 0.008, h - 0.008), (U1 - 0.002, v + 0.008, h + 0.008), STEEL, DARK, skip='X')


def glove(v, h):
    """A leather glove that hangs from its cuff, fingers down."""
    leather = dict(texture='sm_leather', tile=0.3)
    u0, u1 = U1 - 0.055, U1 - 0.012
    m.box((u0, v - 0.05, h - 0.09), (u1, v + 0.05, h), **leather)
    m.box((u0 - 0.004, v - 0.065, h - 0.2), (u1, v + 0.065, h - 0.09), **leather)
    for i, long in enumerate((0.085, 0.105, 0.11, 0.095)):
        x = v - 0.065 + i * 0.034
        m.box((u0, x, h - 0.2 - long), (u1, x + 0.028, h - 0.2), **leather)
    m.box((u0, v + 0.065, h - 0.23), (u1, v + 0.095, h - 0.12), **leather)
    m.box((u0 - 0.007, v - 0.052, h - 0.07), (u1, v + 0.052, h - 0.03), STEEL, (150, 40, 34))     # the band of the cuff


def earmuffs(v, h, colour):
    previous = None
    for a in np.linspace(0, math.pi, 7):
        q = (U1 - 0.07, v + 0.1 * math.cos(a), h - 0.13 + 0.12 * math.sin(a))
        if previous:
            m.rod(previous, q, 0.012, STEEL, DARK, sides=4, caps=False)
        previous = q
    for side in (-1, 1):
        m.rod((U1 - 0.07, v + side * 0.07, h - 0.17), (U1 - 0.07, v + side * 0.14, h - 0.17), 0.072, STEEL, colour, sides=10)


for v, colour in ((0.45, (210, 50, 30)), (0.95, (240, 180, 30)), (1.45, (210, 50, 30))):
    nail(v, 1.75)
    earmuffs(v, 1.75, colour)
for v in (2.0, 2.45, 2.9):
    nail(v, 1.62)
    glove(v - 0.075, 1.6)
    glove(v + 0.085, 1.57)
m.box((U1 - 0.02, 0.2, 1.78), (U1 - 0.003, 3.15, 1.86), 'sm_boards', (150, 120, 90), skip='X')
stuff.paper('ears', 0, U1 - 0.012, 3.95, 1.62, 1.0, 0.5, -1)
stuff.paper('smoke', 0, U1 - 0.012, -9.2, 1.9, 0.9, 0.34, -1)
# The time clock and the rack with the cards, right of the door.
m.box((U1 - 0.14, -1.9, 1.25), (U1 - 0.004, -1.55, 1.75), STEEL, (84, 92, 100), skip='X')
ring = [(U1 - 0.142, -1.725 + 0.12 * s, 1.55 + 0.12 * t) for s, t in ((1, -1), (-1, -1), (-1, 1), (1, 1))]
m.face(ring, (-1, 0, 0), 'clock64', uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
m.box((U1 - 0.155, -1.77, 1.3), (U1 - 0.14, -1.68, 1.33), STEEL, (20, 20, 20), skip='X')
stuff.paper('cards', 0, U1 - 0.02, -0.8, 1.45, 0.62, 1.085, -1)
# Signs on the far walls.
m.face([(U0 + 0.01, v, h) for v, h in ((-1.0, 2.9), (1.6, 2.9), (1.6, 4.1), (-1.0, 4.1))], (1, 0, 0), 'mp_sawmill', uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
stuff.paper('blade', 0, U0 + 0.012, -0.6, 2.2, 1.3, 0.65, 1)
stuff.paper('days', 0, U0 + 0.012, 1.0, 2.15, 1.05, 0.66, 1)
for u, name in ((-7.4, 'electricity_64'), (3.6, 'keepout_64')):
    ring = [(u + 0.3 * s, V0 + 0.012, 2.1 + 0.3 * t) for s, t in ((1, -1), (-1, -1), (-1, 1), (1, 1))]
    m.face(ring, (0, 1, 0), name, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
stuff.paper('smoke', 1, V0 + 0.012, -1.9, 2.2, 1.2, 0.45, 1)
# The office sign over its door, the order slips and the calendar inside.
stuff.paper('office', 1, OFFICE_V - 0.04, -6.15, 2.3, 0.8, 0.2, -1)
m.box((-8.9, V1 - 0.04, 1.05), (-7.3, V1 - 0.008, 2.05), 'sm_boards', (120, 90, 60), skip='Y')
stuff.paper('orders', 1, V1 - 0.043, -8.1, 1.55, 1.5, 0.94, -1)
stuff.paper('calendar', 1, V1 - 0.035, -6.3, 1.65, 0.45, 0.56, -1)
stuff.paper('office', 0, OFFICE_U + 0.042, 9.3, 1.7, 0.6, 0.15, 1)

# The coffee corner under the windows: two chairs and a small table with the machine.
TOP = 0.76
m.box((3.95, 8.15, TOP - 0.05), (4.55, 9.15, TOP), 'sm_boards', (190, 150, 110), solid=False)
legs(3.97, 4.53, 8.18, 9.12, TOP - 0.05, DARK)
block((3.95, 8.15, 0), (4.55, 9.15, TOP))
stuff.paper('coffee', 0, U1 - 0.012, 8.65, 1.45, 0.8, 0.2, -1)
for v, colour in ((8.5, (220, 220, 214)), (8.72, (60, 90, 150)), (8.94, (170, 60, 40))):
    m.rod((4.1, v, TOP), (4.1, v, TOP + 0.1), 0.04, STEEL, colour, sides=8)


def chair(u, v, back=1):
    """A plain wooden chair. back: the side of its back along u, 1 for the yard wall or -1."""
    wooden = dict(texture='sm_boards', colour=(205, 160, 115), tile=1.0)
    m.box((u - 0.22, v - 0.22, 0.43), (u + 0.22, v + 0.22, 0.47), **wooden)
    for x in (u - 0.21, u + 0.16):
        for y in (v - 0.21, v + 0.16):
            m.box((x, y, 0), (x + 0.05, y + 0.05, 0.43), skip='zZ', **wooden)
    for y in (v - 0.21, v + 0.16):
        m.box((u + 0.195 * back - 0.025, y, 0.47), (u + 0.195 * back + 0.025, y + 0.05, 0.92), skip='z', **wooden)
    m.box((u + 0.195 * back - 0.02, v - 0.22, 0.7), (u + 0.195 * back + 0.02, v + 0.22, 0.9), **wooden)


for v in (6.0, 7.1):
    chair(4.2, v)
chair(-9.05, 5.55, back=-1)  # in the office, with its back to the wall
block((3.98, 5.78, 0), (4.44, 6.22, 0.9))
block((3.98, 6.88, 0), (4.44, 7.32, 0.9))
block((-9.27, 5.33, 0), (-8.83, 5.77, 0.9))
block((-7.9, 7.9, 0), (-7.3, 8.5, 0.9))
# A chain hoist on the rail, with the hook over the infeed, and spare chains on the wall.
m.box((-3.85, RAIL_V - 0.14, RAIL_H - 0.22), (-3.35, RAIL_V + 0.14, RAIL_H), STEEL, YELLOW)


def chain(a, b, width=0.13):
    a, b = np.asarray(a, float), np.asarray(b, float)
    long = np.linalg.norm(b - a)
    along = (b - a) / long
    first = np.cross(along, (0, 1, 0) if abs(along[1]) < 0.9 else (1, 0, 0))
    first /= np.linalg.norm(first)
    for side in (first, np.cross(along, first)):
        half = side * width / 2
        for n in (np.cross(along, side), -np.cross(along, side)):
            clear.m.face([a - half, a + half, b + half, b - half], n, 'chainnet', (170, 170, 178),
                         uv=[(0, 0), (0.5, 0), (0.5, long / 0.3), (0, long / 0.3)], light=1.0)


chain((-3.6, RAIL_V, 2.75), (-3.6, RAIL_V, RAIL_H - 0.22))
# The hook: its block, the shank and the bend.
m.box((-3.68, RAIL_V - 0.09, 2.55), (-3.52, RAIL_V + 0.09, 2.77), STEEL, YELLOW)
bend = [(0.0, 2.55), (0.0, 2.42), (0.09, 2.34), (0.11, 2.24), (0.05, 2.17), (-0.05, 2.17), (-0.1, 2.25)]
for (x0, z0), (x1, z1) in zip(bend, bend[1:]):
    m.rod((-3.6 + x0, RAIL_V, z0), (-3.6 + x1, RAIL_V, z1), 0.028, STEEL, DARK, sides=6)
# Spare chains, each a loop on two nails of a bar.
for u in (-1.5, -0.75):
    loop = [(u + 0.25 - 0.22 * math.cos(a), V0 + 0.07, 3.3 - 1.05 * max(math.sin(a), 0.0) ** 0.8) for a in np.linspace(0, math.pi, 9)]
    for a, b in zip(loop, loop[1:]):
        chain(a, b, 0.09)
    m.box((u - 0.03, V0, 3.28), (u + 0.53, V0 + 0.09, 3.34), STEEL, DARK, skip='y')


# Sawdust: patches on the floor, and heaps where the broom left it.
game_concrete = game('sawmillcs_t', 'concretebuild64', 64)
WIDE, DEEP = 512, 1024
per_u, per_v = WIDE / (U1 - U0), DEEP / (V1 - V0)
tile = game_concrete.resize((round(CONCRETE['tile'] * per_u), round(CONCRETE['tile'] * per_v)), Image.LANCZOS)
floor = Image.new('RGB', (WIDE, DEEP))
for x in range(0, WIDE, tile.width):
    for y in range(0, DEEP, tile.height):
        floor.paste(tile, (x, y))


def patch(u, v, radius):
    long = rng.uniform(1.0, 1.7)
    # The floor is darkened by its colour in the game, so the dust is made lighter here by as much.
    lift = 0.82 * 255 / np.array(CONCRETE['colour'], float)
    d = np.asarray(DUST, float).copy()
    d[..., :3] = (d[..., :3] * lift).clip(0, 255)
    d[..., 3] = (d[..., 3] * 1.7).clip(0, 255)
    size = (max(2, round(2 * radius * long * per_u)), max(2, round(2 * radius / long * 1.3 * per_v)))
    d = Image.fromarray(d.astype(np.uint8), 'RGBA').resize(size, Image.BILINEAR).rotate(rng.uniform(0, 360), expand=True)
    floor.paste(d, (round((u - U0) * per_u - d.width / 2), round((v - V0) * per_v - d.height / 2)), d)
    # Loose chips around the patch, sharp ones, so that it does not look like a stain.
    draw = ImageDraw.Draw(floor)
    for _ in range(int(260 * radius)):
        x = (u - U0 + rng.gauss(0, radius * 0.6)) * per_u
        y = (v - V0 + rng.gauss(0, radius * 0.6)) * per_v
        shade = rng.uniform(0.75, 1.15)
        draw.rectangle((x, y, x + rng.randint(0, 2), y + rng.randint(0, 1)), tuple(int(min(255, c * shade)) for c in (216, 180, 124)))


for u, v, r in ((-2.6, 0.9, 1.5), (-4.6, 1.6, 1.3), (-2.9, -2.6, 0.9), (-4.4, -4.2, 1.0), (-1.6, 2.6, 1.0), (-3.0, 6.9, 1.1), (-8.0, -4.0, 1.1),
                (-7.6, 1.8, 1.0), (1.2, -8.6, 1.0), (-8.6, -9.0, 0.9), (3.9, -9.2, 0.8), (0.4, -1.2, 0.8), (2.0, 3.5, 0.6)):
    patch(u, v, r)
p.texture('sm_floor', floor, plain=True)


def heap(u, v, radius, tall):
    m.rod((u, v, 0), (u, v, tall), radius, 'sm_saw', sides=9, end_radius=0.03, caps=False)


heap(-2.55, 0.9, 0.55, 0.3)
heap(-4.55, 2.2, 0.35, 0.18)
heap(-9.0, -9.3, 0.7, 0.4)
heap(-8.3, -9.55, 0.4, 0.2)
heap(4.1, -9.35, 0.5, 0.28)
# The broom that made them.
m.rod((3.75, -9.62, 0.08), (3.6, -9.86, 1.35), 0.018, 'sm_boards', (190, 150, 110), sides=6)
m.box((3.52, -9.68, 0.0), (3.98, -9.56, 0.1), 'sm_boards', (120, 90, 60))

shell_model = shell.make()
stuff_model = stuff.make()
WORK = (7, 12, 13, 17)  # the hours of the saw, as those of the sawyer below
moving.turn(p, blade.make(at=(SAW_U, BV, BH)), 'x', 1300, WORK)
music.machine(p, 'saw', L(SAW_U, BV, 1.0), WORK, volume=0.45, reach=24, doors=[L(5.0, (DOOR_V[0] + DOOR_V[1]) / 2)])
clear_model = clear.make(glass=True)

# ------------------------------------------------------------------------------------------------------------- the windows
glass = Model()
for v0, v1 in WINDOWS_V:
    u = 4.9
    for a, b in ((v0, (v0 + v1) / 2), ((v0 + v1) / 2, v1)):
        q = [(u, a, WINDOW_H[0]), (u, b, WINDOW_H[0]), (u, b, WINDOW_H[1]), (u, a, WINDOW_H[1])]
        glass.m.face(q, (1, 0, 0), 'sm_win', uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=0.72)
        glass.m.face(q, (-1, 0, 0), 'sm_win', uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=0.72)   # the bars seen from inside
    glass.m.solid((u - 0.02, v0, WINDOW_H[0]), (u + 0.02, v1, WINDOW_H[1]), 45)
u = OFFICE_U - T / 2
q = [(u, OFFICE_WINDOW[0], OFFICE_WINDOW[2]), (u, OFFICE_WINDOW[1], OFFICE_WINDOW[2]), (u, OFFICE_WINDOW[1], OFFICE_WINDOW[3]), (u, OFFICE_WINDOW[0], OFFICE_WINDOW[3])]
glass.m.face(q, (1, 0, 0), 'a51_glass', uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
glass.m.solid((u - 0.02, OFFICE_WINDOW[0], OFFICE_WINDOW[2]), (u + 0.02, OFFICE_WINDOW[1], OFFICE_WINDOW[3]), 45)
glass.make(glass=True)

# ------------------------------------------------------------------------------------------------------------- furniture of the game


def game_model(number, u, v, h, front, spin_to=None):
    """A model of the game with the middle of its footprint at (u, v), its lowest point at h, and its front (-y) towards
    `front` degrees of the hall frame."""
    thing = p.add(number, L(u, v, h))
    thing.rows = sets.turn(front + 90) @ R @ B.rows
    points = np.vstack([q.v for q in thing.parts]) @ sets.turn(front + 90)
    low, high = points.min(0), points.max(0)
    mid = (low + high) / 2
    thing.position = W(u - mid[0], v - mid[1], h - low[2])
    return thing


p.model(game_model(2008, -8.0, 9.25, 0, 270))      # the desk of the foreman, our own copy so that it is not drawn late
game_model(1663, -7.6, 8.2, 0, 90)
game_model(2197, -9.0, 8.9, 0, 0)
game_model(2197, -9.0, 8.15, 0, 0)
game_model(1235, -5.55, 9.3, 0, 180)
game_model(2500, 4.28, 8.35, TOP, 180)
game_model(2690, 4.52, -2.15, 0.55, 180)
game_model(2228, -8.6, -9.72, 0, 90)
game_model(1235, 4.15, 4.2, 0, 180)

# The door of the office, hinged on the left for someone who comes from the hall, and opening into the office.
office_door = p.door('dark', L(OFFICE_DOOR[0] - 0.03, OFFICE_V + 0.05, 0.0), TURN)

# ------------------------------------------------------------------------------------------------------------- the building
parts = []
for q in B.parts:
    # The painted roller door and the wall behind it.
    q = cut.part(q, (4.3, DOOR_V[0], -1.0), (5.5, DOOR_V[1], DOOR_H), **cut_frame(B))
    # The painted windows. Their white bars come back in the glass model, with clear panes between them.
    for v0, v1 in WINDOWS_V:
        q = cut.part(q, (4.4, v0, WINDOW_H[0]), (5.4, v1, WINDOW_H[1]), only=lambda i, q=q: q.texture(i) == 'inwindow3', **cut_frame(B))
    parts.append(q)
solid = cut.collision(B.collision, (4.3, DOOR_V[0], -0.5), (5.5, DOOR_V[1], DOOR_H), **cut_frame(B))
for v0, v1 in WINDOWS_V:
    solid = cut.collision(solid, (4.4, v0, WINDOW_H[0]), (5.4, v1, WINDOW_H[1]), **cut_frame(B))
p.change_building(parts, solid)
B = p.building

# ------------------------------------------------------------------------------------------------------------- the zone


def opening(low, high, axis):
    """Like p.opening, for the hall frame."""
    p.openings.append({'low': low, 'high': high, 'axis': axis, 'rows': R @ B.rows, 'origin': ORIGIN})


opening((U1, DOOR_V[0], 0.0), (5.09, DOOR_V[1], DOOR_H), 0)
for v0, v1 in WINDOWS_V:
    opening((U1, v0, WINDOW_H[0]), (WINDOW_U, v1, WINDOW_H[1]), 0)


def space():
    """The hall for the add-on, which keeps wild plants out. The one of Place would follow the axes of the building."""
    x, y, _ = W((U0 + U1) / 2, (V0 + V1) / 2)
    return [float(x), float(y), float(TURN), (U1 - U0) / 2 + 0.4, (V1 - V0) / 2 + 0.4, FLOOR_Z - 1.5, FLOOR_Z + H + 0.4]


p.space = space
centre = W((U0 + U1) / 2, (V0 + V1) / 2)
p.ini = '''[Indoor.SawmillAngelPine]
; a hall that never had an enex; the box is turned with the walls
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
Rotation=%.1f
NameText=Angel Pine Sawmill
Sky=4
Windows=1
''' % (centre[0] - (U1 - U0) / 2 - 0.2, centre[1] - (V1 - V0) / 2 - 0.1, FLOOR_Z - 1, centre[0] + (U1 - U0) / 2 + 0.3, centre[1] + (V1 - V0) / 2 + 0.1,
       FLOOR_Z + H + 0.3, TURN)

# ------------------------------------------------------------------------------------------------------------- the people
h = life.Home(p)


def spot(name, point, u, v, look, action):
    """look: the direction of the person in the hall frame."""
    x, y, z = L(u, v)
    h.spot(name, point, (x, y), tuple((np.array([*look, 0.0]) @ R)[:2]), action, z)


for name, u, v in (('street', 7.4, -5.5), ('door', 3.2, -5.5), ('aisle', 0.6, -1.0), ('north', 0.6, 4.6), ('table', 3.0, 6.6), ('end', -0.4, 7.9),
                   ('behind', -4.5, 7.6), ('gap', -4.5, 4.0), ('westsaw', -5.6, 3.4), ('log', -5.6, -2.6), ('officedoor', -6.15, 3.8), ('office', -6.15, 5.6),
                   ('desk', -6.5, 7.2), ('stacks', -0.4, 4.6)):
    h.point(name, *L(u, v))
h.link('street', 'door', 'aisle', 'north', 'table')
h.link('north', 'end', 'behind', 'gap', 'westsaw', 'log')
h.link('westsaw', 'officedoor', 'office', 'desk')
h.link('north', 'stacks')
spot('saw', 'westsaw', -5.05, -0.45, (1, 0), 'look')
spot('deck', 'log', -4.6, -3.6, (-0.6, -1), 'stand')
spot('boards', 'stacks', -0.6, 4.7, (-1, 0), 'stand')
spot('orders', 'desk', -6.4, 8.6, (0, 1), 'look')
spot('paper', 'office', -9.05, 5.55, (1, 0), 'sit')
spot('chair_a', 'table', 4.2, 6.0, (-1, 0), 'eat')
spot('chair_b', 'table', 4.2, 7.1, (-1, 0), 'eat')
spot('gate', 'door', 3.3, -3.2, (1, -0.25), 'stand')
h.away(*L(10.0, -18.0, -0.08))
h.away(*L(17.0, 6.0, -0.08))
h.away_during('DRIV6')
h.person(27, 'man', {7: 'saw', 12: 'chair_b', 13: 'saw', 17: 'out'})          # the sawyer
h.person(260, 'man', {7: 'deck', 10: 'boards', 12: 'chair_a', 13: 'deck', 15: 'boards', 18: 'out'})
h.person(159, 'man', {8: 'orders', 11: 'paper', 14: 'orders', 17: 'out'})      # the foreman
h.person(71, 'man', {19: 'gate', 23: 'chair_a', 1: 'gate', 3: 'chair_b', 5: 'gate', 6: 'out'})  # the night guard

# ------------------------------------------------------------------------------------------------------------- what must work
p.street = W(7.4, -5.5, 0.3)
p.goals = {name: W(u, v, 0.1) for name, u, v in (
    ('inside the door', 3.0, -5.5), ('in the aisle', 0.6, -1.0), ('at the chairs', 3.0, 6.6), ('at the controls of the saw', -5.0, -1.0),
    ('at the log deck', -4.6, -4.4), ('in the office', -6.9, 6.8), ('at the stacks', -7.3, 0.0), ('behind the outfeed', -0.4, 7.9))}
EYES = [W(u, v, q) for u, v, q in ((2.0, -5.5, 1.7), (1.0, 0.0, 1.7), (1.0, 6.0, 1.7), (-6.0, -2.0, 1.7), (-5.5, 2.0, 1.7), (-7.0, 6.5, 1.7),
                                   (-1.0, -7.0, 1.7), (3.5, 8.8, 1.7), (-2.0, 7.5, 2.4))]
DOORS = ()
p.explain('slit: the wall is open near (-200', 'pictures at a flat angle past the edge of a new window: the wall is 45 degrees off the axes and slightly slanted, '
          'and the reveals reach the outer face, so this is the view through the window itself')
p.explain('inwindow3 is still painted glass', 'the windows of the neighbouring halls of the same building, behind solid walls of ours')

# ------------------------------------------------------------------------------------------------------------- pictures
VIEWS = {  # name: (eye, target) in the hall frame
    'yard': ((17.0, -11.0, 2.3), (4.9, -2.0, 1.8)),
    'door': ((7.5, -6.5, 1.7), (-4.0, -1.0, 1.0)),
    'from_north': ((3.6, 9.0, 3.2), (-5.0, -3.0, 0.3)),
    'from_south': ((3.6, -8.0, 3.0), (-5.0, 3.0, 0.5)),
    'saw': ((-0.2, -2.4, 1.8), (-4.2, 1.0, 0.9)),
    'sawyer': ((-6.6, -2.6, 1.7), (-3.2, 1.5, 1.0)),
    'logs': ((-1.0, -4.0, 1.9), (-7.0, -8.5, 0.6)),
    'yardwall': ((-1.5, 1.0, 1.7), (4.6, 0.4, 1.5)),
    'windows': ((-4.0, 3.0, 1.7), (4.6, 6.5, 2.4)),
    'office': ((-1.8, 6.2, 1.7), (-7.5, 7.0, 1.2)),
    'in_office': ((-5.5, 5.2, 1.7), (-8.6, 9.0, 0.9)),
    'far_wall': ((-2.0, 0.0, 1.8), (-9.5, 0.2, 1.8)),
    'door_in': ((-2.0, -3.0, 1.7), (4.8, -5.8, 1.4)),
    'window_out': ((13.0, 3.0, 1.7), (4.9, 4.8, 3.3)),
}


def pictures(names, size=(800, 500)):
    return [scene.picture(p.things(), W(*VIEWS[n][0]), W(*VIEWS[n][1]), size, 80) for n in names]


def contact(images, columns=2):
    w, h_ = images[0].size
    out = Image.new('RGB', (w * columns, h_ * ((len(images) + columns - 1) // columns)))
    for i, im in enumerate(images):
        out.paste(im, (w * (i % columns), h_ * (i // columns)))
    return out


if __name__ == '__main__':
    folder = p.save()
    if 'pictures' not in sys.argv[1:]:
        problems = sets.clashes(p) + p.check(EYES, DOORS) + h.check()
        print('\n'.join(problems) or 'every check passed')
        folder = p.save()
    print(folder)
    contact(pictures(('door', 'from_north', 'saw', 'office'))).save(os.path.join(folder, 'progress.png'))
    contact(pictures(list(VIEWS))).save(os.path.join(folder, 'views.png'))
    top = W((U0 + U1) / 2, 0, 26)
    plan = [scene.picture(p.things(), top, W((U0 + U1) / 2, 0.01, 0), (800, 800), 50, cut=FLOOR_Z + q, collision=c) for q, c in ((2.4, False), (1.0, True))]
    contact(plan).save(os.path.join(folder, 'plan.png'))
