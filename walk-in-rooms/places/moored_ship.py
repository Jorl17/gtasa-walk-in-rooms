"""The M/V Alba Rose: the big cargo ship at Ocean Docks whose owner stopped paying.

Two parts of its own superstructure become real rooms, each with its own steel door, and the ship's own outside stairs connect
them. On the main deck: an alleyway, the mess with the galley, the cabin of the crew and a window into the engine casing. On
the bridge: the captain's cabin and the wheelhouse, which looks out through the painted bridge windows, made real. A gangway
leads from the quay over the rail of the ship.

Three sailors have waited since March for their pay. The captain's desk says why nobody will pay them, and who has paid for
their food.

All positions are in the frame of the superstructure: +x points to the bow, -y to the quay, z is 21.31 under the height in
the world."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import dff
import flat
import life
import pictures
import scene
import sets
import stairs
from place import Place

p = Place('MooredShip', 'dk_cargoshp05d', (2838, -2358), 100120)
# The gangway reaches the quay and the main deck, whose models have their origins too far away for the place to load them.
p.context += [t for t in scene.around(2838, -2358, 200) if t.name in ('dk_cargoshp24d', 'sanpdmdock2_las2')]

DECK = -10.23                   # the main deck, 11.08 in the world
QUAY = -8.68                    # the quay, 12.63
F, C = -10.01, -7.62            # floor and ceiling of the rooms on the main deck
WEST_OUT, WEST = -13.60, -13.48  # the outer wall of the ship on the side of the quay, and our face of it
AFT_END, FORE_END = -7.75, 3.80  # the ends of the main deck rooms
NORTH = -7.30                   # their inner wall
CREW_E, ALLEY_W = -1.85, -1.73  # the wall between cabin and alleyway
ALLEY_E, MESS_W = -0.03, 0.09   # the wall between alleyway and mess
DOOR = (-1.335, -0.445)         # the door from the deck, 0.89 wide
FA, CA = 4.62, 7.15             # floor and ceiling aft on the bridge, level with the outside deck there
FW, CW = 6.45, 8.62             # floor and ceiling of the wheelhouse
B_AFT = 2.92
# Walls that make the rooms small. Behind each one is a shut door to a room that nobody enters.
SHOWER_X, CREW_N, MESS_N, CABIN_N = -6.00, -8.90, -9.20, 3.50                    # our face of the aft wall of the bridge
MID = 8.50                      # the wall between the aft rooms and the wheelhouse, 12 cm thick
FRONT = 15.80                   # the front wall of the wheelhouse, under the windows
B_WEST, B_EAST, B_CABIN = -5.10, 6.10, 4.60
AFT_DOOR = (-3.655, -2.765)     # inside the painted door
STAIR_Y = (-3.90, -2.50)
CASING = (-3.20, 1.40, -5.00)   # the engine casing behind the alleyway: from x, to x, back wall

# The painted windows that become real, as (from, to) along the wall.
LOW_WINDOWS = ((-7.53, -6.26), (-4.24, -2.96), (1.22, 2.50))
LOW_Z = (-8.72, -7.69)
BRIDGE_WINDOWS = ((-4.36, -3.15), (-2.87, -1.65), (-1.38, -0.16), (0.11, 1.33), (1.61, 2.82), (3.10, 4.31), (4.60, 5.81))
SILL, HEAD = (16.17, 7.57), (16.65, 8.30)   # (x, z) of the lower and upper edge of the glass of the bridge


# ---------------------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def worn(image, seed, amount=6, stains=0):
    rng = np.random.default_rng(seed)
    w, h = image.size
    a = np.asarray(image.convert('RGB'), float) + rng.normal(0, amount, (h, w, 1))
    yy, xx = np.mgrid[0:h, 0:w]
    for _ in range(stains):
        x, y, r = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(w / 20, w / 6)
        a *= 1 - 0.08 * np.clip(1 - np.hypot(xx - x, yy - y) / r, 0, 1)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def keep(name, image, seed, noise=4, stains=2):
    """Add a drawn texture to the place. The game wants sides that are powers of two, so we stretch the drawing to them."""
    w, h = (2 ** math.ceil(math.log2(side)) for side in image.size)
    p.texture(name, worn(image.resize((w, h), Image.LANCZOS), seed, noise, stains))


def surface(name, colour, seed, seams=0, rivets=False, boards=0, speck=0, stains=2):
    image = Image.new('RGB', (128, 128), colour)
    d = ImageDraw.Draw(image)
    dark = tuple(int(c * 0.72) for c in colour)
    light = tuple(min(255, int(c * 1.14)) for c in colour)
    for k in range(seams):
        x = k * 128 // seams
        d.line((x, 0, x, 127), fill=dark, width=2)
        d.line((x + 2, 0, x + 2, 127), fill=light)
        if rivets:
            for y in range(8, 128, 24):
                d.ellipse((x + 5, y, x + 8, y + 3), fill=dark)
    for k in range(boards):
        x = k * 128 // boards
        d.line((x, 0, x, 127), fill=dark, width=2)
    rng = np.random.default_rng(seed + 100)
    for _ in range(speck):
        x, y = rng.integers(0, 128, 2)
        d.point((int(x), int(y)), fill=light if rng.random() < 0.5 else dark)
    if boards:
        for _ in range(90):
            x, y = rng.integers(0, 120, 2)
            d.line((int(x), int(y), int(x), int(y) + int(rng.integers(8, 30))), fill=tuple(int(c * rng.uniform(0.85, 1.12)) for c in colour))
    p.texture(name, worn(image, seed, 4, stains), plain=True)


surface('ms_wall', (196, 200, 186), 1, seams=2, rivets=True)     # painted steel
surface('ms_floor', (126, 72, 58), 2, speck=1400, stains=4)     # red deck lino
surface('ms_ceil', (210, 210, 200), 3, seams=4, stains=1)
surface('ms_paint', (232, 231, 224), 4, stains=1)               # anything painted, tinted on each face
surface('ms_wood', (128, 76, 46), 5, boards=5)
surface('ms_iron', (120, 126, 128), 6, stains=3)
p.texture('ms_plank', like=('dkcargoshp_las2', 'jettyfloor02'))
sets.glass(p)

INK, RED, BLUE, CREAM, WHITEP = (34, 32, 34), (150, 34, 28), (30, 52, 112), (232, 222, 192), (238, 236, 228)
NAVY = (30, 46, 78)


def paper(name, size, ground, lines, border=None, stains=2):
    """A sign or a paper. lines: (text, y as a share of the height, letter size, colour, font[, x share])."""
    w, h = size
    image = Image.new('RGB', size, ground)
    d = ImageDraw.Draw(image)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(2, w // 80))
    for text, y, letters, colour, face, *left in lines:
        f = font(letters, face)
        anchor, x = ('lm', left[0] * w) if left else ('mm', w / 2)
        while (x + d.textlength(text, font=f) if left else d.textlength(text, font=f) + .1 * w) > .94 * w and f.size > 8:
            f = font(f.size - 1, face)
        box = d.textbbox((x, y * h), text, font=f, anchor=anchor)
        assert .03 * w <= box[0] and box[2] <= .97 * w and .01 * h <= box[1] and box[3] <= .99 * h, (name, text, 'leaves its sign')
        d.text((x, y * h), text, font=f, fill=colour, anchor=anchor)
    keep(name, image, len(name) * 7, 4, stains)


paper('ms_name', (512, 128), NAVY, [('M/V ALBA ROSE', .40, 58, CREAM, 'impact'), ('PORT OF REGISTRY:  LOS SANTOS', .78, 24, CREAM, 'arialbd')], CREAM)
paper('ms_bridge', (256, 96), CREAM, [('BRIDGE', .50, 50, NAVY, 'impact')], NAVY)
paper('ms_fire', (256, 256), (176, 34, 30), [('FIRE', .28, 72, WHITEP, 'impact'), ('HOSE', .55, 54, WHITEP, 'impact'),
                                             ('BREAK GLASS', .84, 26, WHITEP, 'arialbd')], WHITEP)
paper('ms_arrow', (512, 160), CREAM, [('BRIDGE  -  UP THE STAIRS', .50, 40, NAVY, 'impact')], NAVY)
paper('ms_visit', (256, 128), (232, 196, 40), [('CREW ONLY', .34, 44, INK, 'impact'), ('WATCH YOUR STEP', .74, 24, INK, 'arialbd')], INK)

# The days without pay, in strokes of five, as somebody counts them on the wall.
image = Image.new('RGB', (512, 512), (226, 220, 200))
d = ImageDraw.Draw(image)
d.text((256, 42), 'DAYS SINCE LAST PAY', font=font(38, 'segoeprb'), fill=INK, anchor='mm')
rng = np.random.default_rng(5)
days = 118
for n in range(days):
    group, k = divmod(n, 5)
    gx, gy = 30 + (group % 6) * 78, 82 + (group // 6) * 88
    ink = BLUE if n < 60 else (44, 90, 54) if n < 95 else INK      # three people, three pens
    if k < 4:
        x = gx + 12 * k + rng.uniform(-2, 2)
        d.line((x, gy + rng.uniform(-3, 3), x + rng.uniform(-3, 3), gy + 56), fill=ink, width=5)
    else:
        d.line((gx - 8, gy + 44, gx + 46, gy + 10), fill=ink, width=5)
d.text((256, 440), 'Owner says: Friday.', font=font(34, 'segoepr'), fill=RED, anchor='mm')
d.text((256, 482), '(He did not say which.)', font=font(26, 'segoepr'), fill=RED, anchor='mm')
keep('ms_days', image, 8, 4, 3)

# A letter in a writing that nobody on board can read, and the note on it.
image = Image.new('RGB', (384, 512), (232, 226, 206))
d = ImageDraw.Draw(image)
rng = np.random.default_rng(77)
for row in range(13):
    x, y = 36.0, 56 + 32 * row
    while x < (330 if row < 12 else 180):
        kind = rng.integers(0, 6)
        w = rng.uniform(9, 17)
        if kind == 0:
            d.arc((x, y - 14, x + w, y), 180, 30, fill=(36, 40, 90), width=2)
        elif kind == 1:
            d.line((x, y, x + w / 2, y - 14, x + w, y - 3), fill=(36, 40, 90), width=2)
        elif kind == 2:
            d.ellipse((x + 1, y - 9, x + 9, y - 1), outline=(36, 40, 90), width=2)
            d.line((x + 9, y - 16, x + 9, y + 2), fill=(36, 40, 90), width=2)
        elif kind == 3:
            d.arc((x, y - 10, x + w, y + 7), 0, 200, fill=(36, 40, 90), width=2)
            d.point((x + w / 2, y - 16), fill=(36, 40, 90))
        elif kind == 4:
            d.line((x, y - 12, x + w, y - 12), fill=(36, 40, 90), width=2)
            d.line((x + w / 2, y - 12, x + w / 3, y + 3), fill=(36, 40, 90), width=2)
        else:
            d.arc((x, y - 13, x + w, y + 1), 60, 320, fill=(36, 40, 90), width=2)
        x += w + (rng.uniform(10, 18) if rng.random() < 0.22 else 2)
keep('ms_letter', image, 3, 4, 3)
paper('ms_ask', (256, 128), (240, 226, 120), [('WHO CAN READ THIS?', .24, 24, INK, 'segoeprb'), ('Harbour office - no.', .52, 20, BLUE, 'segoepr'),
                                              ('Priest - no.', .76, 20, BLUE, 'segoepr')])
paper('ms_chessnote', (256, 128), WHITEP, [('Your move, Yusuf.', .34, 28, BLUE, 'segoepr'), ('(since Monday)', .72, 22, BLUE, 'segoepr')])
paper('ms_tin', (256, 128), (112, 124, 132), [('SEA GREY', .34, 42, WHITEP, 'impact'), ('MARINE ENAMEL  -  5 L', .74, 20, WHITEP, 'arialbd')])
paper('ms_engine', (512, 128), CREAM, [('NO PAY  -  NO ENGINE', .38, 48, RED, 'impact'), ('THE ENGINEER', .80, 24, INK, 'segoepr')], INK)

# The captain's desk: what he has not told the others.
paper('ms_telegram', (384, 256), (222, 208, 150), [
    ('TELEGRAM', .12, 34, INK, 'courbd'), ('CAPT  MV ALBA ROSE  LOS SANTOS', .30, 17, INK, 'courbd'),
    ('COMPANY CLOSED 3 MARCH STOP', .48, 20, INK, 'courbd'), ('NO FUNDS FOR CREW STOP', .61, 20, INK, 'courbd'),
    ('SHIP WILL BE SOLD STOP', .74, 20, INK, 'courbd'), ('DO NOT WAIT STOP', .87, 20, INK, 'courbd')], stains=3)
paper('ms_pawn', (256, 256), (228, 214, 190), [
    ('TIDEWATER LOANS', .13, 26, RED, 'impact'), ('PAWN TICKET  No. 4417', .28, 18, INK, 'courbd'),
    ('1 sextant, brass', .46, 24, BLUE, 'segoepr'), ('in wooden box', .60, 22, BLUE, 'segoepr'),
    ('LENT:  $85.00', .77, 26, INK, 'courbd'), ('9 APRIL 1992', .91, 18, INK, 'courbd')], INK)
paper('ms_food', (192, 384), WHITEP, [
    ('* CASH SALE *', .07, 18, INK, 'courbd'), ('RICE 25LB    11.40', .20, 15, INK, 'courbd'), ('BEANS         6.20', .28, 15, INK, 'courbd'),
    ('COFFEE        4.75', .36, 15, INK, 'courbd'), ('EGGS 3 DOZ    3.30', .44, 15, INK, 'courbd'), ('ONIONS        2.10', .52, 15, INK, 'courbd'),
    ('CHICKEN       7.90', .60, 15, INK, 'courbd'), ('TOTAL        35.65', .74, 16, INK, 'courbd'),
    ('for the boys', .90, 22, BLUE, 'segoepr')])
paper('ms_log', (256, 256), WHITEP, [
    ('LOG  -  JUNE 1992', .09, 24, INK, 'courbd'), ('21  Alongside. No agent.', .27, 18, BLUE, 'segoepr', .06),
    ('22  Alongside. No agent.', .40, 18, BLUE, 'segoepr', .06), ('23  Wind SW 3. Painted rail.', .53, 18, BLUE, 'segoepr', .06),
    ('24  Alongside.', .66, 18, BLUE, 'segoepr', .06), ('25  Told crew nothing new.', .79, 18, BLUE, 'segoepr', .06)])
paper('ms_radio', (256, 256), CREAM, [
    ('VHF', .12, 44, RED, 'impact'), ('16  CALLING + DISTRESS', .32, 18, INK, 'courbd'), ('12  PORT CONTROL', .47, 20, INK, 'courbd'),
    ('14  PILOTS', .62, 20, INK, 'courbd'), ('09  TUGS', .77, 20, INK, 'courbd'), ('CALL SIGN  WRL 2291', .91, 19, INK, 'arialbd')], INK)
paper('ms_orders', (256, 256), WHITEP, [
    ('STANDING ORDERS', .12, 24, INK, 'arialbd'), ('1. Anchor watch at all times.', .32, 16, INK, 'arial', .07),
    ('2. Enter every call.', .46, 16, INK, 'arial', .07), ('3. Call the Master if in doubt.', .60, 16, INK, 'arial', .07),
    ('4. No naked lights on deck.', .74, 16, INK, 'arial', .07), ('THE MASTER', .90, 16, INK, 'arialbd', .55)])


def dial(d, x, y, r, value, label, red=0.8):
    d.ellipse((x - r - 6, y - r - 6, x + r + 6, y + r + 6), fill=(150, 130, 80))
    d.ellipse((x - r, y - r, x + r, y + r), fill=(228, 224, 206))
    for k in range(11):
        a = math.radians(135 + 27 * k)
        colour = RED if k / 10 >= red else INK
        d.line((x + math.cos(a) * r * .74, y + math.sin(a) * r * .74, x + math.cos(a) * r * .92, y + math.sin(a) * r * .92), fill=colour, width=3)
    a = math.radians(135 + 270 * value)
    d.line((x, y, x + math.cos(a) * r * .72, y + math.sin(a) * r * .72), fill=(30, 20, 20), width=4)
    d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=INK)
    d.text((x, y + r * .48), label, font=font(int(r * .24)), fill=INK, anchor='mm')


image = Image.new('RGB', (512, 256), (92, 108, 96))
d = ImageDraw.Draw(image)
for i, (label, value) in enumerate((('LUBE OIL', 0.0), ('COOLING', 0.12), ('START AIR', 0.3), ('FUEL', 0.06))):
    dial(d, 70 + 124 * i, 82, 46, value, label)
for i, label in enumerate(('M.E. STOPPED', 'BILGE', 'GEN 1', 'GEN 2')):
    x = 70 + 124 * i
    d.ellipse((x - 14, 162, x + 14, 190), fill=(200, 40, 30) if i == 0 else (236, 170, 40) if i == 2 else (60, 50, 44))
    d.rectangle((x - 52, 202, x + 52, 232), fill=(232, 228, 214))
    d.text((x, 217), label, font=font(15), fill=INK, anchor='mm')
keep('ms_gauges', image, 12, 4, 2)

image = Image.new('RGB', (256, 256), (178, 140, 70))
d = ImageDraw.Draw(image)
d.ellipse((12, 12, 244, 244), fill=(232, 226, 206))
for k, text in enumerate(('STOP', 'DEAD SLOW', 'SLOW', 'HALF', 'FULL')):
    for side in (-1, 1):
        if not k and side < 0:
            continue
        a = math.radians(-90 + side * k * 34)
        d.text((128 + math.cos(a) * 86, 128 + math.sin(a) * 86), text.replace('DEAD SLOW', 'D.SLOW'), font=font(17), fill=INK, anchor='mm')
d.text((94, 217), 'ASTERN', font=font(13), fill=RED, anchor='mm')
d.text((162, 217), 'AHEAD', font=font(13), fill=BLUE, anchor='mm')
d.line((128, 128, 128, 58), fill=RED, width=8)
d.ellipse((114, 114, 142, 142), fill=(120, 92, 40))
keep('ms_telegraph', image, 2, 3)

image = Image.new('RGB', (256, 256), (20, 34, 26))
d = ImageDraw.Draw(image)
for r in (30, 60, 90, 120):
    d.ellipse((128 - r, 128 - r, 128 + r, 128 + r), outline=(50, 110, 70), width=2)
d.line((128, 8, 128, 248), fill=(50, 110, 70))
d.line((8, 128, 248, 128), fill=(50, 110, 70))
d.pieslice((8, 8, 248, 248), 290, 310, fill=(40, 96, 60))
coast = [(20, 90), (52, 78), (66, 98), (60, 150), (84, 184), (70, 212), (40, 196)]
d.polygon(coast, fill=(110, 190, 120))
for x, y in ((150, 70), (182, 150), (102, 56)):
    d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(170, 240, 180))
keep('ms_scope', image, 6, 4)

image = Image.new('RGB', (128, 128), (236, 232, 214))
d = ImageDraw.Draw(image)
for i in range(64):
    if (i // 8 + i % 8) % 2:
        d.rectangle(((i % 8) * 16, (i // 8) * 16, (i % 8) * 16 + 15, (i // 8) * 16 + 15), fill=(96, 62, 40))
p.texture('ms_chess', image, plain=True)

# Photographs from home: places of the game, brown with age.
for name, eye, target in (('ms_photo1', (-2900, 1500, 30), (-2690, 1650, 50)), ('ms_photo2', (330, -1810, 9), (380, -1890, 5)),
                          ('ms_photo3', (-2320, 2290, 20), (-2250, 2380, 2))):
    image = Image.new('RGB', (256, 208), (236, 230, 214))
    image.paste(pictures.photo(eye, target, size=(232, 176), radius=250, old=True, lod=True), (12, 12))
    keep(name, image, 5, 3)

# The chart of the port, from the map of the game, in the colours of a printed chart.
CHART_LOW, CHART_HIGH, CHART_SIZE = (2350, -2850), (3050, -2150), (512, 512)
a = np.asarray(pictures.state_map(CHART_LOW, CHART_HIGH, CHART_SIZE), float)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
water = b > r + 25
chart = np.where(water[..., None], (188, 212, 220), (222, 206, 160))
image = Image.fromarray(chart.astype(np.uint8))
d = ImageDraw.Draw(image)
for k in range(1, 4):
    d.line((k * 128, 0, k * 128, 512), fill=(120, 140, 150))
    d.line((0, k * 128, 512, k * 128), fill=(120, 140, 150))
rng = np.random.default_rng(31)
for _ in range(120):
    x, y = int(rng.uniform(12, 500)), int(rng.uniform(12, 500))
    if water[y - 8:y + 8, x - 10:x + 10].all():
        d.text((x, y), str(int(rng.integers(5, 21))), font=font(15, 'timesi'), fill=(60, 80, 100), anchor='mm')
x, y = pictures.on_map(2838, -2440, CHART_LOW, CHART_HIGH, CHART_SIZE)
d.ellipse((x - 6, y - 6, x + 6, y + 6), outline=RED, width=3)
d.rectangle((x - 190, y - 18, x - 12, y + 18), fill=(246, 242, 226), outline=RED, width=2)
d.text((x - 101, y), 'WE ARE HERE', font=font(22, 'segoeprb'), fill=RED, anchor='mm')
d.rectangle((14, 14, 250, 70), fill=(238, 232, 206), outline=INK, width=2)
d.text((132, 32), 'OCEAN DOCKS', font=font(26, 'timesbd'), fill=INK, anchor='mm')
d.text((132, 56), 'DEPTHS IN FATHOMS', font=font(12, 'times'), fill=INK, anchor='mm')
keep('ms_chart', image, 4, 3, 3)

for name, text in (('ms_shower', 'SHOWER'), ('ms_store', 'DRY STORE'), ('ms_radioroom', 'RADIO ROOM')):
    image = Image.new('RGB', (256, 64), (222, 218, 200))
    d = ImageDraw.Draw(image)
    d.rectangle((3, 3, 252, 60), outline=INK, width=3)
    d.text((128, 33), text, font=font(34, 'arialbd'), fill=INK, anchor='mm')
    keep(name, image, 3, 3)

image = Image.new('RGB', (256, 256), (232, 222, 190))
d = ImageDraw.Draw(image)
for k, text in enumerate(('23 May.', 'Gone to my sister', 'in Las Venturas.', 'If he pays, send', 'mine there.', 'Luck, boys.  R.')):
    d.text((18, 22 + 38 * k), text, font=font(26, 'segoepr'), fill=INK, anchor='lm')
keep('ms_left', image, 3, 4)

image = Image.new('RGB', (512, 256), (236, 232, 216))
d = ImageDraw.Draw(image)
d.rectangle((6, 6, 505, 249), outline=(30, 40, 80), width=10)
d.text((256, 62), 'ALBA ROSE', font=font(76, 'arialbd'), fill=(30, 40, 80), anchor='mm')
d.text((256, 146), 'CREW ON BOARD', font=font(48, 'arialbd'), fill=(160, 40, 34), anchor='mm')
d.text((256, 208), 'COME UP THE GANGWAY', font=font(34, 'arialbd'), fill=INK, anchor='mm')
keep('ms_board', image, 5, 6, 4)

# A life ring with the name of the ship, seen flat. Only the ring of the picture is drawn in the game.
image = Image.new('RGB', (512, 512), (232, 228, 214))
d = ImageDraw.Draw(image)
for start in (-20, 160):
    d.pieslice((0, 0, 511, 511), start, start + 40, fill=(200, 70, 40))
for text, turn in (('ALBA ROSE', 0), ('ALBA ROSE', 180)):
    for k, letter in enumerate(text):
        a = math.radians(-90 + (k - 4) * 10.5 + turn)
        tile = Image.new('RGBA', (90, 90))
        ImageDraw.Draw(tile).text((45, 45), letter, font=font(58, 'arialbd'), fill=(24, 24, 30, 255), anchor='mm')
        tile = tile.rotate(-(math.degrees(a) + 90), resample=Image.BICUBIC)
        x, y = 256 + math.cos(a) * 214, 256 + math.sin(a) * 214
        image.paste(tile, (int(x) - 45, int(y) - 45), tile)
keep('ms_ring', image, 4, 4, 3)

# Rails that nobody has painted since the money stopped.
rng = np.random.default_rng(12)
image = Image.new('RGB', (128, 128), (108, 112, 110))
d = ImageDraw.Draw(image)
for _ in range(70):
    x, y, r = int(rng.integers(0, 128)), int(rng.integers(0, 128)), int(rng.integers(2, 13))
    d.ellipse((x - r, y - r // 2, x + r, y + r // 2), fill=((128, 74, 44), (104, 58, 36), (150, 96, 58))[int(rng.integers(0, 3))])
p.texture('ms_rail', worn(image, 14, 8, 3), plain=True)
p.texture('ms_red', Image.new('RGB', (16, 16), (176, 40, 32)), plain=True)
p.texture('ms_sand', Image.new('RGB', (16, 16), (190, 164, 112)), plain=True)


# ---------------------------------------------------------------------------------------------------------------- the ship
building = p.building


def cut_shell():
    """Take the painted windows that become real out of the superstructure, and open the two doors and the space behind it."""
    parts = []
    for q in building.parts:
        centre = q.v[q.t].mean(1)

        def real(i):
            x, y, z = centre[i]
            if q.texture(i) != 'alleywin5':
                return False
            if abs(y - WEST_OUT) < 0.1 and LOW_Z[0] - 0.1 < z < LOW_Z[1] + 0.1:
                return any(a - 0.1 < x < b + 0.1 for a, b in LOW_WINDOWS)
            return 16.0 < x < 17.0 and 7.4 < z < 8.5 and BRIDGE_WINDOWS[0][0] - 0.1 < y < BRIDGE_WINDOWS[-1][1] + 0.1
        q = q.keep([i for i in range(len(q.t)) if not real(i)])
        q = cut.part(q, (DOOR[0], -13.8, F), (DOOR[1], -13.4, F + 2.07))
        q = cut.part(q, (2.45, AFT_DOOR[0], FA), (3.0, AFT_DOOR[1], FA + 2.07))
        parts.append(q)
    solid = building.collision
    for low, high in (((AFT_END - .01, WEST - .02, F - .03), (FORE_END + .01, CASING[2] + .01, C + .02)),
                      ((DOOR[0] - .11, -13.75, F - .03), (DOOR[1] + .11, WEST + .05, F + 2.15)),
                      ((B_AFT - .02, B_WEST - .02, FA - .03), (FRONT, B_EAST + .02, CW + .02)),
                      ((FRONT - .05, B_WEST - .02, FW + .9), (HEAD[0] + .1, B_EAST + .02, CW + .02)),
                      ((2.4, AFT_DOOR[0] - .09, FA - .03), (B_AFT + .02, AFT_DOOR[1] + .09, FA + 2.15))):
        solid = cut.collision(solid, low, high)
    p.change_building(parts, solid)


cut_shell()

# ---------------------------------------------------------------------------------------------------------------- the rooms
m = flat.Model(p)
WALL, FLOOR_T, CEIL, IRON = 'ms_wall', 'ms_floor', 'ms_ceil', 'ms_iron'
LIT, DIM = (178, 126), (120, 90)


def wall(axis, at, span, base, top, facing, holes=(), texture=WALL, light=LIT, uv=0.8):
    m.wall(axis, at, span, top, facing, texture, holes, uv=uv, base=base, light=light)


# Main deck.
door_hole = (DOOR[0], DOOR[1], F, F + 2.07)
window_holes = [(a, b, LOW_Z[0], LOW_Z[1]) for a, b in LOW_WINDOWS]
engine_hole = (-1.50, -0.27, F + 0.95, F + 2.00)
crew_door, mess_door = (-11.60, -10.71, F, F + 2.07), (-12.00, -10.90, F, F + 2.07)
wall(1, WEST, (AFT_END, FORE_END), F, C, 1, [door_hole, *window_holes])
wall(1, NORTH, (AFT_END, FORE_END), F, C, -1, [engine_hole])
wall(0, AFT_END, (WEST, NORTH), F, C, 1)
wall(0, FORE_END, (WEST, NORTH), F, C, -1)


def partition(axis, at, thick, span, base, top, hole):
    """A wall between two rooms with one doorway, its jambs in iron."""
    wall(axis, at, span, base, top, -1, [hole])
    wall(axis, at + thick, span, base, top, 1, [hole])
    s0, s1, z0, z1 = hole
    m.reveal(axis, hole, at, at + thick, IRON)


partition(0, CREW_E, ALLEY_W - CREW_E, (WEST, NORTH), F, C, crew_door)
partition(0, ALLEY_E, MESS_W - ALLEY_E, (WEST, NORTH), F, C, mess_door)
m.reveal(1, door_hole, WEST_OUT, WEST, IRON, floor='ms_iron')
m.rect(2, F, (AFT_END, WEST), (FORE_END, NORTH), 1, FLOOR_T, 0.7, (168, 120), solid=True)
m.rect(2, C, (AFT_END, WEST), (FORE_END, NORTH), -1, CEIL, 0.7, (172, 122), solid=True)

# The walls with the shut doors.
wall(0, SHOWER_X, (WEST, CREW_N), F, C, 1)
wall(1, CREW_N, (SHOWER_X, CREW_E), F, C, -1)
wall(1, MESS_N, (MESS_W, FORE_END), F, C, -1)

# The engine casing behind the window of the alleyway. Nobody goes in.
x0, x1, back = CASING
wall(1, NORTH + .12, (x0, x1), F, C, 1, [engine_hole], IRON, DIM)
wall(1, back, (x0, x1), F, C, -1, (), IRON, DIM)
wall(0, x0, (NORTH + .12, back), F, C, 1, (), IRON, DIM)
wall(0, x1, (NORTH + .12, back), F, C, -1, (), IRON, DIM)
m.rect(2, F, (x0, NORTH + .12), (x1, back), 1, 'ms_plank', 0.5, DIM, solid=True)
m.rect(2, C, (x0, NORTH + .12), (x1, back), -1, IRON, 0.7, DIM)
m.reveal(1, engine_hole, NORTH, NORTH + .12, IRON)

# Bridge: the aft rooms.
aft_hole = (AFT_DOOR[0], AFT_DOOR[1], FA, FA + 2.07)
cabin_door = (3.62, 4.51, FA, FA + 2.07)
well = (5.00, MID)
wall(0, B_AFT, (B_WEST, B_CABIN), FA, CA, 1, [aft_hole])
m.reveal(0, aft_hole, 2.70, B_AFT, IRON, floor='ms_iron')
wall(1, B_WEST, (B_AFT, MID), FA, CA, 1)
wall(1, B_CABIN, (B_AFT, MID), FA, CA, -1, texture='ms_wood')
partition(1, -0.20, 0.12, (B_AFT, MID), FA, CA, cabin_door)
m.rect(2, FA, (B_AFT, B_WEST), (MID, B_CABIN), 1, FLOOR_T, 0.7, (168, 120), solid=True)
for low, high in (((B_AFT, B_WEST), (well[0], B_CABIN)), ((well[0], B_WEST), (MID, STAIR_Y[0])), ((well[0], STAIR_Y[1]), (MID, B_CABIN))):
    m.rect(2, CA, low, high, -1, CEIL, 0.7, (172, 122), solid=True)
wall(1, CABIN_N, (B_AFT, MID), FA, CA, -1)
m.rect(2, FA + 2.30, (B_AFT, -0.08), (MID, CABIN_N), -1, CEIL, 0.7, (172, 122), solid=False)   # the low ceiling of the captain
# The well above the stair.
wall(1, STAIR_Y[0], well, CA, CW, 1)
wall(1, STAIR_Y[1], well, CA, CW, -1)
wall(0, well[0], STAIR_Y, CA, CW, 1)
m.rect(2, CW, (well[0], STAIR_Y[0]), (MID + .12, STAIR_Y[1]), -1, CEIL, 0.7, (172, 122), solid=True)

# The wall to the wheelhouse.
stair_hole = (STAIR_Y[0], STAIR_Y[1], FA, CW)
wall(0, MID, (B_WEST, B_CABIN), FA, CA, -1, [stair_hole])
wall(0, MID, STAIR_Y, CA, CW, -1, [stair_hole])
wall(0, MID + .12, (B_WEST, B_EAST), FW, CW, 1, [stair_hole], 'ms_wood', uv=0.9)

# The last riser of the stair, up to the floor of the wheelhouse.
m.rect(0, MID, (STAIR_Y[0], FA), (STAIR_Y[1], FW), -1, IRON, 1.0, solid=True)
m.reveal(0, (*STAIR_Y, FW, CW), MID, MID + .12, IRON)

# The wheelhouse: dark wood below, painted steel above, and the windows that lean out.
for y, facing in ((B_WEST, 1), (B_EAST, -1)):
    wall(1, y, (MID + .12, FRONT), FW, FW + 1.0, facing, texture='ms_wood', uv=0.9)
    wall(1, y, (MID + .12, FRONT), FW + 1.0, CW, facing)
    bulge = [(FRONT, y, FW + 1.08), (SILL[0], y, SILL[1]), (HEAD[0], y, HEAD[1]), (FRONT, y, CW)]
    m.face(bulge, (0, facing, 0), WALL, lambda q: np.stack([q[:, 0] * 0.8, -q[:, 2] * 0.8], 1))
wall(0, FRONT, (B_WEST, B_EAST), FW, FW + 1.08, -1, texture='ms_wood', uv=0.9)
m.rect(2, FW, (MID + .12, B_WEST), (FRONT, B_EAST), 1, 'ms_wood', 0.6, (160, 116), solid=True)
m.rect(2, FW, (MID, STAIR_Y[0]), (MID + .12, STAIR_Y[1]), 1, IRON, 1.0, solid=True)
m.rect(2, CW, (MID + .12, B_WEST), (FRONT, B_EAST), -1, CEIL, 0.7, (172, 122), solid=True)


def sloped(low, high, y0, y1, facing, texture, solid=True):
    """A face from (x, z) low to (x, z) high, from y0 to y1."""
    pts = [(low[0], y0, low[1]), (low[0], y1, low[1]), (high[0], y1, high[1]), (high[0], y0, high[1])]
    m.face(pts, facing, texture, lambda q: np.stack([q[:, 1] * 0.9, -q[:, 2] * 0.9], 1), solid=solid)


sloped((FRONT, FW + 1.08), SILL, B_WEST, B_EAST, (-0.45, 0, 1), 'ms_wood')
sloped(HEAD, (FRONT, CW), B_WEST, B_EAST, (-0.35, 0, -1), CEIL)
pane_normal = np.array((-(HEAD[1] - SILL[1]), 0, HEAD[0] - SILL[0]))
edges = [B_WEST] + [v for w in BRIDGE_WINDOWS for v in w] + [B_EAST]
for a, b in zip(edges[::2], edges[1::2]):
    sloped(SILL, HEAD, a, b, pane_normal, 'ms_iron')
for y0, y1 in BRIDGE_WINDOWS:
    m.collide(np.array([(SILL[0], y0, SILL[1]), (SILL[0], y1, SILL[1]), (HEAD[0], y1, HEAD[1]), (HEAD[0], y0, HEAD[1])]), both=True)
m.make('ar_mooredship_room')

glass = flat.Model(p)
for y0, y1 in BRIDGE_WINDOWS:
    pts = [(SILL[0], y0, SILL[1]), (SILL[0], y1, SILL[1]), (HEAD[0], y1, HEAD[1]), (HEAD[0], y0, HEAD[1])]
    for side in (1, -1):
        glass.face(pts, pane_normal * side, sets.CLEAR_GLASS, lambda q: np.stack([q[:, 1], q[:, 2]], 1))
for a, b in LOW_WINDOWS:
    for side in (1, -1):
        glass.rect(1, WEST - 0.06, (a, LOW_Z[0]), (b, LOW_Z[1]), side, sets.CLEAR_GLASS, solid=False, fit=True)
glass.make('ar_mooredship_pane')

# Frames of the real windows on the main deck, with the two bars that the painted ones had.
bars = flat.Model(p)
for a, b in LOW_WINDOWS:
    sets.window(p, ((a + b) / 2, WEST, F), 90, width=b - a, sill=LOW_Z[0] - F, height=LOW_Z[1] - LOW_Z[0], wall=WEST - WEST_OUT,
                panes=1, frame=(150, 156, 150), drapes=None, glass=False)
    for k in (1, 2):
        z = LOW_Z[0] + (LOW_Z[1] - LOW_Z[0]) * k / 3
        low, high = (a + 0.03, WEST_OUT + 0.01, z - 0.012), (b - 0.03, WEST_OUT + 0.04, z + 0.012)
        for axis in (1, 2):
            u, v = [i for i in range(3) if i != axis]
            for value, side in ((low[axis], -1), (high[axis], 1)):
                bars.rect(axis, value, (low[u], low[v]), (high[u], high[v]), side, 'ms_iron', 1.0, solid=False)
# One opening for the whole row: from the side, people look out through the window next to the one that they stand at.
p.opening((FRONT, BRIDGE_WINDOWS[0][0], FW + 0.8), (HEAD[0] + .06, BRIDGE_WINDOWS[-1][1], HEAD[1] + .25), axis=0)
bars.make('ar_mooredship_bars')

# ---------------------------------------------------------------------------------------------------------------- outside: the gangway
g = flat.Model(p)
GX0, GX1 = -9.10, -7.90          # the walkway
QY, PY0, PY1 = -27.45, -15.90, -14.75
STEPS, TREAD = 9, 0.28
RISE = (QUAY - DECK) / STEPS
SX = -7.60                       # where the steps begin


def slab(low, high, texture='ms_plank', solid=True, uv=0.5):
    for axis in range(3):
        u, v = [i for i in range(3) if i != axis]
        for value, side in ((low[axis], -1), (high[axis], 1)):
            g.rect(axis, value, (low[u], low[v]), (high[u], high[v]), side, texture, uv, (178, 90), solid=solid)


slab((GX0, QY, QUAY - 0.14), (GX1, PY0, QUAY + 0.02))
slab((GX0, PY0, QUAY - 0.14), (SX, PY1, QUAY + 0.02))
for k in range(1, STEPS):
    xa, top = SX + (k - 1) * TREAD, QUAY - k * RISE
    slab((xa, PY0 + .05, DECK), (xa + TREAD, PY1, top + 0.02), 'ms_iron', uv=1.0)
for x, y in ((GX0 + .02, PY0 + .05), (GX0 + .02, PY1 - .12), (SX - .12, PY1 - .12), (SX - .12, PY0 + .05)):
    slab((x, y, DECK), (x + .10, y + .10, QUAY - 0.14), 'ms_iron', solid=False, uv=1.0)


def rail(a, b, high=1.0):
    """A hand rail from a to b (points at the floor), with posts, and a fence that holds people."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    length = np.linalg.norm((b - a)[:2])
    for i in range(int(length / 1.4) + 2):
        q = a + (b - a) * i / (int(length / 1.4) + 1)
        g.box((q[0] - .02, q[1] - .02, q[2]), (q[0] + .02, q[1] + .02, q[2] + high), 'ms_rail', 1.0, solid=False)
    d = (b - a) / length
    side = np.array((-d[1], d[0], 0)) * 0.022
    for z in (high, high * 0.55):
        top = [a + side + (0, 0, z), b + side + (0, 0, z), b - side + (0, 0, z), a - side + (0, 0, z)]
        g.face(top, (0, 0, 1), 'ms_rail', lambda q: q[:, :2])
        for s in (side, -side):
            face = [a + s + (0, 0, z - .045), b + s + (0, 0, z - .045), b + s + (0, 0, z), a + s + (0, 0, z)]
            g.face(face, s, 'ms_rail', lambda q: q[:, :2])
    fence = np.array([a, b, b + (0, 0, high), a + (0, 0, high)])
    g.collide(fence, both=True)


