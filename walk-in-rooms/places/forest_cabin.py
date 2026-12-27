"""Whetstone Ranger Station #4 (ForestCabin): a lonely ranger's log cabin on the coast road below Mount Chiliad.

Built inside the existing round-log shell `logcabinn` (#18267, with `logcabinnlogs` outside). Inside walls are clad floor-to-ceiling
in round logs with mossy chinking, wide dark-pine floorboards, and heavy dark timber beams beneath a plank ceiling.

Layout (9.39 m x 15.84 m, divided by a log partition with a wide 1.64 m open timber archway):
  - Main Warming & Radio Room (south, y = -6.75..+2.82):
      * Center-south cast-iron wood stove on a slate hearth pad with glowing firebox embers, whistling kettle, enamel coffee pot,
        stovepipe to the ceiling, firewood rack, coal bucket, poker, and rocking chair facing the fire.
      * West wall ranger's radio desk with VHF transceiver set, handset, whip antenna, open weather log book, binoculars,
        brass desk lantern, coffee mug, clipboard, large Mount Chiliad & Whetstone wall map with 3D coloured push-pins,
        and weather/radio notice board.
      * South-west hikers' map table with two chairs facing each other, folded trail map, thermos, mugs, and hurricane lantern.
      * South-east gear wall with handcrafted wooden snowshoes, boot & rope bench, hikers' rations shelves, yellow rain slicker
        on coat pegs by the door, and a tame crow's forked-branch perch (with newspaper, water dish, and stolen brass key).
      * North-east welcome coffee urn counter, mugs, stack of grey wool blankets, and August 1992 forestry calendar.
  - Bunk & Mudroom (north, y = +2.98..+9.09):
      * Built-in timber bunk bed with rumpled grey wool blanket, pillow, safety rail, ladder, storage chest, and bedside rug.
      * Low nightstand with oil lantern below the north-east window sill.
      * Forestry tool cabinet between the north windows (hardhats, red kerosene cans).
      * North-west kitchenette / pantry below the window sill (two-burner camp stove with skillet, enamel basin with tap, jerrycan).
      * West back-door mudroom bench, extra snowshoes, firewood crate, and coir doormats inside both exterior doors.

Both exterior doors (east main porch door and west back door) are real swinging doors, and all seven windows are real clear-glass
windows framed through the thick log walls. Life plan uses `life.Home` (ranger Ed + two hikers who come up the east ramp to warm up)
and pauses outdoor walks during mission BCRASH1 (2.7 m away).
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
import pictures
import scene
import sets
import txd
from place import Place

p = Place('ForestCabin', 'logcabinn', (-2814, -1523), 102620, shared=True)
B = p.building


def local(*q):
    return np.asarray(p.world(np.atleast_2d(np.asarray(q, float))))[0]


# Frame of logcabinn (aligned with world axes; pos = -2816.18, -1524.28, 139.77)
# Floor of logcabinn is z = +0.08, ceiling is z = +3.34, ground outside is z = -1.48.
F = 0.14   # 6 cm above logcabinn floor (+0.08) across the entire cabin
H = 3.28   # just below logcabinn ceiling (+3.34)
X0, X1 = -4.67, 4.72      # inner wall faces (9.39 m wide; logcabinn is -4.688..+4.742)
Y0, Y1 = -6.75, 9.09      # inner wall faces (15.84 m long; logcabinn is -6.773..+9.109)
PART_Y = 2.90             # partition wall center separating warming room from bunk/mudroom
PART_T = 0.16             # partition wall thickness (y = 2.82..2.98)
ARCH_X0, ARCH_X1 = -0.82, 0.82
ARCH_TOP = 2.38

# Outer wall faces of logcabinn (measured from mesh)
WEST_OUT, EAST_OUT = -5.203, 5.219
SOUTH_OUT, NORTH_OUT = -7.344, 9.555

# Exact measured existing door openings in logcabinn
# East front door onto the big porch & ramp: raw y = -0.36..+0.92 (1.28 m), z = 0.05..2.89
DOOR_E_RAW = (-0.36, 0.92, 2.89)
DOOR_E_C = 0.28
# Using 'barn' door (1.20 x 2.19 m): clear opening 1.14 x 2.16 m (3 cm overlap each side & top)
DOOR_E = (DOOR_E_C - 0.57, DOOR_E_C + 0.57, F + 2.16)

# West back door onto the west deck: raw y = 4.80..6.44 (1.64 m), z = 0.05..2.85 (invisible col wall up to 1.45 cut below!)
DOOR_W_RAW = (4.80, 6.44, 2.85)
DOOR_W_C = 5.62
# Using 'dark' door (0.95 x 2.10 m): clear opening 0.89 x 2.07 m
DOOR_W = (DOOR_W_C - 0.445, DOOR_W_C + 0.445, F + 2.07)

# All 7 existing windows in logcabinn (all sills at z = 1.45, well above furniture!)
WIN_E = ((-5.08, -3.76, 1.45, 2.85), (5.12, 6.44, 1.45, 2.85))
WIN_W = ((-5.08, -3.76, 1.45, 2.85),)
WIN_S = ((-2.94, -1.50, 1.45, 2.89), (1.54, 2.98, 1.45, 2.89))
WIN_N = ((-2.94, -1.50, 1.45, 2.89), (1.54, 2.98, 1.45, 2.89))


# ---------------------------------------------------------------------------------------------------- fonts & rich textures
# IMPORTANT: scene.py applies a 0.35 lighting floor to vertex colours, so real dark materials (dark wood, cast-iron, brass,
# crow feathers, olive steel) MUST have their true colour baked into their texture and be drawn with colour=(255, 255, 255).
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def make_wood_tex(name, base_rgb, grain_amp=4.5, seed=1):
    n = 128
    y, x = np.mgrid[0:n, 0:n].astype(float)
    rng = np.random.RandomState(seed)
    grain = (np.sin(y * 0.25 + np.sin(x * 0.049 + seed) * 1.2) * grain_amp
             + np.sin(y * 0.9 + seed) * (grain_amp * 0.35)
             + rng.normal(0, 3.0, (n, n)))
    img = np.asarray(base_rgb, float)[None, None, :] + grain[..., None]
    return p.texture(name, Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)), plain=True)


def make_solid_tex(name, base_rgb, noise_amp=5, seed=1):
    n = 64
    rng = np.random.RandomState(seed)
    arr = np.asarray(base_rgb, float)[None, None, :] + rng.normal(0, noise_amp, (n, n, 1))
    return p.texture(name, Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


# 1. Round logs with mossy chinking in the gaps (256x256 seamless; 4 horizontal log courses per tile)
def make_log_moss_tex():
    n = 256
    y, x = np.mgrid[0:n, 0:n].astype(float)
    rng = np.random.RandomState(401)
    courses = 4
    ch = n / courses
    row = (y // ch).astype(int)
    ry = (y % ch) / ch
    cyl = np.sin(np.clip((ry - 0.11) / 0.78, 0, 1) * math.pi)
    shade = 0.44 + 0.64 * (cyl ** 0.72)
    tones = np.array([(138, 94, 58), (122, 82, 50), (146, 100, 62), (116, 78, 48)], float)
    base = tones[row]
    grain = (np.sin(x * 0.098 + row * 1.7 + np.sin(y * 0.35) * 0.4) * 5.0
             + np.sin(y * 1.4 + np.sin(x * 0.049 + row) * 2.2) * 8.0
             + rng.normal(0, 5.5, (n, n)))
    for ky, kx, kr in ((42, 70, 9), (105, 195, 7), (168, 120, 10), (228, 44, 8)):
        d = np.hypot((x - kx) * 0.55, (y - ky))
        grain -= np.clip(1.0 - d / kr, 0, 1) * 34
    img = base * shade[..., None] + grain[..., None]
    moss_band = (ry < 0.125) | (ry > 0.875)
    moss_edge = np.abs(np.minimum(ry, 1.0 - ry) - 0.125) < 0.025
    moss_n = np.sin(x * 0.24 + y * 0.4) * 14 + np.cos(x * 0.12 - y * 0.7) * 12 + rng.normal(0, 11, (n, n))
    patch = (np.sin(x * 0.074 + row * 2.3) + np.cos(x * 0.147 - row * 1.1)) > -0.25
    moss_col = np.where(patch[..., None],
                        np.array((72, 92, 44)) + moss_n[..., None] * np.array((0.6, 0.8, 0.4)),
                        np.array((124, 112, 86)) + moss_n[..., None] * 0.6)
    img = np.where(moss_band[..., None], moss_col, img)
    img = np.where(moss_edge[..., None], img * 0.64, img)
    return p.texture('fc_logs', Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)), plain=True)


# 2. Wide dark-pine floorboards (256x256 seamless)
def make_floor_tex():
    n = 256
    y, x = np.mgrid[0:n, 0:n].astype(float)
    rng = np.random.RandomState(402)
    planks = 6
    pw = n / planks
    col_i = (x // pw).astype(int)
    rx = x % pw
    joint_y = (col_i * 97) % n
    at_seam = (rx < 2) | (rx >= pw - 1) | (np.abs((y - joint_y) % n) < 2)
    tones = np.array([(108, 74, 46), (92, 62, 38), (118, 82, 52), (100, 68, 42), (88, 58, 36), (110, 76, 48)], float)
    grain = (np.sin(x * 0.7 + np.sin(y * 0.06 + col_i) * 2.5) * 7.5
             + np.sin(y * 0.049 + col_i * 1.3) * 5.0
             + rng.normal(0, 4.5, (n, n)))
    img = tones[col_i] + grain[..., None]
    for ci in range(planks):
        jy = (ci * 97 + 8) % n
        for nx_off in (8, pw - 9):
            img = np.where((np.hypot(x - (ci * pw + nx_off), y - jy) < 2.2)[..., None], (30, 26, 22), img)
    img = np.where(at_seam[..., None], img * 0.40, img)
    return p.texture('fc_floor', Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)), plain=True)


# 3. Warm weathered pine ceiling planks (256x256 seamless)
def make_ceil_tex():
    n = 256
    y, x = np.mgrid[0:n, 0:n].astype(float)
    rng = np.random.RandomState(403)
    planks = 8
    ph = n / planks
    row_i = (y // ph).astype(int)
    ry = y % ph
    seam = (ry < 2) | (ry >= ph - 1)
    tones = np.array([(156, 118, 76), (144, 108, 68), (164, 124, 82), (138, 102, 64)] * 2, float)
    grain = np.sin(y * 0.9 + np.sin(x * 0.05 + row_i) * 1.8) * 6.0 + rng.normal(0, 4.0, (n, n))
    img = tones[row_i] + grain[..., None]
    img = np.where(seam[..., None], img * 0.48, img)
    return p.texture('fc_ceil', Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)), plain=True)


# 4. Warm woven mountain rug (256x256, clearly textile)
def make_rug_tex():
    img = Image.new('RGB', (256, 256), (128, 48, 38))
    d = ImageDraw.Draw(img)
    d.rectangle((10, 10, 245, 245), outline=(224, 206, 168), width=8)
    d.rectangle((26, 26, 229, 229), outline=(44, 72, 52), width=10)
    d.rectangle((44, 44, 211, 211), fill=(112, 42, 34), outline=(198, 146, 68), width=4)
    d.polygon([(128, 62), (192, 128), (128, 194), (64, 128)], fill=(44, 72, 52), outline=(228, 212, 176))
    d.polygon([(128, 88), (166, 128), (128, 168), (90, 128)], fill=(192, 142, 64), outline=(228, 212, 176))
    d.polygon([(128, 108), (148, 128), (128, 148), (108, 128)], fill=(128, 48, 38))
    for k in range(36, 224, 24):
        d.line((k, 14, k, 24), fill=(44, 72, 52), width=3)
        d.line((k, 232, k, 242), fill=(44, 72, 52), width=3)
    arr = np.asarray(img, float)
    weave = (np.sin(np.arange(256)[None, :] * 1.6) * 4 + np.sin(np.arange(256)[:, None] * 1.6) * 4)[..., None]
    noise = np.random.RandomState(404).normal(0, 5, (256, 256, 1))
    return p.texture('fc_rug', Image.fromarray(np.clip(arr + weave + noise, 0, 255).astype(np.uint8)), plain=True)


# 5. Slate hearth stone
def make_slate_tex():
    n = 128
    img = Image.new('RGB', (n, n), (54, 56, 60))
    d = ImageDraw.Draw(img)
    rng = np.random.RandomState(405)
    for r in range(4):
        y0 = r * 32
        off = 32 if r % 2 else 0
        for c in range(-1, 3):
            x0 = c * 64 + off
            v = int(58 + rng.randint(-12, 14))
            d.rectangle((x0 + 2, y0 + 2, x0 + 62, y0 + 30), fill=(v, v + 2, v + 5))
    arr = np.asarray(img, float) + rng.normal(0, 4.5, (n, n, 1))
    return p.texture('fc_slate', Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


# 6. Grey wool bunk blanket with charcoal stripes
def make_blanket_tex():
    n = 128
    arr = np.full((n, n, 3), (118, 122, 120), float)
    arr[14:22, :] = (46, 50, 52)
    arr[26:30, :] = (78, 82, 80)
    arr[n - 22:n - 14, :] = (46, 50, 52)
    arr[n - 30:n - 26, :] = (78, 82, 80)
    weave = (np.sin(np.arange(n)[None, :] * 2.0) * 5 + np.sin(np.arange(n)[:, None] * 2.0) * 5)[..., None]
    arr += weave + np.random.RandomState(406).normal(0, 4, (n, n, 1))
    return p.texture('fc_blanket', Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


# 7. Rawhide webbing for snowshoes
def make_snowshoe_tex():
    n = 128
    img = Image.new('RGB', (n, n), (124, 88, 52))
    d = ImageDraw.Draw(img)
    for k in range(-n, n * 2, 14):
        d.line((k, 0, k + n, n), fill=(208, 174, 118), width=3)
        d.line((k + n, 0, k, n), fill=(192, 158, 102), width=3)
    d.rectangle((0, 0, n - 1, n - 1), outline=(74, 48, 26), width=6)
    return p.texture('fc_snowshoe', img, plain=True)


# 8. Open Weather Log Book (two lined pages)
def make_weatherlog_tex():
    w, h = 512, 256
    img = Image.new('RGB', (w, h), (236, 226, 200))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, w - 1, h - 1), outline=(64, 46, 30), width=8)
    for k in range(248, 265):
        shade = int(168 + abs(k - 256) * 7)
        d.line((k, 8, k, h - 9), fill=(shade, shade - 8, shade - 22))
    for ly in range(56, h - 20, 22):
        d.line((20, ly, 240, ly), fill=(176, 186, 198), width=1)
        d.line((272, ly, 492, ly), fill=(176, 186, 198), width=1)
    d.text((130, 30), 'WEATHER LOG - AUG 1992', font=font(16, 'georgiab'), fill=(48, 42, 36), anchor='mm')
    for i, line in enumerate((
        '12  58F  NW12  Sea fog',
        '13  61F  W 08  Clear sky',
        '14  54F  SW18  Light rain',
        '15  52F  NW22  Ridge gusts',
        '16  56F  W 10  Low cloud',
        '17  59F  NW14  Sunny/cool',
        '18  51F  SW20  Squall 4pm',
        '19  55F  W 11  Overcast',
    )):
        d.text((24, 52 + i * 22), line, font=font(14, 'arial'), fill=(36, 44, 72), anchor='lm')
    d.text((382, 30), 'STATION NOTES', font=font(16, 'georgiab'), fill=(48, 42, 36), anchor='mm')
    for i, line in enumerate((
        'Baro: 29.88 inHg falling',
        'Firewood: 1/2 cord left',
        'Radio CH 4 static @ 0300',
        'Trail 2 muddy past creek',
        '2 hikers warmed up 15:20',
        'Crow stole brass key',
        '  again (left by perch)',
        'Restock lanterns Tue.',
    )):
        d.text((276, 52 + i * 22), line, font=font(14, 'arial'), fill=(42, 38, 34), anchor='lm')
    return p.texture('fc_wlog', img)


# 9. Wall Ranger Notice & Weather Board
def make_board_tex():
    w, h = 512, 256
    img = Image.new('RGB', (w, h), (36, 54, 42))
    d = ImageDraw.Draw(img)
    d.rectangle((6, 6, w - 7, h - 7), outline=(92, 62, 36), width=8)
    d.rectangle((16, 16, w - 17, h - 17), outline=(196, 184, 148), width=2)
    d.text((256, 42), 'WHETSTONE RANGER STATION #4', font=font(23, 'georgiab'), fill=(238, 224, 176), anchor='mm')
    d.line((40, 62, 472, 62), fill=(214, 196, 142), width=2)
    for i, (k, v, col) in enumerate((
        ('RADIO CH 1:', 'Dispatch (Angel Pine)', (236, 232, 214)),
        ('RADIO CH 4:', 'Coast Road Watch', (236, 232, 214)),
        ('RADIO CH 7:', 'Mountain Rescue', (242, 196, 118)),
        ('ADVISORY:', 'Dense fog above 800 ft', (238, 168, 124)),
        ('NOTICE:', 'Hikers welcome - shut door', (214, 228, 206)),
    )):
        y = 88 + i * 28
        d.text((48, y), k, font=font(18, 'arialbd'), fill=(224, 198, 128), anchor='lm')
        d.text((196, y), v, font=font(18, 'arial'), fill=col, anchor='lm')
    d.text((256, 226), 'Stove hot  -  Sign the weather log before you go', font=font(14, 'arial'), fill=(192, 210, 192), anchor='mm')
    return p.texture('fc_board', img)


# 10. VHF forestry radio transceiver faceplate
def make_radio_tex():
    w, h = 256, 128
    img = Image.new('RGB', (w, h), (54, 62, 50))
    d = ImageDraw.Draw(img)
    d.rectangle((4, 4, w - 5, h - 5), outline=(34, 38, 30), width=4)
    d.rectangle((18, 18, 138, 56), fill=(16, 28, 20), outline=(92, 102, 86), width=2)
    d.text((78, 37), '168.425', font=font(24, 'arialbd'), fill=(128, 236, 138), anchor='mm')
    for sy in range(20, 106, 9):
        d.rectangle((158, sy, 234, sy + 4), fill=(24, 28, 22))
    d.rectangle((18, 68, 72, 102), fill=(222, 214, 184), outline=(44, 46, 40), width=2)
    d.arc((24, 76, 66, 120), 200, 340, fill=(44, 44, 40), width=2)
    d.line((45, 98, 58, 76), fill=(176, 42, 34), width=2)
    d.ellipse((86, 70, 114, 98), fill=(32, 34, 30), outline=(146, 152, 140), width=2)
    d.ellipse((122, 74, 144, 96), fill=(32, 34, 30), outline=(146, 152, 140), width=2)
    d.text((100, 110), 'TUNE', font=font(10, 'arialbd'), fill=(208, 206, 192), anchor='mm')
    d.text((133, 110), 'SQL', font=font(10, 'arialbd'), fill=(208, 206, 192), anchor='mm')
    return p.texture('fc_radio', img)


# 11. Exterior weathered wooden signboard
def make_ext_sign_tex():
    w, h = 512, 128
    img = Image.new('RGB', (w, h), (54, 38, 24))
    arr = np.asarray(img, float) + np.random.RandomState(407).normal(0, 6, (h, w, 1))
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.rectangle((6, 6, w - 7, h - 7), outline=(218, 198, 152), width=4)
    d.text((256, 46), 'RANGER STATION 4', font=font(34, 'georgiab'), fill=(238, 224, 186), anchor='mm')
    d.text((256, 92), 'WHETSTONE COAST  -  HIKERS WELCOME', font=font(18, 'arialbd'), fill=(208, 192, 148), anchor='mm')
    return p.texture('fc_extsign', img)


# 12. August 1992 forestry calendar
def make_calendar_tex():
    img = Image.new('RGB', (256, 256), (236, 230, 212))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 255, 72), fill=(48, 70, 48))
    d.text((128, 28), 'MOUNT CHILIAD', font=font(22, 'georgiab'), fill=(238, 228, 196), anchor='mm')
    d.text((128, 54), 'AUGUST 1992', font=font(16, 'arialbd'), fill=(218, 196, 126), anchor='mm')
    for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
        d.text((22 + i * 35, 90), ch, font=font(15, 'arialbd'), fill=(148, 58, 44) if i == 0 else (48, 70, 48), anchor='mm')
    d.line((10, 104, 246, 104), fill=(176, 170, 154), width=2)
    day = 1
    for r in range(6):
        for c in range(7):
            if r == 0 and c < 6:
                continue
            if day > 31:
                break
            x, y = 22 + c * 35, 122 + r * 22
            if day == 19:
                d.ellipse((x - 11, y - 9, x + 11, y + 9), outline=(156, 52, 40), width=2)
            d.text((x, y), str(day), font=font(14, 'arialbd'), fill=(42, 36, 30), anchor='mm')
            day += 1
    d.rectangle((2, 2, 253, 253), outline=(72, 52, 32), width=4)
    return p.texture('fc_cal', img)


# 13. Yellowed folded newspaper under the crow's perch
def make_news_tex():
    img = Image.new('RGB', (128, 128), (218, 210, 186))
    d = ImageDraw.Draw(img)
    d.rectangle((6, 6, 121, 22), fill=(52, 50, 46))
    d.text((64, 14), 'WHETSTONE POST', font=font(10, 'georgiab'), fill=(224, 216, 194), anchor='mm')
    for col in (0, 1):
        x0 = 8 + col * 60
        for ly in range(30, 118, 8):
            d.line((x0, ly, x0 + 50, ly), fill=(96, 92, 82), width=2)
    d.line((64, 26, 64, 120), fill=(130, 122, 106), width=1)
    return p.texture('fc_news', img)


# 14. Coir doormat
def make_mat_tex():
    img = Image.new('RGB', (64, 64), (102, 76, 48))
    d = ImageDraw.Draw(img)
    for i in range(0, 64, 6):
        d.line((0, i, 63, i), fill=(72, 52, 32), width=2)
    d.rectangle((2, 2, 61, 61), outline=(54, 38, 24), width=3)
    return p.texture('fc_mat', img, plain=True)


# 15. True rich material textures (rendered with colour=(255,255,255) so NO 0.35 grey wash!)
LOGS_T = make_log_moss_tex()
FLOOR_T = make_floor_tex()
CEIL_T = make_ceil_tex()
RUG_T = make_rug_tex()
SLATE_T = make_slate_tex()
BLANKET_T = make_blanket_tex()
SHOE_T = make_snowshoe_tex()
WLOG_T = make_weatherlog_tex()
BOARD_T = make_board_tex()
RADIO_T = make_radio_tex()
EXTSIGN_T = make_ext_sign_tex()
CAL_T = make_calendar_tex()
NEWS_T = make_news_tex()
MAT_T = make_mat_tex()

DARK_T = make_wood_tex('fc_tdark', (68, 44, 26), grain_amp=8, seed=11)
MID_T = make_wood_tex('fc_tmid', (126, 86, 52), grain_amp=10, seed=12)
BIRCH_T = make_wood_tex('fc_birch', (168, 128, 84), grain_amp=11, seed=13)
IRON_T = make_solid_tex('fc_iron', (36, 38, 42), noise_amp=6, seed=14)
IRON_HI_T = make_solid_tex('fc_ironhi', (62, 66, 70), noise_amp=6, seed=15)
BRASS_T = make_solid_tex('fc_brass', (198, 158, 72), noise_amp=5, seed=16)
OLIVE_T = make_solid_tex('fc_olive', (68, 82, 56), noise_amp=5, seed=17)
FOREST_T = make_solid_tex('fc_forest', (42, 72, 46), noise_amp=5, seed=18)
RUST_T = make_solid_tex('fc_rust', (148, 52, 38), noise_amp=5, seed=19)
BLUE_T = make_solid_tex('fc_blue', (48, 82, 118), noise_amp=5, seed=20)
CREAM_T = make_solid_tex('fc_cream', (224, 214, 192), noise_amp=4, seed=21)
CROW_T = make_solid_tex('fc_crow', (22, 22, 28), noise_amp=4, seed=22)
GOLD_T = make_solid_tex('fc_gold', (252, 206, 108), noise_amp=4, seed=23)
YELLOW_T = make_solid_tex('fc_yel', (218, 178, 42), noise_amp=5, seed=24)
STEEL = sets.STEEL

# Real map of Mount Chiliad & Whetstone Coast (with our cabin near -2814, -1523!)
MAP_LOW, MAP_HIGH, MAP_SZ = (-3000, -2600), (-1900, -1200), (512, 512)
MAP_T = p.texture('fc_map', pictures.state_map(MAP_LOW, MAP_HIGH, MAP_SZ))

# Real scenic photo of Mount Chiliad from the cabin coast side for the bunk room!
PHOTO_T = p.texture('fc_photo', pictures.photo(local(18.0, -28.0, 4.0), local(180.0, -220.0, 60.0), (256, 256), radius=350, fov=56, old=False))

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'cabin shell', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def log_wall(axis, at, a0, a1, facing, holes=(), z_low=F, z_high=H):
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = z_low
        for g0, g1 in gaps + [(z_high, z_high)]:
            z1 = min(g0, z_high)
            if z1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, LOGS_T, (255, 255, 255), tile=1.15)
            z = max(z, g1)


def solid_wall(axis, at, a0, a1, out, holes=(), z_low=F, z_high=H, thick=0.06):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = z_low
        for g0, g1 in gaps + [(z_high, z_high)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + thick * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


# Floor (extended through both door reveals to meet exterior decks cleanly)
flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 1.35)
flat(X1, DOOR_E_RAW[0], EAST_OUT + 0.02, DOOR_E_RAW[1], F, True, FLOOR_T, 1.35)
flat(WEST_OUT - 0.02, DOOR_W_RAW[0], X0, DOOR_W_RAW[1], F, True, FLOOR_T, 1.35)
m.solid((X0 - 0.05, Y0 - 0.05, 0.04), (X1 + 0.05, Y1 + 0.05, F))
# Solid doorway floor thresholds reaching all the way to outer deck edges
m.solid((WEST_OUT - 0.04, DOOR_W_RAW[0], 0.04), (X0 + 0.02, DOOR_W_RAW[1], F))
m.solid((X1 - 0.02, DOOR_E_RAW[0], 0.04), (EAST_OUT + 0.04, DOOR_E_RAW[1], F))

# Ceiling (lighter weathered pine planks + heavy dark walnut cross-beams)
flat(X0, Y0, X1, Y1, H, False, CEIL_T, 1.6, light=1.08)
for by in (-5.2, -3.2, -1.2, 0.8, 2.90, 5.0, 7.1):
    m.box((X0, by - 0.11, H - 0.22), (X1, by + 0.11, H), DARK_T, skip='Z', tile=1.2)
    for cx in (X0, X1 - 0.18):
        m.box((cx, by - 0.10, H - 0.34), (cx + 0.18, by + 0.10, H - 0.22), DARK_T, tile=1.0)

east_holes = [(DOOR_E[0], DOOR_E[1], F, DOOR_E[2])] + list(WIN_E)
west_holes = [(DOOR_W[0], DOOR_W[1], F, DOOR_W[2])] + list(WIN_W)
south_holes = list(WIN_S)
north_holes = list(WIN_N)

log_wall(0, X1, Y0, Y1, -1, east_holes)
log_wall(0, X0, Y0, Y1, 1, west_holes)
log_wall(1, Y0, X0, X1, 1, south_holes)
log_wall(1, Y1, X0, X1, -1, north_holes)

solid_wall(0, X1, Y0, Y1, 1, east_holes)
solid_wall(0, X0, Y0, Y1, -1, west_holes)
solid_wall(1, Y0, X0, X1, -1, south_holes)
solid_wall(1, Y1, X0, X1, 1, north_holes)

# Partition wall separating Warming Room from Bunk & Mudroom (open 1.64 m timber archway!)
py0, py1 = PART_Y - PART_T / 2, PART_Y + PART_T / 2
log_wall(1, py0, X0, X1, -1, [(ARCH_X0, ARCH_X1, F, ARCH_TOP)])
log_wall(1, py1, X0, X1, 1, [(ARCH_X0, ARCH_X1, F, ARCH_TOP)])
m.box((ARCH_X0 - 0.09, py0 - 0.02, F), (ARCH_X0, py1 + 0.02, ARCH_TOP + 0.08), DARK_T)
m.box((ARCH_X1, py0 - 0.02, F), (ARCH_X1 + 0.09, py1 + 0.02, ARCH_TOP + 0.08), DARK_T)
m.box((ARCH_X0 - 0.09, py0 - 0.02, ARCH_TOP), (ARCH_X1 + 0.09, py1 + 0.02, ARCH_TOP + 0.14), DARK_T)
m.solid((X0, py0, F), (ARCH_X0, py1, H))
m.solid((ARCH_X1, py0, F), (X1, py1, H))
m.solid((ARCH_X0, py0, ARCH_TOP), (ARCH_X1, py1, H))

# Vertical corner log posts (no top cap so floors.py doesn't mistake posts at z=H for a floor!)
for cx, cy in ((X0, Y0), (X1, Y0), (X0, Y1), (X1, Y1)):
    m.rod((cx, cy, F), (cx, cy, H), 0.16, DARK_T, sides=8, caps=False)

# Woven mountain rugs (clearly textile)
m.face([(-1.75, -2.55, F + 0.008), (1.75, -2.55, F + 0.008), (1.75, -0.35, F + 0.008), (-1.75, -0.35, F + 0.008)],
       (0, 0, 1), RUG_T, fit=True)
m.face([(2.15, 6.65, F + 0.008), (3.40, 6.65, F + 0.008), (3.40, 8.75, F + 0.008), (2.15, 8.75, F + 0.008)],
       (0, 0, 1), RUG_T, fit=True)

# Coir doormats inside East and West doors
m.face([(X1 - 0.92, DOOR_E_C - 0.56, F + 0.008), (X1 - 0.04, DOOR_E_C - 0.56, F + 0.008),
        (X1 - 0.04, DOOR_E_C + 0.56, F + 0.008), (X1 - 0.92, DOOR_E_C + 0.56, F + 0.008)],
       (0, 0, 1), MAT_T, fit=True)
m.face([(X0 + 0.04, DOOR_W_C - 0.52, F + 0.008), (X0 + 0.88, DOOR_W_C - 0.52, F + 0.008),
        (X0 + 0.88, DOOR_W_C + 0.52, F + 0.008), (X0 + 0.04, DOOR_W_C + 0.52, F + 0.008)],
       (0, 0, 1), MAT_T, fit=True)

m.make()

# ---------------------------------------------------------------------------------------------------- windows & door frames
sets.glass(p)
frames = sets.Set(p, 'window and door frames', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'window glass', (0, 0, 0), 270, 0)


def build_window(axis, a0, a1, z0, z1, inner, outer, inward_sign):
    mid = (inner + outer) / 2
    d_min, d_max = sorted((inner, outer))
    fm, gm = frames.mesh, glass.mesh

    def wbox(u0, u1, w0, w1, b0, b1, tex=DARK_T):
        low, high = [0, 0, b0], [0, 0, b1]
        low[axis], high[axis] = w0, w1
        low[1 - axis], high[1 - axis] = u0, u1
        fm.box(low, high, tex, tile=1.0)

    # Full-depth timber lining (extended 2 cm outside to cover jagged log ends)
    wbox(a0, a1, d_min - 0.01, d_max + 0.01, z0, z0 + 0.05)
    wbox(a0, a1, d_min - 0.01, d_max + 0.01, z1 - 0.05, z1)
    wbox(a0, a0 + 0.05, d_min - 0.01, d_max + 0.01, z0, z1)
    wbox(a1 - 0.05, a1, d_min - 0.01, d_max + 0.01, z0, z1)
    # Interior casing & sturdy sill ledge
    c0, c1 = sorted((inner, inner + inward_sign * 0.035))
    wbox(a0 - 0.06, a1 + 0.06, c0, c1, z1 - 0.02, z1 + 0.07)
    wbox(a0 - 0.06, a0 + 0.02, c0, c1, z0, z1 + 0.02)
    wbox(a1 - 0.02, a1 + 0.06, c0, c1, z0, z1 + 0.02)
    s0, s1 = sorted((inner, inner + inward_sign * 0.11))
    wbox(a0 - 0.08, a1 + 0.08, s0, s1, z0 - 0.03, z0 + 0.03, MID_T)
    # Outer trim casing (clean dark wood frame hiding rough log edges outside)
    o0, o1 = sorted((outer, outer - inward_sign * 0.03))
    wbox(a0 - 0.05, a1 + 0.05, o0, o1, z1 - 0.02, z1 + 0.06)
    wbox(a0 - 0.05, a1 + 0.05, o0, o1, z0 - 0.05, z0 + 0.02)
    wbox(a0 - 0.05, a0 + 0.03, o0, o1, z0, z1)
    wbox(a1 - 0.03, a1 + 0.05, o0, o1, z0, z1)
    # 4-pane sash mullions
    um, zm = (a0 + a1) / 2, (z0 + z1) / 2
    wbox(um - 0.022, um + 0.022, mid - 0.025, mid + 0.025, z0 + 0.05, z1 - 0.05, MID_T)
    wbox(a0 + 0.05, a1 - 0.05, mid - 0.025, mid + 0.025, zm - 0.022, zm + 0.022, MID_T)
    # Clear glass pane
    pt = lambda u, z: (mid, u, z) if axis == 0 else (u, mid, z)
    norm = (inward_sign, 0, 0) if axis == 0 else (0, inward_sign, 0)
    gm.face([pt(a0 + 0.05, z0 + 0.05), pt(a1 - 0.05, z0 + 0.05), pt(a1 - 0.05, z1 - 0.05), pt(a0 + 0.05, z1 - 0.05)],
            norm, 'a51_glass', (214, 224, 228), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = mid - 0.02, mid + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    gm.solid(low, high)


for a0, a1, z0, z1 in WIN_E:
    build_window(0, a0, a1, z0, z1, X1, EAST_OUT, -1)
for a0, a1, z0, z1 in WIN_W:
    build_window(0, a0, a1, z0, z1, X0, WEST_OUT, 1)
for a0, a1, z0, z1 in WIN_S:
    build_window(1, a0, a1, z0, z1, Y0, SOUTH_OUT, 1)
for a0, a1, z0, z1 in WIN_N:
    build_window(1, a0, a1, z0, z1, Y1, NORTH_OUT, -1)

# East door thick timber jamb & transom infill
fm = frames.mesh
fm.box((X1 + 0.01, DOOR_E_RAW[0] - 0.01, 0.04), (EAST_OUT - 0.01, DOOR_E[0], DOOR_E_RAW[2] + 0.01), DARK_T, solid=True)
fm.box((X1 + 0.01, DOOR_E[1], 0.04), (EAST_OUT - 0.01, DOOR_E_RAW[1] + 0.01, DOOR_E_RAW[2] + 0.01), DARK_T, solid=True)
fm.box((X1 + 0.01, DOOR_E[0], DOOR_E[2]), (EAST_OUT - 0.01, DOOR_E[1], DOOR_E_RAW[2] + 0.01), DARK_T, solid=True)
fm.box((X1 - 0.03, DOOR_E[0] - 0.08, F), (X1, DOOR_E[0], DOOR_E[2] + 0.08), DARK_T)
fm.box((X1 - 0.03, DOOR_E[1], F), (X1, DOOR_E[1] + 0.08, DOOR_E[2] + 0.08), DARK_T)
fm.box((X1 - 0.03, DOOR_E[0] - 0.08, DOOR_E[2]), (X1, DOOR_E[1] + 0.08, DOOR_E[2] + 0.08), DARK_T)

# West door timber jamb & transom infill (kept well inside logcabinn wall x = WEST_OUT..X0)
fm.box((WEST_OUT + 0.02, DOOR_W_RAW[0] + 0.01, 0.04), (X0 - 0.01, DOOR_W[0], DOOR_W_RAW[2]), DARK_T, solid=True)
fm.box((WEST_OUT + 0.02, DOOR_W[1], 0.04), (X0 - 0.01, DOOR_W_RAW[1] - 0.01, DOOR_W_RAW[2]), DARK_T, solid=True)
fm.box((WEST_OUT + 0.02, DOOR_W[0], DOOR_W[2]), (X0 - 0.01, DOOR_W[1], DOOR_W_RAW[2]), DARK_T, solid=True)
fm.box((X0, DOOR_W[0] - 0.08, F), (X0 + 0.03, DOOR_W[0], DOOR_W[2] + 0.08), DARK_T)
fm.box((X0, DOOR_W[1], F), (X0 + 0.03, DOOR_W[1] + 0.08, DOOR_W[2] + 0.08), DARK_T)
fm.box((X0, DOOR_W[0] - 0.08, DOOR_W[2]), (X0 + 0.03, DOOR_W[1] + 0.08, DOOR_W[2] + 0.08), DARK_T)

frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging cabin doors! Hinged cleanly in the center of the thick walls so both sides swing freely 90 deg.
east_door = p.door('barn', (4.96, DOOR_E_C - 0.60, F), 90)
west_door = p.door('dark', (-4.94, DOOR_W_C - 0.475, F), 90)

# Exterior weathered wooden signboard mounted cleanly BELOW the porch roof overhang & proud of logcabinnlogs (max x=5.414)!
_sw, _sh, _sd = 1.60, 0.36, 0.03
_sz0 = 2.18
_sx_back, _sx_front = 0.0, 0.23 + _sd   # anchored from EAST_OUT (5.219) right past logs (5.414) to 5.479!
_sv = np.array([
    [_sx_front, -_sw / 2, _sz0], [_sx_front, _sw / 2, _sz0], [_sx_front, _sw / 2, _sz0 + _sh], [_sx_front, -_sw / 2, _sz0 + _sh],
    [_sx_back, -_sw / 2, _sz0], [_sx_back, _sw / 2, _sz0], [_sx_back, _sw / 2, _sz0 + _sh], [_sx_back, -_sw / 2, _sz0 + _sh],
], float)
_st = np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 7], [0, 7, 3], [1, 2, 6], [1, 6, 5], [3, 7, 6], [3, 6, 2], [0, 1, 5], [0, 5, 4]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [1, 1], [0, 1], [0, 0], [1, 0]], float)
_sn = np.array([[1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0]], float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('fc_extsign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(DARK_T, (255, 255, 255, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (EAST_OUT, DOOR_E_C, F))

# Cut Rockstar's solid invisible collision wall across the West doorway (tris 135, 137, 187 at x=-5.20, z=0.01..1.45),
# starting at z=0.10 so logcabinn's +0.08 floor slab stays intact!
solid = cut.collision(B.collision, (-5.32, DOOR_W_RAW[0] + 0.02, 0.10), (-4.58, DOOR_W_RAW[1] - 0.02, 2.86), **p.in_building(B))
p.change_building(B.parts, solid)
B = p.building


# ---------------------------------------------------------------------------------------------------- small prop helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0):
    s = sets.Set(p, 'prop %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def oil_lantern(mesh, cx, cy, z, scale=1.0):
    s = scale
    mesh.rod((cx, cy, z), (cx, cy, z + 0.065 * s), 0.068 * s, BRASS_T, sides=8, end_radius=0.055 * s)
    mesh.rod((cx, cy, z + 0.065 * s), (cx, cy, z + 0.195 * s), 0.046 * s, GOLD_T, sides=8, end_radius=0.040 * s)
    mesh.rod((cx, cy, z + 0.195 * s), (cx, cy, z + 0.245 * s), 0.060 * s, IRON_HI_T, sides=8, end_radius=0.032 * s)
    mesh.rod((cx, cy, z + 0.245 * s), (cx, cy, z + 0.285 * s), 0.024 * s, BRASS_T, sides=6)


def tin_mug(mesh, cx, cy, z, tex=BLUE_T):
    mesh.vessel((cx, cy, z), 0.095, 0.042, 0.005, 0.065, (255, 255, 255), (54, 34, 20), texture=tex)
    mesh.box((cx + 0.040, cy - 0.006, z + 0.022), (cx + 0.062, cy + 0.006, z + 0.072), tex)


def snowshoe(mesh, cx, cy, z, facing_deg=0, tilt_deg=0):
    w, h = 0.145, 0.44
    pts_2d = [(math.sin(k / 9.0 * math.pi) * w, (0.5 - 0.5 * math.cos(k / 9.0 * math.pi)) * h * 0.85) for k in range(10)]
    pts_2d += [(0.055, -0.06), (0.015, -0.34), (-0.015, -0.34), (-0.055, -0.06)]
    pts_2d += [(-math.sin(k / 9.0 * math.pi) * w, (0.5 - 0.5 * math.cos(k / 9.0 * math.pi)) * h * 0.85) for k in range(9, 0, -1)]
    ca, sa = math.cos(math.radians(facing_deg)), math.sin(math.radians(facing_deg))
    ct, st = math.cos(math.radians(tilt_deg)), math.sin(math.radians(tilt_deg))
    def xform(u, v_z, d=0.0):
        tu, tv = u * ct - v_z * st, u * st + v_z * ct
        return (cx + tu * ca - d * sa, cy + tu * sa + d * ca, z + tv)
    for i in range(len(pts_2d)):
        p1, p2 = pts_2d[i], pts_2d[(i + 1) % len(pts_2d)]
        mesh.rod(xform(p1[0], p1[1], 0), xform(p2[0], p2[1], 0), 0.014, MID_T, sides=5, caps=False)
    ring = [xform(u * 0.9, v * 0.9, 0.002) for u, v in ((0, -0.10), (0.12, 0.08), (0.11, 0.28), (0, 0.36), (-0.11, 0.28), (-0.12, 0.08))]
    mesh.face(ring, (-sa, ca, 0), SHOE_T, fit=True)
    mesh.face(ring[::-1], (sa, -ca, 0), SHOE_T, fit=True)
    mesh.rod(xform(-0.135, 0.22, 0.01), xform(0.135, 0.22, 0.01), 0.011, DARK_T, sides=4)
    mesh.rod(xform(-0.11, -0.02, 0.01), xform(0.11, -0.02, 0.01), 0.011, DARK_T, sides=4)
    p1, p2 = xform(-0.055, 0.08, 0.008), xform(0.055, 0.16, 0.036)
    mesh.box([min(a, b) for a, b in zip(p1, p2)], [max(a, b) for a, b in zip(p1, p2)], DARK_T)


# ---------------------------------------------------------------------------------------------------- 1. IRON STOVE & HEARTH
STOVE_X, STOVE_Y = 0.20, -3.55
stove = sets.Set(p, 'iron stove', (STOVE_X, STOVE_Y, F), 270, 10)
sm = stove.mesh
# Raised slate hearth pad with dark walnut curb
sm.box((-0.95, -0.85, 0.0), (0.95, 0.85, 0.055), SLATE_T, tile=0.7)
for x0, y0, x1, y1 in ((-0.97, -0.87, 0.97, -0.85), (-0.97, 0.85, 0.97, 0.87),
                       (-0.97, -0.87, -0.95, 0.87), (0.95, -0.87, 0.97, 0.87)):
    sm.box((x0, y0, 0.0), (x1, y1, 0.06), DARK_T)

HZ = 0.055
for lx, ly in ((-0.36, -0.26), (0.36, -0.26), (-0.36, 0.26), (0.36, 0.26)):
    sm.rod((lx * 1.12, ly * 1.12, HZ), (lx, ly, HZ + 0.20), 0.034, IRON_T, sides=6)
sm.box((-0.44, 0.28, HZ + 0.18), (0.44, 0.44, HZ + 0.22), IRON_HI_T)
sm.box((-0.40, -0.32, HZ + 0.20), (0.40, 0.30, HZ + 0.78), IRON_T)
sm.box((-0.26, 0.28, HZ + 0.29), (0.26, 0.315, HZ + 0.62), IRON_T)
# Glowing embers inside firebox
for ex, er, col in ((-0.12, 0.075, (238, 108, 28)), (0.04, 0.085, (255, 166, 48)), (0.16, 0.065, (220, 86, 22))):
    sm.box((ex - er, 0.305, HZ + 0.31), (ex + er, 0.322, HZ + 0.44), GOLD_T, col, light=1.55)
for bx0, bx1, bz0, bz1 in ((-0.28, -0.24, HZ + 0.28, HZ + 0.64), (0.24, 0.28, HZ + 0.28, HZ + 0.64),
                           (-0.28, 0.28, HZ + 0.60, HZ + 0.64), (-0.28, 0.28, HZ + 0.28, HZ + 0.32)):
    sm.box((bx0, 0.315, bz0), (bx1, 0.34, bz1), IRON_HI_T)
sm.rod((0.0, 0.325, HZ + 0.36), (0.0, 0.348, HZ + 0.36), 0.032, BRASS_T, sides=8)
TOP = HZ + 0.82
sm.box((-0.44, -0.36, HZ + 0.78), (0.44, 0.34, TOP), IRON_HI_T)
for rx in (-0.20, 0.20):
    sm.rod((rx, 0.06, TOP), (rx, 0.06, TOP + 0.008), 0.115, IRON_T, sides=12)
# Black sheet-iron stovepipe rising straight up to ceiling collar (caps=False on collar!)
sm.rod((0.0, -0.18, TOP), (0.0, -0.18, H - F), 0.088, IRON_T, sides=10, caps=False)
sm.rod((0.0, -0.18, H - F - 0.06), (0.0, -0.18, H - F), 0.185, IRON_HI_T, sides=12, caps=False)
# Cast-iron whistling kettle on left ring
KX, KY = -0.20, 0.06
sm.rod((KX, KY, TOP + 0.008), (KX, KY, TOP + 0.13), 0.105, IRON_T, sides=10, end_radius=0.072)
sm.rod((KX, KY, TOP + 0.13), (KX, KY, TOP + 0.148), 0.045, IRON_HI_T, sides=8)
sm.rod((KX, KY, TOP + 0.148), (KX, KY, TOP + 0.175), 0.016, BRASS_T, sides=6)
sm.rod((KX - 0.075, KY, TOP + 0.07), (KX - 0.16, KY + 0.02, TOP + 0.155), 0.016, IRON_T, sides=6, end_radius=0.010)
sm.rod((KX, KY - 0.065, TOP + 0.11), (KX, KY - 0.04, TOP + 0.22), 0.008, IRON_HI_T, sides=4)
sm.rod((KX, KY - 0.04, TOP + 0.22), (KX, KY + 0.04, TOP + 0.22), 0.012, DARK_T, sides=5)
sm.rod((KX, KY + 0.04, TOP + 0.22), (KX, KY + 0.065, TOP + 0.11), 0.008, IRON_HI_T, sides=4)
# Speckled cobalt-blue enamel coffee pot on right ring
PX, PY = 0.20, 0.06
sm.rod((PX, PY, TOP + 0.008), (PX, PY, TOP + 0.18), 0.072, BLUE_T, sides=10, end_radius=0.056)
sm.rod((PX, PY, TOP + 0.18), (PX, PY, TOP + 0.205), 0.014, STEEL, (204, 208, 212), sides=6)
sm.box((PX + 0.058, PY - 0.008, TOP + 0.06), (PX + 0.095, PY + 0.008, TOP + 0.155), IRON_HI_T)
# Stacked split firewood rack (rich birch/pine logs on black iron rack)
for lx in (0.52, 0.88):
    sm.box((lx - 0.02, -0.58, HZ), (lx + 0.02, -0.54, HZ + 0.62), IRON_T)
    sm.box((lx - 0.02, -0.14, HZ), (lx + 0.02, -0.10, HZ + 0.62), IRON_T)
for lz, off in ((0.14, 0.0), (0.25, 0.03), (0.36, -0.02), (0.47, 0.02)):
    for ly in (-0.48, -0.36, -0.24):
        sm.rod((0.50, ly + off, HZ + lz), (0.90, ly + off, HZ + lz), 0.055, BIRCH_T, sides=7)
# Coal bucket & poker
sm.rod((-0.72, -0.32, HZ), (-0.72, -0.32, HZ + 0.28), 0.115, IRON_T, sides=10, end_radius=0.135)
sm.rod((-0.56, -0.44, HZ), (-0.56, -0.44, HZ + 0.66), 0.010, IRON_HI_T, sides=5)

sm.solid((-0.46, -0.38, 0), (0.46, 0.44, TOP + 0.18))
sm.solid((0.48, -0.60, 0), (0.92, -0.08, HZ + 0.64))
stove.occupies((-0.95, -0.85, 0), (0.95, 0.85, 2.0))
sm.make()

# Rocking chair positioned slightly east-north of stove so central rug walkway stays wide open!
ROCKER_AT = (1.30, -2.05)
prop(2096, *ROCKER_AT, 232)   # front (-y) turned SW straight toward iron stove at (0.20, -3.55)!

# ---------------------------------------------------------------------------------------------------- 2. RADIO DESK, MAP & PINS, WEATHER LOG, BINOCULARS
DESK_X, DESK_Y = X0 + 0.44, -0.60
desk = sets.Set(p, 'radio desk', (DESK_X, DESK_Y, F), 0, 20)
dm = desk.mesh
dm.box((-0.95, -0.39, 0.70), (0.95, 0.39, 0.75), MID_T, tile=1.0)
dm.box((-0.92, -0.35, 0.0), (-0.42, 0.36, 0.70), DARK_T)
dm.box((0.42, -0.35, 0.0), (0.92, 0.36, 0.70), DARK_T)
for dx in (-0.67, 0.67):
    for dz in (0.18, 0.38, 0.56):
        dm.box((dx - 0.19, -0.365, dz - 0.07), (dx + 0.19, -0.35, dz + 0.07), MID_T)
        dm.box((dx - 0.05, -0.385, dz - 0.012), (dx + 0.05, -0.365, dz + 0.012), BRASS_T)
dm.box((-0.42, 0.28, 0.15), (0.42, 0.34, 0.70), DARK_T)

DZ = 0.75
# VHF Radio Transceiver Set
dm.box((0.28, -0.10, DZ), (0.76, 0.28, DZ + 0.22), OLIVE_T,
       faces={'y': dict(texture=RADIO_T, colour=(255, 255, 255), fit=True)})
dm.box((0.26, -0.12, DZ + 0.22), (0.78, 0.30, DZ + 0.24), IRON_HI_T)
dm.box((0.56, 0.02, DZ + 0.24), (0.74, 0.24, DZ + 0.33), IRON_T)
dm.rod((0.68, 0.24, DZ + 0.24), (0.68, 0.24, DZ + 1.18), 0.008, STEEL, (196, 200, 204), sides=5)
dm.box((0.18, -0.26, DZ), (0.24, -0.06, DZ + 0.045), IRON_T)
dm.rod((0.21, -0.06, DZ + 0.02), (0.30, -0.06, DZ + 0.08), 0.012, IRON_T, sides=4)

# Open Weather Log Book & brass pen
dm.box((-0.26, -0.24, DZ), (0.14, 0.02, DZ + 0.018), DARK_T)
dm.face([(-0.25, -0.23, DZ + 0.020), (0.13, -0.23, DZ + 0.020), (0.13, 0.01, DZ + 0.020), (-0.25, 0.01, DZ + 0.020)],
        (0, 0, 1), WLOG_T, fit=True)
dm.rod((-0.02, -0.18, DZ + 0.025), (0.11, -0.06, DZ + 0.025), 0.006, BRASS_T, sides=5)

# Black rubber-armored Binoculars
BX, BY = -0.46, -0.18
dm.rod((BX - 0.036, BY - 0.075, DZ + 0.032), (BX - 0.036, BY + 0.065, DZ + 0.032), 0.030, IRON_T, sides=8, end_radius=0.022)
dm.rod((BX + 0.036, BY - 0.075, DZ + 0.032), (BX + 0.036, BY + 0.065, DZ + 0.032), 0.030, IRON_T, sides=8, end_radius=0.022)
dm.box((BX - 0.036, BY - 0.018, DZ + 0.018), (BX + 0.036, BY + 0.018, DZ + 0.048), IRON_HI_T)
dm.rod((BX, BY - 0.02, DZ + 0.048), (BX, BY + 0.02, DZ + 0.048), 0.014, IRON_HI_T, sides=6)

oil_lantern(dm, -0.76, 0.14, DZ, scale=1.0)
tin_mug(dm, -0.30, 0.16, DZ, tex=RUST_T)
dm.box((-0.78, -0.26, DZ), (-0.58, 0.0, DZ + 0.014), MID_T)
dm.box((-0.76, -0.24, DZ + 0.014), (-0.60, -0.02, DZ + 0.018), CREAM_T)

dm.solid((-0.95, -0.39, 0), (0.95, 0.39, DZ))
desk.occupies((-0.95, -0.39, 0), (0.95, 0.39, DZ + 0.90))
dm.make()

DESK_CHAIR_AT = (DESK_X + 0.88, DESK_Y)
prop(1715, *DESK_CHAIR_AT, 180)

# Large Framed Mount Chiliad & Whetstone Wall Map with 3D COLOURED PUSH-PINS!
map_s = sets.Set(p, 'pinned trail map', (X0, 1.35, F), 0, 23)
mm = map_s.mesh
MW, MH, MZ = 1.68, 1.36, 1.72
for x0, x1, z0, z1 in ((-MW/2 - 0.05, MW/2 + 0.05, MZ - MH/2 - 0.05, MZ - MH/2),
                       (-MW/2 - 0.05, MW/2 + 0.05, MZ + MH/2, MZ + MH/2 + 0.05),
                       (-MW/2 - 0.05, -MW/2, MZ - MH/2, MZ + MH/2),
                       (MW/2, MW/2 + 0.05, MZ - MH/2, MZ + MH/2)):
    mm.box((x0, -0.045, z0), (x1, 0.0, z1), DARK_T)
mm.face([(-MW/2, -0.022, MZ - MH/2), (MW/2, -0.022, MZ - MH/2), (MW/2, -0.022, MZ + MH/2), (-MW/2, -0.022, MZ + MH/2)],
        (0, -1, 0), MAP_T, fit=True, light=1.0)
for wx, wy, tex in (
    (-2814, -1523, YELLOW_T),   # cabin
    (-2232, -1736, RUST_T),     # Mt Chiliad summit
    (-2355, -2140, RUST_T),     # south lookout
    (-2150, -2420, BLUE_T),     # Angel Pine dispatch
    (-2760, -1780, FOREST_T),   # coast bridge
    (-2620, -1350, CREAM_T),    # north ridge trailhead
    (-2440, -1560, BLUE_T),     # creek crossing
):
    px, py = pictures.on_map(wx, wy, MAP_LOW, MAP_HIGH, MAP_SZ)
    u, v = (px / MAP_SZ[0] - 0.5) * MW, (0.5 - py / MAP_SZ[1]) * MH
    mm.rod((u, -0.022, MZ + v), (u, -0.048, MZ + v), 0.004, STEEL, (200, 204, 208), sides=4)
    mm.rod((u, -0.048, MZ + v), (u, -0.072, MZ + v), 0.020, tex, sides=8, end_radius=0.014)
mm.make()

# Weather & Radio Notice Board
board = sets.Set(p, 'weather board', (X0, -1.75, F), 0, 24)
BW, BH, BZ = 1.44, 0.72, 2.02
board.mesh.box((-BW/2, -0.035, BZ - BH/2), (BW/2, 0.0, BZ + BH/2), DARK_T,
               faces={'y': dict(texture=BOARD_T, colour=(255, 255, 255), fit=True)})
board.mesh.make()

# ---------------------------------------------------------------------------------------------------- 3. HIKERS' MAP TABLE (SW corner)
TBL_X, TBL_Y = -2.55, -4.65
tbl = sets.Set(p, 'hikers table', (TBL_X, TBL_Y, F), 270, 30)
tm = tbl.mesh
tm.box((-0.82, -0.44, 0.70), (0.82, 0.44, 0.75), MID_T, tile=1.0)
for lx in (-0.72, 0.66):
    for ly in (-0.36, 0.30):
        tm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.70), DARK_T)
tm.face([(-0.46, -0.22, 0.755), (0.04, -0.22, 0.755), (0.04, 0.22, 0.755), (-0.46, 0.22, 0.755)],
        (0, 0, 1), MAP_T, fit=True)
tm.rod((0.32, 0.14, 0.75), (0.32, 0.14, 0.99), 0.052, FOREST_T, sides=10)
tm.rod((0.32, 0.14, 0.99), (0.32, 0.14, 1.035), 0.048, STEEL, (198, 202, 206), sides=10)
tin_mug(tm, 0.22, -0.18, 0.75, tex=BLUE_T)
tin_mug(tm, -0.58, 0.20, 0.75, tex=RUST_T)
oil_lantern(tm, 0.56, -0.02, 0.75, scale=0.95)
tm.solid((-0.82, -0.44, 0), (0.82, 0.44, 0.75))
tbl.occupies((-0.82, -0.44, 0), (0.82, 0.44, 1.04))
tm.make()
prop(1720, TBL_X - 0.30, TBL_Y - 0.78, 90)
prop(1720, TBL_X + 0.30, TBL_Y + 0.78, 270)

# ---------------------------------------------------------------------------------------------------- 4. GEAR WALL, SNOWSHOES, RATIONS, COAT PEGS & CROW'S PERCH
ss = sets.Set(p, 'snowshoes', (0, 0, F), 270, 40)
snowshoe(ss.mesh, -0.32, Y0 + 0.05, 1.72, facing_deg=0, tilt_deg=-8)
snowshoe(ss.mesh, 0.28, Y0 + 0.05, 1.72, facing_deg=0, tilt_deg=8)
# Second pair beside the west back door mudroom
snowshoe(ss.mesh, X0 + 0.14, 3.85, 0.52, facing_deg=90, tilt_deg=6)
snowshoe(ss.mesh, X0 + 0.14, 4.22, 0.52, facing_deg=90, tilt_deg=-5)
ss.mesh.make()

# Boot & drying bench under South-East window
bench = sets.Set(p, 'boot bench', (2.35, Y0, F), 90, 42)
bm = bench.mesh
bm.box((-0.78, -0.44, 0.44), (0.78, -0.04, 0.49), MID_T)
for lx in (-0.70, 0.64):
    bm.box((lx, -0.40, 0.0), (lx + 0.06, -0.08, 0.44), DARK_T)
bm.box((-0.68, -0.38, 0.14), (0.68, -0.10, 0.17), DARK_T)
for bx in (-0.36, -0.18):
    bm.box((bx - 0.05, -0.34, 0.17), (bx + 0.05, -0.16, 0.25), DARK_T)
    bm.box((bx - 0.048, -0.24, 0.25), (bx + 0.048, -0.16, 0.34), DARK_T)
bm.rod((0.46, -0.24, 0.17), (0.46, -0.24, 0.26), 0.14, BIRCH_T, sides=10, caps=False, end_radius=0.14, inside=True)
bm.solid((-0.78, -0.44, 0), (0.78, -0.04, 0.49))
bench.occupies((-0.78, -0.44, 0), (0.78, -0.04, 0.60))
bm.make()

# Coat peg rail with yellow rain slicker on East wall north of front door (y = 1.15..2.05)
pegs = sets.Set(p, 'coat pegs', (X1, 1.55, F), 180, 43)
pegs.mesh.box((-0.48, -0.04, 1.52), (0.48, 0.0, 1.62), DARK_T)
for px in (-0.32, 0.0, 0.32):
    pegs.mesh.rod((px, -0.04, 1.57), (px, -0.10, 1.60), 0.012, BRASS_T, sides=5)
# Yellow forestry rain slicker with olive collar & buttons hanging neatly from center peg
pegs.mesh.box((-0.16, -0.14, 0.72), (0.16, -0.04, 1.48), YELLOW_T)
pegs.mesh.box((-0.12, -0.15, 1.46), (0.12, -0.03, 1.56), OLIVE_T)
pegs.mesh.box((-0.24, -0.13, 0.94), (-0.16, -0.05, 1.44), YELLOW_T)
pegs.mesh.box((0.16, -0.13, 0.94), (0.24, -0.05, 1.44), YELLOW_T)
for bz in (0.94, 1.12, 1.30):
    pegs.mesh.box((-0.02, -0.155, bz - 0.015), (0.02, -0.14, bz + 0.015), DARK_T)
pegs.mesh.make()

# Trail rations & lantern supply shelves on East wall south of front door
sets.shelves(p, (X1, -2.10, F), 180, units=2, levels=4, height=1.88, goods=('soup', 'preserves', 'paper'),
             frame=MID_T, colour=(255, 255, 255), seed=45)

# TAME CROW'S PERCH! Pulled slightly closer into the room so it's prominently visible!
perch = sets.Set(p, 'crows perch', (2.85, -4.95, F), 220, 48)
cm = perch.mesh
cm.face([(-0.34, -0.34, 0.009), (0.34, -0.34, 0.009), (0.34, 0.34, 0.009), (-0.34, 0.34, 0.009)],
        (0, 0, 1), NEWS_T, fit=True)
cm.rod((0, 0, 0.01), (0, 0, 0.075), 0.21, MID_T, sides=10)
cm.rod((0, 0, 0.075), (0.02, -0.01, 0.96), 0.036, DARK_T, sides=7, end_radius=0.024)
cm.rod((0.01, 0.0, 0.94), (-0.28, 0.02, 1.18), 0.022, DARK_T, sides=6, end_radius=0.016)
cm.rod((0.01, 0.0, 0.94), (0.28, -0.03, 1.14), 0.022, DARK_T, sides=6, end_radius=0.016)
cm.rod((-0.24, 0.02, 1.15), (0.24, -0.02, 1.15), 0.019, MID_T, sides=6)
# Water dish & shiny stolen brass key
cm.vessel((0.10, -0.11, 0.075), 0.045, 0.072, 0.006, 0.032, (192, 198, 204), (104, 152, 178))
cm.rod((-0.09, -0.12, 0.080), (-0.09, -0.12, 0.086), 0.024, BRASS_T, sides=8)
cm.box((-0.096, -0.12, 0.078), (-0.084, -0.03, 0.086), BRASS_T)
# Glossy black tame crow perched on crossbar
cm.rod((-0.02, 0.0, 1.17), (0.04, -0.10, 1.31), 0.056, CROW_T, sides=8, end_radius=0.038)
cm.rod((0.04, -0.10, 1.31), (0.04, -0.13, 1.38), 0.036, CROW_T, sides=8, end_radius=0.028)
cm.rod((0.04, -0.15, 1.355), (0.04, -0.23, 1.345), 0.015, IRON_HI_T, sides=5, end_radius=0.003)
cm.rod((-0.02, 0.0, 1.19), (-0.08, 0.16, 1.10), 0.028, CROW_T, sides=5, end_radius=0.014)
for fx in (-0.03, 0.03):
    cm.rod((fx, -0.02, 1.15), (fx, -0.02, 1.21), 0.007, IRON_HI_T, sides=4)
for ex in (0.015, 0.065):
    cm.rod((ex, -0.145, 1.365), (ex, -0.155, 1.365), 0.006, CREAM_T, sides=5)
cm.solid((-0.24, -0.24, 0), (0.24, 0.24, 1.38))
perch.occupies((-0.34, -0.34, 0), (0.34, 0.34, 1.45))
cm.make()

# ---------------------------------------------------------------------------------------------------- 5. HIKERS' COFFEE & BLANKETS STATION
coffee = sets.Set(p, 'coffee station', (3.15, PART_Y - PART_T / 2, F), 270, 50)
cfm = coffee.mesh
cfm.box((-0.78, -0.58, 0.0), (0.78, -0.02, 0.86), DARK_T)
cfm.box((-0.82, -0.62, 0.86), (0.82, -0.02, 0.91), MID_T)
cfm.rod((-0.46, -0.30, 0.91), (-0.46, -0.30, 1.28), 0.125, STEEL, (192, 196, 200), sides=12)
cfm.rod((-0.46, -0.30, 1.28), (-0.46, -0.30, 1.32), 0.024, IRON_T, sides=6)
for mx, mt in ((-0.12, BLUE_T), (0.02, RUST_T), (0.16, FOREST_T)):
    tin_mug(cfm, mx, -0.26, 0.91, tex=mt)
for i in range(3):
    cfm.box((0.36, -0.46, 0.91 + i * 0.078), (0.74, -0.10, 0.985 + i * 0.078), BLANKET_T, fit=True)
cfm.solid((-0.82, -0.62, 0), (0.82, 0, 1.15))
coffee.occupies((-0.82, -0.62, 0), (0.82, 0, 1.40))
cfm.make()

cal_s = sets.Set(p, 'wall calendar', (3.15, PART_Y - PART_T / 2, F), 270, 52)
cal_s.mesh.face([(-0.27, -0.02, 1.56), (0.27, -0.02, 1.56), (0.27, -0.02, 2.10), (-0.27, -0.02, 2.10)],
                (0, -1, 0), CAL_T, fit=True, light=1.0)
cal_s.mesh.make()

# Old framed Mount Chiliad photo on the south side of the partition wall (left of archway!)
pic_s = sets.Set(p, 'chiliad photo', (-2.75, PART_Y - PART_T / 2, F), 270, 53)
pm = pic_s.mesh
pw, ph, pz = 0.88, 0.66, 1.72
for x0, x1, z0, z1 in ((-pw/2 - 0.04, pw/2 + 0.04, pz - ph/2 - 0.04, pz - ph/2),
                       (-pw/2 - 0.04, pw/2 + 0.04, pz + ph/2, pz + ph/2 + 0.04),
                       (-pw/2 - 0.04, -pw/2, pz - ph/2, pz + ph/2),
                       (pw/2, pw/2 + 0.04, pz - ph/2, pz + ph/2)):
    pm.box((x0, -0.04, z0), (x1, 0.0, z1), DARK_T)
pm.face([(-pw/2, -0.02, pz - ph/2), (pw/2, -0.02, pz - ph/2), (pw/2, -0.02, pz + ph/2), (-pw/2, -0.02, pz + ph/2)],
        (0, -1, 0), PHOTO_T, fit=True, light=1.0)
pm.make()

# ---------------------------------------------------------------------------------------------------- 6. BUNK ROOM (North)
bunk = sets.Set(p, 'log bunk bed', (X1, 7.86, F), 180, 60)
bkm = bunk.mesh
for px in (-1.06, 1.06):
    for py in (-1.12, -0.06):
        bkm.rod((px, py, 0.0), (px, py, 2.02), 0.055, DARK_T, sides=7)
for bz in (0.36, 1.38):
    bkm.box((-1.06, -1.12, bz), (1.06, -0.06, bz + 0.09), MID_T)
bkm.box((-0.99, -1.06, 0.45), (0.99, -0.10, 0.62), CREAM_T)
bkm.box((-0.99, -1.07, 0.56), (0.48, -0.09, 0.65), BLANKET_T, fit=True)
bkm.box((-0.96, -1.11, 0.40), (0.46, -1.06, 0.64), BLANKET_T, fit=True)
bkm.box((0.52, -0.92, 0.62), (0.94, -0.26, 0.74), CREAM_T)
bkm.box((-0.99, -1.06, 1.47), (0.99, -0.10, 1.61), CREAM_T)
bkm.box((-0.92, -1.00, 1.61), (-0.18, -0.18, 1.72), BLANKET_T, fit=True)
bkm.box((-1.06, -1.12, 1.76), (1.06, -1.07, 1.82), MID_T)
for lx in (-0.86, -0.44):
    bkm.rod((lx, -1.16, 0.0), (lx, -1.16, 1.86), 0.025, DARK_T, sides=5)
for rz in (0.34, 0.68, 1.02, 1.36):
    bkm.rod((-0.86, -1.16, rz), (-0.44, -1.16, rz), 0.020, MID_T, sides=5)
bkm.solid((-1.12, -1.18, 0), (1.12, 0, 2.02))
bunk.occupies((-1.12, -1.18, 0), (1.12, 0, 2.10))
bkm.make()

# Footlocker chest on the north wall beside the bunk (under NE window sill, clear of bunk posts!)
chest = sets.Set(p, 'gear chest', (2.60, Y1, F), 270, 61)
chest.mesh.box((-0.52, -0.48, 0.0), (0.52, -0.04, 0.48), DARK_T)
chest.mesh.box((-0.54, -0.50, 0.48), (0.54, -0.04, 0.54), MID_T)
chest.mesh.box((-0.08, -0.50, 0.38), (0.08, -0.48, 0.46), BRASS_T)
chest.mesh.solid((-0.54, -0.50, 0), (0.54, 0, 0.54))
chest.occupies((-0.54, -0.50, 0), (0.54, 0, 0.65))
chest.mesh.make()

nstand = sets.Set(p, 'bunk nightstand', (X1 - 0.30, 5.78, F), 180, 62)
nstand.mesh.box((-0.26, -0.22, 0.0), (0.26, 0.22, 0.56), DARK_T)
nstand.mesh.box((-0.28, -0.24, 0.56), (0.28, 0.24, 0.59), MID_T)
oil_lantern(nstand.mesh, -0.05, -0.02, 0.59, scale=0.95)
nstand.mesh.solid((-0.28, -0.24, 0), (0.28, 0.24, 0.60))
nstand.occupies((-0.28, -0.24, 0), (0.28, 0.24, 0.90))
nstand.mesh.make()

tools = sets.Set(p, 'forestry cabinet', (0.0, Y1, F), 270, 65)
trm = tools.mesh
trm.box((-1.18, -0.52, 0.0), (1.18, -0.02, 1.92), DARK_T)
for x0, x1 in ((-1.10, -0.05), (0.05, 1.10)):
    trm.box((x0, -0.54, 0.12), (x1, -0.51, 1.80), MID_T)
trm.box((-0.14, -0.56, 0.88), (-0.09, -0.54, 1.06), BRASS_T)
trm.box((0.09, -0.56, 0.88), (0.14, -0.54, 1.06), BRASS_T)
for hx in (-0.72, -0.28):
    trm.rod((hx, -0.28, 1.92), (hx, -0.28, 2.06), 0.135, YELLOW_T, sides=10, end_radius=0.095)
for kx in (0.34, 0.72):
    trm.box((kx - 0.12, -0.40, 1.92), (kx + 0.12, -0.14, 2.24), RUST_T)
    trm.rod((kx, -0.27, 2.24), (kx, -0.27, 2.28), 0.025, STEEL, (196, 200, 204), sides=6)
trm.solid((-1.18, -0.54, 0), (1.18, 0, 2.25))
tools.occupies((-1.18, -0.54, 0), (1.18, 0, 2.30))
trm.make()

kitch = sets.Set(p, 'cabin kitchenette', (-3.25, Y1, F), 270, 68)
km = kitch.mesh
km.box((-1.32, -0.66, 0.0), (1.32, -0.02, 0.86), DARK_T)
km.box((-1.35, -0.69, 0.86), (1.35, -0.02, 0.90), MID_T)
km.box((-0.98, -0.56, 0.90), (-0.32, -0.14, 1.00), FOREST_T)
for bx in (-0.80, -0.50):
    km.rod((bx, -0.35, 1.00), (bx, -0.35, 1.015), 0.095, IRON_T, sides=10)
    km.rod((bx, -0.57, 0.95), (bx, -0.59, 0.95), 0.018, STEEL, (186, 190, 194), sides=6)
km.rod((-0.80, -0.35, 1.015), (-0.80, -0.35, 1.06), 0.12, IRON_T, sides=10)
km.rod((-0.80, -0.23, 1.04), (-0.80, -0.08, 1.05), 0.016, IRON_HI_T, sides=5)
km.box((0.28, -0.56, 0.90), (0.86, -0.16, 0.92), STEEL, (186, 194, 196))
km.box((0.36, -0.50, 0.92), (0.78, -0.22, 0.928), STEEL, (78, 86, 92))
km.box((0.96, -0.52, 0.90), (1.24, -0.18, 1.24), OLIVE_T)
km.solid((-1.35, -0.69, 0), (1.35, 0, 0.92))
kitch.occupies((-1.35, -0.69, 0), (1.35, 0, 1.30))
km.make()
sets.tap(p, (-2.68, Y1 - 0.16, F + 0.90), 270, seed=69)

sets.shelves(p, (3.15, PART_Y + PART_T / 2, F), 90, units=2, levels=4, height=1.88, goods=('soup', 'preserves', 'bread'),
             frame=MID_T, colour=(255, 255, 255), seed=70)

mbench = sets.Set(p, 'mudroom bench', (X0, 3.85, F), 0, 72)
mbench.mesh.box((-0.62, -0.44, 0.44), (0.62, -0.04, 0.49), MID_T)
for lx in (-0.54, 0.48):
    mbench.mesh.box((lx, -0.40, 0.0), (lx + 0.06, -0.08, 0.44), DARK_T)
mbench.mesh.solid((-0.62, -0.44, 0), (0.62, -0.04, 0.49))
mbench.occupies((-0.62, -0.44, 0), (0.62, -0.04, 0.60))
mbench.mesh.make()

# ---------------------------------------------------------------------------------------------------- 7. LANTERNS
sets.ceiling_lamps(p, (0.0, -2.10, F), 270, H - F, rows=2, columns=2, spacing=(4.2, 4.0), style='lantern', colour=(255, 214, 148), seed=80)
sets.ceiling_lamps(p, (0.0, 6.00, F), 270, H - F, rows=1, columns=2, spacing=(4.4, 2.0), style='lantern', colour=(255, 214, 148), seed=81)
sets.wall_lamp(p, (X1, 2.15, F), 180, z=2.05, style='lantern', colour=(255, 210, 138), seed=82)
sets.wall_lamp(p, (X0, 6.95, F), 0, z=2.05, style='lantern', colour=(255, 210, 138), seed=83)

# ---------------------------------------------------------------------------------------------------- 8. PEOPLE (life.Home)
h = life.Home(p)
# Exterior route: down the wide center of the east ramp (x=10.1) to flat ground (-2.8) and out of sight south!
h.point('street', 10.1, -2.8, -1.48)
h.point('ramp_foot', 10.1, -1.6, -1.22)
h.point('ramp_mid', 10.1, 2.0, -0.49)
h.point('ramp_top', 10.1, 6.2, 0.08)
h.point('porch_n', 6.8, 6.2, 0.08)
h.point('porch_e', 6.8, DOOR_E_C, 0.08)
h.point('door_in', 3.4, DOOR_E_C, F)
h.point('hall', 1.6, 0.2, F)
h.point('stove_n', 0.1, -1.75, F)
h.point('east_aisle', 2.15, -1.35, F)
h.point('desk_aisle', -2.0, -0.6, F)
h.point('map_front', -2.4, 1.35, F)
h.point('tbl_aisle', -1.25, -2.75, F)
h.point('tbl_n', TBL_X + 0.30, TBL_Y + 1.55, F)
h.point('crow_view', 2.15, -3.95, F)
h.point('coffee_front', 3.15, 1.45, F)
h.point('bench_front', 2.35, -5.75, F)
h.point('arch', 0.0, PART_Y, F)
h.point('bunk_hall', 0.0, 5.8, F)
h.point('bunk_side', 2.75, 7.6, F)
h.point('tools_front', 0.0, 7.6, F)
h.point('kitch_front', -2.6, 7.4, F)

h.link('street', 'ramp_foot', 'ramp_mid', 'ramp_top', 'porch_n', 'porch_e', 'door_in', 'hall')
h.link('hall', 'stove_n', 'desk_aisle', 'map_front')
h.link('desk_aisle', 'tbl_aisle', 'tbl_n')
h.link('hall', 'east_aisle', 'crow_view', 'bench_front')
h.link('hall', 'coffee_front')
h.link('hall', 'arch', 'bunk_hall', 'bunk_side')
h.link('bunk_hall', 'tools_front', 'kitch_front')

# Ranger spots
h.spot('radio', 'desk_aisle', (-2.75, -0.60), (-1, 0), 'stand', F)
h.spot('map', 'map_front', (-3.45, 1.35), (-1, 0), 'look', F)
h.spot('stove_warm', 'stove_n', (0.1, -2.15), (0, -1), 'stand', F)
h.spot('tools', 'tools_front', (0.0, 8.05), (0, 1), 'look', F)
h.spot('cook', 'kitch_front', (-3.20, 7.95), (0, 1), 'wash', F)
h.spot('bunk', 'bunk_side', (3.72, 7.86), (-1, 0), 'sleep_left', F, up=-0.05)

# Hiker spots (open approach in front of seats so life.py's 0.51 m seated entry clears all furniture!)
h.spot('rocker', 'stove_n', ROCKER_AT, (-0.61, -0.79), 'lounge', F, up=-0.02)
h.spot('boot_sit', 'bench_front', (2.35, -6.48), (0, 1), 'sit', F, up=0.12)
h.spot('coffee', 'coffee_front', (3.15, 1.85), (0, 1), 'look', F)
h.spot('crow', 'crow_view', (2.15, -4.35), (1, -1), 'look', F)

# Out-of-sight away points south of the cabin
h.away(10.1, -13.0, -1.46)
h.away(14.5, -12.0, -1.43)

h.person(158, 'man', {
    0: 'bunk', 6: 'cook', 7: 'stove_warm', 8: 'radio', 11: 'out',
    14: 'map', 16: 'radio', 18: 'tools', 20: 'stove_warm', 22: 'bunk',
})
h.person(196, 'woman', {
    0: 'out', 9: 'coffee', 11: 'crow', 12: 'out', 17: 'boot_sit', 19: 'out',
})
h.person(161, 'man', {
    0: 'out', 10: 'rocker', 12: 'crow', 13: 'out', 16: 'map', 17: 'out',
})
h.away_during('BCRASH1')

# ---------------------------------------------------------------------------------------------------- 9. OPENINGS, ZONE & GOALS
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, -0.3), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.ForestCabin]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

p.street = local(6.8, DOOR_E_C, 0.35)
p.opening((X1, DOOR_E[0], F), (EAST_OUT, DOOR_E[1], DOOR_E[2]), axis=0)
p.opening((WEST_OUT, DOOR_W[0], F), (X0, DOOR_W[1], DOOR_W[2]), axis=0)
# Upper transom opening above west door (logcabinn wall cut goes up to 2.85, filled by our dark timber transom)
p.opening((WEST_OUT, DOOR_W_RAW[0], DOOR_W[2]), (X0, DOOR_W_RAW[1], DOOR_W_RAW[2]), axis=0)
for a0, a1, z0, z1 in WIN_E:
    p.opening((X1, a0, z0), (EAST_OUT, a1, z1), axis=0)
for a0, a1, z0, z1 in WIN_W:
    p.opening((WEST_OUT, a0, z0), (X0, a1, z1), axis=0)
for a0, a1, z0, z1 in WIN_S:
    p.opening((a0, Y0, z0), (a1, SOUTH_OUT, z1), axis=1)
for a0, a1, z0, z1 in WIN_N:
    p.opening((a0, NORTH_OUT, z0), (a1, Y1, z1), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'east door inside': (3.5, DOOR_E_C),
    'iron stove': (0.1, -2.0),
    'radio desk': (-2.2, -0.6),
    'pinned map': (-3.2, 1.35),
    'hikers table': (-1.4, -3.1),
    'snowshoes': (0.0, -5.8),
    'crows perch': (2.0, -4.3),
    'coffee station': (3.1, 1.5),
    'bunk room arch': (0.0, PART_Y),
    'bunk bed': (2.7, 7.6),
    'tool cabinet': (0.0, 7.6),
    'kitchenette': (-3.1, 7.5),
    'west door inside': (-3.5, DOOR_W_C),
    'west porch outside': (-6.2, DOOR_W_C),
}.items()}

EYES = [local(*q) for q in (
    (3.4, DOOR_E_C, 1.65), (0.8, -1.0, 1.65), (-2.2, -0.8, 1.65), (-2.5, 1.4, 1.65),
    (-2.2, -3.5, 1.65), (0.2, -5.4, 1.65), (2.2, -4.2, 1.65), (2.8, 1.4, 1.65),
    (0.0, 4.8, 1.65), (2.4, 7.4, 1.65), (-2.8, 7.0, 1.65), (-3.2, DOOR_W_C, 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((18.5, 1.5, 2.2), (5.0, 0.3, 1.6), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((0.0, 1.15, 20.5), (0.0, 1.20, 0.0), (1280, 800), 58, cut=B.position[2] + 2.95)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((3.85, 0.90, 1.72), (-3.20, -1.65, 1.20), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-2.85, -3.10, 1.68), (2.40, 2.20, 1.25), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    bunk_v = look((-1.85, 3.85, 1.68), (3.80, 7.80, 1.15), (1280, 800), 80)
    bunk_v.save(os.path.join(folder, 'bunk_room.png'))
    stove_v = look((2.10, -0.35, 1.62), (0.45, -4.50, 0.95), (1280, 800), 78)
    stove_v.save(os.path.join(folder, 'stove_crow.png'))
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
