"""Pruitt Printing, a job printer in a workshop unit of the yards in the north-east of Las Venturas (model vgnhseing112).

Dolores Pruitt prints wedding invitations, chapel flyers, menus and raffle tickets. She loves her father's treadle press. Today
four hundred invitations came off the press with "Deception to follow", and the bride is at the counter.

The unit is the part of the long building with the three windows and a door: x 5.35 to 16.05 of the model. In front are the
table where couples choose their cards and the counter; behind the counter is the workshop. Everything is in the frame of the
building model: x runs east along the front, y north, into the building."""
import copy
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import moving
import pictures
import scene
import sets
import txd
from place import Place

p = Place('PrintShopRoca', 'vgnhseing112', (2380, 2761), 19260)

F = -3.52                     # our floor, a step above the pavement at -3.58
CEIL = F + 4.05               # above the tops of the painted windows
WEST, EAST = 5.62, 15.82
OUTER, FRONT, BACK = 0.01, 0.2, 7.55   # the outer face of the front wall, its inner face, the back wall
GLASS_Y = 0.11
# The three painted windows and the painted door of the texture of the building, measured in it.
PANES = ((6.80, 8.02), (8.60, 9.82), (10.39, 11.61))
SILL, HEAD = F + 1.40, F + 3.68
DOOR = (12.745, 14.185)
DOOR_HEAD, TRANSOM = F + 2.39, F + 2.84

INK, CREAM, PAPER = (44, 40, 60), (236, 228, 204), (246, 242, 230)
TEAL, RUST, GREEN = (46, 104, 100), (158, 62, 44), (58, 86, 66)


# ------------------------------------------------------------------------------------------------ textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def worn(picture, seed, amount=1.0):
    rng = np.random.default_rng(seed)
    a = np.asarray(picture.convert('RGB'), float)
    h, w = a.shape[:2]
    stains = np.asarray(Image.fromarray(rng.integers(0, 255, (9, 9), np.uint8)).resize((w, h), Image.BICUBIC), float)
    a = a + (stains[..., None] - 128) * 0.1 * amount + rng.normal(0, 4 * amount, (h, w, 1))
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def centred(d, x, y, text, f, fill, widest):
    while d.textlength(text, font=f) > widest:
        f = ImageFont.truetype(f.path, f.size - 1)
    d.text((x, y), text, font=f, fill=fill, anchor='mm')


def card_picture(size, lines, ground=PAPER, border=None, seed=1, amount=0.5):
    """A printed or written card. lines: (y, text, size, font, colour)."""
    im = Image.new('RGB', size, ground)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((7, 7, size[0] - 8, size[1] - 8), outline=border, width=5)
        d.rectangle((17, 17, size[0] - 18, size[1] - 18), outline=border, width=2)
    for y, text, points, face, colour in lines:
        centred(d, size[0] / 2, y, text, font(points, face), colour, size[0] * 0.86)
    return worn(im, seed, amount)


def floor_front():
    """Old square linoleum tiles, cream and teal."""
    im = Image.new('RGB', (256, 256))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(4)
    for i in range(4):
        for j in range(4):
            base = np.array((104, 132, 124) if (i + j) % 2 else (192, 182, 154)) + rng.integers(-6, 6)
            d.rectangle((i * 64, j * 64, i * 64 + 63, j * 64 + 63), fill=tuple(int(v) for v in base))
            d.line((i * 64, j * 64, i * 64 + 63, j * 64), fill=(108, 106, 92))
            d.line((i * 64, j * 64, i * 64, j * 64 + 63), fill=(108, 106, 92))
    return worn(im, 5, 2.0)


def floor_shop():
    """Sealed concrete with ink spots."""
    im = Image.new('RGB', (256, 256), (128, 124, 116))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(6)
    for _ in range(90):
        x, y, s = rng.integers(8, 244), rng.integers(8, 244), rng.integers(1, 4)
        colour = ((60, 56, 70), (84, 74, 66), (100, 60, 56), (60, 78, 92))[rng.integers(4)]
        d.ellipse((x, y, x + s, y + s), fill=colour)
    return worn(im, 7, 2.6)


def block_wall():
    """Painted concrete blocks, 1.6 m x 0.8 m in the picture."""
    im = Image.new('RGB', (256, 128), (214, 208, 188))
    d = ImageDraw.Draw(im)
    for row in range(4):
        y = row * 32
        d.line((0, y, 255, y), fill=(176, 170, 152), width=2)
        for x in range(0 if row % 2 else 32, 256, 64):
            d.line((x, y, x, y + 31), fill=(176, 170, 152), width=2)
    return worn(im, 8, 1.2)


def sign_outside():
    im = Image.new('RGB', (1024, 160), (238, 232, 212))
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, 1017, 153), outline=RUST, width=8)
    centred(d, 512, 60, 'PRUITT PRINTING', font(84, 'georgiab'), INK, 940)
    centred(d, 512, 124, 'WEDDING CARDS  \u00b7  FLYERS  \u00b7  MENUS  \u00b7  SINCE 1961', font(34, 'arialbd'), TEAL, 940)
    return worn(im, 9, 1.0)


def misprint():
    return card_picture((256, 192), [(34, 'Mr. & Mrs. R. Dunn', 20, 'georgiai', INK), (60, 'invite you to the wedding of', 17, 'georgia', INK),
                                     (90, 'Tammy & Wade', 30, 'georgiab', RUST), (122, 'June the 6th, 1992', 18, 'georgia', INK),
                                     (156, 'Deception to follow', 23, 'georgiai', INK)], border=(150, 128, 90), seed=10)


def chapel_flyer():
    """A flyer that she printed for the chapel of the old strip, with a photograph of the real one."""
    im = Image.new('RGB', (256, 384), (232, 214, 226))
    d = ImageDraw.Draw(im)
    centred(d, 128, 30, 'MARRIED BY', font(30, 'georgiab'), (112, 46, 110), 230)
    centred(d, 128, 64, 'SUNDOWN', font(40, 'georgiab'), (112, 46, 110), 230)
    photo = pictures.photo((2425.0, 1290.0, 14.0), (2448.0, 1292.0, 14.0), (232, 196), fov=50)
    im.paste(photo, (12, 90))
    centred(d, 128, 312, 'The white chapel', font(26, 'georgiai'), INK, 230)
    centred(d, 128, 346, 'Open all night  \u00b7  $40', font(22), INK, 230)
    return worn(im, 11, 0.6)


def menu_card():
    return card_picture((256, 384), [(40, "DOT'S LUNCH", 34, 'georgiab', GREEN), (90, 'Ham and eggs   2.25', 20, 'cour', INK),
                                     (130, 'Club sandwich   3.10', 20, 'cour', INK), (170, 'Patty melt   2.80', 20, 'cour', INK),
                                     (210, 'Bowl of chili   1.60', 20, 'cour', INK), (250, 'Pie, a slice   1.10', 20, 'cour', INK),
                                     (290, 'Coffee   0.50', 20, 'cour', INK), (340, 'No checks', 20, 'georgiai', RUST)], (238, 228, 196), GREEN, 12)


def raffle():
    return card_picture((256, 128), [(30, 'SPRING RAFFLE', 30, 'arialbd', (30, 30, 34)), (66, 'First prize: a chest freezer', 18, 'arial', INK),
                                     (98, 'No. 004417   $1', 22, 'cour', RUST)], (240, 208, 90), (60, 50, 30), 13)


def business_cards():
    im = Image.new('RGB', (256, 256), (92, 66, 50))
    for k, (name, trade, ground) in enumerate((('LOU BRANDT', 'Pool cleaning', PAPER), ('V. ORTEGA', 'Notary public', (214, 228, 236)),
                                               ('BIG EARL', 'Tows day and night', (244, 222, 150)), ('J. KIMURA', 'Piano lessons', PAPER))):
        card = card_picture((240, 56), [(18, name, 20, 'georgiab', INK), (42, trade, 15, 'georgiai', INK)], ground, seed=20 + k, amount=0.3)
        im.paste(card, (8, 8 + 62 * k))
    return im