rail((GX0, QY, QUAY), (GX0, PY1, QUAY))
rail((GX1, QY, QUAY), (GX1, PY0, QUAY))
rail((GX1, PY0, QUAY), (SX, PY0, QUAY))
rail((GX0, PY1, QUAY), (SX, PY1, QUAY))
end = SX + (STEPS - 1) * TREAD
rail((SX, PY0 + .05, QUAY), (end, PY0 + .05, DECK + RISE))
rail((SX, PY1, QUAY), (end, PY1, DECK + RISE))
gangway = g.make('ar_mooredship_gang')
gangway.outside = True


def board(parts_model, texture, axis, at, facing, along, z, w, h):
    low, high = (along - w / 2, z - h / 2), (along + w / 2, z + h / 2)
    parts_model.rect(axis, at, low, high, facing, texture, light=(190, 110), fit=True)


signs = flat.Model(p)
board(signs, 'ms_name', 1, WEST_OUT - 0.03, -1, -0.9, F + 2.62, 2.0, 0.5)
board(signs, 'ms_visit', 1, WEST_OUT - 0.03, -1, 0.35, F + 1.6, 0.6, 0.3)
board(signs, 'ms_bridge', 0, 2.62, -1, -4.45, FA + 1.93, 0.64, 0.24)
board(signs, 'ms_arrow', 0, -18.87, -1, -9.6, DECK + 2.0, 1.6, 0.4)
# A fire point on the rail of the forward deck. The checks take the middle of everything that we add as the inside of the place.
# With the sign at the aft stairs, something as far forward keeps that middle ahead of the door of the bridge.
for low, high, texture in (((27.0, -15.9, DECK), (27.08, -15.82, DECK + 1.5), 'ms_iron'), ((26.75, -15.94, DECK + 0.8), (27.33, -15.82, DECK + 1.5), 'ms_iron')):
    for axis in range(3):
        u, v = [i for i in range(3) if i != axis]
        for value, side in ((low[axis], -1), (high[axis], 1)):
            signs.rect(axis, value, (low[u], low[v]), (high[u], high[v]), side, texture, light=(190, 110), solid=True, fit=True)
