"""Silver Star Casino Dealing School in Las Venturas: the south-west corner storefront bay of vgsebuild09_lvs.

A used, believable 1992 training school where aspiring Las Venturas casino dealers practice all day:
- Two rows of worn green and blue felt semicircular practice tables (plus a roulette/blackjack drill table)
  complete with betting circles, chip racks, card shoes, discard trays, clay chip stacks, and dealt hands
- Low cone-free rectangular green glass lamps hanging on brass rods directly over each practice table
- A teacher's raised carpeted platform with an oak instructor's desk, open binder, practice shoe, and swivel chair
- A continuous wall of real mirrors along the east wall with chrome seam strips so trainees can watch their hands
- Big framed charts of card game rules, poker hand rankings, roulette/craps odds, and chip colours
- Rich brown patterned casino-style carpet, single warm beige textured vinyl walls, acoustic drop ceiling
- Folding chairs around every table facing the felt, a coffee corner, and a walnut supply cabinet
- Both glass street doors (south and west) and all street storefront glass panels cut cleanly to match vgsebuild09_lvs
- Four people on a daily schedule via life.Home: one veteran dealer instructor and three trainee pupils
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import dff
import life
import scene
import sets
import txd
from place import Place

p = Place('DealerSchoolLV', 'vgsebuild09_lvs', (2455, 1102), 102480, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of vgsebuild09_lvs (rows = identity, aligned with world axes):
# Sidewalk vegaseroad019 is completely flat at z = -3.492.
# Exterior storefront (vegaswigshop1_256) wraps -Y (south) and -X (west), z = -3.492 to -0.797.
GROUND = -3.492
F = -3.43                 # 6.2 cm step above the -3.492 sidewalk (safely >= 4 cm above every map face)
H = -0.80                 # 2.63 m clear ceiling height matching the exterior storefront storey line (-0.797)
X0, X1 = -17.34, -8.84    # inner west and east faces (8.50 m wide)
Y0, Y1 = -18.13, -9.28    # inner south and north faces (8.85 m deep)
WALL_W = -17.531          # outer -X face of vgsebuild09_lvs
WALL_S = -18.320          # outer -Y face of vgsebuild09_lvs

# Exact storefront door & window ranges measured from vegaswigshop1_256 UVs:
# South (-Y) bay 0: x = -17.523 to -8.764; painted door = -12.740..-11.230 (1.51 m wide)
DOOR_S_X0 = -12.735
DOOR_S_W = 1.50
DOOR_S_X1 = DOOR_S_X0 + DOOR_S_W   # -11.235
DOOR_S_C = (DOOR_S_X0 + DOOR_S_X1) / 2
DOOR_TOP = F + 2.42                 # -1.01 (exact 'shop' door height 2.42 m)

# West (-X) bay 3: y = -18.320 to -9.176; painted door = -15.770..-14.193 (1.58 m wide)
DOOR_W_Y0 = -15.730
DOOR_W_W = 1.50
DOOR_W_Y1 = DOOR_W_Y0 + DOOR_W_W   # -14.230
DOOR_W_C = (DOOR_W_Y0 + DOOR_W_Y1) / 2

SILL = F + 0.04                     # -3.39 (4 cm kick sill)
HEAD = -0.84                        # just under exterior slab (-0.797)

# Storefront window panes aligned to the painted mullions, separated by slim posts from door openings
DOOR_GAP = 0.035
SOUTH_WINDOWS = ((-17.28, -15.54), (-15.48, -14.18), (-14.12, -12.775), (-11.195, -8.90))
WEST_WINDOWS = ((-18.06, -15.770), (-14.190, -12.75), (-12.69, -11.31), (-11.25, -9.32))
SOUTH_GLASS = -18.23
WEST_GLASS = -17.44

# Palette (1992 Las Venturas casino school)
WALNUT = (88, 58, 38)
WALNUT_DARK = (62, 40, 26)
OAK = (146, 108, 68)
BRASS = (196, 158, 76)
ALUM = (132, 136, 140)
CREAM = (242, 236, 218)
HUNTER = (24, 72, 48)
INK = (34, 30, 26)
CRIMSON = (154, 42, 40)
GOLD = (218, 178, 82)
STEEL = sets.STEEL
DARK = sets.DARK


# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def noisy_img(w, h, base_rgb, std, seed):
    rng = np.random.RandomState(seed)
    a = np.zeros((h, w, 3), dtype=float)
    a[:, :] = base_rgb
    a += rng.normal(0, std, (h, w, 1))
    return np.clip(a, 0, 255).astype(np.uint8)


# Brown patterned casino-school carpet (warm espresso/walnut with woven ochre & muted burgundy diamonds)
carp = Image.fromarray(noisy_img(128, 128, (76, 52, 38), 6, 101))
dc = ImageDraw.Draw(carp)
for oy in (0, 64):
    for ox in (0, 64):
        cx, cy = ox + 32, oy + 32
        dc.polygon([(cx, oy + 4), (ox + 60, cy), (cx, oy + 60), (ox + 4, cy)], outline=(118, 88, 60), width=2)
        dc.polygon([(cx, oy + 14), (ox + 50, cy), (cx, oy + 50), (ox + 14, cy)], outline=(96, 52, 44), width=2)
        dc.polygon([(cx, oy + 24), (ox + 40, cy), (cx, oy + 40), (ox + 24, cy)], fill=(104, 76, 52))
        dc.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=(138, 108, 72))
# corner rosettes
for cx, cy in ((0, 0), (64, 0), (0, 64), (64, 64), (128, 0), (0, 128), (128, 64), (64, 128), (128, 128)):
    dc.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), outline=(126, 94, 64), width=2)
c_arr = np.clip(np.asarray(carp, float) + np.random.RandomState(102).normal(0, 4, (128, 128, 1)), 0, 255).astype(np.uint8)
CARPET_T = p.texture('ds_carpet', Image.fromarray(c_arr), plain=True)

# Single floor-to-ceiling wall texture: warm taupe/beige commercial vinyl wallcovering with subtle weave
wall_arr = noisy_img(128, 128, (204, 192, 170), 4, 103).astype(float)
for y in range(0, 128, 2):
    wall_arr[y, :] -= 2.5
for x in range(0, 128, 8):
    wall_arr[:, x] -= 2.0
WALL_T = p.texture('ds_wall', Image.fromarray(np.clip(wall_arr, 0, 255).astype(np.uint8)), plain=True)

# Acoustic drop ceiling tiles (warm off-white speckled mineral tile with thin grid lines)
ceil = Image.fromarray(noisy_img(128, 128, (222, 218, 206), 4, 104))
dcl = ImageDraw.Draw(ceil)
rng_c = np.random.RandomState(105)
for _ in range(260):
    px, py = int(rng_c.randint(2, 126)), int(rng_c.randint(2, 126))
    dcl.point((px, py), fill=(176, 170, 158))
for g in (0, 64, 127):
    dcl.line((0, g, 127, g), fill=(156, 150, 140), width=2)
    dcl.line((g, 0, g, 127), fill=(156, 150, 140), width=2)
CEIL_T = p.texture('ds_ceil', ceil, plain=True)

# Rich walnut wood grain for desk, rails, cabinet, frames
w_rng = np.random.RandomState(106)
w_arr = np.zeros((128, 128, 3), dtype=float)
w_arr[:, :] = (98, 66, 42)
for y in range(128):
    w_arr[y, :] += np.sin(y * 0.25) * 7 + w_rng.uniform(-4, 4)
w_arr += w_rng.normal(0, 3, (128, 128, 1))
WOOD_T = p.texture('ds_walnut', Image.fromarray(np.clip(w_arr, 0, 255).astype(np.uint8)), plain=True)

# Solid paint texture for trim, frames, props
PAINT_T = p.texture('ds_paint', Image.fromarray(noisy_img(64, 64, (236, 234, 228), 2, 107)), plain=True)

# Subtle silvered glass sheen for the mirror backing (behind real p.mirror in-game)
mir_arr = np.zeros((128, 128, 3), dtype=float)
for y in range(128):
    t = y / 127.0
    mir_arr[y, :] = (168 + 38 * (1 - t), 182 + 34 * (1 - t), 192 + 30 * (1 - t))
for x in range(128):
    streak = 18 * math.exp(-((x - 42) / 14) ** 2) + 12 * math.exp(-((x - 96) / 10) ** 2)
    mir_arr[:, x] += streak
MIRROR_T = p.texture('ds_mirror_bg', Image.fromarray(np.clip(mir_arr, 0, 255).astype(np.uint8)), plain=True)

# Worn green glass texture for the cone-free billiard/dealer lamps (rich emerald glass)
gl_arr = noisy_img(64, 64, (28, 128, 66), 5, 108).astype(float)
for y in range(64):
    # brighter glow near the bottom lip of the green glass shade
    gl_arr[y, :] += (y / 64.0) * 34
GREEN_GLASS_T = p.texture('ds_green_glass', Image.fromarray(np.clip(gl_arr, 0, 255).astype(np.uint8)), plain=True)


def make_bj_felt(name, base_rgb, line_rgb, seed):
    """Worn casino blackjack practice table felt with betting circles, arc, payouts & scuffing."""
    w, h = 512, 256
    arr = noisy_img(w, h, base_rgb, 6, seed).astype(float)
    # Subtle worn lighter patch in front of dealer spot & player spots
    yy, xx = np.mgrid[0:h, 0:w]
    wear = np.exp(-(((xx - 256) / 110) ** 2 + ((yy - 165) / 55) ** 2)) * 14
    wear += np.exp(-(((xx - 140) / 55) ** 2 + ((yy - 190) / 36) ** 2)) * 10
    wear += np.exp(-(((xx - 372) / 55) ** 2 + ((yy - 190) / 36) ** 2)) * 10
    arr += wear[:, :, None]
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    # Outer player rail border arc
    d.arc((24, -180, w - 24, h - 14), start=12, end=168, fill=line_rgb, width=4)
    # Insurance arc
    d.arc((64, -120, w - 64, h - 58), start=16, end=164, fill=GOLD, width=3)
    d.text((256, 128), 'BLACKJACK PAYS 3 TO 2', font=font(20, 'georgiab'), fill=GOLD, anchor='mm')
    d.text((256, 154), 'DEALER MUST DRAW TO 16 AND STAND ON ALL 17s', font=font(12, 'arialbd'), fill=line_rgb, anchor='mm')
    d.text((256, 180), 'INSURANCE PAYS 2 TO 1', font=font(13, 'arialbd'), fill=GOLD, anchor='mm')
    # 5 crisp player betting circles along the south arc
    for cx, cy in ((94, 178), (168, 206), (256, 214), (344, 206), (418, 178)):
        d.ellipse((cx - 24, cy - 20, cx + 24, cy + 20), outline=line_rgb, width=3)
        d.ellipse((cx - 17, cy - 14, cx + 17, cy + 14), outline=GOLD, width=2)
    # Dealer shoe / tray area mark on north edge
    d.rectangle((188, 16, 324, 62), outline=line_rgb, width=2)
    return p.texture(name, img)


FELT_GREEN_T = make_bj_felt('ds_felt_grn', (28, 96, 56), (226, 224, 206), 110)
FELT_BLUE_T = make_bj_felt('ds_felt_blu', (32, 70, 118), (224, 228, 232), 111)

# Roulette practice layout felt (worn green felt with crisp number grid & red/black ovals)
r_arr = noisy_img(512, 256, (26, 88, 52), 6, 112).astype(float)
ry, rx = np.mgrid[0:256, 0:512]
r_arr += np.exp(-(((rx - 280) / 140) ** 2 + ((ry - 128) / 70) ** 2))[:, :, None] * 12
r_img = Image.fromarray(np.clip(r_arr, 0, 255).astype(np.uint8))
dr = ImageDraw.Draw(r_img)
dr.rectangle((140, 34, 488, 222), outline=CREAM, width=3)
dr.rectangle((104, 34, 140, 222), outline=CREAM, width=3)
dr.text((122, 128), '0', font=font(24, 'arialbd'), fill=CREAM, anchor='mm')
reds = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}
for col_i in range(12):
    x0 = 140 + col_i * 29
    for row_i in range(3):
        y0 = 34 + row_i * 42
        num = col_i * 3 + (3 - row_i)
        fill_c = (158, 34, 34) if num in reds else (28, 28, 30)
        dr.rectangle((x0 + 2, y0 + 2, x0 + 27, y0 + 40), fill=fill_c, outline=CREAM, width=1)
        dr.text((x0 + 14.5, y0 + 21), str(num), font=font(12, 'arialbd'), fill=CREAM, anchor='mm')
for i, lbl in enumerate(('1st 12', '2nd 12', '3rd 12')):
    x0 = 140 + i * 116
    dr.rectangle((x0, 160, x0 + 116, 190), outline=CREAM, width=2)
    dr.text((x0 + 58, 175), lbl, font=font(13, 'arialbd'), fill=CREAM, anchor='mm')
for i, lbl in enumerate(('1-18', 'EVEN', 'RED', 'BLK', 'ODD', '19-36')):
    x0 = 140 + i * 58
    fc = (158, 34, 34) if lbl == 'RED' else (28, 28, 30) if lbl == 'BLK' else None
    dr.rectangle((x0, 190, x0 + 58, 222), fill=fc, outline=CREAM, width=2)
    dr.text((x0 + 29, 206), lbl, font=font(11, 'arialbd'), fill=CREAM, anchor='mm')
dr.text((54, 128), 'WHEEL', font=font(13, 'arialbd'), fill=GOLD, anchor='mm')
FELT_ROULETTE_T = p.texture('ds_felt_rou', r_img)

# ---- Big Framed Instructional Wall Charts (crisp 512x512 / 512x384!)
# 1. Chip Colours & Denominations chart
chip_img = Image.new('RGB', (512, 384), (242, 236, 218))
dch = ImageDraw.Draw(chip_img)
dch.rectangle((8, 8, 503, 375), outline=HUNTER, width=6)
dch.rectangle((8, 8, 503, 68), fill=HUNTER)
dch.text((256, 38), 'STANDARD CHIP COLOURS', font=font(28, 'georgiab'), fill=GOLD, anchor='mm')
chips = [
    ('$1', 'WHITE / BLUE EDGE', (238, 238, 232), (48, 86, 148)),
    ('$5', 'RED', (182, 42, 38), (240, 236, 224)),
    ('$25', 'GREEN', (36, 122, 66), (240, 236, 224)),
    ('$100', 'BLACK', (32, 32, 36), (222, 188, 92)),
    ('$500', 'PURPLE', (104, 48, 128), (240, 236, 224)),
    ('$1,000', 'MUSTARD YELLOW', (218, 174, 46), (48, 36, 24)),
]
for idx, (val, desc, fill_c, rim_c) in enumerate(chips):
    col_i, row_i = idx % 2, idx // 2
    bx, by = 28 + col_i * 238, 90 + row_i * 90
    cx, cy = bx + 42, by + 38
    dch.ellipse((cx - 32, cy - 32, cx + 32, cy + 32), fill=fill_c, outline=rim_c, width=6)
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        dch.line((cx + 22 * math.cos(a), cy + 22 * math.sin(a), cx + 31 * math.cos(a), cy + 31 * math.sin(a)), fill=rim_c, width=4)
    dch.text((cx, cy), val, font=font(14 if len(val) > 4 else 17, 'arialbd'),
             fill=INK if fill_c[0] > 180 else CREAM, anchor='mm')
    dch.text((bx + 88, by + 28), val, font=font(22, 'arialbd'), fill=INK, anchor='lm')
    dch.text((bx + 88, by + 54), desc, font=font(13, 'arialbd'), fill=(82, 74, 62), anchor='lm')
CHIP_CHART_T = p.texture('ds_chart_chips', chip_img.resize((512, 512), Image.Resampling.LANCZOS))

# 2. Poker Hand Rankings chart
pk_img = Image.new('RGB', (512, 512), (244, 238, 222))
dpk = ImageDraw.Draw(pk_img)
dpk.rectangle((8, 8, 503, 503), outline=CRIMSON, width=6)
dpk.rectangle((8, 8, 503, 72), fill=CRIMSON)
dpk.text((256, 40), 'POKER HAND RANKINGS', font=font(28, 'georgiab'), fill=CREAM, anchor='mm')
hands = [
    ('1. Royal Flush', ['A', 'K', 'Q', 'J', '10'], (170, 32, 32)),
    ('2. Straight Flush', ['9', '8', '7', '6', '5'], (28, 28, 32)),
    ('3. Four of a Kind', ['K', 'K', 'K', 'K', '4'], (170, 32, 32)),
    ('4. Full House', ['Q', 'Q', 'Q', '7', '7'], (28, 28, 32)),
    ('5. Flush', ['A', 'J', '8', '5', '2'], (170, 32, 32)),
    ('6. Straight', ['10', '9', '8', '7', '6'], (28, 28, 32)),
    ('7. Three of a Kind', ['8', '8', '8', 'K', '3'], (170, 32, 32)),
    ('8. Two Pair', ['J', 'J', '5', '5', 'A'], (28, 28, 32)),
    ('9. One Pair', ['A', 'A', '9', '6', '2'], (170, 32, 32)),
]
for i, (title, cards, c_col) in enumerate(hands):
    y = 92 + i * 44
    dpk.text((24, y + 14), title, font=font(18, 'arialbd'), fill=INK, anchor='lm')
    for ci, rank in enumerate(cards):
        cx = 260 + ci * 46
        dpk.rounded_rectangle((cx, y, cx + 38, y + 32), radius=4, fill=(255, 255, 252), outline=(92, 86, 78), width=2)
        dpk.text((cx + 19, y + 16), rank, font=font(15, 'arialbd'), fill=c_col, anchor='mm')
    dpk.line((20, y + 38, 492, y + 38), fill=(208, 200, 184), width=1)
POKER_CHART_T = p.texture('ds_chart_poker', pk_img)

# 3. Blackjack Rules & Payouts chart
bj_img = Image.new('RGB', (512, 384), (242, 236, 218))
dbj = ImageDraw.Draw(bj_img)
dbj.rectangle((8, 8, 503, 375), outline=HUNTER, width=6)
dbj.rectangle((8, 8, 503, 66), fill=HUNTER)
dbj.text((256, 37), 'BLACKJACK PROCEDURES', font=font(26, 'georgiab'), fill=GOLD, anchor='mm')
rules = [
    ('PAYOUTS', 'Blackjack: 3 to 2   |   Even Win: 1 to 1'),
    ('INSURANCE', 'Side bet pays 2 to 1 on Dealer Ace'),
    ('DEALER RULE', 'Hit on 16 or less  -  Stand on ALL 17s'),
    ('SPLIT PAIRS', 'Up to 3 hands  -  Aces receive 1 card'),
    ('DOUBLE DOWN', 'Any first 2 cards  -  1 card only'),
    ('HAND CARE', 'Clear palms always visible to pit'),
]
for i, (k, v) in enumerate(rules):
    y = 92 + i * 44
    dbj.text((28, y), k, font=font(16, 'arialbd'), fill=CRIMSON, anchor='lm')
    dbj.text((178, y), v, font=font(15, 'arialbd'), fill=INK, anchor='lm')
    dbj.line((24, y + 22, 488, y + 22), fill=(206, 198, 182), width=1)
dbj.text((256, 352), 'SILVER STAR DEALING SCHOOL  -  LAS VENTURAS', font=font(13, 'arialbd'), fill=HUNTER, anchor='mm')
BJ_CHART_T = p.texture('ds_chart_bj', bj_img.resize((512, 512), Image.Resampling.LANCZOS))

# 4. Roulette & Craps Odds chart
cr_img = Image.new('RGB', (512, 384), (240, 234, 216))
dcr = ImageDraw.Draw(cr_img)
dcr.rectangle((8, 8, 503, 375), outline=(42, 68, 112), width=6)
dcr.rectangle((8, 8, 503, 66), fill=(42, 68, 112))
dcr.text((256, 37), 'ROULETTE & CRAPS PAYOUTS', font=font(24, 'georgiab'), fill=CREAM, anchor='mm')
odds = [
    ('ROULETTE', 'Single Number (Straight)', '35 to 1'),
    ('ROULETTE', 'Split (2 Numbers)', '17 to 1'),
    ('ROULETTE', 'Street (3 Numbers)', '11 to 1'),
    ('ROULETTE', 'Corner (4 Numbers)', '8 to 1'),
    ('ROULETTE', 'Red/Black, Odd/Even', '1 to 1'),
    ('CRAPS', 'Pass / Don\'t Pass Line', '1 to 1'),
    ('CRAPS', 'Place 6 or 8', '7 to 6'),
    ('CRAPS', 'Field (2 & 12 double)', '1 to 1'),
]
for i, (g, bet, pay) in enumerate(odds):
    y = 92 + i * 33
    dcr.text((26, y), g, font=font(13, 'arialbd'), fill=CRIMSON if g == 'CRAPS' else HUNTER, anchor='lm')
    dcr.text((130, y), bet, font=font(15, 'arialbd'), fill=INK, anchor='lm')
    dcr.text((482, y), pay, font=font(15, 'arialbd'), fill=(42, 68, 112), anchor='rm')
    dcr.line((24, y + 16, 488, y + 16), fill=(208, 200, 184), width=1)
ODDS_CHART_T = p.texture('ds_chart_odds', cr_img.resize((512, 512), Image.Resampling.LANCZOS))

# 5. Teacher's chalkboard / dry-erase class schedule behind raised desk
board_img = Image.new('RGB', (512, 256), (34, 48, 38))
dbd = ImageDraw.Draw(board_img)
dbd.rectangle((6, 6, 505, 249), outline=OAK, width=6)
dbd.text((256, 36), 'TODAY: BLACKJACK & ROULETTE DRILLS', font=font(20, 'arialbd'), fill=(242, 224, 148), anchor='mm')
dbd.line((32, 56, 480, 56), fill=(214, 222, 206), width=2)
lines_b = [
    '08:00  Card Pitch & Grip Warmup (Mirrors)',
    '10:00  Shoe Dealing  -  Tables 1 & 2',
    '12:30  Lunch / Coffee Break',
    '14:00  Chip Cutting & Color-Up Speed Test',
    '16:30  Roulette Payout Math (Table 4)',
    '18:00  Mock Audition  -  Clean Palms!',
]
for i, ln in enumerate(lines_b):
    dbd.text((42, 82 + i * 26), ln, font=font(17, 'arialbd'), fill=(234, 238, 228), anchor='lm')
BOARD_T = p.texture('ds_board', board_img)

# 6. Cork noticeboard with ONE subtle 1992 joke/story
cork = Image.fromarray(noisy_img(512, 256, (166, 128, 86), 12, 115))
dck = ImageDraw.Draw(cork)
dck.rectangle((0, 0, 511, 255), outline=WALNUT, width=10)
# Notice 1: Class hours
dck.rectangle((24, 28, 214, 224), fill=(246, 242, 228), outline=(120, 112, 98), width=2)
dck.text((119, 54), 'AUDITIONS', font=font(19, 'arialbd'), fill=HUNTER, anchor='mm')
dck.text((119, 92), 'Four Dragons', font=font(15, 'arialbd'), fill=INK, anchor='mm')
dck.text((119, 114), 'Friday 10 AM', font=font(14, 'arial'), fill=INK, anchor='mm')
dck.text((119, 152), 'Bring black slacks', font=font(13, 'arial'), fill=INK, anchor='mm')
dck.text((119, 174), 'and white shirt.', font=font(13, 'arial'), fill=INK, anchor='mm')
dck.ellipse((113, 34, 125, 46), fill=CRIMSON)
# Notice 2 (the one small joke!)
dck.rectangle((246, 36, 482, 218), fill=(252, 242, 184), outline=(156, 134, 72), width=2)
dck.text((364, 66), 'REMINDER', font=font(20, 'arialbd'), fill=CRIMSON, anchor='mm')
dck.text((364, 104), 'Chips are CLAY', font=font(16, 'arialbd'), fill=INK, anchor='mm')
dck.text((364, 128), 'PRACTICE ONLY.', font=font(16, 'arialbd'), fill=INK, anchor='mm')
dck.text((364, 162), 'Stop taking lucky $500s', font=font(14, 'arial'), fill=INK, anchor='mm')
dck.text((364, 184), 'to Burger Shot.  - Mgt.', font=font(14, 'arial'), fill=INK, anchor='mm')
dck.ellipse((358, 42, 370, 54), fill=(42, 82, 148))
NOTICE_T = p.texture('ds_notice', cork)

# 7. Exterior fascia sign above the south door & small door hours decal
ext_s = Image.new('RGB', (512, 128), HUNTER)
dex = ImageDraw.Draw(ext_s)
dex.rectangle((5, 5, 506, 122), outline=GOLD, width=5)
dex.rectangle((11, 11, 500, 116), outline=CREAM, width=1)
dex.text((256, 48), 'SILVER STAR DEALING SCHOOL', font=font(27, 'georgiab'), fill=CREAM, anchor='mm')
dex.text((256, 90), 'BLACKJACK  *  ROULETTE  *  CRAPS  *  POKER  -  EST. 1984', font=font(14, 'arialbd'), fill=GOLD, anchor='mm')
EXT_SIGN_T = p.texture('ds_ext_sign', ext_s)

# Ribbed dark brown entrance mat
mat_img = Image.new('RGB', (64, 64), (58, 44, 34))
dmt = ImageDraw.Draw(mat_img)
for i in range(2, 64, 8):
    dmt.rectangle((0, i, 63, i + 3), fill=(36, 26, 20))
MAT_T = p.texture('ds_mat', mat_img, plain=True)


# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)],
           (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=()):
    """Single textured vinyl wall floor-to-ceiling with slim walnut skirting & shadowline trim."""
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            z1 = min(g0, H)
            if z1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, WALL_T, (242, 234, 218), 1.4)
            z = max(z, g1)
    # Skirting board and slim ceiling trim (skip door/window openings)
    for z0, z1, col, thick in ((F, F + 0.10, WALNUT_DARK, 0.02), (H - 0.06, H, WALNUT_DARK, 0.02)):
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, PAINT_T, col)


def solid_wall(axis, at, a0, a1, out, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + 0.10 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


# Carpet floor + door thresholds extending to outer wall line so no sliver gap shows
flat(X0, Y0, X1, Y1, F, True, CARPET_T, 1.35)
flat(DOOR_S_X0, WALL_S, DOOR_S_X1, Y0, F, True, PAINT_T, 0.5, colour=(94, 92, 90))
flat(WALL_W, DOOR_W_Y0, X0, DOOR_W_Y1, F, True, PAINT_T, 0.5, colour=(94, 92, 90))
# Ceiling (custom acoustic tiles, NOT gun_ceiling1128)
flat(X0, Y0, X1, Y1, H, False, CEIL_T, 1.25, light=1.18)
# Floor slab collision (extends under both street walls to outer edge)
m.solid((WALL_W, WALL_S, F - 0.18), (X1 + 0.08, Y1 + 0.10, F))

# Single textured vinyl wall floor-to-ceiling (only the clear door height DOOR_TOP - DOOR_GAP is cut; solid header fills transom!)
south_holes = [(DOOR_S_X0 + DOOR_GAP, DOOR_S_X1 - DOOR_GAP, F, DOOR_TOP - DOOR_GAP)] + [(a, b, SILL, HEAD) for a, b in SOUTH_WINDOWS]
west_holes = [(DOOR_W_Y0 + DOOR_GAP, DOOR_W_Y1 - DOOR_GAP, F, DOOR_TOP - DOOR_GAP)] + [(a, b, SILL, HEAD) for a, b in WEST_WINDOWS]
wall(1, Y0, X0, X1, 1, south_holes)
wall(0, X0, Y0, Y1, 1, west_holes)
wall(1, Y1, X0, X1, -1)
wall(0, X1, Y0, Y1, -1)
solid_wall(1, Y0, X0, X1, -1, south_holes)
solid_wall(0, X0, Y0, Y1, -1, west_holes)
solid_wall(1, Y1, X0, X1, 1)
solid_wall(0, X1, Y0, Y1, 1)
m.make()

# ---------------------------------------------------------------------------------------------------- storefront windows & doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def build_window(axis, a0, a1, z0, z1, pane_at, inner):
    def fbox(u0, u1, w0, w1, deep=0.07, at=pane_at, col=ALUM):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = at - deep, at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        frames.mesh.box(low, high, PAINT_T, col)

    fbox(a0, a1, z0, z0 + 0.045)
    fbox(a0, a1, z1 - 0.045, z1)
    fbox(a0, a0 + 0.045, z0, z1)
    fbox(a1 - 0.045, a1, z0, z1)
    # Transom bar matching door top
    fbox(a0, a1, DOOR_TOP, DOOR_TOP + 0.04)
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    q = [pt(a0, z0), pt(a1, z0), pt(a1, z1), pt(a0, z1)]
    normal = (1, 0, 0) if axis == 0 else (0, 1, 0)
    glass.mesh.face(q, normal, 'a51_glass', (210, 224, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)
    # Interior slim sill ledge
    low, high = [0, 0, z0 - 0.04], [0, 0, z0 + 0.005]
    low[axis], high[axis] = sorted((inner, inner + 0.05))
    low[1 - axis], high[1 - axis] = a0 - 0.02, a1 + 0.02
    frames.mesh.box(low, high, WOOD_T, (180, 150, 120))


for a, b in SOUTH_WINDOWS:
    build_window(1, a, b, SILL, HEAD, SOUTH_GLASS, Y0)
for a, b in WEST_WINDOWS:
    build_window(0, a, b, SILL, HEAD, WEST_GLASS, X0)

# Solid brushed-aluminium door jambs (3.5 cm overlap on left, right, top) and transom header bar above both doors
# Outer jamb edges match DOOR_* (separate from adjacent window reveals so zero coplanar faces with cut.frame!).
# South door frame
frames.mesh.box((DOOR_S_X0, WALL_S + 0.015, F), (DOOR_S_X0 + DOOR_GAP, Y0 - 0.015, DOOR_TOP - DOOR_GAP), PAINT_T, ALUM, solid=True)
frames.mesh.box((DOOR_S_X1 - DOOR_GAP, WALL_S + 0.015, F), (DOOR_S_X1, Y0 - 0.015, DOOR_TOP - DOOR_GAP), PAINT_T, ALUM, solid=True)
frames.mesh.box((DOOR_S_X0, WALL_S + 0.015, DOOR_TOP - DOOR_GAP), (DOOR_S_X1, Y0 - 0.015, H - 0.015), PAINT_T, ALUM, solid=True)
# West door frame
frames.mesh.box((WALL_W + 0.015, DOOR_W_Y0, F), (X0 - 0.015, DOOR_W_Y0 + DOOR_GAP, DOOR_TOP - DOOR_GAP), PAINT_T, ALUM, solid=True)
frames.mesh.box((WALL_W + 0.015, DOOR_W_Y1 - DOOR_GAP, F), (X0 - 0.015, DOOR_W_Y1, DOOR_TOP - DOOR_GAP), PAINT_T, ALUM, solid=True)
frames.mesh.box((WALL_W + 0.015, DOOR_W_Y0, DOOR_TOP - DOOR_GAP), (X0 - 0.015, DOOR_W_Y1, H - 0.015), PAINT_T, ALUM, solid=True)

frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging glass shop doors (1.50 x 2.42 m) matching the painted door openings
south_door = p.door('shop', (DOOR_S_X0, SOUTH_GLASS, F), 0)
west_door = p.door('shop', (WEST_GLASS, DOOR_W_Y0, F), 90)

# Exterior fascia sign mounted on the bare grey frieze strictly BELOW the upper-floor windows (vgsenitlit02 starts at z=-0.266!)
_sw, _sh, _sd = 4.20, 0.46, 0.04
_sz0 = -0.78
_sv = np.array([
    [-_sw / 2, -_sd, _sz0], [_sw / 2, -_sd, _sz0], [_sw / 2, -_sd, _sz0 + _sh], [-_sw / 2, -_sd, _sz0 + _sh],
    [-_sw / 2, 0.02, _sz0], [_sw / 2, 0.02, _sz0], [_sw / 2, 0.02, _sz0 + _sh], [-_sw / 2, 0.02, _sz0 + _sh],
], float)
_st = np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn = np.array([[0, -1, 0], [0, -1, 0], [0, -1, 0], [0, -1, 0], [0, 1, 0], [0, 1, 0], [0, 1, 0], [0, 1, 0]], float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material(EXT_SIGN_T, (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(PAINT_T, (*HUNTER, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (DOOR_S_C, WALL_S, 0.0))

# Matching smaller sign on the west (-X) facade above the west entrance
_wv = np.array([
    [-_sd, -_sw / 2, _sz0], [-_sd, _sw / 2, _sz0], [-_sd, _sw / 2, _sz0 + _sh], [-_sd, -_sw / 2, _sz0 + _sh],
    [0.02, -_sw / 2, _sz0], [0.02, _sw / 2, _sz0], [0.02, _sw / 2, _sz0 + _sh], [0.02, -_sw / 2, _sz0 + _sh],
], float)
_wt = np.array([[0, 3, 2], [0, 2, 1], [4, 5, 6], [4, 6, 7], [0, 4, 7], [0, 7, 3], [1, 2, 6], [1, 6, 5], [3, 7, 6], [3, 6, 2], [0, 1, 5], [0, 5, 4]])
_wuv = np.array([[1, 1], [0, 1], [0, 0], [1, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_wn = np.array([[-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0]], float)
p.wall_sign([dff.Part(_wv, _wt, _smat, _smats, _wuv, _wn, _sday, _sday)], (WALL_W, DOOR_W_C, 0.0))

# ---------------------------------------------------------------------------------------------------- cut vgsebuild09_lvs
parts = []
vis_holes = [
    ((DOOR_S_X0, WALL_S - 0.05, GROUND + 0.005), (DOOR_S_X1, Y0 + 0.02, HEAD)),
    ((WALL_W - 0.05, DOOR_W_Y0, GROUND + 0.005), (X0 + 0.02, DOOR_W_Y1, HEAD)),
]
vis_holes += [((a, WALL_S - 0.05, SILL), (b, Y0 + 0.02, HEAD)) for a, b in SOUTH_WINDOWS]
vis_holes += [((WALL_W - 0.05, a, SILL), (X0 + 0.02, b, HEAD)) for a, b in WEST_WINDOWS]

col_holes = [
    ((DOOR_S_X0, WALL_S - 0.15, GROUND - 0.05), (DOOR_S_X1, Y0 + 0.05, HEAD + 0.02)),
    ((WALL_W - 0.15, DOOR_W_Y0, GROUND - 0.05), (X0 + 0.05, DOOR_W_Y1, HEAD + 0.02)),
]
col_holes += [((a, WALL_S - 0.15, SILL), (b, Y0 + 0.05, HEAD + 0.02)) for a, b in SOUTH_WINDOWS]
col_holes += [((WALL_W - 0.15, a, SILL), (X0 + 0.05, b, HEAD + 0.02)) for a, b in WEST_WINDOWS]

ROOM = ((X0 - 0.02, Y0 - 0.02, GROUND + 0.005), (X1 + 0.02, Y1 + 0.02, H + 0.02))
for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Return reveals in exterior frame matching dark grey wall
parts.append(cut.frame((DOOR_S_X0, WALL_S, GROUND), (DOOR_S_X1, Y0, HEAD), 1, 'lalightledge', uv=0.35))
parts.append(cut.frame((WALL_W, DOOR_W_Y0, GROUND), (X0, DOOR_W_Y1, HEAD), 0, 'lalightledge', uv=0.35))
for a, b in SOUTH_WINDOWS:
    parts.append(cut.frame((a, WALL_S, SILL), (b, Y0, HEAD), 1, 'lalightledge', uv=0.35))
for a, b in WEST_WINDOWS:
    parts.append(cut.frame((WALL_W, a, SILL), (X0, b, HEAD), 0, 'lalightledge', uv=0.35))

solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building
# Remove occluder centered inside vgsebuild09_lvs (33.9 x 35.0 x 15.6 m) so the room stays visible in-game
p.map_lines.append('NoOccluder=2454.97, 1101.64, 0.770373')
# Upper storey apartments/offices above our ground-floor storefront remain painted windows
p.explain('hwtopwin01_law is still painted glass',
          'those windows are on the upper storey above our ground-floor storefront unit, not part of this room')


# ---------------------------------------------------------------------------------------------------- furniture helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def chip_stack(mesh, cx, cy, z, count, colour):
    """A neat stack of clay casino practice chips (3.9 cm diameter, 0.35 cm each)."""
    h = count * 0.0045
    mesh.rod((cx, cy, z), (cx, cy, z + h), 0.022, PAINT_T, colour, sides=8)


def playing_card(mesh, cx, cy, z, rot=0.0, red=False):
    """A crisp rectangular playing card lying flat on the felt."""
    w, l = 0.036, 0.052
    c, s = math.cos(rot), math.sin(rot)
    pts = []
    for dx, dy in ((-w, -l), (w, -l), (w, l), (-w, l)):
        pts.append((cx + dx * c - dy * s, cy + dx * s + dy * c, z + 0.002))
    mesh.face(pts, (0, 0, 1), PAINT_T, (248, 246, 240))
    # Tiny red or black pip bar on the card face
    ppts = []
    for dx, dy in ((-0.012, -0.016), (0.012, -0.016), (0.012, 0.016), (-0.012, 0.016)):
        ppts.append((cx + dx * c - dy * s, cy + dx * s + dy * c, z + 0.003))
    mesh.face(ppts, (0, 0, 1), PAINT_T, (176, 36, 36) if red else (28, 28, 32))


def green_glass_lamp(cx, cy, z_bottom=F + 1.88, width=1.18, seed=0):
    """Iconic low cone-free green glass billiard/dealer lamp hung on two thin brass rods."""
    s = sets.Set(p, 'green lamp %d' % seed, (cx, cy, z_bottom), 270, seed)
    lm = s.mesh
    rod_top = H - z_bottom
    hw, hd = width / 2, 0.145
    # Twin brass ceiling drop rods + canopy plate
    for rx in (-hw * 0.62, hw * 0.62):
        lm.rod((rx, 0, 0.17), (rx, 0, rod_top), 0.010, STEEL, BRASS, sides=6)
        lm.rod((rx, 0, rod_top - 0.025), (rx, 0, rod_top), 0.042, STEEL, BRASS, sides=8)
    # Rectangular cone-free shade: vertical emerald green glass sides + brass top cap + glowing cream diffuser
    lm.box((-hw, -hd, 0.02), (hw, hd, 0.155), GREEN_GLASS_T, (255, 255, 255), skip='z', light=1.45)
    # Glowing frosted diffuser underneath (visible from player height!)
    lm.face([(-hw + 0.02, -hd + 0.02, 0.018), (hw - 0.02, -hd + 0.02, 0.018),
             (hw - 0.02, hd - 0.02, 0.018), (-hw + 0.02, hd - 0.02, 0.018)],
            (0, 0, -1), PAINT_T, (255, 252, 224), light=1.8)
    # Slim brass frame ribs & end-caps
    lm.box((-hw - 0.015, -hd - 0.015, 0.152), (hw + 0.015, hd + 0.015, 0.175), STEEL, BRASS)
    lm.box((-hw - 0.012, -hd - 0.012, 0.0), (hw + 0.012, hd + 0.012, 0.022), STEEL, BRASS)
    for rx in (-hw - 0.012, 0.0, hw + 0.012):
        lm.box((rx - 0.012, -hd - 0.014, 0.0), (rx + 0.012, hd + 0.014, 0.172), STEEL, BRASS)
    lm.make()


def practice_table(cx, cy, felt_tex, roulette=False, seed=0):
    """A worn 1.66 x 0.92 m, 0.76 m tall casino practice table with padded leatherette bumper,
    wooden chip tray, card shoe, discard rack, clay chips, dealt cards, and folding chairs."""
    s = sets.Set(p, 'practice table %d' % seed, (cx, cy, F), 270, seed)
    tm = s.mesh
    tw, td = 0.83, 0.46     # half-width, half-depth -> 1.66 x 0.92 m
    th = 0.76                # matches folding chair (1810) seat height comfortably!

    # Sturdy dark walnut apron & four tapered legs with brass foot caps
    tm.box((-tw + 0.04, -td + 0.04, th - 0.10), (tw - 0.04, td - 0.04, th - 0.03), WOOD_T, (186, 158, 128))
    for lx in (-tw + 0.10, tw - 0.16):
        for ly in (-td + 0.10, td - 0.16):
            tm.box((lx, ly, 0.03), (lx + 0.06, ly + 0.06, th - 0.08), WOOD_T, (152, 126, 98))
            tm.box((lx - 0.004, ly - 0.004, 0.0), (lx + 0.064, ly + 0.064, 0.03), STEEL, BRASS)
    # Cross stretcher bar near bottom for realism
    tm.box((-tw + 0.14, -0.025, 0.18), (tw - 0.14, 0.025, 0.22), WOOD_T, (140, 114, 88))

    # Padded dark-espresso leatherette bumper rail surrounding the felt
    rail_col = (38, 28, 24)
    tm.box((-tw, td - 0.085, th - 0.03), (tw, td, th + 0.035), PAINT_T, rail_col)
    tm.box((-tw, -td, th - 0.03), (tw, -td + 0.085, th + 0.035), PAINT_T, rail_col)
    tm.box((-tw, -td + 0.085, th - 0.03), (-tw + 0.085, td - 0.085, th + 0.035), PAINT_T, rail_col)
    tm.box((tw - 0.085, -td + 0.085, th - 0.03), (tw, td - 0.085, th + 0.035), PAINT_T, rail_col)

    # Worn felt playing surface (facing UP with fit=True so markings are sharp & readable!)
    tm.face([(-tw + 0.08, -td + 0.08, th + 0.002), (tw - 0.08, -td + 0.08, th + 0.002),
             (tw - 0.08, td - 0.08, th + 0.002), (-tw + 0.08, td - 0.08, th + 0.002)],
            (0, 0, 1), felt_tex, fit=True)
    # Solid plywood underside under the felt
    tm.box((-tw + 0.06, -td + 0.06, th - 0.03), (tw - 0.06, td - 0.06, th), WOOD_T, (140, 110, 82), skip='z')

    if roulette:
        # Mini practice roulette wheel on the left end of the table
        wx, wy = -0.50, 0.0
        tm.rod((wx, wy, th), (wx, wy, th + 0.055), 0.21, WOOD_T, (162, 116, 72), sides=14)
        tm.rod((wx, wy, th + 0.055), (wx, wy, th + 0.068), 0.165, PAINT_T, (38, 92, 52), sides=14)
        tm.rod((wx, wy, th + 0.068), (wx, wy, th + 0.075), 0.125, PAINT_T, (152, 34, 34), sides=12)
        tm.rod((wx, wy, th + 0.075), (wx, wy, th + 0.115), 0.038, STEEL, BRASS, sides=8)
        tm.rod((wx, wy, th + 0.115), (wx, wy, th + 0.132), 0.012, STEEL, BRASS, sides=8)
        # Practice chip stacks placed on roulette layout
        chip_stack(tm, 0.04, 0.10, th + 0.002, 5, (182, 42, 38))
        chip_stack(tm, 0.22, -0.06, th + 0.002, 4, (36, 122, 66))
        chip_stack(tm, 0.42, 0.08, th + 0.002, 6, (238, 238, 232))
        chip_stack(tm, 0.56, -0.10, th + 0.002, 3, (32, 32, 36))
    else:
        # Dealer chip rack on the north (dealer) side of the table
        tm.box((-0.24, td - 0.24, th), (0.24, td - 0.11, th + 0.025), PAINT_T, (36, 36, 40))
        rack_cols = ((238, 238, 232), (182, 42, 38), (36, 122, 66), (32, 32, 36), (104, 48, 128))
        for i, rc in enumerate(rack_cols):
            rx = -0.18 + i * 0.09
            tm.box((rx - 0.03, td - 0.22, th + 0.025), (rx + 0.03, td - 0.13, th + 0.052), PAINT_T, rc)
        # Angled acrylic/black card dealing shoe on dealer's right (table +x side)
        tm.box((0.40, td - 0.26, th), (0.58, td - 0.11, th + 0.085), PAINT_T, (28, 28, 32))
        tm.box((0.42, td - 0.24, th + 0.02), (0.56, td - 0.13, th + 0.092), PAINT_T, (242, 238, 228))
        # Discard rack on dealer's left (-x side)
        tm.box((-0.56, td - 0.23, th), (-0.44, td - 0.12, th + 0.095), PAINT_T, (52, 52, 58))
        tm.box((-0.545, td - 0.215, th + 0.01), (-0.455, td - 0.135, th + 0.07), PAINT_T, (238, 232, 218))
        # Practice chip stacks & dealt cards in front of player spots
        chip_stack(tm, -0.34, -0.18, th + 0.002, 5, (182, 42, 38))
        chip_stack(tm, -0.28, -0.22, th + 0.002, 4, (36, 122, 66))
        chip_stack(tm, 0.04, -0.23, th + 0.002, 6, (238, 238, 232))
        chip_stack(tm, 0.36, -0.18, th + 0.002, 4, (32, 32, 36))
        playing_card(tm, -0.32, -0.06, th + 0.002, rot=0.14, red=True)
        playing_card(tm, -0.26, -0.05, th + 0.002, rot=-0.08, red=False)
        playing_card(tm, 0.00, -0.08, th + 0.002, rot=0.06, red=False)
        playing_card(tm, 0.06, -0.07, th + 0.002, rot=0.20, red=True)
        playing_card(tm, 0.32, -0.06, th + 0.002, rot=-0.15, red=True)
        playing_card(tm, 0.02, 0.12, th + 0.002, rot=0.03, red=True)

    tm.solid((-tw, -td, 0.0), (tw, td, th + 0.04))
    s.occupies((-tw, -td, 0.0), (tw, td, th + 0.14))
    tm.make()

    # Low cone-free green glass lamp directly above the table
    green_glass_lamp(cx, cy, z_bottom=F + 1.88, width=1.18, seed=seed + 50)


# ---------------------------------------------------------------------------------------------------- layout: 4 practice tables
# Front row (closer to teacher platform): green & blue blackjack tables
T1 = (-14.70, -12.45)
T2 = (-11.65, -12.45)
# Back row (clear of BOTH door swings! South door stops at y=-16.73, West door stops at x=-15.94)
T3 = (-14.15, -15.20)
T4 = (-11.20, -15.20)

practice_table(*T1, FELT_GREEN_T, roulette=False, seed=1)
practice_table(*T2, FELT_BLUE_T, roulette=False, seed=2)
practice_table(*T3, FELT_BLUE_T, roulette=False, seed=3)
practice_table(*T4, FELT_ROULETTE_T, roulette=True, seed=4)

# Folding chairs (1810 cj_foldchair, front is -y in model space -> facing 90 = +y NORTH, 270 = -y SOUTH).
# sets.Set.game auto-centers model 1810 on (0,0) with half-depth 0.279 m; 0.78 m leaves 4 cm clear of table bumper (0.46 m).
# Pupils deal to each other: one centered dealer chair on north side looking SOUTH, two player chairs on south side looking NORTH.
for tx, ty in (T1, T2, T3, T4):
    prop(1810, tx, ty + 0.78, 270)            # dealer seat facing SOUTH toward felt
    prop(1810, tx - 0.36, ty - 0.78, 90)      # left player seat facing NORTH toward felt
    prop(1810, tx + 0.36, ty - 0.78, 90)      # right player seat facing NORTH toward felt


# ---------------------------------------------------------------------------------------------------- north front wall: teacher platform, coffee corner, supply cabinet
# Note: in sets.Set(..., facing=270), yaw=0 so local +y is NORTH (outside wall) and local -y is SOUTH (inside room)!
# Teacher's raised platform (0.16 m high, oak bullnose edge, matching brown carpet top)
plat = sets.Set(p, 'teacher platform', (-13.10, Y1, F), 270, 20)
pm = plat.mesh
pw, pd, ph = 1.65, 1.44, 0.16
pm.box((-pw, -pd, 0.0), (pw, 0.0, ph - 0.01), CARPET_T, (255, 255, 255), skip='z')
pm.face([(-pw, -pd, ph), (pw, -pd, ph), (pw, 0.0, ph), (-pw, 0.0, ph)], (0, 0, 1), CARPET_T, (255, 255, 255), 1.35)
# Oak bullnose trim wrapping the front (south) & sides of the platform
pm.box((-pw - 0.02, -pd - 0.02, 0.0), (pw + 0.02, -pd + 0.04, ph + 0.008), WOOD_T, (186, 152, 114))
pm.box((-pw - 0.02, -pd, 0.0), (-pw + 0.02, 0.0, ph + 0.008), WOOD_T, (186, 152, 114))
pm.box((pw - 0.02, -pd, 0.0), (pw + 0.02, 0.0, ph + 0.008), WOOD_T, (186, 152, 114))
pm.solid((-pw, -pd, 0.0), (pw, 0.0, ph))
plat.occupies((-pw, -pd, 0.0), (pw, 0.0, ph - 0.01))
pm.make()

# Instructor's oak desk on the raised platform (modesty panel faces SOUTH toward class, drawers face NORTH toward teacher!)
tdesk = sets.Set(p, 'teacher desk', (-13.10, Y1 - 1.06, F + ph), 270, 21)
dm = tdesk.mesh
dw, dd, dh = 0.78, 0.30, 0.75
dm.box((-dw, -dd, 0.04), (dw, -dd + 0.04, dh - 0.04), WOOD_T, (176, 144, 110))      # modesty panel facing class (south)
dm.box((-dw, -dd, 0.0), (-dw + 0.36, dd, dh - 0.04), WOOD_T, (164, 134, 102))     # left drawer pedestal
dm.box((dw - 0.36, -dd, 0.0), (dw, dd, dh - 0.04), WOOD_T, (164, 134, 102))       # right drawer pedestal
for dz in (0.16, 0.38, 0.56):
    dm.box((-dw + 0.06, dd, dz + 0.04), (-dw + 0.30, dd + 0.02, dz + 0.065), STEEL, BRASS)
    dm.box((dw - 0.30, dd, dz + 0.04), (dw - 0.06, dd + 0.02, dz + 0.065), STEEL, BRASS)
dm.box((-dw - 0.04, -dd - 0.03, dh - 0.04), (dw + 0.04, dd + 0.03, dh), WOOD_T, (204, 168, 128))
# Open rule binder, stack of red-backed practice decks, and brass bell
dm.box((-0.26, -0.14, dh), (0.12, 0.14, dh + 0.025), PAINT_T, (242, 236, 222))
dm.box((-0.24, -0.12, dh + 0.025), (-0.08, 0.12, dh + 0.032), PAINT_T, (192, 188, 178))
dm.box((0.28, -0.12, dh), (0.42, 0.04, dh + 0.065), PAINT_T, CRIMSON)
dm.rod((0.52, -0.12, dh), (0.52, -0.12, dh + 0.045), 0.045, STEEL, BRASS, sides=10)
dm.solid((-dw - 0.04, -dd - 0.03, 0.0), (dw + 0.04, dd + 0.03, dh))
tdesk.occupies((-dw - 0.04, -dd - 0.03, 0.0), (dw + 0.04, dd + 0.03, dh + 0.12))
dm.make()
# Teacher's mug + leather swivel chair (1714 front -y -> facing 270 looks south toward class, clear of desk!)
sets.cup(p, (-13.56, Y1 - 1.00, F + ph + dh), 270, (240, 234, 218), mug=True, seed=22)
prop(1714, -13.10, Y1 - 0.34, 270, z=F + ph, collide=True)

# Coffee corner on the NW wall (X = -17.34 to -15.30, Y = -9.28 going SOUTH -y into room)
coff = sets.Set(p, 'coffee corner', (-16.08, Y1, F), 270, 30)
cfm = coff.mesh
# Low walnut credenza cabinet (1.68 m wide, 0.56 m deep, 0.86 m tall)
cfm.box((-0.84, -0.54, 0.0), (0.84, 0.0, 0.82), WOOD_T, (180, 148, 114))
cfm.box((-0.84, -0.56, 0.0), (0.84, -0.54, 0.10), PAINT_T, WALNUT_DARK)
for dx in (-0.42, 0.0, 0.42):
    cfm.box((dx - 0.19, -0.565, 0.15), (dx + 0.19, -0.54, 0.75), WOOD_T, (158, 128, 96))
    cfm.box((dx + 0.12, -0.585, 0.42), (dx + 0.145, -0.565, 0.54), STEEL, BRASS)
cfm.box((-0.87, -0.58, 0.82), (0.87, 0.0, 0.86), PAINT_T, (222, 216, 202))
# Napkin dispenser, sugar & creamer jars
cfm.box((0.28, -0.36, 0.86), (0.44, -0.24, 0.99), STEEL, (198, 202, 206))
cfm.rod((0.56, -0.28, 0.86), (0.56, -0.28, 0.97), 0.048, PAINT_T, (242, 238, 228), sides=10)
cfm.rod((0.70, -0.28, 0.86), (0.70, -0.28, 0.95), 0.042, PAINT_T, (184, 62, 46), sides=10)
cfm.solid((-0.87, -0.58, 0.0), (0.87, 0.0, 0.86))
coff.occupies((-0.87, -0.58, 0.0), (0.87, 0.0, 1.35))
cfm.make()
# Commercial coffee brewer (2500) + stacked paper cups
prop(2500, -16.50, Y1 - 0.30, 270, z=F + 0.86, collide=False)
for k in range(3):
    sets.cup(p, (-15.98 + k * 0.11, Y1 - 0.34, F + 0.86), 270, (242, 236, 218), seed=31 + k)

# Water cooler beside coffee corner (built cleanly in walnut/white/blue) + small office wastebin
cool = sets.Set(p, 'water cooler', (-15.00, Y1 - 0.24, F), 270, 35)
clm = cool.mesh
clm.box((-0.17, -0.17, 0.0), (0.17, 0.17, 0.92), PAINT_T, (228, 226, 218))
clm.box((-0.14, -0.21, 0.56), (0.14, -0.17, 0.72), PAINT_T, (168, 174, 178))
clm.box((-0.07, -0.22, 0.74), (-0.03, -0.17, 0.78), PAINT_T, (48, 96, 176))
clm.box((0.03, -0.22, 0.74), (0.07, -0.17, 0.78), PAINT_T, (186, 48, 42))
clm.rod((0, 0, 0.92), (0, 0, 1.24), 0.14, PAINT_T, (158, 204, 234), sides=12)
clm.rod((0, 0, 1.24), (0, 0, 1.32), 0.09, PAINT_T, (132, 186, 224), sides=10)
clm.solid((-0.18, -0.20, 0.0), (0.18, 0.18, 1.34))
cool.occupies((-0.18, -0.20, 0.0), (0.18, 0.18, 1.36))
clm.make()

# Small wastebin tucked cleanly west of the coffee corner (3 cm clear!)
bin_s = sets.Set(p, 'wastebin', (-17.14, Y1 - 0.30, F), 270, 36)
bin_s.mesh.rod((0, 0, 0), (0, 0, 0.44), 0.14, PAINT_T, (64, 58, 54), sides=10, end_radius=0.16)
bin_s.mesh.solid((-0.16, -0.16, 0.0), (0.16, 0.16, 0.44))
bin_s.occupies((-0.16, -0.16, 0.0), (0.16, 0.16, 0.46))
bin_s.mesh.make()

# Low walnut supply bookcase / credenza on NE wall (1.30 m tall so BJ PROCEDURES chart hangs cleanly at eye level above it!)
cab = sets.Set(p, 'supply cabinet', (-10.02, Y1, F), 270, 40)
cbm = cab.mesh
cbm.box((-0.90, -0.44, 0.0), (0.90, 0.0, 1.22), WOOD_T, (172, 140, 108))
cbm.box((-0.92, -0.46, 1.22), (0.92, 0.0, 1.28), WOOD_T, (148, 118, 88))
# Dark recessed shelf bays facing SOUTH (-y)
for sz in (0.14, 0.50, 0.86):
    cbm.box((-0.82, -0.45, sz), (0.82, -0.34, sz + 0.30), PAINT_T, (42, 30, 22))
    cbm.box((-0.82, -0.45, sz), (0.82, -0.34, sz + 0.03), WOOD_T, (164, 134, 102))
# Chip briefcases, boxed card bricks, rule binders & folded dealer vests visibly sitting on shelves
for bx, col in ((-0.58, (194, 198, 202)), (0.04, (194, 198, 202)), (0.52, (42, 42, 48))):
    cbm.box((bx - 0.16, -0.455, 0.89), (bx + 0.16, -0.36, 1.03), STEEL, col)
for bx, col in ((-0.56, HUNTER), (-0.20, CRIMSON), (0.18, (238, 232, 214)), (0.52, (36, 70, 118))):
    cbm.box((bx - 0.12, -0.455, 0.53), (bx + 0.12, -0.36, 0.66), PAINT_T, col)
for bx, col in ((-0.50, (32, 32, 36)), (0.18, (120, 42, 42))):
    cbm.box((bx - 0.24, -0.455, 0.17), (bx + 0.24, -0.36, 0.32), PAINT_T, col)
# Stack of practice card decks & binder resting on top of the credenza
cbm.box((-0.52, -0.36, 1.28), (-0.22, -0.14, 1.33), PAINT_T, HUNTER)
cbm.box((0.24, -0.34, 1.28), (0.48, -0.14, 1.34), PAINT_T, CRIMSON)
cbm.solid((-0.92, -0.46, 0.0), (0.92, 0.0, 1.28))
cab.occupies((-0.92, -0.46, 0.0), (0.92, 0.0, 1.36))
cbm.make()


# ---------------------------------------------------------------------------------------------------- east wall: continuous wall of mirrors + framed charts
# Real studio mirror wall (5.00 m wide, F+0.55 to F+2.18) divided visually by slim chrome seams into 4 panels
MY0, MY1 = -15.30, -10.30
MZ0, MZ1 = F + 0.55, F + 2.18
mw = sets.Set(p, 'mirror wall', (X1, (MY0 + MY1) / 2, F), 180, 50)
mm = mw.mesh
mh = (MY1 - MY0) / 2
lz0, lz1 = MZ0 - F, MZ1 - F
# Walnut outer frame
mm.box((-mh - 0.06, -0.04, lz0 - 0.06), (mh + 0.06, 0.0, lz0), WOOD_T, (148, 116, 86))
mm.box((-mh - 0.06, -0.04, lz1), (mh + 0.06, 0.0, lz1 + 0.06), WOOD_T, (148, 116, 86))
mm.box((-mh - 0.06, -0.04, lz0), (-mh, 0.0, lz1), WOOD_T, (148, 116, 86))
mm.box((mh, -0.04, lz0), (mh + 0.06, 0.0, lz1), WOOD_T, (148, 116, 86))
# Subtle silver-blue mirror backing quad (looks like a bright wall of mirrors in Python renders!)
mm.face([(-mh, -0.025, lz0), (mh, -0.025, lz0), (mh, -0.025, lz1), (-mh, -0.025, lz1)],
        (0, -1, 0), MIRROR_T, (255, 255, 255), fit=True, light=1.12)
# Slim vertical chrome divider strips splitting into 4 tall joined studio mirror panes
for d_off in (-mh / 2, 0.0, mh / 2):
    mm.box((d_off - 0.012, -0.048, lz0), (d_off + 0.012, -0.026, lz1), STEEL, (196, 202, 208))
mm.make()

# Register REAL in-game mirror (facing WEST -x into the room: left-to-right looking East is +y to -y!)
p.mirror('DealerSchoolMirror', [
    local(X1 - 0.04, MY1, MZ0),
    local(X1 - 0.04, MY0, MZ0),
    local(X1 - 0.04, MY0, MZ1),
    local(X1 - 0.04, MY1, MZ1),
], deep=6.0)


# Helper for big crisp framed wall charts & boards
def framed_wall(x, y, z, facing, texture, width, height, name, frame_col=WALNUT_DARK, depth=0.03):
    s = sets.Set(p, 'chart ' + name, (x, y, F), facing, 60)
    hw, hh = width / 2, height / 2
    zc = z - F
    fm = s.mesh
    # Frame backing & bevel border
    fm.box((-hw - 0.035, -depth, zc - hh - 0.035), (hw + 0.035, -0.004, zc + hh + 0.035), PAINT_T, frame_col)
    fm.face([(-hw, -depth - 0.004, zc - hh), (hw, -depth - 0.004, zc - hh),
             (hw, -depth - 0.004, zc + hh), (-hw, -depth - 0.004, zc + hh)],
            (0, -1, 0), texture, fit=True, light=1.08)
    fm.make()


# North wall: big teaching chalkboard centered above teacher's desk + framed Chip & Blackjack charts on flanks
framed_wall(-13.10, Y1, F + 1.72, 270, BOARD_T, 1.92, 0.96, 'board', frame_col=OAK)
framed_wall(-16.22, Y1, F + 1.66, 270, CHIP_CHART_T, 1.24, 0.92, 'chips_n', frame_col=WALNUT_DARK)
framed_wall(-10.02, Y1, F + 1.88, 270, BJ_CHART_T, 1.12, 0.78, 'bj_n', frame_col=WALNUT_DARK)

# East wall (south of the mirror wall, Y = -15.45 to -18.00): big framed charts & cork noticeboard!
framed_wall(X1, -16.12, F + 1.62, 180, POKER_CHART_T, 1.08, 1.08, 'poker_e', frame_col=WALNUT_DARK)
framed_wall(X1, -17.34, F + 1.78, 180, ODDS_CHART_T, 1.08, 0.80, 'odds_e', frame_col=WALNUT_DARK)
framed_wall(X1, -17.34, F + 0.96, 180, NOTICE_T, 1.04, 0.52, 'notice_e', frame_col=OAK)

# Slim recessed ceiling light panels over teacher's desk & coffee corner (cone-free flush panels)
panels = sets.Set(p, 'ceiling panels', (0, 0, 0), 270, 70)
for px, py, pw, pd in ((-13.10, -10.05, 1.30, 0.42), (-16.20, -10.10, 0.96, 0.36), (-10.05, -10.10, 0.96, 0.36)):
    panels.mesh.box((px - pw / 2, py - pd / 2, H - 0.03), (px + pw / 2, py + pd / 2, H), PAINT_T, (206, 204, 198))
    panels.mesh.face([(px - pw / 2 + 0.04, py - pd / 2 + 0.04, H - 0.032), (px + pw / 2 - 0.04, py - pd / 2 + 0.04, H - 0.032),
                      (px + pw / 2 - 0.04, py + pd / 2 - 0.04, H - 0.032), (px - pw / 2 + 0.04, py + pd / 2 - 0.04, H - 0.032)],
                     (0, 0, -1), PAINT_T, (255, 252, 236), light=1.55)
panels.mesh.make()

# Entrance mats inside both glass doors (thin flush dark brown ribbed mat, NOT dirt!)
mats = sets.Set(p, 'doormats', (0, 0, 0), 270, 72)
mats.mesh.face([(DOOR_S_X0 - 0.05, Y0 + 0.04, F + 0.005), (DOOR_S_X1 + 0.05, Y0 + 0.04, F + 0.005),
                (DOOR_S_X1 + 0.05, Y0 + 0.78, F + 0.005), (DOOR_S_X0 - 0.05, Y0 + 0.78, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.face([(X0 + 0.04, DOOR_W_Y0 - 0.05, F + 0.005), (X0 + 0.78, DOOR_W_Y0 - 0.05, F + 0.005),
                (X0 + 0.78, DOOR_W_Y1 + 0.05, F + 0.005), (X0 + 0.04, DOOR_W_Y1 + 0.05, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()


# ---------------------------------------------------------------------------------------------------- indoor zone + people (life.Home!)
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.4), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.DealerSchoolLV]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

# 4 people on a realistic Las Venturas dealer-school daily schedule (NO [Crowd.] section!):
# 171 = veteran LV blackjack dealer instructor, 172 = female croupier trainee,
# 141 = office-wear student, 240 = young male student
h = life.Home(p)
h.point('street', DOOR_S_C, -20.1, GROUND)
h.point('entry_s', DOOR_S_C, -17.20, F)
h.point('center_aisle_s', -12.90, -16.65, F)
h.point('center_aisle_m', -12.90, -13.85, F)
h.point('center_aisle_n', -12.90, -11.15, F)
h.point('entry_w', -16.30, DOOR_W_C, F)
h.point('west_lane', -16.30, -13.85, F)
h.point('west_coffee', -16.25, -10.55, F)
h.point('mirror_lane', -9.65, -13.85, F)
h.point('mirror_n', -9.65, -11.15, F)
h.point('mirror_s', -9.65, -16.65, F)
h.point('t1_dealer', T1[0], -11.15, F)
h.point('t2_dealer', T2[0], -11.15, F)
h.point('t3_dealer', T3[0], -13.85, F)
h.point('t4_dealer', T4[0], -13.85, F)
h.point('t1_play', T1[0] - 0.36 - 0.56, -13.85, F)
h.point('t2_play', T2[0] + 0.36 + 0.56, -13.85, F)
h.point('t3_play', T3[0] - 0.36 - 0.56, -16.65, F)
h.point('t4_play', T4[0] + 0.36 + 0.56, -16.65, F)
h.point('teach_front', -13.10, -11.15, F)

h.link('street', 'entry_s', 'center_aisle_s', 'center_aisle_m', 'center_aisle_n', 'teach_front')
h.link('center_aisle_s', 't3_play')
h.link('center_aisle_s', 't4_play', 'mirror_s', 'mirror_lane')
h.link('center_aisle_m', 't1_play', 'west_lane', 'entry_w')
h.link('west_lane', 'west_coffee')
h.link('center_aisle_m', 't2_play', 'mirror_lane', 'mirror_n', 't2_dealer', 'center_aisle_n')
h.link('center_aisle_n', 't1_dealer')
h.link('center_aisle_m', 't3_dealer')
h.link('center_aisle_m', 't4_dealer')

# Out-of-sight away point east of the building along the south sidewalk (far past X1=-8.84)
h.away(2.0, -20.1, GROUND)

# Spots: instructors & trainees dealing/practicing at tables, watching hands at mirror wall, coffee breaks
h.spot('teach_board', 'teach_front', (-13.10, -11.15), (0, -1), 'talk', F)
h.spot('check_t1', 't1_dealer', (T1[0] - 0.55, -11.15), (0.3, -1), 'look', F)
h.spot('check_t4', 't4_dealer', (T4[0] + 0.55, -13.85), (-0.3, -1), 'look', F)
h.spot('coffee_1', 'west_coffee', (-16.25, -10.45), (0, 1), 'stand', F)
h.spot('coffee_2', 'west_coffee', (-15.70, -10.55), (-1, 0), 'talk', F)
h.spot('mirror_drill', 'mirror_lane', (-9.52, -13.85), (1, 0), 'look', F)
h.spot('mirror_drill_2', 'mirror_n', (-9.52, -11.45), (1, 0), 'look', F)
h.spot('deal_t1', 't1_dealer', (T1[0] + 0.62, -11.20), (-0.3, -1), 'stand', F)
h.spot('deal_t2', 't2_dealer', (T2[0] - 0.62, -11.20), (0.3, -1), 'talk', F)
h.spot('play_t1_l', 't1_play', (T1[0] - 0.92, -13.85), (0.7, 0.7), 'stand', F)
h.spot('play_t2_r', 't2_play', (T2[0] + 0.92, -13.85), (-0.7, 0.7), 'talk', F)
h.spot('play_t3_l', 't3_play', (T3[0] - 0.92, -16.65), (0.7, 0.7), 'look', F)
h.spot('play_t4_r', 't4_play', (T4[0] + 0.92, -16.65), (-0.7, 0.7), 'stand', F)

# Full varied 1992 class day (no two people share a spot or exceed animation variants)
h.person(171, 'man', {0: 'out', 7: 'teach_board', 9: 'check_t1', 11: 'teach_board', 13: 'coffee_1', 14: 'check_t4', 17: 'teach_board', 20: 'out'})
h.person(172, 'woman', {0: 'out', 8: 'play_t1_l', 10: 'mirror_drill', 12: 'coffee_2', 13: 'play_t2_r', 16: 'deal_t1', 19: 'out'})
h.person(141, 'woman', {0: 'out', 8: 'play_t3_l', 10: 'play_t4_r', 11: 'mirror_drill_2', 13: 'play_t3_l', 15: 'coffee_1', 16: 'play_t4_r', 19: 'out'})
h.person(240, 'man', {0: 'out', 8: 'play_t4_r', 10: 'deal_t2', 12: 'coffee_1', 13: 'deal_t1', 15: 'play_t4_r', 16: 'play_t2_r', 17: 'mirror_drill', 19: 'out'})

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(DOOR_S_C, -20.5, GROUND + 0.4)
p.opening((DOOR_S_X0 + DOOR_GAP, WALL_S, F), (DOOR_S_X1 - DOOR_GAP, Y0, DOOR_TOP - DOOR_GAP), axis=1)
p.opening((WALL_W, DOOR_W_Y0 + DOOR_GAP, F), (X0, DOOR_W_Y1 - DOOR_GAP, DOOR_TOP - DOOR_GAP), axis=0)
for a, b in SOUTH_WINDOWS:
    p.opening((a, WALL_S, SILL), (b, Y0, HEAD), axis=1)
for a, b in WEST_WINDOWS:
    p.opening((WALL_W, a, SILL), (X0, b, HEAD), axis=0)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'south door inside': (DOOR_S_C, -17.20),
    'west door inside': (-16.30, DOOR_W_C),
    'teacher platform': (-13.10, -11.10),
    'coffee corner': (-16.25, -10.45),
    'supply cabinet': (-10.02, -10.45),
    'mirror wall': (-9.55, -13.70),
    'charts corner': (-9.55, -16.80),
    'table 1': (T1[0], -13.70),
    'table 2': (T2[0], -13.70),
    'table 3': (T3[0], -16.25),
    'table 4': (T4[0], -16.25),
}.items()}

EYES = [local(*q) for q in (
    (DOOR_S_C, -17.20, F + 1.65),
    (-16.30, DOOR_W_C, F + 1.65),
    (-12.68, -13.70, F + 1.65),
    (-12.68, -11.20, F + 1.65),
    (-16.25, -10.60, F + 1.65),
    (-9.65, -13.70, F + 1.65),
    (-9.65, -16.50, F + 1.65),
    (-15.50, -16.80, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    # Front from the south street showing corner bay, glass doors, green lamps & sign
    front = look((-14.2, -29.5, GROUND + 2.0), (-12.9, -18.2, GROUND + 1.7), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    # Straight above with ceiling cut away
    above = look((-13.09, -13.70, 12.0), (-13.09, -13.68, F), (1280, 800), 50, cut=B.position[2] + H - 0.12)
    above.save(os.path.join(folder, 'above.png'))
    # Inside 1: from near south door looking across practice tables toward teacher's raised desk & coffee corner
    inside_1 = look((-12.10, -17.55, F + 1.62), (-13.30, -10.20, F + 1.15), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    # Inside 2: from NW coffee corner looking diagonally across green/blue tables to wall of mirrors & charts
    inside_2 = look((-16.70, -10.20, F + 1.62), (-9.40, -15.60, F + 1.10), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    prog = Image.new('RGB', (1600, 900))
    for i, img in enumerate((front, above, inside_1, inside_2)):
        prog.paste(img.resize((800, 450), Image.Resampling.LANCZOS), (800 * (i % 2), 450 * (i // 2)))
    prog.save(os.path.join(folder, 'progress.png'))


if __name__ == '__main__':
    for thing in p.things():
        for part in thing.parts:
            for material in part.materials:
                if material['texture']:
                    txd.image(thing.archive, material['texture'])
    if '--quick' not in sys.argv:
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
    folder = p.save()
    print(folder)
    pictures_out()