def price_list():
    im = Image.new('RGB', (512, 384), (40, 58, 50))
    d = ImageDraw.Draw(im)
    chalk = (236, 234, 220)
    centred(d, 256, 44, 'WHAT IT COSTS', font(46, 'segoeprb'), chalk, 470)
    for k, (what, price) in enumerate((('100 invitations', '$34'), ('500 flyers', '$22'), ('Business cards', '$18'),
                                       ('Menus, each', '40c'), ('Raffle books', '$6'), ('RUSH', 'double'))):
        y = 108 + k * 46
        d.text((44, y), what, font=font(30, 'segoepr'), fill=chalk, anchor='lm')
        d.text((468, y), price, font=font(30, 'segoepr'), fill=(240, 212, 130), anchor='rm')
    return worn(im, 14, 0.7)


def job_board():
    """The jobs of the week on cork, in her handwriting."""
    im = Image.new('RGB', (512, 320), (166, 128, 86))
    im = worn(im, 15, 3.0)
    notes = (('MON', "Dot's menus x80", (246, 238, 170)), ('TUE', 'chapel flyers 500', PAPER), ('WED', 'raffle books - Elks', (220, 236, 210)),
             ('TODAY 4 PM', 'DUNN wedding x400', (244, 208, 200)), ('FRI', 'ink!  call Sal', PAPER), ('SAT', 'CLOSED - fishing', (214, 228, 236)))
    for k, (day, what, ground) in enumerate(notes):
        note = card_picture((150, 120), [(34, day, 22, 'segoeprb', RUST), (78, what, 20, 'segoepr', INK)], ground, seed=30 + k, amount=0.3)
        mask = Image.new('L', note.size, 255)
        angle = (4, -3, 2, -5, 3, -2)[k]
        note, mask = note.rotate(angle, expand=True), mask.rotate(angle, expand=True)
        at = (14 + (k % 3) * 166, 16 + (k // 3) * 152)
        im.paste(note, at, mask)
        ImageDraw.Draw(im).ellipse((at[0] + 70, at[1] + 6, at[0] + 82, at[1] + 18), fill=(170, 40, 40))
    return im


def calendar():
    im = Image.new('RGB', (256, 384), PAPER)
    d = ImageDraw.Draw(im)
    photo = pictures.photo((2250.0, 2640.0, 60.0), (2500.0, 2500.0, 15.0), (236, 150), radius=300)
    im.paste(photo, (10, 10))
    centred(d, 128, 185, 'JUNE 1992', font(30, 'georgiab'), INK, 230)
    for n in range(30):
        x, y = 26 + ((n + 1) % 7) * 34, 222 + ((n + 1) // 7) * 28
        d.text((x, y), str(n + 1), font=font(17), fill=INK, anchor='mm')
        if n + 1 == 6:
            d.ellipse((x - 14, y - 13, x + 14, y + 13), outline=(190, 30, 30), width=3)
    centred(d, 128, 368, 'PRUITT PRINTING', font(17, 'georgiab'), RUST, 230)
    return worn(im, 16, 0.4)


def album():
    """Two pages of the book of samples."""
    im = Image.new('RGB', (512, 320), (62, 44, 40))
    left = card_picture((236, 296), [(60, 'Together with', 22, 'georgiai', INK), (110, 'JUNE & CARL', 30, 'georgiab', TEAL),
                                     (160, 'request the honour', 20, 'georgia', INK), (190, 'of your presence', 20, 'georgia', INK),
                                     (250, 'No. 14', 18, 'arial', INK)], border=TEAL, seed=41, amount=0.3)
    right = card_picture((236, 296), [(70, 'Join us as', 22, 'georgiai', INK), (125, 'ROSA & LUIS', 30, 'georgiab', RUST),
                                      (175, 'say "I do"', 24, 'georgiai', INK), (250, 'No. 15', 18, 'arial', INK)], (250, 236, 226), RUST, 42, 0.3)
    im.paste(left, (12, 12))
    im.paste(right, (264, 12))
    return im


def open_card():
    return card_picture((256, 128), [(46, 'OPEN', 62, 'arialbd', (180, 30, 30)), (100, 'Mon - Fri  8 to 6', 24, 'arial', INK)], PAPER, (180, 30, 30), 43)


def stock_label():
    im = Image.new('RGB', (128, 64), (182, 150, 108))
    d = ImageDraw.Draw(im)
    d.rectangle((30, 14, 98, 50), fill=PAPER)
    centred(d, 64, 26, 'COTTON BOND', font(12), INK, 64)
    centred(d, 64, 40, '500 sheets', font(11, 'arial'), INK, 64)
    return worn(im, 44, 1.0)


def texture(name, picture, **options):
    size = tuple(1 << math.ceil(math.log2(n)) for n in picture.size)
    p.texture(name, picture if size == picture.size else picture.resize(size, Image.LANCZOS), **options)


texture('ps_floor', floor_front(), plain=True)
texture('ps_concrete', floor_shop(), plain=True)
texture('ps_block', block_wall(), plain=True)
texture('ps_sign', sign_outside())
texture('ps_oops', misprint())
texture('ps_chapel', chapel_flyer())
texture('ps_menu', menu_card())
texture('ps_raffle', raffle())
texture('ps_cards', business_cards())
texture('ps_prices', price_list())
texture('ps_jobs', job_board())
texture('ps_calendar', calendar())
texture('ps_album', album())
texture('ps_photo', worn(pictures.photo((2350.0, 2720.0, 16.0), (2390.0, 2778.0, 13.0), (256, 192), radius=250, fov=55, old=True), 45, 0.5), plain=True)
texture('ps_open', open_card())
texture('ps_ream', stock_label())


# ------------------------------------------------------------------------------------------------ the building
def open_the_building():
    """Cut the windows and the door out of the front wall, and the room out of the solid collision of the building."""
    holes = [((a, -0.3, SILL), (b, 0.3, HEAD)) for a, b in PANES] + [((DOOR[0], -0.3, F - 0.1), (DOOR[1], 0.3, TRANSOM))]
    parts = []
    for q in p.building.parts:
        for low, high in holes:
            q = cut.part(q, low, high)
        parts.append(q)
    solid = cut.collision(p.building.collision, (WEST - 0.05, -1.0, F - 0.3), (EAST + 0.05, BACK, CEIL))
    solid.name, solid.model = p.building.collision.name, p.building.collision.model
    p.change_building(parts=parts, collision=solid)


# ------------------------------------------------------------------------------------------------ the shell of the room
open_the_building()
base = sets.Set(p, 'room', (0, 0, 0), -90, 0)  # its frame is the frame of the building
m = base.mesh
glass = sets.Set(p, 'glass', (0, 0, 0), -90, 0).mesh
WHITE, STEEL, WOOD, LEATHER = sets.WHITE, sets.STEEL, sets.WOOD, sets.LEATHER


def box(low, high, texture=WHITE, colour=(255, 255, 255), solid=False, **options):
    m.box(low, high, texture, colour, solid=solid, **options)


def card(name, at, facing, width, height, tilt=0, frame=None):
    """A sign or paper flat on a wall. at: its middle, on the face of the wall."""
    n = np.array((facing[0], facing[1], 0.0))
    across = np.cross((0, 0, 1), n)
    a = math.radians(tilt)
    right = across * math.cos(a) + np.array((0, 0, 1)) * math.sin(a)
    up = np.array((0, 0, 1)) * math.cos(a) - across * math.sin(a)
    at = np.array(at, float)
    corners = lambda w, h, out: [at + n * out + right * x * w / 2 + up * z * h / 2 for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    if frame:
        m.face(corners(width + 0.07, height + 0.07, 0.008), n, WOOD, frame)
    m.face(corners(width, height, 0.014), n, name, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])


def flat(name, x, y, z, width, depth, turned=0):
    """A paper that lies flat. It reads upright for someone who stands south of it; turned: degrees counter-clockwise from that."""
    a = math.radians(turned)
    right, far = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
    at = np.array((x, y, z), float)
    corners = [at + right * i * width / 2 + far * j * depth / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.face(corners, (0, 0, 1), name, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.05)


def upright(axis, at, low, high, facing, texture, colour=(255, 255, 255), tile=1.6):
    """An upright rectangle at `at` of the axis 0 (x) or 1 (y). low, high: (other axis, z)."""
    other = 1 - axis
    q = np.zeros((4, 3))
    q[:, axis] = at
    q[:, other] = (low[0], high[0], high[0], low[0])
    q[:, 2] = (low[1], low[1], high[1], high[1])
    n = np.zeros(3)
    n[axis] = facing
    m.face(q, n, texture, colour, tile)


def walls():
    dado = F + 1.15
    for axis, at, span, facing in ((0, WEST, (FRONT, BACK), 1), (0, EAST, (FRONT, BACK), -1), (1, BACK, (WEST, EAST), -1)):
        cuts = np.linspace(*span, max(2, math.ceil((span[1] - span[0]) / 2.8) + 1))
        for a, b in zip(cuts, cuts[1:]):
            upright(axis, at, (a, F), (b, dado), facing, 'ps_block', (138, 168, 158))
            upright(axis, at, (a, dado), (b, CEIL), facing, 'ps_block')
    # The front wall with its holes.
    holes = [(a, b, SILL, HEAD) for a, b in PANES] + [(DOOR[0], DOOR[1], F, TRANSOM)]
    cuts = sorted({WEST, EAST, *[c for h in holes for c in h[:2]]})
    for a, b in zip(cuts, cuts[1:]):
        bands = [(F, CEIL)]
        for h0, h1, z0, z1 in holes:
            if h0 <= (a + b) / 2 <= h1:
                bands = [(lo, hi) for low, high in bands for lo, hi in ((low, min(high, z0)), (max(low, z1), high)) if hi - lo > 0.001]
        for low, high in bands:
            if low < dado:
                upright(1, FRONT, (a, low), (b, min(high, dado)), 1, 'ps_block', (138, 168, 158))
            if high > dado:
                upright(1, FRONT, (a, max(low, dado)), (b, high), 1, 'ps_block')
            m.solid((a, OUTER, low), (b, FRONT, high))
    # The sides of the holes, and the painted steel frames.
    frame = (176, 178, 180)
    for h0, h1, z0, z1 in holes:
        for x, towards in ((h0, 1), (h1, -1)):
            m.face([(x, OUTER, z0), (x, FRONT, z0), (x, FRONT, z1), (x, OUTER, z1)], (towards, 0, 0), WHITE, (196, 196, 190))
        m.face([(h0, OUTER, z1), (h1, OUTER, z1), (h1, FRONT, z1), (h0, FRONT, z1)], (0, 0, -1), WHITE, (180, 180, 176))
        m.face([(h0, OUTER, z0), (h1, OUTER, z0), (h1, FRONT, z0), (h0, FRONT, z0)], (0, 0, 1), WHITE if z0 > F + 1 else STEEL, (206, 204, 196))
    for a, b in PANES:
        for low, high in (((a, 0.07, SILL), (a + 0.04, 0.15, HEAD)), ((b - 0.04, 0.07, SILL), (b, 0.15, HEAD)),
                          ((a + 0.04, 0.07, SILL), (b - 0.04, 0.15, SILL + 0.04)), ((a + 0.04, 0.07, HEAD - 0.04), (b - 0.04, 0.15, HEAD))):
            box(low, high, WHITE, frame)
        glass.face([(a + 0.04, GLASS_Y, SILL + 0.04), (b - 0.04, GLASS_Y, SILL + 0.04), (b - 0.04, GLASS_Y, HEAD - 0.04),
                    (a + 0.04, GLASS_Y, HEAD - 0.04)], (0, -1, 0), 'a51_glass', (205, 225, 225), 2.0)
        m.solid((a, 0.08, SILL), (b, 0.14, HEAD))
        box((a - 0.05, FRONT, SILL - 0.05), (b + 0.05, FRONT + 0.09, SILL - 0.002), WHITE, (222, 218, 204))
    # Over the door: a bar, and a pane of glass above it.
    a, b = DOOR
    box((a, OUTER + 0.004, DOOR_HEAD), (b, FRONT, DOOR_HEAD + 0.08), STEEL, (150, 152, 156), solid=True)
    glass.face([(a, GLASS_Y, DOOR_HEAD + 0.08), (b, GLASS_Y, DOOR_HEAD + 0.08), (b, GLASS_Y, TRANSOM), (a, GLASS_Y, TRANSOM)], (0, -1, 0),
               'a51_glass', (205, 225, 225), 2.0)
    m.solid((a, 0.08, DOOR_HEAD + 0.08), (b, 0.14, TRANSOM))
    # Collision of the other walls, behind their faces.
    m.solid((WEST - 0.1, FRONT, F), (WEST, BACK, CEIL))
    m.solid((EAST, FRONT, F), (EAST + 0.1, BACK, CEIL))
    m.solid((WEST, BACK, F), (EAST, BACK + 0.1, CEIL))


def floor_and_ceiling():
    for y0, y1, name in ((FRONT, 3.62, 'ps_floor'), (3.62, BACK, 'ps_concrete')):
        xs, ys = np.linspace(WEST, EAST, 5), np.linspace(y0, y1, 3)
        for a, b in zip(xs, xs[1:]):
            for c, d in zip(ys, ys[1:]):
                m.face([(a, c, F), (b, c, F), (b, d, F), (a, d, F)], (0, 0, 1), name, tile=1.6 if name == 'ps_floor' else 2.4)
    m.face([(WEST, OUTER, F), (EAST, OUTER, F), (EAST, FRONT, F), (WEST, FRONT, F)], (0, 0, 1), STEEL, (170, 170, 170))
    m.solid((WEST, OUTER, F - 0.1), (EAST, BACK, F))
    box((WEST, 3.59, F), (EAST, 3.65, F + 0.008), STEEL, (170, 170, 170), skip='z')
    xs, ys = np.linspace(WEST, EAST, 5), np.linspace(FRONT, BACK, 4)
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(ys, ys[1:]):
            m.face([(a, c, CEIL), (b, c, CEIL), (b, d, CEIL), (a, d, CEIL)], (0, 0, -1), WHITE, (198, 196, 188), 2.0)
    m.solid((WEST, FRONT, CEIL), (EAST, BACK, CEIL + 0.05))
    for y in (2.6, 5.3):  # steel beams of the unit
        box((WEST, y - 0.09, CEIL - 0.2), (EAST, y + 0.09, CEIL), STEEL, (112, 122, 128), skip='Z')


def lamp(x, y):
    """A long lamp that hangs on two chains."""
    z = F + 3.05
    for dx in (-0.55, 0.55):
        m.rod((x + dx, y, z + 0.09), (x + dx, y, CEIL), 0.008, STEEL, (90, 90, 90), sides=4, caps=False)
    box((x - 0.7, y - 0.17, z), (x + 0.7, y + 0.17, z + 0.09), STEEL, (170, 182, 172), skip='z')
    m.face([(x - 0.7, y - 0.17, z), (x + 0.7, y - 0.17, z), (x + 0.7, y + 0.17, z), (x - 0.7, y + 0.17, z)], (0, 0, -1), WHITE,
           (255, 252, 232), light=1.35)


# ------------------------------------------------------------------------------------------------ furniture
def chair(x, y, towards, colour=RUST):
    """A chair. towards: the direction in which the person on it looks, a unit step along x or y."""
    fx, fy = towards
    for dx in (-0.18, 0.18):
        for dy in (-0.18, 0.18):
            box((x + dx - 0.022, y + dy - 0.022, F), (x + dx + 0.022, y + dy + 0.022, F + 0.43), WOOD, (170, 130, 95), skip='zZ')
    box((x - 0.22, y - 0.22, F + 0.43), (x + 0.22, y + 0.22, F + 0.48), LEATHER, colour, fit=True)
    bx, by = x - fx * 0.2, y - fy * 0.2
    wide, thin = (0.21, 0.022) if fy else (0.022, 0.21)
    for side in (-1, 1):
        px, py = bx + side * 0.19 * abs(fy), by + side * 0.19 * abs(fx)
        box((px - 0.022, py - 0.022, F + 0.48), (px + 0.022, py + 0.022, F + 0.94), WOOD, (170, 130, 95), skip='z')
    for low in (0.62, 0.8):
        box((bx - wide * 0.85, by - thin * 0.8 if fy else by - thin * 0.85, F + low),
            (bx + wide * 0.85, by + thin * 0.8 if fy else by + thin * 0.85, F + low + 0.12), LEATHER, colour, fit=True)
    m.solid((x - 0.22, y - 0.22, F), (x + 0.22, y + 0.22, F + 0.48))
    m.solid((bx - wide, by - thin, F + 0.48), (bx + wide, by + thin, F + 0.94))


TABLE = (8.0, 1.5)


def consultation():
    """The table where couples choose their cards: the book of samples lies towards the chair on the west."""
    x, y = TABLE
    m.rod((x, y, F), (x, y, F + 0.04), 0.26, STEEL, (80, 80, 84), sides=10)
    m.rod((x, y, F + 0.04), (x, y, F + 0.72), 0.05, STEEL, (80, 80, 84), sides=8, caps=False)
    box((x - 0.42, y - 0.48, F + 0.72), (x + 0.42, y + 0.48, F + 0.76), WOOD, (214, 176, 128))
    m.solid((x - 0.42, y - 0.48, F), (x + 0.42, y + 0.48, F + 0.76))
    chair(x - 0.74, y, (1, 0))
    chair(x + 0.74, y, (-1, 0))
    flat('ps_album', x - 0.13, y - 0.04, F + 0.764, 0.6, 0.38, -90)  # upright for the west chair
    for k, (dx, dy, turned) in enumerate(((0.22, 0.28, -80), (0.24, -0.3, -103))):
        flat(('ps_oops', 'ps_cards')[k], x + dx, y + dy, F + 0.762 + 0.001 * k, 0.21, 0.16, turned)
    m.rod((x + 0.28, y + 0.03, F + 0.76), (x + 0.28, y + 0.03, F + 0.86), 0.04, WHITE, (230, 226, 214), sides=8)  # a coffee cup


def samples():
    """The west wall of the front: framed work of the shop."""
    x = WEST
    card('ps_chapel', (x, 0.95, F + 1.72), (1, 0), 0.62, 0.93, frame=(96, 68, 46))
    card('ps_menu', (x, 1.78, F + 1.72), (1, 0), 0.54, 0.81, frame=(96, 68, 46))
    card('ps_cards', (x, 2.56, F + 1.95), (1, 0), 0.55, 0.55, frame=(96, 68, 46))
    card('ps_raffle', (x, 2.56, F + 1.33), (1, 0), 0.55, 0.3, tilt=3)
    card('ps_prices', (x, 1.6, F + 2.85), (1, 0), 1.4, 1.02, frame=(120, 88, 58))
    # A sill of the dado with stacks of finished flyers.
    box((x, 0.6, F + 1.08), (x + 0.14, 3.0, F + 1.11), WOOD, (190, 150, 108), solid=True)
    for y, h in ((0.85, 0.06), (1.25, 0.03), (2.1, 0.08), (2.7, 0.045)):
        box((x + 0.02, y - 0.1, F + 1.11), (x + 0.12, y + 0.1, F + 1.11 + h), WHITE, (240, 232, 210))


COUNTER = (8.9, 11.9, 3.0, 3.62)
TOP = F + 1.05


def counter():
    x0, x1, y0, y1 = COUNTER
    box((x0, y0 + 0.08, F + 0.08), (x1, y1 - 0.34, TOP - 0.05), WOOD, (178, 134, 92))
    box((x0 + 0.03, y0 + 0.12, F), (x1 - 0.03, y1 - 0.36, F + 0.08), STEEL, (80, 80, 84))
    for k in range(5):  # raised panels towards the customers
        a = x0 + k * (x1 - x0) / 5
        box((a + 0.08, y0 + 0.055, F + 0.18), (a + (x1 - x0) / 5 - 0.08, y0 + 0.08, TOP - 0.16), WOOD, (208, 164, 114), skip='Y')
    for x in (x0, x1 - 0.05):  # the ends of the shelf on the side of Dolores
        box((x, y1 - 0.34, F), (x + 0.05, y1 - 0.02, TOP - 0.05), WOOD, (178, 134, 92))
    box((x0, y1 - 0.34, F + 0.5), (x1, y1 - 0.04, F + 0.53), WOOD, (178, 134, 92))
    for k, x in enumerate((9.15, 9.6, 10.9, 11.35)):
        box((x, y1 - 0.3, F + 0.53), (x + 0.3, y1 - 0.08, F + 0.63 + 0.05 * (k % 2)), WHITE, (232, 224, 200))
    box((x0 - 0.04, y0, TOP - 0.05), (x1 + 0.04, y1, TOP), WOOD, (222, 188, 142))
    m.solid((x0 - 0.04, y0, F), (x1 + 0.04, y1, TOP))
    base.occupies((x0, y0, 0), (x1, y1, TOP))
    base.game(2369, 11.45, y1 - 0.22, TOP)  # the keys of the till are towards Dolores
    # The bad cards: the open box, its lid and one card turned to the bride.
    box((9.55, 3.2, TOP), (9.95, 3.5, TOP + 0.08), WHITE, (188, 154, 110))
    flat('ps_oops', 9.75, 3.35, TOP + 0.085, 0.34, 0.26, 4)
    box((9.06, 3.17, TOP), (9.46, 3.47, TOP + 0.035), WHITE, (176, 142, 100))
    flat('ps_oops', 10.25, 3.16, TOP + 0.003, 0.3, 0.225, -7)
    # A bell and a jar of pencils.
    m.rod((10.85, 3.14, TOP), (10.85, 3.14, TOP + 0.055), 0.07, WHITE, (226, 188, 92), sides=10, end_radius=0.035)
    m.rod((10.85, 3.14, TOP + 0.055), (10.85, 3.14, TOP + 0.085), 0.012, WHITE, (240, 240, 236), sides=6)
    m.rod((8.98, 3.12, TOP), (8.98, 3.12, TOP + 0.1), 0.04, WHITE, TEAL, sides=8)
    for dx, dy in ((0.0, 0.01), (0.015, -0.01), (-0.015, 0.0)):
        m.rod((8.98 + dx / 3, 3.12 + dy / 3, TOP + 0.05), (8.98 + dx * 2, 3.12 + dy * 2, TOP + 0.19), 0.005, WHITE, (230, 180, 60), sides=4)


def flyer_stand():
    """Beside the door, on the east wall: paper and colours to choose from."""
    x = EAST
    for z in (0.55, 0.95, 1.35, 1.75):
        box((x - 0.3, 1.0, F + z), (x, 2.6, F + z + 0.03), WOOD, (186, 144, 100))
        for k, y in enumerate(np.arange(1.08, 2.5, 0.29)):
            colour = ((246, 242, 230), (244, 210, 200), (206, 226, 236), (240, 224, 150), (214, 232, 206))[(k + int(z * 5)) % 5]
            box((x - 0.27, y, F + z + 0.03), (x - 0.03, y + 0.22, F + z + 0.07 + 0.025 * ((k * 3 + int(z * 7)) % 4)), WHITE, colour)
    for y in (1.0, 2.57):
        box((x - 0.3, y, F), (x, y + 0.03, F + 1.81), WOOD, (160, 120, 82))
    m.solid((x - 0.3, 1.0, F), (x, 2.6, F + 1.81))
    base.occupies((x - 0.3, 1.0, 0), (x, 2.6, F + 1.8))
    card('ps_raffle', (x, 3.2, F + 1.8), (-1, 0), 0.6, 0.3, tilt=-3)
    card('ps_calendar', (x, 4.1, F + 1.75), (-1, 0), 0.46, 0.69)
    

def offset_press():
    """The small offset press against the back wall. The operator stands south of it: paper in on the west, printed sheets out on
    the east."""
    x0, x1, y0, y1 = 6.25, 8.75, 6.2, 7.15
    body = (84, 112, 100)
    box((x0 + 0.55, y0, F + 0.1), (x1 - 0.5, y1, F + 1.0), STEEL, body)
    for x in (x0 + 0.6, x1 - 0.67):
        for y in (y0 + 0.04, y1 - 0.12):
            box((x, y, F), (x + 0.08, y + 0.08, F + 0.1), STEEL, (50, 50, 52), skip='zZ')
    # Two towers with the rollers between their side plates.
    for x in (x0 + 0.65, x0 + 1.4):
        box((x, y0 + 0.08, F + 1.0), (x + 0.5, y0 + 0.16, F + 1.55), STEEL, body)
        box((x, y1 - 0.16, F + 1.0), (x + 0.5, y1 - 0.08, F + 1.55), STEEL, body)
        for k, (dx, z, r, colour) in enumerate(((0.14, 1.15, 0.11, (190, 192, 196)), (0.36, 1.27, 0.09, (40, 38, 44)),
                                                (0.2, 1.42, 0.07, (150, 44, 40) if x > x0 + 1 else (40, 60, 120)))):
            m.rod((x + dx, y0 + 0.16, F + z), (x + dx, y1 - 0.16, F + z), r, STEEL, colour, sides=10)
    # The control panel on the side of the operator.
    box((x0 + 1.2, y0 - 0.04, F + 0.68), (x0 + 1.75, y0, F + 0.95), STEEL, (60, 62, 66), skip='Y')
    for k, colour in enumerate(((60, 190, 80), (200, 50, 40), (220, 200, 90))):
        box((x0 + 1.27 + 0.15 * k, y0 - 0.065, F + 0.77), (x0 + 1.34 + 0.15 * k, y0 - 0.04, F + 0.84), WHITE, colour, skip='Y')
    # The feeder with its pile, and the delivery tray.
    box((x0, y0 + 0.12, F + 0.1), (x0 + 0.55, y1 - 0.12, F + 0.6), STEEL, (110, 114, 118))
    box((x0 + 0.04, y0 + 0.18, F + 0.6), (x0 + 0.5, y1 - 0.18, F + 0.95), WHITE, PAPER)
    m.face([(x0 + 0.5, y0 + 0.18, F + 0.96), (x0 + 0.68, y0 + 0.18, F + 1.1), (x0 + 0.68, y1 - 0.18, F + 1.1), (x0 + 0.5, y1 - 0.18, F + 0.96)],
           (-0.6, 0, 0.8), STEEL, (180, 182, 186))
    box((x1 - 0.5, y0 + 0.12, F + 0.72), (x1, y1 - 0.12, F + 0.76), STEEL, (110, 114, 118))
    box((x1 - 0.44, y0 + 0.2, F + 0.76), (x1 - 0.06, y1 - 0.2, F + 0.83), WHITE, (244, 214, 224))
    flat('ps_chapel', x1 - 0.25, (y0 + y1) / 2, F + 0.832, 0.3, 0.45)
    for y in (y0 + 0.13, y1 - 0.16):
        box((x1 - 0.05, y, F + 0.1), (x1 - 0.02, y + 0.03, F + 0.72), STEEL, (80, 80, 84))
    m.solid((x0, y0, F), (x1, y1, F + 1.55))
    base.occupies((x0, y0 - 0.02, 0), (x1, y1, F + 1.5))


PRESS = (6.9, 4.9)


def platen_press():
    """Her father's treadle press. She stands east of it. The flywheel is a model of its own, because it turns."""
    x, y = PRESS
    iron, brass = (46, 44, 48), (196, 156, 80)
    for dy in (-0.28, 0.24):
        box((x - 0.35, y + dy, F), (x + 0.35, y + dy + 0.05, F + 0.08), STEEL, iron)
        box((x - 0.22, y + dy, F + 0.08), (x - 0.14, y + dy + 0.05, F + 0.95), STEEL, iron)
        box((x + 0.12, y + dy, F + 0.08), (x + 0.2, y + dy + 0.05, F + 0.75), STEEL, iron)
    box((x - 0.26, y - 0.23, F + 0.55), (x + 0.2, y + 0.24, F + 0.75), STEEL, iron)
    # The bed stands upright at the west, the platen leans towards her.
    box((x - 0.26, y - 0.28, F + 0.75), (x - 0.12, y + 0.29, F + 1.32), STEEL, iron)
    box((x - 0.12, y - 0.18, F + 0.9), (x - 0.1, y + 0.19, F + 1.2), STEEL, (150, 150, 154))
    low, high = (x + 0.02, F + 0.78), (x + 0.22, F + 1.08)
    for lift, side, colour in ((0.0, (0.8, 0, -0.55), iron), (0.02, (-0.8, 0, 0.55), (170, 170, 174))):
        m.face([(low[0], y - 0.22, low[1] + lift), (high[0], y - 0.22, high[1] + lift), (high[0], y + 0.23, high[1] + lift), (low[0], y + 0.23, low[1] + lift)],
               side, STEEL, colour)
    for at, side in ((y - 0.22, (0, -1, 0)), (y + 0.23, (0, 1, 0))):  # the edges of the slab, or one looks into it
        m.face([(low[0], at, low[1]), (high[0], at, high[1]), (high[0], at, high[1] + 0.02), (low[0], at, low[1] + 0.02)], side, STEEL, iron)
    for (px, pz), side in ((low, (-0.55, 0, -0.8)), (high, (0.55, 0, 0.8))):
        m.face([(px, y - 0.22, pz), (px, y + 0.23, pz), (px, y + 0.23, pz + 0.02), (px, y - 0.22, pz + 0.02)], side, STEEL, iron)
    m.face([(x + 0.075, y - 0.12, F + 0.89), (x + 0.185, y - 0.12, F + 1.055), (x + 0.185, y + 0.12, F + 1.055), (x + 0.075, y + 0.12, F + 0.89)],
           (-0.8, 0, 0.55), 'ps_oops')  # the sheet on the platen
    m.face([(x + 0.074, y - 0.12, F + 0.89), (x + 0.184, y - 0.12, F + 1.055), (x + 0.184, y + 0.12, F + 1.055), (x + 0.074, y + 0.12, F + 0.89)],
           (0.8, 0, -0.55), WHITE, PAPER)
    m.rod((x - 0.19, y, F + 1.32), (x - 0.19, y, F + 1.4), 0.17, STEEL, (120, 122, 128), sides=12)  # the ink disc
    m.rod((x - 0.19, y, F + 1.4), (x - 0.19, y, F + 1.405), 0.15, WHITE, (30, 26, 34), sides=12)
    box((x + 0.28, y - 0.16, F + 0.12), (x + 0.5, y + 0.16, F + 0.15), STEEL, brass)  # the treadle
    m.rod((x, y - 0.36, F + 0.72), (x, y - 0.24, F + 0.72), 0.04, STEEL, brass, sides=8)
    m.solid((x - 0.35, y - 0.3, F), (x + 0.3, y + 0.3, F + 1.4))
    base.occupies((x - 0.35, y - 0.42, 0), (x + 0.5, y + 0.3, F + 1.4))


def flywheel():
    x, y = PRESS
    wheel = sets.Set(p, 'wheel', (x, y - 0.38, F + 0.72), -90, 0)
    part = sets.Mesh(wheel)
    iron = (52, 50, 56)
    ring = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)]
    for (ax, az), (bx, bz) in zip(ring, ring[1:]):
        for side, depth in ((-1, -0.025), (1, 0.025)):
            part.face([(0.4 * ax, depth, 0.4 * az), (0.4 * bx, depth, 0.4 * bz), (0.32 * bx, depth, 0.32 * bz), (0.32 * ax, depth, 0.32 * az)],
                      (0, side, 0), STEEL, iron)
        out = np.array((ax + bx, 0, az + bz)) / 2
        part.face([(0.4 * ax, -0.025, 0.4 * az), (0.4 * bx, -0.025, 0.4 * bz), (0.4 * bx, 0.025, 0.4 * bz), (0.4 * ax, 0.025, 0.4 * az)],
                  out, STEEL, (110, 108, 114))
        part.face([(0.32 * ax, -0.025, 0.32 * az), (0.32 * bx, -0.025, 0.32 * bz), (0.32 * bx, 0.025, 0.32 * bz), (0.32 * ax, 0.025, 0.32 * az)],
                  -out, STEEL, iron)
    for k in range(3):
        a = k * math.pi / 3
        end = np.array((math.cos(a), 0, math.sin(a))) * 0.33
        part.rod(-end, end, 0.022, STEEL, (150, 44, 40), sides=5, caps=False)
    part.rod((0, -0.04, 0), (0, 0.04, 0), 0.06, STEEL, (196, 156, 80), sides=8)
    return p.make([part.part()], (x, y - 0.38, F + 0.72), name='ps_flywheel')


CUT = (12.35, 14.15, 5.45, 6.35)


def cutting_table():
    """The table with the paper cutter. The pressman stands south of it."""
    x0, x1, y0, y1 = CUT
    top = F + 0.9
    box((x0, y0, top - 0.06), (x1, y1, top), WOOD, (206, 168, 120))
    for x in (x0 + 0.04, x1 - 0.12):
        for y in (y0 + 0.04, y1 - 0.12):
            box((x, y, F), (x + 0.08, y + 0.08, top - 0.06), STEEL, (80, 84, 90), skip='zZ')
    box((x0 + 0.1, y0 + 0.1, F + 0.3), (x1 - 0.1, y1 - 0.1, F + 0.34), STEEL, (110, 114, 118))
    for x, h in ((x0 + 0.2, 0.18), (x0 + 0.75, 0.3), (x0 + 1.25, 0.12)):
        box((x, y0 + 0.2, F + 0.34), (x + 0.38, y1 - 0.2, F + 0.34 + h), WHITE, PAPER)
    # The cutter: a board, the pile under it and the long blade with its handle, raised.
    box((x0 + 0.15, y0 + 0.12, top), (x0 + 0.85, y1 - 0.12, top + 0.05), STEEL, (70, 92, 84))
    box((x0 + 0.24, y0 + 0.22, top + 0.05), (x0 + 0.66, y1 - 0.22, top + 0.09), WHITE, PAPER)
    m.rod((x0 + 0.82, y1 - 0.14, top + 0.08), (x0 + 0.82, y0 + 0.14, top + 0.36), 0.018, STEEL, (200, 202, 208), sides=6)
    m.rod((x0 + 0.82, y0 + 0.14, top + 0.36), (x0 + 0.82, y0 + 0.02, top + 0.43), 0.028, WHITE, (30, 30, 32), sides=6)
    for k, (x, name) in enumerate(((x0 + 1.12, 'ps_menu'), (x0 + 1.52, 'ps_raffle'))):
        box((x - 0.15, y0 + 0.2, top), (x + 0.15, y0 + 0.6, top + 0.05 + 0.03 * k), WHITE, (240, 234, 216))
        flat(name, x, y0 + 0.4, top + 0.052 + 0.03 * k, 0.27, 0.36 if k == 0 else 0.16)
    m.solid((x0, y0, F), (x1, y1, top))
    m.solid((x0, y0 + 0.02, top), (x1, y1, top + 0.4))  # the cutter with its raised blade, and the stacks
    base.occupies((x0, y0, 0), (x1, y1, top))


def paper_shelves():
    """Reams of paper along the back wall."""
    x0, x1, y = 9.35, 12.25, BACK
    rng = np.random.default_rng(12)
    for x in (x0, (x0 + x1) / 2 - 0.02, x1 - 0.04):
        for dy in (0.54, 0.04):
            box((x, y - dy, F), (x + 0.04, y - dy + 0.04, F + 2.3), STEEL, (96, 104, 112))
    for level, z in enumerate((0.12, 0.66, 1.2, 1.74, 2.28)):
        box((x0, y - 0.54, F + z), (x1, y, F + z + 0.03), STEEL, (120, 128, 136))
        if level == 4:
            break
        x = x0 + 0.08
        while x < x1 - 0.42:
            if x < (x0 + x1) / 2 + 0.03 and x + 0.34 > (x0 + x1) / 2 - 0.03:
                x = (x0 + x1) / 2 + 0.06
                continue
            for k in range(int(rng.integers(1, 4))):
                box((x, y - 0.5, F + z + 0.03 + 0.14 * k), (x + 0.34, y - 0.07, F + z + 0.16 + 0.14 * k), 'ps_ream', (255, 255, 255), fit=True)
            x += 0.39 + 0.06 * rng.random()
    for x, colour in ((9.5, (188, 154, 110)), (10.4, (174, 140, 98)), (11.6, (196, 162, 118))):
        box((x, y - 0.46, F + 2.31), (x + 0.5, y - 0.08, F + 2.62), WHITE, colour)
    m.solid((x0, y - 0.55, F), (x1, y, F + 2.6))
    base.occupies((x0, y - 0.55, 0), (x1, y, F + 2.3))


def ink_shelf():
    """Tins of ink on the west wall, over a sink with rags."""
    x = WEST
    for z in (1.55, 2.0):
        box((x, 5.05, F + z), (x + 0.22, 7.05, F + z + 0.03), WOOD, (180, 138, 96))
        for k, y in enumerate(np.arange(5.2, 6.95, 0.21)):
            colour = ((170, 40, 36), (36, 62, 130), (30, 30, 34), (222, 180, 40), (40, 110, 70), (120, 50, 110), (230, 226, 214), (210, 110, 40))[
                (k + int(z * 3)) % 8]
            m.rod((x + 0.11, y, F + z + 0.03), (x + 0.11, y, F + z + 0.18), 0.075, WHITE, colour, sides=8)
            m.rod((x + 0.11, y, F + z + 0.18), (x + 0.11, y, F + z + 0.2), 0.078, STEEL, (190, 190, 194), sides=8)
    card('ps_jobs', (x, 4.2, F + 1.8), (1, 0), 1.2, 0.75, frame=(150, 112, 74))


def drying_rack():
    """A rack with printed sheets by the east wall, and two lines with flyers above it."""
    x0, x1, y0, y1 = 15.2, EAST, 4.8, 7.2
    for x in (x0, x1 - 0.04):
        for y in (y0, y1 - 0.04):
            box((x, y, F), (x + 0.04, y + 0.04, F + 1.7), STEEL, (150, 152, 158))
    rng = np.random.default_rng(8)
    for z in np.arange(0.25, 1.7, 0.18):
        box((x0 + 0.02, y0 + 0.02, F + z), (x1 - 0.02, y1 - 0.02, F + z + 0.012), STEEL, (130, 132, 138))
        for y in (y0 + 0.12, y0 + 0.92, y0 + 1.7):
            if rng.random() < 0.75:
                colour = ((246, 242, 230), (244, 214, 224), (240, 208, 90), (206, 226, 236))[int(rng.integers(4))]
                box((x0 + 0.08, y, F + z + 0.012), (x1 - 0.1, y + 0.55, F + z + 0.022), WHITE, colour)
    m.solid((x0, y0, F), (x1, y1, F + 1.7))
    base.occupies((x0, y0, 0), (x1, y1, F + 1.7))
    z = F + 2.55
    for y in (4.5, 7.25):
        m.rod((12.4, y, z), (EAST, y, z), 0.006, STEEL, (90, 90, 90), sides=4)
        for k, x in enumerate(np.arange(12.6, 15.6, 0.45)):
            name, w, h = (('ps_chapel', 0.3, 0.45), ('ps_menu', 0.28, 0.42))[(k // 2) % 2]
            for side in (-1, 1):
                card(name, (x, y - side * 0.012, z - h / 2 + 0.01), (0, side), w, h, tilt=side * ((k * 5) % 7 - 3))


def type_cabinet():
    """Her father's type, in shallow drawers, against the back wall."""
    x0, x1, y0, y1 = 12.95, 14.25, BACK - 0.6, BACK
    box((x0, y0, F), (x1, y1, F + 1.15), WOOD, (132, 94, 64))
    for k in range(9):
        z = F + 0.08 + k * 0.118
        for a, b in ((x0 + 0.04, (x0 + x1) / 2 - 0.02), ((x0 + x1) / 2 + 0.02, x1 - 0.04)):
            box((a, y0 - 0.012, z), (b, y0, z + 0.1), WOOD, (188, 140, 94), skip='Y')
            box(((a + b) / 2 - 0.07, y0 - 0.026, z + 0.035), ((a + b) / 2 + 0.07, y0 - 0.012, z + 0.065), STEEL, (208, 170, 96), skip='Y')
    # One drawer lies open on top, with the lead letters in their boxes.
    box((x0 + 0.2, y0 + 0.08, F + 1.15), (x0 + 1.1, y1 - 0.08, F + 1.18), WOOD, (170, 124, 82))
    rng = np.random.default_rng(31)
    for i in range(9):
        for j in range(4):
            x, y = x0 + 0.24 + i * 0.092, y0 + 0.12 + j * 0.095
            box((x, y, F + 1.18), (x + 0.075, y + 0.078, F + 1.19 + 0.02 * rng.random()), STEEL, (96, 96, 104), skip='z')
    m.solid((x0, y0, F), (x1, y1, F + 1.2))
    base.occupies((x0, y0, 0), (x1, y1, F + 1.2))


def bench():
    """Where one waits for an order: a bench against the east wall that looks across the shop to the counter."""
    x0, x1, y0, y1 = EAST - 0.52, EAST, 2.85, 4.15
    wood = (170, 130, 95)
    for y in (y0 + 0.02, y1 - 0.08):
        for x in (x0 + 0.02, x1 - 0.1):
            box((x, y, F), (x + 0.06, y + 0.06, F + 0.42), WOOD, wood, skip='zZ')
    box((x0, y0, F + 0.42), (x1 - 0.02, y1, F + 0.48), LEATHER, RUST, fit=True)
    for y in (y0 + 0.02, (y0 + y1) / 2 - 0.03, y1 - 0.08):
        box((x1 - 0.08, y, F + 0.48), (x1 - 0.03, y + 0.06, F + 0.95), WOOD, wood, skip='z')
    for z in (0.62, 0.8):
        box((x1 - 0.11, y0, F + z), (x1 - 0.08, y1, F + z + 0.12), LEATHER, RUST, fit=True)
    m.solid((x0, y0, F), (x1, y1, F + 0.48))
    m.solid((x1 - 0.12, y0, F + 0.48), (x1, y1, F + 0.95))
    base.occupies((x0, y0, 0), (x1, y1, F + 0.95))


def decoration():
    y = BACK
    card('ps_cards', (12.55, y, F + 1.95), (0, -1), 0.45, 0.45, frame=(96, 68, 46))
    card('ps_oops', (14.75, y, F + 1.6), (0, -1), 0.45, 0.34, tilt=-6)
    card('ps_photo', (7.5, y, F + 2.45), (0, -1), 1.1, 0.82, frame=(96, 68, 46))
    # A clock.
    m.rod((14.6, y, F + 3.15), (14.6, y - 0.05, F + 3.15), 0.24, STEEL, (70, 70, 74), sides=14)
    m.rod((14.6, y - 0.05, F + 3.15), (14.6, y - 0.056, F + 3.15), 0.21, WHITE, (244, 240, 226), sides=14)
    for dx, dz in ((0.085, 0.05), (-0.01, -0.17)):  # twenty past two
        m.rod((14.6, y - 0.062, F + 3.15), (14.6 + dx, y - 0.062, F + 3.15 + dz), 0.011, WHITE, (20, 20, 20), sides=4)
    # A waste bin full of spoiled sheets, and a stool at the cutting table.
    for k, (x, y) in enumerate(((8.55, 4.0), (11.7, 6.1))):
        m.rod((x, y, F), (x, y, F + 0.45), 0.17, STEEL, (110, 120, 116), sides=10, end_radius=0.2, caps=False, inside=True)
        for dx, dy, z, size, colour in ((-0.07, -0.04, 0.34, 0.12, PAPER), (0.06, 0.05, 0.36, 0.11, (232, 226, 214)), (0.02, -0.07, 0.41, 0.09, PAPER)):
            box((x + dx - size / 2, y + dy - size / 2, F + z), (x + dx + size / 2, y + dy + size / 2, F + z + size * 0.7), WHITE, colour)
        m.solid((x - 0.2, y - 0.2, F), (x + 0.2, y + 0.2, F + 0.45))
    for x, z, turn in ((10.0, 0.0, 0), (10.55, 0.0, 0), (10.25, 0.34, 0)):  # cartons of finished work
        box((x - 0.24, 4.45, F + z), (x + 0.24, 4.85, F + z + 0.34), WHITE, (188, 154, 110))
        box((x - 0.05, 4.45, F + z + 0.34), (x + 0.05, 4.85, F + z + 0.343), WHITE, (214, 190, 150))
    m.solid((9.76, 4.45, F), (10.8, 4.85, F + 0.68))
    base.occupies((9.76, 4.45, 0), (10.8, 4.85, F + 0.68))


walls()
floor_and_ceiling()
for x in (7.9, 13.1):
    for y in (1.9, 4.5, 6.4):
        lamp(x, y)
consultation()
samples()
counter()
flyer_stand()
offset_press()
platen_press()
cutting_table()
paper_shelves()
type_cabinet()
bench()
ink_shelf()
drying_rack()
decoration()
# The sign over the windows, outside, and the card in the middle window.
box((6.85, -0.045, F + 3.82), (11.55, OUTER, F + 4.6), WOOD, (120, 92, 70), skip='Y')
m.face([(6.9, -0.05, F + 3.86), (11.5, -0.05, F + 3.86), (11.5, -0.05, F + 4.56), (6.9, -0.05, F + 4.56)], (0, -1, 0), 'ps_sign', fit=True)
card('ps_open', (9.21, GLASS_Y - 0.03, SILL + 0.22), (0, -1), 0.5, 0.25)
card('ps_open', (9.21, GLASS_Y - 0.03 - 0.028, SILL + 0.22), (0, 1), 0.5, 0.25)
glass.make(glass=True)
m.make()
moving.turn(p, flywheel(), 'y', 140, hours=(8, 12, 13, 18))

p.door('shop', (DOOR[1] + 0.03, GLASS_Y, F), degrees=180, limits=(-90, 90))
p.opening((DOOR[0], OUTER, F), (DOOR[1], FRONT, DOOR_HEAD))
p.opening((DOOR[0], OUTER, DOOR_HEAD + 0.08), (DOOR[1], FRONT, TRANSOM))
for a, b in PANES:
    p.opening((a, OUTER, SILL), (b, FRONT, HEAD))
# The two skips of the yard stood right before the windows and on the way along the wall. They move out into the yard.
p.move('cj_skip_rubbish', (2388.81, 2758.67), (-0.5, -12.0, 0))
p.move('cj_big_skip1', (2383.83, 2757.98), (-1.0, -12.0, 0))


# ------------------------------------------------------------------------------------------------ people
def at(x, y, z=F + 1.0):
    return '%.2f,%.2f,%.2f' % tuple(p.world((x, y, z))[0])


def heading(x, y):
    d = p.world((x, y, 0))[0] - p.world((0, 0, 0))[0]
    return round(math.degrees(math.atan2(-d[0], d[1])) % 360)


# (model, x, y, height over a standing person, way they look, animation, what they do)
CROWD = [(89, 10.25, 4.05, 0.0, (0, -1), 'ped, IDLE_chat', 'Dolores, behind the counter, explains'),
         (150, 10.25, 2.72, 0.0, (0, 1), 'COP_AMBIENT, Coplook_think', 'the bride, at the counter with her card'),
         (98, TABLE[0] - 0.74, TABLE[1], 0.35, (1, 0), 'INT_OFFICE, OFF_Sit_Read', 'the groom, over the book of samples'),
         (57, 12.95, 5.08, 0.0, (0, 1), 'INT_SHOP, shop_loop', 'old Walt, at the paper cutter')]
low, high = p.world((WEST, OUTER, F - 0.5))[0], p.world((EAST, BACK, CEIL + 0.1))[0]
p.ini = '''[Indoor.PrintShopRoca]
Box=%s, %s
Sky=4
Windows=1
''' % (at(WEST, OUTER, F - 0.5), at(EAST, BACK, CEIL + 0.1))
p.ini += '\n[Crowd.PrintShopRoca]\nCenter=%s\n' % at(10.7, 4.0) + ''.join(
    'Ped%d=%d, %s, %d\nPed%dAnim=%s\n' % (i + 1, c[0], at(c[1], c[2], F + 1 + c[3]), heading(*c[4]), i + 1, c[5]) for i, c in enumerate(CROWD))

# Customers from the street. They come along the front wall, where nobody in the room can look: the windows only show the yard
# before the unit. Node 1 is before the door.
NODES = [(13.45, -1.6), (13.45, 1.3), (12.3, 2.0), (9.4, 2.05), (6.75, 2.75), (14.3, 3.4), (12.5, 3.9)]
LINKS = '1-2,2-3,3-4,4-5,2-6,6-7'
SPOTS = [(5, (-1, 0)), (6, (1, -0.6)), (3, (-0.6, 1))]  # the framed work, the rack of paper, the end of the counter
EXITS = [(33.0, -1.0), (1.0, -1.1)]
p.ini += '''
[Shop.PrintShopRoca]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=25,60
Outside=1
%s
%s
Links=%s
%s
''' % (at(10.7, 4.0), '\n'.join('Exit%d=%s' % (i + 1, at(*q)) for i, q in enumerate(EXITS)),
       '\n'.join('Node%d=%s' % (i + 1, at(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %d' % (i + 1, n, heading(*d)) for i, (n, d) in enumerate(SPOTS)))


# ------------------------------------------------------------------------------------------------ what must work
floor = F + 0.6
p.street = p.world((13.45, -4.0, floor))[0]
p.goals = {name: p.world((*q, floor))[0] for name, q in {
    'inside the door': (13.45, 1.2), 'at the counter': (10.25, 2.5), 'the table': (8.0, 2.5), 'the framed work': (6.4, 2.6),
    'behind the counter': (10.25, 4.1), 'the treadle press': (7.75, 4.9), 'the offset press': (7.5, 5.7), 'the paper shelves': (10.8, 6.45),
    'the cutter': (13.3, 4.9), 'the drying rack': (14.7, 5.8)}.items()}
EYES = [p.world((x, y, F + 1.65))[0] for x, y in ((13.45, 0.9), (13.0, 2.4), (10.5, 2.3), (6.4, 2.7), (7.9, 0.6), (14.8, 3.6), (12.4, 4.3),
                                                  (8.3, 4.3), (7.6, 5.7), (6.2, 7.3), (10.8, 6.0), (14.6, 4.6), (14.8, 7.2), (12.4, 6.8))]


def look(eye, target, size=(1600, 1000), fov=75, **kw):
    return scene.picture(kw.pop('things', p.things()), p.world(eye)[0], p.world(target)[0], size, fov, **kw)


def at_night(thing):
    other = copy.copy(thing)
    other.parts = [copy.copy(part) for part in thing.parts]
    for part in other.parts:
        if part.night is not None:
            part.day = part.night
    return other


VIEWS = {'street': ((12.0, -11.0, F + 2.0), (10.2, 0.0, F + 2.2), 70),
         'street_close': ((14.8, -3.6, F + 1.7), (9.0, 1.0, F + 1.6), 80),
         'entry': ((13.6, 0.5, F + 1.75), (8.3, 3.6, F + 0.9), 90),
         'table': ((9.9, 0.45, F + 1.75), (6.4, 2.4, F + 0.8), 85),
         'front_west': ((11.0, 2.7, F + 1.8), (5.6, 0.9, F + 1.2), 80),
         'front_east': ((10.0, 1.4, F + 1.7), (15.8, 2.6, F + 1.3), 80),
         'counter_back': ((11.6, 5.4, F + 1.8), (9.2, 2.0, F + 0.9), 80),
         'workshop_west': ((11.2, 4.0, F + 2.0), (5.8, 6.4, F + 0.8), 85),
         'workshop_east': ((9.5, 4.1, F + 2.0), (15.5, 6.8, F + 0.9), 85),
         'press': ((8.9, 3.9, F + 1.7), (6.5, 5.1, F + 0.8), 70),
         'back': ((9.5, 4.0, F + 1.9), (11.3, 7.55, F + 1.5), 80),
         'from_back': ((6.2, 7.1, F + 2.4), (13.0, 2.0, F + 0.8), 85)}


def views():
    folder = p.save()
    for name, (eye, target, fov) in VIEWS.items():
        look(eye, target, fov=fov).save(os.path.join(folder, 'view_%s.png' % name))
    look((13.9, 0.45, F + 2.5), (7.8, 4.6, F + 0.3), (1600, 900), 92).save(os.path.join(folder, 'progress.png'))
    cutting = p.world((0, 0, F + 2.3))[0][2]
    look((10.7, 3.84, F + 11.0), (10.7, 3.85, F), fov=62, cut=cutting).save(os.path.join(folder, 'view_above.png'))
    look((10.7, 4.19, F + 11.0), (10.7, 4.2, F), fov=62, cut=p.world((0, 0, F + 1.3))[0][2], collision=True).save(
        os.path.join(folder, 'view_collision.png'))
    dark = [at_night(t) for t in p.things()]
    night = Image.new('RGB', (1600, 500))
    night.paste(look(*VIEWS['street'][:2], (800, 500), 70, things=dark), (0, 0))
    night.paste(look(*VIEWS['entry'][:2], (800, 500), 90, things=dark), (800, 0))
    night.save(os.path.join(folder, 'night.png'))


if __name__ == '__main__':
    for t in p.things():
        for part in t.parts:
            for material in part.materials:
                if material['texture']:
                    txd.image(t.archive, material['texture'])
    problems = sets.clashes(p) + p.check(EYES)
    print('\n'.join(problems) or 'every check passed')
    for model, x, y, up, towards, anim, what in CROWD:
        print('ped %d at %s heading %d, %s: %s' % (model, at(x, y, F + 1 + up), heading(*towards), anim, what))
    if '--noviews' not in sys.argv:
        views()
        print(p.save())