board(signs, 'ms_fire', 1, -15.952, -1, 27.04, DECK + 1.15, 0.54, 0.66)


def block(low, high, texture, solid=False, light=(190, 110), skip=''):
    for axis in range(3):
        u, v = [i for i in range(3) if i != axis]
        for value, side, letter in ((low[axis], -1, 'xyz'[axis]), (high[axis], 1, 'XYZ'[axis])):
            if letter not in skip:
                signs.rect(axis, value, (low[u], low[v]), (high[u], high[v]), side, texture, light=light, solid=solid)


def named_ring(axis, at, along, z, radius=0.36):
    """A life ring flat on an outer wall whose face looks to the low side of `axis`."""
    other = 1 - axis
    for k in range(16):
        pts = []
        for r, a in ((radius - .11, k), (radius, k), (radius, k + 1), (radius - .11, k + 1)):
            a = 2 * math.pi * a / 16
            point = np.zeros(3)
            point[axis], point[other], point[2] = at - 0.06, along + r * math.cos(a), z + r * math.sin(a)
            pts.append(point)
        normal = np.zeros(3)
        normal[axis] = -1
        right = 1 if axis == 1 else -1      # to the right of somebody who looks at the wall
        signs.face(pts, normal, 'ms_ring', lambda q: np.stack([0.5 + right * 0.5 * (q[:, other] - along) / radius,
                                                               0.5 - 0.5 * (q[:, 2] - z) / radius], 1), solid=False)


def handhold(axis, at, along, z0, z1):
    """A grab rail beside a door, standing off the wall."""
    for low_z, high_z, near, far in ((z0, z1, 0.09, 0.06), (z0, z0 + 0.03, 0.06, 0.0), (z1 - 0.03, z1, 0.06, 0.0)):
        low, high = [0, 0, low_z], [0, 0, high_z]
        low[axis], high[axis] = at - near, at - far
        low[1 - axis], high[1 - axis] = along - 0.018, along + 0.018
        block(low, high, 'ms_rail')


def fire_bucket(x, y, z):
    for k in range(8):
        a, b = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8
        pts = [(x + math.cos(a) * .11, y + math.sin(a) * .11, z), (x + math.cos(b) * .11, y + math.sin(b) * .11, z),
               (x + math.cos(b) * .15, y + math.sin(b) * .15, z + .32), (x + math.cos(a) * .15, y + math.sin(a) * .15, z + .32)]
        signs.face(pts, (math.cos((a + b) / 2), math.sin((a + b) / 2), 0), 'ms_red', lambda q: q[:, :2] * 2, solid=False)
        signs.face([(x, y, z + .29), pts[3], pts[2]], (0, 0, 1), 'ms_sand', lambda q: q[:, :2] * 3, solid=False)
    signs.collide(np.array([(x - .14, y - .14, z), (x + .14, y - .14, z), (x + .14, y - .14, z + .32), (x - .14, y - .14, z + .32)]), both=True)


named_ring(1, WEST_OUT, -2.45, F + 1.45)
handhold(1, WEST_OUT, DOOR[0] - 0.22, F + 0.75, F + 1.65)
handhold(1, WEST_OUT, DOOR[1] + 0.22, F + 0.75, F + 1.65)
fire_bucket(-1.95, WEST_OUT - 0.22, F)
named_ring(0, 2.62, -4.45, FA + 1.35)
handhold(0, 2.62, AFT_DOOR[0] - 0.22, FA + 0.75, FA + 1.65)
handhold(0, 2.62, AFT_DOOR[1] + 0.22, FA + 0.75, FA + 1.65)
fire_bucket(2.40, -4.25, FA)

# The board at the foot of the gangway, readable from the quay.
BOARD_X, BOARD_Y = -6.75, -27.30
for x in (BOARD_X - 0.80, BOARD_X + 0.74):
    block((x, BOARD_Y, QUAY), (x + 0.06, BOARD_Y + 0.06, QUAY + 1.75), 'ms_rail', solid=True)
block((BOARD_X - 0.90, BOARD_Y - 0.03, QUAY + 0.72), (BOARD_X + 0.90, BOARD_Y, QUAY + 1.68), 'ms_rail', solid=True, skip='y')
board(signs, 'ms_board', 1, BOARD_Y - 0.031, -1, BOARD_X, QUAY + 1.20, 1.80, 0.96)
outside = signs.make('ar_mooredship_sign')
outside.outside = True

# ---------------------------------------------------------------------------------------------------------------- our things
s = sets.Set(p, 'room', (0, 0, 0), -90, 3)      # facing -90: the set has the axes of the building
q = s.mesh
PAINT, WOOD, STEEL = 'ms_paint', 'ms_wood', 'ms_iron'
DARK, BLACK, CHROME, BRASS = (64, 64, 66), (32, 32, 34), (214, 218, 222), (226, 184, 96)


shift = np.zeros(3)     # what is added to every point, while a group of furniture is moved


def move(x=0.0, y=0.0, z=0.0):
    shift[:] = x, y, z


def box(low, high, texture=PAINT, colour=(255, 255, 255), solid=False, skip='', tile=1.0):
    q.box(shift + low, shift + high, texture, colour, tile, solid, skip)


def solid(low, high):
    q.solid(shift + low, shift + high)


def face(points, normal, texture=PAINT, colour=(255, 255, 255), both=False):
    pts = [shift + v for v in points]
    q.face(pts, normal, texture, colour)
    if both:
        q.face(pts, -np.asarray(normal, float), texture, colour)


def rod(a, b, radius, texture=STEEL, colour=(255, 255, 255), sides=8, caps=True, end=None):
    q.rod(shift + a, shift + b, radius, texture, colour, sides, caps, end)


def coat(x, y, z, colour):
    """A coat on a hook, on a wall at the low x side of the room. x: just off the wall. z: the floor, lifted as high as the hook needs."""
    face([(x + 0.02, y - 0.20, z + 0.72), (x + 0.02, y + 0.20, z + 0.72), (x, y + 0.11, z + 1.58), (x, y - 0.11, z + 1.58)], (1, 0, 0),
         PAINT, colour, both=True)
    for side in (-1, 1):
        rod((x + 0.02, y + side * 0.12, z + 1.50), (x + 0.04, y + side * 0.22, z + 0.92), 0.045, PAINT, colour, 6)
    rod((x, y, z + 1.54), (x, y, z + 1.66), 0.07, PAINT, colour, 8, end=0.04)


def sheet(texture, facing, at, along, z, width, height, tilt=0.0):
    """A paper on a wall, centred at `along` and z. facing: the direction into the room, '+x', '-x', '+y' or '-y'."""
    axis = 0 if facing[1] == 'x' else 1
    sign = 1 if facing[0] == '+' else -1
    normal = np.zeros(3)
    normal[axis] = sign
    right = np.cross((0, 0, 1), normal)
    up = np.array((0.0, 0, 1))
    c, sn = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    right, up = right * c + up * sn, up * c - right * sn
    middle = np.zeros(3)
    middle[axis], middle[1 - axis], middle[2] = at + sign * 0.006, along, z
    corners = [middle + right * i * width / 2 + up * j * height / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    q.face([shift + v for v in corners], normal, texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)


def flat_sheet(texture, x, y, z, width, height, turn=0.0):
    """A paper that lies on a table. turn: degrees. At 0 somebody who looks to +x reads it."""
    c, sn = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    up, right = np.array((c, sn, 0.0)), np.array((sn, -c, 0.0))
    middle = np.array((x, y, z))
    corners = [middle + right * i * width / 2 + up * j * height / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    q.face([shift + v for v in corners], (0, 0, 1), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)


def mug(x, y, z, colour):
    q.vessel(shift + (x, y, z), 0.095, 0.042, 0.042, 0.072, colour, (84, 56, 36), PAINT, sides=8)
    box((x + 0.038, y - 0.008, z + 0.02), (x + 0.064, y + 0.008, z + 0.075), PAINT, colour)


def game(number, x, y, z, spin=0, hard=True):
    thing = s.game(number, x, y, z, spin)
    if hard:
        s.solid_game(thing, x, y)
    return thing


def table(x0, y0, x1, y1, z, high=0.76, colour=(230, 190, 150), rim=True):
    top = z + high
    box((x0, y0, top - 0.045), (x1, y1, top), WOOD, colour)
    if rim:  # the raised edge that keeps plates on a table at sea
        for low, up in (((x0, y0), (x1, y0 + .02)), ((x0, y1 - .02), (x1, y1)), ((x0, y0 + .02), (x0 + .02, y1 - .02)), ((x1 - .02, y0 + .02), (x1, y1 - .02))):
            box((*low, top), (*up, top + .02), WOOD, (170, 130, 100), skip='z')
    for x in (x0 + 0.07, x1 - 0.13):
        for y in (y0 + 0.07, y1 - 0.13):
            box((x, y, z), (x + 0.06, y + 0.06, top - 0.045), STEEL, DARK, skip='zZ')
    solid((x0, y0, z), (x1, y1, top))


def bench(x0, x1, y0, y1, z, back, cushion=(70, 112, 110)):
    """A bench that is bolted down. back: -1 when its back is at x0, 1 at x1."""
    box((x0, y0 + .02, z), (x1, y1 - .02, z + 0.34), WOOD, (160, 116, 90), skip='z')
    box((x0, y0, z + 0.34), (x1, y1, z + 0.45), PAINT, cushion)
    bx0, bx1 = (x0, x0 + 0.09) if back < 0 else (x1 - 0.09, x1)
    box((bx0, y0, z + 0.45), (bx1, y1, z + 1.00), PAINT, cushion)
    box((bx0, y0, z + 1.00), (bx1, y1, z + 1.04), WOOD, (160, 116, 90))
    solid((x0, y0, z), (x1, y1, z + 0.45))
    solid((bx0, y0, z + 0.45), (bx1, y1, z + 1.04))


def chair(x, y, z, look):
    """A chair of the game whose sitter looks in the direction `look`, degrees from +x. Its front is at -x."""
    thing = s.game(2079, x + shift[0], y + shift[1], z, look + 180)
    s.solid_game(thing, x + shift[0], y + shift[1], 0.45)
    return thing


def ring(axis, centre, radius, width, texture, colour, parts=16):
    """A flat ring in the plane across `axis`, seen from both sides."""
    u, v = [i for i in range(3) if i != axis]
    n = np.zeros(3)
    n[axis] = 1
    for i in range(parts):
        a0, a1 = 2 * math.pi * i / parts, 2 * math.pi * (i + 1) / parts
        pts = []
        for r, t in ((radius - width, a0), (radius, a0), (radius, a1), (radius - width, a1)):
            point = np.array(centre, float)
            point[u] += r * math.cos(t)
            point[v] += r * math.sin(t)
            pts.append(point)
        q.face(pts, n, texture, colour)
        q.face(pts, -n, texture, colour)


def lifebuoy(axis, centre, radius=0.34):
    u, v = [i for i in range(3) if i != axis]
    out = np.zeros(3)
    out[axis] = -1 if centre[axis] > 0 else 1
    for i in range(16):
        a0, a1 = 2 * math.pi * i / 16, 2 * math.pi * (i + 1) / 16
        colour = (214, 70, 40) if i % 4 in (0, 1) else WHITEP
        pts = []
        for r, t in ((radius - .1, a0), (radius, a0), (radius, a1), (radius - .1, a1)):
            point = np.array(centre, float)
            point[u] += r * math.cos(t)
            point[v] += r * math.sin(t)
            pts.append(point)
        q.face(pts, out, PAINT, colour)


def pipe(x0, x1, y, z, radius=0.05, colour=(190, 195, 185)):
    rod((x0, y, z), (x1, y, z), radius, PAINT, colour, 8, caps=False)


def ceiling_lamp(x, y, z):
    box((x - 0.19, y - 0.11, z - 0.03), (x + 0.19, y + 0.11, z), STEEL, DARK)
    box((x - 0.15, y - 0.08, z - 0.09), (x + 0.15, y + 0.08, z - 0.03), PAINT, (255, 240, 190))


# ---- the frames of the doors, a sill at the door from the deck, and pipes under the ceilings
for x_at in (DOOR[0] - .08, DOOR[1]):
    box((x_at, WEST, F), (x_at + .08, WEST + .02, F + 2.15), STEEL, (170, 180, 175), skip='y')
box((DOOR[0], WEST, F + 2.07), (DOOR[1], WEST + .02, F + 2.15), STEEL, (170, 180, 175), skip='y')
pipe(MID + .12, FRONT, B_EAST - 0.10, CW - 0.10)


def shut_door(facing, at, along, z, sign):
    """A steel door that stays shut, on the face of a wall. facing: into the room, '+x', '-x', '+y' or '-y'."""
    axis, out = (0 if facing[1] == 'x' else 1), (1 if facing[0] == '+' else -1)

    def part(a0, a1, z0, z1, depth, colour, texture=STEEL):
        low, high = [0, 0, z + z0], [0, 0, z + z1]
        low[axis], high[axis] = sorted((at, at + out * depth))
        low[1 - axis], high[1 - axis] = along + a0, along + a1
        box(tuple(low), tuple(high), texture, colour, skip=('x' if out > 0 else 'X') if axis == 0 else ('y' if out > 0 else 'Y'))

    part(-0.54, -0.45, 0.0, 2.10, 0.06, (110, 122, 116))
    part(0.45, 0.54, 0.0, 2.10, 0.06, (110, 122, 116))
    part(-0.45, 0.45, 2.02, 2.10, 0.06, (110, 122, 116))
    part(-0.45, 0.45, 0.0, 0.09, 0.06, (110, 122, 116))          # the coaming that keeps the water out
    part(-0.45, 0.45, 0.09, 2.02, 0.02, (176, 188, 178))
    for h in (0.45, 1.62):
        part(-0.45, -0.20, h, h + 0.07, 0.035, DARK)               # hinges
        part(0.26, 0.44, h + 0.02, h + 0.06, 0.055, CHROME)        # the levers that close it tight
    part(0.30, 0.34, 0.95, 1.12, 0.07, CHROME)
    sheet(sign, facing, at + out * 0.02, along, z + 1.52, 0.46, 0.115)


shut_door('+x', SHOWER_X, -12.55, F, 'ms_shower')
shut_door('-x', FORE_END, -10.45, F, 'ms_store')
shut_door('-y', CABIN_N, 4.05, FA, 'ms_radioroom')

# Pipes and cables under the ceilings.
RED_PIPE, CABLE = (170, 80, 60), (40, 40, 42)
for y_wall, x0, x1 in ((CREW_N, SHOWER_X, CREW_E), (MESS_N, MESS_W, FORE_END)):
    pipe(x0, x1, y_wall - 0.10, C - 0.10)
    pipe(x0, x1, y_wall - 0.24, C - 0.08, 0.03, RED_PIPE)
    for k, y in enumerate((-13.25, -13.18)):
        rod((x0, y, C - 0.035), (x1, y, C - 0.035), 0.018, PAINT, CABLE, 5, caps=False)
    for x in np.arange(x0 + 0.5, x1, 1.1):
        box((x, -13.30, C - 0.06), (x + 0.05, -13.13, C), STEEL, DARK, skip='Z')
for x, radius, colour in ((ALLEY_W + 0.10, 0.045, (190, 195, 185)), (ALLEY_W + 0.21, 0.028, RED_PIPE), (ALLEY_E - 0.09, 0.018, CABLE)):
    rod((x, WEST, C - 0.07), (x, NORTH, C - 0.07), radius, PAINT, colour, 6, caps=False)
for y, z, radius, colour in ((-0.02, FA + 2.22, 0.045, (190, 195, 185)), (0.10, FA + 2.26, 0.02, CABLE)):
    rod((B_AFT, y, z), (MID, y, z), radius, PAINT, colour, 6, caps=False)

# ---------------------------------------------------------------- the mess and the galley
# A fixed table with two benches under the window that looks over the harbour.
table(2.30, -13.38, 2.84, -12.00, F)
bench(1.30, 1.74, -13.24, -12.00, F, -1)
bench(3.36, 3.80, -13.40, -12.00, F, 1)
T = F + 0.76
flat_sheet('ms_chess', 2.60, -12.90, T + 0.006, 0.40, 0.40, 90)
PIECES = [(0, 0, 1), (4, 0, 1), (6, 0, 1), (1, 1, 1), (2, 2, 1), (5, 1, 1), (6, 2, 1), (3, 3, 1), (3, 4, 0), (4, 4, 0), (1, 5, 0), (5, 5, 0),
          (6, 6, 0), (7, 6, 0), (0, 6, 0), (4, 7, 0), (5, 7, 0), (2, 6, 0)]
for col_, row, white in PIECES:
    x, y = 2.425 + 0.05 * col_, -13.075 + 0.05 * row
    colour = (236, 228, 200) if white else (44, 34, 28)
    rod((x, y, T + 0.006), (x, y, T + 0.040 + 0.012 * (row in (0, 7))), 0.015, PAINT, colour, 6, end=0.006)
for x, y in ((2.84, -13.15), (2.86, -13.10), (2.38, -12.62)):              # pieces that are out of the game
    rod((x, y, T), (x, y, T + 0.035), 0.015, PAINT, (44, 34, 28) if x > 2.8 else (236, 228, 200), 6, end=0.006)
flat_sheet('ms_chessnote', 2.42, -12.98, T + 0.008, 0.20, 0.10, 8)
flat_sheet('ms_letter', 2.60, -12.26, T + 0.006, 0.21, 0.28, 12)
flat_sheet('ms_ask', 2.41, -12.34, T + 0.008, 0.16, 0.08, -8)
box((2.74, -12.62, T), (2.84, -12.47, T + 0.045), PAINT, (120, 40, 34))     # a dictionary that did not help
box((2.743, -12.617, T + 0.008), (2.843, -12.473, T + 0.037), PAINT, WHITEP, skip='x')
mug(2.38, -12.08, T, (60, 100, 150))
mug(2.82, -13.27, T, (190, 70, 50))
mug(2.38, -13.27, T, WHITEP)
# The tomato plant in a paint tin, on a shelf under the window, where the light is.
box((0.98, WEST, F + 1.02), (1.74, WEST + 0.20, F + 1.05), WOOD, (170, 120, 90))
for x in (1.02, 1.68):
    box((x, WEST, F + 0.90), (x + 0.03, WEST + 0.14, F + 1.02), STEEL, DARK)
TX, TY, TZ = 1.40, WEST + 0.105, F + 1.05
q.vessel(shift + (TX, TY, TZ), 0.19, 0.092, 0.092, 0.162, (120, 134, 142), (74, 52, 34), PAINT, sides=12)   # the tin with its soil
sheet('ms_tin', '+y', TY + 0.092, TX, TZ + 0.095, 0.12, 0.085)
rod((TX, TY, TZ + 0.16), (TX + .01, TY, TZ + 0.62), 0.008, PAINT, (90, 130, 60), 5)
rod((TX + .05, TY - .02, TZ + 0.16), (TX + .05, TY - .02, TZ + 0.66), 0.006, WOOD, (220, 190, 140), 5)
rng = np.random.default_rng(9)
for k in range(30):
    z = TZ + 0.24 + 0.36 * (k / 30)
    a = k * 2.4
    out = 0.11 - 0.05 * (k / 30)
    c = np.array((TX + math.cos(a) * out * .9, TY + math.sin(a) * out * .6, z + rng.uniform(-.02, .02)))
    tip = c + (math.cos(a) * .05, math.sin(a) * .03, -.012)
    side = np.array((-math.sin(a) * .028, math.cos(a) * .022, .012))
    stem = np.array((TX, TY, z - .02))
    green = (70 + int(rng.integers(0, 40)), 132 + int(rng.integers(0, 40)), 52)
    for pts in ((stem, c - side, tip), (stem, tip, c + side)):
        q.face(list(pts), (0, 0, 1), PAINT, green)
        q.face(list(pts), (0, 0, -1), PAINT, green)
for dx, dy, dz, colour in ((.06, .03, .37, (206, 50, 34)), (.075, .0, .345, (214, 70, 36)), (-.05, .04, .44, (200, 46, 34)), (-.03, .06, .30, (120, 160, 60))):
    rod((TX + dx, TY + dy, TZ + dz), (TX + dx, TY + dy, TZ + dz + 0.036), 0.021, PAINT, colour, 8, end=0.012)
box((1.05, WEST + .05, F + 1.05), (1.17, WEST + .17, F + 1.13), PAINT, (80, 130, 120))   # a cup with water for it
# The list of days, the calendar of pay days and a lamp.
sheet('ms_days', '-x', FORE_END, -12.62, F + 1.55, 0.86, 0.86, 0.8)
sheet('ms_photo2', '-x', FORE_END, -11.60, F + 1.52, 0.30, 0.245, -2)
ceiling_lamp(2.2, -11.6, C)
ceiling_lamp(1.9, -10.5, C)
# The galley along the inner wall: fridge, counter, sink and cooker.
move(y=MESS_N - NORTH)
box((0.12, -7.98, F), (0.86, NORTH, F + 1.62), PAINT, (232, 230, 214), skip='z')          # fridge
box((0.14, -8.01, F + 0.05), (0.84, -7.98, F + 1.10), PAINT, (240, 238, 224), skip='Y')
box((0.14, -8.01, F + 1.13), (0.84, -7.98, F + 1.59), PAINT, (240, 238, 224), skip='Y')
for z0, z1 in ((0.72, 1.00), (1.20, 1.42)):
    box((0.74, -8.04, F + z0), (0.77, -8.01, F + z1), STEEL, CHROME)
sheet('ms_photo1', '-y', -8.01, 0.42, F + 1.36, 0.22, 0.18, 4)
solid((0.12, -8.01, F), (0.86, NORTH, F + 1.62))
box((0.90, -7.90, F), (2.78, NORTH, F + 0.86), STEEL, (170, 178, 182), skip='z')           # the steel counter
for x in (0.94, 1.56, 2.18):
    box((x, -7.92, F + 0.08), (x + 0.56, -7.90, F + 0.80), STEEL, (196, 204, 208), skip='Y')
    box((x + 0.20, -7.945, F + 0.70), (x + 0.36, -7.92, F + 0.73), STEEL, CHROME)
for low, high in (((0.90, -7.94), (1.66, NORTH)), ((2.26, -7.94), (2.78, NORTH)), ((1.66, -7.94), (2.26, -7.82)), ((1.66, -7.42), (2.26, NORTH))):
    box((*low, F + 0.86), (*high, F + 0.91), STEEL, CHROME)
box((1.66, -7.82, F + 0.87), (2.26, -7.42, F + 0.875), STEEL, (120, 128, 134), skip='z')   # the bottom of the sink
rod((1.96, -7.38, F + 0.91), (1.96, -7.38, F + 1.12), 0.016, STEEL, CHROME, 6)
rod((1.96, -7.38, F + 1.12), (1.96, -7.58, F + 1.10), 0.014, STEEL, CHROME, 6)
for x, colour in ((1.84, (190, 40, 34)), (2.08, (40, 70, 160))):
    rod((x, -7.38, F + 0.91), (x, -7.38, F + 0.97), 0.022, PAINT, colour, 6)
solid((0.90, -7.94, F), (2.78, NORTH, F + 0.91))
for k, x in enumerate((1.00, 1.16, 1.32, 1.48)):                                          # tins of the mess
    rod((x, -7.42, F + 0.91), (x, -7.42, F + 1.03 + 0.03 * (k % 2)), 0.055, PAINT, ((180, 60, 50), (220, 190, 80), (70, 120, 80), (220, 220, 210))[k], 8)
box((2.40, -7.78, F + 0.91), (2.72, -7.50, F + 0.93), WOOD, (220, 180, 130))               # a board with onions
for x, y in ((2.48, -7.66), (2.57, -7.60), (2.64, -7.70)):
    rod((x, y, F + 0.93), (x, y, F + 0.99), 0.036, PAINT, (196, 140, 70), 8, end=0.016)
# The cooker with its rail against the roll of the ship, and the pan with what is left of the beans.
box((2.82, -7.94, F), (3.76, NORTH, F + 0.88), PAINT, (226, 222, 210), skip='z')
box((2.90, -7.965, F + 0.12), (3.68, -7.94, F + 0.62), PAINT, (206, 202, 192), skip='Y')
box((3.02, -7.97, F + 0.30), (3.56, -7.962, F + 0.52), STEEL, BLACK, skip='Y')
rod((2.96, -7.985, F + 0.66), (3.62, -7.985, F + 0.66), 0.014, STEEL, CHROME, 6)
for k in range(4):
    rod((3.02 + 0.18 * k, -7.94, F + 0.77), (3.02 + 0.18 * k, -7.975, F + 0.77), 0.028, STEEL, DARK, 8)
box((2.82, -7.94, F + 0.88), (3.76, NORTH, F + 0.89), STEEL, (80, 80, 84), skip='z')
for x in (3.07, 3.52):
    for y in (-7.73, -7.46):
        rod((x, y, F + 0.89), (x, y, F + 0.90), 0.11, STEEL, BLACK, 10)
for a, b in (((2.83, -7.93), (3.75, -7.93)), ((2.83, -7.93), (2.83, NORTH - .02)), ((3.75, -7.93), (3.75, NORTH - .02))):
    rod((*a, F + 0.95), (*b, F + 0.95), 0.011, STEEL, CHROME, 5)
rod((3.07, -7.73, F + 0.90), (3.07, -7.73, F + 0.975), 0.115, STEEL, (90, 90, 94), 12, caps=False)
rod((3.07, -7.73, F + 0.90), (3.07, -7.73, F + 0.945), 0.108, PAINT, (150, 74, 40), 12)
rod((2.96, -7.76, F + 0.965), (2.78, -7.84, F + 0.99), 0.014, STEEL, BLACK, 6)
rod((3.52, -7.46, F + 0.90), (3.52, -7.46, F + 1.10), 0.11, STEEL, (200, 204, 210), 12, end=0.09)    # the coffee pot
box((2.82, -7.34, F + 0.89), (3.76, NORTH, F + 1.35), STEEL, (188, 194, 198), skip='Y')
solid((2.82, -7.99, F), (3.76, NORTH, F + 0.95))
box((0.95, -7.55, F + 1.55), (2.75, NORTH, F + 1.58), WOOD, (180, 130, 100))               # the shelf with its rail
rod((0.95, -7.54, F + 1.65), (2.75, -7.54, F + 1.65), 0.01, STEEL, CHROME, 5)
for k in range(9):
    x = 1.06 + 0.19 * k
    if k in (3, 7):
        for z in (0, .025, .05, .075):
            rod((x, -7.42, F + 1.58 + z), (x, -7.42, F + 1.598 + z), 0.085, PAINT, WHITEP, 10)
    else:
        rod((x, -7.41, F + 1.58), (x, -7.41, F + 1.72 + 0.04 * (k % 3)), 0.05, PAINT,
            ((150, 90, 50), (225, 222, 200), (90, 130, 100), (190, 60, 50))[k % 4], 8)
move()

# ---------------------------------------------------------------- the alleyway
box((-1.73, -8.60, F + 1.55), (-1.69, -7.40, F + 1.63), WOOD, (170, 120, 90), skip='x')   # hooks with oilskins
for y, colour in ((-8.35, (222, 176, 40)), (-7.95, (208, 110, 40)), (-7.58, (222, 176, 40))):
    box((-1.70, y - 0.15, F + 0.72), (-1.60, y + 0.15, F + 1.52), PAINT, colour)
    box((-1.66, y - 0.08, F + 1.52), (-1.63, y + 0.08, F + 1.60), PAINT, colour)
for y in (-8.3, -8.1, -7.8, -7.6):
    rod((-1.62, y, F), (-1.62, y, F + 0.32), 0.055, PAINT, (30, 32, 30), 8, end=0.065)     # boots
    box((-1.62, y - 0.055, F), (-1.46, y + 0.055, F + 0.08), PAINT, (30, 32, 30))
lifebuoy(0, (-0.045, -8.35, F + 1.55))
# A frame around the window into the engine casing, and the card under it.
for low, high in (((-1.57, F + 0.88), (-1.50, F + 2.07)), ((-0.27, F + 0.88), (-0.20, F + 2.07)), ((-1.50, F + 0.88), (-0.27, F + 0.95)), ((-1.50, F + 2.00), (-0.27, F + 2.07))):
    box((low[0], NORTH - 0.03, low[1]), (high[0], NORTH, high[1]), STEEL, (150, 160, 150), skip='Y')
for x in (-1.09, -0.68):
    rod((x, NORTH + 0.02, F + 0.95), (x, NORTH + 0.02, F + 2.00), 0.012, STEEL, DARK, 6)
sheet('ms_engine', '-y', NORTH, -0.885, F + 0.66, 0.80, 0.20, -1.5)
solid((-1.50, NORTH - .02, F + 0.95), (-0.27, NORTH + .10, F + 2.00))
ceiling_lamp(-0.88, -10.2, C)

# ---------------------------------------------------------------- the engine casing: the top of the main engine
GREEN = (84, 132, 100)
box((-2.45, -6.55, F), (0.75, -5.55, F + 0.78), STEEL, GREEN, skip='z')
box((-2.55, -6.65, F + 0.30), (0.85, -5.45, F + 0.42), STEEL, (70, 108, 84))
for k in range(5):
    x = -2.10 + 0.62 * k
    rod((x, -6.05, F + 0.78), (x, -6.05, F + 1.12), 0.21, STEEL, GREEN, 10)
    rod((x, -6.05, F + 1.12), (x, -6.05, F + 1.24), 0.15, STEEL, (150, 156, 150), 10)
    box((x - 0.09, -6.12, F + 1.24), (x + 0.09, -5.98, F + 1.34), STEEL, (190, 70, 50))
    rod((x, -6.62, F + 0.55), (x, -6.62, F + 1.05), 0.055, STEEL, CHROME, 8)
    rod((x, -6.62, F + 1.05), (x, -6.20, F + 1.10), 0.045, STEEL, CHROME, 8)
rod((-2.6, -6.70, F + 1.45), (0.9, -6.70, F + 1.45), 0.07, PAINT, (176, 70, 50), 8)
rod((-2.6, -5.35, F + 1.70), (0.9, -5.35, F + 1.70), 0.11, PAINT, (196, 196, 184), 8)
rod((-2.6, -5.20, F + 1.35), (0.9, -5.20, F + 1.35), 0.05, PAINT, (70, 100, 150), 8)
sheet('ms_gauges', '-y', CASING[2], -0.75, F + 1.85, 1.20, 0.60)
box((-1.38, -5.03, F + 1.52), (-0.12, -5.0, F + 1.55), STEEL, DARK)
for x in (-2.75, 1.0):
    rod((x, -5.12, F + 0.3), (x, -5.12, F + 0.9), 0.09, PAINT, (188, 40, 34), 10)

# ---------------------------------------------------------------- the cabin of the crew
WOODEN, DARK_WOOD = (170, 120, 90), (140, 100, 76)


def curtain(x0, x1, y, z0, z1, folds, colour=(150, 100, 70)):
    """A curtain in pleats on a wire, from x0 to x1."""
    for k in range(folds):
        a, b = x0 + (x1 - x0) * k / folds, x0 + (x1 - x0) * (k + 1) / folds
        ya, yb = y - 0.035 * (k % 2), y - 0.035 * ((k + 1) % 2)
        shade = colour if k % 2 else tuple(int(v * 0.82) for v in colour)
        face([(a, ya, z0), (b, yb, z0), (b, yb, z1), (a, ya, z1)], (0, -1, 0), PAINT, shade, both=True)


def bedding(x0, x1, y0, y1, z, blanket, head, seed):
    """A blanket that somebody threw back and a pillow with a dent. head: -1 when the head is at x0, 1 at x1."""
    rng = np.random.default_rng(seed)
    foot, chest = (x1 - 0.04, x0 + 0.62) if head < 0 else (x0 + 0.04, x1 - 0.62)
    xs = np.linspace(min(foot, chest), max(foot, chest), 8)
    ys = [y0 - 0.012, y0 + 0.02, y0 + 0.30, y0 + 0.58, y1 - 0.03]
    heights = z + rng.uniform(0.02, 0.10, (len(xs), len(ys)))
    heights[:, 0] = z - rng.uniform(0.03, 0.08, len(xs))       # it hangs over the front
    heights[:, 1] = z + rng.uniform(0.02, 0.05, len(xs))
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            pts = [(xs[i], ys[j], heights[i, j]), (xs[i + 1], ys[j], heights[i + 1, j]),
                   (xs[i + 1], ys[j + 1], heights[i + 1, j + 1]), (xs[i], ys[j + 1], heights[i, j + 1])]
            normal = np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[3], pts[0]))
            fold = 1.0 + 0.12 * math.sin(i * 2.1 + j * 1.3)
            face(pts, normal, PAINT, tuple(min(255, int(v * fold)) for v in blanket))
    a, b = (x0 + 0.10, x0 + 0.48) if head < 0 else (x1 - 0.48, x1 - 0.10)
    c, d, m_, n_ = y0 + 0.24, y1 - 0.08, (a + b) / 2, (y0 + y1) / 2 + 0.08
    rim = [(a, c), (m_, c - 0.02), (b, c), (b, n_), (b, d), (m_, d + 0.02), (a, d), (a, n_)]
    for k in range(8):
        (ax, ay), (bx, by) = rim[k], rim[(k + 1) % 8]
        face([(ax, ay, z + 0.015), (bx, by, z + 0.015), (m_, n_, z + 0.09)], (0, 0, 1), PAINT, WHITEP)


def bunk(x0, x1, z, y1, depth=0.85, blanket=None, head=-1, drawn=0.0, seed=1):
    """A bunk against the wall at y1: a frame, a mattress thinner than it, a rail, a lamp and a curtain.
    blanket None: nobody has slept here for a month. drawn: the part of the curtain that is drawn."""
    y0 = y1 - depth
    box((x0, y0, z), (x1, y1, z + 0.05), WOOD, WOODEN)
    box((x0, y0, z + 0.05), (x1, y0 + 0.035, z + 0.22), WOOD, WOODEN, skip='z')          # the board that keeps the sleeper in
    for x in (x0, x1 - 0.04):
        box((x, y0 + 0.035, z + 0.05), (x + 0.04, y1, z + 0.36), WOOD, WOODEN, skip='z')
    for x in (x0 + 0.45, (x0 + x1) / 2, x1 - 0.45):
        rod((x, y0 + 0.017, z + 0.22), (x, y0 + 0.017, z + 0.36), 0.012, STEEL, BRASS, 5, caps=False)
    rod((x0 + 0.45, y0 + 0.017, z + 0.36), (x1 - 0.45, y0 + 0.017, z + 0.36), 0.016, STEEL, BRASS, 6)
    lx = x0 + 0.22 if head < 0 else x1 - 0.22
    rod((lx, y1, z + 0.62), (lx, y1 - 0.09, z + 0.60), 0.008, STEEL, BRASS, 4, caps=False)
    rod((lx, y1 - 0.10, z + 0.63), (lx, y1 - 0.10, z + 0.55), 0.025, PAINT, (60, 110, 80) if blanket else DARK, 8, end=0.065)
    rod((x0, y0 - 0.02, z + 1.02), (x1, y0 - 0.02, z + 1.02), 0.006, STEEL, DARK, 4)
    wide = max(drawn * (x1 - x0), 0.20)
    a, b = (x0 + 0.02, x0 + wide) if head < 0 else (x1 - wide, x1 - 0.02)      # at the head of the bunk
    for x in (x0 + 0.02, x1 - 0.02):                                            # the two posts of the wire
        rod((x, y0 - 0.02, z + 0.20), (x, y0 - 0.02, z + 1.03), 0.012, STEEL, DARK, 4, caps=False)
    curtain(a, b, y0 - 0.02, z + 0.10, z + 1.02, max(int(wide / 0.07), 5))
    if blanket:
        box((x0 + 0.05, y0 + 0.045, z + 0.05), (x1 - 0.05, y1, z + 0.13), PAINT, (222, 218, 200), skip='zY')
        bedding(x0, x1, y0 + 0.045, y1, z + 0.13, blanket, head, seed)
    else:
        for k in range(7):                                                             # the bare boards of the bottom
            x = x0 + 0.12 + 0.26 * k
            box((x, y0 + 0.05, z + 0.05), (x + 0.10, y1, z + 0.065), WOOD, (214, 170, 130), skip='zY')
        rx = x0 + 0.24 if head < 0 else x1 - 0.24
        rod((rx, y0 + 0.08, z + 0.20), (rx, y1 - 0.05, z + 0.20), 0.14, PAINT, (206, 200, 178), 12)
        for y in (y0 + 0.24, y1 - 0.22):
            rod((rx, y, z + 0.20), (rx, y + 0.05, z + 0.20), 0.147, PAINT, (90, 70, 50), 12, caps=False)


move(y=CREW_N - NORTH)
# Two bunks above one another at the aft end, and one beside them. The upper one has been empty for a month.
bunk(-5.97, -3.97, F + 0.22, NORTH, blanket=(128, 56, 46), head=-1, seed=2)
bunk(-5.97, -3.97, F + 1.30, NORTH, head=-1)
bunk(-3.87, -1.87, F + 0.22, NORTH, blanket=(62, 92, 126), head=1, drawn=0.34, seed=5)
y0 = NORTH - 0.85
for x0 in (-5.97, -3.87):
    box((x0 + .05, y0 + 0.05, F), (x0 + 1.95, NORTH, F + 0.22), WOOD, DARK_WOOD, skip='zZY')
    for x in (x0 + .5, x0 + 1.3):
        rod((x, y0 + 0.035, F + 0.11), (x + 0.2, y0 + 0.035, F + 0.11), 0.012, STEEL, BRASS, 5)
    solid((x0, y0, F), (x0 + 2.0, NORTH, F + 0.47))
for x in (-5.97, -4.02):
    box((x, y0, F), (x + 0.05, y0 + 0.05, F + 1.52), WOOD, DARK_WOOD, skip='z')
for x in (-4.45, -4.09):                                                                    # the ladder
    box((x, y0 - 0.05, F), (x + 0.035, y0 - 0.015, F + 1.44), STEEL, CHROME, skip='z')
for z in (0.55, 0.85, 1.15):
    box((-4.415, y0 - 0.05, F + z), (-4.09, y0 - 0.02, F + z + 0.025), STEEL, CHROME)
solid((-5.97, y0, F + 1.30), (-3.97, NORTH, F + 1.66))
solid((-4.45, y0 - 0.05, F), (-4.05, y0, F + 1.44))                                          # the ladder
solid((-2.55, y0 - 0.06, F + 0.47), (-1.87, y0, F + 1.24))                                   # the drawn curtain
sheet('ms_left', '-y', NORTH, -4.70, F + 1.93, 0.30, 0.30, -4)
sheet('ms_photo1', '-y', NORTH, -4.80, F + 0.88, 0.30, 0.245, 3)
sheet('ms_photo2', '-y', NORTH, -2.85, F + 0.88, 0.32, 0.26, -4)
sheet('ms_photo3', '-y', NORTH, -3.40, F + 0.84, 0.28, 0.23, 5)
box((-3.75, NORTH - 0.24, F + 1.62), (-2.20, NORTH, F + 1.65), WOOD, WOODEN)              # a shelf with books
x = -3.68
for k, colour in enumerate(((150, 40, 34), (40, 60, 110), (60, 100, 70), (200, 180, 120), (100, 60, 90), (40, 60, 110))):
    w = 0.035 + 0.008 * (k % 3)
    box((x, NORTH - 0.18, F + 1.65), (x + w, NORTH - 0.02, F + 1.85 + 0.02 * (k % 2)), PAINT, colour, skip='z')
    x += w + 0.004
rod((-2.45, NORTH - 0.13, F + 1.65), (-2.45, NORTH - 0.13, F + 1.75), 0.07, PAINT, (80, 120, 130), 10)
move()
# Lockers against the shower.
for n, y in enumerate((-11.55, -11.03, -10.51)):
    box((SHOWER_X, y, F), (SHOWER_X + 0.45, y + 0.50, F + 1.85), STEEL, (150, 170, 176), skip='xz')
    for k in range(3):
        box((SHOWER_X + 0.45, y + 0.10, F + 1.45 + 0.06 * k), (SHOWER_X + 0.456, y + 0.40, F + 1.475 + 0.06 * k), STEEL, DARK, skip='x')
    box((SHOWER_X + 0.45, y + 0.40, F + 0.90), (SHOWER_X + 0.48, y + 0.43, F + 1.04), STEEL, CHROME)
solid((SHOWER_X, -11.55, F), (SHOWER_X + 0.45, -10.01, F + 1.85))
box((SHOWER_X + 0.05, -11.35, F + 1.85), (SHOWER_X + 0.40, -10.75, F + 2.05), WOOD, (200, 160, 120))     # a case
# A small table under the window with a letter home half written, and its chair.
table(-4.10, -13.44, -3.10, -12.84, F, 0.74, (214, 176, 140), rim=False)
chair(-3.60, -12.30, F, -90)
chair(-4.75, -12.25, F, 90)
flat_sheet('ms_log', -3.70, -13.10, F + 0.746, 0.21, 0.24, 270)
rod((-3.52, -13.16, F + 0.747), (-3.40, -13.05, F + 0.747), 0.006, PAINT, BLUE, 5)
mug(-3.25, -13.20, F + 0.74, (70, 120, 90))
# A wash basin, a towel, socks on a line and a rug.
box((-5.95, -13.46, F + 0.80), (-5.40, -13.10, F + 0.90), PAINT, WHITEP)
box((-5.87, -13.40, F + 0.895), (-5.48, -13.16, F + 0.901), PAINT, (176, 190, 196), skip='z')
rod((-5.68, -13.44, F + 0.90), (-5.68, -13.44, F + 1.02), 0.012, STEEL, CHROME, 6)
rod((-5.68, -13.44, F + 1.02), (-5.68, -13.31, F + 1.00), 0.011, STEEL, CHROME, 6)
box((-5.72, -13.44, F), (-5.62, -13.34, F + 0.80), PAINT, WHITEP, skip='zZ')
solid((-5.95, -13.46, F), (-5.40, -13.10, F + 0.92))
rod((-5.25, -13.45, F + 1.10), (-4.55, -13.45, F + 1.10), 0.012, STEEL, CHROME, 5)
box((-5.15, -13.46, F + 0.62), (-4.77, -13.43, F + 1.11), PAINT, (110, 150, 170))
LINE_Y = -10.35
rod((SHOWER_X, LINE_Y, C - 0.25), (CREW_E, LINE_Y, C - 0.25), 0.004, PAINT, DARK, 4)


def cloth(x, z, width, height, colour):
    box((x, LINE_Y - 0.005, C - z - height), (x + width, LINE_Y + 0.005, C - z), PAINT, colour)


for x, colour in ((-5.55, WHITEP), (-5.37, WHITEP), (-2.45, (196, 70, 56)), (-2.27, (196, 70, 56))):     # socks
    cloth(x, 0.25, 0.07, 0.20, colour)
    cloth(x, 0.45, 0.13, 0.07, colour)
SHIRT, SHIRT_DARK = (96, 116, 152), (62, 76, 106)


def shirt_part(corners, colour, proud=0.0):
    """A flat piece of the shirt on the line, seen from both sides. corners: (x, depth below the ceiling)."""
    for side in (-1, 1):
        face([(x, LINE_Y + side * (0.004 + proud), C - z) for x, z in corners], (0, side, 0), PAINT, colour)


shirt_part(((-3.32, 0.26), (-3.04, 0.26), (-3.06, 0.66), (-3.01, 0.78), (-3.35, 0.78), (-3.30, 0.66)), SHIRT)
for side in (-1, 1):
    at = lambda dx, z: (-3.18 + side * dx, z)
    shirt_part((at(0.14, 0.26), at(0.19, 0.31), at(0.27, 0.66), at(0.19, 0.69), at(0.11, 0.38)), SHIRT, 0.001)
    shirt_part((at(0.24, 0.64), at(0.28, 0.69), at(0.20, 0.72), at(0.18, 0.67)), SHIRT_DARK, 0.002)         # its cuff
    shirt_part((at(0.0, 0.31), at(0.09, 0.255), at(0.07, 0.34)), SHIRT_DARK, 0.002)                        # its collar
    box((-3.19 + side * 0.11, LINE_Y - 0.014, C - 0.29), (-3.17 + side * 0.11, LINE_Y + 0.014, C - 0.23), WOOD)  # its pegs
shirt_part(((-3.186, 0.31), (-3.174, 0.31), (-3.174, 0.78), (-3.186, 0.78)), SHIRT_DARK, 0.002)
shirt_part(((-3.29, 0.39), (-3.22, 0.39), (-3.22, 0.47), (-3.29, 0.47)), SHIRT_DARK, 0.002)                 # its pocket
box((-5.4, -11.6, F + 0.002), (-2.7, -10.2, F + 0.008), PAINT, (140, 84, 64), skip='z')
box((-5.2, -11.4, F + 0.008), (-2.9, -10.4, F + 0.010), PAINT, (186, 150, 108), skip='z')
ceiling_lamp(-4.0, -11.3, C)

# ---------------------------------------------------------------- the lobby of the bridge
lifebuoy(1, (4.6, B_WEST + 0.035, FA + 1.55))
box((2.92, -1.70, FA + 1.60), (2.96, -0.40, FA + 1.68), WOOD, (170, 120, 90), skip='x')
coat(2.98, -1.38, FA + 0.02, (222, 176, 40))
coat(2.98, -0.78, FA + 0.02, (52, 66, 90))
rod((3.02, -0.80, FA + 1.68), (3.02, -0.80, FA + 1.76), 0.13, PAINT, WHITEP, 12, end=0.09)
rod((3.3, B_WEST + 0.14, FA), (3.3, B_WEST + 0.14, FA + 0.55), 0.10, PAINT, (188, 40, 34), 10)
solid((3.18, B_WEST, FA), (3.42, B_WEST + 0.26, FA + 0.62))
for x in (5.2, 6.0, 6.8):                                                                   # lockers for flags
    box((x, B_WEST, FA), (x + 0.75, B_WEST + 0.45, FA + 0.90), WOOD, (170, 126, 100), skip='y')
    box((x + 0.06, B_WEST + 0.45, FA + 0.08), (x + 0.69, B_WEST + 0.47, FA + 0.82), WOOD, (196, 150, 118), skip='y')
    box((x + 0.33, B_WEST + 0.47, FA + 0.60), (x + 0.42, B_WEST + 0.49, FA + 0.64), STEEL, BRASS)
solid((5.2, B_WEST, FA), (7.55, B_WEST + 0.47, FA + 0.90))
for i, colour in enumerate(((190, 40, 34), WHITEP, (30, 60, 140), (230, 190, 40), (190, 40, 34))):   # rolled flags
    rod((5.3 + 0.2 * i, B_WEST + 0.22, FA + 0.90), (5.3 + 0.2 * i, B_WEST + 0.22, FA + 1.0), 0.07, PAINT, colour, 8)
sheet('ms_orders', '+y', B_WEST, 6.9, FA + 1.55, 0.42, 0.42, 1)
LOBBY_N = -0.20                                                                           # the wall with the cabin door
for x in (5.05, 6.35):
    box((x, LOBBY_N - 0.38, FA), (x + 0.06, LOBBY_N - 0.02, FA + 0.42), WOOD, (130, 90, 62), skip='z')
for y in (LOBBY_N - 0.40, LOBBY_N - 0.26, LOBBY_N - 0.12):
    box((4.95, y, FA + 0.42), (6.50, y + 0.11, FA + 0.46), WOOD, (196, 140, 104))
for z in (0.60, 0.74):
    box((4.95, LOBBY_N - 0.03, FA + z), (6.50, LOBBY_N, FA + z + 0.09), WOOD, (196, 140, 104), skip='Y')
solid((4.95, LOBBY_N - 0.40, FA), (6.50, LOBBY_N, FA + 0.46))
box((6.85, LOBBY_N - 0.46, FA), (7.65, LOBBY_N - 0.02, FA + 0.42), WOOD, (112, 78, 60), solid=True, skip='z')   # a sea chest
box((6.83, LOBBY_N - 0.48, FA + 0.42), (7.67, LOBBY_N, FA + 0.47), WOOD, (146, 100, 74))
for x in (6.97, 7.49):
    box((x, LOBBY_N - 0.49, FA + 0.02), (x + 0.04, LOBBY_N - 0.46, FA + 0.47), STEEL, DARK, skip='Y')
box((5.24, LOBBY_N - 0.03, FA + 1.21), (6.22, LOBBY_N, FA + 2.01), WOOD, (120, 80, 56), skip='Y')
sheet('ms_photo2', '-y', LOBBY_N - 0.03, 5.73, FA + 1.61, 0.86, 0.70)
ceiling_lamp(4.3, -2.2, CA)
ceiling_lamp(7.0, -1.2, CA)

# ---- the stair up to the wheelhouse
STAIR_STEPS, GOING = 11, 0.27
rise = (FW - FA) / STAIR_STEPS
start = MID - GOING * (STAIR_STEPS - 1)
for k in range(1, STAIR_STEPS):
    xa, top = start + (k - 1) * GOING, FA + k * rise
    box((xa, STAIR_Y[0] + .02, FA), (xa + GOING, STAIR_Y[1] - .02, top), STEEL, (150, 156, 160), solid=True, skip='z')
    box((xa - 0.01, STAIR_Y[0] + .02, top), (xa + 0.06, STAIR_Y[1] - .02, top + 0.005), STEEL, BRASS, skip='z')
for y in (STAIR_Y[0] + 0.05, STAIR_Y[1] - 0.05):
    for k in range(1, STAIR_STEPS):                                                         # nobody steps off the side
        xa = start + (k - 1) * GOING
        solid((xa, y - 0.02, FA), (xa + GOING, y + 0.02, FA + k * rise + 0.95))
    rod((start, y, FA + 0.95), (MID, y, FW + 0.95), 0.025, WOOD, (210, 160, 120), 8)
    for k in (0, 3, 7, 10):
        x = start + k * GOING
        rod((x, y, FA + k * rise), (x, y, FA + k * rise + 0.95), 0.018, STEEL, BRASS, 6)
stairs.add(p, (start - 0.14, (STAIR_Y[0] + STAIR_Y[1]) / 2, FA), (MID + 0.14, (STAIR_Y[0] + STAIR_Y[1]) / 2, FW), 1.3, STAIR_STEPS)

# ---------------------------------------------------------------- the captain's cabin
# The bunk along the back wall, on its drawers.
move(y=CABIN_N - B_CABIN)
bunk(5.95, 8.45, FA + 0.42, B_CABIN, 0.92, blanket=(52, 72, 104), head=1, seed=8)
box((5.95, B_CABIN - 0.88, FA), (8.45, B_CABIN, FA + 0.42), WOOD, (180, 120, 90), skip='zZY')
for x in (6.3, 7.1, 7.9):
    box((x, B_CABIN - 0.895, FA + 0.08), (x + 0.55, B_CABIN - 0.88, FA + 0.36), WOOD, (206, 150, 116), skip='Y')
    box((x + 0.22, B_CABIN - 0.915, FA + 0.26), (x + 0.33, B_CABIN - 0.895, FA + 0.29), STEEL, BRASS)
solid((5.95, B_CABIN - 0.92, FA), (8.45, B_CABIN, FA + 0.45))
solid((5.95, B_CABIN - 0.92, FA + 0.45), (8.45, B_CABIN, FA + 0.66))
move(y=-0.45)
# The desk under its lamp: the log, the telegram under the blotter, the pawn ticket and the receipts.
table(7.65, 1.10, 8.46, 2.60, FA, 0.76, (200, 140, 104), rim=False)
box((7.70, 1.15, FA + 0.30), (8.42, 1.60, FA + 0.715), WOOD, (170, 118, 90))
box((7.69, 1.20, FA + 0.55), (7.70, 1.55, FA + 0.58), STEEL, BRASS)
chair(7.02, 1.85, FA, 0)
DT = FA + 0.76
box((7.74, 1.55, DT), (8.24, 2.15, DT + 0.004), PAINT, (46, 80, 60), skip='z')
flat_sheet('ms_log', 7.98, 1.83, DT + 0.006, 0.30, 0.30, 4)
flat_sheet('ms_telegram', 8.00, 2.30, DT + 0.007, 0.26, 0.175, -14)
flat_sheet('ms_pawn', 7.88, 1.40, DT + 0.006, 0.14, 0.14, 12)
for k, (x, y, t) in enumerate(((8.14, 1.33, -8), (8.17, 1.42, 10), (8.12, 1.50, -20))):
    flat_sheet('ms_food', x, y, DT + 0.006 + 0.001 * k, 0.085, 0.17, t)
rod((8.30, 2.46, DT), (8.30, 2.46, DT + 0.02), 0.085, STEEL, BRASS, 10)
rod((8.30, 2.46, DT + 0.02), (8.28, 2.44, DT + 0.34), 0.012, STEEL, BRASS, 6)
rod((8.28, 2.44, DT + 0.34), (8.14, 2.30, DT + 0.30), 0.03, PAINT, (50, 110, 80), 10, end=0.095)
mug(7.80, 2.46, DT, (44, 60, 110))
# The empty box of the sextant on the shelf over the desk.
box((8.20, 1.25, FA + 1.38), (MID, 2.45, FA + 1.41), WOOD, (170, 118, 90), skip='X')
box((8.24, 1.40, FA + 1.41), (8.46, 1.72, FA + 1.50), WOOD, (150, 96, 60))
box((8.45, 1.40, FA + 1.50), (8.47, 1.72, FA + 1.70), WOOD, (150, 96, 60))                  # its lid stands open
box((8.262, 1.425, FA + 1.50), (8.438, 1.695, FA + 1.502), PAINT, (60, 100, 70), skip='z')
y = 1.95
for k, colour in enumerate(((40, 60, 110), (120, 40, 34), (60, 90, 60), (200, 180, 130), (40, 60, 110))):
    box((8.24, y, FA + 1.41), (8.42, y + 0.05, FA + 1.66 + 0.02 * (k % 2)), PAINT, colour)
    y += 0.056
sheet('ms_photo3', '-x', MID, 3.00, FA + 1.55, 0.40, 0.33, -1)
move()
sheet('ms_photo1', '+y', -0.08, 6.6, FA + 1.55, 0.62, 0.50)
# Wardrobe, a barometer, a framed chart and a rug.
move(y=-0.55)
box((B_AFT, 2.55, FA), (B_AFT + 0.55, 3.95, FA + 1.95), WOOD, (176, 120, 92), skip='x')
for y in (2.58, 3.27):
    box((B_AFT + 0.55, y, FA + 0.10), (B_AFT + 0.565, y + 0.65, FA + 1.88), WOOD, (198, 140, 108), skip='x')
    box((B_AFT + 0.565, y + (0.56 if y < 3 else 0.06), FA + 0.95), (B_AFT + 0.585, y + (0.59 if y < 3 else 0.09), FA + 1.15), STEEL, BRASS)
solid((B_AFT, 2.55, FA), (B_AFT + 0.57, 3.95, FA + 1.95))
move(y=CABIN_N - B_CABIN)
box((4.65, B_CABIN - 0.03, FA + 0.95), (5.9, B_CABIN, FA + 2.05), WOOD, (120, 80, 56), skip='Y')
sheet('ms_chart', '-y', B_CABIN - 0.03, 5.275, FA + 1.50, 1.12, 0.98)
rod((6.25, B_CABIN, FA + 1.65), (6.25, B_CABIN - 0.05, FA + 1.65), 0.13, STEEL, BRASS, 14)
rod((6.25, B_CABIN - 0.05, FA + 1.65), (6.25, B_CABIN - 0.052, FA + 1.65), 0.10, PAINT, WHITEP, 14)
box((6.245, B_CABIN - 0.056, FA + 1.65), (6.255, B_CABIN - 0.052, FA + 1.73), PAINT, BLACK)
move(y=-0.45)
box((4.6, 1.3, FA + 0.002), (6.8, 2.9, FA + 0.008), PAINT, (120, 48, 40), skip='z')
box((4.8, 1.5, FA + 0.008), (6.6, 2.7, FA + 0.010), PAINT, (176, 130, 90), skip='z')
move(y=-0.55)
table(B_AFT + 0.02, 1.05, B_AFT + 0.55, 1.75, FA, 0.55, (200, 140, 104), rim=False)          # the low table with a kettle
rod((B_AFT + 0.28, 1.30, FA + 0.55), (B_AFT + 0.28, 1.30, FA + 0.76), 0.085, STEEL, CHROME, 10, end=0.06)
mug(B_AFT + 0.30, 1.56, FA + 0.55, WHITEP)
move()
ceiling_lamp(5.7, 1.4, FA + 2.30)

# ---------------------------------------------------------------- the wheelhouse
W = FW
# The consoles under the windows, with a gap before the wheel to look down the deck.
for y0, y1 in ((-4.70, -1.60), (2.60, 5.70)):
    box((15.10, y0, W), (FRONT, y1, W + 0.86), PAINT, (132, 150, 140), skip='zX', solid=True)
    pts = [(15.05, y0, W + 0.86), (15.05, y1, W + 0.86), (FRONT, y1, W + 1.04), (FRONT, y0, W + 1.04)]
    q.face(pts, (-0.23, 0, 1), PAINT, (80, 92, 90))
    for y_end, n in ((y0, -1), (y1, 1)):
        q.face([(15.05, y_end, W + 0.86), (FRONT, y_end, W + 0.86), (FRONT, y_end, W + 1.04)], (0, n, 0), PAINT, (132, 150, 140))
    k, y = 0, y0 + 0.25
    while y < y1 - 0.25:
        x, z = 15.34, W + 0.93
        if k % 3 == 0:
            rod((x, y, z - .02), (x - .012, y, z + .035), 0.085, STEEL, BRASS, 10)
            rod((x - .012, y, z + .035), (x - .013, y, z + .038), 0.065, PAINT, WHITEP, 10)
        else:
            for j in range(3):
                box((x - .05 + .05 * (j % 2), y - .1 + .08 * j, z - .01), (x - .02 + .05 * (j % 2), y - .07 + .08 * j, z + .045), PAINT,
                    ((200, 60, 50), (60, 150, 80), (230, 200, 80), (40, 40, 44))[(k + j) % 4])
        k, y = k + 1, y + 0.36
# The wheel on its stand. The helmsman stands behind it and looks forward.
WY = 0.72
box((14.00, WY - 0.20, W), (14.38, WY + 0.20, W + 0.90), WOOD, (170, 116, 84), skip='z', solid=True)
box((14.03, WY - 0.16, W + 0.90), (14.34, WY + 0.16, W + 1.05), STEEL, BRASS)
rod((14.00, WY, W + 0.95), (13.86, WY, W + 0.95), 0.05, STEEL, BRASS, 8)
centre = np.array((13.87, WY, W + 0.95))
ring(0, centre, 0.43, 0.055, WOOD, (196, 130, 80), 20)
ring(0, centre + (-0.02, 0, 0), 0.43, 0.055, WOOD, (170, 108, 66), 20)
for k in range(8):
    a = k * math.pi / 4
    d = np.array((0, math.cos(a), math.sin(a)))
    rod(tuple(centre), tuple(centre + d * 0.40), 0.018, WOOD, (210, 150, 96), 6, caps=False)
    rod(tuple(centre + d * 0.42), tuple(centre + d * 0.55), 0.024, WOOD, (210, 150, 96), 6)
rod((13.82, WY, W + 0.95), (13.89, WY, W + 0.95), 0.075, STEEL, BRASS, 10)
solid((13.82, WY - 0.56, W + 0.40), (14.00, WY + 0.56, W + 1.50))
box((13.0, WY - 0.45, W + 0.002), (13.7, WY + 0.45, W + 0.012), STEEL, (60, 62, 60), skip='z')     # the grating under the feet
# The engine telegraph, at STOP.
TEL = (14.35, 2.05)
rod((*TEL, W), (*TEL, W + 0.05), 0.20, STEEL, BRASS, 12)
rod((*TEL, W + 0.05), (*TEL, W + 0.92), 0.065, STEEL, BRASS, 10)
rod((TEL[0] - .07, TEL[1], W + 1.11), (TEL[0] + .07, TEL[1], W + 1.11), 0.22, STEEL, BRASS, 16)
for side, x in ((-1, TEL[0] - 0.072), (1, TEL[0] + 0.072)):
    pts = [(x, TEL[1] + 0.2 * math.cos(2 * math.pi * k / 16), W + 1.11 + 0.2 * math.sin(2 * math.pi * k / 16)) for k in range(16)]
    q.face(pts, (side, 0, 0), 'ms_telegraph', uv=[(0.5 + side * 0.5 * math.cos(2 * math.pi * k / 16), 0.5 - 0.5 * math.sin(2 * math.pi * k / 16)) for k in range(16)], light=1.0)
for side in (-1, 1):
    y = TEL[1] + side * 0.24
    rod((TEL[0], y, W + 1.11), (TEL[0], y, W + 1.36), 0.018, STEEL, BRASS, 6)
    rod((TEL[0], y - 0.04, W + 1.36), (TEL[0], y + 0.04, W + 1.36), 0.028, PAINT, BLACK, 8)
solid((TEL[0] - .2, TEL[1] - .27, W), (TEL[0] + .2, TEL[1] + .27, W + 1.4))
# The compass in its stand.
CP = (14.35, -0.62)
rod((*CP, W), (*CP, W + 1.02), 0.16, WOOD, (170, 116, 84), 12, end=0.11)
rod((*CP, W + 1.02), (*CP, W + 1.14), 0.17, STEEL, BRASS, 14)
rod((*CP, W + 1.14), (*CP, W + 1.30), 0.14, STEEL, BRASS, 14, end=0.05)
for side in (-1, 1):
    rod((CP[0], CP[1] + side * 0.24, W + 1.08), (CP[0], CP[1] + side * 0.24, W + 1.10), 0.075, PAINT, (50, 110, 70) if side < 0 else (190, 40, 34), 10)
    rod((CP[0], CP[1], W + 1.07), (CP[0], CP[1] + side * 0.24, W + 1.07), 0.012, STEEL, BRASS, 6)
solid((CP[0] - .18, CP[1] - .32, W), (CP[0] + .18, CP[1] + .32, W + 1.3))
# The radar, with its hood, to port.
box((13.95, 3.55, W), (14.65, 4.25, W + 0.95), PAINT, (132, 150, 140), skip='z', solid=True)
box((14.0, 3.60, W + 0.95), (14.6, 4.20, W + 1.0), STEEL, DARK)
q.face([(14.05, 3.65, W + 1.001), (14.55, 3.65, W + 1.001), (14.55, 4.15, W + 1.001), (14.05, 4.15, W + 1.001)], (0, 0, 1), 'ms_scope',
       uv=[(1, 1), (1, 0), (0, 0), (0, 1)], light=1.0)
for k in range(4):
    rod((13.955, 3.70 + 0.13 * k, W + 0.80), (13.925, 3.70 + 0.13 * k, W + 0.80), 0.026, STEEL, BLACK, 8)
# The captain's chair on its post, to starboard, where one sees the whole deck.
PX, PY = 14.20, -2.90
rod((PX, PY, W), (PX, PY, W + 0.04), 0.28, STEEL, DARK, 12)
rod((PX, PY, W + 0.04), (PX, PY, W + 0.56), 0.05, STEEL, CHROME, 8)
box((PX - 0.24, PY - 0.26, W + 0.56), (PX + 0.24, PY + 0.26, W + 0.66), PAINT, (120, 66, 40))
box((PX - 0.30, PY - 0.26, W + 0.66), (PX - 0.20, PY + 0.26, W + 1.25), PAINT, (120, 66, 40))
for side in (-1, 1):
    box((PX - 0.22, PY + side * 0.26 - 0.03, W + 0.82), (PX + 0.18, PY + side * 0.26 + 0.03, W + 0.87), WOOD, (190, 130, 90))
    rod((PX + 0.1, PY + side * 0.26, W + 0.66), (PX + 0.1, PY + side * 0.26, W + 0.83), 0.016, STEEL, CHROME, 6)
box((PX + 0.3, PY - 0.2, W + 0.26), (PX + 0.34, PY + 0.2, W + 0.29), STEEL, CHROME)
rod((PX, PY, W + 0.27), (PX + 0.32, PY, W + 0.27), 0.02, STEEL, CHROME, 6)
solid((PX - 0.30, PY - 0.29, W), (PX + 0.30, PY + 0.29, W + 0.66))
solid((PX - 0.30, PY - 0.26, W + 0.66), (PX - 0.20, PY + 0.26, W + 1.25))
# Binoculars and a mug on the console, a thermos.
for y in (-2.45, -2.33):
    rod((15.14, y, W + 0.93), (15.30, y, W + 0.965), 0.036, PAINT, BLACK, 10, end=0.028)
box((15.17, -2.43, W + 0.925), (15.23, -2.35, W + 0.955), PAINT, BLACK)
mug(15.16, -3.60, W + 0.885, (190, 70, 50))
# The box of the binoculars, open: they lie in it.
for low, high in (((15.11, -2.54), (15.34, -2.52)), ((15.11, -2.26), (15.34, -2.24)), ((15.11, -2.52), (15.13, -2.26)), ((15.32, -2.52), (15.34, -2.26))):
    box((*low, W + 0.87), (*high, W + 0.99), WOOD, (150, 96, 60), skip='z')
box((15.34, -2.54, W + 0.97), (15.36, -2.24, W + 1.24), WOOD, (150, 96, 60))                  # its lid
# The coffee pot in its holder, so that it stays where it is when the ship rolls.
rod((15.22, 3.05, W + 0.875), (15.22, 3.05, W + 0.89), 0.12, STEEL, BRASS, 12)
rod((15.22, 3.05, W + 0.89), (15.22, 3.05, W + 1.14), 0.085, STEEL, CHROME, 12, end=0.065)
rod((15.22, 3.05, W + 1.14), (15.22, 3.05, W + 1.17), 0.04, PAINT, BLACK, 8)
rod((15.22, 2.985, W + 0.94), (15.22, 2.93, W + 1.10), 0.012, PAINT, BLACK, 5)
for k in range(3):
    a = 2 * math.pi * k / 3 + 0.5
    post = (15.22 + 0.11 * math.cos(a), 3.05 + 0.11 * math.sin(a))
    rod((*post, W + 0.88), (*post, W + 1.00), 0.009, STEEL, BRASS, 5)
for k in range(10):
    a, b = 2 * math.pi * k / 10, 2 * math.pi * (k + 1) / 10
    rod((15.22 + 0.11 * math.cos(a), 3.05 + 0.11 * math.sin(a), W + 1.00), (15.22 + 0.11 * math.cos(b), 3.05 + 0.11 * math.sin(b), W + 1.00), 0.009, STEEL, BRASS, 4, caps=False)
# The radio desk at the port wall.
table(10.55, 5.44, 12.15, 6.08, W, 0.76, (200, 140, 104), rim=False)
RT = W + 0.76
box((11.42, 5.68, RT), (12.05, 6.04, RT + 0.28), STEEL, (110, 126, 112))
solid((11.20, 5.46, RT), (12.05, 6.04, RT + 0.28))
box((11.50, 5.674, RT + 0.17), (11.78, 5.68, RT + 0.24), PAINT, (250, 210, 120))
for x in (11.54, 11.66, 11.78):
    rod((x, 5.68, RT + 0.08), (x, 5.655, RT + 0.08), 0.028, STEEL, BLACK, 10)
for k in range(5):
    box((11.85, 5.672, RT + 0.05 + 0.04 * k), (11.98, 5.68, RT + 0.065 + 0.04 * k), STEEL, BLACK)
rod((11.28, 5.80, RT), (11.28, 5.80, RT + 0.06), 0.05, STEEL, BLACK, 10)                   # the handset on its cord
box((11.20, 5.76, RT + 0.06), (11.36, 5.84, RT + 0.11), PAINT, BLACK)
rod((11.36, 5.80, RT + 0.05), (11.46, 5.74, RT + 0.01), 0.008, PAINT, BLACK, 5)
box((10.68, 5.55, RT), (11.02, 5.92, RT + 0.03), PAINT, (60, 80, 110))
flat_sheet('ms_log', 10.85, 5.735, RT + 0.032, 0.28, 0.30, 90)
chair(11.20, 4.86, W, 90)
sheet('ms_radio', '-y', B_EAST, 11.0, W + 1.50, 0.52, 0.52)
rod((12.45, B_EAST - 0.03, W + 1.65), (12.45, B_EAST, W + 1.65), 0.19, STEEL, BRASS, 14)      # the clock
rod((12.45, B_EAST - 0.034, W + 1.65), (12.45, B_EAST - 0.03, W + 1.65), 0.16, PAINT, WHITEP, 14)
box((12.444, B_EAST - 0.04, W + 1.65), (12.456, B_EAST - 0.034, W + 1.78), PAINT, BLACK)
box((12.45, B_EAST - 0.04, W + 1.644), (12.54, B_EAST - 0.034, W + 1.656), PAINT, BLACK)
# The chart table at the back, with its lamp, the chart, dividers and a rule.
table(8.66, 0.40, 9.62, 2.60, W, 0.92, (200, 140, 104), rim=False)
box((8.70, 0.46, W + 0.20), (9.56, 2.54, W + 0.78), WOOD, (176, 124, 94), skip='x')          # the drawers of the charts
for k in range(4):
    box((9.56, 0.52, W + 0.24 + 0.13 * k), (9.575, 2.48, W + 0.35 + 0.13 * k), WOOD, (206, 154, 116), skip='x')
    rod((9.59, 1.38, W + 0.295 + 0.13 * k), (9.59, 1.62, W + 0.295 + 0.13 * k), 0.009, STEEL, BRASS, 5)
CT = W + 0.92
flat_sheet('ms_chart', 9.14, 1.45, CT + 0.006, 0.90, 1.05, 180)
for dy in (-0.07, 0.05):
    rod((9.30, 1.90, CT + 0.03), (9.10, 1.90 + dy, CT + 0.012), 0.007, STEEL, BRASS, 5)
box((8.94, 0.80, CT + 0.006), (9.02, 1.35, CT + 0.016), PAINT, (236, 224, 190))
rod((9.20, 1.05, CT + 0.012), (9.34, 1.20, CT + 0.012), 0.006, PAINT, (210, 160, 40), 5)
rod((8.78, 2.45, CT), (8.78, 2.45, CT + 0.34), 0.012, STEEL, BRASS, 6)
rod((8.78, 2.45, CT + 0.34), (9.00, 2.25, CT + 0.32), 0.03, STEEL, BRASS, 10, end=0.08)
for k, (y, colour) in enumerate(((3.0, WHITEP), (3.14, (222, 208, 170)), (3.28, (200, 215, 225)))):
    rod((8.75, y, W), (8.75, y, W + 0.78 - 0.07 * k), 0.045, PAINT, colour, 8)
box((8.64, 2.86, W), (8.86, 3.42, W + 0.30), WOOD, (170, 116, 84), skip='xz')
sheet('ms_orders', '+x', MID + .12, -0.80, W + 1.50, 0.42, 0.42)
sheet('ms_chart', '+x', MID + .12, 4.75, W + 1.50, 0.90, 0.90)
# Life jackets on a rack, to port, and the lifebuoy of the ship.
box((8.62, 5.00, W), (9.00, 6.05, W + 0.06), WOOD)
for k in range(4):
    y = 5.04 + 0.25 * k
    box((8.66, y, W + 0.06), (8.90, y + 0.22, W + 0.46), PAINT, (232, 104, 30))
    for side in (0.0, 0.14):                                                                # the two halves over the shoulders
        box((8.66, y + side, W + 0.46), (8.90, y + side + 0.08, W + 0.66), PAINT, (232, 104, 30), skip='z')
    for z in (0.16, 0.32):                                                                  # its straps
        box((8.90, y, W + z), (8.908, y + 0.22, W + z + 0.035), PAINT, BLACK, skip='x')
    box((8.90, y + 0.015, W + 0.52), (8.908, y + 0.065, W + 0.62), PAINT, WHITEP, skip='x')
solid((8.62, 5.0, W), (9.0, 6.08, W + 0.65))
lifebuoy(1, (10.0, B_WEST + 0.035, W + 1.45))
# A settee for the pilot along the starboard wall.
box((10.9, B_WEST, W), (12.9, B_WEST + 0.55, W + 0.34), WOOD, (150, 104, 80), skip='yz')
box((10.9, B_WEST + 0.06, W + 0.34), (12.9, B_WEST + 0.57, W + 0.45), PAINT, (80, 110, 100))
box((10.9, B_WEST, W + 0.34), (12.9, B_WEST + 0.12, W + 0.95), PAINT, (80, 110, 100), skip='y')
solid((10.9, B_WEST, W), (12.9, B_WEST + 0.57, W + 0.45))
solid((10.9, B_WEST, W + 0.45), (12.9, B_WEST + 0.12, W + 0.95))
# Two instrument stands beside the helmsman, with the way to the wheel between them.
move(x=1.25)
GREY_GREEN = (132, 150, 140)
for y0, y1 in ((-2.05, -0.45), (2.00, 3.20)):
    box((11.55, y0, W), (12.25, y1, W + 0.92), PAINT, GREY_GREEN, skip='z', solid=True)
    box((11.52, y0 - 0.03, W + 0.92), (12.28, y1 + 0.03, W + 0.95), WOOD, (170, 116, 84))
    for k in range(3):
        box((11.54, y0 + 0.12, W + 0.18 + 0.22 * k), (11.55, y1 - 0.12, W + 0.34 + 0.22 * k), PAINT, (112, 130, 120), skip='X')
        box((11.52, (y0 + y1) / 2 - 0.08, W + 0.28 + 0.22 * k), (11.54, (y0 + y1) / 2 + 0.08, W + 0.30 + 0.22 * k), STEEL, CHROME, skip='X')
box((11.62, -1.85, W + 0.95), (12.12, -1.25, W + 1.22), STEEL, (96, 112, 104))                    # the echo sounder and its paper
box((11.60, -1.78, W + 1.02), (11.62, -1.32, W + 1.18), PAINT, (232, 228, 210), skip='X')
for k in range(9):
    z = W + 1.05 + 0.028 * math.sin(k * 1.1)
    box((11.595, -1.76 + 0.047 * k, z), (11.60, -1.72 + 0.047 * k, z + 0.012), PAINT, BLACK, skip='X')
flat_sheet('ms_log', 11.90, -0.80, W + 0.956, 0.28, 0.32, 5)
mug(12.10, -0.55, W + 0.95, (60, 100, 150))
box((11.66, 2.15, W + 0.95), (12.12, 2.75, W + 1.00), WOOD, (120, 76, 50))                        # the barograph under its lid
rod((11.89, 2.28, W + 1.00), (11.89, 2.28, W + 1.14), 0.07, STEEL, BRASS, 10)
rod((11.89, 2.28, W + 1.14), (11.89, 2.60, W + 1.08), 0.006, STEEL, DARK, 5)
rod((11.89, 3.00, W + 0.95), (11.89, 3.00, W + 1.17), 0.06, PAINT, (190, 60, 50), 10, end=0.04)   # a hand lamp
move()
# A gyro repeater to port, its card under a brass hood.
rod((14.55, 4.95, W), (14.55, 4.95, W + 1.05), 0.055, STEEL, (132, 150, 140), 8)
rod((14.55, 4.95, W + 1.05), (14.55, 4.95, W + 1.15), 0.14, STEEL, BRASS, 12)
rod((14.55, 4.95, W + 1.05), (14.55, 4.95, W + 1.17), 0.12, PAINT, WHITEP, 12)
for k in range(8):
    a = k * math.pi / 4
    box((14.55 + 0.085 * math.cos(a) - 0.008, 4.95 + 0.085 * math.sin(a) - 0.008, W + 1.17),
        (14.55 + 0.085 * math.cos(a) + 0.008, 4.95 + 0.085 * math.sin(a) + 0.008, W + 1.174), PAINT, BLACK if k else (190, 40, 34), skip='z')
rod((14.55, 4.95, W), (14.55, 4.95, W + 0.03), 0.17, STEEL, DARK, 12)
solid((14.41, 4.81, W), (14.69, 5.09, W + 1.20))
# Oilskins, trousers and a sou'wester on hooks by the stair, boots under them.
box((MID + .12, -2.35, W + 1.62), (MID + .15, -1.15, W + 1.72), WOOD, (150, 100, 74), skip='x')
for y, colour in ((-2.08, (222, 176, 40)), (-1.66, (206, 112, 40))):
    coat(8.68, y, W, colour)
    for side in (-0.08, 0.08):
        rod((8.86, y + side, W), (8.86, y + side, W + 0.34), 0.055, PAINT, (30, 32, 30), 8, end=0.065)
        box((8.86, y + side - 0.05, W), (9.02, y + side + 0.05, W + 0.08), PAINT, (30, 32, 30), skip='zx')
rod((8.70, -1.30, W + 1.56), (8.70, -1.30, W + 1.68), 0.15, PAINT, (222, 176, 40), 10, end=0.05)
solid((8.62, -2.30, W), (9.02, -1.40, W + 0.40))
# The signal flags in their pigeonholes on the back wall.
box((MID + .12, 2.95, W + 0.85), (MID + .34, 3.75, W + 1.65), WOOD, (150, 100, 74), skip='x')
for i in range(4):
    for j in range(4):
        y, z = 2.99 + 0.185 * i, W + 0.89 + 0.185 * j
        box((MID + .34, y, z), (MID + .345, y + 0.165, z + 0.165), PAINT, BLACK, skip='x')
        rod((MID + .30, y + 0.083, z + 0.07), (MID + .40, y + 0.083, z + 0.07), 0.055, PAINT,
            ((190, 40, 34), (232, 226, 210), (40, 70, 150), (232, 190, 40))[(i + 3 * j) % 4], 8)
solid((MID + .12, 2.95, W), (MID + .42, 3.75, W + 1.65))
# Where the three wait for their money: a crate as a table before the settee, with cards, and a paraffin heater.
box((11.45, B_WEST + 0.80, W), (12.25, B_WEST + 1.35, W + 0.46), WOOD, (196, 150, 104), skip='z', solid=True)
for x in (11.47, 12.19):
    box((x, B_WEST + 1.35, W + 0.02), (x + 0.04, B_WEST + 1.36, W + 0.44), WOOD, (130, 90, 62))
for k, (x, y, t) in enumerate(((11.65, -4.05, 10), (11.73, -4.02, 34), (11.80, -3.98, 58), (12.02, -4.12, -20))):
    flat_sheet('ms_ceil', x, y, W + 0.462 + 0.001 * k, 0.065, 0.095, t)
mug(12.12, -3.92, W + 0.46, WHITEP)
mug(11.55, -3.90, W + 0.46, (190, 70, 50))
rod((13.20, B_WEST + 0.35, W), (13.20, B_WEST + 0.35, W + 0.55), 0.19, STEEL, (64, 74, 70), 12)
rod((13.20, B_WEST + 0.35, W + 0.18), (13.20, B_WEST + 0.35, W + 0.36), 0.195, PAINT, (236, 130, 40), 12, caps=False)
rod((13.20, B_WEST + 0.35, W + 0.55), (13.20, B_WEST + 0.35, W + 0.62), 0.12, STEEL, CHROME, 12)
solid((13.00, B_WEST + 0.15, W), (13.40, B_WEST + 0.55, W + 0.62))
for x, y in ((10.6, 0.6), (13.2, -1.6), (13.2, 3.0)):
    ceiling_lamp(x, y, CW)
q.make()

# ---------------------------------------------------------------------------------------------------------------- the doors
p.door('steel', (DOOR[0] - 0.03, WEST - 0.035, F), 0)
p.door('steel', (2.84, AFT_DOOR[0] - 0.03, FA), 90)
p.door('dark', ((CREW_E + ALLEY_W) / 2, -11.63, F), 90)
p.door('panel', (3.59, -0.14, FA), 0)

# ---------------------------------------------------------------------------------------------------------------- people
h = life.Home(p)
for name, x, y, z in (
        ('street', -8.5, -29.2, QUAY), ('gangway', -8.5, -27.0, QUAY), ('platform', -8.45, -15.35, QUAY), ('top', -7.75, -15.3, QUAY),
        ('foot', -4.7, -15.3, DECK), ('side', -4.3, -14.2, DECK), ('rail', -3.2, -14.3, DECK), ('at door', -0.89, -14.3, DECK),
        ('inside', -0.89, -12.6, F), ('alley', -0.89, -11.45, F), ('casing', -0.89, -8.2, F), ('mess door', 0.7, -11.45, F),
        ('mess', 1.2, -11.0, F), ('galley', 1.2, -10.5, F), ('stove', 3.0, -10.5, F), ('bench a', 2.04, -11.45, F), ('bench b', 3.10, -11.50, F),
        ('crew door', -0.89, -11.15, F), ('crew', -2.6, -11.15, F), ('cabin', -3.9, -11.0, F),
        ('by the bunk', -2.9, -10.55, F)):
    h.point(name, x, y, z)
h.link('street', 'gangway', 'platform', 'top', 'foot', 'side', 'at door', 'inside', 'alley', 'casing')
h.link('side', 'rail', 'at door')
h.link('alley', 'mess door', 'mess', 'galley', 'stove')
h.link('alley', 'crew door', 'crew', 'cabin', 'by the bunk')
h.link('mess', 'bench a')
h.link('stove', 'bench b')
h.spot('stove', 'stove', (3.1, -10.22), (0, 1), 'stand', F)
h.spot('sink', 'galley', (1.96, -10.20), (0, 1), 'wash', F)
h.spot('bench a', 'bench a', (1.55, -12.20), (1, 0), 'at_table', F, up=0.08)
h.spot('bench b', 'bench b', (3.54, -12.12), (-1, 0), 'eat', F, up=0.08)
h.spot('chair', 'cabin', (-4.75, -12.25), (0, 1), 'sit', F, up=0.08)
h.spot('bunk', 'by the bunk', (-2.87, -9.35), (0, -1), 'sleep_left', F, up=-0.24)
h.spot('engine', 'casing', (-0.89, -7.85), (0, 1), 'look', F)
h.spot('rail', 'rail', (-3.0, -14.75), (0, -1), 'look', DECK)
h.away(-26.0, -33.0, QUAY)
h.away(8.0, -34.0, QUAY)
h.person(210, 'man', {6: ('stove', 'sink'), 12: 'bench a', 14: 'rail', 16: ('stove', 'sink'), 20: 'bench a', 23: 'out'})   # the cook
h.person(50, 'man', {0: 'bunk', 7: 'bench b', 9: 'engine', 13: 'bench b', 17: 'chair', 19: 'bench b', 22: 'bunk'})          # the engineer
h.person(44, 'man', {0: 'chair', 2: 'out', 8: 'rail', 10: 'out', 14: 'chair', 16: 'rail', 19: 'chair'})                     # the deckhand
h.away_during('RYDER2', 'TRUCK')

# ---------------------------------------------------------------------------------------------------------------- the zone and what must work
low, high = np.array((AFT_END - 1, WEST - 0.1, F - 1)), np.array((FRONT + 1, B_EAST + 1, CW + 0.5))
a, b = p.world(low)[0], p.world(high)[0]
ZONE = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*np.minimum(a, b), *np.maximum(a, b))
p.ini = '''[Indoor.MooredShip]
Box=%s
Sky=4
Windows=1
''' % ZONE

p.opening((DOOR[0], WEST_OUT, F), (DOOR[1], WEST, F + 2.07), axis=1)
p.opening((2.62, AFT_DOOR[0], FA), (B_AFT, AFT_DOOR[1], FA + 2.07), axis=0)
p.street = p.world((-8.5, -29.0, QUAY + 0.1))[0]


def at(x, y, z):
    return p.world((x, y, z + 0.1))[0]


p.goals = {
    'on the gangway': at(-8.5, -18.0, QUAY), 'on the deck': at(-4.6, -15.3, DECK), 'alleyway': at(-0.9, -11.3, F),
    'in the galley': at(1.4, -10.4, F), 'at the table': at(1.2, -11.8, F), 'crew cabin': at(-4.2, -10.6, F),
    'at the aft stairs': at(-20.0, -9.0, DECK), 'at the bridge door': at(1.6, -3.2, FA), 'in the lobby': at(4.4, -1.6, FA),
    'foot of the stair': at(5.3, -3.2, FA), 'captain cabin': at(5.6, 1.6, FA), 'at the wheel': at(13.2, 0.7, FW),
    'at the radio': at(11.2, 4.2, FW), 'at the chart table': at(10.3, 1.4, FW),
}
EYES = [p.world(v)[0] for v in (
    (-0.9, -12.2, F + 1.65), (-0.9, -9.0, F + 1.65), (1.0, -11.0, F + 1.65), (2.4, -10.3, F + 1.65), (-2.6, -10.0, F + 1.65),
    (-5.0, -11.0, F + 1.65), (-3.6, -11.6, F + 1.65),
    (3.8, -3.2, FA + 1.65), (4.2, 0.9, FA + 1.65), (6.6, 1.5, FA + 1.65), (9.4, -3.2, FW + 1.65), (12.6, 0.0, FW + 1.65), (14.8, 1.2, FW + 1.65),
    (11.0, 4.0, FW + 1.65))]

p.explain('alleywin5 is still painted glass', 'the other windows of the ship are too high or belong to cabins that nobody can reach')

VIEWS = {  # name: (eye, target) in the frame of the building
    'quay': ((-14.0, -36.0, QUAY + 2.6), (-3.0, -13.0, F + 1.2)),
    'side': ((5.0, -24.0, QUAY + 2.2), (-2.0, -13.6, F + 1.0)),
    'entry': ((-4.4, -15.2, DECK + 1.7), (-0.7, -13.4, F + 1.1)),
    'alley': ((-0.9, -13.1, F + 1.65), (-0.9, -7.3, F + 1.2)),
    'mess': ((0.35, -10.2, F + 1.75), (3.0, -12.8, F + 0.8)),
    'table': ((1.5, -10.6, F + 1.8), (2.8, -13.0, F + 0.8)),
    'galley': ((0.7, -12.4, F + 1.7), (2.6, -9.4, F + 0.9)),
    'store': ((0.6, -12.6, F + 1.7), (3.8, -10.4, F + 1.1)),
    'days': ((0.9, -12.0, F + 1.6), (3.8, -12.3, F + 1.45)),
    'crew': ((-2.1, -12.7, F + 1.85), (-4.6, -9.3, F + 0.8)),
    'bunks': ((-3.9, -12.0, F + 1.6), (-4.4, -9.2, F + 1.0)),
    'lockers': ((-2.3, -10.4, F + 1.8), (-6.0, -12.2, F + 0.8)),
    'engine': ((-0.9, -9.0, F + 1.6), (-0.9, -5.5, F + 1.1)),
    'bridge_door': ((-4.0, -6.0, FA + 1.7), (2.7, -3.0, FA + 1.0)),
    'lobby': ((3.2, -1.0, FA + 1.75), (7.0, -3.8, FA + 0.6)),
    'stair': ((3.6, -3.2, FA + 1.6), (8.5, -3.2, FA + 1.6)),
    'captain': ((3.3, 0.25, FA + 1.85), (7.6, 2.2, FA + 0.6)),
    'captain_back': ((8.1, 1.6, FA + 1.85), (3.6, 3.0, FA + 0.8)),
    'aft_ring': ((-1.0, -1.95, FA + 1.6), (2.7, -1.95, FA + 1.4)),
    'ring': ((-4.6, -15.6, DECK + 1.7), (-1.6, -13.6, F + 1.2)),
    'aft_door': ((-2.0, -5.0, FA + 1.6), (2.7, -2.4, FA + 1.1)),
    'ten_metres': ((-6.75, -37.3, QUAY + 1.7), (-6.9, -27.3, QUAY + 1.2)),
    'wheel': ((9.3, -1.4, FW + 1.75), (15.2, 1.6, FW + 0.9)),
    'harbour': ((14.7, -2.0, FW + 1.7), (19.0, -3.6, FW + 0.6)),
    'radio': ((12.8, 2.2, FW + 1.75), (10.2, 6.0, FW + 0.7)),
    'chart': ((11.6, -2.0, FW + 1.8), (8.6, 2.0, FW + 0.8)),
    'instruments': ((9.4, -0.4, FW + 1.8), (13.0, -0.2, FW + 0.7)),
    'hooks': ((11.4, 0.2, FW + 1.7), (8.6, -1.9, FW + 0.9)),
    'consoles': ((12.6, 1.4, FW + 1.75), (15.4, 3.8, FW + 0.8)),
    'waiting': ((10.0, -1.4, FW + 1.75), (12.4, -4.5, FW + 0.4)),
}
CLOSE = {  # name: (eye, target): signs and papers from as near as somebody reads them
    'name': ((-0.9, -16.4, F + 2.4), (-0.9, -13.6, F + 2.4)),
    'arrow': ((-21.0, -9.6, DECK + 1.9), (-18.9, -9.6, DECK + 1.9)),
    'tally': ((2.7, -12.62, F + 1.6), (3.8, -12.62, F + 1.55)),
    'letter': ((2.45, -12.22, F + 1.45), (2.60, -12.22, F + 0.76)),
    'tin': ((1.4, -12.6, F + 1.45), (1.4, -13.4, F + 1.3)),
    'desk': ((7.55, 1.40, FA + 1.65), (8.05, 1.40, FA + 0.76)),
    'left': ((-4.7, -10.6, F + 1.7), (-4.7, -8.9, F + 1.6)),
    'board': ((-6.75, -29.0, QUAY + 1.5), (-6.75, -27.3, QUAY + 1.2)),
    'engine_card': ((-0.9, -8.6, F + 1.5), (-0.9, -7.0, F + 1.25)),
    'telegraph': ((13.5, 2.05, FW + 1.45), (14.35, 2.05, FW + 1.1)),
    'chart': ((9.9, 4.3, FW + 1.55), (8.62, 4.3, FW + 1.5)),
    'visit': ((0.35, -14.7, F + 1.65), (0.35, -13.6, F + 1.6)),
    'fire': ((27.04, -17.0, DECK + 1.3), (27.04, -15.9, DECK + 1.15)),
}
SEATS = {'bench_a': ((1.55, -12.2), F), 'bench_b': ((3.54, -12.12), F), 'crew_table': ((-3.6, -12.4), F),
         'crew_chair': ((-4.75, -12.25), F), 'captain_desk': ((7.02, 1.40), FA), 'radio': ((11.2, 4.86), FW),
         'bunk': ((-2.87, -9.5), F), 'pilot': ((PX, PY), FW)}
PLANS = {'plan_main': ((-1.9, -10.4), F, 19.0), 'plan_bridge': ((5.6, 0.0), FA, 15.0), 'plan_wheelhouse': ((12.0, 0.5), FW, 15.0)}


def heading(q):
    return p.world(q)[0] - p.world((0, 0, 0))[0]


def shot(eye, target, size=(1600, 1000), fov=75):
    return scene.picture(p.things(), p.world(eye)[0], p.world(target)[0], size, fov)


def above(at, floor, size=(800, 800), reach=2.2, cut_at=1.9):
    x, y = at
    return scene.picture(p.things(), p.world((x, y, floor + reach * 2.6))[0], p.world((x + 0.01, y, floor))[0], size, 45,
                         cut=p.building.position[2] + floor + cut_at, up=tuple(heading((1, 0, 0))))


def plan(name):
    """A floor from above, with the circle of each door drawn on it."""
    (x, y), floor, wide = PLANS[name]
    size, height, fov = (1600, 1100), 30.0, 2 * math.degrees(math.atan(wide / 2 / 30.0))
    image = scene.picture(p.things(), p.world((x, y, floor + height))[0], p.world((x + 0.01, y, floor))[0], size, fov,
                          cut=p.building.position[2] + floor + 1.75, up=tuple(heading((1, 0, 0))))
    d = ImageDraw.Draw(image)
    scale = size[0] / wide
    for door in p.doors:
        at = p.building.local([door.position])[0]
        if abs(at[2] - floor) < 0.3:
            u, v = size[0] / 2 - (at[1] - y) * scale, size[1] / 2 - (at[0] - x) * scale
            d.ellipse((u - 0.95 * scale, v - 0.95 * scale, u + 0.95 * scale, v + 0.95 * scale), outline=(255, 230, 40), width=2)
    return image


def pictures_of_the_place(folder):
    views = os.path.join(folder, 'views')
    os.makedirs(views, exist_ok=True)
    for name, (eye, target) in VIEWS.items():
        shot(eye, target).save(os.path.join(views, name + '.png'))
    for name, (eye, target) in CLOSE.items():
        shot(eye, target, (900, 900), 60).save(os.path.join(views, 'close_%s.png' % name))
    for name in PLANS:
        plan(name).save(os.path.join(views, name + '.png'))
    seats = Image.new('RGB', (1600, 800))
    for i, (at, floor) in enumerate(SEATS.values()):
        seats.paste(above(at, floor, (400, 400), 1.6, 2.0), ((i % 4) * 400, (i // 4) * 400))
    seats.save(os.path.join(views, 'seats.png'))


def progress(folder):
    out = Image.new('RGB', (1600, 1350))
    for i, name in enumerate(('quay', 'ten_metres', 'table', 'crew', 'captain', 'wheel')):
        out.paste(shot(*VIEWS[name], size=(800, 450)), ((i % 2) * 800, (i // 2) * 450))
    out.save(os.path.join(folder, 'progress.png'))


if __name__ == '__main__':
    if 'pictures' not in sys.argv[1:]:
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
    folder = p.save()
    print(folder)
    progress(folder)
    if 'pictures' in sys.argv[1:]:
        pictures_of_the_place(folder)
